# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotTechs: technologies as a player weighs them: one tech and the path to it ('tech'), what to research and in what order ('research', 'freetech'), and the techs of the players met ('techs', 'rivaltechs'), with the tech graph's nodes and effects that 'graph kind=tech' returns.
# Split from SASPilotCore.py and SASPilotDiplomacy.py on 2026-11-28, named techs rather than research as research is one part of it (the user): 'techs' and 'rivaltechs' came from Diplomacy, as buying and selling techs is weighed against researching them, while 'trade', 'propose' and 'price', which deal in every item, stay there.
# 'graph' stays one command in SASPilotCore.py, which checks its arguments and asks each module for its kind's nodes, as Codex (GPT-6.2-Sol) proposed; helpers other files share, such as _techPathVisit (SASPilotMap's ship paths), _addTechCases (the research reminders) and _tradeTechs ('trade'), stay there and are reached as saspilot.
# SASPilotCore.py loads it from beside itself, again whenever it changes, and adds its commands and help. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *
# <!-- custom: getInfoTypeOrFail finds the techs 'tech' checks as missing. (Claude code Opus 5.5) -->
from SASUtils import getInfoTypeOrFail

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


def _techNodes():
	if "tech" not in saspilot._GRAPH_CACHE:
		rows = []
		for i in range(gc.getNumTechInfos()):
			info = gc.getTechInfo(i)
			rows.append({"type": info.getType(), "name": info.getDescription(), "baseCost": info.getResearchCost(),
				"era": saspilot._typeOrNone(gc.getEraInfo, info.getEra()), "grid": [info.getGridX(), info.getGridY()],
				"requires": _prerequisites(info, gc.getNUM_AND_TECH_PREREQS(), gc.getNUM_OR_TECH_PREREQS()),
				"disabled": bool(info.isDisable()), "repeatable": bool(info.isRepeat()), "tradeable": bool(info.isTrade())})
		saspilot._GRAPH_CACHE["tech"] = rows
	return saspilot._GRAPH_CACHE["tech"]


def _recordTechEffect(effects, iTech, effect, target, details=None):
	if iTech < 0:
		return
	row = {"effect": effect, "target": target}
	if details:
		row.update(details)
	effects[gc.getTechInfo(iTech).getType()].append(row)


