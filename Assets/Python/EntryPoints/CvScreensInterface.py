## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
import CvMainInterface
import CvTechChooser
# <!-- custom: CvForeignTradeAdvisor (F4) was CvForeignAdvisor, which held both Foreign advisors' pages until 2026-11-30; both now share CvForeignAdvisorCommon. See KI#1110. (Claude code Opus 5.5) -->
import CvForeignTradeAdvisor
import CvForeignDiplomacyAdvisor
import CvPolicyAdvisorScreen
import CvVictoryScreen

import CvOptionsScreen
import CvReplayScreen
import CvHallOfFameScreen
import CvDanQuayle
import CvUnVictoryScreen

import CvDawnOfMan
import CvTechSplashScreen
import CvTopCivs
import CvInfoScreen
import CvWorldAdvisorScreen

import CvIntroMovieScreen
import CvVictoryMovieScreen
import CvWonderMovieScreen
import CvEraMovieScreen
import CvSpaceShipScreen

# <!-- custom: SevoScreenEnums.py was removed; its IDs now live in class SevoScreenEnums in CvScreenEnums.py and arrive through the existing import below, so the separate module import is unnecessary. (GPT-6.1-Sol) -->

import CvWorldBuilderScreen
import CvWorldBuilderDiplomacyScreen

import CvDebugTools
import CvDebugInfoScreen
import GameFontDisplay # advc.gfd
#import CvDiplomacy

import CvUtil
import CvPopupInterface
import CvScreenUtilsInterface
import ScreenInput as PyScreenInput
from CvScreenEnums import *
from CvPythonExtensions import *
import SASDefineGuard
# <!-- custom: getAdvisorScoreboardSpace and the label font size give the space an open advisor leaves the scoreboard; see getOpenAdvisorScoreboardSpace. (Claude code Opus 5.5) -->
from SASUtils import getAdvisorScoreboardSpace
import SASTextScale
# <!-- custom: Major advisor/screen entry points are Python-owned, so revision 151 records their fixed screen IDs here rather than guessing from DLL widgets.
# Emit SHOW_REQUEST before drawing: a drawing failure otherwise loses its causal row, and interfaceScreen may return without actually opening.
# This is intent, not visibility confirmation. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
import SASGameRecordActions
# <!-- custom: SASPilot serves its agents' mailbox from screen updates; it returns at once unless SASPilot is on. (Claude code Opus 5.5) -->
import SASPilot
import SASPopupChoices # <!-- custom: The Python popup handlers use named IDs from the catalog that creates their buttons, avoiding a second numeric convention in gameplay dispatch. (GPT-6.1-Sol) -->
# <!-- custom: SASSessionTunables holds the settings only Python reads, moved out of GlobalDefines_advciv_sas.xml, among them the informing screens' switches. (Claude code Opus 5.5) -->
import SASSessionTunables
# <!-- custom: Structured interface diagnostics now use CvUtil.pyPrintRecord, so the former BugUtil-only writer import is no longer needed; the same shared stream layer still supplies row timestamps. (GPT-6.1-Sol + ChatGPT-5.6-Sol) -->
# K-Mod
import BugOptionsScreen
def showBugOptionsScreen(argsList=None):
	SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_BUG_OPTIONS, SASGameRecordActions.SHOW_REQUEST)
	BugOptionsScreen.showOptionsScreen()
# K-Mod end

g_bIsScreenActive = -1

def toggleSetNoScreens():
	global g_bIsScreenActive
	# <!-- custom: Name the last notified screen on OFF as context; this callback reports no screens, not a verified per-screen close event. (GPT-6.1-Sol) -->
	CvUtil.pyPrintRecord("SCREEN_OFF", "previousScreenId=%d previousScreenType=%s" % (g_bIsScreenActive, getSASScreenName(g_bIsScreenActive, bUsingSevopedia)))
	g_bIsScreenActive = -1
	# <!-- custom: Real menu/game Sevopedia tests emitted this EXE no-screens notification without a recorded onClose hide edge.
	# Observe that lifecycle boundary directly; querying isActive here could still see the old flag during dispatch.
	# The native helper ignores duplicate hides and preserves the last overlay's menu/player context. (GPT-6.1-Sol) -->
	game = CyGame()
	if game.isSASRuntimeStatusRecordingEnabled():
		game.updateSASRuntimeStatusCivilopedia(False, False)

def toggleSetScreenOn(argsList):
	global g_bIsScreenActive
	# <!-- custom: Screen IDs alone require a source lookup; reuse the canonical enum names while preserving the ID and the existing notification semantics.
	# Use record=SCREEN_TURNED_ON so the diagnostic kind is searchable by the same key=value convention as its screen fields. (GPT-6.1-Sol) -->
	CvUtil.pyPrintRecord("SCREEN_TURNED_ON", "screenId=%d screenType=%s" % (argsList[0], getSASScreenName(argsList[0], bUsingSevopedia)))
	g_bIsScreenActive = argsList[0]

# BUG - Options - start
# advc.009b: Renamed from "init"; now called via BugScreenInit.py.
def initBugAdvisors():
	createDomesticAdvisor()
	createMilitaryAdvisor()
	createCivilopedia()
	createTechSplash()
# BUG - Options - end

#diplomacyScreen = CvDiplomacy.CvDiplomacy()

mainInterface = CvMainInterface.CvMainInterface()
def showMainInterface():
	# <!-- custom: SASPilotUI records the main interface's widgets as this builds them, the only time the advisor, minimap and scoreboard buttons are created; rerunning this later to record them left the minimap blank (2026-11-20).
	# Both calls return at once unless SASPilot is on. (Claude code Opus 5.5) -->
	SASPilot.aroundMainInterfaceBuild(True)
	# <!-- custom: The after call in finally, so a failing build does not leave the recorder on (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	try:
		mainInterface.interfaceScreen()
	finally:
		SASPilot.aroundMainInterfaceBuild(False)

def reinitMainInterface():
	mainInterface.initState()

def resetEndTurnObjects(): # advc.009b: for onSwitchHotSeatPlayer (BugUtil)
	mainInterface.resetEndTurnObjects()

def numPlotListButtons():
	return mainInterface.numPlotListButtons()

techChooser = CvTechChooser.CvTechChooser()
def showTechChooser():
	if (-1 != CyGame().getActivePlayer()):
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_TECH_CHOOSER, SASGameRecordActions.SHOW_REQUEST)
		techChooser.interfaceScreen()

hallOfFameScreen = CvHallOfFameScreen.CvHallOfFameScreen(HALL_OF_FAME)
def showHallOfFame(argsList):
	hallOfFameScreen.interfaceScreen(argsList[0])

# <!-- custom: While a marked advisor (see isScoreboardSpaceAdvisor) is open the scoreboard may shorten leader names to fit beside it, so redraw it when one opens, and in onClose when it closes, as the Tech Advisor does; mainInterface tells whether that changes anything.
# A first version redrew for any advisor these show functions open, including BUG's own Domestic and Military advisors, which carry no marker (Claude code Opus 5.5 + GPT-6.2-Sol). -->
def redrawScoreboardForAdvisor(advisor, bOpening=True):
	if not getattr(advisor, "SAS_LEAVES_SCOREBOARD_SPACE", False):
		return
	iSpace = 0
	if bOpening:
		iSpace = getAdvisorScoreboardSpace(CyGInterfaceScreen("MainInterface", MAIN_INTERFACE).getXResolution(), SASTextScale.getSASUIFontLabel())
	if mainInterface.isScoreboardRedrawNeededForAdvisor(bOpening, iSpace):
		CyInterface().setDirty(InterfaceDirtyBits.Score_DIRTY_BIT, True)

# <!-- custom: Which screens leave the scoreboard the space getAdvisorScoreboardSpace gives: those whose screen object in HandleInputMap carries SAS_LEAVES_SCOREBOARD_SPACE, so no separate list of screen IDs can miss one; the advisor_scoreboard_space CI check makes each advisor calling getAdvisorScoreboardSpace carry it.
# BUG's Customizable Domestic Advisor and BUG Military Advisor, both off by default, share their screen IDs but size themselves, so they carry no marker; neither does the Tech Advisor, whose space getOpenAdvisorScoreboardSpace reads apart.
# The Policy and Foreign Diplomacy advisors also stand in for the Religion, Corporation and Espionage screen IDs; isScreenUp reports the ID shown, which these never are.
# A list of screen IDs, first kept in CvMainInterface.py, was replaced by this marker: the layout leaves the space, and the SAS and BUG advisors share an ID while leaving different room, which a list would need exceptions for (the user, 2026-11-20). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def isScoreboardSpaceAdvisor(eScreen):
	return getattr(HandleInputMap.get(eScreen), "SAS_LEAVES_SCOREBOARD_SPACE", False)

# <!-- custom: isScreenUp takes the screen ID alone, while CyGInterfaceScreen.isActive also needs a name that the Foreign advisors vary per tab; for these advisors it turned false on close, unlike for the Tech Advisor. (Claude code Opus 5.5) -->
def isScoreboardSpaceAdvisorUp():
	for eScreen in HandleInputMap.keys():
		if isScoreboardSpaceAdvisor(eScreen) and CyInterface().isScreenUp(eScreen):
			return True
	return False

# <!-- custom: The space the open advisor leaves the scoreboard on the screen's right, or None with none open; the main interface fits the scoreboard into it.
# It is queried at each scoreboard draw, so the engine stays the source of truth for which screen is open (Claude code Opus 5.5 + GPT-6.2-Sol).
# isScreenUp(TECH_CHOOSER) stays true after the Tech Advisor closes, so a first version cut names to its room on the map and beside other advisors too; isActive reports it correctly, as the earlier right-aligned names used. (Claude code Opus 5.5) -->
# <!-- custom: The commerce sliders use the usual advisor width on the map too, so a standard advisor does not move them. (GPT-6.2-Sol) -->
def getOpenAdvisorScoreboardSpace(bUseStandardOnMap=False):
	if CyGInterfaceScreen("TechChooser", TECH_CHOOSER).isActive():
		return techChooser.iRightSpaceForScoreboard
	if bUseStandardOnMap or isScoreboardSpaceAdvisorUp():
		return getAdvisorScoreboardSpace(CyGInterfaceScreen("MainInterface", MAIN_INTERFACE).getXResolution(), SASTextScale.getSASUIFontLabel())
	return None

