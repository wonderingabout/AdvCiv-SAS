# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: SASPilot lets an external agent read and drive the running game from the command line instead of through the UI: requests arrive as JSON files in a per-process mailbox folder, run inside the game's Python, and are answered as JSON files.
# This module is only the stable loader: it decides once whether SASPilot is on, then on game updates and screen updates hands the mailbox to SASPilot/game/SASPilotCore.py, loaded from disk and reloaded when that file changes.
# Off unless SAS_PILOT_ON is 1, the ini= launch file has an [SASPilot] section with On = 1 or 'SASPilotClient.py attach' asks for it, so ordinary players pay one comparison per game update and per frame.
# See SASPilot/SASPilotClient.py and _1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md. (Claude code Fable 5.2) -->

# <!-- custom: imp loads the core module from its file, os handles the mailbox folder and PID, sys and traceback report a failed reload; BugPath finds the mod and user folders; SASAutoplayRequest shares its ini= reader. (Claude code Fable 5.2) -->
from CvPythonExtensions import *
import imp
# <!-- custom: md5 for the command file's content digest; hashlib came only with Python 2.5. (Claude code Opus 5.5) -->
import md5
import os
import sys
import traceback
import BugPath
# <!-- custom: CvUtil writes SASPilot's structured log rows (pyPrintRecord), and SASAutoplayRequest finds the per-run INI whose [SASPilot] section configures it. (Claude code Opus 5.5) -->
import CvUtil
import SASAutoplayRequest
# <!-- custom: SAS_PILOT_ON is read through main's shared define cache, as python_define_reads_cached.py requires since merging main (2026-11-27); a leaf module, so no cycle. See KI#128.9. (Claude code Opus 5.5) -->
import SASCurrentDefines

gc = CyGlobalContext()

_SECTION = "SASPilot"
_COMMANDS_NAME = "SASPilotCore"

# <!-- custom: None until the first tick resolves it; XML defines and the command line are not safe to read at import. (Claude code Fable 5.2) -->
_bEnabled = None
_commands = None
_commandsPath = None
_commandsStamp = None
_commandsDigest = None
_szReloadError = None
_bTicking = False
# <!-- custom: Game updates or main-menu ticks between looks for an attach request while SASPilot is off, about 5 seconds in a game and 2 at the menu; see _checkAttach. (Claude code Opus 5.5) -->
_ATTACH_CHECK_UPDATES = 20
_iOffUpdates = 0
# <!-- custom: Survives hot reloads of the core module: mailbox folder, tick counters and the "py" command's namespace. (Claude code Fable 5.2) -->
state = {"mailbox": None, "ticks": {"gameUpdate": 0, "Update": 0, "screenUpdate": 0, "menuUpdate": 0}, "py": {}, "served": 0, "loads": 0, "tickErrorCount": 0}

# <!-- custom: Ticks between checks of the command file's size and mtime.
# The embedded Python clock moves in coarse steps (SASPythonLogging records a 15-second trial where it stayed fixed), so intervals count ticks, not seconds. (Claude code Fable 5.2) -->
_RELOAD_CHECK_TICKS = 20
# <!-- custom: Every this many reload checks, the content is compared too; see _loadCommands. (Claude code Opus 5.5) -->
_DIGEST_EVERY_CHECKS = 10


# <!-- custom: Renamed on 2026-12-04 from SASPilot's old nickname; see retired_names.md. (Claude code Opus 5.5) -->
def _saspilotSection():
	# <!-- custom: The [SASPilot] keys of the per-run INI, lower-cased, or {} without one. (Claude code Opus 5.5) -->
	path = SASAutoplayRequest._findRequestIni()
	if path is None:
		return {}
	from configobj import ConfigObj
	config = ConfigObj(path, list_values=False, interpolation=False)
	for name in config.keys():
		if name.lower() == _SECTION.lower():
			return dict([(key.lower(), str(config[name][key]).strip()) for key in config[name].keys()])
	return {}


