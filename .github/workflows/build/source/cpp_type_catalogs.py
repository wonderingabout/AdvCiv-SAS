#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: The DLL's colors and AI diplomacy lines are named by enum, SASColorTypes and SASAIDiploCommentTypes in CvEnums.h, so a misspelt one does not compile; a lookup by text, such as getInfoTypeForString("COLOR_RED"), would bring back what they replaced (2026-12-04).
# The compiler refuses getColorType("RED") itself, as its text version is gone; the diplomacy one stays for a name given during play. See KI#128.12. (Claude code Opus 5.5) -->

# <!-- custom: pathlib finds the files, re finds the lookups, sys reports the result. (Claude code Opus 5.5) -->
from pathlib import Path
import re
import sys

# <!-- custom: cpp_lex blanks comments, so a disabled inherited lookup does not count, and decode_text reads the DLL's mixed encodings. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from cpp_lex import mask_cpp
from git_context import decode_text

ROOT = Path(__file__).resolve().parents[4]
CALL = re.compile(r"\b(?:getInfoTypeForString|getAIDiploCommentType)\s*\(")
LITERAL = re.compile(r'(?:getInfoTypeForString\s*\(\s*"(?:COLOR|AI_DIPLOCOMMENT)_|getAIDiploCommentType\s*\(\s*")')


def lookup_errors(path, text):
	errors = []
	for call in CALL.finditer(mask_cpp(text)):
		if LITERAL.match(text, call.start()):
			line = text.count("\n", 0, call.start()) + 1
			errors.append("%s:%d looks a color or diplomacy line up by text; use its enum in CvEnums.h, such as GC.getColorType(COLOR_RED), adding it there if missing" % (path, line))
	return errors


def main():
	errors = []
	for path in sorted((ROOT / "CvGameCoreDLL").glob("*.cpp")) + sorted((ROOT / "CvGameCoreDLL").glob("*.h")):
		errors += lookup_errors(path.name, decode_text(path.read_bytes()))
	if errors:
		print("FAIL DLL type catalogs")
		for error in errors:
			print("  - " + error)
		return 1
	print("PASS DLL type catalogs")
	return 0


if __name__ == "__main__":
	sys.exit(main())
