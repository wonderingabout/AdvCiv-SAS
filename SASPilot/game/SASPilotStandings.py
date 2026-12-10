# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotStandings: how the players stand against each other and the world, as the Victory screen, the Info screen and the World Advisor show it: scores, demographics and statistics, the timeline and top civilizations, the game settings, the world's state and its environment, and the Info screen's history graphs ('graph kind=history').
# Split from SASPilotCore.py on 2026-11-28, as the user and Codex had agreed after the techs; the user liked the name. _launchedSpaceships stays in SASPilotCore.py, as 'todo' reads it too; helpers other files share are reached as saspilot.
# SASPilotCore.py loads it from beside itself, again whenever it changes, and adds its commands and help. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *
# <!-- custom: re reads the timeline's text; CvScreenEnums and CvScreensInterface reach the screens whose own collectors these commands read; getInfoTypeOrFail looks up required types.
# All stay imported in SASPilotCore.py too, whose other commands use them. (Claude code Opus 5.5) -->
import re
import CvScreenEnums
import CvScreensInterface
from SASUtils import getInfoTypeOrFail

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


# <!-- custom: Read the Info screen's completed-turn series without opening it.
# CvInfoScreen's partial score rule allows the public score once enough turns have passed since contact, while the other series require visible demographics. (GPT-6.1-Sol) -->
_HISTORY_GETTERS = {
	"score": "getScoreHistory", "economy": "getEconomyHistory", "industry": "getIndustryHistory",
	"agriculture": "getAgricultureHistory", "power": "getPowerHistory",
	"culture": "getCultureHistory", "espionage": "getEspionageHistory",
}


def _historyStart(player, other, metric, first, current, fog, partial):
	if not fog or other.getTeam() == player.getTeam():
		return first
	team = gc.getTeam(player.getTeam())
	if not team.isHasMet(other.getTeam()):
		return None
	if player.canSeeDemographics(other.getID()):
		return first
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if metric != "score":
		return None
	if player.hasEverSeenDemographics(other.getID()):
		return first
	met = team.getHasMetTurn(other.getTeam())
	# <!-- custom: The Info Screen's own rule (advc.091) rather than its 5 turns copied here (the user, 2026-11-29). (Claude code Opus 5.5) -->
	import CvInfoScreen
	if partial and CvInfoScreen.isPartialScoreKnown(current, met):
		return max(first, met)
	return None


def _historyGraph(args, result):
	# <!-- custom: BUG's advisor options say whether the score graph shows partial scores, as the Info Screen's graph does; imported here as only this command needs them. (Claude code Opus 5.5) -->
	from BugCore import game as bug
	metric = args.get("metric", "score")
	if metric not in _HISTORY_GETTERS:
		raise ValueError("history metric must be " + ", ".join(sorted(_HISTORY_GETTERS)))
	game = gc.getGame()
	first = game.getStartTurn()
	current = game.getGameTurn()
	start = max(first, int(args.get("start", first)))
	end = min(current - 1, int(args.get("end", current - 1)))
	viewer = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, viewer, "history")
	fog = saspilot._fogTeam(args) >= 0 and game.getGameState() != GameStateTypes.GAMESTATE_OVER
	partial = bug.Advisors.isPartialScoreGraphs()
	series = []
	for i in range(gc.getMAX_CIV_PLAYERS()):
		player = gc.getPlayer(i)
		if not player.isEverAlive() or player.isBarbarian():
			continue
		visible = _historyStart(viewer, player, metric, first, current, fog, partial)
		if visible is None:
			continue
		getValue = getattr(player, _HISTORY_GETTERS[metric])
		points = []
		for turn in range(max(start, visible), end + 1):
			value = 0
			if player.getScoreHistory(turn):
				value = getValue(turn)
			points.append([turn, value])
		series.append({"player": i, "name": player.getName(), "points": points})
	result.update({"metric": metric, "start": start, "end": end, "series": series})
	return result


_HELP["world"] = (
	"What every player can know about the world, met or not, as the Info screen's Top 5 Cities / Wonders tab shows it:",
	"Each world wonder built with its year (negative BC, as the tab dates it) and turn (-1 when several turns share the year), and its owner and city only where the tab names them (our team, a player met, or a city seen, otherwise null).",
	"National and team wonders of our team and of met players in cities seen.",
	"Every project built with its turn, copy number and city, its team named once met.",
	"The wonders and projects under construction the tab lists (beingBuilt: ours, and a rival's in a city we may investigate with espionage), each with its kind (world, national or project).",
	"The five top cities by the tab's own ranking with size, founding turn and world wonders, named with their owner only once seen, and from their wonders what a player can work out: the owner the Wonders list gives one of them (ownerFromWonders), the religions whose holy city it is (a shrine), and foundedAtStart (a capital, so each is another civilization).",
	"How many rivals are alive against how many we have met (the Victory screen's Rivals left).",
	"Each founded religion's turn and world influence with its holy city and leader once seen, each corporation's headquarters once seen.",
	"Each vote source, whether its building stands, its builder once met, its religion and total votes, the turns to its next vote (0: at the end of this turn), and the votes held before it elects a Secretary-General or Pope again (0: at that next vote), who chooses the resolutions put to the vote.",
	"The rival averages in 'demographics' count unmet rivals too.",
	"args: player.",
)


