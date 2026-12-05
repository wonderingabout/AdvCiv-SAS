# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotEconomy: the empire's economy as a player runs it from the Finance and Domestic Advisors: gold and where it goes ('finance'), the commerce sliders ('sliders'), the cities' overview tables ('domestic'), happiness and health as limits on growth ('limits') and Great People ('greatpeople').
# Split from SASPilotCore.py on 2026-11-28, as Codex (GPT-6.2-Sol) grouped it: limits and Great People inform city growth and specialist planning.
# The user's idea of a culture module with Great People, as the city screen shows the two side by side, could take greatpeople later.
# SASPilotCore.py loads it from beside itself, again whenever it changes, and adds its commands and help; helpers other files share are reached as saspilot. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


_HELP["limits"] = (
	"Happiness and health, the two limits on a city's growth, and where more of each could come from:",
	"Per city its happy and health margins (faces to spare) and turns to grow, which limit binds first, what our traits give.",
	"The resources giving either, with our status (have, seen in our borders, seen elsewhere) and the tech that lets a city use one.",
	"The buildings giving either that a city can build now, or that one tech we can research now unlocks (with the religion one needs).",
	"State religion: the religions in our cities and the happiness our civics give a state religion's cities.",
	"Read from the XML, so other rules and mod-mods are followed.",
	"args: player.",
)


def cmd_limits(args):
	# <!-- custom: The user at turn 54 of the 2026-11-19 validation run: in this game the focus is happiness, usually scarce early, while health was plentiful; the answers were spread over 'research', 'bonustrade', 'religion' and the city screens. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	iTeam = player.getTeam()
	cities = saspilot._cities(player)
	rows = [{"city": city.getName(), "happyMargin": city.happyLevel() - city.unhappyLevel(0), "healthMargin": city.goodHealth() - city.badHealth(False), "growsIn": city.getFoodTurnsLeft()} for city in cities]
	iHappy = min([row["happyMargin"] for row in rows] or [0])
	iHealth = min([row["healthMargin"] for row in rows] or [0])
	traits = [gc.getTraitInfo(i) for i in range(gc.getNumTraitInfos()) if player.hasTrait(i)]
	seen = saspilot._seenBonuses(player)
	resources = []
	for i in range(gc.getNumBonusInfos()):
		info = gc.getBonusInfo(i)
		if info.getHappiness() <= 0 and info.getHealth() <= 0:
			continue
		szStatus = saspilot._bonusStatus(player, i, seen)
		# <!-- custom: sas-ci-string-compare-exemption: The map report uses a stable visibility state key. (GPT-6.2-Sol) -->
		if szStatus == "unseen":
			continue
		resources.append({"bonus": info.getType(), "happiness": info.getHappiness(), "health": info.getHealth(), "status": szStatus, "usableWith": saspilot._typeOrNone(gc.getTechInfo, info.getTechCityTrade()), "haveUsableTech": bool(info.getTechCityTrade() < 0 or gc.getTeam(iTeam).isHasTech(info.getTechCityTrade()))})
	civ = gc.getCivilizationInfo(player.getCivilizationType())
	buildings = []
	for i in range(gc.getNumBuildingInfos()):
		info = gc.getBuildingInfo(i)
		if info.getHappiness() <= 0 and info.getHealth() <= 0:
			continue
		if civ.getCivilizationBuildings(info.getBuildingClassType()) != i:
			continue
		buildable = [city.getName() for city in cities if city.canConstruct(i, False, False, False)]
		iTech = info.getPrereqAndTech()
		if buildable:
			szWhen = "now"
		elif iTech >= 0 and player.canResearch(iTech, False):
			szWhen = "after %s" % gc.getTechInfo(iTech).getType()
		else:
			continue
		buildings.append({"building": info.getType(), "happiness": info.getHappiness(), "health": info.getHealth(), "when": szWhen, "buildableIn": buildable, "needsReligion": saspilot._typeOrNone(gc.getReligionInfo, info.getPrereqReligion())})
	religions = []
	for i in range(gc.getNumReligionInfos()):
		inCities = [city.getName() for city in cities if city.isHasReligion(i)]
		if inCities:
			religions.append({"religion": gc.getReligionInfo(i).getType(), "inCities": inCities, "isState": bool(player.getStateReligion() == i)})
	return {"cities": rows, "bindsFirst": (iHappy <= iHealth and "happiness") or "health", "traitHappiness": sum([trait.getHappiness() for trait in traits]), "traitHealth": sum([trait.getHealth() for trait in traits]), "resources": resources, "buildings": buildings, "stateReligion": {"current": saspilot._typeOrNone(gc.getReligionInfo, player.getStateReligion()), "happinessFromCivics": player.getStateReligionHappiness(), "religionsInOurCities": religions}}


