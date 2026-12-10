# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotTurnFlow: a turn as a player goes through it: what must be decided before it ends ('todo'), what is worth pointing out ('reminders'), the game's messages ('messages'), the popups that wait for an answer ('popups', 'answer', 'closepopups'), and the turn itself ('turn', 'endturn').
# Split from SASPilotCore.py on 2026-11-28, as the user and Codex (GPT-6.2-Sol) grouped it: todo, reminders and messages tell the agent what to look at, while SASPilotNews.py stays on what changed between replies.
# Helpers other files share, such as the popup and diplomacy state, stay in SASPilotCore.py and are reached as saspilot; SASPilotCore.py loads this file from beside itself, again whenever it changes, and adds its commands and help. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *
# <!-- custom: CvScreenEnums and CvScreensInterface reach the screens 'todo' and the popups read; getInfoTypeOrFail looks up required types.
# All stay imported in SASPilotCore.py too, whose other commands use them. (Claude code Opus 5.5) -->
import CvScreenEnums
import CvScreensInterface
from SASUtils import getInfoTypeOrFail
# <!-- custom: SASCurrentDefines reads NUM_CORPORATION_PREREQ_BONUSES for spareBonuses's corporation inputs. (Claude code Opus 5.5) -->
import SASCurrentDefines

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


_HELP["messages"] = (
	"The messages the game showed the player at the top of the screen and still lists, such as combat results, oldest first: turn, text, x, y, from (player or -1), messageType.",
	"args: since (game turn, default the previous turn), player.",
)


def cmd_messages(args):
	iSince = args.get("since")
	if iSince is None:
		iSince = gc.getGame().getGameTurn() - 1
	text = saspilot._saspilotGame("getSASPilotMessagesJson").getSASPilotMessagesJson(saspilot._playerId(args), int(iSince))
	# <!-- custom: sas-ci-string-compare-exemption: The DLL bridge returns the JSON null sentinel as text. (GPT-6.2-Sol) -->
	if text == "null":
		raise ValueError("no player %s" % args.get("player"))
	# <!-- custom: The texts carry font and color tags and icon characters, as the first test showed ("<font=3>You have captured Beshbalik!!!</font>"); the list is short, so it is read back and cleaned here rather than in the DLL. (Claude code Fable 5.2) -->
	messages = saspilot.fromJson(text)
	# <!-- custom: AdvCiv separates each turn's messages with an "----- Older messages:" line of MESSAGE_TYPE_EOT (advc.106b, CvPlayer.cpp), which came back as a message every turn of the fog-on playthrough (2026-11-13); leave it out, and give the type by name. (Claude code Opus 5.5) -->
	result = []
	for message in messages:
		szType = _MESSAGE_TYPE_NAMES[message["messageType"]]
		if szType == "MESSAGE_TYPE_EOT":
			continue
		message["messageType"] = szType
		message["text"] = saspilot._plainText(message["text"])
		result.append(message)
	return result


# <!-- custom: InterfaceMessageTypes in CvEnums.h order; Python's enum lacks AdvCiv's last two (advc.106b), so the names are listed here. (Claude code Opus 5.5) -->
_MESSAGE_TYPE_NAMES = ("MESSAGE_TYPE_INFO", "MESSAGE_TYPE_DISPLAY_ONLY", "MESSAGE_TYPE_MAJOR_EVENT", "MESSAGE_TYPE_MINOR_EVENT", "MESSAGE_TYPE_CHAT", "MESSAGE_TYPE_COMBAT_MESSAGE", "MESSAGE_TYPE_QUEST", "MESSAGE_TYPE_MAJOR_EVENT_LOG_ONLY", "MESSAGE_TYPE_EOT")


_HELP["todo"] = (
	"What waits for the player's orders: cities with an empty build queue, missing research, and units ready to move with no mission.",
	"args: player.",
)


def cmd_todo(args):
	# <!-- custom: The game's choose-production and choose-tech popups only show in the window and do not stop 'endturn': 22 turns ended with an empty queue and no research (2026-11-13), so SASPilot has to ask what is idle. (Claude code Fable 5.2) -->
	player = saspilot._player(args)
	# <!-- custom: The game turn too: a turn loop of the islands replay (2026-11-15) asked it with a 'py' call after each endturn; the year with it, as autosaves are named by year (AutoSave_BC-2120 was turn 68). (Claude code Opus 5.5) -->
	result = {"turn": gc.getGame().getGameTurn(), "year": gc.getGame().getGameTurnYear(), "turnActive": player.isTurnActive()}
	result["idleCities"] = [saspilot._cityBrief(city) for city in saspilot._cities(player) if city.getOrderQueueLength() == 0]
	result["needsResearch"] = (player.getCurrentResearch() < 0)
	# <!-- custom: The game's end, as 'ping' gives it; its popup (BUTTONPOPUP_EXTENDED_GAME) then asks whether to play on. (Claude code Opus 5.5) -->
	if gc.getGame().getWinner() >= 0:
		result["winner"] = {"name": gc.getTeam(gc.getGame().getWinner()).getName(), "victory": saspilot._typeOrNone(gc.getVictoryInfo, gc.getGame().getVictory()), "us": gc.getGame().getWinner() == player.getTeam()}
	# <!-- custom: An automated group, such as a scout on Explore, was listed as idle every turn of the fog-on playthrough (2026-11-13), while the window does not ask for its orders; leave such groups out. (Claude code Opus 5.5) -->
	result["idleUnits"] = [saspilot._unitBrief(unit) for unit in saspilot._units(player) if unit.getGroup().readyToMove(False) and unit.getGroup().getLengthMissionQueue() == 0 and not unit.getGroup().isAutomated()]
	# <!-- custom: Choices the game asked for and SASPilot holds, such as keeping or razing a captured city; production and tech popups are left out, as the two entries above cover them. (Claude code Fable 5.2) -->
	if player.getID() == gc.getGame().getActivePlayer() and hasattr(gc.getGame(), "getSASPilotPathJson"):
		result["heldPopups"] = [{"id": popup["id"], "type": popup["type"], "data1": popup["data1"], "buttons": [item["name"] for item in popup["buttons"]], "about": popup.get("about")} for popup in saspilot._popups() if popup["state"] == "HELD" and not (popup["type"] == "BUTTONPOPUP_CHOOSEPRODUCTION" or (popup["type"] == "BUTTONPOPUP_CHOOSETECH" and popup["data1"] <= 0)) and not _isNotice(popup)]
	# <!-- custom: An open diplomacy screen waits for a reply as a popup does; see 'diplo'. (Claude code Opus 5.5) -->
	if player.getID() == gc.getGame().getActivePlayer():
		state = saspilot._diploState()
		if state["open"]:
			result["diplomacy"] = {"screen": saspilot._diploToken(state), "who": state["who"], "whoName": gc.getPlayer(state["who"]).getName(), "aiComment": saspilot._typeOrNone(gc.getDiplomacyInfo, state["aiComment"]), "replies": [gc.getDiplomacyInfo(response["comment"]).getType() for response in state["responses"]]}
		# <!-- custom: A tech bought from Pacal at turn 148 (2026-11-13) put its splash on display at once, and 'todo' reported nothing while the window waited on Continue; only 'turn' closes such screens, as notices.
		# Listed here unclosed, so a check of 'todo' alone sees the window is blocked. (Claude code Opus 5.5) -->
		screens = _closeInfoScreens(False)
		if screens:
			result["infoScreens"] = screens
		# <!-- custom: A spy's Investigate City at Oporto (turn 284, 2026-11-14) opened that city's screen, which stayed over the map beside a diplomacy screen until the user pointed it out; nothing in 'todo' said so.
		# It blocks nothing, so it is reported, not waited on; CyInterface().clearSelectedCities() or Esc closes it. (Claude code Opus 5.5) -->
		if CyInterface().isCityScreenUp():
			city = CyInterface().getHeadSelectedCity()
			result["cityScreen"] = (city and [city.getName()] or [True])[0]
		# <!-- custom: Advisors and other Python screens left open, such as the Foreign Advisor a numeric control test opened (2026-11-14); reported like the city screen, as they block nothing but cover the map. (Claude code Opus 5.5) -->
		others = [szName for szName in saspilot._openScreens() if szName != "cityScreen"]
		if others:
			result["openScreens"] = others
	# <!-- custom: A free-tech chooser already on display, as after loading a save before SASPilot held popups again, is not in heldPopups, so 'endturn --turns' did not stop for it (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	# <!-- custom: Only while the game still counts a free tech as owed: after 'freetech' took one through a displayed chooser, the chooser stayed on screen, and listing it kept 'todo' waiting for good (2026-11-13). (Claude code Opus 5.5) -->
	if player.getID() == gc.getGame().getActivePlayer() and hasattr(gc.getGame(), "getSASPilotPathJson"):
		displayed = [popup for popup in saspilot._popups() if popup["state"] == "DISPLAYED" and popup["type"] == "BUTTONPOPUP_CHOOSETECH" and popup["data1"] > 0]
		if displayed and saspilot._saspilotGame("isSASPilotChoosingFreeTech").isSASPilotChoosingFreeTech():
			result["freeTechOwed"] = displayed[0]["data1"]
	# <!-- custom: One flag for a turn loop: at turn 65 of the islands replay (2026-11-15) Pericles opened first contact, and a loop that stopped only for idle cities, units, popups and research ended the turn against the open diplomacy screen six times.
	# True while anything here waits on the player. (Claude code Opus 5.5) -->
	# <!-- custom: A launched spaceship of a team we have met, which ends the game on arrival; listed each turn as it waits on no order but on a decision (see _launchedSpaceships). (Claude code Opus 5.5) -->
	launched = saspilot._launchedSpaceships(args, player.getTeam())
	if launched:
		result["spaceshipsLaunched"] = launched
	result["blocking"] = bool(result["idleCities"] or result["idleUnits"] or result["needsResearch"] or result.get("heldPopups") or result.get("diplomacy") or result.get("freeTechOwed"))
	return result


def _remindResearch(player, args):
	if player.getCurrentResearch() < 0:
		return [{"text": "no research chosen"}]
	# <!-- custom: The user's rule at turn 74 of the islands replay (2026-11-15): being ahead lets a player sell each new tech to several rivals, while researching what everyone sells wastes the turns.
	# So current research that a met rival would trade us now is pointed out, with what no met rival has, to research and sell instead (from 'techs'). (Claude code Opus 5.5) -->
	market = _techMarket(player, args)
	iTech = player.getCurrentResearch()
	szTech = gc.getTechInfo(iTech).getType()
	sellers = []
	for entry in market["wanted"]:
		if entry["tech"] == szTech:
			sellers = [holder["name"] for holder in entry["holders"] if holder["canTrade"] and holder["denial"] is None]
	nobody = [entry["tech"] for entry in market["nobodyHas"] if entry["xmlTradeable"]]
	if sellers:
		return [{"text": "%s, our research, is for sale from %s: buy it, and research what no met rival has instead (%s)" % (szTech, ", ".join(sellers), ", ".join(nobody) or "none tradeable"), "tech": szTech, "sellers": sellers, "nobodyHas": nobody}]
	# <!-- custom: Research with no case at all: no resource of ours to improve, no met civ to sell it to, no need it meets (happiness, health, a stronger unit); the 2026-11-19 validation run researched Calendar that way.
	# Its leadsTo is given, as a tech can still be a step toward one with a case. (Claude code Opus 5.5) -->
	case = {"tech": szTech}
	saspilot._addTechCases(player, args, [case])
	uses = []
	for resource in saspilot._command("resources")(args)["resources"]:
		for build in resource["builds"]:
			if build["tech"] == szTech and not build["haveTech"]:
				uses.append(resource["bonus"])
	if uses or case["sellTo"] > 0 or case["meetsNeeds"]:
		return []
	return [{"text": "%s, our research, improves no resource we see, no met civ would buy it and it meets no current need; it leads to %s: check it fits the plan, or research a tech with a case ('research' lists each one's)" % (szTech, ", ".join(case["leadsTo"]) or "nothing"), "tech": szTech, "leadsTo": case["leadsTo"], "unlocks": case["unlocks"]}]


def _remindCities(player, args):
	result = []
	# <!-- custom: Units the current research makes obsolete: in SAS, Animal Husbandry obsoletes the Warrior, and at turn 18 of the 2026-11-19 validation run Dublin's queued Warrior and its 12 hammers vanished without a message when it landed. (Claude code Opus 5.5) -->
	eResearch = player.getCurrentResearch()
	if eResearch >= 0:
		for lost in saspilot._obsoletedInQueues(player, eResearch):
			result.append({"text": "researching %s makes a unit obsolete: %s; finish it first or build something else" % (gc.getTechInfo(eResearch).getType(), saspilot._obsoletedText(lost)), "city": lost["city"], "unit": lost["unit"], "queued": lost["queued"], "storedHammers": lost["storedHammers"]})
	# <!-- custom: And a tech a met leader would trade us now, as a trade brings it at once: see _obsoletedInQueues.
	# Under the same fog rules as 'techs', whose market this reads. (Claude code Opus 5.5) -->
	for entry in _techMarket(player, args)["wanted"]:
		sellers = [holder["name"] for holder in entry["holders"] if holder["canTrade"] and holder.get("denial") is None and holder.get("willTalk", True)]
		iTech = getInfoTypeOrFail(entry["tech"])
		if not sellers or iTech == eResearch:
			continue
		for lost in saspilot._obsoletedInQueues(player, iTech):
			result.append({"text": "%s, which %s would trade us, makes a unit obsolete: %s; finish it first or build something else before that trade" % (entry["tech"], ", ".join(sellers), saspilot._obsoletedText(lost)), "city": lost["city"], "unit": lost["unit"], "queued": lost["queued"], "storedHammers": lost["storedHammers"], "tech": entry["tech"]})
	(city, iterator) = player.firstCity(False)
	while city:
		name = city.getName()
		if city.getOrderQueueLength() == 0:
			result.append({"text": "%s builds nothing" % name, "city": city.getID()})
		if city.foodDifference(True) < 0:
			result.append({"text": "%s starves: food %d a turn" % (name, city.foodDifference(True)), "city": city.getID()})
		if city.angryPopulation(0) > 0:
			result.append({"text": "%s has %d angry citizens" % (name, city.angryPopulation(0)), "city": city.getID()})
		# <!-- custom: A Settler or Worker turns the food surplus into production and stops growth, so a nearly full food bar waits; at turn 34 of the Continents replay (2026-11-19) Dublin started its Settler at 23 of 24 food, and the user noticed it could have grown first.
		# Named when the bar would fill within FOOD_PRODUCTION_GROW_TURNS turns with the surplus it has: building something else that long lets the city grow first. (Claude code Opus 5.5) -->
		if city.isFoodProduction():
			iSurplus = city.getYieldRate(YieldTypes.YIELD_FOOD) - city.foodConsumption(False, 0)
			iMissing = city.growthThreshold() - city.getFood()
			if iSurplus > 0 and iMissing > 0:
				iTurns = (iMissing + iSurplus - 1) / iSurplus
				if iTurns <= saspilot._heuristics().FOOD_PRODUCTION_GROW_TURNS:
					szItem = city.getOrderQueueLength() > 0 and str(saspilot._orderData(city.getOrderFromQueue(0))) or "its build"
					result.append({"text": "%s is %d food from size %d, but %s takes the food as production and stops growth: build something else %d turn(s) first to grow" % (name, iMissing, city.getPopulation() + 1, szItem, iTurns), "city": city.getID(), "growsInIfNotFoodProduction": iTurns})
			# <!-- custom: The check above looks only at a nearly full food bar, so it stayed silent at turn 50 of the Darius redo, when Pasargadae, pop 1 with 3 happy faces to spare, began a 60-production Worker at 1 hammer a turn and then sat at 20 of 22 food for 6 turns (the user, 2026-12-05).
			# Named too when such a build holds growth longer than FOOD_PRODUCTION_STALL_TURNS while the city has both happiness and health to spare: at either cap a new citizen would be unhappy or cost a food, so the build costs no useful growth, the time to build it, as Pasargadae at pop 2 with health 0 at turn 52 (the user); otherwise grow on a build that eats no food and finish this one with a chop or a whip. (Claude code Opus 5.5) -->
			if city.isFoodProduction() and city.getOrderQueueLength() > 0:
				iHappySpare = city.happyLevel() - city.unhappyLevel(0)
				iHealthSpare = city.goodHealth() - city.badHealth(False)
				iBuildTurns = city.getProductionTurnsLeft()
				if iHappySpare > 0 and iHealthSpare > 0 and iBuildTurns > saspilot._heuristics().FOOD_PRODUCTION_STALL_TURNS:
					szItem = str(saspilot._orderData(city.getOrderFromQueue(0)))
					result.append({"text": "%s builds %s, which takes its food as production for %d turn(s) while it has %d happy face(s) and %d health to spare, so it does not grow that long: grow on a build that eats no food and finish this one with a chop or a whip, or build it once the city is at its happiness or health cap" % (name, szItem, iBuildTurns, iHappySpare, iHealthSpare), "city": city.getID(), "buildTurns": iBuildTurns, "happyMargin": iHappySpare, "healthMargin": iHealthSpare})
		# <!-- custom: The user's idea while reading the domestic overview at turn 71 of the islands replay (2026-11-15): what the overview implies but does not say, a city about to grow past its happy or healthy limit.
		# Utrecht had one happy face to spare and grew in 7 turns.
		# Within 5 turns of growing, with no face to spare: the new citizen would be unhappy (works nothing) or unhealthy (costs a food each turn).
		# The city screen then shows why, and a happiness resource, a whip or a specialist are the usual answers. (Claude code Opus 5.5) -->
		iGrow = city.getFoodTurnsLeft()
		if city.foodDifference(True) > 0 and iGrow <= 5:
			iHappy = city.happyLevel() - city.unhappyLevel(0)
			iHealth = city.goodHealth() - city.badHealth(False)
			if iHappy <= 0:
				result.append({"text": "%s grows in %d turn(s) with no happy face to spare: the new citizen would be unhappy" % (name, iGrow), "city": city.getID(), "growsIn": iGrow, "happyMargin": iHappy, "limit": "happiness"})
			if iHealth <= 0:
				result.append({"text": "%s grows in %d turn(s) with no health to spare: the new citizen would cost a food each turn" % (name, iGrow), "city": city.getID(), "growsIn": iGrow, "healthMargin": iHealth, "limit": "health"})
		# <!-- custom: The other side of the stall check above (the user, turn 52 of the Darius redo): a city at its happiness or health cap grows only into a citizen who is unhappy or costs a food, so its surplus is better spent as production on a Worker or Settler, which costs it no useful growth there; Pasargadae at pop 2 with health 0 was such a city.
		# Named whatever the turns to grow, as the surplus fills the bar either way; only for a city with a food surplus that can train a unit built from food. (Claude code Opus 5.5) -->
		if not city.isFoodProduction() and city.foodDifference(True) > 0:
			iCapHappy = city.happyLevel() - city.unhappyLevel(0)
			iCapHealth = city.goodHealth() - city.badHealth(False)
			if iCapHappy <= 0 or iCapHealth <= 0:
				foodUnits = [gc.getUnitInfo(i).getType() for i in range(gc.getNumUnitInfos()) if gc.getUnitInfo(i).isFoodProduction() and city.canTrain(i, False, False)]
				if foodUnits:
					szCap = iCapHappy <= 0 and "happiness" or "health"
					szCitizen = iCapHappy <= 0 and "is unhappy" or "costs a food each turn"
					result.append({"text": "%s is at its %s cap (happy %d, health %d) and grows only into a citizen who %s: %s now would turn its +%d food into production at no cost in useful growth" % (name, szCap, iCapHappy, iCapHealth, szCitizen, " or ".join(foodUnits), city.foodDifference(True)), "city": city.getID(), "happyMargin": iCapHappy, "healthMargin": iCapHealth, "foodUnits": foodUnits})
		(city, iterator) = player.nextCity(iterator, False)
	return result


