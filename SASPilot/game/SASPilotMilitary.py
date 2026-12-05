# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotMilitary: the empire's forces and wars as a player weighs them: the Military Advisor's tabs ('military', 'battles', 'composition'), where a war would be fought ('wartargets', 'rivalcities') and espionage ('espionage', 'spy').
# Split from SASPilotCore.py on 2026-11-28, with 'composition' from SASPilotUnits.py, as the user suggested military as the next part after the techs; espionage joins it, as Codex (GPT-6.2-Sol) grouped it.
# A unit's own fighting, 'targets' and 'odds', stays in SASPilotUnits.py with the unit commands; helpers other files share, such as _unit and _cities, stay in SASPilotCore.py and are reached as saspilot.
# SASPilotCore.py loads it from beside itself, again whenever it changes, and adds its commands and help. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *
# <!-- custom: SASBattleHistory holds the Military Advisor's Battles tab rows, saved in the game through BugData; 'battles' reads them.
# It is already loaded by the advisor's module, so importing it here runs no new code.
# Moved here from SASPilotCore.py with 'battles' (2026-11-28). (Claude code Opus 5.5) -->
import SASBattleHistory
# <!-- custom: getInfoTypeOrFail turns the collector's upgrade target types back into IDs for canUpgradeNow, failing loudly on a type that does not exist rather than passing -1 on (2026-11-29). (Claude code Opus 5.5) -->
from SASUtils import getInfoTypeOrFail

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


_HELP["wartargets"] = (
	"War targets and threats side by side, facts rather than one score.",
	"Per player met: power against ours (per mille, where the scoreboard shows it), our frontier and the distance from their nearest seen city to ours (from 'borders'), cities seen, war, their attitude toward us and whether we are their worst enemy.",
	"Then the diplomatic cost of a war on them: who is Pleased or Friendly with them (angered), who has them as worst enemy or fights them (pleased), who would join a war on them if asked, and their known direct ties that may bring others into a war on them, their defensive pacts, masters and vassals (alsoAtWarWith: the game's own declaration adds further gates and chains, so this is not the full list).",
	"'threat' flags a rival at least as strong as us that is Annoyed or Furious with us, has us as worst enemy or fights us, however far away: an attack from far is rarer but happens.",
	"Sorted by frontier.",
	"args: player.",
)


def cmd_wartargets(args):
	# <!-- custom: Named wartargets, as it first reused the name of the unit command 'targets' and its later definition silently replaced that one until Ruff's F811 caught it. (Claude code Opus 5.5) -->
	# <!-- custom: The user's points at turn 200 of a Large autoplay (2026-11-15): pick a target on more than weakness and nearness, as a war costs attitude with the target's friends (and expansion annoys some anyway), attacking someone's friend angers them, and a strong rival far away rarely attacks but is not harmless.
	# 'relations' and 'borders' each held part of this; this puts it in one row per player. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	team = gc.getTeam(player.getTeam())
	fronts = dict([(row["player"], row) for row in saspilot._command("borders")(args)["players"]])
	relations = saspilot._command("relations")(args)["players"]
	rows = []
	for entry in relations:
		iOther = entry["player"]
		other = gc.getPlayer(iOther)
		otherTeam = gc.getTeam(other.getTeam())
		front = fronts.get(iOther, {})
		row = {"player": iOther, "name": entry["name"], "powerRatioPerMille": entry.get("powerRatioPerMille"), "frontier": front.get("frontier", 0), "closestCityDistance": entry.get("closestCityDistance"),
			"citiesSeen": entry["citiesSeen"], "atWar": entry["atWar"], "attitudeToUs": entry["attitude"][9:], "attitudeValue": entry.get("attitudeValue"),
			"weAreWorstEnemy": bool(not otherTeam.isHuman() and other.getWorstEnemyName() and other.getWorstEnemyName() == team.getName())}
		angered = []
		pleased = []
		joiners = []
		for third in relations:
			if third["player"] == iOther:
				continue
			view = third["viewsOf"].get(entry["name"])
			if view is None:
				continue
			if view["attitude"] in ("PLEASED", "FRIENDLY"):
				angered.append(third["name"])
			if view["worstEnemy"] or view["atWar"]:
				pleased.append(third["name"])
			if view.get("wouldJoinWarIfAsked"):
				joiners.append(third["name"])
		row["angered"] = angered
		row["pleased"] = pleased
		row["wouldJoinIfAsked"] = joiners
		# <!-- custom: A war on a vassal is a war on its master, and a defensive pact brings the partner in; both are known to a player from the Foreign Advisor. (Claude code Opus 5.5) -->
		row["alsoAtWarWith"] = [gc.getPlayer(i).getName() for i in range(gc.getMAX_CIV_PLAYERS()) if gc.getPlayer(i).isAlive() and gc.getPlayer(i).getTeam() != other.getTeam() and gc.getPlayer(i).getTeam() != player.getTeam()
			and team.isHasMet(gc.getPlayer(i).getTeam()) and (otherTeam.isDefensivePact(gc.getPlayer(i).getTeam()) or otherTeam.isVassal(gc.getPlayer(i).getTeam()) or gc.getTeam(gc.getPlayer(i).getTeam()).isVassal(other.getTeam()))]
		if otherTeam.isVassal(player.getTeam()):
			row["ourVassal"] = True
		iRatio = row["powerRatioPerMille"]
		row["threat"] = bool(iRatio is not None and iRatio >= 1000 and (row["attitudeToUs"] in ("ANNOYED", "FURIOUS") or row["weAreWorstEnemy"] or row["atWar"]))
		rows.append(row)
	rows.sort(lambda a, b: cmp(b["frontier"], a["frontier"]))
	return {"players": rows}


