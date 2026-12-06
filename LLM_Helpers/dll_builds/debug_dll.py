#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Look inside the game DLL with WinDbg's console debugger, CDB: list the Civ4 processes, check which of their threads are hidden from debuggers, print a running game's stacks, save a full dump of it, or analyze a crash dump.

# <!-- custom: On 2026-11-18 the DLL Debugging Guide's recipes were PowerShell blocks, and its tests ran from scratchpad scripts the next session could not see.
# This keeps the recipes that every debugging session needs in one place; the one-off breakpoint experiments stay in Downloads/AdvCiv-SAS_LLM/debugger_trials/.
# See README_DLL_Debugging.md for what works on the Steam game and why breakpoints on the main thread end it. (Claude code Opus 5.5) -->
# <!-- custom: argparse reads the subcommands; ctypes queries threads and processes through the Windows API; json reads PowerShell's process list. (Claude code Opus 5.5) -->
import argparse
import ctypes
import json
# <!-- custom: os and pathlib handle paths; subprocess runs CDB and PowerShell; sys gives the exit and the running Python; wintypes gives the Windows API's types. (Claude code Opus 5.5) -->
import os
import subprocess
import sys
from ctypes import wintypes
from pathlib import Path

# <!-- custom: civ4_paths, in CI's shared lib, holds where the Civ4 install is, shared with the other scripts (2026-12-02). (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / ".github" / "workflows" / "lib"))
import civ4_paths

REPO = Path(__file__).resolve().parents[2]
DEBUG_OPT_SYMBOLS = REPO / "CvGameCoreDLL" / "Project" / "temp_files" / "Debug-opt"
CDB = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WindowsApps" / "cdbX86.exe"

TH32CS_SNAPTHREAD = 0x00000004
THREAD_QUERY_INFORMATION = 0x0040
THREAD_HIDE_FROM_DEBUGGER = 0x11


class THREADENTRY32(ctypes.Structure):
	_fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ThreadID", wintypes.DWORD), ("th32OwnerProcessID", wintypes.DWORD), ("tpBasePri", wintypes.LONG), ("tpDeltaPri", wintypes.LONG), ("dwFlags", wintypes.DWORD)]


def civ4_processes():
	command = "Get-CimInstance Win32_Process -Filter \"Name='Civ4BeyondSword.exe'\" | Select-Object ProcessId, @{n='Started';e={$_.CreationDate.ToString('s')}}, CommandLine | ConvertTo-Json -Compress"
	output = subprocess.run(["powershell.exe", "-NoProfile", "-Command", command], capture_output=True, text=True).stdout.strip()
	if not output:
		return []
	rows = json.loads(output)
	return rows if isinstance(rows, list) else [rows]


def cdb_path():
	if not CDB.exists():
		sys.exit("cdbX86.exe not found at %s; install WinDbg from the Microsoft Store" % CDB)
	return str(CDB)


def thread_ids(pid):
	kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
	snapshot = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPTHREAD, 0)
	entry = THREADENTRY32()
	entry.dwSize = ctypes.sizeof(THREADENTRY32)
	ids = []
	ok = kernel32.Thread32First(snapshot, ctypes.byref(entry))
	while ok:
		if entry.th32OwnerProcessID == pid:
			ids.append(entry.th32ThreadID)
		ok = kernel32.Thread32Next(snapshot, ctypes.byref(entry))
	kernel32.CloseHandle(snapshot)
	return ids


def thread_states(pid):
	# <!-- custom: Codex's review of the guide's first PowerShell version found it printed only hidden threads and dropped failed queries, so an empty answer could not be told from a query that never ran.
	# Each thread therefore reports HIDDEN, not hidden or UNKNOWN, and the main thread is the one created first, as Civ4's main thread was in every check of 2026-11-18. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
	ntdll = ctypes.WinDLL("ntdll")
	kernel32.OpenThread.restype = wintypes.HANDLE
	rows = []
	for tid in thread_ids(pid):
		handle = kernel32.OpenThread(THREAD_QUERY_INFORMATION, False, tid)
		if not handle:
			rows.append((tid, None, "UNKNOWN (cannot open, error %d)" % ctypes.get_last_error()))
			continue
		created = wintypes.FILETIME()
		unused = (wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME())
		kernel32.GetThreadTimes(handle, ctypes.byref(created), ctypes.byref(unused[0]), ctypes.byref(unused[1]), ctypes.byref(unused[2]))
		start = (created.dwHighDateTime << 32) | created.dwLowDateTime
		hidden = ctypes.c_ubyte(0)
		returned = wintypes.ULONG(0)
		status = ntdll.NtQueryInformationThread(handle, THREAD_HIDE_FROM_DEBUGGER, ctypes.byref(hidden), 1, ctypes.byref(returned)) & 0xFFFFFFFF
		kernel32.CloseHandle(handle)
		if status != 0:
			rows.append((tid, start, "UNKNOWN (status 0x%08X)" % status))
		else:
			rows.append((tid, start, "HIDDEN" if hidden.value else "not hidden"))
	return rows


