# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotVictories: the race to win, as the Victory screen's Victories tab and the Spaceship screen show it: 'victory' (each victory's conditions, ours and the best met team's), 'spaceship' (our ship part by part, as the Spaceship screen draws it) and 'launch' (the launch, through the game's own confirmation).
# Split on 2026-11-29: 'victory' moved here from SASPilotStandings.py, which keeps the scores, the world and the game settings; the user had wondered whether a space race or victories category made sense, and Codex agreed space had its own reasoning (spaceship parts, launch timing) beside the other victories.
# _launchedSpaceships stays in SASPilotCore.py, as 'todo' reads it too; helpers other files share are reached as saspilot.
# SASPilotCore.py loads it from beside itself, again whenever it changes, and adds its commands and help. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *
# <!-- custom: CvScreensInterface reaches the Victory and Spaceship screens, whose own collectors these commands read. (Claude code Opus 5.5) -->
import CvScreensInterface
# <!-- custom: The Hall of Fame's sort orders, for 'halloffame'. (Claude code Opus 5.5) -->
import CvHallOfFameScreen

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


def _teamRef(iTeam, value=None):
	# <!-- custom: A team the tab names, or None where it names none; value is the figure beside it. (Claude code Opus 5.5) -->
	if iTeam < 0:
		return None
	ref = {"team": gc.getTeam(iTeam).getName(), "teamId": iTeam}
	if value is not None:
		ref["value"] = value
	return ref


# <!-- custom: The requirements we lack for a project, as the tab shows their icons in our cell: from the collector's ("project" or "tech", ID) pairs to XML types. (Claude code Opus 5.5) -->
def _missingTypes(missing):
	types = []
	for (szKind, iType) in missing:
		# <!-- custom: sas-ci-string-compare-exemption: the collector's own kind keys. (Claude code Opus 5.5) -->
		if szKind == "tech":
			types.append(gc.getTechInfo(iType).getType())
		else:
			types.append(gc.getProjectInfo(iType).getType())
	return types


# <!-- custom: Takes the collector's city list, where it took the screen and a team to list them itself. (Claude code Opus 5.5) -->
def _victoryCultureCities(cities):
	return [{"city": c[1].getName(), "culture": c[0], "turnsLeft": c[2]} for c in cities]


_HELP["victory"] = (
	"The Victory screen's Victories tab, per victory it shows, from the tab's own figures (CvVictoryScreen.collectVictoryRows):",
	"Time and Score (turns left, target, our score and the best met team's).",
	"Conquest (rivals left of those the game had, met, our vassals).",
	"Domination (the population and land shares needed, ours, the best met team's).",
	"Cultural (Legendary cities needed and their culture, our best cities' culture and turns to it, and the met team whose seen cities come closest).",
	"Space Race (one best team over all parts, among the met teams with the Apollo Program, as the tab picks it): each part needed, ours, ours in production, the best team's, and whether each side has the part's tech, the best team's only when its techs can be seen.",
	"Its launched lists each met team's ship in flight, ours included, with arrivesInTurns for ours or without fog, as 'todo' does in spaceshipsLaunched.",
	"Diplomatic (who built each vote source's building, or unknown when unmet).",
	"A religion or total-culture victory where a mod-mod has one.",
	"The tab's percentages divide by the whole world, unmet players included, so 'world' gives what they imply: the world's population and land plots, and the population held by everyone but us.",
	"Vote sources' members are in 'world'.",
	"args: player.",
)


