#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Draws any mod's tech tree from its XML the way our Technology Advisor does: solid lines for required techs, dotted ones where one of several is enough.
# Other mods' own trees show only some prerequisites as arrows, so a screenshot of theirs does not compare with ours (the user's idea, for base AdvCiv, 2026-12-04). See KI#1082.6. (Claude code Opus 5.5) -->

# <!-- custom: argparse reads the options, pathlib and sys find the files and modules, ElementTree reads the techs, Pillow draws. (Claude code Opus 5.5) -->
import argparse
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw, ImageFont

# <!-- custom: art_preview finds the buttons, and make_graph_line_art has the lines' colors. (Claude code Opus 5.5) -->
import art_preview
import make_graph_line_art

REPO = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(REPO / "Assets" / "Python"))
# <!-- custom: The game's own line planner. (Claude code Opus 5.5) -->
import SASGraphPlan

# <!-- custom: The Technology Advisor's sizes at 1920 x 1080. (Claude code Opus 5.5) -->
COLUMN_STEP, ROW_STEP, BOX_WIDTH, BOX_HEIGHT, HEAD, ICON = 252, 42, 181, 56, 8, 48
MARGIN, LEGEND_HEIGHT = 24, 40
# <!-- custom: One dark color per era, in the XML's order, so the eras read apart as they do in game. (Claude code Opus 5.5) -->
ERAS = {"ERA_ANCIENT": "3A2E22", "ERA_CLASSICAL": "24344A", "ERA_MEDIEVAL": "26382A", "ERA_RENAISSANCE": "43262C", "ERA_INDUSTRIAL": "33333A", "ERA_MODERN": "1F3B40", "ERA_FUTURE": "33284A"}
BOX, BOX_EDGE, TEXT = "16202C", "6E86A8", "F0F0F0"


def color(text):
	return tuple(int(text[at:at + 2], 16) for at in (0, 2, 4))


def read_techs(path):
	techs = {}
	for info in ET.parse(path).getroot().iter():
		if info.tag.split("}")[-1] != "TechInfo":
			continue
		fields = {child.tag.split("}")[-1]: child for child in info}
		value = lambda name: (fields[name].text or "").strip()
		if int(value("iGridX")) < 1:
			continue
		lists = {name: [item.text for item in fields[name]] if name in fields else [] for name in ("OrPreReqs", "AndPreReqs")}
		techs[value("Type")] = {"at": (int(value("iGridX")), int(value("iGridY"))), "era": value("Era"), "button": value("Button"), "or": lists["OrPreReqs"], "and": lists["AndPreReqs"]}
	return techs


def draw_line(draw, x, y, length, vertical, dotted, fill):
	step = 10 if dotted else max(1, length)
	for start in range(0, max(1, length), step):
		end = min(length, start + 4) if dotted else length
		box = (x - 1, y + start - 1, x, y + end) if vertical else (x + start - 1, y - 1, x + end, y)
		draw.rectangle(box, fill=fill)


