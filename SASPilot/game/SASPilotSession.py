# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotSession: the game session around the play, as a player handles it through the menus and hotkeys: saving ('save'), leaving or loading ('menu'), autoplay ('autoplay'), the screen resolution ('resolution'), a hotkey or menu control ('control') and Debug Mode's contact with every player ('meet').
# Split from SASPilotCore.py on 2026-11-28, as Codex (GPT-6.2-Sol) grouped the session controls; the screen commands ('screen', 'closescreens', 'look', 'hover') belong with SASPilotUI.py instead.
# SASPilotCore.py loads it from beside itself, again whenever it changes, and adds its commands and help; helpers other files share are reached as saspilot. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *
# <!-- custom: os for the save folder 'save' and 'menu' read; CvScreenEnums for the main interface 'resolution' reads its size from.
# Both stay imported in SASPilotCore.py too. (Claude code Opus 5.5) -->
import os
# <!-- custom: sys finds the loaded SASPilotUI, whose hooks detach removes. (Claude code Opus 5.5) -->
import sys
# <!-- custom: types tells functions and compiled code apart for 'swap'. (Claude code Opus 5.5) -->
import types
import CvScreenEnums

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


_HELP["swap"] = (
	"Put the changed functions of an edited Python file into the running game, such as a copy of CvMilitaryAdvisor.py, to try a change without restarting Civ4.",
	"Edit a copy outside Assets, as Civ4 reinitializes its Python when a file under Assets changes.",
	"Swap the original file to put its functions back.",
	"Only functions and methods change: new, decorated or twice-defined ones, module-level values and default arguments need a restart, and the reply lists the new ones.",
	"args: file, module (default the file's name).",
)


# <!-- custom: The functions and methods a compiled module defines, by name, without running it: a class's body is a code object too, told apart by lacking CO_OPTIMIZED (1).
# Names such as <lambda> belong to the function around them. (Claude code Opus 5.5) -->
def _definedFunctions(code, names=()):
	found = []
	for const in code.co_consts:
		if type(const) is types.CodeType and not const.co_name.startswith("<"):
			if const.co_flags & 1:
				found.append((names + (const.co_name,), const))
			else:
				found.extend(_definedFunctions(const, names + (const.co_name,)))
	return found


# <!-- custom: What a function does, without its line numbers, which move with every edit above it. (Claude code Opus 5.5) -->
def _codeShape(code):
	consts = []
	for const in code.co_consts:
		if type(const) is types.CodeType:
			consts.append(_codeShape(const))
		else:
			consts.append((type(const), const))
	return (code.co_code, code.co_names, code.co_varnames, code.co_freevars, code.co_cellvars, code.co_argcount, code.co_flags, tuple(consts))


# <!-- custom: Why: trying an Assets Python change cost a Civ4 restart and a save load each time, which the user found wasteful (2026-12-04).
# It was first done by hand with 'py' for the "Waiting for other Civilizations..." text (KI#135) and the battle history (KI#1122). (Claude code Opus 5.5) -->
def cmd_swap(args):
	szFile = str(args["file"])
	szModule = str(args.get("module") or os.path.splitext(os.path.basename(szFile))[0])
	module = sys.modules.get(szModule)
	if module is None:
		raise ValueError("the game has not loaded a module named %s; pass module= with the name it is imported by" % szModule)
	f = open(szFile, "rU")
	try:
		source = f.read()
	finally:
		f.close()
	changed = []
	new = []
	defined = _definedFunctions(compile(source + "\n", szFile, "exec"))
	# <!-- custom: A name defined twice, such as in an if and its else, is left alone, as only one of the two runs in the game (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	times = {}
	for names, code in defined:
		times[names] = times.get(names, 0) + 1
	for names, code in defined:
		target = module
		# <!-- custom: Through __dict__, as getattr also finds a base class's method, which a new override would have replaced for every other subclass.
		# A function whose own code has another name is a decorator's wrapper, so it is listed instead of swapped (both from Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		for szName in names:
			target = getattr(target, "__dict__", {}).get(szName)
		if times[names] > 1 or type(target) is not types.FunctionType or target.func_code.co_name != names[-1]:
			new.append(".".join(names))
		elif _codeShape(target.func_code) != _codeShape(code):
			changed.append((target, code, ".".join(names)))
	# <!-- custom: Checked before the first swap, so a refusal leaves the module whole. (Claude code Opus 5.5) -->
	for function, code, szName in changed:
		if function.func_code.co_argcount != code.co_argcount or function.func_code.co_freevars != code.co_freevars:
			raise ValueError("%s takes other arguments now, which needs a restart; nothing was swapped" % szName)
	for function, code, szName in changed:
		function.func_code = code
	return {"module": szModule, "swapped": [szName for function, code, szName in changed], "newNotAdded": new}


_HELP["setup"] = (
	"At the main menu: the game setup the Custom Game screen holds and Launch uses, each value beside the values it may take, in one reply: map script and its own options (each named, with its value and its choices by index, which mapoption= and value= take), size, climate, sea level, era, speed, game options, victories and the player slots (status, civilization and leader, null for Random, team, human and difficulty).",
	"part= gives one part: world, options, victories, players or civilizations.",
	"Write with Custom Game open and Launch next, as opening Custom Game reloads the setup from Civ4's INI and drops what was written.",
	"The screen does not show the writes.",
	"mapscript= takes a map script's file name without .py, such as Pangaea, which also resets its own options, so mapoption= goes in a later request. Custom Game otherwise keeps the last one used, as aDebugMap in the first try-to-win playtest (2026-12-05).",
	"worldsize=, climate=, sealevel=, era= and speed= take an XML type.",
	"option= and victory= go with on=1 or 0.",
	"mapoption= (its index) goes with value=.",
	"player= goes with civ=, leader= (RANDOM for Random), team=, handicap=, status= (computer or closed, not the human's slot) and the slot's names leadername=, civdesc=, civshort=, civadj=, each of 1 to 32 characters.",
	"fill= takes the number of players, the human included, or default for the world size's (after worldsize= in the same request), opening the lowest-numbered slots other than the human's to computer players and closing the rest, as the size dropdown does.",
	"teams= takes every slot's team from slot 0, comma-separated, such as 0,0,1,1.",
	"slots= takes several slots at once, a JSON list of objects each with player and the keys player= takes, such as [{'player':1,'civ':'CIVILIZATION_CHINA'}] written with double quotes as JSON, all checked before any write.",
	"In a network game's Staging Room, player= with ready=1 or 0 sets the slot's Ready, and slot writes are sent to the other clients.",
	"World, option, victory and map option writes are the host's, taken only before anyone joins, as the host's setup goes to each client when it joins, while later writes would stay on the host.",
	"So are writes to other slots, such as player=2 status=computer for an AI, while each client's Ready stays its own.",
	"args: part, mapscript, option, victory, on, worldsize, climate, sealevel, era, speed, mapoption, value, player, civ, leader, team, handicap, status, leadername, civdesc, civshort, civadj, ready, fill, teams, slots.",
)

# <!-- custom: SlotStatus's values in CvEnums.h's order, for the slots' status; the enum has no Python binding. (Claude code Opus 5.5) -->
_SLOT_STATUS = ("open", "computer", "closed", "taken")
# <!-- custom: Their indices by name, so code compares numbers rather than the labels. (Claude code Opus 5.5) -->
SLOT_COMPUTER = 1
SLOT_CLOSED = 2
SLOT_TAKEN = 3
_SETUP_PARTS = ("world", "options", "victories", "players", "civilizations")
# <!-- custom: A slot's names in the field order of CyGame.getSASPilotSetupSlotName, as args and as reply keys. (Claude code Opus 5.5) -->
_SLOT_NAME_ARGS = ("leadername", "civdesc", "civshort", "civadj")
_SLOT_NAME_KEYS = ("leaderName", "civDescription", "civShortDesc", "civAdjective")
# <!-- custom: The dialog's edit boxes take MAX_PLAYERINFO_CHAR_COUNT characters, and setSASPilotSetupSlotName refuses longer; one value for setup's and yourdetails' checks. (Claude code Opus 5.5) -->
_SLOT_NAME_MAX_CHARS = 32
# <!-- custom: The keys one slot's write takes beside player, in player= and in each slots= entry. (Claude code Opus 5.5) -->
_SLOT_ARGS = ("civ", "leader", "team", "handicap", "status", "ready") + _SLOT_NAME_ARGS


