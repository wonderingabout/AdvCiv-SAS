# Sid Meier's Civilization 4
# Copyright Firaxis Games 2005

#
# Sevopedia 2.3
#   sevotastic.blogspot.com
#   sevotastic@yahoo.com
#
# additional work by Gaurav, Progor, Ket, Vovan, Fitchn, LunarMongoose
#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#

from CvPythonExtensions import *
from SASMagicNumbers import *
import CvUtil
import ScreenInput
# <!-- custom: Removed the unused SevoScreenEnums import after its constants moved from SevoScreenEnums.py to the SevoScreenEnums class in CvScreenEnums.py.
# This page uses none of those IDs, and the removed constants-only module had no initialization side effects. (GPT-6.1-Sol) -->
import SASTextScale

from _sevopedia_helpers import *

gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

class SevoPediaCivic:

	def __init__(self, main):
		self.iCivic = -1
		self.bHistoryExpanded = False
		# <!-- custom: The Favorites EXPAND's state, kept while browsing civics, as the AI Personality Panel's is while browsing leaders. See KI#1125.3. (Claude code Opus 5.5) -->
		self.bFavoritesExpanded = False
		self.top = main

		# <!-- custom: multilist favorites panel width from helper so callers can switch button count per row without redoing panel math. (GPT-5.3-Codex) -->
		self.W_FAVORITES = get_multilist_panel_width_for_buttons(4, MULTILIST_BUTTON_SIZE, HYPOTHESIZED_MULTI_LIST_LEFT_EDGE_PADDING, HYPOTHESIZED_MULTI_LIST_RIGHT_EDGE_PADDING, HYPOTHESIZED_MULTI_LIST_INTER_BUTTON_SPACING)
		self.X_FAVORITES = self.top.R_PEDIA_PAGE - self.W_FAVORITES
		self.Y_FAVORITES = self.top.Y_PEDIA_PAGE
		self.H_FAVORITES = self.top.B_PEDIA_PAGE - self.Y_FAVORITES

		self.X_CIVIC_PANE = self.top.X_PEDIA_PAGE
		self.Y_CIVIC_PANE = self.top.Y_PEDIA_PAGE
		self.W_CIVIC_PANE = 440
		self.H_CIVIC_PANE = 230

		self.W_ICON = 125
		self.H_ICON = 125
		self.X_ICON = self.X_CIVIC_PANE + (self.H_CIVIC_PANE - self.H_ICON) / 2
		self.Y_ICON = self.Y_CIVIC_PANE + (self.H_CIVIC_PANE - self.H_ICON) / 2

		self.X_STATS = self.X_ICON + self.W_ICON 
		self.Y_STATS = 141
		self.W_STATS = 250
		self.H_STATS = 200

		# <!-- custom: left-to-right civic page layout:
		# civic pane -> effects -> requires (top) / vote source + force votes (bottom) -> favorites.
		# Effects width is computed from the remaining horizontal space after placing right-side panels. (GPT-5.4?) -->
		self.X_SPECIAL = self.X_CIVIC_PANE + self.W_CIVIC_PANE + MEDIUM_MARGIN

		self.W_REQUIRES = get_panel_width_for_buttons(1, MULTILIST_BUTTON_SIZE, HYPOTHESIZED_NON_MULTILIST_PANEL_EDGE_PADDING, HYPOTHESIZED_NON_MULTILIST_PANEL_INTER_BUTTON_SPACING)
		self.W_VOTE_SOURCE = self.W_REQUIRES
		self.W_VOTES = self.W_REQUIRES
		xRightEdgeBeforeFavorites = self.X_FAVORITES - MEDIUM_MARGIN
		self.W_RIGHT_BLOCK = self.W_REQUIRES + MEDIUM_MARGIN + self.W_VOTE_SOURCE
		self.X_REQUIRES = xRightEdgeBeforeFavorites - self.W_RIGHT_BLOCK
		self.X_VOTE_SOURCE = self.X_REQUIRES + self.W_REQUIRES + MEDIUM_MARGIN
		self.X_VOTES = self.X_VOTE_SOURCE
		self.W_SPECIAL = self.X_REQUIRES - MEDIUM_MARGIN - self.X_SPECIAL
		self.H_REQUIRES = NON_MULTILIST_PANEL_STANDARD_HEIGHT
		self.Y_REQUIRES = self.Y_CIVIC_PANE
		self.Y_VOTE_SOURCE = self.Y_REQUIRES
		self.H_VOTE_SOURCE = NON_MULTILIST_PANEL_STANDARD_HEIGHT
		self.Y_VOTES = self.Y_VOTE_SOURCE + self.H_VOTE_SOURCE + SMALL_MARGIN
		self.H_VOTES = NON_MULTILIST_PANEL_STANDARD_HEIGHT

		self.Y_SPECIAL = self.Y_CIVIC_PANE

		self.H_SPECIAL = self.H_CIVIC_PANE

		self.X_HISTORY = self.X_CIVIC_PANE
		self.Y_HISTORY = self.Y_CIVIC_PANE + self.H_CIVIC_PANE + SMALL_MARGIN
		self.W_HISTORY = self.top.R_PEDIA_PAGE - self.X_HISTORY - (self.W_FAVORITES + MEDIUM_MARGIN)
		self.H_HISTORY = self.top.B_PEDIA_PAGE - self.Y_HISTORY

	def interfaceScreen(self, iCivic):
		if self.iCivic != iCivic:
			self.bHistoryExpanded = False
		self.iCivic = iCivic

		if self.bFavoritesExpanded:
			self.placeFavoritesExpanded()
			return
		self.placeFavorites()
		self.placeCivicPane()
		self.placeStats()
		self.placeSpecial()
		self.placeRequires()
		self.placeVoteSource()
		self.placeVotes()
		self.placeHistory()

	def placeFavorites(self):
		xPanel = self.X_FAVORITES
		yPanel = self.Y_FAVORITES
		wPanel = self.W_FAVORITES
		hPanel = self.H_FAVORITES

		# <!-- custom: this panel lists AI favorites for the selected civic, so "Favorites" is clearer than "Leaders". (GPT-5.3-Codex) -->
		txtKeyPanel = "TXT_KEY_PEDIA_FAVORITES"
		headerLabel = localText.getText(txtKeyPanel, ())
		numWithCivic, totalRealLeaders = get_favorite_leader_counts(FAVORITE_LEADER_TYPE_CIVIC, self.iCivic, EXCLUDED_LEADER_TYPES_FROM_SEVOPEDIA)
		headerText = format_leaders_header_text(numWithCivic, totalRealLeaders, headerLabel)

		screen = self.top.getScreen()

		# <!-- custom: Drawn by place_icon_panel, the template for multilist icon panels: its panel and multilist were written out here by hand; ICON_PANEL_NO_NONE_TEXT keeps the empty panel blank, as it was, and adds only an empty multilist there (2026-12-05). See KI#327.2. (Claude code Opus 5.5) -->
		entries = []
		# Find all leaders who have this civic as favorite
		for iLeader in xrange(gc.getNumLeaderHeadInfos()):
			leaderInfo = gc.getLeaderHeadInfo(iLeader)
			if leaderInfo.getFavoriteCivic() == self.iCivic:
				leaderInfo = gc.getLeaderHeadInfo(iLeader)
				# <!-- custom: Generic Sevopedia leader links use the Leader page's canonical unique civilization for trait production help; literal data2=1 incorrectly meant Arabia. See KI#332. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
				entries.append((leaderInfo.getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_LEADER, iLeader, self.top.pediaLeader.getCiv(iLeader), None))
		place_icon_panel(screen, self.top, headerText, xPanel, yPanel, wPanel, hPanel, entries, ICON_PANEL_NO_NONE_TEXT)
		place_favorites_expand_button(screen, self.top, xPanel, yPanel, wPanel, hPanel)

	def setFavoritesExpanded(self, bExpanded):
		self.bFavoritesExpanded = bExpanded

	# <!-- custom: A column per civic option, such as Government, with each of its civics and their favorite leaders, in the XML's order, and a last column for the leaders with no favorite civic, empty with the 55 leaders, who all have one; the page's own civic stands out. See KI#1125.3. (Claude code Opus 5.5) -->
	def placeFavoritesExpanded(self):
		leader_ids, unused_leader_to_civ, iTotalLeaders = get_real_leader_maps_and_count(EXCLUDED_LEADER_TYPES_FROM_SEVOPEDIA)
		columns = []
		for iCivicOption in xrange(gc.getNumCivicOptionInfos()):
			sections = []
			for iCivic in xrange(gc.getNumCivicInfos()):
				if gc.getCivicInfo(iCivic).getCivicOptionType() != iCivicOption:
					continue
				leaders = [iLeader for iLeader in leader_ids if gc.getLeaderHeadInfo(iLeader).getFavoriteCivic() == iCivic]
				szName = gc.getCivicInfo(iCivic).getDescription()
				sections.append((gc.getCivicInfo(iCivic).getButton(), szName, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, iCivic, leaders, iCivic == self.iCivic))
			columns.append((gc.getCivicOptionInfo(iCivicOption).getDescription(), sections))
		leaders = [iLeader for iLeader in leader_ids if gc.getLeaderHeadInfo(iLeader).getFavoriteCivic() < 0]
		szName = localText.getText("TXT_KEY_PEDIA_SAS_NO_FAVORITE", ())
		columns.append((None, [(None, szName, WidgetTypes.WIDGET_GENERAL, -1, leaders, False)]))
		place_favorite_leaders_expanded(self.top.getScreen(), self.top, localText.getText("TXT_KEY_PEDIA_SAS_LEADERS_FAVORITE_CIVICS", ()), columns, iTotalLeaders)

	def placeCivicPane(self):
		screen = self.top.getScreen()

		screen.addPanel(self.top.getNextWidgetName(), "", "", False, False, self.X_CIVIC_PANE, self.Y_CIVIC_PANE, self.W_CIVIC_PANE, self.H_CIVIC_PANE, PanelStyles.PANEL_STYLE_BLUE50)
		# <!-- custom: no need for the blue frame on blue background, use transparent instead -->
		#screen.addPanel(self.top.getNextWidgetName(), "", "", False, False, self.X_ICON, self.Y_ICON, self.W_ICON, self.H_ICON, PanelStyles.PANEL_STYLE_MAIN)
		screen.addPanel(self.top.getNextWidgetName(), "", "", False, False, self.X_ICON, self.Y_ICON, self.W_ICON, self.H_ICON, PanelStyles.PANEL_STYLE_EMPTY)
		screen.addDDSGFC(self.top.getNextWidgetName(), gc.getCivicInfo(self.iCivic).getButton(), self.X_ICON + self.W_ICON/2 - PANE_ICON_SIZE/2, self.Y_ICON + self.H_ICON/2 - PANE_ICON_SIZE/2, PANE_ICON_SIZE, PANE_ICON_SIZE, WidgetTypes.WIDGET_GENERAL, -1, -1)

	def placeStats(self):
		screen = self.top.getScreen()
		panelName = self.top.getNextWidgetName()
		screen.addListBoxGFC(panelName, "", self.X_STATS, self.Y_STATS, self.W_STATS, self.H_STATS, TableStyles.TABLE_STYLE_EMPTY)
		screen.enableSelect(panelName, False)
		iCivicOptionType = gc.getCivicInfo(self.iCivic).getCivicOptionType()
		if (iCivicOptionType != -1):
			screen.appendListBoxString(panelName, SASTextScale.titleText(gc.getCivicOptionInfo(iCivicOptionType).getDescription().upper()), WidgetTypes.WIDGET_GENERAL, 0, 0, CvUtil.FONT_LEFT_JUSTIFY)
		pUpkeepInfo = gc.getUpkeepInfo(gc.getCivicInfo(self.iCivic).getUpkeep())
		if (pUpkeepInfo):
			screen.appendListBoxString(panelName, SASTextScale.titleText(pUpkeepInfo.getDescription().upper()), WidgetTypes.WIDGET_GENERAL, 0, 0, CvUtil.FONT_LEFT_JUSTIFY)

	def placeSpecial(self):
		screen = self.top.getScreen()
		panelName = self.top.getNextWidgetName()
		screen.addPanel(panelName, localText.getText("TXT_KEY_PEDIA_EFFECTS", ()), "", True, False, self.X_SPECIAL, self.Y_SPECIAL, self.W_SPECIAL, self.H_SPECIAL, PanelStyles.PANEL_STYLE_BLUE50)
		listName = self.top.getNextWidgetName()
		screen.attachListBoxGFC(panelName, listName, "", TableStyles.TABLE_STYLE_EMPTY)
		screen.enableSelect(listName, False)
		szSpecialText = CyGameTextMgr().parseCivicInfo(self.iCivic, True, False, True)
		if not szSpecialText or len(szSpecialText.strip()) == 0:
			txtKeyNone = "TXT_KEY_PEDIA_SAS_NO_BUTTON_FOUND_NONE"
			szText = localText.getText(txtKeyNone, ())
			yPanelCenter = self.Y_SPECIAL + (self.H_SPECIAL / 2)
			screen.addMultilineText(listName, SASTextScale.labelText(szText), self.X_SPECIAL + 7, yPanelCenter, self.W_SPECIAL - 14, self.H_SPECIAL - 20, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
			return
		# <!-- custom: leave some room on top, based on placeSpecial in sevopedia terrain -->
		#screen.addMultilineText(listName, szSpecialText, self.X_SPECIAL+5, self.Y_SPECIAL+5, self.W_SPECIAL-10, self.H_SPECIAL-10, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
		screen.addMultilineText(listName, SASTextScale.labelText(szSpecialText), self.X_SPECIAL+5, self.Y_SPECIAL+10, self.W_SPECIAL-10, self.H_SPECIAL-20, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)

	# <!-- custom: Drawn by place_image_button_panel, not selectable as before; its panel, padding label and button were written out here by hand (2026-12-05). See KI#327.2. (Claude code Opus 5.5) -->
	def placeRequires(self):
		screen = self.top.getScreen()
		entries = []
		iTech = gc.getCivicInfo(self.iCivic).getTechPrereq()
		if (iTech > -1):
			entries.append((gc.getTechInfo(iTech).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH, iTech, 1))
		place_image_button_panel(screen, self.top, localText.getText("TXT_KEY_PEDIA_REQUIRES", ()), self.X_REQUIRES, self.Y_REQUIRES, self.W_REQUIRES, self.H_REQUIRES, entries, None, True, False)

	# <!-- custom: Drawn by place_image_button_panel, not selectable as before; its panel, padding label and button were written out here by hand (2026-12-05). See KI#327.2. (Claude code Opus 5.5) -->
	def placeVotes(self):
		screen = self.top.getScreen()
		entries = []
		for iVote in range(gc.getNumVoteInfos()):
			voteInfo = gc.getVoteInfo(iVote)
			if voteInfo and voteInfo.isForceCivic(self.iCivic):
				szButton = ""
				for iVoteSource in range(gc.getNumVoteSourceInfos()):
					if voteInfo.isVoteSourceType(iVoteSource):
						for iBuilding in range(gc.getNumBuildingInfos()):
							bi = gc.getBuildingInfo(iBuilding)
							if bi and bi.getVoteSourceType() == iVoteSource:
								szButton = bi.getButton()
								break
						break
				if szButton:
					entries.append((szButton, WidgetTypes.WIDGET_PEDIA_JUMP_TO_VOTE, iVote, 1))
				break
		place_image_button_panel(screen, self.top, localText.getText("TXT_KEY_PEDIA_SAS_CIVIC_FORCE_VOTES_PANEL", ()), self.X_VOTES, self.Y_VOTES, self.W_VOTES, self.H_VOTES, entries, None, True, False)

	# <!-- custom: Drawn by place_image_button_panel, not selectable as before; its panel, padding label and button were written out here by hand (2026-12-05). See KI#327.2. (Claude code Opus 5.5) -->
	def placeVoteSource(self):
		screen = self.top.getScreen()
		entries = []
		for iVoteSource in range(gc.getNumVoteSourceInfos()):
			srcInfo = gc.getVoteSourceInfo(iVoteSource)
			if srcInfo and srcInfo.getCivic() == self.iCivic:
				for iBuilding in range(gc.getNumBuildingInfos()):
					bi = gc.getBuildingInfo(iBuilding)
					if bi and bi.getVoteSourceType() == iVoteSource:
						entries.append((bi.getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BUILDING, iBuilding, 1))
						break
				if entries:
					break
		place_image_button_panel(screen, self.top, localText.getText("TXT_KEY_PEDIA_SAS_VOTE_SOURCE", ()), self.X_VOTE_SOURCE, self.Y_VOTE_SOURCE, self.W_VOTE_SOURCE, self.H_VOTE_SOURCE, entries, None, True, False)

	def setHistoryExpanded(self, bExpanded):
		self.bHistoryExpanded = bExpanded

	def placeHistory(self):
		screen = self.top.getScreen()
		szText = gc.getCivicInfo(self.iCivic).getCivilopedia()
		szTitle = u""
		draw_expandable_text_panel(screen, self.top, szTitle, self.X_HISTORY, self.Y_HISTORY, self.W_HISTORY, self.H_HISTORY, szText, self.bHistoryExpanded, SAS_MAGIC_PEDIA_PYTHON_HISTORY_EXPAND)
	def handleInput (self, inputClass):
		return 0
