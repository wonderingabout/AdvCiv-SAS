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
import CvScreenEnums

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


_HELP["setup"] = "At the main menu: the game setup the Custom Game screen holds and Launch uses, each value beside the values it may take, in one reply: map script and its own options, size, climate, sea level, era, speed, game options, victories and the player slots (civilization and leader, null for Random; team; human; difficulty). option= with on=1 or 0 sets a game option, which Launch uses; the screen shows it only once built again (leave Custom Game and come back). args: option, on."


def cmd_setup(args):
	# <!-- custom: Added so an agent at the main menu reads the whole setup in one call rather than a 'py' probe per value (the user, 2026-12-01).
	# It is the DLL's setup data, which the screen's clicks write at once and Launch uses; a value written through Python holds too, though the screen draws it only when built again (probed that day, see README_SASPilot.md's At the main menu). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: The main menu only: in a game, option= would change the rules of the game in play, where 'settings' reads the setup instead (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if not saspilot._state.get("atMenu"):
		raise ValueError("'setup' is the main menu's; in a game, 'settings' gives the game's setup")
	if args.get("on") is not None and str(args["on"]) not in ("0", "1", "True", "False"):
		raise ValueError("on takes 1 or 0, not %r" % args["on"])
	game = CyGame()
	if args.get("option") is not None:
		iOption = saspilot._typedIndex(str(args["option"]), "GAMEOPTION_", gc.getNumGameOptionInfos(), gc.getGameOptionInfo)
		game.setOption(iOption, str(args.get("on", 1)) in ("1", "True"))
	cyMap = CyMap()
	def typesOf(getter, iCount):
		return [getter(i).getType() for i in range(iCount)]
	result = {"pending": True}
	result["mapScript"] = cyMap.getMapScriptName()
	# <!-- custom: The map script's own options as their value indices, with the text the game gives for a value other than the default; their names and choices live in the map script itself. (Claude code Opus 5.5) -->
	result["mapScriptOptions"] = [{"value": cyMap.getCustomMapOption(i), "nonDefault": cyMap.getNonDefaultCustomMapOptionDesc(i) or None} for i in range(cyMap.getNumCustomMapOptions())]
	result["worldSize"] = saspilot._typeOrNone(gc.getWorldInfo, cyMap.getWorldSize())
	result["worldSizes"] = typesOf(gc.getWorldInfo, gc.getNumWorldInfos())
	result["climate"] = saspilot._typeOrNone(gc.getClimateInfo, cyMap.getClimate())
	result["climates"] = typesOf(gc.getClimateInfo, gc.getNumClimateInfos())
	result["seaLevel"] = saspilot._typeOrNone(gc.getSeaLevelInfo, cyMap.getSeaLevel())
	result["seaLevels"] = typesOf(gc.getSeaLevelInfo, gc.getNumSeaLevelInfos())
	result["era"] = saspilot._typeOrNone(gc.getEraInfo, game.getStartEra())
	result["eras"] = typesOf(gc.getEraInfo, gc.getNumEraInfos())
	result["speed"] = saspilot._typeOrNone(gc.getGameSpeedInfo, game.getGameSpeedType())
	result["speeds"] = typesOf(gc.getGameSpeedInfo, gc.getNumGameSpeedInfos())
	result["handicaps"] = typesOf(gc.getHandicapInfo, gc.getNumHandicapInfos())
	result["options"] = [gc.getGameOptionInfo(i).getType() for i in range(gc.getNumGameOptionInfos()) if game.isOption(i)]
	result["optionsVisible"] = [gc.getGameOptionInfo(i).getType() for i in range(gc.getNumGameOptionInfos()) if gc.getGameOptionInfo(i).getVisible()]
	result["victories"] = [gc.getVictoryInfo(i).getType() for i in range(gc.getNumVictoryInfos()) if game.isVictoryValid(i)]
	# <!-- custom: The world size's default number of players, as the screen shows them; which further slots are open is not readable here.
	# A slot's getName raised a C++ exception at the menu, so names are left out. (Claude code Opus 5.5) -->
	iSlots = 0
	if cyMap.getWorldSize() >= 0:
		iSlots = gc.getWorldInfo(cyMap.getWorldSize()).getDefaultPlayers()
	slots = []
	for iPlayer in range(iSlots):
		player = gc.getPlayer(iPlayer)
		slots.append({"player": iPlayer, "civilization": saspilot._typeOrNone(gc.getCivilizationInfo, player.getCivilizationType()), "leader": saspilot._typeOrNone(gc.getLeaderHeadInfo, player.getLeaderType()), "team": player.getTeam(), "human": bool(player.isHuman()), "handicap": saspilot._typeOrNone(gc.getHandicapInfo, player.getHandicapType())})
	result["slots"] = slots
	# <!-- custom: The civilizations a slot may take, each with its leaders, as the screen offers them without Unrestricted Leaders. (Claude code Opus 5.5) -->
	result["civilizations"] = [{"civilization": gc.getCivilizationInfo(iCiv).getType(), "leaders": [gc.getLeaderHeadInfo(iLeader).getType() for iLeader in range(gc.getNumLeaderHeadInfos()) if gc.getCivilizationInfo(iCiv).isLeaders(iLeader)]} for iCiv in range(gc.getNumCivilizationInfos()) if gc.getCivilizationInfo(iCiv).isPlayable()]
	return result


