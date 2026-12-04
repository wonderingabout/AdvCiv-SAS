#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib and sys find the check, unittest runs the tests. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "build" / "source"))
# <!-- custom: The check under test. (Claude code Opus 5.5) -->
import cpp_type_catalogs as checker


class TypeCatalogTests(unittest.TestCase):
	def test_text_lookups(self):
		self.assertEqual(len(checker.lookup_errors("A.cpp", 'x = GC.getInfoTypeForString("COLOR_RED");\ny = GC.getAIDiploCommentType("TRADING");')), 2)

	def test_allowed(self):
		self.assertEqual(checker.lookup_errors("A.cpp", '//GC.getInfoTypeForString("COLOR_RED")\nGC.getColorType(COLOR_RED);\nGC.getInfoTypeForString("BONUS_IRON");\nGC.getAIDiploCommentType(szLine.c_str());'), [])


if __name__ == "__main__":
	unittest.main()