def cmd_world(args):
	# <!-- custom: The user's point at turn 120 of a SAS48 island autoplay (2026-11-15): with only 2 of the rivals met, the Wonders tab still dated 20 wonders built by "Unknown" owners and the Top 5 Cities showed four unknown cities' sizes, founding dates and wonders.
	# Public intelligence a player has, which no command read.
	# Follows CvInfoScreen's tests. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	team = gc.getTeam(player.getTeam())
	iTeam = player.getTeam()
	# <!-- custom: Read through the Info screen's own collectors since 2026-11-29 (collectWonderRows, collectTopCityRows, collectTopCityWonders, isWonderCityShown), on a copy of the screen set to the player as 'demographics' does: this command had copied the tab's rules and left out the wonders under construction the tab lists (ours, and a rival's in a city we may investigate). See KI#1114. (Claude code Opus 5.5) -->
	import copy
	# <!-- custom: Under fog only our own team, and nothing revealed: another team's perspective would show what it builds, and a finished game's reveal-all would name cities the copy kept hidden (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	saspilot._requireOwnTeamUnderFog(args, player, "world")
	view = copy.copy(CvScreensInterface.infoScreen)
	view.setPerspective(player.getID())
	bFogOff = saspilot._fogTeam(args) < 0
	view.bRevealAll = view.bRevealAll and bFogOff
	view.bRevealDebug = view.bRevealDebug and bFogOff
	beingBuilt = []
	lists = {}
	for (szKind, szMode, getInfo) in (("world", view.szWDM_WorldWonder, gc.getBuildingInfo), ("national", view.szWDM_NatnlWonder, gc.getBuildingInfo), ("project", view.szWDM_Project, gc.getProjectInfo)):
		(aBeing, aBuilt) = view.collectWonderRows(szMode)
		lists[szKind] = aBuilt
		for (iType, szCiv, pCity, iOwner) in aBeing:
			szCity = None
			if view.isWonderCityShown(pCity):
				szCity = pCity.getName()
			beingBuilt.append({"kind": szKind, "type": getInfo(iType).getType(), "owner": gc.getPlayer(iOwner).getName(), "ownerId": iOwner, "city": szCity})
	wonders = []
	# <!-- custom: turn is the tab's Turn column, from the year, -1 when several turns share it, as the collector gives it. (Claude code Opus 5.5) -->
	for (iYear, iType, bKnown, szCiv, pCity, iOwner, iTurn) in lists["world"]:
		# <!-- custom: As the tab's list does (advc.001d): the owner is named for our team, a player met or a city seen, as its borders' colour tells whose it is; the city only once seen. (Claude code Opus 5.5) -->
		entry = {"wonder": gc.getBuildingInfo(iType).getType(), "year": iYear, "turn": iTurn, "owner": None, "city": None}
		if bKnown:
			entry["owner"] = gc.getPlayer(iOwner).getName()
			entry["ownerId"] = iOwner
		if view.isWonderCityShown(pCity):
			entry["city"] = pCity.getName()
		wonders.append(entry)
	wonders.sort(lambda a, b: cmp(a["year"], b["year"]))
	# <!-- custom: The tab's National Wonders mode (the user's follow-up): national and team wonders of our team, and of a met player only in a city we have seen, so these are not public like world wonders. (Claude code Opus 5.5) -->
	nationalWonders = []
	for (iYear, iType, bKnown, szCiv, pCity, iOwner, iTurn) in lists["national"]:
		szCity = None
		if view.isWonderCityShown(pCity):
			szCity = pCity.getName()
		nationalWonders.append({"wonder": gc.getBuildingInfo(iType).getType(), "year": iYear, "turn": iTurn, "owner": gc.getPlayer(iOwner).getName(), "city": szCity})
	# <!-- custom: The tab's Projects mode: every project any team has built is listed, its team named only for ours or a met one, with the year and city the DLL saved since KI#1017.3; so a mod-mod's early project shows up even from players not met. (Claude code Opus 5.5) -->
	projects = []
	# <!-- custom: copy is the team's copy number, as the replay message and the tab give it. See KI#1017.3. (Claude code Opus 5.5) -->
	for (iYear, iType, bKnown, szCiv, pCity, iOwner, iTurn, iCopy, szLostCity) in lists["project"]:
		builder = None
		if bKnown:
			builder = gc.getTeam(gc.getPlayer(iOwner).getTeam()).getName()
		# <!-- custom: The year and city since the DLL saves each completion; the year is None for a project given without one, such as by WorldBuilder, and the city only once seen and while it stands. See KI#1017.3. (Claude code Opus 5.5) -->
		szCity = None
		# <!-- custom: Not for a team not met, as the tab shows it (Codex's review). See KI#1017.3. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if bKnown and view.isWonderCityShown(pCity):
			szCity = pCity.getName()
		# <!-- custom: A city since lost, by its name at completion, as the tab shows it; cityLost says so. See KI#1017.3. (Claude code Opus 5.5) -->
		bCityLost = False
		if szCity is None and bKnown and szLostCity:
			szCity = szLostCity
			bCityLost = True
		projects.append({"project": gc.getProjectInfo(iType).getType(), "builder": builder, "year": iYear, "turn": iTurn, "city": szCity, "cityLost": bCityLost, "copy": iCopy})
	topCities = []
	for (pCity, iValue, bNamed) in view.collectTopCityRows():
		row = {"population": pCity.getPopulation(), "founded": pCity.getGameTurnFounded(), "wonders": [gc.getBuildingInfo(i).getType() for i in view.collectTopCityWonders(pCity)], "name": None, "owner": None}
		if bNamed:
			row["name"] = pCity.getName()
			row["owner"] = gc.getPlayer(pCity.getOwner()).getName()
		topCities.append(row)
	# <!-- custom: The user hoped a top city's name would tell an unmet rival's civilization; it does not: unseen cities show "UNKNOWN", and AdvCiv (advc.001d) even dropped BtS's naming of a met player's unseen city.
	# Its wonder icons still tell what a player can work out from the two public lists: a wonder the Wonders tab gives an owner names the top city's owner (at turn 120 of the SAS48 islands save, the Natya Shastra made the third an unseen Maya city); a shrine marks a religion's holy city; a city founded on the start turn is a capital, so each is another civilization. (Claude code Opus 5.5) -->
	# <!-- custom: By player ID, not name: in the same save the Settings tab listed a second, unmet Pacal II of Maya beside the met one, as random setups can repeat a leader or civilization. (Claude code Opus 5.5) -->
	wonderOwners = {}
	for entry in wonders:
		if entry["owner"] is not None:
			wonderOwners[entry["wonder"]] = entry["ownerId"]
	iStartTurn = gc.getGame().getStartTurn()
	for row in topCities:
		row["foundedAtStart"] = row["founded"] == iStartTurn
		row["holyCityOf"] = []
		inferred = []
		for szWonder in row["wonders"]:
			info = gc.getBuildingInfo(getInfoTypeOrFail(szWonder))
			iReligion = info.getHolyCity()
			if iReligion == -1:
				iReligion = info.getGlobalReligionCommerce()
			if iReligion != -1:
				row["holyCityOf"].append(gc.getReligionInfo(iReligion).getType())
			if row["owner"] is None and wonderOwners.has_key(szWonder) and wonderOwners[szWonder] not in inferred:
				inferred.append(wonderOwners[szWonder])
		row["ownerFromWonders"] = None
		if len(inferred) == 1:
			row["ownerFromWonders"] = {"id": inferred[0], "name": gc.getPlayer(inferred[0]).getName()}
	rivals =[gc.getPlayer(i) for i in range(gc.getMAX_CIV_PLAYERS()) if gc.getPlayer(i).isAlive() and not gc.getPlayer(i).isMinorCiv() and gc.getPlayer(i).getTeam() != iTeam]
	game = gc.getGame()
	# <!-- custom: The Policy Advisor's Religions and Corporations tabs, the user's next pointer at the same turn: every founded religion's date and world influence, which count unmet civs, but its holy city and leader only once the city is seen, as CvPolicyAdvisorScreen tests (advc.001d); likewise a corporation's headquarters. (Claude code Opus 5.5) -->
	religions = []
	for iReligion in range(gc.getNumReligionInfos()):
		iFounded = game.getReligionGameTurnFounded(iReligion)
		if iFounded < 0:
			continue
		row = {"religion": gc.getReligionInfo(iReligion).getType(), "foundedTurn": iFounded, "influencePercent": game.calculateReligionPercent(iReligion), "holyCity": None, "leader": None}
		holy = game.getHolyCity(iReligion)
		if not holy.isNone() and holy.isRevealed(iTeam, False):
			row["holyCity"] = holy.getName()
			row["leader"] = gc.getPlayer(holy.getOwner()).getName()
		religions.append(row)
	corporations = []
	for iCorporation in range(gc.getNumCorporationInfos()):
		iFounded = game.getCorporationGameTurnFounded(iCorporation)
		if iFounded < 0:
			continue
		row = {"corporation": gc.getCorporationInfo(iCorporation).getType(), "foundedTurn": iFounded, "headquarters": None, "owner": None}
		hq = game.getHeadquarters(iCorporation)
		if not hq.isNone() and hq.isRevealed(iTeam, False):
			row["headquarters"] = hq.getName()
			row["owner"] = gc.getPlayer(hq.getOwner()).getName()
		corporations.append(row)
	# <!-- custom: The Victory screen's diplomatic rows and Resolutions tab: whether each vote building stands, its builder only when met ("Built by An Unknown Civilization" otherwise, which raised KI#118.2 before its fix), the vote source's religion, and its total votes, which grow with that religion's or the world's population, met or not. (Claude code Opus 5.5) -->
	voteSources = []
	for iSource in range(gc.getNumVoteSourceInfos()):
		row = {"voteSource": gc.getVoteSourceInfo(iSource).getType(), "built": False, "builder": None, "religion": saspilot._typeOrNone(gc.getReligionInfo, game.getVoteSourceReligion(iSource))}
		for iBuilding in range(gc.getNumBuildingInfos()):
			if gc.getBuildingInfo(iBuilding).getVoteSourceType() != iSource:
				continue
			iClass = gc.getBuildingInfo(iBuilding).getBuildingClassType()
			for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
				loopTeam = gc.getTeam(iLoopTeam)
				if loopTeam.isAlive() and not loopTeam.isBarbarian() and loopTeam.getBuildingClassCount(iClass) > 0:
					row["built"] = True
					if iLoopTeam == iTeam or team.isHasMet(iLoopTeam):
						row["builder"] = loopTeam.getName()
		bActive = game.isDiploVote(iSource)
		if bActive:
			# <!-- custom: Match Victory Members' election weight.
			# Some resolutions vote by cities or civilizations instead of population, so taking the maximum mixes different ballots.
			# Keep the public total and list only known members under fog. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			aiVotes = [i for i in range(gc.getNumVoteInfos()) if gc.getVoteInfo(i).isVoteSourceType(iSource)]
			iElection = -1
			for iVote in aiVotes:
				if gc.getVoteInfo(iVote).isSecretaryGeneral():
					iElection = iVote
					break
			iSecretary = -1
			if iElection >= 0:
				iSecretary = game.getSecretaryGeneral(iSource)
				row["totalVotes"] = game.countPossibleVote(iElection, iSource)
			else:
				row["totalVotes"] = max([0] + [game.countPossibleVote(iVote, iSource) for iVote in aiVotes])
			bFog = saspilot._fogTeam(args) >= 0
			members = []
			for iPlayer in range(gc.getMAX_CIV_PLAYERS()):
				member = gc.getPlayer(iPlayer)
				if not member.isAlive() or not member.isVotingMember(iSource):
					continue
				if bFog and member.getTeam() != iTeam and not team.isHasMet(member.getTeam()):
					continue
				iVotes = None
				if iElection >= 0:
					iVotes = member.getVotes(iElection, iSource)
				entry = {"player": iPlayer, "name": member.getName(), "votes": iVotes, "status": member.isFullMember(iSource) and "full" or "voting"}
				if member.getTeam() == iSecretary:
					entry["status"] = "secretaryGeneral"
				members.append(entry)
			members.sort(lambda a, b: cmp(b["votes"], a["votes"]))
			row["members"] = members
			# <!-- custom: When the next vote is held and the next Secretary-General or Pope chosen, as the Victory screen's Members tab says: the U.N.'s chair was Ramesses II's team at turn 387 of the ASOKA save, and nothing told when we could hope to propose resolutions ourselves (rare diplomacy playtest, 2026-12-05). (Claude code Opus 5.5) -->
			row["turnsToNextVote"] = game.getVoteTimer(iSource)
			if game.canHaveSecretaryGeneral(iSource):
				# <!-- custom: Counted in votes, not turns, as CvGame::doVoteSelection lowers it at each vote (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				row["votesBeforeNextElection"] = game.getSecretaryGeneralTimer(iSource)
		# <!-- custom: The Victory screen's Resolutions tab rows (CvVictoryScreen.drawResolutionTable): each resolution the source can choose, a diplomatic victory only while that victory is valid (advc.178), with the votes required and possible while the source is active, and whether it passed; an inactive source keeps its resolutions and outcomes, as the tab does.
		# The 2026-11-22 tab audit found no command for them: 'world' gave the members only. See KI#1110. (Claude code Opus 5.5) -->
		if bActive or row["built"]:
			resolutions = []
			for iVote in range(gc.getNumVoteInfos()):
				info = gc.getVoteInfo(iVote)
				if not info.isVoteSourceType(iSource) or not game.isChooseElection(iVote) or (info.isVictory() and not game.isDiploVictoryValid()):
					continue
				entry = {"resolution": info.getType(), "passed": bool(game.isVotePassed(iVote))}
				if bActive:
					iPossible = game.countPossibleVote(iVote, iSource)
					if iPossible <= 0:
						continue
					entry["required"] = game.getVoteRequired(iVote, iSource)
					entry["total"] = iPossible
				resolutions.append(entry)
			row["resolutions"] = resolutions
		voteSources.append(row)
	return {"wonders": wonders, "beingBuilt": beingBuilt, "topCities": topCities, "rivalsAlive": len(rivals), "rivalsMet": len([p for p in rivals if team.isHasMet(p.getTeam())]), "religions": religions, "corporations": corporations, "voteSources": voteSources, "nationalWonders": nationalWonders, "projects": projects}