def _techEffects(iCiv):
	key = ("effects", iCiv)
	if key in saspilot._GRAPH_CACHE:
		return saspilot._GRAPH_CACHE[key]
	effects = dict([(node["type"], []) for node in _techNodes()])
	# <!-- custom: Was "prerequisite" like the units and buildings a tech unlocks, so reading what a tech brings meant sorting TECH_ targets from the rest by hand (Continents game, 2026-11-14); techs it leads to now say leadsTo. (Claude code Opus 5.5) -->
	for node in _techNodes():
		for relation in ("all", "any"):
			for tech in node["requires"][relation]:
				effects[tech].append({"effect": "leadsTo", "target": node["type"], "group": relation})
	for kind in ("Build", "Civic", "Project", "Process", "Religion", "Corporation", "Promotion", "SpecialBuilding", "EspionageMission"):
		for i in range(getattr(gc, "getNum" + kind + "Infos")()):
			info = getattr(gc, "get" + kind + "Info")(i)
			_recordTechEffect(effects, info.getTechPrereq(), "prerequisite", info.getType())
	for node in saspilot._catalog()._upgradeNodes(iCiv):
		for tech in node["requires"]["techAll"]:
			effects[tech].append({"effect": "prerequisite", "target": node["type"], "requires": node["requires"]})
	civ = gc.getCivilizationInfo(iCiv)
	for i in range(gc.getNumBuildingClassInfos()):
		iBuilding = civ.getCivilizationBuildings(i)
		if iBuilding >= 0:
			info = gc.getBuildingInfo(iBuilding)
			requires = saspilot._catalog()._assetRequirements(info, "building")
			requires["corporation"] = saspilot._typeOrNone(gc.getCorporationInfo, info.getPrereqCorporation())
			for tech in requires["techAll"]:
				effects[tech].append({"effect": "prerequisite", "target": info.getType(), "requires": requires})
			_recordTechEffect(effects, info.getObsoleteTech(), "obsoletes", info.getType())
	for i in range(gc.getNumSpecialBuildingInfos()):
		info = gc.getSpecialBuildingInfo(i)
		_recordTechEffect(effects, info.getObsoleteTech(), "obsoletes", info.getType())
	for i in range(gc.getNumBonusInfos()):
		info = gc.getBonusInfo(i)
		for effect, tech in (("reveals", info.getTechReveal()), ("allowsResourceConnection", info.getTechCityTrade()), ("obsoletes", info.getTechObsolete())):
			_recordTechEffect(effects, tech, effect, info.getType())
	for i in range(gc.getNumBuildInfos()):
		info = gc.getBuildInfo(i)
		iTech = info.getTechPrereq()
		for effect, getter, target in (("allowsImprovementBuild", gc.getImprovementInfo, info.getImprovement()), ("allowsRouteBuild", gc.getRouteInfo, info.getRoute())):
			if target >= 0:
				result = getter(target)
				details = {"build": info.getType()}
				if effect == "allowsImprovementBuild":
					details["connectsBonuses"] = saspilot._infoTypes(gc.getBonusInfo, [j for j in range(gc.getNumBonusInfos()) if result.isImprovementBonusTrade(j)])
				else:
					details["bonusAll"] = saspilot._infoTypes(gc.getBonusInfo, [result.getPrereqBonus()])
					details["bonusAny"] = saspilot._infoTypes(gc.getBonusInfo, [result.getPrereqOrBonus(j) for j in range(gc.getNUM_ROUTE_PREREQ_OR_BONUSES())])
				_recordTechEffect(effects, iTech, effect, result.getType(), details)
		for j in range(gc.getNumFeatureInfos()):
			if info.isFeatureRemove(j):
				_recordTechEffect(effects, info.getFeatureTech(j), "allowsFeatureRemoval", gc.getFeatureInfo(j).getType(), {"build": info.getType(), "buildTech": saspilot._typeOrNone(gc.getTechInfo, iTech), "production": info.getFeatureProduction(j)})
	for i in range(gc.getNumTechInfos()):
		info = gc.getTechInfo(i)
		rows = effects[info.getType()]
		for flag in ("MapCentering", "MapVisible", "MapTrading", "TechTrading", "GoldTrading", "OpenBordersTrading", "DefensivePactTrading", "PermanentAllianceTrading", "VassalStateTrading", "BridgeBuilding", "Irrigation", "IgnoreIrrigation", "WaterWork", "RiverTrade", "ExtraWaterSeeFrom"):
			if getattr(info, "is" + flag)():
				rows.append({"effect": "enables", "target": flag})
		for field in ("TradeRoutes", "FeatureProductionModifier", "WorkerSpeedModifier", "Health", "Happiness", "FirstFreeTechs"):
			amount = getattr(info, "get" + field)()
			if amount:
				rows.append({"effect": "changes", "target": field, "amount": amount})
		iClass = info.getFirstFreeUnitClass()
		if iClass >= 0:
			iUnit = civ.getCivilizationUnits(iClass)
			if iUnit >= 0:
				rows.append({"effect": "firstDiscoveryUnit", "target": gc.getUnitInfo(iUnit).getType()})
		for j in range(gc.getNumTerrainInfos()):
			if info.isTerrainTrade(j):
				rows.append({"effect": "allowsTerrainTrade", "target": gc.getTerrainInfo(j).getType()})
		for j in range(gc.getNumRouteInfos()):
			route = gc.getRouteInfo(j)
			amount = route.getTechMovementChange(i)
			if amount:
				rows.append({"effect": "changesRouteMovementCost", "target": route.getType(), "amount": amount})
		for j in range(int(DomainTypes.NUM_DOMAIN_TYPES)):
			amount = info.getDomainExtraMoves(j)
			if amount:
				rows.append({"effect": "changesDomainMoves", "target": saspilot._enumName(DomainTypes, j), "amount": amount})
		for j in range(int(CommerceTypes.NUM_COMMERCE_TYPES)):
			commerce = gc.getCommerceInfo(j).getType()
			if info.isCommerceFlexible(j):
				rows.append({"effect": "allowsCommerceSlider", "target": commerce})
			for effect, amount in (("changesCommerceModifier", info.getCommerceModifier(j)), ("changesSpecialistCommerce", info.getSpecialistExtraCommerce(j))):
				if amount:
					rows.append({"effect": effect, "target": commerce, "amount": amount})
		for j in range(gc.getNumImprovementInfos()):
			improvement = gc.getImprovementInfo(j)
			for iYield in range(YieldTypes.NUM_YIELD_TYPES):
				amount = improvement.getTechYieldChanges(i, iYield)
				if amount:
					rows.append({"effect": "changesImprovementYield", "target": improvement.getType(), "yield": gc.getYieldInfo(iYield).getType(), "amount": amount})
	saspilot._GRAPH_CACHE[key] = effects
	return effects


_HELP["tech"] = (
	"Show one technology: rule effects and prerequisites, plus live research cost, progress, availability and which immediate prerequisites are missing.",
	"'path' lists every tech still to research for it, prerequisites first, in the order 'research tech=...' queues them, each with its remaining beakers and turns at the current rate.",
	"pathRemaining and pathTurns add them up.",
	"Effects say leadsTo for techs it is a prerequisite of, and prerequisite for the units, buildings and other things it unlocks.",
	"args: type (TECH_ type), player.",
)


