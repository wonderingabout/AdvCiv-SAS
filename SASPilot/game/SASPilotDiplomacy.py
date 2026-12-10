# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: SASPilotDiplomacy: talking and trading with the other players as a player does: the diplomacy screen ('diplo', 'contact', 'reply'), deals and trades ('deals', 'canceldeal', 'bonustrade', 'trade', 'propose'; 'techs' and 'rivaltechs' moved on to SASPilotTechs.py on 2026-11-28) and the relations between players ('relations', and 'foreigndetails' for the Details tab since 2026-11-29).
# Split from SASPilotCore.py on 2026-11-28, the second part moved out by topic, as Codex (GPT-6.2-Sol) proposed; the helpers other commands share, such as the diplomacy screen's state and _who, stay there and are reached as saspilot.
# SASPilotCore.py loads it from beside itself, again whenever it changes, and adds its commands and help, so commands there that call one of these, such as 'endturn' calling 'diplo', still find it. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *
# <!-- custom: getInfoTypeOrFail finds the reply that marks a trade table of ours, for 'table'. (Claude code Opus 5.5) -->
from SASUtils import getInfoTypeOrFail
# <!-- custom: time stamps a pending contact; SASCurrentDefines, which read PEACE_TREATY_LENGTH for a deal's turns to cancellation, went when CyDeal.turnsToCancel was exposed (2026-11-29). (Claude code Opus 5.5) -->
import time
# <!-- custom: CvScreensInterface reaches the Foreign Advisor, whose collectResourceDealRows 'bonustrade' reads and collectForeignDetailsRows 'foreigndetails'. (Claude code Opus 5.5) -->
import CvScreensInterface

gc = CyGlobalContext()

# <!-- custom: The loader binds the core module before the first command. (Claude code Opus 5.5) -->
saspilot = None

# <!-- custom: This module's command help, which the loader adds to the core module's. (Claude code Opus 5.5) -->
_HELP = {}


# <!-- custom: Why CvPlayer::canContact refuses, for the refusal's text: at turn 387 of the ASOKA save (2026-12-04), 'contact' said only that player 0 cannot contact player 8, a vassal of the Bismarck we fought. (Claude code Opus 5.5) -->
def _whyNoContact(player, other):
	team = gc.getTeam(player.getTeam())
	if not other.isAlive():
		return "dead"
	for iTeam in range(gc.getMAX_CIV_TEAMS()):
		if gc.getTeam(iTeam).isAlive() and gc.getTeam(other.getTeam()).isVassal(TeamTypes(iTeam)):
			if not team.isHasMet(iTeam):
				return "at war with us as the vassal of a civilization not met yet"
			szMaster = gc.getPlayer(gc.getTeam(iTeam).getLeaderID()).getName()
			return "at war with us as a vassal of %s, with whom peace is made instead" % szMaster
		if gc.getTeam(iTeam).isAlive() and team.isVassal(TeamTypes(iTeam)):
			return "at war with us, and our master %s decides on peace" % gc.getPlayer(gc.getTeam(iTeam).getLeaderID()).getName()
	return "at war with us, and the game's rules allow no peace with them"


def _otherAiId(player, value):
	# <!-- custom: The AI a diplomacy command talks to: another living civilization, not human, that the player can contact; shared by 'contact', 'trade' and 'propose'. (Claude code Opus 5.5) -->
	iOther = saspilot._checkedPlayerId(value)
	if iOther >= gc.getMAX_CIV_PLAYERS() or iOther == player.getID() or gc.getPlayer(iOther).isHuman():
		raise ValueError("player %d is not an AI player the active player could contact" % iOther)
	if not player.canContact(iOther):
		# <!-- custom: Without its name, which a player does not know either (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if not gc.getTeam(player.getTeam()).isHasMet(gc.getPlayer(iOther).getTeam()):
			raise ValueError("player %d has not been met" % iOther)
		raise ValueError("%s (player %d) cannot be contacted: %s" % (gc.getPlayer(iOther).getName(), iOther, _whyNoContact(player, gc.getPlayer(iOther))))
	return iOther


_HELP["foreigndetails"] = (
	"The Foreign Diplomacy Advisor's Details tab:",
	"Per living player, ours first, then those met, then the others, whether we have met it.",
	"Its leader, civilization and traits, and its name and civilization's name, the player's own once met and the setup's otherwise.",
	"For one not met, only what the setup reveals (leaderKnown, civKnown: picked not at random, advc.190c).",
	"For one met, its state religion with whether it holds the holy city, its civics, and its favorite civic and religion, or the candidates BUG's detector still weighs, or favoriteCivicUnknown past 5.",
	"The two attitude modifiers the tab's R# and C# columns show, religionAttitude (its state religion shared or not with ours, 0 without one) and favoriteCivicAttitude (its favorite civic while both it and we run it).",
	"Both are null when the active team has not met both players, as BUG's attitude breakdown is then unavailable.",
	"The whole attitude and trade are in 'relations' and 'deals'.",
	"args: player.",
)


def cmd_foreigndetails(args):
	# <!-- custom: Reads CvForeignDiplomacyAdvisor.collectForeignDetailsRows, which the tab draws from (KI#1114's collector rule), added with the tab (2026-11-29): before, a player's traits came from 'settings', which follows the Victory screen's former Settings list, and its civics from 'players'.
	# Under fog only our own team's view and the setup's reveal, as the tab shows; Debug Mode's reveal-all only with fog off, as for 'victory'. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._playerId(args))
	saspilot._requireOwnTeamUnderFog(args, player, "the details table")
	rows = []
	for row in CvScreensInterface.foreignDiplomacyAdvisor.collectForeignDetailsRows(player.getID(), saspilot._revealDebug(args)):
		other = gc.getPlayer(row["player"])
		entry = {"player": row["player"], "met": bool(row["met"]), "leaderKnown": bool(row["leaderKnown"]), "civKnown": bool(row["civKnown"]), "name": row["name"], "civName": row["civName"], "civDescription": row["civDescription"], "civAdjective": row["civAdjective"]}
		entry["leader"] = None
		if row["leaderKnown"]:
			entry["leader"] = gc.getLeaderHeadInfo(other.getLeaderType()).getType()
		entry["civilization"] = None
		if row["civKnown"]:
			entry["civilization"] = gc.getCivilizationInfo(other.getCivilizationType()).getType()
		entry["traits"] = [gc.getTraitInfo(iTrait).getType() for iTrait in row["traits"]]
		if row["met"]:
			entry["stateReligion"] = saspilot._typeOrNone(gc.getReligionInfo, row["stateReligion"])
			entry["holyCity"] = bool(row["holyCity"])
			entry["civics"] = [saspilot._typeOrNone(gc.getCivicInfo, iCivic) for iCivic in row["civics"]]
			if row["player"] != player.getID():
				entry["favoriteCivic"] = saspilot._typeOrNone(gc.getCivicInfo, row["favoriteCivic"])
				entry["favoriteCivicCandidates"] = [gc.getCivicInfo(iCivic).getType() for iCivic in row["favoriteCivicCandidates"]]
				entry["favoriteCivicUnknown"] = bool(row["favoriteCivicUnknown"])
				entry["favoriteReligion"] = saspilot._typeOrNone(gc.getReligionInfo, row["favoriteReligion"])
				# <!-- custom: The R# and C# columns' values, which the collector reads since 2026-11-30, as the tab drew them from its own computation before. (Claude code Opus 5.5) -->
				entry["religionAttitude"] = row["religionAttitude"]
				entry["favoriteCivicAttitude"] = row["favoriteCivicAttitude"]
		rows.append(entry)
	return {"rows": rows}