_HELP["timeline"] = (
	"The Info screen's Timeline tab as entries, newest first: the same filter, so only what the player may know: events of met players in plots revealed to us (era changes, first discoveries, Great People born, cities founded where we saw the owner, wars, wonders), plus the public announcements every player gets, religion and corporation foundings and world wonders, in their faraway-land form where the tab words them so.",
	"Each entry has its turn, date, text, kind (MAJOR_EVENT or CITY_FOUNDED), its player once met (else null) and public (a public announcement).",
	"since=<turn> keeps later turns, find=<text> entries whose text holds it (any case), public=1 only public announcements.",
	"'limit' (default 40) caps the list, 'total' counts every match.",
	"args: since, find, public, limit, player.",
)


def cmd_timeline(args):
	# <!-- custom: The user's follow-up after the public-information survey (2026-11-15): the Timeline shows met rivals' era changes, first discoveries and Great People, which no command read.
	# Uses CvInfoScreen.getTimelineRecords on a copy of the screen object set to our perspective, never reveal-all, so SASPilot and the tab share one filter and the open screen's own state and cache stay untouched.
	# A 2026-11-20 merge slip in that method broke this command and the tab alike. See KI#1101. (Claude code Opus 5.5) -->
	# <!-- custom: The screen's session settings, which getTimelineRecords reads, are set when the screen object is made since 2026-11-28: read only when it opened, this command failed in a session where the Info screen had not been opened. See KI#1101.2. (Claude code Opus 5.5) -->
	import copy
	player = saspilot._player(args)
	iTeam = player.getTeam()
	team = gc.getTeam(iTeam)
	view = copy.copy(CvScreensInterface.infoScreen)
	view.iActivePlayer = player.getID()
	view.pActivePlayer = player
	view.iActiveTeam = iTeam
	view.pActiveTeam = team
	view.bRevealAll = False
	# <!-- custom: The screen sets TEXT_TIMELINE_UNKNOWN_CITY in initText when it opens, not in __init__: the first run, with the Info screen never opened, failed on that attribute.
	# Calling initText then failed on X_EXIT, as it also sizes the layout, so only the one text the records need is set here, from the screen's own key. (Claude code Opus 5.5) -->
	view.TEXT_TIMELINE_UNKNOWN_CITY = CyTranslator().getText("TXT_KEY_SAS_INFO_TIMELINE_UNKNOWN_CITY", ())
	replayInfo = CyReplayInfo()
	replayInfo.createInfo(player.getID())
	kinds = {}
	for szName in ("REPLAY_MESSAGE_MAJOR_EVENT", "REPLAY_MESSAGE_CITY_FOUNDED", "REPLAY_MESSAGE_PLOT_OWNER_CHANGE"):
		eKind = getattr(ReplayMessageTypes, szName, None)
		if eKind is not None:
			kinds[int(eKind)] = szName[len("REPLAY_MESSAGE_"):]
	iSince = int(args.get("since", -1))
	szFind = args.get("find", "").lower()
	bPublicOnly = str(args.get("public", "0")) == "1"
	iLimit = int(args.get("limit", 40))
	entries = []
	iTotal = 0
	for iTurn, szDate, szText, eColor, iPlayer, eKind, bMet, bPublic in view.getTimelineRecords(replayInfo):
		if iTurn < iSince or (bPublicOnly and not bPublic) or (szFind and szText.lower().find(szFind) == -1):
			continue
		iTotal += 1
		if len(entries) >= iLimit:
			continue
		szPlayer = None
		# <!-- custom: The record carries the replay's own player even for an unmet one, whose name a player does not know, so it is named only once met. (Claude code Opus 5.5) -->
		if iPlayer > -1 and (bMet or gc.getPlayer(iPlayer).getTeam() == iTeam):
			szPlayer = gc.getPlayer(iPlayer).getName()
		entries.append({"turn": iTurn, "date": szDate, "text": szText, "kind": kinds.get(int(eKind), int(eKind)), "player": szPlayer, "public": bool(bPublic)})
	return {"entries": entries, "total": iTotal, "turn": gc.getGame().getGameTurn()}


