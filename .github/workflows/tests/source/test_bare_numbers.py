#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib and sys find the check, unittest runs the tests. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "build" / "source"))
# <!-- custom: The check under test. (Claude code Opus 5.5) -->
import bare_numbers as checker


class BareNumbersTests(unittest.TestCase):
	def errors(self, text, old_text="", path="CvGameCoreDLL/A.cpp"):
		return len(checker.number_errors(path, text, old_text))

	def test_codes(self):
		self.assertEqual(self.errors("\tif (iBackground == 1)"), 1)
		self.assertEqual(self.errors("\tif iMode == 1:", path="Assets/Python/A.py"), 1)
		self.assertEqual(self.errors("\tif (eBackground == DIPLO_BG_COLOR)"), 0)
		self.assertEqual(self.errors("\tif (iSteps == 1)\n\t// iMode == 1"), 0)

	def test_fixed_values(self):
		self.assertEqual(self.errors("\t\tint const iOfferRow = 32;"), 1)
		self.assertEqual(self.errors("int const iDIPLO_STOCK_WIDTH = 1024;\n\tint const iSides = 2;"), 0)

	def test_older_lines_and_reasons(self):
		self.assertEqual(self.errors("\t\tint const iOfferRow = 32;", "\tint const iOfferRow = 32;"), 0)
		self.assertEqual(self.errors("\tif (iMode == 1)\n\tif (iMode == 1)", "\tif (iMode == 1)"), 1)
		self.assertEqual(self.errors("\tszHelp = 'iMode == 1'", path="Assets/Python/A.py"), 0)
		self.assertEqual(self.errors("\t// ci_bare_number: BtS's own size.\n\t// More.\n\tint const iRow = 32;"), 0)
		self.assertEqual(self.errors("\t// A row.\n\tint const iRow = 32;"), 1)


if __name__ == "__main__":
	unittest.main()