_HELP["bonustrade"] = (
	"The Foreign Advisor's Bonuses tab:",
	"Our resources with how many we have (spare when more than one) and who would import each.",
	"Per leader met, whether our trade networks connect, the most gold per turn they would pay (when gold trading is open and they will talk), and which resources they would import from us, will export, won't export, and which we do not need (a human leader, who never refuses, is sorted as the tab sorts one).",
	"The running deals' resources they are importing from us and exporting to us, and the net gold per turn they pay us.",
	"A resource sale or swap starts here.",
	"'price' then asks the deal's price.",
	"args: player.",
)


def cmd_bonustrade(args):
	# <!-- custom: The user advised at turn 111 of the turn-0 game (2026-11-14) trading spare resources actively, for gold or what we lack, and pointed to the Foreign Advisor's Bonuses tab and its hover over our resources ("Will import: Augustus (4)" in 1.514_foreign_advisor (2).JPG).
	# The agent had asked four leaders one by one with 'price' and learned only that nobody wanted a Pig.
	# Reads CvForeignTradeAdvisor.collectResourceDealRows (advc.036, advc.073), which the tab draws from: before (2026-11-29) this command copied the tab's tests but not its rule for a human partner, who never denies, so it listed as exports what the tab files under "no need" or "won't export". (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._playerId(args))
	saspilot._requireOwnTeamUnderFog(args, player, "the resource trade table")
	data = CvScreensInterface.foreignTradeAdvisor.collectResourceDealRows(player.getID())
	# <!-- custom: In the tab's order: its surplus row first, which also needs a met partner able to take the resource, then the rest; 'spare' is the count alone, more than one, as the help says (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	ours = []
	for iBonus in [entry[0] for entry in data["surplus"]] + data["nonSurplus"]:
		iCount = player.getNumTradeableBonuses(iBonus)
		ours.append({"bonus": gc.getBonusInfo(iBonus).getType(), "have": iCount, "spare": iCount > 1, "importers": []})
	byBonus = dict([(entry["bonus"], entry) for entry in ours])
	leaders = []
	for row in data["rows"]:
		iOther = row["player"]
		bWillTalk = bool(row["willTalk"])
		# <!-- custom: Named as the tab's headers, from the leader's side like willImport: 'importing' is what they take from us in running deals (Frederick's Rice, for which he pays us 16 a turn at turn 310), 'exporting' what they give us, and paysUsPerTurn the net gold per turn, negative when we pay. (Claude code Opus 5.5) -->
		entry = {"player": iOther, "name": gc.getPlayer(iOther).getName(), "connected": bool(row["connected"]), "willTalk": bWillTalk, "willImport": [], "willExport": [gc.getBonusInfo(i).getType() for i in row["willExport"]], "wontExport": [gc.getBonusInfo(i).getType() for i in row["wontExport"]], "weDontNeed": [gc.getBonusInfo(i).getType() for i in row["noNeed"]], "importing": [gc.getBonusInfo(i).getType() for (i, iDeal) in row["activeExport"]], "exporting": [gc.getBonusInfo(i).getType() for (i, iDeal) in row["activeImport"]], "paysUsPerTurn": row["goldPerTurn"]}
		if row["maxGoldPerTurn"] is not None:
			entry["maxGoldPerTurn"] = row["maxGoldPerTurn"]
		for iBonus in row["willImport"]:
			szBonus = gc.getBonusInfo(iBonus).getType()
			entry["willImport"].append(szBonus)
			# <!-- custom: As the hover lists them: only leaders willing to talk, and with their overall gold-per-turn cap, labelled as such, not a price for this resource, which comes from CvPlayerAI::AI_goldForBonus and is not exposed to Python (Codex's review, round 36). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
			if byBonus.has_key(szBonus) and bWillTalk:
				byBonus[szBonus]["importers"].append({"player": iOther, "name": entry["name"], "leaderMaxGoldPerTurn": entry.get("maxGoldPerTurn")})
		leaders.append(entry)
	return {"ours": ours, "leaders": leaders}


def _dealItems(deal, bFirst):
	if bFirst:
		iLength = deal.getLengthFirstTrades()
	else:
		iLength = deal.getLengthSecondTrades()
	items = []
	for i in range(iLength):
		if bFirst:
			item = deal.getFirstTrade(i)
		else:
			item = deal.getSecondTrade(i)
		if not item:
			continue
		entry = {"item": saspilot._enumName(TradeableItems, item.ItemType), "data": item.iData}
		szWhat = saspilot._tradeDataName(item.ItemType, item.iData)
		if szWhat is not None:
			entry["what"] = szWhat
		saspilot._addTradeTeamName(entry, item.ItemType, item.iData)
		items.append(entry)
	return items


_HELP["deals"] = (
	"The Foreign Advisor's active deals: each running deal of ours, with the leader, the turn it began, what we give and what we get, by item as 'diplo' shows offers.",
	"A resource we export leaves our network: the capital's plot group subtracts it, so 'resources' reads it as unconnected.",
	"args: player.",
)


def cmd_deals(args):
	# <!-- custom: At turn 125 of the turn-0 game (2026-11-14) the mined and roaded Iron diagonal to London read unconnected, and no city could train a Swordsman.
	# The trade network itself connected (two roaded plots, CvPlot::isTradeNetworkConnected); CvPlot::updatePlotGroupBonus subtracts the capital's exports, so a resource given away in a deal reads as missing.
	# SASPilot had no way to list deals, which the Foreign Advisor's Active tab shows a player (CvForeignTradeAdvisor's deal loop). (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._playerId(args))
	iPlayer = player.getID()
	game = gc.getGame()
	deals = []
	for i in range(game.getIndexAfterLastDeal()):
		deal = game.getDeal(i)
		if deal.isNone():
			continue
		if deal.getFirstPlayer() == iPlayer:
			iOther = deal.getSecondPlayer()
			bWeFirst = True
		elif deal.getSecondPlayer() == iPlayer:
			iOther = deal.getFirstPlayer()
			bWeFirst = False
		else:
			continue
		deals.append({"id": deal.getID(), "with": iOther, "name": gc.getPlayer(iOther).getName(), "sinceTurn": deal.getInitialGameTurn(), "turnsToCancel": max(0, _dealTurnsToCancel(deal, iPlayer)), "weGive": _dealItems(deal, bWeFirst), "weGet": _dealItems(deal, not bWeFirst)})
	return {"deals": deals}


def _dealTurnsToCancel(deal, iPlayer):
	# <!-- custom: CvDeal::turnsToCancel itself since 2026-11-29, exposed as CyDeal.turnsToCancel (the collector audit): this had copied the deal's first turn plus PEACE_TREATY_LENGTH, less the current turn, which left out advc.034's shorter disengagement, so for one it could say later than the game (Codex's review, round 37). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if not hasattr(deal, "turnsToCancel"):
		raise ValueError("this DLL predates CyDeal.turnsToCancel; build or install a current one")
	return deal.turnsToCancel(iPlayer)


_HELP["canceldeal"] = (
	"Cancel one of our deals, as the Foreign Advisor's cancel button does: it raises the same confirmation popup, which 'answer' then confirms (button 0) or declines (button 1).",
	"Refused before the game allows it ('deals' gives turnsToCancel).",
	"A master can never cancel a vassal deal, while a voluntary vassal can always leave and a capitulated one once it may revolt.",
	"args: deal (ID from 'deals').",
)


