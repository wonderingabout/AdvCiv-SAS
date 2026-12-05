#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib and sys find the check, unittest runs the tests. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "build" / "source"))
# <!-- custom: The check under test. (Claude code Opus 5.5) -->
import python_binding_file_size as checker


def bindings(count, names=("CyCity",)):
	return "".join("void f(python::class_<%s>& x)\n" % name for name in names) + '\t.def("a", &a)\n' * count


class PythonBindingFileSizeTests(unittest.TestCase):
	def test_full_file_may_not_grow(self):
		self.assertTrue(checker.size_errors("CyCityInterface1.cpp", bindings(405), bindings(404)))
		self.assertEqual(checker.size_errors("CyCityInterface1.cpp", bindings(404), bindings(404)), [])

	def test_file_with_room_grows_up_to_the_safe_count(self):
		self.assertEqual(checker.size_errors("CyCityInterface2.cpp", bindings(350), bindings(30)), [])
		self.assertTrue(checker.size_errors("CyCityInterface2.cpp", bindings(351), bindings(350)))

	def test_file_of_many_classes_is_left_out(self):
		self.assertEqual(checker.size_errors("CyInfoInterface3.cpp", bindings(600, ("CvA", "CvB", "CvC", "CvD")), bindings(562)), [])

	def test_the_failure_names_the_next_file(self):
		self.assertEqual(checker.next_file("CyGameInterface.cpp"), "CyGameInterface2.cpp")
		self.assertEqual(checker.next_file("CyCityInterface1.cpp"), "CyCityInterface2.cpp")


if __name__ == "__main__":
	unittest.main()
