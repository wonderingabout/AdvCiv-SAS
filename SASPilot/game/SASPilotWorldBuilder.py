# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotWorldBuilder: the WorldBuilder's edits as commands, 'wbplot', 'wbunit', 'wbcity', 'wbplayer' and 'wbgame', to set up a test case in one request, such as a wounded stack beside a rival's city.
# They make the same calls as CvWorldBuilderScreen.py without opening that screen, so the view stays as it was, and are recorded in the World Advisor's Changes tab like its own.
# Before, each test case was set up with 'py' code or a hand-made save (the user's idea, 2026-12-04). (Claude code Opus 5.5) -->

from CvPythonExtensions import *

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}

# <!-- custom: What removes a thing in wbplot, such as feature=NONE. (Claude code Opus 5.5) -->
_NONE = "NONE"


def _recorded(function):
	# <!-- custom: The game records an edit in the Changes tab only while the WorldBuilder shows, so it is told so for the edit's duration. (Claude code Opus 5.5) -->
	game = saspilot._saspilotGame("setSASPilotWorldBuilderEdits")
	if game.isInAdvancedStart():
		raise ValueError("an Advanced Start is in progress, whose purchases 'advancedstart' makes; WorldBuilder edits wait for the game to begin")
	bWas = game.setSASPilotWorldBuilderEdits(True)
	try:
		return function()
	finally:
		game.setSASPilotWorldBuilderEdits(bWas)


def _names(value):
	# <!-- custom: One type, several comma-separated, or a JSON list. (Claude code Opus 5.5) -->
	return [str(name) for name in saspilot._listOf(value)]


def _types(value, szPrefix, iNum, getter):
	return [saspilot._typedIndex(szName, szPrefix, iNum, getter) for szName in _names(value)]


def _typeOrNone(value, szPrefix, iNum, getter):
	if str(value).upper() == _NONE:
		return -1
	return saspilot._typedIndex(str(value), szPrefix, iNum, getter)


def _numbers(args, *aszKeys):
	# <!-- custom: The whole numbers given, read before anything changes: read where they were used, 'add=UNIT_WARRIOR level=bad' left the unit behind (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	values = {}
	for szKey in aszKeys:
		if args.get(szKey) is not None:
			values[szKey] = int(args[szKey])
	return values


def _realEnum(enumClass, szName):
	# <!-- custom: Without the enums' NO_ and NUM_ values, which their setters do not take (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	value = saspilot._enum(enumClass, str(szName))
	if str(szName).startswith("NO_") or str(szName).startswith("NUM_"):
		raise ValueError("%s is not a value to set" % szName)
	return value


def _playerIds(value):
	ids = []
	for szPlayer in _names(value):
		if not szPlayer.strip().lstrip("-").isdigit():
			ids.append(saspilot._playerNamed(szPlayer))
			continue
		iPlayer = int(szPlayer)
		if iPlayer < 0 or iPlayer >= gc.getMAX_PLAYERS() or not gc.getPlayer(iPlayer).isEverAlive():
			raise ValueError("no player %d in this game; 'players' lists them" % iPlayer)
		ids.append(iPlayer)
	return ids


_HELP["wbplot"] = (
	"Change a plot as the WorldBuilder does, or every plot within radius.",
	"plottype= takes PLOT_PEAK, PLOT_HILLS, PLOT_LAND or PLOT_OCEAN.",
	"NONE removes a feature, bonus, improvement, route, owner or landmark.",
	"north= and west= put a river on that edge, with the way it flows: EAST or WEST for north, NORTH or SOUTH for west, NONE to remove it.",
	"reveal= and hide= take player IDs, whose teams then know the plot or not.",
	"erase=1 first clears the plot: units, city, bonus, feature, route, river and improvement.",
	"Every value is checked before anything changes.",
	"With x= and y= alone, shows the plot, its script and the text its hover has in the WorldBuilder, with every owner's units there.",
	"args: x, y, radius (default 0), erase, plottype, terrain, feature, variety, bonus, improvement, route, owner (player ID), north, west, reveal, hide, landmark (text), script.",
)


