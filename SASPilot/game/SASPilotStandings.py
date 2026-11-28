# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotStandings: how the players stand against each other and the world, as the Victory screen, the Info screen and the World Advisor show it: scores, demographics and statistics, the timeline and top civilizations, the victory conditions and game settings, the world's state and its environment, and the Info screen's history graphs ('graph kind=history').
# Split from SASPilotCommands.py on 2026-11-28, as the user and Codex had agreed after the techs; the user liked the name. _launchedSpaceships stays in SASPilotCommands.py, as 'todo' reads it too; helpers other files share are reached as saspilot.
# SASPilotCommands.py loads it from beside itself, again whenever it changes, and adds its commands and help. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *
# <!-- custom: re reads the timeline's text; CvScreenEnums and CvScreensInterface reach the screens whose own collectors these commands read; getInfoTypeOrFail looks up required types. All stay imported in SASPilotCommands.py too, whose other commands use them. (Claude code Opus 5.5) -->
import re
import CvScreenEnums
import CvScreensInterface
from SASUtils import getInfoTypeOrFail

gc = CyGlobalContext()

# <!-- custom: The loader binds the command module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the command module's. (Claude code Opus 5.5) -->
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
	if partial and current - met >= 5:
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


_HELP["world"] = "What every player can know about the world, met or not, as the Info screen's Top 5 Cities / Wonders tab shows it: each world wonder built with its year (negative BC, as the tab dates it), and its owner and city only where the tab names them (our team, a player met, or a city seen; otherwise null); national and team wonders of our team and of met players in cities seen; every project built, its team named once met; the five top cities by the tab's own ranking with size, founding turn and world wonders, named with their owner only once seen, and from their wonders what a player can work out: the owner the Wonders list gives one of them (ownerFromWonders), the religions whose holy city it is (a shrine), and foundedAtStart (a capital, so each is another civilization); how many rivals are alive against how many we have met (the Victory screen's Rivals left); each founded religion's turn and world influence with its holy city and leader once seen, each corporation's headquarters once seen; and each vote source, whether its building stands, its builder once met, its religion and total votes. The rival averages in 'demographics' count unmet rivals too. args: player."