_HELP["rivalcities"] = (
	"Rival cities near ours, as a player can judge them: per seen city within 'range' plots of our nearest city (default 12, with owner= keeping one rival), its owner, coast, the bonuses in its radius we do not have, and while we see the city now (always with fog off) its population, capital, the defense bonus its city bar shows, the defenders on it, and an estimate of its food surplus and production from the tiles we have seen, assuming it works its best tiles for its population (under fog the improvements count their XML yield only, and tiles out of sight are counted in tilesOutOfSight but left out).",
	"Out of sight these are null and tilesSeen counts the land seen.",
	"Beside them our cities' population (average and largest) and the game's progress.",
	"args: range, owner, player.",
)


def cmd_rivalcities(args):
	# <!-- custom: The user's next step in choosing a target at turn 200 of a Large autoplay (2026-11-15): look at the nearby cities, how well guarded, which bonuses they have that we lack, their population against ours and the game's stage, their growth and production; estimated from the yields we can see when we cannot look inside. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "rival cities")
	iTeam = saspilot._fogTeam(args)
	iSeeTeam = player.getTeam()
	team = gc.getTeam(iSeeTeam)
	iRange = int(args.get("range", 12))
	ours = saspilot._cities(player)
	if not ours:
		raise ValueError("player %d has no city to measure from" % player.getID())
	game = gc.getGame()
	pops = [city.getPopulation() for city in ours]
	result = {"turn": game.getGameTurn(), "estimatedEndTurn": game.getEstimateEndTurn(), "ourCities": len(ours), "ourAveragePopulation": sum(pops) / len(pops), "ourLargestPopulation": max(pops)}
	iFoodPerPop = gc.getFOOD_CONSUMPTION_PER_POPULATION()
	cities = []
	for iOwner in range(gc.getMAX_CIV_PLAYERS()):
		other = gc.getPlayer(iOwner)
		if iOwner == player.getID() or not other.isAlive() or not team.isHasMet(other.getTeam()):
			continue
		if args.get("owner") is not None and int(args["owner"]) != iOwner:
			continue
		for city in saspilot._cities(other):
			if iTeam >= 0 and not city.isRevealed(iTeam, False):
				continue
			iDistance = min([plotDistance(city.getX(), city.getY(), mine.getX(), mine.getY()) for mine in ours])
			if iDistance > iRange:
				continue
			center = city.plot()
			# <!-- custom: Under fog, population, capital and defense only while we see the city now: the city bar's defense shield needs current sight, and nothing in the source shows the EXE refreshing a fogged city's size or star, so a revealed city out of sight had given them live (the 2026-11-29 collector audit, KI#1113, Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			bLiveFacts = iTeam < 0 or center.isVisible(iSeeTeam, False)
			row = {"owner": iOwner, "ownerName": other.getName(), "name": city.getName(), "x": city.getX(), "y": city.getY(), "distance": iDistance, "population": None,
				"capital": None, "coastal": bool(city.isCoastal(gc.getMIN_WATER_SIZE_FOR_OCEAN())), "defensePercent": None}
			if bLiveFacts:
				row["population"] = city.getPopulation()
				row["capital"] = bool(city.isCapital())
				row["defensePercent"] = city.getDefenseModifier(False)
			# <!-- custom: Defenders only while we see the plot now, as the window shows a city's units; otherwise null, not an empty list, which would read as undefended. (Claude code Opus 5.5) -->
			row["defenders"] = None
			if iTeam < 0 or center.isVisible(iSeeTeam, False):
				units = [center.getUnit(i) for i in range(center.getNumUnits())]
				# <!-- custom: CyUnit.canDefend takes the plot, unlike CvUnit::canDefend's default argument: canDefend() failed with a Boost ArgumentError on the first run. (Claude code Opus 5.5) -->
				row["defenders"] = [{"unit": gc.getUnitInfo(unit.getUnitType()).getType(), "strength": unit.baseCombatStr(), "damage": unit.getDamage()} for unit in units if unit.canDefend(center) and not unit.isInvisible(iSeeTeam, False)]
			lacking = {}
			tiles = []
			iDarkTiles = 0
			for i in range(gc.getNUM_CITY_PLOTS()):
				plot = city.getCityIndexPlot(i)
				if plot is None or plot.isNone() or (iTeam >= 0 and not plot.isRevealed(iTeam, False)):
					continue
				iBonus = plot.getBonusType(iSeeTeam)
				iPlotOwner = plot.getOwner()
				if iTeam >= 0:
					iPlotOwner = plot.getRevealedOwner(iTeam, False)
				if iBonus >= 0 and iPlotOwner == iOwner and player.getNumAvailableBonuses(iBonus) == 0:
					lacking[gc.getBonusInfo(iBonus).getType()] = True
				# <!-- custom: Under fog a tile out of sight is counted but left out of the estimate: calculateNatureYield reads its live feature and extra yield, so a forest chopped out of sight changed the estimate (the 2026-11-29 collector audit, KI#1113, Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				if iTeam >= 0 and i != 0 and not plot.isVisible(iSeeTeam, False):
					if iPlotOwner == iOwner:
						iDarkTiles += 1
					continue
				# <!-- custom: Yields from what we have seen: the plot's nature for our team plus the improvement we last saw there, for the owner, not the live yield, which would tell of improvements built out of sight. (Claude code Opus 5.5) -->
				iImprovement = plot.getImprovementType()
				if iTeam >= 0:
					iImprovement = plot.getRevealedImprovementType(iTeam, False)
				yields = []
				# <!-- custom: Both yield calls are bound with some enum types themselves, so plain ints failed with Boost ArgumentErrors on the first runs: calculateNatureYield wants YieldTypes and TeamTypes, calculateImprovementYieldChange YieldTypes but ints for the improvement and player. (Claude code Opus 5.5) -->
				# <!-- custom: Under fog only the improvement's own XML yield: calculateImprovementYieldChange applies the plot's revealed owner's techs, civics and routes and checks live irrigation, which we may not know; passing our player first still left the owner's modifiers in (the 2026-11-29 collector audit, KI#1113, Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				for iYield in range(3):
					iAmount = plot.calculateNatureYield(YieldTypes(iYield), TeamTypes(iSeeTeam), False)
					if iImprovement >= 0 and iTeam >= 0:
						iAmount += gc.getImprovementInfo(iImprovement).getYieldChange(iYield)
					elif iImprovement >= 0:
						iAmount += plot.calculateImprovementYieldChange(iImprovement, YieldTypes(iYield), iOwner, False)
					yields.append(max(0, iAmount))
				if i == 0:
					center_yields = yields
				elif iPlotOwner == iOwner:
					tiles.append(yields)
			row["bonusesWeLack"] = sorted(lacking.keys())
			# <!-- custom: Best tiles by food twice plus production plus commerce, as a city governor favours food; the estimate ignores specialists, buildings, health and happiness, so it is a rough guide. (Claude code Opus 5.5) -->
			tiles.sort(lambda a, b: cmp(2 * b[0] + b[1] + b[2], 2 * a[0] + a[1] + a[2]))
			# <!-- custom: Without the city's size, as under fog out of sight, no worked tiles to choose: estimate stays null, and tilesSeen still tells how much land was seen (the 2026-11-29 collector audit, KI#1113, Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if row["population"] is None:
				row["estimate"] = None
				row["tilesSeen"] = len(tiles) + iDarkTiles
				cities.append(row)
				continue
			worked = tiles[:city.getPopulation()]
			row["estimate"] = {"foodSurplus": center_yields[0] + sum([t[0] for t in worked]) - iFoodPerPop * city.getPopulation(), "production": center_yields[1] + sum([t[1] for t in worked]),
				"commerce": center_yields[2] + sum([t[2] for t in worked]), "tilesSeen": len(tiles) + iDarkTiles, "tilesOutOfSight": iDarkTiles, "tilesWorked": len(worked)}
			cities.append(row)
	cities.sort(lambda a, b: cmp(a["distance"], b["distance"]))
	result["cities"] = cities
	return result