# <!-- custom: The AI personality fields the Sevopedia's leader panel shows that most change a game (the user's point: Gandhi, Willem and Pacal do not make the same game as Montezuma, Boudica and Caesar). (Claude code Opus 5.5) -->
_PERSONALITY_FIELDS = (
	("totalWar", "getMaxWarRand"),
	("limitedWar", "getLimitedWarRand"),
	("dogpileWar", "getDogpileWarRand"),
	("makePeace", "getMakePeaceRand"),
	("nearbyWarPowerRatio", "getMaxWarNearbyPowerRatio"),
	("baseAttitude", "getBaseAttitude"),
	("peaceWeight", "getBasePeaceWeight"),
	("warmongerRespect", "getWarmongerRespect"),
	("wonders", "getWonderConstructRand"),
	("buildUnits", "getBuildUnitProb"),
	("razeCity", "getRazeCityProb"),
	("riskyAttacks", "getBaseAttackOddsChange"),
	("cultureVictory", "getCultureVictoryWeight"),
	("spaceVictory", "getSpaceVictoryWeight"),
	("conquestVictory", "getConquestVictoryWeight"),
	("dominationVictory", "getDominationVictoryWeight"),
	("diplomacyVictory", "getDiplomacyVictoryWeight"),
)


def _personality(eLeader):
	# <!-- custom: raw is the live XML value; rank is the panel's own 0-100 standing among all leaders from its predumped cache (SevoPediaLeaderCachePredumped), already inverted where a lower raw value means more of it, e.g. a lower iMaxWarRand means total war more often, so a higher rank always means more of what the field names.
	# The cache is keyed by leader index; CI's aip_predump_values.py checks it against the leader XML, and on 2026-11-15 all 4290 values matched the live game. (Claude code Opus 5.5) -->
	# <!-- custom: With Random Personalities, a leader plays with another's character, which the game hides, so naming its usual one would mislead: Gandhi may then be Montezuma inside (the user, 2026-12-04: do not just assume Gandhi is kind).
	# The favorites stay, as they go with the visible leader (CvPlayer::getFavoriteCivic) and the Details tab shows them (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	leaderInfo = gc.getLeaderHeadInfo(eLeader)
	favorites = {"favoriteCivic": saspilot._typeOrNone(gc.getCivicInfo, leaderInfo.getFavoriteCivic()), "favoriteReligion": saspilot._typeOrNone(gc.getReligionInfo, leaderInfo.getFavoriteReligion())}
	if gc.getGame().isOption(GameOptionTypes.GAMEOPTION_RANDOM_PERSONALITIES):
		return favorites
	import SevoPediaLeaderCachePredumped
	cached = SevoPediaLeaderCachePredumped.LEADERS_INFO_CACHED.get(eLeader, {})
	row = {}
	for szName, szGetter in _PERSONALITY_FIELDS:
		iRank = None
		if cached.has_key(szGetter):
			iRank = cached[szGetter][1]
		row[szName] = {"raw": getattr(leaderInfo, szGetter)(), "rank": iRank}
	row.update(favorites)
	return row


def _leaderFacts(eLeader):
	# <!-- custom: A leader's type, traits and AI personality, shared by settings' named leaders and its possibleLeaders, which first rebuilt the traits inline. (Claude code Opus 5.5) -->
	leaderInfo = gc.getLeaderHeadInfo(eLeader)
	return {"leader": leaderInfo.getType(), "traits": [gc.getTraitInfo(i).getType() for i in range(gc.getNumTraitInfos()) if leaderInfo.hasTrait(i)], "personality": _personality(eLeader)}


def _settingsCiv(eLeader, eCiv):
	# <!-- custom: A leader's traits and a civilization's unique units and buildings, as XML facts the Sevopedia shows anyone; None where the Settings tab does not tell which leader or civilization it is. (Claude code Opus 5.5) -->
	row = {"leader": None, "traits": None, "personality": None, "civilization": None, "uniqueUnits": None, "uniqueBuildings": None}
	if eLeader != -1:
		row.update(_leaderFacts(eLeader))
	if eCiv != -1:
		civ = gc.getCivilizationInfo(eCiv)
		row["civilization"] = civ.getType()
		row["uniqueUnits"] = []
		for iClass in range(gc.getNumUnitClassInfos()):
			eUnit = civ.getCivilizationUnits(iClass)
			if eUnit != -1 and eUnit != gc.getUnitClassInfo(iClass).getDefaultUnitIndex():
				row["uniqueUnits"].append(gc.getUnitInfo(eUnit).getType())
		row["uniqueBuildings"] = []
		for iClass in range(gc.getNumBuildingClassInfos()):
			eBuilding = civ.getCivilizationBuildings(iClass)
			if eBuilding != -1 and eBuilding != gc.getBuildingClassInfo(iClass).getDefaultBuildingIndex():
				row["uniqueBuildings"].append(gc.getBuildingInfo(eBuilding).getType())
	return row


_HELP["personalities"] = (
	"The leaders of this game side by side, ours first, then those met and alive: state religion, favorite religion and civic, and how each ranks among all leaders (0-100, higher means more of it).",
	"War odds, making peace, attitude, wonders, units, razing, risky attacks and each victory's weight, as 'settings' gives them with their raw values.",
	"With the Random Personalities option the ranks are null, as the game then hides who has whose character.",
	"args: player.",
)


def cmd_personalities(args):
	# <!-- custom: 'settings' holds the same values, one leader after another among all the game's settings, so comparing them took a script; a table reads at a glance. (Claude code Opus 5.5) -->
	import CvScreensInterface
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "the leaders met")
	met = CvScreensInterface.victoryScreen.collectSettingsPlayers(player.getID(), saspilot._revealDebug(args))["met"]
	fields = [szName for (szName, szGetter) in _PERSONALITY_FIELDS]
	rows = []
	for i in [player.getID()] + [i for i in met if gc.getPlayer(i).isAlive()]:
		p = gc.getPlayer(i)
		row = [i, gc.getLeaderHeadInfo(p.getLeaderType()).getType(), saspilot._typeOrNone(gc.getReligionInfo, p.getStateReligion())]
		personality = _personality(p.getLeaderType())
		row.extend([personality["favoriteReligion"], personality["favoriteCivic"]] + [personality.get(szName, {}).get("rank") for szName in fields])
		rows.append(row)
	return {"columns": ["id", "leader", "stateReligion", "favoriteReligion", "favoriteCivic"] + fields, "rows": rows, "randomPersonalities": bool(gc.getGame().isOption(GameOptionTypes.GAMEOPTION_RANDOM_PERSONALITIES))}


