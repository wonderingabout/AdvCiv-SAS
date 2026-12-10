# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Plans the lines of a tree of boxes, so none runs over a box or along another: the Technology Advisor's techs and the Sevopedia's unit and promotion trees; SASGraphLines draws them.
# The inherited arrows had a fixed shape per case, such as "2 columns right, 2 rows up", which fit the few OR prerequisites of one tree; with the AND prerequisites drawn too, about 45 more lines, they would have run over boxes and each other.
# No game call here, so .github/workflows/tests/source/test_graph_plan.py checks the plan on the real tech tree. See KI#1082.6. (Claude code Opus 5.5) -->

# <!-- custom: math for planOval's ellipse. (Claude code Opus 5.5) -->
import math

# <!-- custom: Two lines meeting end to end in one gap between columns would read as one, so they keep this many pixels apart or take another lane. (Claude code Opus 5.5) -->
LANE_END_GAP = 14

# <!-- custom: How strongly two lines of one color push each other apart, falling with the square of their distance, so that 1,000 px count for nothing, and how often the colors are gone over again. (Claude code Opus 5.5) -->
COLOR_NEARNESS = 1000000
COLOR_ROUNDS = 10


def _overlap(aFirst, aSecond):
	return aFirst[1] <= aSecond[2] and aSecond[1] <= aFirst[2]


def _pickBand(iColumn, iRow, iToColumn, iToRow, isClear, iBelowAll, dLoad, tNet):
	# <!-- custom: Where a line passes the columns between its two techs: its own row or the other tech's when no box is in the way, else a gap between two rows, so it runs under no box.
	# Our techs sit in odd rows, with a gap between two of them at the even number; a band already carrying other lines costs more. (Claude code Opus 5.5) -->
	iLow = min(iRow, iToRow)
	iHigh = max(iRow, iToRow)
	aCandidates = [(0, iRow), (1, iToRow)]
	for iBand in range(iLow + 1, iHigh):
		aCandidates.append((3, iBand))
	aCandidates.append((8, iLow - 1))
	aCandidates.append((8, iHigh + 1))
	# <!-- custom: Below the whole tree there is always room; without it, a line whose nearer ways were all blocked had none, and the planner stopped with an error (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	aCandidates.append((30, iBelowAll))
	aBest = None
	for (iCost, iBand) in aCandidates:
		if iBand < 0 or not isClear(iBand, iColumn + 1, iToColumn):
			continue
		for iGap in range(iColumn, iToColumn):
			if dLoad.get((iGap, iBand), tNet) != tNet:
				iCost += 3
		if aBest is None or iCost < aBest[0]:
			aBest = (iCost, iBand)
	for iGap in range(iColumn, iToColumn):
		dLoad[(iGap, aBest[1])] = tNet
	return aBest[1]


def _placeRuns(dRuns, dRows, iRowStep, iBoxHeight):
	# <!-- custom: The height of each horizontal run: runs of one row that share a gap between columns are spread over the box's side, those bound upwards first. (Claude code Opus 5.5) -->
	dBands = {}
	for tRun in dRuns.keys():
		dBands.setdefault(dRuns[tRun][0], []).append(tRun)
	dY = {}
	for iBand in dBands.keys():
		aLeft = [(float(dRuns[tRun][3]) / dRuns[tRun][4], dRuns[tRun][1], str(tRun), tRun) for tRun in dBands[iBand]]
		aLeft.sort()
		aLeft = [tSorted[3] for tSorted in aLeft]
		while aLeft:
			aGroup = [aLeft.pop(0)]
			for tMember in aGroup:
				for tRun in aLeft[:]:
					if _overlap(dRuns[tRun], dRuns[tMember]):
						aGroup.append(tRun)
						aLeft.remove(tRun)
			aOrdered = [(float(dRuns[tRun][3]) / dRuns[tRun][4], dRuns[tRun][1], str(tRun), tRun) for tRun in aGroup]
			aOrdered.sort()
			dTrack = {}
			for tSorted in aOrdered:
				iTrack = 0
				for tPlaced in dTrack.keys():
					if _overlap(dRuns[tSorted[3]], dRuns[tPlaced]):
						iTrack = max(iTrack, dTrack[tPlaced] + 1)
				dTrack[tSorted[3]] = iTrack
			iLast = max(dTrack.values())
			# <!-- custom: 8 px apart at a box's side, closer when many share it, and 5 px in the narrower gap between two rows. (Claude code Opus 5.5) -->
			iPitch = 8
			if iBand not in dRows:
				iPitch = 5
			elif iLast * iPitch > iBoxHeight - 8:
				iPitch = (iBoxHeight - 8) // iLast
			for tRun in aGroup:
				dY[tRun] = (iBand - 1) * iRowStep + iBoxHeight // 2 + (2 * dTrack[tRun] - iLast) * iPitch // 2
	return dY


