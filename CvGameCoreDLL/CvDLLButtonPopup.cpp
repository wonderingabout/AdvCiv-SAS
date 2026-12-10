// buttonPopup.cpp

#include "CvGameCoreDLL.h"
#include "CvDLLButtonPopup.h"
#include "CvPopupInfo.h"
#include "CoreAI.h"
#include "CvCityAI.h"
#include "CvUnit.h"
#include "CvSelectionGroup.h"
#include "CvMap.h"
#include "CvArea.h"
#include "RiseFall.h" // advc.706
#include "CvPopupReturn.h"
#include "CvInfo_All.h"
#include "CvGameTextMgr.h"
#include "CvMessageControl.h"
#include "SASGameRecordLog.h" // <!-- custom: Needed for the unattended-AI popup notice and pre-dispatch player-choice recording. (GPT-5.6-Sol + ChatGPT-5.6-Sol + GPT-6.1-Sol) -->


#define PASSWORD_DEFAULT (L"*****")

CvDLLButtonPopup* CvDLLButtonPopup::m_pInst = NULL;

namespace
{
	/*	K-Mod: In the original code, arbitrary integers are used
		to express the options of the main menu. */
	// <!-- custom: K-Mod's menu IDs now live in SASPopupMenuAction, shared with diagnostic decoding; keep the inherited numeric button protocol unchanged. (GPT-6.1-Sol) -->
	// advc:
	__inline PlayerTypes getActivePlayer()
	{
		return GC.getGame().getActivePlayer();
	}
	// advc:
	__inline TeamTypes getActiveTeam()
	{
		return GC.getGame().getActiveTeam();
	}
}


CvDLLButtonPopup& CvDLLButtonPopup::getInstance()
{
	if (m_pInst == NULL)
		m_pInst = new CvDLLButtonPopup;
	return *m_pInst;
}


void CvDLLButtonPopup::freeInstance()
{
	SAFE_DELETE(m_pInst);
}


CvDLLButtonPopup::CvDLLButtonPopup() : m_kUI(gDLL->UI()) {} // advc


CvDLLButtonPopup::~CvDLLButtonPopup() {}


void CvDLLButtonPopup::OnAltExecute(CvPopup& popup, const PopupReturn& popupReturn, CvPopupInfo &info)
{
	CvPopupInfo* pInfo = new CvPopupInfo;
	if (pInfo != NULL)
	{
		*pInfo = info;
		m_kUI.addPopup(pInfo);
		// <!-- custom: Alt-execute requeues the same popup information before cancelling only the old UI object.
		// Do not record a player cancellation/choice for this internal replacement; the replacement popup's focus refreshes runtime wait identity. (ChatGPT-5.6-Sol) -->
		m_kUI.popupSetAsCancelled(&popup);
	}
}


void CvDLLButtonPopup::OnOkClicked(CvPopup* pPopup, PopupReturn *pPopupReturn, CvPopupInfo &info)
{
	CvGame& kGame = GC.getGame();
	FAssert(getActivePlayer() != NO_PLAYER); // K-Mod
	// <!-- custom: This is the generic native response boundary for ButtonPopup buttons.
	// Record the response before gameplay dispatch so a crash/failure afterward does not erase the player's observed choice; specialized gameplay rows remain authoritative for realized results.
	// Privacy: pass only the numeric button plus the existing descriptor; the recorder never reads free-form popup/edit-box text and withholds unreviewed generic descriptor payload. (ChatGPT-5.6-Sol) -->
	int const iButtonClicked = pPopupReturn->getButtonClicked();
	ButtonPopupTypes const ePopupType = info.getButtonPopupType();
	if (isSASRuntimeStatusEnabled()) updateSASRuntimeStatusButtonPopupResolved(pPopup, ePopupType, iButtonClicked, false);
	if (gGameRecordLogLevel >= 2 && isSASGameRecordActionTraceEnabled()) logSASGameRecordPlayerPopupChoice(info, iButtonClicked);

	switch (ePopupType)
	{
	case BUTTONPOPUP_TEXT:
		break;

	// <!-- custom: Name the inherited confirmation-action payloads from the shared catalog; these are not the popup's Yes/Cancel button IDs. (GPT-6.1-Sol) -->
	case BUTTONPOPUP_CONFIRM_MENU:
		if (pPopupReturn->getButtonClicked() == 0)
		{
			switch (info.getData1())
			{
			case SAS_POPUP_CONFIRM_EXIT_TO_DESKTOP:
				// <!-- custom: Record the confirmed in-game Exit to Desktop request before handing control to the EXE; window-close/forced termination are not inferred from this UI route. (GPT-6.1-Sol) -->
				if (isSASRuntimeStatusEnabled()) updateSASRuntimeStatusRequest(SAS_RUNTIME_STATUS_EXIT_REQUESTED);
				gDLL->SetDone(true);
				break;
			case SAS_POPUP_CONFIRM_RETURN_TO_MAIN_MENU:
				kGame.exitToMenu();
				break;
			case SAS_POPUP_CONFIRM_RETIRE:
				//kGame.doControl(CONTROL_RETIRE);
				kGame.retire(); // K-Mod
				break;
			case SAS_POPUP_CONFIRM_REGENERATE_MAP:
				kGame.regenerateMap();
				break;
			case SAS_POPUP_CONFIRM_WORLD_BUILDER:
				//kGame.doControl(CONTROL_WORLD_BUILDER);
				kGame.enterWorldBuilder(); // K-Mod
				break;
			}
		}
		break;

	// <!-- custom: Queue the same named confirmation actions used by their handler and diagnostic decoder; retained commented-out BtS examples use the names too. (GPT-6.1-Sol) -->
	case BUTTONPOPUP_MAIN_MENU:
		// K-Mod. The following section use to be a long chain of "else if" statements.
		// It was making me sad, so I rewrote it as a switch. (and also inserted a BUG options item.)
		switch (pPopupReturn->getButtonClicked())
		{
		case SAS_POPUP_MENU_EXIT_TO_DESKTOP:
			{
				CvPopupInfo* pInfo = new CvPopupInfo(BUTTONPOPUP_CONFIRM_MENU);
				if (pInfo != NULL)
				{
					pInfo->setData1(SAS_POPUP_CONFIRM_EXIT_TO_DESKTOP);
					m_kUI.addPopup(pInfo, getActivePlayer(), true);
				}
			}
			break;
		case SAS_POPUP_MENU_RETURN_TO_MAIN_MENU:
			{
				CvPopupInfo* pInfo = new CvPopupInfo(BUTTONPOPUP_CONFIRM_MENU);
				if (pInfo != NULL)
				{
					pInfo->setData1(SAS_POPUP_CONFIRM_RETURN_TO_MAIN_MENU);
					m_kUI.addPopup(pInfo, getActivePlayer(), true);
				}
			}
			break;
		case SAS_POPUP_MENU_RETIRE:
			// <!-- custom: Retain the disabled BtS confirmation example using the shared named action rather than its old numeric literal. (GPT-6.1-Sol)
			// { CvPopupInfo* pInfo = new CvPopupInfo(BUTTONPOPUP_CONFIRM_MENU);
			// if (NULL != pInfo) {
			// pInfo->setData1(SAS_POPUP_CONFIRM_RETIRE);
			// m_kUI.addPopup(pInfo, getActivePlayer(), true);
			// } }
			// -->
			kGame.doControl(CONTROL_RETIRE); // K-Mod
			break;
		case SAS_POPUP_MENU_REGENERATE_MAP:
			{
				CvPopupInfo* pInfo = new CvPopupInfo(BUTTONPOPUP_CONFIRM_MENU);
				if (pInfo != NULL)
				{
					pInfo->setData1(SAS_POPUP_CONFIRM_REGENERATE_MAP);
					m_kUI.addPopup(pInfo, getActivePlayer(), true);
				}
			}
			break;
		case SAS_POPUP_MENU_LOAD_GAME:
			kGame.doControl(CONTROL_LOAD_GAME);
			break;
		case SAS_POPUP_MENU_SAVE_GAME:
			kGame.doControl(CONTROL_SAVE_NORMAL);
			break;
		case SAS_POPUP_MENU_OPTIONS:
			GC.getPythonCaller()->showPythonScreen("OptionsScreen");
			break;
		case SAS_POPUP_MENU_BUG_OPTIONS:
			GC.getPythonCaller()->showPythonScreen("BugOptionsScreen");
			break;
		case SAS_POPUP_MENU_WORLD_BUILDER:
			// <!-- custom: Retain the disabled BtS confirmation example using the shared named action rather than its old numeric literal. (GPT-6.1-Sol)
			// { CvPopupInfo* pInfo = new CvPopupInfo(BUTTONPOPUP_CONFIRM_MENU);
			// if (pInfo != NULL) {
			// pInfo->setData1(SAS_POPUP_CONFIRM_WORLD_BUILDER);
			// m_kUI.addPopup(pInfo, getActivePlayer(), true);
			// } }
			// -->
			kGame.doControl(CONTROL_WORLD_BUILDER); // K-Mod
			break;
		case SAS_POPUP_MENU_GAME_DETAILS:
			kGame.doControl(CONTROL_ADMIN_DETAILS);
			break;
		case SAS_POPUP_MENU_PLAYER_DETAILS:
			kGame.doControl(CONTROL_DETAILS);
			break;
		default: // cancel
			break;
		}
		// K-Mod end
		break;

	case BUTTONPOPUP_DECLAREWARMOVE:
		if (pPopupReturn->getButtonClicked() == 0)
			CvMessageControl::getInstance().sendChangeWar((TeamTypes)info.getData1(), true);
		if (((pPopupReturn->getButtonClicked() == 0) || info.getOption2()) && info.getFlags() == 0)
		{	// <advc.035>
			CvUnit* pUnit = m_kUI.getHeadSelectedUnit();
			CvPlot* pAt = (pUnit == NULL ? NULL : pUnit->plot());
			// Don't move ahead if the tile we're on is going to flip
			if(pAt != NULL && (!pAt->isOwned() ||
				(GET_TEAM(pAt->getSecondOwner()).getMasterTeam() !=
				GET_TEAM((TeamTypes)info.getData1()).getMasterTeam() &&
				!GET_TEAM(GET_TEAM(pAt->getSecondOwner()).getMasterTeam()).
				isDefensivePact(GET_TEAM((TeamTypes)info.getData1()).
				getMasterTeam())))) // </advc.035>
			{
				kGame.selectionListGameNetMessage(GAMEMESSAGE_PUSH_MISSION,
						MISSION_MOVE_TO, info.getData2(), info.getData3(),
						info.getFlags() | MOVE_DECLARE_WAR, // K-Mod
						false, info.getOption1());
				/*	(See comments in CvGame::selectionListGameNetMessage for an explanation
					for the MOVE_DECLARE_WAR flag. Basically, it's a kludge.) */
			}
		}
		break;

	case BUTTONPOPUP_CONFIRMCOMMAND:
		if (pPopupReturn->getButtonClicked() == 0)
		{
			int iAction = info.getData1();
			kGame.selectionListGameNetMessage(GAMEMESSAGE_DO_COMMAND,
					GC.getActionInfo(iAction).getCommandType(),
					GC.getActionInfo(iAction).getCommandData(), -1, 0, info.getOption1());
		}
		break;

	case BUTTONPOPUP_LOADUNIT:
		if (pPopupReturn->getButtonClicked() != 0)
		{
			CvSelectionGroup* pSelectionGroup = m_kUI.getSelectionList();
			if (pSelectionGroup == NULL)
				break; // advc
			int iCount = pPopupReturn->getButtonClicked();
			FOR_EACH_UNIT_VAR_IN(pUnit, pSelectionGroup->getPlot())
			{
				if (pSelectionGroup->canDoCommand(COMMAND_LOAD_UNIT,
					pUnit->getOwner(), pUnit->getID()))
				{
					iCount--;
					if (iCount == 0)
					{
						// <!-- custom: Record the target selected by the real popup handler before dispatch; its button is an eligible-unit ordinal, not a unit ID, so do not reconstruct eligibility for logging. (GPT-6.1-Sol) -->
						if (gGameRecordLogLevel >= 2 && isSASGameRecordActionTraceEnabled()) logSASGameRecordPopupUnitTarget(info, pPopupReturn->getButtonClicked(), *pUnit);
						kGame.selectionListGameNetMessage(GAMEMESSAGE_DO_COMMAND, COMMAND_LOAD_UNIT,
								pUnit->getOwner(), pUnit->getID());
						break;
					}
				}
			}
		}
		break;

	case BUTTONPOPUP_LEADUNIT:
	{
		if (pPopupReturn->getButtonClicked() == 0)
			break;
		CvSelectionGroup* pSelectionGroup = m_kUI.getSelectionList();
		if (pSelectionGroup == NULL)
			break;
		int iCount = pPopupReturn->getButtonClicked();
		FOR_EACH_UNIT_VAR_IN(pUnit, pSelectionGroup->getPlot())
		{
			if (pUnit->canPromote((PromotionTypes)info.getData1(), info.getData2()))
			{
				iCount--;
				if (iCount == 0)
				{
					// <!-- custom: Record the target selected by the real popup handler before dispatch; its button is an eligible-unit ordinal, not a unit ID, so do not reconstruct eligibility for logging. (GPT-6.1-Sol) -->
					if (gGameRecordLogLevel >= 2 && isSASGameRecordActionTraceEnabled()) logSASGameRecordPopupUnitTarget(info, pPopupReturn->getButtonClicked(), *pUnit);
					kGame.selectionListGameNetMessage(GAMEMESSAGE_PUSH_MISSION,
							MISSION_LEAD, pUnit->getID());
					break;
				}
			}
		}
		break;
		}

	case BUTTONPOPUP_DOESPIONAGE:
		if (pPopupReturn->getButtonClicked() != NO_ESPIONAGEMISSION)
		{
			kGame.selectionListGameNetMessage(GAMEMESSAGE_PUSH_MISSION, MISSION_ESPIONAGE,
					(EspionageMissionTypes)pPopupReturn->getButtonClicked());
		}
		break;

	case BUTTONPOPUP_DOESPIONAGE_TARGET:
		if (pPopupReturn->getButtonClicked() != -1)
		{
			kGame.selectionListGameNetMessage(GAMEMESSAGE_PUSH_MISSION, MISSION_ESPIONAGE,
					(EspionageMissionTypes)info.getData1(), pPopupReturn->getButtonClicked());
		}
		break;

	case BUTTONPOPUP_CHOOSETECH:
		if (pPopupReturn->getButtonClicked() == GC.getNumTechInfos())
		{
			GC.getPythonCaller()->showPythonScreen("TechChooser");
			GET_PLAYER(getActivePlayer()).chooseTech(0, "", true);
		}
		break;

	case BUTTONPOPUP_RAZECITY:  // advc: Refactored this case a bit
	{
		CvCity* pCity = GET_PLAYER(getActivePlayer()).getCity(info.getData1());
		if (pCity == NULL)
		{
			FAssert(pCity != NULL);
			return;
		}
		switch(pPopupReturn->getButtonClicked())
		{
		case 0:
			GET_PLAYER(getActivePlayer()).keepCity(*pCity);
			break;
		case 1:
			CvMessageControl::getInstance().sendDoTask(info.getData1(), TASK_RAZE,
					-1, -1, false, false, false, false);
			break;
		case 2:
			CvEventReporter::getInstance().cityAcquiredAndKept(getActivePlayer(), pCity);
			CvMessageControl::getInstance().sendDoTask(info.getData1(), //TASK_GIFT
					/*  advc.ctr: TASK_GIFT doesn't call CvCity::liberate if the
						bConquest=true liberation player differs from the normal
						liberation player */
					TASK_LIBERATE,
					info.getData2(), -1, false, false, false, false);
			break;
		case 3:
			m_kUI.selectCity(pCity, false);
			m_kUI.addPopup(new CvPopupInfo(BUTTONPOPUP_RAZECITY,
					info.getData1(), info.getData2(), info.getData3()),
					getActivePlayer(), false, true);
			break;
		default: FErrorMsg("Clicked button not recognized");
		}
		break;
	}
	case BUTTONPOPUP_DISBANDCITY:
		if (pPopupReturn->getButtonClicked() == 1)
		{
			CvMessageControl::getInstance().sendDoTask(info.getData1(),
					TASK_DISBAND, -1, -1, false, false, false, false);
		}
		else if (pPopupReturn->getButtonClicked() == 0)
		{
			CvCity* pCity = GET_PLAYER(getActivePlayer()).getCity(info.getData1());
			if (pCity != NULL)
				GET_PLAYER(getActivePlayer()).keepCity(*pCity);
		}
		break;

	case BUTTONPOPUP_CHOOSEPRODUCTION:
	{
		int iExamineCityID = 0;
		iExamineCityID = std::max(iExamineCityID, GC.getNumUnitInfos());
		iExamineCityID = std::max(iExamineCityID, GC.getNumBuildingInfos());
		iExamineCityID = std::max(iExamineCityID, GC.getNumProjectInfos());
		iExamineCityID = std::max(iExamineCityID, GC.getNumProcessInfos());
		if (pPopupReturn->getButtonClicked() == iExamineCityID)
		{
			CvCity* pCity = GET_PLAYER(getActivePlayer()).getCity(info.getData1());
			if (pCity != NULL)
				m_kUI.selectCity(pCity, true);
		}
		break;
	}
	// <!-- custom: Use the prompt's shared named IDs, also used by its creation and SGR stringifier, rather than independently interpreting numeric buttons. (GPT-6.1-Sol) -->
	case BUTTONPOPUP_CHANGECIVIC:
		if (pPopupReturn->getButtonClicked() == SAS_POPUP_CIVIC_ADOPT_CIVIC)
		{
			CivicMap aeNewCivics;
			GET_PLAYER(getActivePlayer()).getCivics(aeNewCivics);
			aeNewCivics.set((CivicOptionTypes)info.getData1(), (CivicTypes)info.getData2());
			CvMessageControl::getInstance().sendUpdateCivics(aeNewCivics);
		}
		else if (pPopupReturn->getButtonClicked() == SAS_POPUP_CIVIC_OPEN_POLICY_ADVISOR)
			// <!-- custom: renamed Python civics screen entrypoint to PolicyAdvisorScreen while keeping gameplay behavior unchanged. (GPT-5.3-Codex) -->
			GC.getPythonCaller()->showPythonScreen("PolicyAdvisorScreen");
		break;

	// <!-- custom: Use the prompt's shared named IDs, also used by its creation and SGR stringifier, rather than independently interpreting numeric buttons. (GPT-6.1-Sol) -->
	case BUTTONPOPUP_CHANGERELIGION:
		if (pPopupReturn->getButtonClicked() == SAS_POPUP_RELIGION_CONVERT)
			CvMessageControl::getInstance().sendConvert((ReligionTypes)info.getData1());
		break;

	case BUTTONPOPUP_CHOOSEELECTION:
		{
			VoteSelectionData* pData = kGame.getVoteSelection(info.getData1());
			// <!-- custom: None sent nothing, so the stored proposals were never deleted; it now sends -1, for which CvGame::setVoteChosen only deletes them. See KI#632. (ChatGPT-5.6-Sol + Claude code Opus 5.5) -->
			if (pData != NULL)
			{
				int const iClicked = pPopupReturn->getButtonClicked();
				bool const bNone = (iClicked < 0 || iClicked >= (int)pData->aVoteOptions.size());
				CvMessageControl::getInstance().sendChooseElection(bNone ? -1 : iClicked, info.getData1());
			}
		}
		break;

	case BUTTONPOPUP_DIPLOVOTE:
		CvMessageControl::getInstance().sendDiploVote(info.getData1(), (PlayerVoteTypes)
				pPopupReturn->getButtonClicked());
		break;

	case BUTTONPOPUP_ALARM:
		break;

	case BUTTONPOPUP_DEAL_CANCELED:
		if (pPopupReturn->getButtonClicked() == 0)
			gDLL->sendKillDeal(info.getData1(), info.getOption1());
		break;

	case BUTTONPOPUP_PYTHON:
		GC.getPythonCaller()->onOKClicked(info, pPopupReturn->getButtonClicked());
		break;

	case BUTTONPOPUP_DETAILS:
	{
		CvInitCore& ic = GC.getInitCore();
		// Civ details
		PlayerTypes eID = ic.getActivePlayer();
		CvWString szLeaderName = ic.getLeaderName(eID);
		CvWString szCivDescription = ic.getCivDescription(eID);
		CvWString szCivShortDesc = ic.getCivShortDesc(eID);
		CvWString szCivAdjective = ic.getCivAdjective(eID);
		CvWString szCivPassword = PASSWORD_DEFAULT;
		CvString szEmail = ic.getEmail(eID);
		CvString szSmtpHost = ic.getSmtpHost(eID);
		// <!-- custom: The names before the dialog's changes, as the game shows them, for GAME_RECORD_PLAYER_NAME_CHANGE; read only when SGR records. (Claude code Opus 5.5) -->
		CvWString aszOldNames[NUM_SGR_PLAYER_NAME_FIELDS];
		if (gGameRecordLogLevel >= 1)
		{
			for (int iField = 0; iField < NUM_SGR_PLAYER_NAME_FIELDS; iField++)
				aszOldNames[iField] = getSASGameRecordPlayerName(eID, (SASGameRecordPlayerNameField)iField);
		}

		if (pPopupReturn->getEditBoxString(0) && *(pPopupReturn->getEditBoxString(0)))
			szLeaderName = pPopupReturn->getEditBoxString(0);
		if (pPopupReturn->getEditBoxString(1) && *(pPopupReturn->getEditBoxString(1)))
			szCivDescription = pPopupReturn->getEditBoxString(1);
		if (pPopupReturn->getEditBoxString(2) && *(pPopupReturn->getEditBoxString(2)))
			szCivShortDesc = pPopupReturn->getEditBoxString(2);
		if (pPopupReturn->getEditBoxString(3) && *(pPopupReturn->getEditBoxString(3)))
			szCivAdjective = pPopupReturn->getEditBoxString(3);
		if (kGame.isHotSeat() || kGame.isPbem())
		{
			if (pPopupReturn->getEditBoxString(4) && *(pPopupReturn->getEditBoxString(4)))
				szCivPassword = pPopupReturn->getEditBoxString(4);
		}
		if (kGame.isPitboss() || kGame.isPbem())
		{
			if (pPopupReturn->getEditBoxString(5) && *(pPopupReturn->getEditBoxString(5)))
				szEmail = CvString(pPopupReturn->getEditBoxString(5));
		}
		if (kGame.isPbem() &&
			pPopupReturn->getEditBoxString(6) && *(pPopupReturn->getEditBoxString(6)))
		{
			szSmtpHost = CvString(pPopupReturn->getEditBoxString(6));
		}

		ic.setLeaderName(eID, szLeaderName);
		ic.setCivDescription(eID, szCivDescription);
		ic.setCivShortDesc(eID, szCivShortDesc);
		ic.setCivAdjective(eID, szCivAdjective);
		if (szCivPassword != PASSWORD_DEFAULT)
			ic.setCivPassword(eID, szCivPassword);
		ic.setEmail(eID, szEmail);
		ic.setSmtpHost(eID, szSmtpHost);
		gDLL->sendPlayerInfo(eID);
		// <!-- custom: Compared with the names as the game now shows them, which stripSpecialCharacters may have changed from the boxes' text; a name left as it was writes no row. (Claude code Opus 5.5) -->
		if (gGameRecordLogLevel >= 1)
		{
			for (int iField = 0; iField < NUM_SGR_PLAYER_NAME_FIELDS; iField++)
				logSASGameRecordPlayerNameChange(eID, "DETAILS_POPUP", (SASGameRecordPlayerNameField)iField, aszOldNames[iField]);
		}

		if (kGame.isPbem() && pPopupReturn->getButtonClicked() == 0)
			gDLL->sendPbemTurn(NO_PLAYER);
		break;
	}

	case BUTTONPOPUP_ADMIN:
	{
		// Game details
		CvWString szGameName;
		CvWString szAdminPassword = GC.getInitCore().getAdminPassword();
		if (pPopupReturn->getEditBoxString(0) && *(pPopupReturn->getEditBoxString(0)))
			szGameName = pPopupReturn->getEditBoxString(0);
		if (pPopupReturn->getEditBoxString(1) &&
			CvWString(pPopupReturn->getEditBoxString(1)) != PASSWORD_DEFAULT)
		{
			if (*(pPopupReturn->getEditBoxString(1)))
			{
				szAdminPassword = CvWString(gDLL->md5String((char*)
						CvString(pPopupReturn->getEditBoxString(1)).GetCString()));
			}
			else szAdminPassword = L"";
		}
		if (!kGame.isGameMultiPlayer())
		{
			if (pPopupReturn->getCheckboxBitfield(2)
				//advc: Redundant
				/*&& pPopupReturn->getCheckboxBitfield(2) > 0*/)
			{
				gDLL->setChtLvl(1);
			}
			else gDLL->setChtLvl(0);
		}
		gDLL->sendGameInfo(szGameName, szAdminPassword);
		break;
	}

	case BUTTONPOPUP_ADMIN_PASSWORD:
	{
		CvWString szAdminPassword;
		if (pPopupReturn->getEditBoxString(0) &&
			CvWString(pPopupReturn->getEditBoxString(0)) != PASSWORD_DEFAULT)
		{
			szAdminPassword = pPopupReturn->getEditBoxString(0);
		}
		if (CvWString(gDLL->md5String((char*)CvString(szAdminPassword).GetCString())) ==
			GC.getInitCore().getAdminPassword())
		{
			switch ((ControlTypes)info.getData1())
			{
			case CONTROL_WORLD_BUILDER:
				m_kUI.setWorldBuilder(!gDLL->GetWorldBuilderMode());
				if (isSASRuntimeStatusEnabled()) updateSASRuntimeStatusWorldBuilderMode(gDLL->GetWorldBuilderMode());
				break;
			case CONTROL_ADMIN_DETAILS:
				m_kUI.showAdminDetails();
				break;
			}
		}
		else
		{
			CvPopupInfo* pInfo = new CvPopupInfo();
			if (NULL != pInfo)
			{
				pInfo->setText(gDLL->getText("TXT_KEY_BAD_PASSWORD_DESC"));
				m_kUI.addPopup(pInfo, NO_PLAYER, true);
			}
		}
		break;
	}

	case BUTTONPOPUP_EXTENDED_GAME:
		if (pPopupReturn->getButtonClicked() == 0)
		{
			if (kGame.isNetworkMultiPlayer())
				CvMessageControl::getInstance().sendExtendedGame();
			else kGame.setGameState(GAMESTATE_EXTENDED);
		}
		else if (pPopupReturn->getButtonClicked() == 1)
		{
			// exit to opening menu
			if (kGame.isNetworkMultiPlayer() && kGame.canDoControl(CONTROL_RETIRE) &&
				kGame.countHumanPlayersAlive() > 1)
			{
				//kGame.doControl(CONTROL_RETIRE);
				kGame.retire(); // K-Mod
			}
			else if (!m_kUI.isDebugMenuCreated())
				kGame.exitToMenu();
			else gDLL->SetDone(true);
		}
		break;

	case BUTTONPOPUP_DIPLOMACY:
		if (pPopupReturn->getButtonClicked() != MAX_CIV_PLAYERS)
		{
			GET_PLAYER(getActivePlayer()).contact((PlayerTypes)
					pPopupReturn->getButtonClicked());
		}
		break;

	case BUTTONPOPUP_ADDBUDDY:
		if (pPopupReturn->getButtonClicked() == 0)
			gDLL->AcceptBuddy(CvString(info.getText()).GetCString(), info.getData1());
		else gDLL->RejectBuddy(CvString(info.getText()).GetCString(), info.getData1());
		break;

	case BUTTONPOPUP_FORCED_DISCONNECT:
	case BUTTONPOPUP_PITBOSS_DISCONNECT:
	case BUTTONPOPUP_KICKED:
		kGame.exitToMenu();
		break;

	case BUTTONPOPUP_VASSAL_DEMAND_TRIBUTE:
		if (pPopupReturn->getButtonClicked() < GC.getNumBonusInfos())
		{
			PlayerTypes eVassal = (PlayerTypes)info.getData1();
			if (GET_PLAYER(eVassal).isHuman())
			{
				CvPopupInfo* pInfo = new CvPopupInfo(BUTTONPOPUP_VASSAL_GRANT_TRIBUTE,
						getActivePlayer(), pPopupReturn->getButtonClicked());
				if (pInfo != NULL)
					gDLL->sendPopup(eVassal, pInfo);
			}
			else
			{
				CLinkList<TradeData> ourList;
				CLinkList<TradeData> theirList;
				theirList.insertAtEnd(TradeData(
						TRADE_RESOURCES, pPopupReturn->getButtonClicked()));
				if (GET_PLAYER(eVassal).AI_considerOffer(getActivePlayer(), ourList, theirList))
				{
					gDLL->sendImplementDealMessage(eVassal, &ourList, &theirList);
					CvWString szBuffer = gDLL->getText("TXT_KEY_VASSAL_GRANT_TRIBUTE_ACCEPTED",
							GET_PLAYER(eVassal).getNameKey(),
							GET_PLAYER(getActivePlayer()).getNameKey(),
							GC.getInfo((BonusTypes)pPopupReturn->getButtonClicked()).getTextKeyWide());
					m_kUI.addMessage(getActivePlayer(), false, -1, szBuffer);
				}
				else CvMessageControl::getInstance().sendChangeWar(TEAMID(eVassal), true);
			}
		}
		break;

	case BUTTONPOPUP_VASSAL_GRANT_TRIBUTE:
		if (pPopupReturn->getButtonClicked() == 0)
		{
			TradeData item;
			setTradeItem(&item, TRADE_RESOURCES, info.getData2());

			CLinkList<TradeData> ourList;
			CLinkList<TradeData> theirList;
			ourList.insertAtEnd(item);

			gDLL->sendImplementDealMessage((PlayerTypes)info.getData1(), &ourList, &theirList);

			CvWString szBuffer = gDLL->getText("TXT_KEY_VASSAL_GRANT_TRIBUTE_ACCEPTED",
					GET_PLAYER(getActivePlayer()).getNameKey(),
					GET_PLAYER((PlayerTypes)info.getData1()).getNameKey(),
					GC.getInfo((BonusTypes)info.getData2()).getTextKeyWide());
			m_kUI.addMessage((PlayerTypes)info.getData1(), false, -1, szBuffer);
		}
		else
		{
			CvMessageControl::getInstance().sendChangeWar(
					TEAMID((PlayerTypes)info.getData1()), true);
		}

		break;

	case BUTTONPOPUP_EVENT:
		if (pPopupReturn->getButtonClicked() == GC.getNumEventInfos())
		{
			CvPlayer& kActivePlayer = GET_PLAYER(getActivePlayer());
			EventTriggeredData* pTriggeredData = kActivePlayer.getEventTriggered(info.getData1());
			if (NULL != pTriggeredData)
			{
				CvCity* pCity = kActivePlayer.getCity(pTriggeredData->m_iCityId);
				if (pCity != NULL)
					m_kUI.selectCity(pCity, true);
			}

			CvPopupInfo* pInfo = new CvPopupInfo(BUTTONPOPUP_EVENT, info.getData1());
			m_kUI.addPopup(pInfo, getActivePlayer(), false, true);
		}
		else if (-1 != pPopupReturn->getButtonClicked())
		{
			CvMessageControl::getInstance().sendEventTriggered(getActivePlayer(),
					(EventTypes)pPopupReturn->getButtonClicked(), info.getData1());
		}
		break;

	case BUTTONPOPUP_FREE_COLONY:
		if (pPopupReturn->getButtonClicked() > 0)
		{
			CvMessageControl::getInstance().sendEmpireSplit(
					getActivePlayer(), pPopupReturn->getButtonClicked());
		}
		else if (pPopupReturn->getButtonClicked() < 0)
		{
			CvMessageControl::getInstance().sendDoTask(-pPopupReturn->getButtonClicked(),
					TASK_LIBERATE, 0, -1, false, false, false, false);
		}
		break;

	case BUTTONPOPUP_LAUNCH:
		if (pPopupReturn->getButtonClicked() == 0)
		{
			CvMessageControl::getInstance().sendLaunch(
					getActivePlayer(), (VictoryTypes)info.getData1());
		}
		break;

	case BUTTONPOPUP_FOUND_RELIGION:
		CvMessageControl::getInstance().sendFoundReligion(getActivePlayer(),
				(ReligionTypes)pPopupReturn->getButtonClicked(),
				(ReligionTypes)info.getData1());
		break;
	// <advc.706>
	case BUTTONPOPUP_RF_CHOOSECIV:
		kGame.getRiseFall().afterCivSelection(pPopupReturn->getButtonClicked());
		break;
	case BUTTONPOPUP_RF_DEFEAT:
		kGame.getRiseFall().handleDefeatPopup(pPopupReturn->getButtonClicked(), info.getData1());
		break;
	case BUTTONPOPUP_RF_RETIRE:
		kGame.getRiseFall().handleRetirePopup(pPopupReturn->getButtonClicked());
		break; // </advc.706>

	default:
		FAssert(false);
	}
}

