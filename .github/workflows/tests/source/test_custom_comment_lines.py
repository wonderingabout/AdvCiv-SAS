# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: A line of an AdvCiv-SAS custom comment does not end in ";" with the next one going on in lowercase: each line is its own sentence.
# SASPilot's helps, on the SASPilot branch, had been cut that way, and the user saw it as a bad precedent for agents, who copy the style they see (2026-12-03); the nine comments that did it were fixed with this test. (Claude code Opus 5.5) -->
# <!-- custom: re matches comment lines, subprocess lists the tracked files and pathlib reads them. (Claude code Opus 5.5) -->
from pathlib import Path
import re
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[4]
LOWERCASE = re.compile(r"\s*(?:#|//)\s*[a-z]+\b")
# <!-- custom: Commented-out code, such as "new CvPopupInfo(...);", ends so too. (Claude code Opus 5.5) -->
CODE_END = re.compile(r"[)}];\s*$")


def cut_lines(text):
    found = []
    inside = False
    lines = text.split("\n")
    for number, line in enumerate(lines[:-1], 1):
        inside = inside or "<!-- custom:" in line
        if inside and "-->" not in line and line.rstrip().endswith(";") and not CODE_END.search(line) and LOWERCASE.match(lines[number]):
            found.append(number)
        if "-->" in line:
            inside = False
    return found


class CustomCommentLineTests(unittest.TestCase):
    def test_finds_a_line_cut_at_a_semicolon(self):
        self.assertEqual([1], cut_lines("# <!-- custom: First;\n# second. (X) -->\n"))
        self.assertEqual([1], cut_lines("code(); // <!-- custom: First;\n// second. (X) -->\n"))
        self.assertEqual([], cut_lines("# <!-- custom: First; second.\n# Third. (X) -->\n"))

    def test_no_custom_comment_line_is_cut_at_a_semicolon(self):
        files = subprocess.run(["git", "ls-files", "-z", "*.py", "*.cpp", "*.h"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8").split("\0")
        wrong = []
        for name in files:
            if name and not name.startswith(("_0_Legacy/", "LLM_Helpers/context/")) and (ROOT / name).is_file():
                wrong += ["%s:%d" % (name, number) for number in cut_lines((ROOT / name).read_bytes().decode("utf-8", "replace").replace("\r\n", "\n"))]
        self.assertEqual([], wrong, "write each line as its own sentence, with a capital and a full stop")


if __name__ == "__main__":
    unittest.main()