def _placeVerticals(dVerticals, iGapWidth):
	# <!-- custom: The place of each vertical part inside its gap between two columns, spread over the gap; the longest first, so short ones stay near it. (Claude code Opus 5.5) -->
	dGaps = {}
	for tVertical in dVerticals.keys():
		dGaps.setdefault(tVertical[0], []).append(tVertical)
	dX = {}
	for iGap in dGaps.keys():
		aOrdered = [(dVerticals[tVertical][0] - dVerticals[tVertical][1], str(tVertical), tVertical) for tVertical in dGaps[iGap]]
		aOrdered.sort()
		aLanes = []
		dLane = {}
		for (iMinusLength, szKey, tVertical) in aOrdered:
			(iTop, iBottom) = dVerticals[tVertical]
			iLane = 0
			while iLane < len(aLanes) and [tOther for tOther in aLanes[iLane] if tOther[0] <= iBottom + LANE_END_GAP and iTop <= tOther[1] + LANE_END_GAP]:
				iLane += 1
			if iLane == len(aLanes):
				aLanes.append([])
			aLanes[iLane].append((iTop, iBottom))
			dLane[tVertical] = iLane
		for tVertical in dLane.keys():
			dX[tVertical] = (2 * dLane[tVertical] + 1) * iGapWidth // (2 * len(aLanes))
	return dX


def _joined(aSpans):
	# <!-- custom: Spans of one straight line as few as possible, as a tech's lines share their first part. (Claude code Opus 5.5) -->
	aSpans.sort()
	aResult = []
	for (iStart, iEnd) in aSpans:
		if aResult and iStart <= aResult[-1][1]:
			aResult[-1] = (aResult[-1][0], max(iEnd, aResult[-1][1]))
		else:
			aResult.append((iStart, iEnd))
	return aResult


def _getDistance(aFirst, aSecond):
	# <!-- custom: How far apart two boxes' lines, as (left, top, right, bottom) parts, come to each other. (Claude code Opus 5.5) -->
	iNearest = None
	for (iLeft, iTop, iRight, iBottom) in aFirst:
		for (iLeft2, iTop2, iRight2, iBottom2) in aSecond:
			iDistance = max(iLeft2 - iRight, iLeft - iRight2, iTop2 - iBottom, iTop - iBottom2, 0)
			if iNearest is None or iDistance < iNearest:
				iNearest = iDistance
	return iNearest