void CvDLLButtonPopup::OnFocus(CvPopup* pPopup, CvPopupInfo &info)
{
	ButtonPopupTypes const ePopupType = info.getButtonPopupType();
	if (m_kUI.popupIsDying(pPopup))
	{
		if (isSASRuntimeStatusEnabled()) updateSASRuntimeStatusButtonPopupResolved(pPopup, ePopupType, -1, true);
		return;
	}

	FAssert(getActivePlayer() != NO_PLAYER); // K-Mod

	switch (ePopupType)
	{
	case BUTTONPOPUP_CHOOSETECH:
		if (info.getData1() == 0)
		{
			if (GET_PLAYER(getActivePlayer()).getCurrentResearch() != NO_TECH ||
				GC.getGame().getGameState() == GAMESTATE_OVER)
			{
				m_kUI.popupSetAsCancelled(pPopup);
			}
			// K-Mod todo: Perhaps we should cancel this popup and create a new one on-the-fly so that we can be sure the tech-list is up-to-date.
		}
		// K-Mod
		else if (!GET_PLAYER(getActivePlayer()).isChoosingFreeTech())
			m_kUI.popupSetAsCancelled(pPopup);
		// K-Mod end
		break;

	case BUTTONPOPUP_CHANGERELIGION:
		if (!GET_PLAYER(getActivePlayer()).canChangeReligion() ||
			GC.getGame().getGameState() == GAMESTATE_OVER)
		{
			m_kUI.popupSetAsCancelled(pPopup);
		}
		break;

	case BUTTONPOPUP_CHOOSEPRODUCTION:
		if (GC.getGame().getGameState() == GAMESTATE_OVER)
			m_kUI.popupSetAsCancelled(pPopup);
		else
		{
			CvCity* pCity = GET_PLAYER(getActivePlayer()).getCity(info.getData1());
			if (pCity == NULL || pCity->isProduction())
			{
				m_kUI.popupSetAsCancelled(pPopup);
				break;
			}
			// K-Mod - postpone the choose-production popup if the city is in disorder.
			else
			{
				FAssert(pCity->isActiveOwned()); // advc.test: I don't think we need to check this
				if (pCity->isDisorder() || pCity->isProductionAutomated())
				{
					m_kUI.popupSetAsCancelled(pPopup);
					pCity->setChooseProductionDirty(true);
					break;
				} // K-Mod end
			}
			m_kUI.lookAtCityOffset(pCity->getID());
		}
		break;

	case BUTTONPOPUP_RAZECITY:
	case BUTTONPOPUP_DISBANDCITY:
	{
		CvCity* pCity = GET_PLAYER(getActivePlayer()).getCity(info.getData1());
		if (pCity == NULL)
		{
			m_kUI.popupSetAsCancelled(pPopup);
			break;
		}
		FAssert(pCity->isActiveOwned()); // advc.test: I don't think we need to check this
		m_kUI.lookAtCityOffset(pCity->getID());
		break;
	}

	case BUTTONPOPUP_CHANGECIVIC:
		if (!GET_PLAYER(getActivePlayer()).canDoAnyRevolution() ||
			GC.getGame().getGameState() == GAMESTATE_OVER)
		{
			m_kUI.popupSetAsCancelled(pPopup);
		}
		break;

	case BUTTONPOPUP_PYTHON:
	case BUTTONPOPUP_PYTHON_SCREEN:
		if (GC.getPythonCaller()->onFocus(info))
			m_kUI.popupSetAsCancelled(pPopup);
		break;
	// K-Mod. cancel unnecessary popups if the game is over. (It's tempting to do this for the 'default:' case, but that might break something.)
	case BUTTONPOPUP_CHOOSEELECTION:
	case BUTTONPOPUP_DIPLOVOTE:
		if (GC.getGame().getGameState() == GAMESTATE_OVER)
			m_kUI.popupSetAsCancelled(pPopup);
		break;
	// K-Mod end
	}
	// <!-- custom: Focus is stronger evidence than queue/launch: only publish the awaiting-interaction state after popup-specific staleness checks have had their chance to cancel it. (ChatGPT-5.6-Sol) -->
	if (isSASRuntimeStatusEnabled() && ePopupType != BUTTONPOPUP_PYTHON_SCREEN)
	{
		// <!-- custom: BUTTONPOPUP_PYTHON_SCREEN is a dummy queue object whose launch path returns false after handing off to a full Python screen; never publish it as a visible native popup even if an EXE callback reaches this shared focus path. (ChatGPT-5.6-Sol) -->
		if (m_kUI.popupIsDying(pPopup)) updateSASRuntimeStatusButtonPopupResolved(pPopup, ePopupType, -1, true);
		else updateSASRuntimeStatusButtonPopupFocused(pPopup, ePopupType);
	}
}

// <!-- custom: Closing a popup that is already on display did not work for SASPilot (2026-11-13): advc.004x's killAll and clearQueuedPopups removed only queued ones, and a cancel request checked in OnFocus was never reached, because the EXE calls OnFocus when a popup comes up, not while it sits there.
// Only one popup shows at a time, so an unanswered one also holds back all later ones.
// So while held, a popup is not launched at all: a copy of its info is kept for SASPilot to list and answer through OnOkClicked, and returning false makes the EXE drop it, as SAS already does for informational popups during AI Auto Play (KI#203).
// The game re-requests some choices on every update, such as research, so an identical held popup is not added twice, and the list is capped. (Claude code Fable 5.2) -->
static bool g_bSASPilotPopupsHeld = false;
static std::vector<CvPopupInfo> g_aSASPilotHeldPopups;
// <!-- custom: Each held popup has an ID that is never reused in the process, as Codex's review found that answering by list position could answer another popup once the list shifted, after a prune or a reload. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
static std::vector<int> g_aiSASPilotHeldPopupIds;
static int g_iSASPilotNextPopupId = 1;

void setSASPilotPopupsHeld(bool bHeld)
{
	g_bSASPilotPopupsHeld = bHeld;
	if (bHeld)
		return;
	// <!-- custom: Switching holding off used to clear the held list, so a person taking over from SASPilot lost every unanswered choice (Codex's review).
	// The ones that still apply go back through the usual popup route, so the window shows them. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
	PlayerTypes const eActive = GC.getGame().getActivePlayer();
	if (eActive != NO_PLAYER)
	{
		pruneSASPilotHeldPopups();
		for (size_t i = 0; i < g_aSASPilotHeldPopups.size(); i++)
		{
			CvPopupInfo* pInfo = new CvPopupInfo();
			*pInfo = g_aSASPilotHeldPopups[i];
			gDLL->UI().addPopup(pInfo, eActive);
		}
	}
	clearSASPilotHeldPopups();
}

