#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Unattended AI Auto Play from the command line: launch Civ4 with a save, play the requested turns, report how the run ended, and exit Civ4.
# The request reaches the game through an [SASAutoplay] section in a per-run INI passed as ini=, read by Assets/Python/SASAutoplayRequest.py; the save loads through the EXE's /FXSLOAD= argument.
# Completion is read from this process's own SASRuntimeHistory_<start>_<pid>.jsonl, not the shared SASRuntimeStatus.json, which two clients overwrite (see changes_new.md). (Claude Code Opus 5.5) -->

# <!-- custom: argparse reads the options; datetime stamps the run; json reads the history rows and writes the summary. (Claude Code Opus 5.5) -->
import argparse
import datetime
import json
# <!-- custom: os, re and struct handle the environment, INI lines and the save header. (Claude Code Opus 5.5) -->
import os
import re
import struct
# <!-- custom: sys, time and pathlib handle exit codes, polling waits and paths. (Claude Code Opus 5.5) -->
import sys
import time
from pathlib import Path

# <!-- custom: desktop_windows launches, screenshots and closes Civ4. (Claude Code Opus 5.5) -->
# <!-- custom: desktop_windows moved to LLM_Helpers/desktop on 2026-11-15, as it drives any app's windows, not only Civ4's, so its folder joins the import path. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "desktop"))
import desktop_windows
# <!-- custom: civ4_paths, in LLM_Helpers/lib, holds the Civ4 user folder, spelled out in eight scripts until 2026-12-02. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "LLM_Helpers" / "lib"))
import civ4_paths

# <!-- custom: importlib loads housekeeping/archive_old_files.py from its file for the folder upkeep at the end of a run, without a sys.path entry. (Claude code Opus 5.5) -->
import importlib.util

_ARCHIVE_SPEC = importlib.util.spec_from_file_location("archive_old_files", Path(__file__).resolve().parents[1] / "housekeeping" / "archive_old_files.py")
if _ARCHIVE_SPEC is None or _ARCHIVE_SPEC.loader is None:
	raise SystemExit("cannot load LLM_Helpers/housekeeping/archive_old_files.py")
archive_old_files = importlib.util.module_from_spec(_ARCHIVE_SPEC)
_ARCHIVE_SPEC.loader.exec_module(archive_old_files)
# <!-- custom: Likewise load diagnostics/toggle_dev_diagnostics.py to warn before launch when the development defines are only partly on, as when SAS_UI_DAWN_OF_MAN_ON alone was left at 1 (2026-11-19). (Claude code Opus 5.5) -->
_TOGGLE_SPEC = importlib.util.spec_from_file_location("toggle_dev_diagnostics", Path(__file__).resolve().parents[1] / "diagnostics" / "toggle_dev_diagnostics.py")
if _TOGGLE_SPEC is None or _TOGGLE_SPEC.loader is None:
	raise SystemExit("cannot load LLM_Helpers/diagnostics/toggle_dev_diagnostics.py")
toggle_dev_diagnostics = importlib.util.module_from_spec(_TOGGLE_SPEC)
_TOGGLE_SPEC.loader.exec_module(toggle_dev_diagnostics)

REPO_ROOT = next(p for p in Path(__file__).resolve().parents if p.name == "LLM_Helpers").parent
MOD_FOLDER = REPO_ROOT.name
USER_DIR = civ4_paths.USER_DIR
LOGS_DIR = USER_DIR / "Logs"
# <!-- custom: Write reports directly in Logs so an issue report can collect them with SGR and Runtime without tracking down separate run folders.
# The same Explorer view can sort these files by date or size, and the Logs archive can move them together.
# Optional PNGs can dwarf their JSON reports, so keep them in Downloads for separate review and cleanup. (GPT-6.1-Sol) -->
DEFAULT_OUTPUT_ROOT = LOGS_DIR
DEFAULT_SCREENSHOT_ROOT = Path(os.environ["USERPROFILE"]) / "Downloads" / "AdvCiv-SAS_LLM" / "autoplay_screenshots"

# <!-- custom: Outcomes, from best to worst. (Claude Code Opus 5.5) -->
COMPLETED = "COMPLETED"  # <!-- custom: autoplay ended as scheduled (Claude Code Opus 5.5) -->
ENDED_EARLY = "ENDED_EARLY"  # <!-- custom: autoplay ended for another recorded cause (victory, defeat, assertion, interruption...) (Claude Code Opus 5.5) -->
NOT_STARTED = "NOT_STARTED"  # <!-- custom: the save loaded but autoplay never started (Claude Code Opus 5.5) -->
STALLED = "STALLED"  # <!-- custom: Civ4 is alive but no turn progress for --stall-minutes (Claude Code Opus 5.5) -->
FAILURE_DIALOG = "FAILURE_DIALOG"  # <!-- custom: the Runtime dialog observer saw a runtime-error or crash dialog (Claude Code Opus 5.5) -->
EXITED = "EXITED"  # <!-- custom: Civ4 exited before autoplay ended (Claude Code Opus 5.5) -->
TIMED_OUT = "TIMED_OUT"  # <!-- custom: --timeout-minutes elapsed (Claude Code Opus 5.5) -->
REQUEST_FAILED = "REQUEST_FAILED"  # <!-- custom: SASAutoplayRequest.py raised an error naming this run's request, such as leaders not applied; a rejected request now stops before autoplay starts (Claude Code Opus 5.5) -->


def utc_now():
	return datetime.datetime.now(datetime.timezone.utc)


def stamp(moment):
	return moment.strftime("%Y%m%dT%H%M%SZ")


