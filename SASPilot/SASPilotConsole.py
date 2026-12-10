#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Follows a SASPilot command log (Logs/SASPilot_<processStartUtc>_<pid>.jsonl, written by SASPilotClient.py) like tail -f, one readable line per command, so a person can watch an agent play in a terminal tab, as a game console shows commands scroll by (the user's idea, 2026-11-14).
# By default only actions are shown, with their turn and the agent's note=; --all adds the reads, which are most of the commands. (Claude code Opus 5.5) -->

# <!-- custom: argparse reads the options, json the log lines, subprocess and sys open the --window console, time the polling, Path the log folder. (Claude code Opus 5.5) -->
import argparse
from importlib import import_module
import json
# <!-- custom: os for the console's own PID, written to <log>.watch. (Claude code Opus 5.5) -->
import os
# <!-- custom: re strips the colour codes from the console's text log. (Claude code Opus 5.5) -->
import re
import subprocess
import sys
import time
from pathlib import Path

# <!-- custom: format_json from the formatting helpers lays out results as the UI map files are. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "LLM_Helpers"))
# <!-- custom: desktop_windows for --window, from LLM_Helpers/desktop since 2026-11-15. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "LLM_Helpers" / "desktop"))
# <!-- custom: civ4_paths, in LLM_Helpers/lib, holds the Civ4 user folder, spelled out in eight scripts until 2026-12-02. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "LLM_Helpers" / "lib"))
import civ4_paths
format_json = import_module("formatting.json_format").format_json
# <!-- custom: console_colors, from the same folder, holds the shared palette and to_html for --html. (Claude code Opus 5.5) -->
console_colors = import_module("formatting.console_colors")

# <!-- custom: The same folder saspilot.LOGS_DIR names, computed here so the watcher starts without importing the client. (Claude code Opus 5.5) -->
LOGS_DIR = civ4_paths.LOGS_DIR


def newest_log(pid):
	# <!-- custom: With a running client, its own log, named by its start time as saspilot.log_path names it: the newest file of a PID could belong to an earlier process that had the same PID (Codex's review).
	# None until that log exists. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if pid:
		ticks = process_instance(pid)
		if ticks is not None:
			started = time.strftime("%Y%m%dT%H%M%S", time.gmtime(ticks / 10000000.0 - 11644473600))
			own = LOGS_DIR / ("SASPilot_%s_%d.jsonl" % (started, pid))
			return own if own.exists() else None
	pattern = "SASPilot_*_%d.jsonl" % pid if pid else "SASPilot_*.jsonl"
	logs = sorted(LOGS_DIR.glob(pattern), key=lambda path: path.stat().st_mtime)
	return logs[-1] if logs else None


def process_instance(pid):
	# <!-- custom: The running process's creation time (FILETIME ticks), or None when it has ended or cannot be opened: the PID alone could be reused by a new process, which would keep the watcher on a dead client's log (Codex's review), so the watcher compares this value with the one it saw at start.
	# STILL_ACTIVE is 259. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	import ctypes
	from ctypes import wintypes
	kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
	kernel32.OpenProcess.restype = wintypes.HANDLE
	handle = kernel32.OpenProcess(0x1000, False, pid)
	if not handle:
		return None
	try:
		code = wintypes.DWORD()
		if not kernel32.GetExitCodeProcess(handle, ctypes.byref(code)) or code.value != 259:
			return None
		times = [wintypes.FILETIME() for _ in range(4)]
		if not kernel32.GetProcessTimes(handle, *[ctypes.byref(t) for t in times]):
			return None
		return (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
	finally:
		kernel32.CloseHandle(handle)


def short(value, limit):
	# <!-- custom: limit 0 keeps the whole text: the user found results and arguments cut with "..." in the console and wanted them whole by default, cutting only for those who prefer it (2026-11-14).
	# The log itself keeps at most saspilot.LOG_RESULT_CHARS of a result. (Claude code Opus 5.5) -->
	text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, separators=(",", ":"))
	if limit <= 0 or len(text) <= limit:
		return text
	return text[:limit - 3] + "..."


# <!-- custom: Colors for the human view, so an error stands out among hundreds of lines: errors red and game and operator banners yellow, then, by the user's choice the same day, results sky blue, the agent's notes bright white, then bold orchid when the user asked for them to stand out, and 'py' code light green (2026-11-14).
# Off unless main enables them for a console; the log itself stays plain JSON.
# The palette lives in formatting/console_colors.py, shared with other helpers at the user's request. (Claude code Opus 5.5) -->
_style = {}


def _learn_operator(record):
	# <!-- custom: An operator's number, from its operator row, keyed as saspilot._log_request keys it: by session when there is one, else by name. (Claude code Opus 5.5) -->
	args = record.get("args") or {}
	if args.get("number"):
		_style.setdefault("numbers", {})[args.get("session") or args.get("operator")] = args["number"]


def _operator_number(record):
	return _style.get("numbers", {}).get(record.get("operatorSession") or record.get("operator"), "-")


def _count(record, kind):
	# <!-- custom: "#00013 (op6)": one number per kind that rises down the screen, then the operator.
	# The first per-operator form, "6.3" for operator 6's third note, restarted at 1 for each operator, so the numbers did not rise down the screen, which the user read as backward (2026-11-14); each line already names its operator in the op column.
	# Zero-padded to five digits, as the request numbers are, so the numbers sort and grep exactly ("why #00013" does not also match #000130), the user's idea.
	# The operator rows read before the watcher's start (see main) give the numbers of operators that joined earlier. (Claude code Opus 5.5) -->
	_style[kind] = _style.get(kind, 0) + 1
	return "#%05d (op%s)" % (_style[kind], _operator_number(record))


def paint(text, role):
	return console_colors.paint(text, role)


class TextLogTee:
	# <!-- custom: Passes each write to the console as before and to the console's text log without its colour codes; a failed log write never stops the console. (Claude code Opus 5.5) -->
	# <!-- custom: The log is written first, so a console whose host has gone, whose write raises, still leaves its text, a traceback included, in the log (Codex's review, 2026-11-28).
	# paused skips the log while a reopened console replays rows the log already holds. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	COLOUR_CODES = re.compile(r"\x1b\[[0-9;]*m")

	def __init__(self, stream, log, paused=False):
		self.stream = stream
		self.log = log
		self.paused = paused

	def write(self, text):
		if not self.paused:
			try:
				self.log.write(self.COLOUR_CODES.sub("", text))
				self.log.flush()
			except (OSError, ValueError):
				pass
		self.stream.write(text)

	def flush(self):
		self.stream.flush()

	def __getattr__(self, name):
		return getattr(self.stream, name)


# <!-- custom: A colour code or one visible character, for wrap_line. (Claude code Opus 5.5) -->
_WRAP_TOKENS = re.compile(r"\x1b\[[0-9;]*m|.", re.S)