def _setupTyped(args, szKey, szPrefix, iNum, getter):
	if args.get(szKey) is None:
		return -1
	return saspilot._typedIndex(str(args[szKey]), szPrefix, iNum, getter)


def _setupChoice(args, szKey, szPrefix, iNum, getter):
	# <!-- custom: -2 keeps a value and -1 is Random for the civilization and leader, as the DLL's slot setter takes them. (Claude code Opus 5.5) -->
	if args.get(szKey) is None:
		return -2
	if str(args[szKey]).upper() == "RANDOM":
		return -1
	return saspilot._typedIndex(str(args[szKey]), szPrefix, iNum, getter)


# <!-- custom: bLeadAnyCiv added: Unrestricted Leaders as the request leaves it, which the caller works out, rather than the game's current value, read here before (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _setupCheckCivLeader(game, slot, iSlotStatus, bLeadAnyCiv):
	# <!-- custom: The slot's civilization and leader as they would be after the write, a value not written carried over, are checked as the screen offers them: a civilization the slot's player may take (playable for the human, AI-playable for a computer) and, without Unrestricted Leaders, one of its own leaders.
	# Codex's review found the setter checking ranges only, so CIVILIZATION_BARBARIAN or another civilization's leader went into an ordinary slot.
	# Random (-1) is the screen's own choice and passes. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	player = gc.getPlayer(slot[0])
	iCiv = slot[1]
	if iCiv == -2:
		iCiv = player.getCivilizationType()
	iLeader = slot[2]
	if iLeader == -2:
		iLeader = player.getLeaderType()
	iStatus = iSlotStatus
	if iStatus < 0:
		iStatus = game.getSASPilotSlotStatus(slot[0])
	if iCiv < 0 or iStatus == SLOT_CLOSED:
		return
	civ = gc.getCivilizationInfo(iCiv)
	if iStatus == SLOT_TAKEN and not civ.isPlayable():
		raise ValueError("%s is not playable by a human; 'setup part=civilizations' lists those that are" % civ.getType())
	if iStatus != SLOT_TAKEN and not civ.isAIPlayable():
		raise ValueError("%s is not playable by a computer player" % civ.getType())
	# <!-- custom: Unrestricted Leaders as the request leaves it, not as it was: an option= in the same request is written first, so checking the old value let a mismatched leader through when it turned the option off (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if iLeader >= 0 and not bLeadAnyCiv and not civ.isLeaders(iLeader):
		raise ValueError("%s does not lead %s without Unrestricted Leaders; 'setup part=civilizations' lists its leaders" % (gc.getLeaderHeadInfo(iLeader).getType(), civ.getType()))


