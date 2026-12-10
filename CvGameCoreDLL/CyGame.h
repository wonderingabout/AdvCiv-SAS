#pragma once

#ifndef CyGame_h
#define CyGame_h

// Python wrapper class for CvGame
// SINGLETON

class CvGame;
class CvGameAI;
class CyCity;
class CvRandom;
class CyDeal;
class CyReplayInfo;
class CyPlot;

class CyGame
{
public:
	CyGame(CvGame& kGame) : m_kGame(kGame) {} // Call from C++
	/*CyGame(CvGameAI const& kGame);
	CvGame const& getGame() { return m_kGame;	}*/ // advc: unused
	CyGame() : m_kGame(GC.getGame()) {}
	bool isNone() { return /*(m_pGame==NULL)*/ false; } // advc: Initialization is guaranteed

	void updateScore(bool bForce);
	void cycleCities(bool bForward, bool bAdd);
	void cycleSelectionGroups(bool bClear, bool bForward, bool bWorkers);
	bool cyclePlotUnits(CyPlot* pPlot, bool bForward, bool bAuto, int iCount);
	CyUnit* getNextUnitInCycle(bool bForward, bool bWorkers); // advc.154

	void selectionListMove(CyPlot* pPlot, bool bAlt, bool bShift, bool bCtrl);
	void selectionListGameNetMessage(int eMessage, int iData2, int iData3, int iData4, int iFlags, bool bAlt, bool bShift);
	void selectedCitiesGameNetMessage(int eMessage, int iData2, int iData3, int iData4, bool bOption, bool bAlt, bool bShift, bool bCtrl);
	void cityPushOrder(CyCity* pCity, OrderTypes eOrder, int iData, bool bAlt, bool bShift, bool bCtrl);

	int getSymbolID(int iSymbol);

	int getProductionPerPopulation(int /*HurryTypes*/ eHurry);

	int getAdjustedPopulationPercent(int /*VictoryTypes*/ eVictory);
	int getAdjustedLandPercent(int /* VictoryTypes*/ eVictory);
	bool isDiploVictoryValid(); // advc.178
	bool isTeamVote(int /*VoteTypes*/ eVote) const;
	bool isChooseElection(int /*VoteTypes*/ eVote) const;
	bool isTeamVoteEligible(int /*TeamTypes*/ eTeam, int /*VoteSourceTypes*/ eVoteSource) const;
	int countPossibleVote(int /*VoteTypes*/ eVote, int /*VoteSourceTypes*/ eVoteSource) const;
	int getVoteRequired(int /*VoteTypes*/ eVote, int /*VoteSourceTypes*/ eVoteSource) const;
	int getSecretaryGeneral(int /*VoteSourceTypes*/ eVoteSource) const;
	bool canHaveSecretaryGeneral(int /*VoteSourceTypes*/ eVoteSource) const;
	int getVoteSourceReligion(int /*VoteSourceTypes*/ eVoteSource) const;
	void setVoteSourceReligion(int /*VoteSourceTypes*/ eVoteSource, int /*ReligionTypes*/ eReligion, bool bAnnounce);

	int countCivPlayersAlive();
	int countCivPlayersEverAlive();
	int countCivTeamsAlive();
	int countCivTeamsEverAlive();
	int countHumanPlayersAlive();

	int countTotalCivPower();
	int countTotalNukeUnits();
	int countKnownTechNumTeams(int /*TechTypes*/ eTech);
	int getNumFreeBonuses(int /*BuildingTypes*/ eBuilding);

	int countReligionLevels(int /*ReligionTypes*/ eReligion);
	int calculateReligionPercent(int /* ReligionTypes*/ eReligion);
	int countCorporationLevels(int /*CorporationTypes*/ eCorporation);

	int goldenAgeLength();
	int victoryDelay(int /*VictoryTypes*/ eVictory);
	int getImprovementUpgradeTime(int /* ImprovementTypes*/ eImprovement);
	bool canTrainNukes();

	int /* EraTypes */ getCurrentEra();

	int getActiveTeam();
	int /* CivilizationTypes */ getActiveCivilizationType();
	bool isNetworkMultiPlayer();
	bool isGameMultiPlayer();
	bool isTeamGame();

	bool isModem();
	void setModem(bool bModem);

	void reviveActivePlayer();

	int getNumHumanPlayers();
	int getGameTurn();
	void setGameTurn(int iNewValue);
	int getTurnYear(int iGameTurn);
	int getGameTurnYear();

