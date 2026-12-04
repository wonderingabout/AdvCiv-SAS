#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Takes a whole scrolling page as one image: the tech tree, or the Sevopedia's unit or promotion tree.
# The tech tree's image was merged by hand from screenshots, tedious at each change; the user asked for a tool, as the map previews have (2026-12-04).
# It drags the page's scrollbar, captures each part and joins them where they match. (Claude code Opus 5.5) -->

# <!-- custom: argparse reads the options, json SASPilot's reply, subprocess asks SASPilot to open the page, time lets it draw, and sys and Path find the shared tools. (Claude code Opus 5.5) -->
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

# <!-- custom: numpy compares the parts, and Pillow joins and writes them. (Claude code Opus 5.5) -->
import numpy
from PIL import Image

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "LLM_Helpers" / "desktop"))
# <!-- custom: desktop_windows captures the game's window and drags its scrollbar. (Claude code Opus 5.5) -->
import desktop_windows

IMAGES = REPO / "_1_AdvCiv-SAS" / "Images"
# <!-- custom: Per page: SASPilot's 'uiopen' arguments, whether it scrolls sideways, the page inside a 1920 x 1080 game's window (left, top, right, bottom), a point on the scrollbar's handle at its start, and the image it replaces. (Claude code Opus 5.5) -->
PAGES = {
	**{page: (("name=tech",), True, (11, 155, 1709, 1041), (270, 1053), "advisors/1.5160_tech_tree_merged%s" % image) for page, image in (("tech", "_era_colors.png"), ("tech-white", "_era_colors_white_lines.jpg"), ("tech-old", "_era_colors_old_arrows.jpg"), ("tech-flat", "_flat.jpg"), ("tech-pics", "_era_pics.jpg"))},
	"units": (("name=pedia", "category=PEDIA_UNIT_UPGRADES"), False, (130, 96, 1896, 1058), (1907, 300), "sevopedia/1.731_sevopedia_unit_tree_merged.jpg"),
	"promotions": (("name=pedia", "category=PEDIA_PROMOTION_TREE"), False, (130, 96, 1896, 1058), (1907, 300), "sevopedia/1.732_sevopedia_promotion_tree_merged.jpg"),
}
# <!-- custom: The tech tree's looks, set in the running game as doc_screenshots does: SAS_TECH_UI_ERA_BG's background, SAS_GRAPH_LINE_COLORS_ON and SAS_TECH_UI_PREREQ_LINES_ON (the user's idea, 2026-12-04).
# Not on the inherited beige: it does not scroll with the tree, so the parts joined with seams. (Claude code Opus 5.5) -->
LOOKS = {"tech": (1, 1, 1), "tech-white": (1, 0, 1), "tech-old": (1, 1, 0), "tech-flat": (0, 1, 1), "tech-pics": (2, 1, 1)}
# <!-- custom: The handle moves this far per part, short enough that two parts overlap by over half. (Claude code Opus 5.5) -->
STEP = 200
# <!-- custom: The middle of the screen's title. (Claude code Opus 5.5) -->
AWAY = (960, 112)
# <!-- custom: Run in the game by --no-techs. (Claude code Opus 5.5) -->
NO_TECHS = """
kPlayer = gc.getActivePlayer()
kTeam = gc.getTeam(kPlayer.getTeam())
for iTech in range(gc.getNumTechInfos()):
	if kTeam.isHasTech(iTech):
		kTeam.setHasTech(iTech, False, kPlayer.getID(), False, False)
kPlayer.clearResearchQueue()
result = True
"""
CLIENT = REPO / "SASPilot" / "SASPilotClient.py"


def capture(pid, box):
	path = REPO / "LLM_Helpers" / "outputs" / "merged_screenshot_part.png"
	path.parent.mkdir(exist_ok=True)
	desktop_windows.screenshot(pid, path)
	with Image.open(path) as image:
		part = image.convert("RGB").crop(box)
	path.unlink()
	return part