def _setupWrites(args, game):
	# <!-- custom: Every write is checked before any is made, so a bad argument leaves the setup as it was; the DLL's setters refuse once a game is set up, as the command does. (Claude code Opus 5.5) -->
	if args.get("on") is not None and str(args["on"]) not in ("0", "1", "True", "False"):
		raise ValueError("on takes 1 or 0, not %r" % args["on"])
	bOn = str(args.get("on", 1)) in ("1", "True")
	iOption = _setupTyped(args, "option", "GAMEOPTION_", gc.getNumGameOptionInfos(), gc.getGameOptionInfo)
	iVictory = _setupTyped(args, "victory", "VICTORY_", gc.getNumVictoryInfos(), gc.getVictoryInfo)
	world = (_setupTyped(args, "worldsize", "WORLDSIZE_", gc.getNumWorldInfos(), gc.getWorldInfo), _setupTyped(args, "climate", "CLIMATE_", gc.getNumClimateInfos(), gc.getClimateInfo), _setupTyped(args, "sealevel", "SEALEVEL_", gc.getNumSeaLevelInfos(), gc.getSeaLevelInfo), _setupTyped(args, "era", "ERA_", gc.getNumEraInfos(), gc.getEraInfo), _setupTyped(args, "speed", "GAMESPEED_", gc.getNumGameSpeedInfos(), gc.getGameSpeedInfo))
	# <!-- custom: mapscript= since the first try-to-win playtest (2026-12-05), where Custom Game kept aDebugMap from an earlier game, through the DLL's setSASPilotSetupMapScript.
	# The script is imported first, as the game imports it, so a name without a script is refused before any write; mapoption= goes in a later request, as its choices are the new script's. (Claude code Opus 5.5) -->
	szMapScript = args.get("mapscript")
	if szMapScript is not None:
		if args.get("mapoption") is not None:
			raise ValueError("mapscript= and mapoption= go in separate requests, as the options are the new script's")
		try:
			module = __import__(str(szMapScript))
		except Exception, error:
			raise ValueError("no map script %s (%s: %s)" % (szMapScript, error.__class__.__name__, error))
		# <!-- custom: Any importable module had passed, such as mapscript=math (Codex's review); a map script is one the game lists, from a PublicMaps or PrivateMaps folder. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if os.path.basename(os.path.dirname(getattr(module, "__file__", ""))).lower() not in ("publicmaps", "privatemaps"):
			raise ValueError("%s is not a map script: it is not in a PublicMaps or PrivateMaps folder" % szMapScript)
	iMapOption = -1
	iMapValue = -1
	if args.get("value") is not None and args.get("mapoption") is None:
		raise ValueError("value= goes with mapoption=")
	if args.get("mapoption") is not None:
		iMapOption = int(args["mapoption"])
		if iMapOption < 0 or iMapOption >= CyMap().getNumCustomMapOptions() or args.get("value") is None:
			raise ValueError("mapoption takes an index below %d, with value=" % CyMap().getNumCustomMapOptions())
		# <!-- custom: The value is parsed and checked against the script's own choices before any write: Codex's review found it unchecked, and parsed only after the earlier writes, so 'option=... mapoption=0 value=bogus' changed the option and then failed, and a value past the choices reached a script such as Global Highlands, which indexes a list with it.
		# Refused where the script cannot be imported, as its choices are then unknown. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		iMapValue = int(args["value"])
		try:
			iMapValues = __import__(CyMap().getMapScriptName()).getNumCustomMapOptionValues([iMapOption])
		except Exception, error:
			raise ValueError("the map script's choices are unknown (%s: %s), so its options are not written" % (error.__class__.__name__, error))
		if iMapValue < 0 or iMapValue >= iMapValues:
			raise ValueError("map option %d takes a value below %d; 'setup part=world' lists its choices" % (iMapOption, iMapValues))
	# <!-- custom: In a network game's Staging Room the game's own settings are the host's, and the EXE sends them to the other clients only from its own controls: the host's Small and Quick written here stayed on the host, and at Launch the guest's game was Small, as the host sends the map, but Normal speed, so the two games differed (2026-12-02).
	# So world, option, victory and map option writes are refused there; slot writes and Ready are sent through the DLL, which the EXE does send on. (Claude code Opus 5.5) -->
	# <!-- custom: Update (2026-12-02, later): they are taken while no other player has joined, as the host's setup goes to each client when it joins: the host's Small, Quick and No Barbarians, written before the guest joined, showed in the guest's setup at once, and both launched games had them.
	# Written after the join they still stay on the host: its Epic did not reach the guest, not even with its own slot sent as player info.
	# So once another slot is taken they are refused, and a guest, which always sees the host's slot taken, never writes them. (Claude code Opus 5.5) -->
	# <!-- custom: "No other slot taken" alone did not prove this client hosts: a guest during its join, before the host's slot shows there, or a client with no slot of its own, would pass (Codex's review).
	# So it must also be the host, as the EXE's network manager says (CyGame.isSASPilotNetworkHost), with its own slot taken. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: mapscript= joined these host-only writes, as a guest's or a late host's map script stays on that client like its world settings (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if game.isNetworkMultiPlayer() and (iOption >= 0 or iVictory >= 0 or [iValue for iValue in world if iValue >= 0] or iMapOption >= 0 or szMapScript is not None):
		_requireHostBeforeJoin(game, "the world, options and victories")

	# <!-- custom: In a network game each client writes only its own slot, the active player's: a guest could otherwise change the host's slot or tick its Ready, and fill= or teams= would send other clients' slots, whose authority and sync were not tested (Codex's review). The host's computer slots stay with the Staging Room's own controls. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if game.isNetworkMultiPlayer() and (args.get("fill") is not None or args.get("teams") is not None):
		raise ValueError("in a network game's Staging Room each client writes only its own slot, so fill= and teams= are refused; player= takes this client's slot, %d" % game.getActivePlayer())
	# <!-- custom: The fill plan comes before the slot's checks, so a slot written in the same request is checked with the status fill gives it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	fillPlan = _setupFillPlan(args, game, world[0])
	bLeadAnyCiv = bool(game.isOption(GameOptionTypes.GAMEOPTION_LEAD_ANY_CIV))
	if iOption == int(GameOptionTypes.GAMEOPTION_LEAD_ANY_CIV):
		bLeadAnyCiv = bOn
	# <!-- custom: Each slot to write, from player= or from each entry of slots=, checked whole before any write. (Claude code Opus 5.5) -->
	plans = []
	if args.get("slots") is not None:
		# <!-- custom: slots= writes several slots in one request, each entry the keys player= takes, such as [{"player":1,"civ":"CIVILIZATION_CHINA","leader":"LEADER_JUSTINIAN","handicap":"HANDICAP_DEITY","team":1}]; before, each slot took its own request, up to 47 for an SAS48 setup (the user, 2026-12-02). (Claude code Opus 5.5) -->
		if [szKey for szKey in ("player",) + _SLOT_ARGS if args.get(szKey) is not None]:
			raise ValueError("slots= lists every slot's keys itself; give it without player= and the slot keys")
		entries = args["slots"]
		if not isinstance(entries, list) or not entries:
			raise ValueError("slots takes a JSON list of objects, each with player and the keys player= takes")
		seen = []
		for entry in entries:
			if not isinstance(entry, dict) or entry.get("player") is None:
				raise ValueError("each slots entry is an object with player, such as {\"player\":1,\"civ\":\"CIVILIZATION_CHINA\"}")
			# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (Claude code Opus 5.5) -->
			unknown = [szKey for szKey in entry.keys() if szKey != "player" and szKey not in _SLOT_ARGS]
			if unknown:
				raise ValueError("slots entry for player %s has unknown keys %s; it takes %s" % (entry.get("player"), ", ".join(unknown), ", ".join(("player",) + _SLOT_ARGS)))
			# <!-- custom: Compared as numbers, as {"player":1} and {"player":"1"} both name slot 1 (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if int(entry["player"]) in seen:
				raise ValueError("slots lists player %s twice" % entry["player"])
			seen.append(int(entry["player"]))
			plans.append(_setupSlotPlan(game, entry, fillPlan, bLeadAnyCiv))
	elif args.get("player") is not None:
		plans.append(_setupSlotPlan(game, args, fillPlan, bLeadAnyCiv))
	elif [szKey for szKey in _SLOT_ARGS if args.get(szKey) is not None]:
		raise ValueError("civ, leader, team, handicap, status and the names need player=")
	planned = [plan["slot"][0] for plan in plans]
	# <!-- custom: Each slot fill opens is checked as the slot write checks a computer player's civilization and leader: a closed slot can hold one that the check would refuse for an active computer slot, and fill would have opened it unchecked (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	for iSlot in sorted(fillPlan.keys()):
		if fillPlan[iSlot] == SLOT_COMPUTER and iSlot not in planned:
			_setupCheckCivLeader(game, (iSlot, -2, -2, -2, -2), SLOT_COMPUTER, bLeadAnyCiv)
	teams = _setupTeams(args)
	written = []
	if szMapScript is not None:
		if not game.setSASPilotSetupMapScript(unicode(szMapScript)):
			raise ValueError("the DLL refused the map script: a game is set up")
		written.append("mapscript")
	if iOption >= 0:
		game.setOption(iOption, bOn)
		written.append("option")
	if iVictory >= 0:
		if not game.setSASPilotSetupVictory(iVictory, bOn):
			raise ValueError("the DLL refused the victory: a game is set up")
		written.append("victory")
	if [iValue for iValue in world if iValue >= 0]:
		if not game.setSASPilotSetupWorld(world[0], world[1], world[2], world[3], world[4]):
			raise ValueError("the DLL refused the setup: a game is set up")
		written.append("world")
	if iMapOption >= 0:
		if not game.setSASPilotSetupMapOption(iMapOption, iMapValue):
			raise ValueError("the DLL refused the map option: a game is set up")
		written.append("mapoption")
	for plan in plans:
		slot = plan["slot"]
		if plan["status"] >= 0:
			if not game.setSASPilotSetupSlotStatus(slot[0], plan["status"]):
				raise ValueError("the DLL refused slot %d's status" % slot[0])
			if "status" not in written:
				written.append("status")
		if slot[1:] != (-2, -2, -2, -2):
			if not game.setSASPilotSetupSlot(slot[0], slot[1], slot[2], slot[3], slot[4]):
				raise ValueError("the DLL refused slot %d: a game is set up" % slot[0])
			if "player" not in written:
				written.append("player")
		for name in plan["names"]:
			if not game.setSASPilotSetupSlotName(slot[0], name[0], name[1]):
				raise ValueError("the DLL refused slot %d's name: a game is set up" % slot[0])
		if plan["names"] and "names" not in written:
			written.append("names")
		if plan["ready"] >= 0:
			if not game.setSASPilotSetupReady(slot[0], bool(plan["ready"])):
				raise ValueError("Ready is set in a network game's Staging Room only")
			if "ready" not in written:
				written.append("ready")
	# <!-- custom: The fill plan is written after the slot's status and civilization, so a slot's write and fill's status for it both hold. (Claude code Opus 5.5) -->
	for iSlot in sorted(fillPlan.keys()):
		if not game.setSASPilotSetupSlotStatus(iSlot, fillPlan[iSlot]):
			raise ValueError("the DLL refused slot %d's status" % iSlot)
	if fillPlan:
		written.append("fill")
	for iSlot in range(len(teams)):
		if not game.setSASPilotSetupSlot(iSlot, -2, -2, teams[iSlot], -2):
			raise ValueError("the DLL refused slot %d's team" % iSlot)
	if teams:
		written.append("teams")
	# <!-- custom: In a network game's Staging Room the writes above stay on this client unless sent: the guest's Rome with Augustus reached the host once sent as the EXE's player info, as the screen's own controls send it (2026-12-02).
	# Outside a network game the DLL refuses and nothing is sent. (Claude code Opus 5.5) -->
	# <!-- custom: A slot whose Ready was written is left out, as setSASPilotSetupReady sent it after its other writes (Codex's review: it was sent twice). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	readySent = [plan["slot"][0] for plan in plans if plan["ready"] >= 0]
	slotsChanged = sorted([iSlot for iSlot in dict([(plan["slot"][0], 1) for plan in plans] + [(iSlot, 1) for iSlot in fillPlan.keys()] + [(iSlot, 1) for iSlot in range(len(teams))]).keys() if iSlot not in readySent])
	sent = readySent[:]
	for iSlot in slotsChanged:
		if game.sendSASPilotSetupSlot(iSlot):
			sent.append(iSlot)
	if sent:
		written.append({"sent": sent})
	return written


def _requireHostBeforeJoin(game, szWhat):
	# <!-- custom: Split out of _setupWrites on 2026-12-10, when the host's computer slots took the same rule as its world settings. (Claude code Opus 5.5) -->
	iTaken = list(_SLOT_STATUS).index("taken")
	if not game.isSASPilotNetworkHost():
		raise ValueError("in a network game's Staging Room only the host writes %s, as its setup goes to each client when it joins; this client is not the host" % szWhat)
	if game.getSASPilotSlotStatus(game.getActivePlayer()) != iTaken:
		raise ValueError("this client's own slot, %d, is not taken yet, so whose setup this is is unclear; %s wait for it" % (game.getActivePlayer(), szWhat))
	joined = [iPlayer for iPlayer in range(gc.getMAX_CIV_PLAYERS()) if iPlayer != game.getActivePlayer() and game.getSASPilotSlotStatus(iPlayer) == iTaken]
	if joined:
		raise ValueError("in a network game's Staging Room the host writes %s only before anyone joins, as the host's setup goes to each client when it joins and later writes would stay here; another client holds slot %s, so they are set with the host's own controls now" % (szWhat, ", ".join([str(iPlayer) for iPlayer in joined])))


