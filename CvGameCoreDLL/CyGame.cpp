// Python wrapper class for CvGame

#include "CvGameCoreDLL.h"
#include "CyGame.h"
#include "CvGameAI.h"
#include "StartPointsAsHandicap.h" // advc.250b
#include "RiseFall.h" // advc.703
#include "CyPlayer.h"
#include "CyDeal.h"
#include "CyReplayInfo.h"
#include "CvMap.h" // advc.enum
#include "CvCity.h" // <!-- custom: WorldBuilder holy-city/headquarters history dereferences native CvCity pointers; the existing headers only forward-declare CvCity. (ChatGPT-5.6-Sol) -->
#include "CvInfo_Organization.h" // <!-- custom: WorldBuilder history records stable religion/corporation XML type tokens; GC.getInfo requires the complete organization info types here. (ChatGPT-5.6-Sol) -->
#include "CvDLLPythonIFaceBase.h" // <!-- custom: Needed for the concrete Python-interface method used by the rejected-offer bridge; CvDLLUtilityIFaceBase only forward-declares this type. (ChatGPT-5.6-Sol) -->
#include "SASGameRecordLog.h" // <!-- custom: Bridge resolved Python diplomacy-UI events and post-handler session diagnostics into the factual game record; AI valuation remains elsewhere. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
#include "CvPlayer.h" // <!-- custom: The SASPilot popup wrappers call CvPlayer through GET_PLAYER; without this include the first build failed with C3861 "'GET_PLAYER': identifier not found", as CvGameAI.h only forward-declares the player classes. (Claude code Fable 5.2) -->
#include "CvTeam.h" // <!-- custom: regenerateSASPilotMap asks which teams have met; without this include the syntax check failed with C3861 "'GET_TEAM': identifier not found". (Claude code Opus 5.5) -->
#include "CvDLLButtonPopup.h" // <!-- custom: The held-popup list SASPilot reads and switches lives with the popup launcher. (Claude code Fable 5.2) -->
#include "CvUnit.h" // <!-- custom: getSASPilotLandmass reads units' domain and plot, which needs the complete type. (Claude code Opus 5.5) -->
#include "CvPopupInfo.h" // <!-- custom: getSASPilotPopups reads each popup's type, data and text, which needs the complete CvPopupInfo type. (Claude code Fable 5.2) -->
#include "CvDLLWidgetData.h" // <!-- custom: executeSASPilotWidget runs a widget's click action through CvDLLWidgetData::getInstance; without this include the syntax check failed with C3861 "'getInstance': identifier not found". (Claude code Opus 5.5) -->
#include "CvGameCoreUtils.h" // <!-- custom: Python supplies BUG's resolved user root and can request a live shared BBAI/SASGameRecord buffer flush without going through the EXE logger. (ChatGPT-5.6-Sol) -->

namespace
{
	// <!-- custom: Added in SGR223 to read the changes Python passes as a flat list of key, before and after strings, so neither side builds or parses KEY=old>new text.
	// Each is a str of the token characters the callers' percent-encoding writes, letters, digits and . _ % -, as it becomes one key=value field; a key is not empty, while a value may be, as a cleared text setting is.
	// Anything else raises ValueError and writes nothing, the whole list checked first: Codex's review showed a space, a newline or an embedded NUL passing through a C-string copy and breaking or cutting the row, then a leading quote passing the first check, which allowed any printable character, and an emptied setting refused. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	void getSASGameRecordSettingChangesFromPython(boost::python::list const& kFlatChanges, std::vector<SASGameRecordSettingChange>& aOut)
	{
		int const iLength = (int)PySequence_Size(kFlatChanges.ptr());
		if (iLength < 0 || iLength % 3 != 0)
		{
			PyErr_SetString(PyExc_ValueError, "setting changes must be a flat list of key, before, after strings");
			boost::python::throw_error_already_set();
		}
		std::vector<std::string> aszItems;
		for (int i = 0; i < iLength; i++)
		{
			PyObject* pItem = PySequence_GetItem(kFlatChanges.ptr(), i);
			bool bValid = (pItem != NULL && PyString_Check(pItem));
			char* szItem = NULL;
			int iSize = 0;
			if (bValid)
				bValid = (PyString_AsStringAndSize(pItem, &szItem, &iSize) == 0 && (iSize > 0 || i % 3 != 0));
			for (int j = 0; bValid && j < iSize; j++)
			{
				char const c = szItem[j];
				bValid = ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9') || c == '.' || c == '_' || c == '%' || c == '-');
			}
			if (bValid)
				aszItems.push_back(std::string(szItem, iSize));
			Py_XDECREF(pItem);
			if (!bValid)
			{
				PyErr_Clear();
				PyErr_SetString(PyExc_ValueError, "a setting change item must be a str of letters, digits and . _ % -, its key not empty");
				boost::python::throw_error_already_set();
			}
		}
		for (size_t i = 0; i < aszItems.size(); i += 3)
			aOut.push_back(SASGameRecordSettingChange(aszItems[i].c_str(), aszItems[i + 1].c_str(), aszItems[i + 2].c_str()));
	}

	// <!-- custom: Added in SGR223 (Codex's review): with CHANGE moved to the change bindings, the SNAPSHOT and RESPONSE entry points still accepted one and could write the packed values= under schema=2, so they now raise. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	// <!-- custom: Added in SGR225: SASGameRecordActions.py passes the operation as text, which the recorder took as a string and compared; it is read once here, and an unknown one raises ValueError instead of writing a row with neither caption nor color. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	SASGameRecordAnnotationOp getSASGameRecordAnnotationOpFromPython(std::string const& szEvent)
	{
		SASGameRecordAnnotationOp eOp = SGR_ANNOTATION_SNAPSHOT;
		if (!getSASGameRecordAnnotationOp(szEvent.c_str(), eOp))
		{
			PyErr_SetString(PyExc_ValueError, "a map annotation or DotMap event must be SNAPSHOT, ADD, EDIT or REMOVE");
			boost::python::throw_error_already_set();
		}
		return eOp;
	}

	void refuseSASGameRecordChangeEvent(std::string const& szEvent)
	{
		// <!-- custom: sas-ci-string-compare-exemption: the event text Python passes, refused at the binding. (Claude code Opus 5.5) -->
		if (szEvent == "CHANGE")
		{
			PyErr_SetString(PyExc_ValueError, "a CHANGE goes through logSASGameRecordSessionSettingChanges or logSASGameRecordInterfaceStateChanges");
			boost::python::throw_error_already_set();
		}
	}

	// <!-- custom: Python diplomacy already owns the rejected offer as TradeData objects.
	// Pass only raw item/data integer pairs across the wrapper, then rebuild canonical TradeData here so SASGameRecord keeps one C++ trade serializer.
	// The caller is already a rare resolved UI event. (ChatGPT-5.6-Sol) -->
	bool getSASGameRecordTradeListFromPython(boost::python::list const& kFlatItems, CLinkList<TradeData>& kOut)
	{
		int const iLength = (int)PySequence_Size(kFlatItems.ptr());
		if (iLength < 0 || iLength % 2 != 0)
			return false;
		if (iLength == 0)
			return true;

		int* piValues = NULL;
		gDLL->getPythonIFace()->putSeqInArray(kFlatItems.ptr(), &piValues);
		if (piValues == NULL)
			return false;
		bool bValid = true;
		for (int i = 0; i < iLength; i += 2)
		{
			int const iItemType = piValues[i];
			if (iItemType < 0 || iItemType >= NUM_TRADEABLE_ITEMS)
			{
				bValid = false;
				break;
			}
			TradeData kItem;
			setTradeItem(&kItem, (TradeableItems)iItemType, piValues[i + 1]);
			kOut.insertAtEnd(kItem);
		}
		delete[] piValues;
		return bValid;
	}
}

void CyGame::updateScore(bool bForce)
{
	m_kGame.updateScore(bForce);
}

void CyGame::cycleCities(bool bForward, bool bAdd)
{
	m_kGame.cycleCities(bForward, bAdd);
}

void CyGame::cycleSelectionGroups(bool bClear, bool bForward, bool bWorkers)
{
	m_kGame.cycleSelectionGroups(bClear, bForward, bWorkers);
}

bool CyGame::cyclePlotUnits(CyPlot* pPlot, bool bForward, bool bAuto, int iCount)
{
	return m_kGame.cyclePlotUnits(pPlot->getPlot(), bForward, bAuto, iCount);
}
// advc.154:
CyUnit* CyGame::getNextUnitInCycle(bool bForward, bool bWorkers)
{
	CvUnit* pUnit = GC.getGame().getCycleButtonUnit(bForward, bWorkers);
	if (pUnit == NULL)
		return NULL;
	return new CyUnit(pUnit);
}

void CyGame::selectionListMove(CyPlot* pPlot, bool bAlt, bool bShift, bool bCtrl)
{
	GC.getGame().selectionListMove(pPlot->getPlot(), bAlt, bShift, bCtrl);
}

void CyGame::selectionListGameNetMessage(int eMessage, int iData2, int iData3, int iData4, int iFlags, bool bAlt, bool bShift)
{
	GC.getGame().selectionListGameNetMessage(eMessage, iData2, iData3, iData4, iFlags, bAlt, bShift);
}

void CyGame::selectedCitiesGameNetMessage(int eMessage, int iData2, int iData3, int iData4, bool bOption, bool bAlt, bool bShift, bool bCtrl)
{
	GC.getGame().selectedCitiesGameNetMessage(eMessage, iData2, iData3, iData4, bOption, bAlt, bShift, bCtrl);
}

void CyGame::cityPushOrder(CyCity* pCity, OrderTypes eOrder, int iData, bool bAlt, bool bShift, bool bCtrl)
{
	GC.getGame().cityPushOrder(pCity->getCity(), eOrder, iData, bAlt, bShift, bCtrl);
}

int CyGame::getSymbolID(int iSymbol)
{
	return m_kGame.getSymbolID(iSymbol);
}

int CyGame::getProductionPerPopulation(int /*HurryTypes*/ eHurry)
{
	return m_kGame.getProductionPerPopulation((HurryTypes) eHurry);
}

int CyGame::getAdjustedPopulationPercent(int /*VictoryTypes*/ eVictory)
{
	return m_kGame.getAdjustedPopulationPercent((VictoryTypes) eVictory);
}

int CyGame::getAdjustedLandPercent(int /* VictoryTypes*/ eVictory)
{
	return m_kGame.getAdjustedLandPercent((VictoryTypes) eVictory);
}
// advc.178:
bool CyGame::isDiploVictoryValid()
{
	return m_kGame.isDiploVictoryValid();
}

bool CyGame::isTeamVote(int /*VoteTypes*/ eVote) const
{
	return m_kGame.isTeamVote((VoteTypes) eVote);
}

bool CyGame::isChooseElection(int /*VoteTypes*/ eVote) const
{
	return m_kGame.isChooseElection((VoteTypes) eVote);
}

bool CyGame::isTeamVoteEligible(int /*TeamTypes*/ eTeam, int /*VoteSourceTypes*/ eVoteSource) const
{
	return m_kGame.isTeamVoteEligible((TeamTypes) eTeam, (VoteSourceTypes)eVoteSource);
}

int CyGame::countPossibleVote(int /*VoteTypes*/ eVote, int /*VoteSourceTypes*/ eVoteSource) const
{
	return m_kGame.countPossibleVote((VoteTypes) eVote, (VoteSourceTypes)eVoteSource);
}

int CyGame::getVoteRequired(int /*VoteTypes*/ eVote, int /*VoteSourceTypes*/ eVoteSource) const
{
	return m_kGame.getVoteRequired((VoteTypes)eVote, (VoteSourceTypes) eVoteSource);
}

int CyGame::getSecretaryGeneral(int /*VoteSourceTypes*/ eVoteSource) const
{
	return m_kGame.getSecretaryGeneral((VoteSourceTypes) eVoteSource);
}

bool CyGame::canHaveSecretaryGeneral(int /*VoteSourceTypes*/ eVoteSource) const
{
	return m_kGame.canHaveSecretaryGeneral((VoteSourceTypes) eVoteSource);
}

int CyGame::getVoteSourceReligion(int /*VoteSourceTypes*/ eVoteSource) const
{
	return m_kGame.getVoteSourceReligion((VoteSourceTypes) eVoteSource);
}

void CyGame::setVoteSourceReligion(int /*VoteSourceTypes*/ eVoteSource, int /*ReligionTypes*/ eReligion, bool bAnnounce)
{
	m_kGame.setVoteSourceReligion((VoteSourceTypes)eVoteSource, (ReligionTypes)eReligion, bAnnounce);
}

int CyGame::countCivPlayersAlive()
{
	return m_kGame.countCivPlayersAlive();
}

int CyGame::countCivPlayersEverAlive()
{	// advc.opt: was m_kGame.countCivPlayersEverAlive()
	return m_kGame.getCivPlayersEverAlive();
}

int CyGame::countCivTeamsAlive()
{
	return m_kGame.countCivTeamsAlive();
}

int CyGame::countCivTeamsEverAlive()
{	// advc.opt: was m_kGame.countCivTeamsEverAlive()
	return m_kGame.getCivTeamsEverAlive();
}

int CyGame::countHumanPlayersAlive()
{
	return m_kGame.countHumanPlayersAlive();
}