def cmd_tech(args):
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "research progress")
	iTech = saspilot._typedIndex(args["type"], "TECH_", gc.getNumTechInfos(), gc.getTechInfo)
	node = dict(_techNodes()[iTech])
	team = gc.getTeam(player.getTeam())
	effects = _techEffects(player.getCivilizationType())[node["type"]]
	node["effects"] = []
	for effect in effects:
		row = dict(effect)
		if "requires" in row:
			row["otherMissingTechs"] = [tech for tech in row["requires"]["techAll"] if tech != node["type"]
				and not team.isHasTech(getInfoTypeOrFail(tech))]
		node["effects"].append(row)
	requires = node["requires"]
	node["missingAll"] = [tech for tech in requires["all"] if not team.isHasTech(getInfoTypeOrFail(tech))]
	node["missingAny"] = []
	if requires["any"] and not [tech for tech in requires["any"] if team.isHasTech(getInfoTypeOrFail(tech))]:
		node["missingAny"] = requires["any"]
	node["known"] = bool(team.isHasTech(iTech))
	node["canResearch"] = bool(player.canResearch(iTech, False))
	node["cost"] = team.getResearchCost(iTech)
	node["progress"] = team.getResearchProgress(iTech)
	# <!-- custom: missingAll and missingAny named only the immediate prerequisites, so at turn 19 of the Continents game (2026-11-14) a tech plan toward a goal meant one 'tech' call per step and adding the costs by hand.
	# The path lists every tech still to research, prerequisites first, with what each costs and takes at the current rate. (Claude code Opus 5.5) -->
	path = []
	if not node["known"]:
		saspilot._techPathVisit(player, team, iTech, path, {}, {})
	node["path"] = [{"tech": gc.getTechInfo(i).getType(), "remaining": team.getResearchCost(i) - team.getResearchProgress(i), "turns": player.getResearchTurnsLeft(i, True)} for i in path]
	node["pathRemaining"] = sum([entry["remaining"] for entry in node["path"]])
	node["pathTurns"] = sum([entry["turns"] for entry in node["path"]])
	return node


_HELP["research"] = (
	"Without args: the techs the player knows (known), the techs it can research now, each with its turns and its case (resources of ours it improves, met civs that would sell it to us now in buyFrom, how many met civs lack it in sellTo when the XML lets it be traded, the techs it leads to, what it unlocks, and meetsNeeds: a happiness or health building where a city has a margin of 1 or less, marking the limit that binds first, or a land unit stronger than any we train, with the resources it needs and our status for each), and limits (each city's happy and health margins, and which binds first), and the research queue.",
	"With tech: research it.",
	"A tech not available yet is queued after its missing prerequisites, as a shift-click in the tech tree does.",
	"append=1 adds to the queue instead of replacing it.",
	"With effects=1, include the effects of each available tech.",
	"With ahead=N, every tech at most N techs away, in F6 column then row order, with era, steps, beakers and turns to reach it, the techs on the way, its OR alternatives (orChoice), what it unlocks or reveals, the met players seen to hold it and whether the XML lets it be traded.",
	"'rivals' lists each met player's current research with its percent, or unknown when espionage does not show it.",
	"args: tech (TECH_ type), append, effects, ahead, player.",
)