def _setupSlotPlan(game, slotArgs, fillPlan, bLeadAnyCiv):
	# <!-- custom: One slot's writes from player=, civ=, leader=, team=, handicap=, status= and the names, parsed and checked without writing; split out of _setupWrites on 2026-12-02 so player= and each slots= entry share the checks. (Claude code Opus 5.5) -->
	iPlayer = int(slotArgs["player"])
	if iPlayer < 0 or iPlayer >= gc.getMAX_CIV_PLAYERS():
		raise ValueError("player takes 0 to %d" % (gc.getMAX_CIV_PLAYERS() - 1))
	# <!-- custom: The host may also write the other slots before anyone joins, such as a computer player's, as its setup, world settings included, goes to each client when it joins, while each client's own slot stays its own; Ready stays each client's (the user's gap list, 2026-12-10, so a LAN game could hold an AI for SASPilot's diplomacy). (Claude code Opus 5.5) -->
	if game.isNetworkMultiPlayer() and iPlayer != game.getActivePlayer():
		if slotArgs.get("ready") is not None:
			raise ValueError("in a network game's Staging Room each client ticks only its own Ready, %d here, not %d" % (game.getActivePlayer(), iPlayer))
		_requireHostBeforeJoin(game, "another slot")
	iTeam = -2
	if slotArgs.get("team") is not None:
		iTeam = int(slotArgs["team"])
		if iTeam < 0 or iTeam >= gc.getMAX_CIV_TEAMS():
			raise ValueError("team takes 0 to %d" % (gc.getMAX_CIV_TEAMS() - 1))
	iHandicap = -2
	if slotArgs.get("handicap") is not None:
		iHandicap = saspilot._typedIndex(str(slotArgs["handicap"]), "HANDICAP_", gc.getNumHandicapInfos(), gc.getHandicapInfo)
	slot = (iPlayer, _setupChoice(slotArgs, "civ", "CIVILIZATION_", gc.getNumCivilizationInfos(), gc.getCivilizationInfo), _setupChoice(slotArgs, "leader", "LEADER_", gc.getNumLeaderHeadInfos(), gc.getLeaderHeadInfo), iTeam, iHandicap)
	iSlotStatus = -1
	# <!-- custom: status= opens a slot to a computer player or closes it, as the screen's player rows do, so the number of rivals is set without the size dropdown; the human's slot is refused, as in the DLL. (Claude code Opus 5.5) -->
	if slotArgs.get("status") is not None:
		if fillPlan:
			raise ValueError("status= and fill= both set slots' status; give one")
		if str(slotArgs["status"]) not in ("computer", "closed"):
			raise ValueError("status takes computer or closed")
		if game.getSASPilotSlotStatus(iPlayer) == SLOT_TAKEN:
			raise ValueError("slot %d is the human's; its status is not written" % iPlayer)
		# <!-- custom: Back at the menu from a game, no slot is the human's until Custom Game is opened and reloads the setup, and closing slot 0 then went through (2026-12-01); so with no human slot, Custom Game is not open and a status write is refused. (Claude code Opus 5.5) -->
		if not [iSlot for iSlot in range(gc.getMAX_CIV_PLAYERS()) if game.getSASPilotSlotStatus(iSlot) == SLOT_TAKEN]:
			raise ValueError("no slot is the human's, so Custom Game is not open; 'menugo to=custom_game' opens it")
		iSlotStatus = list(_SLOT_STATUS).index(str(slotArgs["status"]))
	iCheckStatus = iSlotStatus
	if fillPlan:
		iCheckStatus = fillPlan.get(iPlayer, -1)
	_setupCheckCivLeader(game, slot, iCheckStatus, bLeadAnyCiv)
	# <!-- custom: The slot's four names, as the Simple Game's Your Details screen sets them; an empty value is refused, as a slot with an empty name reads as unnamed. (Claude code Opus 5.5) -->
	names = []
	for iField in range(len(_SLOT_NAME_ARGS)):
		if slotArgs.get(_SLOT_NAME_ARGS[iField]) is not None:
			szName = unicode(slotArgs[_SLOT_NAME_ARGS[iField]])
			# <!-- custom: The length too, checked with the others before any write: once the DLL refused names over 32 characters, setup worldsize=SMALL with a 33-character leadername wrote the world size, then failed on the name (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if not szName.strip() or len(szName) > _SLOT_NAME_MAX_CHARS:
				raise ValueError("%s takes 1 to %d characters" % (_SLOT_NAME_ARGS[iField], _SLOT_NAME_MAX_CHARS))
			names.append((iField, szName))
	# <!-- custom: ready= ticks or clears the slot's Ready in a network game's Staging Room, which a posted click did for a guest's own box but not the host's (2026-12-02). (Claude code Opus 5.5) -->
	iReady = -1
	if slotArgs.get("ready") is not None:
		if str(slotArgs["ready"]) not in ("0", "1", "True", "False"):
			raise ValueError("ready takes 1 or 0, not %r" % slotArgs["ready"])
		iReady = int(str(slotArgs["ready"]) in ("1", "True"))
		# <!-- custom: Checked here, before any write: refused only by the DLL, 'option=... player=0 ready=1' in single player had written the option first (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if not game.isNetworkMultiPlayer():
			raise ValueError("ready= is for a network game's Staging Room")
	return {"slot": slot, "status": iSlotStatus, "names": names, "ready": iReady}


def _setupHumanSlot(game):
	# <!-- custom: Exactly one human slot, as a single-player Custom Game has: fill skipped the first taken slot only, so with two it changed other slots and then failed on the second, which the DLL refuses to change, leaving a partial setup (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	humans = [iSlot for iSlot in range(gc.getMAX_CIV_PLAYERS()) if game.getSASPilotSlotStatus(iSlot) == SLOT_TAKEN]
	if not humans:
		raise ValueError("no slot is the human's, so Custom Game is not open; 'menugo to=custom_game' opens it")
	if len(humans) > 1:
		raise ValueError("slots %s are all taken by humans; fill sets a single-player setup" % humans)
	return humans[0]


def _setupFillPlan(args, game, iNewWorldSize):
	# <!-- custom: The status fill= gives each slot but the human's, by slot; empty without fill=. (Claude code Opus 5.5) -->
	iFill = _setupFill(args, game, iNewWorldSize)
	if iFill < 0:
		return {}
	iHuman = _setupHumanSlot(game)
	plan = {}
	iOpened = 1
	for iSlot in range(gc.getMAX_CIV_PLAYERS()):
		if iSlot == iHuman:
			continue
		if iOpened < iFill:
			plan[iSlot] = SLOT_COMPUTER
			iOpened += 1
		else:
			plan[iSlot] = SLOT_CLOSED
	return plan


def _setupFill(args, game, iNewWorldSize):
	# <!-- custom: fill= sets how many players the game has, the human included, as the Custom Game screen's size dropdown does when it resets the slots: the lowest-numbered slots other than the human's become computer players and the rest are closed.
	# Added because the dropdown was the one setting 'setup' could not make: an SAS48 game took 47 'player= status=computer' requests, or a real click that moves the pointer (the user, 2026-12-02).
	# fill=default takes the world size's own default player count, the new one if worldsize= is in the same request. (Claude code Opus 5.5) -->
	if args.get("fill") is None:
		return -1
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (Claude code Opus 5.5) -->
	if str(args["fill"]) == "default":
		iWorldSize = iNewWorldSize
		if iWorldSize < 0:
			iWorldSize = CyMap().getWorldSize()
		if iWorldSize < 0:
			raise ValueError("fill=default needs a world size; give worldsize= too")
		iFill = gc.getWorldInfo(iWorldSize).getDefaultPlayers()
	else:
		iFill = int(args["fill"])
	if iFill < 1 or iFill > gc.getMAX_CIV_PLAYERS():
		raise ValueError("fill takes 1 to %d players, the human included, or default" % gc.getMAX_CIV_PLAYERS())
	return iFill


def _setupTeams(args):
	# <!-- custom: teams= sets slot 0's team, slot 1's and so on in one request, such as teams=0,0,1,1 for two teams of two, rather than one 'player= team=' request per slot. (Claude code Opus 5.5) -->
	if args.get("teams") is None:
		return []
	# <!-- custom: A list too, as the client reads an argument as JSON when it parses, so teams=[0,0,1,1] arrives as one. (Claude code Opus 5.5) -->
	teams = args["teams"]
	if not isinstance(teams, list):
		teams = str(teams).split(",")
	teams = [int(szTeam) for szTeam in teams]
	if len(teams) > gc.getMAX_CIV_PLAYERS():
		raise ValueError("teams lists at most %d slots" % gc.getMAX_CIV_PLAYERS())
	for iTeam in teams:
		if iTeam < 0 or iTeam >= gc.getMAX_CIV_TEAMS():
			raise ValueError("a team takes 0 to %d" % (gc.getMAX_CIV_TEAMS() - 1))
	return teams


def _setupTypes(getter, iCount):
	return [getter(i).getType() for i in range(iCount)]


