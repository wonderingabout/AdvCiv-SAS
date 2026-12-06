#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: KI#300.2's first draft told its two kinds of Timeline events apart with "city" and "player" strings; a misspelt one would have compared false without any error, and the same review found three Sevopedia screens doing the same (2026-11-16).
# So a comparison of runtime Python with a short lowercase string literal must carry a "sas-ci-string-compare-exemption: <reason>" note on its line or the line above, inside a credited custom comment like any other: a label of our own is better as a boolean, a widget or a value that fails when misspelt, while a string read from outside (a BUG option type, XML "true") is fine with its reason.
# Inherited files that compare values read from their own option files are skipped whole. (Claude code Opus 5.5) -->
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
# <!-- custom: The folders the game runs Python from come from lib/runtime_python.py, one list for every runtime Python check, so a new one is added once (2026-11-27). (Claude code Opus 5.5) -->
from runtime_python import RUNTIME_PYTHON_DIRS
SCAN = tuple(Path(folder) for folder in RUNTIME_PYTHON_DIRS)
# <!-- custom: Added the DLL on 2026-12-01: SASGameRecord, the event expiry and, on the SASPilot branch, SASPilot's tooltip lines compared labels of their own as strings, such as szEvent with "EDIT" or a reason with "NON_QUEST_TIMEOUT", which became enums; the user asked whether CI could keep it so.
# An identifier-like literal of any case counts here, as C++ labels are usually uppercase; "-" and "" placeholders are not labels and are left out. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
CPP_SCAN = Path("CvGameCoreDLL")
CPP_LABEL = re.compile(r'L?"[A-Za-z_][A-Za-z0-9_]*"')
CPP_CALL = re.compile(r"\b(?:std::)?(?:strcmp|_stricmp|stricmp|strncmp|_strnicmp|wcscmp|_wcsicmp|wcsncmp)\s*\(|(?:\.|->)\s*(?:compare|Compare|CompareNoCase)\s*\(")
CPP_EQUALITY = re.compile(r"==|!=")
CPP_CONTROL = re.compile(r"(?:if|while|switch|for)\b")
CPP_NOT_SUBJECTS = set(["if", "while", "switch", "for", "std", "compare", "strcmp", "_stricmp", "stricmp", "strncmp", "_strnicmp", "wcscmp", "_wcsicmp", "wcsncmp", "L"])
COMPARE = re.compile(r"""(?:==|!=)\s*u?(["'])[a-z][a-z_]*\1|u?(["'])[a-z][a-z_]*\2\s*(?:==|!=)""")
# <!-- custom: The note's one spelling, kept in lib/ci_markers.py with the other CI markers since 2026-11-25. (Claude code Opus 5.5) -->
from ci_markers import STRING_COMPARE_EXEMPTION as NOTE
# <!-- custom: Inherited files SAS does not extend: BUG's option-type core and unit-naming codes, which compare values read from option files or the player's naming pattern, and Planet Generator, a third-party map script whose options are its own string labels, where SAS only fixes bugs.
# A file SAS edits stays checked with reason notes instead, so a label added there later is still caught: the Customizable Domestic Advisor was first skipped whole, though SAS works in it. (Claude code Opus 5.5) -->
SKIP = {
	"Assets/Python/BUG/BugOptions.py",
	"Assets/Python/Contrib/UnitNameEventManager.py",
	"PrivateMaps/Planet_Generator_0_68.py",
}


def code_part(line):
	# <!-- custom: The comparison must be in code, not in a comment; a '#' inside a string is rare enough here to ignore. (Claude code Opus 5.5) -->
	return line.split("#", 1)[0]


def noted(lines, index):
	return NOTE in lines[index] or (index > 0 and NOTE in lines[index - 1])


def chain_head(lines, index):
	# <!-- custom: The if that starts the if/elif chain holding this elif, so one note above an if covers its elif branches, as in a dispatch on one value. (Claude code Opus 5.5) -->
	line = lines[index]
	indent = line[:len(line) - len(line.lstrip())]
	for back in range(index - 1, -1, -1):
		previous = lines[back]
		if not previous.strip() or previous.startswith(indent + "\t") or previous.startswith(indent + " ") or previous.strip().startswith("#"):
			continue
		if previous.startswith(indent + "elif"):
			continue
		if previous.startswith(indent + "if"):
			return back
		return None
	return None


def cpp_lex(text):
	# <!-- custom: Rewritten on 2026-12-01 after Codex's review: the first version read one physical line at a time, so a comparison split over two lines passed, a marker inside a string counted and a comparison inside an unstarred block comment was flagged.
	# Returns the code with comments blanked and string contents masked, so the structure can be scanned without meeting a quote, paren or semicolon inside one, the string spans, to read a literal from the original text, and the comments, to find the notes. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	code = list(text)
	strings = []
	comments = []
	index = 0
	length = len(text)
	while index < length:
		char = text[index]
		if text.startswith("//", index):
			end = text.find("\n", index)
			end = length if end < 0 else end
			comments.append((index, end, text[index:end]))
			for position in range(index, end):
				code[position] = " "
			index = end
		elif text.startswith("/*", index):
			end = text.find("*/", index + 2)
			end = length if end < 0 else end + 2
			comments.append((index, end, text[index:end]))
			for position in range(index, end):
				if text[position] != "\n":
					code[position] = " "
			index = end
		elif char == '"' or char == "'":
			end = index + 1
			while end < length and text[end] != char and text[end] != "\n":
				end += 2 if text[end] == "\\" else 1
			if char == '"':
				strings.append((index, end + 1))
			for position in range(index + 1, min(end, length)):
				code[position] = "x"
			index = end + 1
		else:
			index += 1
	return "".join(code), strings, comments