policyAdvisorScreen = CvPolicyAdvisorScreen.CvPolicyAdvisorScreen()
# <!-- custom: canonical policy advisor screen entrypoint. (GPT-5.3-Codex) -->
def showPolicyAdvisorScreen():
	if (-1 != CyGame().getActivePlayer()):
		# <!-- custom: preserve last visited Policy tab on reopen, matching tabbed-advisor behavior used elsewhere. (GPT-5.3-Codex) -->
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_POLICY_ADVISOR, SASGameRecordActions.SHOW_REQUEST)
		redrawScoreboardForAdvisor(policyAdvisorScreen)
		policyAdvisorScreen.interfaceScreen()

# <!-- custom: Religion advisor is integrated as a native Policy advisor tab; open Policy tab index for Religion instead of standalone CvReligionScreen. (GPT-5.3-Codex) -->
def showReligionScreen():
	if (-1 != CyGame().getActivePlayer()):
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_POLICY_ADVISOR, SASGameRecordActions.SHOW_REQUEST, policyAdvisorScreen.PAGE_RELIGION)
		redrawScoreboardForAdvisor(policyAdvisorScreen)
		policyAdvisorScreen.interfaceScreen([policyAdvisorScreen.PAGE_RELIGION])

# <!-- custom: Corporation advisor is integrated as a native Policy advisor tab; open Policy tab index for Corporation instead of standalone CvCorporationScreen. (GPT-5.3-Codex) -->
def showCorporationScreen():
	if (-1 != CyGame().getActivePlayer()):
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_POLICY_ADVISOR, SASGameRecordActions.SHOW_REQUEST, policyAdvisorScreen.PAGE_CORPORATION)
		redrawScoreboardForAdvisor(policyAdvisorScreen)
		policyAdvisorScreen.interfaceScreen([policyAdvisorScreen.PAGE_CORPORATION])

optionsScreen = CvOptionsScreen.CvOptionsScreen()
def showOptionsScreen():
	# <!-- custom: Options is available from the EXE main menu; sample its state only on this explicit screen entry instead of polling frames.
	# The cached native gate precedes the diagnostic-only interface query. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	game = CyGame()
	if game.isSASRuntimeStatusRecordingEnabled():
		game.updateSASRuntimeStatusMainMenuState(CyInterface().isInMainMenu())
	SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_OPTIONS, SASGameRecordActions.SHOW_REQUEST)
	optionsScreen.interfaceScreen()

# <!-- custom: split Foreign advisors: canonical Foreign (F4) is the trade cluster, while diplomacy/intel is the derivative F3 slot shell. (GPT-5.3-Codex) -->
foreignTradeAdvisor = CvForeignTradeAdvisor.CvForeignTradeAdvisor()
foreignDiplomacyAdvisor = CvForeignDiplomacyAdvisor.CvForeignDiplomacyAdvisor()
# <!-- custom: F4, the Foreign Trade Advisor, as the DLL opens it (CONTROL_FOREIGN_SCREEN through CvPythonCaller::showForeignAdvisorScreen, with -1 for the page last shown); a number is a page of F4 alone.
# Until 2026-11-30 this also took the tab clicks of both advisors, WIDGET_FOREIGN_ADVISOR through the DLL with a number shared by F3 and F4, and opened F3 for its four numbers; the advisors now handle their own tab clicks, and other screens open a tab by key with showForeignAdvisorTab. See KI#1110. (Claude code Opus 5.5) -->
def showForeignAdvisorScreen(argsList):
	if (-1 != CyGame().getActivePlayer()):
		iScreen = -1
		if type(argsList) in [list, tuple]:
			if len(argsList) > 0:
				iScreen = argsList[0]
		else:
			iScreen = argsList
		foreignTradeAdvisor.requirePage(iScreen)
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_FOREIGN_ADVISOR, SASGameRecordActions.SHOW_REQUEST, iScreen)
		redrawScoreboardForAdvisor(foreignTradeAdvisor)
		foreignTradeAdvisor.interfaceScreen(iScreen)

# <!-- custom: Opens a tab of F3 or F4 by its advisor and key in CvScreenEnums.ADVISOR_TABS, such as ["foreigndiplomacy", "GLANCE"], for the links of other screens and the Espionage shortcut, which had passed numbers shared by both advisors. (Claude code Opus 5.5) -->
FOREIGN_ADVISOR_INSTANCES = {"foreigntrade": (foreignTradeAdvisor, SASGameRecordActions.SCREEN_FOREIGN_ADVISOR), "foreigndiplomacy": (foreignDiplomacyAdvisor, SASGameRecordActions.SCREEN_FOREIGN_DIPLOMACY_ADVISOR)}
def showForeignAdvisorTab(argsList):
	if (-1 != CyGame().getActivePlayer()):
		szAdvisor, szTab = argsList
		advisor, szRecordScreen = FOREIGN_ADVISOR_INSTANCES[szAdvisor]
		iPage = getAdvisorTabIndex(szAdvisor, szTab)
		SASGameRecordActions.logScreenAction(szRecordScreen, SASGameRecordActions.SHOW_REQUEST, iPage)
		redrawScoreboardForAdvisor(advisor)
		advisor.interfaceScreen(iPage)

def showForeignDiplomacyAdvisor():
	if (-1 != CyGame().getActivePlayer()):
		# <!-- custom: open F3 with the advisor's persisted tab state (same behavior as F4): -1 reuses last visited tab, and falls back to default only on first open. (GPT-5.4) -->
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_FOREIGN_DIPLOMACY_ADVISOR, SASGameRecordActions.SHOW_REQUEST, -1)
		redrawScoreboardForAdvisor(foreignDiplomacyAdvisor)
		foreignDiplomacyAdvisor.interfaceScreen(-1)

# BUG - CustDomAdv - start
domesticAdvisor = None
domesticAdvisorUsesBUG = None
def createDomesticAdvisor():
	global domesticAdvisor
	global domesticAdvisorUsesBUG
	bUseBUG = CustDomAdvOpt.isEnabled()
	# <!-- custom: Fix: Domestic and Military advisor variant options are live BUG settings, but cached screen objects previously kept using the old variant until restarting Civ4.
	# Rebuild on option changes so F1/F5 switch immediately.
	# Religion did not need this path after moving into Policy Advisor. See KI#123. (GPT-5.5) -->
	if domesticAdvisor is not None and domesticAdvisorUsesBUG == bUseBUG:
		return
	if (bUseBUG):
		import CvCustomizableDomesticAdvisor
		# <!-- custom: Fix KI#123 follow-up Python error: CDA stores its position-cache flag at module level, so the rebuilt advisor object skipped createPositions and raised missing nScreenX. See KI#123. (GPT-5.5) -->
		CvCustomizableDomesticAdvisor.forcePositionCalc()
		domesticAdvisor = CvCustomizableDomesticAdvisor.CvCustomizableDomesticAdvisor()
	else:
		import CvDomesticAdvisor
		domesticAdvisor = CvDomesticAdvisor.CvDomesticAdvisor()
	domesticAdvisorUsesBUG = bUseBUG
	HandleInputMap[DOMESTIC_ADVISOR] = domesticAdvisor
# BUG - CustDomAdv - end

# advc.003y: Default value for unused param added to simplify calls from the DLL
def showDomesticAdvisor(argsList=None):
	if (-1 != CyGame().getActivePlayer()):
		createDomesticAdvisor()
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_DOMESTIC_ADVISOR, SASGameRecordActions.SHOW_REQUEST)
		redrawScoreboardForAdvisor(domesticAdvisor)
		domesticAdvisor.interfaceScreen()

# BUG - Military Advisor - start
militaryAdvisor = None
militaryAdvisorUsesBUG = None
def createMilitaryAdvisor():
	global militaryAdvisor
	global militaryAdvisorUsesBUG
	bUseBUG = AdvisorOpt.isBUG_MA()
	if militaryAdvisor is not None and militaryAdvisorUsesBUG == bUseBUG:
		return
	if (bUseBUG):
		import CvBUGMilitaryAdvisor
		militaryAdvisor = CvBUGMilitaryAdvisor.CvMilitaryAdvisor(MILITARY_ADVISOR)
	else:
		import CvMilitaryAdvisor
		militaryAdvisor = CvMilitaryAdvisor.CvMilitaryAdvisor(MILITARY_ADVISOR)
	militaryAdvisorUsesBUG = bUseBUG
	HandleInputMap[MILITARY_ADVISOR] = militaryAdvisor

# <!-- custom: For the main interface's Great General bar.
# Through the advisor's control, as its key does: opened by calling showMilitaryAdvisor from elsewhere, the Map tab's minimap stayed empty until the tab was pressed again (SASPilot, 2026-11-20; see KI#129). (Claude code Opus 5.5) -->
# <!-- custom: iPage is one of the advisor's PAGE_ values, from SAS_MAIN_UI_GG_BAR_CLICK_TAB. (Claude code Opus 5.5) -->
def showMilitaryAdvisorTab(iPage):
	createMilitaryAdvisor()
	if not AdvisorOpt.isBUG_MA():
		# <!-- custom: An out-of-range SAS_MAIN_UI_GG_BAR_CLICK_TAB would draw the Map page with no tab selected (GPT-6.2-Sol); fail loudly instead of keeping the current page, so a mistyped setting shows at once, as SAS defines do. (GPT-6.2-Sol + Claude code Opus 5.5) -->
		if iPage not in militaryAdvisor.PAGE_IDS:
			raise ValueError("SAS_MAIN_UI_GG_BAR_CLICK_TAB is %d; use one of %s" % (iPage, militaryAdvisor.PAGE_IDS))
		# <!-- custom: interfaceScreen returns when the advisor is already open.
		# Use the same in-place redraw as a Map tab click, so the page ID and visible content change together. (GPT-6.2-Sol) -->
		if militaryAdvisor.getScreen().isActive():
			if militaryAdvisor.iActivePage != iPage:
				# <!-- custom: Through the advisor's own tab change, which also writes SASGameRecord's TAB_SHOWN row (SGR221). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				militaryAdvisor.showPage(iPage)
			return
		militaryAdvisor.iActivePage = iPage
	CyGame().doControl(ControlTypes.CONTROL_MILITARY_SCREEN)

