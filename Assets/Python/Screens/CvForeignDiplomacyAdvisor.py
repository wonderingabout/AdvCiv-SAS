## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: The Foreign Diplomacy Advisor (F3): Relations, Glance, Details and Espionage, over CvForeignAdvisorCommon's shared screen code.
# It had been a shell over CvForeignAdvisor that only swapped the tabs, screen ID and title; its pages' code moved here from CvForeignAdvisor.py, now CvForeignTradeAdvisor.py, on 2026-11-30, as the two advisors' pages share nothing. See KI#1110. (Claude code Opus 5.5) -->

from CvPythonExtensions import *
# <!-- custom: SASCurrentDefines reads the defines this module reads by name: one cache for every module, emptied on a live override, about 80 ns a read under Python 2.4, against 279 ns through gc in game. See KI#128.9. (Claude code Opus 5.5) -->
import SASCurrentDefines
import CvUtil
# <!-- custom: re finds the attitude's "[+n]" value, which attitudeInBudget swaps for ATTITUDE_BUDGET_VALUE to measure the width every attitude is padded to. (Claude code Opus 5.5) -->
import re
import ScreenInput
import CvScreenEnums
# <!-- custom: The split left each advisor only the imports its own pages read; the others went, as nothing in this file used them (2026-11-30). See KI#1110. (Claude code Opus 5.5) -->
from SASUtils import *
# <!-- custom: Route shared visual resources through the centralized SASVisualUtils namespace after retiring overlapping helper/cache imports; keep one canonical visual-resource boundary. (ChatGPT-5.6-Sol) -->
import SASVisualUtils as SASVisuals
# <!-- custom: Kept from F3's former shell file: F3 inherited the Foreign Advisor, but its font helpers belong to SASTextScale; the former CvForeignAdvisor star-import exports disappeared during consolidation and opening this screen raised AttributeError.
# Import the actual text-scale owner directly instead of depending on another screen to re-export its helpers. (GPT-6.1-Sol) -->
import SASTextScale
# <!-- custom: AdvCiv-SAS readability pass: use LABEL as the base advisor text tag (instead of BODY) for clearer upscaled UI text. (GPT-5.3-Codex) -->

import DomPyHelpers
from PyHelpers import PyPlayer as EspionagePyPlayer
import AttitudeUtil
import BugCore
# <!-- custom: BugOptions saves the types of relations shown. (Claude code Opus 5.5) -->
import BugOptions
import BugUtil
import FavoriteCivicDetector
import TradeUtil
# <!-- custom: Remove the advisor's old FontUtil dependency; shared immutable/dynamic glyph resources now come through SASVisualUtils. (ChatGPT-5.6-Sol) -->
from SASTextScale import labelText, appendListBoxStringLabel, setTableTextLabel
# <!-- custom: SASSessionTunables holds the settings only Python reads, moved out of GlobalDefines_advciv_sas.xml. (Claude code Opus 5.5) -->
import SASSessionTunables
# <!-- custom: SASGraphPlan places the Relations tab's leaders. (Claude code Opus 5.5) -->
import SASGraphPlan
# <!-- custom: CvForeignAdvisorCommon for the shared screen code; the imports above are CvForeignAdvisor.py's, which the moved pages read. (Claude code Opus 5.5) -->
import CvForeignAdvisorCommon
# <!-- custom: SASGameRecordActions for this advisor's screen name on SASGameRecord's rows (SGR221). (Claude code Opus 5.5) -->
import SASGameRecordActions

gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

PyPlayer = DomPyHelpers.DomPyPlayer
PyCity = DomPyHelpers.DomPyCity

AdvisorOpt = BugCore.game.Advisors

# <!-- custom: The Relations tab's lines: each one's color, light enough for its dark background, and how many pixels wide. See KI#134.6. (Claude code Opus 5.5) -->
RELATIONS_WAR = 0
RELATIONS_PACT = 1
RELATIONS_TEAM = 2
RELATIONS_VASSAL = 3
RELATIONS_BORDERS = 4
RELATIONS_CONTACT = 5
RELATIONS_KINDS = (("PLAYER_RED_TEXT", 3), ("PLAYER_LIGHT_BLUE", 3), ("YELLOW", 3), ("CYAN", 3), ("PLAYER_GREEN", 2), ("GREY", 1))
# <!-- custom: Pixels between two lines of the same pair. (Claude code Opus 5.5) -->
RELATIONS_LINE_STEP = 5
RELATIONS_FEW_LEADERS = 14
# <!-- custom: The room the top and bottom bars take. (Claude code Opus 5.5) -->
RELATIONS_MARGIN_Y = 55
RELATIONS_LEGEND_ROW = 24
RELATIONS_TOGGLE = "ForeignRelationsToggle"
RELATIONS_LEGEND_SAMPLE = 40

