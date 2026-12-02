#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: A Python binding file found at VC2003's debug-information limit may not grow: one more .def in CyCityInterface1.cpp, at 404 live ones, failed the Debug-opt build with C1067, "debug information module size exceeded" (2026-11-29).
# CI cannot measure debug information without compiling, and the .def count is only a proxy (CyInfoInterface3.cpp builds with 562, as the types bound matter too), so only files found at the limit are capped, at their count then; a new binding goes to the class's next numbered file, such as CyCityInterface2.cpp.
# When another file hits C1067, add it to CAPS with its count. See KI#38.8. (Claude code Opus 5.5) -->

# <!-- custom: argparse parses the options, pathlib finds the files, re counts the bindings, sys reports the result. (Claude code Opus 5.5) -->
import argparse
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[4]
DLL = Path("CvGameCoreDLL")
# <!-- custom: Whitespace-tolerant, counted after C++ comments are blanked, so a commented-out .def does not count and ".def (" does (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
DEF = re.compile(r"\.def\s*\(")
COMMENT = re.compile(r"//[^\n]*|/\*.*?\*/", re.DOTALL)
# <!-- custom: File, the .def count it held when the limit was found, and where new bindings go instead. (Claude code Opus 5.5) -->
CAPS = (
	("CyCityInterface1.cpp", 404, "CyCityInterface2.cpp"),
	# <!-- custom: Found on 2026-12-02 at 371 .def calls, which failed with C1067 while 369 had built; capped at 361, its count once SASPilot's setup bindings moved to CyGameInterface2.cpp. (Claude code Opus 5.5) -->
	("CyGameInterface.cpp", 361, "CyGameInterface2.cpp"),
)


def main():
	parser = argparse.ArgumentParser(description="Fail when a Python binding file found at VC2003's debug-information limit (C1067) gains a .def. See KI#38.8.")
	parser.parse_args()
	errors = []
	for (szName, iCap, szNext) in CAPS:
		path = ROOT / DLL / szName
		iCount = len(DEF.findall(COMMENT.sub("", path.read_text(encoding="utf-8", errors="replace"))))
		if iCount > iCap:
			errors.append("%s has %d .def bindings, over the %d it held when one more failed the Debug-opt build with C1067 (debug information module size exceeded); put new bindings in %s. See KI#38.8." % (DLL / szName, iCount, iCap, szNext))
	if errors:
		print("FAIL Python binding file size")
		for szError in errors:
			print("  - " + szError)
		return 1
	print("PASS Python binding file size (%d capped file(s))" % len(CAPS))
	return 0


if __name__ == "__main__":
	sys.exit(main())