def _financeSources(player, args):
	# <!-- custom: The Finance tab's tooltips by source, from getSASPilotFinanceJson, which runs the tooltip functions with a record list (Codex suggested it after the city conditions, 2026-11-28), and per player the trade tooltip's routes or why there are none, from getSASPilotTradeJson.
	# Under fog, only players our team has met, as the scoreboard lists them; our own player gives the domestic routes. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	game = saspilot._saspilotGame("getSASPilotFinanceJson")
	result = saspilot.fromJson(game.getSASPilotFinanceJson(player.getID()))
	iTeam = saspilot._fogTeam(args)
	trade = []
	for iOther in range(gc.getMAX_CIV_PLAYERS()):
		other = gc.getPlayer(iOther)
		if not other.isAlive() or other.isBarbarian():
			continue
		if iTeam >= 0 and iOther != player.getID() and not gc.getTeam(iTeam).isHasMet(other.getTeam()):
			continue
		lines = saspilot.fromJson(game.getSASPilotTradeJson(player.getID(), iOther))
		row = {"player": iOther, "domestic": iOther == player.getID()}
		routes = [line for line in lines if line["source"] == "TRADE_ROUTES"]
		if routes:
			row["commerce"] = routes[0]["amount"]
			row["routes"] = routes[0]["count"]
		row["blockedBy"] = [line["source"][len("BLOCKED_"):] for line in lines if line["source"].startswith("BLOCKED_")]
		# <!-- custom: canTrade is the game's own rule, CvPlayer::canHaveTradeRoutesWith; AdvCiv added that a partner in anarchy has no routes (advc.124), which the BUG tooltip's blocker list never checks, so such a partner came back with no blocker (Codex's review, 2026-11-28); ANARCHY names it. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		row["canTrade"] = bool(player.canHaveTradeRoutesWith(iOther))
		if not row["canTrade"] and iOther != player.getID() and other.isAnarchy():
			row["blockedBy"].append("ANARCHY")
		trade.append(row)
	result["trade"] = trade
	result["player"] = player.getID()
	return result


_HELP["finance"] = (
	"The Domestic Advisor's Finance tab: treasury and net gold per turn, the sliders, gross gold, trade routes split into domestic and foreign, gold from deals with other players, the Commerce panel (worked tiles, trade, corporations, specialists, buildings), the Income panel (taxes, buildings, headquarters, corporations, shrines, specialists, each gold modifier building, wealth, deals) and the expenses with inflation as the tab adds them (unit cost, unit supply, city maintenance, civic upkeep, gold paid in deals as toDeals), all from the tab's own collectFinanceData.",
	"The expenses' total is the tab's Total Expenses, inflated costs without toDeals, which the tab lists apart.",
	"detail=sources instead gives the tab's tooltips by source, as they are built: unit cost with paid units and free ones, military units apart, supply, city maintenance by distance, number of cities, colonies and corporations, each civic's upkeep, gold per turn from or to each player, inflation, gold from each specialist type, and per player met (ourselves for domestic routes) the trade routes' commerce and count, or what blocks them (NETWORK_NOT_CONNECTED, CLOSED_BORDERS, NO_FOREIGN_TRADE_US or _THEM, NO_KNOWN_CITIES, DEAD, ANARCHY), and canTrade, the game's own rule.",
	"args: detail, player.",
)


