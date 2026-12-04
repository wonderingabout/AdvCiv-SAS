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

# <!-- custom: _saspilot_path puts SASPilot/ on the import path, for SASPilotClient's log folder. (Claude code Opus 5.5) -->
import _saspilot_path
from SASPilotClient import LOGS_DIR


def main():
	parser = argparse.ArgumentParser(description="Which SASPilot commands take the time, from the command logs.")
	parser.add_argument("--logs", type=int, default=150, help="how many of the newest clients' logs to read (default 150)")
	parser.add_argument("--rows", type=int, default=20, help="how many commands to list, by total time (default 20)")
	parser.add_argument("--failures", action="store_true", help="list the requests that failed instead, most frequent first: a command or argument agents keep trying is one worth adding or hinting at")
	args = parser.parse_args()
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