int CyGame::countTotalCivPower()
{
	return m_kGame.countTotalCivPower();
}

int CyGame::countTotalNukeUnits()
{
	return m_kGame.countTotalNukeUnits();
}

int CyGame::countKnownTechNumTeams(int /*TechTypes*/ eTech)
{
	return m_kGame.countKnownTechNumTeams((TechTypes) eTech);
}

int CyGame::getNumFreeBonuses(int /*BuildingTypes*/ eBuilding)
{
	return m_kGame.getNumFreeBonuses((BuildingTypes) eBuilding);
}

int CyGame::countReligionLevels(int /*ReligionTypes*/ eReligion)
{
	return m_kGame.countReligionLevels((ReligionTypes) eReligion);
}

int CyGame::countCorporationLevels(int /*CorporationTypes*/ eCorporation)
{
	return m_kGame.countCorporationLevels((CorporationTypes) eCorporation);
}

int CyGame::calculateReligionPercent(int /*ReligionTypes*/ eReligion)
{
	return m_kGame.calculateReligionPercent((ReligionTypes) eReligion);
}

int CyGame::goldenAgeLength()
{
	return m_kGame.goldenAgeLength();
}

int CyGame::victoryDelay(int iVictory)
{
	return m_kGame.victoryDelay((VictoryTypes)iVictory);
}

int CyGame::getImprovementUpgradeTime(int /*ImprovementTypes*/ eImprovement)
{
	return m_kGame.getImprovementUpgradeTime((ImprovementTypes) eImprovement);
}

bool CyGame::canTrainNukes()
{
	return m_kGame.canTrainNukes();
}

int CyGame::getCurrentEra()
{
	return m_kGame.getCurrentEra();
}

int CyGame::getActiveTeam()
{
	return m_kGame.getActiveTeam();
}

int /* CivilizationTypes */ CyGame::getActiveCivilizationType()
{
	return m_kGame.getActiveCivilizationType();
}

bool CyGame::isNetworkMultiPlayer()
{
	return m_kGame.isNetworkMultiPlayer();
}

bool CyGame::isGameMultiPlayer()
{
	return m_kGame.isGameMultiPlayer();
}

bool CyGame::isTeamGame()
{
	return m_kGame.isTeamGame();
}

bool CyGame::isModem()
{
	return m_kGame.isModem(); // err on the side of caution
}

void CyGame::setModem(bool bModem)
{
	m_kGame.setModem(bModem);
}

void CyGame::reviveActivePlayer()
{
	m_kGame.reviveActivePlayer();
}

int CyGame::getNumHumanPlayers()
{
	return m_kGame.getNumHumanPlayers();
}

int CyGame::getGameTurn()
{
	return m_kGame.getGameTurn();
}

void CyGame::setGameTurn(int iNewValue)
{
	m_kGame.setGameTurn(iNewValue);
}

int CyGame::getTurnYear(int iGameTurn)
{
	return  m_kGame.getTurnYear(iGameTurn);
}

int CyGame::getGameTurnYear()
{
	return  m_kGame.getGameTurnYear();
}

int CyGame::getElapsedGameTurns()
{
	return m_kGame.getElapsedGameTurns();
}

// <!-- custom: Accept Unicode rather than narrow text from BUG's resolved user root so CvAltRoot/non-ASCII paths reach the wide Win32 writer without a lossy code-page conversion. (GPT-6.1-Sol) -->
void CyGame::setSASDiagnosticLogRoot(std::wstring szRootDirectory)
{
	setSASDiagnosticLogRootDirectory(szRootDirectory.c_str());
}

// <!-- custom: Return the shared checkpoint result to Python so manual live inspection can detect failed output; lifecycle callers may ignore it and successful ordinary rows are already submitted immediately. (GPT-6.1-Sol) -->
bool CyGame::flushSASDiagnosticLogs()
{
	return ::flushSASDiagnosticLogs();
}

// <!-- custom: The Greatest Civilizations screen (CvTopCivs.py) ranked us 2nd in culture at turn 82 of the 2026-11-19 validation run, and its ranking was gone once closed; the user wanted each screen kept in the save and on the Timeline.
// Replay messages are both, and KI#337's visibility mask limits this one to the viewer's team, as its "Unknown Civilization" lines are that team's view; a coordinate-less major event. (Claude code Opus 5.5) -->
void CyGame::addSASTeamReplayMessage(int iPlayer, std::wstring szText)
{
	if (iPlayer < 0 || iPlayer >= MAX_PLAYERS)
		return;
	CvPlayer const& kPlayer = GET_PLAYER((PlayerTypes)iPlayer);
	qword uiTeamMask = 0;
	// <!-- custom: A plain loop over the players: MemberIter is not declared in this file's includes, which cl.exe /Zs reported (C3861). (Claude code Opus 5.5) -->
	for (int i = 0; i < MAX_PLAYERS; i++)
	{
		if (GET_PLAYER((PlayerTypes)i).getTeam() == kPlayer.getTeam())
			uiTeamMask |= ((qword)1 << i);
	}
	// <!-- custom: NO_COLOR, which addReplayMessage turns to white as for other plain rows: the player's own colour, Ireland's dark green, was hard to read on the Timeline's background (first test, 2026-11-19). (Claude code Opus 5.5) -->
	m_kGame.addReplayMessage(REPLAY_MESSAGE_MAJOR_EVENT, kPlayer.getID(), szText.c_str(), NO_COLOR, INVALID_PLOT_COORD, INVALID_PLOT_COORD, uiTeamMask);
}

// <!-- custom: Python owns the actual WorldBuilder screen lifecycle.
// Always pass that literal visibility into CvGame's persisted edit-history attribution, independently of optional runtime logging.
// Runtime status remains separately gated/default-off and still treats Advanced Start as distinct from ordinary WorldBuilder mode. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void CyGame::updateSASRuntimeStatusWorldBuilderScreen(bool bVisible)
{
	if (!m_kGame.isInAdvancedStart())
		m_kGame.setSASWorldBuilderScreenVisible(bVisible);
	if (!isSASRuntimeStatusEnabled())
		return;
	if (bVisible)
	{
		if (!m_kGame.isInAdvancedStart())
		{
			::updateSASRuntimeStatusWorldBuilderMode(gDLL->GetWorldBuilderMode());
			::updateSASRuntimeStatusWorldBuilderScreen(true);
		}
	}
	else
	{
		::updateSASRuntimeStatusWorldBuilderScreen(false);
		if (!gDLL->GetWorldBuilderMode())
			::updateSASRuntimeStatusWorldBuilderMode(false);
	}
}

void CyGame::beginSASWorldBuilderBulkEdit()
{
	m_kGame.beginSASWorldBuilderBulkEdit();
}

void CyGame::endSASWorldBuilderBulkReveal(int eTeam, bool bReveal, bool bCompleted)
{
	m_kGame.endSASWorldBuilderBulkReveal((TeamTypes)eTeam, bReveal, bCompleted);
}


// <!-- custom: Python must skip diagnostic-only interface/screen reads before evaluating notification arguments.
// Reuse the native first-use cached enable flag instead of adding a second Python XML cache. (GPT-6.1-Sol) -->
bool CyGame::isSASRuntimeStatusRecordingEnabled() const
{
	return ::isSASRuntimeStatusEnabled();
}

// <!-- custom: These infrequent Python callbacks own the EXE/UI observations; bridge literal menu/game context and screen visibility into the default-off native recorder. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void CyGame::updateSASRuntimeStatusMainMenuState(bool bInMainMenu)
{
	if (isSASRuntimeStatusEnabled()) ::updateSASRuntimeStatusMainMenuState(bInMainMenu);
}

void CyGame::updateSASRuntimeStatusPreGameStart()
{
	if (isSASRuntimeStatusEnabled()) ::updateSASRuntimeStatusPreGameStart();
}

void CyGame::updateSASRuntimeStatusCivilopedia(bool bVisible, bool bInMainMenu)
{
	if (isSASRuntimeStatusEnabled()) ::updateSASRuntimeStatusCivilopedia(bVisible, bInMainMenu);
}

// <!-- custom: Bridge only the post-Python lifecycle observation; the cached native gate also protects direct Python callers before any option reads or formatting.
// Python contributes only graphics-profile values unavailable through the DLL API; native code owns canonical formatting and all other diagnostics. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void CyGame::logSASGameRecordDiagnosticContext(int iRenderQualityLevel, int iAntiAliasingIndex, int iAntiAliasingSamples, int iGlobeViewRenderLevel, int iMovieQualityLevel)
{
	if (isSASGameRecordLogEnabled()) ::logSASGameRecordDiagnosticContext(iRenderQualityLevel, iAntiAliasingIndex, iAntiAliasingSamples, iGlobeViewRenderLevel, iMovieQualityLevel);
}

// <!-- custom: See the declaration in CyGame.h. See SASGameRecord revision 214 (SGR214). (Claude code Opus 5.5) -->
int CyGame::getSASGameRecordLogLevel() const
{
	return ::getSASGameRecordLogLevel();
}

// <!-- custom: Keep Python's generic settings serialization behind the recorder master gate even though normal callers pre-gate collection; this also protects direct Python calls. The ini= accessor intentionally returns the path only to internal Python and never writes it. (ChatGPT-5.6-Sol) -->
void CyGame::logSASGameRecordSessionSettings(std::string szEvent, std::string szReason, std::string szSource, std::string szGroup, int iCount, std::string szValues)
{
	refuseSASGameRecordChangeEvent(szEvent);
	if (isSASGameRecordLogEnabled()) ::logSASGameRecordSessionSettings(szEvent.c_str(), szReason.c_str(), szSource.c_str(), szGroup.c_str(), iCount, szValues.c_str());
}

// <!-- custom: Added in SGR223 so Python can log setting changes as fields, not as packed KEY=old>new text; see the declaration. (Claude code Opus 5.5) -->
void CyGame::logSASGameRecordSessionSettingChanges(std::string szReason, std::string szSource, std::string szGroup, boost::python::list& kFlatChanges)
{
	if (!isSASGameRecordLogEnabled())
		return;
	std::vector<SASGameRecordSettingChange> aChanges;
	getSASGameRecordSettingChangesFromPython(kFlatChanges, aChanges);
	::logSASGameRecordSessionSettingChanges(szReason.c_str(), szSource.c_str(), szGroup.c_str(), aChanges);
}

// <!-- custom: Added in SGR223 for the scoreboard's and map annotations' changes, as the binding above for the settings; gated as logSASGameRecordInterfaceState is. (Claude code Opus 5.5) -->
void CyGame::logSASGameRecordInterfaceStateChanges(std::string szComponent, std::string szReason, boost::python::list& kFlatChanges)
{
	if (gGameRecordLogLevel < 2 || !isSASGameRecordActionTraceEnabled())
		return;
	std::vector<SASGameRecordSettingChange> aChanges;
	getSASGameRecordSettingChangesFromPython(kFlatChanges, aChanges);
	::logSASGameRecordInterfaceStateChanges(szComponent.c_str(), szReason.c_str(), aChanges);
}

// <!-- custom: Runtime map-view state must come from the native engine/interface rather than configured profile values; expose one level-2+ gated snapshot for GameStart/OnLoad/Python-reload baselines. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void CyGame::logSASGameRecordRuntimeViewStateSnapshot(std::string szReason)
{
	if (gGameRecordLogLevel >= 2) ::logSASGameRecordRuntimeViewStateSnapshot(szReason.c_str());
}

// <!-- custom: Python action helpers pre-gate before constructing this bridge, but enforce the revision-151 subject switch here too so direct Python calls cannot bypass the configured suppression policy. (ChatGPT-5.6-Sol) -->
// <!-- custom: szTab added for the row's tab= field, the tab's registry key or "-" (SGR221). (Claude code Opus 5.5) -->
void CyGame::logSASGameRecordScreenAction(std::string szScreen, std::string szAction, int iPrimary, int iSecondary, std::string szTab)
{
	if (gGameRecordLogLevel >= 2 && isSASGameRecordActionTraceEnabled()) ::logSASGameRecordScreenAction(szScreen.c_str(), szAction.c_str(), iPrimary, iSecondary, szTab.c_str());
}

void CyGame::logSASGameRecordInterfaceState(std::string szComponent, std::string szEvent, std::string szReason, int iCount, std::string szValues)
{
	refuseSASGameRecordChangeEvent(szEvent);
	if (gGameRecordLogLevel >= 2 && isSASGameRecordActionTraceEnabled()) ::logSASGameRecordInterfaceState(szComponent.c_str(), szEvent.c_str(), szReason.c_str(), iCount, szValues.c_str());
}

// <!-- custom: Python reconstructs logical Alt+S annotations from visible engine signs plus SAS's hidden-sign cache; native code owns final privacy-bounded quoting/serialization.
// Python checks cached switches before enumeration, caption encoding and bridge argument conversion; these CyGame members are required by the Python binding.
// Recheck before calling the native serializer so direct bridge calls also respect the level-2 action-trace policy. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
void CyGame::logSASGameRecordMapAnnotationSummary(std::string szEvent, std::string szReason, int iTotal, int iVisible, int iHidden, int iAdded, int iEdited, int iRemoved, bool bContentWithheld)
{
	if (gGameRecordLogLevel >= 2 && isSASGameRecordActionTraceEnabled()) ::logSASGameRecordMapAnnotationSummary(szEvent.c_str(), szReason.c_str(), iTotal, iVisible, iHidden, iAdded, iEdited, iRemoved, bContentWithheld);
}

