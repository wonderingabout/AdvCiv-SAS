# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Draws the lines SASGraphPlan plans, and their legend, for the Technology Advisor and the Sevopedia's unit and promotion trees, so the three look and read alike. See KI#1082.6. (Claude code Opus 5.5) -->

# <!-- custom: CvPythonExtensions has the widgets, CvUtil the text justification, SASTextScale the legend's font size and SASVisualUtils the arrow art. (Claude code Opus 5.5) -->
from CvPythonExtensions import *
import CvUtil
import SASTextScale
import SASVisualUtils as SASVisuals

# <!-- custom: SASSessionTunables says whether the lines are colored. (Claude code Opus 5.5) -->
import SASSessionTunables

# <!-- custom: How many colors the art has, from make_graph_line_art.py; the first is white.
# All light, as every background under them is dark, and none red, as the Renaissance one is; a new color or background needs a look at both (the user's remark). (Claude code Opus 5.5) -->
COLORS = 9
# <!-- custom: A line's thickness, a branch dot's side and an arrow head's, in pixels. (Claude code Opus 5.5) -->
THICKNESS = 2
DOT_SIZE = 6
ART_SIZE = 8
DASH = 4
DASH_STEP = 10
LEGEND_SAMPLE = 64
LEGEND_GAP = 24


def _getPieces(iLength, bAny):
	if not bAny:
		return [(0, iLength)]
	return [(iStart, min(DASH, iLength - iStart)) for iStart in range(0, iLength, DASH_STEP)]


# <!-- custom: For planLines: 1 without colors, so it does not choose any, which took most of its 18 ms (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def getNumColors():
	if SASSessionTunables.SAS_GRAPH_LINE_COLORS_ON:
		return COLORS
	return 1


def _getArt(szKind, iColor):
	return SASVisuals.InterfaceArt.getPath("SAS_GRAPH_%s_%d" % (szKind, iColor % COLORS))


def drawLines(screen, szPanel, getWidgetName, aParts, aHeads, aBranches, iLeft, iTop):
	for (iX, iY, iLength, bVertical, bAny, iColor) in aParts:
		szArt = _getArt("LINE", iColor)
		for (iStart, iPiece) in _getPieces(iLength, bAny):
			# <!-- custom: 1 px longer at each end, so two parts meet in a full corner. (Claude code Opus 5.5) -->
			if bVertical:
				screen.addDDSGFCAt(getWidgetName(), szPanel, szArt, iLeft + iX - 1, iTop + iY + iStart - 1, THICKNESS, iPiece + 2, WidgetTypes.WIDGET_GENERAL, -1, -1, False)
			else:
				screen.addDDSGFCAt(getWidgetName(), szPanel, szArt, iLeft + iX + iStart - 1, iTop + iY - 1, iPiece + 2, THICKNESS, WidgetTypes.WIDGET_GENERAL, -1, -1, False)
	for (iX, iY, iColor) in aHeads:
		screen.addDDSGFCAt(getWidgetName(), szPanel, _getArt("HEAD", iColor), iLeft + iX, iTop + iY - ART_SIZE / 2, ART_SIZE, ART_SIZE, WidgetTypes.WIDGET_GENERAL, -1, -1, False)
	for (iX, iY, iColor) in aBranches:
		screen.addDDSGFCAt(getWidgetName(), szPanel, _getArt("LINE", iColor), iLeft + iX - DOT_SIZE / 2, iTop + iY - DOT_SIZE / 2, DOT_SIZE, DOT_SIZE, WidgetTypes.WIDGET_GENERAL, -1, -1, False)


def drawLegend(screen, getWidgetName, iRight, iY):
	# <!-- custom: What the two kinds of line mean, ending at iRight around the height iY, as a dotted line alone does not say it. (Claude code Opus 5.5) -->
	for (szKey, bAny) in (("TXT_KEY_SAS_GRAPH_LEGEND_ANY", True), ("TXT_KEY_SAS_GRAPH_LEGEND_ALL", False)):
		szText = SASTextScale.labelText(CyTranslator().getText(szKey, ()))
		screen.setLabel(getWidgetName(), "Background", szText, CvUtil.FONT_RIGHT_JUSTIFY, iRight, iY - 10, 0, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)
		iX = iRight - CyInterface().determineWidth(szText) - ART_SIZE * 2 - LEGEND_SAMPLE
		for (iStart, iPiece) in _getPieces(LEGEND_SAMPLE, bAny):
			screen.addDDSGFC(getWidgetName(), _getArt("LINE", 0), iX + iStart - 1, iY - 1, iPiece + 2, THICKNESS, WidgetTypes.WIDGET_GENERAL, -1, -1)
		screen.addDDSGFC(getWidgetName(), _getArt("HEAD", 0), iX + LEGEND_SAMPLE, iY - ART_SIZE / 2, ART_SIZE, ART_SIZE, WidgetTypes.WIDGET_GENERAL, -1, -1)
		iRight = iX - LEGEND_GAP