def save_mod_folder(save_path):
	# <!-- custom: A BtS save begins with a 4-byte version, then a 4-byte length and the mod path, e.g. "Mods\AdvCiv-SAS\"; an empty path means no mod. (Claude Code Opus 5.5) -->
	with open(save_path, "rb") as handle:
		header = handle.read(8 + 260)
	# <!-- custom: A file shorter than the header raised struct.error rather than this message; SASPilotClient.py shares this reader (Codex's review).
	# """+C+""" -->
	if len(header) < 8:
		raise ValueError("%s does not look like a Civ4 save (%d bytes)" % (save_path, len(header)))
	length = struct.unpack_from("<i", header, 4)[0]
	if length < 0 or length > 260:
		raise ValueError("%s does not look like a Civ4 save (mod path length %d)" % (save_path, length))
	if len(header) < 8 + length:
		raise ValueError("%s ends inside its mod path" % save_path)
	return header[8:8 + length].decode("latin-1")


GAME_OPTIONS_XML = REPO_ROOT / "Assets" / "XML" / "GameInfo" / "CIV4GameOptionInfos.xml"


# <!-- custom: Moved here from start_game.py on 2026-11-19 so --option serves autoplayed games too; start_game.py uses this copy. (Claude code Opus 5.5) -->
def game_options(base, names):
	# <!-- custom: The INI's GameOptions holds one digit per option in CIV4GameOptionInfos.xml order, so GAMEOPTION_ADVANCED_START, the first, is its first digit. (Claude code Opus 5.5) -->
	order = re.findall(r"<Type>(GAMEOPTION_[A-Z0-9_]+)</Type>", GAME_OPTIONS_XML.read_text(encoding="utf-8"))
	digits = list(base.ljust(len(order), "0"))
	for name in names:
		if name not in order:
			raise SystemExit("unknown game option %s" % name)
		digits[order.index(name)] = "1"
	return "".join(digits)


# <!-- custom: extra_lines appends further sections, such as SASPilotClient.py's [SASPilot]; added as an optional last parameter so existing callers are unchanged. (Claude code Fable 5.2) -->
def write_request_ini(base_ini, out_ini, turns, debug_mode, run_id, alias, game_settings, leaders=None, extra_lines=None):
	# <!-- custom: Copy the user's CivilizationIV.ini so graphics and audio settings match, then load this mod in a window and append the autoplay request.
	# game_settings overrides further existing keys by name, such as QuickStart and the [GAME] keys of a new game. (Claude Code Opus 5.5) -->
	text = base_ini.read_bytes().decode("latin-1")
	overrides = {"mod": "Mods\\%s" % MOD_FOLDER, "fullscreen": "0", "alias": alias}
	overrides.update((key.lower(), value) for key, value in game_settings.items())
	lines = []
	in_request = False
	# <!-- custom: A section the extra lines bring, such as [SASPilot], replaces the base INI's own, as ConfigObj rejects a file with the same section twice and an On = 0 would never apply (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	replaced = set(["sasautoplay"])
	# <!-- custom: Top-level headers only: a nested [[Name]] has a second bracket, which the pattern's [^\[\]] refuses, so it stays with its section and goes with it; the first pattern took [[Options]] for a new section and kept it after its parent was dropped (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	for extra in extra_lines or []:
		extra_header = re.match(r"\s*\[([^\[\]]+)\]", extra)
		if extra_header:
			replaced.add(extra_header.group(1).strip().lower())
	for line in text.splitlines():
		header = re.match(r"\s*\[([^\[\]]+)\]", line)
		if header:
			in_request = header.group(1).strip().lower() in replaced
		if in_request:
			continue
		key = re.match(r"\s*([A-Za-z]+)\s*=", line)
		if key and key.group(1).lower() in overrides:
			line = "%s = %s" % (key.group(1), overrides.pop(key.group(1).lower()))
		lines.append(line)
	if overrides:
		raise ValueError("%s lacks the keys %s" % (base_ini, ", ".join(sorted(overrides))))
	# <!-- custom: turns=None writes no request, so the game waits at turn 0 without autoplay: map_preview_dds.py needs a map with no cities yet (2026-11-12). (Claude code Opus 5.5) -->
	if turns is not None:
		lines += ["", "[SASAutoplay]", "Turns = %d" % turns, "DebugMode = %d" % int(debug_mode), "RunId = %s" % run_id]
		if leaders:
			lines.append("Leaders = %s" % leaders)
	if extra_lines:
		lines += [""] + list(extra_lines)
	lines.append("")
	out_ini.write_bytes("\r\n".join(lines).encode("latin-1"))


# <!-- custom: The per-run INIs our helpers write into the game folder, named by prefix, UTC or local time and process ID, such as SASAutoplay_20261123T102236Z_34312.ini, each with the .bak copy Civ4 leaves beside it.
# The whole name is matched, not the prefix alone: Codex's review (GPT-6.2-Sol) reproduced the first version deleting a hand-named SASStart_my_profile.ini. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
RUN_INI_NAME = re.compile(r"^SAS(Autoplay|Start|Load|Preview|Capture)_\d{8}T\d{6}Z?_\d+\.ini(\.bak)?$")
# <!-- custom: An INI younger than this may belong to another run that wrote it and has not launched Civ4 yet, which Codex's review also reproduced deleting; a launch takes seconds, so ten minutes leaves a wide margin. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
RUN_INI_MIN_AGE_SECONDS = 600


