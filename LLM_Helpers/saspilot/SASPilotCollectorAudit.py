#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Lists the leads for a collector audit of SASPilot: the commands whose help says they give what a screen, tab, tooltip or advisor shows, and whether their code reaches the screen's own code (a collect* collector, a screen or advisor object, a BUG helper the screens use, or a DLL record of a tooltip) or not.
# A command that claims a screen but reaches none of it likely computes the figures a second time, which AGENTS.md's collector rule avoids; one that reaches it may still copy some logic beside it, so the list is where to read, not a verdict.
# Why (the user, 2026-11-29): a subagent's survey found 'greatpeople', 'military', 'rivaltechs' and others computing screen figures themselves by reading every command beside its screen; this script finds the same leads in a second, so the next audit starts from them.
# It reads the source only, without a game. (Claude code Opus 5.5) -->

# <!-- custom: argparse and sys for the command line, json for --json, pathlib reads the modules, re splits them into functions. (Claude code Opus 5.5) -->
import argparse
import json
from pathlib import Path
import re
import sys

# <!-- custom: _saspilot_path puts SASPilot/ on the import path, for SASPilotClient's ORDER_COMMANDS: an order acts as a screen's button does, which is no figure to copy. (Claude code Opus 5.5) -->
import _saspilot_path
from SASPilotClient import ORDER_COMMANDS

GAME = Path(__file__).resolve().parents[2] / "SASPilot" / "game"
# <!-- custom: What a help text says when the command gives what the window shows. (Claude code Opus 5.5) -->
CLAIM = re.compile(r"\b(screen|tab|advisor|tooltip|hover|scoreboard|sevopedia|as the window|city bar|the window shows)\b", re.I)
# <!-- custom: Code that reaches the screens' own computing: their collectors and objects, the BUG helpers they share, or the DLL's records of a tooltip or screen. (Claude code Opus 5.5) -->
READS = re.compile(r"\bcollect[A-Z]\w*\(|CvScreensInterface\.|\bCv\w*(?:Screen|Advisor|Interface)\b|\b(?:AttitudeUtil|TechUtil|TradeUtil|GPUtil|DiplomacyUtil|PlayerUtil)\.|getSASPilot\w*Json|recordSASHelp|getSASHelp|getListCultureCities|getTimelineRecords|showTotalScoreGraph|isPartialScoreKnown")
DEF = re.compile(r"^def (\w+)\(", re.M)
HELP = re.compile(r"^_HELP\[\"(\w+)\"\] ?= ?\"((?:[^\"\\]|\\.)*)\"", re.M)
# <!-- custom: Any call by name, as a helper need not start with an underscore; only names defined in the same module are followed (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
CALL = re.compile(r"\b(\w+)\(")


def functions(text):
	# <!-- custom: Each top-level function's body, from its def to the next top-level def. (Claude code Opus 5.5) -->
	# <!-- custom: The body ends at the first line after the def that is not indented, and comments are dropped: the first version ran to the next def, so the next command's help counted, and a comment naming a collector counted as reading it (Codex reproduced both, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	lines = text.split("\n")
	bodies = {}
	for m in DEF.finditer(text):
		first = text[:m.start()].count("\n")
		code = [lines[first]]
		for line in lines[first + 1:]:
			if line.strip() and not line[:1].isspace():
				break
			if not line.strip().startswith("#"):
				code.append(line)
		bodies[m.group(1)] = (first + 1, "\n".join(code))
	return bodies


def reached(body, bodies, depth=2):
	# <!-- custom: The command's own code and that of the same module's helpers it calls, two levels down, as a command often reads the screen through a helper. (Claude code Opus 5.5) -->
	seen = set()
	todo = [(body, 0)]
	found = []
	while todo:
		(code, level) = todo.pop()
		found.extend(READS.findall(code))
		if level >= depth:
			continue
		for name in CALL.findall(code):
			if name in bodies and name not in seen:
				seen.add(name)
				todo.append((bodies[name][1], level + 1))
	return sorted(set(found))


def audit():
	rows = []
	for path in sorted(GAME.glob("SASPilot*.py")):
		text = path.read_text(encoding="utf-8", errors="replace")
		bodies = functions(text)
		helps = dict(HELP.findall(text))
		for (name, (line, body)) in sorted(bodies.items()):
			if not name.startswith("cmd_"):
				continue
			command = name[4:]
			# <!-- custom: Orders act as a button does, and the ui* commands read the widgets themselves, so neither copies a screen's figures; the first run listed them among 28 leads, as their help names the screen they act on. (Claude code Opus 5.5) -->
			if command in ORDER_COMMANDS or command.startswith("ui"):
				continue
			claim = CLAIM.findall(helps.get(command, ""))
			reads = reached(body, bodies)
			rows.append({"command": command, "file": path.name, "line": line, "claims": sorted(set(c.lower() for c in claim)), "reads": reads, "lead": bool(claim) and not reads})
	return rows


def main():
	parser = argparse.ArgumentParser(description="List SASPilot commands that say they give what a screen shows but reach none of the screen's code: the leads for a collector audit.")
	parser.add_argument("--all", action="store_true", help="also list the commands that reach the screen's code or claim no screen")
	parser.add_argument("--json", action="store_true", help="print the rows as JSON")
	args = parser.parse_args()
	rows = audit()
	shown = [row for row in rows if args.all or row["lead"]]
	if args.json:
		print(json.dumps(shown, indent=1))
		return 0
	for row in shown:
		print("%-14s %-24s line %-5d %s; %s" % (row["command"], row["file"], row["line"], "LEAD: claims a screen, reaches none of its code" if row["lead"] else ("reads " + ", ".join(row["reads"]) if row["reads"] else "claims no screen"), "claims " + ", ".join(row["claims"]) if row["claims"] else ""))
	print("%d leads of %d commands" % (len([row for row in rows if row["lead"]]), len(rows)))
	return 0


if __name__ == "__main__":
	sys.exit(main())
