# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: The commands SASPilot answers. SASPilot.py loads this file from disk and reloads it when it changes, so commands can be added or fixed while Civ4 runs; nothing imports it normally, and it lives outside Assets because the EXE reinitializes Python when a .py file there changes.
# Each command is a function cmd_<name>(args) taking the request's args dict and returning plain data (dict, list, str, number, bool, None), which poll() writes back as JSON.
# Commands see everything, without fog of war: SASPilot is a research and debugging tool for the active player, not a fair opponent as in civai.
# 'fog on=1' switches to what the active player's team knows, to play as a person would; see cmd_fog. (Claude code Fable 5.2)
# Python 2.4 has no json module, so the encoder and decoder below are our own. (Claude code Fable 5.2) -->

# <!-- custom: This API keeps growing, with plain fact commands (what a screen shows) and strategic ones that combine them (targets, settings' leader personalities); the user's rule (2026-11-15). Add commands freely, and keep them reusable:
# make a 'py' snippet a command once a later game would ask it again; build a new command on existing ones and shared helpers (targets calls relations and borders, settings and its possibleLeaders share _leaderFacts) rather than copying their code;
# reuse a screen's own code where a player-visible screen already decides what is known (timeline calls CvInfoScreen.getTimelineRecords), so SASPilot and the screen cannot disagree; keep to what the player may know unless the command is meant to be omniscient.
# Reuse data SAS already prepared for its screens too: settings ranks each leader's AI personality from the Sevopedia leader panel's predumped cache (SevoPediaLeaderCachePredumped, one of SAS's oldest additions, which CI keeps in step with the leader XML) rather than ranking the leaders again.
# A suggestion, not a rule: what a player needs to see, SASPilot likely needs too, and the reverse. When SASPilot needed a unit's fortified state (islands replay, 2026-11-15), the player saw it only as an icon, so both may gain from showing it as text; an agent looking for a SASPilot field can ask whether a player screen deserves it as well, and a new screen feature whether SASPilot should read it.
# The AI's own ratings, such as found values or the city governor's picks, are a reference to weigh, not the answer: they follow the AI's general rules, which may not fit the game at hand. At turn 57 of the islands replay (2026-11-15) AI_foundValue rated only one site on our island and gave 0 to every coastal corner near our cities, while the user's plan for an isolated island, claiming the coast by settling its corners with overlap accepted, favours exactly those; 'plansites legal=1' shows them beside the AI's value so the agent can choose.
# Measure before moving a command to C++: on 2026-11-15, with 48 players, most took 1 to 25 ms in game, and world dropped from 52 to 4 ms by finding its wonder buildings once rather than per city. (Claude code Opus 5.5) -->

# <!-- custom: os handles mailbox files, sys and traceback capture output and errors of a request; CvScreensInterface opens advisors and Sevopedia pages. (Claude code Fable 5.2) -->
from CvPythonExtensions import *
import os
# <!-- custom: re finds strings that need escaping for the JSON fast path. (Claude code Opus 5.5) -->
import re
import sys
# <!-- custom: time times each request for gameMs. (Claude code Opus 5.5) -->
import time
import traceback
import CvScreensInterface
# <!-- custom: CvScreenEnums for MAIN_INTERFACE, the screen 'resolution' reads its real size from, and for PEDIA_ITEM_KINDS, the Sevopedia's item kinds (2026-11-28). (Claude code Opus 5.5) -->
import CvScreenEnums
# <!-- custom: SASCurrentDefines reads the inherited defines the geography, deal and builds commands show, as main's python_define_reads_cached.py requires once it covered SASPilot/game (Codex's review of the 2026-11-27 merge); a leaf module, so no cycle. See KI#128.9. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
import SASCurrentDefines
# <!-- custom: Required types from game data use the shared strict lookup; optional tags and command input retain their own missing-tag handling. (GPT-6.2-Sol) -->
from SASUtils import getInfoTypeOrFail

gc = CyGlobalContext()

# <!-- custom: Bump when a command's name, arguments or reply changes, so a client can tell which bridge it talks to. (Claude code Fable 5.2) -->
PILOT_REVISION = 1

# <!-- custom: The MD5 of the source this module was loaded from, which Assets/Python/SASPilot.py sets before running it, so 'ping' tells which version of this file serves requests; None outside the game, as in CI's tests.
# Why: SASPilotSwapCompare.py swaps this file and must know when the swapped version serves; 'ping''s loads counts save loads, not code reloads, so its first wait timed out (Codex's review, 2026-11-28).
# A failed reload keeps the previous module, whose digest stays. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
SOURCE_DIGEST = getattr(sys.modules.get("SASPilot"), "_commandsDigest", None)

_state = None


# <!-- custom: JSON (Claude code Opus 5.5) -->

# <!-- custom: Writing 441 plots took 28 ms of the 31 ms the request spent in the game, against 3 ms to read them, as the loop below handled every character in Python (2026-11-13).
# Most strings are plain ASCII XML types and names, so they are copied whole when this finds nothing to escape; that brought the encoding of the same plots to a few ms. (Claude code Opus 5.5) -->
_reNeedsEscape = re.compile(r'[^\x20\x21\x23-\x5b\x5d-\x7e]')
_keyCache = {}


def _jsonString(value):
	if isinstance(value, str) and _reNeedsEscape.search(value) is None:
		return '"' + value + '"'
	if not isinstance(value, unicode):
		# <!-- custom: Game strings are Windows-1252 bytes when not unicode. (Claude code Fable 5.2) -->
		value = value.decode("cp1252", "replace")
	out = ['"']
	for ch in value:
		code = ord(ch)
		if ch == u'"':
			out.append('\\"')
		elif ch == u"\\":
			out.append("\\\\")
		elif ch == u"\n":
			out.append("\\n")
		elif ch == u"\r":
			out.append("\\r")
		elif ch == u"\t":
			out.append("\\t")
		elif code < 32 or code > 126:
			out.append("\\u%04x" % code)
		else:
			out.append(str(ch))
	out.append('"')
	return "".join(out)


class RawJson:
	# <!-- custom: JSON already written by the DLL, such as the plots from CyGame.getSASPilotPlotsJson, passed into the reply as it is. (Claude code Opus 5.5) -->
	def __init__(self, text):
		self.text = text


def toJson(value):
	if value is None:
		return "null"
	if isinstance(value, RawJson):
		return value.text
	if value is True:
		return "true"
	if value is False:
		return "false"
	if type(value) in (int, long):
		return str(value)
	if isinstance(value, (int, long)):
		# <!-- custom: A Boost.Python enum is an int subclass whose str() is its name: 'info' wrote "getCommandType":COMMAND_UPGRADE, which no JSON reader accepts, so enums go out as quoted names. (Claude code Fable 5.2) -->
		return _jsonString(str(value))
	if isinstance(value, float):
		text = repr(value)
		if "n" in text:
			# <!-- custom: inf and nan are not JSON. (Claude code Fable 5.2) -->
			return _jsonString(text)
		return text
	if isinstance(value, (str, unicode)):
		return _jsonString(value)
	if isinstance(value, (list, tuple)):
		return "[" + ",".join([toJson(item) for item in value]) + "]"
	if isinstance(value, dict):
		keys = value.keys()
		keys.sort()
		parts = []
		for key in keys:
			# <!-- custom: Only plain str keys are cached: equal keys of other types, such as 1, True and 1.0, would share one entry and print as the first one seen (found by Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
			if type(key) is str:
				szKey = _keyCache.get(key)
				if szKey is None:
					szKey = _jsonString(key) + ":"
					_keyCache[key] = szKey
			else:
				szKey = _jsonString(str(key)) + ":"
			parts.append(szKey + toJson(value[key]))
		return "{" + ",".join(parts) + "}"
	# <!-- custom: A Cy object or enum left in a result is shown by its repr rather than failing the whole reply. (Claude code Fable 5.2) -->
	return _jsonString(repr(value))


def _unescapeStrings(value):
	if isinstance(value, str):
		if "\\u" in value:
			return value.decode("unicode_escape")
		return value
	if isinstance(value, list):
		return [_unescapeStrings(item) for item in value]
	if isinstance(value, dict):
		result = {}
		for key in value.keys():
			result[str(key)] = _unescapeStrings(value[key])
		return result
	return value


def fromJson(text):
	# <!-- custom: JSON written by the client (ASCII, from json.dumps) is also a Python literal once true, false and null are names, so eval with no builtins reads it; a \uXXXX escape stays literal in a Python 2 str and is decoded afterwards. (Claude code Fable 5.2) -->
	return _unescapeStrings(eval(text, {"__builtins__": {}, "true": True, "false": False, "null": None}))


# <!-- custom: Mailbox (Claude code Opus 5.5) -->

def _writeAtomic(path, text):
	temp = path + ".tmp"
	handle = open(temp, "wb")
	handle.write(text)
	handle.close()
	if os.path.exists(path):
		os.remove(path)
	os.rename(temp, path)


class _ErrorTee:
	# <!-- custom: Keeps this client's Python error output for 'pyerrors', and passes every write on to the stream it wraps, so PythonErr.log gets it as before.
	# Needed on 2026-11-20: PythonErr.log is one file for every client (KI#1081), and a Civ4 stuck while exiting kept it locked, so no later client's traceback reached it and SASPilotUISweep.py could not see one.
	# The methods use only their instance, no module global or builtin, as a reload of this file frees the old module's globals while sys.stderr may still hold this object. (Claude code Opus 5.5) -->
	def __init__(self, stream, lines, count):
		self.stream = stream
		self.lines = lines
		self.count = count

	# <!-- custom: Kept before it is passed on, so a sink that raises cannot lose the write this was added to catch (Codex's review); the wrapped stream's own error still reaches the caller. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	def write(self, text):
		try:
			self.lines.append(text)
			self.count[0] = self.count[0] + 1
			if self.lines.__len__() > 400:
				del self.lines[0]
		except:
			pass
		self.stream.write(text)

	def flush(self):
		try:
			self.stream.flush()
		except:
			pass


def _installErrorTee(state):
	# <!-- custom: Checked every tick, as the EXE can replace sys.stderr after CvUtil set it (CvUtil's note); a tee from an earlier version of this file is kept, its state being the same lists. (Claude code Opus 5.5) -->
	if sys.stderr.__class__.__name__ == "_ErrorTee":
		return
	sys.stderr = _ErrorTee(sys.stderr, state.setdefault("pyErrors", []), state.setdefault("pyErrorWrites", [0]))


def poll(state, szReloadError):
	# <!-- custom: Called on every tick; one directory listing when no request waits. (Claude code Fable 5.2) -->
	global _state
	_state = state
	state["reloadError"] = szReloadError
	_installErrorTee(state)
	_loadUI()
	if state.get("uiInstalled") and sys.modules.has_key(_UI_NAME):
		sys.modules[_UI_NAME]._tick()
	mailbox = state["mailbox"]
	if not state.get("helloWritten"):
		_writeAtomic(os.path.join(mailbox, "hello.json"), toJson({"pid": os.getpid(), "pilotRevision": PILOT_REVISION, "session": state.get("session")}))
		state["helloWritten"] = True
		# <!-- custom: Hold popups back from the first request on; a DLL without the binding leaves them in the window. (Claude code Fable 5.2) -->
		if hasattr(gc.getGame(), "setSASPilotPopupsHeld"):
			gc.getGame().setSASPilotPopupsHeld(True)
	names = [name for name in os.listdir(mailbox) if name.startswith("req_") and name.endswith(".json")]
	if not names:
		return
	names.sort()
	for name in names:
		path = os.path.join(mailbox, name)
		# <!-- custom: gameMs is the game-side time from reading the request through encoding the reply, so the client can tell it apart from the wait for the next tick; time.clock is the high-resolution timer on Windows in Python 2.4. (Claude code Opus 5.5) -->
		fStart = time.clock()
		# <!-- custom: Claimed by renaming req_ to run_ before it runs, and run_ removed only once the reply is written.
		# The first version read and deleted the request first, so a client that timed out could not tell a command never started, which is safe to retry, from one already running, which a retry would repeat (ChatGPT's review, 2026-11-14).
		# SASPilotClient.py's timeout now withdraws only a request still named req_. (Claude code Opus 5.5 + ChatGPT-5.6-Sol) -->
		# <!-- custom: Read the atomically published request before claiming it.
		# The first claim renamed, then read: a transient read error after the claim stranded the request under run_, where the poll never retries it, so the client waited out its timeout (the late-game Sevopedia sweep on the Hammurabi T403 save, 2026-11-27).
		# If the client withdraws it before the rename, the rename fails and nothing runs. (GPT-6.2-Sol + Claude code Opus 5.5) -->
		running = os.path.join(mailbox, "run_" + name[4:])
		try:
			handle = open(path, "rb")
			try:
				text = handle.read()
			finally:
				handle.close()
			os.rename(path, running)
		except (IOError, OSError):
			continue  # <!-- custom: still being written, withdrawn or already taken; the next tick retries (Claude code Fable 5.2) -->
		reply = _serve(text)
		state["served"] = state["served"] + 1
		iPyErrorWritesThrough = reply.pop("_pyErrorWritesThrough", None)
		newsSnapshot = reply.pop("_newsSnapshot", None)
		szReply = toJson(reply)
		szReply = szReply[:-1] + ',"gameMs":' + repr((time.clock() - fStart) * 1000.0) + ',"tick":"' + state.get("lastTick", "") + '"}'
		_writeAtomic(os.path.join(mailbox, "rep_" + name[4:]), szReply)
		# <!-- custom: Marked as reported only once the reply is written: marked while building it, a failed write lost the errors from the next reply too (Codex's review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if iPyErrorWritesThrough is not None:
			state["pyErrorWritesReported"] = iPyErrorWritesThrough
		# <!-- custom: The news's baseline likewise moves only once the reply carrying it is written. (Claude code Opus 5.5) -->
		if newsSnapshot is not None:
			state["newsSnapshot"] = newsSnapshot
		try:
			os.remove(running)
		except OSError:
			pass  # <!-- custom: the reply is out; a run_ file left behind only means the claim was not cleaned up (Claude code Opus 5.5) -->


# <!-- custom: Every file beside this one that it loads is named in this block, the UI and news files first, then the command siblings: they were in two places 300 lines apart, the user noticed (2026-11-28).
# A file only code here loads needs no shared module of names. (Claude code Opus 5.5) -->
# <!-- custom: SASPilotUI.py beside this file holds the ui* commands, loaded as SASPilot.py loads this one: compiled from the file, again whenever it changes, and once more after this module reloads (_siblingStamps starts over). (Claude code Opus 5.5) -->
_UI_NAME = "SASPilotUI"
# <!-- custom: SASPilotNews.py beside it builds the news every reply carries, split from this file as a concept of its own that grows (the user's suggestion, 2026-11-28); loaded the same way, but only when a reply is built, so idle ticks do not check a second file. (Claude code Opus 5.5) -->
_NEWS_NAME = "SASPilotNews"
# <!-- custom: The files beside this one that hold commands by topic, the parts of this file moved out since 2026-11-28: SASPilotCatalog.py the commands reading the game's definitions ('info', 'types', 'pedia'), SASPilotDiplomacy.py those talking and trading with the other players, SASPilotCities.py those running a city, SASPilotTechs.py technologies and research, SASPilotMilitary.py the forces, wars and espionage, SASPilotPolicy.py civics, religion and corporations, SASPilotEconomy.py gold, sliders, the cities' overview, growth limits and Great People, SASPilotStandings.py how the players stand (scores, victory, world), SASPilotTurnFlow.py the turn (todo, reminders, messages, popups, endturn), SASPilotUnits.py those commanding units, SASPilotMap.py the map as the player knows it, SASPilotExpansion.py where to explore and settle, SASPilotOptions.py Civ4's and BUG's settings.
# They are grouped by concept, not by the game's screens or by how a player or Firaxis divides them (the user, 2026-11-28): diplomacy and trade share a module although the game splits them between the diplomacy screen and the Foreign Advisor, and a city's production and citizens share one.
# Each is loaded before a request is served, as its commands and help must be there when the request is checked; SASPilotUI.py, loaded every tick for its hooks, is apart. (Claude code Opus 5.5) -->
_CATALOG_NAME = "SASPilotCatalog"
_TECHS_NAME = "SASPilotTechs"
_STANDINGS_NAME = "SASPilotStandings"
_COMMAND_SIBLINGS = (_CATALOG_NAME, "SASPilotDiplomacy", "SASPilotCities", _TECHS_NAME, "SASPilotUnits", "SASPilotMilitary", "SASPilotPolicy", "SASPilotEconomy", _STANDINGS_NAME, "SASPilotTurnFlow", "SASPilotMap", "SASPilotExpansion", "SASPilotOptions")
# <!-- custom: Each sibling file's (size, modification time) when it was last read; this was _uiStamp, the UI's alone, before SASPilotNews.py shared the loader. (Claude code Opus 5.5) -->
_siblingStamps = {}


def _readSibling(szName, szErrorKey):
	# <!-- custom: The source of the sibling file szName when it changed since it was last read, else None; a read error goes to _state[szErrorKey].
	# Codex's review found two flaws in the first version: os.stat ran outside the error handler before any request was served, so a missing or briefly locked SASPilotUI.py would have stopped every command, and the stamp was taken before the read, so a failed read waited for the next edit.
	# A read error now leaves the stamp alone and is retried on the next tick; only a file that was read is marked, whether it then loaded or failed to compile. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	path = os.path.join(os.path.dirname(__file__), szName + ".py")
	try:
		stat = os.stat(path)
		stamp = (stat.st_size, stat.st_mtime)
		if stamp == _siblingStamps.get(szName):
			return None
		handle = open(path, "rb")
		source = handle.read().replace("\r\n", "\n")
		handle.close()
	except (IOError, OSError):
		# <!-- custom: A read error forgets the stamp, so the file is compiled again once it reads, and the read error then gives way to that load's own result.
		# The UI loader first cleared the read error when the same file read again, as it otherwise blocked the ui commands until the next edit (Codex's review); but after a compile error, that cleared the compile error too without compiling, so a broken file went unreported (Codex reproduced it, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		_state[szErrorKey] = "%s cannot be read: %s" % (path, sys.exc_info()[1])
		if _siblingStamps.has_key(szName):
			del _siblingStamps[szName]
		return None
	_siblingStamps[szName] = stamp
	return (path, source)


def _compileSibling(szName, path, source):
	# <!-- custom: imp builds the module from its file.
	# Imported here, as the game's Python 2.4 has it but the modern Python the CI tests load this file with does not (removed in 3.12): a top-level import broke all 9 tests of test_saspilot_graphs.py. (Claude code Opus 5.5) -->
	import imp
	module = imp.new_module(szName)
	module.__file__ = path
	eval(compile(source + "\n", path, "exec"), module.__dict__)
	module.saspilot = sys.modules[__name__]
	return module


# <!-- custom: The command names each sibling module registered, so a reload takes away the commands its new version no longer has. (Claude code Opus 5.5) -->
_siblingCommands = {}


