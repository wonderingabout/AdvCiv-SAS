# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib finds the checker, sys makes it importable and unittest checks each rule. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import unittest

# <!-- custom: Import the same source helper used by checks-source.yml. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "build" / "source"))
import cpp_xml_type_enums as checker

ENUMS = """#define SAS_AI_DIPLO_COMMENT_ROWS(DO) \\
	DO(AI_DIPLOCOMMENT_GREETINGS) \\
	DO(AI_DIPLOCOMMENT_THANKS)

#define SAS_COLOR_ROWS(DO) \\
	DO(COLOR_RED) \\
	DO(COLOR_WHITE)
"""
XML = {
	checker.TABLES[0][1]: "<Infos xmlns=\"x-schema:Test.xml\"><Info><Type>AI_DIPLOCOMMENT_GREETINGS</Type></Info><Info><Type>AI_DIPLOCOMMENT_THANKS</Type></Info></Infos>",
	checker.TABLES[1][1]: "<Infos><Info><Type>COLOR_RED</Type></Info><Info><Type>COLOR_WHITE</Type></Info></Infos>",
}


class CppXmlTypeEnumsTests(unittest.TestCase):
	def test_enum_lists_match_the_xml(self):
		self.assertEqual(checker.table_errors(ENUMS, XML), [])

	def test_a_name_the_xml_lacks_fails(self):
		errors = checker.table_errors(ENUMS.replace("COLOR_WHITE", "COLOR_WHTE"), XML)
		self.assertEqual(len(errors), 1)
		self.assertIn("COLOR_WHTE", errors[0])

	def test_a_commented_out_xml_type_does_not_count(self):
		xml = dict(XML)
		xml[checker.TABLES[1][1]] = "<Infos><Info><Type>COLOR_RED</Type></Info><!-- <Info><Type>COLOR_WHITE</Type></Info> --></Infos>"
		self.assertEqual(len(checker.table_errors(ENUMS, xml)), 1)

	def test_a_lookup_after_a_url_string_fails(self):
		self.assertEqual(len(checker.source_errors("CvGame.cpp", 'f("http://x"); g(GC.getInfoTypeForString("COLOR_RED"));\n')), 1)

	def test_a_static_split_over_lines_fails(self):
		errors = checker.source_errors("CvPlot.cpp", "static ColorTypes const eRed =\n\tGC.getColorType(COLOR_RED);\n")
		self.assertEqual(len(errors), 1)
		self.assertIn("CvPlot.cpp:1", errors[0])

	def test_a_text_lookup_fails(self):
		errors = checker.source_errors("CvUnit.cpp", 'int i = GC.getInfoTypeForString("COLOR_RED");\n')
		self.assertEqual(len(errors), 1)
		self.assertIn("CvUnit.cpp:1", errors[0])

	def test_the_bare_prefix_passes(self):
		self.assertEqual(checker.source_errors("CvGameInterface.cpp", 'strncmp(szType, "AI_DIPLOCOMMENT_", 16);\n'), [])

	def test_a_text_macro_argument_fails(self):
		self.assertEqual(len(checker.source_errors("CvCity.cpp", 'f(TEXT_COLOR("COLOR_HIGHLIGHT_TEXT"));\n')), 1)

	def test_a_static_around_the_getter_fails(self):
		self.assertEqual(len(checker.source_errors("CvPlot.cpp", "static ColorTypes const eRed = GC.getColorType(COLOR_RED);\n")), 1)

	def test_comments_and_enum_reads_pass(self):
		text = (
			'//(ColorTypes)GC.getInfoTypeForString("COLOR_RED")\n'
			'/* GC.getAIDiploCommentType("THANKS"); */\n'
			"ColorTypes const eRed = GC.getColorType(COLOR_RED);\n"
		)
		self.assertEqual(checker.source_errors("CvGame.cpp", text), [])


if __name__ == "__main__":
	unittest.main()