_HELP["settings"] = (
	"The Victory screen's Settings tab: the game being played.",
	"Our leader and civilization with traits, unique units and buildings, and whether we were chosen at random.",
	"Difficulty (ours, the game's, and the AI's under Rise and Fall).",
	"Map script, world size with the real grid, climate, sea level, non-default map options and the AI's land-heavy / naval-heavy reading of the map.",
	"Players ever alive and whether all or none were random.",
	"Starting era and turn, game speed.",
	"Game options, disabled victories, Aggressive AI, Advanced Start points, and in multiplayer its options, turn limit and city elimination.",
	"The mod build running and the builds the save was made with.",
	"Then the other players, eliminated ones met included, where the Foreign Diplomacy Advisor's Details tab shows the living ones: those met with ID, name, leader, civilization, traits and uniques, and, when the civilizations and leaders chosen at setup are known (advc.190c), those not met that were not random, with only the leader or the civilization when the other was random (then possibleLeaders with their traits, or possibleCivilizations, the picks the known half allows unless Lead Any Civ is on), and a count of fully random ones (unknownRivals).",
	"Every leader named comes with its AI personality as the Sevopedia's leader panel ranks it: war odds (total, limited, dogpile), making peace, attitude, peace weight, respect for warmongers, wonders, units, razing, risky attacks, each victory's weight, each with its raw XML value and its 0-100 rank among all leaders (higher means more of it), and the favorite civic and religion.",
	"With the Random Personalities option, which hides the rest, it holds the favorites alone.",
	"'personalities' gives the living leaders side by side.",
	"args: player.",
)


def cmd_settings(args):
	# <!-- custom: The user's point (2026-11-15): you need to know what game you are playing before making decisions.
	# Follows CvVictoryScreen.showGameSettingsScreen; the tab shows a rival not met only when the setup is known and that pick was not random, the same here. (Claude code Opus 5.5) -->
	# <!-- custom: Since 2026-11-29 the random-pick tests and the rivals' split are the tab's own, from CvVictoryScreen.collectSettingsPlayers: this command had copied them line by line (the collector audit).
	# Debug Mode's reveal-all only with fog off, as for 'victory', or a fully random rival not met would be listed under fog. (Claude code Opus 5.5) -->
	import CvScreensInterface
	player = saspilot._player(args)
	# <!-- custom: Under fog only our own team's view, as 'victory' does: another team's player would show which rivals that team has met and, through the collector, their picks (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	saspilot._requireOwnTeamUnderFog(args, player, "game settings")
	g = gc.getGame()
	m = gc.getMap()
	settingsPlayers = CvScreensInterface.victoryScreen.collectSettingsPlayers(player.getID(), saspilot._revealDebug(args))
	bSetupKnown = settingsPlayers["setupKnown"]
	bAllRandom = settingsPlayers["allRandom"]
	bNoneRandom = settingsPlayers["noneRandom"]
	us = _settingsCiv(player.getLeaderType(), player.getCivilizationType())
	us["name"] = player.getName()
	us["civRandom"] = None
	us["leaderRandom"] = None
	if bSetupKnown and not bAllRandom and not bNoneRandom:
		us["civRandom"] = bool(player.wasCivRandomlyChosen())
		us["leaderRandom"] = bool(player.wasLeaderRandomlyChosen())
	handicap = {"player": gc.getHandicapInfo(player.getHandicapType()).getType(), "game": gc.getHandicapInfo(g.getHandicapType()).getType(), "ai": None}
	if g.isOption(GameOptionTypes.GAMEOPTION_RISE_FALL):
		handicap["ai"] = gc.getHandicapInfo(g.getAIHandicap()).getType()
	mapOptions = []
	for i in range(m.getNumCustomMapOptions()):
		szDesc = m.getNonDefaultCustomMapOptionDesc(i)
		if len(szDesc) > 0:
			mapOptions.append(szDesc)
	result = {"us": us, "handicap": handicap, "mapScript": m.getMapScriptName(), "worldSize": gc.getWorldInfo(m.getWorldSize()).getType(), "grid": [m.getGridWidth(), m.getGridHeight()], "climate": gc.getClimateInfo(m.getClimate()).getType(), "seaLevel": gc.getSeaLevelInfo(m.getSeaLevel()).getType(), "mapOptions": mapOptions, "mapOptionsAll": saspilot._mapOptionsAll(m.getMapScriptName()), "landHeavy": bool(g.isLandHeavyMapnameCached()), "navalHeavy": bool(g.isNavalHeavyMapnameCached())}
	result["playersEverAlive"] = g.countCivPlayersEverAlive()
	result["allRandom"] = bAllRandom
	result["noneRandom"] = bNoneRandom and not g.isScenario()
	result["startEra"] = gc.getEraInfo(g.getStartEra()).getType()
	result["startTurn"] = g.getStartTurn()
	result["gameSpeed"] = gc.getGameSpeedInfo(g.getGameSpeedType()).getType()
	result["options"] = [gc.getGameOptionInfo(i).getType() for i in range(GameOptionTypes.NUM_GAMEOPTION_TYPES) if g.isOption(i)]
	result["victoriesDisabled"] = [gc.getVictoryInfo(i).getType() for i in range(gc.getNumVictoryInfos()) if not g.isVictoryValid(i)]
	result["legacyAI"] = bool(g.useKModAI())
	result["advancedStartPoints"] = None
	if g.isOption(GameOptionTypes.GAMEOPTION_ADVANCED_START):
		result["advancedStartPoints"] = g.getNumAdvancedStartPoints()
	if g.isGameMultiPlayer():
		result["mpOptions"] = [gc.getMPOptionInfo(i).getType() for i in range(gc.getNumMPOptionInfos()) if g.isMPOption(i)]
		result["maxTurns"] = g.getMaxTurns()
		result["maxCityElimination"] = g.getMaxCityElimination()
	met = []
	notMet = []
	iUnknown = settingsPlayers["unknown"]
	for i in settingsPlayers["met"]:
		p = gc.getPlayer(i)
		row = _settingsCiv(p.getLeaderType(), p.getCivilizationType())
		row["id"] = i
		row["name"] = p.getName()
		row["alive"] = bool(p.isAlive())
		met.append(row)
	for i in settingsPlayers["knownNotMet"]:
		p = gc.getPlayer(i)
		eLeader = -1
		eCiv = -1
		# <!-- custom: With Debug Mode's reveal-all (fog off), the tab names a fully random rival in full, so the collector lists it here; its picks are then shown too. (Claude code Opus 5.5) -->
		bReveal = saspilot._revealDebug(args)
		if bReveal or not p.wasLeaderRandomlyChosen():
			eLeader = p.getLeaderType()
		if bReveal or not p.wasCivRandomlyChosen():
			eCiv = p.getCivilizationType()
		row = _settingsCiv(eLeader, eCiv)
		# <!-- custom: A random pick is drawn from what the known half allows (CvInitCore: a random leader among the civilization's isLeaders, a random civilization among the playable ones that list the leader), unless Lead Any Civ is on, so a player narrows it with the Sevopedia: at turn 120 of the SAS48 islands save, five rivals were listed by civilization only. (Claude code Opus 5.5) -->
		row["possibleLeaders"] = None
		row["possibleCivilizations"] = None
		if not g.isOption(GameOptionTypes.GAMEOPTION_LEAD_ANY_CIV):
			if eLeader == -1 and eCiv != -1:
				civ = gc.getCivilizationInfo(eCiv)
				row["possibleLeaders"] = [_leaderFacts(l) for l in range(gc.getNumLeaderHeadInfos()) if civ.isLeaders(l)]
			if eCiv == -1 and eLeader != -1:
				row["possibleCivilizations"] = [gc.getCivilizationInfo(c).getType() for c in range(gc.getNumCivilizationInfos()) if gc.getCivilizationInfo(c).isPlayable() and gc.getCivilizationInfo(c).isLeaders(eLeader)]
		notMet.append(row)
	# <!-- custom: The tab's last Settings rows: the mod build running and the builds this save was made and continued with. (Claude code Opus 5.5) -->
	import CvModName
	result["runtimeSource"] = CvModName.getDisplayNameAndVersion()
	result["saveHistory"] = [{"version": CvModName.formatVersionDetails(g.getSASVersionHistoryVersion(i), g.getSASVersionHistoryCommitHash(i), g.getSASVersionHistoryDirtyState(i)), "turn": g.getSASVersionHistoryTurn(i)} for i in range(g.getNumSASVersionHistoryEntries())]
	result["setupKnown"] = bool(bSetupKnown)
	result["met"] = met
	result["notMet"] = notMet
	result["unknownRivals"] = iUnknown
	return result