def _resolveEnabled():
	# <!-- custom: An explicit On = 0 in the launch file wins over SAS_PILOT_ON, as run_autoplay.py --no-saspilot writes for before/after comparisons, which must not carry SASPilot whatever the XML says (Codex's review, 2026-12-01).
	# HoldPopups = 0 is kept in state for onLoad and SASPilotCore's mailbox start, the two places that hold popups. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	try:
		early = _saspilotSection()
	except:
		early = None
	if early is not None and early.get("on") == "0":
		state["session"] = None
		return False
	state["holdPopups"] = early is None or early.get("holdpopups", "1") != "0"
	# <!-- custom: The XML switch is read first, as before the session ID came, so a malformed per-run INI cannot stop a SASPilot that SAS_PILOT_ON turns on (Codex's review); it then runs without a session. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if SASCurrentDefines.getInt("SAS_PILOT_ON") > 0:
		if early is not None:
			state["session"] = early.get("session")
		else:
			state["session"] = None
		return True
	section = _saspilotSection()
	# <!-- custom: The launch's session ID, which SASPilotClient.py start writes beside On = 1 and finds again in hello.json; requests must carry it, see SASPilotCore._serve. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	state["session"] = section.get("session")
	return int(section.get("on", "0")) > 0


def _fileStamp(path):
	# <!-- custom: Size and integer mtime, as civai's bridge does; float mtimes suffer the same coarse clock. (Claude code Fable 5.2) -->
	st = os.stat(path)
	return (st[6], st[8])


def _readCommandsFile():
	handle = open(_commandsPath, "rb")
	data = handle.read()
	handle.close()
	return data


def _loadCommands(bCompareContent=False):
	global _commands, _commandsStamp, _commandsDigest, _szReloadError
	# <!-- custom: A tool that saves by replacing the file can leave it missing for a moment, which os.stat reports as OSError; the next check retries. (Claude code Opus 5.5) -->
	try:
		stamp = _fileStamp(_commandsPath)
	except OSError:
		return
	if stamp == _commandsStamp and not bCompareContent:
		return
	# <!-- custom: The read can meet a save in progress: on 2026-11-19 a script rewriting SASPilotCore.py made it fail with IOError Errno 13 (Permission denied), and the traceback reached PythonErr.log.
	# The stamp was also set before the read, so a failed read counted as loaded until the next content check.
	# Now a failed read leaves the stamp as it was and returns quietly; the next check, a fraction of a second later, reads the finished file. (Claude code Opus 5.5) -->
	try:
		data = _readCommandsFile()
	except IOError:
		CvUtil.pyPrintRecord("SAS_PILOT", "outcome=COMMANDS_READ_RETRY errno=%s" % sys.exc_info()[1].errno)
		return
	if stamp == _commandsStamp:
		# <!-- custom: ChatGPT's review (2026-11-14): an edit of the same size within the same second keeps (size, mtime), so it could be missed for good.
		# The content's MD5 is compared every SASPilot._DIGEST_EVERY_CHECKS checks rather than every check, as reading 110 KB a few times a second would cost every player-visible frame more than the rare miss it catches. (Claude code Opus 5.5 + ChatGPT-5.6-Sol) -->
		if md5.new(data).hexdigest() == _commandsDigest:
			return
	_commandsStamp = stamp
	try:
		# <!-- custom: Civ4 caches the mod's Python at startup, so an ordinary import or reload() would return the code from launch (civai found the same); loading from the file picks up edits without restarting Civ4.
		# imp.load_source did that but left a SASPilotCore.pyc beside the source, so compile the text ourselves into a fresh module. (Claude code Fable 5.2) -->
		_commandsDigest = md5.new(data).hexdigest()
		source = data.replace("\r\n", "\n")
		module = imp.new_module(_COMMANDS_NAME)
		module.__file__ = _commandsPath
		# <!-- custom: Was the statement form exec ... in module.__dict__, which Ruff's modern parser cannot read; eval of an "exec" code object runs it the same way in Python 2.4 (Codex found it). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		eval(compile(source + "\n", _commandsPath, "exec"), module.__dict__)
		# <!-- custom: Checked before the module replaces the one serving: an empty or partly written file compiles to a module without them, and was published first, so the working module was lost while the load reported failure.
		# Found on 2026-11-28 when SASPilotSwapCompare.py's copy left the file empty for a moment ("'module' object has no attribute 'PILOT_REVISION'"); Codex then confirmed that an empty save displaced a loaded module. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		# <!-- custom: Usable, not only present: with PILOT_REVISION = None and the hooks None, the first check let the module replace the working one before the revision's logging raised (Codex reproduced it).
		# The integer PILOT_REVISION test went with PILOT_REVISION itself on 2026-12-02; the callable hooks below refuse an empty, partial or None-filled module alone, and the load record names the code by its digest. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		for szName in ("poll", "aroundMainInterfaceBuild"):
			if not callable(getattr(module, szName, None)):
				raise ImportError("%s has no callable %s; the file may be empty or partly written, so the previous version keeps serving" % (_commandsPath, szName))
		sys.modules[_COMMANDS_NAME] = module
		_commands = module
		_szReloadError = None
		CvUtil.pyPrintRecord("SAS_PILOT", "outcome=COMMANDS_LOADED digest=%s size=%d" % (_commandsDigest, stamp[0]))
	except:
		# <!-- custom: Keep the previous module serving and report the failure through status, so a syntax error in an edit does not cut the agent off. (Claude code Fable 5.2) -->
		_szReloadError = "".join(traceback.format_exception(*sys.exc_info()))
		CvUtil.pyPrintRecord("SAS_PILOT", "outcome=COMMANDS_LOAD_FAILED")
		sys.stderr.write(_szReloadError)


