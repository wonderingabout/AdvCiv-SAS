#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: runtime Python compares inputClass.getData() with a key code only for a key press.
# <!-- custom: getData() is a key code only for NOTIFY_CHARACTER: a table row's selection arrives as NOTIFY_LISTBOX_ITEM_SELECTED with the row number there, so an unguarded getData() == KB_RETURN took row 44 for Enter.
# Clicking the Info Screen Timeline's row 44 sent 44 (2026-12-05), and five screens closed on such a check, vanilla's Info Screen, Top Civs and Tech Splash, BUG's two tech windows, and SAS's World Advisor. See KI#1123. (Claude code Opus 5.5) -->

from pathlib import Path
import argparse
import ast
import re
import sys

# <!-- custom: xml_defines from the workflows' lib/ gives the repository root, as the other build checks find it. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))

from xml_defines import get_default_repo_root

# <!-- custom: The folders the game runs Python from, one list for every runtime Python check. (Claude code Opus 5.5) -->
from runtime_python import RUNTIME_PYTHON_DIRS
SCAN_RELATIVE_DIRS = tuple(Path(folder) for folder in RUNTIME_PYTHON_DIRS)
STATEMENT_START = re.compile(r"^\s*(?:if|elif|while)\s+(.*):\s*$", re.S)


def _indent(line):
	return len(line) - len(line.lstrip("\t "))


# <!-- custom: The line without a trailing comment, so a guard named only in a comment does not count; a # inside a string would end it early, which the screens' handleInput lines do not have. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _code(line):
	return line.split("#", 1)[0].rstrip()


def _names(node):
	return set(getattr(child, "attr", getattr(child, "id", None)) for child in ast.walk(node))


# <!-- custom: The object a method is called on, such as inputClass in inputClass.getData(), as text, so a guard can be tied to the input it tests: Codex's review saw a guard on one input object's notify code accepted for another's data. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _receivers(node, method):
	return set(ast.dump(call.func.value) for call in ast.walk(node) if isinstance(call, ast.Call) and getattr(call.func, "attr", None) == method and isinstance(call.func, ast.Attribute))


def _is_press(node):
	return isinstance(node, ast.Compare) and any(isinstance(op, ast.Eq) for op in node.ops) and "NOTIFY_CHARACTER" in _names(node)


def _is_key_comparison(node):
	if not isinstance(node, ast.Compare) or not any(isinstance(op, ast.Eq) for op in node.ops):
		return False
	sides = [node.left] + list(node.comparators)
	reads = [side for side in sides if isinstance(side, ast.Call) and getattr(side.func, "attr", None) == "getData"]
	keys = [side for side in sides if [name for name in _names(side) if name and name.startswith("KB_")]]
	return bool(reads and keys)


# <!-- custom: The inputs a condition is true for only on a key press: the receivers of its NOTIFY_CHARACTER tests, or ANY_INPUT for a test on a saved code, such as the Info Screen's "code == NotifyCode.NOTIFY_CHARACTER", whose input this cannot see; an and joins its parts' inputs, and anything else gives none. (Claude code Opus 5.5) -->
ANY_INPUT = "*"


def _press_inputs(node):
	if _is_press(node):
		return _receivers(node, "getNotifyCode") or set([ANY_INPUT])
	if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.And):
		found = set()
		for value in node.values:
			found |= _press_inputs(value)
		return found
	return set()


def _is_guarded(comparison, inputs):
	return ANY_INPUT in inputs or bool(_receivers(comparison, "getData")) and _receivers(comparison, "getData") <= inputs


# <!-- custom: The key comparisons a condition reaches without a key-press test of the same input before them in the same and: an or gives no guard to its parts, and an and guards each part after the test.
# Codex's review found that a first version, which looked for the word NOTIFY_CHARACTER on the line or above, accepted "notify == NOTIFY_CHARACTER or getData() == KB_RETURN", which still closes on row 44, a bare comparison with the word in a trailing comment, and a reversed comparison; a second, which refused any "or" on the line, refused the advisors' correct "press and (key or key)".
# Parsing the condition settles both. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _unguarded(node, inputs):
	if _is_key_comparison(node):
		return not _is_guarded(node, inputs) and [node] or []
	if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.And):
		found = []
		for value in node.values:
			found += _unguarded(value, inputs)
			inputs = inputs | _press_inputs(value)
		return found
	found = []
	for child in ast.iter_child_nodes(node):
		found += _unguarded(child, inputs)
	return found


# <!-- custom: The if, elif or while statement holding a line, as (first line, condition), joining up to five lines above and below, as a condition split over lines, such as the Info Screen's, or a comparison split after getData(), which Codex's review saw a line-by-line scan miss. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _statement(lines, index):
	for first in range(index, max(-1, index - 6), -1):
		if not STATEMENT_START.match(_code(lines[first]).strip() + (_code(lines[first]).strip().endswith(":") and "" or ":")):
			continue
		for last in range(index, min(len(lines), index + 6)):
			text = "\n".join(_code(line) for line in lines[first:last + 1]).strip()
			statement = STATEMENT_START.match(text)
			if not statement:
				continue
			try:
				return (first, ast.parse("(" + statement.group(1) + "\n)", mode="eval").body)
			except SyntaxError:
				continue
	return None


def _enclosing_inputs(lines, first):
	inputs = set()
	depth = _indent(lines[first])
	for previous in range(first - 1, -1, -1):
		line = lines[previous]
		if not line.strip() or line.lstrip().startswith("#"):
			continue
		if _indent(line) < depth:
			code = _code(line).strip()
			if code.startswith("def "):
				return inputs
			if code.split()[0] in ("if", "elif"):
				enclosing = _statement(lines, previous)
				if enclosing is not None:
					inputs |= _press_inputs(enclosing[1])
			depth = _indent(line)
	return inputs


# <!-- custom: The first lines, 0-based, of the statements in a file's lines whose key comparisons no key-press test guards. (Claude code Opus 5.5) -->
def unguarded_statements(lines):
	found = []
	seen = set()
	for index, line in enumerate(lines):
		code = _code(line)
		if line.lstrip().startswith("#") or not ("getData()" in code or "InputTypes.KB_" in code):
			continue
		statement = _statement(lines, index)
		if statement is None or statement[0] in seen:
			continue
		seen.add(statement[0])
		(first, condition) = statement
		unguarded = _unguarded(condition, set())
		if unguarded and [comparison for comparison in unguarded if not _is_guarded(comparison, _enclosing_inputs(lines, first))]:
			found.append(first)
	return found


def find_problems(repo_root):
	problems = []
	for relative in SCAN_RELATIVE_DIRS:
		for path in sorted((repo_root / relative).rglob("*.py")):
			lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
			for first in unguarded_statements(lines):
				problems.append("%s:%d: getData() compared with a key code outside a NOTIFY_CHARACTER test of the same input; a table row's selection sends its row number there, so row 44 passes for Enter (KI#1123)" % (path.relative_to(repo_root).as_posix(), first + 1))
	return problems


def main():
	parser = argparse.ArgumentParser(description="Check that runtime Python compares getData() with a key code only for NOTIFY_CHARACTER.")
	parser.add_argument("--repo-root", type=Path, default=get_default_repo_root())
	args = parser.parse_args()
	problems = find_problems(args.repo_root.resolve())
	for problem in problems:
		print("ERROR: " + problem)
	if problems:
		print("FAIL key checks outside a key press (%d)" % len(problems))
		return 1
	print("PASS key checks only for a key press")
	return 0


if __name__ == "__main__":
	sys.exit(main())