	int getElapsedGameTurns();
	// <!-- custom: Use a Unicode root instead of narrow text and return checkpoint success instead of void; Python can preserve non-ASCII paths and detect failed live-inspection output. (GPT-6.1-Sol) -->
	void setSASDiagnosticLogRoot(std::wstring szRootDirectory);
	bool flushSASDiagnosticLogs();
	// <!-- custom: A replay message from Python, visible only to iPlayer's team, so a screen that only that team saw, such as the Greatest Civilizations, is kept in the save and listed on that team's Timeline. (Claude code Opus 5.5) -->
	void addSASTeamReplayMessage(int iPlayer, std::wstring szText);
	// <!-- custom: Bridge screen show/hide through one cached native gate before inspecting editor/Advanced Start state; native code orders mode and visibility observations for either EXE callback ordering. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	void updateSASRuntimeStatusWorldBuilderScreen(bool bVisible);
	void beginSASWorldBuilderBulkEdit();
	void endSASWorldBuilderBulkReveal(int eTeam, bool bReveal, bool bCompleted);
	// <!-- custom: Expose the cached native gate so Python can avoid diagnostic-only UI queries while recording is disabled. (GPT-6.1-Sol) -->
	bool isSASRuntimeStatusRecordingEnabled() const;
	// <!-- custom: Rare Python lifecycle/screen callbacks pass only already-observed primitives; native runtime helpers own default-off gating, deduplication and publication. (ChatGPT-5.6-Sol) -->
	void updateSASRuntimeStatusMainMenuState(bool bInMainMenu);
	void updateSASRuntimeStatusPreGameStart();
	void updateSASRuntimeStatusCivilopedia(bool bVisible, bool bInMainMenu);
	// <!-- custom: New lifecycle bridge records diagnostic settings after Python GameStart/OnLoad handlers finalize Autolog; it gathers no data when SASGameRecord is disabled. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	void logSASGameRecordDiagnosticContext(int iRenderQualityLevel, int iAntiAliasingIndex, int iAntiAliasingSamples, int iGlobeViewRenderLevel, int iMovieQualityLevel);
	// <!-- custom: Session-configuration timeline bridge plus level-2+ native runtime-view snapshot and internal active-INI resolver; caller-side gates avoid Python collection work when SASGameRecord is disabled. (ChatGPT-5.6-Sol + GPT-6.1-Sol) -->
	void logSASGameRecordSessionSettings(std::string szEvent, std::string szReason, std::string szSource, std::string szGroup, int iCount, std::string szValues);
	// <!-- custom: Added in SGR223, replacing the CHANGE use of the two bindings above, whose values= packed the changes as KEY=old>new: Python passes a flat key, before, after list and the recorder writes a row per change. (Claude code Opus 5.5) -->
	void logSASGameRecordSessionSettingChanges(std::string szReason, std::string szSource, std::string szGroup, boost::python::list& kFlatChanges);
	void logSASGameRecordInterfaceStateChanges(std::string szComponent, std::string szReason, boost::python::list& kFlatChanges);
	// <!-- custom: The recorder's effective level, 0 while SAS_SGR_LOG_ON is 0, so Python gates on the same value as the DLL rather than reading SAS_SGR_LOG itself, which alone no longer turns the record on or off. See SASGameRecord revision 214 (SGR214). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	int getSASGameRecordLogLevel() const;
	void logSASGameRecordRuntimeViewStateSnapshot(std::string szReason);
	// <!-- custom: Revision 151 bridges Python-owned screen/navigation and local interface state into the native recorder without exposing a generic arbitrary-log-string API.
	// Callers still pre-gate level 2+. (ChatGPT-5.6-Sol) -->
	// <!-- custom: szTab added, the tab's key in CvScreenEnums.ADVISOR_TABS or "-", passed on to the row's tab= field (SGR221). (Claude code Opus 5.5) -->
	void logSASGameRecordScreenAction(std::string szScreen, std::string szAction, int iPrimary, int iSecondary, std::string szTab);
	void logSASGameRecordInterfaceState(std::string szComponent, std::string szEvent, std::string szReason, int iCount, std::string szValues);
	// <!-- custom: Map annotations are free-form user text owned by the EXE, so use a dedicated bridge with fixed metadata and an explicit content-withheld flag rather than the generic interface-state serializer. (ChatGPT-5.6-Sol) -->
	void logSASGameRecordMapAnnotationSummary(std::string szEvent, std::string szReason, int iTotal, int iVisible, int iHidden, int iAdded, int iEdited, int iRemoved, bool bContentWithheld);
	void logSASGameRecordMapAnnotation(std::string szEvent, std::string szReason, int iOwnerPlayer, int iX, int iY, bool bHidden, std::string szOldCaption, std::string szNewCaption, bool bContentWithheld);
	// <!-- custom: Narrow DotMap bridge passes only persisted scalar marker state; color type/channels are resolved natively from the current XML ID. (ChatGPT-5.6-Sol) -->
	void logSASGameRecordDotMapSummary(std::string szEvent, std::string szReason, int iTotal, bool bOverlayVisible, int iAdded, int iEdited, int iRemoved);
	void logSASGameRecordDotMapMarker(std::string szEvent, std::string szReason, int iOwnerPlayer, int iX, int iY, int iOldColor, int iOldLayer, int iNewColor, int iNewLayer);
	// <!-- custom: SASGameRecord rows for a Greatest Civilizations ranking; CvTopCivs.py pre-gates at level 1, and these check it again as a backstop. (Claude code Opus 5.5) -->
	void logSASGameRecordTopCivs(std::string szCategory, std::wstring szHistorian, int iListed, int iRanked, int iUnknownListed, bool bShown);
	void logSASGameRecordTopCivsRank(std::string szCategory, int iRank, int iPlayer, int iValue, bool bListed, bool bKnown);
	std::string getSASGameRecordIniFileArgument() const;
	// <!-- custom: Python diplomacy bridge for the exact package of AI ordinary offers rejected by a human.
	// Raw item/data pairs are converted and logged only at SASGameRecord level 2+. (ChatGPT-5.6-Sol) -->
	void logSASGameRecordRejectedAIOffer(int iProposer, int iResponder, boost::python::list& kProposerGives, boost::python::list& kResponderGives);
	// <!-- custom: One-shot SASFastSave provenance bridge; Python already knows the exact chosen basename while CvGame::write owns the persisted checkpoint. (ChatGPT-5.6-Sol) -->
	void setSASFastSaveContext(std::string szReason, std::string szOriginalBasename);
	void clearSASFastSaveContext();
	// <!-- custom: Expose persisted game-source history separately from current runtime source details so later Victory/Sevopedia UI can show creation and transition revisions. (ChatGPT-5.6-Sol) -->
	int getNumSASVersionHistoryEntries() const;
	int getSASVersionHistoryTurn(int iIndex) const;
	std::string getSASVersionHistoryVersion(int iIndex) const;
	std::string getSASVersionHistoryCommitHash(int iIndex) const;
	int getSASVersionHistoryDirtyState(int iIndex) const;
	// <!-- custom: Expose the ordered save-owned Advanced Start / WorldBuilder history read-only to World Advisor.
	// Controlled tokens/numeric context survive reload independently of SGR; free-form editor content is never stored. (ChatGPT-5.6-Sol) -->
	int getNumSASWorldChangesHistoryEntries() const;
	// <!-- custom: Each completed project's team, player, city and date, for the Info Screen. See KI#1017.3. (Claude code Opus 5.5) -->
	int getNumSASProjectCompletions() const;
	int getSASProjectCompletionProject(int iIndex) const;
	int getSASProjectCompletionTeam(int iIndex) const;
	int getSASProjectCompletionPlayer(int iIndex) const;
	int getSASProjectCompletionCityId(int iIndex) const;
	int getSASProjectCompletionTurn(int iIndex) const;
	int getSASProjectCompletionYear(int iIndex) const;
	int getSASProjectCompletionSlot(int iIndex) const;
	int getSASProjectCompletionRemovedTurn(int iIndex) const;
	int getSASProjectCompletionX(int iIndex) const;
	int getSASProjectCompletionY(int iIndex) const;
	std::wstring getSASProjectCompletionCityName(int iIndex) const;
	int getSASWorldChangesHistorySource(int iIndex) const;
	std::string getSASWorldChangesHistorySourceName(int iIndex) const;
	int getSASWorldChangesHistoryCategory(int iIndex) const;
	std::string getSASWorldChangesHistoryCategoryName(int iIndex) const;
	int getSASWorldChangesHistoryActor(int iIndex) const;
	int getSASWorldChangesHistoryActorTeam(int iIndex) const;
	int getSASWorldChangesHistoryTargetPlayer(int iIndex) const;
	int getSASWorldChangesHistoryTargetTeam(int iIndex) const;
	int getSASWorldChangesHistoryTurn(int iIndex) const;
	int getSASWorldChangesHistoryYear(int iIndex) const;
	int getSASWorldChangesHistoryElapsedTurn(int iIndex) const;
	int getSASWorldChangesHistoryVersionIndex(int iIndex) const;
	int getSASWorldChangesHistoryX(int iIndex) const;
	int getSASWorldChangesHistoryY(int iIndex) const;
	int getSASWorldChangesHistoryCityId(int iIndex) const;
	int getSASWorldChangesHistoryObjectId(int iIndex) const;
	int getSASWorldChangesHistoryRequestedDataId(int iIndex) const;
	int getSASWorldChangesHistoryResolvedDataId(int iIndex) const;
	std::string getSASWorldChangesHistoryAction(int iIndex) const;
	std::string getSASWorldChangesHistoryOperation(int iIndex) const;
	std::string getSASWorldChangesHistoryTargetKind(int iIndex) const;
	std::string getSASWorldChangesHistoryTarget(int iIndex) const;
	std::string getSASWorldChangesHistorySubject(int iIndex) const;
	bool getSASWorldChangesHistoryOldValueValid(int iIndex) const;
	int getSASWorldChangesHistoryOldValue(int iIndex) const;
	bool getSASWorldChangesHistoryNewValueValid(int iIndex) const;
	int getSASWorldChangesHistoryNewValue(int iIndex) const;
	bool getSASWorldChangesHistoryContentWithheld(int iIndex) const;
	int getSASWorldChangesHistoryQuotedCost(int iIndex) const;
	int getSASWorldChangesHistoryPointsBefore(int iIndex) const;
	int getSASWorldChangesHistoryPointsAfter(int iIndex) const;
	int getSASWorldChangesHistoryGoldBefore(int iIndex) const;
	int getSASWorldChangesHistoryGoldAfter(int iIndex) const;
	int getMaxTurns() const;
	void setMaxTurns(int iNewValue);
	void changeMaxTurns(int iChange);
	int getMaxCityElimination() const;
	void setMaxCityElimination(int iNewValue);
	int getNumAdvancedStartPoints() const;
	void setNumAdvancedStartPoints(int iNewValue);
	int getStartTurn() const;
	int getStartYear() const;
	void setStartYear(int iNewValue);
	int getEstimateEndTurn() const;
	void setEstimateEndTurn(int iNewValue);
	int getTurnSlice() const;
	int getMinutesPlayed() const;
	int getTargetScore() const;
	void setTargetScore(int iNewValue);