def wrap_line(line, width):
	# <!-- custom: One console line cut into pieces of at most width visible characters, at the last space, or after the last comma or closing bracket, with each further piece indented under the line's own indent plus four and its colour opened again.
	# Why: the console window broke long lines at its edge by character, so "-role" read "-" and "role" on two lines, "weHaveTheyLack" was split after its T, and each piece restarted at column 0, outside the line's indent (the user's screenshot, 2026-11-28: "columns clopping"). (Claude code Opus 5.5) -->
	tokens = _WRAP_TOKENS.findall(line)
	chars = [token for token in tokens if not token.startswith("\x1b")]
	if width <= 20 or len(chars) <= width:
		return [line]
	plain = "".join(chars)
	indent = min(len(plain) - len(plain.lstrip(" ")), width // 3) + 4
	pieces = []
	colour = ""
	current = []
	visible = 0
	available = width
	spaceAt = None
	commaAt = None
	for token in tokens:
		if token.startswith("\x1b"):
			colour = "" if token == console_colors.RESET else token
			current.append(token)
			continue
		# <!-- custom: A space that would start a continuation is dropped: after a cut with no space before it, the space after it made an empty piece. (Claude code Opus 5.5) -->
		if token == " " and pieces and visible == 0:
			continue
		current.append(token)
		visible += 1
		# <!-- custom: Not at a space of the line's own indent, which made an empty first piece when a long word followed it (Codex reproduced it, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if token == " " and not (not pieces and visible <= len(plain) - len(plain.lstrip(" "))):
			spaceAt = (len(current), colour, visible)
		elif token in ",]}":
			commaAt = (len(current), colour, visible)
		if visible >= available:
			# <!-- custom: A space in the piece's second half first, so a tech's [holders] list stays whole where it can, then a comma or closing bracket; with neither, such as a long path, it is cut where it is full. (Claude code Opus 5.5) -->
			breakAt = (spaceAt and spaceAt[2] * 2 >= available and spaceAt) or commaAt or spaceAt
			(cut, cutColour) = (breakAt or (len(current), colour, visible))[:2]
			head = "".join(current[:cut]).rstrip(" ")
			pieces.append(head + (cutColour and console_colors.RESET or ""))
			rest = current[cut:]
			while rest and rest[0] == " ":
				rest = rest[1:]
			current = [" " * indent, cutColour] + rest
			visible = len([token for token in rest if not token.startswith("\x1b")])
			available = width - indent
			spaceAt = None
			commaAt = None
	# <!-- custom: The last piece only with text in it: a continuation that ended exactly at the edge left a line of indent alone (Codex reproduced it). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if [token for token in current if not token.startswith("\x1b") and token.strip()]:
		pieces.append("".join(current))
	return pieces


class WrapStream:
	# <!-- custom: Wraps each line written to the console window at its current width with wrap_line; the text log, written before this stream, keeps the lines whole. (Claude code Opus 5.5) -->
	def __init__(self, stream):
		self.stream = stream

	def write(self, text):
		# <!-- custom: shutil asks the console its width at each write, so a resized window wraps at its new width; one column less, as Windows moves the cursor down by itself after a full line, which with the newline left a blank line. (Claude code Opus 5.5) -->
		import shutil
		width = shutil.get_terminal_size((0, 0)).columns - 1
		self.stream.write("\n".join(["\n".join(wrap_line(line, width)) for line in text.split("\n")]))

	def flush(self):
		self.stream.flush()

	def __getattr__(self, name):
		return getattr(self.stream, name)


# <!-- custom: The console's text log once it is open, for the watchdog, which starts before it (see start_client_watchdog). (Claude code Opus 5.5) -->
_WATCHDOG_LOG = [None]


def start_client_watchdog(pid, instance):
	# <!-- custom: On 2026-11-28 a console stayed open 2 hours after its Civ4 (34728) had closed, beside the new client's console, so the user saw two: its title read "Sélection SASPilotConsole", as a click had selected text, and Windows' QuickEdit pauses a console's output while text is selected, so the main loop's "the watcher stops" print blocked (no CPU, its thread waiting) and the exit after it never came.
	# This thread checks every 5 s and ends the process without writing to the console, so a paused console still closes with its client; its reason goes to the text log only.
	# Selecting text stays possible, to copy a row.
	# It starts before the console's first write, as an early print could stall on a selection too (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	import threading

	def watch():
		while True:
			time.sleep(5.0)
			if instance is None or process_instance(pid) != instance:
				# <!-- custom: Give the main loop's own message a moment to print first while the console is not paused. (Claude code Opus 5.5) -->
				time.sleep(12.0)
				text_log = _WATCHDOG_LOG[0]
				if text_log is not None:
					try:
						text_log.write("=== %s Civ4 process %d has ended; the watcher stops (watchdog) ===\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), pid))
						text_log.flush()
					except (OSError, ValueError):
						pass
				os._exit(0)

	thread = threading.Thread(target=watch, name="client-watchdog")
	thread.daemon = True
	thread.start()


def emit(text):
	# <!-- custom: A line for the console, or for the page when --html collects them. (Claude code Opus 5.5) -->
	if "html" in _style:
		_style["html"].append(text)
	else:
		print(text, flush=True)


def format_record(record, width, pretty=False, max_lines=40, inline_width=140):
	# <!-- custom: The row SASPilotClient.py writes when a game starts or is loaded, shown as a banner so each game's commands are set apart; see saspilot.log_game_marker. (Claude code Opus 5.5) -->
	# <!-- custom: Banners begin with the row's time like other lines: an operator can join long before its first action or leave long after its last, which the banner alone did not show (the user, 2026-11-14). (Claude code Opus 5.5) -->
	when = "%-12s " % record.get("utc", "")[11:23].rstrip("Z")
	if record.get("kind") == "game":
		args = record.get("args") or {}
		banner = when + "=== game %s: %s (map %s, turn %s) ===" % (args.get("event"), args.get("save") or "new game", args.get("map"), args.get("gameTurn"))
		# <!-- custom: Told apart from a game SASPilot started (the user's question, 2026-12-04). (Claude code Opus 5.5) -->
		if args.get("event") in ("attach", "detach"):
			what = {"attach": "attached to a Civ4 already running", "detach": "detached; Civ4 goes on without SASPilot"}[args["event"]]
			banner = when + "=== %s (map %s, turn %s) ===" % (what, args.get("map"), args.get("gameTurn"))
		# <!-- custom: The recommended-settings check that 'start' runs, so the console shows it too; rows from before it was added carry none. (Claude code Opus 5.5) -->
		if args.get("settingsError"):
			banner += "\n    " + paint("settings check failed: " + args["settingsError"], "error")
		elif args.get("settingsChecked") is not None:
			unset = args.get("settingsNotSet") or []
			settings = "settings: %d recommended, %s" % (args["settingsChecked"], unset and "%d not set: %s" % (len(unset), ", ".join(unset)) or "all set")
			banner += "\n    " + (unset and paint(settings, "error") or settings)
		return paint(banner, "banner")
	# <!-- custom: The row SASPilotClient.py writes when an operator first sends a command to this client, or says it leaves; see saspilot._log_request. (Claude code Opus 5.5) -->
	if record.get("kind") == "operator":
		args = record.get("args") or {}
		# <!-- custom: The session's first 8 characters tell two sessions of one agent apart, as a Claude Code session ID begins its log's file name. (Claude code Opus 5.5) -->
		session = args.get("session")
		# <!-- custom: Operators present, counted from the join and leave rows in order, as the user asked for the current total on each operator row (2026-11-14); an operator that just stops still counts as present. (Claude code Opus 5.5) -->
		present = _style.setdefault("present", {})
		present[session or args.get("operator")] = args.get("event") != "left"
		_learn_operator(record)
		args = dict(args)
		args["total"] = "%s, %d present" % (args.get("total") or len(present), len([key for key in present if present[key]]))
		return paint(when + "=== operator %s %s: %s%s%s ===" % (args.get("number") or "?", args.get("event"), args.get("operator"), session and " (session %s)" % session[:8] or "", args.get("total") and ", operators: %s" % args["total"] or ""), "banner")
	turn = record.get("turn")
	# <!-- custom: The UTC time of day to the millisecond, as SASPilotClient.py writes it; older lines written to the second show without one. (Claude code Opus 5.5) -->
	# <!-- custom: T<turn>-<n>, the request's number within its turn, which SASPilotClient.py writes; lines from before the numbering show T<turn> alone. (Claude code Opus 5.5) -->
	# <!-- custom: The turn zero-padded to four digits, T0068, so lines sort and grep by turn ("T0068-" matches turn 68 only, not 680), the user's idea (2026-11-14); four as a Marathon game passes 1,000 turns. (Claude code Opus 5.5) -->
	number = "T%s" % ("?" if turn is None else "%04d" % turn)
	if record.get("n") is not None:
		number += "-%05d" % record["n"]
	# <!-- custom: Each line names its operator by number, op1, op2, as the user asked whether every command should say who sent it (2026-11-14); the log row holds the name and session, the banner when it joined says which is which.
	# op?
	# for a row from no known operator. (Claude code Opus 5.5) -->
	# <!-- custom: Now op-, with SAS's dash for a missing value: the user read its question mark as a question (2026-11-28), on rows from test scripts that sent no --operator. (Claude code Opus 5.5) -->
	operator = "op%s" % _operator_number(record)
	# <!-- custom: One space between the operator, the kind and the command: padded to four and five characters, "op1  read  halloffame" showed two spaces, which the user found inconsistent (2026-12-03). (Claude code Opus 5.5) -->
	head = "%-12s %s %s %s %s" % (record.get("utc", "")[11:23].rstrip("Z"), number, operator, record.get("kind", ""), record.get("cmd", ""))
	args = record.get("args") or {}
	if args:
		# <!-- custom: Code of several lines is shown as a block under the command, as the user saw a multi-line 'py' print its first line after code= and run its other lines into the following ones (2026-11-14). (Claude code Opus 5.5) -->
		code_block = []
		parts = []
		for (key, value) in sorted(args.items()):
			if key == "code" and record.get("cmd") == "py" and isinstance(value, str) and "\n" in value:
				# <!-- custom: The log keeps the whole code, the record of what a 'py' action did and where a snippet worth a command shows up; the console, the user's view, shows its first line unless --code, as the user asked whether code was needed there (2026-11-14). (Claude code Opus 5.5) -->
				if _style.get("code"):
					code_block = value.splitlines()
					parts.append("code=(%d lines below)" % len(code_block))
				else:
					parts.append("code=" + paint(value.splitlines()[0], "code") + " (+%d lines; shown without --short-code)" % (len(value.splitlines()) - 1))
			elif key == "code" and record.get("cmd") == "py":
				# <!-- custom: A long one-line snippet filled the console too, so without --code it is cut at 100 characters, like a multi-line one at its first line.
				# Each 'py' call sends its whole code; a snippet that keeps coming back becomes a command instead, as 'map' and 'scout' did. (Claude code Opus 5.5) -->
				limit = width and 40
				if not _style.get("code"):
					limit = 100
				parts.append("code=" + paint(short(value, limit), "code"))
			else:
				parts.append("%s=%s" % (key, short(value, width and 40)))
		head += " " + " ".join(parts)
	else:
		code_block = []
	lines = [head] + [paint("      | " + line, "code") for line in code_block]
	if record.get("note"):
		# <!-- custom: Notes are numbered from the watcher's start like errors, "why #12", so a reason can be pointed at without counting; the user asked for an automatic number rather than one the agent writes (2026-11-14). (Claude code Opus 5.5) -->
		# <!-- custom: Then with the operator, "why #00012 (op2)", as several agents may pilot one client (the user, 2026-11-14); see _count. (Claude code Opus 5.5) -->
		lines.append(paint("    why %s: %s" % (_count(record, "notes"), record["note"]), "note"))
	# <!-- custom: The Python errors and the player's news a reply carried, under the command that got them, so a person watching sees them as they happen (the user's idea, 2026-11-28). (Claude code Opus 5.5) -->
	if record.get("pythonErrors"):
		errors = record["pythonErrors"]
		lines.append(paint("    PYTHON ERRORS (%s writes): %s" % (errors.get("writes"), short(" | ".join(errors.get("lines") or [])[-400:], width)), "error"))
	if record.get("news"):
		# <!-- custom: Imported here, as the settings check below does, so the console starts without the client; the wording is shared with the client's stderr line. (Claude code Opus 5.5) -->
		import SASPilotClient as saspilot
		# <!-- custom: Numbered like notes and errors, "news #00004 (op1)", so a piece of news can be pointed at (the user, 2026-11-28); it was "since the last reply:", unnumbered. (Claude code Opus 5.5) -->
		# <!-- custom: In orange since 2026-11-28, apart from the notes' orchid, as news is the game's and notes are the agent's (the user's remark). (Claude code Opus 5.5) -->
		lines.append(paint("    news %s: %s" % (_count(record, "news"), saspilot.news_text(record["news"])), "news"))
	if record.get("newsError"):
		lines.append(paint("    news failed: " + record["newsError"], "error"))
	if not record.get("ok"):
		# <!-- custom: Errors are numbered from the watcher's start, so "ERROR #3" says how many came before it without counting by eye; with the operator like notes, "ERROR #00003 (op6)". (Claude code Opus 5.5) -->
		lines[0] = paint(lines[0], "error")
		lines.append(paint("    ERROR %s: %s" % (_count(record, "errors"), short(record.get("error") or "", width)), "error"))
	elif "result" in record:
		# <!-- custom: Unless --one-line, a result prints as indented JSON, cut at max_lines: a nested result such as 'workers city=Hippo' read as one long line (the user, 2026-11-14). A result the log shortened says how many items it left out.
		# The log itself stays one JSON object per line, as agents are its main readers and grep or parse it line by line; the console is the human view. (Claude code Opus 5.5) -->
		result = record["result"]
		# <!-- custom: A text map ('map', 'routes') prints as the picture it is, one map row per line: in one JSON line its rows ran together, unreadable (2026-11-14).
		# The other fields stay on the first line. (Claude code Opus 5.5) -->
		# <!-- custom: The tech tree's columns ('rivaltechs' layout) too, one per line, through the client's row_field (the user, 2026-11-28). (Claude code Opus 5.5) -->
		import SASPilotClient as saspilot
		rowKey = saspilot.row_field(result)
		if rowKey:
			rest = dict((key, value) for (key, value) in result.items() if key != rowKey)
			lines.append(paint("    -> " + short(rest, width), "result"))
			lines.extend([paint("       " + row, "result") for row in result[rowKey]])
		elif pretty and not isinstance(record["result"], str):
			# <!-- custom: The shared formatter keeps short rows together and uses inline_width for the console. (Claude code Opus 5.5) -->
			body = format_json(record["result"], 1, inline_width).splitlines()
			if max_lines > 0 and len(body) > max_lines:
				body = body[:max_lines] + ["... (%d more lines)" % (len(body) - max_lines)]
			lines.append(paint("    -> " + body[0], "result"))
			lines.extend([paint("       " + line, "result") for line in body[1:]])
		else:
			lines.append(paint("    -> " + short(record["result"], width), "result"))
	return "\n".join(lines)


def console_window():
	# <!-- custom: This console's own window: a classic console window belongs to its console host, not to this Python, so a lookup by os.getpid() is not reliable (Codex's review).
	# None when there is no visible one, as under a pseudoconsole, and then nothing is moved. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	import ctypes
	hwnd = ctypes.windll.kernel32.GetConsoleWindow()
	if not hwnd or not ctypes.windll.user32.IsWindowVisible(hwnd):
		return None
	return hwnd


# <!-- custom: Wide enough for a command line and its note without wrapping every word. (Claude code Opus 5.5) -->
CONSOLE_MIN_WIDTH = 800


# <!-- custom: The window layouts for watching agents play, laid out for the user's two 3840 x 2160 monitors (the user, 2026-12-02): gathered, both clients on one monitor, and split, one client per monitor, which with a single client is its game top-left and its console on the right.
# The user named them as a pair; the drafts' arena and seats, then side by side and screen per player, were too abstract to tell apart.
# The bands they replaced, one horizontal band per client, were offered as a third, stacked, which the user found too complicated: they remain only as what a layout that does not fit falls back to, as on other monitors, which SAS leaves to whatever happens. (Claude code Opus 5.5) -->
LAYOUTS = ("gathered", "split", "watch")
# <!-- custom: "bands" asks for the fallback itself: SASPilotClient's layout_clients sends it to every client when the chosen layout does not fit one of them, so no two clients mix a layout and the fallback, which with split could put a second client's band over the first's full-height console (Codex's review, 2026-12-02).
# Not offered to people. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
FALLBACK_LAYOUT = "bands"
# <!-- custom: The least console height gathered leaves under the games; a console shorter than that shows too few lines to follow. (Claude code Opus 5.5) -->
ARENA_MIN_CONSOLE_HEIGHT = 300


def layout_rects(civ_pid, slot, slots, monitor, layout):
	# <!-- custom: The game's visible frame and the console's window for gathered and split, as (game, console) rectangles, or None when the layout does not fit, which leaves the caller to the bands.
	# gathered: two clients on one monitor, the games side by side at the top, each console under its own game, so the other monitor keeps the agents' apps, as the user has them; their visible frames, 1922 x 1118 each for 1920 x 1080 games, are 4 px wider together than a 3840 work area, so the second game covers the first's rightmost pixels, its frame's edge.
	# split: one client per monitor, client N on monitor N: the game top-left, its console filling the right side, top to bottom, and the room under the game left to that seat's agent app.
	# In both, the game keeps its size and is never covered by a console, as a covered or squeezed game is the harder loss to watch (the user, 2026-12-02); other monitors and sizes fall back to the bands. (Claude code Opus 5.5) -->
	import desktop_windows
	areas = desktop_windows.monitors()
	frame = desktop_windows.visible_frame(civ_pid)
	civ_width = frame[2] - frame[0]
	civ_height = frame[3] - frame[1]
	if layout == "gathered":
		if slots != 2 or monitor > len(areas):
			return None
		left, top, right, bottom = areas[monitor - 1]
		if 2 * civ_width > right - left + 8 or bottom - top - civ_height < ARENA_MIN_CONSOLE_HEIGHT:
			return None
		middle = (left + right) // 2
		if slot == 0:
			return ((left, top, left + civ_width, top + civ_height), (left, top + civ_height, middle, bottom))
		return ((right - civ_width, top, right, top + civ_height), (middle, top + civ_height, right, bottom))
	# <!-- custom: watch: one client for a person watching an agent play, the game top-left on its monitor and the console on the next monitor's right half, its left half left to the agent's app (the user, 2026-12-05).
	# Why: made borderless with desktop_windows.py, the game fills its monitor like a normal game the person can dive into, and the agent's app, read more than the console, sits beside it; the console, glanced at least, takes the far right, so the eyes move left and right only. (Claude code Opus 5.5) -->
	if layout == "watch":
		if slots != 1 or monitor >= len(areas):
			return None
		left, top, right, bottom = areas[monitor - 1]
		next_left, next_top, next_right, next_bottom = areas[monitor]
		return ((left, top, left + civ_width, top + civ_height), ((next_left + next_right) // 2, next_top, next_right, next_bottom))
	if layout == "split":
		if monitor - 1 + slot >= len(areas):
			return None
		left, top, right, bottom = areas[monitor - 1 + slot]
		if right - left - civ_width < CONSOLE_MIN_WIDTH or civ_height > bottom - top:
			return None
		return ((left, top, left + civ_width, top + civ_height), (left + civ_width, top, right, bottom))
	return None


def arrange(civ_pid, console_hwnd, slot, slots, monitor, layout="split"):
	# <!-- custom: layout added for gathered and split, which layout_rects lays out; the bands below, all there was before, are what a layout that does not fit falls back to (2026-12-02). (Claude code Opus 5.5) -->
	rects = layout_rects(civ_pid, slot, slots, monitor, layout)
	if rects is not None:
		import desktop_windows
		desktop_windows.place_frame(civ_pid, *rects[0])
		desktop_windows.place_window(console_hwnd, *rects[1])
		return
	# <!-- custom: One horizontal band per piloted client, top to bottom: its Civ4 at its own size in the band's top-left corner (shrunk to fit the band until 2026-12-02; see civ_height below), its watcher console filling the rest of the band to the right.
	# First set up on 2026-11-14 at the user's 3840x2160 monitor (work area 3840x2100, taskbar excluded) with a 1920x1110 Civ4 window: halving the screen had stretched Civ4 to 1920x2100, which the user called a "monster chicken", and they wanted Civ4 untouched and the console stretched.
	# Two bands are meant for two clients side by side (`multiple`); other resolutions were not tried. (Claude code Opus 5.5) -->
	# <!-- custom: ctypes for SetWindowPos, which puts the console behind a game that fills its monitor. (Claude code Opus 5.5) -->
	import ctypes
	import desktop_windows
	areas = desktop_windows.monitors()
	left, top, right, bottom = areas[monitor - 1]
	band_height = (bottom - top) // slots
	band_top = top + band_height * slot
	frame = desktop_windows.visible_frame(civ_pid)
	civ_width = min(frame[2] - frame[0], right - left)
	# <!-- custom: Civ4 keeps its own height even when the band is shorter, overlapping the band above rather than shrinking: two 1080p clients on a 3840 x 2100 work area got bands of 1050 px, which squeezed each 1926 x 1120 window to 1926 x 1052.
	# A squeezed game scales its picture and cuts pixel rows (KI#7), and its menu no longer matched civ4_ui_map.json, measured on a 1926 x 1120 window, so 'menugo' refused every click (2026-12-02, while testing KI#106 beside another session's client).
	# The window's top moves up just enough to end at the work area's bottom; screenshots (PrintWindow) and SASPilot's posted clicks work on a partly covered window, so only the view of the band above suffers.
	# A game taller than the whole work area still runs past its bottom, as its top stays at the work area's top; the width is still narrowed below when the console has no room and no other monitor (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	civ_height = frame[3] - frame[1]
	civ_top = max(top, min(band_top, bottom - civ_height))
	# <!-- custom: The console took whatever width Civ4 left, so a Civ4 window nearly as wide as the monitor left it a sliver whose text wrapped into spaghetti (2026-11-20); the user asked that the tools never shrink a window to unreadable.
	# So the console keeps CONSOLE_MIN_WIDTH: on the next monitor when there is one, as Civ4 stays untouched, else by narrowing Civ4. (Claude code Opus 5.5) -->
	# <!-- custom: A game that fills its monitor, such as a borderless 3840 x 2160 one, is left as it is with the console behind it: the branches below shrank it, which scales its picture and cuts pixel rows from its text, or moved the console onto the next monitor, where the user keeps other windows (2026-11-28). See KI#7. (Claude code Opus 5.5) -->
	# <!-- custom: Filling means the game's own monitor's whole width and its work area's height, which a framed, maximized or borderless game at that size all reach: either dimension alone, on the selected monitor, also took a tall narrow game with room for its console beside it (Codex's review, 2026-11-28). See KI#7. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	civ_hwnd = desktop_windows.find_window(civ_pid)
	civ_monitor = desktop_windows.monitor_rect(civ_hwnd)
	civ_work = [area for area in areas if civ_monitor[0] <= area[0] and area[2] <= civ_monitor[2] and civ_monitor[1] <= area[1] and area[3] <= civ_monitor[3]]
	civ_work_height = civ_work and civ_work[0][3] - civ_work[0][1] or civ_monitor[3] - civ_monitor[1]
	if frame[2] - frame[0] >= civ_monitor[2] - civ_monitor[0] and frame[3] - frame[1] >= civ_work_height:
		# <!-- custom: The console goes just behind the game, without taking the focus, and the game gets the focus back: opened over a 3840 x 2160 borderless game, the console sat in front of it at its default spot and, holding the focus, let the taskbar show over the game (the user, 2026-11-28). See KI#7. (Claude code Opus 5.5) -->
		ctypes.windll.user32.SetWindowPos(console_hwnd, civ_hwnd, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
		desktop_windows.bring_to_front(civ_hwnd, civ_pid, allow_click=False)
		return
	if right - (left + civ_width) < CONSOLE_MIN_WIDTH:
		if monitor < len(areas):
			other_left, other_top, other_right, other_bottom = areas[monitor]
			other_band = (other_bottom - other_top) // slots
			desktop_windows.place_frame(civ_pid, left, civ_top, left + civ_width, civ_top + civ_height)
			desktop_windows.place_window(console_hwnd, other_left, other_top + other_band * slot, other_right, other_top + other_band * (slot + 1))
			return
		civ_width = (right - left) - CONSOLE_MIN_WIDTH
	desktop_windows.place_frame(civ_pid, left, civ_top, left + civ_width, civ_top + civ_height)
	desktop_windows.place_window(console_hwnd, left + civ_width, band_top, right, band_top + band_height)


def arrange_checked(civ_pid, console_hwnd, slot, slots, monitor, layout):
	# <!-- custom: Lays the windows out, then looks whether both are there, and tries again for a few seconds if not: it was done once at launch and never checked, and on 2026-12-03 the user, typing during a launch, found a window out of place.
	# That was not reproduced, so its cause is not known.
	# Only the named layouts are checked, and 20 px of difference is allowed for a window's invisible border. (Claude code Opus 5.5) -->
	import desktop_windows
	for _ in range(5):
		arrange(civ_pid, console_hwnd, slot, slots, monitor, layout)
		time.sleep(0.5)
		rects = layout_rects(civ_pid, slot, slots, monitor, layout)
		if rects is None:
			return
		seen = (desktop_windows.visible_frame(civ_pid), desktop_windows.window_rect(console_hwnd))
		if max(abs(window[side] - rect[side]) for (window, rect) in zip(seen, rects) for side in (0, 1)) <= 20:
			return
	print("the windows did not stay where they were laid out", file=sys.stderr)


def follow(civ_pid, console_hwnd, slot, slots, monitor, last_size):
	# <!-- custom: Lay the windows out again when the game window's size changes, as after a resolution switch, whether by 'resolution' or in the Options screen, but only when the console still fits beside it on the same monitor (the user's ask, 2026-11-28).
	# When it does not, as with a 3840 x 2160 game on a 3840 x 2160 monitor, both windows stay as they are: arrange would then narrow Civ4 or move the console onto the next monitor, where the user keeps other windows.
	# Returns the size seen, so the caller acts only on a change. (Claude code Opus 5.5) -->
	# <!-- custom: Only for a lone client, a game window that is shown and has a size, and a fit in both width and height: Codex reproduced two clients' bands, where a 2560 x 1480 game was squeezed to 2560 x 1050, and a minimized window would be restored and moved (third review, 2026-11-28).
	# With two clients, the layout made at start stays; layout_clients lays them out again. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	import ctypes
	import desktop_windows
	if slots != 1:
		return last_size
	hwnd = desktop_windows.find_window(civ_pid)
	if hwnd is None or ctypes.windll.user32.IsIconic(hwnd):
		return last_size
	frame = desktop_windows.visible_frame(civ_pid)
	size = (frame[2] - frame[0], frame[3] - frame[1])
	if size == last_size or size[0] <= 0 or size[1] <= 0:
		return last_size
	left, top, right, bottom = desktop_windows.monitors()[monitor - 1]
	# <!-- custom: When the console fits beside the game, the caller opens a new console laid out for the new size rather than moving this one (see reopen); arrange here kept the old text buffer, whose width a moved console keeps, so its lines scrolled sideways instead of wrapping (the user's screenshots, 2026-11-28). (Claude code Opus 5.5) -->
	if right - (left + size[0]) >= CONSOLE_MIN_WIDTH and size[1] <= bottom - top:
		raise ConsoleReopen(size)
	# <!-- custom: When the game leaves no room, as at 3840 x 2160, the console is left where it is: it sits behind the game, out of sight, so minimizing it, tried the same day, added nothing (the user's remark, 2026-11-28). (Claude code Opus 5.5) -->
	return size


class ConsoleReopen(Exception):
	# <!-- custom: Raised by follow when the console should be opened anew for the game's new size. (Claude code Opus 5.5) -->
	pass


def reopen(path, args):
	# <!-- custom: Open a fresh console with this one's arguments, laid out for the game's new size and printing the log from its start, then let this one end.
	# Why: a console moved to a narrower window keeps its text buffer's width, so its lines ran past the window with a horizontal scrollbar, while a console opened at that size wraps them (the user's screenshots at 1920 x 1080 and 2560 x 1440, 2026-11-28).
	# Narrowing the buffer in place with SetConsoleScreenBufferSize closed the console host after the next switch (WinError 233).
	# The user then noted that a console opened beside a game started straight at 2560 x 1440 wrapped fine, and suggested closing and reopening the console and printing its content again.
	# Nothing is lost, as the console only shows the command log, which the new one prints again. See KI#123. (Claude code Opus 5.5) -->
	# <!-- custom: The handover is reserved in <log>.watch as "opening", under the .watchlock saspilot.ensure_watcher takes, and this console stays until the new one has written its own PID there, else it keeps running and says so.
	# Codex's review (2026-11-28): ending right after Popen left a gap in which a client command saw no live console and opened a second one, and a failed Popen ended this one with none.
	# The added options go first, as appended after a "--" argparse read them as the log path (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	import msvcrt
	marker = path.with_suffix(".watch")
	# <!-- custom: --slot, --slots and --layout are taken from args rather than this console's command line, as a relayout request changes them (see relayout_request). (Claude code Opus 5.5) -->
	kept = []
	skip = False
	for item in sys.argv[1:]:
		if skip:
			skip = False
		elif item in ("--slot", "--slots", "--layout", "--relayout-id"):
			skip = True
		elif item.split("=", 1)[0] not in ("--slot", "--slots", "--layout", "--relayout-id", "--window", "--from-start", "--arrange-self"):
			kept.append(item)
	child = [sys.executable, str(Path(__file__).resolve()), "--from-start", "--arrange-self", "--slot", str(args.slot), "--slots", str(args.slots), "--layout", args.layout] + (args.relayout_id and ["--relayout-id", args.relayout_id] or []) + kept
	descriptor = os.open(str(path.with_suffix(".watchlock")), os.O_RDWR | os.O_CREAT | os.O_BINARY)
	try:
		msvcrt.locking(descriptor, msvcrt.LK_LOCK, 1)
		try:
			marker.write_text(json.dumps({"opening": time.time(), "slots": args.slots, "slot": args.slot, "layout": args.layout}), encoding="ascii")
			try:
				# <!-- custom: Shown without taking the focus (SW_SHOWNOACTIVATE), as the game's resolution switch may be waiting to press Enter on the game's keep dialog: opened in front, the new console once took the focus from it and no key was sent (2026-11-28). (Claude code Opus 5.5) -->
				startup = subprocess.STARTUPINFO()
				startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
				startup.wShowWindow = 4
				subprocess.Popen(child, creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=startup)
			except OSError as error:
				marker.write_text(json.dumps({"pid": os.getpid(), "instance": process_instance(os.getpid()), "slot": args.slot, "slots": args.slots, "layout": args.layout}), encoding="ascii")
				print(paint("could not open a console for the new size, so this one stays: %s" % error, "error"), file=sys.stderr)
				return False
		finally:
			os.lseek(descriptor, 0, 0)
			msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)
	finally:
		os.close(descriptor)
	deadline = time.monotonic() + 20.0
	while time.monotonic() < deadline:
		try:
			state = json.loads(marker.read_text(encoding="ascii"))
		except (OSError, ValueError):
			state = {}
		if state.get("pid") and state["pid"] != os.getpid():
			return True
		time.sleep(0.25)
	marker.write_text(json.dumps({"pid": os.getpid(), "instance": process_instance(os.getpid()), "slot": args.slot, "slots": args.slots, "layout": args.layout}), encoding="ascii")
	print(paint("the console for the new size did not start within 20 s, so this one stays", "error"), file=sys.stderr)
	return False


def relayout_request(path):
	# <!-- custom: A layout asked for by 'SASPilotClient.py layout' or a 'start --multiple', as {"id", "expires", "slot", "slots", "layout"} in <log>.relayout, read and removed here; None when there is none, it cannot be read or it has expired.
	# The ID is passed to the new console, which writes it to <log>.watch once it has laid out both windows, so the client counts only that console as placed; an expired request, left by a console that ended before reading it, is dropped rather than applied by a later console (Codex's review, 2026-12-02).
	# Why: the client moved each console itself, and a moved console keeps its text buffer's width, so after a layout its lines ran past the window with a horizontal scrollbar, as with a resolution change (the user's screenshot, 2026-12-02; KI#123).
	# So the console reopens itself for the new layout instead, as it does for a new resolution (see reopen), and the new console lays out both windows. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	request_path = path.with_suffix(".relayout")
	try:
		request = json.loads(request_path.read_text(encoding="ascii"))
	except (OSError, ValueError):
		return None
	try:
		request_path.unlink()
	except OSError:
		pass
	if not request.get("id") or time.time() > request.get("expires", 0):
		return None
	if request.get("layout") not in LAYOUTS + (FALLBACK_LAYOUT,):
		print(paint("relayout: unknown layout %r, left as it is" % request.get("layout"), "error"), file=sys.stderr)
		return None
	return request


def scale_console_font(iPercent):
	# <!-- custom: Scales the font of this console window, its own, by iPercent of the height the console started with, through kernel32's GetCurrentConsoleFontEx and SetCurrentConsoleFontEx; returns (old, new) heights, or None when the console gives no font.
	# Why: the user found the text a bit small to read and asked for about 130% on opening, then a little more: 150% was too much, then 140%, then 135% (2026-11-28); a percent of the starting font follows whatever size Windows gives the console, rather than a fixed pixel size.
	# Run before the window is laid out, as the font sets how many columns the laid-out window holds; the buffer is not touched, as narrowing it in place once closed the console host (KI#123). (Claude code Opus 5.5) -->
	import ctypes
	from ctypes import wintypes

	class COORD(ctypes.Structure):
		_fields_ = [("X", wintypes.SHORT), ("Y", wintypes.SHORT)]

	class CONSOLE_FONT_INFOEX(ctypes.Structure):
		_fields_ = [("cbSize", wintypes.ULONG), ("nFont", wintypes.DWORD), ("dwFontSize", COORD), ("FontFamily", wintypes.UINT), ("FontWeight", wintypes.UINT), ("FaceName", wintypes.WCHAR * 32)]

	kernel32 = ctypes.windll.kernel32
	handle = kernel32.GetStdHandle(-11)
	info = CONSOLE_FONT_INFOEX()
	info.cbSize = ctypes.sizeof(CONSOLE_FONT_INFOEX)
	if not kernel32.GetCurrentConsoleFontEx(handle, False, ctypes.byref(info)) or info.dwFontSize.Y <= 0:
		return None
	iOld = info.dwFontSize.Y
	info.dwFontSize.Y = max(1, iOld * iPercent // 100)
	# <!-- custom: Width 0 lets the console pick the width that matches the height for the face. (Claude code Opus 5.5) -->
	info.dwFontSize.X = 0
	if not kernel32.SetCurrentConsoleFontEx(handle, False, ctypes.byref(info)):
		return None
	return (iOld, info.dwFontSize.Y)


def open_window(args):
	# <!-- custom: A console of its own, so the watcher is on the desktop rather than inside an app's terminal panel, which the user had to open to see it (2026-11-14).
	# The child arranges itself once its console exists, as only then does it have a window. (Claude code Opus 5.5) -->
	child = [sys.executable, str(Path(__file__).resolve())] + [item for item in sys.argv[1:] if item != "--window"] + ["--arrange-self"]
	process = subprocess.Popen(child, creationflags=subprocess.CREATE_NEW_CONSOLE)
	print("SASPilotConsole opened, process %d" % process.pid)
	return 0


def main():
	parser = argparse.ArgumentParser(description="SASPilotConsole follows a SASPilot command log to print each action with its turn and note. Examples: SASPilotConsole.py; SASPilotConsole.py --all; SASPilotConsole.py --pid 23768 --from-start; SASPilotConsole.py --window --pid 23768 (own console, laid out beside Civ4)")
	parser.add_argument("log", nargs="?", help="a SASPilot_*.jsonl log; default the newest in the Civ4 Logs folder, or the newest of --pid")
	parser.add_argument("--pid", type=int, help="follow this client's newest log")
	parser.add_argument("--all", action="store_true", help="show reads too, not only actions")
	parser.add_argument("--from-start", action="store_true", help="print the log from its beginning instead of only new lines")
	parser.add_argument("--once", action="store_true", help="print what the log holds and exit, without following it")
	# <!-- custom: Replaces --pretty, whose layout is the default now: a long result on one line was hard to read (the user's remark, 2026-12-04). (Claude code Opus 5.5) -->
	parser.add_argument("--one-line", action="store_true", help="print each result on one line, however long, instead of one item per line")
	parser.add_argument("--inline-width", type=int, default=450, help="keep a collection on one line when it fits this many characters (default 450, a whole unit or building list, wrapped; was 140 until 2026-12-04)")
	parser.add_argument("--max-lines", type=int, default=0, help="cut a result after this many lines (default 0, no limit; was 40 until 2026-12-04)")
	parser.add_argument("--width", type=int, default=0, help="cut results and errors to this many characters, and arguments to 40; default 0 shows them whole")
	parser.add_argument("--window", action="store_true", help="open the watcher in a console of its own and lay it out with --pid's Civ4: Civ4 at its size top-left in its band, the console filling the rest")
	parser.add_argument("--slot", type=int, default=1, help="--window: this client's band, from the top (default 1)")
	parser.add_argument("--slots", type=int, default=1, help="--window: how many bands to split the monitor into, one per client (default 1; 2 for two clients)")
	parser.add_argument("--monitor", type=int, default=1, help="--window: the monitor, 1 the leftmost (default 1)")
	parser.add_argument("--layout", choices=LAYOUTS + (FALLBACK_LAYOUT,), default="split", help="--window: gathered (two clients on one monitor: the games next to each other at the top, each console under its game) or split (one client per monitor: the game top-left, its console on the right, the agent's app under the game; the default); a layout the monitors do not fit falls back to one band per client, top to bottom")
	parser.add_argument("--no-color", action="store_true", help="plain text, without the colors a console otherwise gets (errors red, banners yellow, results sky blue, notes bold orchid, code light green)")
	parser.add_argument("--short-code", action="store_true", help="cut 'py' code: a multi-line one to its first line, a long line to 100 characters; by default the whole code is shown, multi-line code as a block")
	parser.add_argument("--html", help="write the whole log, as the console shows it with colors, to this HTML file and exit, e.g. for documentation; takes --all, --one-line and --width")
	parser.add_argument("--font-scale", type=int, default=135, help="--window: the console's font in percent of the size Windows starts it at (default 135, the user's choice; 100 leaves it)")
	parser.add_argument("--arrange-self", action="store_true", help=argparse.SUPPRESS)
	parser.add_argument("--relayout-id", help=argparse.SUPPRESS)
	args = parser.parse_args()
	if args.window:
		if not args.pid:
			parser.error("--window needs --pid, the Civ4 to lay out beside")
		return open_window(args)
	sys.stdout.reconfigure(encoding="utf-8", errors="replace")
	# <!-- custom: Whole code by default: the user found the cut code lost "a lot of substance", as the code tells what a 'py' action did (2026-11-14); --short-code cuts it. (Claude code Opus 5.5) -->
	_style["code"] = not args.short_code
	# <!-- custom: --html reads the whole log once, with colors on whatever the console, and writes the page instead of printing (the user, 2026-11-14: "now it's super easy to doc"). (Claude code Opus 5.5) -->
	if args.html:
		args.once = True
		args.from_start = True
		console_colors.set_enabled(True)
		_style["html"] = []
	elif not args.no_color:
		console_colors.enable()
	# <!-- custom: The console window and the game window's size at its last layout, for follow; None when nothing was arranged, so nothing follows. (Claude code Opus 5.5) -->
	follow_hwnd = None
	follow_size = None
	if args.pid and not args.once and not args.html:
		start_client_watchdog(args.pid, process_instance(args.pid))
	if args.arrange_self:
		# <!-- custom: The font first, as it sets how many columns the window holds once laid out. (Claude code Opus 5.5) -->
		if args.font_scale != 100:
			try:
				fontHeights = scale_console_font(args.font_scale)
				if fontHeights is None:
					print("could not read or set the console's font; it keeps its size", file=sys.stderr)
				else:
					_style["font"] = (args.font_scale, fontHeights[0], fontHeights[1])
			except Exception as error:
				print("could not scale the console's font: %s" % error, file=sys.stderr)
		try:
			# <!-- custom: The console is resolved before Civ4 is moved, so a console that cannot be placed leaves Civ4 where it was (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
			hwnd = console_window()
			# <!-- custom: SASPilotClient reads the switch; a relayout, which 'layout' asks for, places the windows whatever it says. (Claude code Opus 5.5) -->
			import SASPilotClient
			if hwnd is None:
				print("no visible console window; the windows were left as they were", file=sys.stderr)
			elif args.relayout_id or SASPilotClient.place_windows_on():
				arrange_checked(args.pid, hwnd, args.slot - 1, args.slots, args.monitor, args.layout)
				# <!-- custom: desktop_windows for the game window's size after this layout, which follow compares against. (Claude code Opus 5.5) -->
				import desktop_windows
				frame = desktop_windows.visible_frame(args.pid)
				follow_hwnd = hwnd
				follow_size = (frame[2] - frame[0], frame[3] - frame[1])
		except Exception as error:
			print("could not arrange the windows: %s" % error, file=sys.stderr)
	path = Path(args.log) if args.log else newest_log(args.pid)
	# <!-- custom: Without a log yet, wait for one, so the watcher can be started before the agent's first command; a log that appears meanwhile is read from its start, or its first line, written as the file was made, was skipped (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	waited = False
	while path is None:
		if args.once:
			print("no SASPilot log in %s" % LOGS_DIR, file=sys.stderr)
			return 1
		# <!-- custom: Likewise, a client that ends before writing any log ends the wait. (Claude code Opus 5.5) -->
		if args.pid and process_instance(args.pid) is None:
			print("Civ4 process %d is not running and wrote no SASPilot log" % args.pid, file=sys.stderr)
			return 1
		waited = True
		time.sleep(1.0)
		path = newest_log(args.pid)
	# <!-- custom: A console of its own says it is open in <log>.watch, its PID and creation time, which saspilot.ensure_watcher reads to reopen a console that was closed: on 2026-11-14 the user could not find the console, which had ended with the agent's session while Civ4 ran on (the user asked for it to start with SASPilot). (Claude code Opus 5.5) -->
	if args.arrange_self and args.pid:
		try:
			path.with_suffix(".watch").write_text(json.dumps({"pid": os.getpid(), "instance": process_instance(os.getpid()), "slot": args.slot, "slots": args.slots, "layout": args.layout}), encoding="ascii")
		except OSError as error:
			print("could not write %s: %s" % (path.with_suffix(".watch"), error), file=sys.stderr)
	# <!-- custom: A console that follows a log keeps what it prints in SASPilotConsole_<start>_<pid>.log beside it, colours stripped, so its own notices, its settings warnings and a traceback printed before it ends are kept too, none of which the command log holds (the user's question, 2026-11-28).
	# The file is appended to, one per client; --once and --html, one-off reads, write none.
	# A reopened console, which prints the session from its start, marks itself in the log and leaves it until its replay ends, as those rows are there already: rewriting the file, as first done, erased the console-only lines the log is kept for (Codex's review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: Lines wrap at spaces and commas in a console window (see wrap_line); not when the output goes to a file or a pipe. (Claude code Opus 5.5) -->
	if not args.html and sys.stdout.isatty():
		sys.stdout = WrapStream(sys.stdout)
		sys.stderr = WrapStream(sys.stderr)
	text_log = None
	if not args.once and not args.html and path.name.startswith("SASPilot_"):
		try:
			text_log_path = path.with_name("SASPilotConsole_" + path.stem[len("SASPilot_"):] + ".log")
			bReplaying = bool(args.from_start and text_log_path.exists() and text_log_path.stat().st_size > 0)
			text_log = text_log_path.open("a", encoding="utf-8")
			if bReplaying:
				text_log.write("=== %s console %d reopened; the rows it prints again from the start are not repeated here ===\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), os.getpid()))
				text_log.flush()
			_WATCHDOG_LOG[0] = text_log
			sys.stdout = TextLogTee(sys.stdout, text_log, bReplaying)
			sys.stderr = TextLogTee(sys.stderr, text_log, bReplaying)
		except OSError as error:
			print("could not open the console's text log: %s" % error, file=sys.stderr)
	# <!-- custom: A header saying what this console is: it opened with only "following <log>" and a date line, which the user found unclear (2026-11-14).
	# The full UTC start time, the watcher's own command line as run (interpreter, script and arguments), the log and the Civ4 process with its start time, as the log's name holds. (Claude code Opus 5.5) -->
	started = time.time()
	# <!-- custom: Named SASPilotConsole, one word as the user asked, the name the SASPilot Guide uses for the window people watch (2026-11-14): its title bar showed only the path to python.exe, so with two clients open nothing told which console was whose.
	# The script, first pilot_watch.py, became pilot_console.py the same day, lowercase like SASPilot.py and pilot_scout.py of then, as a CamelCase name beside SASPilotCore.py, the one in-game file Civ4 hot-reloads, could read as another in-game file.
	# On 2026-11-15 the user asked for it to carry the window's name, SASPilotConsole.py, so the script, the title bar and the guide match; the other desktop scripts followed as SASPilot<Role>.py in their own LLM_Helpers/saspilot folder, which Civ4 never loads; since 2026-11-20 they sit in SASPilot/ at the root, and the in-game files in SASPilot/game.
	# They start with a shebang and argparse, unlike SASPilotCore.py. (Claude code Opus 5.5) -->
	if os.name == "nt":
		import ctypes
		ctypes.windll.kernel32.SetConsoleTitleW(u"SASPilotConsole - Civ4 client %s" % (args.pid or "newest"))
	print("=== SASPilotConsole started %s.%03dZ ===" % (time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(started)), int(started * 1000) % 1000), file=sys.stderr)
	print("command: %s" % subprocess.list2cmdline([sys.executable, str(Path(__file__).resolve())] + sys.argv[1:]), file=sys.stderr)
	print("log:     %s" % path, file=sys.stderr)
	if args.pid:
		print("client:  Civ4 process %d, started %s UTC (from the log's name)" % (args.pid, path.stem.split("_")[1] if path.stem.count("_") >= 2 else "?"), file=sys.stderr)
	# <!-- custom: "filter:" was "shows:", which the user read as the arguments (2026-11-14); it is which lines are printed. (Claude code Opus 5.5) -->
	print("filter:  %s" % ("every command" if args.all else "actions, errors, and game and operator banners; --all adds reads"), file=sys.stderr)
	# <!-- custom: The font's scale in the header, as the user asked to see what it is set to (2026-11-28). (Claude code Opus 5.5) -->
	if _style.get("font"):
		print("font:    %d%% of the console's starting size (%d to %d pixels high); --font-scale changes it" % _style["font"], file=sys.stderr)
	# <!-- custom: The recommended-settings check, here as well as on the game banner: a game started before the banner carried it never showed it, and the user looked for it at the console's start (2026-11-14).
	# SASPilotClient.py is imported only for this, as saspilot since 2026-11-27, so the name says which tool it is. (Claude code Opus 5.5) -->
	try:
		import SASPilotClient as saspilot
		rows = saspilot.settings_check()
		unset = ["%s=%s (recommended %s)" % (row["name"], row["current"], row["recommended"]) for row in rows if not row["ok"]]
		settings = "settings: %d recommended, %s" % (len(rows), unset and "%d not set: %s" % (len(unset), ", ".join(unset)) or "all set")
		print(unset and paint(settings, "error") or settings, file=sys.stderr)
	except Exception as error:
		print(paint("settings: check failed: %s" % error, "error"), file=sys.stderr)
	# <!-- custom: The columns are named once here, as the user did not see the row's kind in "12:47:35.192 T35-00016 action py": it is the third column, unlabelled (2026-11-14). (Claude code Opus 5.5) -->
	print("columns: UTC time, T<turn>-<request in turn>, op<operator number> (see the operator banners), kind (read or action), command, arguments; then why #<n> (op<operator>): (the agent's note), -> (the result) or ERROR #<n> (op<operator>)", file=sys.stderr)
	with open(path, encoding="utf-8", errors="replace") as handle:
		if not (args.from_start or args.once or waited):
			# <!-- custom: The lines skipped still hold the operator rows, read here for the numbers alone, so a note from an operator that joined before this console opened shows "why 1.3", not "why ?.3". (Claude code Opus 5.5) -->
			for line in handle:
				if '"kind": "operator"' in line:
					try:
						_learn_operator(json.loads(line))
					except ValueError:
						pass
		# <!-- custom: Added "following" to <log>.watch for run_autoplay.py to wait on: the PID written above comes before the console skips old lines, so a start row written in between was skipped (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if args.arrange_self and args.pid:
			try:
				path.with_suffix(".watch").write_text(json.dumps({"pid": os.getpid(), "instance": process_instance(os.getpid()), "slot": args.slot, "slots": args.slots, "layout": args.layout, "relayout": args.relayout_id, "following": True}), encoding="ascii")
			except OSError as error:
				print("could not write %s: %s" % (path.with_suffix(".watch"), error), file=sys.stderr)
		pending = ""
		last_date = None
		idle_polls = 0
		instance = args.pid and process_instance(args.pid)
		followed_at = time.monotonic()
		while True:
			# <!-- custom: Every 2 s, whether lines arrive or not, the windows follow a change of the game window's size (see follow); a failure, such as a closing Civ4, is skipped. (Claude code Opus 5.5) -->
			if args.arrange_self and args.pid and time.monotonic() - followed_at >= 2.0:
				request = relayout_request(path)
				if request is not None:
					args.slot = int(request["slot"])
					args.slots = int(request["slots"])
					args.layout = request["layout"]
					args.relayout_id = request["id"]
					if reopen(path, args):
						return 0
			if follow_hwnd is not None and time.monotonic() - followed_at >= 2.0:
				followed_at = time.monotonic()
				try:
					follow_size = follow(args.pid, follow_hwnd, args.slot - 1, args.slots, args.monitor, follow_size)
				except ConsoleReopen as change:
					if reopen(path, args):
						return 0
					follow_size = change.args[0]
				except Exception:
					pass
			chunk = handle.readline()
			if not chunk:
				# <!-- custom: The replay has reached the log's end, so the text log takes new lines again. (Claude code Opus 5.5) -->
				for stream in (sys.stdout, sys.stderr):
					if isinstance(stream, TextLogTee):
						stream.paused = False
				if args.html:
					# <!-- custom: Mode "x" refuses an existing file: passing the log itself as --html would have replaced the JSONL with HTML (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
					try:
						with open(args.html, "x", encoding="utf-8") as page:
							page.write(console_colors.to_html("\n".join(_style["html"]), "SASPilot log %s" % path.name))
					except FileExistsError:
						print("%s exists; choose a new file name" % args.html, file=sys.stderr)
						return 1
					print("wrote %s (%d lines)" % (args.html, len(_style["html"])), file=sys.stderr)
					return 0
				if args.once:
					return 0
				# <!-- custom: A watcher outlived its Civ4: on 2026-11-14 two watcher consoles were open, one still following client 31664 half an hour after it had closed, as nothing told the watcher; each relaunch with --watch then added a console.
				# With --pid, check every 5 s of quiet that the client still runs, and end with it. (Claude code Opus 5.5) -->
				idle_polls += 1
				if args.pid and idle_polls % 20 == 0 and (instance is None or process_instance(args.pid) != instance):
					print("Civ4 process %d has ended; the watcher stops" % args.pid, flush=True)
					# <!-- custom: A console of its own closes with the process, so the line stays readable a few seconds first. (Claude code Opus 5.5) -->
					if args.arrange_self:
						time.sleep(5.0)
					return 0
				time.sleep(0.25)
				continue
			idle_polls = 0
			# <!-- custom: A line read while SASPilotClient.py is still appending it has no newline yet; keep it until the rest arrives. (Claude code Opus 5.5) -->
			pending += chunk
			if not pending.endswith("\n"):
				continue
			line, pending = pending.strip(), ""
			if not line:
				continue
			try:
				record = json.loads(line)
			except ValueError:
				continue
			# <!-- custom: A read that carried Python errors or the player's news is shown too, as both matter to whoever watches, whichever command brought them. (Claude code Opus 5.5) -->
			if args.all or record.get("kind") != "read" or not record.get("ok") or record.get("pythonErrors") or record.get("news") or record.get("newsError"):
				# <!-- custom: Lines show the time only, so a date line marks each new UTC day; a game played over days stays readable (the user, 2026-11-14). (Claude code Opus 5.5) -->
				date = record.get("utc", "")[:10]
				if date and date != last_date:
					# <!-- custom: Named like the other banners (=== game, === operator), so grep '=== date' finds the day changes; it was the one unnamed === line (the user, 2026-11-14). (Claude code Opus 5.5) -->
					emit("=== date %s (UTC) ===" % date)
					last_date = date
				emit(format_record(record, args.width, not args.one_line, args.max_lines, args.inline_width))


def log_failure():
	# <!-- custom: The console's own failure, appended to SASPilotConsole_errors.log beside the command logs, with the time, this console's process and arguments, and the traceback.
	# Why: on 2026-11-28 a console whose host had gone failed on its next print (WinError 233) and closed its window with the traceback, so nothing showed why it vanished until it was rerun with its errors redirected.
	# The command log cannot hold this, as the client writes it and the console only reads it (the user's question about what the log misses). (Claude code Opus 5.5) -->
	import traceback
	try:
		with (LOGS_DIR / "SASPilotConsole_errors.log").open("a", encoding="utf-8") as handle:
			handle.write("=== %s console %d: %s\n%s\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), os.getpid(), " ".join(sys.argv), traceback.format_exc()))
	except OSError:
		pass


if __name__ == "__main__":
	try:
		raise SystemExit(main())
	except (SystemExit, KeyboardInterrupt):
		raise
	except BaseException:
		log_failure()
		raise