def _remindWounded(player, args):
	# <!-- custom: The scout that fought on at 15 HP outside our borders and died at turn 35 of the turn-0 game (2026-11-14): a wounded unit away from home should heal first. (Claude code Opus 5.5) -->
	result = []
	for unit in saspilot._units(player):
		if unit.getDamage() * 100 >= saspilot._heuristics().WOUNDED_DAMAGE_PCT * unit.maxHitPoints() and unit.plot().getOwner() != player.getID() and unit.canFight():
			result.append({"text": "%s %d is at %d%% health outside our borders" % (gc.getUnitInfo(unit.getUnitType()).getType(), unit.getID(), 100 - unit.getDamage(), ), "unit": unit.getID(), "x": unit.getX(), "y": unit.getY()})
	return result


def _remindUnfinished(player, args):
	# <!-- custom: Builds a city has hammers in but is not making now, which the city keeps (CvCity's per-unit and per-building production): the user advised at turn 119 of the turn-0 game (2026-11-14) not to leave a nearly done build, as a Worker one turn from done, after switching the queue; Hastings had switched from an Axeman to a Worker.
	# Each with its stored hammers, its cost and the turns it would take now; not every one is worth finishing, which stays the agent's choice. (Claude code Opus 5.5) -->
	# <!-- custom: The text said only "has 10 of 60 hammers in UNIT_WORKER, 6 turns from done now", which read as the current build right after a Monument was put first in Lisbon (JOAO turn-114 save, 2026-11-22); it now says the build is set aside. (Claude code Opus 5.5) -->
	result = []
	for city in saspilot._cities(player):
		iCurrentUnit = -1
		iCurrentBuilding = -1
		if city.isProductionUnit():
			iCurrentUnit = city.getProductionUnit()
		elif city.isProductionBuilding():
			iCurrentBuilding = city.getProductionBuilding()
		for i in range(gc.getNumUnitInfos()):
			iStored = city.getUnitProduction(i)
			if iStored > 0 and i != iCurrentUnit and city.canTrain(i, False, False):
				# <!-- custom: A Worker or Settler is built from food as well as hammers (isFoodProduction), so "hammers" misnamed its stored amount; say "production" for those (the user, 2026-11-22). (Claude code Opus 5.5) -->
				szStored = gc.getUnitInfo(i).isFoodProduction() and "production (food and hammers)" or "hammers"
				result.append({"text": "%s has %d of %d %s in %s, set aside behind its current build, %d turns from done if made now" % (city.getName(), iStored, player.getUnitProductionNeeded(i), szStored, gc.getUnitInfo(i).getType(), city.getUnitProductionTurnsLeft(i, 0)), "city": city.getID(), "item": gc.getUnitInfo(i).getType()})
		for i in range(gc.getNumBuildingInfos()):
			iStored = city.getBuildingProduction(i)
			if iStored > 0 and i != iCurrentBuilding and city.canConstruct(i, False, False, False):
				result.append({"text": "%s has %d of %d hammers in %s, set aside behind its current build, %d turns from done if made now" % (city.getName(), iStored, player.getBuildingProductionNeeded(i), gc.getBuildingInfo(i).getType(), city.getBuildingProductionTurnsLeft(i, 0)), "city": city.getID(), "item": gc.getBuildingInfo(i).getType()})
	return result


def _remindLosses(player, args):
	# <!-- custom: Units lost since the previous turn, from the messages the player was shown: at turns 84-89 of the turn-0 game (2026-11-14) a barbarian Archer killed the two Workers chopping near Nottingham, and the agent, reading each turn's digest cut to its last lines, missed "your Worker was destroyed" until the units were found gone at turn 90.
	# Matched on the English texts of CvUnit's combat and capture messages, so another language would not match. (Claude code Opus 5.5) -->
	result = []
	if not hasattr(gc.getGame(), "getSASPilotMessagesJson"):
		return result
	for message in cmd_messages({"player": player.getID()}):
		szText = message["text"]
		if szText.find("your ") >= 0 and (szText.find(" was destroyed") >= 0 or szText.find(" was captured") >= 0 or szText.find("has been captured") >= 0):
			result.append({"text": "turn %d: %s" % (message["turn"], szText)})
	return result


def _remindScreens(player, args):
	result = []
	for szName in saspilot._openScreens():
		result.append({"text": "the %s screen is open in the window; 'closescreens' closes it" % szName, "screen": szName})
	# <!-- custom: Popups on display in the window, as against those SASPilot holds, which 'todo' lists.
	# Read through the DLL, so only with one that has it. (Claude code Opus 5.5) -->
	if not hasattr(gc.getGame(), "getSASPilotPathJson"):
		return result
	for popup in saspilot._popups():
		if popup["state"] == "DISPLAYED":
			result.append({"text": "a %s popup is on display in the window ('popups' lists it)" % popup["type"], "popup": popup["type"]})
	return result


def _remindGold(player, args):
	iRate = player.calculateGoldRate()
	if iRate < 0 and player.getGold() + 10 * iRate < 0:
		return [{"text": "gold runs out in about %d turns (%d, %d a turn)" % (player.getGold() / -iRate, player.getGold(), iRate)}]
	return []


# <!-- custom: The techs market that three reminders read, asked once per pass: it took about 15 ms each time with 43 leaders met.
# cmd_reminders empties it before each pass, as a turn or a trade changes it. (Claude code Opus 5.5) -->
_techMarketOfPass = {}
# <!-- custom: The entries of the last reminders pass with the turn since which each has been shown, per player, which the review reads. (Claude code Opus 5.5) -->
_longShown = {}
# <!-- custom: One Domestic Advisor read per reminders pass, with the request's player and fog, shared by spareBonuses and review: Codex's review found each read it again and spareBonuses dropped the fog argument. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
_domesticOfPass = {}


def _domesticCities(player, args):
	key = (player.getID(), args.get("fog"))
	if not _domesticOfPass.has_key(key):
		_domesticOfPass[key] = saspilot._command("domestic")({"player": player.getID(), "fog": args.get("fog")})["cities"]
	return _domesticOfPass[key]


def _techMarket(player, args):
	key = (player.getID(), args.get("fog"))
	if not _techMarketOfPass.has_key(key):
		_techMarketOfPass[key] = saspilot._command("techs")({"player": player.getID(), "fog": args.get("fog")})
	return _techMarketOfPass[key]


def _remindTrades(player, args):
	# <!-- custom: Seafaring, 2 turns of research that no neighbour had, bought Construction and Metal Casting at turn 59 of the turn-0 game (2026-11-14); a tech we could give is worth a look each turn.
	# Taken from 'techs', which applies the fog rules. (Claude code Opus 5.5) -->
	result = []
	market = _techMarket(player, args)
	# <!-- custom: Which of those another met civ also knows, the user's point at turn 41 of the 2026-11-19 validation run: that civ can sell it to the buyer first, so holding it gains nothing and a sale now is the chance; a unique one keeps its value. (Claude code Opus 5.5) -->
	team = gc.getTeam(player.getTeam())
	for entry in market["weCouldGive"]:
		if entry["techs"]:
			buyer = gc.getPlayer(entry["player"]).getTeam()
			contested = []
			for szTech in entry["techs"]:
				iTech = getInfoTypeOrFail(szTech)
				# <!-- custom: The holder must be able to trade techs with the buyer, which needs the tech-trading tech on either side (CvPlayer::canTradeItem): at turn 57 of the 2026-11-19 validation run Sitting Bull knew Calendar, but neither he nor Cyrus had Writing, so he could not sell it to Cyrus, while the reminder said he could and suggested giving our one trade good away. (Claude code Opus 5.5) -->
				for iTeam in range(gc.getMAX_CIV_TEAMS()):
					if iTeam not in (player.getTeam(), buyer) and gc.getTeam(iTeam).isAlive() and team.isHasMet(iTeam) and gc.getTeam(iTeam).isHasTech(iTech) and (gc.getTeam(iTeam).isTechTrading() or gc.getTeam(buyer).isTechTrading()) and gc.getTechInfo(iTech).isTrade():
						contested.append(szTech)
						break
			szText = "%s could be offered %s" % (entry["name"], ", ".join(entry["techs"]))
			# <!-- custom: "Sell it now" misled at turn 44 of the same run: Cyrus had no tech we lacked and gold trading needs Currency, so he could pay nothing; then a gift only buys goodwill, which costs nothing when another civ would hand it over anyway. (Claude code Opus 5.5) -->
			bCanPay = len([1 for wanted in market["wanted"] for holder in wanted["holders"] if holder["player"] == entry["player"] and holder["canTrade"] and holder["denial"] is None]) > 0
			if contested and bCanPay:
				szText += "; another met civ also knows %s and can sell it to them first: sell it now" % ", ".join(contested)
			elif contested:
				szText += "; they have nothing we lack to pay with now, and another met civ also knows %s: a gift costs nothing and earns goodwill, unless helping them hurts us" % ", ".join(contested)
			result.append({"text": szText, "player": entry["player"], "othersCanSell": contested})
	# <!-- custom: Resource trades decide more than open borders, the user's point at turn 51 of the 2026-11-19 validation run: sell spare copies for gold per turn, buy rarely (when short of a key one such as Iron).
	# Gold in deals needs a tech in SAS, so name it while it is missing. (Claude code Opus 5.5) -->
	spares = [gc.getBonusInfo(i).getType() for i in range(gc.getNumBonusInfos()) if player.getNumAvailableBonuses(i) >= 2]
	if spares:
		# <!-- custom: Either side's tech allows gold in a deal, as CvPlayer::canTradeItem checks isGoldTrading on either team; the user's question. (Claude code Opus 5.5) -->
		payers = [gc.getPlayer(i).getName() for i in range(gc.getMAX_CIV_PLAYERS()) if gc.getPlayer(i).isAlive() and gc.getPlayer(i).getTeam() != player.getTeam() and team.isHasMet(gc.getPlayer(i).getTeam()) and (team.isGoldTrading() or gc.getTeam(gc.getPlayer(i).getTeam()).isGoldTrading())]
		szText = "spare resource copies to sell for gold per turn: %s" % ", ".join(spares)
		if payers:
			szText += "; gold deals possible with %s" % ", ".join(payers)
		else:
			szText += "; no met civ can put gold in a deal yet: either side needs %s" % " or ".join([gc.getTechInfo(i).getType() for i in range(gc.getNumTechInfos()) if gc.getTechInfo(i).isGoldTrading()])
		result.append({"text": szText, "spares": spares, "goldDealsWith": payers})
	return result


def _remindRivalMoods(player, args):
	# <!-- custom: The user's point at turn 71 of the islands replay (2026-11-15): check Pericles every turn, as a Cautious leader who refused a tech may warm up, and offers come and go as a human checking the trade screen each turn sees.
	# Each met rival's attitude (and its Glance-tab value), the techs and resources it would trade us, and the resources we could offer it are kept in the session and compared with the previous call; a change comes back as a reminder, and the first call states each one.
	# Our offers include last copies, marked lastCopy with what they give: the user's point that a last spare copy is worth selling for gold or a tech when no city would drop below its limit.
	# Kept with string keys and lists, as the session state goes through JSON: the first version keyed by the player number and stored tuples, which came back as "8" and lists, so a change at turn 74 (Pericles now trading Polytheism) was never seen. (Claude code Opus 5.5) -->
	seen = saspilot._state.setdefault("rivalMoods", {})
	market = _techMarket(player, args)
	gives = {}
	# <!-- custom: How many met civs know each tech we lack, the user's point at turn 39 of the 2026-11-19 validation run: a tech everyone knows is cheap and soon offered by all, so paying a unique tech or gold for it is bad, while the one who has met the most civs can broker unique techs between them. (Claude code Opus 5.5) -->
	spread = {}
	for entry in market["wanted"]:
		spread[entry["tech"]] = len(entry["holders"])
		for holder in entry["holders"]:
			if holder["canTrade"] and holder["denial"] is None:
				gives.setdefault(holder["player"], []).append(entry["tech"])
	team = gc.getTeam(player.getTeam())
	result = []
	for iOther in range(gc.getMAX_CIV_PLAYERS()):
		other = gc.getPlayer(iOther)
		if iOther == player.getID() or not other.isAlive() or other.getTeam() == player.getTeam() or not team.isHasMet(other.getTeam()) or other.isHuman():
			continue
		szAttitude = saspilot._enumName(AttitudeTypes, other.AI_getAttitude(player.getID()))
		iValue = saspilot._attitudeCount(iOther, player.getID())
		techs = gives.get(iOther, [])
		techs.sort()
		theirItems = saspilot.fromJson(saspilot._tradeItemsJson(other, player.getID()))
		theirs = [item["what"] for item in theirItems if item["item"] == "TRADE_RESOURCES" and item.get("denial") is None]
		# <!-- custom: Open borders too, the user's point at the second contact (Pacal, turn 68 of the islands replay, 2026-11-15): check right away whether a newly met rival would sign, as it was the first thing traded with Pericles.
		# "signed", null when he would sign, or his DENIAL_ reason. (Claude code Opus 5.5) -->
		szBorders = "signed"
		if not team.isOpenBorders(other.getTeam()):
			szBorders = "not on the table"
			for item in theirItems:
				if item["item"] == "TRADE_OPEN_BORDERS":
					szBorders = item.get("denial") or "would sign"
		theirs.sort()
		ours = []
		for item in saspilot.fromJson(saspilot._tradeItemsJson(player, iOther)):
			if item["item"] != "TRADE_RESOURCES":
				continue
			ours.append(item["what"])
		ours.sort()
		now = [szAttitude, iValue, techs, theirs, ours, szBorders]
		szKey = str(iOther)
		before = seen.get(szKey)
		seen[szKey] = now
		if before == now:
			continue
		offers = []
		for szBonus in ours:
			iBonus = getInfoTypeOrFail(szBonus)
			info = gc.getBonusInfo(iBonus)
			offers.append({"bonus": szBonus, "lastCopy": player.getNumAvailableBonuses(iBonus) <= 1, "happiness": info.getHappiness(), "health": info.getHealth()})
		if before is None:
			szText = "%s is %s (%+d); open borders: %s; would trade techs %s and resources %s; we could offer %s" % (other.getName(), szAttitude[9:].lower(), iValue, szBorders, ", ".join(techs) or "none", ", ".join(theirs) or "none", ", ".join(ours) or "nothing")
		else:
			parts = []
			if before[0] != szAttitude or before[1] != iValue:
				parts.append("%s %+d is now %s %+d" % (before[0][9:].lower(), before[1], szAttitude[9:].lower(), iValue))
			for (szWhat, oldList, newList) in (("techs", before[2], techs), ("resources", before[3], theirs), ("our offers", before[4], ours)):
				added = [x for x in newList if x not in oldList]
				gone = [x for x in oldList if x not in newList]
				if added:
					parts.append("%s now: %s" % (szWhat, ", ".join(added)))
				if gone:
					parts.append("%s gone: %s" % (szWhat, ", ".join(gone)))
			if len(before) < 6 or before[5] != szBorders:
				parts.append("open borders: %s" % szBorders)
			szText = "%s: %s" % (other.getName(), "; ".join(parts))
		if techs:
			szText += " (met civs knowing each: %s; a widely known tech is cheap, so pay little for it; a tech we give stays ours and can be traded again to each civ, while gold and resources are spent once)" % ", ".join(["%s %d" % (t, spread.get(t, 0)) for t in techs])
		result.append({"text": szText, "player": iOther, "attitude": szAttitude, "attitudeValue": iValue, "openBorders": szBorders, "wouldTradeTechs": techs, "techKnownByMetCivs": dict([(t, spread.get(t, 0)) for t in techs]), "wouldTradeResources": theirs, "weCouldOffer": offers})
	return result


def _remindSleepingWorkers(player, args):
	# <!-- custom: The activity is the group's (CySelectionGroup.getActivityType), as CyUnit has no getter for it.
	# A sleeping unit is not idle, so 'todo' and the turn's waits never list it: three Workers the agent had put to sleep near York at turns 155 to 157 of the turn-0 game (2026-11-14) slept unnoticed while York kept a bare grass hill, a marsh and two forests, until the user pointed out that York was under-improved. (Claude code Opus 5.5) -->
	result = []
	(unit, it) = player.firstUnit(False)
	while unit:
		if unit.workRate(True) > 0 and unit.getGroup().getActivityType() == ActivityTypes.ACTIVITY_SLEEP:
			result.append({"text": "%s %d sleeps at %d,%d; 'workers' lists what its cities still need" % (unit.getUnitType() >= 0 and gc.getUnitInfo(unit.getUnitType()).getType() or "unit", unit.getID(), unit.getX(), unit.getY()), "unit": unit.getID()})
		(unit, it) = player.nextUnit(it, False)
	return result