def _siblingExports(module):
	# <!-- custom: A sibling's commands and help, checked before the module replaces the loaded one, so a file that compiles but lacks _HELP fails its own load rather than every later request (Codex reproduced it, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	helpTexts = getattr(module, "_HELP", None)
	if not isinstance(helpTexts, dict):
		raise ValueError("%s has no _HELP dict" % module.__name__)
	commands = [szName for szName in dir(module) if szName.startswith("cmd_")]
	# <!-- custom: A command another file already has is refused: a sibling exporting cmd_endturn replaced the core's, and deleted it once the sibling dropped the export (Codex reproduced it in Python 2.4, 2026-11-28); no files clash today. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	for szCommand in commands:
		if not globals().has_key(szCommand) or szCommand in _siblingCommands.get(module.__name__, []):
			continue
		owners = [szOwner for szOwner in _siblingCommands.keys() if szCommand in _siblingCommands[szOwner]]
		raise ValueError("%s defines %s, which %s already has" % (module.__name__, szCommand, (owners or [__name__])[0]))
	return (commands, helpTexts)


def _registerSibling(szName, module, exports):
	# <!-- custom: Replaces the sibling's commands and help as one: a reload first only added, so a command removed from the file stayed callable, pointing at the previous module, whose globals Python had cleared (Codex reproduced it in Python 2.4, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	(commands, helpTexts) = exports
	for szCommand in _siblingCommands.get(szName, []):
		if globals().has_key(szCommand):
			del globals()[szCommand]
		if _HELP.has_key(szCommand[len("cmd_"):]):
			del _HELP[szCommand[len("cmd_"):]]
	for szCommand in commands:
		globals()[szCommand] = getattr(module, szCommand)
	_HELP.update(helpTexts)
	_siblingCommands[szName] = commands
	sys.modules[szName] = module


def _loadNews():
	# <!-- custom: A failed load keeps the previous news module, and the error goes in each reply's newsError, as for the ui commands. (Claude code Opus 5.5) -->
	read = _readSibling(_NEWS_NAME, "newsLoadError")
	if read is not None:
		try:
			module = _compileSibling(_NEWS_NAME, read[0], read[1])
		except Exception:
			_state["newsLoadError"] = "".join(traceback.format_exception(*sys.exc_info()))
		else:
			_state["newsLoadError"] = None
			sys.modules[_NEWS_NAME] = module
	return sys.modules.get(_NEWS_NAME)


def _loadCommandSibling(szName):
	# <!-- custom: Loads or reloads a command sibling if its file changed, replacing its commands and help in this module; a failed load keeps the previous version, and its commands then report the error, as the ui commands do, in _state[szName + "LoadError"].
	# It never raises, so a broken sibling stops only its own commands, not every request. (Claude code Opus 5.5) -->
	szErrorKey = szName + "LoadError"
	read = _readSibling(szName, szErrorKey)
	if read is not None:
		try:
			module = _compileSibling(szName, read[0], read[1])
			exports = _siblingExports(module)
		except Exception:
			_state[szErrorKey] = "".join(traceback.format_exception(*sys.exc_info()))
		else:
			_state[szErrorKey] = None
			_registerSibling(szName, module, exports)
	return sys.modules.get(szName)


def _loadCommandSiblings():
	for szName in _COMMAND_SIBLINGS:
		_loadCommandSibling(szName)


def _revealDebug(args):
	# <!-- custom: Debug Mode's reveal-all for the screens' collectors ('bfc', 'territory', 'scores', 'demographics') only when the request's fog is off: with fog on, Debug Mode let 'bfc' count a plot the team never revealed (Codex's review, 2026-11-28); here since the Standings commands needed it too. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	return bool(gc.getGame().isDebugMode() and _fogTeam(args) < 0)


def _sibling(szName):
	# <!-- custom: A command sibling for code here that needs one of its helpers rather than a command, such as 'graph' asking SASPilotTechs.py for the tech graph's nodes; raises if it never loaded.
	# Generalized from _catalog when the tech commands moved out (2026-11-28), as a second file's helpers were then needed here. (Claude code Opus 5.5) -->
	module = _loadCommandSibling(szName)
	if module is None:
		raise ValueError("%s.py failed to load:\n%s" % (szName, _state.get(szName + "LoadError")))
	return module


def _catalog():
	# <!-- custom: The catalog module for code that needs its helpers, such as SASPilotUI's Sevopedia kinds and the 'py' namespace's describe. (Claude code Opus 5.5) -->
	return _sibling(_CATALOG_NAME)


def _command(szName):
	# <!-- custom: A command that lives in a sibling file, such as 'relations' in SASPilotDiplomacy.py, for code here that calls it: the loader adds the siblings' commands to this module at run time, which static checks cannot see, so 'cmd_relations(args)' here read as an undefined name to star_import_names.py (2026-11-28); this says the command is looked up, and names a sibling that failed to load. (Claude code Opus 5.5) -->
	handler = globals().get("cmd_" + szName)
	if handler is None:
		_loadCommandSiblings()
		handler = globals().get("cmd_" + szName)
	if handler is None:
		errors = ["%s: %s" % (szSibling, _state.get(szSibling + "LoadError")) for szSibling in _COMMAND_SIBLINGS if _state.get(szSibling + "LoadError")]
		raise ValueError("no command %s is loaded%s" % (szName, errors and "; " + "; ".join(errors) or ""))
	# <!-- custom: Refused like a direct request when its sibling's last reload failed: Codex simulated a syntax error in SASPilotExpansion.py, and a direct 'plansites' was refused while 'reminders' still ran the old handler through here (2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	for szSibling in _COMMAND_SIBLINGS:
		if hasattr(sys.modules.get(szSibling), "cmd_" + szName) and _state.get(szSibling + "LoadError"):
			raise ValueError("%s.py failed to load:\n%s" % (szSibling, _state[szSibling + "LoadError"]))
	return handler


def _describe(target):
	# <!-- custom: The catalog's describe for the 'py' namespace, resolved at each call. (Claude code Opus 5.5) -->
	return _catalog().describe(target)


def _loadUI():
	read = _readSibling(_UI_NAME, "uiLoadError")
	if read is None:
		return
	# <!-- custom: A failed load keeps the previous ui commands and is reported by each ui command, so a syntax error in an edit does not stop the other commands. (Claude code Opus 5.5) -->
	try:
		module = _compileSibling(_UI_NAME, read[0], read[1])
		exports = _siblingExports(module)
		# <!-- custom: Kept alive before its wrappers go on the screen class, and for good: the first test kept no reference to the module, and Python 2 set the freed module's globals to None, so every recorded call failed with "'NoneType' object is not callable", 479 popups from the main interface's own drawing.
		# Every loaded version stays in this list, as a wrapper left by a failed or partial install could still point to it (Codex's review); a few modules per session. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		_state.setdefault("uiModules", []).append(module)
		module._reloaded()
	except Exception:
		_state["uiLoadError"] = "".join(traceback.format_exception(*sys.exc_info()))
		return
	_state["uiLoadError"] = None
	_registerSibling(_UI_NAME, module, exports)


def aroundMainInterfaceBuild(state, bBefore):
	# <!-- custom: Called by SASPilot.py around the main interface's build at game start, possibly before the first poll, so the state is taken here; SASPilotUI records the build. (Claude code Opus 5.5) -->
	global _state
	_state = state
	# <!-- custom: Loaded before the build only, so the cleanup after it runs in the module that started recording (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if bBefore:
		_loadUI()
	ui = sys.modules.get(_UI_NAME)
	if ui is not None:
		ui._aroundMainBuild(bBefore)


def _checkedHandler(name, args):
	if str(name).startswith("ui") and _state.get("uiLoadError"):
		raise ValueError("SASPilotUI.py failed to load:\n%s" % _state["uiLoadError"])
	for szSibling in _COMMAND_SIBLINGS:
		if hasattr(sys.modules.get(szSibling), "cmd_" + str(name)) and _state.get(szSibling + "LoadError"):
			raise ValueError("%s.py failed to load:\n%s" % (szSibling, _state[szSibling + "LoadError"]))
	# <!-- custom: The command's function, once its name and argument keys are checked: 'civics adopt=CIVIC_THEOCRACY' returned the civics list as if it had worked, as the command takes set= and the unknown key was ignored (fog-on playthrough, turn 131, 2026-11-13). A key the command's help does not list is refused; player and fog are read by shared helpers for any command.
	# Used by 'batch' and 'profile' too, which first called handlers directly and so skipped the check (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	handler = globals().get("cmd_" + str(name))
	if handler is None:
		raise ValueError("unknown command %r; 'help' lists the commands" % name)
	allowed = _allowedArgs(name)
	unknown = [key for key in args.keys() if key not in allowed]
	if unknown:
		# <!-- custom: A hint for the keys agents guess first: 'uiopen screen=victory' and 'uipress name=members' were each refused with the whole key list, the right keys being name= and widget= or text= (2026-11-21). (Claude code Opus 5.5) -->
		hints = []
		for key in unknown:
			for guess in _ARG_GUESSES.get(key, ()):
				if guess in allowed:
					hints.append("%s= for %s=" % (guess, key))
		szHint = ""
		if hints:
			szHint = "; did you mean " + ", ".join(hints) + "?"
		raise ValueError("%s takes no %s; it takes: %s%s" % (name, ", ".join(unknown), ", ".join(allowed) or "nothing", szHint))
	# <!-- custom: A required argument left out is named before the command runs: 'emphasize city=Babylon' and 'specialist city=Babylon' answered with a bare KeyError: 'type' (2026-11-28).
	# Listed per command rather than caught as KeyError after the call, which would hide a KeyError raised by a bug inside a handler (Codex's review); commands with alternative arguments check their own. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	missing = [key for key in _REQUIRED_ARGS.get(str(name), ()) if not args.has_key(key)]
	if missing:
		raise ValueError("%s needs %s; it takes: %s" % (name, ", ".join(missing), ", ".join(allowed)))
	return handler


# <!-- custom: Arguments a command cannot run without, as its help lists them. (Claude code Opus 5.5) -->
_REQUIRED_ARGS = {"specialist": ("type",), "emphasize": ("type",), "shore": ("x", "y")}


# <!-- custom: The keys agents tried in place of a command's own, with what that command may take instead; used only to word the refusal above. (Claude code Opus 5.5) -->
# <!-- custom: "name" also maps to "path": 'save name=...' was refused with no hint (save/reload test, 2026-11-22). (Claude code Opus 5.5) -->
_ARG_GUESSES = {"screen": ("name",), "name": ("widget", "text", "path"), "tab": ("widget", "text"), "button": ("widget", "text"), "file": ("out", "save"), "path": ("out", "save")}


def _allowedArgs(name):
	# <!-- custom: The argument names from the end of the command's help, "args: unit, x, y (default ...), player."; a help without "args:" takes none but the shared ones.
	# The first version left such commands unchecked (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	szHelp = _HELP.get(name, "")
	iStart = szHelp.rfind("args:")
	szArgs = ""
	if iStart >= 0:
		szArgs = szHelp[iStart + len("args:"):]
	while re.search(r"\([^()]*\)", szArgs):
		szArgs = re.sub(r"\([^()]*\)", "", szArgs)
	szArgs = szArgs.split(".")[0]
	names = []
	for szPart in szArgs.split(","):
		match = re.match(r"\s*([A-Za-z_0-9]+)", szPart)
		# <!-- custom: sas-ci-string-compare-exemption: The launch settings use a literal none marker. (GPT-6.2-Sol) -->
		if match is not None and match.group(1) != "none":
			names.append(match.group(1))
	for szShared in ("player", "fog"):
		if szShared not in names:
			names.append(szShared)
	return names


def _applyLaunchRole():
	# <!-- custom: The role 'SASPilotClient.py start --role' wrote in the per-run INI ([SASPilot] Role), applied and locked once, before the first request is served, so no command can run under another role first (Codex's review, round 33).
	# Read here rather than in the SASPilot.py loader, which cannot be changed while Civ4 runs; the loader's own INI reader is reused.
	# A role the bridge does not know is refused loudly on every request rather than ignored. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if _state.get("launchRoleRead"):
		return
	import SASPilot
	szRole = SASPilot._pilotSection().get("role")
	if szRole:
		if szRole not in _ROLE_ALLOWED:
			raise ValueError("the per-run INI's [SASPilot] Role is %s, which is not play, assist or all" % szRole)
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox uses stable role keys. (GPT-6.2-Sol) -->
		if szRole != "all":
			_state["role"] = szRole
			_state["fog"] = True
		_state["roleLocked"] = True
	_state["launchRoleRead"] = True


def _serve(text):
	reply = {"ok": False}
	bAccepted = False
	requestArgs = {}
	try:
		request = fromJson(text)
		reply["id"] = request.get("id")
		# <!-- custom: Codex's review simulated a stale req_ that SASPilot._start could not delete from a recycled PID's folder, and the new game ran it.
		# A launched session refuses any request not carrying its own session ID, which SASPilotClient.py reads from hello.json; without a session (SAS_PILOT_ON with no per-run INI) every request is served, as before. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		if _state.get("session") and request.get("session") != _state.get("session"):
			raise ValueError("request %s is for session %s, not this game's %s; it was not run" % (request.get("id"), request.get("session"), _state.get("session")))
		name = request["cmd"]
		args = request.get("args") or {}
		_applyLaunchRole()
		bAccepted = True
		_loadCommandSiblings()
		handler = _checkedHandler(name, args)
		_checkRole(name, args)
		# <!-- custom: The request's fog counts for the news only once the role allows the request: taken before _checkRole, a play session's refused fog=0 gave a full-view rank in the refusal's news (Codex reproduced it). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		requestArgs = args
		# <!-- custom: On unless 'look follow=0' turns it off: the user watching the Orleans attack (turn 129 of the turn-0 game, 2026-11-14) asked for the camera to follow without anyone having to switch it on each session. (Claude code Opus 5.5) -->
		if _state.get("follow", True):
			_followOrder(name, args)
		reply["result"] = handler(args)
		reply["ok"] = True
	except Exception:
		kind, error, trace = sys.exc_info()
		reply["error"] = "%s: %s" % (getattr(kind, "__name__", str(kind)), error)
		reply["traceback"] = "".join(traceback.format_exception(kind, error, trace))
	game = gc.getGame()
	reply["gameTurn"] = game.getGameTurn()
	_reportNewErrors(reply)
	# <!-- custom: Only for a request of this session, once its launch role is applied: a stale request from another session got news too, and could set a baseline without the role's fog, as the role is applied after the session check (Codex reproduced it). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if bAccepted:
		_reportNews(reply, requestArgs)
	return reply


def _reportNews(reply, requestArgs):
	# <!-- custom: The news since the previous reply, built by SASPilotNews.py beside this file, which says what it holds and why. (Claude code Opus 5.5) -->
	# <!-- custom: No game to compare while one loads: as 'ping' does, nothing is reported before an active player and the final initialization; the first version raised newsError on every ping of a load (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	game = gc.getGame()
	if game.getActivePlayer() < 0 or not game.isFinalInitialized():
		return
	# <!-- custom: A failure here is reported beside the command's own result rather than replacing it, as the command itself ran. (Claude code Opus 5.5) -->
	try:
		news = _loadNews()
		if _state.get("newsLoadError"):
			reply["newsError"] = "SASPilotNews.py failed to load: %s" % _state["newsLoadError"]
		if news is not None:
			news.report(reply, requestArgs)
	except Exception:
		reply["newsError"] = "%s: %s" % (sys.exc_info()[0].__name__, sys.exc_info()[1])


def _reportNewErrors(reply):
	# <!-- custom: Any reply carries the Python errors this client wrote since the previous reply, so an agent learns of one without thinking to read the log (the user's idea, 2026-11-28).
	# Found by the user that day: the options screen's refresh raised after 'resolution' (KI#123.7), code the EXE ran between requests, so no reply showed it while the agent went on testing. (Claude code Opus 5.5) -->
	count = _state.setdefault("pyErrorWrites", [0])
	iSeen = _state.get("pyErrorWritesReported", 0)
	# <!-- custom: 'pyerrors clear=1' sets the count back to 0. (Claude code Opus 5.5) -->
	if count[0] < iSeen:
		iSeen = 0
	if count[0] > iSeen:
		rows = [row for row in _errorText(_state.setdefault("pyErrors", [])[-(count[0] - iSeen):]).split(u"\n") if row.strip()]
		reply["pythonErrors"] = {"writes": count[0] - iSeen, "lines": rows[-12:]}
	reply["_pyErrorWritesThrough"] = count[0]


def _errorText(writes):
	# <!-- custom: The writes as one Unicode text, which toJson escapes: encoded to UTF-8 bytes first, as both this and 'pyerrors' did, the JSON writer read them as Windows-1252 and turned an e acute into two characters (Codex's review, 2026-11-28).
	# A byte write is decoded as UTF-8 when it is valid, else with Windows' ANSI code page (mbcs), in which the game's French error messages come. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	parts = []
	for part in writes:
		if not isinstance(part, unicode):
			try:
				part = part.decode("utf-8")
			except UnicodeError:
				part = part.decode("mbcs", "replace")
		parts.append(part)
	return u"".join(parts)


# <!-- custom: Lookups (Claude code Opus 5.5) -->

def _typeName(info):
	if info is None:
		return None
	return info.getType()


def _typeOrNone(getter, iType):
	if iType is None or iType < 0:
		return None
	return getter(iType).getType()


# <!-- custom: Keep -1 for optional XML types and command arguments that need their own error or fallback. (GPT-6.2-Sol) -->
def _findOptionalInfoType(szType):
	return gc.getInfoTypeForString(szType)


def _infoIndex(szType):
	iType = _findOptionalInfoType(szType)
	if iType < 0:
		raise ValueError("unknown XML type %s" % szType)
	return iType


def _typedIndex(szType, szPrefix, iNum, getter):
	# <!-- custom: _infoIndex resolves any XML type, so 'specialist type=UNIT_WARRIOR' would have passed a unit's index to the DLL as a specialist (Codex's review); check that the type belongs to the kind the command takes, by its entry's own type. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
	iType = _infoIndex(szType)
	if iType >= iNum or getter(iType).getType() != szType:
		raise ValueError("%s is not a %s type" % (szType, szPrefix))
	return iType


def _enum(enumClass, szName):
	# <!-- custom: Enum arguments are passed by their name, e.g. MISSION_FORTIFY, and resolved on the Boost.Python enum class. (Claude code Fable 5.2) -->
	if isinstance(szName, (int, long)):
		return szName
	value = getattr(enumClass, szName, None)
	if value is None:
		# <!-- custom: At turn 323 of the ASOKA save (2026-11-28) 56 orders failed as "unknown MissionTypes MISSION_SLEEP", a valid name: the agent's command file had CRLF lines, so each name ended in an unseen \r. repr shows such a character, and the valid names follow, as a wrong guess needs them too. (Claude code Opus 5.5) -->
		names = sorted([name for name in dir(enumClass) if name.isupper() and not name.startswith("NUM_") and not name.startswith("NO_")])
		raise ValueError("unknown %s %r; it takes %s" % (enumClass.__name__.split(".")[-1], szName, ", ".join(names)))
	return value


def _enumName(enumClass, value):
	# <!-- custom: The reverse of _enum, for enums without XML info; a NO_ value gives null, as _typeOrNone does for XML types. (Claude code Opus 5.5) -->
	iValue = int(value)
	if iValue < 0:
		return None
	for name in dir(enumClass):
		if name.isupper() and not name.startswith("NUM_") and not name.startswith("NO_") and int(getattr(enumClass, name)) == iValue:
			return name
	return iValue


def _activePlayerId():
	iPlayer = gc.getGame().getActivePlayer()
	if iPlayer < 0:
		raise ValueError("no game is running (no active player)")
	return iPlayer