def _setupMapOptions(cyMap):
	# <!-- custom: The map script's own options, each with its name, its value's index and text, and every choice by index, read from the map script as 'settings' does in a game (_mapOptionsAll); before, they came as bare value indices, so an agent could not tell Pangaea's "Natural" from "Pressed" without the screen.
	# The game keeps only the indices, so where the script cannot be imported they stay bare, with the reason. (Claude code Opus 5.5) -->
	options = []
	module = None
	szError = None
	try:
		module = __import__(cyMap.getMapScriptName())
	except Exception, error:
		szError = "%s: %s" % (error.__class__.__name__, error)
	for i in range(cyMap.getNumCustomMapOptions()):
		iValue = int(cyMap.getCustomMapOption(i))
		option = {"index": i, "value": iValue}
		# <!-- custom: Each option read on its own, and a value past its choices not described, so a script whose callback raises leaves that option bare rather than failing a reply whose writes were already made (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if module is not None:
			try:
				choices = [module.getCustomMapOptionDescAt([i, iChoice]) for iChoice in range(module.getNumCustomMapOptionValues([i]))]
				option["name"] = module.getCustomMapOptionName([i])
				option["choices"] = choices
				if iValue >= 0 and iValue < len(choices):
					option["valueText"] = choices[iValue]
			except Exception, error:
				option["namesError"] = "%s: %s" % (error.__class__.__name__, error)
		else:
			option["nonDefault"] = cyMap.getNonDefaultCustomMapOptionDesc(i) or None
			option["namesError"] = szError
		options.append(option)
	return options


_HELP["yourdetails"] = (
	"Read or change your four names in a game, as the Esc menu's Your Details does: leadername=, civdesc=, civshort= and civadj=.",
	"Without them, gives the names.",
	"Each name given takes 1 to 32 characters, as in the dialog, and all are checked before any is written.",
	"The other players learn the change, as the dialog's OK sends it.",
	"Refused in a network game, where the dialog is the way, as this was not tested there.",
	"Before a game, 'setup' writes a slot's names.",
	"args: leadername, civdesc, civshort, civadj.",
)


# <!-- custom: The player's names during a game, which only the Your Details dialog changed, so an agent renamed itself "SASPilot" by clicking its text box and OK by their pixels (2026-12-05).
# Written through setSASPilotSetupSlotName, which in a game takes the active player's only and sends them on as the dialog does. (Claude code Opus 5.5) -->
def cmd_yourdetails(args):
	game = gc.getGame()
	iPlayer = game.getActivePlayer()
	names = []
	for iField in range(len(_SLOT_NAME_ARGS)):
		if args.get(_SLOT_NAME_ARGS[iField]) is not None:
			szName = unicode(args[_SLOT_NAME_ARGS[iField]])
			# <!-- custom: The dialog's edit boxes take MAX_PLAYERINFO_CHAR_COUNT, 32 characters, and the DLL refuses longer; checked here for every name first, so a refused one leaves none written (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if not szName.strip() or len(szName) > _SLOT_NAME_MAX_CHARS:
				raise ValueError("%s takes 1 to %d characters" % (_SLOT_NAME_ARGS[iField], _SLOT_NAME_MAX_CHARS))
			names.append((iField, szName))
	for name in names:
		if not game.setSASPilotSetupSlotName(iPlayer, name[0], name[1]):
			raise ValueError("the DLL refused the name; a DLL from before 2026-12-05 changes names at the main menu only")
	# <!-- custom: The names as the game uses them, through the player: the setup's own were empty for the short description and the adjective of a player who never set them, as the game falls back to the civilization's XML then ("Portugal", "Portuguese"), 2026-12-05. (Claude code Opus 5.5) -->
	player = gc.getPlayer(iPlayer)
	return {"player": iPlayer, "leaderName": player.getName(), "civDescription": player.getCivilizationDescription(0), "civShortDesc": player.getCivilizationShortDescription(0), "civAdjective": player.getCivilizationAdjective(0)}


def cmd_setup(args):
	# <!-- custom: Added so an agent at the main menu reads the whole setup in one call rather than a 'py' probe per value (the user, 2026-12-01).
	# It is the DLL's setup data, which the screen's clicks write at once and Launch uses; a value written through Python holds too, until Custom Game is opened again and reloads the setup from Civ4's INI (probed that day, see README_SASPilot.md's At the main menu). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: The main menu only: in a game, a write would change the rules of the game in play, where 'settings' reads the setup instead (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if not saspilot._state.get("atMenu"):
		raise ValueError("'setup' is the main menu's; in a game, 'settings' gives the game's setup")
	szPart = args.get("part")
	if szPart is not None and szPart not in _SETUP_PARTS:
		raise ValueError("part takes %s" % ", ".join(_SETUP_PARTS))
	game = CyGame()
	written = _setupWrites(args, game)
	cyMap = CyMap()
	result = {"pending": True}
	if written:
		result["written"] = written
	if szPart in (None, "world"):
		result["mapScript"] = cyMap.getMapScriptName()
		result["mapScriptOptions"] = _setupMapOptions(cyMap)
		result["worldSize"] = saspilot._typeOrNone(gc.getWorldInfo, cyMap.getWorldSize())
		result["worldSizes"] = _setupTypes(gc.getWorldInfo, gc.getNumWorldInfos())
		result["climate"] = saspilot._typeOrNone(gc.getClimateInfo, cyMap.getClimate())
		result["climates"] = _setupTypes(gc.getClimateInfo, gc.getNumClimateInfos())
		result["seaLevel"] = saspilot._typeOrNone(gc.getSeaLevelInfo, cyMap.getSeaLevel())
		result["seaLevels"] = _setupTypes(gc.getSeaLevelInfo, gc.getNumSeaLevelInfos())
		result["era"] = saspilot._typeOrNone(gc.getEraInfo, game.getStartEra())
		result["eras"] = _setupTypes(gc.getEraInfo, gc.getNumEraInfos())
		result["speed"] = saspilot._typeOrNone(gc.getGameSpeedInfo, game.getGameSpeedType())
		result["speeds"] = _setupTypes(gc.getGameSpeedInfo, gc.getNumGameSpeedInfos())
	if szPart in (None, "options"):
		result["options"] = [gc.getGameOptionInfo(i).getType() for i in range(gc.getNumGameOptionInfos()) if game.isOption(i)]
		result["optionsVisible"] = [gc.getGameOptionInfo(i).getType() for i in range(gc.getNumGameOptionInfos()) if gc.getGameOptionInfo(i).getVisible()]
	if szPart in (None, "victories"):
		result["victories"] = [gc.getVictoryInfo(i).getType() for i in range(gc.getNumVictoryInfos()) if game.isVictoryValid(i)]
		result["victoriesAll"] = _setupTypes(gc.getVictoryInfo, gc.getNumVictoryInfos())
	if szPart in (None, "players"):
		# <!-- custom: Every civilization slot with its status, open, computer, closed or taken (a human), which the DLL gives since 2026-12-01; the first version stopped at the world size's default count, as the status was not readable.
		# A slot's getName raised a C++ exception at the menu, so names were left out until the DLL's getSASPilotSetupSlotName read them from the setup (2026-12-02); a closed slot's are left out, and an empty name is null. (Claude code Opus 5.5) -->
		slots = []
		# <!-- custom: A WorldBuilder scenario marks each slot playable or not (isPlayableCiv), which its Civilization step's rows follow and the DLL's setup does not keep; the scenario reader's own copy, CvWBInterface.WBDesc, holds it while the map is a WorldBuilder file.
		# Added for 'menupick' (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		scenarioPlayers = None
		# <!-- custom: Civ4's own scenarios, such as Earth18Civs, end in .Civ4WorldBuilderSave rather than WBSave, so the first check, endswith("wbsave"), gave them no scenarioPlayable (found 2026-12-03 in Hot Seat).
		# Two endswith calls, as Python 2.4's takes no tuple, which came with 2.5; the tuple passed the 2.4 compile check and failed in the game with "coercing to Unicode: need string or buffer, tuple found". (Claude code Opus 5.5) -->
		szMapScript = CyMap().getMapScriptName().lower()
		if szMapScript.endswith("wbsave") or szMapScript.endswith(".civ4worldbuildersave"):
			import CvWBInterface
			if CvWBInterface.WBDesc.playersDesc:
				scenarioPlayers = CvWBInterface.WBDesc.playersDesc
		for iPlayer in range(gc.getMAX_CIV_PLAYERS()):
			iStatus = game.getSASPilotSlotStatus(iPlayer)
			if iStatus < 0 or iStatus >= len(_SLOT_STATUS):
				raise ValueError("slot %d has status %d, which SASPilot does not know" % (iPlayer, iStatus))
			player = gc.getPlayer(iPlayer)
			slotInfo = {"player": iPlayer, "status": _SLOT_STATUS[iStatus], "civilization": saspilot._typeOrNone(gc.getCivilizationInfo, player.getCivilizationType()), "leader": saspilot._typeOrNone(gc.getLeaderHeadInfo, player.getLeaderType()), "team": player.getTeam(), "human": bool(player.isHuman()), "handicap": saspilot._typeOrNone(gc.getHandicapInfo, player.getHandicapType())}
			if scenarioPlayers is not None and iPlayer < len(scenarioPlayers):
				slotInfo["scenarioPlayable"] = bool(int(scenarioPlayers[iPlayer].isPlayableCiv))
			if iStatus != SLOT_CLOSED:
				for iField in range(len(_SLOT_NAME_KEYS)):
					slotInfo[_SLOT_NAME_KEYS[iField]] = game.getSASPilotSetupSlotName(iPlayer, iField) or None
			slots.append(slotInfo)
		result["slots"] = slots
		result["handicaps"] = _setupTypes(gc.getHandicapInfo, gc.getNumHandicapInfos())
	if szPart in (None, "civilizations"):
		# <!-- custom: The civilizations a slot may take, each with its leaders, as the screen offers them without Unrestricted Leaders. (Claude code Opus 5.5) -->
		result["civilizations"] = [{"civilization": gc.getCivilizationInfo(iCiv).getType(), "leaders": [gc.getLeaderHeadInfo(iLeader).getType() for iLeader in range(gc.getNumLeaderHeadInfos()) if gc.getCivilizationInfo(iCiv).isLeaders(iLeader)]} for iCiv in range(gc.getNumCivilizationInfos()) if gc.getCivilizationInfo(iCiv).isPlayable()]
	return result


