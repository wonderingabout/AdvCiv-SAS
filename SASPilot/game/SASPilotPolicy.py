# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotPolicy: the empire's policies, as the Policy Advisor shows them: civics ('civics'), religion ('religion') and corporations ('corporations').
# Split from SASPilotCore.py on 2026-11-28, the user's grouping: these are choices between alternatives a player adopts and switches, a state religion or a civic in each category, while techs are a path one completes, which is why they are not with SASPilotTechs.py.
# Religion also spreads culture, but choosing a state religion is a policy, so it is here rather than with culture.
# Helpers other files share stay in SASPilotCore.py and are reached as saspilot.
# SASPilotCore.py loads it from beside itself, again whenever it changes, and adds its commands and help. (Claude code Opus 5.5) -->

from CvPythonExtensions import *
# <!-- custom: CvScreensInterface for the Policy Advisor screen object 'corporations' copies to read the tab through its own code; SASCurrentDefines for the corporation define that screen reads when first drawn.
# Both stay imported in SASPilotCore.py too, whose other commands use them. (Claude code Opus 5.5) -->
import CvScreensInterface
import SASCurrentDefines

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


_HELP["civics"] = (
	"Without set: each civic option with the current civic and the ones the player can adopt, and whether a revolution is possible now.",
	"Timing: each civic or religion change costs its own anarchy, and no second change can start while anarchy runs (CvPlayer::canRevolution and canConvert refuse it), so changes cannot share one anarchy.",
	"A golden age makes both free.",
	"Switch when a candidate pays soon (couldWhipNow, upkeep saved, a needed effect, the binding happiness or health limit rather than a spare one).",
	"Weigh the anarchy turns' cost (anarchyCostPerTurn) against what the civic returns soon, rather than adopting it because it is available: the 2026-11-19 validation run took Slavery for 2 turns of anarchy at turn 37, and its two whips in the next 20 turns (a Settler 3 turns sooner, an Archer about 12 turns sooner in a 2-hammer city with no defender) likely repaid it.",
	"With set: adopt those civics, one per option at most, as the civics screen's Revolution button does.",
	"A change with anarchy needs confirm=1.",
	"args: set (list of CIVIC_ types), confirm, player.",
)