# <!-- custom: The rows' slots as SASBattleHistory writes them (recordCombatResult, recordCombatRetreat, _getEntryWithCapture, _getEntryWithPlotContext, _getEntryWithUnitContext); older rows are shorter, so a missing slot gives no field. (Claude code Opus 5.5) -->
_BATTLE_CITY_CONTEXT = {0: None, 1: "defended", 2: "captured"}


def _battleSlot(entry, i):
	if len(entry) > i:
		return entry[i]
	return None


def _battleRow(entry, iPlayer, battle):
	# <!-- custom: Slots through _battleSlot rather than a nested function, as Civ4's Python code avoids closures (AGENTS.md). (Claude code Opus 5.5) -->
	# <!-- custom: Since 2026-11-29 the slots come decoded by the Battles tab's own CvMilitaryAdvisor.collectBattleEntry (battle), as this had read the raw slots itself (the collector audit); captures, plot and unit context stay SASBattleHistory's, which the tab reads too. (Claude code Opus 5.5) -->
	bRetreat = battle["retreat"]
	if bRetreat:
		szOutcome = battle["winner"] == iPlayer and "retreated" or "theirRetreat"
	else:
		szOutcome = battle["winner"] == iPlayer and "won" or "lost"
	row = {"turn": battle["turn"], "outcome": szOutcome, "x": battle["x"], "y": battle["y"]}
	if bRetreat:
		row.update({"attacker": battle["attacker"], "defender": battle["defender"], "attackerUnit": saspilot._typeOrNone(gc.getUnitInfo, battle["attackerUnit"]), "defenderUnit": saspilot._typeOrNone(gc.getUnitInfo, battle["defenderUnit"])})
	else:
		row.update({"winner": battle["winner"], "loser": battle["loser"], "winnerUnit": saspilot._typeOrNone(gc.getUnitInfo, battle["winnerUnit"]), "loserUnit": saspilot._typeOrNone(gc.getUnitInfo, battle["loserUnit"])})
	# <!-- custom: A retreat always records end strength, even when there was no matching combat callback for start/max strength.
	# The writer zero-pads that missing block.
	# Older lethal rows can have start/max without end strength.
	# Report each block only when recorded, in the game's units (1430 is 14.3). See KI#1110. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	strength = {}
	if battle["defenderMax"]:
		if not bRetreat:
			row.update({"attacker": battle["attacker"], "defender": battle["defender"]})
		strength.update({"attackerStart": battle["attackerStart"], "attackerMax": battle["attackerMax"], "defenderStart": battle["defenderStart"], "defenderMax": battle["defenderMax"]})
	if bRetreat or (strength and battle["endRecorded"]):
		strength.update({"attackerEnd": battle["attackerEnd"], "defenderEnd": battle["defenderEnd"]})
	if strength:
		row["strengthX100"] = strength
	if _battleSlot(entry, 15):
		row["captured"] = {"by": _battleSlot(entry, 13), "unit": saspilot._typeOrNone(gc.getUnitInfo, _battleSlot(entry, 14)), "count": _battleSlot(entry, 15)}
	# <!-- custom: The plot context as the tab shows it, through its observer check (KI#335), from the decoded battle. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	(iTerrain, iFeature, iHillPeak, iCity) = (battle["terrain"], battle["feature"], battle["hillPeakTerrain"], battle["cityContext"])
	if iTerrain is not None and iTerrain >= 0:
		row["terrain"] = saspilot._typeOrNone(gc.getTerrainInfo, iTerrain)
		row["feature"] = saspilot._typeOrNone(gc.getFeatureInfo, iFeature)
		row["hillOrPeak"] = saspilot._typeOrNone(gc.getTerrainInfo, iHillPeak)
		row["city"] = _BATTLE_CITY_CONTEXT.get(iCity)
	(iAttackerXP, bAttackerGG, iDefenderXP, bDefenderGG) = SASBattleHistory.getUnitContext(entry)
	if iAttackerXP >= 0 or iDefenderXP >= 0:
		experience = {}
		if iAttackerXP >= 0:
			experience.update({"attacker": iAttackerXP, "attackerGreatGeneral": bool(bAttackerGG)})
		if iDefenderXP >= 0:
			experience.update({"defender": iDefenderXP, "defenderGreatGeneral": bool(bDefenderGG)})
		row["experience"] = experience
	return row


