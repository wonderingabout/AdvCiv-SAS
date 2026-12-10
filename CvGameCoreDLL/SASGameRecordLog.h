// AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
// (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

#pragma once

#ifndef SAS_GAME_RECORD_LOG_H
#define SAS_GAME_RECORD_LOG_H

#include "CvReplayInfo.h" // <!-- custom: The rejection-collection interface uses the replay-owned enum; include its definition instead of duplicating categories or relying on a nonportable enum forward declaration. See KI#166.2. (GPT-6.1-Sol) -->
#include "AIStrategies.h" // <!-- custom: Exact AI strategy/victory-stage transition bridges use the native bitfield types while keeping the recorder interface type-safe. (ChatGPT-5.6-Sol) -->
#include <vector> // <!-- custom: Recorder-owned technology-choice candidates and rare goody-result unit lists use std::vector directly; include its defining header rather than relying on transitive core includes. (ChatGPT-5.6-Sol) -->
#include <utility> // <!-- custom: Public religion-decision provenance uses std::pair for already-computed candidate religion/value scores; include its defining header directly instead of relying on transitive core includes. (ChatGPT-5.6-Sol) -->
#include <string> // <!-- custom: The SASGameRecord session-settings bridge exposes only the active ini= argument as std::string; include the defining header directly instead of relying on transitive core includes. (ChatGPT-5.6-Sol) -->

// <!-- custom: Revision 151 added a commerce-logging CvPlayer reference above the previous forward-declaration block; CitySiteEvaluator.cpp then failed with C2065/C2143 because CvPlayer was not declared yet.
// Declare it before the first signature rather than relying on caller include order or adding the full player header. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
class CvPlayer;
class CvTalkingHeadMessage; // <!-- custom: Player-chat observations accept the EXE-delivered archive object by const reference; keep this public recorder header independent of its implementation. (ChatGPT-5.6-Sol) -->
class CvPopupInfo; // <!-- custom: Player popup-choice logging accepts the existing popup descriptor by const reference; forward-declare it to keep this lightweight public recorder header independent of popup implementation details. (ChatGPT-5.6-Sol) -->

// <!-- custom: Structured game-record rows for autoplay comparison, game analysis, user-assistance summaries, and external LLM review.
// This is not a classic BBAI diagnostic category: it has its own XML defines, its own SASGameRecord_*.log files, and its own lightweight public header.
// Call sites should still gate before invoking helpers so disabled logging does not compute logging-only arguments.
// Pointer-only hooks use forward declarations here to avoid pulling city/unit headers into ordinary game files. (ChatGPT-5.5 + GPT-5.5) -->
// <!-- custom: The effective level, from SAS_SGR_LOG_ON and SAS_SGR_LOG since SASGameRecord revision 214 (SGR214) (SAS_SGR_LOG alone before), is copied once after all GlobalDefines/module overrides finish loading.
// Keep the steady-state hot gate as a direct integer read: SASGameRecord hooks are intentionally widespread, and an out-of-line getter would impose a cross-translation-unit function call even at level 0 in ordinary non-LTCG Release builds.
// Before XML setup completes the zero-initialized cache safely means disabled.
// Callers must treat the cache as read-only and continue using gGameRecordLogLevel/getSASGameRecordLogLevel; only cacheSASGameRecordLogLevel writes it during GlobalDefines setup. (ChatGPT-5.6-Sol + Claude code Opus 5.5) -->
extern int g_iSASGameRecordLogLevel;
void cacheSASGameRecordLogLevel();
// <!-- custom: Revision 151 keeps the causal action/interface subject independently suppressible without making every hot caller query XML.
// Cache it beside the log level after all GlobalDefines/module overrides load; level-0 callers still short-circuit before consulting this switch. (ChatGPT-5.6-Sol) -->
extern bool g_bSASGameRecordActionTraceEnabled;
void cacheSASGameRecordActionTraceEnabled();
__forceinline bool isSASGameRecordLogEnabled() { return g_iSASGameRecordLogLevel > 0; }
__forceinline int getSASGameRecordLogLevel() { return g_iSASGameRecordLogLevel; }
__forceinline bool isSASGameRecordActionTraceEnabled() { return g_bSASGameRecordActionTraceEnabled; }
int getSASGameRecordTurnInterval();
// <!-- custom: Finalize buffered observations in the old game state before a new game or loaded save resets/replaces it.
// Only an opened recorder session emits final writer health; startup/repeated resets still retry and release shared output without creating a record. See KI#382. See KI#382.3. (ChatGPT-5.6-Sol + GPT-5.6-Sol + GPT-6.1-Sol) -->
void finalizeSASGameRecordLogSession(char const* szReason);
void startSASGameRecordLogForNewGame();
void logSASGameRecordNewGameStarted();
// <!-- custom: Python calls this once after GameStart/OnLoad dispatch completes so BUG/Autolog state reflects the current session, not its pre-handler value; callers must pre-gate logging. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
// <!-- custom: Python supplies graphics-profile dropdown values that are not exposed by the native DLL API; this remains a one-shot post-handler session diagnostic, not per-turn polling. (ChatGPT-5.6-Sol) -->
void logSASGameRecordDiagnosticContext(int iRenderQualityLevel, int iAntiAliasingIndex, int iAntiAliasingSamples, int iGlobeViewRenderLevel, int iMovieQualityLevel);
// <!-- custom: Python-owned configuration sources use one compact row family for the post-handler baseline and rare change callbacks.
// Values are percent-encoded before crossing the bridge, so the native writer never parses or guesses arbitrary configuration text. (ChatGPT-5.6-Sol) -->
void logSASGameRecordSessionSettings(char const* szEvent, char const* szReason, char const* szSource, char const* szGroup, int iCount, char const* szValues);
// <!-- custom: Added in SGR223 so callers pass a change's key, before and after as they are; the first draft passed KEY=old>new text that the recorder split again, which the user asked to drop. (Claude code Opus 5.5) -->
struct SASGameRecordSettingChange
{
	SASGameRecordSettingChange(char const* szKeyIn, char const* szBeforeIn, char const* szAfterIn) : szKey(szKeyIn), szBefore(szBeforeIn), szAfter(szAfterIn) {}
	// <!-- custom: Added so the bool callers' 1/0 spelling lives here: each of the three wrote its own pair of 1/0 ternaries once the change became three strings in SGR223. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	SASGameRecordSettingChange(char const* szKeyIn, bool bBefore, bool bAfter) : szKey(szKeyIn), szBefore(bBefore ? "1" : "0"), szAfter(bAfter ? "1" : "0") {}
	std::string szKey, szBefore, szAfter;
};
// <!-- custom: Added in SGR223 to replace the CHANGE rows' packed values=KEY=old>new;... with a GAME_RECORD_SESSION_SETTING_CHANGE or GAME_RECORD_INTERFACE_STATE_CHANGE row per changed key. (Claude code Opus 5.5) -->
void logSASGameRecordSessionSettingChanges(char const* szReason, char const* szSource, char const* szGroup, std::vector<SASGameRecordSettingChange> const& aChanges);
void logSASGameRecordInterfaceStateChanges(char const* szComponent, char const* szReason, std::vector<SASGameRecordSettingChange> const& aChanges);
// <!-- custom: Runtime map-view state has authoritative native getters and exact application points, unlike configured profile preferences.
// Keep one compact baseline plus change-only rows so support screenshots/view differences are reconstructible without UI polling. (ChatGPT-5.6-Sol) -->
// <!-- custom: Added in SGR223 so each runtime-view key is spelled once: the snapshot's format string and eight change callers each typed it, so a typo at a caller compiled and left its change rows unmatched to the snapshot. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
enum SASGameRecordRuntimeViewKey
{
	SGR_RUNTIME_VIEW_BARE_MAP,
	SGR_RUNTIME_VIEW_GLOBE_LAYER,
	SGR_RUNTIME_VIEW_GLOBE_VIEW,
	SGR_RUNTIME_VIEW_GRID,
	SGR_RUNTIME_VIEW_SCORES,
	SGR_RUNTIME_VIEW_YIELDS,
};
char const* getSASGameRecordRuntimeViewKeyName(SASGameRecordRuntimeViewKey eKey);
void logSASGameRecordRuntimeViewStateSnapshot(char const* szReason);
// <!-- custom: Changed szKey to SASGameRecordRuntimeViewKey in SGR223, for the reason above. (Claude code Opus 5.5) -->
void logSASGameRecordRuntimeViewBoolChange(char const* szReason, SASGameRecordRuntimeViewKey eKey, bool bOldValue, bool bNewValue);
void logSASGameRecordRuntimeViewLayerChange(char const* szReason, GlobeLayerTypes eOldLayer, GlobeLayerTypes eNewLayer);
// <!-- custom: Effective player options are applied asynchronously after the post-GameStart Python baseline.
// Log the native CvPlayer application point so startup synchronization and real user changes are not misattributed to an unrelated options-screen exit. (ChatGPT-5.6-Sol) -->
void logSASGameRecordPlayerOptionChange(PlayerTypes ePlayer, PlayerOptionTypes eOption, bool bOldValue, bool bNewValue);
// <!-- custom: Revision 151 adds a compact causal interface/action layer distinct from state snapshots: native controls report requests, Python screens report open/navigation events, and scoreboard local state reports only real changes.
// Screen/interface strings are fixed machine-readable tokens assembled by SAS-owned call sites; never pass user-entered/free-form text through these bridges.
// Callers pre-gate at level 2+ and, from revision 151 onward, the independent action-trace subject switch. (ChatGPT-5.6-Sol) -->
// <!-- custom: Accept the native control enum instead of separate action/source strings so accepted and rejected paths share one curated mapping. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void logSASGameRecordControlRequest(ControlTypes eControl, bool bAccepted);
// <!-- custom: Observe the exact soundtrack value returned by the DLL to the EXE, not confirmed playback.
// Era selection is one row per selector call; persistent victory/defeat override queries are change-deduplicated.
// Callers pre-gate at level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordSoundtrackSelection(EraTypes eCurrentEra, EraTypes ePreviousEra, int iSoundtrackIndex, int iSoundtrackId, int iPreviousSoundtrackId, char const* szAudioScript, char const* szSelectionMode);
void updateSASGameRecordSoundtrackOverride(bool bActive, char const* szAudioScript, char const* szSelectionMode);
// <!-- custom: Native ButtonPopup returns provide direct player-choice evidence for general popup buttons; record fixed popup/choice tokens plus only reviewed native numeric context, never popup/free-form/edit-box text or unreviewed generic payload slots.
// Widget-routed research/production selections have separate typed command rows; a production popup button alone cannot distinguish unit/building classes, projects and processes. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void logSASGameRecordPlayerPopupChoice(CvPopupInfo const& kInfo, int iButtonClicked);
// <!-- custom: Load/lead popup callbacks resolve an eligible-unit ordinal during actual handling; capture that already-selected target without repeating gameplay queries or treating the button as a persistent unit ID. (GPT-6.1-Sol) -->
void logSASGameRecordPopupUnitTarget(CvPopupInfo const& kInfo, int iButtonClicked, CvUnit const& kTarget);
// <!-- custom: Observe typed research and city-queue commands before application, covering both popup widgets and ordinary interface routes without guessing an input device or claiming successful gameplay results.
// Callers pre-gate at level 2+ and the action-trace switch; production data is the resolved XML item, not the popup's potentially ambiguous class/button ID. (GPT-6.1-Sol) -->
void logSASGameRecordPlayerResearchChoice(PlayerTypes ePlayer, TechTypes eTech, int iDiscover, bool bShift);
void logSASGameRecordPlayerProductionChoice(CvCity const& kCity, OrderTypes eOrder, int iData, bool bSave, bool bPop, int iPosition);
void logSASGameRecordPlayerProductionRemoval(CvCity const& kCity, int iRequestedIndex);
// <!-- custom: Observe typed MESSAGE_TYPE_CHAT insertions only after their explicit ChatTargetTypes scope matches the active player's archive.
// Metadata stays available at level 2+ action trace; arbitrary player-authored text remains withheld unless its separate default-off opt-in is enabled.
// This records archive delivery, not confirmed rendering or a network packet, and intentionally excludes voice/system/diplomacy message families. (ChatGPT-5.6-Sol) -->
void logSASGameRecordPlayerChat(PlayerTypes eArchivePlayer, CvTalkingHeadMessage const& kMessage);
// <!-- custom: Complete the typed native command-dispatch layer with city tasks and unit group/mission/command requests.
// Callers pre-gate at level 2+ and the action-trace switch; helpers record only direct payload/context and do not evaluate command legality or success. (ChatGPT-5.6-Sol) -->
void logSASGameRecordPlayerCityTask(CvCity const& kCity, TaskTypes eTask, int iData1, int iData2, bool bOption, bool bAlt, bool bShift, bool bCtrl);
void logSASGameRecordPlayerUnitGroupCommand(CvUnit const& kUnit, int iRequestedHeadId, CvUnit const* pHeadUnit);
void logSASGameRecordPlayerUnitMissionPush(CvUnit const& kUnit, MissionTypes eMission, int iData1, int iData2, MovementFlags eFlags, bool bShift, bool bModified);
void logSASGameRecordPlayerUnitAutoMission(CvUnit const& kUnit);
void logSASGameRecordPlayerUnitCommand(CvUnit const& kUnit, CommandTypes eCommand, int iData1, int iData2, bool bAlt);
// <!-- custom: Observe native city-circle submissions at enabled UI refreshes, with change-only snapshots for both Advanced Start and selected Settlers.
// Call begin/add/end only behind the level/action gate; early native returns still end the observation.
// Python-owned overlays are outside this trace; debug all-player city sites use a separate owner-labelled snapshot family. (GPT-6.1-Sol) -->
void beginSASGameRecordCityRecommendations(PlayerTypes ePlayer, bool bAdvancedStart, int iSettlerId);
void addSASGameRecordCityRecommendation(CvPlot const& kPlot, int iQuotedCost, PlayerTypes eStartingPlayer = NO_PLAYER);
// <!-- custom: The debug/yield overlay draws every alive civilization's shortlist in its own color, independently of selected-unit recommendations.
// Retain the owning player and existing shortlist rank without rescoring plots. (GPT-6.1-Sol) -->
void addSASGameRecordDebugCitySite(PlayerTypes eOwner, CvPlot const& kPlot, int iSiteRank);
// <!-- custom: Retain the actual ordinary recommendation gate (0/1); -1 means an early return before that branch.
// Advanced Start reports its independent branch as enabled.
// The debug-overlay flag separately records that branch, including an enabled empty set or clearing. (GPT-6.1-Sol) -->
void endSASGameRecordCityRecommendations(int iBranchEnabled = -1, bool bDebugSiteOverlay = false);
// <!-- custom: These codes identify recorder observations of the existing HUD countdown branches, not a new gameplay timer or translated-text parser.
// Share their numeric/name rows between producers and serialization; current frame/second clocks are deliberately outside this turn-count trace. (GPT-6.1-Sol) -->
#define SAS_RECORD_HUD_COUNTDOWN_ROWS(DO) \
	DO(SAS_RECORD_HUD_COUNTDOWN_NONE, NONE) \
	DO(SAS_RECORD_HUD_COUNTDOWN_ADVANCED_START_PEACE, ADVANCED_START_PEACE) \
	DO(SAS_RECORD_HUD_COUNTDOWN_VICTORY_ARRIVAL, VICTORY_ARRIVAL) \
	DO(SAS_RECORD_HUD_COUNTDOWN_TURN_LIMIT, TURN_LIMIT) \
	DO(SAS_RECORD_HUD_COUNTDOWN_RF_INTERLUDE, RF_INTERLUDE) \
	DO(SAS_RECORD_HUD_COUNTDOWN_RF_CHAPTER, RF_CHAPTER)
enum SASGameRecordHUDCountdown
{
#define SAS_RECORD_HUD_COUNTDOWN_ENUM(TYPE, NAME) TYPE,
	SAS_RECORD_HUD_COUNTDOWN_ROWS(SAS_RECORD_HUD_COUNTDOWN_ENUM)
#undef SAS_RECORD_HUD_COUNTDOWN_ENUM
};
// <!-- custom: Capture the HUD branch's existing value/optional chapter limit; only changes are written, including NONE when the notice clears. (GPT-6.1-Sol) -->
void logSASGameRecordHUDCountdown(SASGameRecordHUDCountdown eKind, int iValue, int iLimit = -1);
// <!-- custom: Query a local active human's setup offers at initial UI observation/applied action or changed target, with cached base/city quotes and changed-only output; callers must pre-gate recording/action tracing. (GPT-6.1-Sol) -->
void logSASGameRecordAdvancedStartOffers(CvPlayer const& kPlayer, CvPlot const* pTarget, bool bStateChanged);
// <!-- custom: Advanced Start has two distinct useful evidence layers: network choices show what a human submitted, while applied-result rows show which setup purchases/removals actually changed game state, including AI/automation actions.
// Context capture stays event-driven; commands can reference the last observed native circle snapshot without repeating UI checks or cost formulas. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void logSASGameRecordAdvancedStartContext(CvPlayer const& kPlayer);
void logSASGameRecordAdvancedStartChoice(PlayerTypes ePlayer, AdvancedStartActionTypes eAction, int iX, int iY, int iData, bool bAdd);
void logSASGameRecordAdvancedStartResult(CvPlayer const& kPlayer, AdvancedStartActionTypes eAction, int iX, int iY, int iRequestedData, int iResolvedData, bool bAdd, int iQuotedCost, int iPointsBefore, int iGoldBefore, int iCityId, int iObjectId);
// <!-- custom: Detailed WorldBuilder mutations mirror the save-persisted ordered edit event while adding session timing; callers pass controlled tokens/IDs plus optional script text under the shared capture policy; the writer quotes/escapes targets, and names stay withheld. (GPT-6.1-Sol) (ChatGPT-5.6-Sol) -->
void logSASGameRecordWorldBuilderEdit(char const* szCategory, char const* szAction, int iX, int iY, PlayerTypes eTargetPlayer, TeamTypes eTargetTeam, int iObjectId, char const* szTargetKind, char const* szTarget, char const* szSubject, int iOldValue, int iNewValue, bool bContentWithheld = false, bool bOldValueValid = true, bool bNewValueValid = true);
// <!-- custom: szTab added: the tab's key in CvScreenEnums.ADVISOR_TABS, such as GLANCE, on TAB_SHOWN rows; "-" otherwise, the default for native callers such as the city screen's (SGR221). (Claude code Opus 5.5) -->
void logSASGameRecordScreenAction(char const* szScreen, char const* szAction, int iPrimary = -1, int iSecondary = -1, char const* szTab = "-");
void logSASGameRecordInterfaceState(char const* szComponent, char const* szEvent, char const* szReason, int iCount, char const* szValues);
// <!-- custom: Logical Alt+S annotation snapshots/deltas are observed at low-frequency Python boundaries; free-form captions stay withheld unless their dedicated opt-in is enabled. (ChatGPT-5.6-Sol) -->
void logSASGameRecordMapAnnotationSummary(char const* szEvent, char const* szReason, int iTotal, int iVisible, int iHidden, int iAdded, int iEdited, int iRemoved, bool bContentWithheld);
// <!-- custom: Was a compared string, "SNAPSHOT", "ADD", "EDIT" or "REMOVE", that decided which captions or colors a row writes, so a misspelt one wrote a row with neither; an enum since SGR225, converted once where Python passes it. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
enum SASGameRecordAnnotationOp
{
	SGR_ANNOTATION_SNAPSHOT,
	SGR_ANNOTATION_ADD,
	SGR_ANNOTATION_EDIT,
	SGR_ANNOTATION_REMOVE,
};
bool getSASGameRecordAnnotationOp(char const* szName, SASGameRecordAnnotationOp& eOp);
void logSASGameRecordMapAnnotation(SASGameRecordAnnotationOp eOp, char const* szReason, int iOwnerPlayer, int iX, int iY, bool bHidden, char const* szOldCaption, char const* szNewCaption, bool bContentWithheld);
// <!-- custom: BUG DotMap planning markers have stable player/plot identity and controlled XML color IDs; record snapshots/deltas separately from arbitrary caption annotations. (ChatGPT-5.6-Sol) -->
void logSASGameRecordDotMapSummary(char const* szEvent, char const* szReason, int iTotal, bool bOverlayVisible, int iAdded, int iEdited, int iRemoved);
void logSASGameRecordDotMapMarker(SASGameRecordAnnotationOp eOp, char const* szReason, int iOwnerPlayer, int iX, int iY, int iOldColor, int iOldLayer, int iNewColor, int iNewLayer);
// <!-- custom: Each Greatest Civilizations ranking (CvTopCivs.py through SASGameRecordActions.logTopCivs): a summary row and one row per alive player with the value behind its rank, for the all-player record; the Timeline keeps only what the viewer read.
// Placed after the DotMap pair, which the first draft split. (Claude code Opus 5.5) -->
void logSASGameRecordTopCivs(char const* szCategory, char const* szHistorian, int iListed, int iRanked, int iUnknownListed, bool bShown);
void logSASGameRecordTopCivsRank(char const* szCategory, int iRank, int iPlayer, int iValue, bool bListed, bool bKnown);
// <!-- custom: Result and session-boundary rows let parsers distinguish an established game outcome from orderly recorder rollover; Runtime external exit evidence remains authoritative for process termination/crash observation. (ChatGPT-5.6-Sol) -->
void logSASGameRecordGameResult(char const* szEvent);
// <!-- custom: Four camera toggles have authoritative pre/post Boolean getters.
// Keep their resulting state in the same compact interface family as scoreboard/annotation state, while rotation/flying-mode-cycle controls remain request-only because no equivalent Boolean result exists.
// Replace the draft string triple with ControlTypes; one recorder-owned label list serves both request and camera-result serialization. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void logSASGameRecordCameraBoolChange(ControlTypes eControl, bool bOldValue, bool bNewValue);
// <!-- custom: Commerce setters can rebalance several percentages in one application.
// Record the authoritative active-human result as one compact row instead of inferring slider intent from button presses. (ChatGPT-5.6-Sol) -->
void logSASGameRecordCommercePercentChange(CvPlayer const& kPlayer, CommerceTypes eRequestedCommerce, bool bForced, int const* aiOldPercent);
// <!-- custom: The EXE can select an alternate CivilizationIV.ini through an ini= command-line argument. Expose only that raw argument internally to Python so the recorder can read the configured startup file; the path itself is never written to SASGameRecord. (ChatGPT-5.6-Sol) -->
std::string getSASGameRecordIniFileArgument();
void startSASGameRecordLogForLoadedSave();
// <!-- custom: Record the exact checkpoint metadata embedded in a real CvGame serialization; checkpoint persistence is unconditional save provenance, while the caller pre-gates only this diagnostic row at level 1+. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void logSASGameRecordSaveCheckpointSerialized(char const* szKind, int iTurn, int iElapsedTurn, char const* szUtc, uint uiMapRandState, uint uiSyncRandState, char const* szReason, char const* szOriginalBasename);