def cmd_civics(args):
	player = saspilot._player(args)
	civics = [player.getCivics(i) for i in range(gc.getNumCivicOptionInfos())]
	if args.get("set") is None:
		options = {}
		for iOption in range(gc.getNumCivicOptionInfos()):
			available = [gc.getCivicInfo(i).getType() for i in range(gc.getNumCivicInfos()) if gc.getCivicInfo(i).getCivicOptionType() == iOption and player.canDoCivics(i)]
			options[gc.getCivicOptionInfo(iOption).getType()] = {"current": gc.getCivicInfo(civics[iOption]).getType(), "available": available}
		# <!-- custom: When a switch pays, not only that it is possible: the user's request after Slavery cost 2 turns of anarchy at turn 26 of the 2026-11-19 validation run with nothing to whip.
		# Per candidate civic: anarchy turns alone, upkeep change, and for a whip civic the cities that could whip now; anarchyCostPerTurn is what the empire makes in a turn, all lost in anarchy. (Claude code Opus 5.5) -->
		iUpkeepNow = player.getCivicUpkeep(civics, False)
		candidates = []
		for iOption in range(gc.getNumCivicOptionInfos()):
			for iCivic in range(gc.getNumCivicInfos()):
				kCivic = gc.getCivicInfo(iCivic)
				if kCivic.getCivicOptionType() != iOption or iCivic == civics[iOption] or not player.canDoCivics(iCivic):
					continue
				changed = list(civics)
				changed[iOption] = iCivic
				entry = {"civic": kCivic.getType(), "anarchyTurns": player.getCivicAnarchyLength(changed), "upkeepChange": player.getCivicUpkeep(changed, False) - iUpkeepNow}
				whips = [i for i in range(gc.getNumHurryInfos()) if kCivic.isHurry(i) and gc.getHurryInfo(i).getProductionPerPopulation() > 0]
				if whips:
					ready = []
					(city, it) = player.firstCity(False)
					while city:
						# <!-- custom: The DLL's own population cost (CvCity::hurryPopulation), as the city screen's whip and 'hurry' use it: this computed (needed + per citizen - 1) / per citizen with the game speed only, leaving out the hurry modifiers, the new-build penalty and this turn's production, so it could disagree with the whip button (the collector audit of 2026-11-29). (Claude code Opus 5.5) -->
						# <!-- custom: CvCity::canHurry's other tests, all but the civic the preview assumes: a unit or building (a process such as Wealth needs MAX_INT production, and a project cannot be whipped), no disorder, and production not already enough to finish this turn, through the two-flag binding of its getCurrentProductionDifference (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
						bWhippable = (city.isProductionUnit() or city.isProductionBuilding()) and not city.isDisorder() and city.getCurrentProductionDifference(True, True) + city.getProduction() + city.minPlotProduction() < city.getProductionNeeded()
						if bWhippable and city.maxHurryPopulation() > 0:
							iPop = city.hurryPopulation(whips[0])
							if iPop > 0 and iPop <= city.maxHurryPopulation():
								ready.append({"city": city.getName(), "build": str(saspilot._orderData(city.getOrderFromQueue(0))), "population": iPop})
						(city, it) = player.nextCity(it, False)
					entry["couldWhipNow"] = ready
				candidates.append(entry)
		iHammers = 0
		(city, it) = player.firstCity(False)
		while city:
			iHammers += city.getYieldRate(YieldTypes.YIELD_PRODUCTION)
			(city, it) = player.nextCity(it, False)
		return {"options": options, "canRevolution": player.canRevolution(0), "revolutionTimer": player.getRevolutionTimer(), "anarchyTurns": player.getAnarchyTurns(), "candidates": candidates, "anarchyCostPerTurn": {"hammers": iHammers, "commerce": player.calculateTotalYield(YieldTypes.YIELD_COMMERCE)}}
	wanted = args["set"]
	if isinstance(wanted, (str, unicode)):
		wanted = [wanted]
	for szCivic in wanted:
		iCivic = saspilot._typedIndex(szCivic, "CIVIC_", gc.getNumCivicInfos(), gc.getCivicInfo)
		# <!-- custom: canAdopt (CvPlayer::canRevolution) only checks that a revolution is possible and changes something, not that each civic is available: the first test adopted Slavery on turn 0, without its tech (2026-11-13).
		# The civics screen never offers such a civic, so check it here. (Claude code Fable 5.2) -->
		if not player.canDoCivics(iCivic):
			raise ValueError("player %d cannot adopt %s; 'civics' lists the available ones" % (player.getID(), szCivic))
		civics[gc.getCivicInfo(iCivic).getCivicOptionType()] = iCivic
	if not player.canAdopt(civics):
		# <!-- custom: After enemy spies imposed Despotism at turn 113 of the fog-on playthrough (2026-11-13), restoring Hereditary Rule was refused with no reason; the revolution timer was at 4.
		# Say so. (Claude code Opus 5.5) -->
		raise ValueError("player %d cannot start a revolution to %s now (revolution timer %d, anarchy turns %d)" % (player.getID(), ", ".join(wanted), player.getRevolutionTimer(), player.getAnarchyTurns()))
	iAnarchy = player.getCivicAnarchyLength(civics)
	# <!-- custom: At turn 26 of the 2026-11-19 validation run Slavery was adopted at once for 2 turns of anarchy, which stopped production as well as research (the Worker sat at 56 of 60), while size-2 Dublin had nothing to whip yet; the user asked why so soon. (Claude code Opus 5.5) -->
	if iAnarchy > 0 and not args.get("confirm"):
		raise ValueError("this revolution costs %d turn(s) of anarchy, in which cities produce nothing and research stops: switch when the civic pays at once (a whip ready, a big upkeep saving) and bundle changes into one anarchy; confirm=1 adopts" % iAnarchy)
	# <!-- custom: Applied directly rather than with CyMessageControl().sendUpdateCivics, which the civics screen uses: the net message is handled after the reply is written, so the first test's reply still showed the old civics.
	# Both end in CvPlayer::revolution; a network game would need the message. (Claude code Fable 5.2) -->
	# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._network():
		saspilot._requireActivePlayer(player.getID(), "player %d's civics" % player.getID())
		CyMessageControl().sendUpdateCivics(civics)
		return saspilot._sent("updateCivics", {"civics": [gc.getCivicInfo(iCivic).getType() for iCivic in civics], "anarchyLength": iAnarchy})
	player.revolution(civics, False)
	return {"civics": [gc.getCivicInfo(player.getCivics(i)).getType() for i in range(gc.getNumCivicOptionInfos())], "anarchyLength": iAnarchy}


