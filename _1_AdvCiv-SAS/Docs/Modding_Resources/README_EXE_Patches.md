# AdvCiv-SAS EXE Patches Guide

> **Disclaimer:** this guide is provided only as general information, without any warranty. It does not encourage disassembling, patching or otherwise modifying the game. Anyone who uses it does so at their own risk and responsibility, including for checking and complying with the game's license and the laws that apply to them; see [The game's executable](/LICENSE.md#the-games-executable).
>
> The disclaimer at the top of the [Modding Resources README](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md) and the [copyright and disclaimer](/LICENSE.md#copyright-and-disclaimer) apply here too: these instructions come without any warranty, and we cannot be held responsible for any damage or consequence of following them, correctly or not.

How the user and AI/LLM helpers study runtime patches of `Civ4BeyondSword.exe`: what they are, how to read the EXE with Ghidra, and a map of Realism Invictus's patches checked against our Steam EXE.

Written by Claude Code Opus 5.5 on 2026-11-12.

## Menu

[What EXE patches are](#what-exe-patches-are)\
[Handling the EXE and its copies](#handling-the-exe-and-its-copies)\
[Steam and GOG EXEs](#steam-and-gog-exes)\
[Reading the EXE with Ghidra](#reading-the-exe-with-ghidra)\
[Helpers in LLM_Helpers/exe_analysis](#helpers-in-llm_helpersexe_analysis)\
&emsp;[`dump_exe_image.py`](#dump_exe_imagepy)\
&emsp;[`describe_exe_sites.py`](#describe_exe_sitespy)\
&emsp;[`try_exe_patch.py`](#try_exe_patchpy)\
[Patches in AdvCiv-SAS](#patches-in-advciv-sas)\
&emsp;[Diplomacy screen size (KI#1082.3)](#diplomacy-screen-size-ki10823)\
&emsp;[Found while driving the game with SASPilot](#found-while-driving-the-game-with-saspilot)\
&emsp;[Scenario setup steps opened with /FXSLOAD (KI#1082.2)](#scenario-setup-steps-opened-with-fxsload-ki10822)\
&emsp;[Simple Game option page (KI#106)](#simple-game-option-page-ki106)\
&emsp;&emsp;[Before the patch](#before-the-patch)\
&emsp;&emsp;[Where it came from](#where-it-came-from)\
&emsp;&emsp;[Finding the page](#finding-the-page)\
&emsp;&emsp;[The patch](#the-patch)\
&emsp;&emsp;[Tests](#tests)\
&emsp;&emsp;[Lessons](#lessons)\
[Quick load from Python during an Advanced Start (KI#1084.2)](#quick-load-from-python-during-an-advanced-start-ki10842)\
[Main-menu screens in memory](#main-menu-screens-in-memory)\
[Realism Invictus patch map](#realism-invictus-patch-map)\
&emsp;[UI scaling patches](#ui-scaling-patches)\
&emsp;[Graphics and animation fixes](#graphics-and-animation-fixes)\
&emsp;[Rendering hooks](#rendering-hooks)\
&emsp;[Window and input](#window-and-input)\
&emsp;[Can we trust RI's GOG addresses](#can-we-trust-ris-gog-addresses)\
&emsp;[Lessons from RI's history](#lessons-from-ris-history)\
&emsp;[Lessons from our own setup](#lessons-from-our-own-setup)

## What EXE patches are

Python and the DLL cannot reach everything: some sizes and limits are hardcoded in the EXE, for example the 850x569 pre-game setup window, the +200px reserve under popup headers and the 260px tooltip width.

A DLL can still change them while the game runs: it overwrites a few bytes of the EXE's code in memory, or redirects a call to its own code. The EXE file on disk is never changed.

- AdvCiv started this in [`SelfMod.cpp`](/CvGameCoreDLL/SelfMod.cpp) (`advc.092b`/`advc.092c`, f1rpo's "smc" proof of concept), with the plot indicator size and help text area width.
- Realism Invictus grew the same file to over 6,000 lines in 2026, mostly for UI scaling at larger fonts; see the [map below](#realism-invictus-patch-map). RI's `Documentation/License.txt` says its team allows full and unrestricted use of the mod's assets, so porting its patches is fine, with credit.

## Handling the EXE and its copies

- Never ship a modified EXE: 2K's license, which RI's `License.txt` also reproduces, forbids distributing a changed executable. Runtime patches from the DLL avoid that, which is why AdvCiv and RI use them.
- The same license forbids disassembling the game. Modders such as f1rpo, sqwishy and RI's team read the EXE this way to make patches; the user decides whether we do.
- Keep the decrypted copy and the Ghidra project in `Downloads/AdvCiv-SAS_LLM/exe_analysis/`, outside the repository: they are the game's own code, so never commit, ZIP or share them.

## Steam and GOG EXEs

A patch is written for one exact EXE build. Two builds of BtS 3.19 matter, and RI names them V1 and V2:

| Variant | Builds | On disk |
| --- | --- | --- |
| V1 | GOG and CD/DVD, which share one EXE | plain code |
| V2 | Steam, including its beta branch | code encrypted by Steam's DRM wrapper (SteamStub), which decrypts it in memory at startup |

- This V1/V2 split is RI's, and its comments give each patch an address for both. We only confirmed it on our Steam EXE: it has a `.bind` section, the wrapper's mark, and at RI's version-check address `0x00601EEC` the file held other bytes than RI's expected `PUSH 0x00C4C678`, while the decrypted copy matched.
- Addresses differ between V1 and V2, but discovering or adding one patch does not move the others: the EXE never changes, so each address stays fixed. Two patches clash only if they touch the same bytes.
- RI checks each site's bytes before patching and skips a site that does not match, so an unknown EXE gets no patch rather than a wrong one. Keep that rule for any patch we write.
- Debuggers: on the Steam EXE, the game's main thread is hidden from debuggers, so a breakpoint there ends the game instead of stopping it ([DLL Debugging Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md#why-breakpoints-end-the-game), 2026-11-18).
  - Which part of the EXE sets that flag was not traced. The DRM wrapper, which decrypts the code at startup, is a likely candidate, not established.
  - The V1 EXE has no wrapper and would then likely allow breakpoints; untested, as no GOG or CD/DVD copy was on hand. The DLL Debugging Guide gives the two checks to run on one.
    - Since 2026-12-01 the user's GOG copy (its path is in AGENTS.md) can be checked this way.
    - Checked on 2026-12-02: the GOG EXE has no `.bind` section, none of its threads is hidden, and breakpoints in the DLL stopped it, so on V1 the DLL can be stepped through ([the GOG tests](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md#the-tests-of-2026-12-02-on-the-gog-exe)).
      - It was linked in 2009 and Steam's in 2014, so the build differs too, and the wrapper stays the likely source rather than an established one.
  - SAS was not run on V1 either: our patches use RI's V1 addresses, untested by us, and check each site's bytes first, which is a safeguard rather than a tested result for that pair.
    - Update (2026-12-02): SAS's turn-0 Duel games ran on the GOG EXE for those debugger tests, but whether each patch recognized its V1 bytes and applied was not checked, as nothing logs it outside an assertion build.

## Reading the EXE with Ghidra

The tools, installed on 2026-11-12. They are listed only here, not in [Tools for AI/LLM helpers](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#tools-for-aillm-helpers), which ships in player downloads and only points to this guide:

- Ghidra 12.2, unzipped to `C:\Tools\ghidra_12.2_PUBLIC` from its [GitHub releases](https://github.com/NationalSecurityAgency/ghidra/releases), the zip checked against the release's SHA-256. `support\analyzeHeadless.bat` runs analyses and scripts without the window.
- Temurin JDK 25 (`winget install EclipseAdoptium.Temurin.25.JDK`). Ghidra 12.2 needs Java 25 (`application.java.min=25`), while an older Amazon Corretto JDK 21 comes first on PATH, so set `JAVA_HOME` to `C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot` before running Ghidra yourself, as in step 2 below; `describe_exe_sites.py` sets it itself.
- Two lines added to `C:\Tools\ghidra_12.2_PUBLIC\support\launch.properties` keep Ghidra's settings and cache in `C:\Tools\ghidra_user`; see [Lessons from our own setup](#lessons-from-our-own-setup).

Each step is a command an agent runs itself; the user needs no Ghidra knowledge:

1. [`dump_exe_image.py`](#dump_exe_imagepy) writes a decrypted copy of the EXE.
2. Ghidra's headless analyzer imports that copy into a project once, with the command under `dump_exe_image.py`.
3. [`describe_exe_sites.py`](#describe_exe_sitespy) describes chosen addresses from that project.

The same project also tells which EXE function a debugger's stack frame is in: stacks and dumps show the EXE only as `Civ4BeyondSword+0x...`, since it has no symbols, and that offset plus the EXE's load address of `0x00400000` is the address to describe ([DLL Debugging Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md)).

## Helpers in LLM_Helpers/exe_analysis

These sections moved here verbatim from `LLM_Helpers/README.md` on 2026-11-12, apart from links, so that EXE patch knowledge stays in this guide, which player downloads leave out; `LLM_Helpers/README.md` only points here.

### `dump_exe_image.py`

Writes a decrypted copy of the Steam EXE that Ghidra can read, to `Downloads/AdvCiv-SAS_LLM/exe_analysis/Civ4BeyondSword_decrypted.exe`, outside the repo.

- Why it exists: the Steam EXE is wrapped by Steam's DRM (SteamStub). It has a `.bind` section and its `.text` code is encrypted on disk, so at Realism Invictus's Steam patch address `0x00601EEC` the file held other bytes than the `PUSH 0x00C4C678` RI's comments expect. RI's separate V1 and V2 addresses already account for this; the copy lets us read the code RI's V2 patches were written for.
- How: it launches Civ4 without a mod, waits until `.text` in memory differs from the file and stops changing, copies the whole image with `ReadProcessMemory`, closes the game it started and rewrites the section table so file offsets equal memory addresses.
  - Copying that early, before any mod DLL loads, keeps runtime EXE patches out of the copy, AdvCiv's own [`SelfMod.cpp`](/CvGameCoreDLL/SelfMod.cpp) included.
  - With `--pid` it reads a running client instead and leaves it open; that copy then includes whatever the loaded DLL already patched.
- It checks RI's Steam ("V2") address and fails if the bytes differ. On 2026-11-12 two runs gave the same `.text` SHA-256 `7d0c5148...` and matched RI, so our Steam EXE is the build RI's V2 patches were written for.
- The copy is for reading only: the game's own EXE is never written.

```powershell
py -I LLM_Helpers/exe_analysis/dump_exe_image.py
```

Then import it into Ghidra without the window, setting `JAVA_HOME` to JDK 25 as described above:

```powershell
& "C:\Tools\ghidra_12.2_PUBLIC\support\analyzeHeadless.bat" "$env:USERPROFILE\Downloads\AdvCiv-SAS_LLM\exe_analysis\ghidra" Civ4BtS -import "$env:USERPROFILE\Downloads\AdvCiv-SAS_LLM\exe_analysis\Civ4BeyondSword_decrypted.exe" -overwrite -max-cpu 2
```

- On 2026-11-12 the import and full auto-analysis took 128 seconds on 2 cores (`-max-cpu 2`, of 16 logical processors); the saved project is then reused without analyzing again.
- Pitfall: run from an agent in the Claude desktop app, Ghidra first stopped with `The data file must be inside the data dir` from its Felix plugin framework. The app is a packaged Windows app, so writes under `AppData\Roaming` by programs it starts are redirected into its own `Packages\Claude_...\LocalCache`, and Felix saw two real paths for one folder.
  - Running outside the agent's sandbox did not help. `-Dapplication.settingsdir` and `-Dapplication.cachedir` lines added to `C:\Tools\ghidra_12.2_PUBLIC\support\launch.properties` move Ghidra's settings and cache to `C:\Tools\ghidra_user`, which is not redirected.
- Added with help of Claude code Opus 5.5.

### `describe_exe_sites.py`

Has headless Ghidra describe EXE addresses: for each, the containing function, ten instructions around it (the address marked `>>`) and the decompiled function, in one text file, so an agent can read a patch site without Ghidra's window.

- It runs `ghidra_scripts/DescribeAddresses.java` on the project imported from [`dump_exe_image.py`](#dump_exe_imagepy)'s copy, read-only and without analyzing again, and finds JDK 25 itself.
- Addresses come as arguments, optionally labelled (`0x0057C9EB:popup_margin`), or from a tab-separated `--file` of address and label.
- Pitfall: `analyzeHeadless.bat` failed on the repository's script folder, since cmd cannot parse `(x86)` and `Sid Meier's` in a batch argument, so the script is copied into a temporary folder first.
- On 2026-11-12 it described 20 of Realism Invictus's Steam patch sites in one run; see the [patch map](#realism-invictus-patch-map).
- Since 2026-12-02 (KI#106):
  - `--exe gog` reads the GOG EXE's own project, `Civ4BtS_GOG`, instead of Steam's `Civ4BtS`. The GOG EXE needs no decrypting, so a plain copy is imported, which took 179 seconds on 2 cores:

    ```powershell
    Copy-Item "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Civ4BeyondSword.exe" "$env:USERPROFILE\Downloads\AdvCiv-SAS_LLM\exe_analysis\Civ4BeyondSword_gog.exe"
    '' | & "C:\Tools\ghidra_12.2_PUBLIC\support\analyzeHeadless.bat" "$env:USERPROFILE\Downloads\AdvCiv-SAS_LLM\exe_analysis\ghidra" Civ4BtS_GOG -import "$env:USERPROFILE\Downloads\AdvCiv-SAS_LLM\exe_analysis\Civ4BeyondSword_gog.exe" -overwrite -max-cpu 2
    ```

  - `--strings TEXT...` lists where the EXE holds each text, ASCII or UTF-16, and every instruction referring to it with its function (`ghidra_scripts/FindStringRefs.java`): the way from a name the EXE uses, such as a Python callback, to its code. It searches bytes, not only Ghidra's defined strings.
  - `--refs ADDRESS...` lists every instruction referring to each address, read, write or call, with its function (`ghidra_scripts/ListRefs.java`): every writer of a global, or every caller of a function.
  - `--symbols NAME...` lists each symbol whose qualified name contains a name, the DLL's exports the EXE imports included, and every instruction referring to it (`ghidra_scripts/ListSymbolRefs.java`).
  - `--exe vanilla` and `--exe warlords` read the GOG copies of `Civilization4.exe` and `Civ4Warlords.exe`, imported the same way (238 seconds for vanilla), to tell whether a BtS EXE bug came from an earlier game.
  - Each run takes about 6 seconds once Ghidra starts.
  - Each report gets its own timestamped file in `exe_analysis/reports/`, such as `refs_gog_20261202T113239Z_4120.txt` (UTC time, then the process ID), unless `--out` names one; they are a few KB of text, and a later run can be compared with an earlier one. Ghidra writes into a temporary file first, so a failed run leaves no report rather than a stale or emptied one (Codex's reviews).

```powershell
py -I LLM_Helpers/exe_analysis/describe_exe_sites.py 0x0057C9EB:popup_margin 0x00616167:tooltip_width
py -I LLM_Helpers/exe_analysis/describe_exe_sites.py --exe gog --strings getCustomMapOptionName
py -I LLM_Helpers/exe_analysis/describe_exe_sites.py --exe gog --refs 0x00C87650
```

- Added with help of Claude code Opus 5.5.

### `try_exe_patch.py`

Writes 32-bit numbers into a running Civ4's memory, to try a patch before writing its C++: no DLL build and no restart.

- Each change gives the address, the number that must be there and the new one, and nothing is written unless all match, so a wrong address or another EXE build is refused.
- The numbers last until that Civ4 closes, and the EXE on disk stays as it is. A patch players get still needs the DLL, which applies it at each launch.
- Written on 2026-12-03 for the diplomacy screen's sizes: its layout was settled this way in three tries, reopening the screen with SASPilot after each, while a Debug-opt build takes minutes per try.
- Below, the header's icons grow from 20 to 40 px: the first command names a wrong number and is refused, the second writes two, and the screen opened next shows them. On the right, SASPilot opens that screen; the "Waiting" text under it is a test label of its own.

<img src="/_1_AdvCiv-SAS/Images/exe_p/exe_patch_tried_live.PNG" alt="exe_patch_tried_live.PNG" width="750">

```powershell
python LLM_Helpers/exe_analysis/try_exe_patch.py --pid 1234 0x55280B=20:40 0x552C83=20:40
```

## Patches in AdvCiv-SAS

All live in [`SelfMod.cpp`](/CvGameCoreDLL/SelfMod.cpp) and switch off together with `SAS_EXE_P_ON` in [GlobalDefines_advciv_sas.xml](/Assets/XML/GlobalDefines_advciv_sas.xml), which replaced AdvCiv's `DISABLE_EXE_RUNTIME_MODS` with the opposite polarity; `SAS_EXE_P_STEAM_ON` and `SAS_EXE_P_GOG_ON` choose which EXE builds to patch.

- AdvCiv's own two: the plot indicator size and the help text area width (`advc.092b`, `advc.092c`). Since 2026-11-12 each also has its own switch, `SAS_EXE_P_PLOT_INDICATOR_ON` and `SAS_EXE_P_HELP_TEXT_AREA_ON`, so one patch can be turned off without the others; before, only the master switch covered them.
- Setup-screen size (2026-11-12, `SAS_EXE_P_DYNAM_MAIN_MENU_*`), ported from RI's `setSetupScreenSize`; see [KI#1082](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082) for the problem and the tests.
  - The site, its disassembly and its expected bytes are RI's. RI rewrites the two size immediates once, one fixed size per font setting. Ours instead writes a 5-byte `JMP` at the function's entry to `sasSetupScreenGetSize` in the DLL, which keeps the replaced function's contract (one stack argument, `RET 4`, the pointer returned in `EAX`).
    - At startup the game's resolution is unknown, since only the splash window exists. Our function runs each time a setup screen opens, measures the game window, and returns `window size * PCT / 100 + ADD` for each side.
  - Before writing, it checks that the site lies in the EXE's committed code (`VirtualQuery`) and holds the expected 20 bytes; otherwise the patch skips itself, as on an unknown EXE.
  - A result larger than the window is cut to its width and to its height minus `SAS_EXE_P_DYNAM_MAIN_MENU_HEIGHT_FREE_MIN` (80 px, a little under twice the bar's 44 px), so the main menu's bottom bar and GO BACK stay visible.
  - Tested on Steam on 2026-11-12 in 1920 x 1080, 2560 x 1380 and 3806 x 2100 windows and in 1920 x 1080 fullscreen; GOG's address is RI's and untested by us.
  - A scenario opened with `/FXSLOAD` once kept the stock size on its Civilization step; see [Scenario setup steps opened with /FXSLOAD](#scenario-setup-steps-opened-with-fxsload-ki10822).
- World-picker globe size (2026-11-12, `SAS_EXE_P_DYNAM_MAIN_MENU_GLOBE_*`), ported from RI's `WorldPickerSizePatch`; see [KI#1082](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082).
  - The hook is RI's: the globe's size is a call argument of the shared function at `0x004D2FE0` (Steam; GOG `0x004D2B90`), not an immediate, so its first 7 bytes, `PUSH -1` and `PUSH offset` of the SEH handler, become a `JMP` to a 64-byte cave from `VirtualAlloc`. The cave overwrites the width and height arguments at `[ESP+8]` and `[ESP+0Ch]`, replays the two pushes and jumps back to entry + 7.
  - Only the cave's content differs: RI multiplies the arguments by one fixed factor per font setting, while ours writes sizes that `sasSetupScreenGetSize` computes from the box each time it runs: `box size * PCT / 100 + ADD` per side; 0 leaves the argument alone, which also covers the time before the box is first sized.
  - Hooked only when the box patch was applied. Tested on Steam on 2026-11-12 at 1920 x 1080, 2560 x 1380 and 4K, on every setup step that shows the globe.
  - The globe's area is a rounded rectangle with its own starfield, centred in the step's black panel; Great_Plains' flat picture fills it entirely, so it is the check for overflow. A globe taller than a panel is clipped at the panel's frame, not drawn over it. Sizing and measurements are in [KI#1082](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082).
- Simple Game option page (2026-12-02, `SAS_EXE_P_SIMPLE_GAME_OPT_PAGE_ON`), our own: the Simple Game opens a map's options on the first option screen again, instead of the one reached in the previous Simple Game; see [below](#simple-game-option-page-ki106) and [KI#106](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-106). Tested on GOG and Steam.
- Diplomacy screen size (2026-12-03, `SAS_EXE_P_DYNAM_DIPLO_*`), after RI's `DiploScreenRescale`; see [below](#diplomacy-screen-size-ki10823) and [KI#1082.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.3). Tested on GOG.

### Diplomacy screen size (KI#1082.3)

- The EXE builds the screen from ten panels, each at `x = (window width - 1024) / 2 + offset` and the same for `y` with 768, with fixed widths and heights. They sit in three functions: one for the four side panels, and the middle column's single-player and multiplayer variants.
- RI multiplies all six numbers of a panel by one factor per axis, so the screen is zoomed and keeps BtS's proportions.
- Ours writes only four of them: the two canvas numbers, -1024 and -768, the width and the height. With the offset left at `k`, a canvas of `W - 2 * (x - k)` puts the panel at `x` of a canvas `W` wide, so any panel can go anywhere.
  - Some offsets are single bytes that end at 127, which limits RI's factor and does not matter here.
  - The portrait's place in its panel is such a byte, so a jump over its three pushes lets the DLL give any number, as the wider middle column needs.
- The sites were found by RI's byte patterns in both EXEs. Steam's are GOG's plus one constant per function, and each is compared with BtS's numbers before anything is written.
- It runs when the resolution becomes known or changes, and after a live define override of the switch or the era looks, so the next diplomacy screen opens with them; the sizes are read then too, but set before Civ4 starts.
- The panels' look comes from theme styles that the EXE asks for by name each time the screen opens, such as `SF_CtrlTheme_Civ4_Control_Panel_Dip_Top_Style`. The names are writable data, so writing `SAS` over `Dip` gives the panels styles of our own from [Civ4Theme_Custom.thm](/Resource/Civ4Theme_Custom.thm), and writing `Dip` back restores BtS's, while playing.
  - Any panel whose style the EXE names can be restyled this way, as long as the new name has the same length. The theme file itself is read at startup only.
  - The background per era works this way too: the EXE's call that makes the trade lists' panels, the screen's first, goes through the DLL, which reads the leader's player at `ESI+F8h` and writes their era's style names before the panels are made.
  - The theme takes `.tga` pictures, from the mod's own folder too (`../Assets/Art/...`); a `.dds` there showed nothing, nor did a 24-bit `.tga`, so it must have an alpha channel.
- The header's buttons: the EXE asks the DLL's `getTradeScreenTitleIcon` for one title button and adds it. A jump after that block sends it back to ask again, once per further button. Another jump, after the text, sends it back once more for the attitude's smiley and its own text.
- The header's text: the EXE makes a label of plain text, the same control as `CyGInterfaceScreen.setLabel` uses. That function then gives the label a formatted text object made from a string with tags, so the patch makes the same calls on the header's label, which brings `<font>`, `<color>`, `<img>` and font symbols. `<br>` had no effect, as the label draws one row.
  - This may serve for other plain texts of the EXE.

### Found while driving the game with SASPilot

Findings about the EXE behind [SASPilot](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md)'s menu commands.

- `QuickLoad` on GOG, at `0x004ABBB0`, builds the path from the save folder, the `QUICKSAVE` define and the extension, checks that the file exists and calls the loader at `0x004ABE10`.
- A Direct IP guest's room is a class of its own, `0x00AED674`, apart from the other staging rooms.

### Scenario setup steps opened with /FXSLOAD (KI#1082.2)

The full record of [KI#1082.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.2), kept here as it describes the EXE's internals. Addresses are Steam's.

- The user noticed it on 2026-11-16 in two screenshots, `Civ4ScreenShot0036.JPG` (Civilization, small) and `Civ4ScreenShot0037.JPG` (Your Details, tall but narrow), while the SASSaveTransplanter was clicking through a scenario's setup steps; it starts Civ4 with `/FXSLOAD="<file>.CivBeyondSwordWBSave"`. Screenshots are in the KI's Drive folder.
- Reproduced the same day by loading `transplant.CivBeyondSwordWBSave` from the 4986 transplant with `/FXSLOAD` in a 1920 x 1080 window, once with `SAS_EXE_P_DYNAM_MAIN_MENU_ON` at 1 and once at 0. The patch-off column is a control run, which is why Your Details is small there too; with the patch on, only Civilization was ever small.

  | Step | Patch off | Patch on |
  | --- | --- | --- |
  | Civilization | 840 x 560 | 840 x 560, pixel for pixel the same |
  | Your Details | 468 x 560 | 904 x 984 |
  | Game Snapshot | not measured | the full patched box, with the enlarged globe |

- How the screens size their box: the 32 setup-screen classes hold the size function, `0x0059B7B0`, at the same virtual slot, `+0x2C4`, and each builder calls it before centring its box on the screen's resolution, read from the object at `[0x00C2A334]` (`+0x118`, `+0x11C`).
- Your Details being narrow is BtS's own shape, not part of this issue: its builder, `0x005B97D0`, calls the function on itself, keeps the height and multiplies the width by 0.56, a double at `0x00AD1160`. So 0.56 x 850 in stock BtS and 0.56 x 1632 with the patch, about the 468 and 904 seen once the frame is counted.
- A first static reading went wrong. The Civilization step's builder, `0x005B2BC0`, the only code using `TXT_KEY_MAIN_MENU_SELECT_A_CIV`, calls the slot at `0x005B2D8F`; as its result did not change with the patch, the reading concluded that the call reached another object, and so that RI had the same gap. Both conclusions were wrong.
- Two launches narrowed it down: the same Africa scenario opened from the menus (Play a Scenario, then OK) showed a full-size Civilization step, and opened with `/FXSLOAD` a small one. So the launch route mattered, not the scenario.
- A temporary probe in a Debug-opt build then logged each call of `sasSetupScreenGetSize` with its return address and the process's windows.
  - The Civilization step called it, returning to `0x005B2D95`, while the game window, class `GFC_StdWindowClass`, was already 1920 x 1080 but not yet visible; the function accepted only visible windows, found none and kept the stock size.
  - By Your Details the window showed and 1632 x 994 came back.
  - So the slip was ours, not RI's: RI writes fixed sizes into the function's immediates, which never depend on the window, while our port measures the window each time a setup screen opens. That measuring is what made the box tunable and resolution-independent (KI#1082), and this was a side effect of it found later. A scenario opened from the main menu builds its steps after the window shows.
    - The same pattern as [KI#284.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-284.2): making map generation tunable assumed `self.gc`, which ordinary generators set but inherited map scripts replacing `__init__` did not. Each tunability change relied on state that the usual path has and an alternate path lacks, here a visible window under `/FXSLOAD`.
- Fix: the game window also counts by its class while hidden, which needs no EXE address and so should hold for GOG too. Tested the same day with a Debug-opt build: the `/FXSLOAD` transplant's Civilization step fills the 1632 x 994 box, Your Details and Game Snapshot are unchanged, a menu-launched scenario still grows, and the SASSaveTransplanter's OK-button reference still matches on each step.
- Only `/FXSLOAD` launches were affected. Play a Scenario was checked before and after the fix; Custom Scenario opens the same list and steps and was not run separately; Simple Game and Custom Game open from the visible window.
- Base AdvCiv 1.14, which has no such patch, shows all three steps at BtS's size: Civilization 840 x 560, Your Details 468 x 560.

Found by wonderingabout; traced and fixed with the help of Claude code Opus 5.5.

### Simple Game option page (KI#106)

Our first EXE patch found and written by AdvCiv-SAS rather than ported, on 2026-12-02; what players saw is in [KI#106](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-106). It was also the first one read on the GOG EXE (V1), in its own Ghidra project, which needs no decrypting, and the first tested in game on both builds.

#### Before the patch

- SAS 5450 (2026-02-11) documented the bug as KI#106 and reverted guards GPT-5.3-Codex had added to BTG_Lagoon and Boreal, which answered a stale option index with an empty name or a default: they hid the error rather than fixed it, as the screen still showed no real choice.
- SAS 5451 added the once-per-session KeyError notice, `sas_warn_simple_game_stale_option_once` in [SAS_WorldSizeUtils.py](/Assets/Python/SAS_WorldSizeUtils.py), with the Esc workaround; about 40 map scripts call it.
- Its first reading, a stale number of options, was corrected on 2026-12-02 by reproducing it through SASPilot: the stale value is the option page, which Go Back and Esc step down one at a time.

#### Where it came from

The GOG copies of the earlier games' EXEs, imported for this (`--exe vanilla`, `--exe warlords`), keep the page the same way: in each, the Go Back handler is the one function using `getCustomMapOptionDefault`, and `--refs` on the global it decrements lists exactly two writers, OK's `MOV` and Go Back's `SUB`, and no reset.

| EXE | Option page (int) | OK (+1) | Go Back (-1) |
| --- | --- | --- | --- |
| Civilization IV (vanilla) | `0x00D6FA04` | `0x00516AB1` in `0x005168F0` | `0x00516E23` in `0x00516B40` |
| Warlords | `0x00CED87C` | `0x00520144` in `0x0051FF70` | `0x005204C3` in `0x005201E0` |
| BtS, GOG | `0x00C87650` | `0x00516BA4` in `0x005169D0` | `0x00516F23` in `0x00516C40` |

So the bug is present in vanilla 1.74 and kept in Warlords 2.13 and BtS 3.19, the GOG builds examined; earlier patches of each game were not checked, so whether it dates from the 2005 release is not established (Codex's review). Base AdvCiv shows it too, as no mod reached it.

BtS's own map scripts have few options, which likely kept it rare until mods added scripts with many, such as BTG_Lagoon and Planet_Generator_068 in SAS (2026-02-11); that link is inferred, as no stock-map reproduction was tried.

#### Finding the page

Each step was one `describe_exe_sites.py` call on the GOG project:

1. `--strings getCustomMapOptionName getCustomMapOptionDefault` found the map script callbacks' names and the two functions passing them a page: the option screen's builder and its Go Back handler, which subtracts 1 from a global int.
2. `--refs` on that global listed every instruction touching it: only Go Back's `SUB` and one `MOV` in OK on an option screen write it, so nothing resets it, and it starts at 0 only in a fresh client.
3. `--refs` on the builder listed its four callers, and describing each told which keeps the page and which enters the options.
4. The same three calls with `--exe steam` found the Steam counterparts in a minute, at the same offsets.

| | GOG (V1) | Steam (V2) |
| --- | --- | --- |
| Option page (int) | `0x00C87650` | `0x00C2A648` |
| Option screen builder | `0x00516310` | `0x00516960` |
| OK on an option screen (+1, or on to the next step from the last one) | `0x005169D0` | `0x00517020` |
| Go Back on an option screen (-1, or back to the climate and size step from the first one) | `0x00516C40` | `0x00517290` |
| Go Back from Civilization (keeps the page) | `0x0051C170` | `0x0051C820` |
| OK on climate and size, entering the options | `0x0051F3E0` | `0x0051F960` |
| The patched call, at that function's +0x1E1 | `0x0051F5C1` | `0x0051FB41` |
| Current setup screen (stored after the call) | `0x00BE3290` | `0x00B85A98` |

- The InitCore holds the number of map options at `+0x98` and of hidden ones at `+0x9C`; the step entering the options skips them when their difference is 0 or less, as for Fractal.

#### The patch

- `SimpleGameOptionPageMod` in [`SelfMod.cpp`](/CvGameCoreDLL/SelfMod.cpp), applied once from `LoadPreMenuGlobals` beside the setup-screen patches, switched by `SAS_EXE_P_SIMPLE_GAME_OPT_PAGE_ON`, `SAS_EXE_P_ON` and `SAS_EXE_P_GOG_ON` / `SAS_EXE_P_STEAM_ON`.
- It compares 12 bytes, `50 E8 <rel32 to the builder> 5F A3 <screen global>`, checks that the page's address is writable data in the EXE (`sasIsExeData`, asked for by Codex's review), then rewrites only the call's rel32 to a 15-byte cave: `C7 05 <page> 00000000` and `E9 <rel32 to the builder>`.
  - Redirecting a call rather than jumping from a function's entry, as the box and globe patches do, limits the change to this one caller; the call still pushes its return address, so the builder returns to the step as before, with every register and the stack unchanged.
- Codex's design review agreed on resetting at that call only: clamping the page in the builder instead would still skip a map's first options whenever a stale page fell within its range.

#### Tests

Each test ran a Debug-opt build through SASPilot, reading the page and the patched call from outside the process after each step with `ReadProcessMemory`.

- GOG:
  - BTG_Cross's 11 OKs took the page from 0 to 11; Go Back from Civilization returned to its 12th option screen (Desert) with the page still 11, and the game started from there left it at 11.
  - After `menu`, a Simple Game on Highlands entered its options with the page at 0 and showed Mountain Pattern with its four choices; `pyerrors` stayed empty.
  - Fractal, which has no visible option, still went from climate and size straight to Civilization, the branch the patch does not touch.
  - Another session's client, still on the previous DLL, read page 10 at the same address, left by one Go Back from 11 in its reproduction, which confirmed the address independently.
- Steam, through a junction to this repository in Steam's `Mods` folder (see [On the Steam copy](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#on-the-steam-copy)):
  - The live EXE held the same 12 bytes, and the cave wrote `0x00C2A648`.
  - BTG_Cross started from its 12th option screen left the page at 11; after `menu`, Highlands entered at 0, its three OKs took it to 1 and 2 and on to Civilization, and the game started on Highlands at turn 0.
  - Within one Simple Game, BTG_Cross to its 6th option screen, six Go Backs to climate and size (5 to 0, then out), back to the map step and Highlands: it entered at 0 and went through to Game Snapshot. Go Back leaves the options only from page 0, so this path never had a stale page, with or without the patch.

#### Lessons

- Listing every writer of a value (`--refs`) settled in one run what reading the builder alone could not, that the page is never reset, and named the one caller to patch.
- Reading the patched site and the variable from outside the process made each test step a number rather than a screenshot, and caught a test client still on the old DLL.
- The bug sat in the EXE, out of Python's and the DLL's reach, so map-script guards could only hide it; an EXE patch at the transition that should reset the state fixed its cause.

Found and fixed with the help of Claude code Opus 5.5, with design and code reviews by Codex (GPT-6.2-Sol). See KI#106.

## Quick load from Python during an Advanced Start (KI#1084.2)

Not patched: the DLL works around this crash in `CvGame::doControl` by not calling the EXE's quick load during an Advanced Start, so what the EXE does wrong was not traced. [KI#1084.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1084.2) has the history and the tests.

- A quick load sent from Python during an Advanced Start, as SASPilot's, crashed in the EXE's main loop: the crash dump, read on 2026-12-03, showed a null object at `0x41BE2B`, with no DLL code on the stack. The player's own quick-load key did not crash.
- `QuickLoad` on GOG, at `0x004ABBB0`, builds the path from the save folder, the `QUICKSAVE` define and the extension, checks that the file exists and calls the loader at `0x004ABE10`; Ghidra found it for SASPilot's loads, not to trace this crash.
- Which object is null at `0x41BE2B`, and why, was not looked into. A real fix would trace it and patch the EXE, as `SelfMod.cpp` patches the diplomacy screen.

## Main-menu screens in memory

SASPilot reads which main-menu screen shows from the EXE's memory, patching nothing; the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#the-screen-shown) says what the commands do with it. This section keeps the addresses and how they were found.

- The setup screen shown is an object whose pointer one global holds, found while tracing the KI#106 builder, which stores its new screen there:

| | GOG (V1) | Steam (V2) |
| --- | --- | --- |
| Screen global | `0x00BE3290` | `0x00B85A98` |
| Simple Game option page | `0x00C87650` | `0x00C2A648` |

- Each screen class has its own vtable, the object's first 4 bytes. Walking the menu with `menugo` and reading the vtable after each step named 18 screens on GOG and 17 classes on Steam, the setup screens and the Simple Game's steps among them; [`civ4_menu_screens.json`](/LLM_Helpers/game_runs/ui_maps/civ4_menu_screens.json) holds both builds' tables, and [`desktop_windows.py`](/LLM_Helpers/desktop/desktop_windows.py)'s `read_process_memory` reads them.
  - A walk on a new build or a new screen redoes the table: [`walk_menu_screens.py`](/LLM_Helpers/README.md#walk_menu_screenspy) goes to each screen named and back, printing its vtable.
  - Shared vtables: Options and About This Build open over Advanced, whose object stays; Hot Seat and Play by Email are one class, and so are their offline Staging Rooms. On GOG the walk had first recorded Direct IP Connection as Hot Seat and Hot Seat as Play by Email, as the UI map, made on Steam, lacked that fifth Multiplayer entry (corrected on 2026-12-02, found by `SASPilotMenuAudit.py`). Python screens such as the Sevopedia keep the main menu's object (see the update below). A shared vtable alone does not tell which of its screens shows, so SASPilot reports such a read as `readShared`.
  - Not in the table: Credits, the BUG menu, the Replay screen and the three scenario steps, as the walk did not record them; `menugo` infers those from the UI map's links, as before.
    - Update (2026-12-02): a second walk on GOG added Credits (`0x00AEC0E4`) and the scenario Civilization step (`0x00AEBBB4`); Steam's were not walked.
    - The Hall of Fame, the Replay screen and the Sevopedia keep the main menu's object, so SASPilot's `ping` names the Python screens open at the menu and the table's `pythonScreens` lists which EXE screen each opens over; they left the main menu's vtable list.
    - The BUG menu and Options are tab-control popups, which the game's `isActive` does not see, and the UI map's point for the BUG menu opened nothing from Options, so the BUG menu stays inferred.
    - The scenario Details and Snapshot steps depend on the scenario: on Battle, the list's first, the Civilization step's OK started the game.
    - Update (2026-12-02, later): a walk that read the screen after each click by hand found the scenario steps on GOG. Play a Scenario and Custom Scenario are separate classes at every step, and so are a file that fixes its civilizations and Battle, which fixes none; values below are for a fixed file, then Battle.
      - Play a Scenario: its list `0x00AEB534`, BTS Content's class; Civilization `0x00AEBAA4` / `0x00AEB7F4`; Your Details `0x00AEB964` / `0x00AEB7A4`; Game Snapshot `0x00AEB9B4` / `0x00AEB754`.
      - Custom Scenario: its list `0x00AEB5FC`; Civilization `0x00AEBB2C` / `0x00AEBBB4`; then the scenario's Custom Game `0x00AEBDD4`, while Battle's OK starts the game.
      - The earlier walk had gone by Custom Scenario, as `menugo` takes controls in sorted order, so its `scenario_list` and Battle's Civilization were that route's. Steam's `scenario_list` was taken the same way, and sits at the same 0xC8 above its BTS Content as GOG's Custom Scenario list, so the table now names it `custom_scenario_list`; by the same inference Steam's BTS Content value also names `scenario_list`, as on GOG. Neither was walked on Steam, as the mod now lives on the GOG copy (Codex's review).
    - Update (2026-12-02, later): the multiplayer menus' further screens on GOG, walked while closing the gaps `SASPilotMenuAudit.py` listed. Direct IP's host room `0x00AEDC0C`, its guest's `0x00AED674`.
      - New Scenario lists: Hot Seat and Play by E-Mail `0x00AEDDB4`, LAN `0x00AEF22C`, Direct IP `0x00AEC9A4`. Their rooms for a scenario fixing no civilization: `0x00AEDEAC`, `0x00AEF28C`, `0x00AECA84`. Civilization steps for one fixing them: `0x00AEC1E4`, `0x00AEF1AC`, `0x00AEC714`, then on Hot Seat the room `0x00AEE0BC`.
      - Load Game dialogs: LAN `0x00AEFA0C`, Direct IP `0x00AEDD14`, Hot Seat and Play by E-Mail `0x00AEDE14`; LAN's saved-game room `0x00AEF394`.
  - An option screen's OK builds a new object of the same class for the next option, so a step is told by the object changing, not the vtable.
- Pressing OK or Go Back without a click was looked at, not tried:
  - Each setup screen's vtable slot 14 (`+0x38`) is its Go Back handler.
  - OK is either a later slot of the screen's own class, such as the climate and size step's `0x0051F3E0` at `+0x50` on GOG, or dispatched by the generic event handler on a control id, which compares `AX` with `[0x00C915EC]` and calls `0x005169D0` at `0x005B87FF` on GOG.
  - Calling a handler from the DLL would skip the work the EXE's dispatcher does around it, such as sounds and focus, with effects that were not traced, so `menugo` keeps posting clicks, which move neither the pointer nor the focus.
  - Update (2026-12-02, later): Esc and Enter posted to the window reach those handlers through the EXE's own input, as Go Back and OK on 54 controls, so `menugo` presses them on the 35 whose screens have no text box or chat, where the keyboard may be elsewhere, needing no point measured at one window size; see the SASPilot Guide's [What the menu covers](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#what-the-menu-covers).
- Posted keys were tried instead: Down, Tab then Down, and Tab twice then Down left Game Snapshot's handicap and speed unchanged, so the keyboard gave no way to the radio groups. Choices are written through the DLL's setup data instead (`setup`), which the started game uses.

Found with the help of Claude code Opus 5.5.

## Realism Invictus patch map

Checked on 2026-11-12 against RI r5655 and our Steam EXE.

RI r5656 (2026-11-15, "Memory patches follow a more unified architecture now") moved its patches onto shared helpers, `smcLog` for its `SelfMod.log` lines and `smcWriteValue` for the writes; read on 2026-11-16, its setup-screen and globe patches behave as in r5655, so this map and our ports still hold.

The site list is `Downloads/AdvCiv-SAS_LLM/exe_analysis/ri_v2_sites.tsv`, and the Ghidra description of every site is `ri_v2_sites_described.txt` beside it.

Every Steam address below held the instruction RI's comments describe, so our EXE is the build RI's V2 patches were written for. RI's own reasons come from its comments in `GameCore/CvGameCoreDLL/SelfMod.cpp` and its SVN messages; its full history from r5000 is in `Downloads/AdvCiv-SAS_LLM/svn_history/ri/`.

In the tables, "Steam site checked" gives the address that held the expected instruction in our decrypted EXE. "Found by search" means RI's code looks for a byte pattern instead of using a fixed address; those patches find their site at runtime and were not checked here. "Not checked" means the site was not part of this check.

### UI scaling patches

These are the patches most relevant to our font upscaling: they reach screens and sizes our Python cannot change. RI added most of them between r5616 (2026-08-11, "Implemented font scaling") and r5640.

| Patch | What a player sees without it | Steam site checked |
| --- | --- | --- |
| Pre-game setup window size | Simple Game (BtS's "Play Now"), multiplayer setup and scenario screens all open in the same fixed 850x569 window, too small for larger fonts; RI's comment also names Custom Game, but ours already filled the whole window in a 2026-11-12 capture. RI r5620: "Scaled the main menu as well" | `0x0059B7B0`: `MOV [EAX],0x352` and `MOV [EAX+4],0x239` |
| World-picker globe | the rotating globe on those setup screens stays 450x320; ported in AdvCiv-SAS on 2026-11-12 | `0x004D2FE0`, the shared function RI hooks |
| Diplomacy screen rescale | the diplomacy screen is laid out on a fixed 1024x768 canvas, whatever the resolution and font (RI r5627) | found by search; ours is [above](#diplomacy-screen-size-ki10823) |
| Popup header font | every popup title is forced to `<font=4>`, so at large fonts titles become huge | `0x00C460B4`, the template text, once in the EXE |
| Popup content reserve | popups with a title but no body, such as production or tech choices, get a fixed empty 200px band under the title | `0x007C40A9`: `MOV EAX,0xC8` |
| Popup right margin | popups widened for larger fonts stick out past the right edge of the screen | `0x0057C9EB`: `SUB EAX,0x14` |
| Popup header and body wrap | the text is measured at the old narrow width, leaving a gap under it | `0x00578136`, in the popup text function |
| Tooltip maximum width | hover tooltips are capped at 260px wide, too narrow even at normal font (RI r5617) | `0x00616167`: `PUSH 0x104` |
| Table row height | the engine's own `setTableRowHeight` ignores the height it is given, so table rows stay 24px at any font size (RI r5616) | `0x004EA650` and the table lookup `0x00575660` |
| Plot help width | the unit list at the lower left is narrow; AdvCiv already patches it in our `SelfMod.cpp` (`advc.092c`) | already ours |
| Gamefont metrics, billboards and map signs | game-font icons, the name bars over cities with their icon row and size number, and map signs keep their normal size when fonts grow (RI r5640) | found by search |
| Message bullet | the bullet before on-screen messages is a gamefont character that does not scale (RI r5619) | found by search |

### Graphics and animation fixes

| Patch | What a player sees without it | Steam site checked |
| --- | --- | --- |
| Air mission animations | when ground units intercept air units, the animation shows wrong or blinking figures; four patches restore it (RI r5578: "disassembling the .exe and patching faulty code at runtime") | `0x004040DD`, `0x00403FF1`, `0x004032C4`, `0x00404094` |
| Bystander reaction | ground units react to an air-to-air battle as if attacked | none: RI gives only a V1 site |
| Camera distance | with map centering, the camera cannot zoom out far enough | `0x0042A910` |
| Building render layer and city bucket | the parts of buildings below water level are hidden instead of showing through the water | not checked |
| Pedia coastal model order | in the Sevopedia, coastal units and buildings are drawn in the wrong order against their backdrop | not checked |
| Wall outline smoothing | round cities get staircase-shaped walls | `0x004CBE04`; RI says its second wall site's Steam address was computed, not checked against a Steam EXE |
| Aqueduct same area | a city's aqueduct can be drawn to a lake, peak or hill across water | `0x0041A48A` |
| Farm growth | farm crops grow in the same patterns, and a farm cannot start small and fill its plot | `0x00492506` |
| Bridge art | the engine knows only two bridge models, so most routes share them (RI r5591) | `0x005F934D` |
| Flag art | flags use the engine's three fixed era keys; RI makes them adjustable, including for its war flag widget | `0x00601EEC`, the medieval flag key, which RI also uses to tell V1 from V2 |

### Rendering hooks

These replace functions of the graphics interface (Direct3D 9) while the game runs, rather than changing a few bytes; RI's `DISABLE_D3D9_RENDER_HOOKS` turns them off separately.

| Patch | What it adds |
| --- | --- |
| Texture sharpness | mipmap bias and anisotropic filtering settings the game's options lack: sharper textures, especially the flag next to End Turn (RI r5594) |
| Border dots | a second colour and dotted styles for civilization borders (RI r5595) |
| Frame limiter | caps the frame rate, so static screens like Dawn of Man no longer render thousands of frames per second and make some graphics cards whine (RI r5635) |

### Window and input

| Patch | What it adds |
| --- | --- |
| WASD scrolling | the map scrolls with W, A, S and D like the arrow keys (RI r5596); RI's `DISABLE_WASD_WINDOW_SUBCLASS` turns it off |
| Turn log placement | the Ctrl+Tab event log keeps its size and position across restarts; Steam sites `0x00791348` and `0x0050BB43` checked |

### Can we trust RI's GOG addresses

When these patches were ported (2026-11-12) we had only the Steam EXE, so we could not check GOG (V1) addresses ourselves; since 2026-12-01 the user's GOG copy (its path is in AGENTS.md) makes that possible, though its addresses have not been checked. Three things made porting them reasonable anyway:

- RI's comments mark many sites "Ghidra-verified in both", and V1 is RI's main variant: most comments name the V1 address first.
- Every RI patch compares the bytes at its site with what it expects before writing, and skips the patch if they differ. A wrong address therefore costs a missing feature, not a crash.
- RI is open about its gaps, such as the wall site computed but not checked on Steam. Its comments can lag behind its code, though: the tooltip comment still says "V1 (GoG 3.19) address only" while the code also lists the Steam address. Trust the code and its byte checks over the comments.

So: port both variants with their byte checks, test Steam ourselves, and ask a GOG player to confirm.

### Lessons from RI's history

- RI r5588 (2026-05-03) made its memory patches work on both Steam and non-Steam EXEs, and r5625 added a switch to disable them all. Keep such a switch for ours: when a patch misbehaves on one computer, players and we can tell quickly whether it is the cause.
- RI r5645 (2026-10-19) went back to gamefont text for city billboards: with the interface font, an EXE bug degraded performance badly whenever the game regained focus in fullscreen. A patch can work and still expose another engine weakness, so test fullscreen and alt-tab too.
- RI r5587 credits f1rpo and sqwishy for the plot help width addresses, which AdvCiv's `advc.092c` already patches in our `SelfMod.cpp`.

### Lessons from our own setup

What tripped us up on 2026-11-12 while preparing this guide; none of it is new to RI or other EXE modders.

- The Steam EXE's code is encrypted on disk, which RI's V2 addresses already assume; reading the file first gave us other bytes than RI's comments expected. Reading it from memory after Steam's wrapper decrypts it fixed that: check a patch site in the decrypted copy, never in the file.
- Ghidra stopped with `The data file must be inside the data dir` when an agent started it from the Claude desktop app, a packaged Windows app that redirects writes under `AppData`. Running outside the agent's sandbox did not help; moving Ghidra's settings to `C:\Tools\ghidra_user` did, through `-Dapplication.settingsdir` and `-Dapplication.cachedir` lines in `launch.properties`.
- Ghidra 12.2 needs Java 25, while an older Java 21 came first on PATH, so the helpers set `JAVA_HOME` themselves.
- `analyzeHeadless.bat` cannot take a path containing `(x86)` or `Sid Meier's`, which our repository path has, so `describe_exe_sites.py` copies its Ghidra script to a temporary folder first.
- A workaround while tracing [KI#1082.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.2) (2026-11-16): a temporary probe in our own DLL code.
  - Static reading of the EXE had not found why the Civilization step stayed small, and Claude Code Opus 5.5 could not get a debugger to work with the Steam game. With the fix and other pending tasks in focus, we tried the probe rather than dig into the debugger setup, and it was enough to find the cause. Whether a debugger would serve better was not examined.
  - The probe made `sasSetupScreenGetSize` append each call's `_ReturnAddress()` and the process's windows (`GetTopWindow`, class, visibility, client size) to a file in `%TEMP%`, built as Debug-opt.
  - One launch showed that the step did call the function, while the game window was still hidden, which led to the fix.
  - VC2003 wants `extern "C" void* _ReturnAddress(void);` and `#pragma intrinsic(_ReturnAddress)` at file scope; inside a function it fails with C2598 and C2156.
  - Mark such code clearly (`SAS_TEMP_PROBE`) and remove it before handing over.
  - Static reading can mislead with virtual calls: the probe showed that a call the first reading had ruled out did reach our function, only at a time when its answer differed.
