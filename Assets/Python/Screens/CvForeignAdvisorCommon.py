## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#

# Thanks to Requies and Elhoim from CivFanatics for this interface mod

# This file has been edited for K-Mod in various places. Some changes marked, others not.

# <!-- custom: The Foreign Trade (F4) and Foreign Diplomacy (F3) advisors' shared screen code: opening, page routing, layout bounds, the footer tabs, redrawing, widget cleanup, the debug perspective picker and generic input.
# Their pages live in CvForeignTradeAdvisor.py and CvForeignDiplomacyAdvisor.py, each with its own tabs from CvScreenEnums.ADVISOR_TABS; both had been one class, CvForeignAdvisor, a leftover of BUG's Foreign and Exotic Foreign Advisors that SAS merged and then split by game topic, diplomacy and trade.
# The page methods share nothing: a trace of what each advisor's pages call found only getScreen and getNextWidgetName in common, so this common file holds the plumbing, and each advisor fills a few hooks with its own pages' part (the user and Codex's design, 2026-11-30). See KI#1110. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

from CvPythonExtensions import *
# <!-- custom: CvUtil for the text justification constants, CvScreenEnums for the tab registry, SASUtils for the shared advisor layout, tab label and footer helpers, SASVisuals for the footer's yellow and SASTextScale for the title and exit fonts. (Claude code Opus 5.5) -->
import CvUtil
import CvScreenEnums
# <!-- custom: SASGameRecordActions for the TAB_SHOWN row this advisor writes when it shows a tab (SGR221). (Claude code Opus 5.5) -->
import SASGameRecordActions
from SASUtils import *
import SASVisualUtils as SASVisuals
import SASTextScale
# <!-- custom: Disabled with its only use, in interfaceScreen below: BtS's TechTree graph, unread even in BtS's own CvExoticForeignAdvisor.py. See KI#1108.2. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
#import TechTree

# globals
# <!-- custom: gc and BUG's ForeignAdvisorPrint debug helper went with the split, as nothing here reads them any more. (Claude code Opus 5.5) -->
localText = CyTranslator()

