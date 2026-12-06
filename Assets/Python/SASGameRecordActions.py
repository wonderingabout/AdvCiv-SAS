# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Keep revision-151 Python UI tracing tiny and factual: fixed screen/action labels plus scalar state only.
# Free-text search, names, paths, mouse movement, redraws, and other high-volume/private input deliberately stay outside SASGameRecord. (ChatGPT-5.6-Sol) -->

from CvPythonExtensions import CyEngine, CyGame, FeatTypes, OrderTypes # <!-- custom: CyEngine enumerates the EXE-owned map annotations while CyGame supplies the existing SGR bridge; FeatTypes exposes actual DLL enum names and OrderTypes disambiguates reviewed advisor production targets without repeating gameplay eligibility checks. (GPT-6.1-Sol) -->
import SASGameRecordConfig
import SASPopupChoices # <!-- custom: Resolve reviewed Python response names from the same UI catalog that creates buttons and assigns gameplay-handler IDs, rather than a recorder-owned duplicate table. (GPT-6.1-Sol) -->

# <!-- custom: Python 2.4 has no standard Enum class; shared named constants keep action labels consistent and make misspelled attribute references fail visibly.
# These are existing log tokens, not new numeric IDs or a separate runtime registry. (GPT-6.1-Sol) -->
SHOW_REQUEST = "SHOW_REQUEST"
SHOW = "SHOW"
HIDE = "HIDE"
NAVIGATE = "NAVIGATE"
BACK = "BACK"
FORWARD = "FORWARD"
CLOSE_CALLBACK = "CLOSE_CALLBACK"
SCROLL_UP = "SCROLL_UP"
SCROLL_DOWN = "SCROLL_DOWN"
SCROLL_UP_FAST = "SCROLL_UP_FAST"
SCROLL_DOWN_FAST = "SCROLL_DOWN_FAST"
CENTER_ACTIVE_PLAYER = "CENTER_ACTIVE_PLAYER"
AUTOCENTER_TOGGLE = "AUTOCENTER_TOGGLE"
BACKGROUND_STYLE_CYCLE = "BACKGROUND_STYLE_CYCLE"
EXPAND_LOCK_TOGGLE = "EXPAND_LOCK_TOGGLE"
VISIBILITY_TOGGLE = "VISIBILITY_TOGGLE"
# <!-- custom: A tabbed advisor showed a tab, on opening or on a tab change; its row names the tab by its registry key (SGR221). (Claude code Opus 5.5) -->
TAB_SHOWN = "TAB_SHOWN"

# <!-- custom: Screen/component tokens are diagnostic labels, not new Civ4 screen IDs; retain engine screen IDs separately in the numeric destination fields. (GPT-6.1-Sol) -->
SCREEN_BUG_OPTIONS = "BUG_OPTIONS"
SCREEN_DIPLOMACY = "DIPLOMACY"
SCREEN_DOMESTIC_ADVISOR = "DOMESTIC_ADVISOR"
SCREEN_FOREIGN_ADVISOR = "FOREIGN_ADVISOR"
SCREEN_FOREIGN_DIPLOMACY_ADVISOR = "FOREIGN_DIPLOMACY_ADVISOR"
SCREEN_INFO_SCREEN = "INFO_SCREEN"
SCREEN_MAP_ANNOTATIONS = "MAP_ANNOTATIONS"
SCREEN_MILITARY_ADVISOR = "MILITARY_ADVISOR"
SCREEN_OPTIONS = "OPTIONS"
SCREEN_POLICY_ADVISOR = "POLICY_ADVISOR"
SCREEN_PYTHON_SCREEN = "PYTHON_SCREEN"
SCREEN_SCOREBOARD = "SCOREBOARD"
SCREEN_SEVOPEDIA = "SEVOPEDIA"
SCREEN_TECH_CHOOSER = "TECH_CHOOSER"
SCREEN_VICTORY_SCREEN = "VICTORY_SCREEN"
SCREEN_WORLD_ADVISOR = "WORLD_ADVISOR"
SCREEN_WORLD_BUILDER = "WORLD_BUILDER"
SCREEN_WORLD_BUILDER_DIPLOMACY = "WORLD_BUILDER_DIPLOMACY"

