#include "CvGameCoreDLL.h"
#include "CyGame.h"

// <!-- custom: CyGame's bindings continued, as kekm.34 split CyCityInterface2.cpp off: CyGameInterface.cpp reached VC2003's debug-information limit on 2026-12-02, when two more bindings failed the Debug-opt build with C1067, "compiler limit : debug information module size exceeded".
// SASPilot's main-menu setup bindings moved here with them, so the first file has room again. See KI#38.8. (Claude code Opus 5.5) -->
void CyGamePythonInterface2(python::class_<CyGame>& x)
{
	printToConsole("Python Extension Module - CyGamePythonInterface2\n");

	x
		// <!-- custom: Python had no access to CvInitCore's setters, so SASPilot's 'setup' could set only game options at the main menu (2026-12-01). (Claude code Opus 5.5) -->
		.def("getSASPilotSlotStatus", &CyGame::getSASPilotSlotStatus, "int (int iPlayer) - the setup slot's SlotStatus: open, computer, closed or taken, as SS_OPEN to SS_TAKEN; -1 out of range")
		.def("setSASPilotSetupWorld", &CyGame::setSASPilotSetupWorld, "bool (int iWorldSize, int iClimate, int iSeaLevel, int iEra, int iGameSpeed) - set those of the setup not -1; False once a game is set up")
		.def("setSASPilotSetupVictory", &CyGame::setSASPilotSetupVictory, "bool (int iVictory, bool bValid) - turn a victory on or off in the setup; False once a game is set up")
		.def("setSASPilotSetupMapOption", &CyGame::setSASPilotSetupMapOption, "bool (int iOption, int iValue) - set a map script option of the setup; False once a game is set up")
		// <!-- custom: Python needs it to choose a Custom Game's map script at the main menu, which only the screen's dropdown did; Custom Game kept an earlier game's aDebugMap in the first try-to-win playtest (2026-12-05). (Claude code Opus 5.5) -->
		.def("setSASPilotSetupMapScript", &CyGame::setSASPilotSetupMapScript, "bool (wstring szName) - set the setup's map script by file name without .py, refreshing its options; False once a game is set up")
		.def("setSASPilotSetupSlot", &CyGame::setSASPilotSetupSlot, "bool (int iPlayer, int iCiv, int iLeader, int iTeam, int iHandicap) - set those of a slot not -2, -1 meaning Random for civilization and leader; False once a game is set up")
		// <!-- custom: Python needs it to set how many computer players a Custom Game has at the main menu, which only the screen's player rows and its size dropdown did. (Claude code Opus 5.5) -->
		.def("setSASPilotSetupSlotStatus", &CyGame::setSASPilotSetupSlotStatus, "bool (int iPlayer, int iStatus) - a slot to SS_COMPUTER or SS_CLOSED; False for the human's slot, another status or once a game is set up")
		// <!-- custom: Python had no way to read or write a slot's leader and civilization names at the main menu, which the Simple Game's Your Details screen sets (2026-12-02). (Claude code Opus 5.5) -->
		.def("getSASPilotSetupSlotName", &CyGame::getSASPilotSetupSlotName, "wstring (int iPlayer, int iField) - a slot's leader name (0), civilization description (1), short description (2) or adjective (3) from the setup; empty out of range")
		// <!-- custom: And in a game, the active player's names, as the Esc menu's Your Details sets them, which only a click on the dialog could do (2026-12-05). (Claude code Opus 5.5) -->
		.def("setSASPilotSetupSlotName", &CyGame::setSASPilotSetupSlotName, "bool (int iPlayer, int iField, wstring szName) - set one of those names, in a game only the active player's, as Your Details does; False out of range or for another player in a game")
		// <!-- custom: Python needs these to send its setup writes in a network game's Staging Room, where they otherwise stayed on the client that made them (2026-12-02). (Claude code Opus 5.5) -->
		.def("sendSASPilotSetupSlot", &CyGame::sendSASPilotSetupSlot, "bool (int iPlayer) - send this client's own slot setup to the other clients, as the Staging Room's own controls do; False for another slot or outside a network game's setup")
		.def("setSASPilotSetupReady", &CyGame::setSASPilotSetupReady, "bool (int iPlayer, bool bReady) - set and send this client's own Ready; False for another slot or outside a network game's setup")
		// <!-- custom: SASPilot's setup needs to tell the host from a guest, as only the host's settings reach the others, and Python had no host test. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		.def("isSASPilotNetworkHost", &CyGame::isSASPilotNetworkHost, "bool () - whether this client hosts the network game, as the EXE's network manager knows it")
		// <!-- custom: Python reads only the first item of each side of the trade table; SASPilot's 'diplo' and 'table' need them all. (Claude code Opus 5.5) -->
		.def("getSASPilotTable", &CyGame::getSASPilotTable, "string (int iOther) - the items on the diplomacy screen's table with this player, 'kind:data,...' for our side, then '|' and theirs")
		// <!-- custom: Python cannot open the diplomacy screen as an AI does, so tests could not reach its rare lines; see CvGameInterface.cpp. (Claude code Opus 5.5) -->
		.def("openSASPilotAILine", &CyGame::openSASPilotAILine, "bool (int iPlayer, int iOther, int iLine, int iData, string szWeGive, string szTheyGive) - open the diplomacy screen with an AI's own line, by its CIV4DiplomacyInfos row, such as AI_DIPLOCOMMENT_DEMAND_TRIBUTE's, about the team iData")
		// <!-- custom: Python needs it for SASPilot's WorldBuilder edits; see CyGame.h. (Claude code Opus 5.5) -->
		.def("setSASPilotWorldBuilderEdits", &CyGame::setSASPilotWorldBuilderEdits, "bool (bool bRecorded) - have the Changes tab record edits as if the WorldBuilder showed; returns the value it replaces")
		// <!-- custom: Python needs it for SASPilot's walks over the player's landmass; see CyGame.cpp. (Claude code Opus 5.5) -->
		.def("getSASPilotLandmass", &CyGame::getSASPilotLandmass, "tuple (int iPlayer) - the revealed landmass as {(x, y): bits}, its unowned shelf and unrevealed neighbours")
		// <!-- custom: Python could not open or read the map's right-click menu; see CyGame.cpp. (Claude code Opus 5.5) -->
		.def("getSASPilotFlyout", &CyGame::getSASPilotFlyout, "tuple (int iX, int iY) - the map's right-click menu on a plot, as (FlyoutTypes, id, title) items")
		.def("applySASPilotFlyout", &CyGame::applySASPilotFlyout, "bool (int iX, int iY, int iItem, int iFlyout, int iID) - apply an item of that menu, as a click on it does; False when the item is a heading or no longer has that kind and id")
		// <!-- custom: Python needs it for SASPilot's Regenerate Map; see CyGame.h. (Claude code Opus 5.5) -->
		.def("regenerateSASPilotMap", &CyGame::regenerateSASPilotMap, "bool () - replace the map as the main menu's Regenerate Map does; false when it would not be offered")
		// <!-- custom: Python needs it for SASPilot's 'builds', as CvCity::goodBadHealthHappyChange, which the build hover uses, had no binding; see CvGameInterface.cpp. (Claude code Opus 5.5) -->
		.def("getSASPilotBuildHealthJson", &CyGame::getSASPilotBuildHealthJson, "string (int iPlayer, int iX, int iY, int iBuild) - the happiness and health the build would change in each nearby city revealed to the player's team, as its hover lists them, as JSON")
		// <!-- custom: For the Changes tab's Target column, which names the unit or city an edit changed; here, as CyGameInterface.cpp is near VC2003's debug-information limit (KI#38.8). (Claude code Opus 5.5) -->
		.def("getSASWorldChangesHistorySubject", &CyGame::getSASWorldChangesHistorySubject, "string (int iIndex) - the unit's XML type or the city's name a Changes entry's edit changed, or empty")
		;
}