void CyGame::logSASGameRecordMapAnnotation(std::string szEvent, std::string szReason, int iOwnerPlayer, int iX, int iY, bool bHidden, std::string szOldCaption, std::string szNewCaption, bool bContentWithheld)
{
	if (gGameRecordLogLevel >= 2 && isSASGameRecordActionTraceEnabled()) ::logSASGameRecordMapAnnotation(getSASGameRecordAnnotationOpFromPython(szEvent), szReason.c_str(), iOwnerPlayer, iX, iY, bHidden, szOldCaption.c_str(), szNewCaption.c_str(), bContentWithheld);
}

// <!-- custom: DotMap callers pre-gate dictionary traversal; enforce the same native level-2/action switch before serialization so direct bridge use cannot bypass recorder policy. (ChatGPT-5.6-Sol) -->
void CyGame::logSASGameRecordDotMapSummary(std::string szEvent, std::string szReason, int iTotal, bool bOverlayVisible, int iAdded, int iEdited, int iRemoved)
{
	if (gGameRecordLogLevel >= 2 && isSASGameRecordActionTraceEnabled()) ::logSASGameRecordDotMapSummary(szEvent.c_str(), szReason.c_str(), iTotal, bOverlayVisible, iAdded, iEdited, iRemoved);
}

void CyGame::logSASGameRecordDotMapMarker(std::string szEvent, std::string szReason, int iOwnerPlayer, int iX, int iY, int iOldColor, int iOldLayer, int iNewColor, int iNewLayer)
{
	if (gGameRecordLogLevel >= 2 && isSASGameRecordActionTraceEnabled()) ::logSASGameRecordDotMapMarker(getSASGameRecordAnnotationOpFromPython(szEvent), szReason.c_str(), iOwnerPlayer, iX, iY, iOldColor, iOldLayer, iNewColor, iNewLayer);
}

// <!-- custom: A rare game-history fact, so level 1, the compact factual history, rather than the level-2 action trace.
// The gate is the caller's: CvTopCivs.py checks the same cached level before calling SASGameRecordActions.logTopCivs, so a disabled record never reaches here and never evaluates the arguments.
// This check, after the call, is only a backstop that keeps a caller that forgot from writing; it cannot save that caller's argument work, so a new Python caller must pre-gate too. (Claude code Opus 5.5) -->
void CyGame::logSASGameRecordTopCivs(std::string szCategory, std::wstring szHistorian, int iListed, int iRanked, int iUnknownListed, bool bShown)
{
	if (gGameRecordLogLevel >= 1) ::logSASGameRecordTopCivs(szCategory.c_str(), CvString(szHistorian).GetCString(), iListed, iRanked, iUnknownListed, bShown);
}

void CyGame::logSASGameRecordTopCivsRank(std::string szCategory, int iRank, int iPlayer, int iValue, bool bListed, bool bKnown)
{
	if (gGameRecordLogLevel >= 1) ::logSASGameRecordTopCivsRank(szCategory.c_str(), iRank, iPlayer, iValue, bListed, bKnown);
}

std::string CyGame::getSASGameRecordIniFileArgument() const
{
	return ::getSASGameRecordIniFileArgument();
}

// <!-- custom: BUG DiplomacyUtil can see the exact package when a human rejects an AI ordinary trade offer, while the EXE does not expose that rejected package through a clean DLL callback.
// Caller contract: Python must pre-gate level 2+ before constructing the raw lists and entering this bridge.
// Do not add an internal recorder-level gate here: it would be too late to save Python list construction and would duplicate the caller's responsibility.
// The bridge validates only payload correctness, then lets SASGameRecord own canonical formatting. (ChatGPT-5.6-Sol) -->
void CyGame::logSASGameRecordRejectedAIOffer(int iProposer, int iResponder, boost::python::list& kProposerGives, boost::python::list& kResponderGives)
{
	if (iProposer < 0 || iProposer >= MAX_PLAYERS || iResponder < 0 || iResponder >= MAX_PLAYERS)
		return;

	CLinkList<TradeData> kProposerList;
	CLinkList<TradeData> kResponderList;
	if (!getSASGameRecordTradeListFromPython(kProposerGives, kProposerList) || !getSASGameRecordTradeListFromPython(kResponderGives, kResponderList))
		return;
	logSASGameRecordAIToHumanOfferRejected((PlayerTypes)iProposer, (PlayerTypes)iResponder, kProposerList, kResponderList);
}

// <!-- custom: SASFastSave remains the single owner of filename construction; this bridge only supplies the exact final basename/reason to the immediately following serialization checkpoint. (ChatGPT-5.6-Sol) -->
void CyGame::setSASFastSaveContext(std::string szReason, std::string szOriginalBasename)
{
	m_kGame.setSASFastSaveContext(szReason.c_str(), szOriginalBasename.c_str());
}

void CyGame::clearSASFastSaveContext()
{
	m_kGame.clearSASFastSaveContext();
}


// <!-- custom: Thin Python-facing accessors keep save-version history read-only; presentation policy belongs to later UI code. (ChatGPT-5.6-Sol) -->
int CyGame::getNumSASVersionHistoryEntries() const
{
	return m_kGame.getNumSASVersionHistoryEntries();
}

int CyGame::getSASVersionHistoryTurn(int iIndex) const
{
	return m_kGame.getSASVersionHistoryTurn(iIndex);
}

std::string CyGame::getSASVersionHistoryVersion(int iIndex) const
{
	return m_kGame.getSASVersionHistoryVersion(iIndex);
}

std::string CyGame::getSASVersionHistoryCommitHash(int iIndex) const
{
	return m_kGame.getSASVersionHistoryCommitHash(iIndex);
}

int CyGame::getSASVersionHistoryDirtyState(int iIndex) const
{
	return m_kGame.getSASVersionHistoryDirtyState(iIndex);
}

// <!-- custom: A bad index from Python raises IndexError rather than reading past the vector, which FAssertBounds alone left to crash a Release build (Codex's review). See KI#1017.3. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
static void checkSASProjectCompletionIndex(CvGame const& kGame, int iIndex)
{
	if (iIndex < 0 || iIndex >= kGame.getNumSASProjectCompletions())
	{
		PyErr_SetString(PyExc_IndexError, "SAS project completion index out of range");
		boost::python::throw_error_already_set();
	}
}

// <!-- custom: The project completion rows for Python, read by the Info screen's Wonders lists. See KI#1017.3. (Claude code Opus 5.5) -->
int CyGame::getNumSASProjectCompletions() const
{
	return m_kGame.getNumSASProjectCompletions();
}

int CyGame::getSASProjectCompletionProject(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionProject(iIndex);
}

int CyGame::getSASProjectCompletionTeam(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionTeam(iIndex);
}

int CyGame::getSASProjectCompletionPlayer(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionPlayer(iIndex);
}

int CyGame::getSASProjectCompletionCityId(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionCityId(iIndex);
}

int CyGame::getSASProjectCompletionTurn(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionTurn(iIndex);
}

int CyGame::getSASProjectCompletionYear(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionYear(iIndex);
}

int CyGame::getSASProjectCompletionSlot(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionSlot(iIndex);
}

int CyGame::getSASProjectCompletionRemovedTurn(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionRemovedTurn(iIndex);
}

int CyGame::getSASProjectCompletionX(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionX(iIndex);
}

int CyGame::getSASProjectCompletionY(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionY(iIndex);
}

std::wstring CyGame::getSASProjectCompletionCityName(int iIndex) const
{
	checkSASProjectCompletionIndex(m_kGame, iIndex);
	return m_kGame.getSASProjectCompletionCityName(iIndex).GetCString();
}

int CyGame::getNumSASWorldChangesHistoryEntries() const
{
	return m_kGame.getNumSASWorldChangesHistoryEntries();
}

int CyGame::getSASWorldChangesHistorySource(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistorySource(iIndex);
}

std::string CyGame::getSASWorldChangesHistorySourceName(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistorySourceName(iIndex);
}

int CyGame::getSASWorldChangesHistoryCategory(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryCategory(iIndex);
}

std::string CyGame::getSASWorldChangesHistoryCategoryName(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryCategoryName(iIndex);
}

int CyGame::getSASWorldChangesHistoryActor(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryActor(iIndex);
}

int CyGame::getSASWorldChangesHistoryActorTeam(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryActorTeam(iIndex);
}

int CyGame::getSASWorldChangesHistoryTargetPlayer(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryTargetPlayer(iIndex);
}

int CyGame::getSASWorldChangesHistoryTargetTeam(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryTargetTeam(iIndex);
}

int CyGame::getSASWorldChangesHistoryTurn(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryTurn(iIndex);
}

int CyGame::getSASWorldChangesHistoryYear(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryYear(iIndex);
}

int CyGame::getSASWorldChangesHistoryElapsedTurn(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryElapsedTurn(iIndex);
}

int CyGame::getSASWorldChangesHistoryVersionIndex(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryVersionIndex(iIndex);
}

int CyGame::getSASWorldChangesHistoryX(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryX(iIndex);
}

int CyGame::getSASWorldChangesHistoryY(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryY(iIndex);
}

int CyGame::getSASWorldChangesHistoryCityId(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryCityId(iIndex);
}

int CyGame::getSASWorldChangesHistoryObjectId(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryObjectId(iIndex);
}

int CyGame::getSASWorldChangesHistoryRequestedDataId(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryRequestedDataId(iIndex);
}

int CyGame::getSASWorldChangesHistoryResolvedDataId(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryResolvedDataId(iIndex);
}

std::string CyGame::getSASWorldChangesHistoryAction(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryAction(iIndex);
}

std::string CyGame::getSASWorldChangesHistoryOperation(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryOperation(iIndex);
}

std::string CyGame::getSASWorldChangesHistoryTargetKind(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryTargetKind(iIndex);
}

std::string CyGame::getSASWorldChangesHistoryTarget(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryTarget(iIndex);
}

std::string CyGame::getSASWorldChangesHistorySubject(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistorySubject(iIndex);
}

bool CyGame::getSASWorldChangesHistoryOldValueValid(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryOldValueValid(iIndex);
}

int CyGame::getSASWorldChangesHistoryOldValue(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryOldValue(iIndex);
}

bool CyGame::getSASWorldChangesHistoryNewValueValid(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryNewValueValid(iIndex);
}

int CyGame::getSASWorldChangesHistoryNewValue(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryNewValue(iIndex);
}

bool CyGame::getSASWorldChangesHistoryContentWithheld(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryContentWithheld(iIndex);
}

int CyGame::getSASWorldChangesHistoryQuotedCost(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryQuotedCost(iIndex);
}

int CyGame::getSASWorldChangesHistoryPointsBefore(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryPointsBefore(iIndex);
}

int CyGame::getSASWorldChangesHistoryPointsAfter(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryPointsAfter(iIndex);
}

int CyGame::getSASWorldChangesHistoryGoldBefore(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryGoldBefore(iIndex);
}

int CyGame::getSASWorldChangesHistoryGoldAfter(int iIndex) const
{
	return m_kGame.getSASWorldChangesHistoryGoldAfter(iIndex);
}

int CyGame::getMaxTurns() const
{
	return m_kGame.getMaxTurns();
}

void CyGame::setMaxTurns(int iNewValue)
{
	m_kGame.setMaxTurns(iNewValue);
}

void CyGame::changeMaxTurns(int iChange)
{
	m_kGame.changeMaxTurns(iChange);
}

int CyGame::getMaxCityElimination() const
{
	return m_kGame.getMaxCityElimination();
}

void CyGame::setMaxCityElimination(int iNewValue)
{
	m_kGame.setMaxCityElimination(iNewValue);
}

int CyGame::getNumAdvancedStartPoints() const
{
	return m_kGame.getNumAdvancedStartPoints();
}

void CyGame::setNumAdvancedStartPoints(int iNewValue)
{
	m_kGame.setNumAdvancedStartPoints(iNewValue);
}

int CyGame::getStartTurn() const
{
	return m_kGame.getStartTurn();
}

int CyGame::getStartYear() const
{
	return m_kGame.getStartYear();
}

void CyGame::setStartYear(int iNewValue)
{
	// <!-- custom: Capture history-only before-values only in the active WorldBuilder context, before the setter can change them. (GPT-6.1-Sol) -->
	bool const bWorldBuilderEdit = m_kGame.isSASWorldBuilderScreenVisible() && !m_kGame.isInAdvancedStart();
	int const iOldValue = (bWorldBuilderEdit ? m_kGame.getStartYear() : 0);
	m_kGame.setStartYear(iNewValue);
	if (bWorldBuilderEdit && iOldValue != m_kGame.getStartYear())
	{
		GC.getGame().recordSASWorldBuilderEdit(SAS_WORLD_CHANGES_HISTORY_GAME, "SET_START_YEAR", -1, -1, NO_PLAYER, -1, "YEAR", "-", iOldValue, m_kGame.getStartYear());
	}
}

int CyGame::getEstimateEndTurn() const
{
	return m_kGame.getEstimateEndTurn();
}

void CyGame::setEstimateEndTurn(int iNewValue)
{
	m_kGame.setEstimateEndTurn(iNewValue);
}