_HELP["corporations"] = (
	"The Policy Advisor's Corporations tab: per corporation, when it was founded (turn, or null), the unit that founds it, the resources it consumes and produces, and what each resource it consumes yields in a city, scaled to the map size as the tab shows it (yieldsPerResource and commercesPerResource, in hundredths as the tab's rows store them: 50 is +0.5).",
	"Then per city of the player, whether it is the capital, the headquarters it holds, the corporations in it with whether each is active and the yields and commerces each gives that city now and its gold maintenance per turn in hundredths as its hover shows it (maintenanceX100, 0 while inactive), and the city's total, the sum of those.",
	"args: player.",
)


def cmd_corporations(args):
	# <!-- custom: The 2026-11-22 tab audit left policy/CORPORATIONS with no command ('world' lists corporations, not this tab's per-city detail); Codex suggested it next on 2026-11-28, for spread decisions.
	# The inputs and per-resource outputs come from the tab's own helpers on a copy of the screen, so their world-size scaling (KI#231) is the tab's; the per-city numbers are the city's own per-corporation getters, as the tab's text comes from CyGameTextMgr. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	import copy
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "corporations in cities")
	view = copy.copy(CvScreensInterface.policyAdvisorScreen)
	# <!-- custom: The screen reads this define when it first draws the tab, so it was None in a session where the tab had not been opened, and the first run raised "range() integer end argument expected, got NoneType"; read here through SASCurrentDefines, the shared cache CI asks for, on the copy only. (Claude code Opus 5.5) -->
	if view.NUM_CORPORATION_PREREQ_BONUSES is None:
		view.NUM_CORPORATION_PREREQ_BONUSES = SASCurrentDefines.getInt("NUM_CORPORATION_PREREQ_BONUSES")
	iWorldPercent = gc.getWorldInfo(gc.getMap().getWorldSize()).getCorporationMaintenancePercent()
	game = gc.getGame()
	corporations = []
	for iCorp in range(gc.getNumCorporationInfos()):
		info = gc.getCorporationInfo(iCorp)
		iTurn = game.getCorporationGameTurnFounded(iCorp)
		szBuiltBy = None
		for iBuilding in range(gc.getNumBuildingInfos()):
			if gc.getBuildingInfo(iBuilding).getFoundsCorporation() == iCorp:
				for iUnit in range(gc.getNumUnitInfos()):
					if gc.getUnitInfo(iUnit).getBuildings(iBuilding) or gc.getUnitInfo(iUnit).getForceBuildings(iBuilding):
						szBuiltBy = gc.getUnitInfo(iUnit).getType()
						break
				break
		yields = {}
		for iYield in range(YieldTypes.NUM_YIELD_TYPES):
			iValue = view.getScaledCorporationGeneratedValue(info.getYieldProduced(iYield), iWorldPercent)
			if iValue:
				yields[saspilot._enumName(YieldTypes, iYield)] = iValue
		commerces = {}
		for iCommerce in range(CommerceTypes.NUM_COMMERCE_TYPES):
			iValue = view.getScaledCorporationGeneratedValue(info.getCommerceProduced(iCommerce), iWorldPercent)
			if iValue:
				commerces[saspilot._enumName(CommerceTypes, iCommerce)] = iValue
		# <!-- custom: Turn 0 is founded too: 'iTurn >= 0 and iTurn or None' gave None for it, as 0 is false (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		iFoundedTurn = None
		if iTurn >= 0:
			iFoundedTurn = iTurn
		corporations.append({"type": info.getType(), "foundedTurn": iFoundedTurn, "builtBy": szBuiltBy, "consumes": [gc.getBonusInfo(eBonus).getType() for eBonus in view.getCorporationConsumedBonuses(info)], "produces": saspilot._typeOrNone(gc.getBonusInfo, info.getBonusProduced()), "yieldsPerResource": yields, "commercesPerResource": commerces})
	cities = []
	for city in saspilot._cities(player):
		# <!-- custom: The tab shows each corporation's gold maintenance in the city (Aachen -21), the figure CvGameTextMgr::setCorporationHelpCity computes per corporation with the city's maintenance modifier and K-Mod's inflation.
		# This had estimated it from the city's total, which truncates once where the hover truncates per corporation (50 + 50 where the estimate gave 101, Codex's review); since 2026-11-29 each corporation's is the hover's own (CyCity.calculateShownCorporationMaintenanceTimes100), and maintenanceX100 their sum. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if not hasattr(city, "calculateShownCorporationMaintenanceTimes100"):
			raise ValueError("this DLL predates CyCity.calculateShownCorporationMaintenanceTimes100; build or install a current one")
		iMaintenance = 0
		inCity = []
		for iCorp in range(gc.getNumCorporationInfos()):
			if not city.isHasCorporation(iCorp):
				continue
			yields = {}
			for iYield in range(YieldTypes.NUM_YIELD_TYPES):
				iValue = city.getCorporationYieldByCorporation(iYield, iCorp)
				if iValue:
					yields[saspilot._enumName(YieldTypes, iYield)] = iValue
			commerces = {}
			for iCommerce in range(CommerceTypes.NUM_COMMERCE_TYPES):
				iValue = city.getCorporationCommerceByCorporation(iCommerce, iCorp)
				if iValue:
					commerces[saspilot._enumName(CommerceTypes, iCommerce)] = iValue
			# <!-- custom: Each corporation's maintenance as its hover shows it, from CvCity::calculateShownCorporationMaintenanceTimes100, which the hover calls too (2026-11-29); 0 while inactive, as the hover adds it only then. (Claude code Opus 5.5) -->
			iCorpMaintenance = 0
			if city.isActiveCorporation(iCorp):
				iCorpMaintenance = city.calculateShownCorporationMaintenanceTimes100(iCorp)
			iMaintenance += iCorpMaintenance
			inCity.append({"type": gc.getCorporationInfo(iCorp).getType(), "active": bool(city.isActiveCorporation(iCorp)), "yields": yields, "commerces": commerces, "maintenanceX100": iCorpMaintenance})
		headquarters = [gc.getCorporationInfo(iCorp).getType() for iCorp in range(gc.getNumCorporationInfos()) if city.isHeadquartersByType(iCorp)]
		cities.append({"city": city.getName(), "cityId": city.getID(), "capital": bool(city.isCapital()), "headquarters": headquarters, "corporations": inCity, "maintenanceX100": iMaintenance})
	return {"player": player.getID(), "corporations": corporations, "cities": cities}