bool isSASPilotPopupsHeld()
{
	return g_bSASPilotPopupsHeld;
}

int getNumSASPilotHeldPopups()
{
	return (int)g_aSASPilotHeldPopups.size();
}

CvPopupInfo const& getSASPilotHeldPopup(int iIndex)
{
	return g_aSASPilotHeldPopups[iIndex];
}

int getSASPilotHeldPopupId(int iIndex)
{
	return g_aiSASPilotHeldPopupIds[iIndex];
}

int findSASPilotHeldPopup(int iId)
{
	for (size_t i = 0; i < g_aiSASPilotHeldPopupIds.size(); i++)
	{
		if (g_aiSASPilotHeldPopupIds[i] == iId)
			return (int)i;
	}
	return -1;
}

void removeSASPilotHeldPopup(int iIndex)
{
	g_aSASPilotHeldPopups.erase(g_aSASPilotHeldPopups.begin() + iIndex);
	g_aiSASPilotHeldPopupIds.erase(g_aiSASPilotHeldPopupIds.begin() + iIndex);
}

// <!-- custom: The held list is not saved with the game, and on 2026-11-13 a save loaded in the same process still listed the previous game's popups; CvGame::reset clears it. (Claude code Opus 5.5) -->
void clearSASPilotHeldPopups()
{
	g_aSASPilotHeldPopups.clear();
	g_aiSASPilotHeldPopupIds.clear();
}

// <!-- custom: OnFocus drops a popup that no longer applies just before showing it, such as choose-tech once research is set; a held popup never reaches OnFocus, so on 2026-11-13 a settled choose-tech popup stayed listed for turns.
// This applies the same rules as OnFocus to the held list, which SASPilot does before listing and answering; keep the two in step.
// Listing must not change the game, so a production popup that OnFocus would postpone (disorder, automated production) stays held instead of being dropped and re-requested; Codex's review noted that marking the city dirty here let a read change scheduling.
// Not mirrored: OnFocus's election and vote checks and Python focus callbacks, as SASPilot has not met those popups yet. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
void pruneSASPilotHeldPopups()
{
	PlayerTypes const eActive = GC.getGame().getActivePlayer();
	if (eActive == NO_PLAYER)
	{
		// <!-- custom: Was g_aSASPilotHeldPopups.clear() alone, which left the parallel ID list longer than the popup list. (Claude code Fable 5.2) -->
		clearSASPilotHeldPopups();
		return;
	}
	CvPlayer const& kActive = GET_PLAYER(eActive);
	bool const bOver = (GC.getGame().getGameState() == GAMESTATE_OVER);
	for (int i = (int)g_aSASPilotHeldPopups.size() - 1; i >= 0; i--)
	{
		CvPopupInfo const& kInfo = g_aSASPilotHeldPopups[i];
		bool bStale = false;
		switch (kInfo.getButtonPopupType())
		{
		case BUTTONPOPUP_CHOOSETECH:
			if (kInfo.getData1() == 0)
				bStale = (bOver || kActive.getCurrentResearch() != NO_TECH);
			else bStale = !kActive.isChoosingFreeTech();
			break;
		case BUTTONPOPUP_CHANGERELIGION:
			bStale = (bOver || !kActive.canChangeReligion());
			break;
		case BUTTONPOPUP_CHOOSEPRODUCTION:
		{
			CvCity const* pCity = kActive.getCity(kInfo.getData1());
			bStale = (bOver || pCity == NULL || pCity->isProduction());
			break;
		}
		case BUTTONPOPUP_RAZECITY:
		case BUTTONPOPUP_DISBANDCITY:
			bStale = (kActive.getCity(kInfo.getData1()) == NULL);
			break;
		case BUTTONPOPUP_CHANGECIVIC:
			bStale = (bOver || !kActive.canDoAnyRevolution());
			break;
		// <!-- custom: A vote whose triggered data is gone has been decided; the launcher refuses it in that case too. (Claude code Opus 5.5) -->
		case BUTTONPOPUP_DIPLOVOTE:
			bStale = (bOver || GC.getGame().getVoteTriggered(kInfo.getData1()) == NULL);
			break;
		// <!-- custom: A launch confirmation is moot once the ship is in flight or the game has ended. (Claude code Opus 5.5) -->
		case BUTTONPOPUP_LAUNCH:
			bStale = (bOver || (kInfo.getData1() != NO_VICTORY && GET_TEAM(kActive.getTeam()).getVictoryCountdown((VictoryTypes)kInfo.getData1()) > 0));
			break;
		// <!-- custom: No button left to offer, as when the vassal broke free or the last religion was founded; their launchers then show nothing either. (Claude code Opus 5.5) -->
		case BUTTONPOPUP_CHOOSEELECTION:
		case BUTTONPOPUP_FOUND_RELIGION:
		case BUTTONPOPUP_VASSAL_DEMAND_TRIBUTE:
		case BUTTONPOPUP_VASSAL_GRANT_TRIBUTE:
			bStale = getSASPilotPopupButtons(kInfo).empty();
			break;
		default:
			break;
		}
		if (bStale)
			removeSASPilotHeldPopup(i);
	}
}

// <!-- custom: Which popups SASPilot holds, shared by launchButtonPopup and the queue taking in CvPlayer::takeSASPilotQueuedPopups so the two cannot differ. (Claude code Opus 5.5) -->
bool isSASPilotPopupHoldable(ButtonPopupTypes eType)
{
	// <!-- custom: The Esc menu and its confirmations come from a person at the window, who must stay able to leave a piloted game. (Claude code Fable 5.2) -->
	// <!-- custom: BUTTONPOPUP_PYTHON_SCREEN asks to open a screen, such as Dawn of Man, rather than to make a choice, so it is launched as usual (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	// <!-- custom: The Esc menu's Your Details and Game Details come from a person at the window too, yet were held: after a culture victory at turn 401, the user's clicks, such as to rename the player, did nothing, as 'popups' listed BUTTONPOPUP_DETAILS and BUTTONPOPUP_ADMIN held without buttons (2026-12-05).
	// So they and the admin password they may ask for are launched as usual. (Claude code Opus 5.5) -->
	return (g_bSASPilotPopupsHeld && eType != BUTTONPOPUP_MAIN_MENU && eType != BUTTONPOPUP_CONFIRM_MENU && eType != BUTTONPOPUP_PYTHON_SCREEN && eType != BUTTONPOPUP_DETAILS && eType != BUTTONPOPUP_ADMIN && eType != BUTTONPOPUP_ADMIN_PASSWORD);
}

// <!-- custom: The buttons SASPilot may answer a held popup with, as "id=NAME" joined by commas, empty for a type 'answer' does not take.
// SASPilot first checked a button only against the type's highest number, so raze button 1 passed when canRaze was false and button 2 (liberate) when the popup would not show it (Codex's review); these are the conditions of each launch function, so keep them in step.
// Buttons that only open a screen or the city (raze 3, civics 2, an event's examine-city) are left out, as they make no choice.
// Adopting a civic is listed whenever the revolution is possible: advc.004o hides that button when other new civics are also available, to send the player to the advisor, which SASPilot does not use.
// An event's buttons are the EventTypes it can choose, so their IDs are not 0, 1, 2. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
std::string getSASPilotPopupButtons(CvPopupInfo const& kInfo)
{
	PlayerTypes const eActive = GC.getGame().getActivePlayer();
	if (eActive == NO_PLAYER)
		return "";
	CvPlayer& kActive = GET_PLAYER(eActive);
	switch (kInfo.getButtonPopupType())
	{
	case BUTTONPOPUP_CHOOSEPRODUCTION:
	case BUTTONPOPUP_CHOOSETECH:
		// <!-- custom: Their real buttons are handled by widgets, not OnOkClicked, so 0 only drops the popup; 'produce' and 'research' make the choice. (Claude code Fable 5.2) -->
		return "0=DISMISS";
	case BUTTONPOPUP_RAZECITY:
	{
		CvCity* pCity = kActive.getCity(kInfo.getData1());
		if (pCity == NULL)
			return "";
		std::string szButtons = "0=KEEP";
		if (kActive.canRaze(*pCity))
			szButtons += ",1=RAZE";
		if (kInfo.getData2() != NO_PLAYER)
			szButtons += ",2=LIBERATE";
		return szButtons;
	}
	case BUTTONPOPUP_DISBANDCITY:
		return (kActive.getCity(kInfo.getData1()) == NULL ? "" : "0=KEEP,1=DISBAND");
	// <!-- custom: The advisor's tip to build something in a city (CvAdvisorUtils.py), such as Hippo's Colosseum at turn 174 of the fog-on playthrough (2026-11-13), could only be dropped by SASPilot.
	// Its handler is cityWarningOnClickedCallback in the default screens module, which OnOkClicked reaches for BUTTONPOPUP_PYTHON; only that exact callback is listed, so no other Python popup can be answered blind.
	// The button IDs are SASPopupChoices.CITY_RECOMMENDATION's: 0 accept, 1 refuse; 2, examine, opens the city screen and makes no choice.
	// Accept is offered only while the city can still build the item, as a tip held a few turns can go stale (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
	case BUTTONPOPUP_PYTHON:
	{
		// <!-- custom: sas-ci-string-compare-exemption: the Python callback name the popup was registered with. (Claude code Opus 5.5) -->
		if (kInfo.getOnClickedPythonCallback() != "cityWarningOnClickedCallback" || !kInfo.getPythonModule().empty())
		{
			// <!-- custom: Any other Python popup was refused, such as the Heroic Gesture event's peace offer, which left it held for good; its buttons are now named by their own text, such as 0=YES, so it is not answered blind (2026-12-03). (Claude code Opus 5.5) -->
			std::string szButtons;
			for (int i = 0; i < kInfo.getNumPythonButtons(); i++)
			{
				// <!-- custom: std::wstring, as VC2003 found CvWString's own [] ambiguous with a size_t index (C2666). (Claude code Opus 5.5) -->
				std::wstring const& szText = kInfo.getPythonButtonText(i);
				std::string szName;
				for (size_t j = 0; j < szText.length(); j++)
				{
					wchar const c = szText[j];
					if ((c >= L'a' && c <= L'z') || (c >= L'A' && c <= L'Z') || (c >= L'0' && c <= L'9'))
						szName += (char)toupper((char)c);
					else if (!szName.empty() && szName[szName.length() - 1] != '_')
						szName += '_';
				}
				while (!szName.empty() && szName[szName.length() - 1] == '_')
					szName.erase(szName.length() - 1);
				// <!-- custom: Numbered when empty, as for a label without Latin letters, or already taken, so 'answer' never picks the first of two alike (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				if (szName.empty() || (szButtons + ",").find("=" + szName + ",") != std::string::npos)
					szName += CvString::format("%sBUTTON_%d", szName.empty() ? "" : "_", i).c_str();
				szButtons += CvString::format("%s%d=%s", i > 0 ? "," : "", i, szName.c_str()).c_str();
			}
			return szButtons;
		}
		CvCity const* pCity = kActive.getCity(kInfo.getData1());
		if (pCity == NULL)
			return "";
		bool bCanBuild = false;
		switch ((OrderTypes)kInfo.getData2())
		{
		case ORDER_CONSTRUCT: bCanBuild = pCity->canConstruct((BuildingTypes)kInfo.getData3()); break;
		case ORDER_TRAIN: bCanBuild = pCity->canTrain((UnitTypes)kInfo.getData3()); break;
		case ORDER_CREATE: bCanBuild = pCity->canCreate((ProjectTypes)kInfo.getData3()); break;
		default: break;
		}
		return (bCanBuild ? "0=ACCEPT_RECOMMENDATION,1=REFUSE_RECOMMENDATION" : "1=REFUSE_RECOMMENDATION");
	}
	case BUTTONPOPUP_CHANGECIVIC:
	{
		CivicTypes const eCivic = (CivicTypes)kInfo.getData2();
		if (eCivic != NO_CIVIC)
		{
			CivicMap aeNewCivics;
			kActive.getCivics(aeNewCivics);
			aeNewCivics.set((CivicOptionTypes)kInfo.getData1(), eCivic);
			if (kActive.canRevolution(aeNewCivics))
			{
				// <!-- custom: As launchChangeCivicsPopup: advc.004o shows the adopt button only when no other new civic could be adopted too.
				// The first version listed it whenever the revolution was possible; Codex's review asked for the launcher's exact rule, and SASPilot's 'civics' command adopts several civics at once in the other case. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
				bool bStartButton = true;
				FOR_EACH_ENUM(Civic)
				{
					if (eLoopCivic != aeNewCivics.get(GC.getInfo(eLoopCivic).getCivicOptionType()) && !kActive.isCivic(eLoopCivic) && kActive.canDoCivics(eLoopCivic))
					{
						bStartButton = false;
						break;
					}
				}
				if (bStartButton || GC.getInfo(GC.getGame().getGameSpeedType()).getAnarchyPercent() > 1000)
					return "0=ADOPT_CIVIC,1=DECLINE_CIVIC";
			}
		}
		return "1=DECLINE_CIVIC";
	}
	case BUTTONPOPUP_CHANGERELIGION:
		if (kInfo.getData1() != NO_RELIGION && kActive.canConvert((ReligionTypes)kInfo.getData1()))
			return "0=CONVERT,1=DECLINE_CONVERSION";
		return "1=DECLINE_CONVERSION";
	case BUTTONPOPUP_DECLAREWARMOVE:
		return "0=DECLARE_WAR,1=CANCEL";
	case BUTTONPOPUP_CONFIRMCOMMAND:
		return "0=YES,1=NO";
	case BUTTONPOPUP_DEAL_CANCELED:
		return "0=CANCEL_DEAL,1=KEEP_DEAL";
	// <!-- custom: The popup asking at the game's end whether to play on, which SASPilot listed with no buttons after a culture victory at turn 401 of the ASOKA save (special units playtest, 2026-12-05).
	// The same buttons as launchExtendedGamePopup, under its conditions: play on while a human is alive, and leave to the menu, or to the desktop once the debug menu exists. (Claude code Opus 5.5) -->
	case BUTTONPOPUP_EXTENDED_GAME:
	{
		std::string szButtons;
		if (GC.getGame().countHumanPlayersAlive() > 0)
			szButtons = "0=PLAY_ON,";
		szButtons += (gDLL->UI().isDebugMenuCreated() ? "1=EXIT_TO_DESKTOP" : "1=EXIT_TO_MENU");
		return szButtons;
	}
	// <!-- custom: The spaceship launch confirmation, data1 the victory, which SASPilot's 'launch' opens as the Spaceship screen's Launch button does (CvDLLWidgetData::doLaunch); OnOkClicked sends the launch for button 0.
	// LAUNCH is offered under launchLaunchPopup's own conditions, so a popup held while the ship stopped being launchable can only be declined.
	// Plus doLaunch's testVictory, checked again as the popup is answered: canLaunch is a flag cached when the team's project counts change, so a mod's victory callback refusing later would have left LAUNCH offered (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	case BUTTONPOPUP_LAUNCH:
	{
		VictoryTypes const eVictory = (VictoryTypes)kInfo.getData1();
		CvTeam const& kTeam = GET_TEAM(kActive.getTeam());
		if (eVictory != NO_VICTORY && kTeam.canLaunch(eVictory) && kTeam.getVictoryCountdown(eVictory) <= 0 && GC.getGame().getGameState() == GAMESTATE_ON && GC.getGame().testVictory(eVictory, kActive.getTeam()))
			return "0=LAUNCH,1=NOT_NOW";
		return "1=NOT_NOW";
	}
	// <!-- custom: A vote of the Apostolic Palace or the United Nations, data1 the triggered vote's ID; the buttons are launchDiploVotePopup's: the eligible teams by ID for an election, else YES and NO, NEVER when the resolution can be defied, and ABSTAIN under its condition; OnOkClicked sends the button as the vote.
	// The first one, at turn 137 of the fog-on playthrough (2026-11-13), was held with no buttons, so SASPilot could not vote. (Claude code Opus 5.5) -->
	case BUTTONPOPUP_DIPLOVOTE:
	{
		VoteTriggeredData const* pVoteTriggered = GC.getGame().getVoteTriggered(kInfo.getData1());
		if (pVoteTriggered == NULL)
			return "";
		VoteTypes const eVote = pVoteTriggered->kVoteOption.eVote;
		VoteSourceTypes const eVoteSource = pVoteTriggered->eVoteSource;
		std::string szButtons;
		TeamTypes eMasterTeam = NO_TEAM;
		bool bEligible = false;
		if (GC.getGame().isTeamVote(eVote))
		{
			eMasterTeam = GET_TEAM(kActive.getTeam()).getMasterTeam();
			if (eMasterTeam == kActive.getTeam() || !GC.getGame().isTeamVoteEligible(eMasterTeam, eVoteSource))
				eMasterTeam = NO_TEAM;
			for (TeamIter<MAJOR_CIV> itTeam; itTeam.hasNext(); ++itTeam)
			{
				if (!GC.getGame().isTeamVoteEligible(itTeam->getID(), eVoteSource))
					continue;
				if (eMasterTeam == NO_TEAM || eMasterTeam == itTeam->getID() || itTeam->isActive())
				{
					char szId[32];
					_snprintf(szId, sizeof(szId), "%d=TEAM_%d", (int)itTeam->getID(), (int)itTeam->getID());
					szId[sizeof(szId) - 1] = '\0';
					if (!szButtons.empty())
						szButtons += ',';
					szButtons += szId;
					bEligible = true;
				}
			}
		}
		else
		{
			szButtons = "-2=YES,-3=NO";
			if (kActive.canDefyResolution(eVoteSource, pVoteTriggered->kVoteOption))
				szButtons += ",-5=NEVER";
			bEligible = true;
		}
		if (eMasterTeam == NO_TEAM || !bEligible)
		{
			if (!szButtons.empty())
				szButtons += ',';
			szButtons += "-4=ABSTAIN";
		}
		return szButtons;
	}
	case BUTTONPOPUP_EVENT:
	{
		EventTriggeredData* pTriggeredData = kActive.getEventTriggered(kInfo.getData1());
		if (pTriggeredData == NULL || pTriggeredData->m_eTrigger == NO_EVENTTRIGGER)
			return "";
		CvEventTriggerInfo const& kTrigger = GC.getInfo(pTriggeredData->m_eTrigger);
		std::string szButtons;
		for (int i = 0; i < kTrigger.getNumEvents(); i++)
		{
			EventTypes const eEvent = (EventTypes)kTrigger.getEvent(i);
			if (!kActive.canDoEvent(eEvent, *pTriggeredData))
				continue;
			char szId[16];
			_snprintf(szId, sizeof(szId), "%d", (int)eEvent);
			szId[sizeof(szId) - 1] = '\0';
			if (!szButtons.empty())
				szButtons += ',';
			szButtons += szId;
			szButtons += '=';
			szButtons += GC.getInfo(eEvent).getType();
		}
		return szButtons;
	}
	// <!-- custom: Five choices 'answer' refused, found by reading the old chats for forgotten gaps (2026-12-04): a resolution to put to the vote, a religion to found, a colony to release, and a vassal's tribute asked or owed.
	// Same buttons and IDs as each launcher's; the names add what the window's text says, as an area's cities do not fit in a name (SASPilotCore's _popupAbout). (Claude code Opus 5.5) -->
	case BUTTONPOPUP_CHOOSEELECTION:
	{
		VoteSelectionData const* pSelection = GC.getGame().getVoteSelection(kInfo.getData1());
		if (pSelection == NULL || GC.getGame().getGameState() == GAMESTATE_OVER)
			return "";
		std::string szButtons;
		for (size_t i = 0; i < pSelection->aVoteOptions.size(); i++)
			szButtons += CvString::format("%d=%s_%d,", (int)i, GC.getInfo(pSelection->aVoteOptions[i].eVote).getType(), (int)i).c_str();
		return szButtons + CvString::format("%d=NONE", (int)pSelection->aVoteOptions.size()).c_str();
	}
	case BUTTONPOPUP_FOUND_RELIGION:
	{
		std::string szButtons;
		FOR_EACH_ENUM(Religion)
		{
			if (!GC.getGame().isReligionFounded(eLoopReligion))
				szButtons += CvString::format("%s%d=%s", szButtons.empty() ? "" : ",", (int)eLoopReligion, GC.getInfo(eLoopReligion).getType()).c_str();
		}
		return szButtons;
	}
	case BUTTONPOPUP_FREE_COLONY:
	{
		std::string szButtons = "0=NEVER_MIND";
		if (kActive.canSplitEmpire())
		{
			FOR_EACH_AREA(pLoopArea)
			{
				if (kActive.canSplitArea(*pLoopArea))
					szButtons += CvString::format(",%d=SPLIT_AREA_%d", pLoopArea->getID(), pLoopArea->getID()).c_str();
			}
		}
		FOR_EACH_CITY(pLoopCity, kActive)
		{
			PlayerTypes const eLibPlayer = pLoopCity->getLiberationPlayer();
			if (eLibPlayer != NO_PLAYER && !GET_TEAM(kActive.getTeam()).isAtWar(TEAMID(eLibPlayer)))
				szButtons += CvString::format(",%d=LIBERATE_CITY_%d", -pLoopCity->getID(), pLoopCity->getID()).c_str();
		}
		return szButtons;
	}
	case BUTTONPOPUP_VASSAL_DEMAND_TRIBUTE:
	{
		PlayerTypes const eVassal = (PlayerTypes)kInfo.getData1();
		if (eVassal == NO_PLAYER || !GET_TEAM(eVassal).isVassal(kActive.getTeam()))
			return "";
		std::string szButtons;
		if (GET_PLAYER(eVassal).canTradeNetworkWith(eActive))
		{
			FOR_EACH_ENUM(Bonus)
			{
				if (GET_PLAYER(eVassal).canTradeItem(eActive, TradeData(TRADE_RESOURCES, eLoopBonus), true))
					szButtons += CvString::format("%d=%s,", (int)eLoopBonus, GC.getInfo(eLoopBonus).getType()).c_str();
			}
		}
		return szButtons + CvString::format("%d=NEVER_MIND", GC.getNumBonusInfos()).c_str();
	}
	// <!-- custom: Refusing a master's demand declares war on it (OnOkClicked), which the button's name says, as the window's text does. (Claude code Opus 5.5) -->
	case BUTTONPOPUP_VASSAL_GRANT_TRIBUTE:
		if (kInfo.getData1() == NO_PLAYER || kInfo.getData2() == NO_BONUS || !GET_TEAM(kActive.getTeam()).isVassal(TEAMID((PlayerTypes)kInfo.getData1())))
			return "";
		return "0=GRANT_TRIBUTE,1=REFUSE_AND_DECLARE_WAR";
	default:
		return "";
	}
}

