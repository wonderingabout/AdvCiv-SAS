# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib and sys find the helper, types stands in for desktop_windows, whose import calls ctypes.windll and fails on CI's Linux; unittest runs the fixtures. (Claude Code Opus 5.5) -->
from pathlib import Path
import sys
import types
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "LLM_Helpers" / "desktop"))
sys.modules.setdefault("desktop_windows", types.ModuleType("desktop_windows"))
# <!-- custom: agent_message, the helper under test, imported after its Windows-only dependency is stubbed. (Claude Code Opus 5.5) -->
import agent_message

TEXT_LINE = (240, 1950, 1600, 1990)
TOOLBAR = (240, 2000, 1600, 2040)


# <!-- custom: Fixtures for decide_box, which tells an empty message box from a draft before agent_message.py pastes into another agent's app; each reading is (name, area, dark, gray, gray_left, frame found).
# They encode the 2026-11-26 cases: a zoom change left stale areas, and Codex's review (GPT-6.2-Sol) showed that picking the area with the most ink could choose a toolbar crop over the real text line holding a short draft. (Claude Code Opus 5.5 + GPT-6.2-Sol) -->
class DecideBoxTests(unittest.TestCase):
	def test_placeholder_at_the_left_edge_is_empty(self):
		self.assertEqual(agent_message.decide_box([("line", TEXT_LINE, 0, 253, 240, True)]), ("EMPTY", 0))

	def test_short_draft_is_not_empty(self):
		self.assertEqual(agent_message.decide_box([("line", TEXT_LINE, 20, 30, 240, True)]), ("NOT_EMPTY", 0))

	def test_toolbar_with_more_ink_does_not_hide_a_draft(self):
		readings = [("toolbar", TOOLBAR, 0, 400, 300, False), ("line", TEXT_LINE, 20, 30, 240, True)]
		self.assertEqual(agent_message.decide_box(readings)[0], "NOT_EMPTY")

	def test_gray_away_from_the_left_edge_is_unknown(self):
		self.assertEqual(agent_message.decide_box([("toolbar", TOOLBAR, 0, 400, 300, False)])[0], "UNKNOWN")

	def test_stale_area_clipping_the_placeholder_is_unknown(self):
		self.assertEqual(agent_message.decide_box([("stale", TEXT_LINE, 0, 38, 240, True)])[0], "UNKNOWN")

	def test_two_matching_areas_are_unknown(self):
		readings = [("a", TEXT_LINE, 0, 253, 240, True), ("b", TOOLBAR, 0, 120, 242, True)]
		self.assertEqual(agent_message.decide_box(readings)[0], "UNKNOWN")

	def test_left_aligned_gray_outside_the_frame_is_unknown(self):
		# <!-- custom: Codex's reproduction (GPT-6.2-Sol): a gray toolbar starting at the area's left edge read as an empty box before the frame check. (Claude Code Opus 5.5 + GPT-6.2-Sol) -->
		self.assertEqual(agent_message.decide_box([("toolbar", TOOLBAR, 0, 400, 242, False)])[0], "UNKNOWN")

	def test_caret_alone_stays_empty(self):
		self.assertEqual(agent_message.decide_box([("line", TEXT_LINE, 5, 253, 240, True)]), ("EMPTY", 0))


# <!-- custom: A stand-in for a screenshot, gray values by row with dark letters at chosen columns, so frame_found is tested without Pillow or a window. (Claude Code Opus 5.5) -->
class FakeImage:
	def __init__(self, rows, letters=(), letter_row=None, width=400, height=20, edges=(), edges_top=0):
		self.rows = rows
		self.edges = set(edges)
		self.edges_top = edges_top
		self.letters = set(letters)
		self.letter_row = letter_row
		self.width = width
		self.height = height

	def getpixel(self, point):
		x, y = point
		if x in self.edges and y >= self.edges_top:
			return (239, 239, 239)
		value = 20 if (y == self.letter_row and x in self.letters) else self.rows.get(y, 254)
		return (value, value, value)


FRAME = (0, 400, 10, 239)


# <!-- custom: Fixtures for frame_found, the composer border that anchors the box's identity; they encode the 2026-12-06 case of chat text laid over the border. (Claude Code Opus 5.5) -->
class FrameFoundTests(unittest.TestCase):
	def test_clean_border_is_found(self):
		self.assertTrue(agent_message.frame_found(FakeImage({10: 239}), FRAME))

	def test_chat_text_over_the_border_is_skipped(self):
		letters = range(20, 380, 24)
		self.assertTrue(agent_message.frame_found(FakeImage({10: 239}, letters, 10), FRAME))

	def test_moved_box_still_fails(self):
		self.assertFalse(agent_message.frame_found(FakeImage({}), FRAME))

	def test_border_mostly_covered_fails(self):
		self.assertFalse(agent_message.frame_found(FakeImage({10: 239}, range(0, 400), 10), FRAME))

	def test_half_border_and_one_dark_run_fails(self):
		# <!-- custom: Codex's reproduction (GPT-6.2-Sol): 23 of 45 samples matching and the other 22 one solid dark run over white had passed the first version of the skip. (Claude Code Opus 5.5 + GPT-6.2-Sol) -->
		self.assertFalse(agent_message.frame_found(FakeImage({10: 239}, range(200, 400), 10), FRAME))


# <!-- custom: Fixtures for frame_found_or_grown: a box grown upward by Codex's grey suggested reply (2026-12-10) counts as found, one grown by a typed, dark draft does not. (Claude Code Opus 5.5) -->
# <!-- custom: The composer's side edges stand 15 pixels outside its measured border's ends here, at 5 and 395, rising to its new top at row 4; a grey divider with toolbar text under it has no such edges (Codex's review). (Claude Code Opus 5.5 + GPT-6.2-Sol) -->
GROWN_FRAME = (20, 380, 10, 239)
EDGES = (5, 395)


class GrownBoxTests(unittest.TestCase):
	AREA = (0, 30, 400, 38)

	def test_box_grown_by_grey_text_is_found(self):
		self.assertTrue(agent_message.frame_found_or_grown(FakeImage({4: 239, 20: 200}, height=70, edges=EDGES, edges_top=4), GROWN_FRAME, self.AREA))

	def test_box_grown_by_a_dark_draft_is_not(self):
		self.assertFalse(agent_message.frame_found_or_grown(FakeImage({4: 239}, range(20, 380, 2), 20, height=70, edges=EDGES, edges_top=4), GROWN_FRAME, self.AREA))

	def test_divider_above_a_toolbar_is_not(self):
		self.assertFalse(agent_message.frame_found_or_grown(FakeImage({4: 239, 20: 200}, height=70), GROWN_FRAME, self.AREA))

	def test_edges_with_a_gap_are_not(self):
		self.assertFalse(agent_message.frame_found_or_grown(FakeImage({4: 239, 20: 200}, height=70, edges=EDGES, edges_top=28), GROWN_FRAME, self.AREA))

	def test_border_nowhere_fails(self):
		self.assertFalse(agent_message.frame_found_or_grown(FakeImage({}, height=70), GROWN_FRAME, self.AREA))


if __name__ == "__main__":
	unittest.main()
