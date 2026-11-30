## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#

# Thanks to Requies and Elhoim from CivFanatics for this interface mod

# This file has been edited for K-Mod in various places. Some changes marked, others not.

# <!-- custom: The Foreign Trade Advisor (F4): Treaties, Bonuses, Techs and Cities, over CvForeignAdvisorCommon's shared screen code.
# This file was CvForeignAdvisor.py, BUG's Foreign Advisor, which held both advisors' pages after SAS merged in the Exotic Foreign Advisor; the diplomacy pages moved to CvForeignDiplomacyAdvisor.py and the shared code to CvForeignAdvisorCommon.py on 2026-11-30, and it was renamed after its topic. See KI#1110. (Claude code Opus 5.5) -->

from CvPythonExtensions import *
# <!-- custom: The split left each advisor only the imports its own pages read; the others went, as nothing in this file used them (2026-11-30). See KI#1110. (Claude code Opus 5.5) -->
import CvUtil
import ScreenInput
import CvScreenEnums
from SASUtils import *
# <!-- custom: Route shared visual resources through the centralized SASVisualUtils namespace after retiring overlapping helper/cache imports; keep one canonical visual-resource boundary. (ChatGPT-5.6-Sol) -->
import SASVisualUtils as SASVisuals
import SASTextScale
# <!-- custom: AdvCiv-SAS readability pass: use LABEL as the base advisor text tag (instead of BODY) for clearer upscaled UI text. (GPT-5.3-Codex) -->

############################################
### BEGIN CHANGES ENHANCED INTERFACE MOD ###
############################################
import IconGrid_BUG
#from IconGrid_BUG import IconGrid_BUG
##########################################
### END CHANGES ENHANCED INTERFACE MOD ###
##########################################

import DomPyHelpers
import BugCore
import BugDll
import BugUtil
import DealUtil
import DiplomacyUtil
# <!-- custom: Remove the advisor's old FontUtil dependency; shared immutable/dynamic glyph resources now come through SASVisualUtils. (ChatGPT-5.6-Sol) -->
from SASTextScale import labelText
# <!-- custom: CvForeignAdvisorCommon for the shared screen code. (Claude code Opus 5.5) -->
import CvForeignAdvisorCommon
# <!-- custom: SASGameRecordActions for this advisor's screen name on SASGameRecord's rows (SGR221). (Claude code Opus 5.5) -->
import SASGameRecordActions

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

PyPlayer = DomPyHelpers.DomPyPlayer
PyCity = DomPyHelpers.DomPyCity

AdvisorOpt = BugCore.game.Advisors

# tech trade columns
(iTechColLeader, iTechColStatus, iTechColWants, iTechColCantYou, iTechColResearch, iTechColGold, iTechColWill, iTechColWont, iTechColCantThem,) = range(9)
# <advc.ctr>
(iCityColLeader, iCityColStatus, iCityColWants, iCityColRejects, iCityColWillCede, iCityColWontCede,) = range(6) # </advc.ctr>