def cmd_canceldeal(args):
	# <!-- custom: Our only Iron went to Gilgamesh inside a Pig sale at turn 118 of the turn-0 game (2026-11-14), and SASPilot could not cancel a deal.
	# CvDLLWidgetData::doDealKill tests CvDeal::isCancelable, then raises BUTTONPOPUP_DEAL_CANCELED, whose Yes sends the kill as a network message. (Claude code Opus 5.5) -->
	# <!-- custom: isCancelable itself since 2026-11-29 (CyDeal.isCancelable), as the window tests it; before, its turn rule was copied here. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._activePlayerId())
	iDeal = int(args["deal"])
	deal = gc.getGame().getDeal(iDeal)
	if deal is None or deal.isNone() or player.getID() not in (deal.getFirstPlayer(), deal.getSecondPlayer()):
		raise ValueError("deal %d is not one of ours; see 'deals'" % iDeal)
	# <!-- custom: Vassal deals were refused here and left to the Foreign Advisor, but its cancel (doDealKill) treats them as any deal, and isCancelable already holds the vassal rules (CvDeal::isUncancelableVassalDeal): the master can never cancel, a voluntary vassal always can, and a capitulated one once it may revolt.
	# So a vassal could not leave through SASPilot (special units playtest, 2026-12-05); isCancelable decides alone now, and with its turns run out a refusal is one of those rules. (Claude code Opus 5.5) -->
	if not deal.isCancelable(player.getID()):
		# <!-- custom: The vassal rules come before the turns, as in CvDeal::isCancelable: a master asking just after a capitulation was first told to wait N turns, though it never may (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		szVassalItems = []
		for bFirst in (True, False):
			for item in _dealItems(deal, bFirst):
				if item["item"] in ("TRADE_VASSAL", "TRADE_SURRENDER"):
					szVassalItems.append(item["item"])
		if szVassalItems:
			eOtherTeam = gc.getPlayer(deal.getSecondPlayer()).getTeam()
			if eOtherTeam == player.getTeam():
				eOtherTeam = gc.getPlayer(deal.getFirstPlayer()).getTeam()
			if gc.getTeam(eOtherTeam).isVassal(player.getTeam()):
				raise ValueError("deal %d makes our vassal, and a master can never cancel a vassal deal" % iDeal)
			if "TRADE_SURRENDER" in szVassalItems:
				raise ValueError("deal %d makes us a capitulated vassal, which can leave only once it may revolt; the Foreign Advisor's hover over the deal gives the conditions" % iDeal)
		raise ValueError("deal %d cannot be cancelled now; the game allows it in %d turns" % (iDeal, max(0, _dealTurnsToCancel(deal, player.getID()))))
	popupInfo = CyPopupInfo()
	popupInfo.setButtonPopupType(ButtonPopupTypes.BUTTONPOPUP_DEAL_CANCELED)
	popupInfo.setData1(iDeal)
	popupInfo.setOption1(False)
	popupInfo.addPopup(player.getID())
	return {"deal": iDeal, "popup": "BUTTONPOPUP_DEAL_CANCELED", "next": "'popups' lists it; 'answer' button 0 cancels the deal, 1 keeps it"}


_HELP["diplo"] = (
	"The diplomacy screen, when an AI has contacted the player or the player has contacted an AI: open, who, the AI's line (aiComment type and text), the numbered replies the screen offers, and the deal on the table.",
	"'reply n= screen=' answers, with this reply's screen number, which 'reply' requires.",
	"args: none.",
)


def cmd_diplo(args):
	# <!-- custom: Seven AI contacts reached SASPilot's player in the 97-turn fog-on game (2026-11-13): tech offers, Open Borders, and Zara Yaqob pressing for Paganism, which refusing can anger.
	# They opened the diplomacy screen in the window, unseen; Moctezuma's first-contact screen was still open at turn 97. (Claude code Opus 5.5) -->
	state = saspilot._diploState()
	if not state["open"]:
		return {"open": False}
	diplo = CyDiplomacy()
	iWho = state["who"]
	result = {"open": True, "screen": saspilot._diploToken(state), "who": iWho, "whoName": gc.getPlayer(iWho).getName(), "aiComment": saspilot._typeOrNone(gc.getDiplomacyInfo, state["aiComment"]), "aiText": saspilot._plainText(state["aiText"]), "aiArgs": [saspilot._plainText(unicode(arg)) for arg in (state.get("aiArgs") or ())]}
	result["replies"] = [{"n": i, "comment": gc.getDiplomacyInfo(response["comment"]).getType(), "data1": response["data1"], "data2": response["data2"], "text": saspilot._plainText(response["text"])} for (i, response) in enumerate(state["responses"])]
	result["theyOffer"] = saspilot._diploOffer(False)
	result["weOffer"] = saspilot._diploOffer(True)
	result["atWar"] = bool(diplo.atWar())
	# <!-- custom: Which conversation this is, counted as each begins (see CvDiplomacy.SASPilotScreen), so a client sequence such as SASPilotClient.py's 'price' can stop when another leader's screen takes over (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	result["conversation"] = state.get("conversation", 0)
	# <!-- custom: The war reply opens the game's own "are you sure" popup and leaves the screen as it was, so it read as a reply that did nothing (first contact at turn 1, 2026-12-04). (Claude code Opus 5.5) -->
	held = saspilot._command("todo")({}).get("heldPopups")
	if held:
		result["heldPopups"] = held
	return result


_HELP["contact"] = (
	"Open the diplomacy screen with an AI player, as clicking its leader does.",
	"Then 'diplo' shows its greeting and the replies, such as declaring war or asking for peace, and 'reply' answers.",
	"The screen opens on the next frames.",
	"With give= and/or take= (items as on 'propose'), it opens on the trade table with that deal on it, as Ctrl+clicking the leader and clicking the items does.",
	"Not at war, where 'propose' and 'reply comment=OFFER_PEACE' make or ask for a peace deal instead.",
	"'diplo' then lists the replies the table allows, such as Propose, or 'What do you want for this?' (OFFER) when only their side is filled.",
	"With line= it opens with one of the AI's own lines instead, such as DEMAND_TRIBUTE, ASK_FOR_HELP, GIVE_HELP, JOIN_WAR or CIVIC_PRESSURE, whose replies act as they would in play.",
	"That is for tests, and refused in a played role.",
	"For JOIN_WAR and STOP_TRADING, data= is the team they are about.",
	"With tribute=1 it asks our own vassal for a bonus instead, as Alt+clicking its leader does: 'answer' then picks one in the popup, and an AI vassal that refuses is at war with us.",
	"args: with (player ID), give (list), take (list), line, data, tribute.",
)


# <!-- custom: Why 'contact' with items and 'table' refuse at war, and what works instead. (Claude code Opus 5.5) -->
_AT_WAR_TABLE = "at war, the screen cannot be opened on a filled table from here: 'propose' offers a deal, such as give=TRADE_PEACE_TREATY,TRADE_GOLD:500 take=TRADE_PEACE_TREATY, and 'reply comment=OFFER_PEACE' asks their price for peace"
# <!-- custom: In a network game 'propose' is refused, so the refusal there names the way that works (Codex's review, 2026-12-10). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
_AT_WAR_TABLE_NETWORK = "at war, the screen cannot be opened on a filled table from here: contact the leader plainly, then 'reply comment=OFFER_PEACE' asks their price for peace"


def _atWarTable():
	if saspilot._network():
		return _AT_WAR_TABLE_NETWORK
	return _AT_WAR_TABLE