// <!-- custom: Whether iButton is one of getSASPilotPopupButtons' IDs, checked in the DLL before the handler runs so no client can pass a button the game would not offer. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
bool isSASPilotPopupButtonOffered(CvPopupInfo const& kInfo, int iButton)
{
	std::string const szButtons = getSASPilotPopupButtons(kInfo);
	size_t iStart = 0;
	while (iStart < szButtons.length())
	{
		if (atoi(szButtons.c_str() + iStart) == iButton)
			return true;
		size_t const iComma = szButtons.find(',', iStart);
		if (iComma == std::string::npos)
			break;
		iStart = iComma + 1;
	}
	return false;
}

// <!-- custom: launchEventPopup checks an event before showing it and cleans up when it cannot be shown: it rechecks the trigger (advc.001) and deletes the triggered data when the trigger no longer holds or no choice is available.
// A held popup never reaches the launcher, so SASPilot's hold does the same first (Codex's review).
// Not tried on a real event. (Claude code Fable 5.2 + GPT-6.1-Sol) -->
static bool isSASPilotEventPopupLaunchable(CvPopupInfo const& kInfo)
{
	PlayerTypes const eActive = GC.getGame().getActivePlayer();
	if (eActive == NO_PLAYER)
		return false;
	CvPlayer& kActive = GET_PLAYER(eActive);
	EventTriggeredData* pTriggeredData = kActive.getEventTriggered(kInfo.getData1());
	if (pTriggeredData == NULL || pTriggeredData->m_eTrigger == NO_EVENTTRIGGER)
		return false;
	if (kActive.initTriggeredData(pTriggeredData->m_eTrigger) == NULL)
	{
		kActive.deleteEventTriggered(pTriggeredData->getID());
		return false;
	}
	CvEventTriggerInfo const& kTrigger = GC.getInfo(pTriggeredData->m_eTrigger);
	for (int i = 0; i < kTrigger.getNumEvents(); i++)
	{
		if (kActive.canDoEvent((EventTypes)kTrigger.getEvent(i), *pTriggeredData))
			return true;
	}
	kActive.deleteEventTriggered(pTriggeredData->getID());
	return false;
}

void holdSASPilotPopup(CvPopupInfo const& kInfo)
{
	if (kInfo.getButtonPopupType() == BUTTONPOPUP_EVENT && !isSASPilotEventPopupLaunchable(kInfo))
		return;
	for (size_t i = 0; i < g_aSASPilotHeldPopups.size(); i++)
	{
		CvPopupInfo const& kHeld = g_aSASPilotHeldPopups[i];
		if (kHeld.getButtonPopupType() == kInfo.getButtonPopupType() && kHeld.getData1() == kInfo.getData1() && kHeld.getData2() == kInfo.getData2() && kHeld.getData3() == kInfo.getData3() && kHeld.getText() == kInfo.getText())
			return;
	}
	if (g_aSASPilotHeldPopups.size() >= 100)
		removeSASPilotHeldPopup(0);
	g_aSASPilotHeldPopups.push_back(kInfo);
	g_aiSASPilotHeldPopupIds.push_back(g_iSASPilotNextPopupId++);
}

// returns false if popup is not launched
bool CvDLLButtonPopup::launchButtonPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	ButtonPopupTypes const eType = info.getButtonPopupType();
	if (isSASPilotPopupHoldable(eType))
	{
		holdSASPilotPopup(info);
		// <!-- custom: As at the end of this function, so killAll's count of relaunched popups stays right (Codex's review). (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		GET_PLAYER(getActivePlayer()).reportButtonPopupLaunched();
		return false;
	}
	// <advc.706>
	CvGame& kGame = GC.getGame();
	// <!-- custom: BUTTONPOPUP_TEXT has only an informational body and its OK handler performs no action.
	// While AI Auto Play is active, optionally omit only this safe type so unattended runs continue; never auto-accept any popup that represents a gameplay or session decision. See KI#203. (GPT-5.6-Sol) -->
	static const bool bSASAutoDismissAutoPlayInformationalPopups = (GC.getDefineINT("SAS_AIAUTOPLAY_DISMISS_INFO_POPUPS_ON") > 0);
	if (bSASAutoDismissAutoPlayInformationalPopups && kGame.getAIAutoPlay() > 0 && eType == BUTTONPOPUP_TEXT)
	{
		if (gGameRecordLogLevel >= 2) logSASGameRecordAutoPlayPopupDismissed("BUTTONPOPUP_TEXT");
		return false;
	}
	if (kGame.isOption(GAMEOPTION_RISE_FALL))
	{
		if(eType == BUTTONPOPUP_RF_CHOOSECIV)
			return kGame.getRiseFall().launchCivSelectionPopup(pPopup, info);
		if(eType == BUTTONPOPUP_RF_DEFEAT)
			return kGame.getRiseFall().launchDefeatPopup(pPopup, info);
		if(CvPlot::isAllFog())
			return false;
		if(eType == BUTTONPOPUP_RF_RETIRE)
			return kGame.getRiseFall().launchRetirePopup(pPopup, info);
		/*  The EXE launches these popups after human takeover; afterwards(?),
			the AI makes a choice, and the popup is killed once the player clicks
			on it. */
		if ((eType == BUTTONPOPUP_CHOOSEPRODUCTION || eType == BUTTONPOPUP_CHOOSETECH) &&
			kGame.getRiseFall().isBlockPopups())
		{
			return false;
		}
	} // </advc.706>
	FAssert(getActivePlayer() != NO_PLAYER); // K-Mod

	bool bLaunched = false;
	switch (eType)
	{
	case BUTTONPOPUP_TEXT:
		bLaunched = launchTextPopup(pPopup, info);
		break;
	case BUTTONPOPUP_CHOOSEPRODUCTION:
		bLaunched = launchProductionPopup(pPopup, info);
		break;
	case BUTTONPOPUP_CHANGERELIGION:
		bLaunched = launchChangeReligionPopup(pPopup, info);
		break;
	case BUTTONPOPUP_CHOOSEELECTION:
		bLaunched = launchChooseElectionPopup(pPopup, info);
		break;
	case BUTTONPOPUP_DIPLOVOTE:
		bLaunched = launchDiploVotePopup(pPopup, info);
		break;
	case BUTTONPOPUP_RAZECITY:
		bLaunched = launchRazeCityPopup(pPopup, info);
		break;
	case BUTTONPOPUP_DISBANDCITY:
		bLaunched = launchDisbandCityPopup(pPopup, info);
		break;
	case BUTTONPOPUP_CHOOSETECH:
		bLaunched = launchChooseTechPopup(pPopup, info);
		break;
	case BUTTONPOPUP_CHANGECIVIC:
		bLaunched = launchChangeCivicsPopup(pPopup, info);
		break;
	case BUTTONPOPUP_ALARM:
		bLaunched = launchAlarmPopup(pPopup, info);
		break;
	case BUTTONPOPUP_DECLAREWARMOVE:
		bLaunched = launchDeclareWarMovePopup(pPopup, info);
		break;
	case BUTTONPOPUP_CONFIRMCOMMAND:
		bLaunched = launchConfirmCommandPopup(pPopup, info);
		break;
	case BUTTONPOPUP_LOADUNIT:
		bLaunched = launchLoadUnitPopup(pPopup, info);
		break;
	case BUTTONPOPUP_LEADUNIT:
		bLaunched = launchLeadUnitPopup(pPopup, info);
		break;
	case BUTTONPOPUP_DOESPIONAGE:
		bLaunched = launchDoEspionagePopup(pPopup, info);
		break;
	case BUTTONPOPUP_DOESPIONAGE_TARGET:
		bLaunched = launchDoEspionageTargetPopup(pPopup, info);
		break;
	case BUTTONPOPUP_MAIN_MENU:
		bLaunched = launchMainMenuPopup(pPopup, info);
		break;
	case BUTTONPOPUP_CONFIRM_MENU:
		bLaunched = launchConfirmMenu(pPopup, info);
		break;
	case BUTTONPOPUP_PYTHON_SCREEN:
		// so the Popup object is deleted, since it's just a dummy
		bLaunched = false;
		GC.getPythonCaller()->launchPythonScreenPopup(info, pPopup);
		break;
	case BUTTONPOPUP_DEAL_CANCELED:
		bLaunched = launchCancelDeal(pPopup, info);
		break;
	case BUTTONPOPUP_PYTHON:
		bLaunched = launchPythonPopup(pPopup, info);
		break;
	case BUTTONPOPUP_DETAILS:
		bLaunched = launchDetailsPopup(pPopup, info);
		break;
	case BUTTONPOPUP_ADMIN:
		bLaunched = launchAdminPopup(pPopup, info);
		break;
	case BUTTONPOPUP_ADMIN_PASSWORD:
		bLaunched = launchAdminPasswordPopup(pPopup, info);
		break;
	case BUTTONPOPUP_EXTENDED_GAME:
		bLaunched = launchExtendedGamePopup(pPopup, info);
		break;
	case BUTTONPOPUP_DIPLOMACY:
		bLaunched = launchDiplomacyPopup(pPopup, info);
		break;
	case BUTTONPOPUP_ADDBUDDY:
		bLaunched = launchAddBuddyPopup(pPopup, info);
		break;
	case BUTTONPOPUP_FORCED_DISCONNECT:
		bLaunched = launchForcedDisconnectPopup(pPopup, info);
		break;
	case BUTTONPOPUP_PITBOSS_DISCONNECT:
		bLaunched = launchPitbossDisconnectPopup(pPopup, info);
		break;
	case BUTTONPOPUP_KICKED:
		bLaunched = launchKickedPopup(pPopup, info);
		break;
	case BUTTONPOPUP_VASSAL_DEMAND_TRIBUTE:
		bLaunched = launchVassalDemandTributePopup(pPopup, info);
		break;
	case BUTTONPOPUP_VASSAL_GRANT_TRIBUTE:
		bLaunched = launchVassalGrantTributePopup(pPopup, info);
		break;
	case BUTTONPOPUP_EVENT:
		bLaunched = launchEventPopup(pPopup, info);
		break;
	case BUTTONPOPUP_FREE_COLONY:
		bLaunched = launchFreeColonyPopup(pPopup, info);
		break;
	case BUTTONPOPUP_LAUNCH:
		bLaunched = launchLaunchPopup(pPopup, info);
		break;
	case BUTTONPOPUP_FOUND_RELIGION:
		bLaunched = launchFoundReligionPopup(pPopup, info);
		break;
	default:
		FAssert(false);
	}
	// <advc.004x>
	CvPlayer& kPlayer = GET_PLAYER(getActivePlayer());
	/*	Replacing the AS2D_IF_SCREEN_UP audio script that the EXE had played
		(which I've disabled through XML). The sound is unchanged. */
	if (bLaunched)
		kPlayer.playButtonPopupSound("AS2D_IF_BUTTONPOPUP_UP");
	/*	Allow CvPlayer to track relaunched popups (doesn't matter for
		CvPlayer whether the launch was successful) */
	kPlayer.reportButtonPopupLaunched();
	// </advc.004x>
	return bLaunched;
}


bool CvDLLButtonPopup::launchTextPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetBodyString(pPopup, info.getText());
	m_kUI.popupLaunch(pPopup, true, POPUPSTATE_IMMEDIATE);
	return true;
}


