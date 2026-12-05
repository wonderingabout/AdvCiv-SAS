#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Captures Sevopedia pages through SASPilot, a PNG and the drawn widgets of each, and compares two such captures, to check that a refactor of the pages' drawing changed nothing.
# <!-- custom: Written for moving the Sevopedia pages' own icon panels onto place_icon_panel (2026-12-05): about 33 panels on 13 pages, each a hand-written loop, which a screenshot by eye could not check page by page.
# The widgets are compared without their names, which come from a running counter (getNextWidgetName) and shift when a helper creates its widgets in another order, while their method, area, text, widget type, data and multi-list items must stay the same.
# Pixels are compared too, but a page's animated unit, building or leader graphic changes between captures, so the report lists each changed box for a look rather than failing on any pixel. (Claude code Opus 5.5) -->

# <!-- custom: Counter compares the widget keys as multisets; subprocess runs SASPilotClient; json reads its replies; time waits for a page to settle; Pillow, imported where it is used, compares the screenshots. (Claude code Opus 5.5) -->
from pathlib import Path
from collections import Counter
import argparse
import json
import subprocess
import sys
import time

# <!-- custom: desktop_windows captures the game window; SASPilotClient opens the pages and reads their widgets. (Claude code Opus 5.5) -->
REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "LLM_Helpers" / "desktop"))
CLIENT = REPO_ROOT / "SASPilot" / "SASPilotClient.py"

# <!-- custom: Items whose pages fill the most panels, one or more per Sevopedia page that drew its own icon panels; --per-kind samples every kind instead. (Claude code Opus 5.5) -->
DEFAULT_ITEMS = ("UNIT_ZULU_IMPI", "UNIT_WORKER", "UNIT_SETTLER", "UNIT_GREAT_GENERAL", "BUILDING_LIBRARY", "BUILDING_PALACE", "BUILDING_JEWISH_TEMPLE", "BUILDING_JEWISH_SHRINE", "BUILDING_PYRAMID", "BUILDING_NATIONAL_EPIC", "RELIGION_JUDAISM", "RELIGION_CHRISTIANITY", "BONUS_IRON", "BONUS_WHEAT", "BONUS_GEMS", "FEATURE_FOREST", "FEATURE_JUNGLE", "FEATURE_FLOOD_PLAINS", "TERRAIN_GRASS", "TERRAIN_COAST", "PROMOTION_COMBAT1", "PROMOTION_BLITZKRIEG", "PROMOTION_MEDIC2", "EVENTTRIGGER_FOREST_FIRE", "EVENTTRIGGER_HAPPY_HUNTING", "BUILD_FARM", "BUILD_MINE", "TRAIT_AGGRESSIVE", "ROUTE_ROAD", "ROUTE_RAILROAD", "CIVIC_SLAVERY", "PROJECT_APOLLO_PROGRAM", "PROJECT_SS_CASING")

# <!-- custom: The Sevopedia kinds SASPilot's 'types' lists, as its error for an unknown kind names them. (Claude code Opus 5.5) -->
KINDS = ("TECH_", "UNIT_", "UNITCOMBAT_", "PROMOTION_", "BUILDING_", "PROJECT_", "SPECIALIST_", "TERRAIN_", "FEATURE_", "BONUS_", "IMPROVEMENT_", "ROUTE_", "BUILD_", "CIVILIZATION_", "LEADER_", "TRAIT_", "CIVIC_", "RELIGION_", "CORPORATION_", "CONCEPT_", "VOTE_", "EVENTTRIGGER_", "ERA_")


