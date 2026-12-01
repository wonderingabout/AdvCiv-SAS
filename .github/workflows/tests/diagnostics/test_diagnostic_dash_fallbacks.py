# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: Path/sys load the actual dash-fallback checker; unittest pins which ternaries count as a fallback and which guard something else. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".github/workflows/build/diagnostics"))
# <!-- custom: Import the same checker as CI so fixtures exercise one implementation. (Claude code Opus 5.5) -->
import diagnostic_dash_fallbacks as checker


class DiagnosticDashFallbackTests(unittest.TestCase):
    def found(self, code):
        return [text for _, text, _ in checker.find_fallbacks(code)]

    def test_fallbacks_are_found(self):
        self.assertEqual(self.found('log("x=%s", szAction == NULL ? "-" : szAction);'), ['szAction == NULL ? "-" : szAction'])
        self.assertEqual(self.found('log("x=%s", eUnit == NO_UNIT ? "-" : GC.getInfo(eUnit).getType());'), ['eUnit == NO_UNIT ? "-" : GC.getInfo(eUnit).getType()'])
        # <!-- custom: Spacing does not change the verdict, which let szValue==NULL through the first version (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
        self.assertEqual(self.found('char const* sz = szValue==NULL?"-":szValue;'), ['szValue==NULL?"-":szValue'])
        self.assertEqual(self.found('return szValue == NULL ? "-" : szValue;'), ['szValue == NULL ? "-" : szValue'])

    def test_guards_and_joined_tests_pass(self):
        for code in ['log("x=%s", pUnit == NULL ? "-" : getSASInfoTypeOrNone(pUnit->getUnitType()));',
                     'log("x=%s", bWithheld || szTarget == NULL ? "-" : szTarget);',
                     'log("x=%s", bWithheld ||  szTarget == NULL ? "-" : szTarget);',
                     'log("x=%s", szValue == NULL ? "-" : szValue + 1);',
                     'log("x=%s", szItem == NULL ? "-" : szItem.c_str());']:
            with self.subTest(code=code):
                self.assertEqual(self.found(code), [])

    def test_repository_passes(self):
        sys.argv = ["diagnostic_dash_fallbacks.py"]
        self.assertEqual(checker.main(), 0)


if __name__ == "__main__":
    unittest.main()