def cmd_research(args):
	player = saspilot._player(args)
	# <!-- custom: The user's idea (2026-11-15): go by proximity and read techs in the tree's own layout rather than from memory. ahead=N lists every tech whose path holds at most N techs, sorted by F6 column then row, with its era. (Claude code Opus 5.5) -->
	if args.get("ahead") is not None:
		saspilot._requireOwnTeamUnderFog(args, player, "research progress")
		iFogTeam = saspilot._fogTeam(args)
		return _techsAhead(player, int(args["ahead"]), iFogTeam >= 0)
	if args.get("tech") is None:
		# <!-- custom: The list first held only the names, so choosing a tech meant a 'py' call per tech for what the window's tech chooser shows at a glance, its turns (fog-on playthrough, 2026-11-13).
		# Each entry now has its turns at the current rate, its cost and the progress already made. (Claude code Opus 5.5) -->
		team = gc.getTeam(player.getTeam())
		available = [{"tech": gc.getTechInfo(i).getType(), "turns": player.getResearchTurnsLeft(i, True), "cost": team.getResearchCost(i), "progress": team.getResearchProgress(i)} for i in range(gc.getNumTechInfos()) if player.canResearch(i, False)]
		if args.get("effects"):
			effects = _techEffects(player.getCivilizationType())
			for entry in available:
				entry["effects"] = effects[entry["tech"]]
		# <!-- custom: For each tech, the resources in sight whose improvement it would unlock, so "what would this tech do for the land we know" is read beside it: at turn 16 of the Continents replay (2026-11-19) the user looked through the resources to find that Agriculture had nothing to improve yet, and asked for it in the API. (Claude code Opus 5.5) -->
		uses = {}
		for resource in saspilot._command("resources")(args)["resources"]:
			for build in resource["builds"]:
				if not build["haveTech"] and build["tech"]:
					uses.setdefault(build["tech"], []).append("%s@%d,%d" % (resource["bonus"][6:], resource["x"], resource["y"]))
		for entry in available:
			entry["forOurResources"] = uses.get(entry["tech"], [])
		# <!-- custom: At turn 54 of the 2026-11-19 validation run the agent researched Calendar with no case for it, then nearly dropped it for The Wheel; the user asked whether it had read the market and a need.
		# So each tech comes with its case: who would sell it to us now (buy, don't research), how many met civs lack it while the XML lets it be traded (sell it on), and the techs it leads to.
		# A tech with none of these and no resource of ours to improve is named in 'reminders' (research). (Claude code Opus 5.5) -->
		limits = saspilot._addTechCases(player, args, available)
		# <!-- custom: The techs already known, as the tech screen shows them; at turn 0 of the Continents game (2026-11-19) they took a 'py' snippet, which the play role refuses. (Claude code Opus 5.5) -->
		known = [gc.getTechInfo(i).getType() for i in range(gc.getNumTechInfos()) if team.isHasTech(i)]
		return {"known": known, "available": available, "queue": _researchQueue(player), "limits": limits}
	iTech = saspilot._typedIndex(args["tech"], "TECH_", gc.getNumTechInfos(), gc.getTechInfo)
	# <!-- custom: Only techs available now were taken, so 'tech=TECH_BRONZE_WORKING' was refused while Mining was its one missing prerequisite (fog-on playthrough, 2026-11-13).
	# CvPlayer::pushResearch queues the missing prerequisites first, as the tech tree's shift-click does, so take any tech the player could ever research and does not have. (Claude code Opus 5.5) -->
	if gc.getTeam(player.getTeam()).isHasTech(iTech):
		raise ValueError("player %d already has %s" % (player.getID(), args["tech"]))
	if not player.canEverResearch(iTech):
		raise ValueError("player %d can never research %s" % (player.getID(), args["tech"]))
	# <!-- custom: pushResearch returns false when it could not queue the tech, and a clearing push may then leave the queue empty or partly filled (Codex's review); report it with the queue as it is. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	# <!-- custom: Cleared here rather than by pushResearch's own flag: CvPlayer::pushResearch returns before clearing when the tech is already queued, so in the scouting trial (2026-11-14) 'research tech=TECH_AGRICULTURE', meant to restart the queue at the current tech, left Mining before Animal Husbandry. Progress is kept per tech, so clearing loses none. (Claude code Opus 5.5) -->
	# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: One message: CvNetResearch::Execute clears the queue itself for a tech already queued when shift is off, the case the comment above describes, so the first version's clear (NO_TECH) before an append was not needed (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._network():
		saspilot._requireActivePlayer(player.getID(), "player %d's research" % player.getID())
		CyMessageControl().sendResearch(iTech, bool(args.get("append", False)))
		return saspilot._sent("research", {"tech": args["tech"], "append": bool(args.get("append", False))})
	if not args.get("append", False):
		player.clearResearchQueue()
	if not player.pushResearch(iTech, False):
		raise ValueError("could not queue %s; research queue now: %s" % (args["tech"], ", ".join([entry["tech"] for entry in _researchQueue(player)]) or "empty"))
	return {"research": saspilot._typeOrNone(gc.getTechInfo, player.getCurrentResearch()), "queue": _researchQueue(player)}


def _techsAhead(player, iMaxSteps, bFog):
	team = gc.getTeam(player.getTeam())
	memo = {}
	rows = []
	effects = _techEffects(player.getCivilizationType())
	# <!-- custom: The user's follow-up (2026-11-15): alternatives and rivals' techs help strategize.
	# Holders are the met players whose techs we can see, under fog only those canSeeTech allows, as in 'techs'. (Claude code Opus 5.5) -->
	others = [gc.getPlayer(i) for i in range(gc.getMAX_CIV_PLAYERS()) if i != player.getID() and gc.getPlayer(i).isAlive() and not gc.getPlayer(i).isBarbarian() and not gc.getPlayer(i).isMinorCiv() and team.isHasMet(gc.getPlayer(i).getTeam())]
	if bFog:
		others = [other for other in others if player.canSeeTech(other.getID())]
	for iTech in range(gc.getNumTechInfos()):
		if team.isHasTech(iTech) or not player.canEverResearch(iTech):
			continue
		path = []
		saspilot._techPathVisit(player, team, iTech, path, {}, memo)
		if len(path) > iMaxSteps:
			continue
		info = gc.getTechInfo(iTech)
		rows.append({"tech": info.getType(), "era": saspilot._typeOrNone(gc.getEraInfo, info.getEra()), "grid": [info.getGridX(), info.getGridY()], "steps": len(path),
			"pathRemaining": sum([team.getResearchCost(i) - team.getResearchProgress(i) for i in path]), "pathTurns": sum([player.getResearchTurnsLeft(i, True) for i in path]),
			"path": [gc.getTechInfo(i).getType() for i in path[:-1]],
			"unlocks": [effect["target"] for effect in effects[info.getType()] if effect["effect"] in ("prerequisite", "reveals")],
			"holders": [other.getName() for other in others if gc.getTeam(other.getTeam()).isHasTech(iTech)], "xmlTradeable": bool(info.isTrade())})
		options = [info.getPrereqOrTechs(i) for i in range(gc.getNUM_OR_TECH_PREREQS()) if info.getPrereqOrTechs(i) >= 0]
		if len(options) > 1:
			rows[-1]["orChoice"] = [gc.getTechInfo(i).getType() for i in options]
	rows.sort(lambda a, b: cmp(a["grid"], b["grid"]))
	# <!-- custom: The user asked whether a rival is researching a tech, with its percent, or whether that is unknown (2026-11-15).
	# The game shows a rival's research only through espionage (K-Mod's canSeeResearch, as the Espionage Advisor does), so under fog the rest say unknown. (Claude code Opus 5.5) -->
	rivals = []
	for other in [gc.getPlayer(i) for i in range(gc.getMAX_CIV_PLAYERS()) if i != player.getID() and gc.getPlayer(i).isAlive() and not gc.getPlayer(i).isBarbarian() and not gc.getPlayer(i).isMinorCiv() and team.isHasMet(gc.getPlayer(i).getTeam())]:
		entry = {"player": other.getID(), "name": other.getName(), "research": "unknown"}
		iResearch = other.getCurrentResearch()
		if not bFog or player.canSeeResearch(other.getID()):
			entry["research"] = saspilot._typeOrNone(gc.getTechInfo, iResearch)
			if iResearch >= 0:
				otherTeam = gc.getTeam(other.getTeam())
				entry["percent"] = otherTeam.getResearchProgress(iResearch) * 100 / max(1, otherTeam.getResearchCost(iResearch))
				for row in rows:
					if row["tech"] == entry["research"]:
						row.setdefault("researchedBy", []).append(other.getName())
		rivals.append(entry)
	return {"ahead": rows, "rivals": rivals}