def cmd_finance(args):
	# <!-- custom: Under fog, another team's finances are refused, with or without detail=: the plain tab gave a rival's treasury and costs (Codex's review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	saspilot._requireOwnTeamUnderFog(args, saspilot._player(args), "finances")
	if args.get("detail") is not None:
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (Claude code Opus 5.5) -->
		if args["detail"] != "sources":
			raise ValueError("detail %r: sources is the one detail" % (args["detail"],))
		return _financeSources(saspilot._player(args), args)
	# <!-- custom: The Finance tab breaks gold down into income and expenses, which SASPilot had only as two totals in 'player' (turn 265 of the modern baseline, 2026-11-14, visual pass over the advisors).
	# <!-- custom: Since 2026-11-29 every figure is the tab's own, from CvDomesticAdvisor.collectFinanceData, which the tab draws from: this command had copied the four inflated expense lines and the trade split, without the tab's division under fractional trade, and had no commerce or income breakdown.
	# The income figures are integers as the tab draws them, int() of its floats (KI#1093); a gold modifier's gold likewise, and its average per building times 100, from the tab's own two-decimal text: rounding gold * 100 / count gave 554 where the tab shows 5.53, as the float sits just below the half (Codex's review asked for the average). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	import CvDomesticAdvisor
	player = saspilot._player(args)
	fin = CvDomesticAdvisor.CvDomesticAdvisor().collectFinanceData(player)
	result = {"treasury": fin["treasury"], "goldPerTurn": fin["goldPerTurn"], "commercePercent": dict([(gc.getCommerceInfo(i).getType(), player.getCommercePercent(i)) for i in range(int(CommerceTypes.NUM_COMMERCE_TYPES))]), "grossCommerce": dict([(gc.getCommerceInfo(i).getType(), player.getCommerceRate(CommerceTypes(i))) for i in range(int(CommerceTypes.NUM_COMMERCE_TYPES))]), "domesticTrade": fin["domesticTrade"], "foreignTrade": fin["foreignTrade"], "goldFromDeals": fin["goldFromCivs"], "inflationPercent": fin["inflationPercent"]}
	result["commerce"] = {"workedTiles": fin["workedTileCount"], "fromWorkedTiles": fin["workedTileCommerce"], "domesticTrade": fin["domesticTrade"], "foreignTrade": fin["foreignTrade"], "corporations": fin["corporationCommerce"], "specialists": fin["specialistCommerce"], "buildings": fin["buildingCommerce"], "buildingsIncludeMultipliers": fin["commerceMultipliers"], "total": fin["commerceTotal"]}
	result["income"] = {"taxes": int(fin["taxesExact"]), "buildings": int(fin["buildingGoldExact"]), "buildingCount": fin["buildingGoldCount"], "headquarters": int(fin["headquartersGoldExact"]), "headquartersCount": fin["headquartersCount"], "corporations": int(fin["corporationGoldExact"]), "shrines": int(fin["shrineGoldExact"]), "shrineCount": fin["shrineCount"], "specialists": int(fin["specialistGoldExact"]), "wealth": int(fin["wealthGoldExact"]), "wealthCities": fin["wealthCount"], "fromDeals": max(0, fin["goldFromCivs"]), "total": fin["income"]}
	result["income"]["goldModifiers"] = [{"building": gc.getBuildingInfo(entry[0]).getType(), "percent": entry[1], "count": entry[2], "gold": int(entry[3]), "averageX100": int(("%.2f" % (entry[3] / entry[2])).replace(".", ""))} for entry in fin["goldMultipliers"] if entry[2] > 0 and entry[3] > 0.0]
	result["expenses"] = {"unitCost": fin["unitCost"], "unitSupply": fin["unitSupply"], "cityMaintenance": fin["cityMaintenance"], "civicUpkeep": fin["civicUpkeep"], "toDeals": max(0, -fin["goldFromCivs"]), "total": fin["expenses"]}
	return result


