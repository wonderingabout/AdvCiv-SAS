#include "CvGameCoreDLL.h"
#include "CyMessageControl.h"

//
// published python interface for CyMessageControl
//

void CyMessageControlInterface()
{
	python::class_<CyMessageControl>("CyMessageControl")
		.def("sendPushOrder", &CyMessageControl::sendPushOrder, "void (int iCityID, int eOrder, int iData, bool bAlt, bool bShift, bool bCtrl)")
		.def("sendDoTask", &CyMessageControl::sendDoTask, "void (int iCity, int eTask, int iData1, int iData2, bool bOption, bool bAlt, bool bShift, bool bCtrl)")
		.def("sendTurnComplete", &CyMessageControl::sendTurnComplete, "void () - allows you to force a turn to end")
		.def("sendUpdateCivics", &CyMessageControl::sendUpdateCivics, "void (list iCivics)")
		.def("sendResearch", &CyMessageControl::sendResearch, "void (int eTech, bool bShift)")
		.def("sendPlayerOption", &CyMessageControl::sendPlayerOption, "void (int /*PlayerOptionTypes*/ eOption, bool bValue)")
		.def("sendEspionageSpendingWeightChange", &CyMessageControl::sendEspionageSpendingWeightChange, "void (int /*TeamTypes*/ eTargetTeam, int iChange)")
		.def("sendAdvancedStartAction", &CyMessageControl::sendAdvancedStartAction, "void (int /*AdvancedStartActionTypes*/ eAction, int /*PlayerTypes*/ ePlayer, int iX, int iY, int iData, bool bAdd)")
		.def("sendModNetMessage", &CyMessageControl::sendModNetMessage, "void (int iData1, int iData2, int iData3, int iData4, int iData5) - This is a NetMessage designed specifically for modders to use to make their mods Multiplayer friendly, eliminating Out-of-Sync errors. Check out 'onModNetMessage()' in CvEventManager for the callback")
		.def("sendConvert", &CyMessageControl::sendConvert, "void ( int /*ReligionTypes*/ iReligion )")
		.def("sendEmpireSplit", &CyMessageControl::sendEmpireSplit, "void (int /*PlayerTypes*/ ePlayer, int iAreaId)")
		// <!-- custom: For SASPilot's orders in a network game, which must reach every client as the window's own orders do, or the games desync; each sends for the active player, as the window does. (Claude code Opus 5.5) -->
		.def("sendPushMission", &CyMessageControl::sendPushMission, "void (int iUnitID, int /*MissionTypes*/ eMission, int iData1, int iData2, int iFlags, bool bShift) - push a mission on the active player's unit's group on every client; bShift appends it")
		.def("sendDoCommand", &CyMessageControl::sendDoCommand, "void (int iUnitID, int /*CommandTypes*/ eCommand, int iData1, int iData2, bool bAlt) - a unit command of the active player's on every client")
		.def("sendJoinGroup", &CyMessageControl::sendJoinGroup, "void (int iUnitID, int iHeadID) - join the active player's unit to the group of unit iHeadID on every client; -1 leaves its group")
		.def("sendPopOrder", &CyMessageControl::sendPopOrder, "void (int iCityID, int iNum) - remove a city's production queue entry iNum on every client")
		.def("sendPercentChange", &CyMessageControl::sendPercentChange, "void (int /*CommerceTypes*/ eCommerce, int iChange) - change the active player's commerce slider by iChange on every client")
		.def("GetFirstBadConnection", &CyMessageControl::GetFirstBadConnection, "int ()")
		.def("GetConnState", &CyMessageControl::GetConnState, "int (int iPlayer)")
	;
}