def _checkedPlayerId(value):
	# <!-- custom: gc.getPlayer indexes the native player array without a check, so -2 read before it in a Release DLL; 'contact' already checked its ID, while 'trade', 'propose' and every player= argument did not (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iPlayer = int(value)
	if iPlayer < 0 or iPlayer >= gc.getMAX_PLAYERS() or not gc.getPlayer(iPlayer).isAlive():
		raise ValueError("no living player %d" % iPlayer)
	return iPlayer


def _playerId(args):
	iPlayer = args.get("player")
	if iPlayer is None:
		return _activePlayerId()
	return _checkedPlayerId(iPlayer)


def _player(args):
	return gc.getPlayer(_playerId(args))


def _units(player):
	result = []
	(unit, iterator) = player.firstUnit(False)
	while unit:
		if not unit.isNone():
			result.append(unit)
		(unit, iterator) = player.nextUnit(iterator, False)
	return result


def _cities(player):
	result = []
	(city, iterator) = player.firstCity(False)
	while city:
		if not city.isNone():
			result.append(city)
		(city, iterator) = player.nextCity(iterator, False)
	return result


def _unit(args):
	player = _player(args)
	# <!-- custom: 'sites' without unit= first failed as a bare KeyError: 'unit' (islands replay, 2026-11-15); name the missing argument instead. (Claude code Opus 5.5) -->
	if not args.has_key("unit"):
		raise ValueError("this command needs unit=<id>; 'units' lists ours")
	unit = player.getUnit(int(args["unit"]))
	# <!-- custom: Under fog, another team's unit the team does not see as that player's, masked (a Privateer flying as a Barbarian) or out of sight, is refused here as a unit the player does not have, from this one line: a refusal raised elsewhere sent a different traceback, which still told a masked unit from a missing one (Codex's fourth review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if unit is None or unit.isNone() or _hiddenUnderFog(args, unit):
		raise ValueError("player %d has no unit %s" % (player.getID(), args["unit"]))
	return unit


def _hiddenUnderFog(args, unit):
	iTeam = _fogTeam(args)
	if iTeam < 0 or unit.getTeam() == iTeam:
		return False
	return _fogOwner(unit, iTeam) is None


def _city(args):
	player = _player(args)
	key = args["city"]
	# <!-- custom: str(key) raised UnicodeEncodeError on a Portuguese city name with a non-ASCII letter, which broke 'turn' through its homeUnknown reminder (JOAO turn-112 save, 2026-11-22); unicode() takes both kinds of string. (Claude code Opus 5.5) -->
	if isinstance(key, (int, long)) or unicode(key).isdigit():
		city = player.getCity(int(key))
		if city is not None and not city.isNone():
			return city
	for city in _cities(player):
		if city.getName().lower() == unicode(key).lower():
			return city
	raise ValueError("player %d has no city %s" % (player.getID(), key))


def _plot(args):
	plot = CyMap().plot(int(args["x"]), int(args["y"]))
	if plot is None or plot.isNone():
		raise ValueError("no plot at %s,%s" % (args["x"], args["y"]))
	return plot


def _yields(getter):
	# <!-- custom: Boost.Python rejects a plain int where the C++ signature has an enum (CyPlot.getYield raised ArgumentError), so convert with the enum class. (Claude code Fable 5.2) -->
	return [getter(YieldTypes(i)) for i in range(YieldTypes.NUM_YIELD_TYPES)]


# <!-- custom: Views (Claude code Opus 5.5) -->

def _fogOwner(unit, iFogTeam):
	# <!-- custom: The owner iFogTeam sees for a rival unit, through the C++ 'units' writer (getSASFogVisualOwner), so a Privateer stays a Barbarian even in Debug Mode, where CyUnit.getVisualOwner gives the real owner (Codex's review, 2026-11-28).
	# The writer is asked for the real owner's units, which it lists by the owner the team sees: the unit is there only when it is not masked. Matching across all players picked the first of two units sharing an ID, plot and type, as IDs are per player, and 'unit player=<real owner>' answering at all confirmed a masked unit's owner (Codex's third review).
	# None for a unit not listed, masked or out of sight, which _unit refuses as one the player does not have. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	szType = gc.getUnitInfo(unit.getUnitType()).getType()
	for other in fromJson(_pilotGame("getSASPilotPathJson").getSASPilotUnitsJson(unit.getOwner(), iFogTeam)):
		if other["id"] == unit.getID() and other["x"] == unit.getX() and other["y"] == unit.getY() and other["type"] == szType:
			return other["owner"]
	return None


def _unitBrief(unit, iFogTeam=None):
	# <!-- custom: The 'units' list and the units inside plots come from appendSASPilotUnitJson in CvGameInterface.cpp instead; keep the two writers' fields the same. (Claude code Opus 5.5) -->
	# <!-- custom: experience, level and the unit's own name added as in the C++ writer (2026-11-14). (Claude code Opus 5.5) -->
	if iFogTeam is None:
		iFogTeam = _fogTeam({})
	# <!-- custom: Under fog, a rival's owner as the viewing team sees it and no moves left, experience, level or group, as in the C++ writer (Codex's review, 2026-11-28); the owner comes from that writer (_fogOwner), as CyUnit.getVisualOwner gives the real owner in Debug Mode. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if iFogTeam >= 0 and unit.getTeam() != iFogTeam:
		result = {"id": unit.getID(), "type": gc.getUnitInfo(unit.getUnitType()).getType(), "x": unit.getX(), "y": unit.getY(), "owner": _fogOwner(unit, iFogTeam), "damage": unit.getDamage()}
	else:
		result = {"id": unit.getID(), "type": gc.getUnitInfo(unit.getUnitType()).getType(), "x": unit.getX(), "y": unit.getY(), "owner": unit.getOwner(), "movesLeft": unit.movesLeft(), "damage": unit.getDamage(), "group": unit.getGroupID(), "experience": unit.getExperience(), "level": unit.getLevel()}
	if unit.getNameNoDesc():
		result["name"] = unit.getNameNoDesc()
	# <!-- custom: The unit's state as in the C++ writer (2026-11-15): for every unit in the full view, and for our own units under fog, as the game shows rivals' states nowhere.
	# iFogTeam is the request's (_fogTeam(args)); the first version read the session switch alone, so 'fog=1' on one request still gave a rival's orders, which the C++ writer omits (Codex's review).
	# Callers without a request leave it None for the session switch. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	group = unit.getGroup()
	if iFogTeam < 0 or unit.getTeam() == iFogTeam:
		result["activity"] = _enumName(ActivityTypes, group.getActivityType())
		result["automate"] = _enumName(AutomateTypes, group.getAutomateType())
		result["fortifyTurns"] = unit.getFortifyTurns()
		result["promotionReady"] = bool(unit.isPromotionReady())
		# <!-- custom: Promoting heals half the damage (CvUnit::promotionHeal, leader promotions excepted), and the pick can wait for the opponent: at turn 17 of the 2026-11-19 validation run the Warrior took Combat I at 17 damage, healing 8, which the user pointed out was the cheap use of both. (Claude code Opus 5.5) -->
		if result["promotionReady"]:
			result["promotionHealsNow"] = unit.getDamage() * 50 / 100
			result["promotionAdvice"] = "promoting heals half the damage and the pick can wait: hold it while healthy and nothing is to fight, use it after a hard fight or just before a known matchup, as plans change (a planned city assault can turn into a field battle, or the reverse)"
		result["mission"] = None
		if group.getLengthMissionQueue() > 0:
			result["mission"] = gc.getMissionInfo(group.getMissionType(0)).getType()
			dest = _headMissionPlot(group, iFogTeam)
			if dest is not None:
				result["missionPlot"] = [dest.getX(), dest.getY()]
	return result


def _headMissionPlot(group, iViewTeam):
	# <!-- custom: As getSASHeadMissionPlot in CvGameCoreUtils.cpp: the head mission target, Move To and Route To by their plot, Move To Unit by the target unit plot only while iViewTeam (-1: always) sees it; lastMissionPlot gave the end of the queue and the live position of a rival out of sight (Codex's review, 2026-11-15). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	eMission = group.getMissionType(0)
	if eMission in (MissionTypes.MISSION_MOVE_TO, MissionTypes.MISSION_ROUTE_TO):
		plot = CyMap().plot(group.getMissionData1(0), group.getMissionData2(0))
		if plot is None or plot.isNone():
			return None
		return plot
	if eMission == MissionTypes.MISSION_MOVE_TO_UNIT:
		iOwner = group.getMissionData1(0)
		if iOwner < 0 or iOwner >= gc.getMAX_PLAYERS():
			return None
		target = gc.getPlayer(iOwner).getUnit(group.getMissionData2(0))
		if target is None or target.isNone():
			return None
		if iViewTeam >= 0 and target.getTeam() != iViewTeam and (not target.plot().isVisible(iViewTeam, False) or target.isInvisible(iViewTeam, False)):
			return None
		return target.plot()
	return None


def _missionQueue(group):
	queue = []
	for i in range(group.getLengthMissionQueue()):
		iData1 = group.getMissionData1(i)
		# <!-- custom: A build mission's data1 is a BuildTypes index, which came back as 17 in the fog-on playthrough (2026-11-13); name it as every other type.
		# Move targets keep their x and y. (Claude code Opus 5.5) -->
		if group.getMissionType(i) == MissionTypes.MISSION_BUILD and iData1 >= 0:
			iData1 = gc.getBuildInfo(iData1).getType()
		queue.append({"mission": gc.getMissionInfo(group.getMissionType(i)).getType(), "data1": iData1, "data2": group.getMissionData2(i)})
	return queue


def _unitFull(unit, iFogTeam=None):
	# <!-- custom: iFogTeam passed on to the briefs, as with _unitBrief: 'unit unit=<ours> fog=1' with the session switch off still gave the live missionPlot of a followed rival (Codex's review, 2026-11-15). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	result = _unitBrief(unit, iFogTeam)
	group = unit.getGroup()
	result["name"] = unit.getName()
	result["strength"] = unit.baseCombatStr()
	result["baseMoves"] = unit.baseMoves()
	# <!-- custom: An air unit's range, as its hover shows it: planning strikes on Istanbul at turn 308 of the ASOKA save (2026-11-28) needed to know which of our cities the Stealth Bombers could reach it from, and 'unit' gave no range. (Claude code Opus 5.5) -->
	if unit.airRange() > 0:
		result["airRange"] = unit.airRange()
	# <!-- custom: Whether the unit may enter peaks, as SAS's Scout may; SASPilotScout.py then keeps peaks as look-outs (2026-11-19). (Claude code Opus 5.5) -->
	result["canMoveImpassable"] = unit.canMoveImpassable()
	result["level"] = unit.getLevel()
	result["experience"] = unit.getExperience()
	result["fortifyTurns"] = unit.getFortifyTurns()
	result["canMove"] = unit.canMove()
	result["domain"] = _typeOrNone(gc.getDomainInfo, unit.getDomainType())
	result["unitAI"] = _typeOrNone(gc.getUnitAIInfo, unit.getUnitAIType())
	result["promotions"] = [gc.getPromotionInfo(i).getType() for i in range(gc.getNumPromotionInfos()) if unit.isHasPromotion(i)]
	result["cargo"] = unit.getCargo()
	# <!-- custom: After COMMAND_LOAD at turn 114 of the fog-on playthrough (2026-11-13), the Galley showed cargo 1 but not which unit, and the Archer did not show its ship; the window shows both. (Claude code Opus 5.5) -->
	result["cargoSpace"] = unit.cargoSpace()
	result["transport"] = None
	if unit.isCargo():
		result["transport"] = unit.getTransportUnit().getID()
	if unit.hasCargo():
		plot = unit.plot()
		result["cargoUnits"] = [_unitBrief(plot.getUnit(i), iFogTeam) for i in range(plot.getNumUnits()) if plot.getUnit(i).isCargo() and plot.getUnit(i).getTransportUnit().getID() == unit.getID() and plot.getUnit(i).getOwner() == unit.getOwner()]
	result["groupSize"] = group.getNumUnits()
	# <!-- custom: These first came as numbers ("activity": 6, "automate": 3) while every other type is a name; the fog-on playthrough (2026-11-13) needed the enum read up to know a scout was exploring. (Claude code Opus 5.5) -->
	result["activity"] = _enumName(ActivityTypes, group.getActivityType())
	result["automate"] = _enumName(AutomateTypes, group.getAutomateType())
	result["readyToMove"] = group.readyToMove(False)
	result["missions"] = _missionQueue(group)
	return result


def _orderData(order):
	eOrder = order.eOrderType
	if eOrder == OrderTypes.ORDER_TRAIN:
		return gc.getUnitInfo(order.iData1).getType()
	if eOrder == OrderTypes.ORDER_CONSTRUCT:
		return gc.getBuildingInfo(order.iData1).getType()
	if eOrder == OrderTypes.ORDER_CREATE:
		return gc.getProjectInfo(order.iData1).getType()
	if eOrder == OrderTypes.ORDER_MAINTAIN:
		return gc.getProcessInfo(order.iData1).getType()
	return "ORDER_%d" % int(eOrder)


def _starvesInTurns(city):
	# <!-- custom: Turns until a starving city loses a citizen, None when it is not starving or cannot shrink: foodTurnsLeft is -1 then, so at turn 303 of the ASOKA save (2026-11-28), with 16 cities starving after lost luxury imports, nothing said which would shrink first (the user asked about the food reserve).
	# CvCity::doGrowth shrinks the city once its stored food goes below 0, so 3 stored at -3 a turn lasts one turn and shrinks on the second. (Claude code Opus 5.5) -->
	iDiff = city.foodDifference(True)
	if iDiff >= 0 or city.getPopulation() <= 1:
		return None
	return city.getFood() // -iDiff + 1


def _cityBrief(city):
	queue = [_orderData(city.getOrderFromQueue(i)) for i in range(city.getOrderQueueLength())]
	return {"id": city.getID(), "name": city.getName(), "x": city.getX(), "y": city.getY(), "owner": city.getOwner(), "population": city.getPopulation(), "queue": queue, "productionTurnsLeft": city.getProductionTurnsLeft(), "foodTurnsLeft": city.getFoodTurnsLeft(), "starvesInTurns": _starvesInTurns(city)}


def _plotFull(plot):
	# <!-- custom: Written in C++ by CyGame.getSASPilotPlotsJson, which took 0.32 ms for 441 plots against 8 ms for the Python writer it replaced (2026-11-13); the user preferred the long-term speed.
	# There is one writer only, so a new plot field goes in appendSASPilotPlotJson in CvGameInterface.cpp and needs a DLL build; see "Would the DLL be faster?"
	# in README_SASPilot.md. (Claude code Opus 5.5) -->
	return RawJson(_plotsJson(plot.getX(), plot.getY(), 0)[1:-1])


def _plotsJson(iX, iY, iRadius, iFogTeam=-1):
	text = _pilotGame("getSASPilotPathJson").getSASPilotPlotsJson(iX, iY, iRadius, iFogTeam)
	# <!-- custom: sas-ci-string-compare-exemption: The DLL bridge returns the JSON null sentinel as text. (GPT-6.2-Sol) -->
	if text == "null":
		raise ValueError("radius %d is out of range: 0 to the larger map side" % iRadius)
	# <!-- custom: The area ID comes from the true map, so with fog it leaked hidden geography: in the scouting trial (2026-11-14) the bay by the capital and a sea seen far south-west shared one ID, telling that they connect through plots nobody had seen.
	# appendSASPilotPlotJson now writes null with fog; this blanks it for a DLL built before that change and can go once one is installed. (Claude code Opus 5.5) -->
	if iFogTeam >= 0:
		text = re.sub(r'"area":-?\d+', '"area":null', text)
	return text


def _pilotGame(szNewestBinding):
	# <!-- custom: SASPilot's C++ bindings grew over several builds, and a DLL without the newest one a command needs, such as the shipped Release DLL until it is refreshed, would raise a bare AttributeError or TypeError; name the cause instead. (Claude code Fable 5.2) -->
	game = gc.getGame()
	if not hasattr(game, szNewestBinding):
		raise ValueError("this DLL predates CyGame.%s; build or install a current one" % szNewestBinding)
	return game


def _fogTeam(args):
	# <!-- custom: The team whose knowledge limits a reply, or -1 for the full view: a request's own fog argument first, then the session's 'fog' switch. (Claude code Fable 5.2) -->
	bFog = args.get("fog")
	if bFog is None:
		bFog = _state.get("fog", False)
	if not bFog:
		return -1
	return gc.getPlayer(_activePlayerId()).getTeam()


def _requireOwnTeamUnderFog(args, player, szWhat):
	# <!-- custom: For commands that read a player's own records (its land, spies, Great People), which the window shows only for the viewing team: under fog, player= naming another team is refused. Shared by 'routes', 'spy' and 'greatpeople' after Codex's reviews found each could be pointed at a rival (2026-11-14). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iTeam = _fogTeam(args)
	if iTeam >= 0 and player.getTeam() != iTeam:
		raise ValueError("%s of player %d, another team, is hidden; fog is on" % (szWhat, player.getID()))


def _requireSeen(args, iOwner, plot, szWhat):
	# <!-- custom: With fog on, another team's unit or city is only given when the active team sees its plot now, as on the map.
	# Returns whether it is another team's. (Claude code Fable 5.2) -->
	iTeam = _fogTeam(args)
	if iTeam < 0 or gc.getPlayer(iOwner).getTeam() == iTeam:
		return False
	if not plot.isVisible(iTeam, False):
		raise ValueError("%s is not in sight; fog is on" % szWhat)
	return True


def _playerFull(player):
	iPlayer = player.getID()
	team = gc.getTeam(player.getTeam())
	result = {"id": iPlayer, "team": player.getTeam(), "name": player.getName(), "civ": _typeOrNone(gc.getCivilizationInfo, player.getCivilizationType()), "leader": _typeOrNone(gc.getLeaderHeadInfo, player.getLeaderType())}
	result["alive"] = player.isAlive()
	result["human"] = player.isHuman()
	result["turnActive"] = player.isTurnActive()
	result["score"] = gc.getGame().getPlayerScore(iPlayer)
	result["gold"] = player.getGold()
	result["goldRate"] = player.calculateGoldRate()
	result["commercePercent"] = [player.getCommercePercent(CommerceTypes(i)) for i in range(CommerceTypes.NUM_COMMERCE_TYPES)]
	result["research"] = _typeOrNone(gc.getTechInfo, player.getCurrentResearch())
	if player.getCurrentResearch() >= 0:
		result["researchTurnsLeft"] = player.getResearchTurnsLeft(player.getCurrentResearch(), True)
	result["civics"] = [gc.getCivicInfo(player.getCivics(i)).getType() for i in range(gc.getNumCivicOptionInfos())]
	result["stateReligion"] = _typeOrNone(gc.getReligionInfo, player.getStateReligion())
	result["numCities"] = player.getNumCities()
	result["numUnits"] = player.getNumUnits()
	result["population"] = player.getTotalPopulation()
	result["capital"] = None
	capital = player.getCapitalCity()
	if capital is not None and not capital.isNone():
		result["capital"] = capital.getName()
	result["atWarWith"] = [i for i in range(gc.getMAX_CIV_TEAMS()) if i != player.getTeam() and gc.getTeam(i).isAlive() and team.isAtWar(i)]
	result["anarchyTurns"] = player.getAnarchyTurns()
	return result


# <!-- custom: Read commands (Claude code Opus 5.5) -->

