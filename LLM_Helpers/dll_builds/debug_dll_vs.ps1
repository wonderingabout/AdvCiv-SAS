# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Visual Studio's side of debug_dll.py vs: attach Visual Studio 2026 to a running Civ4, pause it, or stop at a breakpoint and step, then always detach; or start Civ4 under Visual Studio.
# <!-- custom: Added on 2026-12-02 from the scratchpad test that compared Visual Studio on the Steam and GOG games (README_DLL_Debugging.md, "The tests of 2026-12-02 on the GOG EXE").
# It runs in Windows PowerShell 5.1, as Marshal.GetActiveObject, which reaches Visual Studio's automation object, is missing from PowerShell 7. (Claude code Opus 5.5) -->
param([string]$Mode, [int]$TargetPid = 0, [string]$Function = "CvGame::update", [int]$Steps = 1, [int]$Seconds = 15, [string]$Exe = "", [string]$Mod = "AdvCiv-SAS")
$ErrorActionPreference = "Stop"
$devenv = "C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\devenv.exe"

function Get-Dte([int]$Wait) {
    for ($i = 0; $i -lt $Wait; $i++) {
        try { return [Runtime.InteropServices.Marshal]::GetActiveObject("VisualStudio.DTE.18.0") } catch { Start-Sleep -Seconds 1 }
    }
    # <!-- custom: On 2026-12-02 a Visual Studio started with /debugexe showed its "Sign in to Visual Studio" window and gave no automation object until its Close was pressed; signing in is the user's, so this only says so. (Claude code Opus 5.5) -->
    throw "no Visual Studio 2026 automation object; if Visual Studio shows its sign-in window, press Close there (no sign-in needed)"
}
function Test-Alive { [bool](Get-Process -Id $TargetPid -ErrorAction SilentlyContinue) }
function Get-Mode { [int]$dte.Debugger.CurrentMode }
function Wait-Mode([int]$Want, [int]$Secs) {
    for ($i = 0; $i -lt ($Secs * 4); $i++) {
        if (-not (Test-Alive)) { return "GONE" }
        if ((Get-Mode) -eq $Want) { return "OK" }
        Start-Sleep -Milliseconds 250
    }
    return "TIMEOUT"
}
function Get-Frames {
    try { ($dte.Debugger.CurrentThread.StackFrames | Select-Object -First 3 | ForEach-Object { $_.FunctionName }) -join " <- " } catch { "frames unavailable" }
}