def cmd_world(args):
	# <!-- custom: The user's point at turn 120 of a SAS48 island autoplay (2026-11-15): with only 2 of the rivals met, the Wonders tab still dated 20 wonders built by "Unknown" owners and the Top 5 Cities showed four unknown cities' sizes, founding dates and wonders.
	# Public intelligence a player has, which no command read.
	# Follows CvInfoScreen's tests. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	team = gc.getTeam(player.getTeam())
	iTeam = player.getTeam()
	wonders = []
	nationalWonders = []
	ranked = []
	# <!-- custom: The wonder buildings are found once, not per city: the first version tested every building's XML for every city, and at turn 120 of the SAS48 islands save (48 players) world took 52 ms in game, and 4 ms after this change, with the same reply. (Claude code Opus 5.5) -->
	worldWonderIds = []
	nationalWonderIds = []
	for iBuilding in range(gc.getNumBuildingInfos()):
		info = gc.getBuildingInfo(iBuilding)
		buildingClass = gc.getBuildingClassInfo(info.getBuildingClassType())
		if buildingClass.getMaxGlobalInstances() > -1:
			worldWonderIds.append((iBuilding, info.getType()))
		# <!-- custom: The tab's National Wonders mode (the user's follow-up): national and team wonders of our team, and of a met player only in a city we have seen, so these are not public like world wonders. (Claude code Opus 5.5) -->
		elif (buildingClass.getMaxPlayerInstances() > -1 or buildingClass.getMaxTeamInstances() > -1) and not info.isCapital():
			nationalWonderIds.append((iBuilding, info.getType()))
	for iOwner in range(gc.getMAX_PLAYERS()):
		owner = gc.getPlayer(iOwner)
		if not owner.isAlive():
			continue
		bKnown = owner.getTeam() == iTeam or team.isHasMet(owner.getTeam())
		for city in saspilot._cities(owner):
			bSeen = city.isRevealed(iTeam, False)
			cityWonders = []
			if owner.getTeam() == iTeam or (bKnown and bSeen):
				for iBuilding, szType in nationalWonderIds:
					if city.getNumBuilding(iBuilding) > 0:
						nationalWonders.append({"wonder": szType, "year": city.getBuildingOriginalTime(iBuilding), "owner": owner.getName(), "city": city.getName()})
			for iBuilding, szType in worldWonderIds:
				if city.getNumBuilding(iBuilding) > 0:
					cityWonders.append(szType)
					entry = {"wonder": szType, "year": city.getBuildingOriginalTime(iBuilding), "owner": None, "city": None}
					# <!-- custom: As the tab's list does (advc.001d): the owner is named for our team, a player met or a city seen, as its borders' colour tells whose it is; the city only once seen. (Claude code Opus 5.5) -->
					if bKnown or bSeen:
						entry["owner"] = owner.getName()
						entry["ownerId"] = iOwner
					if bSeen:
						entry["city"] = city.getName()
					wonders.append(entry)
			if not owner.isBarbarian():
				# <!-- custom: The tab's ranking, CvInfoScreen.calculateTopCities: (culture / 5 + food + production + gold rates) times population.
				# Its getFoodRate and the others are PyHelpers' PyCity wrappers over getYieldRate, which CyCity lacks: the first run failed on getFoodRate. (Claude code Opus 5.5) -->
				iValue = (city.getCulture(iOwner) / 5 + city.getYieldRate(YieldTypes.YIELD_FOOD) + city.getYieldRate(YieldTypes.YIELD_PRODUCTION) + city.getYieldRate(YieldTypes.YIELD_COMMERCE)) * city.getPopulation()
				row = {"population": city.getPopulation(), "founded": city.getGameTurnFounded(), "wonders": cityWonders, "name": None, "owner": None}
				if bSeen:
					row["name"] = city.getName()
					row["owner"] = owner.getName()
				ranked.append((iValue, row))
	wonders.sort(lambda a, b: cmp(a["year"], b["year"]))
	ranked.sort(lambda a, b: cmp(b[0], a[0]))
	# <!-- custom: The user hoped a top city's name would tell an unmet rival's civilization; it does not: unseen cities show "UNKNOWN", and AdvCiv (advc.001d) even dropped BtS's naming of a met player's unseen city.
	# Its wonder icons still tell what a player can work out from the two public lists: a wonder the Wonders tab gives an owner names the top city's owner (at turn 120 of the SAS48 islands save, the Natya Shastra made the third an unseen Maya city); a shrine marks a religion's holy city; a city founded on the start turn is a capital, so each is another civilization. (Claude code Opus 5.5) -->
	# <!-- custom: By player ID, not name: in the same save the Settings tab listed a second, unmet Pacal II of Maya beside the met one, as random setups can repeat a leader or civilization. (Claude code Opus 5.5) -->
	wonderOwners = {}
	for entry in wonders:
		if entry["owner"] is not None:
			wonderOwners[entry["wonder"]] = entry["ownerId"]
	iStartTurn = gc.getGame().getStartTurn()
	for (iValue, row) in ranked[:5]:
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
	# <!-- custom: The tab's Projects mode: every project any team has built is listed, its team named only for ours or a met one, and without a date, as the tab shows them; so a mod-mod's early project shows up even from players not met. (Claude code Opus 5.5) -->
	projects = []
	for iLoopTeam in range(gc.getMAX_TEAMS()):
		loopTeam = gc.getTeam(iLoopTeam)
		if not loopTeam.isAlive() or loopTeam.isBarbarian():
			continue
		for iProject in range(gc.getNumProjectInfos()):
			for i in range(loopTeam.getProjectCount(iProject)):
				builder = None
				if iLoopTeam == iTeam or team.isHasMet(iLoopTeam):
					builder = loopTeam.getName()
				projects.append({"project": gc.getProjectInfo(iProject).getType(), "builder": builder})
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
	return {"wonders": wonders, "topCities": [row for (iValue, row) in ranked[:5]], "rivalsAlive": len(rivals), "rivalsMet": len([p for p in rivals if team.isHasMet(p.getTeam())]), "religions": religions, "corporations": corporations, "voteSources": voteSources, "nationalWonders": nationalWonders, "projects": projects}