def cmd_victory(args):
	# <!-- custom: The user's follow-up after the Settings tab (2026-11-15).
	# Reads CvVictoryScreen.collectVictoryRows, which the tab draws from: before (2026-11-29) this command had its own copy of the tab's rules, which picked the best met team per spaceship part and per building, so at turn 310 of a space-race save it named Cyrus for Life Support while the tab named Suleiman, the one team it picks over all parts.
	# The culture rows list only cities the viewed team has seen (advc.001d).
	# Under fog, player= must be our own team, and Debug Mode's reveal-all applies only with fog off, else the tab's Debug Mode tests named unmet rivals and their unseen cities (Codex's review).
	# Beyond what the tab draws, it gives our own part counts and production even where the tab shows what a part still needs (weLack) instead, as they are our own; the best team's tech is what we see of its techs (TechUtil.getVisibleKnownTechs), the tab's own test for its orange count. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "the victory conditions")
	iTeam = player.getTeam()
	g = gc.getGame()
	data = CvScreensInterface.victoryScreen.collectVictoryRows(player.getID(), saspilot._revealDebug(args))
	iTotalPop = data["totalPop"]
	iLandPlots = data["totalLand"]
	# <!-- custom: Our share of world population and land is our total over the world's, which counts unmet players: so the world totals, and the population everyone but us holds, are public even before contact. (Claude code Opus 5.5) -->
	world = {"population": iTotalPop, "landPlots": iLandPlots, "ourPopulation": data["ourPop"], "populationNotOurs": iTotalPop - data["ourPop"], "ourLand": data["ourLand"]}
	victories = []
	for iVictory in range(gc.getNumVictoryInfos()):
		if iVictory not in data["victories"]:
			continue
		victory = gc.getVictoryInfo(iVictory)
		vData = data["victories"][iVictory]
		row = {"victory": victory.getType()}
		# <!-- custom: The tab's rows, in its order; a victory with none, such as Score without a target score, is left out as the tab leaves it out. (Claude code Opus 5.5) -->
		if "turnsLeft" in vData:
			row["turnsLeft"] = vData["turnsLeft"]
		if (victory.isTargetScore() and vData["targetScore"] != 0) or victory.isEndScore():
			row["score"] = data["ourScore"]
			row["bestMetScore"] = _teamRef(data["bestScoreTeam"], data["bestScore"])
			if victory.isTargetScore() and vData["targetScore"] != 0:
				row["targetScore"] = vData["targetScore"]
		if victory.isConquest():
			row["rivalsLeft"] = data["rivals"]
			row["rivalsEver"] = data["rivalsEver"]
			row["rivalsMet"] = data["known"]
			row["ourVassals"] = data["vassaled"]
		if vData["popPercentNeeded"] > 0:
			bestPop = _teamRef(data["bestPopTeam"], data["bestPop"])
			if bestPop is not None:
				bestPop["percent"] = data["bestPop"] * 100.0 / iTotalPop
			row["populationPercentNeeded"] = vData["popPercentNeeded"]
			row["ourPopulationPercent"] = data["popPercent"]
			row["bestMetPopulation"] = bestPop
		if vData["landPercentNeeded"] > 0:
			bestLand = _teamRef(data["bestLandTeam"], data["bestLand"])
			if bestLand is not None:
				bestLand["percent"] = data["bestLand"] * 100.0 / iLandPlots
			row["landPercentNeeded"] = vData["landPercentNeeded"]
			row["ourLandPercent"] = data["landPercent"]
			row["bestMetLand"] = bestLand
		if victory.getReligionPercent() > 0:
			row["religionPercentNeeded"] = victory.getReligionPercent()
			row["ourHolyCityReligion"] = None
			if data["ourReligion"] != -1:
				row["ourHolyCityReligion"] = {"religion": gc.getReligionInfo(data["ourReligion"]).getType(), "percent": data["ourReligionPercent"]}
			row["bestOtherReligion"] = None
			if data["bestReligion"] != -1:
				row["bestOtherReligion"] = {"religion": gc.getReligionInfo(data["bestReligion"]).getType(), "percent": data["bestReligionPercent"]}
		if victory.getTotalCultureRatio() > 0:
			row["totalCultureRatioNeeded"] = victory.getTotalCultureRatio()
			row["ourTotalCulture"] = vData["ourCulture"]
			row["bestMetTotalCulture"] = _teamRef(vData["bestCultureTeam"], vData["bestCulture"])
		if vData["buildings"]:
			row["bestMetBuildingTeam"] = _teamRef(vData["bestBuildingTeam"])
			row["buildings"] = [{"buildingClass": gc.getBuildingClassInfo(c[0]).getType(), "needed": c[1], "ours": c[2], "bestMet": c[3]} for c in vData["buildings"]]
		if vData["projects"]:
			# <!-- custom: The gateway every part needs our own team to have, such as the Apollo Program, with ours and the count needed, which the tab shows as an icon on each part still lacking it; absent when the parts need none or different ones. (Claude code Opus 5.5) -->
			# <!-- custom: The two flags only with a gateway, as without one the collector sets them true (Codex's review); the tab no longer reads them since it dropped its Apollo row. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if vData["gateway"] != -1:
				row["gateway"] = {"project": gc.getProjectInfo(vData["gateway"]).getType(), "needed": vData["gatewayNeeded"], "ours": vData["ourGatewayCount"], "weCanBuild": vData["gatewayCanCreate"], "weLack": _missingTypes(vData["gatewayMissing"])}
				# <!-- custom: Its tech and whether we know it, as the tab shows that tech's icon in our cell until we do (Rocketry at turn 100 of a Huge Pangaea save, which the command first left out). (Claude code Opus 5.5) -->
				iGatewayTech = gc.getProjectInfo(vData["gateway"]).getTechPrereq()
				if iGatewayTech != TechTypes.NO_TECH:
					row["gateway"]["tech"] = gc.getTechInfo(iGatewayTech).getType()
					row["gateway"]["ourTech"] = bool(gc.getTeam(iTeam).isHasTech(iGatewayTech))
				row["apolloBuiltBySomeoneMet"] = vData["apolloBuilt"]
				row["ourApollo"] = vData["ourApollo"]
			row["bestMetSpaceTeam"] = _teamRef(vData["bestProjectTeam"])
			# <!-- custom: Whether the best team knows a part's tech is given only when its techs can be seen: under fog, canSeeTech (advc.120d), as 'rivaltechs' checks, since getVisibleKnownTechs, the tab's test for its orange count, does not check it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			bShowBestTech = False
			if vData["bestProjectTeam"] != -1:
				bShowBestTech = saspilot._fogTeam(args) < 0 or player.canSeeTech(gc.getTeam(vData["bestProjectTeam"]).getLeaderID())
			parts = []
			for part in vData["projects"]:
				entry = {"project": gc.getProjectInfo(part["project"]).getType(), "needed": part["needed"], "minimum": part["minimum"], "ours": part["ours"], "oursInProduction": part["making"], "ourTech": part["hasTech"], "weCanBuild": part["canCreate"], "weLack": _missingTypes(part["missing"])}
				if "best" in part:
					entry["bestMet"] = part["best"]
					if bShowBestTech:
						entry["bestMetTech"] = part["bestHasTech"]
				parts.append(entry)
			row["spaceParts"] = parts
			row["launched"] = saspilot._launchedSpaceships(args, iTeam, iVictory)
		if victory.isDiploVote():
			elections = []
			for (iVoteBuildingClass, iBuiltTeam, bUnknown) in data["voteBuildings"]:
				entry = {"buildingClass": gc.getBuildingClassInfo(iVoteBuildingClass).getType(), "builtBy": None}
				if iBuiltTeam != -1:
					entry["builtBy"] = "unknown"
					if not bUnknown:
						entry["builtBy"] = _teamRef(iBuiltTeam)
				elections.append(entry)
			row["elections"] = elections
		if "ourBestCities" in vData:
			row["cultureCitiesNeeded"] = victory.getNumCultureCities()
			row["cultureLevel"] = gc.getCultureLevelInfo(victory.getCityCulture()).getType()
			row["cultureThreshold"] = vData["cultureThreshold"]
			row["ourCultureCities"] = _victoryCultureCities(vData["ourBestCities"])
			row["bestMetCultureCities"] = None
			if vData["bestCityCultureTeam"] != -1:
				row["bestMetCultureCities"] = _teamRef(vData["bestCityCultureTeam"])
				row["bestMetCultureCities"]["cities"] = _victoryCultureCities(vData["theirBestCities"])
		if len(row) > 1:
			victories.append(row)
	return {"victories": victories, "world": world, "turn": g.getGameTurn()}