# <!-- custom: Advance only at explicit new/load/reload boundaries; persistent screen objects must not suppress a later session's baseline.
# Zero also keeps disabled redraws on their cheap integer-comparison path. (GPT-6.1-Sol) -->
g_sessionSerial = 0
# <!-- custom: Hot-seat/player switches can expose different sign sets; retain one comparison baseline per active viewer so a perspective change cannot masquerade as annotation add/remove history. (ChatGPT-5.6-Sol) -->
_gMapAnnotationStateByViewer = {}
# <!-- custom: BUG DotMap planning markers are persisted per player; keep one comparison baseline per active viewer so hot-seat/player changes cannot manufacture another player's private planning changes. (ChatGPT-5.6-Sol) -->
_gDotMapStateByViewer = {}


def resetSession():
	global g_sessionSerial, _gMapAnnotationStateByViewer, _gDotMapStateByViewer
	if SASGameRecordConfig.getLogLevel() >= 2 and SASGameRecordConfig.getActionTraceEnabled():
		g_sessionSerial += 1
	_gMapAnnotationStateByViewer = {}
	_gDotMapStateByViewer = {}


def isEnabled():
	return SASGameRecordConfig.getLogLevel() >= 2 and SASGameRecordConfig.getActionTraceEnabled() and CyGame().isFinalInitialized()


# <!-- custom: Check the cached detail level and action-trace subject switch before constructing the native wrapper; enabled emitters reuse that one wrapper for the initialization check and output instead of constructing it twice. (GPT-6.1-Sol + ChatGPT-5.6-Sol) -->
def _getEnabledGame():
	if SASGameRecordConfig.getLogLevel() < 2 or not SASGameRecordConfig.getActionTraceEnabled():
		return None
	game = CyGame()
	if not game.isFinalInitialized():
		return None
	return game


# <!-- custom: Alt+S captions/landmarks are EXE-managed, save-backed annotations rather than units/cities, and SAS temporarily removes them while its annotation-visibility toggle is off.
# Reconstruct the logical set from currently exposed engine signs plus the persisted hidden-sign cache, then compare only at existing low-frequency session/active-player-turn/save/game-end observations.
# The key is (plot, owner): repeated caption text is not treated as identity, and hide/show cannot manufacture REMOVE/ADD rows because hidden cache entries represent the same logical annotation. (ChatGPT-5.6-Sol) -->
def _normalizeMapAnnotationCaption(szCaption):
	if isinstance(szCaption, unicode):
		return szCaption
	try:
		return szCaption.decode("latin_1")
	except:
		return unicode(str(szCaption), "latin_1", "replace")


def _collectMapAnnotations(aHiddenSigns, iViewer):
	annotations = {}
	visible = 0
	hidden = 0
	engine = CyEngine()
	for iSign in range(engine.getNumSigns()):
		sign = engine.getSignByIndex(iSign)
		plot = sign.getPlot()
		if plot is None or plot.isNone():
			continue
		eOwner = int(sign.getPlayerType())
		# <!-- custom: Player signs belong to one viewer; landmarks use -1 and are globally visible.
		# Do not let a locally enumerable hot-seat/multiplayer sign leak into another viewer's diagnostic baseline. (ChatGPT-5.6-Sol) -->
		if eOwner >= 0 and eOwner != iViewer:
			continue
		key = (int(plot.getX()), int(plot.getY()), eOwner)
		annotations[key] = (_normalizeMapAnnotationCaption(sign.getCaption()), 0)
		visible += 1
	if aHiddenSigns is not None:
		for item in aHiddenSigns:
			if item is None or len(item) < 4:
				continue
			iX, iY, ePlayer, szCaption = item[:4]
			ePlayer = int(ePlayer)
			if ePlayer >= 0 and ePlayer != iViewer:
				continue
			key = (int(iX), int(iY), ePlayer)
			# <!-- custom: A visible engine sign wins if an unusual transient state exposes both copies. (ChatGPT-5.6-Sol) -->
			if key not in annotations:
				annotations[key] = (_normalizeMapAnnotationCaption(szCaption), 1)
				hidden += 1
	return annotations, visible, hidden


