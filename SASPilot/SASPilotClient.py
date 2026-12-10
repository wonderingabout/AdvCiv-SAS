#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Command-line client of SASPilot, the in-game bridge in Assets/Python/SASPilot.py: reads and drives a running Civ4 through JSON requests instead of screenshots and clicks.
# A request is a file req_<id>.json in the game's mailbox folder SASPilot/<pid>, written whole and renamed into place; the game answers with rep_<id>.json on its next frame.
# See _1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md for how to use it, README_SASPilot_Commands.md for the commands and README_SASPilot_Findings.md for what was tried. (Claude code Fable 5.2 + Claude code Opus 5.5) -->

# <!-- custom: argparse reads the options, json the requests and replies, os and time the mailbox files and waits, sys the exit codes, uuid the request IDs, Path the folders. (Claude code Fable 5.2) -->
import argparse
import json
import os
# <!-- custom: re for plain, the tag stripping the SASPilot tools share; json already loads it, so importing it here costs nothing at a command's start (2026-11-29). (Claude code Opus 5.5) -->
import re
import sys
import time
import uuid
from pathlib import Path

# <!-- custom: run_autoplay from game_runs and desktop_windows from desktop, imported where used: on 2026-11-15 SASPilot's files moved to their own LLM_Helpers/saspilot folder, as the user saw piloting as a job of its own, and desktop_windows to LLM_Helpers/desktop; since 2026-11-20 SASPilot sits at the mod's root, so both are found under LLM_Helpers. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "LLM_Helpers" / "game_runs"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "LLM_Helpers" / "desktop"))
# <!-- custom: civ4_paths, in LLM_Helpers/lib, holds the Civ4 user folder, spelled out in eight scripts until 2026-12-02. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "LLM_Helpers" / "lib"))
import civ4_paths

# <!-- custom: desktop_windows launches and closes Civ4; run_autoplay writes the per-run INI and reads save headers. (Claude code Fable 5.2) -->
# <!-- custom: Both are imported only in the functions that need them: they took 18 of the 38 ms that importing this file cost, and every command starts a new Python (2026-11-13). (Claude code Opus 5.5) -->

# <!-- custom: The same folder as run_autoplay.USER_DIR, computed here so a plain request does not import run_autoplay. (Claude code Opus 5.5) -->
MAILBOX_ROOT = civ4_paths.USER_DIR / "SASPilot"
# <!-- custom: Replies at least this large are parsed and printed with orjson instead of the json module.
# On a Huge map's 1.6 MB plot reply the json module took 9 ms to parse and 58 ms to print indented, against 7 and 2 ms (2026-11-13); orjson costs about 27 ms to import, so small replies keep the json module. (Claude code Opus 5.5) -->
ORJSON_MIN_BYTES = 200000
# <!-- custom: How often the client looks for the reply.
# It was 0.02 s, which became most of the wait once the game served requests every frame; 0.001 s measured below 3 ms per ping (2026-11-13). (Claude code Opus 5.5) -->
POLL_SECONDS = 0.001


# <!-- custom: Per-client command log Logs/SASPilot_<processStartUtc>_<pid>.jsonl, one line per request: the user had nothing to watch while an agent played (replies are deleted once read), and a game reviewed later lacked the orders and their reasons to set beside SASGameRecord (2026-11-14).
# SASPilotConsole.py follows it. (Claude code Opus 5.5) -->
LOGS_DIR = MAILBOX_ROOT.parent / "Logs"
# <!-- custom: READ_COMMANDS, ACTION_COMMANDS and ACTION_ARGS live in game/SASPilotCore.py since 2026-12-02, as the in-game side needs them to refuse actions a network game cannot carry; read here from that file's lines alone, as parsing the whole 137 KB file cost 11 ms a command.
# A file whose tables cannot be found fails loudly. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _load_command_kinds():
	import ast
	path = Path(__file__).resolve().parent / "game" / "SASPilotCore.py"
	text = path.read_text(encoding="utf-8")
	start = text.index("\nREAD_COMMANDS = frozenset((")
	end = text.index("\n}\n", text.index("\nACTION_ARGS = {", start)) + 3
	tables = {}
	for node in ast.parse(text[start:end]).body:
		if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
			value = node.value.args[0] if isinstance(node.value, ast.Call) else node.value
			tables[node.targets[0].id] = ast.literal_eval(value)
	return frozenset(tables["READ_COMMANDS"]), frozenset(tables["ACTION_COMMANDS"]), tables["ACTION_ARGS"]


READ_COMMANDS, ACTION_COMMANDS, ACTION_ARGS = _load_command_kinds()
# <!-- custom: A logged result longer than this is cut, so a 1.6 MB plot reply does not flood the log; its size is still recorded. (Claude code Opus 5.5) -->
# <!-- custom: Whole for 99 in 100 replies since 2026-12-04, as the log should not lose data to save space (the user's remark); was 1,500, which cut a fifth of them. (Claude code Opus 5.5) -->
LOG_RESULT_CHARS = 50000
# <!-- custom: A printed reply keeps a row on one line when it fits this many characters, so a list reads as a table: 'units' took 2,145 lines, one per field, on turn 201, where a unit is about 270 characters. (Claude code Opus 5.5) -->
REPLY_LINE_CHARS = 450
# <!-- custom: Set by main for this invocation: the top-level command, so wait_for_turn's pings are not logged under 'endturn', and its note=, written on the first logged request only. (Claude code Opus 5.5) -->
_log_context = {"command": None, "note": None, "operator": None, "session": None}


# <!-- custom: A widget's or a game text's words without its markup tags, such as <font=4>EXIT</font>, for the SASPilot tools that read the window: SASPilotUISweep.py, SASPilotTabAudit.py and SASPilotCityScreenAudit.py each had their own copy (the user, 2026-11-29). (Claude code Opus 5.5) -->
def plain(text):
	# <!-- custom: None is empty, but 0 and False stay text, as the tools' copies kept them through str(text) (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if text is None:
		return ""
	return re.sub(r"<[^>]*>", "", str(text)).strip()


class SASPilotError(Exception):
	pass