def _bonusNeed(player, iBonus):
	# <!-- custom: What connecting this bonus would answer now, or None: its happiness or health where a city is within ROAD_NEED_MARGIN of the cap, or a unit or building that requires it (as AND or OR prerequisite) and we lack it. (Claude code Opus 5.5) -->
	if iBonus < 0 or player.getNumAvailableBonuses(iBonus) > 0:
		return None
	info = gc.getBonusInfo(iBonus)
	cities = saspilot._cities(player)
	needs = []
	if info.getHappiness() > 0 and [1 for city in cities if city.happyLevel() - city.unhappyLevel(0) <= saspilot._heuristics().ROAD_NEED_MARGIN]:
		needs.append("+%d happiness" % info.getHappiness())
	if info.getHealth() > 0 and [1 for city in cities if city.goodHealth() - city.badHealth(False) <= saspilot._heuristics().ROAD_NEED_MARGIN]:
		needs.append("+%d health" % info.getHealth())
	for i in range(gc.getNumUnitInfos()):
		unitInfo = gc.getUnitInfo(i)
		if unitInfo.getPrereqAndBonus() == iBonus or iBonus in [unitInfo.getPrereqOrBonuses(k) for k in range(gc.getNUM_UNIT_PREREQ_OR_BONUSES())]:
			if player.canResearch(unitInfo.getPrereqAndTech(), False) or gc.getTeam(player.getTeam()).isHasTech(unitInfo.getPrereqAndTech()):
				needs.append("%s needs it" % unitInfo.getType())
				break
	for i in range(gc.getNumBuildingInfos()):
		buildingInfo = gc.getBuildingInfo(i)
		if buildingInfo.getPrereqAndBonus() == iBonus and gc.getTeam(player.getTeam()).isHasTech(buildingInfo.getPrereqAndTech()):
			needs.append("%s needs it" % buildingInfo.getType())
			break
	return ", ".join(needs) or None


def _remindUnimproved(player, args):
	# <!-- custom: Resources inside our borders that supply nothing yet though we have the tech for a build that would connect them: at turn 156 of the turn-0 game (2026-11-14) the Clam at 22,31 sat in Coventry's borders, outside every city's radius, until the user pointed out that a Work Boat connects it for health all the same.
	# The same check catches an improvement pillaged by barbarians or rivals, as the plot then reads unconnected.
	# Taken from 'resources', which applies the fog rules. (Claude code Opus 5.5) -->
	# <!-- custom: Which of our workers already head for each plot (where its group's mission queue ends, lastMissionPlot): at turn 160 of the turn-0 game the agent queued a second Work Boat in Hastings for the Clam while the first was one plot away with that very order, and the user asked where the boat had come from. (Claude code Opus 5.5) -->
	onTheWay = {}
	(unit, it) = player.firstUnit(False)
	while unit:
		if unit.workRate(True) > 0 and unit.getGroup().getLengthMissionQueue() > 0:
			target = unit.getGroup().lastMissionPlot()
			if target and not target.isNone():
				onTheWay[(target.getX(), target.getY())] = unit.getID()
		(unit, it) = player.nextUnit(it, False)
	# <!-- custom: Units that can make each build and stand in a city's queue: in the scouting trial (2026-11-14) the Clam reminder came every turn from turn 4 while Constantinople's first build was the Work Boat for it, so an agent stopping on reminders stopped each turn for nothing it could act on. (Claude code Opus 5.5) -->
	queued = {}
	(city, it) = player.firstCity(False)
	while city:
		for i in range(city.getOrderQueueLength()):
			order = city.getOrderFromQueue(i)
			if order.eOrderType == OrderTypes.ORDER_TRAIN:
				queued.setdefault(order.iData1, city.getName())
		(city, it) = player.nextCity(it, False)
	result = []
	for entry in saspilot._command("resources")({"player": player.getID(), "fog": args.get("fog")})["resources"]:
		if entry["owner"] != player.getID() or entry.get("connected"):
			continue
		builds = [build["build"] for build in entry["builds"] if build["haveTech"]]
		# <!-- custom: At turn 66 of the 2026-11-19 validation run Dublin's Stone already had its quarry and the Pig its pasture, yet both read "BUILD_QUARRY would connect it": an improved resource still supplies nothing until a route links it to a city's trade network, and with no roads (The Wheel had just arrived) none was linked.
		# So an improved plot that is not connected now names the route instead, from the route builds the team can make. (Claude code Opus 5.5) -->
		plot = gc.getMap().plot(entry["x"], entry["y"])
		if plot.getImprovementType() >= 0:
			routes = [gc.getBuildInfo(i).getType() for i in range(gc.getNumBuildInfos()) if gc.getBuildInfo(i).getRoute() >= 0 and plot.canBuild(i, player.getID(), False)]
			builds = []
			# <!-- custom: The user, next turn: roading every resource is very inefficient; a worked tile gives its yields without a road, which adds only the resource's own effect, and our health had room to spare.
			# So the road is named only when that effect answers a need: happiness or health within ROAD_NEED_MARGIN of a city's cap, or a unit or building that requires the resource (read from the XML). (Claude code Opus 5.5) -->
			szNeed = _bonusNeed(player, plot.getBonusType(player.getTeam()))
			if routes and szNeed:
				szText = "%s at %d,%d has its %s but is not on a city's trade network, so its %s does not count: %s linking it to a city (or a river or coast the city shares) connects it" % (entry["bonus"], entry["x"], entry["y"], gc.getImprovementInfo(plot.getImprovementType()).getType(), szNeed, " or ".join(routes))
				result.append({"bonus": entry["bonus"], "x": entry["x"], "y": entry["y"], "improvement": gc.getImprovementInfo(plot.getImprovementType()).getType(), "needsRoute": routes, "text": szText})
		if builds:
			szText = "%s at %d,%d is in our borders but supplies nothing; %s would connect it" % (entry["bonus"], entry["x"], entry["y"], " or ".join(builds))
			row = {"bonus": entry["bonus"], "x": entry["x"], "y": entry["y"]}
			if onTheWay.has_key((entry["x"], entry["y"])):
				row["unitOnTheWay"] = onTheWay[(entry["x"], entry["y"])]
				szText = szText + " (unit %d is on its way)" % row["unitOnTheWay"]
			for iUnit, szCity in queued.items():
				for szBuild in builds:
					if gc.getUnitInfo(iUnit).getBuilds(getInfoTypeOrFail(szBuild)):
						row["inProduction"] = {"unit": gc.getUnitInfo(iUnit).getType(), "city": szCity}
				if row.has_key("inProduction"):
					szText = szText + " (%s is in %s's queue)" % (row["inProduction"]["unit"], row["inProduction"]["city"])
					break
			row["text"] = szText
			result.append(row)
	return result


def _remindExports(player, args):
	# <!-- custom: At turn 118 of the turn-0 game (2026-11-14) a Pig sale to Gilgamesh was signed with our only Iron in it too, and nothing said so: the Iron read unconnected for seven turns and no city could train a Swordsman.
	# Each resource we give away while none is left for us. (Claude code Opus 5.5) -->
	result = []
	for deal in saspilot._command("deals")({"player": player.getID()})["deals"]:
		for item in deal["weGive"]:
			if item["item"] == "TRADE_RESOURCES" and player.getNumAvailableBonuses(item["data"]) == 0:
				result.append({"text": "we export our only %s to %s (since turn %d, deal %d); it can be cancelled from 'deals' once the game allows" % (item.get("what"), deal["name"], deal["sinceTurn"], deal["id"]), "bonus": item.get("what"), "player": deal["with"]})
	return result


# <!-- custom: The user asked for reminders the game does not give, so no turn is lost to an unnoticed gap (2026-11-14), made of small checks so each new reminder is one function in this list.
# Each sees only what the player's own screens show. (Claude code Opus 5.5) -->
def _soleDefenderNearRival(player, unit):
	# <!-- custom: At turn 59 of the 2026-11-19 validation run the reminder told Cork's only Archer to go exploring, while Pasargadae, Cyrus's city at 3 times our power with aggressive AI on, was 7 plots away and the user had just called us militarily very weak.
	# The rule to explore stays for a city with other defenders or no rival city near, as in the 2026-11-14 game where nothing threatened. (Claude code Opus 5.5) -->
	plot = unit.plot()
	iDefenders = len([1 for k in range(plot.getNumUnits()) if plot.getUnit(k).getOwner() == player.getID() and plot.getUnit(k).canDefend(plot) and plot.getUnit(k).canFight()])
	if iDefenders > 1:
		return False
	iTeam = player.getTeam()
	for i in range(gc.getMAX_CIV_PLAYERS()):
		rival = gc.getPlayer(i)
		if not rival.isAlive() or rival.getTeam() == iTeam:
			continue
		for city in saspilot._cities(rival):
			if city.plot().isRevealed(iTeam, False) and plotDistance(plot.getX(), plot.getY(), city.getX(), city.getY()) <= saspilot._heuristics().GARRISON_RIVAL_RANGE:
				return True
	return False


def _remindIdleGarrison(player, args):
	# <!-- custom: Fortified is read as getFortifyTurns() > 0: ActivityTypes has no ACTIVITY_FORTIFY in Python, and the first version broke every 'endturn' with an AttributeError. (Claude code Opus 5.5) -->
	# <!-- custom: Military units fortified or asleep in a city, with the nearest foreign unit the team sees and how much of the map it has revealed, so an agent can weigh sending one out: early in the Continents game of 2026-11-14 the Archer was sent home to garrison while nothing threatened and the map was mostly unknown, and the user pointed out that it should explore.
	# Usually, not always (the user), so the reminder states the facts and leaves the call. (Claude code Opus 5.5) -->
	iTeam = player.getTeam()
	kMap = gc.getMap()
	idle = []
	(unit, it) = player.firstUnit(False)
	while unit:
		if unit.getDomainType() == DomainTypes.DOMAIN_LAND and unit.canAttack() and unit.plot().isCity() and (unit.getGroup().getActivityType() == ActivityTypes.ACTIVITY_SLEEP or unit.getFortifyTurns() > 0) and not _soleDefenderNearRival(player, unit):
			idle.append(unit)
		(unit, it) = player.nextUnit(it, False)
	if not idle:
		return []
	iRevealed = 0
	foreign = []
	for i in range(kMap.numPlots()):
		plot = kMap.plotByIndex(i)
		if plot.isRevealed(iTeam, False):
			iRevealed += 1
		if plot.isVisible(iTeam, False):
			for j in range(plot.getNumUnits()):
				other = plot.getUnit(j)
				if other.getTeam() != iTeam and not other.isInvisible(iTeam, False) and other.canAttack():
					foreign.append((plot.getX(), plot.getY()))
	iPerMille = 1000 * iRevealed / max(1, kMap.numPlots())
	# <!-- custom: One entry per city, not per unit: at turn 302 of the ASOKA Huge save (2026-11-22) the check gave 71 of 132 reminders, one per fortified unit in 17 cities, and drowned the rest of the digest.
	# Each entry keeps the unit IDs, types and the nearest foreign unit (the same for every unit on the plot), so the call stays the agent's as before, and the city's plot, so mute=idleGarrison@x,y silences one city. (Claude code Opus 5.5) -->
	byCity = {}
	order = []
	for unit in idle:
		key = (unit.getX(), unit.getY())
		if not byCity.has_key(key):
			byCity[key] = []
			order.append(key)
		byCity[key].append(unit)
	result = []
	for key in order:
		units = byCity[key]
		near = None
		for (x, y) in foreign:
			iDist = stepDistance(key[0], key[1], x, y)
			if near is None or iDist < near:
				near = iDist
		szNear = near is None and "no foreign military unit in sight" or "nearest foreign military unit %d plots away" % near
		# <!-- custom: Says what to do instead: at turn 32 of the 2026-11-19 validation run the Warrior slept in Dublin with nothing in sight, and the user called it wasteful next to exploring. (Claude code Opus 5.5) -->
		if near is None or near > saspilot._heuristics().IDLE_GARRISON_THREAT_PLOTS:
			szNear += "; with no threat in reach it pays more exploring, fog-busting (the fogBusting posts) or escorting a Settler, and can come back when a threat shows"
		counts = {}
		for unit in units:
			szType = gc.getUnitInfo(unit.getUnitType()).getType()
			counts[szType] = counts.get(szType, 0) + 1
		szTypes = ", ".join(["%s x%d" % (szType, counts[szType]) for szType in sorted(counts.keys())])
		szCity = units[0].plot().getPlotCity().getName()
		result.append({"text": "%s holds %d fortified or sleeping military unit(s): %s (%s; %d per mille of the map revealed)" % (szCity, len(units), szTypes, szNear, iPerMille), "city": units[0].plot().getPlotCity().getID(), "x": key[0], "y": key[1], "units": [unit.getID() for unit in units], "nearestForeign": near, "revealedPerMille": iPerMille})
	return result


def _remindHuts(player, args):
	# <!-- custom: Goody huts the team has seen, with the nearest of our land units and its distance in plots: huts give techs, maps and gold early, and rivals' scouts take them too, so an agent scouting should see them all at once (the user, Continents game of 2026-11-14, after three huts in the first runs gave Mining, a map and research).
	# Only huts as the team last saw them. (Claude code Opus 5.5) -->
	iTeam = player.getTeam()
	iHut = saspilot._findOptionalInfoType("IMPROVEMENT_GOODY_HUT")
	if iHut < 0:
		return []
	units = []
	(unit, it) = player.firstUnit(False)
	while unit:
		if unit.getDomainType() == DomainTypes.DOMAIN_LAND and unit.canMove():
			units.append(unit)
		(unit, it) = player.nextUnit(it, False)
	result = []
	szRisk = _hutBarbarianRisk(player)
	kMap = gc.getMap()
	for i in range(kMap.numPlots()):
		plot = kMap.plotByIndex(i)
		if plot.isRevealed(iTeam, False) and plot.getRevealedImprovementType(iTeam, False) == iHut:
			nearest = None
			for unit in units:
				iDist = stepDistance(unit.getX(), unit.getY(), plot.getX(), plot.getY())
				if nearest is None or iDist < nearest[1]:
					nearest = (unit, iDist)
			row = {"x": plot.getX(), "y": plot.getY()}
			szNear = "no unit of ours can move"
			if nearest:
				row["nearestUnit"] = nearest[0].getID()
				row["distance"] = nearest[1]
				szNear = "nearest %s %d, %d plots" % (gc.getUnitInfo(nearest[0].getUnitType()).getType(), nearest[0].getID(), nearest[1])
			row["text"] = "goody hut at %d,%d (%s)%s" % (plot.getX(), plot.getY(), szNear, szRisk)
			result.append(row)
	return result


def _hutBarbarianRisk(player):
	# <!-- custom: Whether a hut can release Barbarians now, from the handicap's own goody list and AdvCiv's early rule (advc.314 in CvPlayer::canReceiveGoody: no result of more than one Barbarian before turn 16 at Normal speed, scaled by game speed).
	# The user asked at turn 20 of the Continents replay (2026-11-19) whether huts were safe so early; on Noble one Barbarian can come from turn 0, which the user had guessed could not happen. (Claude code Opus 5.5) -->
	handicap = gc.getHandicapInfo(player.getHandicapType())
	iMaxBarbarians = 0
	for i in range(handicap.getNumGoodies()):
		goody = gc.getGoodyInfo(handicap.getGoodies(i))
		if goody.isBad():
			iMaxBarbarians = max(iMaxBarbarians, goody.getMinBarbarians())
	if iMaxBarbarians <= 0:
		return ""
	iTrainHalved = (gc.getGameSpeedInfo(CyGame().getGameSpeedType()).getTrainPercent() + 100) / 2
	iStrongTurn = (iTrainHalved * 16 + 99) / 100
	if CyGame().getGameTurn() < iStrongTurn:
		szRisk = "; it can release 1 Barbarian now, more from turn %d: enter with a healthy unit that can defend" % iStrongTurn
	else:
		szRisk = "; it can release %d Barbarians or more: enter with a healthy unit that can defend" % iMaxBarbarians
	return szRisk + _hutSafeUnit(player)


def _hutSafeUnit(player):
	# <!-- custom: A unit safe at huts, as the player knows the Scout to be: ours if we have one, else the cheapest one a city of ours can train.
	# The user's point in the Continents replay (2026-11-19): a Scout, not an Archer, as the opening's filler while the capital grows. (Claude code Opus 5.5) -->
	(unit, it) = player.firstUnit(False)
	while unit:
		if unit.isNoBadGoodies():
			return ", or %s %d, which huts give no bad result" % (gc.getUnitInfo(unit.getUnitType()).getType(), unit.getID())
		(unit, it) = player.nextUnit(it, False)
	best = None
	(city, it) = player.firstCity(False)
	while city:
		for i in range(gc.getNumUnitInfos()):
			info = gc.getUnitInfo(i)
			if info.isNoBadGoodies() and city.canTrain(i, False, False):
				iCost = player.getUnitProductionNeeded(i)
				if best is None or iCost < best[0]:
					best = (iCost, info, city)
		(city, it) = player.nextCity(it, False)
	if best is None:
		return ""
	return "; huts give no bad result to %s (%d hammers, %d moves), which %s can train" % (best[1].getType(), best[0], best[1].getMoves(), best[2].getName())