def command_list(args):
	processes = civ4_processes()
	if not processes:
		print("no Civ4BeyondSword.exe running")
	for row in processes:
		print("%s  started %s  %s" % (row["ProcessId"], row["Started"], row["CommandLine"]))


def command_threads(args):
	rows = thread_states(args.pid)
	if not rows:
		sys.exit("no threads found for process %d" % args.pid)
	known = [row for row in rows if row[1] is not None]
	main_tid = min(known, key=lambda row: row[1])[0] if known else None
	for tid, start, state in rows:
		print("thread %d%s: %s" % (tid, " (main)" if tid == main_tid else "", state))
	unknown = [row for row in rows if row[2].startswith("UNKNOWN")]
	hidden = [row for row in rows if row[2] == "HIDDEN"]
	print("%d threads: %d hidden, %d unknown" % (len(rows), len(hidden), len(unknown)))
	if unknown:
		print("some queries failed, so this does not show that no thread is hidden")
	sys.exit(1 if unknown else 0)


def run_cdb(arguments, log):
	# <!-- custom: Live sessions attach with -pd and end with qd: on 2026-11-18 stopping CDB ended the game it was attached to, while -pd, which Codex's review proposed, left it running even after q. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	log.parent.mkdir(parents=True, exist_ok=True)
	command = [cdb_path()] + arguments + ["-logo", str(log)]
	result = subprocess.run(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
	print("log: %s" % log)
	return result.returncode


# <!-- custom: Each session gets its own log, named by time: a CDB left attached keeps its log open, and on 2026-12-02 the next step on that game failed with PermissionError replacing it. (Claude code Opus 5.5) -->
def session_log(kind, pid):
	import time
	return Path(os.environ.get("TEMP", ".")) / ("civ4_%s_%d_%s.txt" % (kind, pid, time.strftime("%Y%m%dT%H%M%S")))


# <!-- custom: Codex's 2026-11-18 review found the commands trusted files rather than CDB: with an earlier dump already at --out, a failed .dump still printed "full dump", so an old dump could pass as the new game's evidence.
# Each command now checks CDB's exit code and its own output, and dump refuses an existing file. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
def same_path(first, second):
	first, second = Path(first), Path(second)
	if first.exists() and second.exists():
		return os.path.samefile(first, second)
	return first.resolve() == second.resolve()


def chosen_out(out):
	# <!-- custom: A --out the caller names must not exist yet: the session log replaces any file there, so naming an existing file, such as the dump itself, would delete it; Codex's re-check reproduced analyze --out <the dump> erasing the dump (2026-11-18).
	# Default logs in TEMP or beside the dump are the helper's own and may be replaced. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if out and Path(out).exists():
		sys.exit("%s already exists; give a new file name for the session log" % out)
	return out


def cdb_or_fail(arguments, log, protect=()):
	for kept in protect:
		if same_path(log, kept):
			sys.exit("the session log %s would replace %s; choose another --out" % (log, kept))
	if log.exists():
		log.unlink()
	code = run_cdb(arguments, log)
	if code != 0 or not log.exists():
		sys.exit("CDB failed (exit code %d); see %s" % (code, log))
	return log.read_text(encoding="utf-8", errors="replace")


def command_snapshot(args):
	stacks = "~* kb %d" % args.frames if args.all else "~0 kb %d" % args.frames
	log = Path(chosen_out(args.out) or os.path.join(os.environ.get("TEMP", "."), "civ4_stack_%d.txt" % args.pid))
	text = cdb_or_fail(["-pd", "-p", str(args.pid), "-c", "%s; qd" % stacks], log)
	marker = text.find("> " + stacks)
	if marker < 0:
		sys.exit("CDB did not run the stack command; see %s" % log)
	print(text[marker:])


def command_dump(args):
	out = Path(args.out).resolve()
	if out.exists():
		sys.exit("%s already exists; give a new file name, so an earlier dump cannot pass as this one" % out)
	# <!-- custom: The log was out.with_suffix(".txt"), so dump --out live.txt gave the log and the dump one file name (Codex's re-check); the log now appends to the whole name. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	log = out.with_name(out.name + ".log.txt")
	text = cdb_or_fail(["-pd", "-p", str(args.pid), "-c", ".dump /ma \"%s\"; qd" % out], log, protect=(out,))
	if not out.exists() or out.stat().st_size == 0 or "Dump successfully written" not in text:
		sys.exit("no dump written; see %s" % log)
	print("full dump: %s (%.1f MB)" % (out, out.stat().st_size / 1048576.0))


def command_analyze(args):
	dump = Path(args.dump).resolve()
	if args.symbols:
		symbols = Path(args.symbols)
	elif (dump.parent / "CvGameCoreDLL.pdb").exists():
		symbols = dump.parent
	else:
		symbols = DEBUG_OPT_SYMBOLS
	if not dump.is_file():
		sys.exit("no such dump: %s" % dump)
	log = Path(chosen_out(args.out) or dump.with_name(dump.stem + "_analysis.txt"))
	# <!-- custom: lmvm comes after the first kb: run before it on 2026-11-18, it printed only "(deferred)", as CDB loads the DLL's symbols on first use. (Claude code Opus 5.5) -->
	text = cdb_or_fail(["-z", str(dump), "-y", "%s;srv*" % symbols, "-c", ".ecxr; kb %d; lmvm CvGameCoreDLL; !analyze -v; q" % args.frames], log, protect=(dump,))
	if "ChildEBP" not in text:
		sys.exit("CDB printed no stack; see %s" % log)
	print("symbols: %s" % symbols)
	# <!-- custom: A dump copied away from its PDB fell back on 2026-11-18 to the current Debug-opt PDB, from another build; CDB rejected it and printed CvGameCoreDLL+8ae475 with no names, which is easy to miss in the output. (Claude code Opus 5.5) -->
	if "CvGameCoreDLL" in text and "private pdb symbols" not in text:
		print("WARNING: no matching PDB loaded for CvGameCoreDLL, so its frames have no names; pass --symbols with the folder holding that build's PDB")
	# <!-- custom: !analyze -v repeats the kb stack in its STACK_TEXT, so each line prints once. (Claude code Opus 5.5) -->
	printed = set()
	for line in text.splitlines():
		if line in printed:
			continue
		if line.startswith(("ChildEBP", "EXCEPTION_CODE_STR", "FAULTING_SOURCE_FILE", "FAULTING_SOURCE_LINE_NUMBER", "SYMBOL_NAME", "FAILURE_BUCKET_ID")) or " CvGameCoreDLL!" in line or "pdb symbols" in line:
			print(line)
			printed.add(line)


EXIT_CODE_NAMES = {0x4000001F: "STATUS_WX86_BREAKPOINT", 0x4000001E: "STATUS_WX86_SINGLE_STEP", 0xC0000005: "access violation"}


def command_breaktest(args):
	# <!-- custom: The tests behind the DLL Debugging Guide answered one question by hand, whether a breakpoint stops the game on this EXE: on the Steam EXE one in CvGame::update ended it with 0x4000001F (main thread hidden), while one on an EXE worker thread stopped (tests 10 and 13).
	# This asks it again in one command, for example on a GOG copy or a later Steam build.
	# A breakpoint that ends the game ends it, so run it on a throwaway game. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	# <!-- custom: signal holds off Ctrl+C during the cleanup below; time paces the wait for a hit. (Claude code Opus 5.5) -->
	import signal
	import time
	kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
	kernel32.OpenProcess.restype = wintypes.HANDLE
	# <!-- custom: PROCESS_QUERY_LIMITED_INFORMATION, to read the exit code if the game ends. (Claude code Opus 5.5) -->
	process = kernel32.OpenProcess(0x1000, False, args.pid)
	if not process:
		sys.exit("cannot open process %d" % args.pid)
	target = args.address or args.function
	action = '".echo SAS_BREAK_HIT; r eip; kb 8; bc *; qd"'
	command = ("~0s; ba e1 %s %s" if args.hardware else "bp /1 %s %s") % (target, action)
	log = Path(chosen_out(args.out) or session_log("breaktest", args.pid))
	if log.exists():
		log.unlink()
	exit_code = wintypes.DWORD(259)

	def game_alive():
		kernel32.GetExitCodeProcess(process, ctypes.byref(exit_code))
		return exit_code.value == 259

	def log_text():
		return log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""

	debugger = None
	verdict = None
	clean = False
	left_attached = None
	if not args.hardware:
		refuse_armed(args.pid, target)
	try:
		# <!-- custom: CDB gets a console of its own, hidden, so the cleanup below can send it Ctrl+C, which CDB takes as a break-in request, as Codex's interrupt.py did in its trials. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		hidden = subprocess.STARTUPINFO()
		hidden.dwFlags = subprocess.STARTF_USESHOWWINDOW
		hidden.wShowWindow = 0
		debugger = subprocess.Popen([cdb_path(), "-pd", "-p", str(args.pid), "-y", str(DEBUG_OPT_SYMBOLS), "-logo", str(log)], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=hidden)
		debugger.stdin.write((command + "\ng\n").encode("ascii"))
		debugger.stdin.flush()
		end = time.monotonic() + args.seconds
		while time.monotonic() < end and verdict is None:
			time.sleep(0.5)
			if "\nSAS_BREAK_HIT" in log_text():
				verdict = "STOPPED"
			elif not game_alive():
				verdict = "EXITED"
		# <!-- custom: A hit runs bc *; qd itself, so STOPPED is reported only once CDB has exited and the game still runs, not from the echo alone (Codex's review, 2026-11-18). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		if verdict == "STOPPED":
			try:
				debugger.wait(15)
				# <!-- custom: Also checked through Windows, as for step (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				clean = game_alive() and debugger_attached(args.pid) is False
			except subprocess.TimeoutExpired:
				pass
		elif verdict == "EXITED":
			clean = True
	except KeyboardInterrupt:
		# <!-- custom: Ctrl+C on the helper: the cleanup below still runs, and the result is reported like the others instead of as a traceback. (Claude code Opus 5.5) -->
		verdict = "INTERRUPTED"
	finally:
		# <!-- custom: Codex's review found that a timeout or Ctrl+C killed CDB with the breakpoint still written in the game, or skipped cleanup entirely.
		# Whatever happened, CDB is now interrupted, told bc *; qd, and must exit within 15 s while the game runs on; otherwise the game is reported unsafe to keep using.
		# The first cleanup broke in with DebugBreakProcess, which returned success, yet CDB recorded no break, did not exit, and a fresh CDB then read cc (int 3) at CvGame::doTurn: the breakpoint stayed in the game, and only the UNSAFE report caught it (2026-11-18).
		# A console Ctrl+C is what makes CDB break in. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		# <!-- custom: Codex's re-check found that a second Ctrl+C during this cleanup escaped it, skipping the kill and the handle close and leaving CDB attached with the breakpoint armed.
		# Ctrl+C is therefore ignored for the bounded cleanup and restored after it, and the nested finally always reaps CDB and closes the handles. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		previous_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
		try:
			if debugger is not None and debugger.poll() is None and game_alive() and not clean:
				try:
					subprocess.run([sys.executable, __file__, "_interrupt", str(debugger.pid)], timeout=15, check=True)
					time.sleep(1)
					debugger.stdin.write(b".echo SAS_CLEANUP; bc *; qd\n")
					debugger.stdin.flush()
					debugger.wait(15)
					clean = game_alive() and "\nSAS_CLEANUP" in log_text() and debugger_attached(args.pid) is False
				except (OSError, subprocess.SubprocessError):
					clean = False
		finally:
			try:
				# <!-- custom: A CDB still running is killed only once the game is gone.
				# Codex's review (2026-12-02) found it was also killed while the game ran, after a STOPPED among others, which can leave the game suspended or with its breakpoint written; such a CDB is now left attached and named.
				# Writing the breakpoint byte back after a kill, tried the same day, was dropped on that review too: nothing proved the game was running rather than held stopped. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				if debugger is not None and debugger.poll() is None:
					if game_alive():
						left_attached = debugger.pid
						clean = False
					else:
						debugger.kill()
						try:
							debugger.wait(5)
						except subprocess.TimeoutExpired:
							pass
			finally:
				kernel32.CloseHandle(process)
				signal.signal(signal.SIGINT, previous_handler)
	print("breakpoint: %s" % command)
	if verdict == "STOPPED":
		print("STOPPED: the breakpoint stopped the game; breakpoints work there" + ("; CDB then cleared it and detached" if clean else ""))
	elif verdict == "EXITED":
		print("GAME EXITED with 0x%08X (%s) and no stop: the breakpoint was not reported to the debugger" % (exit_code.value, EXIT_CODE_NAMES.get(exit_code.value, "unknown")))
	elif verdict == "INTERRUPTED":
		print("INTERRUPTED by Ctrl+C before a result" + ("; CDB broke in, cleared the breakpoint and detached" if clean else ""))
	else:
		print("NO HIT within %d s: the code did not run, or the breakpoint was never armed" % args.seconds + ("; CDB broke in, cleared it and detached" if clean else ""))
	print("log: %s" % log)
	if verdict == "STOPPED":
		text = log_text()
		hit = text.rfind("\nSAS_BREAK_HIT")
		print(text[hit + 1:hit + 1200])
	if left_attached is not None:
		sys.exit("UNSAFE: CDB (process %d) did not confirm its detach, so it was left attached to process %d with the breakpoint; close that game, which ends CDB too" % (left_attached, args.pid))
	if not clean:
		sys.exit("UNSAFE: cleanup could not be confirmed, so process %d may still hold the breakpoint or a debugger; close that game" % args.pid)


def command_step(args):
	# <!-- custom: Added on 2026-12-02, once the user's GOG copy let breakpoints stop the main thread, which the Steam EXE's hidden main thread never does (README_DLL_Debugging.md, "The tests of 2026-12-02").
	# The steps are written to CDB's input after its g: given in -c, CDB stopped reading that list at g, so nothing after it ran, and given in a breakpoint's own command they were refused ("Some commands were skipped because previous commands caused target execution inside an event handler").
	# CDB is never killed while it may hold the game stopped: that day a timeout did so, which left the main thread suspended (~0m resumed it) with a step pending, and the game then crashed with 0x80000004 (single step) at CvGame::update+0x3. (Claude code Opus 5.5) -->
	# <!-- custom: Codex's review found the first version still killed CDB when its break-in or detach failed, and took any return to CDB's prompt, such as a timeout's break-in, for the hit, as its marker was queued after g. The hit is now proven by the breakpoint's own .echo, which only that breakpoint runs; the result is read from the final log; and CDB is left attached, with its process ID printed, whenever its detach cannot be confirmed. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: signal holds off Ctrl+C during the cleanup; time paces the wait for CDB to finish. (Claude code Opus 5.5) -->
	import signal
	import time
	kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
	kernel32.OpenProcess.restype = wintypes.HANDLE
	# <!-- custom: PROCESS_QUERY_LIMITED_INFORMATION, to tell a game that ended from one that runs on. (Claude code Opus 5.5) -->
	process = kernel32.OpenProcess(0x1000, False, args.pid)
	if not process:
		sys.exit("cannot open process %d" % args.pid)
	exit_code = wintypes.DWORD(259)

	def game_alive():
		kernel32.GetExitCodeProcess(process, ctypes.byref(exit_code))
		return exit_code.value == 259

	log = Path(chosen_out(args.out) or session_log("step", args.pid))
	if log.exists():
		log.unlink()

	def log_text():
		try:
			return log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
		except OSError:
			return ""

	# <!-- custom: The steps are sent only once the hit shows in the log: queued with the rest at first, they ran after a no-hit break-in too, stepping CDB's own break-in thread, so bc *; qd never came within the cleanup's 15 s and a turn-0 test on CvGame::doTurn ended UNSAFE (2026-12-02). (Claude code Opus 5.5) -->
	commands = [".lines -e", "l+t", "l+s", 'bp /1 %s ".echo SAS_STEP_HIT"' % args.function, "g"]
	after_hit = ["p"] * args.steps + [".echo SAS_STEPPED", "kb %d" % args.frames, "dv /t /v", "bc *", ".echo SAS_DONE", "qd"]
	hidden = subprocess.STARTUPINFO()
	hidden.dwFlags = subprocess.STARTF_USESHOWWINDOW
	hidden.wShowWindow = 0
	debugger = None
	detached = False
	interrupted = False
	refuse_armed(args.pid, args.function)
	try:
		debugger = subprocess.Popen([cdb_path(), "-pd", "-p", str(args.pid), "-y", str(DEBUG_OPT_SYMBOLS), "-lines", "-logo", str(log)], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=hidden)
		debugger.stdin.write(("\n".join(commands) + "\n").encode("ascii"))
		debugger.stdin.flush()
		end = time.monotonic() + args.seconds
		sent_steps = False
		while time.monotonic() < end and debugger.poll() is None and game_alive():
			time.sleep(0.5)
			if not sent_steps and "\nSAS_STEP_HIT" in log_text():
				debugger.stdin.write(("\n".join(after_hit) + "\n").encode("ascii"))
				debugger.stdin.flush()
				sent_steps = True
	except KeyboardInterrupt:
		interrupted = True
	except OSError:
		pass
	finally:
		# <!-- custom: Whatever happened above, a CDB still running is broken in with a console Ctrl+C, as breaktest does, and told to clear and detach; if that cannot be confirmed it is left attached rather than killed. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		previous_handler = signal.signal(signal.SIGINT, signal.SIG_IGN)
		try:
			if debugger is not None and debugger.poll() is None and game_alive():
				try:
					subprocess.run([sys.executable, __file__, "_interrupt", str(debugger.pid)], timeout=15, check=True)
					time.sleep(1)
					debugger.stdin.write(b".echo SAS_CLEANUP\nbc *\nqd\n")
					debugger.stdin.flush()
					debugger.wait(15)
				except (OSError, subprocess.SubprocessError):
					pass
			# <!-- custom: A detach counts only once CDB has exited after reaching a cleanup marker, SAS_DONE or SAS_CLEANUP, and Windows reports no debugger on a game that still runs: Codex's review (2026-12-02) found CDB's exit alone taken as proof, which an unexpected exit would also give. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			final = log_text()
			cleaned = "\nSAS_DONE" in final or "\nSAS_CLEANUP" in final
			detached = debugger is not None and debugger.poll() is not None and (not game_alive() or (cleaned and debugger_attached(args.pid) is False))
		finally:
			signal.signal(signal.SIGINT, previous_handler)
	text = log_text()
	print("log: %s" % log)
	alive = game_alive()
	kernel32.CloseHandle(process)
	if debugger is not None and not detached:
		if debugger.poll() is None:
			sys.exit("UNSAFE: CDB (process %d) could not be confirmed to detach, so it was left attached rather than killed, which would leave the game's main thread suspended. Type bc *; qd in it, or attach a new CDB, check ~0 (a Suspend above 1 is left over) and resume with ~0m." % debugger.pid)
		sys.exit("UNSAFE: CDB exited without a confirmed cleanup, so process %d may still hold its breakpoint; run debug_dll.py health --pid %d, and close the game if it reports a problem. Log: %s" % (args.pid, args.pid, log))
	if not alive:
		sys.exit("GAME EXITED with 0x%08X (%s): this EXE does not report breakpoints on its main thread, as the Steam EXE does not; see README_DLL_Debugging.md" % (exit_code.value, EXIT_CODE_NAMES.get(exit_code.value, "unknown")))
	if "\nSAS_STEP_HIT" not in text:
		sys.exit("NO HIT within %d s%s: the function did not run; CDB cleared the breakpoint and detached" % (args.seconds, " (interrupted)" if interrupted else ""))
	start = text.find("\nSAS_STEP_HIT")
	if "\nSAS_DONE" not in text:
		sys.exit("PARTIAL: the breakpoint hit, but the steps did not finish within %d s; CDB then cleared it and detached. Log: %s" % (args.seconds, log))
	print(text[start + 1:text.find("\nSAS_DONE", start)])


def read_code_bytes(pid, targets):
	# <!-- custom: The address and first byte of each function or address, read through a non-invasive CDB (-pv), which neither stops the game for long nor conflicts with an attached debugger; returns [(address, byte)] in order. (Claude code Opus 5.5) -->
	import re
	log = session_log("bytes", pid)
	text = cdb_or_fail(["-pv", "-p", str(pid), "-y", str(DEBUG_OPT_SYMBOLS), "-c", "%s; q" % "; ".join("db %s L1" % target for target in targets)], log)
	after = text[text.find("> db "):] if "> db " in text else ""
	found = [(int(address, 16), int(byte, 16)) for address, byte in re.findall(r"(?m)^([0-9a-f]{8})\s+([0-9a-f]{2})\b", after)]
	if len(found) != len(targets):
		sys.exit("CDB read %d of %d code bytes; see %s" % (len(found), len(targets), log))
	return found


def debugger_attached(pid):
	# <!-- custom: True, False, or None when unknown; with PROCESS_QUERY_INFORMATION, which CheckRemoteDebuggerPresent needs.
	# Used to confirm a detach, as CDB's exit alone did not prove one (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
	kernel32.OpenProcess.restype = wintypes.HANDLE
	process = kernel32.OpenProcess(0x0400, False, pid)
	if not process:
		return None
	try:
		attached = wintypes.BOOL(False)
		if not kernel32.CheckRemoteDebuggerPresent(process, ctypes.byref(attached)):
			return None
		return bool(attached.value)
	finally:
		kernel32.CloseHandle(process)


def refuse_armed(pid, target):
	# <!-- custom: A breakpoint is not set where a cc already sits: one left by an earlier session would be taken for ours, and clearing ours would leave it armed (Codex's review, 2026-12-02, after health read cc at CvGame::doTurn in a game a no-hit breaktest had left). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	address, byte = read_code_bytes(pid, [target])[0]
	if byte == 0xCC:
		sys.exit("an int 3 (cc) already sits at %s (0x%08x), left by an earlier debugger session; close process %d rather than reuse it" % (target, address, pid))


def command_health(args):
	# <!-- custom: Added on 2026-12-02 after the GOG debugger tests left games in states nothing reported: a CDB still attached that a tasklist for cdbX86 missed, as the process runs as cdb.exe; a main thread left suspended by a killed CDB, which looked like a hang; and a crash prompt behind a window that still answered.
	# A breakpoint left in the code is the fourth, the int 3 (cc) that breaktest's first cleanup left at CvGame::doTurn on 2026-11-18.
	# Each is read without stopping the game: the debugger check and the window through Windows, the suspend count by suspending and at once resuming the main thread, and the code bytes through a non-invasive CDB (-pv), which works beside an attached debugger. (Claude code Opus 5.5) -->
	kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
	kernel32.OpenProcess.restype = wintypes.HANDLE
	kernel32.OpenThread.restype = wintypes.HANDLE
	# <!-- custom: PROCESS_QUERY_INFORMATION, which CheckRemoteDebuggerPresent needs: with the limited right alone it failed with error 5 (2026-12-02). (Claude code Opus 5.5) -->
	process = kernel32.OpenProcess(0x0400, False, args.pid)
	if not process:
		sys.exit("cannot open process %d" % args.pid)
	problems = []
	attached = wintypes.BOOL(False)
	# <!-- custom: A failed query is reported as unknown, not as no debugger (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if not kernel32.CheckRemoteDebuggerPresent(process, ctypes.byref(attached)):
		problems.append("whether a debugger is attached is unknown (error %d)" % ctypes.get_last_error())
	kernel32.CloseHandle(process)
	command = "Get-CimInstance Win32_Process | Where-Object { $_.Name -match '^(cdb|cdbX86|windbg|windbgx|devenv|msvsmon|vsjitdebugger)\\.exe$' } | Select-Object ProcessId, Name, CommandLine | ConvertTo-Json -Compress"
	output = subprocess.run(["powershell.exe", "-NoProfile", "-Command", command], capture_output=True, text=True).stdout.strip()
	debuggers = json.loads(output) if output else []
	debuggers = debuggers if isinstance(debuggers, list) else [debuggers]
	print("debugger attached: %s" % ("YES" if attached.value else "no"))
	for row in debuggers:
		names_it = (" %d" % args.pid) in (" " + (row.get("CommandLine") or "").replace("-p", " "))
		print("  debugger process %s %s%s" % (row["ProcessId"], row["Name"], " (its command line names this game)" if names_it else ""))
	if attached.value:
		problems.append("a debugger is attached; end its session with bc *; qd, or close the game")
	rows = [row for row in thread_states(args.pid) if row[1] is not None]
	if rows and args.suspend_probe:
		main_tid = min(rows, key=lambda row: row[1])[0]
		# <!-- custom: THREAD_SUSPEND_RESUME; SuspendThread returns the count before it, and ResumeThread undoes it at once.
		# With no debugger attached, anything above 0 is left over.
		# Opt-in, as Codex's review found it changes the state it reads: a resume after a failed suspend would release someone else's suspension, and a failed resume would leave ours.
		# So the resume follows only a successful suspend, always, and its failure is reported. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		kernel32.SuspendThread.restype = wintypes.DWORD
		kernel32.ResumeThread.restype = wintypes.DWORD
		thread = kernel32.OpenThread(0x0002, False, main_tid)
		if thread:
			try:
				previous = kernel32.SuspendThread(thread)
				if previous == 0xFFFFFFFF:
					problems.append("the main thread's suspend count is unknown (SuspendThread failed, error %d)" % ctypes.get_last_error())
				else:
					try:
						print("main thread %d suspend count: %d" % (main_tid, previous))
						if previous > 0 and not attached.value:
							problems.append("the main thread is suspended (%d) with no debugger attached; attach CDB and run ~0m to resume it" % previous)
					finally:
						if kernel32.ResumeThread(thread) == 0xFFFFFFFF:
							problems.append("ResumeThread failed after the probe (error %d), so the probe's own suspension may remain; attach CDB and run ~0m" % ctypes.get_last_error())
			finally:
				kernel32.CloseHandle(thread)
		else:
			problems.append("the main thread's suspend count is unknown (cannot open it, error %d)" % ctypes.get_last_error())
	elif rows:
		print("main thread suspend count: not probed (--suspend-probe reads it, by suspending and resuming the main thread)")
	title = subprocess.run(["powershell.exe", "-NoProfile", "-Command", "$p = Get-Process -Id %d -ErrorAction SilentlyContinue; if ($p) { \"$($p.Responding)`t$($p.MainWindowTitle)\" }" % args.pid], capture_output=True, text=True).stdout.strip()
	print("window: %s" % (title or "none"))
	if "Program Execution Problem" in title:
		problems.append("Civ4's crash prompt is up; desktop_windows.py dump --pid %d saves its dump" % args.pid)
	functions = args.function or ["CvGameCoreDLL!CvGame::update", "CvGameCoreDLL!CvGame::doTurn"]
	log = session_log("health", args.pid)
	reads = "; ".join("db %s L1" % function for function in functions)
	text = cdb_or_fail(["-pv", "-p", str(args.pid), "-y", str(DEBUG_OPT_SYMBOLS), "-c", "%s; q" % reads], log)
	# <!-- custom: The db answers are read as the memory lines after the command, in order: a checksum warning came first on 2026-12-02, and taken as the answer it hid a cc left at CvGame::doTurn. (Claude code Opus 5.5) -->
	import re
	after = text[text.find("> db "):] if "> db " in text else ""
	memory = re.findall(r"(?m)^[0-9a-f]{8}\s+([0-9a-f]{2})\b", after)
	if len(memory) != len(functions):
		sys.exit("CDB read %d of %d function bytes; see %s" % (len(memory), len(functions), log))
	for function, first in zip(functions, memory):
		print("first byte of %s: %s" % (function, first))
		if first.lower() == "cc":
			problems.append("an int 3 (cc) sits at %s: a breakpoint %s; close the game" % (function, "of the attached debugger" if attached.value else "left by a debugger that is gone, which the next call there turns into a crash"))
	if problems:
		for problem in problems:
			print("PROBLEM: %s" % problem)
		sys.exit(1)
	print("OK: no debugger, suspended main thread, crash prompt or breakpoint byte found")


def command_vs(args):
	# <!-- custom: Visual Studio's steps live in debug_dll_vs.ps1 beside this file, as its automation object is reached only from Windows PowerShell 5.1; this passes the arguments on.
	# Added on 2026-12-02, when Visual Studio's pause worked on a game where CDB's break-in no longer did. (Claude code Opus 5.5) -->
	script = Path(__file__).resolve().parent / "debug_dll_vs.ps1"
	command = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script), "-Mode", args.mode, "-Function", args.function, "-Steps", str(args.steps), "-Seconds", str(args.seconds)]
	if args.pid:
		command += ["-TargetPid", str(args.pid)]
	if args.mode == "launch":
		command += ["-Exe", str(Path(args.civ4_dir) / "Civ4BeyondSword.exe"), "-Mod", args.mod]
	result = subprocess.run(command)
	if args.pid and args.mode != "launch":
		print("now run: debug_dll.py health --pid %d" % args.pid)
	sys.exit(result.returncode)