def _riverEdge(value, aszWays):
	szWay = str(value).upper()
	if szWay == _NONE:
		return None
	if szWay not in aszWays:
		raise ValueError("a river on that edge flows %s, or NONE removes it" % " or ".join(aszWays))
	return getattr(CardinalDirectionTypes, "CARDINALDIRECTION_" + szWay)


def cmd_wbplot(args):
	center = saspilot._plot(args)
	iRadius = int(args.get("radius", 0))
	values = {}
	if args.get("plottype") is not None:
		values["plottype"] = _realEnum(PlotTypes, args["plottype"])
	if args.get("terrain") is not None:
		values["terrain"] = saspilot._typedIndex(str(args["terrain"]), "TERRAIN_", gc.getNumTerrainInfos(), gc.getTerrainInfo)
	for (szKey, szPrefix, iNum, getter) in (("feature", "FEATURE_", gc.getNumFeatureInfos(), gc.getFeatureInfo), ("bonus", "BONUS_", gc.getNumBonusInfos(), gc.getBonusInfo), ("improvement", "IMPROVEMENT_", gc.getNumImprovementInfos(), gc.getImprovementInfo), ("route", "ROUTE_", gc.getNumRouteInfos(), gc.getRouteInfo)):
		if args.get(szKey) is not None:
			values[szKey] = _typeOrNone(args[szKey], szPrefix, iNum, getter)
	if args.get("owner") is not None:
		if str(args["owner"]).upper() == _NONE:
			values["owner"] = -1
		else:
			values["owner"] = _playerIds(args["owner"])[0]
	if args.get("north") is not None:
		values["north"] = _riverEdge(args["north"], ("EAST", "WEST"))
	if args.get("west") is not None:
		values["west"] = _riverEdge(args["west"], ("NORTH", "SOUTH"))
	reveals = [(gc.getPlayer(iPlayer).getTeam(), True) for iPlayer in _playerIds(args.get("reveal"))]
	reveals.extend([(gc.getPlayer(iPlayer).getTeam(), False) for iPlayer in _playerIds(args.get("hide"))])
	if values.has_key("feature") and values["feature"] >= 0:
		iVariety = int(args.get("variety", 0))
		if iVariety < 0 or iVariety >= gc.getFeatureInfo(values["feature"]).getNumVarieties():
			raise ValueError("%s has varieties 0 to %d" % (args["feature"], gc.getFeatureInfo(values["feature"]).getNumVarieties() - 1))
	plots = []
	for iX in range(-iRadius, iRadius + 1):
		for iY in range(-iRadius, iRadius + 1):
			plot = plotXY(center.getX(), center.getY(), iX, iY)
			if plot is not None and not plot.isNone():
				plots.append(plot)
	if values.get("owner") == -1 and not args.get("erase") and [plot for plot in plots if plot.isCity()]:
		raise ValueError("a city's plot keeps its owner; erase=1 removes the city")
	def edit():
		for plot in plots:
			if args.get("erase"):
				plot.erase()
			# <!-- custom: The plot's kind before its terrain, as changing the kind can reset the terrain, and both before what stands on them. (Claude code Opus 5.5) -->
			if values.has_key("plottype"):
				plot.setPlotType(values["plottype"], True, True)
			if values.has_key("terrain"):
				plot.setTerrainType(values["terrain"], True, True)
			if values.has_key("feature"):
				plot.setFeatureType(values["feature"], int(args.get("variety", 0)))
			if values.has_key("bonus"):
				plot.setBonusType(values["bonus"])
			if values.has_key("improvement"):
				plot.setImprovementType(values["improvement"])
			if values.has_key("route"):
				plot.setRouteType(values["route"])
			if values.has_key("owner"):
				plot.setOwner(values["owner"])
			for (szKey, setter) in (("north", plot.setNOfRiver), ("west", plot.setWOfRiver)):
				if values.has_key(szKey):
					if values[szKey] is None:
						setter(False, CardinalDirectionTypes.NO_CARDINALDIRECTION)
					else:
						setter(True, values[szKey])
			for (iTeam, bReveal) in reveals:
				# <!-- custom: As the screen does, a plot in sight stays revealed. (Claude code Opus 5.5) -->
				if bReveal or not plot.isVisible(iTeam, False):
					plot.setRevealed(iTeam, bReveal, False, -1)
			if args.get("script") is not None:
				plot.setScriptData(str(args["script"]))
		if args.get("landmark") is not None:
			CyEngine().removeLandmark(center)
			if str(args["landmark"]).upper() != _NONE:
				CyEngine().addLandmark(center, unicode(args["landmark"]).encode("latin_1", "replace"))
	_recorded(edit)
	# <!-- custom: The screen's own text, so no mouse is needed to read what its hover shows (the user's question, 2026-12-04). (Claude code Opus 5.5) -->
	import CvScreensInterface
	return {"plots": len(plots), "script": center.getScriptData(), "hover": CvScreensInterface.worldBuilderScreen.getPlotInfo(center).splitlines(), "plot": saspilot._command("plot")({"x": center.getX(), "y": center.getY()})}


