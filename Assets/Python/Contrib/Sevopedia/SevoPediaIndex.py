# SevoPediaIndex
#
# Copyright (c) 2008 The BUG Mod.
#
# EF: Converted from Civilopedia version by fitchn.

# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

from CvPythonExtensions import *
import CvUtil
import ScreenInput
# <!-- custom: SevoScreenEnums.py was removed; import its unchanged page IDs from the SevoScreenEnums class in CvScreenEnums.py, keeping them distinct from vanilla Civilopedia pages. (GPT-6.1-Sol) -->
from CvScreenEnums import SevoScreenEnums
import BugUtil
# <!-- custom: Consolidate this dependency at the shared SASVisualUtils/SASTextScale boundary instead of retaining the retired overlapping visual-resource helper imports. (ChatGPT-5.6-Sol) -->
import SASVisualUtils as SASVisuals
import SASTextScale
from _sevopedia_helpers import place_new_concept_legend_link

gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

# <!-- custom: Each index kind once, with the info getter of its button, its jump widget, whether it passes iData2, and a concept's page: the kinds had been spelled twice, where buildIndex adds them and in placeIndex's elif chain, and SAS's move onto SASVisuals renamed both spellings of five of them, such as "SASVisuals.Bonus" (KI#1086.2).
# placeIndex now looks each kind up here and fails on one it does not know, so a label changed on one side only shows at once rather than leaving its entries out. (Claude code Opus 5.5) -->
# <!-- custom: The table stays here, beside the Index, rather than in CvScreenEnums.py or SASMagicNumbers.py, which hold what several screens share: it describes how the Index draws its rows, and SASPilot's 'pediasearch' only passes the labels on as text, without comparing them.
# Asked by the user on 2026-12-10, settled with Codex; if code elsewhere starts comparing the kinds, move it to a shared home then. See KI#1086.2. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
INDEX_KINDS = {
	"Tech": ("getTechInfo", "WIDGET_PEDIA_JUMP_TO_TECH", True, None),
	"Unit": ("getUnitInfo", "WIDGET_PEDIA_JUMP_TO_UNIT", True, None),
	"UnitCombat": ("getUnitCombatInfo", "WIDGET_PEDIA_JUMP_TO_UNIT_COMBAT", True, None),
	"Promo": ("getPromotionInfo", "WIDGET_PEDIA_JUMP_TO_PROMOTION", True, None),
	"Building": ("getBuildingInfo", "WIDGET_PEDIA_JUMP_TO_BUILDING", True, None),
	"Wonder": ("getBuildingInfo", "WIDGET_PEDIA_JUMP_TO_BUILDING", True, None),
	"Project": ("getProjectInfo", "WIDGET_PEDIA_JUMP_TO_PROJECT", True, None),
	"Specialist": (None, "WIDGET_PEDIA_JUMP_TO_SPECIALIST", True, None),
	"Terrain": ("getTerrainInfo", "WIDGET_PEDIA_JUMP_TO_TERRAIN", True, None),
	"Feature": ("getFeatureInfo", "WIDGET_PEDIA_JUMP_TO_FEATURE", True, None),
	"Bonus": ("getBonusInfo", "WIDGET_PEDIA_JUMP_TO_BONUS", True, None),
	"Improv": ("getImprovementInfo", "WIDGET_PEDIA_JUMP_TO_IMPROVEMENT", True, None),
	"Route": ("getRouteInfo", "WIDGET_PEDIA_JUMP_TO_ROUTE", True, None),
	# <!-- custom: Build rows use the normal table cell (icon + text); overlay widgets did not scroll with the table. Credit: Claude Opus 4.5 + GPT-5.2-Codex.
	# Builds and Traits now use native widgets, which handle the cell's hover and click like Improvements, replacing the row-to-Build and row-to-Trait maps. See KI#113. (GPT-5.2-Codex (summarized) + Claude code Opus 5.5) -->
	"Build": ("getBuildInfo", "WIDGET_PEDIA_JUMP_TO_BUILD", False, None),
	"Civ": ("getCivilizationInfo", "WIDGET_PEDIA_JUMP_TO_CIV", True, None),
	"Leader": ("getLeaderHeadInfo", "WIDGET_PEDIA_JUMP_TO_LEADER", True, None),
	"Trait": ("getTraitInfo", "WIDGET_PEDIA_JUMP_TO_TRAIT", False, None),
	"Civic": ("getCivicInfo", "WIDGET_PEDIA_JUMP_TO_CIVIC", True, None),
	"Religion": ("getReligionInfo", "WIDGET_PEDIA_JUMP_TO_RELIGION", True, None),
	# <!-- custom: base AdvCiv bugfix GPT-5.2-Codex found thanks, was gc.getReligionInfo(iData1).getButton(). See KI#90. -->
	"Corporation": ("getCorporationInfo", "WIDGET_PEDIA_JUMP_TO_CORPORATION", True, None),
	# <!-- custom: Concepts open a description page, given by data1, with the entry as data2, and their text carries the concept glyph. (Claude code Opus 5.5) -->
	"Concept": ("getConceptInfo", "WIDGET_PEDIA_DESCRIPTION", True, "CIVILOPEDIA_PAGE_CONCEPT"),
	# <!-- custom: The new concepts' own table, as inherited the button came from the old one's at the same number, which a modmod with more new concepts than old would overrun (Codex's review). See KI#1086.2. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	"NewConcept": ("getNewConceptInfo", "WIDGET_PEDIA_DESCRIPTION", True, "CIVILOPEDIA_PAGE_CONCEPT_NEW"),
}


