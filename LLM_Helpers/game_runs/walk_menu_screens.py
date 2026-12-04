#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Walks a running Civ4's main menu to each screen named and back, printing the vtable of the screen object the EXE shows there, to fill civ4_menu_screens.json for a new EXE build or a new screen.
# The first table, for the GOG and Steam EXEs on 2026-12-02, was walked with a scratchpad version of this script; kept here so the next build is not mapped by hand again. (Claude code Opus 5.5) -->

# <!-- custom: argparse and json for the command line and output, struct to decode the pointers, subprocess and os to call SASPilotClient as an agent would, sys and Path to find desktop_windows. (Claude code Opus 5.5) -->
import argparse
import json
import os
import struct
import subprocess
import sys
# <!-- custom: time, to read the way back again until the main menu shows. (Claude code Opus 5.5) -->
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "LLM_Helpers" / "desktop"))
# <!-- custom: desktop_windows reads the game's memory without attaching a debugger. (Claude code Opus 5.5) -->
import desktop_windows

MENU_SCREENS = REPO / "LLM_Helpers" / "game_runs" / "ui_maps" / "civ4_menu_screens.json"


def read_vtable(pid, screen_global):
	raw = desktop_windows.read_process_memory(pid, screen_global, 4)
	screen_object = struct.unpack("<I", raw)[0] if raw else 0
	raw = desktop_windows.read_process_memory(pid, screen_object, 4) if screen_object else None
	if raw is None:
		raise SystemExit("no screen object at 0x%08X in pid %d: wrong build or screen global, or no setup screen shown" % (screen_global, pid))
	return struct.unpack("<I", raw)[0]


# <!-- custom: Renamed on 2026-12-04 from the plain nickname; see retired_names.md. (Claude code Opus 5.5) -->
def saspilot(pid, *args):
	# <!-- custom: The client's JSON reply, or None when the command failed: the first version kept only the last output line and ignored the exit status, so a failed menugo could still have its screen's vtable recorded (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	env = dict(os.environ)
	env.setdefault("SAS_PILOT_OPERATOR", "walk_menu_screens.py")
	result = subprocess.run([sys.executable, str(REPO / "SASPilot" / "SASPilotClient.py"), "--pid", str(pid), "--compact"] + list(args), cwd=str(REPO), env=env, capture_output=True, text=True)
	lines = result.stdout.strip().splitlines()
	if result.returncode != 0 or not lines:
		return None, (result.stderr.strip() or result.stdout.strip())[-300:]
	try:
		return json.loads(lines[-1]), ""
	except ValueError:
		return None, lines[-1][-300:]


def walk_clicks(pid, screen_global, build, start, clicks):
	# <!-- custom: Posts the given window clicks in order and prints the vtable after each, for screens menugo cannot reach alone, such as a scenario's steps, which need a list entry picked first.
	# Added on 2026-12-02, when the scenario steps were walked with a scratchpad copy of this: the vtable depended on the route and on the file picked, which a walk by screen name could not show.
	# The walk starts only on the screen named by --from, read from the table, as a click counted from the wrong screen once pressed Unload Mod on the main menu and restarted Civ4 without the mod. (Claude code Opus 5.5) -->
	table = json.loads(MENU_SCREENS.read_text(encoding="utf-8"))["builds"][build]["vtables"]
	vtable = "0x%08X" % read_vtable(pid, screen_global)
	if start not in table.get(vtable, []):
		raise SystemExit("the menu shows %s (%s), not %s; walk there first" % (vtable, ", ".join(table.get(vtable, ["unknown"])), start))
	# <!-- custom: A start whose value several screens share, such as scenario_list with BTS Content, is refused, as the read cannot tell which one shows (Codex's review); start one screen earlier, such as single_player. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if len(table[vtable]) > 1:
		raise SystemExit("%s shares its value with %s, so the read cannot confirm the start; start one screen earlier" % (start, ", ".join([screen for screen in table[vtable] if screen != start])))
	print("%-12s %s  %s" % ("start", vtable, ", ".join(table[vtable])))
	main_menu = [value for (value, screens) in table.items() if "main_menu" in screens]
	for (index, point) in enumerate(clicks):
		# <!-- custom: The walk stops on the main menu before its last click, as the clicks counted for a deeper screen would land on its Unload Mod or Exit Game, as one did during the 2026-12-02 walk (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if index > 0 and vtable in main_menu:
			raise SystemExit("the walk reached the main menu before click %s; stopped, as the next clicks were counted for another screen" % point)
		(x, y) = [int(value) for value in point.split(",")]
		desktop_windows.post_click(pid, x, y)
		time.sleep(2.5)
		try:
			vtable = "0x%08X" % read_vtable(pid, screen_global)
		except SystemExit:
			print("%-12s no screen object: the game may have started" % point)
			return
		print("%-12s %s  %s" % (point, vtable, ", ".join(table.get(vtable, ["not in the table"]))))