def _setCommandsPath():
	global _commandsPath
	# <!-- custom: The command file first sat in Assets/Python: saving an edit there made the running Civ4 reinitialize its Python, after which PythonErr.log filled with "Can't find module CvScreensInterface" and the mailbox went unanswered (2026-11-13).
	# Moving it to Assets/SASPilot did the same, so the EXE watches all of Assets; SASPilot/game at the mod's root, beside its client SASPilotClient.py in SASPilot/, is outside it (LLM_Helpers/game_runs until 2026-11-15, then LLM_Helpers/saspilot until 2026-11-20). (Claude code Fable 5.2 + Claude code Opus 5.5) -->
	# <!-- custom: From the DLL's ModName, as SASLiveDefineOverridesBridge finds its file: BugPath.getModDir() was None at the main menu, as BUG finds the mod folder only once a game is final-initialised, so the menu tick failed in os.path.join (2026-12-01). (Claude code Opus 5.5) -->
	_commandsPath = os.path.join(os.path.dirname(sys.executable), gc.getModPathInRoot(), "SASPilot", "game", _COMMANDS_NAME + ".py")


def _start():
	_setCommandsPath()
	# <!-- custom: One folder per process, named by PID like our logs, so several clients can each be piloted. See KI#1081. (Claude code Fable 5.2) -->
	mailbox = os.path.join(BugPath.getRootDir(), "SASPilot", str(os.getpid()))
	if not os.path.isdir(mailbox):
		os.makedirs(mailbox)
	# <!-- custom: The folder is named by PID, which Windows recycles, so it can hold a dead process's hello, requests and replies; Codex's review found an old req_ would then run in the new game.
	# No request can be for this process yet, as clients wait for its hello, so they are cleared, and hello.json carries the launch's session ID for SASPilotClient.py start to match. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	for name in os.listdir(mailbox):
		if name.endswith(".json") and name.split("_", 1)[0] in ("hello.json", "req", "run", "rep", "tmp"):
			try:
				os.remove(os.path.join(mailbox, name))
			except OSError:
				pass
	state["mailbox"] = mailbox
	_loadCommands()
	CvUtil.pyPrintRecord("SAS_PILOT", "outcome=STARTED mailbox=%s" % mailbox)


# <!-- custom: Lets SASPilot join a Civ4 started without it, in a game or at the main menu, as a debugger attaches to a process: evidence met by chance, hard to reproduce, would be lost with a restart (the user's idea, 2026-12-04).
# 'SASPilotClient.py attach' leaves a file named by PID, removed here.
# Popups stay in the window, as a person is playing.
# A file found on the first update is a dead process's with the same PID, and one whose start fails stays for the next try (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _checkAttach():
	global _bEnabled, _iOffUpdates
	_iOffUpdates += 1
	if _iOffUpdates != 1 and _iOffUpdates % _ATTACH_CHECK_UPDATES != 0:
		return
	path = os.path.join(BugPath.getRootDir(), "SASPilot", "attach_%d" % os.getpid())
	if not os.path.isfile(path):
		return
	if _iOffUpdates == 1:
		os.remove(path)
		return
	state["holdPopups"] = False
	state["session"] = None
	state["helloWritten"] = False
	_start()
	if _commands is None:
		raise ImportError("SASPilotCore.py did not load: %s" % _szReloadError)
	os.remove(path)
	CvUtil.pyPrintRecord("SAS_PILOT", "outcome=ATTACHED")
	_bEnabled = True