_HELP["timeline"] = "The Info screen's Timeline tab as entries, newest first: the same filter, so only what the player may know: events of met players in plots revealed to us (era changes, first discoveries, Great People born, cities founded where we saw the owner, wars, wonders), plus the public announcements every player gets, religion and corporation foundings and world wonders, in their faraway-land form where the tab words them so. Each entry has its turn, date, text, kind (MAJOR_EVENT or CITY_FOUNDED), its player once met (else null) and public (a public announcement). since=<turn> keeps later turns, find=<text> entries whose text holds it (any case), public=1 only public announcements; limit (default 40) caps the list, 'total' counts every match. args: since, find, public, limit, player."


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
_PERSONALITY_FIELDS = (("totalWar", "getMaxWarRand"), ("limitedWar", "getLimitedWarRand"), ("dogpileWar", "getDogpileWarRand"), ("makePeace", "getMakePeaceRand"), ("nearbyWarPowerRatio", "getMaxWarNearbyPowerRatio"), ("baseAttitude", "getBaseAttitude"), ("peaceWeight", "getBasePeaceWeight"), ("warmongerRespect", "getWarmongerRespect"), ("wonders", "getWonderConstructRand"), ("buildUnits", "getBuildUnitProb"), ("razeCity", "getRazeCityProb"), ("riskyAttacks", "getBaseAttackOddsChange"), ("cultureVictory", "getCultureVictoryWeight"), ("spaceVictory", "getSpaceVictoryWeight"), ("conquestVictory", "getConquestVictoryWeight"), ("dominationVictory", "getDominationVictoryWeight"), ("diplomacyVictory", "getDiplomacyVictoryWeight"))


def _personality(eLeader):
	# <!-- custom: raw is the live XML value; rank is the panel's own 0-100 standing among all leaders from its predumped cache (SevoPediaLeaderCachePredumped), already inverted where a lower raw value means more of it, e.g. a lower iMaxWarRand means total war more often, so a higher rank always means more of what the field names.
	# The cache is keyed by leader index; CI's aip_predump_values.py checks it against the leader XML, and on 2026-11-15 all 4290 values matched the live game. (Claude code Opus 5.5) -->
	import SevoPediaLeaderCachePredumped
	leaderInfo = gc.getLeaderHeadInfo(eLeader)
	cached = SevoPediaLeaderCachePredumped.LEADERS_INFO_CACHED.get(eLeader, {})
	row = {}
	for szName, szGetter in _PERSONALITY_FIELDS:
		iRank = None
		if cached.has_key(szGetter):
			iRank = cached[szGetter][1]
		row[szName] = {"raw": getattr(leaderInfo, szGetter)(), "rank": iRank}
	row["favoriteCivic"] = None
	if leaderInfo.getFavoriteCivic() != -1:
		row["favoriteCivic"] = gc.getCivicInfo(leaderInfo.getFavoriteCivic()).getType()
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


_HELP["settings"] = "The Victory screen's Settings tab: the game being played. Our leader and civilization with traits, unique units and buildings, and whether we were chosen at random; difficulty (ours, the game's, and the AI's under Rise and Fall); map script, world size with the real grid, climate, sea level, non-default map options and the AI's land-heavy / naval-heavy reading of the map; players ever alive and whether all or none were random; starting era and turn, game speed; game options, disabled victories, Aggressive AI, Advanced Start points, and in multiplayer its options, turn limit and city elimination; the mod build running and the builds the save was made with. Then the rivals as the tab lists them: those met with ID, name, leader, civilization, traits and uniques, and, when the civilizations and leaders chosen at setup are known (advc.190c), those not met that were not random, with only the leader or the civilization when the other was random (then possibleLeaders with their traits, or possibleCivilizations, the picks the known half allows unless Lead Any Civ is on), and a count of fully random ones (unknownRivals). Every leader named comes with its AI personality as the Sevopedia's leader panel ranks it: war odds (total, limited, dogpile), making peace, attitude, peace weight, respect for warmongers, wonders, units, razing, risky attacks, each victory's weight and the favorite civic, each with its raw XML value and its 0-100 rank among all leaders (higher means more of it). args: player."