def _launchable(iTeam, data):
	# <!-- custom: What the Launch button and the launch confirmation require together: the screen's canLaunch, a game still on (launchLaunchPopup) and the victory's conditions met now (CvDLLWidgetData::doLaunch's testVictory).
	# The screen's flag alone stayed true after the game ended and is cached when project counts change, so 'launch' said it opened a confirmation the DLL then dropped (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	g = gc.getGame()
	return data["canLaunch"] and g.getGameState() == GameStateTypes.GAMESTATE_ON and g.isVictoryValid(data["victory"]) and g.testVictory(data["victory"], iTeam)


_HELP["spaceship"] = (
	"The Spaceship screen for our team, read through the screen's own collector (collectSpaceshipData in CvSpaceShipScreen.py):",
	"Per part in the screen's order, built of the team's maximum, the minimum needed to launch (required), how many cities are building it (inProduction), done (built reaches required, the screen's green), and canBuild (the screen greys a part whose tech or prerequisite projects are missing).",
	"Then canLaunch (the screen's rule, plus a game still on and the victory's conditions met now, as the Launch button checks), with the screen's success chance (successPercent) and travel time (travelTurns) beside the Launch button, or once launched arrivesInTurns and successPercent, and landed after arrival.",
	"'launch' launches.",
	"'victory' compares the parts with the best met team's.",
	"args: player.",
)