class SevoPediaIndex:

	def __init__(self, main):
		self.top = main

		self.LIST_BUTTON_SIZE = 24
		self.SAS_indexSetLayout(False)

		self.index = None
		self.letterTextIDs = None
		# <!-- custom: filter reads SevoPediaMain.SAS_szSearchString; the shared top-header search bar is drawn by SevoPediaMain.SAS_syncSearchPanel and refreshed via SAS_refreshActiveListView.
		# This page owns no search state of its own. (Claude code Opus 4.7) -->
		self.SAS_indexWidgetNames = []

	def SAS_indexSetLayout(self, bCategory):
		if bCategory:
			self.X_INDEX = self.top.X_ITEMS
			self.Y_INDEX = self.top.Y_ITEMS
			self.W_INDEX = self.top.W_SCREEN - self.top.X_ITEMS
			self.H_INDEX = self.top.H_ITEMS
		else:
			self.X_INDEX = self.top.X_CATEGORIES
			self.Y_INDEX = self.top.Y_CATEGORIES
			self.W_INDEX = self.top.W_SCREEN - 2 * self.top.X_CATEGORIES
			self.H_INDEX = self.top.H_CATEGORIES

		self.X_LETTER = self.X_INDEX + 130  # position of first letter button
		self.Y_LETTER = self.Y_INDEX
		self.W_LETTER = 20

	def interfaceScreen(self, bCategory=False):
		self.SAS_indexSetLayout(bCategory)
		self.buildIndex()
		self.placeIndex()

	def buildIndex(self):
		if self.index:
			return

		techList = self.top.getTechList()
		unitList = self.top.getUnitList()
		unitCombatList = self.top.getUnitCategoryList()
		promotionList = self.top.getPromotionList()

		buildingList = self.top.getBuildingList()
		nationalWonderList = self.top.getNationalWonderList()
		worldWonderList = self.top.getWorldWonderList()
		projectList = self.top.getProjectList()
		specialistList = self.top.getSpecialistList()

		terrainList = self.top.getTerrainList()
		featureList = self.top.getFeatureList()
		bonusList = self.top.getBonusList()
		improvementList = self.top.getImprovementList()

		civList = self.top.getCivilizationList()
		leaderList = self.top.getLeaderList()
		traitList = self.top.getTraitList()

		civicList = self.top.getCivicList()
		religionList = self.top.getReligionList()
		corporationList = self.top.getCorporationList()

		conceptList = self.top.getConceptList()
		newConceptList = self.top.getNewConceptList()
		# <!-- custom: add Builds to index, inspired by Middle-earth mod's PlatyPedia approach (Claude Opus 4.5) -->
		buildList = self.top.getBuildList()

		# <!-- custom: Note: keep Index list/cell handling local and direct instead of sharing Main's per-category widget metadata.
		# Index is one flattened table while Main drives many independent pedia pages, so sharing would push Index-only rules into Main code for no real reuse win. (GPT-5.5) -->
		# <!-- custom: Dropped the legacy TXT_KEY_* prefix-strip and "The X" comma-flip sort-key cleanup here (sorted the same items differently in Index vs the type-specific pedia pages, hurt diagnosis of missing translations, needless per-entry build-time cost in any locale - and especially wasteful in non-English ones where "The X" never matches anyway, and needless code complexity). See KI#133 for full rationale. (Claude code Opus 4.7) -->
		list=[]
		for item in techList:
			list.append([item[0],"Tech",item])
		for item in unitList:
			list.append([item[0],"Unit",item])
		for item in unitCombatList:
			list.append([item[0],"UnitCombat",item])
		for item in promotionList:
			list.append([item[0],"Promo",item])

		for item in buildingList:
			list.append([item[0],"Building",item])
		for item in nationalWonderList:
			list.append([item[0],"Wonder",item])
		for item in worldWonderList:
			list.append([item[0],"Wonder",item])
		for item in projectList:
			list.append([item[0],"Project",item])
		for item in specialistList:
			list.append([item[0],"Specialist",item])

		for item in terrainList:
			list.append([item[0],"Terrain",item])
		for item in featureList:
			list.append([item[0],"Feature",item])
		for item in bonusList:
			list.append([item[0],"Bonus",item])
		for item in improvementList:
			list.append([item[0],"Improv",item])

		for item in self.top.getRouteList():
			list.append([item[0],"Route",item])

		for item in civList:
			list.append([item[0],"Civ",item])
		for item in leaderList:
			list.append([item[0],"Leader",item])
		# <!-- custom: traitList entries have a 2-char leading icon prefix unrelated to TXT_KEY/"The"; keep this strip. (Claude code Opus 4.7 + GPT-5.5) -->
		for item in traitList:
			list.append([item[0][2:],"Trait",item])

		for item in religionList:
			list.append([item[0],"Religion",item])
		# <!-- custom: The corporations were fetched above and drawn below (KI#90), but never added, as in base AdvCiv, so the Index and its search left them out; found by Codex's review of SASPilot's 'pediasearch'. See KI#90.2. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		for item in corporationList:
			list.append([item[0],"Corporation",item])
		for item in civicList:
			list.append([item[0],"Civic",item])

		for item in conceptList:
			list.append([item[0],"Concept",item])
		for item in newConceptList:
			list.append([item[0],"NewConcept",item])
		# <!-- custom: add Builds to index (Claude Opus 4.5) -->
		for item in buildList:
			list.append([item[0],"Build",item])

		# <!-- custom: Each row's kind checked against INDEX_KINDS as the Index is built, so a misspelt label fails here even for entries a search would leave undrawn (Codex's suggestion). See KI#1086.2. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		for row in list:
			if not INDEX_KINDS.has_key(row[1]):
				raise KeyError("index kind %s is not in INDEX_KINDS" % row[1])
		list.sort()
		self.index = list

	# <!-- custom: The index entries the search shows, in index order, split out of placeIndex so SASPilot's 'pediasearch' returns the screen's own matches (the user's request, 2026-12-10). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	def SAS_collectIndexMatches(self, szFilter):
		matches = []
		for name, type, item in self.index:
			if item[1] < 0:
				continue
			if szFilter and name.lower().find(szFilter) == -1:
				continue
			matches.append((name, type, item))
		return matches

	def placeIndex(self):
		screen = self.top.getScreen()
		CONCEPT_CHAR = SASVisuals.Yield.COMMERCE_CHAR
		place_new_concept_legend_link(self.top, "CONCEPT_SAS_SEVOPEDIA_CATEGORIES_LEGEND")

		if self.SAS_indexWidgetNames:
			for szWidget in self.SAS_indexWidgetNames:
				try:
					screen.deleteWidget(szWidget)
				except:
					pass
			self.SAS_indexWidgetNames = []

		# <!-- custom: draw the shared top-header search bar from SevoPediaMain, and register this method as the active refresher so Main's search handlers can invoke it on each keystroke without needing any category-specific branching. (Claude code Opus 4.7) -->
		self.top.SAS_syncSearchPanel()
		self.top.SAS_activeListRefresher = self.placeIndex
		# <!-- custom: register Index's own arrow-key navigator and reset the cell list / cursor.
		# UP/DOWN steps cell-by-cell in reading order (left->right, top->bottom) by re-rendering the previous and current cells with text highlight; the widget has no per-cell focus API. (Claude code Opus 4.7 + GPT-5.5) -->
		self.top.SAS_activeKeyNavigator = self.SAS_navigateIndexTable
		self.SAS_indexCells = []
		self.SAS_indexCursorPos = -1

		nColumns = 3
		self.tableName = self.top.getNextWidgetName()
		self.iTableWidgetId = int(self.tableName.replace(self.top.WIDGET_ID, ""))
		# <!-- custom: search bar lives in the top header, so the Index table uses the full Y_INDEX area below it. (Claude code Opus 4.7) -->
		iTableY = self.Y_INDEX
		iTableH = self.H_INDEX
		# <!-- custom: For Build entries, table selection is the only reliable click signal, so keep the table selectable and capture row->Build mapping in handleInput.
		# We previously tried overlay buttons, but they ignored table scrolling and desynced from rows.
		# Also, if the table doesn't have focus on first open, NOTIFY_CHARACTER goes nowhere and the search bar appears "dead" until you navigate away and back.
		# Setting focus here keeps search responsive and avoids the broken first-load behavior. Credit: Claude Opus 4.5 + GPT-5.2-Codex. (GPT-5.2-Codex (summarized)) -->
		screen.addTableControlGFC(self.tableName, nColumns, self.X_INDEX, iTableY, self.W_INDEX, iTableH, True, True, self.LIST_BUTTON_SIZE, self.LIST_BUTTON_SIZE, TableStyles.TABLE_STYLE_STANDARD)
		screen.enableSelect(self.tableName, True)
		screen.setFocus(self.tableName)
		self.SAS_indexWidgetNames.append(self.tableName)
		for i in range(nColumns):
			screen.setTableColumnHeader(self.tableName, i, "", (self.W_INDEX - 10) / nColumns)

		iRow = -1
		iColumn = 0
		sLetter = "#"
		iX = self.X_LETTER
		iLetterY = self.Y_INDEX
		self.letterTextIDs = {}
		# <!-- custom: note: while adding leaderhead art_def in AdvCiv-SAS-NIF-Gallery mod we saw the error "UnicodeDecodeError: 'ascii' codec can't decode byte 0xc8 in position 0" and in Sevopedia Leader, fixed by respecting path case sensitivity (e.g. "Art/LeaderHeads").
		# So reverted a previous patch that would workaround that: prefer to fail loudly instead and fix path or asset cause directly rather. See KI#111. (GPT-5.3-Codex) -->
		szFilter = self.top.SAS_szSearchString.strip().lower()
		for name, type, item in self.SAS_collectIndexMatches(szFilter):
			if (name[:1] != sLetter):
				sLetter = name[:1]
				screen.appendTableRow(self.tableName)
				iRow += 1
				screen.setTableText(self.tableName, 1, iRow, SASTextScale.sasFontTagTitle + u"- " + sLetter + u" -" + SASTextScale.SAS_FONT_TAG_CLOSE, "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY)
				screen.appendTableRow(self.tableName)
				# create letter button
				textName = self.top.getNextWidgetName()
				letterText = SASTextScale.sasFontTagTitle + sLetter + SASTextScale.SAS_FONT_TAG_CLOSE
				screen.setText(textName, "Background", letterText, CvUtil.FONT_CENTER_JUSTIFY, iX, iLetterY, 0, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, iRow, -1)
				self.letterTextIDs[textName] = iRow
				self.SAS_indexWidgetNames.append(textName)
				iX += self.W_LETTER
				iRow += 1
				iColumn = 0
			else:
				iColumn += 1
				if (iColumn >= nColumns):
					screen.appendTableRow(self.tableName)
					iRow += 1
					iColumn = 0

			# <!-- custom: refactor, since sText was defined in existing code, it seems we can reuse it instead of hardcoding it again at each call; this also fixes ruff warning and according to chatgpt; similarly removed unused lines `sButton = ""` and `eWidget = None` and as for lines `iData1 = item[1]` and `iData2 = 1` also using them as variables similarly instead of hardcoding them each time (assuming they are not actually useful/executed instructions) -->
			sText = SASTextScale.sasFontTagLabel + item[0] + SASTextScale.SAS_FONT_TAG_CLOSE
			iData1 = item[1]
			iData2 = 1
			# <!-- custom: setTableText calls now go through _SAS_indexPlaceCell so cell args are also recorded for arrow-key cursor re-render. (Claude code Opus 4.7) -->
			# <!-- custom: An unknown kind raises KeyError here, as a misspelt label should. (Claude code Opus 5.5) -->
			(szGetter, szWidget, bData2, szConceptPage) = INDEX_KINDS[type]
			# <!-- custom: Specialists' buttons come from SASVisuals' cache, the other kinds' from their info. (Claude code Opus 5.5) -->
			if szGetter is None:
				sButton = SASVisuals.Specialist.getButton(iData1)
			else:
				sButton = getattr(gc, szGetter)(iData1).getButton()
			if szConceptPage is not None:
				self._SAS_indexPlaceCell(screen, iRow, iColumn, SASTextScale.sasFontTagLabel + (u"%s %s" % (CONCEPT_CHAR, item[0])) + SASTextScale.SAS_FONT_TAG_CLOSE, sButton, getattr(WidgetTypes, szWidget), getattr(CivilopediaPageTypes, szConceptPage), iData1)
			elif bData2:
				self._SAS_indexPlaceCell(screen, iRow, iColumn, sText, sButton, getattr(WidgetTypes, szWidget), iData1, iData2)
			else:
				self._SAS_indexPlaceCell(screen, iRow, iColumn, sText, sButton, getattr(WidgetTypes, szWidget), iData1, -1)
		self.iLastRow = iRow

	# <!-- custom: helper used during placeIndex so every cell's args are remembered for arrow-key re-render.
	# Keeps the placement loop one-line-per-type while ensuring SAS_indexCells stays in sync with what's actually drawn. (Claude code Opus 4.7) -->
	def _SAS_indexPlaceCell(self, screen, iRow, iColumn, sText, sButton, eWidget, iData1, iData2):
		screen.setTableText(self.tableName, iColumn, iRow, sText, sButton, eWidget, iData1, iData2, CvUtil.FONT_LEFT_JUSTIFY)
		self.SAS_indexCells.append((iRow, iColumn, sText, sButton, eWidget, iData1, iData2))

	# <!-- custom: cell-by-cell UP/DOWN navigation in reading order across the 3-column table.
	# The widget has no per-cell highlight API, so the "cursor" is drawn by re-rendering the previous and current cells via setTableText with COLOR_HIGHLIGHT_TEXT (the same color the items list uses elsewhere).
	# selectRow is called too, and the table is refocused first so its built-in row-selection visual can paint if the search bar had stolen focus. (Claude code Opus 4.7) -->
	def SAS_navigateIndexTable(self, iDirection):
		if not self.SAS_indexCells:
			return False
		iLast = len(self.SAS_indexCells) - 1
		if self.SAS_indexCursorPos < 0:
			if iDirection > 0:
				iNewPos = 0
			else:
				iNewPos = iLast
		else:
			iNewPos = self.SAS_indexCursorPos + iDirection
			if iNewPos < 0:
				iNewPos = 0
			elif iNewPos > iLast:
				iNewPos = iLast
		if iNewPos == self.SAS_indexCursorPos:
			return False
		screen = self.top.getScreen()
		new = self.SAS_indexCells[iNewPos]
		# <!-- custom: row-level visual = native blue via selectRow (deselect-prev-then-select-new, same call pattern SevoPediaMain.placeItems uses; this is the only call sequence that empirically paints addTableControlGFC selections in this widget). Cell-level visual = re-render previous cell with its original text and current cell wrapped in COLOR_HIGHLIGHT_TEXT, since selectRow has no per-cell granularity. Refocus the table first because the search bar steals focus on typing. (Claude code Opus 4.7 + GPT-5.5) -->
		screen.setFocus(self.tableName)
		screen.enableSelect(self.tableName, True)
		if self.SAS_indexCursorPos >= 0:
			prev = self.SAS_indexCells[self.SAS_indexCursorPos]
			screen.selectRow(self.tableName, prev[0], False)
			# <!-- custom: Re-render the previous cell with its original (uncolored) text. (Claude code Sonnet 4.6) -->
			screen.setTableText(self.tableName, prev[1], prev[0], prev[2], prev[3], prev[4], prev[5], prev[6], CvUtil.FONT_LEFT_JUSTIFY)
		screen.selectRow(self.tableName, new[0], True)
		# <!-- custom: Re-render the new cell wrapped in COLOR_HIGHLIGHT_TEXT to mark which of the row's cells is "current". (Claude code Sonnet 4.6) -->
		# <!-- custom: Was self.top.COLOR_HIGHLIGHT_TEXT, which the move of Sevopedia colors into SASVisuals.Color (2026-10-20) removed from SevoPediaMain without updating this reader, so Down on the Index page after a search raised "SevoPediaMain instance has no attribute 'COLOR_HIGHLIGHT_TEXT'", seen through SASPilot on 2026-11-13. See KI#1086. (Claude code Opus 5.5) -->
		sHighlighted = localText.changeTextColor(new[2], SASVisuals.Color.HIGHLIGHT_TEXT)
		screen.setTableText(self.tableName, new[1], new[0], sHighlighted, new[3], new[4], new[5], new[6], CvUtil.FONT_LEFT_JUSTIFY)
		self.SAS_indexCursorPos = iNewPos
		return True

	def handleInput (self, inputClass):
		BugUtil.debugInput(inputClass)
		# <!-- custom: search typing + CLEAR live in SevoPediaMain.handleInput; this method only handles letter buttons and table-row clicks specific to the Index page. (Claude code Opus 4.7) -->
		if (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED and inputClass.getFunctionName() + str(inputClass.getID()) in self.letterTextIDs):
			screen = self.top.getScreen()
			screen.selectRow(self.tableName, self.iLastRow, True)
			screen.selectRow(self.tableName, inputClass.getData1(), True)
			return 1

		return 0