_HELP["battles"] = (
	"The Military Advisor's Battles tab: our battles as the save records them, newest first, each with its turn, our side's outcome (won, lost, retreated, or theirRetreat), the winner and loser (attacker and defender for a retreat) with their unit types, the plot with its terrain, feature, hill or peak and whether it was a city defended or captured, the attacker's and defender's strength at the start, their maximum and their strength at the end, times 100 (strengthX100), a unit captured after it, and each side's experience and whether it had a Great General.",
	"since= a turn, limit= rows (default 50).",
	"args: player, since, limit.",
)


def cmd_battles(args):
	# <!-- custom: The 2026-11-22 tab audit found no command for the Battles tab, which an agent at war needs (which units won where, against what), and reading its 143-row table through the UI cost a screen per look.
	# Under fog, refuse another team's history even in a role that can select that team. See KI#1110. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "battle history")
	iPlayer = player.getID()
	iSince = int(args.get("since", -1))
	iLimit = int(args.get("limit", 50))
	if iLimit < 0:
		raise ValueError("limit must be nonnegative")
	# <!-- custom: Entries the tab drops, with an invalid unit type, are dropped here too (collectBattleEntry gives None); the tab's advisor object is a fresh one set to the player, as for 'military'. (Claude code Opus 5.5) -->
	import CvMilitaryAdvisor
	import CvScreenEnums
	view = CvMilitaryAdvisor.CvMilitaryAdvisor(CvScreenEnums.MILITARY_ADVISOR)
	view.iActivePlayer = iPlayer
	# <!-- custom: Counted with the tab's cheap shown test, and only the newest limit entries decoded, as the history has no cap (Codex's review).
	# With fog on, the observer is the fog's team, which the guard above makes ours, and nothing is revealed; with fog off every plot is, as before: a first version revealed them only in Debug Mode, so fog=0 hid plots by player= (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	entries = [entry for entry in SASBattleHistory.getEntriesForPlayer(iPlayer) if len(entry) >= 7 and entry[0] >= iSince and view.isBattleEntryShown(entry)]
	entries.reverse()
	iFogTeam = saspilot._fogTeam(args)
	bReveal = iFogTeam < 0
	rows = [_battleRow(entry, iPlayer, view.collectBattleEntry(entry, iFogTeam, bReveal)) for entry in entries[:iLimit]]
	return {"player": iPlayer, "total": len(entries), "battles": rows}


