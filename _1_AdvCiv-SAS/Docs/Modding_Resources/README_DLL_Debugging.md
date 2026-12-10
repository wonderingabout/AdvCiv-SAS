# AdvCiv-SAS DLL Debugging Guide

How to look inside the running game DLL with a debugger: reading crash dumps, attaching to a running Civ4, and what a debugger cannot do on the Steam game. It is written mainly for local agents (Codex, Claude Code), which can run every command here; the Visual Studio steps also suit a person at the screen. External agents such as ChatGPT-5.6-Sol get only the outputs passed on to them.

Building the Debug-opt DLL and its PDB is covered by the [DLL Compilation Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Compilation.md); this guide starts once that DLL is installed.

"Debug" means several other things in SAS, none of them covered here: in-game debug mode (Ctrl+Z with the Chipotle cheat), the `Debug-opt` build configuration itself, and the Sevopedia Python dumps in `Docs/Sevopedia/Debug`.

## Menu

- [What works on the Steam and GOG games](#what-works-on-the-steam-and-gog-games)
- [Tools](#tools)
  - [WinDbg and CDB](#windbg-and-cdb)
  - [Visual Studio Community](#visual-studio-community)
- [Retained Debug-opt crash symbols](#retained-debug-opt-crash-symbols)
- [Crash dumps](#crash-dumps)
  - [Inspecting a dump from the command line](#inspecting-a-dump-from-the-command-line)
  - [An example session](#an-example-session)
  - [Taking a full dump](#taking-a-full-dump)
  - [A hang at exit](#a-hang-at-exit)
- [Attaching to a running game](#attaching-to-a-running-game)
  - [Start the game first, then attach](#start-the-game-first-then-attach)
  - [A stack snapshot with CDB](#a-stack-snapshot-with-cdb)
  - [Attaching Visual Studio from a script](#attaching-visual-studio-from-a-script)
- [Why breakpoints end the game](#why-breakpoints-end-the-game)
  - [The tests of 2026-11-18](#the-tests-of-2026-11-18)
  - [The tests of 2026-12-02 on the GOG EXE](#the-tests-of-2026-12-02-on-the-gog-exe)
  - [Checking for hidden threads](#checking-for-hidden-threads)
- [Running SAS on the GOG copy](#running-sas-on-the-gog-copy)
- [What to use instead](#what-to-use-instead)
- [History of the attempts](#history-of-the-attempts)

## What works on the Steam and GOG games

The Steam column was tested on 2026-11-18 with the Steam `Civ4BeyondSword.exe`, a Debug-opt DLL and its PDB, Visual Studio Community 2026 (18.11.1) and WinDbg's `cdbX86.exe`; see [the tests](#the-tests-of-2026-11-18). The GOG column was tested on 2026-12-02 with the user's GOG copy, the same DLL build, CDB and Visual Studio; see [the GOG tests](#the-tests-of-2026-12-02-on-the-gog-exe).

| Task | Steam | GOG | Notes |
| --- | --- | --- | --- |
| Read a crash dump with source lines | Yes | Yes | The main tool; see [Crash dumps](#crash-dumps). |
| Attach a debugger to a running game | Yes | Yes | Visual Studio or CDB, after the game has started. |
| Pause the game and read thread stacks | Yes | Yes | A CDB snapshot, which attaches, reads and detaches with `qd`, leaves the game running. Interrupting a game a debugger already runs was unreliable on 2026-12-02 for CDB and Visual Studio alike; on Steam the game also exited on resume in two of three Visual Studio tries. |
| Starting the game under the debugger | No | Yes | Steam stops a launch from Visual Studio; on GOG both Visual Studio (`debug_dll.py vs launch`) and CDB (`cdbX86.exe -g -G "<EXE>" "mod=\AdvCiv-SAS"`) started it with SAS. |
| Breakpoints on the main thread, which runs the game | No | Yes | On Steam the game exits when one is hit, without stopping; hardware breakpoints too. On GOG it stops, in CDB and in Visual Studio, and the game runs on after detaching. |
| Stepping through source lines, reading locals | No | Yes | On GOG, `debug_dll.py step` (CDB) and `debug_dll.py vs break` (Visual Studio, with the source file open) step `CvGame::update` line by line. |
| Breakpoints on other threads | Yes | Not tried | Software and hardware; but the DLL's game code runs on the main thread, so they rarely help. |
| Catching a crash in the debugger | No | Yes | On Steam the crashes tested, on the main thread, gave no debugger stop; run unattached to get Civ4's dump prompt. On GOG an access violation in `CvGame::update` stopped CDB at its source line. |

On Steam, breakpoints and crash catching fail for one reason: Civ4's main thread, which runs the game loop, `CvGame::update`, turns and Python, is hidden from debuggers. On the GOG EXE no thread is hidden. See [Why breakpoints end the game](#why-breakpoints-end-the-game).

So to stop at a line of the DLL, run SAS on the GOG copy; see [Running SAS on the GOG copy](#running-sas-on-the-gog-copy).

## Tools

[`debug_dll.py`](/LLM_Helpers/README.md#debug_dllpy) runs the recipes of this guide in one command each: `list` the Civ4 processes, check a process's `threads` for the hidden flag, take a stack `snapshot` or a full `dump` of a running game, `analyze` a crash dump, or `breaktest` whether a breakpoint stops a game or ends it. Where breakpoints work, `step` stops at a function and steps it, `vs` does the same through Visual Studio or starts the game under it, and `health` checks a game afterward for anything a debugger left behind. The PowerShell blocks below show what it does underneath.

For everything tested so far, only WinDbg is needed: every recipe here, and every command of `debug_dll.py`, runs on its console debugger, CDB. Visual Studio Community is optional, for a person who prefers its window.

- That still held when rechecked on the GOG EXE on 2026-12-02, where breakpoints work: CDB stopped at, stepped through and caught a crash in `CvGame::update`, and started the game itself (tests 23 to 26 and 33).
  - Visual Studio did the same things, with the source file open at each line, which suits a person.
  - So CDB covers the workflows tested there, and Visual Studio adds an interactive source view; these tests do not show that this is all it adds.
  - Neither could reliably interrupt a game it already ran that day (tests 32 and 34), so Visual Studio is no way around that either.

Agents use CDB: its answers are text, which they read directly, and one command does what Visual Studio needs an automation script or clicks for. Visual Studio was used on 2026-10-20 and in the 2026-11-18 tests, both times driven by script; it suits a person at the screen. WinDbg's window likewise suits a person reading a dump.

Both tools are free. Neither replaces the build toolchain: the DLL is still compiled with VC2003 through VC2010 Express, as in the [DLL Compilation Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Compilation.md). The debuggers only read the finished DLL and its PDB.

### WinDbg and CDB

WinDbg is installed from the Microsoft Store (here `Microsoft.WinDbg`, version 1.2611). It is Microsoft's debugger with windows to click through; CDB ("Console Debugger") is the same debugger without the windows, installed alongside it.

- CDB takes its commands as text and prints its answers as text, so an agent can run it from a shell, pass the commands in one go (`-c "~* kb; qd"`) and read the result, where WinDbg would need clicks and screenshots.
- On a running game, end with `qd` (quit and detach): `q`, or closing CDB, also ends Civ4. `q` is for dump files, where nothing is running. Attaching with `-pd` as well detaches rather than ends the game if CDB exits some other way.
- Whatever one does, the other can: the commands in this guide, such as `kb` or `.ecxr`, also work typed into WinDbg's command box.
- WinDbg's window suits a person reading a dump: started as `WinDbgX.exe -z <dump> -y <symbol folder> -c ".ecxr; kb 6"`, it opened the crashing source file at its line, with the locals and stack beside it ([test 18](#the-tests-of-2026-11-18)).

<img src="/_1_AdvCiv-SAS/Images/tools/1.284_windbg_dump_crashing_line.PNG" alt="1.284_windbg_dump_crashing_line.PNG" width="250">

WinDbg on KI#1088's dump, 2026-11-18: `FFreeListTrashArray.cpp` with line 198, `SAFE_DELETE(m_pArray[i].pData)`, marked as the crashing line, the `this` local below and the stack on the right.

- Use its 32-bit build, `cdbX86.exe`, since Civ4 is a 32-bit program:

```powershell
$cdbExe = "$env:LOCALAPPDATA\Microsoft\WindowsApps\cdbX86.exe"
```

WinDbg 1.2610 and later also include an MCP server (Model Context Protocol, the standard way for AI apps to use outside tools), so an AI client can run commands in a WinDbg session; the installed version has it as `DbgX.Mcp.Proxy.exe`. It was not set up here, as of 2026-11-18:

- Microsoft's [announcement](https://devblogs.microsoft.com/performance-diagnostics/introducing-windbg-mcp-debug-with-natural-language-grounded-in-evidence) (2026-10-06) supports VS Code and GitHub Copilot CLI. It names Claude Code as unsupported, working at best with its cross-prompt injection protection turned off, a check meant to stop debugger output from misleading the AI.
- CDB already gives agents the same commands as text, with no setup and no protection to turn off.

Only one debugger can attach to a process at a time, so close WinDbg's own session on the game before CDB attaches, or the reverse.

### Visual Studio Community

Visual Studio Community is free for individual developers; Professional and Enterprise are the paid editions. It was installed on 2026-10-20 from Microsoft's `VisualStudioSetup.exe`, to `C:\Program Files\Microsoft Visual Studio\18\Community`.

- In the installer, tick the **Desktop development with C++** workload and keep its default details. Without it the install is the bare ~1 GB editor with no native C++ debugger; with it, about 12 GB.
  - The user did not know this tick was needed; a ChatGPT-5.6-Sol chat ("Visual Studio Setup Guide", 2026-10-20) pointed it out before the install.
  - Not needed: Visual Studio 2003, an old Windows SDK, "Game development with C++", or extra components such as MFC, ATL, Clang, CMake, ARM or older MSVC toolsets.
  - A missing workload can be added later with **Modify** in the Visual Studio Installer, without reinstalling.
  - No restart is needed unless the installer says "Restart required".
- On its first launch, Visual Studio asks a person to sign in (or skip) and to pick a theme; this is the user's part. The rest, attaching and settings, an agent can do through the automation object below.
  - This follows the ChatGPT-5.6-Sol advice of 2026-10-20; the first launch was not recorded in detail and was not redone on 2026-11-18, when Visual Studio opened with no prompt.
- What is installed can be read without opening the installer; on 2026-11-18 this listed the workloads `Microsoft.VisualStudio.Workload.NativeDesktop` and `Microsoft.VisualStudio.Workload.CoreEditor`, 27 components among them `Microsoft.VisualStudio.Component.VC.Tools.x86.x64`:

```powershell
$vsInstall = & 'C:\Program Files (x86)\Microsoft Visual Studio\Installer\vswhere.exe' -products '*' -include packages -format json -utf8 | ConvertFrom-Json
$vsInstall[0].packages | Where-Object { $_.type -eq 'Workload' } | Select-Object -ExpandProperty id
```

- Do not let Visual Studio convert or build `AdvCiv.sln`; open no project at all, and only attach.
- In **Exception Settings** (Ctrl+Alt+E), Win32 `0xC0000005` (access violation) was already ticked by default. Given the hidden main thread, it did not catch the game's crashes anyway.

## Retained Debug-opt crash symbols

A clean Debug-opt build writes both `CvGameCoreDLL.dll` and its exact matching `CvGameCoreDLL.pdb` under `CvGameCoreDLL/Project/temp_files/Debug-opt`. The linked DLL records that build-time PDB path.

Installing only the DLL in `Assets` while retaining the successful build folder therefore lets automatic WinDbg dump analysis resolve private symbols, source files and line numbers without copying the PDB into `Assets` or manually extending the debugger's symbol path.

- This was confirmed empirically during KI#475.2: after `temp_files/Debug-opt` was removed, a later matching Debug-opt crash report lost the useful source frames despite copying a PDB beside the installed Assets DLL; retaining the freshly rebuilt target restored them.
- Visual Studio finds it the same way: on 2026-11-18, attached with no symbol path set, it bound a breakpoint to `CvGame::update(void)` at its source line straight away.
  - On 2026-10-20 Codex had instead copied a PDB beside the Assets DLL for Visual Studio, because the PDB left in `temp_files` came from another build than the installed DLL; the rule below avoids that mismatch.

Keep the successful `temp_files/Debug-opt` folder while its installed DLL may need crash analysis. The folder is locally Git-ignored because retaining its exact PDB is now the normal Debug-opt workflow.

This is not permission to reuse its `.obj`, `.pch`, dependency or linker files for another accepted Debug-opt build: delete the whole `temp_files/Debug-opt` target before every subsequent Debug-opt compile or retry, then create a fresh DLL/PDB pair. Since 2026-11-11, `build_with_report.ps1` refuses a `BUILD` while `temp_files/<target>` holds any file, so use `REBUILD`, which cleans first.

To preserve symbols beyond the next Debug-opt build, archive the exact DLL/PDB pair outside the repository, with its build report and source commit, and explicitly add that archive directory to the debugger's symbol path when analyzing its matching dump. Its line numbers match the source of that commit, not a branch that has moved on since.

A Release DLL has no such PDB: the Makefile compiles Release without `/Z7` and links it without `/DEBUG`.

A crash in a Release build therefore gives module-relative addresses only, such as `CvGameCoreDLL+0x8ae475` for our DLL and `Civ4BeyondSword+0x5eed5` for the EXE, with no function names; a Debug-opt PDB built later cannot decode it, since it describes a different binary. Reproduce the crash with a Debug-opt build instead.

In CDB, `lmvm CvGameCoreDLL` shows whether the DLL's private symbols loaded and from which PDB path; symbols load on first use, so run it after a `kb`, as before that it shows only `(deferred)` ([test 15](#the-tests-of-2026-11-18)). After fixing the symbol path, `.reload /f CvGameCoreDLL.dll` loads them again.

To check that the installed DLL is the one the PDB belongs to, compare it with the DLL beside the PDB:

```powershell
(Get-FileHash Assets\CvGameCoreDLL.dll).Hash -eq (Get-FileHash CvGameCoreDLL\Project\temp_files\Debug-opt\CvGameCoreDLL.dll).Hash
```

## Crash dumps

With `generatecrashdumps = 1` in `CivilizationIV.ini`, a crash in a game running without a debugger shows Civ4's "Program Execution Problem" prompt, which writes `%LOCALAPPDATA%\Temp\Civ4BeyondSword.exe.dmp`. Since a debugger did not catch the crashes tested, the dump is the reliable way to see where the DLL failed.

Run the game unattached while waiting for a crash: on 2026-10-20, with CDB or Visual Studio attached, the game vanished without the prompt, so no dump was written.

- That holds for the Steam game. On the GOG copy an attached CDB stopped at a crash in the DLL, and after it detached the prompt still came up ([test 25](#the-tests-of-2026-12-02-on-the-gog-exe)).

### Inspecting a dump from the command line

The x86 console debugger can inspect Civ4's full-memory dump directly. This PowerShell command was tested from the repository root during the KI#475.2/KI#475.3 investigation; the matching Debug-opt folder resolved the DLL functions and source lines correctly:

```powershell
$cdbExe = "$env:LOCALAPPDATA\Microsoft\WindowsApps\cdbX86.exe"
$dumpFile = "$env:LOCALAPPDATA\Temp\Civ4BeyondSword.exe.dmp"
$symbolDir = (Resolve-Path 'CvGameCoreDLL\Project\temp_files\Debug-opt').Path
& $cdbExe -z $dumpFile -y "$symbolDir;srv*" -c '.ecxr; kb; q'
```

The useful debugger commands are compact:

- `.ecxr` switches to the crashing exception context.
- `kb` prints the symbolic call stack with arguments.
- `.frame N; dv /t` selects a stack frame and shows its typed locals. Debug-opt is optimized, so treat surprising local values as leads rather than authoritative state.
- `dt TypeName address` inspects a typed object, `dd address` displays raw memory and `u FunctionName` disassembles a function when the ordinary stack is insufficient.
- `dds address` lists memory as pointers named by their symbols, and `? expression` evaluates one, such as `? poi(address+14)`; Codex followed a bad pointer this way in KI#475.2's dump on 2026-08-26.
- `dx` reads a variable by name through the symbols, such as `dx CvGameCoreDLL!gGlobals.m_game->m_iElapsedGameTurns` ([test 17](#the-tests-of-2026-11-18)).
- `.reload /f CvGameCoreDLL.dll` forces symbol reloading after correcting the symbol path.
- `!analyze -v` gives WinDbg's own summary of the crash. On 2026-10-20 WinDbg's analysis of a dump also flagged an operation on an already-freed heap block, a lead whose link to that crash was not established.

### An example session

On 2026-11-18 Claude Code Opus 5.5 read KI#1088's saved dump, kept with its own DLL and PDB in `crash_dumps/20261113_small_t148_reload_plotgroups/`. From Windows PowerShell 5.1, with the dump folder as the symbol path:

```powershell
$cdbExe = "$env:LOCALAPPDATA\Microsoft\WindowsApps\cdbX86.exe"
$dumpFolder = 'C:\Users\PC\Downloads\AdvCiv-SAS_LLM\crash_dumps\20261113_small_t148_reload_plotgroups'
& $cdbExe -z "$dumpFolder\Civ4BeyondSword.exe.dmp" -y "$dumpFolder;srv*" -logo dump_analysis.txt -c 'lmvm CvGameCoreDLL; .ecxr; kb 6; !analyze -v; q'
```

It took 3 seconds. `-logo` saved the whole session, 277 lines, kept verbatim as [`cdb_crash_dump_analysis_example.txt`](/_1_AdvCiv-SAS/Docs/examples/debugging/cdb_crash_dump_analysis_example.txt). The part after `.ecxr` reads, verbatim:

```text
CvGameCoreDLL!FFreeListTrashArray<CvPlotGroup,CvPlotGroup>::removeAll+0x45:
0692e475 8b11            mov     edx,dword ptr [ecx]  ds:002b:ffffffff=????????
ChildEBP RetAddr      Args to Child              
0019fce8 0692fdd0     00000000 0d26c408 064374ac CvGameCoreDLL!FFreeListTrashArray<CvPlotGroup,CvPlotGroup>::removeAll+0x45
0019fcf4 064374ac     060a9cc6 0d26c408 00b85a88 CvGameCoreDLL!FFreeListTrashArray<CvPlotGroup,CvPlotGroup>::uninit+0x10
0019fd08 0645d0ea     0000001d 00b85a88 00000000 CvGameCoreDLL!CvPlayer::uninit+0x12c
0019fde0 77a6b467     776a0a48 77604d50 060cfb42 CvGameCoreDLL!CvPlayer::reset+0xa
```

How to read it:

- The first line names the crashing function, and the second the instruction: a read through `ecx`, which held `ffffffff`, so the code followed an invalid pointer.
- The stack below runs from the crash outward: `removeAll`, called by the plot-group list's `uninit`, called by `CvPlayer::uninit` while `CvPlayer::reset` cleared the player, here during a reload.
- `!analyze -v` then adds a summary, from which these lines are verbatim:

```text
EXCEPTION_CODE_STR:  c0000005
FAULTING_SOURCE_LINE_NUMBER:  198
SYMBOL_NAME:  CvGameCoreDLL!FFreeListTrashArray<CvPlotGroup,CvPlotGroup>::removeAll+45
FAILURE_BUCKET_ID:  INVALID_POINTER_READ_c0000005_CvGameCoreDLL.dll!FFreeListTrashArray_CvPlotGroup,CvPlotGroup_::removeAll
```

- `c0000005` is an access violation; line 198 of `FFreeListTrashArray.cpp` is `SAFE_DELETE(m_pArray[i].pData);`, the line WinDbg's window highlights in the screenshot above.
- `lmvm`, run first, printed `CvGameCoreDLL   (deferred)`, as its symbols had not loaded yet; see [Retained Debug-opt crash symbols](#retained-debug-opt-crash-symbols).

### Taking a full dump

At Civ4's "Program Execution Problem" prompt, always choose **Full Dump** (the user's rule, 2026-11-13). A normal dump holds the stack and registers but not the heap, so the objects a crash points at cannot be read.

- Normal is never the better choice for us; it only saves disk space, which is cheap next to a crash that may not come back.
  - On 2026-11-18 two dumps of the same moment of a turn-0 Standard game, taken with CDB, showed the difference ([test 17](#the-tests-of-2026-11-18)): the normal one (`.dump /m`, 0.2 MB) could not even read the DLL's global `gGlobals`, while the full one (`.dump /ma`, 1.27 GB, written in about 3 s) gave the game object and its fields, such as `m_iElapsedGameTurns`.
- On 2026-11-13 an agent chose Normal Dump for a crash in `FFreeListTrashArray<CvPlotGroup>::removeAll` ([KI#1088](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1088)): the 22 MB dump gave the stack and the bad pointer, but not the plot-group list or the player it belonged to.
- The prompt's buttons in its 524 x 455 window: Normal Dump at about (90, 416), Full Dump at (258, 416), No Dump at (430, 416). `desktop_windows.py screenshot --pid` captures the prompt itself while it is up, and `click --pid` aims inside it.
- A full dump of a Small game took about a dozen seconds and 1.38 GB, written to `%LOCALAPPDATA%\Temp\Civ4BeyondSword.exe.dmp`; the process stays alive a little after. Check the file size once or twice rather than waiting in a long loop: a loop that started PowerShell on each pass and piped through `tail` showed nothing for minutes on 2026-11-13.
- [`desktop_windows.py dump --pid <pid>`](/LLM_Helpers/README.md#desktop_windowspy) does both steps: it presses Full Dump by its label, with no coordinates or focus, and returns once the file differs from before the press and its writer has let go of it (it opens without shared writing).
  - Added after KI#1088's dump took three tries; it was not tried on a real crash prompt.
  - Every Civ4 writes the same file name, so it checks the process ID the dump records (its MiscInfo stream; read correctly from both KI#1088 dumps) and copies it to `Civ4BeyondSword_<pid>_<time>.dmp` while still holding the original, so another client's crash cannot replace it in between ([KI#1089](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1089)).
- Keep each valuable dump with its matching DLL and PDB in `Downloads/AdvCiv-SAS_LLM/crash_dumps/<date>_<what>/`, outside the repository, and write that path in its KI so a grep finds it.
  - Keep a dump only while it can still answer something: a full dump runs to about a gigabyte. Once read, save the debugger's text output beside it, the stacks and modules, and send the dump to the Recycle Bin when that output holds the answer, as for a hang in Steam's code that no change of ours would revisit ([KI#1102](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1102), 2026-11-20).
  - Keep it while the KI is open on our code and its heap may still be needed, such as an object a crash points at.

Where dumps go, and what needs cleaning:

- Civ4's prompt always writes `%LOCALAPPDATA%\Temp\Civ4BeyondSword.exe.dmp`, replacing the last one.
- `desktop_windows.py dump` copies it beside the original as `Civ4BeyondSword_<pid>_<time>.dmp`, which stays in `Temp` until deleted or removed by Windows' own cleanup of temporary files.
- `crash_dumps/` under `Downloads/AdvCiv-SAS_LLM/` holds the dumps kept on purpose, each with its DLL and PDB: 3.1 GB on 2026-11-18. Delete a folder there once its KI is closed and its dump no longer needed, through the Recycle Bin.
- A CDB `.dump` writes where it is told: put test dumps in a scratch folder and delete them afterward, as a full dump of a game runs to gigabytes.

`Civ4BeyondSword.exe.dmp` is replaced by a later crash, so preserve a valuable dump before reproducing another one. The dump, installed DLL and PDB must all belong to the same build; source-line information from a different build is not reliable.

### A hang at exit

A Civ4 that has closed its window but stays in Task Manager with almost no memory, such as 0.1 MB, has quit and hung on the way out; Steam then still sees the game running, and its shortcut starts nothing ([KI#1102](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1102)). No crash prompt appears, so the dump comes from Task Manager.

- Right click the process and choose "Create dump file" (French: "Créer un fichier de vidage"). It writes a full dump to `%LOCALAPPDATA%\Temp\Civ4BeyondSword.DMP`, 837 MB on 2026-11-20; copy it to `crash_dumps/` before Windows' cleanup of temporary files.
- CDB first shows the 64-bit side of the 32-bit game, only `wow64cpu` and `wow64` frames. `.effmach x86` switches to the game's own stack, but `-c ".effmach x86; kv 40"` failed to parse ("Extra character error"); the same commands from a command file worked:

```powershell
$cdbExe = "$env:LOCALAPPDATA\Microsoft\WindowsApps\cdbX86.exe"
Set-Content -Path cdb_cmds.txt -Encoding ascii -Value ".effmach x86", "kv 40", "lm o", "q"
& $cdbExe -z Civ4BeyondSword.DMP -y "srv*$env:TEMP\symcache*https://msdl.microsoft.com/download/symbols" -cf cdb_cmds.txt
```

- On 2026-11-20 it gave one thread, stopped in `steamclient` during `LdrShutdownProcess` after `msvcr71!exit`: Steam's DLL waiting forever while it unloaded.
  - Microsoft's public symbols name the Windows frames; `steamclient` has none, so its frames show as offsets from its exports.
- On 2026-11-26 a third case held 263 MB, not 0.1 MB, and gave the same stack ([KI#1102](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1102)).
  - Its dump came without Task Manager: `MiniDumpWriteDump` from an ordinary process, with full memory, handle data and thread info, wrote 569 MB.
  - An agent then ends the leftover with `desktop_windows.terminate_process()`, which calls `TerminateProcess` on a handle of it; `Stop-Process` and `taskkill /F` had left it in place. See [A client that will not go away](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#a-client-that-will-not-go-away).
- Sysinternals Handle (`handle64.exe -a "Civ4BeyondSword.exe(<pid>)"`), tried the same day to find what held the leftover open, listed only the process's own handles without administrator rights; the dump answered the question.

## Attaching to a running game

Attaching is useful to see where the game is at a given moment, for example during a hang or while an assertion dialog waits; on the Steam game it cannot stop the game at a chosen line (see [Why breakpoints end the game](#why-breakpoints-end-the-game)), while on the GOG copy it can ([Running SAS on the GOG copy](#running-sas-on-the-gog-copy)).

### Start the game first, then attach

Start Civ4 the usual way (the SAS shortcut, [`start_game.py`](/LLM_Helpers/README.md#start_gamepy) or [`run_autoplay.py`](/LLM_Helpers/README.md#run_autoplaypy)), wait for the main menu or the game, then attach.

Pick the game by its process ID, since several Civ4 clients may run at once, the user's among them; the command line shows each one's mod. The recipes below take `$targetPid`:

```powershell
Get-CimInstance Win32_Process -Filter "Name='Civ4BeyondSword.exe'" | Select-Object ProcessId, CreationDate, CommandLine
$targetPid = 12345  # the one to debug
```

Starting `Civ4BeyondSword.exe mod=\AdvCiv-SAS` from inside Visual Studio does not work: on 2026-10-20 Steam stopped it before SAS loaded.

<img src="/_1_AdvCiv-SAS/Images/tools/1.283_visual_studio_launch_steam_error.PNG" alt="1.283_visual_studio_launch_steam_error.PNG" width="250">

What not to do, from 2026-10-20: Visual Studio with Civ4 started under its debugger, showing Steam's "Application load error T:0000065432". Its bottom tabs hold the Call Stack, Breakpoints, Exception Settings and Output panes used when attached.

The launch-only project Codex made for that attempt, in `Downloads/SAS_VisualStudio_Debug/`, leads to this error; attach instead. Its launch profile in the mod folder, `.vs/launch.vs.json`, was sent to the Recycle Bin on 2026-11-18 with the rest of that `.vs` folder.

In Visual Studio by hand: **Debug → Attach to Process** (Ctrl+Alt+P), pick `Civ4BeyondSword.exe`, with **Attach to: Native code**.

### A stack snapshot with CDB

This attaches, prints the main thread's stack (thread 0) and detaches with `qd`, so the game keeps running. Tested on 2026-11-18 on a turn-0 game: it took one second and the game stayed responsive.

```powershell
$cdbExe = "$env:LOCALAPPDATA\Microsoft\WindowsApps\cdbX86.exe"
& $cdbExe -pd -p $targetPid -logo "$env:TEMP\civ4_stack_$targetPid.txt" -c "~0 kb 12; qd"
```

- A 2026-11-18 session, 202 lines, is kept verbatim as [`cdb_live_stack_snapshot_example.txt`](/_1_AdvCiv-SAS/Docs/examples/debugging/cdb_live_stack_snapshot_example.txt). Most of it is CDB listing the modules it loads; the stack starts after the `0:033> ~0 kb 12; qd` line, `033` being CDB's own break-in thread.
- How far CDB can walk the main thread depends on where it is caught: five snapshots of one turn-0 game, a second or two apart, gave 2 to 11 frames, ending in "Could not fetch any stack frames" when the walk reached EXE code without unwind information. Take a few rather than trust one.
- `~* kb` prints every thread instead of the main one, and `.ecxr` does not apply here, as nothing has crashed.
- End a CDB session with `qd` (quit and detach): quitting with `q`, or stopping the CDB process, also ends Civ4, which happened on 2026-11-18. `-pd` detaches instead if CDB exits another way: with it, even `q` left the game running ([test 16](#the-tests-of-2026-11-18)).
- For a hang, one snapshot is only a first clue: take two `~* kb` snapshots a few seconds apart and compare them, as a thread stuck in the same frames is the likely culprit. This recipe was not tried on a real hang.
  - `.dump /ma <file>` before `qd` saves a full dump of the running game for later reading (121 MB in a second at the main menu, test 16), but it holds no crash, so start from the thread stacks rather than `.ecxr`.
- The main thread's frames are mostly in the EXE, which has no symbols, so expect `Civ4BeyondSword+0x...` frames; DLL frames show with names and lines when the game is in DLL code at that moment.
- On 2026-10-20 Codex used the same attach to read the text and stack of open SAS assertion dialogs, without the user copying them.

### Attaching Visual Studio from a script

Visual Studio can be driven from PowerShell through its automation object, so an agent can attach it without clicks. Start Visual Studio first (`devenv.exe`, with no solution); `VisualStudio.DTE.18.0` is Visual Studio 2026's name, 17.0 for 2022.

Codex wrote this on 2026-10-20 (kept in `Downloads/SAS_VisualStudio_Debug/attach_running_sas.ps1`, which takes the first Civ4 it finds), and it attached in under a second on 2026-11-18.

Run it in Windows PowerShell 5.1 (`powershell.exe`): `Marshal.GetActiveObject` is missing from PowerShell 7 (`pwsh`), as Codex found in its own default shell on 2026-11-18.

```powershell
$vs = [Runtime.InteropServices.Marshal]::GetActiveObject("VisualStudio.DTE.18.0")
if ([int]$vs.Debugger.CurrentMode -ne 1) { throw "Visual Studio is already debugging" }
$vsTarget = @($vs.Debugger.LocalProcesses | Where-Object { [int]$_.ProcessID -eq $targetPid })
if ($vsTarget.Count -ne 1) { throw "Civ4 process $targetPid not found in Visual Studio's process list" }
$vsTarget[0].Attach()
```

- `CurrentMode` is 1 when not debugging, 2 when paused and 3 when running. `$vs.Debugger.Break($true)` pauses the game, `$vs.Debugger.Go($false)` resumes it, and `$vs.Debugger.CurrentThread.StackFrames` lists the paused thread's frames.
- Add no breakpoints: `$vs.Debugger.Breakpoints.Add("CvGame::update")` binds fine but ends the game when it is hit.
- On 2026-11-18, a pause followed by resuming left the game running; a second pause, in which every thread's stack was read, was followed by the game exiting on resume. One observation each, so the cause is not established; CDB's snapshot is the safer way to read stacks.
- `$vs.Debugger.DetachAll()` detaches when done. Whether the game survives a Visual Studio detach was not established: in the 2026-11-18 test that detached, a breakpoint had already ended the game.

## Why breakpoints end the game

Civ4's main thread is hidden from debuggers (Windows' `ThreadHideFromDebugger` flag). An exception on a hidden thread is never reported to a debugger, so:

- a breakpoint's `int 3` on that thread counts as an unhandled exception and Windows ends the process, without the debugger stopping; a hardware breakpoint there does the same;
- a crash on it is not reported to the debugger either; the attached crashes of 2026-10-20 also showed no dump prompt;
- pausing still works, because a debugger pauses through a new thread of its own;
- breakpoints on Civ4's other threads, which are not hidden, stop normally.

The game loop, `CvGame::update`, `CvGame::doTurn` and the Python callbacks all run on the main thread, so in practice the DLL's game code cannot be stopped at. The other threads run audio, drivers and the EXE's own workers; Codex's samples of them on 2026-11-18 showed no ordinary DLL calls.

The debugger does not always tell when the game has gone: when Codex's main-thread breakpoints ended the game, CDB printed nothing and kept running. Check the game itself, such as `Get-Process -Id <pid>`, rather than the debugger's silence.

The flag is set inside the game process before any debugger attaches. For the game's EXE itself, its builds and what is known of this flag's origin, see the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#steam-and-gog-exes).

Another build of the game, such as a GOG or CD/DVD copy, may behave differently. This was not tested: only the Steam game was on hand on 2026-11-18. Since 2026-12-01 the user's GOG copy (its path is in AGENTS.md) is on hand for it.

If one is tried, run the [hidden-thread check](#checking-for-hidden-threads) on it first, then `python LLM_Helpers/dll_builds/debug_dll.py breaktest --pid <its process ID> --function CvGameCoreDLL!CvGame::update` on a throwaway game: on the Steam EXE it reports the game exiting with `0x4000001F`, and a STOPPED there would mean breakpoints work on that EXE.

Update (2026-12-02): both checks were run on the GOG copy, and on the Steam game again. On GOG no thread was hidden and `breaktest` reported STOPPED, so the DLL can be stopped at, stepped and its crashes caught there; Steam gave the same results as on 2026-11-18. See [the GOG tests](#the-tests-of-2026-12-02-on-the-gog-exe).

### The tests of 2026-11-18

Each on a fresh turn-0 Duel game from `start_game.py --world-size WORLDSIZE_DUEL`, with Visual Studio attached through the script above unless noted. The scripts and logs are kept in `Downloads/AdvCiv-SAS_LLM/debugger_trials/claude_20261118/`, whose `README.txt` maps them to the test numbers:

| # | Test | Result |
| --- | --- | --- |
| 1 | Breakpoint on `CvGame::update` by name | No stop within 15 s; the game was gone when Visual Studio detached. |
| 2 | Pause, line breakpoint at `CvGame.cpp` line 3157, resume | Bound to `CvGame::update(void)` line 3158; game exited at once, no stop. |
| 3 | Pause and resume, no breakpoint | Game ran on for 10 s and more. |
| 4 | Breakpoint on `CvGame::update` added while running | Game gone within 1.5 s, no stop. |
| 5 | CDB hardware breakpoint `ba e1 CvGameCoreDLL!CvGame::update`, set from CDB's own break-in thread | No stop within 20 s; the game was alive and responding afterward. Why it did not stop was not established; Codex's test 12, set after switching to the main thread, ended the game. |
| 6 | Breakpoint on `CvGame::doTurn`, which does not run at turn 0 | Game ran on for 15 s. |
| 7 | Query each thread's `ThreadHideFromDebugger` flag | 36 threads; only the main (oldest) one hidden. |
| 8 | CDB snapshot `~0 kb 12; qd` | Main thread's stack printed; game kept running. |
| 9 | Test 7 at the main menu, after a plain launch (`Civ4BeyondSword.exe mod=\AdvCiv-SAS`, no `start_game.py` INI) | Main thread hidden there too, so neither the moment of attaching nor the launch method matters. |

Codex then tested independently with CDB, the same day; its commands, scripts and logs are in `Downloads/AdvCiv-SAS_LLM/debugger_trials/codex_20261118/` (`findings.md`):

| # | Test | Result |
| --- | --- | --- |
| 10 | Software breakpoint on an EXE worker thread: `bp /1 00695dc3`, an address seen in a worker's stack (`Civ4BeyondSword+0x295dc3`, back from a 25 ms `WaitForSingleObject`) | Stopped; `r eip` showed `00695dc3`, and `qd` left the game running. |
| 11 | Hardware breakpoint at the same address, `ba e1 00695dc3` | Stopped and printed the stack. |
| 12 | In that session, `bc *; ~0s; ba e1 CvGameCoreDLL!CvGame::update; g`, set after switching to the main thread | No stop; within 2 s the game had exited with `0x4000001E` (`STATUS_WX86_SINGLE_STEP`), while CDB kept running and printed nothing. |
| 13 | Software breakpoint `bp /1 CvGameCoreDLL!CvGame::update` on a fresh game, its main thread checked hidden first | No stop; game exited within 2 s with `0x4000001F` (`STATUS_WX86_BREAKPOINT`). |
| 14 | A breakpoint in a pure DLL helper, `getSASElapsedMilliseconds`, reached by `.call CvGameCoreDLL!getSASElapsedMilliseconds(100,105)` from an unhidden audio thread (`~7s`) | Stopped, with its arguments read from the PDB, and returned 5. Detaching then reported `SetContext failed 0x800703E6`, and the game needed a forced close afterward. |

- Tests 1, 2, 4 and 6 together show that writing a breakpoint is harmless and hitting it ends the game; test 7 shows why.
- Tests 10 to 13 narrow it to the main thread: breakpoints of both kinds stop on an ordinary thread and end the game on the main one.
- Test 14 only shows that breakpoints and symbols work in the DLL itself, on a thread that is not hidden. The function was called by the debugger, not by the game, and the game was left unstable, so it is not a way to debug gameplay.
- `00695dc3` belongs to this Steam EXE; another EXE build has other addresses.

How one test led to the next (Claude Code Opus 5.5's run):

1. Test 1 was meant to confirm that the October setup worked: attach, break in `CvGame::update`, which runs every frame. Nothing stopped, so the first suspicion was a breakpoint that never bound, as with missing symbols.
2. Test 2 checked that: the breakpoint bound to the right source line, so symbols were fine, yet the game exited. Pausing had worked, so test 3 resumed with no breakpoint at all; the game ran on, so pausing and resuming were not the problem.
3. That left the breakpoint itself. Test 4 confirmed the exit, and the CDB hardware breakpoint of test 5, which writes nothing into the code, was tried in case the game checked its code for changes.
4. Test 6 separated writing from hitting: a breakpoint on code not running at turn 0 was harmless, so the game ends only when one is hit, which pointed to an exception the debugger never receives.
5. A thread hidden from debuggers fits that, so test 7 queried the flag, and the main thread had it. Test 8 then checked what still works, and test 9, on the user's question whether the launch method or the moment of attaching mattered, found the flag at the main menu after a plain launch too.

Dumps and WinDbg's window were checked afterward, on the user's questions of what had really been run and whether a normal dump is ever enough:

| # | Test | Result |
| --- | --- | --- |
| 15 | The KI#1088 dump (`crash_dumps/20261113_small_t148_reload_plotgroups`, its own DLL and PDB): `-c "lmvm CvGameCoreDLL; .ecxr; kb 6; !analyze -v; q"` | 3 s. Stack in `FFreeListTrashArray<CvPlotGroup>::removeAll` with names; `!analyze -v` gave `ffreelisttrasharray.cpp` line 198. `lmvm` run first showed only `(deferred)`, as symbols load on first use; run it after `kb` or `.reload /f`. |
| 16 | `-pd -p <pid> -c ".dump /ma <file>; q"` at the main menu | 1 s, a 121 MB dump that CDB read back; with `-pd`, even `q` detached, and the game kept running. |
| 17 | A turn-0 Standard game: `.dump /m` then `.dump /ma`, then `dx CvGameCoreDLL!gGlobals.m_game->m_iElapsedGameTurns` on each | Normal, 0.2 MB: "Unable to read memory" even for `gGlobals`. Full, 1.27 GB: `m_game` and its fields read. Both written in 3 s, game kept running. `.dump /m` is CDB's own minimal dump; Civ4's Normal Dump keeps more, 22 MB for KI#1088's crash, but still no heap. |
| 18 | WinDbg's window, `WinDbgX.exe -z` on test 15's dump with `-c ".ecxr; kb 6"` | Opened `ffreelisttrasharray.cpp` at line 198, highlighted, with Locals and Stack panes; screenshot above. |

Every Civ4 process whose threads were checked that day had its main thread hidden: two by Claude Code, in game and at the main menu, and one by Codex. Each Civ4 client is a process of its own with its own main thread, so running several clients does not get around it.

Not tried by the agents: attaching through Visual Studio's menu by hand rather than the script, the hang recipe on a real hang, and the GOG EXE (tried on 2026-12-02; see [the GOG tests](#the-tests-of-2026-12-02-on-the-gog-exe)).

The exit code Visual Studio recorded on 2026-10-20, `0x4000001F`, is the status of a 32-bit breakpoint under 64-bit Windows (`STATUS_WX86_BREAKPOINT`), which fits a breakpoint the debugger never received.

### The tests of 2026-12-02 on the GOG EXE

Claude Code Opus 5.5, asked by the user to try a debugger on the GOG copy and to repeat the Steam test to be sure. Every game was a throwaway turn-0 Duel from `start_game.py --world-size WORLDSIZE_DUEL`, with the same Debug-opt DLL and PDB, and CDB only:

| # | EXE | Test | Result |
| --- | --- | --- | --- |
| 19 | Steam | `debug_dll.py threads`, then `breaktest --function CvGameCoreDLL!CvGame::update` | 1 of 37 threads hidden, the main one; the game exited with `0x4000001F` and no stop, as in test 13. |
| 20 | GOG | Its EXE's sections, read from the file | No `.bind` section, so no Steam wrapper; linked 2009-05-14, while Steam's EXE was linked 2014-05-29 and carries `.bind`. |
| 21 | GOG | GOG's own BtS, no mod, at the main menu: `threads` | 0 of 38 threads hidden. |
| 22 | GOG | Same game: `breaktest --address` at the EXE's return point after each frame's `D3D9!CBaseDevice::Present`, read from the main thread's stack | Stopped on the main thread; the game ran on. `--function D3D9!CBaseDevice::Present` had not armed: CDB could not resolve that name in a fresh session, though a snapshot had printed it. |
| 23 | GOG | SAS's Duel game: `threads`, then `breaktest --function CvGameCoreDLL!CvGame::update` | 0 of 37 hidden; STOPPED in `CvGame::update`, CDB cleared it and detached, and the game ran on. |
| 24 | GOG | Four `p` steps after that breakpoint, then `dv /t /v` | Stepped lines 3195, 3198, 3200 and 3205 of `CvGame.cpp`; `this` read as a `CvGame *`. The game kept responding. |
| 25 | GOG | At `CvGame::update+0x23`, `cmp [edi+18h],0` on line 3200, `r edi=0`, then `g` | CDB stopped on the access violation (`c0000005`, first chance) at line 3200 with the stack. After `qd`, Civ4's own crash prompt came up, as the exception then went unhandled. |
| 26 | GOG | `debug_dll.py step --function CvGameCoreDLL!CvGame::update --steps 3`, new that day | Stepped lines 3195, 3198 and 3200, printed the stack and `this`, and detached; `breaktest` on the same game then reported STOPPED. |
| 27 | GOG | Visual Studio attached by script: pause and resume, then a breakpoint on `CvGame::update` and one Step Over, then delete it, resume and detach | Paused and resumed; stopped in `CvGame::update` with `CvGame.cpp` open at line 3193; stepped to 3195; after detaching the game kept responding. |
| 28 | Steam | Same script: pause and resume | Paused; the game exited on resume, as in one of the two 2026-11-18 tries. |
| 29 | Steam | Same script on a fresh game: a breakpoint on `CvGame::update` | The game was gone at once, no stop, as in test 4. |
| 30 | GOG | `devenv.exe /debugexe "<GOG EXE>" "mod=\AdvCiv-SAS"`, then `Debugger.Go` | Civ4 started under Visual Studio with SAS (its runtime status written, at the main menu); detached, it kept responding. Visual Studio first showed its "Sign in" window, whose Close skipped it with no sign-in. |
| 31 | GOG | `debug_dll.py vs break --steps 2` and `vs pause`, new that day, then `health` | Stopped at line 3193, stepped to 3195 and 3198, paused and resumed; `health` found nothing left. |
| 32 | GOG | On another fresh game, `vs break` then `vs pause` three times, the last two retrying `Break` for 10 s | `vs break` stopped and detached cleanly; every pause was refused ("Unable to execute method at this time"), and the game ran on. |
| 33 | GOG | CDB starting the game: `cdbX86.exe -g -G "<GOG EXE>" "mod=\AdvCiv-SAS"`, from the GOG folder | Civ4 started as CDB's child with SAS, its runtime status written at the main menu. |
| 34 | GOG | In that session, `debug_dll.py`'s console Ctrl+C, then `DebugBreakProcess` | No event reached CDB, whose own stack showed it waiting in `NtWaitForDebugEvent`; the game now had two threads in the `Suspended` state, one per attempt. Killing CDB ended the game it had started. |

- So the hidden main thread belongs to the Steam EXE, not to Civ4 itself, and breakpoints, stepping and crash catching on the main thread, all impossible on Steam, worked on GOG, as did starting the game from inside Visual Studio.
  - The Steam wrapper remains the likely source of the flag, not an established one: the two EXEs also differ in build, as test 20 shows.
- Test 24's first try failed in a way worth knowing, and it crashed that game:
  - The steps were first given in the breakpoint's own command; CDB refused the rest as running "inside an event handler" after starting the first step, and sat stopped.
  - The script's 90-second timeout then killed CDB. The main thread stayed suspended (`~0` showed Suspend 2 while attached, one more than the debugger's own), and the game stopped responding.
  - `~0m` in a new CDB resumed it, and the step left pending then crashed the game: Civ4's dump prompt, whose dump (`debug_dll.py analyze`) gave `0x80000004` (single step) at `CvGame::update+0x3`, with WinDbg calling it "code corruption" because of the breakpoint byte left in the function.
  - Two runs after that reported NO HIT, as the game was sitting in that prompt; the runtime status's exit observation (`failureDialog`) had recorded the prompt at 06:53:06 local time.
  - Steps given in `-c` after `g` did not run at all: CDB stops reading the `-c` list at `g`. Written to CDB's input instead, they ran (test 24), which is what `step` now does.
  - So never kill CDB while it holds a game stopped. If it happens, attach a new CDB, check `~0` and resume with `~0m` while the Suspend count is above 1; expect a crash if a step was pending.
- Breaking in on a running game failed the same day on both EXEs, unlike on 2026-11-18. With CDB in `g` and no breakpoint hit, neither `debug_dll.py`'s console Ctrl+C, which reported success, nor `DebugBreakProcess` on the game, which returned success, made CDB stop; its log ended at `g`.
  - So `breaktest` and `step` on code that never runs, such as `CvGame::doTurn` at turn 0, ended UNSAFE on GOG and on Steam, where on 2026-11-18 the same Steam test broke in, cleared the breakpoint and detached. Attaching still broke in every time.
  - Why was not found. Visual Studio's pause broke in on GOG twice that day (tests 27 and 31), then was refused on a later game (test 32), so it is not reliable either.
  - Test 34 narrows it: each break-in attempt did create its thread in the game, but the thread stayed `Suspended` and its creation never reached CDB, which was waiting for events as it should. So something holds new remote threads before Windows reports them, while the break-in at attach, which also starts such a thread, still works. What does that, and what changed since 2026-11-18, are open.
  - Codex (GPT-6.2-Sol)'s plan for it starts with a control: one break-in on a simple 32-bit test program, on GOG's own BtS and on GOG with SAS, with the same CDB build and launch, noting the Windows build and CDB version. A failing control would point at the debugger or the host rather than Civ4.
    - Then a short WPR trace of a throwaway session, matching the new thread's ID with CDB's events and WPA's context switches: a thread that never runs points to something holding it at startup, one that runs and then waits gives a stack.
  - The control failed the same day: on the 32-bit Notepad in `C:\Windows\SysWOW64`, neither the console Ctrl+C nor `DebugBreakProcess` gave CDB a break, both calls returning success (WinDbg 1.2611.4001.0, Windows 10.0.19045.6466). So the cause lies with the debugger or this computer, not Civ4.
    - The agent's shell ran inside a Windows job object, with no basic limits set.
  - Codex (GPT-6.2-Sol) then ran the same control from his own app's shell: the console Ctrl+C broke in on the 32-bit Notepad and on GOG's own BtS at the main menu, with the same Windows build, WinDbg 1.2611.4001.0 and CDB 10.0.29680.1004.
    - `DebugBreakProcess` logged no break in either app's run, so that method is not a fallback.
    - His shell, Python, CDB and the targets were in job objects too, so job membership alone does not explain it.
  - So the failing break-in belongs to how Claude Code's desktop app ran the commands that day, not to Civ4, the GOG copy or SAS. Its cause there was not found.
    - In practice: from Claude Code, give `breaktest` and `step` a function the game will reach, and close a game they leave UNSAFE; a break-in from another terminal, such as Codex's, works.
  - `health`, written next, then read `cc` at `CvGame::doTurn` in a GOG game after such a `breaktest`: the breakpoint stayed written, with no debugger left to receive it.
  - Both helpers then wrote the original byte back after ending such a CDB, and `health` read `64`, the function's own first byte. Codex's review dropped that the same day, as nothing proved the game was running rather than held stopped when CDB was ended.
  - Instead, a CDB whose detach is not confirmed is now left attached and named, for the game to be closed, and neither helper sets a breakpoint where a `cc` already sits.
- The GOG run was also SAS's first on the V1 EXE. The Duel games started and played normally. Whether each EXE patch recognized its V1 bytes was not checked, as a Release or Debug-opt build logs nothing about it; [README_EXE_Patches.md](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#steam-and-gog-exes) tells how they check.

### Checking for hidden threads

This reports each of a Civ4's threads as hidden, not hidden or unknown; no debugger is needed. On a later EXE, or another release of the game, run it before trusting this guide's conclusion, and conclude that no thread is hidden only when every query succeeded:

```powershell
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class SasThreadQuery {
    [DllImport("kernel32.dll")] public static extern IntPtr OpenThread(int access, bool inherit, int threadId);
    [DllImport("kernel32.dll")] public static extern bool CloseHandle(IntPtr handle);
    [DllImport("ntdll.dll")] public static extern int NtQueryInformationThread(IntPtr handle, int infoClass, out byte info, int length, out int returned);
}
"@
$civ4 = Get-Process -Id $targetPid -ErrorAction Stop
foreach ($civ4Thread in $civ4.Threads) {
    $threadHandle = [SasThreadQuery]::OpenThread(0x0040, $false, $civ4Thread.Id)
    if ($threadHandle -eq [IntPtr]::Zero) { "thread $($civ4Thread.Id): UNKNOWN (cannot open)"; continue }
    $hiddenFlag = 0; $returned = 0
    $status = [SasThreadQuery]::NtQueryInformationThread($threadHandle, 0x11, [ref]$hiddenFlag, 1, [ref]$returned)
    [void][SasThreadQuery]::CloseHandle($threadHandle)
    if ($status -ne 0) { "thread $($civ4Thread.Id): UNKNOWN (status 0x{0:X8})" -f $status }
    else { "thread $($civ4Thread.Id), started $($civ4Thread.StartTime): " + $(if ($hiddenFlag -ne 0) { "HIDDEN" } else { "not hidden" }) }
}
```

`0x0040` is `THREAD_QUERY_INFORMATION` and `0x11` the `ThreadHideFromDebugger` information class, which Windows answers since Windows 8.1.

## Running SAS on the GOG copy

The user's GOG copy, whose path is in AGENTS.md, holds this mod in its own `Mods` folder:

- Before the move, on 2026-12-02, it ran SAS through a junction to the Steam mod folder, made with `mklink /J "<GOG Beyond the Sword>\Mods\AdvCiv-SAS" "<this mod folder>"`: a link, not a copy, so the installed Debug-opt DLL and every edit were the same in both games.
- The same day the repository and the other mods moved into GOG's `Mods`, as under the move bullet below; the tools now start GOG by default, and [`start_game.py --civ4-dir`](/LLM_Helpers/README.md#start_gamepy) still picks another install.
- On this computer's 4K display at 150% scaling, the GOG EXE first came up blurry and stretched 1.5 times, so its window and Civ4's own screenshots missed the game's real area, which would throw off screenshots and clicks too.
  - Its high-DPI override fixed it on 2026-12-02, as under [If the game is stretched, such as the GOG one at 1920 x 1080 windowed looking like a blurry 1440p on a 4K screen, and Civ4 screenshots incorrectly capture part of the desktop](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#if-the-game-is-stretched-such-as-the-gog-one-at-1920-x-1080-windowed-looking-like-a-blurry-1440p-on-a-4k-screen-and-civ4-screenshots-incorrectly-capture-part-of-the-desktop).
  - The setting sits in `HKCU\Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers` as `~ HIGHDPIAWARE` for the EXE's path, so check it there if a GOG capture looks off.
  - The Steam EXE has `HIGHDPIAWARE` there, set at an unknown date; whether Steam stretched before it, and whether it is what keeps Steam sharp now, is unknown.
- Both games share `Documents\My Games\beyond the sword`, so the logs, saves and `CivilizationIV.ini` are the same; a log's process ID tells which game wrote it.
- Then [`debug_dll.py`](/LLM_Helpers/README.md#debug_dllpy) `breaktest` and `step` stop in the DLL through CDB, and `vs break` and `vs pause` through Visual Studio; `vs launch` starts the GOG game under Visual Studio. `health` afterward tells whether the game was left clean.
- Every test game was a fresh launch, so no breakpoint or suspended thread carried over from one test to the next: a breakpoint lives only in the running game's memory, never in a file.
- The move, on 2026-12-02: the junction was removed first with `cmd /c rmdir`, which removes only the link, then the repository folder was moved into GOG's `Mods` with `Move-Item` from an administrator PowerShell, as both folders are under Program Files.
  - A trial with another mod first: base AdvCiv 1.14's folder, 132 MB, moved from Steam's `Mods` to GOG's in 3 ms, as both installs are on the same drive, so the move only renamed its path, without copying the files. With its desktop shortcut pointed at the GOG EXE, it then started on GOG as before.
  - The repository's own move first failed with access denied (`IOException`), even as administrator, while Codex, Claude Code, Steam and an Explorer window were open; with all four closed it went through. Which of them held the folder was not checked.
  - Afterward `git worktree repair`, run in the moved repository, relinked its five worktrees, and [`qdir_paths.py`](/LLM_Helpers/README.md#qdir_pathspy) repointed the user's Q-Dir tabs; the Debug-opt DLL was rebuilt, as a DLL records its PDB's path.
  - Checked after the move: on the SASPilot branch, `SASPilotClient.py start` launched a Duel game on the GOG EXE with no `--civ4-dir`, and answered `py` and `todo`; `debug_dll.py breaktest` stopped in `CvGame::update` with the rebuilt DLL's symbols, and `health` found the game clean.
  - The helpers then follow: [`civ4_paths.py`](/LLM_Helpers/README.md#civ4_pathspy), which `desktop_windows.py` and the other tools read, takes the install whose `Mods` folder holds the repository.
    - It is read from the repository's real path, so a junction alone would still have reported Steam; a worktree outside either install falls back to GOG.
    - `SAS_CIV4_DIR` overrides it, for example to run a tool against the Steam install.
- Both games were launched the same way, through WMI as these tools do, and only the Steam one had a hidden main thread, so the launch method does not explain the difference. Its own effect was not isolated, but test 9 of 2026-11-18 found the Steam main thread hidden after a plain launch too.

## What to use instead

On the Steam game, where the DLL cannot be stopped at; on the GOG copy, a breakpoint is often the quicker way:

- **Crash dumps** for crashes: a Full Dump with the matching PDB gives the crashing line, the stack and the heap; see [Crash dumps](#crash-dumps).
- **Probes in the DLL** where a breakpoint would go: a temporary pre-gated log line, or a check that writes the values in question, built into a Debug-opt DLL. On 2026-11-16, tracing KI#1082.2 after CDB's breakpoints never fired, a DLL probe gave the answer instead.
- **SAS assertions** in an assertion-enabled build, which name the failed condition, file, function and line; read `SASAssertions_*.log` as in the [Logging Inventory](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#sas-assertion-diagnostics).
  - Choose Ignore Once or Ignore Always, not **Debug**: Debug stops through a breakpoint on the main thread, so it can be expected to end the game. This was not tried.

<img src="/_1_AdvCiv-SAS/Images/diagnostics/1.298_assert_dialog_debug_button.PNG" alt="1.298_assert_dialog_debug_button.PNG" width="250">

An assertion dialog during an autoplay on 2026-10-20 (`CvUnitAI::AI_considerPathDOW`), with its Ignore Once, Ignore Always, Stop Auto Play, Abort and Debug buttons.

- **Python errors from DLL wrappers**: an access violation inside a `Cy*.cpp` wrapper called from Python showed as `RuntimeError: unidentifiable C++ exception` in `PythonErr.log`, with no crash and no dump ([KI#1091](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1091)).
  - The explanation noted on 2026-11-17: VC2003's `catch (...)` also catches such structured exceptions, so Boost.Python's handler turns the access violation into that error.
  - That day an in-game Python probe stood in for a debugger.
- **Stack snapshots** for hangs: [A stack snapshot with CDB](#a-stack-snapshot-with-cdb).
- **An assertion as a stopping point**: while an assertion dialog waits, the main thread is held inside the failing check, so a full live dump taken then (`-pd -p <pid> -c ".dump /ma <file>; qd"`) records the game's whole state at that line, without a breakpoint. A temporary `FAssert` placed where a breakpoint would go, in an assertion-enabled build, makes such a stop on purpose.
  - The dialog waits only with `SAS_ASSERT_SILENT_ACTION=0` and Civ4 restarted, as the setting is read once: the usual local value, `1`, continues past each assertion on its own ([SAS assertion diagnostics](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#sas-assertion-diagnostics)).
  - Codex read the stacks of waiting assertion dialogs this way on 2026-10-20; the full dump at an assertion was not tried.
- **The EXE's own frames**: stacks and dumps show the EXE only as `Civ4BeyondSword+0x...`, as it has no symbols. For the EXE itself, see the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md).

## History of the attempts

- **2026-01-25**: asked about debugging, Codex gave the usual advice: build a Debug DLL, attach Visual Studio 2010 Express to `Civ4BeyondSword.exe` and set breakpoints. It was not tried then.
- **2026-08-26, CDB**: during KI#475.2, Codex first read a crash dump with `cdbX86.exe` and the Debug-opt PDB, the start of the dump workflow above.
- **2026-10-20, CDB**: chasing a reload crash, Codex attached CDB to the running game with `sxe av` (stop on access violations). The game crashed with no dump prompt, and CDB recorded the process exiting with `c0000005` instead of stopping, so `.ecxr` had nothing to show. Breakpoints on process termination, added next, did not stop it either.
- **2026-10-20, Visual Studio**: the user installed Visual Studio Community with the C++ workload. Starting Civ4 from Visual Studio hit Steam's load error; starting it from the shortcut and attaching worked, with the DLL's symbols loaded. The game ran to T415, then exited on its own with `0x4000001F` and no stack.
  - Codex's notes from these runs are in `Downloads/SAS_live_debug_55184/`, `Downloads/SAS_VS_failure_59104_20261020/` and `Downloads/SAS_SGR_off_failure_15156_20261021_072145/`; the crash dumps it read that day are the `Downloads/crash_*.txt` and `Downloads/SAS_crash_*_20261020_*/dump_analysis.txt` files.
- **2026-11-16, CDB**: tracing KI#1082.2, `cdbX86.exe` attached to the game, but its breakpoints never fired, and the game closed when the session ended. A DLL probe answered the question instead.
- **2026-11-18**: Claude Code Opus 5.5's [tests](#the-tests-of-2026-11-18) found the hidden main thread, which explains all three.
  - Codex (GPT-6.1-Sol)'s own trials then showed that other threads stop normally, and that a hardware breakpoint on the main thread ends the game too.
- **2026-12-02, GOG**: with the user's GOG copy, Claude Code Opus 5.5 found no hidden thread there, and breakpoints, stepping and crash catching in the DLL all worked, in CDB and Visual Studio, as did starting the game from Visual Studio; the Steam tests, repeated, still ended the game ([tests 19 to 34](#the-tests-of-2026-12-02-on-the-gog-exe)).

Other modders met the same wall; a web search on 2026-11-18 found it on CivFanatics, with no cause found there:

- [Crashing at breakpoint (VS08)](https://forums.civfanatics.com/threads/crashing-at-breakpoint-vs08.360313) (2010, BtS 3.19 on Steam): Civ4 crashed at a breakpoint instead of stopping in the debugger.
- [Debugging the DLL for a Steam installation?](https://forums.civfanatics.com/threads/debugging-the-dll-for-a-steam-installation.514109) (2013, Colonization on Steam): the game ran fine with no breakpoints, crashed with any, and crashed too when debugging an `FAssert`, as this guide expects of an assertion's Debug button.
  - Replies doubted Steam was the cause, since debugging Civ 5 under Steam worked; the poster's disc copy was lost, so a non-Steam copy was not tried.