def _remindExposed(player, args):
	# <!-- custom: Our units outside cities within two plots of a barbarian or animal unit the team sees, with their moves left: in the scouting trial (run 3, turn 33) the Scout ended its turn beside a visible Bear and was killed, and nothing pointed at it (the user caught it).
	# Animals mostly move one plot, so two keeps a turn's margin. (Claude code Opus 5.5) -->
	result = []
	iTeam = player.getTeam()
	kMap = gc.getMap()
	(unit, it) = player.firstUnit(False)
	while unit:
		plot = unit.plot()
		if unit.getDomainType() == DomainTypes.DOMAIN_LAND and not plot.isCity():
			near = []
			for dx in range(-2, 3):
				for dy in range(-2, 3):
					other = kMap.plot(unit.getX() + dx, unit.getY() + dy)
					if other is None or other.isNone() or not other.isVisible(iTeam, False):
						continue
					for j in range(other.getNumUnits()):
						foe = other.getUnit(j)
						if foe.isBarbarian() and not foe.isInvisible(iTeam, False):
							near.append("%s at %d,%d" % (gc.getUnitInfo(foe.getUnitType()).getType(), other.getX(), other.getY()))
			if near:
				result.append({"text": "%s %d at %d,%d (%d%% health, %d moves left) is within two plots of %s" % (gc.getUnitInfo(unit.getUnitType()).getType(), unit.getID(), unit.getX(), unit.getY(), 100 - unit.getDamage(), unit.movesLeft() / gc.getMOVE_DENOMINATOR(), ", ".join(near)), "unit": unit.getID(), "x": unit.getX(), "y": unit.getY()})
		(unit, it) = player.nextUnit(it, False)
	return result


# <!-- custom: Enemy units in sight near each of our cities, the closest first, with the city's own defenders, as the game only says that "the enemy has been spotted near" a city.
# At turn 387 of the ASOKA Future era save (2026-12-04), 'turn' repeated that message for Mauryan, and no command said which units, where or how many.
# The units come from the C++ 'units' list, as for 'path', so only what the team sees counts, and a Privateer as the Barbarian it flies as. (Claude code Opus 5.5) -->
def _remindEnemiesNear(player, args):
	team = gc.getTeam(player.getTeam())
	iRange = saspilot._heuristics().ENEMIES_NEAR_CITY_PLOTS
	cities = []
	(city, it) = player.firstCity(False)
	while city:
		cities.append(city)
		(city, it) = player.nextCity(it, False)
	enemies = {}
	for other in saspilot.fromJson(saspilot._saspilotGame("getSASPilotPathJson").getSASPilotUnitsJson(-1, player.getTeam())):
		owner = gc.getPlayer(other["owner"])
		if not (owner.isBarbarian() or team.isAtWar(owner.getTeam())) or gc.getUnitInfo(getInfoTypeOrFail(other["type"])).getCombat() <= 0:
			continue
		for iCity in range(len(cities)):
			iDistance = stepDistance(other["x"], other["y"], cities[iCity].getX(), cities[iCity].getY())
			if iDistance <= iRange:
				types = enemies.setdefault(iCity, {}).setdefault((iDistance, other["x"], other["y"], other["owner"]), {})
				types[other["type"]] = types.get(other["type"], 0) + 1
	result = []
	for (iCity, stacks) in enemies.items():
		city = cities[iCity]
		defenders = {}
		for i in range(city.plot().getNumUnits()):
			unit = city.plot().getUnit(i)
			if unit.getTeam() == player.getTeam() and unit.canDefend(city.plot()):
				szType = gc.getUnitInfo(unit.getUnitType()).getType()
				defenders[szType] = defenders.get(szType, 0) + 1
		listed = []
		for key in sorted(stacks.keys()):
			(iDistance, x, y, iOwner) = key
			listed.append({"distance": iDistance, "x": x, "y": y, "owner": iOwner, "units": stacks[key]})
		szStacks = "; ".join(["%d at %d,%d, %d plot(s) away" % (sum(stack["units"].values()), stack["x"], stack["y"], stack["distance"]) for stack in listed])
		result.append((listed[0]["distance"], {"text": "%s has enemy units in sight: %s; %d of ours defend it" % (city.getName(), szStacks, sum(defenders.values())), "city": city.getID(), "x": city.getX(), "y": city.getY(), "defenders": defenders, "enemies": listed}))
	result.sort()
	return [entry for (iDistance, entry) in result]


def _remindScoutBeforeFounding(player, args):
	# <!-- custom: With no city yet, a Settler waits while other units still have moves: moving them first can reveal a better site before the Settler commits.
	# The user's lesson from the scouting trial (2026-11-14): runs 1 and 2 founded on turn 0 before the Warrior moved; run 3 sent it to the 19,18 hill first, which confirmed the site. (Claude code Opus 5.5) -->
	if player.getNumCities() > 0:
		return []
	settlers, movers = [], []
	(unit, it) = player.firstUnit(False)
	while unit:
		if unit.isFound():
			settlers.append(unit.getID())
		elif unit.movesLeft() > 0 and unit.getDomainType() == DomainTypes.DOMAIN_LAND:
			movers.append(unit.getID())
		(unit, it) = player.nextUnit(it, False)
	if settlers and movers:
		return [{"text": "no city yet: units %s still have moves; moving them first may show a better site before Settler %s founds" % (", ".join([str(i) for i in movers]), settlers[0]), "units": movers, "settler": settlers[0]}]
	return []


def _yieldText(plot):
	# <!-- custom: A plot's yields as food/hammers/commerce, as the city screen shows them. (Claude code Opus 5.5) -->
	return "/".join([str(plot.getYield(YieldTypes(k))) for k in range(YieldTypes.NUM_YIELD_TYPES)])


def _remindIdleImprovements(player, args):
	# <!-- custom: An improved plot of a city's that no city works while that city works a plot with no improvement, as its city screen shows.
	# With the governor off, nothing moves a citizen onto a new improvement: in the scouting trial (2026-11-14) the Clam's fishing boats sat unworked for six turns, then the new Banana plantation for two, until the user or the agent noticed.
	# A plain fact; which plot is better stays the agent's call. (Claude code Opus 5.5) -->
	result = []
	(city, it) = player.firstCity(False)
	while city:
		idle, bare = [], []
		for i in range(1, gc.getNUM_CITY_PLOTS()):
			plot = city.getCityIndexPlot(i)
			if plot is None or plot.isNone() or plot.getOwner() != player.getID():
				continue
			if plot.getImprovementType() >= 0 and not plot.isBeingWorked() and city.canWork(plot):
				idle.append((plot.getX(), plot.getY(), gc.getImprovementInfo(plot.getImprovementType()).getType()))
			elif plot.getImprovementType() < 0 and city.isWorkingPlot(plot):
				bare.append((plot.getX(), plot.getY()))
		# <!-- custom: At turn 61 of the 2026-11-19 validation run this flagged Dublin working a 3-hammer hill forest instead of its Crab and Deer camp, a deliberate swap of food Dublin could not use (one citizen from its happy cap) for hammers it lacked, as the user had asked.
		# An unimproved plot giving more hammers than every unworked improved one is now taken as such a choice and left out; the yields are given so the rest can be judged. (Claude code Opus 5.5) -->
		if idle:
			iBestIdleHammers = max([gc.getMap().plot(x, y).getYield(YieldTypes.YIELD_PRODUCTION) for (x, y, szType) in idle])
			bare = [(x, y) for (x, y) in bare if gc.getMap().plot(x, y).getYield(YieldTypes.YIELD_PRODUCTION) <= iBestIdleHammers]
		if idle and bare:
			result.append({"text": "%s does not work %s while it works %s, which have no improvement" % (city.getName(), ", ".join(["%s at %d,%d (%s)" % (szType, x, y, _yieldText(gc.getMap().plot(x, y))) for (x, y, szType) in idle]), ", ".join(["%d,%d (%s)" % (x, y, _yieldText(gc.getMap().plot(x, y))) for (x, y) in bare])), "city": city.getID(), "idle": [[x, y] for (x, y, szType) in idle], "unimprovedWorked": [[x, y] for (x, y) in bare]})
		(city, it) = player.nextCity(it, False)
	return result


def _remindWaterScouting(player, args):
	# <!-- custom: The user's idea after the SAS48 islands autoplay (2026-11-15), where the AI had met 2 of 47 rivals by turn 120 though Galleys were known and its seen coast ran on into unrevealed water: contact brings trades and faster research, so point out when no ship of ours explores while rivals are unmet and seen water, coast for any ship or ocean once we have an ocean-going one, borders unrevealed plots.
	# Only what the team has seen, its own units and what its cities can build. (Claude code Opus 5.5) -->
	iTeam = player.getTeam()
	team = gc.getTeam(iTeam)
	iUnmet = len([1 for i in range(gc.getMAX_CIV_TEAMS()) if i != iTeam and gc.getTeam(i).isAlive() and not gc.getTeam(i).isMinorCiv() and not gc.getTeam(i).isBarbarian() and not team.isHasMet(i)])
	if iUnmet == 0:
		return []
	iOcean = getInfoTypeOrFail("TERRAIN_OCEAN")
	bOceanShip = False
	idle = []
	(unit, it) = player.firstUnit(False)
	while unit:
		if unit.getDomainType() == DomainTypes.DOMAIN_SEA:
			if unit.getGroup().getAutomateType() == AutomateTypes.AUTOMATE_EXPLORE:
				# <!-- custom: An exploring ship inside a met rival's borders is pointed out, as at turn 75 of the islands replay both Work Boats roamed the waters of Greece, already met, while other directions stayed unknown; see 'seareach'.
				# Otherwise an explorer means nothing to remind. (Claude code Opus 5.5) -->
				iOwner = unit.plot().getRevealedOwner(iTeam, False)
				if iOwner >= 0 and gc.getPlayer(iOwner).getTeam() != iTeam:
					return [{"text": "%s %d explores inside the borders of %s, already met, where coast is partly known; if open borders end or culture takes its plot, the game moves it to the nearest plot it may enter, or deletes it when there is none (CvPlot::verifyUnitValidPlot); 'seareach unit=%d' lists the unknown coast it can reach elsewhere" % (gc.getUnitInfo(unit.getUnitType()).getType(), unit.getID(), gc.getPlayer(iOwner).getName(), unit.getID()), "unit": unit.getID(), "x": unit.getX(), "y": unit.getY()}]
				return []
			# <!-- custom: A ship sailing on orders explores too: at turn 69 of the islands replay (2026-11-15) both Work Boats were on their way to unknown coast that 'seareach' chose, yet this said no ship explored, as it counted only automated exploring. (Claude code Opus 5.5) -->
			if unit.getGroup().getLengthMissionQueue() > 0 and unit.getGroup().getMissionType(0) == MissionTypes.MISSION_MOVE_TO:
				return []
			if not gc.getUnitInfo(unit.getUnitType()).getTerrainImpassable(iOcean):
				bOceanShip = True
			if unit.canMove() and unit.getGroup().getLengthMissionQueue() == 0 and unit.getCargo() == 0:
				idle.append(unit)
		(unit, it) = player.nextUnit(it, False)
	# <!-- custom: Per city, as a ship needs a coastal city: the first version tested the player alone and told an inland capital at turn 0 of the islands replay to build a Work Boat it could not.
	# With the tech but no coastal city, it says to found one. (Claude code Opus 5.5) -->
	trainable = []
	known = []
	civ = gc.getCivilizationInfo(player.getCivilizationType())
	cities = saspilot._cities(player)
	for iClass in range(gc.getNumUnitClassInfos()):
		iUnit = civ.getCivilizationUnits(iClass)
		if iUnit == -1 or gc.getUnitInfo(iUnit).getDomainType() != DomainTypes.DOMAIN_SEA or not player.canTrain(iUnit, False, False):
			continue
		known.append(iUnit)
		for city in cities:
			# <!-- custom: Only a city on a sea, not a lake, launches explorers (the user's point): a lake city can train boats that never leave its lake. (Claude code Opus 5.5) -->
			if city.isCoastal(gc.getMIN_WATER_SIZE_FOR_OCEAN()) and city.canTrain(iUnit, False, False):
				trainable.append((iUnit, city))
				if not gc.getUnitInfo(iUnit).getTerrainImpassable(iOcean):
					bOceanShip = True
				break
	if not idle and not known:
		return []
	kMap = gc.getMap()
	iFrontier = 0
	for i in range(kMap.numPlots()):
		plot = kMap.plotByIndex(i)
		if not plot.isWater() or not plot.isRevealed(iTeam, False) or (plot.getTerrainType() == iOcean and not bOceanShip):
			continue
		for iDirection in range(DirectionTypes.NUM_DIRECTION_TYPES):
			adjacent = plotDirection(plot.getX(), plot.getY(), DirectionTypes(iDirection))
			if adjacent is not None and not adjacent.isNone() and not adjacent.isRevealed(iTeam, False):
				iFrontier += 1
				break
	if iFrontier == 0:
		return []
	# <!-- custom: Ranked by hammers per move, the user's suggestion at turn 60 of the islands replay (2026-11-15): a Work Boat (30 hammers, 2 moves) and a Galley (45, 3) both cost 15 per move there, the boat later becoming a fishing improvement.
	# Strength is shown and breaks ties, as an explorer that is sunk scouts no more; a Work Boat has none. (Claude code Opus 5.5) -->
	ranked = []
	for (iUnit, city) in trainable:
		info = gc.getUnitInfo(iUnit)
		iCost = player.getUnitProductionNeeded(iUnit)
		ranked.append({"unit": info.getType(), "city": city.getName(), "cost": iCost, "moves": info.getMoves(), "hammersPerMove": iCost / float(max(1, info.getMoves())), "strength": info.getCombat(), "turns": city.getUnitProductionTurnsLeft(iUnit, 0)})
	ranked.sort(lambda a, b: cmp((a["hammersPerMove"], -a["strength"]), (b["hammersPerMove"], -b["strength"])))
	row = {"unmetTeams": iUnmet, "frontierWaterPlots": iFrontier, "idleShips": [u.getID() for u in idle], "trainable": ranked}
	if idle:
		szHow = "send idle %s %d exploring (command COMMAND_AUTOMATE data1=AUTOMATE_EXPLORE)" % (gc.getUnitInfo(idle[0].getUnitType()).getType(), idle[0].getID())
	elif ranked:
		best = ranked[0]
		szHow = "build %s in %s to explore (%d hammers per move, strength %d, %d turns)" % (best["unit"], best["city"], best["hammersPerMove"], best["strength"], best["turns"])
	else:
		szHow = "found a city on the sea coast (not a lake; it need not be the capital) to build %s" % gc.getUnitInfo(known[0]).getType()
	row["text"] = "no ship explores while %d teams are unmet and %d seen water plots border the unknown: %s" % (iUnmet, iFrontier, szHow)
	return [row]


def _fogPostSight(plot):
	# <!-- custom: A plain sight radius: 1, or 2 from hills or a peak, which raise a unit's see-from level; forests and hills between can still block a view, which this does not model. (Claude code Opus 5.5) -->
	if plot.isHills() or plot.isPeak():
		return 2
	return 1