def _mapAnnotationBridgeText(szCaption, bTextWithheld):
	if bTextWithheld or szCaption is None:
		return ""
	if isinstance(szCaption, unicode):
		return szCaption.encode("utf-8")
	return szCaption


# <!-- custom: This entire observer is diagnostic-only; normal annotation placement, visibility and saving do not depend on it.
# Check cached logging switches before collecting signs, comparing captions or converting Python bridge arguments; all row calls below share this gate.
# Keep future diagnostic work below the early return so disabled logging skips it too. (GPT-6.1-Sol) -->
def observeMapAnnotations(aHiddenSigns, szReason):
	game = _getEnabledGame()
	if game is None:
		return
	global _gMapAnnotationStateByViewer
	iViewer = int(game.getActivePlayer())
	current, iVisible, iHidden = _collectMapAnnotations(aHiddenSigns, iViewer)
	bTextWithheld = not SASGameRecordConfig.getMapAnnotationTextEnabled()
	if iViewer not in _gMapAnnotationStateByViewer:
		game.logSASGameRecordMapAnnotationSummary("SNAPSHOT", szReason, len(current), iVisible, iHidden, 0, 0, 0, bTextWithheld)
		keys = list(current.keys())
		keys.sort()
		for key in keys:
			szCaption, bHidden = current[key]
			game.logSASGameRecordMapAnnotation("SNAPSHOT", szReason, key[2], key[0], key[1], bHidden, "", _mapAnnotationBridgeText(szCaption, bTextWithheld), bTextWithheld)
		_gMapAnnotationStateByViewer[iViewer] = current
		return

	previous = _gMapAnnotationStateByViewer[iViewer]
	added = []
	edited = []
	removed = []
	for key in current:
		if key not in previous:
			added.append(key)
		elif previous[key][0] != current[key][0]:
			edited.append(key)
	for key in previous:
		if key not in current:
			removed.append(key)
	if not added and not edited and not removed:
		_gMapAnnotationStateByViewer[iViewer] = current
		return
	game.logSASGameRecordMapAnnotationSummary("CHANGE", szReason, len(current), iVisible, iHidden, len(added), len(edited), len(removed), bTextWithheld)
	for key in sorted(added):
		szCaption, bHidden = current[key]
		game.logSASGameRecordMapAnnotation("ADD", szReason, key[2], key[0], key[1], bHidden, "", _mapAnnotationBridgeText(szCaption, bTextWithheld), bTextWithheld)
	for key in sorted(edited):
		szOldCaption = previous[key][0]
		szCaption, bHidden = current[key]
		game.logSASGameRecordMapAnnotation("EDIT", szReason, key[2], key[0], key[1], bHidden, _mapAnnotationBridgeText(szOldCaption, bTextWithheld), _mapAnnotationBridgeText(szCaption, bTextWithheld), bTextWithheld)
	for key in sorted(removed):
		szOldCaption, bHidden = previous[key]
		game.logSASGameRecordMapAnnotation("REMOVE", szReason, key[2], key[0], key[1], bHidden, _mapAnnotationBridgeText(szOldCaption, bTextWithheld), "", bTextWithheld)
	_gMapAnnotationStateByViewer[iViewer] = current


# <!-- custom: BUG DotMap markers are user planning state saved independently from Alt+S captions.
# After text-sign recording was added, DotMap markers remained a separate unrecorded planning system; capture them too for archival and external human/LLM discussion without reopening the save or manually copying plot coordinates.
# Comparing red and blue city sites is one use, not the only one; each load supplies a fresh snapshot of the active viewer's saved markers before subsequent edits are recorded.
# Compare only the active viewer's persisted marker dictionary: (player, x, y) is identity, while color/layer are mutable presentation data and colors can repeat across candidate sites.
# The observer never treats overlay hide/show as marker deletion; visibility is already a separate interface-state observation.
# Immediate ModNet applications plus low-frequency lifecycle checks make normal edits prompt while retaining a fallback for script/direct state changes. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
def _collectDotMapMarkers(kDotMap, iViewer):
	markers = {}
	if kDotMap is None or not kDotMap.hasCities(iViewer):
		return markers
	for city in kDotMap.iterCities(iViewer):
		if city is None or city.point is None or len(city.point) < 2:
			continue
		key = (int(city.point[0]), int(city.point[1]))
		markers[key] = (int(city.color), int(city.layer))
	return markers