_HELP["military"] = (
	"The Military Advisor's Summary, read through the tab's own collector:",
	"Units in all, military and civilian.",
	"Military units by domain.",
	"Where all units stand as the tab splits it (ownCity, ownLand, allied, neutral, enemyLand, wild, atSea).",
	"The wounded military units by ID.",
	"Every unit whose type can upgrade, as the tab counts them, with its targets, cheapest cost and canUpgradeNow (affordable and allowed where it stands this turn), and the tab's total.",
	"Great General progress and generals created.",
	"Cities with walls and castles.",
	"args: player.",
)


def cmd_military(args):
	# <!-- custom: From a visual pass over SAS's Military Advisor Summary at turn 265 of the modern baseline (2026-11-14): SASPilot had the unit list but not what it adds up to, and the Summary's "Upgradeable: 24, total cost 2574" gave no way to act on it.
	# Read through the tab's own collector, collectSummaryData, since 2026-11-29: this had counted the units itself and disagreed with the tab (the collector audit): its domains counted civilians too, its wounded included civilians, its "neutral" was all unowned land where the tab tells wild land from open sea and allied ground from neutral, and its upgrades were only those affordable where the unit stands.
	# The tab's upgrades are those open to the unit's type (upgradeAvailable and canTrain); canUpgradeNow, the game's own canUpgrade, adds whether one can be done this turn, gold and place included, and respects an SAS tech gate such as the Rifleman's Military Tradition. (Claude code Opus 5.5) -->
	import CvMilitaryAdvisor
	import CvScreenEnums
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "the Military Advisor's summary")
	view = CvMilitaryAdvisor.CvMilitaryAdvisor(CvScreenEnums.MILITARY_ADVISOR)
	view.iActivePlayer = player.getID()
	view.initDefines()
	data = view.collectSummaryData()
	for row in data["upgrade_rows"]:
		unit = player.getUnit(row["id"])
		row["canUpgradeNow"] = bool([1 for szType in row["to"] if unit.canUpgrade(getInfoTypeOrFail(szType), False)])
	defenses = {}
	for szClass in ("BUILDINGCLASS_WALLS", "BUILDINGCLASS_CASTLE"):
		iClass = saspilot._findOptionalInfoType(szClass)
		if iClass >= 0:
			iBuilding = gc.getCivilizationInfo(player.getCivilizationType()).getCivilizationBuildings(iClass)
			defenses[szClass[14:]] = len([city for city in saspilot._cities(player) if iBuilding >= 0 and city.getNumBuilding(iBuilding) > 0])
	# <!-- custom: Generals created too: checking why a turn-301 autoplay save showed "0 / 29" took a 'py' snippet three times (2026-11-21). (Claude code Opus 5.5) -->
	return {"units": data["total"], "military": data["military"], "civilian": data["civilian"], "byDomain": {"DOMAIN_LAND": data["land"], "DOMAIN_SEA": data["sea"], "DOMAIN_AIR": data["air"]}, "where": {"ownCity": data["in_cities"], "ownLand": data["in_own_territory"], "allied": data["in_allied"], "neutral": data["in_neutral"], "enemyLand": data["in_enemy"], "wild": data["in_wild"], "atSea": data["at_sea"]}, "wounded": data["wounded_rows"], "upgradeable": data["upgrade_rows"], "upgradeTotalCost": data["upgrade_total"], "greatGeneralProgress": player.getCombatExperience(), "greatGeneralThreshold": player.greatPeopleThreshold(True), "greatGeneralsCreated": player.getGreatGeneralsCreated(), "cities": player.getNumCities(), "citiesWith": defenses}


