# AdvCiv-SAS SASPilot Command Reference

The SASPilot command catalog, grouped by what an agent wants to do, with what each reads or changes. How to start a client and work with it is in the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md); `SASPilotClient.py help` lists the running build's commands with their exact arguments.

Split from the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md) on 2026-12-05, on Codex's (GPT-6.2-Sol) advice that an agent looks for its next action, so the guide keeps the how-to, the commands are grouped here by task, and the dated test records went to the [SASPilot findings](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Findings.md).

## Menu

[Conventions](#conventions)\
&emsp;[Roles](#roles)\
[Commands by task](#commands-by-task)\
&emsp;[Session, turns and saves](#session-turns-and-saves)\
&emsp;[Units](#units)\
&emsp;[Cities](#cities)\
&emsp;[The map and city sites](#the-map-and-city-sites)\
&emsp;[Research](#research)\
&emsp;[Empire, economy and policy](#empire-economy-and-policy)\
&emsp;[Diplomacy and trade](#diplomacy-and-trade)\
&emsp;[Rivals, war and standings](#rivals-war-and-standings)\
&emsp;[Game data and the Sevopedia](#game-data-and-the-sevopedia)\
&emsp;[Popups and screens](#popups-and-screens)\
&emsp;[Editing the game and testing code](#editing-the-game-and-testing-code)\
[Command details](#command-details)\
&emsp;[Relations fields](#relations-fields)\
&emsp;[Trade fields](#trade-fields)\
&emsp;[City sites](#city-sites)\
&emsp;[Tech cases](#tech-cases)\
&emsp;[Reminders](#reminders)\
&emsp;[Greatest Civilizations](#greatest-civilizations)\
&emsp;[WorldBuilder edits](#worldbuilder-edits)\
&emsp;[Sevopedia pages](#sevopedia-pages)\
&emsp;[Dot-map colours](#dot-map-colours)\
&emsp;[Graph queries](#graph-queries)\
&emsp;[Plot grid and trade network](#plot-grid-and-trade-network)\
&emsp;[Game settings](#game-settings)

## Conventions

- Types are passed and returned as XML types (`UNIT_WARRIOR`, `TECH_MINING`), never as numbers or translated names.
- Unit and city IDs are per player; `player=` selects another player than the active one, for reading and for actions alike.
  - A player can be named too, by leader or civilization, such as `contact with=Cyrus`; the `play` role finds only those it has met.
- A reply that names another player gives its ID with the leader's name and civilization XML type, such as `contact`'s `{"contacted": {"player": 2, "name": "Kublai Khan", "civ": "CIVILIZATION_MONGOL"}}`; only the ID is unique, as with duplicate leaders or civilizations allowed two players can share both (2026-11-14).
  - Unit and city rows keep a bare `owner` number, as naming it in every row would swell large replies; `players` maps the numbers.
- An action's reply shows the state at the moment the action was given. A mission is carried out on the following game updates: right after `MISSION_FOUND` the reply still showed the Settler, and the city existed a moment later. Read again before relying on the result.
- A `MISSION_MOVE_TO` longer than the unit's moves continues when the turn ends, as it does for a human's unit.
- `start`, `list`, `wait` and `close` are handled by `SASPilotClient.py` itself and are not in `help`.
- A command's description in `help` is a list of parts, one sentence each, its arguments (`args: ...`) always last.
  - On 2026-12-03 the user found `uipress`'s description, over 2,000 characters on one line, bulky to read. The 14 longest became lists first, and the user asked whether two forms would drift, so all 147 are now tuples in the source, one part per line.
  - [`test_saspilot_help_format.py`](/.github/workflows/tests/source/test_saspilot_help_format.py) keeps that form, and [`split_saspilot_help.py`](/LLM_Helpers/README.md#split_saspilot_helppy) writes a new description given as one string in it.

### Roles

- Each command has a role, shown by `role`: play (what a player sees and does), advice, omniscient (seeing past the fog), create (changing the game beyond play, as the WorldBuilder or `py`), meta (running the session) or settings (`option`, changing the player's own Civ4 and BUG settings, which outlive the game; only `all` allows it, since 2026-11-28). The user's idea, 2026-11-14.
  - Some depend on their arguments: `fog=0` is omniscient; `control` is resolved to its value first, as `control=57` (the WorldBuilder) passed the play role when names were compared (Codex's review, round 32); `screen` is play only for the advisors and Sevopedia navigation without arguments, as `showReplay` passed a player index to native code unchecked (round 33).
- Facts and advice are kept apart, the user's next idea the same day.
  - `play` commands state what the game shows a player, the same for anyone who can see it, and rarely change.
  - `advice` commands weigh facts into a recommendation by a heuristic of ours, which may be wrong and gets tuned as we learn. Each reply names its rule and shows the facts it weighed.
  - A command of its own, `advise`, so tuning a rule never changes the fact commands that replays compare. `scout` lost its ranking to `advise about=scout`; `workers` leaves out the city AI's builds unless advice is allowed, as no screen shows them; `sites` stays play, as the window circles those sites for any player.
  - `advise about=threats` is the user's own rule: avoid an animal faster than you while you are weaker, as animals are strong in SAS and give little. It gives each unit's moves and strength, whether it could attack ours this turn on open ground, the odds both ways (null for an attack that cannot happen, such as by a Settler or across domains, after Codex's review), and `avoid`.
- The session's role decides what runs:
  - `play` gets facts only, which shows what an agent works out by itself; `assist` adds advice, so the log shows which advice an agent asked for; `all`, the default, allows everything.
  - Under `play` and `assist`, fog stays on, and `player=` naming another team is refused.
  - `SASPilotClient.py start --role play` sets it from the first command, and the game banner records it.
  - `role set=<role> lock=1` holds the role until Civ4 closes. `start --role` writes it into the per-run INI, which the bridge applies, locked, before its first request: set by a request after the game was ready, a second client could act first (Codex's review, round 33), and `role set=all` could lift it (round 32).
  - A refusal names the roles that would allow the command.

## Commands by task

The SASPilotUI commands (`uiopen`, `uiread`, `uipress` and the others) are in the guide's [Screens and buttons by name](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#screens-and-buttons-by-name-saspilotui), with the workflow they serve.

### Session, turns and saves

| Command | What it does |
| --- | --- |
| `ping` | bridge revision, PID, whether a game runs, turn, year, active player, whether it is that player's turn, autoplay turns left, map, and the difficulty (`handicap`, `playerHandicap`), as the Victory screen shows it: the user asked whether SASPilot played Monarch or Noble (Noble, 2026-11-14); once the game is won, `winner` gives the team, its victory and whether it is us, as `todo` does |
| `todo` | what waits for orders: cities with an empty queue, missing research, units ready to move with no mission and not automated, and held popups that ask for a choice; also an open diplomacy screen, and a city screen left open over the map (`cityScreen`), as a spy's Investigate City leaves one, and any advisor or other screen left open (`openScreens`) |
| `turn` | what a person sees as a turn starts: turn, year, `todo` and the messages since the previous turn |
| `messages` | the messages the game showed the player at the top of the screen and still lists, such as combat results |
| `reminders` | what the game does not announce but a player would want pointed out, as small checks, each in [Reminders](#reminders); each turn's digest carries them, and `endturn --brief` prints them as `remind:` when they change. `mute=CHECK` or `mute=CHECK@x,y` silences a check or one entry for the session, `unmute=` lifts it (`all` for every one) |
| `endturn` | end the turn, refused while research is unset (with a city and a tech to research) or a city builds nothing, unless `anyway=1`, as Ctrl+Enter ends it in the window; what else was left, such as idle units, is reported under `skipped`; the client then waits for the next turn and prints its `turn` digest, unless `--no-wait`; `--turns N` keeps ending turns until something waits |
| `autoplay` | AI Auto Play for a number of turns; the client waits until they are played and gives the `turn` digest, or returns at once with `--no-wait`, after which `SASPilotClient.py wait` waits |
| `settle` | give every idle group Fortify, else Sleep, else Skip, once per group, as a player does before ending the turn |
| `SASPilotClient.py park` | give every idle group the standing order a person gives once: Workers and Work Boats automated, others fortified where they can be, else asleep, each through `command` or `mission` so the log keeps it (2026-11-28, when 91 units waited at turn 302) |
| `save` | save; through `SASPilotClient.py` a bare name goes to `Saves/single`; an existing file needs `overwrite=true` |
| `menu` | leave the game: with `path=`, load that save in the same process and wait until it is ready (`--no-wait` returns at once); without, go to the main menu. Leaving a Huge turn-305 game crashed Civ4 ([KI#1084](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1084)), so prefer `start --save`, which loads in place and relaunches if the client dies |
| `role` | the session's role, the user's idea (2026-11-14): `play` allows what a player sees and does, keeps fog on and refuses `py`, the WorldBuilder, `fog=0` and actions or reads with another team's `player=`, in `batch` and `profile` too; `assist` adds advice to `play`; `all`, the default, allows everything. `lock=1` holds the role until Civ4 closes, and `start --role` locks it. See [Roles](#roles) below |
| `fog` | switch between the full view (default) and what the active player's team knows or sees |
| `changeplayer` | play another living civilization from now on, as ChangePlayer's Ctrl+Shift+L does, such as to see what only a vote's secretary is asked |
| `look` | turn the window's camera to a plot, a unit or a city; following is on by default since the user, watching the Orleans attack (turn 129 of the turn-0 game, 2026-11-14), asked for it without anyone switching it on (`follow=0` stops it): it makes each `move` and attack look at its destination first, and each order on one of our units or cities (`mission`, `command`, `produce`, `hurry`, `spy`...) look at it, so a person watching sees the action; only our own units and cities, so fog hides nothing more than in the window; `zoom=` sets the camera's distance, 1.0 the far view and about 0.35 a region of cities, as after a religion's founding movie left the view far out (2026-12-10) |
| `batch` | several commands in one request |
| `SASPilotClient.py health` | SASPilot's own state in one reply, the user's idea (2026-11-14): the bridge's tick errors, settings not at their recommended values, this session's errors and `py` snippets, operators present, role and fog, and whether SASPilotConsole follows the client; `problems` lists what needs a look and is empty when all is well |
| `advancedstart` | the Advanced Start screen: the points left and what they buy here, buying and selling back (`buy=UNIT_WARRIOR x= y=`, `sell=1`), `automate=1` and `begin=1`; tested on 2026-12-03 with a city, population, a Warrior bought and sold back, each then listed by `changes` as its tab lists it; `points=custom` gives every player still at 0 about what the Custom Game screen would, without AdvCiv's minimum for a positive grant or SPaH's rule, as a QuickStart game starts everyone at 0, and `points=N` sets ours; `points=` goes alone and needs the create role (2026-12-10) |
| `settings` | the Victory screen's Settings tab: the game being played (difficulty, map script, size and real grid, climate, sea level, map options, speed, era, options, disabled victories), our leader and civilization with traits and unique units and buildings, and the other players, eliminated ones met included, where the Foreign Diplomacy Advisor's Details tab shows the living ones: those met, those not met whose pick at setup was not random (leader, civilization or both, with the possible leaders or civilizations for the random half), and how many were fully random; every leader named with its AI personality as the Sevopedia ranks it. See [What a player knows about rivals not met](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261115T075657.260Z_SAS48_FACING_ISLANDS.md#what-a-player-knows-about-rivals-not-met) |

### Units

| Command | What it does |
| --- | --- |
| `units`, `unit` | a player's units briefly, each with its state (activity, automation, head mission and its target plot, fortify turns, promotion ready; ours only under fog), or every living player's with `player=all`; under fog, another team's units in sight only, by the owner the map shows (a Privateer as a Barbarian), without moves left, experience, level or group, which the play role allows since 2026-11-28; one unit in full, with the missions, builds, commands, promotions and upgrades it can take now, an air unit's `airRange`, and in `missionYields` what a Great Person's missions would give there (the tech and beakers of a discovery, a great work's culture, a hurry's production, a trade mission's gold, an infiltration's espionage, a Golden Age's turns, the Great People it takes, all used by one press, and whether it is offered now, and an Executive's spread cost in gold, Codex's gap audit, 2026-12-10), as each button's hover text tells a player |
| `hover` | the hover text a player reads for units, as plain text: each of ours in one line as the plot hover lists them, or one unit's full hover with `unit=`, or a plot's with `x= y=`; another player's unit only while in sight under fog |
| `mission`, `move` | give a unit's group a mission (`MISSION_FOUND`, `MISSION_FORTIFY`, `MISSION_BUILD data1=BUILD_FARM`...); `move` is `MISSION_MOVE_TO` after a path check; with `append=1` the mission is checked where the queue ends; a unit with no moves left takes a new order too, starting next turn, as in the window (a Worker's replacement queue was refused as "moves left 0", 2026-11-14), except a build: the game drops it, and `mission` then says so, so give it next turn (2026-12-05); a move that has arrived lets go of its order at once, as the group otherwise stays busy while the walk plays and refuses the next order, which made a build or a Found right after a `step` fail until retried (2026-12-06); `MISSION_LEAD` needs `data1=` the unit a Great General joins, and lists the choices without it |
| `path` | the route a unit would take to a plot before ordering it: each step's plot, turn and moves left, and the total turns; `hostilesNear` lists the steps beside hostile units in sight (2026-11-28, after a stack routed past Edirne's 27 defenders lost 10 units) |
| `step` | one plot along the path toward a target, with what that step showed (position, moves left, steps still to go, plots newly revealed, foreign units within two plots), so the next step can react; `move` takes one plot only unless `whole=1`, as moves over several plots go a plot at a time; `whole=1` follows the game's pathfinder, which avoids only enemies in sight, so a Worker sent past where a lion stood out of sight walked next to it (2026-12-05): step unarmed units by hand near animals |
| `group` | a unit's group; `with=` joins it to another unit's group on its plot, as selecting both does, so they move as one; `leave=1` splits it off (until 2026-11-28 a bare `group unit=` split it off, which broke a 41-unit stack meant to be looked at) |
| `flyout` | the map's right-click menu on a plot, as the game builds it for this client's player, through its own `CvGame::startFlyoutMenu`: Select All, Wake All, Fortify All or Sleep All, Move To for the selected units with its turns, each of our units, and in our city its production, hurry and draft items; each item has a token naming what it acts on, such as the selected units for Move To or the city's current build for Hurry, and `token=` applies the item that still has it through `applyFlyoutMenu`, as a click does, as the menu changes with the game (a Settler became trainable between two reads in the first test, 2026-12-10, and Codex's review found that Move To and Hurry act on what is selected or being built); its orders go as net messages, so it works in a network game, except Move To, refused there for `move` (the user's list, 2026-12-10) |
| `command` | a unit command, such as `COMMAND_PROMOTION data1=PROMOTION_COMBAT1`, `COMMAND_AUTOMATE data1=AUTOMATE_EXPLORE` or `COMMAND_DELETE confirm=1`. Deleting needs `confirm=1` or `true`, as the window asks: at turn 90 of the turn-0 game the agent sent `COMMAND_DELETE` to two new Workers meaning to clear their queues, and lost one (a new mission without `append=1` clears a queue). `AUTOMATE_EXPLORE` is refused before turn 30 or with fewer than 2 cities (`EXPLORE_BY_HAND_TURNS`, `EXPLORE_BY_HAND_CITIES` in `SASPilotHeuristics.py`) unless `anyway=1`: in the first try-to-win playtest an automated Scout left the area the plan needed and died |
| `odds` | the combat odds the window shows when a unit is pointed at a plot: the defender the game would pick, strengths, and the chance to win in per mille |
| `targets` | the plots a unit could pick for an interface mode from `unit`'s `targetModes` (recon, air bomb, air strike, rebase, paradrop, airlift, ranged attack, nuke), as the window highlights them, with the mission to send; under fog, revealed plots only. Without `mode=`, the unit's modes. A Jet Fighter's recon flew this way on turn 285 (2026-11-14) |
| `scout` | each plot a scout could step to now, with how many unknown plots it would reveal, its defense bonus and the animals and barbarians seen within two plots, in a fixed order; the choice stays the agent's, as automated exploring lost a Warrior that fought on at 15 HP. Its ranking moved to `advise about=scout` with the facts-versus-advice split. `frontiers` gives the nearest known land of our landmass bordering the unknown, by distance from the unit, as far targets: at turn 60 of the 2026-11-19 validation run every step around the Scout revealed little and it drifted back toward home, while a pocket inside Sitting Bull's land 2 plots away still hid his city Cahokia, found 2 turns later; for a ship, the frontiers are reachable water it may enter, such as coast for a Work Boat (2026-12-10) |
| `seareach` | where a ship can still explore: per direction (north, south, east, west of it), the unknown coast its pathfinder reaches and in how many turns, marked when it lies in a met rival's waters, and the nearest reachable unknown coast as `recommend` (crossing a rival's waters toward the unknown is fine, touring its known shore is not); a failed path means no route through revealed plots, not ocean, as unrevealed water may connect |
| `builds` | what a unit could build on a plot, with turns, the improvement or route, and the improvement's yield change; a chop's hammers and the city they go to; `cityEffects`, each nearby city's happiness and health change as the build's hover lists them, such as 0.50 health lost to a forest chop (under fog only on a plot in sight); with `refused=1`, also each build the plot refuses and why, in `CvPlayer::canBuild`'s order: the plot's own check first (an improvement the plot cannot have, a feature that unclaimed land cannot have removed (advc.119; in SAS a road drains Marsh, which is why a road at 26,28 of the turn-0 game was refused), or another team's land), then a missing tech, a missing feature tech, and gold with inflation, nothing for a build already begun. The first version asked the tech first and took the XML gold cost (Codex's review, round 32) |
| `buildsteps` | a Worker's plan over several plots in one order, as shift-clicks queue it: `steps=BUILD_ROAD@99,26;BUILD_FARM@100,27` moves to each plot and builds there in order, each through `mission`'s checks; replaces the queue unless `append=1` |
| `workers` | planning Workers by hand instead of automating them: without `city=`, each Worker with its mission, per city the worked plots left unimproved and the city AI's three most valued builds, and per leader we can trade with whether their capital is on our trade network (a missing road link means no foreign trade routes); with `city=`, each plot's terrain, feature, bonus, river, improvement, route and yields, the city AI's best build and value (`getSASPilotCityBuildsJson`, as Python had no getter), and every improvement a Worker could build with its yield change and turns. The AI's choice is a reference to compare with, as the user wanted SASPilot to decide as a player (2026-11-14); as advice no screen shows, it is left out unless the session's role allows advice |
| `spy` | what a spy could do where it stands, as the espionage popups offer it: the plot's owner (`target`), our points against that team, and each affordable mission with its cost and targets; run one with `mission=MISSION_ESPIONAGE data1=<mission> data2=<data>`. An empty list with few `points` means no mission is affordable, as at Madrid with 40 points against Kublai (2026-11-14); `blocked` names why a spy can do nothing this turn: it moved (a spy acts only on a turn it has not moved), attacked, or the target team sees it |
| `greatpeople` | Great People planning: the threshold, per city its points, points per turn, rate modifier, turns left, the raw points from buildings and from specialists (`fromBuildings`, `fromSpecialists`, through the city screen's own breakdown collector, `collectGreatPeopleBreakdown` in [`CvMainInterface.py`](/Assets/Python/Screens/CvMainInterface.py), since 2026-11-29) and the mix of types with each one's chance (`chancePctX100`), as the city screen's bar shows; and the techs whose first discoverer gets a free Great Person that nobody has yet |

Units are renamed with `rename`, under [Cities](#cities).

### Cities

| Command | What it does |
| --- | --- |
| `cities`, `city` | a player's cities briefly; one city in full, with what it can train, construct, create, maintain or hurry now, and as the city screen shows them its trade routes (each partner and the commerce it brings), defense and bombard damage, and Great People progress. The user asked at turn 141 of the turn-0 game whether SASPilot had the city screen's details: London then traded with York for 1 commerce and, after Currency, with Pericles's Sparta for 3, as foreign routes need foreign cities we have seen. Since 2026-11-28 also the production panel the user listed: production per turn with modifiers, overflow, chopped production, the draft and each hurry's costs, whether a civic allows it and the anger it leaves; and `starvesInTurns`, when a starving city loses a citizen |
| `city detail=brief` | the buildings, what they, the specialists, the trade routes and the resources give in total, as the city screen shows it, and the city's yields, growth, production, happiness and health, about an eighth of the whole reply. `wbcity` answers so too, unless `detail=full` |
| `city detail=conditions` | why a city is unhappy, happy, unhealthy and healthy, as the city screen's tooltips list it: each source, such as `OVERCROWDING`, `HURRY` with its turns left, `CIVIC` with the civic, `WAR_WEARINESS`, `BONUSES` or `POPULATION`, and its amount. The tooltips are built in C++ from more than a dozen sources each, the unhappiness stepwise from percentages, so the DLL runs the four tooltip functions with a record list (`getSASPilotCityConditionsJson`) and each line is the tooltip's own. Added on 2026-11-28 after the user asked whether advisors' hover details were covered; on the Asoka save Aachen's lines matched its tooltips line for line and add up to the city's totals |
| `culture` | our cities' culture as the city screen's Culture Breakdown shows it, through the screen's own collector (`collectCultureBreakdown` in [`CvMainInterface.py`](/Assets/Python/Screens/CvMainInterface.py)): per city its level, base sources, modifier, Build Culture and No Espionage's transfer, rate, progress, threshold and turns; `detail=pressure` adds the strong plots under a rival's culture, as the plot hover shows the shares and the `borderPressure` reminder lists them, and the culture buildings it can build (2026-11-29) |
| `citizens`, `work`, `specialist`, `emphasize` | the city screen: worked plots, specialists, citizens left unassigned, governor, Automate Production and emphasis buttons, and the clicks that change them; a plot claimed from another city brings that city's screen too (`claimedFrom`), as its freed citizen waits unassigned until its governor runs |
| `produce`, `hurry` | set or append a city's production, train a unit again and again (`repeat=1`), or let the AI choose it (`automated=1`), as the city screen's button does; hurry it, or without `hurry=` list the ways with their gold and population costs (gold needs Universal Suffrage, population Slavery) and what each carries into the next build, as BUG's Whip Assist shows it beside the production bar (`overflowProduction`, `overflowGold`, read with the bar's own call and option; Codex's gap audit, 2026-12-10). A Settler below pop 2 (`SETTLER_MIN_POP`) is refused unless `anyway=1`, as it stops the city's growth: queued at pop 1 in the first try-to-win playtest, it froze Persepolis for 23 turns |
| `dequeue` | remove one entry from a city's build queue by position, as clicking it in the city screen does |
| `rally` | a city's rally point, where the units it trains go by themselves: `rally city=Rome x=53 y=28`, `clear=1` |
| `draft` | draft a unit from a city's citizens, as the city screen's draft button does |
| `trainable` | the units a city can train now, for value per hammer: turns, cost, strength, moves, strength per 100 hammers, and what strength leaves out (first strikes, collateral damage and reach, withdrawal, bombard, city attack and defense, bonuses against unit types). The user's advice at turn 100 of the turn-0 game: weigh strength against cost, as an Axeman for 35 hammers is strong early, and the effects, as a Trebuchet's strength is low. Axeman and Spearman gave 1428 per 100 hammers, the Longbowman and Catapult 1000 |
| `buildable` | the buildings a city can build now, with cost, hammers already in each, turns, and the happiness, health and culture each gives there, fastest first; `trainable` is the same for units |
| `limits` | happiness and health, the two limits on growth, and where more could come from: per city the happy and health margins and turns to grow, which binds first, what our traits give, the resources giving either with our status and the tech that lets a city use one, the buildings giving either that a city can build now or after one tech, and state religion (the religions in our cities, the happiness our civics give). The user named happiness this game's focus at turn 54 of the 2026-11-19 validation run; it showed +1 from a state religion (Paganism, in Cork only) and the Gold at 20,14 inside the next site's radius |
| `rename` | rename one of your cities or units, as a click on its name does |

### The map and city sites

| Command | What it does |
| --- | --- |
| `plot`, `plots` | terrain, feature, bonus, improvement, route, owner, yields and units of one plot or of a square of plots; `plot` also gives each player's share of the plot's culture as the plot hover lists it, in its order, the owner first, at 100% when no other share shows, then the viewer, `cultureShares` (56% ours and 43% Pacal's at (22,28), turn 65 of the first try-to-win playtest, as in the user's screenshot); with fog on, only what the team knows, the shares only on a plot it sees now (see [Playing as a person would](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261113T225901Z_SMALL_PANGAEA.md#playing-as-a-person-would)). Center `plots` on `x=` and `y=`, or use `unit=` or `city=` with `radius=` |
| `grid` | an inclusive rectangle, the area around a place (by default the selected unit, the open city or the capital) or the whole map (`all=1`), with canonical plot coordinates, terrain, fog and optional trade-network edges. See [Plot grid and trade network](#plot-grid-and-trade-network) |
| `map` | a text map of the known world, one character per plot: `C` our city, `c` another's, `~` water, `^` peak, `h` hills, `f` forest or jungle, `x` another's land, `u` one of our units, space unknown; under fog, only revealed plots, with their last-seen owners. Made for an opening's scouting and city sites: at turn 25 of the turn-0 game only 150 of 3168 plots were known; `layer=` draws one thing instead: `owners` (each land plot's owner, to read border shapes), `resources`, `food`, `production`, `commerce` or `units`, with a `legend` |
| `routes` | a text map of the player's land, one row per map row from the north: `C` city, `#` railroad, `=` road, `.` own land with no route, `~` own water, `x` another's land, `?` unrevealed under fog; plus each city's connection to the capital. Under fog, only our own team: `player=` naming a rival still drew the map's edges from all its plots and listed its cities (Codex's review, 2026-11-14) |
| `resources` | every resource the team knows of, with its owner, improvement and each build that connects it, with the build's tech and whether we have it: at turn 37 of the turn-0 game it showed that SAS's Agriculture opens the Banana's Plantation and five more resources nearby, so Agriculture went ahead of Masonry (the user's advice: check resources first). `connected` on our own plots says whether the plot supplies its resource: at turn 90 the Banana, the Copper and two Pigs were improved but unconnected, with no road from their plots to a city, which the user saw before the agent did; each with its happiness and health and how many we already have available (`weHaveAvailable`), as a second source adds only its plot's yields |
| `geography` | the map as our team has seen it, with takeaways: land, water and ocean seen, each landmass with its owners, cities, unowned land and whether fully explored, landmass count with mean and median size of explored ones, the bonus mix on seen plots, met rivals sharing our landmass and open borders; the map settings and the AI's land- or naval-heavy reading; the script's World Picker preview. See [Map composition and contact](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261115T075657.260Z_SAS48_FACING_ISLANDS.md#map-composition-and-contact); `settings` quotes the map script's own description and every one of its options with this game's value (`mapOptionsAll`), defaults included, such as SAS_Large_Facing_Islands' east-west coast lanes |
| `directions` | what is known in each of 8 compass sectors around a city: good and poor land, fresh water, resources, rival plots and the unknown edge, with a rough value, so scouting and new cities go where the land promises more. The user's idea after the Warrior walked into tundra the map already showed (validation run, 2026-11-19) |
| `shore` | a plot's relation to water for choosing a city site: coastal (can build ships), fresh water, river, lake, adjacent water and ocean plots, and for a Farm whether the plot is irrigated or can take irrigation now; revealed plots only |
| `sites` | the recommended city sites the window circles for a selected Settler, with found value and path turns |
| `plansites` | city sites planned ahead without a Settler: each revealed legal site of our landmasses with the AI's found value and what the empire's shape needs, each field and priority as in [City sites](#city-sites); `spread=N` keeps sites N apart, `with=BONUS_FISH,BONUS_WHALE` keeps the sites whose radius holds every bonus named, each with `freshWater` and `hill` for its city plot; `legal=1` adds the sites the AI rates 0 near our cities. The AI's value is a reference, not the answer |
| `sitecompare` | `sites=21,34;22,37` compares city sites plot by plot: each site's city plot and its radius counted as `goodLand`, `weakLand` (no natural food, such as desert), `dead` (peaks), `seafood`, `coast` and `unknown`, from what the player has revealed, and the plots each pair shares, so a capital taking a later city's hills shows before founding; `canFound` is null for an unrevealed city plot |
| `potential` | what each revealed plot of a square could yield once improved: today's yields, and every improvement the player could build there with its yields and whether it can start now (false: a tech away); counts today's techs, so later tech bonuses are left out, and under fog skips builds only a hidden bonus allows |
| `mark` | a sign with text on a plot and, by default, dots over its city radius, so a candidate city site shows on screen; `grid` lists the marks too, so the agent's analysis and the screen show the same sites; `clear=1` removes them. The user's idea in the scouting trial (2026-11-14), when the agent compared sites only in JSON and the user could not see which plots it meant. `color=contrast`, the default on one of our cities, picks the colour farthest from our civ's colours (see [Dot-map colours](#dot-map-colours)). Cosmetic: nothing in the game changes |
| `signs` | the map signs the player sees (theirs and those for everyone), with plot, caption and owner, including the user's own |
| `borders` | land borders in numbers, to pick a front: per player whose land we have seen, their land plots, our frontier with them and theirs with us, whom else their land touches and by how much, and their seen cities nearest ours with distance and coast. Sorted by our frontier |
| `bfc`, `territory` | the World Advisor's BFC 1 and BFC 2 tabs, per city: its fat cross's plot shapes (water, peak, hill, flat, river, lake, coastal land), terrains, features, resources, improvements and routes as we know them; and the Territory tab: the same counts over all our land, split into within our cities' fat crosses and outside. Counted by the tabs' own code on a copy of the screen, as `timeline` does; for `territory` the counting was split from the tab's row building on 2026-11-28 (`collectTerritoryCounts`). Debug Mode reveals all plots to the tabs, but to these commands only with `fog=0`: Codex found it counting plots the team never revealed |

### Research

| Command | What it does |
| --- | --- |
| `research` | the techs available now with turns, and the queue; or research a tech, queueing missing prerequisites first, `append=1` to add. `effects=1` adds each tech's rules and unlocks; `ahead=N` lists every tech at most N techs away, with the techs on the way, OR alternatives, unlocks and the met players seen to hold it; `rivals` gives each met player's current research when espionage shows it. Without args each available tech comes with its case, as in [Tech cases](#tech-cases) |
| `tech` | one tech's effects and requirements, with the selected team's cost, progress and missing immediate prerequisites, and its `path`: every tech still to research, prerequisites first, in the order `research` queues them, with beakers and turns each and in total. Effects say `leadsTo` for later techs and `prerequisite` for what it unlocks |
| `techs` | the tech market across the players met: each tech we lack that a rival holds, with its cost, whether SAS's XML lets it be traded at all (`bTrade`, off for 32 techs such as Bronze Working, Engineering and Chivalry), and per holder whether it can go in a deal, the AI's refusal and whether it will talk; then what we could give each, with the gold each could pay at once (`maxGoldTrade`, the tab's coin column); and `nobodyHas`, the techs we can research that none of them holds, with `unseenPlayers` counting met players whose techs the fog hides. Under fog, as the Foreign Advisor's tech tab shows it. The user pointed out at turn 139 of the turn-0 game that the agent kept researching techs every neighbour had, which trade buys far cheaper, while a tech nobody has trades to several leaders; at that turn Navigation was the only one |
| `bulbs` | the tech each Great Person would discover now, and the one after the research queue when the queue changes it, as the Technology Advisor's bulbing indicators show |
| `rivaltechs` | met rivals' tech trees beside ours, as the tech screen shows who knows each tech: with one rival, what they know, could research next, have that we lack and lack that we have (each with its XML trade flag), and races with our research; `layout` lays the tree out by tech-screen column with who knows each tech, overlapping several rivals with `with=8,3` or `with=all` |
| `obsolete` | the units and buildings our techs made obsolete, with how many we still have, and what each tech we could research now would make obsolete |
| `freetech` | choose a free tech such as the Oracle's, while one is owed |
| `graph` | the tech tree, promotion prerequisites, unit upgrade paths, current diplomatic relations or completed-turn Info graphs as JSON. See [Graph queries](#graph-queries) |

### Empire, economy and policy

| Command | What it does |
| --- | --- |
| `player`, `players` | gold, rates, research, civics, religion, counts, wars and the techs its team knows (under fog only where `canSeeTech` allows, as the Foreign Advisor shows them; added 2026-12-06, as the first try-to-win playtest could not count techs per save); one player or all. Under fog, `players` gives other teams' players only once met, with their ID, name, civilization, team and whether alive, as the scoreboard does: it gave every civilization in full, unmet ones included (Codex's review, round 32). A living met rival also comes with its civics, as the Foreign Diplomacy Advisor's Details tab shows them (2026-11-22, [KI#1110](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110)'s tab audit) |
| `civics`, `sliders`, `religion` | the civic options with what can be adopted, the commerce percentages, the state religion; each also makes the change. `religion` gives each candidate faith with our cities that have it (where its happiness applies), our holy city of it, and the met civs whose state religion it is (`sharedWith`) or who follow another (`otherFaithOf`, a diplomatic cost of about -3 to -4 the user recalled), as a state religion trades happiness against diplomacy. Added when the validation run chose Paganism over Hinduism, founded in Cork, for Cyrus, the strongest neighbour, who went to Pleased (+4) |
| `finance`, `domestic`, `military` | the Finance tab's three panels, commerce, income and expenses, from the tab's own `collectFinanceData`; the Domestic Advisor's per-city overview, with `coastal` per city and a `summary` (cities, coastal, unhealthy or at the health cap, unhappy or at the happy cap, starving), as the user asked at turn 156 of the turn-0 game how many coastal cities we have and which cities need health, and from the advisor's other overview pages each city's defense %, garrison, revolt chance in per mille (Orleans's 9.2% at turn 139 had been learned only from a turn message), food stored against the growth threshold, war weariness and the turn founded; at turn 157 they showed 16 units idle in Orleans and one in London; the Military Advisor's units by domain and place, wounded, upgradeable now with the cheapest cost, Great General progress and walls |
| `domestic` | the Domestic Advisor's Overview 1 per city, since 2026-11-28 from its `collectOverview1Row`, which the table draws from too, plus what the table does not show (food stored, growth threshold, war weariness, turn founded, culture and Great People progress, coastal, the queue's first order) and an empire summary. Before, the command computed its own fields and had drifted from the table: its maintenance left out inflation, which the table and the main interface add (advc.004), so Aachen showed about half its 32 gold. Its `turns` became `productionTurns`, the table's getter, null when the table leaves the cell blank, and the revolt chance is the table's rounded figure in per mille |
| `domestic page=2`, `3`, `4` | the Domestic Advisor's Overview 2 (food, production and their stores, happiness and health with their parts, yield, commerce and trade route modifiers), 3 (culture and Great People progress, thresholds, rates and turns, and the maintenance, war weariness, unhealthy population, military, space, air, nuke and espionage defense modifiers) and 4 (founding year, real population, corporation headquarters and active corporations, free experience, specialists, angry citizens, coordinates) per city; under fog only for our own team, which plain `domestic` did not check either until Codex's review. The tables computed each cell as they drew it, so each page's values now come from its `collectOverviewNRow`, which the table and the command both read (2026-11-28); Aachen's rows matched the tables cell for cell |
| `finance detail=sources` | the Finance tab's tooltips by source: unit cost with paid and free units, supply, city maintenance by distance, number of cities, colonies and corporations, each civic's upkeep, deal gold per player, inflation, specialist gold; and per player met the trade routes' commerce and count, or what blocks them as the trade tooltip says, with `canTrade`, the game's own rule (`ANARCHY` added, as the tooltip misses AdvCiv's advc.124, Codex's review). The DLL runs the tooltip functions with a record list (`getSASPilotFinanceJson`, `getSASPilotTradeJson`); every figure matched the tooltips on the Asoka save. Under fog, another team's finances are refused, plain `finance` included. The Military Summary's tooltips are the unit cost and supply ones, the Great General's progress, which `military` gives, and the unit count's, which AdvCiv emptied (advc.086) |
| `espionage` | the espionage screen: per team met, our points against it, our spending weight and its counterespionage against us; `team=` with `weight=` sets a weight |
| `corporations` | the Policy Advisor's Corporations tab: per corporation its founding turn, the unit that founds it, the resources it consumes and produces and its output per resource scaled to the map size, in hundredths; per city of ours its headquarters, the corporations in it, active or not, with what each gives the city now, and the gold the city pays for them (`maintenanceX100`). That gold first came out about half the tab's figure (Aachen 11 against -21): `calculateCorporationMaintenance` is before inflation, and the tab adds the city's maintenance modifier and inflation, as the command now does. It is an estimate of the tab's sum, as the tab rounds each corporation's share down before adding them, and the per-corporation figures cannot be read one by one from Python |
| `environment` | the World Advisor's Environment tab: warming severity, our pollution by source, offsets, impact and threshold, the world's, our share of the responsibility, the warming index, expected events per turn, the events so far and our anger from warming from 2%, as the tab shows it, with the tab's Debug Mode-only values only in Debug Mode with `fog=0`. From `collectEnvironmentData`, split from the tab's drawing on 2026-11-28, so its formulas exist once; on the Asoka save every number matched the tab's labels |
| `yourdetails` | read or change your four names during a game, as the Esc menu's Your Details does (`leadername=`, `civdesc=`, `civshort=`, `civadj=`), and the other players learn them as the dialog's OK sends them; bare, it reads them. Each name takes 1 to 32 characters, as in the dialog. Refused in a network game, as it was not tested there; before a game, `setup` writes a slot's names. Added after an agent renamed itself "SASPilot" by clicking the dialog's text box and OK by their pixels (2026-12-05) |

### Diplomacy and trade

| Command | What it does |
| --- | --- |
| `diplo`, `reply`, `contact` | the diplomacy screen as the window shows it: the AI's line, the numbered replies and the screen's number; `reply n= screen=` answers one as a click does, refused if the screen has changed since, and `comment=` names the reply instead of its number (`comment=COMPLETE_DEAL`), which is safer: at turn 128 of the turn-0 game the agent sent `n=1` meaning "What would make this deal work?", but with only our Pig on the table the list was FISH_FOR_DEAL, GIFT, and the Pig went to Gilgamesh as a gift; `contact` opens the screen with a leader, and with `give=`/`take=` on its trade table with that deal on it |
| `trade` | the diplomacy screen's table with another player: what each side could give, the AI's refusal reason per item (`DENIAL_` type), and its attitude, with the fields in [Trade fields](#trade-fields) |
| `table` | change the deal on a trade table already open, item by item: `give=` and `take=` add to our side and theirs, `remove=` takes off; gold takes the new amount. The table opens again with the changed deal |
| `propose` | propose a deal to an AI, as the Propose button does: `give=[...] take=[...]` with items as `trade` lists them; an accepted deal is made. A tech taken that makes a unit queued or with hammers stored in our cities obsolete is refused unless `anyway=1`: the game then turns the order into an upgrade the city can build, hammers included, or else drops it and leaves the hammers banked for a unit that can no longer be built (`CvCity::doCheckProduction`); the `cities` reminder names such techs on offer too, which covers `price ... accept=1`: in the first try-to-win playtest (2026-12-05) Construction from Mao made the Archer obsolete, and the Archers Pasargadae (5 hammers) and Susa (9) were building left their queues unwarned |
| `SASPilotClient.py price` | an AI's price, as "What do you want for this?" gives it: `price with=2 take=["TRADE_TECHNOLOGIES:TECH_MACHINERY"]` puts the items on the table, reads the counter-offer and leaves with nothing agreed; `accept=1` takes it (reported as `acceptSent`: read the result back). It stops if another leader's screen or a new conversation takes over. A client-side sequence of `contact`, `diplo` and `reply`. It leaves by Reject or Never mind before Exit and checks a second later that the screen stayed closed: Exit straight from a trade table after a refusal reported it closed, but the table came back and blocked the next call (2026-11-14) |
| `SASPilotClient.py leave` | click through diplomacy screens that only inform (thanks, a cancelled deal, a war declaration) with their exit reply, as a person does, and stop at the first screen with a choice (a deal, peace, a demand), returned for the agent to answer. On turn 289 (2026-11-14) Kublai's declaration, a thanks and two cancelled deals queued up one after another, each needing a `diplo` and a `reply` |
| `deals` | our running deals, as the Foreign Advisor lists them: the leader, the turn each began, `turnsToCancel` and what each side gives. A resource we export leaves our network, as `CvPlot::updatePlotGroupBonus` subtracts the capital's exports, so `resources` shows it unconnected: at turn 125 of the turn-0 game the mined Iron beside London read unconnected for seven turns, and `deals` showed it had gone to Gilgamesh inside the turn-118 Pig sale |
| `canceldeal` | cancel one of our deals as the Foreign Advisor's cancel does: it raises the window's `BUTTONPOPUP_DEAL_CANCELED`, which `answer` confirms (`CANCEL_DEAL`) or declines; refused when `CvDeal::isCancelable` refuses it: before `turnsToCancel` reaches 0, and for a vassal deal by its rules, as a master can never cancel one while a capitulated vassal can leave only once it may revolt. The Iron came back at turn 128 this way |
| `bonustrade` | the Foreign Advisor's Bonuses tab: our resources with how many we have and who would import each, and per leader met whether our networks connect, the most gold per turn they would pay, and what they would import, will export, won't export and we don't need, by the tab's own tests (CvForeignAdvisor.drawResourceDeals). The user advised trading spare copies actively (turn 111 of the turn-0 game, 2026-11-14): asking leaders one by one with `price` had found only that nobody wanted a Pig, while the table showed Louis importing Wine, our second copy, which then sold for 4 gold a turn. The hover's per-resource price ("Will import: Pericles (6), Zara Yaqob (8)" over Rice, from `CvPlayerAI::AI_goldForBonus`) is not exposed to Python; `price` gives the price of one deal |
| `relations` | per player met: attitude, will to talk, war, treaties, open borders, defensive pact, closest city distance, cities within 10 plots, score, power (fog off), and `viewsOf`, each leader's attitude toward every other, which is not symmetric; the other fields are in [Relations fields](#relations-fields) |
| `foreigndetails` | the Foreign Diplomacy Advisor's Details tab: per living player, ours first, then those met, then the others, its leader, civilization and traits, its four names (`name`, `civName` for the short description, `civDescription`, `civAdjective`), and for one met its state religion, civics and favorites, with the R# and C# attitude modifiers; for one not met only what the setup reveals. A leader or civilization can appear on several rows, as a game may hold it more than once; each row is one player, by ID. Read through the tab's own `collectForeignDetailsRows` since the tab was made, 2026-11-29 |

### Rivals, war and standings

| Command | What it does |
| --- | --- |
| `wartargets` | war targets and threats side by side: per player met, power, frontier, nearest city, war, their attitude toward us, and the diplomatic cost of a war on them (who would be angered or pleased, who would join if asked, pacts and masters). `threat` flags a rival at least as strong as us that dislikes us, however far |
| `rivalcities` | seen rival cities near ours: population against ours, capital, coast, defense bonus, defenders when the plot is in view, bonuses we lack, and a food and production estimate from the tiles seen |
| `scores` | the SAS Info screen's Score tab: per player met and ourselves, score and its change since last turn, techs known, land share in per mille, power and power per city where the demographics are visible, cities seen, state religion and holy city, vassal status, will to talk, and research where espionage shows it. The user pointed to the tab at turn 150 of the turn-0 game: it showed at once that we knew 27 techs against 29 to 37 for every rival. Also every other column of the tab: traits, land to the hundredth of a percent, masters and vassals, and per rival the power ratio, attitude and its value, worst enemy, war, peace treaty, trade network, open borders, defensive pact, golden age or anarchy and our espionage weight; checked column by column against the tab at turn 200 of a Large autoplay (2026-11-15). `sort=<field>` or `sort=-<field>` sorts as a column header does. Read through the tab's own collector, as the note below the table says |
| `demographics` | the Info screen's Demographics tab, all nine rows: soldiers, land, population, economy, industry, agriculture, happiness, health and net trade, with our value and rank, and the rivals' best, worst and average, under fog by the tab's own rules (rank among met players, best and worst among those whose demographics we see, average above 3 rivals, rounded). Since 2026-11-28 read through the tab's own `CvInfoScreen.collectDemographicsData`, as `scores` is: it had copied the tab's rules and given six rows; a best or worst is now `{player, value}`, the player null when unmet and the value null where the tab shows '?' |
| `world` | what every player can know, met or not: world wonders with their year, projects, national wonders seen, the Top 5 Cities, rivals alive and met, religions with date and influence, corporations, and vote sources with builder, religion and total votes, each member's votes and status, and each resolution with the votes required and possible and whether it passed, as the Victory screen's Members and Resolutions tabs show them; owners named only where the game's screens name them. See [What a player knows about rivals not met](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261115T075657.260Z_SAS48_FACING_ISLANDS.md#what-a-player-knows-about-rivals-not-met) |
| `personalities` | the leaders of this game side by side, ours first: state religion, favorite religion and civic, and how each ranks among all leaders in war odds, attitude, victories and the rest |
| `battles` | the Military Advisor's Battles tab: our battles, newest first, with the turn, our outcome (won, lost, retreated, theirRetreat), winner and loser or attacker and defender with their unit types, the plot with terrain, feature, hill or peak and city context, strengths times 100 at the start, maximum and end, a unit captured after it, and each side's experience and Great General; `since=`, `limit=`. Added after the 2026-11-22 tab audit found no command for the tab ([KI#1110](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110)) |
| `composition` | the Military Advisor's Composition tab: our units that can fight, counted by unit type, combat type and promotion, most first; counted by the tab's own `collectCompositionData` on a new advisor object, since 2026-11-28 |
| `victory` | the Victory screen's Victories tab per valid victory: score and turns left, rivals left and met, domination shares needed against ours and the best met team's, Legendary cities needed with our best cities' culture and turns to it, space parts against the one best team the tab picks and each met team's launched ship (its arrival in turns for ours, or without fog; `todo` lists launched ships too, since a rival's win went unseen on 2026-11-28); and the world totals its percentages imply (population and land plots, unmet players included) |
| `spaceship` | the Spaceship screen for our team, through the screen's own collector (`collectSpaceshipData` in [`CvSpaceShipScreen.py`](/Assets/Python/Screens/CvSpaceShipScreen.py)): per part built, maximum, required to launch, in production, done and whether it can be built; `canLaunch` with the success chance and travel time beside the Launch button, or once launched `arrivesInTurns` and `arrivalTurn` (2026-11-29) |
| `launch` | launch our spaceship as the Spaceship screen's Launch button does: it opens the game's own confirmation, `BUTTONPOPUP_LAUNCH`, held like other popups, which `answer button=LAUNCH` confirms and `NOT_NOW` declines; the DLL offers `LAUNCH` only under the popup's own conditions (2026-11-29) |
| `timeline` | the Info screen's Timeline tab as entries, newest first, through the tab's own filter: met players' era changes, first discoveries, Great People and cities founded where seen, plus public announcements (religions, corporations, world wonders) in faraway form; each with turn, date, text, kind, its player once met and `public`. `since=`, `find=`, `public=1`, `limit=` |
| `statistics` | the Info screen's Statistics tab: minutes played, cities built and razed, religions founded, units built, killed, lost and current, buildings built; from `collectStatsData`, split from the tab's drawing on 2026-11-28 |
| `topcivs` | the Greatest Civilizations screens our team saw: `history` from the replay messages the save keeps (turn and the row the Timeline shows), the latest one, our rank in it and whether the screen is still up; see [Greatest Civilizations](#greatest-civilizations) |
| `changes` | the World Advisor's Changes tab: Advanced Start purchases and WorldBuilder edits, newest first, with the plot and the values before and after; its rows and what may be seen are the tab's own (`getChangesHistoryDisplayGroups`); compared with the tab after an Advanced Start, all 13 rows were the same (2026-12-04) |

- `scores` and `demographics` read the Info screen's Score and Demographics tabs through the tabs' own collectors since 2026-11-28, `CvInfoScreen.collectScoreRows` and `collectDemographicsData`, which the tables draw from too, rather than copies of their rules.
  - The rule behind it, reading a screen's figures through its own code, is the guide's [Screens' own figures](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#screens-own-figures).
  - `scores` lists every player the tab lists, `met` false and no name for one not met, and its power ratio rounds as the tab's three decimals do.
  - Codex's review: under fog, Debug Mode no longer reveals through either; the Score tab no longer drops every rival while the HUD scoreboard is minimized, a scoreboard setting it had borrowed; and its cities seen are counted for the perspective's team.

### Game data and the Sevopedia

| Command | What it does |
| --- | --- |
| `info` | any XML info by type, such as `type=UNIT_WARRIOR` or `type=BUILDINGCLASS_PALACE`: every simple getter of its info object, which is the data the Sevopedia shows |
| `types`, `pedia` | the XML types of one kind, and a type's Sevopedia text: its name and the effects text the DLL composes |
| `pediapage` | everything a Sevopedia page or chart shows, panel by panel, without opening it; see [Sevopedia pages](#sevopedia-pages) |
| `pediasearch` | the Sevopedia search's matches for `text=`, read through the screen's own filter: in the Index with each match's kind, or in one list such as `category=PEDIA_UNITS` with the headers they stand under |
| `uniques` | a civilization's unique units and buildings, each with what it replaces and what differs, such as the Legionary's `TERRAIN_PLAINS +20/+10` and free Combat 2; see [Sevopedia pages](#sevopedia-pages) |

### Popups and screens

| Command | What it does |
| --- | --- |
| `popups` | the active player's popups held back from the window, plus any displayed or queued; see [Popups](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#popups) |
| `answer` | answer a held popup as if one of its buttons were clicked: `id=` from `popups`, `button=` by number or name (`button=RAZE`), `text=` for an edit box; a random event's `about` gives its story and each choice's label and effects, and a Python popup's its question, with the buttons named by their text; a secretary's choice of resolution gives each in full, releasing a colony the cities each button gives up, and a vassal's tribute the bonuses on offer, where an AI vassal that refuses is at war with us |
| `closepopups` | drop held and queued popups, all or of one `type=` |
| `closescreens` | close the screens left open in the window, all or one `name=` as `todo`'s `openScreens` names it, as Esc or their Exit button does: SASPilot could open an advisor with `control` or `screen` but not close it, and the user saw a Foreign Advisor left open by a test (2026-11-14). A screen whose Python object has no `getScreen`, such as the Spaceship screen the Victory screen's View button opens, is found and closed by its ID under its `CvScreenEnums` name, `SPACE_SHIP_SCREEN`, since 2026-12-03, when it stayed up while `todo` and `closescreens` saw none. Closing a city screen that an advisor's city row opened brought that advisor back a moment later (the Domestic and World Advisors, 2026-12-03), so a second `closescreens` may still find it |
| `control` | any `ControlTypes` entry, as its hotkey would: `CONTROL_DOMESTIC_SCREEN`, `CONTROL_WORLD_BUILDER`, `CONTROL_QUICK_SAVE`...; a number works too, and the role check resolves it first, as `control=57` (the WorldBuilder) passed the play role when it compared names (Codex's review, round 32) |
| `screen` | call a `CvScreensInterface` function, such as `name=pediaJumpToUnit args=[29]`, to show an advisor or Sevopedia page in the window; under `play` and `assist`, only `show*` and `pedia*` functions, without the WorldBuilder's and the debug screen, as `name=WorldBuilderRevealAllCB` would reveal the map; a Foreign Advisor tab opens by advisor and key (`name=showForeignAdvisorTab args=["foreigndiplomacy","GLANCE"]`), a click a player makes; before 2026-11-30 `showForeignAdvisorScreen` took a number shared by both advisors, now a page of F4 alone ([KI#1110](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110)) |

### Editing the game and testing code

| Command | What it does |
| --- | --- |
| `wbplot` | change a plot, or every plot within `radius=`, as the WorldBuilder does: terrain, feature, resource, improvement, route, river, owner, what players know of it, landmark; with `x=` and `y=` alone, what its hover says there, as `hover`; see [WorldBuilder edits](#worldbuilder-edits) |
| `wbunit`, `wbcity` | add, change or remove units and cities, as the WorldBuilder does; `wbcity improve=IMPROVEMENT_X` puts that improvement on every plot of the city's radius that the owner holds, has none and can have it by the game's rule (2026-12-10) |
| `wbplayer` | a player's gold and techs, its wars, vassalage and extra attitude, and a random event to start |
| `wbgame` | the whole game: start year, knowledge of the map, every plot's kind, another map (`regenerate=1`), saving it as a scenario, and the WorldBuilder's window and modes |
| `py` | run Python inside the game |
| `swap` | put the changed functions of an edited Python file into the running game, to try an `Assets` change without restarting Civ4 |
| `profile` | run a command and split its time into reading the game (`gatherMs`) and writing the JSON (`encodeMs`) |
| `tunable` | read a setting of [SASSessionTunables.py](/Assets/Python/SASSessionTunables.py) in the running game, or change it until the game closes: `name=SAS_TECH_UI_ERA_BG value=2`, or `match=TECH_UI` to list some |
| `advise` | advice, a heuristic of ours that may be wrong, naming its rule in each reply: `about=scout` ranks `scout`'s steps; `about=threats` weighs each animal and barbarian within 4 plots of a unit and says which to `avoid`. See [Roles](#roles) below |
| `heuristics` | every value SASPilot assumes rather than reads from the game, as [`SASPilotHeuristics.py`](/SASPilot/game/SASPilotHeuristics.py) holds them (judgment thresholds, ranges, reply caps, a timeout), and `loadError` when an edit of the file failed to load and the previous values stay (2026-11-29) |

## Command details

### Relations fields

`relations` gives, beside the columns its row in [Diplomacy and trade](#diplomacy-and-trade) lists:

- `powerRatioPerMille`, their power against ours as the scoreboard shows it beside each leader (1488 is 1.488 times ours), wherever the scoreboard shows it (`canSeeDemographics`), and `attitudeModifiers`, the hover's lines such as "+1: Years of peace" or "-1: You're getting ahead of us": the user pointed to both at turn 90 of the turn-0 game, when every rival was 1.2 to 2.2 times stronger.
- Under fog, only cities whose city, not just plot, the team has revealed count (Codex's review, round 35).
- `attitudeValue` and each `viewsOf` cell carry the Foreign Advisor Glance tab's number (the sum of the hover's modifiers, as BUG's AttitudeUtil reads it), with `worstEnemy`, `atWar`, `peaceTreaty` and `wouldJoinWarIfAsked` (advc.152): the user had the agent compare the reply with the Glance tab at turn 127 of the turn-0 game, which showed +11 and -5 where the reply had only Friendly and Annoyed, and the numbers and icons pick a war target and its likely friends.

### Trade fields

`trade` gives these fields beside the two columns of the diplomacy screen.

| Field | What it gives |
| --- | --- |
| `tradeRules` | which kinds of trade (tech, gold, maps, open borders, pacts, alliance, vassal) each side's techs allow, and the techs that allow each, read from the XML so other rules are followed (in SAS: Writing for techs and open borders, Currency for gold); `weCanGive` and `theyCanGive` say whether each side could give the other such an item at all, by the game's own rule (`CvPlayer::canPossiblyTradeItem`): in the first try-to-win playtest (2026-12-05) the agent read `us: false` as tech trading being off, while Pacal's Writing allowed it. A tech on either side is enough for most kinds, but No Tech Trading, a war or a vassal master's tech can still forbid one, which a first `allowed` field, either side's tech, missed (Codex's review) |
| `techsNotOffered` | each tech they hold and we lack that is off the table, with why: bTrade off in the XML, as for The Wheel in SAS, or a prerequisite we lack |
| `tradeRoutes` | whether a trade route with them can exist: allowed at all (open borders or other free trade), their cities we have seen (AdvCiv's advc.124 skips unrevealed cities, so exploring finds partners, as the user recalled) and those our network reaches |

Resource trades follow a stricter rule (`CvPlayer::canTradeNetworkWith`: their city must also reach their own capital), which `bonustrade` gives: at turn 54 Pasargadae was on our network for a route, while `bonustrade` said Persia was not connected.

### City sites

`plansites` gives each site these fields, added when the 2026-11-19 validation run leaned toward a Crab site 14 plots from the Palace and a Corn site past Persia.

| Field | What it gives |
| --- | --- |
| `value` | the AI's found value (`CvPlayerAI::AI_foundValue`), a reference: on the isolated island of the [islands replay](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261115T075657.260Z_SAS48_FACING_ISLANDS.md#islands-replay-from-turn-0) it rated one site, while corner sites that claim the coast fitted the plan better, and at turn 79 it rated 30,15 at 0 for being near Cork |
| `coastal`, `openCoast` | whether the site is on the sea, and the open coast in its radius |
| `foodBonuses`, `happyBonuses` | the food and happiness resources revealed in its radius |
| `foodAtSize`, `foodSize` | the centre's and best tiles' natural food, revealed bonuses included, less what `foodSize` citizens eat (6, `SITE_FOOD_SIZE` in [`SASPilotHeuristics.py`](/SASPilot/game/SASPilotHeuristics.py)); the key was `foodAtSize6` until 2026-11-29 |
| `sharedPlots`, `sharedStrong` | the plots it shares with our cities, with their yields; strong ones have a bonus or 4+ total yield |
| `unknownPlots` | its radius plots still in fog |
| `toGovCenter`, `toOurNearestCity` | its distance to our nearest government center and to our nearest city |
| `nearestRivalCity`, `nearerRivalThanUs` | the nearest seen rival city, and whether it is nearer than ours |
| `contested`, `withinReach` | a rival city at most 2 plots farther than ours; within 6 plots of our nearest city |
| `upkeepReference` | per reply: the distance upkeep our cities pay now at their distances |

Each site's `priority` is the first that applies:

| Priority | When | Case that prompted it |
| --- | --- | --- |
| `scout first` | 4 or more radius plots unknown | the user: exploring near the capital comes first; the food check had skipped 14,10 and 26,8 with 8 plots unknown |
| `skip` | food at size 6 is 0 or less | the plains around 28,21: no food, no bonus, no link to our land short of taking Pasargadae |
| `first` | contested and within reach | 20,12, 6 plots from Pasargadae, became Emain Macha |
| `dart only` | contested beyond reach: it needs defenders and a reason, such as a chokepoint or the map edge | 24,22, 9 plots from Cork and nearer Pasargadae, would be built for Persia to take |
| `later` | uncontested and more than 8 plots from our government center | radial growth fills the ring around the capital first (the user, turn 80) |
| `can wait` | uncontested and near | the low-value east at turn 54 |
| `(poor food)` mark | food at size 6 is 2 or less | the west's plains and tundra (the user, turn 80) |

### Tech cases

`research` without args gives each available tech these fields, added when the validation run researched Calendar with no case for it.

| Field | What it gives |
| --- | --- |
| `buyFrom` | met civs that would sell it to us now: buy it rather than research it |
| `sellTo` | met civs lacking it, when the XML lets it be traded: trade stock |
| `leadsTo`, `unlocks` | the techs it leads to, and the units, buildings and other things it unlocks |
| `forOurResources` | the resources in sight whose improvement it would unlock |
| `meetsNeeds` | a happiness or health building where a city has 1 or less to spare, the limit with the smaller margin marked as binding first; or a land unit stronger than any we train, with the resources it needs and our status for each (have, ours, elsewhere, hidden until a tech, or this tech reveals it), as a Chariot or Axeman is no army without Horse, Copper or Iron. Temples count for our state religion or one in our cities; the Palace and other maxed-out classes are skipped; the first 3 are listed, then a count |

`limits` gives each city's happy and health margins, and which limit binds first.

### Reminders

| Check | What it points out | Case that prompted it |
| --- | --- | --- |
| research, cities, gold, wounded, trades, screens | no research, an empty build queue, a starving or angry city, a city growing within 5 turns past its happy or healthy limit, research a met rival would sell us, a wounded unit outside our borders, gold running out within ten turns, techs a met player could be offered, screens or popups left open | a missed choice can cost a turn the game never mentions; Seafaring, 2 turns no neighbour had, bought Construction and Metal Casting (2026-11-14) |
| cities: food builds | a Worker or Settler, which takes the food surplus as production, started within `FOOD_PRODUCTION_GROW_TURNS` (2) of growing; one that holds growth longer than `FOOD_PRODUCTION_STALL_TURNS` (5) while the city has both happiness and health to spare; and the other side, a city at its happiness or health cap growing on food it cannot use, where a Worker or Settler costs no useful growth | Pasargadae at pop 1 with 3 happy faces to spare took a 60-production Worker at 1 hammer a turn and sat at 20 of 22 food for 6 turns; at pop 2 with health 0 it was the right time for one (the user, Darius redo, 2026-12-05) |
| `enemiesNear` | enemy units in sight within 4 plots of a city of ours, where they stand, and the city's defenders | at turn 387 of the ASOKA save, 16 enemy units stood 4 plots from Ahmedabad and no command showed them |
| `losses` | our units destroyed or captured since the previous turn | two Workers killed by a barbarian Archer went unnoticed when the agent cut each digest to its last lines |
| `unfinished` | builds a city has hammers in but is not making, as a city keeps them after switching | the user's advice: a Worker one turn from done is worth finishing |
| `unimproved` | resources in our borders that supply nothing though we have the tech, with a unit on its way (`unitOnTheWay`) or in a queue (`inProduction`); an improved one not on a city's trade network gets a road only when it answers a need (happiness or health within 1 of a cap, or a unit or building that requires it) | the Clam at 22,31 of the turn-0 game, connected by a cheap Work Boat for health; at turn 66 of the validation run, roading every resource was inefficient, as a worked tile yields without one |
| `sleepingWorkers` | Workers asleep, as a sleeping unit is not idle and appears nowhere else | three slept near York from turn 155 to 160 |
| `exports` | resources we give away while none is left for ourselves | the Iron from turn 118 to 128 of the turn-0 game |
| `idleImprovements` | an improved plot no city works while the city works an unimproved one, with each plot's yields; a deliberate hammer swap is left out | the Clam's boats unworked six turns with the governor off; Dublin's 3-hammer hill forest over its Crab at turn 61 |
| `scoutBeforeFounding` | no city yet and units with moves left besides the Settler | scouting trial, 2026-11-14 |
| `exposed` | a unit within two plots of a visible animal or barbarian | a Scout died beside a Bear |
| `huts` | every goody hut seen, with our nearest unit | scouting trial, 2026-11-14 |
| `idleGarrison` | military units waiting in a city, one entry per city with their types, counts and IDs and the nearest foreign unit (per unit until 2026-11-22, when 71 of a turn-302 game's 132 reminders were these); a city's only defender with a rival city within 8 plots stays | usually they should explore early; at turn 59 it sent Cork's only Archer out with Pasargadae 7 plots away |
| `sharedBonuses` | a food bonus two cities share, with the `work` click that moves it to the hungrier one | Continents game, 2026-11-14 |
| `staleMarks` | a site mark one of our cities stands on or near, with the `mark ... clear=1` that removes it; a mark on our own city is kept, and a site mark left on a new city is flagged for a city mark | the user marks our cities to see a site's overlap |
| `rivalMoods` | a met rival whose attitude, tradeable techs and resources, or the resources we could offer changed since the last call | the user: check trades every turn |
| `expansionSupport` | a Settler queued or out while Workers number fewer than 2 per city less 1, or a city has no defender | at turn 52, 2 cities had 1 Worker and no defender |
| `homeUnknown` | land still unknown within 6 plots of a city, by direction | a unit sat fortified in the capital while east and west were unknown |
| `happyHealth` | a city with 1 or less to spare in either limit: which binds first, trait effects, resources of the other kind to trade away, met civs exporting what we lack, linked trade networks | happiness is usually scarce early while our health was plentiful |
| `lowProduction` | a city under 3 hammers a turn: its best unworked hammer tiles and the improvements that would add hammers, river plots first | Dublin made 2 at turn 54, so an Archer took 13 turns |
| `borderPressure` | a city's strong plots that a rival owns or whose rival culture reaches 70% of ours, with its culture rate and culture buildings | Emain Macha, 6 plots from Pasargadae, a holy city |
| `cultureBorders` | a city whose culture would not widen its borders within `CULTURE_BORDERS_TURNS` (10), with the unowned strong plots of its radius left outside, its culture buildings and the forests it could chop into one; a culture building already in its queue and a chop already under way are named apart, as such (2026-12-06) | the first try-to-win playtest's turn 81: Pasargadae at 0 culture for 37 turns with the Pig outside, Ecbatana with its Horses and Camel outside; an entry with a resource left outside is marked `urgent` and names the resources first: Yaroslavl's Whale stayed out of reach for 40 turns in the Facing Islands playtest (2026-12-10) |
| `marksTaken` | a city-site mark outside our cities' work areas that a rival reaches: its plot in their borders, or in the work area of a rival city we have seen, both as the team last saw them | in the same playtest the Banana by (16,26) was already in Russia's borders and Lakamha rose 5 plots from Pasargadae, and no mark said so |
| `bordersSoon` | a city whose borders grow within `BORDERS_SOON_TURNS` (3), with the unowned bonuses of its radius coming inside and our Workers within `BORDERS_SOON_WORKER_RANGE` (5) plots and what each is doing | Pasargadae's borders grew at turn 60 of the Darius redo with the Sheep, Camel and roaded Horses coming in, and nothing said to have a Worker there; the user would order them by need, the Horses for Chariots before the Sheep (2026-12-05) |
| `sitesChanged` | a change in the verdict of a city site worth settling since the last call | Cork's grown borders made 29,14 take 2 of Cork's strong plots at turn 79 |
| `whip` | a 1-citizen whip that pays: the city is capped and growing wastes food, or the citizen regrows within 6 turns; not while whip anger runs at 1 happy face or less; it names a food-keeping building such as the Granary | the user: whip hammer items, and a Granary goes well with it |
| `research` (no case) | our research improving no resource, finding no buyer and meeting no need | Calendar at turn 54 |
| `spareBonuses` | a resource with a second copy, which gives nothing more, or a single happiness or health copy with our cities' lowest margin of that kind, that met leaders would import, with each leader's overall gold-per-turn cap, from `bonustrade` | at turn 158 of the Facing Islands playtest (2026-12-10) every city had 5 to 12 happy faces to spare and five leaders would import our Sugar, unsold (the user's catch) |
| `processWithBuilds` | a city on Wealth, Research or Culture while buildings are open to it, with the quickest `PROCESS_OPEN_BUILDINGS` (3) | in the same playtest three cities sat on Wealth while a University, a Grocer and a Theatre were open to them |
| `review` | every `REVIEW_EVERY_T` (5) turns, from the collectors: techs a met leader would trade us and who holds them, techs no met civ has, each city's happy and health margins and build, and the entries shown `REVIEW_LONG_SHOWN_T` (5) or more turns in a row; each entry carries `shownSinceTurn` for this | the user's idea at turn 150 of the same playtest, where the agent read the Foreign Advisor's techs on its own only then |

### Greatest Civilizations

The Greatest Civilizations screen ranks the civilizations by one category, now and then: every 40 turns at Normal speed from turn 75, while we have met half the other teams or fewer (AdvCiv's advc.038), so a few times a game.

- At turn 82 of the 2026-11-19 validation run it ranked us 2nd in culture, and SASPilot saw none of it: CvEventManager shows it through a throwaway `CvTopCivs` instance, which kept the ranking until the screen closed, while `todo` and `closescreens` asked `CvScreensInterface.topCivs`, another instance.
- `CvTopCivs.py` now records each screen as a replay message visible only to the viewer's team (`CyGame.addSASTeamReplayMessage`, KI#337's visibility mask), which the save, replays and Hall of Fame keep and the Timeline lists: a title row, "The Greatest Civilizations, Wealthiest, by Herodotus", then one row per rank, such as "1) Cyrus of Persia, player 4, team 4" or "3) An Unknown Civilization".
  - Leader, civilization, player ID and team, as a leader can repeat or pair oddly with a civilization; plain white, as the player's colour was hard to read.
  - The ranks are written from the last to the first and the title last, so the Timeline, newest first, reads them top down in rank order; `topcivs` regroups each title with its rank rows.
  - A single row first ran past the Timeline's width, then lost the unknown civilizations' places when they were counted at its end.
  - `topcivs` reads the rows through `CyReplayInfo.createInfo`, as the Timeline does, so each row's stored audience decides what a player sees. A first `CvTopCivs.g_lastShown` global outlived loading an earlier save and a hot-seat change of viewer, so it went (Codex's review, 2026-11-19).
  - Title rows are matched in the current language, so rows saved in another language are missed, here and by the Timeline's switch; a known limit kept for simplicity, as SAS adds English text only.
- The ranking is recorded whether or not the screen shows; `SAS_UI_TOP_CIVS_ON` decides only whether it shows (1 for players, 0 in the development values, as for the other hands-free screens), and during AI Auto Play `SAS_AIAUTOPLAY_DISMISS_INFO_POPUPS_ON` skips it too.
- `SAS_INFO_UI_TIMELINE_TOP_CIVS_ON=0` hides the rows from the Timeline only, and SASGameRecord level 1 adds rows with the values behind every rank for all players (`GAME_RECORD_TOP_CIVS` and `GAME_RECORD_TOP_CIVS_RANK`; see the [SASGameRecord revision history](/_1_AdvCiv-SAS/Docs/revisions/SASGameRecord.md)).
- `todo` and `closescreens` ask the screen by its ID.
- `screen name=showTopCivs` needs the `all` role: a player has no button for this screen, so calling it under play gave a fresh ranking of unmet civs at will, and each call uses a draw of the synchronized random number. Tests show it once, then reload the save to undo that draw.

### WorldBuilder edits

Everything the WorldBuilder does is a command, so a test case, such as a wounded stack beside a rival's city, takes a few requests instead of `py` code or a save made by hand (the user's idea, 2026-12-04).

```powershell
python SASPilot/SASPilotClient.py wbunit add=UNIT_ARCHER player=0 x=40 y=30 count=3 damage=50
```

- The same commands can build or maintain a scenario: shape the map, cities, units and relations of a new game, save it with `wbgame save=NAME`, then play it with `start --save`.
- The commands make the calls the screen's buttons make, without opening it, and change the game at once. Each needs the create role.
- The World Advisor's Changes tab records them as it does a person's edits. It records only while the WorldBuilder shows, so the DLL is told so for the edit's duration (`setSASPilotWorldBuilderEdits`).
- The screen's modes and their commands, from the [UI map](/LLM_Helpers/game_runs/ui_maps/civ4_ui_map.json)'s `worldbuilder` entry:

| In the window | Command |
| --- | --- |
| Player Mode: units, buildings, technologies, Add Techs by Era | `wbunit add=`, `wbcity build=`, `wbplayer learn=` or `era=` |
| Map Mode: improvements, resources, terrains, territory, brush size | `wbplot` with `improvement=`, `bonus=`, `terrain=`, `owner=`, `radius=` |
| Regenerate Map | `wbgame regenerate=1` |
| Edit Unit, Edit City, with their scripts | `wbunit unit=`, `wbcity city=` with `script=` |
| Reveal Tile Mode | `wbplot reveal=` or `hide=`; `wbgame` for the whole map |
| Diplomacy Mode | `wbplayer` with `war=`, `peace=`, `vassalof=`, `attitude=` |
| Landmark, Erase, Change All Plots | `wbplot landmark=`, `wbplot erase=1`, `wbgame allplots=` |
| Save, Load | `wbgame save=`, `start --save` |
| the plot under the mouse ([KI#1118](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1118)) | `wbplot x= y=` |

- What failed first:
  - Loading a scenario over a running turn-201 game through `CvWBInterface.readAndApplyDesc` crashed Civ4. The screen's Load button leaves the game for the scenario's setup instead, as `start --save` does.
  - `uipress` has no effect on the screen's own buttons, as the EXE handles them; `wbgame mode=` calls what the EXE calls for each.
  - Regenerate Map had no Python binding either: `regenerateSASPilotMap` makes it, under the conditions the main menu offers it.

### Sevopedia pages

`pediapage` reads any Sevopedia page as data with no window open (the user's wish, 2026-12-04).

```powershell
python SASPilot/SASPilotClient.py pediapage type=LEADER_GANDHI
```

- It runs the page's own drawing code on a copy of the page, against a recording screen that notes each call, then sorts the calls into panels. A Sevopedia a person has open keeps its own state.
- Why not a collector per page, as for the advisors ([KI#1114](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1114)): both keep one source for the figures, but the Sevopedia has about 30 pages, each of which would have to be split, while the recording screen covers them all, new ones included.
  - The cost is that values come as shown, such as `["Max Gold Tr% (11)", "33", "+++"]`, not under names of their own. `info` gives an entry's raw values.
- Charts come as tables, such as `category=PEDIA_HANDICAP_CHART`, and lists by entry, such as `category=PEDIA_SHORTCUTS` and then `item=31`.
- The history text is left out unless `long=1`, with its length as `historyLeftOut`, as it fills most of a page without a fact to act on.
- Left out: movies and music, which play as they are drawn, the index, which `types` covers, and the unit upgrades and promotion tree, which `graph` gives with their links.
- [`SASPilotSevopediaAudit.py`](/LLM_Helpers/README.md#saspilot) reads every entry and category: 1,093 pages in about 16 seconds, with no error, none empty and no value without what it is about (2026-12-04).
- Which units are strong or weak where: a unit's page gives its modifiers by terrain, feature, hill and city and against other units, attack then defense, and a terrain's or feature's page lists the units it favors or hinders.
  - For example, `type=UNIT_WAR_ELEPHANT` gives `TERRAIN_PLAINS` `+10/_` and `FEATURE_JUNGLE` `-20/-20`, and `type=TERRAIN_DESERT` gives `UNIT_BABYLON_BOWMAN` `+20/+10`. `pedia` has none of these, as the Sevopedia shows them as icons.
  - `--leads` adds links that are not returned and XML fields no page shows, to look into by hand. They found that Liberalism's page lacked three buildings it makes obsolete, and that no page told what launching a spaceship without a part costs.
- `uniques` compares a unique unit's or building's page with that of the one it replaces, so every effect a page shows counts, with no list of fields to keep up.
- With the Random Personalities option, `settings` and `personalities` leave a leader's character out, as the game hides whose it is. `settings` gave the usual one before (2026-12-04), so a Gandhi with Montezuma's character read as peaceful.
- What failed first:
  - Leaders raised `KeyError`: the leader list fills the cache their pages read, so the list is drawn first, as in the Sevopedia.
  - Concepts took the wrong table, as their page reads the open category from the Sevopedia.
  - The index and the Era chart were drawn over the running game, as their objects still drew on the real Sevopedia. Its screen is the recording one too during a read.
  - The first value of a list went to the panel beside, as its box starts left of its own panel: the War Elephant's `+10/_` on plains read as its bonus against Mounted (Melee), which is `+50%`. The audit had passed, as it looked only for errors and empty pages; the user's doubt that all effects were there found it.
    - Texts are now placed by their box's middle, and the audit fails on a value without an icon before it. All 114 terrain and feature modifiers then matched the units' XML.

### Dot-map colours

The agent marks the dot map (BUG's Alt+X) with one colour per kind of mark, so a person watching can follow its plan.

- It marks our own cities too, so a planned site's overlap with them shows.
- In the 2026-11-19 validation run, white marks on Ireland's white cities were hard to read, so a mark on one of our cities now takes `color=contrast` by default.
  - This picks the colour farthest from our civ's two colours, so it works for any civ; Ireland's white and green gave magenta.

| Mark | Colour | Example (Ireland, turn 54) |
| --- | --- | --- |
| One of our cities | `contrast`, the default on our city | Dublin and Cork in magenta |
| Planned site, next in line | `COLOR_GREEN`, the default elsewhere | 20,12, the next Settler's site |
| Filler or later site | `COLOR_YELLOW` | 14,10 and 26,8, coastal fillers; 29,14, 14 plots from the Palace |
| Contested site, nearer a rival city than ours | `COLOR_RED` | 24,22, nearer Pasargadae |

A sign (`text=`) gives the reason, such as "2 Corn, contested with Persia and Mehmed".

### Graph queries

Fetch the full rules graph once when planning across several turns, then use a type filter for an individual lookup. SASPilot builds the three rules graphs from the running game's loaded definitions and caches them for the lifetime of the core module. Tech effects and upgrades use the selected player's civilization, so unique units and buildings appear in place of their generic counterparts.

```powershell
python SASPilotClient.py graph kind=tech
python SASPilotClient.py tech type=TECH_AGRICULTURE
python SASPilotClient.py graph kind=promotions type=PROMOTION_COMBAT1
python SASPilotClient.py graph kind=upgrades type=UNIT_WARRIOR
python SASPilotClient.py graph kind=relations fog=1
python SASPilotClient.py graph kind=history metric=power start=100 end=150 fog=1
python SASPilotClient.py plots x=26 y=27 radius=2 fog=1
```

- The tech graph has the F6 grid coordinates, separate required-all and required-any prerequisite groups, and named effects.
  - Agriculture, for example, can enable a worker build and separately satisfy the technology requirement for connecting a resource. The `tech` command adds current research progress and can expose other missing tech prerequisites for a unit or building.
  - Training or construction can still depend on the city, resources, and other conditions.
- Promotions include mandatory and alternative promotions, required technology and state religion, and eligible unit combat classes. Unit upgrades link direct destinations with the appropriate civilization replacements. A single-node lookup also lists incoming links.
- The relations graph is fetched live. Nodes are keyed by player ID, and directed edges preserve cases such as one leader liking another more than the feeling is returned, or a vassal pointing to its master. The graph combines the F3 Relations links with attitude details from Glance and omits uncontacted pairs.
- The Info graphs offer `score`, `economy`, `industry`, `agriculture`, `power`, `culture` and `espionage` by player and completed turn. With fog on, rival series follow the advisor's demographics and partial-score rules.
- Use `plots` for structured spatial data alongside those graphs. Its coordinates and plot fields can be indexed directly while the same fog settings apply.

### Plot grid and trade network

For numbers over an area, such as each plot's food over a city radius around a unit, a city, a bonus or where the camera looks, [`SASPilotPlots.py`](/SASPilot/README.md#piloting-a-running-game) computes them from `plots` with numpy and scipy. Both `grid` and `plots` take `camera=1` to center on the plot the main view looks at.

Use `grid` for spatial analysis. It gives the requested bounds, map size, wrapping flags, sparse plot rows keyed by coordinates, and trade links between neighboring plots.

Request an inclusive `box=[west,south,east,north]`, center on `x=` and `y=`, `city=` or `unit=` with `radius=`, or pass `all=1` for the full map. Without an area, it gives 3 plots around the selected unit, the open city or the capital, and `radius=` widens it.

Radius clips at the map boundary. Pass `network=0` when the calculation needs only tile data.

```powershell
python SASPilotClient.py grid 'box=[19,21,30,32]' fog=1 network=0 > grid.json
```

Run this from `SASPilot`. An agent can load the JSON into desktop Python, index the tiles by `(x, y)`, compute features for every candidate in the rectangle, and print only the matching plots or aggregate results.

For repeated neighborhood scans, use separate numeric arrays for each yield and Boolean masks for land, hills and visibility. Track missing tiles in the mask so an unknown yield stays distinct from a known zero.

- With `fog=1`, unexplored plots have no rows. Explored plots outside current sight retain remembered ownership, route and improvement data. Fields without a last-seen accessor, including current yields and network membership, appear only where the team sees now.
- For network analysis, use `tradeLinks` as edges between coordinate pairs. Each edge comes from the engine's connectivity rules, which can join rivers and water as well as routes. The crop and fog can exclude parts of a path. For capital connectivity, use the engine's `capitalNetwork` result for eligible plots rather than inferring it from a cropped graph.
- On a client whose role permits `fog=0`, the full view includes unrevealed tiles. The selected team's trade-network rules still include its exploration requirement. The text `map` and `routes` commands remain available for compact logs.

The scouting helpers built on `grid` came from the [scouting trial](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261114T200213.864Z_STANDARD_PANGAEA.md#scouting-trial), recorded with its lessons in SASPilot Playtests.

### Game settings

The game's own settings: the screen resolution, which a test at two sizes needs, then every other setting of Civ4's Options screen and BUG's options as `options` and `option` (below).

```text
python SASPilotClient.py resolution
python SASPilotClient.py resolution size=1920x1080
```

- Without `size`, `resolution` gives the screen's real size (`current`), the mode the profile names (`profile`) and the modes the Options screen offers.
- With `size`, it switches during play through `CyUserProfile().setResolution`, as the Options screen's dropdown does, so the game and the client's state stay. It took about 27 seconds each way on 2026-11-28.
  - SAS's screens follow the change: the Sevopedia ([KI#123.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.2)), the main interface and city screen ([KI#123.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.3)), the map's bonus bubbles ([KI#123.4](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.4)), the Replay screen ([KI#123.5](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.5)), and Scale Up HUD turned off ([KI#123.6](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.6)); the advisors lay themselves out at each opening, as they also take BUG's advisor options then ([KI#123](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123)).
  - Nothing is switched, and no key pressed, when the screen and the profile already have the size: the reply says `unchanged`. The window is still fitted then, so a framed game at its monitor's size goes borderless, and a borderless one moved off its monitor's rectangle is put back (Codex's review, 2026-11-28).
  - The first switch of a client raised a Python error in the Options screen's refresh, which the EXE calls after a change, as that screen had never been drawn ([KI#123.7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.7)); fixed the same day.
  - A size equal to the monitor's, such as 3840 x 2160 on a 3840 x 2160 monitor, goes borderless (`"borderless": true`), so the game fits the monitor pixel for pixel and Civ4's Print Screen works; a smaller size gets the frame back; `start --resolution` at the monitor's size does the same, and the console then opens behind the game ([KI#7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-7)).
    - It needs the whole monitor, so it is also raised above the other windows, SASPilotConsole included. It gets the keyboard, which hides the taskbar too, only when nobody has typed or moved the mouse for 2 seconds, as typing elsewhere would otherwise reach the game.
  - The console follows any change of the game window's size, by this command or in the Options screen, when it still fits beside the game on the same monitor, in width and height; otherwise, as with a 3840 x 2160 game on a 3840 x 2160 monitor, both windows stay where they are.
    - Only with one client, and not while the game is minimized: with two, a 2560 x 1440 game was squeezed into its band in Codex's test, so their layout from the start stays.
    - After a relayout the console's text buffer keeps its old width, so long lines scroll sideways, with a horizontal scrollbar, instead of wrapping at the window's edge (the user's screenshot, 2026-11-28).
      - Narrowing the buffer to the window with `SetConsoleScreenBufferSize`, from the console itself every 2 s, was tried the same day. After the next resolution switch the console host went away, and the console's next write failed with `WinError 233` (no process at the other end of the pipe), closing its window.
      - With that call removed, the same switches left it running, so it was taken out.
      - The fix came from the user the same day: they noted that a console opened beside a game started straight at 2560 x 1440 wrapped fine, and suggested closing and reopening the console and printing its content again.
      - So when the game's size changes and the console still fits beside it, the console opens a fresh console laid out for the new size and ends. A console opened at a size has a buffer that fits it, so nothing is tuned per resolution.
      - Nothing is lost: the console only shows the command log, `SASPilot_<start>_<pid>.jsonl`, which the new one prints again from its start (`--from-start`). Tested at 1920 x 1080 to 2560 x 1440 and back: each switch left one console, a new process each time.
      - The user's screenshots, cropped to the console: beside a 1920 x 1080 game the lines wrap at the window's edge; after a switch to 2560 x 1440 narrowed the console, they run past it, cut at the left, with a scrollbar at the bottom; the third, after the fix, is the reopened console at 2560 x 1440, wrapping again. <img src="/_1_AdvCiv-SAS/Images/tools/1.990_saspilot_console_buffer_width (1).PNG" alt="1.990_saspilot_console_buffer_width (1).PNG" width="250"> <img src="/_1_AdvCiv-SAS/Images/tools/1.990_saspilot_console_buffer_width (2).PNG" alt="1.990_saspilot_console_buffer_width (2).PNG" width="250"> <img src="/_1_AdvCiv-SAS/Images/tools/1.990_saspilot_console_buffer_width (3).PNG" alt="1.990_saspilot_console_buffer_width (3).PNG" width="250">
- The EXE then asks "Do you wish to keep this resolution?" (`TXT_KEY_OPTIONS_CONFIRM_RESOLUTION`, a text no Python or DLL code uses), and with no answer puts the old size back within about 20 seconds.
  - The dialog is drawn inside the game window, the process's only window, and is no game popup, so neither `popups` nor `desktop_windows.py`'s `find_button` sees it.
  - Enter answers Yes, but Enter is also Civ4's End Turn key: the first version pressed it once the window had the size, and with no dialog up, as when the size had not changed, it could end the turn (Codex's review).
  - So the client presses Enter only while it sees the dialog, by the colours of its panel and its Yes and No bars at fixed points from the window's centre, then checks that the dialog went and that the size held past the revert as the game reports it. When it does not see the dialog, it presses nothing and says to answer it in the window.
    - It brings the window to the front and looks once more just before the key, as a dialog that closed in between, by a person's answer or its timer, would let Enter reach the map (Codex's third review).
    - The key is tapped in that same focus grab: `desktop_windows.key()` raised the window again and slept at least 150 ms after the last look, and Codex's fourth review sent Enter with the dialog gone in that gap.
    - A person answering the dialog by hand in the instant between the last look and the tap can still let Enter end the turn, so the game turn is compared afterwards and a changed one is reported as an error, not as a kept size.
    - The window is brought forward and checked up to three times, as another window can take the focus meanwhile. A console reopening for the new size did so once, and no key was sent. It now opens without taking the focus, and `desktop_windows.place_window` restores only a minimized or maximized window, since that call also activates.
    - A person moving the mouse holds the tools' clicks until they are idle, which can let the dialog close first: then no key is sent and the switch reverts (the user's test, 2026-11-28).
  - The game's reply says `initiated`, the mode asked for, as the switch is not done until the dialog is answered. The verified outcome follows in a row of its own, `resolution size=... step=verified` with `kept` and how the dialog was answered. A failure is logged as an error row instead, so the console shows either (the user's review, 2026-11-28).
    - "switched" made the request look done in the console. "requested", the first fix, read as asking permission, and the user chose "initiated" over "attempted".
  - Tested on 2026-11-28 at 1920 x 1080, 2560 x 1440 and 3840 x 2160: the game stayed on turn 307 throughout. At 3840 x 2160 on a 3840 x 2160 monitor the window, 3846 x 2200, ran about 100 pixels below the work area, and the console stayed behind the game.
  - This is the first EXE-only dialog SASPilot answers. The keyboard reaches what Python cannot, which may hold for the EXE's other dialogs; it was tested only on this one.
- An unanswered dialog leaves the two apart: the screen goes back to the old size while the profile keeps the new mode. Setting that mode again then does nothing, so the command refuses and says to switch to the screen's real size first.
- Written on 2026-11-28, after an agent restarted the client to go from 2560 x 1440 to 1920 x 1080, as nothing it ran told it the screens follow a change during play.
  - The first attempt pressed Yes by its offset from the window's centre, measured in two window sizes; Enter replaced it, as a key needs no coordinates.

```text
python SASPilotClient.py options source=graphic
python SASPilotClient.py options match=clock
python SASPilotClient.py option name=graphic:GRAPHICOPTION_NO_MOVIES value=1
python SASPilotClient.py option name=bug:ACO__Enabled value=1
python SASPilotClient.py option name=profile:clockOn value=1 save=1
```

- `options` lists every setting under a name naming its source, from [`SASPilotOptions.py`](/SASPilot/game/SASPilotOptions.py):
  - `player:PLAYEROPTION_...`, the Game tab's checkboxes, such as Quick Moves: `value` is the flag the game uses, `configured` the profile's;
  - `graphic:GRAPHICOPTION_...`, such as No Movies or Show Health Bars;
  - `profile:<name>`: the render, globe and movie levels, the main menu, anti-aliasing, the six volumes and their mute switches, the clock, and the resolution, read-only, as `resolution` above answers its keep dialog;
  - `bug:<id>`, all 391 of BUG's options on 2026-11-28, also those its screen does not draw, with the INI file, section and key, the default, the choices and current index of a list, and `enabled=false` where BUG greys one out. One value per player or per item (an INI key holding `%s`, such as `UnitNaming__ByEraAndClass`) is listed without a value.
  - `applies` says when a change takes effect: `now`, `reload` (loading a save) or `restart`, as the Options screen's own restart popups say (advc.076).
- `option name=... value=...` sets one through the call its control makes, as the screen's callback would, so the game's own reaction runs, such as BUG's change handlers, and replies with the row before and after.
  - A switch takes 1 or 0, a choice or a BUG list the index of its choice, a volume 0 to its range; a greyed-out BUG option, a per-item one and a value out of range are refused.
  - A player option goes as a game message, as the Game tab sends it, so the flag is set once the game processes it: the reply's `after` shows the profile changed and the flag not yet, with `pending: true`, and the next `options` shows both; it does not wait, as Codex advised, so an agent checks with `options` when an order depends on it.
  - It changes the player's own settings, which outlive the game and other clients may share, so it has a role of its own, `settings`, which only `all` allows; `options` is play. `uioption` has it too: left play, it set through BUG's screen what `option` refused (Codex's review).
- `profiles` lists Civ4's option profiles as the Options screen's Profiles tab does, with the one in use; `load=` and `save=` run that tab's own dropdown and New Profile handlers, with the screen opened for them and closed with its Exit, and take the `settings` role, as `option` does (Codex's gap audit, 2026-12-10).
  - A save puts the new profile in use, as its button does; tested with a profile saved, loaded and the Default Profile loaded back.
- Saving, tested on 2026-11-28:
  - A BUG option is normally written to its INI file by the main interface's next update, within 250 ms (`CvMainInterface.updateScreen` calls `BugOptions.write`): `Advanced Combat Odds.ini` changed one second after `option name=bug:ACO__Enabled`. A failed write leaves the file dirty, which BUG does not report.
  - `option ... save=1` writes the Civ4 profile explicitly, `AppData/Local/My Games/beyond the sword/Profiles/Default Profile.pfl`; without it a Civ4 setting stays in memory, unless the Options screen saves it on close. The game also writes the profile when it starts.
    - `save=1` with nothing changed rewrote it byte for byte; `clockOn` on and back off, each with `save=1`, left the same bytes as before. Whether the EXE writes it at exit was not tested.
    - Its reply names any BUG file still unwritten (`bugUnwritten`), as BUG catches a failed write.
  - The design is Codex's (GPT-6.2-Sol): an adapter per source, source-qualified names, writes in the `all` role only, and saving made explicit. Its premise that both write their files only when their screens close held for Civ4, not for BUG.
- Before, only BUG's screen was reachable, through the guide's [UI recorder](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#the-widget-recorder), and only the controls it draws; Civ4's own Options screen had no command but `resolution`.
