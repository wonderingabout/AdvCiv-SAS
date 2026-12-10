# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotCities: running a city as a player does: reading it ('cities', 'city'), what it builds ('buildable', 'trainable', 'produce', 'dequeue', 'hurry') and who works where ('citizens', 'work', 'specialist', 'emphasize').
# Split from SASPilotCore.py on 2026-11-28, the third part moved out by topic; grouped by concept rather than by the game's screens, as the user asked, so production and citizens share one module as a player manages both from the city.
# The helpers other commands share, such as _city and _cityBrief, stay there and are reached as saspilot.
# SASPilotCore.py loads it from beside itself, again whenever it changes, and adds its commands and help. (Claude code Opus 5.5) -->

from CvPythonExtensions import *
# <!-- custom: getInfoTypeOrFail finds the unit types 'trainable' lists; the first move left it out, as the name came from SASPilotCore' own from-import, and 'trainable' raised NameError in game (2026-11-28). (Claude code Opus 5.5) -->
from SASUtils import getInfoTypeOrFail
# <!-- custom: SASCurrentDefines reads the trade route defines the city screen's own trade route collector takes (MAX_TRADE_ROUTES, USE_KMOD_TRADE_CULTURE), as python_define_reads_cached.py requires. (Claude code Opus 5.5) -->
import SASCurrentDefines
# <!-- custom: The city screen's per-panel collectors, collectTradeRouteRows and collectMaintenanceTimes100, which 'city' reads (2026-11-29). (Claude code Opus 5.5) -->
import CvMainInterface
# <!-- custom: BUG's Raw Yields tracker, which 'city' fills from the city screen's rows for its yield breakdown. (Claude code Opus 5.5) -->
import RawYields

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


# <!-- custom: While a Settler or Worker (bFood) is built, foodDifference reads 0 because K-Mod's CvCity::foodDifference caps it there, yet the surplus goes into production.
# At turn 18 of the Continents game (2026-11-19) that 0 led to trading a food for a hammer during the Worker, which changed nothing; the user pointed out that food is production then. (Claude code Opus 5.5) -->
def _foodProduction(city):
	bFoodProduction = city.isFoodProduction()
	result = {"foodProduction": bFoodProduction}
	if bFoodProduction:
		result["foodSurplusToProduction"] = max(0, city.getYieldRate(YieldTypes.YIELD_FOOD) - city.foodConsumption(False, 0))
	return result


def _hurryOptions(city):
	# <!-- custom: Each hurry kind as the city screen's buttons show it, shared by 'city' and 'hurry'.
	# canHurry alone said false with no reason; civicAllows tells a civic that does not allow it (Slavery, Universal Suffrage) from a city that cannot use it now, such as an empty queue or a population cap.
	# The costs only for an order that can be hurried: with an empty queue or a process, a population rush compared no production against a MAX_INT target, which trips a Debug DLL assertion (Codex's review, 2026-11-28), so they are null then; 'hurry' had asked for them regardless. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	player = gc.getPlayer(city.getOwner())
	bHurryable = city.getOrderQueueLength() > 0 and not city.isProductionProcess()
	options = []
	for i in range(gc.getNumHurryInfos()):
		row = {"hurry": gc.getHurryInfo(i).getType(), "civicAllows": bool(player.canHurry(i)), "can": bool(city.canHurry(i, False)), "goldCost": None, "populationCost": None, "production": None, "overflowProduction": None, "overflowGold": None}
		if bHurryable:
			row["goldCost"] = city.hurryGold(i)
			row["populationCost"] = city.hurryPopulation(i)
			row["production"] = city.hurryProduction(i)
			# <!-- custom: What the rush carries into the next build, as BUG's Whip Assist shows it beside the production bar: hammers, and the gold that hammers beyond the overflow cap become (advc.064); Codex's gap audit found the replies lacked it (2026-12-10).
			# Read with the screen's own call and its "count current production" option, so the figures are the bar's. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			bCountCurrent = CvMainInterface.CityScreenOpt.isWhipAssistOverflowCountCurrentProduction()
			# <!-- custom: The game answers -1 for a hurry the city cannot use, such as one its civics do not allow, so that reads as no figure. (Claude code Opus 5.5) -->
			for (szKey, bProduction) in (("overflowProduction", True), ("overflowGold", False)):
				iOverflow = city.getHurryOverflow(i, bProduction, bCountCurrent)
				if iOverflow >= 0:
					row[szKey] = iOverflow
		options.append(row)
	return options


# <!-- custom: The Raw Yields lines by name, in BUG's order, the four tile lines first; its modifiers are percents. (Claude code Opus 5.5) -->
_RAW_YIELD_KEYS = (
	("workedTiles", RawYields.WORKED_TILES),
	("cityTiles", RawYields.CITY_TILES),
	("ownedTiles", RawYields.OWNED_TILES),
	("allTiles", RawYields.ALL_TILES),
	("domesticTrade", RawYields.DOMESTIC_TRADE),
	("foreignTrade", RawYields.FOREIGN_TRADE),
	("buildings", RawYields.BUILDINGS),
	("corporations", RawYields.CORPORATIONS),
	("specialists", RawYields.SPECIALISTS),
	("baseModifierPercent", RawYields.BASE_MODIFIER),
	("productionModifierPercent", RawYields.PRODUCTION_MODIFIER),
)


def _namedRates(rates):
	# <!-- custom: Yields and commerce by name, as 'domestic' gives them: a bare [31, 49, 97] leaves the reader to know the order. (Claude code Opus 5.5) -->
	result = dict(rates)
	result["yields"] = dict([(gc.getYieldInfo(i).getType()[len("YIELD_"):], rates["yields"][i]) for i in range(YieldTypes.NUM_YIELD_TYPES)])
	result["commerce"] = dict([(gc.getCommerceInfo(i).getType()[len("COMMERCE_"):], rates["commerce"][i]) for i in range(CommerceTypes.NUM_COMMERCE_TYPES)])
	return result