	int getNumGameTurnActive();
	int countNumHumanGameTurnActive();
	int getNumCities();
	int getNumCivCities();
	int getTotalPopulation();

	int getTradeRoutes() const;
	void changeTradeRoutes(int iChange);
	int getFreeTradeCount() const;
	bool isFreeTrade() const;
	void changeFreeTradeCount(int iChange);
	int getNoNukesCount() const;
	bool isNoNukes() const;
	void changeNoNukesCount(int iChange);
	int getSecretaryGeneralTimer(int iVoteSource) const;
	int getVoteTimer(int iVoteSource) const;
	int getNukesExploded() const;
	void changeNukesExploded(int iChange);

	int getMaxPopulation() const;
	int getMaxLand() const;
	int getMaxTech() const;
	int getMaxWonders() const;
	int getInitPopulation() const;
	int getInitLand() const;
	int getInitTech() const;
	int getInitWonders() const;

	int getAIAutoPlay() const;
	void setAIAutoPlay(int iNewValue);
	// <!-- custom: Added for the Python AI Auto Play controller to report an explicit completion cause to the DLL/game record. See KI#203. (GPT-5.6-Sol) -->
	void endAIAutoPlay(int iEndCause);

	int getGlobalWarmingIndex() const;	// K-Mod
	int getGlobalWarmingChances() const;	// K-Mod
	int getGwEventTally() const;		// K-Mod
	int calculateGlobalPollution() const; // K-Mod
	int calculateGwLandDefence(int /* PlayerTypes */ ePlayer) const; // K-Mod
	int calculateGwSustainabilityThreshold(int /* PlayerTypes */ ePlayer) const; // K-Mod
	int calculateGwSeverityRating() const;

