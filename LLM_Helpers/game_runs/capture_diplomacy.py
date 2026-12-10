#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Meets leaders one after another in a game, opens each one's trade screen and saves a screenshot, plus one picture stacking a strip of each, to compare them at a glance.
# Written on 2026-12-03 for the diplomacy screen's header (KI#1082.3), where the order mattered: one leader's text doubled, but only on the first visit after a load, following two others, which single captures had missed. (Claude code Opus 5.5) -->
from __future__ import annotations

# <!-- custom: argparse reads the options, json the client's replies, subprocess runs SASPilotClient.py and desktop_windows.py, sys names this Python, time waits for the screens. (Claude code Opus 5.5) -->
import argparse
import json
import subprocess
import sys
import time
# <!-- custom: Path finds the tools. (Claude code Opus 5.5) -->
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def client(*args):
	return subprocess.run([sys.executable, str(ROOT / "SASPilot" / "SASPilotClient.py"), *[str(a) for a in args]], capture_output=True, text=True, encoding="utf-8", errors="replace")


def checked(*args):
	# <!-- custom: A client command whose failure would make the screenshot show something else than its name says, such as setting an era or a background: a failed one stamped the expected background's fingerprint on a screenshot of another, which CI then accepted (Codex's review, 2026-12-03). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	done = client(*args)
	if done.returncode != 0:
		raise RuntimeError("%s failed: %s" % (" ".join(str(a) for a in args[:2]), (done.stdout + done.stderr).strip()[-400:]))
	return done


def open_screen(pid):
	# <!-- custom: The number of the diplomacy screen shown, or None. (Claude code Opus 5.5) -->
	out = client("diplo", "--pid", pid).stdout
	if "{" not in out:
		return None
	return json.loads(out[out.index("{"):]).get("screen")


def main():
	parser = argparse.ArgumentParser(description="Capture the trade screens of several leaders in a game, in the order given.")
	parser.add_argument("players", type=int, nargs="+", help="player numbers, such as 17 8 1")
	parser.add_argument("--out", type=Path, help="folder for the screenshots, such as 0_player_17.png, and strips.png; --backgrounds has its own")
	target = parser.add_mutually_exclusive_group(required=True)
	target.add_argument("--pid", type=int, help="a running client")
	target.add_argument("--save", help="start Civ4 with this save first, as some faults show only after a load; the client stays open")
	parser.add_argument("--strip", type=int, nargs=4, default=(340, 80, 1200, 140), metavar=("X0", "Y0", "X1", "Y1"), help="the part of each screenshot put into strips.png; the default is the header at 1920 x 1080, in a window with a title bar")
	parser.add_argument("--eras", action="store_true", help="capture each leader in every era, set one by one in the running game, for the backgrounds that follow it; do not save that game")
	parser.add_argument("--backgrounds", action="store_true", help="like --eras, with every background of each era that changed since its screenshot was taken, and write the page showing them all; about 7 minutes for 82")
	parser.add_argument("--only", choices=("pictures", "colors"), help="with --backgrounds, capture only the pictures or only the colors, as when the others are still being drawn")
	args = parser.parse_args()
	if args.out is None and not args.backgrounds:
		parser.error("--out is needed")
	# <!-- custom: Pillow stacks the strips. (Claude code Opus 5.5) -->
	from PIL import Image
	pid = args.pid
	if args.save:
		started = client("start", "--save", args.save)
		if started.returncode != 0:
			parser.exit(1, started.stdout + started.stderr)
		pid = json.loads(started.stdout[started.stdout.index("{"):])["pid"]
	strips = []
	# <!-- custom: --eras needs the game's own era setter, which no SASPilot command offers as it changes the game; the era is put back afterwards.
	# It replaced a restart per try while the era backgrounds were made: the live era and the live defines were enough to see them all (the user's remark, 2026-12-03). (Claude code Opus 5.5) -->
	visits = [(player, era, None) for player in args.players for era in (range(7) if args.eras else (None,))]
	if args.backgrounds:
		# <!-- custom: era_backgrounds lists the pictures.
		# One .jpg each, as the palette's small ones were hard to judge (the user, 2026-12-03). (Claude code Opus 5.5) -->
		sys.path.insert(0, str(ROOT / "LLM_Helpers" / "lib"))
		import era_backgrounds
		args.out = era_backgrounds.CAPTURES
		visits = [(player, era, picture) for player in args.players for (era, name) in enumerate(era_backgrounds.ERA_NAMES) for picture in era_backgrounds.pictures(name) if not era_backgrounds.is_captured(name, picture[1]) and args.only != "colors"]
		# <!-- custom: And each plain color, shown in Ancient with SAS_EXE_P_DYNAM_DIPLO_BG at 1 (the user asked for the colors in the docs too, 2026-12-03). (Claude code Opus 5.5) -->
		visits += [(player, 0, ("color",) + color) for player in args.players for color in era_backgrounds.colors() if not era_backgrounds.is_captured(None, color[1]) and args.only != "pictures"]
	args.out.mkdir(parents=True, exist_ok=True)
	own_eras = {}
	own_backgrounds = {}
	# <!-- custom: The eras and defines are put back in a finally, as a failed capture left the game in another era with a background setting changed (Codex's review, 2026-12-03). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	try:
		capture_all(parser, args, pid, visits, own_eras, own_backgrounds, strips)
	finally:
		for (player, era) in own_eras.items():
			client("py", "gc.getPlayer(%d).setCurrentEra(%s); result = 1" % (player, era), "--pid", pid)
		for (setting, number) in own_backgrounds.items():
			client("py", "gc.setDefineINT('%s', %s); result = 1" % (setting, number), "--pid", pid)
		if own_backgrounds:
			client("py", "gc.onSASLiveDefineOverridesApplied(); result = 1", "--pid", pid)
	if args.backgrounds:
		# <!-- custom: A screenshot whose background was removed or renamed is not deleted here; CI names it. (Claude code Opus 5.5) -->
		era_backgrounds.DOC.write_bytes(era_backgrounds.doc_text())
		print("wrote %d screenshots and %s (pid %d)" % (len(visits), era_backgrounds.DOC.name, pid))
		return 0
	sheet = Image.new("RGB", (strips[0].width, sum(s.height + 6 for s in strips)))
	y = 0
	for strip in strips:
		sheet.paste(strip, (0, y))
		y += strip.height + 6
	sheet.save(args.out / "strips.png")
	print("wrote %d screenshots and strips.png to %s (pid %d)" % (len(strips), args.out, pid))
	return 0


