# SASPilot

SASPilot reads and drives a running Civ4 game for agents, as JSON rather than screenshots and clicks. This README describes its files; the commands, measurements and limits are in the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md).

## Menu

- [Layout](#layout)
- [Piloting a running game](#piloting-a-running-game)
  - [`SASPilotClient.py` and `SASPilotCommands.py`](#saspilotclientpy-and-saspilotcommandspy)

## Layout

- `game/` holds the Python 2.4 files Civ4 loads and runs inside the game, `SASPilotCommands.py`, `SASPilotUI.py`, `SASPilotCatalog.py`, `SASPilotDiplomacy.py`, `SASPilotCities.py`, `SASPilotTechs.py`, `SASPilotUnits.py`, `SASPilotMilitary.py`, `SASPilotPolicy.py`, `SASPilotMap.py`, `SASPilotExpansion.py`, `SASPilotOptions.py` and `SASPilotNews.py`; everything else here is Python 3 run on the desktop, the client and the console, with `checks/` beside them, snippets run in the game; the tools built on SASPilot are in [`LLM_Helpers/saspilot/`](/LLM_Helpers/README.md#saspilot) since 2026-11-28.
- Why at the root since 2026-11-20, not in `LLM_Helpers/saspilot/` (2026-11-15 to 2026-11-20):
  - The game files are live game code in Python 2.4, unlike the modern-Python desktop tools in `LLM_Helpers/`. They had moved there out of `Assets/` only because saving a `.py` under `Assets` while Civ4 runs makes the EXE reinitialize its Python and breaks the game; outside `Assets`, the root is as safe.
  - A folder of their own lets CI treat them by folder: the Python 2.4 compile check named only `SASPilotCommands.py` there, so `SASPilotUI.py` went unchecked; it now covers all of `game/`.
  - Commands are shorter, such as `python SASPilot/SASPilotClient.py`.
  - The client and helpers stay beside the game files rather than in `LLM_Helpers/`, as both are parts of one feature (Codex, GPT-6.2-Sol); `game/` says where its code runs, as folders here are named by job.
  - The user's idea, agreed with Codex; moved by Claude Code Opus 5.5.

## Piloting a running game

- Why a folder of its own: SASPilot started in `game_runs/` beside the autoplay and click tools, but it is a job of its own, reading and driving a game as JSON, and had grown to seven scripts and two data folders. The user asked for its own folder, `LLM_Helpers/saspilot/`, on 2026-11-15; it moved to the root on 2026-11-20 (see [Layout](#layout)).
  - Inside it the old `pilot_` prefix said nothing, so `pilot_checks/` and `pilot_sequences/` became `checks/` and `sequences/`.
  - The folder was `saspilot/`, now `SASPilot/`, not `pilot/`: a bare "pilot" leaves a reader wondering what it is, while SASPilot names the feature, as SGR and BBAI logging do, and greps as one word (the user's point).
  - `run_autoplay.py` stays in `game_runs/` and `desktop_windows.py` sits in [`desktop/`](/LLM_Helpers/README.md#desktop), as other tools use them too; `SASPilotClient.py` and `SASPilotConsole.py` add those folders to their import path.
- Why `SASPilot<Role>.py`: the console window was already called SASPilotConsole, and the user wanted script and window to share one name, so the other scripts followed.
  - `SASPilotClient.py`, not `SASPilot.py`, for the old `pilot.py`: [`SASPilot.py`](/Assets/Python/SASPilot.py) is already the in-game bridge that answers it, and two files of one name would make every grep and link ambiguous. Client says what it is: the desktop side of that bridge. `Core` or `Main` were considered and said less.
  - A CamelCase name had been avoided at first, lest it read as another in-game file like `SASPilotCommands.py`; the folder now tells them apart, as Civ4 loads only the files in `game/`, and the desktop scripts start with a shebang and argparse.
  - The helpers import the client as `import SASPilotClient as saspilot`, so their code reads `saspilot.request(...)`.

### `SASPilotClient.py` and `SASPilotCommands.py`

- `SASPilotClient.py` is the command-line client of SASPilot: it starts a piloted game (`start`), then reads and drives it as JSON, such as `todo`, `units`, `city city=Carthage`, `move unit=16385 x=40 y=28`, `produce`, `research`, `endturn`, `save`, `autoplay`, `info type=UNIT_WARRIOR`, and `py "<code>"` to run Python inside the game. `help` lists the commands.
- `SASPilotCommands.py` holds those commands. It is Python 2.4 run inside Civ4, loaded from `game/` by [SASPilot.py](/Assets/Python/SASPilot.py) and reloaded when it changes, so commands can be added while a game runs. It sits here because the EXE reinitializes its Python when a `.py` under `Assets` changes.
  - It sits in [`game/`](#layout) with `SASPilotUI.py`, which the Python 2.4 compile check covers.
- [`SASPilotUI.py`](/SASPilot/game/SASPilotUI.py) holds the `ui*` commands, which open screens and read and click their widgets by name; `SASPilotCommands.py` loads it from beside itself the same way and adds its commands.
  - Added on 2026-11-20 by Claude Code Opus 5.5 at the user's request; see [Screens and buttons by name](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#screens-and-buttons-by-name-saspilotui).
- [`SASPilotCatalog.py`](/SASPilot/game/SASPilotCatalog.py) holds `info`, `types` and `pedia`, which read the game's definitions through its API rather than through the Sevopedia screen, which only SASPilotUI opens; `SASPilotCommands.py` loads it the same way, before each request.
  - The first part of `SASPilotCommands.py` moved out by topic, on 2026-11-28 at the user's suggestion; Codex (GPT-6.2-Sol) named it Catalog, as Info could be taken for the Info Screen or the live game state. The mailbox, dispatch, roles and session state stay in `SASPilotCommands.py`.
- [`SASPilotDiplomacy.py`](/SASPilot/game/SASPilotDiplomacy.py) holds the commands that talk and trade with the other players: the diplomacy screen (`diplo`, `contact`, `reply`), deals and trades (`deals`, `canceldeal`, `bonustrade`, `trade`, `propose`) and `relations`; loaded like the catalog.
  - `techs` and `rivaltechs` moved on to `SASPilotTechs.py` on 2026-11-28.
  - The second part moved out by topic, the same day, as Codex proposed; the helpers other commands share, such as the diplomacy screen's state and `_who`, stay in `SASPilotCommands.py`, and a command there that calls one of these, such as `endturn` calling `diplo`, still finds it, as the loader adds a sibling's commands to the command module.
- [`SASPilotCities.py`](/SASPilot/game/SASPilotCities.py) holds the commands that run a city: reading it (`cities`, `city`), what it builds (`buildable`, `trainable`, `produce`, `dequeue`, `hurry`) and who works where (`citizens`, `work`, `specialist`, `emphasize`); loaded like the catalog.
  - The third part moved out, the same day. The parts follow concepts rather than the game's screens, as the user asked: diplomacy and trade share a module although the game splits them between the diplomacy screen and the Foreign Advisor, and a city's production and citizens share one, as a player manages both from the city.
  - Why split at all: an agent reads a 400-line file whole in one read, while the 8,000-line file took several reads at offsets; a search hit's file names its topic; a smaller file repeats fewer lines, so an exact edit finds its place once; and two agents can edit different topics at once.
    - Too many small files would cost more than they save, as each shared helper is reached as `saspilot.<name>` across files.
    - Code in `SASPilotCommands.py` that calls a command moved out, such as `endturn` calling `diplo`, goes through `_command("diplo")`, which says the command is looked up at run time: called by name, it read as undefined to `star_import_names.py`.
      - It is refused, as a direct request is, while the sibling's last reload failed: before, Codex found `reminders` still running the old `plansites` that a direct request refused.
- [`SASPilotTechs.py`](/SASPilot/game/SASPilotTechs.py) holds technologies as a player weighs them: one tech and the path to it (`tech`), what to research and in what order (`research`, `freetech`), the techs of the players met (`techs`, `rivaltechs`), and the tech graph's nodes and effects; loaded like the catalog.
  - The seventh part moved out, on 2026-11-28, after the user and Codex had agreed on the next modules: named techs rather than research, as research is one part of it (the user). `techs` and `rivaltechs` came from `SASPilotDiplomacy.py`, as buying a tech is weighed against researching it, while `trade`, `propose` and `price`, which deal in every item, stayed there.
  - `graph` stays one command in `SASPilotCommands.py`, which checks the arguments and the type filter and asks each kind's module for its nodes, here `techGraphNodes`, as Codex (GPT-6.2-Sol) proposed; `_sibling(name)`, generalized from `_catalog`, gives code there a sibling's helpers.
  - Helpers other files call stay in `SASPilotCommands.py`: `_techPathVisit` (SASPilotMap's ship paths), `_addTechCases` (the research reminders) and `_tradeTechs`, which moved there from `SASPilotDiplomacy.py` as both `trade` and `techs` read it.
  - `split_python_module.py` moved the part from `SASPilotCommands.py`; the two commands from `SASPilotDiplomacy.py` moved by hand, as the tool splits one file into a new one.
- [`SASPilotUnits.py`](/SASPilot/game/SASPilotUnits.py) holds the commands that command units: reading them (`units`, `unit`), where they can go and what they can hit (`path`, `targets`, `odds`), moving them (`move`, `step`, `mission`, `group`) and a Worker's builds (`builds`, `buildsteps`, `workers`); loaded like the catalog.
  - The Military Advisor's Composition tab (`composition`), added here on 2026-11-28, moved on to `SASPilotMilitary.py` the same day.
  - The fourth part moved out, the same day, with [`split_python_module.py`](/LLM_Helpers/README.md#split_python_modulepy), whose check named the two imports the move needed before the game could. The fog rule `_requireSeen` and the role rule `_adviceAllowed` stay in `SASPilotCommands.py` although only these commands call them, as they are rules every command shares.
- [`SASPilotMilitary.py`](/SASPilot/game/SASPilotMilitary.py) holds the empire's forces and wars: the Military Advisor's tabs (`military`, `battles`, `composition`), where a war would be fought (`wartargets`, `rivalcities`) and espionage (`espionage`, `spy`); loaded like the catalog.
  - The eighth part moved out, on 2026-11-28, the user's suggestion after the techs; espionage joins it, as Codex (GPT-6.2-Sol) had grouped it. `composition` came from `SASPilotUnits.py`, being a Military Advisor tab, while a unit's own fighting, `targets` and `odds`, stays there with the unit commands.
  - `SASBattleHistory`, which only `battles` reads, moved its import here.
- [`SASPilotPolicy.py`](/SASPilot/game/SASPilotPolicy.py) holds the empire's policies, as the Policy Advisor shows them: `civics`, `religion` and `corporations`; loaded like the catalog.
  - The ninth part moved out, on 2026-11-28, the user's grouping: these are choices between alternatives a player adopts and switches, a civic in each category or a state religion, while techs are a path one completes, so they are not with `SASPilotTechs.py`.
  - Religion also spreads culture, but choosing a state religion is a policy, so it is here; culture and Great People, which the city screen shows side by side, are a possible module of their own.
- [`SASPilotMap.py`](/SASPilot/game/SASPilotMap.py) holds the map as the player knows it: plots (`plot`, `plots`, `potential`, `grid`), the drawn map and its signs (`map`, `signs`, `mark`), lands and seas (`geography`, `shore`), `borders`, and the resources known with how to connect them (`resources`, `routes`); loaded like the catalog.
  - Since 2026-11-28 also the World Advisor's fat-cross and territory counts (`bfc`, `territory`), read through the tab's own code.
  - The fifth part moved out, the same day: the user suggested the map and resources, and Codex grouped them, resources answering where they lie and how to connect them. Exploration (`directions`, `scout`, `seareach`) and expansion (`sites`, `plansites`) stayed in `SASPilotCommands.py` for that step, and the map helpers they share, such as `_coastLaneRows`, stay there.
  - `split_python_module.py graph` would first have moved `_yields`, which `SASPilotCities.py` calls; it now counts the other files' `saspilot.<name>` calls, and `_yields` stays.
- [`SASPilotExpansion.py`](/SASPilot/game/SASPilotExpansion.py) holds where to explore and where to settle: exploration (`directions` around a city, `scout` steps and frontiers for a land unit, `seareach` for a ship) and expansion (`sites`, the sites a selected Settler circles, and `plansites`, planned ahead); loaded like the catalog.
  - The sixth part moved out, the same day. Codex grouped exploration and expansion apart; they share one module as the two are small, under 400 lines together, and both answer where the empire grows next, which keeps the file count down.
  - `advise`, which ranks `scout`'s steps, and the reminders that read `directions` and `plansites` stay in `SASPilotCommands.py` and call them through `_command`, as do the map helpers they share, such as `_coastLaneRows` and `_revealedLandmass`.
- [`SASPilotOptions.py`](/SASPilot/game/SASPilotOptions.py) holds Civ4's and BUG's settings: `options` lists every one under a source-qualified name and `option` sets one, through the call its screen's control makes; loaded like the catalog. Written on 2026-11-28 to Codex's design, rather than moved; see [Game settings](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#game-settings).
- [`SASPilotNews.py`](/SASPilot/game/SASPilotNews.py) builds the news every reply carries, what changed for the player since the previous reply; `SASPilotCommands.py` loads it the same way, when a reply is built. See [News since the last reply](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#news-since-the-last-reply).
  - Split from `SASPilotCommands.py`, over 8,000 lines, on 2026-11-28 at the user's suggestion, as a concept of its own that grows; the two siblings now share one loader.
- SASPilot is off unless `SAS_PILOT_ON` is 1 or the launch INI has `[SASPilot] On = 1`, which `SASPilotClient.py start` writes.
- Commands, measurements, what failed first and the limits (popups, diplomacy, the main menu) are in the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md).
- Written on 2026-11-13 by Claude Code Fable 5.2, when the user asked for a way to pilot the active player from the command line rather than through screenshots and clicks.
- `SASPilotClient.py` appends every request to a per-client command log, `Logs/SASPilot_<processStartUtc>_<pid>.jsonl`, with the agent's `note=` reason; [`SASPilotConsole.py`](/SASPilot/SASPilotConsole.py) opens SASPilotConsole, showing orders by default and reads with `--all`.
  - Added by Claude Code Opus 5.5 on 2026-11-14 so the user can watch an agent play and a game can be reviewed afterwards beside SASGameRecord; see [SASPilotConsole](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#saspilotconsole).
- The tools agents built on SASPilot, such as the regression replays (`SASPilotReplay.py` and its `sequences/`), the sweeps and audits, the scouting and site helpers and `SASPilotSwapCompare.py`, are in [`LLM_Helpers/saspilot/`](/LLM_Helpers/README.md#saspilot) since 2026-11-28.
  - Why: this folder holds SASPilot's machinery, the client, the console and the game files, while those are tools built on it, in Python 3 on the desktop; the user saw them as helpers like the others in `LLM_Helpers/`, still in a SASPilot folder of their own, and Codex (GPT-6.2-Sol) drew the same line. They had sat here since SASPilot left `LLM_Helpers/` for the root on 2026-11-20.
- [`checks/`](/SASPilot/checks/) holds snippets run inside the game with `SASPilotClient.py py @<file>`. `trade_items_parity.py` compares the C++ trade table (`getSASPilotTradeItemsJson`) with the Python loop it replaced, for every pair of players, and lists any entry only one side has; written for that port's first test on 2026-11-13 and kept to recheck either side after a change.
