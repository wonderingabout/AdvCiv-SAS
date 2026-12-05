#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Repeat the steps that once left the Military Advisor's Map tab without its minimap (KI#129), in a running game: switching tabs, closing and reopening, Debug Mode on and off.
# Run it after a change to that advisor's tabs or to when its widgets are kept, such as the Battles table hidden while it fills (2026-12-04), which the user feared could bring the bug back. (Claude code Opus 5.5) -->

# <!-- custom: argparse for the command line, sys for the exit code and the import path, time for the pauses a player's clicks have, pathlib for the pictures. (Claude code Opus 5.5) -->
import argparse
from pathlib import Path
import sys
import time

# <!-- custom: _saspilot_path puts SASPilot/ on the import path for SASPilotClient, which sends the requests. (Claude code Opus 5.5) -->
import _saspilot_path
import SASPilotClient

# <!-- custom: desktop_windows takes the pictures, PIL counts their colours. (Claude code Opus 5.5) -->
sys.path.insert(0, str(_saspilot_path.HELPERS / "desktop"))
import desktop_windows
from PIL import Image

# <!-- custom: A minimap has over 100 colours; the empty blue panel of the bug has a few. (Claude code Opus 5.5) -->
MIN_COLOURS = 60
# <!-- custom: The minimap's place in the window, as shares of its width and height, seen at 1920 x 1080. (Claude code Opus 5.5) -->
MINIMAP = (0.03, 0.49, 0.37, 0.88)

# <!-- custom: Each step: a tab to press, or open, close, debug on or off; the Map tab is open at the end of each sequence. (Claude code Opus 5.5) -->
SEQUENCES = {
	"tabs in one opening": "open Map Battles Map Composition Battles Map",
	"close on Battles, reopen": "open Battles close open Map",
	"close on Map, reopen": "open Battles Map close open",
	"reopen three times": "open Battles Map close open Battles close open close open Map",
	"Debug Mode on while closed": "open Battles close debugOn open Battles Map",
	"Debug Mode off again": "debugOn open Battles Map close debugOff open Battles Map",
	"Debug Mode while open": "open Battles debugOn Map Battles debugOff Map",
	"other tabs, then reopen": "open Battles Summary Battles Map close open",
}


def step(pid, name):
	if name == "open":
		SASPilotClient.call(pid, "uiopen", {"name": "military"})
	elif name == "close":
		SASPilotClient.call(pid, "closescreens")
	elif name in ("debugOn", "debugOff"):
		SASPilotClient.call(pid, "debugmode", {"on": int(name == "debugOn")})
	else:
		SASPilotClient.call(pid, "uipress", {"tab": name})
	time.sleep(1.5)


# <!-- custom: A blank minimap also followed an advisor reopened in the same instant it closed, with the old code too, hence the pauses. (Claude code Opus 5.5) -->
def colours(pid, path):
	desktop_windows.screenshot(pid, str(path))
	with Image.open(path) as picture:
		(width, height) = picture.size
		box = (int(MINIMAP[0] * width), int(MINIMAP[1] * height), int(MINIMAP[2] * width), int(MINIMAP[3] * height))
		small = picture.convert("RGB").crop(box).resize((120, 80))
	small.save(path)
	return len({(red // 24, green // 24, blue // 24) for (red, green, blue) in small.getdata()})


def main():
	parser = argparse.ArgumentParser(description="Repeat the steps that once blanked the Military Advisor's minimap in a running game, and say whether it is drawn after each.")
	parser.add_argument("--pid", type=int, help="the Civ4 client, when several run")
	parser.add_argument("--repeat", type=int, default=1, help="how often to run each sequence (default 1)")
	parser.add_argument("--out", type=Path, default=Path(SASPilotClient.LOGS_DIR) / "SASPilotMinimapCheck", help="folder for the pictures")
	args = parser.parse_args()
	pid = SASPilotClient.pick_pid(args.pid)
	args.out.mkdir(parents=True, exist_ok=True)
	blank = 0
	debug = SASPilotClient.call(pid, "debugmode")["debugMode"]
	try:
		for (index, (name, steps)) in enumerate(SEQUENCES.items()):
			counts = []
			for run in range(args.repeat):
				step(pid, "close")
				step(pid, "debugOff")
				for part in steps.split():
					step(pid, part)
				counts.append(colours(pid, args.out / ("%d_%d.png" % (index, run))))
			blank += len([count for count in counts if count < MIN_COLOURS])
			print("%-28s %s  %s" % (name, "BLANK" if min(counts) < MIN_COLOURS else "drawn", counts), flush=True)
	finally:
		step(pid, "close")
		step(pid, "debugOn" if debug else "debugOff")
	print("pictures: %s" % args.out)
	return 1 if blank else 0


if __name__ == "__main__":
	sys.exit(main())