# <!-- custom: One line per command for 'help', kept beside each function instead of a docstring. (Claude code Fable 5.2) -->
# <!-- custom: Help texts are returned as written, never %-formatted, so a percent sign is a plain %: the first 'advise' help had "70%%", from habit with format strings, which 'help' would have shown doubled (2026-11-14).
# It now says per mille, as the odds are given. (Claude code Opus 5.5) -->
_HELP = {}

_HELP["help"] = "List the commands with their one-line descriptions."


def cmd_help(args):
	return _HELP


_HELP["ping"] = "Bridge and game state: revision, PID, whether a game runs, turn, active player and whether it is that player's turn."


def cmd_ping(args):
	game = gc.getGame()
	iActive = game.getActivePlayer()
	result = {"pilotRevision": PILOT_REVISION, "sourceDigest": SOURCE_DIGEST, "pid": os.getpid(), "served": _state["served"], "loads": _state.get("loads"), "ticks": _state["ticks"], "reloadError": _state.get("reloadError"), "tickError": _state.get("tickError"), "tickErrorCount": _state.get("tickErrorCount", 0), "lastTickError": _state.get("lastTickError")}
	result["inGame"] = (iActive >= 0 and game.isFinalInitialized())
	result["activePlayer"] = iActive
	if result["inGame"]:
		player = gc.getPlayer(iActive)
		result["gameTurn"] = game.getGameTurn()
		result["gameYear"] = game.getGameTurnYear()
		result["turnActive"] = player.isTurnActive()
		result["autoPlayTurns"] = game.getAIAutoPlay()
		result["paused"] = game.isPaused()
		result["gameState"] = int(game.getGameState())
		result["debugMode"] = game.isDebugMode()
		result["mapScript"] = CyMap().getMapScriptName()
		result["gridWidth"] = CyMap().getGridWidth()
		result["gridHeight"] = CyMap().getGridHeight()
		# <!-- custom: The enabled game options, so a run can confirm its setup, such as GAMEOPTION_NO_EVENTS: the user tests with random events off, as they add variation between runs, and new games take it from the user's CivilizationIV.ini. (Claude code Fable 5.2) -->
		result["gameOptions"] = [gc.getGameOptionInfo(i).getType() for i in range(gc.getNumGameOptionInfos()) if game.isOption(GameOptionTypes(i))]
		# <!-- custom: The difficulty, which the Victory screen shows a player: the user asked whether SASPilot played Monarch or Noble (2026-11-14), and no command said.
		# The game's level and the active player's, which can differ. (Claude code Opus 5.5) -->
		result["handicap"] = _typeOrNone(gc.getHandicapInfo, game.getHandicapType())
		if game.getActivePlayer() >= 0:
			result["playerHandicap"] = _typeOrNone(gc.getHandicapInfo, gc.getPlayer(game.getActivePlayer()).getHandicapType())
	return result


_HELP["player"] = "One player's empire summary. args: player (default: the active player)."


def cmd_player(args):
	return _playerFull(_player(args))


_HELP["players"] = "Every player ever alive, as in 'player'. With fog on, the active team's players so, and other teams' players only once met, with their ID, name, civilization, team, whether alive and state religion, as the scoreboard shows them, plus civics for living major civilizations as in Foreign Diplomacy."


def cmd_players(args):
	# <!-- custom: Under play, 'players' gave every civilization's full summary, unmet ones included (Codex's review, round 32).
	# With fog on, a player we have not met is not listed, and one we have is given as the scoreboard shows it. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iTeam = _fogTeam(args)
	result = []
	for i in range(gc.getMAX_PLAYERS()):
		player = gc.getPlayer(i)
		if not player.isEverAlive():
			continue
		if iTeam < 0 or player.getTeam() == iTeam:
			result.append(_playerFull(player))
		elif gc.getTeam(iTeam).isHasMet(player.getTeam()):
			entry = _who(i)
			entry["team"] = player.getTeam()
			entry["alive"] = bool(player.isAlive())
			# <!-- custom: The scoreboard shows a met rival's state religion, which a conversion popup at turn 52 of the 2026-11-19 validation run needed: converting pleases rivals of the same faith. (Claude code Opus 5.5) -->
			entry["stateReligion"] = _typeOrNone(gc.getReligionInfo, player.getStateReligion())
			# <!-- custom: Match the Foreign Diplomacy Advisor Info tab, which shows civics for living, met major civilizations.
			# The 2026-11-22 tab audit found no command giving them under fog. See KI#1110. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if player.isAlive() and not player.isBarbarian() and not player.isMinorCiv():
				entry["civics"] = [_typeOrNone(gc.getCivicInfo, player.getCivics(iOption)) for iOption in range(gc.getNumCivicOptionInfos())]
			result.append(entry)
	return result


_HELP["hover"] = "The hover text a player reads for units, as plain text: without unit, each of the player's units in one line, as the plot hover lists them; with unit, that unit's full hover, as the plot list shows it. Under fog, another player's unit only while the active team sees it. args: unit, player."


def cmd_hover(args):
	# <!-- custom: Checking the unit-state hover text (2026-11-15) took a 'py' call to CyGameTextMgr().getSpecificUnitHelp; any later change to that text, or a question about what a player sees, asks it again. (Claude code Opus 5.5) -->
	iTeam = _fogTeam(args)
	if args.get("unit") is None:
		player = _player(args)
		# <!-- custom: The list too keeps to what the team sees under fog: the first version filtered only one unit, so 'hover player=<rival>' listed the rival's every unit (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		result = []
		for unit in _units(player):
			if iTeam >= 0 and unit.getTeam() != iTeam and (not unit.plot().isVisible(iTeam, False) or unit.isInvisible(iTeam, False)):
				continue
			result.append({"id": unit.getID(), "text": _plainText(CyGameTextMgr().getSpecificUnitHelp(unit, True, False))})
		return result
	unit = _unit(args)
	if iTeam >= 0 and unit.getTeam() != iTeam and (not unit.plot().isVisible(iTeam, False) or unit.isInvisible(iTeam, False)):
		raise ValueError("unit %d is not in sight; fog is on" % unit.getID())
	return {"id": unit.getID(), "text": _plainText(CyGameTextMgr().getSpecificUnitHelp(unit, False, False))}


def _dotMapCities(iPlayer):
	# <!-- custom: The dot map's cities for a player, as BUG's Strategy Overlay holds them (CvStrategyOverlay.DotMapLayer); an empty list outside the game or before the overlay starts. (Claude code Opus 5.5) -->
	try:
		import CvStrategyOverlay
		dotMap = CvStrategyOverlay.g_DotMap
	except Exception:
		return []
	if dotMap is None:
		return []
	return [{"x": city.point[0], "y": city.point[1], "color": gc.getColorInfo(city.color).getType(), "layer": city.layer} for city in dotMap.iterCities(iPlayer)]


# <!-- custom: Colours a contrast mark is chosen from, the plain ones BtS's colour table has. (Claude code Opus 5.5) -->
MARK_CONTRAST_COLORS = ("COLOR_BLACK", "COLOR_WHITE", "COLOR_RED", "COLOR_YELLOW", "COLOR_BLUE", "COLOR_GREEN", "COLOR_CYAN", "COLOR_MAGENTA")


def _contrastColor(player):
	# <!-- custom: The candidate farthest in RGB from both of the player's colours (primary and secondary, from its PlayerColorInfo). (Claude code Opus 5.5) -->
	colorInfo = gc.getPlayerColorInfo(player.getPlayerColor())
	ours = []
	for iColor in (colorInfo.getColorTypePrimary(), colorInfo.getColorTypeSecondary()):
		rgb = gc.getColorInfo(iColor).getColor()
		ours.append((rgb.r, rgb.g, rgb.b))
	best = None
	for szColor in MARK_CONTRAST_COLORS:
		iColor = _findOptionalInfoType(szColor)
		if iColor < 0:
			continue
		rgb = gc.getColorInfo(iColor).getColor()
		fDistance = min([(rgb.r - r) ** 2 + (rgb.g - g) ** 2 + (rgb.b - b) ** 2 for (r, g, b) in ours])
		if best is None or fDistance > best[0]:
			best = (fDistance, szColor)
	if best is None:
		raise ValueError("none of %s is in the colour table" % ", ".join(MARK_CONTRAST_COLORS))
	return best[1]


_HELP["fog"] = "Without args: whether fog is on. With on=1 or 0: switch it. With fog on, 'plots', 'plot', 'units', 'unit', 'cities' and 'city' give only what the active player's team knows or sees, as a person at the window would; off (the default) gives everything, for debugging. 'players' lists other teams' players once met; most read commands follow the same rules, but 'py' is not limited. args: on."


# <!-- custom: Each command's role, the user's idea (2026-11-14): play is what a player sees and does in a normal game; omniscient sees past the fog, for debugging; create changes the game beyond play, as the WorldBuilder or 'py' can; meta runs the session. A session set to 'role set=play' refuses the rest, so a playthrough stays fair by construction, "same rules as the game".
# Commands not listed are play; some depend on their arguments, see _commandRole. (Claude code Opus 5.5) -->
# <!-- custom: The user's next idea the same day: tell facts from judgments. play commands state what the game shows a player, the same for every player who can see it, and rarely change; advice weighs facts into a recommendation by a heuristic of ours, which may be wrong and gets tuned as we learn, such as 'advise about=threats'.
# So advice is a role of its own: the session role 'play' gets facts only, which shows what an agent works out by itself, and 'assist' adds advice, so the log shows which advice an agent asked for. 'sites' stays play, as the window circles those sites for any player with a Settler selected; the city AI's builds in 'workers' are advice, as no screen shows them. (Claude code Opus 5.5) -->
# <!-- custom: settings, for 'option', changes the player's own Civ4 and BUG settings, which outlive the game and may be shared with other clients, so only the all role allows it; reading them ('options') is play (Codex's advice, 2026-11-28).
# 'uioption' too, as it calls BUG's setter through the screen: left play, it let the play role change what 'option' refused (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
_COMMAND_ROLES = {"py": "create", "autoplay": "meta", "save": "meta", "menu": "meta", "profile": "meta", "batch": "meta", "ping": "meta", "help": "meta", "role": "meta", "advise": "advice", "uiprobe": "omniscient", "meet": "create", "uisplash": "create", "option": "settings", "uioption": "settings"}
_ROLE_ALLOWED = {"play": ("play", "meta"), "assist": ("play", "meta", "advice"), "all": ("play", "meta", "advice", "omniscient", "create", "settings")}
# <!-- custom: Controls that leave play, checked by value: the play role compared the control's name as typed, so its number passed (Codex's review, round 32). Loading a save is meta, as 'menu path=' is. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
_CONTROL_ROLES = (("CONTROL_WORLD_BUILDER", "create"), ("CONTROL_ADMIN_DETAILS", "omniscient"), ("CONTROL_LOAD_GAME", "meta"), ("CONTROL_QUICK_LOAD", "meta"))


def _adviceAllowed():
	# <!-- custom: For commands that are mostly facts with a judgment among them, such as 'workers' with the city AI's builds: the judgment is left out when the session's role does not allow advice. (Claude code Opus 5.5) -->
	szRole = _state.get("role")
	return not szRole or "advice" in _ROLE_ALLOWED[szRole]


# <!-- custom: The screens a player opens from the window, by a short name after SAS's titles (BtS's single Foreign Advisor is SAS's Foreign Trade and Foreign Diplomacy Advisors, as the user pointed out), with the CvScreensInterface function their button calls (pediaShow for the Sevopedia, which reopens the last page); under the play role, 'uiopen' passes the same check as 'screen'. (Claude code Opus 5.5) -->
# <!-- custom: The third column is the control each short name's key sends (CvGame::doControl in CvGameInterface.cpp), which 'uiopen' prefers to the show function; None where there is none or where it is not used: CONTROL_CIVICS_SCREEN first kills every waiting change-civic popup (advc.004x), so opening the Policy Advisor by it could remove a popup before a check saw it (Codex's review); its show function draws it fully. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
# <!-- custom: Moved here from SASPilotUI.py with its controls, which were a second table, on 2026-11-28, so _PLAY_SCREENS below is derived from it rather than a third list of the same show functions. See KI#1110.2. (Claude code Opus 5.5) -->
_OPENERS = (
	("tech", "showTechChooser", "CONTROL_TECH_CHOOSER"),
	("policy", "showPolicyAdvisorScreen", None),
	("religion", "showReligionScreen", None),
	("corporation", "showCorporationScreen", None),
	("foreigntrade", "showForeignAdvisorScreen", "CONTROL_FOREIGN_SCREEN"),
	("foreigndiplomacy", "showForeignDiplomacyAdvisor", "CONTROL_FOREIGN_DIPLOMACY_SCREEN"),
	("domestic", "showDomesticAdvisor", "CONTROL_DOMESTIC_SCREEN"),
	("military", "showMilitaryAdvisor", "CONTROL_MILITARY_SCREEN"),
	("espionage", "showEspionageAdvisor", "CONTROL_ESPIONAGE_SCREEN"),
	("info", "showInfoScreen", "CONTROL_INFO"),
	("world", "showWorldAdvisorScreen", "CONTROL_WORLD_ADVISOR_SCREEN"),
	("victory", "showVictoryScreen", "CONTROL_VICTORY_SCREEN"),
	("halloffame", "showHallOfFame", "CONTROL_HALL_OF_FAME"),
	("pedia", "pediaShow", "CONTROL_CIVILOPEDIA"),
)


# <!-- custom: showTopCivs left the list on 2026-11-19: a player has no button for the Greatest Civilizations screen, which comes only on its schedule, so calling it under play gave a fresh ranking of unmet civs at will, and each call uses a draw of the synchronized random number; under all it stays, for tests. (Claude code Opus 5.5) -->
# <!-- custom: The screens a player opens from the window's buttons, the play role's 'screen' calls, without arguments. Round 32 had any show*/pedia* name pass, but showReplay forwards its args[0] to CyGame.saveReplay, so args=[9999,0,0,0,0] reached GET_PLAYER(9999) in CvGame::saveReplay (Codex's review, round 33). A list, and no args: the advisors take none from a player, and 'pedia' gives Sevopedia text without the pedia jumps' indices. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
_PLAY_SCREENS = tuple([playOpener[1] for playOpener in _OPENERS]) + ("pediaMain", "pediaBack", "pediaForward")


def _screenRole(szName, args):
	# <!-- custom: 'screen' calls any CvScreensInterface function, and under play it could open the WorldBuilder or call WorldBuilderRevealAllCB (Codex's review, round 32). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if szName.find("Debug") >= 0:
		return "omniscient"
	if szName in _PLAY_SCREENS and args.get("args") is None:
		return "play"
	# <!-- custom: The Foreign Advisor's tab number is a click a player makes, as WIDGET_FOREIGN_ADVISOR does; the user asked at turn 127 of the turn-0 game (2026-11-14) to open the Glance tab, which play refused. (Claude code Opus 5.5) -->
	tabArgs = args.get("args")
	if szName == "showForeignAdvisorScreen" and isinstance(tabArgs, list) and len(tabArgs) == 1 and isinstance(tabArgs[0], int):
		return "play"
	return "create"


def _commandRole(name, args):
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if name == "fog" and args.get("on") is not None and not args.get("on"):
		return "omniscient"
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if name == "control" and args.get("control") is not None:
		iControl = int(_enum(ControlTypes, args["control"]))
		for (szControl, szRole) in _CONTROL_ROLES:
			if iControl == int(getattr(ControlTypes, szControl)):
				return szRole
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if name == "screen" and args.get("name") is not None:
		return _screenRole(str(args["name"]), args)
	# <!-- custom: Reading the font sizes is available in play; their session preview is a layout test. (GPT-6.2-Sol) -->
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if name == "uifont" and set(args).difference(("player", "fog")):
		return "create"
	# <!-- custom: A recorded widget is what the window shows a player, but widgettype, data1, data2 or option can send any widget action with any data, which no click can. (Claude code Opus 5.5) -->
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if name == "uipress" and [szKey for szKey in ("widgettype", "data1", "data2", "option") if args.get(szKey) is not None]:
		return "create"
	if args.get("fog") is not None and not args.get("fog"):
		return "omniscient"
	return _COMMAND_ROLES.get(name, "play")


# <!-- custom: Reads whose other-team results are already limited to what the active team sees, so the play role lets player= name another team for them. (Claude code Opus 5.5) -->
_FOG_FILTERED_PLAYER_READS = ("units",)


def _checkRole(name, args):
	# <!-- custom: Under a play role, also refuse player= naming another team, which would give orders or reads for a rival, and fog=0 on a single request. Batch and profile check each command they run. (Claude code Opus 5.5) -->
	szRole = _state.get("role")
	if not szRole:
		return
	szNeeds = _commandRole(name, args)
	if szNeeds not in _ROLE_ALLOWED[szRole]:
		# <!-- custom: Name the session roles that allow it: the message said "'role set=all' lifts it" for 'advise' too, where assist is the role meant, and a locked role cannot be lifted at all. (Claude code Opus 5.5) -->
		allowing = [szName for szName in ("play", "assist", "all") if szNeeds in _ROLE_ALLOWED[szName]]
		szHow = "'role set=%s' allows it" % " or ".join(allowing)
		if _state.get("roleLocked"):
			szHow = "the role is locked for this client; a client started with --role %s allows it" % " or ".join(allowing)
		raise ValueError("'%s' has the %s role, which the session's %s role does not allow; %s" % (name, szNeeds, szRole, szHow))
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox uses stable role keys. (GPT-6.2-Sol) -->
	if szRole != "all" and args.get("player") is not None:
		# <!-- custom: 'units' filters other teams' units by fog in C++ (getSASPilotUnitsJson), as the map shows them, and the play role keeps fog on, so it may name another team or all. Playing the turn-323 border war (2026-11-28), 'units player=14' was refused, leaving no way to list the enemy units in sight, and 'units player=all' failed on int("all"). (Claude code Opus 5.5) -->
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (Claude code Opus 5.5) -->
		if name in _FOG_FILTERED_PLAYER_READS:
			# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts player=all, as 'units' documents. (Claude code Opus 5.5) -->
			if args["player"] != "all":
				_checkedPlayerId(args["player"])
			return
		# <!-- custom: Through _checkedPlayerId, as player=-2 reached gc.getPlayer unchecked here, an out-of-bounds read in a Release DLL (Codex's review, P1). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		iPlayer = _checkedPlayerId(args["player"])
		if gc.getPlayer(iPlayer).getTeam() != gc.getPlayer(_activePlayerId()).getTeam():
			raise ValueError("player %d is another team, which the play role does not allow" % iPlayer)


_HELP["role"] = "The session's role: play allows what a player sees and does, facts only (fog stays on; 'py', the WorldBuilder, fog=0, other teams' player= and 'advise' are refused); assist is play plus advice ('advise', and the city AI's builds in 'workers'); all allows everything, the default. With lock=1 the role holds until Civ4 closes, as 'SASPilotClient.py start --role' sets it. Without set, the role and each command's role: play (facts), advice, omniscient, create or meta. args: set, lock."