def cmd_spaceship(args):
	# <!-- custom: The user's question (2026-11-28) whether a space race category made sense; Codex agreed it had its own decisions, which parts to build and when to launch, as a lower success chance trades against arriving sooner.
	# Only our own team's ship is on the screen, so under fog player= naming another team is refused. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "the spaceship")
	import CvSpaceShipScreen
	data = CvSpaceShipScreen.collectSpaceshipData(player.getTeam())
	if data["victory"] < 0:
		raise ValueError("no spaceship parts are defined in the XML")
	parts = []
	for part in data["parts"]:
		parts.append({"project": gc.getProjectInfo(part["index"]).getType(), "built": part["completed"], "maximum": part["totalAllowed"], "required": part["required"], "inProduction": part["inProduction"], "done": part["completed"] >= part["required"], "canBuild": part["canBuild"]})
	result = {"victory": gc.getVictoryInfo(data["victory"]).getType(), "victoryValid": gc.getGame().isVictoryValid(data["victory"]), "parts": parts, "canLaunch": _launchable(player.getTeam(), data), "landed": data["landed"]}
	if data["victoryCountdown"] > 0 and not data["landed"]:
		result["arrivesInTurns"] = data["victoryCountdown"]
		result["arrivalTurn"] = gc.getGame().getGameTurn() + data["victoryCountdown"]
	if data.has_key("successRate"):
		result["successPercent"] = data["successRate"]
	if data.has_key("travelTime"):
		result["travelTurns"] = data["travelTime"]
	return result


_HELP["launch"] = (
	"Launch our spaceship, as the Spaceship screen's Launch button does: it opens the game's own confirmation (BUTTONPOPUP_LAUNCH), which SASPilot holds, and returns what that popup shows: successPercent, travelTurns, arrivalTurn and arrivalDate.",
	"'answer id=<id> button=LAUNCH' launches, NOT_NOW declines.",
	"Refused unless 'spaceship' says canLaunch.",
	"args: none.",
)


def cmd_launch(args):
	# <!-- custom: Through the confirmation rather than a direct launch, as CvDLLWidgetData::doLaunch opens it for the Launch button: the popup shows the player the odds before committing, and its answer goes through CvMessageControl::sendLaunch, the path a network game takes too.
	# The DLL lists LAUNCH among the popup's buttons only under launchLaunchPopup's conditions, and CvPlayer::launch checks canLaunch again. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._activePlayerId())
	import CvSpaceShipScreen
	data = CvSpaceShipScreen.collectSpaceshipData(player.getTeam())
	if not _launchable(player.getTeam(), data):
		raise ValueError("the spaceship cannot launch now; 'spaceship' shows which parts are missing or that it is in flight")
	popupInfo = CyPopupInfo()
	popupInfo.setButtonPopupType(ButtonPopupTypes.BUTTONPOPUP_LAUNCH)
	popupInfo.setData1(data["victory"])
	popupInfo.addPopup(player.getID())
	# <!-- custom: The popup's body, travel time, arrival date and odds, is built only when the window draws it, so 'popups' cannot read it from the held popup; this reply gives them instead (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	iArrival = gc.getGame().getGameTurn() + data["travelTime"]
	return {"popup": "BUTTONPOPUP_LAUNCH", "successPercent": data["successRate"], "travelTurns": data["travelTime"], "arrivalTurn": iArrival, "arrivalDate": CyGameTextMgr().getTimeStr(iArrival, False), "next": "'popups' lists it; 'answer button=LAUNCH' launches, NOT_NOW declines"}