def cmd_contact(args):
	# <!-- custom: A person declares war or asks for peace by talking to a leader; CyPlayer.contact opens that screen (tested at turn 97 of the fog-on playthrough, 2026-11-13), so war and peace go through the screen's own replies instead of commands of their own. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._activePlayerId())
	# <!-- custom: An out-of-range ID would reach GET_PLAYER in the DLL, and a human target is not what the screen is for here (Codex's review); the checks now live in _otherAiId, shared with 'trade' and 'propose'. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	iOther = _otherAiId(player, args["with"])
	if saspilot._diploState()["open"]:
		raise ValueError("a diplomacy screen is already open; see 'diplo'")
	# <!-- custom: One queued contact at a time, so a second cannot replace the first's pending record (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if saspilot._pendingContact() is not None:
		raise ValueError("a contact is already queued; read 'diplo' once its screen opens")
	# <!-- custom: The popup CvDLLWidgetData::doContactCiv opens for a vassal, which reads the real keyboard's Alt, out of a press's reach (2026-12-04). (Claude code Opus 5.5) -->
	if args.get("tribute"):
		if not gc.getTeam(gc.getPlayer(iOther).getTeam()).isVassal(player.getTeam()):
			raise ValueError("%s is not our vassal" % gc.getPlayer(iOther).getName())
		popupInfo = CyPopupInfo()
		popupInfo.setButtonPopupType(ButtonPopupTypes.BUTTONPOPUP_VASSAL_DEMAND_TRIBUTE)
		popupInfo.setData1(iOther)
		popupInfo.addPopup(player.getID())
		return {"popup": "BUTTONPOPUP_VASSAL_DEMAND_TRIBUTE", "with": saspilot._who(iOther)}
	give = saspilot._listOf(args.get("give"))
	take = saspilot._listOf(args.get("take"))
	# <!-- custom: Tests of rare AI lines only, so a game played fairly never gets an offer the AI did not make. (Claude code Opus 5.5) -->
	szLine = str(args.get("line", ""))
	# <!-- custom: line= opens the screen with a line the AI did not say, a test that only single player allows, as its DLL helper refuses network games; a plain contact and give= or take= open this client's screen as the window does, and its replies propose and answer as the EXE syncs them (the user's gap list, 2026-12-10). (Claude code Opus 5.5) -->
	if szLine and saspilot._network():
		raise ValueError("line= is a single-player test; in a network game contact the leader plainly or with give= and take=")
	if szLine and saspilot._state.get("role") not in (None, "all"):
		raise ValueError("line= is for tests, not for a played role")
	if not give and not take and not szLine:
		player.contact(iOther)
		saspilot._state["contactPending"] = (iOther, False, time.clock())
		return {"contacted": saspilot._who(iOther)}
	# <!-- custom: With give= or take=, the screen opens on its trade table with those items on it, as Ctrl+clicking the leader and clicking the items does, so the screen's own replies answer the deal: Propose, and "What would you want?" with the AI's counter-offer, which 'propose' skips (2026-11-13). (Claude code Opus 5.5) -->
	# <!-- custom: At war the queued table never opened: 'contact take=TRADE_PEACE_TREATY' with Bismarck answered table true and showed nothing, at turn 388 of the ASOKA save (rare diplomacy playtest, 2026-12-05).
	# 'table' did the same, and its left-over screen then made the next reply fail in CvDiplomacy.determineResponses (startTrade: "unidentifiable C++ exception"); a contact without it did not. (Claude code Opus 5.5) -->
	if not szLine and gc.getTeam(player.getTeam()).isAtWar(gc.getPlayer(iOther).getTeam()):
		raise ValueError(_atWarTable())
	szWeGive = ",".join([_tradeArg(item, player) for item in give])
	szTheyGive = ",".join([_tradeArg(item, gc.getPlayer(iOther)) for item in take])
	if szLine:
		# <!-- custom: The line by its CIV4DiplomacyInfos row, looked up here: "JOIN_WAR" or "AI_DIPLOCOMMENT_JOIN_WAR" alike, any AI line, and only a row of that exact type, as getInfoTypeForString takes any XML table's type (Codex's review found "COLOR_WHITE" passing as a diplomacy row).
		# The DLL checks only the row's range. See KI#128.12. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if not szLine.startswith("AI_DIPLOCOMMENT_"):
			szLine = "AI_DIPLOCOMMENT_" + szLine
		iLine = saspilot._findOptionalInfoType(szLine)
		if iLine < 0 or iLine >= gc.getNumDiplomacyInfos() or gc.getDiplomacyInfo(iLine).getType() != szLine:
			raise ValueError("no AI diplomacy line %s; the AI lines are the AI_DIPLOCOMMENT_ rows of CIV4DiplomacyInfos.xml" % szLine)
		if not saspilot._saspilotGame("openSASPilotAILine").openSASPilotAILine(player.getID(), iOther, iLine, int(args.get("data", -1)), szWeGive, szTheyGive):
			raise ValueError("player %d cannot open with %s: check the line's name, its data (a third team for JOIN_WAR and STOP_TRADING) and its items" % (iOther, szLine))
	elif not saspilot._saspilotGame("tableSASPilotDeal").tableSASPilotDeal(player.getID(), iOther, szWeGive, szTheyGive):
		raise ValueError("not a deal player %d can put on the table with player %d: %s" % (player.getID(), iOther, _dealRefusal(player, gc.getPlayer(iOther), give, take) or "check the items against 'trade'"))
	saspilot._state["contactPending"] = (iOther, not szLine, time.clock())
	return {"contacted": saspilot._who(iOther), "table": not szLine}


_HELP["reply"] = (
	"Answer the diplomacy screen with one of the replies 'diplo' lists, as clicking it does.",
	"Returns the screen after, which may show a new AI line and replies or be closed.",
	"'screen' is the number 'diplo' gave: a reply to a screen that has changed since is refused.",
	"The war reply first opens a popup to confirm, which 'diplo' lists in heldPopups and 'answer' takes.",
	"comment= names the reply instead of n (USER_DIPLOCOMMENT_ prefix optional), which is safer: the list changes with the table, such as FISH_FOR_DEAL and GIFT when only our side is filled.",
	"args: n, comment, screen.",
)