def cmd_role(args):
	if args.get("set") is not None:
		if args["set"] not in _ROLE_ALLOWED:
			raise ValueError("role is play, assist or all, not %s" % args["set"])
		# <!-- custom: 'role set=all' from the same mailbox lifted a 'start --role play' (Codex's review, round 32), so a launch role is locked: a fair playthrough should not be one command away from the WorldBuilder. The lock lives in the bridge's state, which lasts until Civ4 closes. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		if _state.get("roleLocked") and args["set"] != (_state.get("role") or "all"):
			raise ValueError("the role %s is locked for this client, as 'start --role' set it; start a new client for another role" % (_state.get("role") or "all"))
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
		if args["set"] == "all":
			_state["role"] = None
		else:
			_state["role"] = args["set"]
			_state["fog"] = True
		if args.get("lock"):
			_state["roleLocked"] = True
	roles = {}
	for name in _HELP.keys():
		roles[name] = _COMMAND_ROLES.get(name, "play")
	return {"role": _state.get("role") or "all", "locked": bool(_state.get("roleLocked")), "commands": roles, "byArguments": "fog on=0 and fog=0 are omniscient; control CONTROL_WORLD_BUILDER is create, CONTROL_ADMIN_DETAILS omniscient, CONTROL_LOAD_GAME and CONTROL_QUICK_LOAD meta; screen is play for the advisors and Sevopedia navigation (_PLAY_SCREENS) without args, omniscient for Debug ones, else create; workers leaves out the city AI's builds unless advice is allowed; players under fog gives other teams' players only once met, briefly; uipress with widgettype, data1, data2 or option is create"}


def cmd_fog(args):
	# <!-- custom: SASPilot began with full information only, as a debugging tool; the user then asked for play as a person would, "manage the fog" included (2026-11-13).
	# A switch rather than a second set of commands, so the same orders and reads serve both uses. (Claude code Fable 5.2) -->
	if args.get("on") is not None:
		_state["fog"] = bool(args["on"])
	return {"fog": bool(_state.get("fog", False))}


# <!-- custom: F6 and Sevopedia draw these relationships from loaded infos.
# Index the rules lazily in this module so polling and ordinary gameplay pay nothing, and a SASPilot hot reload rebuilds the index on demand.
# Research progress and diplomacy come from the current game on each request. (GPT-6.1-Sol) -->
_GRAPH_CACHE = {}


def _infoTypes(getter, indices):
	return sorted(set([getter(i).getType() for i in indices if i >= 0]))


def _prerequisites(info, allCount, anyCount):
	return {
		"all": _infoTypes(gc.getTechInfo, [info.getPrereqAndTechs(i) for i in range(allCount)]),
		"any": _infoTypes(gc.getTechInfo, [info.getPrereqOrTechs(i) for i in range(anyCount)]),
	}


def _promotionNodes():
	if "promotions" not in _GRAPH_CACHE:
		rows = []
		for i in range(gc.getNumPromotionInfos()):
			info = gc.getPromotionInfo(i)
			rows.append({"type": info.getType(), "name": info.getDescription(),
				"requires": {"all": _infoTypes(gc.getPromotionInfo, [info.getPrereqPromotion()]),
					"any": _infoTypes(gc.getPromotionInfo, [info.getPrereqOrPromotion1(), info.getPrereqOrPromotion2(), info.getPrereqOrPromotion3()])},
				"tech": _typeOrNone(gc.getTechInfo, info.getTechPrereq()),
				"stateReligion": _typeOrNone(gc.getReligionInfo, info.getStateReligionPrereq()),
				"requiresLeader": bool(info.isLeader()),
				"unitCombats": _infoTypes(gc.getUnitCombatInfo, [j for j in range(gc.getNumUnitCombatInfos()) if info.getUnitCombat(j)])})
		_GRAPH_CACHE["promotions"] = rows
	return _GRAPH_CACHE["promotions"]


def _assetRequirements(info, kind):
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if kind == "unit":
		allCount = gc.getNUM_UNIT_AND_TECH_PREREQS()
		bonusCount = gc.getNUM_UNIT_PREREQ_OR_BONUSES()
	else:
		allCount = gc.getNUM_BUILDING_AND_TECH_PREREQS()
		bonusCount = gc.getNUM_BUILDING_PREREQ_OR_BONUSES()
	return {"techAll": _infoTypes(gc.getTechInfo, [info.getPrereqAndTech()] + [info.getPrereqAndTechs(i) for i in range(allCount)]),
		"bonusAll": _infoTypes(gc.getBonusInfo, [info.getPrereqAndBonus()]),
		"bonusAny": _infoTypes(gc.getBonusInfo, [info.getPrereqOrBonuses(i) for i in range(bonusCount)]),
		"cityReligion": _typeOrNone(gc.getReligionInfo, info.getPrereqReligion()),
		"stateReligion": _typeOrNone(gc.getReligionInfo, info.getStateReligion())}


def _upgradeNodes(iCiv):
	key = ("upgrades", iCiv)
	if key not in _GRAPH_CACHE:
		civ = gc.getCivilizationInfo(iCiv)
		units = [civ.getCivilizationUnits(i) for i in range(gc.getNumUnitClassInfos())]
		rows = []
		for i in units:
			if i < 0:
				continue
			info = gc.getUnitInfo(i)
			requires = _assetRequirements(info, "unit")
			requires["building"] = _typeOrNone(gc.getBuildingInfo, info.getPrereqBuilding())
			requires["corporation"] = _typeOrNone(gc.getCorporationInfo, info.getPrereqCorporation())
			rows.append({"type": info.getType(), "name": info.getDescription(),
				"class": gc.getUnitClassInfo(info.getUnitClassType()).getType(), "requires": requires,
				"upgradesTo": _infoTypes(gc.getUnitInfo, [units[j] for j in range(len(units)) if info.getUpgradeUnitClass(j)])})
		_GRAPH_CACHE[key] = rows
	return _GRAPH_CACHE[key]


_HELP["graph"] = "Read a graph as structured JSON. tech: prerequisite groups, F6 grid and effects for the selected civilization. promotions: prerequisite groups, tech and eligible unit combat classes. upgrades: direct unit upgrade links for the selected civilization. relations: current F3 relationships by player ID. history: completed-turn series from the Info graphs, metric defaults to score. Use type to look up a single rules node. args: kind (tech, promotions, upgrades, relations or history), type, metric, start, end, player."


def cmd_graph(args):
	kind = args.get("kind")
	szType = args.get("type")
	result = {"kind": kind}
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if kind == "history":
		if szType is not None:
			raise ValueError("the history graph takes metric instead of type")
		# <!-- custom: The history graph's series come from SASPilotStandings.py since the 2026-11-28 split, as the tech kind's from SASPilotTechs.py. (Claude code Opus 5.5) -->
		return _sibling(_STANDINGS_NAME)._historyGraph(args, result)
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if kind == "relations":
		if szType is not None:
			raise ValueError("the relations graph takes no type filter")
		query = dict(args)
		del query["kind"]
		query["graph"] = True
		result = _command("relations")(query)
		result["kind"] = kind
		return result
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if kind == "promotions":
		nodes = _promotionNodes()
	elif kind in ("tech", "upgrades"):
		iCiv = _player(args).getCivilizationType()
		result["civilization"] = gc.getCivilizationInfo(iCiv).getType()
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
		if kind == "upgrades":
			nodes = _upgradeNodes(iCiv)
		else:
			# <!-- custom: The tech graph's nodes come from SASPilotTechs.py since the 2026-11-28 split; this command keeps the arguments and the type filter common to every kind. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			nodes = _sibling(_TECHS_NAME).techGraphNodes(iCiv)
	else:
		raise ValueError("graph kind must be tech, promotions, upgrades, relations or history")
	if szType is not None:
		nodes = [node for node in nodes if node["type"] == szType]
		if not nodes:
			raise ValueError("%s is not in the %s graph" % (szType, kind))
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
		if kind == "upgrades":
			result["upgradesFrom"] = [node["type"] for node in _upgradeNodes(iCiv) if szType in node["upgradesTo"]]
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
		if kind == "promotions":
			result["requiredBy"] = [{"type": node["type"], "group": group} for node in _promotionNodes()
				for group in ("all", "any") if szType in node["requires"][group]]
	result["nodes"] = nodes
	return result


def _techPathLength(team, iTech, memo):
	# <!-- custom: CvPlayer::findPathLength in Python, its total research cost to a tech, used only to pick among OR prerequisites as pushResearch does.
	# It counts a prerequisite shared by two branches twice (its k146 note), as the engine does, so the choice matches; unlike the engine it does not count queued techs as known, since 'research' clears the queue before pushing. (Claude code Opus 5.5) -->
	if team.isHasTech(iTech):
		return 0
	if iTech not in memo:
		info = gc.getTechInfo(iTech)
		iLength = team.getResearchCost(iTech)
		for i in range(gc.getNUM_AND_TECH_PREREQS()):
			if info.getPrereqAndTechs(i) >= 0:
				iLength += _techPathLength(team, info.getPrereqAndTechs(i), memo)
		lengths = [_techPathLength(team, info.getPrereqOrTechs(i), memo) for i in range(gc.getNUM_OR_TECH_PREREQS()) if info.getPrereqOrTechs(i) >= 0]
		if lengths:
			iLength += min(lengths)
		memo[iTech] = iLength
	return memo[iTech]


def _techPathVisit(player, team, iTech, path, seen, memo):
	# <!-- custom: The order 'research tech=...' would queue, mirroring CvPlayer::pushResearch: every AND prerequisite first, then the cheapest path among the OR prerequisites unless one is known (the first wins a tie), then the tech itself. A tech reached by two branches is listed once. (Claude code Opus 5.5) -->
	if team.isHasTech(iTech) or iTech in seen:
		return
	info = gc.getTechInfo(iTech)
	for i in range(gc.getNUM_AND_TECH_PREREQS()):
		if info.getPrereqAndTechs(i) >= 0:
			_techPathVisit(player, team, info.getPrereqAndTechs(i), path, seen, memo)
	options = [info.getPrereqOrTechs(i) for i in range(gc.getNUM_OR_TECH_PREREQS()) if info.getPrereqOrTechs(i) >= 0]
	if options and not [i for i in options if team.isHasTech(i)]:
		iBest = -1
		for i in options:
			if player.canEverResearch(i) and (iBest < 0 or _techPathLength(team, i, memo) < _techPathLength(team, iBest, memo)):
				iBest = i
		if iBest < 0:
			raise ValueError("player %d can never research any OR prerequisite of %s" % (player.getID(), info.getType()))
		_techPathVisit(player, team, iBest, path, seen, memo)
	seen[iTech] = True
	path.append(iTech)


# <!-- custom: Needs a tech's case lists before counting the rest. (Claude code Opus 5.5) -->
MEETS_NEEDS_SHOWN = 3


def _seenBonuses(player):
	# <!-- custom: Each bonus type our team has seen on the map, "ours" when one lies in our borders, else "elsewhere". (Claude code Opus 5.5) -->
	iTeam = player.getTeam()
	kMap = gc.getMap()
	seen = {}
	for i in range(kMap.numPlots()):
		plot = kMap.plotByIndex(i)
		if not plot.isRevealed(iTeam, False):
			continue
		iBonus = plot.getBonusType(iTeam)
		if iBonus < 0:
			continue
		if plot.getOwner() == player.getID():
			seen[iBonus] = "ours"
		elif not seen.has_key(iBonus):
			seen[iBonus] = "elsewhere"
	return seen


def _unitResourceStatus(player, unitInfo, seenBonuses, techInfo=None):
	# <!-- custom: The user at turn 54 of the 2026-11-19 validation run: a military game needs metals or mounts, and none was seen but the Camel; 'research' had called the Chariot and Axeman "stronger" without saying they need a Horse or Copper.
	# The unit's resource requirements from its XML (one AND bonus, any of the OR bonuses), each with our status: have (connected), seen in our borders, seen elsewhere, or unseen. (Claude code Opus 5.5) -->
	parts = []
	iAnd = unitInfo.getPrereqAndBonus()
	if iAnd >= 0:
		parts.append("needs %s (%s)" % (gc.getBonusInfo(iAnd).getType(), _bonusStatus(player, iAnd, seenBonuses, techInfo)))
	ors = [unitInfo.getPrereqOrBonuses(i) for i in range(gc.getNUM_UNIT_PREREQ_OR_BONUSES()) if unitInfo.getPrereqOrBonuses(i) >= 0]
	if ors:
		parts.append("needs one of %s" % ", ".join(["%s (%s)" % (gc.getBonusInfo(i).getType(), _bonusStatus(player, i, seenBonuses, techInfo)) for i in ors]))
	return "; ".join(parts)


def _bonusStatus(player, iBonus, seenBonuses, techInfo=None):
	if player.getNumAvailableBonuses(iBonus) > 0:
		return "have"
	# <!-- custom: A bonus this very tech reveals is unseen until it is known (Bronze Working reveals Copper), so it says so rather than plain unseen. (Claude code Opus 5.5) -->
	iReveal = gc.getBonusInfo(iBonus).getTechReveal()
	if not seenBonuses.has_key(iBonus) and techInfo is not None and iReveal >= 0 and gc.getTechInfo(iReveal).getType() == techInfo.getType():
		return "this tech reveals it"
	if not seenBonuses.has_key(iBonus) and iReveal >= 0 and not gc.getTeam(player.getTeam()).isHasTech(iReveal):
		return "hidden until %s" % gc.getTechInfo(iReveal).getType()
	return seenBonuses.get(iBonus, "unseen")


def _addTechCases(player, args, entries):
	# <!-- custom: The market from 'techs' (the Foreign Advisor's tech tab) and the paths from the tech tree, added to each entry by its "tech" type. (Claude code Opus 5.5) -->
	market = _command("techs")({"player": player.getID(), "fog": args.get("fog")})
	iMet = len(market["weCouldGive"])
	sellers = {}
	holders = {}
	for row in market["wanted"]:
		holders[row["tech"]] = len(row["holders"])
		sellers[row["tech"]] = [holder["name"] for holder in row["holders"] if holder["canTrade"] and holder.get("denial") is None and holder.get("willTalk", True)]
	effects = _sibling(_TECHS_NAME)._techEffects(player.getCivilizationType())
	# <!-- custom: The user, same turn: what units and buildings a tech gives and whether the empire needs them (happiness, health, defense).
	# Needs from our cities now: the smallest happy and health margin, and the strongest land unit any city can train, so a tech's buildings and units are weighed against them. (Claude code Opus 5.5) -->
	cities = _cities(player)
	iHappyMargin = min([city.happyLevel() - city.unhappyLevel(0) for city in cities] or [0])
	iHealthMargin = min([city.goodHealth() - city.badHealth(False) for city in cities] or [0])
	# <!-- custom: The user: weigh happiness against health.
	# The limit with the smaller margin stops growth first, so its need is marked "binds first"; each city's margins are returned as 'limits'. (Claude code Opus 5.5) -->
	szBinding = (iHappyMargin <= iHealthMargin and "happiness") or "health"
	limits = {"bindsFirst": szBinding, "cities": [{"city": city.getName(), "happyMargin": city.happyLevel() - city.unhappyLevel(0), "healthMargin": city.goodHealth() - city.badHealth(False), "growsIn": city.getFoodTurnsLeft()} for city in cities]}
	iBestStrength = 0
	for i in range(gc.getNumUnitInfos()):
		unitInfo = gc.getUnitInfo(i)
		if unitInfo.getDomainType() == DomainTypes.DOMAIN_LAND and [1 for city in cities if city.canTrain(i, False, False)]:
			iBestStrength = max(iBestStrength, unitInfo.getCombat())
	seenBonuses = _seenBonuses(player)
	civ = gc.getCivilizationInfo(player.getCivilizationType())
	for entry in entries:
		szTech = entry["tech"]
		info = gc.getTechInfo(_typedIndex(szTech, "TECH_", gc.getNumTechInfos(), gc.getTechInfo))
		entry["buyFrom"] = sellers.get(szTech, [])
		entry["metHolding"] = holders.get(szTech, 0)
		entry["sellTo"] = (info.isTrade() and iMet - holders.get(szTech, 0)) or 0
		entry["xmlTradeable"] = bool(info.isTrade())
		entry["leadsTo"] = [effect["target"] for effect in effects[szTech] if effect["effect"] == "leadsTo"]
		# <!-- custom: sas-ci-string-compare-exemption: The technology report uses a stable prerequisite kind. (GPT-6.2-Sol) -->
		unlocks = [effect["target"] for effect in effects[szTech] if effect["effect"] == "prerequisite"]
		entry["unlocks"] = unlocks
		needs = []
		for szTarget in unlocks:
			iType = _findOptionalInfoType(szTarget)
			if iType < 0:
				continue
			# <!-- custom: At turn 77 of the 2026-11-19 validation run Code of Laws read as meeting happiness through the Palace, which we already had (one per civ), while Polytheism read as nothing though it unlocks Temples, a special-building class whose buildings give happiness under a state religion.
			# So a maxed-out building class is skipped, and a special building stands for our civ's buildings of that class. (Claude code Opus 5.5) -->
			targets = []
			if szTarget.startswith("BUILDING_"):
				targets = [iType]
			elif szTarget.startswith("SPECIALBUILDING_"):
				targets = [i for i in range(gc.getNumBuildingInfos()) if gc.getBuildingInfo(i).getSpecialBuildingType() == iType and civ.getCivilizationBuildings(gc.getBuildingInfo(i).getBuildingClassType()) == i]
			for iBuilding in targets:
				building = gc.getBuildingInfo(iBuilding)
				szTarget = building.getType()
				if player.isBuildingClassMaxedOut(building.getBuildingClassType(), 0) or building.isCapital():
					continue
				# <!-- custom: A building that needs a religion counts only for our state religion or one already in our cities; the first version listed every faith's Temple. (Claude code Opus 5.5) -->
				iNeedReligion = building.getPrereqReligion()
				if iNeedReligion >= 0 and iNeedReligion != player.getStateReligion() and not [1 for city in cities if city.isHasReligion(iNeedReligion)]:
					continue
				iHappy = building.getHappiness() + (building.getStateReligionHappiness() > 0 and player.getStateReligion() >= 0 and building.getStateReligionHappiness() or 0)
				if building.getPrereqReligion() >= 0 and building.getPrereqReligion() != player.getStateReligion():
					iHappy = building.getHappiness()
				if iHappy > 0 and iHappyMargin <= 1:
					# <!-- custom: sas-ci-string-compare-exemption: The city audit uses stable happiness and health result keys. (GPT-6.2-Sol) -->
					needs.append("happiness (%s +%d; smallest happy margin %d%s)" % (szTarget, iHappy, iHappyMargin, (szBinding == "happiness" and ", binds first") or ""))
				if building.getHealth() > 0 and iHealthMargin <= 1:
					# <!-- custom: sas-ci-string-compare-exemption: The city audit uses stable happiness and health result keys. (GPT-6.2-Sol) -->
					needs.append("health (%s +%d; smallest health margin %d%s)" % (szTarget, building.getHealth(), iHealthMargin, (szBinding == "health" and ", binds first") or ""))
			if szTarget.startswith("UNIT_"):
				unitInfo = gc.getUnitInfo(iType)
				if unitInfo.getDomainType() == DomainTypes.DOMAIN_LAND and unitInfo.getCombat() > iBestStrength:
					szNeed = "stronger land unit (%s strength %d; best we train %d)" % (szTarget, unitInfo.getCombat(), iBestStrength)
					szResources = _unitResourceStatus(player, unitInfo, seenBonuses, info)
					if szResources:
						szNeed = "%s, %s" % (szNeed[:-1], szResources + ")")
					needs.append(szNeed)
		# <!-- custom: Mounted Combat listed eight stronger units, one line each; the first MEETS_NEEDS_SHOWN keep a case readable, with the count of the rest. (Claude code Opus 5.5) -->
		if len(needs) > MEETS_NEEDS_SHOWN:
			needs = needs[:MEETS_NEEDS_SHOWN] + ["and %d more" % (len(needs) - MEETS_NEEDS_SHOWN)]
		entry["meetsNeeds"] = needs
	return limits