def main():
	parser = argparse.ArgumentParser(description="Draw a mod's tech tree from its XML in the style of AdvCiv-SAS's Technology Advisor.")
	parser.add_argument("mod", help="mod folder name under Beyond the Sword/Mods, or a folder holding Assets")
	parser.add_argument("--out", required=True, type=Path)
	parser.add_argument("--title", help="text at the image's bottom left (default: the folder's name)")
	args = parser.parse_args()
	folder = Path(args.mod) if Path(args.mod).is_dir() else REPO.parent / args.mod
	techs = read_techs(folder / "Assets" / "XML" / "Technologies" / "CIV4TechInfos.xml")
	edges = [(source, name, len(tech["or"]) > 1) for name, tech in techs.items() for source in tech["or"]]
	edges += [(source, name, False) for name, tech in techs.items() for source in tech["and"]]
	places = {name: tech["at"] for name, tech in techs.items()}
	colors = [color(text) for text in make_graph_line_art.COLORS]
	parts, heads, branches, undrawn = SASGraphPlan.planLines(places, edges, COLUMN_STEP, ROW_STEP, BOX_WIDTH, BOX_HEIGHT, HEAD, len(colors))
	columns = max(column for column, _ in places.values())
	bottom = max([(row - 1) * ROW_STEP + BOX_HEIGHT for _, row in places.values()] + [y + (length if vertical else 0) for _, y, length, vertical, _, _ in parts])
	width, height = columns * COLUMN_STEP + MARGIN, bottom + 2 * MARGIN
	image = Image.new("RGB", (width, height + LEGEND_HEIGHT), color(BOX))
	draw = ImageDraw.Draw(image)
	font, small = (ImageFont.truetype("arial.ttf", size) for size in (15, 13))

	# <!-- custom: An era's background runs from its first column to the next era's. (Claude code Opus 5.5) -->
	starts = {}
	for tech in techs.values():
		starts[tech["era"]] = min(starts.get(tech["era"], columns), tech["at"][0])
	ordered = sorted(starts, key=lambda era: starts[era])
	for index, era in enumerate(ordered):
		left = (starts[era] - 1) * COLUMN_STEP + (MARGIN // 2 if index else 0)
		draw.rectangle((left, 0, width, height), fill=color(ERAS.get(era, "2A2A2A")))

	for x, y, length, vertical, dotted, index in parts:
		draw_line(draw, MARGIN + x, MARGIN + y, length, vertical, dotted, colors[index])
	for x, y, index in heads:
		draw.polygon([(MARGIN + x, MARGIN + y - HEAD // 2), (MARGIN + x + HEAD, MARGIN + y), (MARGIN + x, MARGIN + y + HEAD // 2)], fill=colors[index])
	for x, y, index in branches:
		draw.rectangle((MARGIN + x - 3, MARGIN + y - 3, MARGIN + x + 2, MARGIN + y + 2), fill=colors[index])

	roots = (folder / "Assets",) + art_preview.DEFAULT_ROOTS
	archives = [art_preview.FpkArchive(path) for path in tuple(sorted((folder / "Assets").glob("*.FPK"))) + art_preview.DEFAULT_FPKS]
	for name, tech in techs.items():
		x, y = MARGIN + (tech["at"][0] - 1) * COLUMN_STEP, MARGIN + (tech["at"][1] - 1) * ROW_STEP
		draw.rounded_rectangle((x, y, x + BOX_WIDTH, y + BOX_HEIGHT), 6, fill=color(BOX), outline=color(BOX_EDGE))
		# <!-- custom: The atlas cell, as the game takes it: BtS's newer techs, such as Laser, name Corporation.dds before it, so all of them first showed Corporation's button. (Claude code Opus 5.5) -->
		item = tech["button"]
		if item.startswith(","):
			item = ",," + item.split(",", 2)[2]
		_, source, button = art_preview.resolve(item, roots, archives)
		if button is None:
			print("%s: button %s" % (name, source))
		else:
			button = button.convert("RGBA").resize((ICON, ICON), Image.LANCZOS)
			image.paste(button, (x + 4, y + 4), button)
		# <!-- custom: The type's own words, such as TECH_MASS_MEDIA's, so no text file is needed. (Claude code Opus 5.5) -->
		words, lines = name.replace("TECH_", "", 1).replace("_", " ").title().split(), [""]
		for word in words:
			if lines[-1] and draw.textlength(lines[-1] + " " + word, font=small) > BOX_WIDTH - ICON - 14:
				lines.append("")
			lines[-1] = (lines[-1] + " " + word).strip()
		draw.multiline_text((x + ICON + 10, y + BOX_HEIGHT // 2), "\n".join(lines), fill=color(TEXT), font=small, anchor="lm", spacing=2)

	middle = height + LEGEND_HEIGHT // 2
	draw.text((MARGIN, middle), args.title or folder.name, fill=color(TEXT), font=font, anchor="lm")
	x = MARGIN + 400
	for dotted, text in ((False, "Required"), (True, "One of these is enough")):
		draw_line(draw, x, middle, 64, False, dotted, colors[0])
		draw.polygon([(x + 64, middle - 4), (x + 72, middle), (x + 64, middle + 4)], fill=colors[0])
		draw.text((x + 84, middle), text, fill=color(TEXT), font=font, anchor="lm")
		x += 200
	# <!-- custom: A prerequisite in its tech's own column, as two of base AdvCiv's are, has no room for an arrow, so it is written out. (Claude code Opus 5.5) -->
	if undrawn:
		words = lambda name: name.replace("TECH_", "", 1).replace("_", " ").title()
		kinds = {(source, name): dotted for source, name, dotted in edges}
		text = "; ".join("%s %s %s" % (words(source), "is one way to" if kinds[source, name] else "is required for", words(name)) for source, name in undrawn)
		draw.text((x + 60, middle), "No arrow, same column: " + text, fill=color(TEXT), font=font, anchor="lm")
	args.out.parent.mkdir(parents=True, exist_ok=True)
	image.save(args.out, optimize=True)
	print("%d techs, %d prerequisites, not drawn: %s, %d x %d, %s" % (len(techs), len(edges), undrawn or "none", *image.size, args.out))


if __name__ == "__main__":
	main()