def _cityFull(city):
	result = saspilot._cityBrief(city)
	iOwner = city.getOwner()
	result["food"] = city.getFood()
	result["growthThreshold"] = city.growthThreshold()
	result["foodDifference"] = city.foodDifference(True)
	result.update(_foodProduction(city))
	result["production"] = city.getProduction()
	# <!-- custom: With an empty queue the game returns MAX_INT, which came back as 2147483647 (fog-on playthrough, 2026-11-13); give null instead, as nothing is being produced. (Claude code Opus 5.5) -->
	result["productionNeeded"] = None
	if city.getOrderQueueLength() > 0:
		result["productionNeeded"] = city.getProductionNeeded()
	# <!-- custom: The city screen's production bar and its buttons, which the user listed at turn 303 of the ASOKA save (2026-11-28) as what an agent still lacked: the hammers each turn adds with the city's modifiers (yieldRate has only the raw hammers), the overflow carried in and a chop's stored production, and the draft and hurry details beyond 'hurry's costs. (Claude code Opus 5.5) -->
	player = gc.getPlayer(iOwner)
	result["productionPerTurn"] = city.getCurrentProductionDifference(False, False)
	result["productionModifierPercent"] = city.getProductionModifier()
	result["overflowProduction"] = city.getOverflowProduction()
	result["featureProduction"] = city.getFeatureProduction()
	iConscript = city.getConscriptUnit()
	result["draft"] = {"can": bool(city.canConscript()), "unit": saspilot._typeOrNone(gc.getUnitInfo, iConscript), "populationCost": city.getConscriptPopulation(), "minPopulation": city.conscriptMinCityPopulation(), "angerTurnsLeft": city.getConscriptAngerTimer(), "angerTurnsPerDraft": city.flatConscriptAngerLength(), "draftedThisTurn": player.getConscriptCount(), "draftsPerTurn": player.getMaxConscript()}
	result["hurry"] ={"angerTurnsLeft": city.getHurryAngerTimer(), "angerTurnsPerHurry": city.flatHurryAngerLength(), "options": _hurryOptions(city)}
	result["yieldRate"] = saspilot._yields(city.getYieldRate)
	result["commerceRate"] = [city.getCommerceRate(CommerceTypes(i)) for i in range(CommerceTypes.NUM_COMMERCE_TYPES)]
	result["culture"] = city.getCulture(iOwner)
	result["cultureThreshold"] = city.getCultureThreshold()
	result["happy"] = city.happyLevel()
	result["unhappy"] = city.unhappyLevel(0)
	result["health"] = city.goodHealth()
	result["unhealth"] = city.badHealth(False)
	result["buildings"] = [gc.getBuildingInfo(i).getType() for i in range(gc.getNumBuildingInfos()) if city.getNumRealBuilding(i) > 0]
	result["specialists"] = dict([(gc.getSpecialistInfo(i).getType(), city.getSpecialistCount(i)) for i in range(gc.getNumSpecialistInfos()) if city.getSpecialistCount(i) > 0])
	# <!-- custom: A settled Great Scientist joined Utica as a free specialist at turn 105 (2026-11-13), which 'specialists' (getSpecialistCount) did not show, so the join looked to have failed. (Claude code Opus 5.5) -->
	result["freeSpecialists"] = dict([(gc.getSpecialistInfo(i).getType(), city.getFreeSpecialistCount(i)) for i in range(gc.getNumSpecialistInfos()) if city.getFreeSpecialistCount(i) > 0])
	# <!-- custom: The city screen's religion and corporation icons and its resistance count; after Gondar was taken at turn 146 of the fog-on playthrough (2026-11-13), 'city' said nothing of its Christianity, of its being that religion's holy city, or of the turns of unrest. (Claude code Opus 5.5) -->
	result["religions"] = [gc.getReligionInfo(i).getType() for i in range(gc.getNumReligionInfos()) if city.isHasReligion(i)]
	result["holyCityOf"] = [gc.getReligionInfo(i).getType() for i in range(gc.getNumReligionInfos()) if city.isHolyCityByType(i)]
	result["corporations"] = [gc.getCorporationInfo(i).getType() for i in range(gc.getNumCorporationInfos()) if city.isHasCorporation(i)]
	result["occupationTurns"] = city.getOccupationTimer()
	# <!-- custom: Maintenance as the city screen shows it, times 100 with inflation, from its own collectMaintenanceTimes100: this gave the raw getMaintenance, without inflation and cut to whole gold (the collector audit, 2026-11-29). (Claude code Opus 5.5) -->
	# <!-- custom: The city screen's panels in one call, collectCityScreen, which gathers each panel's collector, so a new panel reaches here too. See KI#1114. (Claude code Opus 5.5) -->
	cityScreen = CvMainInterface.collectCityScreen(city, SASCurrentDefines.getInt("MAX_TRADE_ROUTES"), SASCurrentDefines.getInt("USE_KMOD_TRADE_CULTURE") != 0)
	result["maintenanceX100"] = cityScreen["maintenanceTimes100"]
	# <!-- custom: What else the city screen shows: its trade routes with each partner and the commerce it brings, the defense bonus and its bombard damage, and Great People progress.
	# The user asked at turn 141 of the turn-0 game (2026-11-14) whether SASPilot has the city screen's details; trade routes in particular need explored land and contact (a world map widens them), and 'city' had none of these. (Claude code Opus 5.5) -->
	# <!-- custom: The routes as the city screen's trade route panel shows them, from its own collectTradeRouteRows (the collector audit, 2026-11-29): this read commerce only, through calculateTradeProfit rather than the panel's TradeUtil, and no trade culture.
	# yields by type, times 100 under fractional trade as the panel shows them; tradeCultureX100 only where the panel shows it. (Claude code Opus 5.5) -->
	routes = []
	for row in cityScreen["tradeRoutes"]:
		partner = row["city"]
		entry = {"city": partner.getName(), "owner": partner.getOwner(), "commerce": row["yields"][int(YieldTypes.YIELD_COMMERCE)], "yields": list(row["yields"])}
		if row["showTradeCulture"]:
			entry["tradeCultureX100"] = row["tradeCultureTimes100"]
		routes.append(entry)
	result["tradeRoutes"] = {"slots": city.getTradeRoutes(), "fractional": bool(CvMainInterface.TradeUtil.isFractionalTrade()), "routes": routes}
	# <!-- custom: The city screen's building list, each building with the effects the list shows, and BUG's Raw Yields breakdown per yield, from the screen's own collectBuildingRows and fillRawYieldTracker (the collector audit, 2026-11-29; see KI#1113), which 'city' had neither of: tiles worked, the city's other workable tiles, its owned and all tiles in its radius (each with its plot count), trade, buildings, corporations, specialists, and the base and production modifiers in percent. (Claude code Opus 5.5) -->
	result["buildingEffects"] = [{"building": gc.getBuildingInfo(row["building"]).getType(), "count": row["count"], "active": row["active"], "happiness": row["happiness"], "health": row["health"], "yields": row["yields"], "greatPeopleRate": row["greatPeopleRate"], "commerce": row["commerce"]} for row in cityScreen["buildings"]]
	# <!-- custom: What buildings, specialists, trade routes and resources give, from the city screen's own totals: in the brief reply, the buildings' effects one by one are left out (the user's idea, 2026-12-04). (Claude code Opus 5.5) -->
	result["totals"] = dict([(szSource, _namedRates(effects)) for (szSource, effects) in cityScreen["totals"].items()])
	# <!-- custom: The same total before it is rounded down, and what each total is made of, as the screen's hover shows (the user's idea, 2026-12-04).
	# Trade is in hundredths there, as the screen counts it: Civ4's Python made 15.6 of them 15.600000381469727. (Claude code Opus 5.5) -->
	trade = result["totals"]["tradeRoutes"]
	trade["exactYieldsX100"] = _namedRates({"yields": trade.pop("exactYields"), "commerce": [0] * CommerceTypes.NUM_COMMERCE_TYPES})["yields"]
	result["totalsBy"] = {}
	for (szSource, rows) in cityScreen["totalsSources"].items():
		result["totalsBy"][szSource] = []
		for (szName, effects) in rows:
			row = _namedRates(effects)
			row["name"] = saspilot._plainText(szName)
			for szKey in ("yields", "commerce"):
				row[szKey] = dict([(szType, amount) for (szType, amount) in row[szKey].items() if amount])
			# <!-- custom: sas-ci-string-compare-exemption: The screen's own source keys. (Claude code Opus 5.5) -->
			if szSource == "tradeRoutes":
				row["yieldsX100"] = row.pop("yields")
			result["totalsBy"][szSource].append(dict([(szKey, value) for (szKey, value) in row.items() if value]))
	tracker = cityScreen["rawYields"]
	breakdown = {}
	for eYield in RawYields.YIELDS:
		entry = {}
		for (szKey, eType) in _RAW_YIELD_KEYS:
			entry[szKey] = tracker.getYield(eYield, eType)
		# <!-- custom: BUG's tracker keeps the production modifier, which depends on the item built, in iProductionModifier, not in its table, so the table's slot read 0 (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if eYield == YieldTypes.YIELD_PRODUCTION:
			entry["productionModifierPercent"] = tracker.iProductionModifier
		else:
			del entry["productionModifierPercent"]
		breakdown[gc.getYieldInfo(eYield).getType()] = entry
	result["yieldBreakdown"] = breakdown
	# <!-- custom: The city screen's resource panel, from its own collectCityBonusRows (the collector audit, 2026-11-29): each resource the city has, in the panel's order, with its amount and its happiness and health in this city, which 'city' had none of. (Claude code Opus 5.5) -->
	result["resources"] = [{"bonus": gc.getBonusInfo(row["bonus"]).getType(), "amount": row["amount"], "happiness": row["happiness"], "health": row["health"]} for row in cityScreen["resources"]]
	result["yieldBreakdownTiles"] = dict([(szKey, tracker.tileCounts[eType]) for (szKey, eType) in _RAW_YIELD_KEYS[:4]])
	result["defense"] = {"percent": city.getDefenseModifier(False), "damagePercent": city.getDefenseDamage()}
	# <!-- custom: The Great People and Culture panels as collectCityScreen gathered them: progress, rate and threshold as before, now with the breakdown's modifier, sources and turns; and the Culture Breakdown, which 'culture' gives for every city (Codex's review: 'city' gathered both and returned neither). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	result["greatPeople"] = cityScreen["greatPeople"]
	result["cultureBreakdown"] = cityScreen["culture"]
	return result


def _cityOptions(city):
	# <!-- custom: Units, buildings and projects first came as bare lists of types; the city screen shows each with its turns, which decide most choices (fog-on playthrough, 2026-11-13).
	# They are now type -> turns at the current production. (Claude code Opus 5.5) -->
	units = dict([(gc.getUnitInfo(i).getType(), city.getUnitProductionTurnsLeft(i, 0)) for i in range(gc.getNumUnitInfos()) if city.canTrain(i, False, False)])
	buildings = dict([(gc.getBuildingInfo(i).getType(), city.getBuildingProductionTurnsLeft(i, 0)) for i in range(gc.getNumBuildingInfos()) if city.canConstruct(i, False, False, False)])
	projects = dict([(gc.getProjectInfo(i).getType(), city.getProjectProductionTurnsLeft(i, 0)) for i in range(gc.getNumProjectInfos()) if city.canCreate(i, False, False)])
	processes = [gc.getProcessInfo(i).getType() for i in range(gc.getNumProcessInfos()) if city.canMaintain(i, False)]
	hurries = [gc.getHurryInfo(i).getType() for i in range(gc.getNumHurryInfos()) if city.canHurry(i, False)]
	return {"units": units, "buildings": buildings, "projects": projects, "processes": processes, "hurries": hurries}