def showMilitaryAdvisor():
	if (-1 != CyGame().getActivePlayer()):
		createMilitaryAdvisor()
		if (AdvisorOpt.isBUG_MA()):
			# TODO: move to CvBUGMilitaryAdvisor.interfaceScreen()
			militaryAdvisor.IconGridActive = False
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_MILITARY_ADVISOR, SASGameRecordActions.SHOW_REQUEST)
		redrawScoreboardForAdvisor(militaryAdvisor)
		militaryAdvisor.interfaceScreen()
# BUG - Military Advisor - end

def showEspionageAdvisor():
	if (-1 != CyGame().getActivePlayer()):
		# <!-- custom: Espionage screen is integrated into the Foreign Diplomacy Advisor; open its Espionage tab instead of a separate advisor instance. (GPT-5.3-Codex + Claude code Opus 5.5) -->
		showForeignAdvisorTab(["foreigndiplomacy", "ESPIONAGE"])

dawnOfMan = CvDawnOfMan.CvDawnOfMan(DAWN_OF_MAN)
def showDawnOfMan(argsList):
	dawnOfMan.interfaceScreen()

introMovie = CvIntroMovieScreen.CvIntroMovieScreen()
def showIntroMovie(argsList):
	introMovie.interfaceScreen()

victoryMovie = CvVictoryMovieScreen.CvVictoryMovieScreen()
def showVictoryMovie(argsList):
	victoryMovie.interfaceScreen(argsList[0])

# <!-- custom: Switches for screens that only inform, as SAS_UI_DAWN_OF_MAN_ON is for Dawn of Man: an agent or an unattended run must click through each one, and what they say also reaches the event log ("You have discovered Navigation!").
# Checked here, where the EXE shows them, so a splash the DLL launches (advc: CvTeam::setHasTech) is covered as well as the one CvEventManager.py queues. (Claude code Opus 5.5) -->
# <!-- custom: Were read once, lazily, after GlobalDefines loaded; the switches now live in SASSessionTunables, as only Python reads them (KI#128.11), so each is a plain module attribute, read by name with getattr; the lazy cache and the CyGlobalContext() lookup it held went with the XML. (Claude code Opus 5.5) -->
def _isSASInfoScreenShown(szDefine):
	return getattr(SASSessionTunables, szDefine) > 0


wonderMovie = CvWonderMovieScreen.CvWonderMovieScreen()
def showWonderMovie(argsList):
	# <!-- custom: The wonder movie screen also shows religions founded (third argument 1) and projects built (2), as CvEventManager.py queues them; each kind has its own switch, named literally so sas_define_usage.py sees each lookup. (Claude code Opus 5.5) -->
	if argsList[2] == 1:
		bShown = _isSASInfoScreenShown("SAS_UI_RELIGION_MOVIE_ON")
	elif argsList[2] == 2:
		bShown = _isSASInfoScreenShown("SAS_UI_PROJECT_MOVIE_ON")
	else:
		bShown = _isSASInfoScreenShown("SAS_UI_WONDER_MOVIE_ON")
	if not bShown:
		return
	wonderMovie.interfaceScreen(argsList[0], argsList[1], argsList[2])

eraMovie = CvEraMovieScreen.CvEraMovieScreen()
def showEraMovie(argsList):
	if not _isSASInfoScreenShown("SAS_UI_ERA_MOVIE_ON"):
		return
	eraMovie.interfaceScreen(argsList[0])

spaceShip = CvSpaceShipScreen.CvSpaceShipScreen()
def showSpaceShip(argsList):
	if (-1 != CyGame().getActivePlayer()):
		spaceShip.interfaceScreen(argsList[0])

replayScreen = CvReplayScreen.CvReplayScreen(REPLAY_SCREEN)
def showReplay(argsList):
	if argsList[0] > -1:
		CyGame().saveReplay(argsList[0])
	replayScreen.showScreen(argsList[4])

danQuayleScreen = CvDanQuayle.CvDanQuayle()
def showDanQuayleScreen(argsList):
	danQuayleScreen.interfaceScreen()

unVictoryScreen = CvUnVictoryScreen.CvUnVictoryScreen()
def showUnVictoryScreen(argsList):
	unVictoryScreen.interfaceScreen()

topCivs = CvTopCivs.CvTopCivs()
def showTopCivs():
	topCivs.showScreen()

infoScreen = CvInfoScreen.CvInfoScreen(INFO_SCREEN)
def showInfoScreen(argsList):
	if (-1 != CyGame().getActivePlayer()):
		iTabID = argsList[0]
		iEndGame = argsList[1]
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_INFO_SCREEN, SASGameRecordActions.SHOW_REQUEST, iTabID, iEndGame)
		redrawScoreboardForAdvisor(infoScreen)
		infoScreen.showScreen(-1, iTabID, iEndGame)

# <!-- custom: F7 is available after Religion/Corporation were integrated into Policy Advisor. (GPT-5.5) -->
worldAdvisorScreen = CvWorldAdvisorScreen.CvWorldAdvisorScreen(WORLD_ADVISOR)
# <!-- custom: argsList=None because the engine invokes this both bare (keyboard hotkey) and with an argsList (e.g. on screen close/reopen); without the default, the latter raises "takes no arguments (1 given)". (Claude code Opus 4.7) -->
def showWorldAdvisorScreen(argsList=None):
	if (-1 != CyGame().getActivePlayer()):
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_WORLD_ADVISOR, SASGameRecordActions.SHOW_REQUEST)
		redrawScoreboardForAdvisor(worldAdvisorScreen)
		worldAdvisorScreen.showScreen()

debugInfoScreen = CvDebugInfoScreen.CvDebugInfoScreen()
def showDebugInfoScreen():
	# <!-- custom: The Debug Info screen now leaves the scoreboard the advisors' space, so the scoreboard is redrawn to fit it on opening, as for the advisors. See KI#1105.2. (Claude code Opus 5.5) -->
	redrawScoreboardForAdvisor(debugInfoScreen)
	debugInfoScreen.interfaceScreen()

# BUG - Tech Splash Screen - start
techSplashScreen = None
def createTechSplash():
	# Creates the correct Tech Splash Screen based on an option.
	#
	global techSplashScreen
	if techSplashScreen is None:
		if (TechWindowOpt.isDetailedView()):
			import TechWindow
			techSplashScreen = TechWindow.CvTechSplashScreen(TECH_SPLASH)
		elif (TechWindowOpt.isWideView()):
			import TechWindowWide
			techSplashScreen = TechWindowWide.CvTechSplashScreen(TECH_SPLASH)
		else:
			import CvTechSplashScreen
			techSplashScreen = CvTechSplashScreen.CvTechSplashScreen(TECH_SPLASH)
	HandleInputMap[TECH_SPLASH] = techSplashScreen

def deleteTechSplash(option=None, value=None):
	global techSplashScreen
	techSplashScreen = None
	if TECH_SPLASH in HandleInputMap:
		del HandleInputMap[TECH_SPLASH]

def showTechSplash(argsList):
	# <!-- custom: See _isSASInfoScreenShown. (Claude code Opus 5.5) -->
	if not _isSASInfoScreenShown("SAS_UI_TECH_SPLASH_ON"):
		return
	if techSplashScreen is None:
		createTechSplash()
	techSplashScreen.interfaceScreen(argsList[0])
# BUG - Tech Splash Screen - end

victoryScreen = CvVictoryScreen.CvVictoryScreen(VICTORY_SCREEN)
def showVictoryScreen():
	if (-1 != CyGame().getActivePlayer()):
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_VICTORY_SCREEN, SASGameRecordActions.SHOW_REQUEST)
		redrawScoreboardForAdvisor(victoryScreen)
		victoryScreen.interfaceScreen()

# BUG - Sevopedia - start

