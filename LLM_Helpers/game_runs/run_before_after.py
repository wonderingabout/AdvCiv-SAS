#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Plays the same saves before and after a DLL change and compares the runs: builds the base commit's version of the changed files, autoplays each leg, puts the working files back, builds them, autoplays the same legs, then runs compare_sasgamerecord_runs.py on each pair.
# The SGR revision 219 test did these steps by hand: swap the changed source to HEAD's, build, run, then copy the kept source and DLL back.
# The last step was the one easy to forget, leaving the tree quietly on the old code, so this script backs the files up first and puts them back in a finally block, whatever fails.
# The current code runs second, so the tree ends with the DLL built from it, and its PDB in temp_files, as a crash in a later test needs. (Claude code Opus 5.5) -->

# <!-- custom: argparse reads the options, datetime names the backup, json reads the autoplay reports, os and pathlib find the files, subprocess and sys run git and the other helpers. (Claude code Opus 5.5) -->
import argparse
import datetime
import json
import os
from pathlib import Path
# <!-- custom: re reads the report path run_autoplay.py prints. (Claude code Opus 5.5) -->
import re
# <!-- custom: shutil copies the files to the backup and back. (Claude code Opus 5.5) -->
import shutil
import subprocess
import sys

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "LLM_Helpers" / "desktop"))
# <!-- custom: desktop_windows lists the running Civ4 clients, as run_autoplay.py does. (Claude code Opus 5.5) -->
import desktop_windows

BUILD_DLL = REPO / "LLM_Helpers" / "dll_builds" / "build_dll.py"
RUN_AUTOPLAY = REPO / "LLM_Helpers" / "game_runs" / "run_autoplay.py"
COMPARE_RUNS = REPO / "LLM_Helpers" / "diagnostics" / "compare_sasgamerecord_runs.py"
INSTALLED_DLL = REPO / "Assets" / "CvGameCoreDLL.dll"
# <!-- custom: Outside the repository, where greps do not find it, as AGENTS.md's Review and staging asks of diff backups. (Claude code Opus 5.5) -->
BACKUP_ROOT = Path.home() / "Downloads" / "AdvCiv-SAS_diff_backups"
SUMMARY = re.compile(r"^summary: (.+\.json)\s*$", re.MULTILINE)


def git(*args):
	return subprocess.run(["git"] + list(args), cwd=REPO, check=True, capture_output=True).stdout


def changed_paths(base, scopes):
	# <!-- custom: Every file under the scopes that differs from base, committed since or not, plus untracked new ones, which the base run must not see.
	# Read NUL-delimited, as Git quotes a name with spaces in its plain output, which a whitespace split broke (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	tracked = git("diff", "-z", "--name-only", "--no-renames", base, "--", *scopes).decode("utf-8").split("\0")
	untracked = git("ls-files", "-z", "--others", "--exclude-standard", "--", *scopes).decode("utf-8").split("\0")
	return sorted(path for path in set(tracked) | set(untracked) if path)


def plan_base_files(base, paths):
	# <!-- custom: Read every base blob before anything changes, and treat a file as absent only when the base tree lacks it: a failed read had returned None, which the caller took as absent and deleted the working file (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	in_base = set(git("ls-tree", "-r", "-z", "--name-only", base, "--", *paths).decode("utf-8").split("\0"))
	plan = {}
	for path in paths:
		target = (REPO / path).resolve()
		if REPO not in target.parents or (REPO / path).is_symlink():
			raise SystemExit("refusing %s: a link, or outside the checkout" % path)
		plan[path] = git("show", "%s:%s" % (base, path)) if path in in_base else None
	return plan


def backup_folder():
	# <!-- custom: Unique even for two runs started in the same second, so one cannot mix its files into another's backup (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	stamp = datetime.datetime.now().strftime("%Y%m%dT%H%M%S")
	for index in range(100):
		folder = BACKUP_ROOT / ("before_after_%s%s" % (stamp, "_%d" % index if index else ""))
		try:
			folder.mkdir(parents=True)
			return folder
		except FileExistsError:
			continue
	raise SystemExit("no free backup folder under %s" % BACKUP_ROOT)


def build():
	print("building and installing the DLL", flush=True)
	subprocess.run([sys.executable, str(BUILD_DLL), "build", "--install"], cwd=REPO, check=True)


def run_leg(save, turns, label):
	print("%s: %s for %s turns" % (label, os.path.basename(save), turns), flush=True)
	# <!-- custom: The exit code is not checked: a leg that wins before its requested turns reports ENDED_EARLY and exits 1, which is still a run to compare (Codex (GPT-6.2-Sol)'s review of the Game Runs note).
	# The report decides instead: it must name an existing SGR log, end COMPLETED or ENDED_EARLY, and say Civ4 closed, else the next build or leg would start beside a failed or still-open client (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: --no-saspilot and --relaunch keep both legs as they were before run_autoplay.py reused clients and turned SASPilot on (2026-12-01), so neither leg carries SASPilot's polling (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	result = subprocess.run([sys.executable, str(RUN_AUTOPLAY), save, "--turns", str(turns), "--no-saspilot", "--relaunch"], cwd=REPO, capture_output=True, text=True)
	match = SUMMARY.search(result.stdout)
	if not match:
		print(result.stdout[-2000:] + result.stderr[-2000:])
		raise SystemExit("%s: run_autoplay.py wrote no report" % label)
	report_path = match.group(1)
	with open(report_path, encoding="utf-8") as handle:
		report = json.load(handle)
	problems = []
	if report.get("outcome") not in ("COMPLETED", "ENDED_EARLY"):
		problems.append("outcome %s" % report.get("outcome"))
	if report.get("civ4") != "CLOSED":
		problems.append("civ4 %s" % report.get("civ4"))
	if not report.get("gameRecord") or not os.path.isfile(report["gameRecord"]):
		problems.append("no SGR log")
	if problems:
		raise SystemExit("%s: %s (%s)" % (label, ", ".join(problems), report_path))
	print("  report: %s (%s, %s)" % (report_path, report["outcome"], report.get("autoplayEndCause")), flush=True)
	return report_path