_HELP["halloffame"] = (
	"The Hall of Fame's finished games, read through the screen's own collector (collectReplayRow in CvHallOfFameScreen.py), best normalized score first: per game the leader and civilization (XML types, civ null for a renamed civilization, as the screen shows no icon then), names, normalized and final score, final turn and date, won with the win type the replay's victory message names, victory (the replay's own victory type, null where it holds none), handicap, world size, start era, game speed and multiplayer.",
	"Answers at the main menu too.",
	"The screen's filter boxes are arguments, each an XML type or all:",
	"leader=, victory=, handicap=, worldsize=, era= and speed=.",
	"multiplayer= takes 1 or 0, both kinds without it unless the screen is open.",
	"sort= takes a column (normalized, date or score, as its Sort box).",
	"With the screen open they are set on it too, its boxes redrawn showing them and its table filtered, through its own drawDropDowns and drawContents, and the reply names the filters it shows.",
	"args: leader, victory, handicap, worldsize, era, speed, multiplayer, sort.",
)


_HELP["replayspeed"] = (
	"The Replay screen's playback speed, 1 (slowest) to 5, as its slider sets it, with the screen open over the Hall of Fame at the main menu or at a game's end.",
	"args: speed (optional: set it, and the slider is drawn again at that stop).",
)


def cmd_replayspeed(args):
	# <!-- custom: The Replay screen's speed slider as a command: posted clicks could not drag it, and SASPilotMenuAudit.py listed it as the main menu's last gap of that kind (2026-12-02).
	# The screen keeps the speed in iSpeed, set from the slider's stop in its handleInput, and the API has no setter for a slider's stop, so the slider is deleted and added again as the screen adds it, at the new stop. (Claude code Opus 5.5) -->
	replay = CvScreensInterface.replayScreen
	screen = replay.getScreen()
	if not screen.isActive():
		raise ValueError("the Replay screen is not open; 'SASPilotClient.py menugo to=replay_screen' opens it from the main menu")
	if "speed" in args:
		iSpeed = int(args["speed"])
		if iSpeed < 1 or iSpeed > replay.NUM_SLIDER_STOPS:
			raise ValueError("speed is 1 to %d" % replay.NUM_SLIDER_STOPS)
		replay.iSpeed = iSpeed
		screen.deleteWidget(replay.szSliderId)
		screen.addSlider(replay.szSliderId, replay.X_SLIDER, replay.Y_SLIDER, replay.W_SLIDER, replay.H_SLIDER, replay.iSpeed - 1, 0, replay.NUM_SLIDER_STOPS - 1, WidgetTypes.WIDGET_GENERAL, -1, -1, False)
		# <!-- custom: The screen shows the slider only while the replay plays (setPlaying), so a slider added while it is stopped is hidden again. (Claude code Opus 5.5) -->
		if not replay.bPlaying:
			screen.hide(replay.szSliderId)
	return {"speed": replay.iSpeed, "stops": replay.NUM_SLIDER_STOPS, "secondsPerTurn": replay.TIME_STEP[replay.iSpeed - 1], "playing": bool(replay.bPlaying)}


def _halloffameType(getter, iCount, iIndex):
	# <!-- custom: An id the replay stores as an XML type, or None where it is out of range, as a replay from another mod can be; the screen shows Unknown there (advc.106i). (Claude code Opus 5.5) -->
	if iIndex < 0 or iIndex >= iCount:
		return None
	return getter(iIndex).getType()


