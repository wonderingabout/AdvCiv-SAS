#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: How long each advisor tab takes to open, and whether the time goes to Python or to the EXE building the widgets, which caching data cannot shorten.
# Why: the Timeline and Battles tabs' slowness was judged by eye until 2026-12-04, when the user asked to audit them; a late game shows it best. (Claude code Opus 5.5) -->

# <!-- custom: argparse for the command line; sys puts profile_civ4's folder on the import path. (Claude code Opus 5.5) -->
import argparse
import sys

# <!-- custom: _saspilot_path puts SASPilot/ on the import path, for SASPilotClient, which sends the requests. (Claude code Opus 5.5) -->
import _saspilot_path
import SASPilotClient

# <!-- custom: profile_civ4 samples the running game. (Claude code Opus 5.5) -->
sys.path.insert(0, str(_saspilot_path.HELPERS / "dll_builds"))
import profile_civ4


# <!-- custom: An advisor opens on its last tab, so it is opened there once, closed, and timed on the next opening: what a player sees each time, without the default tab drawn first.
# The first opening is timed too, as it fills caches. (Claude code Opus 5.5) -->
def time_tab(pid, sampler, advisor, tab):
	def opened(args):
		SASPilotClient.call(pid, "closescreens")
		return sampler.during(lambda: SASPilotClient.call(pid, "uiopen", args), within="cmd_uiopen")

	first = opened({"name": advisor, "tab": tab})
	again = opened({"name": advisor})
	return first, again


def main():
	parser = argparse.ArgumentParser(description="How long each advisor tab takes to open in the running game, and where the time goes.")
	parser.add_argument("--pid", type=int, help="the Civ4 client, when several run")
	parser.add_argument("--only", help="only this tab, such as BATTLES, with the functions that take its time")
	parser.add_argument("--rows", type=int, default=25, help="with --only, how many functions to list (default 25)")
	args = parser.parse_args()
	pid = SASPilotClient.pick_pid(args.pid)
	sampler = profile_civ4.Sampler(pid)
	rows = []
	for advisor in SASPilotClient.call(pid, "uitabs", {"all": 1})["advisors"]:
		for tab in advisor["tabs"]:
			if not tab["shown"] or (args.only and tab["key"] != args.only):
				continue
			first, again = time_tab(pid, sampler, advisor["advisor"], tab["key"])
			rows.append((again.seconds * 1000, first.seconds * 1000, again.share("python"), again.share("bindings", "dll"), again.share("exe"), advisor["advisor"] + " " + tab["key"]))
			if args.only:
				print(again.text(args.rows))
	SASPilotClient.call(pid, "closescreens")
	print("first: the opening that chooses the tab, which can draw the advisor's last tab before it; -: too short to measure")
	print("%-32s %8s %9s %7s %5s %5s" % ("tab", "open ms", "first ms", "Python", "DLL", "EXE"))
	for again, first, python, dll, exe, name in sorted(rows, reverse=True):
		# <!-- custom: The time runs from the first to the last sample, so a single one gives 0 (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		(szAgain, szFirst) = ["%.0f" % ms if ms > 0 else "-" for ms in (again, first)]
		print("%-32s %8s %9s %6.0f%% %4.0f%% %4.0f%%" % (name, szAgain, szFirst, python, dll, exe))


if __name__ == "__main__":
	main()