def send_ctrl_c(console_pid):
	# <!-- custom: Codex's interrupt.py from its 2026-11-18 trials, as a helper step.
	# It runs as its own short process: attaching to CDB's console detaches the caller's own, and the Ctrl+C reaches every process on that console, so this one ignores it first. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	import time
	kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
	kernel32.FreeConsole()
	if not kernel32.AttachConsole(console_pid):
		raise ctypes.WinError(ctypes.get_last_error())
	kernel32.SetConsoleCtrlHandler(None, True)
	if not kernel32.GenerateConsoleCtrlEvent(0, 0):
		raise ctypes.WinError(ctypes.get_last_error())
	time.sleep(0.3)
	kernel32.FreeConsole()


def main():
	if len(sys.argv) == 3 and sys.argv[1] == "_interrupt":
		send_ctrl_c(int(sys.argv[2]))
		return
	parser = argparse.ArgumentParser(description="Look inside the game DLL with CDB: processes, hidden threads, live stacks, full dumps and crash-dump analysis.")
	sub = parser.add_subparsers(dest="command", required=True)
	sub.add_parser("list", help="list running Civ4 processes with their start time and command line, to pick a --pid")
	threads = sub.add_parser("threads", help="report each thread of a process as HIDDEN, not hidden or UNKNOWN to debuggers")
	threads.add_argument("--pid", type=int, required=True)
	snapshot = sub.add_parser("snapshot", help="attach, print the main thread's stack (or every thread's) and detach, leaving the game running")
	snapshot.add_argument("--pid", type=int, required=True)
	snapshot.add_argument("--all", action="store_true", help="every thread, not only the main one")
	snapshot.add_argument("--frames", type=int, default=12)
	snapshot.add_argument("--out", help="session log; default civ4_stack_<pid>.txt in TEMP")
	dump = sub.add_parser("dump", help="attach, write a full dump of the running game and detach, leaving it running")
	dump.add_argument("--pid", type=int, required=True)
	dump.add_argument("--out", required=True, help="dump file; a game's full dump runs to gigabytes, so write it where it will be deleted or kept on purpose")
	analyze = sub.add_parser("analyze", help="read a crash dump: crashing context, stack, symbol check and !analyze -v")
	analyze.add_argument("dump")
	analyze.add_argument("--symbols", help="folder with the matching PDB; default the dump's folder if it holds one, else temp_files/Debug-opt")
	analyze.add_argument("--frames", type=int, default=12)
	analyze.add_argument("--out", help="session log; default <dump>_analysis.txt beside the dump")
	breaktest = sub.add_parser("breaktest", help="set one breakpoint and report whether it stopped the game, ended it (with its exit code) or never fired; run on a throwaway game")
	breaktest.add_argument("--pid", type=int, required=True)
	where = breaktest.add_mutually_exclusive_group(required=True)
	where.add_argument("--function", help="for example CvGameCoreDLL!CvGame::update, which runs every frame on the main thread")
	where.add_argument("--address", help="a code address, for example one from a worker thread's stack in a snapshot --all")
	breaktest.add_argument("--hardware", action="store_true", help="a hardware execution breakpoint (ba e1), set from the main thread, instead of a software one (bp)")
	breaktest.add_argument("--seconds", type=int, default=10)
	breaktest.add_argument("--out", help="session log; default civ4_breaktest_<pid>_<time>.txt in TEMP")
	step = sub.add_parser("step", help="stop at a function, step N source lines and print the stack and locals, then detach; needs an EXE whose main thread is not hidden, such as the GOG copy, as the Steam EXE ends the game instead")
	step.add_argument("--pid", type=int, required=True)
	step.add_argument("--function", required=True, help="for example CvGameCoreDLL!CvGame::update")
	step.add_argument("--steps", type=int, default=4)
	step.add_argument("--frames", type=int, default=6)
	step.add_argument("--seconds", type=int, default=60, help="how long to wait for the hit and the steps before breaking in")
	step.add_argument("--out", help="session log; default civ4_step_<pid>_<time>.txt in TEMP")
	health = sub.add_parser("health", help="report what a debugger session may have left in a game: a debugger still attached, a suspended main thread, Civ4's crash prompt, or a breakpoint byte (int 3) in DLL functions; exits 1 if any")
	health.add_argument("--pid", type=int, required=True)
	health.add_argument("--function", action="append", help="a function whose first byte to check; repeatable; CvGame::update and CvGame::doTurn by default")
	health.add_argument("--suspend-probe", action="store_true", help="also read the main thread's suspend count, by suspending and at once resuming it; for a game that looks hung")
	vs = sub.add_parser("vs", help="Visual Studio 2026: pause a game, stop at a function and step, or launch Civ4 under it; always detaches, and launch needs Visual Studio closed first")
	vs.add_argument("mode", choices=("pause", "break", "launch"))
	vs.add_argument("--pid", type=int, help="the game, for pause and break")
	vs.add_argument("--function", default="CvGame::update", help="Visual Studio's name for it, without the module, for break")
	vs.add_argument("--steps", type=int, default=1)
	vs.add_argument("--seconds", type=int, default=15)
	vs.add_argument("--civ4-dir", default=str(civ4_paths.GOG_BTS_DIR), help="for launch, the install to start; the GOG copy by default, as Steam stops a launch from Visual Studio")
	vs.add_argument("--mod", default="AdvCiv-SAS")
	args = parser.parse_args()
	sys.stdout.reconfigure(encoding="utf-8", errors="replace")
	{"vs": command_vs, "health": command_health, "list": command_list, "threads": command_threads, "snapshot": command_snapshot, "dump": command_dump, "analyze": command_analyze, "breaktest": command_breaktest, "step": command_step}[args.command](args)


if __name__ == "__main__":
	main()
