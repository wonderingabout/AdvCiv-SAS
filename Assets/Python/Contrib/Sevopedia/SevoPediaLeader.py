# Sid Meier's Civilization 4
# Copyright Firaxis Games 2005
#
#
# Sevopedia 2.3
#   sevotastic.blogspot.com
#   sevotastic@yahoo.com
#
# additional work by Gaurav, Progor, Ket, Vovan, Fitchn, LunarMongoose
#
# AI Utilities or Personality Panel for normalization and general helpers for the SevopediaLeader category
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Long_Comments_py.txt #3 -->

from CvPythonExtensions import *
# <!-- custom: Consolidate this dependency at the shared SASVisualUtils/SASTextScale boundary instead of retaining the retired overlapping visual-resource helper imports. (ChatGPT-5.6-Sol) -->
import SASVisualUtils as SASVisuals
import CvUtil
import ScreenInput
# <!-- custom: SevoScreenEnums.py was removed; import its unchanged page IDs from the SevoScreenEnums class in CvScreenEnums.py, keeping them distinct from vanilla Civilopedia pages. (GPT-6.1-Sol) -->
from CvScreenEnums import SevoScreenEnums
import SASTextScale
# <!-- custom: SASCurrentDefines reads this module's SAS switches at use, lazily and override-aware, in place of module constants read at import. See KI#128.6. (Claude code Opus 5.5) -->
import SASCurrentDefines
# <!-- custom: Font-tag sizing moved from SASFontUtils into SASTextScale; visual resources are kept separately in SASVisualUtils. (ChatGPT-5.6-Sol) -->
from SASMagicNumbers import *
from _sevopedia_helpers import *
# <!-- custom: import to display chars before Traits -->

# <!-- custom: AI personality cache/value computation moved to a dedicated module to keep this file lean. (ChatGPT-5.2 Thinking) -->
import SevoPediaLeaderAIPValues as _SAS_LeaderAIPValues
# <!-- custom: SASSessionTunables holds the settings only Python reads, moved out of GlobalDefines_advciv_sas.xml. (Claude code Opus 5.5) -->
import SASSessionTunables

gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

# <!-- custom: era art feature gate — mirrors the C++ XML-load define.
# When False, the era art row in the Sevopedia leader attitude panel is never shown. (Claude code Sonnet 4.6) -->
SAS_LEADER_ATTITUDE_PREVIEW_ORDER = (AttitudeTypes.ATTITUDE_FURIOUS, AttitudeTypes.ATTITUDE_ANNOYED, AttitudeTypes.ATTITUDE_CAUTIOUS, AttitudeTypes.ATTITUDE_PLEASED, AttitudeTypes.ATTITUDE_FRIENDLY)
SAS_LEADER_ACTION_PREVIEW_ORDER = ((LeaderheadAction.NO_LEADERANIM, u"no"), (LeaderheadAction.LEADERANIM_GREETING, u"gr"), (LeaderheadAction.LEADERANIM_AGREE, u"ag"), (LeaderheadAction.LEADERANIM_DISAGREE, u"dg"))

# <!-- custom: keep debug flag available in this module for existing debug print sites. -->
IS_DEBUG_LEADER = _SAS_LeaderAIPValues.IS_DEBUG_LEADER

# <!-- custom: shared exclusion list used by both cache computation and page rendering. -->
EXCLUDED_LEADER_INDEXES_FROM_CALCULATIONS = _SAS_LeaderAIPValues.EXCLUDED_LEADER_INDEXES_FROM_CALCULATIONS

# <!-- custom: cache containers (populated once per session from SevoPediaMain). -->
LEADERS_INFO_CACHED = {}

def getPrecomputedCacheOnceOnlyFromSevopediaMainInSevopediaLeaderForEntireSession():
	# Called once (from SevoPediaMain) to prebuild the AI Personality Panel cache.
	return _SAS_LeaderAIPValues.getPrecomputedCacheOnceOnlyFromSevopediaMainInSevopediaLeaderForEntireSession()

# <!-- custom: A marker in the expanded panel's category order that starts a new column. See KI#1125. (Claude code Opus 5.5) -->
AI_EXPANDED_COLUMN_BREAK = "COLUMN_BREAK"
# <!-- custom: The narrowest gap the expanded panel keeps between columns before it covers the category and leader lists: a row ends at its column's right edge, and 9 px, the font 3 gap at 1920 x 1080, still kept neighbouring rows apart, while SMALL_MARGIN's 10 px would have covered the lists there by 4 px (2026-12-05). See KI#1125. (Claude code Opus 5.5) -->
AI_EXPANDED_MIN_GAP = 8