pediaMainScreen = None
bUsingSevopedia = False
def createCivilopedia():
	# Creates the correct Civilopedia based on an option.
	#
	SASDefineGuard.verify_or_raise("CvScreensInterface.createCivilopedia")
	global pediaMainScreen
	global bUsingSevopedia
	if pediaMainScreen is None:
		import SevoPediaUtil
		if (AdvisorOpt.Sevopedia()):
			import SevoPediaMain
			import SevoPediaHistory
			bUsingSevopedia = True
			pediaMainScreen = SevoPediaMain.SevoPediaMain()
		else:
			import CvPediaMain
			import CvPediaHistory
			bUsingSevopedia = False
			pediaMainScreen = CvPediaMain.CvPediaMain()
		HandleInputMap.update(
							{
								PEDIA_MAIN : pediaMainScreen,
								PEDIA_TECH : pediaMainScreen,
								PEDIA_UNIT : pediaMainScreen,
								PEDIA_BUILDING : pediaMainScreen,
								PEDIA_PROMOTION : pediaMainScreen,
								PEDIA_PROJECT : pediaMainScreen,
								PEDIA_UNIT_CHART : pediaMainScreen,
								PEDIA_BONUS : pediaMainScreen,
								PEDIA_IMPROVEMENT : pediaMainScreen,
								PEDIA_TERRAIN : pediaMainScreen,
								PEDIA_FEATURE : pediaMainScreen,
								PEDIA_CIVIC : pediaMainScreen,
								PEDIA_CIVILIZATION : pediaMainScreen,
								PEDIA_LEADER : pediaMainScreen,
								PEDIA_RELIGION : pediaMainScreen,
								PEDIA_CORPORATION : pediaMainScreen,
								PEDIA_HISTORY : pediaMainScreen,

								SevoScreenEnums.PEDIA_MAIN : pediaMainScreen,
								SevoScreenEnums.PEDIA_TECHS : pediaMainScreen,
								SevoScreenEnums.PEDIA_UNITS : pediaMainScreen,
								SevoScreenEnums.PEDIA_UNIT_UPGRADES : pediaMainScreen,
								SevoScreenEnums.PEDIA_UNIT_CATEGORIES : pediaMainScreen,
								SevoScreenEnums.PEDIA_PROMOTIONS : pediaMainScreen,
								SevoScreenEnums.PEDIA_PROMOTION_TREE : pediaMainScreen,
								SevoScreenEnums.PEDIA_BUILDINGS : pediaMainScreen,
								SevoScreenEnums.PEDIA_NATIONAL_WONDERS : pediaMainScreen,
								SevoScreenEnums.PEDIA_WORLD_WONDERS : pediaMainScreen,
								SevoScreenEnums.PEDIA_PROJECTS : pediaMainScreen,
								SevoScreenEnums.PEDIA_SPECIALISTS : pediaMainScreen,
								SevoScreenEnums.PEDIA_TERRAINS : pediaMainScreen,
								SevoScreenEnums.PEDIA_FEATURES : pediaMainScreen,
								SevoScreenEnums.PEDIA_BONUSES : pediaMainScreen,
								SevoScreenEnums.PEDIA_IMPROVEMENTS : pediaMainScreen,
								SevoScreenEnums.PEDIA_BUILDS : pediaMainScreen,
								SevoScreenEnums.PEDIA_ROUTES : pediaMainScreen,
								SevoScreenEnums.PEDIA_CIVS : pediaMainScreen,
								SevoScreenEnums.PEDIA_LEADERS : pediaMainScreen,
								# SevoScreenEnums.PEDIA_TRAITS		: pediaMainScreen,
								SevoScreenEnums.PEDIA_CIVICS : pediaMainScreen,
								SevoScreenEnums.PEDIA_RELIGIONS : pediaMainScreen,
								SevoScreenEnums.PEDIA_CORPORATIONS : pediaMainScreen,
								SevoScreenEnums.PEDIA_CONCEPTS : pediaMainScreen,
								SevoScreenEnums.PEDIA_BTS_CONCEPTS : pediaMainScreen,
								SevoScreenEnums.PEDIA_HINTS : pediaMainScreen,
								SevoScreenEnums.PEDIA_SHORTCUTS : pediaMainScreen,
								SevoScreenEnums.PEDIA_MOVIES : pediaMainScreen,
								SevoScreenEnums.PEDIA_MUSIC : pediaMainScreen,
							})
		global HandleNavigationMap
		HandleNavigationMap = {
							MAIN_INTERFACE : mainInterface,
							PEDIA_MAIN : pediaMainScreen,
							PEDIA_TECH : pediaMainScreen,
							PEDIA_UNIT : pediaMainScreen,
							PEDIA_BUILDING : pediaMainScreen,
							PEDIA_PROMOTION : pediaMainScreen,
							PEDIA_PROJECT : pediaMainScreen,
							PEDIA_UNIT_CHART : pediaMainScreen,
							PEDIA_BONUS : pediaMainScreen,
							PEDIA_IMPROVEMENT : pediaMainScreen,
							PEDIA_TERRAIN : pediaMainScreen,
							PEDIA_FEATURE : pediaMainScreen,
							PEDIA_CIVIC : pediaMainScreen,
							PEDIA_CIVILIZATION : pediaMainScreen,
							PEDIA_LEADER : pediaMainScreen,
							PEDIA_HISTORY : pediaMainScreen,
							PEDIA_RELIGION : pediaMainScreen,
							PEDIA_CORPORATION : pediaMainScreen,

							SevoScreenEnums.PEDIA_MAIN : pediaMainScreen,
							SevoScreenEnums.PEDIA_TECHS : pediaMainScreen,
							SevoScreenEnums.PEDIA_UNITS : pediaMainScreen,
							SevoScreenEnums.PEDIA_UNIT_UPGRADES : pediaMainScreen,
							SevoScreenEnums.PEDIA_UNIT_CATEGORIES : pediaMainScreen,
							SevoScreenEnums.PEDIA_PROMOTIONS : pediaMainScreen,
							SevoScreenEnums.PEDIA_PROMOTION_TREE : pediaMainScreen,
							SevoScreenEnums.PEDIA_BUILDINGS : pediaMainScreen,
							SevoScreenEnums.PEDIA_NATIONAL_WONDERS : pediaMainScreen,
							SevoScreenEnums.PEDIA_WORLD_WONDERS : pediaMainScreen,
							SevoScreenEnums.PEDIA_PROJECTS : pediaMainScreen,
							SevoScreenEnums.PEDIA_SPECIALISTS : pediaMainScreen,
							SevoScreenEnums.PEDIA_TERRAINS : pediaMainScreen,
							SevoScreenEnums.PEDIA_FEATURES : pediaMainScreen,
							SevoScreenEnums.PEDIA_BONUSES : pediaMainScreen,
							SevoScreenEnums.PEDIA_IMPROVEMENTS : pediaMainScreen,
							SevoScreenEnums.PEDIA_BUILDS : pediaMainScreen,
							SevoScreenEnums.PEDIA_ROUTES : pediaMainScreen,
							SevoScreenEnums.PEDIA_CIVS : pediaMainScreen,
							SevoScreenEnums.PEDIA_LEADERS : pediaMainScreen,
							# SevoScreenEnums.PEDIA_TRAITS		: pediaMainScreen,
							SevoScreenEnums.PEDIA_CIVICS : pediaMainScreen,
							SevoScreenEnums.PEDIA_RELIGIONS : pediaMainScreen,
							SevoScreenEnums.PEDIA_CORPORATIONS : pediaMainScreen,
							SevoScreenEnums.PEDIA_CONCEPTS : pediaMainScreen,
							SevoScreenEnums.PEDIA_BTS_CONCEPTS : pediaMainScreen,
							SevoScreenEnums.PEDIA_HINTS : pediaMainScreen,
							SevoScreenEnums.PEDIA_SHORTCUTS : pediaMainScreen,
							SevoScreenEnums.PEDIA_MOVIES : pediaMainScreen,
							SevoScreenEnums.PEDIA_MUSIC : pediaMainScreen,
						}

def linkToPedia(argsList):
	pediaMainScreen.link(argsList[0])

def pediaShow():
	createCivilopedia()
	# <!-- custom: Preserve menu context before the overlay changes presentation, but skip diagnostic-only UI queries when recording is disabled.
	# A positive sample proves EXE main-menu state at this callback, not initial menu-arrival time. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	game = CyGame()
	bRecordRuntime = game.isSASRuntimeStatusRecordingEnabled()
	bInMainMenu = False
	if bRecordRuntime:
		bInMainMenu = CyInterface().isInMainMenu()
		game.updateSASRuntimeStatusMainMenuState(bInMainMenu)
	result = pediaMainScreen.pediaShow()
	# <!-- custom: Both standard Civilopedia and Sevopedia expose getScreen().isActive(); report the overlay and its menu/game context only after the show path confirms it active. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	if bRecordRuntime and pediaMainScreen.getScreen().isActive():
		game.updateSASRuntimeStatusCivilopedia(True, bInMainMenu)
	return result

def pediaBack():
	return pediaMainScreen.back()

def pediaForward():
	return pediaMainScreen.forward()

def pediaMain(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_MAIN, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_MAIN, argsList[0], True)

def pediaJumpToTech(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_TECHS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_TECH, argsList[0], True)

def pediaJumpToUnit(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_UNITS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_UNIT, argsList[0], True)

def pediaJumpToUnitChart(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_UNIT_CATEGORIES, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_UNIT_CHART, argsList[0], True)

def pediaJumpToPromotion(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_PROMOTIONS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_PROMOTION, argsList[0], True)

def pediaJumpToBuilding(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_BUILDINGS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_BUILDING, argsList[0], True)

def pediaJumpToProject(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_PROJECTS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_PROJECT, argsList[0], True)

def pediaJumpToSpecialist(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_SPECIALISTS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_SPECIALIST, argsList[0], True)

def pediaJumpToTerrain(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_TERRAINS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_TERRAIN, argsList[0], True)

def pediaJumpToFeature(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_FEATURES, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_FEATURE, argsList[0], True)

def pediaJumpToBonus(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_BONUSES, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_BONUS, argsList[0], True)

def pediaJumpToImprovement(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_IMPROVEMENTS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_IMPROVEMENT, argsList[0], True)

def pediaJumpToRoute(argsList):
	iRoute = argsList[0]
	# <!-- custom: This module has no global gc, so the Tech Advisor click raised NameError: global name 'gc' is not defined; other functions here call CyGlobalContext() directly. See KI#113. (Claude code Opus 5.5) -->
	if bUsingSevopedia and 0 <= iRoute < CyGlobalContext().getNumRouteInfos():
		return pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_ROUTES, iRoute, True, False)
	return 0

def pediaJumpToEra(argsList):
	iEra = argsList[0]
	if bUsingSevopedia and 0 <= iEra < CyGlobalContext().getNumEraInfos():
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_ERA_CHART, iEra, True, False)

# <!-- custom: Target of the native WIDGET_PEDIA_JUMP_TO_GAME_SPEED; the item is the DLL's packed speed + numSpeeds * (culture level + 1), which SevoPediaGameSpeedChart unpacks. See KI#113. (Claude code Opus 5.5) -->
def pediaJumpToGameSpeed(argsList):
	if bUsingSevopedia:
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_GAME_SPEED_CHART, argsList[0], True, False)