# <!-- custom: A run that leaves its client open, such as start_game.py or run_autoplay.py without --close, cannot remove its INI, since the game is still using it, so 53 SASAutoplay_*.ini and .bak files had piled up in the game folder.
# The next run removes them instead, but only while no Civ4 runs, as an open client may still be using its INI, and never keep, such as a --base-ini that happens to match; other INIs there, such as the user's, are never touched. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def remove_run_inis(civ4_dir=desktop_windows.DEFAULT_CIV4_DIR, keep=()):
	if desktop_windows.civ4_processes():
		return 0
	kept = {Path(path).resolve() for path in keep}
	cutoff = time.time() - RUN_INI_MIN_AGE_SECONDS
	removed = 0
	for path in Path(civ4_dir).iterdir():
		# <!-- custom: The cleanup is optional, so a folder with a matching name, a locked file or one another run removed first is skipped rather than stopping the launch; Codex's review (GPT-6.2-Sol) reproduced a PermissionError from such a folder. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		try:
			if RUN_INI_NAME.match(path.name) and path.is_file() and path.resolve() not in kept and path.stat().st_mtime < cutoff:
				path.unlink()
				removed += 1
		except OSError:
			continue
	return removed


def find_history(pid, since):
	# <!-- custom: Runtime names its history SASRuntimeHistory_<processStartUtc>_<pid>.jsonl; the PID alone could match an older run. (Claude Code Opus 5.5) -->
	for path in LOGS_DIR.glob("SASRuntimeHistory_*_%d.jsonl" % pid):
		if path.stat().st_mtime >= since.timestamp() - 5:
			return path
	return None


# <!-- custom: since, a UTC stamp, skips rows recorded before it: a reused client's history also holds its earlier games, whose AUTOPLAY_ENDED would have ended this run at once.
# A launched client's rows all come after its launch, so the filter changes nothing there. (Claude code Opus 5.5) -->
def read_records(path, since=None):
	records = []
	with open(path, encoding="utf-8", errors="replace") as handle:
		for line in handle:
			line = line.strip()
			if not line:
				continue
			try:
				record = json.loads(line)
			except ValueError:
				continue  # <!-- custom: an append in progress; the next poll reads it whole (Claude Code Opus 5.5) -->
			if since is not None and record.get("recordedUtc", "~")[:15] < since[:15]:
				continue
			records.append(record)
	return records


def read_exit_observation(pid, since):
	for path in LOGS_DIR.glob("SASRuntimeExit_*_%d.json" % pid):
		if path.stat().st_mtime >= since.timestamp() - 5:
			try:
				return json.loads(path.read_text(encoding="utf-8-sig"))
			except ValueError:
				return None
	return None


def newer_files(folder, pattern, since):
	cutoff = since.timestamp() - 2
	return sorted(str(p) for p in folder.rglob(pattern) if p.stat().st_mtime >= cutoff)


# <!-- custom: before, the paths that existed when the run began: a reused client writes a new SGR file for each load under the same PID, and its earlier one, still inside the mtime window, had matched first (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
# <!-- custom: Each save's (mtime_ns, size), read once per file; one that disappears between the listing and its read, such as an autosave another client rotates, is skipped, as a second stat could raise and lose the report (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def save_stamps():
	stamps = {}
	for path in (USER_DIR / "Saves").rglob("*.CivBeyondSwordSave"):
		try:
			info = path.stat()
		except OSError:
			continue
		stamps[str(path)] = (info.st_mtime_ns, info.st_size)
	return stamps


# <!-- custom: before, added for a reused client, lists the SGR logs that existed before the run, so an older log of the same client is not taken for this run's (Claude code Opus 5.5) -->
def own_game_record(candidates, run_id, pid, before=()):
	# <!-- custom: SGR199+ names the writing client's processId in its session header and the request's RunId in its INI settings snapshot.
	# Either identifies this run's file; other clients' files name their own.
	# A DLL built before SGR199 has the RunId only. (Claude Code Opus 5.5) -->
	run_marker = "SASAutoplay.RunId=%s" % run_id
	pid_marker = " processId=%d " % pid
	for path in candidates:
		if path in before:
			continue
		with open(path, encoding="latin-1") as handle:
			for line in handle:
				if line.startswith("GAME_RECORD_SESSION_SETTINGS") and run_marker in line:
					return path
				if line.startswith("GAME_RECORD_") and " processUtc=" in line and pid_marker in line:
					return path
	return None


def python_errors(since):
	path = LOGS_DIR / "PythonErr.log"
	if not path.exists() or path.stat().st_mtime < since.timestamp() or path.stat().st_size == 0:
		return []
	return path.read_text(encoding="latin-1").splitlines()[-30:]


def summarize_transitions(records):
	state = {"loaded": False, "started": None, "ended": None, "turn": -1, "lastPopup": None, "completedTurn": -1}
	for record in records:
		if record.get("gameTurn", -1) >= 0:
			state["turn"] = record["gameTurn"]
		if record.get("record") == "player_turn_summary":
			state["completedTurn"] = max(state["completedTurn"], record.get("gameTurn", -1))
		if record.get("record") != "transition":
			continue
		if record.get("state") == "PLAYING" and record.get("reason") == "LOAD_GAME_NATIVE_READY":
			# <!-- custom: A load starts the game this run plays, so what a reused client's earlier game recorded no longer counts: the time filter alone kept an AUTOPLAY_ENDED or turn summary from the same second (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			state.update({"started": None, "ended": None, "completedTurn": -1, "lastPopup": None})
			state["loaded"] = True
		if record.get("reason") == "AUTOPLAY_STARTED":
			state["started"] = record
		if record.get("reason") == "AUTOPLAY_ENDED":
			state["ended"] = record
		if record.get("buttonPopupAwaitingInteraction"):
			state["lastPopup"] = {k: record.get(k) for k in ("buttonPopupType", "buttonPopupTypeId", "buttonPopupFocusedUtc", "gameTurn")}
	return state