def _cityAsSeen(city):
	# <!-- custom: What the map shows of a rival's city; its build queue, food and the like are on its city screen, which a player cannot open. (Claude code Fable 5.2) -->
	return {"id": city.getID(), "name": city.getName(), "x": city.getX(), "y": city.getY(), "owner": city.getOwner(), "population": city.getPopulation()}


_HELP["cities"] = (
	"A player's cities, briefly.",
	"args: player.",
)


def cmd_cities(args):
	player = saspilot._player(args)
	iTeam = saspilot._fogTeam(args)
	if iTeam >= 0 and player.getTeam() != iTeam:
		# <!-- custom: With fog on, a rival's cities are the ones the active team has revealed, with what the map shows of them. (Claude code Fable 5.2) -->
		return [{"id": city.getID(), "name": city.getName(), "x": city.getX(), "y": city.getY(), "owner": city.getOwner()} for city in saspilot._cities(player) if city.isRevealed(iTeam, False)]
	return [saspilot._cityBrief(city) for city in saspilot._cities(player)]


_HELP["city"] = (
	"One city in full, with what it can produce now.",
	"Its maintenance is maintenanceX100, times 100 with inflation as the city screen shows it, and its trade routes the city screen's panel: each route's yields by type and commerce, both in hundredths when tradeRoutes.fractional is true (BUG's fractional trade), and tradeCultureX100 where the panel shows trade culture.",
	"buildingEffects lists each building with the effects the city screen's list shows, and yieldBreakdown is BUG's Raw Yields view per yield, by source (tiles worked, other workable, owned and all tiles in the radius, trade, buildings, corporations, specialists) and the base and production modifiers in percent, with yieldBreakdownTiles the plot counts.",
	"Its totals are what its trade routes, resources, buildings and specialists each give it before its percentage bonuses, and totalsBy what each total is made of, trade in hundredths.",
	"'resources' lists each resource the city has, in the resource panel's order, with its amount and its happiness and health there.",
	"greatPeople and cultureBreakdown are the city screen's Great People and Culture Breakdown panels.",
	"All of these come from the city screen's collectCityScreen.",
	"detail=conditions instead gives why the city is unhappy, happy, unhealthy and healthy, as the city screen's tooltips list it: each source (such as OVERCROWDING, HURRY with its turns left, CIVIC with the civic, WAR_WEARINESS, BUILDINGS, BONUSES, POPULATION) and its amount, from the tooltips' own code, and whether the city is in resistance or its owner in anarchy, when the happiness and unhappiness tooltips list no sources though the totals can be nonzero.",
	"The health lines are listed then too.",
	"detail=brief gives the buildings, what they, the specialists, the trade routes and the resources give in total (totals), the city's yields and commerce, growth, production, happiness, health and specialists alone, about an eighth of the whole.",
	"args: city (ID or name), detail (full by default), player.",
)


# <!-- custom: The whole city is about 8,000 characters, most of it each building's effects and where each yield comes from (the user's idea, 2026-12-04). (Claude code Opus 5.5) -->
_CITY_BRIEF = ("id", "name", "population", "food", "foodDifference", "growthThreshold", "foodTurnsLeft", "queue", "productionTurnsLeft", "happy", "unhappy", "health", "unhealth", "culture", "specialists", "religions", "corporations", "buildings", "totals")


def cmd_city(args):
	city = saspilot._city(args)
	iTeam = saspilot._fogTeam(args)
	if iTeam >= 0 and gc.getPlayer(city.getOwner()).getTeam() != iTeam:
		# <!-- custom: A rival's city in sight first came back in full, queue and food included (Codex's review).
		# A city the team has revealed stays on its map out of sight, so it is given as 'cities' lists it, and with its population while in sight; the first fix refused it out of sight, which a test showed hid a city 'cities' still listed. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
		if not city.isRevealed(iTeam, False):
			raise ValueError("player %d has no city %s" % (city.getOwner(), args["city"]))
		# <!-- custom: A rival's tooltips are not shown to a player, so detail= is refused for its city rather than ignored. (Claude code Opus 5.5) -->
		if args.get("detail") is not None:
			raise ValueError("a city of another team shows no %s; fog is on" % args["detail"])
		result = _cityAsSeen(city)
		if not city.plot().isVisible(iTeam, False):
			del result["population"]
		else:
			# <!-- custom: Its defence bonus while in sight, as the window's city bar shows it beside the size, so a siege can be planned without a 'py' call (Gondar at turn 118 of the fog-on playthrough, 2026-11-13). (Claude code Opus 5.5) -->
			result["defenseModifier"] = city.getDefenseModifier(False)
		return result
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (Claude code Opus 5.5) -->
	if args.get("detail", "full") != "full":
		# <!-- custom: The user asked on 2026-11-28 whether advisors' hover details were covered: 'uihover' reads any tooltip as text, but no command gave its facts.
		# Codex suggested a city's conditions first; the DLL runs the tooltips with a record list, so the lines are the tooltips' own (getSASPilotCityConditionsJson). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (Claude code Opus 5.5) -->
		if args["detail"] == "brief":
			full = _cityFull(city)
			result = dict([(szKey, full[szKey]) for szKey in _CITY_BRIEF])
			result.update(_namedRates({"yields": full["yieldRate"], "commerce": full["commerceRate"]}))
			return result
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (Claude code Opus 5.5) -->
		if args["detail"] != "conditions":
			raise ValueError("detail %r: full, brief or conditions" % (args["detail"],))
		result = saspilot.fromJson(saspilot._saspilotGame("getSASPilotCityConditionsJson").getSASPilotCityConditionsJson(city.getOwner(), city.getID()))
		result["city"] = city.getName()
		result["cityId"] = city.getID()
		result["totals"] = {"happy": city.happyLevel(), "unhappy": city.unhappyLevel(0), "healthy": city.goodHealth(), "unhealthy": city.badHealth(False)}
		result["resistance"] = bool(city.isOccupation())
		result["anarchy"] = bool(gc.getPlayer(city.getOwner()).isAnarchy())
		return result
	result = _cityFull(city)
	result["automatedProduction"] = city.isProductionAutomated()
	result["options"] = _cityOptions(city)
	return result


_HELP["buildable"] = (
	"The buildings a city can build now, as its build menu offers them: each with its cost, the hammers already in it and the turns at the current rate.",
	"'trainable' is the same for units.",
	"args: city, player.",
)


def cmd_buildable(args):
	# <!-- custom: At the founding of The Hague at turn 57 of the islands replay (2026-11-15), choosing its first build took a 'py' call for the buildings it could make; every new city asks it again. (Claude code Opus 5.5) -->
	city = saspilot._city(args)
	player = gc.getPlayer(city.getOwner())
	result = []
	for i in range(gc.getNumBuildingInfos()):
		if not city.canConstruct(i, False, False, False):
			continue
		# <!-- custom: With what the building gives a city where it counts most often: happiness, health and culture, as at turn 81 of the islands replay (2026-11-15) Utrecht reached its happiness limit and choosing a building to lift it took the XML.
		# CyCity.getBuildingHappiness and getBuildingHealth give the amount in this city. (Claude code Opus 5.5) -->
		info = gc.getBuildingInfo(i)
		# <!-- custom: movesCapital flags a Palace, as its hover says it moves the capital: at turn 306 of the ASOKA Huge save (2026-11-22) a happiness-first pick queued Brandenburg's Palace, as it gives happiness and every build there took 1 turn. (Claude code Opus 5.5) -->
		row = {"building": info.getType(), "cost": player.getBuildingProductionNeeded(i), "stored": city.getBuildingProduction(i), "turns": city.getBuildingProductionTurnsLeft(i, 0), "happiness": city.getBuildingHappiness(i), "health": city.getBuildingHealth(i), "culture": info.getObsoleteSafeCommerceChange(CommerceTypes.COMMERCE_CULTURE)}
		if info.isCapital():
			row["movesCapital"] = True
		result.append(row)
	result.sort(lambda a, b: cmp(a["turns"], b["turns"]))
	return {"city": city.getName(), "buildings": result}


_HELP["trainable"] = (
	"The units a city can train now, for choosing value per hammer: each with its turns, cost, strength, moves, strength per 100 hammers (strengthPer100Hammers, integer), and what strength alone does not show: first strikes and their chance, collateral damage and how many units it reaches, withdrawal chance, bombard rate, city attack and defense bonuses, and bonuses against unit types (versus, in percent).",
	"Military units first, sorted by strength per 100 hammers, which misleads for siege: cityAttackPer100Hammers (with the city attack bonus), combatLimit (a siege unit cannot kill) and the effects weigh as much.",
	"args: city, player.",
)


