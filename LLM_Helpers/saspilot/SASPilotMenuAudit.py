#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Lists how SASPilot covers each control of every main-menu screen in civ4_ui_map.json: a menugo route (the control's "to"), a menugo click (SCREEN.CONTROL), a SASPilot command, out of scope with why, or a gap with why; a control or screen the table below does not classify fails the audit, so a newly mapped control cannot go unnoticed.
# Why: on 2026-12-02 the user asked whether the main menu was fully covered, and the gaps then found, the GOG Multiplayer menu's fifth entry among them, had turned up by chance; this lists them all at once instead.
# --pid also walks a running client at the main menu to every screen with 'SASPilotClient.py menugo to=' and checks that the EXE's screen read names it, so a stale vtable in civ4_menu_screens.json shows up too. (Claude code Opus 5.5) -->

# <!-- custom: argparse for the options, fnmatch for the table's control patterns, json for the maps and replies, os for the operator's environment, subprocess to run SASPilotClient.py, sys for the interpreter and exit code. (Claude code Opus 5.5) -->
import argparse
import fnmatch
import json
import os
import subprocess
import sys

# <!-- custom: _saspilot_path finds SASPilot/ and the repository, whose UI maps this reads. (Claude code Opus 5.5) -->
import _saspilot_path
CLIENT = str(_saspilot_path.SASPILOT / "SASPilotClient.py")
UI_MAPS = _saspilot_path.SASPILOT.parent / "LLM_Helpers" / "game_runs" / "ui_maps"

CLICK = "click"
COMMAND = "command"
OUT = "out"
GAP = "gap"

# <!-- custom: (screen, control pattern, kind, how or why), the first match winning; a control with "to" is a menugo route and needs no row. Keep the reason beside each out or gap row, so the list reads as the menu's open questions. (Claude code Opus 5.5) -->
COVERAGE = [
	("main_menu", "unload_mod", OUT, "leaves SAS for plain BtS"),
	("main_menu", "exit_game", OUT, "closes Civ4; 'SASPilotClient.py close' does it"),
	("advanced", "check_for_updates", OUT, "goes online; drawn grey"),
	("load_a_mod", "list", OUT, "switching mod restarts Civ4 into another mod, which SASPilot does not serve"),
	("load_a_mod", "ok", OUT, "switches mod and restarts Civ4"),
	("bts_content", "list", GAP, "another mod's scenarios; no pick by name"),
	("bts_content", "ok", OUT, "loads another mod's scenario"),
	("multiplayer", "gamespy_lobby", OUT, "the old online service; drawn grey"),
	("options", "tab_*", CLICK, "or 'options' and 'option' read and set the Game tab's player options and the graphics options, whatever tab shows"),
	("options", "numbers_on_city_bar", COMMAND, "option"),
	("options", "bug_menu", OUT, "absent at the main menu; in a game, 'option bug:' sets BUG's options"),
	("options", "restore_defaults", GAP, "no command; a menugo click works but resets the user's options on that tab"),
	("custom_game", "player_rows", COMMAND, "setup player= or slots="),
	("custom_game", "settings", COMMAND, "setup worldsize=, climate=, sealevel=, era=, speed=, mapoption="),
	("custom_game", "options", COMMAND, "setup option= on="),
	("custom_game", "victories", COMMAND, "setup victory= on="),
	("custom_game", "launch", CLICK, "menugo waits for the first turn"),
	("custom_scenario_game", "launch", CLICK, "menugo waits for the first turn; setup on this scenario step not tested"),
	("simple_game_*", "*", CLICK, "each choice is one click; menuscreen tells the map option step asked"),
	("*scenario_list", "list", COMMAND, "start --save WorldBuilder/NAME.CivBeyondSwordWBSave opens that scenario at its first setup step (2026-12-02); menugo clicks only the selected one"),
	("*scenario_list", "preview", OUT, "shows the selected scenario; nothing to click"),
	("*scenario_civilization", "civ_rows", GAP, "no pick by name: a menugo click takes the first row's point, and the rows were not checked against setup's slot order"),
	("*scenario_civilization", "leader_button", CLICK, "the selected civilization's first leader"),
	("scenario_details", "*", COMMAND, "setup player= leadername=, civdesc=, civshort=, civadj=, which the launched game kept (2026-12-02)"),
	("scenario_snapshot", "handicap_rows", COMMAND, "setup player= handicap=, which the launched game kept (2026-12-02)"),
	("scenario_snapshot", "speed_rows", COMMAND, "setup speed=, which the launched game kept (2026-12-02)"),
	("scenario_snapshot", "ok", CLICK, "menugo waits for the first turn"),
	("load_dialog", "ok", COMMAND, "menuload SAVE picks and loads a save"),
	("load_dialog", "*", COMMAND, "menuload SAVE, by name or path"),
	("lan_lobby", "name", GAP, "a text field; setup leadername= names the slot in the Staging Room"),
	("lan_lobby", "game_name", GAP, "a text field; no command"),
	("lan_lobby", "new_scenario", GAP, "hosting a scenario not explored"),
	("lan_lobby", "load_game", GAP, "hosting a saved game not explored"),
	("lan_lobby", "refresh_list", CLICK, ""),
	("lan_lobby", "games", OUT, "the list; first_game and join_game act on it"),
	("lan_lobby", "first_game", CLICK, "selects the list's first game; no pick by name"),
	("lan_lobby", "join_game", CLICK, "SASPilotLanGame.py joins this way"),
	("*staging_room", "ready", COMMAND, "setup player= ready=1"),
	("*staging_room", "launch", CLICK, "menugo waits for the first turn; SASPilotLanGame.py launches this way"),
	("staging_room", "*_ok", CLICK, "SASPilotLanGame.py answers these"),
	("direct_ip", "name", GAP, "a text field; setup leadername= names the slot in the Staging Room"),
	("direct_ip", "game_name", GAP, "a text field; no command"),
	("direct_ip", "network_address", GAP, "a text field; joining by address not explored"),
	("direct_ip", "password", GAP, "a text field; no command"),
	("direct_ip", "connect", GAP, "joining by address not explored"),
	("direct_ip", "new_scenario", GAP, "hosting a scenario not explored"),
	("direct_ip", "load_game", GAP, "hosting a saved game not explored"),
	("hot_seat", "new_scenario", GAP, "not explored"),
	("hot_seat", "load_game", GAP, "drawn grey; not explored"),
	("play_by_email", "new_scenario", GAP, "not explored"),
	("play_by_email", "load_game", GAP, "drawn grey; not explored"),
	("hall_of_fame", "table", COMMAND, "halloffame"),
	("hall_of_fame", "filters_row_*", COMMAND, "halloffame returns every game with the fields these dropdowns filter on, so a caller filters the reply; the dropdowns themselves are not driven"),
	("hall_of_fame", "legend", OUT, "not clicked; a legend"),
	("replay_screen", "play", CLICK, ""),
	("replay_screen", "next", CLICK, ""),
	("replay_screen", "speed", GAP, "a slider: a click is not a drag, and SASPilot's UI commands wait for a game"),
]


