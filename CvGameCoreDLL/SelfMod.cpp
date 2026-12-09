// advc.092b: New implementation file; see comment in header.
// <!-- custom: Patches here may often come from other mods, such as AdvCiv or Realism Invictus.
// Our CI asks new comments to carry a custom marker and a model credit, which is generally useful, but in such cases can tempt wrapping a source's comment in one just to satisfy or fix a CI failure; that may make its finding read as our own analysis, though we may not have checked it as deeply, and it could even be wrong, as ours may be too.
// Quoting it as is, under a line saying it is a quote and naming the source, such as "Quoted from", with each line starting with "// >", shows more clearly where it comes from, without claiming it as ours; custom notes can then keep to what we changed or checked ourselves.
// See AGENTS.md. (Claude code Opus 5.5) -->
#include "CvGameCoreDLL.h"
#include "SelfMod.h"
#include "CvGame.h"
#include "CvBugOptions.h"
#include "CvGameTextMgr.h"
// <!-- custom: CvPlayer, whose era picks the diplomacy screen's background; GET_PLAYER needs its complete class. See KI#1082.3. (Claude code Opus 5.5) -->
#include "CvPlayer.h"

Civ4BeyondSwordPatches smc::BtS_EXE;

namespace
{
/*	This class seems like an elegant way of ensuring that virtual memory protections
	are restored at the end */
class SelfMod : boost::noncopyable
{
public:
	SelfMod() : m_iAddressOffset(0) {}
	virtual ~SelfMod() { restorePageProtections(); }
	// Return false on unexpected failure
	// <!-- custom: AdvCiv's DISABLE_EXE_RUNTIME_MODS moved to GlobalDefines_advciv_sas.xml as SAS_EXE_P_ON, with its polarity inverted, so every EXE patch switch sits in one place. (Claude code Opus 5.5) -->
	bool applyIfEnabled()
	{
		// <!-- custom: ci_define_uncached: each patch applies once, or again on a rare UI change such as the plot indicator's. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if (GC.getDefineBOOL("SAS_EXE_P_ON"))
			return apply();
		return true;
	}
	/*	Derived classes can override this to be exempt from the
		DISABLE_EXE_RUNTIME_MODS check */
	// <!-- custom: now the SAS_EXE_P_ON check; no class overrides it. (Claude code Opus 5.5) -->
	virtual bool isOptionalThroughXML() const { return true; }
	int getAddressOffset() const { return m_iAddressOffset; }

protected:
	virtual bool apply()=0; // See applyIfEnabled about the return value
	bool unprotectPage(LPVOID pAddress, SIZE_T uiSize, DWORD ulNewProtect = PAGE_EXECUTE_READWRITE)
	{
		/*	Getting a segmentation fault when writing to the text segment under
			Win 8.1. Probably the same on all Windows versions that anyone still uses.
			Need to unprotect the virtual memory page first. Let's hope that this
			long outdated version of VirtualProtect from WinBase.h (nowadays located
			in Memoryapi.h) will still do the trick on recent Win versions. */
		DWORD uiOldProtect; // I get PAGE_EXECUTE_READ here
		if (VirtualProtect(pAddress,
			/*	Will affect an entire page, not just the few bytes we need. Through
				SYSTEM_INFO sysInfo; GetSystemInfo(&sysInfo); sysInfo.dwPageSize;
				I see a page size of 4 KB. */
			uiSize, ulNewProtect, &uiOldProtect) == 0)
		{
			FErrorMsg("Failed to unprotect memory for runtime patch");
			return false;
		}
		/*	A check at VirusTotal.com makes me hopeful that merely calling
			VirtualProtect in some capacity won't make our DLL suspicious to
			static virus scans. To make issues with analyses of runtime memory
			less likely - and to restore protections against accidental memory
			accesses by other parts of the DLL - let's remember what protections
			we've changed and revert them asap. */
		m_aPageProtections.push_back(PageProtection(pAddress, uiSize, uiOldProtect));
		return true;
	}
	/*	This should return 0 when dealing with the exact same build of the EXE
		that has been reverse-engineered to write this class. I don't think a
		compatibility layer should make a difference. Large address awareness
		has been tested both ways. It's unclear whether different builds exist
		apart from the (default) Steam version. Localized editions perhaps.
		So this hasn't really been tested; it's a better-than-nothing effort to
		align a starting address at which a certain sequence of code bytes is
		expected with the address, if any, at which the sequence is actually found.
		Returns the difference between expected and actual address as a byte offset
		or MIN_INT if no such offset has been found. */
	// Sequence that we search for and address at which we expect it to start
	// <!-- custom: hoisted from multiline signature before `pNeedleBytes` by collapse_cpp_signatures.py. (GPT-5.5 (reviewed script output)) -->
	// Shorter sequence to check for upfront, to save time. If found at uiQuckTestStart, then an offset of 0 is returned w/o checking pNeedleBytes.
	// <!-- custom: hoisted from multiline signature between `uiExpectedStart` and `pQuickTestBytes` by collapse_cpp_signatures.py. (GPT-5.5 (reviewed script output)) -->
	// How big an offset we contemplate. Not going to search the entire virtual memory
	// <!-- custom: hoisted from multiline signature between `uiQuickTestStart` and `iMaxAbsOffset` by collapse_cpp_signatures.py. (GPT-5.5 (reviewed script output)) -->
	int findAddressOffset(byte* pNeedleBytes, int iNeedleBytes, uint uiExpectedStart, byte* pQuickTestBytes = NULL, int iQuickTestBytes = 0, uint uiQuickTestStart = 0, int iMaxAbsOffset = 256 * 1024)
	{
		// Preserve the (most recent) offset in m_iAddressOffset
		updateAddressOffset(pNeedleBytes, iNeedleBytes, uiExpectedStart,
				pQuickTestBytes, iQuickTestBytes, uiQuickTestStart, iMaxAbsOffset);
		return m_iAddressOffset;
	}
	bool testCodeLayout(byte* pBytes, int iBytes, uint uiStart) const;

private:
	int m_iAddressOffset;