def _domesticPage(player, iPage):
	# <!-- custom: The Domestic Advisor's Overview 2 to 4 per city, from the tab's collectOverviewNRow, split from its drawing for this on 2026-11-28, on a new advisor object set to the player (its constructor sets constants only), so the command and the table share their formulas.
	# The commerce modifiers and specialist counts, lists by index there, become dicts by type without their zeros, as the table leaves those cells blank; the other fields keep 0, and None where the table draws "-". (Claude code Opus 5.5) -->
	import CvDomesticAdvisor
	view = CvDomesticAdvisor.CvDomesticAdvisor()
	view.iActivePlayer = player.getID()
	collect = getattr(view, "collectOverview%dRow" % iPage)
	rows = []
	for city in saspilot._cities(player):
		row = collect(city)
		if row.has_key("commerceTypeModifiers"):
			modifiers = row.pop("commerceTypeModifiers")
			row["commerceTypeModifiers"] = dict([(saspilot._enumName(CommerceTypes, i), modifiers[i]) for i in range(len(modifiers)) if modifiers[i]])
		for szKey in ("corporationHeadquarters", "activeCorporations"):
			if row.has_key(szKey):
				row[szKey] = [gc.getCorporationInfo(iCorp).getType() for iCorp in row[szKey]]
		if row.has_key("specialists"):
			counts = row.pop("specialists")
			row["specialists"] = dict([(gc.getSpecialistInfo(i).getType(), counts[i]) for i in range(len(counts)) if counts[i]])
		row["id"] = city.getID()
		row["name"] = city.getName()
		rows.append(row)
	return {"player": player.getID(), "page": iPage, "cities": rows}


_HELP["domestic"] = (
	"The Domestic Advisor's Overview 1, from the table's own code: one row per city with population, religions and holy cities, happiness and health margins (negative is a problem), food surplus, production, commerce by type, culture and Great People turns to the next, Great People rate, trade route commerce, maintenance with inflation as the table shows it, what it builds and in how many turns (productionTurns), defense, garrison and revolt chance (per mille).",
	"It also gives food stored, growth threshold, war weariness, turn founded, culture and its next level, Great People progress, coastal and the queue's first order, as page=1 gives too.",
	"With page=2, 3 or 4 instead, the tab's Overview 2 (food, production and stores, happiness and health with their parts, yield, commerce and trade route modifiers), 3 (culture and its threshold, rate and turns, Great People progress, threshold, base and full rate, modifier, turns and settled count, and the maintenance, war weariness, hurry anger, unhealthy population, military, space, air, nuke and espionage defense modifiers) or 4 (founding year, real population, corporation headquarters and active corporations, free experience, specialists by type, angry citizens, coordinates) per city, from the tab's own code.",
	"args: page, player.",
)