bool CvDLLButtonPopup::launchProductionPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CvWString szBuffer;
	CvString szArtFilename;
	CvWString szTemp;

	CvCityAI* pCity = GET_PLAYER(getActivePlayer()).AI_getCity(info.getData1());
	if (pCity == NULL || pCity->isProductionAutomated())
		return false;

	if (GC.getPythonCaller()->isSkipProductionPopup(*pCity))
		return false;

	CvPlayer const& kOwner = GET_PLAYER(pCity->getOwner());
	FAssert(kOwner.isActive());

	UnitTypes eTrainUnit = NO_UNIT;
	BuildingTypes eConstructBuilding = NO_BUILDING;
	ProjectTypes eCreateProject = NO_PROJECT;
	switch (info.getData2())
	{
	case (ORDER_TRAIN):
		eTrainUnit = (UnitTypes)info.getData3();
		break;
	case (ORDER_CONSTRUCT):
		eConstructBuilding = (BuildingTypes)info.getData3();
		break;
	case (ORDER_CREATE):
		eCreateProject = (ProjectTypes)info.getData3();
		break;
	default:
		break;
	}
	bool bFinish = info.getOption1();

	if (eTrainUnit != NO_UNIT)
	{
		if (bFinish)
		{
			szBuffer = gDLL->getText(GC.getInfo(eTrainUnit).isLimited() ?
					"TXT_KEY_POPUP_TRAINED_WORK_ON_NEXT_LIMITED" :
					"TXT_KEY_POPUP_TRAINED_WORK_ON_NEXT",
					GC.getInfo(eTrainUnit).getTextKeyWide(), pCity->getNameKey());
		}
		else
		{
			szBuffer = gDLL->getText(GC.getInfo(eTrainUnit).isLimited() ?
					"TXT_KEY_POPUP_CANNOT_TRAIN_WORK_NEXT_LIMITED" :
					"TXT_KEY_POPUP_CANNOT_TRAIN_WORK_NEXT",
					GC.getInfo(eTrainUnit).getTextKeyWide(), pCity->getNameKey());
		}
		szArtFilename = kOwner.getUnitButton(eTrainUnit);
	}
	else if (eConstructBuilding != NO_BUILDING)
	{
		if (bFinish)
		{
			szBuffer = gDLL->getText(GC.getInfo(eConstructBuilding).isLimited() ?
					"TXT_KEY_POPUP_CONSTRUCTED_WORK_ON_NEXT_LIMITED" :
					"TXT_KEY_POPUP_CONSTRUCTED_WORK_ON_NEXT",
					GC.getInfo(eConstructBuilding).getTextKeyWide(), pCity->getNameKey());
		}
		else
		{
			szBuffer = gDLL->getText(GC.getInfo(eConstructBuilding).isLimited() ?
					"TXT_KEY_POPUP_CANNOT_CONSTRUCT_WORK_NEXT_LIMITED" :
					"TXT_KEY_POPUP_CANNOT_CONSTRUCT_WORK_NEXT",
					GC.getInfo(eConstructBuilding).getTextKeyWide(), pCity->getNameKey());
		}
		szArtFilename = GC.getInfo(eConstructBuilding).getButton();
	}
	else if (eCreateProject != NO_PROJECT)
	{
		if (bFinish)
		{
			if (GC.getInfo(eCreateProject).isSpaceship())
			{
				szBuffer = gDLL->getText("TXT_KEY_POPUP_CREATED_WORK_ON_NEXT_SPACESHIP",
						GC.getInfo(eCreateProject).getTextKeyWide(), pCity->getNameKey());
			}
			else
			{
				szBuffer = gDLL->getText(GC.getInfo(eCreateProject).isLimited() ?
						// <advc.108e>
						(GC.getInfo(eCreateProject).nameNeedsArticle() ?
						"TXT_KEY_POPUP_CREATED_WORK_ON_NEXT_LIMITED_THE" :
						"TXT_KEY_POPUP_CREATED_WORK_ON_NEXT_LIMITED")
						// </advc.108e>
						: "TXT_KEY_POPUP_CREATED_WORK_ON_NEXT",
						GC.getInfo(eCreateProject).getTextKeyWide(), pCity->getNameKey());
			}
		}
		else
		{
			szBuffer = gDLL->getText(GC.getInfo(eCreateProject).isLimited() ?
					"TXT_KEY_POPUP_CANNOT_CREATE_WORK_NEXT_LIMITED" :
					"TXT_KEY_POPUP_CANNOT_CREATE_WORK_NEXT",
					GC.getInfo(eCreateProject).getTextKeyWide(), pCity->getNameKey());
		}
		szArtFilename = GC.getInfo(eCreateProject).getButton();
	}
	else
	{
		szBuffer = gDLL->getText("TXT_KEY_POPUP_WHAT_TO_BUILD", pCity->getNameKey());
		szArtFilename = ARTFILEMGR.getInterfaceArtInfo("INTERFACE_POPUPBUTTON_PRODUCTION")->getPath();
	}

	m_kUI.popupSetHeaderString(pPopup, szBuffer, DLL_FONT_LEFT_JUSTIFY);

	if (GC.getPythonCaller()->isShowExamineButton(*pCity))
	{
		int iExamineCityID = 0;
		iExamineCityID = std::max(iExamineCityID, GC.getNumUnitInfos());
		iExamineCityID = std::max(iExamineCityID, GC.getNumBuildingInfos());
		iExamineCityID = std::max(iExamineCityID, GC.getNumProjectInfos());
		iExamineCityID = std::max(iExamineCityID, GC.getNumProcessInfos());
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_POPUP_EXAMINE_CITY").c_str(),
				ARTFILEMGR.getInterfaceArtPath("INTERFACE_BUTTONS_CITYSELECTION"),
				iExamineCityID,
				//WIDGET_GENERAL, -1, -1,
				// advc.186b (for BULL - Zoom City Details):
				WIDGET_EXAMINE_CITY, getActivePlayer(), info.getData1(),
				true, POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
	}
	// Were never read before being reassigned
	/*UnitTypes eProductionUnit = pCity->getProductionUnit();
	BuildingTypes eProductionBuilding = pCity->getProductionBuilding();*/
	ProjectTypes eProductionProject = pCity->getProductionProject();
	ProcessTypes eProductionProcess = pCity->getProductionProcess();

	int iNumBuilds = 0;

	UnitTypes eProductionUnit = GC.getPythonCaller()->recommendedUnit(*pCity);
	BuildingTypes eProductionBuilding = GC.getPythonCaller()->recommendedBuilding(*pCity);

	if (eProductionUnit == NO_UNIT)
	{
		eProductionUnit = pCity->AI_bestUnit(true,
				eProductionBuilding == NO_BUILDING ? NO_ADVISOR :
				GC.getInfo(eProductionBuilding).getAdvisorType());
	}

	if (eProductionBuilding == NO_BUILDING)
	{
		eProductionBuilding = pCity->AI_bestBuilding(0, 50, true,
				eProductionUnit == NO_UNIT ? NO_ADVISOR :
				GC.getInfo(eProductionUnit).getAdvisorType());
	}

	if (eProductionUnit != NO_UNIT)
	{
		int iTurns = pCity->getProductionTurnsLeft(eProductionUnit, 0);
		// advc.004x:
		iTurns = pCity->sanitizeProductionTurns(iTurns, ORDER_TRAIN, eProductionUnit);
		CvUnitInfo const& kInfo = GC.getInfo(eProductionUnit);
		szBuffer = gDLL->getText("TXT_KEY_POPUP_RECOMMENDED", kInfo.getTextKeyWide(), iTurns,
				GC.getInfo(kInfo.getAdvisorType()).getTextKeyWide());
		m_kUI.popupAddGenericButton(pPopup, szBuffer,
				kOwner.getUnitButton(eProductionUnit),
				kInfo.getUnitClassType(), WIDGET_TRAIN,
				kInfo.getUnitClassType(), pCity->getID(), true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
		iNumBuilds++;
	}

	if (eProductionBuilding != NO_BUILDING)
	{
		int iTurns = pCity->getProductionTurnsLeft(eProductionBuilding, 0);
		// advc.004x:
		iTurns = pCity->sanitizeProductionTurns(iTurns, ORDER_CONSTRUCT, eProductionBuilding);
		CvBuildingInfo const& kInfo = GC.getInfo(eProductionBuilding);
		szBuffer = gDLL->getText("TXT_KEY_POPUP_RECOMMENDED", kInfo.getTextKeyWide(), iTurns,
				GC.getInfo(kInfo.getAdvisorType()).getTextKeyWide());
		m_kUI.popupAddGenericButton(pPopup, szBuffer,
				kInfo.getButton(), kInfo.getBuildingClassType(), WIDGET_CONSTRUCT,
				kInfo.getBuildingClassType(), pCity->getID(), true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
		iNumBuilds++;
	}

	if (eProductionProject != NO_PROJECT)
	{
		int iTurns = pCity->getProductionTurnsLeft(eProductionProject, 0);
		// advc.004x:
		iTurns = pCity->sanitizeProductionTurns(iTurns, ORDER_CREATE, eProductionProject);
		CvProjectInfo const& kInfo = GC.getInfo(eProductionProject);
		szBuffer = gDLL->getText("TXT_KEY_POPUP_RECOMMENDED_NO_ADV",
				kInfo.getTextKeyWide(), iTurns);
		m_kUI.popupAddGenericButton(pPopup, szBuffer,
				kInfo.getButton(), eProductionProject, WIDGET_CREATE,
				eProductionProject, pCity->getID(), true, POPUP_LAYOUT_STRETCH,
				DLL_FONT_LEFT_JUSTIFY);
		iNumBuilds++;
	}

	if (eProductionProcess != NO_PROCESS)
	{
		CvProcessInfo const& kInfo = GC.getInfo(eProductionProcess);
		szBuffer = gDLL->getText("TXT_KEY_POPUP_RECOMMENDED_NO_ADV_OR_TURNS",
				kInfo.getTextKeyWide());
		m_kUI.popupAddGenericButton(pPopup, szBuffer,
				kInfo.getButton(), eProductionProcess, WIDGET_MAINTAIN,
				eProductionProcess, pCity->getID(), true, POPUP_LAYOUT_STRETCH,
				DLL_FONT_LEFT_JUSTIFY);
		iNumBuilds++;
	}
	CvCivilization const& kCiv = pCity->getCivilization(); // advc.003w
	for (int i = 0; i < kCiv.getNumUnits(); i++)
	{
		UnitTypes eLoopUnit = kCiv.unitAt(i);
		if (eLoopUnit == eProductionUnit || !pCity->canTrain(eLoopUnit))
			continue; // advc
		UnitClassTypes eUnitClass = kCiv.unitClassAt(i);
		int iTurns = pCity->getProductionTurnsLeft(eLoopUnit, 0);
		// advc.004x:
		iTurns = pCity->sanitizeProductionTurns(iTurns, ORDER_TRAIN, eLoopUnit);
		szBuffer.Format(L"%s (%d)", GC.getInfo(eLoopUnit).getDescription(), iTurns);
		m_kUI.popupAddGenericButton(pPopup, szBuffer,
				kOwner.getUnitButton(eLoopUnit), eUnitClass,
				WIDGET_TRAIN, eUnitClass, pCity->getID(), true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
		iNumBuilds++;

	}
	for (int i = 0; i < kCiv.getNumBuildings(); i++)
	{
		BuildingTypes eLoopBuilding = kCiv.buildingAt(i);
		if (eLoopBuilding == eProductionBuilding || !pCity->canConstruct(eLoopBuilding))
			continue; // advc
		BuildingClassTypes eBuildingClass = kCiv.buildingClassAt(i);
		int iTurns = pCity->getProductionTurnsLeft(eLoopBuilding, 0);
		// advc.004x:
		iTurns = pCity->sanitizeProductionTurns(iTurns, ORDER_CONSTRUCT, eLoopBuilding);
		szBuffer.Format(L"%s (%d)", GC.getInfo(eLoopBuilding).getDescription(), iTurns);
		m_kUI.popupAddGenericButton(pPopup, szBuffer,
				GC.getInfo(eLoopBuilding).getButton(), eBuildingClass,
				WIDGET_CONSTRUCT, eBuildingClass, pCity->getID(), true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
		iNumBuilds++;
	}
	FOR_EACH_ENUM(Project)
	{
		if (eLoopProject == eProductionProject || !pCity->canCreate(eLoopProject))
			continue; // advc
		int iTurns = pCity->getProductionTurnsLeft(eLoopProject, 0);
		// advc.004x:
		iTurns = pCity->sanitizeProductionTurns(iTurns, ORDER_CREATE, eLoopProject);
		szBuffer.Format(L"%s (%d)", GC.getInfo(eLoopProject).getDescription(), iTurns);
		m_kUI.popupAddGenericButton(pPopup, szBuffer,
				GC.getInfo(eLoopProject).getButton(), eLoopProject, WIDGET_CREATE, eLoopProject,
				pCity->getID(), true, POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
		iNumBuilds++;
	}
	FOR_EACH_ENUM(Process)
	{
		if (eLoopProcess == eProductionProcess || !pCity->canMaintain(eLoopProcess))
			continue; // advc
		m_kUI.popupAddGenericButton(pPopup,
				GC.getInfo(eLoopProcess).getDescription(),
				GC.getInfo(eLoopProcess).getButton(), eLoopProcess, WIDGET_MAINTAIN,
				eLoopProcess, pCity->getID(), true, POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
		iNumBuilds++;
	}

	if (iNumBuilds <= 0)
	{	// city cannot build anything, so don't show popup after all
		return false;
	}

	m_kUI.popupSetPopupType(pPopup, POPUPEVENT_PRODUCTION, szArtFilename);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_MINIMIZED, 252);

	switch (info.getData2())
	{	// advc.004x: Play the sounds via CvPlayer
	case ORDER_TRAIN:
		kOwner.playButtonPopupSound(GC.getInfo((UnitTypes)info.getData3()).
				getArtInfo(0, kOwner.getCurrentEra(), NO_UNIT_ARTSTYLE)->
				getTrainSound());
		break;

	case ORDER_CONSTRUCT:
		kOwner.playButtonPopupSound(GC.getInfo((BuildingTypes)info.getData3()).
				getConstructSound());
		break;

	case ORDER_CREATE:
		kOwner.playButtonPopupSound(GC.getInfo((ProjectTypes)info.getData3()).
				getCreateSound());
		break;

	default: break;
	}

	return true;
}


bool CvDLLButtonPopup::launchChangeReligionPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CvWString szTemp;
	ReligionTypes eReligion = (ReligionTypes)info.getData1();

	if (eReligion == NO_RELIGION)
	{
		FAssert(false);
		return false;
	}

	CvPlayer& kActivePlayer = GET_PLAYER(getActivePlayer());
	if (!kActivePlayer.canConvert(eReligion))
	{
		return false;
	}

	CvWString szBuffer;
	szBuffer = gDLL->getText("TXT_KEY_POPUP_RELIGION_SPREAD",
			GC.getInfo(eReligion).getTextKeyWide());
	if (kActivePlayer.getStateReligionHappiness() != 0)
	{
		if (kActivePlayer.getStateReligionHappiness() > 0)
		{
			szBuffer += gDLL->getText("TXT_KEY_POPUP_CONVERTING_EFFECTS",
					kActivePlayer.getStateReligionHappiness(),
					gDLL->getSymbolID(HAPPY_CHAR), GC.getInfo(eReligion).getChar());
		}
		else
		{
			szBuffer += gDLL->getText("TXT_KEY_POPUP_CONVERTING_EFFECTS",
					-kActivePlayer.getStateReligionHappiness(),
					gDLL->getSymbolID(UNHAPPY_CHAR), GC.getInfo(eReligion).getChar());
		}
	}
	szBuffer += gDLL->getText("TXT_KEY_POPUP_LIKE_TO_CONVERT");
	m_kUI.popupSetBodyString(pPopup, szBuffer);

	szBuffer = gDLL->getText("TXT_KEY_POPUP_CONVERT_RELIGION");
	int iAnarchyLength = kActivePlayer.getReligionAnarchyLength();
	if (iAnarchyLength > 0)
	{
		szBuffer += gDLL->getText("TXT_KEY_POPUP_TURNS_OF_ANARCHY", iAnarchyLength);
	}
	// <!-- custom: Give both buttons their existing IDs explicitly from the shared catalog; the former implicit second ID must not drift from response decoding if construction is edited. (GPT-6.1-Sol) -->
	m_kUI.popupAddGenericButton(pPopup, szBuffer, NULL, SAS_POPUP_RELIGION_CONVERT);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_NO_CONVERSION").c_str(), NULL, SAS_POPUP_RELIGION_DECLINE_CONVERSION);
	m_kUI.popupSetPopupType(pPopup, POPUPEVENT_RELIGION,
			ARTFILEMGR.getInterfaceArtPath("INTERFACE_POPUPBUTTON_RELIGION"));
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_MINIMIZED);
	return true;
}


bool CvDLLButtonPopup::launchChooseElectionPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	VoteSelectionData* pVoteSelectionData = GC.getGame().getVoteSelection(info.getData1());
	if(NULL == pVoteSelectionData)
		return false;
	VoteSourceTypes eVoteSource = pVoteSelectionData->eVoteSource;
	m_kUI.popupSetBodyString(pPopup, GC.getInfo(eVoteSource).getPopupText());
	for(int iI = 0; iI < (int)pVoteSelectionData->aVoteOptions.size(); iI++)
	{
		m_kUI.popupAddGenericButton(pPopup,
				pVoteSelectionData->aVoteOptions[iI].szText, NULL, iI, WIDGET_GENERAL);
	}
	// advc.178:
	bool bEarlyElection = (GC.getGame().getSecretaryGeneralTimer(eVoteSource) > 0);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText(
			bEarlyElection ? "TXT_KEY_EARLY_ELECTION" : // advc.178
			// <!-- custom: None was numbered GC.getNumVoteInfos(), 22, which is also a proposal's number once there are more than 22, so clicking it proposed that one; the number after the last proposal never is. See KI#632. (ChatGPT-5.6-Sol + Claude code Opus 5.5) -->
			"TXT_KEY_NONE").c_str(), NULL, (int)pVoteSelectionData->aVoteOptions.size(), WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);
	return true;
}


bool CvDLLButtonPopup::launchDiploVotePopup(CvPopup* pPopup, CvPopupInfo &info)
{
	VoteTriggeredData const* pVoteTriggered = GC.getGame().
			getVoteTriggered(info.getData1());
	if (pVoteTriggered == NULL)
	{
		FAssert(false);
		return false;
	}

	VoteTypes const eVote = pVoteTriggered->kVoteOption.eVote;
	VoteSourceTypes const eVoteSource = pVoteTriggered->eVoteSource;

	TeamTypes eMasterTeam = NO_TEAM;
	bool bEligible = false;

	m_kUI.popupSetHeaderString(pPopup, GC.getInfo(eVoteSource).getDescription());
	m_kUI.popupSetBodyString(pPopup, pVoteTriggered->kVoteOption.szText);
	if (GC.getGame().isTeamVote(eVote))
	{	// <advc> Replacing a loop
		eMasterTeam = GET_TEAM(getActiveTeam()).getMasterTeam();
		if (eMasterTeam == getActiveTeam() ||
			!GC.getGame().isTeamVoteEligible(eMasterTeam, eVoteSource))
		{
			eMasterTeam = NO_TEAM;
		} // </advc>
		for (TeamIter<MAJOR_CIV> itTeam; itTeam.hasNext(); ++itTeam)
		{
			if (!GC.getGame().isTeamVoteEligible(itTeam->getID(), eVoteSource))
				continue;
			if (eMasterTeam == NO_TEAM || eMasterTeam == itTeam->getID() ||
				itTeam->isActive())
			{
				m_kUI.popupAddGenericButton(pPopup, itTeam->getName().GetCString(),
						NULL, itTeam->getID(), WIDGET_GENERAL);
				bEligible = true;
			}
		}
	}
	else
	{
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_YES").c_str(),
				NULL, PLAYER_VOTE_YES, WIDGET_GENERAL);
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_NO").c_str(),
				NULL, PLAYER_VOTE_NO, WIDGET_GENERAL);
		if (GET_PLAYER(getActivePlayer()).canDefyResolution(
			eVoteSource, pVoteTriggered->kVoteOption))
		{
			m_kUI.popupAddGenericButton(pPopup,
					gDLL->getText("TXT_KEY_POPUP_VOTE_NEVER").c_str(),
					NULL, PLAYER_VOTE_NEVER, WIDGET_GENERAL);
		}
		bEligible = true;
	}
	if (eMasterTeam == NO_TEAM || !bEligible)
	{
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_POPUP_ABSTAIN").c_str(),
				NULL, PLAYER_VOTE_ABSTAIN, WIDGET_GENERAL);
	}
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);
	return true;
}


bool CvDLLButtonPopup::launchRazeCityPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CvPlayer& kPlayer = GET_PLAYER(getActivePlayer());

	CvCity* pNewCity = kPlayer.getCity(info.getData1());
	if (pNewCity == NULL)
	{
		FAssert(false);
		return false;
	}

	// <!-- custom: make these static const for performance optimization as advised by chatgpt 5 too. -->
	static const bool bPlayerAlwaysRazesCities = (GC.getDefineINT("PLAYER_ALWAYS_RAZES_CITIES") != 0);

	if (bPlayerAlwaysRazesCities)
	{
		kPlayer.raze(*pNewCity);
		return false;
	}

	int iCaptureGold = info.getData3();
	bool bRaze = kPlayer.canRaze(*pNewCity);
	// advc: Was still named "eHighestCulturePlayer" as in Vanilla Civ 4
	PlayerTypes eLiberationPlayer = (PlayerTypes)info.getData2();
	// advc: Other bGift checks deleted; now implied by eLiberationPlayer.
	bool bGift = (eLiberationPlayer != NO_PLAYER);
	CvWString szBuffer;
	if (iCaptureGold > 0)
		szBuffer = gDLL->getText("TXT_KEY_POPUP_GOLD_CITY_CAPTURE", iCaptureGold, pNewCity->getNameKey());
	else szBuffer = gDLL->getText("TXT_KEY_POPUP_CITY_CAPTURE_KEEP", pNewCity->getNameKey());

	m_kUI.popupSetBodyString(pPopup, szBuffer);
	CvWString szKeep = gDLL->getText("TXT_KEY_POPUP_KEEP_CAPTURED_CITY");
	// <advc.ctr> Notify player that the liberation target will change
	PlayerTypes eFutureLiberationPlayer = pNewCity->getLiberationPlayer(false);
	if (bGift && eLiberationPlayer != eFutureLiberationPlayer)
	{
		szKeep.append(NEWLINE);
		if (eFutureLiberationPlayer == NO_PLAYER)
		{
			szKeep.append(gDLL->getText("TXT_KEY_POPUP_LIBERATION_NOTE_NONE",
					GET_PLAYER(eLiberationPlayer).getCivilizationDescriptionKey()));
		}
		else
		{
			szKeep.append(gDLL->getText("TXT_KEY_POPUP_LIBERATION_NOTE_OTHER",
					GET_PLAYER(eFutureLiberationPlayer).getCivilizationDescriptionKey()));
		}
	} // </advc.ctr>
	m_kUI.popupAddGenericButton(pPopup, szKeep, NULL, 0, WIDGET_GENERAL);

	if (bRaze)
	{
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_RAZE_CAPTURED_CITY"),
				NULL, 1, WIDGET_GENERAL);
	}
	if (bGift)
	{	// <advc.ctr> 
		bool bReturnCity = pNewCity->isEverOwned(eLiberationPlayer);
		szBuffer = gDLL->getText(bReturnCity ? "TXT_KEY_POPUP_RETURN_ALLIED_CITY" :
				"TXT_KEY_POPUP_LIBERATE_ALLIED_CITY", // </advc.ctr>
				GET_PLAYER(eLiberationPlayer).getCivilizationDescriptionKey());
		m_kUI.popupAddGenericButton(pPopup, szBuffer, NULL, 2, WIDGET_GENERAL, 2, eLiberationPlayer);
	}
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_CITY_WARNING_ANSWER3"),
			NULL, 3, WIDGET_GENERAL, -1, -1);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);
	//m_kUI.playGeneralSound("AS2D_CITYCAPTURE"); // K-Mod: handled by CvPlayer::acquireCity now

	return true;
}

bool CvDLLButtonPopup::launchDisbandCityPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CvPlayer const& kPlayer = GET_PLAYER(getActivePlayer());

	CvCity* pNewCity = kPlayer.getCity(info.getData1());
	if (pNewCity == NULL)
	{
		FAssert(pNewCity != NULL);
		return false;
	}

	CvWString szBuffer;
	szBuffer = gDLL->getText("TXT_KEY_POPUP_FLIPPED_CITY_KEEP", pNewCity->getNameKey());
	m_kUI.popupSetBodyString(pPopup, szBuffer);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_KEEP_FLIPPED_CITY").c_str(),
			NULL, 0, WIDGET_GENERAL);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_DISBAND_FLIPPED_CITY").c_str(),
			NULL, 1, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	kPlayer.playButtonPopupSound("AS2D_CULTUREFLIP"); // advc.004x (was m_kUI.playGeneralSound)

	return true;
}