def _researchQueue(player):
	# <!-- custom: CyPlayer exposes no queue list, only each tech's position in it (1 is the current one), so rebuild the order from getQueuePosition. (Claude code Opus 5.5) -->
	queued = [(player.getQueuePosition(i), i) for i in range(gc.getNumTechInfos()) if player.isResearchingTech(i)]
	queued.sort()
	return [{"tech": gc.getTechInfo(i).getType(), "turns": player.getResearchTurnsLeft(i, False)} for (iPosition, i) in queued]


_HELP["freetech"] = (
	"Choose a free tech, such as the Oracle's, as the tech chooser does: 'todo' lists the held BUTTONPOPUP_CHOOSETECH with data1 above 0 while one is owed.",
	"Without tech: the techs it may be.",
	"args: tech (TECH_ type).",
)


def cmd_freetech(args):
	# <!-- custom: The Oracle's free tech at turn 105 of the fog-on playthrough (2026-11-13) waited in a held choose-tech popup that 'todo' hid, as it left out every choose-tech popup while research was set; 'answer' only drops it.
	# The count of techs owed is the popup's data1. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._activePlayerId())
	if not saspilot._saspilotGame("isSASPilotChoosingFreeTech").isSASPilotChoosingFreeTech():
		raise ValueError("no free tech is owed now")
	# <!-- custom: Held choosers only: the DLL cannot close one on display, and Codex's review found that a spent displayed chooser becomes usable again with a later award.
	# Holding starts at the load, so one on display is rare; it is then the window's to answer. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	held = [popup for popup in saspilot._popups() if popup["state"] == "HELD" and popup["type"] == "BUTTONPOPUP_CHOOSETECH" and popup["data1"] > 0]
	if not held:
		raise ValueError("the free-tech chooser is on display, not held; choose in the window")
	if args.get("tech") is None:
		return {"owed": held[0]["data1"], "techs": [gc.getTechInfo(i).getType() for i in range(gc.getNumTechInfos()) if player.canResearch(i, False)]}
	iTech = saspilot._typedIndex(args["tech"], "TECH_", gc.getNumTechInfos(), gc.getTechInfo)
	# <!-- custom: The DLL now takes the chooser's ID (-1 for the one on display), reads the count from it and removes only that one: closing choosers by type and count could discard a second award (Codex's review).
	# Needs a DLL built after 2026-11-13's round 7. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if not saspilot._saspilotGame("chooseSASPilotFreeTech").chooseSASPilotFreeTech(iTech, held[0]["id"]):
		raise ValueError("%s cannot be the free tech" % args["tech"])
	return {"chosen": args["tech"]}


_HELP["rivaltechs"] = (
	"Met rivals' tech trees beside ours.",
	"Under fog only the rivals whose techs we can see (canSeeTech, advc.120d), as the Foreign Advisor's Techs tab shows them, the one window that does (the tech screen shows other trees only in Debug Mode).",
	"With one rival: the techs they know, the ones they could research next, what they have that we lack (to ask for), what we have that they lack (to offer), and races (one of their next techs that we research or queue).",
	"'layout' gives the tree by tech-screen column, each tech with who knows it ('us' and player IDs) and next:ID for a rival that could research it next.",
	"With several rivals (with=8,3 or with=all for every met one) the layout overlaps them all.",
	"args: with (player ID, list or all), player.",
)