class CvRandom;
// <!-- custom: Level-3 RNG divergence tracking observes every advance of the authoritative game map/synchronized RNGs, including calls with NULL RandLog messages.
// Async randomness is intentionally excluded because it is deliberately non-lockstep/client-sensitive; local/temporary CvRandom helpers are excluded because they do not advance CvGame's authoritative map/synchronized streams.
// Keep the hot-path gate as one shared extern boolean so disabled/lower-detail runs do not call a recorder helper for every random number.
// Tracking state is recorder-local only and never serialized into CvRandom or savegames. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
extern bool g_bSASGameRecordRngTrackingActive;
// <!-- custom: Keep this closed recorder-only checkpoint vocabulary beside its API; unlike gameplay-wide cause metadata in CvEnums.h, these values exist solely to make distant SASGameRecord lifecycle hooks typo-safe and do not belong in CvGameCoreUtils. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
// <!-- custom: Recorder-owned vocabulary lists now generate both enum entries and their existing schema labels instead of maintaining each name again in a separate switch.
// NAME is the full C++ identifier; LABEL is the exact shorter log token stringified by the serializer, including deliberate exceptions such as SAS_EARLY_REMOTE_BARB.
// Keep row order stable to preserve numeric values; NONE sentinels, fallback handling and semantic mappings remain explicit.
// These macros generate declarations/cases only, with no runtime registry or string construction. (GPT-6.1-Sol) -->
#define SAS_RECORD_RNG_CHECKPOINT_REASON_ROWS(DO) \
	DO(SAS_RNG_CHECKPOINT_NEW_GAME_INITIALIZED, NEW_GAME_INITIALIZED) \
	DO(SAS_RNG_CHECKPOINT_MAP_REGENERATION_BEGIN, MAP_REGENERATION_BEGIN) \
	DO(SAS_RNG_CHECKPOINT_MAP_REGENERATION_END, MAP_REGENERATION_END) \
	DO(SAS_RNG_CHECKPOINT_AUTOPLAY_BEGIN, AUTOPLAY_BEGIN) \
	DO(SAS_RNG_CHECKPOINT_AUTOPLAY_END, AUTOPLAY_END) \
	DO(SAS_RNG_CHECKPOINT_END_GAME_TURN, END_GAME_TURN) \
	DO(SAS_RNG_CHECKPOINT_VICTORY, VICTORY) \
	DO(SAS_RNG_CHECKPOINT_GAME_END, GAME_END) \
	DO(SAS_RNG_CHECKPOINT_SAVE_LOADED, SAVE_LOADED) \
	DO(SAS_RNG_CHECKPOINT_SESSION_FINALIZE, SESSION_FINALIZE) \
	DO(SAS_RNG_CHECKPOINT_CONTROL_HANDOFF_BEFORE, CONTROL_HANDOFF_BEFORE) \
	DO(SAS_RNG_CHECKPOINT_CONTROL_HANDOFF_AFTER, CONTROL_HANDOFF_AFTER) \
	DO(SAS_RNG_CHECKPOINT_CONTROL_HANDOFF_TURN_BEGIN, CONTROL_HANDOFF_TURN_BEGIN) \
	DO(SAS_RNG_CHECKPOINT_CONTROL_HANDOFF_TURN_END, CONTROL_HANDOFF_TURN_END)
enum SASGameRecordRngCheckpointReason
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_RNG_CHECKPOINT_REASON_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void initializeSASGameRecordRngTracking();
void noteSASGameRecordRandomCall(CvRandom const* pRandom, unsigned short usRange, TCHAR const* szLog, int iData1, int iData2);
void noteSASGameRecordExternalRandomCall(CvRandom const* pRandom);
void noteSASGameRecordRandomSeedSet(CvRandom const* pRandom, unsigned int uiOldState, unsigned int uiNewState, bool bReseed);
void logSASGameRecordRngCheckpoint(int iGameTurn, SASGameRecordRngCheckpointReason eReason);
// <!-- custom: Emit one tiny authoritative completion marker after all current-turn gameplay/autoplay/sync cleanup and before the game clock advances.
// This remains available at levels 1/2 where the level-3 END_GAME_TURN RNG/state checkpoint is absent.
// Caller pre-gates at level 1+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordTurnCompleted(int iGameTurn);

class CvCity;
class CvCityAI; // <!-- custom: Realized AI building-choice hooks accept a CvCityAI reference; forward-declare it so this lightweight recorder header does not pull CvCityAI.h into every caller. (GPT-5.6-Sol) -->
// <!-- custom: Required by random-event APIs using CvPlayer references; this lightweight declaration fixed the resulting AgentIterator/CvPlayer compile errors. (GPT-5.6-Sol) -->
class CvPlayerAI;
class CvTeamAI;
class CvArea;
// <!-- custom: Record final authoritative AIStrategy transitions from AI_updateStrategyHash without exposing its protected raw strategy hash or rerunning any strategy evaluation; caller must pre-gate at GameRecord level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIStrategyChanges(CvPlayerAI const& kPlayer, AIStrategy eOldStrategies, AIStrategy eNewStrategies);
// <!-- custom: Record final authoritative 0..4 victory-route stage transitions from AI_updateVictoryStageHash using its already-computed before/after bitfields; caller must pre-gate at GameRecord level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIVictoryStageChanges(CvPlayerAI const& kPlayer, AIVictoryStage eOldStages, AIVictoryStage eNewStages);
// <!-- custom: Record only the final committed team worst-enemy replacement; caller passes the real selection pass's already-computed old/new enmity values, whether it is AdvCiv's recursive corrective pass, and pre-gates at GameRecord level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordWorstEnemyChanged(CvTeamAI const& kTeam, TeamTypes eOldEnemy, TeamTypes eNewEnemy, int iOldEnmity, int iNewEnmity, bool bRecursiveRecheck);
// <!-- custom: Record AreaAI changes at the two authoritative writers only: ordinary team calculation and UWAI's later alignment override.
// Callers pre-gate at GameRecord level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAreaAIChanged(CvTeamAI const& kTeam, CvArea const& kArea, AreaAITypes eOldType, AreaAITypes eNewType, char const* szSource);
// <!-- custom: AI target-city state is player+area scoped and has several authoritative/effective change paths.
// Keep the closed recorder-only source vocabulary typed so distant callers cannot silently drift in spelling; callers pre-gate at GameRecord level 2+. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_TARGET_CITY_CHANGE_SOURCE_ROWS(DO) \
	DO(SAS_AI_TARGET_CITY_AREA_SEARCH, AREA_SEARCH) \
	DO(SAS_AI_TARGET_CITY_RANDOM_CLEAR, RANDOM_CLEAR) \
	DO(SAS_AI_TARGET_CITY_DIPLO_COORDINATION, DIPLO_COORDINATION) \
	DO(SAS_AI_TARGET_CITY_AREA_REASSIGN_CLEAR, AREA_REASSIGN_CLEAR) \
	DO(SAS_AI_TARGET_CITY_CITY_REMOVED, CITY_REMOVED)
enum SASGameRecordAITargetCityChangeSource
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_TARGET_CITY_CHANGE_SOURCE_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void logSASGameRecordAITargetCityChanged(CvPlayerAI const& kPlayer, CvArea const& kArea, CvCity const* pOldCity, CvCity const* pNewCity, SASGameRecordAITargetCityChangeSource eSource, int iSelectionValue = -1);
// <!-- custom: Closed recorder-only outcomes/reasons for AI captured-city disposition.
// These describe realized KEEP/RAZE/LIBERATE decisions rather than gameplay-wide enums, so they remain with SASGameRecord. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_CONQUER_CITY_OUTCOME_ROWS(DO) \
	DO(SAS_AI_CONQUER_CITY_KEEP, KEEP) \
	DO(SAS_AI_CONQUER_CITY_RAZE, RAZE) \
	DO(SAS_AI_CONQUER_CITY_LIBERATE, LIBERATE)
enum SASGameRecordAIConquerCityOutcome
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_CONQUER_CITY_OUTCOME_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
#define SAS_RECORD_AI_CONQUER_CITY_REASON_ROWS(DO) \
	DO(SAS_AI_CONQUER_CITY_CANNOT_RAZE, CANNOT_RAZE) \
	DO(SAS_AI_CONQUER_CITY_DOMINATION3_PRIMARY_AREA_KEEP, DOMINATION3_PRIMARY_AREA_KEEP) \
	DO(SAS_AI_CONQUER_CITY_CULTURE_VICTORY, CULTURE_VICTORY) \
	DO(SAS_AI_CONQUER_CITY_UNLIKELY_LONG_TERM_BENEFIT, SAS_UNLIKELY_LONG_TERM_BENEFIT) \
	DO(SAS_AI_CONQUER_CITY_EARLY_REMOTE_BARB, SAS_EARLY_REMOTE_BARB) \
	DO(SAS_AI_CONQUER_CITY_EARLY_REMOTE_NONBARB, SAS_EARLY_REMOTE_NONBARB) \
	DO(SAS_AI_CONQUER_CITY_BARBARIAN_VALUE, BARBARIAN_VALUE) \
	DO(SAS_AI_CONQUER_CITY_NORMAL_VALUE, NORMAL_VALUE) \
	DO(SAS_AI_CONQUER_CITY_LIBERATION, LIBERATION) \
	DO(SAS_AI_CONQUER_CITY_LIBERATION_WITHHELD_HOSTAGE, LIBERATION_WITHHELD_HOSTAGE)
enum SASGameRecordAIConquerCityReason
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_CONQUER_CITY_REASON_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
// <!-- custom: Record one realized AI disposition for every AI_conquerCity path.
// Value/component fields are valid only when gameplay reached the corresponding raze valuation; callers pass already-computed values and pre-gate at GameRecord level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIConquerCityDecision(CvPlayerAI const& kPlayer, CvCity const& kCity, SASGameRecordAIConquerCityOutcome eOutcome, SASGameRecordAIConquerCityReason eReason, bool bEverOwned, int iCloseness = -1, bool bValueValid = false, int iRazeValueBeforeRandom = 0, int iRazeRandom = -1, int iRazeValue = 0, bool bComponentsValid = false, int iDistanceAndLocalPower = 0, int iMaintenanceDelta = 0, int iPopulationDelta = 0, int iPersonalityDominationDelta = 0, int iOtherDelta = 0, int iFinancialTrouble = -1, int iBarbarianRollPassed = -1, PlayerTypes eLiberationPlayer = NO_PLAYER);
// <!-- custom: Closed recorder-only reasons for foreground-UWAI war-plan lifecycle mutations.
// These describe why a real plan changed; they are not gameplay enums and therefore remain with SASGameRecord rather than CvGameCoreUtils. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_UWAI_WAR_PLAN_DECISION_REASON_ROWS(DO) \
	DO(SAS_UWAI_WAR_PLAN_ILLEGAL_TARGET, ILLEGAL_TARGET) \
	DO(SAS_UWAI_WAR_PLAN_VICTORY_DENIAL_DIRECT, VICTORY_DENIAL_DIRECT) \
	DO(SAS_UWAI_WAR_PLAN_IMMINENT_NEGATIVE_UTILITY, IMMINENT_NEGATIVE_UTILITY) \
	DO(SAS_UWAI_WAR_PLAN_IMMINENT_TIMEOUT, IMMINENT_TIMEOUT) \
	DO(SAS_UWAI_WAR_PLAN_PREPARATION_DEADLINE_REACHED, PREPARATION_DEADLINE_REACHED) \
	DO(SAS_UWAI_WAR_PLAN_PREPARATION_DEADLINE_NEGATIVE_UTILITY, PREPARATION_DEADLINE_NEGATIVE_UTILITY) \
	DO(SAS_UWAI_WAR_PLAN_SEVERE_NEGATIVE_UTILITY, SEVERE_NEGATIVE_UTILITY) \
	DO(SAS_UWAI_WAR_PLAN_TARGET_SWITCH, TARGET_SWITCH) \
	DO(SAS_UWAI_WAR_PLAN_ATTACKED_RECENT_MATURED, ATTACKED_RECENT_MATURED) \
	DO(SAS_UWAI_WAR_PLAN_ACTIVE_TYPE_SWITCH, ACTIVE_TYPE_SWITCH) \
	DO(SAS_UWAI_WAR_PLAN_DIRECT_UTILITY_THRESHOLD, DIRECT_UTILITY_THRESHOLD)
enum SASGameRecordUWAIWarPlanDecisionReason
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_UWAI_WAR_PLAN_DECISION_REASON_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
// <!-- custom: Record only realized foreground-UWAI lifecycle decisions immediately before their authoritative plan/declaration mutation.
// Comparison/decision fields reuse values already computed by UWAI; callers pre-gate level 2+ and never rerun war evaluation or RNG for logging. (ChatGPT-5.6-Sol) -->
void logSASGameRecordUWAIWarPlanDecision(TeamTypes eAgent, TeamTypes eTarget, SASGameRecordUWAIWarPlanDecisionReason eReason, WarPlanTypes eOldWarPlan, WarPlanTypes eNewWarPlan, int iUtility, int iStateCounter, int iPrepTurnsRemaining, TeamTypes eComparisonTarget = NO_TEAM, int iComparisonUtility = -1, int iDecisionValue = -1, int iDecisionThreshold = -1, int iVictoryDenialBoost = 0);
class CvPlot;
class CvUnit;
class CvUnitAI;
// <!-- custom: Stack-only before/after evidence for ordinary human-controlled movement and AI pre-capital movement; callers gate SGR level 3 and action tracing before capture, movement-charge sampling and output.
// No construction work or saved unit state is needed when disabled. See KI#144.6. (GPT-6.1-Sol) -->
struct SASGameRecordUnitMoveSnapshot
{
	int iFromX, iFromY, iMovesBefore, iMovesAfterCharge, iRevealedBefore;
	bool bGoodyBefore, bHuman, bHumanDisabled, bAutomated, bFirstCityFounded;
	int iAutoplayRemaining;
};
void captureSASGameRecordUnitMove(CvUnit const& kUnit, CvPlot const& kDestination, SASGameRecordUnitMoveSnapshot& kSnapshot);
void logSASGameRecordUnitMove(CvUnit const& kUnit, CvPlot const& kDestination, SASGameRecordUnitMoveSnapshot const& kSnapshot, bool bJump);
struct IDInfo; // <!-- custom: Post-move evacuation verification reuses the caller's existing unit identities; a forward declaration suffices for the vector reference. (GPT-6.1-Sol) -->
// <!-- custom: Closed recorder-only outcomes for ordinary AI Great Person action selection.
// These describe AI_greatPersonMove's realized action/continuation/fallback rather than a gameplay-wide enum, so keep them with SASGameRecord.
// Great Generals use the separate AI_generalMove path and are intentionally outside this schema. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_GREAT_PERSON_ACTION_ROWS(DO) \
	DO(SAS_AI_GREAT_PERSON_DISCOVER_TECH, DISCOVER_TECH) \
	DO(SAS_AI_GREAT_PERSON_TRADE_MISSION, TRADE_MISSION) \
	DO(SAS_AI_GREAT_PERSON_MOVE_TO_TRADE_MISSION, MOVE_TO_TRADE_MISSION) \
	DO(SAS_AI_GREAT_PERSON_GREAT_WORK, GREAT_WORK) \
	DO(SAS_AI_GREAT_PERSON_MOVE_TO_GREAT_WORK, MOVE_TO_GREAT_WORK) \
	DO(SAS_AI_GREAT_PERSON_GOLDEN_AGE, GOLDEN_AGE) \
	DO(SAS_AI_GREAT_PERSON_JOIN_CITY, JOIN_CITY) \
	DO(SAS_AI_GREAT_PERSON_MOVE_TO_JOIN_CITY, MOVE_TO_JOIN_CITY) \
	DO(SAS_AI_GREAT_PERSON_CONSTRUCT_BUILDING, CONSTRUCT_BUILDING) \
	DO(SAS_AI_GREAT_PERSON_MOVE_TO_CONSTRUCT_BUILDING, MOVE_TO_CONSTRUCT_BUILDING) \
	DO(SAS_AI_GREAT_PERSON_HURRY_BUILDING, HURRY_BUILDING) \
	DO(SAS_AI_GREAT_PERSON_MOVE_TO_HURRY_BUILDING, MOVE_TO_HURRY_BUILDING) \
	DO(SAS_AI_GREAT_PERSON_DANGER_DISCOVER_TECH, DANGER_DISCOVER_TECH) \
	DO(SAS_AI_GREAT_PERSON_RECON_SPY, RECON_SPY) \
	DO(SAS_AI_GREAT_PERSON_RETREAT, RETREAT) \
	DO(SAS_AI_GREAT_PERSON_STRANDED, STRANDED) \
	DO(SAS_AI_GREAT_PERSON_SAFETY, SAFETY) \
	DO(SAS_AI_GREAT_PERSON_SKIP, SKIP)