# <!-- custom: 'victory' and its helpers stood here, with the GameUtil import its culture rows need; they moved to SASPilotVictories.py on 2026-11-29, beside 'spaceship' and 'launch'. (Claude code Opus 5.5) -->
_HELP["topcivs"] = (
	"Every Greatest Civilizations screen this player's team saw (it comes now and then, while the player has met half the teams or fewer), from the replay rows the save keeps, as the Timeline lists them:",
	"'history' lists each with its turn, title row (category and historian) and one row per rank, met players by leader, civilization, player and team, the others unknown.",
	"'latest' is the newest of them, with our rank in it as ourRank.",
	"screenUp says whether the screen is open now.",
	"The values behind the ranks are not shown, as on screen.",
	"args: player.",
)


def cmd_topcivs(args):
	# <!-- custom: The user saw this screen at turn 82 of the islands replay (2026-11-15) and asked that SASPilot map it: a ranking of the most powerful civilizations, public in that a player reads it, all eight unknown to us then.
	# CvEventManager showed it through a throwaway CvTopCivs instance, so its ranking could not be read; since the 2026-11-19 validation run (turn 82, us 2nd in culture, unseen by SASPilot) CvTopCivs records each screen as replay rows, read here. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	# <!-- custom: Read through CyReplayInfo.createInfo, as the Timeline does, so each row's stored audience (KI#337) decides what this player sees; the first version checked the writer's current team, which a later team change would get wrong.
	# A CvTopCivs.g_lastShown global went too, as it outlived loading an earlier save and a hot-seat change (Codex's review, 2026-11-19).
	# Title rows are matched in the current language, so rows saved in another language are missed, as on the Timeline; a known limit kept for simplicity. (Claude code Opus 5.5) -->
	# <!-- custom: Under fog only our own team's audience: player= naming a rival read the rankings that player was shown (the 2026-11-29 collector audit (KI#1114), Codex's triage). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	saspilot._requireOwnTeamUnderFog(args, player, "topcivs")
	replay = CyReplayInfo()
	replay.createInfo(player.getID())
	szTitle = CyTranslator().getText("TXT_KEY_TOPCIVS_TITLE", ())
	# <!-- custom: CvTopCivs writes the rank rows from the last to the first, then the title, so the Timeline (newest first) reads them in order; a title row collects the rank rows just before it from the same turn and player, back in rank order. (Claude code Opus 5.5) -->
	history = []
	for i in range(replay.getNumReplayMessages()):
		if not replay.getReplayMessageText(i).startswith(szTitle):
			continue
		iTurn = replay.getReplayMessageTurn(i)
		iWho = replay.getReplayMessagePlayer(i)
		ranks = []
		j = i - 1
		while j >= 0 and replay.getReplayMessageTurn(j) == iTurn and replay.getReplayMessagePlayer(j) == iWho and re.match(r"^\d+\) ", replay.getReplayMessageText(j)):
			ranks.append(replay.getReplayMessageText(j))
			j -= 1
		history.append({"turn": iTurn, "title": replay.getReplayMessageText(i), "ranks": ranks})
	if not history:
		raise ValueError("no Greatest Civilizations screen has been shown to this player's team yet")
	# <!-- custom: Our rank from the latest screen's rows, whose met ranks end "player <ID>, team <ID>" (TXT_KEY_SAS_TOPCIVS_TIMELINE_RANK, English only like all SAS text). (Claude code Opus 5.5) -->
	iOurRank = None
	for szRank in history[-1]["ranks"]:
		match = re.match(r"^(\d+)\) .*, player (\d+), team \d+$", szRank)
		if match and int(match.group(2)) == player.getID():
			iOurRank = int(match.group(1))
	# <!-- custom: Whether the screen is up, asked of the screen itself: CvScreensInterface.topCivs is another instance than the one shown, and read false while the screen was up. (Claude code Opus 5.5) -->
	bUp = bool(CyGInterfaceScreen("CvTopCivs", CvScreenEnums.TOP_CIVS).isActive())
	return {"latest": history[-1], "ourRank": iOurRank, "screenUp": bUp, "history": history}


_HELP["scores"] = (
	"The Info screen's Score tab, read through the tab's own row collector: per player it lists, in its order, score and its change since last turn, techs known, the era where met, cities seen, land share where met (in hundredths of a percent, and per mille), power and power per city where the demographics are visible, the power ratio as the tab shows it (per mille, theirs against ours by BUG's default), state religion and holy city, masters and vassals by player ID, traits, and per rival met attitude and its value, worst enemy, war, peace treaty, trade network, open borders, defensive pact, golden age, anarchy and whether we spend espionage on them, with our weight.",
	"A player not met is listed as the tab lists it, without its name.",
	"It gives research and researchPercent where the tab shows research (research null: seen, researching nothing), and always our own.",
	"sort=<field> puts the highest first, sort=-<field> the lowest, as clicking a column header does.",
	"The default is score.",
	"args: sort, player.",
)