class SevoPediaLeader:

	def __init__(self, main):
		self.iLeader = -1
		self.bHistoryExpanded = False
		self.bContentExpanded = False
		self.top = main
		self.iSelectedAttitude = AttitudeTypes.ATTITUDE_PLEASED
		self.ATTITUDE_SELECTED_EMOJI_SIZE = 24
		self.ATTITUDE_UNSELECTED_EMOJI_SIZE = 12
		self.attitudeButtonLabelCache = {}
		self.attitudeButtonLabelCache[AttitudeTypes.ATTITUDE_FURIOUS] = (u"fu", u"FU")
		self.attitudeButtonLabelCache[AttitudeTypes.ATTITUDE_ANNOYED] = (u"an", u"AN")
		self.attitudeButtonLabelCache[AttitudeTypes.ATTITUDE_CAUTIOUS] = (u"ca", u"CA")
		self.attitudeButtonLabelCache[AttitudeTypes.ATTITUDE_PLEASED] = (u"pl", u"PL")
		self.attitudeButtonLabelCache[AttitudeTypes.ATTITUDE_FRIENDLY] = (u"fr", u"FR")
		self.attitudeSelectedEmojiPathByAttitude = {}
		self.attitudeSelectedEmojiPathByAttitude[AttitudeTypes.ATTITUDE_FURIOUS] = SASVisuals.InterfaceArt.SAS_EMOJI_ATTITUDE_FURIOUS
		self.attitudeSelectedEmojiPathByAttitude[AttitudeTypes.ATTITUDE_ANNOYED] = SASVisuals.InterfaceArt.SAS_EMOJI_ATTITUDE_ANNOYED
		self.attitudeSelectedEmojiPathByAttitude[AttitudeTypes.ATTITUDE_CAUTIOUS] = SASVisuals.InterfaceArt.SAS_EMOJI_ATTITUDE_CAUTIOUS
		self.attitudeSelectedEmojiPathByAttitude[AttitudeTypes.ATTITUDE_PLEASED] = SASVisuals.InterfaceArt.SAS_EMOJI_ATTITUDE_PLEASED
		self.attitudeSelectedEmojiPathByAttitude[AttitudeTypes.ATTITUDE_FRIENDLY] = SASVisuals.InterfaceArt.SAS_EMOJI_ATTITUDE_FRIENDLY
		self.ATTITUDES_PANEL_ID = "SevoPediaLeaderAttitudesPanel"
		self.ATTITUDE_BUTTON_WIDGET_BY_ATTITUDE = {}
		for iAttitude in SAS_LEADER_ATTITUDE_PREVIEW_ORDER:
			self.ATTITUDE_BUTTON_WIDGET_BY_ATTITUDE[iAttitude] = "SevoPediaLeaderAttitudeBtn%d" % iAttitude
		self.ACTION_BUTTON_WIDGET_BY_ACTION = {}
		for iAction, _ in SAS_LEADER_ACTION_PREVIEW_ORDER:
			self.ACTION_BUTTON_WIDGET_BY_ACTION[iAction] = "SevoPediaLeaderActionBtn%d" % iAction
		# <!-- custom: era art preview state: -1 = default (no override), else the selected era index. (Claude code Sonnet 4.6) -->
		self.iSelectedEra = -1
		self.ERA_DEFAULT_BUTTON_WIDGET = "SevoPediaLeaderEraDefaultBtn"
		self.ERA_BUTTON_WIDGET_BY_ERA = {}
		for iEra in xrange(gc.getNumEraInfos()):
			self.ERA_BUTTON_WIDGET_BY_ERA[iEra] = "SevoPediaLeaderEraBtn%d" % iEra
		self.eraIconPathByEra = {}
		for iEra in xrange(gc.getNumEraInfos()):
			self.eraIconPathByEra[iEra] = gc.getEraInfo(iEra).getButton()
		self.ERA_ICON_SIZE = 16
		# <!-- custom: cache resolved AI categories once at init for this screen instance (runtime Y-resolution aware); no separate header/symbol cache is needed because this already avoids per-draw rebuild cost.
		# Also only do this when AIP is enabled; otherwise skip needless setup.
		# A resolution change during the game needs no code here: SevoPediaMain re-runs its __init__ at a new resolution, which builds this page again. See KI#123.2. (GPT-5.3-Codex + Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if SASSessionTunables.SAS_SEVO_LEADER_AI_ON > 0:
			iScreenHeight = self.top.getScreen().getYResolution()
			self.aiRightCategories, self.aiMiddleCategories, self.aiLeftCategories = self.buildAICategoriesForCurrentResolution(iScreenHeight)
			self.aiExpandedCategories = self.buildAICategoriesForCurrentResolution(iScreenHeight, True)
		else:
			self.aiRightCategories, self.aiMiddleCategories, self.aiLeftCategories = (), (), ()
			self.aiExpandedCategories = ()
		# <!-- custom: The AI Personality Panel's EXPAND gives it the whole page, every category and row in as many columns as fit; it stays on while browsing leaders, to compare them, until CLOSE. See KI#1125. (Claude code Opus 5.5) -->
		self.bAIExpanded = False

		self.N_AI_TABLE_NUM = 3
		iLeaderItemsWidthFont2 = SASSessionTunables.SAS_SEVO_LEADER_ITEMS_WIDTH_FONT_2
		if iLeaderItemsWidthFont2 <= 0:
			iLeaderItemsWidthFont2 = self.top.SAS_W_ITEMS_BASE
		iLabelFont = SASTextScale.getSASUIFontLabel()
		if iLabelFont <= 1:
			iLeaderItemsWidthCurrentForGain = SASSessionTunables.SAS_SEVO_LEADER_ITEMS_WIDTH_FONT_1
		elif iLabelFont == 2:
			iLeaderItemsWidthCurrentForGain = SASSessionTunables.SAS_SEVO_LEADER_ITEMS_WIDTH_FONT_2
		elif iLabelFont == 3:
			iLeaderItemsWidthCurrentForGain = SASSessionTunables.SAS_SEVO_LEADER_ITEMS_WIDTH_FONT_3
		else:
			iLeaderItemsWidthCurrentForGain = SASSessionTunables.SAS_SEVO_LEADER_ITEMS_WIDTH_FONT_4
		if iLeaderItemsWidthCurrentForGain <= 0:
			iLeaderItemsWidthCurrentForGain = self.top.SAS_W_ITEMS_BASE
		# <!-- custom: keep AIP panel expansion tied to upscaled font widths, but when item-list reduction is disabled on wide screens, keep page-left anchored at base item width so the rest of the page absorbs the squeeze. (GPT-5.3-Codex) -->
		iLeaderItemsWidthCurrent = iLeaderItemsWidthCurrentForGain
		iNoReduceMinWidth = SASSessionTunables.SAS_SEVO_LEADER_ITEMS_FULL_MIN_WIDTH
		if (iNoReduceMinWidth > 0) and (self.top.getScreen().getXResolution() >= iNoReduceMinWidth):
			iLeaderItemsWidthCurrent = self.top.SAS_W_ITEMS_BASE
		iLeaderItemsWidthGain = iLeaderItemsWidthFont2 - iLeaderItemsWidthCurrentForGain
		if iLeaderItemsWidthGain < 0:
			iLeaderItemsWidthGain = 0
		iAIPPanelGain = iLeaderItemsWidthGain / self.N_AI_TABLE_NUM
		iAIPLabelGain = (iAIPPanelGain * 70) / 100
		iAIPRemainingGain = iAIPPanelGain - iAIPLabelGain
		iAIPValueGain = iAIPRemainingGain / 2
		iAIPScaleGain = iAIPRemainingGain - iAIPValueGain

		# <!-- custom: for leader page, compute page-left from leader item width directly so layout is deterministic at init. (GPT-5.3-Codex) -->
		self.X_LEADERHEAD_PANE = self.top.X_ITEMS + iLeaderItemsWidthCurrent + 18
		self.Y_LEADERHEAD_PANE = self.top.Y_PEDIA_PAGE
		# <!-- custom: for the ratio of the portrait, aim to match closely the ingame diplomacy portrait ratio; Long_Comments_py.txt #2 -->
		self.W_LEADERHEAD_PANE = 327
		self.H_LEADERHEAD_PANE = 400

		# <!-- custom: 1) (most) absolute dimensions first -->
		self.W_AI_PERSONALITY = 290 + iAIPPanelGain
		# <!-- custom: we also need this information sooner, move it here with the more absolute dimensions of some elements -->
		self.W_CIV = 64
		self.H_CIV = 64
		self.CIV_MARGIN = 0
		self.CIV_DISELEVATION = 38
		self.H_FAVORITES = NON_MULTILIST_PANEL_STANDARD_HEIGHT

		# <!-- custom: 2) (most) relative dimensions or positions then -->

		self.W_LEADERHEAD = self.W_LEADERHEAD_PANE - 30
		self.H_LEADERHEAD = self.H_LEADERHEAD_PANE - 34
		self.X_LEADERHEAD = self.X_LEADERHEAD_PANE + (self.W_LEADERHEAD_PANE - self.W_LEADERHEAD) / 2
		self.Y_LEADERHEAD = self.Y_LEADERHEAD_PANE + (self.H_LEADERHEAD_PANE - self.H_LEADERHEAD) / 2 + 3

		self.W_AI_TOTAL_TABLES_WIDTH = self.N_AI_TABLE_NUM * self.W_AI_PERSONALITY + self.N_AI_TABLE_NUM * LARGE_MARGIN

		self.Y_FAVORITES = self.Y_LEADERHEAD_PANE + self.H_LEADERHEAD_PANE + SMALL_MARGIN

		# <!-- custom: we need self.W_HISTORY before the favourites coordinates, (even though the history panel is placed under/after the favourites panel when i constructed the page's "spacing" and dimensions of (and between) panels, anyways) because/as the favourites panel uses/needs/is based on the history panel's (relative) position -->
		# <!-- custom: might as well put the other/rest/remaining HISTORY coordinates if doesn't harm and they are perhaps needed too -->
		self.X_HISTORY = self.X_LEADERHEAD_PANE
		self.Y_HISTORY = self.Y_FAVORITES + self.H_FAVORITES + SMALL_MARGIN
		self.W_HISTORY = self.top.R_PEDIA_PAGE - self.W_AI_TOTAL_TABLES_WIDTH - self.X_LEADERHEAD_PANE
		self.H_HISTORY = self.top.B_PEDIA_PAGE - self.Y_HISTORY

		# Music panel (helper-computed one-button width)
		self.W_MUSIC = get_panel_width_for_buttons(1, MULTILIST_BUTTON_SIZE, HYPOTHESIZED_NON_MULTILIST_PANEL_EDGE_PADDING, HYPOTHESIZED_NON_MULTILIST_PANEL_INTER_BUTTON_SPACING)

		# <!-- custom: Favorites panel only needs two icons (favorite civic/religion), so size it with shared helper for a strict two-button layout. (GPT-5.3-Codex) -->
		self.W_FAVORITES = get_panel_width_for_buttons(2, MULTILIST_BUTTON_SIZE, HYPOTHESIZED_NON_MULTILIST_PANEL_EDGE_PADDING, HYPOTHESIZED_NON_MULTILIST_PANEL_INTER_BUTTON_SPACING)
		# <!-- custom: layout order tweak: Favorites at left, then Music, then civ icon at far right. (GPT-5.3-Codex) -->
		self.X_FAVORITES = self.X_LEADERHEAD_PANE
		self.X_MUSIC = self.X_HISTORY + self.W_HISTORY - self.W_CIV - SMALL_MARGIN - self.W_MUSIC
		self.Y_MUSIC = self.Y_FAVORITES
		self.H_MUSIC = self.H_FAVORITES
		self.X_ATTITUDES = self.X_FAVORITES + self.W_FAVORITES + SMALL_MARGIN
		self.Y_ATTITUDES = self.Y_FAVORITES
		self.W_ATTITUDES = self.X_MUSIC - self.X_ATTITUDES - SMALL_MARGIN
		self.H_ATTITUDES = self.H_FAVORITES

		# <!-- custom: the rest of the coordinates here, as it is dependent on other coordinates we need first that (i.e. before being able to add these) -->
		self.X_AI_PERSONALITY = self.top.R_PEDIA_PAGE - self.W_AI_PERSONALITY 
		self.Y_AI_PERSONALITY = self.Y_LEADERHEAD_PANE
		self.H_AI_PERSONALITY = self.H_LEADERHEAD_PANE + SMALL_MARGIN + self.H_FAVORITES + SMALL_MARGIN + self.H_HISTORY

		# <!-- custom: AI Personality Panel(s) column widths -->
		self.W_AI_VALUE = 35 + iAIPValueGain
		self.W_AI_SCALE = 100 + iAIPScaleGain
		self.W_AI_LABEL = self.W_AI_PERSONALITY - self.W_AI_VALUE - self.W_AI_SCALE
		self.H_AI_LINE_HEIGHT = 22
		self.H_AI_CATEGORY_SPACING = 10
		self.W_AI_LEFT_SIDE_PADDING = 12
		# <!-- custom: Long_Comments_py.txt #4 -->
		#self.H_AI_UPPER_PADDING = 36
		self.H_AI_UPPER_PADDING = 15

		self.AI_PANEL_RIGHT_TXT_KEY = "TXT_KEY_AI_PERSONALITY_RIGHT_PANEL"
		self.AI_PANEL_MIDDLE_TXT_KEY = "TXT_KEY_AI_PERSONALITY_MIDDLE_PANEL"
		self.AI_PANEL_LEFT_TXT_KEY = "TXT_KEY_AI_PERSONALITY_LEFT_PANEL"

		self.X_TRAITS = self.X_LEADERHEAD_PANE + self.W_LEADERHEAD_PANE + SMALL_MARGIN
		self.Y_TRAITS = self.Y_LEADERHEAD_PANE
		self.W_TRAITS = self.W_HISTORY - self.W_LEADERHEAD_PANE - SMALL_MARGIN
		self.H_TRAITS = self.H_LEADERHEAD_PANE

		self.X_CIV = self.X_HISTORY + self.W_HISTORY - self.CIV_MARGIN - self.W_CIV
		# <!-- custom: put the flag/civ at the middle Y of the favourites panel -->
		# <!-- custom: quite high as compared to favourites panel's lowest point -->
		self.Y_CIV = self.Y_FAVORITES + self.CIV_DISELEVATION

	def interfaceScreen(self, iLeader):
		if self.iLeader != iLeader:
			self.bHistoryExpanded = False
			self.bContentExpanded = False
			self.iSelectedEra = -1
		self.iLeader = iLeader

		if self.bContentExpanded:
			self.placeLeaderHeadPane()
			return
		# <!-- custom: when history is expanded, render only the overlay to avoid underlying panel bleed-through. (GPT-5.3-Codex) -->
		if self.bHistoryExpanded:
			self.placeHistory()
			return
		if self.bAIExpanded and self.isAIPersonalityShown(iLeader):
			self.placeAIPersonalityExpanded(iLeader)
			place_new_concept_legend_link(self.top, "CONCEPT_SAS_SEVOPEDIA_LEADER_LEGEND")
			return

		self.placeLeaderHeadPane()
		self.placeFavorites()
		self.placeMusic()
		self.placeAttitudes()
		self.placeCiv()
		self.placeTraits()
		place_new_concept_legend_link(self.top, "CONCEPT_SAS_SEVOPEDIA_LEADER_LEGEND")

		# <!-- custom: for excluded leader indexes from calculations, leave the zone/space where the AI personality panel was supposed to be especially empty, instead of getting a key error or missing leader from leaders_info_cached; Long_Comments_py.txt #10 -->
		#
		if self.isAIPersonalityShown(iLeader):
			self.placeAIPersonalityPanel(iLeader)
		else:
			if IS_DEBUG_LEADER and SASSessionTunables.SAS_SEVO_LEADER_AI_ON > 0:
				print("[DEBUG] Leader index iLeader=%d in EXCLUDED_LEADER_INDEXES_FROM_CALCULATIONS=%s is skipped, leave the place where AI Personality panel was supposed to be entirely empty so we don't get a missing key in leaders_info_cached Error, while signifying clearly enough hopefully that the excluded leader currently selected doesn't have an item in leaders_info_cached and AI Personality Panel at all/is not part of it." % (iLeader, str(EXCLUDED_LEADER_INDEXES_FROM_CALCULATIONS)))
		# <!-- custom: normal-mode panels are drawn first; placeHistory() is called last so its expandable overlay remains top-most. (Claude code Sonnet 4.6 + GPT-5.3-Codex) -->
		self.placeHistory()

	# <!-- custom: wrap leader placement in a specific function for clarity or flexibility or not anyways, -->
	def placeLeaderHeadPane(self):
		screen = self.top.getScreen()
		(iLhX, iLhY, iLhW, iLhH), (iAttX, iAttY, iAttW, iAttH) = draw_expandable_leaderhead_panel(screen, self.top, self.X_LEADERHEAD_PANE, self.Y_LEADERHEAD_PANE, self.W_LEADERHEAD_PANE, self.H_LEADERHEAD_PANE, self.X_LEADERHEAD, self.Y_LEADERHEAD, self.W_LEADERHEAD, self.H_LEADERHEAD, self.bContentExpanded, SAS_MAGIC_PEDIA_PYTHON_CONTENT_EXPAND)
		self.leaderWidget = self.top.getNextWidgetName()
		iRenderLeader = self._getEraRenderLeader(self.iLeader, self.iSelectedEra)
		screen.addLeaderheadGFC(self.leaderWidget, iRenderLeader, self.iSelectedAttitude, iLhX, iLhY, iLhW, iLhH, WidgetTypes.WIDGET_GENERAL, -1, -1)
		if self.bContentExpanded:
			self._drawAttitudeRowAt(screen, iAttX, iAttY, iAttW, iAttH)

	# <!-- custom: originally derived in part from RFC Dawn of Civilization's CvPediaLeader.py; subsequently modified for AdvCiv-SAS. (ChatGPT-5.6-Sol) -->
	# <!-- custom: Drawn by place_image_button_panel, not selectable and blank when empty as before; its panel, padding label and buttons were written out here by hand (2026-12-05). See KI#327.2. (Claude code Opus 5.5) -->
	def placeFavorites(self):
		screen = self.top.getScreen()
		entries = []

		# Civic
		iCivic = gc.getLeaderHeadInfo(self.iLeader).getFavoriteCivic()
		if iCivic > -1:
			entries.append((gc.getCivicInfo(iCivic).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, iCivic, 1))

		# Religion
		iReligion = gc.getLeaderHeadInfo(self.iLeader).getFavoriteReligion()
		if iReligion > -1:
			entries.append((gc.getReligionInfo(iReligion).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_RELIGION, iReligion, 1))
		place_image_button_panel(screen, self.top, localText.getText("TXT_KEY_PEDIA_FAVOURITE_CIVICS_AND_RELIGIONS", ()), self.X_FAVORITES, self.Y_FAVORITES, self.W_FAVORITES, self.H_FAVORITES, entries, ICON_PANEL_NO_NONE_TEXT, True, False)

	def placeMusic(self):
		screen = self.top.getScreen()
		panelName = self.top.getNextWidgetName()
		screen.addPanel(panelName, localText.getText("TXT_KEY_PEDIA_SAS_MUSIC_PANEL", ()), "", False, True, self.X_MUSIC, self.Y_MUSIC, self.W_MUSIC, self.H_MUSIC, PanelStyles.PANEL_STYLE_BLUE50)

		# <!-- custom: use attachLabel for padding similar to other 84px panels -->
		screen.attachLabel(panelName, "", "  ")

		buttonSize = 64
		buttonX = (self.W_MUSIC - buttonSize) / 2
		buttonY = 10
		# <!-- custom: redirect to leader's peace music entry in Sevopedia Music category -->
		iMusicKey = self.top.SAS_getLeaderPeaceMusicKey(self.iLeader)
		if iMusicKey != -1:
			screen.setImageButtonAt(self.top.getNextWidgetName(), panelName, SASVisuals.InterfaceArt.SAS_EMOJI_PLAY_BUTTON, buttonX, buttonY, buttonSize, buttonSize, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_MUSIC_ENTRY, iMusicKey)
		else:
			screen.setImageButtonAt(self.top.getNextWidgetName(), panelName, SASVisuals.InterfaceArt.SAS_EMOJI_PLAY_BUTTON, buttonX, buttonY, buttonSize, buttonSize, WidgetTypes.WIDGET_PEDIA_MAIN, SevoScreenEnums.PEDIA_MUSIC, -1)

	def placeAttitudes(self):
		if self.W_ATTITUDES <= 0:
			return

		screen = self.top.getScreen()
		self.deleteAttitudeWidgets(screen)
		# <!-- custom: add direct mood buttons in the center gap (between Favorites and Music) so clicking previews leader attitude animations without keyboard-only hotkeys. (GPT-5.3-Codex) -->
		screen.addPanel(self.ATTITUDES_PANEL_ID, "", "", False, True, self.X_ATTITUDES, self.Y_ATTITUDES, self.W_ATTITUDES, self.H_ATTITUDES, PanelStyles.PANEL_STYLE_BLUE50)

		# <!-- custom: 3 rows when this leader has era art, 2 rows otherwise. (Claude code Sonnet 4.6) -->
		leaderEraArts = []
		if SASCurrentDefines.getInt("SAS_LEADER_XML_ERA_ART_DEFS") > 0:
			leaderEraArts = self._getLeaderEraArts(self.iLeader)
		iNumRows = 2
		if leaderEraArts:
			iNumRows = 3

		iRowGap = 4
		iTopPadding = 8
		iBottomPadding = 8
		# <!-- custom: simple manual Y nudge for the two attitude/action rows as one block; increase to move both rows lower. (GPT-5.3-Codex) -->
		iVerticalNudgeY = 3
		iButtonH = (self.H_ATTITUDES - iTopPadding - iBottomPadding - iRowGap * (iNumRows - 1)) / iNumRows
		if iButtonH < 16:
			iButtonH = 16

		attitudeOrder = SAS_LEADER_ATTITUDE_PREVIEW_ORDER
		iAttitudeCount = len(attitudeOrder)
		iAttitudeSpacing = 3
		iAttitudePadding = 6
		iAttitudeButtonW = (self.W_ATTITUDES - 2 * iAttitudePadding - iAttitudeSpacing * (iAttitudeCount - 1)) / iAttitudeCount
		if iAttitudeButtonW < 16:
			iAttitudeSpacing = 2
			iAttitudePadding = 4
			iAttitudeButtonW = (self.W_ATTITUDES - 2 * iAttitudePadding - iAttitudeSpacing * (iAttitudeCount - 1)) / iAttitudeCount
		if iAttitudeButtonW < 14:
			iAttitudeButtonW = 14
		iAttitudeTotalW = iAttitudeCount * iAttitudeButtonW + (iAttitudeCount - 1) * iAttitudeSpacing
		iAttitudeX = self.X_ATTITUDES + (self.W_ATTITUDES - iAttitudeTotalW) / 2
		iAttitudeY = self.Y_ATTITUDES + iTopPadding + iVerticalNudgeY
		iSelectedEmojiSize = self.ATTITUDE_SELECTED_EMOJI_SIZE
		iUnselectedEmojiSize = self.ATTITUDE_UNSELECTED_EMOJI_SIZE

		# <!-- custom: We tested the city-screen filter-style GFC checkbox DDS route here (similar to CvMainInterface building filter buttons), but icon sizing could not be controlled independently enough in this attitude row.
		# Keeping inline <img> gives reliable per-button size control despite the minor known vertical lift side effect. (GPT-5.3-Codex) -->
		for iAttitude in attitudeOrder:
			szWidget = self.ATTITUDE_BUTTON_WIDGET_BY_ATTITUDE[iAttitude]
			if SASSessionTunables.SAS_SEVO_LEADER_ATTITUDE_EMOJI_ON > 0:
				szEmojiPath = self.attitudeSelectedEmojiPathByAttitude[iAttitude]
				iEmojiSize = iUnselectedEmojiSize
				if iAttitude == self.iSelectedAttitude:
					iEmojiSize = iSelectedEmojiSize
				szLabel = SASTextScale.imageText(szEmojiPath, iEmojiSize)
				screen.setButtonGFC(szWidget, szLabel, "", iAttitudeX, iAttitudeY, iAttitudeButtonW, iButtonH, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_LEADER_ATTITUDE, iAttitude, ButtonStyles.BUTTON_STYLE_STANDARD)
			else:
				szLabel = SASTextScale.labelText(self.getAttitudeButtonLabel(iAttitude))
				screen.setButtonGFC(szWidget, szLabel, "", iAttitudeX, iAttitudeY, iAttitudeButtonW, iButtonH, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_LEADER_ATTITUDE, iAttitude, ButtonStyles.BUTTON_STYLE_STANDARD)
			iAttitudeX += iAttitudeButtonW + iAttitudeSpacing

		iActionCount = len(SAS_LEADER_ACTION_PREVIEW_ORDER)
		iActionSpacing = 3
		iActionPadding = 6
		iActionButtonW = (self.W_ATTITUDES - 2 * iActionPadding - iActionSpacing * (iActionCount - 1)) / iActionCount
		if iActionButtonW < 16:
			iActionSpacing = 2
			iActionPadding = 4
			iActionButtonW = (self.W_ATTITUDES - 2 * iActionPadding - iActionSpacing * (iActionCount - 1)) / iActionCount
		if iActionButtonW < 14:
			iActionButtonW = 14
		iActionTotalW = iActionCount * iActionButtonW + (iActionCount - 1) * iActionSpacing
		iActionX = self.X_ATTITUDES + (self.W_ATTITUDES - iActionTotalW) / 2
		iActionY = iAttitudeY + iButtonH + iRowGap

		for iAction, szLabel in SAS_LEADER_ACTION_PREVIEW_ORDER:
			szWidget = self.ACTION_BUTTON_WIDGET_BY_ACTION[iAction]
			screen.setButtonGFC(szWidget, SASTextScale.labelText(szLabel), "", iActionX, iActionY, iActionButtonW, iButtonH, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_LEADER_ACTION, iAction, ButtonStyles.BUTTON_STYLE_STANDARD)
			iActionX += iActionButtonW + iActionSpacing

		# <!-- custom: era art preview row — only when SAS_LEADER_XML_ERA_ART_DEFS is on and this leader has era art entries. (Claude code Sonnet 4.6 + Claude code Opus 5.5) -->
		if leaderEraArts:
			self._placeEraRowAt(screen, self.X_ATTITUDES, iActionY + iButtonH + iRowGap, self.W_ATTITUDES, iButtonH, leaderEraArts, named=True)

	def deleteAttitudeWidgets(self, screen):
		screen.deleteWidget(self.ATTITUDES_PANEL_ID)
		for iAttitude in SAS_LEADER_ATTITUDE_PREVIEW_ORDER:
			screen.deleteWidget(self.ATTITUDE_BUTTON_WIDGET_BY_ATTITUDE[iAttitude])
		for iAction, _ in SAS_LEADER_ACTION_PREVIEW_ORDER:
			screen.deleteWidget(self.ACTION_BUTTON_WIDGET_BY_ACTION[iAction])
		screen.deleteWidget(self.ERA_DEFAULT_BUTTON_WIDGET)
		for iEra in xrange(gc.getNumEraInfos()):
			screen.deleteWidget(self.ERA_BUTTON_WIDGET_BY_ERA[iEra])

	def getAttitudeButtonLabel(self, iAttitude):
		szLabelLower, szLabelUpper = self.attitudeButtonLabelCache[iAttitude]
		if iAttitude == self.iSelectedAttitude:
			return szLabelUpper
		return szLabelLower

	# <!-- custom: era art helpers. (Claude code Sonnet 4.6) -->

	def _getLeaderEraArts(self, iLeader):
		# Returns [(iEra, szArtTag), ...] for eras that have art defined for this leader.
		result = []
		leaderInfo = gc.getLeaderHeadInfo(iLeader)
		for iEra in xrange(gc.getNumEraInfos()):
			szTag = leaderInfo.getEraArtDefineTag(iEra)
			if szTag:
				result.append((iEra, szTag))
		return result

	def _getEraRenderLeader(self, iLeader, iSelectedEra):
		# Returns the leader index to pass to addLeaderheadGFC for the given era selection.
		# iSelectedEra == -1 means default (no override). Otherwise finds the leader whose
		# base ArtDefineTag matches the era art tag, so the right 3D model is rendered.
		if iSelectedEra < 0:
			return iLeader
		szEraTag = gc.getLeaderHeadInfo(iLeader).getEraArtDefineTag(iSelectedEra)
		if not szEraTag:
			return iLeader
		for i in xrange(gc.getNumLeaderHeadInfos()):
			if gc.getLeaderHeadInfo(i).getArtDefineTag() == szEraTag:
				return i
		return iLeader

	def _placeEraRowAt(self, screen, iX, iY, iW, iH, leaderEraArts, named):
		# Draws default + era buttons. named=True uses stable widget IDs (for deleteAttitudeWidgets);
		# named=False uses anonymous widget names (expanded overlay, cleaned up by pediaJump).
		iSpacing = -3
		iPadding = 0
		iEraCount = 1 + len(leaderEraArts)  # 1 for default button
		iButtonW = (iW - 2 * iPadding - iSpacing * (iEraCount - 1)) / iEraCount
		if iButtonW < 14:
			iButtonW = 14
		iTotalW = iEraCount * iButtonW + iSpacing * (iEraCount - 1)
		iDrawX = iX + (iW - iTotalW) / 2

		if self.iSelectedEra < 0:
			szDefaultLabel = SASTextScale.imageText(SASVisuals.InterfaceArt.SAS_EMOJI_LOCKED_2, self.ERA_ICON_SIZE)
		else:
			szDefaultLabel = SASTextScale.labelText(u"d")
		if named:
			szDefaultWidget = self.ERA_DEFAULT_BUTTON_WIDGET
		else:
			szDefaultWidget = self.top.getNextWidgetName()
		screen.setButtonGFC(szDefaultWidget, szDefaultLabel, "", iDrawX, iY, iButtonW, iH, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_LEADER_ERA, -1, ButtonStyles.BUTTON_STYLE_STANDARD)
		iDrawX += iButtonW + iSpacing

		for iEra, _ in leaderEraArts:
			if self.iSelectedEra == iEra:
				szEraLabel = SASTextScale.imageText(self.eraIconPathByEra[iEra], self.ERA_ICON_SIZE)
			else:
				szEraLabel = SASTextScale.labelText(u"%d" % iEra)
			if named:
				szEraWidget = self.ERA_BUTTON_WIDGET_BY_ERA[iEra]
			else:
				szEraWidget = self.top.getNextWidgetName()
			screen.setButtonGFC(szEraWidget, szEraLabel, "", iDrawX, iY, iButtonW, iH, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_LEADER_ERA, iEra, ButtonStyles.BUTTON_STYLE_STANDARD)
			iDrawX += iButtonW + iSpacing

	def applyLeaderEra(self, iEra):
		# iEra == -1 resets to default art; otherwise selects that era's art.
		self.iSelectedEra = iEra
		if self.bContentExpanded:
			self.top.pediaJump(self.top.iCategory, self.top.iItem, False, False)
			return 1
		self.refreshLeaderheadWidget()
		self.placeAttitudes()
		return 1

	def refreshLeaderheadWidget(self):
		if self.iLeader < 0:
			return 0
		screen = self.top.getScreen()
		screen.deleteWidget(self.leaderWidget)
		iRenderLeader = self._getEraRenderLeader(self.iLeader, self.iSelectedEra)
		screen.addLeaderheadGFC(self.leaderWidget, iRenderLeader, self.iSelectedAttitude, self.X_LEADERHEAD, self.Y_LEADERHEAD, self.W_LEADERHEAD, self.H_LEADERHEAD, WidgetTypes.WIDGET_GENERAL, -1, -1)
		return 1

	def setHistoryExpanded(self, bExpanded):
		self.bHistoryExpanded = bExpanded

	def setContentExpanded(self, bExpanded):
		self.bContentExpanded = bExpanded

	def _drawAttitudeRowAt(self, screen, iX, iY, iW, iH):
		# <!-- custom: draws attitude+action (+ optional era) buttons in the expanded overlay right column.
		# iW and iH are fixed by the helper (191x100), so no need for the dynamic fallback resizing that placeAttitudes uses for variable screen widths. (Claude code Sonnet 4.6) -->
		iSpacing = 3
		iPadding = 6
		leaderEraArts = []
		if SASCurrentDefines.getInt("SAS_LEADER_XML_ERA_ART_DEFS") > 0:
			leaderEraArts = self._getLeaderEraArts(self.iLeader)
		iNumRows = 2
		if leaderEraArts:
			iNumRows = 3
		iButtonH = (iH - 20 - 4 * (iNumRows - 2)) / iNumRows
		iAttitudeY = iY + 11

		iAttitudeCount = len(SAS_LEADER_ATTITUDE_PREVIEW_ORDER)
		iAttitudeButtonW = (iW - 2 * iPadding - iSpacing * (iAttitudeCount - 1)) / iAttitudeCount
		iAttitudeX = iX + (iW - (iAttitudeCount * iAttitudeButtonW + (iAttitudeCount - 1) * iSpacing)) / 2

		for iAttitude in SAS_LEADER_ATTITUDE_PREVIEW_ORDER:
			if SASSessionTunables.SAS_SEVO_LEADER_ATTITUDE_EMOJI_ON > 0:
				iEmojiSize = self.ATTITUDE_UNSELECTED_EMOJI_SIZE
				if iAttitude == self.iSelectedAttitude:
					iEmojiSize = self.ATTITUDE_SELECTED_EMOJI_SIZE
				szLabel = SASTextScale.imageText(self.attitudeSelectedEmojiPathByAttitude[iAttitude], iEmojiSize)
			else:
				szLabel = SASTextScale.labelText(self.getAttitudeButtonLabel(iAttitude))
			screen.setButtonGFC(self.top.getNextWidgetName(), szLabel, "", iAttitudeX, iAttitudeY, iAttitudeButtonW, iButtonH, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_LEADER_ATTITUDE, iAttitude, ButtonStyles.BUTTON_STYLE_STANDARD)
			iAttitudeX += iAttitudeButtonW + iSpacing

		iActionCount = len(SAS_LEADER_ACTION_PREVIEW_ORDER)
		iActionButtonW = (iW - 2 * iPadding - iSpacing * (iActionCount - 1)) / iActionCount
		iActionX = iX + (iW - (iActionCount * iActionButtonW + (iActionCount - 1) * iSpacing)) / 2
		iActionY = iAttitudeY + iButtonH + 4

		for iAction, szLabel in SAS_LEADER_ACTION_PREVIEW_ORDER:
			screen.setButtonGFC(self.top.getNextWidgetName(), SASTextScale.labelText(szLabel), "", iActionX, iActionY, iActionButtonW, iButtonH, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_LEADER_ACTION, iAction, ButtonStyles.BUTTON_STYLE_STANDARD)
			iActionX += iActionButtonW + iSpacing

		if leaderEraArts:
			self._placeEraRowAt(screen, iX, iActionY + iButtonH + 4, iW, iButtonH, leaderEraArts, named=False)

	def placeHistory(self):
		screen = self.top.getScreen()
		# <!-- custom: use normalizeLabelText here because many leader Civilopedia entries already include embedded <font=...> tags; simple labelText then leaves text at legacy small size instead of applying SAS upscaling. (Claude code Sonnet 4.6 + GPT-5.3-Codex) -->
		szText = SASTextScale.normalizeLabelText(gc.getLeaderHeadInfo(self.iLeader).getCivilopedia())
		szTitle = u""
		draw_expandable_text_panel(screen, self.top, szTitle, self.X_HISTORY, self.Y_HISTORY, self.W_HISTORY, self.H_HISTORY, szText, self.bHistoryExpanded, SAS_MAGIC_PEDIA_PYTHON_HISTORY_EXPAND)
	# <!-- custom: logo / flag of the civ -->
	def placeCiv(self):
		screen = self.top.getScreen()
		for iCiv in xrange(gc.getNumCivilizationInfos()):
			civ = gc.getCivilizationInfo(iCiv)
			if civ.isLeaders(self.iLeader):
				screen.setImageButton(self.top.getNextWidgetName(), civ.getButton(), self.X_CIV, self.Y_CIV, self.W_CIV, self.H_CIV, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV, iCiv, 1)

	# advc.001 (from Taurus): Static for use by SevoPediaMain; body cut from placeTraits.
	@staticmethod
	def getCiv(iLeader):
		iNumCivs = 0
		for iCiv in xrange(gc.getNumCivilizationInfos()):
			if gc.getCivilizationInfo(iCiv).isLeaders(iLeader):
				iNumCivs += 1
				iLeaderCiv = iCiv
		# <advc.001> (No functional change here)
		if iNumCivs != 1:
			return -1
		return iLeaderCiv # </advc.001>

	def placeTraits(self):
		screen = self.top.getScreen()
		panelName = self.top.getNextWidgetName()
		# <!-- custom: no header for more compact and prettier display -->
		screen.addPanel(panelName, localText.getText("TXT_KEY_PEDIA_LEADER_TRAITS", ()), "", True, False, self.X_TRAITS, self.Y_TRAITS, self.W_TRAITS, self.H_TRAITS, PanelStyles.PANEL_STYLE_BLUE50)
		listName = self.top.getNextWidgetName()
		# advc.001: Civ search moved into a static method
		szSpecialText = CyGameTextMgr().parseLeaderTraits(self.iLeader, SevoPediaLeader.getCiv(self.iLeader), False, True)
		szSpecialText = szSpecialText[1:]

		# <!-- custom: add trait icons by replacing the trait header text once per leader trait (linked or plain); avoids per-line scans and keeps only traits the leader actually has. (GPT-5.2-Codex) -->
		if SASSessionTunables.SAS_SEVO_LEADER_TRAITS_SHOW_ICONS > 0:
			leader = gc.getLeaderHeadInfo(self.iLeader)
			for iTrait in xrange(gc.getNumTraitInfos()):
				if leader.hasTrait(iTrait):
					traitDesc = gc.getTraitInfo(iTrait).getDescription()
					traitLink = make_pedia_link(traitDesc)
					traitIcon = SASVisuals.Trait.getIcon(iTrait)
					# <!-- custom: prefer replacing the linked trait label; if traits are plain text, replace the first matching trait name only. (GPT-5.2-Codex) -->
					szReplaced = szSpecialText.replace(traitLink, traitIcon + u" " + traitLink)
					if szReplaced == szSpecialText:
						szSpecialText = szSpecialText.replace(traitDesc, traitIcon + u" " + traitDesc, 1)
					else:
						szSpecialText = szReplaced

		# <!-- custom: reduce top padding now that the traits header is removed (GPT-5.2-Codex).
		# Was headerExtraHeight 30 -->
		headerExtraHeight = 10
		screen.addMultilineText(listName, SASTextScale.normalizeLabelText(szSpecialText), self.X_TRAITS + 5, self.Y_TRAITS + headerExtraHeight, self.W_TRAITS - 10, self.H_TRAITS - headerExtraHeight - 5, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)

	def getXAIPanelCoordinate(self, tableId):
		return self.X_AI_PERSONALITY - tableId * self.W_AI_PERSONALITY - tableId * LARGE_MARGIN

	def getAIPersonalityLeftX(self):
		return self.getXAIPanelCoordinate(self.N_AI_TABLE_NUM - 1)

	def setupAIPanel(self, screen, txtKey, xPanel):
		panelName = self.top.getNextWidgetName()
		screen.addPanel(panelName, localText.getText(txtKey, ()),"", True, True, xPanel, self.Y_AI_PERSONALITY, self.W_AI_PERSONALITY, self.H_AI_PERSONALITY, PanelStyles.PANEL_STYLE_BLUE50)

	def fillAITableRow(self, screen, label, value, scale, xLabel, xValue, xScale, y):
		labelText = SASTextScale.labelText(label)
		valueText = SASTextScale.applyFontTag(u"%d" % value, SASTextScale.sasFontTagLabel.bold)
		scaleText = SASTextScale.labelText(scale)

		screen.setText(self.top.getNextWidgetName(), "", labelText, CvUtil.FONT_LEFT_JUSTIFY, xLabel, y, 0, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.setText(self.top.getNextWidgetName(), "", valueText, CvUtil.FONT_LEFT_JUSTIFY, xValue, y, 0, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.setText(self.top.getNextWidgetName(), "", scaleText, CvUtil.FONT_LEFT_JUSTIFY, xScale, y, 0, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

	def renderAICategories(self, screen, ai_categories, xPanel, yPanel, leader_info_cached):
		xLabel = xPanel + self.W_AI_LEFT_SIDE_PADDING
		xValue = xLabel + self.W_AI_LABEL
		xScale = xValue + self.W_AI_VALUE
		y = yPanel + self.H_AI_UPPER_PADDING

		for ai_category in ai_categories:
			ai_category_header_line, ai_category_x_offset, ai_category_key_order = ai_category

			# AI Category Header Line
			if ai_category_header_line is not None:
				xOffsetButton = xLabel + ai_category_x_offset
				screen.setText(self.top.getNextWidgetName(), "", SASTextScale.applyFontTag(ai_category_header_line, SASTextScale.sasFontTagLabel.bold), CvUtil.FONT_LEFT_JUSTIFY, xOffsetButton, y, 0, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
				y += self.H_AI_LINE_HEIGHT

			# <!-- custom: AI Category items in their predefined order -->
			for key in ai_category_key_order:
				label, norm_value, scale = leader_info_cached[key]
				self.fillAITableRow(screen, label, norm_value, scale, xLabel, xValue, xScale, y)
				y += self.H_AI_LINE_HEIGHT

			# <!-- custom: space for next ai_category if any are there (else still space but not used more efficient this way i think i mean than rechecking each time and we have some tables that overflow vertically too so maybe fine this way too if not broken in this case i mean maybe -->
			y += self.H_AI_CATEGORY_SPACING

	# <!-- custom: build categories once at init using runtime resolution (Y), with named category variables so layout tuning stays readable. (GPT-5.3-Codex) -->
	# <!-- custom: bExpanded returns every category in one reading order, with every row, for the expanded panel, which has the room the three columns lack. (Claude code Opus 5.5) -->
	def buildAICategoriesForCurrentResolution(self, iScreenHeight, bExpanded=False):
		def get_header_text(header_key_or_text):
			if header_key_or_text is None:
				return None
			if header_key_or_text.startswith("TXT_KEY_"):
				return localText.getText(header_key_or_text, ())
			return header_key_or_text

		# <!-- custom: Fixed AI-category art is resolved once by SASVisuals; this formatter accepts the cached path rather than carrying raw SAS-owned ArtDefine keys through UI code. (ChatGPT-5.6-Sol) -->
		def get_ai_category(szIconButtonPath, header_key_or_text, ai_category_key_order):
			if header_key_or_text is None:
				ai_category_header_line = None
				ai_category_x_offset = 0
			else:
				header_text = get_header_text(header_key_or_text)
				if SASSessionTunables.SAS_SEVO_LEADER_AI_EMOJI_ON > 0 and szIconButtonPath:
					button_size = 16
					line_button_txt = u"<img=%s size=%s></img>" % (szIconButtonPath, str(button_size))
					ai_category_header_line = u"%s %s" % (line_button_txt, header_text)
					# <!-- custom: keep a small negative header offset so emoji+title rows align with table body and waste less horizontal room. (GPT-5.3-Codex) -->
					ai_category_x_offset = -7
				else:
					ai_category_header_line = header_text
					ai_category_x_offset = 0
			return (ai_category_header_line, ai_category_x_offset, ai_category_key_order)

		def build_memory_order(positive_negative, affection_resentment, suffixes):
			return tuple("iAggregated%sMemory%s%s" % (positive_negative, suffix, affection_resentment) for suffix in suffixes)

		# <!-- custom: Each category is declared once in its natural grouping, by what its rows mean, which the expanded panel shows as is; the three columns then apply COMPACT_ALTERATIONS and the hidden row below, each made for room, so every compromise is listed in one place with its reason.
		# Before, the three columns' compromises were the categories themselves, and the expanded panel restated three of them; the user suggested deriving one from the other (2026-12-05). See KI#1125. (Claude code Opus 5.5) -->
		positive_memory_suffixes = ("GiveHelp", "AcceptDemand", "AcceptedReligion", "AcceptedCivic", "AcceptedJoinWar", "AcceptedStopTrading", "VotedForUs", "EventGoodToUs", "LiberatedCities", "Independence", "TradedTechToUs")
		negative_memory_suffixes = ["DeclaredWar", "DeclaredWarOnFriend", "HiredWarAlly", "NukedUs", "NukedFriend", "RazedCity", "RazedHolyCity", "SpyCaught", "RefusedHelp", "RejectedDemand", "DeniedReligion", "DeniedCivic", "DeniedJoinWar", "DeniedStopTrading", "StoppedTrading", "HiredTradeEmbargo", "MadeDemand", "VotedAgainstUs", "EventBadToUs", "CancelledVassalAgreement", "DeclaredWarRecent", "ReceivedTechFromAny", "MadeDemandRecent", "CancelledOpenBorders", "StoppedTradingRecent", "CancelledDefensivePact"]
		core_personality_keys = ["getBaseAttitude", "getBasePeaceWeight", "getPeaceWeightRand", "getWarmongerRespect", "getCloseBordersAttitudeChange"]
		war_strategy_keys = ["getMaxWarRand", "getMaxWarNearbyPowerRatio", "getMaxWarDistantPowerRatio", "getMaxWarMinAdjacentLandPercent", "getLimitedWarRand", "getLimitedWarPowerRatio", "getBaseAttackOddsChange", "getAttackOddsChangeRand", "getRazeCityProb", "getDemandRebukedSneakProb", "getDemandRebukedWarProb", "getDogpileWarRand", "getDeclareWarTradeRand", "getVassalPowerModifier", "getRefuseToTalkWarThreshold", "getMakePeaceRand"]
		# <!-- custom: Each ACL (attitude change limit) beside its AC and AD, as the user pointed out once the expanded panel showed the three columns' compromises; the worse and better rank ACs join them too, as the user then suggested, being attitude changes as well. See KI#1125. (Claude code Opus 5.5) -->
		attitude_changes_keys = ["getSameReligionAttitudeChange", "getSameReligionAttitudeDivisor", "getSameReligionAttitudeChangeLimit", "getDifferentReligionAttitudeChange", "getDifferentReligionAttitudeDivisor", "getDifferentReligionAttitudeChangeLimit", "getFavoriteCivicAttitudeChange", "getFavoriteCivicAttitudeDivisor", "getFavoriteCivicAttitudeChangeLimit", "getWorseRankDifferenceAttitudeChange", "getBetterRankDifferenceAttitudeChange", "getLostWarAttitudeChange", "getAtWarAttitudeDivisor", "getAtWarAttitudeChangeLimit", "getAtPeaceAttitudeDivisor", "getAtPeaceAttitudeChangeLimit", "getShareWarAttitudeChange", "getShareWarAttitudeDivisor", "getShareWarAttitudeChangeLimit", "getBonusTradeAttitudeDivisor", "getBonusTradeAttitudeChangeLimit", "getOpenBordersAttitudeDivisor", "getOpenBordersAttitudeChangeLimit", "getDefensivePactAttitudeDivisor", "getDefensivePactAttitudeChangeLimit"]

		# <!-- custom: The alterations belong to the three columns alone: the expanded panel shows the natural grouping as is, in its own column order, and SAS_SEVO_LEADER_AI_NATURAL_GROUPS_ON shows it in the three columns too, for players with the room who prefer it. (Claude code Opus 5.5) -->
		if not bExpanded and SASSessionTunables.SAS_SEVO_LEADER_AI_NATURAL_GROUPS_ON <= 0:
			# <!-- custom: COMPACT_ALTERATIONS: the rows the three columns move out of Attitude Changes, each (key, category moved to, key it follows or None for the end), applied in order. (Claude code Opus 5.5) -->
			# <!-- custom: ACL limits stay in core_personality intentionally; thematic purity is secondary to keeping this column compact/readable on constrained widths. (GPT-5.3-Codex) -->
			# <!-- custom: keep ShareWar ACL in war_strategy so war heuristics remain visible together instead of introducing another micro-section. (GPT-5.3-Codex) -->
			COMPACT_ALTERATIONS = (("getWorseRankDifferenceAttitudeChange", core_personality_keys, "getPeaceWeightRand"), ("getBetterRankDifferenceAttitudeChange", core_personality_keys, "getWorseRankDifferenceAttitudeChange"), ("getSameReligionAttitudeChangeLimit", core_personality_keys, None), ("getDifferentReligionAttitudeChangeLimit", core_personality_keys, None), ("getFavoriteCivicAttitudeChangeLimit", core_personality_keys, None), ("getShareWarAttitudeChangeLimit", war_strategy_keys, "getDeclareWarTradeRand"))
			for (szKey, target_keys, szAfterKey) in COMPACT_ALTERATIONS:
				attitude_changes_keys.remove(szKey)
				if szAfterKey is None:
					target_keys.append(szKey)
				else:
					target_keys.insert(target_keys.index(szAfterKey) + 1, szKey)
			# <!-- custom: Below 1440p, keep "StoppedTradingRecent" hidden (lower-priority tail field) to avoid overflow in tighter panel layouts; an older version of this comment said "at 1080p/1440p", but the code always kept it at 1440p, as Codex noted.
			# The expanded panel shows it at any resolution, as its columns have the room. See KI#1125. (GPT-5.3-Codex + Claude code Opus 5.5 + GPT-6.2-Sol) -->
			if iScreenHeight < 1440:
				negative_memory_suffixes.remove("StoppedTradingRecent")

		positive_memory_affections_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_RED_HEART, "TXT_KEY_LEADER_AI_PANEL_POSITIVE_MEMORY_AFFECTIONS", build_memory_order("Positive", "Affection", positive_memory_suffixes))
		negative_memory_resentments_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_SKULL, "TXT_KEY_LEADER_AI_PANEL_NEGATIVE_MEMORY_RESENTMENTS", build_memory_order("Negative", "Resentment", negative_memory_suffixes))
		contact_offer_probabilities_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_DOVE, "TXT_KEY_LEADER_AI_PANEL_CONTACT_OFFER_PROBABILITIES", ("iAggregatedContactProbPeaceTreaty", "iAggregatedContactProbOpenBorders", "iAggregatedContactProbTradeMap", "iAggregatedContactProbTradeTech", "iAggregatedContactProbTradeBonus", "iAggregatedContactProbGiveHelp", "iAggregatedContactProbDefensivePact", "iAggregatedContactProbPermanentAlliance"))
		contact_demand_probabilities_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_MEGAPHONE, "TXT_KEY_LEADER_AI_PANEL_CONTACT_DEMAND_PROBABILITIES", ("iAggregatedContactProbReligionPressure", "iAggregatedContactProbCivicPressure", "iAggregatedContactProbStopTrading", "iAggregatedContactProbDemandTribute", "iAggregatedContactProbAskForHelp", "iAggregatedContactProbJoinWar"))
		refusal_thresholds_offer_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_NO_ENTRY, "TXT_KEY_LEADER_AI_PANEL_REFUSAL_THRESHOLDS_OFFER", ("getOpenBordersRefuseAttitudeThreshold", "getMapRefuseAttitudeThreshold", "getTechRefuseAttitudeThreshold", "getStrategicBonusRefuseAttitudeThreshold", "getHappinessBonusRefuseAttitudeThreshold", "getHealthBonusRefuseAttitudeThreshold", "getNoGiveHelpAttitudeThreshold", "getDefensivePactRefuseAttitudeThreshold"))
		# <!-- custom: higher threshold means harder to convince, so refusal_thresholds_demand sits in demand-refusal section with the other attitude gates. (GPT-5.3-Codex) -->
		refusal_thresholds_demand_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_AXE, "TXT_KEY_LEADER_AI_PANEL_REFUSAL_THRESHOLDS_DEMAND", ("getConvertReligionRefuseAttitudeThreshold", "getAdoptCivicRefuseAttitudeThreshold", "getDeclareWarRefuseAttitudeThreshold", "getDeclareWarThemRefuseAttitudeThreshold", "getStopTradingRefuseAttitudeThreshold", "getStopTradingThemRefuseAttitudeThreshold", "getDemandTributeAttitudeThreshold", "getCityRefuseAttitudeThreshold", "getNativeCityRefuseAttitudeThreshold", "getVassalRefuseAttitudeThreshold"))
		no_war_at_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_HERB, "TXT_KEY_LEADER_AI_PANEL_NO_WAR_AT", ("iNoWarAttitudeProbFurious", "iNoWarAttitudeProbAnnoyed", "iNoWarAttitudeProbCautious", "iNoWarAttitudeProbPleased", "iNoWarAttitudeProbFriendly"))
		attitude_changes_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_CHART_DECREASING, "TXT_KEY_LEADER_AI_PANEL_ATTITUDE_CHANGES", tuple(attitude_changes_keys))
		misc_modifiers_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_WRENCH, "TXT_KEY_LEADER_AI_PANEL_MISC_MODIFIERS", ("getFreedomAppreciation",))
		core_personality_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_BRAIN, "TXT_KEY_LEADER_AI_PANEL_CORE_PERSONALITY", tuple(core_personality_keys))
		victory_weights_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_TROPHY, "TXT_KEY_LEADER_AI_PANEL_BBAI_VICTORY_WEIGHTS", ("getConquestVictoryWeight", "getDominationVictoryWeight", "getCultureVictoryWeight", "getDiplomacyVictoryWeight", "getSpaceVictoryWeight"))
		flavors_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_GEAR, "TXT_KEY_LEADER_AI_PANEL_FLAVORS", ("iFlavorMilitary", "iFlavorReligion", "iFlavorProduction", "iFlavorGold", "iFlavorScience", "iFlavorCulture", "iFlavorGrowth", "iFlavorEspionage"))
		war_strategy_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_CROSSED_SWORDS, "TXT_KEY_LEADER_AI_PANEL_WAR_STRATEGY", tuple(war_strategy_keys))
		economic_preferences_category = get_ai_category(SASVisuals.InterfaceArt.SAS_EMOJI_MONEY_BAG, "TXT_KEY_LEADER_AI_PANEL_ECONOMIC_PREFERENCES", ("getMaxGoldTradePercent", "getMaxGoldPerTurnTradePercent", "getTechTradeKnownPercent", "getNoTechTradeThreshold", "getBuildUnitProb", "getWonderConstructRand", "getEspionageWeight"))

		if bExpanded:
			# <!-- custom: The expanded reading order gives a column per theme, with the rows spread as evenly as the themes allow, as the user suggested on seeing it (2026-12-05); each AI_EXPANDED_COLUMN_BREAK starts a new column, and the columns hold 29, 33, 26, 28 and 39 lines with their headers.
			# The first holds the leader's own traits, with Economic Preferences under Core Personality, and the second War Strategy with the contact probabilities, which include the demands for tribute and to join a war.
			# The third holds the attitudes a leader refuses at, No War At beside the offer and demand thresholds, the fourth Attitude Changes, and the last the positive and negative memories together, which fill a column at 1920 x 1080.
			# Read left to right, the columns follow a diplomatic sequence, as the user noted: who the leader is, then how the leader seeks contact and war, the stance taken toward a contact, the reaction to it in attitude, and the memory that reaction leaves. See KI#1125. (Claude code Opus 5.5) -->
			return (core_personality_category, economic_preferences_category, victory_weights_category, flavors_category, AI_EXPANDED_COLUMN_BREAK, war_strategy_category, contact_offer_probabilities_category, contact_demand_probabilities_category, AI_EXPANDED_COLUMN_BREAK, no_war_at_category, refusal_thresholds_offer_category, refusal_thresholds_demand_category, AI_EXPANDED_COLUMN_BREAK, attitude_changes_category, misc_modifiers_category, AI_EXPANDED_COLUMN_BREAK, positive_memory_affections_category, negative_memory_resentments_category)

		# <!-- custom: The three columns still overflow the page's bottom at 1080p, by design; the expanded panel is where every category shows in full. See KI#1125. (Claude code Opus 5.5) -->
		if iScreenHeight >= 1440:
			# <!-- custom: at 1440p and above, move "No War At" to the left column so the middle column can fully show ACL-heavy rows. (GPT-5.3-Codex) -->
			middle_categories = (contact_offer_probabilities_category, contact_demand_probabilities_category, refusal_thresholds_offer_category, refusal_thresholds_demand_category, attitude_changes_category, misc_modifiers_category)
			left_categories = (core_personality_category, victory_weights_category, flavors_category, war_strategy_category, no_war_at_category)
		else:
			# <!-- custom: below 1440p, keep "No War At" in middle to preserve the tighter legacy ordering. (GPT-5.3-Codex) -->
			middle_categories = (contact_offer_probabilities_category, contact_demand_probabilities_category, refusal_thresholds_offer_category, refusal_thresholds_demand_category, no_war_at_category, attitude_changes_category, misc_modifiers_category)
			left_categories = (core_personality_category, victory_weights_category, flavors_category, war_strategy_category)

		right_categories = (economic_preferences_category, positive_memory_affections_category, negative_memory_resentments_category)

		return right_categories, middle_categories, left_categories

	# <!-- custom: Packs the categories into columns of iColumnH pixels, as rendered by renderAICategories: a category that does not fit below the last one starts a new column, and one taller than a whole column goes on in the next without its header.
	# Returns a list of columns, each a list of (header line, x offset, keys) as the categories are; AI_EXPANDED_COLUMN_BREAK in the list starts a new column. (Claude code Opus 5.5) -->
	def packAICategoriesInColumns(self, ai_categories, iColumnH):
		columns = [[]]
		iUsed = 0
		for ai_category in ai_categories:
			if ai_category is AI_EXPANDED_COLUMN_BREAK:
				if iUsed > 0:
					columns.append([])
					iUsed = 0
				continue
			(header_line, x_offset, key_order) = ai_category
			iHeaderH = 0
			if header_line is not None:
				iHeaderH = self.H_AI_LINE_HEIGHT
			if iUsed > 0 and iUsed + iHeaderH + len(key_order) * self.H_AI_LINE_HEIGHT > iColumnH:
				columns.append([])
				iUsed = 0
			remaining = tuple(key_order)
			while len(remaining) > 0:
				iRowsFit = (iColumnH - iUsed - iHeaderH) / self.H_AI_LINE_HEIGHT
				if iRowsFit < 1:
					if iUsed == 0:
						raise ValueError("AI Personality column of %d px holds no row" % iColumnH)
					columns.append([])
					iUsed = 0
					continue
				chunk = remaining[:iRowsFit]
				remaining = remaining[iRowsFit:]
				columns[-1].append((header_line, x_offset, chunk))
				iUsed += iHeaderH + len(chunk) * self.H_AI_LINE_HEIGHT + self.H_AI_CATEGORY_SPACING
				header_line = None
				iHeaderH = 0
		return columns

	# <!-- custom: The expanded panel covers the page as the other EXPANDs do, with one blue column per packed column.
	# The three columns run past the page's bottom by design at 1080p, and leave a row out below 1440p, Stopped Trading (Recent); here every row is shown with none past the bottom. See KI#1125. (Claude code Opus 5.5) -->
	def placeAIPersonalityExpanded(self, iLeader):
		screen = self.top.getScreen()
		iOverlayY = self.top.Y_PEDIA_PAGE
		iOverlayH = self.top.B_PEDIA_PAGE - self.top.Y_PEDIA_PAGE
		iColumnY = iOverlayY + 40
		iColumnPanelH = iOverlayY + iOverlayH - 10 - iColumnY
		iColumnH = iColumnPanelH - self.H_AI_UPPER_PADDING - 5
		columns = self.packAICategoriesInColumns(self.aiExpandedCategories, iColumnH)
		iNumColumns = len(columns)
		# <!-- custom: The panel covers the page, beside the category and leader lists, so leaders can be browsed while it is open; when its columns would not fit there with AI_EXPANDED_MIN_GAP between them, it covers the lists too, the item bar trick taken further.
		# At 1920 x 1080 with the label font 4, the five columns are 353 px wide, their width grown with the font, and ran past the window's right edge even with no gap, the fifth half cut off; over the lists they fit (2026-12-05). (Claude code Opus 5.5) -->
		iOverlayX = self.top.X_PEDIA_PAGE
		if iNumColumns * self.W_AI_PERSONALITY + (iNumColumns - 1) * AI_EXPANDED_MIN_GAP > self.top.R_PEDIA_PAGE - iOverlayX - 20:
			iOverlayX = self.top.X_CATEGORIES + 10
		iOverlayW = self.top.R_PEDIA_PAGE - iOverlayX
		iCloseButtonW = 85
		screen.addDDSGFC(self.top.getNextWidgetName(), SASVisuals.InterfaceArt.SCREEN_BG_OPAQUE, iOverlayX, iOverlayY, iOverlayW, iOverlayH, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.addPanel(self.top.getNextWidgetName(), gc.getLeaderHeadInfo(iLeader).getDescription(), "", True, True, iOverlayX, iOverlayY, iOverlayW, iOverlayH, PanelStyles.PANEL_STYLE_MAIN)
		screen.setButtonGFC(self.top.getNextWidgetName(), SASTextScale.labelText(u"CLOSE"), "", iOverlayX + iOverlayW - (iCloseButtonW + 10), iOverlayY + EXPANDED_OVERLAY_CLOSE_BUTTON_Y_OFFSET, iCloseButtonW, 26, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_LEADER_AI_EXPAND, 0, ButtonStyles.BUTTON_STYLE_STANDARD)
		# <!-- custom: The gap between columns narrows when they need it: at 1920 x 1080 the five columns, 300 px each, have 1536 px, so LARGE_MARGIN's 20 px gaps pushed the fifth past the window's right edge, cutting its values, and 9 px gaps fit them (2026-12-05).
		# With more columns than even the lists' room allows, the last ones still run past the right edge; below 1920 x 1080, which is not supported, Codex counted nine columns at 1280 x 720. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		iGap = LARGE_MARGIN
		iAvailableW = iOverlayW - 20
		if iNumColumns > 1 and iNumColumns * self.W_AI_PERSONALITY + (iNumColumns - 1) * iGap > iAvailableW:
			iGap = max(0, (iAvailableW - iNumColumns * self.W_AI_PERSONALITY) / (iNumColumns - 1))
		# <!-- custom: Centred when the columns leave width over, as at 2560 x 1440, where they sat at the left with about 550 px empty on the right (2026-12-05). (Claude code Opus 5.5) -->
		iBlockW = iNumColumns * self.W_AI_PERSONALITY + (iNumColumns - 1) * iGap
		iFirstX = iOverlayX + 10 + max(0, (iAvailableW - iBlockW) / 2)
		leader_info_cached = LEADERS_INFO_CACHED[iLeader]
		for iColumn in xrange(iNumColumns):
			xColumn = iFirstX + iColumn * (self.W_AI_PERSONALITY + iGap)
			screen.addPanel(self.top.getNextWidgetName(), u"", "", True, True, xColumn, iColumnY, self.W_AI_PERSONALITY, iColumnPanelH, PanelStyles.PANEL_STYLE_BLUE50)
			self.renderAICategories(screen, columns[iColumn], xColumn, iColumnY, leader_info_cached)
		self.placeAIExpandedLeaderPanels(screen, iLeader, columns, iFirstX, iGap, iColumnY, iColumnPanelH, iColumnH)

	# <!-- custom: Puts the leader's civilization, traits and favourite civic and religion, with the Sevopedia's own hovers and links, in the free height below the columns, a little of the leader page kept while the panel covers it, as the user suggested (2026-12-05), so a player need not go back and forth, and a screenshot of it gives the leader at a glance.
	# As the user then suggested, they go in a horizontal band across the run of columns from the left with room for it, which at 1920 x 1080 is the first four, the memories filling the fifth.
	# A first single strip packed all four parts into two columns' width, which the user found too compact for four free columns, so with four or more each part gets its own panel under its own column; with two or three they share one strip, and with fewer they stack in the column with the most room, each part drawn only if it fits. See KI#1125. (Claude code Opus 5.5) -->
	def placeAIExpandedLeaderPanels(self, screen, iLeader, columns, iFirstX, iGap, iColumnY, iColumnPanelH, iColumnH):
		free_heights = []
		for column in columns:
			iUsedH = 0
			for (header_line, x_offset, key_order) in column:
				if header_line is not None:
					iUsedH += self.H_AI_LINE_HEIGHT
				iUsedH += len(key_order) * self.H_AI_LINE_HEIGHT + self.H_AI_CATEGORY_SPACING
			free_heights.append(iColumnH - iUsedH)
		info = gc.getLeaderHeadInfo(iLeader)
		civs = []
		for iCiv in xrange(gc.getNumCivilizationInfos()):
			if gc.getCivilizationInfo(iCiv).isLeaders(iLeader):
				civs.append((gc.getCivilizationInfo(iCiv).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV, iCiv, 1))
		# <!-- custom: Traits have no button art, getButton() giving None, so a first version attaching their buttons stopped the page's drawing there, before its Legend link; they are drawn as their icon and name instead, as the leader page's Traits panel shows them, keeping the trait widget's hover and link (2026-12-05). (Claude code Opus 5.5) -->
		traits = [iTrait for iTrait in xrange(gc.getNumTraitInfos()) if info.hasTrait(iTrait)]
		favorite_civics = []
		if info.getFavoriteCivic() > -1:
			favorite_civics.append((gc.getCivicInfo(info.getFavoriteCivic()).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, info.getFavoriteCivic(), 1))
		favorite_religions = []
		if info.getFavoriteReligion() > -1:
			favorite_religions.append((gc.getReligionInfo(info.getFavoriteReligion()).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_RELIGION, info.getFavoriteReligion(), 1))
		# <!-- custom: The four-panel layout keeps Favorite Civic and Favorite Religion apart, so a leader without a favorite religion, 8 of the 55 such as Brennus, shows None there at a glance, which a merged Favorites panel would hide.
		# The leader page keeps them merged: every leader has a favorite civic, so a lone button there still means no favorite religion.
		# The leader page's Music panel stays out, as the user and Claude agreed: the soundtrack is neither part of the AI's personality, which the expanded panel shows, nor of its strategy, so it is of low value beside the favorites (2026-12-05). (Claude code Opus 5.5) -->
		favorites = favorite_civics + favorite_religions
		iPanelH = NON_MULTILIST_PANEL_STANDARD_HEIGHT
		iPanelBottom = iColumnY + iColumnPanelH - SMALL_MARGIN
		iRun = 0
		while iRun < len(free_heights) and free_heights[iRun] >= iPanelH + SMALL_MARGIN:
			iRun += 1
		iPartW = self.W_AI_PERSONALITY - 2 * SMALL_MARGIN
		iPartTop = iPanelBottom - iPanelH
		if iRun >= 4:
			xParts = [iFirstX + iColumn * (self.W_AI_PERSONALITY + iGap) + SMALL_MARGIN for iColumn in xrange(4)]
			place_image_button_panel(screen, self.top, localText.getText("TXT_KEY_PEDIA_SAS_LEADER_CIV", ()), xParts[0], iPartTop, iPartW, iPanelH, civs, ICON_PANEL_NO_NONE_TEXT)
			screen.addPanel(self.top.getNextWidgetName(), localText.getText("TXT_KEY_PEDIA_SAS_LEADER_TRAITS", ()), "", False, True, xParts[1], iPartTop, iPartW, iPanelH, PanelStyles.PANEL_STYLE_BLUE50)
			for iIndex in xrange(len(traits)):
				szTrait = SASTextScale.labelText(SASVisuals.Trait.getIcon(traits[iIndex]) + u" " + gc.getTraitInfo(traits[iIndex]).getDescription())
				screen.setText(self.top.getNextWidgetName(), "", szTrait, CvUtil.FONT_LEFT_JUSTIFY, xParts[1] + 2 * SMALL_MARGIN, iPartTop + 36 + iIndex * self.H_AI_LINE_HEIGHT, 0, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TRAIT, traits[iIndex], -1)
			place_image_button_panel(screen, self.top, localText.getText("TXT_KEY_PEDIA_SAS_LEADER_FAV_CIVIC", ()), xParts[2], iPartTop, iPartW, iPanelH, favorite_civics)
			place_image_button_panel(screen, self.top, localText.getText("TXT_KEY_PEDIA_SAS_LEADER_FAV_RELIGION", ()), xParts[3], iPartTop, iPartW, iPanelH, favorite_religions)
			return
		if iRun >= 2:
			xStrip = iFirstX + SMALL_MARGIN
			wStrip = iRun * self.W_AI_PERSONALITY + (iRun - 1) * iGap - 2 * SMALL_MARGIN
			iStripTop = iPanelBottom - iPanelH
			screen.addPanel(self.top.getNextWidgetName(), localText.getText("TXT_KEY_PEDIA_SAS_LEADER_CIV_TRAITS_FAVORITES", ()), "", False, True, xStrip, iStripTop, wStrip, iPanelH, PanelStyles.PANEL_STYLE_BLUE50)
			x = xStrip + 2 * SMALL_MARGIN
			yButton = iStripTop + 36
			for (szButton, eWidget, iData1, iData2) in civs:
				screen.setImageButton(self.top.getNextWidgetName(), szButton, x, yButton, MULTILIST_BUTTON_SIZE, MULTILIST_BUTTON_SIZE, eWidget, iData1, iData2)
				x += MULTILIST_BUTTON_SIZE + SMALL_MARGIN
			x += SMALL_MARGIN
			iTraitsW = 0
			for iIndex in xrange(len(traits)):
				szTrait = SASTextScale.labelText(SASVisuals.Trait.getIcon(traits[iIndex]) + u" " + gc.getTraitInfo(traits[iIndex]).getDescription())
				iTraitsW = max(iTraitsW, CyInterface().determineWidth(szTrait))
				screen.setText(self.top.getNextWidgetName(), "", szTrait, CvUtil.FONT_LEFT_JUSTIFY, x, yButton + 4 + iIndex * self.H_AI_LINE_HEIGHT, 0, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TRAIT, traits[iIndex], -1)
			x += iTraitsW + 3 * SMALL_MARGIN
			for (szButton, eWidget, iData1, iData2) in favorites:
				screen.setImageButton(self.top.getNextWidgetName(), szButton, x, yButton, MULTILIST_BUTTON_SIZE, MULTILIST_BUTTON_SIZE, eWidget, iData1, iData2)
				x += MULTILIST_BUTTON_SIZE + SMALL_MARGIN
			return
		iBestColumn = 0
		for iColumn in xrange(len(free_heights)):
			if free_heights[iColumn] > free_heights[iBestColumn]:
				iBestColumn = iColumn
		xPanel = iFirstX + iBestColumn * (self.W_AI_PERSONALITY + iGap)
		iFreeTop = iPanelBottom - free_heights[iBestColumn]
		for (szTitleKey, entries) in (("TXT_KEY_PEDIA_FAVOURITE_CIVICS_AND_RELIGIONS", favorites), ("TXT_KEY_PEDIA_SAS_LEADER_CIV_AND_TRAITS", civs)):
			if iPanelBottom - iPanelH < iFreeTop:
				break
			iPanelTop = iPanelBottom - iPanelH
			place_image_button_panel(screen, self.top, localText.getText(szTitleKey, ()), xPanel + SMALL_MARGIN, iPanelTop, self.W_AI_PERSONALITY - 2 * SMALL_MARGIN, iPanelH, entries, ICON_PANEL_NO_NONE_TEXT)
			if entries is civs:
				# <!-- custom: The trait lines sit right of the civilization button, one under the other. (Claude code Opus 5.5) -->
				xTraits = xPanel + 3 * SMALL_MARGIN + len(civs) * (MULTILIST_BUTTON_SIZE + 4)
				for iIndex in xrange(len(traits)):
					szTrait = SASVisuals.Trait.getIcon(traits[iIndex]) + u" " + gc.getTraitInfo(traits[iIndex]).getDescription()
					screen.setText(self.top.getNextWidgetName(), "", SASTextScale.labelText(szTrait), CvUtil.FONT_LEFT_JUSTIFY, xTraits, iPanelTop + 40 + iIndex * self.H_AI_LINE_HEIGHT, 0, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_PEDIA_JUMP_TO_TRAIT, traits[iIndex], -1)
			iPanelBottom -= iPanelH + SMALL_MARGIN

	def isAIPersonalityShown(self, iLeader):
		return SASSessionTunables.SAS_SEVO_LEADER_AI_ON > 0 and (iLeader not in EXCLUDED_LEADER_INDEXES_FROM_CALCULATIONS)

	def applyAIExpanded(self, bExpanded):
		self.bAIExpanded = bExpanded
		self.top.pediaJump(self.top.iCategory, self.top.iItem, False, False)
		return 1

	# Place AI Personality Panel (using precomputed scales)
	# Renders the full AI Personality panel in the Sevopedia Leader page using precomputed <!-- custom: leader info tuples in leaders_info_cached --> for the given leader.
	def placeAIPersonalityPanel(self, iLeader):
		screen = self.top.getScreen()

		xPanelRight = self.getXAIPanelCoordinate(self.N_AI_TABLE_NUM - 3)
		xPanelMiddle = self.getXAIPanelCoordinate(self.N_AI_TABLE_NUM - 2)
		xPanelLeft = self.getXAIPanelCoordinate(self.N_AI_TABLE_NUM - 1)

		self.setupAIPanel(screen, self.AI_PANEL_RIGHT_TXT_KEY, xPanelRight)
		self.setupAIPanel(screen, self.AI_PANEL_MIDDLE_TXT_KEY, xPanelMiddle)
		self.setupAIPanel(screen, self.AI_PANEL_LEFT_TXT_KEY, xPanelLeft)

		# <!-- custom: cache for performance optimization. -->
		leader_info_cached = LEADERS_INFO_CACHED[iLeader]
		self.renderAICategories(screen, self.aiRightCategories, xPanelRight, self.Y_AI_PERSONALITY, leader_info_cached)
		self.renderAICategories(screen, self.aiMiddleCategories, xPanelMiddle, self.Y_AI_PERSONALITY, leader_info_cached)
		self.renderAICategories(screen, self.aiLeftCategories, xPanelLeft, self.Y_AI_PERSONALITY, leader_info_cached)
		# <!-- custom: Above the right column's top edge, as the portrait's EXPAND sits on its pane. (Claude code Opus 5.5) -->
		iExpandButtonW = 107
		screen.setButtonGFC(self.top.getNextWidgetName(), SASTextScale.labelText(u"EXPAND"), "", xPanelRight + self.W_AI_PERSONALITY - (iExpandButtonW + 8), self.Y_AI_PERSONALITY + LEADERHEAD_EXPAND_BUTTON_Y_OFFSET, iExpandButtonW, 24, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_LEADER_AI_EXPAND, 1, ButtonStyles.BUTTON_STYLE_STANDARD)

	def handleInput (self, inputClass):
		if inputClass.getButtonType() == WidgetTypes.WIDGET_PYTHON:
			if inputClass.getData1() == SAS_MAGIC_PEDIA_PYTHON_LEADER_ATTITUDE:
				return self.applyLeaderAttitude(inputClass.getData2())
			if inputClass.getData1() == SAS_MAGIC_PEDIA_PYTHON_LEADER_ACTION:
				return self.applyLeaderAction(inputClass.getData2())
			if inputClass.getData1() == SAS_MAGIC_PEDIA_PYTHON_LEADER_ERA:
				return self.applyLeaderEra(inputClass.getData2())
			if inputClass.getData1() == SAS_MAGIC_PEDIA_PYTHON_LEADER_AI_EXPAND:
				return self.applyAIExpanded(inputClass.getData2() == 1)

		# <!-- custom: leaderhead hotkeys (animations/moods) are cosmetic; if they conflict with search, consider removing or remapping here. (GPT-5.2-Codex) -->
		if (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER):
			if (inputClass.getData() == int(InputTypes.KB_0)):
				self.top.getScreen().performLeaderheadAction(self.leaderWidget, LeaderheadAction.LEADERANIM_GREETING)
			elif (inputClass.getData() == int(InputTypes.KB_6)):
				self.top.getScreen().performLeaderheadAction(self.leaderWidget, LeaderheadAction.LEADERANIM_DISAGREE)
			elif (inputClass.getData() == int(InputTypes.KB_7)):
				self.top.getScreen().performLeaderheadAction(self.leaderWidget, LeaderheadAction.LEADERANIM_AGREE)
			elif (inputClass.getData() == int(InputTypes.KB_1)):
				return self.applyLeaderAttitude(AttitudeTypes.ATTITUDE_FRIENDLY)
			elif (inputClass.getData() == int(InputTypes.KB_2)):
				return self.applyLeaderAttitude(AttitudeTypes.ATTITUDE_PLEASED)
			elif (inputClass.getData() == int(InputTypes.KB_3)):
				return self.applyLeaderAttitude(AttitudeTypes.ATTITUDE_CAUTIOUS)
			elif (inputClass.getData() == int(InputTypes.KB_4)):
				return self.applyLeaderAttitude(AttitudeTypes.ATTITUDE_ANNOYED)
			elif (inputClass.getData() == int(InputTypes.KB_5)):
				return self.applyLeaderAttitude(AttitudeTypes.ATTITUDE_FURIOUS)
			else:
				self.top.getScreen().leaderheadKeyInput(self.leaderWidget, inputClass.getData())
		return 0

	def applyLeaderAttitude(self, iAttitude):
		if iAttitude not in SAS_LEADER_ATTITUDE_PREVIEW_ORDER:
			return 0
		self.iSelectedAttitude = iAttitude
		if self.bContentExpanded:
			# <!-- custom: in expanded mode a full re-render is needed so the leaderhead and attitude row both redraw at expanded coords. (Claude code Sonnet 4.6) -->
			self.top.pediaJump(self.top.iCategory, self.top.iItem, False, False)
			return 1
		# <!-- custom: force-refresh the leaderhead widget so attitude changes show immediately on click; mood-only updates can be visually ignored while another anim is still running. (GPT-5.3-Codex) -->
		self.refreshLeaderheadWidget()
		self.placeAttitudes()
		return 1

	def applyLeaderAction(self, iAction):
		self.top.getScreen().performLeaderheadAction(self.leaderWidget, iAction)
		return 1
