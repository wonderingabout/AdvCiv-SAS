## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Copied from BtS's C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Assets\Python\Screens\CvIntroMovieScreen.py (the newest of the vanilla Civ4, Warlords and BtS copies), the copy SAS ran before (2026-11-22). See KI#1104. (Claude code Opus 5.5) -->
# <!-- custom: Note: AdvCiv-SAS moved from the Steam game to the GOG one on 2026-12-02, whose install has the same layout under C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4 in place of the Steam folder above; see the Quick Install Guide. (Claude code Opus 5.5) -->
from CvPythonExtensions import *
import CvUtil
# <!-- custom: Interface and movie art paths come from SASVisualUtils' shared cache, as python_resource_api.py asks of every SAS file, which this base-game copy became (KI#1104).
# BugEventManager already loads SASVisualUtils before CvScreensInterface and these screens, as the startup log shows, so this adds no import earlier than before. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
import SASVisualUtils as SASVisuals
import ScreenInput
import CvScreenEnums

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()
localText = CyTranslator()

# <!-- custom: The intro's steps, in the order they play: the 2K movie, the NVIDIA movie, the logo, then the game's intro movie.
# They were bare numbers 0 to 3 in bMovieState, an int despite its b prefix: 'bMovieState == 2' was unclear at a glance, said nothing of the logo, and a step added later could have reused a number; named, each branch says which step ends and which starts (the user, 2026-11-30).
# They sit at the top of the file, where BtS screens keep such constants (the Victory screen's UN_MEMBERS_SCREEN = 3), so the steps read in order before the code that switches between them. (Claude code Opus 5.5) -->
MOVIE_STATE_2K_INTRO = 0
MOVIE_STATE_NVIDIA_INTRO = 1
MOVIE_STATE_LOGO = 2
MOVIE_STATE_GAME_INTRO = 3

class CvIntroMovieScreen:
	"Intro Movie Screen"
	iMovieState = MOVIE_STATE_2K_INTRO
	def interfaceScreen (self):
		
		self.currentMovie = "ART_DEF_MOVIE_2K_INTRO"
		self.X_SCREEN = 0
		self.Y_SCREEN = 0
		self.W_SCREEN = 1024
		self.H_SCREEN = 768
		self.Y_TITLE = 12
		self.BORDER_HEIGHT = 100
		
		self.X_EXIT = 410
		self.Y_EXIT = 326
		
		game = CyGame()
		if ( game.isNetworkMultiPlayer() or game.isPitbossHost()):
			return
		
		self.createMovieScreen(self.currentMovie)
	
	def createMovieScreen(self, movieArtDef):
	
		if CyUserProfile().getGraphicOption(GraphicOptionTypes.GRAPHICOPTION_NO_MOVIES):
			return
		
		# Create a new screen, called IntroMovieScreen, using the file CvIntroMovieScreen.py for input
		screen = CyGInterfaceScreen( "IntroMovieScreen", CvScreenEnums.INTRO_MOVIE_SCREEN )
		screen.setDimensions(screen.centerX(0), screen.centerY(0), -1, -1)
		screen.setRenderInterfaceOnly(True)
		screen.showWindowBackground( False )
		screen.setShowFor( 0 )
		
		# Show the screen
		screen.showScreen(PopupStates.POPUPSTATE_IMMEDIATE, False)		
		
		# <!-- custom: Collapsed onto one line by python_multiline_calls.py --fix; the comment below sat inside the brackets and moved above unchanged.
		# It is a disabled third argument from the base game: the call passes "" where self.EXIT_TEXT was. See KI#21.7. (Claude code Opus 5.5) -->
		#self.EXIT_TEXT,
		screen.setButtonGFC("Exit", u"Your movies are not installed correctly.", "", self.X_EXIT, self.Y_EXIT, 400, 100, WidgetTypes.WIDGET_CLOSE_SCREEN, -1, -1, ButtonStyles.BUTTON_STYLE_STANDARD)
		
		# Play the movie
		movieFilePath = SASVisuals.MovieArt.getPath(movieArtDef)
		screen.playMovie( movieFilePath, -1, -1, -1, -1, 0)
		
	def createLogoScreen(self):
		screen = CyGInterfaceScreen( "IntroMovieScreen", CvScreenEnums.INTRO_MOVIE_SCREEN )
		screen.setRenderInterfaceOnly(True)
		screen.showWindowBackground( False )
		
		# Show the screen
		screen.showScreen(PopupStates.POPUPSTATE_IMMEDIATE, False)
		
		# Background First
		screen.setImageButton( "LogoBackground", SASVisuals.InterfaceArt.getPath("MAINMENU_LOAD"), screen.centerX(0)-2, screen.centerY(0)-2, 1028, 776, WidgetTypes.WIDGET_GENERAL, -1, -1 )
		
		# Logos
		screen.setImageButton( "Logos", SASVisuals.InterfaceArt.getPath("INTRO_LOGOS"), screen.centerX(0)+233, screen.centerY(0)+331, 549, 294, WidgetTypes.WIDGET_GENERAL, -1, -1 )
		
		screen.addMultilineText("LegalText1", "<font=1>" + localText.getText("TXT_LEGAL_LINE_1", ()) + "</font>", screen.centerX(0)+110, screen.centerY(0)+590, 804, 200, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
		screen.setLabel( "LegalText2", "Background", "<font=2>" + localText.getText("TXT_LEGAL_LINE_2", ()) + "</font>", CvUtil.FONT_CENTER_JUSTIFY, screen.centerX(0)+512, screen.centerY(0)+740, -0.1, FontTypes.SMALL_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1 )
		screen.setShowFor( 4000 )

	def closeScreen(self):
		screen = CyGInterfaceScreen( "IntroMovieScreen", CvScreenEnums.INTRO_MOVIE_SCREEN )
		screen.hideScreen()
		
	def hideScreen(self):
		screen = CyGInterfaceScreen( "IntroMovieScreen", CvScreenEnums.INTRO_MOVIE_SCREEN )
		screen.hideScreen()
	
	# Will handle the input for this screen...
	def handleInput (self, inputClass):
		screen = CyGInterfaceScreen( "IntroMovieScreen", CvScreenEnums.INTRO_MOVIE_SCREEN )
		if (inputClass.getNotifyCode() == NotifyCode.NOTIFY_MOVIE_DONE or inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED or inputClass.getNotifyCode() == NotifyCode.NOTIFY_CHARACTER):
			if (inputClass.getNotifyCode() != NotifyCode.NOTIFY_MOVIE_DONE):
				setNoIntroMovie(true)
			if self.iMovieState == MOVIE_STATE_GAME_INTRO:
				return self.hideScreen()
			elif self.iMovieState == MOVIE_STATE_LOGO:
				self.iMovieState = MOVIE_STATE_GAME_INTRO
				self.currentMovie = "ART_DEF_MOVIE_INTRO"
				self.closeScreen()
				self.createMovieScreen( "ART_DEF_MOVIE_INTRO" )
			elif self.iMovieState == MOVIE_STATE_NVIDIA_INTRO:
				self.iMovieState = MOVIE_STATE_LOGO
				self.closeScreen()
				self.createLogoScreen()
			else:
				self.iMovieState = MOVIE_STATE_NVIDIA_INTRO
				self.currentMovie = "ART_DEF_MOVIE_NVIDIA_INTRO"
				self.closeScreen()
				self.createMovieScreen( "ART_DEF_MOVIE_NVIDIA_INTRO" )
		return 0

	def update(self, fDelta):
		return