def cmd_settings(args):
	# <!-- custom: The user's point (2026-11-15): you need to know what game you are playing before making decisions.
	# Follows CvVictoryScreen.showGameSettingsScreen line by line; the tab shows a rival not met only when the setup is known and that pick was not random, the same here. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	g = gc.getGame()
	m = gc.getMap()
	bSetupKnown = g.isCivLeaderSetupKnown()
	bAllRandom = bSetupKnown
	bNoneRandom = bSetupKnown
	if bSetupKnown:
		for i in range(gc.getMAX_CIV_PLAYERS()):
			p = gc.getPlayer(i)
			if not p.isEverAlive() or p.isMinorCiv():
				continue
			if p.wasCivRandomlyChosen() or p.wasLeaderRandomlyChosen():
				bNoneRandom = False
			if not p.wasCivRandomlyChosen() or not p.wasLeaderRandomlyChosen():
				bAllRandom = False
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
	iUnknown = 0
	for i in range(gc.getMAX_CIV_PLAYERS()):
		p = gc.getPlayer(i)
		if not p.isEverAlive() or i == player.getID() or p.isMinorCiv():
			continue
		if gc.getTeam(p.getTeam()).isHasMet(player.getTeam()):
			row = _settingsCiv(p.getLeaderType(), p.getCivilizationType())
			row["id"] = i
			row["name"] = p.getName()
			row["alive"] = bool(p.isAlive())
			met.append(row)
		elif bSetupKnown:
			if p.wasCivRandomlyChosen() and p.wasLeaderRandomlyChosen():
				iUnknown += 1
				continue
			eLeader = -1
			eCiv = -1
			if not p.wasLeaderRandomlyChosen():
				eLeader = p.getLeaderType()
			if not p.wasCivRandomlyChosen():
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


_HELP["topcivs"] = "Every Greatest Civilizations screen this player's team saw (it comes now and then, while the player has met half the teams or fewer), from the replay rows the save keeps, as the Timeline lists them: history, each with its turn, title row (category and historian) and one row per rank, met players by leader, civilization, player and team, the others unknown; latest, the newest of them; ourRank in it; and screenUp. The values behind the ranks are not shown, as on screen. args: player."


def cmd_topcivs(args):
	# <!-- custom: The user saw this screen at turn 82 of the islands replay (2026-11-15) and asked that SASPilot map it: a ranking of the most powerful civilizations, public in that a player reads it, all eight unknown to us then.
	# CvEventManager showed it through a throwaway CvTopCivs instance, so its ranking could not be read; since the 2026-11-19 validation run (turn 82, us 2nd in culture, unseen by SASPilot) CvTopCivs records each screen as replay rows, read here. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	# <!-- custom: Read through CyReplayInfo.createInfo, as the Timeline does, so each row's stored audience (KI#337) decides what this player sees; the first version checked the writer's current team, which a later team change would get wrong.
	# A CvTopCivs.g_lastShown global went too, as it outlived loading an earlier save and a hot-seat change (Codex's review, 2026-11-19).
	# Title rows are matched in the current language, so rows saved in another language are missed, as on the Timeline; a known limit kept for simplicity. (Claude code Opus 5.5) -->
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


_HELP["scores"] = "The Info screen's Score tab, per player met and ourselves: score and its change since last turn, techs known, land share, power and power per city where the demographics are visible (as the scoreboard's ratio), cities seen, state religion and holy city, vassal status, will to talk, and current research and progress where espionage lets it be seen (research null: seen, researching nothing). Also its other columns: traits, land in hundredths of a percent, masters and vassals by player ID, and per rival the power ratio (per mille, theirs against ours), attitude and its value, worst enemy, war, peace treaty, trade network, open borders, defensive pact, golden age, anarchy and our espionage weight. sort=<field> puts the highest first, sort=-<field> the lowest, as clicking a column header does; default score. args: sort, player."


