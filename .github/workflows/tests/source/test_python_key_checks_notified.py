# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Cases for python_key_checks_notified.py: a bare Enter check fails, one on the same line or inside an enclosing NOTIFY_CHARACTER block passes, and a NOTIFY_CHARACTER block of another function does not count. See KI#1124. (Claude code Opus 5.5) -->

# <!-- custom: pathlib and sys make the checker importable and unittest checks it. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

# <!-- custom: Import the same source helper used by checks-source.yml. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "build" / "source"))

import python_key_checks_notified as checker


def _check(source):
	return checker.unguarded_statements(source.splitlines())


class KeyChecksNotifiedTest(unittest.TestCase):
	def test_bare_enter_check_fails(self):
		self.assertEqual(_check("def handleInput(self, inputClass):\n\tif ( inputClass.getData() == int(InputTypes.KB_RETURN) ):\n\t\treturn 1\n"), [1])

	def test_same_line_guard_passes(self):
		self.assertEqual(_check("def handleInput(self, inputClass):\n\tif inputClass.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER and inputClass.getData() == int(InputTypes.KB_RETURN):\n\t\treturn 1\n"), [])

	def test_enclosing_block_guard_passes(self):
		self.assertEqual(_check("def handleInput(self, inputClass):\n\tif x:\n\t\tpass\n\telif (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER):\n\n\t\t# Shift\n\t\tif (inputClass.getData() == int(InputTypes.KB_LSHIFT) or inputClass.getData() == int(InputTypes.KB_RSHIFT)):\n\t\t\treturn 1\n"), [])

	def test_other_function_does_not_count(self):
		self.assertEqual(_check("def a(self, inputClass):\n\tif inputClass.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER:\n\t\tpass\ndef b(self, inputClass):\n\tif inputClass.getData() == InputTypes.KB_RETURN:\n\t\treturn 1\n"), [4])

	# <!-- custom: Codex's review cases: an or-ed guard, a guard only in a comment, a reversed comparison, a comparison split after getData(), and a guard on another input all fail; a guard over a split condition, as the Info Screen's, passes. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	def test_or_guard_fails(self):
		self.assertEqual(_check("def h(self, inputClass):\n\tif inputClass.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER or inputClass.getData() == int(InputTypes.KB_RETURN):\n\t\treturn 1\n"), [1])

	def test_comment_guard_fails(self):
		self.assertEqual(_check("def h(self, inputClass):\n\tif inputClass.getData() == int(InputTypes.KB_RETURN): # TODO: require NOTIFY_CHARACTER\n\t\treturn 1\n"), [1])

	def test_reversed_comparison_fails(self):
		self.assertEqual(_check("def h(self, inputClass):\n\tif int(InputTypes.KB_RETURN) == inputClass.getData():\n\t\treturn 1\n"), [1])

	def test_or_enclosing_block_fails(self):
		self.assertEqual(_check("def h(self, inputClass):\n\tif x or inputClass.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER:\n\t\tif inputClass.getData() == int(InputTypes.KB_RETURN):\n\t\t\treturn 1\n"), [2])

	def test_split_comparison_fails(self):
		self.assertEqual(_check("def h(self, inputClass):\n\tif (inputClass.getData()\n\t\t\t== int(InputTypes.KB_RETURN)):\n\t\treturn 1\n"), [1])

	def test_guard_on_other_input_fails(self):
		self.assertEqual(_check("def h(self, inputClass, other):\n\tif other.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER and inputClass.getData() == int(InputTypes.KB_RETURN):\n\t\treturn 1\n"), [1])

	def test_split_condition_with_guard_passes(self):
		self.assertEqual(_check("def h(self, inputClass):\n\tif (szName == self.szExit and code == NotifyCode.NOTIFY_CLICKED or\n\t\t\tcode == NotifyCode.NOTIFY_CHARACTER and inputClass.getData() == int(InputTypes.KB_RETURN)):\n\t\treturn 1\n"), [])


if __name__ == "__main__":
	unittest.main()