# <!-- custom: F3's pages over the common screen code, under its registry key foreigndiplomacy, SAS's FOREIGN_DIPLOMACY_ADVISOR screen ID and the ForeignDiplomacyAdvisor name prefix. (Claude code Opus 5.5) -->
class CvForeignDiplomacyAdvisor(CvForeignAdvisorCommon.CvForeignAdvisorCommon):
	"Foreign Diplomacy Advisor Screen"

	def __init__(self):
		CvForeignAdvisorCommon.CvForeignAdvisorCommon.__init__(self, "ForeignDiplomacyAdvisor", CvScreenEnums.FOREIGN_DIPLOMACY_ADVISOR)
		# <!-- custom: The Details tab's R# and C# budgets, read from the leaders' XML on first use (getMaxReligionAttitude, getMaxFavoriteCivicAttitude). (Claude code Opus 5.5) -->
		self.iMaxReligionAttitude = None
		self.iMaxFavoriteCivicAttitude = None

	# <!-- custom: Replaced this file's initText, which only set F3's title over CvForeignAdvisor's texts: the common class's initText now builds the shared texts and the title from TITLE_TEXT_KEY, which each advisor sets here with its pages. See KI#1110. (Claude code Opus 5.5) -->
	def initPages(self):
		self.TITLE_TEXT_KEY = "TXT_KEY_FOREIGN_ADVISOR_TITLE"
		# <!-- custom: This advisor's name on SASGameRecord's screen rows, as on its SHOW_REQUEST rows (SGR221). (Claude code Opus 5.5) -->
		self.SGR_SCREEN = SASGameRecordActions.SCREEN_FOREIGN_DIPLOMACY_ADVISOR
		self.DRAW_DICT = {
			"RELATIONS": self.drawRelations,
			"DETAILS": self.drawDetails,
			"GLANCE": self.drawGlance,
			"ESPIONAGE": self.drawEspionage,
			}

		# <!-- custom: The Relations tab's portrait, legend, arc and line sizes, its leader selection and Shift state, and the Glance offsets, moved from CvForeignAdvisorCommon, as only these pages read them (Codex's review). See KI#1110. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.W_LEADER = 64
		self.MARGIN_LEGEND = 10
		self.X_LEGEND = 20
		self.iSelectedLeader = -1
		self.listSelectedLeaders = []
		self.iShiftKeyDown = 0
		# <!-- custom: remove these iExtraWidth and iExtraHeight-like as we don't want yellow margins: they are distracting and not not useful; change with the help of gemini pro 3 thanks. -->
		# self.X_GLANCE_OFFSET = 6 # advc.004: was 10
		# self.Y_GLANCE_OFFSET = 3
		self.X_GLANCE_OFFSET = 0
		self.Y_GLANCE_OFFSET = 0

		self.GLANCE_HEADER = "ForeignAdvisorGlanceHeader"
		self.GLANCE_BUTTON = "ForeignAdvisorPlusMinus"
		self.GLANCE_BUTTON_SIZE = 46
		self.PLUS_MINUS_SIZE = 25
		self.bGlancePlus = True
		# <!-- custom: add glance tab column pagination because with 24+ players the column icons overflow the screen width while vertical scrolling still works fine; we use arrow navigation rather than switching to a table widget, which would lose the per-cell widget type interactions (attitude popups, war-trade clicks). See KI#134 and, for the other screens with 48 civilizations, KI#134.2 to KI#134.8. (Claude Code Sonnet 4.6+ Claude code Opus 4.7 + Claude code Opus 5.5) -->
		self.iGlancePage = 0
		self.iGlanceNumPages = 1
		self.ltGlanceColumns = []
		self.glanceLeftArrowID = ""
		self.glanceRightArrowID = ""
		self.GLANCE_MAX_PLAYERS_PER_PAGE = None

		self.INFO_BORDER = 10

		# <!-- custom: Espionage tab persistent state/constants; runtime geometry is computed in interfaceScreen from actual resolution. (GPT-5.3-Codex) -->
		self.ESP_DEBUG_DROPDOWN_ID = "EspionageAdvisorDropdownWidget"
		self.ESP_WIDGET_ID = "EspionageAdvisorWidget"
		self.ESP_BORDER_WIDTH = 4
		self.ESP_PANE_HEIGHT = 450
		self.ESP_PANE_WIDTH = 283
		self.ESP_X_SLIDERS = 50
		self.ESP_X_INCOME = 373
		self.ESP_X_EXPENSES = 696
		self.ESP_Y_TREASURY = 90
		self.ESP_H_TREASURY = 100
		self.ESP_Y_LOCATION = 230
		self.ESP_Y_SPACING = 30
		self.ESP_TEXT_MARGIN = 15
		self.ESP_Z_BACKGROUND = -2.1
		self.ESP_Z_CONTROLS = self.ESP_Z_BACKGROUND - 0.2
		# <!-- custom: placeAdvisorLegendLink expects the shared advisor Z_CONTROLS name; Foreign Advisor's Espionage tab uses ESP_Z_CONTROLS internally, so mirror it here instead of changing the shared helper. (GPT-5.5-Thinking + GPT-5.5?) -->
		self.Z_CONTROLS = self.ESP_Z_CONTROLS
		self.ESP_DZ = -0.2
		# <!-- custom: Espionage tab fixed layout constants belong in init; only resolution-derived geometry is computed at screen open. (GPT-5.3-Codex) -->
		self.ESP_OUTER_MARGIN = 0
		self.ESP_PANEL_GAP = 0
		self.ESP_INNER_MARGIN = 12
		self.ESP_MAIN_BLEED_X = 4
		self.ESP_MAIN_BLEED_Y = 12
		self.ESP_Y_MAIN_PANE_BASE = 54
		self.ESP_LEFT_PANE_WIDTH_PERCENT = 38
		self.ESP_LEFT_PANE_WIDTH_MIN = 380
		self.ESP_COMPACT_LEFT_PANE_EXTRA = 200
		self.ESP_COMPACT_RIGHT_PANE_WIDTH_MIN = 620
		self.ESP_LEFT_PANE_HEIGHT_MIN = 420
		self.ESP_SCROLL_WIDTH_MIN = 220
		self.ESP_SCROLL_HEIGHT_MIN = 220
		self.ESP_TOTAL_PANE_WIDTH_MIN = 320
		self.ESP_CITY_LIST_TOP_OFFSET = 45
		self.ESP_CITY_LIST_WIDTH_PERCENT = 21
		self.ESP_CITY_LIST_WIDTH_MIN = 110
		self.ESP_CITY_LIST_HEIGHT_MIN = 150
		self.ESP_EFFECTS_COSTS_WIDTH_PERCENT = 9
		self.ESP_EFFECTS_COSTS_WIDTH_MIN = 52
		self.ESP_EFFECTS_WIDTH_MIN = 140
		self.ESP_EFFECTS_COSTS_GAP = 10
		self.ESP_EFFECTS_HEIGHT_MIN = 70
		self.ESP_EFFECTS_HEIGHT_DIVISOR = 3
		self.ESP_EFFECTS_HEIGHT_OFFSET = 50
		self.ESP_MISSIONS_TOP_GAP = 50
		self.ESP_MISSIONS_HEIGHT_MIN = 90
		self.ESP_MISSIONS_HEIGHT_NUMERATOR = 2
		self.ESP_MISSIONS_HEIGHT_DENOMINATOR = 3
		self.ESP_MISSION_BUTTON_TOP_GAP = 10
		self.ESP_MISSION_BUTTON_HEIGHT = 30
		self.ESP_ROW_LEADER_ICON_SIZE = 44
		self.ESP_ROW_X_LEADER_ICON = 8
		self.ESP_ROW_X_NAME = 58
		self.ESP_ROW_X_WEIGHT = 98
		self.ESP_ROW_X_RIGHT_MIN = 205
		self.ESP_ROW_X_RIGHT_OFFSET = 120
		self.ESP_ROW_Y_TOP = -15
		self.ESP_ROW_Y_BOTTOM = 2
		self.ESP_ROW_Y_WEIGHT = 9
		self.ESP_ROW_Y_BUTTON = 16
		self.ESP_ROW_Y_LEADER_ICON = 0
		self.ESP_ROW_X_BUTTON_PLUS = 58
		self.ESP_ROW_X_BUTTON_MINUS = 76
		# <!-- custom: With many met players, the old two-line Espionage target rows made +/- buttons, weight, EPs, and +per-turn text hard to see/click.
		# Use compact single-line rows instead of pagination so all targets remain in one scroll list.
		# Both layouts omit the repeated espionage commerce glyph; standard rows use that space for a larger leader portrait and move +/- beside it, while compact rows enlarge the portrait within the existing row.
		# Compact rows also omit the per-row "Weight:" and cost labels because their meaning is clear from context; the wider column anchors keep weight, EPs, and per-turn text separated. (GPT-5.5-Thinking + GPT-5.5? + GPT-5.5) -->
		self.SAS_FOREIGN_UI_ESP_COMPACT_ROWS_THRESH = None
		self.ESP_COMPACT_LEADER_ICON_SIZE = 28
		self.ESP_COMPACT_BUTTON_SIZE = 20
		self.ESP_COMPACT_ROW_X_ICON = 4
		self.ESP_COMPACT_ROW_X_BUTTON_PLUS = 34
		self.ESP_COMPACT_ROW_X_BUTTON_MINUS = 56
		self.ESP_COMPACT_ROW_X_NAME = 82
		self.ESP_COMPACT_ROW_X_WEIGHT = 340
		self.ESP_COMPACT_ROW_X_POINTS = 490
		self.ESP_COMPACT_ROW_X_AMOUNT = 690
		self.ESP_COMPACT_ROW_RIGHT_MARGIN = 6
		self.ESP_COMPACT_ROW_Y_TEXT = 3
		self.ESP_COMPACT_ROW_Y_BUTTON = 5
		self.nEspionageWidgetCount = 0
		self.ESP_iTargetPlayer = -1
		self.ESP_iActiveCityID = -1
		self.ESP_iSelectedMission = -1
		# <!-- custom: cached vanilla engine defines. (Claude code Sonnet 4.6) -->
		self.szLEADERHEAD_RANDOM = None
		# <!-- custom: Read at the first Players draw: the blank button that pads a leader with fewer traits than the most any leader has, so every row's attitude column lines up. (Claude code Opus 5.5) -->
		self.szEMPTY_BUTTON = None
		self.iMaxLeaderTraits = None

	def initPageText(self):
		# <!-- custom: cache Espionage tab static texts in initText like other tabs. (GPT-5.3-Codex) -->
		self.TEXT_ESPIONAGE_PASSIVE_EFFECTS = localText.getText("TXT_KEY_ESPIONAGE_SCREEN_PASSIVE_EFFECTS", ())
		self.TEXT_ESPIONAGE_MISSIONS = localText.getText("TXT_KEY_ESPIONAGE_SCREEN_MISSIONS", ())
		self.TEXT_ESPIONAGE_COST = localText.getText("TXT_KEY_ESPIONAGE_SCREEN_COST", ())
		self.TEXT_ESPIONAGE_WEIGHT = localText.getText("TXT_KEY_ESPIONAGE_SCREEN_SPENDING_WEIGHT", ())
		self.TEXT_ESPIONAGE_PASSIVE_AUTOMATIC = localText.getText("TXT_KEY_ESPIONAGE_PASSIVE_AUTOMATIC", ())
		self.TEXT_ESPIONAGE_MISSIONS_SPY = localText.getText("TXT_KEY_ESPIONAGE_MISSIONS_SPY", ())
		self.TEXT_ESPIONAGE_NO_SPY = localText.getText("TXT_KEY_ESPIONAGE_NO_SPY", ())
		self.TEXT_MISC_THRESHOLD = localText.getText("TXT_KEY_MISC_THRESHOLD", ())
		self.TEXT_CONCEPT_CITIES = localText.getText("TXT_KEY_CONCEPT_CITIES", ())

		self.TEXT_FAVORITES = localText.getText("TXT_KEY_PEDIA_FAVORITES", ())
		self.TEXT_REL_CONTACT = localText.getText("TXT_KEY_FOREIGN_ADVISOR_CONTACT", ())
		self.TEXT_CONCEPT_WAR = localText.getText("TXT_KEY_CONCEPT_WAR", ())
		self.TEXT_TRADE_DEFENSIVE_PACT = localText.getText("TXT_KEY_TRADE_DEFENSIVE_PACT_STRING", ())
		self.TEXT_TRADE_OPEN_BORDERS = localText.getText("TXT_KEY_TRADE_OPEN_BORDERS_STRING", ())
		self.TEXT_PITBOSS_TEAM = localText.getText("TXT_KEY_PITBOSS_TEAM", ())
		self.TEXT_MISC_VASSAL_SHORT = localText.getText("TXT_KEY_MISC_VASSAL_SHORT", ())
		self.LABEL_REL_CONTACT = SASTextScale.sasFontTagLabel + self.TEXT_REL_CONTACT + SASTextScale.SAS_FONT_TAG_CLOSE
		self.LABEL_CONCEPT_WAR = SASTextScale.sasFontTagLabel + self.TEXT_CONCEPT_WAR + SASTextScale.SAS_FONT_TAG_CLOSE
		self.LABEL_TRADE_DEFENSIVE_PACT = SASTextScale.sasFontTagLabel + self.TEXT_TRADE_DEFENSIVE_PACT + SASTextScale.SAS_FONT_TAG_CLOSE
		self.LABEL_TRADE_OPEN_BORDERS = SASTextScale.sasFontTagLabel + self.TEXT_TRADE_OPEN_BORDERS + SASTextScale.SAS_FONT_TAG_CLOSE
		self.LABEL_PITBOSS_TEAM = SASTextScale.sasFontTagLabel + self.TEXT_PITBOSS_TEAM + SASTextScale.SAS_FONT_TAG_CLOSE
		self.LABEL_MISC_VASSAL_SHORT = SASTextScale.sasFontTagLabel + self.TEXT_MISC_VASSAL_SHORT + SASTextScale.SAS_FONT_TAG_CLOSE

		# <!-- custom: precompute commonly used icon symbols (claude code sonnet 4.5) -->

		# <!-- custom: precompute formatted icon strings (claude code sonnet 4.5) -->

		# <!-- custom: i don't know what this is for, but since we renamed it to as of now just "Favorites:" to include favorite religions as well, may as well remove this alternative one -->
		# if FavoriteCivicDetector.isDetectionNecessary():
		# 	fcHeaderText = BugUtil.getPlainText("TXT_KEY_FOREIGN_ADVISOR_POSSIBLE_FAV_CIVICS")
		# else:
		# 	fcHeaderText = BugUtil.getPlainText("TXT_KEY_PEDIA_FAV_CIVIC")
		#fcHeaderText = BugUtil.getPlainText("TXT_KEY_PEDIA_FAVORITES")

		# <!-- custom: perf opt: looks like this can be moved to init entirely if i'm not mistaken. -->
		# <!-- custom: szReligionIconStr/szTradeIconStr/szTradeCommerceIconStr are cached icon values for performance (claude code sonnet 4.5) -->
		# <!-- custom: Civ and Traits name the icons each row now shows after the leader; St.R, Holy, R# and C# name the state religion, its holy city and the two attitude modifiers, whose columns had no header (the user, 2026-11-29); Holy went when its star moved before R#'s value (2026-12-05). (Claude code Opus 5.5) -->
		# <!-- custom: The headers in two parts, up to Traits and after it, so drawForeignDetailsTable puts the extra traits' blank labels between them by position.
		# It had one list and found Traits by comparing each label's text with it, which would put the blanks after any other header that read the same.
		# (the user, 2026-11-30) (Claude code Opus 5.5) -->
		self.headerTextsToTraits = (
			BugUtil.getPlainText("TXT_KEY_FOREIGN_ADVISOR_ABBR_LEADER"),
			BugUtil.getPlainText("TXT_KEY_SAS_FOREIGN_ADVISOR_ABBR_CIV"),
			BugUtil.getPlainText("TXT_KEY_SAS_FOREIGN_ADVISOR_ABBR_TRAITS"),
		)
		self.headerTextsAfterTraits = (
			BugUtil.getPlainText("TXT_KEY_FOREIGN_ADVISOR_ABBR_ATTITUDE"),
			BugUtil.getPlainText("TXT_KEY_SAS_FOREIGN_ADVISOR_ABBR_STATE_RELIGION"),
			BugUtil.getPlainText("TXT_KEY_SAS_FOREIGN_ADVISOR_ABBR_RELIGION_ATTITUDE"),
			BugUtil.getPlainText("TXT_KEY_SAS_FOREIGN_ADVISOR_ABBR_FAV_RELIGION"),
			SASVisuals.Font.TRADE_CHAR,
			SASVisuals.Font.TRADE_CHAR + SASVisuals.Yield.COMMERCE_CHAR,
			BugUtil.getPlainText("TXT_KEY_CIVICOPTION_ABBR_GOVERNMENT"),
			BugUtil.getPlainText("TXT_KEY_CIVICOPTION_ABBR_LEGAL"),
			BugUtil.getPlainText("TXT_KEY_CIVICOPTION_ABBR_LABOR"),
			BugUtil.getPlainText("TXT_KEY_CIVICOPTION_ABBR_ECONOMY"),
			BugUtil.getPlainText("TXT_KEY_CIVICOPTION_ABBR_RELIGION"),
			BugUtil.getPlainText("TXT_KEY_SAS_FOREIGN_ADVISOR_ABBR_CIVIC_ATTITUDE"),
			BugUtil.getPlainText("TXT_KEY_SAS_FOREIGN_ADVISOR_ABBR_FAV_CIVIC"),
		)
		# <!-- custom: The name column's header, apart from the lists as it is drawn only while SAS_FOREIGN_UI_DETAILS_NAMES_ON shows the names. (Claude code Opus 5.5) -->
		self.TEXT_HEADER_NAME = BugUtil.getPlainText("TXT_KEY_SAS_FOREIGN_ADVISOR_ABBR_NAME")

	def updatePageLayout(self):
		self.ESP_X_SCREEN = self.X_SCREEN
		self.ESP_Y_SCREEN = self.Y_SCREEN
		self.ESP_W_SCREEN = self.W_SCREEN
		self.ESP_H_SCREEN = self.H_SCREEN
		# <!-- custom: Espionage geometry is runtime-dependent (resolution + advisor bounds), so keep it in the shared runtime layout method. (GPT-5.3-Codex) -->
		self.ESP_X_MAIN_PANE = -self.ESP_MAIN_BLEED_X
		self.ESP_Y_MAIN_PANE = self.ESP_Y_MAIN_PANE_BASE - self.ESP_MAIN_BLEED_Y
		self.ESP_W_MAIN_PANE = self.ESP_W_SCREEN + (2 * self.ESP_MAIN_BLEED_X)
		self.ESP_H_MAIN_PANE = (self.Y_BOTTOM_PANEL - self.ESP_Y_MAIN_PANE) + self.ESP_MAIN_BLEED_Y
		self.ESP_X_LEFT_PANE = self.ESP_OUTER_MARGIN
		self.ESP_Y_LEFT_PANE = self.ESP_Y_MAIN_PANE + self.ESP_OUTER_MARGIN
		self.ESP_W_LEFT_PANE = max(self.ESP_LEFT_PANE_WIDTH_MIN, self.ESP_W_SCREEN * self.ESP_LEFT_PANE_WIDTH_PERCENT / 100)
		self.ESP_H_LEFT_PANE = max(self.ESP_LEFT_PANE_HEIGHT_MIN, self.ESP_H_MAIN_PANE - self.ESP_OUTER_MARGIN)
		self.ESP_X_SCROLL = self.ESP_X_LEFT_PANE + self.ESP_INNER_MARGIN
		self.ESP_Y_SCROLL = self.ESP_Y_LEFT_PANE + self.ESP_INNER_MARGIN
		self.ESP_W_SCROLL = max(self.ESP_SCROLL_WIDTH_MIN, self.ESP_W_LEFT_PANE - (2 * self.ESP_INNER_MARGIN))
		self.ESP_H_SCROLL = max(self.ESP_SCROLL_HEIGHT_MIN, self.ESP_H_LEFT_PANE - (2 * self.ESP_INNER_MARGIN))
		self.ESP_X_TOTAL_PANE = self.ESP_X_LEFT_PANE + self.ESP_W_LEFT_PANE + self.ESP_PANEL_GAP
		self.ESP_Y_TOTAL_PANE = self.ESP_Y_LEFT_PANE
		self.ESP_W_TOTAL_PANE = max(self.ESP_TOTAL_PANE_WIDTH_MIN, self.ESP_W_SCREEN - self.ESP_X_TOTAL_PANE - self.ESP_OUTER_MARGIN)
		self.ESP_X_RIGHT_PANE = self.ESP_X_TOTAL_PANE
		# <!-- custom: no separate top-summary pane in active layout; right pane starts at top and uses full height. (GPT-5.3-Codex) -->
		self.ESP_Y_RIGHT_PANE = self.ESP_Y_LEFT_PANE
		self.ESP_W_RIGHT_PANE = self.ESP_W_TOTAL_PANE
		self.ESP_H_RIGHT_PANE = self.ESP_H_LEFT_PANE
		self.ESP_X_CITY_LIST = self.ESP_X_RIGHT_PANE + self.ESP_INNER_MARGIN
		self.ESP_Y_CITY_LIST = self.ESP_Y_RIGHT_PANE + self.ESP_CITY_LIST_TOP_OFFSET
		self.ESP_W_CITY_LIST = max(self.ESP_CITY_LIST_WIDTH_MIN, self.ESP_W_RIGHT_PANE * self.ESP_CITY_LIST_WIDTH_PERCENT / 100)
		self.ESP_H_CITY_LIST = max(self.ESP_CITY_LIST_HEIGHT_MIN, self.ESP_H_RIGHT_PANE - (self.ESP_CITY_LIST_TOP_OFFSET + self.ESP_INNER_MARGIN))
		self.ESP_X_EFFECTS_LIST = self.ESP_X_CITY_LIST + self.ESP_W_CITY_LIST + self.ESP_INNER_MARGIN
		self.ESP_Y_EFFECTS_LIST = self.ESP_Y_CITY_LIST
		self.ESP_W_EFFECTS_COSTS_LIST = max(self.ESP_EFFECTS_COSTS_WIDTH_MIN, self.ESP_W_RIGHT_PANE * self.ESP_EFFECTS_COSTS_WIDTH_PERCENT / 100)
		self.ESP_W_EFFECTS_LIST = max(self.ESP_EFFECTS_WIDTH_MIN, self.ESP_W_RIGHT_PANE - (self.ESP_X_EFFECTS_LIST - self.ESP_X_RIGHT_PANE) - self.ESP_EFFECTS_COSTS_GAP - self.ESP_W_EFFECTS_COSTS_LIST - self.ESP_INNER_MARGIN)
		self.ESP_H_EFFECTS_LIST = max(self.ESP_EFFECTS_HEIGHT_MIN, (self.ESP_H_CITY_LIST / self.ESP_EFFECTS_HEIGHT_DIVISOR) - self.ESP_EFFECTS_HEIGHT_OFFSET)
		self.ESP_X_EFFECTS_COSTS_LIST = self.ESP_X_EFFECTS_LIST + self.ESP_W_EFFECTS_LIST + self.ESP_EFFECTS_COSTS_GAP
		self.ESP_Y_EFFECTS_COSTS_LIST = self.ESP_Y_EFFECTS_LIST
		self.ESP_H_EFFECTS_COSTS_LIST = self.ESP_H_EFFECTS_LIST
		self.ESP_X_MISSIONS_LIST = self.ESP_X_EFFECTS_LIST
		self.ESP_Y_MISSIONS_LIST = self.ESP_Y_EFFECTS_LIST + self.ESP_H_EFFECTS_LIST + self.ESP_MISSIONS_TOP_GAP
		self.ESP_W_MISSIONS_LIST = self.ESP_W_EFFECTS_LIST
		self.ESP_H_MISSIONS_LIST = max(self.ESP_MISSIONS_HEIGHT_MIN, self.ESP_H_CITY_LIST * self.ESP_MISSIONS_HEIGHT_NUMERATOR / self.ESP_MISSIONS_HEIGHT_DENOMINATOR)
		self.ESP_X_MISSIONS_COSTS_LIST = self.ESP_X_MISSIONS_LIST + self.ESP_W_MISSIONS_LIST + self.ESP_EFFECTS_COSTS_GAP
		self.ESP_Y_MISSIONS_COSTS_LIST = self.ESP_Y_MISSIONS_LIST
		self.ESP_W_MISSIONS_COSTS_LIST = self.ESP_W_EFFECTS_COSTS_LIST
		self.ESP_H_MISSIONS_COSTS_LIST = self.ESP_H_MISSIONS_LIST
		self.ESP_X_MISSION_BUTTON = self.ESP_X_MISSIONS_LIST
		self.ESP_Y_MISSION_BUTTON = self.ESP_Y_MISSIONS_LIST + self.ESP_H_MISSIONS_LIST + self.ESP_MISSION_BUTTON_TOP_GAP
		self.ESP_W_MISSION_BUTTON = self.ESP_W_MISSIONS_LIST + self.ESP_W_MISSIONS_COSTS_LIST + self.ESP_EFFECTS_COSTS_GAP
		self.ESP_H_MISSION_BUTTON = self.ESP_MISSION_BUTTON_HEIGHT
		self.ESP_ROW_X_RIGHT = max(self.ESP_ROW_X_RIGHT_MIN, self.ESP_W_SCROLL - self.ESP_ROW_X_RIGHT_OFFSET)

	def updatePageGlyphs(self):
		# <!-- custom: add "Willing to become a vassal" type of button as it is useful for the human player to see it in UI in the glances tab.
		# Added with the help of claude sonnet 4.5 and gemini 3 pro thanks; check if accurate -->
		# <!-- custom: labelText rather than the old file's smallSymbol, which repeated it. See KI#1110. (Claude code Opus 5.5) -->
		self.WILLING_VASSAL_ICON = labelText(SASVisuals.DynamicFont.getChar(FontSymbols.SILVER_STAR_CHAR)) # using a crown/strength symbol for vassalization
		self.MASTER_ICON = labelText(SASVisuals.DynamicFont.getChar(FontSymbols.STAR_CHAR)) # for the Relations tab
		self.VASSAL_ICON = labelText(SASVisuals.DynamicFont.getChar(FontSymbols.STRENGTH_CHAR))  # or use a different symbol

	# <!-- custom: At each opening the selection is the viewed leader again, as in the shared code before the split. (Claude code Opus 5.5) -->
	def resetPageState(self):
		self.iSelectedLeader = self.iActiveLeader
		self.listSelectedLeaders = []
		#self.listSelectedLeaders.append(self.iSelectedLeader)

	def handlePageInputFirst(self, inputClass):
		if (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED):
			# <!-- custom: A left click on a Glance attitude cell selected its leader and redrew the tab, which shows no selection, so it did nothing visible.
			# It now opens the Info screen's Score tab, whose attitude cells open this tab back (the user, 2026-11-21). (Claude code Opus 5.5) -->
			if self.getPageKey() == "GLANCE" and (inputClass.getButtonType() == WidgetTypes.WIDGET_LEADERHEAD_RELATIONS or inputClass.getButtonType() == WidgetTypes.WIDGET_LH_GLANCE) and (inputClass.getFlags() & MouseFlags.MOUSE_LBUTTONUP):
				import CvScreensInterface
				self.getScreen().hideScreen()
				CvScreensInterface.showInfoScreen([CvScreensInterface.infoScreen.iScoreID, 0])
				return 1
			if self.getPageKey() == "RELATIONS" and inputClass.getFunctionName().startswith(RELATIONS_TOGGLE):
				self.toggleRelationsShown(inputClass.getData1())
				self.drawContents(False)
				return 1
			if (inputClass.getFunctionName() == self.GLANCE_BUTTON):
				self.handlePlusMinusToggle()
				return 1
			# <!-- custom: glance tab column pagination arrows (Claude Code Sonnet 4.6) -->
			elif self.glanceLeftArrowID and inputClass.getFunctionName() + str(inputClass.getID()) == self.glanceLeftArrowID:
				self.iGlancePage = max(0, self.iGlancePage - 1)
				self.drawContents(False)
				return 1
			elif self.glanceRightArrowID and inputClass.getFunctionName() + str(inputClass.getID()) == self.glanceRightArrowID:
				self.iGlancePage = min(self.iGlanceNumPages - 1, self.iGlancePage + 1)
				self.drawContents(False)
				return 1
			# <!-- custom: The portrait left click and the Shift key, moved from CvForeignAdvisorCommon's handleInput, as only these pages read the selection and Shift. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			elif (inputClass.getButtonType() == WidgetTypes.WIDGET_LEADERHEAD or inputClass.getButtonType() == WidgetTypes.WIDGET_LEADERHEAD_RELATIONS) and (inputClass.getFlags() & MouseFlags.MOUSE_LBUTTONUP):
				self.iSelectedLeader = inputClass.getData1()
				# <!-- custom: Shift adds or removes a leader; a plain click on the only selected one returns to the overview, which had taken another tab and back. (Claude code Opus 5.5) -->
				if self.iShiftKeyDown == 1 and self.iSelectedLeader not in self.listSelectedLeaders:
					self.listSelectedLeaders.append(self.iSelectedLeader)
				elif self.iShiftKeyDown == 1:
					self.listSelectedLeaders.remove(self.iSelectedLeader)
				elif self.listSelectedLeaders == [self.iSelectedLeader]:
					self.listSelectedLeaders = []
				else:
					self.listSelectedLeaders = [self.iSelectedLeader]
				self.drawContents(False)
				return 1
		elif (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER):
			if (inputClass.getData() == int(InputTypes.KB_LSHIFT) or inputClass.getData() == int(InputTypes.KB_RSHIFT)):
				self.iShiftKeyDown = inputClass.getID()
				return 1
		return None

	def handlePageInputLast(self, inputClass):
		if (self.getPageKey() == "ESPIONAGE"):
			self.ESP_iActivePlayer = self.iActiveLeader
			return self.handleEspionageInput(inputClass)
		return 0

	def updatePage(self):
		if (self.getPageKey() == "ESPIONAGE" and CyInterface().isDirty(InterfaceDirtyBits.Espionage_Advisor_DIRTY_BIT)):
			CyInterface().setDirty(InterfaceDirtyBits.Espionage_Advisor_DIRTY_BIT, False)
			self.refreshEspionageScreen()

	def widenEspionageLeftPaneForCompactRows(self):
		iLeftPaneWidth = min(self.ESP_W_LEFT_PANE + self.ESP_COMPACT_LEFT_PANE_EXTRA, max(self.ESP_W_LEFT_PANE, self.ESP_W_SCREEN - self.ESP_COMPACT_RIGHT_PANE_WIDTH_MIN - self.ESP_OUTER_MARGIN))
		if iLeftPaneWidth == self.ESP_W_LEFT_PANE:
			return
		self.ESP_W_LEFT_PANE = iLeftPaneWidth
		self.ESP_W_SCROLL = max(self.ESP_SCROLL_WIDTH_MIN, self.ESP_W_LEFT_PANE - (2 * self.ESP_INNER_MARGIN))
		self.ESP_X_TOTAL_PANE = self.ESP_X_LEFT_PANE + self.ESP_W_LEFT_PANE + self.ESP_PANEL_GAP
		self.ESP_W_TOTAL_PANE = max(self.ESP_TOTAL_PANE_WIDTH_MIN, self.ESP_W_SCREEN - self.ESP_X_TOTAL_PANE - self.ESP_OUTER_MARGIN)
		self.ESP_X_RIGHT_PANE = self.ESP_X_TOTAL_PANE
		self.ESP_W_RIGHT_PANE = self.ESP_W_TOTAL_PANE
		self.ESP_X_CITY_LIST = self.ESP_X_RIGHT_PANE + self.ESP_INNER_MARGIN
		self.ESP_W_CITY_LIST = max(self.ESP_CITY_LIST_WIDTH_MIN, self.ESP_W_RIGHT_PANE * self.ESP_CITY_LIST_WIDTH_PERCENT / 100)
		self.ESP_X_EFFECTS_LIST = self.ESP_X_CITY_LIST + self.ESP_W_CITY_LIST + self.ESP_INNER_MARGIN
		self.ESP_W_EFFECTS_COSTS_LIST = max(self.ESP_EFFECTS_COSTS_WIDTH_MIN, self.ESP_W_RIGHT_PANE * self.ESP_EFFECTS_COSTS_WIDTH_PERCENT / 100)
		self.ESP_W_EFFECTS_LIST = max(self.ESP_EFFECTS_WIDTH_MIN, self.ESP_W_RIGHT_PANE - (self.ESP_X_EFFECTS_LIST - self.ESP_X_RIGHT_PANE) - self.ESP_EFFECTS_COSTS_GAP - self.ESP_W_EFFECTS_COSTS_LIST - self.ESP_INNER_MARGIN)
		self.ESP_X_EFFECTS_COSTS_LIST = self.ESP_X_EFFECTS_LIST + self.ESP_W_EFFECTS_LIST + self.ESP_EFFECTS_COSTS_GAP
		self.ESP_X_MISSIONS_LIST = self.ESP_X_EFFECTS_LIST
		self.ESP_W_MISSIONS_LIST = self.ESP_W_EFFECTS_LIST
		self.ESP_X_MISSIONS_COSTS_LIST = self.ESP_X_MISSIONS_LIST + self.ESP_W_MISSIONS_LIST + self.ESP_EFFECTS_COSTS_GAP
		self.ESP_W_MISSIONS_COSTS_LIST = self.ESP_W_EFFECTS_COSTS_LIST
		self.ESP_X_MISSION_BUTTON = self.ESP_X_MISSIONS_LIST
		self.ESP_W_MISSION_BUTTON = self.ESP_W_MISSIONS_LIST + self.ESP_W_MISSIONS_COSTS_LIST + self.ESP_EFFECTS_COSTS_GAP
		self.ESP_ROW_X_RIGHT = max(self.ESP_ROW_X_RIGHT_MIN, self.ESP_W_SCROLL - self.ESP_ROW_X_RIGHT_OFFSET)

	def drawEspionage(self, bInitial):
		# <!-- custom: render Espionage directly as a native Foreign Advisor tab (no helper wrapper object). (GPT-5.3-Codex) -->
		self.ESP_iActivePlayer = self.iActiveLeader
		if self.ESP_iTargetPlayer == -1:
			self.ESP_iActiveCityID = -1
			self.ESP_iSelectedMission = -1
		self.drawEspionageContents()
		# <!-- custom: compact Espionage rows remove repeated labels/icons to keep SAS48 controls readable, so keep a quiet Sevopedia legend link for the field meanings.
		# Base AdvCiv's two-line rows crowded each weight and "per Turn" into the next row with 48 civilizations. See KI#134.5. (GPT-5.5-Thinking + GPT-5.5? + Claude code Opus 5.5) -->
		placeAdvisorLegendLink(self, "CONCEPT_SAS_FOREIGN_ADVISOR_ESPIONAGE_LEGEND", self.W_SCREEN - 12, self.Y_TITLE)
		self.refreshEspionageScreen()

	# <!-- custom: Show the same AI attitude icon, signed score and hover breakdown as Glance (the user, 2026-11-21, Civ4ScreenShot0209).
	# hasAttitude checks contact between the two leaders.
	# Also check the real player's contact with both: a selected or debug-perspective leader can outlast the view that exposed it.
	# Use the same gate for the score and the native hover. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	# <!-- custom: bShort leaves out the attitude's word, as 48 leaders have no room for it; its icon, score and hover stay. See KI#134.6. (Claude code Opus 5.5) -->
	def getRelationsLabel(self, iPlayer, iTarget, bShort=False):
		eWidget = WidgetTypes.WIDGET_GENERAL
		if not AttitudeUtil.hasAttitude(iPlayer, iTarget):
			return u"", eWidget
		pPlayer = gc.getPlayer(iPlayer)
		iPlayerTeam = pPlayer.getTeam()
		iTargetTeam = gc.getPlayer(iTarget).getTeam()
		game = gc.getGame()
		if not game.isDebugMode():
			iViewerTeam = game.getActiveTeam()
			pViewerTeam = gc.getTeam(iViewerTeam)
			if ((iPlayerTeam != iViewerTeam and not pViewerTeam.isHasMet(iPlayerTeam)) or
				(iTargetTeam != iViewerTeam and not pViewerTeam.isHasMet(iTargetTeam))):
				return u"", eWidget

		parts = []
		# <!-- custom: A symbol each, Glance's for a vassal; with the words Vassal and Master, and parentheses around the whole, neighbours' labels overlapped. See KI#134.6. (Claude code Opus 5.5) -->
		if gc.getTeam(iPlayerTeam).isVassal(iTargetTeam):
			parts.append(self.VASSAL_ICON)
		elif gc.getTeam(iTargetTeam).isVassal(iPlayerTeam):
			parts.append(self.MASTER_ICON)
		if not pPlayer.isHuman():
			iAttitude = pPlayer.AI_getAttitude(iTarget)
			szIcon = SASVisuals.Attitude.getIcon(iAttitude)
			szDesc = gc.getAttitudeInfo(iAttitude).getDescription()
			szScore = BugUtil.colorText(u"%+d" % AttitudeUtil.getAttitudeCount(iPlayer, iTarget), SASVisuals.Attitude.getColor(iAttitude))
			if bShort:
				parts.append(szIcon + szScore)
			else:
				parts.append(u"%s %s %s" % (szIcon, szDesc, szScore))
			eWidget = WidgetTypes.WIDGET_LEADERHEAD_RELATIONS
		if parts:
			return u" ".join(parts), eWidget
		return u"", eWidget

	def drawRelations(self, bInitial):
		# <!-- custom: The selection changes in handlePageInputFirst now, on a click; changed here, at each redraw, it selected our own leader when the game refreshed the tab. (Claude code Opus 5.5) -->
		if bInitial:
			self.listSelectedLeaders = []
		# <!-- custom: Every leader sits around an oval, ours at the top, vassals beside their master, with lines between them.
		# It was a half circle with our leader above it (K-Mod's and RJG's, inherited from BtS), where everyone's lines, open borders and plain contact included, filled the middle: 24 civilizations already made a web no line could be followed in, on a beige background (the user's idea, after Civ3's, 2026-12-04).
		# A click on a leader shows only its relations. See KI#134.6. (Claude code Opus 5.5) -->
		screen = self.getScreen()
		aiLeaders = self.getRelationsRing()
		# <!-- custom: A selected leader eliminated meanwhile has no portrait left to click, and hid every line (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.listSelectedLeaders = [iPlayer for iPlayer in self.listSelectedLeaders if iPlayer in aiLeaders]
		iBaseLeader = self.iActiveLeader
		if len(self.listSelectedLeaders) == 1:
			iBaseLeader = self.listSelectedLeaders[0]
		iTop = RELATIONS_MARGIN_Y
		iHeight = self.H_SCREEN - 2 * RELATIONS_MARGIN_Y
		iOvalHeight = iHeight - RELATIONS_LEGEND_ROW
		szCanvas = self.getNextWidgetName()
		screen.addDrawControl(szCanvas, SASVisuals.InterfaceArt.SAS_GRAPH_BACKGROUND, 0, iTop, self.W_SCREEN, iHeight, WidgetTypes.WIDGET_GENERAL, -1, -1)

		# <!-- custom: Larger portraits for few leaders, as before, and smaller ones once the oval is crowded. (Claude code Opus 5.5) -->
		iSize = self.W_LEADER
		if len(aiLeaders) <= RELATIONS_FEW_LEADERS:
			iSize = iSize * 3 / 2
		aPoints = SASGraphPlan.planOval(len(aiLeaders), self.W_SCREEN, iOvalHeight, iSize)
		iSize = SASGraphPlan.getOvalSize(len(aiLeaders), iSize)
		# <!-- custom: One selected leader moves to the oval's center, its seat left empty until it is unselected: from its seat, its lines crossed the web and ran past other portraits, while from the center they overlap one another much less, so each can be followed (the user's idea, 2026-12-10).
		# With several selected, as with Shift + click, they stay in their seats, as only one can take the center. (Claude code Opus 5.5) -->
		if len(self.listSelectedLeaders) == 1:
			aPoints[aiLeaders.index(self.listSelectedLeaders[0])] = SASGraphPlan.getOvalCenter(self.W_SCREEN, iOvalHeight)

		# <!-- custom: The lines, under the portraits. (Claude code Opus 5.5) -->
		self.iRelationsLines = 0
		aLines = []
		for i in range(len(aiLeaders)):
			for j in range(i):
				if self.listSelectedLeaders and aiLeaders[i] not in self.listSelectedLeaders and aiLeaders[j] not in self.listSelectedLeaders:
					continue
				aKinds = [iKind for iKind in self.getRelationKinds(aiLeaders[i], aiLeaders[j]) if self.getRelationsShown() & (1 << iKind)]
				for iLine in range(len(aKinds)):
					aLines.append((-aKinds[iLine], i, j, iLine))
		# <!-- custom: The weakest relations first, so a war is never under open borders. (Claude code Opus 5.5) -->
		aLines.sort()
		for (iKind, i, j, iLine) in aLines:
			self.drawRelationsLine(screen, szCanvas, aPoints[i], aPoints[j], -iKind, iLine * RELATIONS_LINE_STEP)

		for i in range(len(aiLeaders)):
			iPlayer = aiLeaders[i]
			player = gc.getPlayer(iPlayer)
			(iX, iY) = aPoints[i]
			iY += iTop
			szLeaderHead = self.getNextWidgetName()
			screen.addCheckBoxGFC(szLeaderHead, gc.getLeaderHeadInfo(player.getLeaderType()).getButton(), SASVisuals.InterfaceArt.BUTTON_HILITE_SQUARE, iX - iSize / 2, iY - iSize / 2, iSize, iSize, WidgetTypes.WIDGET_LEADERHEAD, iPlayer, iBaseLeader, ButtonStyles.BUTTON_STYLE_LABEL)
			screen.setState(szLeaderHead, iPlayer in self.listSelectedLeaders)
			# <!-- custom: The name selects its leader too, as the portrait does, so SASPilot's 'uipress text=gandhi' works. (Claude code Opus 5.5) -->
			screen.setText(self.getNextWidgetName(), "", labelText(player.getName()), CvUtil.FONT_CENTER_JUSTIFY, iX, iY + iSize / 2 + 2, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_LEADERHEAD, iPlayer, iBaseLeader)
			# <!-- custom: The attitude is toward iBaseLeader, the selected leader, as K-Mod's already was: the active player until another is selected.
			# setText sends clicks to handleInput, like the portrait. (GPT-6.2-Sol + Claude code Opus 5.5) -->
			szText, eWidget = self.getRelationsLabel(iPlayer, iBaseLeader, len(aiLeaders) > SASGraphPlan.OVAL_MANY)
			if szText:
				screen.setText(self.getNextWidgetName(), "", labelText(szText), CvUtil.FONT_CENTER_JUSTIFY, iX, iY + iSize / 2 + 20, 0, FontTypes.GAME_FONT, eWidget, iPlayer, iBaseLeader)

		placeAdvisorLegendLink(self, "CONCEPT_SAS_FOREIGN_ADVISOR_RELATIONS_LEGEND", self.W_SCREEN - 12, self.Y_TITLE)
		# <!-- custom: A click on a type in the legend shows or hides its lines, and the choice is kept for later games; open borders alone can fill the page (the user's idea, 2026-12-04). (Claude code Opus 5.5) -->
		# <!-- custom: The legend sits on its own row under the oval; it was a panel at the left, where leaders' names ran into it (the user's suggestion, 2026-12-04).
		# A hint beside it repeated what the Sevopedia legend above explains, so it was dropped (the user's suggestion, 2026-12-10). (Claude code Opus 5.5) -->
		iY = iOvalHeight + RELATIONS_LEGEND_ROW / 2 - 4
		iX = self.W_SCREEN - self.X_LEGEND
		for (iKind, szLabel) in ((RELATIONS_CONTACT, self.LABEL_REL_CONTACT), (RELATIONS_BORDERS, self.LABEL_TRADE_OPEN_BORDERS), (RELATIONS_VASSAL, self.LABEL_MISC_VASSAL_SHORT), (RELATIONS_TEAM, self.LABEL_PITBOSS_TEAM), (RELATIONS_PACT, self.LABEL_TRADE_DEFENSIVE_PACT), (RELATIONS_WAR, self.LABEL_CONCEPT_WAR)):
			bShown = (self.getRelationsShown() & (1 << iKind)) != 0
			iWidth = CyInterface().determineWidth(szLabel)
			if not bShown:
				szLabel = localText.changeTextColor(szLabel, SASVisuals.Color.GREY)
			screen.setText(RELATIONS_TOGGLE + str(iKind), "", szLabel, CvUtil.FONT_RIGHT_JUSTIFY, iX, iTop + iY - 10, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, iKind, -1)
			iX -= iWidth + self.MARGIN_LEGEND
			if bShown:
				self.drawRelationsLine(screen, szCanvas, (iX - RELATIONS_LEGEND_SAMPLE, iY), (iX, iY), iKind, 0)
			iX -= RELATIONS_LEGEND_SAMPLE + 2 * self.MARGIN_LEGEND

	# <!-- custom: The types of relations shown, one bit each, kept in BUG's settings: one choice for the overview, at first wars, pacts, teams and vassals, and one while leaders are selected, at first all. (Claude code Opus 5.5) -->
	def getRelationsShown(self):
		if self.listSelectedLeaders:
			return AdvisorOpt.getRelationsShownSelected()
		return AdvisorOpt.getRelationsShown()

	def toggleRelationsShown(self, iKind):
		iShown = self.getRelationsShown() ^ (1 << iKind)
		if self.listSelectedLeaders:
			AdvisorOpt.setRelationsShownSelected(iShown)
		else:
			AdvisorOpt.setRelationsShown(iShown)
		BugOptions.getOptions("Advisors").write()

	# <!-- custom: The leaders the player may see, ours first, then around the oval with each master between its vassals, so their lines stay short. (Claude code Opus 5.5) -->
	def getRelationsRing(self):
		pActiveTeam = gc.getTeam(gc.getPlayer(self.iActiveLeader).getTeam())
		dGroups = {}
		for iPlayer in range(gc.getMAX_PLAYERS()):
			player = gc.getPlayer(iPlayer)
			# <!-- custom: Our leader always stays, as before, even eliminated: without it the order below had no start and the tab failed (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if iPlayer != self.iActiveLeader:
				if not player.isAlive() or player.isBarbarian() or player.isMinorCiv():
					continue
				# <!-- custom: Debug Mode shows everyone, met or not, as there one is omniscient and wants the whole web, such as for a screenshot; see KI#134.6 and KI#142. (Claude code Opus 5.5) -->
				if not gc.getGame().isDebugMode() and not pActiveTeam.isHasMet(player.getTeam()):
					continue
			iGroup = player.getTeam()
			for iMaster in range(gc.getMAX_TEAMS()):
				if gc.getTeam(player.getTeam()).isVassal(iMaster):
					iGroup = iMaster
			dGroups.setdefault(iGroup, []).append(iPlayer)
		aiLeaders = []
		for iGroup in sorted(dGroups):
			aiMasters = [iPlayer for iPlayer in dGroups[iGroup] if gc.getPlayer(iPlayer).getTeam() == iGroup]
			aiVassals = [iPlayer for iPlayer in dGroups[iGroup] if iPlayer not in aiMasters]
			aiLeaders += aiVassals[:len(aiVassals) / 2] + aiMasters + aiVassals[len(aiVassals) / 2:]
		iFirst = aiLeaders.index(self.iActiveLeader)
		return aiLeaders[iFirst:] + aiLeaders[:iFirst]

	# <!-- custom: What links two leaders, the strongest first; open borders and a pact can go together, as before. (Claude code Opus 5.5) -->
	def getRelationKinds(self, iFirst, iSecond):
		iFirstTeam = gc.getPlayer(iFirst).getTeam()
		iSecondTeam = gc.getPlayer(iSecond).getTeam()
		pFirstTeam = gc.getTeam(iFirstTeam)
		if iFirstTeam == iSecondTeam:
			return [RELATIONS_TEAM]
		if pFirstTeam.isVassal(iSecondTeam) or gc.getTeam(iSecondTeam).isVassal(iFirstTeam):
			return [RELATIONS_VASSAL]
		if not pFirstTeam.isHasMet(iSecondTeam):
			return []
		if pFirstTeam.isAtWar(iSecondTeam):
			return [RELATIONS_WAR]
		aKinds = []
		if pFirstTeam.isDefensivePact(iSecondTeam):
			aKinds.append(RELATIONS_PACT)
		if pFirstTeam.isOpenBorders(iSecondTeam):
			aKinds.append(RELATIONS_BORDERS)
		if not aKinds:
			aKinds.append(RELATIONS_CONTACT)
		return aKinds

	def drawRelationsLine(self, screen, szCanvas, tFrom, tTo, iKind, iOffset):
		(szColor, iThickness) = RELATIONS_KINDS[iKind]
		eColor = getattr(SASVisuals.Color, szColor)
		# <!-- custom: The interface draws lines 1 px wide, so a thicker one is several side by side. (Claude code Opus 5.5) -->
		bFlat = abs(tTo[0] - tFrom[0]) > abs(tTo[1] - tFrom[1])
		for iSide in range(iOffset, iOffset + iThickness):
			iX = iSide
			iY = 0
			if bFlat:
				iX = 0
				iY = iSide
			screen.addLineGFC(szCanvas, "RelationsLine%d" % self.iRelationsLines, tFrom[0] + iX, tFrom[1] + iY, tTo[0] + iX, tTo[1] + iY, eColor)
			self.iRelationsLines += 1

	# <!-- custom: The Details tab's own functions are named ForeignDetails, such as collectForeignDetailsRows and drawForeignDetailsRow, as Details alone would grep among other screens' details.
	# SASPilot's command is 'foreigndetails' for the same reason (the user, 2026-11-29). (Claude code Opus 5.5) -->
	def drawDetails (self, bInitial):
		# <!-- custom: always use the unified table-style layout (drawForeignDetailsTable) for stable column behavior with UI scaling and scrolling. (GPT-5.3-Codex) -->
		self.drawForeignDetailsTable(bInitial)

	def drawInfoOriginal (self, bInitial):
		# ForeignAdvisorPrint ("Entered drawInfo")

		screen = self.getScreen()

		# Get the Players
		playerActive = gc.getPlayer(self.iActiveLeader)

		# Put everything inside a main panel, so we get vertical scrolling
		mainPanelName = self.getNextWidgetName()

		#screen.addPanel(mainPanelName, "", "", True, True, 50, 100, self.W_SCREEN - 100, self.H_SCREEN - 200, PanelStyles.PANEL_STYLE_EMPTY)
		# <advc.066> Replacing the above (same as in drawActive)
		# <!-- custom: remove the margins same as in the other foreign advisor tabs after our changes, similarly to what gemini 3 pro advised in its solution thanks.
		# Note: a negative leftRightMargin value such as -3 allows to remove the last yellow edges that remain at 0 it seems, not applied here for beautification -->
		# leftRightMargin = 25
		# topBottomMargin = 50
		leftRightMargin = 0
		# <!-- custom: 43 is a bit nicer as it overflows less on the top and bottom, but we lose one leader row with it with the current inter row spacing as of now, so keep 42 rather despite the slight overflowing outside the top and bottom edges as of now -->
		topBottomMargin = 42
		mainPanelWidth = self.W_SCREEN - 2 * leftRightMargin
		mainPanelHeight = self.H_SCREEN - 2 * topBottomMargin

		# <!-- custom: hoist for performance optimization, done with the help of gemini 3 pro thanks -->
		bDebugMode = gc.getGame().isDebugMode()
		playerActiveTeam = playerActive.getTeam()

		if not bDebugMode:
			hasMetCount = gc.getTeam(playerActiveTeam).getHasMetCivCount(True)
			if hasMetCount > 0: # 100 was just a guess, but it seems like this is the exact height of a row.
				mainPanelHeight = min(mainPanelHeight, 100 * hasMetCount)
		screen.addPanel(mainPanelName, "", "", True, True, leftRightMargin, topBottomMargin, mainPanelWidth, mainPanelHeight, PanelStyles.PANEL_STYLE_EMPTY)
		# </advc.066>

		ltCivicOptions = range (gc.getNumCivicOptionInfos())

		# <!-- custom: add spacing so the parts of the row is not stuck to the other ones too tight quite similarly to how per gemini 3 pro's suggested as part of its solution thanks -->
		# This adds spaces to separate 'Current Civics' from 'Favorites'
		# szSeparator = ""
		szSeparator = "                                                                         "
		# <!-- custom: hoist and compute once the strings is computationally more efficient -->
		# <!-- custom: remove unneeded civics text as it's distracting and the civics listing is already self-explanatory or fairly easily guessable or searchable -->
		# szCivicsPreText = szSeparator + localText.getText("TXT_KEY_CIVICS_SCREEN_TITLE", ()) + ":"
		szCivicsPreText = szSeparator
		# <!-- custom: add spacing so the Favorites part of the row is not stuck to the other ones too tight quite similarly to how per gemini 3 pro's suggested as part of its solution thanks -->
		# szFavoritesPreText = self.TEXT_FAVORITES + ":"
		szFavoritesPreText = szSeparator + self.TEXT_FAVORITES + ":"

		# loop through all players and display leaderheads
		# Their leaderheads
		for iLoopPlayer in range(gc.getMAX_PLAYERS()):
			# <!-- custom: hoist for performance optimization, done with the help of gemini 3 pro thanks -->
			objLoopPlayer = gc.getPlayer(iLoopPlayer)

			if (objLoopPlayer.isAlive() and iLoopPlayer != self.iActiveLeader and (gc.getTeam(objLoopPlayer.getTeam()).isHasMet(playerActiveTeam) or bDebugMode) and not objLoopPlayer.isBarbarian() and not objLoopPlayer.isMinorCiv()):

				nPlayerReligion = objLoopPlayer.getStateReligion()
				objReligion = gc.getReligionInfo (nPlayerReligion)

				objLeaderHead = gc.getLeaderHeadInfo (objLoopPlayer.getLeaderType())

				# Player panel
				playerPanelName = self.getNextWidgetName()
				# advc.066: Third argument was objLoopPlayer.getName()
				screen.attachPanel(mainPanelName, playerPanelName, "", "", False, True, PanelStyles.PANEL_STYLE_MAIN)

				screen.attachImageButton(playerPanelName, "", objLeaderHead.getButton(), GenericButtonSizes.BUTTON_SIZE_CUSTOM, WidgetTypes.WIDGET_LEADERHEAD, iLoopPlayer, self.iActiveLeader, False)

				infoPanelName = self.getNextWidgetName()
				screen.attachPanel(playerPanelName, infoPanelName, "", "", False, False, PanelStyles.PANEL_STYLE_EMPTY)

				religionName = self.getNextWidgetName()
				szPlayerReligion = ""

				if (nPlayerReligion != -1):

					if (objLoopPlayer.hasHolyCity (nPlayerReligion)):
						szPlayerReligion = SASVisuals.Religion.holyCityChar(nPlayerReligion)
					elif objReligion:
						szPlayerReligion = SASVisuals.Religion.char(nPlayerReligion)

				screen.attachTextGFC(infoPanelName, "", labelText(szPlayerReligion), FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
				# advc.004: BULL widget help enabled
				screen.attachTextGFC(infoPanelName, "", labelText(localText.getText("TXT_KEY_FOREIGN_ADVISOR_TRADE", (self.calculateTrade (self.iActiveLeader, iLoopPlayer)[0], ))), FontTypes.GAME_FONT, WidgetTypes.WIDGET_TRADE_ROUTES, self.iActiveLeader, iLoopPlayer)

				screen.attachTextGFC(infoPanelName, "", labelText(szCivicsPreText), FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

				for nCivicOption in ltCivicOptions:
					nCivic = objLoopPlayer.getCivics (nCivicOption)
					screen.attachImageButton (infoPanelName, "", gc.getCivicInfo (nCivic).getButton(), GenericButtonSizes.BUTTON_SIZE_CUSTOM, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, nCivic, 1, False)

				# <!-- custom: also show favorite religions in the foreign advisor's info tab.
				# Code added with the help of gemini 3 pro thanks, also refactor this part of the code as well for clarity -->
				nFavoriteCivic = objLeaderHead.getFavoriteCivic()
				hasFavoriteCivic = (objLoopPlayer.isFavoriteCivicKnown() and nFavoriteCivic != -1) # advc.130n

				nFavoriteReligion = objLeaderHead.getFavoriteReligion()
				hasFavoriteReligion = (nFavoriteReligion != -1)

				if (hasFavoriteCivic or hasFavoriteReligion):
					screen.attachTextGFC(infoPanelName, "", labelText(szFavoritesPreText), FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

					if hasFavoriteCivic:
						objCivicInfo = gc.getCivicInfo(nFavoriteCivic)
						screen.attachImageButton (infoPanelName, "", objCivicInfo.getButton(), GenericButtonSizes.BUTTON_SIZE_CUSTOM, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, nFavoriteCivic, 1, False)
						# <!-- custom: remove the "(Government)" or "(Economy)" or such types of text as they are distracting and no longer relevant since we have favorite religions as well -->
						#screen.attachTextGFC(infoPanelName, "", "(" + gc.getCivicOptionInfo (objCivicInfo.getCivicOptionType()).getDescription() + ")", FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

					if hasFavoriteReligion:
						objReligionInfo = gc.getReligionInfo(nFavoriteReligion)
						if objReligionInfo:
							screen.attachImageButton(infoPanelName, "", objReligionInfo.getButton(), GenericButtonSizes.BUTTON_SIZE_CUSTOM, WidgetTypes.WIDGET_PEDIA_JUMP_TO_RELIGION, nFavoriteReligion, 1, False)

	def drawForeignDetailsTable (self, bInitial):
		screen = self.getScreen()
		# <!-- custom: A legend as the Glance and Espionage tabs have, so the glyph columns and short headers need no longer labels (the user, 2026-11-29). (Claude code Opus 5.5) -->
		placeAdvisorLegendLink(self, "CONCEPT_SAS_FOREIGN_ADVISOR_DETAILS_LEGEND", self.W_SCREEN - 12, self.Y_TITLE)

		# Some spacing variables to help with the layout
		iOutsideGap = 6
		iInsideGap = 10
		iBetweenGap = iOutsideGap - 2
		iHeaderHeight = 32

		# Header
		headerBackgroundPanelName = self.getNextWidgetName()
		iLeft = iOutsideGap
		iTop = 50 + iOutsideGap
		iWidth = self.W_SCREEN - (2 * iOutsideGap)
		iHeight = iHeaderHeight + (2 * iInsideGap)
		screen.addPanel(headerBackgroundPanelName, "", "", True, False, iLeft, iTop, iWidth, iHeight, PanelStyles.PANEL_STYLE_MAIN)

		headerPanelName = self.getNextWidgetName()
		iLeft = iLeft + iInsideGap
		iTop = iTop + iInsideGap
		iWidth = iWidth - (2 * iInsideGap)
		iHeight = iHeaderHeight
		screen.addPanel(headerPanelName, "", "", False, True, iLeft, iTop, iWidth, iHeight, PanelStyles.PANEL_STYLE_EMPTY)

		iOffset = 0

		# <!-- custom: One header label per item a row attaches, as each attached item takes a slot of its own width: blank labels stand over a row's second and later traits. (Claude code Opus 5.5) -->
		self.initForeignDetailsArt()
		lHeaderTexts = list(self.headerTextsToTraits) + [""] * (self.iMaxLeaderTraits - 1) + list(self.headerTextsAfterTraits)
		if SASSessionTunables.SAS_FOREIGN_UI_DETAILS_NAMES_ON > 0:
			lHeaderTexts.append(self.TEXT_HEADER_NAME)
		for headerText in lHeaderTexts:
			itemName = self.getNextWidgetName()
			screen.attachTextGFC(headerPanelName, itemName, labelText(headerText), FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
			screen.setHitTest(itemName, HitTestTypes.HITTEST_NOHIT)
			iOffset = iOffset + 65

		# Main
		mainBackgroundPanelName = self.getNextWidgetName()
		iLeft = iOutsideGap
		iTop = iTop + iHeaderHeight + iInsideGap + iBetweenGap
		iWidth = self.W_SCREEN - (2 * iOutsideGap)
		iHeight = self.H_SCREEN - 100 - (2 * iOutsideGap) - iBetweenGap - iHeaderHeight - (2 * iInsideGap)
		screen.addPanel(mainBackgroundPanelName, "", "", True, False, iLeft, iTop, iWidth, iHeight, PanelStyles.PANEL_STYLE_MAIN)

		mainPanelName = self.getNextWidgetName()
		iLeft = iLeft + iInsideGap
		iTop = iTop + iInsideGap
		iWidth = iWidth - (2 * iInsideGap)
		iHeight = iHeight - (2 * iInsideGap)
		screen.addPanel(mainPanelName, "", "", True, True, iLeft, iTop, iWidth, iHeight, PanelStyles.PANEL_STYLE_EMPTY)

		# <!-- custom: The rows come from collectForeignDetailsRows, our own first, then those met, then the others, which also decides what each shows; SASPilot's 'foreigndetails' reads the same rows. (Claude code Opus 5.5) -->
		for row in self.collectForeignDetailsRows(self.iActiveLeader):
			if row["player"] == self.iActiveLeader:
				self.drawForeignDetailsRow(screen, mainPanelName, row, PanelStyles.PANEL_STYLE_MAIN_BLACK25)
			else:
				self.drawForeignDetailsRow(screen, mainPanelName, row, PanelStyles.PANEL_STYLE_OUT)

	# <!-- custom: The Details tab's rows, apart from their drawing, so SASPilot's 'foreigndetails' returns the tab's own facts rather than a copy of its rules (KI#1114's collector rule): per living, non-barbarian, non-minor player, whether iViewer's team has met it, what the setup reveals of one not met (advc.190c), its traits, its names, and its favorites as BUG's detector knows them.
	# A name is the player's own once met, such as "PC", and the XML's from the setup otherwise, as the Settings tab gave it; a favorite civic still guessed gives its candidates, at most 5, or favoriteCivicUnknown past that, as the tab shows a question mark.
	# bRevealAll stands for the tab's Debug Mode test, which counts every player as met; it defaults to Debug Mode, while SASPilot passes False under its fog. (Claude code Opus 5.5) -->
	def collectForeignDetailsRows(self, iViewer, bRevealAll=None):
		if bRevealAll is None:
			bRevealAll = gc.getGame().isDebugMode()
		FavoriteCivicDetector.doUpdate()
		viewerTeam = gc.getTeam(gc.getPlayer(iViewer).getTeam())
		bSetupKnown = gc.getGame().isCivLeaderSetupKnown()
		lOurs = []
		lMet = []
		lOthers = []
		for iLoopPlayer in range(gc.getMAX_PLAYERS()):
			objLoopPlayer = gc.getPlayer(iLoopPlayer)
			if not objLoopPlayer.isAlive() or objLoopPlayer.isBarbarian() or objLoopPlayer.isMinorCiv():
				continue
			bMet = (iLoopPlayer == iViewer or bRevealAll or viewerTeam.isHasMet(objLoopPlayer.getTeam()))
			row = {"player": iLoopPlayer, "met": bMet}
			row["leaderKnown"] = bMet or (bSetupKnown and not objLoopPlayer.wasLeaderRandomlyChosen())
			row["civKnown"] = bMet or (bSetupKnown and not objLoopPlayer.wasCivRandomlyChosen())
			objLeaderHead = gc.getLeaderHeadInfo(objLoopPlayer.getLeaderType())
			row["traits"] = []
			if row["leaderKnown"]:
				row["traits"] = [iTrait for iTrait in range(gc.getNumTraitInfos()) if objLeaderHead.hasTrait(iTrait)]
			row["name"] = None
			row["civName"] = None
			# <!-- custom: The civilization's long name and adjective, which Your Details sets with the two names before them, so the Name column gives all four (the user, 2026-12-05). (Claude code Opus 5.5) -->
			row["civDescription"] = None
			row["civAdjective"] = None
			if bMet:
				row["name"] = objLoopPlayer.getName()
				row["civName"] = objLoopPlayer.getCivilizationShortDescription(0)
				row["civDescription"] = objLoopPlayer.getCivilizationDescription(0)
				row["civAdjective"] = objLoopPlayer.getCivilizationAdjective(0)
			else:
				if row["leaderKnown"]:
					row["name"] = objLeaderHead.getDescription()
				if row["civKnown"]:
					civInfo = gc.getCivilizationInfo(objLoopPlayer.getCivilizationType())
					row["civDescription"] = civInfo.getDescription()
					row["civAdjective"] = civInfo.getAdjective(0)
					# <!-- custom: getShortDescription(0): its Python binding's help string reads "wstring ()", but the function takes the form, pyGetShortDescription(uint uiForm) in CvInfo_Civilization.h, as getAdjective does.
					# A review read the help string as the signature, and the call without the 0 raised "did not match C++ signature: getShortDescription(class CvCivilizationInfo {lvalue}, unsigned int)" in game (2026-11-29). (Claude code Opus 5.5) -->
					row["civName"] = gc.getCivilizationInfo(objLoopPlayer.getCivilizationType()).getShortDescription(0)
			# <!-- custom: The state religion, with whether the player holds its holy city, and the civics, as the row draws them for a player met. (Claude code Opus 5.5) -->
			row["stateReligion"] = -1
			row["holyCity"] = False
			row["civics"] = []
			if bMet:
				row["stateReligion"] = objLoopPlayer.getStateReligion()
				row["holyCity"] = row["stateReligion"] != -1 and bool(objLoopPlayer.hasHolyCity(row["stateReligion"]))
				row["civics"] = [objLoopPlayer.getCivics(iOption) for iOption in range(gc.getNumCivicOptionInfos())]
			row["favoriteCivic"] = -1
			row["favoriteCivicCandidates"] = []
			row["favoriteCivicUnknown"] = False
			row["favoriteReligion"] = -1
			if bMet and iLoopPlayer != iViewer:
				row["favoriteReligion"] = objLeaderHead.getFavoriteReligion()
				row["favoriteCivic"] = objLeaderHead.getFavoriteCivic()
				# <!-- custom: BUG's detector keeps one cache, built from the active player's contacts and diplomacy, so for another viewer, as SASPilot's 'player=' can ask, its guesses would be someone else's knowledge: such a viewer gets favoriteCivicUnknown (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				if FavoriteCivicDetector.isDetectionNecessary() and iViewer != gc.getGame().getActivePlayer():
					row["favoriteCivic"] = -1
					row["favoriteCivicUnknown"] = True
				elif FavoriteCivicDetector.isDetectionNecessary():
					objFavorite = FavoriteCivicDetector.getFavoriteCivicInfo(iLoopPlayer)
					if objFavorite.isKnown():
						row["favoriteCivic"] = objFavorite.getFavorite()
					else:
						row["favoriteCivic"] = -1
						BugUtil.debug("CvForeignAdvisor::collectForeignDetailsRows() Number of Guesses: %d" %(objFavorite.getNumPossibles()))
						if objFavorite.getNumPossibles() <= 5:
							row["favoriteCivicCandidates"] = list(objFavorite.getPossibles())
						else:
							row["favoriteCivicUnknown"] = True
			# <!-- custom: The two attitude modifiers the R# and C# columns show, for a rival met, None otherwise: R# what its state religion earns or costs, shared or not with iViewer's, and C# what its favorite civic earns while both it and iViewer run it.
			# They had been computed while drawing, so SASPilot did not get them; a player with no state religion has 0 here, as no religion modifier applies.
			# BUG's Attitude gives a breakdown only when the active team has met both players, so for another viewer, as SASPilot's 'player=' can ask, a rival the active team has not met keeps None rather than a 0 that would read as a real value (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			row["religionAttitude"] = None
			row["favoriteCivicAttitude"] = None
			objAttitude = None
			if bMet and iLoopPlayer != iViewer:
				objAttitude = AttitudeUtil.Attitude(iLoopPlayer, iViewer)
				if not objAttitude.hasAttitude():
					objAttitude = None
			if objAttitude is not None:
				if row["stateReligion"] == -1:
					row["religionAttitude"] = 0
				elif row["stateReligion"] == gc.getPlayer(iViewer).getStateReligion():
					row["religionAttitude"] = objAttitude.getModifier("TXT_KEY_MISC_ATTITUDE_SAME_RELIGION")
				else:
					row["religionAttitude"] = objAttitude.getModifier("TXT_KEY_MISC_ATTITUDE_DIFFERENT_RELIGION")
				row["favoriteCivicAttitude"] = objAttitude.getModifier("TXT_KEY_MISC_ATTITUDE_FAVORITE_CIVIC")
			if iLoopPlayer == iViewer:
				lOurs.append(row)
			elif bMet:
				lMet.append(row)
			else:
				lOthers.append(row)
		return lOurs + lMet + lOthers

	# <!-- custom: The four names Your Details sets, on two lines joined by semicolons, as a name may hold a comma: the leader name and the short description, then the adjective and the civilization description; a name the setup does not reveal is a question mark.
	# The row gave "Frederick of Holy Rome" before, the leader and short names alone, while the long name and the adjective were in no advisor; plain text and the header give them, rather than a hover that would be one more to look for, and the legend tells the rest (the user's suggestion, 2026-12-05).
	# On one line, five of eleven rows were cut at 1920 x 1080, such as "Ramesses II; Egyptian Empire; Egypt; Egyptia".
	# In Your Details' order, the longest name first, "Genghis Khan; Mongolian Emp" was still cut beside the scrollbar of a 48-player game, so the description, the longest and least used, went last, as the user suggested. (Claude code Opus 5.5) -->
	def detailsNamesLines(self, row):
		lNames = []
		for szKey in ("name", "civName", "civAdjective", "civDescription"):
			if row[szKey]:
				lNames.append(row[szKey])
			else:
				lNames.append(u"?")
		return (lNames[0] + u"; " + lNames[1], lNames[2] + u"; " + lNames[3])

	# <!-- custom: The player's name and civilization as text at the row's end, such as "Frederick of the Holy Roman Empire": the buttons before it give the leader and civilization by picture only, which a player who does not know every portrait and flag has to hover one by one (the user, 2026-11-29).
	# The rows' right side was empty, so it costs no room; SASSessionTunables' SAS_FOREIGN_UI_DETAILS_NAMES_ON = 0 leaves it out for the icons alone. (Claude code Opus 5.5) -->
	# <!-- custom: Both lines in one multiline text, left-justified under the header: attachTextGFC drew the line break as a space, and two texts in a vertical panel were each centred (the user asked why not left, 2026-12-05); the one widget keeps the hover. (Claude code Opus 5.5) -->
	def attachLeaderName(self, screen, szPanel, lLines, eWidget, iData1, iData2):
		if SASSessionTunables.SAS_FOREIGN_UI_DETAILS_NAMES_ON <= 0:
			return
		screen.attachMultilineText(szPanel, self.getNextWidgetName(), labelText(u"\n".join(lLines)), eWidget, iData1, iData2, CvUtil.FONT_LEFT_JUSTIFY)

	# <!-- custom: The civilization and traits each row shows after its leader, which the Victory screen's Settings tab had listed: there they were list-box lines, each carrying one widget, so a line naming two traits had no hover, and the list scrolled.
	# Here each is its own button with its Sevopedia hover and link, and a leader with fewer traits than the most any leader has is padded with blank buttons, so the attitude column stays aligned.
	# For a player not met, bCivKnown and bLeaderKnown say what the game's setup reveals, as the Settings tab did: a pick not made at random. (Claude code Opus 5.5) -->
	def initForeignDetailsArt(self):
		if self.szEMPTY_BUTTON is None:
			self.szEMPTY_BUTTON = SASVisuals.InterfaceArt.INTERFACE_BUTTONS_EMPTY
			iMax = 0
			for iLeader in range(gc.getNumLeaderHeadInfos()):
				leaderInfo = gc.getLeaderHeadInfo(iLeader)
				iMax = max(iMax, len([iTrait for iTrait in range(gc.getNumTraitInfos()) if leaderInfo.hasTrait(iTrait)]))
			self.iMaxLeaderTraits = iMax

	# <!-- custom: Each met rival's two attitude modifiers, the state religion's and the favorite civic's, in their R# and C# columns.
	# When nothing counts, SAS_FOREIGN_UI_DETAILS_ZERO_MODIFIERS_ON chooses between [0] in plain text and an empty cell, as a column of zeros read at a glance but distracted the user (2026-11-29). (Claude code Opus 5.5) -->
	def attitudeModifierText(self, iDiploModifier):
		if (iDiploModifier > 0):
			szModifier = localText.changeTextColor(" [%+d]" % (iDiploModifier), SASVisuals.Color.GREEN)
		elif (iDiploModifier < 0):
			szModifier = localText.changeTextColor(" [%+d]" % (iDiploModifier), SASVisuals.Color.RED)
		elif SASSessionTunables.SAS_FOREIGN_UI_DETAILS_ZERO_MODIFIERS_ON > 0:
			szModifier = u" [0]"
		else:
			return ""
		return SASTextScale.sasFontTagLabel + szModifier + SASTextScale.SAS_FONT_TAG_CLOSE

	# <!-- custom: The widest value the attitude cells are padded to, beside attitudeModifierBudget for R# and C#, so the budgets sit in one place and no column is forgotten: a row's items take at least a button's width, which "[+7]" fits but "[+10]" did not, so a double-digit value pushed the rest of its row right.
	# Seen with Hatshepsut in a 48-player game, whose "[+10]" attitude put her row about 10 px right of the others, and whose holy city star with R# would add to it (the user, 2026-12-05).
	# The game font's digits share one width, so "[+10]" is as wide as any two-digit value, a minus being narrower than a plus: at font size 3, " [+10]", " [+18]" and " [+88]" measured 43 px, " [-14]" 40 px and " [+7]" 34 px; a third digit, " [+100]" at 52 px, would push its row again (2026-12-05). (Claude code Opus 5.5) -->
	ATTITUDE_BUDGET_VALUE = u"[+10]"

	# <!-- custom: The attitude, padded with spaces to the width it would have with ATTITUDE_BUDGET_VALUE in place of its own "[+n]".
	# Measured with determineWidth in the current font, so the budget follows upscaling; a fixed-width panel (attachPanelAt) was tried first, but it is placed by coordinates rather than in the row, and hid the text.
	# Up to two digits line up, within about half a space. (Claude code Opus 5.5) -->
	def attitudeInBudget(self, szAttitude):
		szText = SASTextScale.sasFontTagLabel + szAttitude + SASTextScale.SAS_FONT_TAG_CLOSE
		return self.textInBudget(szText, SASTextScale.sasFontTagLabel + re.sub(u"\\[[+-]?\\d+\\]", self.ATTITUDE_BUDGET_VALUE, szAttitude) + SASTextScale.SAS_FONT_TAG_CLOSE)

	# <!-- custom: The blank attitude cell of our own row and of a player not met, as wide as a padded attitude: unpadded, our row's state religion sat 8 px left of the others' (2026-12-05).
	# Measured against a cautious smiley, as AttitudeUtil draws the smiley, a space, then "[+n]". (Claude code Opus 5.5) -->
	def attitudeBlankInBudget(self):
		return self.textInBudget(u"", SASTextScale.sasFontTagLabel + SASVisuals.Attitude.getIcon(int(AttitudeTypes.ATTITUDE_CAUTIOUS)) + u" " + self.ATTITUDE_BUDGET_VALUE + u" " + SASTextScale.SAS_FONT_TAG_CLOSE)

	# <!-- custom: The width an R# or C# cell is padded to: attitudeModifierText's " [+n]" with as many digits as the column's largest possible value, after the holy city's star for R#.
	# R# and C# were first padded to ATTITUDE_BUDGET_VALUE too, but no leader can reach two digits there: R# is the leader's base change, 1 for its holy city and a counter capped at its limit, at most 7 with SAS's leaders, and C# the base change and its capped counter, at most 5 (the user, 2026-12-05).
	# So their digits come from every leader's XML, as CvPlayerAI's AI_getSameReligionAttitude, AI_getDifferentReligionAttitude and AI_getFavoriteCivicAttitude add them, and a modmod with larger limits gets the room it needs. (Claude code Opus 5.5) -->
	def attitudeModifierBudget(self, bStarSlot):
		if bStarSlot:
			iMaxValue = self.getMaxReligionAttitude()
		else:
			iMaxValue = self.getMaxFavoriteCivicAttitude()
		szBudget = SASTextScale.sasFontTagLabel + u" [+" + u"0" * len(str(iMaxValue)) + u"]" + SASTextScale.SAS_FONT_TAG_CLOSE
		if bStarSlot:
			szBudget = self.holyCityStarText() + szBudget
		return szBudget

	# <!-- custom: The largest R# and C# values any leader can reach, read once, as the leaders' XML does not change during a session. (Claude code Opus 5.5) -->
	def getMaxReligionAttitude(self):
		if self.iMaxReligionAttitude is None:
			iMax = 0
			for iLeader in range(gc.getNumLeaderHeadInfos()):
				kLeader = gc.getLeaderHeadInfo(iLeader)
				iSame = abs(kLeader.getSameReligionAttitudeChange()) + 1 + abs(kLeader.getSameReligionAttitudeChangeLimit())
				iDifferent = abs(kLeader.getDifferentReligionAttitudeChange()) + 1 + abs(kLeader.getDifferentReligionAttitudeChangeLimit())
				iMax = max(iMax, iSame, iDifferent)
			self.iMaxReligionAttitude = iMax
		return self.iMaxReligionAttitude

	def getMaxFavoriteCivicAttitude(self):
		if self.iMaxFavoriteCivicAttitude is None:
			iMax = 0
			for iLeader in range(gc.getNumLeaderHeadInfos()):
				kLeader = gc.getLeaderHeadInfo(iLeader)
				iMax = max(iMax, abs(kLeader.getFavoriteCivicAttitudeChange()) + abs(kLeader.getFavoriteCivicAttitudeChangeLimit()))
			self.iMaxFavoriteCivicAttitude = iMax
		return self.iMaxFavoriteCivicAttitude

	def holyCityStarText(self):
		return SASTextScale.sasFontTagTitle + SASVisuals.Font.STAR_CHAR + SASTextScale.SAS_FONT_TAG_CLOSE

	# <!-- custom: szText followed by as many label-font spaces as bring it to the width of szBudget, both measured in the current font; szText as it is when already as wide. (Claude code Opus 5.5) -->
	def textInBudget(self, szText, szBudget):
		kInterface = CyInterface()
		iMissing = kInterface.determineWidth(szBudget) - kInterface.determineWidth(szText)
		if iMissing <= 0:
			return szText
		iSpace = max(1, kInterface.determineWidth(SASTextScale.sasFontTagLabel + u"0 0" + SASTextScale.SAS_FONT_TAG_CLOSE) - kInterface.determineWidth(SASTextScale.sasFontTagLabel + u"00" + SASTextScale.SAS_FONT_TAG_CLOSE))
		return szText + SASTextScale.sasFontTagLabel + u" " * ((iMissing + iSpace / 2) / iSpace) + SASTextScale.SAS_FONT_TAG_CLOSE

	# <!-- custom: One attitude modifier slot, R# or C#, attached even when empty so the columns after it stay aligned; it hovers the leader's relations (advc.004's BULL widget help) when it shows a value.
	# iModifier is None on our own row. (Claude code Opus 5.5) -->
	# <!-- custom: bHolyCity puts the golden star before R#'s value, which had a Holy column of its own, one slot that the names now use (the user, 2026-12-05).
	# Every cell, with or without a value or star, is padded to attitudeModifierBudget: padding only the starred R# cells still left them about 6 px right of the others, and C# was first left unpadded, where a value wider than its blank would have pushed the rest of its row (2026-12-05).
	# bHolyCity is None for C#, which has no star slot. (Claude code Opus 5.5) -->
	def attachAttitudeModifier(self, screen, szPanel, iModifier, iLoopPlayer, bHolyCity=None):
		szModifier = ""
		if iModifier is not None:
			szModifier = self.attitudeModifierText(iModifier)
		if bHolyCity:
			szModifier = self.holyCityStarText() + szModifier
		bBlank = not szModifier
		szModifier = self.textInBudget(szModifier, self.attitudeModifierBudget(bHolyCity is not None))
		szName = self.getNextWidgetName()
		screen.attachTextGFC(szPanel, szName, szModifier, FontTypes.GAME_FONT, WidgetTypes.WIDGET_LEADERHEAD_RELATIONS, iLoopPlayer, self.iActiveLeader)
		if bBlank:
			screen.setHitTest(szName, HitTestTypes.HITTEST_NOHIT)

	def attachForeignDetailsIcons(self, screen, szPanel, row):
		self.initForeignDetailsArt()
		eCiv = gc.getPlayer(row["player"]).getCivilizationType()
		if row["civKnown"]:
			screen.attachImageButton(szPanel, self.getNextWidgetName(), gc.getCivilizationInfo(eCiv).getButton(), GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV, eCiv, -1, False)
		else:
			self.attachEmptyButton(screen, szPanel)
		lTraits = row["traits"]
		# <!-- custom: Traits as their game-font characters, the ones the Score tab shows, at the largest font size, each its own item for its hover and link.
		# The first version used the traits' buttons, which SAS borrows from a combat promotion, Mass Media, the Courthouse and such, so they read as other things.
		# C2C's own trait buttons were too unlike the characters and the civic buttons beside them, and no other installed mod has trait buttons (the user, 2026-11-29).
		# Here they also sit with other glyphs, the attitude smiley and the religion just after them, and beside the leader they describe. (Claude code Opus 5.5) -->
		for iTrait in lTraits:
			screen.attachTextGFC(szPanel, self.getNextWidgetName(), SASTextScale.sasFontTagTitle + SASVisuals.Trait.getIcon(iTrait) + SASTextScale.SAS_FONT_TAG_CLOSE, FontTypes.GAME_FONT, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TRAIT, iTrait, -1)
		for i in range(self.iMaxLeaderTraits - len(lTraits)):
			szName = self.getNextWidgetName()
			screen.attachTextGFC(szPanel, szName, "", FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
			screen.setHitTest(szName, HitTestTypes.HITTEST_NOHIT)

	# <!-- custom: The blank items of a row from its attitude to its favorite religion, one per column as drawForeignDetailsRow attaches them for a player met: attitude, state religion, its modifier with the holy city's star and the favorite religion, the two trade columns, the civics, and the favorite civic's modifier and the favorite civic.
	# Returns the panel they sit in, where the name follows. (Claude code Opus 5.5) -->
	def attachEmptyForeignDetailsColumns(self, screen, szPlayerPanel):
		szPanel = self.getNextWidgetName()
		screen.attachPanel(szPlayerPanel, szPanel, "", "", False, False, PanelStyles.PANEL_STYLE_EMPTY)
		# <!-- custom: Named by column, as seven bare calls in a row hid which is which and tripped the repeated-line check. (Claude code Opus 5.5) -->
		# <!-- custom: Each column with its blank text, None for a button: the attitude, R# and C# blanks as wide as the padded cells of a player met, so this row's name lines up with theirs (2026-12-05).
		# The text rather than a test of the column's name, which the string-comparison check refused. (Claude code Opus 5.5) -->
		for szColumn, szBlank in (("attitude", self.attitudeBlankInBudget()), ("stateReligion", None), ("religionAttitude", self.textInBudget(u"", self.attitudeModifierBudget(True))), ("favoriteReligion", None), ("trade", u""), ("tradeCommerce", u"")):
			if szBlank is None:
				self.attachEmptyButton(screen, szPanel)
			else:
				self.attachBlankText(screen, szPanel, szBlank)
		for i in range(gc.getNumCivicOptionInfos()):
			self.attachEmptyButton(screen, szPanel)
		self.attachBlankText(screen, szPanel, self.textInBudget(u"", self.attitudeModifierBudget(False)))
		self.attachEmptyButton(screen, szPanel)
		return szPanel

	# <!-- custom: A text item that shows nothing and takes no clicks, szText being "" or spaces that give it a width; replaced attachEmptyText, which attached "" only, once the blank attitude, R# and C# cells needed a width (2026-12-05). (Claude code Opus 5.5) -->
	def attachBlankText(self, screen, szPanel, szText):
		szName = self.getNextWidgetName()
		screen.attachTextGFC(szPanel, szName, szText, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.setHitTest(szName, HitTestTypes.HITTEST_NOHIT)

	def attachEmptyButton(self, screen, szPanel):
		szName = self.getNextWidgetName()
		screen.attachImageButton(szPanel, szName, self.szEMPTY_BUTTON, GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_GENERAL, -1, -1, False)
		screen.setHitTest(szName, HitTestTypes.HITTEST_NOHIT)

	# <!-- custom: Takes a row of collectForeignDetailsRows instead of a player number, as the row already says what the player shows. (Claude code Opus 5.5) -->
	def drawForeignDetailsRow (self, screen, mainPanelName, row, ePanelStyle):
		iLoopPlayer = row["player"]
		objLoopPlayer = gc.getPlayer(iLoopPlayer)
		iLoopTeam = objLoopPlayer.getTeam()
		objLoopTeam = gc.getTeam(iLoopTeam)
		bIsActivePlayer = (iLoopPlayer == self.iActiveLeader)
		if (objLoopPlayer.isAlive()
			#and (self.objActiveTeam.isHasMet(iLoopTeam) or gc.getGame().isDebugMode())
			and not objLoopPlayer.isBarbarian()
			and not objLoopPlayer.isMinorCiv()):

			objLeaderHead = gc.getLeaderHeadInfo (objLoopPlayer.getLeaderType())
			objAttitude = AttitudeUtil.Attitude(iLoopPlayer, self.iActiveLeader)

			# Player panel
			playerPanelName = self.getNextWidgetName()
			szPlayerLabel = "" # objLoopPlayer.getName()
			screen.attachPanel(mainPanelName, playerPanelName, szPlayerLabel, "", False, True, ePanelStyle)

			# Panels always created but essentially blank if unmet
			itemName = self.getNextWidgetName()
			if not row["met"]:
				# <!-- custom: A player not met still shows what the game's setup reveals, as the Victory screen's Settings tab listed it (advc.190c): its leader and traits when the leader was not picked at random, its civilization when that was not.
				# The leader's button then opens its Sevopedia page rather than diplomacy, as we have not met it. (Claude code Opus 5.5) -->
				bLeaderKnown = row["leaderKnown"]
				bCivKnown = row["civKnown"]
				if bLeaderKnown:
					# <!-- custom: data2 is the civilization when that is known too, as the Settings tab's leader line passed it: -1 makes the DLL skip the leader's help, which would name the civilization (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
					iLeaderHelpCiv = -1
					if bCivKnown:
						iLeaderHelpCiv = objLoopPlayer.getCivilizationType()
					screen.attachImageButton(playerPanelName, itemName, objLeaderHead.getButton(), GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_PEDIA_JUMP_TO_LEADER, objLoopPlayer.getLeaderType(), iLeaderHelpCiv, False)
				else:
					if self.szLEADERHEAD_RANDOM is None:
						self.szLEADERHEAD_RANDOM = gc.getDefineSTRING("LEADERHEAD_RANDOM")
					screen.attachImageButton(playerPanelName, itemName, self.szLEADERHEAD_RANDOM, GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_GENERAL, -1, -1, False)
				self.attachForeignDetailsIcons(screen, playerPanelName, row)
				if not (bLeaderKnown or bCivKnown) or SASSessionTunables.SAS_FOREIGN_UI_DETAILS_NAMES_ON <= 0:
					return
				# <!-- custom: Empty slots for the columns a player not met leaves blank, so its name lands in the Name column as a met player's does; the first version attached the name right after the traits (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				playerPanelName = self.attachEmptyForeignDetailsColumns(screen, playerPanelName)
				# <!-- custom: The setup's names, from the XML as the Settings tab gave them, since the player's own may differ once met. (Claude code Opus 5.5) -->
				if bLeaderKnown and bCivKnown:
					self.attachLeaderName(screen, playerPanelName, self.detailsNamesLines(row), WidgetTypes.WIDGET_PEDIA_JUMP_TO_LEADER, objLoopPlayer.getLeaderType(), objLoopPlayer.getCivilizationType())
				elif bLeaderKnown:
					self.attachLeaderName(screen, playerPanelName, self.detailsNamesLines(row), WidgetTypes.WIDGET_PEDIA_JUMP_TO_LEADER, objLoopPlayer.getLeaderType(), -1)
				elif bCivKnown:
					self.attachLeaderName(screen, playerPanelName, self.detailsNamesLines(row), WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV, objLoopPlayer.getCivilizationType(), -1)
				return
			else:
				screen.attachImageButton(playerPanelName, itemName, objLeaderHead.getButton(), GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_LEADERHEAD, iLoopPlayer, self.iActiveLeader, False)
				self.attachForeignDetailsIcons(screen, playerPanelName, row)
			#screen.setHitTest(itemName, HitTestTypes.HITTEST_NOHIT)

			infoPanelName = self.getNextWidgetName()
			screen.attachPanel(playerPanelName, infoPanelName, "", "", False, False, PanelStyles.PANEL_STYLE_EMPTY)

			# Attitude
			itemName = self.getNextWidgetName()
			if (not bIsActivePlayer):
				szAttStr = self.attitudeInBudget(objAttitude.getText(True, True, False, False))
			else:
				szAttStr = self.attitudeBlankInBudget()
			# advc.004: BULL widget help enabled
			screen.attachTextGFC(infoPanelName, itemName, szAttStr, FontTypes.GAME_FONT, WidgetTypes.WIDGET_LEADERHEAD_RELATIONS, iLoopPlayer, self.iActiveLeader)
			# Disable the widget if this is active player since it's a blank string.
			if bIsActivePlayer:
				screen.setHitTest(itemName, HitTestTypes.HITTEST_NOHIT)

			# Religion
			# <!-- custom: The state religion is its button, as the civics and the favorite religion beside it are, and hovers and opens its Sevopedia page.
			# Whether the player holds its holy city is a small column of its own, and its [+n] or [-n] attitude a third, hovering the leader's relations, as the favorite civic's does.
			# The religion had been one text item, a glyph marked for the holy city, with its modifier on the relations widget, so hovering it showed the leader's attitude list and a click opened nothing.
			# Once split, the glyph still sat among buttons, which the user found inconsistent (2026-11-29). (Claude code Opus 5.5) -->
			nReligion = row["stateReligion"]
			if (nReligion != -1):
				screen.attachImageButton(infoPanelName, self.getNextWidgetName(), gc.getReligionInfo(nReligion).getButton(), GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_PEDIA_JUMP_TO_RELIGION, nReligion, 1, False)
			else:
				self.attachEmptyButton(screen, infoPanelName)
			# <!-- custom: Attached even when empty, as each item takes a slot and a row without a modifier had pushed its trade columns one slot left of the others; the values come from the row, where collectForeignDetailsRows reads them.
			# attachAttitudeModifier keeps advc.004's BULL widget help, the relations hover. (Claude code Opus 5.5) -->
			# <!-- custom: The plain golden star rather than the religion's holy-city glyph, a small symbol with a star that repeated the button beside it; the star reads at a glance as "holds the holy city" (the user, 2026-11-29).
			# It now comes before R#'s value rather than in a Holy column of its own, a low-value slot the names needed (the user, 2026-12-05). (Claude code Opus 5.5) -->
			# advc.004: BULL widget help enabled
			self.attachAttitudeModifier(screen, infoPanelName, row["religionAttitude"], iLoopPlayer, row["holyCity"])

			# <!-- custom: The favorite religion right after R#, as R# is where religion earns attitude, and the R# column then separates the state religion from the favorite one; it sat at the row's end, after the favorite civic, far from the religion it compares with (the user, 2026-11-30).
			# Base Civ4 has each leader's favorite religion in its XML, read by the AI's religion choice, but no advisor showed it. (Claude code Opus 5.5) -->
			nFavoriteReligion = row["favoriteReligion"]
			if nFavoriteReligion != -1:
				screen.attachImageButton(infoPanelName, "", gc.getReligionInfo(nFavoriteReligion).getButton(), GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_PEDIA_JUMP_TO_RELIGION, nFavoriteReligion, 1, False)
			else:
				self.attachEmptyButton(screen, infoPanelName)

			# Trade
			if (bIsActivePlayer or objLoopPlayer.canHaveTradeRoutesWith(self.iActiveLeader)):
				(iTradeCommerce, iTradeRoutes) = self.calculateTrade (self.iActiveLeader, iLoopPlayer)
				# advc.001: Commented out (cf. TradeUtil.py)
				#if TradeUtil.isFractionalTrade():
				#	iTradeCommerce //= 100
				# <!-- custom: The number alone, as the column's header shows the commerce symbol: with it, a value of 100 or more widened the item past its minimum and pushed the rest of the row right (the user, 2026-12-05). (Claude code Opus 5.5) -->
				szTradeYield = u"%d" % (iTradeCommerce)
				szTradeRoutes = u"%d" % (iTradeRoutes)
			else:
				szTradeYield = u"-"
				szTradeRoutes = u"-"
			itemName = self.getNextWidgetName()
			# advc.004: BULL widget help enabled (2x)
			screen.attachTextGFC(infoPanelName, itemName, labelText(szTradeRoutes), FontTypes.GAME_FONT, WidgetTypes.WIDGET_TRADE_ROUTES, self.iActiveLeader, iLoopPlayer)
			itemName = self.getNextWidgetName()
			screen.attachTextGFC(infoPanelName, itemName, labelText(szTradeYield), FontTypes.GAME_FONT, WidgetTypes.WIDGET_TRADE_ROUTES, self.iActiveLeader, iLoopPlayer)

			# Civics
			for nCivicOption in range (gc.getNumCivicOptionInfos()):
				nCivic = objLoopPlayer.getCivics (nCivicOption)
				buttonName = self.getNextWidgetName()
				screen.attachImageButton (infoPanelName, buttonName, gc.getCivicInfo (nCivic).getButton(), GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, nCivic, 1, False)

			# <!-- custom: C# before the favorite civic, so the number column separates the current civics from the favorite one.
			# BUG had put a blank spacer item there "so Favorite Civics aren't right next to current civics", which left an unnamed empty column, so it is gone (the user, 2026-11-29 and 2026-11-30).
			# attachAttitudeModifier keeps advc.004's BULL widget help, the relations hover. (Claude code Opus 5.5) -->
			# advc.004: BULL widget help enabled
			self.attachAttitudeModifier(screen, infoPanelName, row["favoriteCivicAttitude"], iLoopPlayer)

			# <!-- custom: The favorite civic takes one fixed slot, attached empty when absent, as on our own row: the favorites had attached only what each leader had, so the leader names after them started at a different place on every row (the user, 2026-11-29).
			# The one exception stays BUG's: while the favorite civic is still being guessed, its 2 to 5 candidates are all shown, which widens that row; the favorites come from the row, where collectForeignDetailsRows asks BUG's detector. (Claude code Opus 5.5) -->
			nFavoriteCivic = row["favoriteCivic"]
			lPossibleCivics = row["favoriteCivicCandidates"]
			if nFavoriteCivic != -1:
				screen.attachImageButton (infoPanelName, "", gc.getCivicInfo (nFavoriteCivic).getButton(), GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, nFavoriteCivic, 1, False)
			elif lPossibleCivics:
				for nPossibleCivic in lPossibleCivics:
					screen.attachImageButton (infoPanelName, "", gc.getCivicInfo (nPossibleCivic).getButton(), GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, nPossibleCivic, 1, False)
			elif row["favoriteCivicUnknown"]:
				# Too many possibilities; display question mark
				screen.attachImageButton (infoPanelName, "", "Art/BUG/QuestionMark.dds", GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_GENERAL, -1, -1, False)
			else:
				self.attachEmptyButton(screen, infoPanelName)
			# <!-- custom: The name closes the row, after the favorite civic's fixed column: the player's own names as they stand in game, such as "PC" for a human who kept the default. (Claude code Opus 5.5) -->
			self.attachLeaderName(screen, infoPanelName, self.detailsNamesLines(row), WidgetTypes.WIDGET_LEADERHEAD, iLoopPlayer, self.iActiveLeader)

	def calculateTrade (self, nPlayer, nTradePartner):
		# Trade status...
		iDomesticYield, iDomesticCount, iForeignYield, iForeignCount = TradeUtil.calculateTradeRoutes(nPlayer, nTradePartner)
		return iDomesticYield + iForeignYield, iDomesticCount + iForeignCount

	def drawGlance (self, bInitial):
		# ForeignAdvisorPrint ("Entered drawGlance")

		screen = self.getScreen()
		# <!-- custom: The tab had no legend, so its cells' meaning and their click to the Info screen's Score tab were not discoverable (the user, 2026-11-21). (Claude code Opus 5.5) -->
		placeAdvisorLegendLink(self, "CONCEPT_SAS_FOREIGN_ADVISOR_GLANCE_LEGEND", self.W_SCREEN - 12, self.Y_TITLE)

		# <advc.066> Reduce panel height when there are few civs
		self.mainPanelHeight = self.H_SCREEN - 155
		if not gc.getGame().isDebugMode():
			playerActive = gc.getPlayer(self.iActiveLeader)
			hasMetCount = gc.getTeam(playerActive.getTeam()).getHasMetCivCount(True)
			self.mainPanelHeight = min(self.mainPanelHeight, 100 * (hasMetCount + 1))
		# </advc.066>

		# Put everything inside a main panel, so we get vertical scrolling
		headerPanelName = self.getNextWidgetName()
		screen.addPanel(headerPanelName, "", "", True, True, 0, 50, self.W_SCREEN, 60, PanelStyles.PANEL_STYLE_TOPBAR)

		if (bInitial):
			self.initializeGlance()
			self.iSelectedLeader = self.iActiveLeader

		self.drawGlanceHeader(screen, headerPanelName)

		mainPanelName = self.getNextWidgetName()
		# advc.066: The height was self.H_SCREEN - 155, now computed above.

		# <!-- custom: add extra width tweak to remove the yellow side edges, and extra height tweak to remove distracting top bright band plus have more room on bottom side's row as well, with gemini 3 pro's help thanks -->
		# iExtraWidth = 0
		iExtraWidth = 4
		# iExtraHeight = 0
		iExtraHeight = 7

		# <!-- custom: adjust base Y (was 104) as it was a bit too low (as in at the bottom) which led to an asymmetrical display in bottom being too high as compared to top's edge over limit after our changes, vs now it being much more centered which allows to more cleanly/easily adjust iExtraHeight -->
		screen.addPanel(mainPanelName, "", "", True, True, 0 - iExtraWidth, 106 - iExtraHeight, self.W_SCREEN + (2 * iExtraWidth), self.mainPanelHeight + (2 * iExtraHeight), PanelStyles.PANEL_STYLE_MAIN)
		self.drawGlanceRows (screen, mainPanelName, self.iSelectedLeader != self.iActiveLeader, self.iSelectedLeader)

	def initializeGlance (self):
		self.nCount = 0
		self.ltPlayerRelations = [[0] * gc.getMAX_PLAYERS() for i in range (gc.getMAX_PLAYERS())]
		self.ltPlayerMet = [False] * gc.getMAX_PLAYERS()
		for iLoopPlayer in range(gc.getMAX_PLAYERS()):
			# <!-- custom: hoist for performance optimization quite similarly to how gemini 3 pro proposed in a related solution -->
			objLoopPlayer = gc.getPlayer(iLoopPlayer)

			if (objLoopPlayer.isAlive()
			and (gc.getTeam(objLoopPlayer.getTeam()).isHasMet(gc.getPlayer(self.iActiveLeader).getTeam())
			or gc.getGame().isDebugMode())
			and not objLoopPlayer.isBarbarian()
			and not objLoopPlayer.isMinorCiv()
			# <advc.130v> Exclude capitulated vassals. The last check is for AI Auto Play.
			and (not gc.getTeam(objLoopPlayer.getTeam()).isCapitulated()
			or objLoopPlayer.isHuman() or iLoopPlayer == self.iActiveLeader)):
			# </advc.130v>
				# ForeignAdvisorPrint ("Player = %d" % iLoopPlayer)
				self.ltPlayerMet [iLoopPlayer] = True

				for nHost in range(gc.getMAX_PLAYERS()):
					if (gc.getPlayer(nHost).isAlive() and nHost != self.iActiveLeader and (gc.getTeam(gc.getPlayer(nHost).getTeam()).isHasMet(gc.getPlayer(self.iActiveLeader).getTeam()) or gc.getGame().isDebugMode()) and not gc.getPlayer(nHost).isBarbarian() and not gc.getPlayer(nHost).isMinorCiv()):
						nRelation = AttitudeUtil.getAttitudeCount(nHost, iLoopPlayer)
						self.ltPlayerRelations [iLoopPlayer][nHost] = nRelation

				# Player panel
				self.nCount += 1
		# <!-- custom: build ordered column list for pagination (Claude Code Sonnet 4.6) -->
		self.ltGlanceColumns = [i for i in range(gc.getMAX_PLAYERS()) if self.ltPlayerMet[i] and i != self.iActiveLeader]
		if self.GLANCE_MAX_PLAYERS_PER_PAGE is None:
			self.GLANCE_MAX_PLAYERS_PER_PAGE = SASSessionTunables.SAS_FOREIGN_UI_GLANCE_MAX_PLAYERS_PER_PAGE
		nPageCols = min(len(self.ltGlanceColumns), self.GLANCE_MAX_PLAYERS_PER_PAGE)
		self.iGlanceNumPages = max(1, (len(self.ltGlanceColumns) + self.GLANCE_MAX_PLAYERS_PER_PAGE - 1) / self.GLANCE_MAX_PLAYERS_PER_PAGE)
		# <!-- custom: preserve last page across reopens; clamp in case player count changed. (Claude Code Sonnet 4.6) -->
		self.iGlancePage = min(self.iGlancePage, self.iGlanceNumPages - 1)
		# advc.066: Was (self.W_SCREEN - 20) /... I don't think there are margins to account for here.
		# <!-- custom: use nPageCols+1 as denominator; the +1 reserves a left slot matching the original nCount which included the active player who has no column icon. (Claude Code Sonnet 4.6) -->
		self.X_Spread = self.W_SCREEN / max(nPageCols + 1, 1)
		if self.X_Spread < 57 and 57 * (nPageCols + 1) <= self.W_SCREEN:
			self.X_Spread = 57 # advc.066: Lower bound was 58
		# advc.066: Was (self.H_SCREEN - 50) /...
		self.Y_Spread = (self.mainPanelHeight + 105) / (self.nCount + 2)
		self.Y_Text_Offset = (self.Y_Spread - 36) / 2
		if self.Y_Text_Offset < 0:
			self.Y_Text_Offset = 0

	def drawGlanceHeader (self, screen, panelName):
		# <!-- custom: page-aware column drawing with arrow navigation (Claude Code Sonnet 4.6) -->
		iPageStart = self.iGlancePage * self.GLANCE_MAX_PLAYERS_PER_PAGE
		pageColumnSet = set(self.ltGlanceColumns[iPageStart : iPageStart + self.GLANCE_MAX_PLAYERS_PER_PAGE])

		nCount = 1
		for iLoopPlayer in range (gc.getMAX_PLAYERS()):
			if iLoopPlayer not in pageColumnSet:
				continue
			# <!-- custom: hoist for performance optimization quite similarly to how gemini 3 pro proposed in a related solution -->
			currentPlayer = gc.getPlayer(iLoopPlayer)
			szName = self.getNextWidgetName()
			screen.addCheckBoxGFCAt(panelName, szName, gc.getLeaderHeadInfo(currentPlayer.getLeaderType()).getButton(), SASVisuals.InterfaceArt.BUTTON_HILITE_SQUARE, self.X_GLANCE_OFFSET + (self.X_Spread * nCount), self.Y_GLANCE_OFFSET, self.GLANCE_BUTTON_SIZE, self.GLANCE_BUTTON_SIZE, WidgetTypes.WIDGET_LEADERHEAD, iLoopPlayer, self.iActiveLeader, ButtonStyles.BUTTON_STYLE_LABEL, False)
			if (self.iSelectedLeader == iLoopPlayer):
				screen.setState(szName, True)
			else:
				screen.setState(szName, False)
			nCount += 1

		self.glanceLeftArrowID = ""
		self.glanceRightArrowID = ""
		if self.iGlanceNumPages > 1:
			iArrowSize = 24
			iArrowY = 50 + (60 - iArrowSize) / 2
			self.glanceLeftArrowID = self.getNextWidgetName()
			screen.setButtonGFC(self.glanceLeftArrowID, u"", "", 5, iArrowY, iArrowSize, iArrowSize, WidgetTypes.WIDGET_GENERAL, -1, -1, ButtonStyles.BUTTON_STYLE_ARROW_LEFT)
			screen.enable(self.glanceLeftArrowID, self.iGlancePage > 0)
			self.glanceRightArrowID = self.getNextWidgetName()
			screen.setButtonGFC(self.glanceRightArrowID, u"", "", self.W_SCREEN - iArrowSize - 5, iArrowY, iArrowSize, iArrowSize, WidgetTypes.WIDGET_GENERAL, -1, -1, ButtonStyles.BUTTON_STYLE_ARROW_RIGHT)
			screen.enable(self.glanceRightArrowID, self.iGlancePage < self.iGlanceNumPages - 1)

	def drawGlanceRows (self, screen, mainPanelName, bSorted = False, nPlayer = 1):
		# ForeignAdvisorPrint ("MAX Players = %d" % gc.getMAX_PLAYERS())
		# <!-- custom: restrict columns to current page (Claude Code Sonnet 4.6) -->
		iPageStart = self.iGlancePage * self.GLANCE_MAX_PLAYERS_PER_PAGE
		pageColumnSet = set(self.ltGlanceColumns[iPageStart : iPageStart + self.GLANCE_MAX_PLAYERS_PER_PAGE])
		ltSortedRelations = [(None,-1)] * gc.getMAX_PLAYERS()
		self.loadColIntoList (self.ltPlayerRelations, ltSortedRelations, nPlayer)
		if bSorted:
			ltSortedRelations.sort()
			if (self.bGlancePlus):
				ltSortedRelations.reverse()
			self.bGlancePlus = not self.bGlancePlus
		else:
			# If not sorted, we take the original ID list and move active player to the front.
			#ltSortedRelations = map(lambda x: (0, x), range(gc.getMAX_PLAYERS()))
			nFirstElement = self.ltPlayerRelations[self.iActiveLeader][nPlayer]
			ltSortedRelations.remove((nFirstElement, self.iActiveLeader))
			ltSortedRelations.insert(0, (nFirstElement, self.iActiveLeader))

		# loop through all players and display leaderheads
		for nOffset in range (gc.getMAX_PLAYERS()):
			if ltSortedRelations[nOffset][1] != -1:
				break

		for i in range (self.nCount):
			iLoopPlayer = ltSortedRelations[nOffset + i][1]
			# ForeignAdvisorPrint ("iLoopPlayer = %d" % iLoopPlayer)

			# <!-- custom: hoist for performance optimization quite similarly to how gemini 3 pro proposed in a related solution -->
			currentPlayer = gc.getPlayer(iLoopPlayer)

			playerPanelName = self.getNextWidgetName()
			if iLoopPlayer == self.iActiveLeader:
				screen.attachPanel(mainPanelName, playerPanelName, "", "", False, True, PanelStyles.PANEL_STYLE_MAIN_BLACK50)
			else:
				screen.attachPanel(mainPanelName, playerPanelName, "", "", False, True, PanelStyles.PANEL_STYLE_MAIN_BLACK25)

			nCount = 1

			# <!-- custom: This is extra info by gemini 3 pro; check if accurate -->
			# Inner Loop: Draw the columns
			# iLoopPlayer = The Row Leader (You, or an AI)
			# j           = The Column Leader (The Rival)

			for j in range (gc.getMAX_PLAYERS()):
				if self.ltPlayerMet[j] and j in pageColumnSet:
					# <!-- custom: This is extra info by gemini 3 pro; check if accurate -->
					# This line HIDES the column for the Human Player (You), which matches your screenshot.
					# <!-- custom: pageColumnSet already excludes the active player so j != self.iActiveLeader is always true here; kept for clarity. (Claude Code Sonnet 4.6) -->
					if j != self.iActiveLeader:
						szName = self.getNextWidgetName()
						nAttitude = self.ltPlayerRelations[iLoopPlayer][j]

						# <!-- custom: This is extra info by gemini 3 pro; check if accurate -->
						# 1. Base Attitude Text (Smilies/Numbers)
						# <!-- custom: leave diagonal Glance cells empty: a player-vs-itself cell is not a real attitude modifier against another player.
						# Rendering the matrix default as +0 was misleading, and in Both mode it was inconsistent with real +0 relation cells that also show an attitude icon. See KI#140. (GPT-5.5) -->
						bSelfRelationCell = (j == iLoopPlayer)
						if bSelfRelationCell:
							szText = ""
						elif nAttitude is not None:
							szText = AttitudeUtil.getAttitudeText(j, iLoopPlayer, AdvisorOpt.isShowGlanceNumbers(), AdvisorOpt.isShowGlanceSmilies(), True, True, AdvisorOpt.isShowGlanceWarTrades()) # advc.152: WarTrades added
						else:
							szText = ""

						# <!-- custom: add "Willing to become a vassal" type of button as it is useful for the human player to see it in UI in the glances tab.
						# Also for information or exhaustiveness the human player occupies the first row and has no column in the glances tab it seems if i'm not mistaken.
						# Added with the combined help of claude sonnet 4.5 and gemini pro 3, since neither could get it right on their own or fast enough; claude helped most but gemini too and me too i mean thanks to me too.
						# I fed claude the C++ code of int CvTeamAI::AI_vassalTradeVal, DenialTypes CvTeamAI::AI_vassalTrade, int CvTeamAI::AI_surrenderTradeVal, and DenialTypes CvTeamAI::AI_surrenderTrade, since its previous python implementation didn't work.
						# Check if accurate -->
						# Goal: If this is MY Row (iLoopPlayer is me), check if the RIVAL (j) wants to be my vassal.
						# Vassal Check (Human Row Edition)
						if iLoopPlayer == self.iActiveLeader:
							# Define roles for this specific check
							pPotentialVassal = gc.getPlayer(j)           # The Rival (Column)
							# pPotentialMaster = currentPlayer           # Me (Row)

							# A. Are they ALREADY our vassal?
							if gc.getTeam(pPotentialVassal.getTeam()).isVassal(currentPlayer.getTeam()):
								szText += self.VASSAL_ICON

							# B. Are they WILLING to become our vassal?
							else:
								tradeData = TradeData()

								# Check 1: Peaceful Vassal
								tradeData.ItemType = TradeableItems.TRADE_VASSAL

								# Can we trade it? AND Is there NO denial?
								# Note: We ask if *pPotentialVassal* can trade *Vassal State* to *Us*
								if pPotentialVassal.canTradeItem(iLoopPlayer, tradeData, False):
									if pPotentialVassal.getTradeDenial(iLoopPlayer, tradeData) == DenialTypes.NO_DENIAL:
										szText += self.WILLING_VASSAL_ICON

								# Check 2: Capitulation (Surrender during war)
								# Only check if they are at war with us
								elif gc.getTeam(pPotentialVassal.getTeam()).isAtWar(currentPlayer.getTeam()):
									tradeData.ItemType = TradeableItems.TRADE_SURRENDER
									if pPotentialVassal.canTradeItem(iLoopPlayer, tradeData, False):
										if pPotentialVassal.getTradeDenial(iLoopPlayer, tradeData) == DenialTypes.NO_DENIAL:
											szText += self.WILLING_VASSAL_ICON
						# End - Vassal Check (Human Row Edition)

						# <advc.152>
						widgType = WidgetTypes.WIDGET_LEADERHEAD_RELATIONS
						if bSelfRelationCell:
							widgType = WidgetTypes.WIDGET_GENERAL
						elif AdvisorOpt.isShowGlanceWarTrades():
							widgType = WidgetTypes.WIDGET_LH_GLANCE
						# </advc.152>
						# <!-- custom: when trailing status icons >= 2 (e.g., +11 or -8 with WE + war/peace/war-trade icons), keep that trailing icon run at fixed font=2 to avoid last-glyph clipping at larger label-font scales (this was observed to also happen for single-digit attitudes, so we do not gate on the number of attitude digits). Keep the rest of the cell text at scaled label font. See KI#116. (GPT-5.3-Codex) -->
						szDisplayText = labelText(szText)
						if szText:
							iLastSpace = szText.rfind(u" ")
							if iLastSpace != -1:
								szTail = szText[iLastSpace + 1:]
								# <!-- custom: we use the final tail text shape here instead of a separate icon counter because icons are assembled across multiple code paths (AttitudeUtil + local appends), and this keeps the workaround local/simple. (GPT-5.4? + GPT-5.3-Codex) -->
								bHasPlainTrailingIcons = (szTail and szTail.find(u"<") == -1 and (not szTail[0].isdigit()) and szTail[0] != u"+" and szTail[0] != u"-")
								iTrailingIconCount = len(szTail)
								if bHasPlainTrailingIcons and iTrailingIconCount >= 2:
									szHead = szText[:iLastSpace]
									iLabelFont = SASTextScale.getSASUIFontLabel()
									if szHead:
										szDisplayText = u"<font=%d>%s</font> <font=2>%s</font>" % (iLabelFont, szHead, szTail)
									else:
										szDisplayText = u"<font=2>%s</font>" % szTail
						screen.setTextAt (szName, playerPanelName, szDisplayText, CvUtil.FONT_CENTER_JUSTIFY, self.X_GLANCE_OFFSET - 2 + (self.X_Spread * nCount), self.Y_GLANCE_OFFSET + self.Y_Text_Offset, -0.1, FontTypes.GAME_FONT, widgType, j, iLoopPlayer)
						nCount += 1

			if nCount > 8:
				screen.attachImageButton(playerPanelName, "", gc.getLeaderHeadInfo(currentPlayer.getLeaderType()).getButton(), GenericButtonSizes.BUTTON_SIZE_32, WidgetTypes.WIDGET_LEADERHEAD, iLoopPlayer, self.iActiveLeader, False)
			else:
				screen.attachImageButton(playerPanelName, "", gc.getLeaderHeadInfo(currentPlayer.getLeaderType()).getButton(), GenericButtonSizes.BUTTON_SIZE_46, WidgetTypes.WIDGET_LEADERHEAD, iLoopPlayer, self.iActiveLeader, False)

	def loadColIntoList (self, ltPlayers, ltTarget, nCol):
		nCount = 0
		for i in range (len (ltTarget)):
			if (self.ltPlayerMet[i]):
				# ForeignAdvisorPrint ("player met = %d; nCount = %d" % (i, nCount))
				ltTarget[nCount] = (ltPlayers[i][nCol], i)
				nCount += 1

	def handlePlusMinusToggle (self):
		# ForeignAdvisorPrint ("Entered handlePlusMinusToggle")

		self.bGlancePlus = not self.bGlancePlus
		self.drawContents (False)

	# <!-- custom: The mission rows were plain text (the user, 2026-11-21, Civ4ScreenShot0180).
	# Each now starts with a game-font character for what it does, read from the mission's own effects rather than its name, so a modmod's mission gets one too; "" for a mission with none of these effects. (Claude code Opus 5.5) -->
	def getEspionageMissionChar(self, pMission):
		if pMission.getBuyTechCostFactor() > 0 or pMission.isSeeResearch():
			szChar = SASVisuals.Commerce.char(CommerceTypes.COMMERCE_RESEARCH)
		elif pMission.getStealTreasuryTypes() > 0:
			szChar = SASVisuals.Commerce.GOLD_CHAR
		elif pMission.getCityInsertCultureAmountFactor() > 0:
			szChar = SASVisuals.Commerce.char(CommerceTypes.COMMERCE_CULTURE)
		elif pMission.getCityPoisonWaterCounter() > 0:
			szChar = SASVisuals.Font.UNHEALTHY_CHAR
		elif pMission.getCityUnhappinessCounter() > 0:
			szChar = SASVisuals.Font.UNHAPPY_CHAR
		elif pMission.getCityRevoltCounter() > 0:
			szChar = SASVisuals.Font.OCCUPATION_CHAR
		elif pMission.getSwitchReligionCostFactor() > 0:
			szChar = SASVisuals.Font.RELIGION_CHAR
		elif pMission.getDestroyProductionCostFactor() > 0:
			szChar = SASVisuals.Yield.PRODUCTION_CHAR
		# <!-- custom: Influence Civics and Sabotage were the two missions left without one (the user, 2026-11-21, Civ4ScreenShot0250): the silver star for forcing a civic, a mark of authority, and the strength sword for destroying a building, unit, project or tile improvement; neither is used by another mission.
		# AdvCiv shows the destroy missions as one Sabotage row (advc.120d below), which takes the sword too. (Claude code Opus 5.5) -->
		elif pMission.getSwitchCivicCostFactor() > 0 or pMission.getPlayerAnarchyCounter() > 0:
			szChar = SASVisuals.Font.SILVER_STAR_CHAR
		elif pMission.isDestroyImprovement() or pMission.getDestroyBuildingCostFactor() > 0 or pMission.getDestroyUnitCostFactor() > 0 or pMission.getDestroyProjectCostFactor() > 0:
			szChar = SASVisuals.Font.STRENGTH_CHAR
		elif pMission.getCounterespionageNumTurns() > 0:
			szChar = SASVisuals.Commerce.char(CommerceTypes.COMMERCE_ESPIONAGE)
		elif pMission.isSeeDemographics():
			szChar = SASVisuals.Font.CITIZEN_CHAR
		elif pMission.isInvestigateCity() or pMission.getVisibilityLevel() > 0:
			szChar = SASVisuals.Font.MAP_CHAR
		else:
			return u""
		return szChar + u" "

	# <!-- custom: Espionage tab logic integrated directly into CvForeignAdvisor (no helper class/wrapper object).
	# Kept existing Espionage comments unless obsolete. (GPT-5.3-Codex) -->

	def drawEspionageContents(self):

		self.deleteAllEspionageWidgets()

		# Create a new screen, called EspionageAdvisor, using the file EspionageAdvisor.py for input
		screen = self.getScreen()

		pActivePlayer = gc.getPlayer(self.ESP_iActivePlayer)
		pActiveTeam = gc.getTeam(pActivePlayer.getTeam())

		self.ESP_aiKnownPlayers = []
		self.ESP_aiUnknownPlayers = []
		self.ESP_iNumEntries= 0

		for iLoop in range(gc.getMAX_PLAYERS()):
			pPlayer = gc.getPlayer(iLoop)
			if (pPlayer.getTeam() != pActivePlayer.getTeam() and not pPlayer.isBarbarian()):
				if (pPlayer.isAlive()):
					if (pActiveTeam.isHasMet(pPlayer.getTeam())):

						self.ESP_aiKnownPlayers.append(iLoop)
						self.ESP_iNumEntries = self.ESP_iNumEntries + 1

		# <!-- custom: The old standalone Espionage Advisor reset target/city/mission state on every open, but integrating it into the persistent Foreign Advisor object made those selections survive indefinitely.
		# Preserve a still-valid target, but when the retained rival is no longer alive/met/eligible, clear all dependent state before selecting the first current target; this prevents stale city and mission data from following an invalid rival. See KI#234. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
		if self.ESP_iTargetPlayer not in self.ESP_aiKnownPlayers:
			self.ESP_iTargetPlayer = -1
			self.ESP_iActiveCityID = -1
			self.ESP_iSelectedMission = -1
		if self.ESP_iTargetPlayer == -1 and len(self.ESP_aiKnownPlayers) > 0:
			self.ESP_iTargetPlayer = self.ESP_aiKnownPlayers[0]

		while(self.ESP_iNumEntries < 17):
			self.ESP_iNumEntries = self.ESP_iNumEntries + 1
			self.ESP_aiUnknownPlayers.append(self.ESP_iNumEntries)
		bCompactLeaderRows = self.useCompactEspionageRows()
		if bCompactLeaderRows:
			self.widenEspionageLeftPaneForCompactRows()

		self.ESP_szMainPaneWidget = "EspionageMainPane"
		screen.addPanel( self.ESP_szMainPaneWidget, "", "", true, true, self.ESP_X_MAIN_PANE, self.ESP_Y_MAIN_PANE, self.ESP_W_MAIN_PANE, self.ESP_H_MAIN_PANE, PanelStyles.PANEL_STYLE_MAIN )

		self.ESP_szLeftPaneWidget = "LeftPane"
		screen.addPanel( self.ESP_szLeftPaneWidget, "", "", true, true, self.ESP_X_LEFT_PANE, self.ESP_Y_LEFT_PANE, self.ESP_W_LEFT_PANE, self.ESP_H_LEFT_PANE, PanelStyles.PANEL_STYLE_EMPTY )

		self.ESP_szScrollPanel = "ScrollPanel"
		screen.addPanel( self.ESP_szScrollPanel, "", "", true, true, self.ESP_X_SCROLL, self.ESP_Y_SCROLL, self.ESP_W_SCROLL, self.ESP_H_SCROLL, PanelStyles.PANEL_STYLE_EMPTY)

		############################
		#### Total EPs Per Turn Text
		############################
		# <!-- custom: top summary panel intentionally disabled in integrated Foreign->Espionage tab.
		# Redundant now that global commerce sliders are visible on the right; preserving this block commented
		# keeps rollback trivial if we want a dedicated Espionage header again later. (GPT-5.3-Codex) -->
		#self.ESP_szTotalPaneWidget = "TotalPane"
		#screen.addPanel( self.ESP_szTotalPaneWidget, "", "", true, true, self.ESP_X_TOTAL_PANE, self.ESP_Y_TOTAL_PANE, self.ESP_W_TOTAL_PANE, self.ESP_H_TOTAL_PANE, PanelStyles.PANEL_STYLE_MAIN )
		#
		## <advc.120c> Replace TOTAL_NUM_EPS text with espionage slider
		## (The slider is in the refresh function though)
		##self.szMakingText = "MakingText"
		##self.X_MAKING_TEXT = 490
		##self.Y_MAKING_TEXT = 85
		##szText = sasFontTagTitle + localText.getText("TXT_KEY_ESPIONAGE_SCREEN_TOTAL_NUM_EPS", (pActivePlayer.getCommerceRate(CommerceTypes.COMMERCE_ESPIONAGE), )) + SAS_FONT_TAG_CLOSE
		##screen.setLabel(self.szMakingText, "Background", szText, CvUtil.FONT_LEFT_JUSTIFY, self.X_MAKING_TEXT, self.Y_MAKING_TEXT, self.ESP_Z_CONTROLS, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
		## </advc.120c>

		############################
		#### Right Panel
		############################

		self.ESP_szRightPaneWidget = "RightPane"
		screen.addPanel( self.ESP_szRightPaneWidget, "", "", true, true, self.ESP_X_RIGHT_PANE, self.ESP_Y_RIGHT_PANE, self.ESP_W_RIGHT_PANE, self.ESP_H_RIGHT_PANE, PanelStyles.PANEL_STYLE_EMPTY )

		if (self.ESP_iTargetPlayer != -1):

			self.ESP_szCitiesTitleText = "CitiesTitle"
			szText = SASTextScale.sasFontTagTitle + self.TEXT_CONCEPT_CITIES + SASTextScale.SAS_FONT_TAG_CLOSE
			screen.setLabel(self.ESP_szCitiesTitleText, "Background", szText, CvUtil.FONT_LEFT_JUSTIFY, self.ESP_X_CITY_LIST, self.ESP_Y_CITY_LIST - 40, self.ESP_Z_CONTROLS, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

			self.ESP_szEffectsTitleText = "EffectsTitle"
			szText = SASTextScale.sasFontTagTitle + self.TEXT_ESPIONAGE_PASSIVE_EFFECTS + SASTextScale.SAS_FONT_TAG_CLOSE
			screen.setLabel(self.ESP_szEffectsTitleText, "Background", szText, CvUtil.FONT_LEFT_JUSTIFY, self.ESP_X_EFFECTS_LIST, self.ESP_Y_EFFECTS_LIST - 40, self.ESP_Z_CONTROLS, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

			self.ESP_szMissionsTitleText = "MissionsTitle"
			szText = SASTextScale.sasFontTagTitle + self.TEXT_ESPIONAGE_MISSIONS + SASTextScale.SAS_FONT_TAG_CLOSE
			screen.setLabel(self.ESP_szMissionsTitleText, "Background", szText, CvUtil.FONT_LEFT_JUSTIFY, self.ESP_X_MISSIONS_LIST, self.ESP_Y_MISSIONS_LIST - 40, self.ESP_Z_CONTROLS, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
			# advc.120d: was TXT_KEY_ESPIONAGE_SCREEN_COST
			self.ESP_szEffectsCostTitleText = "EffectsCostTitle"
			szText = SASTextScale.sasFontTagTitle + self.TEXT_MISC_THRESHOLD + SASTextScale.SAS_FONT_TAG_CLOSE
			# advc.120d: Subtract 40 from horizontal position
			screen.setLabel(self.ESP_szEffectsCostTitleText, "Background", szText, CvUtil.FONT_LEFT_JUSTIFY, self.ESP_X_EFFECTS_COSTS_LIST-40, self.ESP_Y_EFFECTS_COSTS_LIST - 40, self.ESP_Z_CONTROLS, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

			self.ESP_szMissionsCostTitleText = "MissionsCostTitle"
			szText = SASTextScale.sasFontTagTitle + self.TEXT_ESPIONAGE_COST + SASTextScale.SAS_FONT_TAG_CLOSE
			screen.setLabel(self.ESP_szMissionsCostTitleText, "Background", szText, CvUtil.FONT_LEFT_JUSTIFY, self.ESP_X_MISSIONS_COSTS_LIST, self.ESP_Y_MISSIONS_COSTS_LIST - 40, self.ESP_Z_CONTROLS, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

			############################
			#### Left Leaders Panel
			############################

			wNamePanel = 220
			hNamePanel = 30
			iCompactXWeight, iCompactXPoints, iCompactXAmount = self.getCompactEspionageRowColumns()

			for iPlayerID in self.ESP_aiKnownPlayers:

				pTargetPlayer = gc.getPlayer(iPlayerID)

				iTargetTeam = pTargetPlayer.getTeam()

				iX = 0
				iY = 14

				attach = "LeaderContainer%d" % (iPlayerID)

				screen.attachPanel(self.ESP_szScrollPanel, attach, "", "", True, False, PanelStyles.PANEL_STYLE_STANDARD)

				szName = "LeaderImageA%d" %(iPlayerID)
				screen.attachSeparator(attach, szName, true, 30)

				self.ESP_iLeaderImagesID = 456
				szName = "LeaderImage%d" %(iPlayerID)
				if bCompactLeaderRows:
					screen.addCheckBoxGFCAt(attach, szName, gc.getLeaderHeadInfo(gc.getPlayer(iPlayerID).getLeaderType()).getButton(), SASVisuals.InterfaceArt.BUTTON_HILITE_SQUARE, self.ESP_COMPACT_ROW_X_ICON, 2, self.ESP_COMPACT_LEADER_ICON_SIZE, self.ESP_COMPACT_LEADER_ICON_SIZE, WidgetTypes.WIDGET_GENERAL, self.ESP_iLeaderImagesID, iPlayerID, ButtonStyles.BUTTON_STYLE_LABEL, False)
				else:
					screen.addCheckBoxGFCAt(attach, szName, gc.getLeaderHeadInfo(gc.getPlayer(iPlayerID).getLeaderType()).getButton(), SASVisuals.InterfaceArt.BUTTON_HILITE_SQUARE, self.ESP_ROW_X_LEADER_ICON, self.ESP_ROW_Y_LEADER_ICON, self.ESP_ROW_LEADER_ICON_SIZE, self.ESP_ROW_LEADER_ICON_SIZE, WidgetTypes.WIDGET_GENERAL, self.ESP_iLeaderImagesID, iPlayerID, ButtonStyles.BUTTON_STYLE_LABEL, False)
				if (self.ESP_iTargetPlayer == iPlayerID):
					screen.setState(szName, true)

				if not bCompactLeaderRows:
					szName = "LeaderNamePanel%d" %(iPlayerID)
					screen.attachPanelAt( attach, szName, "", "", true, false, PanelStyles.PANEL_STYLE_MAIN, iX + 5, iY-15, wNamePanel, hNamePanel, WidgetTypes.WIDGET_GENERAL, -1, -1 )

				szName = "NameText%d" %(iPlayerID)
				szTempBuffer = u"<color=%d,%d,%d,%d>%s (%s)</color>" %(pTargetPlayer.getPlayerTextColorR(), pTargetPlayer.getPlayerTextColorG(), pTargetPlayer.getPlayerTextColorB(), pTargetPlayer.getPlayerTextColorA(), pTargetPlayer.getName(), self.getEspionageMultiplierAgainstTarget(iPlayerID, bCompactLeaderRows))
				szText = SASTextScale.sasFontTagLabel + szTempBuffer + SASTextScale.SAS_FONT_TAG_CLOSE
				if bCompactLeaderRows:
					screen.setLabelAt( szName, attach, szText, CvUtil.FONT_LEFT_JUSTIFY, self.ESP_COMPACT_ROW_X_NAME, self.ESP_COMPACT_ROW_Y_TEXT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
				else:
					screen.setLabelAt( szName, attach, szText, 0, iX + self.ESP_ROW_X_NAME, iY + self.ESP_ROW_Y_TOP, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

				szName = "PointsText%d" %(iPlayerID)
				szText = SASTextScale.sasFontTagLabel + localText.getText("TXT_KEY_ESPIONAGE_NUM_EPS", (pActiveTeam.getEspionagePointsAgainstTeam(iTargetTeam), )) + SASTextScale.SAS_FONT_TAG_CLOSE
				if bCompactLeaderRows:
					screen.setLabelAt( szName, attach, szText, CvUtil.FONT_RIGHT_JUSTIFY, iCompactXPoints, self.ESP_COMPACT_ROW_Y_TEXT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
				else:
					screen.setLabelAt( szName, attach, szText, 0, self.ESP_ROW_X_RIGHT, iY + self.ESP_ROW_Y_TOP + 1, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

				szName = "SpendingText%d" %(iPlayerID)
				if bCompactLeaderRows:
					szText = SASTextScale.sasFontTagLabel + (u"%d" %(pActivePlayer.getEspionageSpendingWeightAgainstTeam(iTargetTeam))) + SASTextScale.SAS_FONT_TAG_CLOSE
					screen.setLabelAt( szName, attach, szText, CvUtil.FONT_RIGHT_JUSTIFY, iCompactXWeight, self.ESP_COMPACT_ROW_Y_TEXT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
				else:
					szText = SASTextScale.sasFontTagLabel + (u"%s: %d" %(self.TEXT_ESPIONAGE_WEIGHT, pActivePlayer.getEspionageSpendingWeightAgainstTeam(iTargetTeam))) + SASTextScale.SAS_FONT_TAG_CLOSE
					screen.setLabelAt( szName, attach, szText, 0, self.ESP_ROW_X_WEIGHT, iY + self.ESP_ROW_Y_WEIGHT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

				szName = "AmountText%d" %(iPlayerID)
				szText = self.getEspionagePerTurnText(pActivePlayer.getEspionageSpending(iTargetTeam))

				if bCompactLeaderRows:
					screen.setLabelAt( szName, attach, szText, CvUtil.FONT_RIGHT_JUSTIFY, iCompactXAmount, self.ESP_COMPACT_ROW_Y_TEXT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
				else:
					screen.setLabelAt( szName, attach, szText, 0, self.ESP_ROW_X_RIGHT, iY + self.ESP_ROW_Y_WEIGHT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

				iSize = 16
				self.ESP_iIncreaseButtonID = 555
				szName = "IncreaseButton%d" %(iPlayerID)
				if bCompactLeaderRows:
					iSize = self.ESP_COMPACT_BUTTON_SIZE
					screen.setImageButtonAt( szName, attach, SASVisuals.InterfaceArt.INTERFACE_BUTTONS_PLUS, self.ESP_COMPACT_ROW_X_BUTTON_PLUS, self.ESP_COMPACT_ROW_Y_BUTTON, iSize, iSize, WidgetTypes.WIDGET_GENERAL, self.ESP_iIncreaseButtonID, iPlayerID )
				else:
					screen.setImageButtonAt( szName, attach, SASVisuals.InterfaceArt.INTERFACE_BUTTONS_PLUS, self.ESP_ROW_X_BUTTON_PLUS, iY + self.ESP_ROW_Y_BUTTON, iSize, iSize, WidgetTypes.WIDGET_GENERAL, self.ESP_iIncreaseButtonID, iPlayerID )
				self.ESP_iDecreaseButtonID = 556
				szName = "DecreaseButton%d" %(iPlayerID)
				if bCompactLeaderRows:
					screen.setImageButtonAt( szName, attach, SASVisuals.InterfaceArt.INTERFACE_BUTTONS_MINUS, self.ESP_COMPACT_ROW_X_BUTTON_MINUS, self.ESP_COMPACT_ROW_Y_BUTTON, iSize, iSize, WidgetTypes.WIDGET_GENERAL, self.ESP_iDecreaseButtonID, iPlayerID )
				else:
					screen.setImageButtonAt( szName, attach, SASVisuals.InterfaceArt.INTERFACE_BUTTONS_MINUS, self.ESP_ROW_X_BUTTON_MINUS, iY + self.ESP_ROW_Y_BUTTON, iSize, iSize, WidgetTypes.WIDGET_GENERAL, self.ESP_iDecreaseButtonID, iPlayerID )

			for iPlayerID in self.ESP_aiUnknownPlayers:
				attach = "EmptyLeaderContainer%d" % (iPlayerID)
				screen.attachPanel(self.ESP_szScrollPanel, attach, "", "", True, False, PanelStyles.PANEL_STYLE_STANDARD)
				screen.attachSeparator(attach, "EmptyLeaderImageA%d" %(iPlayerID), true, 30)

	def getEspionageMultiplierAgainstTarget(self, iTargetPlayer=-1, bCompact=False):

		szMultiplier = ""

		if (iTargetPlayer == -1):
			iTargetPlayer = self.ESP_iTargetPlayer

		pActivePlayer = gc.getPlayer(self.ESP_iActivePlayer)
		pActiveTeam = gc.getTeam(pActivePlayer.getTeam())
		pTargetPlayer = gc.getPlayer(iTargetPlayer)
		pTargetTeam = gc.getTeam(pTargetPlayer.getTeam())

		iModifier = getEspionageModifier(pActivePlayer.getTeam(), pTargetPlayer.getTeam())
		if bCompact:
			szMultiplier = u"%d%%" %(iModifier)
		else:
			szMultiplier = localText.getText("TXT_KEY_ESPIONAGE_COST", (iModifier, ))

		if (pActiveTeam.getCounterespionageTurnsLeftAgainstTeam(pTargetPlayer.getTeam()) > 0):
			szMultiplier += u"*"

		if (pTargetTeam.getCounterespionageTurnsLeftAgainstTeam(pActivePlayer.getTeam()) > 0):
			szMultiplier += u"+"

		return szMultiplier

	def getEspionagePerTurnText(self, iEspionagePerTurn):
		# <!-- custom: centralize the repeated EPs-per-turn formatting; compact rows still use the normal translated text because the widened left pane has enough room and the full label is clearer. (GPT-5.5-Thinking + GPT-5.5?) -->
		szPerTurn = localText.getText("TXT_KEY_ESPIONAGE_NUM_EPS_PER_TURN", (iEspionagePerTurn, ))
		if iEspionagePerTurn > 0:
			return SASTextScale.sasFontTagLabel + (u"<color=0,255,0,0>%s</color>" %(szPerTurn)) + SASTextScale.SAS_FONT_TAG_CLOSE
		return SASTextScale.sasFontTagLabel + (u"<color=192,0,0,0>%s</color>" %(szPerTurn)) + SASTextScale.SAS_FONT_TAG_CLOSE

	def useCompactEspionageRows(self):
		if self.SAS_FOREIGN_UI_ESP_COMPACT_ROWS_THRESH is None:
			self.SAS_FOREIGN_UI_ESP_COMPACT_ROWS_THRESH = SASSessionTunables.SAS_FOREIGN_UI_ESP_COMPACT_ROWS_THRESH
		return (self.SAS_FOREIGN_UI_ESP_COMPACT_ROWS_THRESH <= 0 or len(self.ESP_aiKnownPlayers) > self.SAS_FOREIGN_UI_ESP_COMPACT_ROWS_THRESH)

	def getCompactEspionageRowColumns(self):
		iCompactXAmount = min(self.ESP_COMPACT_ROW_X_AMOUNT, self.ESP_W_SCROLL - self.ESP_COMPACT_ROW_RIGHT_MARGIN)
		iCompactXPoints = min(self.ESP_COMPACT_ROW_X_POINTS, iCompactXAmount - 80)
		iCompactXWeight = min(self.ESP_COMPACT_ROW_X_WEIGHT, iCompactXPoints - 80)
		iCompactXWeight = max(self.ESP_COMPACT_ROW_X_NAME + 150, iCompactXWeight)
		iCompactXPoints = max(iCompactXWeight + 55, iCompactXPoints)
		iCompactXAmount = max(iCompactXPoints + 70, iCompactXAmount)
		return iCompactXWeight, iCompactXPoints, iCompactXAmount

	def refreshEspionageScreen(self):

		self.deleteAllEspionageWidgets()

		if (self.ESP_iTargetPlayer != -1):

			# Create a new screen, called EspionageAdvisor, using the file EspionageAdvisor.py for input
			screen = self.getScreen()

			pActivePlayer = gc.getPlayer(self.ESP_iActivePlayer)
			pActiveTeam = gc.getTeam(pActivePlayer.getTeam())

			# <!-- custom: disabled the Espionage slider draw here: global commerce sliders already exist on the right, so this duplicate control is redundant/noisy in the integrated Foreign tab.
			# Keep drawEspionageSlider() code for possible future reuse. (GPT-5.3-Codex) -->
			# self.drawEspionageSlider() # advc.120c

			bCompactLeaderRows = self.useCompactEspionageRows()
			aCompactColumns = self.getCompactEspionageRowColumns()
			iCompactXWeight = aCompactColumns[0]
			iCompactXAmount = aCompactColumns[2]

			for iPlayerID in self.ESP_aiKnownPlayers:

				iX = 0
				iY = 15

				pTargetPlayer = gc.getPlayer(iPlayerID)
				iTargetTeam = pTargetPlayer.getTeam()

				attach = "LeaderContainer%d" % (iPlayerID)

				szName = "SpendingText%d" %(iPlayerID)
				screen.deleteWidget(szName)
				if bCompactLeaderRows:
					szText = SASTextScale.sasFontTagLabel + u"%d" %(pActivePlayer.getEspionageSpendingWeightAgainstTeam(iTargetTeam)) + SASTextScale.SAS_FONT_TAG_CLOSE
					screen.setLabelAt( szName, attach, szText, CvUtil.FONT_RIGHT_JUSTIFY, iCompactXWeight, self.ESP_COMPACT_ROW_Y_TEXT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
				else:
					szText = SASTextScale.sasFontTagLabel + self.TEXT_ESPIONAGE_WEIGHT + ": %d" %(pActivePlayer.getEspionageSpendingWeightAgainstTeam(iTargetTeam)) + SASTextScale.SAS_FONT_TAG_CLOSE
					screen.setLabelAt( szName, attach, szText, 0, self.ESP_ROW_X_WEIGHT, iY + self.ESP_ROW_Y_WEIGHT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

				szName = "AmountText%d" %(iPlayerID)
				szText = self.getEspionagePerTurnText(pActivePlayer.getEspionageSpending(iTargetTeam))

				screen.deleteWidget(szName)
				if bCompactLeaderRows:
					screen.setLabelAt( szName, attach, szText, CvUtil.FONT_RIGHT_JUSTIFY, iCompactXAmount, self.ESP_COMPACT_ROW_Y_TEXT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
				else:
					screen.setLabelAt( szName, attach, szText, 0, self.ESP_ROW_X_RIGHT, iY + self.ESP_ROW_Y_WEIGHT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

			# Is there any other players which have been met?
			if (self.ESP_iTargetPlayer != -1):

				pTargetPlayer = gc.getPlayer(self.ESP_iTargetPlayer)
				pyTargetPlayer = EspionagePyPlayer(self.ESP_iTargetPlayer)
				iTargetTeam = pTargetPlayer.getTeam() # advc.120d
				# List of Cities
				self.ESP_szCityListBox = self.getNextEspionageWidgetName()
				screen.addListBoxGFC(self.ESP_szCityListBox, "", self.ESP_X_CITY_LIST, self.ESP_Y_CITY_LIST, self.ESP_W_CITY_LIST, self.ESP_H_CITY_LIST, TableStyles.TABLE_STYLE_STANDARD)
				screen.enableSelect(self.ESP_szCityListBox, True)
				screen.setStyle(self.ESP_szCityListBox, "Table_StandardCiv_Style")

				# Loop through target's cities, see which are visible and add them to the list
				apCityList = pyTargetPlayer.getCityList()

				iLoop = 0

				for pyCity in apCityList:

					pCity = pyCity.GetCy()

					if (pCity.isRevealed(pActivePlayer.getTeam(), false)):
						appendListBoxStringLabel(screen, self.ESP_szCityListBox, pCity.getName(), WidgetTypes.WIDGET_GENERAL, pCity.getID(), 0, CvUtil.FONT_LEFT_JUSTIFY)

						if (self.ESP_iActiveCityID == -1 or pTargetPlayer.getCity(self.ESP_iActiveCityID).isNone()):
							self.ESP_iActiveCityID = pCity.getID()

						if (self.ESP_iActiveCityID == pCity.getID()):
							screen.setSelectedListBoxStringGFC(self.ESP_szCityListBox, iLoop)

						iLoop += 1

				#screen.updateListBox(self.ESP_szCityListBox)

				wTable0 = self.ESP_W_EFFECTS_LIST
				wTable1 = 0
				wTable2 = self.ESP_W_EFFECTS_COSTS_LIST
				wTable3 = 20

				szEffectsTable = self.getNextEspionageWidgetName()
				szHelpText = self.TEXT_ESPIONAGE_PASSIVE_AUTOMATIC
				screen.addTableControlGFCWithHelp(szEffectsTable, 4, self.ESP_X_EFFECTS_LIST, self.ESP_Y_EFFECTS_LIST, self.ESP_W_EFFECTS_LIST + self.ESP_W_EFFECTS_COSTS_LIST + wTable1 + wTable3, self.ESP_H_EFFECTS_LIST, False, False, 32,32, TableStyles.TABLE_STYLE_STANDARD, szHelpText)
				screen.setTableColumnHeader(szEffectsTable, 0, "", wTable0)
				screen.setTableColumnHeader(szEffectsTable, 1, "", wTable1)
				screen.setTableColumnHeader(szEffectsTable, 2, "", wTable2)
				screen.setTableColumnHeader(szEffectsTable, 3, "", wTable3)

				szMissionsTable = self.getNextEspionageWidgetName()
				szHelpText = self.TEXT_ESPIONAGE_MISSIONS_SPY
				# <advc.120d>
				if not pActivePlayer.canSpy():
					szHelpText = self.TEXT_ESPIONAGE_NO_SPY # </advc.120d>
				screen.addTableControlGFCWithHelp(szMissionsTable, 4, self.ESP_X_MISSIONS_LIST, self.ESP_Y_MISSIONS_LIST, self.ESP_W_MISSIONS_LIST + self.ESP_W_MISSIONS_COSTS_LIST + wTable1 + wTable3, self.ESP_H_MISSIONS_LIST, False, False, 32,32, TableStyles.TABLE_STYLE_STANDARD, szHelpText)
				screen.setTableColumnHeader(szMissionsTable, 0, "", wTable0)
				screen.setTableColumnHeader(szMissionsTable, 1, "", wTable1)
				screen.setTableColumnHeader(szMissionsTable, 2, "", wTable2)
				screen.setTableColumnHeader(szMissionsTable, 3, "", wTable3)

				# Loop through all Missions
				# <!-- custom: Fixed texts read once before the loop rather than at each pass, which cost about 0.8 microseconds a lookup. See KI#128.10. (Claude code Opus 5.5) -->
				szTextEspionageSabotage = localText.getText("TXT_KEY_ESPIONAGE_SABOTAGE", ())
				for iPass in range(3): # advc.120d
					for iMissionLoop in range(gc.getNumEspionageMissionInfos()):

						pMission = gc.getEspionageMissionInfo(iMissionLoop)
						if (pMission.getCost() == -1):
							continue # advc
						# <advc.120d>
						isSabotage = False
						if pMission.getDestroyProjectCostFactor() + pMission.getDestroyBuildingCostFactor() + pMission.getDestroyProductionCostFactor() > 0 or pMission.isDestroyImprovement():
							isSabotage = True
						isSteal = False
						if pMission.getBuyTechCostFactor() + pMission.getStealTreasuryTypes() > 0:
							isSteal = True
						if (iPass < 2) == isSabotage or (iPass > 0) == isSteal:
							continue
						# Moved up:
						pActiveCity = gc.getPlayer(self.ESP_iTargetPlayer).getCity(self.ESP_iActiveCityID)
						# </advc.120d>
						# Only passive effects
						if (pMission.isPassive()):

							pPlot = None

							if (self.ESP_iActiveCityID != -1 and pMission.isTargetsCity()):
								pPlot = pActiveCity.plot()

							if (self.ESP_iActiveCityID != -1 or not pMission.isTargetsCity()):

								iCost = pActivePlayer.getEspionageMissionCost(iMissionLoop, self.ESP_iTargetPlayer, pPlot, -1)

								szTechText = ""
								if (pMission.getTechPrereq() != -1):
									szTechText = " (%s)" %(gc.getTechInfo(pMission.getTechPrereq()).getDescription())

								szText = self.getEspionageMissionChar(pMission) + pMission.getDescription() + szTechText

								if (pMission.getTechPrereq() != -1):
									pTeam = gc.getTeam(pActivePlayer.getTeam())
									if (not pTeam.isHasTech(pMission.getTechPrereq())):
										szText = u"<color=255,0,0,0>%s</color>" %(szText)
								# <advc.120d>
								costStr = str(iCost)
								if pActivePlayer.canDoEspionageMission(iMissionLoop, self.ESP_iTargetPlayer, pPlot, 0):
									costStr = localText.changeTextColor(costStr, SASVisuals.Color.GREEN)
								# </advc.120d>
								iRow = screen.appendTableRow(szEffectsTable)
								setTableTextLabel(screen, szEffectsTable, 0, iRow, szText, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
								setTableTextLabel(screen, szEffectsTable, 2, iRow, costStr, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)

						# Active Mission
						else:
							# <advc.120d>
							if not pActivePlayer.canSpy():
								continue # </advc.120d>
							if (self.ESP_iSelectedMission == -1):
								self.ESP_iSelectedMission = iMissionLoop

							pPlot = -1
							if (self.ESP_iActiveCityID != -1):
								pPlot = pActiveCity.plot()
							else:
								pPlot = None

							iCost = pActivePlayer.getEspionageMissionCost(iMissionLoop, self.ESP_iTargetPlayer, pPlot, -1)

							szTechText = ""
							if (pMission.getTechPrereq() != -1):
								szTechText = " (%s)" %(gc.getTechInfo(pMission.getTechPrereq()).getDescription())
							# <advc.120d>
							elif pMission.getBuyTechCostFactor() > 0 and iCost > 0 and pActivePlayer.canSeeTech(self.ESP_iTargetPlayer):
								stealTech = pActivePlayer.getStealCostTech(self.ESP_iTargetPlayer)
								if stealTech >= 0:
									szTechText = " (%s)" %(gc.getTechInfo(stealTech).getDescription())
							missingPrereq = False
							# </advc.120d>
							# <!-- custom: Choose the grouped Sabotage label before applying prerequisite tint, so the replacement keeps both the icon and the disabled styling. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
							if isSabotage and pMission.getDestroyProductionCostFactor() > 0:
								szText = SASVisuals.Font.STRENGTH_CHAR + u" " + szTextEspionageSabotage
							else:
								szText = self.getEspionageMissionChar(pMission) + pMission.getDescription() + szTechText

							if (pMission.getTechPrereq() != -1):
								pTeam = gc.getTeam(pActivePlayer.getTeam())
								if (not pTeam.isHasTech(pMission.getTechPrereq())):
									szText = u"<color=255,0,0,0>%s</color>" %(szText)
									missingPrereq = True
							# <advc.120d>
							costStr = "(n/a)"
							if iCost > 0:
								costStr = str(iCost)
								if pActiveTeam.getEspionagePointsAgainstTeam(iTargetTeam) >= iCost:
									costStr = localText.changeTextColor(costStr, SASVisuals.Color.GREEN)
							# Secret costs
							if pMission.getBuyTechCostFactor() > 0 and not pActivePlayer.canSeeTech(self.ESP_iTargetPlayer):
								# This can't happen so long as Alphabet enables both Spies and tech trading
								costStr = "?"
							# Display the Destroy missions as a single item
							elif isSabotage:
								if pMission.getDestroyProductionCostFactor() > 0:
									costStr = "?"
								elif pMission.getDestroyProjectCostFactor() <= 0 or iCost <= 0:
									continue
							if pMission.getStealTreasuryTypes() > 0 and iCost > 0:
								if not missingPrereq:
									iAmount = pActivePlayer.getEspionageGoldQuantity(iMissionLoop, self.ESP_iTargetPlayer, pActiveCity)
									if iAmount > 0:
										szText += " (%s)" %(localText.getText("TXT_KEY_ESPIONAGE_STEAL_AMOUNT", (iAmount,)))
								else: # Don't give away AI gold if the player can't actually steal gold
									costStr = "?"
							iRow = screen.appendTableRow(szMissionsTable)
							setTableTextLabel(screen, szMissionsTable, 2, iRow, costStr, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
							# The line below: Moved down </advc.120d>
							setTableTextLabel(screen, szMissionsTable, 0, iRow, szText, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
		return 0

	# returns a unique ID for a widget in this screen
	def getNextEspionageWidgetName(self):
		szName = self.ESP_WIDGET_ID + str(self.nEspionageWidgetCount)
		self.nEspionageWidgetCount += 1
		return szName

	def deleteAllEspionageWidgets(self):
		screen = self.getScreen()
		i = self.nEspionageWidgetCount - 1
		while (i >= 0):
			self.nEspionageWidgetCount = i
			screen.deleteWidget(self.getNextEspionageWidgetName())
			i -= 1

		self.nEspionageWidgetCount = 0

	# Will handle the input for this screen...
	def handleEspionageInput(self, inputClass):
		'Calls function mapped in EspionageAdvisorInputMap'

		screen = self.getScreen()

		##### Debug Dropdown #####
		if (CyGame().isDebugMode()):
			if (inputClass.getFunctionName() == self.ESP_DEBUG_DROPDOWN_ID):
				iIndex = screen.getSelectedPullDownID(self.ESP_DEBUG_DROPDOWN_ID)
				self.ESP_iActivePlayer = screen.getPullDownData(self.ESP_DEBUG_DROPDOWN_ID, iIndex)
				self.ESP_iTargetPlayer = -1 # advc.001d
				self.drawEspionageContents()
				CyInterface().setDirty(InterfaceDirtyBits.Espionage_Advisor_DIRTY_BIT, True)
		# advc.001d: Moved from above the Debug menu
		pActivePlayer = gc.getPlayer(self.ESP_iActivePlayer)
		bCompactLeaderRows = self.useCompactEspionageRows()

		if (self.ESP_iTargetPlayer != -1):

			##### Player Images #####
			if (inputClass.getData1() == self.ESP_iLeaderImagesID):

				self.ESP_iTargetPlayer = inputClass.getData2()

				# Loop through all images
				for iPlayerID in self.ESP_aiKnownPlayers:
					szName = "LeaderImage%d" %(iPlayerID)
					if (self.ESP_iTargetPlayer == iPlayerID):
						screen.setState(szName, true)
					else:
						screen.setState(szName, false)

					self.ESP_iActiveCityID = -1

				CyInterface().setDirty(InterfaceDirtyBits.Espionage_Advisor_DIRTY_BIT, True)

			##### City Listbox #####
			if ("%s%d" %(inputClass.getFunctionName(), inputClass.getID()) == self.ESP_szCityListBox):
				iCityID = inputClass.getData1()
				self.ESP_iActiveCityID = iCityID#gc.getPlayer(self.ESP_iTargetPlayer).getCity(iCityID)
				CyInterface().setDirty(InterfaceDirtyBits.Espionage_Advisor_DIRTY_BIT, True)

			# Is there any other players which have been met?
			if (self.ESP_iTargetPlayer != -1):

				##### Increase Button #####
				if (inputClass.getData1() == self.ESP_iIncreaseButtonID):

					iPlayerID = inputClass.getData2()
					iTargetTeam = gc.getPlayer(iPlayerID).getTeam()

					#CyMessageControl().sendEspionageSpendingWeightChange(iTargetTeam, 1)
					# K-Mod. Right click -> min/max
					if (inputClass.getFlags() & MouseFlags.MOUSE_RBUTTONUP):
						CyMessageControl().sendEspionageSpendingWeightChange(iTargetTeam, 99)
					else:
						CyMessageControl().sendEspionageSpendingWeightChange(iTargetTeam, 1)
					# K-Mod end

					szText = self.getEspionagePerTurnText(pActivePlayer.getEspionageSpending(iTargetTeam))

					if bCompactLeaderRows:
						iCompactXAmount = self.getCompactEspionageRowColumns()[2]
						screen.setLabelAt( "AmountText%d" %(iPlayerID), "LeaderContainer%d" % (iPlayerID), szText, CvUtil.FONT_RIGHT_JUSTIFY, iCompactXAmount, self.ESP_COMPACT_ROW_Y_TEXT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
					else:
						screen.setLabelAt( "AmountText%d" %(iPlayerID), "LeaderContainer%d" % (iPlayerID), szText, 0, self.ESP_ROW_X_RIGHT, 15 + self.ESP_ROW_Y_WEIGHT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

					CyInterface().setDirty(InterfaceDirtyBits.Espionage_Advisor_DIRTY_BIT, True)

				##### Decrease Button #####
				elif (inputClass.getData1() == self.ESP_iDecreaseButtonID):

					iPlayerID = inputClass.getData2()
					iTargetTeam = gc.getPlayer(iPlayerID).getTeam()

					if (pActivePlayer.getEspionageSpendingWeightAgainstTeam(iTargetTeam) > 0):	# Can't reduce weight below 0

						#CyMessageControl().sendEspionageSpendingWeightChange(iTargetTeam, -1)
						# K-Mod. Right click -> min/max
						if (inputClass.getFlags() & MouseFlags.MOUSE_RBUTTONUP):
							CyMessageControl().sendEspionageSpendingWeightChange(iTargetTeam, -99)
						else:
							CyMessageControl().sendEspionageSpendingWeightChange(iTargetTeam, -1)
						# K-Mod end

						szText = self.getEspionagePerTurnText(pActivePlayer.getEspionageSpending(iTargetTeam))

						if bCompactLeaderRows:
							iCompactXAmount = self.getCompactEspionageRowColumns()[2]
							screen.setLabelAt( "AmountText%d" %(iPlayerID), "LeaderContainer%d" % (iPlayerID), szText, CvUtil.FONT_RIGHT_JUSTIFY, iCompactXAmount, self.ESP_COMPACT_ROW_Y_TEXT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
						else:
							screen.setLabelAt( "AmountText%d" %(iPlayerID), "LeaderContainer%d" % (iPlayerID), szText, 0, self.ESP_ROW_X_RIGHT, 15 + self.ESP_ROW_Y_WEIGHT, self.ESP_Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

						CyInterface().setDirty(InterfaceDirtyBits.Espionage_Advisor_DIRTY_BIT, True)

		return 0

	# <advc.120c>
	def drawEspionageSlider(self):
		screen = self.getScreen()
		pActivePlayer = gc.getPlayer(self.ESP_iActivePlayer)

		eCommerce = CommerceTypes.COMMERCE_ESPIONAGE
		if not pActivePlayer.isCommerceFlexible(eCommerce):
			return

		# Copied from EconomicsAdvisor.py
		x = self.ESP_X_TOTAL_PANE
		y = self.ESP_Y_TOTAL_PANE
		# <!-- custom: Replace the former screen-instance define cache with one read per commerce-control redraw so explicit runtime increment changes reach both +/- buttons; retain local reuse within this draw. See KI#128.2. (Claude code Sonnet 4.6 + GPT-6.1-Sol) -->
		iCommercePercentChangeIncrements = SASCurrentDefines.getInt("COMMERCE_PERCENT_CHANGE_INCREMENTS")
		screen.setButtonGFC("plusButton", u"", "", x + self.ESP_TEXT_MARGIN, y + self.ESP_TEXT_MARGIN, 20, 20, WidgetTypes.WIDGET_CHANGE_PERCENT, eCommerce, iCommercePercentChangeIncrements, ButtonStyles.BUTTON_STYLE_CITY_PLUS )
		screen.setButtonGFC("minusButton", u"", "", x + self.ESP_TEXT_MARGIN + 24, y + self.ESP_TEXT_MARGIN, 20, 20, WidgetTypes.WIDGET_CHANGE_PERCENT, eCommerce, -iCommercePercentChangeIncrements, ButtonStyles.BUTTON_STYLE_CITY_MINUS )
		szText = SASTextScale.sasFontTagLabel + gc.getCommerceInfo(eCommerce).getDescription() + u" (" + unicode(pActivePlayer.getCommercePercent(eCommerce)) + u"%)" + SASTextScale.SAS_FONT_TAG_CLOSE
		screen.setLabel("espRateLabel", "Background", szText, CvUtil.FONT_LEFT_JUSTIFY, x + self.ESP_TEXT_MARGIN + 50, y + self.ESP_TEXT_MARGIN, self.ESP_Z_CONTROLS + self.ESP_DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
		szRate = SASTextScale.sasFontTagLabel + unicode(pActivePlayer.getCommerceRate(CommerceTypes(eCommerce))) + SASTextScale.SAS_FONT_TAG_CLOSE
		screen.setLabel("espRate", "Background", szRate, CvUtil.FONT_RIGHT_JUSTIFY, x + self.ESP_PANE_WIDTH - self.ESP_TEXT_MARGIN, y + self.ESP_TEXT_MARGIN, self.ESP_Z_CONTROLS + self.ESP_DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		# Update labels
		screen.deleteWidget("espRateLabel")
		screen.deleteWidget("espRate")
		# Same code as above, except for the buttons
		eCommerce = CommerceTypes.COMMERCE_ESPIONAGE
		szText = SASTextScale.sasFontTagLabel + gc.getCommerceInfo(eCommerce).getDescription() + u" (" + unicode(pActivePlayer.getCommercePercent(eCommerce)) + u"%)" + SASTextScale.SAS_FONT_TAG_CLOSE
		screen.setLabel("espRateLabel", "Background", szText, CvUtil.FONT_LEFT_JUSTIFY, x + self.ESP_TEXT_MARGIN + 50, y + self.ESP_TEXT_MARGIN, self.ESP_Z_CONTROLS + self.ESP_DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
		szRate = SASTextScale.sasFontTagLabel + (u"<color=0,255,0,0>%s</color>" %(localText.getText("TXT_KEY_ESPIONAGE_NUM_EPS_PER_TURN", (pActivePlayer.getCommerceRate(CommerceTypes(eCommerce)), )))) + SASTextScale.SAS_FONT_TAG_CLOSE
		screen.setLabel("espRate", "Background", szRate, CvUtil.FONT_RIGHT_JUSTIFY, x + self.ESP_PANE_WIDTH + self.ESP_TEXT_MARGIN, y + self.ESP_TEXT_MARGIN, self.ESP_Z_CONTROLS + self.ESP_DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
	# </advc.120c>
