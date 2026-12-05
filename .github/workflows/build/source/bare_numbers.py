#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Two kinds of bare number in new or edited code must become a name or a setting, or say why not in a "ci_bare_number:" comment.
# The diplomacy screen's commits compared iBackground with 1 and a header part with 0, and fixed a row's height as "int const iOfferRow = 32;" inside a function; the user found them while reviewing and asked whether CI could ask for a reason instead (2026-12-04).
# Only lines the change adds are read: older ones are mostly inherited, such as BUG's option values explained by comments, and base AdvCiv's AI weights. (Claude code Opus 5.5) -->

# <!-- custom: argparse parses the options, Counter counts the older lines, os reads GitHub's environment, pathlib finds the files, re finds the numbers, sys reports the result. (Claude code Opus 5.5) -->
import argparse
from collections import Counter
import os
from pathlib import Path
import re
import sys

# <!-- custom: ci_markers holds the marker's one spelling, cpp_lex blanks comments and strings, git_context gives the older text, and runtime_python lists the folders the game runs. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from ci_markers import BARE_NUMBER
from cpp_lex import mask_cpp
from git_context import decode_text, ensure_base, git_text, run_git
from runtime_python import RUNTIME_PYTHON_DIRS

ROOT = Path(__file__).resolve().parents[4]
# <!-- custom: A name that says the number is one of several codes; counts, sizes and indexes, such as iSteps > 1, are left alone. (Claude code Opus 5.5) -->
CODE_COMPARE = re.compile(r"\b(?:[a-z]_)?i\w*(?:Mode|State|Status|Kind|Part|Phase|Background|Style|Method|Choice|Reason|Category)\s*(?:==|!=)\s*\d+\b")
# <!-- custom: Indented, so inside a function or class: a constant at the file's top, such as an EXE address or BtS's own size, already stands apart with its comment.
# Values below 10 are rarely tuned. (Claude code Opus 5.5) -->
FIXED_VALUE = re.compile(r"^\s+(?:static\s+)?(?:int\s+const|const\s+int)\s+i\w+\s*=\s*-?\d{2,}\s*;")

# <!-- custom: A Python string on one line, such as a help text naming a comparison (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
PY_STRING = re.compile(r"\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'")


def has_reason(lines, index):
	# <!-- custom: On the line, or in the comment lines right above it. (Claude code Opus 5.5) -->
	if BARE_NUMBER in lines[index]:
		return True
	index -= 1
	while index >= 0 and lines[index].strip().startswith(("//", "#")):
		if BARE_NUMBER in lines[index]:
			return True
		index -= 1
	return False


def number_errors(path, text, old_text):
	lines = text.split("\n")
	is_cpp = path.endswith((".cpp", ".h"))
	code = (mask_cpp(text) if is_cpp else text).split("\n")
	# <!-- custom: A moved or merely shifted line is in the older text too; counted, so a further copy of one is new (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	old_lines = Counter(line.strip() for line in (old_text or "").split("\n"))
	errors = []
	for index, line in enumerate(lines):
		if old_lines[line.strip()] > 0:
			old_lines[line.strip()] -= 1
			continue
		code_line = code[index] if is_cpp else PY_STRING.sub("''", code[index]).split("#", 1)[0]
		if CODE_COMPARE.search(code_line):
			what = "compares a code with a bare number; name its values with an enum, or constants in Python"
		elif is_cpp and FIXED_VALUE.match(code_line):
			what = "fixes a value inside a function; make it an SAS define if a player or modder may want to change it"
		else:
			continue
		if not has_reason(lines, index):
			errors.append("%s:%d %s, or say why not in a '%s' comment: %s" % (path, index + 1, what, BARE_NUMBER, line.strip()[:140]))
	return errors


def main():
	parser = argparse.ArgumentParser(description="Fail when new code compares a code with a bare number or fixes a value inside a function without a reason.")
	parser.add_argument("--base-ref")
	parser.add_argument("--event-name", default=os.environ.get("GITHUB_EVENT_NAME", "local"))
	args = parser.parse_args()
	base = ensure_base(ROOT, args.base_ref, args.event_name)
	if base is None:
		print("PASS bare numbers (no commit to compare with)")
		return 0
	errors = []
	for name in run_git(ROOT, "diff", "--name-only", "--diff-filter=d", base, "--", "CvGameCoreDLL", *RUNTIME_PYTHON_DIRS).stdout.decode("utf-8").splitlines():
		if name.endswith((".cpp", ".h", ".py")):
			errors += number_errors(name, decode_text((ROOT / name).read_bytes()), git_text(ROOT, base, name))
	if errors:
		print("FAIL bare numbers")
		for error in errors:
			print("  - " + error)
		return 1
	print("PASS bare numbers")
	return 0


if __name__ == "__main__":
	sys.exit(main())