# <!-- custom: count items of each kind, spread evenly over its list, the first and last included, so every page type is captured, the ones with empty panels too; added when the second template, for image-button panels, reached 16 pages (2026-12-05). (Claude code Opus 5.5) -->
def sample_items(pid, count):
	items = []
	for kind in KINDS:
		types = client(pid, "types", "kind=%s" % kind)
		if len(types) <= count:
			items += types
			continue
		picks = sorted(set([index * (len(types) - 1) // (count - 1) for index in range(count)]))
		items += [types[index] for index in picks]
	return items


def client(pid, *words):
	command = [sys.executable, str(CLIENT)] + (["--pid", str(pid)] if pid else []) + list(words)
	done = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
	if done.returncode != 0:
		raise RuntimeError("%s failed: %s" % (" ".join(words), (done.stderr or done.stdout).strip()[:400]))
	return json.loads(done.stdout)


# <!-- custom: A widget's own fields and its parent's, without the names, which come from the running counter; a multi-list's buttons come from 'uiitems', as 'uiwidgets' gives only their count. (Claude code Opus 5.5) -->
def widget_keys(pid, widgets):
	by_name = dict((entry["name"], entry) for entry in widgets)

	def own(entry):
		return [entry.get(field) for field in ("method", "area", "text", "widget", "data1", "data2", "about", "hidden")]
	keys = []
	for entry in widgets:
		parent = by_name.get(entry.get("attachTo"))
		items = None
		if entry.get("method", "").startswith("addMultiList"):
			items = [(item.get("widget"), item.get("data1"), item.get("data2"), item.get("about")) for item in client(pid, "uiitems", "screen=PEDIA_MAIN", "widget=%s" % entry["name"])["items"]]
		keys.append(json.dumps([own(entry), parent and own(parent), items], sort_keys=True))
	return sorted(keys)


def capture(pid, items, out, settle):
	# <!-- custom: Imported here, as only a capture needs the game window; compare runs without it. (Claude code Opus 5.5) -->
	import desktop_windows
	out.mkdir(parents=True, exist_ok=True)
	if not pid:
		pid = client(None, "list")[0]
	hwnd = desktop_windows.find_window(pid)
	(left, top) = desktop_windows.client_offset(pid)
	skipped = []
	for item in items:
		try:
			client(pid, "uiopen", "name=pedia", "item=%s" % item)
		except RuntimeError as error:
			print("SKIP %s: %s" % (item, error))
			skipped.append(item)
			continue
		time.sleep(settle)
		widgets = client(pid, "uiwidgets", "screen=PEDIA_MAIN")["widgets"]
		(out / (item + ".json")).write_text(json.dumps(widget_keys(pid, widgets), indent=0), encoding="utf-8")
		image = desktop_windows.print_window_image(hwnd).convert("RGB")
		image.crop((left, top, left + 1920, top + 1080) if image.width >= left + 1920 else (left, top, image.width, image.height)).save(str(out / (item + ".png")))
		print("captured %s (%d widgets)" % (item, len(widgets)))
	return skipped


def changed_boxes(before, after, cell=40):
	# <!-- custom: Pillow's difference of two screenshots gives the changed pixels, boxed per 40 px cell. (Claude code Opus 5.5) -->
	from PIL import ImageChops
	difference = ImageChops.difference(before, after).convert("L").point(lambda value: 255 if value > 24 else 0)
	boxes = []
	for y in range(0, difference.height, cell):
		for x in range(0, difference.width, cell):
			if difference.crop((x, y, x + cell, y + cell)).getbbox():
				boxes.append((x, y))
	return boxes


def compare(first, second):
	from PIL import Image
	problems = 0
	# <!-- custom: Both folders must hold the same pages, each with its PNG, and at least one: Codex's review saw that an empty or partial first capture compared as a pass, as only its own pages were visited. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	pages = sorted(set(path.stem for path in first.glob("*.json")) | set(path.stem for path in second.glob("*.json")))
	if not pages:
		print("NO PAGES in either folder")
		return 1
	for page in pages:
		if not [folder for folder in (first, second) if not ((folder / (page + ".json")).exists() and (folder / (page + ".png")).exists())]:
			continue
		print("MISSING %s in one of the folders, its widgets or its picture" % page)
		problems += 1
	for path in sorted(first.glob("*.json")):
		other = second / path.name
		if not other.exists():
			print("MISSING %s in %s" % (path.stem, second))
			problems += 1
			continue
		(old, new) = (json.loads(path.read_text(encoding="utf-8")), json.loads(other.read_text(encoding="utf-8")))
		# <!-- custom: As multisets, so a page that loses one of two identical widgets counts, which a membership test missed (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		gone = list((Counter(old) - Counter(new)).elements())
		added = list((Counter(new) - Counter(old)).elements())
		image_path = path.with_suffix(".png")
		boxes = changed_boxes(Image.open(str(image_path)), Image.open(str(second / image_path.name))) if image_path.exists() and (second / image_path.name).exists() else []
		if gone or added:
			problems += 1
			print("WIDGETS %s: %d gone, %d added" % (path.stem, len(gone), len(added)))
			for entry in gone[:6]:
				print("  - " + entry[:300])
			for entry in added[:6]:
				print("  + " + entry[:300])
		if boxes:
			xs = [x for (x, y) in boxes]
			ys = [y for (x, y) in boxes]
			print("PIXELS %s: %d changed 40 px cells within x %d-%d, y %d-%d (an animated graphic changes too)" % (path.stem, len(boxes), min(xs), max(xs) + 40, min(ys), max(ys) + 40))
		if not gone and not added and not boxes:
			print("SAME %s" % path.stem)
	return problems


def main():
	parser = argparse.ArgumentParser(description="Capture Sevopedia pages through SASPilot, or compare two captures.")
	parser.add_argument("action", choices=("capture", "compare"))
	parser.add_argument("folders", nargs="+", type=Path, help="capture: the output folder; compare: the two folders")
	parser.add_argument("--pid", type=int)
	parser.add_argument("--items", help="comma-separated item types, else a default set covering the pages with icon panels")
	parser.add_argument("--per-kind", type=int, help="sample this many items of every Sevopedia kind instead of the default set")
	parser.add_argument("--settle", type=float, default=1.0, help="seconds to wait after opening a page before reading it")
	args = parser.parse_args()
	if args.action == "capture":
		items = args.items and args.items.split(",") or DEFAULT_ITEMS
		if args.per_kind:
			items = sample_items(args.pid, max(2, args.per_kind))
		skipped = capture(args.pid, items, args.folders[0], args.settle)
		if skipped:
			print("FAIL %d pages not captured: %s" % (len(skipped), ", ".join(skipped)))
			return 1
		return 0
	if len(args.folders) != 2:
		parser.error("compare takes two folders")
	problems = compare(args.folders[0], args.folders[1])
	print("%d pages with widget changes" % problems)
	return problems and 1 or 0


if __name__ == "__main__":
	sys.exit(main())