def cmd_scores(args):
	# <!-- custom: The user pointed to the Info screen's Score tab at turn 150 of the turn-0 game (2026-11-14): it showed at a glance that we knew 27 techs against 29 to 37 for every rival, that Pericles gained +42 score a turn, and power totals per city, which no SASPilot command gave together.
	# Read through CvInfoScreen.collectScoreRows since 2026-11-28, on a copy of the screen set to the player, as 'statistics' reads collectStatsData: this command had copied the tab's tests and drifted from them, counting the score change, the cities seen, the will to talk, the worst enemy and the research it showed in its own ways. (Claude code Opus 5.5) -->
	import copy
	player = saspilot._player(args)
	view = copy.copy(CvScreensInterface.infoScreen)
	view.iActivePlayer = player.getID()
	rows = []
	for tab in view.collectScoreRows(saspilot._revealDebug(args)):
		iOther = tab["player"]
		other = gc.getPlayer(iOther)
		bUs = iOther == player.getID()
		row = {"player": iOther, "met": tab["met"], "name": None, "score": tab["score"], "scoreChange": tab["scoreDelta"], "techs": tab["techs"], "citiesSeen": tab["cities"]}
		if tab["met"]:
			row["name"] = other.getName()
		# <!-- custom: The number sorts, the type names it. See KI#1082.4. (Claude code Opus 5.5) -->
		if tab["era"] > -1:
			row["era"] = tab["era"]
			row["eraType"] = gc.getEraInfo(tab["era"]).getType()
		row["traits"] = [gc.getTraitInfo(iTrait).getType() for iTrait in tab["traits"] if iTrait > -1]
		if tab["landTimes100"] is not None:
			row["landPerTenThousand"] = tab["landTimes100"]
			row["landPerMille"] = tab["landTimes100"] / 10
		if tab["power"] > -1:
			row["power"] = tab["power"]
		if tab["powerPerCity"] > -1:
			row["powerPerCity"] = tab["powerPerCity"]
		if tab["powerRatio"] is not None:
			# <!-- custom: The ratio as the tab shows it, which BUG's 'power: them versus you' option orients, its default giving theirs against ours (0.752 for Gandhi); per mille, rounded, to stay an integer. (Claude code Opus 5.5) -->
			row["powerRatioPerMille"] = int(tab["powerRatio"] * 1000 + 0.5)
		if tab["stateReligion"] != -1:
			row["religion"] = gc.getReligionInfo(tab["stateReligion"]).getType()
			row["holyCity"] = tab["holyCity"]
		row["masters"] = tab["masters"]
		row["vassals"] = tab["vassals"]
		row["vassal"] = bool(tab["masters"])
		if not bUs and tab["met"]:
			row["willTalk"] = not tab["wontTalk"]
			if tab["attitudeCount"] is not None:
				row["attitude"] = saspilot._enumName(AttitudeTypes, other.AI_getAttitude(player.getID()))
				row["attitudeValue"] = tab["attitudeCount"]
			row["worstEnemy"] = tab["worstEnemy"]
			row["atWar"] = tab["atWar"]
			row["peaceTreaty"] = tab["forcedPeace"]
			row["tradeNetwork"] = tab["tradeNetwork"]
			row["openBorders"] = tab["openBorders"]
			row["defensivePact"] = tab["defensivePact"]
			row["goldenAge"] = tab["goldenAge"]
			row["anarchy"] = tab["anarchy"]
			row["espionage"] = tab["espionage"]
			row["espionageWeight"] = player.getEspionageSpendingWeightAgainstTeam(other.getTeam())
		# <!-- custom: Our own research too, which the tab leaves blank in a one-player team, as the scoreboard and the tech bar already show it; a player always knows it. (Claude code Opus 5.5) -->
		if tab["researchVisible"] or bUs:
			iTech = other.getCurrentResearch()
			# <!-- custom: A visible rival researching nothing was left out, so at turn 200 of a Large autoplay (2026-11-15) Kublai looked hidden while the scoreboard showed him at 0% (advc.085) and the Score tab a blank percent.
			# Now research is null with no percent, as the tab shows it. (Claude code Opus 5.5) -->
			row["research"] = saspilot._typeOrNone(gc.getTechInfo, iTech)
			if tab["researchPct"] > -1:
				row["researchPercent"] = tab["researchPct"]
			elif bUs and iTech >= 0:
				otherTeam = gc.getTeam(other.getTeam())
				row["researchPercent"] = 100 * otherTeam.getResearchProgress(iTech) / max(1, otherTeam.getResearchCost(iTech))
		rows.append(row)
	# <!-- custom: Sorting as the tab's column headers do, the user's follow-up: sort=<field> puts the highest first, sort=-<field> the lowest; players without that field (hidden power, say) come last either way. (Claude code Opus 5.5) -->
	szSort = args.get("sort", "score")
	bAscending = szSort.startswith("-")
	szField = szSort.lstrip("-")
	shown = [row for row in rows if row.get(szField) is not None]
	if rows and not shown:
		raise ValueError("no player has a %s field to sort by" % szField)
	shown.sort(lambda a, b: cmp(a[szField], b[szField]))
	if not bAscending:
		shown.reverse()
	return {"players": shown + [row for row in rows if row.get(szField) is None], "sortedBy": szSort}


_HELP["demographics"] = (
	"The Info screen's Demographics tab, read through the tab's own data collector: for each of its rows, soldiers (military power), land, population, economy (commerce), industry (production), agriculture (food), happiness and health (percent of faces content or healthy) and net trade (commerce exported), our value and our rank (1 is best, among the players the tab ranks: those we have met, by its default), and the rivals' best, worst and average where the tab shows them.",
	"A best or worst rival is given by player ID (null when unmet) and value, the value null where the tab shows '?', as for a rival whose demographics we cannot see.",
	"The average appears above 3 rivals, rounded to a multiple of 5 as the tab rounds it.",
	"Rivals' economy, industry and agriculture are last turn's (advc.077).",
	"'rivals' counts the players the tab treats as rivals, seenRivals those whose demographics we see.",
	"args: player.",
)

# <!-- custom: The tab's rows in its order, each with the stem of the collector's names: iEconomy, iEconomyRank, iEconomyGameAverage and economyGameBest for 'economy'. (Claude code Opus 5.5) -->
_DEMOGRAPHICS_ROWS = (("soldiers", "Military"), ("land", "LandArea"), ("population", "Population"), ("economy", "Economy"), ("industry", "Industry"), ("agriculture", "Agriculture"), ("happiness", "Happiness"), ("health", "Health"), ("netTrade", "NetTrade"))


def _demographicsRival(view, pair):
	# <!-- custom: A best or worst pair as the tab's getPlayerValueStr shows it: the player when met, the value only when its demographics can be seen. (Claude code Opus 5.5) -->
	(iValue, iPlayer) = pair
	if iPlayer < 0:
		return None
	rival = gc.getPlayer(iPlayer)
	bMet = view.pActiveTeam.isHasMet(rival.getTeam()) or view.bRevealAll
	entry = {"player": None, "value": None}
	if bMet:
		entry["player"] = iPlayer
	if (bMet and view.pActivePlayer.canSeeDemographics(iPlayer)) or view.bRevealAll:
		entry["value"] = iValue
	return entry


def cmd_demographics(args):
	# <!-- custom: The user pointed out at turn 90 of the turn-0 game (2026-11-14) that we were falling behind militarily, and that a player sees it on the Info screen's Demographics tab; SASPilot had no command for it, and 'relations' hides power under fog.
	# Read through CvInfoScreen.collectDemographicsData since 2026-11-28, on a copy of the screen set to the player with its setPerspective, as 'scores' reads collectScoreRows: this command had copied the tab's rules, advc.077's fog rules included (Codex's review, round 35), and gave six of its nine rows. (Claude code Opus 5.5) -->
	import copy
	player = gc.getPlayer(saspilot._playerId(args))
	saspilot._requireOwnTeamUnderFog(args, player, "the demographics")
	view = copy.copy(CvScreensInterface.infoScreen)
	view.setPerspective(player.getID())
	# <!-- custom: The tab reveals every value in Debug Mode (bRevealAll); under SASPilot's fog only a finished game does, so fog on with Debug Mode exposed exact rival values (Codex's review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	view.bRevealAll = view.bRevealAll and (saspilot._revealDebug(args) or gc.getGame().getGameState() == GameStateTypes.GAMESTATE_OVER)
	data = view.collectDemographicsData()
	result = {"rivals": data["iActiveRivals"], "seenRivals": data["iKnownRivalDemogr"]}
	for (szKey, szStem) in _DEMOGRAPHICS_ROWS:
		szLower = szStem[0].lower() + szStem[1:]
		entry = {"value": data["i" + szStem], "rank": data["i" + szStem + "Rank"]}
		if data["bShowBest"]:
			entry["rivalBest"] = _demographicsRival(view, data[szLower + "GameBest"])
		if data["bShowWorst"]:
			entry["rivalWorst"] = _demographicsRival(view, data[szLower + "GameWorst"])
		if data["bShowAvg"]:
			entry["rivalAverage"] = data["i" + szStem + "GameAverage"]
		result[szKey] = entry
	return result


_HELP["environment"] = (
	"The World Advisor's Environment tab: global warming's severity (low, medium or high, as the tab's title), the player's pollution by source (population, buildings, resources, power) and in total, its offsets, impact and sustainability threshold, the world's pollution, offsets, threshold and change rate, the player's share of the responsibility, the warming index, the expected events per turn (as the tab's one-decimal text, exact with the Debug Mode values), the events so far and the player's anger from warming (from 2%, as the tab).",
	"As the tab, the severity rating, the warming chances and, before the first event, the responsibility are given in Debug Mode only.",
	"args: player.",
)


