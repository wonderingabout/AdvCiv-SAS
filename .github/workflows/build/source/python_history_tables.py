#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: tables that grow with the game's history are hidden while they fill, and a screen with its own minimap is never kept alive after closing.
# <!-- custom: The EXE takes about twice as long to fill a table that is shown, so the Battles, Timeline and Changes tabs took up to 2.4 s to open late in a game, and a new tab built on such a history would too (the user's idea, 2026-12-04).
# A hidden table must be shown again in the same function, or the tab would stay empty.
# setPersistent(True) on the Military Advisor, to keep its Battles table, broke the minimap of its Map tab, and nothing but a comment kept it from coming back. See KI#129 and KI#129.2. (Claude code Opus 5.5) -->

# <!-- custom: argparse, pathlib and sys run the check, re finds the functions and calls. (Claude code Opus 5.5) -->
from pathlib import Path
import argparse
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))

# <!-- custom: The repository root, and the folders the game runs Python from. (Claude code Opus 5.5) -->
from runtime_python import RUNTIME_PYTHON_DIRS
from xml_defines import get_default_repo_root

# <!-- custom: The calls whose lists grow with each turn, so their tables do too: the battle and change histories, and the replay's messages. (Claude code Opus 5.5) -->
HISTORY_CALL = re.compile(r"\b(?:get\w*History\w*|buildTimelineCache|getTimelineRecords|getReplayMessage\w*|SASBattleHistory\.get\w+)\(")
TABLE_ROW = re.compile(r"\b(?:appendTableRow|setTableNumRows|add\w*TableRow)\b")
FUNCTION = re.compile(r"(?m)^([ \t]*)def (\w+)\(")


# <!-- custom: The file without whole-line comments, so a comment naming setPersistent(True), as the Military Advisor's does, is not taken for the call. (Claude code Opus 5.5) -->
def code_lines(text):
	return "\n".join("" if line.lstrip().startswith("#") else line for line in text.splitlines())


def table_errors(path, text):
	errors = []
	code = code_lines(text)
	if re.search(r"\.initMinimap\(", code):
		for match in re.finditer(r"\.setPersistent\(\s*(?:True|1)\s*\)", code):
			errors.append("%s:%d: a screen with its own minimap must not be setPersistent(True), which left the minimap blank after reopening (KI#129)" % (path, code.count("\n", 0, match.start()) + 1))
	starts = list(FUNCTION.finditer(code))
	for (index, start) in enumerate(starts):
		end = starts[index + 1].start() if index + 1 < len(starts) else len(code)
		body = code[start.end():end]
		if not TABLE_ROW.search(body) or "addTableControlGFC" not in body or not HISTORY_CALL.search(body):
			continue
		line = code.count("\n", 0, start.start()) + 1
		hidden = re.findall(r"\.hide\(([^()]+)\)", body)
		if not hidden:
			errors.append("%s:%d: %s fills a table from the game's history; hide it before its rows are added and show it after, as drawBattleHistory does (KI#129.2)" % (path, line, start.group(2)))
		for table in hidden:
			if not re.search(r"\.hide\(%s\)[\s\S]*\.show\(%s\)" % (re.escape(table), re.escape(table)), body):
				errors.append("%s:%d: %s hides %s and does not show it again, which leaves it empty on screen" % (path, line, start.group(2), table))
	return errors


def main():
	parser = argparse.ArgumentParser(description="Check that history tables are hidden while they fill and that no screen with a minimap is persistent.")
	parser.add_argument("--repo-root", type=Path, default=get_default_repo_root())
	args = parser.parse_args()
	root = args.repo_root.resolve()
	errors = []
	for folder in RUNTIME_PYTHON_DIRS:
		for path in sorted((root / folder).rglob("*.py")):
			errors += table_errors(path.relative_to(root).as_posix(), path.read_text(encoding="utf-8", errors="replace"))
	for error in errors:
		print("ERROR: " + error)
	print("%s history tables and minimap screens%s" % (("FAIL", " (%d)" % len(errors)) if errors else ("PASS", "")))
	return 1 if errors else 0


if __name__ == "__main__":
	sys.exit(main())
