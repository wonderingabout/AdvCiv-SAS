# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: Retakes the docs' screenshots listed in doc_screenshots.json: one Civ4 client per save role, each screen opened and each tab pressed by name through SASPilot, then Civ4's own Print Screen through SASPilotClient.py shot, written over the image in _1_AdvCiv-SAS/Images.
# Written on 2026-11-21 after the 31 advisor screenshots were retaken by hand-written scripts when the commerce sliders' default background changed; the user asked for the list and the runner so the next retake is one command. (Claude code Opus 5.5) -->
from __future__ import annotations

# <!-- custom: argparse for options, fnmatch for --only, json for the list and the replies, subprocess to call SASPilotClient.py, time to let a screen draw. (Claude code Opus 5.5) -->
import argparse
import fnmatch
import json
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CLIENT = REPO / "SASPilot" / "SASPilotClient.py"
LIST = Path(__file__).resolve().parent / "doc_screenshots.json"
# <!-- custom: desktop_windows moves the real pointer for a hover: SASPilot's uihover reads a tooltip's text, but only a pointer over the widget makes the game draw it, and the Relations tab's attitude breakdown is part of what its screenshot shows (the user, 2026-11-21). (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "desktop"))
import desktop_windows
# <!-- custom: SASPilotClient finds the log that names the open save. (Claude code Opus 5.5) -->
sys.path.insert(0, str(REPO / "SASPilot"))
import SASPilotClient
IMAGES = REPO / "_1_AdvCiv-SAS" / "Images"


