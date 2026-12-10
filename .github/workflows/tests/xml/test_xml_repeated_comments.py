# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib and sys locate the production check; unittest runs the cases on texts, without a Git repository. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".github/workflows/build/xml"))

# <!-- custom: The production check, so the tests judge its real rule. (Claude code Opus 5.5) -->
import xml_repeated_comments as repeated

FULL = "<!-- custom: Building this on Marsh drains it first, as Jungle and Forest are cleared. (Claude code Opus 5.5) -->"
POINTER = "<!-- custom: Drains Marsh first; see BUILD_ROAD's FeatureStructs. (Claude code Opus 5.5) -->"


def entries(*comments):
    return "".join("<BuildInfo>\n\t%s\n\t<FeatureStructs/>\n</BuildInfo>\n" % comment for comment in comments)


class XmlRepeatedCommentsTests(unittest.TestCase):
    def test_added_copy_fails_and_names_the_first(self):
        errors = repeated.repeat_errors("Builds.xml", entries(FULL), entries(FULL, FULL))
        self.assertEqual(len(errors), 1)
        self.assertIn("Builds.xml:6: repeats the custom comment at line 2", errors[0])

    def test_pointers_to_the_first_copy_pass(self):
        self.assertEqual(repeated.repeat_errors("Builds.xml", entries(FULL), entries(FULL, POINTER, POINTER)), [])

    def test_short_notes_may_repeat(self):
        # <!-- custom: The Monasteries' "was 0 / 0 / 2 / empty" says what each entry had; a pointer would be no shorter. (Claude code Opus 5.5) -->
        note = "<!-- custom: was NONE -->"
        self.assertEqual(repeated.repeat_errors("Builds.xml", "", entries(note, note)), [])

    def test_existing_repeats_are_not_judged_again(self):
        self.assertEqual(repeated.repeat_errors("Builds.xml", entries(FULL, FULL), entries(FULL, FULL)), [])
        self.assertEqual(len(repeated.repeat_errors("Builds.xml", entries(FULL, FULL), entries(FULL, FULL, FULL))), 2)


if __name__ == "__main__":
    unittest.main()
