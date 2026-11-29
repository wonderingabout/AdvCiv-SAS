#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: The city screen's panels each have a module-level collector in CvMainInterface.py, such as collectTradeRouteRows, and collectCityScreen gathers them for SASPilot's 'city'; a new panel's collector left out of it would be missing from 'city' without notice (the user's idea, 2026-11-29).
# Fails when a module-level collect* function there is not called inside collectCityScreen.
# Read with regular expressions, as the file is Python 2. See KI#1113. (Claude code Opus 5.5) -->

# <!-- custom: argparse parses the options, pathlib finds the file, re reads the functions, sys reports the result. (Claude code Opus 5.5) -->
import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[4]
FILE = Path("Assets/Python/Screens/CvMainInterface.py")
GATHERER = "collectCityScreen"
TOP_DEF = re.compile(r"^def (\w+)\(", re.MULTILINE)


def main():
	parser = argparse.ArgumentParser(description="Fail when a module-level collect* function of the city screen is missing from collectCityScreen. See KI#1113.")
	parser.parse_args()
	text = (ROOT / FILE).read_text(encoding="utf-8", errors="replace")
	defs = list(TOP_DEF.finditer(text))
	names = [match.group(1) for match in defs]
	if GATHERER not in names:
		print("FAIL city screen collectors")
		print("  - %s has no module-level %s" % (FILE, GATHERER))
		return 1
	index = names.index(GATHERER)
	start = defs[index].end()
	end = len(text)
	if index + 1 < len(defs):
		end = defs[index + 1].start()
	# <!-- custom: Comments dropped first, so a commented-out call does not count as one; a call may have spaces before its parenthesis (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	body = re.sub(r"#[^\n]*", "", text[start:end])
	missing = [name for name in names if name.startswith("collect") and name != GATHERER and not re.search(r"\b%s\s*\(" % re.escape(name), body)]
	if missing:
		print("FAIL city screen collectors")
		for name in missing:
			print("  - %s: %s is a city screen collector that %s does not call, so SASPilot's 'city' would miss its panel; add it there. See KI#1113." % (FILE, name, GATHERER))
		return 1
	print("PASS city screen collectors (%d gathered)" % len([name for name in names if name.startswith("collect") and name != GATHERER]))
	return 0


if __name__ == "__main__":
	sys.exit(main())