_HELP["meet"] ="Make our team meet other teams, as the WorldBuilder's diplomacy screen can: every living team, or the ones in team (a number or a list). For setting up tests, such as an SAS48 scoreboard that must overflow; changes the game, so the create role. Returns the teams met now. args: team."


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


_HELP["control"] = "Run a game control, as its hotkey or menu entry would, e.g. CONTROL_QUICK_SAVE, CONTROL_DOMESTIC_SCREEN, CONTROL_WORLD_BUILDER. args: control."


def cmd_control(args):
	eControl = saspilot._enum(ControlTypes, args["control"])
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


_HELP["menu"] = "Leave the game for the main menu, where SASPilot answers its menu commands; with path, load that save instead. The reply is written first. At the main menu itself no save loads in place: 'SASPilotClient.py start --save' closes the client and launches it. args: path, held (optional, 1 or 0: hold popups or not from this load on, as 'popups held=' does)."


def cmd_menu(args):
	# <!-- custom: Leaving a Huge turn-305 game this way crashed Civ4 in the EXE every time (2026-11-13), whatever was loaded next; in big games close the client and start it with the save instead. See KI#1084. (Claude code Opus 5.5) -->
	# <!-- custom: The EXE's binding takes (path, bool) although its help string shows the path alone; False loaded the save in the same process.
	# What the bool changes is not known. (Claude code Fable 5.2) -->
	# <!-- custom: Refused while a diplomacy screen is open, as the window does, its screen being modal: loaded from under an open screen, the screen stayed open over the new game with the old partner and offers, and 1 of 4 such loads crashed Civ4 with the diplomacy screen on the stack, while 8 of 8 loads with it closed worked (2026-11-13). See KI#1088. (Claude code Opus 5.5) -->
	# <!-- custom: Refused at the main menu: exitingToMainMenu(path) loads only when leaving a game, and at the menu did nothing with either flag (2026-12-01); SASPilotClient.py start --save closes a client at the menu and launches the save. (Claude code Opus 5.5) -->
	if saspilot._state.get("atMenu"):
		raise ValueError("no save can be loaded from the main menu; 'SASPilotClient.py start --save PATH' closes this client and launches the save")
	if saspilot._diploState()["open"]:
		raise ValueError("a diplomacy screen is open; close it first ('diplo', then 'reply' with its Farewell), as the window allows no load while it is open")
	# <!-- custom: Also while a contact is queued but its screen not yet open, which would then open over the loaded game (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if saspilot._pendingContact() is not None:
		raise ValueError("a diplomacy screen is about to open; read 'diplo' and close it first")
	# <!-- custom: The popup policy for the load, set only once the refusals above have passed: run_autoplay.py first switched holding off before calling menu, so a refused load left the current game's held choices handed back to the window (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.get("held") is not None:
		saspilot._popupGame().setSASPilotPopupsHeld(bool(args["held"]))
		saspilot._state["holdPopups"] = bool(args["held"])
	CyInterface().exitingToMainMenu(str(args.get("path", "")), False)
	return None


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