	bool isScoreDirty() const;
	void setScoreDirty(bool bNewValue);
	bool isCircumnavigated() const;
	void makeCircumnavigated();
	bool isDiploVote(int /*VoteSourceTypes*/ eVoteSource) const;
	void changeDiploVote(int /*VoteSourceTypes*/ eVoteSource, int iChange);
	bool isDebugMode() const;
	void toggleDebugMode();

	int getPitbossTurnTime();
	void setPitbossTurnTime(int iHours);
	bool isHotSeat();
	bool isPbem();
	bool isPitboss();
	bool isSimultaneousTeamTurns();

	bool isFinalInitialized();
	// <!-- custom: expose the cached AI map heaviness classification so Python UI reports the same land/naval-heavy result used by DLL behavior and BBAI logging. (GPT-5.5) -->
	bool isLandHeavyMapnameCached() const;
	bool isNavalHeavyMapnameCached() const;
	void setScreenDimensions(int iWidth, int iHeight); // advc.061
	int /*PlayerTypes*/ getActivePlayer();
	void setActivePlayer(int /*PlayerTypes*/ eNewValue, bool bForceHotSeat);
	int getPausePlayer();
	bool isPaused();
	int /*UnitTypes*/ getBestLandUnit();
	int getBestLandUnitCombat();