int CyGame::getTurnSlice() const
{
	return m_kGame.getTurnSlice();
}

int CyGame::getMinutesPlayed() const
{
	return m_kGame.getMinutesPlayed();
}

int CyGame::getTargetScore() const
{
	return m_kGame.getTargetScore();
}

void CyGame::setTargetScore(int iNewValue)
{
	m_kGame.setTargetScore(iNewValue);
}

int CyGame::getNumGameTurnActive()
{
	return m_kGame.getNumGameTurnActive();
}

int CyGame::countNumHumanGameTurnActive()
{
	return m_kGame.countNumHumanGameTurnActive();
}

int CyGame::getNumCities()
{
	return m_kGame.getNumCities();
}

int CyGame::getNumCivCities()
{
	return m_kGame.getNumCivCities();
}

int CyGame::getTotalPopulation()
{
	return m_kGame.getTotalPopulation();
}

int CyGame::getTradeRoutes() const
{
	return m_kGame.getTradeRoutes();
}

void CyGame::changeTradeRoutes(int iChange)
{
	m_kGame.changeTradeRoutes(iChange);
}

int CyGame::getFreeTradeCount() const
{
	return m_kGame.getFreeTradeCount();
}

bool CyGame::isFreeTrade() const
{
	return m_kGame.isFreeTrade();
}

void CyGame::changeFreeTradeCount(int iChange)
{
	m_kGame.changeFreeTradeCount(iChange);
}

int CyGame::getNoNukesCount() const
{
	return m_kGame.getNoNukesCount();
}

bool CyGame::isNoNukes() const
{
	return m_kGame.isNoNukes();
}

void CyGame::changeNoNukesCount(int iChange)
{
	m_kGame.changeNoNukesCount(iChange);
}

int CyGame::getSecretaryGeneralTimer(int iVoteSource) const
{
	return m_kGame.getSecretaryGeneralTimer((VoteSourceTypes)iVoteSource);
}

int CyGame::getVoteTimer(int iVoteSource) const
{
	return m_kGame.getVoteTimer((VoteSourceTypes)iVoteSource);
}

int CyGame::getNukesExploded() const
{
	return m_kGame.getNukesExploded();
}

void CyGame::changeNukesExploded(int iChange)
{
	m_kGame.changeNukesExploded(iChange);
}

int CyGame::getMaxPopulation() const
{
	return m_kGame.getMaxPopulation();
}

int CyGame::getMaxLand() const
{
	return m_kGame.getMaxLand();
}

int CyGame::getMaxTech() const
{
	return m_kGame.getMaxTech();
}

int CyGame::getMaxWonders() const
{
	return m_kGame.getMaxWonders();
}

int CyGame::getInitPopulation() const
{
	return m_kGame.getInitPopulation();
}

int CyGame::getInitLand() const
{
	return m_kGame.getInitLand();
}

int CyGame::getInitTech() const
{
	return m_kGame.getInitTech();
}

int CyGame::getInitWonders() const
{
	return m_kGame.getInitWonders();
}

int CyGame::getAIAutoPlay() const
{
	return m_kGame.getAIAutoPlay();
}

void CyGame::setAIAutoPlay(int iNewValue)
{
	m_kGame.setAIAutoPlay(iNewValue);
}

// <!-- custom: Python's AI Auto Play controller needs a separate explicit-stop API because the legacy setAIAutoPlay(0) cannot report why automation ended.
// Validate the Python enum value before forwarding it to CvGame. See KI#203. (GPT-5.6-Sol) -->
void CyGame::endAIAutoPlay(int iEndCause)
{
	SASAutoPlayEndCause eEndCause = (SASAutoPlayEndCause)iEndCause;
	if (eEndCause < SAS_AUTOPLAY_END_SCHEDULED || eEndCause > SAS_AUTOPLAY_END_OTHER)
		eEndCause = SAS_AUTOPLAY_END_OTHER;
	m_kGame.setAIAutoPlay(0, true, eEndCause);
}

// K-Mod, 11/dec/10, start
int CyGame::getGlobalWarmingIndex() const
{
	return m_kGame.getGlobalWarmingIndex();
}

int CyGame::getGlobalWarmingChances() const
{
	return m_kGame.getGlobalWarmingChances();
}

int CyGame::getGwEventTally() const
{
	return m_kGame.getGwEventTally();
}

int CyGame::calculateGlobalPollution() const
{
	return m_kGame.calculateGlobalPollution();
}

int CyGame::calculateGwLandDefence(int /* PlayerTypes */ ePlayer) const
{
	return m_kGame.calculateGwLandDefence((PlayerTypes)ePlayer);
}

int CyGame::calculateGwSustainabilityThreshold(int /* PlayerTypes */ ePlayer) const
{
	return m_kGame.calculateGwSustainabilityThreshold((PlayerTypes)ePlayer);
}

int CyGame::calculateGwSeverityRating() const
{
	return m_kGame.calculateGwSeverityRating();
}
// K-Mod end

bool CyGame::isScoreDirty() const
{
	return m_kGame.isScoreDirty();
}

void CyGame::setScoreDirty(bool bNewValue)
{
	m_kGame.setScoreDirty(bNewValue);
}

bool CyGame::isCircumnavigated() const
{
	return m_kGame.isCircumnavigated();
}

void CyGame::makeCircumnavigated()
{
	m_kGame.makeCircumnavigated();
}

bool CyGame::isDiploVote(int /*VoteSourceTypes*/ eVoteSource) const
{
	return m_kGame.isDiploVote((VoteSourceTypes)eVoteSource);
}

void CyGame::changeDiploVote(int /*VoteSourceTypes*/ eVoteSource, int iChange)
{
	m_kGame.changeDiploVote((VoteSourceTypes)eVoteSource, iChange);
}

bool CyGame::isDebugMode() const
{
	return m_kGame.isDebugMode();
}

void CyGame::toggleDebugMode()
{
	m_kGame.toggleDebugMode();
}

int CyGame::getPitbossTurnTime()
{
	return m_kGame.getPitbossTurnTime();
}

void CyGame::setPitbossTurnTime(int iHours)
{
	m_kGame.setPitbossTurnTime(iHours);
}

bool CyGame::isHotSeat()
{
	return m_kGame.isHotSeat();
}

bool CyGame::isPbem()
{
	return m_kGame.isPbem();
}

bool CyGame::isPitboss()
{
	return m_kGame.isPitboss();
}

bool CyGame::isSimultaneousTeamTurns()
{
	return m_kGame.isSimultaneousTeamTurns();
}

bool CyGame::isFinalInitialized()
{
	return m_kGame.isFinalInitialized();
}

// <!-- custom: expose the cached AI map heaviness classification so Python UI reports the same land/naval-heavy result used by DLL behavior and BBAI logging. (GPT-5.5) -->
bool CyGame::isLandHeavyMapnameCached() const
{
	return m_kGame.isLandHeavyMapnameCached();
}

bool CyGame::isNavalHeavyMapnameCached() const
{
	return m_kGame.isNavalHeavyMapnameCached();
}
// advc.061:
void CyGame::setScreenDimensions(int iWidth, int iHeight)
{
	m_kGame.setScreenDimensions(iWidth, iHeight);
}

int /*PlayerTypes*/ CyGame::getActivePlayer()
{
	return m_kGame.getActivePlayer();
}

void CyGame::setActivePlayer(int /*PlayerTypes*/ eNewValue, bool bForceHotSeat)
{
	m_kGame.setActivePlayer((PlayerTypes)eNewValue, bForceHotSeat);
}

int CyGame::getPausePlayer()
{
	return m_kGame.getPausePlayer();
}

bool CyGame::isPaused()
{
	return m_kGame.isPaused();
}

int /*PlayerTypes*/ CyGame::getBestLandUnit()
{
	return m_kGame.getBestLandUnit();
}

int CyGame::getBestLandUnitCombat()
{
	return m_kGame.getBestLandUnitCombat();
}

int /*TeamTypes*/ CyGame::getWinner()
{
	return m_kGame.getWinner();
}

int /*VictoryTypes*/ CyGame::getVictory()
{
	return m_kGame.getVictory();
}

void CyGame::setWinner(int /*TeamTypes*/ eNewWinner, int /*VictoryTypes*/ eNewVictory)
{
	m_kGame.setWinner((TeamTypes) eNewWinner, (VictoryTypes) eNewVictory);
}

int /*GameStateTypes*/ CyGame::getGameState()
{
	return m_kGame.getGameState();
}

int /* HandicapTypes */ CyGame::getHandicapType()
{
	return m_kGame.getHandicapType();
}

// advc.708:
int CyGame::getAIHandicap()
{
	return m_kGame.getAIHandicap();
}

CalendarTypes CyGame::getCalendar() const
{
	return m_kGame.getCalendar();
}

int /*EraTypes*/ CyGame::getStartEra()
{
	return m_kGame.getStartEra();
}

int /*GameSpeedTypes*/ CyGame::getGameSpeedType()
{
	return m_kGame.getGameSpeedType();
}

int /*PlayerTypes*/ CyGame::getRankPlayer(int iRank)
{
	return m_kGame.getRankPlayer((PlayerTypes)iRank);
}

int CyGame::getPlayerRank(int /*PlayerTypes*/ ePlayer)
{
	return m_kGame.getPlayerRank((PlayerTypes)ePlayer);
}

int CyGame::getPlayerScore(int /*PlayerTypes*/ ePlayer)
{
	return m_kGame.getPlayerScore((PlayerTypes)ePlayer);
}

int /*TeamTypes*/ CyGame::getRankTeam(int iRank)
{
	return m_kGame.getRankTeam((TeamTypes)iRank);
}

int CyGame::getTeamRank(int /*TeamTypes*/ eTeam)
{
	return m_kGame.getTeamRank((TeamTypes)eTeam);
}

int CyGame::getTeamScore(int /*TeamTypes*/ eTeam)
{
	return m_kGame.getTeamScore((TeamTypes)eTeam);
}

/*	advc: Exposed so that players can fix accidental settings
	through the Python console */
void CyGame::setVictoryValid(int iVictory, bool b)
{
	m_kGame.setVictoryValid((VictoryTypes)iVictory, b);
}

bool CyGame::isOption(int /*GameOptionTypes*/ eIndex)
{
	return m_kGame.isOption((GameOptionTypes)eIndex);
}

void CyGame::setOption(int /*GameOptionTypes*/ eIndex, bool bEnabled)
{
	m_kGame.setOption((GameOptionTypes)eIndex, bEnabled);
}

bool CyGame::isMPOption(int /*MultiplayerOptionTypes*/ eIndex)
{
	return m_kGame.isMPOption((MultiplayerOptionTypes)eIndex);
}

bool CyGame::isForcedControl(int /*ForceControlTypes*/ eIndex)
{
	return m_kGame.isForcedControl((ForceControlTypes)eIndex);
}

int CyGame::getUnitCreatedCount(int /*UnitTypes*/ eIndex)
{
	return m_kGame.getUnitCreatedCount((UnitTypes)eIndex);
}

int CyGame::getUnitClassCreatedCount(int /*UnitClassTypes*/ eIndex)
{
	return m_kGame.getUnitClassCreatedCount((UnitClassTypes)eIndex);
}

bool CyGame::isUnitClassMaxedOut(int /*UnitClassTypes*/ eIndex, int iExtra)
{
	return m_kGame.isUnitClassMaxedOut((UnitClassTypes)eIndex, iExtra);
}

int CyGame::getBuildingClassCreatedCount(int /*BuildingClassTypes*/ eIndex)
{
	return m_kGame.getBuildingClassCreatedCount((BuildingClassTypes) eIndex);
}

bool CyGame::isBuildingClassMaxedOut(int /*BuildingClassTypes*/ eIndex, int iExtra)
{
	return m_kGame.isBuildingClassMaxedOut((BuildingClassTypes)eIndex, iExtra);
}

int CyGame::getProjectCreatedCount(int /*ProjectTypes*/ eIndex)
{
	return m_kGame.getProjectCreatedCount((ProjectTypes) eIndex);
}

bool CyGame::isProjectMaxedOut(int /*ProjectTypes*/ eIndex, int iExtra)
{
	return m_kGame.isProjectMaxedOut((ProjectTypes)eIndex, iExtra);
}

int CyGame::getForceCivicCount(int /*CivicTypes*/ eIndex)
{
	return m_kGame.getForceCivicCount((CivicTypes) eIndex);
}

bool CyGame::isForceCivic(int /*CivicTypes*/ eIndex)
{
	return m_kGame.isForceCivic((CivicTypes)eIndex);
}

bool CyGame::isForceCivicOption(int /*CivicOptionTypes*/ eCivicOption)
{
	return m_kGame.isForceCivicOption((CivicOptionTypes)eCivicOption);
}

int CyGame::getVoteOutcome(int /*VoteTypes*/ eIndex)
{
	return m_kGame.getVoteOutcome((VoteTypes) eIndex);
}

int CyGame::getReligionGameTurnFounded(int /*ReligionTypes*/ eIndex)
{
	return m_kGame.getReligionGameTurnFounded((ReligionTypes) eIndex);
}

bool CyGame::isReligionFounded(int /*ReligionTypes*/ eIndex)
{
	return m_kGame.isReligionFounded((ReligionTypes) eIndex);
}

bool CyGame::isReligionSlotTaken(int /*ReligionTypes*/ eIndex)
{
	return m_kGame.isReligionSlotTaken((ReligionTypes) eIndex);
}

