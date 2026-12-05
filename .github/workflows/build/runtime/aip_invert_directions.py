#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: the AI Personality Panel's ranking directions (invert flags) must match their audited record and the Leader Legend.

# <!-- custom: Each AIP field's invert flag in ai_utils_shared_with_civ4.py was set by hand, partly by older LLMs, and two were found wrong when the user had them all audited against the DLL on 2026-12-05 (KI#1125.2).
# The audit lives in README_AI_Personality_Panel.md's Ranking directions tables, a row per field with what a higher raw value does in the DLL; this check fails when a flag, its row or the Leader Legend's (Inverted) mark disagree, or one of the audited fields has no row or an empty evidence cell, so a flipped flag or a new field must come with its evidence; Flavors and No War At, never inverted, are not checked.
# Whether that evidence is right stays a review of the DLL: Codex advised against inferring a direction from sibling fields, such as an AC and its ACL, as signed changes, absolute caps and penalty sizes legitimately differ. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from pathlib import Path
import argparse
import re
import sys
# <!-- custom: ElementTree reads the Leader Legend's English text from AdvCiv-SAS_Core.xml, its (Inverted) marks being checked against the flags. (Claude code Opus 5.5) -->
from xml.etree import ElementTree as ET

AIP_DOC_RELATIVE_PATH = Path("_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md")
CORE_TEXT_RELATIVE_PATH = Path("Assets/XML/Text/AdvCiv-SAS_Core.xml")
SEVOPEDIA_RELATIVE_PATH = Path("Assets/Python/Contrib/Sevopedia")
LEGEND_TEXT_KEY = "TXT_KEY_CONCEPT_SAS_SEVOPEDIA_LEADER_LEGEND_PEDIA"
SECTION_HEADING = "## Ranking directions"
DIRECTION_WORDS = {"Yes": True, "No": False}
MEMORY_FAMILIES = ((True, True, "positive affection"), (True, False, "positive resentment"), (False, True, "negative affection"), (False, False, "negative resentment"))
# <!-- custom: The row reads all five cells: Codex found that a first version reading only the first three passed with the evidence cells blanked, which the audit's record exists to keep. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
TABLE_ROW_RE = re.compile(r"^\| `(?P<field>[A-Za-z]+)`(?P<qualifier>[^|]*)\| (?P<label>[^|]*?) \| (?P<inverted>[^|]*?) \|(?P<effect>[^|]*)\|(?P<traced>[^|]*)\|\s*$")
LEGEND_LINE_RE = re.compile(r"- (?P<label>[^\[]+?) -> (?P<getter>get[A-Za-z]+)(?P<inverted> \(Inverted\))?\.")


def import_shared_helpers(repo_root: Path):
	# <!-- custom: The runtime module is Python 2.4 code, but pure enough for Python 3 to import, as aip_predump_values.py does. (Claude code Opus 5.5) -->
	sevopedia_path_text = str(repo_root / SEVOPEDIA_RELATIVE_PATH)
	if sevopedia_path_text not in sys.path:
		sys.path.insert(0, sevopedia_path_text)
	import ai_utils_shared_with_civ4  # pylint: disable=import-error,import-outside-toplevel
	return ai_utils_shared_with_civ4


def collect_expected(shared_helpers, errors):
	# <!-- custom: Returns row key -> (label or None, inverted); a label of None is not compared, for contact and memory rows, whose label names a family. (Claude code Opus 5.5) -->
	expected = {}
	for getter, _xml_tag, _xml_default, label, b_invert in shared_helpers.get_aip_direct_int_field_specs() + shared_helpers.get_aip_attitude_threshold_field_specs():
		expected[getter] = (label, b_invert)
	b_invert_contact_rands, b_invert_contact_delays = shared_helpers.get_contact_rand_and_delay_invert_flags()
	expected["getContactRand"] = (None, b_invert_contact_rands)
	expected["getContactDelay"] = (None, b_invert_contact_delays)
	decay_flags = set()
	for is_positive, is_affection, family in MEMORY_FAMILIES:
		b_invert_percent, b_invert_decay = shared_helpers.get_memory_attitude_percent_and_decay_invert_flags(is_positive, is_affection)
		expected["getMemoryAttitudePercent " + family] = (None, b_invert_percent)
		decay_flags.add(b_invert_decay)
	if len(decay_flags) != 1:
		errors.append("getMemoryDecayRand: the memory families disagree on the decay flag, while the Ranking directions table has one row for it; give each family its own row")
	else:
		expected["getMemoryDecayRand"] = (None, decay_flags.pop())
	return expected