def _remindFogBusting(player, args):
	# <!-- custom: The user's point at turn 8 of the islands replay (2026-11-15), alone on our island: a good time to learn fog busting.
	# CvGame::randomBarbarianPlot spawns a Barbarian unit only on land that is unowned, passable, habitable, not visible to any civ and at least MIN_BARBARIAN_STARTING_DISTANCE from civ units, so land in our borders is safe and unowned land kept in sight is too.
	# The user then asked for the posts that watch it all most efficiently, hills seeing further: a greedy cover of all unowned land of our landmasses, as seen, picking each time the plot whose sight covers the most of what is left, hills first on a tie, so the posts do not move as units walk; posts already held by a unit of ours are marked. (Claude code Opus 5.5) -->
	iTeam = player.getTeam()
	kMap = gc.getMap()
	if not saspilot._cities(player):
		return []
	(ourLand, iShelf, iUnknownEdge) = saspilot._saspilotGame("getSASPilotLandmass").getSASPilotLandmass(player.getID())
	target = {}
	iExposed = 0
	candidates = []
	for (xy, iFacts) in ourLand.items():
		if iFacts & saspilot._LAND_IMPASSABLE:
			continue
		candidates.append((xy, iFacts))
		if iFacts & saspilot._LAND_UNOWNED:
			target[xy] = True
			if not iFacts & saspilot._LAND_IN_SIGHT:
				iExposed += 1
	# <!-- custom: Posts that no longer watch anything: at turn 61 of the islands replay a Warrior still sat fortified at (96,25) after Utrecht, next to it, had taken in and lit that land; the user asked for a wake-up.
	# A fortified or sleeping land unit of ours outside a city whose sight covers no unowned land is listed as free; the activity is the group's, as CyUnit has no getActivityType (the first run failed on it), and a fortified unit shows as ACTIVITY_SLEEP, the binding having no ACTIVITY_FORTIFY. (Claude code Opus 5.5) -->
	free = []
	(unit, it) = player.firstUnit(False)
	while unit:
		if unit.getDomainType() == DomainTypes.DOMAIN_LAND and not unit.plot().isCity() and unit.getGroup().getActivityType() == ActivityTypes.ACTIVITY_SLEEP:
			plot = unit.plot()
			iRange = _fogPostSight(plot)
			# <!-- custom: Free when every unowned plot in its sight is also seen by something else (visibility count of 2 or more), not only when none is in sight: the first version kept the (96,25) Warrior, whose hill sight still touched unowned plots that Utrecht and Amsterdam saw anyway. (Claude code Opus 5.5) -->
			bNeeded = False
			for dx in range(-iRange, iRange + 1):
				for dy in range(-iRange, iRange + 1):
					xy = (plot.getX() + dx, plot.getY() + dy)
					if target.has_key(xy) and kMap.plot(xy[0], xy[1]).getVisibilityCount(iTeam) < 2:
						bNeeded = True
			if not bNeeded:
				free.append(unit)
		(unit, it) = player.nextUnit(it, False)
	result = []
	# <!-- custom: Whether Barbarian land units can spawn on our landmass at all: AdvCiv spawns them in a settled land area only while its unowned land plus half its unowned shelf (passable, habitable shallow coast next to it, not lake or ice) is at least half the handicap's iUnownedTilesPerBarbarianUnit (advc.300, CvGame::createBarbarianUnits and CvMap::computeShelves).
	# At turn 57 of the islands replay (2026-11-15) the user called the north post a mistake: on Noble (55 tiles per unit, so 27) the island had 24 unowned land plots, and scouting the rest of it came first.
	# Counted from what the team has revealed, so it is an estimate. (Claude code Opus 5.5) -->
	iThreshold = gc.getHandicapInfo(gc.getGame().getHandicapType()).getUnownedTilesPerBarbarianUnit() / 2
	# <!-- custom: Counted over what the team knows, so a known count under the cutoff is not proof: the engine counts all the area's unowned land, and unrevealed land of the landmass may lift it over.
	# The first wording said "cannot spawn" outright (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iLand = len(target)
	iEstimate = iLand + iShelf / 2
	row = {"unownedLand": iLand, "unownedShelf": iShelf, "estimate": iEstimate, "threshold": iThreshold, "unrevealedNextToOurLand": iUnknownEdge}
	if iEstimate >= iThreshold:
		row["landBarbariansCanSpawn"] = True
		row["text"] = "Barbarian land units can still spawn on our landmass: its known unowned land (%d) plus half its known unowned shelf (%d) is %d, at least %d (advc.300); they stop once borders take it under that" % (iLand, iShelf, iEstimate, iThreshold)
	elif iUnknownEdge:
		row["landBarbariansCanSpawn"] = None
		row["text"] = "Uncertain whether Barbarian land units can spawn on our landmass: what we know of its unowned land (%d) plus half its unowned shelf (%d) is %d, under %d (advc.300), but %d unrevealed plot(s) border it and may add to the count; scouting them settles it" % (iLand, iShelf, iEstimate, iThreshold, iUnknownEdge)
	else:
		row["landBarbariansCanSpawn"] = False
		row["text"] = "Barbarian land units cannot spawn on our landmass now: all of it is revealed, and its unowned land (%d) plus half its unowned shelf (%d) is %d, under %d (advc.300); scout or work instead of fog busting here, unless a Barbarian city or ship comes" % (iLand, iShelf, iEstimate, iThreshold)
	result.append(row)
	if free:
		# <!-- custom: The user asked (2026-11-15) that the reminder also say where freed posts could go, as fog busting ends once the land is lit: an unheld post if any remains, a city with no land defender, or fog elsewhere. (Claude code Opus 5.5) -->
		undefended = []
		for city in saspilot._cities(player):
			plot = city.plot()
			bDefended = False
			for i in range(plot.getNumUnits()):
				other = plot.getUnit(i)
				if other.getOwner() == player.getID() and other.getDomainType() == DomainTypes.DOMAIN_LAND and other.canDefend(plot):
					bDefended = True
					break
			if not bDefended:
				undefended.append(city.getName())
		szWhere = "fog elsewhere"
		if iExposed > 0:
			szWhere = "an unheld post below, or fog elsewhere"
		if undefended:
			szWhere = "a city with no land defender (%s), %s" % (", ".join(undefended), szWhere)
		result.append({"freePosts": [{"unit": u.getID(), "type": gc.getUnitInfo(u.getUnitType()).getType(), "x": u.getX(), "y": u.getY()} for u in free], "undefendedCities": undefended, "text": "%s watch no unowned land that nothing else sees: wake them for %s" % (", ".join(["%s %d at %d,%d" % (gc.getUnitInfo(u.getUnitType()).getType(), u.getID(), u.getX(), u.getY()) for u in free]), szWhere)})
	if iExposed == 0:
		# <!-- custom: Said plainly, so posts are not kept for land that no longer needs them. (Claude code Opus 5.5) -->
		if target:
			result.append({"done": True, "text": "every unowned plot of our landmass is in sight now: fog busting needs no more posts here"})
		return result
	held = {}
	(unit, it) = player.firstUnit(False)
	while unit:
		if unit.getDomainType() == DomainTypes.DOMAIN_LAND:
			held[(unit.getX(), unit.getY())] = unit.getID()
		(unit, it) = player.nextUnit(it, False)
	# <!-- custom: Ties go to hills, then to the plot furthest from our cities: at turn 14 of the islands replay (98,29) and (99,28) both covered 14, and the user pointed out (98,29) lies further out, where land stays unowned longer as the capital's borders grow. (Claude code Opus 5.5) -->
	cityPlots = [(c.getX(), c.getY()) for c in saspilot._cities(player)]
	posts = []
	left = target.copy()
	# <!-- custom: Each candidate's view is worked out once, and only those that watch something stay: redoing it for every land plot at each pick took most of the 122 ms this reminder cost on a Huge turn-379 map, over half of 'turn' (2026-12-04).
	# High ground sees 2 plots, as in _fogPostSight. (Claude code Opus 5.5) -->
	views = []
	for ((x, y), iFacts) in candidates:
		iRange = 1
		if iFacts & saspilot._LAND_HIGH_GROUND:
			iRange = 2
		covered = [(x + dx, y + dy) for dx in range(-iRange, iRange + 1) for dy in range(-iRange, iRange + 1) if left.has_key((x + dx, y + dy))]
		if covered:
			views.append(((x, y), covered, iRange, min([stepDistance(x, y, cx, cy) for (cx, cy) in cityPlots])))
	while left and len(posts) < saspilot._heuristics().FOG_POSTS_SHOWN:
		best = None
		for (xy, view, iRange, iDistance) in views:
			covered = [seen for seen in view if left.has_key(seen)]
			key = (len(covered), iRange, iDistance)
			if best is None or key > best[2]:
				best = (xy, covered, key)
		if best is None or not best[1]:
			break
		for xy in best[1]:
			del left[xy]
		post = {"x": best[0][0], "y": best[0][1], "hills": best[2][1] == 2, "covers": len(best[1]), "heldBy": held.get(best[0])}
		posts.append(post)
	szPosts = ", ".join(["%d,%d%s" % (p["x"], p["y"], (p["hills"] and " (hills)") or "") for p in posts])
	row = {"exposedNow": iExposed, "unownedLand": len(target), "posts": posts, "uncoveredByPosts": len(left)}
	row["text"] = "%d unowned plots of our landmass are out of sight now, where Barbarians can spawn; %d post(s) would watch all %d unowned plots: %s" % (iExposed, len(posts), len(target) - len(left), szPosts)
	return [row] + result


def _remindSharedBonuses(player, args):
	# <!-- custom: The user's idea at turn 65 of the islands replay (2026-11-15), after The Hague lived on a Sheep moved from Amsterdam: a food bonus two or more of our cities reach can be worked by whichever needs it most.
	# Listed with the city working it and each city's food surplus; when a city with less food than the one working it could take it, the 'work' click that moves it is given.
	# The choice stays the agent's: a city building a Settler turns food into production, so its surplus reads low. (Claude code Opus 5.5) -->
	iTeam = player.getTeam()
	cities = saspilot._cities(player)
	if len(cities) < 2:
		return []
	byPlot = {}
	for city in cities:
		for i in range(gc.getNUM_CITY_PLOTS()):
			plot = city.getCityIndexPlot(i)
			if plot is None or plot.isNone() or plot.getOwner() != player.getID():
				continue
			iBonus = plot.getBonusType(iTeam)
			if iBonus < 0 or gc.getBonusInfo(iBonus).getYieldChange(YieldTypes.YIELD_FOOD) <= 0:
				continue
			byPlot.setdefault((plot.getX(), plot.getY()), []).append(city)
	result = []
	for ((x, y), reach) in byPlot.items():
		if len(reach) < 2:
			continue
		plot = gc.getMap().plot(x, y)
		worker = None
		for city in reach:
			if city.isWorkingPlot(plot):
				worker = city
		surplus = [{"city": city.getName(), "id": city.getID(), "foodDifference": city.foodDifference(True)} for city in reach]
		row = {"x": x, "y": y, "bonus": gc.getBonusInfo(plot.getBonusType(iTeam)).getType(), "workedBy": worker and worker.getName() or None, "cities": surplus}
		szBonus = row["bonus"][6:].capitalize()
		# <!-- custom: A city building a Settler or Worker turns its food into production, so its surplus reads 0: at turn 74 of the islands replay this told the agent to move the Rice from The Hague (+5) to Amsterdam, which was building a Worker.
		# Such a city is not offered as the hungrier one (CyCity.isFoodProduction). (Claude code Opus 5.5) -->
		hungrier = [city for city in reach if not city.isFoodProduction() and (worker is None or city.getID() != worker.getID()) and (worker is None or city.foodDifference(True) < worker.foodDifference(True))]
		hungrier.sort(lambda a, b: cmp(a.foodDifference(True), b.foodDifference(True)))
		szCities = ", ".join(["%s %+d food" % (c["city"], c["foodDifference"]) for c in surplus])
		if worker is None:
			row["text"] = "%s at %d,%d is worked by none of %s; 'work city=%d x=%d y=%d' gives it to %s" % (szBonus, x, y, szCities, hungrier[0].getID(), x, y, hungrier[0].getName())
		elif hungrier:
			row["text"] = "%s at %d,%d, worked by %s, is shared with %s: 'work city=%d x=%d y=%d' moves it to %s" % (szBonus, x, y, worker.getName(), szCities, hungrier[0].getID(), x, y, hungrier[0].getName())
		else:
			continue
		result.append(row)
	return result


def _remindExpansionSupport(player, args):
	# <!-- custom: At turn 52 of the 2026-11-19 validation run a second Settler was 2 turns out while our 2 cities had 1 Worker, no defender and 5 resources unimproved; the user caught it.
	# Spoken while a Settler (a unit that founds, read from the XML) is queued or out: the Workers (units with a work rate) per city and the cities with no unit able to defend them, so expansion does not outrun what holds and improves the land. (Claude code Opus 5.5) -->
	cities = saspilot._cities(player)
	iSettlers = len([1 for unit in saspilot._units(player) if unit.isFound()])
	iWorkers = len([1 for unit in saspilot._units(player) if gc.getUnitInfo(unit.getUnitType()).getWorkRate() > 0 and unit.getDomainType() == DomainTypes.DOMAIN_LAND])
	iSettlersQueued = 0
	iWorkersQueued = 0
	undefended = []
	for city in cities:
		for i in range(city.getOrderQueueLength()):
			order = city.getOrderFromQueue(i)
			if order.eOrderType == OrderTypes.ORDER_TRAIN:
				info = gc.getUnitInfo(order.iData1)
				if info.isFound():
					iSettlersQueued += 1
				elif info.getWorkRate() > 0 and info.getDomainType() == DomainTypes.DOMAIN_LAND:
					iWorkersQueued += 1
		plot = city.plot()
		if not [1 for k in range(plot.getNumUnits()) if plot.getUnit(k).getOwner() == player.getID() and plot.getUnit(k).canDefend(plot) and plot.getUnit(k).canFight()]:
			undefended.append(city.getName())
	# <!-- custom: The user's rule of thumb, turn 81: about 2 Workers per city minus 1 (5 for 3 cities), as the user also gives the AI; the first version asked for 1 per city. (Claude code Opus 5.5) -->
	iTarget = saspilot._heuristics().WORKERS_PER_CITY * len(cities) - saspilot._heuristics().WORKERS_LESS
	if iSettlers + iSettlersQueued == 0 or (iWorkers >= iTarget and not undefended):
		return []
	szText = "a Settler is %s while %d cities have %d Worker(s) out (%d queued; about %d is the target)" % ((iSettlers and "out") or "queued", len(cities), iWorkers, iWorkersQueued, iTarget)
	if undefended:
		szText += " and no defender in %s" % ", ".join(undefended)
	szText += ": a new city adds land to improve and hold; Workers and a defender where threats can reach usually come first, unless the site is contested"
	return [{"text": szText, "cities": len(cities), "workers": iWorkers, "workersQueued": iWorkersQueued, "settlers": iSettlers, "settlersQueued": iSettlersQueued, "undefended": undefended}]


def _remindHomeUnknown(player, args):
	# <!-- custom: At turn 54 of the 2026-11-19 validation run the land east and west of Dublin was still unknown while a unit had been fortified in the capital with no danger near; the user: the empire's shape and the next sites were then chosen blind.
	# Per city, the directions whose known land borders the unknown within HOME_UNKNOWN_RADIUS plots, from 'directions'. (Claude code Opus 5.5) -->
	result = []
	for city in saspilot._cities(player):
		# <!-- custom: Pass the city's ID, not its name: two cities can share a name, and the name lookup failed on a non-ASCII one (2026-11-22). (Claude code Opus 5.5) -->
		sectors = saspilot._command("directions")({"player": player.getID(), "city": city.getID(), "radius": saspilot._heuristics().HOME_UNKNOWN_RADIUS, "fog": args.get("fog")})["sectors"]
		edges = [(row["direction"], row["unknownEdge"]) for row in sectors if row["unknownEdge"] > 0]
		if not edges:
			continue
		result.append({"text": "unknown land within %d plots of %s, by direction: %s; the next sites and threats lie there, so scout it before units sit idle or a site is chosen" % (saspilot._heuristics().HOME_UNKNOWN_RADIUS, city.getName(), ", ".join(["%s %d" % pair for pair in edges])), "city": city.getID(), "unknownEdge": dict(edges)})
	return result


def _remindHappyHealth(player, args):
	# <!-- custom: The user at turn 54 of the 2026-11-19 validation run: our cities had strong health sources and health to spare while happiness, usually scarce early, would cap Dublin next; with no happiness trait, focus on happiness sources and trade health ones.
	# Spoken when a city has 1 or less to spare in either limit: both margins per city, the limit that binds first, what our traits give (read from the trait XML, so other leaders and mod-mods are followed), the resources we have for each and the copies we could trade away while every city keeps a margin, the happiness or health resources met civs would export, and whether our trade networks are linked to theirs. (Claude code Opus 5.5) -->
	cities = saspilot._cities(player)
	if not cities:
		return []
	rows = [(city.getName(), city.happyLevel() - city.unhappyLevel(0), city.goodHealth() - city.badHealth(False)) for city in cities]
	iHappy = min([row[1] for row in rows])
	iHealth = min([row[2] for row in rows])
	if iHappy > 1 and iHealth > 1:
		return []
	szBinding = (iHappy <= iHealth and "happiness") or "health"
	traits = [gc.getTraitInfo(i) for i in range(gc.getNumTraitInfos()) if player.hasTrait(i)]
	traitHappy = sum([trait.getHappiness() for trait in traits])
	traitHealth = sum([trait.getHealth() for trait in traits])
	ours = []
	for i in range(gc.getNumBonusInfos()):
		iHave = player.getNumAvailableBonuses(i)
		info = gc.getBonusInfo(i)
		if iHave <= 0 or (info.getHappiness() <= 0 and info.getHealth() <= 0):
			continue
		# <!-- custom: A copy can go when we hold more than one, or when the one copy's effect leaves every city a margin. (Claude code Opus 5.5) -->
		bSpare = iHave > 1 or (info.getHealth() > 0 and iHealth > info.getHealth()) or (info.getHappiness() > 0 and iHappy > info.getHappiness())
		ours.append({"bonus": info.getType(), "have": iHave, "happiness": info.getHappiness(), "health": info.getHealth(), "canTradeAway": bool(bSpare)})
	market = saspilot._command("bonustrade")({"player": player.getID(), "fog": args.get("fog")})
	offers = []
	linked = []
	for leader in market["leaders"]:
		if leader.get("connected"):
			linked.append(leader["name"])
		for szBonus in leader.get("willExport", []):
			info = gc.getBonusInfo(getInfoTypeOrFail(szBonus))
			# <!-- custom: sas-ci-string-compare-exemption: The city audit uses stable happiness and health result keys. (GPT-6.2-Sol) -->
			if (szBinding == "happiness" and info.getHappiness() > 0) or (szBinding == "health" and info.getHealth() > 0):
				offers.append("%s from %s" % (szBonus, leader["name"]))
	# <!-- custom: sas-ci-string-compare-exemption: The city audit uses stable happiness and health result keys. (GPT-6.2-Sol) -->
	szText = "%s binds first (smallest margins: happy %d, health %d); traits give %+d happy, %+d health; our %s resources to trade away: %s; %s resources met civs would export: %s; trade networks linked with: %s" % (szBinding, iHappy, iHealth, traitHappy, traitHealth, (szBinding == "happiness" and "health") or "happiness", ", ".join([row["bonus"] for row in ours if row["canTradeAway"] and ((szBinding == "happiness" and row["health"] > 0) or (szBinding == "health" and row["happiness"] > 0))]) or "none", szBinding, ", ".join(offers) or "none", ", ".join(linked) or "nobody (a resource trade needs our networks linked, by road or coast)")
	return [{"text": szText, "bindsFirst": szBinding, "cities": [{"city": name, "happyMargin": h, "healthMargin": g} for (name, h, g) in rows], "traitHappiness": traitHappy, "traitHealth": traitHealth, "ourResources": ours, "offers": offers, "linkedWith": linked}]


# <!-- custom: Each player's last seen city-site verdicts, by plot, for the sitesChanged check; kept for the session, like rivalMoods' state. (Claude code Opus 5.5) -->
_lastSites = {}


def _siteWorthSettling(szPriority):
	return bool(szPriority) and not szPriority.startswith("skip") and not szPriority.startswith("dart") and not szPriority.endswith("(poor food)")