_HELP["advancedstart"] = (
	"The Advanced Start screen: the points left, and what they buy with its cost, as the screen's lists: units, techs, improvements and routes, and at x= and y= also a city, sight, and the city's population, culture and buildings there.",
	"Buy with buy= CITY, POP, CULTURE, VISIBILITY or a UNIT_, BUILDING_, IMPROVEMENT_, ROUTE_ or TECH_ type, at x= and y= except for a tech.",
	"With sell=1 it is taken back.",
	"The first purchase must be a city.",
	"With automate=1 the AI spends the points.",
	"With begin=1 the game starts, the points left becoming gold.",
	"A purchase applies on the next frames, so read the points again after it.",
	"points= sets ours, which a QuickStart game with the option leaves at 0 for everyone, as the game reads none from the INI.",
	"points=custom gives every player still at 0 about what the Custom Game screen would: the era's points times the world size's and handicap's percents and, for the AIs, the AI percent, without AdvCiv's minimum for a positive grant or its SPaH rule.",
	"points= goes alone and needs the create role.",
	"args: x, y, buy, sell, automate, begin, points.",
)

# <!-- custom: What buy= takes that has no XML type, by the action it sends. (Claude code Opus 5.5) -->
_ADVANCED_START_ACTIONS = {"CITY": "CITY", "POP": "POP", "CULTURE": "CULTURE", "VISIBILITY": "VISIBILITY"}


def _advancedStartCost(player, szItem, plot, bAdd):
	# <!-- custom: Each cost through the function the screen's own hover uses (CvWorldBuilderScreen.refreshASItemCost); -1 means not here. (Claude code Opus 5.5) -->
	city = None
	if plot is not None and plot.isCity():
		city = plot.getPlotCity()
	if szItem.startswith("TECH_"):
		return player.getAdvancedStartTechCost(saspilot._infoIndex(szItem), bAdd)
	if plot is None:
		raise ValueError("%s needs x= and y=" % szItem)
	# <!-- custom: The screen's own rule (CvWorldBuilderScreen.placeObject): an unrevealed plot takes only sight, and a revealed one everything else; the costs alone gave a hidden plot away (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if plot.isRevealed(player.getTeam(), False) == szItem.startswith("VISIBILITY"):
		return -1
	if szItem == "CITY":
		return player.getAdvancedStartCityCost(bAdd, plot)
	if szItem == "VISIBILITY":
		return player.getAdvancedStartVisibilityCost(bAdd, plot)
	if szItem.startswith("UNIT_"):
		return player.getAdvancedStartUnitCost(saspilot._infoIndex(szItem), bAdd, plot)
	if szItem.startswith("IMPROVEMENT_"):
		return player.getAdvancedStartImprovementCost(saspilot._infoIndex(szItem), bAdd, plot)
	if szItem.startswith("ROUTE_"):
		return player.getAdvancedStartRouteCost(saspilot._infoIndex(szItem), bAdd, plot)
	if city is None:
		raise ValueError("%s needs a city at %d,%d" % (szItem, plot.getX(), plot.getY()))
	if szItem == "POP":
		return player.getAdvancedStartPopCost(bAdd, city)
	if szItem == "CULTURE":
		return player.getAdvancedStartCultureCost(bAdd, city)
	if szItem.startswith("BUILDING_"):
		return player.getAdvancedStartBuildingCost(saspilot._infoIndex(szItem), bAdd, city)
	raise ValueError("%s is not CITY, POP, CULTURE, VISIBILITY or a UNIT_, BUILDING_, IMPROVEMENT_, ROUTE_ or TECH_ type" % szItem)