int CyGame::getCorporationGameTurnFounded(int /*CorporationTypes*/ eIndex)
{
	return m_kGame.getCorporationGameTurnFounded((CorporationTypes) eIndex);
}

bool CyGame::isCorporationFounded(int /*CorporationTypes*/ eIndex)
{
	return m_kGame.isCorporationFounded((CorporationTypes) eIndex);
}

bool CyGame::isVotePassed(int /*VoteTypes*/ eIndex) const
{
	return m_kGame.isVotePassed((VoteTypes)eIndex);
}

bool CyGame::isVictoryValid(int /*VictoryTypes*/ eIndex)
{
	return m_kGame.isVictoryValid((VictoryTypes)eIndex);
}

// <!-- custom: Whether eTeam meets eVictory's conditions now, as CvGame::testVictory decides; the Launch button checks it beside canLaunch (CvDLLWidgetData::doLaunch), as canLaunch is a flag the team caches when its project counts change, while a mod's victory callback can refuse later.
// SASPilot's 'launch' needs the same check (Codex's review, 2026-11-29). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
bool CyGame::testVictory(int /*VictoryTypes*/ eVictory, int /*TeamTypes*/ eTeam)
{
	return m_kGame.testVictory((VictoryTypes)eVictory, (TeamTypes)eTeam);
}

bool CyGame::isSpecialUnitValid(int /*SpecialUnitTypes*/ eSpecialUnitType)
{
	return m_kGame.isSpecialUnitValid((SpecialUnitTypes)eSpecialUnitType);
}

void CyGame::makeSpecialUnitValid(int /*SpecialUnitTypes*/ eSpecialUnitType)
{
	m_kGame.makeSpecialUnitValid((SpecialUnitTypes) eSpecialUnitType);
}

bool CyGame::isSpecialBuildingValid(int /*SpecialBuildingTypes*/ eIndex)
{
	return m_kGame.isSpecialBuildingValid((SpecialBuildingTypes)eIndex);
}

void CyGame::makeSpecialBuildingValid(int /*SpecialBuildingTypes*/ eIndex)
{
	m_kGame.makeSpecialBuildingValid((SpecialBuildingTypes) eIndex);
}

bool CyGame::isNukesValid()
{
	return m_kGame.isNukesValid();
}

void CyGame::makeNukesValid(bool bValid)
{
	m_kGame.makeNukesValid(bValid);
}

bool CyGame::isInAdvancedStart()
{
	return m_kGame.isInAdvancedStart();
}

CyCity* CyGame::getHolyCity(int /*ReligionTypes*/ eIndex)
{
	return new CyCity(m_kGame.getHolyCity((ReligionTypes) eIndex));
}

void CyGame::setHolyCity(int /*ReligionTypes*/ eIndex, CyCity* pNewValue, bool bAnnounce)
{
	// <!-- custom: Old/new city identity queries serve editor history only; skip them outside the WorldBuilder context. (GPT-6.1-Sol) -->
	bool const bWorldBuilderEdit = m_kGame.isSASWorldBuilderScreenVisible() && !m_kGame.isInAdvancedStart();
	CvCity const* pOldCity = (bWorldBuilderEdit ? m_kGame.getHolyCity((ReligionTypes)eIndex) : NULL);
	m_kGame.setHolyCity((ReligionTypes) eIndex, pNewValue->getCity(), bAnnounce);
	CvCity const* pNewCity = (bWorldBuilderEdit ? m_kGame.getHolyCity((ReligionTypes)eIndex) : NULL);
	if (bWorldBuilderEdit && pOldCity != pNewCity)
	{
		char const* szReligion = (eIndex >= 0 && eIndex < GC.getNumReligionInfos() ? GC.getInfo((ReligionTypes)eIndex).getType() : "-");
		GC.getGame().recordSASWorldBuilderEdit(SAS_WORLD_CHANGES_HISTORY_CITY, "SET_HOLY_CITY", pNewCity == NULL ? -1 : pNewCity->getX(), pNewCity == NULL ? -1 : pNewCity->getY(), pNewCity == NULL ? NO_PLAYER : pNewCity->getOwner(), pNewCity == NULL ? -1 : pNewCity->getID(), "RELIGION", szReligion, pOldCity == NULL ? -1 : pOldCity->getID(), pNewCity == NULL ? -1 : pNewCity->getID());
	}
}

void CyGame::clearHolyCity(int /*ReligionTypes*/ eIndex)
{
	// <!-- custom: Old/new city identity queries serve editor history only; skip them outside the WorldBuilder context. (GPT-6.1-Sol) -->
	bool const bWorldBuilderEdit = m_kGame.isSASWorldBuilderScreenVisible() && !m_kGame.isInAdvancedStart();
	CvCity const* pOldCity = (bWorldBuilderEdit ? m_kGame.getHolyCity((ReligionTypes)eIndex) : NULL);
	m_kGame.setHolyCity((ReligionTypes) eIndex, NULL, false);
	if (bWorldBuilderEdit && pOldCity != NULL)
	{
		char const* szReligion = (eIndex >= 0 && eIndex < GC.getNumReligionInfos() ? GC.getInfo((ReligionTypes)eIndex).getType() : "-");
		GC.getGame().recordSASWorldBuilderEdit(SAS_WORLD_CHANGES_HISTORY_CITY, "CLEAR_HOLY_CITY", pOldCity->getX(), pOldCity->getY(), pOldCity->getOwner(), pOldCity->getID(), "RELIGION", szReligion, pOldCity->getID(), -1);
	}
}

CyCity* CyGame::getHeadquarters(int /*CorporationTypes*/ eIndex)
{
	return new CyCity(m_kGame.getHeadquarters((CorporationTypes) eIndex));
}

void CyGame::setHeadquarters(int /*CorporationTypes*/ eIndex, CyCity* pNewValue, bool bAnnounce)
{
	// <!-- custom: Old/new city identity queries serve editor history only; skip them outside the WorldBuilder context. (GPT-6.1-Sol) -->
	bool const bWorldBuilderEdit = m_kGame.isSASWorldBuilderScreenVisible() && !m_kGame.isInAdvancedStart();
	CvCity const* pOldCity = (bWorldBuilderEdit ? m_kGame.getHeadquarters((CorporationTypes)eIndex) : NULL);
	m_kGame.setHeadquarters((CorporationTypes) eIndex, pNewValue->getCity(), bAnnounce);
	CvCity const* pNewCity = (bWorldBuilderEdit ? m_kGame.getHeadquarters((CorporationTypes)eIndex) : NULL);
	if (bWorldBuilderEdit && pOldCity != pNewCity)
	{
		char const* szCorporation = (eIndex >= 0 && eIndex < GC.getNumCorporationInfos() ? GC.getInfo((CorporationTypes)eIndex).getType() : "-");
		GC.getGame().recordSASWorldBuilderEdit(SAS_WORLD_CHANGES_HISTORY_CITY, "SET_HEADQUARTERS", pNewCity == NULL ? -1 : pNewCity->getX(), pNewCity == NULL ? -1 : pNewCity->getY(), pNewCity == NULL ? NO_PLAYER : pNewCity->getOwner(), pNewCity == NULL ? -1 : pNewCity->getID(), "CORPORATION", szCorporation, pOldCity == NULL ? -1 : pOldCity->getID(), pNewCity == NULL ? -1 : pNewCity->getID());
	}
}

void CyGame::clearHeadquarters(int /*CorporationTypes*/ eIndex)
{
	// <!-- custom: Old/new city identity queries serve editor history only; skip them outside the WorldBuilder context. (GPT-6.1-Sol) -->
	bool const bWorldBuilderEdit = m_kGame.isSASWorldBuilderScreenVisible() && !m_kGame.isInAdvancedStart();
	CvCity const* pOldCity = (bWorldBuilderEdit ? m_kGame.getHeadquarters((CorporationTypes)eIndex) : NULL);
	m_kGame.setHeadquarters((CorporationTypes) eIndex, NULL, false);
	if (bWorldBuilderEdit && pOldCity != NULL)
	{
		char const* szCorporation = (eIndex >= 0 && eIndex < GC.getNumCorporationInfos() ? GC.getInfo((CorporationTypes)eIndex).getType() : "-");
		GC.getGame().recordSASWorldBuilderEdit(SAS_WORLD_CHANGES_HISTORY_CITY, "CLEAR_HEADQUARTERS", pOldCity->getX(), pOldCity->getY(), pOldCity->getOwner(), pOldCity->getID(), "CORPORATION", szCorporation, pOldCity->getID(), -1);
	}
}

int CyGame::getPlayerVote(int /*PlayerTypes*/ eOwnerIndex, int iVoteId)
{
	return m_kGame.getPlayerVote((PlayerTypes) eOwnerIndex, iVoteId);
}

std::string CyGame::getScriptData() const
{
	return m_kGame.getScriptData();
}

void CyGame::setScriptData(std::string szNewValue)
{
	bool const bWorldBuilderEdit = m_kGame.isSASWorldBuilderScreenVisible() && !m_kGame.isInAdvancedStart();
	std::string szOldScript;
	if (bWorldBuilderEdit) szOldScript = m_kGame.getScriptData();
	m_kGame.setScriptData(szNewValue);
	if (bWorldBuilderEdit && szOldScript != m_kGame.getScriptData())
	{
		GC.getGame().recordSASWorldBuilderEdit(SAS_WORLD_CHANGES_HISTORY_GAME, "SET_SCRIPT", -1, -1, NO_PLAYER, -1, "SCRIPT", "-", -1, -1, true, false, false);
	}
}

void CyGame::setName(TCHAR* szNewValue)
{
	bool const bWorldBuilderEdit = m_kGame.isSASWorldBuilderScreenVisible() && !m_kGame.isInAdvancedStart();
	CvWString szOldName;
	if (bWorldBuilderEdit) szOldName = m_kGame.getName();
	m_kGame.setName(szNewValue);
	if (bWorldBuilderEdit && szOldName != m_kGame.getName())
	{
		GC.getGame().recordSASWorldBuilderNameEdit(SAS_WORLD_CHANGES_HISTORY_GAME, -1, -1, NO_PLAYER, -1, szOldName, m_kGame.getName());
	}
}

std::wstring CyGame::getName()
{
	return m_kGame.getName();
}

int CyGame::getIndexAfterLastDeal()
{
	return m_kGame.getIndexAfterLastDeal();
}

int CyGame::getNumDeals()
{
	return m_kGame.getNumDeals();
}

CyDeal* CyGame::getDeal(int iID)
{
	return new CyDeal(m_kGame.getDeal(iID));
}

CyDeal* CyGame::addDeal()
{
	return new CyDeal(m_kGame.addDeal());
}

void CyGame::deleteDeal(int iID)
{
	m_kGame.deleteDeal(iID);
}

CvRandom& CyGame::getMapRand()
{
	return m_kGame.getMapRand();
}

int CyGame::getMapRandNum(int iNum, TCHAR* pszLog)
{
	return m_kGame.getMapRandNum(iNum, pszLog);
}

// <!-- custom: Return AdvCiv's serialized initial active player rather than the current active player; this remains stable across autoplay defeat/handoff and lets Fast Save use the original player's XML leader identity. (ChatGPT-5.6-Sol) -->
int /*PlayerTypes*/ CyGame::getInitialActivePlayer() const
{
	return m_kGame.getInitialActivePlayer();
}

// <!-- custom: Return the serialized initial map RNG seed without touching current RNG state; Python uses it as the stable map component of SAS fast-save filenames. (ChatGPT-5.6-Sol) -->
unsigned int CyGame::getInitialMapRandSeed() const
{
	return m_kGame.getInitialRandSeed().first;
}

// <!-- custom: Return the serialized initial sync RNG seed without touching current RNG state; Python uses it as the stable gameplay-lineage component of SAS fast-save filenames. (ChatGPT-5.6-Sol) -->
unsigned int CyGame::getInitialSyncRandSeed() const
{
	return m_kGame.getInitialRandSeed().second;
}

CvRandom& CyGame::getSorenRand()
{
	return m_kGame.getSorenRand();
}

int CyGame::getSorenRandNum(int iNum, TCHAR* pszLog)
{
	return m_kGame.getSorenRandNum(iNum, pszLog);
}

int CyGame::calculateSyncChecksum()
{
	return m_kGame.calculateSyncChecksum();
}

int CyGame::calculateOptionsChecksum()
{
	return m_kGame.calculateOptionsChecksum();
}

// JS - can't access protected member declared in class CvGame

bool CyGame::GetWorldBuilderMode() const				// remove once CvApp is exposed
{
	return gDLL->GetWorldBuilderMode();
}

bool CyGame::isPitbossHost() const				// remove once CvApp is exposed
{
	return gDLL->IsPitbossHost();
}

int CyGame::getCurrentLanguage() const				// remove once CvApp is exposed
{
	return gDLL->getCurrentLanguage();
}

void CyGame::setCurrentLanguage(int iNewLanguage)			// remove once CvApp is exposed
{
	gDLL->setCurrentLanguage(iNewLanguage);
}

int CyGame::getReplayMessageTurn(int i) const
{
	return m_kGame.getReplayMessageTurn(i);
}

ReplayMessageTypes CyGame::getReplayMessageType(int i) const
{
	return m_kGame.getReplayMessageType(i);
}