def _remindSitesChanged(player, args):
	# <!-- custom: The user at turn 79 of the 2026-11-19 validation run: candidate sites must be reconsidered whenever new information arrives, fog cleared, a resource revealed, a war, a city founded or destroyed; the plan had kept 29,14 though Cork's grown borders made it take 2 of Cork's strong plots, while 30,15 shared none.
	# All of those reach a site's priority, food, unknown plots or overlap, so a change in any of them since the last call is named; the first call only records. (Claude code Opus 5.5) -->
	sites = saspilot._command("plansites")({"player": player.getID(), "legal": True, "spread": 0, "limit": saspilot._heuristics().SITES_FOLLOWED, "fog": args.get("fog")})["sites"]
	now = {}
	for site in sites:
		now[(site["x"], site["y"])] = (site.get("priority"), site.get("foodAtSize"), site["unknownPlots"], site["sharedStrong"])
	before = _lastSites.get(player.getID())
	_lastSites[player.getID()] = now
	if before is None:
		return []
	# <!-- custom: The first version named every site entering or leaving the 12 by ranking shifts, mostly "dart only" or "skip" sites (turn 80); now a site new or gone is named only when worth settling, and a change only when its verdict changed. (Claude code Opus 5.5) -->
	changes = []
	for (xy, verdict) in now.items():
		if not before.has_key(xy):
			if _siteWorthSettling(verdict[0]):
				changes.append("%d,%d new (%s, food %s)" % (xy[0], xy[1], verdict[0], verdict[1]))
		elif before[xy] != verdict and (_siteWorthSettling(verdict[0]) or _siteWorthSettling(before[xy][0])):
			changes.append("%d,%d %s -> %s (food %s -> %s, unknown %d -> %d, strong shared %d -> %d)" % (xy[0], xy[1], before[xy][0], verdict[0], before[xy][1], verdict[1], before[xy][2], verdict[2], before[xy][3], verdict[3]))
	for xy in before.keys():
		if not now.has_key(xy) and _siteWorthSettling(before[xy][0]):
			changes.append("%d,%d gone (founded, taken, no longer legal or out of the best %d)" % (xy[0], xy[1], saspilot._heuristics().SITES_FOLLOWED))
	if not changes:
		return []
	return [{"text": "city sites changed since the last check: %s; review the dot-map marks" % "; ".join(changes), "changes": changes}]


def _remindBorderPressure(player, args):
	# <!-- custom: The user at turn 72 of the 2026-11-19 validation run: Emain Macha, founded 6 plots from Pasargadae, a holy city, would find it hard to hold the Gold 2 plots away without culture of its own.
	# Per city, the strong plots of its radius under a rival's culture, with the city's culture rate and the culture buildings it can build; the plots' check moved to SASPilotCities.py on 2026-11-29, which 'culture detail=pressure' shares, so the two cannot differ. (Claude code Opus 5.5) -->
	cities = saspilot._sibling(saspilot._CITIES_NAME)
	iFogTeam = saspilot._fogTeam(args)
	result = []
	for city in saspilot._cities(player):
		pressed = ["%d,%d%s (%s %d%% against our %d%%)" % (row["x"], row["y"], (row["bonus"] and " " + row["bonus"]) or "", row["rival"], row["rivalPercent"], row["ourPercent"]) for row in cities._cityBorderPressure(player, city, iFogTeam)]
		if not pressed:
			continue
		result.append({"text": "%s's strong plots under a rival's culture: %s; its culture is %d a turn; culture buildings it can build: %s" % (city.getName(), ", ".join(pressed), city.getCommerceRate(CommerceTypes.COMMERCE_CULTURE), ", ".join(cities._cultureBuildings(city)) or "none"), "city": city.getID()})
	return result


# <!-- custom: The turns until a city's borders grow, as CvCity::getCultureTurnsLeft counts them in hundredths, or -1 when they never do (no culture, or the last level reached).
# Both reminders had counted in whole culture, which can be a turn off, and gave a city at its last level 0 turns (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def _cultureTurnsLeft(city, player):
	iRateTimes100 = city.getCommerceRateTimes100(CommerceTypes.COMMERCE_CULTURE)
	if iRateTimes100 <= 0:
		return -1
	iLeftTimes100 = 100 * city.getCultureThreshold() - city.getCultureTimes100(player.getID())
	if iLeftTimes100 <= 0:
		return -1
	return (iLeftTimes100 + iRateTimes100 - 1) / iRateTimes100


def _remindCultureBorders(player, args):
	# <!-- custom: The user, looking at the first try-to-win playtest's turn-81 save (2026-12-05): Pasargadae, founded at turn 44, still owned its 8 adjacent plots at 0 culture, building a Settler while the Pig on its second ring sat outside its borders, and Ecbatana owned 4 plots, none of its Sheep, Horses or Camel; a new city's borders grow only with culture, and SAS gives none free.
	# Per city whose culture would not widen its borders within CULTURE_BORDERS_TURNS: the strong plots of its radius (a bonus, or SHARED_STRONG_YIELD+ total yield, as borderPressure counts them) that no one owns as the team last saw them, with its culture buildings and the forests it could chop into one; rival-owned plots are borderPressure's. (Claude code Opus 5.5) -->
	cities = saspilot._sibling(saspilot._CITIES_NAME)
	iTeam = player.getTeam()
	iTurns = saspilot._heuristics().CULTURE_BORDERS_TURNS
	iChop = saspilot._findOptionalInfoType("BUILD_REMOVE_FOREST")
	result = []
	for city in saspilot._cities(player):
		iRate = city.getCommerceRate(CommerceTypes.COMMERCE_CULTURE)
		iTurnsLeft = _cultureTurnsLeft(city, player)
		if iTurnsLeft >= 0 and iTurnsLeft <= iTurns:
			continue
		outside = []
		chops = []
		chopping = []
		for j in range(1, gc.getNUM_CITY_PLOTS()):
			plot = city.getCityIndexPlot(j)
			if plot is None or plot.isNone() or not plot.isRevealed(iTeam, False):
				continue
			iOwner = plot.getRevealedOwner(iTeam, False)
			if iOwner == player.getID() and iChop >= 0 and plot.canBuild(iChop, player.getID(), False):
				# <!-- custom: A chop a Worker of ours is making there, or one begun and left, is named apart from the forests still free, as the first try-to-win playtest (2026-12-05) asked: the reminder listed every forest as one to chop, those already being chopped included. (Claude code Opus 5.5) -->
				workers = [plot.getUnit(k) for k in range(plot.getNumUnits()) if plot.getUnit(k).getOwner() == player.getID() and plot.getUnit(k).getBuildType() == iChop]
				if workers:
					chopping.append("%d,%d (Worker %d)" % (plot.getX(), plot.getY(), workers[0].getID()))
				elif plot.getBuildProgress(iChop) > 0:
					chopping.append("%d,%d (begun, left)" % (plot.getX(), plot.getY()))
				else:
					chops.append("%d,%d" % (plot.getX(), plot.getY()))
			if iOwner != -1:
				continue
			iBonus = plot.getBonusType(iTeam)
			if iBonus < 0 and sum([plot.getYield(YieldTypes(k)) for k in range(YieldTypes.NUM_YIELD_TYPES)]) < saspilot._heuristics().SHARED_STRONG_YIELD:
				continue
			outside.append("%d,%d%s" % (plot.getX(), plot.getY(), (iBonus >= 0 and " " + gc.getBonusInfo(iBonus).getType()) or ""))
		if not outside:
			continue
		if iTurnsLeft >= 0:
			szWhen = "its borders grow in %d turns at %d culture a turn" % (iTurnsLeft, iRate)
		elif city.getCommerceRateTimes100(CommerceTypes.COMMERCE_CULTURE) > 0:
			szWhen = "its culture has reached its last level, so its borders grow no more"
		else:
			szWhen = "it makes no culture, so its borders never grow"
		# <!-- custom: A culture building already in the queue is named as under way, with the turns left for the one being built now: at turn 43 of the same playtest's redo the reminder fired on Pasargadae while its Monument stood at 23/30, a chop into it just landed, and said nothing of either.
		# Read from the queue, as the buildable list leaves queued buildings out (see _cultureBuildings). (Claude code Opus 5.5) -->
		buildable = cities._cultureBuildings(city)
		queued = []
		for i in range(city.getOrderQueueLength()):
			order = city.getOrderFromQueue(i)
			if order.eOrderType == OrderTypes.ORDER_CONSTRUCT and cities._isCultureBuilding(order.iData1):
				szName = gc.getBuildingInfo(order.iData1).getType()
				if i == 0:
					szName += " (building now, %d turns)" % city.getProductionTurnsLeft()
				else:
					szName += " (queued %d)" % (i + 1)
				queued.append(szName)
		# <!-- custom: A bonus left outside is marked urgent and named first, the user's idea at turn 155 of the Facing Islands playtest (2026-12-10): Yaroslavl's Whale stayed out of reach for 40 turns while this entry read like the ones about plain strong plots. (Claude code Opus 5.5) -->
		bonuses = [szPlot for szPlot in outside if " " in szPlot]
		szText = "%s: %s, leaving outside them: %s; culture buildings it can build: %s" % (city.getName(), szWhen, ", ".join(outside), ", ".join(buildable) or "none yet")
		if bonuses:
			szText = "URGENT, resources out of reach: %s. %s" % (", ".join(bonuses), szText)
		if queued:
			szText += "; in its queue: %s" % ", ".join(queued)
		szText += "; forests it can chop into one: %s" % (", ".join(chops) or "none")
		if chopping:
			szText += "; chops under way: %s" % ", ".join(chopping)
		result.append({"text": szText, "city": city.getID(), "x": city.getX(), "y": city.getY(), "outside": len(outside), "urgent": bool(bonuses), "cultureRate": iRate, "queued": queued, "chopping": chopping})
	return result


def _remindBordersSoon(player, args):
	# <!-- custom: The other side of cultureBorders (the user, turn 58 of the Darius redo): Pasargadae's borders were to grow at turn 60, bringing in the Sheep, the Camel and the roaded Horses, and nothing said to have Workers there that turn; a plot improved the turn it comes inside starts paying at once.
	# Per city whose culture widens its borders within BORDERS_SOON_TURNS: the bonuses of its radius that no one owns as the team last saw them, and our Workers within BORDERS_SOON_WORKER_RANGE plots with what each is doing, so the improvements can be ordered by what the cities need, such as the Horses for Chariots before the Sheep. (Claude code Opus 5.5) -->
	iTeam = player.getTeam()
	iTurns = saspilot._heuristics().BORDERS_SOON_TURNS
	iRange = saspilot._heuristics().BORDERS_SOON_WORKER_RANGE
	workers = [unit for unit in saspilot._units(player) if unit.workRate(True) > 0]
	result = []
	for city in saspilot._cities(player):
		iTurnsLeft = _cultureTurnsLeft(city, player)
		if iTurnsLeft < 0 or iTurnsLeft > iTurns:
			continue
		incoming = []
		for j in range(1, gc.getNUM_CITY_PLOTS()):
			plot = city.getCityIndexPlot(j)
			if plot is None or plot.isNone() or not plot.isRevealed(iTeam, False) or plot.getRevealedOwner(iTeam, False) != -1:
				continue
			iBonus = plot.getBonusType(iTeam)
			if iBonus >= 0:
				incoming.append("%d,%d %s" % (plot.getX(), plot.getY(), gc.getBonusInfo(iBonus).getType()))
		if not incoming:
			continue
		near = []
		for unit in workers:
			# <!-- custom: stepDistance, as the raw coordinate difference missed a Worker one plot away across a wrapping map's seam (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			iDistance = stepDistance(unit.getX(), unit.getY(), city.getX(), city.getY())
			if iDistance <= iRange:
				group = unit.getGroup()
				szDoing = "idle"
				if group.getLengthMissionQueue() > 0:
					eMission = group.getMissionType(0)
					szDoing = eMission == MissionTypes.MISSION_BUILD and gc.getBuildInfo(group.getMissionData1(0)).getType() or gc.getMissionInfo(eMission).getType()
				near.append("%d at %d,%d (%s)" % (unit.getID(), unit.getX(), unit.getY(), szDoing))
		result.append({"text": "%s's borders grow in %d turn(s), bringing in %s; Workers within %d plots: %s; have one there the turn they come in, the improvement the cities need most first" % (city.getName(), iTurnsLeft, ", ".join(incoming), iRange, ", ".join(near) or "none"), "city": city.getID(), "turns": iTurnsLeft, "incoming": incoming, "workersNear": len(near)})
	return result


def _remindLowProduction(player, args):
	# <!-- custom: The user at turn 54 of the 2026-11-19 validation run: Dublin made 2 hammers a turn, so each Archer took 13 turns while the empire had no defender; look at hammer sources such as the Stone or a plains hill.
	# For a city under LOW_PRODUCTION_HAMMERS: the unworked tiles of its radius giving 2 hammers or more now, and the improvements we can build on its own tiles that add hammers (the game's own canBuild and yield change, so other rules are followed), best first. (Claude code Opus 5.5) -->
	iTeam = player.getTeam()
	result = []
	for city in saspilot._cities(player):
		iHammers = city.getYieldRate(YieldTypes.YIELD_PRODUCTION)
		if iHammers >= saspilot._heuristics().LOW_PRODUCTION_HAMMERS:
			continue
		tiles = []
		builds = []
		for j in range(gc.getNUM_CITY_PLOTS()):
			plot = city.getCityIndexPlot(j)
			if plot is None or plot.isNone() or j == 0 or plot.getOwner() != player.getID() or not plot.isRevealed(iTeam, False):
				continue
			iNow = plot.getYield(YieldTypes.YIELD_PRODUCTION)
			if iNow >= saspilot._heuristics().IDLE_TILE_HAMMERS and not city.isWorkingPlot(plot):
				tiles.append((iNow, "%d,%d (%s)" % (plot.getX(), plot.getY(), "/".join([str(plot.getYield(YieldTypes(k))) for k in range(YieldTypes.NUM_YIELD_TYPES)]))))
			for i in range(gc.getNumBuildInfos()):
				iImprovement = gc.getBuildInfo(i).getImprovement()
				if iImprovement < 0 or not plot.canBuild(i, player.getID(), False):
					continue
				iGain = plot.calculateImprovementYieldChange(iImprovement, YieldTypes.YIELD_PRODUCTION, player.getID(), False)
				# <!-- custom: The user, turn 81: improve river plots first, for the extra commerce rivers give in our balance; they sort first and are marked. (Claude code Opus 5.5) -->
				if iGain > 0:
					bRiver = bool(plot.isRiver())
					builds.append((bRiver, iNow + iGain, "%s at %d,%d (%d hammers%s)" % (gc.getBuildInfo(i).getType(), plot.getX(), plot.getY(), iNow + iGain, (bRiver and ", river") or "")))
		tiles.sort()
		tiles.reverse()
		builds.sort()
		builds.reverse()
		if not tiles and not builds:
			continue
		result.append({"text": "%s makes %d hammer(s) a turn; unworked hammer tiles: %s; improvements adding hammers: %s" % (city.getName(), iHammers, ", ".join([text for (n, text) in tiles[:3]]) or "none", ", ".join([text for (r, n, text) in builds[:3]]) or "none"), "city": city.getID(), "hammers": iHammers})
	return result


def _remindWhip(player, args):
	# <!-- custom: The user asked for a slaving plan at turn 54 of the 2026-11-19 validation run: a whip trades a citizen for hammers, which pays most when that citizen could not work well anyway.
	# Named when a hurry that costs population (read from the hurry XML, so other rules are followed) could finish the build with 1 citizen while the city has no happy or health margin left; builds made with food (isFoodProduction) are left out, as they already use the surplus food. (Claude code Opus 5.5) -->
	# <!-- custom: The user, same turn: a whip also pays when the city has lots of food, as food then becomes production without the city stalling, provided happiness allows it.
	# So it is also named when the citizen regrows within WHIP_REGROW_TURNS at the current surplus (the food bar of the current size over the surplus, a slight overestimate as the bar is smaller one size down), unless whip anger is already running in a city with at most one happy face to spare. (Claude code Opus 5.5) -->
	whips = [i for i in range(gc.getNumHurryInfos()) if gc.getHurryInfo(i).getProductionPerPopulation() > 0]
	result = []
	for city in saspilot._cities(player):
		if city.getOrderQueueLength() == 0 or city.isFoodProduction():
			continue
		for iHurry in whips:
			if not city.canHurry(iHurry, False) or city.hurryPopulation(iHurry) != 1:
				continue
			iHappy = city.happyLevel() - city.unhappyLevel(0)
			iHealth = city.goodHealth() - city.badHealth(False)
			iSurplus = city.foodDifference(True)
			iRegrow = -1
			if iSurplus > 0:
				iRegrow = (city.growthThreshold() + iSurplus - 1) / iSurplus
			bCapped = iHappy <= 0 or iHealth <= 0
			bFoodRich = iRegrow >= 0 and iRegrow <= saspilot._heuristics().WHIP_REGROW_TURNS
			if not bCapped and not bFoodRich:
				continue
			# <!-- custom: Whip anger stacks: at turn 65 of the 2026-11-19 validation run this suggested whipping Dublin's Archer at no happy face to spare while the Granary whip's anger still ran 8 turns, which would add a second angry citizen.
			# While anger runs, a city must have more than one happy face to spare. (Claude code Opus 5.5) -->
			if city.getHurryAngerTimer() > 0 and iHappy <= 1:
				continue
			if bCapped:
				szWhy = "no %s to spare, so the city is stalled and growing wastes its +%d food on a citizen who cannot work well: better whip than waste" % ((iHappy <= 0 and "happy face") or "health", iSurplus)
			else:
				szWhy = "the citizen regrows in about %d turn(s) at +%d food, so food becomes production without stalling the city" % (iRegrow, iSurplus)
			# <!-- custom: The user, turn 57 of the 2026-11-19 validation run: a Granary goes well with whipping, as it keeps food after growth so the whipped citizen regrows sooner; "or whatever a mod-mod has", so any building with food kept (getFoodKept) counts. (Claude code Opus 5.5) -->
			if city.getFoodKept() <= 0:
				keepers = [gc.getBuildingInfo(i).getType() for i in range(gc.getNumBuildingInfos()) if gc.getBuildingInfo(i).getFoodKept() > 0 and city.canConstruct(i, False, False, False)]
				if keepers:
					szWhy += "; %s would keep food after growth, so each whip regrows sooner" % " or ".join(keepers)
			result.append({"text": "%s can finish %s by %s for 1 citizen: %s; whip anger now %d turn(s), happy margin %d" % (city.getName(), str(saspilot._orderData(city.getOrderFromQueue(0))), gc.getHurryInfo(iHurry).getType(), szWhy, city.getHurryAngerTimer(), iHappy), "city": city.getID(), "hurry": gc.getHurryInfo(iHurry).getType(), "happyMargin": iHappy, "healthMargin": iHealth, "foodSurplus": iSurplus, "regrowTurns": iRegrow, "hurryAngerTurns": city.getHurryAngerTimer()})
	return result