def _pickColors(dTechs, dLines, iColors, aEarlier=()):
	# <!-- custom: Each box's lines take the color whose other lines are the furthest away, in pixels.
	# Two earlier ways confused the eye: numbering the boxes in order gave Mysticism and Polytheism, one column apart, the same green.
	# Counting the gaps between columns that two boxes' lines share then missed lines a box apart: a green line entered Polytheism and another left Metal Casting just below, as if it went on (the user's remark, 2026-12-04), and two techs' lines that touched had one color. See KI#1082.6. (Claude code Opus 5.5) -->
	if iColors == 1:
		return dict([(source, 0) for source in dLines.keys()])
	aSources = [(dTechs[source], str(source), source) for source in dLines.keys()]
	aSources.sort()
	aSources = [tSorted[2] for tSorted in aSources]
	dNear = {}
	for i in range(len(aSources)):
		for j in range(i):
			iNear = COLOR_NEARNESS // (_getDistance(dLines[aSources[i]], dLines[aSources[j]]) + 30) ** 2
			if iNear > 0:
				dNear.setdefault(aSources[i], []).append((aSources[j], iNear))
				dNear.setdefault(aSources[j], []).append((aSources[i], iNear))
	# <!-- custom: The trees above count too: each of the Sevopedia's separate trees had been colored alone, so all of them started with white, then yellow (the user's remark, 2026-12-04). (Claude code Opus 5.5) -->
	dEarlier = {}
	for source in aSources:
		dEarlier[source] = [0] * iColors
		for (iColor, aLines) in aEarlier:
			dEarlier[source][iColor] += COLOR_NEARNESS // (_getDistance(dLines[source], aLines) + 30) ** 2
	dColors = {}
	# <!-- custom: The first round colors each box after those before it, the next ones again after all others, until nothing changes. (Claude code Opus 5.5) -->
	for iRound in range(COLOR_ROUNDS):
		bChanged = False
		for source in aSources:
			aiNear = dEarlier[source][:]
			for (other, iNear) in dNear.get(source, []):
				if other in dColors:
					aiNear[dColors[other]] += iNear
			if source not in dColors or min(aiNear) < aiNear[dColors[source]]:
				dColors[source] = aiNear.index(min(aiNear))
				bChanged = True
		if not bChanged:
			break
	return dColors