def read_doc_rows(doc_path: Path, errors):
	text = doc_path.read_text(encoding="utf-8")
	start = text.find("\n" + SECTION_HEADING + "\n")
	if start < 0:
		errors.append("%s: no '%s' section" % (doc_path, SECTION_HEADING))
		return {}
	end = text.find("\n## ", start + 1)
	rows = {}
	for line in text[start:end if end >= 0 else len(text)].splitlines():
		match = TABLE_ROW_RE.match(line)
		if not match:
			continue
		key = match.group("field")
		qualifier = match.group("qualifier").strip()
		if qualifier:
			key = key + " " + qualifier
		inverted_word = match.group("inverted").strip()
		if inverted_word not in DIRECTION_WORDS:
			errors.append("%s: row %s has Inverted '%s', expected Yes or No" % (doc_path.name, key, inverted_word))
			continue
		if not match.group("effect").strip() or not match.group("traced").strip():
			errors.append("%s: row %s has an empty evidence cell; say what a higher raw value does in the DLL and where" % (doc_path.name, key))
		if key in rows:
			errors.append("%s: row %s appears twice" % (doc_path.name, key))
		rows[key] = (match.group("label").strip(), DIRECTION_WORDS[inverted_word])
	return rows


def read_legend_marks(xml_path: Path, errors):
	root = ET.parse(str(xml_path)).getroot()
	for text_element in root.iter("TEXT"):
		if text_element.findtext("Tag") == LEGEND_TEXT_KEY:
			marks = {}
			# <!-- custom: A getter listed twice is an error, as Codex found the last line silently winning, so a Legend saying both directions passed. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			for match in LEGEND_LINE_RE.finditer(text_element.findtext("English") or ""):
				if match.group("getter") in marks:
					errors.append("%s: the Leader Legend lists %s twice" % (xml_path.name, match.group("getter")))
				marks[match.group("getter")] = (match.group("label").strip(), match.group("inverted") is not None)
			return marks
	errors.append("%s: no %s" % (xml_path.name, LEGEND_TEXT_KEY))
	return {}


def word(b_invert):
	return "Yes" if b_invert else "No"


def main() -> int:
	parser = argparse.ArgumentParser(description="Check that the AI Personality Panel's invert flags match the AIP guide's Ranking directions tables and the Leader Legend.")
	parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4], help="repository root; defaults to the root containing .github/")
	args = parser.parse_args()
	repo_root = args.repo_root.resolve()

	errors = []
	expected = collect_expected(import_shared_helpers(repo_root), errors)
	doc_rows = read_doc_rows(repo_root / AIP_DOC_RELATIVE_PATH, errors)
	legend_marks = read_legend_marks(repo_root / CORE_TEXT_RELATIVE_PATH, errors)

	for key, (label, b_invert) in expected.items():
		if key not in doc_rows:
			errors.append("%s: no Ranking directions row for %s (Inverted %s in the code); trace it in the DLL and add a row" % (AIP_DOC_RELATIVE_PATH.name, key, word(b_invert)))
			continue
		doc_label, doc_invert = doc_rows[key]
		if doc_invert != b_invert:
			errors.append("%s: Inverted is %s in the code but %s in the Ranking directions table; check the DLL evidence, then fix the side that is wrong" % (key, word(b_invert), word(doc_invert)))
		if label is not None and doc_label != label:
			errors.append("%s: label '%s' in the code but '%s' in the Ranking directions table" % (key, label, doc_label))
		# <!-- custom: The Legend lists the direct fields and thresholds with their getters; contacts and memories show there by family, without a getter line to mark. (Claude code Opus 5.5) -->
		if label is not None:
			if key not in legend_marks:
				errors.append("%s: the Leader Legend (%s) has no '- %s -> %s' line" % (key, LEGEND_TEXT_KEY, label, key))
			else:
				if legend_marks[key][1] != b_invert:
					errors.append("%s: Inverted is %s in the code but the Leader Legend %s '(Inverted)'" % (key, word(b_invert), "has" if legend_marks[key][1] else "lacks"))
				if legend_marks[key][0] != label:
					errors.append("%s: label '%s' in the code but '%s' in the Leader Legend" % (key, label, legend_marks[key][0]))
	for key in sorted(set(doc_rows) - set(expected)):
		errors.append("%s: Ranking directions row %s matches no field in the code" % (AIP_DOC_RELATIVE_PATH.name, key))

	if errors:
		for error in errors:
			print("FAIL %s" % error)
		print("FAIL AIP ranking directions: %d problem(s)" % len(errors))
		return 1
	print("PASS AIP ranking directions: %d fields match their audited row and the Leader Legend" % len(expected))
	return 0


if __name__ == "__main__":
	sys.exit(main())