def cpp_match_close(code, open_index):
	# <!-- custom: The index of the bracket closing the one at open_index, or the text's end; strings are masked already. (Claude code Opus 5.5) -->
	pairs = {"(": ")", "{": "}", "[": "]"}
	stack = []
	for index in range(open_index, len(code)):
		char = code[index]
		if char in pairs:
			stack.append(pairs[char])
		elif stack and char == stack[-1]:
			stack.pop()
			if not stack:
				return index
	return len(code)


def cpp_skip_space(code, index):
	# <!-- custom: Skips a backslash that continues a macro line too, as a comparison split over a #define's lines passed before (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	while index < len(code):
		if code[index].isspace():
			index += 1
		elif code[index] == "\\" and code[index + 1:index + 3].lstrip("\r").startswith("\n"):
			index += 1
		else:
			break
	return index


def cpp_skip_space_back(code, index):
	# <!-- custom: The mirror of cpp_skip_space: the index just after the last code character before index. (Claude code Opus 5.5) -->
	while index > 0:
		if code[index - 1].isspace():
			index -= 1
		elif code[index - 1] == "\\" and code[index:index + 2].lstrip("\r").startswith("\n"):
			index -= 1
		else:
			break
	return index


def cpp_condition_subjects(code, start, end):
	# <!-- custom: The identifiers a condition reads, apart from called functions and masked literals: an else-if inherits its if's note only when it reads no other, since a note for external == "XML" exempted internal == "NEW" below it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	condition = re.sub(r"L?\"x*\"|'x*'", " ", code[start:end])
	return set(re.findall(r"[A-Za-z_]\w*(?!\w|\s*\()", condition)) - CPP_NOT_SUBJECTS


def cpp_statement_end(code, start):
	# <!-- custom: The end of the statement starting at start: a control statement's condition and body, a block, a #define with its continued lines, or what runs to the next semicolon outside brackets. (Claude code Opus 5.5) -->
	start = cpp_skip_space(code, start)
	if code.startswith("#", start):
		end = start
		while True:
			line_end = code.find("\n", end)
			if line_end < 0:
				return len(code)
			if not code[end:line_end].rstrip().endswith("\\"):
				return line_end
			end = line_end + 1
	if code.startswith("{", start):
		return cpp_match_close(code, start) + 1
	if CPP_CONTROL.match(code, start):
		open_index = code.find("(", start)
		close = cpp_match_close(code, open_index)
		end = cpp_statement_end(code, close + 1)
		if code.startswith("if", start):
			after = cpp_skip_space(code, end)
			if re.match(r"else\b", code[after:after + 5]):
				return cpp_statement_end(code, after + 4)
		return end
	if code.startswith("else", start):
		return cpp_statement_end(code, start + 4)
	depth = 0
	for index in range(start, len(code)):
		char = code[index]
		if char in "([{":
			depth += 1
		elif char in ")]}":
			depth -= 1
			if depth < 0:
				return index
		elif char == ";" and depth == 0:
			return index + 1
	return len(code)


def cpp_note_spans(code, start):
	# <!-- custom: What a note above code starting at start covers: a control statement's condition only, and an if's else-if conditions after its body, so a note on an external comparison does not exempt a nested one (Codex's review); any other statement whole. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	start = cpp_skip_space(code, start)
	spans = []
	if code.startswith("else", start):
		start = cpp_skip_space(code, start + 4)
	if CPP_CONTROL.match(code, start):
		subjects = None
		while True:
			open_index = code.find("(", start)
			close = cpp_match_close(code, open_index)
			condition_subjects = cpp_condition_subjects(code, open_index, close)
			if subjects is None:
				subjects = condition_subjects
			elif not condition_subjects <= subjects:
				return spans
			spans.append((start, close + 1))
			if not code.startswith("if", start):
				return spans
			after = cpp_skip_space(code, cpp_statement_end(code, close + 1))
			if not re.match(r"else\s+if\b", code[after:after + 40]):
				return spans
			start = cpp_skip_space(code, after + 4)
	return [(start, cpp_statement_end(code, start))]