def planLines(dTechs, aEdges, iColumnStep, iRowStep, iBoxWidth, iBoxHeight, iHeadLength, iColors, aEarlier=None, iPageTop=0):
	# <!-- custom: dTechs gives each tech's (column, row); aEdges the (prerequisite, tech, bAny) pairs, bAny for one of several alternatives.
	# Returns the straight parts (x, y, length, bVertical, bAny, color), the arrow heads' (x, y, color), the (x, y, color) where a line branches and the (prerequisite, tech) pairs without a line, from the first column's box corner; a part's x and y are its line's middle.
	# aEarlier holds the lines of the trees drawn above on the same page, as (color, parts), and iPageTop this tree's top there; this tree's lines are added to it.
	# The color, 0 to iColors - 1, belongs to the box a line starts from, chosen so lines near each other differ. (Claude code Opus 5.5) -->
	dBoxes = {}
	dRows = {}
	for tech in dTechs.keys():
		dBoxes[dTechs[tech]] = tech
		dRows[dTechs[tech][1]] = 1

	def isClear(iBand, iFirst, iStop):
		for iColumn in range(iFirst, iStop):
			if (iColumn, iBand) in dBoxes:
				return False
		return True

	aOrdered = []
	aUndrawn = []
	for (source, target, bAny) in aEdges:
		# <!-- custom: A prerequisite in the same column, after it or outside the tree, as a modmod's could have, has no gap to draw a line in; the caller shows it otherwise (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if source not in dTechs or dTechs[target][0] <= dTechs[source][0]:
			aUndrawn.append((source, target))
			continue
		aOrdered.append((dTechs[target][0] - dTechs[source][0], abs(dTechs[target][1] - dTechs[source][1]), dTechs[source], dTechs[target], source, target, bAny))
	aOrdered.sort()

	# <!-- custom: Each run is [band, first gap, last gap, sum of the rows it leads to, count of lines]. (Claude code Opus 5.5) -->
	dRuns = {}

	def addRun(tRun, iBand, iFirst, iLast, iPull):
		aRun = dRuns.setdefault(tRun, [iBand, iFirst, iLast, 0, 0])
		aRun[1] = min(aRun[1], iFirst)
		aRun[2] = max(aRun[2], iLast)
		aRun[3] += iPull
		aRun[4] += 1

	dLoad = {}
	aRoutes = []
	for (iColumns, iRows, tFrom, tTo, source, target, bAny) in aOrdered:
		(iColumn, iRow) = tFrom
		(iToColumn, iToRow) = tTo
		iBand = iRow
		if iColumns > 1:
			iBand = _pickBand(iColumn, iRow, iToColumn, iToRow, isClear, max(dRows.keys()) + 1, dLoad, (source, bAny))
		tOut = ("out", source, bAny)
		tIn = ("in", target, source, bAny)
		tMiddle = tOut
		iLastGap = iToColumn - 1
		if iBand == iRow:
			addRun(tOut, iRow, iColumn, iLastGap, iToRow - iRow)
			if iToRow == iRow:
				tIn = tOut
			else:
				addRun(tIn, iToRow, iLastGap, iLastGap, iRow - iToRow)
		else:
			addRun(tOut, iRow, iColumn, iColumn, iToRow - iRow)
			if iBand == iToRow:
				tMiddle = tIn
				addRun(tIn, iToRow, iColumn, iLastGap, iRow - iToRow)
			else:
				tMiddle = ("gap", source, iBand, bAny)
				addRun(tMiddle, iBand, iColumn, iLastGap, 0)
				addRun(tIn, iToRow, iLastGap, iLastGap, iRow - iToRow)
		aRoutes.append((source, bAny, iColumn, iToColumn, tOut, tMiddle, tIn))

	dY = _placeRuns(dRuns, dRows, iRowStep, iBoxHeight)

	dVerticals = {}

	def addVertical(iGap, source, bAny, tFromRun, tToRun):
		if dY[tFromRun] == dY[tToRun]:
			return None
		tVertical = (iGap, source, bAny, tFromRun)
		iTop = min(dY[tFromRun], dY[tToRun])
		iBottom = max(dY[tFromRun], dY[tToRun])
		if tVertical in dVerticals:
			iTop = min(iTop, dVerticals[tVertical][0])
			iBottom = max(iBottom, dVerticals[tVertical][1])
		dVerticals[tVertical] = (iTop, iBottom)
		return tVertical

	aSteps = []
	for (source, bAny, iColumn, iToColumn, tOut, tMiddle, tIn) in aRoutes:
		aSteps.append((source, bAny, iColumn, iToColumn, [(addVertical(iColumn, source, bAny, tOut, tMiddle), tOut, tMiddle), (addVertical(iToColumn - 1, source, bAny, tMiddle, tIn), tMiddle, tIn)]))
	dX = _placeVerticals(dVerticals, iColumnStep - iBoxWidth - iHeadLength)

	# <!-- custom: The straight parts of each tech's lines, joined where they share a stretch. (Claude code Opus 5.5) -->
	dSpans = {}
	aHeads = []
	for (source, bAny, iColumn, iToColumn, aTurns) in aSteps:
		iX = (iColumn - 1) * iColumnStep + iBoxWidth
		for (tVertical, tFromRun, tToRun) in aTurns:
			if tVertical is None:
				continue
			iTurnX = (tVertical[0] - 1) * iColumnStep + iBoxWidth + dX[tVertical]
			dSpans.setdefault((source, bAny, False, dY[tFromRun]), []).append((iX, iTurnX))
			dSpans.setdefault((source, bAny, True, iTurnX), []).append((min(dY[tFromRun], dY[tToRun]), max(dY[tFromRun], dY[tToRun])))
			iX = iTurnX
		iEnd = (iToColumn - 1) * iColumnStep - iHeadLength
		iY = dY[aTurns[1][2]]
		dSpans.setdefault((source, bAny, False, iY), []).append((iX, iEnd))
		aHeads.append((iEnd, iY, source))
	aParts = []
	dNets = {}
	dLines = {}
	for tKey in dSpans.keys():
		(source, bAny, bVertical, iLine) = tKey
		for (iStart, iEnd) in _joined(dSpans[tKey]):
			dNets.setdefault((source, bAny), []).append((bVertical, iLine, iStart, iEnd))
			if bVertical:
				aParts.append((iLine, iStart, iEnd - iStart, True, bAny, source))
				dLines.setdefault(source, []).append((iLine, iPageTop + iStart, iLine, iPageTop + iEnd))
			else:
				aParts.append((iStart, iLine, iEnd - iStart, False, bAny, source))
				dLines.setdefault(source, []).append((iStart, iPageTop + iLine, iEnd, iPageTop + iLine))

	# <!-- custom: The arrow heads count too, as they come closer to the next box's lines than the lines do (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	for (iX, iY, source) in aHeads:
		dLines[source].append((iX, iPageTop + iY, iX + iHeadLength, iPageTop + iY))
	# <!-- custom: The colors come last, as they need the lines' places; until then a part names its box. (Claude code Opus 5.5) -->
	if aEarlier is None:
		aEarlier = []
	dColors = _pickColors(dTechs, dLines, iColors, aEarlier)
	for source in dLines.keys():
		aEarlier.append((dColors[source], dLines[source]))
	aParts = [(iX, iY, iLength, bVertical, bAny, dColors[source]) for (iX, iY, iLength, bVertical, bAny, source) in aParts]
	aHeads = [(iX, iY, dColors[source]) for (iX, iY, source) in aHeads]

	# <!-- custom: A line branches where a part ends on another part of the same tech's lines between its ends; a dot there tells it from two lines crossing. (Claude code Opus 5.5) -->
	dBranches = {}
	for tNet in dNets.keys():
		for (bVertical, iLine, iStart, iEnd) in dNets[tNet]:
			for (bOtherVertical, iOtherLine, iOtherStart, iOtherEnd) in dNets[tNet]:
				if bVertical != bOtherVertical and iOtherLine in (iStart, iEnd) and iOtherStart < iLine < iOtherEnd:
					if bVertical:
						dBranches[(iLine, iOtherLine, dColors[tNet[0]])] = 1
					else:
						dBranches[(iOtherLine, iLine, dColors[tNet[0]])] = 1
				elif bVertical and not bOtherVertical and iStart < iOtherLine < iEnd and iOtherStart < iLine < iOtherEnd:
					dBranches[(iLine, iOtherLine, dColors[tNet[0]])] = 1
	return (aParts, aHeads, dBranches.keys(), aUndrawn)