	int /*TeamTypes*/ getWinner();
	int /*VictoryTypes*/ getVictory();
	void setWinner(int /*TeamTypes*/ eNewWinner, int /*VictoryTypes*/ eNewVictory);
	int /*GameStateTypes*/ getGameState();
	int /*HandicapTypes*/ getHandicapType();
	int /*HandicapTypes*/ getAIHandicap(); // advc.708
	CalendarTypes getCalendar() const;
	int /*EraTypes*/ getStartEra();
	int /*GameSpeedTypes*/ getGameSpeedType();
	/*PlayerTypes*/ int getRankPlayer(int iRank);
	int getPlayerRank(int /*PlayerTypes*/ iIndex);
	int getPlayerScore(int /*PlayerTypes*/ iIndex);
	int /*TeamTypes*/ getRankTeam(int iRank);
	int getTeamRank(int /*TeamTypes*/ iIndex);
	int getTeamScore(int /*TeamTypes*/ iIndex);
	void setVictoryValid(int /*VictoryTypes*/ iVictory, bool bValid); // advc
	bool isOption(int /*GameOptionTypes*/ eIndex);
	void setOption(int /*GameOptionTypes*/ eIndex, bool bEnabled);
	bool isMPOption(int /*MultiplayerOptionTypes*/ eIndex);
	bool isForcedControl(int /*ForceControlTypes*/ eIndex);
	int getUnitCreatedCount(int /*UnitTypes*/ eIndex);
	int getUnitClassCreatedCount(int /*UnitClassTypes*/ eIndex);
	bool isUnitClassMaxedOut(int /*UnitClassTypes*/ eIndex, int iExtra);
	int getBuildingClassCreatedCount(int /*BuildingClassTypes*/ eIndex);
	bool isBuildingClassMaxedOut(int /*BuildingClassTypes*/ eIndex, int iExtra);

	int getProjectCreatedCount(int /*ProjectTypes*/ eIndex);
	bool isProjectMaxedOut(int /*ProjectTypes*/ eIndex, int iExtra);

	int getForceCivicCount(int /*CivicTypes*/ eIndex);
	bool isForceCivic(int /*CivicTypes*/ eIndex);
	bool isForceCivicOption(int /*CivicOptionTypes*/ eCivicOption);

	int getVoteOutcome(int /*VoteTypes*/ eIndex);

	int getReligionGameTurnFounded(int /*ReligionTypes*/ eIndex);
	bool isReligionFounded(int /*ReligionTypes*/ eIndex);
	bool isReligionSlotTaken(int /*ReligionTypes*/ eIndex);
	int getCorporationGameTurnFounded(int /*CorporationTypes*/ eIndex);
	bool isCorporationFounded(int /*CorporationTypes*/ eIndex);
	bool isVotePassed(int /*VoteTypes*/ eIndex) const;
	bool isVictoryValid(int /*VictoryTypes*/ eIndex);
	// <!-- custom: Whether a team meets a victory's conditions now, for SASPilot's 'launch', which checks it as the Launch button does. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	bool testVictory(int /*VictoryTypes*/ eVictory, int /*TeamTypes*/ eTeam);
	bool isSpecialUnitValid(int /*SpecialUnitTypes*/ eSpecialUnitType);
	void makeSpecialUnitValid(int /*SpecialUnitTypes*/ eSpecialUnitType);
	bool isSpecialBuildingValid(int /*SpecialBuildingTypes*/ eIndex);
	void makeSpecialBuildingValid(int /*SpecialBuildingTypes*/ eIndex);
	bool isNukesValid();
	void makeNukesValid(bool bValid);
	bool isInAdvancedStart();