def cmd_trainable(args):
	# <!-- custom: The user advised at turn 100 of the turn-0 game (2026-11-14) weighing units by strength against cost, as an Axeman for 35 hammers is strong early, and by the effects strength leaves out, as a Trebuchet's strength is low but it bombards and harms several defenders.
	# 'city' gave the trainable units with their turns only.
	# These are the XML's facts, as the city screen's hover shows them; which to build stays the agent's choice. (Claude code Opus 5.5) -->
	city = saspilot._city(args)
	player = gc.getPlayer(city.getOwner())
	result = []
	for i in range(gc.getNumUnitInfos()):
		if not city.canTrain(i, False, False):
			continue
		info = gc.getUnitInfo(i)
		iCost = player.getUnitProductionNeeded(i)
		entry = {"unit": info.getType(), "turns": city.getUnitProductionTurnsLeft(i, 0), "cost": iCost, "strength": info.getCombat(), "moves": info.getMoves(), "combatType": saspilot._typeOrNone(gc.getUnitCombatInfo, info.getUnitCombatType())}
		if iCost > 0:
			entry["strengthPer100Hammers"] = info.getCombat() * 10000 / iCost
		# <!-- custom: Whether huts give this unit no bad result, such as Barbarians: in the Continents replay (2026-11-19) an Archer was built as filler while Dublin grew, and the user pointed out that a Scout costs 15 hammers instead of 25, has 2 moves instead of 1 and is safe at huts, which a hut-hunting opening needs. (Claude code Opus 5.5) -->
		if info.isNoBadGoodies():
			entry["noBadGoodies"] = True
		for (szKey, iValue) in (("firstStrikes", info.getFirstStrikes()), ("chanceFirstStrikes", info.getChanceFirstStrikes()), ("collateralDamage", info.getCollateralDamage()), ("collateralMaxUnits", info.getCollateralDamageMaxUnits()), ("withdrawalPct", info.getWithdrawalProbability()), ("bombardRate", info.getBombardRate()), ("cityAttackPct", info.getCityAttackModifier()), ("cityDefensePct", info.getCityDefenseModifier())):
			if iValue:
				entry[szKey] = iValue
		# <!-- custom: The user's follow-up: strength per hammer misleads for siege, as a Trebuchet (4 strength, about 80 hammers) has +100% city attack, collateral damage and bombard, yet defends badly unlike a Catapult.
		# So, beside the plain ratio, the strength against a city per 100 hammers for units with a city attack bonus, and the combat limit (a siege unit stops at that damage and cannot kill), with cityDefensePct shown when negative too. (Claude code Opus 5.5) -->
		if info.getCityAttackModifier() and iCost > 0:
			entry["cityAttackPer100Hammers"] = info.getCombat() * (100 + info.getCityAttackModifier()) * 100 / iCost
		if info.getCombatLimit() < 100:
			entry["combatLimit"] = info.getCombatLimit()
		# <!-- custom: The XML gives every unit a collateral reach of 3, so the first test listed it on Settlers and Scouts; it means something only beside collateral damage. (Claude code Opus 5.5) -->
		if not info.getCollateralDamage() and entry.has_key("collateralMaxUnits"):
			del entry["collateralMaxUnits"]
		versus = {}
		for k in range(gc.getNumUnitCombatInfos()):
			if info.getUnitCombatModifier(k):
				versus[gc.getUnitCombatInfo(k).getType()] = info.getUnitCombatModifier(k)
		if versus:
			entry["versus"] = versus
		result.append(entry)
	# <!-- custom: Aircraft fight with air strength, not strength, so they sorted with civilians at zero (Codex's review, round 36): airStrength and its per-100-hammers figure, and aircraft count as military. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	for entry in result:
		info = gc.getUnitInfo(getInfoTypeOrFail(entry["unit"]))
		if info.getAirCombat() > 0:
			entry["airStrength"] = info.getAirCombat()
			if entry["cost"] > 0:
				entry["airStrengthPer100Hammers"] = info.getAirCombat() * 10000 / entry["cost"]
	result.sort(lambda a, b: cmp((a["strength"] <= 0 and not a.get("airStrength"), -a.get("strengthPer100Hammers", 0)), (b["strength"] <= 0 and not b.get("airStrength"), -b.get("strengthPer100Hammers", 0))))
	return {"city": city.getName(), "units": result}


_HELP["produce"] = (
	"Put an item in a city's build queue: a UNIT_, BUILDING_, PROJECT_ or PROCESS_ type.",
	"By default it replaces the queue.",
	"append=1 adds at the end, first=1 puts it first and keeps the rest.",
	"repeat=1 trains a unit again and again, as Alt+clicking it does.",
	"With automated=1 or 0 and no item, switch the city screen's production automation instead, where the AI chooses what to build.",
	"A unit that founds cities (UNIT_SETTLER) is refused below SETTLER_MIN_POP population (SASPilotHeuristics.py) unless anyway=1, as it turns the city's food into hammers and stops its growth.",
	"args: city, item, append, first, repeat, automated, anyway, player.",
)


def cmd_produce(args):
	city = saspilot._city(args)
	# <!-- custom: The city screen's Automate Production button, as 'citizens' has the governor's: playing 40 early turns to meet the leaders' offers first switched it with 'py' in every city, which the user noticed (2026-12-03). (Claude code Opus 5.5) -->
	if args.get("automated") is not None:
		if args.get("item") is not None:
			raise ValueError("automated= and item= are separate orders")
		bOn = bool(args["automated"])
		if saspilot._network():
			saspilot._requireActivePlayer(city.getOwner(), city.getName())
			CyMessageControl().sendDoTask(city.getID(), TaskTypes.TASK_SET_AUTOMATED_PRODUCTION, -1, -1, bOn, False, False, False)
			return saspilot._sent("doTask", {"city": city.getName(), "task": "TASK_SET_AUTOMATED_PRODUCTION", "on": bOn})
		city.doTask(TaskTypes.TASK_SET_AUTOMATED_PRODUCTION, -1, -1, bOn)
		result = saspilot._cityBrief(city)
		result["automatedProduction"] = city.isProductionAutomated()
		return result
	szItem = args["item"]
	iItem = saspilot._infoIndex(szItem)
	if szItem.startswith("UNIT_"):
		eOrder = OrderTypes.ORDER_TRAIN
		bCan = city.canTrain(iItem, False, False)
	elif szItem.startswith("BUILDING_"):
		eOrder = OrderTypes.ORDER_CONSTRUCT
		bCan = city.canConstruct(iItem, False, False, False)
	elif szItem.startswith("PROJECT_"):
		eOrder = OrderTypes.ORDER_CREATE
		bCan = city.canCreate(iItem, False, False)
	elif szItem.startswith("PROCESS_"):
		eOrder = OrderTypes.ORDER_MAINTAIN
		bCan = city.canMaintain(iItem, False)
	else:
		raise ValueError("%s is not a UNIT_, BUILDING_, PROJECT_ or PROCESS_ type" % szItem)
	# <!-- custom: In the first try-to-win playtest's redo (2026-12-05) a Settler queued at pop 1 on turn 18 froze Persepolis's food box at 0/22 for 23 turns, its +3 food turned into hammers; the user caught it two turns later, and the reload to turn 16 took it back. (Claude code Opus 5.5) -->
	if eOrder == OrderTypes.ORDER_TRAIN and gc.getUnitInfo(iItem).isFound() and not args.get("anyway"):
		iMinPop = saspilot._heuristics().SETTLER_MIN_POP
		if city.getPopulation() < iMinPop:
			raise ValueError("%s is pop %d: a %s now stops its growth, as its food goes into the build; grow to pop %d first (an Archer or a Scout keeps it growing), or pass anyway=1" % (city.getName(), city.getPopulation(), szItem, iMinPop))
	if not bCan:
		# <!-- custom: At turn 71 of the fog-on playthrough (2026-11-13) Carthage could not train a Settler and the error said no more; the window shows such an item greyed with its hover text, which held the reason, "National Unit: 0 Left", as the Settler on its way still counted.
		# Give that text when the item is shown in the window at all. (Claude code Opus 5.5) -->
		szHelp = None
		if eOrder == OrderTypes.ORDER_TRAIN and city.canTrain(iItem, False, True):
			szHelp = CyGameTextMgr().getUnitHelp(iItem, False, False, False, city)
		elif eOrder == OrderTypes.ORDER_CONSTRUCT and city.canConstruct(iItem, False, True, False):
			szHelp = CyGameTextMgr().getBuildingHelp(iItem, False, False, False, city)
		elif eOrder == OrderTypes.ORDER_CREATE and city.canCreate(iItem, False, True):
			szHelp = CyGameTextMgr().getProjectHelp(iItem, False, city)
		# <!-- custom: 'produce item=BUILDING_MONUMENT' in a city that had one was refused with no reason, as the window hides a built building (turn 94, 2026-11-13). (Claude code Opus 5.5) -->
		if eOrder == OrderTypes.ORDER_CONSTRUCT and city.getNumRealBuilding(iItem) > 0:
			raise ValueError("%s already has %s" % (city.getName(), szItem))
		if szHelp:
			raise ValueError("%s cannot produce %s now; the window's hover text: %s" % (city.getName(), szItem, saspilot._plainText(szHelp).replace(u"\n", u" | ")))
		# <!-- custom: An item the window does not list at all has no hover text: Kerkouane's Archer at turn 129 of the fog-on playthrough (2026-11-13) was refused with no more said, as the Longbowman had made it obsolete. (Claude code Opus 5.5) -->
		raise ValueError("%s cannot produce %s now: the window does not offer it, for instance obsolete or missing its tech or resource; 'city' lists what it offers" % (city.getName(), szItem))
	# <!-- custom: Alt+click's "produce indefinitely", from the Sevopedia's Shortcuts, which the user suggested reading for what SASPilot lacked (2026-12-04). (Claude code Opus 5.5) -->
	bRepeat = bool(args.get("repeat", False))
	if bRepeat and eOrder != OrderTypes.ORDER_TRAIN:
		raise ValueError("repeat=1 is for units")
	bAppend = bool(args.get("append", False))
	# <!-- custom: Putting a Galley ahead of a half-built Library at turn 105 of the fog-on playthrough (2026-11-13) meant replacing the queue or appending; first=1 inserts at the front and keeps the rest, as the city screen's ctrl-click does. CyCity.pushOrder with bAppend false inserts at position 0. (Claude code Opus 5.5) -->
	bFirst = bool(args.get("first", False))
	# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: The three ways kept: replacing clears the queue with TASK_CLEAR_ORDERS and then appends, as sendPushOrder without shift or ctrl replaces only the item being built; ctrl puts the item first and keeps the rest (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._network():
		saspilot._requireActivePlayer(city.getOwner(), city.getName())
		if not bAppend and not bFirst:
			CyMessageControl().sendDoTask(city.getID(), TaskTypes.TASK_CLEAR_ORDERS, -1, -1, False, False, False, False)
		# <!-- custom: append=1 wins over first=1, as in the direct path below, where pushOrder's bAppend decides: ctrl was first set from first=1 alone, so 'append=1 first=1' put the item at the front in a network game only (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		bCtrl = bFirst and not bAppend
		CyMessageControl().sendPushOrder(city.getID(), eOrder, iItem, bRepeat, not bCtrl, bCtrl)
		return saspilot._sent("pushOrder", {"city": city.getName(), "item": szItem, "append": bAppend, "first": bFirst, "repeat": bRepeat})
	if not bAppend and not bFirst:
		city.clearOrderQueue()
	city.pushOrder(eOrder, iItem, -1, bRepeat, False, bAppend, False)
	return saspilot._cityBrief(city)


