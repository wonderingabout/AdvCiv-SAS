# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: pathlib and tempfile hold a sample file, sys makes the checker importable and unittest checks it. (Claude code Opus 5.5) -->
from pathlib import Path
import sys
import tempfile
import unittest

# <!-- custom: Import the same source helper used by checks-source.yml. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "build" / "source"))
import string_label_compares as checker

NOTE = "\t# <!-- custom: %s why. (Claude code Opus 5.5) -->\n" % checker.NOTE


class StringLabelComparesTests(unittest.TestCase):
    def errors(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.py"
            path.write_text(text, encoding="utf-8")
            return checker.file_errors(path, "sample.py")

    def test_unnoted_comparison_fails_and_noted_one_passes(self):
        self.assertEqual(len(self.errors("\tif kind == \"btn\":\n\t\tpass\n")), 1)
        self.assertEqual(self.errors(NOTE + "\tif kind == \"btn\":\n\t\tpass\n"), [])

    def test_note_above_an_if_covers_its_elif_chain(self):
        text = NOTE + "\tif kind == \"a\":\n\t\tpass\n\telif kind == \"b\":\n\t\tpass\n\t# other\n\telif kind == \"c\":\n\t\tpass\n"
        self.assertEqual(self.errors(text), [])

    def test_a_new_if_starts_a_new_chain(self):
        text = NOTE + "\tif kind == \"a\":\n\t\tpass\n\tif kind == \"b\":\n\t\tpass\n\telif kind == \"c\":\n\t\tpass\n"
        self.assertEqual(len(self.errors(text)), 2)

    def test_comparisons_in_comments_are_ignored(self):
        self.assertEqual(self.errors("\tx = 1  # was kind == \"btn\"\n"), [])

    # <!-- custom: Added on 2026-12-01 with the DLL scan: a C++ label of any case, the strcmp family, a note above a statement that spans lines or a macro, else-if chains, and comments and "-" placeholders left alone. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
    def cpp_errors(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.cpp"
            path.write_text(text, encoding="utf-8")
            return checker.cpp_file_errors(path, "sample.cpp")

    def test_cpp_label_comparisons_need_a_note(self):
        cpp_note = "\t// <!-- custom: %s why. (Claude code Opus 5.5) -->\n" % checker.NOTE
        self.assertEqual(len(self.cpp_errors("\tif (strcmp(szEvent, \"EDIT\") == 0)\n\t\treturn;\n")), 1)
        self.assertEqual(len(self.cpp_errors("\tbool b = (szType == \"GAME_RECORD_CITY\");\n")), 1)
        self.assertEqual(len(self.cpp_errors("\tif (name.compare(L\"Fractal\") == 0)\n\t\treturn;\n")), 1)
        self.assertEqual(self.cpp_errors(cpp_note + "\tif (strcmp(szEvent, \"EDIT\") == 0)\n\t\treturn;\n"), [])

    def test_cpp_note_covers_a_multiline_statement_and_an_else_if_chain(self):
        cpp_note = "\t// <!-- custom: %s why. (Claude code Opus 5.5) -->\n" % checker.NOTE
        self.assertEqual(self.cpp_errors(cpp_note + "\treturn (szType == \"A\" ||\n\t\tszType == \"B\");\n"), [])
        self.assertEqual(self.cpp_errors(cpp_note + "\tif (szToken == \"SPACE\") c = ' ';\n\telse if (szToken == \"COMMA\") c = ',';\n"), [])
        self.assertEqual(self.cpp_errors(cpp_note + "\tif (strcmp(s, \"float\") == 0)\n\t{\t// <advc.test>\n\t\tf();\n\t}\n\t// an int then\n\telse if (strcmp(s, \"int\") == 0)\n\t{\n\t\tg();\n\t}\n"), [])
        self.assertEqual(self.cpp_errors(cpp_note + "#define CHECK(x) \\\n\tif (strcmp(x, \"ERROR\") == 0) \\\n\t\treturn;\n"), [])

    # <!-- custom: Added after Codex's review of the first C++ scanner, which read one line at a time: each case below passed or failed it wrongly. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
    def test_cpp_comparisons_split_over_lines_and_other_call_forms_are_found(self):
        self.assertEqual(len(self.cpp_errors("\tif (kind ==\n\t\t\"INTERNAL\")\n\t\treturn;\n")), 1)
        self.assertEqual(len(self.cpp_errors("\tif (strcmp(kind,\n\t\t\"INTERNAL\") == 0)\n\t\treturn;\n")), 1)
        self.assertEqual(len(self.cpp_errors("\tif (name.compare (L\"INTERNAL\") == 0)\n\t\treturn;\n")), 1)
        self.assertEqual(len(self.cpp_errors("\tif (name.compare(0, 3, \"INTERNAL\") == 0)\n\t\treturn;\n")), 1)

    def test_cpp_note_covers_only_its_own_statement(self):
        cpp_note = "\t// <!-- custom: %s why. (Claude code Opus 5.5) -->\n" % checker.NOTE
        self.assertEqual(len(self.cpp_errors(cpp_note + "\tif (external == \"XML\")\n\t\tif (internal == \"NEW\")\n\t\t\tf();\n")), 1)
        self.assertEqual(len(self.cpp_errors("\tchar const* s = \"%s xml\";\n\tif (kind == \"A\")\n\t\tf();\n" % checker.NOTE)), 1)
        self.assertEqual(len(self.cpp_errors("\t// <!-- custom: %s (Claude code Opus 5.5) -->\n\tif (kind == \"A\")\n\t\tf();\n" % checker.NOTE)), 2)

    # <!-- custom: Added after Codex's second review: each case passed or failed the scanner of the day wrongly. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
    def test_cpp_operands_behind_comments_brackets_and_macro_lines_are_found(self):
        self.assertEqual(len(self.cpp_errors("\tif (strcmp(kind, /* protocol */ \"INTERNAL\") == 0)\n\t\treturn;\n")), 1)
        self.assertEqual(len(self.cpp_errors("\tif (kind == (\"INTERNAL\"))\n\t\treturn;\n")), 1)
        self.assertEqual(len(self.cpp_errors("\tif ((\"INTERNAL\") == kind)\n\t\treturn;\n")), 1)
        self.assertEqual(len(self.cpp_errors("#define CHECK(x) \\\n\tif (x == \\\n\t\t\"INTERNAL\") \\\n\t\treturn;\n")), 1)
        self.assertEqual(self.cpp_errors("\tif (ch == \"LABEL\"[0])\n\t\treturn;\n"), [])
        self.assertEqual(len(self.cpp_errors("\tif (name->compare(\"INTERNAL\") == 0)\n\t\treturn;\n")), 1)
        self.assertEqual(len(self.cpp_errors("\tif (szText.CompareNoCase(\"AXIS_X\") == 0)\n\t\treturn;\n")), 1)

    # <!-- custom: Added after Codex's third review: a call opened in both branches of an #if raised IndexError and stopped the scan. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
    def test_cpp_unclosed_call_does_not_stop_the_scan(self):
        text = "#if A\n\tif (strcmp(a,\n#else\n\tif (strcmp(b,\n#endif\n\t\t\"X\") == 0)\n\t\treturn;\n\tif (kind == \"INTERNAL\")\n\t\treturn;\n"
        self.assertTrue(any("kind ==" in error for error in self.cpp_errors(text)))

    def test_cpp_else_if_inherits_a_note_only_for_the_same_subject(self):
        cpp_note = "\t// <!-- custom: %s why. (Claude code Opus 5.5) -->\n" % checker.NOTE
        self.assertEqual(len(self.cpp_errors(cpp_note + "\tif (external == \"XML\")\n\t\tf();\n\telse if (internal == \"NEW\")\n\t\tg();\n")), 1)
        self.assertEqual(self.cpp_errors(cpp_note + "\tif (s == \"A\")\n\t\tf();\n\telse if (s == \"B\")\n\t\tg();\n"), [])

    def test_cpp_block_comments_and_other_calls_are_not_comparisons(self):
        self.assertEqual(self.cpp_errors("\t/* old code:\n\tif (a == \"B\")\n\t*/\n\tx = 1;\n"), [])
        self.assertEqual(self.cpp_errors("\tif (strcmp(a, b) == 0 && readMode(\"COUNT\"))\n\t\tf();\n"), [])

    def test_cpp_comments_and_placeholders_are_ignored(self):
        self.assertEqual(self.cpp_errors("\t// if (szEvent == \"EDIT\")\n\tif (sz == \"-\") return;\n\tx = 1; // was == \"EDIT\"\n"), [])


if __name__ == "__main__":
    unittest.main()
