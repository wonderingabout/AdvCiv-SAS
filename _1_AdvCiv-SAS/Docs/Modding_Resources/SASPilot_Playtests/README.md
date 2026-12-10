# AdvCiv-SAS SASPilot Playtests

Games played through SASPilot, one file per game: what the run was for, the mistakes found, the rules they became and the state left for the next agent. The commands themselves are in the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md).

## Menu

[Why one file per game](#why-one-file-per-game)\
[Adding a run](#adding-a-run)\
[Playing as a player](#playing-as-a-player)\
[Purposes](#purposes)\
[Runs, newest first](#runs-newest-first)

## Why one file per game

The records began as sections of the SASPilot Guide, moved into a document of their own on 2026-11-15, as the guide is technical and these records are analytical (the user's call), and reached about 800 lines by 2026-12-05.

- They grow with every game, so on 2026-12-05 each game moved into its own file here (the user's idea), and this table gives each one's purpose and outcome at a glance, so an agent or a player can skim the runs and open only the one that matters.
- They ship in releases with the other Modding Resources: a player using SASPilot can learn from them how to play, as much as an agent can.

## Adding a run

A loose template rather than rules: a run with another aim or shape can differ where that serves it better.

- Name the file `<UTC start>_<SIZE>_<MAP>_<LEADER>.md`, in the order of SAS's save names, such as `20261119T120807.385Z_STANDARD_CONTINENTS_GRACE.md`.
  - The start is the run's first SASPilot command, the `utc` of the first row in the client's `Logs/SASPilot_<start>_<pid>.jsonl`, to the millisecond: names then sort by time, and two clients started in the same second still differ.
  - A name says only what the game was; the topic goes in the H1 and the table, as a topic in a file name was wording to choose rather than a fact (the user, 2026-12-05).
  - The runs before 2026-12-05 were named afterwards from the same logs. Two had no log naming them, the 2026-11-13 fog-on game and the 2026-11-15 war target, so they take the time their record was first committed, to the second; six runs name no leader, as their records do not say it.
- One file per game: replays, save-scums and later sessions of the same game are sections of its file, with their dates, rather than new files.
- Start it with an H1 naming the game and the date, the line linking back here and a `## Menu` (`python .github/workflows/build/documentation/markdown_structure.py --refresh-menus` fills it).
- Say in the first lines which map, leader and turns, who played and what for. Naming a save helps a replay, though a later DLL change can break it; the run's SASGameRecord or SASPilot logs can stand in for it.
- Add a row to the table below, at the top.

## Playing as a player

A run on the play role measures what SASPilot gives a player, so the agent keeps to what a player has:

- No SASGameRecord or BBAI logs during the game: they record every player, so they show what fog hides.
  - On 2026-12-10, in a Large Pangaea game as France, Claude Code Opus 5.5 read SASGameRecord at turn 127 to explain why Carthage had emptied Utica (the user's question), and so learned where Utica's defenders went and how many cities Carthage had. The user caught it; from then on the game was played as if those facts were unknown.
  - Note such a question and read the logs after the game, or in a replay. Reading them is fine when the run is for debugging or for the AI's behaviour itself.
- No automated units (`AUTOMATE_BUILD`, `AUTOMATE_EXPLORE`): automation hands the unit's decisions to the game's AI, so its moves test neither SASPilot's orders nor the agent's play (the user, 2026-12-10). A manual mission such as `MISSION_SKIP` takes a unit off automation.

## Purposes

What a run set out to do, as tags; most runs had more than one, and a new kind of run adds its own:

- **Gaps**: find what SASPilot lacks or gets wrong, and fix it as it comes up.
- **Play**: play as a person would, fog on, to learn the game's rules and good play.
- **Read**: learn what a player can know from the screens, such as a war target or rivals not met.
- **Replay**: replay one start or turn several times to compare choices.
- **Validate**: check fixes or new rules on a fresh run.
- **Win**: play a whole game to win it, as a player would.

Ideas with no run as of now: testing balance, finding AI blunders against the AI in play, a check before merging.

## Runs, newest first

| Started (UTC) | Run | Game | Purpose | Outcome and takeaways |
| --- | --- | --- | --- | --- |
| 2026-12-10 13:05:33.151 | [Catherine, trading on a small island](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261210T130533.151Z_LARGE_FACING_ISLANDS_CATHERINE.md) | SAS_Large_Facing_Islands, Large, Catherine, Noble, turns 0 to 160 | Play, Gaps | Five cities on a small island, about 15 tech deals and 1,385 gold received for techs, yet last in score at turn 150: sales spread to all rivals, contact came late, borders stayed small; 8 SASPilot gaps and the user's reminder ideas. |
| 2026-12-10 11:27:01.180 | [Louis XIV, into the mid game](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261210T112701.180Z_LARGE_PANGAEA_LOUIS_XIV.md) | Large Pangaea, Louis XIV, Noble, turns 0 to 207 | Play, Win, Gaps | Six cities by turn 99, Utica taken from Carthage, then lost ground in tech and a two-front war at turn 203; 12 SASPilot gaps, three AI decisions worth a look (Utica's and Vandal's evacuations, Amsterdam razed) and the agent's mistakes, checked against the logs after the game. |
| 2026-12-05 17:57:19.339 | [Darius, trying to win](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261205T175719.339Z_STANDARD_PANGAEA_DARIUS.md) | Standard Pangaea, Darius, Noble, turns 0 to 81, then a replay from turn 3 with the user | Win, Gaps, Replay | Ended at turn 81 for what it taught. My first game scored 247 and the AI 240 to 271 from the same starts; the replay, reloading each mistake the user caught (Worker plans, chop and food-build timing, a needless lion fight, stale targets), reached turn 73, and the AI took it to 326 at turn 81 with 4 cities, 6 Workers and 17 units. Added the `cultureBorders`, `bordersSoon` and food-build reminders and `sitecompare`; fixed `setup`'s map script and trait effects in `pedia`. |
| 2026-12-05 06:30:20.768 | [Remaining cases](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261205T063020.768Z_HUGE_PANGAEA_ASOKA.md) | Huge Pangaea, Asoka, turns 388 to 401 | Gaps | Trade missions, infiltration, poisoning, events, nukes and the game's end all work through commands; the gaps found were fixed. |
| 2026-12-05 06:11:11.551 | [Great People](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261205T061111.551Z_HUGE_PANGAEA_ASOKA.md) | Huge Pangaea, Asoka, turn 388 | Gaps | Each Great Person, a Missionary, a Paratrooper and a nuke placed with `wbunit`; their orders work, a second Golden Age needs 2 Great People. |
| 2026-12-05 05:51:05.395 | [Rare diplomacy](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261205T055105.395Z_HUGE_PANGAEA_ASOKA.md) | Huge Pangaea, Asoka, turns 387 and 388 | Gaps | Embargoes, bought civics, asking a price, cancelled deals, the U.N. and peace talks; trade-table fixes. |
| 2026-12-04 17:31:51.483 | [Future era defense](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261204T173151.483Z_HUGE_PANGAEA_ASOKA.md) | Huge Pangaea, Asoka, turns 387 to 389 | Gaps, Play | The game named no enemy units near a city; `enemiesNear` showed 16, which took 3 of Ahmedabad's 5 defenders; `draft` added. |
| 2026-11-28 13:40:05.323 | [Space race lost unseen](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261128T134005.323Z_HUGE_PANGAEA_CHARLEMAGNE.md) | Huge Pangaea, Charlemagne, from turn 323 | Gaps, Play, Replay | Suleiman won the Space Race at turn 324 with no command showing his ship: read `victory` each turn; replayed from turn 301 to stop him. |
| 2026-11-22 04:10:21.135 | [Late-game war](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261122T041021.135Z_HUGE_PANGAEA_CHARLEMAGNE.md) | Huge Pangaea, Charlemagne, turns 302 to 307 | Play | A happiness crash has several causes at once, measure each alone; capitulation and stacks. |
| 2026-11-19 12:08:07.385 | [Ireland Continents](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261119T120807.385Z_STANDARD_CONTINENTS_GRACE.md) | Standard Continents, Grace O'Malley, from turn 0 | Replay, Play, Validate | Openings compared (Work Boat first and others), scouting rules, the user's own play followed live, then a validation run by the agent alone. |
| 2026-11-15 21:58:34 | [Choosing a war target](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261115T215834Z_LARGE_PANGAEA.md) | Large Pangaea, turn 200 | Read | Weakness and nearness are only the start: attitude and distant threats count; `wartargets` and the Score tab's columns. |
| 2026-11-15 07:56:57.260 | [SAS48 Facing Islands](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261115T075657.260Z_SAS48_FACING_ISLANDS.md) | SAS48 SAS Large Facing Islands, turn 120 | Read, Replay | What a player knows about 45 rivals not met; map composition (`geography`); a replay from turn 0. |
| 2026-11-14 20:02:13.864 | [Scouting trial](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261114T200213.864Z_STANDARD_PANGAEA.md) | Standard Pangaea from turn 0, three times; Mongol Continents | Replay, Play | Circle the capital first, stop on defended plots, scout before founding, coast over resources; `SASPilotScout.py` and new reminders. |
| 2026-11-14 12:30:14.829 | [England from turn 0](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261114T123014.829Z_STANDARD_PANGAEA.md) | Standard Pangaea, England, turns 0 to 68 | Play | Workers and settling by hand with the user advising: scout early, check resources first. |
| 2026-11-14 10:01:11 | [Modern war](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261114T100111Z_LARGE_PANGAEA.md) | Large Pangaea, turns 265 to 281 | Gaps, Play | Stopping an autoplay, multi-turn moves, ordering units one by one, upgrades and Workers. |
| 2026-11-13 22:59:01 | [Fog-on playthrough](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261113T225901Z_SMALL_PANGAEA.md) | Small Pangaea from turn 0 | Gaps, Play | The first game played as a person would: fog, paths and the city screen added; down to two cities at turn 180, Carthage lost; the state left for the next agent. |
