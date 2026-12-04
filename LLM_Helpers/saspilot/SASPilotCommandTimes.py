#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Which SASPilot commands take the time, from the command logs of past clients: each command's uses, median, 90th percentile and total.
# Answers whether a move to the DLL is worth it from real use rather than a benchmark (the user's question, 2026-12-04). (Claude code Opus 5.5) -->

# <!-- custom: argparse for the command line, collections groups the rows, json reads them, re groups the failures and statistics gives the medians. (Claude code Opus 5.5) -->
import argparse
import collections
import json
import re
import statistics
# <!-- custom: sys puts profile_civ4's folder on the import path. (Claude code Opus 5.5) -->
import sys

# <!-- custom: _saspilot_path puts SASPilot/ on the import path, for SASPilotClient's log folder. (Claude code Opus 5.5) -->
import _saspilot_path
# <!-- custom: The whole module too, for --profile's requests. (Claude code Opus 5.5) -->
import SASPilotClient
from SASPilotClient import LOGS_DIR

# <!-- custom: profile_civ4 tells how much of a command's time is Python, which C++ would save, and how much the game's own code, which it would not. (Claude code Opus 5.5) -->
sys.path.insert(0, str(_saspilot_path.HELPERS / "dll_builds"))
import profile_civ4

# <!-- custom: Below this a command costs less than the wait for the game's next frame, so its split is not worth a second of sampling. (Claude code Opus 5.5) -->
SPLIT_MIN_MS = 3.0
SPLIT_SECONDS = 1.0


# <!-- custom: The logs mix small and large games and waits for the next frame, so this times each read command inside the running game: best on a late Huge save (the user's wish for an overall pass, 2026-12-04).
# A command that needs an argument gets the first that it takes of a city, a unit, a plot and a rival. (Claude code Opus 5.5) -->
def profile(pid, rows):
	player = SASPilotClient.call(pid, "player")
	guesses = [{}]
	cities = SASPilotClient.call(pid, "cities")
	units = SASPilotClient.call(pid, "units")
	rivals = SASPilotClient.call(pid, "relations")["players"]
	if cities:
		guesses += [{"city": cities[0]["name"]}, {"x": cities[0]["x"], "y": cities[0]["y"]}]
	if units:
		guesses.append({"unit": units[0]["id"]})
	if rivals:
		guesses.append({"with": rivals[0]["player"]})
	if cities and units:
		guesses.append({"unit": units[0]["id"], "x": cities[0]["x"], "y": cities[0]["y"]})
	results = []
	failed = []
	for command in sorted(SASPilotClient.READ_COMMANDS - {"look", "popups", "menu", "setup", "ping", "screen"}):
		if command.startswith("ui"):
			continue
		for args in guesses:
			try:
				row = SASPilotClient.call(pid, "profile", {"cmd": command, "args": args})
			except SASPilotClient.SASPilotError:
				continue
			results.append((row["gatherMs"], row["encodeMs"], row["bytes"], command, args))
			break
		else:
			failed.append(command)
	print("%s, turn %s: each read command's best of 3 inside the game" % (player.get("civ"), SASPilotClient.call(pid, "ping")["gameTurn"]))
	print("Python: the share in Python and its bindings, which C++ could save; game: the share in the game's own code, which it would not")
	print("%-18s %9s %9s %9s %8s %6s  %s" % ("command", "game ms", "JSON ms", "KB", "Python", "game", "with"))
	sampler = profile_civ4.Sampler(pid)
	if not sampler.named:
		print("No split between Python and game: it needs the PDB of the loaded DLL, as a Debug-opt build leaves.")
	for gather, encode, size, command, args in sorted(results, key=lambda row: -row[0] - row[1])[:rows]:
		split = "%8s %6s" % ("-", "-")
		if sampler.named and gather + encode >= SPLIT_MIN_MS:
			repeat = max(2, int(SPLIT_SECONDS * 1000 / (gather + encode)))
			report = sampler.during(lambda: SASPilotClient.call(pid, "profile", {"cmd": command, "args": args, "repeat": repeat}), within="cmd_profile")
			if report.count:
				split = "%7.0f%% %5.0f%%" % (report.share("python", "bindings"), report.share("dll", "exe"))
		print("%-18s %9.1f %9.1f %9.1f %s  %s" % (command, gather, encode, size / 1024.0, split, " ".join("%s=%s" % item for item in args.items())))
	print("not timed, as they need other arguments: %s" % " ".join(failed))


def main():
	parser = argparse.ArgumentParser(description="Which SASPilot commands take the time, from the command logs.")
	parser.add_argument("--logs", type=int, default=150, help="how many of the newest clients' logs to read (default 150)")
	parser.add_argument("--rows", type=int, default=20, help="how many commands to list, by total time (default 20)")
	parser.add_argument("--failures", action="store_true", help="list the requests that failed instead, most frequent first: a command or argument agents keep trying is one worth adding or hinting at")
	parser.add_argument("--profile", action="store_true", help="time every read command inside the running game instead, without the wait for its next frame")
	parser.add_argument("--pid", type=int, help="with --profile, the Civ4 client, when several run")
	args = parser.parse_args()
	if args.profile:
		profile(SASPilotClient.pick_pid(args.pid), args.rows)
		return
	files = sorted(list(LOGS_DIR.glob("SASPilot_*.jsonl")) + list(LOGS_DIR.glob("old_*/SASPilot_*.jsonl")), key=lambda path: path.stat().st_mtime)[-args.logs:]
	times = collections.defaultdict(list)
	failures = collections.defaultdict(list)
	for path in files:
		for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
			try:
				row = json.loads(line)
			except ValueError:
				# <!-- custom: A running client may be writing its last row. (Claude code Opus 5.5) -->
				continue
			# <!-- custom: Numbers are left out of the key, so one kind of failure is one line; 'py' errors are the sender's code. (Claude code Opus 5.5) -->
			if row.get("ok") is False and row.get("cmd") != "py":
				failures[(row.get("cmd"), re.sub(r"\d+", "#", str(row.get("error")).split("\n")[0])[:120])].append(row)
			if row.get("ok") and row.get("cmd") and isinstance(row.get("ms"), (int, float)):
				times[row["cmd"]].append(row["ms"])
	if args.failures:
		for (command, error), rows in sorted(failures.items(), key=lambda item: -len(item[1]))[:args.rows]:
			print("%5d  %s %s: %s (last %s)" % (len(rows), command, json.dumps(rows[-1].get("args"), ensure_ascii=False)[:80], error, str(rows[-1].get("utc"))[:10]))
		return
	print("%d requests from %d clients; ms is the round trip, with the wait for the game's next frame" % (sum(map(len, times.values())), len(files)))
	print("%-16s %6s %9s %9s %9s" % ("command", "uses", "median ms", "90% ms", "total s"))
	for command, values in sorted(times.items(), key=lambda item: -sum(item[1]))[:args.rows]:
		values.sort()
		print("%-16s %6d %9.1f %9.1f %9.1f" % (command, len(values), statistics.median(values), values[int(len(values) * 0.9)], sum(values) / 1000.0))


if __name__ == "__main__":
	main()