_HELP["espionage"] = (
	"The espionage screen: per team met, the points gathered against it, the spending weight given to it and whether its counterespionage against us is active (theirCounterespionageActive, the + the screen marks, and with fog off also theirCounterespionageTurns).",
	"With team and weight (0 to 99), set that weight as the active player, through the message the screen's +/- buttons send, which lands on a later update: the reply names it as pending.",
	"args: team, weight, player.",
)


def cmd_espionage(args):
	# <!-- custom: SASPilot had nothing for espionage (2026-11-14): no points per rival, no spending weights, which the Espionage Advisor sets with its +/- buttons. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	# <!-- custom: Under fog only our own team's points and weights, which the Espionage tab shows only for us (the 2026-11-29 collector audit (KI#1113), Codex's triage). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	saspilot._requireOwnTeamUnderFog(args, player, "espionage")
	team = gc.getTeam(player.getTeam())
	if args.get("team") is not None:
		iTeam = int(args["team"])
		if iTeam < 0 or iTeam >= gc.getMAX_CIV_TEAMS() or iTeam == player.getTeam() or not team.isHasMet(iTeam):
			raise ValueError("team %d is not a team the player has met" % iTeam)
		if args.get("weight") is None:
			raise ValueError("team needs weight, the new spending weight")
		# <!-- custom: Through the game's message, as the tab's +/- buttons (CvForeignDiplomacyAdvisor.handleEspionageInput) send it, so it reaches every machine in multiplayer; the local setter changed this one only.
		# The message is stamped with the active player, so only that player's weights can be set (the 2026-11-29 collector audit, KI#1113, Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		# <!-- custom: The DLL clamps a weight to 0..99, so weight=100 replied pending 100 while 99 applied (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if int(args["weight"]) < 0 or int(args["weight"]) > 99:
			raise ValueError("weight must be 0 to 99, as the game clamps it")
		if player.getID() != saspilot._activePlayerId():
			raise ValueError("a spending weight is sent as the active player, %d; player %d's cannot be set" % (saspilot._activePlayerId(), player.getID()))
		CyMessageControl().sendEspionageSpendingWeightChange(iTeam, int(args["weight"]) - player.getEspionageSpendingWeightAgainstTeam(iTeam))
		# <!-- custom: The message lands on a later game update, so this reply's weight is still the old one: at turn 310, weight=5 replied 0 and the next 'espionage' 5. (Claude code Opus 5.5) -->
		pending = {"team": iTeam, "weight": int(args["weight"])}
	teams = []
	# <!-- custom: The tab marks only whether their counterespionage against us is active (+ after the multiplier, getEspionageMultiplierAgainstTarget's turns > 0), so under fog the turns left become theirCounterespionageActive; with fog off the exact turns stay (the 2026-11-29 collector audit, KI#1113, Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	bFog = saspilot._fogTeam(args) >= 0
	for iTeam in range(gc.getMAX_CIV_TEAMS()):
		if iTeam == player.getTeam() or not gc.getTeam(iTeam).isAlive() or not team.isHasMet(iTeam):
			continue
		teams.append({"team": iTeam, "leaders": [gc.getPlayer(i).getName() for i in range(gc.getMAX_CIV_PLAYERS()) if gc.getPlayer(i).isAlive() and gc.getPlayer(i).getTeam() == iTeam], "points": team.getEspionagePointsAgainstTeam(iTeam), "weight": player.getEspionageSpendingWeightAgainstTeam(iTeam), "theirCounterespionageActive": gc.getTeam(iTeam).getCounterespionageTurnsLeftAgainstTeam(player.getTeam()) > 0})
		if not bFog:
			teams[-1]["theirCounterespionageTurns"] = gc.getTeam(iTeam).getCounterespionageTurnsLeftAgainstTeam(player.getTeam())
	reply = {"teams": teams}
	if args.get("team") is not None:
		reply["pending"] = pending
	return reply