def capture_all(parser, args, pid, visits, own_eras, own_backgrounds, strips):
	# <!-- custom: The visits, apart from main so main can put the game back whatever happens here. (Claude code Opus 5.5) -->
	from PIL import Image
	if args.backgrounds:
		import era_backgrounds
	for (index, (player, era, picture)) in enumerate(visits):
		for _ in range(3):
			screen = open_screen(pid)
			if screen is None:
				break
			client("reply", "comment=EXIT", "screen=%d" % screen, "--pid", pid)
			time.sleep(1)
		if era is not None:
			if player not in own_eras:
				own_eras[player] = checked("py", "result = gc.getPlayer(%d).getCurrentEra()" % player, "--pid", pid).stdout.strip()
			checked("py", "gc.getPlayer(%d).setCurrentEra(%d); result = 1" % (player, era), "--pid", pid)
		if picture is not None:
			bColor = (picture[0] == "color")
			settings = [("SAS_EXE_P_DYNAM_DIPLO_BG", 1 if bColor else 2), (("SAS_EXE_P_DYNAM_DIPLO_COLOR_" if bColor else "SAS_EXE_P_DYNAM_DIPLO_PIC_") + era_backgrounds.ERA_NAMES[era].upper(), picture[-2])]
			for (setting, number) in settings:
				if setting not in own_backgrounds:
					own_backgrounds[setting] = checked("py", "result = gc.getDefineINT('%s')" % setting, "--pid", pid).stdout.strip()
				checked("py", "gc.setDefineINT('%s', %d); result = 1" % (setting, number), "--pid", pid)
			# <!-- custom: The DLL keeps these settings from when it writes the diplomacy patch, no longer reading them as each screen opens (main, 2026-12-09), so the patch is written again, as after a live define override. (Claude code Opus 5.5) -->
			checked("py", "gc.onSASLiveDefineOverridesApplied(); result = 1", "--pid", pid)
		checked("contact", "with=%d" % player, "--pid", pid)
		time.sleep(2)
		screen = open_screen(pid)
		if screen is None:
			parser.exit(1, "player %d did not open a diplomacy screen\n" % player)
		checked("reply", "comment=PROPOSAL", "screen=%d" % screen, "--pid", pid)
		time.sleep(2)
		path = args.out / ("%d_player_%d%s.png" % (index, player, "" if era is None else "_era_%d" % era))
		subprocess.run([sys.executable, str(ROOT / "LLM_Helpers" / "desktop" / "desktop_windows.py"), "screenshot", "--pid", str(pid), "--out", str(path)], check=True)
		if picture is not None:
			# <!-- custom: Only the diplomacy screen, at 1920 x 1080 in a window with a title bar, a little smaller than in game to keep the repository light. (Claude code Opus 5.5) -->
			target = era_backgrounds.color_capture_path(picture[-1]) if picture[0] == "color" else era_backgrounds.capture_path(era_backgrounds.ERA_NAMES[era], picture[-1])
			target.parent.mkdir(parents=True, exist_ok=True)
			Image.open(path).convert("RGB").crop((0, 80, 1535, 1118)).resize((1200, 811), Image.LANCZOS).save(target, quality=85, comment=era_backgrounds.capture_mark(picture[-1]))
			path.unlink()
			continue
		strips.append(Image.open(path).crop(args.strip))


if __name__ == "__main__":
	sys.exit(main())
