#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Compares two runs of the same save, a "before" and an "after" of an SASGameRecord change, to answer the question each such change raises: how much heavier is the record, which rows did it add, how much slower did the turns run, and did the game's history stay the same.
# Each run is an autoplay report (Logs/SASAutoplay_*.json, whose gameRecord and autoplaySeconds it reads) or an SGR log directly; history is checked by compare_sasgamerecord_rng.py, run on the two logs.
# Written for SGR revision 219 (2026-11-29), when these figures were first gathered by hand with greps and arithmetic. (Claude code Opus 5.5) -->

# <!-- custom: argparse parses the options, collections counts rows, json reads the reports, os sizes the logs, subprocess and sys run the RNG comparer, pathlib finds it and the example file. (Claude code Opus 5.5) -->
import argparse
import collections
import json
import os
from pathlib import Path
# <!-- custom: re finds record names and the log's SGR level. (Claude code Opus 5.5) -->
import re
import subprocess
import sys

RECORD = re.compile(r"^([A-Z][A-Z0-9_]+) ")
RNG_COMPARER = Path(__file__).resolve().parent / "compare_sasgamerecord_rng.py"
# <!-- custom: The maintained example beside compare_sasgamerecord_rng.py's, found from the LLM_Helpers folder as that helper does. (Claude code Opus 5.5) -->
EXAMPLE_OUTPUT = next(path for path in Path(__file__).resolve().parents if path.name == "LLM_Helpers").parent / "_1_AdvCiv-SAS" / "Docs" / "examples" / "sasgamerecord" / "sasgamerecord_runs_compared.txt"


SGR_LEVEL = re.compile(r"\bSAS_SGR_LOG=(\d+)")


def load_run(path):
	# <!-- custom: A report gives the log, the save, the autoplay time and the turns; a bare log gives only itself. (Claude code Opus 5.5) -->
	if path.lower().endswith(".json"):
		with open(path, encoding="utf-8") as handle:
			report = json.load(handle)
		run = {"log": report.get("gameRecord"), "save": os.path.basename(report["save"]) if report.get("save") else None, "seconds": report.get("autoplaySeconds"), "turns": "%s-%s" % (report.get("startTurn"), report.get("endTurn")), "end": report.get("autoplayEndCause")}
	else:
		run = {"log": path, "save": None, "seconds": None, "turns": None, "end": None}
	# <!-- custom: run_autoplay.py writes "gameRecord": null when no SGR log appeared, and an archived log leaves a stale path; both crashed getsize() with no hint of which input was at fault (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if not run["log"] or not os.path.isfile(run["log"]):
		raise SystemExit("%s: no usable SASGameRecord log (%s); pass the log itself if it was moved" % (path, run["log"]))
	run["level"] = read_sgr_level(run["log"])
	return run


def read_sgr_level(path):
	# <!-- custom: The log's header lists the SGR defines it ran with, SAS_SGR_LOG among them. (Claude code Opus 5.5) -->
	with open(path, encoding="utf-8", errors="replace") as handle:
		match = SGR_LEVEL.search(handle.read(262144))
	return match.group(1) if match else None


def warn_mismatches(before, after, emit):
	# <!-- custom: Equal turns alone do not make two runs comparable: they must also share the save, the SGR level and the end cause; say which differ, and which could not be checked (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	for key, label in (("save", "save"), ("level", "SGR level"), ("turns", "turns"), ("end", "end cause")):
		if before[key] is None or after[key] is None:
			emit("NOTE: %s unknown for one run, so not checked" % label)
		elif before[key] != after[key]:
			emit("WARNING: the runs differ in %s (%s vs %s), so their sizes and times do not compare directly" % (label, before[key], after[key]))


def count_records(path):
	counts = collections.Counter()
	with open(path, encoding="utf-8", errors="replace") as handle:
		for line in handle:
			match = RECORD.match(line)
			if match:
				counts[match.group(1)] += 1
	return counts


def percent(new, old):
	if not old:
		return "-"
	return "%+.2f%%" % (100.0 * (new - old) / old)


def main():
	parser = argparse.ArgumentParser(description="Compare two runs of the same save before and after an SASGameRecord change: log size, rows added or removed per record type, autoplay time, and the first history divergence (compare_sasgamerecord_rng.py).")
	parser.add_argument("before", help="autoplay report (SASAutoplay_*.json) or SGR log of the run without the change")
	parser.add_argument("after", help="the same for the run with it")
	parser.add_argument("--no-rng", action="store_true", help="skip the history comparison")
	parser.add_argument("--example-output", action="store_true", help="also refresh _1_AdvCiv-SAS/Docs/examples/sasgamerecord/sasgamerecord_runs_compared.txt")
	args = parser.parse_args()
	lines = []

	def emit(text):
		print(text)
		lines.append(text)

	before = load_run(args.before)
	after = load_run(args.after)
	emit("before: %s  turns %s  end %s  SGR level %s" % (os.path.basename(before["log"]), before["turns"], before["end"], before["level"]))
	emit("after:  %s  turns %s  end %s  SGR level %s" % (os.path.basename(after["log"]), after["turns"], after["end"], after["level"]))
	warn_mismatches(before, after, emit)
	iSizeBefore = os.path.getsize(before["log"])
	iSizeAfter = os.path.getsize(after["log"])
	emit("log size: %.2f MB -> %.2f MB (%s)" % (iSizeBefore / 1048576.0, iSizeAfter / 1048576.0, percent(iSizeAfter, iSizeBefore)))
	if before["seconds"] is not None and after["seconds"] is not None:
		emit("autoplay seconds: %.1f -> %.1f (%s)" % (before["seconds"], after["seconds"], percent(after["seconds"], before["seconds"])))
	countsBefore = count_records(before["log"])
	countsAfter = count_records(after["log"])
	emit("rows: %d -> %d (%s)" % (sum(countsBefore.values()), sum(countsAfter.values()), percent(sum(countsAfter.values()), sum(countsBefore.values()))))
	changed = sorted(set(countsBefore) | set(countsAfter), key=lambda name: -(countsAfter[name] - countsBefore[name]))
	emit("record types whose count changed:")
	for name in changed:
		if countsAfter[name] != countsBefore[name]:
			emit("  %-44s %8d -> %8d (%+d)" % (name, countsBefore[name], countsAfter[name], countsAfter[name] - countsBefore[name]))
	iResult = 0
	if not args.no_rng:
		emit("history (compare_sasgamerecord_rng.py):")
		# <!-- custom: Captured rather than passed through, so the example file holds the history verdict too. (Claude code Opus 5.5) -->
		history = subprocess.run([sys.executable, str(RNG_COMPARER), before["log"], after["log"]], capture_output=True, text=True)
		for line in (history.stdout + history.stderr).splitlines():
			emit(line)
		iResult = history.returncode
	if args.example_output:
		EXAMPLE_OUTPUT.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
		print("wrote %s" % EXAMPLE_OUTPUT)
	return iResult


if __name__ == "__main__":
	sys.exit(main())
