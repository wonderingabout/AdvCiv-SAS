## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
#
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Copied from vanilla Civ4's C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Assets\Python\EntryPoints\CvDiplomacyInterface.py (only vanilla Civ4 ships it), the copy SAS ran before (2026-11-22). See KI#1104. (Claude code Opus 5.5) -->
# <!-- custom: Note: AdvCiv-SAS moved from the Steam game to the GOG one on 2026-12-02, whose install has the same layout under C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4 in place of the Steam folder above; see the Quick Install Guide. (Claude code Opus 5.5) -->
from CvPythonExtensions import *
import CvUtil
import CvDiplomacy
# <!-- custom: BUG's era color option, the attitude's color, the UI font sizes and BUG's text coloring, for getTradeScreenHeaderText. (Claude code Opus 5.5) -->
import BugCore
import BugUtil
import SASTextScale
import SASVisualUtils as SASVisuals

gc = CyGlobalContext()

def beginDiplomacy (argsList):
	"""
	This is what gets called when you first begin diplomacy
	The first parameter argsList[0] is the 'comment type', or how they feel about you
	"""
	# <!-- custom: Reading this hover refreshes an outdated stored attitude, as right after a load, before the EXE builds the header, which only reads the stored one.
	# See getTradeScreenHeaderText. (Claude code Opus 5.5) -->
	CyGameTextMgr().getAttitudeString(CyDiplomacy().getWhoTradingWith(), gc.getGame().getActivePlayer())
	eComment = argsList[0]
	commentArgsSize = argsList[1]
	if (commentArgsSize):
		commentArgs = argsList[2:]
		CvUtil.pyAssert(len(commentArgs)==commentArgsSize, "comment args tuple size mismatch")
		# <!-- custom: vanilla's Python 2 print statement became one print(...) string, which Python 2.4 and Ruff both parse, with the spaces the commas put between items. See KI#1104. (Claude code Opus 5.5) -->
		print("tuple size %s , commentArgsSize  %s" % (len(commentArgs), commentArgsSize))
	else:
		commentArgs=[]
	diploClass = CvDiplomacy.CvDiplomacy()
	diploClass.setAIComment(eComment, *commentArgs)	#unpack args tuple


def handleUserResponse (argsList):
	"First parameter of argsList if the comment they clicked on..."
	diploClass = CvDiplomacy.CvDiplomacy()

	eComment = argsList[0]
	iData1 = argsList[1]
	iData2 = argsList[2]
	diploClass.handleUserResponse(eComment, iData1, iData2)
	
def dealCanceled ():
	diploClass = CvDiplomacy.CvDiplomacy()

	diploClass.dealCanceled()
	
def refresh (argsList):
	diploClass = CvDiplomacy.CvDiplomacy()
	diploClass.determineResponses(argsList[0])

# <!-- custom: New: the diplomacy screen's header text, which the DLL's EXE patch shows in place of BtS's plain "Roosevelt - United States of America (Cautious)", with the attitude's smiley, color and exact value, in the UI font sizes (the user's ideas, 2026-12-03).
# It only reads the stored attitude: an earlier draft added up the hover's modifiers, which refreshed an outdated one, and that made the EXE build the header a second time inside the first, so the text doubled. See KI#1082.3. (Claude code Opus 5.5) -->
def getTradeScreenHeaderText(argsList):
	# <!-- custom: The EXE's header shows two texts: the leader's and civilization's names, and after the attitude's smiley, bAttitudePart's. (Claude code Opus 5.5) -->
	ePlayer, eOtherPlayer, iAttitude, bShowValue, bAttitudePart = argsList
	player = gc.getPlayer(ePlayer)
	if bAttitudePart:
		eAttitude = player.AI_getAttitude(eOtherPlayer)
		szText = gc.getAttitudeInfo(eAttitude).getDescription()
		if bShowValue:
			szText += u" (%+d)" % iAttitude
		szText = BugUtil.colorText(szText, SASVisuals.Attitude.getColor(eAttitude))
	else:
		szText = (u"%s - %s" % (player.getName(), player.getCivilizationShortDescription(0))).replace(u"&", u"&amp;").replace(u"<", u"&lt;").replace(u">", u"&gt;")
		# <!-- custom: Then the leader's era, like ours at the top left of the main interface, with BUG's option for its color (the user's idea, 2026-12-03). (Claude code Opus 5.5) -->
		szEra = gc.getEraInfo(player.getCurrentEra()).getDescription()
		ClockOpt = BugCore.game.NJAGC
		if ClockOpt.isUseEraColor():
			iEraColor = ClockOpt.getEraColor(gc.getEraInfo(player.getCurrentEra()).getType())
			if iEraColor >= 0:
				szEra = BugUtil.colorText(szEra, iEraColor)
		szText += u" - " + szEra
	return SASTextScale.sasFontTagLabel.bold + szText + SASTextScale.SAS_FONT_TAG_CLOSE

def toggleDebugLogging():
	CvDiplomacy.DebugLogging = not CvDiplomacy.DebugLogging