enum SASGameRecordAIGreatPersonAction
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_GREAT_PERSON_ACTION_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
// <!-- custom: Recorder-only output from the existing Great-Merchant trade-target scan.
// AI_tradeMissionValue fills the final city, raw mission gold, full path length and this-turn waypoint only when level-2 provenance requests it; no second city scan, valuation or pathfinding is permitted for logging. (ChatGPT-5.6-Sol) -->
struct SASGreatMerchantTradeChoiceContext
{
	CvCity const* pTargetCity;
	CvPlot const* pWaypointPlot;
	int iGold;
	int iPathTurns;
	int iGoldWeight;
	int iResearchMultiplier;
	int iGoldMultiplier;
	int iFlexPercent;
	int iContinuationPercent;
	int iStrategyRandPercent;
	void reset()
	{
		pTargetCity = NULL;
		pWaypointPlot = NULL;
		iGold = 0;
		iPathTurns = -1;
		iGoldWeight = -1;
		iResearchMultiplier = -1;
		iGoldMultiplier = -1;
		iFlexPercent = -1;
		iContinuationPercent = -1;
		iStrategyRandPercent = -1;
	}
};
// <!-- custom: Record one realized ordinary Great Person decision/continuation from AI_greatPersonMove.
// Scores, slow-action details and movement state are values gameplay already computed; callers pre-gate at GameRecord level 2+ and never repeat valuation, candidate search, pathfinding or RNG for logging.
// Great-Merchant fields preserve the winning raw city/path result behind the already-recorded transformed Trade score. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIGreatPersonDecision(CvUnitAI const& kUnit, CvPlot const* pDecisionPlot, SASGameRecordAIGreatPersonAction eAction, int iChoiceRank, int iSelectedValue, int iScoreThreshold, int iSlowValue, int iSlowBaseValue, int iSlowPathTurns, MissionAITypes eSlowMissionAI, CvCity const* pSlowCity, SpecialistTypes eSpecialist, BuildingTypes eBuilding, int iDiscoverValue, TechTypes eDiscoverTech, int iGoldenAgeValue, int iTradeValue, int iCultureValue, SASGreatMerchantTradeChoiceContext const* pTradeChoice, CvPlot const* pTargetPlot, MissionAITypes ePreviousMissionAI, CvPlot const* pPreviousMissionPlot);
// <!-- custom: Revision 178 adds a compact structured bridge from doomed-city state transition through per-unit evacuation selection, retreat result and actual retreat-group departure.
// Revision 180 pilots explicit causal linkage on those same rows: decisionId reuses the decision row's recorder-local seq, parentDecisionId points to the observed city decision when available, and consequence rows reuse the originating unit decision ID only when recorder-local code-path state still matches.
// Callers pre-gate at level 2 and pass only values already computed by the AI path; these helpers must not rescan enemy strength, rerun pathfinding or perform synchronized RNG. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIEvacuationCityDecision(CvCityAI const& kCity, CitySafetyTypes ePreviousSafety, int iAttackers, int iDefenders, int iAttackStrength, int iDefenseStrength, int iAttackDefensePercent, int iBaseThresholdPercent, int iAdjustedThresholdPercent, int iCityValuePercent);
void logSASGameRecordAIEvacuationUnitDecision(CvUnitAI const& kUnit, CvCityAI const& kCity, char const* szMode, int iEvacuationProbabilityPercent, bool bSelected);
void logSASGameRecordAIEvacuationRetreatResult(SASRetreatResult eResult, CvUnitAI const& kUnit, CvCity const* pSourceCity, CvCity const* pTargetCity, CvPlot const* pEndTurnPlot, int iPathTurns, int iCurrentDanger);
// <!-- custom: Capture only stable source identities before movement; callbacks can regroup/delete units or cities.
// Filled only inside the caller's enabled evacuation gate; the recorder re-resolves existing unit IDs after movement rather than retaining live pointers. (GPT-6.1-Sol) -->
struct SASGameRecordEvacuationDepartureContext
{
	PlayerTypes eOwner;
	int iCityId, iSourceX, iSourceY, iGroupId, iGroupUnitsBefore;
	// <!-- custom: Compare only; movement callbacks may delete the queue node. (GPT-6.1-Sol) -->
	void const* pMissionIdentity;
};
// <!-- custom: A forward declaration suffices for the recorder's non-owning mission-identity pointer; queue ownership stays with CvSelectionGroup. (GPT-6.1-Sol) -->
struct MissionData;
// <!-- custom: Recorder-only queue lifecycle hooks bind the actual inserted retreat mission, invalidate cleared/deleted missions and discard refused assignments.
// Callers pre-gate level 2; these hooks never change the mission queue or reevaluate the AI. (GPT-6.1-Sol) -->
void noteSASGameRecordEvacuationMissionInserted(CvSelectionGroup const& kGroup, MissionData const* pMission);
void invalidateSASGameRecordEvacuationMission(PlayerTypes eOwner, int iGroupId, void const* pMission = NULL);
void finishSASGameRecordEvacuationMissionAssignment(PlayerTypes eOwner, int iGroupId);
void logSASGameRecordAIEvacuationDeparture(SASGameRecordEvacuationDepartureContext const& kContext, CvPlot const& kStepPlot, std::vector<IDInfo> const& aOriginalUnits);

// <!-- custom: Revision 183 records only a Worker's accepted final productive task, not candidate scoring or a persistent decision graph.
// The caller supplies already-selected target/build context before queue pushes; the queue hook counts actual native mission insertions before synchronous execution can remove them; realized completions remain the existing aggregate Worker-build result evidence.
// Callers must pre-gate at SGR level 2 so disabled recording performs no diagnostic setup.
// Fixed source/purpose strings come only from SAS-owned AI branches; pRelatedCity optionally identifies the second route endpoint/original city assignment.
// The push hook counts actual attempts before refusal and the insertion hook counts accepted queue entries; no caller-maintained expected totals are needed.
// Matching counts do not prove payload equality or eventual completion. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void beginSASGameRecordAIWorkerTask(CvUnitAI const& kUnit, char const* szSource, char const* szPurpose, CvPlot const& kTarget, CvCity const* pServingCity, BuildTypes eSelectedBuild, BuildTypes eSelectedFollowupBuild, CvCity const* pRelatedCity = NULL);
void noteSASGameRecordAIWorkerMissionAttempted(CvSelectionGroup const& kGroup);
void noteSASGameRecordAIWorkerMissionInserted(CvSelectionGroup const& kGroup, MissionData const* pMission);
void finishSASGameRecordAIWorkerTask(PlayerTypes eOwner, int iGroupId);
// <!-- custom: Added in SGR224: the task row named the job a Worker took but not how it scored, so a close call could not be told from a clear one.
// iCompared is -1 where a source does not count its options; bHasOther is false where it keeps no runner-up, as AI_improveLocalPlot and AI_improveBonus skip a plot before its path once it cannot beat the best. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
struct SASGameRecordWorkerChoice
{
	SASGameRecordWorkerChoice() : bValid(false), iValue(0), bHasOther(false), iOtherValue(0), eOtherBuild(NO_BUILD), iOtherX(-1), iOtherY(-1), iCompared(-1) {}
	bool bValid;
	int iValue;
	bool bHasOther;
	int iOtherValue;
	BuildTypes eOtherBuild;
	int iOtherX, iOtherY, iCompared;
};
// <!-- custom: Added in SGR224; called right after beginSASGameRecordAIWorkerTask, pre-gated at level 2, with values the selection already computed.
// scoreKind names the scale, as each source scores its own way. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
void noteSASGameRecordAIWorkerTaskChoice(PlayerTypes eOwner, int iGroupId, char const* szScoreKind, SASGameRecordWorkerChoice const& kChoice);
// <!-- custom: Added in SGR224: what an AI attack stack did instead of attacking its target city, one value per holding branch of CvUnitAI::AI_attackCityMove; compared when a hold repeats, so an enum. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
enum SASGameRecordAttackCityHold
{
	SGR_ATTACK_HOLD_BOMBARD,
	SGR_ATTACK_HOLD_RETREAT,
	SGR_ATTACK_HOLD_PILLAGE,
	SGR_ATTACK_HOLD_CHOKE,
	SGR_ATTACK_HOLD_HEAL,
	SGR_ATTACK_HOLD_WAIT_JOINERS,
	SGR_ATTACK_HOLD_WAIT_UPGRADE,
	SGR_ATTACK_HOLD_FINAL_SKIP,
	SGR_ATTACK_HOLD_SPACE_CAPITAL_WAIT,
};
// <!-- custom: Added in SGR224: the stack as AI_attackCityMove found it, taken before it acts, as bombarding or healing can split a unit off or move the head into a city (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
struct SASGameRecordAttackStack
{
	SASGameRecordAttackStack() : eOwner(NO_PLAYER), iHeadId(-1), iGroupId(-1), iUnits(0), iX(-1), iY(-1) {}
	PlayerTypes eOwner;
	int iHeadId, iGroupId, iUnits, iX, iY;
};
// <!-- custom: Added in SGR224: writes the first turn of each hold, so a stack holding the same way at the same place for ten turns gives one row; a new hold, target, position, stack size, bombardTurns or targetTooStrong, or a turn without a hold, starts a new one (Codex's review); iTargetTooStrong is -1 where the city was not assessed.
// Callers pre-gate at level 2. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
void logSASGameRecordAIAttackCityHold(SASGameRecordAttackStack const& kStack, CvCity const& kTarget, SASGameRecordAttackCityHold eHold, int iCompareNow, int iComparePostBombard, int iAttackRatio, int iBombardTurns, int iTargetTooStrong, int iStepDist);

// <!-- custom: Revision 184 observes the real AI-upgrade chooser without rerunning synchronized RNG or candidate eligibility.
// CvPlayerAI supplies the already-known budget/pass policy before the call; AI_upgrade fills only values/counters encountered in its existing loop.
// Common no-selection outcomes are interval-sampled in the formatter, while successful upgrades and remaining-price blocks are event rows. (ChatGPT-5.6-Sol) -->
// <!-- custom: Revision 190 moves player/pass-level upgrade state into one GAME_RECORD_AI_UPGRADE_PASS row per player and pass, so the per-unit formatter counts every outcome here, including interval-sampled refusals.
// Revision 189 repeated that state, plus always-empty selection fields, on every refusal row: 25.2 of a 125.7 MB level-3 record, 95% of it refusals.
// The same per-field check left AI_BUILDING_CHOICE, AI_COMMERCE_DECISION and AI_WORKER_TASK as they are: they have only 1.3 to 2.1 rows per player and turn, each a real decision, and their mostly empty fields mean "none" for that row. (Claude code Opus 5.5) -->
// <!-- custom: One X-macro catalog generates both the result enum and its row names, as SAS_BUILDING_FOCUS_ROWS does, so the two lists cannot drift apart. (Claude code Opus 5.5) -->
#define SAS_SGR_UPGRADE_RESULT_ROWS(DO) \
	DO(NOT_READY) \
	DO(NO_BETTER_VALUE) \
	DO(ELIGIBILITY_BLOCKED) \
	DO(MAX_PRICE_BLOCKED) \
	DO(EXECUTION_REFUSED) \
	DO(UPGRADED)
enum SASGameRecordAIUpgradeResult
{
#define SAS_SGR_UPGRADE_RESULT_ENUM(NAME) SAS_SGR_UPGRADE_##NAME,
	SAS_SGR_UPGRADE_RESULT_ROWS(SAS_SGR_UPGRADE_RESULT_ENUM)
#undef SAS_SGR_UPGRADE_RESULT_ENUM
	NUM_SAS_SGR_UPGRADE_RESULTS
};
struct SASGameRecordAIUpgradePassTally
{
	// <!-- custom: Same capture-only initialization as SASGameRecordAIUpgradeContext below. (Claude code Opus 5.5) -->
	explicit SASGameRecordAIUpgradePassTally(bool bCapture) { if (bCapture) reset(); }
	void reset()
	{
		for (int i = 0; i < NUM_SAS_SGR_UPGRADE_RESULTS; i++)
			aiResults[i] = 0;
		iLoggedUnitRows = 0;
	}
	int aiResults[NUM_SAS_SGR_UPGRADE_RESULTS];
	int iLoggedUnitRows;
};
struct SASGameRecordAIUpgradeContext
{
	// <!-- custom: Match the commerce context constructor: initialize only for enabled capture, while keeping VC2003 aware of the initialization path. (GPT-6.1-Sol) -->
	explicit SASGameRecordAIUpgradeContext(bool bCapture) { if (bCapture) reset(); }
	void reset()
	{
		pPassTally = NULL;
		szPassName = "UNKNOWN";
		iStartingGold = iGoldBeforeAttempt = iUpgradeBudget = iSpentBefore = iMaxUpgradePrice = -1;
		bFocusWar = bFinancialTrouble = bNoDisband = bReady = false;
		iCurrentValue = -1;
		iImprovingEvaluations = iEligibleImprovingEvaluations = iMaxPriceBlockedEvaluations = 0;
		eSelectedUnit = eBestBlockedUnit = NO_UNIT;
		iSelectedValue = iSelectedPrice = iBestBlockedValue = iBestBlockedPrice = -1;
	}
	SASGameRecordAIUpgradePassTally* pPassTally; // <!-- custom: The owning pass's tally; the formatter counts this unit's outcome into it. (Claude code Opus 5.5) -->
	char const* szPassName;
	int iStartingGold, iGoldBeforeAttempt, iUpgradeBudget, iSpentBefore, iMaxUpgradePrice;
	bool bFocusWar, bFinancialTrouble, bNoDisband, bReady;
	int iCurrentValue, iImprovingEvaluations, iEligibleImprovingEvaluations, iMaxPriceBlockedEvaluations;
	UnitTypes eSelectedUnit;
	int iSelectedValue, iSelectedPrice;
	UnitTypes eBestBlockedUnit;
	int iBestBlockedValue, iBestBlockedPrice;
};
void logSASGameRecordAIUpgradeDecision(CvUnitAI const& kOldUnit, CvUnit const* pNewUnit, SASGameRecordAIUpgradeContext const& kContext);
// <!-- custom: One row per player and upgrade pass, written only when the pass logged at least one unit row; it carries the pass-constant budget/gold state and per-result counts over every evaluated unit. (Claude code Opus 5.5) -->
void logSASGameRecordAIUpgradePass(CvPlayerAI const& kPlayer, char const* szPassName, bool bFocusWar, bool bFinancialTrouble, int iStartingGold, int iUpgradeBudget, int iGoldBefore, SASGameRecordAIUpgradePassTally const& kTally);
// <!-- custom: Scrap reasoning is emitted only from deliberate AI disposal contexts or a reviewed candidate-screen veto; generic canScrap queries remain silent.
// iContext/iEligibility are SASUnitScrapContext/SASUnitScrapEligibility values owned by CvUnit.h; integer parameters keep this recorder header lightweight. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIScrapDecision(CvUnit const& kUnit, int iContext, int iEligibility, char const* szResult, bool bForced, bool bMandatoryGameRule, int iDecisionValue = -1, int iUnitCostPerMil = -1, int iMaxUnitCostPerMil = -1);
void logSASGameRecordAIScrapPreservationVeto(CvUnit const& kUnit, int iContext, int iEligibility, int iDecisionValue, int iUnitCostPerMil, int iMaxUnitCostPerMil);

// <!-- custom: Closed recorder-only policy stages for AI_generalMove.
// The stage names preserve the actual ordered fallback chain rather than inventing a cross-action score that Great-General AI does not compute. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_GREAT_GENERAL_STAGE_ROWS(DO) \
	DO(SAS_AI_GREAT_GENERAL_PREFERRED_INSTRUCTOR, PREFERRED_INSTRUCTOR) \
	DO(SAS_AI_GREAT_GENERAL_FIRST_ACADEMY, FIRST_ACADEMY) \
	DO(SAS_AI_GREAT_GENERAL_FIRST_INSTRUCTOR, FIRST_INSTRUCTOR) \
	DO(SAS_AI_GREAT_GENERAL_DANGER_LEAD, DANGER_LEAD) \
	DO(SAS_AI_GREAT_GENERAL_OFFENSE_LEAD_ATTACK_CITY, OFFENSE_LEAD_ATTACK_CITY) \
	DO(SAS_AI_GREAT_GENERAL_OFFENSE_LEAD_ATTACK, OFFENSE_LEAD_ATTACK) \
	DO(SAS_AI_GREAT_GENERAL_JOIN_LIMIT_2, JOIN_LIMIT_2) \
	DO(SAS_AI_GREAT_GENERAL_ACADEMY_LIMIT_2, ACADEMY_LIMIT_2) \
	DO(SAS_AI_GREAT_GENERAL_JOIN_LIMIT_4, JOIN_LIMIT_4) \
	DO(SAS_AI_GREAT_GENERAL_RANDOM_CONSTRUCT, RANDOM_CONSTRUCT) \
	DO(SAS_AI_GREAT_GENERAL_FINAL_JOIN, FINAL_JOIN) \
	DO(SAS_AI_GREAT_GENERAL_RETREAT, RETREAT) \
	DO(SAS_AI_GREAT_GENERAL_STRANDED, STRANDED) \
	DO(SAS_AI_GREAT_GENERAL_SAFETY, SAFETY) \
	DO(SAS_AI_GREAT_GENERAL_SKIP, SKIP)
enum SASGameRecordAIGreatGeneralStage
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_GREAT_GENERAL_STAGE_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
#define SAS_RECORD_AI_GREAT_GENERAL_ACTION_ROWS(DO) \
	DO(SAS_AI_GREAT_GENERAL_ACTION_JOIN, JOIN) \
	DO(SAS_AI_GREAT_GENERAL_ACTION_CONSTRUCT, CONSTRUCT) \
	DO(SAS_AI_GREAT_GENERAL_ACTION_LEAD, LEAD) \
	DO(SAS_AI_GREAT_GENERAL_ACTION_RETREAT, RETREAT) \
	DO(SAS_AI_GREAT_GENERAL_ACTION_STRANDED, STRANDED) \
	DO(SAS_AI_GREAT_GENERAL_ACTION_SAFETY, SAFETY) \
	DO(SAS_AI_GREAT_GENERAL_ACTION_SKIP, SKIP)
enum SASGameRecordAIGreatGeneralAction
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_GREAT_GENERAL_ACTION_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
// <!-- custom: Recorder-owned optional output context for AI_generalMove's existing Great-General helper passes.
// The object is initialized/prepared only at SASGameRecord level 2+; helpers fill only the candidate/value/path they already selected.
// Keeping the definition here rather than CvUnitAI.h makes ownership explicit while CvUnitAI exposes only an opaque optional pointer. (ChatGPT-5.6-Sol) -->
struct SASGreatGeneralChoiceContext
{
	void resetChoice()
	{
		bMove = false;
		iSelectedValue = -1;
		pWaypointPlot = NULL;
		pTargetPlot = NULL;
		pTargetCity = NULL;
		eSpecialist = NO_SPECIALIST;
		eBuilding = NO_BUILDING;
		pTargetUnit = NULL;
		iTargetStrengthScore = -1;
		iTargetHealing = -1;
		iLeadByHealing = -1;
	}
	void initialize(CvPlot const* pDecisionPlot_, int iPreferThroughEra_, bool bPreferInstructorFirst_, MissionAITypes ePreviousMissionAI_, CvPlot const* pPreviousMissionPlot_)
	{
		pDecisionPlot = pDecisionPlot_;
		iPreferThroughEra = iPreferThroughEra_;
		bPreferInstructorFirst = bPreferInstructorFirst_;
		ePreviousMissionAI = ePreviousMissionAI_;
		pPreviousMissionPlot = pPreviousMissionPlot_;
	}
	void prepare(SASGameRecordAIGreatGeneralAction eAction_, SASGameRecordAIGreatGeneralStage eStage_, int iPolicyLimit_, int iValueThreshold_, int iMinStrength_, int iMinHealing_, int iRandomConstructRoll_)
	{
		resetChoice();
		eAction = eAction_;
		eStage = eStage_;
		iPolicyLimit = iPolicyLimit_;
		iValueThreshold = iValueThreshold_;
		iMinStrength = iMinStrength_;
		iMinHealing = iMinHealing_;
		iRandomConstructRoll = iRandomConstructRoll_;
	}
	CvPlot const* pDecisionPlot;
	SASGameRecordAIGreatGeneralAction eAction;
	SASGameRecordAIGreatGeneralStage eStage;
	int iPolicyLimit;
	int iValueThreshold;
	int iMinStrength;
	int iMinHealing;
	int iPreferThroughEra;
	bool bPreferInstructorFirst;
	int iRandomConstructRoll;
	MissionAITypes ePreviousMissionAI;
	CvPlot const* pPreviousMissionPlot;
	bool bMove;
	int iSelectedValue;
	CvPlot const* pWaypointPlot;
	CvPlot const* pTargetPlot;
	CvCity const* pTargetCity;
	SpecialistTypes eSpecialist;
	BuildingTypes eBuilding;
	CvUnit const* pTargetUnit;
	int iTargetStrengthScore;
	int iTargetHealing;
	int iLeadByHealing;
};
// <!-- custom: Record one realized Great-General policy stage from AI_generalMove.
// Optional helper context is filled by the live AI_join/AI_construct/AI_lead pass only when level 2+ is enabled; no target search, valuation, pathfinding or RNG is repeated for recording. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIGreatGeneralDecision(CvUnitAI const& kUnit, SASGreatGeneralChoiceContext const& kChoice);
// <!-- custom: Recorder-owned optional output from the live espionage chooser.
// Plain scalars preserve already-computed winning/runner-up values only when the caller enables level 2+ recording; no mission is reevaluated for logging. (ChatGPT-5.6-Sol) -->
struct SASEspionageCandidateContext
{
	EspionageMissionTypes eMission;
	int iData;
	int iRawValue;
	int iRandomPercent;
	int iRandomizedValue;
	int iOverhead;
	int iCostPenalty;
	int iCost;
	int iFinalValue;
};
struct SASEspionageChoiceContext
{
	int iSpyValue;
	int iEstimatedBaseInterceptPercent;
	int iEscapeCost;
	int iEspionagePoints;
	int iEspionageRate;
	SASEspionageCandidateContext kBest;
	SASEspionageCandidateContext kRunnerUp;
	bool bBigEspionage;
	bool bEspionageEconomy;
};
// <!-- custom: Recorder-owned optional output from the live technology chooser.
// AI_bestTech fills these path/candidate values only for its real research/free-tech caller when SASGameRecord requests them; no technology valuation or chooser RNG is repeated for logging. (ChatGPT-5.6-Sol) -->
struct SASTechChoiceCandidate
{
	TechTypes eTech;
	TechTypes eAimTech;
	int iImmediateValue;
	int iPathValue;
};
struct SASTechChoiceContext
{
	explicit SASTechChoiceContext(bool bCollect = false) : eAimTech(NO_TECH), eRunnerUpTech(NO_TECH), eRunnerUpAimTech(NO_TECH), iBestImmediateValue(-1), iBestPathValue(-1), iRunnerUpImmediateValue(-1), iRunnerUpPathValue(-1), iSelectedPathIndex(-1), iImmediateCandidateCount(0), iEvaluatedTechCount(0), iPathCount(0), bCollectCandidates(bCollect) {}
	TechTypes eAimTech;
	TechTypes eRunnerUpTech;
	TechTypes eRunnerUpAimTech;
	int iBestImmediateValue;
	int iBestPathValue;
	int iRunnerUpImmediateValue;
	int iRunnerUpPathValue;
	int iSelectedPathIndex;
	int iImmediateCandidateCount;
	int iEvaluatedTechCount;
	int iPathCount;
	bool bCollectCandidates;
	std::vector<SASTechChoiceCandidate> aCandidates;
};
// <!-- custom: Exact level-3 plot-owner transitions use a small recorder-owned root/mechanism vocabulary instead of guessing causes from the final setter.
// `tx` identifies the outer causal operation; this separate cause scope identifies the immediate owner-change mechanism/source. Nested cause scopes therefore override temporarily and restore on exit (e.g. tx=VASSALAGE with cause=WAR_BORDER or CULTURE_UPDATE).
// Call sites gate before gathering logging-only state; disabled scopes perform only their cheap constructor branch. NONE reports UNKNOWN rather than borrowing the active transaction kind, keeping root operation (`tx`) and immediate mechanism (`cause`) semantically distinct. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
#define SAS_RECORD_PLOT_OWNER_CHANGE_CAUSE_ROWS(DO) \
	DO(SAS_PLOT_OWNER_CAUSE_CITY_FOUNDING, CITY_FOUNDING) \
	DO(SAS_PLOT_OWNER_CAUSE_CITY_ACQUISITION, CITY_ACQUISITION) \
	DO(SAS_PLOT_OWNER_CAUSE_CULTURE_UPDATE, CULTURE_UPDATE) \
	DO(SAS_PLOT_OWNER_CAUSE_WAR_BORDER, WAR_BORDER) \
	DO(SAS_PLOT_OWNER_CAUSE_PEACE_BORDER, PEACE_BORDER) \
	DO(SAS_PLOT_OWNER_CAUSE_WORLDBUILDER, WORLDBUILDER) \
	DO(SAS_PLOT_OWNER_CAUSE_PYTHON_EXTERNAL, PYTHON_EXTERNAL)