int CyGame::getReplayMessagePlotX(int i) const
{
	return m_kGame.getReplayMessagePlotX(i);
}

int CyGame::getReplayMessagePlotY(int i) const
{
	return m_kGame.getReplayMessagePlotY(i);
}

int CyGame::getReplayMessagePlayer(int i) const
{
	return m_kGame.getReplayMessagePlayer(i);
}

ColorTypes CyGame::getReplayMessageColor(int i) const
{
	return m_kGame.getReplayMessageColor(i);
}

std::wstring CyGame::getReplayMessageText(int i) const
{
	return m_kGame.getReplayMessageText(i);
}

uint CyGame::getNumReplayMessages() const
{
	return m_kGame.getNumReplayMessages();
}

CyReplayInfo* CyGame::getReplayInfo() const
{
	return new CyReplayInfo(m_kGame.getReplayInfo());
}

bool CyGame::hasSkippedSaveChecksum() const
{
	return m_kGame.hasSkippedSaveChecksum();
}

void CyGame::saveReplay(int iPlayer)
{
	m_kGame.saveReplay((PlayerTypes)iPlayer);
}

void CyGame::addPlayer(int eNewPlayer, int eLeader, int eCiv)
{
	m_kGame.addPlayer((PlayerTypes)eNewPlayer, (LeaderHeadTypes)eLeader, (CivilizationTypes)eCiv);
	/*  <advc.104r> Only relevant for mod-mods (e.g. Barbarian Civ, PlatyBuilder).
		Colonial vassals are handled by CvPlayer::splitEmpire instead. */
	if(getUWAI().isEnabled())
		getUWAI().processNewPlayerInGame((PlayerTypes)eNewPlayer); // </advc.104r>
}

// BETTER_BTS_AI_MOD, Debug, 8/1/08, jdog5000: START
void CyGame::changeHumanPlayer(int /*PlayerTypes*/ eNewHuman)
{
	m_kGame.changeHumanPlayer((PlayerTypes)eNewHuman);
} // BETTER_BTS_AI_MOD: END


int CyGame::getCultureThreshold(int eLevel)
{
	return m_kGame.getCultureThreshold((CultureLevelTypes) eLevel);
}

/*	<advc.enum> These three are preserved for compatibility in mods;
	they're deprecated in favor of homonymous CyMap functions. */
int CyGame::getPlotExtraYield(int iX, int iY, int eYield) // K-Mod
{
	CvPlot const* pPlot = GC.getMap().plot(iX, iY);
	if (pPlot == NULL)
		return 0;
	return GC.getMap().getPlotExtraYield(*pPlot, (YieldTypes)eYield);
}

void CyGame::setPlotExtraYield(int iX, int iY, int eYield, int iExtraYield)
{
	CvPlot* pPlot = GC.getMap().plot(iX, iY);
	if (pPlot == NULL)
		return;
	GC.getMap().setPlotExtraYield(*pPlot, (YieldTypes)eYield, iExtraYield);
}

void CyGame::changePlotExtraCost(int iX, int iY, int iCost)
{
	CvPlot* pPlot = GC.getMap().plot(iX, iY);
	if (pPlot == NULL)
		return;
	GC.getMap().changePlotExtraCost(*pPlot, iCost);
} // </advc.enum>

bool CyGame::isCivEverActive(int /*CivilizationTypes*/ eCivilization)
{
	return m_kGame.isCivEverActive((CivilizationTypes)eCivilization);
}

bool CyGame::isLeaderEverActive(int /*LeaderHeadTypes*/ eLeader)
{
	return m_kGame.isLeaderEverActive((LeaderHeadTypes)eLeader);
}

bool CyGame::isUnitEverActive(int /*UnitTypes*/ eUnit)
{
	return m_kGame.isUnitEverActive((UnitTypes)eUnit);
}

bool CyGame::isBuildingEverActive(int /*BuildingTypes*/ eBuilding)
{
	return m_kGame.isBuildingEverActive((BuildingTypes)eBuilding);
}

bool CyGame::isEventActive(int /*EventTriggerTypes*/ eTrigger)
{
	return m_kGame.isEventActive((EventTriggerTypes)eTrigger);
}

void CyGame::doControl(int iControl)
{
	m_kGame.doControl((ControlTypes) iControl);
}

// <!-- custom: One popup per line for SASPilot, tab-separated: HELD, DISPLAYED or QUEUED, type name, type number, data1, data2, data3, flags, option1, option2, Python button count, Python module, on-clicked callback, text.
// A delimited string keeps the binding to one call; tabs and line breaks inside the text become spaces.
// Held popups come first. (Claude code Fable 5.2 + Claude code Opus 5.5) -->
// <!-- custom: The second field is the held popup's ID, -1 for displayed and queued ones, which 'answer' takes. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
static void appendSASPilotPopupRow(CvWString& szOut, CvPopupInfo const& kInfo, wchar const* szState, int iId)
{
	CvWString szText = kInfo.getText();
	// <!-- custom: A vote's popup carries no text; the window shows the resolution from the triggered vote, so give that, such as who is to be elected or what is to be forced. (Claude code Opus 5.5) -->
	if (kInfo.getButtonPopupType() == BUTTONPOPUP_DIPLOVOTE && szText.empty())
	{
		VoteTriggeredData const* pVoteTriggered = GC.getGame().getVoteTriggered(kInfo.getData1());
		if (pVoteTriggered != NULL)
			szText = pVoteTriggered->kVoteOption.szText;
	}
	// <!-- custom: Likewise the resolutions a secretary may put to the vote, in the order of their buttons. (Claude code Opus 5.5) -->
	if (kInfo.getButtonPopupType() == BUTTONPOPUP_CHOOSEELECTION && szText.empty())
	{
		VoteSelectionData const* pSelection = GC.getGame().getVoteSelection(kInfo.getData1());
		for (size_t i = 0; pSelection != NULL && i < pSelection->aVoteOptions.size(); i++)
			szText += (i > 0 ? L" | " : L"") + pSelection->aVoteOptions[i].szText;
	}
	// <!-- custom: Likewise a random event's, whose story the window takes from the triggered event; found testing 'answer' on one (2026-12-03). (Claude code Opus 5.5) -->
	if (kInfo.getButtonPopupType() == BUTTONPOPUP_EVENT && szText.empty())
	{
		EventTriggeredData const* pEventTriggered = GET_PLAYER(GC.getGame().getActivePlayer()).getEventTriggered(kInfo.getData1());
		if (pEventTriggered != NULL)
			szText = pEventTriggered->m_szText;
	}
	for (size_t i = 0; i < szText.length(); i++)
	{
		if (szText[i] == L'\t' || szText[i] == L'\n' || szText[i] == L'\r')
			szText[i] = L' ';
	}
	// <!-- custom: The field before the text is the buttons a held popup can be answered with, as "id=NAME" joined by commas; empty for displayed and queued ones and for types 'answer' does not take. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
	std::string const szButtons = (iId < 0 ? std::string() : getSASPilotPopupButtons(kInfo));
	szOut += CvWString::format(L"%s\t%d\t%S\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%S\t%S\t%S\t%s\n", szState, iId, getSASButtonPopupTypeName(kInfo.getButtonPopupType()), (int)kInfo.getButtonPopupType(), kInfo.getData1(), kInfo.getData2(), kInfo.getData3(), kInfo.getFlags(), (int)kInfo.getOption1(), (int)kInfo.getOption2(), kInfo.getNumPythonButtons(), kInfo.getPythonModule().c_str(), kInfo.getOnClickedPythonCallback().c_str(), szButtons.c_str(), szText.c_str());
}

std::wstring CyGame::getSASPilotPopups()
{
	CvWString szOut;
	PlayerTypes const eActive = m_kGame.getActivePlayer();
	if (eActive == NO_PLAYER)
		return szOut;
	// <!-- custom: Take the holdable popups out of the queue, then drop held popups that no longer apply, as OnFocus would. (Claude code Opus 5.5) -->
	GET_PLAYER(eActive).takeSASPilotQueuedPopups();
	pruneSASPilotHeldPopups();
	for (int i = 0; i < getNumSASPilotHeldPopups(); i++)
		appendSASPilotPopupRow(szOut, getSASPilotHeldPopup(i), L"HELD", getSASPilotHeldPopupId(i));
	CvPopupQueue displayed;
	gDLL->UI().getDisplayedButtonPopups(displayed);
	for (CvPopupQueue::const_iterator it = displayed.begin(); it != displayed.end(); ++it)
		appendSASPilotPopupRow(szOut, **it, L"DISPLAYED", -1);
	CvPopupQueue const& kQueued = GET_PLAYER(eActive).getPopups();
	for (CvPopupQueue::const_iterator it = kQueued.begin(); it != kQueued.end(); ++it)
		appendSASPilotPopupRow(szOut, **it, L"QUEUED", -1);
	return szOut;
}

void CyGame::closeSASPilotPopups(int iButtonPopupType, int iData1)
{
	PlayerTypes const eActive = m_kGame.getActivePlayer();
	if (eActive != NO_PLAYER)
		GET_PLAYER(eActive).closeSASPilotPopups((ButtonPopupTypes)iButtonPopupType, iData1);
}

bool CyGame::answerSASPilotPopup(int iHeldId, int iButton, std::wstring szEditBox)
{
	PlayerTypes const eActive = m_kGame.getActivePlayer();
	if (eActive == NO_PLAYER)
		return false;
	return GET_PLAYER(eActive).answerSASPilotPopup(iHeldId, iButton, CvWString(szEditBox));
}

void CyGame::setSASPilotPopupsHeld(bool bHeld)
{
	::setSASPilotPopupsHeld(bHeld);
}

// <!-- custom: Apart from the WorldBuilder screen's own notice, which also tells the status file that the screen shows; here none does.
// Returns the value it replaces, so the caller can restore it. (Claude code Opus 5.5) -->
bool CyGame::setSASPilotWorldBuilderEdits(bool bRecorded)
{
	bool const bWas = m_kGame.isSASWorldBuilderScreenVisible();
	m_kGame.setSASWorldBuilderScreenVisible(bRecorded);
	return bWas;
}

// <!-- custom: The main menu's Regenerate Map without its confirmation, under the conditions its popup offers it.
// The WorldBuilder's own button is handled by the EXE, so Python had no way to press it. (Claude code Opus 5.5) -->
bool CyGame::regenerateSASPilotMap()
{
	if (m_kGame.getElapsedGameTurns() != 0 || m_kGame.isGameMultiPlayer() || m_kGame.isInAdvancedStart() || GC.getInitCore().getWBMapScript())
		return false;
	for (int i = 0; i < MAX_CIV_TEAMS; i++)
	{
		for (int j = i + 1; j < MAX_CIV_TEAMS; j++)
		{
			if (GET_TEAM((TeamTypes)i).isHasMet((TeamTypes)j))
				return false;
		}
	}
	m_kGame.regenerateMap();
	return true;
}

bool CyGame::isSASPilotPopupsHeld()
{
	return ::isSASPilotPopupsHeld();
}

// <!-- custom: Added for SASPilot's 'setup' at the main menu, where the Custom Game screen's choices live in CvInitCore: a click there writes them at once and Launch uses them, and CyGame.setOption, which writes them too, held in the launched game (2026-12-01).
// Each setter refuses once a game is set up, so a call can never change the rules of a game in play; the Python command refuses there too. (Claude code Opus 5.5) -->
// <!-- custom: Each also refuses an index out of range before writing anything, as Python is not the only caller a binding has: Codex's review found the slot setter passing any civilization ID on to GC.getInfo. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
int CyGame::getSASPilotSlotStatus(int iPlayer)
{
	if (iPlayer < 0 || iPlayer >= MAX_PLAYERS)
		return -1;
	return GC.getInitCore().getSlotStatus((PlayerTypes)iPlayer);
}

bool CyGame::setSASPilotSetupWorld(int iWorldSize, int iClimate, int iSeaLevel, int iEra, int iGameSpeed)
{
	if (GC.getGame().isFinalInitialized() || iWorldSize >= GC.getNumWorldInfos() || iClimate >= GC.getNumClimateInfos() || iSeaLevel >= GC.getNumSeaLevelInfos() || iEra >= GC.getNumEraInfos() || iGameSpeed >= GC.getNumGameSpeedInfos())
		return false;
	CvInitCore& kInitCore = GC.getInitCore();
	if (iWorldSize >= 0)
		kInitCore.setWorldSize((WorldSizeTypes)iWorldSize);
	if (iClimate >= 0)
		kInitCore.setClimate((ClimateTypes)iClimate);
	if (iSeaLevel >= 0)
		kInitCore.setSeaLevel((SeaLevelTypes)iSeaLevel);
	if (iEra >= 0)
		kInitCore.setEra((EraTypes)iEra);
	if (iGameSpeed >= 0)
		kInitCore.setGameSpeed((GameSpeedTypes)iGameSpeed);
	return true;
}

bool CyGame::setSASPilotSetupVictory(int iVictory, bool bValid)
{
	if (GC.getGame().isFinalInitialized() || iVictory < 0 || iVictory >= GC.getNumVictoryInfos())
		return false;
	GC.getInitCore().setVictory((VictoryTypes)iVictory, bValid);
	return true;
}