_HELP["wbunit"] = (
	"Add a unit as the WorldBuilder does, or change one.",
	"add= takes a UNIT_ type, at x= and y=, for player=, count= times.",
	"Otherwise unit= names the unit to change, of player=: x= and y= move it there, damage= wounds it (0 heals it), remove=1 deletes it.",
	"promote= and demote= take promotions, comma-separated.",
	"The other values apply to added units too.",
	"With unit= alone, shows it, its AI type and its script.",
	"args: add, unit, player, x, y, count (default 1), promote, demote, experience, level, damage (percent), name, unitai, script, remove.",
)


def cmd_wbunit(args):
	player = saspilot._player(args)
	if (args.get("add") is None) == (args.get("unit") is None):
		raise ValueError("wbunit takes add=UNIT_ type, or unit=ID to change one")
	if args.get("add") is not None and args.get("remove"):
		raise ValueError("remove=1 goes with unit=")
	numbers = _numbers(args, "level", "experience")
	promotions = _types(args.get("promote"), "PROMOTION_", gc.getNumPromotionInfos(), gc.getPromotionInfo)
	demotions = _types(args.get("demote"), "PROMOTION_", gc.getNumPromotionInfos(), gc.getPromotionInfo)
	eUnitAI = None
	if args.get("unitai") is not None:
		eUnitAI = _realEnum(UnitAITypes, args["unitai"])
	iDamage = None
	if args.get("damage") is not None:
		iDamage = int(args["damage"])
		if iDamage < 0 or iDamage >= 100:
			raise ValueError("damage is 0 to 99 percent; remove=1 deletes a unit")
	plot = None
	if args.get("add") is not None or args.get("x") is not None or args.get("y") is not None:
		plot = saspilot._plot(args)
	iType = None
	if args.get("add") is not None:
		iType = saspilot._typedIndex(str(args["add"]), "UNIT_", gc.getNumUnitInfos(), gc.getUnitInfo)
	iCount = int(args.get("count", 1))
	if iCount < 1 or iCount > 100:
		raise ValueError("count is 1 to 100")
	if iType is None:
		units = [saspilot._unit(args)]
	else:
		units = []
	def edit():
		if iType is not None:
			for i in range(iCount):
				units.append(player.initUnit(iType, plot.getX(), plot.getY(), UnitAITypes.NO_UNITAI, DirectionTypes.NO_DIRECTION))
		elif args.get("remove"):
			units[0].kill(False, PlayerTypes.NO_PLAYER)
			return
		elif plot is not None:
			units[0].setXY(plot.getX(), plot.getY(), False, True, True)
		for unit in units:
			if numbers.has_key("level"):
				unit.setLevel(numbers["level"])
			if numbers.has_key("experience"):
				unit.setExperience(numbers["experience"], -1)
			for iPromotion in promotions:
				unit.setHasPromotion(iPromotion, True)
			for iPromotion in demotions:
				unit.setHasPromotion(iPromotion, False)
			if iDamage is not None:
				unit.setDamage(unit.maxHitPoints() * iDamage / 100, PlayerTypes.NO_PLAYER)
			if args.get("name") is not None:
				unit.setName(unicode(args["name"]))
			if eUnitAI is not None:
				unit.setUnitAIType(eUnitAI)
			if args.get("script") is not None:
				unit.setScriptData(str(args["script"]))
	_recorded(edit)
	if args.get("remove"):
		return {"removed": int(args["unit"])}
	rows = []
	for unit in units:
		row = saspilot._unitBrief(unit, -1)
		row["promotions"] = [gc.getPromotionInfo(i).getType() for i in range(gc.getNumPromotionInfos()) if unit.isHasPromotion(i)]
		row["unitAI"] = saspilot._enumName(UnitAITypes, unit.getUnitAIType())
		row["script"] = unit.getScriptData()
		rows.append(row)
	return {"units": rows}