# <!-- custom: Gate this entire diagnostic observer before reading marker dictionaries or preparing bridge arguments; normal DotMap edits, rendering and saving do not depend on it. (GPT-6.1-Sol) -->
def observeDotMapMarkers(kDotMap, szReason):
	game = _getEnabledGame()
	if game is None:
		return
	global _gDotMapStateByViewer
	iViewer = int(game.getActivePlayer())
	current = _collectDotMapMarkers(kDotMap, iViewer)
	bVisible = bool(getattr(kDotMap, "visible", False))
	if iViewer not in _gDotMapStateByViewer:
		game.logSASGameRecordDotMapSummary("SNAPSHOT", szReason, len(current), bVisible, 0, 0, 0)
		for key in sorted(current):
			iColor, iLayer = current[key]
			game.logSASGameRecordDotMapMarker("SNAPSHOT", szReason, iViewer, key[0], key[1], -1, -1, iColor, iLayer)
		_gDotMapStateByViewer[iViewer] = current
		return

	previous = _gDotMapStateByViewer[iViewer]
	added = []
	edited = []
	removed = []
	for key in current:
		if key not in previous:
			added.append(key)
		elif previous[key] != current[key]:
			edited.append(key)
	for key in previous:
		if key not in current:
			removed.append(key)
	if not added and not edited and not removed:
		_gDotMapStateByViewer[iViewer] = current
		return
	game.logSASGameRecordDotMapSummary("CHANGE", szReason, len(current), bVisible, len(added), len(edited), len(removed))
	for key in sorted(added):
		iColor, iLayer = current[key]
		game.logSASGameRecordDotMapMarker("ADD", szReason, iViewer, key[0], key[1], -1, -1, iColor, iLayer)
	for key in sorted(edited):
		iOldColor, iOldLayer = previous[key]
		iColor, iLayer = current[key]
		game.logSASGameRecordDotMapMarker("EDIT", szReason, iViewer, key[0], key[1], iOldColor, iOldLayer, iColor, iLayer)
	for key in sorted(removed):
		iOldColor, iOldLayer = previous[key]
		game.logSASGameRecordDotMapMarker("REMOVE", szReason, iViewer, key[0], key[1], iOldColor, iOldLayer, -1, -1)
	_gDotMapStateByViewer[iViewer] = current


def logScreenAction(szScreen, szAction, iPrimary=-1, iSecondary=-1):
	game = _getEnabledGame()
	if game is None:
		return
	# <!-- custom: "-" for the binding's tab argument, which only TAB_SHOWN rows fill (SGR221). (Claude code Opus 5.5) -->
	game.logSASGameRecordScreenAction(szScreen, szAction, iPrimary, iSecondary, "-")


# <!-- custom: One call for every advisor in the tab registry, made where it accepts a page: on opening and on a tab change, not on redraws.
# The Tech Chooser (F6), with no footer tabs, stays out of the registry and writes only its SHOW_REQUEST row, as a registry entry would list a tab SASPilot and the tab CI check could not find; the unsupported BUG Military and Customizable Domestic advisors write none either (Codex's review).
# iPage is the tab's position in CvScreenEnums.ADVISOR_TABS, which every advisor's page numbers follow, so the key is read from there; szScreen is the advisor's SCREEN_ constant above, as on its SHOW_REQUEST rows.
# Gated before the registry lookup on the two cached settings, SGR's level and the action-trace switch, so while SGR is off a tab change costs this call and two cached reads; a page outside the registry fails loudly (SGR221).
# Callers do not pre-gate, unlike the DLL's hot paths, as the AGENTS.md rule prefers.
# These calls come on a click or an opening, never per frame, and a caller-side gate would itself be a call reading the same cache, so it would save nothing worth 22 guarded call sites, as for every other screen action here (the user's question, 2026-11-30). (Claude code Opus 5.5) -->
def logTabShown(szScreen, szAdvisor, iPage):
	game = _getEnabledGame()
	if game is None:
		return
	# <!-- custom: A negative page, such as -1 for the page last shown, would have indexed from the end and named the last tab (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if iPage < 0:
		raise ValueError("logTabShown(%s, %s): page %d is not a tab; pass the page shown" % (szScreen, szAdvisor, iPage))
	# <!-- custom: Imported here, past the gate, rather than at the top: the diagnostics tests load this module alone with stubbed engine modules, and a top-level import of the tab registry failed them all with ModuleNotFoundError (SGR221). (Claude code Opus 5.5) -->
	import CvScreenEnums
	game.logSASGameRecordScreenAction(szScreen, TAB_SHOWN, iPage, -1, CvScreenEnums.getAdvisorTabKeys(szAdvisor)[iPage])