bool CvDLLButtonPopup::launchChooseTechPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CvPlayerAI& kActivePlayer = GET_PLAYER(getActivePlayer());

	if (GC.getPythonCaller()->isSkipResearchPopup(kActivePlayer.getID()))
		return false;

	int iDiscover = info.getData1();
	CvWString szHeader = info.getText();
	if (szHeader.empty())
	{
		szHeader = (iDiscover > 0) ? gDLL->getText("TXT_KEY_POPUP_CHOOSE_TECH").c_str() :
				gDLL->getText("TXT_KEY_POPUP_RESEARCH_NEXT").c_str();
	}
	m_kUI.popupSetHeaderString(pPopup, szHeader, DLL_FONT_LEFT_JUSTIFY);
	if (iDiscover == 0)
	{
		if (GC.getPythonCaller()->isShowTechChooserButton(kActivePlayer.getID()))
		{
			// Allow user to Jump to the Tech Chooser
			m_kUI.popupAddGenericButton(pPopup,
					gDLL->getText("TXT_KEY_POPUP_SEE_BIG_PICTURE").c_str(),
					ARTFILEMGR.getInterfaceArtPath("INTERFACE_POPUPBUTTON_TECH"),
					GC.getNumTechInfos(), WIDGET_GENERAL, -1, MAX_INT, true,
					POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
			// Note: This button is NOT supposed to close the popup!!
		}
	}
	TechTypes eBestTech = GC.getPythonCaller()->recommendedTech(kActivePlayer.getID(), true);
	TechTypes eNextBestTech = NO_TECH;
	if (eBestTech == NO_TECH)
		eBestTech = kActivePlayer.AI_bestTech(1, (iDiscover > 0), true);
	if (eBestTech != NO_TECH)
	{
		eNextBestTech = GC.getPythonCaller()->recommendedTech(kActivePlayer.getID(),
				false, eBestTech);
		if (eNextBestTech == NO_TECH)
		{
			eNextBestTech = kActivePlayer.AI_bestTech(1, iDiscover > 0, true,
					eBestTech, (AdvisorTypes)GC.getInfo(eBestTech).getAdvisorType());
		}
	}
	int iNumTechs = 0;
	for (int iPass = 0; iPass < 2; iPass++)
	{
		FOR_EACH_ENUM2(Tech, eTech)
		{
			if((eTech == eBestTech || eTech == eNextBestTech) != (iPass == 0))
				continue; // advc
			if(!kActivePlayer.canResearch(eTech))
				continue; // advc

			CvWString szBuffer;
			// <advc.004x>
			int iTurnsLeft = kActivePlayer.getResearchTurnsLeft(eTech, true);
			if(iDiscover > 0 || iTurnsLeft >= 0) // </advc.004x>
			{
				szBuffer.Format(L"%s (%d)", GC.getInfo(eTech).getDescription(),
						(iDiscover > 0 ? 0 : iTurnsLeft));
			} // advc.004x:
			else szBuffer.Format(L"%s", GC.getInfo(eTech).getDescription());

			if(eTech == eBestTech || eTech == eNextBestTech)
			{
				szBuffer += gDLL->getText("TXT_KEY_POPUP_RECOMMENDED_ONLY_ADV",
						GC.getInfo((AdvisorTypes)(GC.getInfo(eTech).
						getAdvisorType())).getTextKeyWide());
			}

			CvString szButton = GC.getInfo(eTech).getButton();
			CvGame const& kGame = GC.getGame();
			FOR_EACH_ENUM2(Religion, eReligion)
			{
				if (GC.getInfo(eReligion).getTechPrereq() == eTech &&
					!kGame.isReligionSlotTaken(eReligion))
				{
					szButton = (kGame.isOption(GAMEOPTION_PICK_RELIGION) ?
							GC.getInfo(eReligion).getGenericTechButton() :
							GC.getInfo(eReligion).getTechButton());
					break;
				}
			}
			m_kUI.popupAddGenericButton(pPopup, szBuffer,
					szButton, eTech, WIDGET_RESEARCH, eTech, iDiscover, true,
					POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
			iNumTechs++;
		}
	}
	if (iNumTechs <= 0)
	{
		// player cannot research anything, so don't show this popup after all
		return false;
	}
	m_kUI.popupSetPopupType(pPopup, POPUPEVENT_TECHNOLOGY,
			ARTFILEMGR.getInterfaceArtPath("INTERFACE_POPUPBUTTON_TECH"));
	m_kUI.popupLaunch(pPopup, false, iDiscover > 0 ?
			POPUPSTATE_QUEUED : POPUPSTATE_MINIMIZED);
	return true;
}

bool CvDLLButtonPopup::launchChangeCivicsPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CivicOptionTypes const eCivicOption = (CivicOptionTypes)info.getData1();
	CivicTypes const eCivic = (CivicTypes)info.getData2();
	bool bValid = false;
	bool bStartButton = true; // advc.004o
	CvPlayer const& kActivePlayer = GET_PLAYER(getActivePlayer());
	CivicMap aeNewCivics;
	if (eCivic != NO_CIVIC)
	{
		kActivePlayer.getCivics(aeNewCivics);
		aeNewCivics.set(eCivicOption, eCivic);
		if (kActivePlayer.canRevolution(aeNewCivics))
		{
			bValid = true;
			// <advc.004o>
			FOR_EACH_ENUM(Civic)
			{
				if (eLoopCivic != aeNewCivics.get(GC.getInfo(eLoopCivic).getCivicOptionType()) &&
					!kActivePlayer.isCivic(eLoopCivic) &&
					kActivePlayer.canDoCivics(eLoopCivic))
				{
					bStartButton = false;
					break;
				}
			} // </advc.004o>
		}
	}
	else bValid = true;

	if (bValid)
	{
		CvWString szBuffer;
		if (eCivic != NO_CIVIC)
		{
			szBuffer = gDLL->getText("TXT_KEY_POPUP_NEW_CIVIC",
					GC.getInfo(eCivic).getTextKeyWide());
			if (!CvWString(GC.getInfo(eCivic).getStrategy()).empty())
			{
				CvWString szTemp;
				szTemp.Format(L" (%s)", GC.getInfo(eCivic).getStrategy());
				szBuffer += szTemp;
			}
			szBuffer += gDLL->getText("TXT_KEY_POPUP_START_REVOLUTION");
			m_kUI.popupSetBodyString(pPopup, szBuffer);
			// <advc.004o>
			if(bStartButton || GC.getInfo(GC.getGame().getGameSpeedType()).
				/*  "> 100" would leave the get-started button alone on Epic and
					Marathon. That's what I meant to do initially, but now
					I think the button shouldn't be there in any case, so,
					1000 is just an arbitrary high number. */
				getAnarchyPercent() > 1000) // </advc.004o>
			{
				szBuffer = gDLL->getText("TXT_KEY_POPUP_YES_START_REVOLUTION");
				int iAnarchyLength = GET_PLAYER(getActivePlayer()).
						getCivicAnarchyLength(aeNewCivics);
				if (iAnarchyLength > 0)
				{
					szBuffer += gDLL->getText("TXT_KEY_POPUP_TURNS_OF_ANARCHY",
							iAnarchyLength);
				}
				// <!-- custom: Explicit shared button IDs retain AdvCiv's optional adoption button and its existing 0/1/2 protocol even when adoption is omitted. (GPT-6.1-Sol) -->
				m_kUI.popupAddGenericButton(pPopup, szBuffer, NULL, SAS_POPUP_CIVIC_ADOPT_CIVIC, WIDGET_GENERAL);
			} // advc.004o
		}
		else
		{
			/*  <advc.001> The EXE tries to show the first-revolution pop-up twice
				when playing Advanced Start in a later era; perhaps also with
				other settings. */
			if (GC.getGame().getGameTurn() != GC.getGame().getStartTurn())
				return false; // </advc.001>
			m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_POPUP_FIRST_REVOLUTION"));
		}

		// <!-- custom: Retain these explicit shared IDs independently of whether the optional adoption button was shown; list position is not the button protocol. (GPT-6.1-Sol) -->
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_POPUP_OLD_WAYS_BEST").c_str(), NULL, SAS_POPUP_CIVIC_DECLINE_CIVIC, WIDGET_GENERAL);
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_POPUP_SEE_BIG_PICTURE").c_str(), NULL, SAS_POPUP_CIVIC_OPEN_POLICY_ADVISOR, WIDGET_GENERAL);
		m_kUI.popupSetPopupType(pPopup,
				POPUPEVENT_CIVIC, ARTFILEMGR.getInterfaceArtPath("INTERFACE_POPUPBUTTON_CIVICS"));
		m_kUI.popupLaunch(pPopup, false, POPUPSTATE_MINIMIZED);
	}

	return (bValid);
}


bool CvDLLButtonPopup::launchAlarmPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	//m_kUI.playGeneralSound("AS2D_ALARM");
	GET_PLAYER(getActivePlayer()).playButtonPopupSound("AS2D_ALARM"); // advc.004x

	m_kUI.popupSetHeaderString(pPopup, gDLL->getText("TXT_KEY_POPUP_ALARM_TITLE").c_str());
	m_kUI.popupSetBodyString(pPopup, info.getText());
	m_kUI.popupLaunch(pPopup, true, POPUPSTATE_IMMEDIATE);

	return true;
}


bool CvDLLButtonPopup::launchDeclareWarMovePopup(CvPopup* pPopup, CvPopupInfo &info)
{
	TeamTypes eRivalTeam = (TeamTypes)info.getData1();
	int iX = info.getData2();
	int iY = info.getData3();
	FAssert(eRivalTeam != NO_TEAM);

	PlayerTypes eRivalPlayer = NO_PLAYER; // advc.130h

	CvWString szBuffer;
	CvTeam const& kActiveTeam = GET_TEAM(getActiveTeam());
	CvPlot* pPlot = GC.getMap().plot(iX, iY);
	if (pPlot != NULL && pPlot->getTeam() == eRivalTeam)
	{
		szBuffer = gDLL->getText("TXT_KEY_POPUP_ENTER_LANDS_WAR",
				GET_PLAYER(pPlot->getOwner()).getCivilizationAdjective());
		eRivalPlayer = pPlot->getOwner(); // advc.130h
		if (kActiveTeam.isOpenBordersTrading())
			szBuffer += gDLL->getText("TXT_KEY_POPUP_ENTER_WITH_OPEN_BORDERS");
	}
	else
	{
		szBuffer = gDLL->getText("TXT_KEY_POPUP_DOES_THIS_MEAN_WAR",
				GET_TEAM(eRivalTeam).getName().GetCString());
	}
	/*  <advc.130h> Overlaps with code in CvTeam::declareWar, CvTeam::getDefensivePower,
		MilitaryAnalyst and perhaps further places.
		Tbd.: Put (efficient) code for anticipating the effects of a DoW in a single place. */
	std::vector<PlayerTypes> aeTargets;
	for (PlayerIter<MAJOR_CIV,KNOWN_POTENTIAL_ENEMY_OF> it(kActiveTeam.getID());
		it.hasNext(); ++it)
	{
		if(GET_TEAM(it->getTeam()).getMasterTeam() == GET_TEAM(eRivalTeam).getMasterTeam())
			aeTargets.push_back(it->getID());
	}
	std::vector<PlayerTypes> aeDP;
	std::vector<PlayerTypes> aeDisapproving;
	bool bReceivedTribute = false; // advc.130o
	for(size_t i = 0; i < aeTargets.size(); i++)
	{
		for (PlayerAIIter<MAJOR_CIV,KNOWN_POTENTIAL_ENEMY_OF> it(kActiveTeam.getID());
			it.hasNext(); ++it)
		{
			CvPlayerAI const& kPlayer = *it;
			if(GET_TEAM(GET_PLAYER(aeTargets[i]).getMasterTeam()).isDefensivePact(
				kPlayer.getTeam()))
			{
				aeDP.push_back(kPlayer.getID());
			}
			if(!kPlayer.isHuman() && kPlayer.AI_disapprovesOfDoW(kActiveTeam.getID(),
				TEAMID(aeTargets[i])))
			{
				aeDisapproving.push_back(kPlayer.getID());
			}
			// <advc.130o>
			if(!bReceivedTribute &&
				kActiveTeam.isHuman() && !GET_PLAYER(aeTargets[i]).isHuman() &&
				GET_TEAM(eRivalTeam).AI_getMemoryCount(kActiveTeam.getID(), MEMORY_MADE_DEMAND) > 0)
			{
				bReceivedTribute = true;
			} // </advc.130o>
		}
	}
	::removeDuplicates(aeDP);
	::removeDuplicates(aeDisapproving);
	bool bFirst = true;
	/*  If eRivalPlayer is set, it means that the DoW popup has only mentioned one
		team member; then the others need to be listed here. */
	uint uiMentioned = (eRivalPlayer != NO_PLAYER ? 1 : GET_TEAM(eRivalTeam).getNumMembers());
	if(aeTargets.size() > uiMentioned)
	{
		szBuffer += NEWLINE;
		bFirst = false;
		szBuffer += NEWLINE + gDLL->getText("TXT_KEY_POPUP_DOW_EXTRA_TARGETS") + NEWLINE;
		bool bFirstInner = true;
		for(size_t i = 0; i < aeTargets.size(); i++)
		{
			if((eRivalPlayer != NO_PLAYER && aeTargets[i] == eRivalPlayer) ||
				(eRivalPlayer == NO_PLAYER && TEAMID(aeTargets[i]) == eRivalTeam))
			{
				continue;
			}
			if(bFirstInner)
				bFirstInner = false;
			else szBuffer += L", ";
			szBuffer += GET_PLAYER(aeTargets[i]).getName();
		}
	}
	// <advc.130o>
	if(bReceivedTribute)
	{
		szBuffer += NEWLINE;
		bFirst = false;
		szBuffer += NEWLINE + gDLL->getText("TXT_KEY_POPUP_DOW_TRIBUTE") + NEWLINE;
	} // </advc.130o>
	if(!aeDP.empty())
	{
		if(bFirst)
		{
			szBuffer += NEWLINE;
			bFirst = false;
		}
		szBuffer += NEWLINE + gDLL->getText("TXT_KEY_POPUP_DOW_DP") + NEWLINE;
		for(size_t i = 0; i < aeDP.size(); i++)
		{
			szBuffer += GET_PLAYER(aeDP[i]).getName();
			if(i < aeDP.size() - 1)
				szBuffer += L", ";
		}
	}
	if(!aeDisapproving.empty())
	{
		if(bFirst)
		{
			szBuffer += NEWLINE;
			bFirst = false;
		}
		szBuffer += NEWLINE + gDLL->getText("TXT_KEY_POPUP_DOW_PENALTIES") + NEWLINE;
		for(size_t i = 0; i < aeDisapproving.size(); i++)
		{
			szBuffer += GET_PLAYER(aeDisapproving[i]).getName();
			if(i < aeDisapproving.size() - 1)
				szBuffer += L", ";
		}
	} // </advc.130h>
	m_kUI.popupSetBodyString(pPopup, szBuffer);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_DECLARE_WAR_YES").c_str(), NULL, 0);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_DECLARE_WAR_NO").c_str());
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);
	return true;
}


bool CvDLLButtonPopup::launchConfirmCommandPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	int iAction = info.getData1();
	CvWString szBuffer;
	szBuffer = gDLL->getText("TXT_KEY_POPUP_ARE_YOU_SURE_ACTION", GC.getActionInfo(iAction).getTextKeyWide());
	m_kUI.popupSetBodyString(pPopup, szBuffer);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_YES").c_str(), NULL, 0);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_NO").c_str());
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}


bool CvDLLButtonPopup::launchLoadUnitPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CvSelectionGroup* pSelectionGroup = m_kUI.getSelectionList();
	if (pSelectionGroup == NULL)
		return false;

	m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_CHOOSE_TRANSPORT"));

	CvPlot* pPlot = pSelectionGroup->plot();
	if (pPlot == NULL)
		return false;

	CvWStringBuffer szBuffer;
	CvUnit* pFirstUnit = NULL;
	int iCount = 1;
	FOR_EACH_UNIT_VAR_IN(pUnit, *pPlot)
	{
		if (!pSelectionGroup->canDoCommand(COMMAND_LOAD_UNIT,
			pUnit->getOwner(), pUnit->getID()))
		{
			continue;
		}
		if (!pFirstUnit)
			pFirstUnit = pUnit;
		szBuffer.clear();
		GAMETEXT.setUnitHelp(szBuffer, pUnit, true);
		szBuffer.append(L", ");
		szBuffer.append(gDLL->getText("TXT_KEY_UNIT_HELP_CARGO_SPACE",
				pUnit->getCargo(), pUnit->cargoSpace()));
		m_kUI.popupAddGenericButton(pPopup, CvWString(szBuffer.getCString()),
				NULL, iCount, WIDGET_GENERAL);
		iCount++;
	}

	if (iCount <= 2)
	{
		if (pFirstUnit)
		{
			GC.getGame().selectionListGameNetMessage(GAMEMESSAGE_DO_COMMAND, COMMAND_LOAD_UNIT, pFirstUnit->getOwner(), pFirstUnit->getID());
		}
		return false;
	}

	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_NEVER_MIND"), NULL, 0, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}


bool CvDLLButtonPopup::launchLeadUnitPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CvSelectionGroup* pSelectionGroup = m_kUI.getSelectionList();
	if (pSelectionGroup == NULL)
		return false;

	CvPlot* pPlot = pSelectionGroup->plot();
	if (pPlot == NULL)
		return false;

	m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_CHOOSE_UNIT_TO_LEAD"));

	CvWStringBuffer szBuffer;
	CvUnit* pFirstUnit = NULL;
	int iCount = 1;
	FOR_EACH_UNIT_VAR_IN(pUnit, *pPlot)
	{
		if (!pUnit->canPromote((PromotionTypes)info.getData1(), info.getData2()))
			continue;
		if (!pFirstUnit)
			pFirstUnit = pUnit;
		szBuffer.clear();
		GAMETEXT.setUnitHelp(szBuffer, pUnit, true);
		m_kUI.popupAddGenericButton(pPopup, CvWString(szBuffer.getCString()),
				NULL, iCount, WIDGET_GENERAL);
		iCount++;
	}

	if (iCount <= 2)
	{
		if (pFirstUnit)
		{
			GC.getGame().selectionListGameNetMessage(GAMEMESSAGE_PUSH_MISSION,
					MISSION_LEAD, pFirstUnit->getID());
		}
		return false;
	}

	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_NEVER_MIND"), NULL, 0, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}