_HELP["wbcity"] = (
	"Found a city as the WorldBuilder does, or change one.",
	"add=1 founds one at x= and y= for player=, otherwise city= names it, of player=.",
	"build=, religion= and corporation= take types, comma-separated, and unbuild=, unreligion= and uncorporation= remove them.",
	"holy= and headquarters= make the city a religion's holy city or a corporation's headquarters, and unholy= and unheadquarters= undo it.",
	"culture= is the owner's total there.",
	"improve= takes an IMPROVEMENT_ type and puts it on every plot of the city's radius that the owner holds, has none and can have it, by the game's own rule (CyPlot.canHaveImprovement).",
	"The reply's improved lists those plots.",
	"With city= alone, shows it and its script.",
	"The reply gives the city in brief unless detail=full.",
	"args: add, city, player, x, y, name, population, culture, food, build, unbuild, religion, unreligion, holy, unholy, corporation, uncorporation, headquarters, unheadquarters, improve, script, remove, detail.",
)


def cmd_wbcity(args):
	player = saspilot._player(args)
	# <!-- custom: 'wbcity city=Delhi add=BUILDING_AIRPORT' was refused as if city= were missing: add= founds a city, and a building is build= (special units playtest, 2026-12-05).
	# A false add=, such as 'wbcity city=Delhi add=0 population=10', stays an edit of the city (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.get("add") is not None and args.get("city") is not None and str(args["add"]) not in ("1", "True", "true", "0", "False", "false", ""):
		raise ValueError("add= founds a new city; to add %s to %s, use build=" % (args["add"], args["city"]))
	if bool(args.get("add")) == (args.get("city") is not None):
		raise ValueError("wbcity takes add=1 with x= and y=, or city= to change one")
	if args.get("add") and args.get("remove"):
		raise ValueError("remove=1 goes with city=")
	# <!-- custom: Checked before the edit, which had been made when 'city' refused the detail (Codex's review).
	# sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if args.get("detail", "brief") not in ("brief", "full", "conditions"):
		raise ValueError("detail %r: brief, full or conditions" % (args["detail"],))
	numbers = _numbers(args, "population", "culture", "food")
	buildings = [(i, 1) for i in _types(args.get("build"), "BUILDING_", gc.getNumBuildingInfos(), gc.getBuildingInfo)]
	buildings.extend([(i, 0) for i in _types(args.get("unbuild"), "BUILDING_", gc.getNumBuildingInfos(), gc.getBuildingInfo)])
	religions = [(i, True) for i in _types(args.get("religion"), "RELIGION_", gc.getNumReligionInfos(), gc.getReligionInfo)]
	religions.extend([(i, False) for i in _types(args.get("unreligion"), "RELIGION_", gc.getNumReligionInfos(), gc.getReligionInfo)])
	holy = _types(args.get("holy"), "RELIGION_", gc.getNumReligionInfos(), gc.getReligionInfo)
	corporations = [(i, True) for i in _types(args.get("corporation"), "CORPORATION_", gc.getNumCorporationInfos(), gc.getCorporationInfo)]
	corporations.extend([(i, False) for i in _types(args.get("uncorporation"), "CORPORATION_", gc.getNumCorporationInfos(), gc.getCorporationInfo)])
	headquarters = _types(args.get("headquarters"), "CORPORATION_", gc.getNumCorporationInfos(), gc.getCorporationInfo)
	# <!-- custom: improve=, the user's idea while boosting the losing Large Pangaea game in the WorldBuilder (2026-12-10): a 'py' loop had listed the unimproved plots around each city and a 'wbplot' call improved each, so the console showed a block of code where one command does. (Claude code Opus 5.5) -->
	improve = _types(args.get("improve"), "IMPROVEMENT_", gc.getNumImprovementInfos(), gc.getImprovementInfo)
	if len(improve) > 1:
		raise ValueError("improve= takes one IMPROVEMENT_ type")
	improved = []
	unholy = _types(args.get("unholy"), "RELIGION_", gc.getNumReligionInfos(), gc.getReligionInfo)
	unheadquarters = _types(args.get("unheadquarters"), "CORPORATION_", gc.getNumCorporationInfos(), gc.getCorporationInfo)
	if numbers.get("population", 1) < 1:
		raise ValueError("population is 1 or more; remove=1 deletes a city")
	plot = None
	city = None
	if args.get("add"):
		plot = saspilot._plot(args)
		if plot.isCity() or plot.isWater() or plot.isPeak():
			raise ValueError("no city can stand at %d,%d" % (plot.getX(), plot.getY()))
	else:
		city = saspilot._city(args)
	cities = [city]
	def edit():
		if plot is not None:
			cities[0] = player.initCity(plot.getX(), plot.getY())
		elif args.get("remove"):
			city.kill()
			return
		target = cities[0]
		if args.get("name") is not None:
			target.setName(unicode(args["name"]), False)
		if numbers.has_key("population"):
			target.setPopulation(numbers["population"])
		if numbers.has_key("culture"):
			target.setCulture(player.getID(), numbers["culture"], True)
		if numbers.has_key("food"):
			target.setFood(numbers["food"])
		for (iBuilding, iNumber) in buildings:
			target.setNumRealBuilding(iBuilding, iNumber)
		for (iReligion, bHas) in religions:
			target.setHasReligion(iReligion, bHas, False, False)
			# <!-- custom: As the screen does, though only for this city's own holy city: the screen clears it wherever it is. (Claude code Opus 5.5) -->
			if not bHas and target.isHolyCityByType(iReligion):
				gc.getGame().clearHolyCity(iReligion)
		for iReligion in unholy:
			if target.isHolyCityByType(iReligion):
				gc.getGame().clearHolyCity(iReligion)
		for iCorporation in unheadquarters:
			if target.isHeadquartersByType(iCorporation):
				gc.getGame().clearHeadquarters(iCorporation)
		for iReligion in holy:
			gc.getGame().setHolyCity(iReligion, target, False)
		for (iCorporation, bHas) in corporations:
			target.setHasCorporation(iCorporation, bHas, False, False)
			if not bHas and target.isHeadquartersByType(iCorporation):
				gc.getGame().clearHeadquarters(iCorporation)
		for iCorporation in headquarters:
			gc.getGame().setHeadquarters(iCorporation, target, False)
		if args.get("script") is not None:
			target.setScriptData(str(args["script"]))
		for iImprovement in improve:
			for i in range(gc.getNUM_CITY_PLOTS()):
				# <!-- custom: Not 'plot': edit() reads the outer 'plot' of add=1, which an assignment here would make local and unbound (UnboundLocalError in the first test). (Claude code Opus 5.5) -->
				radiusPlot = target.getCityIndexPlot(i)
				if radiusPlot is None or radiusPlot.isNone() or radiusPlot.isCity() or radiusPlot.getOwner() != target.getOwner() or radiusPlot.getImprovementType() >= 0 or not radiusPlot.canHaveImprovement(iImprovement, target.getTeam(), False):
					continue
				radiusPlot.setImprovementType(iImprovement)
				improved.append("%d,%d" % (radiusPlot.getX(), radiusPlot.getY()))
	_recorded(edit)
	if args.get("remove"):
		return {"removed": args["city"]}
	# <!-- custom: The city in brief unless asked: renaming one answered with 8,000 characters, each building's effects among them (the user's remark, 2026-12-04). (Claude code Opus 5.5) -->
	result = {"script": cities[0].getScriptData(), "city": saspilot._command("city")({"city": cities[0].getID(), "player": player.getID(), "fog": 0, "detail": args.get("detail", "brief")})}
	# <!-- custom: In the usual reply, so detail= still applies: a reply of its own had fixed it at brief (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if improve:
		result["improved"] = improved
	return result


