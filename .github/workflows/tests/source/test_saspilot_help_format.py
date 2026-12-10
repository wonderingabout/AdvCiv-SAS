# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Every SASPilot command has a help, and each help is a tuple written one part per line, its last part "args: ...".
# Long helps had become lists while the rest stayed strings, and the user asked whether the two forms would drift (2026-12-03); one form also gives the argument names a fixed place, which SASPilotCore read from the last "args:" of a text that could hold "Without args:" too.
# The source is matched line by line, as a missing comma joins two parts without an error, and a one-part tuple without its comma is a plain string. (Claude code Opus 5.5) -->
# <!-- custom: re matches the helps in each game file, which pathlib finds. (Claude code Opus 5.5) -->
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[4]
STRING = r'"(?:[^"\\\n]|\\.)+"'
HELP = re.compile(r'^_HELP\["(\w+)"\] = \(\n(?:\t' + STRING + r',\n)+\t"args: (?:[^"\\\n]|\\.)+",\n\)\n', re.M)


class HelpFormatTests(unittest.TestCase):
    def test_every_help_is_a_tuple_of_parts_ending_with_args(self):
        wrong = []
        commands = 0
        for path in sorted((ROOT / "SASPilot/game").glob("*.py")):
            text = path.read_text(encoding="utf-8")
            defined = re.findall(r"^def cmd_(\w+)\(", text, re.M)
            assigned = re.findall(r'^[ \t]*_HELP\["(\w+)"\] ?=', text, re.M)
            formatted = HELP.findall(text)
            commands += len(defined)
            wrong += ["%s: %s has no help" % (path.name, name) for name in defined if name not in assigned]
            wrong += ["%s: %s" % (path.name, name) for name in assigned if name not in formatted or assigned.count(name) > 1]
        self.assertGreater(commands, 100)
        self.assertEqual([], wrong, "helps not written as _HELP[\"name\"] = ( with one \"part\", per line, \"args: ...\", last and ) alone; split_saspilot_help.py --apply rewrites a help given as one string")


    # <!-- custom: Each part reads as a sentence, so it starts with a capital, or with code such as "right=1" or "fogEdge", has no semicolon, and ends as a sentence does; the parts had been cut at semicolons, leaving lowercase lines ending in ";" (the user, 2026-12-03). (Claude code Opus 5.5) -->
    def test_every_part_is_a_sentence(self):
        wrong = []
        for path in sorted((ROOT / "SASPilot/game").glob("*.py")):
            for match in HELP.finditer(path.read_text(encoding="utf-8")):
                for part in re.findall(r'^\t"(.*)",$', match.group(0), re.M)[:-1]:
                    if "; " in part or part[-1] not in ".:!?" or re.match(r"[a-z]+[ ,.:]?( |$)", part):
                        wrong.append("%s: %s" % (match.group(1), part[:80]))
        self.assertEqual([], wrong)


if __name__ == "__main__":
    unittest.main()