_HELP["rally"] = (
	"A city's rally point, where the units it trains go by themselves, as Shift+right-clicking the map sets it for the selected city.",
	"Without x and y, where it is now, or none.",
	"clear=1 removes it.",
	"args: city, x, y, clear, player.",
)


# <!-- custom: Also from the Shortcuts page: each unit trained for a front had been sent there by hand. (Claude code Opus 5.5) -->
def cmd_rally(args):
	city = saspilot._city(args)
	saspilot._requireOwnTeamUnderFog(args, gc.getPlayer(city.getOwner()), "a rally point")
	if args.get("clear") or args.get("x") is not None:
		if args.get("clear"):
			(eTask, iX, iY) = (TaskTypes.TASK_CLEAR_RALLY_PLOT, -1, -1)
		else:
			plot = saspilot._plot(args)
			(eTask, iX, iY) = (TaskTypes.TASK_RALLY_PLOT, plot.getX(), plot.getY())
		if saspilot._network():
			saspilot._requireActivePlayer(city.getOwner(), city.getName())
			CyMessageControl().sendDoTask(city.getID(), eTask, iX, iY, False, False, False, False)
			return saspilot._sent("doTask", {"city": city.getName(), "task": saspilot._enumName(TaskTypes, eTask), "x": iX, "y": iY})
		city.doTask(eTask, iX, iY, False)
	plot = city.getRallyPlot()
	if plot is None or plot.isNone():
		return {"city": city.getName(), "rally": None}
	return {"city": city.getName(), "rally": {"x": plot.getX(), "y": plot.getY()}}


_HELP["dequeue"] = (
	"Remove one item from a city's build queue, as clicking it in the city screen's queue does.",
	"Production put into it stays with the city as for any change.",
	"'index' is its place in the queue as 'city' lists it (0 is what is being built now).",
	"args: city, index, player.",
)


def cmd_dequeue(args):
	# <!-- custom: The city screen removes any queued item with a click, while 'produce' could only replace the queue, append or put first, so dropping one item meant rebuilding the rest (2026-11-14).
	# CyCity.popOrder with bFinish and bChoose off is what that click does. (Claude code Opus 5.5) -->
	city = saspilot._city(args)
	iIndex = int(args["index"])
	if iIndex < 0 or iIndex >= city.getOrderQueueLength():
		raise ValueError("%s has no queue item %d; its queue: %s" % (city.getName(), iIndex, saspilot._cityBrief(city)["queue"]))
	# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._network():
		saspilot._requireActivePlayer(city.getOwner(), city.getName())
		CyMessageControl().sendPopOrder(city.getID(), iIndex)
		return saspilot._sent("popOrder", {"city": city.getName(), "index": iIndex})
	city.popOrder(iIndex, False, False)
	return saspilot._cityBrief(city)


_HELP["hurry"] = (
	"Hurry a city's production.",
	"Without hurry, lists each HURRY_ type with whether the city can use it now and its gold and population cost, as the window's buttons show.",
	"args: city, hurry (HURRY_ type), player.",
)


def cmd_hurry(args):
	city = saspilot._city(args)
	# <!-- custom: 'hurry city=Gondar' without a type raised a bare KeyError while looking for a way to rush a Trireme (2026-11-13, turn 154); like 'freetech' and 'research', it now lists the choices instead. (Claude code Opus 5.5) -->
	if args.get("hurry") is None:
		# <!-- custom: maxHurryPopulation, the most citizens a whip may take (half the city in CvCity::maxHurryPopulation): in the scouting trial (2026-11-14) a size-3 Constantinople read can=false for a 2-citizen whip with no reason given, and the DLL's canHurry showed the cap. (Claude code Opus 5.5) -->
		result = {"city": city.getName(), "gold": gc.getPlayer(city.getOwner()).getGold(), "population": city.getPopulation(), "maxHurryPopulation": city.maxHurryPopulation(), "hurries": _hurryOptions(city)}
		# <!-- custom: What a whip trades: at turn 38 of the 2026-11-19 validation run 1 citizen (a 24-food bar to regrow) saved about 3 turns of a food-production Settler, which the user called a last resort at that stage.
		# Hammers it would add and turns saved, against the food bar a citizen costs. (Claude code Opus 5.5) -->
		# <!-- custom: Not for a process such as Wealth, whose target is MAX_INT, which gave about 2.1 billion hammers left; and turnsSaved only while some population rush is allowed now (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if city.getOrderQueueLength() > 0 and not city.isProductionProcess():
			iLeft = city.getProductionNeeded() - city.getProduction()
			# <!-- custom: Turns saved from the city screen's own count, CvCity::getProductionTurnsLeft, which predicts overflow and this turn's chop production: this recomputed ceil(left / rate), without either (the collector audit, 2026-11-29); None while the city makes no production. (Claude code Opus 5.5) -->
			iTurnsLeft = city.getProductionTurnsLeft()
			iTurnsSaved = None
			bCanWhip = len([row for row in result["hurries"] if row["can"] and row["populationCost"]]) > 0
			if bCanWhip and iTurnsLeft < _NEVER_TURNS:
				iTurnsSaved = max(0, iTurnsLeft - 1)
			result["whipTrade"] = {"hammersLeft": iLeft, "turnsSaved": iTurnsSaved, "foodToRegrowOneCitizen": city.growthThreshold(), "note": "worth it when the turns saved matter (a contested site, a defender in time) or the city is at its happy or health cap; otherwise growing is usually better"}
		return result
	iHurry = saspilot._typedIndex(args["hurry"], "HURRY_", gc.getNumHurryInfos(), gc.getHurryInfo)
	if not city.canHurry(iHurry, False):
		raise ValueError("%s cannot hurry with %s now" % (city.getName(), args["hurry"]))
	# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._network():
		saspilot._requireActivePlayer(city.getOwner(), city.getName())
		CyMessageControl().sendDoTask(city.getID(), TaskTypes.TASK_HURRY, iHurry, -1, False, False, False, False)
		return saspilot._sent("doTask", {"city": city.getName(), "task": "TASK_HURRY", "hurry": args["hurry"]})
	city.hurry(iHurry)
	return saspilot._cityBrief(city)