_HELP["wbplayer"] = (
	"Change a player as the WorldBuilder and its diplomacy screen do.",
	"learn= and forget= take techs, comma-separated, for its team, and era= teaches every tech of an era.",
	"war= and peace= take player IDs, whose teams it then fights or not.",
	"vassalof= makes its team a vassal of a player's team, after making peace, and NONE frees it.",
	"attitude= is how much the player itself likes the player of toward=, from -100 to 100, added to its normal attitude.",
	"event= starts a random event by its EVENTTRIGGER_ type, if the player meets what it needs: a human then chooses in a popup.",
	"args: player, gold, learn, forget, era, war, peace, vassalof, attitude, toward, event.",
)


def cmd_wbplayer(args):
	player = saspilot._player(args)
	iTeam = player.getTeam()
	team = gc.getTeam(iTeam)
	learned = _types(args.get("learn"), "TECH_", gc.getNumTechInfos(), gc.getTechInfo)
	forgotten = _types(args.get("forget"), "TECH_", gc.getNumTechInfos(), gc.getTechInfo)
	if args.get("era") is not None:
		iEra = saspilot._typedIndex(str(args["era"]), "ERA_", gc.getNumEraInfos(), gc.getEraInfo)
		learned.extend([i for i in range(gc.getNumTechInfos()) if gc.getTechInfo(i).getEra() == iEra])
	wars = [gc.getPlayer(iPlayer).getTeam() for iPlayer in _playerIds(args.get("war"))]
	peaces = [gc.getPlayer(iPlayer).getTeam() for iPlayer in _playerIds(args.get("peace"))]
	iMaster = None
	if args.get("vassalof") is not None:
		if str(args["vassalof"]).upper() == _NONE:
			iMaster = -1
		else:
			iMaster = gc.getPlayer(_playerIds(args["vassalof"])[0]).getTeam()
	if iTeam in wars + peaces + [iMaster]:
		raise ValueError("a team cannot fight, make peace with or be the vassal of itself")
	if iMaster is not None and iMaster >= 0 and gc.getTeam(iMaster).isAVassal():
		raise ValueError("that team is a vassal itself")
	if (args.get("attitude") is None) != (args.get("toward") is None):
		raise ValueError("attitude= goes with toward=PLAYER")
	toward = _playerIds(args.get("toward"))
	if args.get("attitude") is not None and abs(int(args["attitude"])) > 100:
		raise ValueError("attitude is -100 to 100")
	numbers = _numbers(args, "gold", "attitude")
	# <!-- custom: The WorldBuilder has no events; a dozen 'py' snippets had started one to test 'answer' (2026-12-04). (Claude code Opus 5.5) -->
	iEvent = -1
	if args.get("event") is not None:
		iEvent = saspilot._typedIndex(str(args["event"]), "EVENTTRIGGER_", gc.getNumEventTriggerInfos(), gc.getEventTriggerInfo)
	fired = []
	def edit():
		if iEvent >= 0:
			# <!-- custom: None when the player does not meet what the event needs, which trigger() did not tell (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			fired.append(player.initTriggeredData(iEvent, True, -1, -1, -1, -1, -1, -1, -1, -1, -1) is not None)
		if numbers.has_key("gold"):
			player.setGold(numbers["gold"])
		for iTech in learned:
			team.setHasTech(iTech, True, player.getID(), False, False)
		for iTech in forgotten:
			team.setHasTech(iTech, False, player.getID(), False, False)
		for iOther in peaces:
			team.makePeace(iOther)
		for iOther in wars:
			team.declareWar(iOther, False, WarPlanTypes.NO_WARPLAN)
		if iMaster is not None:
			for iOther in range(gc.getMAX_CIV_TEAMS()):
				if team.isVassal(iOther) and iOther != iMaster:
					gc.getTeam(iOther).freeVassal(iTeam)
			if iMaster >= 0 and not team.isVassal(iMaster):
				team.makePeace(iMaster)
				gc.getTeam(iMaster).assignVassal(iTeam, True)
		for iPlayer in toward:
			player.AI_setAttitudeExtra(iPlayer, numbers["attitude"])
	_recorded(edit)
	result = {"player": player.getID(), "gold": player.getGold(), "atWarWith": [], "vassalOf": []}
	result["techs"] = len([i for i in range(gc.getNumTechInfos()) if team.isHasTech(i)])
	for iOther in range(gc.getMAX_CIV_TEAMS()):
		if iOther != iTeam and gc.getTeam(iOther).isAlive():
			if team.isAtWar(iOther):
				result["atWarWith"].append(iOther)
			if team.isVassal(iOther):
				result["vassalOf"].append(iOther)
	if fired:
		result["eventStarted"] = fired[0]
	if toward:
		result["attitudeExtra"] = player.AI_getAttitudeExtra(toward[0])
	return result