def request_error(launched, run_id):
	# <!-- custom: PythonErr.log is shared by every client, so count only an error naming this run's RunId: another client's bad request once marked a normal run REQUEST_FAILED. See KI#1081. (Claude Code Opus 5.5) -->
	return any("[SASAutoplay RunId=%s]" % run_id in line for line in python_errors(launched))


def wait_for_outcome(pid, launched, args, run_id):
	deadline = time.monotonic() + args.timeout_minutes * 60
	start_deadline = time.monotonic() + args.start_minutes * 60
	last_size = -1
	last_progress = time.monotonic()
	history = None
	state = summarize_transitions([])
	ended_seen = None
	while True:
		time.sleep(2)
		alive = desktop_windows.process_alive(pid)
		if history is None:
			history = find_history(pid, launched)
		if history is not None:
			size = history.stat().st_size
			if size != last_size:
				last_size = size
				last_progress = time.monotonic()
				state = summarize_transitions(read_records(history, stamp(launched)))
				if args.verbose:
					print("  turn=%d loaded=%d autoplay=%s" % (state["turn"], state["loaded"], "ENDED" if state["ended"] else ("ON" if state["started"] else "-")), flush=True)
		if state["ended"] is not None:
			cause = state["ended"].get("autoplayEndCause")
			# <!-- custom: A scheduled end is published from CvGame::doTurn before that turn's completion (SGR's END_GAME_TURN and TURN_COMPLETED, the runtime's player_turn_summary), so closing on it raced the last turn's end.
			# Two runs of the same save and turns closed 260 ms and 426 ms after it, and only the second recorded T204's end, so compare_sasgamerecord_rng.py saw their lifecycles part at the last checkpoint (Codex's review of run_before_after.py, 2026-11-29).
			# Wait for that turn's summary, up to 30 s for a client that never writes one. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if cause == "SCHEDULED" and alive and state["completedTurn"] < state["ended"].get("gameTurn", -1):
				if ended_seen is None:
					ended_seen = time.monotonic()
				if time.monotonic() - ended_seen < 30:
					continue
			return (COMPLETED if cause == "SCHEDULED" else ENDED_EARLY), state, history
		if not alive:
			return EXITED, state, history
		observation = read_exit_observation(pid, launched)
		if observation and observation.get("failureDialog"):
			return FAILURE_DIALOG, state, history
		# <!-- custom: SASAutoplayRequest.py now rejects a bad request before arming any turns, so autoplay never starts and the run used to wait out --start-minutes as NOT_STARTED, as Codex's 2026-11-10 review found; stop as soon as the request's error appears. (Claude Code Opus 5.5) -->
		if state["started"] is None and request_error(launched, run_id):
			return REQUEST_FAILED, state, history
		if state["started"] is None and time.monotonic() > start_deadline:
			return NOT_STARTED, state, history
		if state["started"] is not None and time.monotonic() - last_progress > args.stall_minutes * 60:
			return STALLED, state, history
		if time.monotonic() > deadline:
			return TIMED_OUT, state, history


# <!-- custom: run_autoplay.py closed or refused any open client and launched its own, about a minute of start-up each run, although SASPilot's start --save had loaded a save inside the open client since 2026-11-28.
# The user asked on 2026-12-01 why an agent had closed its test client just to start the next run ("isn't it wasteful?"), and for the same here: a run from a save now loads it in the one open AdvCiv-SAS client whose SASPilot answers, then starts autoplay there, and --relaunch keeps the old way.
# A new game, Debug Mode or --multiple still launch, as do clients without SASPilot, such as this script's own --keep-open ones, which run without it. (Claude code Opus 5.5) -->
# <!-- custom: Added to open the client's SASPilotConsole, as SASPilotClient.py does for its commands: the runner sent none, so no console showed beside the game it autoplayed (the user, 2026-12-01).
# It shows the run's start and outcome; the client loads each later run's save, so the console stays up across runs. --no-console or SAS_PILOT_CONSOLE_ON=0 leave it closed, and a --no-saspilot comparison run opens none.
# A console opens only on an existing log, which a freshly launched client, sent no command yet, does not have, so the empty log is created first: the first launch test opened no console.
# A new console prints only the lines written after it skips the old ones, which it marks with "following" in <log>.watch, so the start row waits for it, up to 10 s: written first, the console showed the outcome alone, and written on its PID alone, it could still be skipped (Codex's review).
# Returns the log, for the run's end row. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def open_run_console(pid, save, args, run_id):
	pilot = saspilot_client()
	log = pilot.log_path(pid)
	if log is None:
		return None
	if not log.exists():
		log.touch()
	# <!-- custom: Changed to settle_client_windows, shared with SASPilot's 'start': the first version opened the console before a fresh client had a window, so neither the game nor the console was placed. (Claude code Opus 5.5) -->
	pilot.settle_client_windows(pid)
	# <!-- custom: Changed to wait for the console whoever opened it: the first version waited only when ensure_watcher opened one, but a console another caller opened may still be skipping old lines, so the start row could be lost (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	marker = log.with_suffix(".watch")
	ready = time.monotonic() + 10
	while time.monotonic() < ready:
		try:
			state = json.loads(marker.read_text(encoding="ascii"))
		except (OSError, ValueError):
			state = {}
		if state.get("following") or not (state.get("opening") or state.get("pid")):
			break
		time.sleep(0.2)
	pilot.log_runner_step(pid, "autoplay", {"event": "start", "turns": args.turns, "save": save is not None and save.name or "new game", "run": run_id}, None, log)
	return log


def saspilot_client():
	if str(REPO_ROOT / "SASPilot") not in sys.path:
		sys.path.insert(0, str(REPO_ROOT / "SASPilot"))
	import SASPilotClient
	return SASPilotClient