# <!-- custom: After 'SASPilotClient.py detach': the game goes on as if started without SASPilot, and can be attached to again (the user's idea, 2026-12-04). (Claude code Opus 5.5) -->
def _detach():
	global _bEnabled
	state["detach"] = False
	state["mailbox"] = None
	CvUtil.pyPrintRecord("SAS_PILOT", "outcome=DETACHED")
	_bEnabled = False


def _tick(szEvent):
	global _bEnabled
	if _bEnabled is None:
		_bEnabled = _resolveEnabled()
		if _bEnabled:
			_start()
	if not _bEnabled:
		_checkAttach()
		return
	ticks = state["ticks"]
	ticks[szEvent] = ticks[szEvent] + 1
	# <!-- custom: Which event served the last request, so timings show whether game updates or per-frame updates set the pace. (Claude code Opus 5.5) -->
	state["lastTick"] = szEvent
	iTicks = ticks["gameUpdate"] + ticks["Update"] + ticks["screenUpdate"] + ticks["menuUpdate"]
	if iTicks % _RELOAD_CHECK_TICKS == 0:
		try:
			_loadCommands(iTicks % (_RELOAD_CHECK_TICKS * _DIGEST_EVERY_CHECKS) == 0)
		except OSError:
			pass  # <!-- custom: the file is being rewritten; the next check reads it (Claude code Fable 5.2) -->
	if _commands is not None:
		_commands.poll(state, _szReloadError)
		if state.get("detach"):
			_detach()


def isEnabled():
	# <!-- custom: False until the first game update has resolved the switch, which comes before any city can be founded. (Claude code Fable 5.2) -->
	return _bEnabled is True


def _safeTick(szEvent):
	# <!-- custom: Codex's review found that a SASPilot error in the screen update would skip the screen's own update; a forced error (2026-11-13) was contained there but reached PythonErr.log from the game update, where it could also stop handlers registered after it.
	# So every hook keeps its error here, logged once and shown by 'ping' as tickError; saving the command file reloads it and recovers. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	# <!-- custom: One tick at a time across every hook: since the main menu's timer came, a request opening a screen could yield to a screen update, or one served by a screen update to the timer, and either would serve the next request before the first had replied (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	global _bTicking
	if _bTicking:
		return
	_bTicking = True
	try:
		try:
			_tick(szEvent)
		except:
			_keepTickError(szEvent)
			return
	finally:
		_bTicking = False
	# <!-- custom: ChatGPT's review (2026-11-14): tickError was kept only while it was None and never cleared, so after a recovery 'ping' showed the old error for good and a later, different error was never logged.
	# A tick that runs through now clears it; tickErrorCount and lastTickError keep the history. (Claude code Opus 5.5 + ChatGPT-5.6-Sol) -->
	if state.get("tickError") is not None:
		state["tickError"] = None


def _keepTickError(szEvent):
	# <!-- custom: Logs an error only when it differs from the last one kept, as a failing hook repeats it on every frame. (Claude code Opus 5.5) -->
	szError = szEvent + ": " + traceback.format_exc()
	state["tickErrorCount"] = state.get("tickErrorCount", 0) + 1
	if szError != state.get("lastTickError"):
		CvUtil.pyPrintRecord("SAS_PILOT", "outcome=TICK_ERROR count=%d error=%s" % (state["tickErrorCount"], repr(szError)))
	state["tickError"] = szError
	state["lastTickError"] = szError


def onGameUpdate(argsList):
	_safeTick("gameUpdate")


