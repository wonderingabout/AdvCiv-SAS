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

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


def _victoryValue(loopTeam, szKind, iArg):
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if szKind == "score":
		return gc.getGame().getTeamScore(loopTeam.getID())
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if szKind == "population":
		return loopTeam.getTotalPopulation()
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if szKind == "land":
		return loopTeam.getTotalLand()
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if szKind == "project":
		return loopTeam.getProjectCount(iArg)
	return loopTeam.getBuildingClassCount(iArg)


def _victoryBestMet(iTeam, szKind, iArg=-1):
	# <!-- custom: The tab's 'best' column: the met team, not ours, with the highest value; None when no met team has any.
	# A value kind rather than a lambda, as AGENTS.md avoids closures in Civ4 Python. (Claude code Opus 5.5) -->
	team = gc.getTeam(iTeam)
	iBest = -1
	best = 0
	for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
		loopTeam = gc.getTeam(iLoopTeam)
		if iLoopTeam != iTeam and loopTeam.isAlive() and not loopTeam.isMinorCiv() and not loopTeam.isBarbarian() and team.isHasMet(iLoopTeam):
			value = _victoryValue(loopTeam, szKind, iArg)
			if value > best:
				best = value
				iBest = iLoopTeam
	if iBest == -1:
		return None
	return {"team": gc.getTeam(iBest).getName(), "teamId": iBest, "value": best}


def _victoryCultureCities(screenObject, iTeam, victory):
	return [{"city": c[1].getName(), "culture": c[0], "turnsLeft": c[2]} for c in screenObject.getListCultureCities(iTeam, victory)]


_HELP["victory"] = "The Victory screen's Victories tab, per victory still valid: Time (turns left, our score and the best met team's), Conquest (rivals left, met, our vassals), Domination (the population and land shares needed, ours, the best met team's), Cultural (Legendary cities needed and their culture, our best cities' culture and turns to it, and the best met team's seen cities), Space Race (each part needed, ours and the best met team's, and launched: each met team's ship in flight, ours included, with arrivesInTurns for ours or without fog; 'todo' lists them too as spaceshipsLaunched). The tab's percentages divide by the whole world, unmet players included, so 'world' gives what they imply: the world's population and land plots, and the population held by everyone but us. Vote sources are in 'world'. args: player."