def moved_by(before, after, sideways):
	# <!-- custom: How many pixels the page moved between two parts: the shift at which they differ least, compared on every fourth row or column. (Claude code Opus 5.5) -->
	first, second = (numpy.asarray(part.convert("L"), dtype=numpy.int16) for part in (before, after))
	if not sideways:
		first, second = first.T, second.T
	first, second = first[::4], second[::4]
	length = first.shape[1]
	scores = [numpy.abs(first[:, shift:] - second[:, :length - shift]).mean() for shift in range(length - 200)]
	return int(numpy.argmin(scores))


def merged(pid, sideways, box, handle):
	parts = [(capture(pid, box), 0)]
	x, y = handle
	while True:
		to = (x + STEP, y) if sideways else (x, y + STEP)
		desktop_windows.drag(pid, x, y, *to)
		# <!-- custom: The pointer leaves the page, so no hover shows, and the handle: a drag starting where the last one ended moved nothing. (Claude code Opus 5.5) -->
		desktop_windows.hover(pid, *AWAY)
		time.sleep(1.0)
		part = capture(pid, box)
		shift = moved_by(parts[-1][0], part, sideways)
		print("part %d: moved %d px" % (len(parts) + 1, shift))
		if shift == 0:
			break
		parts.append((part, parts[-1][1] + shift))
		x, y = to
	width, height = parts[0][0].size
	size = (parts[-1][1] + width, height) if sideways else (width, parts[-1][1] + height)
	result = Image.new("RGB", size)
	for part, at in parts:
		result.paste(part, (at, 0) if sideways else (0, at))
	return result


# <!-- custom: Sets the look and returns the one before, to put back: it had put back the default, whatever the game had (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def set_look(pid, look):
	code = "import SASSessionTunables; result = {'was': [SASSessionTunables.SAS_TECH_UI_ERA_BG, SASSessionTunables.SAS_GRAPH_LINE_COLORS_ON, SASSessionTunables.SAS_TECH_UI_PREREQ_LINES_ON]}; (SASSessionTunables.SAS_TECH_UI_ERA_BG, SASSessionTunables.SAS_GRAPH_LINE_COLORS_ON, SASSessionTunables.SAS_TECH_UI_PREREQ_LINES_ON) = (%d, %d, %d)" % tuple(look)
	reply = subprocess.run([sys.executable, str(CLIENT), "--compact", "--pid", str(pid), "py", code], check=True, stdout=subprocess.PIPE, text=True, encoding="utf-8").stdout
	return json.loads([line for line in reply.splitlines() if line.startswith("{")][-1])["was"]


def main():
	parser = argparse.ArgumentParser(description="Take a whole scrolling page of a running 1920 x 1080 game as one image. For the tech tree, start a new game, so no tech is known: SASPilotClient.py start --map Pangaea --resolution 1920 1080")
	parser.add_argument("pages", nargs="+", choices=sorted(PAGES))
	parser.add_argument("--pid", type=int, required=True)
	parser.add_argument("--out", type=Path, help="write one page here instead of over its image in the docs")
	parser.add_argument("--no-techs", action="store_true", help="first take away the player's techs and empty the research queue, for a tree in one color; only for a throwaway game")
	args = parser.parse_args()
	if args.out and len(args.pages) > 1:
		parser.error("--out takes one page")
	if args.no_techs:
		subprocess.run([sys.executable, str(CLIENT), "--pid", str(args.pid), "py", NO_TECHS], check=True, stdout=subprocess.DEVNULL)
	for name in args.pages:
		opened, sideways, box, handle, image = PAGES[name]
		before = set_look(args.pid, LOOKS[name]) if name in LOOKS else None
		try:
			subprocess.run([sys.executable, str(CLIENT), "--pid", str(args.pid), "uiopen", *opened], check=True, stdout=subprocess.DEVNULL)
			time.sleep(2.0)
			out = args.out or IMAGES / image
			result = merged(args.pid, sideways, box, handle)
			# <!-- custom: Full color: 256 colors changed the lines' own, which tell them apart.
			# quality and subsampling keep a .jpg's thin lines sharp; a .png ignores both. (Claude code Opus 5.5) -->
			result.save(out, optimize=True, quality=93, subsampling=0)
			print("%s: %d x %d, %s" % (name, *result.size, out))
		finally:
			if before:
				set_look(args.pid, before)


if __name__ == "__main__":
	main()