_HELP["draft"] = (
	"Draft a unit from a city's citizens, as the city screen's draft button does.",
	"'city' gives under draft whether it can now, the unit, the citizens it costs and the anger it adds.",
	"args: city, player.",
)


# <!-- custom: 'city' told whether a city could draft, but no command drafted: found at turn 389 of the ASOKA save (2026-12-04), with 13 enemy units beside Ahmedabad and 2 of ours left in it.
# Of the city screen's orders (TaskTypes), it was the only one without a command. (Claude code Opus 5.5) -->
def cmd_draft(args):
	city = saspilot._city(args)
	player = gc.getPlayer(city.getOwner())
	saspilot._requireOwnTeamUnderFog(args, player, "draft")
	if not city.canConscript():
		# <!-- custom: The usual reasons, in the order a player would look for them. (Claude code Opus 5.5) -->
		szWhy = "it has drafted this turn, is in disorder or too much of its culture is foreign"
		if player.getMaxConscript() == 0:
			szWhy = "no civic of ours allows drafting"
		elif player.getConscriptCount() >= player.getMaxConscript():
			szWhy = "all %d draft(s) of this turn are used" % player.getMaxConscript()
		elif city.getPopulation() < max(city.conscriptMinCityPopulation(), city.getConscriptPopulation() + 1):
			szWhy = "it has %d citizens and needs %d" % (city.getPopulation(), max(city.conscriptMinCityPopulation(), city.getConscriptPopulation() + 1))
		raise ValueError("%s cannot draft: %s" % (city.getName(), szWhy))
	if saspilot._network():
		saspilot._requireActivePlayer(city.getOwner(), city.getName())
		CyMessageControl().sendDoTask(city.getID(), TaskTypes.TASK_CONSCRIPT, -1, -1, False, False, False, False)
		return saspilot._sent("doTask", {"city": city.getName(), "task": "TASK_CONSCRIPT"})
	city.doTask(TaskTypes.TASK_CONSCRIPT, -1, -1, False)
	return saspilot._cityBrief(city)


# <!-- custom: iFogTeam is the request's, so 'citizens fog=1' hides what that team cannot know. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _cityPlots(city, iFogTeam):
	plots = []
	for i in range(gc.getNUM_CITY_PLOTS()):
		plot = city.getCityIndexPlot(i)
		if plot is None or plot.isNone():
			continue
		entry = {"index": i, "x": plot.getX(), "y": plot.getY(), "worked": city.isWorkingPlot(plot), "canWork": city.canWork(plot), "yields": saspilot._plotYields(plot, iFogTeam)}
		# <!-- custom: Match the city UI's known ownership, competing city and work requirements.
		# A visible enemy can make a tile unsafe, but canWork also tests siege and blockades, so a generic enemy on the tile alone does not explain a refusal. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if not entry["canWork"] and i != gc.getCITY_HOME_PLOT():
			iTeam = gc.getPlayer(city.getOwner()).getTeam()
			if not plot.isRevealed(iTeam, False):
				entry["why"] = "not revealed"
			else:
				iOwner = plot.getRevealedOwner(iTeam, False)
				if iOwner != city.getOwner():
					entry["why"] = iOwner < 0 and "unowned" or "owned by player %d" % iOwner
				elif plot.isVisible(iTeam, False):
					working = plot.getWorkingCity()
					if working is not None and not working.isNone() and working.getOwner() == city.getOwner() and working.getID() != city.getID():
						entry["why"] = "assigned to %s" % working.getName()
						entry["workedBy"] = working.getID()
					elif plot.isWater() and not gc.getTeam(iTeam).isWaterWork():
						entry["why"] = "water work is not unlocked"
					elif not plot.hasYield():
						entry["why"] = "yields nothing"
		plots.append(entry)
	return plots


# <!-- custom: args is the request, whose fog _cityPlots needs. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _citizens(city, args):
	result = {"city": city.getName(), "population": city.getPopulation(), "angry": city.angryPopulation(0), "automated": city.isCitizensAutomated(), "foodDifference": city.foodDifference(True), "yieldRate": saspilot._yields(city.getYieldRate)}
	result.update(_foodProduction(city))
	result["plots"] = _cityPlots(city, saspilot._fogTeam(args))
	# <!-- custom: A citizen neither on a plot nor a specialist, as the city that lost the Sheep to 'work' had in the islands replay (2026-11-15) until its governor reassigned it; a click in that moment made it a specialist instead of working the plot clicked. (Claude code Opus 5.5) -->
	result["unassigned"] = city.getPopulation() - city.getWorkingPopulation() - city.getSpecialistPopulation()
	specialists = {}
	for i in range(gc.getNumSpecialistInfos()):
		iCount = city.getSpecialistCount(i)
		iMax = city.getMaxSpecialistCount(i)
		if iCount > 0 or iMax > 0 or city.isSpecialistValid(i, 1):
			specialists[gc.getSpecialistInfo(i).getType()] = {"count": iCount, "max": iMax, "forced": city.getForceSpecialistCount(i), "canAdd": city.isSpecialistValid(i, 1), "free": city.getFreeSpecialistCount(i)}
	result["specialists"] = specialists
	result["emphasize"] = [gc.getEmphasizeInfo(i).getType() for i in range(gc.getNumEmphasizeInfos()) if city.AI_isEmphasize(i)]
	swaps = _tileSwaps(city, result["plots"])
	if swaps is not None:
		result["swaps"] = swaps
	return result


# <!-- custom: What each single swap of a worked plot for a free one does to the current build and to growth, so a trade such as stalling growth for a faster build is computed rather than played out.
# At turn 0 of the Continents replay (2026-11-19) the user had Dublin work a 0/3/0 forested hill instead of a 1/2/0 hill: growth stalled, and the Fish's Work Boat came out on turn 7 instead of 9; the user then asked for the calculation in the API.
# Production uses the city's own modifier; food counts as production while a Settler or Worker is built.
# Plots with yields shown as they are now. (Claude code Opus 5.5) -->
# <!-- custom: The DLL's MAX_INT for never, as getProductionTurnsLeft and getFoodTurnsLeft return it; any count at or above it is never. (Claude code Opus 5.5) -->
_NEVER_TURNS = 2147483647


def _tileSwaps(city, plots):
	# <!-- custom: None for a process too, as for an empty queue: its MAX_INT target gave the swaps huge finite turns (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if city.getOrderQueueLength() == 0 or city.isProductionProcess():
		return None
	iNeeded = city.getProductionNeeded() - city.getProduction()
	iBaseHammers = city.getBaseYieldRate(YieldTypes.YIELD_PRODUCTION)
	iModifier = city.getBaseYieldRateModifier(YieldTypes.YIELD_PRODUCTION, 0)
	iFood = city.getYieldRate(YieldTypes.YIELD_FOOD)
	iEat = city.foodConsumption(False, 0)
	iGrowthLeft = city.growthThreshold() - city.getFood()
	bFoodProduction = city.isFoodProduction()

	def outcome(iHammers, iFoodNow):
		iSurplus = iFoodNow - iEat
		iRate = iHammers * iModifier / 100 + (bFoodProduction and max(0, iSurplus) or 0)
		entry = {"turns": iRate > 0 and (iNeeded + iRate - 1) / iRate or None, "foodSurplus": iSurplus}
		entry["growsIn"] = (not bFoodProduction and iSurplus > 0) and (iGrowthLeft + iSurplus - 1) / iSurplus or None
		return entry

	# <!-- custom: "now" is the city screen's own count, getProductionTurnsLeft and getFoodTurnsLeft, which predict overflow and this turn's chop production (the collector audit, 2026-11-29); nowSameFormula is the swaps' own formula for the current plots, as no game function takes a hypothetical plot set, so a swap is compared against it. (Claude code Opus 5.5) -->
	iTurnsLeft = city.getProductionTurnsLeft()
	iFoodTurns = city.getFoodTurnsLeft()
	# <!-- custom: The surplus as the screen shows it, foodDifference(True), with disorder, food into production and the size-1 starvation floor; nowSameFormula keeps the raw yield minus consumption the swaps compare with (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	now = {"turns": None, "foodSurplus": city.foodDifference(True), "growsIn": None}
	if iTurnsLeft < _NEVER_TURNS:
		now["turns"] = iTurnsLeft
	if not bFoodProduction and iFoodTurns > 0 and iFoodTurns < _NEVER_TURNS:
		now["growsIn"] = iFoodTurns
	result = {"build": str(saspilot._orderData(city.getOrderFromQueue(0))), "now": now, "nowSameFormula": outcome(iBaseHammers, iFood), "swaps": []}
	worked = [p for p in plots if p["worked"] and (p["x"], p["y"]) != (city.getX(), city.getY())]
	free = [p for p in plots if not p["worked"] and p["canWork"]]
	for w in worked:
		for f in free:
			entry = outcome(iBaseHammers - w["yields"][1] + f["yields"][1], iFood - w["yields"][0] + f["yields"][0])
			entry["free"] = [w["x"], w["y"]]
			entry["work"] = [f["x"], f["y"]]
			result["swaps"].append(entry)
	result["swaps"].sort(key=lambda e: (e["turns"] is None, e["turns"], -e["foodSurplus"]))
	# <!-- custom: Fastest builds alone hid the improved Fish at turn 9 of the 2026-11-19 validation run (+5 food, 0 hammers), so the most food is listed too. (Claude code Opus 5.5) -->
	byBuild = result["swaps"][:saspilot._heuristics().SWAPS_SHOWN]
	byFood = [e for e in sorted(result["swaps"], key=lambda e: -e["foodSurplus"]) if e not in byBuild][:saspilot._heuristics().SWAPS_SHOWN_GROWTH]
	result["swaps"] = byBuild
	result["growthSwaps"] = byFood
	return result