_HELP["religion"] = (
	"Without args: the state religion and the religions the player can convert to now, each candidate with our cities that have it (where the state religion's happiness, happinessFromCivics, applies), our holy city of it, and the met civs whose state religion it is (sharedWith, who like us for it) or who follow another (otherFaithOf, who dislike a different one), each with its power against ours and its closest city's distance: happiness against diplomacy, where a near or strong neighbour weighs most.",
	"With convert: convert to it (NO_RELIGION: none).",
	"args: convert (RELIGION_ type), player.",
)


def cmd_religion(args):
	player = saspilot._player(args)
	if args.get("convert") is not None:
		iReligion = -1
		if args["convert"] != "NO_RELIGION":
			iReligion = saspilot._typedIndex(args["convert"], "RELIGION_", gc.getNumReligionInfos(), gc.getReligionInfo)
		if not player.canConvert(iReligion):
			raise ValueError("player %d cannot convert to %s now" % (player.getID(), args["convert"]))
		# <!-- custom: Applied directly, as in 'civics', so the reply shows the result. (Claude code Fable 5.2) -->
		# <!-- custom: In a network game, sent as the window sends it, so every client applies it (see SASPilotCore._checkNetwork); the reply says what was sent. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if saspilot._network():
			saspilot._requireActivePlayer(player.getID(), "player %d's religion" % player.getID())
			CyMessageControl().sendConvert(iReligion)
			return saspilot._sent("convert", {"religion": args["convert"]})
		player.convert(iReligion)
	# <!-- custom: At turn 56 of the 2026-11-19 validation run Hinduism was founded in Cork while Paganism had spread there too; Paganism was chosen for Cyrus, its follower and the neighbour with 3 times our power, who went to Pleased (+4, "brothers and sisters of the faith"), while Hinduism would have given the same +1 happiness in Cork alone.
	# That trade-off was worked out by hand, so each candidate now gives: our cities that have it (where a state religion's happiness applies), our holy city of it, and the met civs whose state religion it is or is not, as a player reads them on the scoreboard. (Claude code Opus 5.5) -->
	cities = saspilot._cities(player)
	met = [gc.getPlayer(i) for i in range(gc.getMAX_CIV_PLAYERS()) if i != player.getID() and gc.getPlayer(i).isAlive() and not gc.getPlayer(i).isBarbarian() and gc.getTeam(player.getTeam()).isHasMet(gc.getPlayer(i).getTeam())]
	# <!-- custom: The user, same game: align with a neighbour's faith, a strong one especially, though even a weaker one may attack; so each civ comes with its power against ours and its closest city's distance, from 'relations', which applies the scoreboard's visibility. (Claude code Opus 5.5) -->
	known = {}
	for row in saspilot._command("relations")({"player": player.getID(), "fog": args.get("fog")})["players"]:
		known[row["name"]] = {"name": row["name"], "powerRatioPerMille": row.get("powerRatioPerMille"), "closestCityDistance": row.get("closestCityDistance")}
	candidates = []
	for i in range(gc.getNumReligionInfos()):
		if not player.canConvert(i) and player.getStateReligion() != i:
			continue
		candidates.append({"religion": gc.getReligionInfo(i).getType(), "inOurCities": [city.getName() for city in cities if city.isHasReligion(i)], "ourHolyCity": [city.getName() for city in cities if city.isHolyCityByType(i)], "sharedWith": [known.get(other.getName(), other.getName()) for other in met if other.getStateReligion() == i], "otherFaithOf": [known.get(other.getName(), other.getName()) for other in met if other.getStateReligion() >= 0 and other.getStateReligion() != i]})
	return {"stateReligion": saspilot._typeOrNone(gc.getReligionInfo, player.getStateReligion()), "canConvertTo": [gc.getReligionInfo(i).getType() for i in range(gc.getNumReligionInfos()) if player.canConvert(i)], "anarchyLength": player.getReligionAnarchyLength(), "happinessFromCivics": player.getStateReligionHappiness(), "candidates": candidates}