def onLoad(argsList):
	# <!-- custom: Counts finished loads, which 'ping' reports, so the client can wait for the game it asked to load: after 'menu path=' the old game still answered ping as in game with its turn active, so waiting for an active turn returned before the load had begun, and commands ran on the old game (2026-11-13).
	# Counted whether or not SASPilot is on, as the switch may not be resolved yet when a launch loads a save; one addition per load. (Claude code Opus 5.5) -->
	state["loads"] = state["loads"] + 1
	# <!-- custom: Holding popups began with the first request, after the load had already launched the save's popups: starting from the turn-105 save, the Oracle's free-tech chooser came up in the window instead of being held, and once SASPilot chose through it, it stayed there, as the DLL cannot close a popup on display (2026-11-13).
	# So hold from the load on.
	# The XML defines are loaded by now, so the switch can be read here. (Claude code Opus 5.5) -->
	# <!-- custom: Read here without setting _bEnabled or starting the mailbox, which stay with the first game update and _safeTick's guard: the first version started them here, where a bad SASPilot INI or a missing command file would have raised into the load handler with _bEnabled already set (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	try:
		bOn = _bEnabled
		if bOn is None:
			bOn = _resolveEnabled()
		# <!-- custom: HoldPopups = 0 in the [SASPilot] section leaves popups to the game: run_autoplay.py turns SASPilot on in the clients it launches so a later run can load in them, and holding would have intercepted nearly every popup, changing what an autoplay does (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if bOn and hasattr(gc.getGame(), "setSASPilotPopupsHeld") and state.get("holdPopups", True):
			gc.getGame().setSASPilotPopupsHeld(True)
	except:
		_keepTickError("OnLoad")


def aroundMainInterfaceBuild(bBefore):
	# <!-- custom: Called before and after the main interface's build at game start, which comes before the first game update starts SASPilot, so the command file is loaded here if needed, as onLoad reads the switch.
	# SASPilotUI records that build: the advisor, minimap and scoreboard buttons are created only then.
	# Errors are kept as tick errors, never raised into the build. (Claude code Opus 5.5) -->
	try:
		bOn = _bEnabled
		if bOn is None:
			bOn = _resolveEnabled()
		if not bOn:
			return
		if _commands is None:
			_setCommandsPath()
			_loadCommands()
		if _commands is not None and hasattr(_commands, "aroundMainInterfaceBuild"):
			_commands.aroundMainInterfaceBuild(state, bBefore)
	except:
		_keepTickError("MainInterfaceBuild")


def onMenuTick():
	# <!-- custom: Added for the main menu, where nothing called SASPilot before: the DLL's menu timer (armSASPilotMenuTimer in CvGameCoreDLL/CvGameCoreUtils.cpp) calls this while no game is set up or loading.
	# When SASPilot is off it only looks for an attach request now and then, so it can join at the menu too; until 2026-12-04 it returned 0, which stops the timer for the process (the user's remark).
	# It serves the mailbox only while the main menu positively shows, where SASPilotCore serves its menu commands only. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	global _bEnabled
	try:
		if _bEnabled is None:
			_bEnabled = _resolveEnabled()
			if _bEnabled:
				_start()
		if not _bEnabled:
			_checkAttach()
			return 1
		if not CyInterface().isInMainMenu():
			return 1
	except:
		_keepTickError("menuUpdate")
		return 1
	_safeTick("menuUpdate")
	return 1


def onUpdate(argsList):
	# <!-- custom: Fires per frame only when USE_ON_UPDATE_CALLBACK is 1 in PythonCallbackDefines.xml, which SAS leaves at 0; registered so that setting it is the only step needed to serve the mailbox between game updates. (Claude code Fable 5.2) -->
	_safeTick("Update")


def onScreenUpdate():
	# <!-- custom: Called from CvScreensInterface.update, which the EXE calls for the open Python screens, the main interface included, without the USE_ON_UPDATE_CALLBACK switch.
	# Serving only on game updates made every request wait about 250 ms; see "Speed" in README_SASPilot.md.
	# The switch is left to game updates to resolve, so players pay one comparison here; errors are kept by _safeTick. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	# <!-- custom: A save of a game already won never started SASPilot: the EXE stops calling CvGame::update once the game is over, so no game update came to resolve the switch, and PythonDbg showed COMMANDS_LOADED but no STARTED (sas_gameover_t401, a culture victory at turn 401, 2026-12-05).
	# So a screen update resolves it in an ended game; a running game pays the state test only until its first game update. (Claude code Opus 5.5) -->
	if _bEnabled is None and gc.getGame().getGameState() == GameStateTypes.GAMESTATE_OVER:
		_safeTick("screenUpdate")
		return
	if _bEnabled is not True:
		return
	_safeTick("screenUpdate")