def menu_screens(ui):
	# <!-- custom: The same walk as SASPilotClient.py's _menu_screens, from main_menu along "to" links; kept here rather than imported, as the client's import starts its own setup. (Claude code Opus 5.5) -->
	seen = set()
	todo = ["main_menu"]
	while todo:
		name = todo.pop()
		if name in seen or name not in ui["screens"]:
			continue
		seen.add(name)
		todo.extend(control["to"] for control in ui["screens"][name].get("controls", {}).values() if control.get("to"))
	return seen


def classify(screen, name, control):
	# <!-- custom: Returns the kind, how, and the index of the table row that won, or None for a route; the audit's first draft listed Custom Scenario's Civilization OK as "menugo to=custom_scenario_game", a route the planner skips, and counted a row as used when it merely matched behind an earlier one (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if control.get("to") and control.get("starts") == "maybe":
		return CLICK, "menugo %s.%s, which reaches %s or may start the game; routes leave it out" % (screen, name, control["to"]), None
	if control.get("to"):
		note = " (%s only)" % " and ".join(control["builds"]) if control.get("builds") else ""
		return "route", "menugo to=" + control["to"] + note, None
	for index, (screen_pattern, control_pattern, kind, how) in enumerate(COVERAGE):
		if fnmatch.fnmatchcase(screen, screen_pattern) and fnmatch.fnmatchcase(name, control_pattern):
			return kind, how, index
	return None, None, None


def audit(ui, screens_table):
	screens = menu_screens(ui)
	python_screens = set(entry["screen"] for entry in screens_table.get("pythonScreens", []))
	rows = []
	problems = []
	won = set()
	for screen in sorted(screens):
		for name, control in sorted(ui["screens"][screen].get("controls", {}).items()):
			kind, how, index = classify(screen, name, control)
			if kind is None:
				problems.append("%s.%s is not in SASPilotMenuAudit.py's table" % (screen, name))
				continue
			won.add(index)
			rows.append({"control": screen + "." + name, "kind": kind, "how": how})
	# <!-- custom: Each screen must be readable on each build: named by a vtable, or a Python screen; a build missing one makes menugo trust its own record there. (Claude code Opus 5.5) -->
	unread = {}
	for build, entry in sorted(screens_table["builds"].items()):
		named = set()
		for names in entry["vtables"].values():
			named.update(names)
		missing = sorted(screens - named - python_screens)
		if missing:
			unread[build] = missing
	unused = ["%s/%s" % (row[0], row[1]) for index, row in enumerate(COVERAGE) if index not in won]
	problems.extend("table row %s classifies no control, as none matches or an earlier row or a route wins" % row for row in unused)
	return rows, unread, problems, screens, python_screens


