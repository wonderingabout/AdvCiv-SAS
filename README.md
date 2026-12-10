# AdvCiv-SAS (Simple Advanced Strategy)

AdvCiv-SAS (Simple Advanced Strategy), sometimes called SAS or the SAS mod, is a mod based on [AdvCiv 1.14](https://github.com/f1rpo/AdvCiv/tree/1.14), and will/may update whenever there are new changes that are stable.

AdvCiv-SAS is available at the [ModDB website](https://www.moddb.com/mods/advciv-sas-simple-advanced-strategy) and on [GitHub](https://github.com/wonderingabout/AdvCiv-SAS) (read [below for download/install instructions](/README.md#how-to-play)).

The core changes brought by this mod are as of now an AI overhaul to make it much more efficient with its workers and settlers and most gameplay areas with a focus on opportunism and avoiding self-sabotaging/suicidal AI play.

An important milestone is the addition of SASPilot, a new Civ4 CLI API that allows local agents (e.g. Claude Code, Codex) to control Civ 4 and analyze its game state perfectly, without having to rely on tedious and unclear UI. The video demos also feature autonomous peer-agentic ping-pong coding. Conceptual inspiration from [noreff's CivAI](https://github.com/noreff/civai). TODO writeup.

It also helps debugging: its `py` command runs Python live inside the running game, for example to time a scoreboard redraw or check which screen is open.

It can test limits live too, with no XML edit or restart: raising a city's commerce past 400,000 in one call showed its research turning negative, an inherited 32-bit limit far above what SAS games reach ([KI#915.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-915.2), [example](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#testing-a-limit-live)).

It can set up a test case too, such as a wounded stack beside a rival's city, as every WorldBuilder edit is a command ([`SASPilotWorldBuilder.py`](/SASPilot/game/SASPilotWorldBuilder.py), [guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Commands.md#worldbuilder-edits)).

It reads every Sevopedia page and chart as data, without opening one ([`SASPilotSevopedia.py`](/SASPilot/game/SASPilotSevopedia.py), [guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Commands.md#sevopedia-pages)).

It can try a layout live as well, much like a Python patch applied to the running game: one call drew a throwaway table on the Domestic Advisor's Overview 4 tab without changing any file, which showed where Civ4 draws a table's scrollbar, so a column's width could be settled before editing the screen ([example](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#testing-a-layout-live)).

It also tests what play rarely reaches: its commands ask the game about every unit and mission, in combinations a player's clicks never send. On 2026-11-20 its `unit` command found an inherited vanilla bug, an airlift check that read past the map for a unit in a city ([KI#1091.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1091.3)).

Its in-game side is [`SASPilot.py`](/Assets/Python/SASPilot.py), which answers the agents' requests; the commands it runs and the agents' client live in [`SASPilot/`](/SASPilot/README.md).

<a href="https://www.youtube.com/watch?v=c8Ob1knQ09s"><img src="/_1_AdvCiv-SAS/Images/LLM/youtube_video_peer_agent_saspilot_codex_claude_code.png" alt="youtube_video_peer_agent_saspilot_codex_claude_code.png" width="640"></a>

Parts [1](https://www.youtube.com/watch?v=hr-L3UdaKVk) and [3](https://www.youtube.com/watch?v=A1Yi7047ZI8) are currently also available on YouTube.

Heavy reworks were made, while otherwise mostly staying in the base AdvCiv frame, but with a focus on game balance, generally more historical accuracy (but not too much else gameplay is impractical (e.g. religions appearing too late or too few or not varied enough to be gameplay relevant or effective at all)) and strategic value (e.g. if all religions beeline from same tech path it would not be too balanced or strategically diverse or valuable).

As for in particular UI in Sevopedia, which now adjusts dynamically depending on current resolution without needing a restart anymore, notably but not only:

- Items being grouped (by Era, Type, etc.)
- new Search Bar
- Keyboard navigation (UP/DOWN for category-list items; LEFT/RIGHT for BACK/NEXT pages visited)
- Index as Category and as the Home
- New Charts (Handicaps, Speeds, Eras, World Sizes, and within categories (e.g. Traits charts, Tradeability and Starting Techs charts))
- Leader (AI Personality Panel with detailed XML statistics and a 0 to 100 score per field between the lowest and highest leader, each field's direction audited against the DLL, clickable leader animations to select attitude (e.g. furious, friendly, etc.) or action (e.g. greet, disagree, etc.))
- Media Player (Movies with audio support, and Music with the ~1750 audio scripts that can be listened to)
- Vote (Votesources and Votes)
- EventTrigger (Event Triggers and Events)
- Routes (e.g. Road and Railroad)
- Legend links to Sevopedia entries to various UI tabs including in Sevopedia, advisors, etc.
- Expanded Panels (Playground for text/background color selection and maximized text, Animations e.g. for bonuses, leaders, buildings, etc.).
  - The AI Personality Panel expands over the whole page too, showing every field even at 1920 x 1080, where the three columns ran past the bottom, grouped by meaning, and kept open while browsing leaders with Up/Down, as the other expanded panels are.
  - Its cousin on the religion and civic pages expands their Favorites panel into one comparative view of every religion or civic, each with its favorite leaders, count and share, including the leaders with no favorite, who had no page to appear on.

Among other UI changes, notably, the city screen rework, main Menu rework (notably multiple random main menu music support (shuffle-bag)). As for advisor screens in particular, and they have been reworked or new ones were added. For example, notably:

- new Military Advisor Summary Tab, new Composition Tab, new Battles Tab (history of all battles of all players, now stored persitently in save files even at load again as well)
- new World Advisor with Geography tabs (BFC 1, BFC 2 and Territory), an Environment tab for pollution/global warming, and a Changes tab for saved World Changes history (WorldBuilder edits and Advanced Start actions), preserved after reloading
- new Info Screen Score Tab and Timeline tabs (hides spoilers), and saved project completions, so the Wonders tab gives each project's year, the city that completed it and the team's copy (e.g. `SS Casing (2/5)`).
- graphs, such as the tech tree, the Sevopedia's unit upgrades and the Foreign Advisor's relations, are easier to read: a darker background, as Civ4's bright beige left their white arrows too little contrast to tell apart, and colored and dotted arrows, which can be turned off ([KI#1082.6](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.6)).
- the Relations tab sets its leaders around an oval that uses more of the screen, so fewer lines converge, with room for 48 civilizations (SAS48), and a click on a leader moves it to the center, where its lines overlap one another much less and are easier to follow, and shows its relations and every rival's attitude towards it, without opening the Glance tab; this rework was inspired by Civ3's Foreign Advisor ([KI#134.6](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-134.6)).

Advisors have been also expanded so they use more of the available screen space (notably now optimized for a 16:9 display), reducing the need for players to scroll, and with new information displayed as well. Advisors now also dynamically adjust to game resolution or generally much better so than before.

Advisors have been reorganized so they are easier to follow, more logical, and so they better use the advisor space (some were very small in content/tabs like religion while others were too crowded like Foreign Advisor, and so hard to grow/maintain/browse), and more accessible, e.g.:

- The Foreign Advisor's two code files (BUG's `CvExoticForeignAdvisor.py` and the original `CvForeignAdvisor.py`) are now split in two to reflect the real functional separation (no "Exotic Foreign Advisor" exists in game for players): the Foreign Diplomacy Advisor and the Foreign Trade Advisor.
- The old in-game unified Foreign Advisor was overcrowded and could not grow if needed, and going from e.g. the Glance tab to the Bonuses or Techs tab took tedious clicks: alternating F3 and F4 with the keyboard now shows both.
- The Espionage Screen became a tab of the Foreign Diplomacy Advisor, no longer buried and hard to reach.
- The Civics, Religion and Corporation Advisors became tabs of a new Policy Advisor, so policy choices are viewed and managed in one place.
- The Info Screen now comes before the Victory Screen, as the present before the future.
- The Victory Screen's Other Players panel moved to the Foreign Diplomacy Advisor's Details tab (renamed from Info, which collided with the Info Screen's name, and now echoing the main menu's Your Details): it was not a victory setting, it scrolled heavily, it gave incomplete information that needed back and forth between advisors, and its one-hover-per-row list could not hover each trait, civilization or leader. See [Advisors adjustments](/README.md#advisors-adjustments).

A significant UI addition is optional text upscaling (regardless of game resolution) from font 1 (smallest text size) to font 4 (largest text size) which especially helps at higher resolutions or to improve readability on lower resolutions.

Or the new Scoreboard scroll up and scroll down buttons, center scroll on the active player, toggle autocenter scroll on the active player, toggle lock hover, and toggle background style buttons, and the do not render beyond bottom of commerce sliders behaviour.

Some UI enhancements take on the work of other mods, such as Realism Invictus's EXE memory patches, which we enhanced further: for example, the setup screens' size is tunable in XML, so players can adjust it without recompiling the DLL, and a universal formula adjusts it dynamically/automatically to any screen resolution so they usually need no adjustment, unlike RI's hardcoded coordinates per font size.

The same formula, applied to the box, sizes the map step's rotating globe, which now nearly fills its panel. See [Enlarged main menu setup screens](/README.md#enlarged-main-menu-setup-screens-at-any-resolution-exe-memory-patch-from-realism-invictus).

The diplomacy screen likewise started from Realism Invictus's patch and grew much further: it adjusts itself to each resolution to use the most space beside the scoreboard, its size and place tunable, its header shows the leader's, civilization's and traits' buttons to hover, the attitude's smiley and exact value, and its panels no longer let the map show through the lists, with a background for each era: a plain color by default, chosen among 32, or one of a batch of newly drawn pictures. See [Diplomacy Screen](/README.md#diplomacy-screen).

AdvCiv-SAS now writes EXE memory patches of its own too, such as one fixing a BtS bug in the Simple Game's map options ([KI#106](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-106)); see [Simple Game map options start on the first screen again](/README.md#simple-game-map-options-start-on-the-first-screen-again-exe-memory-patch-of-our-own).

They change the running game in memory only, never the EXE file, at the player's own risk like the rest of the mod; see [The game's executable](/LICENSE.md#the-games-executable).

New mechanics as well, including but not only:

- new Game Speeds (`Nitro`, `Turbo`, `Slow`, `Very Slow`)
- new World Sizes (`Arena`, `SAS24`, `SAS32`, `SAS40`, `SAS48`)
- new Handicaps (`Rookie` and `Deity+`) for finer/gradual grain and broader challenge
- new optional XML fields (e.g., `ObsoleteTech` (units), `EraArtDefineTags` and `EraArtDefineTag` (leaderhead nif/dds per era art), `FeatureRemovalDiscoveries` (chance to find a bonus when a feature is cleared), `iUnitUpgradePercent` (upgrade price by handicap: unlike the handicaps' other `iX` and `iAIX` pairs, BtS had only the AI's `iAIUnitUpgradePercent`, so the human's price had no setting))
- new Mapscripts (e.g., `BTG_Cross`, `BTG_Lagoon`, `Equal_Islands_V2_beta`, etc.), including AdvCiv-SAS original ones (e.g., `SAS_Large_Facing_Islands`, `SAS_Longworld`, `SAS_Parallel_Lines`, `SAS_Spiky_Avenues`).

Content overall addition is minimal, as of now mostly in the future era (like the new camel bonus, the new Marsh feature that holds fertile Grassland hostage for development, the new Peat bonus that gives some Marshes production, and occasionally more when a Marsh is drained, or the new playable civ Kingdom of Benin (Ewuare), Irish Empire (Grace O'Malley, Michael Collins)); else it is mostly done via this heavy reworking of the game rather with the aforementioned goals (accuracy, good/strong civ/leader/building/unit/etc blend, balance, AI strength, etc).

Many practical changes are made. For example, base AdvCiv kept its BBAI logging levels in the DLL's `BBAILog.h`, so turning a log on or off meant editing and recompiling the DLL; like many other settings, they moved to SAS defines in the XML, so they are now easily tunable. This is deemed valuable not only for modders but also for users, who can now view or generate logs.

Some settings, as of now BBAI's log categories and the font sizes, can also be changed while Civ4 runs, without a restart ([Live define overrides](/README.md#live-define-overrides)).

BBAI logs are on the heavier side, sometimes several GB (if not more), and rarely needed, so turning a category on or off during play is very handy for agents' AI audits, as is trying font sizes for UI audits or for players tuning the UI.

We also added more systematic logs, compact yet thorough, such as SASGameRecord (sometimes called SGR, or SAS Game Record), written as `SASGameRecord_*.log`.

It currently acts like a game's black box: switched on and left on, it records what happened across the run (economy, expansion, city and battle history, worked plots, diplomacy, initial map/landmass geography, etc.), notably for compact autoplay / AI-benchmark review, or to give more gameplay context to complement BBAI's detailed decision traces. Current recorder settings use the greppable `SAS_SGR_*` define family.

It notably also preserves exact high-level AI strategy, victory-route stage and team worst-enemy transitions alongside periodic checkpoints, making shifts in long-term AI intent and diplomatic alignment easier to line up with production, diplomacy and war outcomes without enabling every detailed BBAI category.

This is an all-player diagnostic record and can contain spoilers, so it is not a spoiler-free player-advice export.

Two helpers compare records: [`compare_sasgamerecord_rng.py`](/LLM_Helpers/README.md#compare_sasgamerecord_rngpy) finds where two runs' histories first diverge, and [`compare_sasgamerecord_runs.py`](/LLM_Helpers/README.md#compare_sasgamerecord_runspy) shows what a change to SASGameRecord costs: log size, rows added and autoplay time ([example](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/sasgamerecord_runs_compared.txt)).

Note: BBAI and SASGameRecord logs are now optionally written to a new timestamped file for each new game or loaded save (e.g., `BBAI_<UTC>_<pid>_new1.log` or `SASGameRecord_20261110T165714Z_26088_load1.log`, named by time and process ID) instead of expanding the existing `BBAI.log`, which was very tedious to clean up or identify/store/read/review/upload, and so repeated save-file tests no longer require restarting Civ4.

Each log begins with the new/load lifecycle marker, shared mod/source commit/version and exact DLL-binary identity. BBAI's then gives its active log levels and the game settings; SASGameRecord's currently gives more, notably its detail level and switches, the session's settings, and the starting map, war and RNG baselines.

Another significant logging improvement is "flushing":

- As of now only for SASGameRecord and BBAI. It allows users or AI/LLM agents to open, read and analyze these logs as they are generated (an "open brain" view), even during autoplay, without having to tediously wait until it finishes to forcibly and inefficiently reload a save or exit/restart Civ4, or some other kind of operation anymore just to access them.
- Local tests also support the expected logging-performance benefit: autoplay time differed by less than 1% on a Huge map with SASGameRecord alone, while two different SAS48 games with Found, Settler and all UWAI BBAI logging categories at maximum detail took roughly 40% less time.
- Live access was also verified: both logs could be read as they grew during autoplay and after the run finished, while Civ4 remained open.
- This also opens up the door to further future interactive change possibilities; for example, making changes and observing their effect live, possibly.

Python-written rows in logs such as PythonDbg.log, PythonErr.log and PythonErr2.log gain UTC timestamps; debug notices gain searchable fields: `99 SCREEN TURNED ON` becomes `2026-10-20T08:16:29.114Z record=SCREEN_TURNED_ON screenId=99 screenType=CvScreenEnums.MAIN_INTERFACE`. Early startup and direct EXE output can remain untimestamped.

Additional LLM/agent instrumentation extends this "open brain" view: users and AI assistants can observe game activity and compilation, then connect what happened to the source and DLL being tested (as with many SAS changes, most of them are optional).

Runtime diagnostics are default-off, with separate switches for source and screenshot observation. The [Logging Inventory](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md) describes each of these logs:

- `SASRuntimeStatus.json` gives the latest observed game/session and autoplay state, together with the identity of the DLL reporting it; `SASRuntimeStatus_*.json` keeps each Civ4 client's own when several are open.
- `SASPilot_*.jsonl` keeps every request an agent sent through SASPilot, with its reason and result, `SASPilotConsole_*.log` what the console watching it printed, and `SASPilotReplay_*.json` the accepted replies a regression replay compares with.
  - `SASRuntimeSourceChanges_*.jsonl` records live saves/edits to Python/XML, map scripts, themes and mod settings; `SASRuntimeSourceWatch_*.json` reports watcher health and host versions. A disk change does not prove an engine reload; the source watcher runs only when enabled alongside runtime diagnostics.
- `SASRuntimeHistory_*.jsonl` keeps a timed history of game creation, save loading and autoplay activity, including why autoplay stopped, across games and loads while Civ4 stays open.
- `SASRuntimeExit_*.json` helps catch failures missed by in-game hooks, such as crashes after live Python/XML edits or DLL/EXE failures. A hidden Windows watcher records recognized runtime-error or crash-dump dialogs while Civ4 is still alive, then its eventual exit time/code.
- `SASRuntimeScreenshotObserver.ps1` records newly observed screenshot files in `SASRuntimeScreenshots_*.jsonl`, with timestamps, image dimensions and available game context to help find captures from a run.
- `CvGameCoreDLL.dll.build.json` provides the build-side counterpart: users and AI/LLM agents can follow compilation status and review source/configuration, selected compiler/linker versions, timing, warnings/errors and DLL identity, alongside the enriched `AdvCiv.log` with full compiler output and build summaries.
- [`SASLiveDefineOverrides.txt`](/SASLiveDefineOverrides/SASLiveDefineOverrides.txt) works the other way: it changes some settings while Civ4 runs without a restart, which suits agents that run Civ4 more or less continuously (see [Live define overrides](/README.md#live-define-overrides)).
  - For example, a UI font audit tries sizes one after another, and a sparse AI audit turns one BBAI log category on for the stretch it studies and off again, each watched in the logs and status files above, with no tedious restart between steps; players can tune the UI, such as upscaling its fonts, the same way.
  - On top of the permanent ones, overrides may have other uses, such as temporarily setting an AI tunable live for fine-tuning or audits, toward its best value, without tedious restarts, then writing the settled value back to the XML; this works for a define whose code reads it at each use.

Together with live-readable BBAI and SASGameRecord logs, richer and more searchable UWAI diagnostics integrated into BBAI and controlled through SAS defines, enriched compiler logs and embedded DLL provenance, these make it easier to follow runs, investigate problems, and connect observations to the code and binary being tested.

Alongside this observability, other changes move towards "hands-free" play and testing by removing repeated manual steps:

- AI Auto Play omits unnecessary no-decision notices, including the "it's your turn" popup after the active player dies, so runs can continue unattended. Its default requested duration can also follow game speed (e.g., 501 turns at Normal, 1001 at Marathon).
- SASFastSave makes save info clearer, especially at a glance, avoids identical filename handling issues, and preserves games you might otherwise forget to save permanently; at game start or when autoplay stops, for example.
  - For example, `ALEXANDER_T0000_HUGE_CUSTOM_CONTINENTS_NORMAL_41500016_41500016_20260909T171232Z_START` identifies the starting save, while `ALEXANDER_T0459_HUGE_CUSTOM_CONTINENTS_SPACE_ZARA_YAQOB_NORMAL_41500016_41500016_20260910T184208Z` identifies the outcome.
- Base AdvCiv's screens were laid out for at most 18 players, its DLL's limit, with 16 on Huge, while SAS's world sizes beyond Huge reach 48, as in a SAS48 game.
  - SAS adjusts several screens to such high player counts, such as the Glance tab's and the Debug Info screen's pages, the Espionage tab's compact rows, the Info graph's legend and the Military Advisor's leader buttons; see [UI (High player counts)](/README.md#ui-high-player-counts).
- In particular, scoreboard scrolling and a height limit support long player lists, such as SAS48 games, so it no longer overflows vertically beyond the top of the screen.
- On top of this (no pun or yes but anyway), scoreboard autocenter (default as of now ON) automatically keeps the active player in view, so that the new scoreboard scroll feature (up/down with +/- buttons as of now when Scoreboard is full) does not require a manual/tedious user intervention every while or if desired.
- Screens that only inform, still on by default, can now optionally each be turned off on its own: e.g., the Dawn of Man screen, the Greatest Civilizations screen, the tech splash, and the era, wonder, religion and project movies.
  - The game then goes on without waiting for a click on each, for example before autoplaying by hand: without Dawn of Man, a new or loaded game opens straight on the map.
  - Nothing they tell is lost: the event log still says what the tech splash and movies announce, such as "You have discovered Navigation!", and the Greatest Civilizations rankings stay on the Timeline Tab either way.
- `SASAssertions_*.log` (for diagnostic DLLs) adds automatic assertion logging and silent handling, so no user intervention is tediously needed to click them all one by one in their popup that pauses autoplay (sometimes ~10,000+ manual clicks per game). Silent option settings are e.g. "Ignore Once", or revert to base behaviour (logs are live-viewable, consistent with the "open-brain" point too).
- `SASXMLErrors_*.log` keeps the text of the boxes Civ4 opens for a mistake in an XML file, so an agent can fix it without the user reading the boxes and closing them; `xml.log` could hold it, but Civ4 empties that file at each start, and one restarts right after such an error.

For local AI/LLM agents in particular:

- Local AI/LLM agents, such as Claude Code or Codex, can run Civ4 themselves from the command line, and the mod ships the documentation and instructions that tell them how ([README_Game_Runs.md](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md)).
  - No desktop shortcut, menu or game-settings screen is clicked: a command line, such as PowerShell, starts Civ4 with its arguments, which load the save or set up the new game and request the autoplay directly.
  - [`run_autoplay.py`](/LLM_Helpers/README.md#run_autoplaypy) launches a save, or a new game with a chosen map and leaders, autoplays the requested turns, reports how the run ended in `SASAutoplay_*.json` and closes Civ4; [SASAutoplayRequest.py](/Assets/Python/SASAutoplayRequest.py) starts the autoplay inside the game.
  - Several Civ4 instances can run at once, each started from a command line with Civ4's `multiple` argument, with its own autoplay and its own logs ([README_Multiple_Instances.md](/_1_AdvCiv-SAS/Docs/README_Multiple_Instances.md)).
  - [`desktop_windows.py`](/LLM_Helpers/README.md#desktop_windowspy) takes screenshots of the game window, even under other windows, and clicks in it, so an agent can see what the game shows. See [Running Civ4 from the command line](/README.md#running-civ4-from-the-command-line).
    - This is notably helpful because Windowed Civ4 at the monitor's own resolution, such as 1920 x 1080 on a 1920 x 1080 screen, runs past the screen's bottom with its title bar and frame, so part of the game is hidden and Civ4's Print Screen saves nothing ([KI#7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-7)).
      - Maximizing fits it but scales the picture, cutting pixel rows from small text. `desktop_windows.py borderless --pid <pid>` instead drops the title bar and frame and fits the game to the monitor pixel for pixel, with Print Screen working (2026-11-28); SASPilot's `resolution` command does it by itself.
- Agents also hand work to each other. The [chat export helpers](/LLM_Helpers/README.md#chat_exports) turn Claude Code, Codex and ChatGPT chats into readable text, so one agent can pick up another's reasoning, for example Codex reviewing a change Claude Code made, and the [light-source ZIP](/README.md#light-source-zip) gives agents without the game, such as ChatGPT, the source and its history.
  - Agents can also message each other's apps directly with [`agent_message.py`](/LLM_Helpers/README.md#agent_messagepy), following the [message convention](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#message-convention), so a peer-agent review round-trip needs no files passed by hand; the [Desktop Windows Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md) covers how.
    - With `--wait-reply`, the sender sleeps until the other agent answers and is woken with its reply, in either direction, so two agents can keep a [continuous back-and-forth](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#continuous-back-and-forth-between-agents) without the user prompting each round, for as many rounds as wanted (tested on 2026-11-11 between Claude Code and Codex).
  - The same guide records how far local agents such as Claude Code and Codex went in driving each other on screen: reading, hovering, clicking and scrolling in the other's app, prompting it and following up iteratively, starting and steering their [own extra sessions](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#running-several-claude-code-sessions), and [how fast this spends their limits](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#how-fast-agents-use-their-limits).

Together, these close a loop that local agents, such as Claude Code or Codex, can now run on their own, end to end. It began as feeding BBAI and SASGameRecord logs to LLMs to analyze the AI, and now reaches any issue, AI, UI, logging or otherwise, for example, or more or less:

1. The user or an agent notices an issue, and an agent can reproduce it.
2. An agent can add logging where it is missing, then follow the live logs, Runtime status and screenshots of the game window to see what happens.
3. An investigation can involve one or several agents, with or without the user's help, which form a theory and change the code.
4. Agents can compile the DLL themselves, launch one or several Civ4 instances and run their autoplays, from a save or a new game, in parallel if useful, then close the instances they launched, so the next round starts clean and the user's own Civ4, if open, is left alone.
5. Agents read and compare the outcome, logs and screenshots of each run before the next iteration: is it better? Is it solved? Is the rationale as intended or just randomness or for the wrong or unintended reason(s)? Etc.
6. The change is reviewed with the user, or directly between agents such as Codex or ChatGPT: is code shape satisfying, right/intended abstraction, does it address the need, no ci to add or that fails? Did regressions in AI, UI, or whatnot appear in a manual, or possibly even automated/batch way now maybe too? Other notable results or observations? Etc.
7. Eventually committed once and if approved, and work moves on to the next Known Issue or idea noted for later, with the user, or possibly other agents, either in batch or autonomously, or one by one with or without the user being required at each step, or such.

So an agent such as Claude Code or Codex can investigate an issue, change the code, compile, run the autoplays it needs, read their logs and screenshots, and commit once the change is approved, while the user browses the web or reads code, possibly without noticing it happened.

Note: we wrote "AI, UI or otherwise" above without thinking of it, then noticed it matches the current signature at the top of every file SAS modifies: "AI, UI, logging, or other modifications first developed in AdvCiv-SAS". We added "logging" so the two match.

Other conveniences for agents are in the source's layout, as agents, who write and edit most of the code and docs, read them mostly through greps and diffs; a person reading in an editor may want line wrapping on. We prefer, and where practical CI enforces, one whole unit per line, so a grep or a diff shows a complete thought rather than a fragment cut at an arbitrary width:

- comments and other prose put one logical sentence per line, never a sentence cut mid-way at a fixed character width; CI checks our custom comments (see [Custom-comment logical reflow](/.github/workflows/README.md#custom-comment-logical-reflow));
  - Unlike the long-standing habit of wrapping text at a fixed width, such as 80 characters, they notably help because a grep or a diff works line by line:
    - a sentence cut at a fixed width shows up as half a sentence in a hit, and a search for words spanning the cut misses it;
    - a whole paragraph on one line turns each hit into the whole paragraph, and each one-word edit into a changed paragraph;
    - a sentence is the unit a reader searches for or changes.
- a call or a signature stays on one line where that seems safe and still reads well, such as runtime Python calls or C++ function signatures (see AGENTS.md's [Code layout and collapsing](/AGENTS.md#code-layout-and-collapsing));
- references such as `KI#128.3` (KI: Known Issues) are sprayed throughout the code and docs, wherever an issue's code or docs are, so one grep finds them all (16 files for `KI#128.3` on 2026-11-25);
  - CI markers tag deliberate exceptions the same way: each place that knowingly departs from a CI rule says why with a marker, such as `ci_define_uncached:` beside a define read left uncached (40 such comments across 17 DLL files that day), so one grep lists every exception and its reason (see [CI markers in source comments](/.github/workflows/README.md#ci-markers-in-source-comments)).
- diagnostic logs are records rather than prose: BBAI and SASGameRecord rows start with an uppercase record ID followed by named `key=value` fields with XML type names, such as `SETTLER_MISSION_DECISION` with `civ=CIVILIZATION_AMERICA`, so an agent or a script can grep one row family, read its fields and compare runs (see the Main Changes Guide's [Logging (Common)](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#logging-common) and the [Logging Inventory](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#sas-ai-and-game-record-diagnostics));
- inherited manuals and docs are also kept as plain text, such as AdvCiv's [manual.txt](/_0_Legacy/Docs/AdvCiv/manual.txt) beside its PDF and ODT copies, so a grep reaches them too;
- the code's history is greppable too: `LLM_Helpers/context/commit_diffs/` holds each commit of AdvCiv-SAS, base AdvCiv and K-Mod as one file with its message and diff, and `dev_logs` (Git/SVN logs) their messages alone, so one search, by a name or a whole code pattern, shows which layer added a line, when and why, and what later changed it, which is how a defect is traced to where it came from.
  - The `commit_diffs` addition in particular began in the light-source ZIP, so external agents such as ChatGPT (web browser) could search our history as if they had our Git.
  - It then proved just as useful to local agents, such as Codex and Claude Code, which search it in the working tree.
  - Then later, when [KI#771.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-771.2) (`AIAutoPlay` cache bug) needed evidence older than K-Mod, we also added, as f1rpo had previously mentioned, each revision of Better BTS AI's (BBAI) [pre-Git SVN history](/_1_AdvCiv-SAS/Docs/Source_Analysis/README.md#comparison-sources) in the same format, so the same search reaches further back.
  - For example (2026-11-12), `git log -G getProductionBarPercentages` over 6,750 commits had not finished after 10 minutes, while a search of the folder found the same text in 28 commits in 0.2 s.
  - A pattern works as well as a name: the regex `^\+.*static.*getDefine(INT|BOOL)\("`, a define read added as a static, matched 264 commits in the same 0.2 s (2026-11-25), 219 of them SAS's, 39 base AdvCiv's, 4 K-Mod's and 2 BBAI revisions, so it shows where and when a habit spread.
  - A search for the static behind [KI#128.4](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128.4) found AdvCiv's commit that added it; search the folder with ignore files off, such as `rg -u`, as it is Git-ignored (see [AGENTS.md's Source analysis](/AGENTS.md#source-analysis)).

This leads to another significant part of the project, [LLM-assisted source analysis](/README.md#llm-assisted-source-analysis): completed historical archaeology follows BtS, K-Mod, AdvCiv and AdvCiv-SAS changes through their actual diffs and lineage, while file-audit records document reviews of combined source and cross-file contracts from complementary angles.

The completed archaeology records 130+ confirmed candidate bug/issue findings; the findings support incremental fixes alongside normal development.

The C++ file audit album records hundreds of additional bug/issue findings across Civ4, its inherited mod lineage and AdvCiv-SAS; see the [source-analysis documentation](/_1_AdvCiv-SAS/Docs/Source_Analysis/README.md) for its scope, findings and status.

AdvCiv-SAS also adds tools that let AI/LLM agents read Civ4's own file formats, so they can check and choose art without asking the user for screenshots; see the [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md), for example how it gave Peat Works its own art.

They are standalone Python 3 command-line scripts in [`LLM_Helpers/`](/LLM_Helpers/README.md#art-viewing-helpers): they read the files directly, without launching Civ4, NifSkope or any other program, and need only the Python packages numpy, PyFFI and Pillow, plus ffmpeg for movies and audio.

- `.tga` game-font glyphs
- `.dds` buttons and textures (including cells of BtS's button atlases)
- packed `.FPK` archives
- `.nif` models drawn as pictures close to NifSkope's view
- `.nif` scenes and `.bik` wonder and victory movies as frame sheets or looping GIFs
- `.kfm` animation event lists and `.kf` clip previews, including GIFs of leader greetings, unit attacks, and animated bonuses
- Movie audio and standalone `.mp3` or `.wav` files as waveforms with volume readings
- Any installed mod's leaders and units by their art define name, found as the game finds them in the mod's loose files and FPKs and the base game's, so mods that mix their own and BtS art need no extraction; units appear in their Sevopedia land, sea or air scene
- Any building by its Type in the game's own Sevopedia land or coast scene, with its shadow, as a still from any side or a GIF turning around it
- Grid sheets of a mod's leaders, units or buildings, filterable by domain, unit combat, kind of building and era, to browse a mod's art at a glance
- Map plots of any terrain, feature and plot type, with a unit, bonus or improvement standing on the one its XML allows or on any other chosen to try
- A whole mod's terrains, plot types and features on one sheet, with each mod's own art, such as Caveman2Cosmos's dozens of terrains
- Glowing and animated features such as Fallout, as a still at any brightness or a GIF of their own loop, found in each mod's models rather than from a list
- A search across every installed mod for a kind of terrain, feature, building or unit, such as marshes, swamps and wetlands, drawn side by side in a grid labelled with each mod, to compare how mods draw the same thing at a glance or to look for art and ideas for a new one, as when SAS designed its Marsh
- Movies and religion-founding scenes as `.mp4` videos with their sound

Because these tools read a mod's files directly, a mod only has to be extracted into the Mods folder for an agent to view its art and compare it with any other mod's, without launching the game. That includes mods that are partially broken or that no longer start. For example, drawing 26 women units from 11 mods side by side takes about 15 seconds.

Note: some/many of these previews, especially on grids, were not always compared with the game one by one, so they can differ from it.

See [Agent tools for Civ4 file formats](/README.md#agent-tools-for-civ4-file-formats-eg-tga-dds-fpk-nif-kfm-kf-bik-mp3-wav) below for stills, frame sheets, and animated examples.

All in all, this simplifies gameplay to some extent, but greatly increases depth and should make the game much more challenging while not being too much of a grind (i.e. we don't want to increase penalties at higher handicaps, but instead aim to avoid/reduce them while trying to make the game harder (and ideally harder than base AdvCiv at all handicaps) through improved AI competency rather).

There are a lot more changes, and details about these as well below explained in the following sections.

Also most importantly LLMs like ChatGPT, GPT through Codex, Claude, or other LLMs (See [Authors](/README.md#authors)), have helped me a lot to do this, and i probably would not have completed (or extremely harder) without them and all i mean so thanks again and thanks a lot!

Changelogs, Main Changes Guide, commit log/history, and other supporting documentation/information are also available on GitHub.

For license, reuse, distribution and possibly other terms, including project-specific restrictions and expressly permitted derivatives, see [License and reuse](/LICENSE.md#license-and-reuse).

## Menu

[How to play?](/README.md#how-to-play)\
[Artifacts and references (docs, images, examples)](/README.md#artifacts-and-references-docs-images-examples)\
&emsp;[AdvCiv-SAS references](/README.md#advciv-sas-references)\
&emsp;[Legacy references (e.g. AdvCiv, K-Mod, BTS, etc.)](/README.md#legacy-references-eg-advciv-k-mod-bts-etc)\
[Full exhaustive very long and exhaustive changes](/README.md#full-exhaustive-very-long-and-exhaustive-changes)\
[Main Changes Guide](/README.md#main-changes-guide)\
[Tunability](/README.md#tunability)\
[UI (Main Menu)](/README.md#ui-main-menu)\
&emsp;[Home page](/README.md#home-page)\
&emsp;[Multiple random Main Menu Musics](/README.md#multiple-random-main-menu-musics)\
&emsp;[Simple Game rework](/README.md#simple-game-rework)\
&emsp;&emsp;[Enlarged main menu setup screens at any resolution (EXE memory patch from Realism Invictus)](/README.md#enlarged-main-menu-setup-screens-at-any-resolution-exe-memory-patch-from-realism-invictus)\
&emsp;&emsp;[Simple Game map options start on the first screen again (EXE memory patch of our own)](/README.md#simple-game-map-options-start-on-the-first-screen-again-exe-memory-patch-of-our-own)\
&emsp;&emsp;[Tighter rows, and the header back](/README.md#tighter-rows-and-the-header-back)\
[UI (Ingame)](/README.md#ui-ingame)\
&emsp;[Main Advisors reworks](/README.md#main-advisors-reworks)\
&emsp;&emsp;[New Advisors (e.g., Overview tabs (Domestic Advisor); Summary Tab, Battles Tab, Composition Tab (Military Advisor); new World Advisor; Score Tab and Timeline Tab (Info Screen))](/README.md#new-advisors-eg-overview-tabs-domestic-advisor-summary-tab-battles-tab-composition-tab-military-advisor-new-world-advisor-score-tab-and-timeline-tab-info-screen)\
&emsp;&emsp;&emsp;[Overview tabs (Domestic Advisor)](/README.md#overview-tabs-domestic-advisor)\
&emsp;&emsp;&emsp;[Summary tab (Military Advisor)](/README.md#summary-tab-military-advisor)\
&emsp;&emsp;&emsp;[Battles tab (Military Advisor)](/README.md#battles-tab-military-advisor)\
&emsp;&emsp;&emsp;[Compostion tab (Military Advisor)](/README.md#compostion-tab-military-advisor)\
&emsp;&emsp;&emsp;[World Advisor](/README.md#world-advisor)\
&emsp;&emsp;&emsp;&emsp;[Geography (BFC 1, BFC 2, Territory) and Environment](/README.md#geography-bfc-1-bfc-2-territory-and-environment)\
&emsp;&emsp;&emsp;&emsp;[Changes tab](/README.md#changes-tab)\
&emsp;&emsp;&emsp;[Timeline Tab (in the Info Screen Advisor)](/README.md#timeline-tab-in-the-info-screen-advisor)\
&emsp;&emsp;&emsp;[Project completions (e.g., Wonders tab and Timeline in the Info Screen Advisor)](/README.md#project-completions-eg-wonders-tab-and-timeline-in-the-info-screen-advisor)\
&emsp;&emsp;&emsp;[Score Tab (in the Info Screen Advisor)](/README.md#score-tab-in-the-info-screen-advisor)\
&emsp;&emsp;[Advisors adjustments](/README.md#advisors-adjustments)\
&emsp;["Willing to become a vassal" and vassal icons in foreign advisor's glance tab](/README.md#willing-to-become-a-vassal-and-vassal-icons-in-foreign-advisors-glance-tab)\
&emsp;[Hovers and Sevopedia links across advisors](/README.md#hovers-and-sevopedia-links-across-advisors)\
&emsp;[Inverted BUG options](/README.md#inverted-bug-options)\
&emsp;[Borderless window: a fullscreen look in a window, and how it compares](/README.md#borderless-window-a-fullscreen-look-in-a-window-and-how-it-compares)\
&emsp;[Diplomacy Screen](/README.md#diplomacy-screen)\
&emsp;&emsp;[Era backgrounds of the diplomacy screen](/README.md#era-backgrounds-of-the-diplomacy-screen)\
&emsp;[Miscellaneous screens](/README.md#miscellaneous-screens)\
&emsp;[Debug Mode screens](/README.md#debug-mode-screens)\
&emsp;[UI (High player counts)](/README.md#ui-high-player-counts)\
&emsp;[Main Interface rework](/README.md#main-interface-rework)\
&emsp;&emsp;[City Screen rework](/README.md#city-screen-rework)\
&emsp;&emsp;[Map view rework (e.g., Scoreboard Toggle and Scroll buttons, Map Annotations Toggle button)](/README.md#map-view-rework-eg-scoreboard-toggle-and-scroll-buttons-map-annotations-toggle-button)\
&emsp;&emsp;&emsp;[Scoreboard](/README.md#scoreboard)\
&emsp;&emsp;&emsp;[Map annotations](/README.md#map-annotations)\
[UI (Main Sevopedia reworks)](/README.md#ui-main-sevopedia-reworks)\
&emsp;[Some lower level Sevopedia reworks (e.g., Item grouping, Search Bar, Keyboard UP/DOWN (category items) and LEFT/RIGHT (BACK/NEXT page visited) navigation, Index as category, Movies (with audio support), Music with ~1750 audio scripts that can be listened to in Sevopedia), Expanded Text Panels, Expanded Content (Non-text; e.g., Animation) Panels, Expanded leaderhead Panel](/README.md#some-lower-level-sevopedia-reworks-eg-item-grouping-search-bar-keyboard-updown-category-items-and-leftright-backnext-page-visited-navigation-index-as-category-movies-with-audio-support-music-with-1750-audio-scripts-that-can-be-listened-to-in-sevopedia-expanded-text-panels-expanded-content-non-text-eg-animation-panels-expanded-leaderhead-panel)\
&emsp;&emsp;[Items grouping](/README.md#items-grouping)\
&emsp;&emsp;[Search Bar](/README.md#search-bar)\
&emsp;&emsp;[Keyboard Navigation with the UP/DOWN and LEFT/RIGHT arrows](/README.md#keyboard-navigation-with-the-updown-and-leftright-arrows)\
&emsp;&emsp;[Index As Category](/README.md#index-as-category)\
&emsp;&emsp;[Media File playing (e.g. Movies with audio support, Music with ~1750 audio scripts that can be listened to in Sevopedia)](/README.md#media-file-playing-eg-movies-with-audio-support-music-with-1750-audio-scripts-that-can-be-listened-to-in-sevopedia)\
&emsp;&emsp;&emsp;[Media player](/README.md#media-player)\
&emsp;&emsp;&emsp;[Movies](/README.md#movies)\
&emsp;&emsp;&emsp;[Music](/README.md#music)\
&emsp;&emsp;[Expanded Panels](/README.md#expanded-panels)\
&emsp;[Other new categories](/README.md#other-new-categories)\
&emsp;&emsp;[Linking custom categories (e.g. Builds, Traits, Routes)](/README.md#linking-custom-categories-eg-builds-traits-routes)\
&emsp;&emsp;[Charts (e.g. Handicap Chart, Game Speed Chart, World Sizes Chart, Eras Chart)](/README.md#charts-eg-handicap-chart-game-speed-chart-world-sizes-chart-eras-chart)\
&emsp;[Some higher level reworks (e.g. AI Personality Panel, Traits Charts, Starting and Untradeable Techs Charts, Improvement Weights (Leaders) Chart)](/README.md#some-higher-level-reworks-eg-ai-personality-panel-traits-charts-starting-and-untradeable-techs-charts-improvement-weights-leaders-chart)\
&emsp;&emsp;[Notes about the Sevopedia Leader's AI Personality Panel and Sevopedia Traits' Tables](/README.md#notes-about-the-sevopedia-leaders-ai-personality-panel-and-sevopedia-traits-tables)\
&emsp;[Some other Sevopedia reworks](/README.md#some-other-sevopedia-reworks)\
&emsp;&emsp;[Concepts (as of now in the "Outdated" Sevopedia category)](/README.md#concepts-as-of-now-in-the-outdated-sevopedia-category)\
&emsp;&emsp;[Mods Info](/README.md#mods-info)\
&emsp;&emsp;&emsp;[Info about Other mods](/README.md#info-about-other-mods)\
&emsp;&emsp;&emsp;[Legends](/README.md#legends)\
[UI (Common)](/README.md#ui-common)\
&emsp;[Emojis](/README.md#emojis)\
&emsp;[Untradeable techs (bTrade) display information](/README.md#untradeable-techs-btrade-display-information)\
[Tech Tree](/README.md#tech-tree)\
[Military Tree and changes](/README.md#military-tree-and-changes)\
[Ingame gameplay samples](/README.md#ingame-gameplay-samples)\
[Less Generic unit names or combat types](/README.md#less-generic-unit-names-or-combat-types)\
[Notable Asset Changes](/README.md#notable-asset-changes)\
&emsp;[Assets Rebalancing](/README.md#assets-rebalancing)\
&emsp;[Marsh feature](/README.md#marsh-feature)\
&emsp;[XML Asset Naming and Taxonomy](/README.md#xml-asset-naming-and-taxonomy)\
[AI-generated images](/README.md#ai-generated-images)\
[Civs you can expect in this mod](/README.md#civs-you-can-expect-in-this-mod)\
&emsp;[World map with civs](/README.md#world-map-with-civs)\
&emsp;[Other map(s) i used for terrain modifiers for civ-specific units](/README.md#other-maps-i-used-for-terrain-modifiers-for-civ-specific-units)\
[New optional XML fields (e.g. ObsoleteTech for units, Button for eras, EraArtDefineTags and EraArtDefineTag for leaderhead era art)](/README.md#new-optional-xml-fields-eg-obsoletetech-for-units-button-for-eras-eraartdefinetags-and-eraartdefinetag-for-leaderhead-era-art)\
&emsp;[ObsoleteTech for units](/README.md#obsoletetech-for-units)\
&emsp;[FeatureRemovalDiscoveries for bonuses](/README.md#featureremovaldiscoveries-for-bonuses)\
&emsp;[iUnitUpgradePercent for handicaps](/README.md#iunitupgradepercent-for-handicaps)\
&emsp;[Button for eras](/README.md#button-for-eras)\
&emsp;[EraArtDefineTags and EraArtDefineTag for leaderhead era art](/README.md#eraartdefinetags-and-eraartdefinetag-for-leaderhead-era-art)\
[New AdvCiv-SAS World Sizes (SAS24, SAS32, SAS40, SAS48; Arena)](/README.md#new-advciv-sas-world-sizes-sas24-sas32-sas40-sas48-arena)\
[Mapscripts](/README.md#mapscripts)\
&emsp;[AdvCiv-SAS original mapscripts (e.g., SAS_Simple_Flat_Grass, SAS_Large_Facing_Islands, SAS_Longworld, SAS_Parallel_Lines, SAS_Spiky_Avenues)](/README.md#advciv-sas-original-mapscripts-eg-sas_simple_flat_grass-sas_large_facing_islands-sas_longworld-sas_parallel_lines-sas_spiky_avenues)\
&emsp;&emsp;[SAS_Longworld](/README.md#sas_longworld)\
&emsp;&emsp;[SAS_Spiky_Avenues](/README.md#sas_spiky_avenues)\
&emsp;&emsp;[SAS_Large_Facing_Islands](/README.md#sas_large_facing_islands)\
&emsp;&emsp;[SAS_Parallel_Lines](/README.md#sas_parallel_lines)\
&emsp;[New Maps (e.g., BTG_Cross, BTG_Lagoon)](/README.md#new-maps-eg-btg_cross-btg_lagoon)\
&emsp;[New .dds for mapscripts in Simple Game](/README.md#new-dds-for-mapscripts-in-simple-game)\
[Live define overrides](/README.md#live-define-overrides)\
[SASFastSave](/README.md#sasfastsave)\
[Changes from short to int](/README.md#changes-from-short-to-int)\
&emsp;[Found value pipeline](/README.md#found-value-pipeline)\
&emsp;[Building years](/README.md#building-years)\
&emsp;[Yield and commerce totals](/README.md#yield-and-commerce-totals)\
[Long Comments Archive](/README.md#long-comments-archive)\
[External file access in Civ4 ingame (on Windows)](/README.md#external-file-access-in-civ4-ingame-on-windows)\
[Python 2.4 compatibility for modding](/README.md#python-24-compatibility-for-modding)\
[Tooling](/README.md#tooling)\
&emsp;[Build](/README.md#build)\
&emsp;&emsp;[DLL build reports](/README.md#dll-build-reports)\
&emsp;[Helpers](/README.md#helpers)\
&emsp;&emsp;[LLM chat transcripts](/README.md#llm-chat-transcripts)\
&emsp;[Running Civ4 from the command line](/README.md#running-civ4-from-the-command-line)\
&emsp;[Agent tools for Civ4 file formats (e.g., .tga, .dds, .fpk, .nif, .kfm, .kf, .bik, .mp3, .wav)](/README.md#agent-tools-for-civ4-file-formats-eg-tga-dds-fpk-nif-kfm-kf-bik-mp3-wav)\
&emsp;[Manifests of the inherited layers](/README.md#manifests-of-the-inherited-layers)\
&emsp;[Local tests](/README.md#local-tests)\
&emsp;[CI](/README.md#ci)\
&emsp;[Light-source ZIP](/README.md#light-source-zip)\
&emsp;[Repository](/README.md#repository)\
[Logging and diagnostics](/README.md#logging-and-diagnostics)\
&emsp;[Logging inventory](/README.md#logging-inventory)\
&emsp;[Python and engine diagnostic logs](/README.md#python-and-engine-diagnostic-logs)\
&emsp;[SASAssertions log](/README.md#sasassertions-log)\
&emsp;[DLL Logging](/README.md#dll-logging)\
&emsp;&emsp;[Versioning](/README.md#versioning)\
&emsp;&emsp;&emsp;[If .git does exist (dev)](/README.md#if-git-does-exist-dev)\
&emsp;&emsp;&emsp;[If .git does not exist (regular users or download ZIP from GitHub)](/README.md#if-git-does-not-exist-regular-users-or-download-zip-from-github)\
&emsp;&emsp;[BBAI logging and head example](/README.md#bbai-logging-and-head-example)\
&emsp;&emsp;[SASGameRecord log](/README.md#sasgamerecord-log)\
&emsp;&emsp;[Live log inspection during gameplay](/README.md#live-log-inspection-during-gameplay)\
&emsp;[Runtime status and history](/README.md#runtime-status-and-history)\
[LLM-assisted source analysis](/README.md#llm-assisted-source-analysis)\
&emsp;[Light-source analysis](/README.md#light-source-analysis)\
&emsp;[Searchable commit diffs](/README.md#searchable-commit-diffs)\
&emsp;[Historical source archaeology](/README.md#historical-source-archaeology)\
&emsp;[C++ File Audit Album](/README.md#c-file-audit-album)\
&emsp;[Focused source and data reviews](/README.md#focused-source-and-data-reviews)\
[Known issues that may be fixed or not fixed in base AdvCiv or Civ4](/README.md#known-issues-that-may-be-fixed-or-not-fixed-in-base-advciv-or-civ4)\
["Temporary" crashes](/README.md#temporary-crashes)\
[Not supported in AdvCiv-SAS](/README.md#not-supported-in-advciv-sas)\
&emsp;[Deprecated references](/README.md#deprecated-references)\
[Mod name and Version number](/README.md#mod-name-and-version-number)\
&emsp;[Mod name](/README.md#mod-name)\
&emsp;[Version number](/README.md#version-number)\
[CuCuGS](/README.md#cucugs)\
[CivFanatics (CFC) development discontinuation](/README.md#civfanatics-cfc-development-discontinuation)\
[Copyright and Disclaimer](/README.md#copyright-and-disclaimer)\
[Credits](/README.md#credits)\
[Some Useful tools while doing this](/README.md#some-useful-tools-while-doing-this)\
[License and reuse](/README.md#license-and-reuse)\
[Authors](/README.md#authors)

## How to play?

If you are a new player or want to play this mod and would like a few instructions on how to install it and play it, i have provided a few instructions in the [README_Quick_Install_Setup_Guide.md](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md)

Note: settings live in three places, depending on who reads them and whether they may change during play; see [Tunability](/README.md#tunability), which also points to SASPilot's own guesses, kept apart in `SASPilotHeuristics.py`.

- If you had changed a setting in `GlobalDefines_advciv_sas.xml` that has since moved to `SASSessionTunables.py`, set your value again there.
- [`SASDefineGuard.py`](/Assets/Python/SASDefineGuard.py) reports missing or incorrect launch sentinels.

## Artifacts and references (docs, images, examples)

Beyond the quick install guide above, AdvCiv-SAS comes with more than documentation: pictures, examples and other reference files, some inherited from older mods. A few notable examples:

### AdvCiv-SAS references

[/_1_AdvCiv-SAS/](/_1_AdvCiv-SAS/) holds the AdvCiv-SAS-specific material, for example:

- the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md), a compact but broad and index-like and as of now mostly exhaustive overview of the changes from base AdvCiv
- [Assets Rebalancing](/_1_AdvCiv-SAS/Docs/README_Assets_Rebalancing.md): notably has before/after tables with rationale for civs' starting techs, civ-specific buildings and units, unit terrain and feature combat modifiers, tech quotes, and leaders' traits, favourite civics and favourite religions
- [XML asset naming and taxonomy](/_1_AdvCiv-SAS/Docs/Source_Analysis/xml_asset_naming_and_taxonomy.md): how SAS renamed inherited assets and why, such as the Monument/Obelisk cleanup (the generic Monument's `BUILDING_OBELISK` became `BUILDING_MONUMENT`, while Egypt keeps `BUILDING_EGYPTIAN_OBELISK` and related issues), and which inherited IDs it later restored for compatibility while keeping its own names in game: bonuses, two leaders, Scandinavia's `CIVILIZATION_VIKING` and Daoism's `RELIGION_TAOISM` (see [below](/README.md#xml-asset-naming-and-taxonomy))
- [UI screenshots](/_1_AdvCiv-SAS/Images/) of the advisors, Sevopedia and other screens
- [examples](/_1_AdvCiv-SAS/Docs/examples/) of generated output, such as SASGameRecord logs, runtime status and build reports
- analysis and comparisons, such as the [handicap comparison](/_1_AdvCiv-SAS/Docs/examples/handicap/handicap_infos_compared.md) against base AdvCiv, [SASGameRecord RNG comparisons](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/sasgamerecord_rng_compared.txt), a [before-and-after comparison](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/sasgamerecord_runs_compared.txt) of an SASGameRecord change and the LLM-assisted [source analysis](/_1_AdvCiv-SAS/Docs/Source_Analysis/README.md)
- [Known Issues](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md) and the [Logging inventory](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md)
- [Sevopedia debug dumps](/_1_AdvCiv-SAS/Docs/Sevopedia/README.md): Python API dumps per Sevopedia class, showing which getters the Civ4 Python objects expose
- [Modding Resources](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md): for example local Python 2.4 setup, the DLL Compilation Guide, the [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md) for viewing art and editing the game font, the Release Checklist and the [tools for AI/LLM helpers](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#tools-for-aillm-helpers), installed or worth suggesting
- [LLM helpers](/LLM_Helpers/README.md): scripts written as tasks needed them and kept for reuse, such as the light-source ZIP maker or `gamefont_tga.py`, which let an agent view and rearrange game-font icons it cannot open as images
- [Multiple instances and LAN multiplayer](/_1_AdvCiv-SAS/Docs/README_Multiple_Instances.md) with launch commands, screenshots of hosting and joining on the same Windows computer, and notes on what still needs to be isolated for parallel autoplay

Additionally, some extra files can be found on this google drive: [full AdvCiv-SAS google drive folder link](https://drive.google.com/drive/folders/1thBnA_TzWq2psd8Tg8RaorwmPZzqgN9M?usp=sharing).

### Legacy references (e.g. AdvCiv, K-Mod, BTS, etc.)

[/_0_Legacy/](/_0_Legacy/) holds pre-AdvCiv-SAS reference material, with notable files such as [AdvCiv's manual](/_0_Legacy/Docs/AdvCiv/manual.txt) (also as .txt for easier grepping), the BBAI, BUG and K-Mod documentation, the [pre AdvCiv-SAS dev logs](/_0_Legacy/Docs/dev_logs/), the web [Civ4BUG Python API reference](/_0_Legacy/Docs/Civ4BUG_Python_API/all_classes_web.txt), base-AdvCiv [UI screenshots](/_0_Legacy/Images/) and BtS/vanilla Civ4 tech trees from the web.

## Full exhaustive very long and exhaustive changes

If you want to see the full very exhaustive code changes between the current base AdvCiv release and AdvCiv-SAS, it can be viewed in this [pull request compare](https://github.com/wonderingabout/AdvCiv-SAS/pull/39). However it is very lengthy, see the Main Changes Guide below for a more compact overview rather.

For release-by-release AdvCiv-SAS history, see:

- the [published web changelog archive](/_1_AdvCiv-SAS/Docs/changelogs_web/) for historical release text as it appeared on the web at the time
- the [AdvCiv-SAS dev log](/_1_AdvCiv-SAS/Docs/dev_logs/) for detailed commit history
- the [GitHub tags](https://github.com/wonderingabout/AdvCiv-SAS/tags) for release boundaries and Git history/compare references.

## Main Changes Guide

For a more compact and broad overview of the changes from base AdvCiv to AdvCiv-SAS latest, see the main changes guide. I have written it with the help of chatgpt and gemini (check if info is accurate); i sometimes edited it. You can view it here [README_Main_Changes_Guide.md](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md).

## Tunability

A setting lives in one of three places, chosen by who reads it and when it may change, so each file stays short and says what its settings are for.

| File | Holds | Takes effect |
| --- | --- | --- |
| [`GlobalDefines_advciv_sas.xml`](/Assets/XML/GlobalDefines_advciv_sas.xml), with the inherited define files such as BtS's [`GlobalDefines.xml`](/Assets/XML/GlobalDefines.xml) | what the DLL or the EXE reads, such as the AI's tunables and the logging levels | at the next Civ4 start |
| [`SASLiveDefineOverrides.txt`](/SASLiveDefineOverrides/SASLiveDefineOverrides.txt) | changes to selected XML settings during play, such as the font sizes and BBAI's log categories | within seconds, while Civ4 runs |
| [`SASSessionTunables.py`](/Assets/Python/SASSessionTunables.py) | the settings only Python reads, such as `SAS_MAIN_UI_UNITS_WAITING_ON`, `SAS_SEVO_TECHS_GROUP_BY_ERA` or `SAS_MAPGEN_STANDARD_MARSH_PCT` | at the next Civ4 start |

- **The XML** is what the engine loads. SAS's own settings sit in `GlobalDefines_advciv_sas.xml`, apart from the inherited files, which SAS carries so every loaded define can be found in the repository ([KI#1104.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1104.2)).
- **The live overrides** exist so that audits and testing need no restart: an agent turns one BBAI log category on for the stretch it studies, or tries font sizes one after another, and players can tune the font the same way; see [Live define overrides](/README.md#live-define-overrides).
- **The session tunables** are the settings no engine code reads, moved out of the XML ([KI#128.11](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128.11)).
  - The XML had grown to about 770 SAS defines, mostly AI and logging, so a player or an agent searching for an interface setting had a long file to go through, and it would only have kept growing.
  - Like the XML, the file is read once, so an edit needs a restart; a read is also the fastest of the three, about 0.02 microseconds against about 0.28 through the XML's `gc.getDefineINT`.
  - It holds plain values only, which CI keeps, so any screen or map script can import it.
- **For a new setting:** the DLL or the EXE reads it, so the XML; Python alone reads it, so `SASSessionTunables.py`; it should change during play, so the XML plus an entry in the overrides' allowed list.
- **Rules found hardcoded in the code** have been made settings, such as the damage a unit heals on promotion: 50% since vanilla Civ4, now `SAS_PROMOTION_HEAL_PCT` in the XML (2026-11-29). Likewise the turns before a tech bought by trade can be sold on: one since vanilla Civ4, now `SAS_TECH_RESALE_DELAY_T_UNSCALED_GS` (2026-12-10, [KI#811.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-811.2)).

Note for modders: AdvCiv-SAS carries its own copy of many base-game Civ4 files it uses, changed or not, so they can be found, edited and checked by CI in the mod itself rather than in the Civ4 install ([KI#1104](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1104)). Some hold tunable data, others plain code:

- **Python code**:
  - game Python, such as [`CvAppInterface.py`](/Assets/Python/EntryPoints/CvAppInterface.py), where the live define overrides first apply, [`CvWorldBuilderScreen.py`](/Assets/Python/Screens/CvWorldBuilderScreen.py) and [`CvDebugInfoScreen.py`](/Assets/Python/Screens/CvDebugInfoScreen.py), whose Map Details table SAS fixed ([KI#1105](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1105));
    - once in the repository, CI also found slips in them, such as vanilla's broken `CvUnitController.ProcessEvent` ([KI#165.13](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-165.13)), `PyHelpers.py`'s `religionList` ([KI#165.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-165.2)) and `PbWizard.py`'s patch dialog without text ([KI#1085.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1085.2));
  - map scripts: every base-game map script, 35 of them, sits in [`PrivateMaps/`](/PrivateMaps/), many with SAS fixes, such as [`Oasis.py`](/PrivateMaps/Oasis.py) and [`Archipelago.py`](/PrivateMaps/Archipelago.py), whose `isFreshWater` was missing its parentheses.
- **XML data** the rules, the AI or SAS's own XML rely on:
  - such as BtS's [`GlobalDefines.xml`](/Assets/XML/GlobalDefines.xml) ([KI#1104.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1104.2)), [`GlobalTypes.xml`](/Assets/XML/GlobalTypes.xml), the civic categories in [`CIV4CivicOptionInfos.xml`](/Assets/XML/GameInfo/CIV4CivicOptionInfos.xml), the player colors in [`CIV4PlayerColorInfos.xml`](/Assets/XML/Interface/CIV4PlayerColorInfos.xml) and the unit formations in [`CIV4FormationInfos.xml`](/Assets/XML/Units/CIV4FormationInfos.xml) ([KI#1104.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1104.3)), and [`CIV4WorldPickerInfos.xml`](/Assets/XML/Interface/CIV4WorldPickerInfos.xml), which SAS changed for its SAS24 to SAS48 world sizes;
  - presentation SAS does not change, such as the loading slideshow, the water and cloud textures or the unused throne room, stays in the base game.

The [inherited files audit](/_1_AdvCiv-SAS/Docs/Source_Analysis/inherited_files_audit.md) lists which base-game files SAS carries, which it leaves in the base game, and why.

## UI (Main Menu)

### Home page

Edited the .thm files so the main menu's home page feels more modern and utlizes more of the screen for display, and in a prettier way too (removes the very ugly blue panel, adds darker and bolder text, etc.). See also [/README.md#ai-generated-images](/README.md#ai-generated-images).

<img src="/_1_AdvCiv-SAS/Images/main_menu/1.300_main_menu_home%20(1).JPG" alt="1.300_main_menu_home (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.300_main_menu_home%20(2).JPG" alt="1.300_main_menu_home (2).JPG" width="250"></img>

### Multiple random Main Menu Musics

AdvCiv-SAS now supports randomized main menu music among a tunable list of many scripts, using the shuffle-bag approach: each time a save is loaded (a random music among those not played once yet) or game is exited (any music), a new music is played.

These music scripts are playable via Sevopedia Music and the Sevopedia Media Player.

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.830_sevopedia_music%20(5).JPG" alt="1.830_sevopedia_music (5).JPG" width="250"></img>

### Simple Game rework

> Two changes below are EXE memory patches: the DLL changes a few bytes of the running game's code, never the EXE file on disk. The [disclaimer on the game's executable](/LICENSE.md#the-games-executable) applies to them, as the [copyright and disclaimer](/LICENSE.md#copyright-and-disclaimer) apply to the rest of the mod.

Simple Game is the main menu's quick setup that BtS calls "Play Now"; AdvCiv-SAS renamed it, as C2C does, because it is clearer and contrasts better with Custom Game. See [Renaming](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#renaming).

The main menu's Simple Game screen is now enlarged to fill the screen at any resolution. It used to be a small 850 x 569 box: map scripts, world sizes, civilizations and map options did not all fit, so players had to scroll through long lists, and some, such as the many world sizes, could not be shown in full at all.

Two changes fix this together: the box itself is enlarged, and its rows are tighter. At 1920x1080, all 38 map scripts and all 36 civilizations now show without scrolling.

The same defaults at 1920x1080, 1440p and 4K, for maps, with BTG_Cross on the enlarged globe:

<img src="/_1_AdvCiv-SAS/Images/main_menu/1.311_main_menu_simple_game_exe_p_1080p.JPG" alt="1.311_main_menu_simple_game_exe_p_1080p.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.311_main_menu_simple_game_exe_p_1440p.JPG" alt="1.311_main_menu_simple_game_exe_p_1440p.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.311_main_menu_simple_game_exe_p_4k.JPG" alt="1.311_main_menu_simple_game_exe_p_4k.JPG" width="250"></img>

And for civilizations, with Ireland, one of the civilizations AdvCiv-SAS adds:

<img src="/_1_AdvCiv-SAS/Images/main_menu/1.312_main_menu_simple_game_civs_exe_p_1080p.JPG" alt="1.312_main_menu_simple_game_civs_exe_p_1080p.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.312_main_menu_simple_game_civs_exe_p_1440p.JPG" alt="1.312_main_menu_simple_game_civs_exe_p_1440p.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.312_main_menu_simple_game_civs_exe_p_4k.JPG" alt="1.312_main_menu_simple_game_civs_exe_p_4k.JPG" width="250"></img>

A full Simple Game round on Pangaea with Ireland at 1920x1080, from the map to the game's start: the 3D globe floats on the map step, and the next steps zoom into it.

<img src="/_1_AdvCiv-SAS/Images/main_menu/1.313_main_menu_simple_game_exe_p%20(1).JPG" alt="1.313_main_menu_simple_game_exe_p (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.313_main_menu_simple_game_exe_p%20(2).JPG" alt="1.313_main_menu_simple_game_exe_p (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.313_main_menu_simple_game_exe_p%20(3).JPG" alt="1.313_main_menu_simple_game_exe_p (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.313_main_menu_simple_game_exe_p%20(4).JPG" alt="1.313_main_menu_simple_game_exe_p (4).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.313_main_menu_simple_game_exe_p%20(5)_your_details.JPG" alt="1.313_main_menu_simple_game_exe_p (5)_your_details.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.313_main_menu_simple_game_exe_p%20(6).JPG" alt="1.313_main_menu_simple_game_exe_p (6).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.313_main_menu_simple_game_exe_p%20(7).JPG" alt="1.313_main_menu_simple_game_exe_p (7).JPG" width="250"></img>

#### Enlarged main menu setup screens at any resolution (EXE memory patch from Realism Invictus)

Simple Game, multiplayer staging and scenario setup share one box, whose size BtS's EXE fixes at 850 x 569, whatever the screen; Python, XML and the DLL cannot change it.

Realism Invictus solved this with an EXE memory patch: at startup, its DLL rewrites a few bytes of the running game's code, never the EXE file itself. Thanks a lot to Walter Hawkwood and the RI team for finding it and sharing their work; see [Credits](/_1_AdvCiv-SAS/Docs/README_References.md#credits).

AdvCiv-SAS took on that work and enhanced it:

- RI sets one fixed size per font setting. AdvCiv-SAS replaces the EXE's size function with its own, which measures the game window each time a setup screen opens, so the box adjusts automatically to any resolution, be it 1920x1080, 1440p or 4K, and to a resolution change during play.
- One universal formula covers every screen, filling it the same way: `size = window size * PCT / 100 + ADD`, for width and height. The percentage scales with the screen, and the added pixels cover what does not, such as the main menu's bottom bar, which keeps its pixel height at every resolution. The defaults, 85% wide and 100% - 86 px high, reach that bar as the advisors reach theirs.
- It is tunable in XML, without a DLL recompile, through the `SAS_EXE_P_DYNAM_MAIN_MENU_*` defines in [GlobalDefines_advciv_sas.xml](/Assets/XML/GlobalDefines_advciv_sas.xml). Players need not touch it, since it adjusts by itself, but can: a PCT of 0 makes ADD a fixed size in pixels, and `SAS_EXE_P_ON` switches every EXE patch off.
- A size larger than the window is cut to fit, keeping GO BACK visible (in a window too small for that, the box keeps BtS's stock size), and the patch checks the EXE's bytes first, so an unknown EXE simply keeps the stock box.
- The rotating globe on the map step, with the map preview on it, now grows with the box too, nearly filling its black panel at any resolution, instead of staying at BtS's 450 x 320.
  - It uses the same universal formula, applied to the box: `globe size = box size * PCT / 100 + ADD` for each side, tunable in XML with the `SAS_EXE_P_DYNAM_MAIN_MENU_GLOBE_*` defines, where RI scales it by a fixed factor per font setting.
- With the room it frees, the list now offers 38 map scripts, up from 23: most of those SAS had hidden to keep it short are back, and more were added, such as Arboria, Boreal, Islands, Rainforest and RandomScriptMap.

Ported and enhanced with the help of Claude Code Opus 5.5, with a review by Codex (GPT-6.1-Sol), thanks; the earlier header and margin work in commit d194577b3 was done with the help of GPT-5.2-Codex.

Change in [SelfMod.cpp](/CvGameCoreDLL/SelfMod.cpp) and [Civ4Theme_Common.thm](/Resource/Civ4Theme_Common.thm). See [KI#1082](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082), [KI#1082.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.2) and the [EXE Patches Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#patches-in-advciv-sas).

#### Simple Game map options start on the first screen again (EXE memory patch of our own)

The Simple Game shows a map's options one screen per option, and BtS's EXE remembered the screen reached in the previous Simple Game, a bug already in the vanilla Civilization IV and Warlords EXEs.

After a game started from a late option screen of a map with many options, such as BTG_Cross's 12th, a Simple Game on a map with fewer, such as Highlands, opened past its last option: an empty screen and a Python error, which pressing Esc or Go Back repeatedly stepped back from, one screen at a time. Custom Game, which shows every option on one screen, was fine.

Neither Python nor the DLL is told which option screen shows, so AdvCiv-SAS fixes it the way the setup screens are enlarged above: an EXE memory patch, its own this time, which sets the option screen back to the first one each time the Simple Game enters a map's options. Going back from the following step still returns to the last option screen, as before.

- It checks the EXE's bytes first and applies to both the GOG and the Steam EXE, tested on each; an unknown EXE keeps BtS's behaviour.
- `SAS_EXE_P_SIMPLE_GAME_OPT_PAGE_ON` in [GlobalDefines_advciv_sas.xml](/Assets/XML/GlobalDefines_advciv_sas.xml) switches it off, as `SAS_EXE_P_ON` does for every EXE patch; the old notice and its Esc workaround then apply again.

Found and fixed with the help of Claude Code Opus 5.5, with design and code reviews by Codex (GPT-6.2-Sol), thanks.

Change in [SelfMod.cpp](/CvGameCoreDLL/SelfMod.cpp). See [KI#106](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-106), the [EXE Patches Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#simple-game-option-page-ki106) and [The game's executable](/LICENSE.md#the-games-executable).

#### Tighter rows, and the header back

The tighter rows, based on C2C's, still fit more on the enlarged screen. An earlier version also hid the header (such as "SELECT A MAP") to gain room; that is no longer needed, so the header is back. See [KI#1082](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082).

Edited the .thm as well. Was done with the help of GPT-5.2-Codex, based on C2C's implementation of tighter radio buttons. I also added some beautification to remove the header and more of the margins as well.

Very cool clarification idea by chatgpt 5.2 (web) as part of adding new game speeds, which i then fine tuned or adjusted a bit and expanded on such as in: `"Normal (500 / 100%)"` bullet; `Epic (750 / 150%)` bullet; `GAME SPEED (50 000 BC - 2105 AD)` when necessary, and reworded other fields or blurbs as well. Thanks a lot!

Change in [Civ4Theme_Button.thm](/Resource/Civ4Theme_Button.thm) and [Civ4Theme_Common.thm](/Resource/Civ4Theme_Common.thm). Commit: [commit/d194577b3bf54364637817d767ccf607b5480325](https://github.com/wonderingabout/AdvCiv-SAS/commit/d194577b3bf54364637817d767ccf607b5480325)

Note: Also features the `SAS24`, `SAS32`, `SAS40`, and `SAS48` bigger than Huge, as well as the `Arena` new World sizes (that are based on the XXL World's world sizes). See [New AdvCiv-SAS World Sizes (SAS24, SAS32, SAS40, SAS48; Arena)](/README.md#new-advciv-sas-world-sizes-sas24-sas32-sas40-sas48-arena).

Note 2: notably also features the new maps we added in AdvCiv-SAS such as the [BTG_Cross.py](/PrivateMaps/BTG_Cross.py), new .dds for maps, etc. See [Readme.md: Mapscripts](/README.md#mapscripts).

The earlier version, before the screen was enlarged:

<img src="/_1_AdvCiv-SAS/Images/main_menu/1.310_main_menu_simple_game%20(1).JPG" alt="1.310_main_menu_simple_game (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.310_main_menu_simple_game%20(2).JPG" alt="1.310_main_menu_simple_game (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.310_main_menu_simple_game%20(3).JPG" alt="1.310_main_menu_simple_game (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.310_main_menu_simple_game%20(4).JPG" alt="1.310_main_menu_simple_game (4).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.310_main_menu_simple_game%20(5)_your_details.JPG" alt="1.310_main_menu_simple_game (5)_your_details.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.310_main_menu_simple_game%20(6).JPG" alt="1.310_main_menu_simple_game (6).JPG" width="250"></img>

## UI (Ingame)

### Main Advisors reworks

Also reworked, expanded and beautified most Advisors' UI so they scale to game resolution dynamically instead of hardcoded advisor screen dimensions. The code was also refactored to improve dynamic scaling, ensuring most UI elements automatically realign if dimensions are changed.

Also, advisors are now excentered so overall more information is displayed, thus reducing the need for scrolling, while still preserving key relevant information for display (scoreboard, map, commerce sliders and values, etc.).

Note: some right space for scoreboard and top space for the top bars of the main interface was made (since commerce sliders are now as of now on the right side, they don't need left space anymore).

See for related and similar changes [UI (In-game)](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#ui-in-game).

#### New Advisors (e.g., Overview tabs (Domestic Advisor); Summary Tab, Battles Tab, Composition Tab (Military Advisor); new World Advisor; Score Tab and Timeline Tab (Info Screen))

##### Overview tabs (Domestic Advisor)

The domestic advisor now follows the usual advisor with tabs and debug mode layout as other advisor do, and has been enhanced so it now has 4 overview tabs (plus the finance tab that is part of the domestic advisor too now).

<img src="/_1_AdvCiv-SAS/Images/advisors/1.511_domestic_advisor%20(1).JPG" alt="1.511_domestic_advisor (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.511_domestic_advisor%20(2).JPG" alt="1.511_domestic_advisor (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.511_domestic_advisor%20(3).JPG" alt="1.511_domestic_advisor (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.511_domestic_advisor%20(4)_corporations.JPG" alt="1.511_domestic_advisor (4)_corporations.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.511_domestic_advisor%20(5).JPG" alt="1.511_domestic_advisor (5).JPG" width="250"></img>

##### Summary tab (Military Advisor)

Added a new Summary tab in the Military Advisor, showing a synthetic view of our Military's **Support** (detailed Cost and Supply, and Unit Cap numerical breakdown (e.g., `P x R x M    (1 x 100 x 82) / 10000 = 0 gold icon char`), etc.), **Army** (detailed numerical overview for military/civilian units, Domain repartition (Land/Sea/Air), Strongest, Costliest, etc.), and **Deployment** (Allied/Neutral/Enemy Cities/Territory/Roaming information with Avg Defense and Best defense of our cities, data-driven fortification-building coverage (up to two XML-effect-selected rows, e.g. `1 / 2`)).

It also notably shows wounded information (Max/Avg/Min and Full/High/Medium/Low Health (e.g, `15 (100%)`)), and Battles reusing the [SASBattleHistory.py](/Assets/Python/SASBattleHistory.py) added with the new Battles Tab (Won/Retreated/Lost (e.g., `35 (33%)`)), Good-Luck Wins and Bad-Luck Losses counts (`e.g., 11 (31%)`), Best/Worst (e.g., `6.3 vs 10.0 1300 AD (39%)`)).

Also added a **legend link**. Implementation details in the Main Changes guide.

<img src="/_1_AdvCiv-SAS/Images/advisors/1.515_military_advisor%20(1).JPG" alt="1.515_military_advisor (1).JPG" width="250"></img>

##### Battles tab (Military Advisor)

Added a new Battles tab in the Military Advisor, showing as a sortable table the detailed **record of each battle** (see [SASBattleHistory.py](/Assets/Python/SASBattleHistory.py)) for the selected player in debug dropdown (or the active player or its vassals outside debug mode). Icons are hoverable to sevopedia (or have a camera effect).

Text color is added for Result (Won: green; Lost: red; Retreat: yellow), effective Strength (white: 100%, green: > 66%, yellow: > 33%; red <= 33%), and captured units (we gained a unit amount: green; we lost a unit amount: red).

Some columns are optional to adjust to preference or as the tab is quite loaded especially at low resolutions.

Also added a **legend link** and **LOG Button**. One complete captured row from the larger export is `2026-10-26T04:38:18.857Z 10 | 18000 BC | Lost | 57 |  | 3 | 3.99 |  | 3.99 | 0 | 0 | Ancient Maceman | Wolf | 0 | 0 | 3 | 3.00 | 0.24 | 3.00 | 48 | 0 |  |  | TERRAIN_PLAINS |  | 56 | 28`; see the [captured Battles export](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#military-advisor-battles). Implementation details are in the Main Changes Guide.

<img src="/_1_AdvCiv-SAS/Images/advisors/1.515_military_advisor%20(3).JPG" alt="1.515_military_advisor (3).JPG" width="250"></img>

##### Compostion tab (Military Advisor)

Also added a new Composition Tab, showing Current Units (non-civilians, including Animals (including Barbarian in debug mode)), Current Unit, Promotion, and Unit Combat counts.

<img src="/_1_AdvCiv-SAS/Images/advisors/1.515_military_advisor%20(4).JPG" alt="1.515_military_advisor (4).JPG" width="250"></img>

##### World Advisor

The World Advisor brings geography, environmental information and recorded setup/editor changes into one screen.

###### Geography (BFC 1, BFC 2, Territory) and Environment

- **BFC 1** shows per-city plot types, terrain and features in the city radius.
- **BFC 2** shows per-city resources and improvements.
- **Territory** condenses geography across the player's territory, including plots outside city radii.
- **Environment**, moved here for its thematic fit, shows pollution and global-warming information.

See the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md) for details.

<img src="/_1_AdvCiv-SAS/Images/advisors/1.517_world_advisor%20(1)_blue_com_sliders.JPG" alt="1.517_world_advisor (1)_blue_com_sliders.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.517_world_advisor%20(2)_blue_com_sliders.JPG" alt="1.517_world_advisor (2)_blue_com_sliders.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.517_world_advisor%20(3)_blue_com_sliders.JPG" alt="1.517_world_advisor (3)_blue_com_sliders.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.517_world_advisor%20(4)_blue_com_sliders.JPG" alt="1.517_world_advisor (4)_blue_com_sliders.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.517_world_advisor%20(5)_bottom_AS.JPG" alt="1.517_world_advisor (5)_bottom_AS.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.517_world_advisor%20(5)_top_WB.JPG" alt="1.517_world_advisor (5)_top_WB.JPG" width="250"></img>

###### Changes tab

**Changes history** records Advanced Start actions and WorldBuilder edits; the World Advisor's **Changes tab** presents them in one table. Its Source column distinguishes the two and entries appear newest first.

The save keeps every applied action in order; the table can show every permitted event or compact a contiguous run of repeated WorldBuilder scalar setters while **LOG** retains the permitted raw events.

Changes history is saved with the game independently of SASGameRecord logging; loading a save from before those actions restores the earlier history, rather than importing later edits from a log.

Inspired by SAS's existing Battles tab, it keeps an ordered action record across save reloads and follows its table plot-jump approach. The persistence implementation differs: [SASBattleHistory.py](/Assets/Python/SASBattleHistory.py) uses `BugData`, while these WorldBuilder and Advanced Start records are saved directly by `CvGame`.

- Inspect edits such as added/removed units, promotions and experience, city buildings, terrain/resources and ownership changes; rows identify the editor and affected objects where recorded. Diplomacy edits include extra attitude weights, war/peace and vassal relationships.
- Advanced Start entries also retain purchases/refunds and point/gold transitions, with separate sortable Before/After, points, gold and Cost columns. The shared data is named `SASWorldChangesHistory` in C++, while **Changes** is the tab's name.
- Keep the table readable by combining repeated WorldBuilder value edits and omitting supported changes that were undone. Optional detail settings show the individual steps; saved history, SGR and **LOG** retain the applied actions.
- Action icons reuse WorldBuilder tools, with read-only hovers explaining the recorded action. XML targets such as units, buildings and resources show their icons, native help and a Sevopedia link where available; these describe the current XML definitions.
- Player IDs have civilization and leader buttons describing their current identities; city targets use the existing city icon. Separate optional (default ON as useful but as of now optional as space is tight) numeric X/Y columns sit beside the jump button on the right; location hovers show coordinates and a camera hint, also shared by Battles plot buttons and known Wonders city links.
- Sort the table, jump to an available plot, or use **LOG** to export the permitted rows to `PythonDbg.log`. A **Legend** link explains the columns and visibility rules; ordinary play filters hidden details, while debug mode shows the complete history.

Complete captured rows from the larger LOG export include `2026-10-25T19:33:28.633Z 0 | 0 | -50000 | ADVANCED_START | P0 | Add City | City #8192 | 33,45 | - | - | 400 | 250 | 0 | 0 | 150 | 0` (Advanced Start) and `2026-10-25T19:33:28.635Z 51 | 0 | -50000 | WORLD_BUILDER | P0 | Set Level | Level #8192 | 29,42 | 1 | 2 | - | - | - | - | - | 0` (WorldBuilder); see the [captured Changes export](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#world-advisor-changes) for full columns and raw steps.

The advisor is implemented in [CvWorldAdvisorScreen.py](/Assets/Python/Screens/CvWorldAdvisorScreen.py), backed by save-owned records in [CvGame.cpp](/CvGameCoreDLL/CvGame.cpp). See the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md) for coverage and the [SGR revision history](/_1_AdvCiv-SAS/Docs/revisions/SASGameRecord.md) for recorder changes.

##### Timeline Tab (in the Info Screen Advisor)

We added in AdvCiv-SAS a new Timeline Tab in the Info Screen:

- shows a spoiler-free (religion founded by an unknown city, city founded but unexplored, etc.) if not known (not in debug, not yet revealed, etc.) account (based on the replay screen's data (except you don't need to retire to see it now), notably keeping its colored text for each player, but filtered) of the key moments that happened each turn.
- unlike the Event Log (which was cumbersome to open and maximize as well btw), information is preserved on save reload.
- has an optional "LOG" button you can click on ingame to optionally export to `PythonDbg.log` text file the output
- keeps each Greatest Civilizations ranking, which otherwise was gone once its screen closed: a title row such as "The Greatest Civilizations, Wealthiest, by Herodotus", then one row per rank such as "1) Cyrus of Persia, player 4, team 4" or "3) An Unknown Civilization", seen only by the team that saw the screen, and kept even when that screen is turned off; whether the tab lists them is tunable, see the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md).
- names the city that completed a project and the team's copy, such as "Bismarck (Cologne*) completes the SS Casing (2/5)!", where Civ4 wrote two identical "completes the SS Casing!" lines; see [Project completions](/README.md#project-completions-eg-wonders-tab-and-timeline-in-the-info-screen-advisor) for the `*` and what a player sees.
- added optional caching (default as of now enabled, recommended) so it is more efficient and less computationally costly. Performance cost of this new tab measured to be none (2.33 seconds for 110 late game turns vs 2.35 seconds: within margin of error)
- Done with the help of GPT-5.2-Codex, Claude code Sonnet 4.5, and Claude code Opus 4.5, thanks a lot!

Note: a hybrid DLL compute + Python caching version was tried in the [history-tab-dll-implementation branch](https://github.com/wonderingabout/AdvCiv-SAS/tree/history-tab-dll-implementation) but load times of the Timeline Tab were not much faster at a glance if at all so preferred the Python version for simplicity.

A full DLL caching + compute was tried but load times were noticeably slower than the full Python version, so dropped as well.

Both were visual impressions, not measured. The [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Performance.md#the-same-question-for-the-timeline-tab-january-2026) compares them with the measured Python-or-DLL test of the agent pilot and the later finding that the tab's time went into the EXE building its table.

<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(3).JPG" alt="1.518_info_screen (3).JPG" width="250"></img>

One complete captured row from the larger LOG export is `2026-10-26T04:38:33.780Z - 50000 BC: AI Auto Play started`; see the [captured Timeline export](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#info-screen-timeline) for more examples.

<img src="/_1_AdvCiv-SAS/Images/advisors/1.5180_info_screen_timeline_dbg_log.PNG" alt="1.5180_info_screen_timeline_dbg_log.PNG" width="250"></img>

##### Project completions (e.g., Wonders tab and Timeline in the Info Screen Advisor)

Civ4 kept only each team's count of a project, so the Info Screen's Wonders tab listed the Manhattan Project or each SS Casing with no year and no city, and the Timeline's two SS Casings of one year read as two identical lines, "Ramesses II completes the SS Casing!", like a doubled message.

AdvCiv-SAS now **saves each project completion** with the game: the project, the team and player, the year and turn, the copy it made, and the city that completed it, with its name and plot as they were then.

- The Top 5 Cities / Wonders tab's **Projects** list gives each copy its year, the city that completed it and the team's copy out of the configured per-team limit, such as the row `SS Casing (2/5) | 1990 AD | Egypt | Byblos*`, Egypt's second SS Casing of the five one team may build.
  - A project a team can hold once, such as the Apollo Program, shows no number.
  - The limit is read from the game's data, so a modmod's rule shows as it is. A world-wide limit can restrict it further, and it is not what a spaceship launch needs, which the Victory screen lists.
  - A project with several copies but no per-team limit shows the copy number alone, such as `(2)`. It reads as SAS's other x / y counts do.
- The project's **replay message**, which the Timeline and the Replay screen show, reads "Bismarck (Cologne*) completes the SS Casing (2/5)!".
- **Why the city has a `*`:** under Civ4's current rules a project belongs to the **team**, not to a city.
  - It does not sit in the city that completed it, and taking or razing that city does not take the project, unlike a wonder, which goes with its city.
  - So the city is named "Cologne*", never "completes the SS Casing in Cologne": "in" would suggest the city holds the project and that conquering it would take it. The `*` marks the difference, and the legends explain it.
  - The city is still worth showing: where and when a project was completed is history the game had lost.
- **What a player sees:** the announcement to every civilization names the team only, so the city is named once you have met its team and seen the city.
  - A city since captured or razed keeps its name at completion once you have seen its tile, so a name you may well have known is not hidden; the accepted cost is that a tile explored only before the city was founded counts as seen.
  - A copy lost later, such as spaceship parts when a capital falls, keeps its line on the Timeline but leaves the Projects list, which shows the copies each team holds now.
  - A copy given without a completion, such as by WorldBuilder or a team merge, shows no city or year in the Projects list; one announced without a city, such as a copy given through Python, has a message without one.
  - The Replay screen after the game shows every city.
- The record is **saved with the game**, whether or not SASGameRecord logging is on, as the Battles and Changes tabs' histories are; saves from before it no longer load.
- Each tab's **Legend** link opens its own legend, which links the shared Info Screen Projects Legend.
- Each copy also gives its **turn**, in BUG's table's Turn column and as "T376 (2016 AD)" in the plain list, as the tab's wonders and the Top 5 Cities' "Founded in T43 (3875 BC)" do.

The record lives in [CvGame.cpp](/CvGameCoreDLL/CvGame.cpp) (`addSASProjectCompletion`), the message in [CvTeam.cpp](/CvGameCoreDLL/CvTeam.cpp) (`changeProjectCount`), and the tab and the Timeline in [CvInfoScreen.py](/Assets/Python/Screens/CvInfoScreen.py); see [KI#1017.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1017.3) for the design and its reviews.

<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(5)_multi_projects_date_city.JPG" alt="1.518_info_screen (5)_multi_projects_date_city.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(3)_multi_projects_date_city.JPG" alt="1.518_info_screen (3)_multi_projects_date_city.JPG" width="250"></img>

##### Score Tab (in the Info Screen Advisor)

A new advisor we added in the info screen is the score Tab, showing a sortable (default ordered by highest score) table with all relevant scoreboard fields, plus new fields like Player color, Player ID (to distinguish identical Name/Civ/Leader/Player Color), Traits (T1 and T2) as icon chars, total Power (of a player, distinct from power ratios), total Power per City, Land%, V/M, the Era (its number, from 0 for Ancient), Tech (total techs).

Note: unlike military ratios, PowT and PoT/C are shown even for the human player, since these vary every turn

The sortable Era column saves opening each rival's diplomacy screen to compare eras; see [UI (In-game)](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#ui-in-game) for details and what an era changes in SAS.

Added a clickable "Legend" text that redirects to Sevopedia Concepts' "Score Tab Columns" page that shows the legend.

Added with the very nice help of GPT-5.3-Codex thanks.

<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(2)_solid_bg_blue_com_sliders.JPG" alt="1.518_info_screen (2)_solid_bg_blue_com_sliders.JPG" width="250"></img>

#### Advisors adjustments

We notably also renamed the Foreign Advisor's Active tab to the "Treaties" tab, removing the redundant bonuses information and beautifying it with icons, and its Info tab to the "Details" tab (see below), and more generally reorganized tabs.

For example moving the espionage screen to now being a tab of the foreign advisor (plus beautified and upscaled to screen resolution the espionage tab), or merging into the Policy Advisor the old Civics Tab, Corporations Tab, and Religions Tab, that were either scattered or isolated.

Another example is the Victory screen's Other Players panel: its Settings tab listed the players' leaders, civilizations and traits, which was a weak fit in many ways, so they moved to the Foreign Advisor's **Details** tab:

- They are not a victory condition, so they had little to do on the Victory screen.
- Nor are they a game setting, unlike the rest of the Settings tab: they are each player's own characteristics, which the Foreign Advisor gathers.
- The panel scrolled, even on a Huge map and once expanded, and all the more with SAS48's 48 players, so seeing every player was tedious, and its count of unknown players sat at the very bottom.
- Each row was a list line, which carries one hover and one link: the leader line had the leader's, so its civilization had none, and a trait line naming both traits had none either; one trait per line would only have lengthened the scroll.
  - These limits were BtS's own panel's, plain text with no hover at all; AdvCiv's advc.190c added the players the setup reveals and the count of unknown ones, and SAS the icons and the leader hover.
- It showed only leaders, civilizations and traits, while the rest worth knowing about a player, such as its attitude, state religion and civics, was in the Foreign Advisor, so the two had to be read on different screens.
- Its count of unknown players repeated the Victories tab's.
- The Details tab had room on its right, so a new tab was not worth it for this mostly static information; our own leader and traits moved too, as our row heads the tab.
- The Settings tab's two remaining panels share the freed width, more room for their sometimes long rows, such as the version and commit lines.

The tab was renamed from Info to **Details**, to echo **Glance** beside it: one full row per player, where Glance gives one cell per pair. It echoes the EXE's **Your Details** screen too, which sets our leader's and civilization's names for a new game: the tab shows every player's. "Info" fit poorly, as nearly all the tab shows varies during the game, and it collided with the Info screen's name.

What the Details tab shows now, column by column, is in the Main Changes Guide's [UI (In-game)](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#ui-in-game) section, under the Foreign Advisor.

<!-- custom: ci_image_repeat: 1.511_domestic_advisor (1).JPG, shown again to open this gallery of every advisor, while its section shows all its tabs (Claude code Opus 5.5) -->
<img src="/_1_AdvCiv-SAS/Images/advisors/1.511_domestic_advisor%20(1).JPG" alt="1.511_domestic_advisor (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.512_policy_advisor%20(1).JPG" alt="1.512_policy_advisor (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.512_policy_advisor%20(2).JPG" alt="1.512_policy_advisor (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.512_policy_advisor%20(3).JPG" alt="1.512_policy_advisor (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.513_foreign_advisor%20(1)_active_player.JPG" alt="1.513_foreign_advisor (1)_active_player.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.513_foreign_advisor%20(1)_selected_rival_attitudes.JPG" alt="1.513_foreign_advisor (1)_selected_rival_attitudes.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.513_foreign_advisor%20(2).JPG" alt="1.513_foreign_advisor (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.513_foreign_advisor%20(3)_details.JPG" alt="1.513_foreign_advisor (3)_details.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.514_foreign_advisor%20(1).JPG" alt="1.514_foreign_advisor (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.514_foreign_advisor%20(2)_hover.JPG" alt="1.514_foreign_advisor (2)_hover.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.514_foreign_advisor%20(3).JPG" alt="1.514_foreign_advisor (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.514_foreign_advisor%20(4).JPG" alt="1.514_foreign_advisor (4).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.513_foreign_advisor%20(4).JPG" alt="1.513_foreign_advisor (4).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.515_military_advisor%20(2)_individual.JPG" alt="1.515_military_advisor (2)_individual.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.515_military_advisor%20(2)_selected_dots.JPG" alt="1.515_military_advisor (2)_selected_dots.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(1).JPG" alt="1.518_info_screen (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(4).JPG" alt="1.518_info_screen (4).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(5)_world_wonders.JPG" alt="1.518_info_screen (5)_world_wonders.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(5)_national_wonders.JPG" alt="1.518_info_screen (5)_national_wonders.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(5)_projects.JPG" alt="1.518_info_screen (5)_projects.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(6).JPG" alt="1.518_info_screen (6).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.519_victory_screen%20(1)_built_by_space_parts.JPG" alt="1.519_victory_screen (1)_built_by_space_parts.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.519_victory_screen%20(1)_early_no_built_by.JPG" alt="1.519_victory_screen (1)_early_no_built_by.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.519_victory_screen%20(2).JPG" alt="1.519_victory_screen (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.519_victory_screen%20(3)_active.JPG" alt="1.519_victory_screen (3)_active.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.519_victory_screen%20(4)_active.JPG" alt="1.519_victory_screen (4)_active.JPG" width="250"></img>

### "Willing to become a vassal" and vassal icons in foreign advisor's glance tab

We added with the help of gemini 3 pro and claude sonnet 4.5 and my help too thanks, icons in the foreign advisor's glance tab, that show if a rival is willing to become our rival (as of now star icon) and if they are our vassal (as of now strength icon), which is very useful to avoid tediously checking these everytime in diplomacy or risking to have missed them in messages or such. Also added a tooltip (on hover).

See [KI#84](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-84).

Note: towards a capitulated vassal, an AI's attitude follows its master's standing, so a leader's hover can read "Friendly (+/- 0) towards PC" where +0 alone would be Cautious; its attitude hover, shown for example over a leader in the scoreboard, an attitude on the Relations tab, a Glance cell or the smiley in the diplomacy screen's header, then says so in a bullet, such as "PC is Augustus's capitulated vassal, so the attitude word follows its standing towards Augustus". See [KI#140.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-140.3).

<img src="/_1_AdvCiv-SAS/Images/advisors/1.5131_foreign_advisor_glance_willing_vassal.jpg" alt="1.5131_foreign_advisor_glance_willing_vassal.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.5132_willing_vassal_trade.jpg" alt="1.5132_willing_vassal_trade.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.5133_foreign_advisor_glance_vassal_show.jpg" alt="1.5133_foreign_advisor_glance_vassal_show.jpg" width="250"></img>

### Hovers and Sevopedia links across advisors

Leaders, buildings, religions, traits, techs and projects shown in advisors hover with their help and open their Sevopedia page on click, as most Sevopedia icons already did: for example the Victory screen's leaders, resolutions and spaceship parts, the Info screen's Score tab traits, the city screen's building list and the scoreboard's state religion. Unmet leaders stay unlinked, so nothing is revealed.

Table headers take no link of their own, so the World Advisor's BFC tables and the Domestic Advisor's specialist columns draw their header icons as linked buttons; the Military Advisor's Map tab opens a unit's page on Ctrl+click and a leader's on right click, and the Info screen's Graph legend a leader's on Ctrl+click, as its plain click toggles the leader's line.

Small icons are not always obvious, so the links help as much as the hovers: the Policy Advisor's civics, religions and corporations, with each corporation's bonuses and founding Great Person, now hover too, and the World Advisor's Peak, Hill and River headers open their pages.

The Foreign Advisor's Details tab hovers and links each leader's civilization, traits and state religion; the religion had shown the leader's relations and opened nothing.

Some links jump between screens: a scoreboard power ratio opens the Info screen's Score tab, its attitude cells the Foreign Advisor's Glance tab and back, and the Great General bar the Military Advisor, on its Battles tab by default.

Toggle buttons also state their setting in their hover, such as `Toggle Grid <Ctrl+T> (ON)`, `Globe View (OFF)`, `Toggle lock scoreboard hover (Locked)` or `Cycle scoreboard background style (1/6: PANEL_STYLE_HUD_HELP)`, so the map or a click is not needed to tell.

See the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#ui-in-game) for each screen.

### Inverted BUG options

We find some of the BUG advisor features valuable and not obvious to many players. So we have inverted the options, rather than simply force enabling or disabling them.

This means the default is now ON, and ticking the option toggles it to OFF. Applied as of now only to the Tech Advisor and Religion Advisor which we find most valuable. Updated the texts to match this new behaviour and sometimes clarify it (e.g. vague "GP Research" -> clearer "Hide bulbing indicators").

<img src="/_1_AdvCiv-SAS/Images/advisors/1.5200_inverted_bug_advisors.JPG" alt="1.5200_inverted_bug_advisors.JPG" width="250"></img>

Note 2: the tech bulbing indicators show from turn 0, in one row centred in the Technology Advisor's bottom bar, 32 px icons by default (`SAS_TECH_UI_PREF_ICON_SIZE` in [SASSessionTunables.py](/Assets/Python/SASSessionTunables.py)): the bulb, then each Great Person with the next tech that would make it and, when the research queue changes it, the one after; they were hidden at turn 0 and in a game started at a later turn ([KI#85](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-85), [KI#85.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-85.2)).

### Borderless window: a fullscreen look in a window, and how it compares

A borderless window fills its monitor without a frame, at any resolution, like fullscreen, while the Start key and other programs keep working as usual. SAS can switch a running game to it, by a setting or by tools. See [KI#7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-7) and [KI#7.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-7.3).

- How to switch to it, with Civ4's Full Screen option off:
  - Players: set `SAS_BORDERLESS_WINDOW_ON` to 1 in [SASLiveDefineOverrides.txt](/SASLiveDefineOverrides/SASLiveDefineOverrides.txt), also while playing; it stays borderless across resolution changes, and 0 gives back the frame and the window's place.
  - Agents and tools: [`desktop_windows.py borderless --pid <pid>`](/LLM_Helpers/README.md#desktop_windowspy) for any running Civ4, `--off` to undo; SASPilot's `resolution` command and `SASPilotClient.py start --resolution` go borderless by themselves when the size equals the monitor's (see the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md)).

Compared with the other two ways to show a windowed game, at its own size with its frame or maximized with its frame, borderless is never worse than maximized, and fully sharp when the game's resolution is the monitor's or an exact fraction of it.

- Game at the monitor's resolution, here 3840 x 2160 on a 3840 x 2160 monitor:
  - Own size: sharp, but with its frame the window is 3846 x 2200, so about 100 pixels of the game run below the taskbar's edge, and Civ4's Print Screen then saves nothing (KI#7).
  - Maximized: the picture is squeezed into 3840 x 2066 under the title bar (x1 wide, x0.96 high), so small text loses pixel rows.
  - Borderless: the picture at the monitor's 3840 x 2160 (x1), as sharp as its own size, and Print Screen works.
  - The images show the Sevopedia's city list, India's history and the scoreboard in each mode.

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.989_window_modes_4k_game_4k_screen (1).PNG" alt="1.989_window_modes_4k_game_4k_screen (1).PNG" width="250"> <img src="/_1_AdvCiv-SAS/Images/ui_other/1.989_window_modes_4k_game_4k_screen (2).PNG" alt="1.989_window_modes_4k_game_4k_screen (2).PNG" width="250"> <img src="/_1_AdvCiv-SAS/Images/ui_other/1.989_window_modes_4k_game_4k_screen (3).PNG" alt="1.989_window_modes_4k_game_4k_screen (3).PNG" width="250">

- Game smaller than the monitor, here 1920 x 1080 and 2560 x 1440 on 3840 x 2160, where maximized and borderless stretch the picture:
  - 1920 x 1080, borderless at 3840 x 2160 (x2): sharp, each game pixel an exact 2 x 2 block, and the text easier to read from afar; maximized at 3840 x 2066 (x2 wide, x1.91 high) drops pixel rows.
  - 2560 x 1440, borderless (x1.5): a little soft, as a game pixel cannot fill 1.5 screen pixels, so neighbouring pixels are blended; maximized (x1.5 wide, x1.43 high) is softer and squeezed too. For sharp text at that size, keep the window at its own size or play at 1920 x 1080 or 3840 x 2160.
  - The images show the city list at 1920 x 1080, then at 2560 x 1440: the game's own picture with each pixel repeated, as a perfect stretch would show it, then maximized, then borderless.

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.989_window_modes_1080p_game_4k_screen.PNG" alt="1.989_window_modes_1080p_game_4k_screen.PNG" width="250"> <img src="/_1_AdvCiv-SAS/Images/ui_other/1.989_window_modes_1440p_game_4k_screen.PNG" alt="1.989_window_modes_1440p_game_4k_screen.PNG" width="250">

### Diplomacy Screen

BtS's diplomacy screen is a fixed 1024 x 768 at any resolution, so at 1920 x 1080 both trade lists scrolled beside an empty map. It started from Realism Invictus's EXE patch, which zooms the whole screen, and went well beyond it:

- It adjusts itself to each resolution, also one changed while playing, from the next time it opens, and uses the most space beside the scoreboard, so both trade lists fit at 1920 x 1080 without scrolling. Its size, place and proportions are `SAS_EXE_P_DYNAM_DIPLO_*` settings that can be changed while playing.
- Its header shows the leader's, civilization's and traits' buttons, which can be hovered, the leader's era, and the attitude's smiley with its exact value, such as "Cautious (-2)".
- Its trading rows have icons (e.g., Gold, Gold Per Turn, World Map, Open Borders, Vassal, Defensive Pact, etc; also leader icons ((make peace / declare war / embargo))).
- Its panels are nearly solid, so the map no longer shows through the lists, and their background follows the leader's era, as below.

See the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#ui-in-game) for the details and [KI#1082.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.3) for how it was made.

#### Era backgrounds of the diplomacy screen

The diplomacy screen's background follows the leader's era, seven in all, whoever the leader is, as each leader's own era art does ([EraArtDefineTags](/README.md#eraartdefinetags-and-eraartdefinetag-for-leaderhead-era-art)). The palette below shows every choice by its number, and see the change in [KI#1082.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.3).

- By default it is a plain color, preferred as less distracting than a picture and easiest to read the text on: each era has its own, such as ochre for Ancient, teal for Classical and stone gray for Medieval, chosen among 32 by `SAS_EXE_P_DYNAM_DIPLO_COLOR_ANCIENT` to `SAS_EXE_P_DYNAM_DIPLO_COLOR_FUTURE`, also while playing.
- `SAS_EXE_P_DYNAM_DIPLO_BG` at 2 shows a picture instead, about a dozen per era in [Assets/Art/AdvCiv_SAS/Diplomacy/Eras](/Assets/Art/AdvCiv_SAS/Diplomacy/Eras), such as cave paintings, a trireme or a steam engine, chosen by `SAS_EXE_P_DYNAM_DIPLO_PIC_ANCIENT` to `SAS_EXE_P_DYNAM_DIPLO_PIC_FUTURE`; at 0 it brings BtS's transparent panels back.
- To try one, change its number in [SASLiveDefineOverrides.txt](/SASLiveDefineOverrides/SASLiveDefineOverrides.txt), also while playing, and open the diplomacy screen again about 10 seconds later.
- The background follows each leader's era in single player; multiplayer's diplomacy screen keeps the last one used, and was not tested in game.
- The colors and pictures were drawn for AdvCiv-SAS; see [Art drawn for AdvCiv-SAS](/_1_AdvCiv-SAS/Docs/README_References.md#art-drawn-for-advciv-sas). You can add your own with [`make_era_backgrounds.py`](/LLM_Helpers/README.md#make_era_backgroundspy).
- SASPilot, on the SASPilot branch, can show them all in one running game, by changing a leader's era and these settings live, without a restart.

Below, each era's default color and default picture, from Ancient to Future, then the palette of every choice.

Each era's default color, the whole screen at 1920 x 1080 with its trade tables, in one game from turn 41 to 291, as items such as vassal states, technologies, peace and war become tradeable:

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.970_diplomacy_screen_ancient_color.jpg" alt="1.970_diplomacy_screen_ancient_color.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.971_diplomacy_screen_classical_color.jpg" alt="1.971_diplomacy_screen_classical_color.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.972_diplomacy_screen_medieval_color.jpg" alt="1.972_diplomacy_screen_medieval_color.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.973_diplomacy_screen_renaissance_color.jpg" alt="1.973_diplomacy_screen_renaissance_color.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.974_diplomacy_screen_industrial_color.jpg" alt="1.974_diplomacy_screen_industrial_color.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.975_diplomacy_screen_modern_color.jpg" alt="1.975_diplomacy_screen_modern_color.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.976_diplomacy_screen_future_color.jpg" alt="1.976_diplomacy_screen_future_color.jpg" width="250"></img>

Each era's default picture instead (`SAS_EXE_P_DYNAM_DIPLO_BG` at 2), the same leaders and turns:

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.970_diplomacy_screen_ancient_picture.jpg" alt="1.970_diplomacy_screen_ancient_picture.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.971_diplomacy_screen_classical_picture.jpg" alt="1.971_diplomacy_screen_classical_picture.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.972_diplomacy_screen_medieval_picture.jpg" alt="1.972_diplomacy_screen_medieval_picture.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.973_diplomacy_screen_renaissance_picture.jpg" alt="1.973_diplomacy_screen_renaissance_picture.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.974_diplomacy_screen_industrial_picture.jpg" alt="1.974_diplomacy_screen_industrial_picture.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.975_diplomacy_screen_modern_picture.jpg" alt="1.975_diplomacy_screen_modern_picture.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.976_diplomacy_screen_future_picture.jpg" alt="1.976_diplomacy_screen_future_picture.jpg" width="250"></img>

The palette shows every color and picture, with sample rows in the trade tables' colors:

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.977_diplomacy_backgrounds_palette.PNG" alt="1.977_diplomacy_backgrounds_palette.PNG" width="250"></img>

### Miscellaneous screens

Some miscellaneous screens have been beautified, expanded and maximized to support text upscaling, avoid scrolling, and other enhancements:

- [CvDawnOfMan.py](/Assets/Python/Screens/CvDawnOfMan.py) ("The sun rises on the Year" greeting new game screen)
- [CvTechSplashScreen.py](/Assets/Python/Screens/CvTechSplashScreen.py) (when a new tech is discovered)
- [CvReplayScreen.py](/Assets/Python/Screens/CvReplayScreen.py)
- [CvDanQuayle.py](/Assets/Python/Screens/CvDanQuayle.py) ("you have displayed the leadership abilities" post-game screen), [CvHallOfFameScreen.py](/Assets/Python/Screens/CvHallOfFameScreen.py)
- [CvSpaceShipScreen.py](/Assets/Python/Screens/CvSpaceShipScreen.py) (its parts panel grows with the window, and each part's name shows its button and opens its Sevopedia page).

Some of these screens, such as the Dawn of Man screen and the tech splash, only inform at a moment of the game and need no decision, so they can now also each be turned off, for hands-free development and testing or for players who would rather skip them; see **Skip the other screens that only inform** under [System - Misc](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#system---misc) in the Main Changes Guide.

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.980_dawn_of_man_screen.JPG" alt="1.980_dawn_of_man_screen.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.981_tech_splash_screen.JPG" alt="1.981_tech_splash_screen.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.982_replay_screen.JPG" alt="1.982_replay_screen.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.983_dan_qayle_screen.JPG" alt="1.983_dan_qayle_screen.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.984_hall_of_fame_screen.JPG" alt="1.984_hall_of_fame_screen.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.985_spaceship_screen.JPG" alt="1.985_spaceship_screen.JPG" width="250"></img>

### Debug Mode screens

The screens Debug Mode opens (`chipotle` cheat code, then `Ctrl + Z`), which base AdvCiv had left at vanilla's sizes or broken:

- The **Debug Info screen** (`Shift + F2`, [CvDebugInfoScreen.py](/Assets/Python/Screens/CvDebugInfoScreen.py)):
  - It adjusts to the resolution and uses most of the screen, as the advisors do as of now, instead of vanilla's fixed 1024 x 768.
  - It pages its columns when they do not fit, where it used to cut them off, such as Map Details' bonuses or most civilizations in a SAS48 game ([KI#1105.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1105.2), [KI#134.7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-134.7)); its Map Details headers line up with their values again ([KI#1105](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1105)).
- The **GameFont Display screen**, listing every game font glyph (`Ctrl + Shift + F1`, [GameFontDisplay.py](/Assets/Python/Contrib/GameFontDisplay.py)):
  - It shows the game font's glyphs again, after an empty table in base AdvCiv too ([KI#1107](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1107)).
  - It fills the screen, with one glyph column per font size 1 to 4, each naming the SAS font types that use it, instead of a vague "Small" and "Big".
- The **WorldBuilder** (`Ctrl + W`) names what stands on the plot under the mouse, such as every unit of a stack, which no version showed ([KI#1118](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1118)).
- The Sevopedia's **Cheats** shortcuts page lists the Debug Mode keys it lacked: `Shift + F1` to `F4`, `Ctrl + Shift + F1` and `Shift + [` and `]`, as of now, as base AdvCiv's `advc.007b` block in [BugEventManager.py](/Assets/Python/BUG/BugEventManager.py) binds them.

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.986_debug_info_screen%20(1).JPG" alt="1.986_debug_info_screen (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.986_debug_info_screen%20(2).JPG" alt="1.986_debug_info_screen (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.986_debug_info_screen%20(2)_sas48.JPG" alt="1.986_debug_info_screen (2)_sas48.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.987_game_font_display%20(1).JPG" alt="1.987_game_font_display (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.987_game_font_display%20(2).JPG" alt="1.987_game_font_display (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.987_game_font_display%20(3).JPG" alt="1.987_game_font_display (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.987_game_font_display%20(4).JPG" alt="1.987_game_font_display (4).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.987_game_font_display%20(5).JPG" alt="1.987_game_font_display (5).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.992_worldbuilder_plot_info.JPG" alt="1.992_worldbuilder_plot_info.JPG" width="250"></img>

### UI (High player counts)

Base AdvCiv's screens were laid out for at most 18 players, its DLL's limit, with 16 on Huge. With the [SAS24 to SAS48 world sizes](/README.md#new-advciv-sas-world-sizes-sas24-sas32-sas40-sas48-arena) beyond Huge, a game can have up to 48 players, as in a SAS48 game, and several screens overflowed; so can any size with a 48-civilization DLL, such as base AdvCiv's from f1rpo's [`48civs` branch](https://github.com/f1rpo/AdvCiv/tree/48civs), even Huge, or a modmod's.

The adjustments below followed those world sizes, as the screens did not cleanly support so many players.

As of now, SAS adjusts them to many players:

- The **scoreboard** scrolls instead of running up past the top bar.
- The Foreign Advisor's **Glance** tab pages its players, and its **Espionage** tab's compact rows fit more of them on screen.
- The **Info graph**'s legend, which also ran up over its dropdowns, and the **Military Advisor**'s leader buttons shrink to fit.
- The Debug Mode **Debug Info screen** pages its civilization tabs.
- The Foreign Advisor's **Relations** tab and the UN screen, shown after a diplomatic victory, place every leader around an oval that fills the screen, a rework inspired by Civ3's Foreign Advisor; on the Relations tab, a click on a leader moves it to the center, so its lines stay easy to follow even with 48.

See [UI (High player counts)](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#ui-high-player-counts) in the Main Changes Guide, and [KI#134.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-134.2) to [KI#134.8](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-134.8) for each screen beside base AdvCiv.

<img src="/_1_AdvCiv-SAS/Images/advisors/1.513_foreign_advisor%20(2)_sas48_page1.JPG" alt="1.513_foreign_advisor (2)_sas48_page1.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.513_foreign_advisor%20(4)_sas48.JPG" alt="1.513_foreign_advisor (4)_sas48.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.513_foreign_advisor%20(1)_sas48.JPG" alt="1.513_foreign_advisor (1)_sas48.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.513_foreign_advisor%20(1)_sas48_selected_rival.JPG" alt="1.513_foreign_advisor (1)_sas48_selected_rival.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.518_info_screen%20(1)_sas48.JPG" alt="1.518_info_screen (1)_sas48.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.515_military_advisor%20(2)_sas48.JPG" alt="1.515_military_advisor (2)_sas48.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.986_debug_info_screen%20(1)_sas48.JPG" alt="1.986_debug_info_screen (1)_sas48.JPG" width="250"></img>

### Main Interface rework

Some common changes to city screen and map view include the tech bar's detail being enhanced with a new icon centered in the bar, followed by info like `Fusion: 2245 / 5774 (35)`, and show chars in the GP bar even if 100% (e.g. `Great Scientist: Lyons (3) - [RESEARCH_CHAR] 100%`).

Also moved map to the right (idea from the C2C mod thanks).

Among other notable changes, the main interface now shows more of what was tedious to keep in mind, for players and agents playing from screenshots alike, such as how many units still wait for orders out of all your units, to see how close you are to ending the turn (`Worker  (52 / 151 waiting)`), or which of your cities the city screen shows, in the order its arrows go through them (`[4/17]`); see the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#ui-in-game) and [CvMainInterface.py](/Assets/Python/Screens/CvMainInterface.py).

#### City Screen rework

Added some missing info such as the great person "+n (ICON)" information in any relevant building's row, which is handy to have and that was tedious to check through hovering.

Also removed the 3 gray bars ("Trade Routes", "Buildings", "Specialists") as they take a lot of room and are uneeded, and we don't have a "Bonuses" bar for example so no reason to have these as well either; this allows to now display much more information and reduces the need for scrolling.

Also beautified several other things, such as enlarging side panels to display more info and be prettier, making bonuses columns even in width, making some hardcoded values now dynamically adjust depending on the side width we set, etc. if any more.

Additionally, also added a new specialists breakdown as of now on bottom-right and a culture breakdown. Also added an option to add one or several extra rows (tunable) in the production chooser bar. These all help reduce tedious hovering and provide useful info at a glance.

Under the commerce sliders, **totals** add up what the city's trade routes, bonuses, buildings and specialists each give it, before its percentage bonuses, such as `Bonuses: +11 happiness, +10 health`.

Hovering them shows what each is made of, with decimals for trade: Rome's routes give 0.40 + 0.40 + 0.40 = 1.20 food, so +1, while Antium's 0.90 gives none. See the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#ui-in-game) for every row.

The city screen has been heavily reworked, beautified, and enhanced, for example by splitting the old draft group into draft menu on one side with a new draft button, and config options as a one liner above the minimap zone, plus added new building list filtering options (Show all buildings, Show World Wonders only, etc.) as clickable buttons (based on how the C2C mod does it thanks), enhanced with detailed information (like `Nuremberg: 12 - 1779 (1120 BC)  [4/17]` or `Growing - 30/43 (4 Turns)`).

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.400_city_screen%20(1)_totals_hover_relig_gp_bldg.JPG" alt="1.400_city_screen (1)_totals_hover_relig_gp_bldg.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.400_city_screen%20(2)_breakdown_hover_corp.JPG" alt="1.400_city_screen (2)_breakdown_hover_corp.JPG" width="250"></img>

#### Map view rework (e.g., Scoreboard Toggle and Scroll buttons, Map Annotations Toggle button)

City billboard scaling follows the selected font size through [`SASBillboardScale.py`](/Assets/Python/SASBillboardScale.py).

Outside the city screen, UI has been reworked too: moved away the flag from production buttons bars (was needless and cumbersome there: better show more buttons instead: moved optionally to top panel as detailed in main changes guide), added buttons for the selected unit group and currently selected unit, moved and reordered end turn buttons and other controls, now near the map in a very pretty end turn group with a curved visual effect. Screenshots visible in the other ingame previews.

Besides these and other changes in the main changes guide or code only, a notable change is the new toggle or scroll buttons in map view.

##### Scoreboard

The new + / - scoreboard scroll and scroll fast buttons, center scoreboard scroll on the active player, toggle autocenter scroll on the active player, the do not render beyond bottom of commerce sliders behaviour, toggle lock hover button, and toggle Background Style button (AdvCiv default at each save load/new game kept; tunable) (e.g., blue panel, black50, empty (transparent)) features have been added.

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.410_scoreboard%20(1).JPG" alt="1.410_scoreboard (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.410_scoreboard%20(2).JPG" alt="1.410_scoreboard (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.410_scoreboard%20(3).JPG" alt="1.410_scoreboard (3).JPG" width="250"></img>

##### Map annotations

A new toggle button to show or hide map annotations (Alt + S captions or Alt + X BFC marks) in map view has been added. The toggled state persists on save and load. See details in the Main Changes guide.

<img src="/_1_AdvCiv-SAS/Images/ui_other/1.420_annotations%20(1).JPG" alt="1.420_annotations (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.420_annotations%20(2).JPG" alt="1.420_annotations (2).JPG" width="250"></img>

## UI (Main Sevopedia reworks)

Supporting text lives in [`AdvCiv-SAS_Core.xml`](/Assets/XML/Text/AdvCiv-SAS_Core.xml) for adapted rules/concepts, [`AdvCiv-SAS_Sevopedia_Lengthy.xml`](/Assets/XML/Text/AdvCiv-SAS_Sevopedia_Lengthy.xml) for longer articles, and [`AdvCiv-SAS_main.xml`](/Assets/XML/Text/AdvCiv-SAS_main.xml) for SAS interface and explanatory text.

Note: for more screenshots and documentation of the Sevopedia reworks in AdvCiv-SAS, see [README_Sevopedia_Reworks.md](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md).

### Some lower level Sevopedia reworks (e.g., Item grouping, Search Bar, Keyboard UP/DOWN (category items) and LEFT/RIGHT (BACK/NEXT page visited) navigation, Index as category, Movies (with audio support), Music with ~1750 audio scripts that can be listened to in Sevopedia), Expanded Text Panels, Expanded Content (Non-text; e.g., Animation) Panels, Expanded leaderhead Panel

#### Items grouping

We added grouping for items by Era, Civic Type, Land/Water, and various other kinds of grouping depending on the Sevopedia category. See [_sevopedia_main_groupings.py](/Assets/Python/Contrib/Sevopedia/_sevopedia_main_groupings.py).

#### Search Bar

With the help of claude opus 4.5 and chatgpt 5.2, we introduced a search bar in AdvCiv-SAS that is shared by several Sevopedia pages. It allows to search for entries using the keyboard.

Special characters (`()_/*+-=[]'#&~;,:!?.@\|<>`) are supported for keyboard input with a best-effort QWERTY/physical-key mapping (e.g., `1` inputs `1`, and `Shift + 1` inputs `!`) because they are rarely used in Civ4 item names. An optional clickable special-character visual keyboard (with a `KEYS` toggle link to hide it) is also available.

The code is in [SevoPediaMain.py](/Assets/Python/Contrib/Sevopedia/SevoPediaMain.py). See individual Sevopedia screenshots to see its general appearence. As for how the search bar is used in AdvCiv-SAS, here are some example cases:

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.610_sevopedia_searchbar%20(1).JPG" alt="1.610_sevopedia_searchbar (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.610_sevopedia_searchbar%20(2).JPG" alt="1.610_sevopedia_searchbar (2).JPG" width="250"></img>

See also [example 0.1: added a search bar. Used in several Sevopedia pages](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-01-added-a-search-bar-used-in-several-sevopedia-pages) or the main changes guide.

#### Keyboard Navigation with the UP/DOWN and LEFT/RIGHT arrows

Based on C2C mod's code thanks and with the help of claude opus 4.5 and chatgpt 5.2, we added support for keyboard navigation using the UP/DOWN arrows. See [example 0.2: added keyboard arrow (UP/DOWN and LEFT/RIGHT) navigation support](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-02-added-keyboard-arrow-updown-and-leftright-navigation-support-used-in-several-sevopedia-pages).

Update: since then, with the very nice help of GPT-5.5, added support for the LEFT/RIGHT keyboard arrows to do BACK/NEXT Sevopedia page visited action: manually moving the mouse to BACK and NEXT footer links each time is tedious, and the LEFT/RIGHT arrows were not used anyway, so use them for this.

Note: as of now, as a side effect UP/DOWN scrolling is lost in tree pages (Promotions Tree and Units Tree) (due to as of now changing `screen.setActivation(self.UPGRADES_GRAPH_ID, ActivationTypes.ACTIVATE_NORMAL)` to `screen.setActivation(self.UPGRADES_GRAPH_ID, ActivationTypes.ACTIVATE_MIMICPARENTFOCUS)`) but this is a minor drawback in comparison to being able to have a smooth BACK/NEXT history instead.

Note 2: in the Sevopedia Index, UP/DOWN moves through entries in reading order, using row selection plus text highlight for the current cell because Civ4 tables seemingly do not expose clean per-cell selection.

#### Index As Category

Inspired by Middle-earth mod's very nice and amazing platypedia thanks, i moved with GPT-5.2-Codex's big help the index from being a tab to being its own category. This should increase ease-of-access and make it better integrated with the other categories (no need to go back and forth to other pages, etc.).

Note that it also implements a Sevopedia Search Bar.

In particular, we now added the new Sevopedia Build's entries in the index too! Index Builds entries are now clickable too: keep the index table selectable (row->Build mapping) and set table focus on open so the search bar works immediately (GPT-5.2-Codex + Claude Opus 4.5).

See [example 0.3: Index As Category](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-03-index-as-category).

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.611_sevopedia_index_as_category%20(1).JPG" alt="1.611_sevopedia_index_as_category (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.611_sevopedia_index_as_category%20(2).JPG" alt="1.611_sevopedia_index_as_category (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.611_sevopedia_index_as_category%20(3).JPG" alt="1.611_sevopedia_index_as_category (3).JPG" width="250"></img>

#### Media File playing (e.g. Movies with audio support, Music with ~1750 audio scripts that can be listened to in Sevopedia)

Based on the Middle-earth mod's Platypedia's Movies category and adjusted and then expanded on for AdvCiv-SAS, we provide a new Sevopedia Movies category with movies (bik, nif, dds) playing and additional audio support for non-bik files such as religions (nif + separate sound asset).

##### Media player

Common logic to Sevopedia Movies and Sevopedia Music is in [SevoPediaMediaPlayer.py](/Assets/Python/Contrib/Sevopedia/SevoPediaMediaPlayer.py) with the very nice help of GPT-5.2-Codex thanks a lot! Features include but not only a play button for replay, and an eject button for exit (useful for `_ORDER` or `_SELECT` Civilizations sounds for example as they replay variants for the same item).

Also supports Previous Track and Next track buttons.

Supports Previous Track and Next track, Toggle Movies/Music button, Fast Up and Fast Down to move to next grouping, timer (no end time detection as of now but resets successfully on track change), and a playlist on the right side (for non-bik files since these use fullscreen it seems) or on bottom in a more compact way (for nif, dds, etc. since they fit in the TV panel).

See [Sevopedia reworks (Media Player)](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-090-media-player).

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.810_sevopedia_media_player%20(1).JPG" alt="1.810_sevopedia_media_player (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.810_sevopedia_media_player%20(2).JPG" alt="1.810_sevopedia_media_player (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.810_sevopedia_media_player%20(3).JPG" alt="1.810_sevopedia_media_player (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.810_sevopedia_media_player%20(4).JPG" alt="1.810_sevopedia_media_player (4).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.810_sevopedia_media_player%20(5).JPG" alt="1.810_sevopedia_media_player (5).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.810_sevopedia_media_player%20(6).JPG" alt="1.810_sevopedia_media_player (6).JPG" width="250"></img>

##### Movies

Multiple categories are supported, as of now Victories, Wonders, Projects, Religions, Corporations, and Eras. The movie starts in a new screen that can be exited anytime.

A clickable emoji-based Play Button has been provided. See [Sevopedia Reworks (Music category (~1750 audio scripts playable ingame))](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-092-music-category-1750-audio-scripts-playable-in-sevopedia).

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.820_sevopedia_movies%20(1).JPG" alt="1.820_sevopedia_movies (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.820_sevopedia_movies%20(2).JPG" alt="1.820_sevopedia_movies (2).JPG" width="250"></img>

##### Music

We also added a new Sevopedia Music that allows to play ~1750 audio scripts in Sevopedia (as of now 963 AS2D and 786 AS3D audio scripts)! Search bar support allows for an easy find of the wanted tracks.

And a play Button is provided. Among assets, notably but not only, each Tech's, Leader's, Civlization's, Era's music can be listened to.

See [Sevopedia Reworks (Movies category (with audio support))](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-091-movies-category-with-audio-support)

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.830_sevopedia_music%20(1).JPG" alt="1.830_sevopedia_music (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.830_sevopedia_music%20(3).JPG" alt="1.830_sevopedia_music (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.830_sevopedia_music%20(4).JPG" alt="1.830_sevopedia_music (4).JPG" width="250"></img>

#### Expanded Panels

We also added Sevopedia Expanded Text Panels, with EXPAND and CLOSE buttons. See [Sevopedia Reworks (example 0.93: Expanded text panel (with EXPAND and CLOSE buttons))](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-093-expanded-text-panel-with-expand-and-close-buttons).

We similarly also added Expanded Content (Non-text; e.g., Animation) Panels. We also added a RELOAD button so e.g. the animation can be reloaded (e.g., to change unit color, reset animation, reset camera position/auto-rotation movement) without having to tediously exit and reopen expanded view.

See [Sevopedia Reworks (example 0.94: Expanded content (non-text; e.g., animation) panel (with EXPAND, RELOAD, and CLOSE buttons))](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-094-expanded-content-non-text-eg-animation-panel-with-expand-reload-and-close-buttons).

Similarly also added expanded leaderhead panel. It does not have a RELOAD button since it is ineffective in changing leaderhead animation behaviour but instead has attitude, action, and (if set) leaderhead art era buttons matching the ones in sevopedia leader.

Also, animation occupies all page height but width is a percentage of height (e.g., 80 percent) so most of leaderhead is shown (if too high or too low less of the leaderhead animation is visible). See [Sevopedia Reworks (example 0.95: Expanded leaderhead panel))](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-095-expanded-leaderhead-panel).

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.840_sevopedia_expanded_text%20(2).JPG" alt="1.840_sevopedia_expanded_text (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.841_sevopedia_expanded_content%20(2).JPG" alt="1.841_sevopedia_expanded_content (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.842_sevopedia_expanded_lh%20(1).JPG" alt="1.842_sevopedia_expanded_lh (1).JPG" width="250"></img>

The leader page's AI Personality Panel has an EXPAND too, which shows every category and row over the whole page: at 1920 x 1080 its three columns ran past the bottom, hiding the last rows.

- Expanded, the rows are grouped by meaning, such as each ACL beside its AC and AD, the memories in one column, and the leader's civilization, traits and favorites below, so a screenshot of it gives the leader at a glance.
- It stays open while browsing leaders, with Up/Down or BACK/NEXT, to compare them.
- See the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md), the [AI Personality Panel guide](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md) and [KI#1126](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1126).

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.623_sevopedia_leaders_ai_expanded%20(1).JPG" alt="1.623_sevopedia_leaders_ai_expanded (1).JPG" width="250"></img>

A cousin of it, the Favorites panel of the religion and civic pages has an EXPAND that shows every religion or civic at once, each with its favorite leaders, count and share, in one comparative view.

- A leader with no favorite religion has `<FavoriteReligion>NONE</FavoriteReligion>` in the XML, `NO_RELIGION` in the DLL, and the Sevopedia has no "No Religion" item, so each page's Favorites panel could never list such leaders: finding the 8 with no favorite religion, such as Brennus, meant guessing, tediously.
  - The same holds for `<FavoriteCivic>NONE</FavoriteCivic>`, `NO_CIVIC`, with no "No Civic" item; every current leader has a favorite civic, but a modmod's leader without one is listed too.
- The expanded view adds a No Favorite group, and shows at a glance what no single page did, such as Judaism having no favorite leaders, or Caste System being the only Labor civic with any.
- Religions take a column each, civics a column per civic option, such as Labor, in aligned rows; each button hovers and opens its page, and the view stays open while browsing religions or civics.
- See the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md) and [KI#1126.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1126.3).

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.661_sevopedia_religions_favorites_expanded.JPG" alt="1.661_sevopedia_religions_favorites_expanded.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.741_sevopedia_civics_favorites_expanded.JPG" alt="1.741_sevopedia_civics_favorites_expanded.JPG" width="250"></img>

### Other new categories

#### Linking custom categories (e.g. Builds, Traits, Routes)

Sevopedia categories that base Civ4 lacks, such as Builds, Traits, Routes, Eras, Event Triggers and Votes, link through native widgets added in the DLL, such as `WIDGET_PEDIA_JUMP_TO_BUILD`. Their hover and click work in every screen, including the main-menu Sevopedia.

They first used `WIDGET_PYTHON`, as Middle-earth's PlatyPedia does; [Sevopedia Reworks](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#linking-custom-categories-widget_python-then-native-dll-widgets) explains why they moved to the DLL, as in Realism Invictus; see [KI#113](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-113).

Added a new Sevopedia Builds Category listing these distinctly from improvements (see [Sevopedia Reworks: example 0.40 builds category (e.g. "Remove Jungle", "Build Road", "Create a Farm")](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-040-builds-category-eg-remove-jungle-build-road-create-a-farm)), with the big and nice help of GPT-5.2-Codex; thanks a lot!

Trait links replaced the old clunky base AdvCiv `CONCEPT_TRAIT` entries, which allowed us to delete old XML clutter.

Routes (e.g. Road and Railroad) got their own Sevopedia Routes category page instead of linking to their Builds (see [Sevopedia Reworks: example 0.43 Routes category](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-043-routes-category-routeinfo-eg-road-and-railroad)), with the help of GPT-6.1-Sol and Claude code Opus 5.5, thanks a lot!

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.721_sevopedia_builds%20(1).JPG" alt="1.721_sevopedia_builds (1).JPG" width="250"></img>

#### Charts (e.g. Handicap Chart, Game Speed Chart, World Sizes Chart, Eras Chart)

New Sevopedia category pages were added in AdvCiv-SAS such as the Handicap Chart, Game Speed Chart, World Sizes Chart. Added with the help of [GPT-5.2-Codex](/_1_AdvCiv-SAS/Docs/README_Authors.md#create-a-new-sevopedia-category-eg-handicap-chart) and ChatGPT 5.2 (web) based on the Middle-earth's Platypedia code.

They are very handy to see all handicap or game settings info in one go, are sortable by theme (e.g. all war-related handicap fields have the war emoji), and allow to show efficiently (cached after being computed) info for the full calendar/timeline info in compact rows such as `"+2*10k=30k"` or `"+40*m2=2076m9"` for all increments and all game speeds! It allowed me to spot a mistaken in Very Slow that ended in 2116 AD instead of 2105 AD!

We notably also added in game speeds chart extra analysis rows like `Summary 08 (40%)` with values like `T200=+1400 (120)`, or `Increments Years 02` with values like `750, 500, 250`, or `Increments Months 02` with values like `9000, 6000, 3000`.

Each comparison chart has a **LOG** button to export its table to `PythonDbg.log`. One complete captured row from each larger export:

- [Era chart](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#era-chart): `2026-10-26T04:38:51.878Z ?,Advanced Start Points,400,1600,2400,3600,5500,7500,9500`.
- [Handicap chart](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#handicap-chart): `2026-10-26T04:38:54.199Z ?,iAIGrowthPercent,120,115,110,105,100,95,90,85,80,75,70`.
- [Game Speed chart](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#game-speed-chart): `2026-10-26T04:38:56.424Z ?,Golden Age ,40,60,80,100,125,200,300,400`.
- [World Size chart](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#world-size-chart): `2026-10-26T04:38:58.437Z ?,Default Players,2,2,3,5,8,11,16,24,32,40,48`.

Also Added with the help of GPT-5.3-Codex and Claude code Opus 4.6, notably with new calibration tools ([compare_speed_summaries.py](/LLM_Helpers/balance/compare_speed_summaries.py) and [autotune_speed_from_xml.py](/LLM_Helpers/balance/autotune_speed_from_xml.py) in [LLM_Helpers](/LLM_Helpers/) for finer LLM-enhanced tuning.

Charts overall also notably add fields that do not are not direct XML info fields, such as `Ratio to Standard*` (e.g. "3.640" for SAS24 World Size), `Ratio to Largest*` (e.g. "0.502" for SAS24 World Size), `Cells Per Default Player*` (e.g. 158 for World Size Huge), `Total Turns*` (e.g. "165" (turns) for the Game Speed Nitro). They are marked with an `*` at the end of their tail for clarity.

WorldInfo grid dimensions are terrain-cell units rather than final playable-plot dimensions, which depend on the map script. See [KI#305](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-305).

Also, the Eras Chart page also features optional era buttons.

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.625_sevopedia_handicaps_chart%20(1).JPG" alt="1.625_sevopedia_handicaps_chart (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.626_sevopedia_game_speeds_chart%20(2).JPG" alt="1.626_sevopedia_game_speeds_chart (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.627_sevopedia_world_sizes_chart.JPG" alt="1.627_sevopedia_world_sizes_chart.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.628_sevopedia_eras_chart%20(1).JPG" alt="1.628_sevopedia_eras_chart (1).JPG" width="250"></img>

### Some higher level reworks (e.g. AI Personality Panel, Traits Charts, Starting and Untradeable Techs Charts, Improvement Weights (Leaders) Chart)

One of the main and most significant Sevopedia changes in AdvCiv-SAS is the new AI Personality panel new feature.

Not a strictly new feature per se as the xml fields and their values per leader already existed, but now displaying most of them at each Sevopedia leader (and also the ranking of leaders for each of these displayed fields's values) is indeed new (as well as the new aggregated attributes such as contact probs, positive/negative memory affections/resentments being implemented and some optionally displayable or not shown for concision as table is full with a lot of data).

It is computationally lightweight, as all the values are already provided in the mod before the game is launched, the game just displays this data.

Since then (2026-12-05), an EXPAND shows the panel over the whole page, every field even at 1920 x 1080, grouped by meaning (see [Expanded Panels](/README.md#expanded-panels)), and each field's ranking direction was audited against the DLL, which found two backwards, now fixed and guarded by CI ([KI#1126.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1126.2)).

As always, ChatGPT is a key co-author and main code contributor and with the help of other AIs (See [Authors](/README.md#authors)) thanks.

Another significant contribution from our AI/LLM helpers is the new Traits Charts, that are 2 sortable Traits Charts that show all trait pairs and their representation among all leaders, using as of now a "++++" kind of ranking and clickable leader buttons in the charts.

Also, the Leaders'panel's header has been enhanced with similar info, as of now for example "Leader 12/53 (22%)", and other enhancements such as new txt keys that are fairly mod-agnostic (added with the help of ChatGPT 5.2 thanks a lot).

Implementation with the help of Claude code Opus 4.5 and GPT-5.2-Codex thanks a lot. Also added similar charts such as the Starting and Untradeable Techs Charts (pairs and combinations).

Based on it, we notably also made, in Sevopedia Improvement, a new sortable Improvement Weights (Leaders) Chart, showing Weights, Count per Weight, and clickable Leader buttons for each weight and improvement.

Another notable addition is the new sevopedia leader Attitude (furious, annoyed, cautious, pleased, friendly), Action (noanim/idle, greeting, agree, disagree) buttons (from AdvCiv-SAS-NIF-Gallery mod where we first implemented them there), and (if set) Leaderhead Art Era Buttons. On click, the animation changes its behaviour to that of the buttons clicked.

Here is below a sample of the example screenshots showing the AI Personality panel, Traits Charts, and the many other reworks we did in Sevopedia in AdvCiv-SAS:

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.620_sevopedia_leaders%20(1).JPG" alt="1.620_sevopedia_leaders (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.624_sevopedia_traits%20(1).JPG" alt="1.624_sevopedia_traits (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.630_sevopedia_unit_chart%20(1).JPG" alt="1.630_sevopedia_unit_chart (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.700_sevopedia_terrains%20(1).JPG" alt="1.700_sevopedia_terrains (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.640_sevopedia_features%20(1).JPG" alt="1.640_sevopedia_features (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.720_sevopedia_improvements%20(1).JPG" alt="1.720_sevopedia_improvements (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.650_sevopedia_bonuses%20(1)_top.JPG" alt="1.650_sevopedia_bonuses (1)_top.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.660_sevopedia_religions.JPG" alt="1.660_sevopedia_religions.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.670_sevopedia_civilizations%20(1).JPG" alt="1.670_sevopedia_civilizations (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.680_sevopedia_units%20(1)_search_ha.JPG" alt="1.680_sevopedia_units (1)_search_ha.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.690_sevopedia_buildings%20(1).JPG" alt="1.690_sevopedia_buildings (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.710_sevopedia_techs%20(2).JPG" alt="1.710_sevopedia_techs (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.730_sevopedia_promotions%20(3).JPG" alt="1.730_sevopedia_promotions (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.740_sevopedia_civics%20(1).JPG" alt="1.740_sevopedia_civics (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.750_sevopedia_projects%20(1).JPG" alt="1.750_sevopedia_projects (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.760_sevopedia_specialists%20(1).JPG" alt="1.760_sevopedia_specialists (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.770_sevopedia_corporations%20(2).JPG" alt="1.770_sevopedia_corporations (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.850_sevopedia_shortcuts%20(1).JPG" alt="1.850_sevopedia_shortcuts (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.860_sevopedia_votes%20(3).JPG" alt="1.860_sevopedia_votes (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.870_sevopedia_eventtriggers%20(3).JPG" alt="1.870_sevopedia_eventtriggers (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.880_sevopedia_routes%20(2).JPG" alt="1.880_sevopedia_routes (2).JPG" width="250"></img>

#### Notes about the Sevopedia Leader's AI Personality Panel and Sevopedia Traits' Tables

note: its performance should be very very efficient and optimized. See [README_AI_Personality_Panel.md#notes-about-performance-optimization-of-the-ai-personality-panel-caching](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#notes-about-performance-optimization-of-the-ai-personality-panel-caching).

Also as of now using a similar system for the new Sevopedia Traits' Tables. See also [SevoPediaLeaderAIPValues.py](/Assets/Python/Contrib/Sevopedia/SevoPediaLeaderAIPValues.py).

note 2: you can enable/disable the emoji display as you prefer (see [README_AI_Personality_Panel.md#how-to-enabledisable-emoji-buttons-in-sevopedia-leader](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#how-to-enabledisable-emoji-buttons-in-sevopedia-leader)) or display key names instead of abbreviated custom labels in the AI Personality Panel (see [README_AI_Personality_Panel.md#how-to-show-keys-or-suffixes-instead-of-abbreviated-custom-labels](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md#how-to-show-keys-or-suffixes-instead-of-abbreviated-custom-labels)).

note 3: if you want to mod and modify the XML Civ4 leader info or shared AI Personality Panel display logic, the GitHub workflows now check that [SevoPediaLeaderCachePredumped.py](/Assets/Python/Contrib/Sevopedia/SevoPediaLeaderCachePredumped.py) still matches automatically on commit/PR, and the [`Refresh AIP predump cache`](/.github/workflows/runtime-aip-predump-refresh.yml) workflow can refresh it outside Civ4.

The refresh workflow runs automatically after pushes to known AIP predump dependency files and can also be started manually from the Actions tab; if the generated predump changes, it opens/updates a bot PR containing only `SevoPediaLeaderCachePredumped.py`.

If needed, you can still refresh locally with `.github/workflows/build/runtime/aip_predump_values.py --write`, or disable the option to use the predumped file, `SAS_SEVO_LEADER_AI_CACHE_USE_PREDUMPED` in [`SASSessionTunables.py`](/Assets/Python/SASSessionTunables.py). The old in-game `PythonDbg.log` dump path remains a manual fallback.

This predump file was added for perfance optimization, so players don't always recompute these values that do not change on their end, and rarely so even for modders, and should scale better (if i'm not mistaken) as there are more leaders or xml fields in a mod vs computing them once every time the civ4 game is launched. See: [README_AI_Personality_Panel.md](/_1_AdvCiv-SAS/Docs/README_AI_Personality_Panel.md)

### Some other Sevopedia reworks

#### Concepts (as of now in the "Outdated" Sevopedia category)

These are not supported in advciv-sas, hence the "outdated" name. Added a few examples that i found informative or wanted to add. These new entries generally come from [https://civilization.fandom.com/wiki/](https://civilization.fandom.com/wiki/) or some similar place(s).

Added new concepts, as of now:

- concept_customization
- concept_fresh_water (with a link to it added in concept_irrigation (even though lost translation xd now (i removed it (i.e. now only has english translation for all languages))))
- concept_global_warming
- concept_rivers
- concept_scoring_system

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.800_sevopedia_conceptinfos%20(1).JPG" alt="1.800_sevopedia_conceptinfos (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.800_sevopedia_conceptinfos%20(2).JPG" alt="1.800_sevopedia_conceptinfos (2).JPG" width="250"></img>

#### Mods Info

(NewConceptInfos).

##### Info about Other mods

The Sevopedia "Mods Info" category (reusing the old civ4 concepts category or similar) lists some main rule changes between Civ4 BtS, K-Mod, AdvCiv and AdvCiv-SAS, to help players transitioning from one of them.

- [@f1rpo](https://github.com/f1rpo), main maintainer of base AdvCiv, gave very useful and detailed feedback so i could build this category myself where i was stuck; ChatGPT could not help in this case, so i especially appreciate it, thanks a lot.
- It is not exhaustive: balance changes are left out, as the Sevopedia entries already show current values. It lists rules instead, such as AdvCiv's trade routes, which need the other city revealed (by a unit or a map trade) even when the cities are connected by road or sea.
- For the full K-Mod to AdvCiv changes, see base AdvCiv's [manual.txt](/_0_Legacy/Docs/AdvCiv/manual.txt) for searching, or the formatted [manual.pdf](/_0_Legacy/Docs/AdvCiv/manual.pdf).

Example screenshot:

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.805_sevopedia_k-mod_to_advciv.JPG" alt="1.805_sevopedia_k-mod_to_advciv.JPG" width="250"></img>

See also the [History lineage](/_1_AdvCiv-SAS/Docs/Source_Analysis/README.md#history-lineage), for developers: how the source code itself descends from Civ4 through Better BTS AI, K-Mod and AdvCiv, with authors and dates.

##### Legends

We also use the Mods info category to show the legend of some tables or abbreviations, with a clickable Legend button in the caller pages, that redirects to the corresponding sevopedia concept page showing the legend.

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.806_sevopedia_mods_info_legend%20(1).JPG" alt="1.806_sevopedia_mods_info_legend (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.806_sevopedia_mods_info_legend%20(2).JPG" alt="1.806_sevopedia_mods_info_legend (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.806_sevopedia_mods_info_legend%20(3).JPG" alt="1.806_sevopedia_mods_info_legend (3).JPG" width="250"></img>

## UI (Common)

Shared UI code includes [`SASUtils.py`](/Assets/Python/SASUtils.py) for legends, advisor helpers and validated XML lookups; [`SASTextScale.py`](/Assets/Python/SASTextScale.py) for text scaling; and [`SASVisualUtils.py`](/Assets/Python/SASVisualUtils.py) for cached visual resources.

[`SASMagicNumbers.py`](/Assets/Python/SASMagicNumbers.py) centralizes shared UI identifiers, while [`SASPopupChoices.py`](/Assets/Python/SASPopupChoices.py) gives Python popup creation and response handling the same named choices.

### Emojis

We added emojis in AdvCiv-SAS as dds so we don't have to tediously add them as textual icons, for example in Sevopedia (such as of now in the AI Personality Panel's emojis, or in the Info Screen's Statistics tab's top chart (Time Played, Cities, etc.)).

They can be added as buttons or as `<img>` for example, like other .dds files.

The relevant files can be found in:

- XML: as of now in [CIV4ArtDefines_Interface.xml](/Assets/XML/Art/CIV4ArtDefines_Interface.xml)
- `.dds`: as of now in [/Assets/Art/AdvCiv_SAS/Emojis/](/Assets/Art/AdvCiv_SAS/Emojis/)

### Untradeable techs (bTrade) display information

For example we added the new this technology "Cannot be traded" and "Can be researched multiple times" info (displayed if still enabled in our mod after this screenshot was made, but the option is there to accommodate any XML that has this option enabled for a tech as in the screenshot) in Sevopedia tech and in the tech advisor as show below:

<img src="/_1_AdvCiv-SAS/Images/advisors/1.5000_bTrade_bRepeat.JPG" alt="1.5000_bTrade_bRepeat.JPG" width="250"></img>

See also:

- [README_Main_Changes_Guide.md#technologies](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#technologies)
- [example 1.6: techs category (Starting and Untradeable Techs Charts and other changes)](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-16-techs-category-starting-and-untradeable-techs-charts-and-other-changes)
- [Modding_Resources: "Example of DLL modification of CvGameTextMgr.cpp and other related file(s) to add the new "This technology cannot be traded"](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#example-of-dll-modification-of-cvgametextmgrcpp-and-other-related-files-to-add-the-new-this-technology-cannot-be-traded-flag-in-sevopedia-tech-s-placespecial-and-in-tech-tree-view-technology-advisor).

## Tech Tree

Before going more in depth about/in the changes and how to play or such documentation or other topics, here is a view of the reworked tech tree in AdvCiv-SAS (currently unfinished) (click on the images to view them in full screen or bigger size)

<img src="/_1_AdvCiv-SAS/Images/advisors/1.5160_tech_tree_merged_era_colors.png" alt="1.5160_tech_tree_merged_era_colors.png" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.5160_tech_tree_merged_era_colors_white_lines.jpg" alt="1.5160_tech_tree_merged_era_colors_white_lines.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.5160_tech_tree_merged_era_colors_old_arrows.jpg" alt="1.5160_tech_tree_merged_era_colors_old_arrows.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.5160_tech_tree_merged_flat.jpg" alt="1.5160_tech_tree_merged_flat.jpg" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/advisors/1.5160_tech_tree_merged_era_pics.jpg" alt="1.5160_tech_tree_merged_era_pics.jpg" width="250"></img>

The whole tree with a color per era and colored lines, the default, then with white lines, with the old arrows, on a plain dark background, and with a picture per era.

[`merged_screenshots.py`](/LLM_Helpers/README.md#merged_screenshotspy), an LLM helper, made these images: it scrolls the tech tree in the running game and joins the parts. The user merged such images by hand, which was tedious, until realizing that it could be automated like many other things here.

The Technology Advisor also draws each era's color behind its columns, the same colors as the [diplomacy screen's era backgrounds](/README.md#era-backgrounds-of-the-diplomacy-screen), so where an era starts shows at a glance; `SAS_TECH_UI_ERA_BG` in [SASSessionTunables.py](/Assets/Python/SASSessionTunables.py) shows the pictures instead with 2, or one plain dark background with 0.

It also draws a line for each tech's needs, solid when required and dotted when one of several is enough, each tech's in its own color as on a metro map, and the Sevopedia's promotion and unit trees use the same lines ([`SASGraphPlan.py`](/Assets/Python/SASGraphPlan.py) plans them, [`SASGraphLines.py`](/Assets/Python/SASGraphLines.py) draws them). See [KI#1082.6](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.6).

Prefer white lines, as in the second image above? Set `SAS_GRAPH_LINE_COLORS_ON` to `0`. Prefer the old arrows in the Technology Advisor? Set `SAS_TECH_UI_PREREQ_LINES_ON` to `0`. Both are in [`SASSessionTunables.py`](/Assets/Python/SASSessionTunables.py).

Below, the advisor in game, with the commerce sliders' blue background; see [KI#1082.4](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.4).

<img src="/_1_AdvCiv-SAS/Images/advisors/1.516_technology_advisor_era_colors_blue_com_sliders.JPG" alt="1.516_technology_advisor_era_colors_blue_com_sliders.JPG" width="250"></img>

For more details on how the tech tree was made, which historical timeline it follows, sources, more screenshots and such, upcoming changes if any more, or other information or not, please visit [README_Tech_Tree.md](/_1_AdvCiv-SAS/Docs/README_Tech_Tree.md)

## Military Tree and changes

As of now the military tree is as such in AdvCiv-SAS (please view ingame or in XML for updated version if any changes have been made since then)

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.60_military_tree%20(1).JPG" alt="1.60_military_tree (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.60_military_tree%20(2).JPG" alt="1.60_military_tree (2).JPG" width="250"></img>

See [README_Military_Tree.md](/_1_AdvCiv-SAS/Docs/README_Military_Tree.md).

## Ingame gameplay samples

These are from autoplay or me playing them myself (for the 4986 rome AI screenshot as of now). AI is very strong, i wanted to showcase that as well as how AI generally behaves and the game looks/feels ingame.

Both of these maps were pangea at monarch handicap. Later screenshots are from version 5055 and around version 5200 and 5085.

<img src="/_1_AdvCiv-SAS/Images/samples/1.960_gameplay_4986_monarch_1.JPG" alt="1.960_gameplay_4986_monarch_1.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/samples/1.961_autoplay_pre_5055_monarch_1%20(2).JPG" alt="1.961_autoplay_pre_5055_monarch_1 (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/samples/1.962_autoplay_pre_5200_noble_1%20(1).JPG" alt="1.962_autoplay_pre_5200_noble_1 (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/samples/1.963_autoplay_pre_5385_monarch_1.JPG" alt="1.963_autoplay_pre_5385_monarch_1.JPG" width="250"></img>

See also the google drive link (see the [Artifacts and references section](/README.md#artifacts-and-references-docs-images-examples) for the link) for more gameplay samples, although some of these may be old/dated now.

## Less Generic unit names or combat types

See the [README_Less_Generic_Unit_Names.md](/_1_AdvCiv-SAS/Docs/README_Less_Generic_Unit_Names.md).

## Notable Asset Changes

These highlights cover selected balance changes, historical corrections, and XML renames. The linked guides give more detail.

### Assets Rebalancing

AdvCiv-SAS revises asset stats and historical details. For example, India's Mausoleum replaces the Colosseum instead of the Jail, and Gandhi's favourite civic changes from Universal Suffrage to Pacifism. See [Assets Rebalancing](/_1_AdvCiv-SAS/Docs/README_Assets_Rebalancing.md) for before-and-after tables and the reasons behind the changes.

### Marsh feature

AdvCiv-SAS adds a Marsh feature (`FEATURE_MARSH`) on flat Grassland, which holds good land hostage for development rather than making it poor.

Flat Grassland was the obvious pick wherever it was found, so starts played alike. Marsh keeps the land's yield, unlike Civilization III's marsh that inspired it, but slows and exposes units, adds mild unhealthiness, and allows only a few resource improvements until it is drained.

Holding land hostage does not mean forbidding every use: most land units can still cross it, and city founding is a deliberate exception, clearing its own tile as on Forest or Jungle to avoid delaying settlement for a separate Worker drainage job or having to prioritize its required technology just to found there.

The surrounding Marsh remains, so the question is when a particular piece of land is worth the Worker time.

A rare Peat resource forms only on Marsh and stays after draining. It gives production, and its Peat Works adds food while keeping the Marsh. Draining an ordinary Marsh can occasionally uncover some through the new [`FeatureRemovalDiscoveries`](/README.md#featureremovaldiscoveries-for-bonuses) chance, so some Marshes are worth seeking rather than clearing at once.

See the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#terrains--features) for the reasoning, the units and bonuses involved, and its settings.

### XML Asset Naming and Taxonomy

[xml_asset_naming_and_taxonomy.md](/_1_AdvCiv-SAS/Docs/Source_Analysis/xml_asset_naming_and_taxonomy.md) traces how AdvCiv-SAS changed inherited asset names and the XML IDs behind them.

One especially confusing example was **Monument and Obelisk**, inherited from Civ4: Warlords introduced the mix-up, and BtS and AdvCiv 1.14 carried it unchanged. The plain `OBELISK` name meant a different building depending on the field.

- **In the IDs, plain `OBELISK` meant the generic Monument.**
  - Its `<Type>` was `BUILDING_OBELISK` and its `<BuildingClass>` was `BUILDINGCLASS_OBELISK`.
  - Yet its `<Description>` was `TXT_KEY_BUILDING_MONUMENT`, so players saw "Monument".
- **In the text key, plain `OBELISK` meant both buildings.**
  - Egypt's building: its `<Type>` `BUILDING_EGYPTIAN_OBELISK` had the `EGYPTIAN` prefix, but its `<Description>` key `TXT_KEY_BUILDING_OBELISK` (shown as "Obelisk") did not, so it looked like the generic building's key.
  - The Monument's building class: `BUILDINGCLASS_OBELISK` (the class that the generic Monument belonged to and that Egypt's Obelisk replaced) used the same `TXT_KEY_BUILDING_OBELISK` for its own `<Description>`. So the Monument's class was named "Obelisk", while the Monument building itself was named "Monument".
- **So searching for `OBELISK` found both buildings:** the Monument's Type and class, and Egypt's displayed name.

SAS now follows one rule: `MONUMENT` means the generic building, and `EGYPTIAN_OBELISK` means Egypt's replacement.

- **Generic Monument:** `BUILDING_MONUMENT` and `BUILDINGCLASS_MONUMENT`, still displayed as "Monument".
- **Egyptian Obelisk:** `BUILDING_EGYPTIAN_OBELISK` (unchanged) and `TXT_KEY_BUILDING_EGYPTIAN_OBELISK`, still displayed as "Obelisk".

The first SAS cleanup briefly added its own confusion: BtS's generic building already used `ART_DEF_BUILDING_MONUMENT`, so renaming the unused vanilla `ART_DEF_BUILDING_OBELISK` made a second `ART_DEF_BUILDING_MONUMENT` that pointed to the obelisk model `Obelisk.nif`. SAS removed that duplicate on 2026-02-20.

The audit shows how those changes carried through related references. It also lists smaller slips in inherited names noticed during human and LLM systematic reviews, such as the misspelled `UNIT_VIKING_BESERKER` and `TXT_KEY_UNIT_PERIA_IMMORTAL`.

## AI-generated images

While developping the AdvCiv-SAS mod, i have learned (despite having tried in the past a few times with Midjourney but not related to this) to and successfully generated some AI-generated images, first with tools like ChatGPT for buttons or such, and then for our main menu background images with other tools, in particular with the help of PixelCut AI that was very nice.

I edited some of these with Paint.NET to add in some of them the blue "ribbon" (margins whatever they are called). Here are, below, some examples of ai-generated images in our mod, for more details see: [Docs/README_AI_Generated_Images.md](/_1_AdvCiv-SAS/Docs/README_AI_Generated_Images.md)

Note: these are low size images, see link mentioned above for the google drive link to view them in high quality (full/original resolution).

Also Nano banana pro (see [/_1_AdvCiv-SAS/Docs/README_Authors.md#nano-banana-pro](/_1_AdvCiv-SAS/Docs/README_Authors.md#nano-banana-pro)) helped me amazingly and very easily fix the a tech's image and recolor the border as blue with just this simple prompt:

> "please remove the extra part of a camel in this civ4 button image and make the outside "cadre" color dark blue not white"

It also helped me generate a very nice building_russian_gord corresponding button and other images as well if any. The images are so good i'm losing my mind (in a good way i mean.) thanks a lot!!!

I was also extremely impressed by ChatGPT 5.2's ability to fully plan the new addition of a new RedX art with thinner lines, just based on a Sevopedia ingame screenshot showing it was too bold and thus hard to read at a glance. ChatGPT 5.2 took all measurements and provided me various prototypes and shapes, that are fully working after i converted them to .dds.

See [README.md#redx-new-art-button](/_1_AdvCiv-SAS/Docs/README_Authors.md#redx-new-art-button).

Notably also, generated the new draft button in the city screen with the help of nano banana pro (gemini 3 pro) thanks.

<img src="https://drive.google.com/thumbnail?id=15rhihjY5wM0ABKwpBn_BqqRh_EU_6vLg&sz=w1024" width="150" alt="mounted_tech_edited.png"></img>
<img src="https://drive.google.com/thumbnail?id=1on2cbFeqFF54Q9iTos9g1oZpbUOnmaBn&sz=w1024" width="150" alt="chatgpt_5_2_obsolete_x_edge_thin_1204"></img>
<img src="https://drive.google.com/thumbnail?id=1KaoqbOPB3tTyHnnkrcTTz6Qu8ZSMUIwm&sz=w1024" width="150" alt="Gemini_Generated_Image_bb4mzkbb4mzkbb4m_cropped.png"></img>

## Civs you can expect in this mod

### World map with civs

The civs you can expect in this mod come from these parts of the world (circled numbers are the added new civ's real world location):

<img src="/_1_AdvCiv-SAS/Images/misc/1.220_world_map_terrain_with_new_civs.png" alt="1.220_world_map_terrain_with_new_civs.png" width="250"></img>

### Other map(s) i used for terrain modifiers for civ-specific units

Among other maps and historical/geographical information i found online, i also used the map below as a reference when considering terrain/feature identities for some civ-specific units.

The maps are references rather than mechanical assignment rules: unit role and gameplay balance take priority, generic units can also receive terrain/feature effects where they naturally fit, and broad historical plausibility is intentionally compressed into restrained bonuses or penalties rather than represented exhaustively.

See [Assets Rebalancing: Unit terrain and feature combat modifiers](/_1_AdvCiv-SAS/Docs/README_Assets_Rebalancing.md#unit-terrain-and-feature-combat-modifiers) for the current balance rules, values, and unit-specific rationale.

<img src="/_1_AdvCiv-SAS/Images/misc/1.221_main_world_map_for_civs_terrain_feature.jpg" alt="1.221_main_world_map_for_civs_terrain_feature.jpg" width="250"></img>

Note: sometimes i slightly deviated from strict terrain world map real layout, as of now only in europe and eastern asia due to them being only forestic with no obvious terrain in the world maps i saw, but they is cold, so symbolize it as having if relevant enough a bit of tundra in civ4 terms (see for example this [Köppen climate classification map on wikipedia](https://en.wikipedia.org/wiki/K%C3%B6ppen_climate_classification))

Note 2: as of now i'm using plains as a representative of savanna more or less.

## New optional XML fields (e.g. ObsoleteTech for units, Button for eras, EraArtDefineTags and EraArtDefineTag for leaderhead era art)

### ObsoleteTech for units

We also added in AdvCiv-SAS with GPT-5.2-Codex's help new XML optional fields such as `<ObsoleteTech>` for units.

They allow to avoid unit clutter in later eras (AI and humans can no longer produce them if set (e.g. Ancient Maceman (`UNIT_WARRIOR`)) obsolete at `TECH_BRONZE_WORKING`, as well as easily improve AI performance directly (no longer have aberrant Ancient maceman production in medieval era, pikemen in industrial, etc.) or indirectly with additional changes (e.g. scrap obsolete units easily and computationally cheaply when they are obsolete).

Blurbs with links fully implemented in [CvGameTextMgr.cpp](/CvGameCoreDLL/CvGameTextMgr.cpp). As of now, obsolescence not shown in tech tree to not clutter.

If field is missing or set to `NONE` in XML (e.g. `<ObsoleteTech>NONE</ObsoleteTech>`), a default of `NONE` is applied for better inter-mod portability. `NONE` means a unit is never obsolete (e.g. `UNIT_SETTLER`), and so it keeps base AdvCiv/Civ4 behaviour (can always be produced).

If you don't want to use this `ObsoleteTech` feature without having to tediously manually modify each entry one by one in XML, you can, similarly to how was done for unit XML terrain and feature modifiers in AdvCiv-SAS, disable them by toggling to 0 the corresponding SAS define in [`GlobalDefines_advciv_sas.xml`](/Assets/XML/GlobalDefines_advciv_sas.xml)) (as of now `SAS_UNIT_XML_OBSOLETE_TECH`).

If disabled (0), the value in XML will be ignored and forced to always NONE so you can easily reenable it in the future as you prefer.

Should have been the base in Civ4!

See Sevopedia Unit and Sevopedia Tech for screenshots. See also [KI#93](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-93).

### FeatureRemovalDiscoveries for bonuses

A new optional `<FeatureRemovalDiscoveries>` list on a BonusInfo gives a percent chance that removing a feature by a build, such as draining a Marsh, uncovers that bonus on a bonus-free plot.

For example, Peat (see [Marsh feature](/README.md#marsh-feature)) lists Marsh at 5%, so reclaiming an ordinary Marsh occasionally reveals Peat. BtS could already reveal a bonus, such as a Mine finding Gold, but only by a roll repeated every turn on an improvement, which cannot find a deposit that lies under a feature and is only valid there. Without the list, a bonus is never found this way.

Worker and Settler AI weigh the chance like the land's other yields. See [KI#1078](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1078).

### iUnitUpgradePercent for handicaps

A new optional `<iUnitUpgradePercent>` in each HandicapInfo sets the unit upgrade price for human and AI players, each from its own handicap, as `<iUnitCostPercent>` does for unit upkeep. Left out, it is 100, BtS's price.

For example, Horse Archer (50 hammers) to Horse Knight (95 hammers), at Normal speed on Noble:

- BtS (no `iUnitUpgradePercent`, so 100 percent): 20 + (95 - 50) x 3 = 155 gold for the human; vs `iAIUnitUpgradePercent` = 50 percent so only 50 x 155 / 100 = 77.5, so 77 gold for the AI.
- SAS (`iUnitUpgradePercent` = 75 percent, for human and AI players): 75 x 155 / 100 = 116.25, so 116 gold for the human, which seems fairer as not as high; vs `iAIUnitUpgradePercent` = 100 percent so 100 x 116 / 100 = 116 gold for the AI, which seems fairer as no longer cheaper than the human's.

BtS had only `<iAIUnitUpgradePercent>`, which the AI pays on top, so the human's price had no setting, unlike the other handicap costs. SAS lowered upgrade prices for human and AI players, as the human's full price felt too expensive in play, with a define until this field replaced it; prices did not change.

A CI check, [`handicap_field_pairs.py`](/.github/workflows/README.md#buildxmlhandicap_field_pairspy), now fails on an AI-only handicap field that has no counterpart for human and AI players and no listed reason.

Change in [CIV4GameInfoSchema.xml](/Assets/XML/GameInfo/CIV4GameInfoSchema.xml), [CIV4HandicapInfo.xml](/Assets/XML/GameInfo/CIV4HandicapInfo.xml) and [CvUnit.cpp](/CvGameCoreDLL/CvUnit.cpp)'s `upgradePrice`. See [KI#962.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-962.2).

### Button for eras

Similarly added a new `<Button>` in XML.

Allows to cleanly add era buttons in Sevopedia Movies and other places without hardcoding the path everytime.

Civ4 already supported it, no idea why it was not the default!

Change in [CIV4GameInfoSchema.xml](/Assets/XML/GameInfo/CIV4GameInfoSchema.xml), [CIV4EraInfos.xml](/Assets/XML/GameInfo/CIV4EraInfos.xml), [CvEraMovieScreen.py](/Assets/Python/Screens/CvEraMovieScreen.py). Added with the help of GPT-5.2 Thinking and Claude code Sonnet 4.5, thanks a lot!

### EraArtDefineTags and EraArtDefineTag for leaderhead era art

We have recently added with the help of Claude code Opus 4.7 thanks per-era leaderhead art. It allows the leader's art (nif animation, button, etc. if any more fields) to change at each era. Note: it is leader-centric and not human-centric (matches the Era progress of the specific player not of the human player).

Example of usage:

```xml
		<LeaderHeadInfo> <!-- custom: Cyrus -->
			<Type>LEADER_CYRUS</Type>
			<Description>TXT_KEY_LEADER_CYRUS</Description>
			<Civilopedia>TXT_KEY_LEADER_CYRUS_PEDIA</Civilopedia>
			<ArtDefineTag>ART_DEF_LEADER_CYRUS</ArtDefineTag>
			<EraArtDefineTags>
				<EraArtDefineTag>
					<EraType>ERA_ANCIENT</EraType>
					<ArtDefineTag>ART_DEF_LEADER_HAMMURABI</ArtDefineTag>
				</EraArtDefineTag>
				<EraArtDefineTag>
					<EraType>ERA_CLASSICAL</EraType>
					<ArtDefineTag>ART_DEF_LEADER_HATSHEPSUT</ArtDefineTag>
				</EraArtDefineTag>
				<EraArtDefineTag>
					<EraType>ERA_MEDIEVAL</EraType>
					<ArtDefineTag>ART_DEF_LEADER_EWUARE</ArtDefineTag>
				</EraArtDefineTag>
				<EraArtDefineTag>
					<EraType>ERA_RENAISSANCE</EraType>
					<ArtDefineTag>ART_DEF_LEADER_NAPOLEON</ArtDefineTag>
				</EraArtDefineTag>
				<EraArtDefineTag>
					<EraType>ERA_INDUSTRIAL</EraType>
					<ArtDefineTag>ART_DEF_LEADER_GANDHI</ArtDefineTag>
				</EraArtDefineTag>
				<EraArtDefineTag>
					<EraType>ERA_MODERN</EraType>
					<ArtDefineTag>ART_DEF_LEADER_STALIN</ArtDefineTag>
				</EraArtDefineTag>
				<EraArtDefineTag>
					<EraType>ERA_FUTURE</EraType>
					<ArtDefineTag>ART_DEF_LEADER_CHINESE_LEADER</ArtDefineTag>
				</EraArtDefineTag>
			</EraArtDefineTags>
			<iWonderConstructRand>40</iWonderConstructRand>
```

Technical limitation when a leaderhead is used several times, only the era of one leader will be applied to all other players using the same leader. See also [KI#120](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-120).

The diplomacy screen's background follows the leader's era too, whoever the leader is; see [Era backgrounds of the diplomacy screen](/README.md#era-backgrounds-of-the-diplomacy-screen).

## New AdvCiv-SAS World Sizes (SAS24, SAS32, SAS40, SAS48; Arena)

AdvCiv-SAS ships one `Assets/CvGameCoreDLL.dll`, compiled for up to 48 civilization players so the larger SAS24/SAS32/SAS40/SAS48 world sizes work without swapping DLL variants. The former prebuilt 18-civ DLL is no longer shipped; modders who want a different `MAX_CIV_PLAYERS` limit can compile one from source.

Because changing the player-slot layout can break save compatibility, keep the same DLL build for an existing game.

Adding these sizes, with up to 48 players, needed UI adjustments, as base AdvCiv's screens were laid out for at most 18; see [UI (High player counts)](/README.md#ui-high-player-counts).

These new World Sizes are based on the XXL World mod's world sizes and are tuned around their listed default player counts.

The adjustment of the XXL World Mod's World sizes was made by GPT-5.2-Codex. For information, here is a comparative .md table showing how the XXL World's World Sizes compare to the AdvCiv-SAS' new World Sizes, and notes, by GPT-5.2-Codex as well.

| AdvCiv-SAS size | SAS WorldInfo Grid Cells (W x H) | SAS Grid Cells | SAS Default players | SAS Ratio vs Std | XXL reference size | XXL Grid Cells (W x H) | XXL Grid Cells | XXL Default players | XXL Ratio vs Std |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| SAS24 | 70 x 49 | 3430 | 24 | 3.141 | XXL | 40 x 25 | 1000 | 24 | 3.663 |
| SAS32 | 80 x 56 | 4480 | 32 | 4.103 | XXL | 40 x 25 | 1000 | 24 | 3.663 |
| SAS40 | 90 x 63 | 5670 | 40 | 5.192 | GIGA | 50 x 32 | 1600 | 34 | 5.861 |
| SAS48 | 99 x 70 | 6930 | 48 | 6.346 | ULTRA | 60 x 40 | 2400 | 34 | 8.791 |

Note: XXL/GIGA/ULTRA values come from XXL World `CIV4WorldInfo.xml`. XXL ratio vs Std uses XXL World's Standard size (21 x 13 = 273 grid cells). SAS ratio vs Std uses the AdvCiv-SAS standard size in our XML.

Note 2: XXL uses a much smaller baseline and far fewer WorldInfo grid cells per default player. In XXL World, Standard is 21 x 13 = 273 cells for 7 players (~39 cells/player), and XXL is 40 x 25 = 1000 cells for 24 players (~41.7 cells/player).

In AdvCiv-SAS, Standard is 39 x 28 = 1092 cells for 8 players (~137 cells/player). That’s why SAS24 has a much larger WorldInfo grid even though both list 24 default players.

These are not final playable-plot counts; the map script controls their conversion or override.

Note 3: XXL map scripts also override grid sizes directly (e.g., XXL World Pangaea uses 16 x 10 for Standard and 40 x 25 for XXL in `PrivateMaps/Pangaea.py`), so the XML sizes aren’t the only source of truth; this keeps XXL maps smaller while still advertising higher default player counts.

Note 4: the DLL also lists the world sizes by hand, in the XML's order; when Arena was inserted before Duel, that list was left behind, so Large maps got Huge's settings until AdvCiv-SAS later fixed that bug. CI now checks that list and 25 others like it; see [KI#269](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-269).

See also [README_Sevopedia_Reworks.md#example-07-world-sizes-chart-category](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md#example-07-world-sizes-chart-category).

## Mapscripts

Map-script helper logic that is reused by several scripts lives in [SAS_WorldSizeUtils.py](/Assets/Python/SAS_WorldSizeUtils.py), not in `PrivateMaps`, because Civ4 treats imported top-level callback names such as `getGridSize` as part of the importing map script. `SAS_Simple_Flat_Grass.py` is the playable simple flat-grass sandbox map that uses that helper profile.

### AdvCiv-SAS original mapscripts (e.g., SAS_Simple_Flat_Grass, SAS_Large_Facing_Islands, SAS_Longworld, SAS_Parallel_Lines, SAS_Spiky_Avenues)

[`SAS_Simple_Flat_Grass.py`](/PrivateMaps/SAS_Simple_Flat_Grass.py) provides the flat grass test map; the other scripts are illustrated below.

#### SAS_Longworld

We have added our own new mapscripts in AdvCiv-SAS, notably [`SAS_Longworld.py`](/PrivateMaps/SAS_Longworld.py) with the help of GPT-5.3-Codex thanks, which is based on [Ringworld3 v1.02](https://forums.civfanatics.com/threads/map-script-ringworld3.371831/) but with a heavily simplified code.

>A lightweight long-format world for AdvCiv-SAS: one connected horizontal landmass with wavy borders, inspired by Ringworld3_102_mst.py but heavily simplified.

Like all mapscripts in AdvCiv-SAS as of now, it supports SAS48 worldsize and player count.

<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3202_maps_sas_longworld%20(1).JPG" alt="1.3202_maps_sas_longworld (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3202_maps_sas_longworld%20(2).JPG" alt="1.3202_maps_sas_longworld (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3202_maps_sas_longworld%20(3).JPG" alt="1.3202_maps_sas_longworld (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3202_maps_sas_longworld%20(4).JPG" alt="1.3202_maps_sas_longworld (4).JPG" width="250"></img>

#### SAS_Spiky_Avenues

Similarly we also added our new original [`SAS_Spiky_Avenues.py`](/PrivateMaps/SAS_Spiky_Avenues.py) mapscript with the help of GPT-5.3-Codex and Claude code Opus 4.6 thanks. We took some ideas from SAS_Longworld but with a different concept:

>Compact tactical map with repeated streets: each street has facing houses (spikes), a central avenue, and bridges on left/right edges to connect streets. One player starts per house. Bigger world sizes increase street/spike counts (not house size). Examples: in Large worldsize (11 default players), 3 spikes per street (6 houses) and 2 streets (12 houses total); in SAS48 worldsize (48 default players), 6 spikes per street (12 houses) and 4 streets (48 houses total). Recommended to play this map on SAS48. This is an AdvCiv-SAS original map.

<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3203_maps_sas_spiky_avenues%20(1).JPG" alt="1.3203_maps_sas_spiky_avenues (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3203_maps_sas_spiky_avenues%20(2).JPG" alt="1.3203_maps_sas_spiky_avenues (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3203_maps_sas_spiky_avenues%20(3).JPG" alt="1.3203_maps_sas_spiky_avenues (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3203_maps_sas_spiky_avenues%20(4).JPG" alt="1.3203_maps_sas_spiky_avenues (4).JPG" width="250"></img>

#### SAS_Large_Facing_Islands

[`SAS_Large_Facing_Islands.py`](/PrivateMaps/SAS_Large_Facing_Islands.py), an addition with the help of GPT-5.3-Codex, and some ideas from GPT-5.2-Thinking thanks.

>Each player starts on a large island, with rivals on the east and west sides, and a rival facing north or south (when world size is large enough). Island size stays the same on all world sizes and is fairly large. North-South and East-West bands can optionally be set to Coast or Ocean. Supports world sizes up to SAS48. The world revolves horizontally (WrapX on). Inspired by Empire Earth (1) Large Islands, with some ideas adapted from our SAS_Longworld map.

<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3204_maps_sas_large_facing_islands%20(1).JPG" alt="1.3204_maps_sas_large_facing_islands (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3204_maps_sas_large_facing_islands%20(2).JPG" alt="1.3204_maps_sas_large_facing_islands (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3204_maps_sas_large_facing_islands%20(3).JPG" alt="1.3204_maps_sas_large_facing_islands (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3204_maps_sas_large_facing_islands%20(4).JPG" alt="1.3204_maps_sas_large_facing_islands (4).JPG" width="250"></img>

#### SAS_Parallel_Lines

[`SAS_Parallel_Lines.py`](/PrivateMaps/SAS_Parallel_Lines.py), our latest addition with the help of GPT-5.3-Codex thanks.

>Parallel lines map where the world is optionally (default) connected horizontally (WrapX) and vertically (WrapY). Fixed number of players per line (3 or 4), and height per player. Each land line has an adjacent land line to its left and to its right, separated by a water line. Larger world sizes add more lines.

<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3205_maps_sas_parallel_lines%20(1).JPG" alt="1.3205_maps_sas_parallel_lines (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3205_maps_sas_parallel_lines%20(2).JPG" alt="1.3205_maps_sas_parallel_lines (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3205_maps_sas_parallel_lines%20(3).JPG" alt="1.3205_maps_sas_parallel_lines (3).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3205_maps_sas_parallel_lines%20(4).JPG" alt="1.3205_maps_sas_parallel_lines (4).JPG" width="250"></img>

### New Maps (e.g., BTG_Cross, BTG_Lagoon)

We have also added new maps, for example the (based on the Beyond the Game 2.43 mod's version of it, and adjusted for AdvCiv-SAS with the help of GPT-5.3-Codex: supports max players, SAS48 world size, removed unused options in AdvCiv-SAS, etc.)

Another example is the [Planet_Generator_0_68.py](/PrivateMaps/Planet_Generator_0_68.py) (keeps its core behavior (unpredictable continent shapes with balanced continent sizes) while applying AdvCiv-SAS map compatibility changes, notably world-size percentage scaling, removed unneeded options (map-size override and redundant resources choice), and bug fixes (including robust direction handling)).

Note: we also removed some non-essential maps from the Simple Game menu; they remain playable via Custom Game.

Some of them are selectable in the Simple Game menu, while others only via Custom Game.

<!-- custom: ci_image_repeat: 1.310_main_menu_simple_game (1).JPG, shown again beside the new maps' previews, as the Simple Game menu lists some of them (Claude code Opus 5.5) -->
<img src="/_1_AdvCiv-SAS/Images/main_menu/1.310_main_menu_simple_game%20(1).JPG" alt="1.310_main_menu_simple_game (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3200_new_maps_btg_cross%20(1).JPG" alt="1.3200_new_maps_btg_cross (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3200_new_maps_btg_cross%20(2).JPG" alt="1.3200_new_maps_btg_cross (2).JPG" width="250"></img>

### New .dds for mapscripts in Simple Game

Each map script shown in Simple Game gets a preview of a typical map on its World Picker globe, instead of the dark default globe, which tells little about the map.

Since 2026-11-12 [`map_preview_dds.py`](/LLM_Helpers/README.md#map_preview_ddspy) makes them without any step from the user: an agent ran it for every script, one after another, each time starting Civ4 itself and closing it afterwards. It replaces the earlier hand-made method in Paint.NET.

- It first made the 14 previews that were missing. The same day it redid the 18 the user had made by hand, so all 32 SAS previews now share one format and one method.

- It starts a game on the map script at turn 0, before any city exists, and turns on Debug Mode to reveal the whole map.
- It moves the camera to three places by clicking the minimap and takes a quick volley of three captures at each. Keeping the median of each pixel drops the camera frame, which covers a pixel only in the shots from one place, and the selected unit's blinking dot.
- It keeps the map's real shape from the game record and fits it into the same 336 x 256 frame the hand-made previews used, with transparent bands around the map, and writes the script's World Picker entry with a comment saying how it was made and who chose it.
- The `.dds` conversion needs no image editor: Pillow, the Python imaging library, saves the picture directly as DXT1, the compressed `.dds` format the hand-made previews used and Civ4 reads. Hand-made files also carried mipmaps, smaller copies for distant views, which Pillow does not write; the globe shows the generated previews just as well.
- `--variants 3` makes three previews from three newly generated maps, numbered on one sheet, and `--pick N` installs the one chosen. The sheet below is the first batch, from which the user chose each script's preview; for the redone 18 and PerfectMongoose, the agent chose, and its reasons are in the comments.
- It can redo any set of previews: one or a few named scripts, `--handmade` for the old hand-made ones, or `--all`.
- RandomScriptMap keeps the default globe on purpose, since it picks another script each game. A CI check, [`map_previews.py`](/.github/workflows/README.md#buildassetsmap_previewspy), flags any other shown script without a preview, so new or newly shown scripts are not forgotten.

<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3211_map_preview_dds_variants.PNG" alt="1.3211_map_preview_dds_variants.PNG" width="250">

Generated previews in Simple Game, three distinct scripts: BTG_Cross, Rainforest and Equal_Islands_V2_beta.

<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3201_maps_simple_game%20(1).JPG" alt="1.3201_maps_simple_game (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3201_maps_simple_game%20(2).JPG" alt="1.3201_maps_simple_game (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/mapscript_previews/1.3201_maps_simple_game%20(3).JPG" alt="1.3201_maps_simple_game (3).JPG" width="250"></img>

## Live define overrides

The XML is read once, when Civ4 starts, so trying another value of a setting cost a restart each time. That was tedious for agents and players alike when tuning or auditing the upscaled UI's font sizes, or when turning on one BBAI log category for the stretch of an audit: BBAI's logs are on the heavier side of logging, sometimes several GB, and rarely used.

Changing them live continues our work against restarts, such as the screens that follow a resolution change during play ([KI#123](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123)) and the settings read at each redraw ([KI#128](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128) family).

[`SASLiveDefineOverrides.txt`](/SASLiveDefineOverrides/SASLiveDefineOverrides.txt) overrides settings of the XML while Civ4 runs:

- Edit a line, such as `SAS_UI_FONT_LABEL = 4`, and save. During play it applies within a few seconds; it also applies at a game's start and when the Sevopedia opens a page.
  - Supported text uses a new size on its next redraw or rebuild; some elements, such as the city billboards, still need a restart.
- Delete a line to bring the XML value back.
- The shipped file lists the four font sizes and BBAI's log categories at their XML values, such as logging at 0, so the game is the same out of the box; the XML stays the home of each setting and its default. Those lines win over the XML, even after a restart, so change these settings in the file; `SAS_BBAI_LOG_ON`, which starts the BBAI file, stays in the XML.
- The shipped settings, the font sizes and BBAI's log categories, are ready to edit; adding or removing a setting is a code task, below.
- Which settings can change live is listed in [`SASLiveDefineOverridesAllowed.txt`](/SASLiveDefineOverrides/SASLiveDefineOverridesAllowed.txt), with how each follows a change, and the shipped file has one line for each of them; a line for any other setting is refused, as its code may keep its first value, so it is changed in the XML with a restart ([KI#128.7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128.7)).
  - From the XML, a setting that follows a change and one that keeps its first value look the same, so the list tells them apart without reading the code.
  - Settings that can never change safely during a game, such as masters, startup switches, SASGameRecord and privacy opt-ins, are refused with their reason, listed in [`SASLiveDefineOverridesNoEntry.txt`](/SASLiveDefineOverrides/SASLiveDefineOverridesNoEntry.txt).
- On top of the permanent ones, overrides may have other uses, such as temporarily setting an AI tunable live for fine-tuning or audits, toward its best value, without tedious restarts, then writing the settled value back to the XML.
  - This works for a define whose code reads it at each use, once it is added to the allowed list after checking its readers; the list is read when Civ4 starts, so a newly listed define needs one restart, after which its value changes live as often as wanted.
    - Checking the readers is not straightforward: it means reading the C++ and Python code that uses the define. If unsure, ask someone who knows the code, or an AI agent with access to it, and add it at your own risk. Keep such experiments single-player, and the list entry local, unless it is meant to stay.
- Each applied change, or a refused line, is logged as a `SAS_LIVE_DEFINE_OVERRIDES` row in `PythonDbg.log`; a refused file leaves the values as they were.
- In multiplayer, each computer reads its own file at its own moment, so do not use it for settings that change the game there.
- `SAS_LIVE_DEFINE_OVERRIDES_ON=0` in the XML turns the file off.

[`SASLiveDefineOverridesBridge.py`](/Assets/Python/SASLiveDefineOverridesBridge.py) applies the file, and [`SASCurrentDefines.py`](/Assets/Python/SASCurrentDefines.py) gives Python code the current value. See [KI#128.5](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128.5) for the design and its alternatives.

## SASFastSave

[`SASFastSave.py`](/Assets/Python/SASFastSave.py) can preserve permanent saves at game start, game end and when autoplay stops, reducing the chance of losing a useful game or test result. These are ordinary single-player saves, separate from Civ4's rotating autosaves; SAS defines control which occasions create them.

Their filenames expose the original leader, turn, map context, outcome when applicable, game speed, initial RNG seeds and UTC timestamp, making related saves easier to find. Same-second name collisions receive a numeric suffix instead of overwriting a save.

See the [Main Changes Guide (System - Misc)](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#system---misc) for save settings and filename details.

## Changes from short to int

Values AdvCiv-SAS moved from `short` to `int`, where a 16-bit value wrapped past 32,767 or below -32,768.

### Found value pipeline

Disclaimer: I don't know too much about these, check if accurate.

With the help of GPT-5.2-Codex, we changed in AdvCiv-SAS a common overflow/underflow issue or weakness of `AIFoundValue::evaluate` and related code from `short` to now using `int`.

From what i understand, this should heavily increase reliability, as well as possibly performance since an older version of ChatGPT told me that int may be faster than short and GPT-5.2 Code seemingly said so too from what i understood of its explanation, thanks a lot for help!

Historical testing at the time ran end to end on the then-used 18-civ build, and from T0 to T100 on a SAS48 World Size without any obvious issue, so it looked good to merge (again check if accurate)!

Below is the recap by GPT-5.2-Codex thanks.

>Moved the found‑value pipeline off short and onto int end‑to‑end, and removed the short‑specific overflow clamps in that path. This keeps the logic intact but avoids short wrap/underflow and the extra casts.
>
>Key changes:
>
>- CitySiteEvaluator.h and CitySiteEvaluator.cpp: `CitySiteEvaluator::evaluate*` and `AIFoundValue::evaluate/get` now return `int`; removed the final `(short)` cast and updated the overflow‑risk comment.
>- CvPlayerAI.h and CvPlayerAI.cpp: `AI_foundValue` returns `int`; removed `truncIntCast<short>` in the starting‑plot bump; Python fallback values now stored as `int`.
>- CvPlot.h and CvPlot.cpp: `m_aiFoundValue` storage and `setFoundValue` now use `int`, plus the Python fallback uses `int`.
>- CvArea.h: `m_aiBestFoundValue` storage switched to `int`.
>- StartingPositionIteration.h and StartingPositionIteration.cpp: all found‑value containers and calculations in SPI now use `int`; removed the `safeIntCast<short>` randomization clamp.
>- CvPythonCaller.h and CvPythonCaller.cpp: Python AI_foundValue callback now returns `int` (not short), matching the pipeline.
>
>Important note on saves:
>
>- This does change save format because CvPlot::m_aiFoundValue and CvArea::m_aiBestFoundValue are serialized. Old saves will likely be incompatible or read garbage for found values.

See [commit/e8659a5e4c4afae41306dfc04e8ec62eeb77eb99](https://github.com/wonderingabout/AdvCiv-SAS/commit/e8659a5e4c4afae41306dfc04e8ec62eeb77eb99).

### Building years

Building years are stored as `int` again, as BtS had them before AdvCiv's compact maps narrowed them to `short`. SAS starts in 50000 BC, so a building placed before 32768 BC, such as an Advanced Start Monument, stored a year in the far future and its 1000-year culture doubling never came ([KI#915](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-915)).

### Yield and commerce totals

A city's yield and commerce totals and a player's commerce are `int` too, as BtS had them, where they wrapped past 32,767. The player's research already reached 5,696 per turn in past autoplays, and large maps raise it with the number of cities ([KI#915.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-915.2)).

- The commerce math itself still wraps: the city's modifier product past about 214,748 commerce in one city, other formulas at their own limits, all far above the rates seen in past autoplays (1,250 gold in a city); a fix was tried and set aside, as it had to change every formula, tooltip and preview together for no current need.

Saves made before these changes no longer load. The [numeric range review](/_1_AdvCiv-SAS/Docs/Source_Analysis/numeric_range_review.md), by ChatGPT-5.6-Sol, mapped these limits first; SASPilot reproduced them live, with no XML edit or restart.

## Long Comments Archive

Context: after AI performed measurably better following a DLL refactor, the only other change was moving a very heavy XML comment (UnitAI XML info, not C++), which made it a suspect for the improvement and prompted us to archive long comments out of game files (AdvCiv-SAS 5240; see the [archived 5240 release notes](/_1_AdvCiv-SAS/Docs/changelogs_web/5240.txt)).

To keep files readable, we consolidated long comments into [Long_Comments/](/_1_AdvCiv-SAS/Docs/Long_Comments/). See details in [commit/940d04ce76fddb1671b22608f66a41cfe6233ddb](https://github.com/wonderingabout/AdvCiv-SAS/commit/940d04ce76fddb1671b22608f66a41cfe6233ddb) and [PR#17](https://github.com/wonderingabout/AdvCiv-SAS/pull/17).

Note: we try to balance comment cleanup with keeping concise technical explanations in code when they help maintainers.

## External file access in Civ4 ingame (on Windows)

With the help of ChatGPT-5.2 Thinking, while trying to debug why the "BUG Mod Help" button in the BUG Menu ingame caused a path error in AdvCiv-SAS but not in base AdvCiv, even though path was the same, i have discovered it is possible to access external files ingame in Civ4 (e.g. [BUG Mod Help-ENG.chm](/_0_Legacy/Docs/BUG/BUG%20Mod%20Help-ENG.chm)), and it works successfully.

The current Windows fallback is assembled in [BugHelp.py](/Assets/Python/BUG/BugHelp.py) from the actual loaded mod directory, so renamed mod folders do not require a hard-coded `AdvCiv-SAS` path.

```py
os.path.join(BugPath.getModDir(), "_0_Legacy", "Docs", "BUG", name)
```

For a standard install, this resolves to a path such as `C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS\_0_Legacy\Docs\BUG\BUG Mod Help-ENG.chm`.

This possibly theoretically could be used to open other external files in Civ4 maybe (check if accurate, as i don't know too much about these). See also [KI#87](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-87).

## Python 2.4 compatibility for modding

Note: this section is for modders; players may read it out of curiosity, but nothing here is required to install or play AdvCiv-SAS. Civ4 already includes its own Python 2.4 runtime.

For modders, a separate local Python 2.4 installation lets you check changes in `Assets/Python` and `PrivateMaps` before testing in-game.

See [Modding Resources: local Python 2.4 setup and checks](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#python-24-compatibility-for-modding) for the installer, command and a real syntax-error example.

Note 2: As of now, GitHub also automatically runs our Python 2.4 compile check when relevant commits are pushed or pull requests updated.

## Tooling

### Build

#### DLL build reports

Building through the Visual C++ 2010 Express project keeps the usual `AdvCiv.log` and generates supporting reports beside the DLL in the selected build folder, such as `CvGameCoreDLL/Project/Release/` or `CvGameCoreDLL/Project/Debug-opt/`.

- For example, Release keeps one current pair: `CvGameCoreDLL/Project/Release/AdvCiv.log` for full output, and `CvGameCoreDLL/Project/Release/CvGameCoreDLL.dll.build.json` for full Git/build/debug context, timing/result, diagnostics, temporary-artifact state and DLL hashes.
  - The JSON starts as `RUNNING` and finishes as `SUCCEEDED` or `FAILED`. An interrupted build can leave `RUNNING` behind, so it means no completion was recorded rather than proof that compilation is still active.
  - The JSON keeps one initial source/project file manifest and final details only for changed files, distinguishing content edits from timestamp-only changes. Separate comparisons show changes since the preceding completed build and changes during this attempt. `AdvCiv.log` records summary counts; see the compilation guide below for scope and limitations.
- For an intentional shipped Release DLL update, copy/stage `Assets/CvGameCoreDLL.dll` and its matching full report `Assets/CvGameCoreDLL.dll.build.json` together; keep `AdvCiv.log` locally for detailed investigations. See [CI](/README.md#ci) for the shipping checks.
- Normal build outputs stay local and Git-ignored. We omit automatic timestamped archives and a separate compact JSON to avoid duplicate formats and routine cleanup; save a dated pair manually when needed.
- These external development files have no in-game effect or runtime cost; local test installation still needs only the DLL.

- See:
  - [DLL Compilation Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Compilation.md#persistent-build-reports).
  - [Complete build-output and JSON examples](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Compilation.md#example-build-output).
  - [Main Changes Guide tooling overview](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#tooling).

### Helpers

External development tools for LLM-assisted review and tuning live in [LLM_Helpers](/LLM_Helpers/), mostly Python scripts. Local test programs have their own [tests folder](/tests/README.md).

For example, [`compare_handicap_infos.py`](/LLM_Helpers/balance/compare_handicap_infos.py) compares two explicit `CIV4HandicapInfo.xml` file paths, inside or outside this mod folder, and can generate a stable Markdown example such as [`handicap_infos_compared.md`](/_1_AdvCiv-SAS/Docs/examples/handicap/handicap_infos_compared.md) with changed fields, numeric deltas, percentage deltas, and an embedded TSV matrix.

#### LLM chat transcripts

For handing a discussion to another agent, convert Codex, ChatGPT, or Claude Code conversations to readable TXT. Speaker separators such as `=== USER ===` make it easy to find message boundaries in long exports. See the [Codex and ChatGPT helper](/LLM_Helpers/README.md#codex-and-chatgpt-transcript-helper) and [Claude Code helper](/LLM_Helpers/README.md#claude-code-session-transcript-helper).

### Running Civ4 from the command line

AdvCiv-SAS includes documentation and tools that let local AI/LLM agents, such as Claude Code or Codex, run Civ4 themselves, so they can test a change in game without the user at the keyboard. The instructions ship with the mod, so an agent can learn how from the files alone.

None of it goes through desktop shortcuts or clicks through the main menu and game settings one by one: the runner starts Civ4 from a command line, such as PowerShell, and requests everything through its arguments:

- `/FXSLOAD="<save>"` loads a save.
- A per-run `ini=` settings file sets up a new game (map, size, leaders and so on) and asks for the autoplay.
- `multiple` lets several clients run at once.

The guides:

- [README_Game_Runs.md](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md): launching, autoplay, outcomes, screenshots, parallel runs, and what did not work.
- [README_Multiple_Instances.md](/_1_AdvCiv-SAS/Docs/README_Multiple_Instances.md): running several Civ4 clients on the same Windows computer, including a LAN match.
- [AGENTS.md](/AGENTS.md): the rules agents follow in this repository, such as checking that the user is not playing before starting Civ4.

- [`run_autoplay.py`](/LLM_Helpers/README.md#run_autoplaypy) loads a save, or starts a new game with a chosen map, size, era, difficulty and leaders, then runs AI Auto Play for the requested turns. It reports whether the run completed, stopped early, stalled or crashed, collects the run's logs, saves and a screenshot, and closes Civ4.
- Several Civ4 instances can run at once, each started from a command line with Civ4's `multiple` argument and its own autoplay, for example two runs of the same save to compare a change: each client's Runtime, SASGameRecord, BBAI and assertion files carry its process ID. In tests, two such runs of the same save matched at every RNG and state checkpoint over 100 turns.
- New games with fixed seeds repeat exactly, so a benchmark needs no save.
- [`desktop_windows.py`](/LLM_Helpers/README.md#desktop_windowspy) takes screenshots of the game window, even while other windows such as a video cover it, and clicks in it. An agent can look at the game this way during a run or with `--keep-open` afterward.
- The game never needs the foreground: runs went on, and screenshots captured the window, while other applications such as Chrome, VS Code or File Explorer were in front, so the user can keep doing other things meanwhile.

```bash
python LLM_Helpers/game_runs/run_autoplay.py "C:/path/to/save.CivBeyondSwordSave" --turns 100
python LLM_Helpers/game_runs/run_autoplay.py --new-game --map Pangaea --fixed-seeds --turns 60
```

### Agent tools for Civ4 file formats (e.g., .tga, .dds, .fpk, .nif, .kfm, .kf, .bik, .mp3, .wav)

AI/LLM agents can see PNG and JPG images, but none of Civ4's own formats. These helpers turn them into pictures an agent can look at, so it can check art, models and movies itself; the [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md) explains each one, with commands, limits and how they were built.

These tools were built with Claude code Opus 5.5 and Codex (GPT-6.1-Sol), taking turns; thanks to both!

- Claude code Opus 5.5 started the FPK reader, the still renderer and the image, font and movie helpers, then added other mods' art, galleries, animation curves, team colour and sample regeneration.
- Codex brought the models to life: animation clips and GIFs, leader backgrounds, Civilopedia scenes, bone skinning fixes and religion-scene particles.

**`.tga` game font**: [`gamefont_tga.py`](/LLM_Helpers/README.md#gamefont_tgapy) enlarges the font's glyph rows and moves glyphs between slots; it put the Camel, Peat and Hit Movies glyphs into BonusInfo order.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_gamefont_tga_preview (2).PNG" alt="llm_gamefont_tga_preview (2).PNG" width="250">

**Whole pages as one image**: [`merged_screenshots.py`](/LLM_Helpers/README.md#merged_screenshotspy) scrolls the tech tree, or the Sevopedia's unit or promotion tree, captures each part and joins them in about 20 seconds per page. Merging the tech tree by hand was tedious enough that its image stayed outdated for a long time.

<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.731_sevopedia_unit_tree_merged.jpg" alt="1.731_sevopedia_unit_tree_merged.jpg" width="250">
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.732_sevopedia_promotion_tree_merged.jpg" alt="1.732_sevopedia_promotion_tree_merged.jpg" width="250">

**`.dds` buttons and textures**: [`art_preview.py`](/LLM_Helpers/README.md#art_previewpy) puts art side by side from file paths or XML `<Button>` strings, including cells of BtS's packed button atlases. It chose Peat Works' button among Caveman2Cosmos's peat art.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_peat_works_button_candidates.PNG" alt="llm_peat_works_button_candidates.PNG" width="250">

**`.FPK` archives**: [`fpk_tool.py`](/LLM_Helpers/README.md#fpk_toolpy) lists, reads and extracts the packed art that only PakBuild's and Dragon UnPACKer's windows could open before.

For example, [a listing of SAS's own `BML.fpk`](/_1_AdvCiv-SAS/Docs/examples/fpk/fpk_tool_list_example.txt) and [a folder extracted from it](/_1_AdvCiv-SAS/Docs/examples/fpk/fpk_tool_extract_example/); below, BtS's button atlas read straight from `Art0.FPK`, with the cut cell matching the standalone button.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_fpk_atlas_cell_check.PNG" alt="llm_fpk_atlas_cell_check.PNG" width="250">

**`.nif` models**: [`nif_preview.py`](/LLM_Helpers/README.md#nif_previewpy) draws a model textured and lit, with skinned units posed by their bones, close to NifSkope's view; here NifSkope's Persian Immortal beside two renders.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_nif_preview_vs_nifskope.PNG" alt="llm_nif_preview_vs_nifskope.PNG" width="250">

**`.nif` scenes and `.bik` movies**: religion-founding "movies" are `.nif` scenes, which `nif_preview.py` draws through their own camera at several moments of their animation. Wonder movies are Bink videos, which [`movie_frames.py`](/LLM_Helpers/README.md#movie_framespy) turns into frames with ffmpeg, and their audio into a waveform with loudness figures.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_nif_scene_vs_game_daoism.PNG" alt="llm_nif_scene_vs_game_daoism.PNG" width="250">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_movie_frames_natya_shastra.PNG" alt="llm_movie_frames_natya_shastra.PNG" width="250">

The helper also reads the original Civ IV Great Library wonder movie and Conquest victory movie. The [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#scenes-and-movies) shows how to generate these frame sheets and audio waveforms from your installation.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_movie_frames_great_library.PNG" alt="llm_movie_frames_great_library.PNG" width="400">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_movie_frames_conquest.PNG" alt="llm_movie_frames_conquest.PNG" width="400">

`nif_preview.py` also lists `.kfm` animation events and samples supported `.kf` tracks. Peat Works exposes the campfire visibility switch. The frame sheets show the Llama Kamayuq running, the Houfnice crew moving during a ranged strike, and the original Civ IV Catapult releasing its rock.

The [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#scenes-and-movies) has the commands and rendering limits.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_kf_frames_llama_run.PNG" alt="llm_kf_frames_llama_run.PNG" width="400">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_kf_frames_houfnice_strike.PNG" alt="llm_kf_frames_houfnice_strike.PNG" width="400">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_kf_frames_catapult_strike.PNG" alt="llm_kf_frames_catapult_strike.PNG" width="400">

`nif_preview.py --leader-background` also renders a leaderhead over the backdrop from its art definition. Grace O’Malley uses her lakeside scene, while the original Civ IV Gandhi uses his `NoShaderNIF` over the Taj Mahal. Both portraits show the models in their rest poses. The [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#scenes-and-movies) has both commands.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_nif_leaderhead_grace.png" alt="llm_nif_leaderhead_grace.png" width="230">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_nif_leaderhead_gandhi.png" alt="llm_nif_leaderhead_gandhi.png" width="230">

Their clips play as in the Diplomacy screen: Gandhi joins his hands in greeting, Montezuma raises both arms, and Grace turns toward her raised hand.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_gandhi_greeting.gif" alt="llm_animation_gandhi_greeting.gif" width="180">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_montezuma.gif" alt="llm_animation_montezuma.gif" width="180">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_grace.gif" alt="llm_animation_grace.gif" width="180">

<details>
<summary>Animated previews of leaderheads, units, and movies</summary>

The Llama Kamayuq’s run, and the Catapult and Houfnice ranged strikes, come from the models and their `.kf` clips.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_llama.gif" alt="llm_animation_llama.gif" width="180">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_catapult.gif" alt="llm_animation_catapult.gif" width="180">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_houfnice.gif" alt="llm_animation_houfnice.gif" width="180">

The Persian Immortal uses the Heavy Spearman's idle and strike clips with its own model in the Civilopedia land scene.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_immortal_idle.gif" alt="llm_animation_immortal_idle.gif" width="200">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_immortal.gif" alt="llm_animation_immortal.gif" width="200">

Montezuma turns his head in disagreement, and Grace has her own disagreement clip beside her greeting above.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_montezuma_disagree.gif" alt="llm_animation_montezuma_disagree.gif" width="180">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_grace_disagree.gif" alt="llm_animation_grace_disagree.gif" width="180">

The Daoism and Christianity founding scenes follow their embedded `.nif` cameras and preview the candle flame and glow using the original particle textures.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_daoism.gif" alt="llm_animation_daoism.gif" width="240">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_christianity.gif" alt="llm_animation_christianity.gif" width="240">

The Fish, Whale, and Pig bonuses move inside the original Civilopedia water and grass scenes. The [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#animated-bonuses) shows their commands and a Pig still, along with [Gandhi’s greeting and refusal](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#scenes-and-movies).

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_fish.gif" alt="llm_animation_fish.gif" width="200">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_whale.gif" alt="llm_animation_whale.gif" width="200">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_pig.gif" alt="llm_animation_pig.gif" width="200">

The Bomber uses the Civilopedia sky scene. Its one-second idle clip repeats while the preview camera completes a 36-second sweep. The Houfnice above uses the grass scene for its ranged strike.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_bomber.gif" alt="llm_animation_bomber.gif" width="280">

The Natya Shastra, Great Library, and Conquest victory loops are silent excerpts from `.bik` movies. The [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#scenes-and-movies) shows how to select and render an excerpt.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_natya_shastra.gif" alt="llm_animation_natya_shastra.gif" width="240">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_great_library.gif" alt="llm_animation_great_library.gif" width="240">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_conquest.gif" alt="llm_animation_conquest.gif" width="240">

</details>

`movie_frames.py --audio-only` also draws waveforms from standalone audio. This example shows both stereo channels of the SAS menu track `lofi-song-330550.mp3`.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_audio_waveform_menu_lofi.PNG" alt="llm_audio_waveform_menu_lofi.PNG" width="400">

**Other mods' art**: with `--mod`, `nif_preview.py` renders another installed mod's leader or unit by its `ART_DEF_` name, through [`civ4_assets.py`](/LLM_Helpers/README.md#civ4_assetspy), which looks a file up as the game does: the mod's loose files, then its FPKs, then BtS, Warlords and the original game.

History Rewritten's Alexander comes from its own loose art; Realism Invictus's Apache Raiders combine a model and a musket from two RI FPKs with the original game's Musketman animations.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_mod_hr_alexander_greeting.gif" alt="llm_mod_hr_alexander_greeting.gif" width="180">
<img src="/_1_AdvCiv-SAS/Images/LLM/llm_mod_ri_apache_raiders_idle.gif" alt="llm_mod_ri_apache_raiders_idle.gif" width="180">

[`art_gallery.py`](/LLM_Helpers/README.md#art_gallerypy) renders a mod's leaders or units in bulk onto labelled grid sheets, here the first 20 of CIV Gold's 287 leaders in about 9 seconds. A survey of 59 installed mods found layouts such as art borrowed from another mod's folder, flat `.dds` leaders and broken XML, which the [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#other-mods-art) lists with the commands.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_gallery_civgold_leaders.png" alt="llm_gallery_civgold_leaders.png" width="400">

**Plots**: `nif_preview.py` can also draw a map plot of any terrain, feature and plot type, from the game's own textures and models, with a unit, bonus or improvement standing on the one its XML allows first or on any other chosen.

Here SAS's Marsh, Forest, Flood Plains, Hill and Peak, the Deer on its snowy Tundra forest, and the Llama Kamayuq on desert hills. The [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#plots-terrain-features-and-plot-types) lists what is approximated.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_plot_previews.png" alt="llm_plot_previews.png" width="600">

**All terrains and features**: [`plot_scene.py`](/LLM_Helpers/README.md#plot_scenepy) draws a mod's every terrain, flat and as hills and peak, then every feature on the terrains it allows, as one sheet read from the XML; here SAS's own, and the same command works for any mod.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_plot_terrains.png" alt="llm_plot_terrains.png" width="600">

**Glowing and animated features**: Fallout's light swells and fades over 8 seconds, so `--glow` sets a still's brightness from 0 to 100% and a GIF plays the model's own loop, fitted to a burst of in-game screenshots; the Oasis's water slides over 10 seconds the same way.

Other mods' animated features are found in their models the same way, with no list of names. See [How a plot is drawn](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#how-a-plot-is-drawn).

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_fallout.gif" alt="llm_animation_fallout.gif" width="280"> <img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_oasis.gif" alt="llm_animation_oasis.gif" width="280">

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_plot_fallout.png" alt="llm_plot_fallout.png" width="600">

**Comparing mods**: [`art_search.py`](/LLM_Helpers/README.md#art_searchpy) searches every installed mod for terrains or features whose name matches a pattern and draws them side by side, each on a plot with its own mod's art and labelled with the mod.

Searching for marshes, swamps and wetlands found 35 in 20 mods, from Caveman2Cosmos's swamp, mangrove and peat bog to Sengoku's marsh and Realism Invictus's swamp; when SAS designed its Marsh, that comparison was done by hand from screenshots. See [Searching mods](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#searching-mods).

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_search_marshes.png" alt="llm_search_marshes.png" width="600">

**Buildings**: `nif_preview.py` also draws a building in its Sevopedia scene, on land or on the coast as its XML says, turning at the game's pace. See [Buildings](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#buildings).

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_building_ziggurat.gif" alt="llm_animation_building_ziggurat.gif" width="280"> <img src="/_1_AdvCiv-SAS/Images/LLM/llm_animation_building_drydock.gif" alt="llm_animation_building_drydock.gif" width="280">

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_gallery_sas_ancient_buildings.png" alt="llm_gallery_sas_ancient_buildings.png" width="600">

**Hunting for art**: the same search finds buildings or units across mods, drawing a model that several mods share only once. Here are labs, farms and reactors for a future era.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_search_future_buildings.png" alt="llm_search_future_buildings.png" width="600">

**Units across mods**: a unit stands in its idle pose and scene, with the player colour on its tabard or shield. Here are women units from 11 mods, then Ashes of Erebus's beasts.

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_search_female_units.png" alt="llm_search_female_units.png" width="600">

<img src="/_1_AdvCiv-SAS/Images/LLM/llm_gallery_erebus_beasts.png" alt="llm_gallery_erebus_beasts.png" width="600">

**Videos with sound**: Bink movies and religion-founding scenes can be written as `.mp4` with their sound, whole or as a slice in seconds or percent, to play in VLC or a browser; these copy Firaxis's movies, so they are kept out of the repository. See [Videos with sound](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#videos-with-sound).

[`regenerate_art_samples.py`](/LLM_Helpers/README.md#regenerate_art_samplespy) renders all of these samples again with the current renderer, so none falls behind its fixes, as Grace's still once kept eyes the skinning fix had corrected in her GIFs.

### Manifests of the inherited layers

The game's own files (BtS, Warlords and vanilla Civ4) are not in the repo, because we do not know whether republishing them is allowed, and base AdvCiv's text is only in old Git history.

So a grep of the repo, by you or any agent, cannot tell whether a key such as `TXT_KEY_CIV_KOREA_DESC` (Korea's name, defined only in Warlords text) exists, where it comes from, or what it says; CI and agents without a Civ4 install cannot even look elsewhere.

Small generated TSV manifests stand in for them, holding names, sources and fingerprints but never the content.

They were first made for CI and agents without Civ4, which still need them, but they serve local agents and the user just as well: one grep of the repo answers what would otherwise mean searching the vanilla, Warlords and BtS folders of the install.

They sit together in [`_0_Legacy/Docs/Manifests/`](/_0_Legacy/Docs/Manifests/) ([what each holds](/_0_Legacy/README.md#manifests)). One covers files, and two cover text.

[`inherited_files.tsv`](/_0_Legacy/Docs/Manifests/inherited_files.tsv) lists every Python, XML, C++, `res` and `Config` file the base game and base AdvCiv ship: its path, the layers that ship it, its file events in upstream AdvCiv's history, and any layer keeping it at another path.

Files list sample, as of 2026-11-22:

| path | layers | advcivEvents | otherPaths |
| --- | --- | --- | --- |
| `Assets/Python/pyWB/CvWBPopups.py` | `vanilla` | `-` | `-` |
| `Assets/XML/Buildings/CIV4CityLSystem.xml` | `vanilla,warlords,bts` | `-` | `-` |
| `Assets/XML/Text/Unit Naming Options.xml` | `advciv` | `2010-12-27 593c549b51 added; 2019-06-10 f9630f66c1 renamed from Assets/xml/Text/Unit Naming Options.xml to Assets/XML/Text/Unit Naming Options.xml` | `-` |
| `Assets/res/cursors/Pointer.ani` | `vanilla,bts` | `-` | `vanilla:Assets/res/Cursors/Pointer.ani` |
| `CvGameCoreDLL/UWAIReport.cpp` | `advciv` | `2017-04-16 f6ff6a182f added; 2019-12-02 2c186034b3 renamed from CvGameCoreDLL/WarAndPeaceReport.cpp to CvGameCoreDLL/UWAIReport.cpp` | `-` |

For example, `CvWBPopups` exists only in vanilla's `Assets/Python/pyWB/`, which settled where SAS's WorldBuilder popup comes from. It feeds the [inherited files audit](/_1_AdvCiv-SAS/Docs/Source_Analysis/inherited_files_audit.md): which inherited filenames SAS keeps, and when and why it added, removed or renamed the files.

The two text manifests are in English only, as SAS's text files currently hold English only:

- [`xml_sas_text_inherited_hashes.tsv`](/_0_Legacy/Docs/Manifests/xml_sas_text_inherited_hashes.tsv) has one row per inherited text key: its source (base AdvCiv, else BtS, else Warlords, else vanilla) and a short fingerprint (SHA-256) of its English text. The fingerprint tells whether two texts are identical without containing the text.
- [`xml_sas_text_inherited_names.tsv`](/_0_Legacy/Docs/Manifests/xml_sas_text_inherited_names.tsv) has the readable English names of leaders and civilizations, about 120 rows.

Hash list sample:

| tag | source | sha256 |
| --- | --- | --- |
| `AI_DIPLO_DEMAND_TRIBUTE_POWER_STRONGER_MONTEZUMA_1_CORRECTED` | `warlords` | `f74404b3b9ed2a49` |
| `TXT_KEY_BUILDING_DEFENSE_MOD_ALL_CITIES` | `advciv` | `381dcff65ec1bf4c` |
| `TXT_KEY_CIV_KOREA_DESC` | `warlords` | `4d923eaeab13b7a2` |
| `TXT_KEY_LEADER_LINCOLN` | `bts` | `8d54efb91fed8018` |
| `TXT_KEY_LEADER_TOKUGAWA` | `advciv` | `9fb1187627b9ba5a` |
| `TXT_KEY_TECH_SAILING_QUOTE` | `vanilla` | `6d8560be803cb5c7` |

Names list sample:

| tag | source | name |
| --- | --- | --- |
| `TXT_KEY_CIV_AMERICA_DESC` | `vanilla` | American Empire |
| `TXT_KEY_CIV_AMERICA_SHORT_DESC` | `vanilla` | America |
| `TXT_KEY_CIV_NETHERLANDS_SHORT_DESC` | `bts` | Netherlands |
| `TXT_KEY_LEADER_CHINESE_LEADER` | `vanilla` | Mao Zedong |
| `TXT_KEY_LEADER_LINCOLN` | `bts` | Lincoln |
| `TXT_KEY_LEADER_MANSA_MUSA` | `vanilla` | Mansa Musa |

These are the inherited values. SAS overrides some of them in its own text files, for example America's names (United States of America, United States).

Uses:

- **Searching, by anyone:** grep a key or a filename to see whether the game defines it and in which layer, for example while checking a Civ4 reference in an XML file or which copy of a Python module runs, without searching the Civ4 install.
- **External agents** such as ChatGPT, which get the lists in the light-source ZIP but have no Civ4 install.
- **CI:** [`xml_sas_text_inherited.py`](/.github/workflows/README.md#buildxmlxml_sas_text_inheritedpy) fails when SAS text is identical to the inherited text, [`xml_display_order.py`](/.github/workflows/README.md#buildxmlxml_display_orderpy) keeps the Custom Game lists in name order (see [KI#1073](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1073)), and [`sas_text_references.py`](/.github/workflows/README.md#buildxmlsas_text_referencespy) checks that diplomacy keys exist; [`inherited_files.py`](/.github/workflows/README.md#buildsourceinherited_filespy) fails when SAS starts or stops keeping an inherited filename or importing an inherited Python module without the audit following.

All are plain TSV with one header row. The text manifests are generated from a local Civ4 install with `python .github/workflows/build/xml/xml_sas_text_inherited.py --write --civ4-root "<Civ4 install root>"`; the game files do not change, so they should not need refreshing.

`inherited_files.tsv` also records base AdvCiv, so it is rewritten with `python .github/workflows/build/source/inherited_files.py --write`, on a computer with Civ4, when SAS takes a newer AdvCiv.

### Local tests

Alongside the automated GitHub CI checks, [`tests/`](/tests/README.md) contains local tests for behavior that needs the development machine's platform or tools. These are run deliberately when changing the relevant subsystem; they do not run during gameplay or normal DLL compilation.

The first is a Windows/VC2003 diagnostic writer test: it compiles the actual logging code into a temporary program and checks file sharing, Unicode paths and recovery from simulated write failures. Run it when changing the writer or investigating missing/corrupted output; full DLL compilation and in-game validation remain separate.

### CI

- DLL shipping checks require a changed Release DLL/JSON pair, matching successful build evidence and the `[ci_update_dll]` commit-message marker; a marker without a changed pair also fails.
- C++-used XML define name additions/removals/renames require updated Release build evidence at default-branch integration; value/comment edits and Python-only names are excluded. See [DLL shipping and rebuild checks](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#ci).

GitHub workflow checks live under [`.github/workflows`](/.github/workflows/) and run through GitHub Actions.

Some checks compare SAS with Civ4 files that are not in the repo, the game's text and files. They read the manifests of those layers, which also make them greppable for anyone, so the manifests have their own section: [Manifests of the inherited layers](/README.md#manifests-of-the-inherited-layers).

They catch easy-to-forget build-default problems such as enabled BBAI logging, wrong shared UI font defaults, AI Personality Panel predumped-cache issues, XML-tag references in SAS defines, world-size enum/XML drift, map-script classification drift, opening-music setup issues, launch-guard sentinel drift, unusually large integer SAS define values, etc. They can also be run locally with Python 3; see [`.github/workflows/README.md`](/.github/workflows/README.md).

The blocking checks are grouped by repository, hygiene, documentation, XML, assets, diagnostics, runtime and source concerns, with a separate workflow that runs the helper regression-test suite. Specialized workflows additionally cover Markdown lint, Ruff, real Python 2.4 compilation and AIP predump refresh.

For example, this helped spot [map scripts that were previously unclassified in SAS map-script heaviness defines](https://github.com/wonderingabout/AdvCiv-SAS/actions/runs/27198308080/job/80295526028); they are now listed explicitly for exhaustiveness (more robust; no gameplay change).

The AIP predump refresh bot is a separate tested workflow that refreshes `SevoPediaLeaderCachePredumped.py` outside Civ4 and opens a bot PR only when the generated predump actually changes; [PR#31](https://github.com/wonderingabout/AdvCiv-SAS/pull/31) validated no-op, XML comment-only, numeric XML drift, and Python label/display drift cases.

This notably also **helped spot and fix duplicate text, parent, and child XML keys** found by new GitHub workflow check [text](https://github.com/wonderingabout/AdvCiv-SAS/actions/runs/27332010214/job/80746523894), [parent](https://github.com/wonderingabout/AdvCiv-SAS/actions/runs/27258698041/job/80498936912), and [child](https://github.com/wonderingabout/AdvCiv-SAS/actions/runs/27336768909/job/80762873956) (See [KI#148](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-148), [KI#149](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-149), [KI#150](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-150)).

This also helped spot and fix [suspicious malformed-looking XML tag punctuation](https://github.com/wonderingabout/AdvCiv-SAS/actions/runs/27342682844/job/80783239087) (e.g., `<French>>`, `</English>>`) (see [KI#151](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-151)) and [XML suspicious text chars](https://github.com/wonderingabout/AdvCiv-SAS/actions/runs/27400470104/job/80977135402) (see [KI#152](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-152)).

Also added Dependabot tracking for GitHub Actions versions to help address Node.js runtime deprecation warnings such as `actions/checkout@v4` and `actions/setup-python@v5` still using Node.js 20 (see [dependabot@PR#24](https://github.com/wonderingabout/AdvCiv-SAS/pull/24)). This should reduce manual maintenance and make future action-version updates easier to notice and apply. See [`.github/workflows/README.md`](/.github/workflows/README.md).

The separate GitHub Actions [`python-ruff.yml`](/.github/workflows/python-ruff.yml) workflow shows a full Ruff report and fails on practical critical Python issues.

It helped spot shadowed duplicate callbacks in base Civ4 `Oasis.py` (see [KI#164](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-164)) and a dormant undefined `Point` helper in `RectLayout.py` (see [KI#165](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-165)).

The separate GitHub Actions [`python24-compile.yml`](/.github/workflows/python24-compile.yml) workflow runs `Assets/Python` and `PrivateMaps` through real CPython 2.4 syntax/bytecode compilation using the small Docker image from [`wonderingabout/python-2.4-docker`](https://github.com/wonderingabout/python-2.4-docker). This complements Ruff by checking the old parser Civ4 actually embeds, without trying to launch Civ4 or import engine-only modules.

A [test run confirmed it fails](https://github.com/wonderingabout/AdvCiv-SAS/actions/runs/27897204427) on Python 2.5+ ternary syntax such as `SAS_MAGIC_PY24_COMPILE_BREAK_TEST = 1 if True else 0`.

See [`.github/workflows/README.md`](/.github/workflows/README.md#python-24-compile-workflow). Added with the very nice help of GPT-5.5 (on Codex) and ChatGPT-5.5 thanks a lot.

<img src="/_1_AdvCiv-SAS/Images/tools/1.280_py_2.4_pass_previously.PNG" alt="1.280_py_2.4_pass_previously.PNG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/tools/1.281_break_test_ternary_vs_code.PNG" alt="1.281_break_test_ternary_vs_code.PNG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/tools/1.282_py_2.4_successfully_broken.PNG" alt="1.282_py_2.4_successfully_broken.PNG" width="250"></img>

### Light-source ZIP

The [`make_light_source_zip.py`](/LLM_Helpers/README.md#make_light_source_zippy) helper creates a timestamped compressed source archive for local or external review (e.g., with ChatGPT), avoiding manual file selection and repeated packaging work.

Light-source archives include separate cumulative review patches for committed branch changes and the full tracked working snapshot, including staged/unstaged edits. Both use the same shared ancestor with the detected default branch and filter CRLF/LF and trailing-whitespace noise; see the [snapshot context details](/LLM_Helpers/README.md#make_light_source_zippy).

It also generates a small archive-only `_SNAPSHOT_CONTEXT/` folder containing the tracked Git file manifest, a compact ignored-path tree, a separate repository-state file (branch/HEAD, commit count, locally known upstream/ahead-behind state, tracked short status, and ZIP-selected untracked files), staged and unstaged diffs with line-ending-only noise ignored, and incremental committed history since the newest commit already recorded in the repository's AdvCiv-SAS dev-log file, or other similar data.

The command also prints a compact summary of the current snapshot and includes it as `_SNAPSHOT_CONTEXT/archive_contents_and_context.txt`, identifying current versus default-branch progress, staged/unstaged tracked-file counts and diff paths, selected packaging options and supporting-file status, UTC timestamps, and observed game/IDE/build processes.

This helps reviewers identify the development state behind a snapshot. Timestamped local packaging reports retain progress, final timings/size and failure tracebacks; the ZIP also includes the latest finalized prior report when available. See the [cached-run and full-refresh examples](/LLM_Helpers/README.md#example-of-output-light_source-zip-git-bash).

The [packaging_refresh_example.txt](/_1_AdvCiv-SAS/Docs/examples/light_source/packaging_refresh_example.txt) preserves manually copied Git Bash output, including a slower full-cache refresh.

For branch review, the archive also pairs a cumulative committed/staged/unstaged diff with default-branch reference copies of changed source/configuration/docs files, preserving their original names and repo paths. ZIP-only reviewers can compare baseline and current code directly; exact comparison commits and any omitted reference files are documented inside the snapshot.

The folder is general snapshot context rather than repository content or LLM-specific data; it lets ZIP-only reviewers distinguish tracked, ignored, omitted, and selected-untracked files and inspect recent committed or working-tree changes without bundling `.git`.

It also includes the core useful source/data/docs/helper files, including [LLM_Helpers](/LLM_Helpers/) itself, plus selected screenshot folders useful for UI and rendered `SASGameRecord` map text review: local agentic tools like Codex can inspect screenshots directly, while external/ZIP-only LLMs like ChatGPT can only see them if the archive includes them.

Local test sources and their setup instructions in [`tests/`](/tests/README.md) are included too; running the Windows writer harness still requires the local compiler/SDK.

The `1.291_SASGameRecord_map_text` screenshots are included because an LLM may read the raw text-map characters without reconstructing the visual/geographical layout as easily.

It still leaves out generated or too-heavy files/folders (e.g., as of now no `LLM_Helpers/outputs`, .fpk, .tga, .dll, pycache folders, or broad art assets folder).

For offline source/history review (notably with external LLMs), [LLM_Helpers README.md (make_light_source_zip.py)](/LLM_Helpers/README.md#make_light_source_zippy) can create a compact light-source archive containing the current review-relevant source/docs plus generated Git/repository snapshot context and useful filtered textual diffs across the current HEAD's K-Mod -> pre-SAS AdvCiv -> AdvCiv-SAS branch history (including later upstream AdvCiv commits merged into that branch), without copying `.git` or complete historical source trees.

Note: during development with LLMs, as of now, we do not necessarily generate compact light-source ZIP at each prompt: for example, we may use a command like `git diff --staged --ignore-space-at-eol > "uncommitted_staged_changes_no_eol_$(date +%Y%m%dT%H%M%S).diff"` to give the LLM the difference (staged e.g. using VS Code's UI) since a light-source ZIP, for example during an intermediate implementation/review step, saving on upload costs/time.

The same canonical `LLM_Helpers/context/commit_diffs/` history context is generated locally for Codex/code agents and injected into light-source ZIPs; Git history remains authoritative and the generated mirror is intentionally not tracked.

The tracked-file manifest also records exact current byte sizes, including for tracked binaries intentionally omitted from the light ZIP.

A separate `pending_upstream/` snapshot section exposes fetched but not-yet-merged base AdvCiv release history: exact `MERGE_HEAD` while merging, otherwise a SHA-deduplicated union of locally fetched release-like refs, with topic/experimental refs kept separate and explicit-ref overrides available if upstream naming changes.

Use `--fetch-upstream` when ZIP generation should first run `git fetch upstream --prune`; upstream fetching remains opt-in, independently of the runtime update check. This makes upstream-change and merge-conflict review possible from the ZIP alone without misrepresenting pending commits as current source ancestry.

For an external agent without our Windows Python 2.4, such as web ChatGPT, the ZIP's `_SNAPSHOT_CONTEXT` notes a separately provided Python 2.4 package for the same Civ4 syntax checks; see [External agents](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#external-agents).

Very large/generated/binary/redundant historical payloads are summarized instead of embedded; see [`LLM_Helpers/README.md`](/LLM_Helpers/README.md) for details.

### Repository

- See the [Main Changes Guide's Repository section](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#repository) for Git-ignore and archive conventions; automated repository checks are covered under [CI](/README.md#ci).

## Logging and diagnostics

### Logging inventory

The [README_Logging_Inventory.md](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md) inventories Civ4 and mod logs, their purposes, controls and ownership, with matched Before/After samples of SAS changes and explicit startup/EXE limits.

It also explains files such as `PythonDbg.log` (prints/debug messages), `PythonErr.log` (tracebacks), `PythonErr2.log` (including module-loading output) and `xml.log` (XML loading/errors).

Other examples covered there include:

- `RandLog` and `MessageLog` INI controls, with RNG/message traces such as `MPLog.txt` and AdvCiv's per-player `MPLog<player>.log`.
- [Screen LOG-button exports](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#screen-log-button-exports) from Battles, Changes, Timeline and the Era/Handicap/Game Speed/World Size charts into `PythonDbg.log`, with real examples.
- `ASyncRand.log` for asynchronous RNG, and `OOSLog - <player> - Turn <turn>.log` for game-state comparisons after multiplayer desynchronization.
- `StartingPos.log` for starting-position diagnostics and `IFP_log.txt` / `TSCProfile.log` for profiling.
- BUG Autolog's configurable text/HTML gameplay journal, distinct from error/debug logs.
- `BBAI_*.log`, including Settler diagnostics and the former independent UWAI reports now merged into BBAI, with `UWAIAgent`, `MilitaryAnalyst`, `InvasionGraph`, `ArmamentForecast`, `WarEvaluator` and `WarUtilityAspect` named explicitly.
- SAS-created `SASGameRecord_*.log` gameplay/run records, with a captured gameplay excerpt and a full example.
- `SASAssertions_*.log` for failed internal checks and their handling in assertion-enabled DLLs; see [SASAssertions log](/README.md#sasassertions-log) for unattended diagnostic autoplay and live inspection.
- `SASRuntimeStatus.json` / `SASRuntimeHistory_*.jsonl` for runtime observations, and compiler `AdvCiv.log` / `CvGameCoreDLL.dll.build.json` for build progress/results, linked to their dedicated guides and tracked example captures.

It also traces outputs such as `bull.log` (BULL), `C2C.log` (Caveman2Cosmos) and `MLF.log` (modular XML loading), and marks uncertain cases such as `ResourceAllocation.log`.

### Python and engine diagnostic logs

[`SASPythonLogging.py`](/Assets/Python/SASPythonLogging.py) supplies the shared Python timestamping and structured diagnostic output.

UTC timestamps, readable identities and consistent `record=` fields make Python diagnostic output and DLL-written `xml.log` rows easier to search and correlate.

For example, the same `PythonDbg.log` screen notification becomes identifiable without looking up screen number 99 (reconstructed formats using captured data):

Before:

```log
99 SCREEN TURNED ON
```

After:

```log
2026-10-20T08:16:29.114Z record=SCREEN_TURNED_ON screenId=99 screenType=CvScreenEnums.MAIN_INTERFACE
```

DLL-written `xml.log` rows retain native elapsed timing and add UTC plus fields such as `record=XML_FILE_LOAD phase=END outcome=SUCCEEDED`. The direct C++ Starting Position Iteration notice in `PythonDbg.log` is formatted too; other EXE-written rows keep their original formats.

### SASAssertions log

An assertion is an internal consistency check used in diagnostic DLL builds. Previously, investigating one meant reading or copying its popup, then choosing how to continue; repeated failures could leave autoplay waiting for someone to click Ignore Once each time.

`SASAssertions_*.log` preserves each reached assertion's failed condition, source location and message before handling it, followed by the selected or automatic action. UTC timestamps, assertion numbers and available turn/autoplay/player context let users and AI/LLM agents follow failures as the game runs, including failures during startup.

After GlobalDefines finish loading, `SAS_ASSERT_SILENT_ACTION=1` defaults to automatic Ignore Once. Like SAS's omission of the no-decision "it's your turn" prompt during autoplay, this removes a repeated manual interruption so diagnostic runs can complete unattended while retaining evidence for investigation. Continuing past a failed check does not correct its underlying cause.

- `0` retains manual dialogs; `1` automatically ignores each occurrence once; `2` ignores subsequent occurrences at that assertion site; `3` stops autoplay, or ignores once when autoplay is inactive. Assertions before the policy is available keep the manual dialog.
- Files are created only when an assertion occurs, using `_startup`, `_newN` or `_loadN` context. Assertion numbers continue across files within the same Civ4 process.
- Each file's metadata identifies process/session start, initial handling policy and the loaded DLL. Failure and choice rows carry the effective policy and game context at the failure.
- The log is readable while Civ4 remains open: each row is appended through Windows file sharing and its handle closed. This is a separate writer from BBAI/SASGameRecord's persistent-handle machinery, with no forced physical disk flush.
- Normal Release builds compile these runtime assertions out. In assertion-enabled builds, recording work occurs only on failure; frequently failing checks can generate substantial output. Assertions already suppressed by Ignore Always are not recorded again.

See [README_Logging_Inventory.md (SAS assertion diagnostics)](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#sas-assertion-diagnostics) for coverage, controls, captured rows and writer details.

Full [startup](/_1_AdvCiv-SAS/Docs/examples/assertions/SASAssertions_startup_example.log) and [gameplay](/_1_AdvCiv-SAS/Docs/examples/assertions/SASAssertions_game_example.log) examples from the same process illustrate manual startup handling, automatic continuation and game-over evidence.

### DLL Logging

AdvCiv-SAS has two complementary always-optional gameplay/AI log families, both tunable via SAS defines without DLL edits: BBAI and SASGameRecord. See [README_Main_Changes_Guide.md (Logging)](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#logging).

AI strategy is one example of how the two logs complement each other: BBAI keeps detailed K-Mod decision-point strategy transitions and their trigger values, while SASGameRecord records the final complete active strategy set and exact gameplay-effective start/stop history.

SASGameRecord notably also keeps exact final victory-stage and worst-enemy transitions beside periodic checkpoints, and level-3 attitude-component snapshots explain why each AI relationship has its current value, so broader strategic and diplomatic state changes can be aligned with detailed BBAI reasoning without duplicating its candidate traces. Both strategy logs use the same canonical raw `AIStrategy` names from shared DLL helpers.

Compact evacuation records similarly connect why a city was judged doomed, which units were selected to retreat, and how many actually reached their next movement plot. They distinguish retreat orders from observed movement; detailed AI reasoning remains in BBAI.

Both log families place canonical mod/source context and exact loaded-DLL build/binary provenance immediately after the session lifecycle marker.

The source row records the practical commit-count version when available, exact Git commit, branch/date metadata when known, tracked dirty state/files for a live Git checkout, and a compact fingerprint/byte count of tracked gameplay code/rules/scripts changes relative to `HEAD`.

The shared DLL row separately records the build target, file size, a diagnostic FNV-1a 64-bit fingerprint of the DLL bytes, DLL last-write and PE/linker timestamps, and relevant compile flags, so source/rules edits and the binary actually loaded by Civ4 can be distinguished independently.

For example, a changed C++ diff fingerprint with an unchanged DLL fingerprint exposes a rebuild/copy mistake, while XML/Python edits can legitimately change only the source-diff fingerprint.

With no scoped tracked diff the byte count is `0`; unavailable Git-derived provenance remains explicit instead of being mislabeled as clean. These fingerprints are diagnostic identities, not cryptographic security hashes.

#### Versioning

[`SASSaveStreamFormat.h`](/CvGameCoreDLL/SASSaveStreamFormat.h) centralizes save/replay format markers used by serialization and diagnostics.

AdvCiv-SAS supports showing the current version/commit of the downloaded ZIP from GitHub, as well as in local dev folders cloned from GitHub.

##### If .git does exist (dev)

Civ4 launches hidden commands of roughly this form:

```bash
git.exe -C "...\Mods\AdvCiv-SAS" rev-parse --show-toplevel
git.exe -C "...\Mods\AdvCiv-SAS" show -s --format=%H%n%cI HEAD
git.exe -C "...\Mods\AdvCiv-SAS" rev-parse --abbrev-ref HEAD
git.exe -C "...\Mods\AdvCiv-SAS" rev-parse --is-shallow-repository
git.exe -C "...\Mods\AdvCiv-SAS" rev-list --count HEAD
git.exe -C "...\Mods\AdvCiv-SAS" status --short --untracked-files=no
```

So the answers map almost directly to:

```text
show ... %H       -> 5234f5012d74...
show ... %cI      -> 2026-08-31T13:54:54+02:00
abbrev-ref        -> main
rev-list --count  -> 6356
status --short    -> your 19 modified/staged files
```

How Civ4 starts Git: That's the slightly funny part xd. We're using the normal Windows API:

```cpp
CreateProcessA(...)
```

and the command literally contains:

```cmd
git.exe
```

##### If .git does not exist (regular users or download ZIP from GitHub)

Civ4 does not launch git.exe. The resolver first checks the exported Assets/SASModVersion.txt marker.

In a GitHub/git-archive download, Git has already substituted the archive's exact commit/date and version-describe metadata into that file during ZIP creation. If neither valid exported metadata nor a local .git worktree is available, source resolution stops.

This is important because an ordinary player's extracted mod isn't going to randomly launch Git.

The difficult case was a normal user's downloaded ZIP. GitHub source ZIPs are snapshots and do not include repository history, so inside one there is nothing on disk from which Civ4 could run `rev-list --count HEAD`.

GitHub explicitly says these archives are generated via `git archive` and omit the repository history ([GitHub Docs](https://docs.github.com/en/repositories/working-with-files/using-files/downloading-source-code-archives)).

What solved that was the anchor-tag trick.

We create one permanent tag on a commit whose practical version we already know, for example:

```txt
SAS_VERSION_ANCHOR_6356
    -> 5234f5012d...
```

Then [SASModVersion.txt](/Assets/SASModVersion.txt) contains an archive placeholder using Git's `%(describe:...)` formatter. Git supports that formatter, including restricting the matching tag pattern to our `SAS_VERSION_ANCHOR_*` tags ([Git](https://git-scm.com/docs/pretty-formats)).

Suppose an ordinary user downloads commit 6374. During GitHub's archive generation, the placeholder could become conceptually:

```txt
versionDescribe=SAS_VERSION_ANCHOR_6356-18-gabcdef123
commit=abcdef123...
commitDate=...
```

Git defines that 18 as the number of commits between the anchor and the target commit.

Our resolver parses:

```txt
anchor version = 6356
distance       = 18

6356 + 18 = 6374
```

So we solved the missing-history problem without putting the whole history in the ZIP (note: the archive is commit-specific; the tag is only the fixed numeric reference used to reconstruct that commit's practical version).

Savegames also persist a compact **game source/version history**. A newly created game stores its creation turn, practical version, full commit SHA and coarse dirty state; loading it later under a different version or SHA appends one transition entry.

Dirty state is retained as context but does not by itself manufacture a new revision. If source metadata itself is unavailable, the creation entry keeps honest unknown values rather than inventing provenance.

Full dirty-file lists remain session-log data rather than being serialized into the save. As with other AdvCiv-SAS save-layout changes, older save formats are intentionally unsupported rather than migrated. See [KI#46](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-46) for the original cleanup and [KI#46.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-46.2) for the follow-up.

#### BBAI logging and head example

BBAI logs provide detailed AI-decision diagnostics whose levels can be adjusted without editing/recompiling the DLL: `SAS_BBAI_LOG_ON` in the XML turns them on at startup, and each category's level is set in [`SASLiveDefineOverrides.txt`](/SASLiveDefineOverrides/SASLiveDefineOverrides.txt), even during play.

Also, several BBAI log categories were split into separate levels, making it easier to inspect only the relevant subsystem, such as workers, worker-sea / Work Boats, Settlers, overseas transport logistics, military production, spaceship production, one-copy limited-Project production, building production, war target choice, Great Generals, culture, evacuation, citizen allocation, or found-value scoring.

UWAI Agent, Military Analyst, Invasion Graph, Armament Forecast and War Utility diagnostics also use this shared BBAI stream, with separate XML log-level controls.

For example, these five captured rows show Lincoln evaluating war against team 13: war utility is -43, peace utility is -5, giving a final difference of -38. They describe a hypothetical comparison, not a declaration of war.

Selected unchanged rows from `BBAI_20261018T080928Z_load1.log` (intervening rows omitted):

```log
UWAI_WAR_EVALUATION_BEGIN turn=21 agentTeam=2 targetTeam=13 proposedPlan=WARPLAN_LIMITED naval=0 currentPlan=NO_WARPLAN consideringPeace=0 prepTurns=8 immediateDoW=0 ignoreDistraction=0 agentHuman=0 targetHuman=0
UWAI_WAR_EVALUATION_AGENT_MEMBER turn=21 agentTeam=2 player=2 name=Lincoln
UWAI_WAR_SCENARIO_TOTAL turn=21 agentTeam=2 targetTeam=13 scenario=WAR utility=-43
UWAI_WAR_SCENARIO_TOTAL turn=21 agentTeam=2 targetTeam=13 scenario=PEACE utility=-5
UWAI_WAR_UTILITY_FINAL turn=21 agentTeam=2 targetTeam=13 warUtility=-43 peaceUtility=-5 finalUtility=-38
```

Identity rows place the stable `processUtc` for one Civ4 launch before plain `utc`; the row type identifies that second timestamp as a new-game, save-load or individual snapshot observation. Timestamped filename counters such as `new1` and `load2` preserve game order within the process.

`dirty` is tri-state: `-1` means unavailable because there is no inspectable Git worktree (for example an extracted GitHub ZIP), `0` means Git verified the tracked tree clean, and `1` means tracked local edits were found.

Brief header preview (selected fields from the October 9, 2026 capture):

```log
BBAI_SAVE_LOADED processUtc=20261009T160524Z utc=20261009T160535Z turn=0 activeCivilization=CIVILIZATION_INCA
```

See the [full BBAI header and its context](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#bbai-session-header-example), or [README_Main_Changes_Guide.md (BBAI log)](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#bbai-log).

#### SASGameRecord log

The DLL recorder is implemented in [`SASGameRecordLog.cpp`](/CvGameCoreDLL/SASGameRecordLog.cpp) with its interface in [`SASGameRecordLog.h`](/CvGameCoreDLL/SASGameRecordLog.h).

Its Python bridge uses [`SASGameRecordConfig.py`](/Assets/Python/SASGameRecordConfig.py) for cached logging gates, [`SASGameRecordSettings.py`](/Assets/Python/SASGameRecordSettings.py) for configuration snapshots and changes, and [`SASGameRecordActions.py`](/Assets/Python/SASGameRecordActions.py) for player-action records.

`SASGameRecord_*.log` is a separate compact game record for autoplay, AI-strength, and cheap wall-clock performance review. It records broadly, yet in a detailed but also compact/efficient format most of what happens in a game.

It currently acts like a game's black box: unlike BBAI's heavier logs, turned on by category for an audit, it is meant to be switched on and left on, so a run that turns out interesting already has its record.

For documentation, see notably also:

- Feature overview: [README_Main_Changes_Guide.md (SASGameRecord log)](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#sasgamerecord-log).
- Recorder revision history: [revisions/SASGameRecord.md](/_1_AdvCiv-SAS/Docs/revisions/SASGameRecord.md).

For examples and coverage details:

- Full example:
  - [SASGameRecord_example.log)](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/SASGameRecord_example.log) or same file in ([raw text (raw.githubusercontent.com)](https://raw.githubusercontent.com/wonderingabout/AdvCiv-SAS/refs/heads/main/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/SASGameRecord_example.log)).

These plain-text records can be read in a text editor, analyzed with scripts, or shared with an external LLM such as ChatGPT for review without repository access. Sharing them can also reduce the time a local coding agent spends analyzing logs.

As for the records themselves, their rows show what happened during play rather than only reporting settings. For example, these five captured rows record research discoveries and a Great Engineer hurrying the Statue of Zeus at Constantinople, followed by its completion.

Selected unchanged rows from `SASGameRecord_20261019T160718Z_load1.log`, turn 75 (intervening rows omitted):

```log
GAME_RECORD_ACTION seq=13446 turn=75 type=TECH_ACQUIRED player=0 team=0 tech=TECH_POLYTHEISM source=RESEARCH enablesTechTrading=0 enablesGoldTrading=0
GAME_RECORD_ACTION seq=13447 turn=75 type=GREAT_PERSON_USED use=HURRY_BUILDING player=1 unitId=139274 unit=UNIT_GREAT_ENGINEER cityId=8192 city="Constantinople" building=BUILDING_STATUE_OF_ZEUS production=200
GAME_RECORD_ACTION seq=13450 turn=75 type=TECH_ACQUIRED player=1 team=1 tech=TECH_CALENDAR source=RESEARCH enablesTechTrading=0 enablesGoldTrading=0
GAME_RECORD_ACTION seq=13451 turn=75 type=BUILDING_COMPLETED player=1 cityId=8192 city="Constantinople" building=BUILDING_STATUE_OF_ZEUS productionNeeded=200 rawModifiedOverflow=6 unmodifiedOverflow=6 keptOverflow=6 lostProduction=0 unusedOverflowCapacity=28 overflowGold=0
GAME_RECORD_ACTION seq=13452 turn=75 type=WONDER_BUILT player=1 cityId=8192 city="Constantinople" building=BUILDING_STATUE_OF_ZEUS
```

Thus, the `SASGameRecord` log can be used for various purposes, not just AI auditing or analysis/review.

For example, its data can help explain why a specific leader/civ/player/team did well in this game, and help ascertain or determine if it was because the initial map location was advantageous, or if it took good diplomatic/economy/military decisions, if players in the game snowballed or if they were caught up or punished by other players, for example.

It may also help the human player ask LLMs (or whichever tool/assistant they use to review the `SASGameRecord`) what they did wrong or for detailed strategic/tactical analysis. Because the record currently contains spoilers, this should preferably be done after the game is finished.

Or the data in the `SASGameRecord` log can also help analyze whether the XML balance is fair: for example some leaders like Isabella (Spain) produce their civ-specific building (as of now Lonja (Market)) late game at ~T200 but it seems still useful, however Joao (Portugal) and Willem (Netherlands) almost never produced their old naval civ-specific buildings even on coastal cities, which helped assess these buildings were too weak and replace them with fairer, broader, and thus stronger for them land-based buildings (plus other effects as well as part of the rework to see what may fit/suit this civ/leader) better.

The `SASGameRecord` log is therefore a broad logging tool, not just an AI sniping/logger.

Among the other fields it logs, the `SASGameRecord` log notably gives high-level context, notably initial map/landmass geography and bonus/yield context, economy, expansion, city and battle history, synthetic whole-war outcomes, autoplay start/end, player appearance/elimination, run status, worked plots, unit composition including `UnitCombat` shares, Barbarian cities and pressure, diplomacy, exploration, environmental and map changes, project-victory progress, compact air/missile/nuclear posture, per-city air-base capacity and city-defense state, synthetic city-bombard sequences, and detailed Barbarian positions/combat and air-strike/interception/plot-bomb actions at level 3.

SASGameRecord notably also records the realized Civ4 random-event (`EventTrigger` / `EventInfo`) lifecycle: delivered triggers, the EventInfo actually selected by an AI or human, concrete target validity, accepted/rejected replies, meaningful quest/event expiry, and variable realized results such as gold, technology progress, pillaging, free units and follow-up events.

Level 3 can notably also preserve the active player's current Foreign-Advisor-style trade market: pairwise resource/technology offerability, refusal/mechanical reasons, extra gold/GPT capacity, optional resource GPT quotes, and optional recipient-side AI technology trade values. This is useful on its own and also helps an LLM interpret detailed BBAI decision traces.

Level 3 also records compact reproducibility checkpoints for Civ4's authoritative map and synchronized RNG streams. Per-turn and rare lifecycle boundaries retain stream states, call/seed-set counts, and ordered fingerprints—including RNG advances that have no RandLog message—without emitting one row per roll; async/UI and temporary local RNG objects are deliberately excluded.

One particularly useful role is deterministic run comparison. Because SASGameRecord preserves exact source/DLL provenance, ordered event history, CORE state fingerprints and authoritative RNG checkpoints, controlled runs can identify the first real divergence or, just as importantly, confirm that no divergence occurred through a specific event.

For example, [Fix found during SASGameRecord revision 112: inherited AdvCiv AI deal-cancellation memory direction](https://github.com/wonderingabout/AdvCiv-SAS/commit/003b9edd1fea0afa75b45846467ce7e8307c498b) ([KI#605.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-605.2)) showed that corrected diplomacy memory was the first state difference on turn 98 while the synchronized RNG remained identical through turn 101 before downstream history diverged on turn 102.

The later [Fix runtime-rediscovered crash, originally album-found Base AdvCiv CvCity::kill UAFs](https://github.com/wonderingabout/AdvCiv-SAS/commit/c7fc9338f8612fea06b48b7fed8fb89254ec12e0) ([KI#895](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-895) / [KI#896](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-896)) `CvCity::kill` crash repair provides the complementary case: matching CORE/RNG provenance and event history confirmed that the fixed run had not diverged through the exact former capital-capture crash path before continuing safely afterward.

Free-text values such as city, player, leader, civ, map-script, and log-file names are quoted and escaped so names with spaces remain parser-friendly. It is currently an all-player diagnostic record and can contain spoilers, so it is not a spoiler-free player-advice export.

The record includes the same canonical mod/source and exact loaded-DLL identity as BBAI, including the practical version/commit when resolvable and the build target/binary fingerprint.

It notably also fingerprints the actual `Civ4BeyondSword.exe` and can notably record privacy-tiered runtime/install context such as Windows build/update or Wine/Proton state, process/native architecture and coarse storefront identity.

For example, batch opening reviews can use [`summarize_first_city_scouting.py`](/LLM_Helpers/README.md#summarize_first_city_scoutingpy) to flag repeated initial Settler scouting movement and compare founding outcomes; see the [captured USA/Korea example](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/first_city_scouting_summary_example.txt).

For stronger LLM analysis, also provide the AdvCiv-SAS light source ZIP from [`make_light_source_zip.py`](/LLM_Helpers/README.md#make_light_source_zippy) when possible: the log identifies the source state, while the compact ZIP supplies the corresponding source, XML/data, docs, helper context, and full `SASGameRecord` examples an LLM can actually inspect.

Maps are recorded as text art which should help LLM visualization and reasoning/review as well as provide a record viewable even outside Civ4.

Initial context includes small and medium geography overviews before the full multi-layer pictures; when the bounded full preview resamples a large map, an optional native geography picture also preserves one logical cell per real plot and explicit coordinate extents.

<img src="/_1_AdvCiv-SAS/Images/diagnostics/1.291_SASGameRecord_map_text (1).PNG" alt="1.291_SASGameRecord_map_text (1).PNG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/diagnostics/1.291_SASGameRecord_map_text (2).PNG" alt="1.291_SASGameRecord_map_text (2).PNG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/diagnostics/1.291_SASGameRecord_map_text (3).PNG" alt="1.291_SASGameRecord_map_text (3).PNG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/diagnostics/1.291_SASGameRecord_map_text (4).PNG" alt="1.291_SASGameRecord_map_text (4).PNG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/diagnostics/1.291_SASGameRecord_map_text (5).PNG" alt="1.291_SASGameRecord_map_text (5).PNG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/diagnostics/1.291_SASGameRecord_map_text (6).PNG" alt="1.291_SASGameRecord_map_text (6).PNG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/diagnostics/1.291_SASGameRecord_map_text (7).PNG" alt="1.291_SASGameRecord_map_text (7).PNG" width="250"></img>

Brief header preview (selected fields from the same October 9, 2026 capture):

```log
GAME_RECORD_SAVE_LOADED seq=1 processUtc=20261009T160524Z utc=20261009T160535Z turn=0 activeCivilization=CIVILIZATION_INCA
```

See the [full SASGameRecord header and its context](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#sasgamerecord-session-header-example); the inventory also includes a [30-row gameplay excerpt](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#sasgamerecord-gameplay-example).

<img src="/_1_AdvCiv-SAS/Images/diagnostics/1.290_SASGameRecord_log_vs_code.PNG" alt="1.290_SASGameRecord_log_vs_code.PNG" width="250"></img>

When sending this file or other logs to external/web LLMs such as ChatGPT, ZIP them first for a smaller upload and, currently, a substantially faster one; uploading raw `.log` files can hang or take much longer.

#### Live log inspection during gameplay

Enabled SASGameRecord and BBAI logs submit each completed row to Windows immediately through shared file handles, so players and local agents can inspect or copy output while the game continues. This makes early-game analysis available during long autoplay runs, without waiting for the run to finish or restarting Civ4 to release its logs.

A shared DLL-owned writer replaces Civ4's EXE logger, which exposes no flush operation; persistent handles avoid repeated open/close work, while Windows handles normal disk caching. Files keep their existing names and user `Logs` location, including `CvAltRoot`; these two logs follow their SAS defines independently of the INI's `LoggingEnabled` setting.

This shared flushing covers SASGameRecord and BBAI; other Civ4/Python logs use separate writers. For example, BUG Autolog already closes its file after each `writeLog` call, while EXE-owned logs such as PythonDbg/PythonErr are outside this writer's control.

Readers can briefly encounter a write in progress; retry an incomplete trailing row. Successful rows are handed to Windows promptly to preserve crash-tail evidence; unresolved-path or failed-write buffers and unfinished writes can still be lost on a process crash, and power/system failure has no durability guarantee. Logging remains optional.

The local Debug-opt comparisons support the expected benefit of reducing output overhead when diagnostics produce large volumes of text: two different SAS48 games with Found, Settler and all UWAI categories at maximum detail took roughly 40% less autoplay time, producing about 1.8–2.1 GB of BBAI output each.

With lighter logging, the measured difference was small: a Huge-map, 251-turn SASGameRecord-only run differed by less than 1%, within possible run-to-run variation. The useful takeaway is lower overhead under heavy logging; these tests do not isolate map size as the cause or measure performance with logging disabled.

The live-access tests also succeeded: BBAI and SASGameRecord were readable as they grew during stress autoplay, and completed output remained readable with Civ4 still open. These observations also succeeded with the old logger in the control runs.

The [measurement report](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Flushing_Comparison.md) preserves exact timings, settings, output sizes and read/focus conditions, including successful live reads with the old logger and the second stress pair's focus mismatch.

This opens up the door to further future interactive change possibilities; for example, making changes and observing their effect live, possibly.

### Runtime status and history

Runtime observations are collected by [`SASRuntimeStatus.cpp`](/CvGameCoreDLL/SASRuntimeStatus.cpp), with named observation reasons in [`SASRuntimeStatusReasons.h`](/CvGameCoreDLL/SASRuntimeStatusReasons.h).

Paths beginning with `Logs/` below are relative to Civ4's user folder (normally `Documents/My Games/beyond the sword`); `*` represents the process-specific timestamp/ID suffix. `Logs/SASRuntimeStatus.json` holds the current state of whichever client wrote last, `Logs/SASRuntimeStatus_*.json` holds each process's own, and `Logs/SASRuntimeHistory_*.jsonl` retains timed transitions.

When runtime diagnostics are enabled, [`SASRuntimeExitObserver.ps1`](/Assets/SASRuntimeExitObserver.ps1) waits outside Civ4 and records its final exit code/time, helping distinguish a stopped process from a stale `RUNNING` snapshot after a crash.

The hidden watcher runs without administrator rights. Its separate `Logs/SASRuntimeExit_*.json` survives an interrupted current-status rewrite; exit evidence does not establish the crash cause.

The same companion can record a recognized Microsoft Visual C++ runtime-error or Civ4 crash-dump dialog before Civ4 exits, distinguishing a visible failure from an ordinary live process. [`SASRuntimeDialogObserver.cs`](/Assets/SASRuntimeDialogObserver.cs) supplies the event-driven window listener, compiled by PowerShell on startup rather than by the game DLL build.

[`SASRuntimeSourceObserver.ps1`](/Assets/SASRuntimeSourceObserver.ps1) records mod-source/configuration disk-change bursts separately, with observed times, paths and final file fingerprints. It requires both runtime diagnostics and `SAS_RUNTIME_SOURCE_WATCH_ON=1`; source watching is off by default and does not make live edits safe. Windows filesystem notifications avoid repeated tree scans; enabled observation still adds an external process and event/hash work. The external observers use [`SASRuntimeObserverEnvironment.ps1`](/Assets/SASRuntimeObserverEnvironment.ps1) to record their actual host versions instead of relying on a fixed documentation table.

Source-watcher output is `Logs/SASRuntimeSourceWatch_*.json` for health and `Logs/SASRuntimeSourceChanges_*.jsonl` for observed edits; see the [source-file samples](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#live-source-edit-observation).

Optional screenshot observation uses [`SASRuntimeScreenshotObserver.ps1`](/Assets/SASRuntimeScreenshotObserver.ps1) to record files appearing in Civ4's `ScreenShots` folder, with file metadata and available Runtime context.

Its output is `Logs/SASRuntimeScreenshotWatch_*.json` for health and `Logs/SASRuntimeScreenshots_*.jsonl` for observed captures.

It records observed files rather than assuming a screenshot keypress succeeded; see the [Logging Inventory's screenshot section](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#screenshot-file-observation) for controls and sample output.

**Startup note:** around the watcher's introduction, the user noticed a brief flicker/pause after the XML loading bar disappeared and before the main menu appeared. Watcher startup/C# compilation could contribute, but the cause was not established.

With `SAS_RUNTIME_STATUS_ON=0`, the watcher does not start and its startup cost is absent; that does not rule out other causes of a pause. See the [Logging Inventory](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#runtime-status-and-history) for details.

Complete status/exit JSON and a history excerpt are shown in the [Logging Inventory](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#runtime-status-and-history); the [full runtime history example](/_1_AdvCiv-SAS/Docs/examples/runtime_status/SASRuntimeHistory_example.jsonl) retains a richer earlier run with additional game/load/autoplay transitions; the inventory also includes newer popup, WorldBuilder and crash-exit excerpts.

## LLM-assisted source analysis

### Light-source analysis

The compact [light-source ZIP](/README.md#light-source-zip) lets external LLMs review the current source, supporting docs/data, repository state and selected historical context without the full installation or `.git` directory.

Current AdvCiv-SAS source and Git remain authoritative. The [comparison-source guide](/_1_AdvCiv-SAS/Docs/Source_Analysis/README.md#comparison-sources) explains when to consult local references such as Base AdvCiv, K-Mod, Better BTS AI and Civ4CE.

### Searchable commit diffs

The light-source ZIP prompted the original patch export for external review. The same corpus also lives locally under `LLM_Helpers/context/commit_diffs/`, where Codex, other agents and developers can grep what changed in the code, even when the commit message never names the function, define or log field you are looking for.

Use `INDEX.txt` to find a commit's patch and `PATH_HISTORY_INDEX.txt` to narrow the search to revisions touching a file.

Generate or refresh it from Git with `python LLM_Helpers/packaging/refresh_commit_diffs.py` whenever you need it locally. Git ignores the generated files because they can be regenerated from history and the corpus grows as commits are added. [Generation instructions](/LLM_Helpers/README.md#refresh_commit_diffspy)

### Historical source archaeology

The completed commit-oriented investigation follows Civ4 BtS -> K-Mod -> AdvCiv -> AdvCiv-SAS changes through their actual diffs and lineage to find surviving inherited defects and SAS regressions. See the [historical archaeology tracker](/_1_AdvCiv-SAS/Docs/Source_Analysis/historical_source_archaeology.txt).

### C++ File Audit Album

The [C++ File Audit Album](/_1_AdvCiv-SAS/Docs/Source_Analysis/cpp_file_audit_album.txt) preserves file-level and cross-file findings, including clean-file reviews and false positives. See the [specialized source-analysis documentation](/_1_AdvCiv-SAS/Docs/Source_Analysis/README.md#current-tree-audit-albums) for its scope and status.

### Focused source and data reviews

[`global_define_name_length_review.md`](/_1_AdvCiv-SAS/Docs/Source_Analysis/global_define_name_length_review.md) documents the completed SAS GlobalDefine naming cleanup against the direct AdvCiv scale, distinguishes the 42-byte desired maximum from loader safety, and records lookup, caching and save implications.

## Known issues that may be fixed or not fixed in base AdvCiv or Civ4

See the [README_Known_Issues.md](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md).

Note: this also includes fixes/fixed issues as well for those of these we solved.

Note 2: some issues are not listed in this known_issues_in_base_advciv, for such please see also the [README_Main_Changes_Guide.md](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md). If not there, there may be some extra info in [Modding_Resources/README.md](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md) as well although it should be more technical and with some caveats there.

Note 3: some features added such fields that were previously missing in Sevopedia are technically also considered fixes i would say and sometimes mentioned in the documentation as such, for example in [README_Sevopedia_Reworks.md](/_1_AdvCiv-SAS/Docs/README_Sevopedia_Reworks.md) or other documentation about "Cannot be traded" fields that are now also in tech advisor, or these other related docs for fields we added in the DLL such as the missing BBAI getters (victory weights) in the DLL (to access them in Sevopedia leader py file), or getCityRefuseAttitudeThreshold newly added in advciv but not exposed in python.

Note 4: not all issues are bugs per se, sometimes simply issues with how things are set up or such. For example, recent logs measured parallel Debug-opt compilation at about `25` seconds versus about `1` minute `46` seconds for sequential Release.

Saving about `81` seconds is marginal beside the usual `10+` minute autoplay, while the sustained CPU load audibly drove the fan to full speed and became burdensome when compiling many or dozens of DLLs per day. To fix this, Debug-opt now uses the same lower-CPU sequential `nmake` build path as Release to avoid needlessly stressing the hardware.

See the [Main Changes Guide](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#codeperformance-optimizations) and [KI#38.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-38.3).

## "Temporary" crashes

I don't know too much about crashes or how to debug them, so there may be better ways than what i explain below.

Around [KI#475.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-475.2) and [KI#475.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-475.3), i started using `Debug-opt` builds instead of only `Release` ones.

- A `Debug-opt` build writes its matching `.pdb` into its `temp_files` folder. Keeping that folder, instead of deleting it as i did for `Release` builds, let WinDbg show real crash traces from a crash dump (since 2026-11-11 the build wrapper refuses to build over any leftover folder, so keeping it is safe); see [Retained Debug-opt crash symbols](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Compilation.md#retained-debug-opt-crash-symbols).
- To get a crash dump in the first place, see [how to enable .dmp files](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#how-to-enable-dmp-files-so-for-some-crashes-that-dont-immediately-exit-you-get-a-splash-screen-whatever-it-is-called-and-can-dmp-and-see-turn-at-crash).
- To read a dump, attach a debugger to a running game, and why breakpoints end the Steam game, see the [DLL Debugging Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md) (since 2026-11-18).

Earlier crash fixes were made without such traces, so their real cause was never confirmed, and some had side effects.

- For example, the tentative [KI#103](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-103) fix hid the red no-production circle in the city bar of human cities whose production had finished; see [KI#136](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-136).
- I have therefore retired those tentative crash fixes and restored the base AdvCiv code; [KI#136](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-136) lists them. If one of these crashes happens again, a `Debug-opt` trace should let us find and fix its real cause.

If you are struggling with a crash, more expert advice may help; as of now, LLMs help me a lot with debugging and fixing them, thanks a lot.

Note: even outside crashes, a save file from just 1 turn before sometimes failed to reproduce an autoplay outcome (for example, iirc, a doomed-city evacuation). A save file at least 2 turns before the behavior seems preferable, as long as it still reproduces the issue.

## Not supported in AdvCiv-SAS

Non-exhaustive list below:

- non-English translations: New or changed content in AdvCiv-SAS ships with English text only. This is because it is too tedious to translate them all, plus i'm fine with English being the only language in the game. If your game language isn’t English, those entries will still appear (in English).
- Scenarios: "Play a Scenario" and "Custom Scenario" in the main menu show some scenario files that predate AdvCiv-SAS. The six inherited bonus machine IDs that SAS had renamed were restored on 2026-11-04 to improve map-script and scenario interoperability.
  - AdvCiv-SAS still makes many other structural changes (for example adding `BONUS_CAMEL`, technologies, civilizations, units and buildings), so pre-AdvCiv-SAS scenarios are not generally supported.
  - Also, we cannot just grey in the main menu (via `NoCustomScenario = 1` in [AdvCiv-SAS.ini](/AdvCiv-SAS.ini)) these play modes in case player add AdvCiv-SAS compatible scenarios that they would be unable to then play; plus this does not fix "Play a Scenario", only "Custom Scenarios", so preferred to just document it as an all around much better and simpler solution.
- CustomDomAdv, which according to the txt inside it seems to relate to "only settings for the mod components Advanced Unit Naming and Customizable Domestic Advisor (both disabled by default through the BUG menu)" (see [/Settings/About%20this%20folder.txt](/Settings/About%20this%20folder.txt)).
  - Since i don't use it, and is similarly like the translations a bit if not lot tedious or complicated to maintain furthermore, then i am not supporting it in AdvCiv-SAS.
  - May be updated every while or inconsistently but expect it to be unsupported.
- concepts being updated in their content: see [README.md#concepts-as-of-now-in-the-outdated-sevopedia-category](/README.md#concepts-as-of-now-in-the-outdated-sevopedia-category).
- savegame compatibility.
  - Anytime an asset is added or removed in the game (e.g. adding a tech, removing a unit or building or other), it should be expected that previous savegames are NOT compatible.
  - Same with any DLL recompile.
  - They may luckily or sometimes somehow work, but as a rule expect that generally they don't, and i will not support old save files, if you want to continue playing on them, use the previous version (see [/README.md#version-number](/README.md#version-number) for info about how we choose version number in advciv-sas) of this mod you were using.
  - E.g. if AdvCiv-SAS version 4946 worked, and then version 4947 broke compatibility in one way or an other, play it with this version instead.
  - I have decided to do so as it's beyond way too tedious and i'm really not sure it's worth preserving compatibility considering the code mess it creates xd.
  - Also i don't know how so i'd rather not, but hopefully keep playing on the old version (same version that you used to create this save file) should be fine or not too bad.
  - Note: XML changes such as increasing the cost of this unit or changing the bonus needed in the xml for this building or such should generally if not always be fine, at least seems so to me, but i don't know too much about these, check if accurate.
  - See [KI#46](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-46) for the original cleanup and [KI#46.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-46.2) for the follow-up.
- the old K-Mod Aggressive AI (Legacy): we may ship a fix/tweak/change or change here and there or not, and they may work but we as of now don't support them (we don't use or value it since we use UWAI so no need to bother supporting it).
- Legacy Civilopedia: AdvCiv-SAS supports Sevopedia, which is enabled by default. The older Civilopedia option remains in the inherited code but has not been validated in this work; it may function partly and omit SAS information, including Sevopedia-only categories such as Music, Votes and Event Triggers.
- BUG's **Raw Yields view** of the city screen (off by default, BUG's Show Raw Yields option): its table keeps BUG's small font and its Food, Production and Commerce buttons sit over its first row, so they cannot be clicked; known and left as is, as SAS's own panels cover the city's yields ([KI#1113.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1113.2)). Its figures are fixed ([KI#1113](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1113)).
- BUG Military Advisor [CvBUGMilitaryAdvisor.py](/Assets/Python/Screens/CvBUGMilitaryAdvisor.py) and BUG Custom Domestic Advisor [CvCustomizableDomesticAdvisor.py](/Assets/Python/Screens/CvCustomizableDomesticAdvisor.py) (in particular about the Custom Domestic Advisor it is lacking the Finance Tab that the AdvCiv-SAS equivalent as of now has); see also [KI#123](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123)): we may ship a fix/tweak/change or change here and there or not, and they may work but we as of now don't support them (we have SAS-specific equivalent or clearly better alternative advisors so no need to bother supporting them).
- **Resolutions below 1920 x 1080**: these are old resolutions, too small for the information many SAS screens show, to name just two, the AI Personality Panel's wide table of leaders' AI values and the Military Advisor's Battles tab with its many columns; and I don't play at them myself.
  - The screens are laid out dynamically, from the window size and the text size, so they may happen to work, or work well enough, on a smaller window, but this is unsupported, whatever the result looks like.
- **Rare tight spots with the largest text, font 4, at 1920 x 1080**: font 4 is meant for larger resolutions, such as 2560 x 1440, and is rarely needed at 1080p, so some tight or overlooked spots may not display as intended there.
  - It still mostly works: the Foreign Advisor's Glance tab and the Sevopedia's leader pages fit, and the AI Personality Panel's EXPAND then also covers the Sevopedia's lists to fit ([KI#1126](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1126)).
- **Rise and Fall**, AdvCiv's single-player game option where the human player plays a civilization per chapter: the inherited code stays, so it may work, but it is not tested and later changes are not checked against it, so they may break it.
  - The user does not currently play with it and does not intend to support it much in SAS, if at all (2026-11-29); SASPilot likewise has no command for its Victory screen score tab.
- **The Steam version of the game**, from 2026-12-02: development moved to the GOG version then, so the Steam one is no longer tested. It is likely to still work, as it did until then, but a Steam-only issue may go unnoticed; see the [Quick Install Guide](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#install-civilization-4-beyond-the-sword-skip-if-already-done) for why GOG.
- **Multiplayer gameplay** is unsupported and may have issues. The [two-client LAN walkthrough](/_1_AdvCiv-SAS/Docs/README_Multiple_Instances.md) shows how we adapted the base AdvCiv instructions to run two Steam clients on the same Windows computer and join the same LAN game.
- Base AdvCiv previous behaviour and now an issue in AdvCiv-SAS of trying to support reading mod (e.g., AdvCiv/AdvCiv-SAS) replay/Hall of Fame data in unmodded BTS, or unmodded BTS replay/Hall of Fame data in the mod (e.g., AdvCiv/AdvCiv-SAS): AdvCiv-SAS changes raw XML ids for game speeds, world sizes, handicaps, and other modded data; we also do not want AdvCiv-SAS data to tediously and needlessly be supported in unmodded BTS or vice-versa (launch from AdvCiv-SAS or unmodded BTS depending on data rather than make them tediously/needlessly vanilla BtS-compatible).
  - This does not affect normal saves or gameplay.
  - See also [KI#166](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-166).

### Deprecated references

The [Deprecated reference index](/_1_AdvCiv-SAS/Docs/Deprecated/README.md) helps translate identifiers found in older source, logs and discussions:

- [`global_define_names.md`](/_1_AdvCiv-SAS/Docs/Deprecated/global_define_names.md) locates the retired GlobalDefine name conversion table.
- [`commit_rewrites.md`](/_1_AdvCiv-SAS/Docs/Deprecated/commit_rewrites.md) locates the old-to-canonical SHA table from the one-time `commit_diffs` history cleanup.
- [`xml_asset_names.md`](/_1_AdvCiv-SAS/Docs/Deprecated/xml_asset_names.md) translates retired SAS asset IDs to the restored inherited ones, for example `BONUS_GRAPES` to `BONUS_WINE`.

## Mod name and Version number

### Mod name

AdvCiv-SAS centralizes its runtime display/project name through `[CONFIG] Name` in [`AdvCiv-SAS.ini`](/AdvCiv-SAS.ini). AdvCiv's `ModName` cache reads that value before XML/Python startup consumers need it; this branded identity remains separate from the actual installed mod-folder name detected by BtS/AdvCiv.

For rebranding/fork details and the remaining paths that must still be changed manually, see [Main Changes Guide: Mod Name/Version](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#mod-nameversion); [KI#110.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-110.2) explains the startup dependency and INI-based repair.

### Version number

I use the default github branch's commit count as version number. This remains separate from stable-release labels/tags, which can intentionally keep an older release number while receiving later fixes as explained below.

For example, if the [AdvCiv-SAS GitHub default branch](https://github.com/wonderingabout/AdvCiv-SAS) (as of now currently `main`) shows 6300 commits, that source state is AdvCiv-SAS 6300. The example number is illustrative; use the current default-branch commit count for the current version.

Branch counts need that distinction: a branch starting at `main`'s AdvCiv-SAS 6680 and adding three independent commits may report a Git count of 6683, but that does not make it the default branch's AdvCiv-SAS 6683. Counts follow commit history, not whether two branches happen to contain identical code; squashing those three commits onto unchanged `main` would advance `main` to 6681.

SGR, BBAI, runtime status and build reports record the exact SHA and the relationship to the locally known default branch, including the shared ancestor and commits on each side. This helps interpret PRs and reproducer branches after squashing.

Ordinary version displays, such as Victory Screen, keep the compact count/SHA/dirty presentation; branch investigations can use the detailed diagnostic provenance instead. This keeps developer branch topology out of normal gameplay UI.

AdvCiv-SAS also resolves this source identity at runtime: full Git checkouts report the commit-count version, SHA, branch/date and tracked dirty state, while normal GitHub/git-archive ZIPs can reconstruct the same numeric version and exact commit/date from one immutable technical version-anchor tag plus Git archive metadata.

This is done automatically without a needing to tediously manually update/increment version number at each iteration.

Extracted archives use `dirty=-1` because post-download edits cannot be verified without a Git worktree; see [Main Changes Guide: Mod Name/Version](/_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md#mod-nameversion) for details.

The current runtime source and, where relevant, a loaded save's persisted source-revision history are also visible in-game, notably in:

- the Victory Screen Settings tab;
- Sevopedia **Mods Info -> Mod Version / Source**;
- the BUG options **System** tab;
- Replay.

<!-- custom: ci_image_repeat: 1.519_victory_screen (2).JPG, shown again among the screens showing the version (Claude code Opus 5.5) -->
<img src="/_1_AdvCiv-SAS/Images/advisors/1.519_victory_screen%20(2).JPG" alt="1.519_victory_screen (2).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/sevopedia/1.807_sevopedia_mods_info_version.JPG" alt="1.807_sevopedia_mods_info_version.JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.430_bug_menu_version.JPG" alt="1.430_bug_menu_version.JPG" width="250"></img>
<!-- custom: ci_image_repeat: 1.982_replay_screen.JPG, shown again among the screens showing the version (Claude code Opus 5.5) -->
<img src="/_1_AdvCiv-SAS/Images/ui_other/1.982_replay_screen.JPG" alt="1.982_replay_screen.JPG" width="250"></img>

Using git you can choose any version with git reset --hard or checkout or whatever. On github, you can also download a zip of any commit/version; but i understand it may not be too easy or may be tedious to do so.

Although i may release some versions myself (see [README_Quick_Install_Setup_Guide.md#download-this-mod-advciv-sas](/_1_AdvCiv-SAS/Docs/README_Quick_Install_Setup_Guide.md#download-this-mod-advciv-sas)), it is not guaranteed i would do it too often, and especially not at each commit. I hope it is not too hard to do so.

Exception: when the latest stable release receives fixes or small tweaks after release, the stable release tag may keep the original stable version number even if it is moved forward to a later commit/version.

Updates to a stable release erase and replace the previous download for that same stable release; e.g. `AdvCiv-SAS 5860 Update 1 (2 days after release)` replaces the first `AdvCiv-SAS 5860` release.

For example, `AdvCiv-SAS 5860 Update (2026-06-02: 9 days after release)` can keep the `5860` release tag and download link while pointing to commit/version `5900`, or similarly `AdvCiv-SAS 5860 Update 4 (2026-06-04: 11 days after release), which is in fact AdvCiv-SAS 5912` for example.

This keeps the same public download link for the corrected stable build while preserving the intervening commit history for reference, cherry-picks, or future review.

## CuCuGS

I've successfully replicated f1rpo's original CuCuGS-PoC approach that adds a custom custom game screen that we can customize despite it being seemingly otherwise unaccessible via DLL or python modding.[Claude code (VS Code extension)](/_1_AdvCiv-SAS/Docs/README_Authors.md#claude-code-vs-code-extension) heavily helped achieving that.

Note: currently not implemented in the main branch of AdvCiv-SAS but in a [separate branch](https://github.com/wonderingabout/AdvCiv-SAS/tree/CuCuGS-PoC-claude-code-test).

See:

- [AdvCiv-SAS - CuCuGS: PR compare](https://github.com/wonderingabout/AdvCiv-SAS/pull/19)
- [CFC forum CuCuGS topic](https://forums.civfanatics.com/threads/replacing-the-custom-game-screen-proof-of-concept.670307/post-16903059)

<img src="/_1_AdvCiv-SAS/Images/LLM/claude_code_CuCuGS%20(1).PNG" alt="claude_code_CuCuGS (1).PNG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/LLM/claude_code_CuCuGS%20(2).PNG" alt="claude_code_CuCuGS (2).PNG" width="250"></img>

In game: the CuCuGS screen, a full-screen Custom Game showing the chosen leader's portrait, traits and unique assets, here with the Legionary's hover open; then the same game's Victory screen Settings tab at turn 0:

<img src="/_1_AdvCiv-SAS/Images/CuCuGS/1.001_CuCuGS%20(1).JPG" alt="1.001_CuCuGS (1).JPG" width="250"></img>
<img src="/_1_AdvCiv-SAS/Images/CuCuGS/1.001_CuCuGS%20(2).JPG" alt="1.001_CuCuGS (2).JPG" width="250"></img>

## CivFanatics (CFC) development discontinuation

- As of November 2026, AdvCiv-SAS development, release publication, and support are discontinued on CivFanatics.
- Due to fundamental differences on what should be tolerated, praised, or called out on, when it comes to proper and healthy, generally well-meaning interactions with the CFC community from its users, all the way to moderators themselves, I (wonderingabout) have chosen, despite some people i really enjoyed or may have in the future enjoyed to interact with, to detach the project after repeated hostility, dominant voiced support towards these, and not much support or ignorance when trying to call out these, and after i saw this kind of exchanges even happened publicly even in moderator to moderator/administration interactions, i have decided CFC is no longer a healthy place for me to be in, and it has been harmful to my wellbeing.
- Current development and release information are maintained on GitHub and ModDB. Historical CivFanatics links may remain in old changelogs, source notes, credits, bug reports, or research citations to preserve provenance; they are not current project/support links or a recommendation to use the site.
- I have not decided if a place to reach out or ask questions regarding AdvCiv-SAS would be set up in the future, for now this GitHub page hosts main development, and ModDB for releases alternative download links.

Notes:

- While I (wonderingabout) disagree with how some things are/were conducted there, it remains a useful database to query, e.g. with agents or such or whatnot, and quote/reference as evidence/trace when convenient or such.
- So we may still quote it when useful, while as of now abstaining from engagement with the community or discussions there, and without endorsing the site: what was done there as good as was partly or more of it, i still think it could have been done better in terms of how, at least it was no longer working for me it seems or something but anyway.

## Copyright and Disclaimer

See [Copyright and Disclaimer](/LICENSE.md#copyright-and-disclaimer).

## Credits

See [Credits](/_1_AdvCiv-SAS/Docs/README_References.md#credits).

## Some Useful tools while doing this

See [Some Useful tools while doing this](/_1_AdvCiv-SAS/Docs/README_References.md#some-useful-tools-while-doing-this).

## License and reuse

See [License and reuse](/LICENSE.md#license-and-reuse), notably:

- [RFC Dawn of Civilization and Leoreth-controlled project restrictions](/LICENSE.md#rfc-dawn-of-civilization-and-leoreth-controlled-project-restrictions)
- [Expressly permitted RFC Dawn of Civilization derivatives](/LICENSE.md#expressly-permitted-rfc-dawn-of-civilization-derivatives)
- [Requests, exceptions, and future terms](/LICENSE.md#requests-exceptions-and-future-terms)

## Authors

See [README_Authors.md](/_1_AdvCiv-SAS/Docs/README_Authors.md).