# <!-- custom: Renamed on 2026-12-04 from the plain nickname; see retired_names.md. (Claude code Opus 5.5) -->
def saspilot(*args: str, timeout: float = 120.0) -> dict:
	result = subprocess.run([sys.executable, str(CLIENT), "--compact"] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
	lines = [line for line in result.stdout.splitlines() if line.startswith("{") or line.startswith("[")]
	if result.returncode != 0 or not lines:
		raise RuntimeError("SASPilotClient.py %s failed: %s" % (" ".join(args), (result.stderr or result.stdout).strip()[-600:]))
	return json.loads(lines[-1])


# <!-- custom: A save can open on an AI's diplomacy screen, such as Ewuare asking us to convert, which blocks the advisors: answer it as a player who declines, then leave (2026-11-21). (Claude code Opus 5.5) -->
def clear_diplomacy() -> None:
	for _ in range(8):
		screen = saspilot("diplo")
		if not screen.get("open"):
			return
		comments = [reply["comment"] for reply in screen.get("replies", [])]
		pick = [c for c in comments if c.endswith("NO_CONVERT")] or [c for c in comments if c.endswith("EXIT")] or [c for c in comments if "NEVERMIND" in c] or comments
		saspilot("reply", "screen=%s" % screen["screen"], "comment=%s" % pick[0])
	raise RuntimeError("a diplomacy screen stayed open after 8 replies")


# <!-- custom: A shot's "sliders" and "scoreboard" keys set the main interface's background styles, whose widgets redraw on these dirty bits. (Claude code Opus 5.5) -->
STYLES = (("scoreboard", "CvScreensInterface.mainInterface", "iScoreBgStyleLevel"), ("sliders", "CvScreensInterface.mainInterface", "iCommerceBgStyleLevel"))


def set_in_game(holder: str, name: str, value):
	# <!-- custom: Returns the value before; %r, as a style not chosen yet is None. (Claude code Opus 5.5) -->
	if holder == "SASSessionTunables":
		return saspilot("tunable", "name=%s" % name, "value=%s" % value)["was"]
	code = "import %s; result = {'was': %s.%s}; %s.%s = %r" % (holder.split(".")[0], holder, name, holder, name, value)
	if "mainInterface" in holder:
		code += "; CyInterface().setDirty(InterfaceDirtyBits.Score_DIRTY_BIT, True); CyInterface().setDirty(InterfaceDirtyBits.GameData_DIRTY_BIT, True); CyInterface().setDirty(InterfaceDirtyBits.PercentButtons_DIRTY_BIT, True)"
	return saspilot("py", code)["was"]


def open_screens() -> list:
	return saspilot("uistate").get("openScreens", [])


def cursor_pos() -> tuple:
	point = desktop_windows.wt.POINT()
	desktop_windows.USER32.GetCursorPos(desktop_windows.ctypes.byref(point))
	return point.x, point.y


# <!-- custom: One shot, refused when a person used the mouse meanwhile: the user moving it during the first run clicked a city open, so two shots showed its city screen's panels instead of the map (2026-11-21).
# It waits until nobody has touched the keyboard or mouse for 2 seconds, puts the pointer on the shot's hover point or, without one, in the title bar where it draws no tooltip, takes the shot, then checks that the pointer has not moved and that only this screen is open, without a city screen.
# Returns False to have it taken again. (Claude code Opus 5.5) -->
# <!-- custom: With background, a shot without a hover leaves the pointer and focus alone: the user working elsewhere stopped the Technology Advisor's retake after 3 attempts (2026-12-03). (Claude code Opus 5.5) -->
def take_shot(pid: int, shot: dict, background: bool) -> bool:
	# <!-- custom: A pointer over the game would draw a tooltip into the shot, as Assembly Line's once did, so it then waits for the user to pause and moves the pointer as usual. (Claude code Opus 5.5) -->
	(left, top, right, bottom) = desktop_windows.window_rect(desktop_windows.find_window(pid))
	(x, y) = cursor_pos()
	background = background and not shot.get("hover") and not (left <= x < right and top <= y < bottom)
	if not background:
		desktop_windows.wait_for_idle_user(2.0, 600.0)
	# <!-- custom: A shot can have the commerce sliders' blue background, style 2, the scoreboard's solid one, style 1, and Python settings of its own, such as SAS_TECH_UI_ERA_BG, set in the running client before the screen opens: the Technology Advisor's five screenshots differ only by these (2026-12-03). (Claude code Opus 5.5) -->
	# <!-- custom: The settings as they were, put back after the shot: the Technology Advisor's plain mode stayed on in the open game, and the user thought the era colors were gone (2026-12-04).
	# Opening the screen is inside the try, so a failure there puts them back too (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	before = []
	screen = []
	names_before = {}
	try:
		for key, holder, name in STYLES:
			if shot.get(key) is not None:
				before.append((holder, name, set_in_game(holder, name, shot[key])))
		for name, value in shot.get("session", {}).items():
			before.append(("SASSessionTunables", name, set_in_game("SASSessionTunables", name, value)))
		# <!-- custom: "yourdetails" renames our player first, as the Details tab's shots show our own names beside the Sevopedia's (2026-12-05).
		# The rename changes the loaded game only, not the save, but put back in finally all the same: a later shot of the same save, or the game --reuse leaves open, kept the shot's names (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if shot.get("yourdetails"):
			current = saspilot("yourdetails")
			names_before = dict([(arg, current[key]) for arg, key in (("leadername", "leaderName"), ("civdesc", "civDescription"), ("civshort", "civShortDesc"), ("civadj", "civAdjective"))])
			saspilot("yourdetails", *["%s=%s" % (key, value) for key, value in sorted(shot["yourdetails"].items())])
		# <!-- custom: "city" opens a city's screen, which is not one uiopen opens, so the two city screenshots were taken by hand until 2026-12-04. (Claude code Opus 5.5) -->
		if shot.get("city"):
			saspilot("uiselect", "city=%s" % shot["city"])
		else:
			# <!-- custom: "page" names what to open on that screen, such as item=PROJECT_SS_ENGINE in the Sevopedia. (Claude code Opus 5.5) -->
			saspilot("uiopen", "name=%s" % shot["open"], *shot.get("page", []))
		time.sleep(1.0)
		screen = open_screens()
		if len(screen) != 1 and not shot.get("city"):
			raise RuntimeError("%s: expected one open screen after uiopen %s, found %s" % (shot["image"], shot["open"], screen))
		# <!-- custom: "widget:NAME" presses a widget by name, for a button with no text, such as the Info screen Wonders tab's Projects icon (ProjectsWidget). (Claude code Opus 5.5) -->
		for text in shot.get("press", []):
			if text.startswith("widget:"):
				saspilot("uipress", "widget=%s" % text[len("widget:"):], "screen=%s" % screen[0])
			else:
				saspilot("uipress", "text=%s" % text, "screen=%s" % screen[0])
			time.sleep(1.0)
		# <!-- custom: "type" is typed after the page opens, as into the Sevopedia's search bar; the arrow keys then highlight the page's row in the found list.
		# On the last row Down stays and Up leaves it, so Down then comes back (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if shot.get("type"):
			item = saspilot("uistate")["pedia"]["item"]
			for keys in ("text=%s" % shot["type"], "keys=down", "keys=up"):
				saspilot("uitype", keys)
				time.sleep(1.0)
			if saspilot("uistate")["pedia"]["item"] != item:
				saspilot("uitype", "keys=down")
				time.sleep(1.0)
		# <!-- custom: Wheel notches over the screen's largest list or scroll panel, undone after the shot, as the Technology Advisor keeps its place. (Claude code Opus 5.5) -->
		# <!-- custom: "arrow" clicks a table's scroll arrow instead, as the Sevopedia's tables take no posted wheel. (Claude code Opus 5.5) -->
		arrow = ["arrow=1"] if shot.get("arrow") else []
		if shot.get("wheel"):
			saspilot("uiwheel", "clicks=%d" % shot["wheel"], *arrow)
			time.sleep(1.0)
		# <!-- custom: Bring the window forward before placing the pointer: shot's Print Screen otherwise did it by clicking the title bar at 640, 12, which moved the pointer and failed the check below on every attempt. (Claude code Opus 5.5) -->
		if not background:
			desktop_windows.bring_to_front(desktop_windows.find_window(pid), pid)
		if shot.get("hover"):
			dx, dy = desktop_windows.client_offset(pid)
			expected = desktop_windows.hover(pid, shot["hover"][0] + dx, shot["hover"][1] + dy)
			time.sleep(1.5)
		elif not background:
			expected = desktop_windows.hover(pid, 200, 10)
		reply = saspilot("shot", "out=%s" % (IMAGES / shot["image"]), "window=%d" % background)
		state = saspilot("uistate")
		cursor = cursor_pos()
		if background:
			expected = cursor
		ok = cursor == tuple(expected) and state.get("openScreens") == screen and bool(state.get("cityScreen")) == bool(shot.get("city"))
		if not ok:
			print("  %s: pointer %s (put at %s), open screens %s (expected %s), city screen %s" % (shot["image"], cursor, tuple(expected), state.get("openScreens"), screen, state.get("cityScreen")))
		if ok:
			print("  %s <- %s" % (shot["image"], Path(reply["shot"]).name))
		if shot.get("wheel"):
			saspilot("uiwheel", "clicks=%d" % -shot["wheel"], *arrow)
		for text in shot.get("undo", []):
			saspilot("uipress", "text=%s" % text, "screen=%s" % screen[0])
			time.sleep(0.5)
	finally:
		for holder, name, value in before:
			set_in_game(holder, name, value)
		if names_before:
			saspilot("yourdetails", *["%s=%s" % (key, value) for key, value in sorted(names_before.items())])
		if not background:
			desktop_windows.hover(pid, 200, 10)
		if screen and screen[0] in open_screens():
			saspilot("uipress", "text=exit", "screen=%s" % screen[0])
			time.sleep(0.5)
		if saspilot("uistate").get("cityScreen"):
			saspilot("uiselect", "close=1")
	return ok


def run_save(role: str, save: dict, shots: list, resolution: list, dry_run: bool, background: bool, switch_only: bool) -> list:
	done = []
	print("save %s: %s, %d shot(s)" % (role, save["file"], len(shots)))
	if dry_run:
		return [shot["image"] for shot in shots]
	# <!-- custom: A second resolution on the same save switches in the open client, where the first version launched Civ4 again (the user, 2026-12-03). (Claude code Opus 5.5) -->
	if switch_only:
		saspilot("resolution", "size=%dx%d" % tuple(resolution))
	else:
		# <!-- custom: An open client is reused: 'start' loads the save in it and switches the resolution. (Claude code Opus 5.5) -->
		saspilot("--resolution", str(resolution[0]), str(resolution[1]), "--save", save["file"], "start", timeout=600.0)
		clear_diplomacy()
	pid = saspilot("list")[0]
	for shot in shots:
		for attempt in range(3):
			if take_shot(pid, shot, background):
				done.append(shot["image"])
				break
			print("  %s: the mouse moved or the screen changed during the shot; taking it again" % shot["image"])
		else:
			raise RuntimeError("%s: the mouse kept moving or the screen kept changing during 3 attempts" % shot["image"])
	errors = saspilot("pyerrors")
	if errors.get("lines"):
		raise RuntimeError("Python errors while shooting on %s: %s" % (role, errors["lines"][:5]))
	return done


def main() -> int:
	parser = argparse.ArgumentParser(description="Retake the docs' screenshots listed in doc_screenshots.json with Civ4's own Print Screen, one client per save role. Images are overwritten in place; review them with git diff before staging.")
	parser.add_argument("--only", help="only images whose name matches this pattern, such as '*military*'")
	parser.add_argument("--save", help="only this save role, such as t201")
	parser.add_argument("--list", action="store_true", help="print the list, with what it does not cover yet, and exit")
	parser.add_argument("--dry-run", action="store_true", help="say which shots would be taken on which save, without starting Civ4")
	parser.add_argument("--background", action="store_true", help="draw the window itself, without its focus or the pointer, so you can keep working; shots with a hover still need both")
	parser.add_argument("--reuse", action="store_true", help="use the open client, as it is when it holds the shots' save; another is loaded in it")
	args = parser.parse_args()
	data = json.loads(LIST.read_text(encoding="utf-8"))
	shots = [s for s in data["shots"] if (not args.only or fnmatch.fnmatch(s["image"], args.only)) and (not args.save or s["save"] == args.save)]
	if args.list:
		for shot in shots:
			print("%-6s %-18s %-44s %s" % (shot["save"], shot.get("open") or "city", shot["image"], " > ".join(shot.get("press", []))))
			print("       shows %s" % shot.get("shows", "?"))
		print("\nnot covered yet:")
		for line in data.get("notCovered", []):
			print("- " + line)
		return 0
	missing = [role for role in set(s["save"] for s in shots) if role not in data["saves"]]
	if missing:
		raise SystemExit("unknown save role(s): %s" % ", ".join(missing))
	# <!-- custom: --reuse shoots the open game, so it must be the one save the shots ask for: several would have written the wrong game's pictures over the others' (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.reuse and not args.dry_run:
		roles = set(s["save"] for s in shots)
		if len(roles) != 1:
			raise SystemExit("--reuse takes shots of one save, not of %s; narrow them with --save or --only" % ", ".join(sorted(roles)))
		save = data["saves"][roles.pop()]["file"]
		# <!-- custom: The last load in SASPilot's log tells which save is open, while the process's launch arguments did not know a save loaded later; a load by hand since then raises the game's count of loads (Codex's review).
		# Another save is loaded in the open client, where this had refused and an agent then closed Civ4 for it (2026-12-04). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		log = SASPilotClient.log_path(saspilot("list")[0])
		games = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if '"kind": "game"' in line]
		if not games or save not in str(games[-1]["args"].get("save")) or games[-1]["args"].get("loads") != saspilot("ping")["loads"]:
			print("%s is not open; loading it" % save)
			args.reuse = False
	done = []
	for role in data["saves"]:
		# <!-- custom: A shot can ask for another resolution, such as 3840 x 2160, which takes a client of its own. (Claude code Opus 5.5) -->
		group = [s for s in shots if s["save"] == role]
		for index, resolution in enumerate(sorted(set(tuple(s.get("resolution", data["resolution"])) for s in group))):
			done += run_save(role, data["saves"][role], [s for s in group if tuple(s.get("resolution", data["resolution"])) == resolution], list(resolution), args.dry_run, args.background, args.reuse or index > 0)
	print("%d screenshot(s) %s" % (len(done), "planned" if args.dry_run else "retaken"))
	return 0


if __name__ == "__main__":
	sys.exit(main())
