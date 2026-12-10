# AdvCiv-SAS SASPilot Findings

What SASPilot's tests on real games found, and what did not work while it was built, with why. The guide and the command reference keep what to do now; these records keep how it was found. Moved from the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md) on 2026-12-05.

## Menu

[SASPilotUI on real games](#saspilotui-on-real-games)\
&emsp;[Main interface controls, tested on a late game](#main-interface-controls-tested-on-a-late-game)\
&emsp;[Reading and naming, tested on a late game](#reading-and-naming-tested-on-a-late-game)\
&emsp;[Diplomacy and names, tested on a SAS48 game](#diplomacy-and-names-tested-on-a-sas48-game)\
&emsp;[Diplomacy, every reply of its script](#diplomacy-every-reply-of-its-script)\
&emsp;[Map plots for unit actions, tested on a late game](#map-plots-for-unit-actions-tested-on-a-late-game)\
&emsp;[Typing and drop-downs, tested on a late game](#typing-and-drop-downs-tested-on-a-late-game)\
&emsp;[A turn by name, tested on a SAS48 game](#a-turn-by-name-tested-on-a-sas48-game)\
&emsp;[Sweeping the screens, tested on a late game](#sweeping-the-screens-tested-on-a-late-game)\
&emsp;&emsp;[Python errors and their dialogs](#python-errors-and-their-dialogs)\
&emsp;[A city's screen, audited on a late game](#a-citys-screen-audited-on-a-late-game)\
&emsp;[BUG's options screen, tested on a late game](#bugs-options-screen-tested-on-a-late-game)\
&emsp;[Transitions, tested on a late game](#transitions-tested-on-a-late-game)\
&emsp;[Interacting with screens, audited on a late game](#interacting-with-screens-audited-on-a-late-game)\
[What did not work, and why](#what-did-not-work-and-why)

## SASPilotUI on real games

Each screen and control tested by name on a late game or a SAS48 game; the commands are in the guide's [Screens and buttons by name](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#screens-and-buttons-by-name-saspilotui).

### Main interface controls, tested on a late game

On the turn-402 save, 2026-11-20, each by name, with its hover text from `uihover`:

- Commerce sliders: `IncreasePercent1`/`DecreasePercent1` (research by 10) and `MaxPercent1`/`MinPercent1` (the fast steps, data2 50), and the same for culture (2) and espionage (3). Research went 80 to 70 and back; hover "Decrease Research Rate by 10%".
- Toggles: `ScoresVisible` hid and showed the scoreboard; `GlobeToggle` switched the globe view. The globe view reads on for a few frames after it was switched off, while the camera zooms, so a state read straight after can lag. In globe view the scoreboard button is hidden, and `uipress` refuses it.
- `TurnLogButton` opened the event log, the EXE's own window with its Event, Chat, Combat and Quests tabs, not a Python screen, so `uistate` does not list it; a second press closed it. SASPilot's `messages` reads its contents.
- The GP bar (`GreatPersonBarText`) opened the city nearest its next Great Person, Dur-Kurigalzu; `UnitCycleButton` ("Select Next Unit <W>") selected the next Worker.
- Sevopedia: a leader row opened Boudica's page; its history EXPAND button (`WIDGET_PYTHON` 6807) opened the panel and read CLOSE, which closed it again.
- Minimap map toggles: `Grid`, `Yields` and `BareMap` switched the game's own settings (`CyUserProfile().getGrid()`, `getYields()`, `getMap()`) and back; `ResourceIcons` and `UnitIcons` pressed and hovered, with no getter found for their state.
- SAS's scoreboard buttons: `ScoreBgStyle` cycled the background through its six styles, and `ScoreExpandToggle` unlocked and locked the scoreboard hover. Their tooltips come from BUG's `WidgetUtil` in Python, which `uihover` now asks when the DLL has none ("Cycle scoreboard background style", "Toggle lock scoreboard hover").
- SAS48 scoreboard scrolling, on a new SAS48 Pangaea game where the team met all 47 others (first a `py` loop, now the `meet` command, create role, which checks its whole team list before meeting anyone and refuses network games, where it would change only one machine's game; saved as `sas_pilot_ui_sas48_met_all`): the scroll buttons appear only when the scoreboard overflows.
  - Up moved it by 1, fast up by 5, the down buttons appeared once it could scroll down, and the center and autocenter buttons worked, each with its tooltip.
- `uifont` reports the Python UI font sizes. On the map, `uifont label=4` previews font 4 and `uifont reset=1` restores the configured sizes. The preview accepts `tiny`, `body`, `label` and `title` (1–4) and lasts only for this client. Changes require the all role. Open advisors after setting the preview so they rebuild their layout at the new size. Native hover text keeps its configured size.
- `uistate` reports what these tests first read with `py` after each press: `scoreboard` (visible, expanded, background style and the number of styles, lock, autocenter, scroll) and `map` (grid, yields, bare map), with the globe view and the commerce sliders.

### Reading and naming, tested on a late game

On the same turn-403 save, 2026-11-20:

- Unnamed widgets: the Foreign Advisor creates its leader buttons with an empty name (`attachImageButton(panel, "", ...)`), so in a record keyed by name each overwrote the last and one leader of 21 was left.
  - Each now gets a stand-in name from its parent and its place among the parent's unnamed children, such as `ForeignAdvisorWidget19#1`, and a press still sends the empty name, as the EXE does.
  - Pressing that one selected leader 17, which needs the left-button flag.
- Parent-first checkboxes: `addCheckBoxGFCAt` takes its parent before its name in every call, such as the Policy Advisor's `addCheckBoxGFCAt(szArea, szButtonName, ...)`, although the BUG API listing omits the parent.
  - The recorder took the parent as the name, so it recorded the parent once per button, and each re-record dropped the parent's children: the Religions tab kept none of its religion buttons and labels but the last one drawn (2026-11-20, a new game).
  - It now reads the name second, as for `attach*`, and the tab records every button with its widget.
- Plain text: the Battles table's icon cells read as ten invisible characters each, which the user noticed as wasted space.
  - They are SAS's sort keys (`getAdvisorIconSortKey` in [`SASUtils.py`](/Assets/Python/SASUtils.py), a base-5 number in U+200B to U+200F, so icon-only cells sort).
  - `uiread` removes them and the font tags and names game-font icons, as `_plainText` does for popups; the Battles table's reply went from 4,135 to 1,705 bytes.
  - `raw=1` gives the text as set.
- The Battles table's plot cell (`WIDGET_SAS_ADVISOR_PLOT_LOCATION`, the plot in data1 and data2) closed the advisor and moved the camera to (77, 15), as a click does.

### Diplomacy and names, tested on a SAS48 game

On a new SAS48 Pangaea game, 2026-11-20:

- A scoreboard row is a `WIDGET_CONTACT_CIV` with the player in `data1`, such as `ScoreText28` for Augustus. Pressing it opened diplomacy with him, through the DLL's `doContactCiv`, as a click does; `diplo` and `reply` then answer the screen.
- `text=` names a widget by what it shows, in `uipress`, `uihover`, `uiread` and `uiitems`: `uipress text=saladin` opened diplomacy with Saladin without first reading his row's name. The shown text, tags removed, is compared without case, an exact match first, else the one widget containing it.
  - `text=an` matched 10 widgets, from `EraText` (Ancient) to `ScoreText9` (Gandhi), and the reply listed them rather than pressing one.
- `uistate` lists the diplomacy partner while the screen is up: it is the EXE's own screen, not a Python one, so the open screens left it out.
- The tooltip offers "[CTRL] for trade table, [ALT] to declare war". `doContactCiv` reads the real keyboard (`GC.altKey()`, `GC.shiftKey()`), so a press cannot hold a key: war goes through diplomacy's own replies, and `contact give= take=` opens the trade table.

### Diplomacy, every reply of its script

On 2026-12-03 each AI line that `CvDiplomacy.determineResponses` answers with replies of its own was opened, and its replies given through `reply` with no Python error, in games at turns 69 to 112 and 201 to 210, after the user asked whether the early ones had been tried.

- Met in play: first contact, greetings, trade proposals and counter-offers, AI deal offers, current deals, what a leader thinks of another, war and peace; with a vassal, its research, war plans and city targets.
- AI lines that are rare were opened with `contact with=4 line=JOIN_WAR data=5`, whose replies act as in play: `DEMAND_TRIBUTE`, `ASK_FOR_HELP`, `GIVE_HELP`, `JOIN_WAR`, `STOP_TRADING`, `CIVIC_PRESSURE`, `RELIGION_PRESSURE`, `CANCEL_DEAL`, `DECLARE_WAR` and `NO_VASSAL`.
  - About 40 turns played to meet them showed no tribute demand or plea for help. Setting the line from Python, with no screen open, only raised errors in BUG's events, so the DLL opens the screen as the AI does.
  - The EXE checks an offer before showing it: `JOIN_WAR` opened only from a leader at war with that team, and `STOP_TRADING` only about the leader's worst enemy.
  - `OFFER_PEACE` did not open that way, as the DLL has the EXE accept a peace offer only at the turn's start (advc.134a); its replies are those of a deal offer. Peace was made through "suggest peace" instead, once the leader was willing to talk.
- The first turns, in games played from turn 0 on 2026-12-04, as the runs above began at turn 69: the first contact came on turn 1, with two replies, "There shall be peace in our time!" and war; until trade is possible, a leader can only be asked what it thinks of the others.
  - The war reply first opens the game's "are you sure" popup, so the screen looked unchanged; `diplo` now lists that popup in `heldPopups`.
  - The player was eliminated on turn 8, and `wait` then asked the game for its turn until the timeout, each time with an error; it now stops at once and the news says who took the city.
- Not met: tribute from a vassal (it needs a resource the window lists for it), a teammate's demand, and the conversation between two human players.
- A table opened with `contact give=` lists only its own items until `diplo` is read, which fills the two columns above.

### Map plots for unit actions, tested on a late game

On the turn-402 save and the SAS48 game, 2026-11-20:

- A unit action such as Go To only sets an interface mode (`uistate` shows `INTERFACEMODE_GO_TO`) and waits for a map click, which the EXE turns into the mode's mission from its XML. `uiplot x= y=` gives that mission to the selected group through `mission`, then returns to selection.
  - Go To took a Warrior a plot toward 74,84; Paradrop listed 45 plots and dropped a Paratrooper on 84,11; Go To Type moved two Modern Infantry from 84,17 to 85,17 together.
  - Go To Type and Go To All have `bSelectType` or `bSelectAll` in their XML: the window gathers that type, or every unit on the plot, into one group first. The press already joined the two Modern Infantry into one group, so `uiplot` gives the mission to that group. A first version also joined them itself, which Codex's review found could leave units regrouped when the mission was then refused.
  - `uiplot` without `x` and `y` lists the plots, but only for the modes `canDoInterfaceModeAt` checks plot by plot (airlift, nuke, recon, paradrop, air bomb, range attack, air strike, rebase): for Go To it accepted all 16,632 plots of the SAS48 map.
- A Go To Type onto an ocean plot was taken and silently dropped, as such a click does in the window. The Go To modes and Route To now ask the pathfinder first and refuse a plot with no path; the window then still waits in the mode, which `cancel=1` leaves. Air Strike and Rebase also give `MISSION_MOVE_TO`, but fly straight, so they are not asked (Codex's review).
- Like a click, `uiplot` refuses while diplomacy or a popup owns input, takes our own selection outside the all role, and under fog lets the plot-checked modes answer only for revealed plots.
- Items by name: on the SAS48 game a Warrior's Go To was `item=3`, but once it had moved, item 3 was Delete, and pressing it by number asked to delete the unit; the confirmation was refused. `about=INTERFACEMODE_GO_TO` names the item by what it does and reads the list when pressed.
- `unit` on the turn-402 save raised "unidentifiable C++ exception" for units in cities, which `uiplot`'s first test ran into; it was an inherited airlift check reading past the map ([KI#1091.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1091.3)). With the fixed DLL, `unit` answered for all 108 of our units. Codex's review found Air Bomb's check reading the same way, fixed with it.

### Typing and drop-downs, tested on a late game

On the turn-402 save, 2026-11-20:

- Real keys in the Sevopedia, logged with `uiprobe`, came as two `NOTIFY_CHARACTER` events per key: the key's `InputTypes` code as data (19 for G, 40 for Backspace), ID 1 on key down and 0 on key up, an empty function name and `WIDGET_GENERAL`.
  - `uitype` sends the same pairs. The pair matters: the Sevopedia's per-key debounce skips every second event of a key, the key up, so one event per key would type only every other repeated letter.
  - `uitype text=grass` filtered the Index to Grassland, and `keys=backspace,backspace` left "gra".
  - A key can close a screen that handles it in Python, as Esc and Enter close the Replay screen on the key down, so `uitype` stops once the screen is gone or a popup or diplomacy owns input (Codex's review). Esc in the Sevopedia is the EXE's, so `keys=escape` sent there does not close it.
  - `text=za` listed English Empire, Elizabeth, Ethiopian Empire and Zara Yaqob; on a leader's page, `keys=up` went from Zara Yaqob to Elizabeth, skipping the civilization rows, as the arrow keys do.
  - SAS's leader-page buttons are `WIDGET_PYTHON` and press by name: `SevoPediaLeaderAttitudeBtn0` made Elizabeth's portrait furious, and `SevoPediaLeaderActionBtn0` played her greeting.
- A drop-down's entries are recorded with the one selected, and `uiitems` lists them. Python can read a drop-down's selection (`getSelectedPullDownID`) but not set it, so `uipress choice=` rebuilds the box from its recorded creation with the chosen entry selected, then sends `NOTIFY_LISTBOX_ITEM_SELECTED` with its number, as a click does.
  - `uiitems` marks the selected entry from the box itself (`getSelectedPullDownID`), so a mouse choice shows too (Codex's review).
  - The advisors' player drop-down (`SASUtils.addAdvisorDebugDropdown`) reads the box itself: `choice=zara` showed Zara Yaqob's two cities in the Domestic Advisor, as our vassal, and `choice=0` our own again.

### A turn by name, tested on a SAS48 game

On the SAS48 game at turn 0, 2026-11-20, one turn was played through the `ui` commands:

- The Warrior moved a plot with `uipress ... about=INTERFACEMODE_GO_TO` and `uiplot x=73 y=84`.
- `uiopen name=tech`, `uipress text=agriculture` and `uipress text=exit` set the research.
- The Settler founded Beijing with `about=MISSION_FOUND`; `uiselect city=` and `about=UNIT_WARRIOR` started its production.
- `control control=CONTROL_ENDTURN`, what the end-turn button runs, did nothing while the city screen was open, as in the window. The screen's exit arrow is the EXE's and is not recorded, so `uiselect close=1` closes it, as Esc does; then the turn ended.
- `uiread widget=TABLE cells=1` adds recorded cell actions (row, column, widget type, `data1`, `data2`) to the usual table text. The sweep uses them to identify page links before pressing, so subheadings do not consume its page limit. The actions use drawing coordinates, like `uipress row= column=`, and may be out of date after the EXE sorts a table.
- A press by name needs no scrolling: the recorder holds every widget a screen creates, such as techs beyond the Tech Chooser's visible edge, and a press reaches the screen without a mouse position.

### Sweeping the screens, tested on a late game

[`SASPilotUISweep.py`](/LLM_Helpers/saspilot/SASPilotUISweep.py) opens every advisor and the Sevopedia through SASPilotUI and lists what went wrong, as a read-only regression check after a Python or DLL change. Codex (GPT-6.2-Sol) and Claude Code Opus 5.5 listed it as the next step after [`SASPilotSweep.py`](/LLM_Helpers/saspilot/SASPilotSweep.py) on 2026-11-20.

```text
python LLM_Helpers/saspilot/SASPilotUISweep.py --screens military,pedia --pedia-items all
python LLM_Helpers/saspilot/SASPilotUISweep.py --dry-run
```

- It presses only navigation: each screen, its footer tabs (`uitabs`), its scroll arrows to the bottom and back to the top (`uiscroll`), its Exit, and every Sevopedia category with its first entries (3 by default, `--pedia-items all` for every one; Movies and Music entries are not pressed, as they play).
  - On each category's first page it opens every EXPAND panel and closes it again, and on one category it types the first four letters of an entry into the search, then Backspaces them: the list must narrow, keep that entry and come back whole (27 panels and one search on the test save).
  - The Policy Advisor's Exit is a plain button that becomes REVOLUTION once a civic is changed, so a button other than `WIDGET_CLOSE_SCREEN` is pressed only while it reads EXIT.
  - `--dry-run` opens each screen and lists its tabs or the Sevopedia's categories, pressing no tab or category.
- Problems: a command that failed, a screen other than the one expected or with fewer footer tabs than counted on 2026-11-20, a tab that does not become active, widgets missing when the first tab is visited again, a screen that reopens with other tabs, a Sevopedia category or entry whose page the Sevopedia does not then show (`uistate`'s `pedia`), and Python errors. Widgets added on a second visit and typed widgets with no hover text are notes.
  - The expected screens and tab counts are written in the sweep, as the tabs it finds come from the recorder it tests (Codex's review).
  - A Sevopedia entry counts once the Sevopedia shows the item its cell links to, in the swept category: all 943 linked entries, of 23 link widgets, stayed in theirs. Group headers such as "GraphicalOnly (High)" link nowhere and are left out.
  - Religion, Corporation and Espionage open the advisors SAS merged them into, so each must open on its own tab, checked by its place among the tabs.
  - A screen may create a widget on its first visit to a tab and keep it, such as the Military Advisor's minimap panel, covered by the Summary tab, or the Victory screen's spaceship button.
  - Some hovers are empty by design: AdvCiv switched off the unit count's (advc.086), and domestic trade has one only with more than one domestic route.
- A popup, the diplomacy screen or BUG's options dialog stops it, as pressing under them could change the game.
- On the turn-402 SAS24 Pangaea save, 14 screens took 16 s; with `--pedia-items all`, 943 Sevopedia entry pages, the run took 75 s, with no problem.
- Its first run found [KI#1101](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1101): the Info Screen's Timeline tab raised a `NameError`, a slip of the branch merge that day.
- The Foreign Advisor names its widgets with a running counter, so its Treaties tab was `ForeignAdvisorWidget539` at the first draw and `ForeignAdvisorWidget48` after one press; the sweep looks tabs up by label just before each press.
- Opened by calling `showMilitaryAdvisor` from the bridge, the Military Advisor's Map tab showed an empty minimap until the tab was pressed again, while F5 drew it at once; `uiopen` now opens a screen through its control, as its key does.
  - Not the Policy Advisor: `CONTROL_CIVICS_SCREEN` first removes every waiting change-civic popup (advc.004x), which could hide one from the sweep (Codex's review).

#### Python errors and their dialogs

- `PythonErr.log` is one file for every client ([KI#1081](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1081)), and on 2026-11-20 a Civ4 stuck while exiting, which Windows could not end, kept it locked, so no later client's traceback reached it. The sweep's first version read that file and so checked nothing: a probe error never showed.
- SASPilot now keeps its own client's error output: `sys.stderr` passes every write on as before and keeps the last 400, which `pyerrors` reads (`clear=1` empties it after the read).
- With `HidePythonExceptions = 0`, as SASPilot recommends, every write to `sys.stderr` opens a "Python Exception" dialog in the window. Python cannot see or close it, as it is the EXE's and not a game popup, so `popups` does not list it.
  - `SASPilotClient.py closeerrors` closes them all, by a posted click on each OK button: on 2026-12-03 it closed the 24 left by one test, which the user had noticed still open. Enter and Esc do not reach them.
  - What was tried before, and how `closeerrors` differs (it looks only for the button, a cream run of pixels under dark blue, in one capture):
    - A 120-line test write opened 120 of them; 122 clicks at one fixed point closed only 75, as stacked dialogs answer one at a time.
    - Until 2026-11-27, `desktop_windows.py dismiss` found each OK button from the window's pixels, under a title matching a template of "Python Exception" cut from a real dialog, as a game popup has the same cream buttons (Codex's review), and clicked it; on 2026-11-20 it closed the remaining ones.
    - Testing it on 2026-11-27, to bring it to main, found its title match one pixel off, and its check that two screenshots agree, added in a later Codex review, never agreeing, as the see-through dialog shows the animated map behind it. It clicked nothing, so it was removed from both branches, with the sweep's `--dismiss`.
- The sweep stops at the first Python error, with its dialog open, after checking that no game popup or diplomacy is up. Errors from before the start stop it too.
  - The errors are not cleared, so a run that stopped leaves them for the next one to see.
  - To retry in the same game, read the error, run `closeerrors`, then `pyerrors clear=1`: closing a dialog alone leaves the record, so the next sweep stops on it again (Codex's review, 2026-11-27).
  - Tested by making the main interface's update raise once: before the start, and after a few screen updates, which the sweep caught at the Military Advisor's Battles tab.

### A city's screen, audited on a late game

[`SASPilotCityScreenAudit.py`](/LLM_Helpers/saspilot/SASPilotCityScreenAudit.py) does what a player does in one city, through the UI, and checks each step against the commands that give the same facts. The tab audit and the sweep show that every screen opens and reads; this route shows that an agent can also act there, from "this city needs a Worker" to a queued Worker.

```text
python LLM_Helpers/saspilot/SASPilotCityScreenAudit.py --city Vienna --item BUILDING_AQUEDUCT
```

- The steps:
  - `uiselect city=` opens the city screen and must select that city, and `uimain` records it.
  - `uiitems widget=BottomButtonList screen=MAIN_INTERFACE` lists the build buttons, those with an `order`, whose enabled ones must equal the `city` command's options.
  - `uipress about=<type>` presses one, and `city` must show it first in the queue.
  - `dequeue index=0` takes the pressed order out unless `--keep`, leaving the other orders as they were, and `uiselect close=1` closes the screen, also after a failed step.
- After `uiselect city=` and `uimain`, the screen reads as a player sees it (`uiwidgets screen=MAIN_INTERFACE`, `uiread`), checked against a screenshot of Vienna on 2026-11-28:
  - Texts: `CityNameText` ("Vienna: 12 - 1274 (2120 BC) [3/17] : +60%"), `PopulationText` ("Stagnant - 26 / 44"), `ProductionText` ("Stealth Bomber - 211 / 230 (1 Turns)"), health, happiness, the commerce rates, maintenance, culture, Great People with their sources and nationality.
  - Tables: `BuildingListTable` (each building with its effect, such as `Hospital +1[HEALTHY]`), `TradeRouteTable` and `SelectedCityText`, the production queue with each order's turns, such as "Aqueduct (3)".
  - Buttons: the build buttons in `BottomButtonList` with the three `CityTab` filters, hurry, emphasize and automation, and the specialist buttons, which carry their specialist as `about` (`IncreaseSpecialist3` is `SPECIALIST_SCIENTIST`); pressing it adds a Scientist, as `citizens` then shows.
  - Three of these looked missing at first and were not: the building effects (only the first four rows, which have none, had been printed), the queue (taken for an EXE-drawn list until CvMainInterface's `WIDGET_HELP_SELECTED` rows pointed to its table) and the specialists, whose buttons had only numbers until `about` named them.
- The audit also compares `SelectedCityText`'s rows with the `city` queue after the press, each row with the name of the order at its place, so the screen's queue is checked too; a process, which has no Sevopedia name to compare in the play role, is listed as unchecked.
- Tested on 2026-11-28 at turn 307 of the ASOKA Huge save in the play role with fog: on six cities, the screen's 34 to 52 enabled buttons matched the options exactly.
  - A plain press replaces the current order only while no production is invested in it, and otherwise puts the new one first and keeps the queue, as K-Mod's `CvGame::cityPushOrder` does.
    - The first two presses looked contradictory: Aachen, with none, had its Worker replaced by a Settler, while Vienna, with 211, got its Aqueduct before its Stealth Bomber. The press step now reports `productionBefore` beside both queues.
  - The first restore rebuilt the queue by type with `produce`, which loses repeat flags while reporting success and cannot empty a queue (Codex's review); `dequeue` keeps both.
    - Only a change the audit can name is undone, an insert before the old queue or a replacement of its head; a head the press replaced, with nothing invested in it, goes back by type, and the step says so (Prague's Wealth process, 2026-11-28).
  - The audit stops before pressing if the wrong city opened, and the undo runs in its cleanup on a fresh read of the queue, so a failed read after the press still undoes it; an unchanged queue is left alone.
  - Pressing the unit already first, with nothing invested, put a second one in front (Mainz's Worker), as K-Mod's rule for the same unit does; the audit took exactly that one out.
  - The first run that refused an unavailable item, `BUILDING_PYRAMID` in Mainz, left the city screen open; the audit now closes it on every path.

### BUG's options screen, tested on a late game

BUG's options screen is a modal `CyGTabCtrl`, not a screen the widget recorder sees, so `uioptions open=1` records its controls as it builds them; each names a Python callback, which a change calls with `(value, option id)`, as the window does.

- On the turn-402 save it listed 328 controls on 12 tabs: 197 checkboxes, 84 dropdowns, 24 buttons, 21 edit fields and 2 sliders. Title, value and choices come from BUG's option itself, so they are current.
- Its panel names repeat from tab to tab (`TopCol0`, `TopHBox`), so a control takes the tab built last: following the parents by name first put the General tab's Tick Marks on the Map tab, as the window showed.
- `uioption` turned Tick Marks off and on again; it first set a three-choice dropdown to 9, which BUG stored, so a dropdown now takes only its choices' indexes and a slider its bounds.
- Three dropdowns' titles read "XML key ... not found", such as `TXT_KEY_BUG_OPT_MAININTERFACE__GPBAR_TYPES_TEXT`: base AdvCiv commented those texts out as unused (advc.004), and the window shows these dropdowns without a label, so no player sees it.
- A change is saved to BUG's ini files when the screen closes, as in the window; the options changed in the test were set back first.
  - Corrected on 2026-11-28: the main interface writes BUG's changed INI files every 250 ms, so a change is saved at once, screen open or not; see [Game settings](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Commands.md#game-settings).
- A checkbox takes exactly 1 or 0 and every value a whole number. The recording belongs to the dialog SASPilot opened, so one reopened by hand must be closed and opened again with `open=1`.
- The dialog is modal: while it is open, `uistate` says `bugOptions`, the main interface's presses are refused and the sweep stops; it does not open over the diplomacy screen or a popup on display (Codex's review).

### Transitions, tested on a late game

Where the window can change between two commands, a stale record must not turn a valid command into another action (Codex's list, 2026-11-20).

- The selection changed between listing and pressing: after `uiitems` listed a Paratrooper's 13 actions, a Galleon was selected, and `uipress item=4` refused, as the Galleon's list of 7 differs; `about=` names an action instead of a number.
- A key that closes a screen: `uitype` stops sending once the screen has closed or a popup or diplomacy owns input.
- A popup arriving: popups are held from the window while SASPilot drives, `popups` lists them, and the sweep stops at one.
- A screen hidden by hand: while testing, an agent's own loop hid every screen but number 0, assuming that was the main interface, which is 99.
  - The HUD stayed drawn but reported inactive, and main interface presses were refused until the game was loaded again.
  - `closescreens` closes only the screens a player can close; `uistate` reports `mainInterfaceActive`, which the sweep checks after each screen closes.
- A save loaded while a screen is recorded: on 2026-11-22 the Domestic Advisor was open when `save` and then `menu path=` reloaded the JOAO turn-120 game in the same process (`loads` 2).
  - After the load, `uistate` showed no open screens and an active main interface, so the old record was not reused; `uiopen name=domestic` recorded the same 41 widgets again, with no Python errors.
  - The locked `play` role held (`fog=0` was still refused), and a Worker kept its six queued road and mine missions.

### Interacting with screens, audited on a late game

On 2026-12-03 the user asked whether SASPilot could do on screens what a player does, not only read them: the Projects button, rows that move the camera, specialists, the Relations tab, the Sevopedia's players, sorting, the diplomacy screen. Each was tried by name on the turn-403 SAS24 test game.

| What the player does | By name in SASPilot | Result |
| --- | --- | --- |
| Info screen, Wonders tab, Projects button | `uiopen name=info tab=infoTabTOP_CITIES`, then `uipress widget=ProjectsWidget` | the heading turned to Projects and the button to its On art |
| Wonders table, a row's move-to-city cell | `uipress widget=<table> row=1 column=5` | the camera went from (3510, -4050) to Kish and the screen closed, as a click does |
| Domestic Advisor, select cities for the specialist controls | `uipress widget=CityListBackground1 row= column=` | fixed this day; see below |
| Foreign Advisor, Relations tab, a leader and Shift+click to add one | `uipress widget=<portrait>`, then `shift=1` | `listSelectedLeaders` went [2], [2, 4] with Shift, then [6] without; `shift`, `ctrl` and `alt` are new this day |
| Specialists, the diplomacy screen, the Tech Chooser, Sevopedia movies and music | `specialist`, `diplo` and `reply`, `research` or a pressed tech, the Sevopedia steps above | covered before; not repeated |
| Sorting a table by its heading | none | the EXE's; see the guide's [SASPilotUI limits](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#saspilotui-limits) |

- To list every advisor tab's controls rather than spot-check them, `SASPilotTabAudit.py --controls` gives each tab's dropdowns, checkboxes, tables and their typed cells, list boxes, buttons, typed widgets, text boxes and sliders, each with the SASPilot way to act on it, and fails on a kind with none.
  - Its first run, the same day on the same game, found none on any shown tab.
  - It walks the tabs `CvScreenEnums.ADVISOR_TABS` registers, so a tab added there is audited too. See [`SASPilotTabAudit.py`](/LLM_Helpers/README.md#saspilot).
  - `--press` then presses the first enabled control of each kind on each tab that way, and reports whether each press changed the screen, was only dispatched or had no visible effect; on 2026-12-03 its 137 presses found the three gaps fixed in [The widget recorder](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#the-widget-recorder) and `closescreens`: a table's record lost to `attachControlToTableCell`, the Spaceship screen unseen by `todo` and `closescreens`, and an advisor returning after its city screen closed.
- A real click on a table row first selects the row, then sends `NOTIFY_LISTBOX_ITEM_SELECTED`, and some handlers read the selection rather than the event: the Domestic Advisor's Overview 1 takes the cities its specialist controls act on from `isRowSelected`, and BUG's customizable one centres the camera on the selected row's city.
  - `uipress row=` sent the event without the selection, so the press changed nothing; it now selects the row first with `selectRow`, and the advisor's `listSelectedCities` followed.
  - `selectRow(table, row, False)` left a selected row selected and an unselected one unselected, and `clearSelectedCities` with `updateAppropriateCitySelection` kept the rows too, so a press only adds its row.
- `menu` now closes the open screens before leaving the game, as the game's own menu does: the user saw the Foreign Advisor's Relations tab, left open by the audit, drawn at the main menu with part of the map under the menu's items. Leaving and loading a save with `path=` from under an advisor were both clean after.
  - A screen that fails to close does not stop the load: the reply names it in `closeScreensError`, and the popup policy `held=` is applied only after (Codex's review).
- `uistate` gives the plot the camera looks at (`camera`), so a press that moves it can be checked without a screenshot: `CyCamera().GetLookAt` fills a world point, which the map's own `pointToPlot` turns into a plot, wrap included; the Wonders row of Carthage's Apostolic Palace read back as Carthage's plot (86, 35).
  - The audit had read it with `py` snippets first, and the first version did the arithmetic itself, `(world - PLOT_SIZE / 2) / PLOT_SIZE + grid / 2`, right on three `look` tests but blind to a wrap seam (Codex's review).
  - A `look` sent right after `menuload` replied as done while the camera stayed at the game's start view, (73, 15), as the load placed its own afterwards; a second `look` moved it. `uistate` shows such a case.
- The Relations tab reads Shift from the key's own `NOTIFY_CHARACTER` events (`KB_LSHIFT`, ID 1 down and 0 up), not from the press's flags, so `shift=1` sends both: the key down, the press with its flag set, then the key up.
  - These reach the screen's Python only: a typed widget's DLL action reads Shift and Ctrl from the real keyboard, and `executeSASPilotWidget` passes it the right button alone, so a Shift press on a city's build would replace the order rather than append it (Codex's review).
- Codex's review of the round found four more, each now handled:
  - `menupick` took a repeated value for the list's end, but two files of one name side by side read alike, so it could stop early and miscount its scrolls; a repeat is now followed by one more scroll, and only a second unchanged read ends the scan.
  - `halloffame` set each filter as it read it, so a bad later argument left the earlier ones set; all are checked first, and a failure puts the screen back as it was.
  - The `saves` rows are ranks when `menuload` runs, so a save written since can shift them; `menuload` names the file it loaded.
  - The table breaks ties by the shown leader and civilization text, so with the screen open `halloffame` follows the table's own order.

## What did not work, and why

- The command file in `Assets/Python/`: saving an edit while Civ4 ran made the EXE reinitialize its Python, `PythonErr.log` filled with `Can't find module CvScreensInterface`, and the game stopped answering. The user confirmed that the mod has no working Python reload, unlike Realism Invictus; the notes on RI's approach are in `C:\Users\PC\Downloads\AdvCiv-SAS_LLM\ri_python_reload`.
  - Moving the file to `Assets/SASPilot/` broke the same way, so the EXE watches all of `Assets`.
  - In `LLM_Helpers/game_runs/`, outside `Assets`, edits reload cleanly. The loader compiles the file's text itself: `imp.load_source` worked too but left a `.pyc` beside the source.
- Plain integers for enum arguments: Boost.Python raised `ArgumentError` for `plot.getYield(0)` and `unit.canDoCommand(3, ...)`. Convert with the enum class, `YieldTypes(i)` or `CommandTypes(i)`; methods declared with `int`, such as `canStartMission`, take numbers.
- Enum values in replies: a Boost enum is an `int` whose `str()` is its name, so `info` first wrote `"getCommandType":COMMAND_UPGRADE`, which is not JSON. Enums now go out as quoted names.
  - The client first treated a reply it could not parse as still being written and retried until its timeout, which looked like a hung game. Replies are renamed into place whole, so it now fails at once and keeps the file.
- `CyInterface().exitingToMainMenu(path)`: its help string shows one argument, but the EXE's binding takes `(path, bool)`. With `False` it loaded the save in the same process, and SASPilot answered again once the game was up. What the bool changes was not tested.
- A ping straight after `endturn` still showed the old turn as active, because the turn ends after the reply is written. The client's `endturn` therefore waits for a later game turn.
- The main menu: no `gameUpdate` fires there, and with `USE_ON_UPDATE_CALLBACK` at 1 no `Update` either, so Python cannot serve the mailbox outside a game.
  - Screen updates do not fire there either: after `menu` from a client started with a save, a ping got no reply in 10 s (2026-11-13).
  - `menu` without a path, in a client started with a new game, did not stay at the menu: the per-run INI still said `QuickStart = 1`, so a new game started at once, which makes it a way to restart.
  - In a client started from a save it stays at the main menu, silent. From there use the UI tools of the [Game Runs Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#the-main-menu-and-the-sevopedia), or `close` and `start` again, which takes about a minute.
  - Update (2026-12-01): a DLL timer now serves the mailbox at the main menu, so SASPilot answers there; see [At the main menu](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#at-the-main-menu).
- SASPilotUI, 2026-11-20 (details under [Screens and buttons by name](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#screens-and-buttons-by-name-saspilotui)):
  - Recording widgets in the DLL was not possible: `CyGInterfaceScreen` is the EXE's class, so the DLL never sees a widget created. The recorder wraps the class's methods in Python instead.
  - A recorder installed for good cost every main interface redraw time, even though the main interface is not recorded, so by default it is installed during a press and while a screen opened by `uiopen` or `uipress` is up.
    - The first measurement put the cost at 0.8 ms per full redraw, which would have kept the install-for-good design; the snippet's result was already in milliseconds per redraw and was read as tenths, and the real figure was about 8 ms.
  - Running the DLL action only when the screen returned 0 was a guess at the EXE's rule; Codex's review showed it would miss a slider change and double a route link, and a click logged in the window showed the EXE runs it whatever the screen returns.
  - The first module loader kept only the module's functions, so Python 2 freed the module and set its globals to `None`; the recorder then failed inside the main interface's own drawing, 479 Python popups in 13 seconds, before the module was kept in `sys.modules`.
  - `screen name=pediaMain` without args, which `uiopen name=pedia` first called, asked for Sevopedia category 0, which has no list in SAS, and failed in `showContents`; the window's button calls `pediaShow`, which `uiopen` now calls, and `pediaMain` without args uses Sevopedia's first category.
