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

# <!-- custom: _saspilot_path puts SASPilot/ on the import path, for SASPilotClient's ACTION_COMMANDS: an action acts as a screen's button does, which is no figure to copy. (Claude code Opus 5.5) -->
import _saspilot_path
from SASPilotClient import ACTION_COMMANDS

GAME = Path(__file__).resolve().parents[2] / "SASPilot" / "game"
# <!-- custom: What a help text says when the command gives what the window shows. (Claude code Opus 5.5) -->
CLAIM = re.compile(r"\b(screen|tab|advisor|tooltip|hover|scoreboard|sevopedia|as the window|city bar|the window shows)\b", re.I)
# <!-- custom: Code that reaches the screens' own computing: their collectors and objects, the BUG helpers they share, or the DLL's records of a tooltip or screen. (Claude code Opus 5.5) -->
READS = re.compile(r"\bcollect[A-Z]\w*\(|CvScreensInterface\.|\bCv\w*(?:Screen|Advisor|Interface)\b|\b(?:AttitudeUtil|TechUtil|TradeUtil|GPUtil|DiplomacyUtil|PlayerUtil)\.|getSASPilot\w*Json|recordSASHelp|getSASHelp|getListCultureCities|getTimelineRecords|showTotalScoreGraph|isPartialScoreKnown|\b_?PEDIA_(?:ITEM_)?KINDS\b|\bCvDiplomacy\.|\bCyGameTextMgr\(|\bCyUserProfile\(|\bCyReplayInfo\(")
# <!-- custom: Added on 2026-11-29 after Codex's triage of the 22 leads (KI#1114): the Sevopedia's shared item registry (SASPilotCatalog's _PEDIA_KINDS is CvScreenEnums.PEDIA_ITEM_KINDS), the diplomacy screen's recorded state (CvDiplomacy.SASPilotScreen), the DLL's help text builders, the Options screen's profile API and the replay records a screen writes are the screens' own sources too.
# Commands checked by hand and found to read nothing a screen computes, each with why; a lead the script cannot tell apart from a copy stays in the list until reviewed so. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
REVIEWED = {
	"players": "an ever-alive roster from native getters; the scoreboard's dead, minor and minimized options only choose which rows it draws (2026-11-29)",
	"map": "an ASCII map with its own symbols, from team revelation and last-seen owners (2026-11-29)",
	"hurry": "the game's getProductionTurnsLeft and hurry costs, which the city screen calls too (2026-11-29)",
	"citizens": "the game's getProductionTurnsLeft and getFoodTurnsLeft; nowSameFormula is its own yardstick (2026-11-29)",
	"deals": "CyDeal.turnsToCancel and isCancelable, the DLL's own rules (2026-11-29)",
	"builds": "CyPlayer.getBuildCost and the unit's canBuild, the DLL's own rules (2026-11-29)",
	"civics": "the DLL's hurryPopulation, as the whip button reads it (2026-11-29)",
	"targets": "canDoInterfaceModeAt, the rule CvGame::getPlotHighlightColor uses; own team checked first under fog (2026-11-29)",
	"routes": "a route map with its own symbols, last-seen owners and routes under fog, and the DLL's isConnectedToCapital (2026-11-29)",
	"signs": "the engine's sign list, the active player's private signs under fog (2026-11-29)",
	"wartargets": "'relations' and 'borders' figures, with its alsoAtWarWith described as known direct ties (2026-11-29)",
	"rivaltechs": "the Techs tab's canSeeTech gate on the DLL's tech getters (2026-11-29)",
	"espionage": "the tab's points and weight getters, its counterespionage marker as a boolean under fog, and writes through sendEspionageSpendingWeightChange as the tab's buttons (2026-11-29)",
	"network": "SASPilot's own tables of which actions a network game takes; its help's 'as the window's net messages' names how they are sent, no screen (2026-12-03)",
	"rivalcities":"its own estimate from what the team has seen; live population, capital and defense only in current sight (2026-11-29)",
}
DEF = re.compile(r"^def (\w+)\(", re.M)
# <!-- custom: Every help is a tuple, one part per line, since 2026-12-03, as test_saspilot_help_format.py checks; a help in another form is refused rather than missed without a word. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
HELP = re.compile(r"^_HELP\[\"(\w+)\"\] = \(\n((?:\t\".*\",\n)+)\)\n", re.M)


def helps_of(text):
	helps = dict((name, " ".join(line[2:-2] for line in parts.splitlines())) for (name, parts) in HELP.findall(text))
	missed = set(re.findall(r"^_HELP\[\"(\w+)\"\]", text, re.M)) - set(helps)
	if missed:
		raise SystemExit("helps not written as a tuple of parts: %s" % ", ".join(sorted(missed)))
	return helps


# <!-- custom: Any call by name, as a helper need not start with an underscore; only names defined in the same module are followed (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
CALL = re.compile(r"(?<![\w.])(\w+)\(")
# <!-- custom: saspilot.X( names a helper in SASPilotCore, which the topic modules import as saspilot; a bare X( one in the same module.
# Codex reproduced a bare call crediting a same-named helper of another module before this split (2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
CORE_CALL = re.compile(r"\bsaspilot\.(\w+)\(")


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


# <!-- custom: core added, SASPilotCore's functions, where saspilot.X calls resolve, beside bodies, the command's own module (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def reached(body, bodies, core, depth=2):
	# <!-- custom: The command's own code and that of the same module's helpers it calls, two levels down, as a command often reads the screen through a helper. (Claude code Opus 5.5) -->
	seen = set()
	todo = [(body, 0, bodies)]
	found = []
	while todo:
		(code, level, scope) = todo.pop()
		found.extend(READS.findall(code))
		if level >= depth:
			continue
		for (names, where) in ((CALL.findall(code), scope), (CORE_CALL.findall(code), core)):
			for name in names:
				if name in where and (id(where), name) not in seen:
					seen.add((id(where), name))
					todo.append((where[name][1], level + 1, where))
	return sorted(set(found))


def audit():
	rows = []
	# <!-- custom: Helpers are followed into SASPilotCore too, as a command calls saspilot._helper: 'diplo' reads the diplomacy screen through SASPilotCore's _diploState, which the first version, following one module only, missed (Codex's triage, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	paths = sorted(GAME.glob("SASPilot*.py"))
	core = functions((GAME / "SASPilotCore.py").read_text(encoding="utf-8", errors="replace"))
	for path in paths:
		text = path.read_text(encoding="utf-8", errors="replace")
		bodies = functions(text)
		helps = helps_of(text)
		for (name, (line, body)) in sorted(bodies.items()):
			if not name.startswith("cmd_"):
				continue
			command = name[4:]
			# <!-- custom: Actions act as a button does, and the ui* commands read the widgets themselves, so neither copies a screen's figures; the first run listed them among 28 leads, as their help names the screen they act on. (Claude code Opus 5.5) -->
			if command in ACTION_COMMANDS or command.startswith("ui"):
				continue
			claim = CLAIM.findall(helps.get(command, ""))
			reads = reached(body, bodies, core)
			if not reads and command in REVIEWED:
				reads = ["reviewed: " + REVIEWED[command]]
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