def routable(ui, build):
	# <!-- custom: The screens menugo's routes reach, which skip a control whose "starts" is "maybe", as Custom Scenario's OK starts a Battle scenario's game instead of opening its Custom Game; the first walk on 2026-12-02 failed on custom_scenario_game for that reason, by design. (Claude code Opus 5.5) -->
	seen = set()
	todo = ["main_menu"]
	while todo:
		name = todo.pop()
		if name in seen or name not in ui["screens"]:
			continue
		seen.add(name)
		# <!-- custom: Nor a control mapped for other builds, which menugo refuses there, such as GOG's Direct IP on Steam (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		todo.extend(control["to"] for control in ui["screens"][name].get("controls", {}).values() if control.get("to") and control.get("starts") != "maybe" and (not control.get("builds") or build in control["builds"]))
	return seen


def walk(pid, screens, python_screens):
	# <!-- custom: Python screens (the Hall of Fame, Replay, Sevopedia) are read through the screen manager rather than the EXE's object; the walk checks them alike. (Claude code Opus 5.5) -->
	env = dict(os.environ)
	env.setdefault("SAS_PILOT_OPERATOR", "SASPilotMenuAudit.py")
	results = []
	# <!-- custom: main_menu is walked again last, to leave the client where it started; that return is not counted as a screen checked (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	for screen in sorted(screens) + ["main_menu"]:
		completed = subprocess.run([sys.executable, CLIENT, "--pid", str(pid), "menugo", "to=" + screen], capture_output=True, text=True, env=env, timeout=300)
		try:
			reply = json.loads(completed.stdout)
		except ValueError:
			results.append({"screen": screen, "ok": False, "error": (completed.stdout + completed.stderr).strip()[-400:]})
			continue
		ok = reply.get("screen") == screen and reply.get("screenIs") in ("read", "readShared")
		results.append({"screen": screen, "ok": ok, "screenIs": reply.get("screenIs"), "steps": len(reply.get("steps", [])), "python": screen in python_screens, "returnToStart": len(results) == len(screens)})
	return results


def main():
	parser = argparse.ArgumentParser(description="List how SASPilot covers each main-menu control in civ4_ui_map.json; fails on a control or screen it does not classify.")
	parser.add_argument("--pid", type=int, help="also walk this client, at the main menu, to every menu screen with menugo and check the EXE's screen read")
	parser.add_argument("--kind", choices=("route", CLICK, COMMAND, OUT, GAP), help="list only this kind of control")
	args = parser.parse_args()
	ui = json.loads((UI_MAPS / "civ4_ui_map.json").read_text(encoding="utf-8"))
	screens_table = json.loads((UI_MAPS / "civ4_menu_screens.json").read_text(encoding="utf-8"))
	rows, unread, problems, screens, python_screens = audit(ui, screens_table)
	counts = {}
	for row in rows:
		counts[row["kind"]] = counts.get(row["kind"], 0) + 1
	result = {"screens": len(screens), "controls": len(rows), "counts": counts, "gaps": [row for row in rows if row["kind"] == GAP], "unreadScreens": unread, "problems": problems}
	if args.kind:
		result["rows"] = [row for row in rows if row["kind"] == args.kind]
	if args.pid:
		env = dict(os.environ)
		env.setdefault("SAS_PILOT_OPERATOR", "SASPilotMenuAudit.py")
		shown = json.loads(subprocess.run([sys.executable, CLIENT, "--pid", str(args.pid), "menuscreen"], capture_output=True, text=True, env=env, timeout=120).stdout)
		build = shown.get("build")
		reachable = routable(ui, build)
		result["build"] = build
		result["notWalked"] = dict((screen, "reached only through a control that may start a game, or mapped for another build than %s" % build) for screen in sorted(screens - reachable))
		result["walk"] = walk(args.pid, screens & reachable, python_screens)
		problems.extend("menugo to=%s: %s" % (entry["screen"], entry.get("error") or "screenIs %s" % entry.get("screenIs")) for entry in result["walk"] if not entry["ok"])
	print(json.dumps(result, indent=1))
	return 1 if problems else 0


if __name__ == "__main__":
	sys.exit(main())