def cmd_advancedstart(args):
	# <!-- custom: SASPilot had no way to buy on this screen, a game option players choose: found on 2026-12-03 while starting such a game to test 'changes', whose tab lists the purchases.
	# Sent as the screen sends them (CyMessageControl.sendAdvancedStartAction), so it holds in a network game too. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._activePlayerId())
	if player.getAdvancedStartPoints() < 0:
		raise ValueError("no Advanced Start is under way")
	# <!-- custom: points= sets the points: a QuickStart game with GAMEOPTION_ADVANCED_START gives every player 0, the AIs too, as only the Custom Game screen computes them and the game reads none from the INI (README_Game_Runs.md), so the SASPilot feature tour's Advanced Start game (2026-12-10) had nothing to buy.
	# points=custom gives every player what that screen would, through the function run_autoplay.py's games use, rather than a number picked by hand (the tour's first try gave us 600 where the screen gives 400, and the AIs none); a number sets ours alone.
	# A local change, so refused in a network game, where it would desync the clients. (Claude code Opus 5.5) -->
	given = {}
	# <!-- custom: points= alone, checked before it writes: with automate=1 or begin=1 beside it, the points were set and then the request refused, and points=-1 set the value that means no Advanced Start is under way (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.get("points") is not None:
		if [szKey for szKey in ("buy", "sell", "automate", "begin", "x", "y") if args.get(szKey) is not None]:
			raise ValueError("points= goes alone, without buy=, sell=, automate=1, begin=1, x= or y=")
		if saspilot._network():
			raise ValueError("points= changes this client only, which would desync a network game")
		# <!-- custom: sas-ci-string-compare-exemption: custom is a fixed argument value of the mailbox protocol. (Claude code Opus 5.5) -->
		if str(args["points"]) != "custom" and int(args["points"]) < 0:
			raise ValueError("points= is custom or 0 or more; -1 would mean no Advanced Start is under way")
		# <!-- custom: sas-ci-string-compare-exemption: custom is a fixed argument value of the mailbox protocol. (Claude code Opus 5.5) -->
		if str(args["points"]) == "custom":
			# <!-- custom: SASAutoplayRequest holds the Custom Game screen's formula (era points times the world size's and handicap's percents, and the AI percent for computer players), for players still at 0. (Claude code Opus 5.5) -->
			import SASAutoplayRequest
			atZero = [i for i in range(gc.getMAX_CIV_PLAYERS()) if gc.getPlayer(i).isAlive() and gc.getPlayer(i).getAdvancedStartPoints() == 0]
			SASAutoplayRequest.setCustomGameAdvancedStartPoints()
			# <!-- custom: Who got points, which a 'py' snippet had listed in the feature tour to check that the AIs got theirs (the user's remark); each player's figure only without fog, as for other players' figures elsewhere. (Claude code Opus 5.5) -->
			given = {"playersGiven": len(atZero)}
			if saspilot._fogTeam(args) < 0:
				given["pointsByPlayer"] = dict([(str(i), gc.getPlayer(i).getAdvancedStartPoints()) for i in atZero])
		else:
			player.setAdvancedStartPoints(int(args["points"]))
		# <!-- custom: Answered here, so nothing after the write can still fail: points=600 x=5 had set the points and then raised on the missing y (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		given["points"] = player.getAdvancedStartPoints()
		given["cities"] = player.getNumCities()
		return given
	plot = None
	if args.get("x") is not None:
		plot = saspilot._plot(args)
	orders = [szOrder for szOrder in ("buy", "automate", "begin") if args.get(szOrder)]
	if len(orders) > 1:
		raise ValueError("one of buy=, automate=1 and begin=1 at a time")
	if orders and not args.get("buy"):
		szAction = {"automate": "AUTOMATE", "begin": "EXIT"}[orders[0]]
		# <!-- custom: The screen is WorldBuilder's, which the EXE's Begin button closes: ending the phase alone left its panel open over the running game, and closing it only afterwards revealed the whole map, as leaving WorldBuilder in a normal game did (2026-12-03). (Claude code Opus 5.5) -->
		if args.get("begin"):
			CyInterface().setWorldBuilder(False)
		CyMessageControl().sendAdvancedStartAction(getattr(AdvancedStartActionTypes, "ADVANCEDSTARTACTION_" + szAction), player.getID(), -1, -1, -1, True)
		return saspilot._sent("advancedStartAction", {"action": szAction})
	if orders:
		szItem = str(args["buy"])
		bAdd = not args.get("sell")
		# <!-- custom: What the screen's removeObject takes back; cities, culture and sight it keeps, as they can be exploited (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if not bAdd and szItem.split("_")[0] not in ("UNIT", "POP", "BUILDING", "ROUTE", "IMPROVEMENT"):
			raise ValueError("the screen does not take back %s" % szItem)
		iCost = _advancedStartCost(player, szItem, plot, bAdd)
		if iCost < 0:
			raise ValueError("%s cannot be %s here" % (szItem, {True: "bought", False: "sold"}[bAdd]))
		if bAdd and player.getNumCities() == 0 and szItem != "CITY":
			raise ValueError("the first purchase must be a city")
		# <!-- custom: The first city is founded whatever the points left (CvPlayer::doAdvancedStartAction; Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if bAdd and player.getNumCities() > 0 and iCost > player.getAdvancedStartPoints():
			raise ValueError("%s costs %d of the %d points left" % (szItem, iCost, player.getAdvancedStartPoints()))
		szAction = _ADVANCED_START_ACTIONS.get(szItem, szItem.split("_")[0])
		iData = -1
		if not _ADVANCED_START_ACTIONS.has_key(szItem):
			iData = saspilot._infoIndex(szItem)
		(iX, iY) = (-1, -1)
		if plot is not None:
			(iX, iY) = (plot.getX(), plot.getY())
		CyMessageControl().sendAdvancedStartAction(getattr(AdvancedStartActionTypes, "ADVANCEDSTARTACTION_" + szAction), player.getID(), iX, iY, iData, bAdd)
		return saspilot._sent("advancedStartAction", {"action": szAction, "item": szItem, "add": bAdd, "cost": iCost})
	result = {"points": player.getAdvancedStartPoints(), "cities": player.getNumCities()}
	result.update(given)
	start = player.getStartingPlot()
	if not start.isNone():
		result["startingPlot"] = [start.getX(), start.getY()]
	lists = [("techs", [gc.getTechInfo(i).getType() for i in range(gc.getNumTechInfos())])]
	if plot is not None:
		lists.append(("here", ["CITY", "VISIBILITY"] + [gc.getUnitInfo(i).getType() for i in range(gc.getNumUnitInfos())] + [gc.getImprovementInfo(i).getType() for i in range(gc.getNumImprovementInfos())] + [gc.getRouteInfo(i).getType() for i in range(gc.getNumRouteInfos())]))
		if plot.isCity() and plot.getOwner() == player.getID():
			lists.append(("city", ["POP", "CULTURE"] + [gc.getBuildingInfo(i).getType() for i in range(gc.getNumBuildingInfos())]))
	for (szKey, items) in lists:
		costs = {}
		for szItem in items:
			iCost = _advancedStartCost(player, szItem, plot, True)
			if iCost >= 0:
				costs[szItem] = iCost
		result[szKey] = costs
	return result


_HELP["meet"] = (
	"Make our team meet other teams, as the WorldBuilder's diplomacy screen can: every living team, or the ones in team (a number or a list).",
	"It sets up tests, such as an SAS48 scoreboard that must overflow.",
	"It changes the game, so it needs the create role.",
	"Returns the teams met now.",
	"args: team.",
)


def cmd_meet(args):
	# <!-- custom: Was a 'py' loop on 2026-11-20 to fill an SAS48 scoreboard so its scroll buttons appear; the user's rule: what the game can do (here the WorldBuilder) and is likely needed again becomes a command. (Claude code Opus 5.5) -->
	# <!-- custom: Codex's review: CyTeam.meet changes only this machine's game in a network game, and a bad team number late in the list raised after the earlier ones were met; so network games are refused and the list is checked first. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if gc.getGame().isNetworkMultiPlayer():
		raise ValueError("'meet' is for single-player tests; in a network game it would change only this machine's game")
	player = saspilot._player(args)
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


_HELP["control"] = (
	"Run a game control, as its hotkey or menu entry would, e.g. CONTROL_QUICK_SAVE, CONTROL_DOMESTIC_SCREEN, CONTROL_WORLD_BUILDER.",
	"args: control.",
)


def cmd_control(args):
	eControl = saspilot._enum(ControlTypes, args["control"])
	gc.getGame().doControl(eControl)
	return None


_HELP["autoplay"] = (
	"Start AI Auto Play for a number of turns.",
	"The client waits until they are played and gives the 'turn' digest then, unless --no-wait.",
	"After --no-wait, 'wait' waits for them.",
	"0 stops it.",
	"args: turns.",
)


def cmd_autoplay(args):
	# <!-- custom: In a game already won, the turns cannot be played until the end popup's PLAY_ON, so the client's wait would only run out (Codex's review, 2026-12-05); turns=0 still stops autoplay. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if int(args["turns"]) > 0 and gc.getGame().getGameState() == GameStateTypes.GAMESTATE_OVER:
		raise ValueError("the game is over; answer its BUTTONPOPUP_EXTENDED_GAME with PLAY_ON to play on ('popups' lists it)")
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


_HELP["debugmode"] = (
	"Without args: whether the game's Debug Mode is on.",
	"With on=1 or 0: switch it.",
	"It reveals the map and shows every civilization in the advisors, met or not, such as for a screenshot of all relations.",
	"args: on.",
)


# <!-- custom: The same 'py' snippet was typed for each screenshot of a whole web or graph (the user's remark, 2026-12-04). (Claude code Opus 5.5) -->
def cmd_debugmode(args):
	game = gc.getGame()
	if args.get("on") is not None and bool(args["on"]) != bool(game.isDebugMode()):
		game.toggleDebugMode()
		if bool(args["on"]) != bool(game.isDebugMode()):
			raise ValueError("the game did not allow Debug Mode; a network game can refuse it")
	return {"debugMode": bool(game.isDebugMode())}


_HELP["changeplayer"] = (
	"Play another living civilization from now on, as ChangePlayer's Ctrl+Shift+L does.",
	"The AI takes over ours.",
	"Not in a network game or a played role.",
	"args: player.",
)


# <!-- custom: Named after ChangePlayer, whose popup does the same.
# Claude Code Opus 5.5 first named it 'playas', for "play as" run together as in 'endturn'; the user noted that it looked like a typo made while testing.
# To see a game from another side, or test what only some player meets, such as the secretary's choice of a resolution. (Claude code Opus 5.5) -->
def cmd_changeplayer(args):
	game = gc.getGame()
	iPlayer = saspilot._checkedPlayerId(args["player"])
	if game.isNetworkMultiPlayer() or saspilot._state.get("role") not in (None, "all"):
		raise ValueError("not in a network game or a played role")
	if not 0 <= iPlayer < gc.getMAX_CIV_PLAYERS() or not gc.getPlayer(iPlayer).isAlive():
		raise ValueError("player %d is not a living civilization" % iPlayer)
	iBefore = game.getActivePlayer()
	if iPlayer != iBefore:
		# <!-- custom: The held popups go back to the queue of the player they ask, for its return: they had stayed held, so the new player could answer them (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		popupGame = saspilot._popupGame()
		if popupGame.isSASPilotPopupsHeld():
			popupGame.setSASPilotPopupsHeld(False)
			popupGame.setSASPilotPopupsHeld(True)
		import ChangePlayer
		ChangePlayer.changeHuman(iPlayer, iBefore)
	return {"player": saspilot._who(iPlayer), "before": saspilot._who(iBefore), "changed": iPlayer != iBefore}


