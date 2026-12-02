#include "CvGameCoreDLL.h"
#include "CyMessageControl.h"
#include "CvMessageControl.h"
#include "CvDLLPythonIFaceBase.h"

void CyMessageControl::sendPushOrder(int iCityID, int eOrder, int iData, bool bAlt, bool bShift, bool bCtrl)
{
	//CvMessageControl::getInstance().sendPushOrder(iCityID, (OrderTypes) eOrder, iData, bAlt, bShift, bCtrl);
	CvMessageControl::getInstance().sendPushOrder(iCityID, (OrderTypes) eOrder, iData, bAlt, !(bShift || bCtrl), bCtrl ? 0 : -1);
}

void CyMessageControl::sendDoTask(int iCity, int eTask, int iData1, int iData2, bool bOption, bool bAlt, bool bShift, bool bCtrl)
{
	CvMessageControl::getInstance().sendDoTask(iCity, (TaskTypes) eTask, iData1, iData2, bOption, bAlt, bShift, bCtrl);
}

void CyMessageControl::sendTurnComplete()
{
	CvMessageControl::getInstance().sendTurnComplete();
}

void CyMessageControl::sendUpdateCivics(boost::python::list& iCivics)
{
	int* PYiCivics = NULL; // do not delete this memory
	gDLL->getPythonIFace()->putSeqInArray(iCivics.ptr(), &PYiCivics);
	CivicMap aeCivics;
	FOR_EACH_ENUM(CivicOption)
		aeCivics.set(eLoopCivicOption, (CivicTypes)PYiCivics[eLoopCivicOption]);
	CvMessageControl::getInstance().sendUpdateCivics(aeCivics);
	//delete PYiCivics;
	delete[] PYiCivics; // advc.001: Bugfix from C2C
}

void CyMessageControl::sendConvert(int  iReligion)
{
	CvMessageControl::getInstance().sendConvert( (ReligionTypes) iReligion);
}

void CyMessageControl::sendEmpireSplit(int /*PlayerTypes*/ ePlayer, int iAreaId)
{
	CvMessageControl::getInstance().sendEmpireSplit((PlayerTypes) ePlayer, iAreaId);
}

// <!-- custom: bModified false, as SASPilot gives a mission with its own flags and no modifier key (advc.011b sets it for a move given with a modifier held). (Claude code Opus 5.5) -->
void CyMessageControl::sendPushMission(int iUnitID, int eMission, int iData1, int iData2, int iFlags, bool bShift)
{
	CvMessageControl::getInstance().sendPushMission(iUnitID, (MissionTypes)eMission, iData1, iData2, (MovementFlags)iFlags, bShift, false);
}

void CyMessageControl::sendDoCommand(int iUnitID, int eCommand, int iData1, int iData2, bool bAlt)
{
	CvMessageControl::getInstance().sendDoCommand(iUnitID, (CommandTypes)eCommand, iData1, iData2, bAlt);
}

void CyMessageControl::sendJoinGroup(int iUnitID, int iHeadID)
{
	CvMessageControl::getInstance().sendJoinGroup(iUnitID, iHeadID);
}

void CyMessageControl::sendPopOrder(int iCityID, int iNum)
{
	CvMessageControl::getInstance().sendPopOrder(iCityID, iNum);
}

void CyMessageControl::sendPercentChange(int eCommerce, int iChange)
{
	CvMessageControl::getInstance().sendPercentChange((CommerceTypes)eCommerce, iChange);
}

void CyMessageControl::sendResearch( int eTech, bool bShift)
{
	CvMessageControl::getInstance().sendResearch((TechTypes)eTech, -1, bShift);
}

void CyMessageControl::sendPlayerOption(int /*PlayerOptionTypes*/ eOption, bool bValue)
{
	gDLL->sendPlayerOption((PlayerOptionTypes) eOption, bValue);
}

void CyMessageControl::sendEspionageSpendingWeightChange(int /*TeamTypes*/ eTargetTeam, int iChange)
{
	CvMessageControl::getInstance().sendEspionageSpendingWeightChange((TeamTypes) eTargetTeam, iChange);
}

void CyMessageControl::sendAdvancedStartAction(int /*AdvancedStartActionTypes*/ eAction, int /*PlayerTypes*/ ePlayer, int iX, int iY, int iData, bool bAdd)
{
	CvMessageControl::getInstance().sendAdvancedStartAction((AdvancedStartActionTypes) eAction, (PlayerTypes) ePlayer, iX, iY, iData, bAdd);
}

void CyMessageControl::sendModNetMessage(int iData1, int iData2, int iData3, int iData4, int iData5)
{
	CvMessageControl::getInstance().sendModNetMessage(iData1, iData2, iData3, iData4, iData5);
}

//
// return true if succeeded
//
int CyMessageControl::GetFirstBadConnection()
{
	return gDLL->getFirstBadConnection();
}

int CyMessageControl::GetConnState(int iPlayer)
{
	return gDLL->getConnState((PlayerTypes)iPlayer);
}