def _process_start_utc(pid):
	# <!-- custom: The same <processStartUtc>_<pid> naming as SASRuntime's per-process files (KI#1081), as a PID alone is reused by Windows; from GetProcessTimes, None if the process cannot be opened. (Claude code Opus 5.5) -->
	import ctypes
	from ctypes import wintypes
	kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
	kernel32.OpenProcess.restype = wintypes.HANDLE
	handle = kernel32.OpenProcess(0x1000, False, pid)
	if not handle:
		return None
	try:
		times = [wintypes.FILETIME() for _ in range(4)]
		if not kernel32.GetProcessTimes(handle, *[ctypes.byref(t) for t in times]):
			return None
		ticks = (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
		return time.strftime("%Y%m%dT%H%M%S", time.gmtime(ticks / 10000000.0 - 11644473600))
	finally:
		kernel32.CloseHandle(handle)


def log_path(pid):
	started = _process_start_utc(pid)
	if started is None:
		return None
	return LOGS_DIR / ("SASPilot_%s_%d.jsonl" % (started, pid))


def command_kind(command, args):
	if command not in READ_COMMANDS:
		return "action"
	for key in ACTION_ARGS.get(command, ()):
		if key in (args or {}):
			return "action"
	return "read"


# <!-- custom: Result fields that are text drawn one line per item: a map's rows ('map', 'routes'), and the tech tree's columns ('rivaltechs' layout), which the console printed as one long cut line (the user, 2026-11-28). (Claude code Opus 5.5) -->
ROW_FIELDS = ("rows", "layout")


def shortened(value, budget):
	# <!-- custom: value within about budget characters and still the same kind of value, for the command log: a list keeps its first items and says how many are left out, a dict shares what its short fields leave among the long ones.
	# So a text map, such as the 70x40 one Codex found cut to nothing in 2026-11, keeps its first rows beside its other fields, without a case of its own. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	def size(item):
		return len(json.dumps(item, ensure_ascii=False, separators=(",", ":"))) + 1
	if size(value) <= budget:
		return value
	if isinstance(value, str):
		return value[:max(budget, 20)] + " ..."
	if isinstance(value, list):
		kept = []
		for item in value:
			cost = size(item)
			if cost > budget:
				# <!-- custom: A single long item is shortened itself rather than leaving the list empty. (Claude code Opus 5.5) -->
				if not kept:
					kept.append(shortened(item, budget))
				break
			budget -= cost
			kept.append(item)
		if len(kept) < len(value):
			kept.append("... %d more" % (len(value) - len(kept)))
		return kept
	if isinstance(value, dict):
		kept = {}
		left = len(value)
		for key in sorted(value, key=lambda key: size(value[key])):
			# <!-- custom: A dict of 2,500 entries kept them all, past the budget (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if budget <= 0:
				return dict([(key, kept[key]) for key in value if key in kept] + [("...", "%d more" % (len(value) - len(kept)))])
			kept[key] = shortened(value[key], max(budget // left - len(key) - 3, 20))
			budget -= size(kept[key]) + len(key) + 3
			left -= 1
		return dict((key, kept[key]) for key in value)
	return value


def error_text(reply):
	# <!-- custom: A refusal, such as a misspelt command, says all in its message; the traceback under it repeated it three times over (2026-12-04).
	# A bug keeps its traceback. (Claude code Opus 5.5) -->
	trace = reply.get("traceback") or ""
	lines = trace.rstrip().splitlines()
	if any(line.strip().startswith("raise ValueError(") for line in lines[-2:]):
		return str(reply.get("error"))
	return "%s\n%s" % (reply.get("error"), trace)


def row_field(result):
	# <!-- custom: The first such field a result has as a list of strings, else None; shared by the log's cut and SASPilotConsole.py. (Claude code Opus 5.5) -->
	if not isinstance(result, dict):
		return None
	for key in ROW_FIELDS:
		value = result.get(key)
		if isinstance(value, list) and all(isinstance(row, str) for row in value):
			return key
	return None


def _set_operator(operator=None):
	# <!-- custom: Who sends the commands, from --operator or the agent's environment; run by main and when a script imports this module, as scripts that imported it sent no operator, and the console marked their rows with a question mark for the operator (the user, 2026-11-28). (Claude code Opus 5.5) -->
	_log_context["operator"] = operator or os.environ.get("SAS_PILOT_OPERATOR") or None
	# <!-- custom: SAS_PILOT_OPERATOR_SESSION for any agent; Claude Code sets CLAUDE_CODE_SESSION_ID in its shell (seen 2026-11-14).
	# Codex sets CODEX_THREAD_ID (and CODEX_SESSION_ID), its rollout ID, as it reported the same day. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	_log_context["session"] = os.environ.get("SAS_PILOT_OPERATOR_SESSION") or os.environ.get("CLAUDE_CODE_SESSION_ID") or os.environ.get("CODEX_THREAD_ID") or None
	# <!-- custom: An agent's shell gives its session but not its model, and an agent can forget SAS_PILOT_OPERATOR for one call: two of this session's 'py' commands were logged without an operator (2026-11-14).
	# So the agent's kind names the operator when none is given; the session, the same either way, keeps those rows with the named ones. (Claude code Opus 5.5) -->
	if not _log_context["operator"]:
		if os.environ.get("CLAUDE_CODE_SESSION_ID"):
			_log_context["operator"] = "Claude Code"
		elif os.environ.get("CODEX_THREAD_ID"):
			_log_context["operator"] = "Codex"


_set_operator()


# <!-- custom: Added path for log_runner_step to pass on: run_autoplay.py's outcome row for an EXITED client has no process left to find the log by (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _log_request(pid, command, args, reply, error, kind=None, path=None):
	# <!-- custom: A failed log write never fails the command: the log is for watching and review, the command is the work. (Claude code Opus 5.5) -->
	# <!-- custom: The gate comes first: with SAS_PILOT_LOG=0 in the environment nothing is opened or formatted. The game never pays for this log, which the client writes. (Claude code Opus 5.5) -->
	# <!-- custom: Returns whether the line was written, which the explicit operator markers report (Codex's review); other callers ignore it. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if os.environ.get("SAS_PILOT_LOG") == "0":
		return False
	# <!-- custom: Except a ping whose reply carries news: 'endturn' waits for the AI's turn with pings, so the new turn and the Python errors raised meanwhile came on pings, which reached stderr but never the log or the console (talk-back test, turn 308 of the Asoka save, 2026-11-28). (Claude code Opus 5.5) -->
	bNews = reply is not None and (reply.get("pythonErrors") or reply.get("news") or reply.get("newsError"))
	if command == "ping" and _log_context["command"] != "ping" and not bNews:
		return False
	try:
		# <!-- custom: Added path so a caller can pass a log found while the client ran, so a row can still go to it after the client has exited, as run_autoplay.py's outcome row for an EXITED run (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		path = path or log_path(pid)
		if path is None:
			return False
		# <!-- custom: To the millisecond, as agent messages are timestamped: several commands land in one second, as when a city's queue gets two items (the user's request, 2026-11-14). (Claude code Opus 5.5) -->
		now = time.time()
		record = {"utc": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(now)) + ".%03dZ" % (int(now * 1000) % 1000), "cmd": command, "kind": kind or command_kind(command, args), "args": args or {}}
		# <!-- custom: Who sent the command, as several agents may pilot one client, such as Claude Code beside Codex instances (the user's idea, 2026-11-14): --operator or SAS_PILOT_OPERATOR, e.g. "Claude Code Opus 5.5".
		# Rows without one are left without the field rather than given a guess. (Claude code Opus 5.5) -->
		operator = _log_context["operator"]
		if operator:
			record["operator"] = operator
		# <!-- custom: The name alone would merge two sessions of the same agent and model, such as two Claude Code Opus 5.5 chats, which are different operators (the user, 2026-11-14).
		# So the agent's session ID goes with it, and name plus session is the operator's identity below; Claude Code's ID is also its session log's file name, which ties a row to its chat. (Claude code Opus 5.5) -->
		session = _log_context["session"]
		if session:
			record["operatorSession"] = session
		# <!-- custom: The note goes on the first action, or on the invoked command itself if that is a read: 'price' and 'endturn --turns' read the screen or the turn first, and the note landed on that read, which the watcher hides (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		if _log_context["note"] and (record["kind"] == "action" or command == _log_context["command"]):
			record["note"] = _log_context["note"]
			_log_context["note"] = None
		if reply is not None:
			record["turn"] = reply.get("gameTurn")
			record["ok"] = bool(reply.get("ok"))
			record["ms"] = round(reply.get("roundTripMs", 0.0), 3)
			# <!-- custom: The Python errors a reply carried go in the log too, so a session's errors can be read back with the actions around them (the user's question, 2026-11-28). (Claude code Opus 5.5) -->
			if reply.get("pythonErrors"):
				record["pythonErrors"] = reply["pythonErrors"]
			# <!-- custom: And what changed for the player since the previous reply, so the console shows it as it happens (the user's idea, 2026-11-28). (Claude code Opus 5.5) -->
			for key in ("news", "newsError"):
				if reply.get(key):
					record[key] = reply[key]
			if reply.get("ok"):
				text = json.dumps(reply.get("result"), ensure_ascii=False, separators=(",", ":"))
				record["bytes"] = reply.get("replyBytes")
				# <!-- custom: Cut by whole rows rather than in the middle of a string, which the console could only show as one clipped line (the user's remark, 2026-12-04).
				# See shortened. (Claude code Opus 5.5) -->
				record["result"] = reply.get("result")
				if len(text) > LOG_RESULT_CHARS:
					record["result"] = shortened(reply.get("result"), LOG_RESULT_CHARS)
					record["truncated"] = True
			else:
				record["error"] = reply.get("error")
		else:
			record["ok"] = False
			record["error"] = error
		# <!-- custom: Kept for main's last resort, which logs a failure the client raised itself unless an error row was already written for this invocation; errorLogged is set once the row is written, below (Codex's review, 2026-11-28: set here, a failed write suppressed the last resort with no row published). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		_log_context["pid"] = pid
		LOGS_DIR.mkdir(parents=True, exist_ok=True)
		# <!-- custom: Each request is numbered within its game turn (n) and within the log (seq), so the watcher can show T285-00012 and a line can be cited exactly: the user saw many rows in the same second (2026-11-14). seq is the exact reference, as a turn's numbers repeat after reloading an earlier turn.
		# Every SASPilotClient.py call is a new process, so the counters live in a small .seq file beside the log; a failed request takes the last turn.
		# Codex forced two calls to read the same counters and both wrote seq=9, so the .seq file is locked (msvcrt, one byte) from reading the counters to appending the line. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		import msvcrt
		descriptor = os.open(str(path.with_suffix(".seq")), os.O_RDWR | os.O_CREAT | os.O_BINARY)
		try:
			# <!-- custom: LK_LOCK retries for about 10 s and then raises, which the outer except turns into a skipped line rather than a stuck command. (Claude code Opus 5.5) -->
			msvcrt.locking(descriptor, msvcrt.LK_LOCK, 1)
			try:
				os.lseek(descriptor, 0, 0)
				try:
					# <!-- custom: Read to the end: a single 4096-byte read would cut the JSON once the operator list outgrew it, and the ValueError below would then silently reset the counters and operators (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
					chunks = []
					while True:
						chunk = os.read(descriptor, 65536)
						if not chunk:
							break
						chunks.append(chunk)
					counters = json.loads(b"".join(chunks).decode("ascii"))
				except ValueError:
					counters = {"turn": None, "n": 0, "seq": 0}
				if record.get("turn") is None:
					record["turn"] = counters.get("turn")
				if record["turn"] != counters.get("turn"):
					counters["turn"] = record["turn"]
					counters["n"] = 0
				lines = []
				# <!-- custom: The first row from an operator not yet in this log is preceded by a row of kind "operator", "Operator 2 joined: <name>", numbered in order of arrival; operators are remembered in the .seq file, under the same lock, so two agents starting at once still get distinct numbers.
				# grep '"kind": "operator"' lists who piloted the client. (Claude code Opus 5.5) -->
				operators = counters.setdefault("operators", [])
				# <!-- custom: The session alone when there is one: the name can vary within a session (a call without SAS_PILOT_OPERATOR is named by the agent's kind), the session cannot. (Claude code Opus 5.5) -->
				identity = session or operator
				# <!-- custom: An explicit 'operator joined' registers the operator too: it first wrote an unnumbered join, and the operator's next command a second, numbered one (Codex reproduced it). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
				if operator and identity not in operators and record["kind"] == "operator" and record["args"].get("event") == "joined":
					operators.append(identity)
				elif operator and identity not in operators and record["kind"] != "operator":
					operators.append(identity)
					counters["n"] += 1
					counters["seq"] += 1
					joined = {"utc": record["utc"], "cmd": "operator", "kind": "operator", "args": {"event": "joined", "operator": operator, "session": session, "number": len(operators), "total": len(operators)}, "operator": operator, "turn": record["turn"], "ok": True, "n": counters["n"], "seq": counters["seq"]}
					if session:
						joined["operatorSession"] = session
					lines.append(joined)
				if record["kind"] == "operator":
					# <!-- custom: How many operators this log has had, on each operator row, as the user asked for the total (2026-11-14). (Claude code Opus 5.5) -->
					record["args"]["total"] = len(operators)
					record["args"]["session"] = session
					record["args"]["number"] = (identity in operators and operators.index(identity) + 1) or None
				counters["n"] += 1
				counters["seq"] += 1
				record["n"] = counters["n"]
				record["seq"] = counters["seq"]
				lines.append(record)
				with open(path, "a", encoding="utf-8") as handle:
					for line in lines:
						handle.write(json.dumps(line, ensure_ascii=False) + "\n")
				if not record["ok"]:
					_log_context["errorLogged"] = True
				os.lseek(descriptor, 0, 0)
				os.ftruncate(descriptor, 0)
				os.write(descriptor, json.dumps(counters).encode("ascii"))
				return True
			finally:
				os.lseek(descriptor, 0, 0)
				msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
		finally:
			os.close(descriptor)
	except Exception:
		return False


def list_operators(pid):
	# <!-- custom: 'operator list': every operator of this client's log, in order of arrival, with its join and leave times, so who piloted and when is one command away rather than a grep (the user, 2026-11-14).
	# left is null until 'operator left' is written; an agent that just stops shows its last command instead.
	# Read from the log, the record of what happened; the .seq file holds only the identities, for numbering. (Claude code Opus 5.5) -->
	path = log_path(pid)
	if path is None or not path.exists():
		raise SASPilotError("no command log for client %d" % pid)
	operators = {}
	with open(path, encoding="utf-8", errors="replace") as handle:
		for line in handle:
			try:
				record = json.loads(line)
			except ValueError:
				continue
			name = record.get("operator")
			session = record.get("operatorSession")
			if not name and not session:
				continue
			# <!-- custom: Keyed by session when there is one, as _log_request numbers them; the name shown is the fullest one seen, so "Claude Code Opus 5.5" wins over a bare "Claude Code". (Claude code Opus 5.5) -->
			key = session or name
			entry = operators.get(key)
			if entry is None:
				entry = operators[key] = {"number": None, "operator": name, "session": session, "joined": record.get("utc"), "left": None, "commands": 0, "lastCommand": None, "errors": 0, "lastError": None}
			if name and len(name) > len(entry["operator"] or ""):
				entry["operator"] = name
			if record.get("kind") == "operator":
				args = record.get("args") or {}
				if args.get("number"):
					entry["number"] = args["number"]
				if args.get("event") == "left":
					entry["left"] = record.get("utc")
				# <!-- custom: An explicit join after a leave is a return: Codex's joined, left, joined test still showed present 0. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
				elif args.get("event") == "joined":
					entry["left"] = None
			# <!-- custom: Game markers are rows the client writes at a start or load, not the operator's commands (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
			elif record.get("kind") == "game":
				continue
			else:
				entry["commands"] += 1
				entry["lastCommand"] = record.get("utc")
				# <!-- custom: Refused commands per operator, such as a 'py' snippet in Python 3 syntax, so an agent can see how often it erred and when last (the user, 2026-11-14). (Claude code Opus 5.5) -->
				if not record.get("ok"):
					entry["errors"] += 1
					entry["lastError"] = record.get("utc")
				# <!-- custom: A command after a 'left' means the operator came back, so it is shown as present again. (Claude code Opus 5.5) -->
				entry["left"] = None
	result = sorted(operators.values(), key=lambda entry: (entry["number"] is None, entry["number"] or 0, entry["joined"] or ""))
	return {"log": str(path), "count": len(result), "present": len([entry for entry in result if entry["left"] is None]), "operators": result}


def remind(args, failed):
	# <!-- custom: Reminders the agent gets with each command's output, so the user need not point these out every time (the user, 2026-11-14): an error, and a 'py' action, whose snippet may belong in a command (AGENTS.md); 'SASPilotClient.py review' gathers them.
	# Printed on stderr, which the agent's tool shows beside the reply. (Claude code Opus 5.5) -->
	if args.command == "py":
		print("SASPilot: reminder: a 'py' action; if a later game would ask this again, make it a command in the module of its topic in SASPilot/game, such as SASPilotCities.py or SASPilotUnits.py (SASPilot/README.md lists them), rather than writing the code again (AGENTS.md). 'SASPilotClient.py review' lists this session's snippets.", file=sys.stderr)
	elif failed:
		print("SASPilot: reminder: 'SASPilotClient.py review' lists this session's errors and 'py' snippets.", file=sys.stderr)


def review(pid):
	# <!-- custom: 'SASPilotClient.py review': for this operator's session, its errors and its 'py' snippets grouped by code, most repeated first, from the client's log.
	# A snippet written more than once is the clearest case for a command; errors show what to fix in SASPilot or in how it is used. (Claude code Opus 5.5) -->
	path = log_path(pid)
	if path is None or not path.exists():
		raise SASPilotError("no command log for client %d" % pid)
	session = _log_context["session"]
	operator = _log_context["operator"]
	errors = []
	snippets = {}
	with open(path, encoding="utf-8", errors="replace") as handle:
		for line in handle:
			try:
				record = json.loads(line)
			except ValueError:
				continue
			if session and record.get("operatorSession") != session:
				continue
			if not session and record.get("operator") != operator:
				continue
			if record.get("kind") in ("game", "operator"):
				continue
			if not record.get("ok"):
				errors.append({"utc": record.get("utc"), "turn": record.get("turn"), "n": record.get("n"), "cmd": record.get("cmd"), "error": ((record.get("error") or "").splitlines() or [""])[0][:300]})
			if record.get("cmd") == "py":
				code = (record.get("args") or {}).get("code") or ""
				entry = snippets.setdefault(code, {"count": 0, "first": record.get("utc"), "last": None, "code": code})
				entry["count"] += 1
				entry["last"] = record.get("utc")
	grouped = sorted(snippets.values(), key=lambda entry: -entry["count"])
	return {"session": session, "operator": operator, "errors": len(errors), "errorList": errors[-20:], "pySnippets": sum([entry["count"] for entry in grouped]), "distinctSnippets": len(grouped), "snippets": grouped}


def health(pid, timeout):
	# <!-- custom: 'SASPilotClient.py health', the user's idea (2026-11-14): SASPilot's own state in one reply, gathered from 'ping' (the bridge's tick errors), the settings check, 'review' (this session's errors and 'py' snippets), 'operator list', the session's role and fog, and whether a watcher console follows this client.
	# "problems" lists what needs a look, empty when all is well. (Claude code Opus 5.5) -->
	ping = request(pid, "ping", {}, timeout)
	if not ping.get("ok"):
		raise SASPilotError("ping failed: %s" % ping.get("error"))
	state = ping["result"]
	role = request(pid, "role", {}, timeout)
	fog = request(pid, "fog", {}, timeout)
	unset = [row["name"] for row in settings_check() if not row["ok"]]
	mine = review(pid)
	operators = list_operators(pid)
	watchers = []
	try:
		# <!-- custom: subprocess asks PowerShell for running watcher processes; imported here as only this listing needs it. (Claude code Opus 5.5) -->
		import subprocess
		output = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -match 'SASPilotConsole' } | ForEach-Object { $_.CommandLine }"], capture_output=True, text=True, timeout=30).stdout
		watchers = [line for line in output.splitlines() if "--pid %d" % pid in line]
	except Exception:
		watchers = None
	problems = []
	if state.get("tickError"):
		problems.append("bridge tick error: %s" % state["tickError"])
	if unset:
		problems.append("settings not at their recommended values: %s" % ", ".join(unset))
	if mine["errors"]:
		problems.append("%d errors this session ('SASPilotClient.py review')" % mine["errors"])
	repeated = [entry for entry in mine["snippets"] if entry["count"] > 1]
	if repeated:
		problems.append("%d 'py' snippets written more than once: candidates for commands" % len(repeated))
	if watchers == []:
		problems.append("SASPilotConsole is missing for this client ('SASPilotConsole.py --window --pid %d')" % pid)
	return {"pid": pid, "gameTurn": state.get("gameTurn"), "sourceDigest": state.get("sourceDigest"), "tickErrorCount": state.get("tickErrorCount"), "role": role.get("result", {}).get("role"), "fog": fog.get("result", {}).get("fog"), "settingsNotSet": unset, "sessionErrors": mine["errors"], "sessionSnippets": mine["pySnippets"], "repeatedSnippets": len(repeated), "operators": operators["count"], "operatorsPresent": operators["present"], "watchers": watchers is not None and len(watchers) or None, "problems": problems}


def log_game_marker(pid, event, save, state):
	# <!-- custom: One Civ4 process often plays dozens of games in a session (each replay and each 'menu path=' loads one), so its command log mixes them; SASGameRecord and BBAI split per load because the DLL knows each load. A row of kind "game" at each 'start' and load, with the save (or the new game's map) and its turn, marks where each game begins: grep '"kind": "game"' to split the log, and SASPilotConsole.py prints it as a banner (the user, 2026-11-14).
	# A file per game was not chosen: a session of short replays would leave dozens of small files. (Claude code Opus 5.5) -->
	args = {"event": event, "save": save, "map": state.get("mapScript"), "gameTurn": state.get("gameTurn"), "loads": state.get("loads"), "role": state.get("role") or "all"}
	# <!-- custom: The recommended-settings check went only to the terminal that ran 'start' (stderr), so a person watching the console never saw it; the user asked whether it had been forgotten (2026-11-14).
	# Its result goes on the game row too: how many were checked and the names not at their recommended value, which the watcher's banner shows. (Claude code Opus 5.5) -->
	try:
		rows = settings_check()
		args["settingsChecked"] = len(rows)
		args["settingsNotSet"] = ["%s=%s (recommended %s)" % (row["name"], row["current"], row["recommended"]) for row in rows if not row["ok"]]
	except Exception as error:
		args["settingsError"] = str(error)
	_log_request(pid, "game", args, {"ok": True, "gameTurn": state.get("gameTurn"), "result": None}, None, kind="game")


def log_runner_step(pid, command, args, turn=None, path=None):
	# <!-- custom: Added for run_autoplay.py to log its start and outcome as action rows, so the console shows them; the runner sends no SASPilot command of its own, so its console had nothing to show (the user, 2026-12-01). (Claude code Opus 5.5) -->
	return _log_request(pid, command, args, {"ok": True, "gameTurn": turn, "result": None}, None, kind="action", path=path)


def live_mailboxes():
	import desktop_windows
	# <!-- custom: A mailbox outlives its process, so keep only folders whose PID still runs; a recycled PID that is not Civ4 never answers and times out. (Claude code Fable 5.2) -->
	# <!-- custom: Running, not only alive, and still Civ4: process_alive also counts a client hung at exit (KI#1102) and a process whose state cannot be read, so after desktop_windows close had ended client 25792, a command refused with "several piloted clients run (25792, 26436); pass --pid" (2026-12-05).
	# The image name also drops a PID that Windows gave to another program since. (Claude code Opus 5.5) -->
	result = []
	if MAILBOX_ROOT.is_dir():
		for folder in MAILBOX_ROOT.iterdir():
			if not folder.name.isdigit() or desktop_windows.process_state(int(folder.name)) != "running":
				continue
			identity = desktop_windows.process_identity(int(folder.name))
			if identity is not None and (identity[0] or "").lower() == civ4_paths.EXE_NAME.lower():
				result.append(int(folder.name))
	return sorted(result)


def layout_clients(monitor=1, wait=0.0, layout=None):
	# <!-- custom: layout added for SASPilotConsole's gathered and split; None is gathered for two clients and split otherwise, each laid out only where it fits, else one band per client (2026-12-02). (Claude code Opus 5.5) -->
	# <!-- custom: Each console is asked to reopen itself for its place, through <log>.relayout, rather than moved from here: a moved console keeps its text buffer's width, so its lines scrolled sideways (the user's screenshot, 2026-12-02; KI#123).
	# The new console lays out its game and itself; this waits up to 20 s for each to take over. (Claude code Opus 5.5) -->
	# <!-- custom: The user's ask (2026-11-15): with two clients, each console beside its own Civ4, rather than the second client's console opened full height over the first.
	# One band per running client, the oldest on top, as SASPilotConsole.arrange lays out a band; a console is found by the title it sets, waiting up to 'wait' seconds for one just opened. (Claude code Opus 5.5) -->
	import desktop_windows
	import SASPilotConsole
	clients = [(SASPilotConsole.process_instance(pid), pid) for pid in live_mailboxes()]
	clients = [pid for (instance, pid) in sorted(clients) if instance is not None]
	deadline = time.monotonic() + wait
	found = []
	for slot in range(len(clients)):
		pid = clients[slot]
		title = u"SASPilotConsole - Civ4 client %d" % pid
		hwnd = desktop_windows.window_by_title(title)
		while hwnd is None and time.monotonic() < deadline:
			time.sleep(0.5)
			hwnd = desktop_windows.window_by_title(title)
		path = log_path(pid)
		if hwnd is None or path is None:
			continue
		found.append((slot, pid, path))
	# <!-- custom: One layout for the whole group, chosen before any window moves: each console falling back on its own let split put the first client on monitor 1 and, when the second did not fit monitor 2, the second's band over the first's full-height console too (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	chosen = layout or (len(clients) == 2 and "gathered" or "split")
	if [pid for (slot, pid, path) in found if SASPilotConsole.layout_rects(pid, slot, len(clients), monitor, chosen) is None]:
		chosen = SASPilotConsole.FALLBACK_LAYOUT
	requested = []
	for (slot, pid, path) in found:
		request_id = "%d-%d-%d" % (os.getpid(), pid, int(time.time() * 1000))
		path.with_suffix(".relayout").write_text(json.dumps({"id": request_id, "expires": time.time() + 20.0, "slot": slot + 1, "slots": len(clients), "layout": chosen}), encoding="ascii")
		requested.append((pid, path, request_id))
	placed = []
	deadline = time.monotonic() + 20.0
	# <!-- custom: Placed once the new console has written this request's ID to <log>.watch, which it does after laying out both windows: a new PID alone counted a console still opening, whose marker held none, as placed in 0.6 s, and a reopen that failed after reading the request as placed too (Codex's review, 2026-12-02).
	# A request still unread at the deadline is removed, so no later console applies it. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	for (pid, path, request_id) in requested:
		while time.monotonic() < deadline:
			try:
				state = json.loads(path.with_suffix(".watch").read_text(encoding="ascii"))
			except (OSError, ValueError):
				state = {}
			if state.get("relayout") == request_id:
				placed.append(pid)
				break
			time.sleep(0.25)
		else:
			try:
				if json.loads(path.with_suffix(".relayout").read_text(encoding="ascii")).get("id") == request_id:
					path.with_suffix(".relayout").unlink()
			except (OSError, ValueError):
				pass
	return {"layout": chosen, "placed": placed}


def remove_dead_mailboxes():
	import desktop_windows
	# <!-- custom: Dead processes' folders hold only our own request and reply files, so they are deleted directly. (Claude code Fable 5.2) -->
	if not MAILBOX_ROOT.is_dir():
		return
	for folder in MAILBOX_ROOT.iterdir():
		if folder.name.isdigit() and not desktop_windows.process_alive(int(folder.name)):
			for item in folder.iterdir():
				item.unlink()
			folder.rmdir()


def pick_pid(pid):
	if pid is not None:
		return pid
	# <!-- custom: A single mailbox is used without checking its process, which needs desktop_windows; if that Civ4 has exited, the request's timeout says so. (Claude code Opus 5.5) -->
	if MAILBOX_ROOT.is_dir():
		folders = [int(folder.name) for folder in MAILBOX_ROOT.iterdir() if folder.name.isdigit()]
		if len(folders) == 1:
			return folders[0]
	pids = live_mailboxes()
	if len(pids) == 1:
		return pids[0]
	if not pids:
		raise SASPilotError("no piloted Civ4 is running; start one with: SASPilotClient.py start, or join a game already running with: SASPilotClient.py attach")
	raise SASPilotError("several piloted clients run (%s); pass --pid" % ", ".join(str(p) for p in pids))


def load_orjson():
	# <!-- custom: orjson is optional: without it, large replies use the json module, slower but the same data (Codex's review found a large reply raised ImportError instead). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	try:
		import orjson
		return orjson
	except ImportError:
		return None


def load_reply(raw):
	if len(raw) >= ORJSON_MIN_BYTES:
		orjson = load_orjson()
		if orjson is not None:
			return orjson.loads(raw)
	return json.loads(raw.decode("ascii"))


def request(pid, command, args=None, timeout=60.0):
	# <!-- custom: Every request, including those 'price', 'endturn --turns' and 'menu' send for one invocation, goes to the command log; see _log_request. (Claude code Opus 5.5) -->
	try:
		reply = _request(pid, command, args, timeout)
	# <!-- custom: Any failure, not only SASPilotError: a raw OSError writing the request escaped the log (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	except Exception as error:
		_log_request(pid, command, args, None, "%s: %s" % (type(error).__name__, error))
		raise
	_log_request(pid, command, args, reply, None)
	# <!-- custom: The game puts in any reply the Python errors its client wrote since the previous one, raised by the command or by code the EXE ran in between; printed here, to stderr, so every command and script shows them, whatever it prints of the result.
	# The user's idea (2026-11-28), after seeing an error (KI#123.7) that no reply had shown while testing went on; 'pyerrors' keeps the last 400 writes. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if reply.get("pythonErrors"):
		print("Civ4 %d: %d Python error output writes since the last reply ('pyerrors' keeps the last 400; 'closeerrors' closes the dialogs they opened):" % (pid, reply["pythonErrors"]["writes"]), file=sys.stderr)
		for line in reply["pythonErrors"]["lines"]:
			print("  " + line, file=sys.stderr)
	# <!-- custom: What changed for the player since the previous reply, one line on stderr like the errors above, so a script's stdout stays its result. (Claude code Opus 5.5) -->
	if reply.get("news"):
		print("Civ4 %d since the last reply: %s" % (pid, news_text(reply["news"])), file=sys.stderr)
	if reply.get("newsError"):
		print("Civ4 %d: the news since the last reply failed: %s" % (pid, reply["newsError"]), file=sys.stderr)
	return reply


def news_text(news):
	# <!-- custom: A reply's 'news' as one short line, "turn 307->308, learned TECH_FLIGHT, Delhi 12->13", shared with SASPilotConsole.py. (Claude code Opus 5.5) -->
	parts = []
	if news.get("eliminated"):
		parts.append("ELIMINATED")
	if "gameState" in news:
		parts.append("game %s->%s" % tuple(news["gameState"]))
	if news.get("winner"):
		parts.append("won by %s (%s)" % (news["winner"], news.get("victory")))
	for (key, label) in (("turn", "turn"), ("rank", "score rank"), ("units", "units"), ("greatPeople", "Great People"), ("goldenAge", "golden age")):
		if key in news:
			part = "%s %s->%s" % (label, news[key][0], news[key][1])
			if key == "rank":
				part += " of %s" % news.get("ranked")
			parts.append(part)
	# <!-- custom: One news item per line, in the order they print, as on one line of 650 characters the table was hard to scan (2026-12-02). (Claude code Opus 5.5) -->
	for (key, label) in (
		("era", "era"),
		("techsLearned", "learned"),
		("citiesGained", "cities gained"),
		("citiesLost", "cities lost"),
		("disorder", "disorder in"),
		("disorderEnded", "disorder ended in"),
		("warsStarted", "war with"),
		("warsEnded", "war ended with"),
		("religionsFounded", "religion founded"),
		("corporationsFounded", "corporation founded"),
		("worldWondersBuilt", "world wonder built"),
		("starving", "starving in"),
		("starvingEnded", "starving ended in"),
		("civicsAdopted", "civics adopted"),
		("resourcesGained", "resources gained"),
		("resourcesLost", "resources lost"),
		("vassalOf", "vassal of"),
		("vassalEnded", "no longer vassal of"),
	):
		value = news.get(key)
		if value:
			parts.append("%s %s" % (label, value if isinstance(value, str) else ", ".join(value)))
	if "research" in news:
		parts.append("research %s->%s" % tuple(news["research"]))
	for (key, label) in (("anarchy", "anarchy"), ("treasuryShort", "treasury short"), ("strike", "strike"), ("stateReligion", "state religion")):
		if key in news:
			parts.append("%s %s->%s" % (label, news[key][0], news[key][1]))
	for entry in news.get("population") or []:
		parts.append("%s pop %s->%s" % (entry["city"], entry["pop"][0], entry["pop"][1]))
	for entry in news.get("built") or []:
		parts.append("%s built %s" % (entry["city"], entry["building"]))
	if news.get("messages"):
		# <!-- custom: A message as text alone is read too: the first rows of 2026-11-28 logged them so, before each got its type, and a reopened console replays its log from the start, which raised TypeError on them (Codex reproduced it). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		parts.append("messages: %s%s" % (" | ".join([isinstance(message, str) and message or message["text"] for message in news["messages"]]), news.get("messagesNotShown") and " (+%d more; 'messages since=%s' lists them)" % (news["messagesNotShown"], news.get("messagesSince")) or ""))
	return ", ".join(parts)


def _request(pid, command, args=None, timeout=60.0):
	# <!-- custom: Returns the reply dict: ok, result or error and traceback, gameTurn.
	# The game serves requests on its updates, every frame in game, so a reply can wait behind a long AI turn or a load. (Claude code Fable 5.2 + Claude code Opus 5.5) -->
	mailbox = MAILBOX_ROOT / str(pid)
	if not mailbox.is_dir():
		raise SASPilotError("no mailbox %s; is SASPilot on for that client?" % mailbox)
	request_id = "%d_%s" % (time.time_ns(), uuid.uuid4().hex[:8])
	# <!-- custom: roundTripMs runs from writing the request to reading the reply; with the game's gameMs it splits a request into serving time and waiting for the game to look. (Claude code Opus 5.5) -->
	started = time.perf_counter()
	# <!-- custom: The game's session from its hello.json, which a launched game requires on every request, so a stale request in a recycled PID's folder cannot run (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	text = json.dumps({"id": request_id, "cmd": command, "args": args or {}, "session": _hello_session(mailbox / "hello.json")})
	request_name = "req_%s.json" % request_id
	temp = mailbox / ("tmp_%s.json" % request_id)
	temp.write_text(text, encoding="ascii")
	temp.replace(mailbox / request_name)
	reply_path = mailbox / ("rep_%s.json" % request_id)
	deadline = time.monotonic() + timeout
	# <!-- custom: Without the liveness check in pick_pid, a mailbox left by a crashed Civ4 waited out the whole timeout; checking once a late reply passes 1 s reports it then, and costs nothing when the reply is quick (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	alive_check_at = time.monotonic() + 1.0
	sent_at = time.monotonic()
	errors_before = python_error_log_size()
	while True:
		if reply_path.exists():
			try:
				raw = reply_path.read_bytes()
			except OSError:
				# <!-- custom: An unreadable reply restarted the loop before the deadline check, so a locked one could wait for ever (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
				if time.monotonic() > deadline:
					raise SASPilotError("the reply to request %s, %s, could not be read within %g s" % (request_id, reply_path.name, timeout))
				time.sleep(POLL_SECONDS)
				continue
			# <!-- custom: Replies are renamed into place whole, so one that does not parse is a bridge bug, not a write in progress: retrying it hid an invalid reply behind a timeout.
			# The file is kept for inspection. (Claude code Fable 5.2) -->
			try:
				reply = load_reply(raw)
			except ValueError as error:
				raise SASPilotError("reply %s is not valid JSON (%s)" % (reply_path, error))
			reply_path.unlink()
			reply["roundTripMs"] = (time.perf_counter() - started) * 1000.0
			reply["replyBytes"] = len(raw)
			return reply
		if time.monotonic() > alive_check_at:
			# <!-- custom: Again every 2 s, and with the failure dialogs 'wait' already looked for: after a crash every command waited its whole 60 s, then guessed that the game "may be loading" (the user asked whether SASPilot got stuck, 2026-12-04). (Claude code Opus 5.5) -->
			alive_check_at = time.monotonic() + 2.0
			# <!-- custom: desktop_windows tells whether the game process is still alive; imported only when a reply is late. (Claude code Opus 5.5) -->
			import desktop_windows
			try:
				if not desktop_windows.process_alive(pid):
					raise SASPilotError("Civ4 %d has exited" % pid)
				raise_failure_dialog(pid)
				raise_python_errors(pid, errors_before, sent_at)
				picture_silence(pid, sent_at, 15.0)
			except SASPilotError:
				try:
					(mailbox / request_name).unlink()
				except OSError:
					pass
				raise
		if time.monotonic() > deadline:
			# <!-- custom: Withdraw the unanswered request so it does not run later, out of context. (Claude code Fable 5.2) -->
			# <!-- custom: Only a request the game has not claimed can be withdrawn: it renames req_ to run_ before running it (SASPilotCore.poll).
			# The error now says which case it was, as a retry after a command already started would repeat it (ChatGPT's review, 2026-11-14). (Claude code Opus 5.5 + ChatGPT-5.6-Sol) -->
			try:
				(mailbox / request_name).unlink()
				started_note = "it was withdrawn before the game took it, so retrying is safe"
			except FileNotFoundError:
				# <!-- custom: A run_ only says the game claimed it.
				# The game reads before claiming since 2026-11-27, but a failed reply write can still leave it behind, so the outcome is unknown.
				# One last look catches a reply that landed at the deadline; the request ID lets the caller find a later one. (Claude code Opus 5.5 + GPT-6.1-Sol + GPT-6.2-Sol) -->
				if reply_path.exists():
					continue
				started_note = "the game claimed request %s, outcome unknown, so check the game's state before retrying; a late reply would be %s" % (request_id, reply_path.name)
			except OSError:
				started_note = "request %s could not be withdrawn, so check the game's state before retrying" % request_id
			# <!-- custom: desktop_windows tells whether the game process is still alive, before saying the request timed out. (Claude code Opus 5.5) -->
			import desktop_windows
			if not desktop_windows.process_alive(pid):
				raise SASPilotError("Civ4 %d has exited" % pid)
			raise SASPilotError("no reply to %r within %g s (%s); Civ4 %d may be loading, in a long turn, at the main menu or showing a dialog" % (command, timeout, started_note, pid))
		time.sleep(POLL_SECONDS)


def call(pid, command, args=None, timeout=60.0):
	# <!-- custom: The result alone, raising on a failed command; for scripts that import this module. (Claude code Fable 5.2) -->
	reply = request(pid, command, args, timeout)
	if not reply.get("ok"):
		raise SASPilotError(error_text(reply))
	return reply.get("result")


CRASH_PROMPT = "CIV4_CRASH_DUMP_PROMPT"


def failure_dialog(pid):
	# <!-- custom: The failure dialog the runtime exit observer saw on this client, from its SASRuntimeExit_<start>_<pid>.json, or None.
	# A client stuck on such a dialog stays alive, so a wait that checked only for the process waited out its whole timeout: loading an older SAS48 save on 2026-11-29 raised a Microsoft Visual C++ Runtime Error during LOADING_SAVE, which the observer recorded within a second, while 'start' waited on and the user noticed the dialog first. (Claude code Opus 5.5) -->
	# <!-- custom: Only the newest receipt for this process ID, whose observer still watches a live process, and only a dialog still on screen: an earlier process with the same ID leaves its receipt EXITED, and a dismissed dialog stays recorded with visible false; matching on the ID alone stopped a healthy client (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	paths = sorted(LOGS_DIR.glob("SASRuntimeExit_*_%d.json" % pid))
	if not paths:
		return None
	try:
		observation = json.loads(paths[-1].read_text(encoding="utf-8-sig"))
	except (OSError, ValueError):
		return None
	dialog = observation.get("failureDialog")
	# <!-- custom: Civ4's crash prompt counts once answered too: after a full dump the dead process stays listed (2026-12-04). (Claude code Opus 5.5) -->
	if observation.get("observerState") == "EXITED" or not dialog or not (dialog.get("visible") or dialog.get("kind") == CRASH_PROMPT):
		return None
	return dialog


def raise_failure_dialog(pid):
	# <!-- custom: A Python error while Civ4 loads stopped it behind a dialog that the runtime exit observer, which starts later, does not see; 'start' then waited out its timeout (the user's screenshot, 2026-12-04). (Claude code Opus 5.5) -->
	import desktop_windows
	error = desktop_windows.loading_error(pid)
	if error:
		raise SASPilotError("Civ4 %d shows a box titled '%s':\n%s" % ((pid,) + error))
	dialog = failure_dialog(pid)
	if dialog:
		context = dialog.get("runtimeContext") or {}
		# <!-- custom: The title stands in for a dialog with no text, which had raised IndexError instead (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		lines = (dialog.get("text") or "").strip().splitlines() or [dialog.get("title") or "no text"]
		raise SASPilotError("Civ4 %d shows a failure dialog, %s, during %s: %s" % (pid, dialog.get("kind"), context.get("activity", "?"), lines[0]))


# <!-- custom: A new game whose map script was missing showed one Python error popup after another and answered nothing, while 'start' waited its whole 15 minutes; the user saw it first (2026-12-04).
# Errors alone do not stop a wait, as the game often goes on after one: it must also have stopped answering for a while.
# PythonErr.log is shared by every client (KI#1081), so another client's errors could show here, but only while this one is silent. (Claude code Opus 5.5) -->
PYTHON_ERROR_LOG = LOGS_DIR / "PythonErr.log"
SILENT_SECONDS = 8.0


def python_error_log_size():
	try:
		return PYTHON_ERROR_LOG.stat().st_size
	except OSError:
		return 0


# <!-- custom: Whatever else holds the game, such as a prompt the EXE draws in its own window, shows in a picture of it: the agent is told where one is while the wait goes on, instead of guessing after the timeout.
# A hot-seat prompt had been waited out for 60 s, and the user asked for a general way (2026-12-04).
# One per silence, as a long AI turn is silent too. (Claude code Opus 5.5) -->
_pictured_silences = set()


def picture_silence(pid, silent_since, seconds):
	if silent_since in _pictured_silences or time.monotonic() - silent_since < seconds:
		return
	_pictured_silences.add(silent_since)
	# <!-- custom: On a thread of its own, and any failure only leaves the picture out: a hung window could hold the capture past the wait's own deadline (Codex's reviews). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	import threading

	def capture():
		try:
			shot = print_window_shot(pid, SCREENSHOT_DIR / ("SASPilotSilent_%d.JPG" % pid))["shot"]
		except Exception:
			return
		print("Civ4 %d has not answered for %d s, in a long turn or behind a box in its window; a picture of it: %s" % (pid, seconds, shot), file=sys.stderr)

	threading.Thread(target=capture, daemon=True).start()


def raise_python_errors(pid, size_before, silent_since):
	if time.monotonic() - silent_since < SILENT_SECONDS or python_error_log_size() <= size_before:
		return
	with PYTHON_ERROR_LOG.open("rb") as log:
		log.seek(size_before)
		lines = [line.strip() for line in log.read(4000).decode("utf-8", "replace").splitlines() if line.strip()]
	named = [line for line in lines if "Error:" in line or line.startswith(("Failed", "ERR:"))] or lines
	raise SASPilotError("Civ4 %d stopped answering after a Python error, probably behind its error popup: %s (more in %s)" % (pid, " / ".join(named[:3]), PYTHON_ERROR_LOG))


# <!-- custom: errors_before is the size PythonErr.log had before the awaited step; 0 from 'start', whose errors can come before the first ping, so a size taken here had counted them as old. (Claude code Opus 5.5) -->
def wait_for_turn(pid, timeout, after_turn=None, after_loads=None, errors_before=None):
	# <!-- custom: Until a game runs and it is the active player's turn with no autoplay left: after start, endturn, autoplay or a load. (Claude code Fable 5.2) -->
	import desktop_windows
	deadline = time.monotonic() + timeout
	last = None
	answered_at = time.monotonic()
	if errors_before is None:
		errors_before = python_error_log_size()
	while time.monotonic() < deadline:
		if not desktop_windows.process_alive(pid):
			raise SASPilotError("Civ4 %d has exited" % pid)
		raise_failure_dialog(pid)
		try:
			last = call(pid, "ping", timeout=min(10.0, max(1.0, deadline - time.monotonic())))
		except SASPilotError:
			raise_failure_dialog(pid)
			raise_python_errors(pid, errors_before, answered_at)
			picture_silence(pid, answered_at, 30.0)
			continue
		answered_at = time.monotonic()
		# <!-- custom: after_turn also requires a later game turn: sendTurnComplete takes effect after the reply, so a ping right after 'endturn' still showed the old turn as active. (Claude code Fable 5.2) -->
		# <!-- custom: after_loads requires a load counted after that number; see load_game. (Claude code Opus 5.5) -->
		if last.get("inGame") and last.get("turnActive") and not last.get("autoPlayTurns") and (after_turn is None or last.get("gameTurn", -1) > after_turn) and (after_loads is None or (last.get("loads") or 0) > after_loads):
			return last
		# <!-- custom: An eliminated player gets no more turns, so this asked the game every 0.2 s until the timeout, which the user saw as a non-stop "ping" in the console (2026-12-04). (Claude code Opus 5.5) -->
		if last.get("inGame") and last.get("alive") is False and not last.get("autoPlayTurns") and (after_loads is None or (last.get("loads") or 0) > after_loads):
			raise SASPilotError("the active player was eliminated at turn %s, so no turn will come; 'menu' leaves this game" % last.get("gameTurn"))
		time.sleep(0.2)
	raise SASPilotError("no active turn within %g s; last ping: %s" % (timeout, json.dumps(last)))


# <!-- custom: held, when given, is the popup policy SASPilot's menu sets once it accepts the load; run_autoplay.py passes False. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def load_game(pid, path, timeout=600.0, held=None):
	# <!-- custom: Loads a save in a running client and returns once that game waits for orders.
	# Waiting for an active turn alone returned at once on the game being left, which still answered as in game, so the first commands after a load ran on the old game (2026-11-13); SASPilot counts finished loads, and this waits for the count to rise. (Claude code Opus 5.5) -->
	check_save_mod(Path(path))
	before = call(pid, "ping").get("loads")
	if before is None:
		raise SASPilotError("this client's SASPilot does not count loads; restart Civ4 so its Python includes SASPilot.onLoad")
	menu_args = {"path": str(path)}
	if held is not None:
		menu_args["held"] = held
	call(pid, "menu", menu_args)
	state = wait_for_turn(pid, timeout, after_loads=before)
	log_game_marker(pid, "load", str(path), state)
	return state


def _is_scenario(save):
	# <!-- custom: Civ4's own scenarios end in .Civ4WorldBuilderSave, which the first check, BtS's .CivBeyondSwordWBSave alone, took for a save (2026-12-03). (Claude code Opus 5.5) -->
	return save.suffix.lower() in (".civbeyondswordwbsave", ".civ4worldbuildersave")


def resolve_save(name):
	# <!-- custom: SASPilotReplay.py already took a bare name from Saves/single, while start --save took only a path, so on 2026-11-13 "start --save sas_pilot_fogplay_t148" failed; both now share this lookup.
	# The extension may be left out too. (Claude code Opus 5.5) -->
	# <!-- custom: The extension is added before anything is looked up, and only a bare name falls back to Saves/single: the first draft checked the path without its extension, so "samples/local" went to Saves/single although samples/local.CivBeyondSwordSave existed (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	save = Path(name)
	if not save.suffix:
		save = save.with_suffix(".CivBeyondSwordSave")
	if not save.is_absolute() and not save.is_file():
		# <!-- custom: A relative path missing from the working folder is also tried under Saves, as Civ4 lists saves there: on 2026-11-15 "start --save single/WILLEM_VAN_T0119_..._STOP" failed, as only a bare name was looked up. (Claude code Opus 5.5) -->
		if save.parent == Path("."):
			save = Path(MAILBOX_ROOT).parent / "Saves" / "single" / save.name
		else:
			save = Path(MAILBOX_ROOT).parent / "Saves" / save
	return save.resolve()


# <!-- custom: The folders the game saves into, under My Games\beyond the sword\Saves: Civ4 writes autosaves to an auto folder inside each. (Claude code Opus 5.5) -->
SAVE_FOLDERS = ("single", "auto", "multi", "hotseat", "pbem", "pitboss")


def save_folder(name):
	# <!-- custom: A folder of saves by its short name: "auto" is the single player's autosaves (Saves\single\auto), any other name or relative path is under Saves, such as "multi/auto", and an absolute path is taken as given. (Claude code Opus 5.5) -->
	saves = Path(MAILBOX_ROOT).parent / "Saves"
	if name == "auto":
		return saves / "single" / "auto"
	folder = Path(name)
	return folder if folder.is_absolute() else saves / folder


def list_saves(folder_name="single", match=None):
	# <!-- custom: A folder's saves newest first, as the Load Game dialog lists them by default (its Modified heading sorted descending), each with its row: the dialog's rows hold only a name, size and date drawn by the EXE, which SASPilot cannot read, so the list comes from the disk.
	# Equal times are ordered by name, which the dialog may not do; the row is this list's handle for 'menuload folder= row=', which types the file's full path rather than clicking a row, so no dialog order is relied on.
	# Added on 2026-12-03 when the user asked to browse folders such as auto and pick a save without typing its name. (Claude code Opus 5.5) -->
	folder = save_folder(folder_name)
	if not folder.is_dir():
		raise SASPilotError("no folder of saves %s; folders: %s, a path under Saves or an absolute one" % (folder, ", ".join(SAVE_FOLDERS)))
	files = [entry for entry in folder.iterdir() if entry.is_file() and entry.suffix.lower() == ".civbeyondswordsave"]
	files.sort(key=lambda entry: (-entry.stat().st_mtime, entry.name.lower()))
	rows = []
	for row, entry in enumerate(files):
		if match and match.lower() not in entry.name.lower():
			continue
		stat = entry.stat()
		rows.append({"row": row, "name": entry.name, "kb": (stat.st_size + 1023) // 1024, "modified": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(stat.st_mtime))})
	subfolders = sorted(entry.name for entry in folder.iterdir() if entry.is_dir())
	return {"folder": str(folder), "count": len(files), "shown": len(rows), "subfolders": subfolders, "saves": rows}


def save_at_row(folder_name, row):
	listed = list_saves(folder_name)
	if not 0 <= row < listed["count"]:
		raise SASPilotError("%s holds %d saves, rows 0 to %d" % (listed["folder"], listed["count"], listed["count"] - 1))
	return Path(listed["folder"]) / listed["saves"][row]["name"]


def check_save_mod(path):
	# <!-- custom: Every mod names its saves "PC BC-<year>" by default, so on 2026-11-13 a Caveman2Cosmos save in the shared Saves folder was taken for an AdvCiv-SAS one, and Civ4 stopped on a dialog asking to restart into that mod, which SASPilot cannot answer.
	# So SASPilot refuses a save made for another mod before Civ4 sees it.
	# See "Loading a save" in README_SASPilot.md. (Claude code Opus 5.5) -->
	# <!-- custom: The header is read by run_autoplay.save_mod_folder, which autoplay already used for the same check, rather than a second copy (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	import run_autoplay
	if not Path(path).is_file():
		raise SASPilotError("save not found: %s" % path)
	expected = "Mods\\%s\\" % run_autoplay.MOD_FOLDER
	try:
		found = run_autoplay.save_mod_folder(path)
	except ValueError as error:
		raise SASPilotError(str(error))
	if found.lower() != expected.lower():
		raise SASPilotError("%s was saved with %s, not %s; Civ4 would ask to restart into that mod" % (path, found or "no mod", expected))


def settings_check():
	# <!-- custom: The user suggested a greeting that lists the recommended settings for agent runs with their values, warning of those not set (2026-11-14): with the Dawn of Man screen or a tech splash on, a game waits on a Continue button SASPilot does not press, and with SASGameRecord off a game leaves no record to review.
	# The development values come from toggle_dev_diagnostics.py, so the two cannot drift apart.
	# They are read from the working tree, which may differ from the committed values players get.
	# Returns one row per setting: file, name, current, recommended, ok. (Claude code Opus 5.5) -->
	# <!-- custom: Imported through _import_toggle, shared with console_on, so its folder goes on sys.path once (2026-11-27). (Claude code Opus 5.5) -->
	toggle_dev_diagnostics = _import_toggle()
	# <!-- custom: The settings agent runs want besides the toggle's list moved to define_values.py as AGENT_RUN_VALUES on 2026-11-19, so each switched value has one home. (Claude code Opus 5.5) -->
	from define_values import AGENT_RUN_VALUES
	# <!-- custom: Settings only Python reads moved to SASSessionTunables.py on main (KI#128.11), so each is read from the file holding it through the toggle's own reader; reading the XML alone reported the seven informing screens' switches as unset, as Codex's review (GPT-6.2-Sol) of the 2026-11-27 merge reproduced. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	texts = toggle_dev_diagnostics.read_texts()
	wanted = dict([(name, dev) for (name, (shipped, dev)) in toggle_dev_diagnostics.DEV_DIAGNOSTICS.items()])
	wanted.update(AGENT_RUN_VALUES)
	rows = []
	for name, value in sorted(wanted.items()):
		try:
			current = str(toggle_dev_diagnostics.get_value(texts, name))
		except SystemExit:
			current = None
		holder = "SASSessionTunables.py" if name in toggle_dev_diagnostics.SESSION_TUNABLE_NAMES else "GlobalDefines_advciv_sas.xml"
		rows.append({"file": holder, "name": name, "current": current, "recommended": str(value), "ok": current == str(value)})
	# <!-- custom: CivilizationIV.ini settings too (the user, 2026-11-14): LoggingEnabled for PythonErr.log and the other Civ4 logs, GenerateCrashDumps for a dump to debug a crash with, FullScreen 0 so screenshots and window layouts work, HidePythonExceptions 0 so a Python error shows.
	# Keys are matched without regard to case, as the file writes them in lower case. (Claude code Opus 5.5) -->
	ini_path = MAILBOX_ROOT.parent / "CivilizationIV.ini"
	ini = {}
	if ini_path.is_file():
		for line in ini_path.read_text(encoding="latin-1").splitlines():
			if "=" in line and not line.lstrip().startswith(";"):
				key, value = line.split("=", 1)
				ini[key.strip().lower()] = value.strip()
	for key, value in (("LoggingEnabled", "1"), ("GenerateCrashDumps", "1"), ("FullScreen", "0"), ("HidePythonExceptions", "0")):
		current = ini.get(key.lower())
		rows.append({"file": "CivilizationIV.ini", "name": key, "current": current, "recommended": value, "ok": current == value})
	# <!-- custom: MaxAutoSaves as a minimum: Civ4 kept only its newest 5 autosaves, so the user could not reload turns 0 to 64 to review the first try-to-win playtest (Darius, 2026-12-05); at an autosave every 4 turns, 100 keep about 400 turns, and more is fine too. (Claude code Opus 5.5) -->
	current = ini.get("maxautosaves")
	rows.append({"file": "CivilizationIV.ini", "name": "MaxAutoSaves", "current": current, "recommended": "100 or more", "ok": current is not None and current.isdigit() and int(current) >= 100})
	return rows


def print_settings_check():
	rows = settings_check()
	unset = [row for row in rows if not row["ok"]]
	print("SASPilot: %d recommended settings checked, %d not set (values from the working tree; committed values may differ, as players get the shipped ones):" % (len(rows), len(unset)), file=sys.stderr)
	for row in rows:
		print("  %-4s %s %s = %s (recommended %s)" % (row["ok"] and "ok" or "WARN", row["file"], row["name"], row["current"], row["recommended"]), file=sys.stderr)
	if unset:
		print("  'python LLM_Helpers/diagnostics/toggle_dev_diagnostics.py on' sets the GlobalDefines ones; edit with Civ4 closed.", file=sys.stderr)
	# <!-- custom: Missing libraries and programs are named with how to install each, as some only made a tool slower or skip a check (the user's idea, 2026-12-04). (Claude code Opus 5.5) -->
	import prerequisites
	for row in prerequisites.missing(saspilot_only=True):
		print("  WARN %s is not installed, for %s: %s" % (row["name"], row["use"], row["install"]), file=sys.stderr)


# <!-- custom: The map of Civ4's screens outside a game, which desktop_windows.py's named points read too: each screen, its controls, where each leads. (Claude code Opus 5.5) -->
UI_MAP = Path(__file__).resolve().parents[1] / "LLM_Helpers" / "game_runs" / "ui_maps" / "civ4_ui_map.json"


def _menu_state_path(pid):
	# <!-- custom: The screen 'menugo' last moved to, beside the client's mailbox, as the EXE tells no one which of its menu screens shows. (Claude code Opus 5.5) -->
	return MAILBOX_ROOT / str(pid) / "menu_screen.json"


# <!-- custom: Each EXE build's main-menu screens by the vtable of the setup screen object the EXE shows, and where it keeps that object and the Simple Game's option page; see read_menu_screen.
# It ships beside the UI map, as the client needs it to run; how its addresses were found stays in the export-ignored EXE guide (exe_internals_placement.py).
# A client without it infers the screen from the map's links, as before. (Claude code Opus 5.5) -->
MENU_SCREENS = UI_MAP.parent / "civ4_menu_screens.json"


# <!-- custom: timeout added, which caps the ping for the Python screens that the read makes since 2026-12-02, so it cannot outlast the caller's own (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def read_menu_screen(pid, timeout=None):
	# <!-- custom: The main-menu screen the EXE really shows, read from its memory, or None for an EXE or a screen the table does not know.
	# Before (2026-12-01), menugo could only infer the screen from the map's links, as the EXE tells Python and the DLL nothing: Fractal, which has no option, skipped the option step while menugo reported it, and a map with several option screens desynced the record (2026-12-02).
	# The EXE keeps the current setup screen object in one global, and each screen class has its own vtable, its object's first 4 bytes; walking every screen on GOG and Steam recorded them in civ4_menu_screens.json.
	# The build is the one whose table names the vtable found, so no EXE path or version check is needed; the read changes nothing in the game. (Claude code Opus 5.5) -->
	import struct
	import desktop_windows
	if not MENU_SCREENS.is_file():
		return None
	data = json.loads(MENU_SCREENS.read_text(encoding="utf-8"))
	for build, info in sorted(data["builds"].items()):
		raw = desktop_windows.read_process_memory(pid, int(info["screenGlobal"], 16), 4)
		screen_object = struct.unpack("<I", raw)[0] if raw else 0
		raw = desktop_windows.read_process_memory(pid, screen_object, 4) if screen_object else None
		if raw is None:
			continue
		vtable = "0x%08X" % struct.unpack("<I", raw)[0]
		if vtable not in info["vtables"]:
			continue
		raw = desktop_windows.read_process_memory(pid, int(info["optionPage"], 16), 4)
		read = {"build": build, "vtable": vtable, "object": screen_object, "candidates": info["vtables"][vtable], "optionPage": struct.unpack("<i", raw)[0] if raw else None, "pythonScreen": None}
		# <!-- custom: A Python screen drawn over an EXE screen keeps its object, so the Hall of Fame, the Replay screen and the Sevopedia read as the main menu; 'ping' names the Python screens open, and the topmost one over this screen is the one shown.
		# Before, they shared the main menu's value in the table, so the walk left the Replay screen open over the Hall of Fame while the read said main menu, and the next click went nowhere (2026-12-02). (Claude code Opus 5.5) -->
		overlays = [overlay for overlay in data.get("pythonScreens", []) if overlay["over"] in read["candidates"]]
		if overlays:
			# <!-- custom: An unanswered ping, or a game-side SASPilot from before pythonScreens, leaves the Python screens unknown: the read then lists them beside the EXE's screen, so it counts as shared rather than a sure main menu, and a click is checked as on any shared value (Codex's review).
			# The ping waits 5 s at most, or the caller's timeout if shorter (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			try:
				open_screens = call(pid, "ping", {}, min(5.0, timeout or 5.0)).get("pythonScreens")
			except SASPilotError:
				open_screens = None
			if open_screens is None:
				read["candidates"] = read["candidates"] + [overlay["screen"] for overlay in overlays]
				read["pythonScreen"] = "unknown"
			else:
				shown = [overlay["screen"] for overlay in overlays if overlay["enum"] in open_screens]
				if shown:
					read["candidates"] = shown[:1]
					read["pythonScreen"] = shown[0]
		return read
	return None


def _screen_from_read(read, *preferred):
	# <!-- custom: One screen from a read and how it is known: "read" when its vtable names one screen only; "readShared" when the vtable is shared (Options and About This Build over Advanced, Steam's Hot Seat and Play by Email), the first preferred screen among its names then picking one, else its first name.
	# Before, every read counted as "read", so a control's own screen could pass the check before its click on a shared vtable, such as options.exit while Advanced showed (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	candidates = read["candidates"]
	if len(candidates) == 1:
		return candidates[0], "read"
	for name in preferred:
		if name in candidates:
			return name, "readShared"
	return candidates[0], "readShared"


def _table_screens(build):
	# <!-- custom: Every screen the table names for a build; a screen it does not name, such as Credits or the scenario steps, keeps the map's inference, as its vtable was never recorded. (Claude code Opus 5.5) -->
	data = json.loads(MENU_SCREENS.read_text(encoding="utf-8"))
	names = set(name for names in data["builds"][build]["vtables"].values() for name in names)
	# <!-- custom: A Python screen counts once the screen it opens over is tabled, as 'ping' then tells it apart. (Claude code Opus 5.5) -->
	return names | set(overlay["screen"] for overlay in data.get("pythonScreens", []) if overlay["over"] in names)


def _menu_moved(before, after):
	# <!-- custom: Whether the menu left the screen read before a click: a new screen object, another class, or another Simple Game option page.
	# The object alone could mislead if the EXE freed the old screen and built the next one at the same address; with the option page beside it, a reused address on the next option still counts as a step (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: The Python screen shown counts too, as opening or closing one leaves the EXE's object alone.
	# An unknown Python screen, from a probe that did not answer, is no evidence of a move either way (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	python_moved = after is not None and "unknown" not in (after["pythonScreen"], before["pythonScreen"]) and after["pythonScreen"] != before["pythonScreen"]
	return after is not None and (after["object"] != before["object"] or after["vtable"] != before["vtable"] or after["optionPage"] != before["optionPage"] or python_moved)


def _menu_screens(ui):
	# <!-- custom: The screens the map's "to" links reach from main_menu, the menu's own; the others in the map are in-game screens. (Claude code Opus 5.5) -->
	seen = set()
	todo = ["main_menu"]
	while todo:
		name = todo.pop()
		if name in seen or name not in ui["screens"]:
			continue
		seen.add(name)
		todo.extend(control["to"] for control in ui["screens"][name].get("controls", {}).values() if control.get("to"))
		# <!-- custom: alsoTo names the screens a control leads to instead, depending on what was chosen, such as a multiplayer scenario list's OK, which opens a Civilization step for a scenario that fixes its civilizations; they are menu screens, but no route goes through them (2026-12-02). (Claude code Opus 5.5) -->
		todo.extend(screen for control in ui["screens"][name].get("controls", {}).values() for screen in control.get("alsoTo", []))
	return seen


def _menu_nested(ui, name, seen):
	# <!-- custom: A screen as a nested tree, each control under it and the screen it opens under that, so the whole menu reads top-down from main_menu (the user, 2026-12-01); a screen already shown higher up is named, not repeated, as Go Back leads up again. (Claude code Opus 5.5) -->
	seen = seen | set([name])
	controls = {}
	for control_name, control in sorted(ui["screens"][name].get("controls", {}).items()):
		node = {}
		if control.get("note"):
			node["note"] = control["note"]
		destination = control.get("to")
		if destination:
			if destination in seen or destination not in ui["screens"]:
				node["to"] = destination
			else:
				node["opens"] = {destination: _menu_nested(ui, destination, seen)}
		controls[control_name] = node
	return controls


def _menu_route(ui, start, goal):
	# <!-- custom: The controls to click from start to goal, shortest first, through the map's links; None when the map has no way. (Claude code Opus 5.5) -->
	paths = {start: []}
	queue = [start]
	while queue:
		name = queue.pop(0)
		if name == goal:
			return paths[name]
		for control_name, control in sorted(ui["screens"].get(name, {}).get("controls", {}).items()):
			destination = control.get("to")
			# <!-- custom: A control that may start a game ("starts": "maybe") is no step of a route: Custom Scenario's Civilization OK leads to the scenario's Custom Game, or starts Battle at once, so a walk toward a setup screen could have launched a game (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if control.get("starts") == "maybe":
				continue
			if destination and destination not in paths and destination in ui["screens"]:
				paths[destination] = paths[name] + ["%s.%s" % (name, control_name)]
				queue.append(destination)
	return None


def menu_walk(pid, goal, timeout):
	# <!-- custom: 'menugo to=SCREEN' clicks the whole way there from the screen last reached, one checked 'menugo' step at a time, so an agent names where to go rather than each click (the user's idea, 2026-12-01); it stops at the first step that fails. (Claude code Opus 5.5) -->
	ui = json.loads(UI_MAP.read_text(encoding="utf-8"))
	if goal not in _menu_screens(ui):
		raise SASPilotError("no main-menu screen %r in civ4_ui_map.json" % goal)
	# <!-- custom: Where the EXE's screen can be read, the way is planned again from the screen really reached after each step, up to 64 steps: a map with several option screens repeats their OK until the step after them shows, and one with none skips them, without counting its options; before, the route assumed one option screen (2026-12-02). (Claude code Opus 5.5) -->
	# <!-- custom: A game's setup screen stays in the EXE's memory until its client is back at the main menu: right after 'menu', this read Custom Game and reported an arrival without a click (2026-12-03). (Claude code Opus 5.5) -->
	if not _at_main_menu(pid):
		raise SASPilotError("the client is not at the main menu; 'menu' leaves the game")
	read = read_menu_screen(pid)
	if read is not None:
		record = json.loads(_menu_state_path(pid).read_text(encoding="utf-8")).get("screen") if _menu_state_path(pid).is_file() else None
		start, start_is = _screen_from_read(read, record)
		_menu_state_path(pid).write_text(json.dumps({"screen": start}), encoding="utf-8")
		steps = []
		result = {"from": start, "to": goal, "steps": steps, "screen": start, "screenIs": start_is}
		current = start
		# <!-- custom: A screen reached again later in the same walk, not by repeating its own control as an option screen's OK does, means the route went round: a LAN scenario list's OK can open a Civilization step, whose OK no route knows, so the replanner went back to the lobby and reopened the list (Codex's review, 2026-12-02).
		# The walk stops there and names the screen, rather than circling until 64 steps. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		visited = [start]
		while current != goal:
			if len(steps) >= 64:
				raise SASPilotError("no arrival at %s after 64 steps; the last screen read was %s" % (goal, current))
			route = _menu_route(ui, current, goal)
			if route is None:
				raise SASPilotError("civ4_ui_map.json has no way from %s to %s" % (current, goal))
			# <!-- custom: A route back through a screen this walk already left would go round, so the walk stops before clicking and names the screen the map knows no way on from (first found after the guard below took three steps, 2026-12-02). (Claude code Opus 5.5) -->
			planned = [ui["screens"][part.split(".", 1)[0]]["controls"][part.split(".", 1)[1]].get("to") for part in route]
			if any(screen in visited[:-1] for screen in planned):
				raise SASPilotError("%s reached %s, from which civ4_ui_map.json knows no way on to %s but back through %s; the next step is the caller's: 'menutree screen=%s'" % (steps[-1] if steps else "the walk", current, goal, ", ".join(screen for screen in planned if screen in visited[:-1]), current))
			step = menu_go(pid, route[0], timeout)
			steps.append(route[0])
			result.update(dict((key, value) for key, value in step.items() if key != "clicked"))
			if not step.get("inMainMenu"):
				break
			current = step.get("screen")
			if current in visited and current != visited[-1]:
				raise SASPilotError("the way to %s went round to %s again, after %s; the map knows no way on from a screen on it, so the next step is the caller's: 'menutree screen=%s'" % (goal, current, ", ".join(steps), visited[-1]))
			visited.append(current)
		return result
	if not _menu_state_path(pid).is_file():
		raise SASPilotError("the screen shown is not known; 'menutree at=SCREEN' records it")
	start = json.loads(_menu_state_path(pid).read_text(encoding="utf-8")).get("screen")
	route = _menu_route(ui, start, goal)
	if route is None:
		raise SASPilotError("civ4_ui_map.json has no way from %s to %s" % (start, goal))
	steps = []
	result = {"from": start, "to": goal, "steps": steps}
	for name in route:
		step = menu_go(pid, name, timeout)
		steps.append(name)
		result.update(dict((key, value) for key, value in step.items() if key != "clicked"))
	return result


def menu_tree(pid, screen=None, at=None):
	# <!-- custom: The menu as a tree an agent can browse like a command line (the user, 2026-12-01): without screen=, every screen with its controls; with it, that screen's controls with where each leads and its note.
	# current is the screen 'menugo' last moved to, which is inferred from the map's links, not read from the game. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	ui = json.loads(UI_MAP.read_text(encoding="utf-8"))
	# <!-- custom: at= records the screen after a person moved through the menu by hand, which 'menugo' cannot see; the record is otherwise only what menugo inferred (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if at is not None:
		if at not in _menu_screens(ui):
			raise SASPilotError("no main-menu screen %r in civ4_ui_map.json" % at)
		_menu_state_path(pid).write_text(json.dumps({"screen": at}), encoding="utf-8")
	current = None
	if pid is not None and _menu_state_path(pid).is_file():
		current = json.loads(_menu_state_path(pid).read_text(encoding="utf-8")).get("screen")
	# <!-- custom: Read from the EXE where its table is known, which a manual step cannot mislead; at= still sets the record, which then picks among screens sharing a vtable. (Claude code Opus 5.5) -->
	current_is = "inferred"
	read = read_menu_screen(pid) if pid is not None else None
	if read is not None:
		current, current_is = _screen_from_read(read, current)
	if screen is None:
		return {"current": current, "currentIs": current_is, "tree": _menu_nested(ui, "main_menu", set())}
	entry = ui["screens"].get(screen)
	if entry is None or screen not in _menu_screens(ui):
		raise SASPilotError("no main-menu screen %r in civ4_ui_map.json; screens: %s" % (screen, ", ".join(sorted(_menu_screens(ui)))))
	controls = dict((name, dict((key, control[key]) for key in ("to", "note") if key in control)) for name, control in entry.get("controls", {}).items())
	return {"current": current, "currentIs": current_is, "screen": screen, "reach": entry.get("reach"), "controls": controls}


def _option_shown(pid, page, timeout):
	# <!-- custom: The map option a Simple Game option screen asks, with its choices and the one chosen, from 'setup': screen N asks the map script's option N, as the hidden options are the last ones (Highlands hides its last two of five).
	# Added so an agent sees what each option screen asks before choosing, where before it got only the screen's number (the user, 2026-12-02); 'setup mapoption=N value=' sets the choice without a click. (Claude code Opus 5.5) -->
	if page is None or page < 0:
		return None
	options = call(pid, "setup", {"part": "world"}, timeout).get("mapScriptOptions") or []
	return options[page] if page < len(options) else None


def menu_go(pid, name, timeout):
	# <!-- custom: Clicks a menu control by its SCREEN.CONTROL name, then checks through SASPilot what it can, so the agent needs no separate ping (the user's idea, 2026-12-01): still at the menu or a game started, and for Custom Game its whole setup.
	# A click proves only that input was sent, and the EXE does not say which menu screen shows, so the screen reached is reported as inferred from the map's link (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	import desktop_windows
	# <!-- custom: The caller's timeout holds for every step; without one, a click waits 60 s and a game's start 600 s, as a Huge map takes minutes (Codex's review: a fixed max(timeout, 600) overrode a short one). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	start_timeout = timeout or 600.0
	timeout = timeout or 60.0
	ui = json.loads(UI_MAP.read_text(encoding="utf-8"))
	if "." not in name:
		raise SASPilotError("menugo takes SCREEN.CONTROL, such as main_menu.single_player; 'menutree' lists them")
	screen_name, control_name = name.split(".", 1)
	# <!-- custom: Only the menu's own screens, those the map's links reach from main_menu, and only while SASPilot says the menu shows: the map also holds in-game screens, whose clicks would act in a game (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if screen_name not in _menu_screens(ui):
		raise SASPilotError("%s is not a main-menu screen; menugo clicks only those 'menutree' lists" % screen_name)
	if not call(pid, "ping", {}, timeout).get("inMainMenu"):
		if _menu_state_path(pid).is_file():
			_menu_state_path(pid).unlink()
		raise SASPilotError("Civ4 %d is not at the main menu" % pid)
	control = ui["screens"].get(screen_name, {}).get("controls", {}).get(control_name)
	if control is None:
		raise SASPilotError("no control %r in civ4_ui_map.json; 'menutree screen=%s' lists that screen's" % (name, screen_name))
	# <!-- custom: A control of another screen than the one last reached is refused, as its point would land on whatever this screen has there; after a manual step, or with no record, menutree's current is null and any screen goes. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	current = None
	if _menu_state_path(pid).is_file():
		current = json.loads(_menu_state_path(pid).read_text(encoding="utf-8")).get("screen")
	# <!-- custom: The screen read from the EXE wins over the record where the table knows the EXE, so a manual step or a skipped step no longer misleads the check. (Claude code Opus 5.5) -->
	# <!-- custom: On a shared vtable the record menugo kept picks the screen first, and the requested screen only without one, as after a manual step; the reply then says "readShared" (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	read_before = read_menu_screen(pid, timeout)
	# <!-- custom: No click while the Python screens over this screen are unknown: every one of them is then a candidate, so a click toward one could not be told from staying, and menugo would record a screen it never saw open (Codex's review).
	# 'menuscreen' still reads it. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if read_before is not None and read_before["pythonScreen"] == "unknown":
		raise SASPilotError("SASPilot could not tell which Python screen shows over %s, as its ping did not answer or the game's SASPilot predates pythonScreens; 'menuscreen' reads it again" % read_before["candidates"][0])
	# <!-- custom: A control whose point holds on some builds only, as the Multiplayer menu's lower entries, mapped on GOG's five where Steam shows four, names those builds; on another, or an EXE the table does not know, it is refused rather than clicking the entry above, which on Steam shares Hot Seat's screen class and so would pass the read (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if control.get("builds") and (read_before is None or read_before["build"] not in control["builds"]):
		raise SASPilotError("%s is mapped for the %s EXE only, and this one is %s; its point there leads elsewhere" % (name, " and ".join(control["builds"]), read_before and read_before["build"] or "not in civ4_menu_screens.json"))
	if read_before is not None:
		current = _screen_from_read(read_before, current, screen_name)[0]
	if current is not None and current != screen_name:
		raise SASPilotError("the menu %s %s, not %s; 'menutree screen=%s' lists its controls" % ("shows" if read_before is not None else "was last left on", current, screen_name, current))
	# <!-- custom: A control the map gives a key, Esc for a Go Back or Enter for an OK, is pressed with that key, posted as clicks are: the key needs no point measured at one window size, so it holds at any resolution, and goes through the EXE's own key handling.
	# SASPilotMenuAudit.py --keys checked each such key against where the map says its control leads, 38 on GOG on 2026-12-02 and 16 more once the multiplayer menus' further screens were mapped, used on the 35 whose screens have no text box or chat; Credits ignored Esc and the Replay screen's Esc closed the Hall of Fame too, so those keep their clicks. (Claude code Opus 5.5) -->
	# <!-- custom: Without a screen read before, a key's effect could not be checked, so the click is used there (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	use_key = bool(control.get("key")) and read_before is not None
	if use_key:
		x = y = None
	else:
		try:
			x, y = desktop_windows.named_point(pid, name)
		except SystemExit as error:
			raise SASPilotError(str(error))
	# <!-- custom: A choice on a setup screen is checked by the setup it wrote: Custom Game's and the Simple Game's clicks both write the DLL's setup data at once (2026-12-01), so the reply lists each value the click changed, where before it said only that a click was sent. (Claude code Opus 5.5) -->
	setup_before = None
	if control.get("starts") != "game" and not control.get("to") and _setup_screen(screen_name):
		setup_before = _setup_flat(call(pid, "setup", {}, timeout))
	# <!-- custom: Forgotten before the click and written again only once the check after it passes, so a client that stops answering leaves no stale screen behind (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	_menu_state_path(pid).unlink(missing_ok=True)
	# <!-- custom: Posted to the window, moving neither the user's pointer nor the foreground: a real click refused twice while the user moved the mouse (2026-12-01), and would take the pointer from someone working beside the game. (Claude code Opus 5.5) -->
	pressed = "click"
	try:
		if use_key:
			desktop_windows.post_key(pid, control["key"])
			pressed = "key"
			# <!-- custom: A key reaches whatever has Civ4's keyboard: after 'menutype' had typed into the LAN lobby, the Staging Room's Esc went to its chat box and the room stayed (2026-12-02), where in the audit's run, with nothing typed, the same Esc went back.
			# The first fix clicked after a key that left the screen unchanged for 2 s, but Codex's review found a late key could then act too and take a second step; so the map gives no key to a screen with a text box or a chat, where the keyboard may be elsewhere, and a key that does not move the screen stops the step as unconfirmed rather than clicking. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			key_deadline = time.monotonic() + 5.0
			read_key = read_menu_screen(pid, timeout)
			while read_key is not None and read_key["pythonScreen"] != "unknown" and not _menu_moved(read_before, read_key) and time.monotonic() < key_deadline:
				time.sleep(0.25)
				read_key = read_menu_screen(pid, timeout)
			if read_key is None or read_key["pythonScreen"] == "unknown" or not _menu_moved(read_before, read_key):
				raise SASPilotError("%s's key %s was not seen to take within 5 s, so whether it did is unknown and nothing more was sent; 'menuscreen' reads the screen" % (name, control["key"]))
		else:
			desktop_windows.post_click(pid, x, y)
	except RuntimeError as error:
		raise SASPilotError("%s; 'menutree at=SCREEN' records the screen once known again" % error)
	# <!-- custom: A control that starts a game (the map's starts) waits for its first active turn, as 'menuload' does for a save, and marks the new game in the command log, so the agent's next command finds the game ready; before, menugo left such controls to the agent. (Claude code Opus 5.5) -->
	if control.get("starts") == "game":
		state = wait_for_turn(pid, start_timeout)
		state["clicked"] = name
		log_game_marker(pid, "new", name, state)
		return state
	# <!-- custom: A control that may start a game ("starts": "maybe") is watched for up to 10 s: once the menu is left, it waits for the first turn as a start control does; once the EXE's screen moves, it goes on as a step (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if control.get("starts") == "maybe":
		deadline = time.monotonic() + 10.0
		while time.monotonic() < deadline:
			time.sleep(0.5)
			if not call(pid, "ping", {}, timeout).get("inMainMenu"):
				state = wait_for_turn(pid, start_timeout)
				state["clicked"] = name
				log_game_marker(pid, "new", name, state)
				return state
			if read_before is not None and _menu_moved(read_before, read_menu_screen(pid, timeout)):
				break
	time.sleep(1.5)
	state = call(pid, "ping", {}, timeout)
	# <!-- custom: A game that starts after the watch above ends is caught here too, so it still gets its first turn and new-game marker (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if control.get("starts") == "maybe" and not state.get("inMainMenu"):
		state = wait_for_turn(pid, start_timeout)
		state["clicked"] = name
		log_game_marker(pid, "new", name, state)
		return state
	result = {"clicked": name, "pressed": pressed, "inMainMenu": state.get("inMainMenu"), "inGame": state.get("inGame")}
	destination = control.get("to")
	# <!-- custom: A control with only alsoTo, such as LAN's Load Game OK, leads to that screen too when it leads anywhere, so its arrival is checked as for "to" (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if not destination and len(control.get("alsoTo", [])) == 1:
		destination = control["alsoTo"][0]
	# <!-- custom: A control leading on is checked by reading the EXE's screen object until it is replaced, up to 5 s more: an option screen's OK builds a new object of the same class for the next option, so the object, not the vtable, shows the step was taken. (Claude code Opus 5.5) -->
	read_after = read_menu_screen(pid, timeout) if state.get("inMainMenu") else None
	tabled = _table_screens(read_before["build"]) if read_before is not None else set()
	# <!-- custom: A destination sharing the screen's vtable, such as Options over Advanced, keeps the same object, so only a destination of another class is waited for. (Claude code Opus 5.5) -->
	expect_move = read_before is not None and destination in tabled and destination not in read_before["candidates"]
	if expect_move:
		deadline = time.monotonic() + 5.0
		while not _menu_moved(read_before, read_after) and time.monotonic() < deadline:
			time.sleep(0.25)
			read_after = read_menu_screen(pid, timeout)
	# <!-- custom: Before, an unchanged screen after the 5 s was taken as arrival, so 'menugo to=' could repeat an ignored click up to 64 times, and a screen readable before the click and not after it fell back to the map's guess; both now stop the step, as the click's effect is unknown (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if expect_move and state.get("inMainMenu"):
		# <!-- custom: A step whose arrival only the Python screens could show, onto, off or between them, stops when their probe did not answer, rather than taking the request as reached (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if read_after is not None and read_after["pythonScreen"] == "unknown" and read_after["object"] == read_before["object"]:
			raise SASPilotError("after %s SASPilot could not tell which Python screen shows, as its ping did not answer; 'menuscreen' reads it again" % name)
		if read_after is None:
			raise SASPilotError("after %s the menu's screen can no longer be read, though it could before; 'menutree at=SCREEN' records it once known" % name)
		if not _menu_moved(read_before, read_after):
			_menu_state_path(pid).write_text(json.dumps({"screen": screen_name}), encoding="utf-8")
			raise SASPilotError("%s did not take: the menu still shows %s after 5 s" % (name, screen_name))
	if read_after is not None and (not destination or destination in tabled):
		# <!-- custom: The control's alsoTo screens are preferred too: Hot Seat and Play by E-Mail share each screen class, and Play by E-Mail's scenario list OK, whose to is the Staging Room, opened the Civilization step, which then read as Hot Seat's, its first name, so the next walk found no way on (2026-12-03). (Claude code Opus 5.5) -->
		reached, reached_is = _screen_from_read(read_after, *([destination or screen_name] + list(control.get("alsoTo", []))))
		result["screen"] = reached
		result["screenIs"] = reached_is
		if reached == "simple_game_3_map_option":
			result["optionPage"] = read_after["optionPage"]
			result["option"] = _option_shown(pid, read_after["optionPage"], timeout)
		_menu_state_path(pid).write_text(json.dumps({"screen": reached}), encoding="utf-8")
		if reached == "custom_game" and destination == "custom_game":
			result["setup"] = call(pid, "setup", {}, timeout)
		if setup_before is not None:
			setup_after = _setup_flat(call(pid, "setup", {}, timeout))
			result["changed"] = dict((key, [setup_before.get(key), setup_after.get(key)]) for key in sorted(set(setup_before) | set(setup_after)) if setup_before.get(key) != setup_after.get(key))
		return result
	# <!-- custom: A control without a link, such as a map or a civilization in the Simple Game, leaves the menu on its screen, which is written back; before, its record stayed erased, so the next click went unchecked against any screen. (Claude code Opus 5.5) -->
	if state.get("inMainMenu") and not destination:
		_menu_state_path(pid).write_text(json.dumps({"screen": screen_name}), encoding="utf-8")
	if state.get("inMainMenu") and setup_before is not None:
		setup_after = _setup_flat(call(pid, "setup", {}, timeout))
		result["changed"] = dict((key, [setup_before.get(key), setup_after.get(key)]) for key in sorted(set(setup_before) | set(setup_after)) if setup_before.get(key) != setup_after.get(key))
	if state.get("inMainMenu") and destination:
		result["screen"] = destination
		result["screenIs"] = "inferred"
		_menu_state_path(pid).write_text(json.dumps({"screen": destination}), encoding="utf-8")
	if state.get("inMainMenu") and destination == "custom_game":
		result["setup"] = call(pid, "setup", {}, timeout)
	if not state.get("inMainMenu") and _menu_state_path(pid).is_file():
		_menu_state_path(pid).unlink()
	return result


def _setup_screen(screen_name):
	# <!-- custom: The menu screens whose clicks write the setup that 'setup' reads. (Claude code Opus 5.5) -->
	return screen_name == "custom_game" or screen_name.startswith("simple_game_")


def _setup_flat(value, prefix=""):
	# <!-- custom: The 'setup' reply as path: value pairs, a slot by its player and a map option by its index, so a before and an after compare field by field. (Claude code Opus 5.5) -->
	flat = {}
	if isinstance(value, dict):
		for key, item in value.items():
			flat.update(_setup_flat(item, "%s%s%s" % (prefix, "." if prefix else "", key)))
	elif isinstance(value, list) and value and all(isinstance(item, dict) for item in value):
		for position, item in enumerate(value):
			label = item.get("player", item.get("index", position))
			flat.update(_setup_flat(item, "%s[%s]" % (prefix, label)))
	else:
		flat[prefix] = value
	return flat


def menu_load(pid, save, timeout):
	# <!-- custom: Loads a save from the main menu in the same client, as a person does: walk to the Load Game dialog, type the save's name into its file name box and press OK, all posted to the window (2026-12-01).
	# Before, no save loaded from the menu in place, as exitingToMainMenu(path) does nothing there, and 'start --save' closed the client and launched the save instead.
	# <!-- custom: The save's full path is typed, so a save in any folder loads: the dialog opens on Saves/single, and the first version typed the bare name and refused a save elsewhere, as the UI map noted that typing a path did not work.
	# On 2026-12-03 a full path did work: an autosave in Saves\single\auto loaded at its turn 403, and a copy of a Huge Highlands save in the agent's scratch folder, outside My Games, loaded as Highlands at turn 0. The folder tree is not clicked, as it lists all of My Games and opened scrolled differently twice in a row. (Claude code Opus 5.5) -->
	import desktop_windows
	check_save_mod(save)
	walked = menu_walk(pid, "load_dialog", timeout)
	# <!-- custom: Checked again here, as a walk already at the dialog takes no step and so none of menugo's checks: the menu must show, the points come through named_point's window-size check, and the screen record is dropped before the first input, as the dialog leaves once OK loads (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	state = call(pid, "ping", {}, timeout)
	if not state.get("inMainMenu"):
		_menu_state_path(pid).unlink(missing_ok=True)
		raise SASPilotError("Civ4 %d is not at the main menu" % pid)
	before = state.get("loads")
	try:
		filename = desktop_windows.named_point(pid, "load_dialog.filename")
		ok = desktop_windows.named_point(pid, "load_dialog.ok")
	except SystemExit as error:
		raise SASPilotError(str(error))
	_menu_state_path(pid).unlink(missing_ok=True)
	try:
		desktop_windows.post_click(pid, *filename)
		time.sleep(0.3)
		# <!-- custom: The box keeps what it held, such as the name a clicked file row put there, and the typed path was added after it: on 2026-12-03 a row clicked by hand before menuload left "JULIUS_..._START.Civ" before the autosave's path, and the game answered "The specified file does not exist" (the user spotted it).
		# So the box is cleared first, End then more Backspaces than a Windows path holds, posted with a short pause as they queue in order. (Claude code Opus 5.5) -->
		desktop_windows.post_key(pid, "end")
		desktop_windows.post_key(pid, "backspace", count=400, pause=0.002)
		desktop_windows.post_type(pid, str(save), pause=0.001)
		time.sleep(0.3)
		desktop_windows.post_click(pid, *ok)
	except RuntimeError as error:
		raise SASPilotError(str(error))
	state = wait_for_turn(pid, timeout, after_loads=before)
	state["menuSteps"] = walked["steps"]
	# <!-- custom: The file loaded, as 'menuload folder= row=' picks it by its rank when it runs, which an autosave written since 'saves' can shift (Codex's review, 2026-12-03). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	state["save"] = str(save)
	log_game_marker(pid, "load", str(save), state)
	return state


def menu_type(pid, name, text, timeout):
	# <!-- custom: Types into a menu text field by its SCREEN.CONTROL name, such as lan_lobby.name or direct_ip.network_address: walks there, clicks the field, clears it and posts the text as characters, all posted to the window as menuload does for the file name, so neither the pointer nor the keyboard moves.
	# Added on 2026-12-02 for the text fields SASPilotMenuAudit.py listed as gaps; only controls the map marks "field" are taken, as typed characters land wherever Civ4 gave the keyboard. (Claude code Opus 5.5) -->
	import desktop_windows
	ui = json.loads(UI_MAP.read_text(encoding="utf-8"))
	if "." not in name:
		raise SASPilotError("menutype takes SCREEN.FIELD, such as lan_lobby.name")
	screen_name, control_name = name.split(".", 1)
	control = ui["screens"].get(screen_name, {}).get("controls", {}).get(control_name)
	if not control or not control.get("field"):
		fields = sorted("%s.%s" % (screen, field) for screen in _menu_screens(ui) for field, entry in ui["screens"][screen].get("controls", {}).items() if entry.get("field"))
		raise SASPilotError("%s is not a text field in civ4_ui_map.json; fields: %s" % (name, ", ".join(fields)))
	walked = menu_walk(pid, screen_name, timeout)
	if walked.get("screen") != screen_name:
		raise SASPilotError("menutype did not reach %s: %s" % (screen_name, walked.get("screen")))
	try:
		point = desktop_windows.named_point(pid, name)
	except SystemExit as error:
		raise SASPilotError(str(error))
	try:
		desktop_windows.post_click(pid, *point)
		time.sleep(0.3)
		# <!-- custom: End then Backspace up to 64 times clears what the field held, such as the profile name the lobbies fill in; a field's text was not found in memory to read back, so the reply cannot show it. (Claude code Opus 5.5) -->
		desktop_windows.post_key(pid, "end")
		desktop_windows.post_key(pid, "backspace", count=64, pause=0.002)
		desktop_windows.post_type(pid, text, pause=0.001)
	except RuntimeError as error:
		raise SASPilotError(str(error))
	# <!-- custom: A password is not echoed into the reply, only its length (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if "password" in control_name:
		return {"screen": screen_name, "field": control_name, "typedCharacters": len(text), "steps": walked.get("steps", [])}
	return {"screen": screen_name, "field": control_name, "typed": text, "steps": walked.get("steps", [])}


def _row_value(pid, reads, timeout):
	# <!-- custom: What a row click wrote into the DLL's setup, read through 'setup': a scenario list's row sets the map to the scenario's file, and a scenario Civilization row makes its slot the human's (2026-12-02). (Claude code Opus 5.5) -->
	if reads == "mapScript":
		return call(pid, "setup", {"part": "world"}, timeout).get("mapScript")
	humans = [slot for slot in call(pid, "setup", {"part": "players"}, timeout).get("slots", []) if slot.get("human")]
	return humans[0].get("civilization") if humans else None


def _row_matches(reads, value, wanted):
	if value is None:
		return False
	if reads == "mapScript":
		return wanted.lower() in (value.lower(), value.rsplit(".", 1)[0].lower())
	return value.upper() in (wanted.upper(), "CIVILIZATION_" + wanted.upper())


# <!-- custom: Scroll arrow clicks that surely take a list from any place to its top or end; each scrolls one row (2026-12-03). (Claude code Opus 5.5) -->
MENU_LIST_SCROLL_MAX = 300


def menu_pick(pid, name, wanted, timeout):
	# <!-- custom: Picks a list row by name, such as a scenario in a scenario list or a civilization in a scenario's Civilization step: walks to the screen, then clicks row after row until the setup the click wrote names the one asked for.
	# Added on 2026-12-02 for the lists SASPilotMenuAudit.py listed as gaps: a row's text is not read from the EXE, and its order follows folders and files the agent cannot see reliably, but each click writes the setup at once, as the Simple Game's choices do, so the game itself confirms the row.
	# The list stops where a click leaves the value unchanged twice, past its last row. (Claude code Opus 5.5) -->
	import desktop_windows
	ui = json.loads(UI_MAP.read_text(encoding="utf-8"))
	if "." not in name:
		raise SASPilotError("menupick takes SCREEN.LIST, such as hot_seat_scenario_list.list")
	screen_name, control_name = name.split(".", 1)
	control = ui["screens"].get(screen_name, {}).get("controls", {}).get(control_name)
	if not control or not control.get("rows"):
		lists = sorted("%s.%s" % (screen, list_name) for screen in _menu_screens(ui) for list_name, entry in ui["screens"][screen].get("controls", {}).items() if entry.get("rows"))
		raise SASPilotError("%s is not a list menupick reads in civ4_ui_map.json; lists: %s" % (name, ", ".join(lists)))
	walked = menu_walk(pid, screen_name, timeout)
	if walked.get("screen") != screen_name:
		raise SASPilotError("menupick did not reach %s: %s" % (screen_name, walked.get("screen")))
	rows = control["rows"]
	try:
		desktop_windows.named_point(pid, name)
	except SystemExit as error:
		raise SASPilotError(str(error))
	# <!-- custom: A scenario's Civilization rows write nothing to the setup until OK, where the chosen slot becomes the human's; the first try, reading the human's slot after each click, found none in single player and every slot human in Hot Seat (2026-12-02).
	# The rows list the scenario's open slots in slot order, as the screen showed Babylon, Mali, Portugal and Benin for slots 0 to 3, so the row is found from the setup and clicked once; the step after OK shows the human's slot, which 'setup' then confirms. (Claude code Opus 5.5) -->
	if rows["reads"] == "slotOrder":
		# <!-- custom: A scenario's slot marked not playable is no row, which 'setup' gives as scenarioPlayable from the scenario's own description (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		slots = [slot for slot in call(pid, "setup", {"part": "players"}, timeout).get("slots", []) if slot.get("status") != "closed" and slot.get("civilization") and slot.get("scenarioPlayable", True)]
		civilizations = [slot["civilization"] for slot in slots]
		for row, civilization in enumerate(civilizations):
			if _row_matches("humanCivilization", civilization, wanted):
				if row >= rows["count"]:
					raise SASPilotError("%s is row %d, past the %d rows shown; scrolling the list is not done" % (civilization, row, rows["count"]))
				desktop_windows.post_click(pid, rows["first"][0], rows["first"][1] + rows["step"] * row)
				return {"screen": screen_name, "picked": civilization, "row": row, "player": slots[row]["player"], "checked": False, "note": "the row is the slot's place among the open slots; after OK, 'setup part=players' shows it as the human's in single player, and as taken in a Hot Seat or Play by E-Mail Staging Room, where every slot reads as human", "steps": walked.get("steps", [])}
		raise SASPilotError("no open slot of the scenario has %r; its civilizations: %s" % (wanted, ", ".join(civilizations)))
	# <!-- custom: Every row shown is clicked and its value kept, and only then is the first matching row clicked again and read back: the first draft stopped at the first match and after two unchanged reads, which Codex's review found could report an already selected scenario at row 0 from an ignored click, and stop early on a blank or a click not yet taken (2026-12-02).
	# A row whose value repeats the row above is a blank or an ignored click, not a row of its own; a name without its extension can match two files, such as Earth1000AD in Civ4's maps and the mod's, so the reply lists the others. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: The list is first scrolled to its top, as one already scrolled, by hand or by an earlier pick on the same screen, numbered its rows from wherever it stood (2026-12-03). (Claude code Opus 5.5) -->
	if rows.get("scrollUp"):
		for _ in range(MENU_LIST_SCROLL_MAX):
			desktop_windows.post_click(pid, *rows["scrollUp"], pause=0.005)
		time.sleep(0.5)
	values = []
	raw = []
	previous = None
	for row in range(rows["count"]):
		desktop_windows.post_click(pid, rows["first"][0], rows["first"][1] + rows["step"] * row)
		time.sleep(0.4)
		value = _row_value(pid, rows["reads"], timeout)
		raw.append(value)
		values.append(value if value != previous else None)
		previous = value
	# <!-- custom: Rows past the screen: a list that fills the screen and has scrollbar arrows in the map is scrolled one row at a time, as one posted click on its down arrow scrolls one row, and its new last row clicked and read; the scan stops when a scroll brings no new value, past the list's end.
	# Added on 2026-12-03, when the list was first made longer than the screen with 26 test scenarios; posted Down keys did not move these radio rows, and a posted wheel scrolled only at first.
	# A file of the same name right after the last one shown would end the scan early, as the setup cannot tell the two apart. (Claude code Opus 5.5) -->
	offset = 0
	below_last = False
	# <!-- custom: A repeated value is not yet the end: two files of one name, side by side, read the same, so the first draft stopped there and could miss the rows after, and miscount its scrolls; it also never scrolled when the last two rows shown read alike (Codex's review, 2026-12-03).
	# So a repeat is followed by one more scroll, and only a second unchanged read ends the scan; otherwise both rows count, the repeat as a file of the same name. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if rows.get("scrollDown") and raw[-1] is not None:
		last = (rows["first"][0], rows["first"][1] + rows["step"] * (rows["count"] - 1))
		while len(raw) < 2000:
			desktop_windows.post_click(pid, *rows["scrollDown"])
			time.sleep(0.3)
			desktop_windows.post_click(pid, *last)
			time.sleep(0.4)
			value = _row_value(pid, rows["reads"], timeout)
			if value == raw[-1]:
				desktop_windows.post_click(pid, *rows["scrollDown"])
				time.sleep(0.3)
				desktop_windows.post_click(pid, *last)
				time.sleep(0.4)
				following = _row_value(pid, rows["reads"], timeout)
				if following != raw[-1]:
					offset += 2
					raw.extend([value, following])
					values.extend([value, following])
					continue
				# <!-- custom: Scrolled to its end, the list shows one more whole row below the last one clicked, as it starts with that row cut off: zz_sas_scrolltest_26, the 43rd and last, sat there and the first draft missed it. (Claude code Opus 5.5) -->
				desktop_windows.post_click(pid, last[0], last[1] + rows["step"])
				time.sleep(0.4)
				value = _row_value(pid, rows["reads"], timeout)
				if value != raw[-1]:
					raw.append(value)
					values.append(value)
					below_last = True
				break
			offset += 1
			raw.append(value)
			values.append(value)
	matches = [row for row, value in enumerate(values) if _row_matches(rows["reads"], value, wanted)]
	if not matches:
		raise SASPilotError("no row of %s names %r; the rows read: %s" % (name, wanted, ", ".join(str(value) for value in values if value is not None)))
	row = matches[0]
	# <!-- custom: The row is brought into view from the scan's last scroll: up to it when above, down when below, each arrow click one row. (Claude code Opus 5.5) -->
	if row < offset:
		for _ in range(offset - row):
			desktop_windows.post_click(pid, *rows["scrollUp"])
			time.sleep(0.2)
		offset = row
	elif below_last and row == len(raw) - 1:
		for _ in range(MENU_LIST_SCROLL_MAX):
			desktop_windows.post_click(pid, *rows["scrollDown"], pause=0.005)
		time.sleep(0.5)
		offset = row - rows["count"]
	elif row >= offset + rows["count"]:
		for _ in range(row - (rows["count"] - 1) - offset):
			desktop_windows.post_click(pid, *rows["scrollDown"])
			time.sleep(0.2)
		offset = row - (rows["count"] - 1)
	desktop_windows.post_click(pid, rows["first"][0], rows["first"][1] + rows["step"] * (row - offset))
	time.sleep(0.4)
	picked = _row_value(pid, rows["reads"], timeout)
	if picked != values[row]:
		raise SASPilotError("row %d of %s read %s when scanned but %s when clicked again" % (row, name, values[row], picked))
	result = {"screen": screen_name, "picked": picked, "row": row, "rowsRead": len(raw), "steps": walked.get("steps", [])}
	if len(matches) > 1:
		result["alsoMatched"] = [values[other] for other in matches[1:]]
	# <!-- custom: The row after the match reading the same value, with other values after it, may be a second file of the same name in another folder, which the setup cannot tell apart, rather than a blank (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if row + 1 < len(raw) and raw[row + 1] == raw[row] and any(value is not None and value != raw[row] for value in raw[row + 2:]):
		result["ambiguous"] = "the next row read the same %s, which may be another file of that name; the setup cannot tell them apart" % raw[row]
	return result


def _at_main_menu(pid):
	# <!-- custom: Whether a running client sits at the main menu, where SASPilot answers since 2026-12-01; a client that does not answer counts as not, so start's usual refusal names it. (Claude code Opus 5.5) -->
	try:
		return bool(call(pid, "ping", {}, 30.0).get("inMainMenu"))
	except SASPilotError:
		return False


def _reuse_role_fog(pid, args):
	# <!-- custom: Split from start_in_running so the main menu's reuse path (menu_load) applies --role and --fog the same way: it had loaded the save first and returned, so a client in 'all' took a '--role play --fog' request in full view (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: The client's role stays as it was locked at its launch, so a different --role, or one asked of a client locked to another, needs a new client: refused here rather than loading a save under a role the caller did not ask for. (Claude code Opus 5.5) -->
	try:
		role = call(pid, "role", {}, 60.0)
	except SASPilotError as error:
		raise SASPilotError("Civ4 %d is running but its SASPilot did not answer (%s); close it or pass --multiple" % (pid, error))
	szRole = role.get("role") or "all"
	# <!-- custom: Kept for start's fallback: a play client that dies during the load must not come back as a full-view client when the caller gave no --role or --fog (Codex's review, 2026-11-28); an unlocked play or assist role too, as a load in place would have kept it (Codex's third review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	bReusedFog = bool(call(pid, "fog", {}, 60.0).get("fog"))
	args.reused_role = szRole != "all" and szRole or None
	args.reused_fog = bReusedFog
	if args.role and role.get("locked") and args.role != szRole:
		raise SASPilotError("Civ4 %d is locked to the %s role; close it to start with --role %s" % (pid, szRole, args.role))
	# <!-- custom: Role and fog are the bridge's session state, which a load keeps, so they are set before the load and hold from the first reply on the new game; --fog is honored whatever the role, as with --role all it was skipped (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.role and not role.get("locked"):
		reply = request(pid, "role", {"set": args.role, "lock": 1}, 60.0)
		if not reply.get("ok"):
			raise SASPilotError("could not set the role: %s" % reply.get("error"))
	if args.fog:
		reply = request(pid, "fog", {"on": 1}, 60.0)
		if not reply.get("ok"):
			raise SASPilotError("could not switch fog on: %s" % reply.get("error"))
	return szRole


def start_in_running(pid, save, args):
	szRole = _reuse_role_fog(pid, args)
	state = load_game(pid, save, args.timeout)
	state["reusedClient"] = pid
	state["role"] = args.role or szRole
	state["fog"] = call(pid, "fog", {}, 60.0).get("fog")
	state["watch"] = ensure_watcher(pid, args.watch_slots, args.watch_slot)
	return state


def _switch_resolution(pid, state, args):
	if args.resolution:
		state["resolution"] = set_resolution(pid, {"size": "%dx%d" % tuple(args.resolution)}, args.timeout or 60.0)


# <!-- custom: The user's own INI keeps the last map script played, whichever the mod: after a Caveman2Cosmos game, a SAS game asked for C2C_Arboria and never started (2026-12-04).
# A name given here must exist; one taken from that INI is replaced. (Claude code Opus 5.5) -->
def check_map_script(settings, given):
	name = settings.get("Map")
	if not name:
		found = re.search(r"(?m)^Map\s*=\s*(\S+)", (civ4_paths.USER_DIR / "CivilizationIV.ini").read_text(encoding="cp1252"))
		name = found and found.group(1) or "Pangaea"
	mod = Path(__file__).resolve().parents[1]
	game = mod.parents[1]
	folders = (mod / "PrivateMaps", game / "PublicMaps", game.parent / "PublicMaps", civ4_paths.USER_DIR / "PublicMaps")
	if any((folder / (name + ".py")).is_file() for folder in folders):
		return
	if given:
		raise SASPilotError("no map script %s.py in %s" % (name, ", ".join(str(folder) for folder in folders)))
	print("SASPilot: CivilizationIV.ini names the map script %s, which this mod lacks; starting on Pangaea" % name, file=sys.stderr, flush=True)
	settings["Map"] = "Pangaea"


# <!-- custom: Compiles the mod's Python as Civ4 does before launching it, in under a second, as a syntax error otherwise stops Civ4 behind a dialog per line.
# An agent's own slip met the user that way on 2026-12-04.
# Skipped without Python 2.4 installed. (Claude code Opus 5.5) -->
PYTHON24_CHECK = """import os, sys
for root in sys.argv[1:]:
	for folder, names, files in os.walk(root):
		for name in files:
			if name.endswith('.py'):
				path = os.path.join(folder, name)
				try:
					compile(open(path, 'rU').read() + '\\n', path, 'exec')
				except SyntaxError, error:
					print '%s line %s: %s' % (path, error.lineno, error.msg)
"""


def check_mod_python():
	# <!-- custom: prerequisites holds where Python 2.4 is. (Claude code Opus 5.5) -->
	import prerequisites
	if not prerequisites.PYTHON24.is_file():
		return
	import subprocess
	repo = Path(__file__).resolve().parents[1]
	result = subprocess.run([str(prerequisites.PYTHON24), "-c", PYTHON24_CHECK, str(repo / "Assets" / "Python"), str(repo / "SASPilot" / "game")], capture_output=True, text=True, errors="replace", timeout=60)
	if result.stdout.strip():
		raise SASPilotError("not launched, as Civ4 could not load this Python:\n%s" % result.stdout.strip())


def start(args):
	print_settings_check()
	# <!-- custom: desktop_windows finds running clients and launches Civ4 detached, and run_autoplay writes the per-run INI; imported here as only start needs them. (Claude code Opus 5.5) -->
	import desktop_windows
	import run_autoplay
	settings = {}
	# <!-- custom: Testing a smaller screen by shrinking a running game's window only stretched its picture (2026-11-20), so a test resolution is set at launch, in this run's INI copy; the user's INI is not changed. (Claude code Opus 5.5) -->
	if args.resolution:
		settings["ScreenWidth"], settings["ScreenHeight"] = (str(n) for n in args.resolution)
	if args.menu and args.save:
		raise SASPilotError("--menu starts at the main menu, so it takes no --save; 'start --save PATH' then closes the menu client and launches the save, as no save loads from the menu")
	if args.menu:
		save = None
		# <!-- custom: QuickStart 0 without a save stops at the main menu, where the DLL's menu timer lets SASPilot answer (added on 2026-12-01). (Claude code Opus 5.5) -->
		settings["QuickStart"] = "0"
	elif args.save:
		save = resolve_save(args.save)
		if not save.is_file():
			raise SASPilotError("save not found: %s" % save)
		# <!-- custom: A WorldBuilder scenario is text, not a save with a mod path in its header, so check_save_mod refused one (2026-12-02); launched with /FXSLOAD, as SASSaveTransplanter does, it opens that scenario's setup steps, which picks a scenario by name where the menu's lists cannot. (Claude code Opus 5.5) -->
		if not _is_scenario(save):
			check_save_mod(save)
		settings["QuickStart"] = "0"
		settings["Map"] = "Pangaea"
	else:
		save = None
		settings["QuickStart"] = "1"
		# <!-- custom: The INI wants full type names, and Civ4 silently fell back to Standard for "--world-size Large" (Continents game, 2026-11-19, noticed only from the START save's name), so a short name gets its prefix. (Claude code Opus 5.5) -->
		# <!-- custom: Era added on 2026-11-20 for a late-era UI test, as the INI's QuickStart section takes it like start_game.py's --era, and older late-game saves no longer loaded after a save format change. (Claude code Opus 5.5) -->
		for key, value, prefix in (("Map", args.map, None), ("WorldSize", args.world_size, "WORLDSIZE_"), ("GameSpeed", args.speed, "GAMESPEED_"), ("QuickHandicap", args.handicap, "HANDICAP_"), ("Era", args.era, "ERA_")):
			if value:
				if prefix and not value.upper().startswith(prefix):
					value = prefix + value.upper()
				settings[key] = value
		if args.fixed_seeds:
			settings["SyncRandSeed"] = "1"
			settings["MapRandSeed"] = "1"
		check_map_script(settings, args.map is not None)
	running = desktop_windows.civ4_processes()
	# <!-- custom: With one client open, start --save loads the save in it, as a person loads a game from the menu: on 2026-11-28 an agent closed the client and relaunched Civ4 to go from turn 325 back to the turn-301 save, about a minute of start-up, although 'menu path=' loads in place in seconds (the user's remark). --multiple still launches. (Claude code Opus 5.5) -->
	# <!-- custom: --resolution launched too until 2026-12-03, so each screenshot run restarted Civ4, as the user kept noticing; the open client now loads the save and then switches. (Claude code Opus 5.5) -->
	# <!-- custom: Leaving a Huge late game in place has crashed Civ4 inside the EXE (KI#1084), the reason agents closed and relaunched instead; so if the client dies during the load, a fresh Civ4 loads the save as before, and the reply says what happened. See KI#1084. (Claude code Opus 5.5) -->
	# <!-- custom: A client at the main menu loads a save through its Load Game dialog (menu_load), from any folder since 2026-12-03 (was Saves/single only); one elsewhere, as CyInterface().exitingToMainMenu(path) loads only when leaving a game, closes the client and launches the save (2026-12-01). (Claude code Opus 5.5) -->
	if save is not None and not _is_scenario(save) and len(running) == 1 and not args.multiple and _at_main_menu(running[0][0]) and _menu_state_path(running[0][0]).is_file():
		szRole = _reuse_role_fog(running[0][0], args)
		state = menu_load(running[0][0], save, args.timeout or 600.0)
		state["reusedClient"] = running[0][0]
		state["role"] = args.role or szRole
		state["fog"] = call(running[0][0], "fog", {}, 60.0).get("fog")
		_switch_resolution(running[0][0], state, args)
		_start_layout(running[0][0], state, args, True)
		return state
	# <!-- custom: A WorldBuilder scenario is launched with /FXSLOAD only, so a client in a game is closed too rather than loading it in place through exitingToMainMenu, which takes saves (2026-12-02). (Claude code Opus 5.5) -->
	if save is not None and len(running) == 1 and not args.multiple and (_is_scenario(save) or _at_main_menu(running[0][0])):
		menu_pid = running[0][0]
		# <!-- custom: Its role and fog carried to the new client, as a load in place keeps them: closed first, a 'start --menu --role play' client came back as a full-view one unless --role was repeated (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		role = call(menu_pid, "role", {}, 60.0)
		szRole = role.get("role") or "all"
		if args.role and role.get("locked") and args.role != szRole:
			raise SASPilotError("Civ4 %d is locked to the %s role; close it to start with --role %s" % (menu_pid, szRole, args.role))
		if not args.role and szRole != "all":
			args.role = szRole
		args.fog = args.fog or bool(call(menu_pid, "fog", {}, 60.0).get("fog"))
		print("SASPilot: Civ4 %d cannot load this in place; closing it to launch the %s" % (menu_pid, _is_scenario(save) and "scenario" or "save"), file=sys.stderr, flush=True)
		close(menu_pid, "launch: start needs a new client for this %s" % (_is_scenario(save) and "scenario" or "save"))
		running = desktop_windows.civ4_processes()
	# <!-- custom: Never a scenario: one whose client did not close above is refused below as still running, rather than loaded in place (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if save is not None and not _is_scenario(save) and len(running) == 1 and not args.multiple:
		reused_pid = running[0][0]
		try:
			state = start_in_running(reused_pid, save, args)
			_switch_resolution(reused_pid, state, args)
			_start_layout(reused_pid, state, args, True)
			return state
		except SASPilotError as error:
			if desktop_windows.process_alive(reused_pid):
				raise
			# <!-- custom: A client that died before its role and fog were read leaves no policy to carry over, so without an explicit one the relaunch is refused rather than started with full view (Codex's fourth review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if not hasattr(args, "reused_role") and not args.role and not args.fog:
				raise SASPilotError("Civ4 %d ended before its role and fog could be read (%s); start again with --role and --fog as needed. See KI#1084." % (reused_pid, error))
			print("SASPilot: Civ4 %d ended while loading in place (%s); launching a new client. See KI#1084." % (reused_pid, error), file=sys.stderr, flush=True)
			args.role = args.role or getattr(args, "reused_role", None)
			args.fog = args.fog or getattr(args, "reused_fog", False)
			running = desktop_windows.civ4_processes()
	if running and not args.multiple:
		raise SASPilotError("Civ4 is already running (%s); close it or pass --multiple" % ", ".join(str(p) for p, _ in running))
	remove_dead_mailboxes()
	# <!-- custom: A random ID for this launch, written into the per-run INI and echoed by the game in hello.json; see the wait below. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	session = uuid.uuid4().hex
	ini_name = "SASPilot_%s_%d.ini" % (time.strftime("%Y%m%dT%H%M%S"), os.getpid())
	ini_path = desktop_windows.DEFAULT_CIV4_DIR / ini_name
	# <!-- custom: The launch role goes in the per-run INI, which the bridge applies, locked, before its first request: sent as a 'role' request after the game was ready, a second client could send 'py' or lock another role in between (Codex's review, round 33). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	saspilot_lines = ["[SASPilot]", "On = 1", "Session = %s" % session]
	if args.role:
		saspilot_lines.append("Role = %s" % args.role)
	# <!-- custom: Fog too, so it holds from the first request; the 'fog' request below stays for an older core module (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.fog:
		saspilot_lines.append("Fog = 1")
	# <!-- custom: The player's name is "SASPilot" rather than "Pilot", the tool's own name, in hovers, the scoreboard and logs alike (the user, 2026-11-21). (Claude code Opus 5.5) -->
	run_autoplay.write_request_ini(run_autoplay.USER_DIR / "CivilizationIV.ini", ini_path, None, False, "-", "SASPilot", settings, extra_lines=saspilot_lines)
	arguments = "ini=%s" % ini_name
	if save is not None:
		arguments = '/FXSLOAD="%s" %s' % (save, arguments)
	if args.multiple:
		arguments += " multiple"
	# <!-- custom: The mailbox is named by PID, which Windows recycles, so a folder left by a dead client could already hold a hello.json and end this wait before the new game had started (ChatGPT's review, 2026-11-14).
	# A first fix accepted a hello written after the launch, with two seconds of slack, which Codex's review noted could still take a recent stale file; only a hello carrying this launch's session ID counts now. (Claude code Opus 5.5 + ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	check_mod_python()
	# <!-- custom: Taken before the launch: taken once the window was up, it was later than an error met by then, which the test below so ignored (2026-12-04). (Claude code Opus 5.5) -->
	launched_at = time.monotonic()
	launched_clock = time.time()
	pid = desktop_windows.launch_detached(arguments)
	print("launched pid %d: %s" % (pid, arguments), file=sys.stderr, flush=True)
	# <!-- custom: The window is fitted and the console opened as soon as the game has a window, before the wait for its mailbox: opened after it, a start that failed there left no console, so the user, watching a --menu launch fail, saw none (2026-12-01). (Claude code Opus 5.5) -->
	windows = settle_client_windows(pid, args.watch_slots, args.watch_slot)
	deadline = time.monotonic() + args.timeout
	# <!-- custom: Civ4 empties PythonErr.log as it starts, so all of it is this launch's. (Claude code Opus 5.5) -->
	hello = MAILBOX_ROOT / str(pid) / "hello.json"
	while not _hello_session(hello) == session:
		if not desktop_windows.process_alive(pid):
			raise SASPilotError("Civ4 %d exited while starting" % pid)
		raise_failure_dialog(pid)
		if time.monotonic() > deadline:
			raise SASPilotError("no mailbox for pid %d within %g s; per-run INI left at %s" % (pid, args.timeout, ini_path))
		if not args.multiple and PYTHON_ERROR_LOG.is_file() and PYTHON_ERROR_LOG.stat().st_mtime > launched_clock:
			raise_python_errors(pid, 0, launched_at)
		time.sleep(0.5)
	if args.menu or (save is not None and _is_scenario(save)):
		reply = request(pid, "ping", {}, max(5.0, deadline - time.monotonic()))
		if not reply.get("ok"):
			raise SASPilotError("no ping at the main menu: %s" % reply.get("error"))
		# <!-- custom: Only a ping from the menu counts, as any answer was accepted before (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if not reply["result"].get("inMainMenu"):
			raise SASPilotError("Civ4 %d answered but is not at the main menu: %s" % (pid, reply["result"]))
		# <!-- custom: Where 'menugo' starts from; a recycled PID's old record is replaced.
		# A scenario starts at its first setup step, which the EXE's screen read names. (Claude code Opus 5.5) -->
		screen = "main_menu"
		# <!-- custom: Waits for a scenario setup step the read names alone: accepting any single screen would have reported the plain main menu as success, had /FXSLOAD not taken (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if not args.menu:
			read = read_menu_screen(pid)
			while not (read and len(read["candidates"]) == 1 and read["candidates"][0].startswith(("scenario_", "custom_scenario_")) and not read["candidates"][0].endswith("_list")):
				if time.monotonic() > deadline:
					raise SASPilotError("Civ4 %d did not show the scenario's setup within %g s; the last screen read was %s" % (pid, args.timeout, read and read["candidates"]))
				time.sleep(0.5)
				read = read_menu_screen(pid)
			screen = read["candidates"][0]
		_menu_state_path(pid).write_text(json.dumps({"screen": screen}), encoding="utf-8")
		state = reply["result"]
		state["screen"] = screen
	else:
		state = wait_for_turn(pid, max(5.0, deadline - time.monotonic()), errors_before=0)
	state["iniFile"] = str(ini_path)
	# <!-- custom: Fog is the game-side session's switch and starts off, so relaunching the fog-on playthrough at turn 156 silently gave full sight until a reply showed "fog": false three turns later (2026-11-13).
	# --fog switches it on before the first command. (Claude code Opus 5.5) -->
	if args.fog:
		reply = request(pid, "fog", {"on": 1}, 60.0)
		if not reply.get("ok"):
			raise SASPilotError("could not switch fog on: %s" % reply.get("error"))
		state["fog"] = True
	# <!-- custom: --role play keeps the session fair from its first command: fog on, and 'py', the WorldBuilder, fog=0 and other teams' player= refused by the bridge (the user's roles idea, 2026-11-14). (Claude code Opus 5.5) -->
	if args.role:
		# <!-- custom: Locked, as a later 'role set=all' from the same mailbox lifted it (Codex's review, round 32); the bridge has applied it from the INI by now, so this confirms it and gives an older core module the role too. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		reply = request(pid, "role", {"set": args.role, "lock": 1}, 60.0)
		if not reply.get("ok"):
			raise SASPilotError("could not set the role: %s" % reply.get("error"))
		state["role"] = args.role
		state["fog"] = True
	log_game_marker(pid, args.menu and "menu" or args.save and "load" or "new", args.save and str(resolve_save(args.save)) or None, state)
	# <!-- custom: --watch opens the command console laid out beside the new Civ4 at once, rather than a second command after it (the user, 2026-11-14); see SASPilotConsole.py --window. (Claude code Opus 5.5) -->
	# <!-- custom: On by default since the user asked that SASPilot start with its console (2026-11-14).
	# --no-watch was removed the same day: Codex started a scouting trial with it, so the user, watching, saw one console for two clients and could not follow that one. Every client now has its console, as the user asked; SAS_PILOT_CONSOLE_ON in SASSessionTunables.py replaced the SAS_PILOT_WATCH=0 environment variable on 2026-11-27 (see ensure_watcher). (Claude code Opus 5.5) -->
	# <!-- custom: Moved into settle_client_windows on 2026-12-01, shared with run_autoplay.py, whose launched clients had neither the fit nor the console beside them. (Claude code Opus 5.5) -->
	state.update(windows)
	# <!-- custom: Fitted again now that the game's own window is up: the fit above, moved before the wait for the mailbox on 2026-12-01, measured Civ4's small loading window, so a 3840 x 2160 game kept its frame, ran past the screen's bottom and lost its last 37 rows in a screenshot (2026-12-03). See KI#7. (Claude code Opus 5.5) -->
	(_x, _y, picture_width, picture_height) = desktop_windows.client_rect(desktop_windows.find_window(pid))
	fitted = fit_screen_sized(pid, picture_width, picture_height)
	if fitted is not None:
		state["borderless"] = fitted
	# <!-- custom: A second client's console opened full height in band 1 of 1 over the first one's (2026-11-15), so with --multiple and no --watch-slots every running client is laid out again, one band each. (Claude code Opus 5.5) -->
	# <!-- custom: Also with --watch-slots given: each console laid itself out while its Civ4 window was still small, and Civ4 then grew and centred itself at (957, 520), so both games sat over the middle of both consoles (the user's screenshot, 2026-12-02); laid out again here, once the window has its size. (Claude code Opus 5.5) -->
	# <!-- custom: For a single client too since 2026-12-04, whose game then lay over its console the same way (the user's screenshot). (Claude code Opus 5.5) -->
	_start_layout(pid, state, args, False)
	return state


# <!-- custom: The layout 'start' applies, shared by a fresh launch and a client reused to load the save: the reuse paths returned before it, so 'start --save --layout watch' left a reused client where it was (Codex's review).
# A reused client is laid out only for an explicit --layout, as its windows are already where the person or a previous layout put them; a fresh one, with no --layout, takes the default for its clients. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _start_layout(pid, state, args, bReused):
	import desktop_windows
	layout = args.layout
	# <!-- custom: --role play means a game a person may watch, so with two monitors and one client it takes the watch layout itself: the agent applied it by hand at each start of the first try-to-win playtest, with desktop_windows.py borderless, then 'layout preset=watch' (the user, 2026-12-05).
	# Borderless first, so a 1920 x 1080 game fills its 3840 x 2160 monitor like a normal game, each game pixel a 2 x 2 block, and the console takes the next monitor's right half; moving the agent's own app to that monitor's left half stays the agent's step. (Claude code Opus 5.5) -->
	if layout is None and not bReused and state.get("role") == "play" and not args.multiple and len(desktop_windows.monitors()) >= 2:
		layout = "watch"
	if bReused and layout is None:
		return
	# <!-- custom: Checked before the game goes borderless: an explicit --layout watch had made it borderless even with window placement off or one monitor, where the layout is not applied (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if not place_windows_on() or not state.get("watch", bReused):
		return
	if layout == "watch" and len(desktop_windows.monitors()) >= 2:
		desktop_windows.borderless(pid, True)
		state["borderless"] = True
	state["layout"] = layout_clients(wait=15.0, layout=layout)


# <!-- custom: Added on 2026-12-01 to give every launcher the same window layout: 'start' fitted the game and then opened its console beside it, while run_autoplay.py opened a console before its fresh client had a window, so neither was placed (the user noticed the unusual positions).
# Waits up to wait seconds for the game's window, as a just-launched client has none yet; then fits it, as below, and opens the console, which lays itself out beside it.
# Fitting first matters: a game started at its monitor's size goes borderless (fit_screen_sized), and the console's layout must see the window as it stays. See KI#7.
# A failure is returned in the result rather than raised, as Civ4 is already running and raising would lose the PID a caller needs to drive or close it (Codex's review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def settle_client_windows(pid, slots=None, slot=None, wait=60.0):
	import desktop_windows
	result = {}
	deadline = time.monotonic() + wait
	hwnd = desktop_windows.find_window(pid)
	while hwnd is None and time.monotonic() < deadline and desktop_windows.process_alive(pid):
		time.sleep(0.5)
		hwnd = desktop_windows.find_window(pid)
	try:
		if hwnd is None:
			raise RuntimeError("no window for Civ4 %d after %d s" % (pid, wait))
		(_x, _y, picture_width, picture_height) = desktop_windows.client_rect(hwnd)
		result["borderless"] = fit_screen_sized(pid, picture_width, picture_height)
	except (OSError, RuntimeError) as error:
		result["borderless"] = None
		result["borderlessError"] = str(error)
	# <!-- custom: The console tails the client's command log and opens only once it exists, which no request has made yet just after a launch: 'start --menu', settling the windows before its first request, got no console (2026-12-01).
	# Created empty here for every launcher. (Claude code Opus 5.5) -->
	log = log_path(pid)
	if log is not None:
		log.touch(exist_ok=True)
	result["watch"] = ensure_watcher(pid, slots, slot)
	return result


def open_watcher(pid, slots=1, slot=1, layout=None):
	# <!-- custom: layout added for SASPilotConsole's gathered and split (2026-12-02); None leaves the console's default. (Claude code Opus 5.5) -->
	import subprocess
	# <!-- custom: The launcher's status line went to stdout ahead of the reply's JSON on the first test, which would break an agent parsing the reply; said on stderr instead. (Claude code Opus 5.5) -->
	process = subprocess.Popen([sys.executable, str(Path(__file__).resolve().parent / "SASPilotConsole.py"), "--window", "--pid", str(pid), "--slots", str(slots), "--slot", str(slot)] + (layout and ["--layout", layout] or []), stdout=subprocess.DEVNULL)
	print("SASPilot: opened SASPilotConsole for client %d (launcher process %d)" % (pid, process.pid), file=sys.stderr)
	return True


def _import_toggle():
	# <!-- custom: toggle_dev_diagnostics.py from LLM_Helpers/diagnostics, its folder put on sys.path once: console_on runs on every command, and a fresh insert each time left 21 entries after 20 calls (Codex's review, 2026-11-27). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	folder = str(Path(__file__).resolve().parents[1] / "LLM_Helpers" / "diagnostics")
	if folder not in sys.path:
		sys.path.insert(0, folder)
	import toggle_dev_diagnostics
	return toggle_dev_diagnostics


def console_on():
	return _pilot_switch("SAS_PILOT_CONSOLE_ON", "the console opens")


# <!-- custom: Whether the game and its console are placed side by side by themselves; 'layout' places them either way.
# For a game meant to fill its screen, or windows arranged by hand (the user's idea, 2026-12-04). (Claude code Opus 5.5) -->
def place_windows_on():
	return _pilot_switch("SAS_PILOT_PLACE_WINDOWS_ON", "the windows are placed")


def _pilot_switch(name, fallback):
	# <!-- custom: SAS_PILOT_CONSOLE_ON through toggle_dev_diagnostics.py's own parser of SASSessionTunables.py, reading that file alone.
	# The first version read the XML too, so an unreadable GlobalDefines_advciv_sas.xml stopped even 'ping' before it was sent (Codex's review, 2026-11-27).
	# An unreadable or malformed line is reported on stderr and the console opens, as the console is what lets the user see the command at all. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	try:
		toggle = _import_toggle()
		text = (Path(__file__).resolve().parents[1] / toggle.TUNABLES_RELATIVE).read_bytes().decode("utf-8")
		return toggle.tunable_assignment(text, name)[0] == 1
	except (OSError, UnicodeDecodeError, SyntaxError, ValueError, SystemExit) as error:
		print("SASPilot: %s could not be read (%s); %s" % (name, error, fallback), file=sys.stderr)
		return True


def ensure_watcher(pid, slots=None, slot=None):
	# <!-- custom: Open the client's console, or reopen it when it has closed: on 2026-11-14 the console ended with the agent's session while Civ4 ran on, and the user could not find it.
	# The console writes its PID and creation time to <log>.watch; a missing file, a process that ended or a reused PID means it is gone.
	# One file read and one OpenProcess per command, far below a request's time.
	# Only for a client with a log, as a console waits on one. (Claude code Opus 5.5) -->
	# <!-- custom: The switch is SAS_PILOT_CONSOLE_ON in Assets/Python/SASSessionTunables.py, beside the other settings define_values.py checks, no longer the SAS_PILOT_WATCH=0 environment variable.
	# That variable, meant for automated tests, was set by hand in interactive tests on 2026-11-20 by an agent and on 2026-11-27 by Codex, eleven times past the warning printed on each command, and the user, watching, found no console.
	# A 0 in the file shows in git status and fails hands_free_defaults.py in a commit; test_saspilot_watch_default.py fails if an environment switch comes back.
	# Read on every command, as the reopening is, so an edit applies at once; the line below is said each time it is off. (Claude code Opus 5.5) -->
	if not console_on():
		print("SASPilot: SASPilotConsole is off (SAS_PILOT_CONSOLE_ON=0 in Assets/Python/SASSessionTunables.py); set 1 when the user may watch", file=sys.stderr)
		return False
	try:
		path = log_path(pid)
		if path is None or not path.exists():
			return False
		# <!-- custom: The check and the launch run under a lock on <log>.watchlock, so one caller at a time decides: Codex reproduced two callers that both found no console and both opened one (round 33), then, with an exclusive claim file, two that both took over a stale claim (round 34).
		# A caller that finds the lock held leaves the console to the one holding it; the lock goes with the process, so a call that dies frees it. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		import msvcrt
		descriptor = os.open(str(path.with_suffix(".watchlock")), os.O_RDWR | os.O_CREAT | os.O_BINARY)
		try:
			try:
				msvcrt.locking(descriptor, msvcrt.LK_NBLCK, 1)
			except OSError:
				return False
			try:
				marker = path.with_suffix(".watch")
				try:
					state = json.loads(marker.read_text(encoding="ascii"))
				except (OSError, ValueError):
					state = {}
				# <!-- custom: A {"declined": true} marker left by the removed --no-watch has no pid, so the console opens below. (Claude code Opus 5.5) -->
				# <!-- custom: A console launched in the last 30 s that has not written its PID yet; written under the lock, so the next caller sees it. (Claude code Opus 5.5) -->
				if state.get("opening") and time.time() - state["opening"] < 30:
					return False
				if state.get("pid"):
					import SASPilotConsole
					if SASPilotConsole.process_instance(state["pid"]) == state.get("instance"):
						return False
				# <!-- custom: In the band the closed console had, so two clients' consoles keep their places; 'start' gives its own. (Claude code Opus 5.5) -->
				slots = slots or state.get("slots") or 1
				slot = slot or state.get("slot") or 1
				# <!-- custom: And in its layout, gathered or split; gathered for a first console of two clients, as split, the console's default, put the second client on monitor 2 until start laid them out again (2026-12-02). (Claude code Opus 5.5) -->
				layout = state.get("layout") in ("gathered", "split", "bands") and state["layout"] or (slots == 2 and "gathered" or None)
				marker.write_text(json.dumps({"opening": time.time(), "slots": slots, "slot": slot, "layout": layout}), encoding="ascii")
				return open_watcher(pid, slots, slot, layout)
			finally:
				os.lseek(descriptor, 0, 0)
				msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
		finally:
			os.close(descriptor)
	except Exception:
		return False


def _bridge(pid, command, command_args, timeout):
	reply = request(pid, command, command_args, timeout)
	if not reply.get("ok"):
		raise SASPilotError("%s: %s" % (command, reply.get("error")))
	return reply["result"]


# <!-- custom: How long the window must keep the new size before it counts as kept: an unanswered "keep this resolution" dialog put the old size back within 23 seconds on 2026-11-28. (Claude code Opus 5.5) -->
RESOLUTION_REVERT_SECONDS = 25.0
# <!-- custom: Points of the keep dialog, from the centre of the game picture, and what each shows: its dark blue panel or its tan Yes and No bars.
# The dialog keeps its pixel size and place at any resolution (its Yes sat 63, 14 from the window's centre in 2566 x 1480 and 1926 x 1120 windows), so these hold at any size; measured on a 2566 x 1480 capture, 2026-11-28.
# First taken from the window's centre, which the title bar puts 17 px above the picture's, so a borderless window, whose centre is the picture's, would have missed them; now 17 px higher, from the picture's centre. See KI#7. (Claude code Opus 5.5) -->
RESOLUTION_DIALOG_POINTS = (
	(215, -37, "panel"),
	(180, -37, "panel"),
	(225, 15, "panel"),
	(60, 15, "panel"),
	(-80, 0, "bar"),
	(200, 0, "bar"),
	(-80, 30, "bar"),
	(200, 30, "bar"),
)


def fills_monitor(hwnd):
	# <!-- custom: Whether the game itself keeps the window on its whole monitor (SAS_BORDERLESS_WINDOW_ON), as the DLL marks it; its size then says nothing of the resolution. See KI#7.3. (Claude code Opus 5.5) -->
	import desktop_windows
	return bool(desktop_windows.USER32.GetPropW(hwnd, "SAS_BORDERLESS_WINDOW"))


def keep_dialog_shown(hwnd, game_width, game_height):
	# <!-- custom: Whether the EXE's keep dialog is up, by the colours at RESOLUTION_DIALOG_POINTS in a capture of the window: Enter must reach only that dialog, as Enter is also Civ4's End Turn key (Codex's review, 2026-11-28).
	# A panel point must be dark blue and a bar point tan; the map behind rarely gives all eight at once. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	import desktop_windows
	image = desktop_windows.print_window_image(hwnd)
	(left, top, width, height) = desktop_windows.client_rect(hwnd)
	(centre_x, centre_y) = (left + width // 2, top + height // 2)
	# <!-- custom: The dialog is stretched with the picture when the window fills its monitor, so its points are too. (Claude code Opus 5.5) -->
	(scale_x, scale_y) = (1.0, 1.0)
	if fills_monitor(hwnd):
		(scale_x, scale_y) = (float(width) / game_width, float(height) / game_height)
	for (offset_x, offset_y, kind) in RESOLUTION_DIALOG_POINTS:
		(red, green, blue) = image.getpixel((centre_x + int(offset_x * scale_x), centre_y + int(offset_y * scale_y)))[:3]
		if kind == "panel" and not (red < 90 and blue > red + 15):
			return False
		if kind == "bar" and not (140 <= red <= 230 and red > blue + 25):
			return False
	return True


def set_resolution(pid, resolution_args, timeout):
	# <!-- custom: The in-game command switches the mode, but the EXE then shows its "keep this resolution" dialog (TXT_KEY_OPTIONS_CONFIRM_RESOLUTION, a text only the EXE uses) and, with no answer, puts the old size back.
	# Seen on 2026-11-28: the window went to 2566 x 1480 and back to 1926 x 1120 within 23 seconds, while the profile stayed on 2560 x 1440.
	# The dialog is drawn inside the game window, which is the process's only window, and is no game popup, so neither 'popups' nor desktop_windows' find_button reaches it; Enter answers Yes.
	# But Enter is also the End Turn key: the first version pressed it once the window had the size, and with no dialog up, as when the size had not changed, it could end the turn (Codex's review).
	# So the client presses Enter only while keep_dialog_shown sees the dialog, then checks that it went and that the size held past the revert as the game reports it; the console lays itself out again for the new size (SASPilotConsole.follow). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: A borderless game leaving its monitor's size gets its title bar back first: from 4K to 1080p on 2026-12-03, the keep dialog's step failed and the frame, given back only after it, never came. (Claude code Opus 5.5) -->
	framed = False
	if resolution_args.get("size") is not None:
		import desktop_windows
		desktop_windows.make_dpi_aware()
		window = desktop_windows.find_window(pid)
		(left, top, right, bottom) = desktop_windows.monitor_rect(window)
		if not fills_monitor(window) and desktop_windows.is_borderless(window) and str(resolution_args["size"]).lower().replace(" ", "") != "%dx%d" % (right - left, bottom - top):
			desktop_windows.borderless(pid, False)
			framed = True
	reply = request(pid, "resolution", resolution_args, timeout)
	if not reply.get("ok"):
		# <!-- custom: A refused size leaves the game borderless as it was (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if framed:
			desktop_windows.borderless(pid, True)
		raise SASPilotError("resolution: %s" % reply.get("error"))
	result = reply["result"]
	if resolution_args.get("size") is None:
		return result
	iTurnBefore = reply.get("gameTurn")
	requested_at = time.monotonic()
	# <!-- custom: A failure after the game took the request, such as the keep dialog unseen or the old size coming back, raised with the frame still given back to a game that had been borderless, so a 4K game reverting to 4K ran past its monitor framed (Codex's review, 2026-12-03).
	# The window is now refitted to the size the game keeps. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	try:
		import desktop_windows
		(width, height) = [int(part) for part in str(resolution_args["size"]).lower().replace(" ", "").split("x")]
		# <!-- custom: An unchanged mode still gets its window fitted, with no key pressed: it returned before the fit, so a framed 4K game on a 4K monitor stayed framed (Codex's review, 2026-11-28). See KI#7. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if result.get("unchanged"):
			borderless = _fit_after_switch(pid, width, height)
			if borderless is not None:
				result["borderless"] = borderless
			return result
		hwnd = desktop_windows.find_window(pid)
		started = time.monotonic()

		def fits():
			(left, top, right, bottom) = desktop_windows.window_rect(hwnd)
			if fills_monitor(hwnd):
				return (desktop_windows.window_rect(hwnd) == desktop_windows.monitor_rect(hwnd), "%dx%d" % (right - left, bottom - top))
			# <!-- custom: The window is the game area plus its frame, such as 2566 x 1480 for 2560 x 1440, or the game area alone when borderless. (Claude code Opus 5.5) -->
			return (0 <= right - left - width <= 20 and 0 <= bottom - top - height <= 60, "%dx%d" % (right - left, bottom - top))

		(bFits, szWindow) = fits()
		while not bFits and time.monotonic() - started < 15.0:
			time.sleep(0.25)
			(bFits, szWindow) = fits()
		if not bFits:
			raise SASPilotError("the window did not take %dx%d within 15 s; it is %s" % (width, height, szWindow))
		# <!-- custom: The dialog also comes when the screen already had the size and only the profile changed, so it is looked for either way. (Claude code Opus 5.5) -->
		shown = False
		while not shown and time.monotonic() - started < 15.0:
			shown = keep_dialog_shown(hwnd, width, height)
			if not shown:
				time.sleep(0.25)
		if not shown:
			raise SASPilotError("initiated %dx%d, but the keep dialog was not seen, so no key was pressed (Enter also ends the turn); answer it in the window within about 20 s, or it puts the old size back" % (width, height))
		# <!-- custom: The window comes to the front first and the dialog is looked for again just before the key, as key() raises the window itself: checked earlier, the dialog could close in between, by a person's answer or its timer, and Enter reach the map (Codex's third review, 2026-11-28).
		# The key is then tapped in the same focus grab, with the window checked to be in front: desktop_windows.key() raised the window again and slept at least 150 ms after that last look, and Codex's fourth review sent Enter with the dialog gone in that gap (2026-11-28).
		# A person answering the dialog by hand between the last look and the tap can still let Enter reach the map, so the game turn is compared afterwards, and a changed turn is reported as an error rather than a kept size. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		previous = desktop_windows.USER32.GetForegroundWindow()
		# <!-- custom: With the title-bar click key() used when Windows refuses the focus: without it the game stayed behind and no key was sent (2026-11-28). (Claude code Opus 5.5) -->
		# <!-- custom: Up to three tries, each bringing the game to the front and looking again, as another window can take the focus meanwhile: the console, reopening for the new size, did so once and no key was sent (2026-11-28). (Claude code Opus 5.5) -->
		bPressed = False
		try:
			for _attempt in range(3):
				# <!-- custom: No click on a window without a title bar, where it would land in the game (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				desktop_windows.bring_to_front(hwnd, pid, allow_click=not desktop_windows.is_borderless(hwnd))
				if not keep_dialog_shown(hwnd, width, height):
					break
				if desktop_windows.window_pid(desktop_windows.USER32.GetForegroundWindow()) == pid:
					desktop_windows.tap(*desktop_windows.parse_key("enter"))
					bPressed = True
					# <!-- custom: The dialog can take a moment to go, or miss a key sent right after the switch: at 4K one look after 0.8 s twice found it still up (2026-12-03), and the size went back.
					# So it is watched for 3 s, and only a dialog still shown gets the next try's Enter. (Claude code Opus 5.5) -->
					pressed_at = time.monotonic()
					while keep_dialog_shown(hwnd, width, height) and time.monotonic() - pressed_at < 3.0:
						time.sleep(0.2)
					if not keep_dialog_shown(hwnd, width, height):
						break
				time.sleep(0.5)
		finally:
			desktop_windows.give_focus_back(previous, pid)
		if not bPressed:
			raise SASPilotError("the keep dialog went, or the game did not keep the front, before Enter could be pressed, so none was; read 'resolution' to see the size the game kept")
		if keep_dialog_shown(hwnd, width, height):
			raise SASPilotError("the keep dialog is still up after Enter; answer it in the window")
		time.sleep(max(0.0, RESOLUTION_REVERT_SECONDS - (time.monotonic() - started)))
		(result["kept"], result["window"]) = fits()
		after = request(pid, "resolution", {}, timeout)
		result["game"] = after["result"]["current"]
		if after.get("gameTurn") != iTurnBefore:
			raise SASPilotError("the game turn went from %s to %s while the keep dialog was answered: Enter, also End Turn, may have ended the turn" % (iTurnBefore, after.get("gameTurn")))
		if not result["kept"] or result["game"].replace(" ", "").lower() != "%dx%d" % (width, height):
			raise SASPilotError("the game reverted to %s in a %s window: the keep dialog was not answered in time" % (result["game"], result["window"]))
		borderless = _fit_after_switch(pid, width, height)
		if borderless is not None:
			result["borderless"] = borderless
		# <!-- custom: The outcome gets a row of its own once verified, as the game's row only says which mode was initiated, before the keep dialog is answered; a failure above is logged as an error row instead (main's last resort).
		# The user noticed the console showing the request as if done (2026-11-28). (Claude code Opus 5.5) -->
		result["keepDialog"] = "Enter pressed (Yes)"
		_log_request(pid, "resolution", {"size": resolution_args["size"], "step": "verified"}, {"ok": True, "result": {"kept": result["game"], "keepDialog": result["keepDialog"], "borderless": result.get("borderless")}, "gameTurn": after.get("gameTurn")}, None)
		return result
	except (SASPilotError, OSError, RuntimeError) as error:
		if framed:
			_refit_after_failed_switch(pid, requested_at, timeout, error)
		raise


def _refit_after_failed_switch(pid, requested_at, timeout, error):
	# <!-- custom: Waits until the EXE would have put the old size back, reads the size the game kept and fits the window to it: borderless at the monitor's size, framed below it.
	# A failure here is added to the first error rather than hiding it. See KI#7.3. (Claude code Opus 5.5) -->
	time.sleep(max(0.0, RESOLUTION_REVERT_SECONDS - (time.monotonic() - requested_at)))
	try:
		current = request(pid, "resolution", {}, timeout)["result"]["current"]
		(width, height) = [int(part) for part in current.replace(" ", "").lower().split("x")]
		fit_screen_sized(pid, width, height)
	except (SASPilotError, OSError, RuntimeError, KeyError, ValueError) as refit_error:
		error.args = ("%s; the window could not be refitted to the size the game kept: %s" % (error, refit_error),)


def _fit_after_switch(pid, width, height):
	# <!-- custom: A desktop failure while fitting the window, after the game has the mode, becomes a SASPilotError saying so, which main logs as an error row: as a raw OSError or RuntimeError it escaped with no row (Codex's review, 2026-11-28). See KI#7. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	try:
		return fit_screen_sized(pid, width, height)
	except (OSError, RuntimeError) as error:
		raise SASPilotError("the game has %dx%d, but fitting its window failed: %s" % (width, height, error))


def show_whole_screen_game(hwnd, pid):
	# <!-- custom: A game goes borderless because it needs the whole monitor, not for its looks, so nothing should cover it, the taskbar and the console included (the user, 2026-12-03). (Claude code Opus 5.5) -->
	# <!-- custom: Windows keeps the taskbar over a borderless window unless it is the active one, and SASPilot's console covered it too, as the user saw at 4K (2026-12-03).
	# No click, as bring_to_front would press the title bar this window no longer has. (Claude code Opus 5.5) -->
	# <!-- custom: Raised without the keyboard in any case, and given it only while nobody uses the computer, as typing elsewhere would otherwise reach the game, where Enter ends the turn. (Claude code Opus 5.5) -->
	import desktop_windows
	desktop_windows.raise_window(hwnd)
	if desktop_windows.user_idle_seconds() >= 2.0:
		desktop_windows.bring_to_front(hwnd, pid, allow_click=False)


def fit_screen_sized(pid, width, height):
	# <!-- custom: A game at its monitor's own size goes borderless, so it fits the monitor pixel for pixel and Civ4's Print Screen works, and a smaller one gets its frame back (the user's choice, 2026-11-28).
	# Framed, 3840 x 2160 on a 3840 x 2160 monitor ran past its bottom and Print Screen saved nothing; maximized, the picture was scaled and the Sevopedia's text lost pixel rows.
	# Shared by 'resolution' and 'start', so a game started at the monitor's size fits it too; returns True or False when it changed the window, None when not. See KI#7. (Claude code Opus 5.5) -->
	import desktop_windows
	hwnd = desktop_windows.find_window(pid)
	if fills_monitor(hwnd):
		show_whole_screen_game(hwnd, pid)
		return None
	(left, top, right, bottom) = desktop_windows.monitor_rect(hwnd)
	if (width, height) == (right - left, bottom - top):
		# <!-- custom: A borderless window moved off its monitor's rectangle is placed again, as a check of the style alone skipped it (Codex's review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if not desktop_windows.is_borderless(hwnd) or desktop_windows.window_rect(hwnd) != (left, top, right, bottom):
			desktop_windows.borderless(pid, True)
			show_whole_screen_game(hwnd, pid)
			return True
	elif desktop_windows.is_borderless(hwnd):
		desktop_windows.borderless(pid, False)
		return False
	return None


def _reply_with(pid, screen, comments, timeout, bound=None):
	# <!-- custom: bound is (partner, conversation): Codex's review mocked another leader's trade screen opening before the one 'price' asked for, and 'price' accepted that leader's counter-offer, then declined in his conversation.
	# A screen of anyone else, or of a later conversation, is now refused before any reply. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if bound is not None and (screen.get("who"), screen.get("conversation")) != bound:
		raise SASPilotError("the screen is now with player %s, conversation %s, not %s; see 'diplo'" % (screen.get("who"), screen.get("conversation"), bound))
	for comment in comments:
		for choice in screen.get("replies", []):
			if choice["comment"] == comment:
				return _bridge(pid, "reply", {"n": choice["n"], "screen": screen["screen"]}, timeout)
	return None


# <!-- custom: Replies that only end a conversation; a screen offering anything else (a deal, peace, a demand) is left for the agent.
# On turn 289 (2026-11-14) Kublai's war declaration, Joao's thanks and two cancelled deals queued up one after another, and each needed a 'diplo' and a 'reply'. (Claude code Opus 5.5) -->
LEAVE_REPLIES = ("USER_DIPLOCOMMENT_EXIT", "USER_DIPLOCOMMENT_NO_RENEGOTIATE")
# <!-- custom: The AI lines that only inform.
# Codex's review mocked a wartime greeting offering both Suggest peace and Exit, and the first version sent Exit, as it went by the replies alone; now only these lines are closed, whatever else the screen offers. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
# <!-- custom: AI_DIPLOCOMMENT_PEACE is the "Wonderful."
# that follows choosing peace at a first contact; at turn 8 of the turn-0 game (2026-11-14) it stopped 'leave', though it offers only "something else" and Exit. (Claude code Opus 5.5) -->
# <!-- custom: AI_DIPLOCOMMENT_STOP_DENIED is the AI's answer to our refusal of its demand to stop trading (Sitting Bull at turn 115 of the turn-0 game, 2026-11-14); it only informs, and stopped 'leave'. (Claude code Opus 5.5) -->
LEAVE_AI_COMMENTS = ("AI_DIPLOCOMMENT_THANKS", "AI_DIPLOCOMMENT_GLAD", "AI_DIPLOCOMMENT_CANCEL_DEAL", "AI_DIPLOCOMMENT_DECLARE_WAR", "AI_DIPLOCOMMENT_SOMETHING_ELSE", "AI_DIPLOCOMMENT_NO_PEACE", "AI_DIPLOCOMMENT_PEACE", "AI_DIPLOCOMMENT_STOP_DENIED")
LEAVE_ONLY_REPLY_COMMENTS = ("AI_DIPLOCOMMENT_DECLARE_WAR",)


# <!-- custom: Civ4's own screenshot, as Print Screen takes it: the game area only, in the INI's format (JPG by default, about quality 75), into ScreenShots; the docs' screenshots are these.
# desktop_windows.py screenshot captures the whole window with its title bar and borders as PNG, about nine times the size (2026-11-21), which suits an agent's own checks rather than the docs. (Claude code Opus 5.5) -->
SCREENSHOT_DIR = civ4_paths.USER_DIR / "ScreenShots"


def take_screenshot(pid, out, timeout):
	import shutil
	import desktop_windows
	before = set(p.name for p in SCREENSHOT_DIR.glob("Civ4ScreenShot*"))
	try:
		desktop_windows.key(pid, "printscreen", hold=0.5)
	except RuntimeError as error:
		# <!-- custom: Print Screen needs the game in front, and Windows refused that while the user worked in another window, so 'shot' failed (2026-11-21, testing the city screen's red maintenance).
		# Then the window draws itself into a bitmap instead (PrintWindow, which needs no focus), cut to the game area and saved as JPG as Civ4 saves its own, so the shot matches Print Screen's but for the JPG encoder. (Claude code Opus 5.5) -->
		if "come to the front" not in str(error):
			raise
		return print_window_shot(pid, out)
	deadline = time.monotonic() + timeout
	previous = None
	while time.monotonic() < deadline:
		new = [p for p in SCREENSHOT_DIR.glob("Civ4ScreenShot*") if p.name not in before]
		if new:
			shot = max(new, key=lambda p: p.stat().st_mtime)
			# <!-- custom: Check that the file is stable inside the same deadline.
			# Civ4 can miss the key after the focus check or leave a partial file, so either case falls back to PrintWindow. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			stat = shot.stat()
			current = (shot, stat.st_size, stat.st_mtime_ns)
			if stat.st_size and current == previous:
				result = {"shot": str(shot), "bytes": stat.st_size}
				if out:
					target = Path(out)
					target.parent.mkdir(parents=True, exist_ok=True)
					shutil.copyfile(shot, target)
					result["copied"] = str(target)
				return result
			previous = current
		time.sleep(0.3)
	return print_window_shot(pid, out)


def print_window_shot(pid, out):
	# <!-- custom: ctypes for the game area's size (GetClientRect) and desktop_windows for the window and its PrintWindow capture; imported here, as take_screenshot does, so the commands without a window need neither. (Claude code Opus 5.5) -->
	import ctypes
	from ctypes import wintypes
	import desktop_windows
	hwnd = desktop_windows.find_window(pid)
	if hwnd is None:
		raise SASPilotError("no visible window for process %d" % pid)
	if ctypes.windll.user32.IsIconic(hwnd):
		raise SASPilotError("restore the Civ4 window before taking a screenshot")
	left, top = desktop_windows.client_offset(pid)
	client = wintypes.RECT()
	if not ctypes.windll.user32.GetClientRect(hwnd, ctypes.byref(client)) or not (client.right > 0 and client.bottom > 0):
		raise SASPilotError("could not read the Civ4 client rectangle")
	image = desktop_windows.print_window_image(hwnd)
	right, bottom = left + client.right, top + client.bottom
	if left < 0 or top < 0 or right > image.width or bottom > image.height:
		raise SASPilotError("the Civ4 client rectangle fell outside the captured window")
	image = image.crop((left, top, right, bottom)).convert("RGB")
	if out:
		target = Path(out)
	else:
		target = SCREENSHOT_DIR / ("SASPilotShot_%s_%d.JPG" % (time.strftime("%Y%m%dT%H%M%S"), pid))
	target.parent.mkdir(parents=True, exist_ok=True)
	image.save(str(target), "JPEG", quality=75)
	return {"shot": str(target), "bytes": target.stat().st_size, "method": "PrintWindow", "size": list(image.size)}


# <!-- custom: The mouse wheel over a list, table or scroll panel of the open screen, named as 'uiwidgets' lists it, as a player scrolls it.
# The screen API has no call for it, and 'uiscroll' presses only the arrows Python screens draw, so the Technology Advisor's later eras were out of SASPilot's reach at 1920 x 1080; posted to the window, the wheel scrolls its tree sideways and leaves the user's pointer alone (2026-12-03).
# Without a name, the largest shown one is taken. (Claude code Opus 5.5) -->
def scroll_wheel(pid, wheel_args, timeout):
	import desktop_windows
	unknown = set(wheel_args) - {"widget", "clicks", "screen", "arrow"}
	if unknown or "clicks" not in wheel_args or int(wheel_args["clicks"]) == 0:
		raise SASPilotError("uiwheel takes clicks= (negative scrolls down or right), widget=, screen= and arrow=1 (a table's own scroll arrow)")
	clicks = int(wheel_args["clicks"])
	shown = _bridge(pid, "uiwidgets", {"screen": wheel_args["screen"]} if "screen" in wheel_args else {}, timeout)
	arrow = int(wheel_args.get("arrow", 0))
	areas = {entry["name"]: entry["area"] for entry in shown["widgets"] if "area" in entry and (not arrow or entry["method"].startswith("addTable"))}
	name = wheel_args.get("widget")
	if name is None and areas:
		name = max(areas, key=lambda key: areas[key][2] * areas[key][3])
	if name not in areas:
		raise SASPilotError("no list, table or scroll panel %r on %s; shown: %s" % (name, shown["screen"], ", ".join(sorted(areas)) or "none"))
	(x, y, width, height) = areas[name]
	(left, top) = desktop_windows.client_offset(pid)
	# <!-- custom: The Sevopedia's tables took no posted wheel; their scroll arrows, in the right edge's corners with the upper one under the headings, take posted clicks, one row each (2026-12-04). (Claude code Opus 5.5) -->
	# <!-- custom: Only a table, and only where the tan arrow shows: without a scrollbar the click would land on a row (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if arrow:
		(arrow_x, arrow_y) = (left + x + width - 9, top + (y + height - 9 if clicks < 0 else y + 30))
		(red, _green, blue) = desktop_windows.print_window_image(desktop_windows.find_window(pid)).convert("RGB").getpixel((arrow_x - 5, arrow_y))
		if not (red > 110 and red > blue + 15):
			raise SASPilotError("%s has no scroll arrow there; it may fit without scrolling" % name)
		for _ in range(abs(clicks)):
			desktop_windows.post_click(pid, arrow_x, arrow_y, pause=0.01)
	else:
		desktop_windows.post_wheel(pid, left + x + width // 2, top + y + height // 2, clicks)
	return {"screen": shown["screen"], "widget": name, "clicks": clicks}


# <!-- custom: An arrow, a thumb or a bar's track shows bright: the tan arrows and thumbs, (216, 192, 163) and (198, 178, 151), and the Sevopedia text's thinner cream bar, (255, 249, 237), which the first rule, tan only, refused.
# The backgrounds around them stay below it: the Sevopedia's grey, (111, 97, 94), which that tan rule would have passed, the Details tab's dark blue and the Timeline's dark rows (2026-12-05). (Claude code Opus 5.5) -->
def _scrollbar_bright(pixel):
	(red, green, blue) = pixel
	return red + green + blue > 450 and red >= blue


def _scrollbar_track_shows(pixels, column, first, last):
	run = 0
	for row in range(first, last + 1):
		if _scrollbar_bright(pixels[column, row]):
			run = 0
			continue
		run += 1
		if run >= 3:
			return True
	return False


# <!-- custom: Where a widget's scrollbar arrow lies, in window pixels, or None when none shows, such as a list that fits.
# A vertical bar is found as a column, the one of the rightmost 17 px with the most rows that are bright where the pixel 24 px to their left is not: bars differ by screen, 9 px inside the edge and about 16 px wide on the Details tab and the Timeline, thinner and nearer the edge on a Sevopedia text page.
# Its topmost and bottommost such rows are its arrows.
# Spot by spot, a 5 x 5 box was tried first: it took the Sevopedia's lists, which fit without a bar on parchment as bright as an arrow, and a thin bar's thumb rather than its tiny arrow tip (2026-12-05).
# A sideways bar keeps its offsets, measured at 1920 x 1080: the Technology Advisor's runs 11 px below its addScrollPanel's area, inside a wooden frame as bright as the bar, which a search would take for it. (Claude code Opus 5.5) -->
def _scrollbar_arrow(image, origin, method, area, vertical, side):
	(x, y, width, height) = area
	(left, top) = origin
	(image_width, image_height) = image.size
	pixels = image.load()
	if vertical:
		rows = range(max(0, top + y), min(image_height, top + y + height))
		best = (0, None, None)
		for x_offset in range(2, 18):
			column = left + x + width - x_offset
			if column < 24 or column >= image_width:
				continue
			marked = [row for row in rows if _scrollbar_bright(pixels[column, row]) and not _scrollbar_bright(pixels[column - 24, row])]
			# <!-- custom: Only a column whose track shows, a run of at least 3 rows not bright in the column itself between its first and last marked row, as a line is bright all the way.
			# Codex's review ran a dark panel with a tan line 2 px inside its right edge and no scrollbar, which returned both arrows; a first fix that looked for the gap among the marked rows still passed a line beside a few bright pixels 24 px to its left, and took a line beside a real bar over the bar, refusing both.
			# A rule that each arrow be at least 4 px wide was tried too, but refused the Sevopedia's thin bar, whose arrows are 2 or 3 px wide (2026-12-05). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if len(marked) <= best[0] or not _scrollbar_track_shows(pixels, column, marked[0], marked[-1]):
				continue
			best = (len(marked), column, marked)
		(count, column, marked) = best
		# <!-- custom: A bar has an arrow at each end, so its column is marked within 45 px of the top and of the bottom, and lies within 17 px of the edge, where the bars measured were 7 to 13 px in.
		# Without these two rules, the Sevopedia's lists, which fit without a bar, gave columns 23 and 24 px in, from their dark text beside the parchment, and the clicks opened another page (2026-12-05). (Claude code Opus 5.5) -->
		if count < 20 or marked[0] > top + y + 45 or marked[-1] < top + y + height - 45:
			return None
		# <!-- custom: A few pixels into the arrow from its end. (Claude code Opus 5.5) -->
		if side == "back":
			return (column, marked[0] + 5)
		return (column, marked[-1] - 5)
	if method != "addScrollPanel":
		raise SASPilotError("no known sideways scrollbar for %s" % method)
	point = (left + x + (15 if side == "back" else width - 16), top + y + height + 11)
	if not (2 <= point[0] < image_width - 2 and 2 <= point[1] < image_height - 2):
		return None
	if len([1 for dx in range(-2, 3) for dy in range(-2, 3) if _scrollbar_bright(pixels[point[0] + dx, point[1] + dy])]) < 9:
		return None
	return point


# <!-- custom: Scroll a screen's list by its own scrollbar, as a player does, for panels that take no wheel, such as the Foreign Advisor's Details tab and the Info Screen's Timeline: the screen API has no call to scroll one (2026-12-05).
# All by posted messages, so the user's pointer and focus stay put: a click on an arrow moves one line, a click on the track next to it one page, and an end is pages until the list stops moving.
# The game's right-click scroll menu reaches an end in one go, its letter pressed twice, but the Sevopedia took the letters into its search box, "tttbt", and the Info Screen closes on the menu's Enter, so the command sends no keys.
# See README_Game_Runs.md, Scrollbars. (Claude code Opus 5.5) -->
def scroll_bar(pid, bar_args, timeout):
	import desktop_windows
	unknown = set(bar_args) - {"widget", "screen", "dir", "step", "count"}
	directions = {"up": (True, "back"), "down": (True, "forward"), "left": (False, "back"), "right": (False, "forward")}
	if unknown or bar_args.get("dir") not in directions or bar_args.get("step", "line") not in ("line", "page", "end"):
		raise SASPilotError("uiscrollbar takes dir=up|down|left|right, step=line|page|end (default line), count= (default 1), widget= and screen=")
	count = int(bar_args.get("count", 1))
	(vertical, side) = directions[bar_args["dir"]]
	shown = _bridge(pid, "uiwidgets", {"screen": bar_args["screen"]} if "screen" in bar_args else {}, timeout)
	# <!-- custom: Only on a screen that is open: under the all role, 'uiwidgets' also reads a closed screen's record, whose areas would be tested and clicked over whatever the window shows now (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if not [screen for screen in _bridge(pid, "uiscreens", {}, timeout)["screens"] if screen["screen"] == shown["screen"] and screen["open"]]:
		raise SASPilotError("%s is not open; 'uiopen' opens it" % shown["screen"])
	entries = dict((entry["name"], entry) for entry in shown["widgets"] if "area" in entry)
	name = bar_args.get("widget")
	# <!-- custom: Without widget=, the largest list, table or text, and a scrollable panel only where there is none: a Sevopedia text page sits in a larger scrollable panel, whose bright border the search took for the text's arrow, so Top moved nothing (2026-12-05). (Claude code Opus 5.5) -->
	if name is None and entries:
		lists = [key for key in entries if entries[key]["method"] != "addPanel"] or list(entries)
		name = max(lists, key=lambda key: entries[key]["area"][2] * entries[key]["area"][3])
	if name not in entries:
		raise SASPilotError("no list, table or scroll panel %r on %s; shown: %s" % (name, shown["screen"], ", ".join(sorted(entries)) or "none"))
	hwnd = desktop_windows.find_window(pid)
	# <!-- custom: A minimized client draws only its title bar, so its picture holds none of these points (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if hwnd is None or desktop_windows.USER32.IsIconic(hwnd):
		raise SASPilotError("Civ4's window is minimized or missing; restore it first")
	(left, top) = desktop_windows.client_offset(pid)

	def picture():
		return desktop_windows.print_window_image(hwnd).convert("RGB")
	image = picture()
	(width, height) = image.size
	(x, y, area_width, area_height) = entries[name]["area"]
	# <!-- custom: Only where an arrow shows, so a list that fits, with no scrollbar, gets no click on whatever lies there (Codex's review of uiwheel); every point found lies inside the window's picture, as Codex's review of this command asked. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	arrow = _scrollbar_arrow(image, (left, top), entries[name]["method"], entries[name]["area"], vertical, side)
	if arrow is None:
		raise SASPilotError("%s shows no scroll arrow at its %s end; it may fit without scrolling" % (name, bar_args["dir"]))
	(target_x, target_y) = arrow
	step = bar_args.get("step", "line")
	# <!-- custom: A page is the track just inside the arrow; an end is pages until nothing moves, at most 500. (Claude code Opus 5.5) -->
	if step in ("page", "end"):
		(dx, dy) = (0, 25) if vertical else (25, 0)
		if side == "forward":
			(dx, dy) = (-dx, -dy)
		(target_x, target_y) = (target_x + dx, target_y + dy)
	if step == "end":
		count = 500
	# <!-- custom: The list's own pixels, compared before and after each step, so the reply says how many steps moved it: a page click on the thumb, which can cover the track's point before the end, or on a list already at its end, changes nothing (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->

	def list_pixels(shot):
		return shot.crop((left + x, top + y, min(width, left + x + area_width - 20), min(height, top + y + area_height - 20))).tobytes()
	moved = 0
	before = list_pixels(image)
	# <!-- custom: An end is then finished by lines on the arrow: once the thumb covers the page point, 25 px inside the arrow, a page click moves nothing though the thumb has room left, which Codex's review saw would have been taken for the end. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	points = [(target_x, target_y)]
	if step == "end":
		points.append(arrow)
	for (point_x, point_y) in points:
		for _ in range(count):
			desktop_windows.post_click(pid, point_x, point_y, pause=0.05)
			time.sleep(0.3)
			after = list_pixels(picture())
			if after == before:
				break
			moved += 1
			before = after
	result = {"screen": shown["screen"], "widget": name, "dir": bar_args["dir"], "step": step, "moved": moved, "at": [target_x - left, target_y - top]}
	if step != "end":
		result["count"] = count
	return result


# <!-- custom: Closes the "Python Exception" dialogs that Python errors open with HidePythonExceptions = 0, by posting a click to each OK button.
# The EXE draws them in the game's window, where Python cannot see or close them, and Enter and Esc do not reach them (2026-12-03); they were left for the user to close, who asked for this.
# The OK button is the cream run of pixels under the dialog's dark blue, in the window's middle column: 'desktop_windows.py dismiss', removed on 2026-11-27, matched the title instead and compared two captures, which the animated map behind the see-through frame kept apart.
# Other popups are drawn alike, so it refuses while a game popup waits. (Claude code Opus 5.5) -->
ERROR_DIALOG_CREAM = (249, 223, 191)


def _error_dialog(image):
	def cream(x, y):
		return max(abs(a - b) for a, b in zip(image.getpixel((x, y)), ERROR_DIALOG_CREAM)) <= 12

	# <!-- custom: Any dark blue, as the dialogs below shine through: the flat (33, 45, 76) alone closed 2 of a stack. (Claude code Opus 5.5) -->
	def blue(x, y):
		pixel = image.getpixel((x, y))
		return pixel[0] < 90 and pixel[2] > pixel[0] * 1.4

	# <!-- custom: Left of the middle, beside the button's "OK". The dialog is 498 px wide and its cream lower edge lies 44 px under the button's top, which tells it from other cream buttons (Codex's review asked for a surer match). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	middle = image.width // 2
	x = middle - 24
	for y in range(image.height // 3, image.height * 3 // 4):
		if cream(x, y) and blue(x, y - 4) and blue(x, y - 8):
			for edge in range(y + 42, y + 47):
				if cream(x, edge) and cream(middle - 200, edge) and cream(middle + 200, edge) and not cream(middle - 262, edge) and not cream(middle + 262, edge):
					return x, y + 12
	return None


def close_error_dialogs(pid, timeout):
	import desktop_windows
	closed = 0
	before = None
	same = 0
	# <!-- custom: Each click is checked by the dialog's white text, which unlike its see-through background does not move with the map: three clicks that leave it as it was stop the run, as two dialogs in a row may say the same, and so does a popup that comes up meanwhile (Codex's reviews).
	# 'pyerrors' keeps 400 writes, so no more dialogs than that are closed at once. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	deadline = time.monotonic() + timeout
	while True:
		# <!-- custom: One deadline for the whole stack: --timeout bounded each query only, and a run could end with its last click unchecked (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if time.monotonic() > deadline:
			raise SASPilotError("stopped after %g s with a dialog still open (%d closed); raise --timeout for a longer stack" % (timeout, closed))
		if call(pid, "popups", {}, max(1.0, deadline - time.monotonic()))["popups"]:
			raise SASPilotError("a game popup waits, whose button looks the same; answer it first (%d dialogs closed)" % closed)
		image = desktop_windows.print_window_image(desktop_windows.find_window(pid)).convert("RGB")
		point = _error_dialog(image)
		text = None
		if point is not None:
			area = image.crop((image.width // 2 - 240, point[1] - 100, image.width // 2 + 240, point[1] - 20)).convert("L")
			text = area.point(lambda value: 255 if value > 200 else 0).tobytes()
			same = same + 1 if text == before else 0
			if same == 3:
				raise SASPilotError("the dialog at %d,%d did not close (%d closed)" % (point[0], point[1], closed - 2))
		if before is not None:
			closed += 1
		if point is None:
			break
		before = text
		desktop_windows.post_click(pid, *point)
		time.sleep(0.4)
	return {"closed": closed}


def leave_screens(pid, timeout, rounds=12):
	# <!-- custom: Close diplomacy screens that only inform, as a person clicks through them: the exit reply, or the only reply of a war declaration.
	# Stops at a screen with a choice and returns it, with the screens closed before it. (Claude code Opus 5.5) -->
	closed = []
	for _ in range(rounds):
		screen = call(pid, "diplo", {}, timeout)
		if not screen.get("open"):
			# <!-- custom: The next queued screen opens a frame or two after the last reply, so look once more before calling it done. (Claude code Opus 5.5) -->
			time.sleep(0.3)
			screen = call(pid, "diplo", {}, timeout)
			if not screen.get("open"):
				return {"closed": closed, "open": None}
		replies = screen.get("replies", [])
		choice = None
		if screen.get("aiComment") not in LEAVE_AI_COMMENTS:
			replies_to_try = []
		else:
			replies_to_try = replies
		for reply in replies_to_try:
			if reply["comment"] in LEAVE_REPLIES:
				choice = reply
		if choice is None and screen.get("aiComment") in LEAVE_ONLY_REPLY_COMMENTS and len(replies) == 1:
			choice = replies[0]
		# <!-- custom: A deal on the table is a choice, except on a cancelled-deal screen, which shows the deal that just ended. (Claude code Opus 5.5) -->
		offered = bool(screen.get("theyOffer") or screen.get("weOffer")) and screen.get("aiComment") != "AI_DIPLOCOMMENT_CANCEL_DEAL"
		if choice is None or offered:
			return {"closed": closed, "open": {"screen": screen.get("screen"), "who": screen.get("whoName"), "aiComment": screen.get("aiComment"), "aiText": screen.get("aiText"), "replies": [(r["n"], r["comment"]) for r in replies], "theyOffer": screen.get("theyOffer"), "weOffer": screen.get("weOffer")}}
		call(pid, "reply", {"n": choice["n"], "screen": screen["screen"]}, timeout)
		closed.append({"who": screen.get("whoName"), "aiComment": screen.get("aiComment"), "reply": choice["comment"]})
	return {"closed": closed, "open": "still open after %d screens" % rounds}


def park_idle(pid, timeout):
	# <!-- custom: Every idle group gets the standing order a person gives once and forgets: Workers and Work Boats automated, groups fortified where they can fortify, else asleep.
	# At turn 302 of the ASOKA save (2026-11-28), 91 units waited for orders, and the agent's own loop through a command file failed on all 56 orders at first (CRLF names), then on 12 units that can fortify and so cannot sleep.
	# One order per group, through 'mission' and 'command', so the command log keeps each one. (Claude code Opus 5.5) -->
	todo = call(pid, "todo", {}, timeout)
	done = {"automated": [], "fortified": [], "asleep": [], "left": []}
	seen_groups = set()
	for unit in todo.get("idleUnits", []):
		if unit["group"] in seen_groups:
			continue
		seen_groups.add(unit["group"])
		actions = call(pid, "unit", {"unit": unit["id"]}, timeout).get("actions", {})
		if "AUTOMATE_BUILD" in actions.get("automations", []):
			call(pid, "command", {"unit": unit["id"], "command": "COMMAND_AUTOMATE", "data1": "AUTOMATE_BUILD"}, timeout)
			done["automated"].append(unit["id"])
		elif "MISSION_FORTIFY" in actions.get("missions", []):
			call(pid, "mission", {"unit": unit["id"], "mission": "MISSION_FORTIFY"}, timeout)
			done["fortified"].append(unit["id"])
		elif "MISSION_SLEEP" in actions.get("missions", []):
			call(pid, "mission", {"unit": unit["id"], "mission": "MISSION_SLEEP"}, timeout)
			done["asleep"].append(unit["id"])
		else:
			done["left"].append({"id": unit["id"], "type": unit["type"]})
	return dict((key, len(value) if key != "left" else value) for key, value in done.items())


def ask_price(pid, price_args, timeout):
	# <!-- custom: Asking an AI's price took five shell steps each time: 'contact' with the items on the table, waiting for the screen, 'reply' with "What do you want for this?", reading the counter-offer and leaving; the chained one-liners broke as soon as an AI's own offer was already on screen (Water Wheel and Machinery at turns 168 and 169, 2026-11-13).
	# 'price' does them in order and leaves the screen with nothing agreed, so a price can be compared across leaders before buying through 'contact' and 'reply'. (Claude code Opus 5.5) -->
	if _bridge(pid, "diplo", {}, timeout).get("open"):
		raise SASPilotError("a diplomacy screen is already open; answer it first ('diplo', 'reply')")
	price_args = dict(price_args)
	# <!-- custom: accept=1 takes the counter-offer this call read, on the screen that showed it, as clicking "We accept" right after reading it does; Machinery for 180 gold at turn 174 (2026-11-13). Without it nothing is agreed. (Claude code Opus 5.5) -->
	# <!-- custom: Only true/1 or false/0: Codex's review mocked accept=flase, which bool() took as true and sent the acceptance. Checked before diplomacy opens. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	accept = price_args.pop("accept", False)
	if accept not in (True, False, 1, 0):
		raise SASPilotError("accept takes true/1 or false/0, not %r" % (accept,))
	bAccept = bool(accept)
	# <!-- custom: An item the AI refuses (a denial in 'trade', such as Frederick's Corn with DENIAL_NO_GAIN at turn 303 of the ASOKA Huge save, 2026-11-22) is cleared from the table by the game once the screen shows, so the reply below met a changed screen and failed, leaving the screen open.
	# The refusal is the answer a player gets, so it is returned without opening the screen. (Claude code Opus 5.5) -->
	if price_args.get("take"):
		table = _bridge(pid, "trade", {"with": price_args.get("with")}, timeout)
		refused = []
		for item in price_args["take"]:
			(kind, _, what) = str(item).partition(":")
			for row in table.get("they", []):
				if row.get("item") == kind and (not what or what in (str(row.get("what")), str(row.get("data")))) and row.get("denial"):
					refused.append({"item": item, "denial": row["denial"]})
		if refused:
			return {"priced": False, "refused": refused, "screenOpened": False}
	# <!-- custom: The screen names its player by number, so the check compares it with the player 'contact' resolved: 'with=Mao', a name since names were accepted, was refused as "player 1's screen opened instead of player Mao's" and left the screen open (first try-to-win playtest, 2026-12-05). (Claude code Opus 5.5) -->
	contacted = _bridge(pid, "contact", price_args, timeout)
	iTarget = (contacted.get("contacted") or {}).get("player", price_args.get("with")) if isinstance(contacted, dict) else price_args.get("with")
	deadline = time.monotonic() + 15.0
	screen = {}
	while not screen.get("open"):
		if time.monotonic() > deadline:
			raise SASPilotError("the trade screen did not open")
		time.sleep(0.3)
		screen = _bridge(pid, "diplo", {}, timeout)
	if screen.get("who") != iTarget:
		raise SASPilotError("player %s's screen opened instead of player %s's; see 'diplo'" % (screen.get("who"), price_args.get("with")))
	# <!-- custom: Only the trade table this request opened: Codex's review mocked the same leader's own greeting opening before it, and 'price' bound to the greeting and dismissed it. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if screen.get("aiComment") != "AI_DIPLOCOMMENT_TRADING":
		raise SASPilotError("a %s screen opened, not the trade table; see 'diplo'" % screen.get("aiComment"))
	bound = (screen.get("who"), screen.get("conversation"))
	# <!-- custom: Selling, with only our own items on the table, the screen asks "What will you give me for this?"
	# (FISH_FOR_DEAL) instead of "What do you want for this?"
	# (OFFER): offering Monarchy to Moctezuma at turn 120 of the second fog-on game came back unpriced (2026-11-13). (Claude code Opus 5.5) -->
	# <!-- custom: With items on both sides, the screen offers "Can you complete this deal?"
	# (COMPLETE_DEAL) and Propose instead: Navigation against Meditation and Drama with Kublai at turn 133 came back unpriced.
	# COMPLETE_DEAL is the counter-offer the window gives for such a table. (Claude code Opus 5.5) -->
	# <!-- custom: A failed ask raised past the cleanup below and left the trade screen open, which blocked the next 'price' (Frederick's Corn, 2026-11-22); it is reported in the result and the cleanup still runs.
	# Only the ask is caught, so an error after an acceptance still keeps acceptSent. (Claude code Opus 5.5) -->
	askStopped = None
	try:
		asked = _reply_with(pid, screen, ["USER_DIPLOCOMMENT_OFFER", "USER_DIPLOCOMMENT_FISH_FOR_DEAL", "USER_DIPLOCOMMENT_COMPLETE_DEAL"], timeout, bound)
	except SASPilotError as error:
		asked = None
		askStopped = str(error)
	if askStopped is not None:
		result = {"priced": False, "askStopped": askStopped}
	elif asked is None:
		result = {"priced": False, "aiComment": screen.get("aiComment"), "replies": [choice["comment"] for choice in screen.get("replies", [])]}
	else:
		result = {"priced": asked.get("aiComment") == "AI_DIPLOCOMMENT_TRY_THIS_DEAL", "aiComment": asked.get("aiComment"), "theyGive": asked.get("theyOffer"), "weGive": asked.get("weOffer")}
		if bAccept and result["priced"]:
			# <!-- custom: The screen says GLAD once the reply is handled, whether or not the game then carried the deal out, so this reports only that the acceptance was sent; read the result back, such as the tech or the gold (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
			accepted = _reply_with(pid, asked, ["USER_DIPLOCOMMENT_ACCEPT"], timeout, bound)
			result["acceptSent"] = accepted is not None
			if accepted is not None:
				result["aiAnswer"] = accepted.get("aiComment")
	# <!-- custom: Leave without agreeing: decline a counter-offer, then exit; a few rounds, as each reply can bring a new AI line.
	# Whether the screen closed is reported, rather than returning with it still open after the last round (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	result["screenClosed"] = False
	# <!-- custom: A stop while leaving is reported in the result, not raised: Codex's review mocked a new conversation opening after the acceptance, and the raised error discarded acceptSent, so a caller could retry a purchase already sent. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	# <!-- custom: Never mind before Exit, and closed only if still closed a second later: at turn 114 of the turn-0 game (2026-11-14) Exit straight from Louis's trade table after his refusal reported the screen closed, yet the table was open again moments later, which blocked the next 'price' ("a diplomacy screen is already open").
	# Never mind returned to his main screen (AI_DIPLOCOMMENT_WELL), and Exit from there stayed closed. (Claude code Opus 5.5) -->
	try:
		for _ in range(6):
			screen = _bridge(pid, "diplo", {}, timeout)
			if not screen.get("open"):
				time.sleep(1.0)
				screen = _bridge(pid, "diplo", {}, timeout)
				if not screen.get("open"):
					result["screenClosed"] = True
					break
			if _reply_with(pid, screen, ["USER_DIPLOCOMMENT_REJECT", "USER_DIPLOCOMMENT_NEVERMIND", "USER_DIPLOCOMMENT_EXIT"], timeout, bound) is None:
				raise SASPilotError("could not leave the screen; see 'diplo'")
		# <!-- custom: The last check after the fourth round sat outside this handler, so its failure could still drop acceptSent (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		# <!-- custom: The same one-second stability test as in the loop: this last probe took a momentary close as closed (Codex's review, round 36). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		if not result["screenClosed"] and not _bridge(pid, "diplo", {}, timeout).get("open"):
			time.sleep(1.0)
			if not _bridge(pid, "diplo", {}, timeout).get("open"):
				result["screenClosed"] = True
	except SASPilotError as error:
		result["cleanupStopped"] = str(error)
	return result


# <!-- custom: Joins a Civ4 started without SASPilot, such as the user's own, without restarting it; see _checkAttach in Assets/Python/SASPilot.py.
# Already on, it only answers and reopens the console. (Claude code Opus 5.5) -->
def attach(pid, timeout):
	import desktop_windows
	if pid is None:
		pids = [p for (p, cmd) in desktop_windows.civ4_processes() if desktop_windows.client_mod(cmd).lower() == "advciv-sas"]
		if len(pids) != 1:
			raise SASPilotError("%d AdvCiv-SAS clients run%s; attach joins one, so pass --pid when several do" % (len(pids), pids and " (%s)" % ", ".join(map(str, pids)) or ""))
		pid = pids[0]
	hello = MAILBOX_ROOT / str(pid) / "hello.json"
	asked = MAILBOX_ROOT / ("attach_%d" % pid)
	attached = False
	# <!-- custom: A hello older than the process was left by another one with the same PID. (Claude code Opus 5.5) -->
	started = _process_start_utc(pid)
	if started is None:
		raise SASPilotError("no process %d runs" % pid)
	if not (hello.is_file() and time.strftime("%Y%m%dT%H%M%S", time.gmtime(hello.stat().st_mtime)) >= started):
		hello.unlink(missing_ok=True)
		MAILBOX_ROOT.mkdir(parents=True, exist_ok=True)
		attached = True
		try:
			deadline = time.monotonic() + timeout
			while not hello.is_file():
				# <!-- custom: Written again when gone, as the game drops one it finds on its first update, then maybe a dead process's. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				if not asked.exists():
					asked.write_text("", encoding="ascii")
				if time.monotonic() > deadline:
					raise SASPilotError("Civ4 %d did not answer in %g s; it must run AdvCiv-SAS 7070 or later and not be loading; PythonDbg.log's SAS_PILOT rows say more" % (pid, timeout))
				time.sleep(0.5)
		finally:
			asked.unlink(missing_ok=True)
	state = call(pid, "ping", {}, timeout)
	state["attached"] = attached
	if state.get("inMainMenu") and not _menu_state_path(pid).is_file():
		# <!-- custom: The menu's screen, as 'start --menu' records it, so 'start --save' loads in this client instead of closing it. (Claude code Opus 5.5) -->
		read = read_menu_screen(pid)
		if read:
			_menu_state_path(pid).write_text(json.dumps({"screen": _screen_from_read(read, None)[0]}), encoding="utf-8")
	if attached:
		log_game_marker(pid, "attach", None, state)
	# <!-- custom: Placed beside its console as 'start' places a new game, only when the console opens, so a later attach leaves the windows where they are (the user's remark, 2026-12-04). (Claude code Opus 5.5) -->
	state["watch"] = settle_client_windows(pid, wait=5.0)["watch"]
	if state["watch"] and place_windows_on():
		state["layout"] = layout_clients(wait=15.0)
	return state


def detach(pid, timeout):
	# <!-- custom: Only detach removes a mailbox whose process still runs. (Claude code Opus 5.5) -->
	import shutil
	state = call(pid, "ping", {}, timeout)
	result = call(pid, "detach", {}, timeout)
	log_game_marker(pid, "detach", None, state)
	# <!-- custom: Without its mailbox the game is no longer listed as piloted. (Claude code Opus 5.5) -->
	shutil.rmtree(MAILBOX_ROOT / str(pid), ignore_errors=True)
	return result


def _hello_session(path):
	# <!-- custom: The session ID in a mailbox's hello.json, or None while it is missing or being replaced. (Claude code Opus 5.5) -->
	try:
		return json.loads(path.read_text(encoding="ascii")).get("session")
	except (OSError, ValueError):
		return None


# <!-- custom: A reason is required, and goes into the command log, so a restart is a choice one can look back on: agents kept closing Civ4 for what the open game could do (the user's idea, 2026-12-03). (Claude code Opus 5.5) -->
def close(pid, reason):
	import desktop_windows
	import run_autoplay
	error = desktop_windows.close_reason_error(reason)
	if error:
		raise SASPilotError(error)
	# <!-- custom: The note on an accepted close too, as desktop_windows.py's close now prints it: shown only on a refusal, it never reached an agent with a valid reason (the user's remark, 2026-12-10). (Claude code Opus 5.5) -->
	sys.stderr.write("note: %s\n" % desktop_windows.CLOSE_NOTE)
	_log_request(pid, "close", {"reason": reason}, {"ok": True, "result": None}, None)
	outcome = run_autoplay.close_civ4(pid)
	remove_dead_mailboxes()
	# <!-- custom: The per-run INI and the .bak Civ4 makes of it are ours; remove those no client still uses. (Claude code Fable 5.2) -->
	if not desktop_windows.civ4_processes():
		for leftover in desktop_windows.DEFAULT_CIV4_DIR.glob("SASPilot_*.ini*"):
			leftover.unlink()
	return {"civ4": outcome}


def bench(pid, command, command_args, count, timeout):
	# <!-- custom: Sends the same request count times in a row and summarizes both timings, so changes to the bridge's pace can be compared on equal terms. (Claude code Opus 5.5) -->
	round_trips = []
	game_times = []
	ticks = {}
	for _ in range(count):
		reply = request(pid, command, command_args, timeout)
		if not reply.get("ok"):
			raise SASPilotError("%s failed: %s" % (command, reply.get("error")))
		round_trips.append(reply["roundTripMs"])
		game_times.append(reply.get("gameMs", -1.0))
		ticks[reply.get("tick", "-")] = ticks.get(reply.get("tick", "-"), 0) + 1
	def summary(values):
		ordered = sorted(values)
		return {"min": ordered[0], "median": ordered[len(ordered) // 2], "mean": sum(ordered) / len(ordered), "max": ordered[-1]}
	return {"command": command, "count": count, "roundTripMs": summary(round_trips), "gameMs": summary(game_times), "servedOn": ticks}


def parse_value(text):
	# <!-- custom: key=value arguments are JSON when they parse (numbers, true, lists), plain strings otherwise, so x=12 and item=UNIT_WARRIOR both work unquoted. (Claude code Fable 5.2) -->
	# <!-- custom: A command file saved with Windows line endings left a carriage return on each last value, and the game refused "MISSION_SLEEP\r" 56 times (2026-11-28). (Claude code Opus 5.5) -->
	text = text.rstrip("\r")
	try:
		return json.loads(text)
	except ValueError:
		return text


def digest_waits(digest):
	return any(digest["todo"].get(key) for key in ("idleCities", "idleUnits", "needsResearch", "heldPopups", "diplomacy", "freeTechOwed"))


def print_digest(digest, brief, compact=True):
	# <!-- custom: Thirty turns of JSON digests took a throwaway parser to read in the fog-on playthrough (2026-11-13); --brief prints what a person would glance at: one line per message, and one listing what waits, if anything. (Claude code Opus 5.5) -->
	if not brief:
		print(json.dumps(digest, ensure_ascii=False, indent=None if compact else 1))
		return
	turn = digest["gameTurn"]
	# <!-- custom: Combat detail lines (odds, each modifier, each hit) are left out of the brief view: six fights at turn 304 of the ASOKA Huge save (2026-11-22) printed about 80 of them, while the INFO line after each fight already gives its result.
	# The full digest keeps them, with their count here. (Claude code Opus 5.5) -->
	iCombatLines = 0
	for message in digest["messages"]:
		if message["messageType"] == "MESSAGE_TYPE_COMBAT_MESSAGE":
			iCombatLines += 1
			continue
		print("T%d %s: %s" % (turn, message["messageType"].replace("MESSAGE_TYPE_", ""), message["text"]))
	if iCombatLines:
		print("T%d combat: %d detail line(s) left out; 'messages' lists them" % (turn, iCombatLines))
	for notice in digest.get("notices", []):
		print("T%d NOTICE: %s" % (turn, notice))
	todo = digest["todo"]
	waits = []
	if todo.get("needsResearch"):
		waits.append("research")
	for city in todo.get("idleCities", []):
		waits.append("city %s (id %d)" % (city["name"], city["id"]))
	for unit in todo.get("idleUnits", []):
		waits.append("unit %s %d at %d,%d" % (unit["type"], unit["id"], unit["x"], unit["y"]))
	for popup in todo.get("heldPopups", []):
		waits.append("popup %s id %d %s: %s" % (popup["type"], popup["id"], json.dumps(popup.get("about")), ",".join(popup["buttons"])))
	if todo.get("diplomacy"):
		waits.append("diplomacy screen %d with player %d (%s): %s" % (todo["diplomacy"]["screen"], todo["diplomacy"]["who"], todo["diplomacy"]["aiComment"], ",".join(todo["diplomacy"]["replies"])))
	if todo.get("freeTechOwed"):
		waits.append("free tech x%d (freetech)" % todo["freeTechOwed"])
	if waits:
		print("T%d waits: %s" % (turn, "; ".join(waits)))
	elif not digest["messages"]:
		print("T%d" % turn)
	# <!-- custom: What the game does not announce, such as an angry city or a tech a neighbour could be offered; see the bridge's 'reminders' (the user, 2026-11-14).
	# Printed only when they differ from the last turn's, as "Gilgamesh could be offered TECH_SEAFARING" came back every turn (2026-11-14). (Claude code Opus 5.5) -->
	texts = [entry["text"] for entry in digest.get("reminders", [])]
	if texts and texts != _log_context.get("lastReminders"):
		print("T%d remind: %s" % (turn, "; ".join(texts)))
	_log_context["lastReminders"] = texts
	# <!-- custom: Rivals' power against ours, as the scoreboard shows it, when it changes, so it is watched every turn as the user advised (2026-11-14): "Gilgamesh 1.22" is 1.22 times our power. (Claude code Opus 5.5) -->
	power = ", ".join(["%s %d.%03d" % (entry["name"], entry["ratioPerMille"] / 1000, entry["ratioPerMille"] % 1000) for entry in digest.get("power", [])])
	if power and power != _log_context.get("lastPower"):
		print("T%d power: %s" % (turn, power))
	_log_context["lastPower"] = power
	if digest.get("skippedLastTurn"):
		print("T%d skipped last turn: %s" % (turn, json.dumps(digest["skippedLastTurn"], ensure_ascii=False)))


def main():
	parser = argparse.ArgumentParser(description="Read and drive a running Civ4 (AdvCiv-SAS) through SASPilot. Examples: SASPilotClient.py start --map Pangaea; SASPilotClient.py help; SASPilotClient.py units; SASPilotClient.py move unit=3 x=10 y=12; SASPilotClient.py py \"game.getGameTurn()\"; SASPilotClient.py endturn; SASPilotClient.py close")
	parser.add_argument("--pid", type=int, help="the Civ4 process to talk to; optional while exactly one piloted client runs")
	parser.add_argument("--timeout", type=float, default=None, help="seconds to wait for the reply (default 60; 600 for start and wait)")
	parser.add_argument("--compact", action="store_true", help="print JSON on one line")
	parser.add_argument("--map", help="start: map script name without .py")
	parser.add_argument("--world-size", help="start: e.g. WORLDSIZE_STANDARD")
	parser.add_argument("--resolution", type=int, nargs=2, metavar=("WIDTH", "HEIGHT"), help="start: run the game at this resolution, such as 1920 1080, in this run's INI only")
	parser.add_argument("--speed", help="start: e.g. GAMESPEED_NORMAL")
	parser.add_argument("--handicap", help="start: e.g. HANDICAP_NOBLE")
	parser.add_argument("--era", help="start: the starting era, e.g. ERA_MODERN or Modern")
	parser.add_argument("--fixed-seeds", action="store_true", help="start: SyncRandSeed and MapRandSeed 1, for a repeatable new game")
	parser.add_argument("--save", help="start: load this save instead of starting a new game; a WorldBuilder scenario (.CivBeyondSwordWBSave) stops at its first setup step, for setup and menugo")
	parser.add_argument("--menu", action="store_true", help="start: stop at the main menu, where SASPilot serves ping, help, role, fog, pyerrors, py, setup, types, pedia and info; 'start --save' then closes it and launches the save")
	parser.add_argument("--fog", action="store_true", help="start: switch fog on once the game runs, so replies show only what the player knows, as for a playthrough; a new client starts with fog off")
	parser.add_argument("--role", choices=("play", "assist", "all"), help="start: the session's role, locked until Civ4 closes; play allows only what a player sees and does, facts only (fog on; py, the WorldBuilder, fog=0, other teams' player= and 'advise' refused); assist adds advice; default all")
	# <!-- custom: --no-watch was removed on 2026-11-14 so every client has its console (see start()); an old command line with it now fails loudly rather than hiding the console. (Claude code Opus 5.5) -->
	parser.add_argument("--watch", action="store_true", help="start: SASPilotConsole always opens (SASPilotConsole.py --window) beside the new Civ4, Civ4 at its own size top-left and the console filling the rest, and any later command reopens it if it was closed; kept so older command lines still run. SAS_PILOT_CONSOLE_ON in Assets/Python/SASSessionTunables.py switches it")
	parser.add_argument("--watch-slots", type=int, default=1, help="start --watch: bands to split the monitor into, one per client (2 for two clients)")
	parser.add_argument("--watch-slot", type=int, default=1, help="start --watch: this client's band, from the top")
	parser.add_argument("--layout", choices=("gathered", "split", "watch"), help="start: watch (the game borderless on monitor 1, the console on monitor 2's right half; the default with --role play, one client and two monitors); start --multiple: gathered (both clients on one monitor, games next to each other, consoles below) or split (one client per monitor); default gathered for two clients, else split; a layout the monitors do not fit falls back to one band per client; a client reused to load --save keeps its windows unless --layout is given")
	parser.add_argument("--multiple", action="store_true", help="start: allow other Civ4 clients and pass Civ4's 'multiple' argument")
	parser.add_argument("--timing", action="store_true", help="print the request's roundTripMs and gameMs on stderr")
	parser.add_argument("--count", type=int, default=20, help="bench: how many requests to send")
	parser.add_argument("--no-wait", action="store_true", help="endturn: return at once instead of waiting for the active player's next turn; menu path=: return without waiting for the load")
	parser.add_argument("--turns", type=int, default=1, help="endturn: end up to this many turns, stopping early at a turn where something waits for orders (as 'todo' lists it); prints each turn's digest as one line")
	parser.add_argument("--note", help="the reason for this command, written with it in the command log (Logs/SASPilot_<start>_<pid>.jsonl) that SASPilotConsole.py follows; note=... among the arguments does the same, except for 'py'")
	parser.add_argument("--operator", help="who sends the commands, e.g. \"Claude Code Opus 5.5\", written on each command-log row; default SAS_PILOT_OPERATOR. 'operator joined' and 'operator left' mark the start and end of a turn at the controls")
	parser.add_argument("--brief", action="store_true", help="endturn: print each turn's digest as short text lines (turn, messages, what waits) instead of JSON")
	parser.add_argument("command", help="start (warns of recommended settings not set; check prints them), attach (join a game started without SASPilot; detach leaves it), list, menutree [screen=NAME] [at=NAME] (the main menu as a nested tree from civ4_ui_map.json, or one screen's controls and where each leads, and the screen shown, read from the EXE's memory, else the one menugo last reached; at= records the screen after moving by hand, for an EXE whose screens are not read), menuscreen (the main-menu screen the EXE shows, read from its memory, with the Simple Game's option page), menugo SCREEN.CONTROL or to=SCREEN (click a menu control by name, or every one on the way to a screen, then report the menu or game state, and the whole setup on reaching Custom Game), menuload SAVE or folder=NAME row=N (load a save from any folder through the menu's Load Game dialog, in the same client, by typing its full path; row from 'saves', counted when menuload runs, so a save written since can shift it, and the reply names the file loaded), saves [folder=single|auto|multi|hotseat|pbem|pitboss|PATH] [match=TEXT] (a folder's saves newest first, as the Load Game dialog lists them, with rows for menuload; needs no client), menutype SCREEN.FIELD text=TEXT (type into a menu text field the UI map marks, such as lan_lobby.name), menupick SCREEN.LIST name=NAME (pick a list row by name, a scenario or a scenario's civilization, checked through the setup the click writes), layout (each running client and its SASPilotConsole in a band of its own, oldest on top), wait, close reason=TEXT (ends Civ4; usually unnecessary, as a save, resolution or screen changes in the open game), operator joined|left|list (mark the --operator taking or leaving the controls in the command log; list them all with their times), review (this session's errors and its 'py' snippets grouped, most repeated first), health (SASPilot's own state and its problems in one reply), leave (click through diplomacy screens that only inform; stops at one with a choice), park (every idle group gets a standing order: Workers automated, others fortified or else asleep), shot out=<path> (Civ4's own screenshot of the game area, as Print Screen takes it, into ScreenShots and copied to out; window=1 draws the window without needing focus), closeerrors (closes the Python error dialogs open in the window), uiwheel clicks=N [widget=] (the mouse wheel over a list, table or scroll panel), uiscrollbar dir=up|down|left|right [step=line|page|end] [count=N] [widget=] (scroll a list, table or scroll panel by its own scrollbar, for panels that take no wheel), price with= take=[...] give=[...] [accept=1] (an AI's counter-offer; nothing agreed unless accept=1), bench <command> [key=value...], or a bridge command ('help' lists them)")
	parser.add_argument("arguments", nargs="*", help="key=value pairs; for 'py', the code itself, '-' for stdin or @file")
	args = parser.parse_args()
	# <!-- custom: note= on any command is the agent's reason for it: taken out here, so the game never sees it, and written with the command's log line for the watcher and later review. (Claude code Opus 5.5) -->
	kept = []
	for item in args.arguments:
		if item.startswith("note=") and args.command != "py":
			_log_context["note"] = item[5:]
		else:
			kept.append(item)
	args.arguments = kept
	if args.note:
		_log_context["note"] = args.note
	_set_operator(args.operator)
	# <!-- custom: Whoever sends a command names themselves, an agent with its exact model and a person likewise, so the command log and console show who sent each one alike.
	# Before, an unnamed agent was logged by its kind alone, as Claude Code Opus 5.5 was through a whole session, and a person not at all (the user, 2026-12-01). (Claude code Opus 5.5) -->
	if not (args.operator or os.environ.get("SAS_PILOT_OPERATOR")):
		print("SASPilot: name yourself with SAS_PILOT_OPERATOR or --operator, an agent with its exact model (such as \"Claude Code Opus 5.5\"), a person by name; commands are refused without it, so the command log and console show who sent each one", file=sys.stderr)
		return 2
	_log_context["command"] = args.command
	# <!-- custom: City and leader names can hold characters the Windows console code page lacks. (Claude code Fable 5.2) -->
	sys.stdout.reconfigure(encoding="utf-8", errors="replace")
	reply_bytes = 0
	try:
		if args.command == "start":
			if args.timeout is None:
				args.timeout = 600.0
			result = start(args)
		elif args.command == "check":
			print_settings_check()
			return 0
		elif args.command == "attach":
			result = attach(args.pid, args.timeout or 60.0)
		elif args.command == "list":
			result = live_mailboxes()
		elif args.command == "saves":
			# <!-- custom: Needs no client: the list is read from the disk, for the main menu's Load Game dialog and for 'menu path=' in a game alike (2026-12-03). (Claude code Opus 5.5) -->
			saves_args = dict(item.split("=", 1) for item in args.arguments)
			unknown = set(saves_args) - set(("folder", "match"))
			if unknown:
				raise SASPilotError("saves takes folder= (%s, a path under Saves or an absolute one) and match=TEXT; not %s" % (", ".join(SAVE_FOLDERS), ", ".join(sorted(unknown))))
			result = list_saves(saves_args.get("folder", "single"), saves_args.get("match"))
		elif args.command == "layout":
			# <!-- custom: preset= picks gathered or split; without it, gathered for two clients and split otherwise. (Claude code Opus 5.5) -->
			layout_args = dict(item.split("=", 1) for item in args.arguments)
			import SASPilotConsole
			if layout_args.get("preset") not in (None,) + SASPilotConsole.LAYOUTS:
				raise SASPilotError("layout preset= takes %s" % ", ".join(SASPilotConsole.LAYOUTS))
			result = layout_clients(layout=layout_args.get("preset"))
		else:
			pid = pick_pid(args.pid)
			if args.command != "close":
				ensure_watcher(pid)
			if args.command == "close":
				result = close(pid, dict(item.split("=", 1) for item in args.arguments).get("reason"))
			elif args.command == "detach":
				result = detach(pid, args.timeout or 60.0)
			elif args.command == "wait":
				result = wait_for_turn(pid, args.timeout or 600.0)
			elif args.command == "leave":
				result = leave_screens(pid, args.timeout or 60.0)
			elif args.command == "park":
				result = park_idle(pid, args.timeout or 60.0)
			elif args.command == "shot":
				shot_args = {}
				for item in args.arguments:
					key, value = item.split("=", 1)
					shot_args[key] = value
				# <!-- custom: window=1 has the window draw itself, as when Print Screen cannot get the focus, so a shot needs neither the pointer nor the user's pause (2026-12-03). (Claude code Opus 5.5) -->
				if shot_args.get("window") == "1":
					result = print_window_shot(pid, shot_args.get("out"))
				else:
					result = take_screenshot(pid, shot_args.get("out"), args.timeout or 20.0)
			elif args.command == "menutree":
				tree_args = dict(item.split("=", 1) for item in args.arguments)
				result = menu_tree(pid, tree_args.get("screen"), tree_args.get("at"))
			elif args.command == "menuscreen":
				# <!-- custom: The main-menu screen the EXE shows, read from its memory (read_menu_screen), with the record menugo keeps beside it; null for an EXE whose table civ4_menu_screens.json lacks. (Claude code Opus 5.5) -->
				read = read_menu_screen(pid)
				record = json.loads(_menu_state_path(pid).read_text(encoding="utf-8")).get("screen") if _menu_state_path(pid).is_file() else None
				screen, screen_is = _screen_from_read(read, record) if read else (None, None)
				result = {"screen": screen, "screenIs": screen_is, "record": record}
				if read:
					result.update(dict((key, read[key]) for key in ("build", "vtable", "candidates", "pythonScreen")))
					if "simple_game_3_map_option" in read["candidates"]:
						result["optionPage"] = read["optionPage"]
						result["option"] = _option_shown(pid, read["optionPage"], args.timeout or 20.0)
			elif args.command == "menuload":
				# <!-- custom: folder= row= picks a save from the 'saves' list without typing its name, as the user asked on 2026-12-03; row 0 is the newest, such as the latest autosave with folder=auto row=0. (Claude code Opus 5.5) -->
				load_args = dict(item.split("=", 1) for item in args.arguments if "=" in item)
				if load_args and set(load_args) == set(("folder", "row")) and len(args.arguments) == 2:
					save = save_at_row(load_args["folder"], int(load_args["row"]))
				elif len(args.arguments) == 1 and not load_args:
					save = resolve_save(args.arguments[0])
				else:
					raise SASPilotError("menuload takes one save, a name in Saves/single or a path, or folder=NAME row=N from 'saves'")
				if not save.is_file():
					raise SASPilotError("save not found: %s" % save)
				result = menu_load(pid, save, args.timeout or 600.0)
			elif args.command == "menupick":
				if len(args.arguments) != 2 or not args.arguments[1].startswith("name="):
					raise SASPilotError("menupick takes SCREEN.LIST name=NAME, such as hot_seat_scenario_list.list name=Earth1000AD")
				result = menu_pick(pid, args.arguments[0], args.arguments[1][5:], args.timeout or 60.0)
			elif args.command == "menutype":
				if len(args.arguments) != 2 or not args.arguments[1].startswith("text="):
					raise SASPilotError("menutype takes SCREEN.FIELD text=TEXT, such as lan_lobby.name text=Agent")
				result = menu_type(pid, args.arguments[0], args.arguments[1][5:], args.timeout or 60.0)
			elif args.command == "menugo":
				if len(args.arguments) != 1:
					raise SASPilotError("menugo takes one SCREEN.CONTROL, such as main_menu.single_player, or to=SCREEN")
				if args.arguments[0].startswith("to="):
					result = menu_walk(pid, args.arguments[0][3:], args.timeout)
				else:
					result = menu_go(pid, args.arguments[0], args.timeout)
			elif args.command == "health":
				result = health(pid, args.timeout or 60.0)
			elif args.command == "review":
				result = review(pid)
			elif args.command == "operator":
				# <!-- custom: 'operator left' writes the closing row an agent cannot leave by just stopping, so the log shows who stopped piloting and when; 'operator joined' writes the opening row without a game command. (Claude code Opus 5.5) -->
				event = (args.arguments or ["joined"])[0]
				if event == "list":
					result = list_operators(pid)
				elif event not in ("joined", "left"):
					raise SASPilotError("operator takes 'joined', 'left' or 'list', not %r" % event)
				elif not _log_context["operator"]:
					raise SASPilotError("operator needs --operator \"<agent> <model>\" or SAS_PILOT_OPERATOR")
				else:
					written = _log_request(pid, "operator", {"event": event, "operator": _log_context["operator"]}, {"ok": True, "result": None}, None, kind="operator")
					# <!-- custom: The marker is this command's whole purpose, so say whether it reached the log; SAS_PILOT_LOG=0 or a failed write give written false (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
					result = {"operator": _log_context["operator"], "session": _log_context["session"], "event": event, "written": bool(written)}
			elif args.command == "price":
				price_args = {}
				for item in args.arguments:
					key, value = item.split("=", 1)
					price_args[key] = parse_value(value)
				result = ask_price(pid, price_args, args.timeout or 60.0)
			elif args.command == "closeerrors":
				result = close_error_dialogs(pid, args.timeout or 60.0)
			elif args.command == "uiwheel":
				result = scroll_wheel(pid, dict(item.split("=", 1) for item in args.arguments), args.timeout or 60.0)
			elif args.command == "uiscrollbar":
				result = scroll_bar(pid, dict(item.split("=", 1) for item in args.arguments), args.timeout or 60.0)
			elif args.command == "resolution":
				resolution_args = {}
				for item in args.arguments:
					key, value = item.split("=", 1)
					resolution_args[key] = value
				result = set_resolution(pid, resolution_args, args.timeout or 60.0)
			elif args.command == "bench":
				if not args.arguments:
					raise SASPilotError("bench needs a command, e.g. SASPilotClient.py bench ping")
				bench_args = {}
				for item in args.arguments[1:]:
					key, value = item.split("=", 1)
					bench_args[key] = parse_value(value)
				result = bench(pid, args.arguments[0], bench_args, args.count, args.timeout or 60.0)
			else:
				if args.command == "py":
					code = " ".join(args.arguments)
					if code == "-":
						code = sys.stdin.read()
					elif code.startswith("@"):
						code = Path(code[1:]).read_text(encoding="utf-8")
					command_args = {"code": code}
				else:
					command_args = {}
					for item in args.arguments:
						if "=" not in item:
							raise SASPilotError("expected key=value, got %r" % item)
						key, value = item.split("=", 1)
						command_args[key] = parse_value(value)
				# <!-- custom: Loading a save waits until that game is ready, unless --no-wait; see load_game. (Claude code Opus 5.5) -->
				# <!-- custom: 'save' too, so a bare name saves where 'start --save' and 'menu path=' find it; it took only a full path (2026-11-13). (Claude code Opus 5.5) -->
				if args.command in ("menu", "save") and command_args.get("path"):
					command_args["path"] = str(resolve_save(command_args["path"]))
				if args.command == "wbgame":
					# <!-- custom: A bare name is a scenario in Saves/WorldBuilder, where the game's own menu looks for them. (Claude code Opus 5.5) -->
					if command_args.get("save"):
						path = Path(str(command_args["save"]))
						if not path.suffix:
							path = path.with_suffix(".CivBeyondSwordWBSave")
						if path.parent == Path("."):
							path = Path(MAILBOX_ROOT).parent / "Saves" / "WorldBuilder" / path
						command_args["save"] = str(path)
				if args.command == "menu" and command_args.get("path") and not args.no_wait:
					result = load_game(pid, command_args["path"], args.timeout or 600.0)
					print(json.dumps(result, indent=None if args.compact else 1, ensure_ascii=False))
					return 0
				if args.command == "menu" and command_args.get("path"):
					check_save_mod(Path(command_args["path"]))
				# <!-- custom: With --turns the first turn was ended before anything was checked, so a batch could start by skipping a waiting unit or popup (Codex's review); now nothing is ended while something waits, and the digest says what. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
				if args.command == "endturn" and args.turns > 1:
					digest = call(pid, "turn", {}, 60.0)
					if digest_waits(digest):
						print_digest(digest, args.brief, True)
						return 0
				reply = request(pid, args.command, command_args, args.timeout or 60.0)
				if args.timing:
					print("roundTripMs=%f gameMs=%s servedOn=%s" % (reply["roundTripMs"], reply.get("gameMs"), reply.get("tick")), file=sys.stderr)
				if not reply.get("ok"):
					print(error_text(reply), file=sys.stderr)
					return 1
				result = reply.get("result")
				reply_bytes = reply["replyBytes"]
				# <!-- custom: Back once the main menu is up, so a following 'menugo' finds it. (Claude code Opus 5.5) -->
				if args.command == "menu" and not args.no_wait:
					deadline = time.time() + (args.timeout or 60.0)
					while not _at_main_menu(pid):
						if time.time() > deadline:
							raise SASPilotError("the main menu did not come up")
						time.sleep(0.5)
					result = {"inMainMenu": True}
				if args.command == "endturn" and not args.no_wait:
					# <!-- custom: endturn first printed the ping of the new turn; a person then sees the turn's events and what waits, so print the game's 'turn' digest instead, with what the ended turn skipped (fog-on playthrough, 2026-11-13). (Claude code Opus 5.5) -->
					skipped = result.get("skipped")
					wait_for_turn(pid, args.timeout or 600.0, after_turn=result["gameTurn"])
					result = call(pid, "turn", {}, 60.0)
					if skipped:
						result["skippedLastTurn"] = skipped
					# <!-- custom: Playing the fog-on game, most turns needed nothing but End Turn, one call each, until a unit or city wanted orders; --turns repeats it as a person presses End Turn until something waits, printing the turns passed as single lines. (Claude code Opus 5.5) -->
					for _ in range(args.turns - 1):
						if digest_waits(result):
							break
						print_digest(result, args.brief, True)
						reply = request(pid, "endturn", {}, args.timeout or 60.0)
						if not reply.get("ok"):
							raise SASPilotError(reply.get("error"))
						wait_for_turn(pid, args.timeout or 600.0, after_turn=reply["result"]["gameTurn"])
						result = call(pid, "turn", {}, 60.0)
				# <!-- custom: 'autoplay turns=N' returned at once, so an agent polled the game to know when the AI had played the turns: 10 turns of the ASOKA save were waited for with a 20-second loop, which looked stuck to the user, who suggested SASPilot tell when it is done (2026-12-05).
				# It now waits as 'wait' does and gives the 'turn' digest of the turn it hands back; --no-wait returns at once, and turns=0, which stops autoplay, does not wait. (Claude code Opus 5.5) -->
				if args.command == "autoplay" and not args.no_wait and result.get("autoPlayTurns"):
					wait_for_turn(pid, args.timeout or 1800.0)
					result = call(pid, "turn", {}, 60.0)
				# <!-- custom: The last digest was printed indented while the earlier ones were single lines (Codex's review); print every digest of a --turns batch alike. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
				if args.command == "endturn" and not args.no_wait and (args.brief or args.turns > 1):
					print_digest(result, args.brief, True)
					return 0
				if args.command == "py" and isinstance(result, dict):
					# <!-- custom: Show what the code printed as text, then its value. (Claude code Fable 5.2) -->
					if result.get("output"):
						sys.stdout.write(result["output"])
						if not result["output"].endswith("\n"):
							sys.stdout.write("\n")
					result = result.get("result")
					if result is None:
						return 0
	except SASPilotError as error:
		print("SASPilot: %s" % error, file=sys.stderr)
		# <!-- custom: A failure the client raised after the game had answered, such as 'resolution' finding the keep dialog gone before it could press Enter, went to stderr only, so the console, which shows the command log, did not show it (the user, who had moved the mouse during that switch, 2026-11-28).
		# It is logged as an error row of the command, unless a row of this invocation already holds an error. (Claude code Opus 5.5) -->
		if _log_context.get("pid") and not _log_context.get("errorLogged"):
			_log_request(_log_context["pid"], args.command, {}, None, "client: %s" % error)
		remind(args, True)
		return 1
	remind(args, False)
	orjson = None
	if reply_bytes >= ORJSON_MIN_BYTES:
		orjson = load_orjson()
	if orjson is not None:
		# <!-- custom: orjson indents by 2 rather than 1; see ORJSON_MIN_BYTES. (Claude code Opus 5.5) -->
		sys.stdout.flush()
		sys.stdout.buffer.write(orjson.dumps(result, option=0 if args.compact else orjson.OPT_INDENT_2) + b"\n")
		return 0
	if args.compact:
		print(json.dumps(result, ensure_ascii=False))
	else:
		# <!-- custom: format_json, as the console uses, gives one item per line. (Claude code Opus 5.5) -->
		sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "LLM_Helpers" / "formatting"))
		from json_format import format_json
		print(format_json(result, 1, REPLY_LINE_CHARS))
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