def restore(plan, backup):
	# <!-- custom: Each file on its own, so one failed copy does not leave the others on the base code (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	failed = []
	for path in plan:
		target = REPO / path
		kept = backup / path
		try:
			if kept.exists():
				shutil.copy2(kept, target)
			elif target.exists():
				target.unlink()
		except OSError as error:
			failed.append("%s (%s)" % (path, error))
	if failed:
		print("COULD NOT PUT BACK, copy these by hand from %s: %s" % (backup, "; ".join(failed)), flush=True)
	else:
		print("working files put back", flush=True)
	return not failed


def main():
	parser = argparse.ArgumentParser(description="Autoplay the same saves with the DLL built from a base commit's files and from the working files, then compare each pair with compare_sasgamerecord_runs.py. The working files are backed up first and always put back.")
	parser.add_argument("--leg", nargs=2, action="append", metavar=("SAVE", "TURNS"), required=True, help="a save and how many turns to autoplay it; repeatable, each leg run in both versions")
	parser.add_argument("--base", default="HEAD", help="the commit whose files make the before run (default HEAD; HEAD~1 for a change already committed)")
	parser.add_argument("--scope", action="append", help="folder or file to take from base (default CvGameCoreDLL); Assets files are left out by default, as the working XML and Python hold the development values the runs need")
	parser.add_argument("--dry-run", action="store_true", help="list the files the before run would take from base, and stop")
	args = parser.parse_args()
	# <!-- custom: Legs are checked before anything is backed up or built, and a relative save is read from the caller's folder, as the runs start in the repository (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	legs = []
	for save, turns in args.leg:
		save_path = Path(save).resolve()
		if not save_path.is_file():
			raise SystemExit("save not found: %s" % save)
		if not turns.isdigit() or int(turns) <= 0:
			raise SystemExit("turns must be a positive number: %s" % turns)
		legs.append((str(save_path), int(turns)))
	# <!-- custom: Resolved once, so a branch moving during the run cannot give later reads another commit (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	base = git("rev-parse", "--verify", args.base + "^{commit}").decode("ascii").strip()
	scopes = args.scope or ["CvGameCoreDLL"]
	paths = changed_paths(base, scopes)
	if not paths:
		raise SystemExit("no file under %s differs from %s, so both runs would be the same code" % (", ".join(scopes), args.base))
	plan = plan_base_files(base, paths)
	print("files taken from %s (%s) for the before run:" % (args.base, base[:10]))
	for path in paths:
		print("  %s%s" % (path, "" if plan[path] is not None else " (absent there, so moved aside)"))
	if args.dry_run:
		return 0
	# <!-- custom: Before the swap, as build_dll.py's install check comes only after it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	running = desktop_windows.civ4_processes()
	if running:
		raise SystemExit("Civ4 is running (%s); close it first" % ", ".join(str(pid) for pid, _ in running))
	backup = backup_folder()
	for path in paths:
		if (REPO / path).exists():
			(backup / path).parent.mkdir(parents=True, exist_ok=True)
			shutil.copy2(REPO / path, backup / path)
	shutil.copy2(INSTALLED_DLL, backup / "CvGameCoreDLL.dll")
	print("working files and installed DLL backed up to %s" % backup, flush=True)
	before_reports = []
	after_reports = []
	bRestored = False
	bAfterBuilt = False
	try:
		for path, content in plan.items():
			target = REPO / path
			if content is None:
				target.unlink()
			else:
				target.parent.mkdir(parents=True, exist_ok=True)
				# <!-- custom: Bytes as git stores them, so line endings stay as committed. (Claude code Opus 5.5) -->
				target.write_bytes(content)
		build()
		for save, turns in legs:
			before_reports.append(run_leg(save, turns, "before"))
		bRestored = restore(plan, backup)
		if not bRestored:
			raise SystemExit("stopped before the after build, as some working files were not put back")
		build()
		bAfterBuilt = True
		for save, turns in legs:
			after_reports.append(run_leg(save, turns, "after"))
	finally:
		if not bRestored:
			restore(plan, backup)
		# <!-- custom: Until the working files are built, a failure leaves the base DLL installed, so the backed-up one goes back too. (Claude code Opus 5.5) -->
		if not bAfterBuilt:
			try:
				shutil.copy2(backup / "CvGameCoreDLL.dll", INSTALLED_DLL)
				print("installed DLL put back from the backup", flush=True)
			except OSError as error:
				print("COULD NOT PUT BACK the installed DLL, copy it by hand from %s (%s)" % (backup, error), flush=True)
	iResult = 0
	for i, (before, after) in enumerate(zip(before_reports, after_reports)):
		print("\n=== leg %d: %s" % (i + 1, os.path.basename(legs[i][0])), flush=True)
		iResult = max(iResult, subprocess.call([sys.executable, str(COMPARE_RUNS), before, after], cwd=REPO))
	print("\nbackup kept at %s; delete it once the result is settled" % backup)
	return iResult


if __name__ == "__main__":
	sys.exit(main())