# <!-- custom: Order commands (Claude code Opus 5.5) -->


# <!-- custom: Missions that take no data, which can be queued behind others with data -1. (Claude code Opus 5.5) -->


_HELP["settle"] = "Give every idle group the first of MISSION_FORTIFY, MISSION_SLEEP or MISSION_SKIP it can start, as a player would before ending the turn: 'todo's idleUnits, once per group. MISSION_SKIP lasts one turn, so those units come back. args: player."


def cmd_settle(args):
	# <!-- custom: Written as a shell loop over 'todo' twice at turns 271-276 of the modern baseline (2026-11-14), the second time for 20 Musketmen upgraded to Riflemen, which come out awake as in the window.
	# The first loop gave each unit Fortify, else Sleep, else Skip, and Skip overrode a group-mate's Fortify, which already covered the unit but made its own Fortify fail; so order once per group, and only groups still awake. (Claude code Opus 5.5) -->
	player = gc.getPlayer(_playerId(args))
	seen = {}
	result = []
	for unit in _units(player):
		group = unit.getGroup()
		if seen.has_key(group.getID()) or not group.readyToMove(False) or group.getLengthMissionQueue() != 0 or group.isAutomated():
			continue
		seen[group.getID()] = True
		szGiven = None
		for szMission in ("MISSION_FORTIFY", "MISSION_SLEEP", "MISSION_SKIP"):
			eMission = getattr(MissionTypes, szMission)
			if group.canStartMission(eMission, -1, -1, unit.plot(), False):
				group.pushMission(eMission, -1, -1, 0, False, True, MissionAITypes.NO_MISSIONAI, None, None)
				szGiven = szMission
				break
		result.append({"unit": unit.getID(), "type": gc.getUnitInfo(unit.getUnitType()).getType(), "groupSize": group.getNumUnits(), "mission": szGiven})
	return {"groups": result}


def _launchedSpaceships(args, iTeam, iOnlyVictory=-1):
	# <!-- custom: Playing the ASOKA save from turn 323 (2026-11-28), Suleiman won the Space Race the next turn with nothing in 'turn', 'todo' or 'victory' saying his ship was on its way: the game tells every civ once, "Suleiman has launched a spaceship!", a message gone a turn later, and the window's countdown (the HUD and the Victory screen) shows only our own team's ship.
	# So each team we have met whose ship flies: the launch is announced to all.
	# Its arrival in turns only for our own ship or without fog, as the announcement gives no delay and the Victory screen's best-per-part rows need not be the launching team's build (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	team = gc.getTeam(iTeam)
	iFogTeam = _fogTeam(args)
	rows = []
	for iVictory in range(gc.getNumVictoryInfos()):
		if iOnlyVictory >= 0 and iVictory != iOnlyVictory:
			continue
		for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
			loopTeam = gc.getTeam(iLoopTeam)
			if not loopTeam.isAlive() or (iLoopTeam != iTeam and not team.isHasMet(iLoopTeam)):
				continue
			iCountdown = loopTeam.getVictoryCountdown(iVictory)
			if iCountdown >= 0:
				row = {"team": loopTeam.getName(), "teamId": iLoopTeam, "ours": iLoopTeam == iTeam, "victory": gc.getVictoryInfo(iVictory).getType()}
				if iFogTeam < 0 or iLoopTeam == iFogTeam:
					row["arrivesInTurns"] = iCountdown
				rows.append(row)
	return rows


def _openScreens():
	# <!-- custom: Screens left open in the window: the user saw the Foreign Advisor that a 'control control=42' test had opened (42 is CONTROL_FOREIGN_SCREEN), with nothing in the replies saying so (2026-11-14). An open screen covers the map for a person watching and can keep the diplomacy screen from opening, as a tech splash did at turn 97 of the fog-on playthrough.
	# Each Python screen object in CvScreensInterface with a getScreen method is asked whether its screen is up; the main interface is always up, so it is left out. Only the screens' state, which the window shows anyone. (Claude code Opus 5.5) -->
	import CvScreensInterface
	result = []
	for szName in dir(CvScreensInterface):
		if szName == "mainInterface":
			continue
		screenObject = getattr(CvScreensInterface, szName, None)
		getScreen = getattr(screenObject, "getScreen", None)
		if not callable(getScreen):
			continue
		try:
			if getScreen().isActive():
				result.append(szName)
		except Exception:
			continue
	# <!-- custom: The Greatest Civilizations screen (CvTopCivs) has no getScreen method, so the loop above missed it: at turn 82 of the islands replay (2026-11-15) the user saw it up while 'todo' reported nothing.
	# Its screen object exists once shown. (Claude code Opus 5.5) -->
	# <!-- custom: Asked of the screen by its ID: CvEventManager shows it through its own throwaway instance, so CvScreensInterface.topCivs never had it up, and 'todo' missed the screen again at turn 82 of the 2026-11-19 validation run. (Claude code Opus 5.5) -->
	import CvScreenEnums
	if CyGInterfaceScreen("CvTopCivs", CvScreenEnums.TOP_CIVS).isActive():
		result.append("topCivs")
	if CyInterface().isCityScreenUp():
		result.append("cityScreen")
	return result


_HELP["closescreens"] = "Close the screens left open in the window, as Esc or their Exit button does: every advisor or other Python screen 'todo' lists in openScreens, and the city screen; or only one with name (as openScreens names it, or cityScreen). Returns what was closed. args: name."


def cmd_closescreens(args):
	# <!-- custom: SASPilot could open an advisor ('control', 'screen') but not close it: the Foreign Advisor from a test (2026-11-14) took an Esc sent to the window.
	# hideScreen is what an advisor's Exit button calls; the city screen closes by clearing the selected cities, as noted in 'todo'. (Claude code Opus 5.5) -->
	import CvScreensInterface
	szOnly = args.get("name")
	closed = []
	for szName in _openScreens():
		if szOnly is not None and szName != szOnly:
			continue
		if szName == "cityScreen":
			CyInterface().clearSelectedCities()
		# <!-- custom: The Greatest Civilizations screen has no getScreen; its screen object is closed directly, as its Exit button does (islands replay, 2026-11-15). (Claude code Opus 5.5) -->
		elif szName == "topCivs":
			# <!-- custom: CvScreenEnums for the screen's ID, TOP_CIVS: closed by its ID, as CvEventManager shows it through its own instance that CvScreensInterface.topCivs is not (2026-11-19 validation run). (Claude code Opus 5.5) -->
			import CvScreenEnums
			CyGInterfaceScreen("CvTopCivs", CvScreenEnums.TOP_CIVS).hideScreen()
		else:
			getattr(CvScreensInterface, szName).getScreen().hideScreen()
		closed.append(szName)
	if szOnly is not None and not closed:
		raise ValueError("no open screen named %s; 'todo' lists the open ones" % szOnly)
	return {"closed": closed}


def _coastLaneRows(player):
	# <!-- custom: The rows of the coast lanes to the east and west neighbours on SAS_Large_Facing_Islands with "E-W Coast Bands": _apply_horizontal_coast_lanes lays them along each island row's centre row, plus or minus one, widest near the islands.
	# Our island's centre row is taken from the revealed land of our landmass.
	# At turn 71 of the islands replay (2026-11-15) the boats drifted north along the map's edge, where nothing lies, while the lanes to every rival of our row ran along y 24 to 26; the user pointed it out.
	# Other maps give null. (Claude code Opus 5.5) -->
	szScript = CyMap().getMapScriptName()
	if szScript != "SAS_Large_Facing_Islands":
		return None
	options = _mapOptionsAll(szScript) or []
	if not [o for o in options if o["value"].startswith("E-W Coast Bands")]:
		return None
	land = _revealedLandmass(player)
	if not land:
		return None
	ys = [y for (x, y) in land.keys()]
	iCenter = (min(ys) + max(ys)) / 2
	return [iCenter - 1, iCenter, iCenter + 1]


def _mapOptionsAll(szScript):
	# <!-- custom: Every custom option of the map script with the value this game uses, defaults included: getNonDefaultCustomMapOptionDesc, as the Settings tab, lists only changed ones, so a SAS_Large_Facing_Islands game on its recommended "E-W Coast Bands" and "N-S Ocean Bands" listed none, and the agent took the east-west coast lanes for ocean (islands replay, 2026-11-15; the user's correction).
	# Map scripts take their arguments as one list. (Claude code Opus 5.5) -->
	try:
		module = __import__(szScript)
		result = []
		for i in range(module.getNumCustomMapOptions()):
			iValue = int(CyMap().getCustomMapOption(i))
			result.append({"option": module.getCustomMapOptionName([i]), "value": module.getCustomMapOptionDescAt([i, iValue])})
		return result
	except Exception:
		return None


def _revealedLandmass(player):
	# <!-- custom: Our landmass as the team knows it: revealed land connected to our cities (diagonals connect, as units move), or to our land units before the first city.
	# The game's area IDs come from the true map, so grouping revealed plots by them told whether two explored patches connect through fog (Codex's review, 2026-11-15). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iTeam = player.getTeam()
	starts = [(city.getX(), city.getY()) for city in _cities(player)]
	if not starts:
		starts = [(unit.getX(), unit.getY()) for unit in _units(player) if unit.getDomainType() == DomainTypes.DOMAIN_LAND and not unit.plot().isWater()]
	seen = {}
	todo = list(starts)
	for xy in starts:
		seen[xy] = True
	while todo:
		(x, y) = todo.pop()
		for iDirection in range(DirectionTypes.NUM_DIRECTION_TYPES):
			adjacent = plotDirection(x, y, DirectionTypes(iDirection))
			if adjacent is None or adjacent.isNone() or adjacent.isWater() or not adjacent.isRevealed(iTeam, False):
				continue
			xy = (adjacent.getX(), adjacent.getY())
			if not seen.has_key(xy):
				seen[xy] = True
				todo.append(xy)
	return seen


_HELP["advise"] = "Advice: a heuristic of ours weighing facts into a recommendation, which may be wrong; each reply names its rule and shows the facts it weighed. about=scout: 'scout's steps ranked, most revealed first, then fewest enemies near, then the best defense. about=threats: each animal and barbarian we see within 4 plots of the unit, with its moves, strength against ours, distance, whether it could reach the unit this turn, and the odds if it attacked; 'avoid' where it could reach and would win more often than not, or where our odds of attacking it are under 700 per mille. The advice role: refused on the session role play, allowed on assist and all. args: about, unit, player."


def cmd_advise(args):
	# <!-- custom: The user's facts-versus-advice idea (2026-11-14), with their own example as its first rule: avoid an animal that is faster than you while you are weaker; animals are strong in SAS and give little.
	# A command of its own, so tuning a rule never touches the fact commands that replays compare against. (Claude code Opus 5.5) -->
	szAbout = args.get("about")
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if szAbout == "scout":
		result = _command("scout")(args)
		result["rule"] = "most plots revealed first, then fewest animals and barbarians within two plots, then the best defense"
		result["steps"].sort(lambda a, b: cmp((-a["reveals"], len(a["enemiesNear"]), -a["defense"]), (-b["reveals"], len(b["enemiesNear"]), -b["defense"])))
		return result
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if szAbout == "threats":
		return _adviseThreats(args)
	raise ValueError("advise takes about=scout or about=threats, not %s" % szAbout)


def _adviseThreats(args):
	unit = _unit(args)
	_requireOwnTeamUnderFog(args, gc.getPlayer(unit.getOwner()), "threat advice")
	iTeam = unit.getTeam()
	kMap = gc.getMap()
	threats = []
	for dx in range(-4, 5):
		for dy in range(-4, 5):
			plot = kMap.plot(unit.getX() + dx, unit.getY() + dy)
			if plot.isNone() or not plot.isVisible(iTeam, False):
				continue
			for i in range(plot.getNumUnits()):
				other = plot.getUnit(i)
				# <!-- custom: Units the window would draw, as in 'scout'. (Claude code Opus 5.5) -->
				if not other.isBarbarian() or other.isInvisible(iTeam, False) or other.isCargo() or not other.canFight():
					continue
				iDistance = max(abs(dx), abs(dy))
				iTheirMoves = other.baseMoves()
				# <!-- custom: Odds only for an attack that can happen: the first version gave a Settler beside an animal weWinPerMille, and a Galley reach advice about a land animal from distance and moves alone (Codex's review, round 33).
				# An attack needs an attacker that can attack and both units in one domain. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
				bSameDomain = other.getDomainType() == unit.getDomainType()
				# <!-- custom: And an animal cannot enter owned land (CvUnit::canMoveInto, CvUnit.cpp:2687), so it cannot attack a unit there: a Lion beside a Settler on our land showed couldReach and certain death (Codex's review, round 34). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
				bTheyCanAttack = bSameDomain and other.canAttack() and not (other.isAnimal() and unit.plot().isOwned())
				bWeCanAttack = bSameDomain and unit.canAttack()
				# <!-- custom: Reach by plots, one per move point: terrain costs and roads are left out, so this is the reach on open ground, which is how the rule may be wrong. (Claude code Opus 5.5) -->
				bReach = bTheyCanAttack and iDistance <= iTheirMoves
				# <!-- custom: getCombatOdds(attacker, defender) is the window's hover odds; both ways, as an animal attacks on its own turn.
				# A unit that cannot fight, such as a Settler or Worker, is captured or killed if attacked, so they win for certain. (Claude code Opus 5.5) -->
				iTheyWin = None
				if bTheyCanAttack:
					if unit.canFight():
						iTheyWin = getCombatOdds(other, unit)
					else:
						iTheyWin = 1000
				iWeWin = None
				if bWeCanAttack:
					iWeWin = getCombatOdds(unit, other)
				bAvoid = (bReach and iTheyWin > 500) or (bWeCanAttack and iWeWin < 700)
				threats.append({"x": plot.getX(), "y": plot.getY(), "type": gc.getUnitInfo(other.getUnitType()).getType(), "animal": bool(other.isAnimal()), "distance": iDistance, "theirMoves": iTheirMoves, "ourMoves": unit.baseMoves(), "theirStrength": other.baseCombatStr(), "ourStrength": unit.baseCombatStr(), "theirDamage": other.getDamage(), "couldReach": bReach, "theyWinPerMille": iTheyWin, "weWinPerMille": iWeWin, "avoid": bAvoid})
	threats.sort(lambda a, b: cmp((not a["avoid"], a["distance"]), (not b["avoid"], b["distance"])))
	return {"unit": unit.getID(), "x": unit.getX(), "y": unit.getY(), "damage": unit.getDamage(), "rule": "avoid where it could attack us this turn on open ground (same domain, distance <= its moves) and would win more often than not (always, against a unit that cannot fight), or where we could attack it and would win under 70% of the time; odds are null for an attack that cannot happen", "threats": threats}


_HELP["meet"] = "Make our team meet other teams, as the WorldBuilder's diplomacy screen can: every living team, or the ones in team (a number or a list). For setting up tests, such as an SAS48 scoreboard that must overflow; changes the game, so the create role. Returns the teams met now. args: team."


def cmd_meet(args):
	# <!-- custom: Was a 'py' loop on 2026-11-20 to fill an SAS48 scoreboard so its scroll buttons appear; the user's rule: what the game can do (here the WorldBuilder) and is likely needed again becomes a command. (Claude code Opus 5.5) -->
	# <!-- custom: Codex's review: CyTeam.meet changes only this machine's game in a network game, and a bad team number late in the list raised after the earlier ones were met; so network games are refused and the list is checked first. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if gc.getGame().isNetworkMultiPlayer():
		raise ValueError("'meet' is for single-player tests; in a network game it would change only this machine's game")
	player = _player(args)
	team = gc.getTeam(player.getTeam())
	targets = args.get("team")
	if targets is None:
		targets = range(gc.getMAX_CIV_TEAMS())
	elif not isinstance(targets, list):
		targets = [targets]
	targets = [int(iTeam) for iTeam in targets]
	for iTeam in targets:
		if iTeam < 0 or iTeam >= gc.getMAX_CIV_TEAMS():
			raise ValueError("no team %d; nothing was met" % iTeam)
	met = []
	for iTeam in targets:
		if iTeam != player.getTeam() and gc.getTeam(iTeam).isAlive() and not team.isHasMet(iTeam):
			team.meet(iTeam, False)
			met.append(iTeam)
	return {"met": met, "hasMet": team.getHasMetCivCount(True)}


def _diploState():
	# <!-- custom: CvDiplomacy.py records what the screen shows in SASPilotScreen, as CyDiplomacy has no getter for the AI's line or the replies; the EXE imports that module itself, so this reads the same state. (Claude code Opus 5.5) -->
	import CvDiplomacy
	state = CvDiplomacy.SASPilotScreen
	# <!-- custom: Declaring war through the screen closed it without passing the branch that clears "open", and the next 'diplo' raised "unidentifiable C++ exception" from CyDiplomacy.atWar on the closed screen (2026-11-13).
	# getWhoTradingWith gives -1 once the screen is closed and the partner while it is open, so it decides. (Claude code Opus 5.5) -->
	if state["open"] and CyDiplomacy().getWhoTradingWith() < 0:
		state["open"] = False
	# <!-- custom: A table opened with a deal on it (contact give=/take=) showed empty "has" columns, unlike Ctrl+clicking the leader, and the AI's counter-offer draws on those columns (pTheirInventory in AI_counterProposeExternal): with nothing of ours to ask for, Pacal gave Navigation for nothing, then asked 65 gold once the columns were filled (2026-11-13, turn 148, same save).
	# So the first read of the open screen fills them as the screen's own trade-proposal reply does, with showAllTrade(True), before any reply can ask for a counter-offer. (Claude code Opus 5.5) -->
	# <!-- custom: Tied to the leader the contact asked for, as Codex's review noted that another leader's screen opening first, an AI's own contact, could have taken a process-wide flag. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	pending = _pendingContact()
	# <!-- custom: Columns are filled only on that leader's trade table, not on another screen of theirs that happened to open first (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if state["open"] and pending is not None and pending[0] == state["who"] and (not pending[1] or _typeOrNone(gc.getDiplomacyInfo, state["aiComment"]) == "AI_DIPLOCOMMENT_TRADING"):
		del _state["contactPending"]
		if pending[1]:
			CyDiplomacy().showAllTrade(True)
	return state


# <!-- custom: A contact SASPilot queued is (leader, fill columns, time) until its screen opens; the EXE opens it on later frames, so 'menu' could load in between (Codex's review).
# Forgotten after CONTACT_PENDING_SECONDS, in case the screen never opens. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
# <!-- custom: Timed with time.clock(), not time.time(): Direct3D sets the process's FPU to single precision, so inside Civ4 time.time() (about 1.79e9) moves in 128-second steps, and 1794652928.0 + 1.5 printed 1794652928.0 (turn 291, 2026-11-14).
# A contact queued by a failed 'price' then never expired and blocked every later contact.
# time.clock() counts from the process start, small enough to stay precise. See KI#1093. (Claude code Opus 5.5) -->
CONTACT_PENDING_SECONDS = 10


