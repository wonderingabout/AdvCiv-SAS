# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: These fixtures protect the diff-aware source-history guard itself: reflowed legacy prose must remain legal, newly authored prose must be explicitly custom, missing model credits remain advisory for user comments, dependency edits need rationale, and changed non-SAS interfaces need nearby explanation while new files require dependency rationale but no changed-parameter explanation. (ChatGPT-6-Sol + GPT-6.1-Sol) -->

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
# <!-- custom: Remove duplicate subprocess/tempfile imports; the single imports above remain necessary for the real Git fixtures. (GPT-6.1-Sol) -->

# <!-- custom: Restore blocking checks in the automated subject folders; regression fixtures import those same helpers. (GPT-6.1-Sol) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".github/workflows/build/source"))
import source_change_provenance as checker


class SourceChangeProvenanceTests(unittest.TestCase):
    # <!-- custom: Reproduce mixed JSON layout without maintaining an application field list; source reflow must preserve emitted text and unchanged legacy formatters remain valid. (GPT-6.1-Sol) -->
    def test_json_format_fields_use_adjacent_literals(self):
        bad = r'row.Format("{\"turn\":%d,\"actor\":%d}", 1, 2);'
        good = r'row.Format("{\"turn\":%d," "\"actor\":%d}", 1, 2);'
        self.assertTrue(checker.cpp_json_format_errors("Test.cpp", "", bad))
        self.assertEqual(checker.cpp_json_format_errors("Test.cpp", "", good), [])
        self.assertEqual(checker.cpp_json_format_errors("Test.cpp", bad, bad), [])
        self.assertEqual(checker.cpp_json_format_errors("Test.cpp", "", "/* " + bad + " */"), [])
        self.assertIn(":2:", checker.cpp_json_format_errors("Test.cpp", "", "\n" + bad)[0])

    # <!-- custom: Reproduce the Python/C++ guard mix-up and exercise real token boundaries rather than regex-matching colons in strings or data. (GPT-6.1-Sol) -->
    def test_python_inline_suites_are_diff_aware(self):
        for text in ['if enabled: log()\n', 'else: log()\n', 'for x in values: print x\n', 'if (\n    enabled\n): log()\n']:
            with self.subTest(text=text):
                self.assertTrue(checker.python_inline_suite_errors("Assets/Python/Test.py", "", text))
                self.assertEqual(checker.python_inline_suite_errors("Assets/Python/Test.py", text, text + "value = 1\n"), [])
        for text in ['if enabled:\n    log()\n', 'values = {"if:": 2}\n', 'if values[1:2]:\n    log()\n', 'if (lambda x: x)(1):\n    log()\n']:
            self.assertEqual(checker.python_inline_suite_errors("Assets/Python/Test.py", "", text), [])

    # <!-- custom: Verify newly inserted credits follow older owners in Python and XML, while leaving unrelated legacy ordering untouched. (GPT-6.1-Sol) -->
    def test_sas_notice_follows_existing_owners(self):
        for path, owner, sas in [
            ("Assets/Python/Test.py", "# Author: Original owner\n", "# modifications first developed in AdvCiv-SAS\n# (c) 2026 wonderingabout & AI/LLM helpers\n"),
            ("Assets/XML/Test.xml", "<!-- Copyright 2008 Original owner -->\n", "<!-- modifications first developed in AdvCiv-SAS\n(c) 2026 wonderingabout & AI/LLM helpers -->\n"),
        ]:
            with self.subTest(path=path):
                self.assertTrue(checker.modification_header_order_errors(path, owner, sas + owner))
                self.assertEqual(checker.modification_header_order_errors(path, owner, owner + sas), [])
                self.assertEqual(checker.modification_header_order_errors(path, sas + owner, sas + owner), [])

    # <!-- custom: Keep the XML credit adjacent to inherited owners while allowing the inherited empty separator and untouched legacy layouts. (GPT-6.1-Sol) -->
    def test_xml_sas_notice_precedes_prose(self):
        path = "Assets/XML/Test.xml"
        owner = "<!-- Copyright Firaxis Games 2005 -->\n"
        note = "<!-- Building Infos -->\n"
        sas = "<!-- modifications first developed in AdvCiv-SAS\n(c) 2026 wonderingabout & AI/LLM helpers -->\n"
        self.assertTrue(checker.modification_header_order_errors(path, owner + note, owner + note + sas))
        bug = "<!-- Copyright 2007 BUG Mod -->\n"
        self.assertTrue(checker.modification_header_order_errors(path, owner + bug + note, owner + bug + note + sas))
        self.assertEqual(checker.modification_header_order_errors(path, owner + bug + note, owner + bug + sas + note), [])
        self.assertTrue(checker.modification_header_order_errors(path, note, note + sas))
        self.assertEqual(checker.modification_header_order_errors(path, note, sas + note), [])
        self.assertEqual(checker.modification_header_order_errors(path, owner + note, owner + "<!-- -->\n" + sas + note), [])
        self.assertEqual(checker.modification_header_order_errors(path, owner + note + sas, owner + note + sas + "<Root/>"), [])
        credit = "<!-- *ActualQuotes* by Willowmound, ver. 4.20 (Beyond the Sword) -->\n"
        self.assertEqual(checker.modification_header_order_errors(path, owner + credit + note, owner + credit + sas + note), [])

    # <!-- custom: Exercise the actual Git-backed CLI as well as parser fixtures: CI must fail on provenance violations but keep missing model credits advisory for user-authored comments. (GPT-6.1-Sol) -->
    def test_cli_failure_and_warning_exit_codes(self):
        with tempfile.TemporaryDirectory(prefix="sas-provenance-check-") as folder:
            repo = Path(folder)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            source = repo / "CvGameCoreDLL" / "Test.cpp"
            source.parent.mkdir()
            source.write_text("int value = 1;\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false", "commit", "-qm", "Baseline"], check=True)
            cases = [
                ("// <!-- custom: User explanation. -->\n", 0, True),
                ("// <!-- custom: Explain the rule. (GPT-6.1-Sol) -->\n", 0, False),
                ("// Newly authored explanation.\n", 1, False),
                ('#include "Changed.h"\n', 1, False),
                ('\n' * 3, 1, False),
            ]
            for prefix, status, warning in cases:
                with self.subTest(prefix=prefix):
                    source.write_text(prefix + "int value = 1;\n", encoding="utf-8")
                    result = subprocess.run([sys.executable, str(Path(checker.__file__).resolve()), "--repo-root", str(repo), "--base-ref", "HEAD"], capture_output=True, text=True)
                    self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                    self.assertEqual("WARNING:" in result.stdout, warning)

    def errors(self, path, old, new):
        return checker.check_change(path, old, new)

    # <!-- custom: A manifest-listed base-game copy keeps its original comments and imports without custom notes, as the KI#1104 copies need; the same file as an ordinary new file still fails (2026-11-22). (Claude code Opus 5.5) -->
    def test_base_game_copy_keeps_its_original_comments(self):
        path = "Assets/Python/PyHelpers.py"
        text = ("# Sid Meier's Civilization 4\n# Copyright Firaxis Games 2005\n#\n"
            "# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)\n"
            "# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)\n#\n"
            "# <!-- custom: Copied from BtS's C:\\Civ4\\Beyond the Sword\\Assets\\Python\\PyHelpers.py. See KI#1104. (Claude code Opus 5.5) -->\n\n"
            "import CvUtil\n\n# helper for players\ndef f():\n\treturn 1\n")
        self.assertEqual(checker.check_change(path, None, text, None, None, True), [])
        self.assertTrue(checker.check_change(path, None, text))
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            manifest = repo / checker.MANIFEST
            manifest.parent.mkdir(parents=True)
            manifest.write_text("path\tlayers\tadvcivEvents\totherPaths\nAssets/Python/PyHelpers.py\tvanilla,warlords,bts\t-\t-\nAssets/Python/CvUtil.py\tadvciv\t-\t-\n", encoding="utf-8")
            sources = checker.base_game_manifest_paths(repo)
            self.assertEqual(sources, {path: {"vanilla": path, "warlords": path, "bts": path}})
            self.assertTrue(checker.has_base_game_copy_header(text, sources[path]))
            self.assertTrue(checker.has_base_game_copy_header(text.replace(chr(92), "/"), sources[path]))
            self.assertFalse(checker.has_base_game_copy_header("pass\n" + text, sources[path]))
            self.assertFalse(checker.has_base_game_copy_header(text.replace("PyHelpers.py", "Elsewhere/PyHelpers.py"), sources[path]))
            self.assertFalse(checker.has_base_game_copy_header(text.replace("BtS's", "Warlords's"), sources[path]))
            self.assertFalse(checker.has_base_game_copy_header(text, {"vanilla": path}))
            self.assertTrue(checker.has_base_game_copy_header(text, {"bts": path}))

    # <!-- custom: An XML copy's note is an XML comment, as for BtS's GlobalDefines.xml; it counts only in the header, before the first element. See KI#1104.2. (Claude code Opus 5.5) -->
    def test_base_game_xml_copy_header(self):
        path = "Assets/XML/GlobalDefines.xml"
        text = ("<?xml version=\"1.0\"?>\n<!-- Sid Meier's Civilization 4 -->\n<!--\nAI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)\n-->\n"
            "<!-- custom: Copied from BtS's C:\\Civ4\\Beyond the Sword\\Assets\\XML\\GlobalDefines.xml (the newest copy). See KI#1104.2. (Claude code Opus 5.5) -->\n"
            "<Civ4Defines>\n\t<!-- a define -->\n</Civ4Defines>\n")
        sources = {"bts": path}
        self.assertTrue(checker.has_base_game_copy_header(text, sources))
        self.assertFalse(checker.has_base_game_copy_header(text.replace("GlobalDefines.xml (", "Other.xml ("), sources))
        moved = text.replace("<Civ4Defines>\n", "").replace("<?xml version=\"1.0\"?>\n", "<?xml version=\"1.0\"?>\n<Civ4Defines>\n")
        self.assertFalse(checker.has_base_game_copy_header(moved, sources))

    # <!-- custom: Exercise multiline custom C++ comments, including delimiter-only edits that retain identical prose, while preserving string literals, inherited blocks and single-line inline annotations. (GPT-6.1-Sol) -->
    def test_multiline_custom_cpp_block_comments(self):
        path = "CvGameCoreDLL/Test.cpp"
        block = "/* <!-- custom: Explain the contract.\nKeep the reason. (GPT-6.1-Sol) --> */\n"
        lines = "// <!-- custom: Explain the contract.\n// Keep the reason. (GPT-6.1-Sol) -->\n"
        for old, new in (("", block), (lines, block), (block, block.replace("reason", "intent")), (block, block * 2)):
            with self.subTest(old=old, new=new):
                self.assertTrue(any("multiline custom C++ block comment" in error for error in self.errors(path, old, new)))
        for old, new in ((block, block), (block, lines), ("", "/* Inherited prose\non two lines. */\n"),
                         ("", "/* Inherited prose\nwith <!-- custom: Inline annotation. --> here. */\n"),
                         ("", "void f(int /* <!-- custom: Unused. --> */ value);\n"),
                         ("", 'const char* example = "/* <!-- custom: Example.\\nMore. --> */";\n')):
            with self.subTest(old=old, new=new):
                self.assertFalse(any("multiline custom C++ block comment" in error for error in self.errors(path, old, new)))

    # <!-- custom: Header enforcement must accept both source formats without replacing upstream credits, and must reject credit text that appears only in executable content or after code. (GPT-6.1-Sol) -->
    def test_python_xml_modification_headers(self):
        notice = "AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)\n(c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)"
        python_header = "# " + notice.replace("\n", "\n# ") + "\n"
        xml_header = "<!--\n" + notice + "\n-->\n"
        self.assertEqual(checker.modification_header_errors("Assets/Python/Test.py", "#!/usr/bin/env python\n# coding: utf-8\n# Copyright Firaxis Games 2005\n\n" + python_header + "value = 1\n"), [])
        self.assertEqual(checker.modification_header_errors("Assets/XML/Test.xml", '<?xml version="1.0"?>\n<!-- Copyright Firaxis Games 2005 -->\n' + xml_header + "<root/>\n"), [])
        for path, source in (
            ("Assets/Python/Test.py", "# Copyright Firaxis Games 2005\nvalue = 1\n"),
            ("Assets/XML/Test.xml", "<root/>\n"),
            ("Assets/Python/Test.py", "notice = " + repr(notice) + "\n"),
            ("Assets/Python/Test.py", "value = 1\n" + python_header),
            ("Assets/XML/Test.xml", "<root/>\n" + xml_header),
        ):
            with self.subTest(path=path, source=source):
                self.assertTrue(checker.modification_header_errors(path, source))
        self.assertEqual(checker.modification_header_errors("CvGameCoreDLL/Test.cpp", "int value;\n"), [])

    # <!-- custom: Theme files, whose comments are C++ ones and whose inherited notice is a block of Scaleform's. (Claude code Opus 5.5) -->
    def test_theme_modification_headers(self):
        path = "Resource/Test.thm"
        owner = "/****\n\nCopyright\t:\t(c) 2005 Scaleform Corp. All Rights Reserved.\n\n****/\n"
        sas = "// AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)\n// (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)\n"
        code = 'include "Other.thm";\n'
        self.assertEqual(checker.modification_header_errors(path, owner + sas + code), [])
        self.assertTrue(checker.modification_header_errors(path, owner + code))
        self.assertTrue(checker.modification_header_errors(path, owner + code + sas))
        self.assertEqual(checker.modification_header_order_errors(path, owner + code, owner + sas + code), [])
        self.assertTrue(checker.modification_header_order_errors(path, owner + code, sas + owner + code))
        # <!-- custom: Through check() too, whose file filter first left theme files out (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
        with tempfile.TemporaryDirectory(prefix="sas-provenance-theme-") as folder:
            repo = Path(folder)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            theme = repo / path
            theme.parent.mkdir()
            theme.write_text(owner + code, encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false", "commit", "-qm", "Baseline"], check=True)
            theme.write_text(owner + code + code, encoding="utf-8")
            self.assertTrue(checker.check(repo, "HEAD")[0])
            theme.write_text(owner + sas + code, encoding="utf-8")
            self.assertEqual(checker.check(repo, "HEAD")[0], [])

    # <!-- custom: The RandomNameUtils.py case: a SAS header touching an inherited comment block is not a rewrite of that block, but changed inherited wording still is. (Claude code Opus 5.5) -->
    def test_sas_header_touching_inherited_comment(self):
        path = "Assets/Python/Test.py"
        old = "#\n# Random Name Generator\n# By: The Lopez\n# \n\nvalue = 1\n"
        header = "# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)\n# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)\n"
        rewrite = "new/rewritten non-custom comment"
        self.assertFalse(any(rewrite in error for error in self.errors(path, old, old.replace("# \n", "# \n" + header))))
        self.assertTrue(any(rewrite in error for error in self.errors(path, old, old.replace("# \n", "# \n" + header).replace("By: The Lopez", "By: Someone else"))))

    # <!-- custom: Exercise the appended-comment failures in Python/C++/XML alongside legal separate blocks, inline C++ annotations, literal examples and unchanged inherited comments; CI must distinguish comment structure from code strings. (GPT-6.1-Sol) -->
    def test_cascading_comments_fail_only_when_introduced(self):
        bad_cases = (
            ("LLM_Helpers/test.py", "#disabled() # <!-- custom: Explain it. (GPT-6.1-Sol) -->\n"),
            ("CvGameCoreDLL/Test.cpp", "//disabled(); // <!-- custom: Explain it. (GPT-6.1-Sol) -->\n"),
            ("LLM_Helpers/test.py", "# <!-- custom: First. (GPT-6.1-Sol) --> <!-- custom: Second. (GPT-6.1-Sol) -->\n"),
            ("CvGameCoreDLL/Test.cpp", "/* <!-- custom: First. (GPT-6.1-Sol) --> <!-- custom: Second. (GPT-6.1-Sol) --> */\n"),
            ("Assets/XML/Test.xml", "<!-- Existing explanation. <!-- custom: Explain it. (GPT-6.1-Sol) --> -->\n"),
        )
        for path, source in bad_cases:
            with self.subTest(path=path, source=source):
                self.assertTrue(any("cascading comment" in error or "nested XML comment" in error for error in self.errors(path, "", source)))
                self.assertEqual(self.errors(path, source, source), [])
        good_cases = (
            ("LLM_Helpers/test.py", '## <!-- custom: BUG-style header. (GPT-6.1-Sol) -->\n'),
            ("CvGameCoreDLL/Test.cpp", '// \t// <!-- custom: Disabled-block annotation. (GPT-6.1-Sol) -->\n'),
            ("LLM_Helpers/test.py", '# <!-- custom: Explain disabled code. (GPT-6.1-Sol) -->\n#disabled()\n'),
            ("CvGameCoreDLL/Test.cpp", '// <!-- custom: Explain disabled code. (GPT-6.1-Sol) -->\n//disabled();\n'),
            ("CvGameCoreDLL/Test.cpp", 'int value; // <!-- custom: Explain this field. (GPT-6.1-Sol) -->\n'),
            ("Assets/XML/Test.xml", '<!-- custom: First. (GPT-6.1-Sol) -->\n<!-- custom: Second. (GPT-6.1-Sol) -->\n<root/>\n'),
            ("LLM_Helpers/test.py", 'example = "#disabled() # <!-- custom: Example. -->"\n'),
            ("CvGameCoreDLL/Test.cpp", 'const char* example = "//disabled(); // <!-- custom: Example. -->";\n'),
        )
        for path, source in good_cases:
            with self.subTest(path=path, source=source):
                errors = self.errors(path, "", source)
                self.assertFalse(any("cascading comment" in error or "nested XML comment" in error for error in errors), errors)

    # <!-- custom: Known credit typos must block changed comments in each supported language, while prose mentions, correct names, unknown future models and unchanged credits remain legal. (GPT-6.1-Sol) -->
    def test_known_model_credit_misspellings(self):
        for path, prefix in (("LLM_Helpers/test.py", "# "), ("CvGameCoreDLL/Test.cpp", "// "), ("Assets/XML/Test.xml", "")):
            for name in ("Chat-GPT", "chat-gpt", "catgpt", "CaTgPt"):
                with self.subTest(path=path, name=name):
                    source = prefix + "<!-- custom: Explain this. (" + name + "-5.6-Sol + GPT-6.1-Sol) -->\n"
                    self.assertTrue(any("misspelled model credit" in error for error in self.errors(path, "", source)))
                    self.assertEqual(self.errors(path, source, source), [])
            for name in ("ChatGPT-5.6-Sol", "GPT-6.1-Sol", "FutureModel-9000"):
                source = prefix + "<!-- custom: Mention catgpt and Chat-GPT as examples. (" + name + ") -->\n"
                self.assertFalse(any("misspelled model credit" in error for error in self.errors(path, "", source)))

    # <!-- custom: A Claude model named without its family fails in each language, while the full name and prose mentions pass. (Claude code Opus 5.5) -->
    def test_incomplete_model_credit(self):
        for path, prefix in (("LLM_Helpers/test.py", "# "), ("CvGameCoreDLL/Test.cpp", "// "), ("Assets/XML/Test.xml", "")):
            # <!-- custom: The versionless and nested-note cases are Codex's, from its review of the 2026-11-27 merge into the SASPilot branch. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
            for credit in ("Claude code Opus 4.6 + Opus 5.5", "code Opus 5.5", "Sonnet 4.6", "GPT-6.2-Sol, fable 5.2", "Claude code Fable 5.2 + Opus", "GPT-6.2-Sol + code Sonnet", "Claude code Fable 5.2 + Opus 5.5 (review + test)"):
                with self.subTest(path=path, credit=credit):
                    source = prefix + "<!-- custom: Explain this. (" + credit + ") -->\n"
                    self.assertTrue(any("leaves out the model family" in error for error in self.errors(path, "", source)))
            for credit in ("Claude code Opus 4.6 + Claude code Opus 5.5", "Claude Sonnet 5.5", "GPT-6.2-Sol"):
                source = prefix + "<!-- custom: Opus 5.5 wrote this, as prose. (" + credit + ") -->\n"
                self.assertFalse(any("leaves out the model family" in error for error in self.errors(path, "", source)))

    def test_new_noncustom_comment_fails_but_credentialed_custom_passes(self):
        old = "int value = 1;\n"
        bad = "// New explanation.\nint value = 1;\n"
        good = "// <!-- custom: Explain the new rule. (ChatGPT-5.6-Sol) -->\nint value = 1;\n"
        self.assertTrue(self.errors("CvGameCoreDLL/Test.cpp", old, bad))
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, good), [])

    def test_comment_restored_from_file_history_passes(self):
        old = "int value = 1;\n"
        new = "// advc.005: was Asoka\nint value = 1;\n"
        history = {"// advc.005: was Asoka"}
        self.assertEqual(checker.check_change("CvGameCoreDLL/Test.cpp", old, new, None, lambda raw: raw in history), [])
        self.assertTrue(checker.check_change("CvGameCoreDLL/Test.cpp", old, "// advc.005: was Ashoka\nint value = 1;\n", None, lambda raw: raw in history))

    def test_uncredited_user_comment_warns_without_failing(self):
        old = "int value = 1;\n"
        new = "// <!-- custom: Explain the new rule. -->\nint value = 1;\n"
        warnings = []
        self.assertEqual(checker.check_change("CvGameCoreDLL/Test.cpp", old, new, warnings), [])
        self.assertTrue(any("has no recognized model credit" in warning for warning in warnings))

    # <!-- custom: Guard the specific loss that an any-credit check misses, while keeping deletions, unrelated replacements and newly uncredited user comments legal. (GPT-6.1-Sol) -->
    def test_partial_rewrite_cannot_drop_one_existing_credit(self):
        prose = "Keep pending diagnostic rows bounded across every active file so failures cannot exhaust memory."
        for path, prefix, close in (("CvGameCoreDLL/Test.cpp", "// ", "int value = 1;"), ("LLM_Helpers/test.py", "# ", "value = 1"), ("Assets/XML/Test.xml", "", "<root/>")):
            with self.subTest(path=path):
                old = prefix + "<!-- custom: " + prose + " (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->\n" + close + "\n"
                bad = prefix + "<!-- custom: " + prose + " Report overflow after recovery. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->\n" + close + "\n"
                errors = self.errors(path, old, bad)
                self.assertTrue(any("dropped existing credit(s): GPT-5.6-Sol" in error for error in errors), errors)
                good = bad.replace("ChatGPT-5.6-Sol + GPT-6.1-Sol", "GPT-6.1-Sol + GPT-5.6-Sol + ChatGPT-5.6-Sol")
                self.assertEqual(self.errors(path, old, good), [])

    def test_credit_only_removal_fails_even_when_all_credits_are_removed(self):
        old = "// <!-- custom: Existing rationale. (GPT-5.6-Sol) -->\nint value = 1;\n"
        new = "// <!-- custom: Existing rationale. -->\nint value = 1;\n"
        self.assertTrue(any("dropped existing credit" in error for error in self.errors("CvGameCoreDLL/Test.cpp", old, new)))

    # <!-- custom: New prose credited only to an app or family fails in each language, also beside an exact credit; exact models, unknown future models and an unchanged old generic credit pass. (Claude code Opus 5.5) -->
    def test_new_comment_needs_an_exact_model_credit(self):
        for path, prefix in (("LLM_Helpers/test.py", "# "), ("CvGameCoreDLL/Test.cpp", "// "), ("Assets/XML/Test.xml", "")):
            for credit in ("Codex", "ChatGPT", "Claude", "Claude code", "GPT", "Claude code Opus 5.5 + Codex"):
                with self.subTest(path=path, credit=credit):
                    source = prefix + "<!-- custom: Explain this. (" + credit + ") -->\n"
                    self.assertTrue(any("names only the app or model family" in error for error in self.errors(path, "", source)))
                    self.assertEqual(self.errors(path, source, source), [])
            for credit in ("GPT-6.1-Sol", "Claude code Opus 5.5", "GPT-5.3-Codex", "ChatGPT-5.6-Sol + GPT-6.1-Sol", "FutureModel-9000"):
                with self.subTest(path=path, credit=credit):
                    source = prefix + "<!-- custom: Explain this. (" + credit + ") -->\n"
                    self.assertFalse(any("names only the app or model family" in error for error in self.errors(path, "", source)))

    # <!-- custom: A joined part naming a Claude model without the app fails in new prose; the full form and an unchanged old comment pass. (Claude code Opus 5.5) -->
    def test_joined_claude_credit_names_the_app(self):
        for path, prefix in (("LLM_Helpers/test.py", "# "), ("CvGameCoreDLL/Test.cpp", "// "), ("Assets/XML/Test.xml", "")):
            for credit in ("Claude code Fable 5.2 + Opus 5.5", "Opus 5.5", "GPT-6.2-Sol + Sonnet 4.5", "Claude code Fable 5.2 + Opus 5.5 (review)"):
                with self.subTest(path=path, credit=credit):
                    source = prefix + "<!-- custom: Explain this. (" + credit + ") -->\n"
                    self.assertTrue(any("leaves out the model family" in error for error in self.errors(path, "", source)))
                    self.assertEqual(self.errors(path, source, source), [])
            for credit in ("Claude code Fable 5.2 + Claude code Opus 5.5", "GPT-6.1-Sol + Claude code Opus 5.5 + GPT-6.2-Sol", "Claude Sonnet 4.5 (summarized)", "Opus 5.5 reproduced this"):
                with self.subTest(path=path, credit=credit):
                    source = prefix + "<!-- custom: Explain this. (" + credit + ") -->\n"
                    self.assertFalse(any("leaves out the model family" in error for error in self.errors(path, "", source)))

    # <!-- custom: Refining a generic family credit is more precise provenance, not a dropped contributor; the reverse remains a lossy rewrite. (ChatGPT-5.6-Sol) -->
    def test_generic_model_credit_can_be_refined_but_not_generalized(self):
        old = "# <!-- custom: Existing rationale. (ChatGPT) -->\nvalue = 1\n"
        precise = old.replace("(ChatGPT)", "(ChatGPT-5.6-Sol)")
        self.assertEqual(self.errors("LLM_Helpers/test.py", old, precise), [])
        self.assertTrue(any("dropped existing credit" in error for error in self.errors("LLM_Helpers/test.py", precise, old)))

    # <!-- custom: Cloning a data block can legitimately clone its existing user comment too; only newly authored or rewritten uncredited prose should produce the advisory warning. (ChatGPT-5.6-Sol) -->
    def test_copied_existing_uncredited_custom_comment_does_not_warn(self):
        comment = "<!-- custom: see code comment at UNIT_HAJJAN -->"
        old = "<root>\n\t" + comment + "\n</root>\n"
        new = "<root>\n\t" + comment + "\n\t<copy/>\n\t" + comment + "\n</root>\n"
        warnings = []
        self.assertEqual(checker.check_change("Assets/XML/Test.xml", old, new, warnings), [])
        self.assertEqual(warnings, [])

    def test_chatgpt_credit_does_not_replace_gpt_credit(self):
        old = "// <!-- custom: Existing rationale. (GPT-5.6-Sol) -->\nint value = 1;\n"
        new = old.replace("(GPT-5.6-Sol)", "(ChatGPT-5.6-Sol)")
        self.assertTrue(any("dropped existing credit" in error for error in self.errors("CvGameCoreDLL/Test.cpp", old, new)))

    def test_credit_reordering_and_comment_reflow_are_allowed(self):
        old = "// <!-- custom: Keep the explanation on two\n// physical lines. (GPT-5.6-Sol + ChatGPT-5.6-Sol) -->\nint value = 1;\n"
        new = "// <!-- custom: Keep the explanation on two physical lines. (ChatGPT-5.6-Sol + GPT-5.6-Sol + GPT-6.1-Sol) -->\nint value = 1;\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])

    def test_deleted_comment_and_unrelated_replacement_do_not_require_old_credit(self):
        old = "// <!-- custom: Explain obsolete worker allocation. (GPT-5.6-Sol) -->\nint value = 1;\n"
        for new in ("int value = 1;\n", "// <!-- custom: Describe network packet routing. (GPT-6.1-Sol) -->\nint value = 1;\n"):
            with self.subTest(new=new):
                self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])

    def test_entirely_corrected_explanation_can_replace_the_old_credit(self):
        old = "// <!-- custom: Close the handle because it forces every byte onto physical disk. (GPT-5.6-Sol) -->\nint value = 1;\n"
        new = "// <!-- custom: Closing publishes the buffered output for readers; storage durability is not guaranteed. (GPT-6.1-Sol) -->\nint value = 1;\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])

    def test_reflow_does_not_hide_credit_loss(self):
        old = "// <!-- custom: Keep the explanation on two\n// physical lines. (GPT-5.6-Sol + ChatGPT-5.6-Sol) -->\nint value = 1;\n"
        new = "// <!-- custom: Keep the explanation on two physical lines. (ChatGPT-5.6-Sol) -->\nint value = 1;\n"
        self.assertTrue(any("dropped existing credit" in error for error in self.errors("CvGameCoreDLL/Test.cpp", old, new)))

    def test_model_mention_in_prose_is_not_a_suffix_credit(self):
        old = "// <!-- custom: GPT-5.6-Sol reviewed this explanation. (GPT-6.1-Sol) -->\nint value = 1;\n"
        new = old.replace("GPT-5.6-Sol reviewed", "ChatGPT-5.6-Sol reviewed")
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])

    def test_legacy_comment_reflow_is_allowed(self):
        old = "// Inherited sentence that was wrapped\n// across two physical lines.\nint value = 1;\n"
        new = "// Inherited sentence that was wrapped across two physical lines.\nint value = 1;\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])

    def test_legacy_comment_wording_change_fails(self):
        old = "// Inherited behavior is enabled.\nint value = 1;\n"
        new = "// Inherited behavior is disabled.\nint value = 1;\n"
        errors = self.errors("CvGameCoreDLL/Test.cpp", old, new)
        self.assertTrue(any("new/rewritten non-custom comment" in error for error in errors))

    # <!-- custom: Another mod's comment quoted as is passes under a line saying it is a quote, in any wording; the same lines without it, or prose mixed into the quote, still fail. (Claude code Opus 5.5) -->
    def test_quoted_source_comment_is_allowed(self):
        old = "int value = 1;\n"
        quote = "//\t> The size is a call ARGUMENT (no immediate to poke),\n//\t> so we inline-detour the shared function.\n"
        intro = "// <!-- custom: Quoted from RI's SelfMod.cpp r5655, WorldPickerSizePatch; RI's words, not ours. (Claude code Opus 5.5) -->\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, intro + quote + old), [])
        other = intro.replace("Quoted from RI's", "RI's comment, quoting its")
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, other + quote + old), [])
        errors = self.errors("CvGameCoreDLL/Test.cpp", old, quote + old)
        self.assertTrue(any("new/rewritten non-custom comment" in error for error in errors))
        mixed = intro + quote + "// Our own unmarked prose.\n" + old
        errors = self.errors("CvGameCoreDLL/Test.cpp", old, mixed)
        self.assertTrue(any("new/rewritten non-custom comment" in error for error in errors))

    def test_stale_legacy_comment_can_be_removed(self):
        old = "// Stale inherited description.\nint value = 1;\n"
        new = "int value = 1;\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])

    def test_replacement_custom_comment_preserves_advc_reference(self):
        old = "// advc.130: Old inherited explanation.\nint value = 1;\n"
        bad = "// <!-- custom: Replace the stale explanation. (GPT-5.6-Sol) -->\nint value = 1;\n"
        good = "// <!-- custom: Replace the stale explanation while retaining its provenance. advc.130 (GPT-5.6-Sol) -->\nint value = 1;\n"
        self.assertTrue(any("dropped provenance" in error for error in self.errors("CvGameCoreDLL/Test.cpp", old, bad)))
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, good), [])

    def test_cpp_include_change_requires_nearby_new_custom_rationale(self):
        old = '#include "Old.h"\nint value;\n'
        bad = '#include "New.h"\nint value;\n'
        good = '// <!-- custom: Replace Old.h with New.h because the used declaration now lives there. (GPT-6.1-Sol) -->\n#include "New.h"\nint value;\n'
        self.assertTrue(any("include/import change" in error for error in self.errors("CvGameCoreDLL/Test.cpp", old, bad)))
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, good), [])

    # <!-- custom: Whitespace between a directive's tokens is layout, as KI#21.8's sweep changed in "from array  import array", but inside an include's quotes it names another file (Codex's review, 2026-11-23). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
    def test_directive_layout_change_is_not_a_dependency_change(self):
        self.assertEqual(self.errors("Assets/Python/Test.py", "from array  import array\nx = 1\n", "from array import array\nx = 1\n"), [])
        self.assertTrue(any("include/import change" in error for error in self.errors("CvGameCoreDLL/Test.cpp", '#include "foo  bar.h"\nint value;\n', '#include "foo bar.h"\nint value;\n')))

    def test_removed_python_import_requires_rationale(self):
        old = "import old_module\nvalue = 1\n"
        bad = "value = 1\n"
        good = "# <!-- custom: old_module is no longer used after inlining the conversion. (ChatGPT-5.6-Sol) -->\nvalue = 1\n"
        self.assertTrue(any("include/import change" in error for error in self.errors("LLM_Helpers/test.py", old, bad)))
        self.assertEqual(self.errors("LLM_Helpers/test.py", old, good), [])

    # <!-- custom: A function-local import moved to another file with its function is no dependency change in either, as when SASPilotCore.py was split by topic (2026-11-28); a removal not added elsewhere still needs its comment. (Claude code Opus 5.5) -->
    def test_import_moved_to_another_file_needs_no_rationale(self):
        old = "def f():\n\timport BugPath\n\treturn BugPath\n\nvalue = 1\n"
        new = "value = 1\n"
        moved = (set(["import BugPath"]), set(["import BugPath"]))
        self.assertEqual([error for error in checker.check_change("SASPilot/game/Old.py", old, new, moved_directives=moved) if "include/import change" in error], [])
        self.assertTrue(any("include/import change" in error for error in checker.check_change("SASPilot/game/Old.py", old, new)))

    def test_python_binding_requires_rationale_even_with_help_string(self):
        path = "CvGameCoreDLL/CyGameInterface.cpp"
        binding = '\t.def("observe", &CyGame::observe, "void () - observe state")\n'
        rationale = '// <!-- custom: Python owns this screen callback, so expose its observation to the recorder. (GPT-6.1-Sol) -->\n'
        for old in (None, "void setup() {}\n"):
            self.assertTrue(any(".def binding" in error for error in self.errors(path, old, binding)))
            self.assertEqual(self.errors(path, old, rationale + binding), [])
        self.assertTrue(any(".def binding" in error for error in self.errors(path, binding, "")))
        changed = binding.replace("&CyGame::observe", "&CyGame::observeNew")
        self.assertTrue(any(".def binding" in error for error in self.errors(path, binding, changed)))
        self.assertEqual(self.errors(path, binding, rationale + changed), [])
        self.assertEqual(self.errors(path, binding, rationale), [])
        self.assertEqual(self.errors(path, binding, binding.replace(", &", ",\n\t	&")), [])

    def test_parameter_change_requires_nearby_custom_comment(self):
        old = "int Worker::score(int iValue)\n{\n\treturn iValue;\n}\n"
        bad = "int Worker::score(int iValue, bool bFast)\n{\n\treturn iValue;\n}\n"
        good = "// <!-- custom: Add bFast so callers can request the cheap scoring path without duplicating the calculation. (GPT-5.6-Sol) -->\nint Worker::score(int iValue, bool bFast)\n{\n\treturn iValue;\n}\n"
        errors = self.errors("CvGameCoreDLL/Test.cpp", old, bad)
        self.assertTrue(any("parameters changed" in error for error in errors))
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, good), [])

    def test_header_parameter_change_is_checked(self):
        old = "class Worker {\n\tint score(int iValue);\n};\n"
        new = "class Worker {\n\t// <!-- custom: Add bFast so the public interface exposes the cheap scoring mode. (GPT-5.6-Sol) -->\n\tint score(int iValue, bool bFast);\n};\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.h", old, new), [])

    def test_sas_named_parameter_change_is_optional(self):
        old = "int Worker::SAS_score(int iValue)\n{\n\treturn iValue;\n}\n"
        new = "int Worker::SAS_score(int iValue, bool bFast)\n{\n\treturn iValue;\n}\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])

    def test_python_parameter_change_is_checked(self):
        old = "def render(value):\n    return value\n"
        bad = "def render(value, compact=False):\n    return value\n"
        good = "# <!-- custom: Add compact so callers can request the short representation directly. (GPT-5.6-Sol) -->\ndef render(value, compact=False):\n    return value\n"
        self.assertTrue(any("parameters changed" in error for error in self.errors("LLM_Helpers/test.py", old, bad)))
        self.assertEqual(self.errors("LLM_Helpers/test.py", old, good), [])

    def test_return_type_change_requires_comment_in_header_and_definition(self):
        for path, old, new in (
            ("CvGameCoreDLL/Test.cpp", "void Worker::capture() {}\n", "bool Worker::capture() { return true; }\n"),
            ("CvGameCoreDLL/Test.h", "class Worker { void capture(); };\n", "class Worker { bool capture(); };\n"),
        ):
            with self.subTest(path=path):
                self.assertTrue(any("return type changed" in error for error in self.errors(path, old, new)))
                comment = "// <!-- custom: Return success so callers can distinguish failed capture from an empty result. (GPT-6.1-Sol) -->\n"
                self.assertEqual(self.errors(path, old, comment + new), [])

    # <!-- custom: Test the layout rule separately from return-type provenance, which compares tokens. (GPT-6.2-Sol) -->
    def test_return_type_reflow_is_a_layout_change_only(self):
        old = "class Worker {\npublic:\n    const Item* capture();\n};\n"
        new = "class Worker {\npublic:\n    inline const Item *\n    capture();\n};\n"
        errors = self.errors("CvGameCoreDLL/Test.h", old, new)
        self.assertEqual(len(errors), 1)
        self.assertIn("one-line C++ signature for capture", errors[0])

    def test_removing_first_cpp_function_preserves_next_return_type(self):
        prefix = '#include "CvGameCoreDLL.h"\n\n'
        next_function = "int Worker::score() { return 1; }\n"
        old = prefix + "void legacy() {}\n\n" + next_function
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, prefix + next_function), [])

    def test_cpp_save_layout_gates_reject_new_thresholds(self):
        path = "CvGameCoreDLL/Test.cpp"
        for comparison in (
            "uiFlag < 23",
            "m_uiSaveFlag <= 28u",
            "uiSaveStreamFlag >= SASSaveStreamFormat::CV_PLAYER",
            "getLoadedSaveStreamFlag() > 0",
            "23 >\n        iSaveVersion",
            "1 <= savegameVersion",
            "iSaveVersion == 1",
            "1 != savegameVersion",
        ):
            with self.subTest(comparison=comparison):
                code = "void load() { if (" + comparison + ") readLegacy(); }\n"
                self.assertTrue(any("new save-layout version gate" in error for error in self.errors(path, "", code)))

    def test_cpp_save_layout_gates_leave_existing_checks_and_flags_alone(self):
        path = "CvGameCoreDLL/Test.cpp"
        old = "void load() { if (uiFlag >= 28) readExtra(); }\n"
        reflowed = "void load() {\n    if (28 <=\n        uiFlag) readExtra();\n}\n"
        self.assertEqual(checker.cpp_save_layout_gate_errors(path, old, reflowed), [])
        self.assertEqual(len(checker.cpp_save_layout_gate_errors(path, old, old + reflowed)), 1)
        self.assertEqual(len(checker.cpp_save_layout_gate_errors(path, old, old.replace("28", "29"))), 1)
        unrelated = 'uiFlag = SASSaveStreamFormat::CV_GAME;\nif (uiFlagBits < 23) run();\nprint("if (uiFlag < 23)");\n// if (uiFlag < 23)\n'
        self.assertEqual(checker.cpp_save_layout_gate_errors(path, "", unrelated), [])
        self.assertEqual(checker.cpp_save_layout_gate_errors(path, old, ""), [])

    def test_cpp_save_layout_check_rejects_retired_helpers(self):
        path = "CvGameCoreDLL/Test.cpp"
        for statement in (
            "m_aTargetCities[eLoopPlayer].validateOwner();",
            "MissionDataLegacy mission;",
            "LegacyArrayEnumMap<ReligionTypes, int>::convert(counts, stream);",
            "team.AI_finalizeInit();",
            "gameText.setAlwaysShowPlotCulture(true);",
            "void reset(MapData* data, bool bResetPlotExtraData);",
        ):
            with self.subTest(statement=statement):
                self.assertTrue(any("new save-layout compatibility helper" in error
                                    for error in self.errors(path, "", statement + "\n")))
                self.assertEqual(checker.cpp_save_layout_gate_errors(path, statement, statement), [])
        valid = 'counts.readArray<int>(stream);\nprint("MissionDataLegacy");\n// item.validateOwner();\n'
        self.assertEqual(checker.cpp_save_layout_gate_errors(path, "", valid), [])

    def test_cpp_signature_wrap_only_rejects_new_splits(self):
        old = "bool Worker::spread(int iUnit, bool bFast) const\n{ return true; }\n"
        wrapped = "bool Worker::spread(int iUnit,\n        bool bFast) const\n{ return true; }\n"
        path = "CvGameCoreDLL/Test.cpp"
        self.assertTrue(any("one-line C++ signature" in error for error in self.errors(path, old, wrapped)))
        self.assertEqual(self.errors(path, wrapped, wrapped.replace("return true", "return false")), [])
        self.assertEqual(self.errors(path, "", wrapped), [])

    def test_cpp_signature_wrap_detects_parameter_edits_and_qualifiers(self):
        old = "bool Worker::spread(int iUnit, bool bFast) const\n{ return true; }\n"
        for new in (
            "bool Worker::spread(int iUnit,\n        bool bQuick) const\n{ return true; }\n",
            "bool Worker::spread(int iUnit, bool bFast)\n        const\n{ return true; }\n",
        ):
            with self.subTest(new=new):
                self.assertTrue(any("one-line C++ signature" in error for error in self.errors("CvGameCoreDLL/Test.cpp", old, new)))

    def test_return_change_preserves_unchanged_overloads(self):
        old = "int Worker::capture(int id) { return id; }\nvoid Worker::capture() {}\n"
        new = "int Worker::capture(int id) { return id; }\nbool Worker::capture() { return true; }\n"
        changes = checker.changed_signatures(old, new, ".cpp")
        self.assertEqual(len(changes), 1)
        self.assertEqual((changes[0][0].return_type, changes[0][1].return_type), ("void", "bool"))

    def test_clear_cpp_and_python_renames_require_comment(self):
        for path, old, new, prefix in (
            ("CvGameCoreDLL/Test.cpp", "int Worker::score(int id) { return id; }\n", "int Worker::rank(int id) { return id; }\n", "//"),
            ("Assets/Python/Test.py", "def score(value):\n    return value\n", "def rank(value):\n    return value\n", "#"),
            ("CvGameCoreDLL/Test.h", "int score(int id);\n", "int SAS_rank(int id);\n", "//"),
        ):
            with self.subTest(path=path):
                self.assertTrue(any("function renamed" in error for error in self.errors(path, old, new)))
                comment = prefix + " <!-- custom: Rename scoring to ranking to clarify its caller-facing purpose. (GPT-6.1-Sol) -->\n"
                self.assertEqual(self.errors(path, old, comment + new), [])

    def test_new_function_and_ambiguous_or_distant_replacements_are_not_renames(self):
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", "int Worker::score() { return 1; }\n", "int Worker::score() { return 1; }\nbool Worker::capture() { return true; }\n"), [])
        old = "void first() {}\nint barrier;\nvoid other() {}\n"
        new = "int barrier;\nvoid other() {}\nvoid last() {}\n"
        self.assertEqual(checker.changed_signatures(old, new, ".cpp"), [])
        self.assertEqual(checker.changed_signatures("void oldOne();\nvoid oldTwo();\n", "void newOne();\nvoid newTwo();\n", ".h"), [])

    def test_python_return_annotation_change_is_checked(self):
        old = "def capture(value) -> int:\n    return value\n"
        new = "def capture(value) -> bool:\n    return bool(value)\n"
        self.assertTrue(any("return type changed" in error for error in self.errors("LLM_Helpers/test.py", old, new)))

    def test_new_file_functions_do_not_require_changed_parameter_notes(self):
        new = "def run(value):\n    return value\n"
        self.assertEqual(self.errors("LLM_Helpers/new_helper.py", None, new), [])

    def test_new_cpp_file_requires_include_rationale(self):
        bad = '#include "CvGame.h"\nint value;\n'
        good = '// <!-- custom: CvGame.h supplies complete game getters used by this source. (GPT-6.1-Sol) -->\n' + bad
        self.assertTrue(any("include/import change" in error for error in self.errors("CvGameCoreDLL/New.cpp", None, bad)))
        self.assertEqual(self.errors("CvGameCoreDLL/New.cpp", None, good), [])

    def test_new_python_file_requires_import_rationale(self):
        bad = "import argparse\nvalue = 1\n"
        good = "# <!-- custom: argparse exposes the helper's command-line options. (GPT-6.1-Sol) -->\n" + bad
        self.assertTrue(any("include/import change" in error for error in self.errors("LLM_Helpers/new.py", None, bad)))
        self.assertEqual(self.errors("LLM_Helpers/new.py", None, good), [])

    def test_distant_comment_cannot_cover_new_file_dependency(self):
        new = "# <!-- custom: Explain a later calculation. (GPT-6.1-Sol) -->\n" + "\n" * 12 + "import argparse\n"
        self.assertTrue(any("include/import change" in error for error in self.errors("LLM_Helpers/new.py", None, new)))

    def test_each_dependency_requires_nearby_rationale(self):
        new = "# <!-- custom: argparse handles CLI options. (GPT-6.1-Sol) -->\nimport argparse\n" + "\n" * 12 + "import pathlib\n"
        errors = self.errors("LLM_Helpers/new.py", None, new)
        dependency_errors = [error for error in errors if "include/import change" in error]
        self.assertEqual(len(dependency_errors), 1)
        self.assertIn("pathlib", dependency_errors[0])

    def test_untouched_inherited_includes_do_not_need_new_comments(self):
        old = '#include "Inherited.h"\nint value = 1;\n'
        new = '#include "Inherited.h"\nint value = 2;\n'
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])

    def test_shared_comment_can_explain_related_new_dependencies(self):
        new = '// <!-- custom: vector stores fixture rows and string holds their text. (GPT-6.1-Sol) -->\n#include <vector>\n#include <string>\n'
        self.assertEqual(self.errors("tests/New.cpp", None, new), [])


    def test_single_line_custom_comment_does_not_absorb_following_legacy_comment(self):
        old = "// <!-- custom: Existing rationale. (GPT-5.6-Sol) -->\nint value = 1;\n"
        new = "// <!-- custom: Existing rationale. (GPT-5.6-Sol) -->\n// New untagged prose.\nint value = 1;\n"
        self.assertTrue(any("new/rewritten non-custom comment" in error for error in self.errors("CvGameCoreDLL/Test.cpp", old, new)))

    def test_variable_construction_is_not_treated_as_function_signature(self):
        source = "void Test::run()\n{\n\tTradeData peaceTreaty(TRADE_PEACE_TREATY);\n}\n"
        names = [sig.name for sig in checker.cpp_signatures(source)]
        self.assertIn("Test::run", names)
        self.assertNotIn("peaceTreaty", names)

    def test_wonderingabout_is_valid_custom_comment_credential(self):
        old = "int value = 1;\n"
        new = "// <!-- custom: User-authored explanation. (wonderingabout) -->\nint value = 1;\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])

    # <!-- custom: The noqa below is literal fixture text, not an active lint suppression; it verifies that machine directives do not require explanatory-comment authorship markers. (GPT-6.1-Sol) -->
    def test_boilerplate_and_directive_comments_are_exempt(self):
        old = ""
        new = (
            "# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)\n"
            "# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)\n"
            "value = call()  # noqa\n"
        )
        self.assertEqual(self.errors("LLM_Helpers/new_helper.py", old, new), [])


    # <!-- custom: Use a real Git fixture to verify that restoring checks under new paths preserves comment provenance across renames. (GPT-6.1-Sol) -->
    def test_rename_preserves_inherited_comments_but_checks_new_comments(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=repo, stderr=subprocess.DEVNULL).decode().strip()
            git("init", "-q")
            git("config", "user.name", "CI fixture")
            git("config", "user.email", "fixture@example.invalid")
            git("config", "commit.gpgsign", "false")
            original = repo / "LLM_Helpers/old_helper.py"
            original.parent.mkdir()
            original.write_text("# Inherited explanation.\n" + "".join("value_%d = %d\n" % (i, i) for i in range(20)), encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "fixture base")
            base = git("rev-parse", "HEAD")
            moved = original.with_name("new_helper.py")
            original.rename(moved)
            git("add", "-A")
            self.assertEqual(checker.check(repo, base)[0], [])
            moved.write_text(moved.read_text(encoding="utf-8") + "# Newly authored untagged explanation.\n", encoding="utf-8")
            git("add", "-A")
            self.assertTrue(any("new/rewritten non-custom comment" in error for error in checker.check(repo, base)[0]))


    # <!-- custom: An upstream merge keeps upstream's own comments word for word; they count as inherited through MERGE_HEAD before the merge commit and through its second parent after, while a reworded copy still fails. (Claude code Opus 5.5) -->
    def test_upstream_merge_comments_are_inherited(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=repo, stderr=subprocess.DEVNULL).decode().strip()
            # <!-- custom: The fixture file has no SAS header, which another rule reports; only the comment rule is under test. (Claude code Opus 5.5) -->
            def comment_errors():
                return [error for error in checker.check(repo, base)[0] if "new/rewritten non-custom comment" in error]
            git("init", "-q")
            git("config", "user.name", "CI fixture")
            git("config", "user.email", "fixture@example.invalid")
            git("config", "commit.gpgsign", "false")
            path = repo / "PrivateMaps/Map.py"
            path.parent.mkdir()
            body = "".join("value_%d = %d\n" % (i, i) for i in range(20))
            path.write_text(body, encoding="utf-8")
            git("add", ".")
            git("commit", "-qm", "fixture base")
            base = git("rev-parse", "HEAD")
            git("checkout", "-qb", "upstream")
            path.write_text("# advc.oxi: New method to replace erroneous uses of getCirclePoints\n" + body, encoding="utf-8")
            git("commit", "-qam", "upstream comment")
            upstream = git("rev-parse", "HEAD")
            git("checkout", "-q", base)
            git("merge", "-q", "--no-commit", "--no-ff", upstream)
            self.assertFalse(comment_errors())
            git("commit", "-qm", "merge upstream")
            self.assertFalse(comment_errors())
            path.write_text("# advc.oxi: A reworded upstream note\n" + body, encoding="utf-8")
            self.assertTrue(comment_errors())


    # <!-- custom: Spacing fixtures cover inserted and deletion-created separators, inherited cleanup, and multiline payloads whose blank rows belong to captured data rather than source layout. (GPT-6.1-Sol) -->
    def test_new_blank_separators_in_each_source_language(self):
        for suffix, first, last in ((".py", "value = 1", "other = 2"), (".cpp", "int value;", "int other;"), (".xml", "<root>", "</root>")):
            with self.subTest(suffix=suffix):
                old = first + "\n\n\n" + last + "\n"
                self.assertEqual(checker.blank_line_errors("fixture" + suffix, "", old, suffix), [])
                new = first + "\n\n\n\n" + last + "\n"
                self.assertEqual(len(checker.blank_line_errors("fixture" + suffix, old, new, suffix)), 1)

    def test_inherited_blank_separators_can_be_kept_or_cleaned(self):
        old = "value = 1\n" + " \n" * 5 + "other = 2\n"
        for count in (3, 4, 5):
            with self.subTest(count=count):
                new = "value = 1\n" + "\n" * count + "other = 3\n"
                self.assertEqual(checker.blank_line_errors("fixture.py", old, new, ".py"), [])
        extended = "value = 1\n" + "\n" * 6 + "other = 2\n"
        self.assertEqual(len(checker.blank_line_errors("fixture.py", old, extended, ".py")), 1)

    def test_deletion_can_join_short_blank_separators(self):
        old = "value = 1\n\n\nremoved = 0\n\n\nother = 2\n"
        new = old.replace("removed = 0\n", "")
        self.assertEqual(len(checker.blank_line_errors("fixture.py", old, new, ".py")), 1)

    def test_literal_text_and_block_comments_preserve_blank_rows(self):
        gap = "\n" * 4
        cases = [
            (".py", 'value = """head' + gap + 'tail"""\n'),
            (".py", 'value = f"""head' + gap + '{1}"""\n'),
            (".cpp", 'const char* value = R"tag(head' + gap + 'tail)tag";\n'),
            (".cpp", '/* head' + gap + 'tail */\n'),
            (".xml", '<root>head' + gap + 'tail</root>\n'),
            (".xml", '<root><![CDATA[head' + gap + 'tail]]></root>\n'),
            (".xml", '<!-- head' + gap + 'tail -->\n'),
        ]
        for suffix, source in cases:
            with self.subTest(suffix=suffix, source=source):
                self.assertEqual(checker.blank_line_errors("fixture" + suffix, "", source, suffix), [])

    # <!-- custom: Check the catalog's zero/three convention separately from ordinary XML, including retained bad separators and meaningful blank rows inside payloads. (GPT-6.1-Sol) -->
    def test_sas_define_catalog_separators(self):
        path = "Assets/XML/GlobalDefines_advciv_sas.xml"
        for count in (0, 1, 2, 3, 4):
            source = '<Civ4Defines>\n' + '\n' * count + '</Civ4Defines>\n'
            self.assertEqual(len(checker.blank_line_errors(path, source, source, '.xml')), int(count not in (0, 3)))
        payload = '<Civ4Defines><!-- preserved\n\ncomment --><DefineTextVal>head\n\n\ntail</DefineTextVal><![CDATA[head\n\ntail]]></Civ4Defines>\n'
        self.assertEqual(checker.blank_line_errors(path, '', payload, '.xml'), [])
        ordinary = '<root>\n\n</root>\n'
        self.assertEqual(checker.blank_line_errors('Assets/XML/GlobalDefines.xml', '', ordinary, '.xml'), [])

    def test_blank_separator_findings_are_collected_together(self):
        source = "value = 1\n" + "\n" * 3 + "other = 2\n" + "\n" * 4 + "last = 3\n"
        self.assertEqual(len(checker.blank_line_errors("fixture.py", "", source, ".py")), 2)

    # <!-- custom: Modernizing disabled logBBAI rows failed as rewritten inherited comments; disabled code may now be rewritten beside a custom note, while prose, unannotated rewrites and dropped markers still fail. (Claude code Opus 5.5) -->
    def test_disabled_code_rewrites_beside_custom_note(self):
        note = "// <!-- custom: Disabled row kept in the current record format. (Claude code Opus 5.5) -->\n"
        old = "int value = 1;\n//if (gUnitLogLevel > 2) logBBAI(\"    %S GP slow modifier: %d\", szName, iValue);\nint other = 2;\n"
        new = "int value = 1;\n" + note + "//if (gUnitLogLevel > 2) logBBAI(\"GREAT_PERSON_SLOW_VALUE civ=%S value=%d\", szName, iValue);\nint other = 2;\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", old, new), [])
        unannotated = new.replace(note, "")
        self.assertTrue(any("new/rewritten non-custom comment" in error for error in self.errors("CvGameCoreDLL/Test.cpp", old, unannotated)))
        prose_old = "int value = 1;\n// Inherited note explains the branch.\n//if (bLog) logBBAI(\"    old\");\nint other = 2;\n"
        prose_new = "int value = 1;\n" + note + "// Inherited note explains the branch differently.\n//if (bLog) logBBAI(\"NEW_ROW\");\nint other = 2;\n"
        self.assertTrue(any("new/rewritten non-custom comment" in error for error in self.errors("CvGameCoreDLL/Test.cpp", prose_old, prose_new)))
        kept_old = "int value = 1;\n// if (iValue > /* advc.131: */ 0)\n// \tlogBBAI(\"    old %d\", iValue);\nint other = 2;\n"
        kept_new = "int value = 1;\n" + note + "// if (iValue > /* advc.131: */ 0)\n// \tlogBBAI(\"NEW_ROW value=%d\", iValue);\nint other = 2;\n"
        self.assertEqual(self.errors("CvGameCoreDLL/Test.cpp", kept_old, kept_new), [])
        dropped = kept_new.replace(" /* advc.131: */", "")
        self.assertTrue(any("dropped provenance reference" in error for error in self.errors("CvGameCoreDLL/Test.cpp", kept_old, dropped)))

    def test_disabled_python_and_xml_code_rewrites(self):
        py_note = "# <!-- custom: Disabled call kept in the current format. (Claude code Opus 5.5) -->\n"
        py_old = "value = 1\n# printRecord(\"old\", value)\nother = 2\n"
        py_new = "value = 1\n" + py_note + "# writeRecord(\"NEW_ROW\", value=value)\nother = 2\n"
        self.assertEqual(self.errors("Assets/Python/Test.py", py_old, py_new), [])
        py_prose = "value = 1\n" + py_note + "# The old call printed a sentence\nother = 2\n"
        self.assertTrue(any("new/rewritten non-custom comment" in error for error in self.errors("Assets/Python/Test.py", py_old, py_prose)))
        xml_note = "<!-- custom: Disabled define kept beside its replacement. (Claude code Opus 5.5) -->\n"
        xml_old = "<Root>\n<!--<Define><DefineName>OLD_NAME</DefineName></Define>-->\n</Root>\n"
        xml_new = "<Root>\n" + xml_note + "<!--<Define><DefineName>NEW_NAME</DefineName></Define>-->\n</Root>\n"
        self.assertEqual(self.errors("Assets/XML/Test.xml", xml_old, xml_new), [])

    # <!-- custom: A KI reference alone on a comment's last line failed review on 2026-11-21; it belongs at the end of the line before. (Claude code Opus 5.5) -->
    def test_stranded_ki_reference_line(self):
        old = "value = 1\n"
        stranded = "value = 1\n# <!-- custom: The sliders line up with the scoreboard.\n# See KI#1103 for the history. (Claude code Opus 5.5) -->\nother = 2\n"
        self.assertTrue(any("starts with a KI reference" in error for error in self.errors("Assets/Python/Test.py", old, stranded)))
        closing = "value = 1\n# <!-- custom: The sliders line up with the scoreboard.\n# The history came first. See KI#1103. (Claude code Opus 5.5) -->\nother = 2\n"
        self.assertEqual(self.errors("Assets/Python/Test.py", old, closing), [])
        cpp = "int value = 1;\n// <!-- custom: The proxies record once.\n// See KI#605. (Claude code Opus 5.5) -->\nint other = 2;\n"
        self.assertTrue(any("starts with a KI reference" in error for error in self.errors("CvGameCoreDLL/Test.cpp", "int value = 1;\n", cpp)))

    # <!-- custom: Every rule is listed as repo-wide or diff-only, and dropping one from its list fails the registry, so a new rule cannot be added without that decision (the user, 2026-11-21). (Claude code Opus 5.5) -->
    def test_rule_registry(self):
        self.assertEqual(checker.rule_registry_errors(), [])
        saved = checker.REPO_WIDE_RULES
        try:
            checker.REPO_WIDE_RULES = tuple(name for name in saved if name != "stranded_reference_errors")
            self.assertTrue(any("stranded_reference_errors is in neither" in error for error in checker.rule_registry_errors()))
        finally:
            checker.REPO_WIDE_RULES = saved


if __name__ == "__main__":
    unittest.main()