# <!-- custom: The shared Foreign advisor screen; CvForeignTradeAdvisor and CvForeignDiplomacyAdvisor give it their registry key, screen ID and name prefix. (Claude code Opus 5.5) -->
class CvForeignAdvisorCommon:
	"Foreign Advisor Screen"

	# <!-- custom: This advisor leaves the scoreboard the space getAdvisorScoreboardSpace gives, so the scoreboard shortens leader names to fit beside it; CvScreensInterface finds open advisors by this marker. (Claude code Opus 5.5) -->
	SAS_LEAVES_SCOREBOARD_SPACE = True

	# <!-- custom: szNamePrefix names its screens, such as ForeignTradeAdvisorBONUS, and widgets; eScreenEnum is its screen ID.
	# They had been set in this __init__ for F4 and overridden in F3's subclass afterwards; the subclass fills initPages, called last, with its pages' state. (Claude code Opus 5.5) -->
	def __init__(self, szNamePrefix, eScreenEnum):
		# <!-- custom: iScreen is the page shown, its position among this advisor's own tabs in CvScreenEnums.ADVISOR_TABS, 0 to 3 for both F3 and F4 as every other advisor counts its pages; -1 before the first opening.
		# It had been one number across both advisors, so a footer click could carry it through the DLL to showForeignAdvisorScreen, which told F3 from F4 by the number alone (the user and Codex's design, 2026-11-30). See KI#1110. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.iScreen = -1
		self.nWidgetCount = 0
		# <!-- custom: Each advisor's widget, line and drop-down names take its prefix, ForeignTradeAdvisor or ForeignDiplomacyAdvisor, as page numbers repeat between them: BUG's nWidgetCount * NUM_FOREIGN_SCREENS + iScreen had kept the names unique across both advisors when they shared one numbering, 8 pages. (Claude code Opus 5.5) -->
		self.WIDGET_ID = szNamePrefix + "Widget"
		self.SCREEN_NAME = szNamePrefix
		self.SCREEN_ENUM = eScreenEnum
		self.DEBUG_DROPDOWN_ID = szNamePrefix + "DropdownWidget"
		# <!-- custom: The debug drop-down's full name, set where it is drawn and compared in handleInput, rather than rebuilt there; empty while none is drawn, so no click can match it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.szDropdownName = ""
		self.EXIT_ID = "ForeignAdvisorExitWidget"
		self.BACKGROUND_ID = "ForeignAdvisorBackground"

		# <!-- custom: these are screen-independent edge constants (safe in __init__); runtime geometry that depends on actual resolution is computed in interfaceScreen.
		# Constants are shared through SASUtils so advisor screens use one source of truth. (GPT-5.3-Codex) -->
		self.W_LEFT_SPACE_FOR_COMMERCE_SLIDERS = SAS_ADVISOR_LEFT_SPACE_FOR_COMMERCE_SLIDERS
		self.H_TOP_SPACE_FOR_TECH_BAR = SAS_ADVISOR_TOP_SPACE_FOR_TECH_BAR
		self.H_BOTTOM_SPACE = SAS_ADVISOR_BOTTOM_SPACE
		self.Y_TITLE = SAS_ADVISOR_TITLE_Y
		self.iActiveLeader = -1
		# <!-- custom: The Relations and Glance tabs' portrait, legend, arc and line sizes, the leader selection and the Shift state moved to CvForeignDiplomacyAdvisor, the only reader.
		# X_LEADER, Y_LEADER, X_LINK, DX_LINK, RADIUS_LEADER_ARC and BUTTON_SIZE went, as nothing read them; X_LINK had been duplicated by the 2026-03-20 merge with the Exotic Foreign Advisor (KI#1098.3). See KI#1110. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

		# <!-- custom: This advisor's registry key and tabs, and its footer widgets' prefix, which handleInput recognizes. (Claude code Opus 5.5) -->
		# <!-- custom: The registry name from the screen ID, as the other advisors take theirs, rather than passed in beside it. (Claude code Opus 5.5) -->
		self.ADVISOR_KEY = CvScreenEnums.getAdvisorKey(eScreenEnum)
		self.FOREIGN_TAB_KEYS = CvScreenEnums.getAdvisorTabKeys(self.ADVISOR_KEY)
		self.TAB_WIDGET_PREFIX = CvScreenEnums.getAdvisorTabWidgetPrefix(self.ADVISOR_KEY)
		# <!-- custom: The page count from the registry, 4 for F3 and F4, which spaces the widget and line names below; it had been BUG's NUM_FOREIGN_SCREENS = 8, the count of both advisors' shared numbering, typed in and left at 8 after each advisor got its own 4 pages. See KI#1110. (Claude code Opus 5.5) -->
		self.NUM_PAGES = len(self.FOREIGN_TAB_KEYS)

		# K-Mod
		self.LABEL_WIDTH_LIST = []
		self.iLanguageLoaded = -1
		# K-Mod end

		self.initPages()
		# <!-- custom: A tab of this advisor in the registry without a draw function fails when the advisor is built, rather than when the tab is first opened. (Claude code Opus 5.5) -->
		for szKey in self.FOREIGN_TAB_KEYS:
			if not self.DRAW_DICT.has_key(szKey):
				raise KeyError("%s tab %s of CvScreenEnums.ADVISOR_TABS has no draw function in DRAW_DICT" % (self.SCREEN_NAME, szKey))

	# <!-- custom: The hooks each advisor fills: initPages its pages' state, DRAW_DICT and TITLE_TEXT_KEY included, initPageText its pages' texts, updatePageLayout its pages' geometry, updatePageGlyphs the symbols its pages read at each opening, resetPageState what its pages reset at each opening, clearPageExtras what they draw besides widgets, handlePageInputFirst the clicks its pages handle before the shared ones (None when not handled), handlePageInputLast what it handles after them, and updatePage its per-frame refresh. (Claude code Opus 5.5) -->
	def initPages(self):
		raise NotImplementedError("%s defines no pages" % self.__class__.__name__)

	def initPageText(self):
		pass

	def updatePageLayout(self):
		pass

	def updatePageGlyphs(self):
		pass

	def resetPageState(self):
		pass

	def clearPageExtras(self):
		pass

	def handlePageInputFirst(self, inputClass):
		return None

	def handlePageInputLast(self, inputClass):
		return 0

	def updatePage(self):
		pass

	# <!-- custom: initialize text and icon caches once for performance, based on Info Screen and Victory Screen pattern (claude code sonnet 4.5) -->
	def initText(self):
		# only execute this function once per language...
		if self.iLanguageLoaded == CyGame().getCurrentLanguage() or not CyGame().isFinalInitialized():
			return
		self.iLanguageLoaded = CyGame().getCurrentLanguage()

		# <!-- custom: precompute commonly used text strings to avoid repeated lookups (claude code sonnet 4.5) -->
		# <!-- custom: Translated only: the font tags are added at each opening in updateTitleText, as a live font override had left F3's title at its old size after the split moved this cache, which held them, from F3's own opening code into this once-per-language cache (Codex's review). See KI#1110. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.EXIT_LABEL = localText.getText("TXT_KEY_PEDIA_SCREEN_EXIT", ()).upper()
		self.TITLE_LABEL = localText.getText(self.TITLE_TEXT_KEY, ()).upper()

		self.initPageText()

	def updateTitleText(self):
		self.EXIT_TEXT = SASTextScale.sasFontTagTitle + self.EXIT_LABEL + SASTextScale.SAS_FONT_TAG_CLOSE
		self.SCREEN_TITLE = SASTextScale.sasFontTagTitle.bold + self.TITLE_LABEL + SASTextScale.SAS_FONT_TAG_CLOSE

	def updateRuntimeLayout(self, screen):
		# <!-- custom: runtime layout wrapper (same structure as CvInfoScreen) so resolution-dependent bounds/anchors are centralized. (GPT-5.3-Codex) -->
		self.X_SCREEN, self.Y_SCREEN, self.W_SCREEN, self.H_SCREEN = getAdvisorRuntimeBounds(screen, self.W_LEFT_SPACE_FOR_COMMERCE_SLIDERS, getAdvisorScoreboardSpace(screen.getXResolution(), SASTextScale.getSASUIFontLabel()), self.H_TOP_SPACE_FOR_TECH_BAR, self.H_BOTTOM_SPACE)
		self.X_TITLE, self.X_EXIT, self.Y_EXIT, self.Y_LINK, self.Y_BOTTOM_PANEL = getAdvisorRuntimeAnchors(self.W_SCREEN, self.H_SCREEN)
		self.updatePageLayout()

	def updateRuntimeTabLinkWidths(self):
		# <!-- custom: tab-link widths depend on runtime X_EXIT; recompute every open using shared helper. (GPT-5.3-Codex) -->
		# <!-- custom: The labels from SASUtils' getAdvisorTabLabels, kept for drawContents, so the footer draws the labels it measured; both had looked them up again from their own copy of the text keys. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.TAB_LABELS = getAdvisorTabLabels(self.ADVISOR_KEY)
		self.LABEL_WIDTH_LIST[:] = getAdvisorRuntimeLinkWidths(CyInterface(), self.TAB_LABELS, self.EXIT_TEXT, self.X_EXIT)

	# <!-- custom: iScreen is a page of this advisor, 0 to its last tab, or -1 for the page last shown (the first on the first opening).
	# The page is settled before getScreen, as each page is its own screen, named by its key; a page outside this advisor's tabs fails loudly. (Claude code Opus 5.5) -->
	def interfaceScreen (self, iScreen):
		if (iScreen < 0):
			if (self.iScreen < 0):
				iScreen = 0
			else:
				iScreen = self.iScreen
		self.requirePage(iScreen)

		if (self.iScreen != iScreen):
			self.killScreen()
			self.iScreen = iScreen

		screen = self.getScreen()
		self.updateRuntimeLayout(screen)

		# <!-- custom: initialize language-dependent text once, then recompute tab widths from runtime geometry. (GPT-5.3-Codex) -->
		self.initText()
		self.updateTitleText()
		self.updateRuntimeTabLinkWidths()

		# <!-- custom: Removed a disabled ATTITUDE_DICT, BtS's attitude colour labels, which nothing read. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.updatePageGlyphs()

		# <!-- custom: Disabled: this rebuilt BtS's TechTree graph on every opening and tab click of both Foreign Advisors, 92 x 92 = 8,464 tech pairs as of now, growing with the square of the tech count, and nothing read self.objTechTree.
		# Kept as a disabled reference, untested while disabled. See KI#1108.2. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		#self.objTechTree = TechTree.TechTree()

		if screen.isActive():
			return
		screen.setRenderInterfaceOnly(True)
		screen.showScreen( PopupStates.POPUPSTATE_IMMEDIATE, False)
		# <!-- custom: The tab shown, for SASGameRecord's TAB_SHOWN row (SGR221): each page is its own screen, so opening and a tab change both pass here, while a redraw does not. (Claude code Opus 5.5) -->
		SASGameRecordActions.logTabShown(self.SGR_SCREEN, self.ADVISOR_KEY, self.iScreen)

		# <!-- custom: preserve the selected debug perspective when reopening Foreign Advisor; base code reset to the active player every open. (GPT-5.5) -->
		self.iActiveLeader = getAdvisorValidPerspectivePlayer(self.iActiveLeader)
		self.resetPageState()

		############################################
		### BEGIN CHANGES ENHANCED INTERFACE MOD ###
		############################################
		# <!-- custom: Removed the disabled window sizes of RJG, BUG's widescreen and K-Mod, which SAS's runtime layout replaced (updateRuntimeLayout). (Claude code Opus 5.5 + GPT-6.2-Sol) -->

		# Set the background and exit button, and show the screen
		screen.setDimensions(self.X_SCREEN, self.Y_SCREEN, self.W_SCREEN, self.H_SCREEN)
		screen.addDrawControl(self.BACKGROUND_ID, SASVisuals.InterfaceArt.SCREEN_BG_OPAQUE, 0, 0, self.W_SCREEN, self.H_SCREEN, WidgetTypes.WIDGET_GENERAL, -1, -1 )
		screen.addPanel( "TopPanel", u"", u"", True, False, 0, 0, self.W_SCREEN, 55, PanelStyles.PANEL_STYLE_TOPBAR )
		screen.addPanel( "BottomPanel", u"", u"", True, False, 0, self.Y_BOTTOM_PANEL, self.W_SCREEN, 55, PanelStyles.PANEL_STYLE_BOTTOMBAR )
		##########################################
		### END CHANGES ENHANCED INTERFACE MOD ###
		##########################################

		# Set the background and exit button, and show the screen
		# <!-- custom: in the foreign advisor and similar screens, we can't see all info in one screen when there are too many players, yet the window does not use all the game window space.
		# Make it larger, similarly to what we did for sevopedia, so that we don't have to scroll or less so.
		# Code added with the help of gemini 3 pro and then fixed with claude sonnet 4.5's review thanks ;check if accurate -->
		# <!-- custom: keep advisor anchored like non-BUG military advisor (left/top offsets + explicit width/height), not centered. (GPT-5.3-Codex) -->

		screen.showWindowBackground(False)
		screen.setText(self.EXIT_ID, "", self.EXIT_TEXT, CvUtil.FONT_RIGHT_JUSTIFY, self.X_EXIT, self.Y_EXIT, 0, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_CLOSE_SCREEN, -1, -1 )

		self.nWidgetCount = 0

		# <!-- custom: Cleared at each page's first drawing and set only once the drop-down is drawn: a name kept from a page drawn in debug mode had let a later page, opened after debug mode was turned off, accept that drop-down's event (Codex's review, reproduced with stubs). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.szDropdownName = ""
		if (CyGame().isDebugMode()):
			szDropdownName = self.getWidgetName(self.DEBUG_DROPDOWN_ID)
			if addAdvisorDebugDropdown(screen, szDropdownName, self.iActiveLeader): # advc.007: Exclude Barbarians
				self.szDropdownName = szDropdownName

		CyInterface().setDirty(InterfaceDirtyBits.Foreign_Screen_DIRTY_BIT, False)

		# Draw leader heads
		self.drawContents(True)

	# Drawing Leaderheads
	def drawContents(self, bInitial):

		if (self.iScreen < 0):
			return

		# <!-- custom: Removed objActiveLeader, iActiveTeam and objActiveTeam, which only fed one another. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		self.deleteAllWidgets()

		screen = self.getScreen()

		# Header...
		screen.setLabel(self.getNextWidgetName(), "", self.SCREEN_TITLE, CvUtil.FONT_CENTER_JUSTIFY, self.X_TITLE, self.Y_TITLE, 0, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )

		self.DRAW_DICT[self.getPageKey()] (bInitial)

		# Link to other Foreign advisor screens
		#xLink = self.DX_LINK / 2;
		# <!-- custom: LABEL_WIDTH_LIST is recomputed at screen entry because runtime width depends on X_EXIT and the active Foreign tab cluster. (Claude code Sonnet 4.5 + GPT-5.5) -->

		aszTabWidgetIDs = []
		for szScreen in self.FOREIGN_TAB_KEYS:
			aszTabWidgetIDs.append(self.TAB_WIDGET_PREFIX + szScreen)
		# <!-- custom: When removing the old interdependent Foreign/Exotic Foreign setup, our first unified Foreign + Diplomacy-shell code had repeated clicks on the 2nd tab of Foreign Diplomacy Advisor (Glance) jump to the 2nd tab of Foreign Trade Advisor (Bonuses).
		# That is not consistent with how other links behave and is unnecessary for players.
		# Passing self.iScreen as the active page id keeps the selected label inert while inactive tabs carry their page. (GPT-5.3-Codex + GPT-5.5 + Claude code Opus 5.5) -->
		# <!-- custom: The tabs are WIDGET_GENERAL with their page in data1, handled in handleInput as every other advisor's are; they had been WIDGET_FOREIGN_ADVISOR, BUG's widget, which went through the DLL to showForeignAdvisorScreen with a number shared by both advisors.
		# Named by key rather than by the running counter, so a press finds them by name, and the page stays inert while shown, as before. (Claude code Opus 5.5) -->
		drawAdvisorFooterTabs(screen, aszTabWidgetIDs, self.TAB_LABELS, self.LABEL_WIDTH_LIST, self.iScreen, self.Y_LINK, 0, SASVisuals.Color.YELLOW)

	def killScreen(self):
		if (self.iScreen >= 0):
			screen = self.getScreen()
			screen.hideScreen()
			self.iScreen = -1
		return

	# <!-- custom: Each page stays its own screen, as in BUG, now named by its key, such as ForeignTradeAdvisorBONUS, rather than by the shared number: switching pages hides the old screen and shows a new one, which leaves none of the old page's widgets, grids or lines behind.
	# SCREEN_ENUM is FOREIGN_ADVISOR here and FOREIGN_DIPLOMACY_ADVISOR in F3's subclass. (Claude code Opus 5.5) -->
	def getScreen(self):
		return CyGInterfaceScreen(self.SCREEN_NAME + self.getPageKey(), self.SCREEN_ENUM)

	# <!-- custom: Fails loudly on a page outside this advisor's tabs, -1 aside, which reopens the last; showForeignAdvisorScreen calls it before logging, as a stale number such as 5, Glance under the old shared numbering, had been logged before interfaceScreen refused it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	def requirePage(self, iPage):
		if iPage >= len(self.FOREIGN_TAB_KEYS):
			raise ValueError("%s has no page %d; its tabs are %s" % (self.SCREEN_NAME, iPage, self.FOREIGN_TAB_KEYS))

	# <!-- custom: The key of the page shown, such as GLANCE, which the screen's tests compare, instead of the shared SCREEN_DICT numbers; -1, before the first opening, has none. (Claude code Opus 5.5) -->
	def getPageKey(self):
		if self.iScreen < 0:
			return "NONE"
		return self.FOREIGN_TAB_KEYS[self.iScreen]

	# <!-- custom: BUG's names, count * pages + page, stay unique across this advisor's pages, each its own screen. (Claude code Opus 5.5) -->
	def getNextWidgetName(self):
		szName = self.WIDGET_ID + str(self.nWidgetCount * self.NUM_PAGES + self.iScreen)
		self.nWidgetCount += 1
		return szName

	def getWidgetName(self, szBaseName):
		szName = szBaseName + str(self.iScreen)
		return szName

	def deleteAllWidgets(self):
		screen = self.getScreen()
		i = self.nWidgetCount - 1
		while (i >= 0):
			self.nWidgetCount = i
			screen.deleteWidget(self.getNextWidgetName())
			i -= 1

		self.nWidgetCount = 0
		self.clearPageExtras()

	def update(self, fDelta):
		if (CyInterface().isDirty(InterfaceDirtyBits.Foreign_Screen_DIRTY_BIT) == True):
			CyInterface().setDirty(InterfaceDirtyBits.Foreign_Screen_DIRTY_BIT, False)
			self.drawContents(False)
		else:
			self.updatePage()
		return

	# Handles the input for this screen...
	def handleInput (self, inputClass):
		# <!-- custom: A footer tab opens its page of this advisor, as the Policy advisor's tabs do; the shown tab is inert, as its widget is WIDGET_GENERAL with data1 -1. (Claude code Opus 5.5) -->
		if inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED and inputClass.getFunctionName().startswith(self.TAB_WIDGET_PREFIX):
			iPage = inputClass.getData1()
			if iPage >= 0 and iPage != self.iScreen:
				self.interfaceScreen(iPage)
			return 1
		# <!-- custom: The page's own clicks first, as the Glance tab's attitude cells and buttons were tested before the shared leader clicks below. (Claude code Opus 5.5) -->
		iHandled = self.handlePageInputFirst(inputClass)
		if iHandled is not None:
			return iHandled
		if (inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED):
			# advc.004: Removed BugDLL call from second condition
			if inputClass.getButtonType() == WidgetTypes.WIDGET_LEADERHEAD or inputClass.getButtonType() == WidgetTypes.WIDGET_LEADERHEAD_RELATIONS:
				# <!-- custom: A left click selected the leader and redrew; the selection is F3's, so CvForeignDiplomacyAdvisor handles it first, and here a left click is only consumed, as before, for F4's portraits. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				if (inputClass.getFlags() & MouseFlags.MOUSE_LBUTTONUP):
					return 1
				elif (inputClass.getFlags() & MouseFlags.MOUSE_RBUTTONUP):
					if inputClass.getData1() != self.iActiveLeader:
						self.getScreen().hideScreen()
						return 1
			# <!-- custom: Removed the Enhanced Interface Mod's empty branch for WIDGET_PEDIA_JUMP_TO_BONUS, which fell through to the same page input either way. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

		elif (inputClass.getNotifyCode() == NotifyCode.NOTIFY_LISTBOX_ITEM_SELECTED):
			if (self.szDropdownName and inputClass.getFunctionName() + str(inputClass.getID()) == self.szDropdownName):
				self.iActiveLeader = getAdvisorDebugDropdownSelectedPlayer(self.getScreen(), self.szDropdownName)
				self.drawContents(True)
				return 1
		# <!-- custom: The Shift key branch moved to CvForeignDiplomacyAdvisor, whose Relations tab reads it. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

		return self.handlePageInputLast(inputClass)

