# AdvCiv-SAS SASPilot Playtests

What agents learned by playing through SASPilot: games played as a person would, fog on, with the mistakes found, the rules they became and the state left for the next agent. The commands themselves are in the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md). Split from the guide on 2026-11-15, as the guide is technical and these records are analytical (the user's call).

## Menu

[Playing as a person would](#playing-as-a-person-would)\
&emsp;[A fog-on playthrough](#a-fog-on-playthrough)\
[Scouting trial](#scouting-trial)\
[Choosing a war target](#choosing-a-war-target)\
[What a player knows about rivals not met](#what-a-player-knows-about-rivals-not-met)\
[Map composition and contact](#map-composition-and-contact)\
[Islands replay from turn 0](#islands-replay-from-turn-0)\
[Ireland Continents replays, 2026-11-19](#ireland-continents-replays-2026-11-19)\
&emsp;[Validation run, the agent alone](#validation-run-the-agent-alone)\
[Late-game lessons, 2026-11-22](#late-game-lessons-2026-11-22)\
[Space race lost unseen, 2026-11-28](#space-race-lost-unseen-2026-11-28)\
&emsp;[Replay from turn 301](#replay-from-turn-301)\
[Future era defense, 2026-12-04](#future-era-defense-2026-12-04)\
[Rare diplomacy, 2026-12-05](#rare-diplomacy-2026-12-05)\
[Great People and special units, 2026-12-05](#great-people-and-special-units-2026-12-05)\
[The remaining single-player cases, 2026-12-05](#the-remaining-single-player-cases-2026-12-05)\
[Where to take it](#where-to-take-it)\
&emsp;[Modern baseline, 2026-11-14](#modern-baseline-2026-11-14)\
&emsp;[Turn-0 game, 2026-11-14](#turn-0-game-2026-11-14)

## Playing as a person would

SASPilot began as a debugging tool with full information. On 2026-11-13 the user asked for play as a person would: control units, choose a path, manage the fog, enter the city screen and change specialists. Fable added these the same day, tested on a Small Pangaea map.

- `fog on=1` limits `plots`, `plot`, `units`, `unit`, `cities` and `city` to what the active player's team knows; `fog on=0` (the default) returns everything, and `fog=0` or `fog=1` on one request overrides the switch.
  - The switch lives in the game's process, so every new client starts with fog off; `SASPilotClient.py start --fog` switches it on at launch. A relaunch of the fog-on playthrough at turn 156 forgot it, and three turns went by with full sight before a reply showed `"fog": false` (2026-11-13).
  - A plot the team has not revealed is left out of `plots`, so the reply holds only the known map. A revealed plot out of sight gives the owner, improvement and route the team last saw and no units; a plot in sight leaves out invisible units; a bonus shows once its tech reveals it. Yields and the feature are the current ones even out of sight.
  - At turn 0, a radius-6 read gave 37 plots with fog against 169 without, and `units player=all` gave 2 units against 14. At turn 83 the whole map was 257 plots of 2,052, read in 0.6 ms in the game against 3.6 ms without fog.
  - It is written in C++ with the plots (`appendSASPilotPlotJson`), so it costs nothing in Python. `players`, `py` and `info` are not limited, so fog is a way to play fair, not a guarantee.
  - Codex's fifth review (GPT-6.1-Sol) found what still leaked, fixed the same day:
    - `unit` by ID gave an invisible unit that `units` left out, and a rival unit in sight came back with its orders and mission queue. A rival's unit now needs to be in sight and not invisible, and gives its type, plot, damage, strength and promotions.
    - `city` gave a rival's city in full once its plot was in sight, queue and food included. It now gives what the map shows: name, plot and owner for a city the team has revealed, and its population while in sight.
    - `path` took any player's unit and any movement flags; with fog on it takes the team's own units and no flags.
  - Known gaps, as Civ4 keeps no memory of them: out of sight, a plot's yields, feature and bonus are the current ones, and a city razed out of sight disappears from the reply at once. Whether the window shows the same was not checked.
  - Retested at turn 70 of a Small game with the rebuilt DLL: a rival Worker in sight gave the short form, a rival unit out of sight was refused and given in full with `fog=0`, Beshbalik (revealed, out of sight) gave name, plot and owner, and `path` for the rival Worker was refused.
- `path unit=... x=... y=...` gives the route before the order, as the window draws it: a Warrior's 5-plot path came back with one step per turn. It uses a pathfinder of its own (`getSASPilotPathJson`), leaving the shared one alone; Python's `generatePath` gives only the turn count. It was not compared with the route the window draws for the same unit.
- `messages` returns what the game showed at the top of the screen, cleaned of font and color tags: "You have captured Beshbalik!!!", "Judaism has been founded in a faraway land!". The game drops a message once its display time passes, so read them each turn; SASGameRecord keeps the lasting record.
- The city screen: `citizens city=Carthage` lists each plot in the radius with its yields and whether it is worked, the specialists with their limits, the governor and the emphasis buttons.
  - `work x= y=` clicks a plot as the screen does: a free plot was worked, and the same plot clicked again was freed and its citizen became a specialist. As in the window, a click switches the governor off, and a click on the city's own plot switches it on again.
    - The first version sent a different task for the city's own plot and refused plots the city could not work. Codex's fifth review pointed out that the screen sends the same task for every plot, which also claims a plot from another of the player's cities; `work` now does the same.
  - `specialist type=SPECIALIST_CITIZEN change=-1` and `emphasize type=EMPHASIZE_PRODUCTION` worked the same way. All go through `CvCity::doTask`, as the screen's buttons do.
  - These commands, and `civics`, `religion`, `sliders`, `research` and `hurry`, check that a type belongs to the kind they take: `specialist type=UNIT_WARRIOR` would otherwise have passed a unit's number to the DLL as a specialist (the fifth review). Each now answers "UNIT_WARRIOR is not a SPECIALIST_ type" and the like.
  - After the fix, a click on Carthage's own plot switched the governor back on and reassigned its citizen.
- `civics`, `sliders` and `religion` list the choices and make them. `civics set=CIVIC_SLAVERY` at turn 0 first adopted Slavery without its tech: `CyPlayer.canAdopt` only checks that a revolution is possible, so the command now checks `canDoCivics` for each civic as well.
  - Both apply the change directly (`CyPlayer.revolution`, `convert`) rather than with the net message the screens send, which is handled after the reply is written, so the reply showed the old civics.
- `pedia type=BUILDING_GRANARY` returns the effects text as the Sevopedia shows it: "Stores 40% of [YIELD_FOOD] after Growth or Starvation". Icons are GameFont characters in the game's text, so they are named, and the bullet is written as a dash.
  - Static values are in the XML files, which an agent can read directly; `pedia` is for the text the DLL composes from them and from its own rules. `types kind=UNIT_` lists a kind's types.
- Found on the way: [KI#1090](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1090) covers the inherited binding that mapped Python's `TaskTypes.TASK_CONSCRIPT` to `TASK_HURRY`, so drafting from Python would have hurried production. It is corrected in `CyEnumsInterface.cpp`: the two now read 10 and 9 in game, where both were 9.
- The user's games run with random events off (`GAMEOPTION_NO_EVENTS` in the user's INI, which `ping` lists under `gameOptions`), so the event popup's buttons will stay untried unless a test game turns events on.

### A fog-on playthrough

On 2026-11-13 Claude Code Opus 5.5 played a Small Pangaea game from turn 0 to 115 with `fog on=1`, using only SASPilot commands, to list what a person can do in the window that SASPilot could not. Each gap was fixed as it came up and retested in the same game; the code comments at each fix say what failed first.

| Turn | What was missing | Now |
| --- | --- | --- |
| 0 | `research` listed tech names only, while the tech chooser shows each tech's turns | each tech with `turns`, `cost` and `progress`, plus the research `queue` |
| 0 | `city` listed what can be built, not the turns the city screen shows beside each | `options` maps each unit, building and project to its turns |
| 0 | an empty queue gave `productionNeeded` 2147483647, the game's MAX_INT | `null` |
| 0 | the scout's Explore button had no equivalent: `COMMAND_AUTOMATE data1=AUTOMATE_EXPLORE` was refused as an unknown XML type, and `unit` did not list automations | `AUTOMATE_` names are taken, and `unit` lists `automations` |
| 0 | `unit` gave `activity` and `automate` as numbers (6, 3) | `ACTIVITY_MISSION`, `AUTOMATE_EXPLORE` |
| 1-8 | the exploring scout was listed as idle every turn, while the window does not ask for an automated unit's orders | `todo` leaves automated groups out |
| 1-8 | each turn took `endturn`, `todo` and `messages` | `turn` gives all three, and `SASPilotClient.py endturn` prints it for the new turn; `--turns N` ends turns until something waits |
| 5-8 | three turns ended with no research set, and nothing said so | `endturn` reports what `todo` listed as `skipped` |
| 5-8 | `messages` returned AdvCiv's "----- Older messages:" line each turn (`MESSAGE_TYPE_EOT`, advc.106b) and types as numbers | left out; types by name |
| 15 | `research tech=TECH_BRONZE_WORKING` was refused, as Metal Casting was missing; a shift-click in the tech tree queues the prerequisites | any tech the player can ever research is taken, prerequisites first; `append=1` adds to the queue |
| 25 | a Worker's builds were listed for its own plot only | `builds unit= x= y=` gives each build on any plot, with its turns and yield change |
| 25 | `mission ... append=1` after a `move` was checked on the unit's plot, not where its queue ends | checked at `lastMissionPlot`, as a shift-click is |
| 25 | a build mission's target came back as 17 | `BUILD_COTTAGE` |
| any | `plot` gave `plotType` as a number (2) | `PLOT_LAND` and the like (DLL) |
| 40 | the Settler had no equivalent of the circles BtS draws for recommended city sites | `sites unit=` gives the same list in C++ (DLL), with found values and path turns |
| 40 | no combat odds before attacking, which a person sees on hovering an enemy | `odds unit= x= y=`: the Warrior against a Wolf gave 783 per mille, the Wolf at 2.25 |
| 41 | "Pacal II will trade Agriculture, Mysticism" came as a message, but SASPilot could not see or use the diplomacy screen | `trade with=1` lists both columns: Pacal would give Mysticism and Open Borders and refused Masonry with `DENIAL_TECH_MONOPOLY`; `propose` makes an offer (DLL) |
| 41-42 | the same message showed in two turn digests, as messages made when a turn starts carry that turn | the digest leaves out messages it already showed |
| 46 | `propose` tried in game | asking Mysticism for nothing and Masonry were refused; Open Borders for Open Borders and Metal Casting for Mysticism were accepted and made; SASGameRecord wrote a `DIPLO_OFFER_EVALUATED` row for each |
| 58 | reading 30 turns of JSON digests took a throwaway parser | `endturn --brief` prints one line per message and one for what waits |
| 60 | a "feat" popup ("you have trained your first Archery unit") was held and listed as waiting, though it asks nothing and `answer` cannot take Python popups | the digest gives its text under `notices` and drops it, as clicking OK does; only feat popups, whose buttons open an advisor at most |
| 70 | the civics popup gave `data1` 2 and `data2` 12 with no text, where the window asks "Adopt Caste System?" | `popups` and `todo` add `about`, such as `{"civicOption": "CIVICOPTION_LABOR", "civic": "CIVIC_CASTE_SYSTEM"}` |
| 71 | `produce item=UNIT_SETTLER` was refused with no reason | the refusal quotes the window's hover text, here "National Unit: 0 Left", as the Settler walking to its site still counted |
| 76-81 | a Barbarian Archer pillaged near Carthage | `odds` gave 111 per mille on its hill, then 500 on flat land; the attack's own combat log said "Combat Odds: 50.0%", and the Archer won |
| 81 | `path` found a 7-turn route home for a Warrior just after Open Borders with Ethiopia were signed, while `move` said it had no path | `move` checks with the same pathfinder as `path` |
| 81 | a mission appended right after a `move` was refused while the group was still busy moving | a mission queued behind others is not checked by SASPilot, as a shift-click is not; the game checks it when it starts |
| 91 | a Settler had to cross land where Barbarian Archers had pillaged, and SASPilot could not escort it: Python has no `joinGroup` | `group unit= with=` (DLL, `joinSASPilotGroup`, using the game's `canJoinGroup`); the Settler and an Archer moved as one group and founded Hippo at turn 97, the first site `sites` ranked |
| 94 | `produce item=BUILDING_MONUMENT` in a city that had one was refused with no reason | "Utica already has BUILDING_MONUMENT" |
| 97-115 | AI contacts, war and peace | see the diplomacy notes below the table |
| 105 | putting a Galley ahead of a half-built Library meant replacing the queue | `produce ... first=1` inserts at the front and keeps the rest |
| 113 | enemy spies imposed Despotism; restoring Hereditary Rule was refused with no reason | the refusal gives the revolution timer (4) and anarchy turns |
| 114 | after `COMMAND_LOAD` the Galley showed cargo 1 but not which unit, and the Archer not its ship | `unit` gives `transport`, `cargoSpace` and `cargoUnits` |
| 114-115 | transport tried end to end | the Archer loaded in Carthage, rode the Galley two turns to (40,31) and landed in Hippo by `move`; at sea there is no unload command, as moving onto land is how a person lands, and the Galley's cargo was 0 after |

- AI contacts were the largest gap: SASGameRecord's `GAME_RECORD_AI_DIPLO_CONTACT` rows with `targetHuman=1` showed seven in the first 97 turns (tech offers, Open Borders, Zara Yaqob pressing for Paganism), and SASPilot had seen none.
  - They open the diplomacy screen in the window, from 25 places in the DLL that call the EXE's `beginDiplomacy`; Moctezuma's first-contact screen of turn 60 was still open at turn 97.
  - The screen is driven by `CvDiplomacy.py`, which the EXE calls to set the AI's line and add each reply. `CyDiplomacy` has getters for the deal on the table but none for the line or the replies, so `CvDiplomacy.py` now records them in `SASPilotScreen`: bookkeeping only, nothing on the screen changes.
  - `diplo` lists who, the AI's line and the numbered replies; `reply n=` calls `CvDiplomacy.handleUserResponse` with that reply's comment and data, the handler a click calls, so war, peace, deals and closing follow the screen's own rules. The window showed each step as it happened.
  - `contact with=` opens the screen as clicking a leader does, so declaring war and asking for peace use the screen's replies instead of commands of their own. Declaring war on the Aztecs raised AdvCiv's confirmation, `BUTTONPOPUP_DECLAREWARMOVE`, which SASPilot held and `answer button=DECLARE_WAR` confirmed; the Open Borders deal with them was cancelled, as in the window.
  - Answered at turn 97 through `reply`, in the order the window queued them: Moctezuma's first contact (peace), his Open Borders offer (accepted, and `isOpenBorders` then held), Zara Yaqob's religion demand (refused), and Pacal's offer of Polytheism for Monarchy (refused; `propose` then got Polytheism and Seafaring for Monarchy).
  - A screen closed by declaring war left `SASPilotScreen` marked open, and the next `diplo` raised "unidentifiable C++ exception" from `CyDiplomacy.atWar` on the closed screen. `getWhoTradingWith` gives -1 once the screen is closed, so it decides.
  - "Care to negotiate?" opens the trade table, which SASPilot cannot fill; decline and use `propose` instead.
- Info screens: the tech splash, era and wonder movie screens only inform.
  - The hold lets screens through, and Minimize Pop-Ups kept them queued while units had not moved, so twelve had piled up by turn 97, and a splash on display kept the diplomacy screen from opening.
  - Queued ones become `notices` in the digest and are dropped; one on display is closed as its Continue or OK button does (`hideScreen` under the name it was shown with). A religion founding uses the wonder movie screen with `data3` 1; the first version named it "BUILDING_CITY_CENTER".
- The Oracle's free tech (turn 105) waited in a held `BUTTONPOPUP_CHOOSETECH` with `data1` 1, which `todo` hid, as it left out all choose-tech popups while research was set. `todo` now lists one with `data1` above 0, and `freetech tech=` grants it through the game's `CvNetResearch` with iDiscover (DLL, `chooseSASPilotFreeTech`), which `CyMessageControl.sendResearch` cannot send.
  - After a reload the chooser was already on display (`DISPLAYED`), opened by the load before SASPilot held popups again, so `freetech` takes a displayed one too.
  - The first version only sent the message.
    - The window's button first lowers the player's choosing-free-tech count (`CvDLLWidgetData::doResearch`, the Unofficial Patch's "Free Tech Popup Fix"), which is what refuses a second grant; without it, Philosophy was granted while the chooser on display still offered every tech, Philosophy included, and a click would have granted another.
    - The binding now lowers the count as the button does, and the game was reloaded from before the choice.
- A Great Scientist listed no "Join City": missions that take a type were tested with -1 only. `unit` now lists them as `MISSION_JOIN:SPECIALIST_GREAT_SCIENTIST` and the like, and `city` gives `freeSpecialists`, where a settled Great Person counts; without it the join looked to have failed.
- Not confirmed: an Archer that had attacked and won, with no moves left, was given a move and an appended heal in the same turn; the next turn its queue was empty and it stood where it fought.
  - Ordered again, it moved at once. Codex pointed out that `CvUnit::updateCombat` clears the attacker's whole mission queue once combat resolves, so orders given while the combat was still playing out would be wiped; that fits, but the original run was not reproduced.
- Codex (GPT-6.1-Sol) reviewed this round on 2026-11-13; all fixed the same day:
  - `propose` passed any parsed item to `canTradeItem`, which assumes valid data, and checked each item alone, so two gold items could each pass and together overspend.
    - `proposeSASPilotDeal` now checks each item's data for its kind (an index in range, a living team, a city of the giver, a positive amount), refuses an item given twice, and refuses network games, where a direct deal would bypass the net messages.
  - A mission queued behind others skipped every check, so a `MISSION_MOVE_TO` off the map would have reached `CvSelectionGroup::startMission`, which dereferences the target plot.
    - A queued move or route now needs a plot on the map and a build a `BUILD_` type; plain missions take no data, and other missions cannot be queued by SASPilot. Tested: 500,500, build 99, a `UNIT_WARRIOR` as build and a queued `MISSION_BOMBARD` were refused, a queued sentry was taken.
  - `odds` could name an invisible defender under fog: `CyPlot.getBestDefender` calls its last argument `bTestCanMove`, but it is `CvPlot::getBestDefender`'s `bTestVisible`, which `odds` now sets when fog is on.
  - Dropping a feat notice by type and `data1` could also drop a queued or displayed popup of the same type and `data1`; it is dropped only when every popup of that type and `data1`, in any state, is a held notice.
  - `endturn --turns` ended the first turn before checking it and printed the last digest indented; it now ends nothing while something waits (tested at turn 84 with a civics popup held) and prints every digest alike.
  - `research` ignored `pushResearch`'s result; a failed push now says so with the queue as it is.
  - Not changed: `propose` reports that the AI accepted, not that the deal took effect; Codex noted that `CvDeal` can still reject an accepted bundle. The diplomacy screen also prepares trade data and sends ask-help and demand events of its own, so only the propose path is matched.
- A mistake of the agent's own, kept as a caution: `endturn --no-wait` sent to try the `--brief` output ended turn 70 for real with a Settler, an empty city and a civics popup waiting. The reply's `skipped` listed them.

- An effect of the missing research, worth knowing when an agent ends turns carelessly: with no research set, K-Mod's `CvPlayer::doResearch` lets the AI choose for a human (`AI_chooseResearch`).
  - It chose Animal Husbandry, which in SAS makes the Warrior obsolete. The Warrior queued at turn 0, 14 of 18 hammers done, was then dropped from the queue by `checkCanContinueProduction` (advc.064d) without a message, and its hammers stayed parked for a unit the city can no longer build.
  - Its upgrade, the Axeman, needed Bronze Working, so `upgradeProduction` could not carry the hammers over.

- Codex (GPT-6.1-Sol) reviewed the diplomacy, free-tech and notice work on 2026-11-13 (its seventh review); the next Claude session fixed and tested it the same day:
  - `reply` could answer a newer screen than the one `diplo` showed: `CvDiplomacyInterface.refresh` calls `determineResponses` without `setAIComment`, where the replies had been cleared.
    - They are now cleared where `determineResponses` clears the buttons, which also counts screens; `diplo` gives the count as `screen`, and `reply` requires it. Tested: without `screen=` and with a stale one, `reply` was refused.
  - `reply` called `CvDiplomacy` directly, skipping BUG's diplomacy events; it goes through `CvDiplomacyInterface.handleUserResponse`, which BUG extends, as a click does. No Python errors followed.
  - `setAIComment` looked up the comment's type for every player; it now keeps the raw ID, and SASPilot resolves it.
  - `freetech` closed choosers by type and count, which could discard a second award; the DLL now takes the exact chooser, by its held ID or the one on display, and reads the count from it.
  - Notices were dropped through `closeSASPilotPopups`, whose `killAll` relaunches the popups on display; `dropSASPilotPopup` now drops each one exactly.
  - `todo` missed a free-tech chooser on display. It lists it as `freeTechOwed`, but only while the game still counts a free tech as owed (`isSASPilotChoosingFreeTech`): after `freetech` took a displayed chooser, the chooser stayed in the window, as the DLL cannot close a popup on display, and `todo` would have waited for good. Calling `killAll` for it after the grant was tried and left it on screen.
  - Why it was on display at all: holding popups began with the first request, after a launch's load had already shown the save's chooser. `SASPilot.onLoad` now switches holding on at the load; on a fresh launch from the turn-105 save the chooser was then held, Sailing was taken, and The Wheel was refused as "no free tech is owed now".
- The turn digest skipped messages it had already shown, and that memory outlived loading a save, so a reloaded game's digest hid them; it now starts over with each load.
- Codex's eighth review (2026-11-13), of that round:
  - `freetech` no longer takes a chooser on display. It read the count from it and left it on screen, and a later award, or the rest of a two-tech award, makes the player choosing again and that old chooser usable once more. Since holding starts at the load, a displayed chooser is rare, and the window answers it.
  - Dropping a queued notice now counts it as launched when it was among the popups `killAll` relaunched, as taking held popups does, so the next popup keeps its sound.
  - `SASPilot.onLoad` started the mailbox itself, outside the error guard of the other hooks. It now only reads the switch and turns holding on, and keeps an error as `tickError`; the mailbox still starts on the first game update.
  - `reply` also checks that the screen is still with the partner `diplo` showed.
  - `SASPilotReplay.py` failed to notice a step marked `expectError` that succeeded, and counted `true` equal to `1`; both are differences now.
- Turns 116 to 118, continuing the game: a Work Boat sent from Hippo to a crab with `move`, with fishing boats queued behind it, woke at the crab with an empty queue and nothing built.
  - A turn-by-turn trace showed the build at the head of the queue at turn 117, then gone two seconds into the turn, with no foreign unit within five plots, so not K-Mod's danger check.
  - The cause was SASPilot's own orders.
    - `mission` passed the unit's plot as the mission AI plot, which `pushMission` records while the group can move, while the window's orders pass none (`CvNetPushMission`). The `move` from (39,32) set it; the build, appended after the boat had arrived with no moves left, did not.
    - At turn 117 the KI#176 guard in `continueMission`, meant for stale AI Worker targets, saw the boat away from (39,32) and cancelled the build.
  - `mission` now passes no plot or unit, as the window does; `CySelectionGroup.pushMission` dereferenced Python's `None`, an inherited binding fixed with the `CyUnit` combat wrappers in [KI#1091](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1091), so the DLL now takes it. The new sequence `fogplay_t116_queued_build.json` checks that the fishing boats are built.
  - Opus's Land Worker with a queued cottage (turn 40) still had moves when the build was appended, so its mission AI plot followed and it was built; the Archer whose heal vanished at turn 81 had no build queued, so this guard does not explain it.
  - Building the fishing boats directly used the boat up at once, and `mission` then read the deleted unit and raised an unidentifiable C++ exception; it now looks the unit up again by ID and reports `unitGone`.
- `info` gives the type for getters that return another info's index, such as `getPrereqAndTechType: TECH_MATHEMATICS` beside `getPrereqAndTech: 32`; finding the Catapult's tech had taken a `py` call.
- `py` names the likely cause of a syntax error on a line with `if` and `else`: Python 2.4 has no conditional expression, and three sessions on 2026-11-13 wrote one into `py` code, this one twice.
- Turns 118 to 137, preparing a siege of Gondar, Zara Yaqob's size-9 city three tiles from Hadrumetum, which founded Christianity at turn 118:
  - Pacal sold Mathematics, the Catapult's tech, for 63 gold through `propose`, five turns before research would have had it. Five Catapults and three Longbowmen were then trained, and a Settler founded Kerkouane on the Iron that Iron Working revealed, which connected Iron at once; Copper followed when its borders grew.
  - Homer, a Great Artist born in Hadrumetum, made a Great Work there: its culture went from 323 to 1,423 and the two plots next to Gondar became ours, so the siege can stage on our land.
  - A rival city in sight now gives its `defenseModifier`, as the window's city bar shows it: Gondar's was 40, with two Longbowmen in it.
  - `sites` listed (34,29) first with a found value of 0: the list is the AI's cached recommendation, which the window circles as it is, so a site can stay listed after its value has dropped. `CyPlayer.AI_foundValue` from Python gave 0 for every plot tried, so the value comes only from `sites`.
  - `produce` refused Kerkouane's Archer with no reason: the Longbowman had made it obsolete, and the window does not list it, so there was no hover text to quote. The refusal now says the window does not offer it. Utica's Swordsman was refused with the hover text "Requires Iron": Kerkouane's Iron reached Carthage, not yet Utica.
  - The Theocracy popup offered only "decline" while a revolution was possible: AdvCiv's advc.004o hides "adopt" when other civics have become available too, to send the player to the civics screen; `civics set=` is that screen. It also restored Hereditary Rule, lost to enemy spies at turn 113, with no anarchy.
  - `civics adopt=CIVIC_THEOCRACY` returned the civics list as if it had worked: the command takes `set=`, and the unknown key was ignored. Every command now refuses a key its help does not list, read from the help's `args:` part, with `player` and `fog` allowed everywhere as shared helpers read them; a scan of each command's code found no key it reads that its help leaves out.
  - The Apostolic Palace's first vote (turn 137) was held with no buttons, as SASPilot's button list did not know `BUTTONPOPUP_DIPLOVOTE`.
    - Its buttons now follow `launchDiploVotePopup`: the eligible teams as `TEAM_<id>` for an election, else `YES` and `NO`, `NEVER` when the resolution can be defied, and `ABSTAIN` under the launcher's condition; the resolution's text is in the popup and in `about`, and a vote already decided is dropped.
    - Tested at turns 137 and 147: an election between Kublai Khan (`TEAM_2`) and Moctezuma (`TEAM_4`), with `ABSTAIN`; then Kublai's resolution to force every full member to declare war on us, with `YES`, `NO` and `ABSTAIN`. Voting `NO`, with Pacal and Moctezuma, defeated it, 124 votes to the 151 needed.
  - The result of each vote came as a held `BUTTONPOPUP_TEXT` with no button, so 'todo' waited on it. Its only button is OK and `OnOkClicked` does nothing for it, so a held text popup is now a notice, like the feats.
- Turns 138 to 148, the siege of Gondar:
  - Pacal offered 6 gold a turn for Ivory, and the agent accepted in the same command as checking Ivory's effect, which turned out to be +1 happiness in SAS. Nothing was lost, as two Ivory were owned, but it is kept as a caution: read a check before acting on it. The agent then answered the next screen blindly with reply 0, which opened "Make an offer"; `diplo` first, then `reply`.
  - Civil Service made the Swordsman obsolete, as its hover text had said; Carthage's queued second Swordsman became a Maceman with its hammers, through the game's own upgrade of queued production.
  - Ten units moved next to Gondar. `mission=MISSION_BOMBARD` given to one Catapult of the stack bombarded with all six, as a group order does in the window, and used their moves, so none could attack that turn; defence fell from 50 to 26 in steps of 4. The next turn the Catapults left the stack and three bombarded one by one, to 14.
  - `odds` then found no unit in Gondar: its Crossbowman had left, and the Swordsman walked in. Gondar, Christianity's holy city with its shrine, the Church of the Nativity, was kept through the held raze popup.
  - `city` gave neither the city's religions nor its holy-city status nor its turns of unrest, which the city screen shows; it now gives `religions`, `holyCityOf`, `corporations` and `occupationTurns`.
  - A sentry order was refused for a stack with Catapults, as K-Mod lets only units that can defend stand sentry, and a sleep order for the Swordsman in Gondar: both game rules, shown by the actions `unit` lists.
  - An Ethiopian Camel Archer then killed the Swordsman in Gondar at 78.7%, chosen by the game as the city's defender over three unhurt Longbowmen; Moctezuma made peace with Zara Yaqob the same turn and named us his worst enemy.
- The first Swordsman's congratulation showed the key `TXT_KEY_FEAT_UNITCOMBAT_MELEE_SHOCK` instead of a text: SAS split BtS's melee combat type into polearm and shock, and the two new feats had no text, so a player saw the key too.
  - Both are now in `AdvCiv-SAS_main.xml`, adapted from BtS's melee feat.
  - A wider check of every literal `TXT_KEY_` in `Assets/Python` against SAS's text and the inherited key list found about a dozen more without text, such as `TXT_KEY_PEDIA_NEVER_OBSOLETE` and `TXT_KEY_STATUS_DUMP_TURN`, besides prefixes built at run time; they are left for a review of their code paths.
- Codex's ninth review (2026-11-13), of that round:
  - `info` named indices by the getter's ending, which would read a quantity, such as `getHealthBonus`, as an index and could ask a table for an entry out of range.
    - Only listed getters are named now (`getPrereqAndTech`, `getObsoleteTech`, `getTechReveal`, `getTechCityTrade`, `getTechObsolete`, `getPrereqAndBonus`, `getPrereqReligion`, `getStateReligion`), within range; finding the info itself only tries tables whose count covers the index.
  - The data checks of queued missions now run for immediate ones too, so a move off the map given at once is refused before native code sees it.
  - `batch` and `profile` called commands directly and skipped the argument check, and commands whose help names no arguments took any; one check now serves all three entry points, and such commands take only `player` and `fog`.
  - The queued-build sequence's last step could return false and still pass; sequences can now state `expect`.

## Scouting trial

On a client started with `--role play`, get a land unit ID from `SASPilotClient.py units`, then compare destinations before issuing any moves.

```powershell
python SASPilotScout.py --pid 33096 --unit 16385 --radius 5 --limit 3
```

Use the PID and unit ID from your own client. The helper keeps the full reveal mask in desktop Python, checks candidate routes in one batch, and prints a few JSON rows.

It prefers destinations without a visible foreign unit within two tiles, then uses unexplored tiles per travel turn and discounts coverage already represented by an earlier choice. Foreign contacts can be peaceful, and zero sightings gives no information about units in fog.

The radius around each destination is a proxy for line of sight, with a larger square for hills. Compare actual new visibility after a move and refresh the shortlist before committing to a second destination.

The turn-0 Pangaea trial found the same best immediate step as `scout` and also offered candidates along other parts of the frontier. It left the game at turn 0 for a playthrough. Use `tech type=TECH_...` to check what a new discovery would enable once a resource or city site becomes relevant to a research choice.

Claude Code Opus 5.5 then played that start three times on 2026-11-14 with the user coaching, saving `sas_pilot_scout_trial_run1_t028`, `_run2_t012` and `_run3_t040`. Run 3 founded city 2 on turn 40; run 1 had its Settler due around turn 41 and no site chosen.

- Loop around a city with `--around X,Y`, the user's advice for the opening: circle the capital 3 to 5 plots out (`--band`) to find city sites, huts and the nearest rivals before heading far, sites close to the capital first, as those are the ones a Settler can use soon.
  - `--ccw` turns the loop the other way, so two scouts can circle in opposite directions, the user's rule; give the faster unit the largest unknown area, and avoid sending a unit back across ground another has seen.
  - The fertile side first: green land holds the sites, desert and plains can wait.
- Each choice counts what every step of its route reveals, so diagonal steps (five new plots, against three) and hills (two plots of sight) rank higher, as the user advised.
- Each choice has `stopThisTurn`, the best-defended plot the unit reaches this turn: end turns on a hill or forest and let animals attack you there, rather than attack them. Move only to that stop, one plot at a time for a unit with more moves, and look again after each step.
  - SAS defence is not what the feature XML says alone: forest is 0 and jungle -25, but both add `iRivalDefense` 25 outside the attacker's land, so forest gives +25%, jungle 0 and a hill +25 more (`grid` now gives each plot's `defense` from `CvPlot::defenseModifier`).
  - A stop must be in sight and more than two plots from any visible foreign unit, and a wounded unit is refused until it has healed. Each rule came from a loss: the Warrior walked into a Lion on a multi-turn order (run 1); the Scout went back out at 64% health and stopped beside a visible Bear, which killed it at 99% odds though Scouts get +200% against animals (run 3).
  - Killing an animal gains a little experience, while losing the scout loses the only scout: the user's rule is to avoid animals unless something real is at stake.
- Lessons for the opening, all from the user:
  - Move the other units before founding: what they reveal can change the site. Runs 1 and 2 founded before the Warrior moved; run 3 looked from the 19,18 hill first. The `scoutBeforeFounding` reminder now says so.
  - A Scout once Hunting is in: run 1 had none, and information was what the opening lacked most.
  - Strategic resources call for a fresh look at the map: Animal Husbandry revealed a Horse beside the capital (Chariots with The Wheel, Byzantium's Cataphract later with Iron) and a Camel at the Mongol border.
  - A site needs more than resources: scout its coast, as harbours and Work Boats depend on it (Thessalonica at 12,17 was founded without, too early); weigh choke points and the neighbours.
    - The user's review of 12,17: its best food, the Banana at 14,18, already belonged to the capital; the plains south of it cannot grow much; it has no fresh water. The user's own pick, placed with BUG's dot map (Alt+X) and read back by the agent through `grid`'s `dotMap`, was 10,19: the bay's coast, fresh water from the lake at 10,18 and the Rice beside it, with the Banana left to the capital.
      - Why the coast weighs more than its visible resources, in the user's words: the land is greener, the water may hold resources not yet seen, and even without any, coast tiles grow a city further with a Harbor than flat plains can; the Marble at 8,17 would be in range too, for local hammers on wonders or to trade for gold per turn.
      - The agent's site score had counted resources only, so it ranked a plains hill first; a score should also count the plots' own food (grassland against plains) and the coast's room to grow.
      - And the west was not scouted enough before the Settler left, as the user pointed out: the Warrior turned north after one look, and the coast at 8 to 10, 17 to 20 stayed barely seen.
        - The score made it worse by taking points off a site for each unknown plot, so the fully seen 12,17 beat 11,17 and 10,19, whose radius still had fog. Unknown plots around a promising site call for a scout before the Settler commits, not a lower score.
    - The post-game review in debug mode (the user's idea, like reviewing a game of Go; run 3 loaded at turn 41 with Ctrl+Z) showed that the north was a real choke point: the land between the bay and the sea narrows toward Kublai's land.
      - A city there, near 15,22 or 16,22 with the Clam, the Marble, fresh water and the coast, would have held the pass and claimed what lies behind it; both the agent and the user had set the north aside as plains with little food. Weigh where land narrows toward a rival, not only a site's own tiles.
      - Debug also showed what no player could see yet: the north's only other resources were Iron and Sand, revealed by later techs. Iron there would have mattered to Byzantium, whose Cataphract needs Horse and Iron, and the capital has the Horse. The south was poor as well, desert and plains, and the east was blocked by the Inca.
      - So the start was tight, and the review's plan in hindsight: city 2 at 10,19 in the west for food and coast, city 3 at the north choke near 15,22 before Kublai reached it, then fill in behind it.
      - The user then weighed it the other way round: north first, as it was contested and the west was safe behind us. A northern city around the Wheat (16,23) would also have reached the Camel at Kublai's edge, the Marble and hammer hills by a river: a production city holding the pass, with Camel Archers later. Contested land first, safe land after, the same rule the agent had argued for the east.
    - Mark candidate sites with `mark`, which puts them in that same dot map: the user sees each site's city radius at a glance, and suggestions placed with Alt+X reach the agent. A site squeezed between two aggressive AIs' borders for one Gold (20,18) was dropped once Kublai's border showed three plots from the capital.
  - Adopt a civic when you are about to use it, and bundle changes: Slavery came two turns of anarchy before anything needed whipping. A whip takes at most half the city (`hurry` now shows `maxHurryPopulation`), and in SAS Slavery and forest chops both come with Masonry.
  - Chop forests on plots you will improve anyway, such as a grass hill to mine, so the chop and the improvement come in one: a forest gave 20 hammers here, not the XML's 30, as the game scales it (`builds` now shows `featureProduction`).
  - With the city governor off, nothing moves a citizen onto a new improvement: the Clam's fishing boats sat unworked for six turns in run 1. The `idleImprovements` reminder now catches it.
- A Continents game followed the same evening (Mongols, Genghis Khan, Small, Noble, fog on, play role), after the user dropped Boreal on seeing it revealed: no good site anywhere. Debug mode was then left off for both, as the user could not judge the agent's choices with the whole map in view; the review in debug comes after a game (`sas_pilot_continents_mongols_t009`).
  - Founding waited three turns while the Scout, the Archer and the Settler itself (two moves) scouted, the user's rule: the game's recommended inland hill at 55,25 had neither coast nor fresh water, and two turns of moving showed a Clam, two Whales and the coast, so Karakorum stands on the coastal forest hill at 56,27 with the Clam, a Whale, the Silver and the Rice in range.
  - New reminders from it: `huts` lists every goody hut the team has seen with our nearest unit (two huts then gave Pottery and research); `idleGarrison` lists military units waiting in a city with the nearest foreign unit and how much of the map is revealed, as the user pointed out that the Archer should explore while nothing threatened; the call stays the agent's.
  - A found order given to a Settler with no moves left stayed queued without founding at the start of the next turn; issuing it again founded the city.
  - Handoff at turn 19 (`sas_pilot_continents_mongols_t019`, peace with Bismarck and Isabella of Spain, whose Madrid is about 11 plots west-south-west):
    - City 2 planned at 55,23 (Marble, Dye, Pig, Peat, fresh water; it keeps the grass hill at 54,22 as a worked plot), then a city toward the Gold at 52,21 before Madrid takes it. `SASPilotSites.py` ranks 55,23 first; the south and east were still being scouted before the Settler commits, the user's point.
    - Karakorum builds a Worker (the Rice farm, Agriculture in), then the Settler; research Masonry, Mining, Animal Husbandry.
    - Scouting with `SASPilotExplore.py`: the Archer east (`ccw`), the Warrior toward the unseen pocket at 51,26, the Scout back to the closer west, as the user found the south overcommitted. A Panther was near the Scout at 54,16.
  - Codex's review of the day's SASPilot changes (round 38): fixed the same night, the P1 (`SASPilotExplore.py` read the new turn's events from the immediate `endturn` reply, which holds only the turn ended; it now checks `todo` first, waits for the turn and reads `turn`), hostiles by barbarian identity and war rather than slot number, and `mark` colours limited to `COLOR_` types. Still open:
    - P2: the hut branch of `SASPilotExplore.py` skips the health check and sends a multi-step hut route in one order, so a threat revealed on the way cannot stop it.
    - P3: `SASPilotSites.py` counts fresh water from any river edge of a neighbour, including a diagonal's far edge, and counts a lake as coast; the engine's own fresh-water and coastal answers would be exact where the team can know them.
    - The C++ `area` fix in `appendSASPilotPlotJson` needs a DLL build; the Python blanking in `_plotsJson` can go once it is installed.
- SASPilot changes from the trial: `grid` gives `fogEdge` (land or water of unrevealed plots beside revealed ones, which the coastline art shows), feature and resource on fogged plots as the window draws them, and `defense`; `plot` no longer gives the true-map `area` under fog, which told that a bay and a far sea connected through unseen plots; `research tech=` without `append` now restarts the queue at a tech already in it; the `unimproved` reminder says when a unit for it is in a city's queue; new reminders `exposed`, `scoutBeforeFounding` and `idleImprovements`.

## Choosing a war target

On 2026-11-15 the user and the agent read a Large Pangaea autoplay at turn 200 (Noble, fog on, 10 players) to learn how to pick a target as a player would, from the scoreboard, the Info screen and the map. Each step added a command, each checked against the game's own screen: `research ahead=N`, the Score tab's full columns in `scores`, `borders`, `map owners=1`, `targets` and `rivalcities`.

- Most rivals were weaker than us and liked us, so finding a target looked easy; the user's point was that weakness and nearness are only the start.
  - A war costs attitude: the target's friends resent it, some leaders resent expansion anyway, and attacking someone's friend angers them. A target its own neighbours dislike gains us goodwill instead.
  - A strong rival far away rarely attacks, but is not harmless, so `wartargets` flags as `threat` any rival at least as strong as us who is Annoyed or Furious with us, has us as worst enemy or fights us, however far.
- The turn-200 reading:
  - `borders`: Grace O'Malley held our longest frontier (27 plots), then our vassal Saladin (17), Tokugawa (11) and Darius (5). Tokugawa's land touched only Darius's, and Darius's only Tokugawa, Saladin and us: a pocket no friend could reach.
  - `wartargets`: a war on Darius would anger only Gandhi and please three leaders whose worst enemy he was; a war on Grace would anger five, one of them Friendly with her. We were already at war with Tokugawa, so taking his cities needed no new declaration. No rival was a threat: the one as strong as us, Grace, was Cautious.
  - `rivalcities` then changed the picture: Osaka, 5 plots away, held 14 defenders (four Samurai, three Catapults, two Trebuchets) and Susa 12, matching their high power per city (148 and 155 against our 87). The pocket was the diplomatic choice but not the cheap one; Grace's Galway, 4 plots away, was out of sight.
- What a player can see differs by source, which the commands follow; the next section maps it.

## What a player knows about rivals not met

The same day, a SAS48 SAS Large Facing Islands autoplay was stopped at turn 120 (400 BC, fog on), where ocean kept 45 of 47 rivals out of contact, to find what a player can still know about them.

A SAS48 Pangaea at turn 134 had been no use for this: all 35 rivals were already met.

The save is `sas_pilot_sas48_islands_t120` in Saves/single; a later DLL change can break it, so the findings are written here rather than relied on.

- Public, met or not, now read by `world` (and `demographics` for the averages):
  - Wonders tab: all 21 world wonders with their year, 20 of them owned by "Unknown".
  - Top 5 Cities: four of the five "UNKNOWN", yet with size (10 or 11), founding date and wonders, e.g. one held the Jewish Shrine, Oracle, Parthenon and Temple of Artemis.
    - The name does not tell an unmet rival's civilization: an unseen city shows "UNKNOWN" whoever owns it, and AdvCiv (advc.001d) even dropped BtS's naming of a met player's unseen city with its civilization's adjective.
    - Its wonders tell more, read with the Wonders list: the Natya Shastra, which the list gives to Maya, made the third an unseen city of Pacal II; the Jewish and Pagan Shrines made the first and fifth the holy cities of Judaism and Paganism; three founded at 50000 BC, the start, were capitals, so three different civilizations.
      - `world` returns these as `ownerFromWonders`, `holyCityOf` and `foundedAtStart`; read each turn, the list tracks those cities' growth too.
  - Projects mode: every project built, its team "Unknown" when not met; none at turn 120.
  - Victory screen, Settings tab (`settings`), the largest public source, as the user pointed out: what game is being played and who plays it, known from turn 0.
    - The game: difficulty, map script, world size with the real grid (432 x 32), climate, sea level, the AI's map reading (navalHeavy=1 here), 48 players, starting era, speed, options (No Random Events, Aggressive AI) and disabled victories, and the mod build the save was made with.
    - Rivals not met, when the setup is known (advc.190c): the Other Players panel names those whose pick was not random. Here 12 of the 45: Hannibal of Carthage, Ewuare of Benin, Charlemagne of Holy Rome twice and a second Pacal II of Maya with their traits; China twice, the Ottomans twice, Greece, Russia and the Mongols by civilization only (leader random).
      - A random setup can repeat a leader or civilization, or, under Lead Any Civ, pair any leader with any civilization.
      - 33 fully random were only counted.
    - What the named half implies: a civilization brings its unique unit and building (Carthage's Numidian Cavalry and Punic Agora), a leader his traits. A random leader is drawn among the civilization's own leaders, and a random civilization among those listing the leader (`CvInitCore`), unless Lead Any Civ is on, so `possibleLeaders` narrows "Mongols" to Genghis or Kublai Khan.
    - Each leader's AI personality, from the Sevopedia leader panel (an early SAS addition, ranked from its predumped cache): war odds, attitude, wonders, units, razing, victory weights and favorite civic, each ranked 0-100 among all leaders.
      - Here the two met, Pericles and Pacal, rank low for war (43 and 29) and high for wonders (80): calm neighbours and wonder rivals.
      - Hannibal and both Charlemagnes rank 86 for total war, and the Mongols 86 or 100, with Genghis 100 for razing.
      - Set beside the map and distances, this tells which rivals to prepare for before contact.
      - All 4290 cached values matched the live XML.
  - Victory screen: "Rivals left: 47" under Conquest; the Apostolic Palace "Built by An Unknown Civilization" for Hinduism with 84 total votes, which grow with that religion's spread; the United Nations "Not yet built".
  - Religions tab: every founded religion's date and world influence (Paganism 16000 BC to Islam 820 BC, 1% to 4% each); holy city and leader only for Christianity, whose Corinth, under Pericles, we had seen.
  - Demographics: best and worst rank only the two rivals met, but the rival average counts all of them: our GNP was 141, the two met 130 and 131, the average 105, so the unseen rivals were poorer.
- Known only from contact or sight: a fully random rival's leader and civilization (the Settings tab names them once met); the Score tab lists only met players (BUG's `isShowTeamScore` hides unmet teams); national wonders show for met players in cities seen; a holy city or headquarters once the city is seen.
- Known only from espionage: a rival's current research (`canSeeResearch`) and power (`canSeeDemographics`). At turn 200 of the Large autoplay, three of nine rivals' research and seven of nine power ratios were visible; at turn 134 of the SAS48 Pangaea, no research and four power ratios of 35.
- Opening the Victory screen in this save raised a Python exception, fixed as [KI#118.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-118.2).
- The Timeline left out the public events of players not met, which the game announces to everyone; it now lists them in their faraway-land form, as [KI#300.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-300.2) records.
  - `timeline` reads the tab through its own filter (`CvInfoScreen.getTimelineRecords`).
    - On this save it listed 51 entries, matching the tab line for line: 28 public announcements with no player named, and from the two players met, Pericles entering the Medieval era at turn 114 and first to Monotheism, Currency and Sacred Architecture, Ptolemy born, Knossos founded.
    - That is contact intelligence the Score tab does not give: the era and the techs a rival reached first.

## Map composition and contact

On the same turn-120 islands save, the user asked for the map's composition as takeaways rather than flags: navalHeavy says little alone, since Archipelago makes snaky continents and its Tiny Islands option islets, and on SAS Large Facing Islands, where each rival sits on its own island across a channel (the script's World Picker preview shows two facing rows), little army is needed, though an unexpected one can surprise.

- `geography` reads only revealed plots. Here: our island fully explored, 68 land plots, all but one ours, and no met rival on it; Pericles's and Pacal II's islands partly seen across the water; 437 of 13,824 plots seen (3%); bonuses on seen plots led by Copper, Clam, Whale and Fish, a third of them seafood.
- Takeaways it drew, each from a rule checked in the DLL:
  - No rival on a fully explored home landmass: an invasion needs transports and shows its ships first, so defend the coastal cities facing rivals and keep the army light; a rival may not expect an army of ours either.
  - Little unowned land left: growth means settling overseas or taking cities.
  - Contact speeds research, as the user pointed out, the autoplay being far behind for lacking it. With `TECH_DIFFUSION_ENABLE` off, as in SAS, `CvPlayer::calculateResearchModifier` adds `TECH_COST_TOTAL_KNOWN_TEAM_MODIFIER` (30) times the met teams knowing a tech over all teams alive: with 2 of 48 met, at most 1.25% on any tech, against up to 30% with everyone met. Met teams also trade techs, resources and open borders.
  - Open borders overseas: foreign trade routes need them (`CvTeam::isFreeTrade`), a route to another landmass adds `OVERSEAS_TRADE_MODIFIER` (100%), and without them `CvUnit::canEnterTerritory` keeps our units and ships out of a rival's borders, so they also open the way to further rivals. We had them with Pericles, not with Pacal II.
  - The AI's navalHeavy reading makes it scrap land units first, pay more to upgrade them, and favour coastal sites and naval targets.
- `victory` adds the world totals the Victories tab implies: our 2.53% of population was 34 of 1,346, so the 47 rivals averaged about 28, and Pacal II, at 31, was typical; we were above average.
- `geography` returns the script's World Picker preview (DDS, with PNG renders where `map_preview_dds.py` made them), which every player sees at setup: a sample of the script, not this game's map, but its shape.
- The contrast, at turn 300 of a Huge Pangaea (fog on, 45% of the map seen): 14 land neighbours on our landmass, all 14 rivals met, so up to 28% faster research per tech; land-heavy for the AI; 58 unowned plots, but between rivals' borders, so gaps rather than room.
  - That run also fixed three slips of the first version: a median taking the upper middle value, "room to settle before rivals arrive" on a shared landmass, and 30% claimed for everyone met where our own team in the count makes it 28%.
- Commands' cost in game: `geography` 8 ms on the islands map (437 plots seen), 21 ms on the Pangaea (2,715 seen); `victory` 2 ms; `settings` 7 ms.
- Sea crossing: `geography`'s `seaCrossing` showed the AI's coast at turn 120 reaching both met neighbours' islands with Galleys known, while SAS has no Caravel, so the first ship that may enter ocean was the Privateer, 7 techs (about 60 turns) away. Along the row of islands boats could go at once; across the channel only much later.

## Islands replay from turn 0

The user then had SASPilot replay the same start (`WILLEM_VAN_T0000_SAS48_SAS_LARGE_FACING_ISLANDS_..._START`, fog on) to see what scouting by sea gives against the AI's 2 contacts at turn 120. The opening's mistakes, each pointed out by the user, are the lessons:

- The capital went on the river plot (99,25) on turn 0, the AI's site but four turns earlier. It is inland, as `shore` (added for this) showed, so no boat could start before a second, coastal city: a deliberate trade of naval scouting for a fresh-water capital, which the user noted.
- A Warrior was queued first from habit. On an island alone, one Warrior to explore is enough; the second pushed the Settler back, and the Settler pushed the Swift Worker back, so at turn 38 the capital had no improved tile while its Cow, Sheep and Rice waited. The order for a solo island start is Swift Worker, coastal Settler, boat.
- Research first aimed at Writing, for open borders, before any contact; open borders matter only once a boat has met someone. `resources` (skipped, though written for this) showed Cow and Sheep for Animal Husbandry, Rice for Agriculture, Gems and Stone for Mining, and around the west site Rice, two Clams and a Whale, so research became Agriculture, Animal Husbandry, Mining.
- Adopting Slavery from Masonry's popup cost two turns of anarchy; `popups` now shows the anarchy a civic or state religion change would cost before it is answered.
- Fog busting: a Barbarian unit spawns only on unowned land no civ sees, at least `MIN_BARBARIAN_STARTING_DISTANCE` from civ units (`CvGame::randomBarbarianPlot`), so `reminders` gained a fog-busting check with the posts covering the island's unowned land, hills first and furthest from our cities on a tie.
  - Two hill posts covered 27 of 45 unowned plots.
  - It was the least urgent of these, as borders soon took much of the land: Amsterdam's expansion at turn 32 did much of the scouting too.
- Utrecht was founded at (94,25) at turn 38, coastal on hills, which `sites` ranked first (5,692 against 3,906 for (99,29)). `reminders`' new water-scouting check then said to build a Work Boat there, after first saying, wrongly, to build one in the inland capital; it now checks each city and skips lake cities.
- Turns 39 to 61: Utrecht's Work Boat came out at turn 56 (it grew to size 3, so not the 30 turns first shown) and went exploring; a whip of 1 population finished the next Settler, and The Hague was founded at (99,29) at turn 59, the AI's site some seven turns earlier than the AI. Writing came at turn 58; research then went to Metal Casting and Bronze Working. No contact yet at turn 61.
  - A Worker's queued Rice farm at (100,27) was skipped, though `canBuild` allowed it, and the pastures on Cow and Sheep supplied nothing for want of a road: `reminders`' unimproved check showed both, so give Workers roads with their improvements.
  - Gold was running out (-1 a turn) at 90% research; 80% balanced it.
  - The fog-busting check now also lists posts whose every unowned plot something else sees (visibility count 2 or more), so both Warriors were shown free once Utrecht and The Hague lit the land; and the water-scouting check ranks the ships a sea city can build by hammers per move, with strength (Work Boat and Galley both 15 per move; the boat has no strength).
- Saved as `sas_pilot_islands_replay_t061`: Amsterdam (size 2) building a Settler for the east site (103,25), Utrecht a Work Boat for its Clam then a Galley, The Hague a Work Boat to explore the other way; two Swift Workers (one farming Utrecht's Rice, one farming the capital's Rice then quarrying Stone); the two Warriors free to wake.
- Still at turn 61 (2026-11-15), the user questioned two choices. The Hague's own plots are tundra, ice-locked coast, river and Fur, plus two grassland hills, and its only food bonuses, the Sheep (98,27) and the Rice (100,27), lie in Amsterdam's radius too.
  - The site works only by moving food between cities: Amsterdam, food-rich with its Cattle, could spare the Sheep. A food-poor Amsterdam, or one needing the plot for a hill or Horse, would have made it a poor site.
  - `work city=24578 x=98 y=27` claimed the Sheep for The Hague (+2 to +4 food), and Amsterdam took its idle Gems mine (1/3/7): its Settler stayed at 11 turns, for 6 more commerce.
  - Amsterdam's freed citizen first stayed unassigned, so the next click made it a specialist instead of working the Gems; `citizens` now shows `unassigned`, and `work` returns the losing city as `claimedFrom`.
  - The Hague's Work Boat would have taken 14 turns against Utrecht's 2, and Utrecht was building one already: Work Boats come from the stronger production city. The Hague builds a Swift Worker instead (10 turns), as three cities share two Workers.
  - Saved as `sas_pilot_islands_replay_t061b`.
- The user then marked (102,28) as a better third site: flat grassland for cottages, open coast at 2 commerce instead of ice, the Horses, and less overlap with Amsterdam. On an isolated island, commerce sets the pace of research, so coast and cottages count for more than hammers. We reloaded the turn-56 autosave, before the Settler left.
  - The Settler finished at turn 57 without the whip (96 of 100 hammers), and The Hague was founded at (102,28) that turn, two turns earlier than at (99,29).
  - The north Warrior was first sent to the new city, which the user called redundant, as the Settler had scouted the way; it went back to its post.
    - `reminders`' fog-busting check now says whether Barbarian land units can still spawn on our landmass at all (unowned land plus half the unowned shelf against half the handicap's `iUnownedTilesPerBarbarianUnit`, advc.300): 24 plus half of 31 gave 39 against 27 on Noble, so they still can.
    - It also names cities with no defender for freed posts, and says when every unowned plot is in sight.
  - The user asked for city sites planned and marked early.
    - `sites` needs a Settler, so `plansites` rates every legal site with the AI's found value; it gave only (99,21), as the AI values sites near our cities at 0.
    - With `legal=1`, the coastal corners (96,22) with two Clams, (103,25) and (95,28) came up, and `mark` put all four on the dot map with signs, after a fix for a colour check that had failed every call.
  - The Rice farm skipped in the first run needed The Wheel, as SAS requires it to work on Marsh; research went to The Wheel, which also brings the roads the pastures need. The Worker went to pasture The Hague's Horses instead.
  - Saved as `sas_pilot_islands_replay_t060_sites` (turn 59, for the AI site-value note) and `sas_pilot_islands_replay_t060` (turn 60, Warriors fortified, Worker on its way to the Horses).
- Turns 60 to 71 (2026-11-15):
  - First contact at turn 65: the automated Work Boat met Pericles of Greece to the east, 55 turns before the AI's two contacts by turn 120 in the first run. Peace, then open borders both ways, which he accepted; he refused Metal Casting for nothing. A turn loop had ended the turn six times against the open diplomacy screen, so `todo` now has one `blocking` flag that counts it.
  - `rivaltechs` laid his tree beside ours: he knew five techs we lacked, and the only one we had that he lacked, Writing, is not tradeable in SAS (nor The Wheel), so research went to Literature, which nobody met has and which he cannot start without Writing, as a trade good.
  - The user suggested sending the second Work Boat west rather than spending it on the Clam: Utrecht builds a boat in a few turns, while its Galley was 11 away. It found the way west blocked by ocean, so the land seen there waits for the Galley.
  - The Wheel came at turn 63, which SAS requires for work on Marsh: the Rice farm at (100,27) began, for The Hague. Roads went to the Sheep and the Cattle with the new `buildsteps`, a Cottage beside Amsterdam's river, and pastured Horses for The Hague.
  - Rotterdam was founded at (96,22), the two-Clam corner, at turn 71. `reminders` now lists food bonuses two cities share (`sharedBonuses`) and can mute a check or one entry.
  - Saved as `sas_pilot_islands_replay_t071`.
- Turns 71 to 75 (2026-11-15):
  - The domestic overview showed Utrecht, our largest city, making 1 research: its governor worked four forests while coast plots of 3 commerce, its Clam and its Rice lay idle. Working the Clam and then the new Whaling Boats took it to 9 commerce at the same food, and the Whale, a new resource, raised its happiness margin from 1 to 2.
  - The user pointed out that a Whale, new to us and +1 happiness, beat a second Clam; `resources` now gives each resource's happiness and health and how many we already have.
  - Literature went to Pericles for Mysticism only: he refused it for any of his three other techs, and every resource offer. `rivalMoods` now watches each met rival every call (attitude, the techs and resources it would trade, our offers with last copies marked), after a first version lost its state through the session's JSON. It found him offering Wine.
  - The farmed Rice went to The Hague (+3 to +5 food). The first `work` click only claimed it from Amsterdam and left The Hague's citizen in a specialist slot; `work` now clicks again when a click only claims.
  - `trade` now gives the trade rules from the XML: in SAS, Writing allows tech trading and open borders, Currency gold.
  - Research: Calendar, which nobody met has and which unlocks Hinduism, then Metal Casting. Saved as `sas_pilot_islands_replay_t075`.
- The user then pointed out that both Work Boats explored automatically around Greece, already met, while the map puts rivals east, west and facing north or south.
  - Path tests read a failed route west as ocean and the west as reachable only round the world; the user corrected it: SAS_Large_Facing_Islands links east-west neighbours by coast lanes (its default "E-W Coast Bands"), and the pathfinder plans only through revealed plots.
  - `geography` had listed no map options, as it showed only non-default ones; it now gives every option with its value (`mapOptionsAll`) and the script's description.
  - In the game's code, a unit on a plot it may no longer enter (open borders ended, culture took the plot) is moved to the nearest plot it may enter, or deleted when there is none (`CvPlot::verifyUnitValidPlot`); the water-scouting reminder now says so for a ship exploring inside a rival's borders.
  - `seareach unit=` gives, per direction, the unknown coast the ship can reach and its turns, skipping water it may not enter, marking a met rival's waters, and recommending the nearest other direction.
  - We reloaded the turn-68 autosave (AutoSave_BC-2120; `todo` now gives the year beside the turn) and sent the boats to unknown coast directly, east past Greece and west.
    - The same turn the east boat met Pacal II of the Maya, the second contact at turn 68.
    - He refused open borders (DENIAL_NO_GAIN) and Construction (tech monopoly), and gave Metal Casting for Fishing.
    - `rivalMoods`' first report on a rival now includes open borders.
  - Saved as `sas_pilot_islands_replay_t068b`.
  - The user's takeaways: with 48 players in two rows and east-west coast lanes, 24 civs (our row) can be met by Work Boats and Galleys alone, so the AI's 2 contacts by turn 120 were a large misplay; and the central, inland capital cost us most, as no boat could come before Utrecht, the first sea-coast city.
- Second replay from turn 68 (`t068b`), turns 68 to 82 (2026-11-15):
  - The coast-lane rule of SAS_Large_Facing_Islands (lanes along each island row's centre row, plus or minus one) put our row's lanes on y 24 to 26; `geography` now gives them (`coastLaneRows`) and `seareach` prefers them, avoids leaving them toward the near map edge, and weighs a non-wrapping edge as 5 turns.
    - Each rule came from a mistake the user caught: the boats went north along the edge, and round Suleiman's island by the north into the ice.
  - The west boat stood at Pacal's island at turn 68: the Maya are our western neighbour, met through it, and his closed borders end the way west. The east boat crossed two Greek plots to the lane beyond Greece and met Suleiman of the Ottomans at turn 75; his borders, closed too, then covered the coast past his island, so the east route waits for open borders or an ocean ship.
  - Trades: Mysticism from Pacal for Seafaring (his offer), Calendar for Sailing, Construction from Pericles for Literature (only Mysticism in the first run, as we lacked Mysticism then), Polytheism from Suleiman for Literature. By turn 82 we had bought six techs and researched Literature and Bronze Working; research goes to Code of Laws then Currency, which no one can sell us.
  - The Settler went north-west for the Fur this time (Rotterdam at (95,28), turn 72), as the user argued that a happiness resource helps every city at once while water plots wait for boats; the Rice went to The Hague, and Cottages to the grassland and Amsterdam's hill, as gold sets the pace on an isolated island.
  - Rules the user gave, now in SASPilot: scout and move one plot at a time (`step`, and `move` refuses a longer path without `whole=1`); move the scouts before trading, as a new contact changes what a tech is worth; buy what rivals sell and research what nobody met has (a `research` reminder); techs lose value as they spread, so sell new ones fast.
  - SASPilot fixes on the way: a `work` click that only claims a plot is said so (`claimOnly`), as the game applies the click after the reply; AI offers of techs we already have are rejected by the turn helper; `buildable` gives happiness, health and culture; the Greatest Civilizations screen is detected, though its ranking is lost in a throwaway instance (a proposal is in `changes_new.md`).
  - Saved as `sas_pilot_islands_replay2_t082`.

## Ireland Continents replays, 2026-11-19

A Standard Continents map (Grace O'Malley of Ireland, fog on, `GRACE_T0000_STANDARD_CONTINENTS_..._START`), replayed from turn 0 several times to compare openings, then played by the user in the window with the agent following through `SASPilotWatch.py`. Each rule below came from a slip the user caught or an idea of theirs; the tool change it led to follows it.

- Dublin (18,8): coastal, with Fish, Crab, Deer, Sheep and Stone in reach, and a forested plains hill at (17,9) that gives 0/3/0 unimproved.
- Openings compared:
  - Work Boat first (run 1): the Fish boated at turn 9, size 3 by turn 18, Settler at turn 36, but nothing improved on land until turn 25.
  - Worker first (runs 2 and 3): the Worker at turn 14, but Dublin grew slowly, and its first useful job was a quarry, which is hammers, not food. The Settler came about turn 45, and Cork, founded at turn 53 at 21,15, found Persia's culture already on 10 of its plots: reloaded.
  - The user's version (runs 4 and 5): stall growth on the 0/3/0 forest so the Work Boat comes on turn 7, not 9; then a Scout, not an Archer, as filler while Dublin grows on the Fish; the Settler at size 3. The Worker comes after the Settler, as Dublin's best food is on water and a Worker has little land food to improve early.
  - Rule: look at where a start's food is before choosing its first builds. On land, a Worker first; on water, boats first and a late Worker.
- Food as production: a Settler or Worker takes the food surplus as production and stops growth. So grow first when the food bar is nearly full (`reminders` now says so), and judge tile swaps by food plus hammers during those builds. `citizens` now gives `foodSurplusToProduction` and `swaps`, each single tile swap's build turns, food and growth, which made the forest stall a computed trade.
- The Scout over the Archer as early filler: 15 hammers against 25, 2 moves against 1, and huts give it no bad result. On Noble one Barbarian can come out of a hut from turn 0 (advc.314 holds back only two or more until turn 16). `trainable` shows `noBadGoodies`, and the hut reminder names the risk and a safe unit.
- City site 2, the user's reasoning: settle the contested centre first and the safe edges later.
  - Persia's border at 17,19 and the northern desert left north-east as the only lane, so 21,15 (a plains hill with fresh water, the Gold, a Camel, flood plains and oases) beat the AI's 20,12, which only poked out of our cocoon and overlapped Dublin. The safe west waits, as 13,11 keeps both the Whale and a Camel.
  - `SASPilotSites.py` missed 21,15 too; it now reads river and fresh water for every revealed plot, counts flood plains, oases and desert, rates the user's dot-map marks, names the nearest rival border's owner and direction, counts rival-owned and at-risk plots, and groups nearby sites.
- Scouting: radial and outward unless an inner pocket reveals more; one plot at a time near known animals; end turns on forest or hill; no back-and-forth; heal where the unit stands unless the plot is unsafe, as walking home bought no time.
  - `SASPilotExplore.py` keeps a target, avoids its last plots, remembers hostiles and stops when an area is done; `scout` gives each step's direction; `unit` compares heal turns where it stands with a friendly plot or city (DLL binding `CyUnit.healTurnsAt`).
- Facts read from SAS's XML while playing, as a mod-mod may differ: Grace O'Malley is Financial (+1 commerce on plots with 2 or more, so coast gives 3) and Aggressive; Persia's Immortal replaces the Swordsman and needs Copper or Iron, so denying Iron alone does not stop it; Chariots and Horse Archers need Horses, and Camels give their own line (Camel Archer with Mounted Combat).
- A Settler walking to a contested site goes behind a screen: the user's hindsight on the route to Cork, where a Lion came within 2 plots; the Scout ran a turn ahead from then on.
- A turn ended with no research chosen loses nothing: the user tested it at turn 25, and the beakers went to whichever tech was chosen next.
- SAS's Scout may climb peaks (`bCanMoveImpassable`), safe look-outs that animals cannot reach; `unit` now says `canMoveImpassable`, and `SASPilotScout.py` keeps peaks for such units.
- Research one tech at a time, as a long queue locks in a plan made before the map was known: a hut's free Pottery changed the plan at turn 16. `research` shows, per tech, which known resources it would improve (`forOurResources`): Agriculture had none. In SAS, Slavery comes with Masonry, and Camels give their own mounted line (Camel Archer with Mounted Combat).
- Named saves at decision points, never left in an autosave: an autosave is named by game year, so a replay reaching the same year overwrites it. `SASPilotWatch.py --saves PREFIX` takes them itself.
- The user's own run, played in the window with the agent watching, against the Worker-first run, read from both saves (`sas_pilot_ireland_replay_t053_found` and `_t042_cork_founded`):
  - Worker first: the Settler at turn 45, Cork founded at 21,15 on turn 53. One turn earlier, Persia already owned 6 plots of that radius, the band 19-22,16-17 up to the hill, from a city we never saw; the Horse at 21,18 lay unrevealed behind that border.
  - The user's run: the Settler at turn 36 (the Work Boat stall, a Scout as filler, growth on the Fish), and Cork founded on turn 42 one plot north, at 21,16, to take the Horse. No Persian plot in its radius, and the Persian cities seen, 17,26 and 18,21, were 5 or more plots away.
  - The eleven turns decided it: Persia's culture reached the band next to the site between turns 42 and 52. Denying the Horse, the only one seen and the likely reason Persia pressed that way, was the user's reason for the extra plot.
  - Scouting Persia's side early mattered too: the Worker-first run never saw the city behind the border, while the user's Warrior found both Persian cities and the Scout the Horse before the Settler arrived.

### Validation run, the agent alone

Later the same day the agent replayed the map from turn 0 with the tools alone, to test them against the user's run; the user commented as it went. Saves: `sas_pilot_ireland_val_t012_scout` to `_t051_trades`.

- Milestones against the user's run:

| Milestone | User | Agent |
| --- | --- | --- |
| Work Boat | turn 7 | turn 7 |
| First contact | Persia, turn 23 | Sitting Bull 14, Persia 18 |
| Writing | turn 36 | turn 44 |
| Settler | turn 36 | turn 39 (whipped) |
| City 2 | Cork at 21,16 on turn 42, with the Horse | Cork at 25,13 on turn 44 |

- Pasargadae (20,18) took the Horse on about turn 41, while the Settler walked; three turns too late for 21,16, as in the Worker-first run. The Settler went to 25,13 instead, a coastal hill with Corn, Clam and Pig, hammer-poor but a chokepoint against Persia.
- What cost the turns, each now in the tools:
  - The Scout ended a turn on flat ground and a Bear out of the fog killed it at 74% odds (reloaded): `SASPilotExplore.py` now prefers turn stops on hills and forest. Animals also hurt rivals, so avoiding them is the default.
  - In SAS, Animal Husbandry obsoletes the Warrior, and the queued Warrior vanished with its hammers: `reminders` now warns when the current research obsoletes a unit queued or partly built.
  - Slavery was adopted at size 2 for 2 turns of anarchy, which stopped production as well as research: `civics` now lists each candidate with its anarchy turns, upkeep change and the cities that could whip now, and a change with anarchy needs `confirm=1`.
  - A chop meant for the Settler fed a filler Work Boat: `builds` names the city that gets the hammers and its current build.
  - `produce` without `append=1` replaced the queue, and the second Warrior was lost the first time.
- Other rules from the user's comments, each in the tools:
  - A promotion heals half the damage and its pick can wait for the matchup, so hold it while healthy: `unit` gives `promotionHealsNow` and the advice. Taken at 17 damage it healed 8; held until a Lion fight left 48, it healed 24.
  - A whip trades a citizen (24 food to regrow at size 3) for hammers: `hurry` gives `whipTrade`. At that stage it was a last resort.
  - `directions` sums what is known in each of 8 sectors around a city (good and poor land, fresh water, resources, rival plots, the unknown edge), so scouting skips land the map already shows as poor, as the tundra south-east.
  - `citizens` lists the swaps with the most food as `growthSwaps`: sorted by build turns, the improved Fish (+5 food, 0 hammers) was hidden.
  - A sleeping garrison with no threat near wastes a unit; the Ancient Maceman (Warrior) is meant to roam in SAS. The reminder now says what to do instead.
  - Trades are checked every turn. A tech we give stays ours and can be traded again; gold and resources are spent once. A tech another met civ also knows can be sold to the buyer by them first, so sell it now; if the buyer can pay nothing, a gift earns goodwill. The reminders count the met civs knowing each tech and name these cases. Met with the most civs, we broker.
  - Resource trades decide more than open borders: sell spares for gold per turn, buy rarely. Gold enters a deal when either side has the gold-trading tech (`CvPlayer::canTradeItem`), and resources need the two trade networks linked; the reminder lists spare copies and who can pay.
  - Seafaring gives coastal trade in SAS, linking two coastal cities without a road.
- From turn 51 the user's comments showed what the tools did not weigh, as of 2026-11-19 (save `sas_pilot_ireland_val_t054_plan`):
  - Expansion outran support: a Settler was queued with 2 cities, 1 Worker and no defender, while 5 resources in our borders stayed unimproved. A reminder should flag a Settler queued or out while a city has no defender or there is less than about one Worker per city.
  - The Settler was queued before a site was chosen. `plansites` rates only fully revealed plots, so a site at the fog's edge never ranks; it should list fogged candidates with how many of their radius plots are unknown.
  - Site value alone pulled toward far sites, such as Crab at 29,14, 11 plots from Dublin, and Corn at 24,22, 14 plots away past Persia. `plansites` should give each site's distance to the Palace or nearest government center, its estimated distance upkeep, and whether it keeps the empire compact.
  - Overlap: 20,12 shares tiles with Dublin and 29,14 shares 2 with Cork. Overlap is fine when no better site exists, but avoid it where possible, especially over strong plots. `plansites` counts shared plots but not their yields or bonuses. Marking our own cities on the dot map shows overlap, but the done-with reminder then asks to clear those marks.
  - Calendar was researched with no plantation resource in our borders, then nearly dropped for The Wheel. Yet `techs` (the Foreign Advisor's tech tab) showed Calendar, 56 of 80 done, as a tech no met civ has: trade stock. Tech choice should weigh our resources, the chosen strategy, and the market: research what nobody has, trade for the rest.
  - The Wheel, Bronze Working and Writing have `bTrade` off in SAS, and Construction needs The Wheel before we can receive it. So `trade with=4` left both The Wheel and Construction off the table, while `research ahead=` listed Cyrus as holding them. Both replies should say why a held tech is off the table.
  - Since we have Writing and none of the three met civs does, they can trade techs with us but not with each other, which makes us the only broker. `techs` shows it; read it every turn.
  - No stated plan: the empire is food-rich and hammer-poor (Dublin: 15 food, 2 hammers), with Persia at 3 times our power, so the plan is economy with minimum defense: an Archer per city and an escort for each Settler.
    - Whipping should be for hammer items only, with 1 citizen, at the happy cap or onto a poor tile, with a Granary first; in SAS, Workers and Settlers already eat surplus food.
    - A stated plan the reminders check against would catch drift.
  - `players` does not show a met rival's state religion, which a player sees on the scoreboard; it was needed to judge a Paganism conversion popup.
- The same day these became reusable checks, generic so other strategies, maps and rules are read from the game rather than assumed:
  - `plansites` gives each site's distance to our government center, the nearest rival city, the shared plots with their yields and the unknown plots; `upkeepReference` gives what our cities pay at their distances. At turn 54 it showed Crab at 29,14 at 14 plots and Corn at 24,22 nearer Pasargadae than any city of ours.
  - `research` gives each tech's case: who sells it, who would buy it, what it unlocks and leads to, the resources it improves, and the needs it meets, with each unit's resources. Bronze Working's Axeman needs Copper or Iron, neither seen, and The Wheel's Chariot a Horse seen only at Pasargadae: with no metal or mount, the Camel is the military option.
  - `trade` gives each held tech that is off the table with why. Reminders: `expansionSupport`, `homeUnknown`, `happyHealth` (happiness binds first for Dublin at 1 to spare, no trait helps, and no trade link with any met civ yet for health-for-happiness trades), `whip` (the city is capped and growing wastes food, or the citizen regrows fast), research with no case. `players` gives met rivals' state religion, and a mark on our own city stays.
  - `plansites` marks a site `contested` when a rival city is at most 2 plots farther than ours: 20,12 and 24,22 were.
    - The user then pointed out that 24,22, 9 plots from our nearest city and nearer Pasargadae, could not be defended: we would build and improve it for Persia to take.
    - Growth is radial, with a dart ahead only for a chokepoint or the map edge and with defenders, so `priority` now gives `first` (contested within 6 plots), `dart only` (contested beyond) or `can wait`.
    - The user next noted the plains around 28,21: very low food and no bonus, so a city there would not grow, nor link to our land short of taking Pasargadae.
    - `foodAtSize6` now weighs a site's natural food against 6 citizens' needs (28,21: -3, so `skip`), and a site with 4 or more unknown radius plots is `scout first`, as the food check first wrongly skipped 14,10 and 26,8 west and east of Dublin, 8 plots unknown each.
    - So 20,12 goes first, while the low-value east (29,14) and the coastal fillers, uncontested and with 8 unknown plots each, wait for scouting, as the user judged.
  - Trade and exploration, checked in the DLL after the user recalled it: a foreign trade route needs open borders, the partner city revealed to us (advc.124) and connected networks, so `trade` now gives `tradeRoutes` per civ.
    - The AI values our map by the plots we revealed that it has not, land 5 and water 1, divided by 10 (`CvTeamAI::AI_mapTradeVal`), so every land plot scouted before Paper raises its price.
  - The user named happiness the focus of this game. `limits` gathers the sources: Dublin binds on happiness (1 to spare), no trait helps, Paganism as state religion would add +1 but only in Cork, the one city it has spread to, and the Gold at 20,14 (+1, workable with Mining) lies in site 20,12's radius, which `plansites` now names as `happyBonuses`. Six happiness resources were seen, all outside our borders.
  - The user then pointed at the military: no defender anywhere, Persia at 3 times our power and aggressive AI on, while Dublin made 2 hammers a turn, so an Archer took 13 turns.
    - Archers moved ahead in both queues, and `lowProduction` names a city's hammer sources: Dublin's Stone quarry (5 hammers) and hill mines were all unbuilt, since Dublin worked only food tiles.
    - The user's summary: tend our own garden first, defense, Workers, hammers and happiness, before ambitious plans.
  - Turn 56: Calendar founded Hinduism in Cork.
    - Cyrus followed Paganism, which had also spread to Cork, and Sitting Bull and Mehmed had none, so Paganism was adopted for 1 turn of anarchy: Cyrus went from +2 to Pleased (+4).
    - The user's caution: a state religion other than a neighbour's costs about -3 to -4 with them, so converting to our own faith can cost more diplomacy than it gives.
    - `religion` now lists who shares each faith and who follows another.
  - Turn 57: the new `whip` check named Cork's Archer, 1 citizen regrowing in 4 turns at +6 food, and it was whipped. The trade reminder then wrongly said Cyrus could buy Calendar from Sitting Bull, who knew it, but neither had Writing, so they could not trade techs; it now counts a holder only when the holder or the buyer has the tech-trading tech.
  - The user then asked how often Slavery had been used: twice in 20 turns (the Settler at turn 39, Cork's Archer at 57), for 2 turns of anarchy at turn 37.
    - The agent first called that premature, but the Archer whip alone saved about 12 turns in a 2-hammer city with no defender, so the two whips likely repaid the anarchy; the rule is to weigh the anarchy's cost against what the civic returns soon.
    - Combining it with the Paganism switch would not have saved anarchy either: the DLL refuses a second change while anarchy runs (`CvPlayer::canRevolution`, `canConvert`), so each change costs its own, and only a golden age makes them free.
    - `civics`' help now says to weigh the anarchy against the civic's near-term return.
    - Hinduism's holy city still gives Cork culture.
  - Turn 58: the Granary first went to Cork; the user pointed out it belongs in Dublin, the +9-food city about to cap and whip repeatedly, while Cork, size 1 after its whip, builds the Work Boat for the Clam.
    - The `whip` check now names a food-keeping building only for a city whose whip pays.
    - At turn 59 `idleGarrison` told Cork's only Archer to go exploring with Pasargadae 7 plots away; a city's only defender now stays home when a seen rival city is within 8 plots, while the 2026-11-14 rule to explore still holds where nothing threatens.
  - Turns 59 to 63, the garden first: Dublin's Granary moved ahead of its Archer, as the user advised whipping a hammer item such as a Granary rather than a food-built Worker while Cyrus was Pleased; a citizen moved from the Crab (4/0/4) to the hill forest (0/3/0), taking Dublin from 2 to 5 hammers, food it could not use one citizen from its happy cap; research dropped from 80% to 70% when gold ran out in 5 turns; the Granary was whipped at turn 63 for 1 citizen.
    - Cork, growing fast on its Pig, whipped its Work Boat, which went to the Clam.
    - The Scout, drifting back, got `scout`'s new `frontiers` and found Cahokia (Sitting Bull, size 6, 18,34), our second seen rival city, on our trade network for a route.
  - Turns 64 to 73: Calendar was refused for Construction by Mehmed and Cyrus, who valued Construction at about twice Calendar (69 against 34).
    - The Stone's quarry gave Dublin 9 hammers.
    - Improved resources supplied nothing without roads; the user noted roading every resource is inefficient, as a worked tile yields without one and health had room, so `unimproved` now names a road only when the resource answers a need (happiness or health within 1 of a city's cap, or a unit or building that requires it), and the Workers built Civ4's Route To between Dublin and Cork instead.
    - A road into Persia would not link trade either: our network already reached Pasargadae, which is not Cyrus's capital, so the missing link was on his side.
    - `scout` gained `frontierSectors`, as nearest-first frontiers showed only 1-plot pockets; whip suggestions stop while whip anger runs at 1 happy face or less, after one suggested stacking it in Dublin.
    - Emain Macha was founded at 20,12 on turn 71; the user noted it needs culture against Pasargadae, a holy city, to hold the Gold, so its Monument comes first and `borderPressure` names strong plots under a rival's culture.
    - A Settler's leftover site mark on its new city is flagged for a city mark, and `religion` shows each civ's power and distance.
    - On turn 73 two Barbarian Archers appeared 3 plots from Cork, whose one Archer cannot be helped by a whip (2 citizens at size 2); the second Archer and a Worker were called back.
  - Turns 74 to 77: the two Barbarian Archers attacked Cork; its fortified Archer on the hill fought at 5.0 against 2.0 (hill, city and fortify bonuses), killed one and drove the other off at 10 HP, which the second Archer then finished at 100% odds.
    - Attacking them on their hill would have been 11%: the user's point, let them attack into city defense.
    - Sailing, which no met civ had, bought Construction from Mehmed, but only through his counter-offer: `propose` with the same items was refused, while `price ... accept=1` on his "try this deal" went through, so ask the counter-offer first.
    - The user's caution: an AI may not repeat an offer we refuse, so weigh it before answering; in the DLL, refusing a request (tribute, help, religion, civic, joining a war, stopping trade) leaves a memory, while a refused trade proposal does not, and completed trades feed the "fair trade" attitude.
    - Sitting Bull turned Jewish and fell from +2 to 0, which matters little at his distance.
    - The tech cases now count Temples for our state religion or one in our cities (Polytheism, +1 happiness, binds first), skip the Palace, and say "this tech reveals it" for Copper under Bronze Working.
  - Turns 78 to 80: Polytheism, for Temples (+1 happiness under our state religion), came from Cyrus for Sailing through his counter-offer.
    - Dublin could not build a Pagan Temple, as Paganism had not spread there, so it builds Stonehenge, a free Monument in every city, for Emain Macha's culture against Pasargadae; no western site was scouted yet, so the Settler waits.
    - Mehmed converted to Paganism too, so both neighbours share our faith.
    - The user moved the eastern candidate from 29,14 to 30,15 (no overlap with Cork's grown borders, more food; the AI's value had rated it 0 for being near our cities), asked that sites be re-judged as information arrives (`sitesChanged`), and set radial growth from the capital as the rule (`later` beyond 8 plots), with the west also low in food (`(poor food)`).
  - Turn 82: the Greatest Civilizations screen ranked us 2nd in culture (Cyrus 1st), and SASPilot saw none of it, as the game shows it through a throwaway instance whose ranking was lost on closing.
    - The user asked that each screen be kept in the save and on the Timeline: it is now a replay message visible only to our team, which the Timeline lists, and `topcivs` reads it back after a save and restart; the SASPilot Guide's [Greatest Civilizations](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#greatest-civilizations) section has the details.
    - The first row used the screen's words and our dark green, which ran off the Timeline and was hard to read; the user asked for player IDs too, as names can repeat.
      - A count of the unknown ones at the end then lost their ranks, as the user's screenshot showed, and one row would still overflow with larger fonts or long names, so each screen is now a title row and one plain white row per rank, giving leader, civilization, player ID and team.
    - Tested by showing the screen by hand with a Debug-opt build, saving, restarting and reading the Timeline, then reloading the turn-82 save to undo the random draw. `screen name=showTopCivs` left the play role, as it let an agent call up the ranking at will.
    - Further ideas noted for later: a SASGameRecord row with the values, leader buttons and colours on the screen, our own rank under the top 8 on large maps such as SAS48, and the categories as a table a mod-mod can extend.
    - The game's "adopt Organized Religion?" prompt was declined: +1 health while happiness binds, for 2 turns of anarchy; it offered no adopt button because advc.004o hides it when another new civic is available too.
  - The user's frame for all of it: everything is a trade-off, not a checklist to complete. Here, with Persia close and stronger, defense and diplomacy come first; on an isolated start the same tools would usually point to a pure economic game.
  - Replies carry data only: `plansites` had repeated the same advice line in every reply, which the user flagged, so the reasoning moved into the help text, as did `tradeRoutes`' note.
  - Marks on our cities take `color=contrast`, magenta for Ireland's white and green, since white on white was hard to read; the SASPilot Guide has the colour legend.

## Late-game lessons, 2026-11-22

Charlemagne in the ASOKA turn-301 Huge Pangaea save, turns 302 to 307, at war with Shaka; played by Claude Code Opus 5.5 with the user's thoughts.

- A happiness crash has several causes at once; measure one change at a time before blaming one.
  - Wang Kon cancelled four luxury imports the same turn as I cut the culture slider from 20% to 10%, and 16 of 17 cities turned unhappy and starving. I blamed the slider first; measured alone, it cost about 20 happiness summed over the cities, while the lost luxuries cost about 68.
  - The culture slider was the quick lever back: at 70% for a few turns, 3 cities stayed unhappy instead of 16, with research at 0.
- Keep a starving city's food bar above zero until health and happiness recover, or it loses a citizen (the user's advice). Unhappy citizens work nothing, so happiness comes first; a city whose plots all lie in a rival's culture shrinks until that land is taken.
- A weak, furious neighbour offering to capitulate is usually better taken than vassalized, as conquest gives its cities and resources at once (here Silver, Incense, Corn and Cow, which we lacked), unless it serves as a buffer or a tech partner (the user's thoughts).
  - Counterweights: a civ refused as a vassal may capitulate to another power, which then defends it; and a vassal votes for its master in U.N. elections (`CvPlayerAI::AI_diploVote`), which matters when its votes would close the gap.
- Before attacking from a stack, check the group's size and its path's turns: a unit moves its whole group, and the slowest unit sets the pace. Bomb a city's defenses to 0 first; Gunships win fights but cannot take the city.
- Selling a tech to the one rival as strong as us was refused even for 355 gold, with the treasury positive again.

## Space race lost unseen, 2026-11-28

Charlemagne in the ASOKA turn-323 Huge Pangaea save, at war with Suryavarman and Moctezuma; played by Claude Code Opus 5.5 in the play role with fog on, to see which commands an agent reaches for after the advisor-tab commands were added. Each gap was fixed as it came up; the code comments at each fix say what failed first.

| Turn | What failed or was missing | Now |
| --- | --- | --- |
| 323 | `units player=14` was refused in the play role, so the enemy units in sight could not be listed, and `units player=all` failed on `int("all")` | `units` may name another team or `all` under the play role, as its C++ writer shows only what the team sees; Codex's review then had rivals listed by the owner the map shows, without moves left, experience, level or group |
| 323 | `group unit=` meant as a look split a Modern Tank out of a 41-unit stack: without `with=`, the unit left its group, and the client logged `group` as a read | a bare `group` lists the group, `leave=1` leaves, `with=` joins; both acting forms are logged as orders |
| 323 | 56 orders failed as "unknown MissionTypes MISSION_SLEEP", a valid name: the agent's command file had CRLF lines, and the error hid the `\r` | the error shows the name with `repr` and lists the valid names |
| 323 | two SASPilotConsole windows: the first client's console had stayed open two hours, its output paused by a text selection (QuickEdit) | a watchdog thread closes a console whose client has ended, whatever the console's state |
| 324 | Suleiman won the Space Race one turn after peace with Suryavarman, with nothing in `turn`, `todo` or `victory` saying his ship flew: the launch message had come before the save, and the window's countdown shows only our own ship | `victory` lists each met team's launched ship and `todo` lists them as `spaceshipsLaunched`; the arrival in turns only for our own ship or without fog, as the announcement gives no delay (Codex's review) |
| 325 | going back to the turn-301 save closed and relaunched Civ4, about a minute, as the guide advised for big late games (KI#1084); the user found it wasteful | `start --save` loads in the open client, in 5 s here, and relaunches only if that client dies during the load |

- The lesson for play: a war 14 plots away took the whole turn's attention, while the game was being lost on the Victory screen. In a late game, read `victory` at the start of each turn, not only `todo`; `todo` now carries launched ships, but parts still being built show only in `victory`.
- `trade with=14` showed `TRADE_PEACE_TREATY` with no denial, and `propose` signed it at once; because Wang Kon is our ally, Moctezuma's war ended with it.
- Found on the way: `graph` without `kind=` fails, while the Info screen's graphs are `graph kind=history metric=score` (or power, industry and the others).

### Replay from turn 301

The user suggested replaying from the turn-301 save, to see the race coming and act on it. Suleiman had both engines and 4 of 5 casings; he launched at turn 306. Taking his capital would have ended it: `CvCity::kill` calls `CvTeam::resetVictoryProgress` when a capital falls, which clears the countdown and every part.

| Turn | What failed or was missing | Now |
| --- | --- | --- |
| 303 | 16 of 17 cities starving and unhappy after lost luxury imports, and nothing said which would shrink first: `foodTurnsLeft` is -1 for a starving city | `city`, `cities` and `domestic` give `starvesInTurns` |
| 303 | the city screen's production panel was missing: production per turn with modifiers, overflow, the draft and why a hurry is not possible (the user's list) | `city` gives `productionPerTurn`, `productionModifierPercent`, `overflowProduction`, `featureProduction`, `draft` and `hurry` (each kind's costs, whether a civic allows it and the anger turns) |
| 302 | 91 units waited for orders, and a loop through them failed first on CRLF names, then on units that can fortify, which are not offered sleep | `SASPilotClient.py park` gives each idle group a standing order: Workers automated, others fortified, else asleep |
| 308 | which of our cities the Stealth Bombers could strike Istanbul from: `unit` gave no range | `unit` gives `airRange`; it was 12, and our nearest city lay 13 plots away |
| 309 | a 22-unit stack routed past Edirne, held by 27 Ottoman units in sight the turn before, lost 10 units to its counterattack; `path` had said nothing of them | `path` gives `hostilesNear`, the hostile units in sight beside each step |

- What went wrong in play, for the next agent:
  - The stack was moved next to Istanbul under open borders, then war was declared. `CvTeam::declareWar` ends every deal between the two teams before the war starts, so the open borders ended first and the stack was bounced out of Ottoman land, from (38,22) to (33,25): inherited BtS, and a rule players know. Wait in neutral land beside the target instead.
  - The declaration itself takes `contact`, then the "something else" reply, then the war reply, then a held `BUTTONPOPUP_DECLAREWARMOVE` confirmation in `popups`; `leave` closed the screen before the confirmation had been answered, so the first try declared nothing.
  - A group moves at its slowest unit: the Paratroopers' and Modern Infantry's single move held the stack to one plot a turn until they were split off with `group leave=1`.
  - Building Libraries with research at 0% during a race against the clock was a poor choice (the user's remark); the cities that could not build Modern Tanks, which need a Factory, were the ones building them.
  - Aachen, at 132 to 147 production a turn, lost its overflow twice, converted to gold at half value, on one-turn buildings; a city that strong wants larger items queued.
- Stopped at turn 310 (`SASPILOT_SPACERACE_T310`) with 12 damaged units retreating to Aachen; whether Istanbul could still fall before turn 324 was not played out.

## Future era defense, 2026-12-04

Asoka in the turn-386 Huge Pangaea save, turns 387 to 389, at war with Ewuare and Bismarck; played by Claude Code Opus 5.5, to find what SASPilot still lacked.

- The game said only "The enemy has been spotted near Mauryan!", and no command said which units, or where. The new `enemiesNear` reminder did, and its first reply showed 16 enemy units 4 plots from Ahmedabad, which Ewuare attacked during the next two turns, leaving 2 of its 5 defenders.
- The city screen's draft button had no command, although `city` told whether a city could draft. `draft` now does it.
- `contact` with a vassal of Bismarck said only that it was refused. It now says that peace is made with Bismarck instead.
- A command left without a needed argument, such as `contact player=15`, crashed with `KeyError: 'with'`. It now names the missing argument, as about 40 commands do.
- After a battle, 9 of the 10 messages in each reply were single hits and modifiers. Only the result of each fight is listed now.
- The U.N. vote, the advisor's building suggestions and Saladin's offer of open borders were all answered without the window.

## Rare diplomacy, 2026-12-05

The same Asoka save, turns 387 and 388, fog on, trying what agents had not done yet: embargoes, wars and civics bought from an AI, asking for a price, cancelling a deal, the U.N. election and peace talks. Played by Claude Code Opus 5.5.

What worked:

- Ramesses II stopped trading with Saladin for 850 gold, which "What do you want for this?" (`reply comment=OFFER`) asked for. The embargo is carried out at once, so it appears in no list of deals, and it left Ramesses' list of items.
- Elizabeth would adopt Free Religion for 565 gold. `propose` had only said she refused, so its help now tells how to ask the price.
- `canceldeal` ended the Open Borders with Elizabeth, and her +2 for them left her opinion of us, from +7 to +5.
- The U.N. election, between Mehmed II and Bismarck, was answered with `answer`.
- Bismarck refused 1,500 gold for peace through `propose`, and said "Don't waste my time with impossibilities!" to "What is the price for peace?".

What was wrong, now fixed:

- Mehmed II's column offered to stop trading with us, to us. The game's own table lists only other major civs, never the two teams talking (`CvPlayer::buildTradeTable`), but SASPilot's list took every living team, so an agent could also have proposed it.
- Wars, peace and embargoes named their team by number only, `"what": 12`. They now give the leader as `whatName` in `trade`, `diplo` and `deals`.
- Ewuare, at war, listed peace and five cities with no objection, then answered only "Stop pestering me!". `trade` now gives `willTalk`, as `relations` did.
- At war, `contact` with items and `table` reported a table that never opened, and the screen left behind made the next reply fail inside the game's diplomacy code: `RuntimeError: unidentifiable C++ exception` in `CvDiplomacy.determineResponses`. A contact without them did not. Both now refuse at war and point to `propose` and `reply comment=OFFER_PEACE`.
- `contact`'s help promised "Propose" and "What would you want?" for any table, while a table holding only their side offers "What do you want for this?".
- Nothing said when the U.N. votes next or chooses its next Secretary-General, who alone proposes resolutions. `world` now gives both, as the Victory screen does: the turns to the next vote, and the votes before the next election.

Not tried: proposing a resolution, as the Secretary-General was Ramesses II's team; asking a rival to become our vassal, which every rival refused (`DENIAL_POWER_US`); and permanent alliances, which this game's options leave out.

## Great People and special units, 2026-12-05

The same save at turn 388, with one of each Great Person, a Christian Missionary, a Paratrooper and a Tactical Nuke placed in Delhi through `wbunit`, as none had been born there. Played by Claude Code Opus 5.5.

What worked:

- Each Great Person listed its own orders in `unit`: discover, golden age, join the city as its specialist, a great work, Lead and the Military Academy for the General, Scotland Yard for the Great Spy.
- A Great Prophet started a 12-turn Golden Age. A second one then needed 2 Great People, as the game asks more each time.
- The Paratrooper dropped from Delhi to (38,38), one of the plots `targets` gave.
- The Missionary walked to Madurai, which had only Taoism, and spread Christianity there. The window shows no chance of success either (K-Mod's formula, where a failure can also remove another religion).

What was missing, now fixed:

- A Great Scientist and a Great Artist were used up with no word of what they gave, while the window's button tells it before the click.
  - `unit` now gives `missionYields`: a discovery's tech and beakers, such as Terraforming for 1,116 beakers from a Great Merchant, a great work's culture, and the others, from the group's unit that would act (Codex's review).
  - The Great Artist's figure, 3,850, was checked: Delhi's culture went from 23,883 to 27,733.
- `MISSION_LEAD` without a unit was accepted and did nothing.
  - The game opens a popup to pick the unit (`BUTTONPOPUP_LEADUNIT`), but from the plot of the unit selected in the window, not the General's, and SASPilot listed it with no buttons and cannot answer it.
  - `mission` now refuses Lead without `data1=`, listing the units the General can lead. With it, the General joined an Augmented Infantry, which gained Leadership.

Not tried: the Tactical Nuke, which reached only 24 plots around Delhi, none with an enemy; a Great Engineer's hurry, as Delhi built nothing; and a Great Merchant's trade mission or a Great Spy's infiltration, which need a rival's city.

## The remaining single-player cases, 2026-12-05

The same save from turn 388 to 401, for what the previous section had not tried and the other cases a single-player game can reach. Played by Claude Code Opus 5.5.

What worked:

- A Great Merchant's trade mission to a rival city gave 1,100 gold, and a Great Spy's infiltration 3,000 espionage points.
- A Spy poisoned a rival city's water for 163 espionage points, which raised its unhealthiness from 25 to 33.
- An airlift and a paradrop both landed where asked.
- A random event's story, choices and help came through `popups`, and its answer changed our gold by exactly the 181 it said.
- A corporation spread to one of our cities for 118 gold.
- The game's end: a culture victory set through `py` at turn 401, then saved as `sas_gameover_t401`.

What was missing, now fixed:

- A refused nuke strike gave no reason. An ICBM could not strike Ewuare's Birka at (27,52), at war with us, because the city held 20% of our own culture, and K-Mod (kekm.7) spares a city whose culture is mostly a team's we are not at war with, ours included.
  - `mission` now says why, in the game's order: a unit that cannot launch one, off the map, within its own blast, beyond its range, a blast over unrevealed plots, or a blast hitting us or a team we are not at war with.
  - Codex's review found that naming those teams would tell what fog hides, such as a plot a team claimed since we last saw it, so only our own team is named.
- `canceldeal` refused every vassal deal and sent the agent to the Foreign Advisor, whose cancel applies the same rules.
  - Now the game's own test (`CvDeal::isCancelable`) decides alone, and a refusal names the rule: a master can never cancel a vassal deal, while a capitulated vassal can leave only once it may revolt. Both were tried, as the master and then as Hammurabi through `changeplayer`. As in the game, these rules come before the turns left (Codex's review).
- `wbcity add=0 city=Delhi` was taken as founding a city; it now points to `build=`, which adds a building.
- `autoplay turns=10` returned at once, so the agent waited with a 20-second loop, which looked stuck to the user, who suggested SASPilot tell when it is done.
  - The client now waits until the turns are played and gives the `turn` digest; `--no-wait` keeps the old reply.
- The game's end was hard to read and, once saved, to resume.
  - `ping` and `todo` gave only `gameState` 1 and an end popup without buttons. They now give `winner` (team, name, victory, and whether it is us), and the popup lists `PLAY_ON` and `EXIT_TO_MENU` (or `EXIT_TO_DESKTOP` once the debug menu exists), as `launchExtendedGamePopup` builds them.
  - Loading `sas_gameover_t401` never started SASPilot: PythonDbg showed `COMMANDS_LOADED` but no `STARTED`, as the EXE no longer calls `CvGame::update` once the game is over, and only a game update started it. A screen update now starts it in an ended game.
  - `answer id=4 button=PLAY_ON` then moved the game from `GAMESTATE_OVER` to `GAMESTATE_EXTENDED`, and turn 401 ended into 402. Before that, `autoplay` with turns is refused, as they cannot be played (Codex's review).
- The user, watching, opened the Esc menu's Your Details to rename the player, and Game Details, and neither click did anything.
  - `popups` listed Your Details' `BUTTONPOPUP_DETAILS` and Game Details' `BUTTONPOPUP_ADMIN` held without buttons: SASPilot held them like the game's own popups, though a person at the window asked for them.
  - They and `BUTTONPOPUP_ADMIN_PASSWORD` are now launched as usual, as the Esc menu and its confirmations already were; Your Details then opened in the window.

Still missing:

- A corporation's spread cost is not shown before the spread. Showing it needs a Python binding of `CvUnit::spreadCorporationCost`, left for the next DLL update.
- The test victory went into this computer's Hall of Fame, as "Autoplay of India, W-Cultural, AD 2041".

Not tried: the U.N. resolution proposal, already played in an earlier session (e0b46dea8b); and LAN games, left for after single player.

## Where to take it

Before a commit: CI, and a Release DLL smoke-tested, as SASPilot added Python bindings. The user wants both left until the work has settled.

State on 2026-11-13, after Claude Code Opus 5.5's fifth session, for the next agent:

If Claude resumes automatically after its usage limit resets, continue SASPilot playtest from the running game or the latest save below. The user may be away. Ask Codex for peer review or help and keep iterating through testing and fixes. Continue through intermediate review rounds without handing control back to the user.

Hand back if the work is ready for final review or a step genuinely needs the user's input.

- Done in the fourth session (Codex rounds 11 to 15): the text-key check's round-10 follow-up (KI#1085), the Sevopedia Index fix (KI#1086), BUG Unit Naming's melee options (KI#1087), the trade table through `contact give= take=`, read tokens on `diplo`/`todo`, `menu` refusing under an open screen (KI#1088), `save overwrite=true`, `build_dll.py`, the Makefile's `find.exe` (KI#38.7) and five `SAS_UI_*_ON` screen switches.
- Done in the fifth session, each tested in game, with Codex reviewing rounds 16 and 17:
  - Codex's round 15: `save overwrite=true` writes to an unused sibling name and keeps the old save aside until the new one is in place, and says where each file is if a rename fails; conversations are counted in `CvDiplomacy.py` as each begins, not when SASPilot sees a screen open; read tokens also compare `CyDiplomacy.getData()`, the join-war and embargo target, and refuse an offer longer than 64 items.
  - `fogplay_t148_trade_table.json` guards the trade table's 65-gold counter-offer; all four sequences replay clean.
  - `control_characters.py` allowed form feed, so it had passed the fourth session's four lost-backslash slips; it now rejects it (KI#38.7 update).
  - From play: `endturn` refuses while a diplomacy screen waits (a war declaration stayed open over three turns) or a SASPilot contact is still queued; `hurry` without a type lists the choices with costs; `odds` suggests the combat limit when siege units cannot attack enemies already damaged to it, counting only units the player can see and none aboard ships (Codex's round 17).
- The game: turns 148 to 156 of the fog-on playthrough.
  - Peace with Zara Yaqob kept Gondar; a Maceman, a Catapult that withdrew and Longbowmen destroyed an Aztec landing party next to Gondar (a Longbowman and two Trebuchets, for one Catapult); Feudalism was swapped with Kublai Khan for Sacred Architecture.
  - Naval combat is not possible yet: Gondar lies on an 87-tile inland sea, where the Aztec Galleys are, while the Triremes from Carthage and Hippo sail the 1,419-tile ocean. A Trireme queued first in Gondar takes 23 turns, and gold cannot rush it: BtS needs Universal Suffrage for that, Slavery for population.
  - Then Kublai Khan and his new vassal Pacal declared war, and a Mongol stack of four Longbowmen, two Trebuchets, a Catapult, a Chariot and an Archer stands next to Utica (35,25), held by two Archers and a Longbowman. Kublai refuses to talk. Saved as `sas_pilot_fogplay_t156_mongol_war`.
  - Later in the session, turns 156 to 165: Utica (size 11) fell at turn 157, its Trebuchets' collateral damage wearing the defenders down. An Apostolic Palace vote then forced its members to war on us, 218 votes to 15, and Zara Yaqob broke the peace.
  - Gondar's own Trireme came out at turn 161, but the Aztec fleet's Trireme defended at 32%, so it stayed in port. Five Catapults fired for collateral at a nine-unit Aztec stack next to Gondar: the odds rose from 4.9% to 46.9% as it weakened, and our Maceman then won at 96.4%. Gondar still fell at turn 163, with the Trireme in port.
  - Zara made peace again at turn 165; Kublai, Pacal and Moctezuma are still at war with us. Saved as `sas_pilot_fogplay_t165`: Carthage, Hippo, Hadrumetum and Kerkouane remain.
- Learned in this stretch:
  - Fog is the game-side session's switch and starts off in every new client, so the relaunch at turn 156 gave full sight for three turns until a reply showed `"fog": false`. `SASPilotClient.py start --fog` now switches it on at launch; use it for the playthrough.
  - `SASPilotClient.py --turns N --brief endturn` already ends turns until something waits, printing one line per message; this session first rebuilt it with shell loops before reading `--help`.
  - `MISSION_FORTIFY` shows as `ACTIVITY_SLEEP`: stock BtS starts it that way, the fortify bonus grows each turn the unit stays, and K-Mod then refuses a second Fortify on a sleeping unit. Not a SASPilot bug.
  - Codex's round 18: under fog, `odds` now refuses a `player=` naming another team's unit, as the game picks the defender with the attacker's own sight. Both round-17 fixes checked out. His idea for the CLI's mid-turn wait, a `diplomacyOpen` flag on `ping`, waits until a stall reproduces.
- From the user's notes, turns 165 to 176: `look` for the camera (the user, watching, could not follow the action), `techs` for the tech market and `SASPilotClient.py price` for an AI's counter-offer, with `accept=1` to take it. Codex's round 19 made `techs` and `look` follow the Foreign Advisor's fog rules.
  - Trading by the market: Water Wheel for 130 gold and Machinery for 180, about 8 and 11 turns of research; Machinery became tradeable the turn after we had its prerequisite. Chivalry, which SAS's XML forbids trading, is researched instead: research what cannot be bought, buy what can.
  - An Apostolic Palace vote to stop the war against Kublai brought peace with him and Pacal at turn 168; Moctezuma made peace at turn 176 after taking Hadrumetum, so all four are at peace. Kublai's "willing to cede Utica" refused 211 gold, and 211 gold with Spices and Ivory.
  - The civics screen showed `anarchyTurns: 0`, so switching to Slavery was free, and 2 population rushed a Longbowman into the empty Hadrumetum; it lost to a War Elephant (9.6 against 7.4).
  - Saved as `sas_pilot_fogplay_t176_peace`: Carthage, Hippo and Kerkouane, research on Chivalry.
  - Then: Broader Education for 145 gold from Kublai (Zara refused with `DENIAL_TECH_MONOPOLY`), Professional Army researched as untradeable, Open Borders with Kublai.
    - His 10-turn peace treaty ran out at turn 178, we became his worst enemy at 179, and at 180 he declared war and took Carthage in the same AI turn; a `--turns` batch does not stop for a "worst enemy" message, which only the player's judgment would. The Great Scientist born in Hippo discovered Printing Press.
    - Saved as `sas_pilot_fogplay_t180_carthage_lost`: Hippo and Kerkouane are left, at war with Kublai and Pacal.
  - Codex's round 20 on `price`: it is now bound to the leader asked and the conversation it opened (`diplo` returns `conversation`), refuses any reply on another screen, accepts only `accept` true/1 or false/0, and reports `acceptSent` and `screenClosed` rather than "accepted", as GLAD follows the reply whether or not the deal was carried out.
- Then, without playing:
  - `answer` takes the advisor's build tip (`BUTTONPOPUP_PYTHON` with `cityWarningOnClickedCallback`): the DLL's `getSASPilotPopupButtons` lists ACCEPT_RECOMMENDATION only while the city can still build the item, and REFUSE_RECOMMENDATION, and its answer path calls the Python handler, as Codex suggested over a direct call from SASPilot.
  - `desktop_windows.py dump --pid` presses Full Dump by its label and waits for the file; not yet met a real crash prompt.
  - The user asked why not move every command to C++. Timing them (see [Which other commands to move](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Performance.md#which-other-commands-to-move)) moved `trade`'s loop to C++ and had `techs` read it; [`checks/trade_items_parity.py`](/SASPilot/checks/trade_items_parity.py) compares the two for every pair of players.
- Second fog-on run, saved as `sas_pilot_fresh_t134` with an AI offer open. The run verified selling tech for gold through `price`, founding Hippo through SASPilot and spreading Islam in Carthage. `unit` now lists religion and corporation spread missions with their required type. Religion spread was exercised live. A two-sided tech swap also exercised the new Complete Deal reply.
- ChatGPT (web) reviewed the unfinished commit `f92958390` on 2026-11-14 from a light-source ZIP; its four concrete SASPilot findings were fixed the same day and tested live:
  - `tickError` was kept only while empty and never cleared, so a recovered failure showed in `ping` for good and a different later one was never logged. A tick that runs through now clears it; `tickErrorCount` and `lastTickError` keep the history, and each distinct error is logged once (five forced failures gave one row).
  - A timeout could not tell a command never started from one already running, as the game deleted the request before running it.
    - The game now claims it by renaming `req_` to `run_`, and the client's timeout says whether it was withdrawn (safe to retry) or claimed, with its outcome unknown and the request ID named (check the game first), after one last look for a reply. A request that outlives its timeout still writes its reply, which nothing reads.
  - The command file's `(size, mtime)` stamp missed a same-size edit within the same second; every tenth check now compares the content's MD5 as well.
  - `start` waited only for `hello.json` to exist, which a recycled PID's stale folder could satisfy, and Codex's review then found the new game would also run any `req_` left there.
    - `start` now writes a random session ID into the per-run INI's `[SASPilot]` section; the game echoes it in `hello.json` and, when it starts the mailbox, clears the hello, requests and replies a dead process left.
    - `start` waits for a hello carrying its own session, and every request carries it: the game refuses one from another session without running it, which covers a stale request it could not delete (Codex's round 26; tested with a planted request).
  - Kept as they are, with the reasons: the argument check reads each command's accepted keys from its help text, which caught a real `civics adopt=` mistake.
    - ChatGPT suggested declaring them once as data and generating the help from that, a refactor for when the command set settles. Moving the C++ side out of `CvGameInterface.cpp` into its own file waits for the same reason.
    - `--fog` is cooperative fair play, not a security boundary, since `py` reaches everything; a restricted player-only command set would be a separate mode if ever wanted.
- Open:
  - Seen, not changed: the reply accepting a peace deal still shows `atWar: true`, and the next `diplo` shows `false`, as the deal lands a frame later.
  - A `py` snippet of several lines returns only what it assigns to `result`; a last bare expression gives nothing.
- Suggested order for the next session:
  1. Codex's rounds 25 and 26 are addressed (session ID on every request, claimed-outcome wording, a bounded read of a locked reply, the XML switch read before the INI).
     - Earlier: Codex's round 21 is addressed: `price` acts only on the trade table its own request opened, not the same leader's unsolicited greeting, and a stop while leaving is reported as `cleanupStopped` with `acceptSent` kept, rather than raised. `conversation` is volatile in replays, as it counts from the client's start.
     - Codex verified the greeting and cleanup cases with mocks. The four replay sequences passed after the conversation number was excluded from comparison.
  2. The fog-on game is nearly lost (two cities at turn 180). Either play it out from `sas_pilot_fogplay_t180_carthage_lost` for what it still shows, or start a new fog-on game with `start --fog` to reach the later eras and naval combat; `look follow=1` if someone watches.
  3. Try `desktop_windows.py dump --pid` on a real crash prompt. The advisor's city tip already supports `answer` and was tested with a stale Colosseum recommendation and a valid Theatre recommendation.
  4. When the user says the scope is settled: perhaps split the candidate (player-facing fixes, CI and tools, SASPilot), then toggle diagnostics off, run `ci_report.py` and markdownlint once, and build the Release DLL.
  - The Makefile now calls `find.exe` by its System32 path (KI#38.7): a terminal build passed; one build from Visual C++ 2010 Express would confirm the IDE path.
  - KI#1088's cause is not shown; its full dump is in `Downloads/AdvCiv-SAS_LLM/crash_dumps/20261113_small_t148_reload_with_diplomacy_open`.
- Before a change, run the four sequences of [Replaying commands](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#replaying-commands); after it, run them again and read the differences.

### Modern baseline, 2026-11-14

A Large Pangaea autoplayed to turn 265, then played through SASPilot with fog on from turn 269 to 281, at war with Isabella beside Kublai. Saves: `sas_pilot_large_t265_modern`, `sas_pilot_large_t269_war`, `sas_pilot_large_t274_spy`.

- `autoplay turns=0` stops a running autoplay, as a person would interrupt it: a 300-turn run stopped at turn 265.
- A human's multi-turn `MISSION_MOVE_TO` moves when the turn ends (`CvGame` runs `autoMission` once the player sets auto moves), not when it starts, and K-Mod clears it when danger is next to the unit: the spy sent to Madrid woke at (33,27) with enemies in sight and needed a new `move`.
- Ordering units one by one, Fortify, then Sleep, then Skip: a unit whose group-mate had already fortified the group refused its own Fortify, and its Skip then overrode the group's Fortify. `settle` orders each group once.
- Upgraded units come out awake, as in the window: 20 Musketmen upgraded to Riflemen were idle the next turn.
- After Flight, the 9 remaining Musketmen refused the Rifleman upgrade and offered only Paratrooper, while `military` still listed Rifleman, and Carthage could no longer train Riflemen (`canTrain` false). The cause was not found; worth checking whether a SAS unit rule or the upgrade list explains it.
  - Found on turn 284 (2026-11-14): inherited BtS behavior, not SAS's.
    - `CvCity::allUpgradesAvailable` (advc.001u) hides a unit once anything further along its upgrade chain can be built, even across a step that cannot: Rifleman upgrades to Infantry, which needs Fascism (not known), but Infantry upgrades to Paratrooper, which needs only Advanced Flight.
    - So Riflemen left the build list and Musketmen upgrade straight to Paratrooper (22 strength, 155 hammers, against the Rifleman's 15 and 120). `military` lists Paratrooper by then; its Rifleman listing came from before that tech.
- The SAS Airship is a land unit (`airRange` 0) and offers no air missions; air missions start from an interface mode, which `canStartMission` with no target never lists, hence `targetModes` and `targets`. A Fighter (Carthage) and a Bomber (Utica) are queued to test them.
- The Military Advisor's Summary missed chained upgrades; fixed as KI#1092, the screen then showed 28 upgradeable for 3206 gold, as SASPilot counted.
- SASPilot has no view of the road network: the user noticed a marsh at (11,42) with no route between a railroad at (10,42) and roads at (12,41) and (12,43).
  - All 15 cities were already connected to the capital through (10,41), so the gain was a straight rail link for moving units, not trade.
  - Following the user's suggestion, `routes` now draws the network as text, one character per plot: row 42 read `C=#..=.=#C`, Hittite, a road, the railroad at (10,42), then the unrouted (11,42) and (12,42) while the Workers built.
- About 30 Workers were asleep in cities, unautomated, after the autoplay handed the game back; 24 were automated with `COMMAND_AUTOMATE data1=AUTOMATE_BUILD`. `todo` does not list sleeping units, so idle Workers stay unnoticed; a check for sleeping Workers would help.
- Tried on turns 283 to 285 (2026-11-14), save `sas_pilot_large_t283_watch`:
  - `spy` at Oporto first gave no missions although 910 points were held against Roosevelt: the spy had moved that turn, and `CvUnit::canEspionage` refuses a spy that has; the reply now names it (`blocked`). The next turn listed seven missions; Investigate City (61 points) ran through `mission`, opened Oporto's city screen, and the spy was caught afterwards, as the game's message said.
  - A Jet Fighter (the queued Fighter, upgraded in the queue) flew a recon through `targets` and `mission`; `targets` without `mode=` raised a bare KeyError and now lists the modes. Air strike listed no plots, as no enemy was in range. The Bomber was not built.
  - The user saw a city screen and a diplomacy screen left open, and the camera on a far fog-covered city: `todo` now reports `cityScreen`, and `look follow=1` also looks at our unit or city before each order on it.
  - Isabella offered peace on turn 285; refused, as Kublai, the closest neighbour and ally, is furious with her and she is weak and 5 tiles away. The Apostolic Palace vote to give Roosevelt's Faro to Joao II, Zara's vassal, got our No.

- Turns 286 to 292 (2026-11-14), saves `sas_pilot_large_t286_workers`, `sas_pilot_large_t289_kublai_war`, `sas_pilot_large_t291_peace_attempt`:
  - `workers` showed every worked land plot improved and every railroad bonus (+1 production on mines, lumbermills and quarries) taken after 287 turns of automated Workers, so the idle Workers were automated again. Manual Worker planning is to be learned from turn 0, where the choices matter, together with settling cities (the user's plan).
  - A strike force sailed to Baria for Toledo (Isabella's island city), but the stack's siege units found no path past Isabella's units, and on turn 289 Kublai Khan, the closest and strongest neighbour, declared war.
    - His modern stack (Gunships, Self-Propelled Artillery, Mechanized Infantry, a Tank, Stealth Bombers, a Destroyer) took Teotihuacan, Tarsus and Leptis in two turns against Riflemen and Field Guns; upgrades (Riflemen to Paratroopers, cavalry to Dragoons) and Bazookas by rail followed, and a fortified Bazooka killed a Gunship.
  - Romanticism came as a gift from Pacal, who had asked 360 gold ten minutes before; Theory of Evolution, untradeable, was researched.
  - Asking Kublai for peace exposed KI#1093 (SASPilot's contact timer, fixed) and KI#1094 (open: the AI offers peace, the screen says accepted, and the victory-denial guard keeps the war). Still at war with Kublai and Isabella at turn 292.
  - KI#1094 was then fixed (the user agreed the screen should match the decision) and tested on `sas_pilot_large_t292_peace_test`: Kublai refuses peace on the screen, and peace with Isabella ended that war. Still at war with Kublai; saved as `sas_pilot_large_t292_isabella_peace`.
  - Handoff for the next session (2026-11-14, Claude Code Opus 5.5 near its 5-hour limit):
    - Read Codex's round-30 reply (KI#1094 code, named replies, `--pretty`) if not yet addressed; it was requested at the end of this session.
    - First, the user's operator idea (2026-11-14): an `operator` field on every log row from `--operator "Claude Code Opus 5.5"` or `SAS_PILOT_OPERATOR`, and a greppable row when a new operator first writes to a log ("Operator 1 joined: ..."), kept in the locked `.seq` file, so Codex and other agents sharing a client are told apart; a "left" row needs an explicit command.
      - Done the same day by the next session: the `operator` field, the numbered `joined` rows and `SASPilotClient.py operator left`, tested with two operators on one client; see [SASPilotConsole](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#saspilotconsole).
    - Start a new game from turn 0 with `SASPilotClient.py start --fog --watch` to learn Workers (`workers`) and settling by hand, as the user asked.
    - Final pass only when the user approves: `toggle_dev_diagnostics.py off`, `ci_report.py`, markdownlint, a Release DLL (the native changes since the last commit add DLL getters and the KI#1094 fix), then a follow-up commit.

### Turn-0 game, 2026-11-14

A new game played from turn 0 to learn Workers and settling by hand: England, Pangaea, Standard size, fog on, with the user watching through `SASPilotConsole.py` and advising. Saves: `sas_pilot_turn0_t52_york`, `sas_pilot_turn0_t68_third_settler`; at the end of the session the game was at turn 68 in client 17864, on the `play` role.

- What the play taught, in the user's words where they gave them:
  - Scout early instead of guarding the capital: animals cannot enter owned plots (`CvUnit.cpp:2687`), and scouting finds huts, contacts and city sites and fog-busts barbarian spawns. Automated exploring lost a Warrior that fought on at 15 HP, so scout by hand with `scout` and heal first; avoid animals unless the odds are great.
  - Check resources first: `resources` showed that SAS's Agriculture gives the Plantation for Banana, Dye, Wine, Spices and Sugar, so it went ahead of Masonry.
  - In SAS, chopping forest needs Masonry, and a road on Marsh drains it, which counts as removing a feature and is not allowed on unclaimed land (advc.119); `builds refused=1` gives such reasons.
  - A cheap tech no neighbour has is trade bait: Seafaring (2 turns) bought Construction and Metal Casting.
  - Settle toward the contested neighbour first (York, then the third city at 29,22 toward Sumer), with an escort: the Warrior from scouting, then the Archer.
- Handoff for the next session (Claude Code Opus 5.5 at its 5-hour limit):
  - First, the user's idea to separate facts from advice (2026-11-14): commands that state what the game shows (`turn`, `plot`, `units`, `map`, `resources`, `path`, `odds`) apart from those that weigh facts into a judgment (`scout`'s ranking, `reminders`, `sites`, the AI's pick in `workers`, and a planned `advise threats`, such as an animal faster and stronger than our unit).
    - A judgment shows its inputs and may be wrong; an advice role beside `play` would let a session play on facts alone, and the log would show which advice an agent used. Tag each command fact or advice in the role table, and split `scout` into its facts and its ranking.
  - Console details done at the end of the session: the watcher header prints the settings check and says `filter:` instead of `shows:`, the day line reads `=== date <day> (UTC) ===` like the other banners, and operator banners carry how many operators the log has and how many are present. The verbatim sample in the Logging Inventory predates these and shows the older header and day line.
  - Codex's round 32, P2 items still open:
    - The play role checks `control` by its raw string, so the numeric value of `CONTROL_WORLD_BUILDER` passes, and `screen` can call `showWorldBuilderScreen` or `WorldBuilderRevealAllCB`: resolve the control before checking, and allowlist `screen` calls under play.
    - `players` without `player=` returns every civilization's summary, unmet ones included, under play: give play a met-player summary or classify the full query as omniscient.
    - `role set=all` can lift a `start --role play` from the same mailbox: if the launch setting should hold, lock the transition.
    - P3: `builds refused` reasons are in a slightly different order from `CvPlayer::canBuild` (tech before the plot), and the gold reason ignores a resumed build's zero cost: label them as likely reasons or expose the native checks.
  - Round 32's P1 (`player=-2` read out of bounds in `_checkRole`) and the empty-error crash in `review` are fixed.
  - Play on: the Settler and Archer are on their way to 29,22; York's Pig at 27,29 waits for York's borders; the Seafaring offer to Gilgamesh and Louis drew no counter-offer.
  - The final pass waits for the user's go-ahead, as before.
- Continued the same day by the next session (Claude Code Opus 5.5, session 8aab2bf1), after reading this handoff:
  - Done: the facts-versus-advice split (see [Roles](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#roles)), Codex's round 32 to 35 findings, `closescreens` and the open-screen reminder, the console opening with `start` and reopening itself, `op` columns and padded numbers, `demographics`, the scoreboard's power ratios and the hover's attitude modifiers in `relations`, `connected` in `resources`, the `losses` reminder, the delete guard and the difficulty in `ping`.
  - Played turns 68 to 100 on the locked `play` role: Nottingham (29,22) and Hastings (19,25) founded, Mathematics bought from Gilgamesh for Calendar (asked for his price, he proposed the very swap he had refused when offered), Copper connected and the first Axeman out. Saves: `sas_pilot_turn0_t96_copper`.
  - What the play taught, mostly from the user's advice as it went:
    - Military power keeps rivals off, and it is SASPilot's first measure: at turn 90 every rival was 1.2 to 2.2 times our power (the scoreboard's ratios), so we were the weak target the AI plans against.
      - Four cities with few troops was expanding too thin, "like Civ3"; Hastings, by a strong neighbour with little in its radius, was a city for someone else to capture, and settling by a neighbour costs attitude (the hover's modifiers show it).
    - A resource counts only with a route from its plot to a city: the Banana, the Copper and two Pigs were improved for many turns but unconnected.
    - About two Workers per city; a city stuck at its happiness cap (London) turns its food into Workers and Settlers rather than idling; chop forest and jungle near cities for hammers, jungle first where a city is unhealthy; move Workers away from raiders rather than into a city; road the shared plot first (the one south of London touched London, the Copper and the Pig).
    - Barbarian Archers killed two chopping Workers and a Scout outside our borders; fortified Archers in cities beat three attacks.
    - Check the city's worked plots: London's governor was off and it worked a lake over the Banana; emphasis buttons steer only the governor.
  - Next (as written at turn 100): build the Axeman and Catapult stack in London and pick a target or a deterrent posture by the power ratios; the Wine Plantation at 19,24; Monarchy after Iron Working for London's happiness.
  - Turns 100 to 120, what was done and why, with the user advising throughout:
    - Power: the rivals' ratios fell from 1.2-2.2 to 0.7-1.2 times ours as Axemen came out of London and York, the two production cities. `endturn` now prints them as a `power:` line every turn, as the user advised watching power each turn.
    - Troops went from London, the interior, to the border cities: York faces Gilgamesh, Hastings faces Hannibal and Louis. Border cities are the ones attacked, and troops there react at once.
    - Religion: we adopted Hinduism when it reached York, as Gilgamesh and Zara Yaqob are Hindu: +1 and +2 attitude ("brothers and sisters of the faith"), shown by `relations`' modifiers.
    - Trade: two spare copies sold for gold per turn, Wine to Louis for 4 and a Pig to Gilgamesh for 8, found with `bonustrade` and priced by stepping `price` down from the importer's maximum; income went from +1 to +12 a turn.
      - Copies we hold only once (Copper, Banana, Rice) stayed, though leaders asked for them. Sitting Bull's demand to stop trading with Louis was refused: he is far away and off our network.
    - Workers: high-value plots first, such as a +2-hammer Mine on a plot already worked; jungle and forest removal queued alone, so the next build can be chosen once the hammers are in; the hill jungle at 26,27 by York before a road at 29,27 that the river made unneeded.
    - A mistake the user caught: York built a Hindu Temple, about 2.5 Axemen of hammers, though no city was unhappy, and Nottingham was about to build another. Buildings that solve no current problem wait while a war is being prepared.
    - The target: Louis is the weakest (0.68), Annoyed, and his city Orleans (17,22) is 3 plots from Hastings. It sits on a hill with 3 Longbowmen and 2 Catapults, so Axemen alone would lose; at turn 120 five Axemen and two Catapults left York for Hastings (5 turns) and London builds two more Catapults, to bombard the defense and wound the stack before the Axemen attack.
  - Turns 121 to 122: the `unfinished` reminder caught London's Hindu Temple at 79 of 80 hammers, finished first; Monarchy came, and Hereditary Rule cost 2 turns of anarchy, not the 1 expected, taken before the war rather than during it. Save: `sas_pilot_turn0_t122_orleans_prep`.
    - The user corrected a Worker choice: the Mine at 28,20 is on plains hills, 0 food and 4 hammers, so the citizen working it costs the city 2 food a turn, while a grass hill (31,21) keeps a food. `workers` ranks options by the improvement's change alone, not the plot's total food, so it rated that Mine too well; a possible extension would weigh the plot's food after the build.
  - The user's review at the end: the Temple's hammers were about 2.5 more Axemen, which could already have taken Orleans and its resources.
    - Louis's land was never scouted, so his other cities and resources are unknown; scouting a target belongs before the war, and since he cancelled Open Borders, a unit can now enter his land only at war. A first move when the war starts: see which of his cities hold which resources (`map`, `resources`) and pick targets by them.
  - Open question at turn 122: the Iron at 24,28 has its Mine and a road beside London, and the game announced Iron at turn 112, but `resources` shows it unconnected and `bonustrade` no longer lists it.
    - The 2-turn anarchy began the same turn, but the Iron was still unconnected after it ended (turn 124), so that was not the cause. The Iron touches London only diagonally, with no road on either corner plot; a road at 24,27 was ordered at turn 124 to test whether a straight link restores it.
    - Codex's round 36 findings (the last `price` probe, aircraft in `trainable`, `bonustrade` importers) were fixed at the end of the session.
  - At turn 125 (save `sas_pilot_turn0_t125_stack_at_hastings`) five Axemen and two Catapults wait at Hastings, with a third Catapult, a fourth from London and two new Axemen on their way; Louis cancelled the Wine deal that turn, after Open Borders at 117.
  - Next: the Orleans stack (five Axemen, three Catapults, Nottingham's Axeman) reaches Hastings around turn 125; check the odds with `odds` once at war, bombard, then attack; two more Catapults come from London. Currency is being researched.
  - SASPilot changes from these turns: `trainable`, `bonustrade`, the `unfinished` reminder (hammers a city keeps in a build it switched away from), the `power:` digest line, `mission` accepting orders for a unit with no moves left (the window does), `price` leaving by Never mind before Exit, and `leave` closing AI_DIPLOCOMMENT_STOP_DENIED.
  - Follow-ups: the `play` role refuses `player=` naming another team even for reads under fog, such as `cities player=2`, which shows only what the map shows, so rival cities had to be found through `map`; a fog-safe allowlist of reads would serve play.
    - The user also suggested power per city, the Battles tab's hammer totals, and rivals' wonders (a builder is likely weaker) as further signs of strength.
- Continued by session 748de630 (Claude Code Opus 5.5) after a context compaction, turns 125 to 139 (saves `sas_pilot_turn0_t129_war_on_louis`, `sas_pilot_turn0_t132_orleans_taken`, `sas_pilot_turn0_t139_orleans_held`):
  - The Iron question answered: the Pig sale signed at turn 118 also gave Gilgamesh our only Iron, so the capital's network subtracted it (`CvPlot::updatePlotGroupBonus`).
    - The turn-118 log shows the reply after "What would make this deal work?" with only the Pig on our side, yet the signed deal held both; three tries to reproduce it found no AI willing to counter-offer, so how the Iron joined is unknown.
    - `deals`, `canceldeal` and the `exports` reminder now show and undo such a loss; the deal was cancelled at turn 128 and the Iron reconnected.
  - Orleans taken at turn 132, as the user advised: Louis's Catapults came out and were killed on open ground (84% and 96%); four Catapults bombarded the defense from 50% to 2% over three turns; then all five Catapults attacked first as expendables, each dying but damaging five defenders with collateral, and five Axemen then won at 65% to 99%. 140 gold of plunder; Orleans kept (Granary, Forge, Colosseum).
  - What the play taught, in the user's words where given:
    - Expendables first: "send your expendables to die in war first (cannon fodder)", such as an old unit not worth upgrading, then the stronger ones finish.
    - Trading: ask "What would make this deal work?" first, never propose straight away, as a fair deal is accepted anyway ("yes this deal looks fine to us"); put one side only, what we want or what we give, as with both sides filled there may be no middle the AI can reach. Name replies with `comment=`: their numbers change with the table.
    - Maps: trade for world maps at this stage. The AI values a map by the plots it would newly see (`CvTeamAI::AI_mapTradeVal`: 5 per land plot, 1 per water plot, divided by 10), so after little exploring our map was worth less than Zara's or Gilgamesh's and neither swap had a middle; exploring early raises our map's value as well as finding sites.
    - Attitude: `attitudeModifiers` break the Glance numbers down, and some are actionable (shared religion +3/+4, Open Borders +2, favourite civic, voting for a leader +1).
      - Befriend strong neighbours and keep one weak target. Each declaration adds a "declared war on us" memory (-3, decaying about 1 in 150 a turn) and a "declared war on our friends" memory with each disapproving observer (`CvTeamAI.cpp`, advc.130j/130y), so one long war costs less than several.
    - Taking sides: when Gilgamesh, the strong neighbour, demanded we stop trading with Mansa Musa, agreeing gave +1 with Gilgamesh and cost -2 with Mansa ("You stopped trading with us", "You have traded with our worst enemies"). Fighting a shared enemy earns "our mutual military struggle" (`AI_getShareWarAttitude`), and a neighbour losing a long war can resent those who stay out.
    - War economy: raise the gold slider when unit upkeep runs the treasury down (-10 a turn at turn 128); keep producing during the war, as units die and other rivals "watch like sharks".
    - Movement: with slow units, one turn in enemy land before the attack is fine; with 2-move units, a blitz from outside the border. Do not attack across a river without better odds; approach from a peak or the river's own side. No lone scouts in enemy land: Axeman 180236 died to a Camel Archer at 82% for the attacker; move the whole stack, leaving one defender.
    - Captured cities: Orleans showed a 9.2% revolt chance to Pericles's culture once the stack left; a garrison lowers it.
    - Workers: check that a city can grow before improving more; Nottingham had three improved Mines unworked while York, under-improved, still had jungle and marsh to clear for hammers and health.
  - Mistakes: the Work Boat for Hastings's Fish was queued after the Fish already had its boats (it explores the coast now); a `reply n=1` gave a Pig away as a gift (Gilgamesh, turn 128, cancellable from turn 138).
  - At turn 139: at war with Louis (0.55 of our power); Orleans held by four Axemen and a Catapult, three Axemen and a Catapult on the hill at 17,21; Louis's known land lies north of Orleans (16-18,19-20 and 20,15), his cities unseen. Gilgamesh is at war with Mansa Musa. Research at 20%, -7 gold a turn with about 200 in the treasury.
  - Tech, the user's advice at turns 139-140 (the agent had researched techs every neighbour held, with nothing to trade):
    - Research what nobody has (`techs` `nobodyHas`; Navigation at turn 139) and trade it on to several leaders; buy or ask for the rest. Zara sold Philosophy (425 beakers) for 70 gold, Literature for 35 and Drama for 45, and gave Paper for nothing when asked as a favour (ASK) while Friendly, then refused the next request ("you press us too hard").
    - Gold is worth more than a tech the other side already holds, which costs it nothing to share: pay with a monopoly tech, a spare resource or a favour first. The Foreign Advisor's Techs tab shows each leader's tradeable gold (Zara 590), a buyer for a monopoly tech.
    - Broker: give each leader what it lacks to get something to give the next. A traded tech arrives the next turn (Philosophy, Literature and Drama bought at turn 139 were "discovered" at 140), and only then can it be traded on; the `trades` reminder lists such sales (Drama to Mansa Musa at turn 140, who would no longer talk to us after we cancelled our Open Borders for Gilgamesh).
  - Middle-game plan at turn 140: the army alone will not carry it, as every rival but Louis is our size or larger; catch up in tech by research and trade, build the economy (Currency, Code of Laws, Cottages, Libraries, a Hindu shrine from London's coming Great Prophet), keep the strong Hindu neighbours Gilgamesh and Zara friendly, keep power near theirs, and take peace from Louis when it buys his techs or gold.
  - Turns 140 to 153 (save `sas_pilot_turn0_t152_coventry`):
    - Trades: Drama (bought for 45) went to Mansa Musa for Meditation, and Paper (free) for 35 gold, once a traded tech could be traded on a turn later. Zara got Navigation at turn 145, so `nobodyHas` emptied; research then went to Mounted Combat, which SAS's XML forbids trading (`xmlTradeable` false), so research is the only way to it, and it opens Camel Archers.
    - Maps: every leader answered "no deal" to a map for our map, for gold (30 and 60) or for nothing asked; Mansa refuses it by attitude. Why the AI will not sell a map even for gold is not yet traced (`CvPlayerAI::AI_considerOffer`, `AI_mapTradeVal`).
    - Louis at war: the screen opens only by a plain contact, and only once a turn; a contact with a deal on the table, or after exiting his greeting, opens nothing (`CvPlayer::canContact` checks both sides' willingness; `relations` `willTalk` checks his side only).
      - "Suggest peace" gave peace for peace; `propose` of peace with his map, Monotheism or 100 gold was refused. The user: no peace too soon, take it when it buys something, and pressure him with a big stack and more cities for a better deal.
    - The Camel at 19,30 (the user's idea for a medieval mount: with our Iron it gives Camel Archers, Camel Knights at Chivalry and Camel Cuirassiers at Firearms; there is no Horse nearby, and Elephants stop at Mounted Combat) is on an island; a Galley carried a Settler and an Axeman, and Coventry was founded at 18,29 at turn 152.
    - Mistake: Coventry was founded in a hurry because of barbarians on the island, though only a weak Archer and a Longbowman were there, 4 plots from Hastings so their radii overlap, before the island was explored.
      - The user: do not settle so close to another city's radius, and explore first; it also left the Clam at 22,31 outside the city's radius, which a city at 20,30 would have had with the Camel. Before founding, list the resources within each candidate's radius (`resources`, `sites`).
    - Gilgamesh demanded we stop trading with Mansa (agreed, +1 with him); Mansa later demanded we stop trading with Gilgamesh (refused, the user: Gilgamesh is the friend and neighbour).
      - Gilgamesh and Mansa made peace at turn 150, which frees Gilgamesh's army; the user: a pilot should notice when rivals' wars end, as they then look elsewhere. Kumbi Saleh (Mansa) is at 34,20 and Lagash (Gilgamesh) at 30,18, both near Nottingham.
    - The user's reading: the start was weak (27 techs against 29 to 37, economy 7th of 8 in the Demographics), so catching up is harder; enough military for now, Libraries and Markets next. Pericles leads the Victory screen (score 1033, 16% of the population, Sparta 1611 culture).
    - SASPilot changes: `scores` (the SAS Info screen's Score tab: score and its change, techs known, land share, power and power per city, religion, research), `city` with trade routes, defense and Great People, `techs` with `nobodyHas` and `maxGoldTrade`.
      - Possible next: a `victory` command for the Victory screen, a reminder when a rival's war ends, and `willTalk` checking both sides as `canContact` does.
  - Turn 157 (save `sas_pilot_turn0_t157`): peace with Louis, peace for peace, as the user judged his cities too far to attack and the war's cost better spent on the economy; Orleans stays ours.
    - Mounted Combat came; research went to Civil Service (untradeable in SAS). London's Great Prophet joined it as a Great Priest. Research at 40% (-4 gold a turn, 246 in the treasury); unit upkeep is the largest cost (30 a turn).
    - The Work Boat sails for the Clam at 22,31, in our borders though outside every radius, whose Fishing Boats connect it for health (the user). The user: stronger tech gives stronger units, the middle-game plan.
  - Turns 158-159, from the user's advice:
    - Production and citizens follow the need, not a fixed order: Hastings put a Work Boat for the Clam ahead of its Library, and took Orleans's grass-hill Mine at 19,23 (1/3/0) for it with `work`, freeing its weakest plot (1/1/0); the Work Boat came to 5 turns.
      - The first `work` on 19,23 did not take: the freed citizen sat a turn as a plain specialist until a check of the worked plots showed it, so read the plots back after each `work`.
      - Then the user asked where the Work Boat came from: the explorer sent to the Clam at turn 155 was one plot from it, so the second was dropped from Hastings's queue and the governor switched back on.
    - Food-built units (Worker, Work Boat, Settler) stop a city's growth: build them in strong cities, which produce them fast, and let a new city like Coventry grow (it builds a Monument); a Worker was shipped to Coventry by Galley instead of built there.
    - Pericles offered 200 gold for Orleans (turn 158); declined, as it has 5 citizens, a Forge, a Colosseum, two Dyes and a Copper, its revolt chance is 0 with its garrison, and selling would feed the runaway leader.
  - Turns 161-163: the user asked whether we were on the best civics, as starting civics are weak; we had kept Tribalism, Barbarism and Prehistoric Religion since the start.
    - Slavery and Organized Religion were adopted at turn 163; the agent read `civics`'s `anarchyTurns: 0` as the switch's cost, but it is the anarchy under way, and the revolution cost 3 turns of anarchy. Follow-up: `civics` should give a proposed switch's anarchy length (`CyPlayer.getCivicAnarchyLength`) before it is made.
    - Five barbarian Catapults landed by three Galleys beside Coventry (turn 163); its two Axemen stayed fortified rather than attack at 50% (the user agreed), the Worker at the Camel stepped inside and the Galley sheltered in the city.
    - Civics, read from the civics screen and `CIV4CivicInfos.xml` at the user's request (turn 164): each changed civic adds its `iAnarchyLength` (1 each here), so three changes cost 3 turns; bundle changes into one revolution.
      - Vassalage (medium upkeep) gives 5 free units plus 10% of the population and cuts the number-of-cities maintenance by 25% and colony maintenance by 100% (Coventry is on an island), against unit costs of about 30 gold a turn: the next revolution should take it, which the agent had rejected on upkeep alone.
      - Caste System (high upkeep) opens unlimited Artists, Scientists and Merchants, for cities at their happy cap; Slavery (low upkeep) suits growing cities and early production, as the user said. Organized Religion is high upkeep with +1 health in all cities.
      - Hereditary Rule (+1 happy per 2 military units in a city, +25% happiness from resources, -25% war weariness) suits our garrisons and Gilgamesh's favourite civics.
    - At the user's request the game was reloaded from `sas_pilot_turn0_t161` (`menu path=`) and Slavery, Organized Religion and Vassalage were adopted in one revolution at turn 161, costing 4 turns of anarchy against 3 for the first two alone, so the anarchy length is not a plain sum of `iAnarchyLength`; save `sas_pilot_turn0_t161_vassalage`.
      - Turns 161 to 164 of the first branch (York's Courthouse, the Clam's Fishing Boats, the barbarian landing at Coventry) must be replayed from here; the reminders list most of them.
    - The user's review of the game so far (2026-11-14): the position looked desperate and is recovering, but the score stays low from early mistakes: no early tech planning, over-expansion, poorly chosen worked tiles, and too little exploration. Scout from the very first turns instead of guarding the capital (automated explore, or better by hand for the most value), and trade for world maps.
    - The user's next focus for SASPilot: the city screen and plot allocation, the Domestic Advisor's overview tabs, and the other SAS advisors and Info screen tabs (such as Battles and Timeline), which carry more than base AdvCiv's, so SASPilot reads what they show.
    - Next, the user's question (turn 161): was each civic worth it in gold?
      - Anarchy charges no expenses, so `finance` reads 0 until it ends.
      - Compare the first `finance` after anarchy with the baseline before the switch (turn 157: unit cost 30, city maintenance 18, civic upkeep 19, total 67, -4 a turn at 40% research), and if worthwhile reload `sas_pilot_turn0_t161` to try each civic alone against all three.
    - The user noted the Lumbermill (keeps the forest and adds hammers) as an alternative to chopping every forest.
  - SASPilot follow-up the user asked for: attackability, a fact command giving per rival the path turns from our army or nearest city to each of its seen cities, with terrain, rivers and the defenders seen, so a war target's reach is known before declaring (Louis's cities turned out unseen and too far only after the war began).
  - End of this game (2026-11-14): the user judged it had taught what it could, beyond the basics, so it stopped at turn 161, saved as `sas_pilot_turn0_t161_final`, and its client was closed.
    - The next test is a fresh fog-on opening, Codex's `sas_pilot_scout_trial_t000` (Byzantium, Pangaea, Noble), played with `tech` before research choices and `SASPilotScout.py` before scouting moves, to compare turns 50 and 100 with this game.
  - Next (superseded at turn 157 by the peace): march the stack north when Louis's cities are found; heal first; keep York, London and Nottingham producing Axemen and Catapults; no peace with Louis while he is this weak, though his techs (Currency, Drama, Literature, Philosophy) could buy peace later.

Possible extensions, in the order they seemed useful on 2026-11-13:

- A full game played through SASPilot with fog on, which would show what is still missing for play as a person would. The first 115 turns were played on 2026-11-13 (see [A fog-on playthrough](#a-fog-on-playthrough)); a war was declared and ended through the diplomacy screen and a Galley carried an Archer; a city siege, naval combat and the later eras are still to come.

- Popups: try `answer` on a real event and a war declaration.
- Filling the diplomacy screen's trade table, so "Care to negotiate?" and "What would you want?" work as in the window; war, peace and answering the AI go through the screen already.
- Choosing which unit of a stack attacks; loading, sailing and landing were tried with a Galley (see the table), and grouping is covered by `group`.
- A turn digest: one command giving what changed since the last call, beyond `messages`.
- Advisor data as commands, where a screen computes something the XML and the other commands do not give.
- WorldBuilder changes as commands, such as placing a unit or changing a plot, for setting up test cases: done on 2026-12-04, see [WorldBuilder edits](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#worldbuilder-edits).
- Serving the main menu needs a hook that runs there, which Python does not have; a DLL-side poll would be the place to look.
- Game journals apart from this technical guide, the user's idea on 2026-11-14: one journal per game (setup, turn ranges with decisions and reasons, the user's advice, mistakes, saves, power over time) and one lessons file distilled from them, which an agent reads before playing; this guide would keep commands, limits and fixes.
  - Deferred until SASPilot is nearly final, as prose costs tokens and the harness still changes; the play notes stay in the handoff sections until then.
- Agents playing each other, an idea the user raised on 2026-11-14: one agent per seat, such as Claude Code on one civ and Codex instances on others, each driving its own client through its per-process mailbox, with fog on per client.
  - `multiple` already runs several clients on one computer with logs named by process (KI#1081), and SASGameRecord would record the game, which makes it an AI benchmark too.
  - The first problem is network sync: in a network game every order must travel as a network message, as the window's clicks do, while commands such as `mission` (`pushMission`), `dequeue` (`popOrder`) and the espionage weight change the game directly from Python, which would put the clients out of sync. They would need to go through `CyMessageControl` and its siblings.
  - Hotseat, with the agents taking turns on one process, avoids sync and needs only a pilot that follows whose turn it is; network games add turn timers that a slow agent would run into.
  - The agents could set the game up themselves too: `start_game.py` and `SASPilotClient.py start` already start single-player games through a per-run INI, and the LAN host and join screens are in the UI map from the two-client walkthrough, so `desktop_windows.py` could click through them on each client before each pilot takes over. SASPilot cannot serve those screens, as Python has no hook at the main menu.
    - Update (2026-12-02): SASPilot answers at the main menu since 2026-12-01, and two clients now host, join, set their slots, get Ready and launch a LAN game through it; see [A LAN game](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#a-lan-game). Orders in the game still change it directly, so the network sync above remains the open problem.
  - Roleplay between the seats, a further idea of the user's (2026-11-14): agents commenting on or needling each other, through the game's chat if SASPilot can send it (not checked), or through the `note=` reasons of each client's command log; and real diplomacy, as in a network game players trade with each other through the same diplomacy screen SASPilot drives against the AI.