# <!-- custom: The WorldBuilder's mode buttons by what the EXE calls for each: their own widgets are the EXE's, so 'uipress' had no effect on them. (Claude code Opus 5.5) -->
_MODES = {
	"PLAYER": "WorldBuilderNormalPlayerTabModeCB",
	"MAP": "WorldBuilderNormalMapTabModeCB",
	"UNIT": "WorldBuilderToggleUnitEditCB",
	"CITY": "WorldBuilderToggleCityEditCB",
	"REVEAL": "WorldBuilderRevealTabModeCB",
	"DIPLOMACY": "WorldBuilderDiplomacyModeCB",
	"LANDMARK": "WorldBuilderLandmarkCB",
	"ERASE": "WorldBuilderEraseCB",
}


_HELP["wbgame"] = (
	"Change the whole game as the WorldBuilder does.",
	"startyear= sets the year the game began, negative for BC.",
	"reveal= and hide= take player IDs, whose teams then know the whole map or not.",
	"allplots= turns every plot into PLOT_PEAK, PLOT_HILLS, PLOT_LAND or PLOT_OCEAN, which cannot be undone.",
	"save= writes the game as a WorldBuilder scenario: through SASPilotClient.py a bare name goes to Saves/WorldBuilder, else a full path.",
	"To play a saved scenario, use 'start --save' with it.",
	"open=1 shows the WorldBuilder in the window, and open=0 returns to the game.",
	"mode= presses one of its mode buttons: PLAYER, MAP, UNIT, CITY, REVEAL, DIPLOMACY, LANDMARK or ERASE.",
	"regenerate=1 replaces the map with another by the same script, only on the first turn and before any players have met, and cannot be combined with other changes.",
	"args: startyear, reveal, hide, allplots, save, overwrite, open, mode, regenerate.",
)