def cpp_label_hits(text, code, strings):
	# <!-- custom: The offsets of identifier-like literals that are an operand of == or != or an argument of a string comparison call, across line breaks and in either order; a literal passed to any other call is not a comparison. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: Operands are read through brackets and macro line breaks, and a literal indexed by [ is a character, not a label, after Codex's review found kind == ("INTERNAL") passing and ch == "LABEL"[0] failing. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	starts = dict((end, start) for start, end in strings)
	ends = dict(strings)
	labels = set(start for start, end in strings if CPP_LABEL.fullmatch(text[start:end]))
	hits = []
	for match in CPP_EQUALITY.finditer(code):
		right = cpp_skip_space(code, match.end())
		brackets = 0
		while code.startswith("(", right):
			right = cpp_skip_space(code, right + 1)
			brackets += 1
		if code.startswith("L\"", right):
			right += 1
		if right in labels:
			after = cpp_skip_space(code, ends[right])
			for _ in range(brackets):
				after = cpp_skip_space(code, after + 1) if code.startswith(")", after) else -1
				if after < 0:
					break
			if after >= 0 and not code.startswith("[", after):
				hits.append(right)
		# <!-- custom: A ) is skipped only when its ( wraps the literal alone, as strstr(szName, "Intel") != NULL compares the call's result, not the literal. (Claude code Opus 5.5) -->
		left = cpp_skip_space_back(code, match.start())
		brackets = 0
		while left > 0 and code[left - 1] == ")":
			left = cpp_skip_space_back(code, left - 1)
			brackets += 1
		if left in starts and starts[left] in labels:
			before = starts[left]
			if before > 0 and code[before - 1] == "L":
				before -= 1
			for _ in range(brackets):
				before = cpp_skip_space_back(code, before)
				before = before - 1 if before > 0 and code[before - 1] == "(" else -1
				if before < 0:
					break
				previous = cpp_skip_space_back(code, before)
				if previous > 0 and (code[previous - 1].isalnum() or code[previous - 1] in "_)]>"):
					before = -1
					break
			if before >= 0:
				hits.append(starts[left])
	for match in CPP_CALL.finditer(code):
		open_index = match.end() - 1
		close = cpp_match_close(code, open_index)
		# <!-- custom: Skips a call left unclosed, as both branches of an #if each opening one made the scan raise IndexError and stop (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if close >= len(code):
			continue
		depth = 0
		argument_start = open_index + 1
		for index in range(open_index + 1, close + 1):
			char = code[index]
			if char in "([{":
				depth += 1
			elif char in ")]}" and index < close:
				depth -= 1
			elif (char == "," and depth == 0) or index == close:
				# <!-- custom: Read from the comment-blanked code, as a comment beside the literal hid it when read from the text (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				first = cpp_skip_space(code, argument_start)
				last = cpp_skip_space_back(code, index)
				if code.startswith("L\"", first):
					first += 1
				if first in labels and ends[first] == last:
					hits.append(first)
				argument_start = index + 1
	return sorted(set(hits))


def cpp_file_errors(path, relative):
	text = path.read_text(encoding="utf-8", errors="replace")
	code, strings, comments = cpp_lex(text)
	covered = []
	errors = []
	for start, end, comment in comments:
		if NOTE not in comment:
			continue
		reason = comment.split(NOTE, 1)[1]
		reason = re.sub(r"\([^()]*\)\s*-->.*$", "", reason, flags=re.S).replace("-->", "").strip(" .\t\r\n")
		if not re.search(r"[A-Za-z]", reason):
			errors.append("%s:%d: '%s' note without a reason" % (relative, text.count("\n", 0, start) + 1, NOTE))
			continue
		covered.extend(cpp_note_spans(code, end))
	for hit in cpp_label_hits(text, code, strings):
		if any(span_start <= hit < span_end for span_start, span_end in covered):
			continue
		line = text.count("\n", 0, hit) + 1
		errors.append("%s:%d: comparison with a string literal without a '%s <reason>' note: %s" % (relative, line, NOTE, text.splitlines()[line - 1].strip()[:120]))
	return errors


def file_errors(path, relative):
	lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
	errors = []
	for index, line in enumerate(lines):
		if not COMPARE.search(code_part(line)):
			continue
		if noted(lines, index):
			continue
		if line.lstrip().startswith("elif"):
			head = chain_head(lines, index)
			if head is not None and noted(lines, head):
				continue
		errors.append("%s:%d: comparison with a string literal without a '%s <reason>' note: %s" % (relative, index + 1, NOTE, line.strip()[:120]))
	return errors


def main():
	parser = argparse.ArgumentParser(description="Require a reason for string-literal comparisons in runtime Python and the DLL.")
	parser.add_argument("--repo-root", type=Path, default=ROOT)
	args = parser.parse_args()
	files = sorted(path for folder in SCAN for path in (args.repo_root / folder).rglob("*.py"))
	errors = []
	for path in files:
		relative = path.relative_to(args.repo_root).as_posix()
		if relative not in SKIP:
			errors.extend(file_errors(path, relative))
	cpp_files = sorted(path for pattern in ("*.cpp", "*.h") for path in (args.repo_root / CPP_SCAN).glob(pattern))
	for path in cpp_files:
		errors.extend(cpp_file_errors(path, path.relative_to(args.repo_root).as_posix()))
	files = files + cpp_files
	if errors:
		print("FAIL string label comparisons")
		for error in errors:
			print("  - " + error)
		return 1
	print("PASS string label comparisons (%d file(s) checked)" % len(files))
	return 0


if __name__ == "__main__":
	sys.exit(main())