	CyCity* getHolyCity(int /*ReligionTypes*/ eIndex);
	void setHolyCity(int /*ReligionTypes*/ eIndex, CyCity* pNewValue, bool bAnnounce);
	void clearHolyCity(int /*ReligionTypes*/ eIndex);

	CyCity* getHeadquarters(int /*CorporationTypes*/ eIndex);
	void setHeadquarters(int /*CorporationTypes*/ eIndex, CyCity* pNewValue, bool bAnnounce);
	void clearHeadquarters(int /*CorporationTypes*/ eIndex);

	int getPlayerVote(int /*PlayerTypes*/ eOwnerIndex, int iVoteId);

	std::string getScriptData() const;
	void setScriptData(std::string szNewValue);

	void setName(TCHAR* szName);
	std::wstring getName();
	int getIndexAfterLastDeal();
	int getNumDeals();
	CyDeal* getDeal(int iID);
	CyDeal* addDeal();
	void deleteDeal(int iID);
	CvRandom& getMapRand();
	int getMapRandNum(int iNum, TCHAR* pszLog);
	// <!-- custom: Read the serialized initial active player so SAS Fast Save can keep a stable XML leader identity even if unattended autoplay later hands control to another player. (ChatGPT-5.6-Sol) -->
	int /*PlayerTypes*/ getInitialActivePlayer() const;
	// <!-- custom: Read the serialized initial map RNG seed for the stable map component of SAS fast-save filenames. (ChatGPT-5.6-Sol) -->
	unsigned int getInitialMapRandSeed() const;
	// <!-- custom: Read the serialized initial sync RNG seed for the stable gameplay-lineage component of SAS fast-save filenames. (ChatGPT-5.6-Sol) -->
	unsigned int getInitialSyncRandSeed() const;
	CvRandom& getSorenRand();
	int getSorenRandNum(int iNum, TCHAR* pszLog);
	int calculateSyncChecksum();
	int calculateOptionsChecksum();
	bool GetWorldBuilderMode() const;				// remove once CvApp is exposed
	bool isPitbossHost() const;				// remove once CvApp is exposed
	int getCurrentLanguage() const;				// remove once CvApp is exposed
	void setCurrentLanguage(int iNewLanguage);				// remove once CvApp is exposed

	int getReplayMessageTurn(int i) const;
	ReplayMessageTypes getReplayMessageType(int i) const;
	int getReplayMessagePlotX(int i) const;
	int getReplayMessagePlotY(int i) const;
	int getReplayMessagePlayer(int i) const;
	ColorTypes getReplayMessageColor(int i) const;
	std::wstring getReplayMessageText(int i) const;
	uint getNumReplayMessages() const;
	CyReplayInfo* getReplayInfo() const;
	bool hasSkippedSaveChecksum() const;

	void saveReplay(int iPlayer);

	void addPlayer(int /*PlayerTypes*/ eNewPlayer, int /*LeaderHeadTypes*/ eLeader, int /*CivilizationTypes*/ eCiv);

	// BETTER_BTS_AI_MOD, Debug, 8/1/08, jdog5000:
	void changeHumanPlayer(int /*PlayerTypes*/ eNewHuman);

	int getCultureThreshold(int /*CultureLevelTypes*/ eLevel);

	// (advc.enum: deprecated x3)
	int getPlotExtraYield(int iX, int iY, int eYield); // K-Mod
	void setPlotExtraYield(int iX, int iY, int eYield, int iExtraYield);
	void changePlotExtraCost(int iX, int iY, int iExtraCost);

	bool isCivEverActive(int /*CivilizationTypes*/ eCivilization);
	bool isLeaderEverActive(int /*LeaderHeadTypes*/ eLeader);
	bool isUnitEverActive(int /*UnitTypes*/ eUnit);
	bool isBuildingEverActive(int /*BuildingTypes*/ eBuilding);

