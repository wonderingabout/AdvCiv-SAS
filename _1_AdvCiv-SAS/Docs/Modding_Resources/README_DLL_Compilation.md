# AdvCiv-SAS DLL Compilation Guide

This documents the tested local command-line Release-build workflow primarily for AI/LLM helpers operating through a terminal. Human modders can usually open [`AdvCiv.vcxproj`](/CvGameCoreDLL/Project/AdvCiv.vcxproj) directly with tools like Visual C++ 2010 Express and build the Release configuration through the IDE instead, as used for AdvCiv-SAS development.

The clean-target, output-verification, installation, testing and symbol-retention rules below still apply to either approach.

By default, AI/LLM helpers should let the user compile unless compilation is needed or the user agrees that the helper may do it.

## Menu

- [Toolchain layout](#toolchain-layout)
- [Before every full compile attempt](#before-every-full-compile-attempt)
- [Release compile command](#release-compile-command)
- [Persistent build reports](#persistent-build-reports)
  - [Example build output](#example-build-output)
- [Install, test, and clean](#install-test-and-clean)
- [Retained Debug-opt crash symbols](#retained-debug-opt-crash-symbols)
- [Dependency-scanner access violations](#dependency-scanner-access-violations)
- [Transient legacy-compiler failures](#transient-legacy-compiler-failures)
- [Binding files at the debug-information limit](#binding-files-at-the-debug-information-limit)

## Toolchain layout

Visual C++ 2010 Express supplies the IDE, `vcvars32.bat` environment, and `nmake.exe` build driver. The actual Civ4 DLL is compiled and linked with Microsoft Visual C++ Toolkit 2003 for Civ4 compatibility.

[`AdvCiv.vcxproj`](/CvGameCoreDLL/Project/AdvCiv.vcxproj) is mainly an NMake wrapper, so it does not list every SDK/library path directly:

- [`Makefile.user`](/CvGameCoreDLL/Project/Makefile.user) sets `TOOLKIT` to `C:\Program Files (x86)\Civ4SDK\Microsoft Visual C++ Toolkit 2003` and `PSDK` to `C:\Program Files (x86)\Civ4SDK\WindowsSDK`.
- The main [`Makefile`](/CvGameCoreDLL/Project/Makefile) uses the Toolkit 2003 `cl.exe` and `link.exe`, plus the Windows SDK resource compiler.
- The system environment variable `CIV4_LIB_INSTALL_PATH=C:\Program Files (x86)\Civ4Libs` supplies the Boost 1.32.0 and Python24 headers/libraries.

Calling VS2010 `vcvars32.bat` before `nmake` is required for the remaining Visual Studio include environment. A direct `nmake` attempt without it failed on missing `sal.h`.

## Before every full compile attempt

This applies to the first attempt and every retry after a failure. Since 2026-11-11 `build_with_report.ps1` enforces it: a `BUILD` refuses while the target folder holds files, and `REBUILD` cleans it first ([KI#38](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-38)).

1. Resolve the exact target folder under `CvGameCoreDLL/Project/temp_files`, e.g. `temp_files/Release` or `temp_files/Debug-opt`.
2. Delete that target folder before compiling or retrying the same configuration. Do not broaden deletion beyond the verified target folder; other configurations are isolated.

The Makefile creates `temp_files` and its target folder when they are missing, so a fresh clone needs neither. A tracked zero-byte `.gitkeep` used to keep the empty folder in Git for the old hygiene check; it was dropped on 2026-11-11, after a Debug-opt `REBUILD` with the whole folder moved away succeeded.

Stale fast-build intermediates have produced unreliable DLL behavior in testing. A one-file retry may be useful only to diagnose a compiler failure; afterward, delete that target folder before retrying the full build.

Do not accept a DLL resumed from partial intermediates after a failed attempt. Retaining `temp_files/Debug-opt` is useful after a successful build, but it must be deleted before the next Debug-opt compile; it does not affect a clean Release build.

## Release compile command

Run this PowerShell command with `CvGameCoreDLL\Project` as the working directory:

```powershell
cmd.exe /d /s /c 'call "C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\vcvars32.bat" >nul && set "TARGET=Release" && "C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\nmake.exe" source_list /NOLOGO && "C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\nmake.exe" fastdep /NOLOGO && "C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\nmake.exe" dll /NOLOGO'
```

Verification on 2026-08-14: from a missing/clean `temp_files/Release` target, this completed a full Release compile and link in about 106 seconds. Full builds on this machine generally take about 1 minute 30 seconds to 1 minute 42 seconds; allow about 2 minutes before treating quiet/buffered output as hung or timing it out.

The command writes `CvGameCoreDLL\Project\Release\CvGameCoreDLL.dll`. Verify successful command output/exit status and the updated DLL.

Visual Studio/MSBuild builds also write `CvGameCoreDLL\Project\Release\AdvCiv.log`, where success is shown by `Build succeeded.`, but do not assume that direct `nmake` refreshes the IDE build log.

## Persistent build reports

Visual C++ 2010 Express Build, Rebuild and Clean commands automatically call [`build_with_report.ps1`](/CvGameCoreDLL/Project/build_with_report.ps1). Continue using the IDE normally.

Each configuration keeps one current pair beside its DLL, under its real build folder, for example `CvGameCoreDLL/Project/Release/` or `CvGameCoreDLL/Project/Debug-opt/`:

| File | Contents |
| --- | --- |
| `AdvCiv.log` | Full command output, including uncoded messages; MSBuild writes it during IDE builds, while the wrapper writes it for terminal builds. |
| `CvGameCoreDLL.dll.build.json` | Full Git/build/debug context, timestamps, result/duration, diagnostics, temporary-artifact state and before/after DLL hashes. |

- Both files describe the current attempt and are replaced on the next attempt, including a failure or Clean. There is no automatic timestamped archive or separate reduced JSON format.
  - We rarely revisit ordinary local builds; retaining every attempt added cleanup and multiple overlapping artifacts. Git preserves deliberately shipped JSON reports, and a dated copy can be saved manually for a particular investigation.
- The JSON records branch/full commit SHA and dirty-file status at start/end, configuration/request, UTC timestamps to milliseconds, elapsed milliseconds, native step exit codes, object/PCH/PDB/incomplete-marker state and DLL size/timestamp/SHA-256.
  - Git status identifies dirty paths, not their contents or proof that source stayed unchanged during compilation. `??` means untracked, `M ` means staged modification, ` M` means unstaged modification, and `MM` means both.
  - The JSON's `buildInputsBefore` is one initial manifest of relative source/project paths, exact byte sizes, modification UTC and SHA-256. SHA-256 fingerprints exact file bytes: same-size edits are detected, including whitespace/line-ending changes.
  - `buildInputChanges` contains final measurements only for `CONTENT_CHANGED`, `TIMESTAMP_ONLY`, `ADDED` or `REMOVED` files; original measurements remain in the initial manifest. Timestamp-only entries keep the path, `beforeModifiedUtc` and `afterModifiedUtc` without duplicating unchanged sizes/hashes; byte changes, including LF/CRLF changes, retain their detailed states.
    - This keeps checkout/copy timestamp churn compact while preserving what was touched and when. The reader accepts both compact entries and older full-state reports; `buildInputSummary` still reports before/after file counts and unchanged/changed counts.
  - Interface-source entries also retain a `pythonBindingsSha256` fingerprint of their literal Python method names/targets. The integration check can verify that contract despite later comments, reflow or help-string edits; exact source hashes still describe the original file bytes rather than claiming those edits were compiled.
  - The comparison scopes are separate: `buildInputSummary` / `buildInputChanges` describe this attempt's start-to-end changes; `sincePreviousBuild` compares the preceding completed build's final snapshot with this attempt's initial files, even when both builds have the same Git commit.
  - The previous comparison includes its timestamps, configuration, result and commit. A completed failed Build/Rebuild can supply source measurements, but is labeled `FAILED`, not treated as a successfully built DLL.
  - Missing, interrupted, Clean or unreadable reports produce an explicit unavailable reason; the wrapper reads the preceding report before replacing it and does not create another history file.
  - Git working-tree status is a third, distinct view: staged/unstaged changes relative to the recorded HEAD plus untracked paths. It is not a file-hash comparison with the previous build or evidence that files changed during compilation.
  - (Requires AdvCiv-SAS 6680+) `sourceProvenance` / `sourceProvenanceAfter` additionally record the locally known default branch/commit/count, merge base, ahead/behind relation, and independent staged/unstaged runtime-code/rules patches with per-file byte counts and SHA-256.
    - This makes feature/reproducer builds interpretable after rebase/squash without treating the current commit count as a global chronology. No network fetch is performed, so the recorded default-ref source and local-ref freshness limits remain part of the evidence.
    - Per-file paths are captured as UTF-8 NUL-delimited names and passed literally to Git, preserving non-ASCII names and brackets. Failed optional patch capture is reported as unavailable instead of interrupting compilation.
  - These per-file details are JSON-only; `AdvCiv.log` and the console receive short summary counts. A running report has only the initial manifest; `buildInputsAfterError` explicitly marks a failed final snapshot.
  - Scope: `.cpp`/`.h`/`.inl` under `CvGameCoreDLL` outside `Project`, plus top-level project makefiles, PowerShell build scripts, solution/project/property files and resource/definition/header files. Generated/output trees and external compiler/SDK/library inputs are excluded.
  - These snapshots help identify source edits during a build, but cannot prove exactly what the compiler read or detect an edit reverted between snapshots.
  - Distinct recognized warning/error lines and counts describe captured coded diagnostics; repeated identical lines count once. The log preserves all emitted output.
- A failed command stops the sequence and returns its exit code to Visual Studio. The full JSON reports failure even if an older DLL remains; it never labels that old binary as a successful new build.
  - A forcibly interrupted process can leave an initial `RUNNING` report without final fields. Neither that report nor a Clean report qualifies as successful shipping evidence.
- For an intentional tracked Release DLL update, copy `CvGameCoreDLL.dll.build.json` with that DLL into `Assets/`, then stage both and include the marker `[ci_update_dll]` in the commit message.
  - CI checks the full report in that same commit, requiring a successful Build/Rebuild with configuration exactly `Release` and a size/SHA-256 match with its DLL.
    - Recognized errors and warnings must both be zero; successful compilation alone does not clear warnings for shipping.
    - Both DLL/JSON paths must change in the same commit; changing only one or including `[ci_update_dll]` without a changed pair fails.
  - The current committed tree must retain the shipped DLL and matching JSON even on source-only commits. Ordinary source changes need no refresh; C++-used XML define name additions/removals/renames require a rebuilt Release DLL at default-branch integration. General commit approval still does not authorize including a compiled binary.
- Build folders stay Git-ignored; only deliberately copied shipped artifacts and selected documentation examples are tracked. Reports retain Git/debug context rather than discarding it for a compact shipping format; full compiler logs remain local unless deliberately included as documentation examples.
- These external files have no in-game effect or runtime cost. Embedded pre-build provenance is separate DLL metadata available to enabled SASGameRecord diagnostics; full compiler output and post-build results are not embedded.

The wrapper preserves the serial/fast build sequences and does not clean temporary folders automatically. Follow the clean-target rule above; local test installation still needs only the DLL.

For the same reporting from a terminal, initialize `vcvars32.bat` as above, then run from `CvGameCoreDLL/Project`:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\build_with_report.ps1 -Configuration Release -Request BUILD
```

Use `-Request REBUILD` or `-Request CLEAN` for the corresponding NMake operations. Direct `nmake` bypasses the report wrapper. The project's `-IdeBuild` switch leaves log writing to MSBuild; omit it for terminal use.

Start it from PowerShell or `cmd`, not Git Bash, whose `PATH` puts Unix tools first.

- On 2026-11-11 an agent launched the same batch file from Git Bash. The Makefile's provenance step, `DIR /S /B ... | FIND /C /V ""`, then ran Git's `find` instead of Windows `FIND`, which scanned the whole C: drive while the build waited.
- In PowerShell, `find.exe` resolves to `C:\Windows\System32\find.exe`, so the build was stopped, `temp_files/Release` cleaned, and the build started again from there; it succeeded in 112 seconds with no warnings.
- On 2026-11-13 a Claude Code Opus 5.5 agent repeated it, although this section and its own memory notes held the rule: it started the build through `cmd.exe` from Git Bash, assuming `cmd.exe` was enough, but `cmd.exe` inherits Git Bash's `PATH`. The report stayed `RUNNING` with no `cl.exe` running, and `AdvCiv.log` ended in `FIND: '/C/$Recycle.Bin/...': Permission denied` lines.
  - A rule that agents must remember had failed twice in three days, so the Makefile now calls `%SystemRoot%\System32\find.exe` by its path, and [`makefile_windows_tools.py`](/.github/workflows/README.md#buildrepositorymakefile_windows_toolspy) fails on a bare call to any tool both Windows and Git ship.
    - The provenance line then counted 3 test objects correctly in a `cmd.exe` whose `PATH` began with Git's `find`.
  - [`build_dll.py`](/LLM_Helpers/README.md#build_dllpy) also takes Git's folders off `PATH` and sets up `vcvars32.bat`, so a terminal build from any shell is one command: `python LLM_Helpers/dll_builds/build_dll.py build`.
  - Starting from PowerShell remains the plain way; the Makefile fix only means a mistake there no longer stalls the build. See [KI#38.7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-38.7).

### Example build output

The examples retain completed VC2010 Express builds from 2026-10-12:

| Configuration | Full compiler output | Full build JSON |
| --- | --- | --- |
| Release | [IDE log](/_1_AdvCiv-SAS/Docs/examples/build_reports/AdvCiv_Release_example.log) | [Build report](/_1_AdvCiv-SAS/Docs/examples/build_reports/AdvCiv_Release_example.build.json) |
| Debug-opt | [IDE log](/_1_AdvCiv-SAS/Docs/examples/build_reports/AdvCiv_Debug-opt_example.log) | [Build report](/_1_AdvCiv-SAS/Docs/examples/build_reports/AdvCiv_Debug-opt_example.build.json) |

These complete examples retain Git/build context; local absolute repository paths are anonymized, source commit identifiers are mapped to rewritten Git history, and unavailable identifiers use `-`. Introductory copyright/purpose metadata is included in the JSON, while retaining recorded binary identities and build results.

The [Logging Inventory's failed-build excerpts](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#advcivlog-compiler-output-and-build-summaries) show a real VC2003 `C4701` rejection alongside SAS build-context and timing/result summaries, with selected companion JSON fields.

Each JSON hash identifies its corresponding build's DLL, including any recorded uncommitted source changes. The Debug-opt example is not eligible as a shipped Release DLL; the full logs are maintained documentation examples, not required files beside the shipped binary.

```text
Ended UTC: 2026-10-12T21:25:52.293Z; result: SUCCEEDED; exit code: 0; duration milliseconds: 105657
Distinct coded diagnostic lines: warnings=0; errors=0
```

## Install, test, and clean

A successful project build does not by itself install or test the DLL used by the mod.

1. Copy `CvGameCoreDLL\Project\Release\CvGameCoreDLL.dll` to [`Assets/CvGameCoreDLL.dll`](/Assets/CvGameCoreDLL.dll) if the new build should be installed.
   - Pre-build request/artifact evidence is embedded in the DLL automatically; no separate provenance file needs copying. The generated header stays in that configuration's temporary build folder.
2. Verify the copied file (for example, compare source/destination SHA-256 hashes).
3. Launch and test Civ4 as appropriate for the change.
4. After verifying the generated DLL and, when installing it, copying/verifying the installed DLL, the cleanup command below may remove the generated Release target. Keeping another target such as Debug-opt does not affect Release.
5. Before the next Release build, `temp_files/Release` must hold no files: the wrapper refuses a `BUILD` otherwise, so delete it or use `REBUILD`. Retained Debug-opt symbols may remain.

```powershell
cmd.exe /d /s /c 'call "C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\vcvars32.bat" >nul && set "TARGET=Release" && "C:\Program Files (x86)\Microsoft Visual Studio 10.0\VC\bin\nmake.exe" clean /NOLOGO'
```

## Retained Debug-opt crash symbols

Keep the successful `temp_files/Debug-opt` folder while its installed DLL may need crash analysis: the DLL records that folder's PDB path, so debuggers find the exact matching symbols there. Delete it before the next Debug-opt build, as above.

How to use those symbols, to read crash dumps and attach to a running game, and why breakpoints end the Steam game, is in the [DLL Debugging Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md), which these sections moved to on 2026-11-18.

## Dependency-scanner access violations

A 2026-10-20 Debug-opt build reproduced a source-layout-sensitive `fastdep.exe` access violation (`U1077` / `0xC0000005`) before `cl.exe` ran. The trigger was isolated to a redundant direct include in `CvGlobals.cpp` when its rationale was written as a trailing custom comment.

The bare include and the same rationale above the include both passed. The redundant include and two counterparts were removed because `CvGameCoreDLL.h` already supplied the declaration.

See [KI#38.5](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-38.5) for the verbatim failing build log, isolation evidence and successful post-fix build. If this recurs, isolate the failing translation unit and exact include/comment layout before replacing `fastdep.exe` or blaming later compiler stages.

## Transient legacy-compiler failures

During the 2026-08-14 verification, the first full attempt had a silent VC2003 `cl.exe` code-1 failure at unchanged `CyGlobalContextInterface4.cpp`. The exact correctly pathed one-file diagnostic target compiled immediately afterward.

Deleting the complete Release target and rerunning the full command then produced a successful DLL.

For a similarly unexplained compiler failure: use a narrow retry only for diagnosis, discard that configuration's partial intermediates, delete its target folder and retry the full build from scratch.

## Binding files at the debug-information limit

A Python binding file can reach VC2003's limit on a module's debug information, which fails the Debug-opt build with `fatal error C1067: compiler limit : debug information module size exceeded`, reported inside a system header such as `memory`.

- Example (2026-11-29): one more `.def` in `CyCityInterface1.cpp`, `calculateShownCorporationMaintenanceTimes100` for SASPilot's `corporations`, failed the build there; the same binding in `CyCityInterface2.cpp` built.
- That second file exists for this limit: kekm.34 and AdvCiv split it off to reduce the size of `CyCityInterface1.cpp`, and `CyPlayerInterface2.cpp` and the `CyGlobalContextInterface` files are split likewise.
- So add a new binding to the class's last numbered interface file, or start another one registered in `CvDLLPython.cpp`, rather than retrying the build.
- Example 2 (2026-12-02): `CyGameInterface.cpp` reached it at 371 `.def` calls. Its class was bound in one unnamed chain, so the chain now names it (`python::class_<CyGame> game("CyGame")`) and passes it on to `CyGamePythonInterface2` in `CyGameInterface2.cpp`; see [KI#38.8](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-38.8).
- The limit cannot be known before compiling: the types bound weigh more than the number of bindings, as `CyInfoInterface3.cpp` builds with 562 `.def` calls while `CyGameInterface.cpp` failed at 371.
  - So no file is capped in advance. The failure is loud, as C1067 stops the build with no DLL.
  - Since 2026-12-02 `build_with_report.ps1` names the file compiled just before it (`c1067Source` in the build report) and says where its bindings go.
