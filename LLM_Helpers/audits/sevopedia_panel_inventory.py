#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Lists each Sevopedia page's methods that draw a panel, with the drawing calls each uses, to see which panel kinds exist and which use the shared helpers.
# <!-- custom: Written on 2026-12-05 after the move of 15 icon panels onto place_icon_panel (KI#327.2): the user asked whether that was all of them, recalling the religion page, and an agents' file-by-file report had missed what they were not asked about.
# A method counts when it calls addPanel or a place_*_panel helper, and the number printed is of such calls, not of panels drawn, as SevoPediaBuild.placeRequires' two are alternatives; its kind comes from the calls inside it, such as a multilist (addMultiListControlGFC), buttons attached one by one (attachImageButton), a table or text. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

# <!-- custom: Counter counts each method's drawing calls and the kinds; re splits the pages into methods; argparse and sys run the command line. (Claude code Opus 5.5) -->
from collections import Counter
from pathlib import Path
import argparse
import re
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
SEVOPEDIA = REPO_ROOT / "Assets" / "Python" / "Contrib" / "Sevopedia"
CALLS = ("place_icon_panel", "place_image_button_panel", "place_button_label_panel", "addMultiListControlGFC", "attachImageButton", "setImageButtonAt", "addTableControlGFC", "addMultilineText", "attachLabel", "draw_none_text", "addDDSGFC", "addUnitGraphicGFC")
METHOD = re.compile(r"^\tdef (\w+)\(", re.M)


def _kind(calls):
	if calls["place_icon_panel"] or calls["place_image_button_panel"] or calls["place_button_label_panel"]:
		return "helper"
	if calls["addMultiListControlGFC"]:
		return "multilist"
	if calls["attachImageButton"]:
		return "image buttons"
	if calls["addTableControlGFC"]:
		return "table"
	if calls["addMultilineText"] or calls["attachLabel"]:
		return "text"
	return "other"


def inventory():
	rows = []
	for path in sorted(SEVOPEDIA.glob("SevoPedia*.py")):
		text = path.read_text(encoding="latin-1")
		starts = [(match.start(), match.group(1)) for match in METHOD.finditer(text)]
		for index in range(len(starts)):
			(start, name) = starts[index]
			body = text[start:index + 1 < len(starts) and starts[index + 1][0] or len(text)]
			code = "\n".join(line.split("#", 1)[0] for line in body.splitlines())
			calls = Counter(dict((call, code.count(call + "(")) for call in CALLS))
			panels = code.count("addPanel(") + calls["place_icon_panel"] + calls["place_image_button_panel"] + calls["place_button_label_panel"]
			if not panels:
				continue
			rows.append((path.stem, name, panels, _kind(calls), ", ".join("%s %d" % (call, calls[call]) for call in CALLS if calls[call])))
	return rows


def main():
	parser = argparse.ArgumentParser(description="List the Sevopedia pages' panel methods by kind.")
	parser.add_argument("--kind", help="only this kind: helper, multilist, image buttons, table, text or other")
	args = parser.parse_args()
	rows = inventory()
	for (page, method, panels, kind, calls) in rows:
		if args.kind is None or kind == args.kind:
			print("%s.%s\t%d panel call(s)\t%s\t%s" % (page, method, panels, kind, calls))
	totals = Counter(kind for (page, method, panels, kind, calls) in rows)
	print("methods by kind: " + ", ".join("%s %d" % item for item in sorted(totals.items())))
	return 0


if __name__ == "__main__":
	sys.exit(main())