# <!-- custom: F4's pages over the common screen code, under its registry key foreigntrade, BtS's FOREIGN_ADVISOR screen ID, which the F4 key's CONTROL_FOREIGN_SCREEN opens, and the ForeignTradeAdvisor name prefix. (Claude code Opus 5.5) -->
class CvForeignTradeAdvisor(CvForeignAdvisorCommon.CvForeignAdvisorCommon):
	"Foreign Trade Advisor Screen"

	def __init__(self):
		CvForeignAdvisorCommon.CvForeignAdvisorCommon.__init__(self, "ForeignTradeAdvisor", CvScreenEnums.FOREIGN_ADVISOR)

	def initPages(self):
		self.TITLE_TEXT_KEY = "TXT_KEY_FOREIGN_TRADE_ADVISOR_TITLE"
		# <!-- custom: This advisor's name on SASGameRecord's screen rows, as on its SHOW_REQUEST rows (SGR221). (Claude code Opus 5.5) -->
		self.SGR_SCREEN = SASGameRecordActions.SCREEN_FOREIGN_ADVISOR
		self.DRAW_DICT = {
			"BONUS": self.drawResourceDeals,
			"TECH": self.drawTechDeals,
			"ACTIVE_TRADE": self.drawActive,
			"CITIES": self.drawCityDeals, # advc.ctr
			}

		############################################
		### BEGIN CHANGES ENHANCED INTERFACE MOD ###
		############################################

		###################
		# General options #
		###################

		# Show the names of the leaders if 'True'
		self.SHOW_LEADER_NAMES = False

		# Show a border around the rows
		self.SHOW_ROW_BORDERS = True

		# Minimum space at the top and bottom of the screen.
		# <!-- custom: after our changes, blue panel is overfilling on top and bottom, adjusted with the help of gemini 3 pro thanks -->
		# The blue panel is overflowing because MIN_TOP_BOTTOM_SPACE is set to 30, but the Civ4 top/bottom UI bars are 55 pixels tall. We need to increase the margin so the panel clears those bars.
		# <!-- custom: update: with 55 we have some yellow uneeded margins a slightly lower value seems to work much better at removing these, but a too low one creates an unwanted display somehow, adjusted as such based on a similar suggestion of gemini 3 pro thanks -->
		# self.MIN_TOP_BOTTOM_SPACE = 30 # advc.073: was 60
		self.MIN_TOP_BOTTOM_SPACE = 45

		# Minimum space at the left and right end of the screen.
		# <!-- custom: reduce this as we don't need so much space on the sides, and we need the space to show more info as per gemini 3 pro's solution thanks -->
		# self.MIN_LEFT_RIGHT_SPACE = 25
		self.MIN_LEFT_RIGHT_SPACE = 0

		# Extra border at the left and right ends of the column groups (import/export)
		self.GROUP_BORDER = 8

		# Extra space before the label of the column groups (import/export)
		self.GROUP_LABEL_OFFSET = "   "

		# Minimum space between the columns
		self.MIN_COLUMN_SPACE = 5

		# Minimum space between the rows
		self.MIN_ROW_SPACE = 1

		##########################
		# Resources view options #
		##########################

		# If 'True', the amount for each surplus resource is subtracted by one. So it shows how many you
		# can give away without losing the resource yourself. This value isn't affected by any default 
		# layout.
		self.RES_SHOW_EXTRA_AMOUNT = False # advc.073: was True

		# If 'True', the amount's are shown as an overlay on top of the lower left corner of the resources.
		# If 'False', the amount's are shown below the resources so you'll need to use a higher value for 
		# self.RES_SURPLUS_HEIGHT (see below).
		# advc.073 (comment): I doubt that False will work correctly with the changes I've made
		self.RES_SHOW_SURPLUS_AMOUNT_ON_TOP = True

		# If 'True', the resource columns are grouped as import and export.
		self.RES_SHOW_IMPORT_EXPORT_HEADER = True

		# If 'True', two extra columns are used to display resources that are traded in active deals.
		self.RES_SHOW_ACTIVE_TRADE = True

		# Height of the panel showing the surplus resources. If self.RES_SHOW_SURPLUS_AMOUNT_ON_TOP is 'False'
		# you'll need to set a higher value for this variable (110 is recommended).
		# <!-- custom: it seems to me just one row of bonuses is enough, to begin with we don't have that much in our mod and not so much are tradeable at the same time anyway (plus we removed the header as well so we don't need as much space), so reduce this -->
		# self.RES_SURPLUS_HEIGHT = 110 # advc.073: was 80
		self.RES_SURPLUS_HEIGHT = 60

		self.RES_GOLD_COL_WIDTH = 25

		# Space between the two panels.
		self.RES_PANEL_SPACE = 0
		# <!-- custom: How far the Bonuses grid rises above its panel, into the space under the bonus panel; see initTradeTable. (Claude code Opus 5.5) -->
		self.RES_GRID_LIFT = 12

		#############################
		# Technologies view options #
		#############################

		# If 'True', use icon size 32x32
		# If 'False', use icon size 64x64
		self.TECH_USE_SMALL_ICONS = True

		self.TECH_STATUS_COL_WIDTH = 40
		self.TECH_GOLD_COL_WIDTH = 60

		###############
		# End options #
		###############

		self.TITLE_HEIGHT = 24
		self.TABLE_CONTROL_HEIGHT = 24
		self.RESOURCE_ICON_SIZE = 34
		self.SCROLL_TABLE_UP = 1
		self.SCROLL_TABLE_DOWN = 2

		##########################################
		### END CHANGES ENHANCED INTERFACE MOD ###
		##########################################

		# <!-- custom: shared size for treaty icons rendered inline in active-deals text. (GPT-5.3-Codex) -->
		self.SAS_TREATY_ICON_SIZE = 24

	def initPageText(self):
		# <!-- custom: precompute tab/column header texts (claude code sonnet 4.5) -->
		self.TEXT_LEADER = localText.getText("TXT_KEY_FOREIGN_ADVISOR_LEADER", ())
		self.TEXT_WILL_IMPORT = localText.getText("TXT_KEY_FOREIGN_ADVISOR_WILL_IMPORT", ())
		self.TEXT_WILL_EXPORT = localText.getText("TXT_KEY_FOREIGN_ADVISOR_WILL_EXPORT", ())
		self.TEXT_WILL_NOT_EXPORT = localText.getText("TXT_KEY_FOREIGN_ADVISOR_WILL_NOT_EXPORT", ())
		self.TEXT_NO_NEED = localText.getText("TXT_KEY_FOREIGN_ADVISOR_NO_NEED", ())
		self.TEXT_IMPORTING = localText.getText("TXT_KEY_FOREIGN_ADVISOR_IMPORTING", ())
		self.TEXT_EXPORTING = localText.getText("TXT_KEY_FOREIGN_ADVISOR_EXPORTING", ())

		# <!-- custom: tech table headers (claude code sonnet 4.5) -->
		self.TEXT_WANTS = localText.getText("TXT_KEY_FOREIGN_ADVISOR_WANTS", ())
		self.TEXT_CANT_RECEIVE = localText.getText("TXT_KEY_FOREIGN_ADVISOR_CANT_RECEIVE", ())
		self.TEXT_CAN_RESEARCH = localText.getText("TXT_KEY_FOREIGN_ADVISOR_CAN_RESEARCH", ())
		self.TEXT_FOR_TRADE = localText.getText("TXT_KEY_FOREIGN_ADVISOR_FOR_TRADE_2", ())
		self.TEXT_NOT_FOR_TRADE = localText.getText("TXT_KEY_FOREIGN_ADVISOR_NOT_FOR_TRADE_2", ())

		# <!-- custom: city table headers (claude code sonnet 4.5) -->
		self.TEXT_WILL_CEDE = localText.getText("TXT_KEY_FOREIGN_ADVISOR_WILL_CEDE", ())

		eDenialColor = SASVisuals.Color.WHITE
		self.TEXT_REJECTS = localText.getColorText("TXT_KEY_FOREIGN_ADVISOR_REJECTS", (), eDenialColor)
		self.TEXT_WONT_CEDE = localText.getColorText("TXT_KEY_FOREIGN_ADVISOR_WONT_CEDE", (), eDenialColor)
		# <!-- custom: messages (claude code sonnet 4.5) -->
		self.TEXT_NOT_CONNECTED = localText.getText("TXT_KEY_FOREIGN_ADVISOR_NOT_CONNECTED", ())
		self.TEXT_NO_TECH_TRADING = localText.getText("TXT_KEY_FOREIGN_ADVISOR_NO_TECH_TRADING", ())
		self.TEXT_MORE_CITIES = localText.getText("TXT_KEY_FOREIGN_ADVISOR_MORE_CITIES", (0,))  # format later with actual count

		# <!-- custom: cache treaty icon paths once. (GPT-5.3-Codex) -->
		self.TEXT_CANT_TRADE = localText.getText("TXT_KEY_FOREIGN_ADVISOR_CANT_TRADE", ())

	def updatePageGlyphs(self):
		# <!-- custom: labelText rather than the file's own smallSymbol and smallText, which repeated it and BUG's Scoreboard.py's copies; removed with the split. See KI#1110. (Claude code Opus 5.5) -->
		self.WAR_ICON = labelText(SASVisuals.DynamicFont.getChar(FontSymbols.WAR_CHAR))
		self.PEACE_ICON = labelText(SASVisuals.DynamicFont.getChar(FontSymbols.PEACE_CHAR))

	def handlePageInputLast(self, inputClass):
		if (self.getPageKey() == "BONUS"):
			return self.resIconGrid.handleInput(inputClass)
		elif (self.getPageKey() == "TECH"):
			return self.techIconGrid.handleInput(inputClass)
		# <advc.ctr>
		elif (self.getPageKey() == "CITIES"):
			return self.cityIconGrid.handleInput(inputClass)
		# </advc.ctr>
		return 0

	def drawActive (self, bInitial):
		screen = self.getScreen()

		# <!-- custom: this tab targets active treaty-style items; some one-shot trade types can still surface in mixed/custom deals, so icon fallbacks below intentionally handle both ongoing and occasional non-ongoing items. (GPT-5.3-Codex) -->
		def formatTreatyTrade(tradeData, iPlayerFrom, iPlayerTo):
			szTrade = CyGameTextMgr().getTradeString(tradeData, iPlayerFrom, iPlayerTo)
			if tradeData.ItemType == TradeableItems.TRADE_OPEN_BORDERS:
				return SASTextScale.imageText(SASVisuals.InterfaceArt.INTERFACE_TECH_OPENBORDERS, self.SAS_TREATY_ICON_SIZE, szTrade)
			elif tradeData.ItemType == TradeableItems.TRADE_DEFENSIVE_PACT:
				return SASTextScale.imageText(SASVisuals.InterfaceArt.INTERFACE_TECH_DEFENSIVEPACT, self.SAS_TREATY_ICON_SIZE, szTrade)
			elif tradeData.ItemType == TradeableItems.TRADE_PERMANENT_ALLIANCE:
				return SASTextScale.imageText(SASVisuals.InterfaceArt.INTERFACE_TECH_PERMALLIANCE, self.SAS_TREATY_ICON_SIZE, szTrade)
			elif tradeData.ItemType == TradeableItems.TRADE_VASSAL or tradeData.ItemType == TradeableItems.TRADE_SURRENDER:
				return SASTextScale.imageText(SASVisuals.InterfaceArt.INTERFACE_TECH_VASSAL, self.SAS_TREATY_ICON_SIZE, szTrade)
			elif tradeData.ItemType == TradeableItems.TRADE_TECHNOLOGIES:
				return SASTextScale.imageText(gc.getTechInfo(tradeData.iData).getButton(), self.SAS_TREATY_ICON_SIZE, szTrade)
			elif tradeData.ItemType == TradeableItems.TRADE_CIVIC:
				return SASTextScale.imageText(gc.getCivicInfo(tradeData.iData).getButton(), self.SAS_TREATY_ICON_SIZE, szTrade)
			elif tradeData.ItemType == TradeableItems.TRADE_RELIGION:
				return SASTextScale.imageText(gc.getReligionInfo(tradeData.iData).getButton(), self.SAS_TREATY_ICON_SIZE, szTrade)
			# <!-- custom: Resource entries are formatted only when a visible mixed deal must disclose its complete cancellation scope; resource-only deals remain filtered below. See KI#241. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
			elif tradeData.ItemType == TradeableItems.TRADE_RESOURCES:
				return SASTextScale.imageText(gc.getBonusInfo(tradeData.iData).getButton(), self.SAS_TREATY_ICON_SIZE, szTrade)
			elif tradeData.ItemType == TradeableItems.TRADE_GOLD or tradeData.ItemType == TradeableItems.TRADE_GOLD_PER_TURN:
				return u"%s %s" % (SASVisuals.Commerce.GOLD_CHAR, szTrade)
			elif tradeData.ItemType == TradeableItems.TRADE_MAPS:
				# <!-- custom: map trading is typically one-time (not an ongoing treaty), but keep icon fallback in case mixed/custom deal text surfaces here. (GPT-5.3-Codex) -->
				return u"%s %s" % (SASVisuals.Font.MAP_CHAR, szTrade)
			else:
				return u"%s %s" % (SASVisuals.Font.TRADE_CHAR, szTrade)

		# Get the Players
		playerActive = gc.getPlayer(self.iActiveLeader)

		# Put everything inside a main panel, so we get vertical scrolling
		mainPanelName = self.getNextWidgetName()

		#screen.addPanel(mainPanelName, "", "", True, True, 50, 100, self.W_SCREEN - 100, self.H_SCREEN - 200, PanelStyles.PANEL_STYLE_EMPTY)
		# <advc.066> Replacing the above (same as in drawInfoOriginal)
		# <!-- custom: remove the margins same as in the other foreign advisor tabs after our changes, similarly to what gemini 3 pro advised in its solution thanks.
		# Note: a negative leftRightMargin value such as -3 allows to remove the last yellow edges that remain at 0 it seems, not applied here for beautification -->
		# leftRightMargin = 25
		# topBottomMargin = 50
		leftRightMargin = 0
		# <!-- custom: 43 is a bit nicer as it overflows less on the top and bottom, but we lose one leader row with it with the current inter row spacing as of now, so keep 42 rather despite the slight overflowing outside the top and bottom edges as of now -->
		# <!-- custom: note: does not necessarily lead to one more leader row as it seems (but not sure, check if accurate as this is just a guess of mine even though it does seem to be as such but check to be sure) rows can be higher if they have more lines as of now in the foreign advisor's active tab but doing as such for consistency as well as in base advciv code as well coincidentally. -->
		topBottomMargin = 42
		mainPanelWidth = self.W_SCREEN - 2 * leftRightMargin
		mainPanelHeight = self.H_SCREEN - 2 * topBottomMargin
		if not gc.getGame().isDebugMode():
			hasMetCount = gc.getTeam(playerActive.getTeam()).getHasMetCivCount(True)
			if hasMetCount > 0: # The 300 is a pretty arbitrary value
				mainPanelHeight = min(mainPanelHeight, 300 * hasMetCount)
		screen.addPanel(mainPanelName, "", "", True, True, leftRightMargin, topBottomMargin, mainPanelWidth, mainPanelHeight, PanelStyles.PANEL_STYLE_EMPTY)
		# </advc.066>

		# loop through all players and sort them by number of active deals
		listPlayers = [(0,0)] * gc.getMAX_PLAYERS()
		nNumPLayers = 0
		for iLoopPlayer in range(gc.getMAX_PLAYERS()):
			# <!-- custom: hoist for performance optimization quite similarly to how gemini 3 pro proposed in a related solution -->
			objLoopPlayer = gc.getPlayer(iLoopPlayer)

			if (objLoopPlayer.isAlive() and iLoopPlayer != self.iActiveLeader and not objLoopPlayer.isBarbarian() and not objLoopPlayer.isMinorCiv()):
				if (gc.getTeam(objLoopPlayer.getTeam()).isHasMet(gc.getPlayer(self.iActiveLeader).getTeam()) or gc.getGame().isDebugMode()):
					nDeals = 0				
					for i in range(gc.getGame().getIndexAfterLastDeal()):
						deal = gc.getGame().getDeal(i)
						if ((deal.getFirstPlayer() == iLoopPlayer and deal.getSecondPlayer() == self.iActiveLeader) or (deal.getSecondPlayer() == iLoopPlayer and deal.getFirstPlayer() == self.iActiveLeader)):
							nDeals += 1
					listPlayers[nNumPLayers] = (nDeals, iLoopPlayer)
					nNumPLayers += 1
		listPlayers.sort()
		listPlayers.reverse()

		# loop through all players and display leaderheads
		for j in range (nNumPLayers):
			iLoopPlayer = listPlayers[j][1]

			# <!-- custom: hoist for performance optimization quite similarly to how gemini 3 pro proposed in a related solution -->
			# <!-- custom: note: increment variable naming to avoid weird python non-related scope inheritance/default/fallback or whatever it is called -->
			objLoopPlayer2 = gc.getPlayer(iLoopPlayer)

			# Player panel
			playerPanelName = self.getNextWidgetName()
			# advc.066: Third argument was objLoopPlayer2.getName()
			screen.attachPanel(mainPanelName, playerPanelName, "", "", False, True, PanelStyles.PANEL_STYLE_MAIN)

			screen.attachLabel(playerPanelName, "", "   ")

			screen.attachImageButton(playerPanelName, "", gc.getLeaderHeadInfo(objLoopPlayer2.getLeaderType()).getButton(), GenericButtonSizes.BUTTON_SIZE_CUSTOM, WidgetTypes.WIDGET_LEADERHEAD, iLoopPlayer, -1, False)

			innerPanelName = self.getNextWidgetName()
			screen.attachPanel(playerPanelName, innerPanelName, "", "", False, False, PanelStyles.PANEL_STYLE_EMPTY)

			dealPanelName = self.getNextWidgetName()
			screen.attachListBoxGFC(innerPanelName, dealPanelName, "", TableStyles.TABLE_STYLE_EMPTY)	
			screen.enableSelect(dealPanelName, False)

			# <!-- custom: keep one row per deal so each row remains clickable for cancel (WIDGET_DEAL_KILL); only merge items within that single deal row. (GPT-5.3-Codex) -->
			for i in range(gc.getGame().getIndexAfterLastDeal()):
				deal = gc.getGame().getDeal(i)

				if (deal.getFirstPlayer() == iLoopPlayer and deal.getSecondPlayer() == self.iActiveLeader and not deal.isNone()) or (deal.getSecondPlayer() == iLoopPlayer and deal.getFirstPlayer() == self.iActiveLeader):
					listDealEntries = []
					listFirstDealEntries = []
					listSecondDealEntries = []
					bHasResource = False
					for iTrade in range(deal.getLengthFirstTrades()):
						tradeData = deal.getFirstTrade(iTrade)
						if tradeData:
							szTrade = formatTreatyTrade(tradeData, deal.getFirstPlayer(), deal.getSecondPlayer())
							if szTrade:
								listFirstDealEntries.append(szTrade)
							if tradeData.ItemType == TradeableItems.TRADE_RESOURCES:
								bHasResource = True
							elif szTrade and szTrade not in listDealEntries:
								listDealEntries.append(szTrade)
					for iTrade in range(deal.getLengthSecondTrades()):
						tradeData = deal.getSecondTrade(iTrade)
						if tradeData:
							szTrade = formatTreatyTrade(tradeData, deal.getSecondPlayer(), deal.getFirstPlayer())
							if szTrade:
								listSecondDealEntries.append(szTrade)
							if tradeData.ItemType == TradeableItems.TRADE_RESOURCES:
								bHasResource = True
							elif szTrade and szTrade not in listDealEntries:
								listDealEntries.append(szTrade)
					if len(listDealEntries) == 0:
						continue
					# <!-- custom: Treaties intentionally omits resource-only deals, but a visible mixed-deal row previously hid its resource terms while WIDGET_DEAL_KILL still canceled the complete deal.
					# Format every term with its resource/gold/treaty icon and the engine's localized perspective grammar, so displayed and canceled terms match. See KI#241. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
					if bHasResource:
						if deal.getFirstPlayer() == iLoopPlayer:
							listOurDealEntries = listFirstDealEntries
							listTheirDealEntries = listSecondDealEntries
							iOtherPlayer = deal.getSecondPlayer()
						else:
							listOurDealEntries = listSecondDealEntries
							listTheirDealEntries = listFirstDealEntries
							iOtherPlayer = deal.getFirstPlayer()
						objOtherPlayer = gc.getPlayer(iOtherPlayer)
						szOtherPlayer = SASTextScale.imageText(gc.getLeaderHeadInfo(objOtherPlayer.getLeaderType()).getButton(), self.SAS_TREATY_ICON_SIZE, objOtherPlayer.getName())
						szOurDeal = u", ".join(listOurDealEntries)
						szTheirDeal = u", ".join(listTheirDealEntries)
						if len(listOurDealEntries) > 0 and len(listTheirDealEntries) > 0:
							szDealText = localText.getText("TXT_KEY_MISC_OUR_DEAL", (szOurDeal, szOtherPlayer, szTheirDeal))
						elif len(listOurDealEntries) > 0:
							szDealText = localText.getText("TXT_KEY_MISC_DEAL_ONESIDED_OURS", (szOurDeal, szOtherPlayer))
						else:
							szDealText = localText.getText("TXT_KEY_MISC_DEAL_ONESIDED_THEIRS", (szTheirDeal, szOtherPlayer))
					else:
						szDealText = u", ".join(listDealEntries)
					# <advc.072>
					iShowTurnsMode = AdvisorOpt.getShowDealTurns()
					bShowTurns = False
					if iShowTurnsMode == 0 or iShowTurnsMode == 2:
						bShowTurns = True
					# </advc.072>
					# advc.007: Now that CvDeal::isCancelable checks if eByPlayer is a party to the deal, turns-to-cancel isn't shown in the widget anymore. To fix this, treat the ShowDealTurnsLeft option as enabled when viewing the screen from the perspective of another civ in Debug mode.
					if bShowTurns or self.iActiveLeader != gc.getGame().getActivePlayer():
						if BugDll.isPresent():
							if not deal.isCancelable(self.iActiveLeader, False):
								if deal.isCancelable(self.iActiveLeader, True):
									szDealText += u" %s" % BugUtil.getText("INTERFACE_CITY_TURNS", (deal.turnsToCancel(self.iActiveLeader),))
								else:
									# don't bother adding "This deal cannot be canceled" message
									#szDealText += u" (%s)" % deal.getCannotCancelReason(self.iActiveLeader)
									pass
						else:
							iTurns = DealUtil.Deal(deal).turnsToCancel(self.iActiveLeader)
							if iTurns > 0:
								szDealText += u" %s" % BugUtil.getText("INTERFACE_CITY_TURNS", (iTurns,))
					screen.appendListBoxString(dealPanelName, labelText(szDealText), WidgetTypes.WIDGET_DEAL_KILL, deal.getID(), -1, CvUtil.FONT_LEFT_JUSTIFY)

	############################################
	### BEGIN CHANGES ENHANCED INTERFACE MOD ###
	############################################

	def initTradeTable(self):
		screen = self.getScreen()
		# advc.073: Moved the first of the two IconGrid_BUG.GRID_TEXT_COLUMN (GPT that the AI will pay) three positions back in both branches
		if (self.RES_SHOW_ACTIVE_TRADE):
			columns = ( IconGrid_BUG.GRID_ICON_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_TEXT_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_TEXT_COLUMN )
		else:
			columns = ( IconGrid_BUG.GRID_ICON_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_TEXT_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN )
		self.NUM_RESOURCE_COLUMNS = len(columns) - 1

		# <advc> Intermediate values leftSpace and topSpace added
		# <!-- custom: we don't need all this yellow empty space, better use it for our blue panel and grids or such to show more information -->
		# leftSpace = self.MIN_LEFT_RIGHT_SPACE + 10
		# topSpace = self.MIN_TOP_BOTTOM_SPACE + 10
		leftSpace = 0
		topSpace = self.MIN_TOP_BOTTOM_SPACE

		gridX = leftSpace
		# <!-- custom: not sure how this all works, some changes don't seem effective at all, manually adjusting as such empirically.
		# and randomly as such somehow seemed to land it right -->
		# gridY = topSpace + self.RES_SURPLUS_HEIGHT + self.RES_PANEL_SPACE + self.TITLE_HEIGHT
		gridY = topSpace + self.RES_SURPLUS_HEIGHT + self.RES_PANEL_SPACE + self.TITLE_HEIGHT - 60
		gridWidth = self.W_SCREEN - gridX - leftSpace
		# <!-- custom: adjust empirically height as it now overfills on bottom -->
		gridHeight = self.H_SCREEN - gridY - topSpace
		# </advc>

		self.resIconGridName = self.getNextWidgetName()
		self.resIconGrid = IconGrid_BUG.IconGrid_BUG( self.resIconGridName, screen, gridX, gridY, gridWidth, gridHeight, columns, True, self.SHOW_LEADER_NAMES, self.SHOW_ROW_BORDERS )

		self.resIconGrid.setGroupBorder(self.GROUP_BORDER)
		self.resIconGrid.setGroupLabelOffset(self.GROUP_LABEL_OFFSET)
		self.resIconGrid.setMinColumnSpace(self.MIN_COLUMN_SPACE)
		self.resIconGrid.setMinRowSpace(self.MIN_ROW_SPACE)

		self.leaderCol = 0
		#self.surplusCol = 1
		#self.usedCol = 2
		#self.willTradeCol = 3
		#self.wontTradeCol = 4
		#self.canPayCol = 5
		# <advc.073>
		self.willImportCol = 1
		self.canPayCol = 2
		self.willExportCol = 3
		self.wontExportCol = 4
		self.noNeedCol = 5
		# </advc.073>
		self.activeExportCol = 6
		self.activeImportCol = 7
		self.payingCol = 8

		# <!-- custom: use cached text values for performance (claude code sonnet 4.5) -->
		self.resIconGrid.setHeader( self.leaderCol, labelText(self.TEXT_LEADER) )
		# <advc.073>
		# txt keys were TXT_KEY_FOREIGN_ADVISOR_FOR_TRADE_2, TXT_KEY_FOREIGN_ADVISOR_NOT_FOR_TRADE_2, TXT_KEY_FOREIGN_ADVISOR_FOR_TRADE_2, TXT_KEY_FOREIGN_ADVISOR_NOT_FOR_TRADE_2
		# was surplusCol
		self.resIconGrid.setHeader( self.willImportCol, labelText(self.TEXT_WILL_IMPORT) )
		# Moved up
		self.resIconGrid.setHeader( self.canPayCol, labelText(u"%s" % SASVisuals.Commerce.GOLD_CHAR) )
		self.resIconGrid.setTextColWidth(self.canPayCol, self.RES_GOLD_COL_WIDTH)
		# Replaced with noNeedCol below
		#self.resIconGrid.setHeader( self.usedCol, localText.getText("TXT_KEY_FOREIGN_ADVISOR_WILL_NOT_IMPORT", ()) )
		# was willTradeCol
		self.resIconGrid.setHeader( self.willExportCol, labelText(self.TEXT_WILL_EXPORT) )
		# was wontTradeCol
		self.resIconGrid.setHeader( self.wontExportCol, labelText(self.TEXT_WILL_NOT_EXPORT) )
		# New column that takes over most of the wontTradeCol resources
		self.resIconGrid.setHeader( self.noNeedCol, labelText(self.TEXT_NO_NEED) )
		# </advc.073>

		if (self.RES_SHOW_ACTIVE_TRADE):
			# advc.073: was TXT_KEY_FOREIGN_ADVISOR_EXPORT. Now all the headings take the perspective of the foreign leader (except noNeed)
			self.resIconGrid.setHeader( self.activeExportCol, labelText(self.TEXT_IMPORTING) )
			# advc.073: was TXT_KEY_FOREIGN_ADVISOR_IMPORT
			self.resIconGrid.setHeader( self.activeImportCol, labelText(self.TEXT_EXPORTING) )
			self.resIconGrid.setHeader( self.payingCol, labelText(u"%s" % SASVisuals.Commerce.GOLD_CHAR) )
			self.resIconGrid.setTextColWidth(self.payingCol, self.RES_GOLD_COL_WIDTH)

		if (self.RES_SHOW_IMPORT_EXPORT_HEADER):
			self.resIconGrid.createColumnGroup(" ", 1)
			#self.resIconGrid.createColumnGroup(localText.getText("TXT_KEY_FOREIGN_ADVISOR_EXPORT", ()), 2)
			# advc.073: Replacing the above. (I want the groups, but not the headings.)
			self.resIconGrid.createColumnGroup(" ", 2)
			#self.resIconGrid.createColumnGroup(localText.getText("TXT_KEY_FOREIGN_ADVISOR_IMPORT", ()), 3)
			# advc.073: Replacing the above
			self.resIconGrid.createColumnGroup(" ", 3)
			if (self.RES_SHOW_ACTIVE_TRADE):
				#self.resIconGrid.createColumnGroup(localText.getText("TXT_KEY_FOREIGN_ADVISOR_ACTIVE", ()), 3)
				# advc.073: Replacing the above
				self.resIconGrid.createColumnGroup(" ", 3)

		# <!-- custom: keep the bonus tab aligned to runtime advisor bounds (not centered on preferred grid size) so high resolutions don't create narrow/offset panels.
		# Use slightly tighter inner padding/margins so more width/height is used. (GPT-5.3-Codex) -->
		# <!-- custom: let the bonus-tab blue panels extend a few pixels further to remove leftover side gutters at higher resolutions. (GPT-5.3-Codex) -->
		self.RES_LEFT_RIGHT_SPACE = self.MIN_LEFT_RIGHT_SPACE - 5
		self.RES_TOP_BOTTOM_SPACE = max(22, self.MIN_TOP_BOTTOM_SPACE - 18)
		gridX = self.RES_LEFT_RIGHT_SPACE + 6
		# <!-- custom: The grid's blank-labelled column groups no longer reserve a title band (see advc.004w in IconGrid_BUG.py), so the grid starts right below the bonus panel instead of TITLE_HEIGHT lower.
		# Its rows' border is also 2 instead of 3: both were needed to fit one more row, 12 rather than 11 at 1080p, as Techs and Cities show. (Claude code Opus 5.5) -->
		gridY = self.RES_TOP_BOTTOM_SPACE + self.RES_SURPLUS_HEIGHT + self.RES_PANEL_SPACE + 6
		gridWidth = self.W_SCREEN - 2 * gridX
		gridHeight = self.H_SCREEN - gridY - self.RES_TOP_BOTTOM_SPACE - 6
		# <!-- custom: The last row then touched the footer, so the grid is lifted into the empty space under the bonus panel with its height unchanged; the blue panel behind it stays. (Claude code Opus 5.5) -->
		gridY -= self.RES_GRID_LIFT
		self.resIconGrid.rowBorderWidth = 2
		self.resIconGrid.setPosition(gridX, gridY)
		self.resIconGrid.setSize(gridWidth, gridHeight)

	def calculateSurplusPanelLayout(self):
		self.SURPLUS_X = self.RES_LEFT_RIGHT_SPACE
		self.SURPLUS_Y = self.RES_TOP_BOTTOM_SPACE
		self.SURPLUS_WIDTH = self.W_SCREEN - 2 * self.RES_LEFT_RIGHT_SPACE

		self.SURPLUS_ICONS_X = self.SURPLUS_X + 10
		if (self.RES_SHOW_SURPLUS_AMOUNT_ON_TOP):
			self.SURPLUS_TABLE_X = self.SURPLUS_ICONS_X + 15
			# advc.073: Take RESOURCE_ICON_SIZE times 2 (two rows now)
			SURPLUS_VERTICAL_SPACING = (self.RES_SURPLUS_HEIGHT - 2 * self.RESOURCE_ICON_SIZE - self.TITLE_HEIGHT) / 2
			self.SURPLUS_ICONS_Y = self.SURPLUS_Y + SURPLUS_VERTICAL_SPACING + self.TITLE_HEIGHT
			self.SURPLUS_TABLE_Y = self.SURPLUS_ICONS_Y + (self.RESOURCE_ICON_SIZE - self.TABLE_CONTROL_HEIGHT) / 2 + 8
		else:
			self.SURPLUS_TABLE_X = self.SURPLUS_ICONS_X + 5
			SURPLUS_VERTICAL_SPACING = ( self.RES_SURPLUS_HEIGHT - self.RESOURCE_ICON_SIZE - self.TABLE_CONTROL_HEIGHT - self.TITLE_HEIGHT ) / 2 + 3
			self.SURPLUS_ICONS_Y = self.SURPLUS_Y + SURPLUS_VERTICAL_SPACING + self.TITLE_HEIGHT
			self.SURPLUS_TABLE_Y = self.SURPLUS_ICONS_Y + self.RESOURCE_ICON_SIZE

		self.SURPLUS_CIRCLE_X_START = self.SURPLUS_TABLE_X + 4
		# advc.073: Renamed from SURPLUS_CIRCLE_Y
		self.SURPLUS_CIRCLE_Y_START = self.SURPLUS_TABLE_Y + 5

	# <!-- custom: The Bonuses tab's figures, computed apart from its drawing so SASPilot's 'bonustrade' returns the tab's own lists rather than a second copy of its tests (the user's collector rule, 2026-11-28).
	# For a human partner, who never denies, the tab files what we already have and do not need for a corporation under "no need" (JOKING), and what the human has only one of or needs for a corporation under "won't export" (NO_GAIN).
	# Returns our resources (surplus with their count, then the ones we have only one of, advc.073) and one row per leader met, in the tab's order. See KI#1113. (Claude code Opus 5.5) -->
	def collectResourceDealRows(self, iActiveLeader):
		activePlayer = gc.getPlayer(iActiveLeader)

		# Find all the surplus resources
		tradeData = TradeData()
		tradeData.ItemType = TradeableItems.TRADE_RESOURCES
		listSurplus = []
		listNonSurplus = [] # advc.073

		for iLoopBonus in range(gc.getNumBonusInfos()):
			bSurplus = False # advc.073
			tradeData.iData = iLoopBonus
			for iLoopPlayer in range(gc.getMAX_PLAYERS()):
				currentPlayer = gc.getPlayer(iLoopPlayer)
				if not currentPlayer.isAlive() or currentPlayer.isBarbarian() or currentPlayer.isMinorCiv() or not gc.getTeam(currentPlayer.getTeam()).isHasMet(activePlayer.getTeam()) or iLoopPlayer == iActiveLeader or not activePlayer.canTradeItem(iLoopPlayer, tradeData, False):
					continue # advc
				if activePlayer.getNumTradeableBonuses(iLoopBonus) > 1:
					listSurplus.append(iLoopBonus)
					bSurplus = True # advc.073
					break
			# <advc.073>
			if not bSurplus and activePlayer.getNumTradeableBonuses(iLoopBonus) > 0:
				listNonSurplus.append(iLoopBonus)
			# </advc.073>

		rows = []
		for iLoopPlayer in range(gc.getMAX_PLAYERS()):
			currentPlayer = gc.getPlayer(iLoopPlayer)
			if ( currentPlayer.isAlive() and not currentPlayer.isBarbarian() and not currentPlayer.isMinorCiv() and gc.getTeam(currentPlayer.getTeam()).isHasMet(activePlayer.getTeam()) and iLoopPlayer != iActiveLeader ):
				# advc.036:
				bWillTalk = currentPlayer.AI_isWillingToTalk(iActiveLeader)
				row = {"player": iLoopPlayer, "connected": activePlayer.canTradeNetworkWith(iLoopPlayer), "willTalk": bWillTalk, "maxGoldPerTurn": None, "willExport": [], "wontExport": [], "noNeed": [], "activeImport": [], "activeExport": [], "goldPerTurn": 0}
				if (gc.getTeam(activePlayer.getTeam()).isGoldTrading() or gc.getTeam(currentPlayer.getTeam()).isGoldTrading()) and bWillTalk:
					row["maxGoldPerTurn"] = currentPlayer.AI_maxGoldPerTurnTrade(iActiveLeader)

				# bonuses
				importFromPlayer = [] # advc.036
				for iLoopBonus in range(gc.getNumBonusInfos()):
					tradeData.iData = iLoopBonus
					if (activePlayer.canTradeItem(iLoopPlayer, tradeData, False)):
						if (activePlayer.canTradeItem(iLoopPlayer, tradeData, (not currentPlayer.isHuman()))): # surplus
							importFromPlayer.append(iLoopBonus) # advc.036
					if (currentPlayer.canTradeItem(iActiveLeader, tradeData, False)):
						# <advc.073> Replacing the above: separate column now for must-be-joking resources
						iDenial = currentPlayer.getTradeDenial(iActiveLeader, tradeData)
						# Human isn't going to deny, but I still want to populate the noNeedCol and wontExportCol.
						if iDenial == DenialTypes.NO_DENIAL and currentPlayer.isHuman():
							if activePlayer.getNumAvailableBonuses(iLoopBonus) > 0 and activePlayer.AI_corporationBonusVal(iLoopBonus) <= 0:
								iDenial = DenialTypes.DENIAL_JOKING
							elif currentPlayer.getNumAvailableBonuses(iLoopBonus) < 2 or currentPlayer.AI_corporationBonusVal(iLoopBonus) > 0:
								iDenial = DenialTypes.DENIAL_NO_GAIN
						if iDenial != DenialTypes.DENIAL_JOKING:
							if iDenial == DenialTypes.NO_DENIAL and bWillTalk:
								row["willExport"].append(iLoopBonus)
							else: # won't trade
								row["wontExport"].append(iLoopBonus)
						else: # New column for resources that the active player doesn't need
							row["noNeed"].append(iLoopBonus)
						# </advc.073>
				# <advc.036> Sorting both listSurplus and importSurplusFromPlayer by the number of copies owned by the active player would be even better, but would take me too long to write in Python.
				importSurplusFromPlayer = []
				rest = []
				for iBonus in importFromPlayer:
					if iBonus in listSurplus:
						importSurplusFromPlayer.append(iBonus)
					else:
						rest.append(iBonus)
				row["willImport"] = importSurplusFromPlayer + rest
				# </advc.036>
				# <!-- custom: (resource, deal) for each resource in our running deals with them, and the net gold per turn they pay us. (Claude code Opus 5.5) -->
				for iLoopDeal in range(gc.getGame().getIndexAfterLastDeal()):
					deal = gc.getGame().getDeal(iLoopDeal)
					# BUG - Kill Deal - start
					if not deal.isNone():
						if ( deal.getFirstPlayer() == iLoopPlayer and deal.getSecondPlayer() == iActiveLeader):
							for iLoopTradeItem in range(deal.getLengthFirstTrades()):
								tradeData2 = deal.getFirstTrade(iLoopTradeItem)
								if (tradeData2.ItemType == TradeableItems.TRADE_GOLD_PER_TURN):
									row["goldPerTurn"] += tradeData2.iData
								if (tradeData2.ItemType == TradeableItems.TRADE_RESOURCES):
									row["activeImport"].append((tradeData2.iData, iLoopDeal))
							for iLoopTradeItem in range(deal.getLengthSecondTrades()):
								tradeData2 = deal.getSecondTrade(iLoopTradeItem)
								if (tradeData2.ItemType == TradeableItems.TRADE_GOLD_PER_TURN):
									row["goldPerTurn"] -= tradeData2.iData
								if (tradeData2.ItemType == TradeableItems.TRADE_RESOURCES):
									row["activeExport"].append((tradeData2.iData, iLoopDeal))

						if ( deal.getSecondPlayer() == iLoopPlayer and deal.getFirstPlayer() == iActiveLeader ):
							for iLoopTradeItem in range(deal.getLengthFirstTrades()):
								tradeData2 = deal.getFirstTrade(iLoopTradeItem)
								if (tradeData2.ItemType == TradeableItems.TRADE_GOLD_PER_TURN):
									row["goldPerTurn"] -= tradeData2.iData
								if (tradeData2.ItemType == TradeableItems.TRADE_RESOURCES):
									row["activeExport"].append((tradeData2.iData, iLoopDeal))
							for iLoopTradeItem in range(deal.getLengthSecondTrades()):
								tradeData2 = deal.getSecondTrade(iLoopTradeItem)
								if (tradeData2.ItemType == TradeableItems.TRADE_GOLD_PER_TURN):
									row["goldPerTurn"] += tradeData2.iData
								if (tradeData2.ItemType == TradeableItems.TRADE_RESOURCES):
									row["activeImport"].append((tradeData2.iData, iLoopDeal))
					# BUG - Kill Deal - end
				rows.append(row)
		return {"surplus": [(iBonus, activePlayer.getNumTradeableBonuses(iBonus)) for iBonus in listSurplus], "nonSurplus": listNonSurplus, "rows": rows}

	def drawResourceDeals(self, bInitial):
		screen = self.getScreen()

		self.initTradeTable()

		# <!-- custom: The figures come from collectResourceDealRows, which SASPilot's 'bonustrade' reads too; the drawing below is unchanged. (Claude code Opus 5.5) -->
		data = self.collectResourceDealRows(self.iActiveLeader)
		listSurplus = [entry[0] for entry in data["surplus"]]
		listNonSurplus = data["nonSurplus"] # advc.073
		self.calculateSurplusPanelLayout()

		# Assemble the surplus panel
		self.mainAvailablePanel = self.getNextWidgetName()
		# <!-- custom: save some space, don't use a header. -->
		# screen.addPanel( self.mainAvailablePanel, localText.getText("TXT_KEY_FOREIGN_ADVISOR_SURPLUS_RESOURCES", ()), "", False, False, self.SURPLUS_X, self.SURPLUS_Y, self.SURPLUS_WIDTH, self.RES_SURPLUS_HEIGHT, PanelStyles.PANEL_STYLE_MAIN )
		screen.addPanel( self.mainAvailablePanel, "", "", False, False, self.SURPLUS_X, self.SURPLUS_Y, self.SURPLUS_WIDTH, self.RES_SURPLUS_HEIGHT, PanelStyles.PANEL_STYLE_MAIN )

		self.availableMultiList = self.getNextWidgetName()
		# advc.073: I don't know how to make the surplus amounts wrap into another row, so the surplus resources will all have to be placed in the top row, even if there isn't enough space.
		maxIconsPerRow = max(len(listSurplus), self.SURPLUS_WIDTH // self.RESOURCE_ICON_SIZE)
		# advc.073: Width based on max of listSurplus and listNonSurplus; height times 2.
		screen.addMultiListControlGFC( self.availableMultiList, "", self.SURPLUS_ICONS_X, self.SURPLUS_ICONS_Y, self.RESOURCE_ICON_SIZE * min(maxIconsPerRow,len(listSurplus)+len(listNonSurplus)), 2 * self.RESOURCE_ICON_SIZE, 1, 32, 32, TableStyles.TABLE_STYLE_EMPTY )

		self.availableTable = self.getNextWidgetName()
		# add the circles behind the amounts
		if (self.RES_SHOW_SURPLUS_AMOUNT_ON_TOP):
			for iIndex in range(len(listSurplus)):
				# advc.073: SURPLUS_CIRCLE_Y replaced with SURPLUS_CIRCLE_Y_START plus an offset.
				circleY = self.SURPLUS_CIRCLE_Y_START
				# Can't do the same for the amounts, so don't do this after all:
				#if iIndex > maxIconsPerRow:
				#	circleY += self.RESOURCE_ICON_SIZE
				screen.addDDSGFC( self.availableTable + "Circle" + str(iIndex), SASVisuals.InterfaceArt.WHITE_CIRCLE_40, self.SURPLUS_CIRCLE_X_START + iIndex * self.RESOURCE_ICON_SIZE, circleY, 16, 16, WidgetTypes.WIDGET_GENERAL, -1, -1 )

		# add the table showing the amounts
		screen.addTableControlGFC( self.availableTable, len(listSurplus), self.SURPLUS_TABLE_X, self.SURPLUS_TABLE_Y, len(listSurplus) * self.RESOURCE_ICON_SIZE, self.TABLE_CONTROL_HEIGHT, False, False, 16, 16, TableStyles.TABLE_STYLE_EMPTY )

		# Add the bonuses to the surplus panel with their amount
		for iIndex in range(len(listSurplus)):
			# screen.addCheckBoxGFCAt (self.mainAvailablePanel, "Foo" + str(iIndex), gc.getBonusInfo (listSurplus[iIndex]).getButton(), ArtFileMgr.getInterfaceArtInfo ("BUTTON_HILITE_SQUARE").getPath(), self.X_GLANCE_OFFSET + (self.RESOURCE_ICON_SIZE * iIndex), 10, 32, 32, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS, listSurplus[iIndex], -1, ButtonStyles.BUTTON_STYLE_LABEL, False)
			# advc.073: Pass the active player to the BULL widget in order to signal that all takers are supposed to be listed
			screen.appendMultiListButton( self.availableMultiList, gc.getBonusInfo(listSurplus[iIndex]).getButton(), 0, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS_TRADE, listSurplus[iIndex], self.iActiveLeader, False )
			screen.setTableColumnHeader( self.availableTable, iIndex, u"", self.RESOURCE_ICON_SIZE )

			amount = data["surplus"][iIndex][1]
			if (self.RES_SHOW_EXTRA_AMOUNT):
				amount = amount - 1

			if (self.RES_SHOW_SURPLUS_AMOUNT_ON_TOP):
				amountStr = SASTextScale.sasFontTagLabel + localText.changeTextColor(str(amount), SASVisuals.Color.YELLOW) + SASTextScale.SAS_FONT_TAG_CLOSE
			else:
				amountStr = SASTextScale.sasFontTagLabel + str(amount) + SASTextScale.SAS_FONT_TAG_CLOSE
			screen.setTableText( self.availableTable, iIndex, 0, amountStr, "", WidgetTypes.WIDGET_GENERAL, -1, -1, 0 )
		# <advc.073>
		for iIndex in range(len(listNonSurplus)):
			screen.appendMultiListButton(self.availableMultiList, gc.getBonusInfo(listNonSurplus[iIndex]).getButton(), 0, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS_TRADE, listNonSurplus[iIndex], self.iActiveLeader, False)
			screen.setTableColumnHeader(self.availableTable, iIndex, u"", self.RESOURCE_ICON_SIZE)
		# </advc.073>

		# # Assemble the panel that shows the trade table
		# <!-- custom: beautify, trim or adjust the edges to remove empty space or overfilling blue panel or such -->
		# iExtraY = 0
		# iExtraHeight = 0
		iExtraY = - 20
		iExtraHeight = -12
		self.TABLE_PANEL_X = self.RES_LEFT_RIGHT_SPACE
		self.TABLE_PANEL_Y = self.SURPLUS_Y + self.RES_SURPLUS_HEIGHT + self.RES_PANEL_SPACE + iExtraY
		self.TABLE_PANEL_WIDTH = self.W_SCREEN - 2 * self.RES_LEFT_RIGHT_SPACE
		self.TABLE_PANEL_HEIGHT = self.H_SCREEN - self.TABLE_PANEL_Y - self.RES_TOP_BOTTOM_SPACE + iExtraHeight

		self.tradePanel = self.getNextWidgetName()
		# <!-- custom: save some space, don't use a header. -->
		# screen.addPanel( self.tradePanel, localText.getText("TXT_KEY_FOREIGN_ADVISOR_TRADE_TABLE", ()), "", True, True, self.TABLE_PANEL_X, self.TABLE_PANEL_Y, self.TABLE_PANEL_WIDTH, self.TABLE_PANEL_HEIGHT, PanelStyles.PANEL_STYLE_MAIN )
		screen.addPanel( self.tradePanel, "", "", True, True, self.TABLE_PANEL_X, self.TABLE_PANEL_Y, self.TABLE_PANEL_WIDTH, self.TABLE_PANEL_HEIGHT, PanelStyles.PANEL_STYLE_MAIN )

		self.resIconGrid.createGrid()

		# find all players that need to be listed
		self.resIconGrid.clearData()
		currentRow = 0

		for row in data["rows"]:
			iLoopPlayer = row["player"]
			currentPlayer = gc.getPlayer(iLoopPlayer)
			message = ""
			if ( not row["connected"] ):
				# <!-- custom: unlike base AdvCiv, keep showing GPT here even when not connected to trade network (still gated on isGoldTrading / Currency tech), to avoid opening Diplomacy each turn just to see it.
				# Side effect: the pre-existing "Not Connected" overlay then collides with the GPT number, so prepend tabs to push it past the GPT column. See KI#132. (claude code opus 4.7) -->
				message = "\t\t" + self.TEXT_NOT_CONNECTED

			self.resIconGrid.appendRow(labelText(currentPlayer.getName()), labelText(message))
			self.resIconGrid.addIcon( currentRow, self.leaderCol, gc.getLeaderHeadInfo(currentPlayer.getLeaderType()).getButton(), 64, WidgetTypes.WIDGET_LEADERHEAD, iLoopPlayer, self.iActiveLeader )

			# gold
			if row["maxGoldPerTurn"] is not None:
				self.resIconGrid.setText(currentRow, self.canPayCol, labelText(str(row["maxGoldPerTurn"])))

			# bonuses
			# <!-- custom: The columns from the collector's lists, each keeping its order.
			# advc.073: the BONUS_TRADE widget from BULL everywhere (also needed for advc.036); the "used" column stays disabled. (Claude code Opus 5.5) -->
			for iLoopBonus in row["willExport"]:
				self.resIconGrid.addIcon( currentRow, self.willExportCol, gc.getBonusInfo(iLoopBonus).getButton(), 64, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS_TRADE, iLoopBonus, iLoopPlayer )
			for iLoopBonus in row["wontExport"]:
				self.resIconGrid.addIcon( currentRow, self.wontExportCol, gc.getBonusInfo(iLoopBonus).getButton(), 64, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS_TRADE, iLoopBonus, iLoopPlayer )
			for iLoopBonus in row["noNeed"]:
				self.resIconGrid.addIcon(currentRow, self.noNeedCol, gc.getBonusInfo(iLoopBonus).getButton(), 64, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS_TRADE, iLoopBonus, iLoopPlayer)
			for iLoopBonus in row["willImport"]:
				# advc.073: Was surplusCol; and add 1000 to iLoopBonus in order to signal that we're in the import column (hack).
				self.resIconGrid.addIcon( currentRow, self.willImportCol, gc.getBonusInfo(iLoopBonus).getButton(), 64, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS_TRADE, iLoopBonus+1000, iLoopPlayer )
			if (self.RES_SHOW_ACTIVE_TRADE):
				# advc.073: DEAL_KILL widget enabled; advc.085: iData2 set to -1
				for (iLoopBonus, iLoopDeal) in row["activeImport"]:
					self.resIconGrid.addIcon( currentRow, self.activeImportCol, gc.getBonusInfo(iLoopBonus).getButton(), 64, WidgetTypes.WIDGET_DEAL_KILL, iLoopDeal, -1)
				for (iLoopBonus, iLoopDeal) in row["activeExport"]:
					self.resIconGrid.addIcon( currentRow, self.activeExportCol, gc.getBonusInfo(iLoopBonus).getButton(), 64, WidgetTypes.WIDGET_DEAL_KILL, iLoopDeal, -1)
				if (row["goldPerTurn"] != 0):
					self.resIconGrid.setText(currentRow, self.payingCol, labelText(str(row["goldPerTurn"])))
			currentRow += 1
		self.resIconGrid.refresh()

	def scrollTradeTableUp(self):
		if (self.getPageKey() == "BONUS"):
			self.resIconGrid.scrollUp()
		elif (self.getPageKey() == "TECH"):
			self.techIconGrid.scrollUp()
		# <advc.ctr>
		elif (self.getPageKey() == "CITIES"):
			self.cityIconGrid.scrollUp()
		# </advc.ctr>

	def scrollTradeTableDown(self):
		if (self.getPageKey() == "BONUS"):
			self.resIconGrid.scrollDown()
		elif (self.getPageKey() == "TECH"):
			self.techIconGrid.scrollDown()
		# <advc.ctr>
		elif (self.getPageKey() == "CITIES"):
			self.cityIconGrid.scrollDown()
		# </advc.ctr>

	# <!-- custom: The Techs tab's figures, computed apart from its drawing for SASPilot's 'techs' (2026-11-29): which met leaders show their techs (canSeeTech, advc.120d), the BUG status, the gold a leader could pay, and each tech column.
	# One row per leader met, in player order as the tab lists them; tech lists hold IDs, and wontTrade pairs each tech with the leader's denial, which the tab tests but does not show.
	# canGive lists every tech we could put on the table for that leader, a denial of ours or not, as 'techs' offers them; the tab's Wants column keeps only those without (Codex's review).
	# noTechTradingHint marks where the tab writes the No Tech Trading option in the Will Trade column: on row 0 when that leader cannot put some tech on the table and the option is on (advc.550i).
	# tradeableTechs(giver, iReceiver) gives the techs giver could put on the table for iReceiver, each with its denial, None when giver would trade; by default the tab's own canTradeItem and getTradeDenial in Python (tradeableTechs below).
	# SASPilot passes the DLL's trade table, the same two calls per tech in C++ and faster; the tab keeps Python, as the shipped DLL lacks the table.
	# bRevealAll fills the tech columns of a leader whose techs canSeeTech hides too, still marked hidden, for SASPilot with its fog off; the tab never does. See KI#1113. (Claude code Opus 5.5) -->
	def collectTechDealRows(self, iActiveLeader, tradeableTechs=None, bRevealAll=False):
		if tradeableTechs is None:
			tradeableTechs = self.tradeableTechs
		activePlayer = gc.getPlayer(iActiveLeader)
		iActiveTeam = activePlayer.getTeam()
		bNoTechTradingOption = gc.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_TECH_TRADING)
		# <!-- custom: Our side's tests read once per tech rather than once per tech and leader, and each leader's canResearch once per tech where the columns asked it up to twice: SASPilot's 'techs' on these rows took 2.29 ms at turn 100 of a Huge game, against 0.70 ms before it read them; with these, 1.18 ms, and the tab's rows 1.34 ms against the 2.05 ms of its own former loop. (Claude code Opus 5.5) -->
		iNumTechs = gc.getNumTechInfos()
		activeTeam = gc.getTeam(iActiveTeam)
		weHave = [activeTeam.isHasTech(iLoopTech) for iLoopTech in range(iNumTechs)]
		weCanResearch = [activePlayer.canResearch(iLoopTech, False) for iLoopTech in range(iNumTechs)]
		rows = []
		for iLoopPlayer in range(gc.getMAX_PLAYERS()):
			currentPlayer = gc.getPlayer(iLoopPlayer)
			iLoopTeam = currentPlayer.getTeam()
			currentTeam = gc.getTeam(iLoopTeam)

			if ( currentPlayer.isAlive() and not currentPlayer.isBarbarian() and not currentPlayer.isMinorCiv() and gc.getTeam(currentPlayer.getTeam()).isHasMet(activePlayer.getTeam()) and iLoopPlayer != iActiveLeader ):
				row = {"player": iLoopPlayer, "hidden": not activePlayer.canSeeTech(iLoopPlayer), "willTalkBug": DiplomacyUtil.isWillingToTalk(currentPlayer, activePlayer), "atWar": currentTeam.isAtWar(iActiveTeam), "forcePeace": currentTeam.isForcePeace(iActiveTeam), "maxGoldTrade": None, "wants": [], "cantYou": [], "research": [], "willTrade": [], "wontTrade": [], "cantThem": [], "canGive": [], "noTechTradingHint": False}
				# advc.036:
				bWillTalk = currentPlayer.AI_isWillingToTalk(iActiveLeader)
				row["willTalk"] = bWillTalk
				if (gc.getTeam(activePlayer.getTeam()).isGoldTrading() or gc.getTeam(currentPlayer.getTeam()).isGoldTrading()) and bWillTalk:
					row["maxGoldTrade"] = currentPlayer.AI_maxGoldTrade(iActiveLeader)

				#if (gc.getTeam(activePlayer.getTeam()).isTechTrading() or gc.getTeam(currentPlayer.getTeam()).isTechTrading() ):
				if not row["hidden"] or bRevealAll: # advc.120d
					weCanGive = tradeableTechs(activePlayer, iLoopPlayer)
					row["canGive"] = [iLoopTech for iLoopTech in range(iNumTechs) if weCanGive.has_key(iLoopTech)]
					theyCanGive = tradeableTechs(currentPlayer, iActiveLeader)
					for iLoopTech in range(iNumTechs):
						if (weCanGive.has_key(iLoopTech) and weCanGive[iLoopTech] is None): # wants
							row["wants"].append(iLoopTech)
						elif currentPlayer.canResearch(iLoopTech, False):
							if weHave[iLoopTech]:
								row["cantYou"].append(iLoopTech)
							else:
								row["research"].append(iLoopTech)
						if (theyCanGive.has_key(iLoopTech)):
							if theyCanGive[iLoopTech] is None and bWillTalk: # will trade
								row["willTrade"].append(iLoopTech)
							else: # won't trade
								row["wontTrade"].append((iLoopTech, theyCanGive[iLoopTech]))
						else:
							if len(rows) == 0 and bNoTechTradingOption:
								row["noTechTradingHint"] = True
							if (weCanResearch[iLoopTech] and currentTeam.isHasTech(iLoopTech)):
								row["cantThem"].append(iLoopTech)
				rows.append(row)
		return rows

	# <!-- custom: The tab's own tradeable test for collectTechDealRows: each tech giver may put on the table for iReceiver (canTradeItem), with its getTradeDenial, None for NO_DENIAL. (Claude code Opus 5.5) -->
	def tradeableTechs(self, giver, iReceiver):
		tradeData = TradeData()
		tradeData.ItemType = TradeableItems.TRADE_TECHNOLOGIES
		result = {}
		for iLoopTech in range(gc.getNumTechInfos()):
			tradeData.iData = iLoopTech
			if giver.canTradeItem(iReceiver, tradeData, False):
				eDenial = giver.getTradeDenial(iReceiver, tradeData)
				if eDenial == DenialTypes.NO_DENIAL:
					eDenial = None
				result[iLoopTech] = eDenial
		return result

	def drawTechDeals(self, bInitial):
		screen = self.getScreen()
		# <!-- custom: The active player and team locals went with the tests they served, into collectTechDealRows. (Claude code Opus 5.5) -->

		self.initTechTable()

		# Assemble the panel
		# <!-- custom: add extra width tweak to remove the yellow side edges, and extra height tweak to remove distracting top bright band plus have more room on bottom side's row as well, with gemini 3 pro's help thanks -->
		# iExtraWidth = 0
		iExtraWidth = 4
		TECH_PANEL_X = self.TECH_LEFT_RIGHT_SPACE - iExtraWidth
		TECH_PANEL_WIDTH = self.W_SCREEN - 2 * self.TECH_LEFT_RIGHT_SPACE + (2 * iExtraWidth)
		# iExtraHeight = 0
		iExtraHeight = 4
		TECH_PANEL_Y = self.TECH_TOP_BOTTOM_SPACE - iExtraHeight
		TECH_PANEL_HEIGHT = self.H_SCREEN - 2 * self.TECH_TOP_BOTTOM_SPACE + (2 * iExtraHeight)

		self.tradePanel = self.getNextWidgetName()
		screen.addPanel( self.tradePanel, "", "", True, True, TECH_PANEL_X, TECH_PANEL_Y, TECH_PANEL_WIDTH, TECH_PANEL_HEIGHT, PanelStyles.PANEL_STYLE_MAIN )

		self.techIconGrid.createGrid()

		self.techIconGrid.clearData()
		# <!-- custom: The rows come from collectTechDealRows, which SASPilot's 'techs' reads too; the drawing below only lays them out. (Claude code Opus 5.5) -->
		iCurrentRow = 0
		for row in self.collectTechDealRows(self.iActiveLeader):
			iLoopPlayer = row["player"]
			currentPlayer = gc.getPlayer(iLoopPlayer)
			message = ""
			# advc.120d: Make sure that Tech tab is consistent with Espionage screen
			if row["hidden"]:
				message = self.TEXT_NO_TECH_TRADING
			self.techIconGrid.appendRow(labelText(currentPlayer.getName()), labelText(message))
			self.techIconGrid.addIcon( iCurrentRow, iTechColLeader, gc.getLeaderHeadInfo(currentPlayer.getLeaderType()).getButton(), 64, WidgetTypes.WIDGET_LEADERHEAD, iLoopPlayer, self.iActiveLeader )

			# BUG - AI status - start
			zsStatus = ""
			if not row["willTalkBug"]:
				zsStatus += u"!"

			if row["atWar"]:
				zsStatus += self.WAR_ICON
			elif row["forcePeace"]:
				zsStatus += self.PEACE_ICON

			self.techIconGrid.setText(iCurrentRow, iTechColStatus, labelText(zsStatus))
			# BUG - AI status - end
			if row["maxGoldTrade"] is not None:
				self.techIconGrid.setText(iCurrentRow, iTechColGold, labelText(str(row["maxGoldTrade"])))

			for (szColumn, iColumn) in (("wants", iTechColWants), ("cantYou", iTechColCantYou), ("research", iTechColResearch), ("willTrade", iTechColWill)):
				for iLoopTech in row[szColumn]:
					self.techIconGrid.addIcon( iCurrentRow, iColumn, gc.getTechInfo(iLoopTech).getButton(), 64, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH, iLoopTech )
			for (iLoopTech, eDenial) in row["wontTrade"]:
				# advc.073: Changed so that WIDGET_PEDIA_JUMP_TO_TECH_TRADE works w/o BugDll
				self.techIconGrid.addIcon( iCurrentRow, iTechColWont, gc.getTechInfo(iLoopTech).getButton(), 64, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH_TRADE, iLoopTech, iLoopPlayer )
			# <advc.550i> If tech trading disabled, show a hint about that only once (in row 0).
			if iCurrentRow == 0 and row["noTechTradingHint"]:
				message = gc.getGameOptionInfo(GameOptionTypes.GAMEOPTION_NO_TECH_TRADING).getDescription()
				self.techIconGrid.setText(iCurrentRow, iTechColWill, labelText(message))
			# </advc.550i>
			for iLoopTech in row["cantThem"]:
				self.techIconGrid.addIcon( iCurrentRow, iTechColCantThem, gc.getTechInfo(iLoopTech).getButton(), 64, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH, iLoopTech )
			iCurrentRow += 1
		self.techIconGrid.refresh()

	def initTechTable(self):
		screen = self.getScreen()

		# 1. Define the full screen
		# <!-- custom: note: this is the starting position of the grid/table, not of the blue panel -->
		# <!-- custom: note: for example gridX moves the grid's starting position more to the left or right (for example so we use what used to be the yellow empty space on the left (and also on the right) if needed) -->
		gridX = self.MIN_LEFT_RIGHT_SPACE + 10
		gridY = self.MIN_TOP_BOTTOM_SPACE + 10

		# <!-- custom: no need for the right side edge/margin in the blue panel, use this space or shrink the screen by this size if we don't need it in any other foreign advisor screen -->
		# gridWidth = self.W_SCREEN - self.MIN_LEFT_RIGHT_SPACE * 2 - 20
		# <!-- custom: we don't need margins in these areas, maximize space -->
		# <!-- custom: also widen X since we removed the yellow edges that were uneeded, fill this space with our grid as we want to use it not leave it blue with our grid ending before it. -->
		gridWidth = self.W_SCREEN + 10
		# <!-- custom: trim bottom part of the grid else it overfills below the bottom end of the blue panel, which is not what we need nor want -->
		# gridHeight = self.H_SCREEN - self.MIN_TOP_BOTTOM_SPACE * 2 - 20
		gridHeight = self.H_SCREEN - self.MIN_TOP_BOTTOM_SPACE * 2

		# 2. Setup the columns
		willTradeColumnType = IconGrid_BUG.GRID_MULTI_LIST_COLUMN
		# <advc.550i> Make the will-trade column a text column so that the no-tech-trading hint can be placed there
		if gc.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_TECH_TRADING):
			willTradeColumnType = IconGrid_BUG.GRID_TEXT_COLUMN
		# </advc.550i>

		columns = (IconGrid_BUG.GRID_ICON_COLUMN, IconGrid_BUG.GRID_TEXT_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_TEXT_COLUMN, willTradeColumnType, IconGrid_BUG.GRID_MULTI_LIST_COLUMN, IconGrid_BUG.GRID_MULTI_LIST_COLUMN)

		self.techIconGridName = self.getNextWidgetName()
		self.techIconGrid = IconGrid_BUG.IconGrid_BUG( self.techIconGridName, screen, gridX, gridY, gridWidth, gridHeight, columns, self.TECH_USE_SMALL_ICONS, self.SHOW_LEADER_NAMES, self.SHOW_ROW_BORDERS )

		self.techIconGrid.setGroupBorder(self.GROUP_BORDER)
		self.techIconGrid.setGroupLabelOffset(self.GROUP_LABEL_OFFSET)
		self.techIconGrid.setMinColumnSpace(self.MIN_COLUMN_SPACE)
		self.techIconGrid.setMinRowSpace(self.MIN_ROW_SPACE)

		# 3. Set widths for the specific text columns (Status, Gold)
		# Note: IconGrid_BUG does NOT allow setting widths for Icon columns (Wants, Can Research, etc). 
		# It calculates them automatically by dividing the remaining space evenly.
		# self.techIconGrid.setHeader( iTechColLeader, self.TEXT_LEADER )
		# self.techIconGrid.setHeader( iTechColStatus, "" )
		self.techIconGrid.setTextColWidth( iTechColStatus, self.TECH_STATUS_COL_WIDTH )
		# <!-- custom: use cached text values for performance (claude code sonnet 4.5) -->
		self.techIconGrid.setHeader( iTechColWants, labelText(self.TEXT_WANTS) )
		# advc.004g: was TXT_KEY_FOREIGN_ADVISOR_CANT_TRADE
		self.techIconGrid.setHeader( iTechColCantYou, labelText(self.TEXT_CANT_RECEIVE) )
		self.techIconGrid.setHeader( iTechColResearch, labelText(self.TEXT_CAN_RESEARCH) )
		self.techIconGrid.setHeader( iTechColGold, labelText(u"%s" % SASVisuals.Commerce.GOLD_CHAR) )
		self.techIconGrid.setTextColWidth( iTechColGold, self.TECH_GOLD_COL_WIDTH )

		self.techIconGrid.setHeader( iTechColWill, labelText(self.TEXT_FOR_TRADE) )
		# <advc.550i>
		if gc.getGame().isOption(GameOptionTypes.GAMEOPTION_NO_TECH_TRADING):
			self.techIconGrid.setTextColWidth(iTechColWill, 2 * self.TECH_GOLD_COL_WIDTH) # </advc.550i>

		self.techIconGrid.setHeader( iTechColWont, labelText(self.TEXT_NOT_FOR_TRADE) )
		self.techIconGrid.setHeader( iTechColCantThem, labelText(self.TEXT_CANT_TRADE) )

		# <!-- custom: fit more information in each row so we don't have to scroll to see extra techs.
		# Change with the help of gemini 3 pro -->
		# Based on your screenshots (specifically Civ4ScreenShot0084.jpg) and the code provided, the issue is not the column width variables (TECH_STATUS_COL_WIDTH).
		# The problem is at the very end of the initTechTable function. The code calculates the "Preferred Width" (the minimum width required to hold the icons) and then shrinks the table to fit that minimum size, centering it in your large window. This ignores the full screen width you successfully set up earlier.
		# You need to replace the end of that function to stop it from shrinking and to manually force the columns to share the available space.
		# We removed the lines that called getPrefferedWidth() and resized the grid variables.
		# This ensures the grid stays at the full size we calculated at the top.
		# IconGrid_BUG will automatically spread the columns to fill this space.
		# gridWidth = self.techIconGrid.getPrefferedWidth()
		# gridHeight = self.techIconGrid.getPrefferedHeight()
		# self.TECH_LEFT_RIGHT_SPACE = (self.W_SCREEN - gridWidth - 20) / 2
		# self.TECH_TOP_BOTTOM_SPACE = (self.H_SCREEN - gridHeight - 20) / 2
		# gridX = self.TECH_LEFT_RIGHT_SPACE + 10
		# gridY = self.TECH_TOP_BOTTOM_SPACE + 10
		#
		# self.techIconGrid.setPosition(gridX, gridY)
		# self.techIconGrid.setSize(gridWidth, gridHeight)

		# --- FIX: Define these variables so drawTechDeals doesn't crash ---
		# We set them to the minimum margins so the panel uses the full available space
		self.TECH_LEFT_RIGHT_SPACE = self.MIN_LEFT_RIGHT_SPACE
		self.TECH_TOP_BOTTOM_SPACE = self.MIN_TOP_BOTTOM_SPACE

	# <advc.ctr>
	def initCityTable(self): # Based on initTechTable
		screen = self.getScreen()

		# GRID_ICON for the leader head, then text for the war/peace icon and 4x multi-text for the four city columns.
		columns = (IconGrid_BUG.GRID_ICON_COLUMN, IconGrid_BUG.GRID_TEXT_COLUMN, IconGrid_BUG.GRID_MULTI_TEXT_COLUMN, IconGrid_BUG.GRID_MULTI_TEXT_COLUMN,IconGrid_BUG.GRID_MULTI_TEXT_COLUMN, IconGrid_BUG.GRID_MULTI_TEXT_COLUMN)

		gridWidth = self.W_SCREEN - self.MIN_LEFT_RIGHT_SPACE * 2 - 20
		gridHeight = self.H_SCREEN - self.MIN_TOP_BOTTOM_SPACE * 2 - 20
		iconGrid = IconGrid_BUG.IconGrid_BUG(self.getNextWidgetName(), screen, self.MIN_LEFT_RIGHT_SPACE + 10, self.MIN_TOP_BOTTOM_SPACE + 10, gridWidth, gridHeight, columns, True, self.SHOW_LEADER_NAMES, self.SHOW_ROW_BORDERS)
		iconGrid.setGroupBorder(self.GROUP_BORDER)
		iconGrid.setGroupLabelOffset(self.GROUP_LABEL_OFFSET)
		iconGrid.setMinColumnSpace(self.MIN_COLUMN_SPACE)
		iconGrid.setMinRowSpace(self.MIN_ROW_SPACE)

		iStatusColWidth = self.TECH_STATUS_COL_WIDTH
		iconGrid.setTextColWidth(iCityColStatus, iStatusColWidth)
		iRemainingWidth = gridWidth - iStatusColWidth - 64
		iCityColWidth = iRemainingWidth // 4
		iconGrid.setTextColWidth(iCityColWants, iCityColWidth)
		iconGrid.setTextColWidth(iCityColRejects, iCityColWidth)
		iconGrid.setTextColWidth(iCityColWillCede, iCityColWidth)
		iconGrid.setTextColWidth(iCityColWontCede, iCityColWidth)

		iconGrid.setHeader(iCityColWants, labelText(self.TEXT_WANTS))
		eDenialColor = SASVisuals.Color.WHITE
		iconGrid.setHeader(iCityColRejects, labelText(localText.getColorText("TXT_KEY_FOREIGN_ADVISOR_REJECTS", (), eDenialColor)))
		iconGrid.setHeader(iCityColWillCede, labelText(self.TEXT_WILL_CEDE))
		iconGrid.setHeader(iCityColWontCede, labelText(localText.getColorText("TXT_KEY_FOREIGN_ADVISOR_WONT_CEDE", (), eDenialColor)))

		gridWidth = iconGrid.getPrefferedWidth()
		gridHeight = iconGrid.getPrefferedHeight()
		LEFT_RIGHT_SPACE = (self.W_SCREEN - gridWidth - 20) / 2
		TOP_BOTTOM_SPACE = (self.H_SCREEN - gridHeight - 20) / 2

		# <!-- custom: manually adjust the grid's position and size so it better fits the screen -->
		# iExtraX = 0
		# iExtraWidth = 0
		iExtraX = 24
		# <!-- custom: note: empirically, it seems that reducing width to have symmetrical margins than on the left side causes buttons (or is it icons?)
		# like the war declare or peace one to be too close to the leader's button.
		# On the other hand, the right space is useless in itself, and we have no other column on the right, so it's fine if it overfills beyond the screen on the right side, as long as it helps have enough space from the leader button.
		# Could maybe ideally fix this more properly but may be possibly very tedious and is fine enough as such left as such as long as it displays nicely on the left side.
		# (comparing it to the foreign advisor's tech tab and trying to have a more or less identical left side display seems more important). -->
		iExtraWidth = 10

		iconGrid.setPosition(LEFT_RIGHT_SPACE + 10 + iExtraX, TOP_BOTTOM_SPACE + 10)
		iconGrid.setSize(gridWidth + iExtraWidth, gridHeight)

		return iconGrid, LEFT_RIGHT_SPACE, TOP_BOTTOM_SPACE

	def drawCityDeals(self, bInitial): # Based on drawTechDeals
		screen = self.getScreen()

		iconGrid, PANEL_X, PANEL_Y = self.initCityTable()
		PANEL_WIDTH = self.W_SCREEN - 2 * PANEL_X
		PANEL_HEIGHT = self.H_SCREEN - 2 * PANEL_Y

		# <!-- custom: manually adjust the blue panel's position and size so it better fits the screen -->
		# iExtraX = 0
		# iExtraY = 0
		# iExtraWidth = 0
		# iExtraHeight = 0
		iExtraX = 20
		iExtraY = -12
		iExtraWidth = -40
		iExtraHeight = 24

		screen.addPanel(self.getNextWidgetName(), "", "", True, True, PANEL_X +iExtraX, PANEL_Y +iExtraY, PANEL_WIDTH + iExtraWidth, PANEL_HEIGHT + iExtraHeight, PanelStyles.PANEL_STYLE_MAIN )

		iconGrid.createGrid()
		iconGrid.clearData()
		tradeData = TradeData()
		tradeData.ItemType = TradeableItems.TRADE_CITIES

		iActivePlayer = self.iActiveLeader
		activePlayer = gc.getPlayer(iActivePlayer)
		iActiveTeam = activePlayer.getTeam()
		currentRow = 0
		for iCurrentPlayer in range(gc.getMAX_CIV_PLAYERS()):
			currentPlayer = gc.getPlayer(iCurrentPlayer)
			currentTeam = gc.getTeam(currentPlayer.getTeam())

			if not currentPlayer.isAlive() or currentPlayer.isMinorCiv() or not currentTeam.isHasMet(iActiveTeam) or iCurrentPlayer == iActivePlayer:
				continue

			iconGrid.appendRow(labelText(currentPlayer.getName()), "")

			iconGrid.addIcon(currentRow, iCityColLeader, gc.getLeaderHeadInfo(currentPlayer.getLeaderType()).getButton(), 64, WidgetTypes.WIDGET_LEADERHEAD, iCurrentPlayer, iActivePlayer)
			# BUG - AI status - start
			szStatus = ""
			if not DiplomacyUtil.isWillingToTalk(currentPlayer, activePlayer):
				szStatus += u"!"
			if currentTeam.isAtWar(iActiveTeam):
				szStatus += self.WAR_ICON
			elif currentTeam.isForcePeace(iActiveTeam):
				szStatus += self.PEACE_ICON
			iconGrid.setText(currentRow, iCityColStatus, labelText(szStatus))
			# BUG - AI status - end
			# Precompute the contents of each cell in order to shorten the city strings as necessary
			iLiberate = iCityColWontCede + 1 # Pseudo-column for sorting
			citiesPerCol = { iCityColWants : [], iCityColRejects : [], iCityColWillCede : [], iCityColWontCede : [], iLiberate : [] }
			(city, iter) = activePlayer.firstCity(False)
			while(city):
				tradeData.iData = city.getID()
				if activePlayer.canTradeItem(iCurrentPlayer, tradeData, False):
					iCol = iCityColWants
					if activePlayer.getTradeDenial(iCurrentPlayer, tradeData) != DenialTypes.NO_DENIAL:
						iCol = iCityColRejects
					elif city.getLiberationPlayer(False) == iCurrentPlayer:
						iCol = iLiberate
					citiesPerCol[iCol].append(city)
				(city, iter) = activePlayer.nextCity(iter, False)
			(city, iter) = currentPlayer.firstCity(False)
			while(city):
				tradeData.iData = city.getID()
				if currentPlayer.canTradeItem(iActivePlayer, tradeData, False):
					iCol = iCityColWillCede
					if currentPlayer.getTradeDenial(iActivePlayer, tradeData) != DenialTypes.NO_DENIAL:
						iCol = iCityColWontCede
					citiesPerCol[iCol].append(city)
				(city, iter) = currentPlayer.nextCity(iter, False)
			for iCol in citiesPerCol:
				# Smallest population first; more likely to be traded.
				citiesPerCol[iCol].sort(None, lambda city: city.getPopulation())
			for iCol in citiesPerCol:
				bGrayOut = (iCol == iCityColRejects or iCol == iCityColWontCede)
				iCities = len(citiesPerCol[iCol])
				iAdded = 0
				for city in citiesPerCol[iCol]:
					iDisplayCol = iCol
					# Cities that the non-active player wants liberated go in the "wants" column
					if iCol == iLiberate:
						iDisplayCol = iCityColWants
					szCity = ""
					widgetType = WidgetTypes.WIDGET_CITY_TRADE
					iWhoTo = iActivePlayer
					if city.getOwner() == iActivePlayer:
						iWhoTo = iCurrentPlayer
					# Need to fold both players into a single variable
					widgetData1 = city.getOwner() + 100 * (iWhoTo + 1)
					widgetData2 = city.getID()
					if iAdded == 5 and iCities > 6:
						szCity = localText.getText("TXT_KEY_FOREIGN_ADVISOR_MORE_CITIES", (iCities - iAdded,))
						# There's still room for a boolean:
						widgetData1 = (widgetData1 + 1) * 100
					else:
						szCity = self.getCityText(city, iCol == iLiberate, bGrayOut, iCities > 3)
					iconGrid.addText(currentRow, iDisplayCol, labelText(szCity), widgetType, widgetData1, widgetData2)
					iAdded += 1
					if iAdded >= 6:
						break

			currentRow += 1

		self.cityIconGrid = iconGrid # for input handlers
		iconGrid.refresh()

	def getCityText(self, city, bLiberate, bGrayOut, bShort):
		r = city.getName()
		iCharLimit = 15
		if bShort:
			iCharLimit = 12
			if bLiberate:
				iCharLimit = 10
		if len(r) > iCharLimit:
			r = r[:iCharLimit-3] + "..."
		# Looks nicer w/o population counts
		#if not bShort:
			#r += " [" + str(city.getPopulation()) + "]"
		if bGrayOut:
			r = localText.changeTextColor(r, SASVisuals.Color.LIGHT_GREY)
		# <!-- custom: Keep this inherited disabled code consistent with the shared visual-resource API; retain its original rationale and disabled status.
		# With a citizen icon, the population counts look even worse.
		#if not bShort:
		#	r += " " + (u"%s" % SASVisuals.Font.char(FontSymbols.CITIZEN_CHAR))
		#	r += str(city.getPopulation())
		# (Claude code Sonnet 4.5 + GPT-6.1-Sol) -->
		if bLiberate:
			r += " " + (u"%s" % SASVisuals.Font.OCCUPATION_CHAR)
		return r
	# </advc.ctr>

	##########################################
	### END CHANGES ENHANCED INTERFACE MOD ###
	##########################################