def _remindStaleMarks(player, args):
	# <!-- custom: The user's idea at turn 71 of the islands replay (2026-11-15), after Rotterdam was founded on its own dot-map site: a city-site mark that has done its job should go, so the map shows only the plan still open. A dot or sign on a plot where one of our cities stands, or within 2 plots of one (the site taken or crowded out); 'mark x= y= clear=1' removes both. What a mark is for cannot be read from it, so other marks, such as a road path, are left to the agent. (Claude code Opus 5.5) -->
	cities = saspilot._cities(player)
	marks = {}
	dotColors = {}
	for dot in saspilot._dotMapCities(player.getID()):
		marks[(dot["x"], dot["y"])] = "dot"
		dotColors[(dot["x"], dot["y"])] = dot["color"]
	engine = CyEngine()
	for i in range(engine.getNumSigns()):
		sign = engine.getSignByIndex(i)
		if int(sign.getPlayerType()) in (-1, player.getID()):
			xy = (sign.getPlot().getX(), sign.getPlot().getY())
			marks[xy] = (marks.has_key(xy) and "dot and sign") or "sign"
	result = []
	for ((x, y), szKind) in marks.items():
		# <!-- custom: A mark inside one of our cities' work areas, asked of each city: the test had copied the fat cross's radius 2 (the user, 2026-11-29). (Claude code Opus 5.5) -->
		near = [(plotDistance(x, y, city.getX(), city.getY()), city.getName()) for city in cities if city.getCityPlotIndex(gc.getMap().plot(x, y)) >= 0]
		if not near:
			continue
		near.sort()
		(iDistance, szCity) = near[0]
		# <!-- custom: A mark on the city itself is kept: the user marks our cities on the dot map to see a planned site's overlap with them (2026-11-19 validation run).
		# A candidate's mark left on the city just founded there is named once, to re-mark it as a city (the contrast colour and its name), as the user asked when Emain Macha was founded at turn 71. (Claude code Opus 5.5) -->
		if iDistance == 0:
			if dotColors.get((x, y)) not in (None, saspilot._contrastColor(player)):
				result.append({"x": x, "y": y, "mark": szKind, "city": szCity, "distance": 0, "text": "%s stands on a site mark: 'mark x=%d y=%d text=%s' re-marks it as our city" % (szCity, x, y, szCity)})
			continue
		szWhy = (iDistance == 0 and "%s stands on it" % szCity) or ("%s is %d plot(s) away" % (szCity, iDistance))
		result.append({"x": x, "y": y, "mark": szKind, "city": szCity, "distance": iDistance, "text": "the %s at %d,%d is done with: %s; 'mark x=%d y=%d clear=1' removes it" % (szKind, x, y, szWhy, x, y)})
	return result


def _remindMarksTaken(player, args):
	# <!-- custom: A city-site mark a rival reaches first: in the first try-to-win playtest (2026-12-05) the Banana around (16,26) was already in Russia's borders and Lakamha was founded 5 plots from Pasargadae, and nothing said so of the marks there; staleMarks names only marks our own cities have done with.
	# Per dot-map mark outside our cities' work areas, not a mark on a city: its plot in a rival's borders, or a rival city whose work area holds it, as the team last saw them (getRevealedOwner, cities revealed to it). (Claude code Opus 5.5) -->
	# <!-- custom: As the team last saw them: a rival city by the owner its plot shows (getRevealedOwner), as the city's revealed flag outlives a capture the team has not seen, and a city on the mark only once revealed, as plot.isCity() also sees one founded since in the fog, which hid the warning (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	iTeam = player.getTeam()
	ours = saspilot._cities(player)
	rivals = []
	for iOther in range(gc.getMAX_PLAYERS()):
		if not gc.getPlayer(iOther).isAlive():
			continue
		for city in saspilot._cities(gc.getPlayer(iOther)):
			iShown = city.plot().getRevealedOwner(iTeam, False)
			if city.isRevealed(iTeam, False) and iShown >= 0 and gc.getPlayer(iShown).getTeam() != iTeam:
				rivals.append((city, iShown))
	result = []
	for dot in saspilot._dotMapCities(player.getID()):
		plot = gc.getMap().plot(dot["x"], dot["y"])
		if plot.isCity() and plot.getPlotCity().isRevealed(iTeam, False):
			continue
		if [city for city in ours if city.getCityPlotIndex(plot) >= 0]:
			continue
		reasons = []
		iOwner = plot.getRevealedOwner(iTeam, False)
		if iOwner >= 0 and gc.getPlayer(iOwner).getTeam() != iTeam:
			reasons.append("its plot is in %s's borders" % gc.getPlayer(iOwner).getName())
		for (city, iShown) in rivals:
			if city.getCityPlotIndex(plot) >= 0:
				reasons.append("%s's %s at %d,%d, %d plot(s) away, has it in its work area" % (gc.getPlayer(iShown).getName(), city.getName(), city.getX(), city.getY(), plotDistance(dot["x"], dot["y"], city.getX(), city.getY())))
		if reasons:
			result.append({"x": dot["x"], "y": dot["y"], "text": "the site marked at %d,%d is reached by a rival: %s; 'mark x=%d y=%d clear=1' removes the mark" % (dot["x"], dot["y"], "; ".join(reasons), dot["x"], dot["y"])})
	return result


def _remindSpareBonuses(player, args):
	# <!-- custom: At turn 158 of the Facing Islands playtest (2026-12-10) every city had 5 to 12 happy faces to spare and five met leaders would import our Sugar, yet nothing pointed it out and the agent sold none (the user's catch).
	# Read from 'bonustrade' (the Foreign Advisor's Bonuses tab): a resource with a second copy, which gives nothing more, or a single happiness or health copy, with our cities' lowest margin of that kind so the agent weighs the loss; the leaders' gold is their overall cap, not a price. (Claude code Opus 5.5) -->
	# <!-- custom: Codex's review found two gaps in the first version: a Market-type building adds to a luxury's happiness in its city, so the base value understated the loss, and a corporation's output can depend on its input copies.
	# So each city's own effect of the resource is taken, base plus its buildings' bonus changes, and a resource a corporation of ours consumes is named as such. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	result = []
	domestic = _domesticCities(player, args)
	if not domestic:
		return result
	byId = dict([(row["id"], row) for row in domestic])
	ourCities = [city for city in saspilot._cities(player) if byId.has_key(city.getID())]
	iNumPrereqs = SASCurrentDefines.getInt("NUM_CORPORATION_PREREQ_BONUSES")
	for entry in saspilot._command("bonustrade")({"player": player.getID(), "fog": args.get("fog")})["ours"]:
		if not entry["importers"]:
			continue
		iBonus = getInfoTypeOrFail(entry["bonus"])
		info = gc.getBonusInfo(iBonus)
		buyers = ", ".join(["%s (overall cap %s gold a turn)" % (importer["name"], importer.get("leaderMaxGoldPerTurn")) for importer in entry["importers"]])
		corporations = []
		for iCorporation in range(gc.getNumCorporationInfos()):
			if iBonus in [gc.getCorporationInfo(iCorporation).getPrereqBonus(k) for k in range(iNumPrereqs)] and len([1 for city in ourCities if city.isHasCorporation(iCorporation)]) > 0:
				corporations.append(gc.getCorporationInfo(iCorporation).getType())
		szCorporations = ""
		if corporations:
			szCorporations = "; our corporation(s) %s consume it, their output following the copies" % ", ".join(corporations)
		if entry["spare"]:
			result.append({"text": "%s: we have %d, a copy beyond the first gives no more happiness or health%s; would import it: %s" % (entry["bonus"], entry["have"], szCorporations, buyers), "bonus": entry["bonus"], "have": entry["have"], "importers": len(entry["importers"])})
			continue
		for (szKind, iBase, szMargin, szGetter) in (("happy face(s)", info.getHappiness(), "happyMargin", "getBonusHappinessChanges"), ("health", info.getHealth(), "healthMargin", "getBonusHealthChanges")):
			if iBase <= 0:
				continue
			iLowestAfter = None
			for city in ourCities:
				iEffect = iBase
				for iBuilding in range(gc.getNumBuildingInfos()):
					iChange = getattr(gc.getBuildingInfo(iBuilding), szGetter)(iBonus)
					if iChange != 0 and city.getNumActiveBuilding(iBuilding) > 0:
						iEffect += iChange * city.getNumActiveBuilding(iBuilding)
				iAfter = byId[city.getID()][szMargin] - iEffect
				if iLowestAfter is None or iAfter < iLowestAfter:
					iLowestAfter = iAfter
			if iLowestAfter is not None and iLowestAfter >= 0:
				result.append({"text": "%s: our only copy; without it our cities' lowest %s margin would be %d, counting each city's buildings that add to it (the culture slider's share falls if the slider drops)%s; would import it: %s" % (entry["bonus"], szKind, iLowestAfter, szCorporations, buyers), "bonus": entry["bonus"], "have": entry["have"], "importers": len(entry["importers"]), "lowestAfter": iLowestAfter})
			break
	return result


def _remindProcessWithBuilds(player, args):
	# <!-- custom: In the same playtest three cities sat on Wealth for turns while a University, a Grocer and a Theatre were open to them, as the agent's refill list fell back on it; this names the quickest buildings open to such a city. (Claude code Opus 5.5) -->
	result = []
	for city in saspilot._cities(player):
		if not city.isProductionProcess():
			continue
		openBuildings = []
		for iBuilding in range(gc.getNumBuildingInfos()):
			if city.canConstruct(iBuilding, False, False, False):
				openBuildings.append((city.getBuildingProductionTurnsLeft(iBuilding, 0), gc.getBuildingInfo(iBuilding).getType()))
		if not openBuildings:
			continue
		openBuildings.sort()
		szOpen = ", ".join(["%s (%d turns)" % (szType, iTurns) for (iTurns, szType) in openBuildings[:saspilot._heuristics().PROCESS_OPEN_BUILDINGS]])
		result.append({"text": "%s builds %s while %d building(s) are open to it, quickest: %s" % (city.getName(), gc.getProcessInfo(city.getProductionProcess()).getType(), len(openBuildings), szOpen), "city": city.getID(), "x": city.getX(), "y": city.getY(), "open": len(openBuildings)})
	return result


def _remindReview(player, args):
	# <!-- custom: The user's idea at turn 150 of the Facing Islands playtest (2026-12-10): the agent had not read the Foreign Advisor's techs all game, only waited for reminders, and found then that the rivals' lead was in techs it could not buy and that four of its five cities had never reached their full borders.
	# So every REVIEW_EVERY_T turns this states, from the collectors, what to look at whether or not another check fired: techs to buy and who holds them, techs nobody met has, each city's margins and build, and the reminder entries shown many turns in a row. (Claude code Opus 5.5) -->
	iTurn = gc.getGame().getGameTurn()
	if iTurn % saspilot._heuristics().REVIEW_EVERY_T != 0:
		return []
	market = _techMarket(player, args)
	buy = []
	for wanted in market["wanted"]:
		sellers = [holder["name"] for holder in wanted["holders"] if holder["canTrade"] and holder.get("denial") is None and holder.get("willTalk")]
		if sellers:
			buy.append("%s (%s)" % (wanted["tech"], ", ".join(sellers)))
	cities = ["%s pop %d happy %+d health %+d builds %s" % (city["name"], city["population"], city["happyMargin"], city["healthMargin"], city.get("producing")) for city in _domesticCities(player, args)]
	longShown = ["%s (since turn %d)" % (szText, iSince) for (szText, iSince) in _longShown.get(player.getID(), []) if iTurn - iSince >= saspilot._heuristics().REVIEW_LONG_SHOWN_T]
	szText = "turn %d review: techs a met leader would trade us: %s; techs with no known holder among met civs: %s; cities: %s; reminders shown %d+ turns in a row: %s" % (iTurn, ", ".join(buy) or "none", ", ".join([row["tech"] for row in market["nobodyHas"]]) or "none", "; ".join(cities), saspilot._heuristics().REVIEW_LONG_SHOWN_T, ", ".join(longShown) or "none")
	return [{"text": szText, "buy": len(buy), "nobodyHas": len(market["nobodyHas"]), "longShown": len(longShown)}]


_REMINDER_CHECKS = (
	("enemiesNear", _remindEnemiesNear),
	("huts", _remindHuts),
	("waterScouting", _remindWaterScouting),
	("fogBusting", _remindFogBusting),
	("idleGarrison", _remindIdleGarrison),
	("exposed", _remindExposed),
	("scoutBeforeFounding", _remindScoutBeforeFounding),
	("research", _remindResearch),
	("cities", _remindCities),
	("wounded", _remindWounded),
	("gold", _remindGold),
	("trades", _remindTrades),
	("screens", _remindScreens),
	("losses", _remindLosses),
	("unfinished", _remindUnfinished),
	("exports", _remindExports),
	("unimproved", _remindUnimproved),
	("sleepingWorkers", _remindSleepingWorkers),
	("idleImprovements", _remindIdleImprovements),
	("sharedBonuses", _remindSharedBonuses),
	("expansionSupport", _remindExpansionSupport),
	("homeUnknown", _remindHomeUnknown),
	("happyHealth", _remindHappyHealth),
	("lowProduction", _remindLowProduction),
	("borderPressure", _remindBorderPressure),
	("cultureBorders", _remindCultureBorders),
	("bordersSoon", _remindBordersSoon),
	("sitesChanged", _remindSitesChanged),
	("whip", _remindWhip),
	("staleMarks", _remindStaleMarks),
	("marksTaken", _remindMarksTaken),
	("rivalMoods", _remindRivalMoods),
	("spareBonuses", _remindSpareBonuses),
	("processWithBuilds", _remindProcessWithBuilds),
)


_HELP["reminders"] = (
	"What a player would want pointed out, beyond what 'todo' says must be decided before the turn ends: no ship exploring while teams are unmet and seen water borders the unknown (waterScouting), unowned land of our landmass out of sight where Barbarians can spawn, with a plot to watch it from (fogBusting), no research, an empty build queue, a starving or angry city, a city growing within 5 turns past its happy or healthy limit, a wounded unit outside our borders, gold that runs out within ten turns at the current rate, and techs we could trade to a met player now.",
	"Enemy units in sight within 4 plots of a city of ours, where they stand, and the units that defend it (enemiesNear).",
	"Our research when a met civ would sell it, or when it has no case: no resource of ours, no buyer, no need met (research).",
	"A Settler queued or out while Workers number fewer than 2 per city less 1 or a city has no defender (expansionSupport).",
	"Land still unknown within 6 plots of a city, by direction (homeUnknown).",
	"A city with 1 or less to spare in happiness or health: the limit binding first, trait effects, our resources of the other kind to trade away, met civs exporting what we lack and linked trade networks (happyHealth).",
	"A city making fewer than 3 hammers a turn, with its best unworked hammer tiles and the improvements on its tiles that would add hammers (lowProduction).",
	"A city's strong plots (a bonus or 4+ yield) that a rival owns or whose rival culture reaches 70% of ours, with the city's culture rate and the culture buildings it can build (borderPressure).",
	"A city whose culture would not widen its borders within CULTURE_BORDERS_TURNS, with the unowned strong plots of its radius left outside, its culture buildings and the forests it could chop into one, apart from those already in its queue or being chopped (cultureBorders).",
	"A city-site mark outside our cities' work areas that a rival reaches: its plot in their borders, or in the work area of a rival city we have seen (marksTaken).",
	"A city whose borders grow within BORDERS_SOON_TURNS, with the unowned bonuses of its radius coming inside and our Workers within BORDERS_SOON_WORKER_RANGE plots and what each does, so one is there the turn they come in (bordersSoon).",
	"A change since the last call in the 12 best city sites' priority, food, unknown plots or strong plots shared, or a site new or gone, as fog, resources, borders, wars and cities founded or destroyed all move them (sitesChanged, which the first call only records).",
	"A build a 1-citizen whip could finish in a city with no happy or health margin left (stalled, so growing wastes food) or whose citizen regrows within 6 turns, unless whip anger runs with at most one happy face to spare (whip).",
	"A resource with a second copy, or a single happiness or health copy with our cities' lowest margin of that kind, that met leaders would import, from 'bonustrade' (spareBonuses).",
	"A city on Wealth, Research or Culture while buildings are open to it, with the quickest (processWithBuilds).",
	"Every REVIEW_EVERY_T turns, a review from the collectors: techs a met leader would trade us and who holds them, techs no met civ has, each city's happy and health margins and build, and the entries shown REVIEW_LONG_SHOWN_T or more turns in a row (review).",
	"Each entry has its check, a text, the thing it is about and shownSinceTurn, the turn since which it has been shown without a break.",
	"cultureBorders marks an entry urgent when a resource is left outside.",
	"Only what the player's own screens show.",
	"A food bonus two or more of our cities reach, worked by none or by a city with more food than another that reaches it, comes with the 'work' click that moves it (sharedBonuses).",
	"A met rival whose attitude, the techs and resources it would trade, or the resources we could offer it (last copies marked) changed since the last call (rivalMoods, which the first call states for each).",
	"mute=CHECK silences a check for the session, mute=CHECK@x,y one entry by its plot.",
	"unmute=CHECK, CHECK@x,y or all lifts it.",
	"The muted list comes with each reply.",
	"args: player, mute, unmute.",
)