bool CyGame::setSASPilotSetupMapOption(int iOption, int iValue)
{
	// <!-- custom: The value's upper bound, the script's number of choices, lives in the map script, so SASPilot's command checks it there; the DLL refuses only what it can know. (Claude code Opus 5.5) -->
	if (GC.getGame().isFinalInitialized() || iOption < 0 || iOption >= GC.getInitCore().getNumCustomMapOptions() || iValue < 0)
		return false;
	GC.getInitCore().setCustomMapOption(iOption, (CustomMapOptionTypes)iValue);
	return true;
}

// <!-- custom: The map script, which Python could only read (CyMap.getMapScriptName): in the first try-to-win playtest (2026-12-05) Custom Game kept aDebugMap from an earlier game and 'start --map' did not change it.
// CvInitCore::setMapScriptName also refreshes the script's own options and Pangaea's flag, as the screen's dropdown does; the name is checked against the scripts on disk by SASPilot, as the DLL cannot list them. (Claude code Opus 5.5) -->
bool CyGame::setSASPilotSetupMapScript(std::wstring szName)
{
	if (GC.getGame().isFinalInitialized() || szName.empty())
		return false;
	GC.getInitCore().setMapScriptName(CvWString(szName));
	return true;
}

bool CyGame::setSASPilotSetupSlot(int iPlayer, int iCiv, int iLeader, int iTeam, int iHandicap)
{
	if (GC.getGame().isFinalInitialized() || iPlayer < 0 || iPlayer >= MAX_CIV_PLAYERS)
		return false;
	if (iCiv < -2 || iCiv >= GC.getNumCivilizationInfos() || iLeader < -2 || iLeader >= GC.getNumLeaderHeadInfos() || (iTeam != -2 && (iTeam < 0 || iTeam >= MAX_CIV_TEAMS)) || (iHandicap != -2 && (iHandicap < 0 || iHandicap >= GC.getNumHandicapInfos())))
		return false;
	CvInitCore& kInitCore = GC.getInitCore();
	PlayerTypes const ePlayer = (PlayerTypes)iPlayer;
	// <!-- custom: -2 keeps a value, as -1 is a real choice for the civilization and leader: Random, which the screen offers. (Claude code Opus 5.5) -->
	if (iCiv != -2)
		kInitCore.setCiv(ePlayer, (CivilizationTypes)iCiv);
	// <!-- custom: Through the plain setLeader, which writes this slot only: setLeaderExternal, used first, re-randomizes every slot's civilization and leader (advc.191) once it takes the last random leader while the random-choice flags of an earlier game still say so (Codex's review).
	// Those flags are left alone, as the EXE's random draws at Launch set them again (advc.190c). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if (iLeader != -2)
		kInitCore.setLeader(ePlayer, (LeaderHeadTypes)iLeader);
	if (iTeam != -2)
		kInitCore.setTeam(ePlayer, (TeamTypes)iTeam);
	if (iHandicap != -2)
		kInitCore.setHandicap(ePlayer, (HandicapTypes)iHandicap);
	return true;
}

bool CyGame::setSASPilotSetupSlotStatus(int iPlayer, int iStatus)
{
	if (GC.getGame().isFinalInitialized() || iPlayer < 0 || iPlayer >= MAX_CIV_PLAYERS || (iStatus != SS_COMPUTER && iStatus != SS_CLOSED))
		return false;
	CvInitCore& kInitCore = GC.getInitCore();
	PlayerTypes const ePlayer = (PlayerTypes)iPlayer;
	if (kInitCore.getSlotStatus(ePlayer) == SS_TAKEN)
		return false;
	kInitCore.setSlotStatus(ePlayer, (SlotStatus)iStatus);
	return true;
}

// <!-- custom: Each refuses outside a network game's setup: once a game is set up, as the other setup writes do, and outside a network game, where there is nobody to send to.
// Each also refuses another client's slot, so a guest cannot change or ready the host's; Codex's review asked for the check here as well as in Python.
// The bounds stay checked beside it, as with no active player yet both sides of the comparison would be NO_PLAYER (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
bool CyGame::sendSASPilotSetupSlot(int iPlayer)
{
	if (GC.getGame().isFinalInitialized() || !GC.getInitCore().getMultiplayer() || iPlayer < 0 || iPlayer >= MAX_CIV_PLAYERS || iPlayer != GC.getInitCore().getActivePlayer())
		return false;
	gDLL->sendPlayerInfo((PlayerTypes)iPlayer);
	return true;
}

bool CyGame::setSASPilotSetupReady(int iPlayer, bool bReady)
{
	// <!-- custom: A posted click ticked a guest's Ready box but not the host's, which took a real click that moves the pointer (2026-12-02); the box writes CvInitCore's ready flag, which this sets and sends instead. (Claude code Opus 5.5) -->
	if (GC.getGame().isFinalInitialized() || !GC.getInitCore().getMultiplayer() || iPlayer < 0 || iPlayer >= MAX_CIV_PLAYERS || iPlayer != GC.getInitCore().getActivePlayer())
		return false;
	GC.getInitCore().setReady((PlayerTypes)iPlayer, bReady);
	gDLL->sendPlayerInfo((PlayerTypes)iPlayer);
	return true;
}

// <!-- custom: The host's game settings reach each client when it joins, so SASPilot's setup writes them only on the host before anyone joins; Codex's review found that "no other slot taken" alone could also pass on a guest during its join, before the host's slot showed there.
// gDLL->isFMPMgrHost was not called anywhere in the DLL before; tested in a two-client LAN Staging Room. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
bool CyGame::isSASPilotNetworkHost()
{
	return GC.getInitCore().getMultiplayer() && gDLL->isFMPMgrHost();
}

// <!-- custom: Reads CvInitCore's names directly, because CyPlayer.getName goes through CvPlayer, which raised a C++ exception at the main menu, where no game is set up. (Claude code Opus 5.5) -->
std::wstring CyGame::getSASPilotSetupSlotName(int iPlayer, int iField)
{
	if (iPlayer < 0 || iPlayer >= MAX_CIV_PLAYERS)
		return L"";
	CvInitCore const& kInitCore = GC.getInitCore();
	PlayerTypes const ePlayer = (PlayerTypes)iPlayer;
	switch (iField)
	{
	case 0: return kInitCore.getLeaderName(ePlayer).GetCString();
	case 1: return kInitCore.getCivDescription(ePlayer).GetCString();
	case 2: return kInitCore.getCivShortDesc(ePlayer).GetCString();
	case 3: return kInitCore.getCivAdjective(ePlayer).GetCString();
	}
	return L"";
}

bool CyGame::setSASPilotSetupSlotName(int iPlayer, int iField, std::wstring szName)
{
	// <!-- custom: In a game, the active player's names too, as the Esc menu's Your Details sets them (CvDLLButtonPopup's BUTTONPOPUP_DETAILS): the setup's names, then sendPlayerInfo so the other players learn them.
	// Refused there at first, so an agent renamed itself by clicking the dialog's text box and OK by their pixels (2026-12-05). (Claude code Opus 5.5) -->
	if (iPlayer < 0 || iPlayer >= MAX_CIV_PLAYERS || iField < 0 || iField > 3)
		return false;
	bool const bInGame = GC.getGame().isFinalInitialized();
	if (bInGame && iPlayer != GC.getGame().getActivePlayer())
		return false;
	CvInitCore& kInitCore = GC.getInitCore();
	// <!-- custom: The dialog's limits too: MAX_PLAYERINFO_CHAR_COUNT characters per name, and in a public internet game no leader name, as launchDetailsPopup disables that box there (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if (szName.length() > MAX_PLAYERINFO_CHAR_COUNT)
		return false;
	if (bInGame && iField == 0 && kInitCore.getMultiplayer() && gDLL->isFMPMgrPublic())
		return false;
	PlayerTypes const ePlayer = (PlayerTypes)iPlayer;
	CvWString const szValue(szName);
	// <!-- custom: The name before the change, for GAME_RECORD_PLAYER_NAME_CHANGE, read only when SGR records and a game runs, as at setup GAME_RECORD_PLAYER_SETUP gives the names. (Claude code Opus 5.5) -->
	bool const bLogNameChange = (gGameRecordLogLevel >= 1 && bInGame);
	SASGameRecordPlayerNameField const eNameField = (SASGameRecordPlayerNameField)iField; // <!-- custom: iField follows the same Your Details order. (Claude code Opus 5.5) -->
	CvWString const szOldValue(bLogNameChange ? getSASGameRecordPlayerName(ePlayer, eNameField) : CvWString());
	switch (iField)
	{
	case 0: kInitCore.setLeaderName(ePlayer, szValue); break;
	case 1: kInitCore.setCivDescription(ePlayer, szValue); break;
	case 2: kInitCore.setCivShortDesc(ePlayer, szValue); break;
	case 3: kInitCore.setCivAdjective(ePlayer, szValue); break;
	}
	if (bInGame)
		gDLL->sendPlayerInfo(ePlayer);
	if (bLogNameChange) logSASGameRecordPlayerNameChange(ePlayer, "SASPILOT_YOURDETAILS", eNameField, szOldValue);
	return true;
}

// <!-- custom: The landmass as the team knows it: revealed land connected to the player's cities, or to its land units before the first city, diagonals included.
// Returns a dictionary of its plots with their facts as bits, so Python asks nothing per plot, then its unowned revealed shelf and the number of unrevealed neighbours (advc.300's rule, for the fog-busting reminder).
// Plots enter it in the order SASPilot's Python walk had, so ties between equal watch posts are settled as before. (Claude code Opus 5.5) -->
boost::python::tuple CyGame::getSASPilotLandmass(int iPlayer)
{
	enum { IMPASSABLE = 1, UNOWNED = 2, IN_SIGHT = 4, HIGH_GROUND = 8 }; // <!-- custom: Named in SASPilotCore.py too, as _LAND_... (Claude code Opus 5.5) -->
	boost::python::handle<> kPlots(PyDict_New());
	int iShelf = 0;
	int iUnrevealed = 0;
	if (iPlayer >= 0 && iPlayer < MAX_PLAYERS)
	{
		CvMap const& kMap = GC.getMap();
		CvPlayer const& kPlayer = GET_PLAYER((PlayerTypes)iPlayer);
		TeamTypes const eTeam = kPlayer.getTeam();
		std::vector<bool> abSeen(kMap.numPlots(), false);
		std::vector<bool> abShelf(kMap.numPlots(), false);
		std::vector<CvPlot*> apTodo;
		FOR_EACH_CITY(pCity, kPlayer)
			apTodo.push_back(pCity->plot());
		if (apTodo.empty())
		{
			FOR_EACH_UNIT(pUnit, kPlayer)
			{
				if (pUnit->getDomainType() == DOMAIN_LAND && pUnit->plot() != NULL && !pUnit->plot()->isWater()) // <!-- custom: A dying unit has no plot while Python hears of it (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
					apTodo.push_back(pUnit->plot());
			}
		}
		std::vector<CvPlot*> apLand;
		for (size_t i = 0; i < apTodo.size(); i++)
		{
			if (!abSeen[apTodo[i]->plotNum()])
			{
				abSeen[apTodo[i]->plotNum()] = true;
				apLand.push_back(apTodo[i]);
			}
		}
		while (!apTodo.empty())
		{
			CvPlot const& kPlot = *apTodo.back();
			apTodo.pop_back();
			for (int i = 0; i < NUM_DIRECTION_TYPES; i++)
			{
				CvPlot* pAdjacent = plotDirection(kPlot.getX(), kPlot.getY(), (DirectionTypes)i);
				if (pAdjacent == NULL || pAdjacent->isWater() || !pAdjacent->isRevealed(eTeam) || abSeen[pAdjacent->plotNum()])
					continue;
				abSeen[pAdjacent->plotNum()] = true;
				apLand.push_back(pAdjacent);
				apTodo.push_back(pAdjacent);
			}
		}
		TerrainTypes const eCoast = GC.getWATER_TERRAIN(true);
		for (size_t i = 0; i < apLand.size(); i++)
		{
			CvPlot const& kPlot = *apLand[i];
			int iFacts = 0;
			if (kPlot.isImpassable())
				iFacts |= IMPASSABLE;
			if (kPlot.getRevealedOwner(eTeam) == NO_PLAYER)
				iFacts |= UNOWNED;
			if (kPlot.isVisible(eTeam))
				iFacts |= IN_SIGHT;
			if (kPlot.isHills() || kPlot.isPeak())
				iFacts |= HIGH_GROUND;
			boost::python::handle<> kKey(Py_BuildValue("(ii)", kPlot.getX(), kPlot.getY()));
			boost::python::handle<> kFacts(PyInt_FromLong(iFacts));
			PyDict_SetItem(kPlots.get(), kKey.get(), kFacts.get());
			for (int j = 0; j < NUM_DIRECTION_TYPES; j++)
			{
				CvPlot const* pAdjacent = plotDirection(kPlot.getX(), kPlot.getY(), (DirectionTypes)j);
				if (pAdjacent == NULL)
					continue;
				if (!pAdjacent->isRevealed(eTeam))
				{
					iUnrevealed++;
					continue;
				}
				if (abShelf[pAdjacent->plotNum()] || pAdjacent->getTerrainType() != eCoast || pAdjacent->isImpassable() || pAdjacent->isLake() || pAdjacent->getRevealedOwner(eTeam) != NO_PLAYER || pAdjacent->getYield(YIELD_FOOD) <= 0)
					continue;
				abShelf[pAdjacent->plotNum()] = true;
				iShelf++;
			}
		}
	}
	return boost::python::make_tuple(boost::python::object(kPlots), iShelf, iUnrevealed);
}