def cmd_environment(args):
	# <!-- custom: The 2026-11-22 tab audit left world/ENVIRONMENT with no command.
	# Read through CvWorldAdvisorScreen.collectEnvironmentData, split from the tab's drawing for this on 2026-11-28, on a copy of the screen set to the player, so the change rate, responsibility and expected events come from the tab's own formulas. (Claude code Opus 5.5) -->
	import copy
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "pollution")
	view = copy.copy(CvScreensInterface.worldAdvisorScreen)
	view.iActivePlayer = player.getID()
	data = view.collectEnvironmentData()
	# <!-- custom: The tab's Debug Mode-only values only when the request's fog is off too, as for 'bfc' (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	bDebug = gc.getGame().isDebugMode() and saspilot._fogTeam(args) < 0
	# <!-- custom: The tab's LOW, MEDIUM and HIGH title (advc.137), from its collector since 2026-11-29; its thresholds were copied here. (Claude code Opus 5.5) -->
	szSeverity = data["severity"]
	result = {"player": player.getID(), "severity": szSeverity, "pollution": {"population": data["population"], "buildings": data["buildings"], "resources": data["resources"], "power": data["power"], "total": data["localPollution"]}, "offsets": data["localDefence"], "impact": data["localPollution"] - data["localDefence"], "threshold": data["localThreshold"], "world": {"pollution": data["globalPollution"], "offsets": data["globalDefence"], "threshold": data["threshold"], "changeRate": max(0, data["changeRate"])}, "warmingIndex": data["globalWarmingIndex"], "expectedEventsPerTurn": u"%0.1f" % data["expectedEvents"]}
	# <!-- custom: The tab shows one decimal, and the exact value is the hidden warming chance times a known factor (72 gave 1.44 at Normal speed), so the exact one only with the Debug Mode values (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: The tab shows the anger row from 2% only; the command first gave 1, which the tab hides (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if data["angerShown"]:
		result["angerPercent"] = data["gwPercentAnger"]
	if data["gwEventTally"] >= 0:
		result["events"] = data["gwEventTally"]
	if data["gwEventTally"] >= 0 or bDebug:
		result["responsibilityPercent"] = data["responsibility"]
	if bDebug:
		result["severityRating"] = data["severityRating"]
		result["warmingChances"] = data["globalWarmingChances"]
		result["expectedEventsPerTurn"] = data["expectedEvents"]
	return result


_HELP["changes"] = (
	"The World Advisor's Changes tab: what was bought in an Advanced Start and changed in WorldBuilder, newest first, with the plot, the values before and after and the Advanced Start points, gold and cost.",
	"Lists what the tab shows: steps of one edit joined (steps), bought and returned items left out, and in ordinary play only what the active player did or can see.",
	"args: limit (default 40).",
)


def cmd_changes(args):
	# <!-- custom: The last World Advisor tab with no command (2026-12-03).
	# The rows are the tab's own, getChangesHistoryDisplayGroups, so its rules on what may be seen hold here; a row's XML types are added only where the tab names its object. (Claude code Opus 5.5) -->
	import copy
	game = gc.getGame()
	if game.isDebugMode() and saspilot._fogTeam(args) >= 0:
		raise ValueError("Debug Mode makes this tab show every player's changes; fog is on")
	view = copy.copy(CvScreensInterface.worldAdvisorScreen)
	# <!-- custom: The rows' texts come from initText, which measures the tab links with the layout: before the advisor was first opened, it raised on X_EXIT (2026-12-03).
	# The links' widths are its own list, as the copy shares the screen's. (Claude code Opus 5.5) -->
	view.PAGE_LINK_WIDTH = []
	view.updateRuntimeLayout(view.getScreen())
	view.initText()
	groups = view.getChangesHistoryDisplayGroups()
	groups.reverse()
	rows = []
	for (iFirst, iEntry, iSteps, row) in groups[:int(args.get("limit", 40))]:
		(iSequence, iTurn, iYear, szSource, szActor, szAction, szTarget, szLocation, values, iX, iY, iActor, bKnown) = row
		entry = {"n": iSequence, "turn": iTurn, "source": game.getSASWorldChangesHistorySourceName(iEntry)}
		if iActor >= 0:
			entry["player"] = iActor
		if iX >= 0 and iY >= 0:
			entry["plot"] = [iX, iY]
		if iSteps > 1:
			entry["steps"] = iSteps
		if bKnown:
			entry["action"] = saspilot._plainText(szAction)
			entry["what"] = saspilot._plainText(szTarget)
			szType = game.getSASWorldChangesHistoryTarget(iEntry)
			# <!-- custom: A name is in what already, as text; its target is the UTF-8 bytes it was read from. (Claude code Opus 5.5) -->
			if szType and szType != "-" and game.getSASWorldChangesHistoryTargetKind(iEntry) not in ("NAME",):
				entry["type"] = szType
			# <!-- custom: The changed unit's XML type, which "what" names in words since the subject column (2026-12-10). (Claude code Opus 5.5) -->
			if game.getSASWorldChangesHistoryCategoryName(iEntry) == "UNIT" and game.getSASWorldChangesHistorySubject(iEntry):
				entry["unitType"] = game.getSASWorldChangesHistorySubject(iEntry)
			for (szKey, value) in zip(("before", "after", "pointsBefore", "pointsAfter", "goldBefore", "goldAfter", "cost"), values):
				if value is not None:
					entry[szKey] = value
		rows.append(entry)
	result = {"changes": rows, "shown": len(groups)}
	# <!-- custom: Every player's entries, so under fog the count would tell of hidden ones (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._fogTeam(args) < 0:
		result["recorded"] = game.getNumSASWorldChangesHistoryEntries()
	return result


_HELP["statistics"] = (
	"The Info Screen's Statistics tab: minutes played, the player's cities built and razed, religions founded, and per unit type built, killed, lost and current, per building type built.",
	"Zeros are left out.",
	"args: player.",
)


def cmd_statistics(args):
	# <!-- custom: The 2026-11-22 tab audit left info/STATISTICS with no command.
	# Read through CvInfoScreen.collectStatsData, split from the tab's drawing for this on 2026-11-28, on a copy of the screen set to the player, as 'timeline' does. (Claude code Opus 5.5) -->
	import copy
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "statistics")
	view = copy.copy(CvScreensInterface.infoScreen)
	view.iActivePlayer = player.getID()
	(iCitiesBuilt, iCitiesRazed, iReligionsFounded, unitsBuilt, unitsKilled, unitsLost, buildingsBuilt, unitsCurrent) = view.collectStatsData()
	units = []
	for i in range(len(unitsBuilt)):
		if unitsBuilt[i] or unitsKilled[i] or unitsLost[i] or unitsCurrent[i]:
			units.append({"type": gc.getUnitInfo(i).getType(), "built": unitsBuilt[i], "killed": unitsKilled[i], "lost": unitsLost[i], "current": unitsCurrent[i]})
	buildings = [{"type": gc.getBuildingInfo(i).getType(), "built": buildingsBuilt[i]} for i in range(len(buildingsBuilt)) if buildingsBuilt[i]]
	return {"player": player.getID(), "minutesPlayed": gc.getGame().getMinutesPlayed(), "citiesBuilt": iCitiesBuilt, "citiesRazed": iCitiesRazed, "religionsFounded": iReligionsFounded, "units": units, "buildings": buildings}
