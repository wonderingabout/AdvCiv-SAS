#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: no SASGameRecord field packs several facts into its own grammar; such facts are written as one row per item.

# <!-- custom: Path/argparse/re/sys read the recorder's source; diagnostic_record_format supplies the shared comment stripper and argument splitter, so the two checks read the source alike. (Claude code Opus 5.5) -->
from pathlib import Path
import argparse
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnostic_record_format import FORMAT_INDEX, active_code, call_arguments, format_literals

# <!-- custom: A packed field such as items=16385:UNIT:UNIT_CATAPULT:2/45@1 is a grammar every reader must parse itself, so SGR170 set the rule of one key=value field per fact.
# A written rule did not stop new ones: on 2026-12-01 a scan found 45 packed fields, which SGR222 turned into item rows; this check keeps new ones out. See the README's sgr_packed_fields.py section. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
SOURCE = "CvGameCoreDLL/SASGameRecordLog.cpp"
# <!-- custom: Space before the parenthesis is allowed and a format's adjacent literals are joined (format_literals): Codex showed s.Format ("P%d:C%d@%d,%d") and a composite in a second adjacent literal escaping the first version. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
# <!-- custom: Added CvString::format literals in SGR223: the session-settings, interface-state and commerce changes built KEY=old>new with it, which the first version, reading .Format( only, missed; they now pass key, before and after as fields. (Claude code Opus 5.5) -->
FORMAT_RE = re.compile(r"(?:\.Format|\bCvW?String::format)\s*\(")
# <!-- custom: Rows written directly and the item rows queued through SASGameRecordItemRows::addSASItemRow, so an item row cannot pack a grammar either. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
ROW_RE = re.compile(r"\b(logSASGameRecord|addSASItemRow|logSASGameRecordItemRow)\s*\(")
PLACEHOLDER_RE = re.compile(r"%[-+ #0]*\d*(?:\.\d+)?(?:hh|h|ll|l|I64)?[diouxXeEfgGcsSp]")
POINT_RE = re.compile(r"^\(?X,X\)?$")
SEPARATORS = ":=@>/|;"

# <!-- custom: The packed formats allowed, by literal without a leading , or ; list separator, each with why it is not data to parse.
# "legend": a value describing a format or a range, not data. "internal": a string never written to the log. "fields": each item is already its own key=value field. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
REGISTRY = {
    "%s|%s|%s|%d": ("internal", "the city delta state's map key, never written"),
    "%s%s=(%d,%d)": ("fields", "PLOT_CHANGES chunks: each category is its own key=(x,y),(x,y) field, the first after changes="),
    "%s=(%d,%d)": ("fields", "PLOT_CHANGES chunks: each category is its own key=(x,y),(x,y) field, the first after changes="),
    ">=%d": ("legend", "ATTITUDE_LEGEND's friendly=>=n range"),
    "SYMBOL=ID:TYPE": ("legend", "MAP_ASCII_LEGEND's runtimeTypeFormat"),
    "\\\"%d:PLOT_PEAK;%d:PLOT_HILLS;%d:PLOT_LAND;%d:PLOT_OCEAN\\\"": ("legend", "MAP_ASCII_LEGEND's sourcePlotTypes, the plot type IDs"),
}


def template(literal: str) -> str:
    return PLACEHOLDER_RE.sub("X", literal)


def is_composite(item: str) -> bool:
    # <!-- custom: One separator reads with one split, as in TYPE:count, TYPE=value, built/needed or a list item; a point (x,y) alone is one value.
    # A change written before>after, such as atWar=%d>%d, is one split too.
    # Two separators, an @ anywhere, or a point joined to other data make a grammar of their own, such as P%d:C%d@%d:%d. (Claude code Opus 5.5) -->
    if " " in item or not item:
        return False
    if POINT_RE.match(item):
        return False
    count = sum(item.count(ch) for ch in SEPARATORS)
    if "@" in item or count >= 2:
        return True
    return "(" in item or ("," in item and count >= 1)


def find_composites(code: str) -> list[tuple[int, str, str]]:
    found = []
    for match in FORMAT_RE.finditer(code):
        args = call_arguments(code, match.end() - 1)
        if not args:
            continue
        line = code.count("\n", 0, match.start()) + 1
        for literal in format_literals(args[0]):
                        # <!-- custom: Added with the CvString::format reading in SGR223: its snapshot lists, such as bareMap=%d;globeLayer=%s, counted as one packed value, so each ;-item is now judged alone. (Claude code Opus 5.5)-->
            for item in literal.split(";"):
                if is_composite(template(item).lstrip(",")):
                    found.append((line, item.lstrip(","), "Format item"))
    for match in ROW_RE.finditer(code):
        args = call_arguments(code, match.end() - 1)
        first = FORMAT_INDEX.get(match.group(1), 0)
        literals = format_literals(args[first]) if len(args) > first else []
        if not literals:
            continue
        line = code.count("\n", 0, match.start()) + 1
        for key, value in re.findall(r"(\w+)=(\S+)", literals[0]):
            item = template(value)
            if is_composite(item):
                found.append((line, value, "row field %s" % key))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description="Check that no SASGameRecord field packs several facts into its own grammar, except the listed legends and non-data.")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4])
    parser.add_argument("--list", action="store_true", help="print every composite item format found, registered or not")
    args = parser.parse_args()
    text = (args.repo_root / SOURCE).read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
    code = active_code(text)
    found = find_composites(code)
    errors = []
    seen = set()
    for line, literal, where in found:
        seen.add(literal)
        entry = REGISTRY.get(literal)
        if args.list:
            print("%s:%d  %-22s %-60s %s" % (SOURCE, line, where, literal, entry and entry[0] or "UNREGISTERED"))
        if entry is None:
            errors.append("%s:%d: %s %r packs several facts into its own grammar; write one row per item instead, with one key=value field per fact, as GAME_RECORD_CITY_SITE or GAME_RECORD_PRODUCTION_PARKED_ITEM do, linked by parentSeq where the parent is an event (see SASGameRecordItemRows)" % (SOURCE, line, where, literal))
    for literal in sorted(set(REGISTRY) - seen):
        errors.append("registry entry %r matches no composite format in %s; remove it" % (literal, SOURCE))
    if errors:
        print("FAIL SASGameRecord packed fields")
        for error in errors:
            print("  - " + error)
        return 1
    print("PASS SASGameRecord packed fields: %d packed format(s) left, all legends or non-data" % len(found))
    return 0


if __name__ == "__main__":
    sys.exit(main())