def cmd_wbgame(args):
	game = gc.getGame()
	if args.get("regenerate"):
		if len(args) > 1:
			raise ValueError("regenerate=1 goes alone, as it replaces the map")
		if not _recorded(saspilot._saspilotGame("regenerateSASPilotMap").regenerateSASPilotMap):
			raise ValueError("the map can be regenerated only on the first turn of a single-player game, before any players have met, and not in a scenario")
		return {"regenerated": True}
	reveals = [(gc.getPlayer(iPlayer).getTeam(), True) for iPlayer in _playerIds(args.get("reveal"))]
	reveals.extend([(gc.getPlayer(iPlayer).getTeam(), False) for iPlayer in _playerIds(args.get("hide"))])
	szMode = None
	if args.get("mode") is not None:
		szMode = str(args["mode"]).upper()
		if not _MODES.has_key(szMode):
			raise ValueError("mode is one of %s" % ", ".join(sorted(_MODES.keys())))
		if not args.get("open") and not game.GetWorldBuilderMode():
			raise ValueError("the WorldBuilder is not open; open=1 shows it")
	ePlotType = None
	if args.get("allplots") is not None:
		ePlotType = _realEnum(PlotTypes, args["allplots"])
	if args.get("save") is not None:
		# <!-- custom: os for the file checks, and CvWBInterface as the WorldBuilder's own Save button calls it. (Claude code Opus 5.5) -->
		import os
		import CvWBInterface
		# <!-- custom: CvWBDesc writes to the name it is given with its own ending in place of any other, so that file is the one checked (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		szFile = os.path.splitext(os.path.normpath(str(args["save"])))[0] + ".CivBeyondSwordWBSave"
		if os.path.isfile(szFile) and args.get("overwrite") is not True:
			raise ValueError("%s exists; pass overwrite=true to replace it" % szFile)
	result = {}
	numbers = _numbers(args, "startyear")
	def edit():
		if numbers.has_key("startyear"):
			game.setStartYear(numbers["startyear"])
		if ePlotType is not None:
			CyMap().setAllPlotTypes(ePlotType)
		for (iTeam, bReveal) in reveals:
			# <!-- custom: One row in the Changes tab per team rather than one per plot, as the screen's Reveal All does. (Claude code Opus 5.5) -->
			game.beginSASWorldBuilderBulkEdit()
			bCompleted = False
			try:
				for i in range(CyMap().numPlots()):
					plot = CyMap().plotByIndex(i)
					if bReveal or not plot.isVisible(iTeam, False):
						plot.setRevealed(iTeam, bReveal, False, -1)
				bCompleted = True
			finally:
				game.endSASWorldBuilderBulkReveal(iTeam, bReveal, bCompleted)
	_recorded(edit)
	# <!-- custom: A load= option called CvWBInterface.readAndApplyDesc, and crashed Civ4 over a running turn-201 game, while the screen's Load button leaves the game for the scenario's setup, as 'start --save' does (2026-12-04). (Claude code Opus 5.5) -->
	if args.get("save") is not None:
		CvWBInterface.writeDesc((str(args["save"]),))
		result["saved"] = os.path.isfile(szFile)
		result["file"] = szFile
	if args.get("open") is not None:
		# <!-- custom: Without the "Are you sure?"
		# the menu asks first, and with the recorder on before the screen is drawn. (Claude code Opus 5.5) -->
		import sys
		sys.modules[saspilot._UI_NAME]._install()
		CyInterface().setWorldBuilder(bool(args["open"]))
		result["open"] = bool(args["open"])
	if szMode is not None:
		# <!-- custom: CvScreensInterface holds the functions the EXE calls for the WorldBuilder's buttons. (Claude code Opus 5.5) -->
		import CvScreensInterface
		getattr(CvScreensInterface, _MODES[szMode])()
		result["mode"] = szMode
	result["startYear"] = game.getStartYear()
	return result
