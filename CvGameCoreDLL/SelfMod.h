// advc.092b: Let's put all self-modifying code in a single place
#pragma once
#ifndef SELF_MOD_H
#define SELF_MOD_H

// Runtime modifications to the native code of Civ4BeyondSword.exe (v3.19)
class Civ4BeyondSwordPatches
{
public:
	void patchPlotIndicatorSize(); // (exposed to Python via CyGameCoreUtils) 
	bool isPlotIndicatorSizePatched() const { return m_bPlotIndicatorSizePatched; }
	// <advc.092c>
	void setHelpTextAreaSize(float fWidth); // (exposed to Python via CyGame)
	float getHelpTextAreaWidth() const { return m_fHelpTextAreaWidth; }
	bool isHelpTextAreaWidthPatched() const { return (getHelpTextAreaWidth() != 0); }
	// </advc.092c>
	// <!-- custom: New: the pre-game setup screen size patch, ported from Realism Invictus; called once at the end of CvXMLLoadUtility::LoadPreMenuGlobals.
	// isSetupScreenSizePatched tells whether its bytes were written. See KI#1082. (Claude code Opus 5.5) -->
	void patchSetupScreenSize();
	bool isSetupScreenSizePatched() const { return m_bSetupScreenSizePatched; }
	// <!-- custom: New: whether patchSetupScreenSize also hooked the world-picker globe, which follows the box. See KI#1082. (Claude code Opus 5.5) -->
	bool isSetupScreenGlobePatched() const { return m_bSetupScreenGlobePatched; }
	// <!-- custom: New: resets the Simple Game's option page to the first option screen whenever the map step's OK enters the options, which BtS never did; called once at the end of CvXMLLoadUtility::LoadPreMenuGlobals.
	// isSimpleGameOptionPagePatched tells whether its bytes were written. See KI#106. (Claude code Opus 5.5) -->
	void patchSimpleGameOptionPage();
	bool isSimpleGameOptionPagePatched() const { return m_bSimpleGameOptionPagePatched; }
	// <!-- custom: New: sizes and places the diplomacy screen's panels, portrait and icons to the resolution and the SAS_EXE_P_DYNAM_DIPLO_* defines, after Realism Invictus's patch; called by CvGame::setScreenDimensions and CyGlobalContext::onSASLiveDefineOverridesApplied.
	// isDiploScreenSizePatched tells whether its bytes are written. (Claude code Opus 5.5) -->
	void patchDiploScreenSize();
	bool isDiploScreenSizePatched() const { return m_bDiploScreenSizePatched; }
	Civ4BeyondSwordPatches()
	:	m_bPlotIndicatorSizePatched(false), m_fHelpTextAreaWidth(0), m_bSetupScreenSizePatched(false), m_bSetupScreenGlobePatched(false), m_bSimpleGameOptionPagePatched(false), m_bDiploScreenSizePatched(false)
	{}

private:
	bool m_bPlotIndicatorSizePatched;
	float m_fHelpTextAreaWidth; // advc.092c
	bool m_bSetupScreenSizePatched; // <!-- custom: see patchSetupScreenSize (Claude code Opus 5.5) -->
	bool m_bSetupScreenGlobePatched; // <!-- custom: see patchSetupScreenSize (Claude code Opus 5.5) -->
	bool m_bSimpleGameOptionPagePatched; // <!-- custom: see patchSimpleGameOptionPage (Claude code Opus 5.5) -->
	bool m_bDiploScreenSizePatched; // <!-- custom: see patchDiploScreenSize (Claude code Opus 5.5) -->
	void showErrorMsgToPlayer(CvWString szMsg);
};

namespace smc
{
	extern Civ4BeyondSwordPatches BtS_EXE;
}

// <!-- custom: New: a windowed game fills its monitor without a frame while SAS_BORDERLESS_WINDOW_ON is 1.
// Not an EXE patch, but it finds the game window with the patches' own helper; called by CvGame::setScreenDimensions and after a live define override. See KI#7.3. (Claude code Opus 5.5) -->
void sasUpdateBorderlessWindow();

#endif