# <!-- custom: Each leader's name and attitude under its portrait, and from how many leaders on they take two rings. (Claude code Opus 5.5) -->
OVAL_LABEL_W = 150
OVAL_LABELS_H = 42
OVAL_MANY = 26
OVAL_STEPS = 720


# <!-- custom: The middles of iCount portraits around an oval, clockwise from its top, for the Foreign Diplomacy Advisor's Relations tab and the UN victory screen.
# Evenly spaced along its line rather than by angle, which crowds its ends.
# Past OVAL_MANY every other one moves inwards, so names beside each other do not overlap. See KI#134.6. (Claude code Opus 5.5) -->
# <!-- custom: The oval's center, where the Relations tab draws its one selected leader, so its lines overlap one another much less. (Claude code Opus 5.5) -->
def getOvalCenter(iWidth, iHeight):
	return (int(iWidth / 2.0), int((iHeight - OVAL_LABELS_H) / 2.0))


def planOval(iCount, iWidth, iHeight, iSize):
	fCenterX = iWidth / 2.0
	fCenterY = (iHeight - OVAL_LABELS_H) / 2.0
	fRadiusX = fCenterX - OVAL_LABEL_W / 2
	fRadiusY = fCenterY - iSize / 2 - 4
	aPath = []
	fLength = 0.0
	fLastX = 0.0
	fLastY = -fRadiusY
	for iStep in range(OVAL_STEPS + 1):
		fAngle = 2 * math.pi * iStep / OVAL_STEPS
		fX = fRadiusX * math.sin(fAngle)
		fY = -fRadiusY * math.cos(fAngle)
		fLength += math.sqrt((fX - fLastX) ** 2 + (fY - fLastY) ** 2)
		aPath.append((fLength, fX, fY))
		fLastX = fX
		fLastY = fY
	aPoints = []
	# <!-- custom: Two rings need an even number of places: with an odd one, the first and last leaders sat side by side on the outer ring and touched. (Claude code Opus 5.5) -->
	iPlaces = iCount
	if iCount > OVAL_MANY:
		iPlaces += iCount % 2
	iStep = 0
	for i in range(iCount):
		while aPath[iStep][0] < fLength * i / iPlaces:
			iStep += 1
		(fAt, fX, fY) = aPath[iStep]
		if iCount > OVAL_MANY and i % 2 == 1:
			fX *= 1 - OVAL_LABEL_W / fRadiusX
			fY *= 1 - (iSize + OVAL_LABELS_H) / fRadiusY
		aPoints.append((int(fCenterX + fX), int(fCenterY + fY)))
	return aPoints


# <!-- custom: The portraits' side, smaller on two rings. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def getOvalSize(iCount, iSize):
	if iCount > OVAL_MANY:
		return iSize * 3 / 4
	return iSize