def _scoreboardState(iScrollOffset, iBgStyle, bAlwaysExpand, bAutocenter):
	# <!-- custom: Conditional expressions in the first draft require Python 2.5; Civ4 uses Python 2.4.
	# Explicit branches preserve unresolved None values as -1. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	if iBgStyle is None:
		iStyle = -1
	else:
		iStyle = int(iBgStyle)
	if bAlwaysExpand is None:
		iExpand = -1
	else:
		iExpand = int(bool(bAlwaysExpand))
	if bAutocenter is None:
		iCenter = -1
	else:
		iCenter = int(bool(bAutocenter))
	return (int(iScrollOffset), iStyle, iExpand, iCenter)


def logScoreboardSnapshot(iScrollOffset, iBgStyle, bAlwaysExpand, bAutocenter):
	game = _getEnabledGame()
	if game is None:
		return False
	state = _scoreboardState(iScrollOffset, iBgStyle, bAlwaysExpand, bAutocenter)
	szValues = "scrollOffset=%d;bgStyle=%d;alwaysExpand=%d;autocenter=%d" % state
	game.logSASGameRecordInterfaceState(SCREEN_SCOREBOARD, "SNAPSHOT", "FIRST_DRAW", 4, szValues)
	return True


def captureScoreboardState(iScrollOffset, iBgStyle, bAlwaysExpand, bAutocenter):
	if not isEnabled():
		return None
	return _scoreboardState(iScrollOffset, iBgStyle, bAlwaysExpand, bAutocenter)


def logScoreboardChange(szReason, before, iScrollOffset, iBgStyle, bAlwaysExpand, bAutocenter):
	if before is None:
		return
	game = _getEnabledGame()
	if game is None:
		return
	after = _scoreboardState(iScrollOffset, iBgStyle, bAlwaysExpand, bAutocenter)
	if before == after:
		return
	names = ("scrollOffset", "bgStyle", "alwaysExpand", "autocenter")
	# <!-- custom: Switched to logSASGameRecordInterfaceStateChanges in SGR223: the changes were joined into one KEY=old>new;... value that every log reader had to split, and now get a row each. (Claude code Opus 5.5) -->
	changes = []
	for i in range(len(names)):
		if before[i] != after[i]:
			changes.extend([names[i], str(before[i]), str(after[i])])
	game.logSASGameRecordInterfaceStateChanges(SCREEN_SCOREBOARD, szReason, changes)


def logBooleanInterfaceChange(szComponent, szReason, szKey, bOldValue, bNewValue):
	game = _getEnabledGame()
	if game is None:
		return
	bOld = bool(bOldValue)
	bNew = bool(bNewValue)
	if bOld == bNew:
		return
	# <!-- custom: Switched to logSASGameRecordInterfaceStateChanges, as logScoreboardChange above in SGR223, so this change gets its own key, before and after fields instead of a packed KEY=old>new value. (Claude code Opus 5.5) -->
	game.logSASGameRecordInterfaceStateChanges(szComponent, szReason, [szKey, str(int(bOld)), str(int(bNew))])