# <!-- custom: The Hall of Fame's filter boxes: the argument, the screen's attribute, and the info getters a type is read from (2026-12-03). (Claude code Opus 5.5) -->
_HOF_FILTERS = (
	("leader", "iLeaderFilter", "LEADER_", gc.getLeaderHeadInfo, gc.getNumLeaderHeadInfos),
	("victory", "iVictoryFilter", "VICTORY_", gc.getVictoryInfo, gc.getNumVictoryInfos),
	("handicap", "iHandicapFilter", "HANDICAP_", gc.getHandicapInfo, gc.getNumHandicapInfos),
	("worldsize", "iWorldFilter", "WORLDSIZE_", gc.getWorldInfo, gc.getNumWorldInfos),
	("era", "iEraFilter", "ERA_", gc.getEraInfo, gc.getNumEraInfos),
	("speed", "iSpeedFilter", "GAMESPEED_", gc.getGameSpeedInfo, gc.getNumGameSpeedInfos))
# <!-- custom: By the screen's own names; was a tuple in the same order as its values, which a reorder would have broken silently (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
_HOF_SORTS = {"normalized": CvHallOfFameScreen.SORT_BY_NORMALIZED_SCORE, "date": CvHallOfFameScreen.SORT_BY_FINISH_DATE, "score": CvHallOfFameScreen.SORT_BY_GAME_SCORE}
_HOF_ATTRIBUTES = ("iLeaderFilter", "iHandicapFilter", "iWorldFilter", "iClimateFilter", "iSeaLevelFilter", "iEraFilter", "iSpeedFilter", "iVictoryFilter", "iMultiplayerFilter", "iSortBy")


def cmd_halloffame(args):
	# <!-- custom: The main menu's Hall of Fame as data (the user, 2026-12-01: everything the menu offers should be reachable); before, an agent saw it only in a screenshot. (Claude code Opus 5.5) -->
	# <!-- custom: The filter boxes as arguments, applied to the open screen too, as the user asked on 2026-12-03 to read and choose the Hall of Fame's boxes from the command line.
	# Python cannot set a box's selection, and SASPilotUI's 'uipress choice=', which rebuilds a box, needs its UI recorder, which waits for a game; so the screen's own drawDropDowns, moved out of interfaceScreen for this, draws the boxes from the filters, and isDisplayed and sortValue filter and order the rows, as the table does. (Claude code Opus 5.5) -->
	screen = CvScreensInterface.hallOfFameScreen
	bOpen = screen.getScreen().isActive()
	# <!-- custom: Every argument is checked before the screen changes: the first draft set each filter as it read it, so a bad later one left the earlier ones set, on an open screen out of step with its boxes (Codex's review, 2026-12-03). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	wanted = {}
	for (szArg, szAttribute, szPrefix, getter, counter) in _HOF_FILTERS:
		if szArg in args:
			# <!-- custom: sas-ci-string-compare-exemption: a value typed on the command line. (Claude code Opus 5.5) -->
			if str(args[szArg]).lower() == "all":
				wanted[szAttribute] = -1
			else:
				wanted[szAttribute] = saspilot._typedIndex(str(args[szArg]), szPrefix, counter(), getter)
	if "sort" in args:
		if not _HOF_SORTS.has_key(args["sort"]):
			raise ValueError("sort is %s" % ", ".join(_HOF_SORTS.keys()))
		wanted["iSortBy"] = _HOF_SORTS[args["sort"]]
	# <!-- custom: Both kinds of game unless multiplayer= names one, as before, while the open screen always shows one kind, its Single/Multiplayer box. (Claude code Opus 5.5) -->
	if "multiplayer" in args:
		wanted["iMultiplayerFilter"] = int(bool(int(args["multiplayer"])))
	saved = {}
	for szAttribute in _HOF_ATTRIBUTES:
		saved[szAttribute] = getattr(screen, szAttribute, None)
	try:
		if not bOpen:
			for szAttribute in _HOF_ATTRIBUTES:
				setattr(screen, szAttribute, -1)
			screen.iSortBy = CvHallOfFameScreen.SORT_BY_NORMALIZED_SCORE
		for (szAttribute, iValue) in wanted.items():
			setattr(screen, szAttribute, iValue)
		(games, filters) = _halloffameRows(screen)
		if bOpen:
			screen.drawDropDowns(screen.getScreen())
			screen.drawContents()
			# <!-- custom: The table's own order, read back from its rows, as it breaks ties by the shown leader and civilization text, where the reply alone would use the replay's index (Codex's review); its unused rows hold an empty name. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			ranks = {}
			for (iRank, entry) in enumerate(screen.infoList):
				(szName, iReplay) = (entry[1], entry[10])
				if szName != "" and not ranks.has_key(iReplay):
					ranks[iReplay] = iRank
			games = [(ranks.get(iGame, len(ranks)), iGame, row) for (iSortValue, iGame, row) in games]
	except:
		# <!-- custom: A failure puts the screen's filters back as they were, and an open screen's boxes and table with them. (Claude code Opus 5.5) -->
		_restoreHalloffame(screen, saved)
		if bOpen:
			screen.drawDropDowns(screen.getScreen())
			screen.drawContents()
		raise
	# <!-- custom: A closed screen keeps what it had, as its filters are reset when it opens; an open one keeps the new ones, which its boxes now show. (Claude code Opus 5.5) -->
	if not bOpen:
		_restoreHalloffame(screen, saved)
	games.sort()
	return {"count": len(games), "screenOpen": bool(bOpen), "filters": filters, "games": [row for (iOrder, iGame, row) in games]}