bool CvDLLButtonPopup::launchDoEspionagePopup(CvPopup* pPopup, CvPopupInfo &info)
{
	// <!-- custom: Use an eligible selected Spy rather than the arbitrary selection head, then resolve each listed mission against every selected Spy because their stationary discounts and affordability can differ. See KI#398. See KI#1058. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
	CvSelectionGroup const* pSelectionGroup = m_kUI.getSelectionList();
	CvUnit const* pUnit = (pSelectionGroup == NULL ? NULL : pSelectionGroup->getEspionageUnit());
	if (pUnit == NULL)
		return false;

	CvPlot const* pPlot = pUnit->plot();
	if (pPlot == NULL)
		return false;

	m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_CHOOSE_ESPIONAGE_MISSION"));

	CvWString szBuffer;
	for (int i = 0; i < GC.getNumEspionageMissionInfos(); i++)
	{
		EspionageMissionTypes eLoopMission = (EspionageMissionTypes)i;
		if (GC.getInfo(eLoopMission).isPassive())
			continue;
		CvUnit const* pMissionUnit = pSelectionGroup->getEspionageUnit(eLoopMission);
		if (pMissionUnit == NULL)
			continue;

		if (GC.getInfo(eLoopMission).isTwoPhases())
		{
			szBuffer = GC.getInfo(eLoopMission).getDescription();
			m_kUI.popupAddGenericButton(pPopup, szBuffer,
					ARTFILEMGR.getInterfaceArtPath("ESPIONAGE_BUTTON"),
					eLoopMission, WIDGET_GENERAL);
		}
		else
		{
			int iCost = GET_PLAYER(pUnit->getOwner()).getEspionageMissionCost(
					eLoopMission, pPlot->getOwner(), pPlot, -1, pMissionUnit);
			if (iCost > 0)
			{
				szBuffer = gDLL->getText("TXT_KET_ESPIONAGE_MISSION_COST",
						GC.getInfo(eLoopMission).getTextKeyWide(), iCost);
				m_kUI.popupAddGenericButton(pPopup, szBuffer,
						ARTFILEMGR.getInterfaceArtPath("ESPIONAGE_BUTTON"),
						eLoopMission, WIDGET_HELP_ESPIONAGE_COST, eLoopMission, -1);
			}
		}
	}

	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_NEVER_MIND"),
			ARTFILEMGR.getInterfaceArtPath("INTERFACE_BUTTONS_CANCEL"),
			NO_ESPIONAGEMISSION, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}

bool CvDLLButtonPopup::launchDoEspionageTargetPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	// <!-- custom: Re-resolve selected Spies for the chosen mission and each exact target instead of letting one generic Spy hide targets usable by another. See KI#398. See KI#1058. (ChatGPT-5.6-Sol + GPT-5.6-Sol) -->
	CvSelectionGroup const* pSelectionGroup = m_kUI.getSelectionList();
	CvUnit const* pSpyUnit = (pSelectionGroup == NULL ? NULL : pSelectionGroup->getEspionageUnit());
	if (pSpyUnit == NULL)
		return false;
	CvPlot const& kPlot = pSpyUnit->getPlot();
	PlayerTypes eTargetPlayer = kPlot.getOwner();
	if (eTargetPlayer == NO_PLAYER)
		return false;

	EspionageMissionTypes eMission = (EspionageMissionTypes)info.getData1();
	if (eMission == NO_ESPIONAGEMISSION)
		return false;

	m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_ESPIONAGE_CHOOSE_TARGET"));

	CvPlayer& kPlayer = GET_PLAYER(getActivePlayer());
	CvEspionageMissionInfo& kMission = GC.getInfo(eMission);
	if (kMission.getDestroyBuildingCostFactor() > 0)
	{
		CvCity* pCity = kPlot.getPlotCity();
		if (pCity != NULL)
		{
			for (int iBuilding = 0; iBuilding < GC.getNumBuildingInfos(); ++iBuilding)
			{
				CvUnit const* pTargetSpy = pSelectionGroup->getEspionageUnit(eMission, iBuilding);
				if (pTargetSpy != NULL)
				{
					CvBuildingInfo& kBuilding = GC.getInfo((BuildingTypes)iBuilding);
					if (pCity->getNumRealBuilding((BuildingTypes)iBuilding) > 0)
					{
						int iCost = kPlayer.getEspionageMissionCost(
								eMission, eTargetPlayer, &kPlot, iBuilding, pTargetSpy);
						CvWString szBuffer = gDLL->getText("TXT_KET_ESPIONAGE_MISSION_COST",
								kBuilding.getDescription(), iCost);
						m_kUI.popupAddGenericButton(pPopup, szBuffer, kBuilding.getButton(),
								iBuilding, WIDGET_HELP_ESPIONAGE_COST, eMission, iBuilding);
					}
				}
			}
		}
	}
	else if (kMission.getDestroyUnitCostFactor() > 0)
	{
		FOR_EACH_UNIT_IN(pTargetUnit, kPlot)
		{
			if (pTargetUnit == NULL)
				continue;
			if (pTargetUnit->getTeam() != TEAMID(eTargetPlayer))
				continue;
			CvUnit const* pTargetSpy = pSelectionGroup->getEspionageUnit(eMission, pTargetUnit->getID());
			if (pTargetSpy != NULL)
			{
				int iCost = kPlayer.getEspionageMissionCost(eMission, eTargetPlayer,
							&kPlot, pTargetUnit->getID(), pTargetSpy);
					CvWString szBuffer = gDLL->getText("TXT_KET_ESPIONAGE_MISSION_COST",
							pTargetUnit->getUnitInfo().getDescription(), iCost);
				m_kUI.popupAddGenericButton(pPopup, szBuffer,
						pTargetUnit->getButton(), pTargetUnit->getID(),
						WIDGET_HELP_ESPIONAGE_COST, eMission,
						pTargetUnit->getID());
			}
		}
	}
	else if (kMission.getDestroyProjectCostFactor() > 0)
	{
		FOR_EACH_ENUM(Project)
		{
			CvUnit const* pTargetSpy = pSelectionGroup->getEspionageUnit(eMission, eLoopProject);
			if (pTargetSpy != NULL &&
				GET_TEAM(GET_PLAYER(eTargetPlayer).getTeam()).getProjectCount(
				eLoopProject) > 0)
			{
				int iCost = kPlayer.getEspionageMissionCost(
						eMission, eTargetPlayer, &kPlot, eLoopProject, pTargetSpy);
				CvWString szBuffer = gDLL->getText("TXT_KET_ESPIONAGE_MISSION_COST",
						GC.getInfo(eLoopProject).getDescription(), iCost);
				m_kUI.popupAddGenericButton(pPopup, szBuffer,
						GC.getInfo(eLoopProject).getButton(), eLoopProject,
						WIDGET_HELP_ESPIONAGE_COST, eMission, eLoopProject);
			}
		}
	}
	else if (kMission.getBuyTechCostFactor() > 0)
	{
		FOR_EACH_ENUM(Tech)
		{
			CvUnit const* pTargetSpy = pSelectionGroup->getEspionageUnit(eMission, eLoopTech);
			if (pTargetSpy != NULL)
			{
				int iCost = kPlayer.getEspionageMissionCost(
						eMission, eTargetPlayer, &kPlot, eLoopTech, pTargetSpy);
				CvTechInfo& kTech = GC.getInfo(eLoopTech);
				CvWString szBuffer = gDLL->getText("TXT_KET_ESPIONAGE_MISSION_COST",
						kTech.getDescription(), iCost);
				m_kUI.popupAddGenericButton(pPopup, szBuffer, kTech.getButton(),
						eLoopTech, WIDGET_HELP_ESPIONAGE_COST, eMission, eLoopTech);
			}
		}
	}
	else if (kMission.getSwitchCivicCostFactor() > 0)
	{
		FOR_EACH_ENUM(Civic)
		{
			CvUnit const* pTargetSpy = pSelectionGroup->getEspionageUnit(eMission, eLoopCivic);
			if (pTargetSpy != NULL)
			{
				int iCost = kPlayer.getEspionageMissionCost(
						eMission, eTargetPlayer, &kPlot, eLoopCivic, pTargetSpy);
				CvCivicInfo& kCivic = GC.getInfo(eLoopCivic);
				CvWString szBuffer = gDLL->getText("TXT_KET_ESPIONAGE_MISSION_COST",
						kCivic.getDescription(), iCost);
				m_kUI.popupAddGenericButton(pPopup, szBuffer, kCivic.getButton(),
						eLoopCivic, WIDGET_HELP_ESPIONAGE_COST, eMission, eLoopCivic);
			}
		}
	}
	else if (kMission.getSwitchReligionCostFactor() > 0)
	{
		FOR_EACH_ENUM(Religion)
		{
			CvUnit const* pTargetSpy = pSelectionGroup->getEspionageUnit(eMission, eLoopReligion);
			if (pTargetSpy != NULL)
			{
				int iCost = kPlayer.getEspionageMissionCost(
						eMission, eTargetPlayer, &kPlot, eLoopReligion, pTargetSpy);
				CvReligionInfo& kReligion = GC.getInfo(eLoopReligion);
				CvWString szBuffer = gDLL->getText("TXT_KET_ESPIONAGE_MISSION_COST",
						kReligion.getDescription(), iCost);
				m_kUI.popupAddGenericButton(pPopup, szBuffer, kReligion.getButton(),
						eLoopReligion, WIDGET_HELP_ESPIONAGE_COST, eMission, eLoopReligion);
			}
		}
	}

	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_NEVER_MIND"),
			ARTFILEMGR.getInterfaceArtInfo("INTERFACE_BUTTONS_CANCEL")->getPath(),
			NO_ESPIONAGEMISSION, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}

// <!-- custom: Preserve K-Mod's rationale/example below, updated to the shared SASPopupMenuAction names replacing its private MainMenuOptions enum.
// K-Mod. I've changed the code so that my MainMenuOptions enum types
// are used for the 'generic button' numbers used in this function.
// eg. I've changed this:
// m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_EXIT_TO_DESKTOP").c_str(), NULL,
// 0, WIDGET_GENERAL, 0, 0, true, POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
// to this:
// m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_EXIT_TO_DESKTOP").c_str(), NULL,
// SAS_POPUP_MENU_EXIT_TO_DESKTOP, WIDGET_GENERAL, SAS_POPUP_MENU_EXIT_TO_DESKTOP, 0, true, POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
// (K-Mod + GPT-6.1-Sol) -->
bool CvDLLButtonPopup::launchMainMenuPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetStyle(pPopup, "Window_NoTitleBar_Style");

	// 288,72
	m_kUI.popupAddDDS(pPopup, "Resource/Temp/civ4_title_small.dds", 192, 48);

	m_kUI.popupAddSeparator(pPopup);

	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_EXIT_TO_DESKTOP").c_str(),
			NULL, SAS_POPUP_MENU_EXIT_TO_DESKTOP, WIDGET_GENERAL, SAS_POPUP_MENU_EXIT_TO_DESKTOP, 0, true,
			POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);

	if (!m_kUI.isDebugMenuCreated())
	{
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_EXIT_TO_MAIN_MENU").c_str(),
				NULL, SAS_POPUP_MENU_RETURN_TO_MAIN_MENU, WIDGET_GENERAL, SAS_POPUP_MENU_RETURN_TO_MAIN_MENU, 0, true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
	}

	if (GC.getGame().canDoControl(CONTROL_RETIRE))
	{
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_RETIRE").c_str(),
				NULL, SAS_POPUP_MENU_RETIRE, WIDGET_GENERAL, SAS_POPUP_MENU_RETIRE, 0, true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
	}

	if (GC.getGame().getElapsedGameTurns() == 0 &&
		!GC.getGame().isGameMultiPlayer() && !GC.getInitCore().getWBMapScript())
	{
		// Don't allow if there has already been diplomacy
		bool bShow = true;
		for (int i = 0; bShow && i < MAX_CIV_TEAMS; i++)
		{
			for (int j = i+1; bShow && j < MAX_CIV_TEAMS; j++)
			{
				if (GET_TEAM((TeamTypes)i).isHasMet((TeamTypes)j))
					bShow = false;
			}
		}
		/* <advc.004j> Commented out.
		   After ending the initial turn, some script data seems to
		   be set by the EXE. Not sure what data that is and whether
		   CvGame::regenerateMap can handle it; experimental for now.
		   Fwiw, I'm resetting all script data in regenerateMap. */
		/*if (bShow) {
			if (!GC.getGame().getScriptData().empty())
				bShow = false;
		}
		if (bShow) {
			for (int i = 0; i < GC.getMap().numPlots(); ++i) {
				CvPlot* pPlot = GC.getMap().plotByIndex(i);
				if (!pPlot->getScriptData().empty()) {
					bShow = false;
					break;
				}
			}
		}*/ // </advc.004j>
		if (bShow)
		{
			m_kUI.popupAddGenericButton(pPopup,
					gDLL->getText("TXT_KEY_POPUP_REGENERATE_MAP").c_str(),
					NULL, SAS_POPUP_MENU_REGENERATE_MAP, WIDGET_GENERAL, SAS_POPUP_MENU_REGENERATE_MAP, 0,
					true, POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
		}
	}

	if (GC.getGame().canDoControl(CONTROL_LOAD_GAME))
	{
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_LOAD_GAME").c_str(),
				NULL, SAS_POPUP_MENU_LOAD_GAME, WIDGET_GENERAL, SAS_POPUP_MENU_LOAD_GAME, 0, true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
	}
	if (GC.getGame().canDoControl(CONTROL_SAVE_NORMAL))
	{
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_SAVE_GAME").c_str(),
				NULL, SAS_POPUP_MENU_SAVE_GAME, WIDGET_GENERAL, SAS_POPUP_MENU_SAVE_GAME, 0, true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
	}
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_OPTIONS").c_str(),
			NULL, SAS_POPUP_MENU_OPTIONS, WIDGET_GENERAL, SAS_POPUP_MENU_OPTIONS, 0, true,
			POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
	// K-Mod: The BUG options menu!
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_BUG_OPT_TITLE").c_str(),
			NULL, SAS_POPUP_MENU_BUG_OPTIONS, WIDGET_GENERAL, SAS_POPUP_MENU_BUG_OPTIONS, 0, true,
			POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);

	if (GC.getGame().canDoControl(CONTROL_WORLD_BUILDER))
	{
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_ENTER_WB").c_str(),
				NULL, SAS_POPUP_MENU_WORLD_BUILDER, WIDGET_GENERAL, SAS_POPUP_MENU_WORLD_BUILDER, 0, true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
	}

	if (GC.getGame().canDoControl(CONTROL_ADMIN_DETAILS))
	{
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_GAME_DETAILS").c_str(),
				NULL, SAS_POPUP_MENU_GAME_DETAILS, WIDGET_GENERAL, SAS_POPUP_MENU_GAME_DETAILS, 0, true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
	}

	if (GC.getGame().canDoControl(CONTROL_DETAILS))
	{
		m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_DETAILS_TITLE").c_str(),
				NULL, SAS_POPUP_MENU_PLAYER_DETAILS, WIDGET_GENERAL, SAS_POPUP_MENU_PLAYER_DETAILS, 0, true,
				POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
	}

	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_CANCEL").c_str(),
			NULL, SAS_POPUP_MENU_CANCEL, WIDGET_GENERAL, SAS_POPUP_MENU_CANCEL, 0, true,
			POPUP_LAYOUT_STRETCH, DLL_FONT_CENTER_JUSTIFY);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}

bool CvDLLButtonPopup::launchConfirmMenu(CvPopup *pPopup, CvPopupInfo &info)
{
	/*m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_POPUP_ARE_YOU_SURE").c_str());
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_YES").c_str(), NULL, 0, WIDGET_GENERAL);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_NO").c_str(), NULL, 1, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);*/ // BtS

	// <!-- custom: K-Mod made the confirmation box name the action being confirmed, with text matching CvDLLButtonPopup::OnOkClicked.
	// Its former note about lacking an enum is superseded by SASPopupConfirmAction, shared with dispatch and SGR; preserve that inherited question/body behavior. (GPT-6.1-Sol) -->
	m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_POPUP_ARE_YOU_SURE").c_str());
	switch (info.getData1())
	{
	case SAS_POPUP_CONFIRM_EXIT_TO_DESKTOP:
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_POPUP_EXIT_TO_DESKTOP").c_str(), NULL, 0, WIDGET_GENERAL);
		break;
	case SAS_POPUP_CONFIRM_RETURN_TO_MAIN_MENU:
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_POPUP_EXIT_TO_MAIN_MENU").c_str(), NULL, 0, WIDGET_GENERAL);
		break;
	case SAS_POPUP_CONFIRM_RETIRE:
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_POPUP_RETIRE").c_str(), NULL, 0, WIDGET_GENERAL);
		break;
	case SAS_POPUP_CONFIRM_REGENERATE_MAP:
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_POPUP_REGENERATE_MAP").c_str(), NULL, 0, WIDGET_GENERAL);
		break;
	case SAS_POPUP_CONFIRM_WORLD_BUILDER:
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_POPUP_ENTER_WB").c_str(), NULL, 0, WIDGET_GENERAL);
		break;
	default:
		FErrorMsg("launchConfirmMenu called with unknown type");
		return false;
	}
	m_kUI.popupAddGenericButton(pPopup,
			gDLL->getText("TXT_KEY_POPUP_CANCEL").c_str(), NULL, 1, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);
	// K-Mod end

	return true;
}

bool CvDLLButtonPopup::launchCancelDeal(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetBodyString(pPopup,  gDLL->getText("TXT_KEY_POPUP_CANCEL_DEAL"));
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_CANCEL_DEAL_YES"),
			NULL, 0, WIDGET_GENERAL);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_CANCEL_DEAL_NO"),
			NULL, 1, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);
	return true;
}

bool CvDLLButtonPopup::launchPythonPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetBodyString(pPopup, info.getText());
	for (int i = 0; i < info.getNumPythonButtons(); i++)
	{
		m_kUI.popupAddGenericButton(pPopup,
				info.getPythonButtonText(i), info.getPythonButtonArt(i).IsEmpty() ?
				NULL : info.getPythonButtonArt(i).GetCString(), i);
	}
	m_kUI.popupSetPopupType(pPopup, POPUPEVENT_WARNING,
			ARTFILEMGR.getInterfaceArtInfo("INTERFACE_POPUPBUTTON_WARNING")->getPath());
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);
	return true;
}