# <!-- custom: "yes", "no" when the client runs no SASPilot (no hello.json in its mailbox), or "busy" when it has one but did not answer, such as during a long AI turn: the first version read busy as no and closed the client for a fresh launch (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
# <!-- custom: Renamed on 2026-12-04 from SASPilot's old nickname; see retired_names.md. (Claude code Opus 5.5) -->
def saspilot_answers(pid):
	pilot = saspilot_client()
	if not (pilot.MAILBOX_ROOT / str(pid) / "hello.json").exists():
		return "no"
	try:
		pilot.call(pid, "ping", {}, 30.0)
		return "yes"
	except Exception:  # <!-- custom: a timeout or a tick error; the client's state is unknown, so it is left alone (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		return "busy"


# <!-- custom: Leaving a Huge late game in place has crashed the EXE (KI#1084), so a failed load or request closes what is left of the client and the caller launches a fresh one, as SASPilot's start does. See KI#1084. (Claude code Opus 5.5) -->
# <!-- custom: Only a client that died falls back to a launch: a refusal, such as 'menu' refusing an open diplomacy screen, or an autoplay already running, stops the run with the client left as it was, as the first version closed it for any failure, the user's game included (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def autoplay_in_running(pid, save, args):
	pilot = saspilot_client()
	status = pilot.call(pid, "ping", {}, 30.0)
	if status.get("autoPlayTurns"):
		sys.exit("Civ4 %d is already autoplaying (%d turns left); wait for it or pass --relaunch" % (pid, status["autoPlayTurns"]))
	# <!-- custom: A client SASPilotClient.py started holds popups, which would change the autoplay, so menu switches holding off as it starts the load, and SASPilot keeps it off through the load: switched off after it, popups the load raised had been held already; switched off before menu, a refused load left the current game's choices handed back (Codex's reviews). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	try:
		pilot.load_game(pid, save, args.start_minutes * 60, held=False)
	except Exception as error:
		if desktop_windows.process_state(pid) != "gone":
			sys.exit("could not load %s in Civ4 %d, client left open (a refused load leaves its game as it was; a load that started may have changed it): %s" % (save.name, pid, error))
		print("Civ4 %d ended while loading in place (%s); launching a fresh client. See KI#1084." % (pid, error), flush=True)
		return False
	pilot.call(pid, "autoplay", {"turns": args.turns}, 60.0)
	return True


def close_civ4(pid, wait_seconds=90):
	# <!-- custom: Ask politely first; force only if the window does not close, so logs are flushed by Civ4's own shutdown. (Claude Code Opus 5.5) -->
	# <!-- custom: An exit passes through "exiting" while DLLs unload and may write their last logs, so only a client still exiting after 15 s counts as hung at exit (KI#1102). (Claude code Opus 5.5) -->
	# <!-- custom: A client already exiting has no window to close, so the grace period runs for it too; the first version skipped it then, as Codex's review (GPT-6.2-Sol) found. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	requested = desktop_windows.request_close(pid)
	if requested or desktop_windows.process_state(pid) == "exiting":
		end = time.monotonic() + (wait_seconds if requested else 16)
		exiting_since = None
		while time.monotonic() < end:
			state = desktop_windows.process_state(pid)
			if state == "gone":
				return "CLOSED"
			if state == "exiting":
				exiting_since = exiting_since or time.monotonic()
				if time.monotonic() - exiting_since > 15:
					break
			time.sleep(1)
	# <!-- custom: A client that quit but hangs at exit (KI#1102) holds Civ4's single-instance lock, as inferred, so it is ended too; TerminateProcess on a handle of its own replaces taskkill /F, which left one in place on 2026-11-26. (Claude code Opus 5.5) -->
	state = desktop_windows.process_state(pid)
	if state == "gone":
		return "CLOSED"
	ended, message = desktop_windows.terminate_process(pid)
	if state == "exiting":
		return "CLOSED_HUNG_ENDED" if ended else "CLOSED_HUNG"
	return "KILLED" if ended else "KILL_FAILED"