def _restoreHalloffame(screen, saved):
	for szAttribute in _HOF_ATTRIBUTES:
		if saved[szAttribute] is None:
			if hasattr(screen, szAttribute):
				delattr(screen, szAttribute)
		else:
			setattr(screen, szAttribute, saved[szAttribute])


def _halloffameRows(screen):
	# <!-- custom: The finished games the screen's filters let through, by its own isDisplayed and sortValue, with the filters as XML types; a multiplayer filter of -1 lets both kinds through, which the screen itself never does. (Claude code Opus 5.5) -->
	hallOfFame = CyHallOfFameInfo()
	hallOfFame.loadReplays()
	games = []
	iMultiplayer = screen.iMultiplayerFilter
	try:
		for iGame in range(hallOfFame.getNumGames()):
			replayInfo = hallOfFame.getReplayInfo(iGame)
			if iMultiplayer == -1:
				screen.iMultiplayerFilter = int(bool(replayInfo.isMultiplayer()))
			if not screen.isDisplayed(replayInfo):
				continue
			row = screen.collectReplayRow(replayInfo)
			iSortValue = screen.sortValue(row)
			row["leader"] = _halloffameType(gc.getLeaderHeadInfo, gc.getNumLeaderHeadInfos(), row["leader"])
			row["civ"] = _halloffameType(gc.getCivilizationInfo, gc.getNumCivilizationInfos(), row["civ"])
			row["victory"] = _halloffameType(gc.getVictoryInfo, gc.getNumVictoryInfos(), row["victory"])
			row["handicap"] = _halloffameType(gc.getHandicapInfo, gc.getNumHandicapInfos(), row["handicap"])
			row["worldSize"] = _halloffameType(gc.getWorldInfo, gc.getNumWorldInfos(), row["worldSize"])
			row["era"] = _halloffameType(gc.getEraInfo, gc.getNumEraInfos(), row["era"])
			row["gameSpeed"] = _halloffameType(gc.getGameSpeedInfo, gc.getNumGameSpeedInfos(), row["gameSpeed"])
			games.append((iSortValue, iGame, row))
	finally:
		screen.iMultiplayerFilter = iMultiplayer
	filters = {"sort": [szSort for (szSort, iSort) in _HOF_SORTS.items() if iSort == screen.iSortBy][0], "multiplayer": None}
	if iMultiplayer != -1:
		filters["multiplayer"] = bool(iMultiplayer)
	for (szArg, szAttribute, szPrefix, getter, counter) in _HOF_FILTERS:
		filters[szArg] = _halloffameType(getter, counter(), getattr(screen, szAttribute)) or "all"
	return (games, filters)