_HELP["tunable"] = (
	"A setting of SASSessionTunables.py in the running game.",
	"Without value=, what it is now.",
	"With value=, changes it until the game closes and returns was.",
	"match= lists every setting whose name holds that text.",
	"The file is left as it is, and a screen that copied a setting when it was made keeps the old value.",
	"A define of the XML is changed through SASLiveDefineOverrides.txt instead.",
	"args: name, value (a number, text or list), match.",
)


# <!-- custom: About 100 'py' snippets of two days set SAS_TECH_UI_ERA_BG and its like, to try a look or take a screenshot, so the log showed code where a command would do (the user's question, 2026-12-04).
# Only a setting that exists, as a misspelt name had silently made a new one. (Claude code Opus 5.5) -->
def cmd_tunable(args):
	import SASSessionTunables
	names = [szName for szName in dir(SASSessionTunables) if szName.startswith("SAS_")]
	if args.get("match") is not None:
		szMatch = str(args["match"]).upper()
		return dict([(szName, getattr(SASSessionTunables, szName)) for szName in names if szName.find(szMatch) >= 0])
	szName = str(args["name"])
	if szName not in names:
		raise ValueError("no setting %s in SASSessionTunables.py; 'tunable match=' lists those holding a text" % szName)
	was = getattr(SASSessionTunables, szName)
	if args.get("value") is None:
		return {szName: was}
	# <!-- custom: A JSON value, not code: the first version evaluated it, which let a played role run Python (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._state.get("role") not in (None, "all"):
		raise ValueError("value= is for tests, not for a played role")
	value = args["value"]
	if isinstance(value, list):
		value = tuple(value)
	elif isinstance(value, unicode):
		value = str(value)
	setattr(SASSessionTunables, szName, value)
	return {szName: value, "was": was}


_HELP["detach"] = (
	"Switch SASPilot off in this Civ4, which goes on as if started without it.",
	"Held popups return to the window.",
	"Through SASPilotClient.py, whose 'attach' joins it again.",
	"args: none.",
)


def cmd_detach(args):
	if saspilot._state.get("gameReady"):
		saspilot._command("popups")({"held": False})
	ui = sys.modules.get(saspilot._UI_NAME)
	if ui is not None and saspilot._state.get("uiInstalled"):
		ui._uninstall()
	saspilot._state["detach"] = True
	return {"detached": True}


_HELP["save"] = (
	"Save the game.",
	"Through SASPilotClient.py a bare name goes to Saves/single with the .CivBeyondSwordSave extension, else a full path.",
	"An existing file is refused unless overwrite=true.",
	"args: path, overwrite.",
)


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


_HELP["menu"] = (
	"Leave the game for the main menu, where SASPilot answers its menu commands.",
	"With path, load that save instead.",
	"The reply is written first.",
	"At the main menu itself no save loads in place: 'SASPilotClient.py start --save' closes the client and launches it.",
	"args: path, held (optional, 1 or 0: hold popups or not from this load on, as 'popups held=' does).",
)


def cmd_menu(args):
	# <!-- custom: Leaving a Huge turn-305 game this way crashed Civ4 in the EXE every time (2026-11-13), whatever was loaded next; in big games close the client and start it with the save instead. See KI#1084. (Claude code Opus 5.5) -->
	# <!-- custom: The EXE's binding takes (path, bool) although its help string shows the path alone; False loaded the save in the same process.
	# What the bool changes is not known. (Claude code Fable 5.2) -->
	# <!-- custom: Refused while a diplomacy screen is open, as the window does, its screen being modal: loaded from under an open screen, the screen stayed open over the new game with the old partner and offers, and 1 of 4 such loads crashed Civ4 with the diplomacy screen on the stack, while 8 of 8 loads with it closed worked (2026-11-13). See KI#1088. (Claude code Opus 5.5) -->
	# <!-- custom: Refused at the main menu: exitingToMainMenu(path) loads only when leaving a game, and at the menu did nothing with either flag (2026-12-01); SASPilotClient.py menuload loads a save there through the menu's Load Game dialog instead. (Claude code Opus 5.5) -->
	if saspilot._state.get("atMenu"):
		raise ValueError("'menu path=' loads only when leaving a game; at the main menu, 'SASPilotClient.py menuload SAVE' loads a save from any folder through the Load Game dialog")
	if saspilot._diploState()["open"]:
		raise ValueError("a diplomacy screen is open; close it first ('diplo', then 'reply' with its Farewell), as the window allows no load while it is open")
	# <!-- custom: Also while a contact is queued but its screen not yet open, which would then open over the loaded game (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if saspilot._pendingContact() is not None:
		raise ValueError("a diplomacy screen is about to open; read 'diplo' and close it first")
	# <!-- custom: Loading a save in the middle of an Advanced Start crashed Civ4 in the EXE's main loop (a null pointer at 0x41BE2B in the dump), with and without hiding its screen first (2026-12-03).
	# Leaving the EXE's WorldBuilder mode first, in which the Advanced Start runs, ended the crash (2026-12-04). See KI#1084.2. (Claude code Opus 5.5) -->
	if CyInterface().isInAdvancedStart():
		CyInterface().setWorldBuilder(False)
	# <!-- custom: Open screens are closed first, as leaving through the game's own menu closes them: on 2026-12-03 the Foreign Advisor's Relations tab, left open, stayed drawn at the main menu with part of the map, the menu's items over it (the user spotted it).
	# A screen that fails to close does not stop the load, as leaving the game removes it anyway; the reply names the failure (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	result = None
	try:
		closed = saspilot._command("closescreens")({})["closed"]
		if closed:
			result = {"closedScreens": closed}
	except Exception, error:
		result = {"closeScreensError": str(error)}
	# <!-- custom: The popup policy for the load, set only once the refusals above have passed: run_autoplay.py first switched holding off before calling menu, so a refused load left the current game's held choices handed back to the window (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.get("held") is not None:
		saspilot._popupGame().setSASPilotPopupsHeld(bool(args["held"]))
		saspilot._state["holdPopups"] = bool(args["held"])
	CyInterface().exitingToMainMenu(str(args.get("path", "")), False)
	return result


_HELP["resolution"] = (
	"Without args: the game's screen resolution and the modes the Options screen's Graphics tab offers.",
	"size=WIDTHxHEIGHT, such as 1920x1080 or 2560x1440, switches to that mode during play, as choosing it there does.",
	"SAS's screens follow such a change (KI#123.2 to KI#123.5).",
	"args: size.",
)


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
	# <!-- custom: The EXE sizes the diplomacy screen only as it opens, so one left open kept its old size, too small or past the window's edge. See KI#1082.3. (Claude code Opus 5.5) -->
	if CyDiplomacy().getWhoTradingWith() >= 0:
		raise ValueError("close the diplomacy screen first ('diplo' lists its replies): it would keep its size for the old resolution")
	# <!-- custom: Setting the mode the profile already names does nothing, so when an earlier revert left the profile on the wanted mode and the screen elsewhere, say so rather than reply as if it switched.
	# Switching to the screen's own size realigns the profile (it shows the keep dialog too), after which the wanted size switches. (Claude code Opus 5.5) -->
	if matches[0] == iProfile:
		raise ValueError("the profile already names %s while the screen is %s, after an unanswered keep dialog; switch to %s first" % (modes[iProfile], szCurrent, szCurrent))
	# <!-- custom: An advisor left open keeps the old size until it is reopened, as in the Options screen, which a player can open over it with Ctrl+O. (Claude code Opus 5.5) -->
	openScreens = saspilot._openScreens()
	if openScreens:
		result["reopenToResize"] = openScreens
	profile.setResolution(matches[0])
	# <!-- custom: "initiated", not "switched": the EXE then asks whether to keep the mode and puts the old one back unless answered, so the switch is not done when this replies; SASPilotClient.py logs the verified outcome in a row of its own (the user, 2026-11-28).
	# The name came from the user's review: "requested", the first one, read as asking permission, and of "attempted" and "initiated" the user chose "initiated", as the switch has begun but awaits its answer. (Claude code Opus 5.5) -->
	result["initiated"] = modes[matches[0]]
	return result