def cmd_rivaltechs(args):
	# <!-- custom: The user's idea at turn 65 of the islands replay (2026-11-15), just after first contact with Pericles: research a tech he lacks to trade for his, and lay the rivals' trees out beside ours, one or several overlapped, to reason about them. The tech screen shows which met civs know each tech, so these are a player's facts; what a rival researches now needs espionage ('research ahead=N' shows it then). (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	# <!-- custom: Under fog only our own team's view, as 'military' does: another team's contacts and tech visibility are not ours to read (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	saspilot._requireOwnTeamUnderFog(args, player, "rival techs")
	ourTeam = gc.getTeam(player.getTeam())
	if args.get("with") is None:
		raise ValueError("this command needs with=<player ID>, a list or all; 'players' lists them")
	# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
	bAll = str(args["with"]) == "all"
	if bAll:
		rivals = [gc.getPlayer(i) for i in range(gc.getMAX_CIV_PLAYERS()) if gc.getPlayer(i).isAlive() and i != player.getID() and gc.getPlayer(i).getTeam() != player.getTeam() and ourTeam.isHasMet(gc.getPlayer(i).getTeam())]
	else:
		rivals = []
		for szId in str(args["with"]).replace("[", "").replace("]", "").split(","):
			# <!-- custom: Checked before gc.getPlayer, which indexes the player array without a check, so a negative ID read before it; and an unmet player is refused by ID, as its name is not known to us (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			rival = gc.getPlayer(saspilot._checkedPlayerId(szId))
			if not ourTeam.isHasMet(rival.getTeam()):
				raise ValueError("player %s is not met; their techs are not shown to us" % szId)
			rivals.append(rival)
	# <!-- custom: Under fog, only rivals whose techs the window shows: the Foreign Advisor's Techs tab hides a player's techs unless canSeeTech allows (advc.120d), as 'techs' already checks, while this listed every met rival's (the collector audit of 2026-11-29); the tech screen shows other trees only in Debug Mode. (Claude code Opus 5.5) -->
	if saspilot._fogTeam(args) >= 0:
		if bAll:
			rivals = [rival for rival in rivals if player.canSeeTech(rival.getID())]
		else:
			hidden = [rival.getName() for rival in rivals if not player.canSeeTech(rival.getID())]
			if hidden:
				raise ValueError("%s's techs are not shown to us: the Foreign Advisor's Techs tab hides them while canSeeTech is false (advc.120d), which contact, tech trading or vassalage changes" % ", ".join(hidden))
	if not rivals:
		raise ValueError("no met rival whose techs we can see")
	# <!-- custom: CyPlayer has no queue list; isResearchingTech covers the current tech and the queue (a first version called a getResearchQueueTech that does not exist). (Claude code Opus 5.5) -->
	queued = {}
	for i in range(gc.getNumTechInfos()):
		if player.isResearchingTech(i):
			queued[i] = True
	columns = {}
	single = len(rivals) == 1
	known, nextUp, weLack, theyLack, races = [], [], [], [], []
	for i in range(gc.getNumTechInfos()):
		info = gc.getTechInfo(i)
		holders = []
		if ourTeam.isHasTech(i):
			holders.append("us")
		nexts = []
		for rival in rivals:
			bThem = gc.getTeam(rival.getTeam()).isHasTech(i)
			if bThem:
				holders.append(str(rival.getID()))
			elif rival.canResearch(i, False):
				nexts.append("next:%d" % rival.getID())
			if single:
				if bThem:
					known.append(info.getType())
					if not ourTeam.isHasTech(i):
						weLack.append({"tech": info.getType(), "xmlTradeable": bool(info.isTrade())})
				elif rival.canResearch(i, False):
					nextUp.append(info.getType())
					if queued.has_key(i):
						races.append(info.getType())
				# <!-- custom: Each with the XML trade flag: SAS turns it off for Writing and The Wheel, so Writing, the one tech we had and Pericles lacked, was never on the trade screen. (Claude code Opus 5.5) -->
				if ourTeam.isHasTech(i) and not bThem:
					theyLack.append({"tech": info.getType(), "xmlTradeable": bool(info.isTrade())})
		if holders or nexts:
			columns.setdefault(info.getGridX(), []).append("%s[%s]" % (info.getType()[5:], ",".join(holders + nexts)))
	layout = ["col %d: %s" % (iColumn, " ".join(columns[iColumn])) for iColumn in sorted(columns.keys())]
	result = {"with": [{"player": rival.getID(), "name": rival.getName()} for rival in rivals], "layout": layout}
	if single:
		result.update({"knownCount": len(known), "next": nextUp, "theyHaveWeLack": weLack, "weHaveTheyLack": theyLack, "races": races})
	return result


_HELP["bulbs"] = (
	"The tech each Great Person would discover now, as the Technology Advisor's bulbing indicators show it (tech null when none is left).",
	"afterQueue is given when researching the techs queued now would change it.",
	"args: player.",
)


def cmd_bulbs(args):
	# <!-- custom: The user's question at the bulbing indicators' rewrite (2026-12-03): no command gave them, though which tech a Great Scientist would give decides whether to research or keep it.
	# Read through the Technology Advisor's own collectTechPrefs. See KI#85.2. (Claude code Opus 5.5) -->
	import CvScreensInterface
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "bulbs")
	# <!-- custom: What a teammate queued is theirs, so under fog afterQueue is the active player's alone (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	bQueue = saspilot._fogTeam(args) < 0 or player.getID() == saspilot._activePlayerId()
	rows = []
	for (iFlavor, iUnit, pTech, pQueuedTech) in CvScreensInterface.techChooser.collectTechPrefs(player.getID())[1]:
		row = {"unit": gc.getUnitInfo(iUnit).getType(), "tech": None}
		if pTech:
			row["tech"] = pTech.getInfo().getType()
		if pQueuedTech and bQueue:
			row["afterQueue"] = pQueuedTech.getInfo().getType()
		rows.append(row)
	return {"player": player.getID(), "bulbs": rows}


