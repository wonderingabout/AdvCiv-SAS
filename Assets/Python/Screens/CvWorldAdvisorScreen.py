## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

from CvPythonExtensions import *
import CvUtil
from SASUtils import *
# <!-- custom: CvScreenEnums holds ADVISOR_TABS, the shared tab registry this screen's tab text and page numbers come from. See KI#1110. (Claude code Opus 5.5) -->
import CvScreenEnums
# <!-- custom: SASGameRecordActions for the TAB_SHOWN row this advisor writes when it shows a tab (SGR221). (Claude code Opus 5.5) -->
import SASGameRecordActions
# <!-- custom: Route shared visual resources through the centralized SASVisualUtils namespace after retiring overlapping helper/cache imports; keep one canonical visual-resource boundary. (ChatGPT-5.6-Sol) -->
import SASVisualUtils as SASVisuals
import SASTextScale
# <!-- custom: Reuse BUG's named widget/hover registration for read-only Changes action help and targets without a native encyclopedia widget. (GPT-6.1-Sol) -->
import WidgetUtil
# <!-- custom: SASSessionTunables holds the settings only Python reads, moved out of GlobalDefines_advciv_sas.xml. (Claude code Opus 5.5) -->
import SASSessionTunables

gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

# <!-- custom: Allocate named help widgets instead of borrowing numeric WIDGET_PYTHON IDs; neither widget executes editor actions. (GPT-6.1-Sol) -->
WIDGET_SAS_CHANGES_ACTION = WidgetUtil.createWidget("WIDGET_SAS_CHANGES_ACTION")
WIDGET_SAS_CHANGES_TARGET = WidgetUtil.createWidget("WIDGET_SAS_CHANGES_TARGET")