# <!-- custom: Diplomacy conversations use a separate Python response callback rather than native ButtonPopup focus.
# Preserve the actual XML comment identity and counterpart before response dispatch, including navigation/refusal replies that need not produce a deal or war event; never copy the displayed conversation or edit-box text.
# The caller pre-gates context collection; the standard helper gate also keeps other callers from formatting values when tracing is disabled. (GPT-6.1-Sol) -->
def logDiplomacyResponse(gc, iComment, iOtherPlayer):
	game = _getEnabledGame()
	if game is None:
		return
	if iComment >= 0 and iComment < gc.getNumDiplomacyInfos():
		szComment = gc.getDiplomacyInfo(iComment).getType()
	else:
		szComment = "UNKNOWN_DIPLOMACY_COMMENT"
	# <!-- custom: Read the XML type itself instead of copying the handler's long string comparison chain into another enum/table; numeric callback payloads are omitted because arbitrary mod-defined replies can give them other meanings. (GPT-6.1-Sol) -->
	szValues = "commentId=%d;otherPlayer=%d;handling=NATIVE_RESPONSE" % (iComment, iOtherPlayer)
	game.logSASGameRecordInterfaceState(SCREEN_DIPLOMACY, "RESPONSE", szComment, 3, szValues)


_gFeatNames = None


# <!-- custom: Reuse the scalar interface-state bridge for companion Python response rows, retaining the native popup's numeric response separately.
# Callers below supply only fixed keys/labels, enum/XML identities and reviewed numbers, never argsList text/edit boxes.
# The supplied game has already passed the cached gate.
# A response is observed before callback dispatch, not proof that its command succeeded or that a human clicked. (GPT-6.1-Sol) -->
def _emitPythonPopupResponse(game, szCallback, iButton, choices, fields, szChoice="BUTTON_RESPONSE"):
	if choices is not None:
		szChoice = choices.getName(iButton)
	values = [("button", iButton), ("choice", szChoice), ("handling", "PYTHON_CALLBACK"), ("stage", "CALLBACK_DISPATCH")]
	values.extend(fields)
	game.logSASGameRecordInterfaceState("PYTHON_POPUP", "RESPONSE", szCallback, len(values), ";".join(["%s=%s" % item for item in values]))


# <!-- custom: The city-warning callback carries an actual OrderTypes/XML item, unlike ambiguous native production buttons; record its recommendation even when refused or the city disappeared before response.
# Resolve only direct XML IDs behind the gate; do not call canTrain/canConstruct or repeat the advisor's scoring. (GPT-6.1-Sol) -->
def logCityRecommendationResponse(gc, iButton, iCity, iOrder, iTarget):
	game = _getEnabledGame()
	if game is None:
		return
	szKind = "UNKNOWN_ORDER"
	szTarget = "-"
	if iOrder == OrderTypes.ORDER_TRAIN and iTarget >= 0 and iTarget < gc.getNumUnitInfos():
		szKind = "UNIT"
		szTarget = gc.getUnitInfo(iTarget).getType()
	elif iOrder == OrderTypes.ORDER_CONSTRUCT and iTarget >= 0 and iTarget < gc.getNumBuildingInfos():
		szKind = "BUILDING"
		szTarget = gc.getBuildingInfo(iTarget).getType()
	_emitPythonPopupResponse(game, "cityWarningOnClickedCallback", iButton, SASPopupChoices.CITY_RECOMMENDATION, [("cityId", iCity), ("orderId", iOrder), ("targetKind", szKind), ("targetId", iTarget), ("target", szTarget)])


# <!-- custom: Liberation and colony recommendations share accept/refuse/examine buttons but trigger different existing operations; preserve that distinction without querying new liberation/area eligibility for diagnostics. (GPT-6.1-Sol) -->
def logCityDispositionResponse(iButton, iCity, bColony):
	game = _getEnabledGame()
	if game is None:
		return
	if bColony:
		szCallback = "colonyOnClickedCallback"
		choices = SASPopupChoices.COLONY
	else:
		szCallback = "liberateOnClickedCallback"
		choices = SASPopupChoices.LIBERATION
	_emitPythonPopupResponse(game, szCallback, iButton, choices, [("cityId", iCity)])