def cmd_scores(args):
	# <!-- custom: The user pointed to the Info screen's Score tab at turn 150 of the turn-0 game (2026-11-14): it showed at a glance that we knew 27 techs against 29 to 37 for every rival, that Pericles gained +42 score a turn, and power totals per city, which no SASPilot command gave together.
	# Follows CvInfoScreen.drawScoreTab: the same tests decide what is visible. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	team = gc.getTeam(player.getTeam())
	iTurn = gc.getGame().getGameTurn()
	map = CyMap()
	iLand = map.getLandPlots()
	rows = []
	for iOther in range(gc.getMAX_CIV_PLAYERS()):
		other = gc.getPlayer(iOther)
		if not other.isAlive() or other.isBarbarian() or other.isMinorCiv():
			continue
		bUs = iOther == player.getID()
		if not bUs and not team.isHasMet(other.getTeam()):
			continue
		otherTeam = gc.getTeam(other.getTeam())
		iTechs = len([i for i in range(gc.getNumTechInfos()) if otherTeam.isHasTech(i)])
		row = {"player": iOther, "name": other.getName(), "score": gc.getGame().getPlayerScore(iOther), "techs": iTechs}
		if iTurn >= 1:
			row["scoreChange"] = other.getScoreHistory(iTurn - 1) - other.getScoreHistory(max(0, iTurn - 2))
		if iLand > 0:
			row["landPerMille"] = 1000 * other.getTotalLand() / iLand
		cities = [city for city in saspilot._cities(other) if bUs or city.isRevealed(player.getTeam(), False)]
		row["citiesSeen"] = len(cities)
		if bUs or player.canSeeDemographics(iOther):
			row["power"] = other.getPower()
			if cities:
				row["powerPerCity"] = other.getPower() / len(cities)
		iReligion = other.getStateReligion()
		if iReligion >= 0:
			row["religion"] = gc.getReligionInfo(iReligion).getType()
			row["holyCity"] = bool(other.hasHolyCity(iReligion))
		row["vassal"] = bool(otherTeam.isAVassal())
		# <!-- custom: The rest of the Score tab's columns, the user's ask at turn 200 of a Large autoplay (2026-11-15), where the tab and this reply were compared column by column: traits, land to the hundredth of a percent, V/M, and for rivals the power ratio, attitude and its number, war or forced peace, trade network, open borders, defensive pact, worst enemy, golden age or anarchy and our espionage weight, each under the test drawScoreTab applies. (Claude code Opus 5.5) -->
		leader = gc.getLeaderHeadInfo(other.getLeaderType())
		row["traits"] = [gc.getTraitInfo(i).getType() for i in range(gc.getNumTraitInfos()) if leader.hasTrait(i)][:2]
		if iLand > 0:
			row["landPerTenThousand"] = 10000 * other.getTotalLand() / iLand
		met = [gc.getPlayer(i) for i in range(gc.getMAX_CIV_PLAYERS()) if gc.getPlayer(i).isAlive() and (i == player.getID() or team.isHasMet(gc.getPlayer(i).getTeam()))]
		row["masters"] = [p.getID() for p in met if p.getTeam() != other.getTeam() and otherTeam.isVassal(p.getTeam())]
		row["vassals"] = [p.getID() for p in met if p.getTeam() != other.getTeam() and gc.getTeam(p.getTeam()).isVassal(other.getTeam())]
		if not bUs:
			row["willTalk"] = bool(other.AI_isWillingToTalk(player.getID()) and player.AI_isWillingToTalk(iOther))
			if "power" in row and row["power"] > 0:
				# <!-- custom: Their power against ours, as the tab shows it with BUG's default 'them versus you' (0.752 for Gandhi); per mille to stay an integer. (Claude code Opus 5.5) -->
				row["powerRatioPerMille"] = 1000 * row["power"] / max(1, player.getPower())
			if not other.isHuman():
				row["attitude"] = saspilot._enumName(AttitudeTypes, other.AI_getAttitude(player.getID()))
				row["attitudeValue"] = saspilot._attitudeCount(iOther, player.getID())
				row["worstEnemy"] = bool(not otherTeam.isHuman() and other.getWorstEnemyName() and other.getWorstEnemyName() == team.getName())
			row["atWar"] = bool(otherTeam.isAtWar(player.getTeam()))
			row["peaceTreaty"] = bool(team.isForcePeace(other.getTeam()))
			row["tradeNetwork"] = bool(other.canTradeNetworkWith(player.getID()))
			row["openBorders"] = bool(otherTeam.isOpenBorders(player.getTeam()))
			row["defensivePact"] = bool(otherTeam.isDefensivePact(player.getTeam()))
			row["goldenAge"] = bool(other.isGoldenAge())
			row["anarchy"] = bool(other.isAnarchy())
			row["espionageWeight"] = player.getEspionageSpendingWeightAgainstTeam(other.getTeam())
		if player.canSeeResearch(iOther) or bUs:
			iTech = other.getCurrentResearch()
			# <!-- custom: A visible rival researching nothing was left out, so at turn 200 of a Large autoplay (2026-11-15) Kublai looked hidden while the scoreboard showed him at 0% (advc.085) and the Score tab a blank percent.
			# Now research is null with no percent, as the tab shows it. (Claude code Opus 5.5) -->
			row["research"] = saspilot._typeOrNone(gc.getTechInfo, iTech)
			if iTech >= 0:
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