def cmd_domestic(args):
	# <!-- custom: Under fog, another team's cities are refused, as the advisor shows only the viewing team's: player= reached the collectors unchecked (Codex's review, 2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	saspilot._requireOwnTeamUnderFog(args, saspilot._player(args), "city details")
	# <!-- custom: page=1 is Overview 1, the bare form; it was refused, as only pages 2 to 4 had been added, though the tab map's four pages invite page=1 too (the user's remark, 2026-11-28). (Claude code Opus 5.5) -->
	if args.get("page") is not None and int(args["page"]) != 1:
		# <!-- custom: Overview 1 is the command's own selection, as before; pages 2 to 4 have no command fields of their own, so they are the tab's rows. (Claude code Opus 5.5) -->
		iPage = int(args["page"])
		if iPage not in (2, 3, 4):
			raise ValueError("page %d: the Domestic Advisor's Overview 1 to 4; without page, Overview 1" % iPage)
		return _domesticPage(saspilot._player(args), iPage)
	# <!-- custom: The Domestic Advisor shows every city's state at a glance, while 'cities' gave only population and queue and 'city' one city at a time, so judging fifteen cities took fifteen requests (visual pass, 2026-11-14). (Claude code Opus 5.5) -->
	# <!-- custom: Since 2026-11-28 each row is Overview 1's own, from CvDomesticAdvisor.collectOverview1Row, which the table draws from too (the user, after pages 2 to 4 got theirs): this command had computed its own fields and drifted from the table, its maintenance before inflation (the table and the main interface add it, advc.004), its turns and culture from other getters.
	# The fields the table does not show stay here: food stored and the growth threshold (Overview 2), war weariness (3), the turn founded (4), Great People progress, culture and its next level, coastal and the queue's first order. (Claude code Opus 5.5) -->
	import CvDomesticAdvisor
	player = saspilot._player(args)
	view = CvDomesticAdvisor.CvDomesticAdvisor()
	view.iActivePlayer = player.getID()
	rows = []
	for city in saspilot._cities(player):
		row = view.collectOverview1Row(city)
		row["religions"] = [gc.getReligionInfo(i).getType() for i in row["religions"]]
		row["holyCityOf"] = [gc.getReligionInfo(i).getType() for i in row["holyCityOf"]]
		row["commerce"] = dict([(gc.getCommerceInfo(i).getType()[9:], row["commerce"][i]) for i in range(len(row["commerce"]))])
		# <!-- custom: Revolt in per mille, an integer, as floats lose precision inside Civ4 (KI#1093), and as the table shows it: one decimal of a percent, rounded, at least 0.1% for any chance above 0 (advc.ctr); truncating gave 0 for a 0.07% chance the table shows as 0.1% (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		fRevolt = row.pop("revoltProbability")
		row["revoltPerMille"] = 0
		if fRevolt > 0:
			row["revoltPerMille"] = int(1000 * max(fRevolt, 0.001) + 0.5)
		row["id"] = city.getID()
		row["name"] = city.getName()
		queue = saspilot._cityBrief(city)["queue"]
		row["building"] = (queue and [queue[0]] or [None])[0]
		# <!-- custom: Coastal, as the Domestic Advisor's columns mark it (isCoastal with the game's MIN_WATER_SIZE_FOR_OCEAN), with an empire summary below: the user asked at turn 156 of the turn-0 game (2026-11-14) how many coastal cities we have, since a Harbor or Lighthouse pays per coastal city, and which cities need health or happiness, as the advisor's overview shows at a glance. (Claude code Opus 5.5) -->
		row["coastal"] = bool(city.isCoastal(gc.getMIN_WATER_SIZE_FOR_OCEAN()))
		row["foodStored"] = city.getFood()
		row["starvesInTurns"] = saspilot._starvesInTurns(city)
		row["growthThreshold"] = city.growthThreshold()
		row["warWearinessPercent"] = city.getWarWearinessModifier()
		row["foundedTurn"] = city.getGameTurnFounded()
		row["culture"] = city.getCulture(city.getOwner())
		row["cultureNextLevel"] = city.getCultureThreshold()
		row["greatPeopleProgress"] = city.getGreatPeopleProgress()
		rows.append(row)
	summary = {"cities": len(rows), "coastal": len([r for r in rows if r["coastal"]]), "unhealthy": [r["name"] for r in rows if r["healthMargin"] < 0], "atHealthCap": [r["name"] for r in rows if r["healthMargin"] == 0], "unhappy": [r["name"] for r in rows if r["happyMargin"] < 0], "atHappyCap": [r["name"] for r in rows if r["happyMargin"] == 0], "starving": [r["name"] for r in rows if r["food"] < 0]}
	return {"greatPeopleThreshold": player.greatPeopleThreshold(False), "summary": summary, "cities": rows}


_HELP["greatpeople"] = (
	"Great People planning:",
	"The threshold for the next one.",
	"Per city with points, read through the city screen's own breakdown, its progress, points per turn, rate modifier, turns left at that rate, the raw points from buildings and from specialists (fromBuildings, fromSpecialists, before the modifier), and the mix of Great Person types its points came from, with each type's chance (as the city screen's Great People bar shows).",
	"The techs whose first discoverer gets a free Great Person that no team has yet, with whether we can research each now and in how many turns.",
	"args: player.",
)


