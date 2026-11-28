#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Checks that a refactor of SASPilot's game files, such as moving commands into a new module, left every reply as it was: runs the given read commands in a running client with the current files, swaps in the old copies (which the game reloads, no restart), runs them again, puts the current files back and diffs the two sets of replies.
# Written for the Techs split on 2026-11-28, where it showed 18 replies identical, the play role's refusals under fog included, while each traceback named its own file, SASPilotTechs.py against SASPilotCore.py, so both versions had really run; the first try was a scratchpad script, kept here as the next splits need it again (AGENTS.md).
# Traceback lines are left out of the comparison, as their file names and line numbers differ by design. (Claude code Opus 5.5) -->

# <!-- custom: argparse reads the options; difflib shows replies whose line count changed; hashlib gives the MD5 the game reports for the loaded SASPilotCore.py; json writes each result as indented lines to compare; shutil and os copy the game files and rename them into place; tempfile keeps the current files during the swap; time paces the wait for a reload. (Claude code Opus 5.5) -->
import argparse
import difflib
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

# <!-- custom: _saspilot_path puts SASPilot/ on the import path for SASPilotClient, as this helper moved to LLM_Helpers/saspilot on 2026-11-28. (Claude code Opus 5.5) -->
import _saspilot_path
GAME = _saspilot_path.SASPILOT / "game"
# <!-- custom: SASPilotClient's command_kind and parse_value classify each command line as a read or an order, as its log does. (Claude code Opus 5.5) -->
import SASPilotClient as saspilot


def place(source, target):
	# <!-- custom: Puts a file into the game folder in one step: copied beside the target under another name, then renamed over it.
	# Why: shutil.copy empties the target before writing it, and the game's reload check read the core in between, an empty module with no PILOT_REVISION, which raised in Assets/Python/SASPilot.py's _loadCommands and made one reply differ (the turn-flow move, 2026-11-28). (Claude code Opus 5.5) -->
	# <!-- custom: A temporary file of its own beside the target, and a few tries at the rename: a fixed '.swap' name overwrote a file of that name, and os.replace raised PermissionError while another process held the target open (Codex reproduced both, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	(handle, staging) = tempfile.mkstemp(prefix=target.name + ".", suffix=".swap", dir=str(target.parent))
	os.close(handle)
	try:
		shutil.copy(source, staging)
		for iTry in range(20):
			try:
				os.replace(staging, target)
				return
			except PermissionError:
				if iTry == 19:
					raise
				time.sleep(0.25)
	finally:
		if os.path.exists(staging):
			os.remove(staging)


def parse(line):
	words = line.split()
	return (words[0], dict((word.split("=", 1)[0], saspilot.parse_value(word.split("=", 1)[1])) for word in words[1:] if "=" in word))


def replies(commands, pid):
	# <!-- custom: Each reply as the game gave it, through the client's own request: its result as indented JSON lines, or for a refusal the error's first line, its traceback left out as its file names and line numbers differ by design.
	# Why: the first version compared the client's printed text and ignored how the call ended, so two identical timeouts read as the same reply (Codex reproduced it, 2026-11-28); a transport failure, which request raises as PilotError, now stops the run. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	result = []
	for line in commands:
		(command, args) = parse(line)
		try:
			reply = saspilot.request(pid, command, args)
		except saspilot.PilotError as error:
			raise SystemExit("'%s' got no reply from the game: %s" % (line, error))
		if reply.get("ok"):
			result.append(json.dumps(reply.get("result"), sort_keys=True, indent=1, ensure_ascii=False).splitlines())
		else:
			result.append(["refused: " + (reply.get("error") or "").strip().splitlines()[0]])
	return result


def source_digest(pid):
	# <!-- custom: A client that does not answer stops the run here: swallowing the error, the first version waited out its 30 s against a dead PID and blamed a reload. (Claude code Opus 5.5) -->
	try:
		return (saspilot.request(pid, "ping", {}).get("result") or {}).get("sourceDigest")
	except saspilot.PilotError as error:
		raise SystemExit("client %s gave no reply to 'ping': %s" % (pid, error))


def wait_digest(pid, digest, bSame=True):
	# <!-- custom: Waits until 'ping' says the game serves SASPilotCore.py with this content's MD5.
	# With bSame false, until it no longer says digest: the old copy swapped in may predate SOURCE_DIGEST, so its 'ping' says none.
	# Why: Assets/Python/SASPilot.py checks that file only every 20 ticks, while requests are served every tick, so the first request after a swap could still be served by the core just replaced: in the second negative test (2026-11-28) it asked for the moved-aside SASPilotTechs.py and failed, a false difference.
	# The first wait watched 'ping''s loads, which counts save loads, not code reloads, so it timed out (Codex's review).
	# Siblings reload on each request and need no wait. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	deadline = time.time() + 30
	while True:
		if (source_digest(pid) == digest) == bSame:
			return
		if time.time() > deadline:
			raise SystemExit("the game did not %s SASPilotCore.py with MD5 %s within 30 s; a failed reload keeps the previous version ('ping''s reloadError)" % (bSame and "serve" or "stop serving", digest))
		time.sleep(0.2)