bool CvDLLButtonPopup::launchDetailsPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CvInitCore const& ic = GC.getInitCore();
	if (!info.getOption1())
	{
		m_kUI.popupSetHeaderString(pPopup,
				gDLL->getText("TXT_KEY_POPUP_DETAILS_TITLE"));

		m_kUI.popupSetBodyString(pPopup,
				gDLL->getText("TXT_KEY_MENU_LEADER_NAME"));
		m_kUI.popupCreateEditBox(pPopup,
				GET_PLAYER(getActivePlayer()).getName(), WIDGET_GENERAL,
				gDLL->getText("TXT_KEY_MENU_LEADER_NAME"), 0, POPUP_LAYOUT_STRETCH, 0,
				MAX_PLAYERINFO_CHAR_COUNT);
		m_kUI.popupAddSeparator(pPopup);
		m_kUI.popupSetBodyString(pPopup,
				gDLL->getText("TXT_KEY_MENU_CIV_DESC"));
		m_kUI.popupCreateEditBox(pPopup,
				GET_PLAYER(getActivePlayer()).getCivilizationDescription(),
				WIDGET_GENERAL, gDLL->getText("TXT_KEY_MENU_CIV_DESC"), 1,
				POPUP_LAYOUT_STRETCH, 0, MAX_PLAYERINFO_CHAR_COUNT);
		m_kUI.popupAddSeparator(pPopup);
		m_kUI.popupSetBodyString(pPopup,
				gDLL->getText("TXT_KEY_MENU_CIV_SHORT_DESC"));
		m_kUI.popupCreateEditBox(pPopup,
				GET_PLAYER(getActivePlayer()).getCivilizationShortDescription(),
				WIDGET_GENERAL, gDLL->getText("TXT_KEY_MENU_CIV_SHORT_DESC"), 2,
				POPUP_LAYOUT_STRETCH, 0, MAX_PLAYERINFO_CHAR_COUNT);
		m_kUI.popupAddSeparator(pPopup);
		m_kUI.popupSetBodyString(pPopup,
				gDLL->getText("TXT_KEY_MENU_CIV_ADJ"));
		m_kUI.popupCreateEditBox(pPopup,
				GET_PLAYER(getActivePlayer()).getCivilizationAdjective(),
				WIDGET_GENERAL, gDLL->getText("TXT_KEY_MENU_CIV_ADJ"), 3, POPUP_LAYOUT_STRETCH, 0,
				MAX_PLAYERINFO_CHAR_COUNT);
		m_kUI.popupAddSeparator(pPopup);
	}
	else if (!ic.getCivPassword(ic.getActivePlayer()).empty())
	{
		// the purpose of the popup with the option set to true is to ask for the civ password if it's not set
		return false;
	}
	if (GC.getGame().isPbem() || GC.getGame().isHotSeat() || GC.getGame().isPitboss())
	{
		m_kUI.popupSetBodyString(pPopup,
				gDLL->getText("TXT_KEY_MAIN_MENU_PASSWORD"));
		m_kUI.popupCreateEditBox(pPopup,
				PASSWORD_DEFAULT, WIDGET_GENERAL,
				gDLL->getText("TXT_KEY_MAIN_MENU_PASSWORD"), 4,
				POPUP_LAYOUT_STRETCH, 0, MAX_PASSWORD_CHAR_COUNT);
		m_kUI.popupAddSeparator(pPopup);
	}
	if ((GC.getGame().isPitboss() || GC.getGame().isPbem()) && !info.getOption1())
	{
		m_kUI.popupSetBodyString(pPopup,
				gDLL->getText("TXT_KEY_POPUP_DETAILS_EMAIL"));
		m_kUI.popupCreateEditBox(pPopup,
				CvWString(ic.getEmail(ic.getActivePlayer())), WIDGET_GENERAL,
				gDLL->getText("TXT_KEY_POPUP_DETAILS_EMAIL"), 5,
				POPUP_LAYOUT_STRETCH, 0, MAX_PLAYEREMAIL_CHAR_COUNT);
		m_kUI.popupAddSeparator(pPopup);
	}
	if (GC.getGame().isPbem() && !info.getOption1())
	{
		m_kUI.popupSetBodyString(pPopup,
				gDLL->getText("TXT_KEY_POPUP_DETAILS_SMTP"));
		m_kUI.popupCreateEditBox(pPopup,
				CvWString(ic.getSmtpHost(ic.getActivePlayer())), WIDGET_GENERAL,
				gDLL->getText("TXT_KEY_POPUP_DETAILS_SMTP"), 6,
				POPUP_LAYOUT_STRETCH, 0, MAX_PLAYEREMAIL_CHAR_COUNT);
		m_kUI.popupAddSeparator(pPopup);

		if (GC.getGame().getPbemTurnSent())
		{
			m_kUI.popupAddGenericButton(pPopup,
					gDLL->getText("TXT_KEY_MISC_SEND"), NULL, 0, WIDGET_GENERAL);
		}
	}

	// Disable leader name edit box for internet games
	if (ic.getMultiplayer() && gDLL->isFMPMgrPublic())
		m_kUI.popupEnableEditBox(pPopup, 0, false);

	m_kUI.popupLaunch(pPopup, true, POPUPSTATE_IMMEDIATE);
	return true;
}

bool CvDLLButtonPopup::launchAdminPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetHeaderString(pPopup,
			gDLL->getText("TXT_KEY_POPUP_GAME_DETAILS"));
	m_kUI.popupSetBodyString(pPopup,
			gDLL->getText("TXT_KEY_MAIN_MENU_GAME_NAME"));
	m_kUI.popupCreateEditBox(pPopup,
			GC.getInitCore().getGameName(), WIDGET_GENERAL,
			gDLL->getText("TXT_KEY_MAIN_MENU_GAME_NAME"), 0,
			POPUP_LAYOUT_STRETCH, 0, MAX_GAMENAME_CHAR_COUNT);
	m_kUI.popupAddSeparator(pPopup);
	m_kUI.popupSetBodyString(pPopup,
			gDLL->getText("TXT_KEY_POPUP_ADMIN_PASSWORD"));
	m_kUI.popupCreateEditBox(pPopup,
			PASSWORD_DEFAULT, WIDGET_GENERAL,
			gDLL->getText("TXT_KEY_POPUP_ADMIN_PASSWORD"), 1,
			POPUP_LAYOUT_STRETCH, 0, MAX_PASSWORD_CHAR_COUNT);
	m_kUI.popupAddSeparator(pPopup);
	if (!GC.getGame().isGameMultiPlayer())
	{
		m_kUI.popupCreateCheckBoxes(pPopup, 1, 2);
		m_kUI.popupSetCheckBoxText(pPopup,
				0, gDLL->getText("TXT_KEY_POPUP_ADMIN_ALLOW_CHEATS"), 2);
		m_kUI.popupSetCheckBoxState(pPopup,
				0, gDLL->getChtLvl() > 0, 2);
	}
	m_kUI.popupLaunch(pPopup, true, POPUPSTATE_IMMEDIATE);
	return true;
}


bool CvDLLButtonPopup::launchAdminPasswordPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetBodyString(pPopup,
			gDLL->getText("TXT_KEY_POPUP_ADMIN_PASSWORD"));
	m_kUI.popupCreateEditBox(pPopup,
			L"", WIDGET_GENERAL, gDLL->getText("TXT_KEY_POPUP_ADMIN_PASSWORD"), 0,
			POPUP_LAYOUT_STRETCH, 0, MAX_PASSWORD_CHAR_COUNT);
	m_kUI.popupLaunch(pPopup, true, POPUPSTATE_IMMEDIATE);
	return true;
}


bool CvDLLButtonPopup::launchExtendedGamePopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetHeaderString(pPopup,
			gDLL->getText("TXT_KEY_EXTENDED_GAME_TITLE"));

	if (GC.getGame().countHumanPlayersAlive() > 0)
	{
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_EXTENDED_GAME_YES"), NULL, 0, WIDGET_GENERAL);
	}
	if (!gDLL->UI().isDebugMenuCreated())
	{
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_EXTENDED_GAME_NO_MENU"), NULL, 1, WIDGET_GENERAL);
	}
	else
	{
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_EXTENDED_GAME_NO_DESKTOP"), NULL, 1, WIDGET_GENERAL);
	}

	m_kUI.popupLaunch(pPopup, false);
	return true;
}

bool CvDLLButtonPopup::launchDiplomacyPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetHeaderString(pPopup, gDLL->getText("TXT_KEY_DIPLOMACY_TITLE"));

	int iCount = 0;
	for (PlayerIter<CIV_ALIVE> itPlayer; itPlayer.hasNext(); ++itPlayer)
	{
		if (GET_PLAYER(getActivePlayer()).canContact(itPlayer->getID()))
		{
			m_kUI.popupAddGenericButton(pPopup, itPlayer->getName(),
					NULL, itPlayer->getID(), WIDGET_GENERAL);
			iCount++;
		}
	}

	if (iCount == 0)
		return false;

	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_NEVER_MIND"),
			NULL, MAX_CIV_PLAYERS, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);
	return true;
}


bool CvDLLButtonPopup::launchAddBuddyPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetHeaderString(pPopup, gDLL->getText("TXT_KEY_SYSTEM_ADD_BUDDY", info.getText().GetCString()));
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_YES"), NULL, 0, WIDGET_GENERAL);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_NO"), NULL, 1, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false);
	return true;
}

bool CvDLLButtonPopup::launchForcedDisconnectPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetHeaderString(pPopup, gDLL->getText("TXT_KEY_MAIN_MENU_FORCED_DISCONNECT_INGAME"));
	m_kUI.popupLaunch(pPopup, true);
	return true;
}

bool CvDLLButtonPopup::launchPitbossDisconnectPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetHeaderString(pPopup, gDLL->getText("TXT_KEY_PITBOSS_DISCONNECT"));
	m_kUI.popupLaunch(pPopup, true);
	return true;
}

bool CvDLLButtonPopup::launchKickedPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetHeaderString(pPopup, gDLL->getText("TXT_KEY_POPUP_KICKED"));
	m_kUI.popupLaunch(pPopup, true);
	return true;
}

bool CvDLLButtonPopup::launchVassalDemandTributePopup(CvPopup* pPopup, CvPopupInfo &info)
{
	if (info.getData1() == NO_PLAYER)
		return false;

	CvPlayer& kVassal = GET_PLAYER((PlayerTypes)info.getData1());
	if (!GET_TEAM(kVassal.getTeam()).isVassal(getActiveTeam()))
		return false;

	int iNumResources = 0;
	if (kVassal.canTradeNetworkWith(getActivePlayer()))
	{
		m_kUI.popupSetBodyString(pPopup,
				gDLL->getText("TXT_KEY_VASSAL_DEMAND_TRIBUTE", kVassal.getNameKey()));
		for (int iBonus = 0; iBonus < GC.getNumBonusInfos(); iBonus++)
		{
			//if (kVassal.getNumTradeableBonuses((BonusTypes)iBonus) > 0 && GET_PLAYER(getActivePlayer()).getNumAvailableBonuses((BonusTypes)iBonus) == 0)
			// <advc.036> Replacing the above
			if(kVassal.canTradeItem(getActivePlayer(), TradeData(
				TRADE_RESOURCES, iBonus), true)) // </advc.036>
			{
				CvBonusInfo& info = GC.getInfo((BonusTypes)iBonus);
				m_kUI.popupAddGenericButton(pPopup,
						info.getDescription(), info.getButton(), iBonus,
						WIDGET_GENERAL, iBonus, -1, true,
						POPUP_LAYOUT_STRETCH, DLL_FONT_LEFT_JUSTIFY);
				++iNumResources;
			}
		}
	}

	if (iNumResources > 0)
	{
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_NEVER_MIND"),
				ARTFILEMGR.getInterfaceArtPath("INTERFACE_BUTTONS_CANCEL"),
				GC.getNumBonusInfos(), WIDGET_GENERAL);
	}
	else
	{
		m_kUI.popupAddGenericButton(pPopup,
				gDLL->getText("TXT_KEY_VASSAL_TRIBUTE_NOT_POSSIBLE"),
				ARTFILEMGR.getInterfaceArtPath("INTERFACE_BUTTONS_CANCEL"),
				GC.getNumBonusInfos(), WIDGET_GENERAL);
	}

	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}

bool CvDLLButtonPopup::launchVassalGrantTributePopup(CvPopup* pPopup, CvPopupInfo &info)
{
	if (info.getData1() == NO_PLAYER)
		return false;

	CvPlayer& kMaster = GET_PLAYER((PlayerTypes)info.getData1());
	if (!GET_TEAM(getActiveTeam()).isVassal(kMaster.getTeam()))
		return false;

	if (info.getData2() == NO_BONUS)
		return false;

	m_kUI.popupSetBodyString(pPopup,
			gDLL->getText("TXT_KEY_VASSAL_GRANT_TRIBUTE", kMaster.getCivilizationDescriptionKey(),
			kMaster.getNameKey(), GC.getInfo((BonusTypes)info.getData2()).getTextKeyWide()));
	m_kUI.popupAddGenericButton(pPopup,
			gDLL->getText("TXT_KEY_VASSAL_GRANT_TRIBUTE_YES"), NULL, 0, WIDGET_GENERAL);
	m_kUI.popupAddGenericButton(pPopup,
			gDLL->getText("TXT_KEY_VASSAL_GRANT_TRIBUTE_NO"), NULL, 1, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}

bool CvDLLButtonPopup::launchEventPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	CvPlayer& kActivePlayer = GET_PLAYER(getActivePlayer());
	EventTriggeredData* pTriggeredData = kActivePlayer.getEventTriggered(info.getData1());
	if (pTriggeredData == NULL)
		return false;
	if (pTriggeredData->m_eTrigger == NO_EVENTTRIGGER)
		return false;

	CvEventTriggerInfo& kTrigger = GC.getInfo(pTriggeredData->m_eTrigger);

	gDLL->UI().popupSetBodyString(pPopup, pTriggeredData->m_szText);

	bool bEventAvailable = false;
	for (int i = 0; i < kTrigger.getNumEvents(); i++)
	{
		if (GET_PLAYER(getActivePlayer()).canDoEvent((EventTypes)
			kTrigger.getEvent(i), *pTriggeredData))
		{
			m_kUI.popupAddGenericButton(pPopup,
					GC.getInfo((EventTypes)kTrigger.getEvent(i)).getDescription(),
					GC.getInfo((EventTypes)kTrigger.getEvent(i)).getButton(),
					kTrigger.getEvent(i), WIDGET_CHOOSE_EVENT, kTrigger.getEvent(i), info.getData1());
			bEventAvailable = true;
		}
		else
		{
			m_kUI.popupAddGenericButton(pPopup,
					GC.getInfo((EventTypes)kTrigger.getEvent(i)).getDescription(),
					ARTFILEMGR.getInterfaceArtPath("INTERFACE_EVENT_UNAVAILABLE_BULLET"),
					-1, WIDGET_CHOOSE_EVENT, kTrigger.getEvent(i), info.getData1(), false);
		}
	}

	if (!bEventAvailable)
		return false;

	if (kTrigger.isPickCity())
	{
		CvCity* pCity = kActivePlayer.getCity(pTriggeredData->m_iCityId);
		if (pCity != NULL)
		{
			m_kUI.popupAddGenericButton(pPopup,
					gDLL->getText("TXT_KEY_POPUP_EXAMINE_CITY").c_str(),
					ARTFILEMGR.getInterfaceArtPath("INTERFACE_BUTTONS_CITYSELECTION"),
					GC.getNumEventInfos(), WIDGET_GENERAL, -1, -1);
		}
		else FAssert(pCity != NULL);
	}

	if (kTrigger.isShowPlot())
	{
		CvPlot* pPlot = GC.getMap().plot(pTriggeredData->m_iPlotX, pTriggeredData->m_iPlotY);
		if (NULL != pPlot)
		{
			// <!-- custom: Were static const for performance; GC.getColorType now keeps each color's row itself. See KI#128.12. (Claude code Opus 5.5) -->
			ColorTypes const eColorWarningText = GC.getColorType(COLOR_WARNING_TEXT);
			gDLL->getEngineIFace()->addColoredPlot(pPlot->getX(), pPlot->getY(),
					GC.getInfo(eColorWarningText).getColor(),
					PLOT_STYLE_CIRCLE, PLOT_LANDSCAPE_LAYER_RECOMMENDED_PLOTS);
			m_kUI.lookAt(pPlot->getPoint(), CAMERALOOKAT_NORMAL);
		}
	}

	m_kUI.popupLaunch(pPopup, !bEventAvailable, POPUPSTATE_IMMEDIATE);

	return true;
}

bool CvDLLButtonPopup::launchFreeColonyPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_FREE_COLONY"));

	CvPlayer const& kPlayer = GET_PLAYER(getActivePlayer());
	if (kPlayer.canSplitEmpire())
	{
		FOR_EACH_AREA(pLoopArea)
		{
			if (!kPlayer.canSplitArea(*pLoopArea))
				continue;

			CvWString szCityList;
			int iNumCities = 0;
			FOR_EACH_CITY(pLoopCity, kPlayer)
			{
				if (pLoopCity->isArea(*pLoopArea))
				{
					if (!szCityList.empty())
						szCityList += L", ";
					iNumCities++;
					szCityList += pLoopCity->getName();
				}
			}
			CvWString szBuffer = gDLL->getText("TXT_KEY_SPLIT_EMPIRE", szCityList.GetCString());
			m_kUI.popupAddGenericButton(pPopup,
					szBuffer, ARTFILEMGR.getInterfaceArtPath("INTERFACE_BUTTONS_CITYSELECTION"),
					pLoopArea->getID(), WIDGET_GENERAL);
		}
	}
	FOR_EACH_CITY(pLoopCity, kPlayer)
	{
		// UNOFFICIAL_PATCH, Bugfix, 08/04/09, jdog5000
		/*PlayerTypes ePlayer = pLoopCity->getLiberationPlayer(false);
		if (NO_PLAYER != ePlayer)
		{
			CvWString szCity = gDLL->getText("TXT_KEY_CITY_LIBERATE", pLoopCity->getNameKey(), GET_PLAYER(ePlayer).getNameKey());
			m_kUI.popupAddGenericButton(pPopup, szCity, ARTFILEMGR.getInterfaceArtPath("INTERFACE_BUTTONS_CITYSELECTION"), -pLoopCity->getID(), WIDGET_GENERAL);
		}*/ // BtS
		// Avoid potential variable name conflict
		PlayerTypes eLibPlayer = pLoopCity->getLiberationPlayer();
		if (eLibPlayer != NO_PLAYER)
		{
			// Don't offer liberation during war
			if (!GET_TEAM(kPlayer.getTeam()).isAtWar(TEAMID(eLibPlayer)))
			{
				CvWString szCity = gDLL->getText("TXT_KEY_CITY_LIBERATE", pLoopCity->getNameKey(), GET_PLAYER(eLibPlayer).getNameKey());
				m_kUI.popupAddGenericButton(pPopup,
						szCity, ARTFILEMGR.getInterfaceArtPath("INTERFACE_BUTTONS_CITYSELECTION"),
						-pLoopCity->getID(), WIDGET_GENERAL);
			}
		} // UNOFFICIAL_PATCH: END
	}

	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_NEVER_MIND"),
			ARTFILEMGR.getInterfaceArtPath("INTERFACE_BUTTONS_CANCEL"), 0, WIDGET_GENERAL);
	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}

bool CvDLLButtonPopup::launchLaunchPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	VictoryTypes eVictory = (VictoryTypes)info.getData1();
	if (NO_VICTORY == eVictory)
		return false;

	CvTeam const& kTeam = GET_TEAM(getActiveTeam());
	// K-Mod. Cancel the popup if something has happened to prevent the launch.
	if (!kTeam.canLaunch(eVictory))
		return false;
	// K-Mod end

	if (kTeam.getVictoryCountdown(eVictory) > 0 || GC.getGame().getGameState() != GAMESTATE_ON)
		return false;

	CvWString szDate;
	GAMETEXT.setTimeStr(szDate, GC.getGame().getGameTurn() + kTeam.getVictoryDelay(eVictory), false);

	m_kUI.popupSetHeaderString(pPopup, GC.getInfo(eVictory).getCivilopedia());
	//m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_ESTIMATED_VICTORY_DATE", szDate.GetCString()));
	// K-Mod. Include number of turns, and success probability.
	m_kUI.popupSetBodyString(pPopup,
	gDLL->getText("TXT_KEY_SPACE_SHIP_SCREEN_TRAVEL_TIME_LABEL", kTeam.getVictoryDelay(eVictory)) + NEWLINE +
	gDLL->getText("TXT_KEY_ESTIMATED_VICTORY_DATE", szDate.GetCString()) + NEWLINE +
	gDLL->getText("TXT_KEY_SPACESHIP_CHANCE_OF_SUCCESS", kTeam.getLaunchSuccessRate(eVictory)));
	// K-Mod end

	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_YES"), NULL, 0, WIDGET_GENERAL);
	m_kUI.popupAddGenericButton(pPopup, gDLL->getText("TXT_KEY_POPUP_NO"), NULL, 1, WIDGET_GENERAL);

	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}

bool CvDLLButtonPopup::launchFoundReligionPopup(CvPopup* pPopup, CvPopupInfo &info)
{
	m_kUI.popupSetBodyString(pPopup, gDLL->getText("TXT_KEY_FOUNDED_RELIGION"));

	bool bFound = false;
	for (int iReligion = 0; iReligion < GC.getNumReligionInfos(); iReligion++)
	{
		CvReligionInfo& kReligion = GC.getInfo((ReligionTypes)iReligion);
		if (!GC.getGame().isReligionFounded((ReligionTypes)iReligion))
		{
			m_kUI.popupAddGenericButton(pPopup,
					kReligion.getDescription(), kReligion.getButton(), iReligion, WIDGET_GENERAL);
			bFound = true;
		}
	}

	if (!bFound)
		return false;

	m_kUI.popupLaunch(pPopup, false, POPUPSTATE_IMMEDIATE);

	return true;
}
