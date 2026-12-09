# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib finds the checker, sys makes it importable and unittest checks each rule. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

# <!-- custom: Import the same source helper used by checks-source.yml. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "build" / "source"))
import python_binding_file_size as checker


def binding_file(classes, defs):
	text = "".join("python::class_<%s>(\"%s\")\n" % (name, name) for name in classes)
	return text + "\t.def(\"f\", &f)\n" * defs


class PythonBindingFileSizeTests(unittest.TestCase):
	def test_full_file_may_not_grow(self):
		errors = checker.size_errors("CyCityInterface1.cpp", binding_file(["CyCity"], 405), 404)
		self.assertEqual(len(errors), 1)
		self.assertIn("CyCityInterface2.cpp", errors[0])

	def test_full_file_may_keep_or_lose_bindings(self):
		self.assertEqual(checker.size_errors("CyCityInterface1.cpp", binding_file(["CyCity"], 404), 404), [])
		self.assertEqual(checker.size_errors("CyCityInterface1.cpp", binding_file(["CyCity"], 400), 404), [])

	def test_file_below_the_safe_count_may_grow(self):
		self.assertEqual(checker.size_errors("CyUnitInterface1.cpp", binding_file(["CyUnit"], checker.SAFE_DEFS), 320), [])

	def test_new_file_past_the_safe_count_fails(self):
		self.assertEqual(len(checker.size_errors("CyNewInterface.cpp", binding_file(["CyNew"], checker.SAFE_DEFS + 1), 0)), 1)

	def test_commented_out_bindings_do_not_count(self):
		text = binding_file(["CyCity"], 404) + "//\t.def(\"g\", &g)\n/* .def(\"h\", &h) */\n"
		self.assertEqual(checker.size_errors("CyCityInterface1.cpp", text, 404), [])

	def test_files_binding_many_classes_are_left_out(self):
		classes = ["CvInfo%d" % i for i in range(checker.MAX_CLASSES + 1)]
		self.assertEqual(checker.size_errors("CyInfoInterface3.cpp", binding_file(classes, 600), 500), [])

	def test_next_file_names(self):
		self.assertEqual(checker.next_file("CyCityInterface1.cpp"), "CyCityInterface2.cpp")
		self.assertEqual(checker.next_file("CyGameInterface.cpp"), "CyGameInterface2.cpp")


if __name__ == "__main__":
	unittest.main()