class CvWorldAdvisorScreen:
	"World Advisor"

	# <!-- custom: This advisor leaves the scoreboard the space getAdvisorScoreboardSpace gives, so the scoreboard shortens leader names to fit beside it; CvScreensInterface finds open advisors by this marker. (Claude code Opus 5.5) -->
	SAS_LEAVES_SCOREBOARD_SPACE = True

	def __init__(self, screenId):
		# <!-- custom: This advisor's registry name, from its screen ID, and its SASGameRecord screen token, each set once: the registry calls and the TAB_SHOWN rows had typed the name, such as "world", at each call (the user's question, 2026-11-30). See KI#1110. (Claude code Opus 5.5) -->
		self.ADVISOR_KEY = CvScreenEnums.getAdvisorKey(screenId)
		self.SGR_SCREEN = SASGameRecordActions.SCREEN_WORLD_ADVISOR
		# <!-- custom: The footer tabs follow CvScreenEnums.ADVISOR_TABS alone, as the Foreign advisors' and the Victory screen's do: the tab widgets' names and the valid pages come from the registry.
		# They had been WorldAdvisorTabButton plus the page number. See KI#1110. (Claude code Opus 5.5) -->
		self.TAB_WIDGET_PREFIX = CvScreenEnums.getAdvisorTabWidgetPrefix(self.ADVISOR_KEY)
		self.screenId = screenId
		self.SCREEN_NAME = "WorldAdvisorScreen"
		self.WIDGET_ID = "WorldAdvisorWidget"

		self.Z_BACKGROUND = -6.1
		self.Z_CONTROLS = self.Z_BACKGROUND - 0.2
		self.DZ = -0.2
		self.Z_HELP_AREA = self.Z_CONTROLS - 1

		self.W_LEFT_SPACE_FOR_COMMERCE_SLIDERS = SAS_ADVISOR_LEFT_SPACE_FOR_COMMERCE_SLIDERS
		self.H_TOP_SPACE_FOR_TECH_BAR = SAS_ADVISOR_TOP_SPACE_FOR_TECH_BAR
		self.H_BOTTOM_SPACE = SAS_ADVISOR_BOTTOM_SPACE

		self.W_HELP_AREA = 200
		self.PANEL_HEIGHT = 55
		self.X_MARGIN = 45

		# <!-- custom: Layout constants follow the BFC 1 / BFC 2 / Territory / Environment / Changes tab order; the BFC constants remain shared by the first three pages. (ChatGPT-5.6-Sol) -->
		# <!-- custom: Changes is deliberately last: unlike Environment's gameplay snapshot, it is durable setup/editor provenance for review and development. (ChatGPT-5.6-Sol) -->
		self.BFC_TABLE_GAP = 18
		self.BFC_CITY_COL_WIDTH = 170
		self.BFC_ZOOM_COL_WIDTH = 28
		self.BFC_ICON_SIZE = 24
		# <!-- custom: The header icons' offset from the table's top; see addHeaderIconLink. (Claude code Opus 5.5) -->
		self.BFC_HEADER_ICON_Y = 2
		# <!-- custom: Where a header's text starts in its column; see setHeaderTextWithIconLink. (Claude code Opus 5.5) -->
		self.BFC_HEADER_TEXT_X = 6

		self.ENV_INNER_MARGIN = 24
		self.ENV_COLUMN_GAP = 20
		self.ENV_TOP_PANEL_HEIGHT = 100
		self.ENV_Y_SPACING = 30
		self.ENV_TEXT_MARGIN = 15

		# <!-- custom: The tabs' text keys come from CvScreenEnums.ADVISOR_TABS, the shared tab registry, which also gives the page IDs below, by each tab's position. See KI#1110. (Claude code Opus 5.5) -->
		self.PAGE_NAME_LIST = CvScreenEnums.getAdvisorTabTextKeys(self.ADVISOR_KEY)
		self.PAGE_LINK_WIDTH = []
		# <!-- custom: Page numbers are the tabs' positions in CvScreenEnums.ADVISOR_TABS, the shared tab registry, rather than literals that repeated its order. See KI#1110. (Claude code Opus 5.5) -->
		self.iBFC1ID = CvScreenEnums.getAdvisorTabIndex(self.ADVISOR_KEY, "BFC1")
		self.iBFC2ID = CvScreenEnums.getAdvisorTabIndex(self.ADVISOR_KEY, "BFC2")
		self.iTerritoryID = CvScreenEnums.getAdvisorTabIndex(self.ADVISOR_KEY, "TERRITORY")
		self.iEnvironmentID = CvScreenEnums.getAdvisorTabIndex(self.ADVISOR_KEY, "ENVIRONMENT")
		# <!-- custom: Use Changes consistently for this tab's local state, helpers and localization keys; its save-owned history also includes Advanced Start. (GPT-6.1-Sol) -->
		self.iChangesID = CvScreenEnums.getAdvisorTabIndex(self.ADVISOR_KEY, "CHANGES")
		self.iActiveTab = self.iBFC1ID
		self.DEBUG_DROPDOWN_ID = "WorldAdvisorDropdownWidget"
		self.CHANGES_JUMP_COLUMN = -1
		self.CHANGES_TABLE_ID = None
		self.CHANGES_LOG_BUTTON_ID = None
		self.CHANGES_ROW_PLOTS = {}
		self.CHANGES_COMPACT_GROUPS = {}
		# <!-- custom: Resolve the raw-table preference only when the Changes tab is opened after XML initialization; keep imports and unrelated tabs free of this lookup. (GPT-6.1-Sol) -->
		self.bChangesShowIntermediate = None
		# <!-- custom: Match the intermediate-step toggle's positive polarity: 1 shows cancelled rows, while default 0 omits reviewed cancellations from the summary without editing recorded transactions or claiming all gameplay effects were reversed. (GPT-6.1-Sol) -->
		self.bChangesShowCancelled = None
		self.CHANGES_CANCEL_AS_ACTIONS = ("UNIT", "POPULATION", "BUILDING")
		# <!-- custom: Compact only the inherited WorldBuilder scalar controls whose callbacks apply repeated immediate numeric setter mutations while one field is being adjusted.
		# Do not generalize this to map brushes, ownership/diplomacy, destructive edits or Advanced Start: their intermediate actions can carry distinct semantics or state-dependent costs. (ChatGPT-5.6-Sol) -->
		self.CHANGES_COMPACT_SCALAR_ACTIONS = ("SET_EXPERIENCE", "SET_LEVEL", "SET_POPULATION", "SET_CULTURE", "SET_GOLD")
		# <!-- custom: Cache XML presentation by typed family and stable token, not by live unit/city identity; register callbacks on this advisor instance through the existing BUG dispatcher. (GPT-6.1-Sol) -->
		self.CHANGES_INFO_CATALOG = {}
		# <!-- custom: Construct the fixed operation/category-to-art-key catalogs once per advisor instance, not once per history row.
		# Values name existing XML art entries rather than copying paths; InterfaceArt.getPath resolves each key once in its shared lazy cache, so unused resources remain unresolved. (GPT-6.1-Sol) -->
		self.CHANGES_ACTION_ART = {
			"REVEAL_ALL": "WORLDBUILDER_REVEAL_ALL_TILES",
			"REVEAL_ALL_PARTIAL": "WORLDBUILDER_REVEAL_ALL_TILES",
			"UNREVEAL_ALL": "WORLDBUILDER_UNREVEAL_ALL_TILES",
			"UNREVEAL_ALL_PARTIAL": "WORLDBUILDER_UNREVEAL_ALL_TILES",
			"SET_REVEALED": "WORLDBUILDER_REVEAL_TILE_MODE",
			"SET_ALL_PLOT_TYPES": "WORLDBUILDER_CHANGE_ALL_PLOTS",
			"ERASE_PLOT_UNITS": "WORLDBUILDER_ERASE",
			"ERASE_PLOT_CITY": "WORLDBUILDER_ERASE",
			"SET_RIVER_NORTH": "WORLDBUILDER_RIVER_PLACEMENT",
			"SET_RIVER_WEST": "WORLDBUILDER_RIVER_PLACEMENT",
			"SET_TECH": "WORLDBUILDER_NORMAL_UNIT_MODE",
		}
		self.CHANGES_CATEGORY_ART = {
			"MAP": "WORLDBUILDER_NORMAL_MAP_MODE",
			"CITY": "WORLDBUILDER_CITY_EDIT",
			"UNIT": "WORLDBUILDER_UNIT_EDIT",
			"PLAYER": "WORLDBUILDER_NORMAL_UNIT_MODE",
			"TEAM": "WORLDBUILDER_DIPLOMACY_MODE",
			"GAME": "WORLDBUILDER_NORMAL_TAB_MODE",
			"VISIBILITY": "WORLDBUILDER_REVEAL_TILE_MODE",
		}
		# <!-- custom: Advanced Start actions, resolved on first use: the CITY and MAP categories gave City, Culture, Population and Building one icon and Improvement and Route another, and Automate and Begin Game shared a third (the user, 2026-11-21).
		# Each now shows what does that job in the game; Building, Unit, Tech and Visibility keep their category's, which no other action shares. (Claude code Opus 5.5) -->
		self.CHANGES_ADVANCED_START_ART = None
		WidgetUtil.setWidgetHelpFunction(WIDGET_SAS_CHANGES_ACTION, self.getChangesHistoryActionHelp)
		WidgetUtil.setWidgetHelpFunction(WIDGET_SAS_CHANGES_TARGET, self.getChangesHistoryTargetHelp)

		self.iLanguageLoaded = -1
		self.nWidgetCount = 0
		self.iActivePlayer = -1
		self.pActivePlayer = None
		self.iActiveTeam = -1
		self.pActiveTeam = None
		# <!-- custom: cached global warming defines. (Claude code Sonnet 4.6) -->
		self.iGLOBAL_WARMING_RESTORATION_RATE = None
		self.iGLOBAL_WARMING_PROB = None

	def reset(self):
		self.iActivePlayer = getAdvisorValidPerspectivePlayer(self.iActivePlayer, bAllowVassalPerspective=True)
		if self.iActivePlayer == -1:
			return
		self.pActivePlayer = gc.getPlayer(self.iActivePlayer)
		self.iActiveTeam = self.pActivePlayer.getTeam()
		self.pActiveTeam = gc.getTeam(self.iActiveTeam)

	def getMapObserverTeam(self):
		# <!-- custom: Vassal perspective changes the World Advisor's subject, but the active human remains the map observer.
		# Using the vassal team for fog and resource knowledge exposed plots and bonuses the human had not discovered; debug player selection retains its reveal bypass and selected-team resource behavior. See KI#224. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
		if CyGame().isDebugMode():
			return self.iActiveTeam
		return gc.getPlayer(CyGame().getActivePlayer()).getTeam()

	def getScreen(self):
		return CyGInterfaceScreen(self.SCREEN_NAME, self.screenId)

	def updateRuntimeLayout(self, screen):
		self.X_SCREEN, self.Y_SCREEN, self.W_SCREEN, self.H_SCREEN = getAdvisorRuntimeBounds(screen, self.W_LEFT_SPACE_FOR_COMMERCE_SLIDERS, getAdvisorScoreboardSpace(screen.getXResolution(), SASTextScale.getSASUIFontLabel()), self.H_TOP_SPACE_FOR_TECH_BAR, self.H_BOTTOM_SPACE)
		self.X_TITLE, self.X_EXIT, self.Y_EXIT, self.Y_LINK, self.Y_BOTTOM_PANEL = getAdvisorRuntimeAnchors(self.W_SCREEN, self.H_SCREEN)
		self.Y_TITLE = SAS_ADVISOR_TITLE_Y

		self.CONTENT_Y_TOP = self.PANEL_HEIGHT
		self.CONTENT_Y_BOTTOM = self.H_SCREEN - self.PANEL_HEIGHT

		self.BFC_X_TABLE = self.X_MARGIN
		self.BFC_W_TABLE = self.W_SCREEN - 2 * self.X_MARGIN
		self.BFC_Y_PLOT_TABLE = self.CONTENT_Y_TOP + 18
		self.BFC_H_PLOT_TABLE = (self.CONTENT_Y_BOTTOM - self.BFC_Y_PLOT_TABLE - self.BFC_TABLE_GAP - 18) / 2
		self.BFC_Y_TERRAIN_TABLE = self.BFC_Y_PLOT_TABLE + self.BFC_H_PLOT_TABLE + self.BFC_TABLE_GAP
		self.BFC_H_TERRAIN_TABLE = self.CONTENT_Y_BOTTOM - self.BFC_Y_TERRAIN_TABLE - 18

		self.ENV_X_LEFT_PANEL = self.X_MARGIN
		self.ENV_PANE_WIDTH = (self.W_SCREEN - (2 * self.X_MARGIN) - (2 * self.ENV_COLUMN_GAP)) / 3
		self.ENV_X_MIDDLE_PANEL = self.ENV_X_LEFT_PANEL + self.ENV_PANE_WIDTH + self.ENV_COLUMN_GAP
		self.ENV_X_RIGHT_PANEL = self.ENV_X_MIDDLE_PANEL + self.ENV_PANE_WIDTH + self.ENV_COLUMN_GAP
		self.ENV_Y_TOP_PANEL = self.CONTENT_Y_TOP + self.ENV_INNER_MARGIN
		self.ENV_H_TOP_PANEL = self.ENV_TOP_PANEL_HEIGHT
		self.ENV_Y_LOCATION = self.ENV_Y_TOP_PANEL + self.ENV_H_TOP_PANEL + self.ENV_INNER_MARGIN
		self.ENV_PANE_HEIGHT = self.CONTENT_Y_BOTTOM - self.ENV_Y_LOCATION - self.ENV_INNER_MARGIN

	def initText(self):
		if not CyGame().isFinalInitialized():
			return

		aszPageLabels = []
		for szPageName in self.PAGE_NAME_LIST:
			aszPageLabels.append(localText.getText(szPageName, ()).upper())
		szExitLabel = localText.getText("TXT_KEY_PEDIA_SCREEN_EXIT", ()).upper()
		if len(aszPageLabels) > 1:
			self.PAGE_LINK_WIDTH[:] = getAdvisorRuntimeLinkWidths(CyInterface(), aszPageLabels, szExitLabel, self.X_EXIT)
		else:
			self.PAGE_LINK_WIDTH[:] = []
			for szPageLabel in aszPageLabels:
				self.PAGE_LINK_WIDTH.append(CyInterface().determineWidth(szPageLabel) + 30)

		if self.iLanguageLoaded == CyGame().getCurrentLanguage():
			return
		self.iLanguageLoaded = CyGame().getCurrentLanguage()
		# <!-- custom: Descriptions in the lazy XML catalog follow the selected language, while cached art paths remain owned by SASVisualUtils. (GPT-6.1-Sol) -->
		self.CHANGES_INFO_CATALOG.clear()

		self.SCREEN_TITLE = SASTextScale.sasFontTagTitle.bold + localText.getText("TXT_KEY_WORLD_ADVISOR_TITLE", ()).upper() + SASTextScale.SAS_FONT_TAG_CLOSE
		self.EXIT_TEXT = SASTextScale.sasFontTagTitle + localText.getText("TXT_KEY_PEDIA_SCREEN_EXIT", ()).upper() + SASTextScale.SAS_FONT_TAG_CLOSE
		self.iTerrainPeak = getInfoTypeOrFail("TERRAIN_PEAK")
		self.iTerrainHill = getInfoTypeOrFail("TERRAIN_HILL")
		# <!-- custom: For the River header and row link to the Rivers concept page. (Claude code Opus 5.5) -->
		self.iConceptRivers = findInfoTypeNumOrFail(gc.getConceptInfo, gc.getNumConceptInfos, "CONCEPT_RIVERS")
		self.BUTTON_TERRAIN_PEAK = gc.getTerrainInfo(self.iTerrainPeak).getButton()
		self.BUTTON_TERRAIN_HILL = gc.getTerrainInfo(self.iTerrainHill).getButton()
		# <!-- custom: River has no terrain type (it's a plot-edge property), so reuse the WorldBuilder river-placement art.
		# Lake intentionally stays text-only because BTS represents lakes as coast-type water plots and TERRAIN_COAST's icon is already used for Coast, making the Lake column misleading.
		# Coastal Land has no canonical art so it stays text-only like Land/Water/Flat. (Claude code Opus 4.7; summarized GPT-5.5) -->

		# Shared (used across multiple tabs)
		self.TEXT_TOTAL = localText.getText("TXT_KEY_TOTAL", ())
		self.TEXT_CITY = localText.getText("TXT_KEY_WORLD_ADVISOR_CITY", ())
		self.TEXT_BFC = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC_SHORT", ())
		self.TEXT_WATER = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC_WATER", ())
		self.TEXT_PEAK = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC_PEAK", ())
		self.TEXT_HILL = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC_HILL", ())
		self.TEXT_FLAT = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC_FLAT", ())
		self.TEXT_RIVER = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC_RIVER", ())
		self.TEXT_LAKE = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC_LAKE", ())
		self.TEXT_COASTAL = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC_COASTAL", ())

		# BFC 1
		self.TEXT_POP = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC1_POP", ())
		self.TEXT_YEAR = localText.getText("TXT_KEY_WORLD_ADVISOR_BFC1_YEAR", ())
		self.TEXT_TURN = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_TURN", ())

		# Territory
		self.TEXT_TERRITORY_PLOTS = localText.getText("TXT_KEY_WORLD_ADVISOR_TERRITORY_PLOTS", ())
		self.TEXT_TERRITORY_TERRAIN = localText.getText("TXT_KEY_WORLD_ADVISOR_TERRITORY_TERRAIN", ())
		self.TEXT_TERRITORY_FEATURES = localText.getText("TXT_KEY_WORLD_ADVISOR_TERRITORY_FEATURES", ())
		self.TEXT_TERRITORY_BONUSES = localText.getText("TXT_KEY_WORLD_ADVISOR_TERRITORY_BONUSES", ())
		self.TEXT_TERRITORY_IMPROVEMENTS = localText.getText("TXT_KEY_CONCEPT_IMPROVEMENTS", ())
		self.TEXT_TERRITORY_SUBURBS = localText.getText("TXT_KEY_WORLD_ADVISOR_TERRITORY_SUBURBS_ABBR", ())
		self.TEXT_TERRITORY_TOTAL_ABBR = localText.getText("TXT_KEY_WORLD_ADVISOR_TERRITORY_TOTAL_ABBR", ())

		# <!-- custom: Load fixed Changes-tab labels once with the advisor's other localized text. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
		self.TEXT_CHANGES_SOURCE = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_SOURCE", ())
		self.TEXT_CHANGES_ACTOR = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_ACTOR", ())
		self.TEXT_CHANGES_SEQUENCE = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_SEQUENCE", ())
		self.TEXT_CHANGES_ACTION = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_ACTION", ())
		self.TEXT_CHANGES_TARGET = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_TARGET", ())
		self.TEXT_CHANGES_X = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_X", ())
		self.TEXT_CHANGES_Y = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_Y", ())
		# <!-- custom: Keep the numeric column order shared by headers, row projection and LOG export; independent before/after cells preserve actual numeric sorting instead of sorting combined transition strings. (GPT-6.1-Sol) -->
		# <!-- custom: Use cached commerce glyphs to distinguish gold from setup points without widening the compact budget columns; keep numeric cells plain for sorting.
		# Gold/culture target glyphs likewise decorate only known rows. (GPT-6.1-Sol) -->
		self.CHANGES_NUMERIC_LABELS = [localText.getText(szKey, ()) for szKey in ("TXT_KEY_WORLD_ADVISOR_CHANGES_BEFORE", "TXT_KEY_WORLD_ADVISOR_CHANGES_AFTER", "TXT_KEY_WORLD_ADVISOR_CHANGES_POINTS_BEFORE", "TXT_KEY_WORLD_ADVISOR_CHANGES_POINTS_AFTER")]
		self.CHANGES_NUMERIC_LABELS.extend([localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_GOLD_BEFORE", (SASVisuals.Commerce.GOLD_CHAR,)), localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_GOLD_AFTER", (SASVisuals.Commerce.GOLD_CHAR,)), localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_COST", ())])
		self.CHANGES_VALUE_GLYPHS = {"GOLD": SASVisuals.Commerce.GOLD_CHAR, "CULTURE": SASVisuals.Commerce.CULTURE_CHAR}
		self.TEXT_CHANGES_ADVANCED_START = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_ADVANCED_START", ())
		self.TEXT_CHANGES_WORLD_BUILDER = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_WORLD_BUILDER", ())
		self.TEXT_CHANGES_NONE = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_NONE", ())
		self.TEXT_CHANGES_HIDDEN = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_HIDDEN", ())
		self.TEXT_CHANGES_WITHHELD = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_WITHHELD", ())
		self.TEXT_CHANGES_LOG = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_LOG", ())
		self.TEXT_CHANGES_BEGIN_GAME = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_BEGIN_GAME", ())
		# Environment
		self.TEXT_GW_SEVERITY_RATING = localText.getText("TXT_KEY_GW_SEVERITY_RATING", ()).upper()
		self.TEXT_ENV_POLLUTION = localText.getText("TXT_KEY_POLLUTION", ())
		self.TEXT_ENV_TOTAL = localText.getText("TXT_KEY_TOTAL", ())
		self.TEXT_ENV_CHANCES = localText.getText("TXT_KEY_CHANCES", ())
		self.TEXT_ENV_POPULATION = localText.getText("TXT_KEY_DEMO_SCREEN_POPULATION_TEXT", ())
		self.TEXT_ENV_BUILDINGS = localText.getText("TXT_KEY_CONCEPT_BUILDINGS", ())
		self.TEXT_ENV_RESOURCES = localText.getText("TXT_KEY_CONCEPT_RESOURCES", ())
		self.TEXT_ENV_ELECTRICITY = localText.getText("TXT_KEY_TECH_ELECTRICITY", ())
		self.TEXT_ENV_TOTAL_OFFSETS = localText.getText("TXT_KEY_ENVIRONMENT_TOTAL_OFFSETS", ())
		self.TEXT_ENV_TOTAL_IMPACT = localText.getText("TXT_KEY_ENVIRONMENT_TOTAL_IMPACT", ())
		self.TEXT_ENV_LOCAL_THRESHOLD = localText.getText("TXT_KEY_ENVIRONMENT_LOCAL_THRESHOLD", ())
		self.TEXT_ENV_TOTAL_POLLUTION = localText.getText("TXT_KEY_ENVIRONMENT_TOTAL_POLLUTION", ())
		self.TEXT_ENV_THRESHOLD = localText.getText("TXT_KEY_ENVIRONMENT_THRESHOLD", ())
		self.TEXT_ENV_GW_CHANGE_RATE = localText.getText("TXT_KEY_ENVIRONMENT_GW_CHANGE_RATE", ())
		self.TEXT_ENV_RELATIVE_CONTRIBUTION = localText.getText("TXT_KEY_ENVIRONMENT_RELATIVE_CONTRIBUTION", ())
		self.TEXT_ENV_GW_INDEX = localText.getText("TXT_KEY_ENVIRONMENT_GW_INDEX", ())
		self.TEXT_ENV_EXPECTED_EVENTS = localText.getText("TXT_KEY_ENVIRONMENT_EXPECTED_EVENTS", ())
		self.TEXT_ENV_EVENT_TALLY = localText.getText("TXT_KEY_ENVIRONMENT_EVENT_TALLY", ())
		self.TEXT_ENV_LOCAL_ANGER_LEVEL = localText.getText("TXT_KEY_ENVIRONMENT_LOCAL_ANGER_LEVEL", ())
		self.LABEL_ENV_DOMESTIC = SASTextScale.sasFontTagLabel + localText.getText("TXT_KEY_ENVIRONMENT_DOMESTIC", ()).upper() + SASTextScale.SAS_FONT_TAG_CLOSE
		self.LABEL_ENV_GLOBAL = SASTextScale.sasFontTagLabel + localText.getText("TXT_KEY_ENVIRONMENT_GLOBAL", ()).upper() + SASTextScale.SAS_FONT_TAG_CLOSE
		self.LABEL_ENV_EFFECTS = SASTextScale.sasFontTagLabel + localText.getText("TXT_KEY_ENVIRONMENT_EFFECTS", ()).upper() + SASTextScale.SAS_FONT_TAG_CLOSE

	def showScreen(self):
		screen = self.getScreen()
		if screen.isActive():
			return
		self.updateRuntimeLayout(screen)
		self.initText()

		screen.setRenderInterfaceOnly(True)
		screen.showScreen(PopupStates.POPUPSTATE_IMMEDIATE, False)

		self.reset()
		self.deleteAllWidgets()

		screen.addDDSGFC("WorldAdvisorBackground", SASVisuals.InterfaceArt.MAINMENU_SLIDESHOW_LOAD, 0, 0, self.W_SCREEN, self.H_SCREEN, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.addPanel("WorldAdvisorTopPanel", u"", u"", True, False, 0, 0, self.W_SCREEN, self.PANEL_HEIGHT, PanelStyles.PANEL_STYLE_TOPBAR)
		screen.addPanel("WorldAdvisorBottomPanel", u"", u"", True, False, 0, self.H_SCREEN - self.PANEL_HEIGHT, self.W_SCREEN, self.PANEL_HEIGHT, PanelStyles.PANEL_STYLE_BOTTOMBAR)
		screen.showWindowBackground(False)
		screen.setDimensions(self.X_SCREEN, self.Y_SCREEN, self.W_SCREEN, self.H_SCREEN)

		self.szExitButtonName = self.getNextWidgetName()
		screen.setText(self.szExitButtonName, "Background", self.EXIT_TEXT, CvUtil.FONT_RIGHT_JUSTIFY, self.X_EXIT, self.Y_EXIT, self.Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		self.szHeaderWidget = self.getNextWidgetName()
		screen.setLabel(self.szHeaderWidget, "Background", self.SCREEN_TITLE, CvUtil.FONT_CENTER_JUSTIFY, self.X_TITLE, self.Y_TITLE, self.Z_CONTROLS, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		screen.setHelpTextArea(self.W_HELP_AREA, FontTypes.SMALL_FONT, self.X_SCREEN, self.Y_SCREEN, self.Z_HELP_AREA, 1, SASVisuals.InterfaceArt.POPUPS_BACKGROUND_TRANSPARENT, True, True, CvUtil.FONT_LEFT_JUSTIFY, 0)

		addAdvisorDebugDropdown(screen, self.DEBUG_DROPDOWN_ID, self.iActivePlayer, bAllowVassalPerspective=True)

		self.iNumPermanentWidgets = self.nWidgetCount
		if self.iActiveTab < 0 or self.iActiveTab >= len(self.PAGE_NAME_LIST):
			self.iActiveTab = self.iBFC1ID
		# <!-- custom: The tab shown on opening, for SASGameRecord's TAB_SHOWN row (SGR221). (Claude code Opus 5.5) -->
		SASGameRecordActions.logTabShown(self.SGR_SCREEN, self.ADVISOR_KEY, self.iActiveTab)
		self.redrawContents()

	def redrawContents(self):
		screen = self.getScreen()
		self.deleteAllWidgets(self.iNumPermanentWidgets)

		aszTabLabels = []
		aszTabWidgetIDs = []
		for iPage in range(len(self.PAGE_NAME_LIST)):
			aszTabLabels.append(localText.getText(self.PAGE_NAME_LIST[iPage], ()).upper())
			aszTabWidgetIDs.append(CvScreenEnums.getAdvisorTabWidgetIDs(self.ADVISOR_KEY)[iPage])
		drawAdvisorFooterTabs(screen, aszTabWidgetIDs, aszTabLabels, self.PAGE_LINK_WIDTH, self.iActiveTab, self.Y_LINK, 0, SASVisuals.Color.YELLOW, iXStart=self.X_MARGIN)

		if self.iActiveTab == self.iBFC1ID:
			self.drawBFC1Tab()
		elif self.iActiveTab == self.iBFC2ID:
			self.drawBFC2Tab()
		elif self.iActiveTab == self.iTerritoryID:
			self.drawTerritoryTab()
		elif self.iActiveTab == self.iEnvironmentID:
			self.drawEnvironmentTab()
		elif self.iActiveTab == self.iChangesID:
			self.drawChangesTab()

	# BFC 1
	def drawBFC1Tab(self):
		aszTableRows, aiPlotTotals, aaiTerrainTotals, aaiFeatureTotals = self.collectBFC1Data()
		aiTerrainColumns = self.getTerrainColumnsWithoutPlotShapes()
		aiFeatureColumns = range(gc.getNumFeatureInfos())

		self.drawBFC1PlotTable(aszTableRows, aiPlotTotals)
		self.drawBFC1TerrainFeatureTable(aszTableRows, aaiTerrainTotals, aaiFeatureTotals, aiTerrainColumns, aiFeatureColumns)

	def collectBFC1Data(self, bRevealDebug=None):
		# <!-- custom: bRevealDebug is None on the screen, which follows Debug Mode as before; SASPilot passes False under its fog, as Codex found Debug Mode counting plots the team never revealed through 'bfc' and 'territory' (2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		player = gc.getPlayer(self.iActivePlayer)
		bDebug = bRevealDebug
		if bDebug is None:
			bDebug = CyGame().isDebugMode()
		iObserverTeam = self.getMapObserverTeam()
		aszRows = []
		# <!-- custom: Plot count slots: 0=Total 1=Water 2=Peak 3=Hill 4=Flat 5=River 6=Lake 7=Coastal (GPT-5.5) -->
		aiPlotTotals = [0, 0, 0, 0, 0, 0, 0, 0]
		aaiTerrainTotals = []
		aaiFeatureTotals = []

		(pCity, iter) = player.firstCity(False)
		while pCity and not pCity.isNone():
			aiPlotCounts = [0, 0, 0, 0, 0, 0, 0, 0]
			aiTerrainCounts = [0] * gc.getNumTerrainInfos()
			aiFeatureCounts = [0] * gc.getNumFeatureInfos()

			for iPlot in range(gc.getNUM_CITY_PLOTS()):
				pPlot = pCity.getCityIndexPlot(iPlot)
				if pPlot and not pPlot.isNone() and (bDebug or pPlot.isRevealed(iObserverTeam, False)):
					aiPlotCounts[0] += 1
					if pPlot.isWater():
						aiPlotCounts[1] += 1
						if pPlot.isLake():
							aiPlotCounts[6] += 1
					else:
						if pPlot.isPeak():
							aiPlotCounts[2] += 1
						elif pPlot.isHills():
							aiPlotCounts[3] += 1
						else:
							aiPlotCounts[4] += 1
						if pPlot.isCoastalLand():
							aiPlotCounts[7] += 1
					if pPlot.isRiverSide():
						aiPlotCounts[5] += 1

					iTerrain = pPlot.getTerrainType()
					if iTerrain >= 0:
						aiTerrainCounts[iTerrain] += 1
					iFeature = pPlot.getFeatureType()
					if iFeature >= 0:
						aiFeatureCounts[iFeature] += 1

			# <!-- custom: The founding turn joins the row last, so SASPilot's 'bfc', which reads the first six, keeps its order. (Claude code Opus 5.5) -->
			iFoundTurn = pCity.getGameTurnFounded()
			iFoundYear = CyGame().getTurnYear(iFoundTurn)
			aszRows.append([pCity.getName(), pCity.getOwner(), pCity.getID(), pCity.getPopulation(), iFoundYear, aiPlotCounts, aiTerrainCounts, aiFeatureCounts, iFoundTurn])
			for i in range(len(aiPlotTotals)):
				aiPlotTotals[i] += aiPlotCounts[i]
			aaiTerrainTotals.append(aiTerrainCounts)
			aaiFeatureTotals.append(aiFeatureCounts)
			(pCity, iter) = player.nextCity(iter, False)

		return aszRows, aiPlotTotals, aaiTerrainTotals, aaiFeatureTotals

	def drawBFC1PlotTable(self, aszRows, aiPlotTotals):
		screen = self.getScreen()
		szTable = self.getNextWidgetName()
		# <!-- custom: A Turn column before Year, which now reads "1946 AD" in a date cell instead of the signed year (the user, 2026-12-01). (Claude code Opus 5.5) -->
		iNumCols = 13
		screen.addTableControlGFC(szTable, iNumCols, self.BFC_X_TABLE, self.BFC_Y_PLOT_TABLE, self.BFC_W_TABLE, self.BFC_H_PLOT_TABLE, True, True, self.BFC_ICON_SIZE, self.BFC_ICON_SIZE, TableStyles.TABLE_STYLE_STANDARD)
		screen.enableSort(szTable)
		iCityW = self.BFC_CITY_COL_WIDTH
		iDataW = (self.BFC_W_TABLE - self.BFC_ZOOM_COL_WIDTH - iCityW) / (iNumCols - 2)
		screen.setTableColumnHeader(szTable, 0, "", self.BFC_ZOOM_COL_WIDTH)
		screen.setTableColumnHeader(szTable, 1, SASTextScale.sasFontTagLabel + self.TEXT_CITY + SASTextScale.SAS_FONT_TAG_CLOSE, iCityW)
		screen.setTableColumnHeader(szTable, 2, SASTextScale.sasFontTagLabel + self.TEXT_POP + SASTextScale.SAS_FONT_TAG_CLOSE, iDataW)
		screen.setTableColumnHeader(szTable, 3, SASTextScale.sasFontTagLabel + self.TEXT_TURN + SASTextScale.SAS_FONT_TAG_CLOSE, iDataW)
		screen.setTableColumnHeader(szTable, 4, SASTextScale.sasFontTagLabel + self.TEXT_YEAR + SASTextScale.SAS_FONT_TAG_CLOSE, iDataW)
		screen.setTableColumnHeader(szTable, 5, SASTextScale.sasFontTagLabel + self.TEXT_BFC + SASTextScale.SAS_FONT_TAG_CLOSE, iDataW)
		screen.setTableColumnHeader(szTable, 6, SASTextScale.sasFontTagLabel + self.TEXT_WATER + SASTextScale.SAS_FONT_TAG_CLOSE, iDataW)
		# <!-- custom: Plot-type columns have room for icon + text; Peak and Hill buttons are visually similar, so labels avoid ambiguity. (GPT-5.5) -->
		# <!-- custom: Their inline header icons had no hover or link (the user, 2026-11-20), so the header keeps its text and the icon becomes a linked button after it, like addHeaderIconLink's.
		# Headers are left-aligned, so the button sits at the text's measured end; at the column's right edge it read as the next column's icon. (Claude code Opus 5.5) -->
		iDataX = self.BFC_X_TABLE + self.BFC_ZOOM_COL_WIDTH + iCityW
		self.setHeaderTextWithIconLink(screen, szTable, 7, self.TEXT_PEAK, iDataX, iDataW, self.BUTTON_TERRAIN_PEAK, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TERRAIN, self.iTerrainPeak, -1)
		self.setHeaderTextWithIconLink(screen, szTable, 8, self.TEXT_HILL, iDataX, iDataW, self.BUTTON_TERRAIN_HILL, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TERRAIN, self.iTerrainHill, -1)
		screen.setTableColumnHeader(szTable, 9, SASTextScale.sasFontTagLabel + self.TEXT_FLAT + SASTextScale.SAS_FONT_TAG_CLOSE, iDataW)
		self.setHeaderTextWithIconLink(screen, szTable, 10, self.TEXT_RIVER, iDataX, iDataW, SASVisuals.InterfaceArt.WORLDBUILDER_RIVER_PLACEMENT, WidgetTypes.WIDGET_PEDIA_DESCRIPTION, CivilopediaPageTypes.CIVILOPEDIA_PAGE_CONCEPT, self.iConceptRivers)
		screen.setTableColumnHeader(szTable, 11, SASTextScale.sasFontTagLabel + self.TEXT_LAKE + SASTextScale.SAS_FONT_TAG_CLOSE, iDataW)
		screen.setTableColumnHeader(szTable, 12, SASTextScale.sasFontTagLabel + self.TEXT_COASTAL + SASTextScale.SAS_FONT_TAG_CLOSE, iDataW)

		for iRow in range(len(aszRows)):
			self.appendBFC1PlotRow(screen, szTable, iRow, aszRows[iRow][0], aszRows[iRow][1], aszRows[iRow][2], aszRows[iRow][3], aszRows[iRow][8], aszRows[iRow][4], aszRows[iRow][5])
		if len(aszRows) > 0:
			iTotalPopulation = 0
			for rowData in aszRows:
				iTotalPopulation += rowData[3]
			self.appendBFC1PlotRow(screen, szTable, len(aszRows), self.TEXT_TOTAL, -1, -1, iTotalPopulation, -1, 0, aiPlotTotals)

	# <!-- custom: Takes iFoundTurn since 2026-12-01, for the Turn column before Year; -1 leaves it blank, as on the Total row. (Claude code Opus 5.5) -->
	def appendBFC1PlotRow(self, screen, szTable, iRow, szCityName, iOwner, iCityID, iPopulation, iFoundTurn, iFoundYear, aiPlotCounts):
		screen.appendTableRow(szTable)
		if iOwner >= 0:
			screen.setTableText(szTable, 0, iRow, "", SASVisuals.InterfaceArt.INTERFACE_BUTTONS_CITYSELECTION, WidgetTypes.WIDGET_ZOOM_CITY, iOwner, iCityID, CvUtil.FONT_LEFT_JUSTIFY)
			screen.setTableText(szTable, 1, iRow, SASTextScale.sasFontTagLabel + szCityName + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
		else:
			screen.setTableText(szTable, 0, iRow, u"", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
			screen.setTableText(szTable, 1, iRow, SASTextScale.sasFontTagLabel + szCityName + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
		screen.setTableInt(szTable, 2, iRow, SASTextScale.sasFontTagLabel + str(iPopulation) + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)
		if iOwner >= 0:
			SASTextScale.setTableIntLabel(screen, szTable, 3, iRow, iFoundTurn, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)
			SASTextScale.setTableDateLabel(screen, szTable, 4, iRow, getYearText(iFoundYear), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)
		else:
			screen.setTableText(szTable, 3, iRow, u"", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)
			screen.setTableText(szTable, 4, iRow, u"", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)
		for iCol in range(len(aiPlotCounts)):
			screen.setTableInt(szTable, iCol + 5, iRow, SASTextScale.sasFontTagLabel + str(aiPlotCounts[iCol]) + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)

	def drawBFC1TerrainFeatureTable(self, aszRows, aaiTerrainTotals, aaiFeatureTotals, aiTerrainColumns, aiFeatureColumns):
		screen = self.getScreen()
		szTable = self.getNextWidgetName()
		iNumDataCols = len(aiTerrainColumns) + len(aiFeatureColumns)
		iNumCols = 2 + iNumDataCols
		screen.addTableControlGFC(szTable, iNumCols, self.BFC_X_TABLE, self.BFC_Y_TERRAIN_TABLE, self.BFC_W_TABLE, self.BFC_H_TERRAIN_TABLE, True, True, self.BFC_ICON_SIZE, self.BFC_ICON_SIZE, TableStyles.TABLE_STYLE_STANDARD)
		screen.enableSort(szTable)
		iDataW = 0
		if iNumDataCols > 0:
			iDataW = (self.BFC_W_TABLE - self.BFC_ZOOM_COL_WIDTH - self.BFC_CITY_COL_WIDTH) / iNumDataCols
		screen.setTableColumnHeader(szTable, 0, "", self.BFC_ZOOM_COL_WIDTH)
		screen.setTableColumnHeader(szTable, 1, SASTextScale.sasFontTagLabel + self.TEXT_CITY + SASTextScale.SAS_FONT_TAG_CLOSE, self.BFC_CITY_COL_WIDTH)
		iCol = 2
		iDataX = self.BFC_X_TABLE + self.BFC_ZOOM_COL_WIDTH + self.BFC_CITY_COL_WIDTH
		for iTerrain in aiTerrainColumns:
			self.addHeaderIconLink(screen, szTable, iCol, gc.getTerrainInfo(iTerrain).getButton(), iDataX + (iCol - 2) * iDataW, self.BFC_Y_TERRAIN_TABLE, iDataW, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TERRAIN, iTerrain)
			iCol += 1
		for iFeature in aiFeatureColumns:
			self.addHeaderIconLink(screen, szTable, iCol, gc.getFeatureInfo(iFeature).getButton(), iDataX + (iCol - 2) * iDataW, self.BFC_Y_TERRAIN_TABLE, iDataW, WidgetTypes.WIDGET_PEDIA_JUMP_TO_FEATURE, iFeature)
			iCol += 1

		for iRow in range(len(aszRows)):
			self.appendBFC1TerrainFeatureRow(screen, szTable, iRow, aszRows[iRow], aiTerrainColumns, aiFeatureColumns)
		if len(aszRows) > 0:
			aiTerrainTotals = [0] * gc.getNumTerrainInfos()
			aiFeatureTotals = [0] * gc.getNumFeatureInfos()
			for iRow in range(len(aszRows)):
				for iTerrain in range(gc.getNumTerrainInfos()):
					aiTerrainTotals[iTerrain] += aaiTerrainTotals[iRow][iTerrain]
				for iFeature in range(gc.getNumFeatureInfos()):
					aiFeatureTotals[iFeature] += aaiFeatureTotals[iRow][iFeature]
			self.appendBFC1TerrainFeatureRow(screen, szTable, len(aszRows), [self.TEXT_TOTAL, -1, -1, 0, 0, [], aiTerrainTotals, aiFeatureTotals], aiTerrainColumns, aiFeatureColumns)

	def appendBFC1TerrainFeatureRow(self, screen, szTable, iRow, rowData, aiTerrainColumns, aiFeatureColumns):
		screen.appendTableRow(szTable)
		szCityName = rowData[0]
		iOwner = rowData[1]
		iCityID = rowData[2]
		if iOwner >= 0:
			screen.setTableText(szTable, 0, iRow, "", SASVisuals.InterfaceArt.INTERFACE_BUTTONS_CITYSELECTION, WidgetTypes.WIDGET_ZOOM_CITY, iOwner, iCityID, CvUtil.FONT_LEFT_JUSTIFY)
			screen.setTableText(szTable, 1, iRow, SASTextScale.sasFontTagLabel + szCityName + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
		else:
			screen.setTableText(szTable, 0, iRow, u"", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
			screen.setTableText(szTable, 1, iRow, SASTextScale.sasFontTagLabel + szCityName + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
		iCol = 2
		for iTerrain in aiTerrainColumns:
			self.setBFCCountCell(screen, szTable, iCol, iRow, rowData[6][iTerrain])
			iCol += 1
		for iFeature in aiFeatureColumns:
			self.setBFCCountCell(screen, szTable, iCol, iRow, rowData[7][iFeature])
			iCol += 1

	# <!-- custom: Keep the sortable plot heading and put its link after the measured text.
	# Shrink the icon to the remaining column space and leave only the heading if it would be too small to click.
	# The Territory row keeps the same link. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	def setHeaderTextWithIconLink(self, screen, szTable, iCol, szText, iDataX, iDataW, szButton, eWidget, iData1, iData2):
		iX = iDataX + (iCol - 2) * iDataW
		columnRect = (iX, self.BFC_Y_PLOT_TABLE, iDataW, self.BFC_ICON_SIZE)
		SASTextScale.setTableColumnHeaderLabelWithLink(screen, szTable, iCol, szText, columnRect, self.getNextWidgetName(), szButton, (eWidget, iData1, iData2), self.BFC_HEADER_TEXT_X, self.BFC_HEADER_ICON_Y)

	# <!-- custom: Table headers cannot carry actions, so draw the linked icon over its column and leave the rest of the header available for sorting (screenshots Civ4ScreenShot0127, 0128).
	# The Rivers concept uses the second data field. (Claude code Opus 5.5) -->
	# <!-- custom: Leave padding inside the header and keep the click target within the column at narrow widths. (GPT-6.2-Sol) -->
	# <!-- custom: Now through SASTextScale.setTableColumnHeaderIconLink, shared with the Domestic Advisor's specialist headers, which also sets the blank header. (Claude code Opus 5.5) -->
	def addHeaderIconLink(self, screen, szTable, iCol, szButton, iX, iY, iW, eWidget, iData, iData2=-1):
		SASTextScale.setTableColumnHeaderIconLink(screen, szTable, iCol, (iX, iY, iW, self.BFC_ICON_SIZE), self.getNextWidgetName(), szButton, (eWidget, iData, iData2), self.BFC_HEADER_ICON_Y)

	def drawBFC2Tab(self):
		aiBonusColumns = []
		for iBonus in range(gc.getNumBonusInfos()):
			if gc.getBonusInfo(iBonus).getPlacementOrder() >= 0:
				aiBonusColumns.append(iBonus)
		aszRows, aaiBonusCounts, aaiImprovementCounts, aaiRouteCounts = self.collectBFC2Data()
		self.drawBFC2IconTable(aszRows, [(aiBonusColumns, gc.getBonusInfo, aaiBonusCounts, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS)], self.BFC_Y_PLOT_TABLE, self.BFC_H_PLOT_TABLE)
		self.drawBFC2IconTable(aszRows, [(range(gc.getNumImprovementInfos()), gc.getImprovementInfo, aaiImprovementCounts, WidgetTypes.WIDGET_PEDIA_JUMP_TO_IMPROVEMENT), (range(gc.getNumRouteInfos()), gc.getRouteInfo, aaiRouteCounts, WidgetTypes.WIDGET_PEDIA_JUMP_TO_ROUTE)], self.BFC_Y_TERRAIN_TABLE, self.BFC_H_TERRAIN_TABLE)

	def collectBFC2Data(self, bRevealDebug=None):
		# <!-- custom: bRevealDebug is None on the screen, which follows Debug Mode as before; SASPilot passes False under its fog, as Codex found Debug Mode counting plots the team never revealed through 'bfc' and 'territory' (2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		player = gc.getPlayer(self.iActivePlayer)
		bDebug = bRevealDebug
		if bDebug is None:
			bDebug = CyGame().isDebugMode()
		iObserverTeam = self.getMapObserverTeam()
		aszRows = []
		aaiBonusCounts = []
		aaiImprovementCounts = []
		aaiRouteCounts = []
		(pCity, iter) = player.firstCity(False)
		while pCity and not pCity.isNone():
			aiBonusCounts = [0] * gc.getNumBonusInfos()
			aiImprovementCounts = [0] * gc.getNumImprovementInfos()
			aiRouteCounts = [0] * gc.getNumRouteInfos()
			for iPlot in range(gc.getNUM_CITY_PLOTS()):
				pPlot = pCity.getCityIndexPlot(iPlot)
				if pPlot and not pPlot.isNone() and (bDebug or pPlot.isRevealed(iObserverTeam, False)):
					iBonus = pPlot.getBonusType(iObserverTeam)
					if iBonus >= 0:
						aiBonusCounts[iBonus] += 1
					iImprovement = pPlot.getRevealedImprovementType(iObserverTeam, bDebug)
					if iImprovement >= 0:
						aiImprovementCounts[iImprovement] += 1
					iRoute = pPlot.getRevealedRouteType(iObserverTeam, bDebug)
					if iRoute >= 0:
						aiRouteCounts[iRoute] += 1
			aszRows.append([pCity.getName(), pCity.getOwner(), pCity.getID()])
			aaiBonusCounts.append(aiBonusCounts)
			aaiImprovementCounts.append(aiImprovementCounts)
			aaiRouteCounts.append(aiRouteCounts)
			(pCity, iter) = player.nextCity(iter, False)
		return aszRows, aaiBonusCounts, aaiImprovementCounts, aaiRouteCounts

	# <!-- custom: aoGroups is a list of (aiColumns, fnGetInfo, aaiCounts, eWidget) tuples; aaiCounts[iCity][iType] holds the per-city count for that group, and eWidget links its header icons to the Sevopedia.
	# Multi-group support lets one BFC 2 table render two icon families side by side (improvements + routes). (Claude code Opus 4.7) -->
	def drawBFC2IconTable(self, aszRows, aoGroups, iY, iH):
		screen = self.getScreen()
		szTable = self.getNextWidgetName()
		iNumDataCols = 0
		for aiColumns, fnGetInfo, aaiCounts, eWidget in aoGroups:
			iNumDataCols += len(aiColumns)
		iNumCols = 2 + iNumDataCols
		screen.addTableControlGFC(szTable, iNumCols, self.BFC_X_TABLE, iY, self.BFC_W_TABLE, iH, True, True, self.BFC_ICON_SIZE, self.BFC_ICON_SIZE, TableStyles.TABLE_STYLE_STANDARD)
		screen.enableSort(szTable)
		iDataW = 0
		if iNumDataCols > 0:
			iDataW = (self.BFC_W_TABLE - self.BFC_ZOOM_COL_WIDTH - self.BFC_CITY_COL_WIDTH) / iNumDataCols
		screen.setTableColumnHeader(szTable, 0, "", self.BFC_ZOOM_COL_WIDTH)
		screen.setTableColumnHeader(szTable, 1, SASTextScale.sasFontTagLabel + self.TEXT_CITY + SASTextScale.SAS_FONT_TAG_CLOSE, self.BFC_CITY_COL_WIDTH)
		iColIdx = 2
		for aiColumns, fnGetInfo, aaiCounts, eWidget in aoGroups:
			for iType in aiColumns:
				self.addHeaderIconLink(screen, szTable, iColIdx, fnGetInfo(iType).getButton(), self.BFC_X_TABLE + self.BFC_ZOOM_COL_WIDTH + self.BFC_CITY_COL_WIDTH + (iColIdx - 2) * iDataW, iY, iDataW, eWidget, iType)
				iColIdx += 1

		for iRow in range(len(aszRows)):
			self.appendBFC2Row(screen, szTable, iRow, aszRows[iRow], aoGroups, False)
		if len(aszRows) > 0:
			self.appendBFC2Row(screen, szTable, len(aszRows), [self.TEXT_TOTAL, -1, -1], aoGroups, True)

	def appendBFC2Row(self, screen, szTable, iRow, rowData, aoGroups, bIsTotal):
		screen.appendTableRow(szTable)
		szCityName = rowData[0]
		iOwner = rowData[1]
		iCityID = rowData[2]
		if iOwner >= 0:
			screen.setTableText(szTable, 0, iRow, "", SASVisuals.InterfaceArt.INTERFACE_BUTTONS_CITYSELECTION, WidgetTypes.WIDGET_ZOOM_CITY, iOwner, iCityID, CvUtil.FONT_LEFT_JUSTIFY)
			screen.setTableText(szTable, 1, iRow, SASTextScale.sasFontTagLabel + szCityName + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
		else:
			screen.setTableText(szTable, 0, iRow, u"", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
			screen.setTableText(szTable, 1, iRow, SASTextScale.sasFontTagLabel + szCityName + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
		iColIdx = 2
		for aiColumns, fnGetInfo, aaiCounts, eWidget in aoGroups:
			for iType in aiColumns:
				if bIsTotal:
					iCount = 0
					for iCityRow in range(len(aaiCounts)):
						iCount += aaiCounts[iCityRow][iType]
				else:
					iCount = aaiCounts[iRow][iType]
				self.setBFCCountCell(screen, szTable, iColIdx, iRow, iCount)
				iColIdx += 1

	# TERRITORY
	def drawTerritoryTab(self):
		aPlotRows, aTerrainRows, aFeatureRows, aBonusRows, aImprovementRows = self.collectTerritoryData()
		iGap = 14
		iTableW = (self.BFC_W_TABLE - 3 * iGap) / 4
		iY = self.BFC_Y_PLOT_TABLE
		iH = self.CONTENT_Y_BOTTOM - iY - 18
		iHalfH = (iH - iGap) / 2
		iX2 = self.BFC_X_TABLE + iTableW + iGap
		self.drawTerritoryCountTable(aPlotRows, self.TEXT_TERRITORY_PLOTS, self.BFC_X_TABLE, iY, iTableW, iH)
		self.drawTerritoryCountTable(aTerrainRows, self.TEXT_TERRITORY_TERRAIN, iX2, iY, iTableW, iHalfH)
		self.drawTerritoryCountTable(aFeatureRows, self.TEXT_TERRITORY_FEATURES, iX2, iY + iHalfH + iGap, iTableW, iHalfH)
		self.drawTerritoryCountTable(aBonusRows, self.TEXT_TERRITORY_BONUSES, self.BFC_X_TABLE + 2 * (iTableW + iGap), iY, iTableW, iH)
		self.drawTerritoryCountTable(aImprovementRows, self.TEXT_TERRITORY_IMPROVEMENTS, self.BFC_X_TABLE + 3 * (iTableW + iGap), iY, self.BFC_W_TABLE - 3 * (iTableW + iGap), iH)
		self.drawTerritoryLegendLink()

	def drawTerritoryLegendLink(self):
		iX = self.BFC_X_TABLE + self.BFC_W_TABLE - 6
		iY = self.Y_TITLE
		placeAdvisorLegendLink(self, "CONCEPT_SAS_WORLD_ADVISOR_TERRITORY_LEGEND", iX, iY)

	def collectTerritoryData(self):
		(aiPlotCounts, aaiTerrainCounts, aaiFeatureCounts, aaiRouteCounts, aaiBonusCounts, aaiImprovementCounts) = self.collectTerritoryCounts()
		# <!-- custom: The rows' text, buttons and widgets come from initText, so they stay here, apart from the counting above. (Claude code Opus 5.5) -->
		# <!-- custom: The Peak, Hill and River rows took no clicks; they now open their Sevopedia pages, River the Rivers concept, whose page needs the widget's data2, the rows' last value. (Claude code Opus 5.5) -->
		aPlotRows = [
			[self.TEXT_WATER, "", WidgetTypes.WIDGET_GENERAL, -1, aiPlotCounts[1][0], aiPlotCounts[1][1], -1],
			[self.TEXT_PEAK, self.BUTTON_TERRAIN_PEAK, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TERRAIN, self.iTerrainPeak, aiPlotCounts[2][0], aiPlotCounts[2][1], -1],
			[self.TEXT_HILL, self.BUTTON_TERRAIN_HILL, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TERRAIN, self.iTerrainHill, aiPlotCounts[3][0], aiPlotCounts[3][1], -1],
			[self.TEXT_FLAT, "", WidgetTypes.WIDGET_GENERAL, -1, aiPlotCounts[4][0], aiPlotCounts[4][1], -1],
			[self.TEXT_RIVER, SASVisuals.InterfaceArt.WORLDBUILDER_RIVER_PLACEMENT, WidgetTypes.WIDGET_PEDIA_DESCRIPTION, CivilopediaPageTypes.CIVILOPEDIA_PAGE_CONCEPT, aiPlotCounts[5][0], aiPlotCounts[5][1], self.iConceptRivers],
			[self.TEXT_LAKE, "", WidgetTypes.WIDGET_GENERAL, -1, aiPlotCounts[6][0], aiPlotCounts[6][1], -1],
			[self.TEXT_COASTAL, "", WidgetTypes.WIDGET_GENERAL, -1, aiPlotCounts[7][0], aiPlotCounts[7][1], -1],
			[self.TEXT_TOTAL, "", WidgetTypes.WIDGET_GENERAL, -1, aiPlotCounts[0][0], aiPlotCounts[0][1], -1],
			]
		# <!-- custom: Peak and Hill are plot-shape categories, not real terrain here: e.g. a Grassland Hill still has Grassland as getTerrainType().
		# Keep them in Plots, not Terrain. (GPT-5.5) -->
		aTerrainRows = []
		for iTerrain in self.getTerrainColumnsWithoutPlotShapes():
			self.appendTerritoryInfoRow(aTerrainRows, gc.getTerrainInfo(iTerrain), WidgetTypes.WIDGET_PEDIA_JUMP_TO_TERRAIN, iTerrain, aaiTerrainCounts[iTerrain])
		aFeatureRows = []
		for iFeature in range(gc.getNumFeatureInfos()):
			self.appendTerritoryInfoRow(aFeatureRows, gc.getFeatureInfo(iFeature), WidgetTypes.WIDGET_PEDIA_JUMP_TO_FEATURE, iFeature, aaiFeatureCounts[iFeature])
		aBonusRows = []
		for iBonus in range(gc.getNumBonusInfos()):
			if gc.getBonusInfo(iBonus).getPlacementOrder() >= 0:
				self.appendTerritoryInfoRow(aBonusRows, gc.getBonusInfo(iBonus), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS, iBonus, aaiBonusCounts[iBonus])
		aImprovementRows = []
		for iImprovement in range(gc.getNumImprovementInfos()):
			self.appendTerritoryInfoRow(aImprovementRows, gc.getImprovementInfo(iImprovement), WidgetTypes.WIDGET_PEDIA_JUMP_TO_IMPROVEMENT, iImprovement, aaiImprovementCounts[iImprovement])
		# <!-- custom: Route rows were plain text; the native route widget added in the DLL gives them the same hover and Sevopedia click as improvement rows. See KI#113. (GPT-6.1-Sol + Claude code Opus 5.5) -->
		for iRoute in range(gc.getNumRouteInfos()):
			self.appendTerritoryInfoRow(aImprovementRows, gc.getRouteInfo(iRoute), WidgetTypes.WIDGET_PEDIA_JUMP_TO_ROUTE, iRoute, aaiRouteCounts[iRoute])
		return aPlotRows, aTerrainRows, aFeatureRows, aBonusRows, aImprovementRows

	def collectTerritoryCounts(self, bRevealDebug=None):
		# <!-- custom: bRevealDebug is None on the screen, which follows Debug Mode as before; SASPilot passes False under its fog, as Codex found Debug Mode counting plots the team never revealed through 'bfc' and 'territory' (2026-11-28). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		# <!-- custom: Split from collectTerritoryData on 2026-11-28, so SASPilot's 'territory' reads the counts the tab draws on a copy of this screen, as 'timeline' does the Info Screen's: the rows need initText's texts and buttons, which a screen never opened lacks.
		# Each count is [inside our cities' BFC, outside it]; the order of aiPlotCounts is in its comment below. (Claude code Opus 5.5) -->
		aiBFCPlots = self.getTerritoryBFCPlotSet()
		# <!-- custom: Plot count slots: 0=Total 1=Water 2=Peak 3=Hill 4=Flat 5=River 6=Lake 7=Coastal (GPT-5.5) -->
		aiPlotCounts = [[0, 0], [0, 0], [0, 0], [0, 0], [0, 0], [0, 0], [0, 0], [0, 0]]
		aaiTerrainCounts = []
		aaiFeatureCounts = []
		aaiRouteCounts = []
		aaiBonusCounts = []
		aaiImprovementCounts = []
		for i in range(gc.getNumTerrainInfos()):
			aaiTerrainCounts.append([0, 0])
		for i in range(gc.getNumFeatureInfos()):
			aaiFeatureCounts.append([0, 0])
		for i in range(gc.getNumRouteInfos()):
			aaiRouteCounts.append([0, 0])
		for i in range(gc.getNumBonusInfos()):
			aaiBonusCounts.append([0, 0])
		for i in range(gc.getNumImprovementInfos()):
			aaiImprovementCounts.append([0, 0])

		cyMap = CyMap()
		bDebug = bRevealDebug
		if bDebug is None:
			bDebug = CyGame().isDebugMode()
		iObserverTeam = self.getMapObserverTeam()
		for iPlot in range(cyMap.numPlots()):
			pPlot = cyMap.plotByIndex(iPlot)
			# <!-- custom: Territory membership used live ownership even under fog, revealing unseen border changes despite KI#224's observer-relative detail reads.
			# Use the observer's remembered owner; debug mode still receives live ownership through the API's debug flag. See KI#1069. (GPT-5.6-Sol) -->
			if pPlot and not pPlot.isNone() and (bDebug or pPlot.isRevealed(iObserverTeam, False)) and pPlot.getRevealedOwner(iObserverTeam, bDebug) == self.iActivePlayer:
				iBucket = 1
				if iPlot in aiBFCPlots:
					iBucket = 0
				aiPlotCounts[0][iBucket] += 1
				if pPlot.isWater():
					aiPlotCounts[1][iBucket] += 1
					if pPlot.isLake():
						aiPlotCounts[6][iBucket] += 1
				else:
					if pPlot.isPeak():
						aiPlotCounts[2][iBucket] += 1
					elif pPlot.isHills():
						aiPlotCounts[3][iBucket] += 1
					else:
						aiPlotCounts[4][iBucket] += 1
					if pPlot.isCoastalLand():
						aiPlotCounts[7][iBucket] += 1
				if pPlot.isRiverSide():
					aiPlotCounts[5][iBucket] += 1

				iTerrain = pPlot.getTerrainType()
				if iTerrain >= 0:
					aaiTerrainCounts[iTerrain][iBucket] += 1
				iFeature = pPlot.getFeatureType()
				if iFeature >= 0:
					aaiFeatureCounts[iFeature][iBucket] += 1
				iRoute = pPlot.getRevealedRouteType(iObserverTeam, bDebug)
				if iRoute >= 0:
					aaiRouteCounts[iRoute][iBucket] += 1
				iBonus = pPlot.getBonusType(iObserverTeam)
				if iBonus >= 0:
					aaiBonusCounts[iBonus][iBucket] += 1
				iImprovement = pPlot.getRevealedImprovementType(iObserverTeam, bDebug)
				if iImprovement >= 0:
					aaiImprovementCounts[iImprovement][iBucket] += 1

		return (aiPlotCounts, aaiTerrainCounts, aaiFeatureCounts, aaiRouteCounts, aaiBonusCounts, aaiImprovementCounts)

	def getTerrainColumnsWithoutPlotShapes(self):
		aiTerrainColumns = []
		for iTerrain in range(gc.getNumTerrainInfos()):
			if iTerrain != self.iTerrainPeak and iTerrain != self.iTerrainHill:
				aiTerrainColumns.append(iTerrain)
		return aiTerrainColumns

	def getTerritoryBFCPlotSet(self):
		aiBFCPlots = {}
		cyMap = CyMap()
		player = gc.getPlayer(self.iActivePlayer)
		(pCity, iter) = player.firstCity(False)
		while pCity and not pCity.isNone():
			for iPlot in range(gc.getNUM_CITY_PLOTS()):
				pPlot = pCity.getCityIndexPlot(iPlot)
				if pPlot and not pPlot.isNone():
					aiBFCPlots[cyMap.plotNum(pPlot.getX(), pPlot.getY())] = True
			(pCity, iter) = player.nextCity(iter, False)
		return aiBFCPlots

	def appendTerritoryInfoRow(self, aRows, info, eWidget, iData, aiCounts):
		# <!-- custom: Keep zero-count rows in Territory so each table doubles as a stable checklist of map types known to the mod; players can still sort by BFC/Sub/Tot to put present assets first. (GPT-5.5) -->
		aRows.append([info.getDescription(), info.getButton(), eWidget, iData, aiCounts[0], aiCounts[1], -1])

	def drawTerritoryCountTable(self, aRows, szTitle, iX, iY, iW, iH):
		screen = self.getScreen()
		szTable = self.getNextWidgetName()
		screen.addTableControlGFC(szTable, 4, iX, iY, iW, iH, True, True, self.BFC_ICON_SIZE, self.BFC_ICON_SIZE, TableStyles.TABLE_STYLE_STANDARD)
		screen.enableSort(szTable)
		iCountW = 60
		iNameW = iW - 3 * iCountW
		screen.setTableColumnHeader(szTable, 0, SASTextScale.sasFontTagLabel + szTitle + SASTextScale.SAS_FONT_TAG_CLOSE, iNameW)
		screen.setTableColumnHeader(szTable, 1, SASTextScale.sasFontTagLabel + self.TEXT_BFC + SASTextScale.SAS_FONT_TAG_CLOSE, iCountW)
		screen.setTableColumnHeader(szTable, 2, SASTextScale.sasFontTagLabel + self.TEXT_TERRITORY_SUBURBS + SASTextScale.SAS_FONT_TAG_CLOSE, iCountW)
		screen.setTableColumnHeader(szTable, 3, SASTextScale.sasFontTagLabel + self.TEXT_TERRITORY_TOTAL_ABBR + SASTextScale.SAS_FONT_TAG_CLOSE, iCountW)
		for iRow in range(len(aRows)):
			screen.appendTableRow(szTable)
			row = aRows[iRow]
			screen.setTableText(szTable, 0, iRow, SASTextScale.sasFontTagLabel + row[0] + SASTextScale.SAS_FONT_TAG_CLOSE, row[1], row[2], row[3], row[6], CvUtil.FONT_LEFT_JUSTIFY)
			self.setBFCCountCell(screen, szTable, 1, iRow, row[4])
			self.setBFCCountCell(screen, szTable, 2, iRow, row[5])
			self.setBFCCountCell(screen, szTable, 3, iRow, row[4] + row[5])
		bHasTotal = False
		for row in aRows:
			if row[0] == self.TEXT_TOTAL:
				bHasTotal = True
				break
		if len(aRows) > 0 and not bHasTotal:
			iTotalBFC = 0
			iTotalSub = 0
			for row in aRows:
				iTotalBFC += row[4]
				iTotalSub += row[5]
			iTotalRow = len(aRows)
			screen.appendTableRow(szTable)
			screen.setTableText(szTable, 0, iTotalRow, SASTextScale.sasFontTagLabel + self.TEXT_TOTAL + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
			self.setBFCCountCell(screen, szTable, 1, iTotalRow, iTotalBFC)
			self.setBFCCountCell(screen, szTable, 2, iTotalRow, iTotalSub)
			self.setBFCCountCell(screen, szTable, 3, iTotalRow, iTotalBFC + iTotalSub)

	def setBFCCountCell(self, screen, szTable, iCol, iRow, iCount):
		if iCount == 0:
			screen.setTableText(szTable, iCol, iRow, u"", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)
		else:
			screen.setTableInt(szTable, iCol, iRow, SASTextScale.sasFontTagLabel + str(iCount) + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)

	# <!-- custom: The Changes tab reads the ordered save-owned setup/editor actions rather than reconstructing them from current game state or requiring old log files.
	# The persistent save is complete; this presentation applies observer/perspective filtering so ordinary play cannot use historical coordinates or object/value details as a fog-of-war side channel.
	# Debug mode intentionally exposes the full record. (ChatGPT-5.6-Sol) -->
	def drawChangesTab(self):
		screen = self.getScreen()
		game = CyGame()
		self.CHANGES_ROW_PLOTS = {}
		self.CHANGES_COMPACT_GROUPS = {}
		self.CHANGES_JUMP_COLUMN = -1
		self.CHANGES_TABLE_ID = None
		self.CHANGES_LOG_BUTTON_ID = None
		# <!-- custom: Reuse the advisor legend link even when the loaded save has no entries, so the tab explains its scope, columns and visibility rules before any edits are made. (GPT-6.1-Sol) -->
		placeAdvisorLegendLink(self, "CONCEPT_SAS_WORLD_ADVISOR_CHANGES_LEGEND", self.W_SCREEN - 12, self.Y_TITLE)
		iEntries = game.getNumSASWorldChangesHistoryEntries()
		if iEntries <= 0:
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_CHANGES_NONE + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_CENTER_JUSTIFY, self.W_SCREEN / 2, self.CONTENT_Y_TOP + 70, self.Z_CONTROLS, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
			return

		self.CHANGES_LOG_BUTTON_ID = self.getNextWidgetName()
		screen.setButtonGFC(self.CHANGES_LOG_BUTTON_ID, SASTextScale.sasFontTagLabel + self.TEXT_CHANGES_LOG.upper() + SASTextScale.SAS_FONT_TAG_CLOSE, "", self.X_EXIT - 110, self.Y_TITLE + 2, 64, 28, WidgetTypes.WIDGET_GENERAL, -1, -1, ButtonStyles.BUTTON_STYLE_STANDARD)
		self.CHANGES_TABLE_ID = self.getNextWidgetName()
		# <!-- custom: Use the same maximized table bounds as Military Battles and Domestic Overview instead of the wider margins used by multi-panel Geography/Environment pages.
		# Reusing the shared helper recovers side/top/bottom space while respecting its table-header adjustment and footer overlap allowance; spend the recovered width on Action, Target and Plot rather than empty borders. (GPT-6.1-Sol) -->
		_, (iX, iY, iW, iH) = getAdvisorMaximizedPanelLayout(self.W_SCREEN, self.Y_BOTTOM_PANEL)
		aszHeaders = [self.TEXT_CHANGES_SEQUENCE, self.TEXT_TURN, self.TEXT_YEAR, self.TEXT_CHANGES_SOURCE, u"", u"", self.TEXT_CHANGES_ACTOR, self.TEXT_CHANGES_ACTION, self.TEXT_CHANGES_TARGET] + self.CHANGES_NUMERIC_LABELS + [self.TEXT_CHANGES_X, self.TEXT_CHANGES_Y, u""]
		iNumCols = len(aszHeaders)
		self.CHANGES_JUMP_COLUMN = iNumCols - 1
		screen.addTableControlGFC(self.CHANGES_TABLE_ID, iNumCols, iX, iY, iW, iH, True, True, 24, 24, TableStyles.TABLE_STYLE_STANDARD)
		screen.enableSort(self.CHANGES_TABLE_ID)
		# <!-- custom: Keep civilization, leader and player ID in separate sortable columns; repeated leaders in mod-mods or unusual settings must not force leader grouping to sort by player ID.
		# Keep X/Y beside their far-right jump button; the maximized bounds allow wider action/target text and restore coordinate width for scaled text.
		# Cost remains the flexible column, reserving 18 pixels for the scrollbar. (GPT-6.1-Sol) -->
		# <!-- custom: The number columns were fixed widths (56 for "#", 78 for points and gold), so at font 4 a 4-digit "#" showed as "15...", and Cost took the leftover with a 70 px floor that a narrow window could push past the table.
		# Number columns now come from the shared getAdvisorNumberColW rule (5 digits for "#", points, gold and Cost, 4 for Turn, 3 for X/Y), and Action and Target, the text columns, share what is left in their former 210:230 ratio (the user, 2026-11-19).
		# An Industrial Advanced Start on SAS24 already wrote 1126 rows before turn 251, and its 6900 points filled 4 digits, so "#", points and gold get a fifth. (Claude code Opus 5.5) -->
		iSeqW = getAdvisorNumberColW(5)
		iTurnW = getAdvisorNumberColW(4)
		iValueW = getAdvisorNumberColW(5)
		iAxisW = getAdvisorNumberColW(3)
		iScrollbarGutterW = 18
		iTextColMinW = 120
		# <!-- custom: The player column was 36, which cut player 23 to its first digit at font 4; 3 characters leave room for SAS48 IDs and the header. (Claude code Opus 5.5) -->
		aiLeftWidths = [iSeqW, iTurnW, 88, 37, 28, 28, getAdvisorNumberColW(3)]
		aiRightWidths = [96, 96] + [iValueW] * (len(self.CHANGES_NUMERIC_LABELS) - 2) + [iAxisW, iAxisW, 28]
		iTextW = iW - sum(aiLeftWidths) - sum(aiRightWidths) - iScrollbarGutterW
		iActionW = max(iTextColMinW, iTextW * 210 / 440)
		iTargetW = max(iTextColMinW, iTextW - iActionW)
		aiWidths = aiLeftWidths + [iActionW, iTargetW] + aiRightWidths
		for iCol in range(iNumCols):
			screen.setTableColumnHeader(self.CHANGES_TABLE_ID, iCol, SASTextScale.sasFontTagLabel + aszHeaders[iCol] + SASTextScale.SAS_FONT_TAG_CLOSE, aiWidths[iCol])

		# <!-- custom: Default newest-first for review.
		# The save and SGR retain every applied event, but a reviewed set of immediate WorldBuilder scalar controls may collapse contiguous old->new chains into one display row.
		# Manual editor steps are usually modest in number and may explain a later bug; retaining them avoids making data collection depend on the current summary rules.
		# Repeated spinner rows are chiefly an advisor-readability issue here, not a reason to discard applied-event evidence. (GPT-6.1-Sol)
		# The displayed # is the last raw entry in that run; the action carries the applied-step count, while LOG remains the raw-event escape hatch. (ChatGPT-5.6-Sol) -->
		aGroups = self.getChangesHistoryDisplayGroups()
		# <!-- custom: A filtered summary may have no rows even though the save contains events; distinguish an empty view from missing history and keep LOG available. (GPT-6.1-Sol) -->
		if not aGroups:
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_SUMMARY_EMPTY", ()) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_CENTER_JUSTIFY, self.W_SCREEN / 2, self.CONTENT_Y_TOP + 90, self.Z_CONTROLS, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		# <!-- custom: Hidden only while its rows are added, then shown again, as for the Military Advisor's Battles table. See KI#129.2. (Claude code Opus 5.5) -->
		if aGroups:
			screen.hide(self.CHANGES_TABLE_ID)
		for iFirstEntry, iEntry, iAppliedSteps, tRow in reversed(aGroups):
			if iAppliedSteps > 1:
				self.CHANGES_COMPACT_GROUPS[iEntry] = (iFirstEntry, iAppliedSteps)
			iSequence, iTurn, iYear, szSource, szActor, szAction, szTarget, szLocation, tNumericValues, iXPlot, iYPlot, iKnownActor, bObjectKnown = tRow
			iRow = screen.appendTableRow(self.CHANGES_TABLE_ID)
			if iXPlot >= 0 and iYPlot >= 0:
				self.CHANGES_ROW_PLOTS[iRow] = (iXPlot, iYPlot)
				screen.setTableText(self.CHANGES_TABLE_ID, iNumCols - 1, iRow, getAdvisorIconSortKey(1, iRow), SASVisuals.InterfaceArt.INTERFACE_MINIMAP_PING, getAdvisorLocationWidget(), iXPlot, iYPlot, CvUtil.FONT_CENTER_JUSTIFY)
			else:
				screen.setTableText(self.CHANGES_TABLE_ID, iNumCols - 1, iRow, u"", "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)
			# <!-- custom: Use the shared label-font table helpers for every text/numeric row, as in Battles; raw table calls ignored SAS text upscaling even though the headers were scaled.
			# Numeric helpers preserve numeric sorting. (GPT-6.1-Sol) -->
			SASTextScale.setTableIntLabel(screen, self.CHANGES_TABLE_ID, 0, iRow, unicode(iSequence), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
			SASTextScale.setTableIntLabel(screen, self.CHANGES_TABLE_ID, 1, iRow, unicode(iTurn), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
			SASTextScale.setTableIntLabel(screen, self.CHANGES_TABLE_ID, 2, iRow, unicode(iYear), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
			# <!-- custom: Resolve action art and target widgets only after the same explicit visibility decision used for text; hidden rows must not leak a target through its icon or pedia ID. (GPT-6.1-Sol) -->
			szActionButton = ""
			szTargetButton = ""
			eActionWidget = WidgetTypes.WIDGET_GENERAL
			eTargetWidget = WidgetTypes.WIDGET_GENERAL
			iTargetData = -1
			iTargetData2 = -1
			if bObjectKnown:
				szActionButton = self.getChangesHistoryActionButton(iEntry)
				eActionWidget = WIDGET_SAS_CHANGES_ACTION
				szTargetButton, eTargetWidget, iTargetData, iTargetData2 = self.getChangesHistoryTargetWidget(iEntry)
			SASTextScale.setTableTextLabel(screen, self.CHANGES_TABLE_ID, 3, iRow, szSource, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
			# <!-- custom: Player identity art is resolved only for a permitted actor; the history keeps its player ID, while these native leader/civ widgets describe that slot's current XML identity. (GPT-6.1-Sol) -->
			szLeaderButton = ""
			szCivButton = ""
			eLeaderWidget = WidgetTypes.WIDGET_GENERAL
			eCivWidget = WidgetTypes.WIDGET_GENERAL
			iLeader = -1
			iCiv = -1
			if iKnownActor >= 0:
				kActor = gc.getPlayer(iKnownActor)
				iLeader = kActor.getLeaderType()
				iCiv = kActor.getCivilizationType()
				szLeaderType = gc.getLeaderHeadInfo(iLeader).getType()
				szLeaderButton = self.getChangesHistoryInfoPresentation("LEADER", szLeaderType)[1]
				szCivButton = SASVisuals.CivilizationArt.button(iCiv)
				eLeaderWidget = WidgetTypes.WIDGET_PEDIA_JUMP_TO_LEADER
				eCivWidget = WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV
			# <!-- custom: Use separate Battles-style icon-sort keys for civilization and leader XML IDs, then a plain numeric player-ID cell.
			# Hidden actors retain redacted text and no identity payload. (GPT-6.1-Sol) -->
			SASTextScale.setTableTextLabel(screen, self.CHANGES_TABLE_ID, 4, iRow, getAdvisorIconSortKey(iCiv + 1, iRow), szCivButton, eCivWidget, iCiv, 1, CvUtil.FONT_CENTER_JUSTIFY)
			SASTextScale.setTableTextLabel(screen, self.CHANGES_TABLE_ID, 5, iRow, getAdvisorIconSortKey(iLeader + 1, iRow), szLeaderButton, eLeaderWidget, iLeader, iCiv, CvUtil.FONT_CENTER_JUSTIFY)
			if iKnownActor >= 0:
				SASTextScale.setTableIntLabel(screen, self.CHANGES_TABLE_ID, 6, iRow, unicode(iKnownActor), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
			else:
				SASTextScale.setTableTextLabel(screen, self.CHANGES_TABLE_ID, 6, iRow, szActor, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
			SASTextScale.setTableTextLabel(screen, self.CHANGES_TABLE_ID, 7, iRow, szAction, szActionButton, eActionWidget, iEntry, -1, CvUtil.FONT_LEFT_JUSTIFY)
			SASTextScale.setTableTextLabel(screen, self.CHANGES_TABLE_ID, 8, iRow, szTarget, szTargetButton, eTargetWidget, iTargetData, iTargetData2, CvUtil.FONT_LEFT_JUSTIFY)
			# <!-- custom: Separate numeric axes let users sort east/west and north/south independently; a combined x,y string sorts lexically and spends width on a comma.
			# Only the already-filtered safe coordinates become numeric cells; hidden/absent locations retain their text markers. (GPT-6.1-Sol) -->
			if iXPlot >= 0 and iYPlot >= 0:
				SASTextScale.setTableIntLabel(screen, self.CHANGES_TABLE_ID, iNumCols - 3, iRow, unicode(iXPlot), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
				SASTextScale.setTableIntLabel(screen, self.CHANGES_TABLE_ID, iNumCols - 2, iRow, unicode(iYPlot), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
			else:
				SASTextScale.setTableTextLabel(screen, self.CHANGES_TABLE_ID, iNumCols - 3, iRow, szLocation, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
				SASTextScale.setTableTextLabel(screen, self.CHANGES_TABLE_ID, iNumCols - 2, iRow, szLocation, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
			iNumericCol = iNumCols - len(self.CHANGES_NUMERIC_LABELS) - 3
			for iOffset, value in enumerate(tNumericValues):
				if isinstance(value, (int, long)):
					SASTextScale.setTableIntLabel(screen, self.CHANGES_TABLE_ID, iNumericCol + iOffset, iRow, unicode(value), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
				else:
					if value is None:
						value = u"-"
					SASTextScale.setTableTextLabel(screen, self.CHANGES_TABLE_ID, iNumericCol + iOffset, iRow, value, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_RIGHT_JUSTIFY)
		if aGroups:
			screen.show(self.CHANGES_TABLE_ID)

	def getChangesHistoryCompactKey(self, iEntry):
		game = CyGame()
		if game.getSASWorldChangesHistorySourceName(iEntry) != "WORLD_BUILDER":
			return None
		szAction = game.getSASWorldChangesHistoryAction(iEntry)
		if szAction not in self.CHANGES_COMPACT_SCALAR_ACTIONS:
			return None
		if game.getSASWorldChangesHistoryOperation(iEntry) != "EDIT" or game.getSASWorldChangesHistoryContentWithheld(iEntry):
			return None
		if not game.getSASWorldChangesHistoryOldValueValid(iEntry) or not game.getSASWorldChangesHistoryNewValueValid(iEntry):
			return None
		return self.getChangesHistoryObjectKey(iEntry)

	def getChangesHistoryObjectKey(self, iEntry):
		game = CyGame()
		# <!-- custom: Include the full saved identity/context that can distinguish two otherwise equal-looking scalar setters.
		# Version/turn changes are explicit breaks; an unchanged-context reload/close is not separately persisted and therefore is not a proven interaction boundary. (ChatGPT-5.6-Sol) -->
		return (
			game.getSASWorldChangesHistoryVersionIndex(iEntry),
			game.getSASWorldChangesHistoryTurn(iEntry),
			game.getSASWorldChangesHistoryElapsedTurn(iEntry),
			game.getSASWorldChangesHistoryCategoryName(iEntry),
			game.getSASWorldChangesHistoryActor(iEntry),
			game.getSASWorldChangesHistoryActorTeam(iEntry),
			game.getSASWorldChangesHistoryTargetPlayer(iEntry),
			game.getSASWorldChangesHistoryTargetTeam(iEntry),
			game.getSASWorldChangesHistoryX(iEntry),
			game.getSASWorldChangesHistoryY(iEntry),
			game.getSASWorldChangesHistoryCityId(iEntry),
			game.getSASWorldChangesHistoryObjectId(iEntry),
			game.getSASWorldChangesHistoryRequestedDataId(iEntry),
			game.getSASWorldChangesHistoryResolvedDataId(iEntry),
			game.getSASWorldChangesHistoryAction(iEntry),
			game.getSASWorldChangesHistoryTargetKind(iEntry),
			game.getSASWorldChangesHistoryTarget(iEntry),
		)

	def canCompactChangesHistoryEntries(self, iPreviousEntry, iEntry):
		if iEntry != iPreviousEntry + 1:
			return False
		if self.getChangesHistoryCompactKey(iPreviousEntry) != self.getChangesHistoryCompactKey(iEntry):
			return False
		game = CyGame()
		return game.getSASWorldChangesHistoryNewValue(iPreviousEntry) == game.getSASWorldChangesHistoryOldValue(iEntry)

	def getChangesHistoryDisplayGroups(self):
		# <!-- custom: Raw display is an opt-in alternative to compact spinner runs; cache the UI-only setting on first use, with no change to saved events, SGR or LOG output. (GPT-6.1-Sol) -->
		if self.bChangesShowIntermediate is None:
			self.bChangesShowIntermediate = (SASSessionTunables.SAS_WORLD_CHANGES_SHOW_INTERMEDIATE_ON > 0)
		game = CyGame()
		aGroups = []
		iOpenGroup = -1
		for iEntry in range(game.getNumSASWorldChangesHistoryEntries()):
			tRow = self.getChangesHistoryPerspectiveRow(iEntry)
			if tRow is None:
				iOpenGroup = -1
				continue
			# <!-- custom: Skip all grouping identity/chain queries in raw mode, while retaining the same observer-filtered row projection. (GPT-6.1-Sol) -->
			if self.bChangesShowIntermediate:
				aGroups.append((iEntry, iEntry, 1, tRow))
				continue
			if iOpenGroup >= 0 and tRow[-1]:
				iFirstEntry, iLastEntry, iAppliedSteps, _ = aGroups[iOpenGroup]
				if self.canCompactChangesHistoryEntries(iLastEntry, iEntry):
					iAppliedSteps += 1
					aGroups[iOpenGroup] = (iFirstEntry, iEntry, iAppliedSteps, self.getChangesHistoryPerspectiveRow(iEntry, iFirstEntry, iAppliedSteps))
					continue
			iOpenGroup = -1
			aGroups.append((iEntry, iEntry, 1, tRow))
			# <!-- custom: Do not let raw hidden target/action fields influence visible row-count grouping; only fully permitted rows enter a compact run. (ChatGPT-5.6-Sol) -->
			if tRow[-1] and self.getChangesHistoryCompactKey(iEntry) is not None:
				iOpenGroup = len(aGroups) - 1
		# <!-- custom: Showing intermediate steps is the inspection override: it skips cancellation filtering too, so every permitted event remains visible. (GPT-6.1-Sol) -->
		if not self.bChangesShowIntermediate:
			if self.bChangesShowCancelled is None:
				self.bChangesShowCancelled = (SASSessionTunables.SAS_WORLD_CHANGES_SHOW_CANCELLED_ON > 0)
			if not self.bChangesShowCancelled:
				return self.filterChangesHistoryCancellations(aGroups)
		return aGroups

	# <!-- custom: Only reviewed additive Advanced Start counts participate in refund matching.
	# Unit IDs distinguish deleting the just-bought unit from deleting another unit of the same type; city IDs distinguish population/building counts.
	# Culture thresholds, city deletion, technology/reveal effects and map replacements lack a proven inverse in these saved fields. (GPT-6.1-Sol) -->
	def getChangesHistoryRefundKey(self, iEntry):
		game = CyGame()
		if game.getSASWorldChangesHistorySourceName(iEntry) != "ADVANCED_START":
			return None
		szAction = game.getSASWorldChangesHistoryAction(iEntry)
		if szAction not in self.CHANGES_CANCEL_AS_ACTIONS or game.getSASWorldChangesHistoryContentWithheld(iEntry):
			return None
		if szAction == "UNIT":
			if game.getSASWorldChangesHistoryObjectId(iEntry) < 0:
				return None
		elif game.getSASWorldChangesHistoryCityId(iEntry) < 0:
			return None
		return self.getChangesHistoryObjectKey(iEntry)

	def canHideChangesHistoryRefund(self, iAdd, iRemove):
		game = CyGame()
		if game.getSASWorldChangesHistoryOperation(iAdd) != "ADD" or game.getSASWorldChangesHistoryOperation(iRemove) != "REMOVE":
			return False
		tKey = self.getChangesHistoryRefundKey(iAdd)
		if tKey is None or tKey != self.getChangesHistoryRefundKey(iRemove):
			return False
		iCost = game.getSASWorldChangesHistoryQuotedCost(iAdd)
		if iCost < 0 or iCost != game.getSASWorldChangesHistoryQuotedCost(iRemove):
			return False
		iBefore = game.getSASWorldChangesHistoryPointsBefore(iAdd)
		iAfter = game.getSASWorldChangesHistoryPointsAfter(iAdd)
		if iBefore < 0 or iAfter < 0 or iBefore - iAfter != iCost:
			return False
		if game.getSASWorldChangesHistoryPointsBefore(iRemove) != iAfter or game.getSASWorldChangesHistoryPointsAfter(iRemove) != iBefore:
			return False
		iGold = game.getSASWorldChangesHistoryGoldBefore(iAdd)
		return game.getSASWorldChangesHistoryGoldAfter(iAdd) == iGold and game.getSASWorldChangesHistoryGoldBefore(iRemove) == iGold and game.getSASWorldChangesHistoryGoldAfter(iRemove) == iGold

	# <!-- custom: This is a summary of recorded scalar/count and budget effects, not a claim that every gameplay side effect disappeared.
	# In particular unit creation can reveal plots, while population/buildings can affect other city state; the save, SGR and raw LOG remain the audit evidence.
	# Use a stack so inner buy/refund pairs can expose an outer pair, but never cross hidden/omitted rows, WB mutations or unsupported actions. (GPT-6.1-Sol) -->
	def filterChangesHistoryCancellations(self, aGroups):
		game = CyGame()
		aShown = []
		iBarrier = 0
		iPreviousRaw = -1
		for tGroup in aGroups:
			iFirst, iLast, iSteps, tRow = tGroup
			if iFirst != iPreviousRaw + 1:
				iBarrier = len(aShown)
			iPreviousRaw = iLast
			if not tRow[-1]:
				aShown.append(tGroup)
				iBarrier = len(aShown)
				continue
			if game.getSASWorldChangesHistorySourceName(iLast) == "WORLD_BUILDER":
				tKey = self.getChangesHistoryCompactKey(iLast)
				if iSteps <= 1 or tKey is None or game.getSASWorldChangesHistoryOldValue(iFirst) != game.getSASWorldChangesHistoryNewValue(iLast):
					aShown.append(tGroup)
				# <!-- custom: Even a hidden net-zero WB run is an applied-action barrier; do not cancel Advanced Start transactions across its possible side effects. (GPT-6.1-Sol) -->
				iBarrier = len(aShown)
				continue
			if iSteps == 1 and len(aShown) > iBarrier:
				_, iPrevLast, iPrevSteps, _ = aShown[-1]
				if iPrevSteps == 1 and self.canHideChangesHistoryRefund(iPrevLast, iLast):
					aShown.pop()
					continue
			aShown.append(tGroup)
			if iSteps != 1 or game.getSASWorldChangesHistoryOperation(iLast) != "ADD" or self.getChangesHistoryRefundKey(iLast) is None:
				iBarrier = len(aShown)
		return aShown

	# <!-- custom: Optional first-entry/step arguments project a compact run using its initial Before and latest After; default arguments preserve the raw single-event projection used by LOG and visibility checks. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	def getChangesHistoryPerspectiveRow(self, iEntry, iFirstEntry = None, iAppliedSteps = 1):
		game = CyGame()
		bDebug = game.isDebugMode()
		iObserverPlayer = game.getActivePlayer()
		if iObserverPlayer < 0 or iObserverPlayer >= gc.getMAX_PLAYERS():
			return None
		iObserverTeam = gc.getPlayer(iObserverPlayer).getTeam()
		iActor = game.getSASWorldChangesHistoryActor(iEntry)
		iTargetPlayer = game.getSASWorldChangesHistoryTargetPlayer(iEntry)
		iTargetTeam = game.getSASWorldChangesHistoryTargetTeam(iEntry)
		szCategoryToken = game.getSASWorldChangesHistoryCategoryName(iEntry)
		szSourceToken = game.getSASWorldChangesHistorySourceName(iEntry)
		iX = game.getSASWorldChangesHistoryX(iEntry)
		iY = game.getSASWorldChangesHistoryY(iEntry)
		bHasPlot = (0 <= iX < CyMap().getGridWidth() and 0 <= iY < CyMap().getGridHeight())
		bActorOwn = (iActor == iObserverPlayer)
		bTargetOwn = (iTargetPlayer == iObserverPlayer or iTargetTeam == iObserverTeam)
		bPlotRevealed = False
		bPlotVisible = False
		if bHasPlot:
			pPlot = CyMap().plot(iX, iY)
			bPlotRevealed = pPlot.isRevealed(iObserverTeam, False)
			bPlotVisible = pPlot.isVisible(iObserverTeam, False)

		# <!-- custom: Advanced Start is pre-game setup: ordinary play sees only the active player's own history, never AI setup merely because its old plot later became visible. (ChatGPT-5.6-Sol) -->
		if not bDebug and szSourceToken == "ADVANCED_START" and not bActorOwn and not bTargetOwn:
			return None
		if not bDebug and not bActorOwn and not bTargetOwn and not (bHasPlot and bPlotRevealed):
			return None
		# <!-- custom: City/unit actions can reveal hidden occupants; without debug/local-editor authorship, require current visibility before showing the row at all. (ChatGPT-5.6-Sol) -->
		if not bDebug and not bActorOwn and bHasPlot and szCategoryToken in ("CITY", "UNIT") and not bPlotVisible:
			return None

		bFull = (bDebug or bActorOwn)
		bLocationKnown = (bFull or (bHasPlot and bPlotRevealed))
		# <!-- custom: A revealed-but-currently-fogged foreign plot may expose its known coordinates, but a later WorldBuilder mutation is new information.
		# Require current visibility before revealing that editor action/target/value; debug mode, the editor actor, or an own/team target still receives the full row. (ChatGPT-5.6-Sol) -->
		if szSourceToken == "WORLD_BUILDER" and bHasPlot:
			bObjectKnown = bFull or bTargetOwn or bPlotVisible
		elif szCategoryToken in ("CITY", "UNIT"):
			bObjectKnown = bFull or bTargetOwn or (bHasPlot and bPlotVisible)
		else:
			bObjectKnown = bFull or bTargetOwn or (bHasPlot and bPlotRevealed)
		if szSourceToken == "ADVANCED_START":
			szSource = self.TEXT_CHANGES_ADVANCED_START
		elif szSourceToken == "WORLD_BUILDER":
			szSource = self.TEXT_CHANGES_WORLD_BUILDER
		else:
			szSource = unicode(szSourceToken)
		if bFull or iActor == iObserverPlayer:
			szActor = self.getChangesHistoryPlayerText(iActor)
		else:
			szActor = self.TEXT_CHANGES_HIDDEN
		if bObjectKnown:
			szAction = self.getChangesHistoryTokenText(game.getSASWorldChangesHistoryOperation(iEntry), game.getSASWorldChangesHistoryAction(iEntry))
			if iAppliedSteps > 1:
				szAction = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_COMPACT_ACTION", (szAction, iAppliedSteps))
			szTarget = self.getChangesHistoryTargetText(iEntry)
			# <!-- custom: Decorate only known typed gold/culture edits, including their city/player-ID targets; generic Before/After columns can represent unrelated units and deliberately have no fixed symbol. (GPT-6.1-Sol) -->
			szKind = game.getSASWorldChangesHistoryTargetKind(iEntry)
			if szKind in self.CHANGES_VALUE_GLYPHS:
				szTarget = self.CHANGES_VALUE_GLYPHS[szKind] + u" " + szTarget
			# <!-- custom: Target names the unit or city an edit changed, and the value set goes beside the action, as "Set Promotion: Combat 1": the value in Target read as the action's effect, and the Archer it went to showed nowhere, only "Experience #24577" (the user's remarks in the SASPilot feature tour, 2026-12-10).
			# A unit's ID stays beside its type, so two Archers stay apart when sorted; a row whose target is the unit itself (Add Unit) or that has no subject (older rows, withheld city names) is left as it was. (Claude code Opus 5.5) -->
			szSubjectText = self.getChangesHistorySubjectText(iEntry)
			if szSubjectText and szKind != "UNIT":
				szRawTarget = game.getSASWorldChangesHistoryTarget(iEntry)
				if (szRawTarget and szRawTarget != "-") or szKind in ("NAME", "SCRIPT"):
					szAction = szAction + u": " + szTarget
				szTarget = szSubjectText
		else:
			szAction = self.TEXT_CHANGES_HIDDEN
			szTarget = self.TEXT_CHANGES_HIDDEN
		szLocation = u"-"
		iSafeX = -1
		iSafeY = -1
		if bHasPlot:
			if bLocationKnown:
				szLocation = u"%d,%d" % (iX, iY)
				iSafeX = iX
				iSafeY = iY
			else:
				szLocation = self.TEXT_CHANGES_HIDDEN
		if bObjectKnown:
			tNumericValues = self.getChangesHistoryNumericValues(iEntry)
			if iAppliedSteps > 1 and iFirstEntry is not None:
				tFirstValues = self.getChangesHistoryNumericValues(iFirstEntry)
				tNumericValues = (tFirstValues[0], tNumericValues[1]) + tNumericValues[2:]
		else:
			tNumericValues = (self.TEXT_CHANGES_HIDDEN,) * len(self.CHANGES_NUMERIC_LABELS)
		# <!-- custom: Carry explicit actor visibility into icon rendering; localized Hidden text is not an identity check. (GPT-6.1-Sol) -->
		iKnownActor = -1
		if bFull:
			iKnownActor = iActor
		return (iEntry, game.getSASWorldChangesHistoryTurn(iEntry), game.getSASWorldChangesHistoryYear(iEntry), szSource, szActor, szAction, szTarget, szLocation, tNumericValues, iSafeX, iSafeY, iKnownActor, bObjectKnown)

	def getChangesHistoryTokenText(self, szOperation, szAction):
		def pretty(szToken):
			if not szToken or szToken == "-":
				return u""
			return unicode(szToken).replace(u"_", u" ").title()
		# <!-- custom: BEGIN_GAME is the UI meaning of the stored EXIT action; avoid the redundant Begin Game / Exit wording while retaining native tokens in saved history and SGR. (GPT-6.1-Sol) -->
		if szOperation == "BEGIN_GAME":
			return self.TEXT_CHANGES_BEGIN_GAME
		szOp = pretty(szOperation)
		szActionText = pretty(szAction)
		if szOp and szOp not in (u"Edit",):
			if szActionText and szActionText != szOp:
				return szOp + u" " + szActionText
			return szOp
		return szActionText or szOp or u"-"

	def getChangesHistoryPlayerText(self, iPlayer):
		if iPlayer < 0 or iPlayer >= gc.getMAX_PLAYERS():
			return u"-"
		# <!-- custom: Player IDs identify saved participants compactly; actor leader/civilization buttons provide current identity without repeating long player names. (GPT-6.1-Sol) -->
		return u"P%d" % iPlayer

	# <!-- custom: Build each XML-family catalog lazily for visible Changes rows, then reuse it for text, art and native pedia widgets.
	# Family-scoped lookup avoids interpreting a global info ID as another XML class; removed historical tokens remain readable text instead of raising an assertion or borrowing an unrelated icon.
	# These are current XML descriptions/icons, not reconstructed historical unit/city names.
	# Routes/yields have no dedicated Sevopedia page in SAS, so they retain read-only target help. (GPT-6.1-Sol) -->
	def getChangesHistoryInfoPresentation(self, szKind, szType):
		if not szType or szType == "-":
			return None
		if szKind not in self.CHANGES_INFO_CATALOG:
			dSpecs = {
				"UNIT": (gc.getUnitInfo, gc.getNumUnitInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_UNIT),
				"BUILDING": (gc.getBuildingInfo, gc.getNumBuildingInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BUILDING),
				"IMPROVEMENT": (gc.getImprovementInfo, gc.getNumImprovementInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_IMPROVEMENT),
				"ROUTE": (gc.getRouteInfo, gc.getNumRouteInfos, WidgetTypes.WIDGET_GENERAL),
				"TECH": (gc.getTechInfo, gc.getNumTechInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH),
				"RELIGION": (gc.getReligionInfo, gc.getNumReligionInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_RELIGION),
				"CORPORATION": (gc.getCorporationInfo, gc.getNumCorporationInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CORPORATION),
				"PROMOTION": (gc.getPromotionInfo, gc.getNumPromotionInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_PROMOTION),
				"LEADER": (gc.getLeaderHeadInfo, gc.getNumLeaderHeadInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_LEADER),
				"CIVILIZATION": (gc.getCivilizationInfo, gc.getNumCivilizationInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV),
				"TERRAIN": (gc.getTerrainInfo, gc.getNumTerrainInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TERRAIN),
				"FEATURE": (gc.getFeatureInfo, gc.getNumFeatureInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_FEATURE),
				"BONUS": (gc.getBonusInfo, gc.getNumBonusInfos, WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS),
				"YIELD": (gc.getYieldInfo, lambda: YieldTypes.NUM_YIELD_TYPES, WidgetTypes.WIDGET_GENERAL),
			}
			dCatalog = {}
			if szKind in dSpecs:
				fnInfo, fnCount, eWidget = dSpecs[szKind]
				for iInfo in range(fnCount()):
					kInfo = fnInfo(iInfo)
					szDescription = kInfo.getDescription()
					# <!-- custom: Extra-yield edits identify their yield family explicitly; reuse its cached food/production/commerce glyph alongside current XML text rather than reading font resources per row. (GPT-6.1-Sol) -->
					if szKind == "YIELD":
						szDescription = SASVisuals.Yield.char(iInfo) + u" " + szDescription
					dCatalog[kInfo.getType()] = (szDescription, kInfo.getButton(), eWidget, iInfo)
			self.CHANGES_INFO_CATALOG[szKind] = dCatalog
		return self.CHANGES_INFO_CATALOG[szKind].get(szType)

	def getChangesHistoryInfoDescription(self, szKind, szType):
		tInfo = self.getChangesHistoryInfoPresentation(szKind, szType)
		if tInfo is not None:
			return tInfo[0]
		return unicode(szType)

	# <!-- custom: Match recorded operations to existing WorldBuilder tool art from CIV4ArtDefines_Interface.xml (checked against the toolbar hovers); category icons are a visual fallback, not proof of the exact physical control used.
	# Action icons are inspection-only.
	# Use the shared lazy InterfaceArt cache so merely importing/opening other advisor tabs does not load these resources.
	# The caller has already checked bObjectKnown. (GPT-6.1-Sol) -->
	def getChangesHistoryActionButton(self, iEntry):
		game = CyGame()
		szAction = game.getSASWorldChangesHistoryAction(iEntry)
		# <!-- custom: The direct all-revealed setter stores a boolean, unlike bulk-loop rows whose new value is a changed-plot count; choose its matching reveal/unreveal icon from that boolean only. (GPT-6.1-Sol) -->
		if szAction == "SET_ALL_REVEALED" and game.getSASWorldChangesHistoryNewValueValid(iEntry):
			if game.getSASWorldChangesHistoryNewValue(iEntry):
				return SASVisuals.InterfaceArt.WORLDBUILDER_REVEAL_ALL_TILES
			return SASVisuals.InterfaceArt.WORLDBUILDER_UNREVEAL_ALL_TILES
		if game.getSASWorldChangesHistorySourceName(iEntry) == "ADVANCED_START":
			szPath = self.getChangesHistoryAdvancedStartButton(szAction)
			if szPath:
				return szPath
		szArt = self.CHANGES_ACTION_ART.get(szAction)
		if szArt is None:
			szArt = self.CHANGES_CATEGORY_ART.get(game.getSASWorldChangesHistoryCategoryName(iEntry))
		if szArt is None:
			return ""
		return SASVisuals.InterfaceArt.getPath(szArt)

	def getChangesHistoryAdvancedStartButton(self, szAction):
		if self.CHANGES_ADVANCED_START_ART is None:
			self.CHANGES_ADVANCED_START_ART = {
				"CITY": SASVisuals.StaticArt.FOUND_CITY_BUTTON,
				"POPULATION": SASVisuals.Specialist.getButton(getInfoTypeOrFail("SPECIALIST_CITIZEN")),
				"CULTURE": SASVisuals.Specialist.getButton(getInfoTypeOrFail("SPECIALIST_ARTIST")),
				"IMPROVEMENT": gc.getUnitInfo(getInfoTypeOrFail("UNIT_WORKER")).getButton(),
				"ROUTE": gc.getBuildInfo(getInfoTypeOrFail("BUILD_ROAD")).getButton(),
				"AUTOMATE": gc.getAutomateInfo(int(AutomateTypes.AUTOMATE_BUILD)).getButton(),
				"EXIT": SASVisuals.InterfaceArt.getPath("WORLDBUILDER_EXIT"),
			}
		return self.CHANGES_ADVANCED_START_ART.get(szAction, "")

	# <!-- custom: Reuse native icon/help/pedia widgets from Territory, Composition and Battles rather than custom encyclopedia routing.
	# A missing/removed XML target keeps its saved text/ID; no live unit/city lookup can replace historical identity.
	# Route/yield or non-XML targets use a read-only full-text hover. (GPT-6.1-Sol) -->
	def getChangesHistoryTargetWidget(self, iEntry):
		game = CyGame()
		# <!-- custom: Mark recorded city IDs with the existing city action icon; do not resolve a live city that may have been deleted or replaced.
		# XML-item icons take precedence below. (GPT-6.1-Sol) -->
		szButton = ""
		if game.getSASWorldChangesHistoryCityId(iEntry) >= 0:
			szButton = SASVisuals.StaticArt.FOUND_CITY_BUTTON
		eWidget = WIDGET_SAS_CHANGES_TARGET
		iData = iEntry
		iData2 = -1
		if not game.getSASWorldChangesHistoryContentWithheld(iEntry):
			szKind = game.getSASWorldChangesHistoryTargetKind(iEntry)
			# <!-- custom: The icon and link follow the cell's text: where Target names the unit or city an edit changed, an Archer's cell kept Combat I's icon, hover and Sevopedia link (Codex's review, 2026-12-10).
			# A city has no entry of its own, so its cell keeps the city icon set above and this row's own help. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			szSubject = game.getSASWorldChangesHistorySubject(iEntry)
			if szSubject and szKind != "UNIT":
				if game.getSASWorldChangesHistoryCategoryName(iEntry) != "UNIT":
					return szButton, eWidget, iData, iData2
				szKind = "UNIT"
				szTargetType = szSubject
			else:
				szTargetType = game.getSASWorldChangesHistoryTarget(iEntry)
			tInfo = self.getChangesHistoryInfoPresentation(szKind, szTargetType)
			if tInfo is not None:
				_, szButton, eNativeWidget, iInfo = tInfo
				if eNativeWidget != WidgetTypes.WIDGET_GENERAL:
					eWidget = eNativeWidget
					iData = iInfo
		return szButton, eWidget, iData, iData2

	# <!-- custom: Help callbacks receive the immutable entry index through widget data, so sorting cannot attach another row's help; recompute visibility on hover instead of retaining unfiltered text in a widget cache. (GPT-6.1-Sol) -->
	def getChangesHistoryActionHelp(self, eWidget, iEntry, iData2, bOption):
		if iEntry < 0 or iEntry >= CyGame().getNumSASWorldChangesHistoryEntries():
			return u""
		iFirstEntry = iEntry
		iAppliedSteps = 1
		if iEntry in self.CHANGES_COMPACT_GROUPS:
			iFirstEntry, iAppliedSteps = self.CHANGES_COMPACT_GROUPS[iEntry]
		tRow = self.getChangesHistoryPerspectiveRow(iEntry, iFirstEntry, iAppliedSteps)
		if tRow is None or not tRow[-1]:
			return u""
		szHelp = localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_ACTION_HELP", (tRow[5], tRow[6], tRow[1], tRow[2]))
		if iAppliedSteps > 1:
			szHelp += localText.getText("TXT_KEY_WORLD_ADVISOR_CHANGES_COMPACT_HELP", (iAppliedSteps, iFirstEntry, iEntry))
		# <!-- custom: BUG custom help does not inherit table fonts; honor the shared hover setting independently of the table label size. (GPT-6.1-Sol) -->
		# <!-- custom: Since 2026-11-26 hover text has the label size, its own define retired, so this tag now matches the table's label size; it stays, as the help still does not inherit it. (Claude code Opus 5.5) -->
		return SASTextScale.sasFontTagLabel + szHelp + SASTextScale.SAS_FONT_TAG_CLOSE

	def getChangesHistoryTargetHelp(self, eWidget, iEntry, iData2, bOption):
		if iEntry < 0 or iEntry >= CyGame().getNumSASWorldChangesHistoryEntries():
			return u""
		tRow = self.getChangesHistoryPerspectiveRow(iEntry)
		if tRow is None or not tRow[-1]:
			return u""
		# <!-- custom: Apply hover scaling to the full target text, including escaped script contents; the table text itself retains its separate label font. (GPT-6.1-Sol) -->
		return SASTextScale.sasFontTagLabel + tRow[6] + SASTextScale.SAS_FONT_TAG_CLOSE

	# <!-- custom: The unit or city an edit changed, as the DLL stored it when the edit was made, so a unit since killed or a city since renamed still reads as it was; empty when none was stored. (Claude code Opus 5.5) -->
	def getChangesHistorySubjectText(self, iEntry):
		game = CyGame()
		szSubject = game.getSASWorldChangesHistorySubject(iEntry)
		if not szSubject:
			return u""
		if game.getSASWorldChangesHistoryCategoryName(iEntry) == "UNIT":
			return self.getChangesHistoryInfoDescription("UNIT", szSubject) + u" #%d" % game.getSASWorldChangesHistoryObjectId(iEntry)
		return unicode(szSubject, "utf-8").replace(u"<", u"[").replace(u">", u"]")

	def getChangesHistoryTargetText(self, iEntry):
		game = CyGame()
		szKind = game.getSASWorldChangesHistoryTargetKind(iEntry)
		if game.getSASWorldChangesHistoryContentWithheld(iEntry):
			return self.getChangesHistoryTokenText("", szKind) + u": " + self.TEXT_CHANGES_WITHHELD
		szTarget = game.getSASWorldChangesHistoryTarget(iEntry)
		# <!-- custom: A retained SCRIPT target is literal applied data, not an XML identifier.
		# Use an escaped representation for controls/bytes and angle brackets so it cannot inject table markup or fake LOG rows; empty text remains a meaningful edit. (GPT-6.1-Sol) -->
		# <!-- custom: A name as it reads, without the escapes a script needs; only the angle brackets could change the table's markup.
		# See the DLL's recordSASWorldBuilderNameEdit. (Claude code Opus 5.5) -->
		if szKind == "NAME":
			return self.getChangesHistoryTokenText("", szKind) + u": " + unicode(szTarget, "utf-8").replace(u"<", u"[").replace(u">", u"]")
		if szKind == "SCRIPT":
			return self.getChangesHistoryTokenText("", szKind) + u": " + unicode(repr(szTarget)).replace(u"<", u"\\x3c").replace(u">", u"\\x3e")
		if szTarget and szTarget != "-":
			return self.getChangesHistoryInfoDescription(szKind, szTarget)
		iCityId = game.getSASWorldChangesHistoryCityId(iEntry)
		if iCityId >= 0:
			return u"City #%d" % iCityId
		iObjectId = game.getSASWorldChangesHistoryObjectId(iEntry)
		# <!-- custom: Diplomacy edits identify both ends of their directed relationship; the local editor actor can differ from either participant.
		# Decode these before the generic object-ID fallback. (GPT-6.1-Sol) -->
		if szKind == "ATTITUDE_PLAYER" and iObjectId >= 0:
			return self.getChangesHistoryPlayerText(game.getSASWorldChangesHistoryTargetPlayer(iEntry)) + u" -> " + self.getChangesHistoryPlayerText(iObjectId)
		if szKind in ("OTHER_TEAM", "MASTER_TEAM") and iObjectId >= 0:
			if szKind == "MASTER_TEAM":
				return u"Team %d -> master %d" % (game.getSASWorldChangesHistoryTargetTeam(iEntry), iObjectId)
			return u"Team %d -> team %d" % (game.getSASWorldChangesHistoryTargetTeam(iEntry), iObjectId)
		if iObjectId >= 0:
			return self.getChangesHistoryTokenText("", szKind) + u" #%d" % iObjectId
		iX = game.getSASWorldChangesHistoryX(iEntry)
		iY = game.getSASWorldChangesHistoryY(iEntry)
		if szKind == "PLOT" and iX >= 0 and iY >= 0:
			return u"Plot"
		iTargetPlayer = game.getSASWorldChangesHistoryTargetPlayer(iEntry)
		if szKind == "PLAYER" and iTargetPlayer >= 0:
			return self.getChangesHistoryPlayerText(iTargetPlayer)
		iTargetTeam = game.getSASWorldChangesHistoryTargetTeam(iEntry)
		if szKind == "TEAM" and iTargetTeam >= 0:
			return u"Team %d" % iTargetTeam
		if (not szKind or szKind in ("NONE", "-")) and iTargetPlayer >= 0:
			return self.getChangesHistoryPlayerText(iTargetPlayer)
		return self.getChangesHistoryTokenText("", szKind) or u"-"

	# <!-- custom: Read only the seven numeric fields displayed by the Changes table, in CHANGES_NUMERIC_LABELS order.
	# None means unavailable/not applicable, rather than numeric zero; valid -1 edit values remain numeric.
	# Advanced Start's points-after -1 means setup ended, while gold remains a signed balance.
	# Withheld edit content keeps its marker; retained script text lives in Target, not these numeric fields.
	# The caller applies fog-of-war filtering before reaching these getters. (GPT-6.1-Sol) -->
	def getChangesHistoryNumericValues(self, iEntry):
		game = CyGame()
		iOld = None
		iNew = None
		if game.getSASWorldChangesHistoryContentWithheld(iEntry):
			iOld = self.TEXT_CHANGES_WITHHELD
			iNew = self.TEXT_CHANGES_WITHHELD
		else:
			if game.getSASWorldChangesHistoryOldValueValid(iEntry):
				iOld = game.getSASWorldChangesHistoryOldValue(iEntry)
			if game.getSASWorldChangesHistoryNewValueValid(iEntry):
				iNew = game.getSASWorldChangesHistoryNewValue(iEntry)
		if game.getSASWorldChangesHistorySourceName(iEntry) != "ADVANCED_START":
			return (iOld, iNew, None, None, None, None, None)
		iCost = game.getSASWorldChangesHistoryQuotedCost(iEntry)
		if iCost < 0:
			iCost = None
		iPointsBefore = game.getSASWorldChangesHistoryPointsBefore(iEntry)
		iPointsAfter = game.getSASWorldChangesHistoryPointsAfter(iEntry)
		if iPointsBefore < 0 and iPointsAfter < 0:
			iPointsBefore = None
			iPointsAfter = None
		return (iOld, iNew, iPointsBefore, iPointsAfter, game.getSASWorldChangesHistoryGoldBefore(iEntry), game.getSASWorldChangesHistoryGoldAfter(iEntry), iCost)

	def getChangesHistoryPlotFromInput(self, inputClass):
		# <!-- custom: Mirror the tested Battles-table approach: use the rendered-row cache rather than trusting cell payload coordinates, which can arrive as valid-looking defaults after table interaction/sorting. (GPT-5.5 + ChatGPT-5.6-Sol) -->
		if inputClass.getData() in self.CHANGES_ROW_PLOTS:
			return self.CHANGES_ROW_PLOTS[inputClass.getData()]
		return (-1, -1)

	def dbgLogChangesHistory(self):
		game = CyGame()
		print("SAS_WORLD_ADVISOR_CHANGES_BEGIN")
		print("HistoryContext: DebugMode=%d | ObserverPID=%d | PerspectivePID=%d | PersistedEntries=%d" % (game.isDebugMode(), game.getActivePlayer(), self.iActivePlayer, game.getNumSASWorldChangesHistoryEntries()))
		# <!-- custom: LOG intentionally exports the raw permitted applied-event sequence even when the Changes table compacts a contiguous WorldBuilder scalar run.
		# This preserves an inspection path for every saved event without making SGR or save history depend on presentation grouping. (ChatGPT-5.6-Sol) -->
		print("HistoryExportMode: RAW_APPLIED_EVENTS; the Changes table may compact contiguous WorldBuilder scalar edit runs.")
		print("# | Turn | Year | Source | Actor | Action | Target | Location | Before | After | PointsBefore | PointsAfter | GoldBefore | GoldAfter | Cost | VersionIndex")
		iShown = 0
		for iEntry in range(game.getNumSASWorldChangesHistoryEntries()):
			tRow = self.getChangesHistoryPerspectiveRow(iEntry)
			if tRow is None:
				continue
			iSequence, iTurn, iYear, szSource, szActor, szAction, szTarget, szLocation, tNumericValues, _, _, _, _ = tRow
			# <!-- custom: Keep stable full source tokens in the exported text even though the space-constrained table displays localized A/W abbreviations. (GPT-6.1-Sol) -->
			aValues = [iSequence, iTurn, iYear, game.getSASWorldChangesHistorySourceName(iEntry), szActor, szAction, szTarget, szLocation] + list(tNumericValues) + [game.getSASWorldChangesHistoryVersionIndex(iEntry)]
			aText = []
			for value in aValues:
				if value is None:
					value = u"-"
				aText.append(unicode(value))
			print(u" | ".join(aText))
			iShown += 1
		print("HistoryVisibleEntries: %d" % iShown)
		print("SAS_WORLD_ADVISOR_CHANGES_END")

	def collectEnvironmentData(self):
		# <!-- custom: Split from drawEnvironmentTab on 2026-11-28, so SASPilot's 'environment' gives the numbers this tab draws from the same code, on a copy of this screen set to the player, rather than a second copy of its formulas (change rate, responsibility, expected events). (Claude code Opus 5.5) -->
		game = CyGame()
		player = gc.getPlayer(self.iActivePlayer)
		data = {}
		data["globalWarmingIndex"] = game.getGlobalWarmingIndex()
		data["globalWarmingChances"] = game.getGlobalWarmingChances()
		data["gwEventTally"] = game.getGwEventTally()
		data["severityRating"] = game.calculateGwSeverityRating()
		data["population"] = player.calculatePollution(PollutionTypes.POLLUTION_POPULATION)
		data["buildings"] = player.calculatePollution(PollutionTypes.POLLUTION_BUILDINGS)
		data["resources"] = player.calculatePollution(PollutionTypes.POLLUTION_BONUSES)
		data["power"] = player.calculatePollution(PollutionTypes.POLLUTION_POWER)
		data["localPollution"] = player.calculatePollution(PollutionTypes.POLLUTION_ALL)
		data["localThreshold"] = game.calculateGwSustainabilityThreshold(self.iActivePlayer)
		data["localDefence"] = game.calculateGwLandDefence(self.iActivePlayer)
		data["globalPollution"] = game.calculateGlobalPollution()
		data["globalDefence"] = game.calculateGwLandDefence(PlayerTypes.NO_PLAYER)
		data["threshold"] = game.calculateGwSustainabilityThreshold(PlayerTypes.NO_PLAYER)
		if self.iGLOBAL_WARMING_RESTORATION_RATE is None:
			self.iGLOBAL_WARMING_RESTORATION_RATE = gc.getDefineINT("GLOBAL_WARMING_RESTORATION_RATE")
			self.iGLOBAL_WARMING_PROB = gc.getDefineINT("GLOBAL_WARMING_PROB")
		data["changeRate"] = data["globalPollution"] - data["globalDefence"] - data["threshold"] - data["globalWarmingIndex"] * self.iGLOBAL_WARMING_RESTORATION_RATE / 100
		iResponsibility = 100 * (data["localPollution"] - data["localDefence"])
		iResponsibility /= max(1, data["localThreshold"])
		iResponsibility *= data["threshold"]
		iResponsibility /= max(1, data["globalPollution"] - data["globalDefence"])
		data["responsibility"] = iResponsibility
		data["expectedEvents"] = 1.0 * data["globalWarmingChances"] * self.iGLOBAL_WARMING_PROB / (10.0 * gc.getGameSpeedInfo(game.getGameSpeedType()).getVictoryDelayPercent())
		data["gwPercentAnger"] = player.getGwPercentAnger()
		# <!-- custom: The tab's LOW, MEDIUM and HIGH title (advc.137) and whether it shows the anger row (from 2%), decided here rather than in drawEnvironmentTab, so SASPilot's 'environment' reads them instead of copying the thresholds (the user, 2026-11-29). (Claude code Opus 5.5) -->
		if data["severityRating"] < 30:
			data["severity"] = "low"
		elif data["severityRating"] < 75:
			data["severity"] = "medium"
		else:
			data["severity"] = "high"
		data["angerShown"] = data["gwPercentAnger"] >= 2
		return data

	def drawEnvironmentTab(self):
		screen = self.getScreen()
		game = CyGame()
		player = gc.getPlayer(self.iActivePlayer)
		data = self.collectEnvironmentData()

		X_LEFT_PANEL = self.ENV_X_LEFT_PANEL
		X_MIDDLE_PANEL = self.ENV_X_MIDDLE_PANEL
		X_RIGHT_PANEL = self.ENV_X_RIGHT_PANEL
		Y_TOP_PANEL = self.ENV_Y_TOP_PANEL
		H_TOP_PANEL = self.ENV_H_TOP_PANEL
		Y_LOCATION = self.ENV_Y_LOCATION
		PANE_WIDTH = self.ENV_PANE_WIDTH
		PANE_HEIGHT = self.ENV_PANE_HEIGHT
		TEXT_MARGIN = self.ENV_TEXT_MARGIN
		Y_SPACING = self.ENV_Y_SPACING

		szTopPanel = self.getNextWidgetName()
		screen.addPanel(szTopPanel, u"", "", True, True, X_LEFT_PANEL, Y_TOP_PANEL, X_RIGHT_PANEL + PANE_WIDTH - X_LEFT_PANEL, H_TOP_PANEL, PanelStyles.PANEL_STYLE_MAIN)

		iGlobalWarmingIndex = data["globalWarmingIndex"]
		iGwEventTally = data["gwEventTally"]
		iSeverityRating = data["severityRating"]

		# <!-- custom: The tab was plain text throughout (the user, 2026-11-21, Civ4ScreenShot0177): the title and the pollution, population, buildings, electricity and offsets rows now start with their game-font icon. (Claude code Opus 5.5) -->
		szText = SASVisuals.Font.UNHEALTHY_CHAR + u" " + self.TEXT_GW_SEVERITY_RATING + ": "
		# advc.137: Better use separate keys
		# <!-- custom: The thresholds moved into collectEnvironmentData, which SASPilot reads too.
		# sas-ci-string-compare-exemption: the collector's fixed severity labels, which SASPilot's 'environment' returns as they are. (Claude code Opus 5.5) -->
		if data["severity"] == "low":
			szText += localText.getColorText("TXT_KEY_LOW", (), SASVisuals.Color.GREEN).upper()
		elif data["severity"] == "medium":
			szText += localText.getColorText("TXT_KEY_MEDIUM", (), SASVisuals.Color.YELLOW).upper()
		else:
			szText += localText.getColorText("TXT_KEY_HIGH", (), SASVisuals.Color.RED).upper()
		if CyGame().isDebugMode():
			szText += u" (%d)" % iSeverityRating
		screen.setLabel(self.getNextWidgetName(), szTopPanel, SASTextScale.sasFontTagTitle + szText + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_CENTER_JUSTIFY, (X_LEFT_PANEL + PANE_WIDTH + X_RIGHT_PANEL) / 2, Y_TOP_PANEL + H_TOP_PANEL / 2 - Y_SPACING / 2, self.Z_CONTROLS + self.DZ, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		szLeftPanel = self.getNextWidgetName()
		screen.addPanel(szLeftPanel, u"", "", True, True, X_LEFT_PANEL, Y_LOCATION, PANE_WIDTH, PANE_HEIGHT, PanelStyles.PANEL_STYLE_MAIN)
		screen.setLabel(self.getNextWidgetName(), "Background", self.LABEL_ENV_DOMESTIC, CvUtil.FONT_CENTER_JUSTIFY, X_LEFT_PANEL + PANE_WIDTH / 2, Y_LOCATION + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		szMiddlePanel = self.getNextWidgetName()
		screen.addPanel(szMiddlePanel, u"", "", True, True, X_MIDDLE_PANEL, Y_LOCATION, PANE_WIDTH, PANE_HEIGHT, PanelStyles.PANEL_STYLE_MAIN)
		screen.setLabel(self.getNextWidgetName(), "Background", self.LABEL_ENV_GLOBAL, CvUtil.FONT_CENTER_JUSTIFY, X_MIDDLE_PANEL + PANE_WIDTH / 2, Y_LOCATION + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		szRightPanel = self.getNextWidgetName()
		screen.addPanel(szRightPanel, u"", "", True, True, X_RIGHT_PANEL, Y_LOCATION, PANE_WIDTH, PANE_HEIGHT, PanelStyles.PANEL_STYLE_MAIN)
		screen.setLabel(self.getNextWidgetName(), "Background", self.LABEL_ENV_EFFECTS, CvUtil.FONT_CENTER_JUSTIFY, X_RIGHT_PANEL + PANE_WIDTH / 2, Y_LOCATION + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		# Left panel: domestic
		yLocation = Y_LOCATION
		iPopulation = data["population"]
		iBuildings = data["buildings"]
		iResources = data["resources"]
		iPower = data["power"]
		iLocalPollution = data["localPollution"]
		iLocalThreshold = data["localThreshold"]
		iPollutionTypes = (iPopulation != 0) * PollutionTypes.POLLUTION_POPULATION | (iBuildings != 0) * PollutionTypes.POLLUTION_BUILDINGS | (iResources != 0) * PollutionTypes.POLLUTION_BONUSES | (iPower != 0) * PollutionTypes.POLLUTION_POWER
		iLocalDefence = data["localDefence"]

		yLocation += 1.5 * Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + SASVisuals.Font.UNHEALTHY_CHAR + u" " + self.TEXT_ENV_POLLUTION + ":" + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_LEFT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, iPollutionTypes, -1)

		if iPopulation != 0:
			yLocation += Y_SPACING
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + SASVisuals.Font.CITIZEN_CHAR + u" " + self.TEXT_ENV_POPULATION + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_LEFT_PANEL + 2 * TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_POPULATION, -1)
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iPopulation) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_LEFT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_POPULATION, -1)
		if iBuildings != 0:
			yLocation += Y_SPACING
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + SASVisuals.Yield.PRODUCTION_CHAR + u" " + self.TEXT_ENV_BUILDINGS + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_LEFT_PANEL + 2 * TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_BUILDINGS, -1)
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iBuildings) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_LEFT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_BUILDINGS, -1)
		if iResources != 0:
			yLocation += Y_SPACING
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_RESOURCES + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_LEFT_PANEL + 2 * TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_BONUSES, -1)
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iResources) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_LEFT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_BONUSES, -1)
		if iPower != 0:
			yLocation += Y_SPACING
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + SASVisuals.Font.POWER_CHAR + u" " + self.TEXT_ENV_ELECTRICITY + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_LEFT_PANEL + 2 * TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_POWER, -1)
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iPower) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_LEFT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_POWER, -1)

		yLocation += Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_TOTAL + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_LEFT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, iPollutionTypes, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iLocalPollution) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_LEFT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, iPollutionTypes, -1)
		yLocation += 1.5 * Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + SASVisuals.Font.HEALTHY_CHAR + u" " + self.TEXT_ENV_TOTAL_OFFSETS + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_LEFT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_OFFSETS, -1, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(-iLocalDefence) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_LEFT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_OFFSETS, -1, -1)
		yLocation += 1.5 * Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_TOTAL_IMPACT + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_LEFT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iLocalPollution - iLocalDefence) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_LEFT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		yLocation += 1.5 * Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_LOCAL_THRESHOLD + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_LEFT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_SUSTAINABILITY_THRESHOLD, -1, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iLocalThreshold) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_LEFT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_SUSTAINABILITY_THRESHOLD, -1, -1)

		# Middle panel: Global
		yLocation = Y_LOCATION
		iGlobalPollution = data["globalPollution"]
		iGlobalDefence = data["globalDefence"]
		iThreshold = data["threshold"]
		iChangeRate = data["changeRate"]

		yLocation += 1.5 * Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + SASVisuals.Font.UNHEALTHY_CHAR + u" " + self.TEXT_ENV_TOTAL_POLLUTION + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_MIDDLE_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_ALL, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iGlobalPollution) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_MIDDLE_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_SOURCE, PollutionTypes.POLLUTION_ALL, -1)
		yLocation += 1.5 * Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + SASVisuals.Font.HEALTHY_CHAR + u" " + self.TEXT_ENV_TOTAL_OFFSETS + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_MIDDLE_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_OFFSETS, -1, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(-iGlobalDefence) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_MIDDLE_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_POLLUTION_OFFSETS, -1, -1)
		yLocation += 1.5 * Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_THRESHOLD + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_MIDDLE_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_SUSTAINABILITY_THRESHOLD, -1, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iThreshold) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_MIDDLE_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_SUSTAINABILITY_THRESHOLD, -1, -1)
		yLocation += 1.5 * Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_GW_CHANGE_RATE + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_MIDDLE_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(max(0, iChangeRate)) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_MIDDLE_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

		iResponsibility = data["responsibility"]
		if iGwEventTally >= 0 or CyGame().isDebugMode():
			yLocation += 1.5 * Y_SPACING
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_RELATIVE_CONTRIBUTION + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_MIDDLE_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_GW_RELATIVE_CONTRIBUTION, -1, -1)
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iResponsibility) + u"%" + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_MIDDLE_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_GW_RELATIVE_CONTRIBUTION, -1, -1)

		# Right panel: Effects
		yLocation = Y_LOCATION
		yLocation += 1.5 * Y_SPACING
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_GW_INDEX + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_RIGHT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_GW_INDEX, -1, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iGlobalWarmingIndex) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_RIGHT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_GW_INDEX, -1, -1)
		yLocation += 1.5 * Y_SPACING
		fExpectedEvents = data["expectedEvents"]
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_EXPECTED_EVENTS + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_RIGHT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + u"%0.1f" % fExpectedEvents + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_RIGHT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		if iGwEventTally >= 0:
			yLocation += 1.5 * Y_SPACING
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_EVENT_TALLY + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_RIGHT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iGwEventTally) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_RIGHT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		iGwPercentAnger = data["gwPercentAnger"]
		if data["angerShown"]:
			yLocation += 1.5 * Y_SPACING
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_LOCAL_ANGER_LEVEL + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_RIGHT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_GW_UNHAPPY, -1, -1)
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(iGwPercentAnger) + u"%" + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_RIGHT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_HELP_GW_UNHAPPY, -1, -1)
		if CyGame().isDebugMode():
			yLocation += 1.5 * Y_SPACING
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + self.TEXT_ENV_CHANCES + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_LEFT_JUSTIFY, X_RIGHT_PANEL + TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
			screen.setLabel(self.getNextWidgetName(), "Background", SASTextScale.sasFontTagLabel + unicode(game.getGlobalWarmingChances()) + SASTextScale.SAS_FONT_TAG_CLOSE, CvUtil.FONT_RIGHT_JUSTIFY, X_RIGHT_PANEL + PANE_WIDTH - TEXT_MARGIN, yLocation + TEXT_MARGIN, self.Z_CONTROLS + self.DZ, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

	def getNextWidgetName(self):
		szName = self.WIDGET_ID + str(self.nWidgetCount)
		self.nWidgetCount += 1
		return szName

	def deleteAllWidgets(self, iNumPermanentWidgets = 0):
		screen = self.getScreen()
		i = self.nWidgetCount - 1
		while i >= iNumPermanentWidgets:
			self.nWidgetCount = i
			screen.deleteWidget(self.getNextWidgetName())
			i -= 1
		self.nWidgetCount = iNumPermanentWidgets

	def handleInput(self, inputClass):
		szWidgetName = inputClass.getFunctionName() + str(inputClass.getID())
		# <!-- custom: Only a key press closes on Enter: a table row's selection arrives with its row number in getData(), so the check without the notify code took row 44, Enter's code KB_RETURN, for Enter, as clicking the Info Screen Timeline's row 44 sent NOTIFY_LISTBOX_ITEM_SELECTED with 44 (2026-12-05). See KI#1124. (Claude code Opus 5.5) -->
		if (szWidgetName == self.szExitButtonName and inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED or inputClass.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER and inputClass.getData() == int(InputTypes.KB_RETURN)):
			self.getScreen().hideScreen()
			return 1

		if inputClass.getNotifyCode() == NotifyCode.NOTIFY_LISTBOX_ITEM_SELECTED:
			if inputClass.getFunctionName() == self.DEBUG_DROPDOWN_ID:
				screen = self.getScreen()
				self.iActivePlayer = getAdvisorDebugDropdownSelectedPlayer(screen, self.DEBUG_DROPDOWN_ID)
				self.pActivePlayer = gc.getPlayer(self.iActivePlayer)
				self.iActiveTeam = self.pActivePlayer.getTeam()
				self.pActiveTeam = gc.getTeam(self.iActiveTeam)
				self.redrawContents()
				return 1
			if (self.iActiveTab == self.iBFC1ID or self.iActiveTab == self.iBFC2ID) and inputClass.getMouseX() == 0:
				if isAdvisorReadOnlyPerspective(self.iActivePlayer):
					return 1
				self.getScreen().hideScreen()
				CyInterface().selectCity(gc.getPlayer(inputClass.getData1()).getCity(inputClass.getData2()), True)
				popupInfo = CyPopupInfo()
				popupInfo.setButtonPopupType(ButtonPopupTypes.BUTTONPOPUP_PYTHON_SCREEN)
				popupInfo.setText(u"showWorldAdvisorScreen")
				popupInfo.addPopup(inputClass.getData1())
				return 1

		if inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED and self.iActiveTab == self.iChangesID and self.CHANGES_LOG_BUTTON_ID is not None and szWidgetName == self.CHANGES_LOG_BUTTON_ID:
			self.dbgLogChangesHistory()
			return 1
		if inputClass.getNotifyCode() == NotifyCode.NOTIFY_LISTBOX_ITEM_SELECTED and self.iActiveTab == self.iChangesID and self.CHANGES_TABLE_ID is not None and szWidgetName == self.CHANGES_TABLE_ID and inputClass.getMouseX() == self.CHANGES_JUMP_COLUMN:
			iX, iY = self.getChangesHistoryPlotFromInput(inputClass)
			if iX >= 0 and iY >= 0:
				self.getScreen().hideScreen()
				CyCamera().JustLookAtPlot(CyMap().plot(iX, iY))
			return 1

		if inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED:
			iSelected = inputClass.getData1()
			if iSelected >= 0 and iSelected < len(self.PAGE_NAME_LIST) and iSelected != self.iActiveTab and inputClass.getFunctionName().startswith(self.TAB_WIDGET_PREFIX):
				self.iActiveTab = iSelected
				# <!-- custom: A tab change, for SASGameRecord's TAB_SHOWN row (SGR221). (Claude code Opus 5.5) -->
				SASGameRecordActions.logTabShown(self.SGR_SCREEN, self.ADVISOR_KEY, self.iActiveTab)
				self.redrawContents()
				return 1
		return 0

	def update(self, fDelta):
		return
