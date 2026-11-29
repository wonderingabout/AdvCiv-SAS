#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: define_mentions.py over a small repository built in a temporary folder: the CONVENIENCE_HUMAN slip that prompted it fails, a stale name in a code comment fails, and real names, families and log search keys pass. (Claude code Opus 5.5) -->

# <!-- custom: subprocess runs git and the check, tempfile holds the repository, pathlib writes its files, unittest runs the cases. (Claude code Opus 5.5) -->
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[2] / "build" / "source" / "define_mentions.py"
RENAMES = "_1_AdvCiv-SAS/Docs/Deprecated/global_define_names.md"


class DefineMentionsTests(unittest.TestCase):
	def run_check(self, files):
		with tempfile.TemporaryDirectory() as folder:
			repo = Path(folder)
			base = {
				"Assets/XML/GlobalDefines_advciv_sas.xml": "<Defines><Define><DefineName>SAS_FOO_ON</DefineName></Define><Define><DefineName>MIN_CITY_RANGE</DefineName></Define></Defines>\n",
				"Assets/Python/Screen.py": "x = 1\nprint(\"SAS_KEY_BEGIN\")\n",
				RENAMES: "<!-- KI1001.2_GLOBAL_DEFINE_MAP_START -->\n| `SAS_OLD_ON` | `SAS_FOO_ON` |\n<!-- KI1001.2_GLOBAL_DEFINE_MAP_END -->\n",
			}
			base.update(files)
			for (name, text) in base.items():
				(repo / name).parent.mkdir(parents=True, exist_ok=True)
				(repo / name).write_text(text, encoding="utf-8")
			subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
			subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
			result = subprocess.run([sys.executable, str(CHECK), "--repo-root", str(repo)], capture_output=True, text=True)
			return (result.returncode, result.stdout)

	def test_real_names_families_and_search_keys_pass(self):
		(code, out) = self.run_check({"Doc.md": "Set `SAS_FOO_ON`, the `SAS_FOO_*` family, the `MIN_CITY_RANGE` define, grep `SAS_KEY`, once `SAS_OLD_ON`.\n"})
		self.assertEqual(0, code, out)

	def test_a_define_that_never_existed_fails(self):
		(code, out) = self.run_check({"Doc.md": "Toggle via `CONVENIENCE_HUMAN` defines.\n"})
		self.assertEqual(1, code)
		self.assertIn("CONVENIENCE_HUMAN", out)

	def test_a_stale_name_in_a_code_comment_fails_even_though_it_is_written_there(self):
		(code, out) = self.run_check({"Assets/Python/Other.py": "# reads SAS_GONE_ON\ny = 2\n"})
		self.assertEqual(1, code)
		self.assertIn("SAS_GONE_ON", out)

	def test_comments_of_every_kind_do_not_vouch_for_themselves(self):
		# <!-- custom: Codex's review reproduced each of these passing in the first version. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		cases = {
			"Assets/Python/Trailing.py": "z = 3  # SAS_TRAILING_ON\n",
			"CvGameCoreDLL/Block.cpp": "int x;\n/* first line\n   SAS_BLOCK_ON on a line without a star */\n",
			"Assets/XML/Commented.xml": "<Defines><!-- <DefineName>SAS_COMMENTED_ON</DefineName> --></Defines>\n",
		}
		for (name, text) in cases.items():
			(code, out) = self.run_check({name: text})
			self.assertEqual(1, code, name)

	def test_a_test_fixture_does_not_make_a_name_current(self):
		(code, out) = self.run_check({".github/workflows/tests/source/test_x.py": "SAS_FIXTURE_ON = 1\n", "Doc.md": "Set `SAS_FIXTURE_ON`.\n"})
		self.assertEqual(1, code)

	def test_a_name_called_a_define_must_exist_exactly_in_either_order(self):
		self.assertEqual(1, self.run_check({"Doc.md": "the `SAS_FOO` define\n"})[0])
		self.assertEqual(1, self.run_check({"Doc.md": "set the global define `CONVENIENCE_HUMAN`\n"})[0])
		self.assertEqual(1, self.run_check({"Doc.md": "the `THRESH-BAD-FEAT` define\n"})[0])
		self.assertEqual(0, self.run_check({"Doc.md": "the define `SAS_FOO_ON`\n"})[0])

	def test_a_comment_naming_a_name_the_code_has_passes(self):
		(code, out) = self.run_check({"Assets/Python/Other.py": "# reads SAS_BAR_ON\nSAS_BAR_ON = 1\n"})
		self.assertEqual(0, code, out)


if __name__ == "__main__":
	unittest.main()
