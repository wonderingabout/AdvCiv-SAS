#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Writes a SASPilot command's help given as one string (_HELP["name"] = "...") as the tuple every help is since 2026-12-03: one sentence per line, then "args: ..." or "args: none."
# as the last part.
# The user found uipress's 2,000-character line bulky, then asked whether mixing strings and lists would drift; test_saspilot_help_format.py keeps the one form, and this script brings a new help to it.
# Split by meaning, never by width, as reflow_custom_comments.py does with comments; review the parts it prints before --apply. (Claude code Opus 5.5) -->

# <!-- custom: argparse, glob and re to find and split the helps, sys for the exit code. (Claude code Opus 5.5) -->
import argparse
import glob
import re
import sys

LINE = re.compile(r'^_HELP\["(\w+)"\] ?= ?"((?:[^"\\]|\\.)*)"\n', re.M)
# <!-- custom: After ".", "!"
# or "?"
# any word starts a part, as a help's sentences often begin with an argument, such as uipress's "right=1 clicks with the right button"; a comma or semicolon does not, as in uitype's keys "- .
# , ' /", nor does a dot of its own, as in map's legend ".
# other land". (Claude code Opus 5.5) -->
SENTENCE_END = re.compile(r"(?<=[^ ][.!?])\s+(?=[^\s,;.)])")
NO_SPLIT_AFTER = ("e.g.", "i.e.", "etc.", "vs.", "cf.")


def clauses_of(sentence):
	# <!-- custom: A sentence's clauses, cut at each semicolon outside brackets and written as sentences: a lowercase line ending in ";" reads as a cut-off thought, and agents copy the style they see (the user, 2026-12-03).
	# A first word that is code, such as "right=1" or "fogEdge", keeps its case; a field's plain name, such as "rivals", needs its own quotes, which the review of the printed parts shows. (Claude code Opus 5.5) -->
	clauses = []
	start = depth = 0
	for (i, char) in enumerate(sentence):
		depth += (char in "([{") - (char in ")]}")
		if depth == 0 and sentence.startswith("; ", i):
			clauses.append(sentence[start:i] + ".")
			start = i + 2
	clauses.append(sentence[start:])
	for (k, clause) in enumerate(clauses):
		clause = re.sub("^and ", "", clause)
		if re.match("[a-z]+[ ,]", clause):
			clause = clause[0].upper() + clause[1:]
		clauses[k] = clause
	return clauses


def parts_of(text):
	# <!-- custom: The help's sentences, with the trailing "args: ..." kept whole as the last part, which SASPilotCore's _allowedArgs reads the argument names from; a help without one takes no argument.
	# A one-string help whose last "args:" follows something other than a sentence or clause end, such as "Without args: ...", is refused: the first version took only ".
	# args:", so "; args: city."
	# became "args: none." (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	tail = "args: none."
	start = text.rfind(" args:")
	if start >= 0:
		if text[start - 1] not in ".;:)!?":
			raise SystemExit("end this help with its own \"args: ...\" or \"args: none.\": ..." + text[start - 40:])
		(text, tail) = (re.sub("[;:]$", ".", text[:start]), text[start + 1:])
	parts = []
	for piece in SENTENCE_END.split(text):
		# <!-- custom: Nor inside brackets, such as map's "(.
		# for unowned)". (Claude code Opus 5.5) -->
		if parts and (parts[-1].endswith(NO_SPLIT_AFTER) or parts[-1].count("(") > parts[-1].count(")")):
			parts[-1] += " " + piece
		else:
			parts.append(piece)
	return [clause for part in parts for clause in clauses_of(part)] + [tail]


def main():
	parser = argparse.ArgumentParser(description="Write SASPilot's one-string helps as tuples of sentences. Without --apply, print their parts. Example: python LLM_Helpers/formatting/split_saspilot_help.py")
	parser.add_argument("--apply", action="store_true", help="write the tuples into the files")
	parser.add_argument("files", nargs="*", default=sorted(glob.glob("SASPilot/game/SASPilot*.py")), help="the command files (default SASPilot/game/SASPilot*.py, from the repository root)")
	args = parser.parse_args()
	count = 0

	def replace(match):
		nonlocal count
		(name, text) = match.groups()
		parts = parts_of(text)
		# <!-- custom: Every word is still there, whatever the case and punctuation. (Claude code Opus 5.5) -->
		if [word for word in re.findall(r"\w+", " ".join(parts).lower()) if word != "and"] not in [[word for word in re.findall(r"\w+", old.lower()) if word != "and"] for old in (text, text + " args: none.")]:
			raise SystemExit("%s's parts lost some of its words" % name)
		count += 1
		print("%s: %d parts" % (name, len(parts)))
		if not args.apply:
			for part in parts:
				print("    " + part[:150])
		return '_HELP["%s"] = (\n%s)\n' % (name, "".join('\t"%s",\n' % part for part in parts))

	for path in args.files:
		with open(path, encoding="utf-8", newline="") as handle:
			text = handle.read()
		new = LINE.sub(replace, text)
		if args.apply and new != text:
			with open(path, "w", encoding="utf-8", newline="") as handle:
				handle.write(new)
	print("%d helps given as one string%s" % (count, args.apply and ", written as tuples" or ""))
	return 0


if __name__ == "__main__":
	sys.exit(main())
