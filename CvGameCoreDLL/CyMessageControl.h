#pragma once

#ifndef _CYMESSAGECONTROL_H
#define _CYMESSAGECONTROL_H

namespace python = boost::python;

class CyMessageControl
{
public:
	void sendPushOrder(int iCityID, int eOrder, int iData, bool bAlt, bool bShift, bool bCtrl); // K-Mod note: the arguments here no longer match CvMessageControl::sendPushOrder.  Sorry about that.
	void sendDoTask(int iCity, int eTask, int iData1, int iData2, bool bOption, bool bAlt, bool bShift, bool bCtrl);
	void sendTurnComplete();
	void sendUpdateCivics(boost::python::list& iCivics);
	void sendResearch(int eTech, bool bShift);
	void sendPlayerOption (int /*PlayerOptionTypes*/ eOption, bool bValue);
	void sendEspionageSpendingWeightChange (int /*TeamTypes*/ eTargetTeam, int iChange);
	void sendAdvancedStartAction	(int /*AdvancedStartActionTypes*/ eAction, int /*PlayerTypes*/ ePlayer, int iX, int iY, int iData, bool bAdd);
	void sendModNetMessage(int iData1, int iData2, int iData3, int iData4, int iData5);
	void sendConvert(int /*ReligionTypes*/ iReligion);
	void sendEmpireSplit(int /*PlayerTypes*/ ePlayer, int iAreaId);
	// <!-- custom: The unit, group, city-queue and slider orders a player gives in the window, sent as the window sends them, so that SASPilot's orders in a network game reach every client instead of changing the game on one, which desyncs it; CvMessageControl had them all, and Python reached none.
	// The int eMission, eCommand and eCommerce are MissionTypes, CommandTypes and CommerceTypes, as Python passes enums as ints. (Claude code Opus 5.5) -->
	void sendPushMission(int iUnitID, int eMission, int iData1, int iData2, int iFlags, bool bShift);
	void sendDoCommand(int iUnitID, int eCommand, int iData1, int iData2, bool bAlt);
	void sendJoinGroup(int iUnitID, int iHeadID);
	void sendPopOrder(int iCityID, int iNum);
	void sendPercentChange(int eCommerce, int iChange);

	//	Helper function to determine the first bad connection...
	int GetFirstBadConnection();
	int GetConnState(int iPlayer);
};

#endif // _CYMESSAGECONTROL_H