def cmd_greatpeople(args):
	# <!-- custom: The user wanted to plan Great People while watching the bar (2026-11-14): 'domestic' gave each city's progress and rate but not which type it would bring, how soon, or which first-discovery techs are still open.
	# The chance per type is its share of the city's points, which is how CvCity::createGreatPeople picks one. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._playerId(args))
	saspilot._requireOwnTeamUnderFog(args, player, "Great People progress")
	iThreshold = player.greatPeopleThreshold(False)
	# <!-- custom: Each city's figures through the city screen's own collector (collectGreatPeopleBreakdown in CvMainInterface.py) since 2026-11-29, which adds its split of points from buildings and from specialists; the rate, modifier and turns had been computed here a second time.
	# Obsolete wonders keep their points there. See KI#101. (Claude code Opus 5.5) -->
	import CvMainInterface
	cities = []
	(city, iterator) = player.firstCity(False)
	while city:
		data = CvMainInterface.collectGreatPeopleBreakdown(city)
		if data["progress"] > 0 or data["rate"] > 0:
			mix = []
			for iUnit in range(gc.getNumUnitInfos()):
				iPoints = city.getGreatPeopleUnitProgress(iUnit)
				iUnitRate = city.getGreatPeopleUnitRate(iUnit)
				if iPoints > 0 or iUnitRate > 0:
					mix.append({"unit": gc.getUnitInfo(iUnit).getType(), "points": iPoints, "baseRate": iUnitRate})
			iTotal = sum([m["points"] for m in mix])
			for m in mix:
				# <!-- custom: In hundredths of a percent: Python 2.4's round() still printed 37.99 as 37.990001678 in the JSON. (Claude code Opus 5.5) -->
				m["chancePctX100"] = (iTotal > 0 and [m["points"] * 10000 / iTotal] or [0])[0]
			mix.sort(lambda a, b: cmp(b["points"], a["points"]))
			cities.append({"id": city.getID(), "name": city.getName(), "progress": data["progress"], "rate": data["rate"], "rateModifierPct": data["modifierPercent"] + 100, "turnsLeft": data["turns"], "fromBuildings": data["buildings"], "fromSpecialists": data["specialists"], "mix": mix})
		(city, iterator) = player.nextCity(iterator, False)
	cities.sort(lambda a, b: cmp(a["turnsLeft"] is None, b["turnsLeft"] is None) or cmp(a["turnsLeft"], b["turnsLeft"]))
	# <!-- custom: A free Great Person already claimed is announced to every player in game, so listing only unclaimed techs gives no more than a person at the window learns. (Claude code Opus 5.5) -->
	team = gc.getTeam(player.getTeam())
	firstFree = []
	for iTech in range(gc.getNumTechInfos()):
		info = gc.getTechInfo(iTech)
		iClass = info.getFirstFreeUnitClass()
		if iClass < 0 or team.isHasTech(iTech) or gc.getGame().countKnownTechNumTeams(iTech) > 0:
			continue
		# <!-- custom: As CvPlayer::getTechFreeUnit, which the tech hover uses (Codex's review): no reward where this civilization has no unit of the class, or for a spy unit with espionage off. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		iUnit = gc.getCivilizationInfo(player.getCivilizationType()).getCivilizationUnits(iClass)
		if iUnit < 0 or (gc.getUnitInfo(iUnit).getEspionagePoints() > 0 and gc.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_ESPIONAGE)):
			continue
		bCan = player.canResearch(iTech, False)
		row = {"tech": info.getType(), "freeUnit": gc.getUnitInfo(iUnit).getType(), "canResearchNow": bool(bCan)}
		if bCan:
			row["turns"] = player.getResearchTurnsLeft(iTech, True)
		firstFree.append(row)
	return {"threshold": iThreshold, "created": player.getGreatPeopleCreated(), "cities": cities, "firstDiscoveryFree": firstFree}


_HELP["sliders"] = (
	"Without args: the commerce percentages (gold is what the others leave).",
	"With commerce and percent: set one, as the +/- buttons do.",
	"args: commerce (COMMERCE_ type), percent, player.",
)


def cmd_sliders(args):
	player = saspilot._player(args)
	if args.get("commerce") is not None:
		iCommerce = saspilot._typedIndex(args["commerce"], "COMMERCE_", CommerceTypes.NUM_COMMERCE_TYPES, gc.getCommerceInfo)
		# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		# <!-- custom: The message carries a change, not a value, so the change is computed from the slider now. (Claude code Opus 5.5) -->
		if saspilot._network():
			saspilot._requireActivePlayer(player.getID(), "player %d's sliders" % player.getID())
			iChange = int(args["percent"]) - player.getCommercePercent(CommerceTypes(iCommerce))
			CyMessageControl().sendPercentChange(iCommerce, iChange)
			return saspilot._sent("percentChange", {"commerce": args["commerce"], "change": iChange})
		player.setCommercePercent(CommerceTypes(iCommerce), int(args["percent"]))
	result = {}
	for i in range(CommerceTypes.NUM_COMMERCE_TYPES):
		result[gc.getCommerceInfo(i).getType()] = {"percent": player.getCommercePercent(CommerceTypes(i)), "rate": player.getCommerceRate(CommerceTypes(i))}
	result["goldRate"] = player.calculateGoldRate()
	result["gold"] = player.getGold()
	return result