_HELP["demographics"] = "The Info screen's Demographics tab: for soldiers (military power), land, population, economy (commerce), industry (production) and agriculture (food), our value, our rank among us and our rivals (1 is best), and the rivals' best, average and worst. Rivals are every living non-Barbarian player of another team, met or not, as the tab counts them; their economy, industry and agriculture are last turn's, as the tab shows them (advc.077). args: player."


def cmd_demographics(args):
	# <!-- custom: The user pointed out at turn 90 of the turn-0 game (2026-11-14) that we were falling behind militarily, and that a player sees it on the Info screen's Demographics tab; SASPilot had no command for it, and 'relations' hides power under fog.
	# This follows CvInfoScreen.drawDemographicsTab (advc.077): the same rivals, current power, land and population for all, history for the rivals' economy, industry and agriculture. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._playerId(args))
	saspilot._requireOwnTeamUnderFog(args, player, "the demographics")
	team = gc.getTeam(player.getTeam())
	iTurn = gc.getGame().getGameTurn() - 1
	rows = {"soldiers": [], "land": [], "population": [], "economy": [], "industry": [], "agriculture": []}
	ours = {}
	for i in range(gc.getMAX_PLAYERS()):
		other = gc.getPlayer(i)
		if not (other.isAlive() or i == player.getID()) or other.isBarbarian() or other.isMinorCiv():
			continue
		bUs = i == player.getID()
		if not bUs:
			otherTeam = gc.getTeam(other.getTeam())
			# <!-- custom: The tab leaves out our own team, and a master and its other vassals unless we are a vassal ourselves. (Claude code Opus 5.5) -->
			if otherTeam.getID() == team.getID() or (not team.isAVassal() and otherTeam.getMasterTeam() == team.getMasterTeam()):
				continue
		values = {"soldiers": other.getPower() * 1000, "land": other.getTotalLand() * 1000, "population": other.getRealPopulation()}
		if bUs:
			values["economy"] = other.calculateTotalCommerce()
			values["industry"] = other.calculateTotalYield(YieldTypes.YIELD_PRODUCTION)
			values["agriculture"] = other.calculateTotalYield(YieldTypes.YIELD_FOOD)
			ours = values
		elif iTurn >= 0:
			values["economy"] = other.getEconomyHistory(iTurn)
			values["industry"] = other.getIndustryHistory(iTurn)
			values["agriculture"] = other.getAgricultureHistory(iTurn)
		else:
			values["economy"] = values["industry"] = values["agriculture"] = 0
		# <!-- custom: Under fog, the tab's own display rules with its default settings (bRanksAmongKnown, bShowBestKnown): the first version gave exact rival best, worst and average before meeting anyone (Codex's review, round 35).
		# The rank counts only players we have met; best and worst only met rivals whose demographics we can see, best with one such rival and worst with two; the average all rivals, met or not, shown above 3 rivals and rounded to a multiple of 5 (of 5,000 for the values scaled by 1,000).
		# Without fog, exact values for every rival, for debugging. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		bMet = bUs or team.isHasMet(other.getTeam())
		bSeen = bUs or player.canSeeDemographics(i)
		for szKey in rows.keys():
			rows[szKey].append((values[szKey], bUs, bMet, bSeen))
	bFog = saspilot._fogTeam(args) >= 0
	multiples = {"soldiers": 5000, "land": 5000, "population": 5000, "economy": 5, "industry": 5, "agriculture": 5}
	result = {}
	for szKey in rows.keys():
		allRivals = [row[0] for row in rows[szKey] if not row[1]]
		if bFog:
			ranked = [row[0] for row in rows[szKey] if not row[1] and row[2]]
			shown = [row[0] for row in rows[szKey] if not row[1] and row[2] and row[3]]
		else:
			ranked = allRivals
			shown = allRivals
		entry = {"value": ours[szKey], "rank": 1 + len([value for value in ranked if value > ours[szKey]])}
		if len(shown) >= 1:
			entry["rivalBest"] = max(shown)
		if len(shown) >= 2 or (not bFog and shown):
			entry["rivalWorst"] = min(shown)
		if allRivals and (not bFog or len(allRivals) > 3):
			iAverage = sum(allRivals) / len(allRivals)
			if bFog:
				iMultiple = multiples[szKey]
				# <!-- custom: CvInfoScreen.roundToMultiple in integers: Civ4's single-precision FPU (KI#1093) would round 5,000-scaled values in floats. (Claude code Opus 5.5) -->
				iAverage = iAverage + iMultiple / 2
				iAverage -= iAverage % iMultiple
			entry["rivalAverage"] = iAverage
		result[szKey] = entry
	result["rivals"] = len([1 for row in rows["soldiers"] if not row[1]])
	return result