def _pendingContact():
	pending = _state.get("contactPending")
	if pending is not None and time.clock() - pending[2] > CONTACT_PENDING_SECONDS:
		del _state["contactPending"]
		return None
	return pending


def _diploToken(state):
	# <!-- custom: Each read of the screen ('diplo', 'todo') gets its own number with a snapshot of what it showed, and 'reply' compares the live screen with the snapshot of the number it names.
	# The first version kept one snapshot per screen count and checked it only when the count had moved on, so a table changed without a new count let a reply chosen for the old deal act on the new one, and a later read could overwrite the snapshot (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iToken = _state.get("diploReads", 0) + 1
	_state["diploReads"] = iToken
	seen = _state.setdefault("diploSeen", {})
	seen[iToken] = _screenContent(state)
	for iOld in [i for i in seen.keys() if i <= iToken - 16]:
		del seen[iOld]
	return iToken


def _screenContent(state):
	# <!-- custom: Codex's round-15 review: the conversation was counted only when a SASPilot read found the screen newly open, so a close and reopen between reads was missed; CvDiplomacy.py now counts each conversation as it begins.
	# The screen's data is compared too, as the join-war and embargo replies take their target from CyDiplomacy.getData() (CvDiplomacy.handleUserResponse), not from the reply. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	diplo = CyDiplomacy()
	return (state.get("conversation", 0), state["who"], state["aiComment"], diplo.getData(), tuple([(r["comment"], r["data1"], r["data2"]) for r in state["responses"]]), tuple([tuple(sorted(item.items())) for item in _diploOffer(diplo.getTheirTradeOffer)]), tuple([tuple(sorted(item.items())) for item in _diploOffer(diplo.getPlayerTradeOffer)]))


# <!-- custom: More items than this are listed up to the limit with a "truncated" entry last, and 'reply' refuses such a screen, since a change past the limit would not show in its comparison (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
DIPLO_OFFER_MAX_ITEMS = 64


def _diploOffer(getter):
	# <!-- custom: CyDiplomacy gives the offer item by item and has no length; an index past the end returns None. (Claude code Opus 5.5) -->
	items = []
	for i in range(DIPLO_OFFER_MAX_ITEMS + 1):
		item = getter(i)
		if item is None:
			break
		if i == DIPLO_OFFER_MAX_ITEMS:
			items.append({"truncated": True})
			break
		entry = {"item": _enumName(TradeableItems, item.ItemType), "data": item.iData}
		szWhat = _tradeDataName(item.ItemType, item.iData)
		if szWhat is not None:
			entry["what"] = szWhat
		items.append(entry)
	return items


# <!-- custom: Trade kinds whose data is an XML entry: (type prefix, count getter, info getter).
# 'trade', 'diplo' and 'propose' each had their own chain of name comparisons for these kinds, and 'propose' resolved the data with the untyped _infoIndex, so TRADE_TECHNOLOGIES:BONUS_IRON would have sent Iron's index as a tech.
# Keyed by the TradeableItems value, as Codex suggested, so the names stay only in replies and arguments. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
_TRADE_INFO_TABLES = {
	int(TradeableItems.TRADE_TECHNOLOGIES): ("TECH_", "getNumTechInfos", "getTechInfo"),
	int(TradeableItems.TRADE_RESOURCES): ("BONUS_", "getNumBonusInfos", "getBonusInfo"),
	int(TradeableItems.TRADE_CIVIC): ("CIVIC_", "getNumCivicInfos", "getCivicInfo"),
	int(TradeableItems.TRADE_RELIGION): ("RELIGION_", "getNumReligionInfos", "getReligionInfo"),
}


def _tradeDataName(eKind, iData):
	# <!-- custom: Pacal's first offer through 'diplo' read TRADE_TECHNOLOGIES 2 for 5 (2026-11-13); name the data as 'trade' does.
	# A city keeps its ID, as the giver is not known here. (Claude code Opus 5.5) -->
	table = _TRADE_INFO_TABLES.get(int(eKind))
	if table is None:
		return None
	return _typeOrNone(getattr(gc, table[2]), iData)


def _tradeItemsJson(giver, iReceiver, iKind=-1):
	# <!-- custom: Written in C++ by CyGame.getSASPilotTradeItemsJson since 2026-11-13: the Python loop here, every tradeable item with canTradeItem and getTradeDenial, took 3.5 ms of game time per 'trade' at turn 176 against 0.23 ms for a bare request, the slowest list command measured, and the user prefers the faster version even for a small measured gain.
	# Same entries, in the enum's order. (Claude code Opus 5.5) -->
	return _pilotGame("getSASPilotTradeItemsJson").getSASPilotTradeItemsJson(giver.getID(), iReceiver, iKind)


def _tradeTechs(giver, iReceiver):
	# <!-- custom: The techs giver could put on the table, by ID, with the AI's denial (None when it would trade).
	# Here since 2026-11-28, moved from SASPilotDiplomacy.py when 'techs' went to SASPilotTechs.py, as 'trade' there and 'techs' both read it. (Claude code Opus 5.5) -->
	result = {}
	# <!-- custom: Tech rows only: reading the whole table for them made 'techs' take 3.3 ms against 0.77 ms before the port (2026-11-13). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	for entry in fromJson(_tradeItemsJson(giver, iReceiver, int(TradeableItems.TRADE_TECHNOLOGIES))):
		result[entry["data"]] = entry.get("denial")
	return result


def _who(iPlayer):
	# <!-- custom: A player as ID, leader name and civilization XML type, as the BBAI and SASGameRecord rows give an ID beside a name: replies such as {"contacted": 2} needed a lookup to tell it was Kublai (the user, 2026-11-14).
	# The ID stays what commands take; the name and type say who it is.
	# Only the ID is unique: with duplicate leaders or civilizations allowed (game options, scenarios, mod-mods), two players can share both name and civilization (the user, 2026-11-14). (Claude code Opus 5.5) -->
	player = gc.getPlayer(iPlayer)
	return {"player": iPlayer, "name": player.getName(), "civ": _typeOrNone(gc.getCivilizationInfo, player.getCivilizationType())}


# <!-- custom: A shared plot counts as strong with a bonus or at least this total yield: Dublin's Fish (5/0/1) is strong, plain coast (1/0/2) and grassland (2/0/0) are not. (Claude code Opus 5.5) -->
SHARED_STRONG_YIELD = 4
# <!-- custom: The city size a site's natural food is checked against. (Claude code Opus 5.5) -->
SITE_FOOD_SIZE = 6


_HELP["look"] = "Turn the window's camera to a plot, a unit or a city, as clicking the minimap does, so a person watching sees what SASPilot acts on. Following is on by default: each 'move' (attacks included) looks at its destination first, and an order on one of our units or cities (mission, command, group, hurry with hurry=, produce, dequeue, citizens with automated=, work, specialist, emphasize); reads never move it looks at it; follow=0 stops that and follow=1 restores it. zoom sets the camera's distance (the EXE's scale; the window starts near 1). args: x, y, unit, city, follow, zoom, player."


def _lookAt(plot):
	CyCamera().JustLookAtPlot(plot)


# <!-- custom: Orders on one of our units or cities that follow=1 looks at first. Following only 'move' left the camera on a far fog-covered city while production, missions and a spy's work went on elsewhere (the user, turn 285, 2026-11-14). (Claude code Opus 5.5) -->
# <!-- custom: Orders only, never reads: 'spy' and 'targets' only list choices, as the action goes through 'mission', so they left the lists after a read-only 'citizens' kept pulling the user's camera back to Dublin while SASPilotWatch.py polled it (2026-11-19); 'hurry' and 'citizens' follow only in their acting forms (_followOrder). (Claude code Opus 5.5) -->
FOLLOW_UNIT_ORDERS = ("mission", "command", "group", "hurry")
FOLLOW_CITY_ORDERS = ("produce", "dequeue", "hurry", "citizens", "work", "specialist", "emphasize")


def _followOrder(name, args):
	# <!-- custom: Only the active player's own units and cities, so the camera never shows a place fog hides; a bad argument is left to the command's own error. (Claude code Opus 5.5) -->
	try:
		plot = None
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
		if name == "hurry" and args.get("hurry") is None:
			return
		# <!-- custom: Bare 'group' only lists the group since 2026-11-28, so like 'hurry' it follows only in its acting forms. (Claude code Opus 5.5) -->
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (Claude code Opus 5.5) -->
		if name == "group" and args.get("with") is None and not args.get("leave"):
			return
		if name in FOLLOW_UNIT_ORDERS and args.get("unit") is not None:
			unit = _unit(args)
			if unit.getOwner() == gc.getGame().getActivePlayer():
				plot = unit.plot()
		# <!-- custom: 'citizens' without automated= only reads the city screen, so it moves no camera: SASPilotWatch.py read each city's citizens every 2 seconds while the user played in the window, and the camera kept jumping back to Dublin (Continents replay, 2026-11-19). (Claude code Opus 5.5) -->
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
		elif name in FOLLOW_CITY_ORDERS and args.get("city") is not None and not (name == "citizens" and args.get("automated") is None):
			city = _city(args)
			if city.getOwner() == gc.getGame().getActivePlayer():
				plot = city.plot()
		if plot is not None:
			_lookAt(plot)
	except Exception:
		pass


def cmd_look(args):
	# <!-- custom: The user watches the playthrough in the window, and SASPilot never moved the camera: when Paper was discovered the view was too far from the action to follow it (2026-11-13).
	# The camera changes only what is drawn, not the game. (Claude code Opus 5.5) -->
	if args.get("follow") is not None:
		_state["follow"] = bool(args["follow"])
	if args.get("zoom") is not None:
		CyCamera().SetZoom(float(args["zoom"]))
	plot = None
	# <!-- custom: Under fog, a unit or city of another team would have its place shown and returned, which the window does not tell (Codex's review); a plot by x and y is still allowed, as clicking the minimap is. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iFogTeam = _fogTeam(args)
	if iFogTeam >= 0 and (args.get("unit") is not None or args.get("city") is not None) and gc.getPlayer(_playerId(args)).getTeam() != iFogTeam:
		raise ValueError("with fog on, look at another team's unit or city by its plot instead")
	if args.get("unit") is not None:
		plot = _unit(args).plot()
	elif args.get("city") is not None:
		plot = _city(args).plot()
	elif args.get("x") is not None:
		plot = _plot(args)
	if plot is not None:
		_lookAt(plot)
	result = {"follow": bool(_state.get("follow", True))}
	if plot is not None:
		result["x"] = plot.getX()
		result["y"] = plot.getY()
	return result


_HELP["command"] = "Give a unit a command, e.g. COMMAND_PROMOTION data1=PROMOTION_ type, COMMAND_DELETE confirm=1 (deleting needs confirm, as it cannot be undone), COMMAND_AUTOMATE data1=AUTOMATE_EXPLORE ('unit' lists the automations it can take). args: unit, command, data1, data2, confirm, player."


def cmd_command(args):
	unit = _unit(args)
	eCommand = _enum(CommandTypes, args["command"])
	iData1 = args.get("data1", -1)
	# <!-- custom: 'command command=COMMAND_AUTOMATE data1=AUTOMATE_EXPLORE' first failed with "unknown XML type", as automation types are an enum without XML; the help asked for a number instead. Resolve AUTOMATE_ names on the enum. (Claude code Opus 5.5) -->
	if isinstance(iData1, (str, unicode)) and iData1.startswith("AUTOMATE_"):
		iData1 = int(_enum(AutomateTypes, iData1))
	elif isinstance(iData1, (str, unicode)):
		iData1 = _infoIndex(iData1)
	iData2 = int(args.get("data2", -1))
	# <!-- custom: Deleting a unit cannot be undone, so it needs confirm=1, as the window asks "Are you sure?": at turn 90 of the turn-0 game (2026-11-14) the agent sent COMMAND_DELETE to two new Workers, meaning to clear their mission queues, and one Worker was lost; the other was saved only because it was moving. A queue is cleared with a new order without append. (Claude code Opus 5.5) -->
	# <!-- custom: confirm must be 1 or true: the client passes confirm=no and confirm=False as non-empty strings, which a plain truth test took as yes (Codex's review, round 35). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if eCommand == CommandTypes.COMMAND_DELETE and str(args.get("confirm")).lower() not in ("1", "true"):
		raise ValueError("COMMAND_DELETE removes unit %d for good; send confirm=1 if that is meant. To clear its orders instead, give a new mission without append=1" % unit.getID())
	if not unit.canDoCommand(eCommand, iData1, iData2, False):
		raise ValueError("unit %d cannot do %s (%s, %s) now" % (unit.getID(), args["command"], iData1, iData2))
	# <!-- custom: Looked up again by ID afterwards: upgrading a Spearman to a Bazooka at turn 265 of the modern baseline (2026-11-14) worked, but reading the old object then raised an unidentifiable C++ exception, as an upgrade replaces the unit with a new one, like the used-up Work Boat in cmd_mission.
	# The new unit is the one of the target type with the highest ID on that plot. (Claude code Opus 5.5) -->
	iUnit = unit.getID()
	iOwner = unit.getOwner()
	(iX, iY) = (unit.getX(), unit.getY())
	unit.doCommand(eCommand, iData1, iData2)
	unit = gc.getPlayer(iOwner).getUnit(iUnit)
	if unit is None or unit.isNone() or unit.isDead():
		result = {"unitGone": True}
		if eCommand == CommandTypes.COMMAND_UPGRADE:
			plot = CyMap().plot(iX, iY)
			upgraded = [plot.getUnit(i) for i in range(plot.getNumUnits()) if plot.getUnit(i).getOwner() == iOwner and plot.getUnit(i).getUnitType() == iData1]
			if upgraded:
				upgraded.sort(lambda a, b: cmp(b.getID(), a.getID()))
				result["upgradedTo"] = _unitFull(upgraded[0])
		return result
	return _unitFull(unit)


def _attitudeCount(iFrom, iTo):
	# <!-- custom: The number the Glance tab shows: the sum of the hover's modifiers, as AttitudeUtil.getAttitudeCount reads them, since AI_getAttitudeVal is not exposed to Python. (Claude code Opus 5.5) -->
	iTotal = 0
	for szLine in _plainText(CyGameTextMgr().getAttitudeString(iFrom, iTo)).split(u"\n"):
		match = re.match(u"^\\s*([-+][0-9]+)\\s?:", szLine)
		if match:
			iTotal += int(match.group(1))
	return iTotal


_HELP["control"] = "Run a game control, as its hotkey or menu entry would, e.g. CONTROL_QUICK_SAVE, CONTROL_DOMESTIC_SCREEN, CONTROL_WORLD_BUILDER. args: control."


def cmd_control(args):
	eControl = _enum(ControlTypes, args["control"])
	gc.getGame().doControl(eControl)
	return None


_HELP["autoplay"] = "Start AI Auto Play for a number of turns; 0 stops it. args: turns."


def cmd_autoplay(args):
	gc.getGame().setAIAutoPlay(int(args["turns"]))
	return {"autoPlayTurns": gc.getGame().getAIAutoPlay()}


def _unusedSibling(path, szTag):
	# <!-- custom: Keeps the save extension last, so the EXE writes the name it was given. (Claude code Opus 5.5) -->
	root, ext = os.path.splitext(path)
	i = 0
	while True:
		candidate = "%s.%s%d_%d%s" % (root, szTag, os.getpid(), i, ext)
		if not os.path.exists(candidate):
			return candidate
		i = i + 1


_HELP["save"] ="Save the game; through SASPilotClient.py a bare name goes to Saves/single with the .CivBeyondSwordSave extension, else a full path. An existing file is refused unless overwrite=true. args: path, overwrite."


def cmd_save(args):
	# <!-- custom: Saving over an existing file made the EXE ask "already exists. Press OK to proceed, overwriting the file" in the window, which SASPilot cannot answer, and the reply still said exists for the old file (2026-11-13). So an existing file is refused unless overwrite=true, and then removed first, which is what that OK does. (Claude code Opus 5.5) -->
	# <!-- custom: With overwrite, the new save is written beside the old one and replaces it only once it exists: the first version removed the old file first, so a failed write would have lost both (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if os.path.isfile(args["path"]):
		if args.get("overwrite") is not True:
			raise ValueError("%s exists; pass overwrite=true to replace it" % args["path"])
		# <!-- custom: The second version still used one fixed ".new" name, so a file left by an earlier failed attempt could pass the size check and be installed stale, and it removed the old save before the rename, so a failed rename left only the temporary file (Codex's review).
		# Both side files now get names unused at that moment, and the old save is only renamed aside until the new one is in place; Python 2.4 on Windows has no atomic replace, since os.rename refuses an existing target. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		szNew = _unusedSibling(args["path"], "new")
		gc.getGame().saveGame(str(szNew))
		if not os.path.isfile(szNew) or os.path.getsize(szNew) == 0:
			raise ValueError("the new save was not written; %s is unchanged" % args["path"])
		# <!-- custom: Codex's round-16 review, with mocked failures: when putting the old save back failed too, the error did not say it was kept as the .old file, and a failed removal of that file after the new save was in place reported the whole save as failed.
		# Each outcome now names where the files are. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		szOld = _unusedSibling(args["path"], "old")
		os.rename(args["path"], szOld)
		try:
			os.rename(szNew, args["path"])
		except OSError:
			try:
				os.rename(szOld, args["path"])
			except OSError:
				raise ValueError("could not install the new save; the old one is kept as %s and the new one is %s" % (szOld, szNew))
			raise ValueError("could not install the new save; %s is unchanged and the new one is %s" % (args["path"], szNew))
		result = {"path": args["path"], "exists": True, "replaced": True}
		try:
			os.remove(szOld)
		except OSError:
			result["oldKeptAs"] = szOld
		return result
	gc.getGame().saveGame(str(args["path"]))
	return {"path": args["path"], "exists": os.path.isfile(args["path"])}


_HELP["menu"] = "Leave the game for the main menu; with path, load that save instead. The reply is written first; SASPilot answers again once a game runs. args: path."


def cmd_menu(args):
	# <!-- custom: Leaving a Huge turn-305 game this way crashed Civ4 in the EXE every time (2026-11-13), whatever was loaded next; in big games close the client and start it with the save instead. See KI#1084. (Claude code Opus 5.5) -->
	# <!-- custom: The EXE's binding takes (path, bool) although its help string shows the path alone; False loaded the save in the same process.
	# What the bool changes is not known. (Claude code Fable 5.2) -->
	# <!-- custom: Refused while a diplomacy screen is open, as the window does, its screen being modal: loaded from under an open screen, the screen stayed open over the new game with the old partner and offers, and 1 of 4 such loads crashed Civ4 with the diplomacy screen on the stack, while 8 of 8 loads with it closed worked (2026-11-13). See KI#1088. (Claude code Opus 5.5) -->
	if _diploState()["open"]:
		raise ValueError("a diplomacy screen is open; close it first ('diplo', then 'reply' with its Farewell), as the window allows no load while it is open")
	# <!-- custom: Also while a contact is queued but its screen not yet open, which would then open over the loaded game (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if _pendingContact() is not None:
		raise ValueError("a diplomacy screen is about to open; read 'diplo' and close it first")
	CyInterface().exitingToMainMenu(str(args.get("path", "")), False)
	return None


_HELP["screen"] = "Call a CvScreensInterface function, e.g. name=showDomesticAdvisor, name=pediaJumpToUnit args=[UNIT_ index], name=pediaShow. args: name, args (list, optional)."