def main():
	parser = argparse.ArgumentParser(description="Print the vtable of each main-menu screen named, walking there and back with SASPilot's menugo; or, with --clicks, after each window click given.")
	parser.add_argument("--pid", type=int, required=True, help="a Civ4 client at the main menu with SASPilot on (SASPilotClient.py start --menu)")
	parser.add_argument("--build", help="a build of civ4_menu_screens.json whose screen global to read, such as gog or steam")
	parser.add_argument("--screen-global", help="the screen global's address in hex, for a build the table does not have yet")
	parser.add_argument("--clicks", nargs="+", metavar="X,Y", help="window points to click in order, as civ4_ui_map.json gives them, printing the vtable after each; needs --build and --from. Example: --from single_player --clicks 965,800 290,436 1855,1095 (Custom Scenario, the list's 13th entry, OK)")
	parser.add_argument("--from", dest="start", help="with --clicks, the screen the walk must start on, checked against the table")
	parser.add_argument("screens", nargs="*", help="UI map screen names, such as single_player simple_game_6_handicap_speed")
	args = parser.parse_args()
	if args.screen_global:
		screen_global = int(args.screen_global, 16)
	elif args.build:
		screen_global = int(json.loads(MENU_SCREENS.read_text(encoding="utf-8"))["builds"][args.build]["screenGlobal"], 16)
	else:
		parser.error("give --build or --screen-global")
	if args.clicks:
		if not args.build or not args.start or args.screens:
			parser.error("--clicks takes --build and --from, and no screen names")
		walk_clicks(args.pid, screen_global, args.build, args.start, args.clicks)
		return
	if not args.screens:
		parser.error("give screen names, or --clicks")
	# <!-- custom: A table that already names the main menu's vtable would let menugo read the screen and replan by itself; a new build's has none, so the record is set to main_menu first and menugo falls back to the map's links. (Claude code Opus 5.5) -->
	saspilot(args.pid, "menutree", "at=main_menu")
	found = {"main_menu": read_vtable(args.pid, screen_global)}
	unconfirmed = []
	for screen in args.screens:
		reply, error = saspilot(args.pid, "menugo", "to=" + screen)
		# <!-- custom: Recorded only once menugo says it arrived on that screen; on a build the table does not know, arrival is the map's inference, so the screen is also listed as unconfirmed, to check by eye before adding it to the table (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if reply is None or reply.get("screen") != screen or not reply.get("inMainMenu"):
			raise SystemExit("menugo to=%s did not arrive: %s" % (screen, error or json.dumps(reply)[:300]))
		found[screen] = read_vtable(args.pid, screen_global)
		if reply.get("screenIs") != "read":
			unconfirmed.append(screen)
		print("%-30s 0x%08X  %s" % (screen, found[screen], reply.get("screenIs")))
		back, error = saspilot(args.pid, "menugo", "to=main_menu")
		# <!-- custom: Each screen is walked from the main menu, so a failed way back would put every later reading on the wrong screen; stop instead. (Claude code Opus 5.5) -->
		if back is None or back.get("screen") != "main_menu":
			raise SystemExit("way back from %s failed: %s" % (screen, error or json.dumps(back)[:300]))
		# <!-- custom: Read again for up to 2 s, as after the way back from scenario_civilization the first read came while the EXE was still replacing the screen, and the main menu showed a moment later (2026-12-02). (Claude code Opus 5.5) -->
		# <!-- custom: A missing screen object counts as still changing too, as read_vtable stops the walk on one (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		deadline = time.monotonic() + 2.0
		while True:
			try:
				vtable = read_vtable(args.pid, screen_global)
			except SystemExit:
				vtable = None
			if vtable == found["main_menu"]:
				break
			if time.monotonic() > deadline:
				raise SystemExit("not back at main_menu after %s" % screen)
			time.sleep(0.25)
	if unconfirmed:
		print("arrival not confirmed by a read of one screen only (inferred from the map's links, or a shared vtable); check these before adding them to the table: " + ", ".join(unconfirmed))
	print(json.dumps(dict((screen, "0x%08X" % vtable) for screen, vtable in found.items()), indent=1))


if __name__ == "__main__":
	main()