def cmd_victory(args):
	# <!-- custom: The user's follow-up after the Settings tab (2026-11-15).
	# Follows CvVictoryScreen.showVictoryConditionScreen; the culture rows reuse its getListCultureCities, which lists only cities the active team has seen (advc.001d). (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	iTeam = player.getTeam()
	team = gc.getTeam(iTeam)
	g = gc.getGame()
	import GameUtil
	screenObject = CvScreensInterface.victoryScreen
	iTotalPop = g.getTotalPopulation()
	iLandPlots = gc.getMap().getLandPlots()
	iRivals = 0
	iMet = 0
	iVassals = 0
	for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
		loopTeam = gc.getTeam(iLoopTeam)
		if iLoopTeam != iTeam and loopTeam.isAlive() and not loopTeam.isMinorCiv() and not loopTeam.isBarbarian():
			iRivals += 1
			if team.isHasMet(iLoopTeam):
				iMet += 1
			if loopTeam.isVassal(iTeam):
				iVassals += 1
	# <!-- custom: Our share of world population and land is our total over the world's, which counts unmet players: so the world totals, and the population everyone but us holds, are public even before contact. (Claude code Opus 5.5) -->
	world = {"population": iTotalPop, "landPlots": iLandPlots, "ourPopulation": team.getTotalPopulation(), "populationNotOurs": iTotalPop - team.getTotalPopulation(), "ourLand": team.getTotalLand()}
	victories = []
	for iVictory in range(gc.getNumVictoryInfos()):
		if not g.isVictoryValid(iVictory):
			continue
		victory = gc.getVictoryInfo(iVictory)
		row = {"victory": victory.getType()}
		if victory.isEndScore() or victory.isTargetScore():
			row["score"] = g.getTeamScore(iTeam)
			row["bestMetScore"] = _victoryBestMet(iTeam, "score")
			if victory.isEndScore() and g.getMaxTurns() > g.getElapsedGameTurns():
				row["turnsLeft"] = g.getMaxTurns() - g.getElapsedGameTurns()
			if victory.isTargetScore() and g.getTargetScore() != 0:
				row["targetScore"] = g.getTargetScore()
		if victory.isConquest():
			row["rivalsLeft"] = iRivals
			row["rivalsMet"] = iMet
			row["ourVassals"] = iVassals
		if g.getAdjustedPopulationPercent(iVictory) > 0:
			bestPop = _victoryBestMet(iTeam, "population")
			if bestPop is not None:
				bestPop["percent"] = bestPop["value"] * 100.0 / max(1, iTotalPop)
			row["populationPercentNeeded"] = g.getAdjustedPopulationPercent(iVictory)
			row["ourPopulationPercent"] = team.getTotalPopulation() * 100.0 / max(1, iTotalPop)
			row["bestMetPopulation"] = bestPop
		if g.getAdjustedLandPercent(iVictory) > 0:
			bestLand = _victoryBestMet(iTeam, "land")
			if bestLand is not None:
				bestLand["percent"] = bestLand["value"] * 100.0 / max(1, iLandPlots)
			row["landPercentNeeded"] = g.getAdjustedLandPercent(iVictory)
			row["ourLandPercent"] = team.getTotalLand() * 100.0 / max(1, iLandPlots)
			row["bestMetLand"] = bestLand
		if victory.getReligionPercent() > 0:
			row["religionPercentNeeded"] = victory.getReligionPercent()
			row["religions"] = [{"religion": gc.getReligionInfo(i).getType(), "percent": g.calculateReligionPercent(i), "ourHolyCity": bool(team.hasHolyCity(i))} for i in range(gc.getNumReligionInfos()) if g.getReligionGameTurnFounded(i) >= 0]
		if victory.getCityCulture() != CultureLevelTypes.NO_CULTURELEVEL and victory.getNumCultureCities() > 0:
			iThreshold = GameUtil.getCultureThreshold(victory.getCityCulture())
			row["cultureCitiesNeeded"] = victory.getNumCultureCities()
			row["cultureLevel"] = gc.getCultureLevelInfo(victory.getCityCulture()).getType()
			row["cultureThreshold"] = iThreshold
			row["ourCultureCities"] = _victoryCultureCities(screenObject, iTeam, victory)
			# <!-- custom: As the tab picks it (K-Mod): the met team whose best seen cities, each capped at the threshold, hold the most culture. (Claude code Opus 5.5) -->
			iBestTeam = -1
			iBestTotal = 0
			for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
				loopTeam = gc.getTeam(iLoopTeam)
				if iLoopTeam != iTeam and loopTeam.isAlive() and not loopTeam.isMinorCiv() and not loopTeam.isBarbarian() and team.isHasMet(iLoopTeam):
					iTotal = 0
					for c in screenObject.getListCultureCities(iLoopTeam, victory):
						iTotal += min(c[0], iThreshold)
					if iTotal >= iBestTotal:
						iBestTotal = iTotal
						iBestTeam = iLoopTeam
			row["bestMetCultureCities"] = None
			if iBestTeam != -1:
				row["bestMetCultureCities"] = {"team": gc.getTeam(iBestTeam).getName(), "teamId": iBestTeam, "cities": _victoryCultureCities(screenObject, iBestTeam, victory)}
		parts = []
		for iProject in range(gc.getNumProjectInfos()):
			info = gc.getProjectInfo(iProject)
			if info.getVictoryThreshold(iVictory) > 0:
				parts.append({"project": info.getType(), "needed": info.getVictoryThreshold(iVictory), "minimum": info.getVictoryMinThreshold(iVictory), "ours": team.getProjectCount(iProject), "bestMet": _victoryBestMet(iTeam, "project", iProject)})
		if parts:
			row["spaceParts"] = parts
			row["launched"] = saspilot._launchedSpaceships(args, iTeam, iVictory)
		buildings = []
		for iClass in range(gc.getNumBuildingClassInfos()):
			if gc.getBuildingClassInfo(iClass).getVictoryThreshold(iVictory) > 0:
				buildings.append({"buildingClass": gc.getBuildingClassInfo(iClass).getType(), "needed": gc.getBuildingClassInfo(iClass).getVictoryThreshold(iVictory), "ours": team.getBuildingClassCount(iClass), "bestMet": _victoryBestMet(iTeam, "buildingClass", iClass)})
		if buildings:
			row["buildings"] = buildings
		victories.append(row)
	return {"victories": victories, "world": world, "turn": g.getGameTurn()}


def _launchable(iTeam, data):
	# <!-- custom: What the Launch button and the launch confirmation require together: the screen's canLaunch, a game still on (launchLaunchPopup) and the victory's conditions met now (CvDLLWidgetData::doLaunch's testVictory).
	# The screen's flag alone stayed true after the game ended and is cached when project counts change, so 'launch' said it opened a confirmation the DLL then dropped (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	g = gc.getGame()
	return data["canLaunch"] and g.getGameState() == GameStateTypes.GAMESTATE_ON and g.isVictoryValid(data["victory"]) and g.testVictory(data["victory"], iTeam)


_HELP["spaceship"] = "The Spaceship screen for our team, read through the screen's own collector (collectSpaceshipData in CvSpaceShipScreen.py): per part in the screen's order, built of the team's maximum, the minimum needed to launch (required), how many cities are building it (inProduction), done (built reaches required, the screen's green), and canBuild (the screen greys a part whose tech or prerequisite projects are missing); then canLaunch (the screen's rule, plus a game still on and the victory's conditions met now, as the Launch button checks), with the screen's success chance (successPercent) and travel time (travelTurns) beside the Launch button, or once launched arrivesInTurns and successPercent; landed after arrival. 'launch' launches; 'victory' compares the parts with the best met team's. args: player."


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


_HELP["launch"] = "Launch our spaceship, as the Spaceship screen's Launch button does: it opens the game's own confirmation (BUTTONPOPUP_LAUNCH), which SASPilot holds, and returns what that popup shows: successPercent, travelTurns, arrivalTurn and arrivalDate; 'answer id=<id> button=LAUNCH' launches, NOT_NOW declines. Refused unless 'spaceship' says canLaunch. args: none."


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