	bool isEventActive(int /*EventTriggerTypes*/ eTrigger);
	void doControl(int iControl);
	// <!-- custom: SASPilot lists, closes and answers the active player's popups from Python, which had no access to them. (Claude code Fable 5.2) -->
	std::wstring getSASPilotPopups();
	void closeSASPilotPopups(int iButtonPopupType, int iData1);
	bool answerSASPilotPopup(int iHeldId, int iButton, std::wstring szEditBox);
	void setSASPilotPopupsHeld(bool bHeld);
	bool isSASPilotPopupsHeld();
	// <!-- custom: SASPilot's WorldBuilder edits ('wbplot' and others) need the Changes tab to record them without its screen open. (Claude code Opus 5.5) -->
	bool setSASPilotWorldBuilderEdits(bool bRecorded);
	// <!-- custom: SASPilot's 'wbgame regenerate=1' needs it, as Python could not reach Regenerate Map. (Claude code Opus 5.5) -->
	bool regenerateSASPilotMap();
	// <!-- custom: SASPilot's reminders and site searches walk the player's whole landmass each turn, which Python did plot by plot. (Claude code Opus 5.5) -->
	boost::python::tuple getSASPilotLandmass(int iPlayer);
	// <!-- custom: SASPilot's 'flyout' reads and applies the map's right-click menu on a plot, which only a right click could open; see CyGame.cpp. (Claude code Opus 5.5) -->
	boost::python::tuple getSASPilotFlyout(int iX, int iY);
	bool applySASPilotFlyout(int iX, int iY, int iItem, int iFlyout, int iID);
	// <!-- custom: SASPilot's 'setup' reads a player slot's status and writes the setup the Custom Game screen holds, through CvInitCore's setters, which Python had no access to; every write is refused once a game is set up, so none can change a game in play. (Claude code Opus 5.5) -->
	int getSASPilotSlotStatus(int iPlayer);
	bool setSASPilotSetupWorld(int iWorldSize, int iClimate, int iSeaLevel, int iEra, int iGameSpeed);
	bool setSASPilotSetupVictory(int iVictory, bool bValid);
	bool setSASPilotSetupMapOption(int iOption, int iValue);
	// <!-- custom: Sets the setup's map script for SASPilot's 'setup', which Python could only read; False once a game is set up. (Claude code Opus 5.5) -->
	bool setSASPilotSetupMapScript(std::wstring szName);
	bool setSASPilotSetupSlot(int iPlayer, int iCiv, int iLeader, int iTeam, int iHandicap);
	// <!-- custom: Opens a slot to a computer player or closes it, for SASPilot's 'setup', as the Custom Game screen's player rows do; the human's slot is refused. (Claude code Opus 5.5) -->
	bool setSASPilotSetupSlotStatus(int iPlayer, int iStatus);
	// <!-- custom: Read and write a slot's four names, as the Simple Game's Your Details screen shows them: 0 leader name, 1 civilization description, 2 short description, 3 adjective.
	// CyPlayer.getName raised a C++ exception at the main menu, so SASPilot's 'setup' could neither show nor set them (2026-12-02). (Claude code Opus 5.5) -->
	std::wstring getSASPilotSetupSlotName(int iPlayer, int iField);
	bool setSASPilotSetupSlotName(int iPlayer, int iField, std::wstring szName);
	// <!-- custom: In a network game's Staging Room, SASPilot's setup writes stayed on the client that made them: the host wrote Small and Quick, and the guest still read Huge and Normal (2026-12-02).
	// These send a slot's settings and Ready the way the screen's own controls do, through the EXE's player info, so every client gets them.
	// The game's own settings have no such sender: the EXE's game info carries the game's name and password only, and a binding sending it was tried and dropped the same day. (Claude code Opus 5.5) -->
	bool sendSASPilotSetupSlot(int iPlayer);
	bool setSASPilotSetupReady(int iPlayer, bool bReady);
	// <!-- custom: Whether this client hosts the network game, as the EXE's network manager knows it; SASPilot's setup lets only the host write the game's settings, and only before anyone joins. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	bool isSASPilotNetworkHost();
	// <!-- custom: SASPilot reads plots as JSON written in C++, about 25 times faster than its Python writer. (Claude code Opus 5.5) -->
	// <!-- custom: iFogTeam added to both (-1: full view), and the path and message readers, so SASPilot can play with what a player sees. (Claude code Fable 5.2) -->
	std::string getSASPilotPlotsJson(int iX, int iY, int iRadius, int iFogTeam);
	std::string getSASPilotUnitsJson(int iPlayer, int iFogTeam);
	std::string getSASPilotTradeItemsJson(int iGiver, int iReceiver, int iKindOnly);
	std::string getSASPilotCityBuildsJson(int iPlayer, int iCity); // <!-- custom: see CvGameInterface.cpp. (Claude code Opus 5.5) -->
	std::string getSASPilotBuildHealthJson(int iPlayer, int iX, int iY, int iBuild); // <!-- custom: see CvGameInterface.cpp. (Claude code Opus 5.5) -->
	std::string getSASPilotEspionageJson(int iPlayer, int iUnit); // <!-- custom: see CvGameInterface.cpp. (Claude code Opus 5.5) -->
	std::string getSASPilotPathJson(int iPlayer, int iUnit, int iX, int iY, int iFlags);
	std::string getSASPilotMessagesJson(int iPlayer, int iSinceTurn);
	std::string getSASPilotCitySitesJson(int iPlayer, int iUnit); // <!-- custom: For SASPilot's 'sites' command. (Claude code Opus 5.5) -->
	std::string getSASPilotCityConditionsJson(int iPlayer, int iCity); // <!-- custom: For SASPilot's 'city detail=conditions'. (Claude code Opus 5.5) -->
	std::string getSASPilotFinanceJson(int iPlayer); // <!-- custom: For SASPilot's 'finance detail=sources'. (Claude code Opus 5.5) -->
	std::string getSASPilotTradeJson(int iPlayer, int iWithPlayer); // <!-- custom: For SASPilot's 'finance detail=sources'. (Claude code Opus 5.5) -->
	std::string proposeSASPilotDeal(int iPlayer, int iOther, std::string szWeGive, std::string szTheyGive); // <!-- custom: For SASPilot's 'propose' command. (Claude code Opus 5.5) -->
	std::string getSASPilotTable(int iOther); // <!-- custom: For SASPilot's 'diplo' and 'table'. (Claude code Opus 5.5) -->
	bool openSASPilotAILine(int iPlayer, int iOther, int iLine, int iData, std::string szWeGive, std::string szTheyGive); // <!-- custom: For SASPilot's 'contact line='. (Claude code Opus 5.5) -->
	bool tableSASPilotDeal(int iPlayer, int iOther, std::string szWeGive, std::string szTheyGive); // <!-- custom: For SASPilot's 'contact give= take='. (Claude code Opus 5.5) -->
	std::string joinSASPilotGroup(int iPlayer, int iUnit, int iHeadUnit); // <!-- custom: For SASPilot's 'group' command. (Claude code Opus 5.5) -->
	bool chooseSASPilotFreeTech(int iTech, int iHeldId); // <!-- custom: For SASPilot's 'freetech' command. (Claude code Opus 5.5) -->
	bool isSASPilotChoosingFreeTech(); // <!-- custom: For SASPilot's 'todo': whether a free tech is still owed, which a chooser left on display cannot tell. (Claude code Opus 5.5) -->
	bool executeSASPilotWidget(int iWidgetType, int iData1, int iData2, bool bOption, bool bAlt); // <!-- custom: For SASPilotUI's 'uipress'. (Claude code Opus 5.5) -->
	std::wstring getSASPilotWidgetHelp(int iWidgetType, int iData1, int iData2, bool bOption); // <!-- custom: For SASPilotUI's 'uihover'. (Claude code Opus 5.5) -->
	bool dropSASPilotPopup(int iHeldId, int iButtonPopupType, int iData1, int iData3, std::wstring szText); // <!-- custom: For SASPilot's notices. (Claude code Opus 5.5) -->

	void setCityBarWidth(bool bWide); // advc.095
	void setHelpTextAreaWidth(float fWidth); // advc.092c
	void saveGame(std::string szFileName); // BULL - AutoSave
	bool useKModAI(); // advc.104
	int getBarbarianStartTurn(); // advc.300
	std::wstring SPaHPointsForSettingsScreen(); // advc.250b
	int getDifficultyForEndScore(); // advc.250
	// <advc.703>
	int getMaxChapters();
	int getCurrentChapter();
	int getChapterStart(int chapter);
	int getChapterEnd(int chapter);
	int getChapterScore(int chapter);
	int getChapterScoreTurn(int chapter);
	int getChapterCiv(int chapter);
	std::wstring chapterScoreBreakdown();
	std::wstring riseScoreBreakdown();
	// </advc.703>
	// <advc.706>
	bool isRFInterlude();
	bool isRFBlockPopups(); // </advc.706>
	void reportCurrentLayer(int iLayer); // advc.004m
	bool isCivLeaderSetupKnown(); // advc.190c
	bool isScenario(); // advc.052

protected:
	CvGame& m_kGame; // advc: was pointer
};

#endif	// #ifndef CyGame