_HELP["spy"] = (
	"What a spy could do where it stands, as the window's espionage popups offer it: the plot's owner (target), our espionage points against that team, and missions: each mission with its cost, and for a mission with a target (a building, unit, project, tech, civic or religion), each target with its cost.",
	"Run one with 'mission' as the window's click does: mission=MISSION_ESPIONAGE data1=<mission> data2=<data>.",
	"args: unit, player.",
)


def cmd_spy(args):
	# <!-- custom: In C++, as the costs depend on the spy, which the Python bindings do not pass; see getSASPilotEspionageJson (2026-11-14). (Claude code Opus 5.5) -->
	unit = saspilot._unit(args)
	saspilot._requireOwnTeamUnderFog(args, gc.getPlayer(unit.getOwner()), "a spy's missions")
	missions = saspilot.RawJson(saspilot._saspilotGame("getSASPilotEspionageJson").getSASPilotEspionageJson(unit.getOwner(), unit.getID()))
	# <!-- custom: A spy sent to Madrid at turn 274 of the modern baseline (2026-11-14) arrived after Kublai had captured it, and 'spy' gave a bare [] there: the 40 points held against Kublai paid for no mission, as the window's popup lists only those it could.
	# Name the plot's owner and the points against that team, so an empty list says why. (Claude code Opus 5.5) -->
	iOwner = unit.plot().getOwner()
	if iOwner < 0:
		return {"target": None, "points": None, "missions": missions}
	iTargetTeam = gc.getPlayer(iOwner).getTeam()
	reply = {"target": iOwner, "targetName": gc.getPlayer(iOwner).getName(), "points": gc.getTeam(unit.getTeam()).getEspionagePointsAgainstTeam(iTargetTeam), "missions": missions}
	# <!-- custom: At Oporto on turn 283 (2026-11-14), with 901 points against Roosevelt, 'spy' still gave no missions: the spy had moved that turn, and CvUnit::canEspionage refuses a spy that moved or attacked this turn, or one the target team can see.
	# 'blocked' names the first such reason, so the agent waits a turn instead of guessing. (Claude code Opus 5.5) -->
	if unit.hasMoved():
		reply["blocked"] = "moved this turn; a spy can act only on a turn it has not moved"
	elif unit.isMadeAttack():
		reply["blocked"] = "attacked this turn"
	elif not unit.isInvisible(iTargetTeam, False):
		# <!-- custom: Under fog, naming the detection would tell more than the window, which only greys the button (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		if saspilot._fogTeam(args) >= 0:
			reply["blocked"] = "no mission can start here this turn"
		else:
			reply["blocked"] = "the target team can see this spy"
	return reply


