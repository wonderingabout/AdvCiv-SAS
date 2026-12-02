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

gc = CyGlobalContext()

def beginDiplomacy (argsList):
	"""
	This is what gets called when you first begin diplomacy
	The first parameter argsList[0] is the 'comment type', or how they feel about you
	"""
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

def toggleDebugLogging():
	CvDiplomacy.DebugLogging = not CvDiplomacy.DebugLogging