def cmd_reply(args):
	# <!-- custom: Calls CvDiplomacy.handleUserResponse with the reply's comment and data, the same handler the EXE calls for a click, so war, peace, deals and the screen closing all follow the screen's own rules. (Claude code Opus 5.5) -->
	# <!-- custom: Through CvDiplomacyInterface, the module the EXE calls: BUG extends its handleUserResponse (Assets/Config/init.xml) to send its diplomacy events, which calling CvDiplomacy directly skipped (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	import CvDiplomacyInterface
	state = saspilot._diploState()
	if not state["open"]:
		raise ValueError("no diplomacy screen is open")
	# <!-- custom: Required, as Codex's review found a reply chosen from one 'diplo' could land on a newer screen, such as a second AI contact opening after the first closed; the replies list alone does not tell them apart. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	# <!-- custom: An older number is accepted when that screen showed exactly what this one shows (AI line, replies, both sides of the table): after a counter-offer the EXE refreshes the screen once more, and 'reply' to the screen 'diplo' had just read was refused as stale although nothing had changed (2026-11-13, screen 14 then 15). (Claude code Opus 5.5) -->
	if args.get("screen") is None:
		raise ValueError("screen is required; read 'diplo' for it")
	iScreen = int(args["screen"])
	content = saspilot._screenContent(state)
	if saspilot._state.get("diploSeen", {}).get(iScreen) != content:
		raise ValueError("the screen no longer shows what read %s showed; read 'diplo' again" % iScreen)
	if (("truncated", True),) in [item for side in content[-2:] for item in side]:
		raise ValueError("the deal has more than %d items on a side, too many to check; answer in the window" % saspilot._heuristics().DIPLO_OFFER_MAX_ITEMS)
	# <!-- custom: The screen's partner as well, as Codex's review suggested: the count is per screen this module filled, and the partner is what the EXE shows now. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	if CyDiplomacy().getWhoTradingWith() != state["who"]:
		raise ValueError("the screen is now with player %d, not %d; read 'diplo' again" % (CyDiplomacy().getWhoTradingWith(), state["who"]))
	# <!-- custom: By name too: at turn 128 of the turn-0 game (2026-11-14) the agent sent n=1 meaning "What would make this deal work?", as on a screen with both sides filled, but with only our Pig on the table the screen offers FISH_FOR_DEAL and GIFT, and reply 1 gave the Pig away. A comment names the reply, so a different list refuses instead of picking its neighbour. (Claude code Opus 5.5) -->
	comments = [gc.getDiplomacyInfo(response["comment"]).getType() for response in state["responses"]]
	if args.get("comment") is not None:
		szComment = args["comment"]
		if not szComment.startswith("USER_DIPLOCOMMENT_"):
			szComment = "USER_DIPLOCOMMENT_" + szComment
		if szComment not in comments:
			raise ValueError("%s is not offered; the screen offers %s" % (szComment, ", ".join(comments)))
		# <!-- custom: A name can be offered several times with different data, such as one TARGET_CITY reply per city; the first match was taken silently, and the right n for a later one was refused (Codex's review, round 37).
		# Such a name now needs n, which must name that reply. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		matches = [i for i in range(len(comments)) if comments[i] == szComment]
		if args.get("n") is not None:
			iN = int(args["n"])
			if iN not in matches:
				raise ValueError("n=%s is not %s; %s is reply %s" % (args["n"], szComment, szComment, ", ".join([str(i) for i in matches])))
		elif len(matches) > 1:
			raise ValueError("%s is offered %d times (replies %s, with different data); give n as well" % (szComment, len(matches), ", ".join([str(i) for i in matches])))
		else:
			iN = matches[0]
	else:
		iN = int(args["n"])
	if iN < 0 or iN >= len(state["responses"]):
		raise ValueError("reply %d is not offered; 'diplo' lists %d" % (iN, len(state["responses"])))
	response = state["responses"][iN]
	CvDiplomacyInterface.handleUserResponse((response["comment"], response["data1"], response["data2"]))
	return cmd_diplo({})


_HELP["table"] = (
	"Change the deal on the open trade table, item by item, so it can be bargained as a player does.",
	"Items to add to our side (give=) and theirs (take=), written as on 'propose'.",
	"Not at war, as for 'contact' with items.",
	"Gold already there takes the new amount.",
	"Items to take off (remove=), from whichever side has them.",
	"The table is opened again with the changed deal, so read 'diplo' a moment later for its replies.",
	"args: give (list), take (list), remove (list).",
)


def cmd_table(args):
	# <!-- custom: 'contact give= take=' opens a table with a whole deal on it, but changing one item of it had no command, the gap that kept an agent from bargaining as a player does (the user's list of 2026-12-03).
	# The EXE's own toggle (CvDLLUtilityIFaceBase::sendToggleTradeMessage) was tried first, from the DLL: the item appeared on the table, but getTheirTradeOffer still did not hold it, so a deal could have left it out; one of ours did not even appear.
	# A click in the window is read back, so the table is opened again with the changed deal, as 'contact' opens it: queued before this screen closes, it replaces it at once. (Claude code Opus 5.5) -->
	player = gc.getPlayer(saspilot._activePlayerId())
	state = saspilot._diploState()
	if not state["open"]:
		raise ValueError("no diplomacy screen is open; 'contact give= take=' opens one on its trade table")
	# <!-- custom: Only a table we opened, which offers to clear it: closing an AI's own proposal, demand or greeting would leave it unanswered. (Claude code Opus 5.5) -->
	if getInfoTypeOrFail("USER_DIPLOCOMMENT_NEVERMIND") not in [response["comment"] for response in state["responses"]]:
		raise ValueError("this screen is not a trade table of ours; answer it with 'reply' first")
	other = gc.getPlayer(state["who"])
	# <!-- custom: As for 'contact' with items. (Claude code Opus 5.5) -->
	if gc.getTeam(player.getTeam()).isAtWar(other.getTeam()):
		raise ValueError(_atWarTable())
	diplo = CyDiplomacy()
	golds = (int(TradeableItems.TRADE_GOLD), int(TradeableItems.TRADE_GOLD_PER_TURN))
	sides = []
	give = saspilot._listOf(args.get("give"))
	take = saspilot._listOf(args.get("take"))
	for (giver, bOurs, added) in ((player, True, give), (other, False, take)):
		items = []
		for entry in saspilot._diploOffer(bOurs):
			if entry.has_key("truncated"):
				raise ValueError("the deal has more items on a side than can be read; change it in the window")
			items.append((int(saspilot._enum(TradeableItems, entry["item"])), entry["data"]))
		sides.append([giver, items, added])
	remove = saspilot._listOf(args.get("remove"))
	if not (give or take or remove):
		raise ValueError("give, take or remove is needed")
	# <!-- custom: A city named on one side does not exist for the other player, which raised before the right side was reached, and a city ID can be on both; a name settles that (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	for szItem in remove:
		changed = []
		for side in sides:
			try:
				(iKind, iData) = [int(x) for x in _tradeArg(szItem, side[0]).split(":")]
			except ValueError:
				continue
			kept = [item for item in side[1] if item[0] != iKind or (iKind not in golds and item[1] != iData)]
			if len(kept) < len(side[1]):
				changed.append((side, kept, iKind))
		if not changed:
			raise ValueError("%s is not on the table; 'diplo' lists both sides" % szItem)
		if len(changed) > 1 and changed[0][2] == int(TradeableItems.TRADE_CITIES):
			raise ValueError("both sides have a city %s on the table; give its name instead of its ID" % szItem)
		for (side, kept, iKind) in changed:
			side[1] = kept
	for side in sides:
		for szItem in side[2]:
			item = tuple([int(x) for x in _tradeArg(szItem, side[0]).split(":")])
			side[1] = [kept for kept in side[1] if kept != item and (kept[0] != item[0] or item[0] not in golds)] + [item]
	(szWeGive, szTheyGive) = [",".join(["%d:%d" % item for item in side[1]]) for side in sides]
	# <!-- custom: The last item taken off leaves an empty table, which tableSASPilotDeal refuses; the screen's own reply clears it. (Claude code Opus 5.5) -->
	if not szWeGive and not szTheyGive:
		raise ValueError("that would empty the table; 'reply comment=NEVERMIND' clears it")
	if not saspilot._saspilotGame("tableSASPilotDeal").tableSASPilotDeal(player.getID(), other.getID(), szWeGive, szTheyGive):
		raise ValueError("not a deal player %d can put on the table with player %d: %s" % (player.getID(), other.getID(), _dealRefusal(player, other, give, take) or "check the items against 'trade'"))
	diplo.closeScreen()
	saspilot._state["contactPending"] = (other.getID(), True, time.clock())
	return {"with": saspilot._who(other.getID()), "table": True}


_HELP["trade"] = (
	"The two columns of the diplomacy screen with another player: what each side could put on the table, techsNotOffered (techs they hold and we lack that are off the table, each with why: bTrade off in the XML, a prerequisite we lack, or the game's trade rules), tradeRoutes (whether a route with them can exist: a foreign trade route needs open borders or other free trade, the partner city revealed to us and our trade networks connected, so exploring finds partners), and for each item the other player would not give, the game's reason (DENIAL_ type).",
	"Resource trades follow a stricter rule than trade routes, CvPlayer::canTradeNetworkWith with advc.124: their city must also reach their own capital, given as bonustrade's connected.",
	"Gold is the most each side could give.",
	"tradeRules says per kind of deal whether each side has a tech enabling it (us, them), the techs that do, and whether we could give them (weCanGive) and they us (theyCanGive) such an item at all, the game's own rule: a tech on either side is enough for most kinds, but a game option, a war or a vassal master's tech can still forbid one.",
	"willTalk false: the AI will not open its trade table now, whatever its column lists.",
	"args: with (player ID), player.",
)


