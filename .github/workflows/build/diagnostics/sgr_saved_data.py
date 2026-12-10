#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: A commit that adds data to the save, a new pStream->Write or WriteString line in the DLL, must also bump SAS_SGR_REVISION, or say why SASGameRecord needs none with [ci_data_no_sgr: <reason>] in its message (the name from the user: new data, no SGR row, and why).
# Why: on 2026-12-10 the World Advisor's Changes rows gained the unit or city an edit changed, stored in the save, while SGR's matching row kept logging only its ID; the user asked whether SGR needed it too, and it did.
# New game data is what SGR exists to show, so the check makes the question come up at each such commit rather than when someone happens to ask. (Claude code Opus 5.5) -->

import argparse
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[4]
# <!-- custom: The commit selection of the DLL commit-message check, push ranges and the first-parent rule included, rather than a second copy of it. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "repository"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from ci_markers import DATA_NO_SGR
from dll_commit_message import commit_id, commits_in_range, event_commits, git
from revision_history import pull_request_squashes
# <!-- custom: The SGR revision check's own reader, which parses the XML, so a commented-out copy of the define cannot pass for it (Codex's review), and reads the old C++ header for early commits. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
from sas_revision_history import commit_revision

# <!-- custom: The define's value is the revision; a history heading stands in only where the define is not in the XML on both sides, as for revision 141.
# Codex's review found a heading renumbered from 231 to 232 passing with the define unchanged. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
# <!-- custom: Any SASGameRecord history file, as the history has moved: revision 141 (dcf1bb459586) was written in an earlier one. (Claude code Opus 5.5) -->
HISTORY = ":(glob)**/*SASGameRecord*.md"
# <!-- custom: Direct writes and member serializers alike, such as m_aiNoTradeTechTurns.write(pStream), which added data with no pStream->Write line of its own; a commented-out line is no data (Codex's review, 2026-12-10).
# Data a Python script keeps in the game's script data, such as a new BugData key, goes through an existing write, so this check does not see it. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
SAVE_WRITE = re.compile(r"^\+(?!\+\+)(?!\s*//).*(\bpStream->Write(String)?\(|(\.|->)write\(pStream\))")
# <!-- custom: A bump read as a new history heading, which every revision adds: the define has not always lived in the XML, so comparing its value there flagged revision 141 (dcf1bb459586), which had bumped it. (Claude code Opus 5.5) -->
REVISION_HEADING = re.compile(r"^([+-])### Revision (\d+)", re.M)
SKIP = re.compile(re.escape(DATA_NO_SGR) + r"\s*([^\]]*)\]")


def parent(repo, commit):
	parents = git(repo, "rev-list", "--parents", "-n", "1", commit).decode().split()
	return parents[1] if len(parents) > 1 else None


# <!-- custom: A revision number added and not removed, so a heading moved or rewritten in place does not count as a bump (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def revision(repo, commit):
	return commit_revision(repo, commit)


def bumps_revision(repo, commit, base):
	before = revision(repo, base)
	after = revision(repo, commit)
	if before is not None and after is not None:
		return after > before
	diff = git(repo, "diff", "-U0", base, commit, "--", HISTORY).decode("utf-8", errors="replace")
	added = set([number for (sign, number) in REVISION_HEADING.findall(diff) if sign == "+"])
	removed = set([number for (sign, number) in REVISION_HEADING.findall(diff) if sign == "-"])
	return bool(added - removed)


def added_writes(repo, commit, base):
	if base is None:
		return []
	diff = git(repo, "diff", "--no-renames", "-U0", base, commit, "--", "CvGameCoreDLL").decode("utf-8", errors="replace")
	found = []
	path = None
	for line in diff.splitlines():
		if line.startswith("+++ b/"):
			path = line[len("+++ b/"):]
		elif SAVE_WRITE.match(line):
			found.append("%s: %s" % (path, line[1:].strip()))
	return found


# <!-- custom: squash_base: a PR marked [ci_squash_pr] is judged as the one commit it becomes, against its merge base, as sas_revision_history.py judges its revision, so a save write in one commit and its SGR revision in a later one pass together (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def check(repo, commits, squash_base=None):
	errors = []
	checked = 0
	for commit in commits:
		base = squash_base or parent(repo, commit)
		writes = added_writes(repo, commit, base)
		if not writes:
			continue
		checked += 1
		message = git(repo, "log", "-1", "--format=%B", commit).decode("utf-8", errors="replace")
		skip = SKIP.search(message)
		if skip and skip.group(1).strip():
			continue
		if bumps_revision(repo, commit, base):
			continue
		reason = "an empty reason" if skip else "no %s marker" % DATA_NO_SGR
		errors.append("%s: adds data to the save (%s) without a new SASGameRecord revision and with %s; log the new data in SASGameRecord and add a revision, or say why it needs none with '%s <reason>]' in the commit message (locally, for staged changes: ci_report.py local --message <draft>)" % (commit[:12], "; ".join(writes), reason, DATA_NO_SGR))
	return errors, checked


def main():
	parser = argparse.ArgumentParser(description="Require a SAS_SGR_REVISION bump or %s <reason>] for commits adding data to the save." % DATA_NO_SGR)
	parser.add_argument("--repo-root", type=Path, default=ROOT)
	parser.add_argument("--base-ref", help="explicit range base; omitted for a local single-commit check")
	parser.add_argument("--head-ref", default="HEAD")
	parser.add_argument("--event-name", default=os.environ.get("GITHUB_EVENT_NAME", "local"))
	parser.add_argument("--event-path", type=Path, default=os.environ.get("GITHUB_EVENT_PATH"), help="GitHub event JSON for complete push/PR commit selection")
	args = parser.parse_args()
	squash_base = None
	try:
		if args.base_ref:
			commits = commits_in_range(args.repo_root, args.base_ref, args.head_ref)
		elif args.event_path:
			event = json.loads(args.event_path.read_text(encoding="utf-8"))
			if args.event_name == "pull_request" and pull_request_squashes(args.repo_root, event["pull_request"]):
				head = event["pull_request"]["head"]["sha"]
				squash_base = git(args.repo_root, "merge-base", event["pull_request"]["base"]["sha"], head).decode().strip()
				commits = [head]
			else:
				commits = event_commits(args.repo_root, args.event_name, event, args.head_ref)
		elif args.event_name in {"push", "pull_request"}:
			raise RuntimeError("push/PR checks require --event-path or --base-ref; refusing to check only the last commit")
		else:
			commits = [commit_id(args.repo_root, args.head_ref)]
		errors, checked = check(args.repo_root, commits, squash_base)
	except (RuntimeError, OSError, ValueError, KeyError, TypeError) as exc:
		print("FAIL SASGameRecord saved-data check setup: %s" % exc)
		return 1
	for error in errors:
		print("FAIL %s" % error)
	if errors:
		return 1
	print("PASS SASGameRecord covers new saved data (%d commit(s) checked, %d adding saved data)" % (len(commits), checked))
	return 0


if __name__ == "__main__":
	sys.exit(main())