	struct PageProtection
	{
		PageProtection(LPVOID pAddress, SIZE_T uiSize, DWORD uiProtect)
			:	m_pAddress(pAddress), m_uiSize(uiSize), m_uiProtect(uiProtect) {}
		LPVOID m_pAddress;
		SIZE_T m_uiSize;
		DWORD m_uiProtect;
	};
	std::vector<PageProtection> m_aPageProtections;
	void restorePageProtections()
	{
		for (size_t i = 0; i < m_aPageProtections.size(); i++)
		{
			DWORD uiDummy;
		#ifdef FASSERT_ENABLE
			int iSuccess =
		#endif
			 VirtualProtect(m_aPageProtections[i].m_pAddress, m_aPageProtections[i].m_uiSize,
					m_aPageProtections[i].m_uiProtect, &uiDummy);
			FAssertMsg(iSuccess != 0, "Failed to restore memory protection");
		}
	}
	void updateAddressOffset(byte* pNeedleBytes, int iNeedleBytes, uint uiExpectedStart, byte* pQuickTestBytes = NULL, int iQuickTestBytes = 0, uint uiQuickTestStart = 0, int iMaxAbsOffset = 256 * 1024)
	{
		if (pQuickTestBytes != NULL &&
			testCodeLayout(pQuickTestBytes, iQuickTestBytes, uiQuickTestStart))
		{
			m_iAddressOffset = 0;
			return;
		}
		int iAddressOffset = 0;
		// Base address of the EXE. Reading below that results in a crash.
		int const iLowAddressBound = 0x00400000;
		// I see mostly just zeros above this address in the VS Memory window
		int const iHighAddressBound = 0x0FFFFFFF;
		if (((int)uiExpectedStart) >= iLowAddressBound &&
			((int)uiExpectedStart) <= iHighAddressBound)
		{
			int const iMaxSubtrahend = std::min(iMaxAbsOffset, static_cast<int>(
					uiExpectedStart - iLowAddressBound));
			int const iMaxAddend = std::min(iMaxAbsOffset, static_cast<int>(
					iHighAddressBound - uiExpectedStart));
			int const iHaystackBytes = iMaxSubtrahend + iMaxAddend;
			byte* pHaystackBytes = new byte[iHaystackBytes];
			for (int iOffset = -iMaxSubtrahend; iOffset < iMaxAddend; iOffset++)
			{
				pHaystackBytes[iOffset + iMaxSubtrahend] =
						reinterpret_cast<byte*>(uiExpectedStart)[iOffset];
			}
			// No std::begin, std::end until C++11
			byte* const pHaystackEnd = pHaystackBytes + iHaystackBytes;
			byte* pos = std::search(
					pHaystackBytes, pHaystackEnd,
					pNeedleBytes, pNeedleBytes + iNeedleBytes);
			if (pos == pHaystackEnd)
			{
				FErrorMsg("Failed to locate expected code bytes in EXE");
				m_iAddressOffset = MIN_INT;
				return;
			}
			iAddressOffset = ((int)std::distance(pHaystackBytes, pos))
					- iMaxSubtrahend;
		}
		else
		{
			FErrorMsg("uiExpectedStart doesn't look like a code address");
			m_iAddressOffset = MIN_INT;
			return;
		}
		/*	Run our initial test again to be on the safe side?
			Not likely to work. These offsets can only be used in close proximity,
			if at all. */
		/*if (pQuickTestBytes != NULL &&
			!testCodeLayout(pQuickTestBytes, iQuickTestBytes,
			uiQuickTestStart + iAddressOffset))
		{
			FErrorMsg("Address offset discarded; likely incorrect.");
			m_iAddressOffset = MIN_INT;
			return;
		}*/
		m_iAddressOffset = iAddressOffset;
		return;
	}
};
// Don't want this to be inlined; out-of-class definition accomplishes that.
bool SelfMod::testCodeLayout(byte* pBytes, int iBytes, uint uiStart) const
{
	for (int i = 0; i < iBytes; i++)
	{
		byte iActual = reinterpret_cast<byte*>(uiStart)[i]; // for inspection in debugger
		if (pBytes[i] != iActual)
		{
		#ifdef _DEBUG
			FAssertMsg(iActual != 0xCC, "Interrupt found in native code. "
					/*	Remedy: Should probably keep breakpoints disabled
						until SelfMod is finished */
					"Debugger breakpoint?");
		#endif
			/*FErrorMsg("Unexpected memory layout of EXE"
				" (Steam version? May need to switch to \"unsupported beta\" version of BtS)");*/
			return false;
		}
	}
	return true;
}


class PlotIndicatorSizeMod : public SelfMod
{
public:
	PlotIndicatorSizeMod(int iScreenHeight) : m_iScreenHeight(iScreenHeight) {}
protected:
	bool apply() // override
	{
		/*	Cache (Performance probably no concern, but best not to fiddle
			with memory protections unnecessarily.) */
		static PlotIndicatorSize ffMostRecentBaseSize;

		/*	Size values for plot indicators shown onscreen and offscreen that are
			hardcoded in the EXE. These go through a bunch of calculations,
			only part of which I've located in the debugger. Essentially,
			there appears to be an adjustment proportional to the screen height. */
		PlotIndicatorSize ffBaseSize(42, 68);
		bool bAdjustToFoV = true;
		bool bAdjustToRes = false;
		{
			int iUserChoice = BUGOption::getValue("MainInterface__PlotIndicatorSize");
			switch (iUserChoice)
			{
				/* "Automatic" behavior: Subtract a little b/c the BtS size
					is a bit too big overall, i.e. even on the lowest resolution. */
			case 0: ffBaseSize.onScreen -= 2; break;
			case 1: std::swap(bAdjustToFoV, bAdjustToRes); break; // BtS behavior
			/*	Note that this formula ignores how the choices are labeled.
				That menu text needs to be kept consistent with our code here. */
			default: ffBaseSize.onScreen = 15 + 5 * static_cast<float>(iUserChoice);
			}
		}
		/*	The EXE will adjust to height. Rather than try to change that in the EXE,
			we'll proactively cancel out the adjustment. */
		if (!bAdjustToRes)
		{
			/*	Current screen height relative to the height that the UI was
				most optimized for */
			float fHeightRatio = m_iScreenHeight / 768.f;
			ffBaseSize.onScreen = ffBaseSize.onScreen / fHeightRatio;
					/*	Could use this divisor to not cancel it out entirely -
						but the adjustment really just seems to be a bad idea. */
					// std::pow(fHeightRatio, 0.85f)
		}
		/*	FoV correlates with screen size, (typical) camera distance and
			the player's distance from the screen. And BtS seems to make a small
			adjustment based on FoV and camera distance too (probably
			not explicitly). So it's hard to reason about this adjustment.
			In my tests, it has had the desired result of making the diameters
			about one quarter of a plot's side length. */
		if (bAdjustToFoV)
		{
			float fTypicalFoV = 40;
			ffBaseSize.onScreen *= std::min(2.f, std::max(0.5f,
					std::sqrt(fTypicalFoV / GC.getFIELD_OF_VIEW())));
		}
		/*	(I'm not going to dirty the globe layer in response to a FoV change - that
			would probably cause stuttering while the player adjusts the FoV slider.) */
		{
			int iUserChoice = BUGOption::getValue("MainInterface__OffScreenUnitSizeMult");
			if (iUserChoice == 7)
			{	// Meaning "disable". 0 size seems to accomplish that.
				ffBaseSize.offScreen = 0;
			}
			else ffBaseSize.offScreen = ffBaseSize.onScreen * (0.8f + 0.2f * iUserChoice);
		}

		if (ffBaseSize.equals(ffMostRecentBaseSize))
			return true;
		ffMostRecentBaseSize = ffBaseSize;

		/*	The onscreen size is hardcoded as an immediate operand (in FP32 format)
			in three places and the offscreen size in one place.
			|Code addr.| Disassembly						| Code bytes
			------------------------------------------------------------------------------
			 00464A08	push 42280000h						 68 00 00 28 42
			 004B76F4		(same as above)
			 00496DEB	mov dword ptr [esi+17Ch],42280000h	 C7 86 7C 01 00 00 00 00 28 42
			 0049905F	push 42880000h						 68 00 00 88 42
			------------------------------------------------------------------------------
			One can get the debugger close to the first location by setting a breakpoint
			at the end of CvPlayer::getGlobeLayerColors. The second is triggered by
			interface messages that show a plot indicator; a breakpoint in
			CvTalkingHeadMessage::getOnScreenArrows should help. The third one seems
			to be reached in all cases, look for a call to 00496DB0.
			The fourth one is triggered by selecting any unit. */
		uint aCodeAdresses[] = {
			0x00464A08, 0x004B76F4, 0x00496DEB, 0x0049905F
		};
		// The data we need to change is not right at the start
		uint aOperandOffsets[ARRAYSIZE(aCodeAdresses)] = {
					1,			1,			6,			1
		};

		/*	Before applying our patch, let's confirm that the code is layed out
			in memory as we expect it to be. */
		/*	This is the call to CvPlayer::getGlobeLayerColors,
			for a quick test upfront.
			 004649A9	call dword ptr ds:[0BC1E64h] */
		byte aQuickTestBytes[] = { 0xFF, 0x15, 0x64, 0x1E, 0xBC, 0x00 };
		/*	Longer sequence to search for if we have to find an address offset.
			25 instructions near the start of the function that calls
			CvPlayer::getGlobeLayerColors. This is a fairly long sequence w/o any
			absolute addresses in operands. After this sequence, there are a bunch
			of DLL calls, the last one being CvPlayer::getGlobeLayerColors.
			I've verified that this sequence exists in the Steamless (unpacked)
			version of the Steam BtS EXE on disk, namely at 0x00464F88, i.e. at
			an offset of 1616. */
		byte aNeedleBytes[] = {
			0xA1, 0x00, 0x00, 0x00, 0x00, 0x50, 0x64, 0x89, 0x25, 0x00, 0x00,
			0x00, 0x00, 0x83, 0xEC, 0x68, 0x53, 0x55, 0x56, 0x57, 0x33, 0xFF,
			0x89, 0x7C, 0x24, 0x54, 0x89, 0x7C, 0x24, 0x58, 0x89, 0x7C, 0x24,
			0x5C, 0x89, 0xBC, 0x24, 0x80, 0x00, 0x00, 0x00, 0x89, 0x7C, 0x24,
			0x44, 0x89, 0x7C, 0x24, 0x48, 0x89, 0x7C, 0x24, 0x4C, 0x8D, 0x54,
			0x24, 0x40, 0x52, 0xC6, 0x84, 0x24, 0x84, 0x00, 0x00, 0x00, 0x01,
			0x8B, 0x41, 0x04, 0x8D, 0x54, 0x24, 0x54, 0x52, 0x50, 0x8B, 0x41,
			0x08, 0x50
		};
		int iNeedleOffset = findAddressOffset(
				aNeedleBytes, ARRAYSIZE(aNeedleBytes), 0x00464938,
				aQuickTestBytes, ARRAYSIZE(aQuickTestBytes), 0x004649A9);
		/*	This offset is too far away from most of the code locations. Would
			need two more search patterns. I'll just hardcode the offsets
			instead and use the calculated offset only as confirmation that
			we're dealing with Steam. */
		/*if (iNeedleOffset == MIN_INT)
			return false;*/
		int aAdressOffsets[4] = {};
		if (iNeedleOffset == 1616)
		{
			aAdressOffsets[0] = 1616;
			aAdressOffsets[1] = 704;
			aAdressOffsets[2] = 544;
			aAdressOffsets[3] = 544;
		}
		else if (iNeedleOffset != 0)
			return false;

		// Finally apply the actual patch
		for (int i = 0; i < ARRAYSIZE(aCodeAdresses); i++)
		{
			float fSize = (i >= 3 ? ffBaseSize.offScreen : ffBaseSize.onScreen);
			uint uiCodeAddress = aCodeAdresses[i] + aOperandOffsets[i];
			FAssert(((int)uiCodeAddress) > -aAdressOffsets[i]);
			uiCodeAddress += aAdressOffsets[i];
			if (!unprotectPage(reinterpret_cast<LPVOID>(uiCodeAddress), sizeof(float)))
				return false;
			*reinterpret_cast<float*>(uiCodeAddress) = fSize;
		}
		return true;
	}

private:
	int const m_iScreenHeight;
	struct PlotIndicatorSize
	{
		PlotIndicatorSize(float fOnScreen = 0, float fOffScreen = 0)
		:	onScreen(fOnScreen), offScreen(fOffScreen) {}
		// Overriding operator== for this nested thing would be a PITA
		bool equals(PlotIndicatorSizeMod::PlotIndicatorSize const& kOther)
		{	// Exact floating point comparison
			return (onScreen == kOther.onScreen &&
					offScreen == kOther.offScreen);
		}
		float onScreen, offScreen;
	};
};

// advc.092c:
class HelpTextAreaWidthMod : public SelfMod
{
public:
	HelpTextAreaWidthMod(double dTargetWidth) : m_dTargetWidth(dTargetWidth) {}
protected:
	bool apply() // override
	{
		byte const iTargetMultiplicand = calculateTargetMultiplicand();
		/*	The multiplicand is hardcoded as a single-byte immediate operand:
			|Code addr.| Disassembly						| Code bytes
			------------------------------------------------------------------------------
			 00559A91	push 1Dh							  6A 1D
			------------------------------------------------------------------------------
			This is in a function that seems to get called (only?) via
			CyGInterface.setHelpTextArea - and probably not directly from that
			function and not on every call of it (reliably on the first call,
			it seems). The push comes before calling some setter member function. */
		uint uiCodeAddress = 0x00559A91;
		/*	Before applying our patch, let's confirm that the code is layed out
			in memory as we expect it to be. This is right up to the byte that
			we wish to change. */
		byte aQuickTestBytes[] = { 0x8B, 0x4E, 0x7C, 0x6A };
		/*	Longer sequence to search for if we have to find an address offset.
			A group of 12 instructions that contain no absolute addresses, a few
			instructions before the one we wish to change.*/
		byte aNeedleBytes[] = {
			0x8B, 0x11, 0x55, 0xff, 0x52, 0x10, 0x8B, 0xCF, 0x89, 0x7E, 0x7C,
			0x8B, 0x41, 0x58, 0x8B, 0x51, 0x5C, 0x80, 0xE4, 0xBF, 0x80, 0xCC,
			0x30, 0x55, 0x52, 0x50
		};
		int iAddressOffset = findAddressOffset(
				aNeedleBytes, ARRAYSIZE(aNeedleBytes), 0x00559A6F,
				aQuickTestBytes, ARRAYSIZE(aQuickTestBytes), 0x00559A8E);
		if (iAddressOffset == MIN_INT)
			return false;
		/*	In the default Steam version, I find the needle at 0x0055AD2F and
			the corresponding offset (4800) should also be valid for the code byte
			that we'll change. If the offset is different, then I don't know
			what we're dealing with. Pitboss possibly. */
		FAssertMsg(iAddressOffset == 0 || iAddressOffset == 4800,
				"Unrecognized version of the BtS executable; might still work.");
		// Apply our patch
		uiCodeAddress += 1; // Offset for the operand
		FAssert(((int)uiCodeAddress) > -iAddressOffset);
		uiCodeAddress += iAddressOffset;
		if (!unprotectPage(reinterpret_cast<LPVOID>(uiCodeAddress), sizeof(byte)))
			return false;
		*reinterpret_cast<byte*>(uiCodeAddress) = iTargetMultiplicand;
		return true;
	}

private:
	double const m_dTargetWidth;
	byte calculateTargetMultiplicand()
	{
		/*	The EXE seems to convert the font size set by the theme to a somewhat
			smaller scale, perhaps one expressing the horizontal space taken up. */
		double dFontFactorInternal = floor(GAMETEXT.getHelpFontSize() / 1.5);
		/*	The total width seems to get calculated as a hardcoded constant times
			the font size factor */
		double const dMultiplicandInternal = 29;
		double dWidthInternal = std::max<double>(dFontFactorInternal, 5) * dMultiplicandInternal;
		double dAdjustmentFactor = m_dTargetWidth / dWidthInternal;
		return safeIntCast<byte>(fmath::round(
				dMultiplicandInternal * dAdjustmentFactor));
	}
};

// <!-- custom: Pre-game setup screen size, ported from Realism Invictus's setSetupScreenSize (RI r5619/r5620, "Scaled the main menu as well").
// Quoted from RI's SelfMod.cpp r5655 below, in RI's words and layout, not ours, so its findings stay its own; the custom note after it says what AdvCiv-SAS changed. (Claude code Opus 5.5) -->
//	> The pre-game setup screens (Custom Game, Play Now "Final Setup", MP staging,
//	> scenario) size their centred window from a single shared getSize, FUN_0059acf0,
//	> which writes two hardcoded imm32s into the caller's SIZE struct: width 0x352 (850),
//	> height 0x239 (569). The builder then centres the window on the screen resolution
//	> (X = screenW/2 - w/2), so changing the returned size auto-recentres. We rewrite the
//	> two immediates per UI font so the window grows for Large/XL (whose font-scaled
//	> content needs the room); Normal/Small keep 850x569, byte-identical to stock. Shared,
//	> so all four setup screens grow together (intended).
//	>
//	> Body (identical in both EXE variants; only the entry address differs):
//	>   8B 44 24 04           MOV EAX,[ESP+4]
//	>   C7 00 52 03 00 00     MOV [EAX],0x352      ; width  imm32 at entry+6
//	>   C7 40 04 39 02 00 00  MOV [EAX+4],0x239     ; height imm32 at entry+13
//	>   C2 04 00              RET 4
//	> V1 = GoG/non-Steam 0x0059ACF0, V2 = Steam 0x0059B7B0. The full 17-byte signature
//	> plus the stock 850/569 value check can't bind the wrong site or the wrong variant.
// <!-- custom: What AdvCiv-SAS changed.
// In our capture Custom Game already fills the window, unlike the list above.
// AdvCiv-SAS had squeezed Simple Game into that box by pushing its title off the top (Layout_MainMenu_OuterMargin in Civ4Theme_Common.thm, commit d194577b3); a larger box makes room again.
// Our first port rewrote the two immediates like RI, with one tunable size instead of one per font, and on 2026-11-12 1150 x 800 showed all 23 maps without scrolling.
// But a size larger than the game window spilled off every edge (2400 x 1400 hid the map list and GO BACK), and 1150 x 800 is already taller than a 1366 x 768 screen, while the game's resolution is unknown when the patch runs at startup.
// So the function's entry now jumps to sasSetupScreenGetSize, which measures the game window each time a setup screen opens and returns a tunable percentage of it; a resolution change follows too.
// Before writing, we compare the whole 20-byte body quoted above, RI's 17-byte signature and its RET 4, rather than RI's signature and value check.
// Both addresses are RI's; we confirmed Steam's on 2026-11-12, as README_EXE_Patches.md describes, while GOG's is untested by us.
// See README_EXE_Patches.md. See KI#1082. (Claude code Opus 5.5) -->
// <!-- custom: Note: "Setup screen" in names such as SetupScreenSizeMod, sasSetupScreenGetSize and g_iSetupScreen* is RI's term, kept so the code compares easily with RI's.
// It means the pre-game setup screens opened from the main menu (Simple Game, scenarios, BTS Content, Load a Mod, multiplayer staging), not the main menu's own items nor any in-game screen; the XML defines call them SAS_EXE_P_DYNAM_MAIN_MENU_*. See KI#1082.2. (Claude code Opus 5.5) -->
// <!-- custom: size = window size * percent / 100 + add. The percent scales with the resolution; the add, in pixels and possibly negative, covers what does not, such as the main menu's bottom bar of about 44 px.
// A percent of 0 makes the add a fixed manual size, so one formula gives scaling, a fixed size or both, with no mode switch; we find this fairly elegant, like CSS's calc(100% - 86px).
// On 2026-11-12 100% - 120 px, the first default, left a visible gap above that bar; 100% - 88 px reached it in 1920 x 1080 and 2560 x 1380 windows, but a thin dark line still showed above it, and -84 covered half the bar's gold stripe. Pixel rows showed -86 and -87 render alike, since the centring rounds the odd pixel away: the box's own black 1 px border sits on the stripe's top row, and -88 shows the stripe in full under a 1 px dark edge. The -86 default was chosen by eye, in 1920 x 1080 and 2560 x 1380 windows alike, since the bar keeps its pixel height at every resolution. See KI#1082. (Claude code Opus 5.5) -->
int g_iSetupScreenWidthPercent = 0;
int g_iSetupScreenHeightPercent = 0;
int g_iSetupScreenWidthAdd = 0;
int g_iSetupScreenHeightAdd = 0;
int g_iSetupScreenWidthFreeMin = 0;
int g_iSetupScreenHeightFreeMin = 0;
// <!-- custom: The world-picker globe's size uses the box's formula, applied to the box instead of the window: globe size = box size * percent / 100 + add, for width and height.
// The first version scaled both sides by one factor (/256 as in RI's cave) derived from the box's growth over the stock 850 x 569; the user asked on 2026-11-12 for a formula tunable both ways without a compile.
// g_iSetupScreenGlobeWidth and _Height hold the result the cave writes; 0 keeps the EXE's own size for that side. See KI#1082. (Claude code Opus 5.5) -->
bool g_bSetupScreenGlobeOn = false;
int g_iSetupScreenGlobeWidthPercent = 0;
int g_iSetupScreenGlobeHeightPercent = 0;
int g_iSetupScreenGlobeWidthAdd = 0;
int g_iSetupScreenGlobeHeightAdd = 0;
int g_iSetupScreenGlobeWidth = 0;
int g_iSetupScreenGlobeHeight = 0;

// <!-- custom: Picks this process's largest visible top-level window: the game window, not the startup splash or a message box. (Claude code Opus 5.5) -->
// <!-- custom: The game window, of class GFC_StdWindowClass, counts while still hidden too.
// Launched with /FXSLOAD on a WorldBuilder file, as the SASSaveTransplanter does, Civ4 builds the scenario's Civilization step before showing its window: a temporary probe on 2026-11-16 found that window hidden but already 1920 x 1080, so no window qualified and the step kept BtS's 850 x 569, while Your Details, built once the window showed, grew.
// A side effect of measuring the window, which made the box tunable and resolution-independent (KI#1082), unlike RI's fixed sizes.
// Matching the class rather than an EXE address keeps this working on any EXE build. See KI#1082.2. (Claude code Opus 5.5) -->
bool sasIsGameWindow(HWND hWnd)
{
	char szClass[32];
	// <!-- custom: sas-ci-string-compare-exemption: the Windows class name of a window. (Claude code Opus 5.5) -->
	return GetClassNameA(hWnd, szClass, ARRAYSIZE(szClass)) > 0 && strcmp(szClass, "GFC_StdWindowClass") == 0;
}

BOOL CALLBACK sasFindLargestOwnWindow(HWND hWnd, LPARAM lParam)
{
	DWORD uiProcessId = 0;
	GetWindowThreadProcessId(hWnd, &uiProcessId);
	RECT rect;
	if (uiProcessId == GetCurrentProcessId() && (IsWindowVisible(hWnd) || sasIsGameWindow(hWnd)) && GetClientRect(hWnd, &rect))
	{
		std::pair<HWND,int>& best = *reinterpret_cast<std::pair<HWND,int>*>(lParam);
		int const iArea = (rect.right - rect.left) * (rect.bottom - rect.top);
		if (iArea > best.second)
			best = std::make_pair(hWnd, iArea);
	}
	return TRUE;
}

// <!-- custom: Replaces the EXE's size function, so it keeps that function's contract: one stack argument, the caller's SIZE (width then height), popped by the callee as its RET 4 did, and the same pointer returned in EAX, as MSVC returns a struct through a hidden pointer.
// If no window is found, the stock 850 x 569 is returned; FAssert reports that in assert builds, since a setup screen only opens once the game window exists. (Claude code Opus 5.5) -->
// <!-- custom: Screens reach this through virtual slot +0x2C4.
// Your Details' builder takes 0.56 of the width returned, which is BtS's own shape for it. See KI#1082.2. (Claude code Opus 5.5) -->
int* __stdcall sasSetupScreenGetSize(int* piSize)
{
	int iWidth = 850;
	int iHeight = 569;
	std::pair<HWND,int> best(static_cast<HWND>(NULL), 0);
	EnumWindows(sasFindLargestOwnWindow, reinterpret_cast<LPARAM>(&best));
	RECT rect;
	if (best.first != NULL && GetClientRect(best.first, &rect))
	{
		int const iWindowWidth = rect.right - rect.left;
		int const iWindowHeight = rect.bottom - rect.top;
		// <!-- custom: Computed in 64 bits: a large PCT times a 4K window could overflow int before the cut below. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		__int64 const iWantedWidth = static_cast<__int64>(iWindowWidth) * g_iSetupScreenWidthPercent / 100 + g_iSetupScreenWidthAdd;
		__int64 const iWantedHeight = static_cast<__int64>(iWindowHeight) * g_iSetupScreenHeightPercent / 100 + g_iSetupScreenHeightAdd;
		// <!-- custom: An exception to letting bad define values fail loudly: on 2026-11-12 a 2400 x 1400 box in a 1920 x 1080 window hid GO BACK and the map list, leaving a player stuck in a setup screen they cannot fully see or leave.
		// A first clamp to the full window still covered GO BACK at 150% x 150%: the main menu's bottom bar sits under the centred box.
		// So the result is cut to the window minus SAS_EXE_P_DYNAM_MAIN_MENU_WIDTH_FREE_MIN and _HEIGHT_FREE_MIN; assert builds still report the out-of-range setting.
		// The height default, 80, is a little under twice the bar's 44 px measured in 1920 x 1080 and 2560 x 1380 windows on 2026-11-12: the box may overlap the bar's top edge, as -84 did, but not GO BACK's text; the width default, 0, lets the box reach the window's sides.
		// Both margins were a fixed 80 and nothing in C++ at first; defines let players tune them without a compile. See KI#1082. (Claude code Opus 5.5) -->
		// <!-- custom: Codex's review found the cut still allowed unusable boxes: a zero or negative result became 1 px, and a negative FREE_MIN raised the cap beyond the window.
		// So a negative FREE_MIN counts as 0, and a result under 1 px keeps BtS's stock size for that side, cut to the window like any other. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		// <!-- custom: Its second review found two gaps left: a requested 1 px passed as is, and a FREE_MIN at or above the window size still cut the box to 1 px.
		// The patch only ever enlarges the box, so a result under the stock size now keeps the stock size, and a FREE_MIN leaving less than the stock size is ignored for that side, so the box can always show the setup screen. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
		int const iFreeWidth = iWindowWidth - std::max(0, g_iSetupScreenWidthFreeMin);
		int const iFreeHeight = iWindowHeight - std::max(0, g_iSetupScreenHeightFreeMin);
		int const iMaxWidth = iFreeWidth >= iWidth ? iFreeWidth : iWindowWidth;
		int const iMaxHeight = iFreeHeight >= iHeight ? iFreeHeight : iWindowHeight;
		iWidth = static_cast<int>(std::min<__int64>(std::max<__int64>(iWantedWidth, iWidth), iMaxWidth));
		iHeight = static_cast<int>(std::min<__int64>(std::max<__int64>(iWantedHeight, iHeight), iMaxHeight));
		FAssertMsg(iWidth == iWantedWidth && iHeight == iWantedHeight && g_iSetupScreenWidthFreeMin >= 0 && g_iSetupScreenHeightFreeMin >= 0, "Setup screen size outside the game window; check SAS_EXE_P_DYNAM_MAIN_MENU_* defines");
	}
	else FErrorMsg("Setup screen size: no game window found; using the stock 850 x 569");
	// <!-- custom: The globe follows the box just computed.
	// Measured by eye on 2026-11-12, the map step's black panel is about 57% x 67% of the box (926 x 671 in a 1632 x 994 box), around a stock 450 x 320 globe; a first script measurement of 927 x 559 was wrong, as the dark globe broke its scan.
	// The size set here is the globe's whole area, a rounded rectangle with its own starfield, centred in the panel: Great_Plains' flat picture fills it, 3D globes such as Pangaea about 87% of its height, SAS's .dds previews its middle; so Great_Plains is the check for overflow.
	// An area taller than a step's panel, as on some option steps, is clipped at the panel's frame, not drawn over it (seen at 1080p, 1440p and 4K on 2026-11-12).
	// A result under 1 px keeps the EXE's size for that side, and the globe is cut to the box, beyond which it would spill over the map list. See KI#1082. (Claude code Opus 5.5) -->
	if (g_bSetupScreenGlobeOn)
	{
		__int64 const iGlobeWidth = static_cast<__int64>(iWidth) * g_iSetupScreenGlobeWidthPercent / 100 + g_iSetupScreenGlobeWidthAdd;
		__int64 const iGlobeHeight = static_cast<__int64>(iHeight) * g_iSetupScreenGlobeHeightPercent / 100 + g_iSetupScreenGlobeHeightAdd;
		g_iSetupScreenGlobeWidth = iGlobeWidth < 1 ? 0 : static_cast<int>(std::min<__int64>(iGlobeWidth, iWidth));
		g_iSetupScreenGlobeHeight = iGlobeHeight < 1 ? 0 : static_cast<int>(std::min<__int64>(iGlobeHeight, iHeight));
		FAssertMsg(g_iSetupScreenGlobeWidth == iGlobeWidth && g_iSetupScreenGlobeHeight == iGlobeHeight, "Setup screen globe size outside the box; check SAS_EXE_P_DYNAM_MAIN_MENU_GLOBE_* defines");
	}
	piSize[0] = iWidth;
	piSize[1] = iHeight;
	return piSize;
}

// <!-- custom: True if [uiAddress, uiAddress + iBytes) sits in one committed, executable region of the EXE image, so reading it cannot fault; Codex's first review asked for this check before the byte comparison. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
bool sasIsExeCode(uint uiAddress, int iBytes)
{
	MEMORY_BASIC_INFORMATION info;
	if (VirtualQuery(reinterpret_cast<LPCVOID>(uiAddress), &info, sizeof(info)) != sizeof(info))
		return false;
	DWORD const uiExecutable = PAGE_EXECUTE | PAGE_EXECUTE_READ | PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY;
	return (info.State == MEM_COMMIT && (info.Protect & uiExecutable) != 0 && (info.Protect & PAGE_GUARD) == 0 &&
			info.AllocationBase == static_cast<LPVOID>(GetModuleHandle(NULL)) &&
			uiAddress + iBytes <= reinterpret_cast<uint>(info.BaseAddress) + info.RegionSize);
}

// <!-- custom: True if [uiAddress, uiAddress + iBytes) sits in one committed, writable, non-executable region of the EXE image, such as a global variable a patch writes; Codex's review of the KI#106 patch asked for this check on the option page before the cave writes it. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
bool sasIsExeData(uint uiAddress, int iBytes)
{
	MEMORY_BASIC_INFORMATION info;
	if (VirtualQuery(reinterpret_cast<LPCVOID>(uiAddress), &info, sizeof(info)) != sizeof(info))
		return false;
	DWORD const uiWritable = PAGE_READWRITE | PAGE_WRITECOPY;
	return (info.State == MEM_COMMIT && (info.Protect & uiWritable) != 0 && (info.Protect & PAGE_GUARD) == 0 &&
			info.AllocationBase == static_cast<LPVOID>(GetModuleHandle(NULL)) &&
			uiAddress + iBytes <= reinterpret_cast<uint>(info.BaseAddress) + info.RegionSize);
}

class SetupScreenSizeMod : public SelfMod
{
public:
	SetupScreenSizeMod(bool bGog, bool bSteam) : m_bGog(bGog), m_bSteam(bSteam) {}
protected:
	bool apply() // override
	{
		// <!-- custom: Unlike RI, which rewrites the two immediates in the body quoted above, the first 5 bytes become jmp sasSetupScreenGetSize (E9 rel32); the rest is never reached. (Claude code Opus 5.5) -->
		byte aStockBytes[] = { 0x8B, 0x44, 0x24, 0x04, 0xC7, 0x00, 0x52, 0x03, 0x00, 0x00, 0xC7, 0x40, 0x04, 0x39, 0x02, 0x00, 0x00, 0xC2, 0x04, 0x00 };
		uint const aSites[] = { 0x0059ACF0, 0x0059B7B0 };
		bool const abEnabled[] = { m_bGog, m_bSteam };
		for (int i = 0; i < ARRAYSIZE(aSites); i++)
		{
			// <!-- custom: testCodeLayout reads the site directly, which would crash if an unknown EXE left that address unmapped, so first check that it lies in the EXE's own committed code. (Claude code Opus 5.5 + GPT-6.1-Sol) -->
			if (!abEnabled[i] || !sasIsExeCode(aSites[i], ARRAYSIZE(aStockBytes)) || !testCodeLayout(aStockBytes, ARRAYSIZE(aStockBytes), aSites[i]))
				continue;
			byte* const pSite = reinterpret_cast<byte*>(aSites[i]);
			if (!unprotectPage(pSite, 5))
				return false;
			pSite[0] = 0xE9;
			*reinterpret_cast<int*>(pSite + 1) = reinterpret_cast<int>(&sasSetupScreenGetSize) - reinterpret_cast<int>(pSite + 5);
			FlushInstructionCache(GetCurrentProcess(), pSite, 5);
			return true;
		}
		return false;
	}
private:
	bool const m_bGog;
	bool const m_bSteam;
};

// <!-- custom: World-picker globe size, ported from Realism Invictus's WorldPickerSizePatch.
// Quoted from RI's SelfMod.cpp r5655 below, in RI's words and layout, not ours, so its findings stay its own; the custom note after it says what AdvCiv-SAS changed. (Claude code Opus 5.5) -->
//	> The setup screens (Custom Game / Final Setup / map & world-size pickers) show a rotating 3D
//	> world-picker (globe). All four builders create it through one shared function -- FUN_004d2b90
//	> (V1) / FUN_004d2fe0 (V2), `__cdecl(obj, width, height)` -- which renders the CvWorldPickerInfo
//	> model at width x height (stored at picker+0x14/0x18/0x20/0x24). The size is a hardcoded 320x450
//	> passed by each caller, so enlarging the setup window leaves the globe put and its dark backdrop
//	> panel shows past it as a letterbox. The size is a call ARGUMENT (no immediate to poke), so we
//	> inline-detour the shared function and scale the width/height args on entry by a per-font factor
//	> (fixed-point /256). Installed only at Large/XL -> Normal/Small keep the stock EXE. One hook
//	> covers all four globe screens.
//	>
//	> Prologue displaced (identical shape both variants; both PUSHes are absolute -> relocatable):
//	>   6A FF          PUSH -1
//	>   68 <imm32>     PUSH offset <SEH handler>   (V1 0x00A38EB8 / V2 0x009F6B58)
//	>   ... resume at entry+7 (the MOV EAX,FS:[0])
//	> Cave: MOV ECX,[g_num]; scale [ESP+8] & [ESP+0xC] via IMUL/SAR 8; replay the two PUSHes; JMP
//	> entry+7. V1 entry 0x004D2B90, V2 entry 0x004D2FE0. Matches the BridgeRouteTypePatch cave idiom.
// <!-- custom: What AdvCiv-SAS changed: the hook, the displaced prologue and the cave's ending are RI's, ported.
// Our cave instead writes the sizes sasSetupScreenGetSize computes from the box, g_iSetupScreenGlobeWidth and _Height, each left alone while 0, rather than RI's fixed per-font factor; it is installed whenever the box patch is applied, at any font.
// For us, the stock globe also kept our map previews small inside the enlarged box.
// Both entries are RI's; we confirmed Steam's bytes on 2026-11-12, as README_EXE_Patches.md describes, while GOG's are untested by us. See KI#1082. (Claude code Opus 5.5) -->
class SetupScreenGlobeMod : public SelfMod
{
public:
	SetupScreenGlobeMod(bool bGog, bool bSteam) : m_bGog(bGog), m_bSteam(bSteam) {}
protected:
	bool apply() // override
	{
		// <!-- custom: The 7 prologue bytes quoted above, compared with each EXE's own handler operand before they become a jmp to the cave. (Claude code Opus 5.5) -->
		uint const aSites[] = { 0x004D2B90, 0x004D2FE0 };
		uint const aHandlers[] = { 0x00A38EB8, 0x009F6B58 };
		bool const abEnabled[] = { m_bGog, m_bSteam };
		for (int i = 0; i < ARRAYSIZE(aSites); i++)
		{
			byte aStockBytes[] = { 0x6A, 0xFF, 0x68, 0, 0, 0, 0 };
			*reinterpret_cast<uint*>(aStockBytes + 3) = aHandlers[i];
			if (!abEnabled[i] || !sasIsExeCode(aSites[i], ARRAYSIZE(aStockBytes)) || !testCodeLayout(aStockBytes, ARRAYSIZE(aStockBytes), aSites[i]))
				continue;
			// <!-- custom: As in RI's patch, the cave is allocated once and never freed: the EXE jumps into it for the rest of the process. (Claude code Opus 5.5) -->
			byte* const pCave = static_cast<byte*>(VirtualAlloc(NULL, 64, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE));
			if (pCave == NULL)
				return false;
			int iByte = 0;
			// <!-- custom: The cave's content is ours, inside RI's cave structure: for the width at [esp+8], then the height at [esp+0Ch]: mov eax,[global]; test eax,eax; jz +4; mov [esp+n],eax.
			// RI's cave scales the same two arguments by a fixed factor (IMUL, SAR 8); ours writes the computed size. (Claude code Opus 5.5) -->
			int* const apSizes[] = { &g_iSetupScreenGlobeWidth, &g_iSetupScreenGlobeHeight };
			byte const aStackOffsets[] = { 0x08, 0x0C };
			for (int j = 0; j < ARRAYSIZE(aStackOffsets); j++)
			{
				pCave[iByte++] = 0xA1;
				*reinterpret_cast<int**>(pCave + iByte) = apSizes[j]; iByte += 4;
				pCave[iByte++] = 0x85; pCave[iByte++] = 0xC0;
				pCave[iByte++] = 0x74; pCave[iByte++] = 0x04;
				pCave[iByte++] = 0x89; pCave[iByte++] = 0x44; pCave[iByte++] = 0x24; pCave[iByte++] = aStackOffsets[j];
			}
			// <!-- custom: RI's cave ending, ported: the two displaced pushes, then jmp entry + 7. (Claude code Opus 5.5) -->
			for (int j = 0; j < ARRAYSIZE(aStockBytes); j++)
				pCave[iByte++] = aStockBytes[j];
			pCave[iByte++] = 0xE9;
			*reinterpret_cast<int*>(pCave + iByte) = static_cast<int>(aSites[i] + 7) - reinterpret_cast<int>(pCave + iByte + 4); iByte += 4;
			FAssert(iByte <= 64);
			FlushInstructionCache(GetCurrentProcess(), pCave, iByte);
			byte* const pSite = reinterpret_cast<byte*>(aSites[i]);
			if (!unprotectPage(pSite, 7))
				return false;
			pSite[0] = 0xE9;
			*reinterpret_cast<int*>(pSite + 1) = reinterpret_cast<int>(pCave) - reinterpret_cast<int>(pSite + 5);
			pSite[5] = 0x90;
			pSite[6] = 0x90;
			FlushInstructionCache(GetCurrentProcess(), pSite, 7);
			return true;
		}
		return false;
	}
private:
	bool const m_bGog;
	bool const m_bSteam;
};

// <!-- custom: Simple Game option page reset, found and written by AdvCiv-SAS on 2026-12-02, not ported.
// The Simple Game shows one screen per visible map option, and the EXE keeps the current one in a global int: GOG (V1) 0x00C87650, Steam (V2) 0x00C2A648.
// Only OK (+1) and Go Back (-1) on an option screen write it, so it never returns to 0: after BTG_Cross's 12th option screen, a new Simple Game on Highlands, with 3 visible options, opened on option 11 and raised a KeyError from the map script.
// The vanilla and Warlords EXEs keep their page the same way, so the bug was already in vanilla Civilization IV 1.74 and kept in Warlords 2.13 (README_EXE_Patches.md, "Where it came from").
// The option screen is built from four places: OK and Go Back on an option screen, Go Back from the step after the options, which rightly returns to the last option screen, and OK on the climate and size step, which enters the options.
// So only that step's call is redirected, through a cave that sets the page to 0 and jumps to the same builder: GOG 0x0051F5C1, Steam 0x0051FB41, at the same offset of that step's OK handler in both builds.
// How the page and its callers were found is in README_EXE_Patches.md, "Simple Game option page (KI#106)".
// Codex's design review agreed on these three choices, against clamping the page in the builder, since a stale page still within the new map's options would skip its first ones. See KI#106. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
class SimpleGameOptionPageMod : public SelfMod
{
public:
	SimpleGameOptionPageMod(bool bGog, bool bSteam) : m_bGog(bGog), m_bSteam(bSteam) {}
protected:
	bool apply() // override
	{
		// <!-- custom: The 12 bytes from PUSH EAX to the screen global's MOV: push eax; call builder; pop edi; mov [current screen],eax.
		// Comparing the call's target and the screen global too makes sure the site is this caller in this build, not a look-alike. (Claude code Opus 5.5) -->
		uint const aSites[] = { 0x0051F5C0, 0x0051FB40 };
		uint const aBuilders[] = { 0x00516310, 0x00516960 };
		uint const aScreens[] = { 0x00BE3290, 0x00B85A98 };
		uint const aPages[] = { 0x00C87650, 0x00C2A648 };
		bool const abEnabled[] = { m_bGog, m_bSteam };
		for (int i = 0; i < ARRAYSIZE(aSites); i++)
		{
			byte aStockBytes[] = { 0x50, 0xE8, 0, 0, 0, 0, 0x5F, 0xA3, 0, 0, 0, 0 };
			*reinterpret_cast<int*>(aStockBytes + 2) = static_cast<int>(aBuilders[i]) - static_cast<int>(aSites[i] + 6);
			*reinterpret_cast<uint*>(aStockBytes + 8) = aScreens[i];
			if (!abEnabled[i] || !sasIsExeCode(aSites[i], ARRAYSIZE(aStockBytes)) || !testCodeLayout(aStockBytes, ARRAYSIZE(aStockBytes), aSites[i]) || !sasIsExeData(aPages[i], 4))
				continue;
			// <!-- custom: As for the globe, the cave is allocated once and never freed. (Claude code Opus 5.5) -->
			byte* const pCave = static_cast<byte*>(VirtualAlloc(NULL, 16, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE));
			if (pCave == NULL)
				return false;
			// <!-- custom: mov dword ptr [page],0; jmp builder.
			// The call has already pushed its return address, so the builder returns to the map step as before; no register or stack slot is touched, so the builder's calling convention does not matter. (Claude code Opus 5.5) -->
			int iByte = 0;
			pCave[iByte++] = 0xC7; pCave[iByte++] = 0x05;
			*reinterpret_cast<uint*>(pCave + iByte) = aPages[i]; iByte += 4;
			*reinterpret_cast<int*>(pCave + iByte) = 0; iByte += 4;
			pCave[iByte++] = 0xE9;
			*reinterpret_cast<int*>(pCave + iByte) = static_cast<int>(aBuilders[i]) - reinterpret_cast<int>(pCave + iByte + 4); iByte += 4;
			FAssert(iByte <= 16);
			FlushInstructionCache(GetCurrentProcess(), pCave, iByte);
			// <!-- custom: Only the call's rel32 changes, to the cave. (Claude code Opus 5.5) -->
			byte* const pCall = reinterpret_cast<byte*>(aSites[i] + 1);
			if (!unprotectPage(pCall, 5))
				return false;
			*reinterpret_cast<int*>(pCall + 1) = reinterpret_cast<int>(pCave) - reinterpret_cast<int>(pCall + 5);
			FlushInstructionCache(GetCurrentProcess(), pCall, 5);
			return true;
		}
		return false;
	}
private:
	bool const m_bGog;
	bool const m_bSteam;
};

// <!-- custom: Diplomacy screen size, after Realism Invictus's "diplo screen rescale" (r5627), whose patch sites come from Ramkhamhaeng's diplo-menu detours in f1rpo's Civ4_SMC_PoC, as RI says.
// Quoted from RI's SelfMod.cpp r5655 below, in RI's words and layout, not ours; the custom note after it says what AdvCiv-SAS changed. See KI#1082.3. (Claude code Opus 5.5) -->
//	> The diplomacy screen is laid out by the EXE on a fixed 1024x768 design canvas that
//	> is centred on the real screen. Each of its ten panels is built as
//	>
//	>     x = (screenWidth  - 1024) / 2 + <x-offset>      w = <width>
//	>     y = (screenHeight -  768) / 2 + <y-offset>      h = <height>
//	>
//	> with all six numbers hardcoded as immediates, spread over three functions (the four
//	> side panels share one; the middle column has an SP and an MP variant).
//	>
//	> In the SP branch MidCentre is nothing but the
//	> portrait's frame: a 353x452 image placed at a hardcoded (64,5) inside a 481x462
//	> panel, i.e. 64 + 353 + 64 = 481 across and 5 + 452 + 5 = 462 down.
// <!-- custom: What AdvCiv-SAS changed.
// RI multiplies all six numbers of every panel by one factor per axis, so the screen is zoomed and keeps BtS's proportions.
// Ours gives each panel its own place and size, as the trade lists were the part short of room: at 1920 x 1080 both scrolled with 11 rows showing, beside an empty map.
// Only the canvas numbers (-1024, -768), the width and the height are written: with the offset left at k, a canvas of W - 2 * (x - k) puts the panel at x of a canvas W wide.
// That leaves out the two offsets per panel, some of which are single bytes that end at 127, RI's limit.
// The layout was tried first by writing these numbers into a running game from a script, with no DLL build (2026-12-03).
// RI searches the EXE for byte patterns; ours compares fixed addresses, found by that search in both EXEs, where each function's sites are shifted by one constant.
// See README_EXE_Patches.md. (Claude code Opus 5.5) -->
enum DiploFunction { DIPLO_MIDDLE_SP, DIPLO_SIDES, DIPLO_MIDDLE_MP, NUM_DIPLO_FUNCTIONS };

// <!-- custom: One panel: its function, its sites in the GOG EXE (the pair of MOV [ESP+d],imm32 holding width and height, the ADD EAX,-1024 and the LEA EAX,[r32-768]), and its stock offsets and size. (Claude code Opus 5.5) -->
struct DiploPanel
{
	DiploFunction eFunction;
	uint uiSize;
	uint uiCanvasX;
	uint uiCanvasY;
	int iX;
	int iY;
	int iWidth;
	int iHeight;
};

enum DiploPanelTypes { DIPLO_LEFT_HAS, DIPLO_RIGHT_HAS, DIPLO_LEFT_OFFERS, DIPLO_RIGHT_OFFERS, DIPLO_HEADER_SP, DIPLO_HEADER_MP, DIPLO_CENTRE_SP, DIPLO_CENTRE_MP, DIPLO_TALK_SP, DIPLO_TALK_MP, NUM_DIPLO_PANELS };

DiploPanel const g_aDiploPanels[NUM_DIPLO_PANELS] =
{
	{ DIPLO_SIDES, 0x0057F487, 0x0057F4B2, 0x0057F4C3, 7, 18, 258, 505 },
	{ DIPLO_SIDES, 0x0057F5FB, 0x0057F626, 0x0057F639, 758, 18, 258, 505 },
	{ DIPLO_SIDES, 0x0057F540, 0x0057F56B, 0x0057F57C, 7, 523, 258, 232 },
	{ DIPLO_SIDES, 0x0057F6B6, 0x0057F6E1, 0x0057F6F4, 758, 523, 258, 232 },
	{ DIPLO_MIDDLE_SP, 0x0055495C, 0x0055491E, 0x00554928, 271, 18, 481, 43 },
	{ DIPLO_MIDDLE_MP, 0x0058CE43, 0x0058CE05, 0x0058CE0F, 271, 18, 481, 43 },
	{ DIPLO_MIDDLE_SP, 0x005521E2, 0x005521A7, 0x005521B3, 271, 61, 481, 462 },
	{ DIPLO_MIDDLE_MP, 0x0058D70F, 0x0058D6D1, 0x0058D6DB, 271, 61, 481, 462 },
	{ DIPLO_MIDDLE_SP, 0x005541EC, 0x005541AC, 0x005541B6, 271, 523, 481, 232 },
	{ DIPLO_MIDDLE_MP, 0x0058D956, 0x0058D916, 0x0058D920, 271, 523, 481, 232 },
};

// <!-- custom: The header's icons, MOV EAX,20 feeding both sides of the square, and the portrait's PUSH 452 (height) and MOV ECX,353 (width), nine bytes apart less one. (Claude code Opus 5.5) -->
struct DiploIcon { DiploFunction eFunction; uint uiSite; };
DiploIcon const g_aDiploIcons[] = { { DIPLO_MIDDLE_SP, 0x0055280A }, { DIPLO_MIDDLE_SP, 0x00552C82 }, { DIPLO_MIDDLE_MP, 0x0058CFC6 }, { DIPLO_MIDDLE_MP, 0x0058D46B } };
uint const uiDIPLO_PORTRAIT_SITE = 0x00553EB2;
// <!-- custom: The portrait's place in its panel: PUSH 0, PUSH 5 (from the top) and PUSH 64 (from the left), whose single signed byte ends at 127.
// A jump over the three lets the DLL push any number, so the middle column can be wider. (Claude code Opus 5.5) -->
uint const uiDIPLO_PORTRAIT_X_SITE = 0x0055220F;
byte const g_aDiploPortraitXStock[] = { 0x6A, 0x00, 0x6A, 0x05, 0x6A, 0x40 };
int g_iDiploPortraitX = 0;
uint g_uiDiploPortraitXNext = 0;

__declspec(naked) void sasDiploPortraitXCave()
{
	__asm
	{
		push 0
		push 5
		push dword ptr [g_iDiploPortraitX]
		jmp dword ptr [g_uiDiploPortraitXNext]
	}
}

// <!-- custom: BtS's own numbers, not settings: they are compared before anything is written, so another EXE build is left alone, and written back when the patch is switched off.
// The portrait's size also gives the proportions it keeps at any size.
// The settings are the SAS_EXE_P_DYNAM_DIPLO_* defines. (Claude code Opus 5.5) -->
int const iDIPLO_STOCK_WIDTH = 1024;
int const iDIPLO_STOCK_HEIGHT = 768;
int const iDIPLO_STOCK_ICON = 20;
int const iDIPLO_STOCK_PORTRAIT_WIDTH = 353;
int const iDIPLO_STOCK_PORTRAIT_HEIGHT = 452;
int const iDIPLO_STOCK_PORTRAIT_X = 64;
// <!-- custom: The portrait's frame is this much larger than it, 64 px on each side and 5 px above and below, as its border art does not scale. (Claude code Opus 5.5) -->
int const iDIPLO_FRAME_WIDTH = 128;
int const iDIPLO_FRAME_HEIGHT = 10;
// <!-- custom: The panels' outer pixels are see-through, so a screen against the window's side showed a thin line of map there (the user, 2026-12-03); it may stick out of the window by this much to hide them. (Claude code Opus 5.5) -->
int const iDIPLO_PANEL_EDGE = 3;

// <!-- custom: Where the names of the panels' theme styles, such as SF_CtrlTheme_Civ4_Control_Panel_Dip_Top_Style, hold "Dip" in the GOG EXE.
// Writing "SAS" there gives the panels the nearly solid styles of Civ4Theme_Custom.thm, and "Dip" brings the stock ones back, with no change to the code that uses the names.
// Steam's are lower by one constant.
// The multiplayer portraits' panel already has a background and keeps its style. (Claude code Opus 5.5) -->
uint const g_auiDiploStyleNames[] = { 0x00CA1CF8 + 32, 0x00CA1D84 + 32, 0x00CA1E3C + 32 };
int const iDIPLO_STEAM_STYLE_SHIFT = 0x00C44D58 - 0x00CA1CF8;
int g_iDiploStyleShift = 0;
// <!-- custom: Whether sasSetDiploEraStyle sets the panels' styles as each screen opens, which it does while the patch is on. (Claude code Opus 5.5) -->
bool g_bDiploEraStyles = false;

// <!-- custom: All three names are checked before any is written, so the panels never mix two styles (Codex's review); if one is neither ours nor BtS's, none changes. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
void sasWriteDiploStyles(char const* szPrefix)
{
	for (int i = 0; i < ARRAYSIZE(g_auiDiploStyleNames); i++)
	{
		uint const uiName = g_auiDiploStyleNames[i] + g_iDiploStyleShift;
		char const* const szName = reinterpret_cast<char const*>(uiName);
		if (!sasIsExeData(uiName, 4) || szName[3] != '_' || (memcmp(szName, "Dip", 3) != 0 && memcmp(szName, "SA", 2) != 0 && ((szName[0] != 'P' && (szName[0] < 'A' || szName[0] > 'G')) || !isdigit(szName[1]) || !isdigit(szName[2]))))
		{
			FErrorMsg("Diplomacy panel style not found");
			return;
		}
	}
	for (int i = 0; i < ARRAYSIZE(g_auiDiploStyleNames); i++)
		memcpy(reinterpret_cast<char*>(g_auiDiploStyleNames[i] + g_iDiploStyleShift), szPrefix, 3);
}

// <!-- custom: The EXE names the styles as it builds the screen, so just before, the era of the leader it opens for picks them (the user's idea, 2026-12-03).
// The call replaced here makes the trade lists' panels, the first of the screen; ESI + F8h holds the leader's player.
// Multiplayer's screen keeps the last one used, or BtS's solid blue once the patch is written again, as at a resolution change or a live override, since it has no such call (Codex's review, 2026-12-09). See KI#1082.3. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
uint const uiDIPLO_PANELS_SITE = 0x00552026;
uint const uiDIPLO_PANELS_FUNCTION = 0x0057F3F0;
uint g_uiDiploPanelsFunction = 0;

// <!-- custom: SAS_EXE_P_DYNAM_DIPLO_BG's values, named as bare 0 to 2 said nothing where they were compared (the user's remark, 2026-12-04). (Claude code Opus 5.5) -->
enum DiploBackground { DIPLO_BG_SEE_THROUGH, DIPLO_BG_COLOR, DIPLO_BG_PICTURE };

// <!-- custom: The background settings, kept here by sasReadDiploEraLooks when the patch is written, as the main menu's sizes are kept in globals by patchSetupScreenSize.
// They were read by name at each opening of a diplomacy screen, 15 lookups whose answer changes only with a live override, after which patchDiploScreenSize writes the patch again (the user's question, 2026-12-09).
// So a gc.setDefineINT alone, as capture_diplomacy.py on the SASPilot branch uses to show each color, no longer shows until the patch is written again. (Claude code Opus 5.5) -->
DiploBackground g_eDiploBackground = DIPLO_BG_SEE_THROUGH;
std::vector<int> g_aiDiploEraPictures;
std::vector<int> g_aiDiploEraColors;

// <!-- custom: 0 is BtS's see-through panels, 1 a plain color per era and 2 a picture per era; was 0 to 5, with 1 to 4 one color for every era and 5 the pictures, replaced by a color chosen per era, so a player has the whole choice in each era (the user, 2026-12-03).
// The plain colors are shared by all eras, P and the color's number, such as P01, so a color per era needs no copy of it in each era's folder (the user's idea, 2026-12-03).
// ci_define_uncached: live: refills the variables sasSetDiploEraStyle reads at each opening, so it reads by name rather than keeping the first values in a static; it runs when the patch is written, at a resolution change or a live override, which is rare. (Claude code Opus 5.5) -->
void sasReadDiploEraLooks()
{
	g_eDiploBackground = static_cast<DiploBackground>(range(GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_BG"), (int)DIPLO_BG_SEE_THROUGH, (int)DIPLO_BG_PICTURE));
	// <!-- custom: One define per BtS era, read by name on its own line so a grep for it finds the read; the number of eras comes from these lists rather than a typed 7, and the assert keeps both lists the same length.
	// It matches the theme's 7 sets of era pictures, A to G, so a modmod's eras past the last one use its look, as sasSetDiploEraStyle clamps the era; CvTechChooser.py's ERA_BACKDROP_*_DEFINES list the same defines. (Claude code Opus 5.5) -->
	int const aiPictures[] = {
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_PIC_ANCIENT"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_PIC_CLASSICAL"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_PIC_MEDIEVAL"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_PIC_RENAISSANCE"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_PIC_INDUSTRIAL"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_PIC_MODERN"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_PIC_FUTURE")
	};
	int const aiColors[] = {
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_COLOR_ANCIENT"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_COLOR_CLASSICAL"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_COLOR_MEDIEVAL"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_COLOR_RENAISSANCE"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_COLOR_INDUSTRIAL"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_COLOR_MODERN"),
		GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_COLOR_FUTURE")
	};
	BOOST_STATIC_ASSERT(ARRAYSIZE(aiPictures) == ARRAYSIZE(aiColors));
	g_aiDiploEraPictures.assign(aiPictures, aiPictures + ARRAYSIZE(aiPictures));
	g_aiDiploEraColors.assign(aiColors, aiColors + ARRAYSIZE(aiColors));
}

void __cdecl sasSetDiploEraStyle(int iPlayer)
{
	if (!g_bDiploEraStyles || iPlayer < 0 || iPlayer >= MAX_PLAYERS)
		return;
	if (g_eDiploBackground == DIPLO_BG_SEE_THROUGH)
	{
		sasWriteDiploStyles("SA0");
		return;
	}
	// <!-- custom: The style's letter is the era and its two digits the picture's number, such as C01 for the first Medieval one, as make_era_backgrounds.py names them in the theme.
	// All are in the theme, so another number shows at the next screen, without the restart that replacing a picture took (the user's question, 2026-12-03).
	// A modmod's eras past the last one use its pictures. (Claude code Opus 5.5) -->
	int const iEra = range(static_cast<int>(GET_PLAYER((PlayerTypes)iPlayer).getCurrentEra()), 0, (int)g_aiDiploEraPictures.size() - 1);
	bool const bColor = (g_eDiploBackground == DIPLO_BG_COLOR);
	int const iNumber = range(bColor ? g_aiDiploEraColors[iEra] : g_aiDiploEraPictures[iEra], 1, 99);
	char szStyle[4] = { bColor ? 'P' : static_cast<char>('A' + iEra), static_cast<char>('0' + iNumber / 10), static_cast<char>('0' + iNumber % 10), 0 };
	sasWriteDiploStyles(szStyle);
}

__declspec(naked) void sasDiploPanelsCave()
{
	__asm
	{
		pushad
		push dword ptr [esi + 0F8h]
		call sasSetDiploEraStyle
		add esp, 4
		popad
		jmp dword ptr [g_uiDiploPanelsFunction]
	}
}

// <!-- custom: The header's title button: the EXE asks CvGameTextMgr::getTradeScreenTitleIcon for one and adds it, then goes on to the text at uiDIPLO_TITLE_DONE, with a six-byte MOV ESI,[EBP+F8h].
// A jump there lets the DLL send it back to uiDIPLO_TITLE_AGAIN for each further button.
// The stack and EBX are the same at both places, and the other registers are loaded anew.
// Both addresses are GOG's; Steam's bytes are the same. See KI#1082.3. (Claude code Opus 5.5) -->
uint const uiDIPLO_TITLE_AGAIN = 0x0055274F;
uint const uiDIPLO_TITLE_DONE = 0x00552919;
byte const g_aDiploTitleStock[] = { 0x8B, 0xB5, 0xF8, 0x00, 0x00, 0x00 };
uint g_uiDiploTitleAgain = 0;
uint g_uiDiploTitleNext = 0;

bool __cdecl sasIsNextDiploTitleIcon()
{
	return GAMETEXT.isNextTradeScreenTitleIcon();
}

__declspec(naked) void sasDiploTitleIconCave()
{
	__asm
	{
		call sasIsNextDiploTitleIcon
		test al, al
		jz done
		jmp dword ptr [g_uiDiploTitleAgain]
	done:
		mov esi, dword ptr [ebp + 0F8h]
		jmp dword ptr [g_uiDiploTitleNext]
	}
}

// <!-- custom: The header's text: the EXE makes a label of plain text in one font and color.
// The labels of Python screens are the same control, given a formatted text object made from a string with tags (the function behind CyGInterfaceScreen.setLabel), so the same calls are made here, just before the header's label is added to its panel.
// That gives it <font>, <color>, font symbols and several rows.
// The addresses are the EXE's string constructor and destructor, the parser of the tags, and the label's content and style setters, for GOG and Steam. See KI#1082.3. (Claude code Opus 5.5) -->
uint const uiDIPLO_TEXT_SITE = 0x00552AD3;
byte const g_aDiploTextStock[] = { 0x8B, 0x8D, 0xD4, 0x01, 0x00, 0x00 };
enum DiploTextFunction { DIPLO_TEXT_STRING, DIPLO_TEXT_PARSE, DIPLO_TEXT_STRING_FREE, DIPLO_TEXT_SET, DIPLO_TEXT_STYLE, NUM_DIPLO_TEXT_FUNCTIONS };
uint const g_auiDiploTextGog[NUM_DIPLO_TEXT_FUNCTIONS] = { 0x0074E4CE, 0x006C6EA0, 0x00749237, 0x007BC615, 0x007AE022 };
uint const g_auiDiploTextSteam[NUM_DIPLO_TEXT_FUNCTIONS] = { 0x0074E116, 0x006C74A0, 0x00748FE3, 0x007BBCD1, 0x007AD6DF };
uint const* g_puiDiploText = NULL;
uint g_uiDiploTextNext = 0;

// <!-- custom: __fastcall with an unused second argument passes the object in ECX, as the EXE's member functions expect. (Claude code Opus 5.5) -->
void __cdecl sasFormatDiploHeader(int* piLabel)
{
	CvWString const& szText = GAMETEXT.getTradeScreenHeaderText();
	if (piLabel == NULL || szText.empty())
		return;
	typedef void* (__fastcall* StringFunction)(void*, int, wchar const*, int);
	typedef int* (__cdecl* ParseFunction)(void*, int, int);
	typedef void (__fastcall* FreeFunction)(void*, int);
	typedef void (__fastcall* SetFunction)(void*, int, void*);
	typedef void (__fastcall* StyleFunction)(void*, int, uint, uint, int);
	typedef void (__fastcall* ReleaseFunction)(void*, int, int);
	void* pString = NULL;
	reinterpret_cast<StringFunction>(g_puiDiploText[DIPLO_TEXT_STRING])(&pString, 0, szText.GetCString(), -1);
	int* const piText = reinterpret_cast<ParseFunction>(g_puiDiploText[DIPLO_TEXT_PARSE])(&pString, 0, 1);
	reinterpret_cast<FreeFunction>(g_puiDiploText[DIPLO_TEXT_STRING_FREE])(&pString, 0);
	if (piText == NULL)
		return;
	reinterpret_cast<SetFunction>(g_puiDiploText[DIPLO_TEXT_SET])(piLabel, 0, piText + 6);
	reinterpret_cast<StyleFunction>(g_puiDiploText[DIPLO_TEXT_STYLE])(piLabel, 0, (piLabel[0x16] & 0xFFFFCFFF) | 0x4000, piLabel[0x17], 0);
	// <!-- custom: The label keeps its own reference; this gives back the one the parser returned. (Claude code Opus 5.5) -->
	reinterpret_cast<ReleaseFunction>((*reinterpret_cast<void***>(piText))[4])(piText, 0, 0);
}

// <!-- custom: After the text, the EXE goes on to the buttons at the right.
// Sent back to uiDIPLO_TITLE_AGAIN instead, it adds another button and another text: the attitude's smiley and its name.
// A smiley inside the text sat above its line, as pictures in text stand on the baseline, and the font's own smiley was small. See KI#1082.3. (Claude code Opus 5.5) -->
uint const uiDIPLO_PART_SITE = 0x00552AFE;
uint g_uiDiploPartNext = 0;

bool __cdecl sasIsNextDiploHeaderPart()
{
	return GAMETEXT.isNextTradeScreenHeaderPart();
}

__declspec(naked) void sasDiploHeaderPartCave()
{
	__asm
	{
		call sasIsNextDiploHeaderPart
		test al, al
		jz done
		jmp dword ptr [g_uiDiploTitleAgain]
	done:
		push 8Ch
		jmp dword ptr [g_uiDiploPartNext]
	}
}

__declspec(naked) void sasDiploHeaderTextCave()
{
	__asm
	{
		push esi
		call sasFormatDiploHeader
		add esp, 4
		mov ecx, dword ptr [ebp + 1D4h]
		jmp dword ptr [g_uiDiploTextNext]
	}
}

class DiploScreenSizeMod : public SelfMod
{
public:
	// <!-- custom: bStock writes BtS's own numbers back, for SAS_EXE_P_DYNAM_DIPLO_ON switched off during play. (Claude code Opus 5.5) -->
	DiploScreenSizeMod(bool bGog, bool bSteam, int iScreenWidth, int iScreenHeight, bool bStock) : m_bGog(bGog), m_bSteam(bSteam), m_iScreenWidth(iScreenWidth), m_iScreenHeight(iScreenHeight), m_bStock(bStock) {}
protected:
	bool apply() // override
	{
		// <!-- custom: How far each function's sites sit above GOG's in Steam's EXE. (Claude code Opus 5.5) -->
		static int const aiSteamShift[NUM_DIPLO_FUNCTIONS] = { 0x1380, 0xD80, 0xD70 };
		static int const aiNoShift[NUM_DIPLO_FUNCTIONS] = { 0, 0, 0 };
		// <!-- custom: Found once per process; afterwards the sites hold our numbers, so only the first call compares them with BtS's. (Claude code Opus 5.5) -->
		static int const* s_piShift = NULL;
		if (s_piShift == NULL)
		{
			if (m_bGog && isStock(aiNoShift))
				s_piShift = aiNoShift;
			else if (m_bSteam && isStock(aiSteamShift))
				s_piShift = aiSteamShift;
			else return false;
		}
		m_piShift = s_piShift;
		// <!-- custom: Each function's code is made writable once: restorePageProtections undoes the calls in the order they were made, so a second call on one page would leave it writable. (Claude code Opus 5.5) -->
		if (!unprotectPage(reinterpret_cast<LPVOID>(uiDIPLO_PANELS_SITE + m_piShift[DIPLO_MIDDLE_SP]), 0x2946) ||
			!unprotectPage(reinterpret_cast<LPVOID>(0x0057F487 + m_piShift[DIPLO_SIDES]), 0x280) ||
			!unprotectPage(reinterpret_cast<LPVOID>(0x0058CE05 + m_piShift[DIPLO_MIDDLE_MP]), 0xB61))
		{
			return false;
		}
		if (m_bStock)
			writeStock();
		else writeLayout();
		// <!-- custom: ci_define_uncached: read when the resolution or a live override changes, which is rare. (Claude code Opus 5.5) -->
		char szStyle[4] = "Dip";
		// <!-- custom: The background, SAS_EXE_P_DYNAM_DIPLO_BG, is set as each screen opens, by sasSetDiploEraStyle; until then the solid blue stays. (Claude code Opus 5.5) -->
		if (!m_bStock)
			sasReadDiploEraLooks();
		g_bDiploEraStyles = !m_bStock;
		if (!m_bStock)
			strcpy(szStyle, "SAS");
		g_iDiploStyleShift = (s_piShift == aiSteamShift ? iDIPLO_STEAM_STYLE_SHIFT : 0);
		sasWriteDiploStyles(szStyle);
		FlushInstructionCache(GetCurrentProcess(), NULL, 0);
		return true;
	}
private:
	bool const m_bGog;
	bool const m_bSteam;
	int const m_iScreenWidth;
	int const m_iScreenHeight;
	bool const m_bStock;
	int const* m_piShift;

	static bool isInt(uint uiAddress, int iValue)
	{
		return *reinterpret_cast<int*>(uiAddress) == iValue;
	}
	static bool isByte(uint uiAddress, byte iValue)
	{
		return *reinterpret_cast<byte*>(uiAddress) == iValue;
	}
	static bool isStock(int const* piShift)
	{
		for (int i = 0; i < NUM_DIPLO_PANELS; i++)
		{
			DiploPanel const& kPanel = g_aDiploPanels[i];
			uint const uiSize = kPanel.uiSize + piShift[kPanel.eFunction];
			uint const uiCanvasX = kPanel.uiCanvasX + piShift[kPanel.eFunction];
			uint const uiCanvasY = kPanel.uiCanvasY + piShift[kPanel.eFunction];
			if (!sasIsExeCode(uiSize, 16) || !sasIsExeCode(uiCanvasX, 5) || !sasIsExeCode(uiCanvasY, 6) ||
				!isByte(uiSize, 0xC7) || !isByte(uiSize + 8, 0xC7) || !isInt(uiSize + 4, kPanel.iWidth) || !isInt(uiSize + 12, kPanel.iHeight) ||
				!isByte(uiCanvasX, 0x05) || !isInt(uiCanvasX + 1, -iDIPLO_STOCK_WIDTH) || !isByte(uiCanvasY, 0x8D) || !isInt(uiCanvasY + 2, -iDIPLO_STOCK_HEIGHT))
			{
				return false;
			}
		}
		for (int i = 0; i < ARRAYSIZE(g_aDiploIcons); i++)
		{
			uint const uiSite = g_aDiploIcons[i].uiSite + piShift[g_aDiploIcons[i].eFunction];
			if (!sasIsExeCode(uiSite, 5) || !isByte(uiSite, 0xB8) || !isInt(uiSite + 1, iDIPLO_STOCK_ICON))
				return false;
		}
		uint const uiPortrait = uiDIPLO_PORTRAIT_SITE + piShift[DIPLO_MIDDLE_SP];
		uint const uiPart = uiDIPLO_PART_SITE + piShift[DIPLO_MIDDLE_SP];
		uint const uiPortraitX = uiDIPLO_PORTRAIT_X_SITE + piShift[DIPLO_MIDDLE_SP];
		if (!sasIsExeCode(uiPart, 5) || !isByte(uiPart, 0x68) || !isInt(uiPart + 1, 0x8C) || !sasIsExeCode(uiPortraitX, sizeof(g_aDiploPortraitXStock)) || memcmp(reinterpret_cast<void*>(uiPortraitX), g_aDiploPortraitXStock, sizeof(g_aDiploPortraitXStock)) != 0)
			return false;
		uint const uiPanels = uiDIPLO_PANELS_SITE + piShift[DIPLO_MIDDLE_SP];
		if (!sasIsExeCode(uiPanels, 5) || !isByte(uiPanels, 0xE8) || !isInt(uiPanels + 1, uiDIPLO_PANELS_FUNCTION + piShift[DIPLO_SIDES] - uiPanels - 5))
			return false;
		uint const uiTitle = uiDIPLO_TITLE_DONE + piShift[DIPLO_MIDDLE_SP];
		if (!sasIsExeCode(uiTitle, sizeof(g_aDiploTitleStock)) || memcmp(reinterpret_cast<void*>(uiTitle), g_aDiploTitleStock, sizeof(g_aDiploTitleStock)) != 0)
			return false;
		uint const uiText = uiDIPLO_TEXT_SITE + piShift[DIPLO_MIDDLE_SP];
		if (!sasIsExeCode(uiText, sizeof(g_aDiploTextStock)) || memcmp(reinterpret_cast<void*>(uiText), g_aDiploTextStock, sizeof(g_aDiploTextStock)) != 0)
			return false;
		return (sasIsExeCode(uiPortrait, 13) && isByte(uiPortrait, 0x68) && isInt(uiPortrait + 1, iDIPLO_STOCK_PORTRAIT_HEIGHT) && isByte(uiPortrait + 8, 0xB9) && isInt(uiPortrait + 9, iDIPLO_STOCK_PORTRAIT_WIDTH));
	}

	void write(DiploFunction eFunction, uint uiAddress, int iValue) const
	{
		*reinterpret_cast<int*>(uiAddress + m_piShift[eFunction]) = iValue;
	}
	// <!-- custom: Places one panel at (iX, iY) of the game window; see the canvas note above the class. (Claude code Opus 5.5) -->
	void place(DiploPanelTypes ePanel, int iX, int iY, int iWidth, int iHeight) const
	{
		DiploPanel const& kPanel = g_aDiploPanels[ePanel];
		write(kPanel.eFunction, kPanel.uiCanvasX + 1, 2 * (iX - kPanel.iX) - m_iScreenWidth);
		write(kPanel.eFunction, kPanel.uiCanvasY + 2, 2 * (iY - kPanel.iY) - m_iScreenHeight);
		write(kPanel.eFunction, kPanel.uiSize + 4, iWidth);
		write(kPanel.eFunction, kPanel.uiSize + 12, iHeight);
	}
	void writeIconsAndPortrait(int iIcon, int iPortraitWidth, int iPortraitHeight) const
	{
		for (int i = 0; i < ARRAYSIZE(g_aDiploIcons); i++)
			write(g_aDiploIcons[i].eFunction, g_aDiploIcons[i].uiSite + 1, iIcon);
		write(DIPLO_MIDDLE_SP, uiDIPLO_PORTRAIT_SITE + 1, iPortraitHeight);
		write(DIPLO_MIDDLE_SP, uiDIPLO_PORTRAIT_SITE + 9, iPortraitWidth);
	}
	void writeHeader(bool bStock) const
	{
		uint const uiTitle = uiDIPLO_TITLE_DONE + m_piShift[DIPLO_MIDDLE_SP];
		byte* const pTitle = reinterpret_cast<byte*>(uiTitle);
		uint const uiText = uiDIPLO_TEXT_SITE + m_piShift[DIPLO_MIDDLE_SP];
		byte* const pText = reinterpret_cast<byte*>(uiText);
		byte* const pPart = reinterpret_cast<byte*>(uiDIPLO_PART_SITE + m_piShift[DIPLO_MIDDLE_SP]);
		byte* const pPortraitX = reinterpret_cast<byte*>(uiDIPLO_PORTRAIT_X_SITE + m_piShift[DIPLO_MIDDLE_SP]);
		byte* const pPanels = reinterpret_cast<byte*>(uiDIPLO_PANELS_SITE + m_piShift[DIPLO_MIDDLE_SP]);
		g_uiDiploPanelsFunction = uiDIPLO_PANELS_FUNCTION + m_piShift[DIPLO_SIDES];
		*reinterpret_cast<int*>(pPanels + 1) = (bStock ? static_cast<int>(g_uiDiploPanelsFunction) : reinterpret_cast<int>(&sasDiploPanelsCave)) - reinterpret_cast<int>(pPanels + 5);
		if (bStock)
		{
			memcpy(pTitle, g_aDiploTitleStock, sizeof(g_aDiploTitleStock));
			memcpy(pText, g_aDiploTextStock, sizeof(g_aDiploTextStock));
			pPart[0] = 0x68;
			*reinterpret_cast<int*>(pPart + 1) = 0x8C;
			memcpy(pPortraitX, g_aDiploPortraitXStock, sizeof(g_aDiploPortraitXStock));
			return;
		}
		g_uiDiploTitleAgain = uiDIPLO_TITLE_AGAIN + m_piShift[DIPLO_MIDDLE_SP];
		g_uiDiploTitleNext = uiTitle + sizeof(g_aDiploTitleStock);
		pTitle[0] = 0xE9;
		*reinterpret_cast<int*>(pTitle + 1) = reinterpret_cast<int>(&sasDiploTitleIconCave) - reinterpret_cast<int>(pTitle + 5);
		pTitle[5] = 0x90;
		g_puiDiploText = (m_piShift[DIPLO_MIDDLE_SP] == 0 ? g_auiDiploTextGog : g_auiDiploTextSteam);
		g_uiDiploTextNext = uiText + sizeof(g_aDiploTextStock);
		pText[0] = 0xE9;
		*reinterpret_cast<int*>(pText + 1) = reinterpret_cast<int>(&sasDiploHeaderTextCave) - reinterpret_cast<int>(pText + 5);
		pText[5] = 0x90;
		g_uiDiploPortraitXNext = reinterpret_cast<uint>(pPortraitX) + sizeof(g_aDiploPortraitXStock);
		pPortraitX[0] = 0xE9;
		*reinterpret_cast<int*>(pPortraitX + 1) = reinterpret_cast<int>(&sasDiploPortraitXCave) - reinterpret_cast<int>(pPortraitX + 5);
		pPortraitX[5] = 0x90;
		g_uiDiploPartNext = reinterpret_cast<uint>(pPart) + 5;
		pPart[0] = 0xE9;
		*reinterpret_cast<int*>(pPart + 1) = reinterpret_cast<int>(&sasDiploHeaderPartCave) - reinterpret_cast<int>(pPart + 5);
	}
	void writeStock() const
	{
		writeHeader(true);
		for (int i = 0; i < NUM_DIPLO_PANELS; i++)
		{
			DiploPanel const& kPanel = g_aDiploPanels[i];
			write(kPanel.eFunction, kPanel.uiCanvasX + 1, -iDIPLO_STOCK_WIDTH);
			write(kPanel.eFunction, kPanel.uiCanvasY + 2, -iDIPLO_STOCK_HEIGHT);
			write(kPanel.eFunction, kPanel.uiSize + 4, kPanel.iWidth);
			write(kPanel.eFunction, kPanel.uiSize + 12, kPanel.iHeight);
		}
		writeIconsAndPortrait(iDIPLO_STOCK_ICON, iDIPLO_STOCK_PORTRAIT_WIDTH, iDIPLO_STOCK_PORTRAIT_HEIGHT);
	}
	void writeLayout() const
	{
		writeHeader(false);
		// <!-- custom: ci_define_uncached: runs only when the patch is written, at a resolution change or a live override of the switch or the era looks, which is rare, and writes its result into the EXE's code, which is the cache.
		// The sizes were live while the screen was made, which kept them out of a static const (the user's question, 2026-12-04); settled, they left the live list on 2026-12-09, as no player needs them during play. (Claude code Opus 5.5) -->
		// <!-- custom: The whole screen: never smaller than BtS's 1024 x 768, so its texts and lists fit, but never larger than the window, which wins. (Claude code Opus 5.5) -->
		int const iMaxWidth = std::min(m_iScreenWidth, std::max(iDIPLO_STOCK_WIDTH, m_iScreenWidth * GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_WIDTH_PCT") / 100 + GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_WIDTH_ADD")));
		int const iHeight = std::min(m_iScreenHeight, std::max(iDIPLO_STOCK_HEIGHT, m_iScreenHeight * GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_HEIGHT_PCT") / 100 + GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_HEIGHT_ADD")));
		int const iGap = GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_COLUMN_GAP");
		int const iHeader = GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_HEADER_HEIGHT");
		// <!-- custom: A number of rows, as rows keep their size at any resolution; was 17% of the height, then that raised to whole rows, as the last one was cut (the user's remarks, 2026-12-03).
		// At 1080 pixels that gave 5 rows, but the "Clear Table" button covered the last one, so only 4 items showed; its height now counts with the title's (the user's screenshot, 2026-12-04). (Claude code Opus 5.5) -->
		// <!-- custom: Never more than three quarters of the height, so large numbers cannot leave the tables above no height (Codex's reviews). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		int const iOffersMax = iHeight * 3 / 4;
		int const iOfferRow = std::max(1, GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_OFFER_ROW_HEIGHT"));
		int const iOfferRest = GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_OFFER_REST_HEIGHT");
		int const iOfferRows = range(GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_OFFER_ROWS"), 1, std::max(1, (iOffersMax - iOfferRest) / iOfferRow));
		int const iOffers = std::min(iOffersMax, iOfferRest + iOfferRows * iOfferRow);
		// <!-- custom: The portrait takes the height the header and the conversation leave, or the width the trade lists leave at their minimum, in BtS's proportions.
		// The frame around it keeps its 64 px sides and 5 px top and bottom, as its border art does not scale (RI).
		// The middle column is as wide as that frame, so no map shows beside it, and the trade lists and the conversation get what is left. (Claude code Opus 5.5) -->
		int const iTalkMin = iHeight * GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_TALK_PCT") / 100;
		// <!-- custom: The column is wider than the portrait's frame by this, shared between both sides: its header holds many buttons, while the trade lists had width to spare and are easier to read when narrower (the user's idea, 2026-12-03).
		// A wider portrait was tried instead, but the EXE enlarged the leader to fill it and cut off hats and crowns. (Claude code Opus 5.5) -->
		int const iCentreAdd = std::max(0, GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_CENTRE_ADD")) & ~1;
		int const iFrameWidthMax = iMaxWidth - iCentreAdd - 2 * (GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_LIST_WIDTH_MIN") + iGap);
		int const iPortraitHeight = std::min(iHeight - iHeader - iTalkMin - iDIPLO_FRAME_HEIGHT, (iFrameWidthMax - iDIPLO_FRAME_WIDTH) * iDIPLO_STOCK_PORTRAIT_HEIGHT / iDIPLO_STOCK_PORTRAIT_WIDTH);
		int const iPortraitWidth = iPortraitHeight * iDIPLO_STOCK_PORTRAIT_WIDTH / iDIPLO_STOCK_PORTRAIT_HEIGHT;
		int const iFrameWidth = iPortraitWidth + iDIPLO_FRAME_WIDTH + iCentreAdd;
		int const iFrameHeight = iPortraitHeight + iDIPLO_FRAME_HEIGHT;
		// <!-- custom: The trade lists' text keeps its size, so on a large window they stop at a width, and the screen is narrower than asked. (Claude code Opus 5.5) -->
		int const iListWidth = std::min(GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_LIST_WIDTH_MAX"), (iMaxWidth - iFrameWidth - 2 * iGap) / 2);
		int const iWidth = iFrameWidth + 2 * (iListWidth + iGap);
		// <!-- custom: The anchor: the percent of the free space left of and above the screen, so 50 centres it and 100 puts it against the right or bottom edge. (Claude code Opus 5.5) -->
		int const iFreeWidth = m_iScreenWidth - iWidth;
		int const iFreeHeight = m_iScreenHeight - iHeight;
		int const iLeft = range(iFreeWidth * GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_X_PCT") / 100 + GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_X_ADD"), -iDIPLO_PANEL_EDGE, iFreeWidth + iDIPLO_PANEL_EDGE);
		int const iTop = range(iFreeHeight * GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_Y_PCT") / 100 + GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_Y_ADD"), -iDIPLO_PANEL_EDGE, iFreeHeight + iDIPLO_PANEL_EDGE);
		int const iRight = iLeft + iWidth - iListWidth;
		int const iMiddle = iLeft + iListWidth + iGap;
		int const iTalkTop = iTop + iHeader + iFrameHeight;
		int const iTalk = iHeight - iHeader - iFrameHeight;
		place(DIPLO_LEFT_HAS, iLeft, iTop, iListWidth, iHeight - iOffers);
		place(DIPLO_RIGHT_HAS, iRight, iTop, iListWidth, iHeight - iOffers);
		place(DIPLO_LEFT_OFFERS, iLeft, iTop + iHeight - iOffers, iListWidth, iOffers);
		place(DIPLO_RIGHT_OFFERS, iRight, iTop + iHeight - iOffers, iListWidth, iOffers);
		place(DIPLO_HEADER_SP, iMiddle, iTop, iFrameWidth, iHeader);
		place(DIPLO_HEADER_MP, iMiddle, iTop, iFrameWidth, iHeader);
		place(DIPLO_CENTRE_SP, iMiddle, iTop + iHeader, iFrameWidth, iFrameHeight);
		place(DIPLO_CENTRE_MP, iMiddle, iTop + iHeader, iFrameWidth, iFrameHeight);
		place(DIPLO_TALK_SP, iMiddle, iTalkTop, iFrameWidth, iTalk);
		place(DIPLO_TALK_MP, iMiddle, iTalkTop, iFrameWidth, iTalk);
		writeIconsAndPortrait(GC.getDefineINT("SAS_EXE_P_DYNAM_DIPLO_ICON_SIZE"), iPortraitWidth, iPortraitHeight);
		g_iDiploPortraitX = iDIPLO_STOCK_PORTRAIT_X + iCentreAdd / 2;
	}
};

} // (end of unnamed namespace)


void Civ4BeyondSwordPatches::showErrorMsgToPlayer(CvWString szMsg)
{
	// Don't need more error messages if assertions are enabled
#ifndef FASSERT_ENABLE
	if (GC.IsGraphicsInitialized() && GC.getGame().getActivePlayer() != NO_PLAYER)
	{
		gDLL->getInterfaceIFace()->addMessage(GC.getGame().getActivePlayer(), true,
				GC.getEVENT_MESSAGE_TIME(), szMsg, NULL, MESSAGE_TYPE_INFO, NULL,
				(ColorTypes)GC.getInfoTypeForString("COLOR_RED"));
	}
#endif
}


void Civ4BeyondSwordPatches::patchPlotIndicatorSize()
{
	int const iScreenHeight = GC.getGame().getScreenHeight();
	if (iScreenHeight <= 0)
	{
		FErrorMsg("Caller should've ensured that screen dims are set");
		return;
	}
	// (If we fail past here, there won't be a point in trying again.)
	m_bPlotIndicatorSizePatched = true;
	// <!-- custom: Its own switch, now that SAS ports more EXE patches and SAS_EXE_P_ON alone would turn them all off together; off counts as done, so no error message is shown.
	// ci_define_uncached: read again only when the resolution, the field of view or a BUG map option changes, which is rare; it first said "once per process", which Codex's review (GPT-6.2-Sol) found untrue. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if (!GC.getDefineBOOL("SAS_EXE_P_PLOT_INDICATOR_ON"))
		return;
	if (!PlotIndicatorSizeMod(iScreenHeight).applyIfEnabled())
	{
		showErrorMsgToPlayer(
				"Failed to change balloon icon size. To avoid seeing "
				"this error message, set the size to \"BtS\" on the Map tab "
				"of the BUG menu. If using Steam, consider installing the "
				"\"unsupported beta\" version of BtS.");
	}
}

// advc.092c:
void Civ4BeyondSwordPatches::setHelpTextAreaSize(float fWidth)
{
	if (abs(fWidth - getHelpTextAreaWidth()) < 0.5f)
		return;
	m_fHelpTextAreaWidth = fWidth;
	// <!-- custom: Its own switch, like SAS_EXE_P_PLOT_INDICATOR_ON; ci_define_uncached: this runs only when the width setting changes. (Claude code Opus 5.5) -->
	if (!GC.getDefineBOOL("SAS_EXE_P_HELP_TEXT_AREA_ON"))
		return;
	if (!HelpTextAreaWidthMod(fWidth).applyIfEnabled())
		FErrorMsg("Failed to change help text area width");
}

// <!-- custom: Called once at the end of LoadPreMenuGlobals, so the size is in place before the main menu can open a setup screen; RI calls its version at the same point.
// ci_define_uncached: these define reads run once per process, so they need no static const cache; the six values are kept in globals so that sasSetupScreenGetSize, which runs each time a setup screen opens, does no string lookup. See KI#1082. (Claude code Opus 5.5) -->
void Civ4BeyondSwordPatches::patchSetupScreenSize()
{
	// <!-- custom: Test AdvCiv's master switch here rather than through applyIfEnabled, which returns true when the switch is off and nothing was applied; m_bSetupScreenSizePatched must mean the bytes were written. (Claude code Opus 5.5) -->
	if (!GC.getDefineBOOL("SAS_EXE_P_ON") || !GC.getDefineBOOL("SAS_EXE_P_DYNAM_MAIN_MENU_ON"))
		return;
	g_iSetupScreenWidthPercent = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_WIDTH_PCT");
	g_iSetupScreenHeightPercent = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_HEIGHT_PCT");
	g_iSetupScreenWidthAdd = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_WIDTH_ADD");
	g_iSetupScreenHeightAdd = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_HEIGHT_ADD");
	g_iSetupScreenWidthFreeMin = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_WIDTH_FREE_MIN");
	g_iSetupScreenHeightFreeMin = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_HEIGHT_FREE_MIN");
	bool const bGog = GC.getDefineBOOL("SAS_EXE_P_GOG_ON");
	bool const bSteam = GC.getDefineBOOL("SAS_EXE_P_STEAM_ON");
	SetupScreenSizeMod patch(bGog, bSteam);
	m_bSetupScreenSizePatched = patch.applyIfEnabled();
	FAssertMsg(m_bSetupScreenSizePatched, "Setup screen size patch skipped: unknown EXE, or its build switched off");
	// <!-- custom: The globe follows the box, so it is hooked only when the box patch was applied.
	// Until the box is first sized, the cave reads 0 and leaves the EXE's size alone. See KI#1082. (Claude code Opus 5.5) -->
	if (!m_bSetupScreenSizePatched || !GC.getDefineBOOL("SAS_EXE_P_DYNAM_MAIN_MENU_GLOBE_ON"))
		return;
	g_iSetupScreenGlobeWidthPercent = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_GLOBE_WIDTH_PCT");
	g_iSetupScreenGlobeHeightPercent = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_GLOBE_HEIGHT_PCT");
	g_iSetupScreenGlobeWidthAdd = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_GLOBE_WIDTH_ADD");
	g_iSetupScreenGlobeHeightAdd = GC.getDefineINT("SAS_EXE_P_DYNAM_MAIN_MENU_GLOBE_HEIGHT_ADD");
	g_bSetupScreenGlobeOn = true;
	SetupScreenGlobeMod globePatch(bGog, bSteam);
	m_bSetupScreenGlobePatched = globePatch.applyIfEnabled();
	FAssertMsg(m_bSetupScreenGlobePatched, "Setup screen globe patch skipped: unknown EXE");
}

// <!-- custom: The game keeps its resolution, and Windows stretches the picture over the monitor; the mouse follows, as the EXE scales it by the window's size (tested at 1920 x 1080 on a 3840 x 2160 monitor, 2026-12-03).
// The user asked for a fullscreen look that stays windowed, so the Start key and other programs work as usual, unlike in BtS's own fullscreen.
// ci_define_uncached: live: runs only at a resolution change or a live override, which is rare, and the window keeps its style until the next one. See KI#7.3. (Claude code Opus 5.5) -->
void sasUpdateBorderlessWindow()
{
	std::pair<HWND,int> best(static_cast<HWND>(NULL), 0);
	EnumWindows(sasFindLargestOwnWindow, reinterpret_cast<LPARAM>(&best));
	HWND const hWnd = best.first;
	if (hWnd == NULL || !sasIsGameWindow(hWnd))
		return;
	// <!-- custom: The frame taken away and the window's old place, both given back when the setting is switched off; 0 while the window has its own.
	// Kept with its window, so a window the EXE makes anew is never taken for ours (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	// <!-- custom: The place is the window's whole placement, as kept by GetWindowPlacement, rather than its outer rectangle: a maximized window got the frame back at its maximized corner with WS_MAXIMIZE still set, so it was neither maximized nor where it had been (Codex's review, 2026-12-03). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	static LONG s_iFrame = 0;
	static HWND s_hFrameless = NULL;
	static WINDOWPLACEMENT s_kPlacement;
	if (hWnd != s_hFrameless)
		s_iFrame = 0;
	if (GC.getDefineBOOL("SAS_BORDERLESS_WINDOW_ON"))
	{
		// <!-- custom: No frame that we did not take means BtS's fullscreen, or a window another tool made borderless: left alone. (Claude code Opus 5.5) -->
		if ((GetWindowLongA(hWnd, GWL_STYLE) & WS_CAPTION) == WS_CAPTION)
		{
			if (s_iFrame == 0)
			{
				s_kPlacement.length = sizeof(s_kPlacement);
				if (!GetWindowPlacement(hWnd, &s_kPlacement))
					return;
				// <!-- custom: A maximized window is restored first, without taking the keyboard, as resizing it while maximized kept WS_MAXIMIZE; desktop_windows.py's borderless does the same. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
				if (IsZoomed(hWnd))
					ShowWindow(hWnd, SW_SHOWNOACTIVATE);
			}
			s_iFrame = (GetWindowLongA(hWnd, GWL_STYLE) & (WS_CAPTION | WS_THICKFRAME));
			s_hFrameless = hWnd;
		}
		else if (s_iFrame == 0)
			return;
		// <!-- custom: The style is read after the restore above, which clears WS_MAXIMIZE. (Claude code Opus 5.5) -->
		LONG const iStyle = GetWindowLongA(hWnd, GWL_STYLE);
		MONITORINFO kMonitor;
		kMonitor.cbSize = sizeof(kMonitor);
		if (!GetMonitorInfo(MonitorFromWindow(hWnd, MONITOR_DEFAULTTONEAREST), &kMonitor))
			return;
		RECT const& kRect = kMonitor.rcMonitor;
		SetWindowLongA(hWnd, GWL_STYLE, iStyle & ~(WS_CAPTION | WS_THICKFRAME));
		// <!-- custom: Topmost, then an ordinary window again: that lifts it above the others without taking the keyboard, where HWND_TOP left it under SASPilot's console (2026-12-03).
		// The taskbar hides once the game is the active window, as for any program that fills the screen. (Claude code Opus 5.5) -->
		bool const bPlaced = SetWindowPos(hWnd, HWND_TOPMOST, kRect.left, kRect.top, kRect.right - kRect.left, kRect.bottom - kRect.top, SWP_FRAMECHANGED | SWP_NOACTIVATE) != 0;
		SetWindowPos(hWnd, HWND_NOTOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE);
		// <!-- custom: Tells tools reading the window, such as SASPilot on the SASPilot branch, that it fills its monitor whatever the resolution. (Claude code Opus 5.5) -->
		if (bPlaced)
			SetPropA(hWnd, "SAS_BORDERLESS_WINDOW", reinterpret_cast<HANDLE>(1));
	}
	else if (s_iFrame != 0)
	{
		// <!-- custom: The frame goes back around the current resolution, which may have changed meanwhile, at the window's old top-left corner, and a window that was maximized is maximized again. (Claude code Opus 5.5) -->
		LONG const iStyle = GetWindowLongA(hWnd, GWL_STYLE);
		RECT kRect = { 0, 0, GC.getGame().getScreenWidth(), GC.getGame().getScreenHeight() };
		AdjustWindowRect(&kRect, iStyle | s_iFrame, FALSE);
		SetWindowLongA(hWnd, GWL_STYLE, iStyle | s_iFrame);
		SetWindowPos(hWnd, NULL, 0, 0, 0, 0, SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE);
		WINDOWPLACEMENT kPlacement = s_kPlacement;
		kPlacement.rcNormalPosition.right = kPlacement.rcNormalPosition.left + kRect.right - kRect.left;
		kPlacement.rcNormalPosition.bottom = kPlacement.rcNormalPosition.top + kRect.bottom - kRect.top;
		kPlacement.showCmd = (s_kPlacement.showCmd == SW_SHOWMAXIMIZED ? SW_SHOWMAXIMIZED : SW_SHOWNOACTIVATE);
		bool const bPlaced = SetWindowPlacement(hWnd, &kPlacement) != 0;
		// <!-- custom: Forgotten only once the frame is back, so a failed step is tried again at the next update rather than leaving the window borderless with nothing to restore (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if (bPlaced && (GetWindowLongA(hWnd, GWL_STYLE) & s_iFrame) == s_iFrame)
		{
			RemovePropA(hWnd, "SAS_BORDERLESS_WINDOW");
			s_iFrame = 0;
		}
	}
}

// <!-- custom: Its own function, so its read carries the live: reason the switch needs, apart from the startup-only switches read beside it, and CI fails it if the switch leaves the live list (Codex's review, 2026-12-09).
// ci_define_uncached: live: read when the resolution or a live override changes, which is rare. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
bool sasIsDiploScreenSizeOn()
{
	return GC.getDefineBOOL("SAS_EXE_P_DYNAM_DIPLO_ON");
}

// <!-- custom: Called when the game's resolution is first known or changes, and after a live define override, so the next diplomacy screen opens with the new sizes, switch or era looks; before any of these the stock numbers stay. (Claude code Opus 5.5) -->
void Civ4BeyondSwordPatches::patchDiploScreenSize()
{
	int const iScreenWidth = GC.getGame().getScreenWidth();
	int const iScreenHeight = GC.getGame().getScreenHeight();
	if (iScreenWidth <= 0 || iScreenHeight <= 0)
		return;
	// <!-- custom: ci_define_uncached: read when the resolution or a live override changes, which is rare. (Claude code Opus 5.5) -->
	bool const bOn = (GC.getDefineBOOL("SAS_EXE_P_ON") && sasIsDiploScreenSizeOn());
	if (!bOn && !m_bDiploScreenSizePatched)
		return;
	DiploScreenSizeMod patch(GC.getDefineBOOL("SAS_EXE_P_GOG_ON"), GC.getDefineBOOL("SAS_EXE_P_STEAM_ON"), iScreenWidth, iScreenHeight, !bOn);
	// <!-- custom: Kept as it was when nothing was written, so a failed restore is tried again at the next change (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if (patch.applyIfEnabled())
		m_bDiploScreenSizePatched = bOn;
	FAssertMsg(m_bDiploScreenSizePatched == bOn, "Diplomacy screen size patch skipped: unknown EXE, or its build switched off");
}

// <!-- custom: Called once at the end of LoadPreMenuGlobals, beside patchSetupScreenSize, so the reset is in place before the first Simple Game.
// ci_define_uncached: these define reads run once per process. See KI#106. (Claude code Opus 5.5) -->
void Civ4BeyondSwordPatches::patchSimpleGameOptionPage()
{
	// <!-- custom: The master switch is tested here, as in patchSetupScreenSize, so m_bSimpleGameOptionPagePatched means the bytes were written. (Claude code Opus 5.5) -->
	if (!GC.getDefineBOOL("SAS_EXE_P_ON") || !GC.getDefineBOOL("SAS_EXE_P_SIMPLE_GAME_OPT_PAGE_ON"))
		return;
	SimpleGameOptionPageMod patch(GC.getDefineBOOL("SAS_EXE_P_GOG_ON"), GC.getDefineBOOL("SAS_EXE_P_STEAM_ON"));
	m_bSimpleGameOptionPagePatched = patch.applyIfEnabled();
	FAssertMsg(m_bSimpleGameOptionPagePatched, "Simple Game option page patch skipped: unknown EXE, or its build switched off");
}