def cmd_trade(args):
	# <!-- custom: The AI announced "Pacal II will trade Agriculture, Mysticism" in the fog-on playthrough (2026-11-13), but SASPilot could not see the diplomacy screen's table.
	# These are the same per-item checks the screen makes (canTradeItem, getTradeDenial); proposing a deal is not covered. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	# <!-- custom: Under fog only our own team's table: player= naming a rival read its trade table and contacts (the 2026-11-29 collector audit (KI#1114), Codex's triage). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	saspilot._requireOwnTeamUnderFog(args, player, "trade")
	other = gc.getPlayer(_otherAiId(player, args["with"]))
	# <!-- custom: Which kinds of trade each side's techs allow, and the techs that allow each, read from the XML (CvTechInfo's is*Trading flags) so a mod-mod or other rules are followed: the user asked at turn 73 of the islands replay (2026-11-15), recalling Writing and Currency from BtS.
	# A kind counts when either team has it, as CvPlayer::canTradeItem asks for techs. (Claude code Opus 5.5) -->
	ourTeam = gc.getTeam(player.getTeam())
	theirTeam = gc.getTeam(other.getTeam())
	rules = {}
	kinds = (
		("tech", "isTechTrading", "isTechTrading", TradeableItems.TRADE_TECHNOLOGIES),
		("gold", "isGoldTrading", "isGoldTrading", TradeableItems.TRADE_GOLD),
		("maps", "isMapTrading", "isMapTrading", TradeableItems.TRADE_MAPS),
		("openBorders", "isOpenBordersTrading", "isOpenBordersTrading", TradeableItems.TRADE_OPEN_BORDERS),
		("defensivePact", "isDefensivePactTrading", "isDefensivePactTrading", TradeableItems.TRADE_DEFENSIVE_PACT),
		("permanentAlliance", "isPermanentAllianceTrading", "isPermanentAllianceTrading", TradeableItems.TRADE_PERMANENT_ALLIANCE),
		("vassalState", "isVassalStateTrading", "isVassalStateTrading", TradeableItems.TRADE_VASSAL),
	)
	for (szKind, szTeam, szTech, eItem) in kinds:
		rules[szKind] = {"us": bool(getattr(ourTeam, szTeam)()), "them": bool(getattr(theirTeam, szTeam)()), "enabledBy": [gc.getTechInfo(i).getType() for i in range(gc.getNumTechInfos()) if getattr(gc.getTechInfo(i), szTech)()]}
		# <!-- custom: Whether each side could give the other this kind of item at all, the game's own per-kind rule (CvPlayer::canPossiblyTradeItem): in the first try-to-win playtest (2026-12-05) the agent read "us": false for tech as tech trading being off, while Pacal's Writing was enough.
		# A first fix said allowed when either side had the tech, which Codex's review found wrong under No Tech Trading, for open borders with a team at war and for vassalage, which needs the master's tech; so the DLL decides, per direction. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if hasattr(player, "canPossiblyTradeItem"):
			rules[szKind]["weCanGive"] = bool(player.canPossiblyTradeItem(other.getID(), int(eItem)))
			rules[szKind]["theyCanGive"] = bool(other.canPossiblyTradeItem(player.getID(), int(eItem)))
	# <!-- custom: willTalk, as in 'relations': at war, Ewuare's column listed peace and five cities with no denial, but he answered only "Stop pestering me!"
	# (rare diplomacy playtest, 2026-12-05). (Claude code Opus 5.5) -->
	result = {"we": saspilot.RawJson(saspilot._tradeItemsJson(player, other.getID())), "they": saspilot.RawJson(saspilot._tradeItemsJson(other, player.getID())), "attitude": saspilot._enumName(AttitudeTypes, other.AI_getAttitude(player.getID())), "willTalk": bool(other.isHuman() or other.AI_isWillingToTalk(player.getID())), "tradeRules": rules}
	# <!-- custom: At turn 54 of the 2026-11-19 validation run Cyrus held The Wheel and Construction but 'trade' listed neither, with no reason; the Foreign Advisor's tech tab showed The Wheel has bTrade off in SAS and Construction needs The Wheel first.
	# So each tech they hold, that we lack and that is off the table, comes with why, from the XML flag and our prerequisites, as the advisor shows them (only when we can see their techs). (Claude code Opus 5.5) -->
	if player.canSeeTech(other.getID()):
		offered = saspilot._tradeTechs(other, player.getID())
		notOffered = []
		for iTech in range(gc.getNumTechInfos()):
			if ourTeam.isHasTech(iTech) or not theirTeam.isHasTech(iTech) or iTech in offered:
				continue
			info = gc.getTechInfo(iTech)
			if not info.isTrade():
				szWhy = "not tradeable: bTrade is off in the XML"
			elif not player.canResearch(iTech, False):
				szWhy = "we lack a prerequisite; 'tech type=%s' gives the path" % info.getType()
			else:
				szWhy = "refused by the game's trade rules (CvPlayer::canTradeItem)"
			notOffered.append({"tech": info.getType(), "why": szWhy})
		result["techsNotOffered"] = notOffered
	# <!-- custom: The user at turn 54 of the 2026-11-19 validation run: trade routes depend on exploration.
	# The DLL agrees (CvCity::updateTradeRoutes, CvPlayer::canHaveTradeRoutesWith): a foreign city can be a route partner only with open borders or other free trade, when the city is revealed to us (advc.124), and when our trade networks connect.
	# So each civ's reply says which of these hold: routes allowed at all, its cities we have seen, and those our capital's network reaches. (Claude code Opus 5.5) -->
	capital = player.getCapitalCity()
	seen = [city for city in saspilot._cities(other) if city.isRevealed(player.getTeam(), False)]
	connected = []
	if capital is not None and not capital.isNone():
		connected = [city.getName() for city in seen if capital.plot().isTradeNetworkConnected(city.plot(), player.getTeam())]
	result["tradeRoutes"] = {"allowed": bool(player.canHaveTradeRoutesWith(other.getID())), "openBorders": bool(ourTeam.isOpenBorders(other.getTeam())), "citiesSeen": [city.getName() for city in seen], "connected": connected}
	return result


def _tradeArg(szItem, giver):
	# <!-- custom: An item as "TRADE_KIND" or "TRADE_KIND:data", data being what 'trade' shows under "what" (an XML type or a city name) or a number (gold, a team); turned into the "kind:data" numbers proposeSASPilotDeal reads. (Claude code Opus 5.5) -->
	if ":" in szItem:
		(szKind, szData) = szItem.split(":", 1)
	else:
		(szKind, szData) = (szItem, "0")
	eKind = int(saspilot._enum(TradeableItems, szKind))
	table = saspilot._TRADE_INFO_TABLES.get(eKind)
	if szData.lstrip("-").isdigit():
		iData = int(szData)
	elif eKind == int(TradeableItems.TRADE_CITIES):
		iData = saspilot._city({"city": szData, "player": giver.getID()}).getID()
	elif table is not None:
		iData = saspilot._typedIndex(szData, table[0], getattr(gc, table[1])(), getattr(gc, table[2]))
	else:
		raise ValueError("%s takes a number, not %s" % (szKind, szData))
	return "%d:%d" % (eKind, iData)


_TRADE_ITEMS_WITH_ID = (int(TradeableItems.TRADE_CITIES), int(TradeableItems.TRADE_PEACE), int(TradeableItems.TRADE_WAR), int(TradeableItems.TRADE_EMBARGO))


