#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Splits a long one-line Python table, a dict, tuple or list literal, into one entry per line: an assignment such as ACTION_ARGS = {...} or a loop such as for (key, label) in ((...), ...):.
# Why: SASPilotClient.py's ACTION_ARGS had grown to 714 characters on one line and its news-label loop to 650, hard to scan, the user noted (2026-12-02); AGENTS.md's Code layout keeps tables and dispatch dicts multi-line, while calls stay on one line, which collapse_multiline_calls.py and collapse_flat_literals.py handle the other way.
# One entry per line also greps better: a search for a key returns its entry alone, not the whole table.
# Each entry keeps its source text as written. The file's AST must stay the same, so the rewrite changes layout only; --sort-keys sorts a dict's keys, checked instead by evaluating the table before and after.
# Python 3's parser reads the file, so a Python 2.4 runtime file with Python 2-only syntax is refused rather than guessed at. First used on SASPilotClient.py's two tables (2026-12-02). (Claude code Opus 5.5) -->
import argparse
import ast
import sys
from pathlib import Path


def entries_of(node):
	if isinstance(node, ast.Dict):
		return list(zip(node.keys, node.values))
	if isinstance(node, (ast.Tuple, ast.List)):
		return [(None, element) for element in node.elts]
	return None


def split_statement(text, line, statement, sort_keys):
	# <!-- custom: Returns the replacement lines, or None when the statement is not a one-line table: an assignment to one name, or a for loop, whose literal holds only literals and ends the line (before the loop's colon). (Claude code Opus 5.5) -->
	# <!-- custom: The literal, not the statement, must sit on the statement's line: a for statement spans its body, so testing the statement's own lines skipped every loop (2026-12-02). (Claude code Opus 5.5) -->
	if isinstance(statement, ast.Assign) and len(statement.targets) == 1:
		literal = statement.value
		tail = ""
	elif isinstance(statement, ast.For) and statement.body and statement.body[0].lineno > statement.lineno:
		literal = statement.iter
		tail = ":"
	else:
		return None
	if literal.lineno != statement.lineno or literal.end_lineno != statement.lineno:
		return None
	entries = entries_of(literal)
	if not entries or len(entries) < 2:
		return None
	try:
		ast.literal_eval(literal)
	except ValueError:
		return None
	encoded = line.encode("utf-8")
	head = encoded[:literal.col_offset].decode("utf-8")
	after = encoded[literal.end_col_offset:].decode("utf-8").rstrip()
	if after != tail:
		return None
	indent = line[:len(line) - len(line.lstrip())]
	step = "\t" if ("\t" in indent or not indent) else "    "
	open_bracket = {ast.Dict: "{", ast.Tuple: "(", ast.List: "["}[type(literal)]
	close_bracket = {ast.Dict: "}", ast.Tuple: ")", ast.List: "]"}[type(literal)]
	# <!-- custom: Only an assigned dict is sorted, never a loop's: sorting changes iteration order, which the key-sorted AST check cannot see, and Codex reproduced a loop over {"z": 1, "a": 2} printing a, z after sorting (2026-12-02).
	# Keys sort by type name, then value, so mixed keys such as "a" and 2 no longer raise TypeError. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if isinstance(literal, ast.Dict) and sort_keys and isinstance(statement, ast.Assign):
		entries = sorted(entries, key=lambda entry: key_order(ast.literal_eval(entry[0])))
	body = [head + open_bracket]
	for key, value in entries:
		value_text = ast.get_source_segment(text, value)
		if key is None:
			body.append(indent + step + value_text + ",")
		else:
			body.append(indent + step + ast.get_source_segment(text, key) + ": " + value_text + ",")
	body.append(indent + close_bracket + tail)
	return body


def split_file(path, min_length, names, sort_keys):
	raw = path.read_bytes()
	newline = "\r\n" if b"\r\n" in raw else "\n"
	text = raw.decode("utf-8").replace("\r\n", "\n")
	try:
		tree = ast.parse(text)
	except SyntaxError as error:
		raise SystemExit("%s: Python 3 cannot parse it (%s), so it is left as it is" % (path, error))
	lines = text.split("\n")
	replacements = []
	for statement in ast.walk(tree):
		if not isinstance(statement, (ast.Assign, ast.For)):
			continue
		line = lines[statement.lineno - 1]
		if len(line) < min_length:
			continue
		if names and not (isinstance(statement, ast.Assign) and isinstance(statement.targets[0], ast.Name) and statement.targets[0].id in names):
			continue
		body = split_statement(text, line, statement, sort_keys)
		if body is not None:
			replacements.append((statement.lineno, body))
	for lineno, body in sorted(replacements, reverse=True):
		lines[lineno - 1:lineno] = body
	new_text = "\n".join(lines)
	new_tree = ast.parse(new_text)
	# <!-- custom: The AST must stay the same; with --sort-keys, after sorting the keys of every dict of constant keys in both trees, as the AST records key order. (Claude code Opus 5.5) -->
	if sort_keys:
		same = ast.dump(KeySorter().visit(tree)) == ast.dump(KeySorter().visit(new_tree))
	else:
		same = ast.dump(tree) == ast.dump(new_tree)
	if not same:
		raise SystemExit("%s: the rewrite changed more than layout; nothing written" % path)
	return new_text.replace("\n", newline), [lineno for lineno, body in sorted(replacements)]


def key_order(value):
	return (type(value).__name__, value)


class KeySorter(ast.NodeTransformer):
	def visit_Dict(self, node):
		self.generic_visit(node)
		if node.keys and all(isinstance(key, ast.Constant) for key in node.keys):
			pairs = sorted(zip(node.keys, node.values), key=lambda pair: key_order(pair[0].value))
			node.keys = [key for key, value in pairs]
			node.values = [value for key, value in pairs]
		return node


def main():
	parser = argparse.ArgumentParser(description="Split long one-line Python tables (dict, tuple or list literals in an assignment or a for loop) into one entry per line, keeping the AST. Example: split_long_literals.py SASPilot/SASPilotClient.py --dry-run")
	parser.add_argument("files", nargs="+", type=Path)
	parser.add_argument("--min-length", type=int, default=300, help="split only lines at least this long (default 300)")
	parser.add_argument("--name", action="append", default=[], help="split only the assignment to this name; repeat for several")
	parser.add_argument("--sort-keys", action="store_true", help="also sort the keys of an assigned dict, never a loop's; this changes the dict's iteration order, so use it only where that order does not matter, such as a lookup table")
	parser.add_argument("--dry-run", action="store_true", help="list what would be split without writing")
	args = parser.parse_args()
	for path in args.files:
		new_text, split_lines = split_file(path, args.min_length, set(args.name), args.sort_keys)
		if not split_lines:
			print("%s: nothing to split" % path)
			continue
		print("%s: %s line(s) %s" % (path, "would split" if args.dry_run else "split", ", ".join(str(lineno) for lineno in split_lines)))
		if not args.dry_run:
			path.write_bytes(new_text.encode("utf-8"))
	return 0


if __name__ == "__main__":
	sys.exit(main())