# <!-- custom: Target of the native WIDGET_PEDIA_JUMP_TO_TRAIT. See KI#113. (Claude code Opus 5.5) -->
def pediaJumpToTrait(argsList):
	iTrait = argsList[0]
	if bUsingSevopedia and 0 <= iTrait < CyGlobalContext().getNumTraitInfos():
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_TRAITS, iTrait, True, False)

# <!-- custom: Target of the native WIDGET_PEDIA_JUMP_TO_VOTE. See KI#113. (Claude code Opus 5.5) -->
def pediaJumpToVote(argsList):
	iVote = argsList[0]
	if bUsingSevopedia and 0 <= iVote < CyGlobalContext().getNumVoteInfos():
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_VOTES, iVote, True, False)

def pediaJumpToEventTrigger(argsList):
	iTrigger = argsList[0]
	if bUsingSevopedia and 0 <= iTrigger < CyGlobalContext().getNumEventTriggerInfos():
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_EVENT_TRIGGERS, iTrigger, True, False)

def pediaJumpToBuild(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_BUILDS, argsList[0], True, False)
	else:
		# <!-- custom: Standard Civilopedia has no Build page, and BuildTypes IDs are unrelated to ImprovementTypes IDs.
		# Redirect only improvement-producing Builds through their real ImprovementTypes value; unsupported route/feature-removal Builds now stay on the current screen instead of opening an unrelated Improvement. See KI#301. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
		# <!-- custom: Same missing gc as pediaJumpToRoute; this path runs only without Sevopedia. (Claude code Opus 5.5) -->
		iImprovement = CyGlobalContext().getBuildInfo(argsList[0]).getImprovement()
		if iImprovement >= 0:
			pediaMainScreen.pediaJump(PEDIA_IMPROVEMENT, iImprovement, True)

def pediaJumpToCiv(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_CIVS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_CIVILIZATION, argsList[0], True)

def pediaJumpToLeader(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_LEADERS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_LEADER, argsList[0], True)

def pediaJumpToCivic(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_CIVICS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_CIVIC, argsList[0], True)

def pediaJumpToReligion(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_RELIGIONS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_RELIGION, argsList[0], True)

def pediaJumpToCorporation(argsList):
	if (bUsingSevopedia):
		pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_CORPORATIONS, argsList[0], True, False)
	else:
		pediaMainScreen.pediaJump(PEDIA_CORPORATION, argsList[0], True)

def pediaShowHistorical(argsList):
	if (bUsingSevopedia):
		if (argsList[0] == CivilopediaPageTypes.CIVILOPEDIA_PAGE_CONCEPT_NEW):
			pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_BTS_CONCEPTS, argsList[1], True, False)
		else:
			pediaMainScreen.pediaJump(SevoScreenEnums.PEDIA_CONCEPTS, argsList[1], True, False)
	else:
		iEntryId = pediaMainScreen.pediaHistorical.getIdFromEntryInfo(argsList[0], argsList[1])
		pediaMainScreen.pediaJump(PEDIA_HISTORY, iEntryId, True)

# BUG - Sevopedia - end

#################################################
## Worldbuilder
#################################################
worldBuilderScreen = CvWorldBuilderScreen.CvWorldBuilderScreen()
def getWorldBuilderScreen():
	return worldBuilderScreen

def showWorldBuilderScreen():
	SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_WORLD_BUILDER, SASGameRecordActions.SHOW_REQUEST)
	worldBuilderScreen.interfaceScreen()
	# <!-- custom: This show/hide-only exception sends a literal bool to the native gate; asking Python to query that native flag would itself cross the bridge.
	# Keep diagnostic collection/computed arguments caller-pre-gated; this notification does neither, and C++ checks before WorldBuilder/Advanced Start queries. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	CyGame().updateSASRuntimeStatusWorldBuilderScreen(True)

def hideWorldBuilderScreen():
	worldBuilderScreen.killScreen()
	CyGame().updateSASRuntimeStatusWorldBuilderScreen(False)
	SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_WORLD_BUILDER, SASGameRecordActions.HIDE)

def WorldBuilderToggleUnitEditCB():
	worldBuilderScreen.toggleUnitEditCB()

def WorldBuilderAllPlotsCB():
	import CvEventInterface # advc.009b: Avoid mutual import
	CvEventInterface.beginEvent(CvUtil.EventWBAllPlotsPopup)

def WorldBuilderEraseCB():
	worldBuilderScreen.eraseCB()

def WorldBuilderLandmarkCB():
	worldBuilderScreen.landmarkModeCB()

def WorldBuilderExitCB():
	worldBuilderScreen.Exit()

def WorldBuilderToggleCityEditCB():
	worldBuilderScreen.toggleCityEditCB()

def WorldBuilderNormalPlayerTabModeCB():
	worldBuilderScreen.normalPlayerTabModeCB()

def WorldBuilderNormalMapTabModeCB():
	worldBuilderScreen.normalMapTabModeCB()

def WorldBuilderRevealTabModeCB():
	worldBuilderScreen.revealTabModeCB()

def WorldBuilderDiplomacyModeCB():
	worldBuilderScreen.diplomacyModeCB()

# <!-- custom: Inherited revealAll loops through CyPlot.setRevealed once per map tile.
# Mark this known bulk editor operation so native history counts actual changed plots, collapses a successful loop to one row, preserves a partial-exception row, and emits nothing for a no-op; suppression is always cleared. (ChatGPT-5.6-Sol) -->
def WorldBuilderRevealAllCB():
	game = CyGame()
	game.beginSASWorldBuilderBulkEdit()
	bCompleted = False
	try:
		worldBuilderScreen.revealAll(True)
		bCompleted = True
	finally:
		game.endSASWorldBuilderBulkReveal(worldBuilderScreen.m_iCurrentTeam, True, bCompleted)

def WorldBuilderUnRevealAllCB():
	game = CyGame()
	game.beginSASWorldBuilderBulkEdit()
	bCompleted = False
	try:
		worldBuilderScreen.revealAll(False)
		bCompleted = True
	finally:
		game.endSASWorldBuilderBulkReveal(worldBuilderScreen.m_iCurrentTeam, False, bCompleted)

def WorldBuilderHandleUnitCB( argsList ):
	worldBuilderScreen.handleUnitCB(argsList)

def WorldBuilderHandleTerrainCB( argsList ):
	worldBuilderScreen.handleTerrainCB(argsList)

def WorldBuilderHandleFeatureCB(argsList):
	worldBuilderScreen.handleFeatureCB(argsList)

def WorldBuilderHandleBonusCB( argsList ):
	worldBuilderScreen.handleBonusCB(argsList)

def WorldBuilderHandleImprovementCB(argsList):
	worldBuilderScreen.handleImprovementCB(argsList)

def WorldBuilderHandleTerritoryCB(argsList):
	worldBuilderScreen.handleTerritoryCB(argsList)

def WorldBuilderHandlePlotTypeCB( argsList ):
	worldBuilderScreen.handlePlotTypeCB(argsList)

def WorldBuilderHandleAllPlotsCB( argsList ):
	worldBuilderScreen.handleAllPlotsCB(argsList)

def WorldBuilderHandleUnitEditExperienceCB( argsList ):
	worldBuilderScreen.handleUnitEditExperienceCB(argsList)

def WorldBuilderHandleUnitEditLevelCB( argsList ):
	worldBuilderScreen.handleUnitEditLevelCB(argsList)

def WorldBuilderHandleUnitEditNameCB( argsList ):
	worldBuilderScreen.handleUnitEditNameCB(argsList)

def WorldBuilderHandleCityEditPopulationCB( argsList ):
	worldBuilderScreen.handleCityEditPopulationCB(argsList)

def WorldBuilderHandleCityEditCultureCB( argsList ):
	worldBuilderScreen.handleCityEditCultureCB(argsList)

def WorldBuilderHandleCityEditGoldCB( argsList ):
	worldBuilderScreen.handleCityEditGoldCB(argsList)

def WorldBuilderHandleCityEditAddScriptCB( argsList ):
	worldBuilderScreen.getCityScript()

def WorldBuilderHandleUnitEditAddScriptCB( argsList ):
	worldBuilderScreen.getUnitScript()

def WorldBuilderHandleCityEditNameCB( argsList ):
	worldBuilderScreen.handleCityEditNameCB(argsList)

def WorldBuilderHandleLandmarkTextCB( argsList ):
	worldBuilderScreen.handleLandmarkTextCB(argsList)
	# <!-- custom: WorldBuilder landmark text has an explicit Python apply callback; observe immediately afterward so editor captions do not wait until the next turn/save boundary. (ChatGPT-5.6-Sol) -->
	if SASGameRecordActions.isEnabled():
		SASGameRecordActions.observeMapAnnotations(mainInterface.getHiddenMapAnnotationSignsForSave(), "WORLD_BUILDER_LANDMARK")

def WorldBuilderHandleUnitEditPullDownCB( argsList ):
	worldBuilderScreen.handleUnitEditPullDownCB(argsList)

def WorldBuilderHandleUnitAITypeEditPullDownCB( argsList ):
	worldBuilderScreen.handleUnitAITypeEditPullDownCB(argsList)

def WorldBuilderHandlePlayerEditPullDownCB( argsList ):
	worldBuilderScreen.handlePlayerEditPullDownCB(argsList)

def WorldBuilderHandlePlayerUnitPullDownCB( argsList ):
	worldBuilderScreen.handlePlayerUnitPullDownCB(argsList)

def WorldBuilderHandleSelectTeamPullDownCB( argsList ):
	worldBuilderScreen.handleSelectTeamPullDownCB(argsList)

def WorldBuilderHandlePromotionCB( argsList ):
	worldBuilderScreen.handlePromotionCB(argsList)

def WorldBuilderHandleBuildingCB( argsList ):
	worldBuilderScreen.handleBuildingCB(argsList)

def WorldBuilderHandleTechCB( argsList ):
	worldBuilderScreen.handleTechCB(argsList)

def WorldBuilderHandleRouteCB( argsList ):
	worldBuilderScreen.handleRouteCB(argsList)