_HELP["citizens"] = (
	"A city's screen: each plot in its radius with whether it is worked and can be, its specialists with their limits, whether the governor assigns citizens, and its emphasis buttons.",
	"While it builds something, swaps gives the build's turns, food surplus and turns to grow now, as the city screen counts them (overflow and chop production included), and after each single swap of a worked plot for a free one, fastest build first, so a trade such as stalling growth for a faster build is computed.",
	"Compare a swap with nowSameFormula, the swaps' own estimate for the current plots, which leaves overflow and chops out.",
	"With automated=1 or 0, switch the governor first.",
	"With production=1 or 0, switch the city screen's Automate Production, which chooses what the city builds.",
	"args: city, automated, production, player.",
)


def cmd_citizens(args):
	# <!-- custom: The city screen's controls go through CvCity::doTask, as its buttons do, so the governor reacts as it would for a person: a hand-picked plot is kept as an override, and freed citizens are reassigned. (Claude code Fable 5.2) -->
	city = saspilot._city(args)
	# <!-- custom: In a network game the first change sent is the reply, so the second was dropped (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.get("automated") is not None and args.get("production") is not None and saspilot._network():
		raise ValueError("in a network game, send automated= and production= in two requests")
	if args.get("automated") is not None:
		# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if saspilot._network():
			saspilot._requireActivePlayer(city.getOwner(), city.getName())
			CyMessageControl().sendDoTask(city.getID(), TaskTypes.TASK_SET_AUTOMATED_CITIZENS, -1, -1, bool(args["automated"]), False, False, False)
			return saspilot._sent("doTask", {"city": city.getName(), "task": "TASK_SET_AUTOMATED_CITIZENS", "on": bool(args["automated"])})
		city.doTask(TaskTypes.TASK_SET_AUTOMATED_CITIZENS, -1, -1, bool(args["automated"]))
	if args.get("production") is not None:
		# <!-- custom: The city screen's other automation box, which no command had until the user asked (2026-12-04). (Claude code Opus 5.5) -->
		if saspilot._network():
			saspilot._requireActivePlayer(city.getOwner(), city.getName())
			CyMessageControl().sendDoTask(city.getID(), TaskTypes.TASK_SET_AUTOMATED_PRODUCTION, -1, -1, bool(args["production"]), False, False, False)
			return saspilot._sent("doTask", {"city": city.getName(), "task": "TASK_SET_AUTOMATED_PRODUCTION", "on": bool(args["production"])})
		city.doTask(TaskTypes.TASK_SET_AUTOMATED_PRODUCTION, -1, -1, bool(args["production"]))
	result = _citizens(city, args)
	result["automatedProduction"] = bool(city.isProductionAutomated())
	return result


_HELP["rename"] = (
	"Rename one of your cities or units, as a click on its name does.",
	"args: city, unit, name, player.",
)


def cmd_rename(args):
	# <!-- custom: The game's own rename popups cut a city's name at 30 characters and a unit's at 25 (CvEventManager.py); a longer one is refused here instead. (Claude code Opus 5.5) -->
	if (args.get("city") is None) == (args.get("unit") is None):
		raise ValueError("rename takes city= or unit=")
	name = unicode(args["name"]).strip()
	iMax = 30
	if args.get("unit") is not None:
		iMax = 25
	if not name or len(name) > iMax:
		raise ValueError("name is 1 to %d characters" % iMax)
	# <!-- custom: The game's popups open for the player's own only; a role that plays as a person could rename a teammate's (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.get("unit") is not None:
		target = saspilot._unit(args)
	else:
		target = saspilot._city(args)
	if saspilot._state.get("role") and target.getOwner() != gc.getGame().getActivePlayer():
		raise ValueError("only your own cities and units can be renamed")
	if args.get("unit") is not None:
		unit = target
		unit.setName(name)
		return {"unit": unit.getID(), "name": unit.getName()}
	city = target
	city.setName(name, False)
	return {"city": city.getID(), "name": city.getName()}


_HELP["work"] = (
	"Click a plot in a city's radius, as on the city screen: a worked plot is freed, a free one is worked (taking a citizen from elsewhere), the city's own plot switches the governor back on, and a plot of the player's that another city works is claimed for this city (claimOnly then says to click again in a new request to work it, as the game applies the click after the reply).",
	"That city's screen then comes as claimedFrom, as its freed citizen stays unassigned until its governor runs (click a plot for it, or wait for the turn).",
	"args: city, x, y, player.",
)


def cmd_work(args):
	city = saspilot._city(args)
	plot = saspilot._plot(args)
	iIndex = city.getCityPlotIndex(plot)
	if iIndex < 0 or iIndex >= gc.getNUM_CITY_PLOTS():
		raise ValueError("%d,%d is outside %s's radius" % (plot.getX(), plot.getY(), city.getName()))
	# <!-- custom: Every click is TASK_CHANGE_WORKING_PLOT, as on the city screen, whose handler CvCity::alterWorkingPlot switches the governor back on for the city's own plot and, for a plot the city cannot work but owns, claims it from the city working it.
	# The first version sent TASK_CLEAR_WORKING_OVERRIDE for the city's own plot and refused plots the city could not work; Codex's review pointed out the difference. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
	# <!-- custom: When the click claims a plot another city works, that city is shown too, as its freed citizen waits unassigned until its governor runs (islands replay, 2026-11-15).
	# Only another city of the same player, and only when the claim took the plot from it: for a rival's city the game refuses the claim, and returning its screen anyway would show a rival's specialists and yields (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	other = None
	if plot.isBeingWorked() and plot.getWorkingCity() and plot.getWorkingCity().getID() != city.getID() and plot.getWorkingCity().getOwner() == city.getOwner():
		other = plot.getWorkingCity()
	# <!-- custom: A click on a plot the city cannot work (another of our cities holds it) only claims it, and the citizen it moves may land in a specialist slot: at turn 74 of the islands replay (2026-11-15) The Hague claimed the Rice and worked neither it nor its Horses.
	# A second click works it, but in a later request: doTask sends a game message applied after this request returns, so a second click sent here saw the old state and never fired.
	# The reply says claimOnly so the agent clicks again. (Claude code Opus 5.5) -->
	bClaim = not city.canWork(plot) and plot.getOwner() == city.getOwner() and iIndex != 0
	# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._network():
		saspilot._requireActivePlayer(city.getOwner(), city.getName())
		CyMessageControl().sendDoTask(city.getID(), TaskTypes.TASK_CHANGE_WORKING_PLOT, iIndex, -1, False, False, False, False)
		return saspilot._sent("doTask", {"city": city.getName(), "task": "TASK_CHANGE_WORKING_PLOT", "x": plot.getX(), "y": plot.getY(), "claimOnly": bClaim})
	city.doTask(TaskTypes.TASK_CHANGE_WORKING_PLOT, iIndex, -1, False)
	result = _citizens(city, args)
	if bClaim:
		result["claimOnly"] = "the click claimed %d,%d for %s; click again in a new request to work it" % (plot.getX(), plot.getY(), city.getName())
	if other is not None and not other.isWorkingPlot(plot):
		result["claimedFrom"] = _citizens(other, args)
	return result