def _dealRefusal(player, other, give, take):
	# <!-- custom: Both deal commands said only "check the items against 'trade'" when the DLL refused: on 2026-11-22 (JOAO turn-120 save) TECH_FEUDALISM, offered to Huayna Capac at turn 115, had left our list as he got it elsewhere, and the message named neither the item nor why.
	# Names each item missing from its giver's list in 'trade' (the same C++ list), or gold above what the giver can pay; None when every item is listed, as the refusal then has another cause, such as the turn being over. (Claude code Opus 5.5) -->
	missing = []
	for (giver, receiver, items, szSide) in ((player, other, give, "we give"), (other, player, take, "they give")):
		listed = saspilot.fromJson(saspilot._tradeItemsJson(giver, receiver.getID()))
		for szItem in items:
			(iKind, iData) = [int(x) for x in _tradeArg(szItem, giver).split(":")]
			szKind = szItem.split(":")[0]
			rows = [row for row in listed if int(saspilot._enum(TradeableItems, row["item"])) == iKind]
			if szKind in ("TRADE_GOLD", "TRADE_GOLD_PER_TURN"):
				if not rows or iData > rows[0]["data"]:
					missing.append("%s (%s): at most %s" % (szItem, szSide, rows and rows[0]["data"] or 0))
				continue
			if iKind in saspilot._TRADE_INFO_TABLES or iKind in _TRADE_ITEMS_WITH_ID:
				rows = [row for row in rows if row["data"] == iData]
			if not rows:
				missing.append("%s (%s): not tradeable now" % (szItem, szSide))
			elif rows[0].get("denial"):
				missing.append("%s (%s): %s" % (szItem, szSide, rows[0]["denial"]))
	if not missing:
		return None
	return "; ".join(missing)


_HELP["propose"] = (
	"Propose a deal to an AI, as the diplomacy screen's Propose button does: the AI accepts or refuses, and an accepted deal is handed to the game to carry out.",
	"'accepted' is the AI's answer, and the game can still refuse the deal itself, so read the result back.",
	"Not in network games.",
	"Items as on 'trade', e.g. give=[\"TRADE_TECHNOLOGIES:TECH_METAL_CASTING\"] take=[\"TRADE_TECHNOLOGIES:TECH_MYSTICISM\",\"TRADE_OPEN_BORDERS\"].",
	"'data' is a type, a city name, a team or an amount.",
	"A refusal gives no price: 'contact' with the same give= and take= opens the table, where 'diplo' lists the reply that asks the AI what it wants: OFFER when only their side holds items, COMPLETE_DEAL when both do.",
	"A refused deal can still come as the AI's own counter-offer, which it accepts: 'SASPilotClient.py price ... accept=1' asks and accepts it, as Mao's Construction for our Seafaring did after two refused proposals. A refusal's tryCounterOffer says so.",
	"A tech taken that would make a unit queued or with hammers stored in our cities obsolete is refused unless anyway=1: the game then turns the order into an upgrade the city can build, or drops it and leaves its hammers banked for a unit that can no longer be built. The 'cities' reminder names such techs on offer too.",
	"args: with (player ID), give (list), take (list), anyway, player.",
)


def cmd_propose(args):
	# <!-- custom: The second half of trading after 'trade' (fog-on playthrough, 2026-11-13); asking the AI and making the deal need the DLL, see proposeSASPilotDeal in CvGameInterface.cpp. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	other = gc.getPlayer(_otherAiId(player, args["with"]))
	give = saspilot._listOf(args.get("give"))
	take = saspilot._listOf(args.get("take"))
	szWeGive = ",".join([_tradeArg(item, player) for item in give])
	szTheyGive = ",".join([_tradeArg(item, other) for item in take])
	# <!-- custom: A tech taken that would make queued units obsolete is refused unless anyway=1, as an accepted deal brings it at once; see _obsoletedInQueues for what the game then does with the order and its hammers. (Claude code Opus 5.5) -->
	if not args.get("anyway"):
		lost = []
		for szItem in szTheyGive.split(","):
			if szItem and int(szItem.split(":")[0]) == int(TradeableItems.TRADE_TECHNOLOGIES):
				iTech = int(szItem.split(":")[1])
				lost.extend(["%s: %s" % (gc.getTechInfo(iTech).getType(), saspilot._obsoletedText(row)) for row in saspilot._obsoletedInQueues(player, iTech)])
		if lost:
			raise ValueError("this deal makes units of ours obsolete: %s; finish them or build something else first, or pass anyway=1" % "; ".join(lost))
	text = saspilot._saspilotGame("proposeSASPilotDeal").proposeSASPilotDeal(player.getID(), other.getID(), szWeGive, szTheyGive)
	# <!-- custom: sas-ci-string-compare-exemption: The DLL bridge returns the JSON null sentinel as text. (GPT-6.2-Sol) -->
	if text == "null":
		raise ValueError("not a deal player %d can propose to player %d: %s" % (player.getID(), other.getID(), _dealRefusal(player, other, give, take) or "check the items against 'trade'"))
	result = saspilot.fromJson(text)
	result["with"] = saspilot._who(other.getID())
	# <!-- custom: A refusal is not the AI's last word: in the first try-to-win playtest (2026-12-05) Mao refused our Seafaring for his Construction twice through 'propose', while 'price' showed that very deal as his own counter-offer, and accepting it on the screen made the trade; so a refusal points to the counter-offer. (Claude code Opus 5.5) -->
	if not result.get("accepted"):
		result["tryCounterOffer"] = "the AI may still offer this or close to it itself: 'SASPilotClient.py price with=%d take=[...] accept=1' accepts its counter-offer" % other.getID()
		# <!-- custom: On 2026-12-10 Pericles refused Drama for Mathematics through 'propose' and at once opened a screen offering exactly that deal, which the reply did not mention; an open offer screen is now returned with the reply that accepts it. (Claude code Opus 5.5) -->
		try:
			screen = cmd_diplo({})
		except ValueError:
			screen = None
		# <!-- custom: A counter-offer came as AI_DIPLOCOMMENT_OFFER_DEAL from Pericles and as AI_DIPLOCOMMENT_TRADING with our Sugar on the table from Kublai (tested the same day), so any open screen with items on the table counts, if it is with the player we proposed to: Codex's review found an offer from another leader would otherwise be reported as this one's. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if screen and screen.get("open") and screen.get("who") == other.getID() and (screen.get("theyOffer") or screen.get("weOffer")):
			result["counterOfferOpen"] = {"aiComment": screen.get("aiComment"), "theyOffer": screen.get("theyOffer"), "weOffer": screen.get("weOffer"), "replies": "'SASPilotClient.py diplo' lists the replies that accept or decline it on screen %s" % screen.get("screen")}
	return result


def _addRelationLink(edge, source, target):
	# <!-- custom: The F3 links are team relationships.
	# Keep direction for vassalage and retain both treaties when the screen draws two lines. (GPT-6.1-Sol) -->
	iTarget = target.getID()
	edge["sameTeam"] = source.getID() == iTarget
	edge["vassalOfTarget"] = bool(source.isVassal(iTarget))
	edge["openBorders"] = bool(source.isOpenBorders(iTarget))
	edge["defensivePact"] = bool(source.isDefensivePact(iTarget))


_HELP["relations"] = (
	"Each player met, for weighing whom to please or anger: attitude toward the player, whether they will talk, war, peace treaty, open borders and defensive pact, the shortest distance between the two empires' cities and how many of their cities lie within 10 plots of ours, their score, their power against ours in per mille (powerRatioPerMille, 1489 is 1.489 times ours) wherever the scoreboard shows that ratio, and without fog their power.",
	"With graph=1 return player nodes and directed attitude edges, keyed by IDs.",
	"args: graph, player.",
)