# <!-- custom: Feats are DLL enums rather than XML infos.
# Build a small name map once from the exposed enum itself, only for enabled tracing; a copied numeric/name table would drift when SAS adds unit-combat feats.
# data2 is a city ID for several feat producers but unspecified for others, so retain its reviewed numeric payload without claiming that it always identifies a city. (GPT-6.1-Sol) -->
def logFeatResponse(iButton, iFeat, iContextData2):
	game = _getEnabledGame()
	if game is None:
		return
	global _gFeatNames
	if _gFeatNames is None:
		_gFeatNames = {}
		for szName in sorted(dir(FeatTypes)):
			if szName.startswith("FEAT_"):
				_gFeatNames[int(getattr(FeatTypes, szName))] = szName
	_emitPythonPopupResponse(game, "featAccomplishedOnClickedCallback", iButton, SASPopupChoices.FEAT, [("featId", iFeat), ("feat", _gFeatNames.get(iFeat, "UNKNOWN_FEAT")), ("contextData2", iContextData2)])


# <!-- custom: The three reviewed random-event callbacks carry the responding and other player IDs, with Yes/No meaning war or peace according to the specific handler.
# Capture rejection as well as acceptance, separately from later war/peace effects and without copying localized event text. (GPT-6.1-Sol) -->
def logEventDiplomacyResponse(szCallback, iButton, iPlayer, iOtherPlayer, bWar):
	game = _getEnabledGame()
	if game is None:
		return
	if bWar:
		choices = SASPopupChoices.EVENT_WAR
	else:
		choices = SASPopupChoices.EVENT_PEACE
	_emitPythonPopupResponse(game, szCallback, iButton, choices, [("respondingPlayer", iPlayer), ("otherPlayer", iOtherPlayer)])


# <!-- custom: The BUG debug event selector indexes EventTriggerInfos directly and appends Cancel; preserve its exact XML identity rather than its prettified display name.
# This observes the debug request, not a successful event outcome. (GPT-6.1-Sol) -->
def logEventTriggerResponse(gc, iButton, iPlayer):
	game = _getEnabledGame()
	if game is None:
		return
	szChoice = "BUTTON_RESPONSE"
	szTarget = "-"
	if iButton >= 0 and iButton < gc.getNumEventTriggerInfos():
		szChoice = "TRIGGER_EVENT"
		szTarget = gc.getEventTriggerInfo(iButton).getType()
	elif iButton == gc.getNumEventTriggerInfos():
		szChoice = "CANCEL"
	_emitPythonPopupResponse(game, "triggerRandomEvent", iButton, None, [("targetPlayer", iPlayer), ("eventTriggerId", iButton), ("eventTrigger", szTarget)], szChoice)


# <!-- custom: The Greatest Civilizations rows, moved here from CvTopCivs.printList so the screen keeps only a pre-gated hook, as the other recorder helpers do.
# Unlike the action-trace helpers above, these are level-1 history rows, and unlike them this helper does not check the level itself: callers must pre-gate on SASGameRecordConfig.getLogLevel() >= 1, so a disabled record skips the call and its argument work.
# The C++ bridges check gGameRecordLogLevel again only as a backstop.
# The all-player record: every alive player the ranking compared, with the value behind its rank, not only what the viewer read; guarded for a DLL without the bindings. (Claude code Opus 5.5) -->
def logTopCivs(gc, szCategoryKey, szHistorian, aiTopCivsValues, iListed, iUnknownListed, bShown):
	game = gc.getGame()
	if not hasattr(game, "logSASGameRecordTopCivs"):
		return
	iViewer = game.getActivePlayer()
	kViewerTeam = gc.getTeam(gc.getPlayer(iViewer).getTeam())
	game.logSASGameRecordTopCivs(szCategoryKey, szHistorian, iListed, len(aiTopCivsValues), iUnknownListed, bShown)
	for iRankLoop in range(len(aiTopCivsValues)):
		(iValue, iRankPlayer) = aiTopCivsValues[iRankLoop]
		bKnown = iRankPlayer == iViewer or kViewerTeam.isHasMet(gc.getPlayer(iRankPlayer).getTeam())
		game.logSASGameRecordTopCivsRank(szCategoryKey, iRankLoop + 1, iRankPlayer, iValue, iRankLoop < iListed, bKnown)