def cmd_reminders(args):
	player = gc.getPlayer(saspilot._playerId(args))
	saspilot._requireOwnTeamUnderFog(args, player, "reminders")
	# <!-- custom: mute and unmute, the user's idea (2026-11-15): an agent that has weighed a reminder can silence it, a whole check (mute=fogBusting) or one entry (mute=sharedBonuses@100,27, by the entry's plot), for the rest of the session; unmute=all lifts every one. The muted list comes back with each reply, so nothing is hidden unawares. (Claude code Opus 5.5) -->
	muted = saspilot._state.setdefault("mutedReminders", {})
	if args.get("mute"):
		muted[str(args["mute"])] = True
	if args.get("unmute"):
		# <!-- custom: sas-ci-string-compare-exemption: The mailbox protocol accepts stable command and argument keys. (GPT-6.2-Sol) -->
		if str(args["unmute"]) == "all":
			muted.clear()
		elif muted.has_key(str(args["unmute"])):
			del muted[str(args["unmute"])]
	result = []
	iMuted = 0
	_techMarketOfPass.clear()
	_domesticOfPass.clear()
	for (szCheck, check) in _REMINDER_CHECKS:
		if muted.has_key(szCheck):
			continue
		for entry in check(player, args):
			entry["check"] = szCheck
			if entry.has_key("x") and entry.has_key("y") and muted.has_key("%s@%d,%d" % (szCheck, entry["x"], entry["y"])):
				iMuted += 1
				continue
			result.append(entry)
	# <!-- custom: Each entry carries the turn since which it has been shown without a break, so the review can list what has been left standing (the Whale outside Yaroslavl' for 40 turns in the Facing Islands playtest); an entry not shown in a call starts over.
	# Codex's review of the first version: keyed by check and subject alone, a city's new problem took the date of an older, different one, and the dates survived loads and other players' views; so the key adds the entry's own field names, which differ between kinds of issue, the dates are kept per player and cleared when the game turn goes back, as after loading an earlier save, and the review runs after this update. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	iTurn = gc.getGame().getGameTurn()
	allShown = saspilot._state.setdefault("reminderShownSince", {})
	if iTurn < saspilot._state.get("reminderShownTurn", -1):
		allShown.clear()
	saspilot._state["reminderShownTurn"] = iTurn
	shownSince = allShown.setdefault(player.getID(), {})
	seen = {}
	longShown = []
	for entry in result:
		szKey = "%s|%s" % (entry["check"], ",".join([szField for szField in sorted(entry.keys()) if szField not in ("text", "check")]))
		for szField in ("city", "bonus", "player", "unit", "tech"):
			if entry.has_key(szField):
				szKey += ":%s" % entry[szField]
				break
		else:
			if entry.has_key("x") and entry.has_key("y"):
				szKey += "@%d,%d" % (entry["x"], entry["y"])
		seen[szKey] = shownSince.get(szKey, iTurn)
		entry["shownSinceTurn"] = seen[szKey]
		longShown.append(("%s: %s" % (entry["check"], entry["text"][:80]), seen[szKey]))
	shownSince.clear()
	shownSince.update(seen)
	_longShown[player.getID()] = longShown
	if not muted.has_key("review"):
		for entry in _remindReview(player, args):
			entry["check"] = "review"
			result.append(entry)
	return {"reminders": result, "muted": muted.keys(), "mutedEntriesLeftOut": iMuted}


_HELP["endturn"] = (
	"End the active player's turn, as the End Turn button does once nothing waits for orders.",
	"Refused while research is unset (with a city and a tech to research) or a city builds nothing, unless anyway=1. What else waits is reported under 'skipped'.",
	"args: anyway.",
)


def cmd_endturn(args):
	player = gc.getPlayer(saspilot._activePlayerId())
	if not player.isTurnActive():
		raise ValueError("it is not the active player's turn")
	# <!-- custom: In the fog-on playthrough (2026-11-13) three turns ended with no research set, as 'endturn' said nothing about what still waited.
	# It still ends the turn, as Ctrl+Enter does in the window, but reports in 'skipped' what 'todo' listed, so a caller sees what it left. (Claude code Opus 5.5) -->
	# <!-- custom: Moctezuma's war declaration at turn 148 stayed open on the diplomacy screen while three 'endturn' calls went through, each reporting it under 'skipped' (2026-11-13); in the window that screen covers the End Turn button until it is answered, so 'endturn' refuses as well. (Claude code Opus 5.5) -->
	if saspilot._diploState()["open"]:
		# <!-- custom: The refusal carries the screen's leader, comment and replies with a screen token, so its options are seen once and answered at once: at Sitting Bull's first contact (Continents game, turn 32, 2026-11-19) it said only "see 'diplo'", and the user suggested checking the options at every meeting. (Claude code Opus 5.5) -->
		screen = saspilot._command("diplo")({})
		szReplies = "; ".join(["%d %s" % (reply["n"], reply["comment"]) for reply in screen["replies"]])
		raise ValueError(("a diplomacy screen waits for an answer: %s (player %d), %s; replies: %s; answer with 'reply n=N screen=%d'" % (screen["whoName"], screen["who"], screen["aiComment"], szReplies, screen["screen"])).encode("ascii", "replace"))
	# <!-- custom: A contact SASPilot queued opens on later frames, so an 'endturn' right after it could slip past the check above (Codex's review); refused as 'menu' does. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if saspilot._pendingContact() is not None:
		raise ValueError("a contact is queued and its screen has not opened yet; read 'diplo' once it does")
	skipped = cmd_todo({})
	del skipped["turnActive"]
	for key in skipped.keys():
		if not skipped[key]:
			del skipped[key]
	# <!-- custom: Refused since 2026-12-05 while research or a city's build queue is empty and could be set, unless anyway=1: reporting them under 'skipped' left reading the reply to the agent, who in the first try-to-win playtest ended turn 4 without reading its replies; the user asked for the safer default.
	# Research counts only with a city to research for and a tech it can research; other waits (idle units, popups) are still only reported, as 'endturn --turns' stops for them. (Claude code Opus 5.5) -->
	if not args.get("anyway"):
		waiting = []
		if skipped.get("needsResearch") and player.getNumCities() > 0 and [1 for iTech in range(gc.getNumTechInfos()) if player.canResearch(iTech, False)]:
			waiting.append("no research chosen ('research tech=')")
		for city in skipped.get("idleCities", []):
			waiting.append("%s builds nothing ('produce city=%s item=')" % (city["name"], city["name"]))
		if waiting:
			raise ValueError(("not ended: %s; set them, or pass anyway=1 to end the turn as Ctrl+Enter does" % "; ".join(waiting)).encode("ascii", "replace"))
	CyMessageControl().sendTurnComplete()
	return {"gameTurn": gc.getGame().getGameTurn(), "skipped": skipped}


_HELP["turn"] = (
	"What a person sees at the start of a turn: turn and year, what waits for orders (as 'todo') and the messages since the previous turn (as 'messages').",
	"'SASPilotClient.py endturn' prints it for the new turn.",
	"args: player.",
)


def cmd_turn(args):
	# <!-- custom: Playing turn by turn took 'endturn', 'todo' and 'messages' each time (fog-on playthrough, 2026-11-13); one request gives the three, as the window shows them together when a turn starts. (Claude code Opus 5.5) -->
	game = gc.getGame()
	# <!-- custom: Messages are stamped with the turn they were made in, and those made as a turn starts carry that turn, so "Pacal II will trade Agriculture, Mysticism" showed in the digests of turns 41 and 42 (fog-on playthrough, 2026-11-13).
	# The digest now leaves out messages it already showed; 'messages' itself still lists everything since the turn asked for. (Claude code Opus 5.5) -->
	# <!-- custom: Kept per load: the memory survived loading a save, so replaying the turn-115 sequence a second time in the same client gave a turn-116 digest without its four messages, already shown in the first run's game (2026-11-13). (Claude code Opus 5.5) -->
	if saspilot._state.get("turnMessagesLoad") != saspilot._state.get("loads"):
		saspilot._state["turnMessagesShown"] = {}
		saspilot._state["turnMessagesLoad"] = saspilot._state.get("loads")
	shown = saspilot._state.setdefault("turnMessagesShown", {})
	iPlayer = saspilot._playerId(args)
	seen = shown.get(iPlayer, [])
	messages = []
	for message in cmd_messages(args):
		key = (message["turn"], message["text"], message["x"], message["y"])
		if key not in seen:
			messages.append(message)
	shown[iPlayer] = [(message["turn"], message["text"], message["x"], message["y"]) for message in cmd_messages({"player": iPlayer, "since": game.getGameTurn() - 2})]
	result = {"gameTurn": game.getGameTurn(), "gameYear": game.getGameTurnYear(), "messages": messages}
	if iPlayer == game.getActivePlayer() and hasattr(game, "getSASPilotPathJson"):
		result["notices"] = _takeNotices()
	result["todo"] = cmd_todo(args)
	# <!-- custom: The reminders come with every turn's digest, so an agent ending turns sees them without asking (the user, 2026-11-14). (Claude code Opus 5.5) -->
	result["reminders"] = cmd_reminders(args)["reminders"]
	# <!-- custom: The scoreboard's power ratios in every turn's digest: the user advised watching military power every turn, as it decides much of the game and our rivals' ratios fell from 1.2-2.2 to 0.9-1.5 times ours over turns 90 to 106 of the turn-0 game (2026-11-14).
	# Per met player whose ratio the scoreboard shows (canSeeDemographics), their power against ours in per mille, as in 'relations'. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._playerId(args))
	iFogTeam = saspilot._fogTeam(args)
	power = []
	if player.getPower() > 0:
		for iOther in range(gc.getMAX_CIV_PLAYERS()):
			other = gc.getPlayer(iOther)
			if iOther == player.getID() or not other.isAlive() or not gc.getTeam(player.getTeam()).isHasMet(other.getTeam()):
				continue
			if iFogTeam < 0 or player.canSeeDemographics(iOther):
				power.append({"player": iOther, "name": other.getName(), "ratioPerMille": other.getPower() * 1000 / player.getPower()})
	result["power"] = power
	return result


def _isNotice(popup):
	# <!-- custom: A held popup that only informs: the "feat" popups of CvAdvisorUtils.py, such as "you have trained your first Archery unit", whose callback only opens an advisor or does nothing.
	# One came at turn 60 of the fog-on playthrough (2026-11-13), listed in 'todo' as waiting while 'answer' could not take it, as it is a Python popup. (Claude code Opus 5.5) -->
	if popup["state"] == "HELD" and popup["onClicked"] == "featAccomplishedOnClickedCallback":
		return True
	# <!-- custom: A plain text popup, such as the Apostolic Palace's election result at turn 138 of the fog-on playthrough (2026-11-13): its only button is OK, and CvDLLButtonPopup::OnOkClicked does nothing for it, so it waited in 'todo' with no button 'answer' could take. (Claude code Opus 5.5) -->
	if popup["state"] == "HELD" and popup["type"] == "BUTTONPOPUP_TEXT":
		return True
	# <!-- custom: The tech splash, era and wonder movie screens only show what happened.
	# The hold lets screens through, and AdvCiv's Minimize Pop-Ups kept them queued until every unit had moved, so twelve had piled up by turn 97 of the fog-on playthrough (2026-11-13); closing one diplomacy screen brought up the Animal Husbandry splash of turn 14.
	# Queued ones are notices; one already on display stays until clicked in the window. (Claude code Opus 5.5) -->
	return popup["state"] == "QUEUED" and popup["type"] == "BUTTONPOPUP_PYTHON_SCREEN" and popup["text"] in _INFO_SCREENS


_INFO_SCREENS = ("showTechSplash", "showEraMovie", "showWonderMovie")


def _closeInfoScreens(bClose=True):
	# <!-- custom: A tech splash on display kept the diplomacy screen from opening at turn 97 of the fog-on playthrough (2026-11-13): 'contact' opened nothing until it was closed, and a tech traded right after showed its splash at once.
	# These screens only inform, so close one on display as its Continue or OK button does, by hiding it under the name it was shown with (CvTechSplashScreen.py, CvWonderMovieScreen.py, CvEraMovieScreen.py), and report it as a notice. (Claude code Opus 5.5) -->
	closed = []
	splash = CvScreensInterface.techSplashScreen
	if getattr(splash, "iTech", None) is not None and splash.getScreen().isActive():
		closed.append(u"Tech screen: %s" % saspilot._typeOrNone(gc.getTechInfo, splash.iTech))
		if bClose:
			splash.getScreen().hideScreen()
	wonder = CvScreensInterface.wonderMovie
	if getattr(wonder, "iWonderId", None) is not None:
		screen = CyGInterfaceScreen("WonderMovieScreen" + str(wonder.iWonderId), CvScreenEnums.WONDER_MOVIE_SCREEN)
		if screen.isActive():
			closed.append(u"Wonder or religion movie: %d" % wonder.iWonderId)
			if bClose:
				screen.hideScreen()
	for iEra in range(gc.getNumEraInfos()):
		screen = CyGInterfaceScreen("EraMovieScreen" + str(iEra), CvScreenEnums.ERA_MOVIE_SCREEN)
		if screen.isActive():
			closed.append(u"Era movie: %s" % gc.getEraInfo(iEra).getType())
			if bClose:
				screen.hideScreen()
	return closed


def _noticeText(popup):
	# <!-- custom: A feat's own text; for an info screen, what it was about, from the data the DLL (CvTeam.cpp, CvPlayer.cpp) and CvEventManager.py give it. (Claude code Opus 5.5) -->
	szText = popup["text"]
	if szText == "showTechSplash":
		return u"Tech screen: %s" % saspilot._typeOrNone(gc.getTechInfo, popup["data1"])
	if szText == "showEraMovie":
		return u"Era movie: %s" % saspilot._typeOrNone(gc.getEraInfo, popup["data1"])
	if szText == "showWonderMovie":
		# <!-- custom: data3 is 0 for a wonder, 1 for a religion founded and 2 for a project (CvEventManager.py).
		# The first version read every one as a building, and the Hinduism movie came out as "Wonder movie: BUILDING_CITY_CENTER". (Claude code Opus 5.5) -->
		if popup["data3"] == 1:
			return u"Religion movie: %s" % saspilot._typeOrNone(gc.getReligionInfo, popup["data1"])
		if popup["data3"] == 2:
			return u"Project movie: %s" % saspilot._typeOrNone(gc.getProjectInfo, popup["data1"])
		return u"Wonder movie: %s" % saspilot._typeOrNone(gc.getBuildingInfo, popup["data1"])
	return saspilot._plainText(szText)


def _takeNotices():
	# <!-- custom: Gives each notice's text once and drops it, as a person reads it and clicks OK. (Claude code Opus 5.5) -->
	# <!-- custom: Dropped one by one with dropSASPilotPopup: a held notice by its ID, a queued one by type, data1, data3 and text.
	# The first version went through closeSASPilotPopups, which matches only type and data1 and runs killAll, and killAll recalls and relaunches the popups on display (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	notices = _closeInfoScreens()
	for popup in saspilot._popups():
		if not _isNotice(popup):
			continue
		if saspilot._popupGame().dropSASPilotPopup(popup["id"], int(saspilot._enum(ButtonPopupTypes, popup["type"])), popup["data1"], popup["data3"], popup["text"]):
			notices.append(_noticeText(popup))
	return notices


_HELP["popups"] = (
	"The active player's popups.",
	"HELD ones were kept from the window while SASPilot drives and can be answered by their id.",
	"DISPLAYED and QUEUED ones are in the window.",
	"Each has state, id (-1 unless held), type (BUTTONPOPUP_ name), data1-3, flags, options, buttons (the ones 'answer' takes now, by number and name) and text.",
	"args: held (optional, 1 or 0, to switch holding on or off first; switching it off hands the held popups back to the window, and the choice holds through later loads).",
)


def cmd_popups(args):
	if args.get("held") is not None:
		saspilot._popupGame().setSASPilotPopupsHeld(bool(args["held"]))
		# <!-- custom: Kept as the policy SASPilot.onLoad follows, so a load does not switch holding back on: run_autoplay.py turns it off before loading a save in a reused client, as popups held during that load would change the autoplay (Codex's review, 2026-12-01). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		saspilot._state["holdPopups"] = bool(args["held"])
	return {"held": saspilot._popupGame().isSASPilotPopupsHeld(), "popups": saspilot._popups()}


_HELP["closepopups"] = (
	"Drop held and queued popups without answering them: all of them, or only one type.",
	"A dropped choice is not made: set production, research and the like by command.",
	"A popup already on display stays until clicked.",
	"args: type (BUTTONPOPUP_ name, optional), data1 (optional, e.g. the city ID).",
)


def cmd_closepopups(args):
	game = saspilot._popupGame()
	iType = -1
	if args.get("type") is not None:
		iType = int(saspilot._enum(ButtonPopupTypes, args["type"]))
	game.closeSASPilotPopups(iType, int(args.get("data1", -1)))
	return saspilot._popups()


_HELP["answer"] = (
	"Answer a held popup as if one of its buttons were clicked.",
	"'popups' lists each held popup's buttons by number and name, such as 0 KEEP and 1 RAZE.",
	"Only the buttons the game would offer now are accepted.",
	"Production and tech are chosen with 'produce' and 'research' instead.",
	"args: id (from 'popups'), button (number or name, default 0), text (edit box).",
)


def cmd_answer(args):
	# <!-- custom: By id rather than list position: Codex's review found a position could name another popup after the list shifted.
	# The DLL prunes and looks the id up again before answering. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iId = int(args["id"])
	popup = None
	for item in saspilot._popups():
		if item["state"] == "HELD" and item["id"] == iId:
			popup = item
	if popup is None:
		raise ValueError("no held popup with id %d; 'popups' lists them" % iId)
	# <!-- custom: A table of each type's highest button stood here; it accepted raze button 1 when the city could not be razed and button 2 when liberation was not on offer (Codex's review).
	# The DLL now lists the buttons the game would offer, with names, and checks the button again itself, so this only turns a name into its number and explains a refusal. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
	if not popup["buttons"]:
		raise ValueError("'answer' does not take %s yet" % popup["type"])
	# <!-- custom: As the DLL refuses it: a Python popup's callback may change the game on this client only (Codex's review, 2026-12-10). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if saspilot._network() and popup["type"] == "BUTTONPOPUP_PYTHON":
		raise ValueError("in a network game a Python popup is answered in the window, as its callback may change this client's game only")
	button = args.get("button", 0)
	iButton = None
	for item in popup["buttons"]:
		if str(button) == item["name"] or str(button) == str(item["button"]):
			iButton = item["button"]
	if iButton is None:
		raise ValueError("%s is not offered by this %s; its buttons: %s" % (button, popup["type"], ", ".join(["%d %s" % (item["button"], item["name"]) for item in popup["buttons"]])))
	if not saspilot._popupGame().answerSASPilotPopup(iId, iButton, unicode(args.get("text", u""))):
		raise ValueError("the game refused to answer popup %d" % iId)
	return popup