def WorldBuilderHandleEditCityBuildingCB( argsList ):
	worldBuilderScreen.handleEditCityBuildingCB(argsList)

def WorldBuilderHandleBrushWidthCB( argsList ):
	worldBuilderScreen.handleBrushWidthCB(argsList)

def WorldBuilderHandleBrushHeightCB( argsList ):
	worldBuilderScreen.handleBrushHeightCB(argsList)

def WorldBuilderHandleLandmarkCB( argsList ):
	worldBuilderScreen.handleLandmarkCB(argsList)

def WorldBuilderHandleFlyoutMenuCB( argsList ):
	worldBuilderScreen.handleFlyoutMenuCB(argsList)

def WorldBuilderGetHighlightPlot(argsList):
	return worldBuilderScreen.getHighlightPlot(argsList)

def WorldBuilderOnAdvancedStartBrushSelected(argsList):
	iList,iIndex,iTab = argsList
	# <!-- custom: One WB_BRUSH_SELECTED record family makes brush messages searchable; mode distinguishes the callback and tabId names the former ambiguous type field. (GPT-6.1-Sol) -->
	CvUtil.pyPrintRecord("WB_BRUSH_SELECTED", "mode=ADVANCED_START listId=%d index=%d tabId=%d" % (iList, iIndex, iTab))
	if (iTab == worldBuilderScreen.m_iASTechTabID):
		showTechChooser()
	elif (iTab == worldBuilderScreen.m_iASCityTabID and iList == worldBuilderScreen.m_iASAutomateListID):
		CyMessageControl().sendAdvancedStartAction(AdvancedStartActionTypes.ADVANCEDSTARTACTION_AUTOMATE, worldBuilderScreen.m_iCurrentPlayer, -1, -1, -1, true)

	if (worldBuilderScreen.setCurrentAdvancedStartIndex(iIndex)):
		if (worldBuilderScreen.setCurrentAdvancedStartList(iList)):
			return 1
	return 0

def WorldBuilderOnNormalPlayerBrushSelected(argsList):
	iList,iIndex,iTab = argsList
	# <!-- custom: Identify the player-brush callback within the shared WB_BRUSH_SELECTED family. (GPT-6.1-Sol) -->
	CvUtil.pyPrintRecord("WB_BRUSH_SELECTED", "mode=PLAYER listId=%d index=%d tabId=%d" % (iList, iIndex, iTab))
	if (worldBuilderScreen.setCurrentNormalPlayerIndex(iIndex)):
		return 1
	return 0

def WorldBuilderOnNormalMapBrushSelected(argsList):
	iList,iIndex,iTab = argsList
	# <!-- custom: Identify the map-brush callback within the shared WB_BRUSH_SELECTED family. (GPT-6.1-Sol) -->
	CvUtil.pyPrintRecord("WB_BRUSH_SELECTED", "mode=MAP listId=%d index=%d tabId=%d" % (iList, iIndex, iTab))
	if (worldBuilderScreen.setCurrentNormalMapIndex(iIndex)):
		if (worldBuilderScreen.setCurrentNormalMapList(iList)):
			return 1
	return 0

def WorldBuilderOnWBEditBrushSelected(argsList):
	iList,iIndex,iTab = argsList
	if (worldBuilderScreen.setEditButtonClicked(iIndex)):
		return 1
	return 0

def WorldBuilderOnWBEditReligionSelected(argsList):
	iList,iIndex,iTab = argsList
	if (worldBuilderScreen.setEditReligionSelected(iIndex)):
		return 1
	return 0

def WorldBuilderOnWBEditHolyCitySelected(argsList):
	iList,iIndex,iTab = argsList
	if (worldBuilderScreen.setEditHolyCitySelected(iIndex)):
		return 1
	return 0

def WorldBuilderOnWBEditCorporationSelected(argsList):
	iList,iIndex,iTab = argsList
	if (worldBuilderScreen.setEditCorporationSelected(iIndex)):
		return 1
	return 0

def WorldBuilderOnWBEditHeadquartersSelected(argsList):
	iList,iIndex,iTab = argsList
	if (worldBuilderScreen.setEditHeadquartersSelected(iIndex)):
		return 1
	return 0

def WorldBuilderOnAllPlotsBrushSelected(argsList):
	if (worldBuilderScreen.handleAllPlotsCB(argsList)):
		return 1
	return 0

def WorldBuilderGetASUnitTabID():
	return worldBuilderScreen.getASUnitTabID()

def WorldBuilderGetASCityTabID():
	return worldBuilderScreen.getASCityTabID()

def WorldBuilderGetASCityListID():
	return worldBuilderScreen.getASCityListID()

def WorldBuilderGetASBuildingsListID():
	return worldBuilderScreen.getASBuildingsListID()

def WorldBuilderGetASAutomateListID():
	return worldBuilderScreen.getASAutomateListID()

def WorldBuilderGetASImprovementsTabID():
	return worldBuilderScreen.getASImprovementsTabID()

def WorldBuilderGetASRoutesListID():
	return worldBuilderScreen.getASRoutesListID()

def WorldBuilderGetASImprovementsListID():
	return worldBuilderScreen.getASImprovementsListID()

def WorldBuilderGetASVisibilityTabID():
	return worldBuilderScreen.getASVisibilityTabID()

def WorldBuilderGetASTechTabID():
	return worldBuilderScreen.getASTechTabID()

def WorldBuilderGetUnitTabID():
	return worldBuilderScreen.getUnitTabID()

def WorldBuilderGetBuildingTabID():
	return worldBuilderScreen.getBuildingTabID()

def WorldBuilderGetTechnologyTabID():
	return worldBuilderScreen.getTechnologyTabID()

def WorldBuilderGetImprovementTabID():
	return worldBuilderScreen.getImprovementTabID()

def WorldBuilderGetBonusTabID():
	return worldBuilderScreen.getBonusTabID()

def WorldBuilderGetImprovementListID():
	return worldBuilderScreen.getImprovementListID()

def WorldBuilderGetBonusListID():
	return worldBuilderScreen.getBonusListID()

def WorldBuilderGetTerrainTabID():
	return worldBuilderScreen.getTerrainTabID()

def WorldBuilderGetTerrainListID():
	return worldBuilderScreen.getTerrainListID()

def WorldBuilderGetFeatureListID():
	return worldBuilderScreen.getFeatureListID()

def WorldBuilderGetPlotTypeListID():
	return worldBuilderScreen.getPlotTypeListID()

def WorldBuilderGetRouteListID():
	return worldBuilderScreen.getRouteListID()

def WorldBuilderGetTerritoryTabID():
	return worldBuilderScreen.getTerritoryTabID()

def WorldBuilderGetTerritoryListID():
	return worldBuilderScreen.getTerritoryListID()

def WorldBuilderHasTech(argsList):
	iTech = argsList[0]
	return worldBuilderScreen.hasTech(iTech)

def WorldBuilderHasPromotion(argsList):
	iPromotion = argsList[0]
	return worldBuilderScreen.hasPromotion(iPromotion)

def WorldBuilderHasBuilding(argsList):
	iBuilding = argsList[0]
	return worldBuilderScreen.getNumBuilding(iBuilding)

def WorldBuilderHasReligion(argsList):
	iReligion = argsList[0]
	return worldBuilderScreen.hasReligion(iReligion)

def WorldBuilderHasHolyCity(argsList):
	iReligion = argsList[0]
	return worldBuilderScreen.hasHolyCity(iReligion)

def WorldBuilderHasCorporation(argsList):
	iCorporation = argsList[0]
	return worldBuilderScreen.hasCorporation(iCorporation)

def WorldBuilderHasHeadquarters(argsList):
	iCorporation = argsList[0]
	return worldBuilderScreen.hasHeadquarters(iCorporation)

def WorldBuilderHandleDiploPlayerDropdownCB( argsList ):
	worldBuilderScreen.handleDiploPlayerDropdownCB(argsList)

##### WORLDBUILDER DIPLOMACY SCREEN #####

worldBuilderDiplomacyScreen = CvWorldBuilderDiplomacyScreen.CvWorldBuilderDiplomacyScreen()
def showWorldBuilderDiplomacyScreen():
	SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_WORLD_BUILDER_DIPLOMACY, SASGameRecordActions.SHOW_REQUEST)
	worldBuilderDiplomacyScreen.interfaceScreen()

def hideWorldBuilderDiplomacyScreen():
	worldBuilderDiplomacyScreen.killScreen()
	SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_WORLD_BUILDER_DIPLOMACY, SASGameRecordActions.HIDE)

def handleWorldBuilderDiplomacyPlayerPullDownCB(argsList):
	worldBuilderDiplomacyScreen.handlePlayerPullDownCB(int(argsList[0]))

def handleWorldBuilderDiplomacyVassalPullDownCB(argsList):
	worldBuilderDiplomacyScreen.handleVassalPullDownCB(int(argsList[0]))

def handleWorldBuilderDiplomacyAtWarPullDownCB(argsList):
	worldBuilderDiplomacyScreen.handleAtWarPullDownCB(argsList)

def handleWorldBuilderDiplomacyAIWeightPullDownCB(argsList):
	worldBuilderDiplomacyScreen.handleAIWeightPullDownCB(argsList)

def handleWorldBuilderDiplomacyAIWeightResetAllCB(argsList):
	worldBuilderDiplomacyScreen.handleAIWeightResetAll()

def handleWorldBuilderDiplomacyExitCB(argsList):
	worldBuilderDiplomacyScreen.killScreen()

#################################################
## Utility Functions (can be overridden by CvScreenUtilsInterface
#################################################

def movieDone(argsList):
	# allows overides for mods
	if (CvScreenUtilsInterface.getScreenUtils().movieDone(argsList)):
		return

	if (argsList[0] == INTRO_MOVIE_SCREEN):
		introMovie.hideScreen()

	if (argsList[0] == VICTORY_MOVIE_SCREEN):
		victoryMovie.hideScreen()

