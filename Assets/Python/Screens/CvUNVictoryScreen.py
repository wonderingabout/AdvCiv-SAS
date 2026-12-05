## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Copied from vanilla Civ4's C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Assets\Python\Screens\CvUNVictoryScreen.py (only vanilla Civ4 ships it), the copy SAS ran before (2026-11-22). See KI#1104. (Claude code Opus 5.5) -->
# <!-- custom: Note: AdvCiv-SAS moved from the Steam game to the GOG one on 2026-12-02, whose install has the same layout under C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4 in place of the Steam folder above; see the Quick Install Guide. (Claude code Opus 5.5) -->
from CvPythonExtensions import *
import CvUtil
# <!-- custom: Interface and movie art paths come from SASVisualUtils' shared cache, as python_resource_api.py asks of every SAS file, which this base-game copy became (KI#1104).
# BugEventManager already loads SASVisualUtils before CvScreensInterface and these screens, as the startup log shows, so this adds no import earlier than before. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
import SASVisualUtils as SASVisuals
import ScreenInput
import CvScreenEnums
# <!-- custom: SASGraphPlan places the leaders, and SASTextScale gives the text its size. (Claude code Opus 5.5) -->
import SASGraphPlan
import SASTextScale

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

# this class is shared by both the resource and technology foreign advisors

class CvUnVictoryScreen:

	def __init__(self):
		self.iScreen = -1
		self.nWidgetCount = 0
		self.WIDGET_ID = "UNVictoryWidget"
		self.SCREEN_NAME = "UNVictory"
		self.EXIT_ID = "UNVictoryExitWidget"
		self.BACKGROUND_ID = "UNVictoryBackground"
		self.Y_TITLE = 8
		self.H_BAR = 55
		self.W_LEADER = 64
		self.W_LEADERHEAD = 180
		self.H_LEADERHEAD = 216
		self.LEADERHEAD_MARGIN = 15

	def killScreen(self):
		if (self.iScreen >= 0):
			screen = self.getScreen()
			screen.hideScreen()
			self.iScreen = -1
		return

	def getScreen(self):
		return CyGInterfaceScreen(self.SCREEN_NAME + str(self.iScreen), CvScreenEnums.UN_SCREEN)

	def interfaceScreen (self):
	
		self.EXIT_TEXT = SASTextScale.sasFontTagTitle + localText.getText("TXT_KEY_PEDIA_SCREEN_EXIT", ()).upper() + SASTextScale.SAS_FONT_TAG_CLOSE

		self.iActiveLeader = CyGame().getActivePlayer()
		
		screen = self.getScreen()
		if screen.isActive():
			return
		screen.setRenderInterfaceOnly(True)
		screen.showScreen( PopupStates.POPUPSTATE_IMMEDIATE, False)
	
		# Set the background and exit button, and show the screen
		# <!-- custom: The whole game window, read at each opening; it was 1024 x 768. (Claude code Opus 5.5) -->
		self.W_SCREEN = screen.getXResolution()
		self.H_SCREEN = screen.getYResolution()
		screen.setDimensions(0, 0, self.W_SCREEN, self.H_SCREEN)
		screen.addDrawControl(self.BACKGROUND_ID, SASVisuals.InterfaceArt.getPath("SCREEN_UN_BG"), 0, 0, self.W_SCREEN, self.H_SCREEN, WidgetTypes.WIDGET_GENERAL, -1, -1 )
		screen.addPanel( "TopPanel", u"", u"", True, False, 0, 0, self.W_SCREEN, self.H_BAR, PanelStyles.PANEL_STYLE_TOPBAR )
		screen.addPanel( "BottomPanel", u"", u"", True, False, 0, self.H_SCREEN - self.H_BAR, self.W_SCREEN, self.H_BAR, PanelStyles.PANEL_STYLE_BOTTOMBAR )
		screen.showWindowBackground(False)
		screen.setText(self.EXIT_ID, "", self.EXIT_TEXT, CvUtil.FONT_RIGHT_JUSTIFY, self.W_SCREEN - 30, self.H_SCREEN - 42, 0, FontTypes.TITLE_FONT, WidgetTypes.WIDGET_CLOSE_SCREEN, -1, -1 )

		self.nWidgetCount = 0
		
		# Draw leader heads
		self.drawContents()
				
	# Drawing Leaderheads
	def drawContents(self):
	
		# <!-- custom: The same oval as the Foreign Diplomacy Advisor's Relations tab, over the whole game window, with our leader still in its middle.
		# It was a ring of fixed radius on a 1024 x 768 panel, where 48 civilizations' portraits and names covered one another (the user, 2026-12-04, whose idea for the Relations tab came from this screen). See KI#134.8. (Claude code Opus 5.5) -->
		screen = self.getScreen()
		aiLeaders = []
		for iPlayer in range(gc.getMAX_PLAYERS()):
			player = gc.getPlayer(iPlayer)
			if player.isAlive() and iPlayer != self.iActiveLeader and not player.isBarbarian() and not player.isMinorCiv():
				aiLeaders.append(iPlayer)
		iX = (self.W_SCREEN - self.W_LEADERHEAD) / 2
		iY = (self.H_SCREEN - self.H_LEADERHEAD) / 2
		screen.addPanel(self.getNextWidgetName(), "", "", False, False, iX - self.LEADERHEAD_MARGIN, iY - self.LEADERHEAD_MARGIN, self.W_LEADERHEAD + 2 * self.LEADERHEAD_MARGIN, self.H_LEADERHEAD + 2 * self.LEADERHEAD_MARGIN, PanelStyles.PANEL_STYLE_MAIN)
		screen.addLeaderheadGFC(self.getNextWidgetName(), gc.getPlayer(self.iActiveLeader).getLeaderType(), AttitudeTypes.ATTITUDE_PLEASED, iX, iY, self.W_LEADERHEAD, self.H_LEADERHEAD, WidgetTypes.WIDGET_GENERAL, -1, -1)
		aPoints = SASGraphPlan.planOval(len(aiLeaders), self.W_SCREEN, self.H_SCREEN - 2 * self.H_BAR, self.W_LEADER)
		iSize = SASGraphPlan.getOvalSize(len(aiLeaders), self.W_LEADER)
		for i in range(len(aiLeaders)):
			player = gc.getPlayer(aiLeaders[i])
			(iX, iY) = aPoints[i]
			iY += self.H_BAR
			screen.addDDSGFC(self.getNextWidgetName(), gc.getLeaderHeadInfo(player.getLeaderType()).getButton(), iX - iSize / 2, iY - iSize / 2, iSize, iSize, WidgetTypes.WIDGET_GENERAL, -1, -1)
			screen.setLabel(self.getNextWidgetName(), "", SASTextScale.labelText(player.getName()), CvUtil.FONT_CENTER_JUSTIFY, iX, iY + iSize / 2 + 5, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

	# returns a unique ID for a widget in this screen
	def getNextWidgetName(self):
		szName = self.WIDGET_ID + str(self.nWidgetCount)
		self.nWidgetCount += 1
		return szName
																
	# Handles the input for this screen...
	def handleInput (self, inputClass):			 
		return 0

	def update(self, fDelta):
		return