# <!-- custom: Fixed arguments for the play screens that index an argument list, as the play role allows them only without args and the None retry below failed for them (Codex's review, round 34): the Info Screen's first tab outside the end of a game, the Hall of Fame without replays, the Sevopedia's first category (see cmd_screen). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
# <!-- custom: showForeignAdvisorScreen too: called with None it passed None as the tab to SASGameRecordActions.logScreenAction, whose DLL binding takes an int, and failed (turn 114 of the turn-0 game, 2026-11-14); -1 is its own default tab. (Claude code Opus 5.5) -->
_SCREEN_DEFAULT_ARGS = {"showInfoScreen": [0, 0], "showHallOfFame": [0], "showForeignAdvisorScreen": [-1]}


def cmd_screen(args):
	function = getattr(CvScreensInterface, args["name"])
	# <!-- custom: pediaMain [0] failed in SevoPediaMain.showContents with "'NoneType' object is not callable": SAS's Sevopedia has no list for category 0 (2026-11-20).
	# Its own first category, which pediaShow falls back to, is used instead. (Claude code Opus 5.5) -->
	if "args" not in args and args["name"] == "pediaMain":
		CvScreensInterface.createCivilopedia()
		function([CvScreensInterface.pediaMainScreen.SAS_defaultCategory])
	elif "args" not in args and _SCREEN_DEFAULT_ARGS.has_key(args["name"]):
		function(_SCREEN_DEFAULT_ARGS[args["name"]])
	elif "args" in args:
		function(args["args"])
	else:
		try:
			function()
		except TypeError:
			function(None)
	# <!-- custom: Replied null, the screen functions' own return, which read as a failure in SASPilotConsole (the user, 2026-11-19); the call made is said instead. (Claude code Opus 5.5) -->
	return {"called": args["name"], "args": args.get("args")}


_POPUP_FIELDS = ("state", "id", "type", "typeId", "data1", "data2", "data3", "flags", "option1", "option2", "pythonButtons", "pythonModule", "onClicked", "buttons", "text")


def _popupGame():
	return _pilotGame("getSASPilotPathJson")


def _popups():
	result = []
	for line in _popupGame().getSASPilotPopups().split(u"\n"):
		if not line:
			continue
		# <!-- custom: The text is the last field and may hold anything but tabs, so split only the fixed fields before it. (Claude code Fable 5.2) -->
		parts = line.split(u"\t", len(_POPUP_FIELDS) - 1)
		popup = {}
		for i in range(len(_POPUP_FIELDS)):
			value = parts[i]
			if _POPUP_FIELDS[i] in ("id", "typeId", "data1", "data2", "data3", "flags", "option1", "option2", "pythonButtons"):
				value = int(value)
			# <!-- custom: sas-ci-string-compare-exemption: The DLL popup dictionary uses a stable field name. (GPT-6.2-Sol) -->
			elif _POPUP_FIELDS[i] == "buttons":
				# <!-- custom: "0=KEEP,1=RAZE" from getSASPilotPopupButtons: the buttons the game would offer now, by number and name. (Claude code Fable 5.2) -->
				buttons = []
				for item in value.split(u","):
					if item:
						(szId, szName) = item.split(u"=", 1)
						buttons.append({"button": int(szId), "name": str(szName)})
				value = buttons
			popup[_POPUP_FIELDS[i]] = value
		_popupAbout(popup)
		result.append(popup)
	return result


def _popupAbout(popup):
	# <!-- custom: The window says "Adopt Caste System?", while the held CHANGECIVIC popup at turn 70 of the fog-on playthrough (2026-11-13) gave data1 2 and data2 12 with no text.
	# Name what the data stand for in the popups SASPilot answers, from each launcher's use of them in CvDLLButtonPopup.cpp. (Claude code Opus 5.5) -->
	szType = popup["type"]
	if szType == "BUTTONPOPUP_CHANGECIVIC":
		popup["about"] = {"civicOption": _typeOrNone(gc.getCivicOptionInfo, popup["data1"]), "civic": _typeOrNone(gc.getCivicInfo, popup["data2"])}
		# <!-- custom: Adopting Slavery from this popup at turn 8 of the islands replay (2026-11-15) cost two turns of anarchy, which the popup does not say; an earlier game had shown none, so the anarchy it would cost is read from the game, as for a state religion below. (Claude code Opus 5.5) -->
		player = gc.getActivePlayer()
		if player is not None and not player.isNone() and popup["data1"] >= 0 and popup["data2"] >= 0:
			civics = [player.getCivics(i) for i in range(gc.getNumCivicOptionInfos())]
			civics[popup["data1"]] = popup["data2"]
			popup["about"]["anarchyTurns"] = player.getCivicAnarchyLength(civics)
	elif szType == "BUTTONPOPUP_CHOOSETECH" and popup["data1"] > 0:
		popup["about"] = {"freeTechs": popup["data1"], "use": "freetech"}
	elif szType == "BUTTONPOPUP_DECLAREWARMOVE":
		# <!-- custom: Declaring war in the diplomacy screen raised this confirmation, held by SASPilot, with the target team in data1 (2026-11-13). (Claude code Opus 5.5) -->
		popup["about"] = {"team": popup["data1"], "leaders": [gc.getPlayer(i).getName() for i in range(gc.getMAX_CIV_PLAYERS()) if gc.getPlayer(i).isAlive() and gc.getPlayer(i).getTeam() == popup["data1"]]}
	elif szType == "BUTTONPOPUP_CHANGERELIGION":
		popup["about"] = {"religion": _typeOrNone(gc.getReligionInfo, popup["data1"])}
		# <!-- custom: A state religion costs anarchy too (none for a Spiritual leader), as the user pointed out; corporations do not. (Claude code Opus 5.5) -->
		player = gc.getActivePlayer()
		if player is not None and not player.isNone():
			popup["about"]["anarchyTurns"] = player.getReligionAnarchyLength()
	elif szType == "BUTTONPOPUP_DIPLOVOTE":
		# <!-- custom: The resolution the window shows, which the DLL puts in the text (getSASPilotPopups); 'todo' lists 'about', not the text.
		# A TEAM_<id> button elects that team. (Claude code Opus 5.5) -->
		popup["about"] = {"resolution": _plainText(popup["text"])}
		# <!-- custom: Each TEAM_<id> button also names that team's leaders, as the window's vote buttons do: the turn-305 U.N. election of the ASOKA Huge save (2026-11-22) offered TEAM_1 and TEAM_4, and telling Cyrus from the rest took a 'players' lookup. (Claude code Opus 5.5) -->
		for button in popup.get("buttons", []):
			szName = str(button.get("name", ""))
			if szName.startswith("TEAM_") and szName[5:].isdigit():
				iTeam = int(szName[5:])
				button["leaders"] = [gc.getPlayer(i).getName() for i in range(gc.getMAX_CIV_PLAYERS()) if gc.getPlayer(i).isAlive() and gc.getPlayer(i).getTeam() == iTeam]
	elif szType in ("BUTTONPOPUP_RAZECITY", "BUTTONPOPUP_CHOOSEPRODUCTION"):
		city = gc.getPlayer(_activePlayerId()).getCity(popup["data1"])
		if city is not None and not city.isNone():
			popup["about"] = {"city": city.getName()}
	elif szType == "BUTTONPOPUP_PYTHON" and popup.get("onClicked") == CITY_TIP_CALLBACK:
		# <!-- custom: The advisor's tip to build something, such as Hippo's Colosseum or Utica's Punic Agora (turns 155 and 174, 2026-11-13): data1 is the city, data2 the order type and data3 the item.
		# Its buttons come from the DLL (getSASPilotPopupButtons), which 'answer' then uses as for any other popup. (Claude code Opus 5.5) -->
		city = gc.getPlayer(_activePlayerId()).getCity(popup["data1"])
		item = None
		if popup["data2"] == int(OrderTypes.ORDER_CONSTRUCT):
			item = _typeOrNone(gc.getBuildingInfo, popup["data3"])
		elif popup["data2"] == int(OrderTypes.ORDER_TRAIN):
			item = _typeOrNone(gc.getUnitInfo, popup["data3"])
		elif popup["data2"] == int(OrderTypes.ORDER_CREATE):
			item = _typeOrNone(gc.getProjectInfo, popup["data3"])
		popup["about"] = {"city": (city is not None and not city.isNone()) and city.getName() or None, "build": item}


# <!-- custom: The advisor tip's click handler, named on the popup by CvAdvisorUtils.py. (Claude code Opus 5.5) -->
CITY_TIP_CALLBACK = "cityWarningOnClickedCallback"


# <!-- custom: City screen (Claude code Opus 5.5) -->


# <!-- custom: Empire choices (Claude code Opus 5.5) -->


_HELP["resolution"] = "Without args: the game's screen resolution and the modes the Options screen's Graphics tab offers. size=WIDTHxHEIGHT, such as 1920x1080 or 2560x1440, switches to that mode during play, as choosing it there does; SAS's screens follow such a change (KI#123.2 to KI#123.5). args: size."


def cmd_resolution(args):
	# <!-- custom: Through CyUserProfile, as the Options screen's handleResolutionDropdownInput does, so a test at another size keeps the running game.
	# Before (2026-11-28) an agent restarted Civ4 to go from 2560 x 1440 to 1920 x 1080, losing the client's state, as nothing told it the screens follow a change made during play; switching in the Options by clicks works but needs coordinates per window size. (Claude code Opus 5.5) -->
	# <!-- custom: current is the screen's real size, profile the mode the profile names: they can differ, as an unanswered "keep this resolution" dialog puts the old size back but leaves the profile on the new mode (2026-11-28).
	# The switch applies after this reply, which so still shows the old size; SASPilotClient.py waits for the window and confirms the dialog. (Claude code Opus 5.5) -->
	profile = CyUserProfile()
	modes = [profile.getResolutionString(i) for i in range(profile.getResolutionMaxModes())]
	iProfile = profile.getResolution()
	screen = CyGInterfaceScreen("MainInterface", CvScreenEnums.MAIN_INTERFACE)
	szCurrent = "%d x %d" % (screen.getXResolution(), screen.getYResolution())
	result = {"current": szCurrent, "profile": modes[iProfile]}
	if args.get("size") is None:
		result["modes"] = modes
		return result
	szWanted = str(args["size"]).replace(" ", "").lower()
	matches = [i for i in range(len(modes)) if modes[i].replace(" ", "").lower() == szWanted]
	if not matches:
		raise ValueError("no resolution mode %s; modes: %s" % (args["size"], ", ".join(modes)))
	bScreenFits = szCurrent.replace(" ", "").lower() == szWanted
	# <!-- custom: Nothing to do when the screen and the profile both have the size: no switch, so no keep dialog, and the client presses no key.
	# The first version switched anyway and the client pressed Enter, which is also the End Turn key, with no dialog up (Codex's review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if bScreenFits and matches[0] == iProfile:
		result["unchanged"] = True
		return result
	# <!-- custom: Setting the mode the profile already names does nothing, so when an earlier revert left the profile on the wanted mode and the screen elsewhere, say so rather than reply as if it switched.
	# Switching to the screen's own size realigns the profile (it shows the keep dialog too), after which the wanted size switches. (Claude code Opus 5.5) -->
	if matches[0] == iProfile:
		raise ValueError("the profile already names %s while the screen is %s, after an unanswered keep dialog; switch to %s first" % (modes[iProfile], szCurrent, szCurrent))
	profile.setResolution(matches[0])
	# <!-- custom: "initiated", not "switched": the EXE then asks whether to keep the mode and puts the old one back unless answered, so the switch is not done when this replies; SASPilotClient.py logs the verified outcome in a row of its own (the user, 2026-11-28).
	# The name came from the user's review: "requested", the first one, read as asking permission, and of "attempted" and "initiated" the user chose "initiated", as the switch has begun but awaits its answer. (Claude code Opus 5.5) -->
	result["initiated"] = modes[matches[0]]
	return result


# <!-- custom: Game text, which several commands read; the Sevopedia's data commands moved to SASPilotCatalog.py on 2026-11-28. (Claude code Opus 5.5) -->

_reMarkup = re.compile(r"<[^>]*>")


_symbolNames = None


def _plainText(text):
	# <!-- custom: Game text draws its icons as GameFont characters, which reached the first 'pedia' reply as meaningless letters such as U+01C6 for the bullet; name them instead, e.g. [YIELD_FOOD], and write the bullet as a dash. (Claude code Fable 5.2) -->
	global _symbolNames
	if _symbolNames is None:
		names = {}
		game = gc.getGame()
		for szName in dir(FontSymbols):
			if szName.endswith("_CHAR"):
				names[game.getSymbolID(getattr(FontSymbols, szName))] = "[" + szName[:-5] + "]"
		names[game.getSymbolID(FontSymbols.BULLET_CHAR)] = "- "
		for (iNum, getter) in ((YieldTypes.NUM_YIELD_TYPES, gc.getYieldInfo), (CommerceTypes.NUM_COMMERCE_TYPES, gc.getCommerceInfo), (gc.getNumBonusInfos(), gc.getBonusInfo), (gc.getNumReligionInfos(), gc.getReligionInfo), (gc.getNumCorporationInfos(), gc.getCorporationInfo)):
			for i in range(iNum):
				names[getter(i).getChar()] = "[" + getter(i).getType() + "]"
		_symbolNames = names
	text = _reMarkup.sub("", text)
	parts = []
	for ch in text:
		parts.append(_symbolNames.get(ord(ch), ch))
	return u"".join(parts).strip()


_HELP["batch"] = "Run several commands in one request, in order, stopping at the first failure. args: commands (list of {cmd, args}). From the CLI: SASPilotClient.py batch 'commands=[{\"cmd\":\"units\"},{\"cmd\":\"cities\"}]'."


def cmd_batch(args):
	# <!-- custom: A request waited for the next game update, about 250 ms each when measured (2026-11-13), so a turn's worth of orders was far quicker as one request; served every frame it is now about 2 ms, which still makes one request cheaper. (Claude code Fable 5.2 + Claude code Opus 5.5) -->
	results = []
	for item in args["commands"]:
		try:
			handler = _checkedHandler(item["cmd"], item.get("args") or {})
			_checkRole(item["cmd"], item.get("args") or {})
		except ValueError:
			raise ValueError("%s, after %d done" % (sys.exc_info()[1], len(results)))
		results.append(handler(item.get("args") or {}))
	return results


_HELP["profile"] = "Run a command and time its parts: reading the game (gatherMs) and writing the JSON (encodeMs), each the best of 'repeat' runs. args: cmd, args (dict, optional), repeat (default 3)."


def cmd_profile(args):
	# <!-- custom: Found 441 plots spending 3 ms reading the game and 28 ms writing JSON (2026-11-13), which pointed at the writer rather than the game or Python as a whole; kept as a command so the next slow command is split the same way. (Claude code Opus 5.5) -->
	commandArgs = args.get("args") or {}
	handler = _checkedHandler(args["cmd"], commandArgs)
	_checkRole(args["cmd"], commandArgs)
	gather = []
	encode = []
	for i in range(int(args.get("repeat", 3))):
		fStart = time.clock()
		value = handler(commandArgs)
		fMiddle = time.clock()
		text = toJson(value)
		gather.append((fMiddle - fStart) * 1000.0)
		encode.append((time.clock() - fMiddle) * 1000.0)
	return {"cmd": args["cmd"], "gatherMs": min(gather), "encodeMs": min(encode), "bytes": len(text)}


class _Capture:
	def __init__(self):
		self.parts = []

	def write(self, text):
		if isinstance(text, unicode):
			text = text.encode("cp1252", "replace")
		self.parts.append(text)


_HELP["pyerrors"] = "This client's Python error output since SASPilot started, which the game also writes to PythonErr.log: the last lines, up to 400 writes kept, and how many writes there were. Every client shares PythonErr.log, and a Civ4 stuck while exiting can keep it locked, so this is the one read that is surely this client's. Any reply also carries pythonErrors, the last 12 lines written since the previous reply, when there are any. clear=1 empties it after this read, so the next shows only what came after. args: clear, lines (default 40)."


def cmd_pyerrors(args):
	lines = _state.setdefault("pyErrors", [])
	count = _state.setdefault("pyErrorWrites", [0])
	rows = [row for row in _errorText(lines).split(u"\n") if row.strip()]
	result = {"writes": count[0], "lines": rows[-int(args.get("lines", 40)):]}
	# <!-- custom: Emptied after the reply is built: the first version emptied it first, so SASPilotUISweep.py, which reads with clear=1, never saw an error, while a raised test error stood open in the window (2026-11-20). (Claude code Opus 5.5) -->
	if args.get("clear"):
		del lines[:]
		count[0] = 0
		# <!-- custom: The replies' count starts over with it: left as it was, two writes reported, cleared, then two new ones, were not reported (Codex's review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		_state["pyErrorWritesReported"] = 0
	return result


_HELP["py"] = "Run Python inside the game and return what it printed, plus the value of 'result' if the code sets it, or of the code itself when it is one expression. The namespace persists between calls and has gc, game, map, interface, player (active), describe() and everything from CvPythonExtensions. args: code."


def cmd_py(args):
	namespace = _state["py"]
	if "gc" not in namespace:
		# <!-- custom: Was the statement form exec "..." in namespace, which Python 2.4 runs but Ruff's modern parser cannot read, so CI's Ruff stopped on this file (Codex found it).
		# eval of a code object compiled in "exec" mode runs the statements in both, checked with C:\Python24. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		eval(compile("from CvPythonExtensions import *\n", "<saspilot>", "exec"), namespace)
	namespace["gc"] = gc
	namespace["game"] = gc.getGame()
	namespace["map"] = CyMap()
	namespace["interface"] = CyInterface()
	# <!-- custom: describe lives in SASPilotCatalog.py since 2026-11-28, and is looked up when called: looked up here, a catalog that failed to load stopped every 'py' snippet, the tool to diagnose it with (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	namespace["describe"] = _describe
	namespace["saspilot"] = sys.modules.get(__name__) or globals()
	iActive = gc.getGame().getActivePlayer()
	if iActive >= 0:
		namespace["player"] = gc.getPlayer(iActive)
	namespace.pop("result", None)
	code = args["code"].replace("\r\n", "\n")
	capture = _Capture()
	stdout = sys.stdout
	sys.stdout = capture
	try:
		try:
			compiled = compile(code, "<saspilot>", "eval")
		except SyntaxError:
			compiled = None
		if compiled is not None:
			namespace["result"] = eval(compiled, namespace)
		else:
			# <!-- custom: The game's Python is 2.4, without "a if c else b": three agent sessions in a row wrote one into 'py' code on 2026-11-13 and read the bare "invalid syntax" each time.
			# Name the likely cause when the failing line has that shape. (Claude code Opus 5.5) -->
			# <!-- custom: eval of an "exec" code object and sys.exc_info() replace exec ... in and "except SyntaxError, error", which Ruff cannot parse; see the namespace setup above. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
			try:
				eval(compile(code + "\n", "<saspilot>", "exec"), namespace)
			except SyntaxError:
				error = sys.exc_info()[1]
				szLine = error.text or ""
				if " if " in szLine and " else " in szLine:
					raise SyntaxError("%s; Python 2.4 has no 'a if c else b': use an if statement or (c and [a] or [b])[0]" % error)
				raise
	finally:
		sys.stdout = stdout
	return {"output": "".join(capture.parts), "result": namespace.get("result")}
