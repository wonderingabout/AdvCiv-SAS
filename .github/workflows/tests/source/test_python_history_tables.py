#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib and sys find the check, unittest runs the tests. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "build" / "source"))
# <!-- custom: The check under test. (Claude code Opus 5.5) -->
import python_history_tables as checker

TABLE = """	def drawTab(self):
		aEntries = SASBattleHistory.getEntriesForPlayer(0)
		screen.addTableControlGFC(self.TABLE_ID, 1)
%s		for entry in aEntries:
			screen.appendTableRow(self.TABLE_ID)
%s
	def other(self):
		screen.show(self.TABLE_ID)
"""


class HistoryTableTests(unittest.TestCase):
	def errors(self, text):
		return len(checker.table_errors("A.py", text))

	def test_history_table(self):
		hide, show = "		screen.hide(self.TABLE_ID)\n", "		screen.show(self.TABLE_ID)\n"
		self.assertEqual(self.errors(TABLE % ("", "")), 1)
		self.assertEqual(self.errors(TABLE % (hide, "")), 1)
		self.assertEqual(self.errors(TABLE % (hide, show)), 0)
		self.assertEqual(self.errors((TABLE % ("", "")).replace("SASBattleHistory.getEntriesForPlayer", "getUnits")), 0)

	def test_minimap_screen(self):
		self.assertEqual(self.errors("screen.initMinimap(0)\nscreen.setPersistent(True)"), 1)
		self.assertEqual(self.errors("screen.initMinimap(0)\nscreen.setPersistent(False)\n# screen.setPersistent(True)"), 0)
		self.assertEqual(self.errors("screen.setPersistent(True)"), 0)


if __name__ == "__main__":
	unittest.main()