if ($Mode -eq "launch") {
    # <!-- custom: Starting Civ4 inside Visual Studio failed on Steam on 2026-10-20 ("Application load error T:0000065432"); the GOG EXE, which has no Steam wrapper, started this way with SAS on 2026-12-02. (Claude code Opus 5.5) -->
    if (-not (Test-Path $Exe)) { throw "no EXE at $Exe" }
    if (Get-Process devenv -ErrorAction SilentlyContinue) { throw "close Visual Studio first, so this run's instance is the one automated" }
    # <!-- custom: The new game is the Civ4 that was not running before and whose EXE is the one started: Codex's review found the first Civ4 by name taken, which could be a Steam client already open. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
    $before = @(Get-CimInstance Win32_Process -Filter "Name='Civ4BeyondSword.exe'" | ForEach-Object { [int]$_.ProcessId })
    Start-Process $devenv -ArgumentList @("/debugexe", "`"$Exe`"", "`"mod=\$Mod`"")
    $dte = Get-Dte 90
    Start-Sleep -Seconds 5
    $dte.Debugger.Go($false)
    $game = $null
    for ($i = 0; $i -lt 90 -and -not $game; $i++) {
        Start-Sleep -Seconds 1
        $game = Get-CimInstance Win32_Process -Filter "Name='Civ4BeyondSword.exe'" | Where-Object { $before -notcontains [int]$_.ProcessId -and $_.ExecutablePath -and ([IO.Path]::GetFullPath($_.ExecutablePath) -eq [IO.Path]::GetFullPath($Exe)) } | Select-Object -First 1
    }
    if (-not $game) { throw "no new Civ4 from $Exe started under Visual Studio (mode $(Get-Mode))" }
    $debugged = @($dte.Debugger.DebuggedProcesses | Where-Object { [int]$_.ProcessID -eq [int]$game.ProcessId })
    if ($debugged.Count -ne 1) { throw "Civ4 $($game.ProcessId) started, but Visual Studio is not debugging it" }
    "STARTED pid $($game.ProcessId) under Visual Studio: $($game.CommandLine)"
    return
}

if ($TargetPid -le 0) { throw "pass -TargetPid" }
if (-not (Get-Process devenv -ErrorAction SilentlyContinue)) { Start-Process $devenv; "started Visual Studio" }
$dte = Get-Dte 90
if ((Get-Mode) -ne 1) { throw "Visual Studio is already debugging (mode $(Get-Mode)); detach it first" }
$target = @($dte.Debugger.LocalProcesses | Where-Object { [int]$_.ProcessID -eq $TargetPid })
if ($target.Count -ne 1) { throw "process $TargetPid is not in Visual Studio's process list" }
$target[0].Attach()
"attached $TargetPid"
Start-Sleep -Seconds 2
$ours = @()
$failed = $false
try {
    if ($Mode -eq "pause") {
        # <!-- custom: Retried for up to 10 s: right after attaching, Break was refused with "Unable to execute method at this time" on 2026-12-02, while 2 s later on another run it worked. (Claude code Opus 5.5) -->
        $paused = $false
        for ($i = 0; $i -lt 20 -and -not $paused; $i++) {
            try { $dte.Debugger.Break($false); $paused = $true } catch { Start-Sleep -Milliseconds 500 }
        }
        if (-not $paused) { "PAUSE REFUSED: Visual Studio would not pause the game within 10 s"; $script:pauseRefused = $true; return }
        # <!-- custom: A pause counts only once Visual Studio reports break mode: Break returning without an error did not prove it (Codex's review, 2026-12-02). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
        $state = Wait-Mode 2 10
        if ($state -ne "OK") { "PAUSE REFUSED: Break returned, but the game was not paused within 10 s ($state)"; $script:pauseRefused = $true; return }
        "pause: OK; $(Get-Frames)"
        $dte.Debugger.Go($false)
        Start-Sleep -Seconds 3
        "after resume: alive=$(Test-Alive)"
    }
    elseif ($Mode -eq "break") {
        # <!-- custom: Add returns a Breakpoints collection, so each of its items is kept; kept whole, the collection has no Delete and the cleanup failed (2026-12-02). (Claude code Opus 5.5) -->
        $added = $dte.Debugger.Breakpoints.Add($Function)
        for ($i = 1; $i -le $added.Count; $i++) { $ours += $added.Item($i) }
        $hit = Wait-Mode 2 $Seconds
        if ($hit -eq "OK") {
            "STOPPED in $(Get-Frames)"
            try { "at $($dte.ActiveDocument.FullName) line $($dte.ActiveDocument.Selection.CurrentLine)" } catch { "no source document open" }
            for ($i = 0; $i -lt $Steps; $i++) {
                $dte.Debugger.StepOver($true)
                "step $($i + 1): $(Wait-Mode 2 10), line $(try { $dte.ActiveDocument.Selection.CurrentLine } catch { '?' })"
            }
        }
        elseif ($hit -eq "GONE") { "GAME EXITED at the breakpoint without a stop, as on the Steam EXE" }
        else { "NO HIT within $Seconds s" }
    }
    else { throw "unknown mode $Mode" }
}
finally {
    # <!-- custom: Only the breakpoint this run added is deleted, and the game resumed, before Visual Studio detaches, so no int 3 or pause is left behind; debug_dll.py health checks the game afterward.
    # The first version deleted every breakpoint, the user's own among them, and printed "detached" without checking (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
    foreach ($bp in $ours) { try { $bp.Delete() } catch { "could not delete breakpoint $($bp.FunctionName): $_"; $failed = $true } }
    if ((Test-Alive) -and (Get-Mode) -eq 2) { try { $dte.Debugger.Go($false) } catch { $failed = $true } }
    if ((Get-Mode) -ne 1) { try { $dte.Debugger.DetachAll() } catch { "detach failed: $_" } }
    Start-Sleep -Seconds 2
    $still = @($dte.Debugger.DebuggedProcesses | Where-Object { [int]$_.ProcessID -eq $TargetPid })
    if ($still.Count -gt 0 -or $failed) {
        "UNSAFE: Visual Studio is still debugging $TargetPid or its cleanup failed; detach it in Visual Studio (Debug, Detach All) or close the game"
        exit 1
    }
    "detached; game alive=$(Test-Alive)"
    if ($script:pauseRefused) { exit 1 }
}