def leftMouseDown (argsList):
	# allows overides for mods
	if (CvScreenUtilsInterface.getScreenUtils().leftMouseDown(argsList)):
		return

	if ( argsList[0] == WORLDBUILDER_SCREEN ):
		worldBuilderScreen.leftMouseDown(argsList[1:])
		return 1
	return 0

def rightMouseDown (argsList):
	# allows overides for mods
	if (CvScreenUtilsInterface.getScreenUtils().rightMouseDown(argsList)):
		return

	if ( argsList[0] == WORLDBUILDER_SCREEN ):
		worldBuilderScreen.rightMouseDown(argsList)
		return 1
	return 0

def mouseOverPlot (argsList):
	# allows overides for mods
	if (CvScreenUtilsInterface.getScreenUtils().mouseOverPlot(argsList)):
		return

	if (WORLDBUILDER_SCREEN == argsList[0]):
		worldBuilderScreen.mouseOverPlot(argsList)

def handleInput (argsList):
	# handle input is called when a screen is up
	#
	inputClass = PyScreenInput.ScreenInput(argsList)

	# allows overides for mods
	ret = CvScreenUtilsInterface.getScreenUtils().handleInput( (inputClass.getPythonFile(),inputClass) )

	# get the screen that is active from the HandleInputMap Dictionary
	screen = HandleInputMap.get( inputClass.getPythonFile() )

	# call handle input on that screen
	if ( screen and not ret):
		return screen.handleInput(inputClass)
	return 0

# <!-- custom: Called by the DLL's main-menu timer (armSASPilotMenuTimer): the EXE finds only EntryPoints modules by name, so calling SASPilot directly failed with "Can't find module SASPilot" (2026-12-01).
# Returns 0 to stop the timer when SASPilot is off. (Claude code Opus 5.5) -->
def onSASPilotMenuTick():
	return SASPilot.onMenuTick()

def update (argsList):
	SASPilot.onScreenUpdate()
	# allows overides for mods
	if (CvScreenUtilsInterface.getScreenUtils().update(argsList)):
		return

	if (HandleInputMap.has_key(argsList[0])):
		screen = HandleInputMap.get(argsList[0])
		screen.update(argsList[1])

def onClose (argsList):
	# <!-- custom: Record the engine's close callback even when a screen has no custom onClose handler.
	# Numeric registered screen IDs avoid a duplicate screen-name registry; this records the callback, not a guarantee that an override closed the screen. (GPT-6.1-Sol) -->
	if argsList[0] in HandleInputMap:
		SASGameRecordActions.logScreenAction(SASGameRecordActions.SCREEN_PYTHON_SCREEN, SASGameRecordActions.CLOSE_CALLBACK, argsList[0])
	# allows overides for mods
	bHandled = CvScreenUtilsInterface.getScreenUtils().onClose(argsList)
	if not bHandled and argsList[0] in HandleCloseMap:
		screen = HandleCloseMap.get(argsList[0])
		screen.onClose()
	redrawScoreboardForAdvisor(HandleInputMap.get(argsList[0]), False)
	# <!-- custom: All standard/Sevopedia page IDs share the pedia object, but a close callback alone does not prove it hidden.
	# Preserve override dispatch, then confirm the screen inactive before clearing the observed overlay; an override may have kept it open.
	# This event-driven probe is gated before screen queries and never polls frames. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	game = CyGame()
	if game.isSASRuntimeStatusRecordingEnabled() and pediaMainScreen is not None and HandleInputMap.get(argsList[0]) is pediaMainScreen:
		if not pediaMainScreen.getScreen().isActive():
			game.updateSASRuntimeStatusCivilopedia(False, False)

# Forced screen update
def forceScreenUpdate (argsList):
	# allows overides for mods
	if (CvScreenUtilsInterface.getScreenUtils().forceScreenUpdate(argsList)):
		return

	# Tech chooser update (forced from net message)
	if ( argsList[0] == TECH_CHOOSER ):
		techChooser.updateTechRecords(false)
	# Main interface Screen
	elif ( argsList[0] == MAIN_INTERFACE ):
		mainInterface.updateScreen()
	# world builder Screen
	elif ( argsList[0] == WORLDBUILDER_SCREEN ):
		worldBuilderScreen.updateScreen()
	# world builder diplomacy Screen
	elif ( argsList[0] == WORLDBUILDER_DIPLOMACY_SCREEN ):
		worldBuilderDiplomacyScreen.updateScreen()

# Forced redraw
def forceScreenRedraw (argsList):
	# allows overides for mods
	if (CvScreenUtilsInterface.getScreenUtils().forceScreenRedraw(argsList)):
		return

	# Main Interface Screen
	if ( argsList[0] == MAIN_INTERFACE ):
		mainInterface.redraw()
	elif ( argsList[0] == WORLDBUILDER_SCREEN ):
		worldBuilderScreen.redraw()
	elif ( argsList[0] == WORLDBUILDER_DIPLOMACY_SCREEN ):
		worldBuilderDiplomacyScreen.redraw()
	elif ( argsList[0] == TECH_CHOOSER ):
		techChooser.updateTechRecords(true)

def minimapClicked (argsList):
	# allows overides for mods
	if (CvScreenUtilsInterface.getScreenUtils().minimapClicked(argsList)):
		return

	if (MILITARY_ADVISOR == argsList[0]):
		militaryAdvisor.minimapClicked()
	return

############################################################################
## Misc Functions
############################################################################

def handleBack(screens):
	for iScreen in screens:
		if (HandleNavigationMap.has_key(iScreen)):
			screen = HandleNavigationMap.get( iScreen )
			screen.back()
	# <!-- custom: This callback receives a navigation request; its token does not assume mouse input or successful page movement. (GPT-6.1-Sol) -->
	CvUtil.pyPrintRecord("SCREEN_BACK_REQUEST")
	return 0

def handleForward(screens):
	for iScreen in screens:
		if (HandleNavigationMap.has_key(iScreen)):
			screen = HandleNavigationMap.get( iScreen )
			screen.forward()
	# <!-- custom: Match the backward-request token without attributing the request to a particular input device. (GPT-6.1-Sol) -->
	CvUtil.pyPrintRecord("SCREEN_FORWARD_REQUEST")
	return 0

def refreshMilitaryAdvisor (argsList):
	if (1 == argsList[0]):
		militaryAdvisor.refreshSelectedGroup(argsList[1])
	elif (2 == argsList[0]):
		militaryAdvisor.refreshSelectedLeader(argsList[1])
	elif (3 == argsList[0]):
		militaryAdvisor.drawCombatExperience()
	elif (argsList[0] <= 0):
		militaryAdvisor.refreshSelectedUnit(-argsList[0], argsList[1])

def updateMusicPath (argsList):
    szPathName = argsList[0]
    optionsScreen.updateMusicPath(szPathName)

def refreshOptionsScreen():
	optionsScreen.refreshScreen()

# <advc.004m>
def updateCameraStartDistance(): # Called by DLL and by InputUtil.updateCameraStartDistance
	MainOpt = BugCore.game.MainInterface
	choice = MainOpt.getDefaultCamDistance()
	newVal = None
	gc = CyGlobalContext()
	if choice == 0:
		gc.updateCameraStartDistance(False)
	# If these constants are changed, then they should also be changed in TXT_KEY_BUG_OPT_MAININTERFACE__DEFAULTCAMDISTANCE_HOVER (BUG Main Interface Options.xml).
	elif choice == 1:
		newVal = 2200
	elif choice == 2:
		newVal = 4100
	elif choice == 3:
		newVal = 6000
	else:
		gc.updateCameraStartDistance(True)
	if newVal is not None:
		gc.setDefineFLOAT('CAMERA_START_DISTANCE', newVal)
# </advc.004m>

def cityWarningOnClickedCallback(argsList):
	iButtonId = argsList[0]
	iData1 = argsList[1]
	iData2 = argsList[2]
	iData3 = argsList[3]
	# <!-- custom: This known Python callback supplies the choice meaning hidden by the generic native popup row; observe reviewed IDs before dispatch, without reading displayed text or changing the handler.
	# Gate before diagnostic-only context collection. (GPT-6.1-Sol) -->
	if SASGameRecordActions.isEnabled():
		SASGameRecordActions.logCityRecommendationResponse(CyGlobalContext(), iButtonId, iData1, iData2, iData3)
	iData4 = argsList[4]
	szText = argsList[5]
	bOption1 = argsList[6]
	bOption2 = argsList[7]
	city = CyGlobalContext().getPlayer(CyGlobalContext().getGame().getActivePlayer()).getCity(iData1)
	if (not city.isNone()):
		# <!-- custom: Dispatch the same named choice IDs assigned by button construction; no logging state participates in this gameplay decision. (GPT-6.1-Sol) -->
		if (iButtonId == SASPopupChoices.CITY_RECOMMENDATION.ACCEPT_RECOMMENDATION):
			if (city.isProductionProcess()):
				CyMessageControl().sendPushOrder(iData1, iData2, iData3, False, False, False)
			else:
				CyMessageControl().sendPushOrder(iData1, iData2, iData3, False, True, False)
		elif (iButtonId == SASPopupChoices.CITY_RECOMMENDATION.EXAMINE_CITY):
			CyInterface().selectCity(city, False)

def cityWarningOnFocusCallback(argsList):
	CyInterface().playGeneralSound("AS2D_ADVISOR_SUGGEST")
	CyInterface().lookAtCityOffset(argsList[0])
	return 0