_HELP["specialist"] = (
	"Add or remove a city's specialists, as the plus and minus buttons do.",
	"args: city, type (SPECIALIST_ type), change (default 1; negative removes), player.",
)


def cmd_specialist(args):
	city = saspilot._city(args)
	iSpecialist = saspilot._typedIndex(args["type"], "SPECIALIST_", gc.getNumSpecialistInfos(), gc.getSpecialistInfo)
	iChange = int(args.get("change", 1))
	if iChange > 0 and not city.isSpecialistValid(iSpecialist, iChange):
		raise ValueError("%s cannot take %d more %s" % (city.getName(), iChange, args["type"]))
	if iChange < 0 and city.getSpecialistCount(iSpecialist) < -iChange:
		raise ValueError("%s has only %d %s" % (city.getName(), city.getSpecialistCount(iSpecialist), args["type"]))
	# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._network():
		saspilot._requireActivePlayer(city.getOwner(), city.getName())
		CyMessageControl().sendDoTask(city.getID(), TaskTypes.TASK_CHANGE_SPECIALIST, iSpecialist, iChange, False, False, False, False)
		return saspilot._sent("doTask", {"city": city.getName(), "task": "TASK_CHANGE_SPECIALIST", "type": args["type"], "change": iChange})
	city.doTask(TaskTypes.TASK_CHANGE_SPECIALIST, iSpecialist, iChange, False)
	return _citizens(city, args)


_HELP["emphasize"] = (
	"Switch one of a city's emphasis buttons, such as EMPHASIZE_FOOD or EMPHASIZE_AVOID_GROWTH.",
	"args: city, type (EMPHASIZE_ type), on (default 1), player.",
)


def cmd_emphasize(args):
	city = saspilot._city(args)
	iEmphasize = saspilot._typedIndex(args["type"], "EMPHASIZE_", gc.getNumEmphasizeInfos(), gc.getEmphasizeInfo)
	# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._network():
		saspilot._requireActivePlayer(city.getOwner(), city.getName())
		CyMessageControl().sendDoTask(city.getID(), TaskTypes.TASK_SET_EMPHASIZE, iEmphasize, -1, bool(args.get("on", True)), False, False, False)
		return saspilot._sent("doTask", {"city": city.getName(), "task": "TASK_SET_EMPHASIZE", "type": args["type"], "on": bool(args.get("on", True))})
	city.doTask(TaskTypes.TASK_SET_EMPHASIZE, iEmphasize, -1, bool(args.get("on", True)))
	return _citizens(city, args)


def _cityBorderPressure(player, city, iFogTeam):
	# <!-- custom: The user at turn 72 of the 2026-11-19 validation run: Emain Macha, founded 6 plots from Pasargadae, a holy city, would find it hard to hold the Gold 2 plots away without culture of its own.
	# The strong plots of the city's radius (a bonus, or SHARED_STRONG_YIELD+ total yield) that a rival owns or whose rival culture reaches CULTURE_PRESSURE_PCT of ours, as a plot's hover shows each civ's culture.
	# It had read each revealed plot's live owner and raw culture, which under fog told a rival's culture and border changes on plots out of sight (Codex's review of the TurnFlow split, 2026-11-28).
	# Now it follows the plot hover (CvGameTextMgr::setPlotHelp, isActiveVisible): with fog on, culture only on plots the team sees now, the owner the team last saw, and each civ's culture as the hover's percent rather than raw points, which the window never shows. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	iTeam = player.getTeam()
	rivals = [i for i in range(gc.getMAX_CIV_PLAYERS()) if i != player.getID() and gc.getPlayer(i).isAlive() and gc.getPlayer(i).getTeam() != iTeam]
	pressed = []
	for j in range(1, gc.getNUM_CITY_PLOTS()):
		plot = city.getCityIndexPlot(j)
		if plot is None or plot.isNone() or not plot.isRevealed(iTeam, False):
			continue
		if iFogTeam >= 0 and not plot.isVisible(iFogTeam, False):
			continue
		iBonus = plot.getBonusType(iTeam)
		if iBonus < 0 and sum([plot.getYield(YieldTypes(k)) for k in range(YieldTypes.NUM_YIELD_TYPES)]) < saspilot._heuristics().SHARED_STRONG_YIELD:
			continue
		iOurs = plot.calculateCulturePercent(player.getID())
		(iRival, iWho) = max([(plot.calculateCulturePercent(i), i) for i in rivals] or [(0, -1)])
		if iRival <= 0:
			continue
		if iFogTeam >= 0:
			iOwner = plot.getRevealedOwner(iFogTeam, False)
		else:
			iOwner = plot.getOwner()
		# <!-- custom: The test compares the hover's shares, each rounded down, so it can differ from the raw points near the threshold: 350 rival points against our 509 of 1,000 is under 70%, yet 35% against 50% passes (Codex's review).
		# We keep what the player sees.
		# Under fog the rival is named by the hover's civilization adjective, as its leader's name can belong to a player not yet met (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if iOwner != player.getID() or iRival * 100 >= iOurs * saspilot._heuristics().CULTURE_PRESSURE_PCT:
			if iFogTeam >= 0:
				szWho = gc.getPlayer(iWho).getCivilizationAdjective(0)
			else:
				szWho = gc.getPlayer(iWho).getName()
			pressed.append({"x": plot.getX(), "y": plot.getY(), "bonus": (iBonus >= 0 and gc.getBonusInfo(iBonus).getType()) or None, "rival": szWho, "rivalPercent": iRival, "ourPercent": iOurs, "ours": iOwner == player.getID()})
	return pressed


_HELP["culture"] = (
	"Our cities' culture as the city screen's Culture Breakdown shows it, read through the screen's own collector (collectCultureBreakdown in CvMainInterface.py): per city its culture level, the base sources (slider in hundredths, religions, corporations, buildings, traits, specialists), the culture modifier on that base, Build Culture and No Espionage's transfer added after it (hundredths), the rate, progress and next level's threshold, and the turns to it (null when it does not grow).",
	"detail=pressure adds, per city, the strong plots of its radius under a rival's culture, as the plot hover shows each civ's share (ours: the requested player owns the plot as last seen, not a teammate) (the borderPressure reminder lists the same), and the culture buildings it can build.",
	"Domestic Overview 3 ('domestic page=3') has the same totals for every city at once.",
	"'victory' has the Legendary race.",
	"args: city (ID or name, default every city), detail, player.",
)


def cmd_culture(args):
	# <!-- custom: The user's idea (2026-11-28) of a culture topic: the breakdown was only on the city screen, so an agent could see a city's culture rate but not where it came from, and border pressure only as a reminder.
	# Kept in this module, as a city's culture is run from the city like its production, while Great People stay in SASPilotEconomy.py beside the specialists that make them (Codex's grouping). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "culture")
	detail = args.get("detail")
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	if detail is not None and str(detail) != "pressure":
		raise ValueError("detail= takes pressure")
	import CvMainInterface
	if args.get("city") is not None:
		cities = [saspilot._city(args)]
	else:
		cities = saspilot._cities(player)
	iFogTeam = saspilot._fogTeam(args)
	result = []
	for city in cities:
		data = CvMainInterface.collectCultureBreakdown(city)
		row = {"city": city.getName(), "id": city.getID(), "level": gc.getCultureLevelInfo(city.getCultureLevel()).getType()}
		for szKey in ("sliderTimes100", "religions", "corporations", "buildings", "traits", "specialists", "modifierPercent", "buildCultureTimes100", "espionageTransferTimes100", "rateTimes100", "progressTimes100", "threshold", "turns"):
			row[szKey] = data[szKey]
		if detail is not None:
			row["pressure"] = _cityBorderPressure(player, city, iFogTeam)
			row["cultureBuildings"] = _cultureBuildings(city)
		result.append(row)
	return {"cities": result}


def _isCultureBuilding(iBuilding):
	# <!-- custom: A building with culture (or obsolete-safe culture, as the SAS Monument has), read from the XML. (Claude code Opus 5.5) -->
	info = gc.getBuildingInfo(iBuilding)
	return info.getCommerceChange(CommerceTypes.COMMERCE_CULTURE) > 0 or info.getObsoleteSafeCommerceChange(CommerceTypes.COMMERCE_CULTURE) > 0


def _cultureBuildings(city):
	# <!-- custom: The culture buildings the city can start now; one already in its queue is not among them, as CvCity::canConstruct refuses a building queued unless bContinue (the cultureBorders reminder lists those apart). (Claude code Opus 5.5) -->
	return [gc.getBuildingInfo(i).getType() for i in range(gc.getNumBuildingInfos()) if _isCultureBuilding(i) and city.canConstruct(i, False, False, False)]
