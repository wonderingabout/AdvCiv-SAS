#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: The DLL names the AI's diplomacy lines and its colors by enum, SASAIDiploCommentTypes and SASColorTypes in CvEnums.h, each looked up in the XML once by CvGlobals; they were text such as "OFFER_DEAL" or "RED", looked up at each use, and a misspelt one compiled (KI#128.12).
# This keeps it so: each name in the enum lists must be a type in its XML file, active C++ may not look up a COLOR_ or AI_DIPLOCOMMENT_ type by text, which would bypass the enums, and the cached getters may not be wrapped in a static, a second cache that an XML reload would leave stale.
# The user asked for it once the colors were converted (2026-12-09). (Claude code Opus 5.5) -->
# <!-- custom: re finds the names and lookups, sys reports the result, pathlib finds the files, and ElementTree reads the XML's actual type elements, as a regex also matched a commented-out <Type> (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ElementTree

ROOT = Path(__file__).resolve().parents[4]
DLL = Path("CvGameCoreDLL")
ENUMS = DLL / "CvEnums.h"
# <!-- custom: Each enum list, the XML file holding its types, the prefix its names share and the getter that reads it. (Claude code Opus 5.5) -->
TABLES = (
	("SAS_AI_DIPLO_COMMENT_ROWS", Path("Assets/XML/GameInfo/CIV4DiplomacyInfos.xml"), "AI_DIPLOCOMMENT_", "getAIDiploCommentType"),
	("SAS_COLOR_ROWS", Path("Assets/XML/Interface/CIV4ColorVals.xml"), "COLOR_", "getColorType"),
)


def enum_names(enums_text, macro):
	match = re.search(r"#define\s+%s\(DO\)((?:[^\n]*\\\n)*[^\n]*)" % macro, enums_text)
	if match is None:
		return None
	return re.findall(r"DO\((\w+)\)", match.group(1))


def blank_comments(text):
	# <!-- custom: Comments become spaces, their line breaks kept, so a line number still points at the source; strings and character literals are read as such, as a regex took the "//" in a string such as "http://" for a comment and hid the rest of its line (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	out = []
	i = 0
	length = len(text)
	while i < length:
		char = text[i]
		pair = text[i:i + 2]
		if pair == "//":
			end = text.find("\n", i)
			end = length if end < 0 else end
			out.append(" " * (end - i))
			i = end
		elif pair == "/*":
			end = text.find("*/", i + 2)
			end = length if end < 0 else end + 2
			out.append("".join(c if c == "\n" else " " for c in text[i:end]))
			i = end
		elif char in "\"'":
			j = i + 1
			while j < length and text[j] != char and text[j] != "\n":
				j += 2 if text[j] == "\\" else 1
			out.append(text[i:j + 1])
			i = j + 1
		else:
			out.append(char)
			i += 1
	return "".join(out)


def source_errors(name, text):
	errors = []
	code = blank_comments(text)
	for (_macro, _xml, prefix, getter) in TABLES:
		# <!-- custom: The prefix alone is not a type, so it cannot be misspelt into a wrong one: openSASPilotAILine tests a row's type against "AI_DIPLOCOMMENT_" to accept only the AI's lines, of which the enum names part (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		literal = re.compile(r'"%s[A-Z0-9_]+"' % prefix)
		# <!-- custom: [^;{}] spans line breaks, so a static whose initializer continues on the next line is found too; the first draft read one line at a time and missed it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		static_getter = re.compile(r"\bstatic\b[^;{}]*\bGC\.%s\s*\(" % getter)
		for match in literal.finditer(code):
			errors.append("%s:%d: names a %s type as text; name it in %s and use GC.%s. See KI#128.12." % (name, code.count("\n", 0, match.start()) + 1, prefix, ENUMS.name, getter))
		for match in static_getter.finditer(code):
			errors.append("%s:%d: wraps GC.%s in a static, a second cache that an XML reload would leave stale; read it directly. See KI#128.12." % (name, code.count("\n", 0, match.start()) + 1, getter))
	return errors


def xml_types(xml_text):
	# <!-- custom: The text of each Type element, whatever its namespace; a commented-out one is not an element. (Claude code Opus 5.5) -->
	root = ElementTree.fromstring(xml_text.encode("utf-8"))
	return set((element.text or "").strip() for element in root.iter() if isinstance(element.tag, str) and element.tag.split("}")[-1] == "Type")


def table_errors(enums_text, xml_texts):
	errors = []
	for (macro, xml_path, prefix, _getter) in TABLES:
		names = enum_names(enums_text, macro)
		if names is None:
			errors.append("%s: %s is missing" % (ENUMS, macro))
			continue
		types = xml_types(xml_texts[xml_path])
		for name in names:
			if not name.startswith(prefix):
				errors.append("%s: %s lists %s, which lacks the prefix %s" % (ENUMS, macro, name, prefix))
			elif name not in types:
				errors.append("%s: %s lists %s, which %s does not define" % (ENUMS, macro, name, xml_path))
		if len(set(names)) != len(names):
			errors.append("%s: %s lists a name twice" % (ENUMS, macro))
	return errors


def main():
	errors = []
	enums_text = (ROOT / ENUMS).read_text(encoding="latin-1")
	xml_texts = dict((xml, (ROOT / xml).read_text(encoding="utf-8", errors="replace")) for (_m, xml, _p, _g) in TABLES)
	errors += table_errors(enums_text, xml_texts)
	for path in sorted((ROOT / DLL).glob("*.cpp")) + sorted((ROOT / DLL).glob("*.h")):
		errors += source_errors((DLL / path.name).as_posix(), path.read_text(encoding="latin-1"))
	if errors:
		print("FAIL C++ XML type enums")
		for error in errors:
			print("  - " + error)
		return 1
	print("PASS C++ XML type enums (%d enum lists)" % len(TABLES))
	return 0


if __name__ == "__main__":
	sys.exit(main())