def liberateOnClickedCallback(argsList):
	iButtonId = argsList[0]
	iData1 = argsList[1]
	iData2 = argsList[2]
	iData3 = argsList[3]
	# <!-- custom: This known Python callback supplies the choice meaning hidden by the generic native popup row; observe reviewed IDs before dispatch, without reading displayed text or changing the handler.
	# Gate before diagnostic-only context collection. (GPT-6.1-Sol) -->
	if SASGameRecordActions.isEnabled():
		SASGameRecordActions.logCityDispositionResponse(iButtonId, iData1, False)
	iData4 = argsList[4]
	szText = argsList[5]
	bOption1 = argsList[6]
	bOption2 = argsList[7]
	city = CyGlobalContext().getPlayer(CyGlobalContext().getGame().getActivePlayer()).getCity(iData1)
	if (not city.isNone()):
		# <!-- custom: Dispatch the same named choice IDs assigned by button construction; no logging state participates in this gameplay decision. (GPT-6.1-Sol) -->
		if (iButtonId == SASPopupChoices.LIBERATION.ACCEPT_LIBERATION):
			CyMessageControl().sendDoTask(iData1, TaskTypes.TASK_LIBERATE, 0, -1, False, False, False, False)
		elif (iButtonId == SASPopupChoices.LIBERATION.EXAMINE_CITY):
			CyInterface().selectCity(city, False)

def colonyOnClickedCallback(argsList):
	iButtonId = argsList[0]
	iData1 = argsList[1]
	iData2 = argsList[2]
	iData3 = argsList[3]
	# <!-- custom: This known Python callback supplies the choice meaning hidden by the generic native popup row; observe reviewed IDs before dispatch, without reading displayed text or changing the handler.
	# Gate before diagnostic-only context collection. (GPT-6.1-Sol) -->
	if SASGameRecordActions.isEnabled():
		SASGameRecordActions.logCityDispositionResponse(iButtonId, iData1, True)
	iData4 = argsList[4]
	szText = argsList[5]
	bOption1 = argsList[6]
	bOption2 = argsList[7]
	city = CyGlobalContext().getPlayer(CyGlobalContext().getGame().getActivePlayer()).getCity(iData1)
	if (not city.isNone()):
		# <!-- custom: Dispatch the same named choice IDs assigned by button construction; no logging state participates in this gameplay decision. (GPT-6.1-Sol) -->
		if (iButtonId == SASPopupChoices.COLONY.ACCEPT_COLONY):
			CyMessageControl().sendEmpireSplit(CyGlobalContext().getGame().getActivePlayer(), city.area().getID())
		elif (iButtonId == SASPopupChoices.COLONY.EXAMINE_CITY):
			CyInterface().selectCity(city, False)

def featAccomplishedOnClickedCallback(argsList):
	iButtonId = argsList[0]
	iData1 = argsList[1]
	iData2 = argsList[2]
	iData3 = argsList[3]
	# <!-- custom: This known Python callback supplies the choice meaning hidden by the generic native popup row; observe reviewed IDs before dispatch, without reading displayed text or changing the handler.
	# Gate before diagnostic-only context collection. (GPT-6.1-Sol) -->
	if SASGameRecordActions.isEnabled():
		SASGameRecordActions.logFeatResponse(iButtonId, iData1, iData2)
	iData4 = argsList[4]
	szText = argsList[5]
	bOption1 = argsList[6]
	bOption2 = argsList[7]

	# <!-- custom: Dispatch the same named choice IDs assigned by button construction; no logging state participates in this gameplay decision. (GPT-6.1-Sol) -->
	if (iButtonId == SASPopupChoices.FEAT.REQUEST_FEAT_DETAILS):
		if (iData1 == FeatTypes.FEAT_TRADE_ROUTE):
			showDomesticAdvisor(())
		# <!-- custom: new unit combat types -->
		elif ((iData1 >= FeatTypes.FEAT_UNITCOMBAT_ARCHER_BOW_SHORT) and (iData1 <= FeatTypes.FEAT_UNIT_SPY)):
			showMilitaryAdvisor()
		elif ((iData1 >= FeatTypes.FEAT_UNITCOMBAT_ARCHER_BOW_LONG) and (iData1 <= FeatTypes.FEAT_UNIT_SPY)):
			showMilitaryAdvisor()
		elif ((iData1 >= FeatTypes.FEAT_UNITCOMBAT_ARCHER_CROSSBOW) and (iData1 <= FeatTypes.FEAT_UNIT_SPY)):
			showMilitaryAdvisor()
		elif ((iData1 >= FeatTypes.FEAT_COPPER_CONNECTED) and (iData1 <= FeatTypes.FEAT_FOOD_CONNECTED)):
			# <!-- custom: resource-connected feat now belongs to the Foreign Trade cluster; open Bonuses tab there. (GPT-5.3-Codex) -->
			showForeignAdvisorTab(["foreigntrade", "BONUS"])
		elif ((iData1 == FeatTypes.FEAT_NATIONAL_WONDER)):
			# <!-- custom: These feats passed 2 for the wonders and 1 for the demographics tab, numbers from before SAS added the Score tab, which the screen ignored anyway, showing the tab last open.
			# It now opens a positive tab ID, as the scoreboard's power ratio needs, so they name the tabs by the screen's own IDs. (Claude code Opus 5.5) -->
			showInfoScreen([infoScreen.iTopCitiesID, 0])
		elif ((iData1 >= FeatTypes.FEAT_POPULATION_HALF_MILLION) and (iData1 <= FeatTypes.FEAT_POPULATION_2_BILLION)):
			showInfoScreen([infoScreen.iDemographicsID, 0])
		elif iData1 == FeatTypes.FEAT_CORPORATION_ENABLED:
			showCorporationScreen()

def featAccomplishedOnFocusCallback(argsList):
	iData1 = argsList[0]
	iData2 = argsList[1]
	iData3 = argsList[2]
	iData4 = argsList[3]
	szText = argsList[4]
	bOption1 = argsList[5]
	bOption2 = argsList[6]

	CyInterface().playGeneralSound("AS2D_FEAT_ACCOMPLISHED")
	# <!-- custom: implementing our new unit combat types, for example archery units: archers bow short, archers bow long, archers crossbow i am not sure exactly what this code does except play a sound and why it does to some unit combat types and not others, but for now for simplicity and such i am just going to change the combat type here too.
	# Adding the crossbows too, i don't know if this is safe considering they were not added before, but testing to see what happens, maybe it works.
	# (?) -->
	#if ((iData1 >= FeatTypes.FEAT_UNITCOMBAT_ARCHER) and (iData1 <= FeatTypes.FEAT_FOOD_CONNECTED)):
	#	CyInterface().lookAtCityOffset(iData2)
	if (( (iData1 >= FeatTypes.FEAT_UNITCOMBAT_ARCHER_BOW_SHORT) or (iData1 >= FeatTypes.FEAT_UNITCOMBAT_ARCHER_BOW_LONG) or (iData1 >= FeatTypes.FEAT_UNITCOMBAT_ARCHER_CROSSBOW) ) and (iData1 <= FeatTypes.FEAT_FOOD_CONNECTED)):
		CyInterface().lookAtCityOffset(iData2)
	return 0

#######################################################################################
## Handle Close Map
#######################################################################################
HandleCloseMap = { DAWN_OF_MAN : dawnOfMan,
					SPACE_SHIP_SCREEN : spaceShip,			
					TECH_CHOOSER : techChooser,			
				# add new screens here
				}

#######################################################################################
## Handle Input Map
#######################################################################################
HandleInputMap = { MAIN_INTERFACE : mainInterface,
#					DOMESTIC_ADVISOR : domesticAdvisor,
					# <!-- custom: route RELIGION_SCREEN input to Policy advisor because Religion is now a native Policy tab. (GPT-5.3-Codex) -->
					RELIGION_SCREEN : policyAdvisorScreen,
					# <!-- custom: route CORPORATION_SCREEN input to Policy advisor because Corporation is now a native Policy tab. (GPT-5.3-Codex) -->
					CORPORATION_SCREEN : policyAdvisorScreen,
					POLICY_ADVISOR_SCREEN : policyAdvisorScreen,
					TECH_CHOOSER : techChooser,
					FOREIGN_ADVISOR : foreignTradeAdvisor,
					FOREIGN_DIPLOMACY_ADVISOR : foreignDiplomacyAdvisor,
#					MILITARY_ADVISOR : militaryAdvisor,
					DAWN_OF_MAN : dawnOfMan,
					WONDER_MOVIE_SCREEN : wonderMovie,
					ERA_MOVIE_SCREEN : eraMovie,
					SPACE_SHIP_SCREEN : spaceShip,
					INTRO_MOVIE_SCREEN : introMovie,
					OPTIONS_SCREEN : optionsScreen,
					INFO_SCREEN : infoScreen,
					WORLD_ADVISOR : worldAdvisorScreen,
					REPLAY_SCREEN : replayScreen,
					VICTORY_SCREEN : victoryScreen,
					TOP_CIVS : topCivs,
					HALL_OF_FAME : hallOfFameScreen,
					VICTORY_MOVIE_SCREEN : victoryMovie,
					# <!-- custom: route Espionage advisor input to the Foreign Diplomacy Advisor because Espionage is now a native Foreign Diplomacy tab; it had said "diplomacy shell", F3's file before the 2026-11-30 split (KI#1110). (GPT-5.3-Codex + Claude code Opus 5.5) -->
					ESPIONAGE_ADVISOR : foreignDiplomacyAdvisor,
					DAN_QUAYLE_SCREEN : danQuayleScreen,
					WORLDBUILDER_SCREEN : worldBuilderScreen,
					WORLDBUILDER_DIPLOMACY_SCREEN : worldBuilderDiplomacyScreen,
					DEBUG_INFO_SCREEN : debugInfoScreen,
					# advc.gfd:
					GAMEFONT_DISPLAY_SCREEN : GameFontDisplay.GameFontDisplay(),

				# add new screens here
				}

#######################################################################################
## Handle Navigation Map
#######################################################################################
HandleNavigationMap = {}

# advc.009b: Moved from the start of this file - to maybe avoid errors upon reloading.
# BUG - Options - start
import BugCore
AdvisorOpt = BugCore.game.Advisors
CustDomAdvOpt = BugCore.game.CustDomAdv
TechWindowOpt = BugCore.game.TechWindow
# BUG - Options - end