def cmd_relations(args):
	# <!-- custom: Refusing Roosevelt's demand to stop trading with Kublai at turn 265 (2026-11-14) was weighed on power alone; the user pointed out that attitude and nearness matter as much: angering a strong rival far away costs less than angering a weak neighbour.
	# One reply now gives them side by side.
	# Under fog, distances use only the cities the player has seen, and power, which the window shows only through espionage, is left out. (Claude code Opus 5.5) -->
	player = saspilot._player(args)
	saspilot._requireOwnTeamUnderFog(args, player, "relations")
	team = gc.getTeam(player.getTeam())
	iFogTeam = saspilot._fogTeam(args)
	ours = saspilot._cities(player)
	result = []
	bGraph = bool(args.get("graph"))
	nodes = [{"id": player.getID(), "team": player.getTeam(), "name": player.getName()}]
	edges = []
	for iOther in range(gc.getMAX_CIV_PLAYERS()):
		other = gc.getPlayer(iOther)
		if iOther == player.getID() or not other.isAlive() or other.isBarbarian() or not team.isHasMet(other.getTeam()):
			continue
		if bGraph and other.isMinorCiv():
			continue
		# <!-- custom: The city, not its plot: a plot seen before the city was founded on it counted the city, so Gilgamesh's city 4 plots away was in citiesSeen and closestCityDistance while 'map' showed none (Codex's review, round 35).
		# The window shows a city once the city itself is revealed, as 'map' and 'cities' check. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		theirs = [city for city in saspilot._cities(other) if iFogTeam < 0 or city.isRevealed(iFogTeam, False)]
		distances = [plotDistance(a.getX(), a.getY(), b.getX(), b.getY()) for a in ours for b in theirs]
		near = [b for b in theirs if [a for a in ours if plotDistance(a.getX(), a.getY(), b.getX(), b.getY()) <= saspilot._heuristics().RIVAL_CITY_NEAR_DISTANCE]]
		entry = {"player": iOther, "name": other.getName(), "team": other.getTeam(), "attitude": saspilot._enumName(AttitudeTypes, other.AI_getAttitude(player.getID())), "willTalk": bool(other.AI_isWillingToTalk(player.getID())), "atWar": bool(team.isAtWar(other.getTeam())), "peaceTreaty": bool(team.isForcePeace(other.getTeam())), "openBorders": bool(team.isOpenBorders(other.getTeam())), "defensivePact": bool(team.isDefensivePact(other.getTeam())), "score": gc.getGame().getPlayerScore(iOther), "citiesSeen": len(theirs), "citiesWithin10": len(near)}
		if distances:
			entry["closestCityDistance"] = min(distances)
		if iFogTeam < 0:
			entry["power"] = other.getPower()
		# <!-- custom: Their power against ours, as the scoreboard shows it beside each leader (1.9 is nearly twice as strong) wherever canSeeDemographics allows, which is the scoreboard's own condition (CvMainInterface, K-Mod), so under fog too: the user pointed to the scoreboard at turn 90 of the turn-0 game (2026-11-14), where Gilgamesh showed 1.9 and Zara Yaqob 2.0, while this command left power out under fog. (Claude code Opus 5.5) -->
		# <!-- custom: The attitude's modifiers as the hover over a met leader lists them (CvGameTextMgr::getAttitudeString), such as border tension or a shared religion: the user advised at turn 100 of the turn-0 game (2026-11-14) that settling by a strong neighbour, as Hastings was, costs attitude, and that these modifiers show it, so settling and trading choices can steer them.
		# Plain lines, the first being the attitude itself. (Claude code Opus 5.5) -->
		entry["attitudeModifiers"] = [szLine for szLine in saspilot._plainText(CyGameTextMgr().getAttitudeString(iOther, player.getID())).split(u"\n") if szLine.strip()]
		# <!-- custom: In integer per mille (1489 for 1.489): a float came back as 1.4889999628067017, as Direct3D sets the FPU to single precision inside Civ4 (as for time.time(), see KI#1093). (Claude code Opus 5.5) -->
		if (iFogTeam < 0 or player.canSeeDemographics(iOther)) and player.getPower() > 0:
			entry["powerRatioPerMille"] = other.getPower() * 1000 / player.getPower()
		# <!-- custom: How this leader sees each other player we have met, as the Foreign Advisor's Glance tab shows it; the user noted attitudes are not symmetric (2026-11-14), and a weak target is best one its own neighbours dislike, so none comes to its aid. (Claude code Opus 5.5) -->
		if bGraph:
			nodes.append({"id": iOther, "team": other.getTeam(), "name": other.getName()})
		views = {}
		for iThird in range(gc.getMAX_CIV_PLAYERS()):
			third = gc.getPlayer(iThird)
			if iThird == iOther or not third.isAlive() or third.isBarbarian() or not gc.getTeam(other.getTeam()).isHasMet(third.getTeam()):
				continue
			if iThird != player.getID() and not team.isHasMet(third.getTeam()):
				continue
			if bGraph and third.isMinorCiv():
				continue
			# <!-- custom: The Glance tab's cell, not just the category: the user had the agent compare the tab with this reply at turn 127 of the turn-0 game (2026-11-14), and it showed numbers (+11 against +1 for the same Cautious-to-Pleased range), the worst-enemy icon, war and forced peace, and whether the leader would join a war against that player if asked (advc.152), all of which help pick a war target and its likely friends.
			# Read through AttitudeUtil.getAttitudeFacts since 2026-11-29, the rules the tab's getAttitudeText draws from: a copy here had shown forced peace only when our team was the cell's target, missing a peace with a vassal's master (the collector audit).
			# Its guards stay those of the tab: peace only where our team is one side, war trades only when our team is neither side and theirs is not human, as the first version had asked a team to declare war on its own teammate (Codex's review, round 37). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
			otherTeam = gc.getTeam(other.getTeam())
			# <!-- custom: Imported here rather than at the top, as the source tests load this module without the game's Python, where BUG's AttitudeUtil is missing (they failed on it, 2026-11-29). (Claude code Opus 5.5) -->
			import AttitudeUtil
			facts = AttitudeUtil.getAttitudeFacts(iOther, iThird, player.getTeam())
			cell = {"attitude": saspilot._enumName(AttitudeTypes, other.AI_getAttitude(iThird))[9:], "value": facts["count"], "worstEnemy": facts["worstEnemy"], "atWar": facts["atWar"]}
			if facts["peace"]:
				cell["peaceTreaty"] = True
			if facts["warTrade"]:
				cell["wouldJoinWarIfAsked"] = True
			if bGraph:
				_addRelationLink(cell, otherTeam, gc.getTeam(third.getTeam()))
				cell["from"] = iOther
				cell["to"] = iThird
				edges.append(cell)
			else:
				views[third.getName()] = cell
		if bGraph:
			edge = {"from": player.getID(), "to": iOther, "atWar": entry["atWar"], "peaceTreaty": entry["peaceTreaty"]}
			_addRelationLink(edge, team, gc.getTeam(other.getTeam()))
			edges.append(edge)
		else:
			entry["viewsOf"] = views
		entry["attitudeValue"] = saspilot._attitudeCount(iOther, player.getID())
		result.append(entry)
	if bGraph:
		return {"viewer": player.getID(), "turn": gc.getGame().getGameTurn(), "nodes": nodes, "edges": edges}
	result.sort(lambda a, b: cmp(a.get("closestCityDistance", 999), b.get("closestCityDistance", 999)))
	return {"ourScore": gc.getGame().getPlayerScore(player.getID()), "players": result}