_HELP["composition"] = (
	"The Military Advisor's Composition tab: the player's units that can fight, counted by unit type, by combat type and by promotion held, most first, as the tab's three tables.",
	"args: player.",
)


def _sortedCounts(counts, getInfo):
	rows = [{"type": getInfo(i).getType(), "count": counts[i]} for i in counts.keys()]
	rows.sort(lambda a, b: cmp(b["count"], a["count"]) or cmp(a["type"], b["type"]))
	return rows


def cmd_composition(args):
	# <!-- custom: The 2026-11-22 tab audit left military/COMPOSITION with no command, as it was countable from 'units'; the user's rule since: what the game shows a player belongs in the API.
	# Counted by the tab's own collectCompositionData on a new advisor object set to this player, whose constructor sets only constants, so the open screen's state stays untouched; BUG's Military Advisor, the other choice in its options, has no such tab. (Claude code Opus 5.5) -->
	import CvMilitaryAdvisor
	import CvScreenEnums
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "unit composition")
	view = CvMilitaryAdvisor.CvMilitaryAdvisor(CvScreenEnums.MILITARY_ADVISOR)
	view.iActivePlayer = player.getID()
	(units, promotions, combats) = view.collectCompositionData()
	return {"player": player.getID(), "units": _sortedCounts(units, gc.getUnitInfo), "combatTypes": _sortedCounts(combats, gc.getUnitCombatInfo), "promotions": _sortedCounts(promotions, gc.getPromotionInfo)}