// <!-- custom: The map's right-click menu on a plot, as the EXE gets it: CvGame::startFlyoutMenu builds it, so SASPilot lists the same items under the same rules, such as Select All, Wake All, Fortify All or Sleep All, Move To with its turns for the selected units, each of our units, and in our city its production, hurry and draft items.
// Each item is (kind, id, title), its kind a FlyoutTypes; a heading such as "Change Production" has NO_FLYOUT. (Claude code Opus 5.5) -->
boost::python::tuple CyGame::getSASPilotFlyout(int iX, int iY)
{
	boost::python::list kItems;
	CvPlot const* pPlot = GC.getMap().plot(iX, iY);
	if (pPlot != NULL)
	{
		std::vector<CvFlyoutMenuData> aItems;
		m_kGame.startFlyoutMenu(pPlot, aItems);
		for (size_t i = 0; i < aItems.size(); i++)
			kItems.append(boost::python::make_tuple((int)aItems[i].m_eFlyout, aItems[i].m_iID, std::wstring(aItems[i].m_strTitle.GetCString())));
	}
	return boost::python::tuple(kItems);
}

// <!-- custom: Applies one item through CvGame::applyFlyoutMenu, as a click on it does, so its orders go out as the window's do, as net messages in a network game.
// The menu is built again here and the item must still have the kind and id SASPilot listed, so a menu that changed between the two requests, such as a unit that moved, applies nothing. (Claude code Opus 5.5) -->
bool CyGame::applySASPilotFlyout(int iX, int iY, int iItem, int iFlyout, int iID)
{
	CvPlot const* pPlot = GC.getMap().plot(iX, iY);
	if (pPlot == NULL)
		return false;
	std::vector<CvFlyoutMenuData> aItems;
	m_kGame.startFlyoutMenu(pPlot, aItems);
	if (iItem < 0 || iItem >= (int)aItems.size() || aItems[iItem].m_eFlyout == NO_FLYOUT || (int)aItems[iItem].m_eFlyout != iFlyout || aItems[iItem].m_iID != iID)
		return false;
	m_kGame.applyFlyoutMenu(aItems[iItem]);
	return true;
}

std::string CyGame::getSASPilotPlotsJson(int iX, int iY, int iRadius, int iFogTeam)
{
	return ::getSASPilotPlotsJson(iX, iY, iRadius, iFogTeam);
}

std::string CyGame::getSASPilotTradeItemsJson(int iGiver, int iReceiver, int iKindOnly)
{
	return ::getSASPilotTradeItemsJson(iGiver, iReceiver, iKindOnly);
}

std::string CyGame::getSASPilotEspionageJson(int iPlayer, int iUnit)
{
	return ::getSASPilotEspionageJson(iPlayer, iUnit);
}

std::string CyGame::getSASPilotCityBuildsJson(int iPlayer, int iCity)
{
	return ::getSASPilotCityBuildsJson(iPlayer, iCity);
}

std::string CyGame::getSASPilotBuildHealthJson(int iPlayer, int iX, int iY, int iBuild)
{
	return ::getSASPilotBuildHealthJson(iPlayer, iX, iY, iBuild);
}

std::string CyGame::getSASPilotUnitsJson(int iPlayer, int iFogTeam)
{
	return ::getSASPilotUnitsJson(iPlayer, iFogTeam);
}

std::string CyGame::getSASPilotPathJson(int iPlayer, int iUnit, int iX, int iY, int iFlags)
{
	return ::getSASPilotPathJson(iPlayer, iUnit, iX, iY, iFlags);
}

std::string CyGame::getSASPilotMessagesJson(int iPlayer, int iSinceTurn)
{
	return ::getSASPilotMessagesJson(iPlayer, iSinceTurn);
}

std::string CyGame::getSASPilotCitySitesJson(int iPlayer, int iUnit)
{
	return ::getSASPilotCitySitesJson(iPlayer, iUnit);
}

// <!-- custom: For SASPilot's 'city detail=conditions'; see CvGameInterface.cpp. (Claude code Opus 5.5) -->
std::string CyGame::getSASPilotCityConditionsJson(int iPlayer, int iCity)
{
	return ::getSASPilotCityConditionsJson(iPlayer, iCity);
}

// <!-- custom: For SASPilot's 'finance detail=sources'; see CvGameInterface.cpp. (Claude code Opus 5.5) -->
std::string CyGame::getSASPilotFinanceJson(int iPlayer)
{
	return ::getSASPilotFinanceJson(iPlayer);
}

// <!-- custom: For SASPilot's 'finance detail=sources'; see CvGameInterface.cpp. (Claude code Opus 5.5) -->
std::string CyGame::getSASPilotTradeJson(int iPlayer, int iWithPlayer)
{
	return ::getSASPilotTradeJson(iPlayer, iWithPlayer);
}

std::string CyGame::proposeSASPilotDeal(int iPlayer, int iOther, std::string szWeGive, std::string szTheyGive)
{
	return ::proposeSASPilotDeal(iPlayer, iOther, szWeGive, szTheyGive);
}

std::string CyGame::getSASPilotTable(int iOther)
{
	return ::getSASPilotTable(iOther);
}

bool CyGame::openSASPilotAILine(int iPlayer, int iOther, int iLine, int iData, std::string szWeGive, std::string szTheyGive)
{
	return ::openSASPilotAILine(iPlayer, iOther, iLine, iData, szWeGive, szTheyGive);
}

bool CyGame::tableSASPilotDeal(int iPlayer, int iOther, std::string szWeGive, std::string szTheyGive)
{
	return ::tableSASPilotDeal(iPlayer, iOther, szWeGive, szTheyGive);
}

std::string CyGame::joinSASPilotGroup(int iPlayer, int iUnit, int iHeadUnit)
{
	return ::joinSASPilotGroup(iPlayer, iUnit, iHeadUnit);
}

bool CyGame::dropSASPilotPopup(int iHeldId, int iButtonPopupType, int iData1, int iData3, std::wstring szText)
{
	PlayerTypes const eActive = m_kGame.getActivePlayer();
	if (eActive == NO_PLAYER || iButtonPopupType < 0 || iButtonPopupType >= NUM_BUTTONPOPUP_TYPES)
		return false;
	return GET_PLAYER(eActive).dropSASPilotPopup(iHeldId, (ButtonPopupTypes)iButtonPopupType, iData1, iData3, CvWString(szText));
}

bool CyGame::chooseSASPilotFreeTech(int iTech, int iHeldId)
{
	return ::chooseSASPilotFreeTech(iTech, iHeldId);
}

// <!-- custom: The active player's isChoosingFreeTech, which Python has no getter for.
// After 'freetech' took a chooser on display, the chooser stayed in the window offering every tech, as the DLL cannot close a displayed popup, so 'todo' kept listing a free tech as owed (2026-11-13); the count the game itself checks says whether one is. (Claude code Opus 5.5) -->
bool CyGame::isSASPilotChoosingFreeTech()
{
	PlayerTypes const eActive = m_kGame.getActivePlayer();
	return (eActive != NO_PLAYER && GET_PLAYER(eActive).isChoosingFreeTech());
}
// <!-- custom: A click on a typed widget (pedia links, the slider buttons, a city's build buttons and the like) reaches CvDLLWidgetData::executeAction from the EXE, which Python cannot call; SASPilotUI's 'uipress' needs it to click such widgets by name.
// A widget type outside the enum is refused rather than indexed.
// bAlt runs executeAltAction, a right click's action, such as the K-Mod slider buttons' jump to min or max. (Claude code Opus 5.5) -->
bool CyGame::executeSASPilotWidget(int iWidgetType, int iData1, int iData2, bool bOption, bool bAlt)
{
	if (iWidgetType < 0 || iWidgetType >= NUM_WIDGET_TYPES)
		return false;
	CvWidgetDataStruct widgetData(iData1, iData2, bOption, (WidgetTypes)iWidgetType);
	if (bAlt)
		return CvDLLWidgetData::getInstance().executeAltAction(widgetData);
	return CvDLLWidgetData::getInstance().executeAction(widgetData);
}
// <!-- custom: The hover text the window shows for a typed widget comes from CvDLLWidgetData::parseHelp, which the EXE calls on hover and Python cannot; SASPilotUI's 'uihover' reads it, so an agent sees the tooltip a player sees. (Claude code Opus 5.5) -->
std::wstring CyGame::getSASPilotWidgetHelp(int iWidgetType, int iData1, int iData2, bool bOption)
{
	if (iWidgetType < 0 || iWidgetType >= NUM_WIDGET_TYPES)
		return L"";
	// <!-- custom: Codex's review found two hazards in a tooltip asked outside a real hover: the city tooltips dereference GET_PLAYER(iData1).getCity(iData2) unchecked, so a recorded cell for a city since lost would crash, and the scoreboard tooltips set the active player's scoreboard expanded (advc.085).
	// So the city is checked first, and parseHelp skips the expansion during this query (CvDLLWidgetData::m_bSASPilotHelpQuery): putting the flag back afterwards, the first fix, still restarted its timers (Codex's next review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if (iWidgetType == WIDGET_ZOOM_CITY || iWidgetType == WIDGET_EXAMINE_CITY)
	{
		if (iData1 < 0 || iData1 >= MAX_PLAYERS || GET_PLAYER((PlayerTypes)iData1).getCity(iData2) == NULL)
			return L"";
	}
	CvWidgetDataStruct widgetData(iData1, iData2, bOption, (WidgetTypes)iWidgetType);
	CvWStringBuffer szBuffer;
	CvDLLWidgetData::m_bSASPilotHelpQuery = true;
	CvDLLWidgetData::getInstance().parseHelp(szBuffer, widgetData);
	CvDLLWidgetData::m_bSASPilotHelpQuery = false;
	return szBuffer.getCString();
}
// advc.095:
void CyGame::setCityBarWidth(bool bWide)
{
	m_kGame.setCityBarWidth(bWide);
}
// advc.092c:
void CyGame::setHelpTextAreaWidth(float fWidth)
{
	m_kGame.setHelpTextAreaWidth(fWidth);
}
// BULL - AutoSave:
void CyGame::saveGame(std::string szFileName)
{
	// <advc> The BULL code had instead cast szFileName to a CvString&
	static CvString szTmp;
	szTmp = szFileName; // </advc>
	gDLL->getEngineIFace()->SaveGame(szTmp, SAVEGAME_NORMAL);
}
// advc.104:
bool CyGame::useKModAI()
{
	return !getUWAI().isEnabled();
}
// advc.300:
int CyGame::getBarbarianStartTurn()
{
	return m_kGame.getBarbarianStartTurn();
}
// advc.250b:
std::wstring CyGame::SPaHPointsForSettingsScreen()
{
	std::wstring* r = m_kGame.startPointsAsHandicap().forSettingsScreen();
	if(r == NULL)
		return L"";
	return *r;
}
// advc.250:
int CyGame::getDifficultyForEndScore()
{
	return m_kGame.getDifficultyForEndScore();
}
// <advc.703>
int CyGame::getMaxChapters()
{
	return m_kGame.getRiseFall().getMaxChapters();
}
int CyGame::getCurrentChapter()
{
	return m_kGame.getRiseFall().getCurrentChapter();
}
int CyGame::getChapterStart(int chapter)
{
	return m_kGame.getRiseFall().getChapter(chapter).getStartTurn();
}
int CyGame::getChapterEnd(int chapter)
{
	return m_kGame.getRiseFall().getChapter(chapter).getEndTurn();
}
int CyGame::getChapterScore(int chapter)
{
	return m_kGame.getRiseFall().getChapter(chapter).computeScore();
}
int CyGame::getChapterScoreTurn(int chapter)
{
	return m_kGame.getRiseFall().getChapter(chapter).getScoreTurn();
}
int CyGame::getChapterCiv(int chapter)
{
	return m_kGame.getRiseFall().getChapter(chapter).getCiv();
}
std::wstring CyGame::chapterScoreBreakdown()
{
	std::wstring* r = m_kGame.getRiseFall().chapterScoreBreakdown();
	if(r == NULL)
		return L"";
	return *r;
}
std::wstring CyGame::riseScoreBreakdown()
{
	std::wstring* r = m_kGame.getRiseFall().riseScoreBreakdown();
	if(r == NULL)
		return L"";
	return *r;
} // </advc.703>
// <advc.706>
bool CyGame::isRFInterlude()
{
	return (m_kGame.isOption(GAMEOPTION_RISE_FALL) &&
			m_kGame.getRiseFall().getInterludeCountdown() >= 0);
}
bool CyGame::isRFBlockPopups()
{
	return (m_kGame.isOption(GAMEOPTION_RISE_FALL) &&
			m_kGame.getRiseFall().isBlockPopups());
} // </advc.706>
// advc.004m:
void CyGame::reportCurrentLayer(int iLayer)
{
	m_kGame.reportCurrentLayer((GlobeLayerTypes)iLayer);
}
// advc.190c:
bool CyGame::isCivLeaderSetupKnown()
{
	return GC.getInitCore().isCivLeaderSetupKnown();
}
// advc.052:
bool CyGame::isScenario()
{
	return m_kGame.isScenario();
}
