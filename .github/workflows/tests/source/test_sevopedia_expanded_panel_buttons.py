# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: importlib loads the check from its file, as in test_sevopedia_top_attributes.py. (Claude code Opus 5.5) -->
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[4]
_SPEC = importlib.util.spec_from_file_location("sevopedia_expanded_panel_buttons", ROOT / ".github/workflows/build/source/sevopedia_expanded_panel_buttons.py")
assert _SPEC is not None and _SPEC.loader is not None
sevopedia_expanded_panel_buttons = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(sevopedia_expanded_panel_buttons)

CALL = '\tscreen.setButtonGFC(top.getNextWidgetName(), SASTextScale.labelText(u"%s"), "", 1, 2, 3, 4, WidgetTypes.WIDGET_PYTHON, 5, 1, ButtonStyles.BUTTON_STYLE_STANDARD)\n'


class SevopediaExpandedPanelButtonTests(unittest.TestCase):
	def failures(self, text):
		return sevopedia_expanded_panel_buttons.check_text("page.py", text)

	def test_button_inside_its_helper_passes(self):
		self.assertEqual(self.failures("def place_expand_button(screen, top):\n" + CALL % "EXPAND" + "\ndef place_close_button(screen, top):\n" + CALL % "CLOSE"), [])

	def test_direct_button_fails(self):
		# <!-- custom: The case before 2026-12-10: a panel helper drawing its own EXPAND. (Claude code Opus 5.5) -->
		failures = self.failures("def draw_panel(screen, top):\n" + CALL % "EXPAND")
		self.assertEqual(len(failures), 1)
		self.assertIn("place_expand_button", failures[0])

	def test_method_inside_a_class_is_not_the_helper(self):
		self.assertEqual(len(self.failures("class Page:\n\tdef place_close_button(self):\n\t" + CALL % "CLOSE")), 1)

	def test_marker_with_reason_passes_and_without_fails(self):
		self.assertEqual(self.failures("def f():\n\t# <!-- custom: ci_expanded_panel_button_direct: a smaller button in a narrow pane (model credit) -->\n" + CALL % "CLOSE"), [])
		self.assertEqual(len(self.failures("def f():\n\t# ci_expanded_panel_button_direct:\n" + CALL % "CLOSE")), 1)

	def test_commented_out_call_and_other_labels_pass(self):
		self.assertEqual(self.failures("def f():\n#" + CALL % "EXPAND" + CALL % "RELOAD"), [])


if __name__ == "__main__":
	unittest.main()