_HELP["techs"] = (
	"The tech market across the players met: each tech the player lacks that some of them have, with its research cost, whether the XML lets it be traded at all (bTrade, which SAS turns off for some techs), and per holder whether it can be traded now and the AI's answer (DENIAL_ type, or null when it would trade).",
	"Then the techs we can research that none of them has (nobodyHas, to research and trade on), and per player met, the techs the player could give them.",
	"unseenPlayers counts met players whose techs the fog hides.",
	"A holder at war ('atWar') can still answer for a tech put in the same deal as a peace treaty, as the diplomacy screen allows.",
	"args: player.",
)


def cmd_techs(args):
	# <!-- custom: Buying techs well needs the whole market: who has what, which techs the XML forbids trading (32 in SAS by bTrade, such as Bronze Working, Iron Working, Engineering, Gunpowder and Code of Laws), and which holder would trade.
	# 'trade' answered one leader at a time; the user asked for a view to get the best deals (2026-11-13). (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	team = gc.getTeam(player.getTeam())
	# <!-- custom: Under fog, as the Foreign Trade Advisor's tech tab shows it (CvForeignTradeAdvisor.py): a met player's techs only when canSeeTech allows, and a tech they hold but cannot trade only when we could research it.
	# The first version listed every met player's techs, which Codex's review found reveals more than the window (2026-11-13). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iFogTeam = saspilot._fogTeam(args)
	if iFogTeam >= 0 and player.getTeam() != iFogTeam:
		raise ValueError("with fog on, 'techs' is only for the viewing team")
	# <!-- custom: Since 2026-11-29 the Techs tab's own rows, from CvForeignTradeAdvisor.collectTechDealRows (the collector audit): this command had copied its gates, which leaders show their techs (canSeeTech), "will trade" as no denial from a leader willing to talk, the gold a leader could pay, and under fog a held tech only when tradeable or one we could research.
	# The rows read the DLL's trade table (_tradeTechs), the same canTradeItem and getTradeDenial per tech as the tab's Python, as the Python took 2.05 ms against 0.70 ms at turn 100 of a Huge game (1.18 ms now, the rows' extra tests included); on that save the reply matched the copy's, fog on and off; with fog off they fill hidden leaders too (bRevealAll), as this command did before. (Claude code Opus 5.5) -->
	import CvScreensInterface
	rows = CvScreensInterface.foreignTradeAdvisor.collectTechDealRows(player.getID(), saspilot._tradeTechs, iFogTeam < 0)
	iMet = len(rows)
	if iFogTeam >= 0:
		rows = [row for row in rows if not row["hidden"]]
	others = [gc.getPlayer(row["player"]) for row in rows]
	byPlayer = dict([(row["player"], row) for row in rows])
	# <!-- custom: What each leader could put on the table for us, with its denial: the tab's Will Trade and Won't Trade columns. (Claude code Opus 5.5) -->
	theyCan = {}
	for row in rows:
		denials = dict([(iTech, None) for iTech in row["willTrade"]])
		for (iTech, szDenial) in row["wontTrade"]:
			denials[iTech] = szDenial
		theyCan[row["player"]] = denials
	wanted = []
	nobodyHas = []
	for iTech in range(gc.getNumTechInfos()):
		info = gc.getTechInfo(iTech)
		if team.isHasTech(iTech):
			continue
		holders = []
		for other in others:
			if not gc.getTeam(other.getTeam()).isHasTech(iTech):
				continue
			row = byPlayer[other.getID()]
			entry = {"player": other.getID(), "name": other.getName(), "atWar": bool(row["atWar"]), "canTrade": theyCan[other.getID()].has_key(iTech)}
			# <!-- custom: Under fog, a tech held but not tradeable shows only where we could research it, the tab's Can't Trade (Them) column. (Claude code Opus 5.5) -->
			if iFogTeam >= 0 and not entry["canTrade"] and iTech not in row["cantThem"]:
				continue
			if entry["canTrade"] and not other.isHuman():
				entry["denial"] = theyCan[other.getID()][iTech]
				# <!-- custom: canTradeItem says the tech may go in a deal, not that its holder would: the advisor marks "Will Trade" only with no denial and a leader willing to talk (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
				entry["willTalk"] = bool(row["willTalk"])
			holders.append(entry)
		if holders:
			wanted.append({"tech": info.getType(), "cost": team.getResearchCost(iTech), "progress": team.getResearchProgress(iTech), "xmlTradeable": bool(info.isTrade()), "canResearch": bool(player.canResearch(iTech, False)), "holders": holders})
		# <!-- custom: Techs we can research that no player listed here has: the user pointed out at turn 139 of the turn-0 game (2026-11-14) that the agent kept researching techs every neighbour had, which trade buys far cheaper (Zara sold Philosophy, 425 beakers, for 70 gold), while a tech nobody has can be traded to several leaders.
		# Players whose techs the fog hides are not listed, so 'unseenPlayers' says how many could still hold these. (Claude code Opus 5.5) -->
		elif player.canResearch(iTech, False):
			nobodyHas.append({"tech": info.getType(), "cost": team.getResearchCost(iTech), "progress": team.getResearchProgress(iTech), "xmlTradeable": bool(info.isTrade())})
	weCouldGive = []
	for other in others:
		row = byPlayer[other.getID()]
		# <!-- custom: Every tech we could put on the table, a denial of ours or not, the rows' canGive: the tab's Wants column drops those we would refuse, which an AI player= would have lost here (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		entry = {"player": other.getID(), "name": other.getName(), "techs": [gc.getTechInfo(iTech).getType() for iTech in row["canGive"]]}
		# <!-- custom: The gold each leader could pay at once, as the Foreign Advisor's Techs tab shows it under its coin column (AI_maxGoldTrade, when either side has gold trading and the leader will talk): the user pointed to the tab at turn 140 of the turn-0 game (2026-11-14), where Zara Yaqob held 590, a buyer for a tech nobody else has. (Claude code Opus 5.5) -->
		if not other.isHuman() and row["maxGoldTrade"] is not None:
			entry["maxGoldTrade"] = row["maxGoldTrade"]
		weCouldGive.append(entry)
	return {"wanted": wanted, "nobodyHas": nobodyHas, "unseenPlayers": iMet - len(others), "weCouldGive": weCouldGive}


