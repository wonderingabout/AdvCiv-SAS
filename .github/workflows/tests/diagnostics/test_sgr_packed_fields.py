# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: Path/sys load the actual packed-field checker; unittest pins which item shapes count as a grammar of their own. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".github/workflows/build/diagnostics"))
# <!-- custom: Import the same checker as CI so fixtures exercise one implementation. (Claude code Opus 5.5) -->
import sgr_packed_fields as checker


class SGRPackedFieldsTests(unittest.TestCase):
    def composite(self, literal):
        return checker.is_composite(checker.template(literal).lstrip(",;"))

    def test_single_split_values_are_plain(self):
        for literal in ["%s:%d", ",%s:%d", "%d/%d", "%d>%d", "(%d,%d)", "%s=%d", "%d"]:
            with self.subTest(literal=literal):
                self.assertFalse(self.composite(literal))

    def test_own_grammars_are_composite(self):
        for literal in ["P%d:C%d@%d,%d", "%s:L%d/%d:P%d/%d:M%d", "%d@%d", "%s(%d,%d)", "%s:%d:%d"]:
            with self.subTest(literal=literal):
                self.assertTrue(self.composite(literal))

    def test_unregistered_composite_is_found(self):
        code = 'void f() { CvString szItem; szItem.Format("%s:%d@%d", a, b, c); }'
        found = checker.find_composites(code)
        self.assertEqual([literal for _, literal, _ in found], ["%s:%d@%d"])
        self.assertNotIn("%s:%d@%d", checker.REGISTRY)

    def test_spaced_call_and_adjacent_literals_are_read(self):
        # <!-- custom: The two shapes Codex showed escaping the first version: a space before the parenthesis, and a composite split across adjacent literals. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
        code = 'void f() { s.Format ("P%d:C%d@%d,%d", a, b, c, d); logSASGameRecord("GAME_RECORD_X turn=%d " "cities=P%d:C%d@%d", 1, 2, 3, 4); }'
        found = [literal for _, literal, _ in checker.find_composites(code)]
        self.assertEqual(found, ["P%d:C%d@%d,%d", "P%d:C%d@%d"])

    def test_item_row_format_is_second_argument(self):
        # <!-- custom: logSASGameRecordItemRow takes the parent's seq first, so its format is read from the second argument. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
        code = 'void f() { logSASGameRecordItemRow(uiParent, "GAME_RECORD_X cities=P%d:C%d@%d", 1, 2, 3); }'
        self.assertEqual([literal for _, literal, _ in checker.find_composites(code)], ["P%d:C%d@%d"])

    def test_cvstring_format_and_semicolon_lists(self):
        # <!-- custom: Added in SGR223, when the check began reading CvString::format, which built the setting changes it had missed: guards that a ;-list is judged item by item, so bareMap=%d;globeLayer=%s stays plain while %s=%d>%d is packed. (Claude code Opus 5.5) -->
        code = 'void f() { CvString a = CvString::format("bareMap=%d;globeLayer=%s", 1, s); CvString b = CvString::format("%s:%d>%d", s, 1, 2); }'
        self.assertEqual([literal for _, literal, _ in checker.find_composites(code)], ["%s:%d>%d"])

    def test_ternary_literals_stay_apart(self):
        self.assertEqual(checker.format_literals('b ? "" : ",%s:%d"'), ["", ",%s:%d"])

    def test_repository_passes(self):
        sys.argv = ["sgr_packed_fields.py"]
        self.assertEqual(checker.main(), 0)


if __name__ == "__main__":
    unittest.main()