_HELP["environment"] = "The World Advisor's Environment tab: global warming's severity (low, medium or high, as the tab's title), the player's pollution by source (population, buildings, resources, power) and in total, its offsets, impact and sustainability threshold, the world's pollution, offsets, threshold and change rate, the player's share of the responsibility, the warming index, the expected events per turn (as the tab's one-decimal text, exact with the Debug Mode values), the events so far and the player's anger from warming (from 2%, as the tab). As the tab, the severity rating, the warming chances and, before the first event, the responsibility are given in Debug Mode only. args: player."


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
	# <!-- custom: The tab's own thresholds for its LOW, MEDIUM and HIGH title (advc.137). (Claude code Opus 5.5) -->
	szSeverity = "high"
	if data["severityRating"] < 30:
		szSeverity = "low"
	elif data["severityRating"] < 75:
		szSeverity = "medium"
	result = {"player": player.getID(), "severity": szSeverity, "pollution": {"population": data["population"], "buildings": data["buildings"], "resources": data["resources"], "power": data["power"], "total": data["localPollution"]}, "offsets": data["localDefence"], "impact": data["localPollution"] - data["localDefence"], "threshold": data["localThreshold"], "world": {"pollution": data["globalPollution"], "offsets": data["globalDefence"], "threshold": data["threshold"], "changeRate": max(0, data["changeRate"])}, "warmingIndex": data["globalWarmingIndex"], "expectedEventsPerTurn": u"%0.1f" % data["expectedEvents"]}
	# <!-- custom: The tab shows one decimal, and the exact value is the hidden warming chance times a known factor (72 gave 1.44 at Normal speed), so the exact one only with the Debug Mode values (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: The tab shows the anger row from 2% only; the command first gave 1, which the tab hides (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if data["gwPercentAnger"] >= 2:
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


_HELP["statistics"] = "The Info Screen's Statistics tab: minutes played, the player's cities built and razed, religions founded, and per unit type built, killed, lost and current, per building type built; zeros left out. args: player."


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
