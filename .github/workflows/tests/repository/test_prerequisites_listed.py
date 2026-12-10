# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: importlib loads the check from its file, as in the other check tests. (Claude code Opus 5.5) -->
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[4]
_SPEC = importlib.util.spec_from_file_location("prerequisites_listed", ROOT / ".github/workflows/build/repository/prerequisites_listed.py")
assert _SPEC is not None and _SPEC.loader is not None
prerequisites_listed = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(prerequisites_listed)


class PrerequisitesListedTests(unittest.TestCase):
	def test_unlisted_and_unused_packages_fail(self):
		failures = prerequisites_listed.check({"tools/a.py": "import os, orjson\nimport b\nfrom numpy import array\n"}, {"numpy", "scipy"}, {"a", "b"})
		self.assertEqual(len(failures), 2)
		self.assertIn("orjson", failures[0])
		self.assertIn("scipy", failures[1])

	def test_python24_path_fails(self):
		self.assertEqual(len(prerequisites_listed.check({"tools/a.py": "P = 'C:/Python24/" + "python.exe'\n"}, set(), {"a"})), 1)


if __name__ == "__main__":
	unittest.main()