def main():
	parser = argparse.ArgumentParser(description="Compare a running client's replies with the current SASPilot game files and with older copies swapped in.")
	parser.add_argument("old", help="a folder holding the old copies of the game files that changed, such as a backup of SASPilotCore.py made before a move")
	parser.add_argument("commands", help="a text file, one read command with its arguments per line, such as 'tech type=TECH_WRITING'; # starts a comment")
	parser.add_argument("--absent", action="append", default=[], help="a game file the old version did not have, such as SASPilotTechs.py, moved aside during the swap so its commands do not clash; repeatable")
	parser.add_argument("--pid", type=int, help="the client to ask; required with several clients running")
	args = parser.parse_args()
	commands = [line.strip() for line in Path(args.commands).read_text(encoding="utf-8").splitlines() if line.strip() and not line.strip().startswith("#")]
	# <!-- custom: Reads only: an order would run twice, once per version, so the second run would meet a changed game (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	orders = []
	for line in commands:
		if saspilot.command_kind(*parse(line)) != "read":
			orders.append(line)
	if orders:
		raise SystemExit("orders would run twice, once per version: %s" % "; ".join(orders))
	olds = sorted(Path(args.old).glob("*.py"))
	# <!-- custom: A backup by the core's former name is refused with the way out: the files are matched to the game folder by name, and SASPilotCommands.py became SASPilotCore.py on 2026-11-28, so such a copy would have been put beside the core rather than swapped for it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if [path for path in olds if path.name == "SASPilotCommands.py"]:
		raise SystemExit("%s holds SASPilotCommands.py, the core's name before 2026-11-28; rename the copy to SASPilotCore.py, which it is swapped for" % args.old)
	if not olds:
		raise SystemExit("no .py files in %s" % args.old)
	# <!-- custom: One client for the whole run, pinned by its PID, so both versions answer from the same game (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	pid = saspilot.pick_pid(args.pid)
	currentDigest = hashlib.md5((GAME / "SASPilotCore.py").read_bytes()).hexdigest()
	# <!-- custom: A reload is waited for only when the old core differs from the current one: with an identical copy among the old files, the game's digest never changes, and the wait timed out (Codex reproduced it). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	bCore = [path for path in olds if path.name == "SASPilotCore.py" and hashlib.md5(path.read_bytes()).hexdigest() != currentDigest] != []
	if bCore:
		wait_digest(pid, currentDigest)
	current = replies(commands, pid)
	keep = Path(tempfile.mkdtemp(prefix="saspilot_swap_"))
	for path in olds:
		shutil.copy2(GAME / path.name, keep / path.name)
	for name in args.absent:
		shutil.copy2(GAME / name, keep / name)
	print("current files kept in %s during the swap" % keep)
	try:
		for name in args.absent:
			(GAME / name).unlink()
		for path in olds:
			# <!-- custom: copy, not copy2: the copy is stamped now, so the game's (size, mtime) check sees a change even when the old file's size and saved time match the current one's. (Claude code Opus 5.5) -->
			place(path, GAME / path.name)
		if bCore:
			wait_digest(pid, currentDigest, False)
		previous = replies(commands, pid)
	finally:
		# <!-- custom: The files go back before any request: the first version pinged first, so a client that had gone left the old files in the working tree (Codex's review).
		# Every file is tried, and the copies are kept and named when one fails: the loop stopped at the first failure, leaving the files after it swapped or missing (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		failed = []
		for name in [path.name for path in olds] + list(args.absent):
			try:
				place(keep / name, GAME / name)
			except OSError as error:
				failed.append("%s (%s)" % (name, error))
		if failed:
			raise SystemExit("could not restore %s; the current versions are in %s, copy them back into %s" % (", ".join(failed), keep, GAME))
	shutil.rmtree(keep)
	if bCore:
		wait_digest(pid, currentDigest)
	iChanged = 0
	for (line, new, old) in zip(commands, current, previous):
		if new == old:
			print("same    %s" % line)
			continue
		iChanged += 1
		print("CHANGED %s" % line)
		if len(old) != len(new):
			for text in difflib.unified_diff(old, new, "old", "current", lineterm="", n=0):
				print("        " + text[:300])
			continue
		# <!-- custom: Each changed line from 60 characters before its first difference, as a reply is one JSON line: the first version printed each line's first 300 characters, which in the negative test were the same in both, so the change did not show. (Claude code Opus 5.5) -->
		# <!-- custom: The first five changed lines and a count: a field renamed in a list printed once per row, 13 pairs for one 'civics' reply in the test. (Claude code Opus 5.5) -->
		pairs = [(before, after) for (before, after) in zip(old, new) if before != after]
		for (before, after) in pairs[:5]:
			iSame = 0
			while iSame < min(len(before), len(after)) and before[iSame] == after[iSame]:
				iSame += 1
			start = max(0, iSame - 60)
			print("        old     ..." + before[start:start + 240])
			print("        current ..." + after[start:start + 240])
		if len(pairs) > 5:
			print("        ... %d more changed lines" % (len(pairs) - 5))
	print("%d of %d replies changed" % (iChanged, len(commands)))
	return 1 if iChanged else 0


if __name__ == "__main__":
	sys.exit(main())
