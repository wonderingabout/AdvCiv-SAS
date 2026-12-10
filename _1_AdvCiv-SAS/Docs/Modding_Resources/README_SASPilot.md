# AdvCiv-SAS SASPilot Guide

How an AI/LLM helper reads and drives a running game from the command line, as JSON, instead of through screenshots and clicks: unit and city orders, research, end of turn, saves, autoplay, any XML info, and arbitrary Python run inside the game.

Built and tested by Claude Code Fable 5.2 on 2026-11-13, at the user's request for a way to pilot the active player digitally, as research projects did for StarCraft and Dota 2.

The mailbox idea comes from CIVAI, whose repository the user keeps at `C:\Users\PC\Downloads\civai-main`; the goal differs: CIVAI makes LLMs fair opponents behind fog of war, while SASPilot gives one agent full information and control of the active player, for AI research and for reproducing bugs and crashes.

Examples of its uses, as the user gave them on 2026-11-28:

- Strategy: playing the game through its data as a player does, with the commands and the [news](#news-since-the-last-reply) every reply carries.
- AI audit and improvement: playing against the AI to find its flaws, then logging, analyzing and improving it.
- UI tuning: testing the screens as a player clicks them, with [SASPilotUI](#screens-and-buttons-by-name-saspilotui).
- Several LLMs in one game, against each other in a tournament or together in co-op.
- Strategy comparisons between LLMs (the user's idea, later the same day): two agents, such as Claude Code and Codex, each play the same save on their own, then compare how their approaches differ and which did better, and review each other's strategy or a human's.
  - The play role with fog keeps both to what a player sees, and the [command log](#saspilotconsole) keeps each action with its reason, so the two games can be compared action by action afterwards.
  - A review needs no orders: the read commands, such as `cities`, `city detail=conditions`, `finance detail=sources`, `timeline` or `battles`, and the advisors and city screens opened by name, show a finished game, the agent's own or a human's, as a player would look through it.

The data commands, such as `info type=UNIT_WARRIOR`, read the game's API directly rather than through its screens, which only the UI commands open.

The video demos cover two stages of the playtest.

- Part 1 covers the early diplomacy playtest and agent review. Video link to add.
- Part 2 covers the longer live playtest and debugging session. Video link to add.

The SASPilot documents, split by what an agent looks for (2026-12-05, on Codex's (GPT-6.2-Sol) advice):

- This guide: how to start, play a turn, handle popups, drive the screens and test changes.
- The [command reference](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Commands.md): the command catalog, grouped by task, with field meanings and side effects; `SASPilotClient.py help` gives the running build's exact arguments.
- The [findings](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Findings.md): the screens tested on real games and what did not work, and why.
- [SASPilot Performance](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Performance.md): speed, the C++ versus Python question and the client's own cost.
- The [SASPilot playtests](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/README.md): every game played, newest first, with its purpose and outcome, and the state each left.

## Menu

[Quick start](#quick-start)\
[How it works](#how-it-works)\
&emsp;[Switching it on](#switching-it-on)\
&emsp;[At the main menu](#at-the-main-menu)\
&emsp;&emsp;[The screen shown](#the-screen-shown)\
&emsp;&emsp;[What the menu covers](#what-the-menu-covers)\
&emsp;&emsp;[A LAN game](#a-lan-game)\
&emsp;&emsp;[Actions in a network game](#actions-in-a-network-game)\
&emsp;[Changing commands while Civ4 runs](#changing-commands-while-civ4-runs)\
&emsp;[Why Python, and where the DLL comes in](#why-python-and-where-the-dll-comes-in)\
&emsp;[Screens' own figures](#screens-own-figures)\
[Working with it](#working-with-it)\
&emsp;[Why the game points things out](#why-the-game-points-things-out)\
&emsp;[SASPilotConsole](#saspilotconsole)\
&emsp;[Watching a person play](#watching-a-person-play)\
&emsp;[Running Python in the game](#running-python-in-the-game)\
&emsp;[Testing a limit live](#testing-a-limit-live)\
&emsp;[Testing a layout live](#testing-a-layout-live)\
&emsp;[News since the last reply](#news-since-the-last-reply)\
&emsp;[Using it from a script](#using-it-from-a-script)\
&emsp;[Helper scripts](#helper-scripts)\
&emsp;[Replaying commands](#replaying-commands)\
[Popups](#popups)\
[Screens and buttons by name (SASPilotUI)](#screens-and-buttons-by-name-saspilotui)\
&emsp;[Screenshots for the docs](#screenshots-for-the-docs)\
&emsp;[The widget recorder](#the-widget-recorder)\
&emsp;[What a press sends](#what-a-press-sends)\
&emsp;[What the recorder costs](#what-the-recorder-costs)\
&emsp;[The main interface and the city screen](#the-main-interface-and-the-city-screen)\
&emsp;[What stays the EXE's, and what covers it](#what-stays-the-exes-and-what-covers-it)\
&emsp;[SASPilotUI limits](#saspilotui-limits)\
[Loading a save](#loading-a-save)\
[Limits](#limits)

## Quick start

Run these from `SASPilot/`. `start` launches Civ4 with SASPilot on and returns once the first turn waits for orders; every other command talks to that client. How SASPilot sits among the other tools that start and drive Civ4 is in the Game Runs Guide's [Ways to start and drive Civ4](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#ways-to-start-and-drive-civ4).

First name yourself, an agent with its exact model and a person by name, as every command is refused without it (see [SASPilotConsole](#saspilotconsole)):

```bash
export SAS_PILOT_OPERATOR="Claude Code Opus 5.5"
```

```bash
python SASPilotClient.py start --map Pangaea --world-size WORLDSIZE_SMALL --fixed-seeds
```

```bash
python SASPilotClient.py todo
```

```bash
python SASPilotClient.py mission unit=8192 mission=MISSION_FOUND
```

```bash
python SASPilotClient.py produce city=Carthage item=UNIT_WARRIOR
```

```bash
python SASPilotClient.py research tech=TECH_MINING
```

```bash
python SASPilotClient.py move unit=16385 x=40 y=28
```

```bash
python SASPilotClient.py endturn
```

```bash
python SASPilotClient.py close reason="dll: a new build to test"
```

- `SASPilotClient.py help` lists every command with its arguments, straight from the running game.
- `close` needs a reason, which the command log keeps, as restarting Civ4 is usually unnecessary and wasteful (the user's idea, 2026-12-03).
  - Another save (`start --save`), the resolution (`resolution size=`), the diplomacy screen's look and SASPilot's own files change in the running game, and `py` runs new code in it.
  - To try an `Assets` Python change, copy the file outside `Assets`, edit the copy and swap its functions in with `swap file=<copy>`; only the finished change then needs Civ4 closed, to save it under `Assets`.
  - A theme, an XML edit and a new DLL do need a restart.
  - If a setting often makes you restart, such as a font size, consider adding it to the [live define overrides](/README.md#live-define-overrides).
- `start` first lists the recommended settings for agent runs with their values, `ok` or `WARN`, warning of any not set, such as the Dawn of Man screen or a tech splash, which make the window wait on a Continue button, SASGameRecord off, or in `CivilizationIV.ini` logging, crash dumps, windowed mode or shown Python errors off, or fewer than 100 autosaves kept; `SASPilotClient.py check` prints the same list alone.
  - The autosaves since the first try-to-win playtest (2026-12-05), when Civ4 had kept only its newest 5 and the user could not reload the turns before 65 to review them; see the [Quick Install and Setup Guide](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#game-options).
  - The values are the development ones from [`toggle_dev_diagnostics.py`](/LLM_Helpers/diagnostics/toggle_dev_diagnostics.py), read from the working tree, which may differ from the committed values players get (the user's suggestion, 2026-11-14).
  - Example (2026-12-10): a game started with the development values off, as after a branch switch, which leaves them in the branch it came from, so the console's game banner warned of 16:

    ```text
    08:05:06.299 === game new: new game (map Pangaea, turn 0) ===
        settings: 22 recommended, 16 not set: SAS_RUNTIME_SCREENSHOT_WATCH_ON=0 (recommended 1), SAS_RUNTIME_SOURCE_WATCH_ON=0
            (recommended 1), SAS_RUNTIME_STATUS_ON=0 (recommended 1), SAS_SGR_CHAT_ALL_TEXT_ON=0 (recommended 1),
            SAS_SGR_CHAT_DIRECT_TEXT_ON=0 (recommended 1), SAS_SGR_CHAT_TEAM_TEXT_ON=0 (recommended 1), SAS_SGR_LOG=0
            (recommended 3), SAS_SGR_LOG_ON=0 (recommended 1), SAS_SGR_MAP_ANNOTATION_TEXT_ON=0 (recommended 1),
            SAS_UI_DAWN_OF_MAN_ON=1 (recommended 0), SAS_UI_ERA_MOVIE_ON=1 (recommended 0), SAS_UI_PROJECT_MOVIE_ON=1
            (recommended 0), SAS_UI_RELIGION_MOVIE_ON=1 (recommended 0), SAS_UI_TECH_SPLASH_ON=1 (recommended 0),
            SAS_UI_TOP_CIVS_ON=1 (recommended 0), SAS_UI_WONDER_MOVIE_ON=1 (recommended 0)
    ```

    - The warning mattered at once: the Dawn of Man screen stayed open, and `contact line=` answered `contacted` while `diplo` read the diplomacy screen as closed, until `closescreens` closed the Dawn of Man screen and the queued screen opened.
    - `toggle_dev_diagnostics.py on` sets them back, with Civ4 closed.
- Arguments are `key=value`; a value is read as JSON when it parses (`x=12`, `append=true`, `args=[3]`) and as a string otherwise (`item=UNIT_WARRIOR`).
- `--compact` prints one line of JSON; `--pid` picks a client when several are piloted; `--timeout` changes the 60 s wait for a reply.
- `--timing` prints a request's `roundTripMs` and `gameMs` on stderr, and `bench <command> [key=value...] --count N` sends the same request N times and summarizes both; see [What was measured](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Performance.md).
- `start --save <file>` loads a save instead of a new game: a full path, a bare name from `Saves/single`, or a path under `Saves` such as `single/auto/<name>`, the extension optional; `start --multiple` runs beside other clients, as in the [Game Runs Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#two-clients-at-once).
  - With one client already open, `start --save` loads the save in it, as `menu path=` does, in seconds rather than a relaunch's minute; `--role` and `--fog` are applied before the load, and a client locked to another role is refused (2026-11-28, the user's remark that relaunching only to load a save was wasteful).
    - If that client dies during the load, as leaving a Huge late game has ([KI#1084](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1084)), a fresh Civ4 loads the save instead; a crash that leaves its error dialog open keeps the process alive, so that one still needs closing by hand.
- The run above is the sequence tested on 2026-11-13: the Settler founded Carthage, the queue and research were set, the warrior walked to its target over two turns, and 22 turns were ended in a row.

`start` lays out SASPilotConsole beside the game as soon as it is ready, and any later command reopens it if it was closed; every client has one while `SAS_PILOT_CONSOLE_ON` in [`SASSessionTunables.py`](/Assets/Python/SASSessionTunables.py) is 1, as it ships.

- It replaced the `SAS_PILOT_WATCH=0` environment variable on 2026-11-27: meant for automated tests, it was set by hand in interactive tests twice, the last time by Codex eleven times past its warning, so the user found no console.
  - A 0 in the file shows in `git status` and fails [`hands_free_defaults.py`](/.github/workflows/README.md#buildruntimehands_free_defaultspy) in a commit, while an environment variable showed nowhere.

When the user watches you play, keep the camera on your orders too (see [SASPilotConsole](#saspilotconsole)):

```bash
python SASPilotClient.py start --save <save> --fog
```

```bash
python SASPilotClient.py look follow=1
```

- Give the reason for each action with `note="..."`, which the console shows as `why:`. For two clients, start them with `--watch-slots 2 --watch-slot 1` and `--watch-slot 2`; for a client already running, `SASPilotConsole.py --window --pid <pid>` does the same. `layout preset=gathered` or `preset=split` lays them out for watching (see [SASPilotConsole](#saspilotconsole)).
- Close the console window when done; the log stays in `Logs/` for review.

## How it works

- [`SASPilot.py`](/Assets/Python/SASPilot.py), in the game, is a small loader hooked to the `gameUpdate` event beside the autoplay request in `AIAutoPlay.py`, to screen updates in `CvScreensInterface.update`, which come every frame (see [Speed](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Performance.md#speed)), and at the main menu to a DLL timer (see [At the main menu](#at-the-main-menu)).
- Each client has a mailbox folder, `SASPilot/<process ID>` beside `CivilizationIV.ini` in `Documents/My Games/beyond the sword`, so several clients can be piloted at once; see [KI#1081](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1081) for why our files are named by process.
- [`SASPilotClient.py`](/SASPilot/SASPilotClient.py) writes a request as `req_<id>.json`, whole and then renamed into place. On its next frame the game claims it by renaming it `run_<id>.json`, runs it and writes `rep_<id>.json` the same way: `{"id", "ok", "result" or "error" and "traceback", "gameTurn", "gameMs", "tick"}`, where `tick` names the event that served it.
  - On a timeout the client deletes its `req_` if it is still there, so the command never runs; a `run_` means the game took it, so the error says to check the game's state before retrying.
  - While it waits for a turn, as `start`, `load` and `endturn` do, the client also stops at once on a failure dialog the runtime exit observer recorded in `SASRuntimeExit_<start>_<pid>.json`, naming its kind and what the game was doing (2026-11-29).
    - A client stuck on such a dialog is still alive, so the wait had checked only the process and waited out its timeout: loading an older SAS48 save raised a Microsoft Visual C++ Runtime Error during `LOADING_SAVE`, which the observer recorded within a second, while `start` waited on and the user saw the dialog first. `run_autoplay.py` already stopped on one, as `FAILURE_DIALOG`.
  - It also stops when the game has not answered for 8 seconds and `PythonErr.log` has new errors, and names them: the game is then usually behind its Python error popup.
    - Example (2026-12-04): a new game asked for the map script `C2C_Arboria`, which `CivilizationIV.ini` still named after a Caveman2Cosmos game. Each missing call showed another popup, while `start` waited for minutes and the user saw the errors first. `start` now also checks that the map script exists, and takes Pangaea when the INI's does not.
  - The game reads a request before claiming it (2026-11-27). The first claim renamed and then read, so a read failing for a moment left the request under `run_`, which the game never looks at again, and the client waited out its timeout; Codex (GPT-6.2-Sol) met it in the late-game Sevopedia sweep on the Hammurabi T403 save and swapped the order, with a test that locks the request for one tick.
- The commands themselves are in [`SASPilotCore.py`](/SASPilot/game/SASPilotCore.py), which the loader reads from disk; it is Python 2.4, run inside Civ4.
- Commands see everything, without fog of war, and orders are applied directly to the game objects, as a human's are in single player. In a network game some are sent to the other players instead and some refused; see [Actions in a network game](#actions-in-a-network-game).
- Python 2.4 has no `json` module, so the command file carries its own small writer and reader.

### Switching it on

- It is off for players. `SASPilotClient.py start` switches it on for its own process by adding an `[SASPilot]` section with `On = 1` to the per-run INI it passes with `ini=`, as the autoplay runner does with `[SASAutoplay]`.
- `SAS_PILOT_ON` in `GlobalDefines_advciv_sas.xml` switches it on for every launch, for example to pilot a game the user started by hand. Keep it at `0` in commits.
- `SASPilotClient.py attach` joins a Civ4 started without SASPilot, in a game or at the main menu, such as the user's own, without restarting it, as a debugger attaches to a process (the user's idea, 2026-12-04).
  - Why: a game can hold rare evidence, such as a bug that is hard to reproduce, which a restart would lose. It also lets an agent catch up with the game the user is playing, or take it over.
  - It writes a file named by the process ID, which Civ4 looks for every few seconds while SASPilot is off. SASPilot then runs, with its console open, until Civ4 closes or `SASPilotClient.py detach`, after which it goes on without it and can be attached to again.
  - The command log and the console say `attached to a Civ4 already running`, where a game SASPilot started shows its save or `new game`.
  - Popups stay in the window, as a person may be playing; `popups held=1` holds them. Orders are applied to that game, so only read unless asked to play.
  - The advisor, minimap and scoreboard buttons are known by name only once a game loads after it, as the game creates them then; `uiopen` opens the screens meanwhile.
- `start` and `attach` place the game and its console side by side.
  - Before 2026-12-04 the game could cover its console until `SASPilotClient.py layout` was run.
  - `SAS_PILOT_PLACE_WINDOWS_ON = 0` in [SASSessionTunables.py](/Assets/Python/SASSessionTunables.py) leaves both where they are, for a game filling its screen or windows arranged by hand; `layout` still places them.
- A Python error while Civ4 loads shows as a series of Windows dialogs, one per line of the error. `start` reads and closes them and reports the whole error; see [its log](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#pythonerrlog-during-loading).
  - It also compiles the mod's Python first, where Python 2.4 is installed, and does not launch on a syntax error.
- When off, the cost is one comparison per frame and the look for that file.
- When on, anyone who can write to the mailbox folder can run Python inside the game, which is the point of the tool; it is a local folder of the user's own account.

### At the main menu

Since 2026-12-01 SASPilot answers at the main menu too, where nothing called it before: no game update runs there, and agents skipped the menu, starting games from a per-run INI or a save.

- `SASPilotClient.py start --menu` launches Civ4 to the main menu and returns its `ping`, which says `"inMainMenu": true`. There SASPilot serves `ping`, `help`, `role`, `fog`, `pyerrors`, `py`, `setup`, `halloffame`, `options`, `option`, `resolution` and the catalog's `types`, `pedia` and `info`, which need only the XML; any other command is refused with that list. `--role` and `--fog` apply there as in a game.
- How: a timer the DLL sets on the menu's thread (`armSASPilotMenuTimer` in [CvGameCoreUtils.cpp](/CvGameCoreDLL/CvGameCoreUtils.cpp)), armed when the EXE asks for the menu scene, calls `SASPilot.onMenuTick` through `CvScreensInterface.onSASPilotMenuTick` while no game is set up or loading.
  - The EXE finds only `EntryPoints` modules by name, so the first call, to `SASPilot` itself, failed with "Can't find module SASPilot".
  - BUG finds the mod folder only once a game is final-initialised, so the loader takes it from the DLL's `ModName`, as the live define bridge does.
  - When SASPilot is off, a tick only looks for an `attach` now and then; until 2026-12-04 the first one stopped the timer for the process. `SAS_PILOT_MENU_TICK_MS` (100) and `SAS_PILOT_MENU_PY_WAIT_MS` set its pace and how long it waits for the game's Python.
  - Codex's design review shaped it: no Python is called from the scene getter, a tick never runs inside another, and SASRuntimeStatus's message hooks stay observation-only.
  - Its first review found that a request opening a screen could yield to that screen's update, which then served the next request before the first had replied; one guard now covers every hook. The UI hooks and the popup hold wait for a ready game, not just for the menu to be gone.
- A Python screen opened at the menu works: `py "import CvScreensInterface; CvScreensInterface.pediaShow()"` opened the Sevopedia, and SASPilot kept answering through its screen updates. The `ui*` commands wait for a game, as they read the main interface.
- No save loads from the menu in place: `CyInterface().exitingToMainMenu(path)`, which loads a save when leaving a game, did nothing there with either flag, so `menu path=` is refused. `start --save` closes a client sitting at the menu and launches the save instead, carrying its role and fog to the new client, as a load in place keeps them.
  - Later the same day the menu's own Load Game dialog did it: its file list selected the newest save with a posted click and OK loaded it, and the save's name posted as typed characters into the file name box loaded that save, a Large turn-89 game, in the same client. Typing there with real keys had failed on 2026-11-11.
  - So `SASPilotClient.py menuload SAVE` walks to the dialog, types the name and presses OK, and `start --save` does the same with a client at the menu whose screen is known, keeping the client and its role and fog; the dialog opens on `Saves/single`, so a save elsewhere still relaunched, until the update below.
  - Codex's review found two gaps: that path loaded before applying `--role` and `--fog`, so a client in `all` took a `--role play --fog` request in full view, and a walk already at the dialog took no step and so none of `menugo`'s checks.
    - Role and fog are now applied first, as when reusing a client in a game, and `menuload` checks the menu shows and resolves its points through the window-size check before typing.
  - Update (2026-12-03): the user asked whether a save in another folder, such as `auto`, could be loaded, and a folder's saves listed and picked without typing a name.
    - A full path typed into the file name box loads a save from any folder: the autosave in `Saves\single\auto` loaded at its turn 403, and a copy of a Huge Highlands save in an agent's scratch folder, outside `My Games`, loaded as Highlands at turn 0. The UI map's older note that typing a path did not work is corrected; a full path had likely not been tried.
    - So `menuload` types the full path, and `start --save` reuses a client at the menu for a save in any folder, where it relaunched for one outside `Saves/single`.
    - The folder tree is not clicked: it lists all of `My Games`, so its rows depend on the user's folders, and it opened scrolled differently twice in a row.
    - `SASPilotClient.py saves folder=auto` lists a folder's saves newest first, as the dialog does by default, with a row each, and needs no client; `folder=` takes `single`, `auto`, `multi`, `hotseat`, `pbem`, `pitboss`, a path under `Saves` or an absolute one, and `match=` filters by name. `menuload folder=auto row=0` then loads the newest autosave without its name being typed by the agent.
      - The rows come from the disk, as the dialog draws its names in the EXE, out of SASPilot's reach; its first three rows matched the list's. Equal times are ordered by name, which the dialog may not do, so `menuload` types the row's path rather than clicking the row.
      - In a game the same list serves `menu path=`, which loads any path already.
    - The file name box keeps its text: a row clicked before `menuload` left its name there and the path was typed after it, so the game answered "The specified file does not exist" (the user spotted it in a screenshot). `menuload` now clears the box first; Enter did not close that warning, its OK did.
    - The user asked for a way through the game's API rather than the dialog. The EXE offers the DLL `LoadGame()`, which opens this dialog, and `QuickLoad()`, whose path is the save folder, the `QUICKSAVE` define and the extension; see the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#found-while-driving-the-game-with-saspilot).
      - So a load by path can go through the define: `gc.setDefineSTRING("QUICKSAVE", "..\\auto\\AutoSave_Initial_AD-2178")` then `CyGame().doControl(ControlTypes.CONTROL_QUICK_LOAD)` loaded that autosave in a game, with no click; the base is `Saves\single\quick`, as `auto\...` did nothing. In a windowed client AdvCiv's advc.003d branch, which loads the fixed quick-save file through `exitingToMainMenu` in fullscreen, is skipped.
      - At the main menu the same call loaded nothing with either base, and `canDoControl` lets it through, so the EXE's loader likely returns early there; it begins by testing state flags. A load at the menu without the dialog would so need an EXE patch, which was not tried. In a game, `menu path=` already loads any path, so the define route adds nothing there.
    - A posted mouse wheel scrolled the dialog's file list 3 rows on its first two notches, then six more notches did nothing, while the user's real wheel kept working; so Civ4 likely reads the wheel partly from the real input, and `post_wheel` in `desktop_windows.py` stays a probe, not a way to reach rows past the screen.
- Leaving a game with `menu` returns to the menu, where the menu ticks resume.
- The Custom Game screen's choices live in the DLL's setup data, which Python reads at the menu: the map script and its own options, size, climate, sea level, era, speed, options, and each player slot's civilization, leader (-1 for Random), team and difficulty. One getter, a slot's `getName`, raised a C++ exception there.
- Writing works underneath the screen, which does not follow: with Custom Game open, `CyGame().setOption` turned No Barbarians on, the DLL read it back, the checkbox stayed empty, and the game Launch started had No Barbarians.
  - A click writes the same data at once: ticking No Barbarians by hand read `true` through `CyGame().isOption` before Launch, unticking it `false`. The DLL's setup data is so the one source that clicks, Python and Launch share.
  - That game, started from the menu's own Launch button, had its popups held from the first turn, through the hold deferred from the menu.
  - Codex's plan review set the order: read the setup first, probe one write and check it three ways (readback, checkbox, launched game), and add setters only once a write is known to hold.
- Where the setup is kept: Launch writes it into the INI Civ4 runs with, and opening Custom Game reads it back from there, overwriting the DLL's data. So a write made underneath the screen holds only until Custom Game is opened again, and Launch must follow it on the same visit.
  - Found when a written Small, Classical, Quick setup came back after leaving and reopening Custom Game, although Huge, Ancient and Normal had been written meanwhile; the per-run INI held the launched setup (`WorldSize = WORLDSIZE_SMALL`, `Era = ERA_CLASSICAL`, `GameSpeed = GAMESPEED_QUICK`).
  - This corrects the first reading, that No Barbarians showed ticked in the next Custom Game because the screen drew a write once built again: Launch had written it into that INI.
  - A client `SASPilotClient.py start` launched runs with its own copy, `SASPilot_<time>_<pid>.ini`, so these probes never touched the user's `CivilizationIV.ini`, which still held Huge, Ancient and Normal.
- `setup` gives that setup in one reply, each value beside the values it may take, so an agent reads the Custom Game screen without a `py` probe per value; `part=` gives one part: world, options, victories, players or civilizations.
  - It writes the setup through bindings to the DLL's own setters (`CyGame.setSASPilotSetupWorld`, `setSASPilotSetupVictory`, `setSASPilotSetupMapOption`, `setSASPilotSetupSlot`), each refused once a game is set up: `worldsize=`, `climate=`, `sealevel=`, `era=`, `speed=`; `option=` or `victory=` with `on=`; `mapoption=` with `value=`; `player=` with `civ=`, `leader=` (RANDOM for Random), `team=` and `handicap=`.
  - Tested: Small, Classical, Quick and Rome with Augustus for slot 0 were written with Custom Game open, and the game Launch started had each of them.
  - The slots are not resized with the map: that game had the 16 players of the Huge setup on a Small map, as only the screen's size dropdown sets the slot count. Each slot's status, open, computer, closed or taken, comes from `CyGame.getSASPilotSlotStatus`, so an agent can see it.
  - `player=` with `status=computer` or `status=closed` opens or closes a slot through `CyGame.setSASPilotSetupSlotStatus`, as the screen's player rows do, so the number of rivals no longer needs the size dropdown. Tested: on a Huge setup of 16 players, Small with slots 5 to 15 closed and slot 16 opened launched a Small game with the human and five computer players, the game numbering them 0 to 5.
  - The human's slot is refused, and so is any status write while no slot is the human's: back at the menu from a game, none is until Custom Game is opened, and closing slot 0 then went through, although opening Custom Game dropped it again.
  - The map script's own options come with their names, their values' text and each choice by index, read from the map script as `settings` does in a game; the game keeps only the indices, so they stay bare, with the reason, where the script cannot be imported.
  - Every value is parsed and checked before the first write, a map option's value against the script's own choices, and the DLL's setters refuse an index out of range too: Codex's review found `option=... mapoption=0 value=bogus` changing the option before failing, and a value past the choices reaching a script such as Global Highlands, which indexes a list with it.
    - Tested: `value=9` for Pangaea's four-choice Shoreline and `value=bogus` were each refused with No Barbarians in the same request, which stayed off; writing Mali with Mansa Musa to slot 1 changed that slot only.
  - A slot's civilization and leader are checked as the screen offers them, a value not written carried over: a civilization its player may take (playable for the human, AI-playable for a computer) and, without Unrestricted Leaders, one of its leaders. Codex's second review found ranges alone checked; tested: `CIVILIZATION_BARBARIAN` and Rome with Mansa Musa were refused, Rome with Augustus written.
  - A map script whose option callbacks raise leaves that option bare with `namesError`, rather than failing a reply whose writes were made (the same review).
  - A slot's leader is written with the plain setter, for that slot only: the screen's own setter, used first, re-randomizes every slot's civilization and leader once it takes the last random leader while an earlier game's random-choice flags still say so (advc.191; Codex's review).
  - It answers at the main menu only, as in a game its writes would change the rules in play.
  - Since 2026-12-02 `setup` also sets the three things it lacked, so a Custom Game needs no click but Launch (the user's list: names, an SAS48 game filled with players, who is on whose team):
    - Each slot's four names, as the Simple Game's Your Details screen shows them: `player=` with `leadername=`, `civdesc=`, `civshort=` and `civadj=`, read back as `leaderName`, `civDescription`, `civShortDesc` and `civAdjective` for every slot not closed.
      - Python could neither read nor write them, as a slot's `getName` raised a C++ exception at the menu, so two DLL bindings read and write the setup's own names (`CyGame.getSASPilotSetupSlotName` and `setSASPilotSetupSlotName`).
      - Those two bindings were one too many for `CyGameInterface.cpp`, which failed the Debug-opt build with C1067, so CyGame's bindings continue in `CyGameInterface2.cpp` ([KI#38.8](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-38.8)).
    - `fill=` the number of players, the human included, or `fill=default` for the world size's own, the new size's when `worldsize=` is in the same request: the lowest-numbered slots other than the human's become computer players and the rest close, as the size dropdown does. Before, a full SAS48 setup took 47 `status=computer` requests or the dropdown's real click.
    - `teams=` every slot's team in one request from slot 0, such as `teams=0,0,1,1` or `teams=[0,0,1,1]`.
    - Tested on GOG: with Custom Game open, `worldsize=WORLDSIZE_SAS48 fill=default teams=` (24 slots on team 0, 24 on team 1) and slot 0's four names, then `custom_game.launch`, started a Pangaea game with 48 players alive on two teams, slot 0 named as written.
    - On the Simple Game, names written on the Civilization step showed in Your Details' four fields, survived its OK and named the started BTG_Cross game's leader and civilization.
    - Refused: `fill=` with Custom Game not open (no human slot), a fill past 48, a name without `player=`, an empty name and a team past 47.
    - `slots=` writes several slots in one request, a JSON list of objects, each with `player` and the keys `player=` takes, such as `slots=[{"player":1,"civ":"CIVILIZATION_CHINA","leader":"LEADER_JUSTINIAN","handicap":"HANDICAP_DEITY","team":1}]`; before, each slot took its own request, up to 47 for a custom SAS48 setup.
      - Every entry is checked before any is written, so one bad entry leaves the setup as it was: a Barbarian civilization, a slot listed twice, an unknown key or the human's slot closed were each refused with slot 1's earlier entry unwritten.
      - Tested: on SAS24 with Unrestricted Leaders turned on in the same request, Justinian leading China at Deity on team 1, Rome at Settler on team 1 named "Batch Test", slot 5 closed and slot 7 at Immortal on its own team; the launched game had each of them.
      - The launched game numbers its players and teams again from 0, closed slots left out: slot 7 became player 6, and its team 2 became team 5, still alone, while slots 1 and 2 shared a team as written. So a slot's number in `setup` is not its player number in the game.
  - Since 2026-12-05 `setup mapscript=Pangaea` sets the map script too, through the DLL's `CyGame.setSASPilotSetupMapScript`, as Python could only read it: in the first try-to-win playtest Custom Game kept `aDebugMap` from an earlier game, and `start --map` did not change it, as Custom Game does not take the map from the per-run INI.
    - The script is imported first, as the game imports it, so a name without a script is refused before any write; `mapoption=` goes in a later request, as its choices are the new script's.
- The screen's own controls can set what the DLL writes cannot, such as the slot count with the map size: [`set_dropdown.py`](/LLM_Helpers/README.md#civ4_ui_mapjson-capture_dropdownspy-and-set_dropdownpy) chose Huge, Ancient and Normal by name, and the screen showed 16 slots again; it clicks for real, so it moves the pointer.
  - Since 2026-12-02 `setup fill=` sets the slot count without it, as above.
- The menu reads like a command line through the client: `menutree` gives the UI map ([`civ4_ui_map.json`](/LLM_Helpers/game_runs/ui_maps/civ4_ui_map.json)) as one nested tree from the main menu, each control under its screen and the screen it opens under it, or one screen's controls with `screen=`, and `menugo SCREEN.CONTROL` clicks one by name, then answers with what SASPilot can check, the menu or a game, and on reaching Custom Game the whole setup, so no separate ping or screenshot is needed.
  - `menugo` clicks only the menu's own screens, those the map's links reach from the main menu, and only while SASPilot says the menu shows; the map also holds in-game screens (Codex's review).
  - Its clicks are window messages posted to the game window (`desktop_windows.post_click`, or `click --post`), which move neither the user's pointer nor the foreground: a real click refused twice while the user moved the mouse, and a posted one then opened Advanced and its Options screen with the user still working (2026-12-01).
  - Keys posted the same way reach the menu too: one Down moved the highlight from Single Player to Multiplayer. Arrows and Enter would pick an item by its place in the list at any window size, where clicks need the map measured at one size; `menugo` uses clicks only.
    - The Game Runs Guide's [keyboard notes](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#screenshots-and-clicks) cover real key presses, which need Civ4 in front, and `resolution` answers the keep dialog with one only while the dialog shows, as Enter also ends the turn.
  - The screen shown is read from the EXE's memory where its table is known, since 2026-12-02; see [The screen shown](#the-screen-shown). `menugo` refuses a control of another screen than the one shown, whose point would land on something else.
    - Without the table, such as for an EXE it does not know, the screen is inferred from the map's links, as before: `start --menu` starts that record at the main menu, a click forgets it until the check after it passes, and `menutree at=SCREEN` sets it after moving through the menu by hand.
  - Tested: Custom Game, back to Single Player, back to the main menu, then Single Player and Custom Game again, each answer naming the screen; a control of the main menu was refused from Custom Game.
  - `menugo to=SCREEN` clicks the whole way from the screen last reached, the shortest route over the map's links, each step checked as one `menugo`: `to=hall_of_fame`, `to=sevopedia` and `to=custom_game` each arrived from the main menu.
- A choice on a setup screen answers with what it changed in the setup, as the Simple Game writes the DLL's setup data at each click, as Custom Game does: choosing the Greek Empire answered `slots[0].civilization` from Rome to Greece and `slots[0].leader` from Augustus to Alexander,, and choosing the second leader portrait answered Alexander to Pericles. Before, a choice answered only that a click was sent.
  - The first test found that a choice, a control leading nowhere, erased the screen record without writing it back, so the next click went unchecked; it is written back now.
- The controls that start a game carry `starts` in the map, Custom Game's Launch, the Simple Game's last OK and a scenario's last OK, and `menugo` on one waits for the new game's first active turn, then marks the new game in the command log, as `menuload` does for a save; while mapping they had been left alone.
  - Tested: the Simple Game's six steps by name (Pangaea, Temperate, Small, Natural, Greece with Pericles, Noble, Quick) started a turn-0 game with each choice, in 2 seconds on Small. Then `menu`, `to=custom_game`, `setup` writing Classical, Turbo and Korea, and `custom_game.launch` started a turn-25 Classical game as Korea; `start` with a map keeps using the per-run INI.
  - One of the two Launch tests answered with text that was not JSON, while the game had started and its marker was logged; the repeat answered JSON, and what the first printed was not kept.
- `halloffame` gives the Hall of Fame's finished games, read through the screen's own collector (`collectReplayRow` in [CvHallOfFameScreen.py](/Assets/Python/Screens/CvHallOfFameScreen.py)), which the table now draws from too: leader, civilization, scores, final date, won and the win type, handicap, size, era and speed, as XML types. Five games read at the menu matched the table, which showed them unchanged.
- The Sevopedia opened from the menu shows the same entries `pedia`, `info` and `types` read there, so it needs no command of its own.
- A command that needs a game, such as `uiopen`, is refused at the menu with what the menu offers instead: `menugo to=sevopedia` or `to=custom_game`, `setup` and `menugo custom_game.launch` for a new game, `pediapage` and `pediasearch` for the Sevopedia, and `menu` in a game to come back.
  - Example (2026-12-10): read as limits, "needs a game" and `help`'s "unknown command 'uiopen'" led Claude Code Opus 5.5 to start a game just to open the Sevopedia, and once to close and relaunch Civ4 for a new Advanced Start game, both of which the menu does in the same client; the refusal now says so, and so does `close`'s note.
- Since 2026-12-02 `options` and `option` work at the menu too, for the settings of the Options screen that Advanced opens there:
  - `options` lists the player, graphic and profile settings; a player option's `value`, the game's flag, is null there, as no game is set up, and `configured` is the profile's.
  - `option name=player:...` is sent as the Game tab's checkbox sends it, which at the menu writes the profile at once: Advisor Pop-Ups sent off read off right after, and was sent back on. Before, it was refused for want of an active player.
    - Only with no player at all: a LAN Staging Room is served as the menu too but has an active player, where the message was not checked, so it is treated as in a game there (Codex's review).
  - `resolution` reads and switches the screen mode as the Graphics tab does: 2560 x 1440 and back to 1920 x 1080 at the menu, each kept through the EXE's "keep this resolution?" dialog, with the Options screen still up after.
  - BUG's options are not there: BUG reads them only once a game is set up (`BugInit.init` waits for `CyGame().isFinalInitialized()`), so at the menu the Options screen's Controls tab has no BUG Menu button at all, which is why the earlier walk's click there opened nothing, and `option name=bug:...` says so. In a game, `options`, `option` and `uioptions` cover them.
    - That holds at a fresh start: BUG initializes once, so after a game its options stay loaded at the menu, which was not tested (Codex's review). A web search found nothing on BUG's options at the main menu either way.

#### The screen shown

Since 2026-12-02 `menugo`, `menugo to=`, `menutree` and the new `menuscreen` read which menu screen shows from the EXE's memory, rather than inferring it from the map's links. The read changes nothing in the game.

- How: the EXE keeps the setup screen it shows in one global, and each screen class has its own vtable, the first 4 bytes of the screen's object.
  - Walking every menu screen on the GOG and the Steam game recorded each build's vtables in [`civ4_menu_screens.json`](/LLM_Helpers/game_runs/ui_maps/civ4_menu_screens.json), beside the UI map; the build is the one whose table names the vtable found.
  - The addresses and how they were found are in the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#main-menu-screens-in-memory).
- Why: the inference went wrong twice the same day, while testing [KI#106](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-106).
  - Fractal, which has no visible map option, skips the option step, while `menugo` reported the option screen.
  - A map with several option screens desynced the record, so each OK there needed `menutree at=simple_game_3_map_option` first.
- What it does now:
  - Each click is checked against the screen read before it, and a control leading on waits up to 5 s for the EXE's screen object to be replaced. An option screen's OK builds a new object of the same class for the next option, so the object, not the vtable, shows the step was taken.
  - `menugo to=SCREEN` plans its way again from the screen read after each step, up to 64 steps: on an option screen it repeats OK until the next step shows, so a map's number of options need not be known, and a map with none skips them.
  - On option screens, `optionPage` gives the Simple Game's current option, 0 for the first.
    - Since 2026-12-02 `option` beside it gives the map option that screen asks, with its choices and the one chosen, from `setup`: screen N asks the map script's option N, as hidden options are the last ones (Highlands hides its last two of five).
    - Tested on BTG_Cross: the first three screens named World Wrap, Mirrored Hubs and Spoke Width with their choices; `setup mapoption=1 value=2` on the Mirrored Hubs screen showed at once in `menuscreen`, held through the screen's OK, and the started game had it.
  - `menutree` reports `"currentIs": "read"`; `at=` still sets the record, which picks among screens sharing a vtable.
- Shared vtables: Options and About This Build open over Advanced, Hot Seat and Play by Email share one, and so do their offline Staging Rooms; the screen `menugo` last recorded picks among them, and the reply says `"screenIs": "readShared"`, as the read alone cannot tell them apart. The Sevopedia and the Hall of Fame are Python screens drawn over the main menu, which keep its vtable.
  - Before Codex's review the requested screen picked among them too, so `options.exit` could pass its check while Advanced showed.
- A click that should lead to another class of screen and leaves the read unchanged after 5 s stops with "did not take", and a screen readable before a click and not after it stops the step too: before Codex's review, both were taken as arrival, so `to=` could repeat an ignored click up to 64 times.
- Not in the table: Credits, the BUG menu, the Replay screen and the scenario steps; `menugo` infers those from the map's links, as before.
  - Update (2026-12-02): Credits and the scenario Civilization step were added for GOG. The Hall of Fame, the Replay screen and the Sevopedia are Python screens over the main menu, which `ping` now names at the menu (`pythonScreens`), so the read tells them apart from the main menu and from one another; before, the walk left the Replay screen open over the Hall of Fame while the read said main menu, and the next click went nowhere.
  - Still inferred: the BUG menu, a tab-control popup the game does not report, and the scenario Details and Snapshot steps, which depend on the scenario: on Battle, the list's first, the Civilization step's OK started the game.
  - Update (2026-12-02, later): the scenario steps are read too, on GOG. Single Player's Play a Scenario and Custom Scenario open the same list, but each route's screens are classes of their own, and they lead to different steps:
    - Play a Scenario: Civilization, Your Details and Game Snapshot, the UI map's `scenario_*` screens, for Battle too.
    - Custom Scenario: Civilization, then a Custom Game of the scenario with LAUNCH!, the `custom_scenario_*` screens; on Battle the Civilization step's OK starts the game, which is what the earlier walk had seen, as `menugo` took Custom Scenario, the first in sorted order.
    - A file that fixes its civilizations and one that fixes none, such as Battle, read as different classes at each step, so each step has two values in the table.
    - Play a Scenario's list is the same class as BTS Content's, so it reads as shared.
    - Before, the map had one chain for both routes, so `menugo to=scenario_details` could take Custom Scenario and wait for a step that never came.
    - The Go Back correction above, to Single Player, holds for Custom Scenario's Civilization step; Play a Scenario's returns to its list.
    - Custom Scenario's Civilization OK is marked `"starts": "maybe"` in the map: routes leave it out, as on Battle it starts the game, and `menugo custom_scenario_civilization.ok` waits for the first turn when it does (Codex's review).
    - Inferred for Steam, not walked: its BTS Content value also names `scenario_list`, and its old `scenario_list` value is Custom Scenario's list, by the same offset as on GOG.
  - Steam's scenario steps were not walked, as the mod now lives on the GOG copy; there they are still inferred.
  - The BUG menu needs no read at the menu: Options shows its button only in a game, as BUG loads its options once a game is set up, so the map no longer links that button to it; see [At the main menu](#at-the-main-menu). Every screen the map reaches from the main menu is now read on GOG; on Steam, Credits, the scenario steps and the Staging Rooms are not, which `SASPilotMenuAudit.py` lists as `unreadScreens`.
  - The same walk corrected two UI map links: the Replay screen's Exit leads back to the Hall of Fame, and the scenario Civilization step's Go Back to Single Player, not the scenario list.
- Tested on Steam: `to=simple_game_6_handicap_speed` on BTG_Cross took 16 read-checked steps, its 12 option screens included; back to the map step took 16, and Fractal's way forward took 4, skipping the option step. On GOG, Highlands took 7, and `to=custom_game` from Game Snapshot 9.
- An EXE the table does not know, or a screen missing from it, falls back to the inference as before.

Choices need no click at all: `setup` writes them into the DLL's setup data, which the game started from the Simple Game uses.

- Tested on GOG: on Game Snapshot showing Monarch and Normal, `setup speed=GAMESPEED_MARATHON` and `setup player=0 handicap=HANDICAP_DEITY` were written, the screen kept showing Monarch and Normal, and its OK started a Highlands game on Marathon at Deity.
- A screen built afterwards shows the written values: Game Snapshot, entered again later, showed Deity and Marathon.
- So only moving between steps needs input, as posted clicks: window messages to the game window, which move neither the pointer nor the focus, so a person can work beside the game.
- Keys posted the same way did not move between Game Snapshot's two radio groups: Down, Tab then Down, and Tab twice then Down changed neither handicap nor speed.
- Pressing OK or Go Back without a click, by calling the screen's own handler, was looked at but not tried; see the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#main-menu-screens-in-memory).

Found with the help of Claude code Opus 5.5.

#### What the menu covers

Asked on 2026-12-02 whether the main menu was fully covered, the answer rested on what had come up by chance, so [`SASPilotMenuAudit.py`](/LLM_Helpers/README.md#saspilot) now lists it: each control of every menu screen in the UI map as a `menugo` route, a `menugo` click, a command, out of scope or a gap, each with how or why, and it fails on a control its table does not classify, so a newly mapped one cannot go unnoticed.

- `--pid` walks a client at the main menu to every screen with `menugo to=` and checks that the EXE's screen read names it: of the 35 menu screens the map has, all 34 the routes reach on GOG were reached and read. Custom Scenario's Custom Game is reached only through an OK that starts a Battle scenario's game, so routes leave it out, and on another EXE so are the screens mapped for GOG only; the audit lists both as `notWalked`.
- The first run found the GOG Multiplayer menu mapped wrong: GOG shows five entries, LAN, GameSpy, Direct IP Connection, Hot Seat and Play by E-Mail, while the Steam walk of 2026-11-11 that made the map had four, without Direct IP.
  - So on GOG the map's Hot Seat point opened Direct IP and its Play by E-Mail point Hot Seat, and the screen table had recorded those screens under each other's names.
  - The map now follows GOG and has Direct IP, its network Staging Room and the offline Staging Room of Hot Seat and Play by E-Mail.
  - On Steam those three entries are refused, as the map gives them `"builds": ["gog"]`: Steam's Hot Seat sits at GOG's Direct IP point, and as Hot Seat and Play by E-Mail share a screen class there, a click one entry off would have passed the screen read (Codex's review).
- A scenario can be picked by name, which the menu's lists could not: `start --save WorldBuilder/NAME.CivBeyondSwordWBSave` launches Civ4 with `/FXSLOAD`, as SASSaveTransplanter on the `sassavetransplanter` branch does, and stops at the scenario's first setup step, which the screen read names.
  - Before, `start` refused it, as a WorldBuilder file is text without a save's header.
  - `start` waits for a scenario setup step the screen read names alone, so a launch left at the plain main menu fails rather than passing, and a client already open, at the menu or in a game, is closed and relaunched, as a scenario loads only through `/FXSLOAD` (Codex's review).
  - Tested on GOG with `SAS_UITEST_T403_SAS24_PANGAEA`: `setup` read its slots at the Civilization step, and its writes on the later steps, the human's four names on Your Details, `handicap=HANDICAP_PRINCE` and `speed=GAMESPEED_QUICK` on Game Snapshot, held in the game Game Snapshot's OK started.
  - The user's local `Pantastic Earth AdvCiv-SAS` scenario, saved in August, raised "Can't find type enum for type tag LEADER_MOCTEZUMA" in `CvWBInterface.getPlayerData`, as the key went back to `LEADER_MONTEZUMA` on 2026-11-04; the repository ships no copy of it.
- What is left, as the audit lists it (`--kind gap`): the Direct IP page (joining by address, its text fields, hosting a scenario or a save), hosting a scenario or a save from the LAN lobby, Hot Seat and Play by E-Mail, the lobbies' name fields (`setup leadername=` names the slot in the Staging Room), the scenario Civilization step's rows by name, Options' Restore Defaults and the Replay screen's speed slider.

- Update (2026-12-02, later): the user asked whether Go Back and OK had a better way than clicks, and for the gaps above; each gap found below came out of the audit's list.
  - Keys: posted to the window like the clicks, Esc acted as Go Back and Enter as OK on 38 controls, from the Simple Game's steps to the Staging Rooms, and on 16 more once the multiplayer menus' scenario lists, rooms and Load Game dialogs below were mapped, checked by `SASPilotMenuAudit.py --keys` against where each control leads. A key needs no point measured at one window size and goes through the EXE's own key handling, so the map gives those controls `"key"` and `menugo` presses it instead of clicking.
    - Two keys do otherwise and keep their clicks: Credits ignores Esc, and the Replay screen's Esc closes the Hall of Fame too, as AdvCiv's advc.106m hides the screen on Esc and Enter, while its Exit returns to the Hall of Fame.
    - A key reaches whatever holds Civ4's keyboard: after `menutype` had typed into the LAN lobby, the Staging Room's Esc went to its chat box and the room stayed. So a key that left the screen unchanged for 2 s was first followed by the control's click, which Codex's review found could take two steps when the key acted late.
    - Now a screen with a text box or a Staging Room's chat gets no key, so 35 of the 54 controls use one, and a key not seen to move the screen within 5 s stops the step as unconfirmed, with nothing more sent. The reply's `pressed` says `key` or `click`.
    - Calling the screens' own OK and Go Back handlers stays untried, as the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#main-menu-screens-in-memory) explains; the keys reach the same handlers through the EXE's own input.
  - `menutype SCREEN.FIELD text=` types into a text field the map marks `"field"`: walks there, clicks the field, clears it with End and Backspace, and posts the text. The LAN lobby's name showed as the host's name in the Staging Room and in `setup`.
  - Direct IP works between two clients on this computer: `menutype direct_ip.network_address text=127.0.0.1` and `menugo direct_ip.connect` joined the other client's game, and with both Ready and the logging warning answered, the host's Launch started it on both.
  - `menupick SCREEN.LIST name=` picks a list row by name: a scenario list's row writes the scenario's file into the setup as soon as it is clicked, as the Simple Game's choices do, so `menupick` clicks row after row until `setup` names the one asked for, and an unknown name fails with every row read, which lists them.
    - Tested on the single player's two lists and Hot Seat's: `SAS_UITEST_T403_SAS24_PANGAEA` was row 15 of Hot Seat's list, `Earth18Civs` row 3 of Play a Scenario's.
    - A scenario's Civilization rows write nothing until OK, so reading the human's slot after each click found none in single player and every slot human in Hot Seat. The rows follow the scenario's open slots in order, so `menupick` finds the row from `setup` and clicks it once; in single player, Rome was row 23, and after OK `setup` showed slot 23, Rome, as the human's. In Hot Seat and Play by E-Mail that check cannot be made, so those two stay the audit's only gaps.
  - Each multiplayer menu's New Scenario opens a scenario list, whose OK leads to the scenario's Staging Room, or to its Civilization step first for a scenario that fixes its civilizations; Hot Seat and Play by E-Mail share each class. The map gives such an OK both: `to` for the room, and `alsoTo` for the step, which counts as a menu screen but no route goes through.
    - On Hot Seat, `SAS_UITEST_T403_SAS24_PANGAEA` went from the Civilization step to a room of another class, whose Launch started the game.
  - Load Game: a copy of a single-player save put in `Saves/multi` for the test, typed into LAN's Load Game dialog, opened a Staging Room of the saved game, whose Launch went on with it as a LAN game. With no save named, that OK does nothing, so the audit's walk stopped there; the room is now `alsoTo`, reached with `menutype` and `menugo` rather than by a route; in `Saves/hotseat`, it turned Hot Seat's grey Load Game on, and its OK loaded straight into the game, with no Staging Room.
  - `replayspeed speed=1` to `5` sets the Replay screen's playback speed, which the screen keeps in `iSpeed`; as the API has no setter for a slider's stop, the slider is added again at the new stop. Speed 5 while playing drew it at its right end.
  - Out of scope now: Options' Restore Defaults, which resets every option of the tab shown, the user's own settings; `option name=` sets them one by one.
  - Codex's review of this round found five things, each now handled:
    - A key followed by its click could take two steps where the screen read was lost or slow, so a key is used only with a read before it, and a read lost after it stops the step as unconfirmed; its second look found a late key could still act after the click, which led to the key rule above.
    - A walk could go round: a LAN list's OK can open a Civilization step whose way on the map did not know, and the replanner reopened the list. A route back through a screen the walk already left now stops before the click, naming the screen with no way on; the LAN step's OK was then mapped, to the scenario's room, whose Go Back returns to the lobby.
    - `menupick` stopped at the first match and after two unchanged reads, so an already selected scenario could be reported from an ignored click. It now clicks every row shown, keeps each value, clicks the first match again and reads it back; a pick takes about 30 s, and a name without its extension that matches two files, such as `Earth1000AD`, lists the other under `alsoMatched`, and two files of one name next to each other, which the setup cannot tell apart, are flagged `ambiguous` when a different row follows them; at the list's end, a repeated read cannot be told from a click below the last row, so no flag is given there (Codex's review).
    - A scenario's slot marked not playable is no row of its Civilization step, so `setup` gives `scenarioPlayable` from the scenario's own description, `CvWBInterface.WBDesc`, and `menupick` leaves such slots out. Tested again: Japan was row 22, slot 22 the human's after OK.
    - `menutype` returned a password's text in its reply; it gives only its length now.
  - The audit's last run on GOG: the map's 52 menu screens, 44 of them reached by routes and each read on arrival, the others reached only through a choice, such as a scenario that fixes its civilizations, or a Load Game greyed out while its folder holds no save; 37 key checks as expected; 2 gaps left, the Civilization rows of Hot Seat and Play by E-Mail.
- Update (2026-12-03), from the user's next list: lists longer than the screen, the two gaps left, and the menu's dropdowns.
  - Lists past the screen: with 26 test copies of a scenario in `Saves\WorldBuilder` (recycled afterwards), the single player's list held 43 rows, 38 shown. Posted Down keys did not move its radio rows, and a posted mouse wheel scrolled only on its first notches, but one posted click on the scrollbar's down arrow scrolled one row, each time.
    - So the scenario lists carry their arrows in the map (`scrollUp`, `scrollDown`), and `menupick` first scrolls to the top, as a list left scrolled had numbered its rows from where it stood, then reads the rows shown, then scrolls one row at a time and reads the new last row until a scroll brings nothing new.
    - At its end the list shows one more whole row below the last one clicked, as it begins with that row cut off; the first draft missed `zz_sas_scrolltest_26`, the last row, there. Rows 42, 40 and 0 were then each picked and read back in single player, and row 42 in Hot Seat.
    - The Load Game dialog's file list, a list box rather than radio rows, does move with posted Down keys: 40 of them selected row 40 of `saves`, the list scrolling with it and the name filling the file name box. `menuload` types the path instead, so it needs neither.
  - The Hot Seat and Play by E-Mail Civilization rows: every slot reads as human there, but in the Staging Room after OK the chosen slot's status is `taken`: Rome, row 4 of Earth18Civs, made slot 4 taken. The audit has no gap left.
    - Play by E-Mail, tried later that day: Japan, row 6, made slot 6 taken. Its list's OK had first opened the Civilization step read as Hot Seat's, as the two share each screen class and the step was named only by the OK's Staging Room, not by its `alsoTo`; the walk then found no way on. A shared class now prefers the control's `alsoTo` screens too.
    - On the way, `setup` gave Civ4's own scenarios, which end in `.Civ4WorldBuilderSave`, no `scenarioPlayable`, as it tested for `WBSave` only; `start --save` likewise took them for saves. The first fix used `endswith` with a tuple, which Python 2.4 lacks and its compile check does not see: the game raised "coercing to Unicode: need string or buffer, tuple found".
  - The Hall of Fame's filter boxes: `halloffame` takes them as XML types, `leader`, `victory`, `handicap`, `worldsize`, `era`, `speed`, with `multiplayer` and `sort` (normalized, date, score), and returns the rows the screen would show, ordered as it orders them.
    - With the screen open it sets them there too: Noble, Huge and In-game Score showed in their boxes and the table held the 4 matching games by score, then Charlemagne in the leader box his 3.
    - Python cannot set a box's selection, and SASPilotUI's `uipress choice=`, which rebuilds one, waits for a game; so the screen's own drawing does it. Its boxes moved from `interfaceScreen` into `drawDropDowns`, which marks each box's entry from the current filter and deletes the box before adding it again, and its sort key into `sortValue`, which `halloffame` shares. Opening the screen still resets the filters to All.
    - A real choice still works on the rebuilt boxes: Saladin, picked with two posted clicks, set the screen's leader filter to 44, his leader, not 0, his civilization. That also settled a doubt: the leader entries carry the civilization as their first value, but the box hands the handler the second, so the screen's leader filter is right. Read through a SASPilot request, `getPullDownData` gave -1 for every entry, so only a real choice could tell.
    - In a game, the advisors' boxes, such as the Debug Mode player pickers, were already chosen with `uiitems` and `uipress choice=`.
  - Typing: the user asked whether Ctrl+V or another way could replace typing, as Ctrl+L and Ctrl+S work in a game. A posted `WM_PASTE` did nothing in the file name box, and a posted Ctrl+V typed a plain "v", as posted keys carry no modifier state; a real Ctrl+V would need the user's keyboard and focus. Typing with a 1 ms pause instead of 20 ms put 132 characters in whole in 0.25 s, so `menuload` and `menutype` type that fast.
  - Once, right after a `menupick`, the scenario list's Esc did not take and the walk stopped as unconfirmed; it took after `menupick` in the next tries, so the cause was not found.

#### A LAN game

Since 2026-12-02 two clients on this computer can host and join a LAN game and start it through SASPilot, with no click by hand; tested on GOG with two clients started by `start --menu --multiple`.

- Host: `menugo to=staging_room` opens Multiplayer, LAN Games and New Game, the Staging Room. Guest: `menugo to=lan_lobby`, then `lan_lobby.refresh_list`, `lan_lobby.first_game` and `lan_lobby.join_game`.
  - `join_game` is not linked to the Staging Room in the UI map, so `to=staging_room` always hosts: with both linked, its shortest route took `join_game`, which joined nothing.
  - The host's and a guest's Staging Room are different screen classes in the EXE, both in the screen table, so both read as `staging_room`.
- Each client sets its own slot through `setup` as in a single-player Custom Game, such as `player=1 civ=CIVILIZATION_ROME leader=LEADER_AUGUSTUS leadername="Guest Agent"`, and `ready=1` ticks its Ready box; the write is sent to the other clients through the EXE's player info (`CyGame.sendSASPilotSetupSlot`, `setSASPilotSetupReady`), as the screen's own controls send it.
  - Without the send, the write stayed on the client that made it. With it, the guest's Rome, Augustus and name reached the host, and the host's China the guest.
  - A posted click had ticked the guest's Ready box but not the host's, which took a real click that moves the pointer; `ready=1` needs neither.
- The game's own settings, such as the map size, speed, options and victories, are the host's, and `setup` refuses them in the Staging Room. The EXE sends them only from the host's own controls, and its game info, the one sender the DLL can call, carries only the game's name and password.
  - Found by launching with the host's Small and Quick written through `setup`: the guest's game was Small too, as the host sends the map, but at Normal speed, so the two games differed.
  - Update (2026-12-02, later): the host's setup goes to each client when it joins, so `setup` takes the host's world, options, victories and map options while no other slot is taken, and refuses them once one is.
    - Only on the host, with its own slot taken, as `CyGame.isSASPilotNetworkHost` (the EXE's `isFMPMgrHost`) says: "no other slot taken" alone could pass on a guest during its join, before the host's slot showed there (Codex's review).
    - Tested: Small, Quick and No Barbarians written before the guest joined showed in the guest's `setup` at once, and both launched games had them.
    - Written after the join they stayed on the host: its Epic did not reach the guest, not even with its own slot sent again as player info.
    - The host's Staging Room keeps showing its old values, as it redraws from its own controls, not from the setup; the launched game uses the setup.
    - `SASPilotLanGame.py --setting worldsize=WORLDSIZE_SMALL --setting option=GAMEOPTION_NO_BARBARIANS,on=1` writes them on the host before the guest joins, and checks that both games got the same settings.
    - The EXE's own sender for later changes was looked for: its calls to the DLL's `CvInitCore::setGameSpeed` and `setWorldSize` come from one function only, which also reads INI keys, not from the Staging Room's dropdowns; how the dropdowns reach the setup was not traced further (see the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md)).
- `staging_room.launch` on the host starts the game once every player is Ready, and `menugo` waits for the first turn.
  - While a client runs with development logging on, the host first gets a Warning that the player has logging enabled; `staging_room.logging_warning_ok` dismisses it, then Launch again.
    - `menugo` cannot tell that dialog from a game still starting, so it waits out its whole timeout, 600 s by default; give the first Launch a short one, such as `--timeout 40`, as the test did (Codex's review).
  - The host showed [KI#996.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-996.2)'s Save Error for the initial autosave, as a client had on Steam: two clients on one computer wrote it at once. Since the fix the same day, only the oldest client on the computer writes it.
- In a network game each client writes only its own slot, the active player's: a guest's write to the host's slot, and `fill=` and `teams=`, which would send other clients' slots, are refused, in Python and in the DLL (Codex's review).
  - The host's computer slots stay with the Staging Room's own controls once someone has joined; before that, the host writes them as its other settings (below).
- Tested: the launched game had China for the host and Rome led by Guest Agent for the guest on both clients, at the same size and speed, and `endturn` on both reached turn 1 on both, as SASPilot's `endturn` sends the EXE's turn-complete message.
- [`SASPilotLanGame.py`](/LLM_Helpers/README.md#saspilot) does all of the above in one command: two clients, the older one hosting, each slot set and Ready, Launch with the logging warning answered, then both process IDs and active players as JSON.
- The host can also give the game computer players before anyone joins, as its setup goes to each client when it joins: `setup player=2 status=computer`, or `SASPilotLanGame.py --setting player=2,status=computer`, which then checks that both games have player 2 as an AI (2026-12-10, for the diplomacy tests above).
  - Without them a LAN game had only its two humans and the Barbarians, so there was no AI to talk to.
- A save loaded through LAN's Load Game with only one human slot runs as a single-player game (`network` said `networkGame: false`), so it cannot stand in for a network game; its file name must be typed with its extension, as `lan_load_dialog.filename text=NAME.CivBeyondSwordSave`, or the dialog says the file does not exist (2026-12-10).

#### Actions in a network game

SASPilot's actions call the game directly from Python, such as `group.pushMission` or `city.pushOrder`, which in a network game changes it on one client only, so the games desync. The window's own orders go as net messages instead (`CvMessageControl`), which every client applies.

Since 2026-12-02, in a network game an action is either sent that way, or changes only what this client shows, or is refused (Codex's design review).

- `network` lists which actions go which way, read from the tables the check uses (`_NETWORK_SENT_ACTIONS` and `_NETWORK_LOCAL_ACTIONS` in [`SASPilotCore.py`](/SASPilot/game/SASPilotCore.py)), and says whether this is a network game and which player this client may order; the commands below are examples.
- Sent as net messages: the unit, city, research and policy orders a player gives in the window, such as `mission`, `produce`, `research`, `sliders` and `endturn`.
  - Most reply `{"sent": {"message": ..., ...}}`, what was sent, not the result: the message is applied when it comes back, after the reply is written, so read again to see it. `settle`, `endturn`, `espionage` and `option` keep their own reply shapes.
  - Five senders the window had and Python lacked were bound in `CyMessageControl`: `sendPushMission`, `sendDoCommand`, `sendJoinGroup`, `sendPopOrder` and `sendPercentChange`.
  - `mission` drops `MOVE_DECLARE_WAR`, so a move into a rival's land is not a declaration of war in a network game. The window asks first in its declare-war popup, which its UI code opens before sending, so SASPilot, calling the sender directly, gets no popup (Codex's review).
  - `produce` replaces the queue with two messages, `TASK_CLEAR_ORDERS` then a push; `research` needs one, as the receiver clears the queue itself for a tech already queued (Codex's review, after a first version that sent a clear as well).
  - `sliders` sends the change from the current value, as the window's +/- buttons do.
- Local, changing what this client shows or keeps, such as `uiopen`, `fog`, `popups` and `save`, and `setup`, which has its own path in the Staging Room.
- Refused: every other action, `py` included even under the all role, as any Python can change the game; also `buildsteps`, whose checks of a build queued behind a move read the queue before the sent move applies, so in a LAN test (2026-12-10) it sent its first move and refused the build.
  - `screen` too, which calls any callable of `CvScreensInterface`: under the all role it reaches `WorldBuilderRevealAllCB`, which changes plot visibility on one client (Codex's review); `uiopen` opens screens instead.
- Only this client's own player: a net message is sent for the active player, and the receivers look its unit or city ID up under that player, so an action for another player, a teammate included, is refused.
- Inside `batch` and `profile` only local actions pass: two dependent actions in one request, such as two slider changes, would each be computed from the state before either was applied.
- Tested on 2026-12-02 in a China against Rome game started by `SASPilotLanGame.py`: founding, fortifying, research, production, sliders, emphasize, work, specialist, dequeue and a unit's deletion showed alike on both clients, and `compare_sasgamerecord_rng.py` found the RNG and core state identical at every checkpoint up to turn 2; an order from the guest for the host's Beijing was refused.
  - Queuing Bronze Working put Metal Casting first on both clients, which looked like a slip but is SAS's tech tree, where Metal Casting leads to Bronze Working.
- Since 2026-12-10 diplomacy, popup answers and `step` work in a network game too, as they take the window's own paths, which the EXE already syncs (Codex's gap audit ranked them first among SASPilot's gaps):
  - `contact`, plain or with `give=` and `take=`, opens this client's diplomacy screen as a click on the leader or a Ctrl+click does, and `reply` calls the screen's own handler, whose answers go out as the EXE's diplomacy events; `table` changes only the open screen's table.
    - The table helper had refused network games along with `propose`, which makes a deal directly and so stays refused; `contact line=`, a single-player test of lines the AI did not say, stays refused too.
  - `answer` calls `OnOkClicked`, the handler a click calls, whose branches send their choice as net messages, such as `sendUpdateCivics` or `sendChangeWar`; a Python popup stays refused there, as its answer runs its Python callback, which may change one client's game only (Codex's review).
  - `step` sends its move and replies with what was sent, as clearing the group's orders first, which it does in single player, would change this client only; the sent move replaces them when it applies.
  - Tested in a LAN game with a computer player, set up as under [A LAN game](#a-lan-game): Hannibal's first contact was answered with peace, a peace treaty was tabled, his counter-offer asked for and accepted, which showed on both clients, held production and tech popups were answered, and a Warrior stepped one plot; `compare_sasgamerecord_rng.py` found the two games identical throughout.

### Changing commands while Civ4 runs

- Save an edit to `SASPilotCore.py` and the running game picks it up within a fraction of a second (it compares the file's size and time every 20 updates, about 30 times a second in game). `ping` then shows `reloadError` if the new file failed to load; the previous version keeps serving.
  - The failure is also written to stderr, which the game shows as a Python error in its window. On 2026-11-13 an edit saved a help string with double quotes inside it, the user watching saw the error, and the corrected file loaded 4 seconds later; so an error that appears while an agent edits this file is usually such a transient save, and `PythonErr.log` names the line.
  - Checking the edit first with Python 2.4 (`C:\Python24\python.exe`, as in [Syntax checks](/AGENTS.md#syntax-checks-and-linting)) before relying on the reload catches such a slip, but the Edit tool saves at once, so the game may load the broken version first.
- This is why the command file lives in `SASPilot/game/` and not in `Assets/Python/`; see [What did not work](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Findings.md#what-did-not-work-and-why).
  - Writing the file is enough, even unchanged. On 2026-11-20 a credit sweep's `sed -i` rewrote `Assets/Python/SASPilot.py` while a test game ran, and the game showed "Failed to load python module CvScreensInterface". Rewriting that file again with identical bytes (the same MD5, no Git diff) reproduced it at once in a fresh game.
  - So a sweep across files, such as `sed -i` or a script writing every match, must leave `Assets/` alone while Civ4 runs, even where it changes nothing.
- `SASPilot.py` itself is in `Assets/Python/`, so changing it needs Civ4 closed first, like any mod Python.
- `ping` reports `sourceDigest`, the MD5 of the `SASPilotCore.py` the game loaded, which tells which core serves requests; the topic modules beside it, such as `SASPilotCities.py`, reload on their own and are not covered by it (Codex's review).
  - `hello.json` gives the digest the client started with, as `startupSourceDigest`, as it is written once per client.
  - A `PILOT_REVISION` number, bumped by hand when a command changed, with its own revision history, was removed on 2026-12-02. The client and the game's files ship together in one commit, so it told nothing the digest does not, and the user judged SASPilot too changeable, modmods included, for a revision scheme worth its upkeep, unlike SASGameRecord's, which downstream copies of the recorder follow.
- A script writing the command file can fail with `OSError: [Errno 22] Invalid argument` while the game has the file open for its reload check; it happened twice on 2026-11-14, and a retry a moment later succeeded. The Edit tool retries on its own.
  - Later the same day the same error came three times when writing `SASPilotClient.py`, which the game never reads, so the game's reload check is not the only cause; some other process held the file a moment. The cause was not found; a retry loop of a few one-second tries always got through.
- The other way round, the game's reload can meet a save in progress: on 2026-11-19 a script rewriting the command file made the game's read fail with `IOError: [Errno 13] Permission denied`, and the traceback reached `PythonErr.log`, which the user saw.
  - The loader had also marked the file as loaded before reading it, so the edit waited for the next content check.
  - Since then a failed read leaves the file unloaded and writes only a `COMMANDS_READ_RETRY` record to `PythonDbg.log`, and the next check, a fraction of a second later, loads the finished file.

### Why Python, and where the DLL comes in

The user asked on 2026-11-13 whether the bridge would be faster or more reliable in the DLL.

- The commands are Python because a command can then be added or fixed in a minute, with no compile and without restarting Civ4, and Python already reaches nearly the whole game API.
- The DLL would not answer sooner: the 250 ms wait was how often the game called the bridge, not Python's speed, and a DLL poll at the same place would have waited as long.
  - Measured later the same day (2026-11-13): a ping spent 0.27 ms in the game against 250 ms round trip. Serving on every frame instead brought it to 2 ms, and a faster JSON writer brought 441 plots from 250 ms to 12 ms, both in Python; see [What was measured](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Performance.md).
  - Reading the game data itself took 3 ms for 441 plots, so a C++ version of the reads looked likely to save only a few ms.
  - Correction after a C++ prototype the same day: C++ did both reading and writing the JSON in 0.32 ms against Python's 8 ms, but a bridge served from the DLL alone still waited about 200 ms, as the EXE calls the DLL only about four times a second. See [Would the DLL be faster?](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Performance.md#would-the-dll-be-faster).
- The DLL is needed for reach: what Python cannot see or do at all. Popups were the first case, so `CyGame` gained `getSASPilotPopups`, `closeSASPilotPopups` and `answerSASPilotPopup`; the main menu's timer was the second (see [At the main menu](#at-the-main-menu)); deals would be next.
- So the split is: small DLL bindings for what Python lacks, and the commands themselves in Python on top of them.

### Screens' own figures

A command that gives what a screen shows reads it through the screen's own code, so the two cannot drift: where a screen computes values as it draws them, that part is split into a collector the screen draws from and the command returns, such as `collectCultureBreakdown` in [`CvMainInterface.py`](/Assets/Python/Screens/CvMainInterface.py) for `culture`. AGENTS.md states the rule.

A survey of every screen-like command on 2026-11-29 (a subagent reading the code, each finding then checked before a fix) found 14 that read the screens cleanly, such as `composition`, `timeline`, `sliders`, `odds` and `buildable`. The others are below; this list is updated as each is fixed.

[`SASPilotCollectorAudit.py`](/LLM_Helpers/README.md#saspilot) lists the leads for the next audit without a game: commands that say they mirror a screen but reach none of its code.

Pitfalls found while splitting collectors ([KI#1114](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1114)):

- A collector must not read what the screen sets only when drawn: SASPilot calls it on a fresh advisor object, where `initText` and the like have not run. Twice on 2026-11-29 this raised an AttributeError, `PROCESS_WEALTH` for `finance` and the Battles tab's `RESULT_` codes for `battles`; look such a value up in the collector, or make a fixed one a class constant.
- A new binding for a collector's figure goes in the class's last numbered interface file: one more in `CyCityInterface1.cpp` failed the build with C1067 ([KI#38.8](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-38.8)).
- A rule the screen applies while drawing, such as whether a row names its city, becomes a method the drawing and the command both call, such as `isWonderCityShown` in [`CvInfoScreen.py`](/Assets/Python/Screens/CvInfoScreen.py) or `isBattleEntryShown` in the Military Advisor.
- Touching comment lines form one block for `source_change_provenance.py`: a custom note placed right under an inherited comment, or an inherited line moved out of such a block, makes the block look rewritten; keep the inherited block whole and put the note after it.

- Fixed the same day:
  - `greatpeople` computed its rate, modifier and turns beside the city screen's breakdown; it reads `collectGreatPeopleBreakdown` now (KI#101).
  - `rivaltechs` listed every met rival's techs under fog, while the Foreign Advisor's Techs tab hides them unless `canSeeTech` allows (advc.120d).
  - `civics`' `couldWhipNow` computed a whip's population with the game speed only; it reads the DLL's `hurryPopulation` now, as the whip button does.
  - `military` counted its units itself and disagreed with the Military Advisor's Summary on domains, wounded, upgrades and where units stand; it reads the tab's `collectSummaryData` now, whose rows it adds, and in game every figure matched the tab.
  - `relations`' attitude cells copied `AttitudeUtil.getAttitudeText` and differed on forced peace with a vassal's master and on war trades during peace; they read `AttitudeUtil.getAttitudeFacts` now, which the Glance tab's text draws from too.
  - `victory` copied the Victory screen's best-team loops and picked the best team per space part and per building, while the tab picks one over all of them, and for parts only among teams with the Apollo Program: at turn 310 it named Cyrus for Life Support where the tab named Suleiman.
    - It reads [`CvVictoryScreen.py`](/Assets/Python/Screens/CvVictoryScreen.py)'s `collectVictoryRows` now, which the tab draws from; the tab drew the same 27 rows before and after.
    - Under fog it now refuses another team's player and ignores Debug Mode's reveal-all, which would otherwise have named unmet rivals (Codex's review).
  - `bonustrade` copied the Foreign Advisor's Bonuses tab without its rule for a human partner, who never refuses: the tab files what we already have under "We Don't Need" and what the human cannot spare under "Won't Export", while the copy listed both as exports.
    - It reads `collectResourceDealRows` in [`CvForeignTradeAdvisor.py`](/Assets/Python/Screens/CvForeignTradeAdvisor.py) now, lists "will import" in the tab's order (our spare resources first) and adds the running deals' columns.
    - With AI partners only, the lists matched the copy's.
  - `finance` copied the Finance tab's four inflated expense lines and its trade split, without the tab's division under fractional trade, and had none of its Commerce and Income panels.
    - It reads `collectFinanceData` in [`CvDomesticAdvisor.py`](/Assets/Python/Screens/CvDomesticAdvisor.py) now, which the tab draws from, and returns all three panels; at turn 310 every line matched the tab, such as 845 commerce, 676 income and 480 expenses.
    - The first run failed with an AttributeError: the tab's `self.PROCESS_WEALTH` is filled by `initText` on the screen's first opening, which a fresh advisor object never ran, so the collector looks the process up itself.
    - Codex's review found the tab dividing fractional trade by 100 a second time, after `TradeUtil.calculateTradeRoutes` had already, a latent inherited AdvCiv slip the collector no longer makes ([KI#1112](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1112)); the copy had read the helper's figures as they come, in the right units.
  - `settings` copied the Settings tab's all/none-random tests and its split of the other players into met, known but not met, and fully random ones, counted only.
    - It reads `collectSettingsPlayers` in [`CvVictoryScreen.py`](/Assets/Python/Screens/CvVictoryScreen.py) now; on the Asoka turn-100 save both gave 12 met and `3 / 15 Unknown Players`, with fog on and off.
    - With fog off and Debug Mode on, the tab names a fully random rival not met, and so does the command now; the copy had counted it as unknown.
    - Under fog it now refuses another team's player, as `victory` does, which would have shown whom that team had met (Codex's review).
  - `techs` copied the Foreign Advisor's Techs tab's gates: which leaders show their techs (`canSeeTech`), "will trade" as no denial from a leader willing to talk, the gold a leader could pay, and under fog a held tech only when tradeable or one we could research.
    - It reads `collectTechDealRows` in [`CvForeignTradeAdvisor.py`](/Assets/Python/Screens/CvForeignTradeAdvisor.py) now, which the tab draws from; on the Asoka turn-100 save its reply matched the copy's, fog on and off.
    - The rows take a reader for what a leader could put on the table: the tab's own `canTradeItem` and `getTradeDenial` in Python by default, as the shipped DLL lacks SASPilot's trade table, and that table for `techs`, the same calls in C++.
    - Timed on that save: `techs` took 0.70 ms as a copy and 2.29 ms on the first rows, then 1.18 ms once the rows read our side's tests once per tech; the tab's rows, 1.34 ms, are faster than its former loop, 2.05 ms.
    - The rows carry `canGive`, every tech we could put on the table, beside the tab's Wants column, which drops those we would refuse: Codex found the first version offering an AI `player=` only the Wants.
  - `battles` decoded the battle history's raw slots itself, without the tab's two rules: drop an entry whose unit type is invalid, and show the winner as attacker for an entry saved before roles were recorded.
    - It reads `collectBattleEntry` in [`CvMilitaryAdvisor.py`](/Assets/Python/Screens/CvMilitaryAdvisor.py) now, beside the tab's `getBattleEntryColumns`; at turn 310 its 149 battles matched the copy's byte for byte.
    - The tab's result codes became class constants: `initText` had set them, which a fresh advisor object never runs, the trap `finance` hit with `PROCESS_WEALTH`.
    - Codex found the copy giving each battle's plot, terrain and city context raw, while the tab hides them where the viewer has not revealed the plot ([KI#335](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-335)); the command now passes the same check under fog, with our team as the viewer, and still reveals every plot with `fog=0`. At turn 310 every battle plot was revealed, so the reply did not change.
  - `hurry`'s whip turns saved and `citizens`' current build and growth turns recomputed ceil(left / rate), without the overflow and chop production the city screen counts: at turn 310 Aachen's build finished next turn by the game's count, which the formula put at 2, so a whip was said to save a turn it did not.
    - Both read the game's `getProductionTurnsLeft` and `getFoodTurnsLeft` now; `citizens` keeps the formula as `nowSameFormula`, the yardstick for its swaps, which no game function computes for a hypothetical plot set.
    - Codex's review: a process such as Wealth now gives no build estimate (its MAX_INT target read as 2.1 billion hammers left), `turnsSaved` only where a population rush is allowed, and `now.foodSurplus` is the screen's `foodDifference(True)`.
  - The city screen, one panel at a time toward a whole `collectCityScreen`: its Culture Breakdown and Great People came first (`culture`, `greatpeople`), then on 2026-11-29 its trade routes and maintenance, as `city` disagreed on both.
    - `city`'s maintenance was the raw `getMaintenance`, without the inflation the screen adds (K-Mod) and cut to whole gold; `collectMaintenanceTimes100` in [`CvMainInterface.py`](/Assets/Python/Screens/CvMainInterface.py) now gives the screen's figure, `maintenanceX100`: 3139 for Aachen at turn 310, the screen's 31.39.
    - Its trade routes gave commerce only, through `calculateTradeProfit` rather than the panel's TradeUtil, and no K-Mod trade culture; `collectTradeRouteRows` gives the panel's rows, every yield and the trade culture where shown. Aachen's five routes matched the panel's.
    - Then the building list and BUG's Raw Yields breakdown: `collectBuildingRows` and `fillRawYieldTracker` give `city` its `buildingEffects` and `yieldBreakdown`, which it had neither of, and fixed the breakdown leaving out buildings the list's filter hid ([KI#1113](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1113)).
    - Then the resource panel: `collectCityBonusRows` gives `city` its `resources`, each with its amount and its happiness and health in the city, in the panel's order.
  - `deals`' turns to cancel and `canceldeal`'s test copied the deal's first turn plus `PEACE_TREATY_LENGTH`, without advc.034's shorter disengagement, and `builds`' cost of a refused build copied `CvPlayer::getBuildCost`; the DLL exposes `CyDeal.turnsToCancel`, `CyDeal.isCancelable` and `CyPlayer.getBuildCost` since 2026-11-29, which they read.
  - `corporations`' maintenance estimated a city's from its total, where the corporation hover truncates per corporation in C++ (50 + 50 where the estimate gave 101); `CvCity::calculateShownCorporationMaintenanceTimes100`, split from the hover, which calls it, gives each corporation's, exposed to Python. At turn 310 Augsburg's two read 665 and 265, the hover's -6 and -2, where the estimate gave 931.
  - `world` copied the Info screen's Top 5 Cities ranking and the Wonders list's visibility rules, and had none of the wonders and projects under construction the list shows: ours, and a rival's in a city we may investigate with espionage.
    - It reads [`CvInfoScreen.py`](/Assets/Python/Screens/CvInfoScreen.py)'s `collectTopCityRows`, `collectTopCityWonders`, `collectWonderRows` and `isWonderCityShown` now, which the tab draws from, and returns the new `beingBuilt`; at turn 310 its wonders, national wonders, projects and top cities held the same items as the copy's, and the tab drew the same 48 wonders and five cities.
    - Under fog it refuses another team's player and reveals nothing, Debug Mode and a finished game included, as the copy did; Codex's review found the screen's reveal-all would otherwise have named cities the copy kept hidden.
    - The Info screen had set its wonder modes' names in its layout code and found the investigate mission in `showScreen`, neither of which SASPilot's copy of the screen runs; the names are class constants now and the mission a module function, `getInvestigateCityMission`.
    - The list first tested every building in every city for each mode, so `world` took 69 ms against the copy's 10.5 ms; finding the mode's buildings once, then testing in each city only those whose class its owner holds and the one it is building, brought it to 16.3 ms, which the tab gains too.
      - The city's own `getNumWorldWonders` would have skipped more, 13.8 ms, but the DLL counts only real copies there, so a city holding a wonder for free would have dropped out of the list; the owner's `getBuildingClassCount` counts free copies too.
- A second pass the same day started from [`SASPilotCollectorAudit.py`](/LLM_Helpers/README.md#saspilot)'s 22 leads, which Codex triaged: most read the same game functions their screens call, so their gaps were fog boundaries rather than missing collectors.
  - Fixed under fog: `trade`, `topcivs`, `signs` and `espionage` refuse another team's player, as `routes` and `settings` do; `signs` shows the active player's private signs; `targets` checks the team before listing a unit's modes, which had told a rival unit's modes and whether it had moved.
  - `routes` draws a plot's owner and route as last seen (`getRevealedOwner`, `getRevealedRouteType`), as the World Advisor does, where live reads showed a border or road changed out of sight.
  - `hover` leaves out a unit whose owner the team cannot tell, such as a Privateer, as the plot hover groups it under its visual owner, and another team's units while Debug Mode is on, whose hover adds details only Debug Mode shows.
  - `rivalcities` gives a city's population, capital and defense under fog only while we see it now: the city bar's defense shield needs current sight, and nothing in the source shows the EXE refreshing a fogged city's size or star.
    - Out of sight its estimate is null, as the worked tiles follow the size; in sight, improvements count their XML yield only, as `calculateImprovementYieldChange` added the owner's techs, civics and routes and live irrigation, and tiles out of sight are counted but left out, as `calculateNatureYield` reads a tile's live feature (Codex's review).
  - `espionage` gives `theirCounterespionageActive` under fog, the `+` the tab marks, and the exact turns only with fog off; a weight is set through `sendEspionageSpendingWeightChange`, as the tab's buttons send it, for the active player only, and the reply names it as pending, as the message lands on a later update.
  - `routes` draws `C` under fog only for a city revealed to us, where the live `isCity` drew one founded out of sight.
  - `wartargets`' help says `alsoAtWarWith` lists known direct ties, as the game's declaration adds gates and chains of its own.
  - The script follows helpers across modules now, such as `diplo` reading the diplomacy screen through SASPilotCore's `_diploState`, knows the screens' shared sources (`PEDIA_ITEM_KINDS`, `CyGameTextMgr`, `CyUserProfile`, the replay records), and keeps each command checked by hand in a `REVIEWED` list with why; a bare call resolves in its own module and `saspilot.X` in SASPilotCore, as Codex found a bare call crediting another module's helper of the same name. No lead was left.
- Kept on purpose: the power ratio in `relations` and `turn` uses the scoreboard's gate, `canSeeDemographics`, and only orients the ratio as theirs over ours in per mille, which their help states, where the scoreboard follows BUG's option.

## Working with it

Workflows beside the commands: watching and logging what an agent does, trying code and settings in the running game, and driving it from scripts.

### Why the game points things out

An agent cannot keep a whole game in mind: its context holds a few dozen turns in detail, earlier turns survive only as summaries, and nothing carries over to the next game but what the repository keeps.

So SASPilot aims for a competent player, one familiar with the game, rather than an unbeatable one: the AI already plays Civ4, and an agent playing through SASPilot is a way to test SAS and SASPilot from a player's seat.

- What makes it competent is the game reminding it, not the agent remembering: the [reminders](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Commands.md#reminders) come with every turn's digest, and every 5 turns `review` restates the techs to buy, each city's margins and the reminders left standing, read from the advisors' own collectors.
- Example (2026-12-10, the [Facing Islands playtest](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261210T130533.151Z_LARGE_FACING_ISLANDS_CATHERINE.md)): the agent read the Foreign Advisor's techs on its own only at turn 150, and the reminder about the Whale left outside Yaroslavl' stood for 40 turns, as its own turn script filtered reminders out.
  - The user's idea was to make looking automatic instead of relying on the agent to remember: hence `review`, `shownSinceTurn` and the urgent mark.
- So when a playtest shows a mistake the agent made from not looking, prefer a reminder or a review line over a note telling agents to look harder: a note is one more thing to remember, while a reminder is read each turn whatever the agent remembers.

### SASPilotConsole

SASPilotConsole shows the command log for a running Civ4 client. This full console capture from the England playthrough shows actions, results, numbered `why` notes, and a refused mission. It predates the SASPilotConsole title bar.

<img src="/_1_AdvCiv-SAS/Images/LLM/saspilot/llm_saspilot_console.PNG" alt="llm_saspilot_console.PNG" width="750">

Every request `SASPilotClient.py` sends is appended to `Logs/SASPilot_<processStartUtc>_<pid>.jsonl`, named per client like the other per-process logs ([KI#1081](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1081)): its time, turn, command, arguments, `kind` (`read` or `order`), and its result, shortened past 50,000 characters, or its error.

```bash
python SASPilot/SASPilotConsole.py
```

- `SASPilotConsole.py` follows the newest log, like `tail -f`, and prints each action with its turn and result; `--all` adds the reads, `--from-start` the earlier lines, `--pid` picks a client; results and arguments show whole, `--width 160` cuts them.
- The log is for agents first, one JSON object per line to grep or parse, so it stays compact; a result past 50,000 characters, about 1 in 100, keeps its first items and says how many are left out, with its full size in `bytes`.
  - The limit was 1,500 until 2026-12-04, which cut a fifth of all results in the middle of a word; the user saw a city's reply end at `"commerce"`.
- The console is the human view: a long result takes one line per item, as `SASPilotClient.py` prints it too, or one line in all with `--one-line` there and `--compact` in the client.
- A `=== <date> (UTC) ===` line marks each new day. Each line starts with the UTC time to the millisecond and `T<turn>-<n>`, the request's number within that turn (`T285-00012`, five digits so a long turn cannot outgrow it; `seq` in the log counts across turns): several commands often land in one second, and the user wanted lines that can be cited exactly (2026-11-14).
  - The operator, the kind and the command follow with one space each, `op1 read halloffame`.
- `SASPilotConsole.py --window --pid <civ4 pid>` opens SASPilotConsole in its own window and lays the desktop out: Civ4 at its own size in the top-left corner, the console filling the rest of the screen to its right. `--slots 2 --slot 1` and `--slot 2` split the monitor into one band per client for two clients run with `multiple`.
  - Set up at the user's 3840x2160 monitor with a 1920x1110 Civ4 window; halving the screen with `desktop_windows.py move` had stretched Civ4 to 1920x2100 instead. Other resolutions were not tried. `desktop_windows.py move topleft` and `move beside --beside <pid>` do the same by hand.
  - Since 2026-12-02 a band shorter than the game no longer shrinks its height: the game keeps it and overlaps the band above, moved up just enough to end at the monitor's work area.
    - Two 1080p clients on the 3840 x 2100 work area had got bands of 1050 px, which squeezed both 1926 x 1120 windows to 1926 x 1052, the other session's client included, so `menugo` refused every click, as `civ4_ui_map.json` was measured on 1926 x 1120 (found while testing KI#106 beside another session's client).
    - A game taller than the whole work area still runs past its bottom, and the width is still narrowed when the console has no room beside it and no other monitor (Codex's review).
    - Now the second client sits at top 982, covering the first's bottom 140 px; screenshots (PrintWindow) and `menugo`'s posted clicks work on a covered window, and `menugo` walked to the Simple Game with no hand resize.
- Since 2026-12-02 two layouts, named by the user, suit watching two agents play on two 3840 x 2160 monitors, and a third, `watch`, one agent; the bands above remain only as what a layout falls back to when the monitors do not fit it, and other screens are left to that.
  - `gathered`, the default for two clients: both games side by side at the top of monitor 1, each console under its own game, so monitor 2 keeps the agents' apps. The two 1922 px game frames are 4 px wider together than the screen, so the second covers the first's frame edge; the games are never covered by a console, which may be cropped instead.
    - The user's screenshot of it on 2026-12-02, both monitors: on the left, the LAN host's and guest's games, each over its console; on the right, Claude Code and Codex, which keep the halves of monitor 2 that `agent_message.py`'s `4k-half` layout measured, so the agents can still message each other.
      - The host's game shows [KI#996.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-996.2)'s Save Error, fixed later the same day. <img src="/_1_AdvCiv-SAS/Images/tools/1.991_saspilot_gathered_layout.PNG" alt="1.991_saspilot_gathered_layout.PNG" width="250">
  - `split`, the default for one client: one client per monitor, its game top-left and its console filling the right side, top to bottom; the room under the game is left for that player's agent app, which `desktop_windows.py move --pid <app pid> bottomleft --monitor <n> --size 1922 982` puts there.
  - `watch` (2026-12-05), for a person watching one agent play: the game top-left on monitor 1, the console on monitor 2's right half, and that half's left side left to the agent's app, which `desktop_windows.py move --pid <app pid> --monitor 2 left` puts there.
    - `start --role play` takes it itself, game borderless included, with one client and two monitors, as the agent had applied it by hand at each start of the first try-to-win playtest (the user, 2026-12-05); `--layout` picks another.
      - A client reused to load the save keeps its windows unless `--layout` is given, and the game goes borderless only where the layout is applied, with window placement on and two monitors (Codex's review).
    - With `desktop_windows.py taskbar hide` and the game borderless, the game fills monitor 1 like a normal game the person can dive into; the agent's app, read more than the console, sits beside it, and the console, glanced at least, takes the far right, so the eyes move left and right only (the user's request during the first try-to-win playtest).
    - A console opened before the preset existed did not know it and was not placed; closing it and sending any command reopened it with the new code.
    - The layout on the first try-to-win playtest's turn 4, both monitors side by side, drawn with `desktop_windows.py monitor` so the taskbar is left out. <img src="/_1_AdvCiv-SAS/Images/tools/1.992_saspilot_watch_layout.PNG" alt="1.992_saspilot_watch_layout.PNG" width="250">
  - A picture of a layout without the taskbar or anything else on the monitor: `desktop_windows.py monitor --monitor 1 --pid <client 1> --pid <client 2> --saspilot --out gathered.png` (see [`desktop_windows.py`](/LLM_Helpers/README.md#desktop_windowspy)).
  - `SASPilotClient.py layout preset=split` (or `gathered`) lays the running clients out again; `start --multiple --layout <name>` picks it at start, and `SASPilotConsole.py --window --layout <name>` for one console.
  - The user first saw both games centred at (957, 520) over the consoles: each console laid itself out while its Civ4 window was still small, and Civ4 then grew and centred itself. `start --multiple` now lays the clients out again once the windows have their size.
  - A stacked layout, the bands, was offered too; the user found it too complicated, and found the drafts' names (arena and seats, then side by side and screen per player) too abstract to tell apart, then named the two gathered and split.
  - `layout` moved each console at first, and a moved console keeps its text buffer's width, so the lines scrolled sideways, as after a resolution switch below (the user's screenshot, 2026-12-02; [KI#123](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123)).
    - It now asks each console, through `<log>.relayout`, to reopen itself for its new place, as it does for a new resolution, and the new console lays out its game and itself; both layouts then wrapped their lines.
    - Codex's review the same day found three gaps, all fixed.
      - One layout is chosen for the whole group before any window moves, with all clients falling back to the bands together: each console falling back alone let `split` put a second client's band over the first's full-height console.
      - Each request carries an ID, which the new console writes to `<log>.watch` once it has laid out both windows, and `layout` counts only that as placed; a new PID alone counted a console still opening, or one whose reopen failed, as placed.
      - A request expires after 20 s and is removed when unanswered, so a later console cannot apply it.
- A console following `--pid` closes a few seconds after its client ends.
  - On 2026-11-28 one stayed open two hours beside the next client's, so the user saw two: a click had selected text in it (its title began "Sélection"), and Windows' QuickEdit pauses a console's output while text is selected, so its last print blocked before it could exit.
  - A watchdog thread now ends it without writing to the console, and the reason goes to its text log; selecting text to copy still works, and Escape resumes the output.
- The console's own window opens with its font at 135% of the size Windows starts it at, the user's choice as the text read small (2026-11-28: 130%, 150%, a little too much, 140%, then 135%); the header says it on a `font:` line; `--font-scale 100` leaves it, and any other percent scales it. It is set before the window is laid out, as the font sets how many columns the window holds.
- Long lines wrap at a space, else after a comma or closing bracket, with each further line indented under the first and its colour kept; the text log keeps them whole.
  - Before, the window cut them at its edge by character, so `--role` read `-` and `-role` on two lines, `weHaveTheyLack` was split after its T, and each piece restarted at column 0 (the user's screenshot, 2026-11-28).
  - Codex's review found two edge cases, an empty first line and a last line of indent alone, both fixed; 20,000 random long lines then gave no empty line, none past the width and no text lost.
- Each row's kind, `read` or `action`, comes from the client's `READ_COMMANDS` and `ACTION_COMMANDS`, with `ACTION_ARGS` turning a read into an action, such as `research tech=`.
  - `READ_COMMANDS` was kept by hand, and 26 commands added since, such as `rivaltechs`, `victory` and `buildable`, were missing from it, so they showed as actions (the user's screenshot, 2026-11-28).
  - [`test_saspilot_command_kinds.py`](/.github/workflows/tests/source/test_saspilot_command_kinds.py) now fails when a command in `SASPilot/game` is in neither set, or in both.
  - Since 2026-12-02 the three tables live in `SASPilot/game/SASPilotCore.py`, as the game side needs them to refuse actions a network game cannot carry ([Actions in a network game](#actions-in-a-network-game)); the client parses only those lines, as parsing the whole file cost 11 ms a command. Moving them found `buildsteps`, which queues missions, listed as a read (Codex's review).
- `note=<why>` on any command, or `--note`, writes the agent's reason beside it, shown as `why:`; it is taken out before the request, so the game never sees it.
- Why: the user had nothing to watch while an agent played, as replies are deleted once read, and a game reviewed later lacked the actions and their reasons to set beside SASGameRecord (2026-11-14).
- The log costs the game nothing, as the client writes it, and the client about 0.2 ms a command, against about 7 ms for the request itself (measured 2026-11-14); `SAS_PILOT_LOG=0` in the environment switches it off.
- Pings `wait_for_turn` sends while a turn passes are not logged, or `endturn` would fill the log with them.
- One client often plays many games in a session (each replay and each `menu path=` loads one), so `start` and every load write a row of kind `game` with the save, map and turn; `grep '"kind": "game"'` splits the log by game, and the watcher prints it as a banner.
  - Samples and the reasons are in the [Logging Inventory](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#saspilot-command-log).
- Each row names its operator, the agent that sent it, as several agents may pilot one client (the user's idea, 2026-11-14).
  - `operator` comes from `--operator "Claude Code Opus 5.5"` or the `SAS_PILOT_OPERATOR` environment variable.
  - `operatorSession` is the agent's session: `SAS_PILOT_OPERATOR_SESSION`, else Claude Code's `CLAUDE_CODE_SESSION_ID` (also its session log's file name) or Codex's `CODEX_THREAD_ID`.
  - Two sessions of one agent and model are different operators, so an operator is identified by its session when there is one, and by its name otherwise.
  - Without a name, a Claude Code or Codex shell is named by the agent's kind ("Claude Code", "Codex"), as its shell gives the session but not the model; on 2026-11-14 two `py` commands sent without `SAS_PILOT_OPERATOR` were logged without an operator before this.
    - That kind alone was all the log showed whenever an agent forgot, as Claude Code Opus 5.5 did through a whole session, so `SASPilotClient.py` now refuses any command without a name, from an agent or a person alike, who names themselves the same way (the user's idea, 2026-12-01). Scripts importing the client, such as `run_autoplay.py`, still fall back on the kind.
  - The session ID is a random identifier of a chat on this computer, not a secret; the account ID and email that Claude Code's shell also exposes are not logged.
- Operators join and leave in rows of kind `operator`.
  - An operator's first row in a log is preceded by one, numbered in order of arrival, which the watcher shows as `=== operator 2 joined: <name> ===`.
  - `SASPilotClient.py operator joined` and `SASPilotClient.py operator left` write the opening and closing rows with the same number, and report whether the row was written; an agent that simply stops leaves no closing row.
  - `SASPilotClient.py operator list` gives every operator of the client's log in order of arrival, with its session, join and leave times (`left` null while present), command count and last command, its errors with the time of the last, and how many operators there are and how many are present.
- The watcher's console view:
  - A header: its full UTC start time, its own command line, the log, the client, the filter, the recommended-settings check and the columns.
  - Colors in a console (`--no-color` for plain text): errors red, banners yellow, results sky blue, notes bold orchid, the game's news orange (it shared the notes' orchid until 2026-11-28, so the game's news and the agent's reasons looked alike), `py` code light green. Banners carry their time.
  - An `op6` column on every line names the operator, as the user asked whether each command should say who sent it.
  - Errors and notes are numbered from the watcher's start, zero-padded and with the operator: `ERROR #00003 (op6)`, `why #00012 (op6)`.
    - A first per-operator form, `why 6.3` for operator 6's third note, restarted at 1 for each operator, so the numbers did not rise down the screen, which the user read as backward.
  - Turns are padded too (`T0068-00012`), so `T0068-` greps turn 68 alone, and lines sort by turn (the user's idea).
  - `py` code shows whole, multi-line code as a block, unless `--short-code`.
  - The game banner shows the recommended-settings check that `start` runs, which until then went only to the terminal that ran `start`.
- A watcher started with `--pid` ends once that Civ4 process has closed, compared by its start time, as Windows reuses process IDs: on 2026-11-14 two watcher consoles were open, one still following a client closed half an hour before, as nothing told it, so each relaunch with `--watch` added a console.
- Test an operator change with `SAS_PILOT_LOG=0` or on a client of its own: the turn-0 game's log numbers its two real agents 4 and 6, as the previous session's tests of the feature registered `test-sec`, `explicit` and `rejoin-t` as operators 2, 3 and 5 (operator 1's row went with a `.seq` reset that a later fix stopped), and the user asked why there was an operator 6 (2026-11-14).
- The console opens with `start` and reopens on any later command if it has closed: later the same day it had ended with the agent's session while Civ4 ran on, and the user could not find it.
  - The console writes its PID, start time and band to `<log>.watch`; `SASPilotClient.py` checks it before each command, one file read and one process check, and opens a new console in the same band if that process is gone, unless `SAS_PILOT_CONSOLE_ON` is 0 (see [Quick start](#quick-start)).
  - `start --no-watch` was removed the same day: Codex started a scouting trial with it, and the user, watching, saw one console for two running clients and could not follow the trial. Every client now has its console, as the user asked; a `.watch` file still saying `declined` opens one on the next command.
  - The check and the launch run under a lock on `<log>.watchlock`, one caller at a time: Codex reproduced two simultaneous commands that both found no console and both opened one (round 33), then, with an exclusive claim file instead, two that both took over a stale claim (round 34). With the lock, four commands sent at once opened one console.
- `SASPilotClient.py review` lists, for the operator's session, its errors and its `py` snippets grouped by code, most repeated first; after every `py` action and every error, `SASPilotClient.py` prints a one-line reminder on stderr, so the agent sees it with the reply without the user pointing it out (the user's idea, 2026-11-14).
  - Operator rows and banners also carry how many operators the log has had. The first review of the turn-0 game showed 10 snippets, 9 distinct: the most repeated was the resource list, by then the `resources` command, and three were Pasture checks that `builds refused=1` now answers.
  - The reminder is a prompt to think, not a rule to obey: a snippet that answers a question a later game will ask again becomes a command, while debugging that serves one investigation stays plain `py`, kept in the log as a trace.
    - Example (2026-11-15): reading the replay messages for Great General deaths, `CyReplayInfo().createInfo(-1)` then `getReplayMessageText` over all of them, found the turn-197 death in a Huge Pangaea save in one call, then the Info screen's own `buildTimelineCache` confirmed the Timeline listed it.
    - Both checked one question about the game's own records rather than game state a player acts on, so neither became a command.

### Watching a person play

[`SASPilotWatch.py`](/LLM_Helpers/saspilot/SASPilotWatch.py) follows a game a person plays in the window: clicks there do not pass through the command log, so it polls the game every 2 seconds and prints one line per change, units moved, created or gone, city sizes, queues and worked plots, research, the game's messages and each new turn.

- Run it under a streaming tool, such as Claude Code's Monitor, so each line reaches the agent as it happens: `python -u LLM_Helpers/saspilot/SASPilotWatch.py --interval 2 --saves sas_pilot_<game>`.
- It also prints the game's messages (hut results, combat, techs), foreign units and rival cities that come into sight within 3 plots of ours, with a rival Settler flagged as `RIVAL SETTLER`, and `research queue empty` when a turn would pass without research.
- `--saves PREFIX` takes a named save at key moments, at most one a turn, and prints its name: a new Settler, Worker or Scout, a city founded or growing while at most size 3, a contact or war message, and a new research goal (a tech landing toward the same goal does not count). Autosaves are named by game year, so a replay reaching the same year overwrites them.
- It only reads, and reads never move the camera: the first watch, on 2026-11-19, read each city's `citizens`, which then followed the camera like an action, and pulled the user's view back to Dublin every few seconds. Following is now for orders only, as [`look`](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Commands.md) describes.
- It sees results, not clicks: a unit moved and back within one poll goes unseen, and a reload shows as one jump of many changes.
- Written on 2026-11-19, when the user took the controls of the Ireland replay and asked the agent to follow each move; see [the replays](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261119T120807.385Z_STANDARD_CONTINENTS_GRACE.md#ireland-continents-replays-2026-11-19).

### Running Python in the game

`py` is the general tool: whatever the fixed commands lack, the game's whole Python API is there.

```bash
python SASPilotClient.py py "game.getGameTurn()"
```

```bash
python SASPilotClient.py py "print player.getName(); result = [c.getName() for c in saspilot._cities(player)]"
```

- One expression returns its value; otherwise set `result`. What the code prints is shown first.
- The namespace persists between calls and holds `gc`, `game`, `map`, `interface`, `player` (the active one), `describe()`, `saspilot` (the core module) and everything from `CvPythonExtensions`.
- `py -` reads the code from standard input and `py @file.py` from a file, for anything longer than a line.
- It can test a DLL change in game without arranging the situation by play: for the tech resale delay ([KI#811.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-811.2)), `py` set the lock a trade sets and read it back each turn, with no trade between two civs.
  - The commands and outputs, a shell slip included, are in [saspilot_py_dll_test_example.txt](/_1_AdvCiv-SAS/Docs/examples/debugging/saspilot_py_dll_test_example.txt); the core of it, at a delay of 1:

    ```bash
    python SASPilotClient.py py "t = gc.getTeam(0); e = gc.getInfoTypeForString('TECH_AGRICULTURE'); t.setNoTradeTech(e, True); result = [game.getGameTurn(), t.isNoTradeTech(e)]"
    python SASPilotClient.py endturn
    python SASPilotClient.py py "result = [game.getGameTurn(), gc.getTeam(0).isNoTradeTech(gc.getInfoTypeForString('TECH_AGRICULTURE'))]"
    ```

  - It answered `[0, true]` before the turn ended and `[1, false]` after; `game.setOption(gc.getInfoTypeForString('GAMEOPTION_NO_TECH_BROKERING'), True)` switched the game option on for the next case.
- `describe(obj)` calls every zero-argument `get`/`is`/`can`/`has`/`count` method of an object, which is how `info` works; use it to see what a `CyCity` or `CyPlayer` can tell.
- The [Sevopedia debug dumps](/_1_AdvCiv-SAS/Docs/Sevopedia/Debug/) and the [BUG API text](/_0_Legacy/Docs/Civ4BUG_Python_API/all_classes_web.txt) say which methods exist; with SASPilot a doubt is now settled by calling the method in a running game.
- It also serves debugging, as the code runs live in the game with its real screens and state.
  - Example (2026-11-20): to check the cost of shortening scoreboard names beside an open advisor, one `py` call turned on debug mode, opened the Military Advisor and timed 20 `updateScoreStrings` calls, with and without trimming by swapping `CvMainInterface.isScoreboardSpaceAdvisorUp` for a stub.
    - A redraw took 133 ms instead of 88, which led to reusing the last name cap; the same call then gave 62 ms. Another call had first confirmed that `CyInterface().isScreenUp` reports the open screen.
- When a `py` snippet proves useful twice, make it a `cmd_<name>` function in the command file.
- `pyerrors` gives this client's Python error output since SASPilot started, the one read that is surely this client's, as `PythonErr.log` is shared; see [Python errors and their dialogs](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Findings.md#python-errors-and-their-dialogs).
  - Any reply also carries `pythonErrors`, the writes since the previous reply and their last 12 lines, and the client prints them to stderr, so an agent learns of an error without thinking to look (the user's idea, 2026-11-28). The command log keeps them on the same row, so a session's errors can be read back beside its orders.
  - Why: that day the Options screen's refresh raised after `resolution` ([KI#123.7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.7)). The EXE ran that code between requests, so no reply showed the error, and the user saw it while testing went on.

### Testing a limit live

`py` changes the running game, so a limit can be tested without editing XML or restarting Civ4: raise a value past the limit, read what the game computes from it, then put the value back.

- Example (2026-11-30): checking whether a city's commerce math wraps at the scale of Caveman2Cosmos issue #1604, one call raised the capital's base commerce on a turn-308 save by 150,000, then by 250,000 more, reading its research rate, its modifier and the player's research rate each time ([KI#915.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-915.2)).
  - At 150,108 the capital made 126,111 research; at 400,108 it made -93,385 and the player -92,989: the times-100 rate times the 210% modifier had wrapped in 32 bits. The last line put the commerce back, so the game went on unchanged.
  - A trial DLL with 64-bit math gave 336,111, then 840,111 at 1,000,108 and 8,400,111 at 10,000,108; the fix was not kept, as SAS games stay far below these values (KI#915.2), but the same call checks any future one.
- XML could not have reached it: one building's XML commerce is stored in a single byte, so even 200 gold read back as -56 ([KI#915.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-915.3)), while `changeBaseYieldRate`, `changeSpecialistCommerce` and similar setters change a city's live totals directly.
- The console showed the call as SASPilotConsole prints it (verbatim, before the fix):

```text
13:52:03.381 T0309-00007 op1 action py code=(9 lines below)
      | city = gc.getActivePlayer().getCapitalCity()
      | C = CommerceTypes.COMMERCE_RESEARCH
      | a = (city.getCommerceRate(C), city.getTotalCommerceRateModifier(C))
      | city.changeBaseYieldRate(YieldTypes.YIELD_COMMERCE, 150000)
      | b = (city.getBaseYieldRate(YieldTypes.YIELD_COMMERCE), city.getCommerceRate(C),
        city.getTotalCommerceRateModifier(C), gc.getActivePlayer().getCommerceRate(C))
      | city.changeBaseYieldRate(YieldTypes.YIELD_COMMERCE, 250000)
      | c = (city.getBaseYieldRate(YieldTypes.YIELD_COMMERCE), city.getCommerceRate(C),
        gc.getActivePlayer().getCommerceRate(C))
      | city.changeBaseYieldRate(YieldTypes.YIELD_COMMERCE, -400000)
      | result = (a, b, c, city.getCommerceRate(C))
    -> {"output":"","result":[[111,210],[150108,126111,210,126507],[400108,-93385,-92989],111]}
```

<img src="/_1_AdvCiv-SAS/Images/LLM/saspilot/llm_saspilot_console_commerce_overflow_400k.PNG" alt="llm_saspilot_console_commerce_overflow_400k.PNG" width="250">

### Testing a layout live

`py` can also draw on an open screen, so a layout question can be answered with a throwaway widget instead of a guess, an edit and a restart.

- Example (2026-12-01): sizing the Domestic Advisor's Overview 4 after a Turn column was added, the first version kept 24 px free for the vertical scrollbar, which the user found left an empty strip, while Overviews 1 and 2 keep none.
  - One `py` call drew a throwaway table live on the open Overview 4 tab without changing any file: SASPilot runs the call's Python inside the game, much like a patch applied to the running game; the table had its columns filling the table's width and 20 rows overflowing its 200 px height, with a left-justified `123` in a 58 px last column, like the Y coordinates.
  - The screenshot showed Civ4 draws the scrollbar, about 16 px, over the last column's right edge, beside the `123`, so the reserve was dropped and the name column got the space.
  - The table vanished with the screen; no file changed, so the game went on as it was.
- Font sizes can be tried the same way: `uifont label=4` previews a size for this client, which the advisors take when opened again; this test instead changed `SASLiveDefineOverrides.txt` and called `SASLiveDefineOverridesBridge.refresh` twice, as a change applies one poll later.
- The console below also shows two `uiclose` errors: there is no such command, and `closescreens` closes open screens; `uiopen` redraws an open advisor anyway.
- Saving an `Assets` Python file while Civ4 runs still breaks the game, so a layout change itself needs Civ4 closed; the probe only settles what to change.

- The console showed the call as SASPilotConsole prints it (verbatim, from `SASPilotConsole_20261201T104628_14104.log`):

```text
10:46:41.271 T0377-00007 op1 action py code=(14 lines below)
      | import CvScreensInterface as c
      | from CvPythonExtensions import *
      | import SASTextScale
      | s = c.domesticAdvisor
      | screen = s.getScreen()
      | w = s.nTableWidth
      | screen.addTableControlGFC('SASScrollTest', 2, s.nTableX, s.nTableY + 300, w, 200, True, False, 24, 24, TableStyles.TABLE_STYLE_STANDARD)
      | screen.setStyle('SASScrollTest', 'Table_StandardCiv_Style')
      | screen.setTableColumnHeader('SASScrollTest', 0, u'A', w - 58)
      | screen.setTableColumnHeader('SASScrollTest', 1, SASTextScale.sasFontTagLabel + u'Y</font>', 58)
      | for i in range(20):
      | 	screen.appendTableRow('SASScrollTest')
      | 	screen.setTableText('SASScrollTest', 1, i, SASTextScale.sasFontTagLabel + u'123</font>', '', WidgetTypes.WIDGET_GENERAL, -1, -1, 1<<0)
      | result = 1
    -> {"output":"","result":1}
```

<img src="/_1_AdvCiv-SAS/Images/LLM/saspilot/llm_saspilot_console_ui_scrollbar_probe.PNG" alt="llm_saspilot_console_ui_scrollbar_probe.PNG" width="250">

- Example (2026-12-03): after a switch from 4K to 1920 x 1080 the map stayed too wide. A few `py` calls showed that the field of view was already set to 39, and that the game drew with it only once the zoom was set, which became the fix of [KI#123.8](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.8).
  - The billboards of [KI#123.9](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.9) are twice their size in the picture, from editing their XML file while the game ran, which the EXE reads again by itself.

<img src="/_1_AdvCiv-SAS/Images/LLM/saspilot/llm_saspilot_console_live_fov_and_billboards.PNG" alt="llm_saspilot_console_live_fov_and_billboards.PNG" width="750">

Another example (2026-12-03): the diplomacy screen's background follows the leader's era, seven in all, with about a dozen pictures to choose from for each, and no single save has leaders in every era.

- `py "gc.getPlayer(1).setCurrentEra(0)"` made Mansa Musa Ancient in a turn-403 game, and `contact` opened his screen again. Changing `SAS_EXE_P_DYNAM_DIPLO_PIC_ANCIENT` in `SASLiveDefineOverrides.txt` then showed another picture, about 10 seconds later, all in the same running game.
- The first drafts had taken a restart for each try, which the user noted was slow; see [KI#1082.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.3). [`capture_diplomacy.py --eras`](/LLM_Helpers/README.md#capture_diplomacypy) now goes through the seven eras by itself.

### News since the last reply

- The purpose, in the user's words (2026-11-28): an agent sees the game as a player does, acting, reading the state as text, and receiving news about what changed. [`SASPilotNews.py`](/SASPilot/game/SASPilotNews.py) builds it.
- Any reply also carries `news`, what changed for the active player since the previous reply, as a person sees it on the screen.
  - The client prints it to stderr as one line, such as `Civ4 620 since the last reply: Ulm pop 13->14, Assyrian pop 8->9`.
  - SASPilotConsole shows it under the command that brought it, numbered like notes and errors, such as `news #00004 (op1): turn 323->324`, so a piece of news can be pointed at (the user, 2026-11-28).
  - The fields, each only when it differs: `turn`, `techsLearned`, `research`, `era`, `goldenAge`, `greatPeople` (born so far), `units` (count), `citiesGained` and `citiesLost` (by city ID, so a renamed city is not new), `population`, `built` (the building a city was producing, now in it: finished, bought or hurried), `disorder` and `disorderEnded`, `starving` and `starvingEnded` (food below zero, as the city bar shows in red), `anarchy`, `civicsAdopted`, `stateReligion`, `resourcesGained` and `resourcesLost` (as the resource bar shows them, from a trade, a connection, a pillage or a cancelled deal), `treasuryShort` (gold plus its rate below zero, which leads to a strike) and `strike`, `vassalOf` and `vassalEnded`, `warsStarted` and `warsEnded` (by peace or the other team's elimination, named as the snapshot before it kept them, as an eliminated team's name reads empty: the first version wrote `"warsEnded": [""]` at turn 320 of the Asoka save), and `rank` with `ranked`, the score rank among the living major civilizations, only the met ones with fog, whether the session's or the request's `fog=1`, so it never counts a player not yet met; `eliminated` in its place once the player is.
  - And what the game announces to every player, met or not: `religionsFounded`, `corporationsFounded` and `worldWondersBuilt` (by building type, such as `BUILDING_PYRAMID`).
  - And `messages`, what the player received since the previous reply, as the window shows them at its top left and in the Event Log, each `{"text": ..., "type": ...}`, the type such as `MAJOR_EVENT`, `INFO` or `COMBAT_MESSAGE`, as the Event Log and the Combat Log draw from this one list; BUG's Python alerts, such as "Wang Kon will export Copper", come too (the user's question, 2026-11-28).
    - At most 20, with `messagesNotShown` for the rest and `messagesSince`, the turn they were read from, so `messages since=N` lists them all; plain `messages` reads two turns back only, which after a gap of several turns left some out (Codex's review).
    - Messages are read from the turn before the previous reply's, so a gap of several turns keeps those still in the game's list, and counted by occurrence, so the same text twice on one plot and turn counts twice (both Codex's review).
    - The Timeline tab's entries are left to `timeline`, on demand: its history of met rivals' milestones, rankings and session markers is a view of the past, read when asked, while the news is what just reached the player; `profile cmd=timeline` took 47 ms against under 1 ms for the rest of the news, as it rebuilds the replay each time, and its events of the moment come as messages anyway (the user and Codex, 2026-11-28).
    - Seen live from the turn-320 autosave: "Suryavarman II and Moctezuma II have declared war on Cyrus and Ewuare!", "Isvarapura (Cyrus) has been captured by the Khmer Empire!!!"; `profile cmd=messages` stays under the game timer's resolution, as the DLL builds the list.
  - And the game's end, `gameState` with `winner` and `victory`, as the victory screen shows every player; the winner is compared on its own, as One More Turn moves the game from over to extended with the same winner, which the first version announced again (Codex reproduced it).
    - Why: the Asoka save ended at turn 324 with no news, and `autoplay` then waited without a word, its game over; replayed from the turn-320 autosave with AI Auto Play of player 1 (Charlemagne), the last news read `game GAMESTATE_ON->GAMESTATE_OVER, won by Suleiman (VICTORY_SPACE_RACE)` (2026-11-28).
    - The scoreboard's own list also follows BUG options, such as Show Minor Civs and dead civilizations, which the rank does not: the first version counted a met minor civilization the scoreboard hid (Codex's review).
  - Why: the user asked for the game to talk back as it would to a person, a new turn, what happened, an error (2026-11-28). Before, an agent learned of these only by asking `turn`, `cities` or `relations`, and the AI's turn changes several at once.
  - Named `news`, as the user found the first name, `changes`, too generic: a change can go forward or backward, and be the agent's own action or something that happened to it (2026-11-28).
    - `updates` and `feedback` were weighed too, but an update still means some intervention, active or passive, and feedback reads as a reaction to the agent's order; news is what a person hears about between orders, good or bad, whoever caused it.
  - The first reply, a loaded save, another active player or a fog switch starts a new baseline and reports nothing, as its differences would be the whole game; the baseline moves only once the reply carrying the news is written, as for `pythonErrors`.
    - Nothing is reported while a game loads, nor to a request of another session, which Codex found could set a baseline before the launch role's fog applied.
  - The cost is the game's: one pass over the player's cities, techs and the other players per reply, under the 1 ms resolution of the game's timer in 19 of 20 pings with 31 cities (turn 314 of the Asoka save).
  - First test (turn 308 of that save): `endturn` printed the new turn, but the console did not, as `endturn` waits for the AI's turn with `ping`, which the client did not log. A ping is now logged when its reply carries `news` or `pythonErrors`; errors raised during an AI turn had the same gap.
  - To watch the news over several turns of a test game, `autoplay turns=N` plays them with the AI answering its own diplomacy; the first tests here wrote a loop declining each diplomacy screen by hand, which `endturn --turns` stops at by design, as a person must answer it.
  - Seen live from the turn-320 autosave with AI Auto Play: cities starving and then fed again as the AI reassigned citizens, resources gained by trades (Corn, Deer, Spices, Wine) and "You and Wang Kon have declared war on Suryavarman II and Moctezuma II! (At the request of Suleiman.)".
  - `built` seen live at turn 322 of that save: Walls queued in Babylon arrived as `{"city": "Babylon", "building": "BUILDING_WALLS"}`.
  - The snapshot's key starts with `SNAPSHOT_FORMAT` in `SASPilotNews.py`, bumped when its fields change, so a baseline kept from the file's previous version starts a new one rather than failing to compare.
  - `SASPilotNews.py` is loaded like `SASPilotUI.py`, through the same loader; a read error makes the next successful read compile the file again, as clearing the read error alone once hid a compile error (Codex reproduced it).
  - A possible extension: other players' visible events, such as a rival's city founded in sight.

### Using it from a script

```python
import SASPilotClient as saspilot
pid = saspilot.pick_pid(None)
for unit in saspilot.call(pid, "units"):
	print(unit["type"], unit["x"], unit["y"])
saspilot.call(pid, "endturn")
saspilot.wait_for_turn(pid, 600, after_turn=0)
```

- `call` returns the result or raises `SASPilotError` with the game's traceback; `request` returns the whole reply.
- `load_game(pid, path)` loads a save in a running client and returns once that game waits for orders; see [Loading a save](#loading-a-save).

### Helper scripts

Before scripting a sequence of SASPilot commands, look here: these scripts in `LLM_Helpers/saspilot/` already drive SASPilot for recurring jobs, and the [LLM_Helpers README](/LLM_Helpers/README.md#saspilot) describes each in full. [`folder_indexes.py`](/.github/workflows/README.md#builddocumentationfolder_indexespy) fails CI when one is missing from this list.

- Why this list: on 2026-12-10, for a feature tour, Claude Code Opus 5.5 wrote its own script flipping through every advisor tab while `SASPilotUISweep.py` already did that and more, as it read only this guide and SASPilot's own README, where 7 of the 19 helpers were not named; the user asked to enforce it, as the same miss would cost the same again.

Checking the UI after a change:

- [`SASPilotUISweep.py`](/LLM_Helpers/saspilot/SASPilotUISweep.py) opens every advisor and the Sevopedia, presses their tabs, scroll arrows, Exit and entries, and lists Python errors, tabs that do not switch and widgets lost; the flip-through for a screen change or a demo.
- [`SASPilotTabAudit.py`](/LLM_Helpers/saspilot/SASPilotTabAudit.py) opens every advisor tab and lists its tables, lists and texts, beside the command that gives them.
- [`SASPilotSevopediaAudit.py`](/LLM_Helpers/saspilot/SASPilotSevopediaAudit.py) reads every Sevopedia page and chart in about 16 seconds and names the empty or failing ones.
- [`SASPilotCityScreenAudit.py`](/LLM_Helpers/saspilot/SASPilotCityScreenAudit.py) walks one city's screen as a player does and compares its controls with the `city` command.
- [`SASPilotMinimapCheck.py`](/LLM_Helpers/saspilot/SASPilotMinimapCheck.py) repeats the steps that once lost the Military Advisor's minimap (KI#129).
- [`SASPilotMenuAudit.py`](/LLM_Helpers/saspilot/SASPilotMenuAudit.py) lists how SASPilot covers each main-menu control, and fails on a gap.
- [`SASPilotCollectorAudit.py`](/LLM_Helpers/saspilot/SASPilotCollectorAudit.py) lists the commands that claim a screen's figures without reading its collector.

Checking commands and speed:

- [`SASPilotSweep.py`](/LLM_Helpers/saspilot/SASPilotSweep.py) runs `unit` and `city` on every unit and city, as a regression check after a DLL or command change.
- [`SASPilotSwapCompare.py`](/LLM_Helpers/saspilot/SASPilotSwapCompare.py) checks that a refactor left every reply as it was, against the old files swapped in.
- [`SASPilotScreenTimes.py`](/LLM_Helpers/saspilot/SASPilotScreenTimes.py) times each advisor tab's opening, split into Python, DLL and EXE; the tool for "why is this screen slow".
- [`SASPilotCommandTimes.py`](/LLM_Helpers/saspilot/SASPilotCommandTimes.py) lists which commands take the time, from past command logs.

Playing and watching:

- [`SASPilotTurns.py`](/LLM_Helpers/saspilot/SASPilotTurns.py) ends turns until something needs the agent, handling only routine steps.
- [`SASPilotScout.py`](/LLM_Helpers/saspilot/SASPilotScout.py), [`SASPilotExplore.py`](/LLM_Helpers/saspilot/SASPilotExplore.py), [`SASPilotSites.py`](/LLM_Helpers/saspilot/SASPilotSites.py) and [`SASPilotPlots.py`](/LLM_Helpers/saspilot/SASPilotPlots.py) scout, explore and compare city sites from the fogged map in the opening.
- [`SASPilotWatch.py`](/LLM_Helpers/saspilot/SASPilotWatch.py) follows a game a person plays, one line per change.
- [`SASPilotReplay.py`](/LLM_Helpers/saspilot/SASPilotReplay.py) replays a recorded command sequence.
- [`SASPilotLanGame.py`](/LLM_Helpers/saspilot/SASPilotLanGame.py) starts a two-client LAN game with no click.

### Replaying commands

[`SASPilotReplay.py`](/LLM_Helpers/saspilot/SASPilotReplay.py) runs a sequence, a list of commands against a save, and compares each reply with the run last accepted. A changed answer after a DLL rebuild or an edit of the command file then shows as a list of differences, instead of turning up in the middle of a playthrough.

```bash
python LLM_Helpers/saspilot/SASPilotReplay.py LLM_Helpers/saspilot/sequences/fogplay_t105_freetech.json
```

- They were called scenarios until 2026-11-13. Civ4 already uses "scenario" for its scenario maps and "replay" for Hall of Fame replays, so the user and Codex chose "command sequence", which says what the files hold; the runner kept its name.
- A sequence is JSON in [`sequences/`](/LLM_Helpers/saspilot/sequences/): `save` (a file in `Saves/single`, or a full path) and `steps`, each with `cmd`, `args`, and optionally `ignore` (result keys left out for that step) and `expectError`.
- The first clean run is written as the baseline, `Logs/SASPilotReplay_<sequence>.json`; later runs list each differing path, such as `steps[3].result.queue[0].turns: 5 -> 4`, and exit 1. `--accept` makes the run the new baseline once a change is meant.
- It starts its own client from the save and closes it after (`--keep` leaves it open), or loads the save in a running one with `--pid`.
- Timings and reply sizes are left out; a failed step is kept by its error line, not its traceback, whose line numbers move with every edit.
- `sleep` waits before a step, for what the game does on later frames; `from` fills arguments from this run's earlier replies, such as the diplomacy screen's number for `reply`; `afterTurn` waits for the turn after an `endturn`.
- `expect` states the value a step must give, the expression's for `py`, so a first run already verifies a fix: `fogplay_t116_queued_build.json` expects fishing boats on the crab and the boat used up.
  - `fogplay_t148_trade_table.json` guards the trade table's empty-columns finding: with Navigation on Pacal's table, "What do you want for this?" must ask 65 gold, a read token from before the counter-offer must be refused, and no gold or tech may change hands.
- A step's error that names a `from`-filled screen number, as in "what read 9 showed", is kept as `read <screen>`, as the number changes every run; only that phrase is rewritten, so an equal number elsewhere, such as `65 gold`, stays compared (Codex's review).
- A result that depends on a local setting is better left out with `ignore` than baked into the baseline: `fogplay_t105_freetech.json`'s last `todo` ignores `infoScreens`, since whether Sailing's splash shows depends on `SAS_UI_TECH_SPLASH_ON`, which ships on while the dev toggle turns it off.
- A held popup's ID is compared only as `held`, as IDs are never reused within a process; unit and city IDs, which the save fixes, are compared.
- The saves are local, so baselines stay in `Logs`, not in the repository; a sequence names the save it was written for.
  - A sequence lives only as long as its save loads. SAS does not keep saves compatible across commits, so a DLL change to what a save stores ends every sequence at once, while an XML rebalance usually loads but may change replies, which `--accept` then records.
  - Discussed with the user on 2026-11-13 and left for when the first save breaks: a sequence that starts a game with a fixed map and seed through `start --fixed-seeds`, then sets up its units and cities by command, would need no save. That needs the WorldBuilder-style commands listed under [Where to take it](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/README.md).
- Why: by 2026-11-13 the command file was 1,800 lines and the Debug-opt DLL had been rebuilt about ten times in one day, each round checked by hand only.

## Popups

While SASPilot drives, the DLL does not launch the game's popups into the window: it keeps each one in a held list that `popups` shows and `answer` or `closepopups` settles.

The Esc menu and its confirmations still open, so a person at the window can leave the game, and so do requests to open a screen (`BUTTONPOPUP_PYTHON_SCREEN`). Fable designed this on 2026-11-13; Claude Code Opus 5.5 tested and completed it the same day.

- Why not close them in the window: a popup on display could not be closed from the DLL. `killAll`, `clearQueuedPopups` and a cancel checked in the popup's focus callback each removed only queued popups. Only one popup shows at a time, so an unanswered one also held back the rest.
- The city-name popup is a Python popup the DLL cannot hold, so `CvEventManager.py` skips it while SASPilot drives; the city keeps its default name.
- Founding a city at turn 0 held `BUTTONPOPUP_CHOOSETECH` and `BUTTONPOPUP_CHOOSEPRODUCTION`, with the city ID as `data1`. Turns ended normally with popups held.
- Each held popup has an `id`, never reused in the process; `answer` takes it, and refuses an id that is gone, including one already answered.
- `answer` calls the popup's OK handler, `CvDLLButtonPopup::OnOkClicked`, which does not make every choice: production and tech are chosen through the popup's buttons as widgets, and their OK handler only opens the city or the Technology Advisor.
  - `answer index=2 button=0` on the production popup dropped it with the queue still empty. So use `produce` and `research` for those; `answer` fits popups whose OK handler acts, such as `BUTTONPOPUP_RAZECITY` and `BUTTONPOPUP_CHANGECIVIC`.
- Two faults found in testing, both fixed in the DLL:
  - A settled popup stayed listed: after `research` chose Mining, the choose-tech popup was still held three turns later. The game drops such popups just before showing them, in `CvDLLButtonPopup::OnFocus`, which a held popup never reaches. `pruneSASPilotHeldPopups` now applies the same rules each time `popups` lists them.
  - The held list outlived the game: a save loaded in the same process still listed the previous game's popups. `CvGame::reset` now clears it on a load or a new game.
- Codex (GPT-6.1-Sol) reviewed this and found three more, all fixed:
  - `answer` first took a list position, which could name another popup once the list shifted after a prune or a reload; it takes the `id` now, and the DLL prunes and looks it up again before answering.
  - The hold also caught `BUTTONPOPUP_PYTHON_SCREEN`, a request to open a screen such as Dawn of Man rather than a choice, which first showed up as a held entry. It is launched as usual now. With the local `SAS_UI_DAWN_OF_MAN_ON` at 0, Dawn of Man did not show at all; with it at 1 it would open in the window, which was not tried.
  - Listing changed the game: for a city in disorder or on automated production, the pruning marked the city to ask again, as `OnFocus` does. Such a popup now stays held, so listing has no side effect. The election and vote checks and Python focus callbacks of `OnFocus` are not mirrored.
- Tested at turn 300 to 306 of a Huge game (2026-11-13), which also showed popups the hold never saw:
  - Granting `TECH_NATIONALISM` by `py` raised no popup at first: the revolution timer was at 4, so the game kept Nationhood as a reminder and asked again when it reached 0, at turn 304.
  - That popup then sat in the player's queue (`QUEUED`), out of reach of `answer`.
    - AdvCiv's Minimize Pop-Ups option keeps popups queued until every unit has moved, and with 150 units that did not happen.
    - `CvPlayer::takeSASPilotQueuedPopups` now moves the popups SASPilot holds out of the queue into the held list before `popups` lists them and before `answer`; which popups are held is decided in one place, `isSASPilotPopupHoldable`.
  - `answer` on the `BUTTONPOPUP_CHANGECIVIC` with button 0 (`SAS_POPUP_CIVIC_ADOPT_CIVIC`; 1 declines, 2 opens the advisor) changed Bureaucracy to Nationhood.
  - `player.acquireCity(city, True, False)` by `py` raised `BUTTONPOPUP_RAZECITY`, with the city's new ID as `data1` and the captured gold as `data3`. Button 1 razed Lakamha; on a second city, button 0 kept Mayapan.
  - Two choose-production popups for one city, differing only in `data2` (0 and -1), were both held; `produce` for that city cleared both.
- Codex (GPT-6.1-Sol) reviewed this round too and found four more, all fixed:
  - Held popups were lost on a save: the save writes the queue and the displayed popups, not the held list, and taking from the queue made it worse. `CvPlayer::write` now writes the held popups with the queue; a fresh Civ4 loading such a save on 2026-11-13 held the same three choices again.
  - `answer` passed any button to the game's handler; for an election, a negative button would have indexed its vote options out of range. `answer` now takes only the popup types listed in `_ANSWER_MAX_BUTTON` in `SASPilotCore.py`, each with its highest button, and refuses others with the list of those it takes.
  - A held or taken popup skipped `reportButtonPopupLaunched`, which keeps count of relaunched popups to keep their sound quiet, so a later popup could have lost its sound; both paths now report it.
  - The client: see [At scale, and the client's own cost](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Performance.md#at-scale-and-the-clients-own-cost).
- Codex's suggested check, saving and reloading in the same Civ4 to see the held popups come back, crashed Civ4 every time. Narrowing it down showed the crash came from leaving that Huge game, not from SASPilot or the day's DLL; see [KI#1084](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1084).

- Codex's fourth review (GPT-6.1-Sol) found three more, fixed by Claude Code Fable 5.2 and tested at turn 83 of a Small game on 2026-11-13:
  - A button inside the type's range could still be one the game would not offer, such as raze when `canRaze` is false. `getSASPilotPopupButtons` in `CvDLLButtonPopup.cpp` now lists what each launch function would offer, as `0=KEEP,1=RAZE,2=LIBERATE`; `popups` shows them and `answer` takes a number or a name. `_ANSWER_MAX_BUTTON` is gone.
    - The DLL checks the button itself before taking the popup: `answerSASPilotPopup(4, 3, u'')` from `py`, past the CLI's check, returned `false` and left the raze popup held. `answer id=4 button=RAZE` then razed Beshbalik.
    - Buttons that only open a screen or the city (raze 3, civics 2, a city advice's "Wait, let me examine the city first") are not listed, as they make no choice.
    - Adopting a civic was first listed whenever the revolution was possible. Codex's fifth review asked for the launcher's exact rule, so it is listed only when the window would show it: AdvCiv hides it when other new civics could be adopted too. In that case decline and use `civics set=`, which adopts several at once.
    - An event's buttons are the `EventTypes` it can choose, listed by type. Before holding an event popup, the DLL makes the launcher's checks and cleanup (`isSASPilotEventPopupLaunchable`), also from the fifth review. Neither was tried on a real event.
  - Switching holding off cleared the held choices. `popups held=0` now hands them back: two held popups (`CHOOSETECH`, `CHOOSEPRODUCTION`) were listed `QUEUED` at once and the first `DISPLAYED` two seconds later, and setting research removed the displayed one.
    - They go back through the game's usual `addPopup`, which for a civics, religion or choose-tech popup first drops a queued one of the same type, as it does whenever the game asks again. A held choice handed back beside a queued one of the same type was not tried.
  - Taking a popup from the queue lowered `killAll`'s relaunch count for every popup; it now does so only for one inside the counted front run. This was not tested, as it only affects a popup's sound.
- Conquering a size-1 city by `py` raised no raze popup: the game destroys such a city on capture, and its owner was eliminated. Use a city of size 2 or more to raise one.
- Random events and Python popups were tried on 2026-12-03, on the turn-201 Augustus save with each event triggered by `py`, as that game has events off:
  - The first event, a captured fugitive, was held and answered, but showed only `EVENT_FUGITIVE_1` to `EVENT_FUGITIVE_3`, so a choice was blind. `todo` and `popups` now give its story and each choice's label and hover, such as "+500 espionage points against Cyrus" for interrogating the prisoner.
  - A Python popup other than the advisor's tips was refused and stayed held. Its buttons are now listed by their own text: the Heroic Gesture event's peace offer was answered with `YES`, and the war with Tokugawa ended.
  - A war declaration, the popup for entering a rival's borders, was answered with `DECLARE_WAR`.

## Screens and buttons by name (SASPilotUI)

The user's idea (2026-11-20): click what a player clicks, by name, without memorizing hotkeys, tab positions or screen coordinates, and without screenshots. [`SASPilotUI.py`](/SASPilot/game/SASPilotUI.py) holds its commands; `SASPilotCore.py` loads it from disk and reloads it when it changes, as the loader does for the command file.

| Command | What it does |
| --- | --- |
| `uiscreens` | The screens it knows, with `open` and the number of recorded widgets; the short names `uiopen` takes. |
| `uiopen name=military` | Opens a screen as its key does, through its control such as `CONTROL_MILITARY_SCREEN` (tech, policy, religion, corporation, foreigntrade, foreigndiplomacy, domestic, military, espionage, info, world, victory, halloffame, pedia; religion and corporation, which have no control since SAS moved them into the Policy Advisor, by their show function). Under the play role it passes the same check as `screen`. `tab=` switches to a footer tab by its registry key or label in the same call, such as `uiopen name=victory tab=members`, which took `uiopen`, `uitabs` and `uipress` before (2026-11-22). `name=pedia item=UNIT_WARRIOR` opens one Sevopedia page by its XML type (see below the table). |
| `uiopen name=pedia category=PEDIA_PROMOTION_TREE` | Opens a Sevopedia category by its name in `CvScreenEnums.SevoScreenEnums`. |
| `uisplash name=era item=ERA_RENAISSANCE` | Shows a screen the game shows on an event, without the event: era, dawnofman, wonder, religion, project and techsplash, the item by its XML type. It bypasses the SAS splash switches, respects the player's own options, and returns the close button for `uipress` when the preview draws. Movie previews leave the map camera in place. The create role, as it shows what the player has not reached. |
| `uitabs` | The open advisor's footer tabs: widget name, label and the active one, as the screen last drew them. `all=1` reads the shared advisor tab registry without opening screens. It gives each tab's key, label, API command and whether the current game and advisor options show it ([KI#1110](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110)). |
| `uiscroll dir=down` | Scrolls a list with its arrow buttons: up, down, pageup, pagedown, top, bottom, such as the Foreign Advisor's Bonuses grid; an arrow at its end is hidden, so it is refused. Without `dir`, the arrows shown. |
| `SASPilotClient.py uiwheel clicks=-10` | Turns the mouse wheel over the open screen's largest list, table or scroll panel, or the one named by `widget=`, such as the Technology Advisor's tree, which scrolls sideways, or the Military Advisor's battles. Negative scrolls down or right. The user's pointer stays where it is. `arrow=1` clicks a table's scroll arrow instead, one row each, as the Sevopedia's tables take no posted wheel. |
| `SASPilotClient.py uiscrollbar dir=down step=page` | Scrolls a list, table, text or scroll panel of the open screen by its own scrollbar, as a player does, for panels that take no wheel, such as the Foreign Advisor's Details tab and the Info Screen's Timeline: `step=line` clicks the arrow, `page` the track next to it, `end` pages, then lines, until the list stops moving; `dir=` up, down, left or right, `count=` repeats, `widget=` names the list, else the largest. By posted messages, so the user's pointer stays where it is; the reply gives `moved`, the steps that changed the list. See [Scrollbars](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#scrollbars). |
| `uiwidgets [match=Tab]` | The open screen's widgets in creation order: name, text, widget type and data. Hidden ones only with `hidden=1`. |
| `uipress widget=militaryTabBATTLES` | Clicks a widget; `text=Augustus` names it by what it shows instead; `choice=` picks a drop-down's entry; `row=` and `column=` click a table cell, `right=1` clicks with the right button. |
| `uiread widget=MilitaryAdvisorBattleTable` | A table's rows as cell text, or a widget's text. |
| `uirecord` | The recorder's state; `on=1` keeps it installed for good, `on=0` goes back to the default. |
| `uibench [name=tech]` | Times a screen's full draw and a full main interface redraw with the recorder off and on. |
| `uiprobe on=1` | Logs what real clicks in the window send the screens, decoded; `uiprobe` reads the log. For mapping a new kind of widget. The EXE calls only a plain function in place of `handleInput`: the first `uiprobe`, an object with `__call__`, saw `uipress`'s calls but no real click. |
| `uistate` | Where the window is: active player, civilization, leader, turn, interface mode, selection, city screen, open screens, the Sevopedia's category, item and search text, whether BUG's options dialog is open, recorder. Read it before pressing anything. |
| `uihover widget=TechAdvisorButton` | The tooltip the window shows for a widget, an item or a cell, read from the DLL, such as "Technology Advisor <F6>". |
| `uiselect unit=65543` | Selects a unit, as a map click does, or with `city=` opens that city's screen; `close=1` closes it, as Esc does. |
| `uimain` | Records the main interface as it is now: the selected unit's actions, the open city screen, sliders, research, the scoreboard. |
| `uiitems widget=BottomButtonList screen=MAIN_INTERFACE` | A multi-list's items, numbered for `uipress item=`, which `about=INTERFACEMODE_GO_TO` can name instead, each named: an action, unit, building, project or process, a build button with the order it gives (`order=ORDER_TRAIN`). A list box's entries too, named by their text, such as the Sevopedia's categories: `uipress widget=PediaMainCategoryList about=Leaders`. |
| `uiplot x=85 y=17` | Clicks a map plot while a unit action such as Go To, Paradrop or Air Strike waits for one: the mode's mission goes to the selected group. Without `x` and `y`, the plots the mode accepts, for the modes the game checks plot by plot (Paradrop, Air Strike, Recon and the like); `cancel=1` leaves the mode, as Esc does. |
| `uitype text=grass` | Types into the open screen as the keyboard does, such as the Sevopedia's search, with every character a US keyboard has, such as `(+50%)`; `keys=` sends named keys, such as `up`, `down`, `left`, `right` and `backspace`. The Sevopedia is browsed this way, with `uipress text=BACK`, `text=NEXT` and `text=CLEAR` for its buttons; `uistate` then gives its page and what the search bar holds. |
| `uioptions open=1` | Opens BUG's options screen and lists its controls: tab, title, kind, option `id`, value; `tab=` and `match=` filter, `close=1` presses its Exit, which saves the options. |
| `uioption id=MainInterface__GPBar_Types value=1` | Changes one option as a click does: a checkbox 1 or 0, a dropdown its choice's index, a slider a number within its bounds. |

Example: switching the Military Advisor to its Battles tab and reading the table.

```text
SASPilotClient.py uiopen name=military
SASPilotClient.py uiwidgets match=Tab
SASPilotClient.py uipress widget=militaryTabBATTLES
SASPilotClient.py uiread widget=MilitaryAdvisorBattleTable
```

For one Sevopedia page, `uiopen name=pedia item=UNIT_WARRIOR` opens it by its XML type, through `pediaJump` with its kind's category, and returns the category and item shown, checked against the type. Before (2026-11-28) it took a press on the category list and one on the item list.

- The kinds, `types` lists them, are [`CvScreenEnums.py`](/Assets/Python/Screens/CvScreenEnums.py)'s `PEDIA_ITEM_KINDS`, the table the Sevopedia's own link matching reads too ([KI#1110.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110.2)). A kind added there reaches `types`, `pedia` and `item=` with no SASPilot change.
- `CONCEPT_` names both concept tables; a type is found in its own one, and `types kind=CONCEPT_` lists both.

- A type whose link opens a chart, such as `ERA_ANCIENT` for the Era chart, comes back with `chart`, as a chart has no item list.
- Handicaps have only their chart and no link, so `HANDICAP_` types fail, as do class types such as `UNITCLASS_WARRIOR`.
- Tested on 2026-11-28 on all 19 kinds that had a page then, from `UNIT_WARRIOR` to `CORPORATION_1`; `BUILDING_PYRAMID` opens under World Wonders. The shared table's four added kinds, unit categories, concepts, votes and event triggers, were tested the same day ([KI#1110.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110.2)).

For a Sevopedia movie, use `uiopen name=pedia` and `uipress widget=PediaMainCategoryList about=Movies`. Read the entries with `uiread widget=PediaMainItemList cells=1` and select the movie's cell with `uipress`. Find its Play image in `uiwidgets` (the `WIDGET_PYTHON` button with `Play_Button` art), then press it by widget name. Once playing, `uihover widget=MoviePlayerCurrentLabel` reads the title's tooltip and `uipress widget=MoviePlayerCurrentLabel` follows the link when it has one. For music, use the Music category and `MusicPlayerQueueList` with `row=` and `column=`.

The screens that come with an event, such as a new era, a wonder or a tech, used to be checked only by playing until the event happened, or by waiting for it in an autoplay. With `uisplash` they show at once on any save. That made it quick to compare their fonts side by side and to test their title links (2026-11-21):

```text
SASPilotClient.py uisplash name=era item=ERA_RENAISSANCE
SASPilotClient.py uihover widget=EraTitleHeader3 screen=ERA_MOVIE_SCREEN
SASPilotClient.py uipress widget=EraExit3 screen=ERA_MOVIE_SCREEN
```

- The Greatest Civilizations screen is left out: it draws two synchronized random numbers and writes its ranking to the Timeline and SASGameRecord, so showing it would change the game.
- The wonder, religion and project screen adds its OK button when its movie starts, a moment later; `uiwidgets match=WonderExit` then finds it.
- A bare `uipress widgettype=WIDGET_CLOSE_SCREEN` did not close these screens; press their own close button by name.

### Screenshots for the docs

`SASPilotClient.py shot out=<path>` presses Print Screen on the client's window, so Civ4 saves its own screenshot to `My Games/beyond the sword/ScreenShots`, then copies it to `out`. The docs' screenshots are these; `desktop_windows.py screenshot` suits an agent's own checks instead, as it captures a covered window and crops.

- Print Screen needs the game in front, and Windows refuses that while the user works in another window: on 2026-11-21 `shot` failed so while testing the city screen's red maintenance.
  - `window=1` asks for that picture at once (2026-12-03), so a shot needs no pause of the user's; the pointer must not be over the game, or its tooltip shows.
  - It then falls back to PrintWindow, which needs no focus, cut to the game area and saved as JPG at quality 75: the same 1920 x 1080 frame, with `"method": "PrintWindow"` in the reply.

| Same frame, 2026-11-21 | Civ4 Print Screen (`shot`) | `desktop_windows.py screenshot` |
| --- | --- | --- |
| Format | JPG (the INI's `screenshot format`), about quality 75 | PNG |
| Area | the game area, 1920 x 1080 | the whole window with its title bar and borders, 1926 x 1120 |
| Size | 422 KB | 3,696 KB, or 721 KB cropped to the game area and saved as JPG at quality 90 |

On 2026-11-21 the 31 advisor screenshots were retaken this way after the commerce sliders' default background changed, by name with no click: `uiopen` each advisor, `uipress text=<tab>` each tab, then `shot`, on three saves chosen as in `changes_new.md`'s screenshot automation note (a turn-201 Pangaea for most, turn 301 for Domestic Overview 4's corporations, a SAS48 game at turn 152 for the Espionage tab's compact rows).

- A save may open on an AI's diplomacy screen; `leave`, or `reply` with the exit or a refusal, clears it first.
- A view behind a toggle needs its button pressed, such as the Military Advisor Map tab's `Show individual units`; press it again afterwards, as it is a setting.
- A hover needs the real pointer: `uihover` reads its text, but only a pointer over the widget makes the game draw it.

The list of shots and the runner are now [`doc_screenshots.py`](/LLM_Helpers/README.md#doc_screenshotspy), which also places the pointer for a hover and retakes a shot when someone used the mouse meanwhile.

### The widget recorder

- A screen cannot list its widgets: `CyGInterfaceScreen` has getters for a table's text and a checkbox's state, but nothing that enumerates what was drawn.
- A click, though, needs more than the name: the Military Advisor's tab buttons are `WIDGET_GENERAL` with the page in `data1`, and its `handleInput` reads exactly that.
- So SASPilotUI replaces the screen class's widget-creating methods (`add*`, `attach*`, `setText`, `setLabel`, the image and button setters, and the table cell setters) with wrappers that call the original and note the widget's name, text, type and data per screen. `deleteWidget`, `hideScreen`, `hide` and `show` keep the record current.
- The main interface is not recorded: it redraws often and is not a screen `uiopen` opens.
- The wrappers are installed only while the screen `uiopen` opened is up: the bridge's tick, every frame, removes them once that screen is no longer active. A screen a person opens is therefore not recorded unless `uirecord on=1` keeps the recorder installed; see the costs below.
- This has to be Python: `CyGInterfaceScreen` is the EXE's class, outside the SDK, so the DLL never sees a widget being created.
- Pitfalls met on 2026-11-20:
  - The first version kept no reference to the loaded module, only to its functions.
    - Python 2 sets a freed module's globals to `None`, so every recorded call failed with `'NoneType' object is not callable`, including the main interface's own `setText`: 479 Python exception popups in 13 seconds.
    - The module now stays in `sys.modules`, and a recording error is kept for `uiscreens` (`recorderError`) instead of reaching the screen's drawing.
  - `CyInterface().isScreenUp` also said yes for the hidden Tech Chooser and Sevopedia tech page, so "the open screen" asks the screen itself, `isActive`.
  - Advisors hide a tab's widgets rather than delete them: the Battles table stayed listed after a press on Composition, so `hide` and `show` are recorded too.
  - When `uipress` opens a screen, it reports it in `openedScreens` and records the new draw, including navigation from the HUD. For example, the scoreboard power ratio opens Info on Score, and the Graph tab can be pressed immediately. SASPilot rebuilds the Tech Advisor's cached tree on both `uiopen name=tech` and a press on its HUD button, so tech boxes and their links are available immediately. A persistent screen that reuses other existing widgets may give a partial recording.

### What a press sends

- The EXE calls `CvScreensInterface.handleInput` with a 15-item list (`ScreenInput.py` in the base game names them). `uipress` builds the same list as a real click, logged with `uiprobe` on 2026-11-20:
  - A left click on a Tech Chooser box came as `NOTIFY_CLICKED` with flags 16384 (`MOUSE_LBUTTONUP`), the widget name split into its function name and trailing number (`TechID28` is `TechID` with ID 28), and the widget's type and data. `right=1` sends `MOUSE_RBUTTONUP` instead.
  - A Sevopedia list row came as `NOTIFY_LISTBOX_ITEM_SELECTED` with flags 0, the row as `getData()` and `getMouseY()`, the column as `getMouseX()`, and that cell's own widget (`WIDGET_PEDIA_JUMP_TO_UNIT`, unit 48 for Bowman).
  - That row click came with an empty function name, while the Military and World Advisors' row handlers compare the table's name and work in the window, so the EXE seems to send it only for some tables; `uipress` always sends the table's name.
  - The first version sent flags 0 for clicks; Codex's review pointed out that the Foreign Advisor's leader click tests `MOUSE_LBUTTONUP`, so it would have missed.
- Typed widgets also have a C++ action, `CvDLLWidgetData::executeAction` (pedia links, slider buttons, a city's build buttons, the Tech Chooser's techs), which Python cannot call. `CyGame.executeSASPilotWidget` runs it, or with `bAlt` the right click's `executeAltAction`.
  - The first version ran it only when the screen returned 0, a guess at what the EXE does. Codex's review named both failures that risked: the Domestic Advisor returns 1 on a slider button without changing the rate, so the rate would not change, and the Tech Chooser's route link returns `None` after opening the page itself, so it would open twice.
  - Real clicks settled it. On the Domestic Advisor's Gold +10 button, its Python returned 1 while gold was still 0%, and gold was 10% after the click; on a Tech Chooser box, Python saw the old research and the new one was set afterwards. So the EXE runs the DLL action after the screen's Python, whatever it returned.
  - `uipress` now does the same, so it does what the window does, the route link's double opening included. Pressed this way, Gold +10 gave 10%, and `right=1` on it gave 100%, K-Mod's jump to the maximum.
  - The reply's `dllAction` says whether the action was called; `dllHandled` is `executeAction`'s own return, false for nearly every widget. Pressing Pottery in the Tech Chooser gave `dllHandled: false` while research became Pottery.
- `WIDGET_CLOSE_SCREEN` (every Exit) has no case in `executeAction`; the EXE closes the screen itself, so `uipress` hides the screen.
- Persistent screens build once and then only update. The Tech Chooser had built its tree before the recorder was installed, so `uiwidgets` first found only its 11 Great Person icons; `uiopen name=tech` now sets `Tech_Screen_DIRTY_BIT` (AdvCiv's advc.068 check), which rebuilds the tree, about 1,530 widgets, as it opens. A persistent screen also keeps its record when hidden.
- Some screens keep a built table between openings and only show it again while nothing it lists has changed, so the recorder sees no creation for it: the Info Screen's Timeline (`TIMELINE_TABLE_CACHE_KEY`), the Military Advisor's Battles tab (`BATTLE_TABLE_CACHE_KEY`) and the World Advisor's Changes tab (`CHANGES_TABLE_ID`), as [KI#129.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-129.2) records.
  - A widget's area, which `uiwheel` and `uiscrollbar` need, is therefore kept apart from the screen's record and restored when a known widget is shown again (2026-12-05): before, `uiscrollbar` found no list on a reopened Timeline.
  - To find others, look for `screen.show(` of a table that a screen also creates, next to a cache key; a reply that misses a table the window shows may be one of them.
- Under the play and assist roles, only an open screen can be clicked or read, never a WorldBuilder or debug screen, and never a hidden or disabled widget; `widgettype`, `data1`, `data2` and `option` need the all role, as they can send what no click can (Codex's review). `uiprobe` sees every screen's input, keyboard included, so it is omniscient.
  - A widget counts as hidden when it or any parent it was attached to is hidden: Codex's second review saw that a child of a hidden panel passed. In the Tech Chooser, about 500 of its roughly 1,700 recorded widgets sit on the hidden trade tab's panel (`TechTrade`), while all 92 tech boxes stay listed.
  - A screen closed by the EXE (Esc) is not seen by the recorder, so a non-persistent screen's record is dropped when its watch ends and before `uiopen` draws it again.
  - Kept as a decision: the DLL binding checks only that the widget type exists, not each action's data, so a wrong `data1` in an override can crash Civ4. Codex's review asked for validation per action; overrides need the all role, which also allows `py`, where the same mistake crashes the game just as easily, so validating the 77 widget actions in C++ was not worth it for this debugging escape.
- Loading: the first loader stopped every command if `SASPilotUI.py` could not be read, and a partial install could leave wrappers of a freed module on the class; a read error is now retried on the next tick, an install is all or nothing, and every loaded version of the module is kept alive (Codex's review).

### What the recorder costs

Measured on 2026-11-20 with `uibench repeat=4`, on a Small map at turn 0, the order of the two runs alternating:

| Draw | Recorder off | Recorder on |
| --- | --- | --- |
| Tech Chooser full rebuild, about 1,530 widgets | 208 to 427 ms | 246 to 410 ms |
| Main interface redraw with every dirty bit set, mean of 10 | 35 to 54 ms | 43 to 58 ms |

- The rebuild shows no difference beyond its own spread.
- The main interface is not recorded, but while installed its calls still pass through the wrappers, which ask each call's screen ID: a full redraw took 3 to 8 ms longer when the two runs were compared pairwise.
  - The first measurement said 0.8 ms: its snippet already gave milliseconds per redraw and was read as tenths. Corrected, the cost was about 8 ms (16 to 23 ms off, 24 to 31 on), so the recorder became installed only while a `uiopen` screen is up, rather than whenever SASPilot runs.
  - That run always measured off before on, while both timings grow over the repeats, so `uibench` alternates the order.
- Both timings grew steadily over the repeats with the recorder off as well, the main redraw from 35 to 54 ms and the rebuild from 208 to 427 ms; the cause was not looked into.
- A DLL could not make this cheaper: these calls go from Python to the EXE without passing through the DLL.

### The main interface and the city screen

Example: a Worker's actions, then a build in Babylon (turn 403 of a SAS24 Pangaea autoplay, 2026-11-20).

```text
SASPilotClient.py uiselect unit=65543
SASPilotClient.py uimain
SASPilotClient.py uiitems widget=BottomButtonList screen=MAIN_INTERFACE
SASPilotClient.py uipress widget=BottomButtonList screen=MAIN_INTERFACE item=1
SASPilotClient.py uiselect city=Babylon
SASPilotClient.py uimain
SASPilotClient.py uiitems widget=BottomButtonList screen=MAIN_INTERFACE
```

- The main interface is recorded on demand, as recording each of its redraws costs time (see the costs above): every ui command on it records it anew first, through the game's own full refresh, `CyInterface().makeInterfaceDirty()`, which the DLL itself calls when the active player changes, then the redraw the EXE calls, `forceScreenRedraw`.
  - `uimain` does only that.
  - Without `screen=`, the main interface is the default whenever no other screen is open.
  - At first `uimain` had to be run before each press, as a press can change the main interface (a toggle hid the scoreboard button), and a press after a selection change was refused; the user asked for a reusable API instead, so the commands refresh it themselves.
  - Codex's fourth review: refreshing for every command cost three full redraws for a list, a hover and a press, and could run while the diplomacy screen or a popup owned input. The record is now redrawn only when it may be stale (another selection, turn or city screen state, or a press since), and the main interface refuses while the diplomacy screen or a displayed popup owns input.
  - A press always records anew, as a manual toggle or a change within the selected group can leave that staleness key unchanged (Codex's fifth review).
  - `uipress item=N` checks that the item is still the one `uiitems` listed: after switching from a Worker to Babylon, `item=1` was refused instead of pressing a build. The reply names what was pressed.
- `uihover` asks the DLL's `parseHelp` outside a real hover, so the binding guards two things Codex's review found there: the city tooltips dereference the city from `data1` and `data2` unchecked, so a recorded cell for a lost city would crash, and the scoreboard tooltips set the scoreboard expanded (advc.085).
  - Putting the flag back afterwards still restarted the expansion's timers (Codex's fifth review), so `parseHelp` now skips the expansion while `CvDLLWidgetData::m_bSASPilotHelpQuery` is set by the binding.
  - Hovering a scoreboard name left it unexpanded.
- A greyed-out build refuses a press but not a hover, as its tooltip says what it needs: the Mobile SAM's read its strength, moves and abilities.
- The buttons made only when the game starts (the advisor buttons, minimap and globe buttons, the scoreboard toggles, the event log button) are not drawn again.
  - Rerunning `showMainInterface()` under recording found them, 3,650 widgets in all, but left the minimap blank, as the EXE draws the minimap into the panel only once.
  - So [`CvScreensInterface.py`](/Assets/Python/EntryPoints/CvScreensInterface.py)'s `showMainInterface` now calls `SASPilot.aroundMainInterfaceBuild` before and after the build, which records it when SASPilot is on (3,421 widgets on the turn-402 save) and returns at once otherwise; the record is the start of every main interface record.
- The selected unit's actions and the open city's builds are items of one multi-list, `BottomButtonList`, appended with their own widget: `WIDGET_ACTION` with the action, `WIDGET_TRAIN`, `WIDGET_CONSTRUCT`, `WIDGET_CREATE` and `WIDGET_MAINTAIN` with the build. The recorder keeps them per list, in order, and clears them with the list.
  - A real click on one (the Worker's Sleep and Go To buttons) came as `NOTIFY_LISTBOX_ITEM_SELECTED` with flags 0, the list's name, ID 0, the item's widget and data, and its position within its row as `getData()`: 0 for Sleep, 2 for Go To. `uipress item=` sends the same; pressing Skip that way put the Worker on hold, as Skip does.
  - An action names itself by what it is, a mission, command, automation, interface mode or control, as `CvActionInfo` has no type name in Python (`MISSION_BUILD` adds the Build, `COMMAND_AUTOMATE` the automation).
  - A build button's `data1` is a unit or building class, which the DLL's `doTrain` and `doConstruct` turn into the active civilization's own unit or building. The first labels read it as a unit index: item 3 read `UNIT_SCOUT`, and pressing it queued a Spy, class 10. The press was right, as in the window; the labels now go through the civilization's units and buildings.
- City builds span several rows of the list (units, then buildings, and so on). A real click on Stable, the first building, came with data 0, its position within the buildings row, not its index 25 in the whole list, which confirms the rule for later rows; Codex's third review had asked for that check.
- A main interface record belongs to the selection it was made for: `uipress` refuses it once the selection or city screen changed, as a Worker's recorded action could otherwise act on a unit selected later (Codex's review). Two `uimain` calls in a row on the same Worker gave the same 12 actions.
- Builds the city cannot start yet are greyed out with `disableMultiListButton(list, row, position, texture)`; the recorder marks them, `uiitems` shows `disabled`, and `uipress` refuses them (Codex's review). Babylon had 19 such builds of 57.
- When a parent widget is recreated or deleted, its old children are dropped with it, so an unnamed child's stand-in name cannot outlive its parent's redraw (Codex's review).
- `attachControlToTableCell(control, table, row, column)` puts a widget into a table's cell, as the Victory screen's spaceship View button, BUG's customizable Domestic Advisor and the Hall of Fame do; since 2026-12-03 the recorder makes the control the table's child, so it goes when the table does.
  - Taken as a creator before, its `attach` prefix made the table the new widget's name, so the table's own record was replaced by one attached to the button: `SASPilotTabAudit.py --controls` saw no table on the Victories tab, and after a switch to the Settings tab, which deletes the table, the button stayed listed and `uipress` could not find it.
- `uiselect` makes the selection a map click makes, as the main interface shows actions and builds only for the selection; it takes our own units and cities only (not a teammate's) outside the all role, and `uistate` names another player's selected unit without its group there (Codex's review).
- The advisor buttons are created once when the game starts and are not recorded; `uiopen` does what they do.
- Scoreboard over the city screen: the first `uimain` set every dirty bit itself, and on Babylon's city screen the scoreboard was then drawn over the right panel, which the user recognized from an old SAS issue.
  - A city screen opened normally showed no scoreboard, so it was not a regression in the main interface but the forced redraw, as the window never sets all the bits at once.
  - A hand-picked list of bits fixed it first; at the user's suggestion `uimain` now uses the game's own full refresh above, and the city screen stays clean with the same 115 widgets.

### What stays the EXE's, and what covers it

Some of the window is drawn or read by the EXE, not by Python, so the widget recorder cannot press it; each has a command that does the same as the player's action, as found while building SASPilotUI (2026-11-20).

| In the window | Why SASPilotUI cannot press it | What does the same |
| --- | --- | --- |
| Hotkeys on the map (F1 to F10, Ctrl+S and the like) | The EXE reads the keyboard; `uitype` reaches only Python screens. | `control control=CONTROL_...`, such as `CONTROL_MILITARY_SCREEN` or `CONTROL_QUICK_SAVE`; `uiopen` uses the screens' controls itself. |
| The End Turn button | Drawn by the EXE. | `endturn`, or `control control=CONTROL_ENDTURN`, which does nothing while the city screen is open, as in the window. |
| The city screen's exit arrow | Drawn by the EXE. | `uiselect close=1`, as Esc does, or `closescreens`. |
| The diplomacy screen | The EXE's own screen. | `contact` or a scoreboard press (`uipress text=<leader>`) opens it; `diplo` reads it and `reply` answers. |
| Alt+click on a leader (declare war, or ask a vassal for tribute) and Shift+clicks | `CvDLLWidgetData::doContactCiv` reads the real keyboard with `GC.altKey()`, which a press cannot set. | `contact` and `reply`, which declare war through the diplomacy screen as a player does, and `contact with= tribute=1`. |
| Game popups | Popup windows, not screens. | `popups` and `answer`, with popups held from the window while SASPilot drives. |
| "Python Exception" dialogs | The EXE's, out of Python's reach. | `pyerrors` counts them and `closeerrors` closes them ([Python errors and their dialogs](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Findings.md#python-errors-and-their-dialogs)). |
| BUG's options dialog | A modal `CyGTabCtrl`, not a screen. | `uioptions` and `uioption`. |
| The main menu's own buttons | Drawn by the EXE. | `menu`, `setup` and the rest of [At the main menu](#at-the-main-menu), or the click maps of [README_Game_Runs.md](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md). |

### SASPilotUI limits

- Only widgets drawn while the recorder was installed are known: open a screen with `uiopen`, or run `uimain` for the main interface.
- Some hovers come back empty from the DLL: the GP bar's `WIDGET_GP_PROGRESS_BAR` has no case in the DLL's `parseHelp`, so the EXE writes that tooltip itself; the plot list's units are drawn by BUG's plot list, whose `data1` (28, 57, 86, ...) is not the index `parsePlotListHelp` expects. `uihover` does not reach those; widgets made by BUG's `WidgetUtil` it now reads from Python.
- Popups go through SASPilot's `popups` and `answer`, not the recorder.
- Some of `desktop_windows.py`'s clicks on the city screen's build bar did not reach the game (Bomb Shelter twice, a wrapped unit once), while the next ones did, on the 2026-11-20 tests; the cause was not found. SASPilotUI does not click, so this concerns only the real-click checks.
- Widgets the recorder did not see can still be sent by hand with `uipress widget= widgettype= data1= data2=`, under the all role.
- Popups are separate; see [Popups](#popups).
- The EXE's "Python Exception" dialogs are out of Python's reach; `pyerrors` counts the writes that opened them and `closeerrors` closes them, see [Python errors and their dialogs](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Findings.md#python-errors-and-their-dialogs).
- `CyDiplomacy`'s `getPlayerTradeOffer` and `getTheirTradeOffer` give only the first item of each side of the trade table: with Physics and Romanticism on it, `diplo` showed Physics alone, yet the gift handed over both (2026-12-03). The DLL now keeps the whole table as the EXE passes it (`getSASPilotTable`), which `diplo`, `reply`'s check, `price` and `table` read.
- A scroll panel's own scrollbar, such as the Technology Advisor's tree, is the EXE's: `uiscroll` presses only the arrows Python screens draw, and the screen API has no call to scroll such a panel. `uiwheel` posts the mouse wheel to the window instead (2026-12-03); it cannot say how far the panel moved, so take a screenshot to see.
  - Panels that take no wheel, such as the Foreign Advisor's Details tab and the Info Screen's Timeline, scroll by their own scrollbar with `uiscrollbar` (2026-12-05): its arrow and its track, pages for an end, as under [Scrollbars](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#scrollbars). It says how many steps moved the list, not how far.
  - The tree's later eras had been out of reach at 1920 x 1080 while testing [KI#1082.4](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.4), and were seen at 3840 x 2160, where more columns fit.
- A table sorts by a heading's click in the EXE itself (`enableSort`), and the screen API has no call to sort one, so SASPilot cannot reorder a table as a player does; `uiread` gives its rows to sort, and the advisors' own commands give their figures.
- A row press selects its row in addition to those already selected, as Ctrl+click does, since Python cannot deselect a row (see [Interacting with screens, audited on a late game](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Findings.md#interacting-with-screens-audited-on-a-late-game)); reopening the screen clears them.

## Loading a save

`start --save` and `menu path=` load a save, but first `SASPilotClient.py` checks which mod the save was made with and refuses a save from another mod.

- `menu path=` waits until the loaded game waits for orders.
  - The first runs of `SASPilotReplay.py` (2026-11-13) loaded the turn-105 save with `menu` and then `wait`, and found no free tech owed and no popups: the game being left still answered `ping` as in game with its turn active, so the wait returned before the load had begun and the first steps read the old game.
  - `SASPilot.py` now counts finished loads on the `OnLoad` event, `ping` reports `loads`, and `load_game` waits for the count to rise; tested from turn 105 to the turn-97 save, back in 1.4 s.

- Every mod names its saves `PC BC-<year>` by default, and they all share `Saves/single`. On 2026-11-13 the largest recent save there, `PC BC-149491`, looked like an AdvCiv-SAS one but had been made with Caveman2Cosmos.
- Civ4 then stopped on its own dialog asking to restart into that mod. SASPilot cannot answer it, and the game no longer replied to requests, so the client had to be closed.
- A save's header holds the mod it needs: 4 bytes, then a 4-byte length and the folder, such as `Mods\AdvCiv-SAS\` (16 bytes) or `Mods\Caveman2Cosmos\` (20). `run_autoplay.save_mod_folder` reads it for both tools, as Codex's review suggested, and reports a missing, short or cut file plainly; what the first 4 bytes hold is not known.

<img src="/_1_AdvCiv-SAS/Images/LLM/saspilot/llm_saspilot_save_needs_other_mod.PNG" alt="llm_saspilot_save_needs_other_mod.PNG" width="250">

## Limits

- Popups are held rather than shown (see [Popups](#popups)); `answer` was tried on the production, civics, raze, war declaration, random event and Python popups. A Python popup with an edit box or other fields, which `PyPopup` builds in the window, is not held.
- Diplomacy goes through the screen (`contact`, `diplo`, `reply`) and `propose`. `contact give= take=` opens the trade table with a deal on it, and `price` asks an AI what it wants for one; `table` adds or removes items on a table already open.
- `messages` holds only what the game still lists; the full history of the other players' turns is in SASGameRecord (see the [Logging Inventory](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md)).
- Fog covers the map reads only; see [Playing as a person would](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261113T225901Z_SMALL_PANGAEA.md#playing-as-a-person-would).
- A save made while popups were held writes them into the player's popup queue. Loading it with SASPilot on held them again; loading it with SASPilot off, where they should show in the window, was not tried.
- A request made during a long AI turn or a load waits until the game updates again; raise `--timeout` rather than repeat it.
- `info` and `describe` skip getters that need arguments, such as yields per type; read those with `py`.
- Rise and Fall games, which SAS does not currently support (the root README's [Not supported in AdvCiv-SAS](/README.md#not-supported-in-advciv-sas)): the Victory screen's Rise and Fall score tab has no command, though it reads as text through `uiopen` and `uiread`.
- Pitfalls met while writing commands, such as enum arguments Boost.Python refuses as plain integers, or the EXE reinitializing its Python when a file under `Assets` is saved, are in [What did not work, and why](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Findings.md#what-did-not-work-and-why).