def techGraphNodes(iCiv):
	# <!-- custom: 'graph kind=tech' for the civilization iCiv: each tech's node with its effects, which SASPilotCore.py's 'graph' asks for since the 2026-11-28 split. (Claude code Opus 5.5) -->
	effects = _techEffects(iCiv)
	return [dict(node, effects=effects[node["type"]]) for node in _techNodes()]


# <!-- custom: A tech's 'all' and 'any' prerequisites, moved here from SASPilotCore.py on 2026-11-28, as only the tech graph's nodes read them (the core audit). (Claude code Opus 5.5) -->
def _prerequisites(info, allCount, anyCount):
	return {
		"all": saspilot._infoTypes(gc.getTechInfo, [info.getPrereqAndTechs(i) for i in range(allCount)]),
		"any": saspilot._infoTypes(gc.getTechInfo, [info.getPrereqOrTechs(i) for i in range(anyCount)]),
	}


_HELP["obsolete"] = (
	"What our techs made obsolete: units and buildings of our civilization, each with the tech and how many we still have.",
	"'next' lists what each tech we could research now would make obsolete.",
	"A unit can also leave the production window because all its upgrades can be built.",
	"'city' lists what a city offers.",
	"args: player.",
)


def cmd_obsolete(args):
	# <!-- custom: Before, each unit's page gave its tech, to be compared with ours one by one (the user's question, 2026-12-04). (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "what is obsolete")
	team = gc.getTeam(player.getTeam())
	civ = gc.getCivilizationInfo(player.getCivilizationType())
	now = []
	soon = {}
	# <!-- custom: Counted by type, with those we own but could not build, such as a gifted Ballista Elephant, which a count by class gave as a War Elephant (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	units = {}
	for unit in saspilot._units(player):
		units[unit.getUnitType()] = units.get(unit.getUnitType(), 0) + 1
	buildings = dict([(i, player.countNumBuildings(i)) for i in range(gc.getNumBuildingInfos())])
	ownUnits = [civ.getCivilizationUnits(i) for i in range(gc.getNumUnitClassInfos())]
	ownBuildings = [civ.getCivilizationBuildings(i) for i in range(gc.getNumBuildingClassInfos())]
	for (iAssets, own, counts, getInfo) in ((gc.getNumUnitInfos(), ownUnits, units, gc.getUnitInfo), (gc.getNumBuildingInfos(), ownBuildings, buildings, gc.getBuildingInfo)):
		for iAsset in range(iAssets):
			iCount = counts.get(iAsset, 0)
			if iCount == 0 and iAsset not in own:
				continue
			info = getInfo(iAsset)
			techs = [info.getObsoleteTech()]
			# <!-- custom: A Temple or Monastery also goes with its kind's tech, as in CvTeam::processTech. (Claude code Opus 5.5) -->
			if hasattr(info, "getSpecialBuildingType") and info.getSpecialBuildingType() >= 0:
				techs.append(gc.getSpecialBuildingInfo(info.getSpecialBuildingType()).getObsoleteTech())
			techs = [iTech for iTech in techs if iTech >= 0]
			known = [iTech for iTech in techs if team.isHasTech(iTech)]
			row = {"type": info.getType(), "have": iCount}
			if known:
				row["tech"] = gc.getTechInfo(known[0]).getType()
				now.append(row)
				continue
			for iTech in techs:
				if player.canResearch(iTech, False):
					soon.setdefault(gc.getTechInfo(iTech).getType(), []).append(row)
	return {"now": now, "next": soon}