enum SASGameRecordPlotOwnerChangeCause
{
	SAS_PLOT_OWNER_CAUSE_NONE,
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_PLOT_OWNER_CHANGE_CAUSE_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
class SASGameRecordPlotOwnerChangeCauseScope
{
public:
	// <!-- custom: begin assigns m_ePreviousCause before setting m_bActive, so a disabled scope need only initialize its one active gate; do not add recorder-only member writes back to the common level-0 path. (ChatGPT-5.6-Sol) -->
	SASGameRecordPlotOwnerChangeCauseScope(SASGameRecordPlotOwnerChangeCause eCause, bool bEnabled) : m_bActive(false)
	{
		if (bEnabled) begin(eCause);
	}
	~SASGameRecordPlotOwnerChangeCauseScope()
	{
		if (m_bActive) end();
	}
private:
	void begin(SASGameRecordPlotOwnerChangeCause eCause);
	void end();
	bool m_bActive;
	SASGameRecordPlotOwnerChangeCause m_ePreviousCause;
};
// <!-- custom: Flush older delayed recorder output before CvPlot begins mutating ownership, then emit the exact transition at the authoritative owner assignment. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
void prepareSASGameRecordPlotOwnerChange();
void logSASGameRecordPlotOwnerChanged(CvPlot const& kPlot, PlayerTypes eOldOwner, PlayerTypes eNewOwner, int iOwnershipDurationBefore, bool bOwnershipScoreBefore);
// <!-- custom: Forward-declare the vote payload because SASGameRecord only passes it by pointer.
// This keeps the lightweight recorder header from needing CvStructs.h solely for diplomatic vote-source history hooks. (ChatGPT-5.6-Sol) -->
struct VoteSelectionSubData;
struct VoteSelectionData;
struct VoteTriggeredData;
// <!-- custom: Random-event lifecycle diagnostics pass the existing player-local trigger payload by const pointer/reference without exposing its save-layout definition through this lightweight recorder header. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
struct EventTriggeredData;
// <!-- custom: Random-event city-result logging snapshots only realized city state that can otherwise disappear between periodic rows.
// The caller captures before/after only at level 2+.
// The default object is only a caller-gated placeholder that is assigned a real captured state before any read, so intentionally leave it uninitialized rather than writing every field while logging is disabled. (ChatGPT-5.6-Sol) -->
struct SASGameRecordRandomEventCityState
{
	SASGameRecordRandomEventCityState() {}
	explicit SASGameRecordRandomEventCityState(CvCity const& kCity, EventTypes eEvent);
	int iPopulation;
	int iFood;
	int iFoodYield;
	int iProductionYield;
	int iCommerceYield;
	int iGoldRate;
	int iResearchRate;
	int iCultureRate;
	int iEspionageRate;
	int iOwnerCultureTimes100;
	int iOccupationTurns;
	int iCultureUpdateTurns;
	int iExtraHappiness;
	int iExtraHealth;
	int iHurryAngerTurns;
	int iHappinessTurns;
	int iAngryPopulation;
	int iHappyLevel;
	int iUnhappyLevel;
	int iGoodHealth;
	int iBadHealth;
	int iSpaceProductionModifier;
	int iFreeSpecialistInstances;
	BuildingTypes eBuilding;
	int iRealBuildingCount;
};
// <!-- custom: Unit-local EventInfo effects are rare but can heal/award XP, immobilize, rename, promote or disband the selected stored unit.
// Snapshot only the fields consumed by CvUnit::applyEvent so the result row remains compact and gameplay-owned semantics stay authoritative. (ChatGPT-5.6-Sol) -->
struct SASGameRecordRandomEventUnitState
{
	SASGameRecordRandomEventUnitState();
	explicit SASGameRecordRandomEventUnitState(CvUnit const& kUnit, EventTypes eEvent);
	int iExists;
	int iUnitId;
	UnitTypes eUnit;
	UnitAITypes eUnitAI;
	int iX;
	int iY;
	int iDamage;
	int iExperience;
	int iImmobileTurns;
	PromotionTypes ePromotion;
	int iHasPromotion;
};

// <!-- custom: Player-level EventInfo consequences can otherwise be visible only indirectly at a later snapshot.
// Keep this to durable native values not already covered by dedicated gold/tech/Golden-Age/war rows.
// The default object is only a caller-gated placeholder assigned a real captured state before any read, so its constructor intentionally does no level-0 recorder work. (ChatGPT-5.6-Sol) -->
struct SASGameRecordRandomEventPlayerState
{
	SASGameRecordRandomEventPlayerState() {}
	SASGameRecordRandomEventPlayerState(CvPlayer const& kPlayer, EventTypes eEvent, PlayerTypes eOtherPlayer);
	int iExtraHappiness;
	int iExtraHealth;
	int iBaseFreeUnits;
	int iSpaceProductionModifier;
	int iInflationRate;
	int iEspionagePointsAgainstOther;
	BonusTypes eBonusRevealed;
	int iForceRevealedBonus;
};
// <!-- custom: Session-local transaction IDs tie together structured rows emitted synchronously by one consequential gameplay operation after filtering/chunking has separated them from raw file order.
// A nested recorder scope deliberately joins the already-active outer transaction instead of creating parent/child IDs; this keeps one causal chain for operations such as city acquisition -> immediate AI/auto raze.
// The recorder owns ID allocation and row decoration.
// Callers only bracket the existing operation, pre-gated at the detail level that already records its consequences. (ChatGPT-5.6-Sol) -->
class SASGameRecordTransactionScope
{
public:
	SASGameRecordTransactionScope(char const* szKind, bool bEnabled) : m_bOwnsTransaction(false)
	{
		if (bEnabled) begin(szKind);
	}
	~SASGameRecordTransactionScope()
	{
		if (m_bOwnsTransaction) end();
	}
private:
	void begin(char const* szKind);
	void end();
	bool m_bOwnsTransaction;
};

// <!-- custom: Observe one AI_chooseProduction call as a scope so every early return is handled without teaching the AI decision tree about recorder schema.
// When level 2+ is pre-enabled by the caller, the destructor compares the final head order with the entry state and records only meaningful switches, clears, or resumptions of stored production.
// Earlier versions put the whole constructor/destructor in SASGameRecordLog.cpp.
// In ordinary Release builds that hides the disabled fast path across the translation-unit boundary.
// Final_Release /GL + /LTCG may recover such inlining, but keeping these tiny wrappers here makes the cheap path visible in every build while begin/end remain cold level-2+ work. (ChatGPT-5.6-Sol) -->
class SASGameRecordAIProductionChoiceScope
{
public:
	// <!-- custom: m_pCity remains the gate: disabled construction leaves it NULL, and the inline destructor keeps the old null check before calling end().
	// No recorder state besides the pointer is touched at level 0/1. (ChatGPT-5.6-Sol) -->
	SASGameRecordAIProductionChoiceScope(CvCity const& kCity, bool bEnabled) : m_pCity(NULL)
	{
		if (bEnabled) begin(kCity);
	}
	~SASGameRecordAIProductionChoiceScope()
	{
		if (m_pCity != NULL) end();
	}
private:
	void begin(CvCity const& kCity);
	void end();
	CvCity const* m_pCity;
	OrderTypes m_eOldOrder;
	int m_iOldData1;
	int m_iOldStored;
	int m_iOldNeeded;
	int m_iOldTurnsLeft;
	int m_iOldAccumulatedInactiveTurns;
};
// <!-- custom: Goody huts are rare but can have compound randomized effects (gold, map reveal, partial/full tech, free/promoted units, hostile units and AdvCiv follow-up outcomes).
// Collect only realized effects at the authoritative gameplay boundary, then let SASGameRecord own the stable row formatting.
// Callers must gate level 2+ before doing logging-only measurements.
// The result object itself is intentionally cheap to default-construct (scalar sentinels plus empty vectors); avoid pointer/optional lifetime machinery merely to skip this tiny setup when recording is disabled. (ChatGPT-5.6-Sol) -->
struct SASGameRecordGoodyResult
{
	SASGameRecordGoodyResult();
	bool bFollowupOutcome;
	bool bUpgradeRoll;
	bool bUpgradeApplied;
	bool bAdditionalOutcomeAttempted;
	int iGold;
	int iNewlyRevealedPlots;
	int iExperienceGained;
	int iDamageHealed;
	TechTypes eTech;
	int iTechRewardValue;
	int iTechProgressBefore;
	int iTechProgressAfter;
	int iTechCost;
	bool bTechCompleted;
	int iFreePromotionsGranted;
	std::vector<CvUnit const*> apFreeUnits;
	std::vector<CvUnit const*> apBarbarianUnits;
};
// <!-- custom: Diplomacy logging declarations below use CvDeal, TradeData and CLinkList only by reference/pointer.
// Forward declarations avoid pulling deal/trade-list implementation headers into every SASGameRecordLog.h includer. (ChatGPT-5.6-Sol) -->
class CvDeal;
struct TradeData;
template <class tVARTYPE> class CLinkList;
// <!-- custom: Capture a plot before a logical action so one combined record can describe terrain, feature, resource, improvement, route and permanent event-yield changes.
// Every default-constructed instance is a caller-gated placeholder that is assigned SASGameRecordPlotState(kPlot) before any read.
// Intentionally leave it uninitialized: initializing five enum fields plus the yield array would impose recorder-only writes at level 0, including inside nuke/global-warming plot loops.
// Never read a default instance unless the matching capture gate ran. (GPT-5.6-Sol + ChatGPT-5.6-Sol) -->
struct SASGameRecordPlotState
{
	SASGameRecordPlotState() {}
	explicit SASGameRecordPlotState(CvPlot const& kPlot);
	TerrainTypes eTerrain;
	FeatureTypes eFeature;
	BonusTypes eBonus;
	ImprovementTypes eImprovement;
	RouteTypes eRoute;
	int aiExtraYield[NUM_YIELD_TYPES];
};
void logSASGameRecordTurn(int iGameTurn);
// <!-- custom: Plot changes and permanent team map revelation are buffered into compact coordinate lists and flushed once per turn; detailed before/after rows are reserved for non-routine causes.
// The environment hook receives values already computed by CvGame::doGlobalWarming so it adds no map scan. (GPT-5.6-Sol) -->
void flushSASGameRecordTurnChanges(int iGameTurn);
void recordSASGameRecordPlotChange(CvPlot const& kPlot, SASGameRecordPlotState const& kOldState, char const* szCategory, char const* szCause, bool bDetailed);
// <!-- custom: Aggregate completed Worker Builds by player/turn so broad records preserve improvement churn and irrigation outcomes without copying per-candidate BBAI scoring or emitting one verbose row per Build; caller must pre-gate at GameRecord level 2+. (GPT-5.6-Sol) -->
void recordSASGameRecordWorkerBuild(CvPlot const& kPlot, SASGameRecordPlotState const& kOldState, PlayerTypes ePlayer, BuildTypes eBuild);
// <!-- custom: Directional river edits are rare and independent from ordinary plot-state actions, so record them separately instead of adding unused river fields to every detailed plot-change row.
// Callers gate this helper before computing logging-only arguments. (GPT-5.6-Sol) -->
void logSASGameRecordRiverEdgeChanged(CvPlot const& kPlot, bool bOldSouthBoundary, bool bOldEastBoundary);
void recordSASGameRecordPlotRevealed(CvPlot const& kPlot, TeamTypes eTeam);
// <!-- custom: Map-visible technologies reveal every plot through thousands of ordinary setRevealed calls.
// Bracket that bulk operation so the record writes one exact full-map row instead of redundant coordinate chunks. (GPT-5.6-Sol) -->
void beginSASGameRecordFullMapRevelation(TeamTypes eTeam, TechTypes eTech);
void endSASGameRecordFullMapRevelation(TeamTypes eTeam, TechTypes eTech);
void logSASGameRecordEnvironmentTurn(int iPollution, int iSustainabilityThreshold, int iLandDefense, int iIndexBefore, int iIndexBeforeRestoration, int iIndexEnd, int iWarmingChances, int iEventTally);
// <!-- custom: High-level research-plan mutations can tag a shared ResearchTargetChangeCause for the recorder; the later player-turn observer emits it only if an invested incomplete-tech redirection actually materializes. (ChatGPT-5.6-Sol) -->
void noteSASGameRecordResearchTargetChangeCause(PlayerTypes ePlayer, ResearchTargetChangeCause eCause);
// <!-- custom: Preserve the exact fresh-research/carried-overflow split only for level-2 ordinary research application; the recorder consumes it if that same call completes the technology. (ChatGPT-5.6-Sol) -->
void noteSASGameRecordResearchApplication(PlayerTypes ePlayer, TechTypes eTech, int iModifiedResearchRate, int iIncomingOverflowUnmodified, int iIncomingOverflowModified);
// <!-- custom: This mixed-level player-turn updater is called whenever SASGameRecord is enabled because Golden Age/anarchy counters support lower-detail rows.
// Only the research-target comparison self-gates at level 2+, so do not pre-gate the whole helper at level 2. (ChatGPT-5.6-Sol) -->
void updateSASGameRecordPlayerTurnState(PlayerTypes ePlayer);
// <!-- custom: Fog-spawn call sites pass the explicit Barbarian-unit source; ordinary city production continues through logSASGameRecordUnitCompleted. (GPT-5.6-Sol) -->
void logSASGameRecordBarbarianSpawn(CvUnit const* pUnit, char const* szCause);
// <!-- custom: Barbarian city creation already performs a full gameplay-required CitySiteEvaluator scan; pass its exact top chooser results to SASGameRecord instead of trying to reuse normal-civ AI city-site caches. (ChatGPT-5.6-Sol) -->
void logSASGameRecordBarbarianCitySiteChoice(bool bSkipCivAreas, int iProbModifierPercent, int iTargetCitiesMultiplier, int iDiscouragedRange, CvPlot const* const apPlots[], int const aiRawValues[], int const aiAreaValues[], int const aiFinalValues[], int const aiRandomPercents[], int iCandidateCount);
// <!-- custom: Level-2 goody rows preserve each realized hut outcome; level 3 keeps the existing exact Barbarian-spawn rows as complementary tactical detail. (ChatGPT-5.6-Sol) -->
void logSASGameRecordGoodyReceived(PlayerTypes ePlayer, CvPlot const* pPlot, CvUnit const* pTriggerUnit, GoodyTypes eGoody, SASGameRecordGoodyResult const& kResult);
void logSASGameRecordGoodyNoOutcome(PlayerTypes ePlayer, CvPlot const* pPlot, CvUnit const* pTriggerUnit, GoodyTypes eTaboo, int iAttempts);
// <!-- custom: Random-event delivery paths, apply dispositions, expiry reasons, affected scopes, and occurrence-clear scopes are separate small diagnostic vocabularies, each currently produced by one tightly coupled gameplay path and consumed only by SASGameRecord.
// Keep their fixed string literals instead of conflating them in one permissive catch-all enum or adding several one-consumer enums and conversion switches.
// Promote an individual vocabulary to a typed enum if another independent producer or subsystem begins reusing it. (GPT-5.6-Sol) -->
// <!-- custom: Civ4 EventInfo/random-event history is deliberately separate from generic GAME_RECORD_ACTION rows.
// Calls are level-2 pre-gated at authoritative gameplay boundaries so disabled/level-1 runs do not collect target validity or construct diagnostic strings. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
void logSASGameRecordRandomEventTriggered(CvPlayer const& kPlayer, EventTriggeredData const& kTriggeredData, char const* szDeliveryPath);
void logSASGameRecordRandomEventNoSelection(CvPlayer const& kPlayer, EventTriggeredData const& kTriggeredData, char const* szResolution);
void logSASGameRecordRandomEventApply(CvPlayer const& kPlayer, EventTypes eEvent, int iTriggeredId, EventTriggeredData const* pTriggeredData, bool bUpdateTrigger, char const* szDisposition, int iCanDoEvent, int iTriggerFiredBefore, int iEventOccurredBefore);
void logSASGameRecordRandomEventGoldResult(CvPlayer const& kPlayer, EventTypes eEvent, int iTriggeredId, int iRangeLow, int iRangeHigh, int iPlayerGoldDelta, PlayerTypes eOtherPlayer, bool bGoldToPlayer);
void logSASGameRecordRandomEventTechResult(CvPlayer const& kPlayer, EventTypes eEvent, int iTriggeredId, TechTypes eTech, int iTechPercent, int iResearchBefore, int iBeakersApplied, int iResearchAfter, int iTechCost, int iCompleted);
// <!-- custom: Preserve realized deterministic city consequences separately from EventInfo selection.
// This complements canonical war/plot/tech rows without dumping static XML magnitudes into RANDOM_EVENT_APPLY.
// Call only at level 2+ with caller-captured before/after state. (ChatGPT-5.6-Sol) -->
void logSASGameRecordRandomEventCityResult(PlayerTypes ePlayer, PlayerTypes eAffectedPlayer, int iTriggeredId, EventTypes eEvent, char const* szScope, CvCity const& kCity, SASGameRecordRandomEventCityState const& kBefore, SASGameRecordRandomEventCityState const& kAfter);
// <!-- custom: Building modifier EventInfos can create durable latent state even when current yields do not change (e.g. before the affected building exists).
// Record realized modifier operations separately rather than bloating every city-result row; call only at level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordRandomEventBuildingModifierResults(CvPlayer const& kPlayer, EventTypes eEvent, int iTriggeredId, char const* szScope, CvCity const* pCity);
// <!-- custom: Complete the EventInfo result layer with concrete stored-unit, player-wide and persistent free-promotion consequences; call only at level 2+ with state already captured around the authoritative gameplay operation. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
void logSASGameRecordRandomEventUnitResult(PlayerTypes ePlayer, int iTriggeredId, EventTypes eEvent, SASGameRecordRandomEventUnitState const& kBefore, SASGameRecordRandomEventUnitState const& kAfter);
void logSASGameRecordRandomEventPlayerResult(CvPlayer const& kPlayer, EventTypes eEvent, int iTriggeredId, PlayerTypes eOtherPlayer, SASGameRecordRandomEventPlayerState const& kBefore, SASGameRecordRandomEventPlayerState const& kAfter);
// <!-- custom: Was one function taking a "UNIT_COMBAT" or "UNIT_CLASS" string it compared to read the scope ID; two overloads on the game's own types since SGR225, so the scope cannot be misspelt (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
void logSASGameRecordRandomEventFreePromotionResult(CvPlayer const& kPlayer, EventTypes eEvent, int iTriggeredId, UnitCombatTypes eScope, PromotionTypes ePromotion, int iExistingUnitsNewlyPromoted, int iFreePromotionBefore, int iFreePromotionAfter);
void logSASGameRecordRandomEventFreePromotionResult(CvPlayer const& kPlayer, EventTypes eEvent, int iTriggeredId, UnitClassTypes eScope, PromotionTypes ePromotion, int iExistingUnitsNewlyPromoted, int iFreePromotionBefore, int iFreePromotionAfter);
void logSASGameRecordRandomEventFreeUnitsResult(PlayerTypes ePlayer, PlayerTypes eAffectedPlayer, EventTypes eEvent, int iTriggeredId, UnitClassTypes eUnitClass, UnitTypes eUnit, int iRequestedCount, int iCreatedCount, CvCity const* pSpawnCity);
void logSASGameRecordRandomEventOccurrenceCleared(CvPlayer const& kPlayer, EventTypes eSourceEvent, EventTypes eClearedEvent, int iTriggeredId, int iClearChance, char const* szScope, TeamTypes eScopeTeam, int iScopePlayerSlots, int iScopeEverAlivePlayers, int iClearedOccurrences);
void logSASGameRecordRandomEventExpired(CvPlayer const& kPlayer, EventTypes eEvent, EventTriggeredData const& kTriggeredData, char const* szReason);
void logSASGameRecordRandomEventPillageResult(char const* szScope, PlayerTypes ePlayer, PlayerTypes eAffectedPlayer, int iCityId, int iTriggeredId, EventTypes eEvent, int iMinPillage, int iMaxPillage, int iAttempts, int iDestroyed);
void logSASGameRecordRandomEventCountdownScheduled(CvPlayer const& kPlayer, EventTypes eSourceEvent, EventTypes eFollowupEvent, int iTriggeredId, int iRequestedDueTurn, int iPreviousDueTurn, int iScheduledDueTurn);
// <!-- custom: Keep factual unit-completion provenance explicit: ordinary production, true population conscription, and free colony bootstrap defenders share unit-init machinery but have different strategic/economic meaning. (ChatGPT-5.6-Sol) -->
enum SASGameRecordUnitCompletionSource
{
	SAS_UNIT_COMPLETION_PRODUCTION = 0,
	SAS_UNIT_COMPLETION_CONSCRIPT,
	SAS_UNIT_COMPLETION_COLONY_FREE_DEFENDER
};
void logSASGameRecordUnitCompleted(CvCity const* pCity, CvUnit const* pUnit, SASGameRecordUnitCompletionSource eSource, int iRawModifiedOverflow = 0, int iUnmodifiedOverflow = 0, int iKeptOverflow = 0, int iLostProduction = 0, int iUnusedOverflowCapacity = 0, int iOverflowGold = 0);
// <!-- custom: Research completion has its own accounting row because generic TECH_ACQUIRED also covers trades, free technologies, espionage and other sources where research overflow fields would be meaningless.
// Call only for actual TECH_ACQUISITION_RESEARCH threshold crossings at level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordResearchCompleted(TechTypes eTech, TeamTypes eTeam, PlayerTypes ePlayer, int iProgressBefore, int iProgressBeforeClamp, int iResearchModifier, int iUnmodifiedOverflow);
// <!-- custom: Added eCause so the existing TECH_ACQUIRED action can name its explicit source. (GPT-5.6-Sol + GPT-5.6 Thinking) -->
void logSASGameRecordTechAcquired(TechTypes eType, TeamTypes eTeam, PlayerTypes ePlayer, TechAcquisitionCause eCause);
// <!-- custom: Preserve the exact ordinary Settler target assignment that precedes travel/founding without replaying site selection.
// This compact level-2 event records already-computed shortlist/path scores only when the MISSIONAI_FOUND target is newly assigned or retargeted; repeated travel toward the same target emits nothing. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_SETTLER_SITE_DECISION_SOURCE_ROWS(DO) \
	DO(SAS_AI_SETTLER_SITE_DECISION_SHORTLIST, SHORTLIST_PATH_SCORE) \
	DO(SAS_AI_SETTLER_SITE_DECISION_CURRENT_PLOT_RECHECK, CURRENT_PLOT_RECHECK)
enum SASGameRecordAISettlerSiteDecisionSource
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_SETTLER_SITE_DECISION_SOURCE_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
// <!-- custom: Removed the previous-mission parameters after folding SAS_recordSettlerSiteDecisionIfChanged into this helper; it now reads prior mission state and suppresses unchanged destinations internally.
// Call before mission dispatch because founding can consume the Settler; this records the choice, not successful movement/founding. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void logSASGameRecordAISettlerSiteDecision(CvUnitAI const& kSettler, CvPlot const& kTargetPlot, bool bFoundNow, SASGameRecordAISettlerSiteDecisionSource eSource, int iDecisionRawFoundValue, int iDecisionSelectionFoundValue, int iPathTurns, int iPathAdjustedScore, bool bSafe);
// <!-- custom: MISSIONAI_EXPLORE bypasses the ordinary Settler-site assignment row, so preserve only realized scouting actions rather than BBAI's rejected-candidate dump.
// First-city rows retain the already-computed information/upside/delay terms that explain whether another scouting turn was worth postponing the capital; later promising-fog rows retain the selected-site versus scout-site evidence that caused the detour. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_SETTLER_SCOUT_END_REASON_ROWS(DO) \
	DO(SAS_AI_SETTLER_SCOUT_END_DEADLINE, DEADLINE) \
	DO(SAS_AI_SETTLER_SCOUT_END_LOW_UPSIDE, LOW_UPSIDE) \
	DO(SAS_AI_SETTLER_SCOUT_END_NO_SAFE_STEP, NO_SAFE_STEP) \
	DO(SAS_AI_SETTLER_SCOUT_END_IMPROVED_GOOD_ENOUGH, IMPROVED_GOOD_ENOUGH)
enum SASGameRecordAISettlerScoutEndReason
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_SETTLER_SCOUT_END_REASON_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void logSASGameRecordAIFirstCityCoreScoutStep(CvUnitAI const& kSettler, CvPlot const& kTargetPlot, CvPlot const* pEndTurnPlot, int iCurrentFoundValue, int iTargetFoundValue, int iCurrentBest6, int iCurrentBest10, int iTargetBest6, int iTargetBest10, int iCoreGrowthValue, int iAdjustedValue, int iPathTurns, int iElapsedTurns, int iMaxFirstCityTurns);
// <!-- custom: The caller pre-gates this selected-step record and supplies live overlap/delay operands; the recorder performs no new path search or scoring.
// settleNowFoundingTurns is delay from now, whereas candidateReturnPathTurns is the raw next-turn path count. See KI#144.5. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
// <!-- custom: Record an actually requested information-only probe separately from projected economic superiority; callers gate level 2 before passing the already computed decision values. See KI#144.6. (GPT-6.1-Sol) -->
void logSASGameRecordAIFirstCityInformationProbe(CvUnitAI const& kSettler, CvPlot const& kTarget, CvPlot const& kEndTurn, CvPlot const& kFallback, int iFallbackValue, int iInformationValue, int iCoreQualityPercent, int iCoreReferencePercent, int iAddedFoundingTurns, int iMaxInformationTurns, int iMaxFirstCityTurns, int iDirectionStrengthPercent, int iDirectionPercent, int iDirectionInformationValue);
void logSASGameRecordAIFirstCityScoutStep(CvUnitAI const& kSettler, CvPlot const& kEndTurnPlot, CvPlot const* pScoutOrigin, CvPlot const* pSettleNowPlot, int iSettleNowFoundValue, int iSettleNowBest6, int iSettleNowBest10, int iSettleNowCoreQualityPercent, bool bSettleNowGrowthCoreFallback, int iRawInformationValue, int iExplorerOverlapFogPlots, int iExplorerOverlapFogValue, int iInformationValue, int iDiscountedInformationValue, int iScoutOpportunityLinearPercent, int iScoutOpportunityPercent, int iEndTurnFoundValue, int iSettleNowFoundValueGain, int iScoutExpectedGain, int iScoutDelayBaseCost, int iScoutWindowProgressPercent, int iScoutTimePressurePercent, int iScoutTimePressureDelayCost, bool bApplyPathRelativeFoundingDelay, int iSettleNowFoundingTurns, int iCandidateReturnPathTurns, int iAddedSettleDelayTurns, int iScoutFoundingDelayCostPerTurn, int iScoutDelayCost, int iDirectionScore, int iElapsedTurns, int iMaxFirstCityTurns);
void logSASGameRecordAIFirstCityScoutEnd(CvUnitAI const& kSettler, SASGameRecordAISettlerScoutEndReason eReason, bool bFoundNow, CvPlot const* pTargetPlot, int iSettleNowFoundValue, int iAdjustedValue, int iSettleNowBest6, int iSettleNowBest10, int iSettleNowCoreQualityPercent, int iScoutOpportunityLinearPercent, int iScoutOpportunityPercent, int iBestScoutExpectedGain, int iScoutDelayBaseCost, int iScoutWindowProgressPercent, int iScoutTimePressurePercent, int iScoutDelayCost, int iPathTurns, int iElapsedTurns, int iMaxFirstCityTurns);
// <!-- custom: Pass the decision's actual known worked-plot averages; deriving total found-value/count here would misreport the corrected fog comparison. See KI#144.6 and KI#185. (GPT-6.1-Sol) -->
void logSASGameRecordAISettlerFogScoutStep(CvUnitAI const& kSettler, CvPlot const& kSelectedSite, CvPlot const& kScoutSite, CvPlot const& kEndTurnPlot, int iSelectedFoundValue, int iScoutFoundValue, int iSelectedRevealedBFC, int iSelectedUnrevealedBFC, int iScoutRevealedBFC, int iScoutUnrevealedBFC, int iSelectedPathTurns, int iScoutPathTurns, int iSelectedAverageX100, int iScoutAverageX100);
// <!-- custom: Diagnose only the rare naval case where a loaded ship competes with another eligible defender.
// The row is level-3-only and records the selected ship plus the best alternative under the same defender rules, including LFB odds/value/cargo protection context.
// Keep it observational: transported cargo is not a defender candidate and inherited K-Mod LFB already contains loaded-transport protection, so an external report alone is not evidence for changing combat selection. (ChatGPT-5.6-Sol) -->
void logSASGameRecordNavalTransportDefenderSelection(CvUnit const& kAttacker, CvUnit const& kSelectedDefender, CvPlot const& kPlot);
// <!-- custom: Recorder-owned numeric founding-time Food evidence; the evaluator fills this optional output from its internal plot data, and SASGameRecord formats it afterward.
// Keep this recorder-only container here alongside the other choice contexts; no strings or persistent state are attached to normal AI evaluations.
// Core sizes count worked non-home plots; the free city center contributes yields without consuming a slot.
// bAvailable distinguishes rejected/incomplete evaluations, while core availability distinguishes insufficient accepted plots from a genuine negative surplus; unsupported score -1 means no measurable Food-feasible comparison. See KI#144.4. (GPT-6.1-Sol) -->
struct SASGameRecordCitySiteFoodSupportResult
{
	enum { CORE_COUNT = 4 };
	bool bAvailable;
	int iKnownUsablePlots;
	int iUnrevealedPlots;
	int iAppliedFoodSupportPenalty;
	// <!-- custom: Report the actual first-capital capacity branch during the same player-known diagnostic rescore; unvisited/later-city checks remain explicitly unavailable. See KI#144.6. (GPT-6.1-Sol) -->
	bool bFirstCityCapacityChecked, bFirstCityPartialWaterAccepted;
	int iFirstCityFullCapacity, iFirstCityRequiredCapacity;
	bool abCoreAvailable[CORE_COUNT];
	int aiValueFoodSurplus[CORE_COUNT];
	int aiValueNaturalFoodSurplus[CORE_COUNT];
	int aiFoodRankedSurplus[CORE_COUNT];
	int aiUnsupportedProjectedScore[CORE_COUNT];
	SASGameRecordCitySiteFoodSupportResult() : bAvailable(false), iKnownUsablePlots(0), iUnrevealedPlots(0), iAppliedFoodSupportPenalty(0), bFirstCityCapacityChecked(false), bFirstCityPartialWaterAccepted(false), iFirstCityFullCapacity(0), iFirstCityRequiredCapacity(0)
	{
		for (int i = 0; i < CORE_COUNT; ++i)
		{
			abCoreAvailable[i] = false;
			aiValueFoodSurplus[i] = aiValueNaturalFoodSurplus[i] = aiFoodRankedSurplus[i] = 0;
			aiUnsupportedProjectedScore[i] = -1;
		}
	}
	// <!-- custom: Share the recorder's four observation horizons between collection and output; these counts are diagnostic choices, not XML food-consumption constants. (GPT-6.1-Sol) -->
	static int coreSize(int i)
	{
		FAssert(i >= 0 && i < CORE_COUNT);
		int const aiCoreSizes[CORE_COUNT] = {3, 6, 10, 14};
		return aiCoreSizes[i];
	}
};

// <!-- custom: Preserve the strategic shortlist plus one cold quality summary for the site that is actually founded, immediately before normal founding mutates the plot/city state.
// Level 2 compares the chosen BFC from player-known and diagnostic-omniscient perspectives; rejected-candidate reasons remain BBAI territory and periodic snapshots do no settlement rescoring. (ChatGPT-5.6-Sol) -->
// <!-- custom: Added player-known Food-support summaries and a fresh comparison of one cached alternative at this same pre-founding boundary; no gameplay choice is recomputed for use by the AI. See KI#144.4. (GPT-6.1-Sol) -->
void logSASGameRecordCityFoundingSite(CvPlayer const& kPlayer, CvPlot const& kPlot);
void logSASGameRecordCityBuilt(CvCity const* pCity);
// <!-- custom: City razing is rare but strategically consequential.
// Capture level-2 context immediately before destruction, then finalize after disband so exact land/population/victory deltas reflect what the raze actually changed.
// The recorder owns the context stack and formatting; callers only pre-gate and bracket the existing raze. (ChatGPT-5.6-Sol) -->
void beginSASGameRecordCityRaze(CvCity const* pCity, PlayerTypes ePlayer);
void endSASGameRecordCityRaze(PlayerTypes ePlayer);
void logSASGameRecordCityAcquired(PlayerTypes eOldOwner, PlayerTypes eNewOwner, CvCity const* pCity, bool bConquest, bool bTrade);
void logSASGameRecordWarStarted(TeamTypes eDeclarer, TeamTypes eTarget, WarPlanTypes eWarPlan, bool bPrimaryDoW, bool bNewDiplo, PlayerTypes eSponsor, bool bRandomEvent, WarDeclarationCause eCause);
// <!-- custom: Added the pre-reset war-success and peace-context parameters so synthetic war summaries retain the final result before Base AdvCiv's AI_postMakePeace clears it. (GPT-5.6-Sol) -->
void logSASGameRecordWarEnded(TeamTypes eTeam, TeamTypes eOtherTeam, int iTeamAWarSuccess, int iTeamBWarSuccess, bool bCapitulate, TeamTypes eBroker, bool bRandomEvent, bool bReparations);
// <!-- custom: Record the exact team-membership boundary before CvTeam::addTeam reassigns the absorbed players and erases their old membership.
// Call only at level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordTeamMerged(TeamTypes eSurvivingTeam, TeamTypes eAbsorbedTeam);
void logSASGameRecordTeamMet(TeamTypes eTeam, TeamTypes eOtherTeam, bool bNewDiplo, int iX1, int iY1, int iX2, int iY2, CvPlot const* pTeamContactPlot, CvPlot const* pOtherContactPlot);
void logSASGameRecordPlayerGoldTrade(PlayerTypes eFromPlayer, PlayerTypes eToPlayer, int iAmount);
// <!-- custom: Recorder-owned raw deal/event serializers keep SASGameRecord schema text out of CvDeal/CvPlayer while their authoritative gameplay call sites retain the existing level gates and already-live values.
// These helpers perform no chooser/validity work beyond formatting the passed deal/event state. (ChatGPT-5.6-Sol) -->
void logSASGameRecordDealAction(CvDeal const& kDeal, CLinkList<TradeData> const& kFirstList, CLinkList<TradeData> const& kSecondList, bool bCheckAllowed, bool bMakingPeace, bool bAIRequest, TeamTypes ePeaceTradeTarget, TeamTypes eWarTradeTarget);
void logSASGameRecordDealEndAction(CvDeal const& kDeal, bool bKillTeam, bool bUpdateAttitude, PlayerTypes eCancelPlayer);
void logSASGameRecordTradeItemAction(char const* szActionType, int iDealId, TradeData const& kItem, PlayerTypes eFromPlayer, PlayerTypes eToPlayer, bool bFlagA, bool bFlagB, PlayerTypes eCancelPlayer = NO_PLAYER);
bool isSASGameRecordLowValueDiploEvent(DiploEventTypes eDiploEvent);
void logSASGameRecordDiploEventAction(PlayerTypes ePlayer, DiploEventTypes eDiploEvent, PlayerTypes eOtherPlayer, int iData1, int iData2);
// <!-- custom: Capture only the compact relationship state needed to describe a resolved human diplomacy interaction before/after CvPlayer::handleDiploEvent; callers gate at SASGameRecord level 2+ before capture. (ChatGPT-5.6-Sol) -->
struct SASGameRecordDiploRelationState
{
	int iActorAttitude;
	int iOtherAttitude;
	int aiActorMemory[NUM_MEMORY_TYPES];
	int aiOtherMemory[NUM_MEMORY_TYPES];
	WarPlanTypes eActorWarPlan;
	WarPlanTypes eOtherWarPlan;
	bool bAtWar;
};
bool isSASGameRecordResolvedDiploInteraction(DiploEventTypes eDiploEvent);
void captureSASGameRecordDiploRelationState(PlayerTypes eActor, PlayerTypes eOther, SASGameRecordDiploRelationState& kState);
void logSASGameRecordResolvedDiploInteraction(PlayerTypes eActor, DiploEventTypes eDiploEvent, PlayerTypes eOther, int iData1, SASGameRecordDiploRelationState const& kBefore, SASGameRecordDiploRelationState const& kAfter);
// <!-- custom: EXE trade-table wrappers expose authoritative submitted human->AI offer/counterproposal boundaries; call only at level 2+ so exact trade-list serialization stays out of disabled/low-detail logging. (ChatGPT-5.6-Sol) -->
void logSASGameRecordDiploOfferEvaluated(PlayerTypes eProposer, PlayerTypes eResponder, CLinkList<TradeData> const& kProposerGives, CLinkList<TradeData> const& kResponderGives, int iChange, bool bAccepted, SASGameRecordDiploRelationState const& kBefore, SASGameRecordDiploRelationState const& kAfter);
void logSASGameRecordDiploCounterProposal(PlayerTypes eProposer, PlayerTypes eResponder, CLinkList<TradeData> const& kOriginalProposerGives, CLinkList<TradeData> const& kOriginalResponderGives, CLinkList<TradeData> const& kProposerAdds, CLinkList<TradeData> const& kResponderAdds, bool bProposed);
// <!-- custom: AI->human rejected ordinary offers are visible only at the Python diplomacy UI boundary; the CyGame bridge rebuilds these lists and calls this canonical recorder formatter. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIToHumanOfferRejected(PlayerTypes eProposer, PlayerTypes eResponder, CLinkList<TradeData> const& kProposerGives, CLinkList<TradeData> const& kResponderGives);
// <!-- custom: Preserve one realized proactive AI diplomacy intent only after the live branch has formed a real contact/deal package.
// `subject` is reserved for non-package requests such as religion/civic pressure, joint war or embargo; specialized peace/resource-trade provenance remains authoritative for those paths. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIDiploContactIntent(CvPlayerAI const& kPlayer, PlayerTypes eTarget, ContactTypes eContact, TradeData const* pSubject, CLinkList<TradeData> const* pAIGives, CLinkList<TradeData> const* pAIReceives);
// <!-- custom: AI help/tribute requests can originate in ordinary AI_doDiplo or UWAI's amendTensions pass; the generic revision-100 contact package cannot recover that caller or the live request chooser values.
// Keep the origin and helper-specific output contexts recorder-owned and optional so logging-off gameplay performs no extra chooser bookkeeping. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_HUMAN_REQUEST_ORIGIN_ROWS(DO) \
	DO(SAS_AI_HUMAN_REQUEST_AI_DO_DIPLO, AI_DO_DIPLO) \
	DO(SAS_AI_HUMAN_REQUEST_UWAI_AMEND_TENSIONS, UWAI_AMEND_TENSIONS)
enum SASGameRecordAIHumanRequestOrigin
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_HUMAN_REQUEST_ORIGIN_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
struct SASGameRecordAIHelpRequestContext
{
	SASGameRecordAIHumanRequestOrigin eOrigin;
	TechTypes eBestTech;
	int iTechValue;
	int iBestCityId;
	int iCityValue;
	int iCityChoiceRoll;
	bool bBestCityLiberation;
	TradeableItems eSelectedItemType;
	int iSelectedItemData;
};
struct SASGameRecordAITributeRequestContext
{
	SASGameRecordAIHumanRequestOrigin eOrigin;
	AIDemandTypes eDemand;
	int iMinValueX100;
	int iFinalDealValue;
	TechTypes eMostUsefulTech;
	TechTypes eSelectedTech;
	int iSelectedTechSortScore;
	int iSelectedTechTradeValue;
	int iMapTradeValue;
	bool bMapAdded;
};
void logSASGameRecordAIHelpRequest(CvPlayerAI const& kPlayer, PlayerTypes eHuman, SASGameRecordAIHelpRequestContext const& kContext);
void logSASGameRecordAITributeRequest(CvPlayerAI const& kPlayer, PlayerTypes eHuman, SASGameRecordAITributeRequestContext const& kContext);
// <!-- custom: CONTACT_GIVE_HELP can be produced by three different chooser algorithms that revision 100's final package cannot distinguish: relation-based resource aid, relation-based technology aid, and ordinary proactive technology aid.
// Keep the origin vocabulary recorder-local and pass only already-selected live chooser/gate values; callers pre-gate at level 2+ and never rerun trade valuation or synchronized RNG for recording. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_GIVE_HELP_ORIGIN_ROWS(DO) \
	DO(SAS_AI_GIVE_HELP_RELATION_RESOURCE, RELATION_RESOURCE) \
	DO(SAS_AI_GIVE_HELP_RELATION_TECH, RELATION_TECH) \
	DO(SAS_AI_GIVE_HELP_PROACTIVE_TECH, PROACTIVE_TECH)
enum SASGameRecordAIGiveHelpOrigin
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_GIVE_HELP_ORIGIN_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void logSASGameRecordAIGiveHelpDecision(CvPlayerAI const& kPlayer, PlayerTypes eTarget, SASGameRecordAIGiveHelpOrigin eOrigin, BonusTypes eSelectedBonus, TechTypes eSelectedTech, int iSelectionScore, int iTechScoreRatioX1000 = -1, int iGiftProbX1000 = -1, int iContactProbMultX1000 = -1);
// <!-- custom: CONTACT_TRADE_TECH can resolve through the ordinary randomized tech proposal (directly acceptable or balanced by AI_counterPropose) or AdvC's separate research-progress tech-for-gold purchase.
// Revision 100 preserves the final package but cannot distinguish those live algorithms or recover their selected chooser values; callers log only realized contacts/deals and never repeat trade valuation or synchronized RNG. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_TECH_TRADE_ORIGIN_ROWS(DO) \
	DO(SAS_AI_TECH_TRADE_RANDOM_DIRECT, RANDOM_TECH_DIRECT) \
	DO(SAS_AI_TECH_TRADE_RANDOM_COUNTERPROPOSE, RANDOM_TECH_COUNTERPROPOSE) \
	DO(SAS_AI_TECH_TRADE_PROGRESS_GOLD, PROGRESS_TECH_GOLD)
enum SASGameRecordAITechTradeOrigin
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_TECH_TRADE_ORIGIN_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void logSASGameRecordAITechTradeDecision(CvPlayerAI const& kPlayer, PlayerTypes eTarget, SASGameRecordAITechTradeOrigin eOrigin, int iContactProbMultX1000, int iBestKnownTechScorePercent, TechTypes eRandomReceiveTech, int iRandomReceiveScore, bool bRandomReceiveLocusSuppressed, TechTypes eProgressTech, int iProgressResearchPoints, bool bProgressLocusSuppressed, TechTypes eGiveTech, int iOurReceiveTechValue, int iTargetReceiveTechValue, int iGiveMatchDeltaValue, int iProgressReceiveTechValue, int iProgressMaxGold);
// <!-- custom: DIPLO_DEAL_ENDED preserves the final deal payload but not why AI_doDeals chose to end it; AI_checkCancel also discards its denial/resource trigger after returning.
// Keep only realized cancellation causes and already-live trigger/overdraft context.
// Callers gate each row after the existing decision succeeds, so no offer valuation, denial query or synchronized RNG is repeated solely for recording. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_DEAL_CANCELLATION_REASON_ROWS(DO) \
	DO(SAS_AI_DEAL_CANCEL_OFFER_REJECTED_RENEGOTIATE, OFFER_REJECTED_RENEGOTIATE) \
	DO(SAS_AI_DEAL_CANCEL_DUAL_DENIAL, DUAL_DENIAL) \
	DO(SAS_AI_DEAL_CANCEL_AI_RESOURCE_DENIAL, AI_RESOURCE_DENIAL) \
	DO(SAS_AI_DEAL_CANCEL_OTHER_RESOURCE_JOKING, OTHER_RESOURCE_JOKING) \
	DO(SAS_AI_DEAL_CANCEL_GPT_LIMIT, GPT_LIMIT)
enum SASGameRecordAIDealCancellationReason
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_DEAL_CANCELLATION_REASON_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void logSASGameRecordAIDealCancellationDecision(CvPlayerAI const& kPlayer, PlayerTypes eOther, CvDeal const& kDeal, SASGameRecordAIDealCancellationReason eReason, TradeData const* pTriggerItem = NULL, bool bTriggerFromAI = true, DenialTypes eDenial = NO_DENIAL, int iGptOverdraftBefore = -1, int iDealGpt = -1, int iGptOverdraftAfter = -1);
// <!-- custom: CvDeal::verify automatically tears down deals whose live validity has failed, but DIPLO_DEAL_ENDED cannot distinguish resource-supply/network/obsolescence failures, broke-GPT enforcement or normal peace-treaty expiry.
// Preserve only the first live failure already encountered by verify; the deal-end action remains authoritative for the payload and no validity query is repeated solely for recording. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_DEAL_INVALIDATION_REASON_ROWS(DO) \
	DO(SAS_DEAL_INVALID_RESOURCE_SUPPLY_DEFICIT, RESOURCE_SUPPLY_DEFICIT) \
	DO(SAS_DEAL_INVALID_TRADE_NETWORK_LOST, TRADE_NETWORK_LOST) \
	DO(SAS_DEAL_INVALID_GIVER_BONUS_OBSOLETE, GIVER_BONUS_OBSOLETE) \
	DO(SAS_DEAL_INVALID_RECIPIENT_BONUS_OBSOLETE, RECIPIENT_BONUS_OBSOLETE) \
	DO(SAS_DEAL_INVALID_GPT_INSOLVENT, GPT_INSOLVENT) \
	DO(SAS_DEAL_INVALID_PEACE_TREATY_EXPIRED, PEACE_TREATY_EXPIRED)
enum SASGameRecordDealInvalidationReason
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_DEAL_INVALIDATION_REASON_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
struct SASGameRecordDealInvalidationContext
{
	SASGameRecordDealInvalidationReason eReason;
	PlayerTypes eGiver;
	PlayerTypes eRecipient;
	TradeData const* pTriggerItem;
	int iTradeableBonusCount;
	int iGoldPercent;
	int iGold;
	int iGoldRate;
};
// <!-- custom: Capture only a realized first-failure boundary from CvDeal::verify; callers invoke this only with the level-2 context active, and the helper performs no gameplay query itself. (ChatGPT-5.6-Sol) -->
void setSASGameRecordDealInvalidationContext(SASGameRecordDealInvalidationContext* pContext, SASGameRecordDealInvalidationReason eReason, PlayerTypes eGiver, PlayerTypes eRecipient, TradeData const* pTriggerItem, int iTradeableBonusCount = -1, int iGoldPercent = -1, int iGold = -1, int iGoldRate = -1);
void logSASGameRecordDealInvalidation(CvDeal const& kDeal, SASGameRecordDealInvalidationContext const& kContext);
// <!-- custom: AI_proposeJointWar uses war-duration-adjusted contact cadence plus randomized target selection that the generic CONTACT_JOIN_WAR subject cannot reconstruct.
// Preserve only the two irrecoverable live chooser values; the recorder derives selected-target counters/static context after the successful gates and before diplomacy begins. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIJointWarRequest(CvPlayerAI const& kPlayer, PlayerTypes eHuman, TeamTypes eTarget, int iTargetScore, int iMeanAtWarTurnsX1000);
// <!-- custom: A realized embargo can originate from the ordinary STOP_TRADING contact path or from two distinct AI_proposeJointWar redirects; revision 100 preserves the final embargo subject but cannot reconstruct that origin.
// Keep the tiny origin vocabulary recorder-local and pair it with the already-selected joint-war target/denial context only when such a redirect actually succeeds. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_EMBARGO_REQUEST_ORIGIN_ROWS(DO) \
	DO(SAS_AI_EMBARGO_DIRECT_CONTACT, DIRECT_CONTACT) \
	DO(SAS_AI_EMBARGO_JOINT_WAR_ATTITUDE_REDIRECT, JOINT_WAR_ATTITUDE_REDIRECT) \
	DO(SAS_AI_EMBARGO_JOINT_WAR_UWAI_REDIRECT, JOINT_WAR_UWAI_REDIRECT)
enum SASGameRecordAIEmbargoRequestOrigin
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_EMBARGO_REQUEST_ORIGIN_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void logSASGameRecordAIEmbargoRequest(CvPlayerAI const& kPlayer, PlayerTypes eHuman, SASGameRecordAIEmbargoRequestOrigin eOrigin, TeamTypes eJointWarTarget, int iJointWarTargetScore, DenialTypes eJointWarDenial);
// <!-- custom: AI-originated vassalage can come from ordinary voluntary diplomacy, UWAI seeking a third-party protector, or legacy/UWAI capitulation to the current enemy.
// The eventual TRADE_VASSAL/TRADE_SURRENDER action cannot reconstruct that decision origin; preserve only realized origin/cadence/package context while detailed UWAI capitulation/protector reasoning remains in BBAI. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_VASSALAGE_ORIGIN_ROWS(DO) \
	DO(SAS_AI_VASSALAGE_VOLUNTARY_CONTACT, VOLUNTARY_CONTACT) \
	DO(SAS_AI_VASSALAGE_UWAI_FIND_MASTER, UWAI_FIND_MASTER) \
	DO(SAS_AI_VASSALAGE_LEGACY_CAPITULATION, LEGACY_CAPITULATION) \
	DO(SAS_AI_VASSALAGE_UWAI_CAPITULATION, UWAI_CAPITULATION)
enum SASGameRecordAIVassalageOrigin
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_VASSALAGE_ORIGIN_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void logSASGameRecordAIVassalageDecision(CvPlayerAI const& kPlayer, PlayerTypes eTarget, SASGameRecordAIVassalageOrigin eOrigin, TeamTypes eEnemyTeam, int iContactProbMultX1000, int iTargetRank, int iAliveCivs, int iCounterProposal, CLinkList<TradeData> const& kAIGives, CLinkList<TradeData> const& kAIReceives);
// <!-- custom: AI_doSplit commits one high-level colony decision whose pre-transfer aggregate area value is lost once splitEmpire moves the cities.
// Ordinary splitting requires positive value; the only live forced caller is UWAI's last pre-capitulation colony-liberation attempt.
// Keep deeper AI_splitEmpireValue scoring out of SASGameRecord. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIColonySplitDecision(CvPlayerAI const& kPlayer, CvArea const& kArea, int iAreaValue, bool bForce);
// <!-- custom: AI_launch commits a rare high-level spaceship timing choice after its native rival-countdown scan.
// Preserve the realized full-success vs urgent-rival reason and nearest rival deadline before launch mutates team victory state; callers pre-gate at GameRecord level 2 and do not repeat the rival scan. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAISpaceshipLaunchDecision(CvPlayerAI const& kPlayer, VictoryTypes eVictory, int iLaunchSuccessPercent, TeamTypes eNearestRivalTeam, int iNearestRivalCountdown, bool bUrgentRival);
// <!-- custom: A realized proactive map swap is symmetric in the final package but not in the live decision: preserve both pre-exchange map values and the minimum target-value gate without recomputing AI_mapTradeVal after maps change.
// Callers pre-gate this realized-only bridge at GameRecord level 2 so disabled logging never enters the serializer; retain only the cheap NO_PLAYER safety before dereferencing the live diplomacy target. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIMapTradeDecision(CvPlayerAI const& kPlayer, PlayerTypes eTarget, int iOurReceiveValue, int iTargetReceiveValue, int iTargetReceiveMinExclusive);
// <!-- custom: A master's automatic vassal-resource chooser is not an ordinary negotiated bonus trade: it picks the highest live AI_bonusTradeVal among resources the vassal can provide while the master has none.
// Preserve the realized best/runner-up/candidate boundary before the one-sided deal or human tribute popup mutates/obscures that choice; callers pre-gate at GameRecord level 2. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIVassalResourceTributeDecision(CvPlayerAI const& kMaster, PlayerTypes eVassal, bool bHumanPopup, BonusTypes eSelectedBonus, int iSelectedValue, BonusTypes eRunnerUpBonus, int iRunnerUpValue, int iCandidateCount);
// <!-- custom: AI_proposeWarTrade has richer realized joint-war hiring provenance than the generic CONTACT_JOIN_WAR package can preserve.
// Keep only the two execution paths recorder-local; the generic contact row remains authoritative for the final trade items. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_WAR_TRADE_PAYMENT_PATH_ROWS(DO) \
	DO(SAS_AI_WAR_TRADE_TECH_GOLD, TECH_GOLD) \
	DO(SAS_AI_WAR_TRADE_CITY_COUNTERPROPOSE, CITY_COUNTERPROPOSE)
enum SASGameRecordAIWarTradePaymentPath
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_WAR_TRADE_PAYMENT_PATH_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void logSASGameRecordAIWarTradeIntent(CvPlayerAI const& kPlayer, PlayerTypes eHireling, SASGameRecordAIWarTradePaymentPath ePaymentPath, bool bUWAI, int iMinAtWarCounter, int iOfferDenominator, TeamTypes eTargetTeam, int iUWAITargetValue, int iLegacyTargetScore, int iHirePrice, TechTypes eCandidateTech1, TechTypes eCandidateTech2, int iWarSuccessRating, int iCityId, int iCityFitness, int iFinalWarSideValue, int iFinalPaymentSideValue);
// <!-- custom: AI_proposeCityTrade does not map honestly onto ContactTypes: one realized proposal may be a free liberation, strategic gift, city swap or negotiated city-centered package.
// Keep that compact formation vocabulary recorder-local and log only after the live candidate/counterproposal path has actually formed a contact/deal.
// `initialValueGap` is our city's already-computed cede value minus theirs; callers pre-gate at level 2+. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_CITY_TRADE_FORMATION_ROWS(DO) \
	DO(SAS_AI_CITY_TRADE_FREE_LIBERATION, FREE_LIBERATION) \
	DO(SAS_AI_CITY_TRADE_FREE_CITY_TO_HUMAN, FREE_CITY_TO_HUMAN) \
	DO(SAS_AI_CITY_TRADE_OUR_SIDE_COUNTERPROPOSE, OUR_SIDE_COUNTERPROPOSE) \
	DO(SAS_AI_CITY_TRADE_TARGET_SIDE_COUNTERPROPOSE, TARGET_SIDE_COUNTERPROPOSE) \
	DO(SAS_AI_CITY_TRADE_SAME_TEAM_OVERRIDE, SAME_TEAM_OVERRIDE)
enum SASGameRecordAICityTradeFormation
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_CITY_TRADE_FORMATION_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
void logSASGameRecordAICityTradeIntent(CvPlayerAI const& kPlayer, PlayerTypes eTarget, SASGameRecordAICityTradeFormation eFormation, int iCandidateRank, int iCandidateCount, int iInitialValueGap, bool bInverseGapFallback, int iOurCityId, int iTheirCityId, bool bLiberation, bool bEvacuating, bool bSameTeam, bool bNegotiable, CLinkList<TradeData> const& kAIGives, CLinkList<TradeData> const& kAIReceives);
// <!-- custom: Preserve one resolved AI peace-negotiation boundary rather than copying the full UWAI/BBAI utility trace; callers pre-gate at level 2 so disabled/lower-detail runs do not build logging-only trade context. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIPeaceDecision(PlayerTypes ePlayer, PlayerTypes eOther, int iAtWarTurns, bool bUWAI, int iInitialOurBenefit, int iInitialTheirBenefit, int iFinalOurBenefit, int iFinalTheirBenefit, int iGiveGold, int iReceiveGold, TechTypes eGiveTech, TechTypes eReceiveTech, int iGiveCityId, int iReceiveCityId, bool bCounterProposal, char const* szOutcome, CLinkList<TradeData> const* pWeGive, CLinkList<TradeData> const* pTheyGive);
// <!-- custom: Preserve the real research/free-tech source and, for AI_bestTech, the already-computed selected/runner-up path values and optional level-3 candidate paths; caller and chooser gates ensure no technology valuation or chooser RNG is repeated for SASGameRecord. (ChatGPT-5.6-Sol) -->
// <!-- custom: Changed szKind to bFreeTech in SGR225: the recorder compared it with "RESEARCH" to decide whether to read the current research; the row's kind= stays RESEARCH or FREE_TECH. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
void logSASGameRecordAIResearchDecision(CvPlayerAI const& kPlayer, bool bFreeTech, char const* szSource, TechTypes eRequestedTech, int iResearchDepth, PlayerTypes eCoordinatingPlayer, SASTechChoiceContext const* pChoice);
// <!-- custom: Revision 181 records final AI_doCommerce rationale at GameRecord level 2: changed allocations and periodic unchanged observations.
// The context carries live chooser values and fixed before-state percentages; predicate fields use -1 for not evaluated, while numeric rates retain their normal signed meanings.
// Keep formatting and interpretation in SASGameRecord, while AI_doCommerce retains ownership of slider policy and never reruns espionage/culture/research evaluation for logging. (ChatGPT-5.6-Sol) -->
struct SASGameRecordAICommerceContext
{
	// <!-- custom: VC2003 C4701 did not track reset() under a separate caller Boolean through later guarded field reads.
	// The constructor makes initialization explicit to the compiler; its inline Boolean check still runs when capture is off, but skips reset and all field writes.
	// This narrowly scoped exception avoids unconditional diagnostic initialization; callers must keep every field access behind the same enabled gate. (GPT-6.1-Sol) -->
	explicit SASGameRecordAICommerceContext(bool bCapture)
	{
		if (bCapture) reset();
	}
	void reset();
	int iInitialResearchPercent;
	int iInitialCulturePercent;
	int iInitialGoldPercent;
	int iInitialEspionagePercent;
	int iGoldTargetBase;
	int iGoldTargetAfterTrade;
	int iGoldTargetFinal;
	int iTargetTurnsBase;
	int iTargetTurnsFinal;
	int iFinancialTrouble;
	int iFirstTech;
	int iNoResearch;
	int iGoldReserveIterations;
	int iCultureVictory2;
	int iCultureVictory3;
	int iCultureVictory4;
	int iCultureHappinessIdeal;
	int iCultureStageBonus;
	int iAverageCulturePressure;
	int iCultureCap;
	int iInitialCultureTarget;
	int iCultureAvoidScience;
	int iResearchAvoidScience;
	int iGoldBurnEvaluated;
	int iGoldBurnGoldRate;
	int iGoldBurnResearchTurns;
	int iGoldBurnAffordable;
	int iEspionageEvaluated;
	int iEspionageFocus;
	int iEspionageCheapTechStealEvaluated;
	int iEspionageCheapTechSteal;
	int iEspionageTargetRateBeforeSliderScaling;
	int iEspionageSliderEligible;
	int iEspionageSliderTargetRate;
	int iEspionageCap;
	int iEspionageCapAvoidScience;
	int iEspionageLoopIterations;
	int iEspionageStoppedForGold;
	int iEspionageStoppedForResearchRatio;
	int iAvoidScienceRedistribution;
	CommerceTypes eAvoidScienceRedistributionTarget;
	int iAvoidScienceRedistributionIterations;
	int iAvoidScienceRedistributionBlocked;
	int iHurryGoldAvailable;
	CommerceTypes eHurryGoldReducedCommerce;
	int iGoldPercentBeforeVerify;
};
void logSASGameRecordAICommerceDecision(CvPlayerAI const& kPlayer, SASGameRecordAICommerceContext const& kContext);
// <!-- custom: Civic provenance mirrors the live AI_doCivics hysteresis/revolution path rather than rerunning AI_bestCivic or AI_civicValue.
// Accepted candidates are level 2; rejected/wanted candidates are level 3.
// Final outcomes preserve the pending/final bundle and real wait/gold/revolution gate. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAICivicCandidate(PlayerTypes ePlayer, char const* szStatus, CivicOptionTypes eCivicOption, CivicTypes eOldCivic, CivicTypes eNewCivic, int iCurrentValue, int iBestValue, int iTestAnarchy, int iCurrentBundleAnarchy, int iThreshold, int iSlack, bool bPassPercent, bool bPassSlack, bool bFirstPass);
void logSASGameRecordAICivicOutcome(PlayerTypes ePlayer, char const* szOutcome, std::vector<std::pair<CivicTypes, CivicTypes> > const& aeChanges, int iAnarchyLength, int iCivicTimerAfter, TechTypes eResearch, int iResearchTurns, CivicTypes eWaitCivic, int iWaitValue, int iWaitCurrentValue, int iGoldNeeded, int iCanRevolution);
// <!-- custom: Proactive resource-trade provenance keeps only values and random draws already produced by AI_proposeResourceTrade; winner context is gathered later by the recorder only for an actual resolved proposal.
// This avoids adding recorder branches to hot AI_bonusTradeVal callers. (ChatGPT-5.6-Sol) -->
struct SASGameRecordBonusTradeSide
{
	// <!-- custom: Replaces CvPlayerAI's initSASGameRecordBonusTradeSide/considerSASGameRecordBonusTradeCandidate helpers; reset only inside the logging gate, preserving uninitialized scalar storage when disabled. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	void reset();
	void considerCandidate(BonusTypes eBonus, int iBuyerTradeValue, int iSellerKeepValue, int iBias, int iGatePermille, int iRandom, int iScore);
	BonusTypes eBestBonus;
	BonusTypes eRunnerUpBonus;
	int iBestBuyerTradeValue;
	int iBestSellerKeepValue;
	int iBestBias;
	int iBestGatePermille;
	int iBestRandom;
	int iBestScore;
	int iRunnerUpBuyerTradeValue;
	int iRunnerUpSellerKeepValue;
	int iRunnerUpBias;
	int iRunnerUpGatePermille;
	int iRunnerUpRandom;
	int iRunnerUpScore;
	int iEvaluated;
	int iGatePassed;
	int iNoDenial;
};
void logSASGameRecordAIBonusTradeDecision(PlayerTypes ePlayer, PlayerTypes eOther, char const* szAnchor, SASGameRecordBonusTradeSide const& kReceive, SASGameRecordBonusTradeSide const& kGive, CLinkList<TradeData> const& kWeGive, CLinkList<TradeData> const& kTheyGive);
// <!-- custom: Bonus-tribute provenance preserves the existing randomized DEMAND_BONUS sort result, non-surplus adjustment context and final selected bundle/value; no bonus valuation or RNG is repeated for logging. (ChatGPT-5.6-Sol) -->
struct SASGameRecordBonusDemandContext
{
	BonusTypes eBestBonus;
	BonusTypes eRunnerUpBonus;
	int iBestSortValueX100;
	int iBestHumanTradeableCopies;
	int iBestNonSurplusSort;
	int iRunnerUpSortValueX100;
	int iRunnerUpHumanTradeableCopies;
	int iRunnerUpNonSurplusSort;
	int iCandidateCount;
	int iSelectedCount;
	int iSelectedTotalValueX100;
	int iMinValueX100;
	int iDealValue;
};
void logSASGameRecordAIBonusDemandDecision(PlayerTypes ePlayer, PlayerTypes eHuman, SASGameRecordBonusDemandContext const& kContext, CLinkList<TradeData> const& kHumanGives);
// <!-- custom: Preserve realized AI corporation operational intent when a city commits to an Executive, an Executive assigns/retargets a spread city, or an Executive is deliberately rerouted by air/sea transport.
// Callers pre-gate at level 2 and pass only values already computed by the live production/target chooser; periodic posture separately preserves long-lived Executive missions across loaded saves. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIExecutiveProduction(CvCity const* pCity, UnitTypes eUnit, int iExecutiveValue, int iThreshold, char const* szStage);
void logSASGameRecordAICorporationTarget(CvUnit const* pUnit, CorporationTypes eCorporation, PlayerTypes ePreferredPlayer, int iExecutiveSpreadValue, CvCity const* pTargetCity, int iHqBaseValue, int iLocalCorporationValue, int iCompetingCorporationAdjustment, int iPopulationBonus, int iPreferredPlayerMultiplier, int iPathTurns, int iTargetScore, char const* szAction);
void logSASGameRecordAICorporationTransit(CvUnit const* pExecutive, CvUnit const* pTransport, CorporationTypes eCorporation, int iEligibleCorporations, CvCity const* pTargetCity, CvPlot const* pMovePlot, int iPathTurns, int iTargetScore, char const* szRoute);
// <!-- custom: Preserve only a realized/new Missionary religion-spread destination or airlift reroute.
// The live chooser supplies its already-selected religion/city/path/score; deeper player/city multiplier composition remains UnitAI/BBAI territory.
// Callers pre-gate at GameRecord level 2. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIReligionSpreadTarget(CvUnit const* pUnit, ReligionTypes eReligion, CvCity const* pTargetCity, int iPlayerMultiplierPercent, int iPathTurns, int iTargetScore, char const* szAction);
// <!-- custom: Preserve one meaningful AI religion-switch decision from the live chooser/roll without reevaluating religion values; level-3 callers may additionally pass the candidate scores already computed by AI_bestReligion. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIReligionDecision(PlayerTypes ePlayer, ReligionTypes eCurrentReligion, ReligionTypes eEvaluatedBest, ReligionTypes eSelectedReligion, ReligionTypes eRunnerUp, int iBestValue, int iRunnerUpValue, int iCurrentScore, int iCurrentRawValue, int iSelectedRawValue, int iConvertProbabilityPercent, int iRollSuccess, char const* szOutcome, std::vector<std::pair<ReligionTypes, int> > const* paCandidateValues);
// <!-- custom: Closed recorder-only causes for actual AI AP/UN ballots.
// They classify the live AI_diploVote decision path rather than gameplay-wide vote enums, so keep them local to SASGameRecord. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_DIPLO_VOTE_REASON_ROWS(DO) \
	DO(SAS_AI_DIPLO_VOTE_TEAM_SELF_ELIGIBLE, TEAM_SELF_ELIGIBLE) \
	DO(SAS_AI_DIPLO_VOTE_TEAM_VASSAL_MASTER, TEAM_VASSAL_MASTER) \
	DO(SAS_AI_DIPLO_VOTE_TEAM_OWN_DIPLO_VICTORY_ABSTAIN, TEAM_OWN_DIPLO_VICTORY_ABSTAIN) \
	DO(SAS_AI_DIPLO_VOTE_TEAM_ATTITUDE_TIE_ABSTAIN, TEAM_ATTITUDE_TIE_ABSTAIN) \
	DO(SAS_AI_DIPLO_VOTE_TEAM_BEST_ATTITUDE, TEAM_BEST_ATTITUDE) \
	DO(SAS_AI_DIPLO_VOTE_SECRETARY_SELF_OR_MASTER, SECRETARY_SELF_OR_MASTER) \
	DO(SAS_AI_DIPLO_VOTE_FRIENDLY_SECRETARY, FRIENDLY_SECRETARY) \
	DO(SAS_AI_DIPLO_VOTE_FORCE_CIVIC, FORCE_CIVIC) \
	DO(SAS_AI_DIPLO_VOTE_TRADE_ROUTES, TRADE_ROUTES) \
	DO(SAS_AI_DIPLO_VOTE_NO_NUKES, NO_NUKES) \
	DO(SAS_AI_DIPLO_VOTE_FREE_TRADE, FREE_TRADE) \
	DO(SAS_AI_DIPLO_VOTE_OPEN_BORDERS, OPEN_BORDERS) \
	DO(SAS_AI_DIPLO_VOTE_DEFENSIVE_PACT, DEFENSIVE_PACT) \
	DO(SAS_AI_DIPLO_VOTE_FORCE_PEACE, FORCE_PEACE) \
	DO(SAS_AI_DIPLO_VOTE_EMBARGO_RECENT_DEAL, EMBARGO_RECENT_DEAL) \
	DO(SAS_AI_DIPLO_VOTE_EMBARGO_UNMET_ABSTAIN, EMBARGO_UNMET_ABSTAIN) \
	DO(SAS_AI_DIPLO_VOTE_EMBARGO, EMBARGO) \
	DO(SAS_AI_DIPLO_VOTE_FORCE_WAR, FORCE_WAR) \
	DO(SAS_AI_DIPLO_VOTE_ASSIGN_CITY, ASSIGN_CITY) \
	DO(SAS_AI_DIPLO_VOTE_DEFAULT, DEFAULT)
enum SASGameRecordAIDiploVoteReason
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_DIPLO_VOTE_REASON_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
// <!-- custom: Diplomatic vote-source elections and resolutions (the Apostolic Palace and United Nations in standard BtS) are rare, high-impact factual boundaries.
// Preserve the AI secretary's selected proposal and each real AI ballot cause alongside the existing triggered-vote/result history; caller-gate at level 2 and reuse live decision values/RNG results rather than reevaluating. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIElectionChoice(CvTeamAI const& kTeam, VoteSelectionData const& kSelection, int iSelectedIndex, int iSelectedValue, int iSelectedRandomValue, int iSelectedVictoryBoost, int iValidOptions, int iRejectedOptions, int iVictoryBoostedOptions);
void logSASGameRecordAIDiploVoteDecision(CvPlayerAI const& kPlayer, VoteSelectionSubData const& kVoteData, VoteSourceTypes eVoteSource, int iTriggeredVoteId, PlayerVoteTypes eChoice, SASGameRecordAIDiploVoteReason eReason);
void logSASGameRecordAIDiploVoteDecision(CvPlayerAI const& kPlayer, VoteSelectionSubData const& kVoteData, VoteSourceTypes eVoteSource, int iTriggeredVoteId, PlayerVoteTypes eChoice, SASGameRecordAIDiploVoteReason eReason, int iDecisionValue, int iDecisionThreshold, int iRandomRoll);
void logSASGameRecordVoteTriggered(VoteTriggeredData const* pVoteTriggered);
void logSASGameRecordVoteResult(VoteTriggeredData const* pVoteTriggered, bool bThresholdPassed, bool bPassed, bool bCancelled, qword uiDefaultedAbstain, qword uiDefiers, qword uiEndorsers);
void logSASGameRecordReligionFounded(ReligionTypes eReligion, PlayerTypes ePlayer);
void logSASGameRecordCorporationFounded(CorporationTypes eCorporation, PlayerTypes ePlayer);
// <!-- custom: Closed recorder-only triggers for a realized AI city draft.
// NONE is an internal assignment sentinel; current ordinary AI_doDraft can realize TURTLE_STRATEGY, LOCAL_DANGER or NONCRITICAL_RANDOM_VALUE, while FORCED_CALLER preserves the existing bForce API exit without running the ordinary chooser. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_DRAFT_REASON_ROWS(DO) \
	DO(SAS_AI_DRAFT_FORCED_CALLER, FORCED_CALLER) \
	DO(SAS_AI_DRAFT_TURTLE_STRATEGY, TURTLE_STRATEGY) \
	DO(SAS_AI_DRAFT_LOCAL_DANGER, LOCAL_DANGER) \
	DO(SAS_AI_DRAFT_NONCRITICAL_RANDOM_VALUE, NONCRITICAL_RANDOM_VALUE)
enum SASGameRecordAIDraftReason
{
	SAS_AI_DRAFT_NONE,
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_DRAFT_REASON_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
// <!-- custom: Preserve only the realized AI_doDraft trigger and already-computed enabling context that the following conscription mutation cannot reconstruct; callers pre-gate at level 2 immediately before conscript(), so rejected/no-draft city turns add no recorder-only scans, valuations or RNG. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIDraftDecision(CvCity const& kCity, SASGameRecordAIDraftReason eReason, UnitTypes eConscriptUnit, int iConscriptPopulation, int iDanger, int iLandWar, int iGoodValue, int iTooMuchPop, int iPoorPlots, int iHappyDiff, int iUnitCostPerMil, int iLocalDefense, int iLocalEnemyOffense, int iBuildUnitProb);
// <!-- custom: Closed recorder-only reasons for a realized AI/automated-governor city hurry.
// Keep the choice vocabulary beside its serializer rather than exposing diagnostic-only causes through gameplay enums. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_HURRY_REASON_ROWS(DO) \
	DO(SAS_AI_HURRY_FORCED_PANIC, FORCED_PANIC) \
	DO(SAS_AI_HURRY_UNHAPPINESS_RELIEF, UNHAPPINESS_RELIEF) \
	DO(SAS_AI_HURRY_FOOD_LOSS_RELIEF, FOOD_LOSS_RELIEF) \
	DO(SAS_AI_HURRY_UNIT_VALUE, UNIT_VALUE) \
	DO(SAS_AI_HURRY_BUILDING_VALUE, BUILDING_VALUE)
enum SASGameRecordAIHurryReason
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_HURRY_REASON_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
};
// <!-- custom: Preserve only the live realized AI_doHurry comparison that the following CITY_HURRIED mutation cannot reconstruct; callers pre-gate at level 2 immediately before hurry(), so no logging-only hurry valuation or city-state lookup is paid on ordinary no-hurry turns. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIHurryDecision(CvCity const& kCity, HurryTypes eHurry, SASGameRecordAIHurryReason eReason, UnitAITypes eUnitAI, int iHappyBalance, int iHappyDiff, int iFoodDifference, int iPopCost, int iGoldCost, int iDecisionValue, int iOverflowValue, int iDecisionMargin);
// <!-- custom: Closed recorder-only origins distinguish the inherited helper from the few realized AI building commitments that bypass it.
// This keeps broad production evidence complete without copying rejected-candidate BBAI traces. (GPT-5.6-Sol) -->
#define SAS_RECORD_AI_BUILDING_CHOICE_ORIGIN_ROWS(DO) \
	DO(SAS_AI_BUILDING_CHOICE_HELPER, HELPER) \
	DO(SAS_AI_BUILDING_CHOICE_BORDER_CULTURE_SWIFT, BORDER_CULTURE_SWIFT) \
	DO(SAS_AI_BUILDING_CHOICE_BORDER_CULTURE_SLOW, BORDER_CULTURE_SLOW) \
	DO(SAS_AI_BUILDING_CHOICE_PROACTIVE_FORTIFICATION, PROACTIVE_FORTIFICATION) \
	DO(SAS_AI_BUILDING_CHOICE_OPPORTUNISTIC_WONDER, OPPORTUNISTIC_WONDER)
enum SASGameRecordAIBuildingChoiceOrigin
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_BUILDING_CHOICE_ORIGIN_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
	NUM_SAS_AI_BUILDING_CHOICE_ORIGINS
};
// <!-- custom: Overlapping effect families summarize why realized building commitments matter without widening GAME_RECORD_PRODUCTION_FLOW by one scalar per future building mechanic; a single choice may increment several families. (ChatGPT-5.6-Sol) -->
#define SAS_RECORD_AI_BUILDING_CHOICE_EFFECT_ROWS(DO) \
	DO(SAS_AI_BUILDING_EFFECT_HEALTH_FOOD_RELIEF, HEALTH_FOOD_RELIEF) \
	DO(SAS_AI_BUILDING_EFFECT_STARVATION_PREVENTED_BY_HEALTH, STARVATION_PREVENTED_BY_HEALTH) \
	DO(SAS_AI_BUILDING_EFFECT_HAPPINESS_RELIEF, HAPPINESS_RELIEF) \
	DO(SAS_AI_BUILDING_EFFECT_FOOD_KEPT, FOOD_KEPT) \
	DO(SAS_AI_BUILDING_EFFECT_MAINTENANCE_REDUCTION, MAINTENANCE_REDUCTION) \
	DO(SAS_AI_BUILDING_EFFECT_TRADE, TRADE) \
	DO(SAS_AI_BUILDING_EFFECT_PRODUCTION, PRODUCTION) \
	DO(SAS_AI_BUILDING_EFFECT_GOVERNMENT_CENTER, GOVERNMENT_CENTER) \
	DO(SAS_AI_BUILDING_EFFECT_CAPITAL, CAPITAL) \
	DO(SAS_AI_BUILDING_EFFECT_NATIONAL_PARK_STYLE, NATIONAL_PARK_STYLE) \
	DO(SAS_AI_BUILDING_EFFECT_DEFENSE, DEFENSE) \
	DO(SAS_AI_BUILDING_EFFECT_MILITARY_PRODUCTION, MILITARY_PRODUCTION) \
	DO(SAS_AI_BUILDING_EFFECT_DOMAIN_PRODUCTION, DOMAIN_PRODUCTION) \
	DO(SAS_AI_BUILDING_EFFECT_FREE_EXPERIENCE, FREE_EXPERIENCE)
