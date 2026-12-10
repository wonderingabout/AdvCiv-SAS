#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: runtime Python draws an EXPAND or CLOSE button only through place_expand_button or place_close_button.

# <!-- custom: Until 2026-12-10 five helpers each repeated the EXPAND button's setButtonGFC call and four the CLOSE's, and the religion and civic Favorites' EXPAND sat apart from the others, which the user noticed; both moved into one helper each in _sevopedia_helpers.py.
# A button with either label drawn anywhere else fails, unless the line above carries ci_expanded_panel_button_direct: and a reason.
# Calls stay on one line (python_multiline_calls.py), so a line search finds each one. (Claude code Opus 5.5) -->
import argparse
import re
import sys
from pathlib import Path

# <!-- custom: ci_markers holds the ci_expanded_panel_button_direct: token; lib/ is not on the path of this folder's scripts. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import ci_markers

ROOT = Path(__file__).resolve().parents[4]
FOLDERS = ("Assets/Python", "PrivateMaps")
HELPERS = ("place_expand_button", "place_close_button")
BUTTON_RE = re.compile(r'\bsetButtonGFC\s*\(.*?u?"(EXPAND|CLOSE)"')
DEF_RE = re.compile(r"^def\s+(\w+)")


def check_text(name: str, text: str) -> list[str]:
	failures = []
	function = None
	previous = ""
	for number, line in enumerate(text.splitlines(), 1):
		match = DEF_RE.match(line)
		if match:
			function = match.group(1)
		elif line and not line[0].isspace() and not line.startswith("#"):
			function = None
		code = line.split("#", 1)[0] if not line.lstrip().startswith("#") else ""
		button = BUTTON_RE.search(code)
		if button and function not in HELPERS:
			marker = previous.find(ci_markers.EXPANDED_PANEL_BUTTON_DIRECT)
			if marker < 0 or not previous[marker + len(ci_markers.EXPANDED_PANEL_BUTTON_DIRECT):].strip(" -(>").strip():
				failures.append("%s:%d: %s button drawn directly; call %s, or put %s and a reason on the line above" % (name, number, button.group(1), "place_expand_button" if button.group(1) == "EXPAND" else "place_close_button", ci_markers.EXPANDED_PANEL_BUTTON_DIRECT))
		previous = line
	return failures


def main() -> int:
	parser = argparse.ArgumentParser(description="Check that runtime Python draws EXPAND and CLOSE buttons through their Sevopedia helpers.")
	parser.add_argument("--repo-root", type=Path, default=ROOT)
	args = parser.parse_args()
	failures = []
	count = 0
	for folder in FOLDERS:
		for path in sorted((args.repo_root / folder).rglob("*.py")):
			count += 1
			failures.extend(check_text(path.relative_to(args.repo_root).as_posix(), path.read_bytes().decode("utf-8", errors="replace")))
	if failures:
		print("FAIL Sevopedia EXPAND and CLOSE buttons")
		for failure in failures:
			print("  - " + failure)
		return 1
	print("PASS Sevopedia EXPAND and CLOSE buttons: checked %d Python files" % count)
	return 0


if __name__ == "__main__":
	sys.exit(main())