def main():
	parser = argparse.ArgumentParser(description="Launch Civ4 into a save, run AI Auto Play for N turns, report the outcome and exit.")
	parser.add_argument("save", type=Path, nargs="?", help="the .CivBeyondSwordSave to load; it is only read. Omit it with --new-game")
	parser.add_argument("--new-game", action="store_true", help="start a new game with QuickStart instead of loading a save; the base INI's [GAME] settings apply unless overridden below")
	parser.add_argument("--map", help="map script name without .py, e.g. Pangaea")
	parser.add_argument("--world-size", help="e.g. WORLDSIZE_STANDARD")
	parser.add_argument("--speed", help="e.g. GAMESPEED_NORMAL")
	parser.add_argument("--handicap", help="e.g. HANDICAP_NOBLE")
	parser.add_argument("--era", help="e.g. ERA_ANCIENT")
	parser.add_argument("--climate", help="e.g. CLIMATE_TEMPERATE")
	parser.add_argument("--sea-level", help="e.g. SEALEVEL_MEDIUM")
	parser.add_argument("--fixed-seeds", action="store_true", help="set SyncRandSeed and MapRandSeed to 1 for a repeatable new game")
	parser.add_argument("--option", action="append", default=[], help="turn on a game option for --new-game, such as GAMEOPTION_ADVANCED_START; repeatable")
	# <!-- custom: QuickStart gives Advanced Start 0 points, since only Custom Game sets them, so on 2026-11-19 testing the shared Advanced Start target lookup needed this; every civ player gets the points at game start and autoplay's AI spends them. (Claude code Opus 5.5) -->
	parser.add_argument("--advanced-start-points", type=int, help="with --option GAMEOPTION_ADVANCED_START, give every civ player this many Advanced Start points at game start")
	parser.add_argument("--leaders", help="comma-separated leader types for the civ slots in order, '-' keeping a random one, e.g. LEADER_ALEXANDER,-,LEADER_MANSA_MUSA (needs an SGR199+ DLL)")
	parser.add_argument("--turns", type=int, required=True, help="AI Auto Play turns; counts the loaded turn, so 5 from T0 plays T0-T4")
	# <!-- custom: Debug Mode seems to change the AI's game: from one save, runs with and without it diverged by T84 while same-mode pairs matched.
	# Offered for watching, not for comparisons. See KI#1080. (Claude Code Opus 5.5) -->
	parser.add_argument("--debug-mode", action="store_true", help="turn on Debug Mode (whole map visible) before autoplay starts; it seems to change the game, so leave it off for comparisons (KI#1080)")
	# <!-- custom: Was --keep-open, closing by default: on 2026-12-10 a 207-turn comparison run closed its game at once while the user was still looking at it, so the game now stays open for a look, and --close is for chained legs, which need each client gone before the next. (Claude code Opus 5.5) -->
	parser.add_argument("--close", action="store_true", help="close Civ4 after the outcome, as chained legs need; by default it stays open to look at")
	parser.add_argument("--multiple", action="store_true", help="allow other Civ4 clients to be running and pass Civ4's 'multiple' argument")
	parser.add_argument("--relaunch", action="store_true", help="close an open AdvCiv-SAS client and launch a fresh one, rather than loading the save in it")
	parser.add_argument("--no-saspilot", action="store_true", help="launch without SASPilot, as for before/after comparisons; such a client cannot be reused by a later run")
	parser.add_argument("--no-console", action="store_true", help="do not open SASPilotConsole beside the client, which shows the run's start and outcome; SAS_PILOT_CONSOLE_ON=0 in SASSessionTunables.py turns it off too")
	parser.add_argument("--timeout-minutes", type=float, default=240)
	parser.add_argument("--stall-minutes", type=float, default=15, help="no turn progress for this long while autoplaying counts as STALLED")
	parser.add_argument("--start-minutes", type=float, default=5, help="autoplay must start within this long after launch")
	parser.add_argument("--base-ini", type=Path, default=USER_DIR / "CivilizationIV.ini")
	parser.add_argument("--civ4-dir", type=Path, default=desktop_windows.DEFAULT_CIV4_DIR)
	parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_ROOT, help="directory for JSON reports")
	parser.add_argument("--screenshot-root", type=Path, default=DEFAULT_SCREENSHOT_ROOT, help="directory for optional final PNGs")
	parser.add_argument("--no-screenshot", action="store_true", help="skip the optional final window capture")
	parser.add_argument("--verbose", action="store_true")
	args = parser.parse_args()

	game_settings = {}
	if args.new_game:
		if args.save is not None:
			sys.exit("pass either a save or --new-game, not both")
		save = None
		game_settings["QuickStart"] = "1"
		for key, value in (("Map", args.map), ("WorldSize", args.world_size), ("GameSpeed", args.speed), ("QuickHandicap", args.handicap), ("Era", args.era), ("Climate", args.climate), ("SeaLevel", args.sea_level)):
			if value:
				game_settings[key] = value
		if args.fixed_seeds:
			game_settings["SyncRandSeed"] = "1"
			game_settings["MapRandSeed"] = "1"
		if args.option:
			current = re.search(r"(?mi)^\s*GameOptions\s*=\s*(\d+)", args.base_ini.read_bytes().decode("latin-1"))
			game_settings["GameOptions"] = game_options(current.group(1) if current else "", args.option)
		if args.advanced_start_points is not None and "GAMEOPTION_ADVANCED_START" not in args.option:
			sys.exit("--advanced-start-points needs --option GAMEOPTION_ADVANCED_START")
	else:
		if args.option or args.advanced_start_points is not None:
			sys.exit("--option and --advanced-start-points apply to --new-game only; a save already has its options")
		if args.save is None:
			sys.exit("pass a save, or --new-game")
		if args.leaders:
			sys.exit("--leaders applies to --new-game only; a save already has its leaders")
		save = args.save.resolve()
		if not save.is_file():
			sys.exit("save not found: %s" % save)
		mod_path = save_mod_folder(save)
		if mod_path.strip("\\").lower() != ("Mods\\%s" % MOD_FOLDER).lower():
			sys.exit("%s was saved with mod %r, not Mods\\%s" % (save.name, mod_path, MOD_FOLDER))
		# <!-- custom: QuickStart would start a new game instead of loading the save. (Claude Code Opus 5.5) -->
		game_settings["QuickStart"] = "0"
		# <!-- custom: The save brings its own map, but Civ4 checks the INI's last map script at startup: the user's C2C_Arboria from Caveman2Cosmos raised "Map script not found" in an assertion-enabled DLL. (Claude Code Opus 5.5) -->
		game_settings["Map"] = "Pangaea"
	if args.turns <= 0:
		sys.exit("--turns must be positive")
	running = desktop_windows.civ4_processes()
	reuse_pid = None
	if running and not args.multiple:
		# <!-- custom: A client of another mod, or one whose mod its command line does not name, such as a Civ4 started from Steam, is the user's and stops the run as before; a SASPilot answer proves an AdvCiv-SAS client. (Claude code Opus 5.5) -->
		answer = None
		# <!-- custom: Only a client of the install --civ4-dir names is reused: Codex's review (2026-12-02) found a sole answering client taken whatever its EXE, so a run meant for the user's GOG copy could play on the Steam game, or the reverse. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		same_install = len(running) == 1 and desktop_windows.client_exe_dir(running[0][1]) is not None and os.path.normcase(str(desktop_windows.client_exe_dir(running[0][1]).resolve())) == os.path.normcase(str(Path(args.civ4_dir).resolve()))
		if save is not None and not args.relaunch and not args.debug_mode and not args.no_saspilot and same_install:
			answer = saspilot_answers(running[0][0])
		if answer == "busy":
			sys.exit("Civ4 %d has SASPilot but did not answer, perhaps mid-turn; wait, or pass --relaunch to close it" % running[0][0])
		if answer == "yes":
			reuse_pid = running[0][0]
		else:
			others = [str(pid) for pid, cmd in running if desktop_windows.client_mod(cmd).lower() != MOD_FOLDER.lower()]
			if others:
				sys.exit("Civ4 is running with another or an unnamed mod (%s); close it or pass --multiple" % ", ".join(others))
			# <!-- custom: Agents may close an AdvCiv-SAS client to start their own (the user's rule, 2026-11-12), so this closes it rather than stopping. (Claude code Opus 5.5) -->
			for pid, _ in running:
				result = close_civ4(pid)
				print("closing Civ4 %d for a fresh client: %s" % (pid, result), flush=True)
				# <!-- custom: A client that would not close keeps Civ4's single-instance lock, so launching beside it fails (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				if result not in ("CLOSED", "CLOSED_HUNG_ENDED", "KILLED"):
					sys.exit("Civ4 %d did not close (%s); close it by hand" % (pid, result))
	# <!-- custom: Removes earlier runs' INIs left behind by clients kept open; see remove_run_inis. (Claude code Opus 5.5) -->
	removed = remove_run_inis(args.civ4_dir, keep=(args.base_ini,))
	if removed:
		print("removed %d leftover per-run INI file(s) from earlier runs" % removed, flush=True)
	majority, odd = toggle_dev_diagnostics.read_mixed_values()
	if odd:
		print("warning: development defines are mostly %s, but not %s; run LLM_Helpers/diagnostics/toggle_dev_diagnostics.py on or off to make them consistent" % (majority, ", ".join(odd)), flush=True)
	# <!-- custom: The run's end is read from SASRuntimeHistory_*.jsonl, which only SAS_RUNTIME_STATUS_ON writes: with it at 0 a run played its turns and then waited out the whole timeout, about 5 minutes, before reporting no outcome.
	# Refuse before launching instead.
	# Read from the mod copy being launched, under --civ4-dir's Mods, not this checkout: with separate copies, this checkout's value could refuse a valid run or let a timed-out one start (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	launched_defines = args.civ4_dir / "Mods" / MOD_FOLDER / toggle_dev_diagnostics.DEFINES_RELATIVE
	if toggle_dev_diagnostics.get_value({toggle_dev_diagnostics.DEFINES_RELATIVE: launched_defines.read_bytes().decode("utf-8")}, "SAS_RUNTIME_STATUS_ON") <= 0:
		sys.exit("SAS_RUNTIME_STATUS_ON is 0 in %s, so the run's end could not be seen; run LLM_Helpers/diagnostics/toggle_dev_diagnostics.py on first" % launched_defines)

	# <!-- custom: The SGR logs and saves that exist already, so the report names only this run's; see own_game_record. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	records_before = set(str(p) for p in LOGS_DIR.glob("SASGameRecord_*.log"))
	# <!-- custom: With each save's time and size, so one written again under its old name, such as an autosave, still counts as this run's (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	saves_before = save_stamps()
	launched = utc_now()
	run_id = "%s_%d" % (stamp(launched), os.getpid())
	args.output_root.mkdir(parents=True, exist_ok=True)
	ini_name = "SASAutoplay_%s.ini" % run_id
	ini_path = args.civ4_dir / ini_name
	extra_lines = [] if args.advanced_start_points is None else ["AdvancedStartPoints = %d" % args.advanced_start_points]
	# <!-- custom: SASPilot on in the clients this launches, so the next run from a save can load it in this one rather than relaunch; it only polls its mailbox each frame and the game does not depend on it.
	# The session ID is this run's, as SASPilotClient.py start writes its own. (Claude code Opus 5.5) -->
	# <!-- custom: HoldPopups = 0, as holding popups would change what the autoplay does; --no-saspilot leaves SASPilot off for comparisons, where even its polling is a difference between legs (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.no_saspilot:
		extra_lines += ["", "[SASPilot]", "On = 0"]
	else:
		extra_lines += ["", "[SASPilot]", "On = 1", "Session = %s" % run_id, "HoldPopups = 0"]
	write_request_ini(args.base_ini, ini_path, args.turns, args.debug_mode, run_id, "Autoplay", game_settings, args.leaders, extra_lines)
	if save is None:
		arguments = "ini=%s" % ini_name
	else:
		# <!-- custom: /FXSLOAD must come first and be quoted: placed after ini= or unquoted, Civ4 opened at the main menu. (Claude Code Opus 5.5) -->
		arguments = '/FXSLOAD="%s" ini=%s' % (save, ini_name)
	if args.multiple:
		arguments += " multiple"
	pid = None
	reused = False
	closed = "LEFT_OPEN"
	try:
		if reuse_pid is not None and autoplay_in_running(reuse_pid, save, args):
			pid = reuse_pid
			reused = True
			print("loaded %s in running Civ4 %d" % (save.name, pid), flush=True)
		else:
			pid = desktop_windows.launch_detached(arguments, args.civ4_dir)
			print("launched pid %d: %s" % (pid, arguments), flush=True)

		bConsole = not args.no_saspilot and not args.no_console
		log = None
		if bConsole:
			# <!-- custom: Made a warning, as the console is only for watching: raised here, a console failure skipped the outcome and the cleanup closed a fresh client (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			try:
				log = open_run_console(pid, save, args, run_id)
			except Exception as error:
				print("warning: SASPilotConsole not opened: %s" % error, flush=True)
		outcome, state, history = wait_for_outcome(pid, launched, args, run_id)
		if log is not None:
			# <!-- custom: Changed to the log found at the start: a client that exited has no process left to find its log by, so the EXITED outcome, the one most worth seeing, was lost (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			try:
				saspilot_client().log_runner_step(pid, "autoplay", {"event": "end", "outcome": outcome, "run": run_id}, state and state.get("turn"), log)
			except Exception as error:
				print("warning: could not write the run's end to the SASPilot log: %s" % error, flush=True)
		finished = utc_now()
		screenshot = None
		if not args.no_screenshot and desktop_windows.process_alive(pid):
			try:
				# <!-- custom: Use capture UTC and the Civ4 PID so screenshots from parallel runs can share one sortable folder. (GPT-6.1-Sol) -->
				screenshot_name = "SASAutoplay_%s_%d_final.png" % (stamp(utc_now()), pid)
				screenshot_path = args.screenshot_root / screenshot_name
				screenshot = str(desktop_windows.screenshot(pid, screenshot_path)[0])
			except Exception as error:  # <!-- custom: a screenshot is evidence, not a requirement (Claude Code Opus 5.5) -->
				screenshot = "failed: %s" % error
	finally:
		# <!-- custom: A failed log read or Ctrl+C used to skip shutdown and leave the request INI behind.
		# Close only the client this runner launched.
		# Keep its INI if the user asked to leave that client open. (GPT-6.1-Sol) -->
		# <!-- custom: A reused client is left open, as the next run can use it again; its INI was never read, so it goes. (Claude code Opus 5.5) -->
		if reused:
			closed = "REUSED_LEFT_OPEN"
		if reused or pid is None or args.close:
			try:
				if pid is not None and not reused:
					# <!-- custom: Any state but gone goes to close_civ4, as a client already exiting may hang there (KI#1102); process_alive counts it as ended, so it skipped the cleanup, as Codex's review (GPT-6.2-Sol) found. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
					closed = close_civ4(pid) if desktop_windows.process_state(pid) != "gone" else "ALREADY_EXITED"
			finally:
				# <!-- custom: Civ4 also leaves a .bak copy of the INI it was started with; 56 of them had piled up in the game folder by 2026-11-12. (Claude code Opus 5.5) -->
				for leftover in (ini_path, ini_path.with_name(ini_path.name + ".bak")):
					try:
						leftover.unlink()
					except OSError:
						pass
	time.sleep(2)

	errors = python_errors(launched)
	if outcome == COMPLETED and request_error(launched, run_id):
		outcome = REQUEST_FAILED
	ended = state["ended"] or {}
	game_records = [p for p in newer_files(LOGS_DIR, "SASGameRecord_*.log", launched) if p not in records_before]
	summary = {
		"outcome": outcome,
		"pid": pid,
		"reusedClient": reused,
		"save": str(save) if save else None,
		"newGameSettings": game_settings if args.new_game else None,
		"requestedTurns": args.turns,
		"debugMode": args.debug_mode,
		"startTurn": (state["started"] or {}).get("gameTurn"),
		"endTurn": ended.get("gameTurn"),
		"lastTurnSeen": state["turn"],
		"autoplayEndCause": ended.get("autoplayEndCause"),
		"autoplaySeconds": (ended.get("previousDurationMilliseconds", -1) / 1000.0) if ended else None,
		"launchedUtc": stamp(launched),
		"finishedUtc": stamp(finished),
		"wallSeconds": round((finished - launched).total_seconds(), 1),
		"civ4": closed,
		"exitObservation": {k: (read_exit_observation(pid, launched) or {}).get(k) for k in ("outcome", "exitCode", "failureDialog")},
		"lastAwaitedPopup": state["lastPopup"],
		"runtimeHistory": str(history) if history else None,
		"gameRecord": own_game_record(game_records, run_id, pid, records_before),
		"gameRecordsSinceLaunch": game_records,
		"newSaves": sorted(p for p, stamp_now in save_stamps().items() if saves_before.get(p) != stamp_now),
		"pythonErrors": errors,
		"screenshot": screenshot,
	}
	if args.multiple:
		summary["note"] = "Other clients may have written some gameRecordsSinceLaunch and newSaves; gameRecord is this run's own."
	# <!-- custom: Publish the run-specific summary only after its contents are complete, so readers see a complete report when its final filename appears. (GPT-6.1-Sol) -->
	summary_path = args.output_root / ("SASAutoplay_%s.json" % run_id)
	summary_temp = summary_path.with_suffix(".tmp")
	summary_text = json.dumps(summary, indent=2)
	summary_temp.write_text(summary_text, encoding="utf-8")
	summary_temp.replace(summary_path)
	print(summary_text)
	print("summary: %s" % summary_path)
	# <!-- custom: Tidies the folders this runner fills, Logs and the autoplay screenshots, once its own client is closed: a folder over 1,000 entries keeps its newest 1,000 and moves the rest into an old_<UTC> subfolder.
	# The user asked on 2026-11-12 for upkeep that agents need not remember, as Logs had grown to 5,363 files; archive_crowded does nothing while any Civ4 runs, such as a client left open with --keep-open. (Claude code Opus 5.5) -->
	try:
		archive_old_files.archive_crowded()
		# <!-- custom: Then the dump report, which prints only when the crash dumps pass 5 GB or a Temp copy is over a week old (user's request, 2026-11-18). (Claude code Opus 5.5) -->
		archive_old_files.dump_report(quiet=True)
	except OSError as error:
		print("folder upkeep skipped: %s" % error)
	sys.exit(0 if outcome == COMPLETED else 1)


if __name__ == "__main__":
	main()