enum SASGameRecordAIBuildingChoiceEffect
{
#define SAS_RECORD_ENUM(NAME, LABEL) NAME,
	SAS_RECORD_AI_BUILDING_CHOICE_EFFECT_ROWS(SAS_RECORD_ENUM)
#undef SAS_RECORD_ENUM
	NUM_SAS_AI_BUILDING_CHOICE_EFFECTS
};
// <!-- custom: Caller contract: pre-gate every realized choice at SASGameRecord level 2+, pass bDetailed only from a caller-side level-3 gate, and build szFocus only when bDetailed is true.
// The emitter intentionally performs no hidden logging-level check/assert, so ordinary disabled paths remain grep-visible and cheap; only invariant assertions remain.
// Helper-only max-turn/threshold/odds fields use -1 on direct chooser origins. (ChatGPT-5.6-Sol) -->
void logSASGameRecordAIBuildingChoice(CvCityAI const& kCity, BuildingTypes eBuilding, SASGameRecordAIBuildingChoiceOrigin eOrigin, int iFocusFlags, bool bDetailed, char const* szFocus, int iHelperMaxTurns, int iHelperMinThreshold, int iDecisionValue, int iHelperBaseOdds, int iHelperRandomRoll);
// <!-- custom: Preserve consequential factual city/unit actions that otherwise disappear between periodic snapshots: hurrying, natural growth/starvation, culture expansion, pillage attribution/economic gain, naval blockade lifecycle/plunder, unit gifting, religion/corporation membership changes, and circumnavigation.
// These hooks record only realized gameplay outcomes at level 2+; routine natural population changes are interval-compacted unless level 3 requests exact city transitions.
// Specialized SASGameRecord rows may preserve compact realized AI provenance, while rejected/speculative chooser detail remains in BBAI diagnostics. (ChatGPT-5.6-Sol) -->
void logSASGameRecordCityHurry(CvCity const* pCity, HurryTypes eHurry, int iProductionBefore, int iProductionAdded, int iGoldCost, int iPopulationCost, int iHurryAngerAdded, int iGoldBefore, int iPopulationBefore, int iHurryAngerBefore);
void logSASGameRecordCityGrowthPrevented(CvCity const* pCity, int iFoodDiscarded);
void logSASGameRecordCityPopulationChanged(CvCity const* pCity, bool bGrowth, int iPopulationBefore, int iFoodDifference, int iFoodBefore, int iFoodAfterDifference, int iFoodKeptBefore, int iFoodKeptBeforePopulationChange, int iGrowthThresholdBefore);
void logSASGameRecordCityCultureExpanded(CvCity const* pCity);
void logSASGameRecordPillage(CvUnit const* pUnit, SASGameRecordPlotState const& kOldPlotState, PlayerTypes eVictimPlayer, int iGoldGained);
void logSASGameRecordBlockadeChanged(CvUnit const* pUnit, bool bStarting);
void logSASGameRecordBlockadePlunder(CvUnit const* pUnit, CvCity const* pCity, int iGold, int iTradeRoutes, int iProfitPerRoute);
void logSASGameRecordUnitGifted(CvUnit const* pUnit, PlayerTypes eGiftingPlayer, CvPlot const* pPlotLocation);
void logSASGameRecordReligionChanged(ReligionTypes eReligion, PlayerTypes ePlayer, CvCity const* pCity, bool bAdded);
// <!-- custom: Membership-change rows say what ultimately changed; these compact attempt rows preserve the consumed Missionary/Executive, exact chance and failed/displacing outcomes that otherwise vanish.
// Callers pre-gate level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordReligionSpreadAttempt(CvUnit const* pUnit, ReligionTypes eReligion, CvCity const* pCity, int iDirectSpreadChance, bool bSuccess, ReligionTypes eDisplacedReligion);
void logSASGameRecordCorporationChanged(CorporationTypes eCorporation, PlayerTypes ePlayer, CvCity const* pCity, bool bAdded);
void logSASGameRecordCorporationSpreadAttempt(CvUnit const* pUnit, CorporationTypes eCorporation, CvCity const* pCity, int iSpreadChance, int iGoldCost, int iGoldBefore, bool bSuccess);
void logSASGameRecordCircumnavigated(TeamTypes eTeam, int iFreeSeaMoves, bool bBonusApplied, int iSeaExtraMovesBefore, int iSeaExtraMovesAfter);
// <!-- custom: Financial strike is a rare player-wide economic crisis; periodic player rows preserve current/cumulative state while this level-2 action records each realized strike turn and any resulting forced unit loss.
// Callers pre-gate before collecting logging-only unit counts. (ChatGPT-5.6-Sol) -->
void logSASGameRecordFinancialStrikeTurn(PlayerTypes ePlayer, int iGoldBefore, int iCalculatedGoldRate, int iGoldAfterClamp, int iCumulativeStrikeTurns, int iUnitsBeforeDisband, int iUnitsAfterDisband);
void logSASGameRecordGoldenAge(PlayerTypes ePlayer, bool bStart);
void logSASGameRecordGoldenAgeTurnsChanged(PlayerTypes ePlayer, int iChange, int iOldGoldenAgeTurns, int iNewGoldenAgeTurns);
void logSASGameRecordAnarchy(PlayerTypes ePlayer, bool bStart);
void logSASGameRecordCivicChanged(PlayerTypes ePlayer, CivicOptionTypes eCivicOption, CivicTypes eOldCivic, CivicTypes eNewCivic, ReligionTypes eOldEffectiveStateReligion, ReligionTypes eNewEffectiveStateReligion);
void logSASGameRecordLastStateReligionChanged(PlayerTypes ePlayer, ReligionTypes eOldReligion, ReligionTypes eNewReligion);
void logSASGameRecordBuildingCompletedByProduction(CvCity const* pCity, BuildingTypes eBuilding, int iRawModifiedOverflow, int iUnmodifiedOverflow, int iKeptOverflow, int iLostProduction, int iUnusedOverflowCapacity, int iOverflowGold);
void logSASGameRecordBuildingBuilt(CvCity const* pCity, BuildingTypes eBuilding);
void logSASGameRecordAIUnitOrder(CvCity const& kCity, UnitTypes eRequestedUnit, UnitAITypes eRequestedUnitAI, UnitTypes eUnit, UnitAITypes eUnitAI);
// <!-- custom: Added in SGR224 for AI_juggleCitizens' swaps while the city is starving; each job is a specialist type or a city plot index, as the juggling holds it.
// Callers pre-gate at level 2. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
void logSASGameRecordAIStarvingCitizenSwap(CvCity const& kCity, bool bFromSpecialist, int iFromJob, bool bToSpecialist, int iToJob, int iFoodBefore, int iFoodAfter);
void logSASGameRecordWorkerBuildFinished(CvUnit const& kUnit, BuildTypes eBuild);
void logSASGameRecordProjectCountChanged(TeamTypes eTeam, ProjectTypes eProject, int iBefore, int iAfter, ProjectCountCause eCause, CvCity const* pCity);
void logSASGameRecordProjectBuilt(CvCity const* pCity, ProjectTypes eProject, int iRawModifiedOverflow, int iUnmodifiedOverflow, int iKeptOverflow, int iLostProduction, int iUnusedOverflowCapacity, int iOverflowGold);
// <!-- custom: City snapshots expose stored overflow and interval production-flow rows summarize it.
// Level-3 production-completion rows additionally preserve the exact overflow result of each completed unit/building/project; the standalone hook remains for aggregation plus lower-level exceptional/Barbarian rows. (ChatGPT-5.6-Sol) -->
void logSASGameRecordProductionOverflow(CvCity const* pCity, int iRawModifiedOverflow, int iUnmodifiedOverflow, int iKeptOverflow, int iLostProduction, int iUnusedCapacity, int iGold);
void logSASGameRecordProductionFailed(CvCity const* pCity, int iOrderData, bool bProject, int iInvestedProduction, int iGold);
// <!-- custom: Production lifecycle diagnostics distinguish strategic target switching from actual mechanical loss.
// Decay is a real loss path; obsolete-unit production transfer preserves stored production under a new unit type.
// Call only at level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordProductionDecay(CvCity const* pCity, OrderTypes eOrder, int iData1, int iBefore, int iAfter, int iInactiveTurns);
void logSASGameRecordProductionInvalidated(CvCity const* pCity, OrderTypes eOrder, int iData1, int iStoredLost, bool bActiveTarget, bool bQueued);
void logSASGameRecordProductionUpgraded(CvCity const* pCity, UnitTypes eOldUnit, UnitTypes eNewUnit, int iProductionTransferred, int iDestinationProductionBefore);
void logSASGameRecordCityProductionNoTarget(CvCity const& kCity, char const* szPhase);
// <!-- custom: Added the victory type so SASGameRecord can distinguish an actual spaceship launch from ordinary project completion and record its countdown. (GPT-5.6-Sol) -->
void logSASGameRecordVictoryLaunched(PlayerTypes ePlayer, VictoryTypes eVictory);
// <!-- custom: Capital loss and a failed arrival roll both call resetVictoryProgress, which otherwise silently erases the active countdown and spaceship projects.
// These hooks preserve the distinct cause and exact pre-reset state. (GPT-5.6-Sol) -->
void logSASGameRecordVictoryProgressResetForCapital(CvCity const* pCapital);
void logSASGameRecordSpaceshipFailed(TeamTypes eTeam, VictoryTypes eVictory, int iLaunchSuccessPercent);
void logSASGameRecordVassalState(TeamTypes eMaster, TeamTypes eVassal, bool bVassal);
void logSASGameRecordVictory(TeamTypes eWinner, VictoryTypes eVictory);
void logSASGameRecordRunStatus(char const* szReason);
void logSASGameRecordPlayerEliminated(PlayerTypes ePlayer);
void logSASGameRecordPlayerAliveChanged(PlayerTypes ePlayer, bool bRevived);
// <!-- custom: A player's four names as the Esc menu's Your Details sets them, in its order, logged under GAME_RECORD_PLAYER_SETUP's keys. (Claude code Opus 5.5) -->
enum SASGameRecordPlayerNameField
{
	SGR_PLAYER_NAME_FIELD_PLAYER,
	SGR_PLAYER_NAME_FIELD_CIV,
	SGR_PLAYER_NAME_FIELD_CIV_SHORT,
	SGR_PLAYER_NAME_FIELD_CIV_ADJECTIVE,
	NUM_SGR_PLAYER_NAME_FIELDS
};
// <!-- custom: The name as the game shows it, read through CvPlayer as GAME_RECORD_PLAYER_SETUP reads it: CvInitCore keeps the short name and adjective empty until a player sets them, so its getters gave oldName="" for India's "India" and "Indian" in the first test (2026-12-05). (Claude code Opus 5.5) -->
CvWString getSASGameRecordPlayerName(PlayerTypes ePlayer, SASGameRecordPlayerNameField eField);
// <!-- custom: GAME_RECORD_PLAYER_NAME_CHANGE for one of a player's four names changed during a game; callers pre-gate on gGameRecordLogLevel >= 1 and pass getSASGameRecordPlayerName from before the change. (Claude code Opus 5.5) -->
void logSASGameRecordPlayerNameChange(PlayerTypes ePlayer, char const* szSource, SASGameRecordPlayerNameField eField, CvWString const& szOldName);
// <!-- custom: Record successful game-level Debug-mode toggles at their authoritative DLL boundary. (ChatGPT-5.6-Sol) -->
void logSASGameRecordDebugModeChanged(bool bOldDebugMode, bool bNewDebugMode);
// <!-- custom: One row per autosave CvGame::autoSave skips, and per initial autosave whether skipped or passed on to the EXE; szSkipReason is "-" when passed on, and dwOlderClientProcessId names the client that writes instead, or 0. See KI#996.2. (Claude code Opus 5.5) -->
void logSASGameRecordAutoSave(bool bInitial, bool bPassedToExe, char const* szSkipReason, DWORD dwOlderClientProcessId);
// <!-- custom: Added eEndCause for explicit completion attribution; active-player changes update per-request and per-log-session control-transfer counts; callers remain logging-gated. See KI#203. (GPT-5.6-Sol) -->
void logSASGameRecordAutoPlayChanged(int iOldValue, int iNewValue, bool bChangePlayerStatus, SASAutoPlayEndCause eEndCause);
// <!-- custom: Level-3 control-handoff diagnostics bracket the actual setHumanDisabled transition, then observe only rare mutations that the existing autoplay boundary cannot explain.
// The recorder keeps this context outside save state; callers pre-gate the ordinary paths so lower levels pay no handoff-observation cost. See KI#203.2. (ChatGPT-5.6-Sol) -->
bool beginSASGameRecordControlHandoff(CvPlayerAI const& kPlayer, bool bNewHumanDisabled);
void finishSASGameRecordControlHandoff(CvPlayerAI const& kPlayer);
bool beginSASGameRecordControlHandoffCityAssignment(CvCityAI const& kCity);
void finishSASGameRecordControlHandoffCityAssignment(CvCityAI const& kCity);
bool beginSASGameRecordControlHandoffTurnActivation(CvPlayerAI const& kPlayer, bool bDoTurn);
void finishSASGameRecordControlHandoffTurnActivation(CvPlayerAI const& kPlayer);
bool isSASGameRecordControlHandoffToAI(PlayerTypes ePlayer);
void logSASGameRecordControlHandoffGroupSplit(PlayerTypes ePlayer, int iOriginalGroupId, int iOriginalUnits, int iOldHeadUnitId, UnitTypes eOldHeadUnit, unsigned int uiHeadImpassables, int iTriggerUnitId, UnitTypes eTriggerUnit, unsigned int uiTriggerImpassables, int iNewHeadGroupId, int iNewHeadUnits, int iRemainderGroupId, int iRemainderUnits);
void logSASGameRecordActivePlayerChanged(PlayerTypes eOldPlayer, PlayerTypes eNewPlayer);
void logSASGameRecordAutoPlayPopupDismissed(char const* szPopupKind);
void logSASGameRecordGreatPersonBorn(CvUnit const* pUnit, PlayerTypes ePlayer, CvCity const* pCity);
void logSASGameRecordGreatPersonJoined(CvUnit const* pUnit, CvCity const* pCity, SpecialistTypes eSpecialist);
void logSASGameRecordGreatPersonConstructed(CvUnit const* pUnit, CvCity const* pCity, BuildingTypes eBuilding);
void logSASGameRecordGreatPersonDiscovered(CvUnit const* pUnit, TechTypes eTech, int iResearch);
void logSASGameRecordGreatPersonHurried(CvUnit const* pUnit, CvCity const* pCity, BuildingTypes eBuilding, int iProduction);
// <!-- custom: Realized Great-Merchant missions include the exact compact trade-profit anatomy so unusual payouts remain explainable without candidate dumps or replaying AI search; caller remains level-2 gated. (ChatGPT-5.6-Sol) -->
void logSASGameRecordGreatPersonTradeMission(CvUnit const* pUnit, CvCity const* pCity, int iGold);
void logSASGameRecordGreatPersonGreatWork(CvUnit const* pUnit, CvCity const* pCity, int iCulture);
void logSASGameRecordGreatPersonInfiltrated(CvUnit const* pUnit, CvCity const* pCity, int iEspionage);
void logSASGameRecordGreatPersonGoldenAgeConsumed(CvUnit const* pUnit);
// <!-- custom: Combat can supply its actual target because a dead attacker still reports its origin; other death paths retain the unit's current plot. See KI#377. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
void logSASGameRecordGreatPersonDied(CvUnit const* pUnit, PlayerTypes eResponsiblePlayer, char const* szCause, CvPlot const* pDeathPlot = NULL);
void logSASGameRecordAIEspionageDecision(CvUnitAI const* pUnit, PlayerTypes eTargetPlayer, SASEspionageChoiceContext const& kChoice);
void logSASGameRecordAITacticalEspionageDecision(CvUnitAI const* pUnit, CvCity const* pCity, EspionageMissionTypes eMission);
void logSASGameRecordEspionageMission(CvUnit const* pUnit, EspionageMissionTypes eMission, PlayerTypes eTargetPlayer, CvPlot const* pPlot, int iExtraData, int iCost, int iEPBefore, int iEPAfter, ImprovementTypes eTargetImprovement, RouteTypes eTargetRoute, UnitTypes eTargetUnit, int iEffectValue, char const* szEffectKind);
void logSASGameRecordSpyInterceptionCheck(CvUnit const* pUnit, PlayerTypes eTargetPlayer, char const* szPhase, int iModifier, int iBaseInterceptPercent, int iInterceptChanceX100, int iInterceptRoll, bool bIntercepted, int iCounterespionageMod, bool bCounterSpyDefenseAtPlot, int iTargetSpiesOnPlot, int iTargetCounterSpyUnitsOnPlot, int iAttackerSpiesOnPlot, int iCityEspionageDefenseModifier, bool bRecentMissionBonusApplies, EspionageMissionTypes eMission, int iExtraData, ImprovementTypes eTargetImprovement, RouteTypes eTargetRoute, UnitTypes eTargetUnit);
void logSASGameRecordSpyIntercepted(CvUnit const* pUnit, PlayerTypes eTargetPlayer, char const* szPhase, int iModifier, int iInterceptChanceX100, EspionageMissionTypes eMission, int iExtraData, ImprovementTypes eTargetImprovement, RouteTypes eTargetRoute, UnitTypes eTargetUnit);
void logSASGameRecordGreatGeneralAttached(CvUnit const* pGreatGeneral, CvUnit const* pTargetUnit, PromotionTypes ePromotion);
void logSASGameRecordUnitScrapped(CvUnit const* pUnit);
void logSASGameRecordUnitUpgraded(CvUnit const* pOldUnit, CvUnit const* pNewUnit, int iCost);
void logSASGameRecordUnitCaptured(PlayerTypes eOldOwner, UnitTypes eOldUnitType, CvUnit const* pNewUnit);
// <!-- custom: Military-quality history records actual promotion selections and realized XP changes as compact interval/cumulative facts instead of inferring them from surviving units; callers pre-gate level 2+ so disabled/low-detail logging pays no recorder cost. (ChatGPT-5.6-Sol) -->
void logSASGameRecordUnitPromoted(CvUnit const* pUnit, PromotionTypes ePromotion);
void logSASGameRecordExperienceChange(CvUnit const* pUnit, int iAdjustedChange, int iActualChange, bool bFromCombat);
// <!-- custom: Bracket real combats only when SASGameRecord level 2+ needs outcome-quality history.
// The recorder keeps tiny transient attacker/defender context so delayed visible-combat callbacks retain the true attacker and pre-combat odds without adding gameplay/save state. (ChatGPT-5.6-Sol) -->
void noteSASGameRecordCombatStarted(CvUnit const* pAttacker, CvUnit const* pDefender, CvPlot const* pBattlePlot);
void logSASGameRecordNonlethalCombat(CvUnit const* pAttacker, CvUnit const* pDefender, CvPlot const* pBattlePlot, bool bCombatLimitReached);
void logSASGameRecordWarPlanChanged(TeamTypes eTeam, TeamTypes eTarget, WarPlanTypes eOldWarPlan, WarPlanTypes eNewWarPlan, bool bWar, int iOldStateCounter);
// <!-- custom: Level-3 tactical rows complement periodic city defense and unit-composition snapshots: synthesize consecutive siege/naval/air city bombardment into compact sequences while recording actual air strikes, interception combat, and air bombing of plot structures, so external analysis can distinguish merely owning those units from using them effectively. (GPT-5.6 Thinking) -->
void logSASGameRecordCityBombard(CvUnit const* pUnit, CvCity const* pCity, char const* szMode, int iBombardRate, bool bIgnoreBuildingDefense, int iDefenseModifierBefore, int iDefenseDamageBefore);
void logSASGameRecordAirStrike(CvUnit const* pUnit, CvUnit const* pDefender, int iDefenderDamageBefore, int iDefenderDamageAfter);
void logSASGameRecordAirInterception(CvUnit const* pAttacker, CvUnit const* pInterceptor, CvPlot const* pTargetPlot, int iAttackerDamageTaken, int iInterceptorDamageTaken);
void logSASGameRecordAirBombPlot(CvUnit const* pUnit, CvPlot const* pTargetPlot, char const* szTargetKind, char const* szTarget, bool bSuccess);
// <!-- custom: Record each actual nuke launch with its resolved interception result and pre-detonation target/affected-team context.
// pabAffectedTeams is the caller's MAX_TEAMS copy of CvUnit::nuke's already-computed victim map; call only at level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordNukeLaunched(CvUnit const* pUnit, CvPlot const* pTargetPlot, bool const* pabAffectedTeams, bool bIntercepted, TeamTypes eBestInterceptorTeam, int iInterceptionChance);
// <!-- custom: Record realized post-detonation damage totals already gathered by CvPlot::nukeExplosion; call only at level 2+. (ChatGPT-5.6-Sol) -->
void logSASGameRecordNukeEffects(CvUnit const* pUnit, CvPlot const* pTargetPlot, int iFalloutPlotsCreated, int iImprovementsDestroyed, int iFeaturesDestroyed, int iUnitsDamaged, int iUnitsKilled, int iBuildingsDestroyed, int iCitiesAffected, int iPopulationKilled);
// <!-- custom: Strategic per-city nuke consequences are level 2; exact affected-unit identities/damage are level 3 tactical detail; callers emit them from the existing explosion pass before destroyed objects disappear. (ChatGPT-5.6-Sol) -->
void logSASGameRecordNukeCityEffect(CvUnit const* pNukeUnit, CvCity const* pCity, int iPopulationBefore, int iNukeModifier, std::vector<BuildingTypes> const& aeBuildingsDestroyed);
void logSASGameRecordNukeUnitEffect(CvUnit const* pNukeUnit, CvUnit const* pAffectedUnit, CvPlot const* pPlot, int iDamageBefore, int iDamageAfter, bool bKilled, char const* szCause);
// <!-- custom: pBattlePlot is the actual target supplied by CvUnit; deriving it from pLoser is wrong when the attacker loses. See KI#377. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
void logSASGameRecordCombatResult(CvUnit const* pWinner, CvUnit const* pLoser, CvPlot const* pBattlePlot);
void logSASGameRecordBonusChanged(CvPlot const* pPlot, BonusTypes eOldBonus, BonusTypes eNewBonus);

#define gGameRecordLogLevel g_iSASGameRecordLogLevel // <!-- custom: Startup-cached direct hot-path read; keep disabled SASGameRecord hooks free of accessor calls. (ChatGPT-5.5 + GPT-5.5 + ChatGPT-5.6-Sol) -->
#define gGameRecordTurnInterval getSASGameRecordTurnInterval() // <!-- custom: Periodic game-record snapshot interval in game turns. (ChatGPT-5.5) -->

// <!-- custom: SGR owns scan-level collection/output, while CvReplayInfo.h owns the shared rejection vocabulary used by the reader and diagnostics.
// The Hall-of-Fame caller pre-gates batch setup; reader hooks check this read-only active flag before passing primitive facts and static-lifetime field labels. See KI#166.2. (GPT-6.1-Sol) -->
extern bool g_bSASGameRecordReplayRejectionBatchActive;
void beginSASGameRecordReplayRejectionBatch();
void endSASGameRecordReplayRejectionBatch();
void collectSASGameRecordReplayRejection(SASReplayRejectionReason eReason, char const* szField, int iValue, int iLower, int iUpper, int iModID, int iVersion);

void logSASGameRecord(TCHAR* format, ... );

#endif
