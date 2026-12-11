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
# <!-- custom: Route shared visual resources through the centralized SASVisualUtils namespace after retiring overlapping helper/cache imports; keep one canonical visual-resource boundary. (ChatGPT-5.6-Sol) -->
import SASVisualUtils as SASVisuals
from SASMagicNumbers import *
import CvUtil
import ScreenInput
# <!-- custom: Removed the unused SevoScreenEnums import after its constants moved from SevoScreenEnums.py to the SevoScreenEnums class in CvScreenEnums.py.
# This page uses none of those IDs, and the removed constants-only module had no initialization side effects. (GPT-6.1-Sol) -->
import SASTextScale

from _sevopedia_helpers import *
# <!-- custom: getProjectRequirements gives the project rules the Requires and Required For panels show, shared with the Victory screen's Victories tab. See KI#327.2. (Claude code Opus 5.5) -->
from SASUtils import getProjectRequirements

gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

class SevoPediaProject:

	def __init__(self, main):
		self.iProject = -1
		self.bHistoryExpanded = False
		self.top = main

		# <!-- custom: Requires moved from the top-right corner, beside the movie, to a second row, its left half, with a new Required For panel in the right half, so the page reads before and after, as on the Building page.
		# Requires had room for two buttons and showed only the tech, while the parts' real gate, the Apollo Program each team must build, sat in the Effects text as a red "Requires Apollo Program (1)" that said neither whose Apollo nor what the 1 counted (the user, 2026-11-29). See KI#327.2. (Claude code Opus 5.5) -->
		self.W_MOVIE = get_panel_width_for_buttons(1, MULTILIST_BUTTON_SIZE, HYPOTHESIZED_NON_MULTILIST_PANEL_EDGE_PADDING, HYPOTHESIZED_NON_MULTILIST_PANEL_INTER_BUTTON_SPACING)
		self.X_MOVIE = self.top.R_PEDIA_PAGE - self.W_MOVIE
		self.Y_MOVIE = self.top.Y_PEDIA_PAGE
		self.H_MOVIE = 116

		self.X_PROJECT_PANE = self.top.X_PEDIA_PAGE
		self.Y_PROJECT_PANE = self.top.Y_PEDIA_PAGE
		self.W_PROJECT_PANE = self.top.W_PEDIA_PAGE - self.W_MOVIE - SMALL_MARGIN
		self.H_PROJECT_PANE = 116

		self.X_REQUIRES = self.X_PROJECT_PANE
		self.Y_REQUIRES = self.Y_PROJECT_PANE + self.H_PROJECT_PANE + SMALL_MARGIN
		self.W_REQUIRES = (self.top.W_PEDIA_PAGE - SMALL_MARGIN) / 2
		self.H_REQUIRES = NON_MULTILIST_PANEL_STANDARD_HEIGHT

		self.X_REQUIRED_FOR = self.X_REQUIRES + self.W_REQUIRES + SMALL_MARGIN
		self.Y_REQUIRED_FOR = self.Y_REQUIRES
		self.W_REQUIRED_FOR = self.top.R_PEDIA_PAGE - self.X_REQUIRED_FOR
		self.H_REQUIRED_FOR = self.H_REQUIRES

		self.W_ICON = 100
		self.H_ICON = 100
		self.X_ICON = self.X_PROJECT_PANE + (self.H_PROJECT_PANE - self.H_ICON) / 2
		self.Y_ICON = self.Y_PROJECT_PANE + (self.H_PROJECT_PANE - self.H_ICON) / 2

		self.X_STATS_PANE = self.X_ICON + self.W_ICON
		self.Y_STATS_PANE = 79
		self.W_STATS_PANE = 200
		self.H_STATS_PANE = 200

		self.X_SPECIAL = self.X_PROJECT_PANE
		self.Y_SPECIAL = self.Y_REQUIRES + self.H_REQUIRES + SMALL_MARGIN
		self.W_SPECIAL = self.top.R_PEDIA_PAGE - self.X_SPECIAL
		self.H_SPECIAL = 210

		self.X_HISTORY = self.X_PROJECT_PANE
		self.Y_HISTORY = self.Y_SPECIAL + self.H_SPECIAL + 10
		self.W_HISTORY = self.top.R_PEDIA_PAGE - self.X_PROJECT_PANE
		self.H_HISTORY = self.top.B_PEDIA_PAGE - self.Y_HISTORY

		# <!-- custom: cached vanilla define for cost display in stats panel. (Claude code Sonnet 4.6) -->
		self.iPROJECT_PRODUCTION_PERCENT = None

	def interfaceScreen(self, iProject):
		if self.iProject != iProject:
			self.bHistoryExpanded = False
		self.iProject = iProject
		# <!-- custom: The shared numTxt Legend, as on the Building and Bonus pages, now explains the numTxt labels under needed projects, 1/T and 1/All, which a numTxt label under one button had no room to spell out (the Legend says 1/All counts any team, met or not) (the user, 2026-11-29). See KI#327.2. (Claude code Opus 5.5) -->
		place_new_concept_legend_link(self.top, "CONCEPT_SAS_SEVOPEDIA_NUMTXT_LEGEND")

		self.placeProjectPane()
		self.placeStats()
		# <!-- custom: Requires and Required For share one row as tall as the larger needs, so numTxt labels under a second row of buttons stay inside their panel, and Effects and the history move down with it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		requiresEntries = self.getRequiresEntries()
		requiredForEntries = self.getRequiredForEntries()
		self.H_REQUIRES = max(get_icon_panel_height(self.W_REQUIRES, len(requiresEntries)), get_icon_panel_height(self.W_REQUIRED_FOR, len(requiredForEntries)))
		# <!-- custom: Capped so the history keeps a usable height: Codex computed that a modmod's 81 reverse dependencies would make a 654-pixel row and a negative history height; past the cap the multilist scrolls, and its numTxt labels, separate widgets, may then sit off their buttons.
		# SAS's own lists need one row. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		iMaxRowHeight = self.top.B_PEDIA_PAGE - self.Y_REQUIRES - SMALL_MARGIN - self.H_SPECIAL - 10 - 150
		# <!-- custom: When capped, the numTxt labels are dropped rather than drawn over Effects: they are separate widgets placed by row, which would not scroll with their buttons (Codex's review).
		# The Legend still explains 1/T and 1/All. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if self.H_REQUIRES > iMaxRowHeight:
			requiresEntries = [entry[:4] + (None,) for entry in requiresEntries]
			requiredForEntries = [entry[:4] + (None,) for entry in requiredForEntries]
		self.H_REQUIRES = max(NON_MULTILIST_PANEL_STANDARD_HEIGHT, min(self.H_REQUIRES, iMaxRowHeight))
		self.H_REQUIRED_FOR = self.H_REQUIRES
		self.Y_SPECIAL = self.Y_REQUIRES + self.H_REQUIRES + SMALL_MARGIN
		self.Y_HISTORY = self.Y_SPECIAL + self.H_SPECIAL + 10
		self.H_HISTORY = self.top.B_PEDIA_PAGE - self.Y_HISTORY
		place_icon_panel(self.top.getScreen(), self.top, localText.getText("TXT_KEY_PEDIA_REQUIRES", ()), self.X_REQUIRES, self.Y_REQUIRES, self.W_REQUIRES, self.H_REQUIRES, requiresEntries)
		place_icon_panel(self.top.getScreen(), self.top, localText.getText("TXT_KEY_PEDIA_REQUIRED_FOR", ()), self.X_REQUIRED_FOR, self.Y_REQUIRED_FOR, self.W_REQUIRED_FOR, self.H_REQUIRED_FOR, requiredForEntries)
		self.placeMovie()
		self.placeSpecial()
		self.placeHistory()

	def placeProjectPane(self):
		screen = self.top.getScreen()

		screen.addPanel(self.top.getNextWidgetName(), "", "", False, False, self.X_PROJECT_PANE, self.Y_PROJECT_PANE, self.W_PROJECT_PANE, self.H_PROJECT_PANE, PanelStyles.PANEL_STYLE_BLUE50)
		# <!-- custom: no need for the blue frame on blue background, use transparent instead -->
		# screen.addPanel(self.top.getNextWidgetName(), "", "", False, False, self.X_ICON, self.Y_ICON, self.W_ICON, self.H_ICON, PanelStyles.PANEL_STYLE_MAIN)
		screen.addPanel(self.top.getNextWidgetName(), "", "", False, False, self.X_ICON, self.Y_ICON, self.W_ICON, self.H_ICON, PanelStyles.PANEL_STYLE_EMPTY)
		screen.addDDSGFC(self.top.getNextWidgetName(), gc.getProjectInfo(self.iProject).getButton(), self.X_ICON + self.W_ICON/2 - PANE_ICON_SIZE/2, self.Y_ICON + self.H_ICON/2 - PANE_ICON_SIZE/2, PANE_ICON_SIZE, PANE_ICON_SIZE, WidgetTypes.WIDGET_GENERAL, -1, -1)

	def placeStats(self):
		screen = self.top.getScreen()
		panelName = self.top.getNextWidgetName()
		screen.addListBoxGFC(panelName, "", self.X_STATS_PANE, self.Y_STATS_PANE, self.W_STATS_PANE, self.H_STATS_PANE, TableStyles.TABLE_STYLE_EMPTY)
		screen.enableSelect(panelName, False)
		projectInfo = gc.getProjectInfo(self.iProject)

		if (isWorldProject(self.iProject)):
			iMaxInstances = gc.getProjectInfo(self.iProject).getMaxGlobalInstances()
			szProjectType = localText.getText("TXT_KEY_PEDIA_WORLD_PROJECT", ())
			if (iMaxInstances > 1):
				szProjectType += " " + localText.getText("TXT_KEY_PEDIA_WONDER_INSTANCES", (iMaxInstances,))
			screen.appendListBoxString(panelName, SASTextScale.titleText(szProjectType.upper()), WidgetTypes.WIDGET_GENERAL, 0, 0, CvUtil.FONT_LEFT_JUSTIFY)

		if (isTeamProject(self.iProject)):
			iMaxInstances = gc.getProjectInfo(self.iProject).getMaxTeamInstances()
			szProjectType = localText.getText("TXT_KEY_PEDIA_TEAM_PROJECT", ())
			if (iMaxInstances > 1):
				szProjectType += " " + localText.getText("TXT_KEY_PEDIA_WONDER_INSTANCES", (iMaxInstances,))
			screen.appendListBoxString(panelName, SASTextScale.titleText(szProjectType.upper()), WidgetTypes.WIDGET_GENERAL, 0, 0, CvUtil.FONT_LEFT_JUSTIFY)

		if (projectInfo.getProductionCost() > 0):
			# <!-- custom: simplify textual info for hammer yield to minimum, remove the "COST:" ugly part -->
			if self.top.iActivePlayer == -1:
				if self.iPROJECT_PRODUCTION_PERCENT is None:
					self.iPROJECT_PRODUCTION_PERCENT = gc.getDefineINT("PROJECT_PRODUCTION_PERCENT")
				szCost = (projectInfo.getProductionCost() * self.iPROJECT_PRODUCTION_PERCENT) / 100
			else:
				szCost = gc.getActivePlayer().getProjectProductionNeeded(self.iProject)
			szTextHammerYield = u"%s %d" % (SASVisuals.Yield.PRODUCTION_CHAR, szCost)
			screen.appendListBoxString(panelName, SASTextScale.titleText(szTextHammerYield), WidgetTypes.WIDGET_GENERAL, 0, 0, CvUtil.FONT_LEFT_JUSTIFY)

	# <!-- custom: Requires: everything the game asks before a team can create this project, from SASUtils.getProjectRequirements, the rules the Victories tab's icons read too: its tech; each project the team must have built first, with its count as numTxt, such as "1/T" under the Apollo Program on a spaceship part; and a project anyone in the world must have built, with the numTxt "1/All", such as the Manhattan Project under SDI.
	# The numTxt labels say whose project counts, which the old panel, the tech alone, left to the red Effects line. See KI#327.2. (Claude code Opus 5.5) -->
	def getRequiresEntries(self):
		entries = []
		for (szKind, iType, iCount) in getProjectRequirements(self.iProject):
			# <!-- custom: sas-ci-string-compare-exemption: getProjectRequirements' own kind keys, not displayed text. (Claude code Opus 5.5) -->
			if szKind == "tech":
				entries.append((gc.getTechInfo(iType).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH, iType, 1, None))
			else:
				entries.append((gc.getProjectInfo(iType).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_PROJECT, iType, 1, self.getProjectNeedNumTxt(szKind, iCount)))
		return entries

	# <!-- custom: Required For: what this project opens, the reverse of Requires from the same rules: the projects that need it, with numTxt labels like there ("1/T" for the parts under the Apollo Program, "1/All" for SDI under the Manhattan Project), and the buildings it allows everyone (getEveryoneSpecialBuilding), which the Building page lists under its own Requires.
	# "Required to Create" had stood in the Effects text alone (the user, 2026-11-29). See KI#327.2. (Claude code Opus 5.5) -->
	def getRequiredForEntries(self):
		entries = []
		for iLater in range(gc.getNumProjectInfos()):
			for (szKind, iType, iCount) in getProjectRequirements(iLater):
				# <!-- custom: sas-ci-string-compare-exemption: getProjectRequirements' own kind keys, not displayed text. (Claude code Opus 5.5) -->
				if szKind != "tech" and iType == self.iProject:
					# <!-- custom: A numTxt label here only where it differs from one per team, "1/All" or a count above 1: Apollo's seven parts each labelled "1/T" overlapped one another, a numTxt label being wider than a button, and each part's own Requires says it. (Claude code Opus 5.5) -->
					szNumTxt = None
					# <!-- custom: sas-ci-string-compare-exemption: getProjectRequirements' own kind keys, not displayed text. (Claude code Opus 5.5) -->
					if szKind != "teamProject" or iCount > 1:
						szNumTxt = self.getProjectNeedNumTxt(szKind, iCount)
					entries.append((gc.getProjectInfo(iLater).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_PROJECT, iLater, 1, szNumTxt))
		iSpecialBuilding = gc.getProjectInfo(self.iProject).getEveryoneSpecialBuilding()
		if iSpecialBuilding >= 0:
			for iBuilding in range(gc.getNumBuildingInfos()):
				if gc.getBuildingInfo(iBuilding).getSpecialBuildingType() == iSpecialBuilding and not gc.getBuildingInfo(iBuilding).isGraphicalOnly():
					entries.append((gc.getBuildingInfo(iBuilding).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BUILDING, iBuilding, 1, None))
		return entries

	def getProjectNeedNumTxt(self, szKind, iCount):
		# <!-- custom: sas-ci-string-compare-exemption: getProjectRequirements' own kind keys, not displayed text. (Claude code Opus 5.5) -->
		if szKind == "teamProject":
			return localText.getText("TXT_KEY_PEDIA_SAS_PROJECT_NEEDED_PER_TEAM", (iCount,))
		return localText.getText("TXT_KEY_PEDIA_SAS_PROJECT_NEEDED_ANYONE", ())

	def placeMovie(self):
		screen = self.top.getScreen()
		panelName = self.top.getNextWidgetName()
		screen.addPanel(panelName, localText.getText("TXT_KEY_PEDIA_SAS_MOVIE_PANEL", ()), "", False, True, self.X_MOVIE, self.Y_MOVIE, self.W_MOVIE, self.H_MOVIE, PanelStyles.PANEL_STYLE_BLUE50)

		# <!-- custom: use attachLabel for padding similar to Requires panel -->
		screen.attachLabel(panelName, "", "  ")

		iMovieType = SAS_MAGIC_PEDIA_MOVIE_TYPE_PROJECT
		if self.top.pediaMovies.hasMovie(iMovieType, self.iProject):
			iPackedMovie = self.top.SAS_packMovieKey(iMovieType, self.iProject)
			buttonSize = 64
			# <!-- custom: setImageButtonAt positions relative to panel content area (below header).
			# X: Standard centering works correctly.
			# Y: Must be set to 10 (not calculated from panelHeaderHeight) - empirically determined positioning fix. (Claude code Sonnet 4.5) -->
			buttonX = (self.W_MOVIE - buttonSize) / 2
			buttonY = 10
			screen.setImageButtonAt(self.top.getNextWidgetName(), panelName, SASVisuals.InterfaceArt.SAS_EMOJI_PLAY_BUTTON, buttonX, buttonY, buttonSize, buttonSize, WidgetTypes.WIDGET_PYTHON, SAS_MAGIC_PEDIA_PYTHON_MOVIE_ENTRY, iPackedMovie)
		else:
			draw_none_text(screen, self.top, self.X_MOVIE, self.Y_MOVIE, self.W_MOVIE, self.H_MOVIE)

	def placeSpecial(self):
		screen = self.top.getScreen()
		panelName = self.top.getNextWidgetName()
		screen.addPanel(panelName, localText.getText("TXT_KEY_PEDIA_EFFECTS", ()), "", True, False, self.X_SPECIAL, self.Y_SPECIAL, self.W_SPECIAL, self.H_SPECIAL, PanelStyles.PANEL_STYLE_BLUE50)
		listName = self.top.getNextWidgetName()
		szSpecialText = CyGameTextMgr().getProjectHelp(self.iProject, True, None)[1:] + self.getLaunchText()
		screen.addMultilineText(listName, SASTextScale.labelText(szSpecialText), self.X_SPECIAL+5, self.Y_SPECIAL+30, self.W_SPECIAL-10, self.H_SPECIAL-35, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)

	def getLaunchText(self):
		# <!-- custom: What a spaceship launched without one of the optional parts loses, as CvTeam::getVictoryDelay and getLaunchSuccessRate work it out; nothing told it before the launch. (Claude code Opus 5.5) -->
		info = gc.getProjectInfo(self.iProject)
		szText = u""
		for iVictory in range(gc.getNumVictoryInfos()):
			iThreshold = info.getVictoryThreshold(iVictory)
			# <!-- custom: Each number of missing parts with what it costs: "25% each" would be off by rounding for some thresholds, as the DLL divides last (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
			missing = range(1, iThreshold - info.getVictoryMinThreshold(iVictory) + 1)
			if missing:
				szMissing = u"/".join([unicode(i) for i in missing])
				if info.getVictoryDelayPercent() > 0:
					szText += u"\n" + localText.getText("TXT_KEY_PEDIA_SAS_PROJECT_MISSING_DELAY", (szMissing, u"/".join([unicode(i * info.getVictoryDelayPercent() / iThreshold) for i in missing])))
				if info.getSuccessRate() > 0:
					szText += u"\n" + localText.getText("TXT_KEY_PEDIA_SAS_PROJECT_MISSING_SUCCESS", (szMissing, u"/".join([unicode(i * info.getSuccessRate()) for i in missing])))
		return szText

	def setHistoryExpanded(self, bExpanded):
		self.bHistoryExpanded = bExpanded

	def placeHistory(self):
		screen = self.top.getScreen()
		szText = gc.getProjectInfo(self.iProject).getCivilopedia()
		szTitle = u""
		draw_expandable_text_panel(screen, self.top, szTitle, self.X_HISTORY, self.Y_HISTORY, self.W_HISTORY, self.H_HISTORY, szText, self.bHistoryExpanded, SAS_MAGIC_PEDIA_PYTHON_HISTORY_EXPAND)
	def getProjectType(self, iProject):
		if (isWorldProject(iProject)):
			return (3)
		if (isTeamProject(iProject)):
			return (2)
		return (1)

	def getProjectSortedList(self):
		listOfAllTypes = []
		for iBuildingType in range(4):
			listBuildings = []
			iCount = 0
			for iBuilding in range(gc.getNumProjectInfos()):
				if (self.getProjectType(iBuilding) == iBuildingType and not gc.getProjectInfo(iBuilding).isGraphicalOnly()):
					listBuildings.append(iBuilding)
					iCount += 1
			listSorted = [(0,0)] * iCount
			iI = 0
			for iBuilding in listBuildings:
				listSorted[iI] = (gc.getProjectInfo(iBuilding).getDescription(), iBuilding)
				iI += 1
			listSorted.sort()
			for i in range(len(listSorted)):
				listOfAllTypes.append(listSorted[i])
		return listOfAllTypes

	def handleInput (self, inputClass):
		return 0
