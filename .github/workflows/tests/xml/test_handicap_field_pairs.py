# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib/sys locate the production checker; tempfile isolates a minimal schema; unittest exercises the pairing rules. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".github/workflows/build/xml"))

# <!-- custom: Exercise the real schema reader and pairing rules rather than duplicating them. (Claude code Opus 5.5) -->
import handicap_field_pairs as check


class HandicapFieldPairsTests(unittest.TestCase):
    def fields(self, names):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        path = root / check.SCHEMA_REL_PATH
        path.parent.mkdir(parents=True)
        elements = "".join('<element type="%s"/>' % name for name in names)
        path.write_text('<Schema xmlns="urn:schemas-microsoft-com:xml-data"><ElementType name="HandicapInfo">%s</ElementType></Schema>' % elements, encoding="utf-8")
        return check.read_handicap_fields(root)

    def listed(self):
        return sorted(set(check.AI_ONLY) | set(check.COUNTERPARTS) | set(check.COUNTERPARTS.values()))

    # <!-- custom: The case that prompted the check: BtS's upgrade price had an AI field alone. See KI#962.2. (Claude code Opus 5.5) -->
    def test_ai_field_without_counterpart_fails(self):
        failures = check.check_pairs(self.fields(self.listed() + ["iAIUnitUpgradePercent"]))
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("iAIUnitUpgradePercent", failures[0])

    def test_counterpart_passes(self):
        self.assertEqual(check.check_pairs(self.fields(self.listed() + ["iUnitUpgradePercent", "iAIUnitUpgradePercent"])), [])

    def test_listed_ai_only_field_with_a_counterpart_is_stale(self):
        failures = check.check_pairs(self.fields(self.listed() + ["iUnitSupplyPercent"]))
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("iAIUnitSupplyPercent", failures[0])

    def test_listed_field_missing_from_the_schema_is_stale(self):
        names = [name for name in self.listed() if name != "iAIDeclareWarProb"]
        failures = check.check_pairs(self.fields(names))
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("iAIDeclareWarProb", failures[0])


if __name__ == "__main__":
    unittest.main()
