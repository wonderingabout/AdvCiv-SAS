#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib and sys find the planner, ElementTree reads the tech tree, unittest runs the tests. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[4]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "Assets" / "Python"))
# <!-- custom: The planner under test, the game's own file. (Claude code Opus 5.5) -->
import SASGraphPlan

# <!-- custom: The Technology Advisor's sizes, as CvTechChooser.drawArrows passes them. (Claude code Opus 5.5) -->
COLUMN_STEP, ROW_STEP, BOX_WIDTH, BOX_HEIGHT, HEAD = 252, 42, 181, 56, 8


def tech_tree():
	techs, edges = {}, []
	root = ET.parse(ROOT / "Assets" / "XML" / "Technologies" / "CIV4TechInfos.xml").getroot()
	tag = lambda node, name: next((child.text for child in node if child.tag.split("}")[-1] == name), None)
	for info in root.iter():
		if info.tag.split("}")[-1] != "TechInfo" or int(tag(info, "iGridX")) < 1:
			continue
		name = tag(info, "Type")
		techs[name] = (int(tag(info, "iGridX")), int(tag(info, "iGridY")))
		lists = {child.tag.split("}")[-1]: [item.text for item in child] for child in info}
		edges += [(source, name, len(lists["OrPreReqs"]) > 1) for source in lists["OrPreReqs"]]
		edges += [(source, name, False) for source in lists["AndPreReqs"]]
	return techs, edges


class GraphPlanTests(unittest.TestCase):
	# <!-- custom: A change to the tech tree that the planner cannot lay out cleanly fails here rather than being noticed in game. (Claude code Opus 5.5) -->
	def setUp(self):
		self.techs, self.edges = tech_tree()
		self.parts, self.heads, self.branches, self.undrawn = SASGraphPlan.planLines(self.techs, self.edges, COLUMN_STEP, ROW_STEP, BOX_WIDTH, BOX_HEIGHT, HEAD, 7)

	def test_every_prerequisite_has_an_arrow(self):
		self.assertGreater(len(self.edges), 100)
		self.assertEqual(len(self.heads), len(self.edges))
		self.assertEqual(self.undrawn, [])
		self.assertEqual(len(set(self.heads)), len(self.heads))

	def test_no_line_crosses_a_box(self):
		for x, y, length, vertical, _, _ in self.parts:
			right, bottom = (x, y + length) if vertical else (x + length, y)
			for name, (column, row) in self.techs.items():
				left, top = (column - 1) * COLUMN_STEP, (row - 1) * ROW_STEP
				self.assertFalse(right > left and x < left + BOX_WIDTH and bottom > top and y < top + BOX_HEIGHT, (name, x, y, length, vertical))

	def test_no_two_lines_run_on_each_other(self):
		for index, (x, y, length, vertical, _, _) in enumerate(self.parts):
			for x2, y2, length2, vertical2, _, _ in self.parts[:index]:
				if vertical != vertical2:
					continue
				apart, start, start2 = (x - x2, y, y2) if vertical else (y - y2, x, x2)
				self.assertFalse(abs(apart) < 4 and start < start2 + length2 and start2 < start + length, (x, y, length, x2, y2, length2, vertical))


	def test_trees_of_modmods(self):
		# <!-- custom: Codex's cases, which stopped the first planner: every way blocked by boxes, and a prerequisite outside the tree or after its tech. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		techs = {"A": (1, 3), "B": (3, 3), "C": (2, 2), "D": (2, 3), "E": (2, 4)}
		plan = SASGraphPlan.planLines(techs, [("A", "B", False), ("X", "B", False), ("B", "A", False)], COLUMN_STEP, ROW_STEP, BOX_WIDTH, BOX_HEIGHT, HEAD, 7)
		self.assertEqual(len(plan[1]), 1)
		self.assertEqual(plan[3], [("X", "B"), ("B", "A")])

	def test_oval_portraits_stay_apart(self):
		# <!-- custom: The Relations tab's page and portraits at 1920 x 1080, from 2 leaders to 48. (Claude code Opus 5.5) -->
		for count in range(2, 49):
			size = SASGraphPlan.getOvalSize(count, 64)
			points = SASGraphPlan.planOval(count, 1528, 918, 64)
			self.assertEqual(len(points), count)
			for index, (x, y) in enumerate(points):
				self.assertTrue(size / 2 <= x <= 1528 - size / 2 and size / 2 <= y <= 918 - size / 2, (count, x, y))
				for x2, y2 in points[:index]:
					self.assertTrue(abs(x - x2) >= size or abs(y - y2) >= size, (count, x, y, x2, y2))


if __name__ == "__main__":
	unittest.main()
