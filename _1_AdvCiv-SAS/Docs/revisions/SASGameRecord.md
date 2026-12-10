# SASGameRecord (SGR) Revision History

Historical reconstruction from the AdvCiv-SAS commit-diff corpus, reconciled through practical version 6439 (`03b44b8932a0715be234e8c5332fcb8a1d1cf3b2`).

## Revision policy

The [shared rules](/_1_AdvCiv-SAS/Docs/revisions/README.md#shared-rules) for every revisioned subsystem apply here, such as the `pending` commit and one increment for a PR intended to be squash-merged; this section adds what is SASGameRecord's own.

`SASGameRecord` uses one monotonically increasing **revision** number as a downstream-update signal, not as a compatibility promise. The purpose is simple: an external mod/parser/tool that supports revision N and encounters N+1 knows that the official SASGameRecord implementation changed and should review/update its copy.

- Increment the revision for every intentional SASGameRecord-related code change that a downstream copy may want to review: emitted data/semantics, row/field names, recording conditions, recorder bug fixes, relevant bridges/call sites/configuration/checkers, implementation/refactors/optimizations, and code comments or provenance headers in those implementation files.
  - The goal is deliberately simple: if the official SASGameRecord-related code changed, a copied implementation can notice that there is something new to review.
- Do **not** spend time deciding whether a change is backward-compatible or behavior-changing. When in doubt, increment.
- Do not increment for standalone documentation/history edits, refreshed example logs/screenshots/packages, or unrelated gameplay commits that merely used SASGameRecord as validation evidence.
- Multiple SASGameRecord changes deliberately combined in one Git commit are one revision; this is an update counter, not a hunk/field counter.
- `SAS_SGR_REVISION` in `GlobalDefines_advciv_sas.xml` is the single official revision source.
  - The revision is reported as `GAME_RECORD_SOURCE_CONTEXT recordRevision=...` in the SASGameRecord log.
  - The build JSON records build/source/binary evidence separately and has no dedicated recorder-revision field.
  - Treat it as a commit/update label, not a compatibility API: runtime code does not branch on the revision, and Python does not need revision-specific behavior merely because GlobalDefines makes the value accessible.
  - Each qualifying commit increments it exactly once, never more than once; the sequence must not regress or skip numbers. Several recorder changes deliberately combined in one commit still produce one revision.
  - Python/tooling-only revisions can advance without rebuilding an otherwise unchanged DLL. Exact Git/source/build/DLL provenance provides separate evidence about binary/source state.
- The official revision sequence belongs to SASGameRecord. A downstream mod should report the highest official revision it has implemented and should not invent official revision numbers for private extensions.

## Current reconstructed number and first explicit marker

The original reconstruction counted **67 implementation-changing commits** from the feature introduction at SAS practical 6022 through practical 6438.

Under the stricter maintenance rule above, practical 6439 also counts because it intentionally changed the provenance/header comments in the dedicated `sas_game_record_log.py` checker. Practical 6440 then introduced the explicit revision mechanism itself and therefore counts as the next implementation change.

Therefore:

- **Historical state at practical 6438 / Git `6673cf44...`: revision 67.**
- **Historical state at practical 6439: revision 68.**
- **The commit that introduces the explicit revision field/history/check should be revision 69**, because the mechanism itself changes SASGameRecord-related code.

Source-context field format:

```text
GAME_RECORD_SOURCE_CONTEXT recordRevision=...
```

After this, each qualifying SASGameRecord commit increments `SAS_SGR_REVISION` in `GlobalDefines_advciv_sas.xml` exactly once and adds one short latest-first entry to this file in the same commit. The revision remains a downstream-update signal; exact runtime source/build identity remains separate provenance in `GAME_RECORD_SOURCE_CONTEXT` and the DLL/build context.

## Consumer/parser notes

- **Runtime rows are the dynamic game record, not an exhaustive static schema manifest.**
  - The build's exact revision/source identity and `GAME_RECORD_LOG_SETTINGS` tell a consumer which implementation/settings produced the file; loaded-XML/rules rows preserve runtime-dependent mappings.
  - An exhaustive per-run list of every row type the source *could* emit would repeat gameplay-independent implementation metadata and still require maintenance for conditional/dynamic `GAME_RECORD_ACTION type=...` families.
  - Keep such schema/consumer guidance in source/docs/checkers rather than enlarging every record with a static manifest unless a concrete downstream consumer later proves that worthwhile.
- **Loaded rule values and diagnostic models have different scopes.**
  - Rule rows preserve the loaded parameters; the matching DLL/source identity identifies the algorithm that consumes them. They are not a complete gameplay evaluator.
  - These setup rows are separate from dynamic action and state rows. An outdated explanation does not by itself invalidate separately recorded events or numeric observations; revise the interpretation against that run's source rather than treating the whole record as invalid.
  - Interpretation guidance can help analyze logs and games even when it is not derived automatically from gameplay code. Keep it here, tied to the relevant revision, rather than repeating a brittle description in every log as if it were observed data. Later changes can invalidate it, so check the recorded source identity before applying it to another revision.
  - Geography potential is the recorder's constrained estimate, not a promise of achievable tile yields: it uses era-based technology availability and valid bonus improvements while excluding routes, civics and maturation. Fixed labels such as `score321=3F+2H+C` and `averageScale=100` define that estimate or its encoding.
- **Interpret evidence according to how the row is produced.**
  - Exact/realized action or transition rows are emitted at the live mutation/decision boundary and mean that event actually happened; snapshot/checkpoint rows are observations at the stated boundary and do not imply that unrecorded intermediate state was unchanged; derived/diagnostic fields are explanatory calculations from live state and are not necessarily separately stored gameplay state or causal chooser inputs unless the row/documentation says so.
  - AI-decision rows intentionally preserve selected/realized provenance without promising an exhaustive dump of every rejected candidate.
- **`GAME_RECORD_TURN_COMPLETED` is the authoritative cheap turn-completeness marker from revision 132 onward.**
  - It is emitted once at every enabled log level after `CvEventReporter::endGameTurn`, autoplay/synchronization cleanup and the optional level-3 `END_GAME_TURN` RNG/state checkpoint, but before the game clock advances.
  - In a truncated record, the highest such `turn` is therefore the last game turn known to have reached that boundary; level-3 consumers can additionally use the preceding RNG/state checkpoint for deterministic comparison.
- **Result, turn completion and closing a recording are different boundaries.**
  - `GAME_RECORD_GAME_RESULT` means a winner/victory or later OVER/EXTENDED engine state was observed; it does not by itself mean the recorder or Civ4 process ended.
  - `GAME_RECORD_LOG_CLOSED` marks closing the current recording on reset, replacement or orderly uninitialization; winning and continued post-win autoplay leave it open.
    - It intentionally contains only lifecycle context rather than gameplay outcome fields because map-load fallback finalization can briefly see an old map beside already-replaced `CvGame` state.
    - A missing row alone does not prove a crash because abrupt termination or output failure can prevent it; use Runtime's external process/failure observations for process-exit conclusions.
  - `GAME_RECORD_TURN_COMPLETED` remains the turn-completeness marker independently of both.
- **Map-annotation history is boundary-diff evidence, not a guaranteed EXE callback stream.**
  - The observer reconstructs the logical sign/landmark set from visible engine signs plus SAS's hidden cache, with separate baselines per active viewer. Hide/show therefore does not count as deletion/recreation.
  - WorldBuilder landmark text has an immediate Python post-apply observation; ordinary Alt+S edits are compared at session/active-player-turn/save/game-end boundaries and can miss a complete add/remove that occurs entirely between observations.
  - Free-form caption text is withheld by default and requires the dedicated opt-in.
- **Object IDs are namespace-local unless a row explicitly says otherwise.** In particular, Civ4 `cityId` and `unitId` values are player-local; trace them as `(player, cityId)` and `(player, unitId)`, not as globally unique integers. Team/player slot IDs remain their ordinary game slot identities.
- **Missing-value interpretation is field-specific.** `-` is the common textual/not-applicable token, while numeric `-1` is also used by native Civ4 `NO_*` IDs and by some unavailable numeric fields. Do not globally rewrite every `-1` as null; parse the documented field meaning/context.
- **Text-map body rows deliberately remain raw pipe-framed art.** Structured `BEGIN`, `LEGEND`, `LAYER_BEGIN`, `LAYER_END`, and `END` framing rows carry the parseable metadata; revision 122 makes every structured legend/layer frame self-locating by repeating `turn`, while the fixed-width `|...|` drawing rows remain undecorated.
- **Level-3 periodic city detail is checkpoint-plus-delta encoded from revision 123 onward.**
  - Full `GAME_RECORD_CITY`, `GAME_RECORD_CITY_DEVELOPMENT`, `GAME_RECORD_CITY_HAPPINESS`, `GAME_RECORD_CITY_HEALTH`, and `GAME_RECORD_CITY_BUILDINGS` rows establish complete state.
  - Matching `*_DELTA` rows inherit every omitted field from the immediately preceding observation of the same `(player, cityId)` and base family, apply only explicitly present changed fields, and expose `previousTurn`/`fullBaseTurn` so missing chains are detectable.
  - Every new/load log session and every tenth observation returns to a full row.
  - `GAME_RECORD_CITY_TRADE_PARTNERS` remains full.
  - The reference `LLM_Helpers/diagnostics/expand_sasgamerecord_city_deltas.py` can restore these five families to ordinary full rows while validating the chain.
- **What goes in SGR and what in BBAI is a question of purpose, not of overlap.**
  - SGR holds, compact yet thorough and ideally gameplay-inert (no pathfinding, scoring or RNG added for the record), what helps understand a game's overall data and behaviour, worth having in any game: states, outcomes and each decision's result, such as which job a Worker took and which build it finished.
  - BBAI holds forensic detail for chasing a bug or tuning one decision: each candidate's score, each rejection, intermediate values.
  - A fact BBAI already logs still belongs in SGR when it helps read the game overall (the user, 2026-12-01).
- **Detailed AI-intent coverage follows AdvCiv-SAS-supported gameplay rather than every inherited compatibility mode.**
  - War-plan causal provenance targets foreground UWAI.
  - `GAME_RECORD_WAR_AI_SETTINGS` still identifies inherited K-Mod/Legacy configurations and factual `WAR_PLAN_CHANGED` history remains available, but SASGameRecord does not promise equivalent deep causal provenance for intentionally unsupported Legacy war/peace planning.
  - Deeper rejected-candidate/value decomposition remains BBAI/source-investigation territory.

## Reconstruction method

The history below counts commits that changed the recorder implementation itself (`SASGameSummaryLog.*` / `SASGameRecordLog.*`) or changed runtime/configuration call sites directly participating in the structured record.

It intentionally excludes broad text-search hits that only mentioned the record in documentation/comments, used it as test evidence, refreshed example logs, or changed packaging/tooling without changing the recorder implementation.

This is why the original reconstruction produced 67 revisions through practical 6438 rather than the much noisier ~166 broad-history-hit figure. The stricter current policy additionally counts later intentional code-comment/header-only updates in SASGameRecord-related implementation/checker files.

Because this numbering is reconstructed after the fact, the descriptions are concise summaries of the canonical commit diffs/messages rather than claims that these revision numbers were emitted by historical builds.

### Structured collection contract

A field that packs several facts into a grammar of its own makes every reader write its own parser, as a Claude Sonnet 5.5 review found for fields such as `items=16385:UNIT:UNIT_CATAPULT:2/45@1` (revision 170). So:

- Each fact is one `key=value` field. A list item may use one separator, read with one split: `TYPE:count`, `TYPE=value`, `built/needed`, `before>after`, or a point `(x,y)` alone.
- A collection whose items hold several facts is written as one row per item, such as `GAME_RECORD_CITY_SITE` or `GAME_RECORD_PRODUCTION_PARKED_ITEM`. [`sgr_packed_fields.py`](/.github/workflows/README.md#builddiagnosticssgr_packed_fieldspy) fails CI on a packed literal format in `SASGameRecordLog.cpp`.
  - It cannot see a value built elsewhere and passed through `%s`, such as a shared helper's list or a setting built in Python, so review those or scan a log item by item.
  - A change list passed in as `KEY=old>new;...`, as [`SASGameRecordSettings.py`](/Assets/Python/SASGameRecordSettings.py) builds it, is transport only: the recorder writes one `GAME_RECORD_SESSION_SETTING_CHANGE` or `GAME_RECORD_INTERFACE_STATE_CHANGE` row per key.
- Item rows of an event carry `parentSeq=`, the `seq` of the row they belong to; periodic item rows carry the parent's own keys (turn, player or team, and the IDs) too.
- An empty collection is **zero item rows**, with a count on the parent where that tells an empty set from a missing one, such as `targetCount=` or `ballotCount=`, rather than a magic list token.
  - Legacy compact `-` and scalar `-1` values remain field-specific and must not be assigned one universal meaning; item rows use explicit fields such as `spendingValid` and `inactiveTurnsValid` when the distinction matters.
- Item rows follow the parent's logging level and interval, rather than recording every live change.

Some frequently parsed compact lists also have typed companion rows beside them, kept for grep and human reading; for new tooling, prefer the rows:

| Compact parent field / row | Structured companion |
| --- | --- |
| `GAME_RECORD_POLICIES civics=...` | `GAME_RECORD_POLICY_CIVIC` |
| `cityReligions=...` / `cityCorporations=...` | `GAME_RECORD_POLICY_RELIGION` / `GAME_RECORD_POLICY_CORPORATION` |
| `GAME_RECORD_ECONOMY sliders=... commerceTypeRates=... flexible=...` | `GAME_RECORD_ECONOMY_COMMERCE` |
| `GAME_RECORD_ESPIONAGE weights=... spending=... pointsAgainst=... modifiers=...` | `GAME_RECORD_ESPIONAGE_TEAM` |
| `spyTargets=...` / `spyMissionTargets=...` | `GAME_RECORD_ESPIONAGE_PLAYER_TARGET` |
| `GAME_RECORD_BONUSES_*` type/count lists | `GAME_RECORD_BONUS_DETAIL` |

## History (latest first)

### Revision 232 - SAS practical 7218 (SASPilot branch)

- **Date:** 2026-12-10
- **Git commit:** `27cf46bcd255cc0210a7e4efb49f673c23741ff6`
- **Functional:** Yes
- **Change:** `GAME_RECORD_WORLD_BUILDER_EDIT` gains `subject=`, the unit's XML type or the city's name the edit changed, quoted, or `-` for edits of neither and for a city name withheld under `SAS_WORLD_CHANGES_SCRIPT_TEXT_ON`.
  - Found in the SASPilot feature tour: an experience edit logged `objectId=24577` and `target="-"`, which did not say it went to an Archer, as the World Advisor's Changes tab did not either; both now take it from the same field, stored with the edit in the save.
  - The field changes the save format: a save made before it with any World Advisor Changes entry, Advanced Start ones included, does not load, as save compatibility across commits is not kept (KI#46, Codex's review).

### Revision 231 - SAS practical 7201 (SASPilot branch)

- **Date:** 2026-12-10
- **Git commit:** `b951730aa37d14dd948096a4858ba1d9f71c8be7`
- **Functional:** No (comments only)
- **Change:** No change to the record: custom comments that mention SASGameRecord, in `CvPlayer.h`, `SASPilotClient.py` and `SASPilotCore.py`, were reflowed one sentence per line for the CI comment check, with their wording unchanged, and comments in SASGameRecord-related files renamed the retired "the pilot" to SASPilot.
  - First made as revision 202 in commit `f005c06cce13db7a64971009789ca770b6acd3c5` (2026-11-15) on the SASPilot branch, then 204 when main was merged into it on 2026-11-17 (`b57f87e3382783e7d19020606d64edd11fdb0851`), as main had used 202 and 203 meanwhile.
  - That 204 also held the branch's revision check judging a merge against its higher parent; main took that rule as its own 204 on 2026-11-18, so merging main again that day made this entry 205, keeping the branch, squashed when it lands, one revision above main.
  - Merging main on 2026-11-19, which had used 205 to 208 meanwhile, made it 209.
  - Merging main on 2026-11-20, which used 209 for the Greatest Civilizations rows first made here, made it 210; those rows are now main's revision 209, below.
  - Merging main on 2026-11-27, which used 210 to 216 meanwhile, made it 217.
  - Merging main again on 2026-11-27, which used 217 for moving `SAS_SGR_BUG_STRING_VALS_ON` to `SASSessionTunables.py`, made it 218.

### Revision 230 - SAS practical 6978

- **Date:** 2026-12-05
- **Git commit:** `32682bba99aab8248611ca51941437125be62f9c`
- **Functional:** Yes
- **Change:** `GAME_RECORD_PLAYER_SETUP` gives `civAdjective`, such as `civAdjective="Indian"`, the fourth of the names the Esc menu's Your Details sets, beside `playerName`, `civName` and `civShortName`, as the Foreign Advisor's Details tab now shows all four.
  - New `GAME_RECORD_PLAYER_NAME_CHANGE` at level 1, one row per name changed during a game, with `source=DETAILS_POPUP` for the Esc menu's Your Details or, on the SASPilot branch, `SASPILOT_YOURDETAILS` for SASPilot's `yourdetails`, `field` as the setup row's key, and `oldName` and `newName`, such as `field=playerName oldName="Autoplay" newName="SASPilot"`.
    - The setup row gives the names a game starts or loads with, so a rename during play was in no row, and a narration of the game named the player by its old name from then on (the user's remark).
    - Written by the client where the rename is made; a name left as it was writes no row.

### Revision 229 - SAS practical 6974

- **Date:** 2026-12-04
- **Git commit:** `fdd17e43351606fa0581d08fe3663d570a2aeca0`
- **Functional:** Yes
- **Change:** `AIR` rows of city bombardment say whether the aircraft ignores buildings' defense from its own XML, where they always said that it does, which no SAS unit has ([KI#929](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-929)).

### Revision 228 - SAS practical 6967

- **Date:** 2026-12-04
- **Git commit:** `e0156c999ddea573a37847b7f11c77cb263d89fb`
- **Functional:** Yes
- **Change:** `GAME_RECORD_WORLD_BUILDER_EDIT` rows for `SET_NAME` record the name, such as `target="NovaRoma (was Rome)" content=RECORDED`, where they always said `WITHHELD`.
  - The World Advisor's Changes tab, which shares the text, showed "Name: Withheld" for every rename, with no setting to show it (the user's remark).
  - `SAS_WORLD_CHANGES_SCRIPT_TEXT_ON=0` withholds names and scripts alike.

### Revision 227 - SAS practical 6966

- **Date:** 2026-12-04
- **Git commit:** `778da8da84ecd16a2d75f3172c5f6819d945a6bd`
- **Functional:** Yes
- **Change:** New `GAME_RECORD_CITY_TOTALS`, at level 3 with each city's other rows: the base yields, commerce and Great Person points its buildings and its specialists each give, as the city screen's totals show them ([KI#1120](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1120)).
  - A reader could only rebuild them from the XML, civics and traits. Trade, bonuses, corporations, and the happiness and health of buildings were recorded already.
  - Base contributions, before the city's percentage modifiers: a city in disorder keeps them here while its real commerce and Great Person rates are 0.

### Revision 226 - SAS practical 6944

- **Date:** 2026-12-02
- **Git commit:** `f0eff466e02dc936a298c6892d4505c9ea105690`
- **Functional:** Yes
- **Change:** a new row records the autosaves `CvGame::autoSave` skips, as two LAN clients on one computer both wrote the initial autosave and one showed a Save Error, but only sometimes, so a launch without the error could not tell a fix from luck ([KI#996.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-996.2)).
  - New `GAME_RECORD_AUTOSAVE turn= initial= passedToExe= skipReason= olderClientProcessId= network= activePlayer= processId=`, written for each skipped autosave and each initial one.
    - `skipReason` is `OLDER_LOCAL_CLIENT` when an older Civ4 client on the computer writes instead, named by `olderClientProcessId`; `-` when the request went to the EXE.
    - `passedToExe=1` means the DLL asked the EXE to save; whether the EXE then wrote the file, or showed a Save Error, is not visible to the DLL.
    - Ordinary per-turn autosaves that go ahead write no row, as the DLL asks every turn and the EXE applies its own interval.
  - `logSASGameRecordPeerClients`'s scan for other `Civ4BeyondSword.exe` processes moved, unchanged, to `getSASPeerCivProcessIds` in `CvGameCoreUtils`, which `getSASOlderLocalCivClient` shares; `GAME_RECORD_PEER_CLIENTS` and its item rows are the same.

### Revision 225 - SAS practical 6937

- **Date:** 2026-12-01
- **Git commit:** `2f85320b10925359b53b24b62a998e401d6d2de0`
- **Functional:** No (the same rows, from enums instead of compared strings)
- **Change:** the recorder's labels that code compared as strings became enums, with the same text in every row.
  - Map annotation and DotMap operations (`SNAPSHOT`, `ADD`, `EDIT`, `REMOVE`) are `SASGameRecordAnnotationOp`, read once where `SASGameRecordActions.py` passes them; any other text now raises `ValueError` instead of writing a row with neither caption nor color.
  - The war summary's status and trigger come from a `SASGameRecordWarSummaryMode`, the free-promotion scope from overloads on `UnitCombatTypes` and `UnitClassTypes`, the research row's `kind=` from a `bFreeTech` flag, and the random event expiry reason from `SASEventExpiryReason`.
  - [`string_label_compares.py`](/.github/workflows/README.md#buildsourcestring_label_comparespy) now checks the DLL too.

### Revision 224 - SAS practical 6936

- **Date:** 2026-12-01
- **Git commit:** `2e889697ebeba12b6ae20e8128510d24412b165e`
- **Functional:** Yes
- **Change:** three AI decisions the record showed only by their outcome now say how they were made, in compact form: how a Worker's job scored against the best other, what an attack stack did instead of attacking its target city, and which citizen a starving city moved where.
  - `GAME_RECORD_AI_WORKER_TASK` gains `scoreKind= score= otherScore= otherBuild= otherX= otherY= compared=`, the other being the best job not taken; `scoreKind` names the scale, as each source scores its own way:
    - `NEXT_CITY_SCORE`: the best city's job against the runner-up city's, among `compared` cities.
    - `CITY_BUILD_VALUE`: the accepted plot against the highest-scored other, among `compared` scored plots; the other was not checked for a path or a reservation, as the search stops at the winner.
    - `LOCAL_PLOT_VALUE`, `LOCAL_CHOP_VALUE` or `BONUS_VALUE`: the chosen value only, as those loops skip a plot once it cannot beat the best.
    - `-` for the route and connection sources, which score nothing.
  - New `GAME_RECORD_AI_ATTACK_CITY_HOLD`, from `CvUnitAI::AI_attackCityMove`: `hold=` `BOMBARD`, `RETREAT`, `PILLAGE`, `CHOKE`, `HEAL`, `WAIT_JOINERS`, `WAIT_UPGRADE`, `FINAL_SKIP` or `SPACE_CAPITAL_WAIT` (a rush on a launched capital waiting within a turn of it, for recovery or joiners), with the stack as it was before acting, the target city, its step distance and K-Mod's `compareNow`, `comparePostBombard`, `attackRatio`, `bombardTurns` and `targetTooStrong`.
    - Written on the first turn of each hold: a stack holding the same way at the same place for ten turns gives one row, and a change of hold, target, position, stack size, `bombardTurns` or `targetTooStrong`, or a turn without a hold, starts a new one.
    - `BOMBARD` is written only when a bombard mission was issued, naming the city actually bombarded, which can be another adjacent city than the target; its ratios and `targetTooStrong` are then `-1`, as they were computed for the target only.
  - New `GAME_RECORD_AI_STARVING_CITIZEN_SWAP`, from `CvCityAI::AI_juggleCitizens` for each swap that changes the food of a city whose balance is negative (a swap leaving the food as it was, such as a Merchant for an Engineer, tunes other yields): the job given up and the job taken, each a plot (`fromX`/`fromY`) or a specialist type as `fromKind`/`toKind` say, and `foodBefore`/`foodAfter`.
  - BBAI keeps the forensic detail: each candidate's score and rejection in `WORKER_CITY_BUILD_*`, the attack reasoning in `ATTACK_CITY_*`, and hypothetical swaps in `CITIZEN_CONTEXT_SWAP_MISSED`.
  - All three read values the decision already computed, behind the level-2 gate; none paths, scores or uses RNG for the record.
  - Size, on the same saves as revisions 222 and 223: +1.72% over T377 to T386 of the Huge game and +0.66% over T0 to T88 of the Large game, most of it the citizen swaps before food-neutral ones were left out; every state checkpoint kept its values, only the call fingerprint moved, as it hashes source lines.

### Revision 223 - SAS practical 6935

- **Date:** 2026-12-01
- **Git commit:** `d5bd9e3f8c9a226cbc39755e4fc754863581da1a`
- **Functional:** Yes
- **Change:** the last packed changes became item rows, and three new rows record what the AI and the game did that the record could not tell apart: which unit finished which build, which unit role the AI asked for and queued, and each change of a team's project count with its cause.
  - `GAME_RECORD_SESSION_SETTINGS` and `GAME_RECORD_INTERFACE_STATE` with `event=CHANGE` write `values=-` and one `GAME_RECORD_SESSION_SETTING_CHANGE` or `GAME_RECORD_INTERFACE_STATE_CHANGE` row per key, `key= before= after=`; the CHANGE row's `values=KEY=old>new;...` was removed.
    - Callers pass each change's key, before and after as they are, Python as a flat list through `CyGame.logSASGameRecordSessionSettingChanges` and `logSASGameRecordInterfaceStateChanges`, so no text is built or parsed.
    - The six runtime-view keys, `bareMap`, `globeLayer`, `globeView`, `grid`, `scores` and `yields`, are a `SASGameRecordRuntimeViewKey` enum named once by `getSASGameRecordRuntimeViewKeyName`, which the snapshot and the change callers share, so a misspelt key does not compile; output unchanged. The native bool changes write `1` and `0` through one `SASGameRecordSettingChange` constructor.
    - The bindings raise `ValueError` and write nothing for a list not in threes or an item that is not a `str` of letters, digits and `. _ % -`, the characters the callers' percent-encoding writes, with a key not empty and a value that may be, as for a cleared text setting, and the SNAPSHOT entry points `logSASGameRecordSessionSettings` and `logSASGameRecordInterfaceState` refuse `CHANGE`, so the packed form cannot come back under `schema=2`.
  - `GAME_RECORD_COMMERCE_PERCENT_CHANGED` writes one `GAME_RECORD_COMMERCE_PERCENT_CHANGE` row per commerce, `commerce= before= after=`; its `changes=COMMERCE:old>new,...` was removed.
  - [`sgr_packed_fields.py`](/.github/workflows/README.md#builddiagnosticssgr_packed_fieldspy) now reads `CvString::format` literals too, which built these three, and reads a `;` list item by item.
  - New `GAME_RECORD_WORKER_BUILD_FINISHED`, one row per finished build: unit and group ID, unit, role, human, automated, build and plot, so a build joins to the `GAME_RECORD_AI_WORKER_TASK` that sent its Worker; `WORKER_BUILDS_COMPLETED` had only each player's totals.
  - New `GAME_RECORD_AI_UNIT_ORDER`, one row per unit queued through `AI_chooseUnit`: the unit and role asked for, the unit and role queued after substitution, and whether each changed.
  - New `GAME_RECORD_ACTION type=PROJECT_COUNT_CHANGED` for every change of a team's project count, `team= project= before= after= cause= player= cityId=`, the cause `PRODUCTION` with the city, or `ESPIONAGE`, `TEAM_MERGE`, `VICTORY_RESET`, `DEBUG` or `PYTHON` with `-1`; a production row's `after=` is the copy it completed, as the Wonders tab's (2/5).
    - The cause is a `ProjectCountCause` passed to `CvTeam::changeProjectCount`, with labels from one list in `CvEnums.h`.
  - `GAME_RECORD_SESSION_SETTINGS` says `schema=2`, as a `CHANGE` row's `values=` no longer holds the changes.
  - `AI_UNIT_ORDER` is written once the queue has grown, as `pushOrder` tests `canTrain` again and a Python callback can veto it.
  - Fourteen missing-value fallbacks written as `szX == NULL ? "-" : szX`, most in this recorder, became `getSASDiagnosticOrDash(szX)`, which also writes `-` for an empty string; [`diagnostic_dash_fallbacks.py`](/.github/workflows/README.md#builddiagnosticsdiagnostic_dash_fallbackspy) now fails CI on that shape and on `eX == NO_X ? "-" : GC.getInfo(eX).getType()`.
  - Size, on the same saves as revision 222's: +2.37% over T377 to T386 of the Huge game and +2.01% over T0 to T88 of the Large game; every RNG and state checkpoint kept its values, only the call fingerprint moved, as it hashes each call's source line.
  - Not added: why an attack stack waits and how a starving city swaps citizens, from Codex's (GPT-6.2-Sol) survey; their outcomes are in `UNIT_POSTURE` and the city rows, and the reasoning behind them is BBAI's, as the [notes above](#consumerparser-notes) sort it.

### Revision 222 - SAS practical 6934

- **Date:** 2026-12-01
- **Git commit:** `ef105bbaf45e5f3907b94b80e36ad6de909d41b9`
- **Functional:** Yes
- **Change:** the 35 fields that packed several facts into a grammar of their own, such as `missingProjects=PROJECT:built/needed` or `targets=Aarea=Pp:Cc@x:y`, became one row per item, 30 new row types, following the [structured collection contract](#structured-collection-contract); an event's item rows carry `parentSeq=`, its `seq`.
  - Why: each reader had to write its own parser for such a field; revision 170 set the rule but typed only the most parsed fields, and on 2026-12-01 a scan of a 72 MB level-3 log found 45 packed fields among 289. [`sgr_packed_fields.py`](/.github/workflows/README.md#builddiagnosticssgr_packed_fieldspy) now fails CI on a new one.
  - No data lost: both forms were first written side by side, and their values matched in 950 parent rows over three logs before the packed fields were removed. Reviewed by Codex (GPT-6.2-Sol).
  - Size, on the same saves with the DLL built from revision 221's and 222's recorder code: T377 to T387 of a Huge game grew from 2.93 to 3.11 MB (+6%, 7,690 to 9,702 rows), T0 to T88 of a Large game from 6.06 to 6.46 MB (+7%, 16,067 to 19,886 rows); autoplay time and every RNG and state checkpoint stayed the same.
  - Added with the rows: the trade partner's city name (`partnerCity=`); the project parts on the level-1 progress row, at launch and at reset; a `CITY_DEVELOPMENT_PLOTS` row when a city's plot set empties; and a count on each parent, under a new name so none reads as the old field, such as `targetCount=`, `ballotCount=` or `candidatePathCount=` (`-1` when not collected).
  - `GAME_RECORD_ACTION type=DIPLO_EVENT`'s `data1Text` for `DIPLOEVENT_TARGET_CITY` was `cityId=%d,city=%S`, whose unquoted name split the row at a space, as in "New York"; it is now `-`, with the name in a quoted `targetCity=` field.
  - The trade lists' `TRADE_CITIES:cityId=N`, in SGR and BBAI rows, became `TRADE_CITIES:N`, the giver's city ID.
  - The writer adds `parentSeq=` itself (`logSASGameRecordItemRow`); the item rows of a setup action held back by `GAME_RECORD_INITIALIZATION_ACTIONS` are dropped with it, or written with it when setup fails.
  - The removed fields, and what replaced them:
    - `GAME_RECORD_TEAM warPlans=team:plan/turns`: `GAME_RECORD_TEAM_WAR_PLAN`
    - `GAME_RECORD_WORKER_BUILDS_COMPLETED improvementTransitions=OLD>NEW:n`: `GAME_RECORD_WORKER_IMPROVEMENT_TRANSITION`
    - `GAME_RECORD_PRODUCTION_FLOW aiTargetTransitions=OLD>NEW:n`: `GAME_RECORD_PRODUCTION_FLOW_TRANSITION`
    - The `GAME_RECORD_PRODUCTION_PARKED` row, `items=CITY:KIND:TYPE:stored/needed@inactive`: `GAME_RECORD_PRODUCTION_PARKED_ITEM` (revision 170)
    - `GAME_RECORD_LANDMASS_YIELDS era...=ERA:f/h/c/321`, and the legend's `eraFormat`: `GAME_RECORD_LANDMASS_ERA_YIELD`
    - The `GAME_RECORD_LANDMASS_BONUS_COORDS` row, `bonuses=BONUS@x,y`: `GAME_RECORD_LANDMASS_BONUS`; `LANDMASS_BONUS_SUMMARY`'s `bonusCount`
    - `GAME_RECORD_LANDMASS starts=player@x,y`: `GAME_RECORD_PLAYER_START_DENSITY`, already one row per player
    - `GAME_RECORD_MAP_RIVER_EDGES edges=(x,y):D`, in parts: `GAME_RECORD_MAP_RIVER_EDGE`; `MAP_RIVER_EDGES` keeps its counts, without parts
    - `projectParts=PROJECT:built/min/max` in `GAME_RECORD_VICTORY_PROGRESS`, `type=SPACESHIP_LAUNCHED` and the victory reset actions: `GAME_RECORD_VICTORY_PROJECT_PART` after each
    - `GAME_RECORD_VICTORY_PROJECT missingProjects=PROJECT:built/needed`: `GAME_RECORD_VICTORY_PROJECT_MISSING`; `missingProjectCount=`
    - `GAME_RECORD_VICTORY_PROGRESS_GENERAL cultureCities=Pp:Cc@x:y=culture/threshold`: `GAME_RECORD_VICTORY_CULTURE_CITY`
    - `GAME_RECORD_AI_TARGET_CITIES targets=Aarea=Pp:Cc@x:y`: `GAME_RECORD_AI_TARGET_CITY`
    - `GAME_RECORD_CORPORATION_POSTURE targets=...`: `GAME_RECORD_CORPORATION_MISSION`
    - `GAME_RECORD_DIPLO_MEMORIES memories=MEMORY=count/attitude`: `GAME_RECORD_DIPLO_MEMORY`; `memoryTypes=`
    - `GAME_RECORD_DIPLO_VOTE_SOURCE victoryVotes=VOTE:required=n,possible=n`: `GAME_RECORD_DIPLO_VICTORY_VOTE`; `victoryVoteOptionCount=`
    - `GAME_RECORD_NAVAL_ASSAULT_POSTURE missionTargets=...`: `GAME_RECORD_NAVAL_ASSAULT_MISSION`
    - `GAME_RECORD_CITY_NETWORK cityList="owner:id:name,..."`: `GAME_RECORD_CITY_NETWORK_CITY`
    - `GAME_RECORD_CITY_TRADE_PARTNERS partners=owner:id:name`: `GAME_RECORD_CITY_TRADE_ROUTE` (revision 149), which gained `partnerCity=`; `partnerCount=`
    - `GAME_RECORD_CITY_SITES rankedSites=rank@(x,y):value`: `GAME_RECORD_CITY_SITE`
    - `GAME_RECORD_CITY_DEVELOPMENT unimprovedFeaturePlots=` / `unimprovedBonusPlots=TYPE@(x,y)`: `GAME_RECORD_CITY_DEVELOPMENT_PLOT` and `GAME_RECORD_CITY_DEVELOPMENT_PLOTS plots=`, on each full row and when the set changes
    - `GAME_RECORD_BARBARIAN_POSITIONS units=UNIT:id:UNITAI@(x,y)`, in parts: `GAME_RECORD_BARBARIAN_UNIT`; `BARBARIAN_POSITIONS` keeps `positionedUnits=`, without parts
    - `GAME_RECORD_BARBARIAN_SUMMARY partialResearch=TECH:progress/cost`: `GAME_RECORD_BARBARIAN_RESEARCH`
    - `GAME_RECORD_BARBARIAN_PRESSURE citySiteGuardTargets=...`: `GAME_RECORD_BARBARIAN_SITE_GUARD`
    - `type=GOODY_RECEIVED freeUnits=` / `barbarianUnits=UNIT:id@(x,y)[promotions]`: `GAME_RECORD_GOODY_UNIT`
    - `type=CITY_RAZED landPopVictoryProgressBefore=` / `After=VICTORY:Ll/n:Pp/n:Mm`: `GAME_RECORD_LAND_POP_VICTORY_PROGRESS`
    - `type=DIPLO_INTERACTION` / `DIPLO_OFFER_EVALUATED memoryChanges=Pp:MEMORY:before>after`: `GAME_RECORD_DIPLO_MEMORY_CHANGE`; `memoryChangeCount=`
    - `GAME_RECORD_AI_RESEARCH_DECISION candidatePaths=TECH:immediate/path>AIM`: `GAME_RECORD_AI_RESEARCH_CANDIDATE`; `candidatePathCount=`, `-1` when not collected
    - `GAME_RECORD_AI_CIVIC_OUTCOME changes=OPTION:OLD>NEW`: `GAME_RECORD_AI_CIVIC_CHANGE`; `changeCount=`
    - `type=DIPLO_VOTE_RESULT ballots=Pp@Tt:choice:votes`: `GAME_RECORD_VOTE_BALLOT`; `ballotCount=`
    - `GAME_RECORD_AI_BUILDING_CHOICE improvementFreeSpecialists=...`: `GAME_RECORD_AI_BUILDING_CHOICE_FREE_SPECIALIST`
    - `type=NAVAL_BLOCKADE_STARTED` / `ENDED cities=` / `endCities=Pp:Cc@x,y`: `GAME_RECORD_NAVAL_BLOCKADE_CITY` with `phase=START` / `END`; with `startKnown=0` only `END`, the end-time capture the old `cities=` also held
    - `GAME_RECORD_CONTROL_HANDOFF_CITY_ASSIGNMENT specialists=SPECIALIST:before>after`: `GAME_RECORD_CONTROL_HANDOFF_SPECIALIST`; `specialistChangeCount=`
  - Not changed: `SESSION_SETTINGS`' `values=KEY=old>new`, built in Python, which the check cannot see; and `AI_UPGRADE_SKIP`'s rows for unit types without any upgrade.

### Revision 221 - SAS practical 6926

- **Date:** 2026-11-30
- **Git commit:** `f54e9dc5d16ae7ddd1430fac0616c255d95755b3`
- **Functional:** Yes
- **Change:** each of the eight advisors in the tab registry writes a `GAME_RECORD_SCREEN_ACTION` row with `action=TAB_SHOWN` when it shows a tab, on opening and on a tab change but not on a redraw, and every screen action row gains `tab=`, the tab's key in [`CvScreenEnums.ADVISOR_TABS`](/Assets/Python/Screens/CvScreenEnums.py), such as `tab=GLANCE`, and `-` on every other row ([KI#1110](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110)).
  - The record had only `SHOW_REQUEST` rows, which say which advisor a request opened, not the tab it then showed, such as the tab last shown on reopening, and no row at all for a tab change; `primary=`'s number alone also meant another tab once tabs were reordered, as revision 220 did for the Foreign advisors.
  - The advisors are Domestic, Policy, Foreign Diplomacy, Foreign Trade, Military, World, Info and Victory, each through `SASGameRecordActions.logTabShown`, pre-gated like the other screen actions; `primary=` holds the page and `screen=` the advisor's usual token.
  - The BUG Military and Customizable Domestic advisors, which SAS does not support (root README's [Not supported in AdvCiv-SAS](/README.md#not-supported-in-advciv-sas)), keep their `SHOW_REQUEST` rows and write no `TAB_SHOWN`; so does the Tech Chooser (F6), which has no footer tabs and so no registry entry.
  - The Military Advisor's tab change by the Great General bar goes through the same page change as its footer, so it writes its row too; the Victory screen's page numbers now come from the registry, as the row reads the key at that position.
  - `CyGame.logSASGameRecordScreenAction` takes the tab as a fifth argument, so the Python needs the matching DLL.

### Revision 220 - SAS practical 6925

- **Date:** 2026-11-30
- **Git commit:** `5b31472ebb36ec88cd472dce37bf17081e41cb7f`
- **Functional:** Yes
- **Change:** `GAME_RECORD_SCREEN_ACTION`'s `primary=` for the Foreign Trade (F4) and Foreign Diplomacy (F3) advisors is now the page among that advisor's own tabs in [`CvScreenEnums.ADVISOR_TABS`](/Assets/Python/Screens/CvScreenEnums.py), 0 to 3 for each, as each advisor now counts its own pages ([KI#1110](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110)).
  - It had been one numbering across both, BUG's order with SAS's tabs added: Bonuses 0, Techs 1, Relations 2, Treaties 3, Details 4, Glance 5, Cities 6, Espionage 7; now F4 is Treaties 0, Bonuses 1, Techs 2, Cities 3, and F3 Relations 0, Glance 1, Details 2, Espionage 3, with -1 still the page last shown, so a revision 219 row and a 220 row with the same number can name different tabs.
  - A footer tab click no longer writes a `SHOW_REQUEST` row: it went through the DLL to `showForeignAdvisorScreen`, which logged it, and the advisors now handle their own tab clicks, as the other advisors do, whose tab changes the record has never had.
  - Openings by other screens and the Espionage shortcut now go through `showForeignAdvisorTab`, which logs the advisor's own screen token with the page.

### Revision 219 - SAS practical 6921

- **Date:** 2026-11-30
- **Git commit:** `c72fab2492a0d44e0a79765ebfad8d5ffecc9c30`
- **Functional:** Yes
- **Change:** From an SGR gap audit Codex (GPT-6.2-Sol) ran at the user's request during the SASPilot collector work (KI#1114), on what the saspilot branch made reachable and beyond, reviewed by it after, what the game holds that the record missed or gave from the wrong view:
  - `GAME_RECORD_KNOWN_AREA` and `GAME_RECORD_KNOWN_AREA_TYPES` count the revealed plots' improvements and routes as the team last saw them (`getRevealedImprovementType`, `getRevealedRouteType`), the plot state the game keeps per team: the revealed pass had read the live map, so a road built out of sight counted as known.
    - Features, nature and current yields and worked plots, which the game keeps no per-team copy of, stay the world as it is on revealed plots; their visible pass and the other callers are unchanged.
  - `GAME_RECORD_ESPIONAGE_TEAM` adds `ourCounterespionageTurns` and `theirCounterespionageTurns`, the turns left in each direction, so coverage shows between missions too.
  - New `GAME_RECORD_VICTORY_PROJECT`, one row per team, project victory and project beside `VICTORY_PROGRESS`'s packed `projectParts`: built, minimum, maximum, how many the team is making (`getProjectMaking`), its tech and whether known, and the team prerequisites it still lacks (`getProjectsNeeded`; a worldwide prerequisite is not checked), at level 2, as `TEAM_PROJECTS` is, so a team held back by the Apollo Program reads apart from one building parts.
  - New `GAME_RECORD_CITY_TRADE_ROUTE`, one row per trade route beside `CITY_TRADE_PARTNERS`'s packed list: partner, foreign, `profitTimes100` to rank them and `commerce`, the route's quote alone: the city applies its trade modifier once to the sum of whole profits, so the rows' commerce can round apart from its credited total.
  - New `GAME_RECORD_CITY_CORPORATION`, one row per corporation in a city: active, headquarters, its yields and commerce there, and `hoverMaintenanceTimes100`, its maintenance as the corporation hover shows it (`calculateShownCorporationMaintenanceTimes100`), scaled by the city's modifier and inflation, so not to be summed into the city's own maintenance, and 0 while the corporation is inactive, as the hover shows none then.
  - [`compare_sasgamerecord_runs.py`](/LLM_Helpers/README.md#compare_sasgamerecord_runspy) was added to measure this revision against the one before on the same save; its [example](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/sasgamerecord_runs_compared.txt) is the victory leg below.
    - On Asoka's Huge Pangaea game, with Debug-opt DLLs built from the recorder code before and after this change, both run with `SAS_SGR_REVISION` at the new revision, 219, T200 to T301 grew the log from 27.97 to 28.88 MB (+3.24%, 76,026 to 80,876 rows), and T301 to the victory at T420 from 27.83 to 29.02 MB (+4.28%, 75,615 to 82,385 rows).
    - Autoplay took 226.7 and 226.1 s, then 280.4 and 279.0 s: under 0.6% apart, from one run of each.
    - Both legs kept all their RNG and CORE state checkpoints identical (112 and 129), so the new rows left the tracked game state unchanged at every checkpoint.
  - The audit also proposed a row for the work Workers leave undone, each plot's cached best build and its value (`AI_getBestBuild`); it needs its own sampling, as it is per plot, and is not part of this revision.

### Revision 218 - SAS practical 6904

- **Date:** 2026-12-06
- **Git commit:** `bfd2388a35acd1a00cfb070b59389291332d5f22`
- **Functional:** Yes (two new fields)
- **Change:** `GAME_RECORD_PLAYER_SETUP` adds `unitUpgradePercent`, read from the player's own handicap, and `aiUnitUpgradePercent`, read from the game's handicap, which `CvUnit::upgradePrice` applies on top while the player is AI-controlled; `GAME_RECORD_UNIT_UPGRADED` rows held the prices paid, but not the percents behind them ([KI#962.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-962.2)).

### Revision 217 - SAS practical 6888

- **Date:** 2026-11-27
- **Git commit:** `f4cd91a202718d42ca645615d78509259bd817dc`
- **Functional:** No (the same value, read from another file)
- **Change:** `SAS_SGR_BUG_STRING_VALS_ON` moved from `GlobalDefines_advciv_sas.xml` to [`SASSessionTunables.py`](/Assets/Python/SASSessionTunables.py), with the other settings only Python reads, so `SASGameRecordConfig` reads `SASSessionTunables.SAS_SGR_BUG_STRING_VALS_ON` instead of `getDefineINT`, and `sas_game_record_log.py` checks its shipped value there ([KI#128.11](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128.11)).

### Revision 216 - SAS practical 6882

- **Date:** 2026-11-26
- **Git commit:** `8f217d9b3d85cadffd90d622d0974875cf298c13`
- **Functional:** No (the same goody outcome fields; which units spawn changed in gameplay, not in the recorder)
- **Change:** `CvPlayer::receiveGoody` skips a hostile hut's Barbarian when `initUnit` returns NULL before the SGR outcome and spawn rows, rather than testing `pBarbarian != NULL` inside the outcome push, and no longer counts that skipped unit; the hut's units now go only onto plots they can enter ([KI#1076.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1076.2)).

### Revision 215 - SAS practical 6874

- **Date:** 2026-11-26
- **Git commit:** `d7503a4c603220e8d4f76af85ada18dff4af7816`
- **Functional:** No (the same two values are read through a cache)
- **Change:** `SASGameRecordSettings._collectConfiguredFiles` reads `SAS_SGR_INI_PRIVATE_VALS_ON` and `SAS_SGR_INI_NETWORK_VALS_ON` through `SASCurrentDefines` instead of `gc.getDefineINT`, as every Python read by name now goes through a cache or states why not ([KI#128.9](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128.9)).

### Revision 214 - SAS practical 6868

- **Date:** 2026-11-26
- **Git commit:** `1aa37f32ee1cea1e5a48f6f6bb861bf9a6d64b5d`
- **Functional:** Yes
- **Change:** A master, `SAS_SGR_LOG_ON`, decides whether a record is written; `SAS_SGR_LOG` keeps its name as the detail level, 1 to 3, with 0 recording nothing.
  - Until now `SAS_SGR_LOG` was master and level at once, clamped to 0..3 with `0` meaning off. A master other than 0 or 1, or a level outside 0 to 3, shows an XML error box once per DLL process and leaves the recorder off, rather than being clamped.
  - Python's `SASGameRecordConfig` and BUG's `DiplomacyUtil` read the DLL's effective level through the new `CyGame.getSASGameRecordLogLevel()`, instead of each caching `SAS_SGR_LOG`; `logSASGameRecord` reads the cached level inline instead of its own first-use copy.
  - `GAME_RECORD_LOG_SETTINGS` adds `SAS_SGR_LOG_ON=1` before `SAS_SGR_LOG`. Both ship at `0`, as BBAI's master and categories do, and development values are 1 and 3, in [`define_values.py`](/LLM_Helpers/README.md#define_valuespy).
  - Why: the record began with a single define (SAS practical 6022), whose comment noted that it had no separate master switch, as it had only one log-level define. BBAI, inherited with many category knobs, had a master above them from the start, which made sense there.
    - When SGR151 (practical 6636) added the action-trace switch (now `SAS_SGR_ACTION_TRACE_ON`), the comment was reworded rather than a master added, as other subject switches such as performance metrics (practical 6104) had been before: subject switches "can suppress selected expensive/noisy families without becoming separate recorder masters". The record kept growing under that one define.
    - During the SASLiveDefineOverrides work (KI#128.5), the user raised it again: one define mixed whether a record exists with how detailed it is, and a later split of SGR into families like BBAI's categories would want a parent switch.
    - A master did not make the level live: Codex's review (GPT-6.2-Sol) found that raising it mid-record skips rows written only when the record starts, and lowering it leaves RNG tracking and tracked wars inconsistent, so the level stays fixed per record.
    - Codex had also advised rejecting level 0 under an armed master; tested in game, its error box struck the user as overreacting, as 0 simply means no record, like BBAI's categories at 0 under their master. The box was still showing after OK was pressed, so it is now shown once per DLL process; a second load of the defines at startup is the suspected cause, not traced.
  - Tested: in game with a Debug-opt DLL, master 1 and level 3 wrote a record whose `GAME_RECORD_LOG_SETTINGS` starts `SAS_SGR_LOG_ON=1 SAS_SGR_LOG=3`, with Python's session-settings rows present; master 1 and level 0 wrote no record and showed no box. Not tested: the box since its once-per-process guard.
    - With the shipped Release DLL (2026-11-26): master 0 wrote no record, and master 1 at level 3 wrote one whose settings row starts `SAS_SGR_LOG_ON=1 SAS_SGR_LOG=3`, with 43 Python session-settings rows; see KI#128.5.
  - Implemented with the help of Claude Code Opus 5.5 and Codex (GPT-6.2-Sol).

### Revision 213 - SAS practical 6865

- **Date:** 2026-11-25
- **Git commit:** `fcf991e701c82be4078546c497010711f112435e`
- **Functional:** No (comments only)
- **Change:** Comments only, with no change to what is recorded: the diagnostic context row and the vassal rules row say why they read the inherited `LOG_MAP_STATS` and `VASSAL_REVOLT_*_LOSSES_FACTOR` defines by name, with a `ci_define_uncached:` comment, which [`cpp_define_reads_cached.py`](/.github/workflows/README.md#buildsourcecpp_define_reads_cachedpy) now asks of inherited defines too, and the vassal rules row's call is now on one line.

### Revision 212 - SAS practical 6863

- **Date:** 2026-11-25
- **Git commit:** `32083950c3ff7f30f982cc9b0d76aac8ca7a4fbd`
- **Functional:** No (CI checker and history only)
- **Change:** No change to what is recorded: `sas_revision_history.py`, the dedicated SASGameRecord history check, now requires each revision's new **Functional** line in the commit that adds the revision, and rejects a loose paragraph after an entry's Change text. This history was edited throughout, listed here so a later correction can find what changed:
  - Functional labels on every entry, 1 to 212; the `No` ones, each with its reason, are 5, 68, 90, 129, 135, 136, 138, 143, 147, 148, 156, 157, 159, 160, 163, 173, 174, 182, 196, 197, 201, 202, 203, 204, 205, 207, 210, 211 and 212.
  - Change texts detailed from each revision's commit diff and message: 1-71, 73, 101, 140, 158, 160, 188 and 202.
  - Facts corrected by that rereading: revision 3's Worker death context went to BBAI, not the record; revision 25's final score covers every civilization player ever alive; revision 33 added no wall-clock fields; revision 49 replaced the generic diplomacy-event row for six event kinds only; revision 66's overview sizes come from the bounded full preview.
  - Loose paragraphs after the Change list made child bullets, with no words changed: 80-81, 85-89, 91-95, 102-139 and 141-149; long bullets split at sentence boundaries in 94, 171 and 187.

### Revision 211 - SAS practical 6862

- **Date:** 2026-11-25
- **Git commit:** `4b7b04c214918e7313246fb83aa269495bf46187`
- **Functional:** No (comments only)
- **Change:** Comments only, with no change to what is recorded: the action-trace cache, the war AI settings row, the session settings snapshot and the text-map palette say why they read their defines by name, with a `ci_define_uncached:` comment, which the new [`cpp_define_reads_cached.py`](/.github/workflows/README.md#buildsourcecpp_define_reads_cachedpy) check asks of every SAS define read outside a static.

### Revision 210 - SAS practical 6838

- **Date:** 2026-11-22
- **Git commit:** `0f5ef710eabaf6332a47b9781ba13b236444b713`
- **Functional:** No (layout only)
- **Change:** Layout only, with no change to what is recorded:
  - `SASGameRecordSettings.py`'s two `_readIniValues(` calls and `SASGameRecordActions.py`'s two `_emitPythonPopupResponse(` calls are now written on one line each, as `python_multiline_calls.py` requires for runtime Python.
  - `CvScreensInterface.py`'s pre-gated `SASGameRecordActions.observeMapAnnotations` call for WorldBuilder landmarks now sits on its own line under its `isEnabled()` test, as Ruff's E701, promoted to a CI failure, requires.
  - Both came in draft commits of one branch meant to be squashed, so they share this revision: the second briefly bumped it to 211, folded back here, as main sees one change (2026-11-22). See KI#21.7 and [PR#50](https://github.com/wonderingabout/AdvCiv-SAS/pull/50), whose page keeps both branch commits.

### Revision 209 - SAS practical 6829

- **Date:** 2026-11-20
- **Git commit:** `ec029819d92529c2b4f445d7768eb8ca36d278fd`
- **Functional:** Yes
- **Change:** Adds `GAME_RECORD_TOP_CIVS` and `GAME_RECORD_TOP_CIVS_RANK` (level 1): each Greatest Civilizations ranking, with whether the screen showed, how many ranks it listed and the viewer did not know, then one row per alive player with its rank, value, team, civilization and leader types, and whether it was listed and known.
  - `CvTopCivs.py` pre-gates and calls `SASGameRecordActions.logTopCivs`, which writes them through `CyGame.logSASGameRecordTopCivs` and `logSASGameRecordTopCivsRank`.
  - Made on 2026-11-19 on the SASPilot branch, where it shared that branch's revision 209; ported to main on its own.

### Revision 208 - SAS practical 6824

- **Date:** 2026-11-19
- **Git commit:** `a2738348bb0e55f8cdfb20b74702ab197a1763b9`
- **Functional:** Yes
- **Change:** The AdvCiv 1.14 merge widens the religion and corporation city counts. `GAME_RECORD_SAVE_COMPONENT_FORMATS` now reports the matching AdvCiv writer flag `CvPlayer=23`.
  - The Advanced Start target lookup that SGR rows and the saved World Changes history each kept a copy of now lives once in `CvGameCoreUtils`, and SGR's hand-written XML bounds checks use AdvCiv's `checkEnumBounds`; rows are unchanged.

### Revision 207 - SAS practical 6786

- **Date:** 2026-11-19
- **Git commit:** `d6860ced99309307239ee2a2c0b3a150d026bb36`
- **Functional:** No (shipped defaults moved to a tooling module)
- **Change:** Moved the shipped SASGameRecord defaults that the recorder check requires into `LLM_Helpers/diagnostics/define_values.py`, which `toggle_dev_diagnostics.py` also reads, so `off` restores the same values CI accepts. The recorder and its shipped values are unchanged.

### Revision 206 - SAS practical 6785

- **Date:** 2026-11-19
- **Git commit:** `897990198d0d9cc6a3a73a6a667404e09e259133`
- **Functional:** Yes
- **Change:** Read the persisted WorldBuilder and Advanced Start history directly from the current layout after removing the pre-28 load gate. The writer still reports `CvGame=28`, and loaded flags remain available to SASGameRecord. See [KI#46.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-46.2).

### Revision 205 - SAS practical 6784

- **Date:** 2026-11-19
- **Git commit:** `fa2393c93c4934b05bb2d64b28c42227d714d4db`
- **Functional:** No (comment only)
- **Change:** Added a retroactive [KI#1098.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1098.2) comment above the surviving `CvInfo_Symbol.h` include, noting that SAS had included it twice until 989eb50ce merged the two directives, so this earlier duplicate can be traced from the source like the duplicate includes KI#1098.2 removed elsewhere.

### Revision 204 - SAS practical 6776

- **Date:** 2026-11-18
- **Git commit:** `024cdb4ffa22c564ed2d303bc5468356b64be0e9`
- **Functional:** No (CI checker only)
- **Change:** No change to the record: the revision check now judges a merge commit against the parent with the higher revision, for its number and for whether it changes the recorder. Merging main into the SASPilot branch on 2026-11-17 had failed as a jump from 202 to 204, as both had used 202 meanwhile.

### Revision 203 - SAS practical 6772

- **Date:** 2026-11-17
- **Git commit:** `1d6a223865cbe2c13e008f9fd6c30f1dc7823f02`
- **Functional:** No (CI checker only)
- **Change:** No change to the record: the revision check now ignores line-ending-only changes (`git diff --ignore-cr-at-eol`). The line-ending conversion restaged three GlobalDefines files whose `GAME_RECORD` lines then counted as changed, so GitHub failed that commit for lacking this bump. See KI#1097.

### Revision 202 - SAS practical 6756

- **Date:** 2026-11-16
- **Git commit:** `e183db41cc6ef826a123ae03fed580e3d097694b`
- **Functional:** No (CI exemption notes only)
- **Change:** No change to the record: `SASGameRecordSettings.py` gained two `sas-ci-string-compare-exemption` notes, above its `option.getType() == "string"` and `"color"` comparisons with BUG's option types, which `string_label_compares.py` requires.

### Revision 201 - SAS practical 6749

- **Date:** 2026-11-12
- **Git commit:** `8c043c71e378ee2d59d7375fff3d0fcc7687d45f`
- **Functional:** No (new external reader only)
- **Change:** A new reader of the record: `map_preview_dds.py` takes the map's plot grid from this client's `GAME_RECORD_GAME_SETTINGS` row (`map=WxH`) to give each Simple Game preview the map's shape. The record's own output is unchanged.
  - Like `compare_sasgamerecord_rng.py`, it now depends on that row, so a change to its `map` field should also check this tool. See KI#1082.
  - The commit first shipped without this bump: the local CI run passed, as the revision check judges commits and the change was not committed yet, while GitHub failed it. `ci_report.py` now judges the staged candidate as a temporary commit, so such a gap shows before the commit.

### Revision 200 - SAS practical 6747

- **Date:** 2026-11-11
- **Git commit:** `ee2d695f21f9064338e2cc4fdfffadfa4071c5e7`
- **Functional:** Yes
- **Change:** List the other Civ4 clients open when a record starts, so a record from a parallel run shows which clients ran beside it.
  - At system-context level 2 (the default), each session start adds one `GAME_RECORD_PEER_CLIENTS` row with `scanAvailable`, `peerClients` and the record's own `processId`/`processStartUtc`, then one `GAME_RECORD_PEER_CLIENT` row per other `Civ4BeyondSword.exe` process with `peerProcessId` and `peerProcessStartUtc`.
  - The scan runs once per session start, not every turn. A client started later is not added to an earlier client's record, and its own record lists the earlier one only if that one is still open at its session-start scan, so the two records together show what overlapped at those moments.
  - The process list cannot tell which mod a client runs. An incomplete scan reports `scanAvailable=0` with `peerClients=-1` rather than a false zero, and a client whose start time cannot be read, or that exited and whose ID Windows reused before the read, reports `unknown_time`.
  - Only process IDs and start times are logged, the same identity the record already gives its own process, so the rows follow the default level rather than the `SAS_SGR_PROCESS_CONTEXT_ON` opt-in. See KI#1081.
  - The trade-denial formatter moved from SGR to `CvGameCoreUtils` as `getSASDenialType`, since denial reasons are game vocabulary that BBAI trade rows can share; its output, including the explicit `NO_DENIAL` token, is unchanged.

### Revision 199 - SAS practical 6746

- **Date:** 2026-11-11
- **Git commit:** `5ff32ab18353af4a4ed28081bab25b422410829b`
- **Functional:** Yes
- **Change:** Identify the Civ4 client that wrote each SGR file, and record the unattended autoplay request in the INI settings snapshot.
  - Timestamped SGR and BBAI file names add the process ID after the timestamp, e.g. `SASGameRecord_20261110T165714Z_26088_load1.log`. Two clients launched together on the same Windows computer started in the same millisecond and opened their SGR logs in the same second, so under the old names they would have shared one file.
    - In network games the ID replaces the active player's seat number; fixed-name logs keep the seat number.
  - The session identity rows (`GAME_RECORD_NEW_GAME_INITIALIZING`, `GAME_RECORD_SAVE_LOADED` and the other session-start rows) add `processId` and `processStartUtc` after `processUtc`; BBAI's matching rows add the same fields. `processUtc` is the DLL-load time, so two clients started together could not be told apart by it.
  - [`run_autoplay.py`](/LLM_Helpers/README.md#run_autoplaypy) launches Civ4 with a per-run `ini=` file whose `[SASAutoplay]` section holds `Turns`, `DebugMode` and `RunId`. `GAME_RECORD_SESSION_SETTINGS` already listed these keys, but as `<UNCLASSIFIED>` without values; they are now direct keys, for example `SASAutoplay.Turns=40;SASAutoplay.DebugMode=1;SASAutoplay.RunId=20261110T161958Z_21136`.
  - On 2026-11-10, two clients launched together on the same Windows computer wrote two SGR files that neither file header could tell apart, since SGR headers carry no process ID. The runner now picks the file whose header names its process ID, or whose snapshot names its `RunId` when the DLL predates these fields.

### Revision 198 - SAS practical 6745

- **Date:** 2026-11-11
- **Git commit:** `700d714f6905bba2134a47968550162f63beaee0`
- **Functional:** Yes
- **Change:** Add privacy-bounded typed-player-chat observations at the active player's native message archive rather than the text-only Python chat event.
  - `GAME_RECORD_PLAYER_CHAT` records archive/sender IDs and teams, the raw/decoded `ChatTargetTypes`, message turn/shown state and the exact archive-insertion boundary at level 2+ action trace.
  - Before any row is written, the recorder requires a valid player sender plus an explicit ALL target, same-team membership for TEAM, or sender/direct-recipient membership for a nonnegative player target; `NO_CHATTARGET` and unknown values are skipped rather than guessed.
  - The three chat text switches (`SAS_SGR_CHAT_ALL_TEXT_ON`, `SAS_SGR_CHAT_TEAM_TEXT_ON`, `SAS_SGR_CHAT_DIRECT_TEXT_ON`) default to `0`, so SGR withholds the body as `text=-`. Set a channel to `1` to capture its quoted and escaped text independently. Player names are not added as metadata.
  - The observer is limited to `MESSAGE_TYPE_CHAT`; system notices, diplomacy text and voice chat use separate paths. Each qualifying archive insertion remains a row so the first multiplayer test can establish whether Civ4 locally echoes and later re-inserts a sent line instead of hiding that behavior with heuristic deduplication.
  - In the 2026-11-10 single-player test of the original shared text switch, the default withheld the body and opt-in captured it. The user confirmed the chat line remained visible after save/reload.
  - In the two-client Steam LAN test on the same Windows computer, both logs recorded one row per message for all-chat, team chat and direct messages in both directions. The two humans shared a team. An unrelated third client was not tested.
  - Both clients advanced to turn 1. The two SGR files both recorded Moscow and Cuzco being founded and both players’ synchronized production and research choices. Native popup responses and the accepted `FORCE_END_TURN` request appeared in the acting player’s file only. See the [LAN walkthrough](/_1_AdvCiv-SAS/Docs/README_Multiple_Instances.md#check-the-player-records).
  - A later LAN run with all three text switches off recorded two all-chat messages and two direct messages in each client's file. All four rows in each file had `content=WITHHELD text=-`. In a separate LAN match with Second hosting and both players on the same team, each client recorded both Team messages as `content=WITHHELD text=-`.
  - Civ4 serializes the existing message archive and restores it directly. SGR observes fresh insertions, so loading the archive does not duplicate old chat rows in the new record.

### Revision 197 - SAS practical 6744

- **Date:** 2026-11-10
- **Git commit:** `f926c7ab5f988920d872076656a2613b7d75ba41`
- **Functional:** No (shared formatter, same output)
- **Change:** Reuse the shared missing-value formatter for diagnostic lists and text fields that already treated an empty value as missing.
  - This preserves the existing output, including NULL-only defaults and pointer checks that protect unit and plot lookups.
  - Use the shared XML formatter for optional deal-cancellation denials. Trade-market observations still use `NO_DENIAL` for a completed query that returned no denial.
  - The revision check now requires a commit that bumps the SGR or Runtime revision to name it in its title, such as `(SGR197, Runtime17)`; this commit was first made without them. It is listed because this history counts its own checker as an SGR change, unlike the Runtime history, which notes it only as context under Runtime17.

### Revision 196 - SAS practical 6743

- **Date:** 2026-11-10
- **Git commit:** `3d6f100d1e59c2f3ccf6255b30b5abe8d6f25de1`
- **Functional:** No (helpers moved, same rows)
- **Change:** Move the SASGameRecord helpers out of the flat `LLM_Helpers/` folder into `LLM_Helpers/diagnostics/`, with the other helpers grouped by job; recorded rows are unchanged.
  - `compare_sasgamerecord_rng.py` finds the repository by walking up to the `LLM_Helpers` folder instead of a fixed parent depth; `audit_first_city_scouting.py` became `summarize_first_city_scouting.py`.
  - The revision check keeps the old helper and packager paths beside the new ones, and no longer counts a rename with unchanged content as a recorder change.

### Revision 195 - SAS practical 6742

- **Date:** 2026-11-10
- **Git commit:** `bc6c154588c2662555f2e56e954e057db7a3bdb3`
- **Functional:** Yes
- **Change:** Record the soundtrack value returned by the game DLL so a game record can identify its background-music context without treating selection as confirmed playback.
  - In an open level-2+ record, `GAME_RECORD_SOUNDTRACK_SELECTION` records era selector returns with active player, current/previous era, selected/previous soundtrack IDs, the loaded XML audio-script name and whether the branch was the only track, first track of a new era, random non-repeat choice or no-alternative repeat.
  - The row is written after the existing choice. Random selections reuse that result and make no additional `ASyncRand` draw.
  - Victory/defeat soundtrack overrides use the same row with `source=GAMESTATE_OVERRIDE`; identical persistent override returns are change-deduplicated so an EXE polling detail cannot flood the record.
  - `stage=DLL_RETURN` means the DLL returned that soundtrack to the EXE. Playback is a separate step handled by the EXE. Existing audio-profile settings separately record mute/volume and whether a custom-music path is configured, including later Options changes.
  - Only XML audio-script IDs such as `AS2D_...` are recorded. These hooks never inspect or record custom-music paths/files; opening-menu music uses the separate `CvMainMenuInfo::getSoundtrack` path outside the in-game selector and is not added to SASGameRecord.

### Revision 194 - SAS practical 6741

- **Date:** 2026-11-09
- **Git commit:** `cc04dd838e2638c43255a9262f475ebaa345e1d4`
- **Functional:** Yes
- **Change:** Make human/AI controller handoffs explainable at the point where they can change a deterministic replay, without turning ordinary turns into a new recurring trace.
  - KI#203.2's sliced replay matched the uninterrupted run through T49 and consumed the same cumulative synchronized RNG through T50, but state changed after `AUTOPLAY_END` and the RNG stream diverged on T51; the old boundary located the window without separating the autoplay request, actual controller transition, deferred human-side lifecycle work and later return to AI control.
  - Level 3 now brackets the actual `setHumanDisabled` transition with `CONTROL_HANDOFF_BEFORE/AFTER` checkpoints and `GAME_RECORD_CONTROL_HANDOFF`, preserving the real controller state rather than inferring it from an autoplay button/request. This hook covers effective controller changes through `setHumanDisabled`, including AI Auto Play.
  - A TO_HUMAN handoff can expose a dirty automated city to the human-only deferred assignment pass later in the same update slice. `GAME_RECORD_CONTROL_HANDOFF_CITY_ASSIGNMENT` records only cities that actually enter that pass, including unchanged results, exact added/removed worked plots, specialist-count changes and worked yields before/after.
  - The first real player-turn activation after TO_HUMAN is bracketed separately so synchronized RNG/state changes during turn initialization can be distinguished from the later restart request. Its row records the controller state at activation. That identifies a window to inspect for skipped AI-only work.
  - Returning TO_AI already repairs groups whose head has fewer impassable capabilities than a member. `GAME_RECORD_CONTROL_HANDOFF_GROUP_SPLIT` records only actual repairs, with the triggering unit and both resulting groups; ordinary grouping remains uninstrumented.
  - Level-3 state fingerprints now include `isHumanDisabled`, city assignment-dirty state, cached AI victory weights and unit-class extra-cost caches. These are small future-consequential values that can differ while visible city/unit state still appears identical.
  - All added causal rows/checkpoints are rare level-3 observations, reuse existing state and perform no pathfinding, AI valuation or RNG draws. Lower recorder levels skip the snapshots and detailed logging.

### Revision 193 - SAS practical 6738

- **Date:** 2026-11-09
- **Git commit:** `2126df30a1f2795369c2c53d4d34a32f1e3abc4a`
- **Functional:** Yes
- **Change:** Record native city and unit requests at dispatch so they can be compared with the subsequent game outcomes.
  - The coverage audit drew on [CIVAI](https://github.com/noreff/civai), whose player bridge distinguishes submitted commands from resulting state. Direct Python city mutations illustrate why a native dispatch record cannot identify every caller.
  - `GAME_RECORD_PLAYER_CITY_TASK` observes `CvNetDoTask` before `CvCity::doTask`, retaining the native task ID/name, raw payload/modifier flags, city identity and direct typed target where the task itself defines one (player, emphasize, specialist, city plot, hurry or rally plot).
  - `GAME_RECORD_PLAYER_UNIT_MISSION`, `GAME_RECORD_PLAYER_UNIT_AUTO_MISSION`, `GAME_RECORD_PLAYER_UNIT_COMMAND` and `GAME_RECORD_PLAYER_UNIT_GROUP_COMMAND` record dispatch before the handlers run.
  - Unit dispatch rows retain unit/group/queue/automation context, raw payload/flags and direct XML/plot/unit targets where those payload meanings are fixed.
  - All five families are level-2 action-trace rows with `stage=COMMAND_DISPATCH source=NETWORK_MESSAGE`. The source identifies the dispatch path. The sender and whether the command succeeded remain unknown at this point.
  - Read dispatch alongside existing movement, promotion, upgrade, scrap, city and Worker records for the observed outcomes.
  - SGR and BBAI share the same XML type lookup and missing-value label. The shared mission lookup also checks the upper bound because native dispatch can receive an out-of-range ID.
  - Typed research and production command rows now carry the same `source=NETWORK_MESSAGE` provenance for a consistent submitted-intent layer. No pathfinding, can-do query, AI valuation, RNG, target scan or post-command success inference is added for recording.
  - The neighboring native-message audit keeps civic/religion/election/vote/colony/event/launch/war and commerce-result coverage in their existing popup/action/state observers rather than duplicating every `CvNet*` message. Future origin work should distinguish only caller origins that are actually established, preserving unknown instead of equating network dispatch with manual input.

### Revision 192 - SAS practical 6733

- **Date:** 2026-11-07
- **Git commit:** `6a392e9a3ee01df3fd7b39ca1b08946585fdf86d`
- **Functional:** Yes
- **Change:** Record the new Peat bonus and its finds when a Marsh is drained (see [KI#1078](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1078)).
  - `SAS_SGR_MAP_ASCII_BONUS_SYMBOLS` replaces `d` with `p` for `BONUS_PEAT`, placed after Camel's `a`; the remaining disabled Hit bonus, Hit Movies (`BONUS_MOVIES`), keeps `m` and comes last, matching the new BonusInfo order.
    - The bonus map needs one symbol per loaded BonusInfo in BonusInfo order, and `p` pairs with `P` for Pig, as `s` pairs with `S` for Silk and Silver.
  - `GAME_RECORD_WORKER_BUILDS_COMPLETED` gains `featureRemovalFinds`, the number of bonuses uncovered as that turn's completed builds removed a feature, as compact evidence of how often the AI's drains pay off. Each find also keeps its own resource change row, since the legend and resource rows enumerate bonuses dynamically.
  - A comment at `logSASGameRecordBonusChanged` explains that SGR records the bonus that appeared, not the chance behind it: like a Mine's `iDiscoverRand`, the chance is an XML rule that seldom changes, while the find itself is the useful fact.

### Revision 191 - SAS practical 6732

- **Date:** 2026-11-07
- **Git commit:** `15395ec778c8c79b23b48ad0aa090bdcd4206eff`
- **Functional:** Yes
- **Change:** Record the new Marsh feature and how much of its possible land it covers.
  - `SAS_SGR_MAP_ASCII_FEATURE_SYMBOLS` gains `m` for `FEATURE_MARSH`, appended after Fallout's `X` because the palette follows FeatureInfo order. The feature map needs one symbol per loaded FeatureInfo, and the palette count check fails loudly when one is missing; the legend and the existing composition rows enumerate features dynamically.
  - New `GAME_RECORD_LANDMASS_COVER` rows, one per landmass, terrain, plot type and feature present, featureless plots included, with `plots`, `percentOfLandmassX100`, `terrainPlotTypePlots` and `percentOfTerrainPlotTypeX100`; the composition legend names their denominators.
  - `GAME_RECORD_LANDMASS_COMPOSITION` gives terrain and feature shares of the whole landmass separately, so a feature's share of the land it can occur on could not be derived. On the first Pangaea with Marsh, the composition row gave Marsh 0.99% of land, but not its share of flat Grassland, which is what its placement rate targets.

### Revision 190 - SAS practical 6715

- **Date:** 2026-11-03
- **Git commit:** `200f260ba09fcb89e02ced33faa0f3282307dab6`
- **Functional:** Yes
- **Change:** AI upgrade rows are split into three fixed row types without losing information, because in a full level-3 autoplay record (2026-11-03), upgrade rows took 25.2 of 125.7 MB and 35,351 of their 39,452 rows were refusals. Every refusal repeated the pass-constant fields (6.3 MB) and nine always-empty selection fields (5.1 MB); all 35,351 had those nine fields empty.
  - `GAME_RECORD_AI_UPGRADE_PASS` is new: one row per player and upgrade pass with the pass-constant state (`focusWar`, `financialTrouble`, `startingGold`, `upgradeBudget`, `goldBefore`/`goldAfter`) and per-result counts over every evaluated unit, including interval-sampled refusals. It is written only when the pass logged a unit row.
  - `GAME_RECORD_AI_UPGRADE_SKIP` is new for the routine refusals (`NOT_READY`, `NO_BETTER_VALUE`, `ELIGIBILITY_BLOCKED`): unit identity, `result`, `pass`, `noDisband`, `maxUpgradePrice`, `ready`, `currentValue` and the evaluation counts. A refusal's gold is the pass row's `goldBefore` minus earlier `UPGRADED` rows in that pass.
  - `GAME_RECORD_AI_UPGRADE_DECISION` now covers only `UPGRADED`, `EXECUTION_REFUSED` and `MAX_PRICE_BLOCKED`, with its fields unchanged.
  - The same per-field check of `GAME_RECORD_AI_BUILDING_CHOICE`, `GAME_RECORD_AI_COMMERCE_DECISION` and `GAME_RECORD_AI_WORKER_TASK` found no comparable lossless saving, so they are unchanged.
    - They have only 1.3 to 2.1 rows per player and turn, each a real decision, so there is little shared state to move to a parent row.
    - Their mostly empty fields, such as `improvementFreeSpecialists` or `selectedFollowupBuild`, mean "none" for that building or task, so dropping them would lose information.

### Revision 189 - SAS practical 6713

- **Date:** 2026-11-03
- **Git commit:** `73d6eadd51d033b90d48a207b7bdf2d428e92de6`
- **Functional:** Yes
- **Change:** City names in `GAME_RECORD_AI_CONQUER_CITY_DECISION` (`city=`), `GAME_RECORD_AI_GREAT_PERSON_DECISION` (`slowCity=`, `tradeTargetCity=`) and `GAME_RECORD_AI_GREAT_GENERAL_DECISION` (`targetCity=`) are quoted through the recorder's shared quoting helper.
  - They were the only SGR fields writing a city name unquoted (`city=Emain Macha` in a T201 Huge run), which split the value into apparent fields.

### Revision 188 - SAS practical 6710

- **Date:** 2026-11-02
- **Git commit:** `f744218a4a39b687cd27837a16583ef4036fc31b`
- **Functional:** Yes
- **Change:** The BBAI profile emitted in SGR now has independent 1ST and 2PL Settler/Found categories; gameplay rows and scoring are unchanged:
  - `GAME_RECORD_DIAGNOSTIC_CONTEXT`'s `bbaiConfiguredLevels` and `bbaiEffectiveLevels` list `SETTLER_1ST`, `SETTLER_2PL`, `FOUND_1ST` and `FOUND_2PL` instead of `SETTLER` and `FOUND`, from the new `SAS_BBAI_*_1ST_LOG`/`_2PL_LOG` defines.
  - Shared paths follow the player's phase: 1ST while a non-Barbarian player has no city, otherwise 2PL.
  - `foundLaterCityFoodSupportAuditArmed` now requires `FOUND_2PL` at level 2.

### Revision 187 - SAS practical 6708

- **Date:** 2026-11-02
- **Git commit:** `d709f875c5e16c458325a771c36e50ff91ee7104`
- **Functional:** Yes
- **Change:** Extend first-capital evidence for the KI#144.6 scoring/scouting review while keeping detailed candidate tracing in BBAI.
  - Known-map and true-map first-capital founding rescoring now opt into the founder's actual yield-threshold traits, matching the live Settler evaluator; pregame starting-position normalization remains trait-neutral.
  - `GAME_RECORD_AI_FIRST_CITY_INFORMATION_PROBE` records selected weak-core information-only probes at level 2: requested target/waypoint, protected fallback and value, raw information value, selected direction strength/multiplier/adjusted information, limiting core quality/reference, added founding turns and the bounded information/founding windows.
  - It records the live selected operands rather than rerunning candidate scoring.
  - `GAME_RECORD_AI_SETTLER_FOG_SCOUT_STEP` now labels `averageBasis=KNOWN_WORKED_PLOTS` and receives the decision's actual known worked-plot averages. It no longer derives an average by dividing total found value by revealed BFC count, which mixed fixed/resource rewards into the fog comparison.
  - First-city scout-end records add `IMPROVED_GOOD_ENOUGH` for a search that stops after confirming a better Food-capable capital, distinguishing successful commitment from deadline/low-upside return.
  - Level-3 action tracing adds `GAME_RECORD_ACTION type=UNIT_MOVE` independently of BBAI. The row records requested and actual coordinates, movement points before/after charging, jump/goody/death context, control/automation state, whether the player had founded the first city, and the team's reveal-count delta during the move. It observes executed movement rather than inferring routes from AI candidate logs.
  - Movement reveal deltas use existing area reveal counters before/after the move call; they are team-wide deltas during that call and should not be interpreted as exact per-unit sight when grouped movement, goodies or other effects occur.
  - First-capital `GAME_RECORD_CITY_SITE_QUALITY` rows append `capacityBasis`, `capacityFullSlots` and `capacityRequiredSlots` from the same player-known rescore. `PARTIAL_WATER` identifies that rescore's actual capacity exception; it does not retrospectively prove which branch originally selected the site. Unreached checks remain `NOT_EVALUATED`; later-city rows omit these fields.
  - Detailed candidate/rejection, spatial/relative frontier and direction-sample internals remain BBAI diagnostics rather than being duplicated into SGR.
- **Validation:**
  - The final five SAS48 Release runs added about 0.11-0.16 MB of movement/probe rows per record: 3.0-4.5% of the verbose BBAI batch, versus 1.4% in the matched BBAI-disabled first map. Washington emitted two information-probe rows (803 bytes), including the new direction fields; detailed candidate diagnostics remained in BBAI.
  - Logging-only explanatory averages were moved behind their BBAI gate, while gameplay direction/scouting calculations remain active with logging disabled.
  - A subsequent Release replay verified Arena `capacityBasis=PARTIAL_WATER capacityFullSlots=11 capacityRequiredSlots=13` and Washington's selected direction fields.
  - Arena, Huge Korea and the first SAS48 map matched authoritative RNG/semantic CORE gameplay checkpoints with BBAI on and off. The closed SAS48 pair agrees through 14 gameplay checkpoints; its finalization contexts differ (loading another save at T0 versus exiting at T11).

### Revision 186 - SAS practical 6707

- **Date:** 2026-10-31
- **Git commit:** `01dff3ba9093518855bce05a04301efd93bdb6bf`
- **Functional:** Yes
- **Change:** Extend first-capital scouting telemetry alongside the KI#144.5 continuation review.
  - `GAME_RECORD_AI_FIRST_CITY_SCOUT_STEP` now separates raw geometric information from geometric overlap with another land explorer's queued, reachable known waypoint this turn, records whether the settle-now target came from the growth-core fallback, and preserves the selected step's path-relative founding-delay terms.
  - `settleNowFoundingTurns` counts delay from the current turn, including exhausted arrival; `candidateReturnPathTurns` is the raw next-turn path count.
  - `addedSettleDelayTurns` compares projected founding times. Away from the capital, the projection starts the return next turn; it can overprice a detour that could reuse current-turn movement. Unknown return routes are rejected once this delay policy applies.
  - The added fields are observations of the same live first-city decision; they do not rerun hidden LOS or RNG. Exact hidden-terrain LOS remains BBAI oracle-only, while SGR records the player-known marginal-information and delay evidence used by the chooser.

### Revision 185 - SAS practical 6705

- **Date:** 2026-10-30
- **Git commit:** `ef3e46878cded8c87c22acf409d7b6726d8a2225`
- **Functional:** Yes
- **Change:** Add compact level-2 loaded plot-yield rule context once per new/load SGR session, so recorded plot outcomes can be interpreted against the rules that produced them without hardcoding the current XML or recomputing plot yields.
  - `GAME_RECORD_PLOT_YIELD_RULES` records loaded Define values; structured terrain/feature rows retain their actual river/hill vectors under neutral field names. The record does not emit a hand-maintained copy of `CvPlot` evaluation semantics that could drift from the implementation.
  - Structured rows preserve the loaded yield, terrain, feature, bonus, route, improvement, technology, civic, trait and relevant building modifiers. Complete direct-type families are emitted deterministically; all-zero cross-product vectors are omitted and counted in the summary rather than expanding into an XML dump.
    - The summary explicitly names its complete row families; bonus definitions with zero base yields and all-zero modifier vectors are sparse. Within those declared sparse families, an omitted vector means zero, not unavailable data.
  - Initial player rows also preserve the effective cached ordinary/natural extra-yield thresholds actually consumed by `CvPlot`, so multiple/custom trait combinations do not have to be reconstructed from trait definitions alone. These are initial observations, not continuous tracking of later threshold edits.
  - The loaded-rule snapshot does not include a sparse baseline of custom per-plot extra yields already present in a save/scenario. Later yield-change rows cannot establish that initial component, so rule rows and observed total yields alone do not provide an exhaustive per-tile reconstruction.
  - Collection is setup-only and uses already-loaded XML/define/player state. It does not scan plots, call `calculateYield`/`calculateNatureYield`, repeat AI evaluation or RNG, or claim to be an on-demand component breakdown for a particular tile; existing plot state/change rows remain the factual outcomes.
  - Loaded values are observed directly; the corresponding evaluation algorithm remains identified by existing DLL/source provenance. A complete per-tile explanation would need evidence from the real calculation, not a second independently maintained yield algorithm.
  - A broader pre-commit metadata review also removes unconditional `threshold=0` from conquer-city decisions: early decisions and Barbarian percentage rolls do not use the ordinary sign test. The geography legend names its actual `calculateNatureYield(..., NO_TEAM)` source rather than an incomplete contributor list.
  - Vassal setup and periodic rows read a shared native land-floor accessor, also used by revolt tests and initial vassal power, replacing the recorder's independent `10` literal without changing gameplay. Loaded threshold values remain; fixed algorithm-description flags are removed.
  - Remove four enabled-state assertions after checking their caller gates; they did not establish pre-gating. Retain actual data/effect invariants, including the state-checkpoint assertion that fingerprint computation leaves authoritative RNG seeds unchanged.
- **Validation:** Debug-opt loaded-save replay through completed turn 200 emitted 175 rule/player-threshold rows (29,056 bytes), with matching summary counts and no writer failures/drops or PythonErr output. All 204 checkpoint pairs match the SGR184 control's authoritative RNG state/streams and state fingerprints; call-site fingerprints differ after source edits.

### Revision 184 - SAS practical 6704

- **Date:** 2026-10-30
- **Git commit:** `35445945080382d2d0007f39b142944dc3f52bb9`
- **Functional:** Yes
- **Change:** Add compact level-2 AI upgrade/scrap/preservation reasoning without repeating synchronized RNG, upgrade scoring or generic scrap eligibility queries.
  - `GAME_RECORD_AI_UPGRADE_DECISION` observes the real `AI_upgrade` chooser. Successful selections and candidates blocked by the actual remaining-price cap are event rows; ordinary `NOT_READY`, `NO_BETTER_VALUE` and `ELIGIBILITY_BLOCKED` retention outcomes are sampled on the existing SGR interval.
  - The five inherited upgrade passes, focus-war/financial state, starting/current Gold, budget/spend/cap and chooser counts come from the live call. Candidate value, `canUpgrade`, price and synchronized randomization are each evaluated only where gameplay already evaluates them; the recorder never reruns the randomized chooser.
  - `GAME_RECORD_AI_SCRAP_DECISION` is emitted only from reviewed disposal contexts. Routine eligibility reports the exact short-circuit preservation reason already returned by `canScrap`; caller-vetted forced retirement and mandatory capitulation disarm are identified separately. Generic `canScrap()` queries remain silent and therefore do not masquerade as disposal attempts.
    - The separate `AI_scrapSettlerWithNoValidSite` cleanup still calls `scrapInternal` directly: its realized `UNIT_SCRAPPED` action remains recorded, without a new upgrade/scrap-reason row. This is targeted context coverage rather than an explanation for every possible removal.
  - Financial-trouble and idle-Barbarian-Worker pre-screen vetoes retain their existing eligibility query and emit changed circumstances immediately, with stable repeats sampled on the normal interval, at most once per unchanged unit/context on a sampled turn. Existing `UNIT_UPGRADED`/`UNIT_SCRAPPED` action/flow evidence remains the realized outcome rather than being replaced by rationale rows.
  - Reuse the existing BBAI upgrade-pass names; generate scrap enums and their stringifiers from unit-owned catalogs, following the BuildingFocus pattern so their values and labels cannot drift.
    - Reason outputs and recorder calls are diagnostic-gated; gameplay eligibility/removal still runs when logging is off. The sampler rejects unchanged same-turn repeats before output-only economy queries, fixing the draft's repeated emission on interval turns.

### Revision 183 - SAS practical 6703

- **Date:** 2026-10-29
- **Git commit:** `abe2fb89aa4d779364521cf9048827d2de2ba1ff`
- **Functional:** Yes
- **Change:** Record a compact level-2 `GAME_RECORD_AI_WORKER_TASK` when a productive Worker/Work Boat helper chooses a job and issues its mission pushes, bridging periodic Worker state and aggregate realized Build-completion evidence.
  - The row captures the selected helper/source, concrete purpose, strategic target, serving city where one exists, optional related city for the original assignment/other route endpoint, selected Build/follow-up, target bonus and pre-task feature/improvement/route state, unit/group identity and whether the call came from AI control or human automation. Manually submitted orders do not masquerade as AI choices.
  - Selection and queue insertion remain distinct facts.
    - Each supported productive commit site arms a short-lived recorder context immediately before its native mission pushes. `CvSelectionGroup::insertAtEndMissionQueue` observes missions immediately after insertion, before `activateHeadMission` can execute or remove them synchronously.
    - `attemptedMissionPushes` counts actual `CvSelectionGroup::pushMission` entries before busy-group refusal; `insertedMissions` counts native insertions. This replaces the draft's hand-maintained 1/2/3 expected totals, which duplicated each caller's push recipe and could drift.
      - `missionCountStatus` reports `MATCHING_COUNTS`, `NO_PUSHES_OBSERVED`, `NONE_INSERTED`, `FEWER_INSERTIONS` or `MORE_INSERTIONS`. Both counters observe the same owner/group capture window, including synchronous nested activity; equal totals do not prove payload equality, a complete intended recipe or later completion.
    - First/last inserted mission payload and up to two inserted Build identities preserve important differences between the strategic target and the actual queued route/build, including `AI_betterPlotBuild` substitutions performed at the original gameplay evaluation point.
    - The capture is erased immediately after the accepted helper finishes and on recorder reset/roll. It has no decision ID, save state or later-lived mission identity; realized completions remain represented by the existing aggregate `GAME_RECORD_WORKER_BUILDS_COMPLETED` evidence; the task row does not claim that its specific selection completed.
  - Productive coverage is intentionally narrow: direct Phase-0 productive-feature short circuits, city/local/bonus/explicit-plot improvements, irrigation-chain selections, canal/airbase Builds, accepted city/bonus/network route plans and route-territory work.
    - Route-only bonus/plot fallbacks are recorded inside `AI_connectPlot` rather than again by their callers, avoiding nested duplicate summaries; sea Workers share the bonus-improvement boundary.
  - Idle, retreat, transport/airlift-only relocation and continuing-task observations are not duplicated into this family: existing Worker snapshots and generic mission evidence already cover those states without claiming a final Build choice that was never made.
  - All setup is pre-gated by cached SGR level, and fields reuse already-selected targets/builds and the actual inserted mission. No diagnostic-only pathfinding, candidate rescoring, RNG, Python callback, cache mutation or AI-policy change is introduced.

### Revision 182 - SAS practical 6702

- **Date:** 2026-10-29
- **Git commit:** `8f06c5384ac3131e06cd3360307eb48f8aaae9b8`
- **Functional:** No (CI checker only)
- **Change:** Correct revision classification when Runtime-owned native comments merely compare their implementation label to SASGameRecord's XML revision. Such a cross-reference does not change SGR, while actual SGR calls/literals in those files still qualify; shared gameplay-file comments retain the existing conservative policy. This updates the SGR-specific checker, with no emitted-row changes.

### Revision 181 - SAS practical 6701

- **Date:** 2026-10-29
- **Git commit:** `1abf88d433f31974203131db405e02a141e155aa`
- **Functional:** Yes
- **Change:** Add a compact level-2 `GAME_RECORD_AI_COMMERCE_DECISION` observation at the final non-Barbarian `AI_doCommerce` boundary so slider allocations retain chooser inputs that ordinary percentage/economy rows cannot reconstruct.
  - Fixed before/final Research, Culture, Gold and Espionage percentages separate applied changes from intent.
    - Every changed allocation is emitted as `observationReason=SLIDER_CHANGED`; unchanged decisions are sampled on the existing periodic SGR interval as `INTERVAL_UNCHANGED`. This avoids both ambiguous long-term silence and one wide row per unchanged AI player-turn.
    - Barbarians still emit no row because their chooser returns before evaluating commerce policy.
  - Gold context preserves the already-computed base reserve, trade-adjusted reserve, final reserve after any full-science burn-down decision, base/final planning horizon and Gold-reserve loop iterations. The burn-down affordability fields are `-1` when that branch never evaluated them.
  - Culture context reuses the live happiness ideal, Culture-2/3 stage bonus, average pressure, cap and initial target. Culture-2/3/4 and `cultureAvoidScience` are recorded only when those branch checks actually run.
  - Research burn-down context keeps the branch's actual `AI_avoidScience` result, full-science Gold rate, research turns and affordability when evaluated.
    - Preserve the existing evaluation points and short-circuits rather than hoisting queries for logging. `AI_avoidScience` checks the Research slider only for humans; `AI_doCommerce` expects a non-human player, so changing the slider here does not establish that this predicate changes.
  - Espionage remains coarse: preserve whether mission targeting ran, focus state, the cheap-tech-steal comparison result when evaluated, target rate before slider scaling, slider eligibility/target/cap, loop iterations and observed Gold/research-ratio stops. Selected rival details, per-rival targets, mission scores and rejected candidates remain in BBAI/source analysis.
  - Late avoid-science Gold redistribution records its actual evaluation, chosen Commerce target and loop count; the hurry-Gold reserve records whether a Gold-consuming hurry was available and which Commerce source it reduced. `goldPercentBeforeVerify` distinguishes the final mandatory `verifyGoldCommercePercent` correction from the preceding chooser intent.
  - Predicate fields use `-1` for **not evaluated**, not false; for example, `espionageCapAvoidScience=-1` when cheap stealing already satisfies the cap condition and its second operand is skipped.
    - Signed rates can legitimately equal `-1`: `goldBurnEvaluated` distinguishes an observed `goldBurnGoldRate=-1` from an unvisited burn-down branch.
    - Formatting stays in SASGameRecord; the caller captures live chooser values without repeating strategic evaluation, RNG or callbacks, or changing AI policy/save behavior.
  - Frequency is bounded to at most one row per non-Barbarian AI invocation at level 2+: every final slider change is recorded, while unchanged choices use the existing periodic snapshot interval. No recorder-local dedup/save state is needed, and intermediate setter/adjustment iterations never emit rows.

### Revision 180 - SAS practical 6700

- **Date:** 2026-10-29
- **Git commit:** `c14b9384549888e74db8a9f497d5e4ac05ef0121`
- **Functional:** Yes
- **Change:** Pilot explicit causal decision linkage on the existing doomed-city evacuation chain without introducing a global decision graph or new save state.
  - Existing structured-row `seq` is reused as the ID of each observed evacuation decision row; no redundant recorder-wide decision counter is added. IDs are local to one SGR session/file and are not gameplay identity or stable across runs.
  - `GAME_RECORD_AI_EVACUATION_CITY_DECISION` is the observed evacuation-episode root (`parentDecisionId=0`). Each `GAME_RECORD_AI_EVACUATION_UNIT_DECISION` receives its own `decisionId` and the current observed episode-root `parentDecisionId`, or explicitly reports `CITY_DECISION_UNOBSERVED` after load/other missing-origin boundaries.
    - The episode root can predate the unit decision by one or more turns while the city remains evacuating. Its attack/defense/threshold fields therefore describe the turn when the city entered `EVACUATING`; they are not a claim that those same values were the freshly recomputed inputs for a later-turn child decision.
  - `GAME_RECORD_AI_EVACUATION_RETREAT_RESULT` reuses the exact selected unit decision ID only when the same-turn/source unit-decision state matches. A retreat assignment candidate stores recorder-local source/mission-target and member-ID evidence; the actual queue insertion binds its mission identity before synchronous movement can start.
    - `RETREAT_MISSION_ISSUED` names the branch selected before the native queue push; the row alone is not an insertion-success receipt. A linked departure additionally requires observed insertion of that mission and verified movement; a refused/non-inserting push discards its unbound candidate.
  - `GAME_RECORD_AI_EVACUATION_DEPARTURE` reuses that unit decision ID only when turn, source city, bound mission identity and exact original member IDs still match. Otherwise IDs remain 0 and `linkStatus` reports the observed ambiguity (`ORIGIN_UNOBSERVED`, stale turn, source/mission mismatch or changed group membership) instead of forcing a false single parent.
    - The queued mission validates its planned waypoint; a verified departure can be an intermediate tile on the way there.
  - Decision IDs identify sequenced observations, not successful disk delivery. The shared writer can buffer or drop a submitted row; consumers must allow missing parents and consult writer-health evidence rather than infer complete history from sequence advancement.
  - Queue clear/deletion invalidates bound links, even for identical-destination replacements. A refused assignment loses its unbound candidate on return; source-city roots also validate founding/acquisition identity, not coordinates alone.
  - Link maps reset with the recorder/new-load session and are touched only from level-2-gated evacuation/mission lifecycle hooks. No AI scoring, RNG, pathfinding, gameplay cache or save-format behavior changes; later survival/capture/scrap remains separate factual history rather than being labelled a consequence the pilot did not directly observe.

### Revision 179 - SAS practical 6699

- **Date:** 2026-10-28
- **Git commit:** `8a4637497dd0b49df8111ef20409127796b78ddf`
- **Functional:** Yes
- **Change:** Add compact periodic military-trainability evidence for the civilization-specific full-combat land-unit scope used by the existing UWAI no-representative diagnostic.
  - `GAME_RECORD_MILITARY_TRAINABILITY` separates candidate catalog size, player-level `canTrain` eligibility, capital trainability and whether any owned city can actually train each player-eligible type.
    - `GAME_RECORD_MILITARY_TRAINABILITY_UNIT` supplies fixed fields for each player-eligible type, including capital presence/trainability and a first trainable city when one exists. Compact summary lists remain readable conveniences; consumers need not parse them.
    - Civilization replacements are resolved through the player's loaded civilization catalog. `cities` and `capitalCityId` keep no-city/no-capital states distinct from a city that simply has no trainable military type.
  - Player-level ineligibility is summarized into missing required technology, known `ObsoleteTech`, state-religion mismatch and other legality/limit counts. These are compact explanatory buckets, not a replacement for every `CvPlayer::canTrain` rule.
  - `GAME_RECORD_MILITARY_TRAINABILITY_GAP` is emitted only for a player-eligible military type that no owned city can train.
    - `explicitBonusRequirement` states whether the type actually has an AND/OR bonus requirement before the row reports required bonuses and whether the capital/any city satisfies them; the row also reports whether every city exposes an available upgrade.
    - Required OR bonuses also have `GAME_RECORD_MILITARY_TRAINABILITY_OR_BONUS` companion rows; the AND requirement already has its own scalar field.
    - Otherwise the restriction remains `CITY_PLOT_UPGRADE_OR_OTHER` rather than guessing a cause.
  - Work is caller-bounded to the existing level-2 periodic player snapshot. The recorder filters loaded civilization-specific full-combat land types through player legality; only survivors call `CvCity::canTrain`, stopping at the first trainable city. That search can visit every city; only gaps pay an additional resource/upgrade evidence scan.
    - No AI policy, RNG, pathfinding or save-format state changes.
  - If either cached Python training callback is enabled, emit `snapshotValid=0 unavailableReason=TRAIN_CALLBACKS_ENABLED` and skip the census. Callbacks can override native player rejection or modify state, so diagnostics must not execute them or report incomplete native checks as actual trainability; ordinary observations carry `snapshotValid=1`.
  - Existing bonus-detail and production-history rows remain authoritative companions. Production-choice schemas are unchanged; analysis can join the nearest preceding periodic trainability snapshot by player/turn instead of widening every high-frequency production row.

### Revision 178 - SAS practical 6698

- **Date:** 2026-10-28
- **Git commit:** `68bb44ca50ecdede7e42f0e7909f1e939be1686c`
- **Functional:** Yes
- **Change:** Add compact level-2 doomed-city evacuation evidence linking the city safety decision to unit selection, retreat outcomes and actual retreat-group departure without repeating BBAI's deep scans.
  - `GAME_RECORD_AI_EVACUATION_CITY_DECISION` fires only when a city newly enters `CITYSAFETY_EVACUATING`; it reuses the already-computed attacker/defender counts and local strength values, raw local attack/defense percentage, base/adjusted threshold, city value, population/capital and owner-city context. The percentage is the local city attack/defense estimate, not whole-civilization power.
  - `GAME_RECORD_AI_EVACUATION_UNIT_DECISION` records the existing all-land policy or legacy randomized selection result for each unit/group actually evaluated in that evacuating city, including the already-computed probability and selected flag.
  - `GAME_RECORD_AI_EVACUATION_RETREAT_RESULT` distinguishes `RETREAT_MISSION_ISSUED`, waiting, scorched-earth scrap selection, no-safe-city stay and no-city failure using the destination/path result already chosen by `AI_retreatToCity`; it does not rerun pathfinding or danger evaluation solely for recording.
  - `GAME_RECORD_AI_EVACUATION_DEPARTURE` runs after the existing group-movement stages and re-resolves the identity list gameplay already collected. It records `groupUnitsBefore` and `movedUnits` only when original members are observed on the requested next plot; zero-step/zero-arrival attempts emit no row.
    - Capture stable source IDs before movement because callbacks can delete/regroup objects; do not retain source-city/unit pointers across them. This proves immediate next-step position, not eventual escape or survival. Existing city-acquisition, battle/unit and scrap histories remain the later outcome sources.
  - Retreat outcomes use a shared enum/catalog for BBAI and SGR instead of translating strings; existing BBAI action spellings remain unchanged. City-safety names belong to shared AI vocabulary rather than the recorder.
  - Detailed strongest-enemy/nearby-unit enumeration and generic retreat diagnostics remain in `SAS_BBAI_EVACUATION_LOG`; SGR does not enable those scans when BBAI is off. No gameplay, RNG or save-format behavior changes.

### Revision 177 - SAS practical 6694

- **Date:** 2026-10-28
- **Git commit:** `ba3ff4075719b3e862e03120a1e205ba90c312e3`
- **Functional:** Yes
- **Change:** Record BUG DotMap planned-city markers as active-viewer planning evidence, separate from Alt+S text signs/landmarks and from annotation visibility.
  - One `GAME_RECORD_DOTMAP_MARKERS` baseline is emitted per active viewer after GameStart/OnLoad/Python reload; normal ModNet-applied marker edits then produce immediate `ADD`/`EDIT`/`REMOVE` deltas, with active-player turn/save/game-end comparisons as a low-frequency fallback for direct/script state changes.
  - Marker identity is player + coordinates. Color can repeat and is therefore descriptive rather than identity; detail rows retain old/new color ID, XML type, resolved RGBA channels and drawing layer so a text-only review can distinguish, for example, the red candidate at (43,26) from the blue candidate at (50,23).
  - Following text-annotation recording, this addition captures colored city markers for archives and external human/LLM discussion without reopening the same save, adding extra signs or manually copying coordinates. Comparing red/blue city sites is one example; earlier caption records also cover named plots and proposed road corridors marked by repeated signs.
    - Caption text is independently opt-in, and repeated signs do not encode path order or establish that roads exist.
  - In-game validation on 2026-10-28: adding, recoloring and removing markers produced immediate rows at T51, while six annotation visibility toggles produced no false marker changes. Reloading created a new record containing all four saved markers and the `pig_plot` text sign, followed by immediate marker removals/additions in that same turn; `PythonErr.log` remained empty.
    - DotMap edits use an applied-edit hook; ordinary EXE-owned text signs are compared at selected observation boundaries rather than requiring a new turn specifically. A save/load boundary can therefore capture a text sign too; WorldBuilder landmark text has its separate immediate hook.
  - Recoloring/replacement is observed only after the existing add message finishes, so the implementation's internal remove+add does not become two false user actions. Missing/no-op removal and selecting the same color emit no change.
  - DotMap hide/show remains the existing `MAP_ANNOTATIONS` visibility state and never deletes the persisted marker dictionary; visibility-only changes therefore do not manufacture marker removals/additions. No new save state or storage format is added.
  - Baselines/deltas are limited to the current active viewer's marker set, matching player-specific planning ownership in hot-seat/network contexts rather than dumping another human's stored DotMap plans. These are user planning annotations, not proof that the marked plot is revealed, visible or strategically good.

### Revision 176 - SAS practical 6693

- **Date:** 2026-10-27
- **Git commit:** `e11c562882731c242ec4b93d60fc0d95cf7c3571`
- **Functional:** Yes
- **Change:** Add logical map-annotation evidence and explicit game-result/orderly-session boundaries, while keeping format/volume analysis outside the game.
  - **Map annotations:** level-2+ action tracing reconstructs Alt+S signs/landmarks from the EXE's visible sign list plus SAS's hidden-annotation cache, with one baseline per active viewer and later `ADD`/`EDIT`/`REMOVE` observations.
    - Player-specific signs are limited to the active viewer who owns them; owner `-1` landmarks remain shared.
      - Hide/show of SAS annotations does not manufacture removal/addition because hidden cached signs remain part of the same logical set; load baselines wait for the existing deferred hidden-cache restoration.
      - WorldBuilder landmark text has an immediate post-apply observation; ordinary EXE-owned sign edits are detected at session, active-player turn-start, pre-save and game-end boundaries, so an add/remove entirely between observations can be missed.
    - Coordinates, owner/viewer, logical kind and hidden-at-observation state are recorded under the existing action-trace gate. Arbitrary caption text is withheld by default; `SAS_SGR_MAP_ANNOTATION_TEXT_ON=1` opts into quoted/escaped UTF-8 diagnostic text without changing save data or map visibility.
  - **Result/session clarity:** `GAME_RECORD_GAME_RESULT` records authoritative result assignment and later OVER/EXTENDED engine state, including autoplay paths that continue directly into extended play.
    - `GAME_RECORD_LOG_CLOSED` is emitted when an open recorder session is finalized by orderly uninitialization, game reset or map replacement. It is an in-process recorder boundary, not proof of clean Windows process exit; absence alone does not prove a crash, so correlate Runtime's external failure/process-exit evidence.
  - **Volume analysis:** `LLM_Helpers/diagnostics/summarize_sasgamerecord_volume.py` reports physical lines and bytes by top-level row family from an existing record, including explicit `MAP_ASCII_BODY` classification. This adds no game-side counters or runtime overhead.
  - The revision-159 Claude Sonnet 5.5 review was rechecked against the current recorder: field-specific `-`/`-1` semantics, raw text-map body framing, typed companions for the highest-value packed collections and the deliberate lack of a per-run exhaustive static manifest are already documented/current behavior and are not duplicated here.

### Revision 175 - SAS practical 6690

- **Date:** 2026-10-26
- **Git commit:** `9e6e527431b576ecc8622f7230eacb8084b0e9ff`
- **Functional:** Yes
- **Change:** Expand the shared tracked code/rules source-provenance scope to include shipped root-level `Assets/*.ps1` and `Assets/*.cs` runtime companions.
  - SGR, Runtime source identity and DLL build reports now treat those helpers alongside `CvGameCoreDLL`, `Assets/Config`, `Assets/Python`, `Assets/XML` and `PrivateMaps` when computing staged/unstaged/combined patch evidence.
  - This closes the gap exposed by the Runtime exit/dialog/source observers: editing a shipped PowerShell/C# diagnostic helper can no longer leave the code/rules fingerprint unchanged.
  - Source-context row fields are unchanged; only the meaning/scope of their tracked code/rules fingerprints and per-file evidence expands. No network fetch or untracked-file claim is added.

  - The build report also records Makefile-expanded toolchain commands/executable versions and bounded observed launcher ancestry, distinguishing selected compilers/linkers from IDE/caller evidence. Packaging output records its actual Python host.
  - At session baselines, system-context-enabled SGR also records `PYTHON_RUNTIME_CONTEXT` from the interpreter executing its Python collector (`sys.version`, version tuple, API version, byte order and Unicode limit). This is separate from the packaging host and standalone syntax checker. Existing loaded-DLL compiler macros remain the compiled-binary evidence.
  - At system-context level 2+, runtime context also reports compiled `intBits`/`intMax` and Windows-reported `processTotalVirtualBytes`; the shared EXE identity adds `exeLargeAddressAware` from its cached loaded PE header. These distinguish numeric overflow from virtual-address-space pressure, without changing gameplay or querying memory every frame.

### Revision 174 - SAS practical 6689

- **Date:** 2026-10-26
- **Git commit:** `7fb4c4308559b1d658f1ea0d8b6b4c19e6bd95da`
- **Functional:** No (CI checker only)
- **Change:** Correct the SGR revision checker so the known source-packaging entry point mentioning SASGameRecord does not count as a recorder implementation change.
  - The Runtime 11 commit moved diagnostic screenshots and updated `make_light_source_zip.py`; CI incorrectly requested an SGR increment because its shared marker scan included all development helpers.
  - The exclusion names only that packaging entry point. Other helpers retain conservative marker detection, including helpers without SASGameRecord in their filename; dedicated recorder/checker and SASGameRecord-named Python helpers still qualify. Regression fixtures cover both the packaging false positive and retained helper/bridge detection.
  - This revision records checker maintenance under the SGR revision policy; emitted rows and gameplay behavior are unchanged.

### Revision 173 - SAS practical 6685

- **Date:** 2026-10-26
- **Git commit:** `288e6db559e21de30a7d36a5aecf9af9cf466854`
- **Functional:** No (UI summaries only, same rows)
- **Change:** Add optional Changes-tab summaries for repeated WorldBuilder value edits and supported cancelled Advanced Start transactions; saved history, SASGameRecord and raw LOG exports retain the applied actions.
  - The revised localized legend explains this distinction. The conservative revision guard counts its SASGameRecord reference as a source/configuration bridge change, so the integration advances the revision label; emitted row formats and recording conditions are unchanged.

### Revision 172 - SAS practical 6684

- **Date:** 2026-10-25
- **Git commit:** `64c40f6012eccc4844dc5913b994dd6ffc740c6e`
- **Functional:** Yes
- **Change:** Polish the World Advisor Changes view and optionally retain WorldBuilder script text in the existing native target field, without changing the save layout.
  - Rename initial text-map scale settings to `SAS_SGR_MAP_ASCII_SCALE_1_PCT` and `SAS_SGR_MAP_ASCII_SCALE_2_PCT`, separating their names from Domestic Advisor Overview tabs; percentages and generated maps are unchanged.
  - Action cells reuse WorldBuilder tool/category icons with read-only hover help; target cells use current XML icons, native help and matching Sevopedia redirects where available. Hidden rows suppress icon/widget payloads as well as text.
  - Family-scoped XML presentation catalogs are built lazily and reused; missing historical type tokens retain text rather than resolving to another XML family or a current live city/unit identity.
  - Reuse the maximized table layout shared by Military Battles and Domestic Overview to reclaim side/top/bottom padding for visible rows and wider Action, Target and Plot columns.
  - Use cached gold glyphs in budget headers and gold edits, culture glyphs in culture edits, and yield glyphs in extra-yield targets; numeric cells retain their sorting semantics.
  - Simplify displayed actions such as `Add / City` to `Add City` and `Begin Game / Exit` to `Begin Game`; saved/native operation tokens remain unchanged.
  - Compact player IDs use a numerically sortable P column, separate from independently sortable current leader/civilization buttons; city targets have a city icon when no XML-item icon applies. Independent numeric X/Y sort columns and their jump button are adjacent on the right.
  - Reuse lazy named location widgets from `SASUtils.py` for Changes/Battles plot controls and known-city Wonders links; coordinate/camera help adds no historical terrain or occupant claims. Wonders validates live city identity and observer knowledge before hover or camera movement. Hidden actor identity suppresses both player icons.
  - `SAS_WORLD_CHANGES_SCRIPT_TEXT_ON=1` (default) retains the applied script data in the existing string target; 0 retains a withheld marker. Capture is restricted to confirmed changed WorldBuilder script edits and cached after XML initialization. Names and historical withheld entries stay withheld.
  - Live SGR targets are quoted/escaped, matching loaded-history targets, so script newlines or key-like text cannot impersonate record fields. UI/LOG display script data as escaped literal text rather than XML names or executable markup. The old script body is not duplicated.

### Revision 171 - SAS practical 6683

- **Date:** 2026-10-25
- **Git commit:** `53aef2f7bf23caeb6ca78597e29e21232c969694`
- **Functional:** Yes
- **Change:** Introduce saved Changes history (`SASWorldChangesHistory`) for Advanced Start actions and WorldBuilder edits, presented in the World Advisor Changes tab and mirrored into SGR when enabled.
  - `GAME_RECORD_WORLD_BUILDER_EDIT` records controlled mutation facts from the Python/Cy boundaries used by the inherited editor, while plot terrain/feature/resource/improvement/route changes reuse detailed `GAME_RECORD_PLOT_CHANGE` rows with `cause=WORLDBUILDER`.
    - Attribution means that a mutation reached an inherited WorldBuilder-facing wrapper while the editor screen was active; it does not claim a physical click.
    - Diplomacy coverage includes extra-attitude setters (the inherited slider and Restore Defaults), master-side vassal assignment/release, and war/peace. Directed relationship rows identify the affected player/team and counterpart; no-op setter calls produce no saved action.
  - `CvGame` persists each successfully applied Advanced Start or WorldBuilder action in order, including source, category, actor/target player-team context, game turn/year/elapsed turn, source-version index, coordinates/object IDs, fixed operation/action/target tokens, available before/after values and Advanced Start cost/points/gold transitions.
  - Vector order preserves within-turn sequence without storing nondeterministic wall-clock time.
  - Free-form city/unit/game names and script contents are never serialized into this history or copied into SGR; their change is retained only as `content=WITHHELD`. Failed Advanced Start submissions remain diagnostic `..._CHOICE` evidence and are not persisted as applied actions.
  - Changes history is independent of `SAS_SGR_LOG` and survives save/reload. Level-1 SGR emits only `GAME_RECORD_SAVE_WORLD_CHANGES_HISTORY entries=...`; level-2 action tracing additionally mirrors each loaded saved action as `GAME_RECORD_SAVE_WORLD_CHANGES_HISTORY_ENTRY`, while live SGR keeps its richer wall-clock/session context.
    - Applied Advanced Start hooks must run with SGR disabled because they populate the saved advisor history; their optional log output remains separately gated.
    - WorldBuilder-only before-value reads, including names/scripts and city identities, are captured only while editor history is active; active history recording itself has storage/work costs independent of SGR.
  - `SASWorldChangesHistory` supplies the shared native model and read-only Python API for the Changes tab, covering Advanced Start actions and WorldBuilder edits rather than ordinary simulation changes.
  - World Advisor adds a sortable Changes tab with turn/year/source/actor/action/target/location context and separate numeric before/after, points-before/after, gold-before/after and Cost columns, newest-first default order, safe plot-jump buttons, a legend explaining the columns/visibility rules, and a Battles-style `LOG` export of the same visible rows.
    - Ordinary play applies active-player/team/fog-of-war filtering to actors, coordinates, object identities and values. An explored-but-currently-fogged foreign WorldBuilder plot can retain its already-known location while the new editor action/target/change remains redacted until current visibility.
    - Debug mode intentionally exposes the complete persisted record. Filtering affects presentation only, never the serialized history.
  - The `CvGame` writer marker advances from 27 to 28 for the new tail. Revision-170/flag-27 saves load with an empty setup/editor history rather than reading the new tail from the following serialized object; new flag-28 saves read/write the ordered entries.
  - Full manual map regeneration clears persisted setup/editor rows whose coordinates belonged to the discarded map. A normal WorldBuilder regeneration then starts the replacement map's history with `REGENERATE_MAP`; the live SGR stream remains the place to retain pre-regeneration forensic evidence.
  - Known bulk reveal operations suppress per-plot rows while counting actual changes. Successful non-empty loops collapse to one `REVEAL_ALL` / `UNREVEAL_ALL` history action, partial exceptions retain one `*_PARTIAL` action, and no-op loops add nothing.
    - The bulk row's change value is the number of plots actually changed; the action token carries reveal versus unreveal. Engine-owned presentation-only landmarks are outside the persisted game-state mutation claim.

### Revision 170 - SAS practical 6682

- **Date:** 2026-10-24
- **Git commit:** `d9a947fc7ed50224ed0aa8bedc5445280cc1eaab`
- **Functional:** Yes
- **Change:** Add typed companion rows for several high-use compact collections so downstream tools no longer need field-specific mini-format parsers; prompted by a Claude Sonnet 5.5 review of SGR's parser contract.
  - Legacy compact collection fields remain human/backward-compatible summaries with field-specific sentinels; structured collections use repeated typed rows and represent emptiness by no companion rows.
    - Keep this interpretation in consumer documentation, rather than emitting fixed explanatory metadata in every session; the existing revision/source identity identifies the implementation.
  - Policy snapshots add `GAME_RECORD_POLICY_CIVIC`, `GAME_RECORD_POLICY_RELIGION` and `GAME_RECORD_POLICY_CORPORATION`; the parent row records companion entry counts while retaining `civics=...`, `cityReligions=...` and `cityCorporations=...`.
  - Economy snapshots add one `GAME_RECORD_ECONOMY_COMMERCE` row per CommerceTypes value, preserving percent/rate/flexibility without requiring three separate `TYPE:value,...` parsers.
  - Espionage snapshots add `GAME_RECORD_ESPIONAGE_TEAM` for each current rival team and `GAME_RECORD_ESPIONAGE_PLAYER_TARGET` for observed spy deployment/attack targets. Unmet-team spending uses `spendingValid=0` rather than relying on `-1` alone.
  - Bonus snapshots add `GAME_RECORD_BONUS_DETAIL` for each resource with any available/tradeable/import/export count, directly supporting later resource/trainability analysis. `detailRows=0` unambiguously means that structured collection is empty.
  - Level-3 parked-production inventories add `GAME_RECORD_PRODUCTION_PARKED_ITEM` with fixed city/kind/target/stored/needed/inactivity fields. Projects use `inactiveTurnsValid=0` instead of encoding unavailable inactivity as `@-`.
  - Existing compact fields/rows are retained for current readers and concise human inspection; new consumers should prefer the typed companions. This is a targeted first pass, not a claim that every historical compact list in SGR has been normalized.

### Revision 169 - SAS practical 6681

- **Date:** 2026-10-24
- **Git commit:** `e72995a20ac3c53b007d1affae926d1c8e8b47f8`
- **Functional:** Yes
- **Change:** Add event-driven Advanced Start choice/result evidence to the level-2+ action trace and clarify the observed failures behind existing diagnostic repairs in source comments.
  - `GAME_RECORD_ADVANCED_START_CONTEXT` captures each participant's first observed setup budget; successful gameplay handling emits `GAME_RECORD_ADVANCED_START_RESULT` for city/unit/building/route/improvement/technology/population/culture/visibility changes plus Automate and Begin.
    - Rows retain the gameplay-computed quoted cost, resolved target, points/gold before and after, and actual object/city IDs where available.
  - Human/remote `CvNetAdvancedStartAction` commands emit pre-dispatch `GAME_RECORD_ADVANCED_START_CHOICE`, so a submitted command that gameplay rejects remains distinguishable from an applied result. AI/automation actions bypass that network path but still produce applied-result rows from `CvPlayer::doAdvancedStartAction`.
  - Native `CvGame::updateColoredPlots` refreshes now record change-only `GAME_RECORD_CITY_RECOMMENDATION_SUMMARY`/`GAME_RECORD_CITY_RECOMMENDATION` snapshots, covering Advanced Start and ordinary selected-Settler city circles before any purchase.
    - They observe the existing draw submissions, reusing computed costs and path decisions; no diagnostic site scan, scoring or pathfinding is added.
    - Changed context and cleared sets are recorded, while identical refreshes are suppressed.
    - `circleBranchEnabled` distinguishes the ordinary No Unit Recommendations gate from an enabled empty set; Advanced Start has its own independent branch, and early returns leave the ordinary gate unknown (`-1`).
    - Advanced Start city choices and founding-site rows add tri-state `wasUIRecommendedSite` plus the matching snapshot ID (`0` when unknown), independent of AI shortlist rank; ordinary Settler circles have no purchase quote (`quotedCityCost=-1`).
    - Python-owned and WorldBuilder overlays are outside this trace.
    - The independent debug/yield view of all civilizations' colored city-site lists is captured by change-only `GAME_RECORD_CITY_SITE_OVERLAY_SUMMARY`/`GAME_RECORD_CITY_SITE_OVERLAY` rows, preserving viewer, owner, rank and coordinates even without a selected unit; it bypasses the ordinary recommendation option.
    - Founding-site rows separately expose tri-state `wasDebugOverlaySite` and its matching-turn debug snapshot, without conflating it with active-human `wasUIRecommendedSite`.
  - Local active-human Advanced Start emits `GAME_RECORD_ADVANCED_START_OFFERS`/`GAME_RECORD_ADVANCED_START_OFFER`: an initial full cost-getter catalog before any city, then key/value deltas after applied setup actions, changed budgets/city state or a different observed/acted-on plot.
    - Base reference quotes are distinguished from global tech and exact owned-city/current-plot quotes.
    - Rejected quotes stay `-1` without fabricated rejection causes; `budgetCoversBuyQuote` is distinct from target eligibility and actual handler acceptance.
    - No all-map placement scan is added.
    - The catalog closes after Begin; setup actions by any player invalidate it because team technology can affect local eligibility.
  - `GAME_RECORD_HUD_COUNTDOWN` observes existing native turn-count notice branches (universal peace, victory arrival, turn limit and Rise & Fall chapter/interlude), recording changes and clearing without parsing localized text or repeating rapidly changing multiplayer seconds. Existing launch/arrival actions remain separate factual evidence.
  - Begin with no city can invoke AI auto-placement before converting the remaining points to gold; nested purchase rows preserve those mutations while the final Begin result preserves the outer points/gold transition.
    - Formula text is not duplicated into diagnostics: the existing gameplay computation supplies `quotedCost`, and balance deltas retain refunds/special cases without creating a second cost policy.
  - No Advanced Start row copies names or free-form text. Callers pre-gate on recorder level/action trace, and both result diagnostics and city-circle observations reuse values already computed for gameplay or drawing. Offer catalogs separately pay for gated, event-driven quote queries; unchanged UI context reuses cached base/city quotes.
  - Source comments name the accessor assertions already corrected in revision 161; those repairs are unchanged. KI#243.2 comments likewise identify the captured cross-map invalid-pointer write rather than describing its buffer invariant abstractly.

### Revision 168 - SAS practical 6680

- **Date:** 2026-10-24
- **Git commit:** `7030fbbe4fe8b48f2b548c6c54daeb4a9c118b34`
- **Functional:** Yes
- **Change:** Strengthen development-source provenance so branch practical counts and partially staged working trees remain interpretable after PR/reproducer work is rebased, squashed or revisited later.
  - `GAME_RECORD_SOURCE_CONTEXT` keeps the exact current commit/count but also records the locally known default branch/commit/count, merge-base commit/count, `AT_DEFAULT`/`AHEAD_OF_DEFAULT`/`BEHIND_DEFAULT`/`DIVERGED` relation, and current-only/default-only commit counts.
    - These facts come only from existing local refs; no fetch is attempted. `defaultRefSource` distinguishes a local default branch from the `origin/HEAD` tracking ref, and unavailable/shallow ancestry remains explicit rather than guessed.
    - A practical count is therefore interpreted as the count for that exact commit, not a universal chronology. A feature branch can legitimately have a larger count than main and later squash to main+1, while a reproducer can remain behind main even when tested later in wall-clock time.
  - Basic version UI resolves only identity/status; branch ancestry and patch capture use a separate lazy cache reached by pre-gated diagnostic callers. Disabled logging therefore does not add this diagnostic Git/patch work to version displays.
  - Preserve the existing combined tracked runtime-code/rules diff fingerprint and add independent staged and unstaged byte counts/fingerprints. `GAME_RECORD_SOURCE_DIFF_FILE` records each tracked runtime-relevant path in each layer with its patch byte count and fingerprint, so an `MM` file produces distinct staged/unstaged evidence rather than one net state.
    - Raw patch text is deliberately not embedded in SGR: repo-relative path + layer + byte count + fingerprint identifies the tested edit while avoiding potentially large/private source payloads. Untracked files remain outside this claim.
    - Per-file capture validates patch headers against the enumerated paths; failed detail capture is explicitly unavailable rather than inferred from successful aggregate hashing.
  - BBAI mirrors the staged/unstaged summary and per-file path/layer fingerprints once per enabled new/load log, so AI-only diagnostic runs remain self-contained. Runtime JSON keeps the branch/layer summary plus diff-entry count compact, while build reports capture start/end ancestry and per-file SHA-256 patch evidence.
    - Player-facing version text remains compact by design because this topology is development provenance, not normal gameplay information.
  - The Windows build wrapper uses typed argument arrays and UTF-8 NUL-delimited literal paths: scalar splatting broke the unstaged command, while display-quoted non-ASCII names produced false empty patches. Its real functions are exercised in isolated Git fixtures without compiling the game DLL.
  - **Validation context:** the 2026-10-24 `codex/cityscreen-reproducer` snapshot demonstrated the ambiguity this resolves: current practical count `6672`, locally known `main` count `6675`, merge-base count `6672`, `currentOnlyCommits=0`, `defaultOnlyCommits=3`. The exact SHA remains canonical.

### Revision 167 - SAS practical 6678

- **Date:** 2026-10-24
- **Git commit:** `e63fc642f3da9d5e49dcb728a87a664659433d86`
- **Functional:** Yes
- **Change:** Decode the known Python popup callbacks whose native `BUTTONPOPUP_PYTHON` rows cannot identify the submitted choice by themselves.
  - Companion `GAME_RECORD_INTERFACE_STATE component=PYTHON_POPUP event=RESPONSE` rows identify the actual callback, readable `choice`, button and `handling=PYTHON_CALLBACK`, at `stage=CALLBACK_DISPATCH`. They complement native focus/response observations rather than replacing them or claiming the resulting operation succeeded.
  - City recommendations distinguish acceptance, refusal and examination, retaining the proposed unit/building XML type even when refused. Liberation/colony replies retain their city IDs; feats use names from the exposed DLL enum, cached only when tracing is enabled.
  - Wedding Feud, Heroic Gesture and Great Mediator callbacks distinguish war/peace acceptance and refusal with responding/other player IDs. The BUG debug event selector records its EventTriggerInfo identity or Cancel.
  - The T32 advisor recommendation in the preceding manual run motivated this gap: the native row recorded button 0 and the typed command recorded UNIT_ARCHER, but the callback's acceptance meaning was absent.
  - All eight named callback registrations found in current Python source are covered at their handlers. Arbitrary Python/custom popup payloads remain generic; text, edit boxes and names are not copied. Feat data2 remains a numeric context payload because not every feat producer sets a city ID.
  - [`SASPopupChoices.py`](/Assets/Python/SASPopupChoices.py) supplies Python button construction, named gameplay-handler IDs and SGR choice names from the same UI-owned catalogs.
    - The EXE assigns Python button IDs by insertion order; catalogs retain that order and the inherited localization keys, including distinct health/happiness advice wording. Dynamic debug-event choices continue deriving IDs from EventTriggerInfos.
  - Native civic/religion prompts likewise share enum/stringifier catalogs in [`CvGameCoreUtils.h`](/CvGameCoreDLL/CvGameCoreUtils.h) and [`CvGameCoreUtils.cpp`](/CvGameCoreDLL/CvGameCoreUtils.cpp) between creation, dispatch and diagnostics.
    - Refusals use `DECLINE_CIVIC` and `DECLINE_CONVERSION` instead of generic cancellation/decline labels; unknown IDs retain `BUTTON_RESPONSE`. Civic buttons keep their explicit IDs when AdvCiv omits the adoption button.
  - [`SASGameRecordActions.py`](/Assets/Python/SASGameRecordActions.py) keeps callback serialization behind cached level/action-trace checks. The existing Python interface-state binding supplies sequence/session timing and the shared live-readable sink; no new DLL API or runtime-recorder change is required.

### Revision 166 - SAS practical 6677

- **Date:** 2026-10-24
- **Git commit:** `953b9091ee76518da09449430466f42a1ce64b97`
- **Functional:** Yes
- **Change:** Make submitted player choices more readable: typed research/production requests, named menu actions, diplomacy replies and resolved unit targets for transport/leader popups.
  - `GAME_RECORD_PLAYER_RESEARCH_CHOICE`, `GAME_RECORD_PLAYER_PRODUCTION_CHOICE` and `GAME_RECORD_PLAYER_PRODUCTION_REMOVAL` observe typed game messages before application. Rows preserve XML item identities, relevant queue flags and city context; removal records the item before it disappears, including the inherited last-entry meaning of index `-1`.
  - These are command-dispatch observations, not proof of successful application or human input. Later research, production-target and completion rows remain separate evidence; production commands targeting missing cities are outside these city-specific rows.
  - Research popup returns also decode known tech IDs as `SELECT_TECH`. Generic production returns remain numeric because their button IDs overlap across unit/building classes, projects and processes; the typed command row supplies the resolved item instead.
  - `handling=NATIVE_RESPONSE` distinguishes generic popup callbacks from the existing automatic informational-skip row's `handling=AUTOMATIC_DISMISSAL`; neither a native callback nor a game message identifies a physical input device.
  - Main-menu creation, dispatch and diagnostic names share K-Mod's unchanged button IDs through `SASPopupMenuAction`. Transport/leader popups record the actual selected unit as `GAME_RECORD_PLAYER_POPUP_TARGET`, reusing the handler's resolved target rather than repeating eligibility checks.
  - Diplomacy's separate Python response callback records the selected XML comment identity and counterpart through the existing interface-state bridge. This covers conversation navigation and refusals as well as replies that later produce gameplay events; it does not claim native popup focus tracking or copy dialogue/free-form payloads.
  - All new observers use the cached level-2+/action-trace gate before argument setup and reuse direct XML/queue state without AI legality/scoring queries, RNG or gameplay mutation. No runtime-recorder change is needed: popup wait state still belongs to runtime status, while readable command history belongs to SGR.

### Revision 165 - SAS practical 6676

- **Date:** 2026-10-23
- **Git commit:** `a9f16ef4a2a969ced13de011b19f795938977705`
- **Functional:** Yes
- **Change:** Add compact native popup-choice evidence to the existing level-2+ player action trace, complementing runtime popup visibility without duplicating realized gameplay results.
  - `GAME_RECORD_PLAYER_POPUP_CHOICE` is emitted at the shared `CvDLLButtonPopup::OnOkClicked` boundary before downstream gameplay dispatch. It records popup type/ID, numeric button and fixed decoded choice/target where the native switch gives an unambiguous meaning.
    - Generic `CvPopupInfo` numeric payload slots are recorded only for reviewed native gameplay/session families (`metadata=RECORDED`); Python/admin/network/free-form families default to `metadata=WITHHELD` instead of treating generic payload storage as public diagnostic data.
    - This is player-input/return evidence, not proof that the subsequent task, vote, event, diplomacy action or session command completed. Existing specialized GameRecord action/result rows remain authoritative for realized effects.
    - Unknown/administrative/Python families retain the stable `BUTTON_RESPONSE` fallback rather than mirroring every UI implementation detail.
  - Privacy is intentionally narrower than the native popup payload: never record popup body text, `PopupReturn` edit-box strings, or other free-form content, and withhold unreviewed generic numeric payload slots. This avoids leaking player names, passwords, email/server fields, buddy/account context or arbitrary Python-popup payloads.
  - Some ordinary technology and production selections are widget-routed and bypass `OnOkClicked`; do not infer missing popup-choice rows for them. Existing research/production rows remain the authoritative observable result for those routes.
  - The row uses the existing `SAS_SGR_ACTION_TRACE_ON` subject gate and level 2+, so disabled/level-1 recording adds no new choice formatting. Runtime status separately answers whether a native ButtonPopup is presently awaiting interaction.
  - Shared popup-type names live in `CvGameCoreUtils.*`; confirmation creation, handling and diagnostic decoding use one named catalog with the inherited numeric payloads. This avoids making either recorder the owner of UI meanings.

### Revision 164 - SAS practical 6671

- **Date:** 2026-10-23
- **Git commit:** `2309c4a6484e82af0eab45675c750beb991f28df`
- **Functional:** Yes
- **Change:** During the KI#166.2 investigation of repeated Hall-of-Fame bounds assertions, add once-per-session `GAME_RECORD_REPLAY_FORMAT` with the cached XML `SAS_SAVE_VERSION` mod identity, layout version, packed header and configured legacy candidate ID.
  - The loader derives the inherited engine/BUG key from `SAS_SAVE_VERSION` after XML overrides, preserving existing consumers without another editable setting.
  - Reader, writer and diagnostics reuse that configured identity, with packed-header detection independent of historical mod IDs; the row describes current writer capabilities, not a replay being read by Hall of Fame.
  - With SGR enabled, each Hall-of-Fame scan also emits a rejection summary and counts grouped by reason/field, with the first rejected value/bounds/identity as a labeled sample. Collection remains fail-fast per file and independent of assertion builds.
  - The replay reader owns the shared rejection enum/string catalog used by assertions and SGR; the recorder owns grouping and output. Replay/Hall-of-Fame code supplies failures and brackets the scan through pre-gated hooks.

### Revision 163 - SAS practical 6661

- **Date:** 2026-10-22
- **Git commit:** `699366539ec06862a513057215331e4025cca8bf`
- **Functional:** No (assertion logging handoff, same output)
- **Change:** The shared Unicode diagnostic-root handoff also informs assertion logging in assertion-enabled builds. Assertion output remains independent of recorder settings; SASGameRecord output and recording conditions are unchanged.

### Revision 162 - SAS practical 6660

- **Date:** 2026-10-22
- **Git commit:** `73fba8f1cf408ebac14cf28c170fbb9090d6f1b7`
- **Functional:** Yes
- **Change:** Shorten the recorder settings to `SAS_SGR_*` and harmonize the other SAS setting names reported in records as part of KI#1001.2. Values, recording conditions and caching remain unchanged.
  - Revision validation recognizes former names in historical sources and finalized new revisions in the current feature-branch lineage.
  - Compact BBAI profiles strip the renamed category keys to their category tokens; configured and effective levels are unchanged.
  - This entry consolidates the define-renaming PR into one recorder update relative to revision 161.

### Revision 161 - SAS practical 6654

- **Date:** 2026-10-21
- **Git commit:** `3f376b79d05d950be651e70803615e8bfcb9d271`
- **Functional:** Yes
- **Change:** Correct three recorder accessor misuses exposed by an assertion-enabled Debug-opt run; row layouts are unchanged.
  - Player fingerprints omit the obsolete first-contact field; current contact state is already covered by team fingerprints. Removing that contribution changes player fingerprints.
  - Eliminated-team fingerprints use `NO_ERA` without invoking the era calculation that requires living members.
  - Session, run-status and player-appearance/revival records use AdvCiv's maintained ever-alive player count instead of its initialization-only recounting API.

### Revision 160 - SAS practical 6650

- **Date:** 2026-10-20
- **Git commit:** `2f911392037fe188cb05e91533211e480564533a`
- **Functional:** No (blank line only)
- **Change:** Removed one redundant blank line before `getSASGameRecordCivicList` in `SASGameRecordLog.cpp`, as part of the source-spacing cleanup; emitted data and recording behavior are unchanged.

### Revision 159 - SAS practical 6646

- **Date:** 2026-10-19
- **Git commit:** `61c86a8949e29f1c6f0cd0379c563c70596d54ca`
- **Functional:** No (CI checker only)
- **Change:** Limit shared revision-marker classification to implementation/configuration roots so archive rules, local tests and general workflow-policy edits do not require recorder revisions. Recorder-specific checkers and actual source/configuration changes remain covered; emitted records are unchanged.

### Revision 158 - SAS practical 6644

- **Date:** 2026-10-19
- **Git commit:** `39a7ad075bd95ce94f6bb683b3436da693ec4033`
- **Functional:** Yes
- **Change:** Emitted final writer health only for an opened new/load recording session:
  - Startup reset no longer creates a timestamp-only SASGameRecord file, and repeated finalization no longer duplicates the `GAME_RECORD_DIAGNOSTIC_WRITER reason=SESSION_FINALIZE` row.
  - The session is marked open before its setup rows, so an aborted initialization still gets its final row.
  - Pending plot-change, bombard and RNG observations and shared-writer retries still drain on every finalization. See KI#382.3.

### Revision 157 - SAS practical 6643

- **Date:** 2026-10-19
- **Git commit:** `e58d41b6e8a6e6fe69993c4b8aa056f8679d82bd`
- **Functional:** No (CI checker only)
- **Change:** Keep build-report evidence separate from SASGameRecord implementation changes when checking revision progression. Source paths and recorded Git status inside a refreshed DLL report no longer request a revision increment; actual recorder, bridge, configuration and checker edits remain covered.
  - Both recorder histories require a nonempty `Change` explanation through shared entry validation; dates, commit labels, hidden comments or fenced templates cannot replace it. A committed bump missing its explanation remains an error even if a later commit supplies the text.

### Revision 156 - SAS practical 6642

- **Date:** 2026-10-18
- **Git commit:** `b0ddbda713d15d04f229a377af1d0c392e886351`
- **Functional:** No (shared helpers, same output)
- **Change:** Share UTC formatting and native user-root discovery with the optional current-runtime status publisher while retaining SASGameRecord's existing output semantics.
  - BUG's root handoff updates the replaceable status snapshot independently of historical log handles; BBAI/SASGameRecord retain their committed append root after successful writes.
  - Runtime status includes loaded-DLL identity from the same cached binary context used by historical log headers, so current-state observations can be tied to their actual implementation without enabling those logs. Its paired snapshot/timeline outputs share a separate compiled runtime-recorder revision and history.
  - Runtime status uses finite typed update reasons and states, with enum/name catalogs keeping readable JSON labels synchronized and avoiding string-backed state comparisons.
  - `Logs/SASRuntimeStatus.json` is a fixed-name current observation for agents, enabled independently of the timestamped historical logs and Civ4 INI logging switches. The status snapshot exposes failed-publication counts and links to a per-process activity timeline with monotonic state durations and autoplay end causes; SASGameRecord remains the detailed gameplay/action history.

### Revision 155 - SAS practical 6641

- **Date:** 2026-10-18
- **Git commit:** `7cd0c44ffced52c13505d6a62d411ab4a68178e1`
- **Functional:** Yes
- **Change:** Add compact shared diagnostic-writer health to existing SASGameRecord lifecycle checkpoints, so live/autoplay analysis can tell whether prompt logging is keeping up rather than inferring health only from file growth.
  - `GAME_RECORD_DIAGNOSTIC_WRITER` follows each `GAME_RECORD_TURN_COMPLETED` marker and is also emitted before session finalization/handle release. It reports current/peak pending text bytes, the current blocked-file count, output failures, retry attempts/successes, and dropped rows/bytes.
  - Process-lifetime `processWrittenBytes`, `bbaiProcessWrittenBytes`, `gameRecordProcessWrittenBytes` and `otherProcessWrittenBytes` count bytes successfully accepted by Windows. They deliberately are not called file sizes: fixed-name output can append to pre-existing files, and external mutation is possible while sharing is enabled.
  - Counters piggyback on writer operations that already occur; no per-checkpoint file-size query, directory scan or per-write GameRecord row is added. Disabled diagnostics create no writer rows/counter work.
  - The health snapshot is taken before writing its own row, so that row appears in the following checkpoint's byte totals. A failed writer can also prevent the summary itself from reaching disk; `SAS_DIAGNOSTIC_DATA_LOSS` remains the direct gap marker and the health row supplements it.

### Revision 154 - SAS practical 6640

- **Date:** 2026-10-18
- **Git commit:** `05d68f1ce1d9a6068254c3b779ef03845797a175`
- **Functional:** Yes
- **Change:** Make SASGameRecord (and BBAI) readable while Civ4 keeps running, preserving successful final diagnostic rows across ordinary process crashes instead of holding them until a turn boundary.
  - A shared DLL-owned writer submits each row promptly to Windows through persistent read/write/delete-shared handles. This supports live inspection and preserves last-moment evidence useful in investigations such as KI#895/KI#896; Windows handles ordinary disk caching without forced physical-disk writes per row.
    - Existing filenames, `OverwriteLogs` intent, Unicode paths and BUG's `CvAltRoot` are retained. Direct output preserves literal percent signs without the EXE logger's second printf interpretation.
    - Early startup rows wait for BUG's root and are published when it arrives. Failed writes keep an ordered, bounded retry queue; checkpoints retry output and session boundaries close handles. Terminal shutdown permits native fallback when no later BUG handoff remains.
    - Pending or unfinished writes can still be lost on a process crash; power/system failure has no durability guarantee. Readers can retry an incomplete trailing row caught during a write.
  - Shared retry storage is bounded across files; overflow is disclosed with `SAS_DIAGNOSTIC_DATA_LOSS` notices before later accepted rows, preserving the gap's chronological position even when another file exhausted the shared budget. Indexed filename history preserves first-open behavior without a per-row linear scan across repeated loads.
  - SAS logging gates control these logs independently of the INI's `LoggingEnabled`. Disabled logging skips row construction and file I/O; one-time root setup and empty lifecycle checks remain.
  - The VC2003 harness covers immediate visibility, handle reuse/release, failed/partial writes and abrupt process termination without cleanup.
    - The [2026-10-18 Debug-opt comparisons](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Flushing_Comparison.md) support lower overhead under heavy logging: two different SAS48 games with Found, Settler and all UWAI categories at maximum detail took roughly 40% less autoplay time, with matching recorded state checkpoints.
    - A Huge-map run with SASGameRecord alone differed by less than 1%, within possible run-to-run variation; the detailed report retains the measurement conditions and limits.
    - Live reads succeeded while BBAI/SASGameRecord grew during stress autoplay and after completion with Civ4 still open; the old-logger controls also permitted these reads.

### Revision 153 - SAS practical 6639

- **Date:** 2026-10-17
- **Git commit:** `52871e8dcf69034f7b8d83affac2ffe9d3c96af9`
- **Functional:** Yes
- **Change:** Comparing SAS diagnostics with RI r5642's `RIBugReport.py` highlighted gaps in CustomAssets and BUG-string context, prompting additions suited to SAS's existing session/settings record and privacy controls.
  - SAS already recorded configured `NoCustomAssets`, but lacked evidence of whether the directory was present. `CUSTOM_ASSETS_CONTEXT` supplies that context without collecting personal paths or scanning its contents.
    - Failed inspection is distinguished from absence, so unavailable evidence does not become a misleading diagnosis. Directory presence and configured loading policy do not establish which assets the EXE actually loaded.
  - RI also reports stored BUG strings. `Scores__DisplayOrder` was accepted for completeness; our uncommitted SAS alphabet-filter draft admitted personal text unchanged, so it receives the redaction described below.
    - Session-local replacement IDs preserve evidence that the reviewed value stayed the same or changed without disclosing its text. IDs cannot identify values across sessions; unreadable values remain distinguishable from successfully redacted ones.
    - Default-off `SAS_GAME_RECORD_BUG_STRING_VALUES_ENABLE` allows explicitly opting into exact reviewed values. Unreviewed BUG strings remain excluded.
  - Runtime context matters when comparing the mods: RI's reviewed Python initialization changes cyclic garbage collection during live reload and removes the BUG `Table` finalizer.
    - As of this comparison, SAS uses the inherited AdvCiv/BUG initialization/finalizer. RI's live-reload behavior should therefore not be assumed to apply to SAS; the diagnostic additions here do not change reload handling.
  - Independently, the Python-only additions also exposed an unnecessary coupling: advancing the recorder's update label required rebuilding an otherwise unchanged DLL.
    - Keep the single `SAS_GAME_RECORD_REVISION` label in shared XML so Python/tooling-only updates can advance it without recompilation. It remains an update signal rather than a compatibility switch.
    - With the label independent of DLL compilation, strengthen CI to detect missing or invalid revision changes more reliably while preserving one increment per qualifying implementation commit.
    - Build/source/DLL provenance remains separate evidence for stale or mixed binaries.

### Revision 152 - SAS practical 6637

- **Date:** 2026-10-15
- **Git commit:** `46eeba49f191077a975e9749a1512da75f97cd9f`
- **Functional:** Yes
- **Change:** Broaden the per-session configured INI context for reproducibility and troubleshooting, retaining configured evidence separately from effective runtime state.
  - Read all sections of `CivilizationIV.ini` and the mod INI, fixing the former `[CONFIG]`-only omission of `[DEBUG]` settings; preserve section/key identity, unusual configured values and explicit missing-key information.
  - Cover reviewed support, graphics/audio, startup and developer settings. Default-off `SAS_GAME_RECORD_INI_PRIVATE_VALUES_ENABLE` and `SAS_GAME_RECORD_INI_NETWORK_VALUES_ENABLE` independently control private/path/free-text and network/account values; withheld keys remain visible, `CheatCode` is recorded directly as a public debug/autoplay setting, and unknown values are not exposed.
  - Collect only at session initialization behind the existing recorder gate, with no recurring INI polling. Disable parser interpolation/list expansion to avoid reinterpreting configured values; recording a value does not imply the EXE accepted it or supports changing it live.

### Revision 151 - SAS practical 6636

- **Date:** 2026-10-14
- **Git commit:** `760f7b2da50b2086722f64b666cbac2d1f26ffaf`
- **Functional:** Yes
- **Change:** Add a compact level-2+ action/interface trace alongside the independent settings/runtime-view record, distinguishing requests from their results without high-volume input.
  - `SAS_GAME_RECORD_ACTION_TRACE_ENABLE` defaults to 1; setting it to 0 suppresses control/screen/interface/commerce action rows while retaining settings/runtime-view state and unrelated recorder detail. Record the configured switch in GAME_RECORD_LOG_SETTINGS.
  - Native controls record End Turn/forced End Turn/automoves, save/load and selected camera requests; accepted describes the immediate handler gate, not asynchronous completion. All traced controls delivered to doControl also record rejection at its initial gate.
  - Capture active-human commerce rebalancing at the authoritative setter, including every percentage changed by one request.
  - Python advisor/options/WorldBuilder entry points emit SHOW_REQUEST before drawing; registered close callbacks and Sevopedia show/navigation/Back/Forward retain numeric IDs. Native city-screen SHOW/HIDE transitions include owner/city IDs when available.
  - Snapshot final scoreboard state once per new/load/reload session after scroll clamping; record actual scroll/background/expand/autocenter and annotation changes separately from button actions.
  - Pair Ortho, Flying, Mouse Flying and Top-down requests with change-only CAMERA results. One native ControlTypes label list serves requests and camera keys; rotation/flying-mode cycling remain request-only, with no live zoom/map-position polling.
  - Cache levels and the subject switch, pre-gate logging-only reads/formatting, reuse Python wrappers and centralize named Python labels. Preserve Python 2.4 compatibility and declare CvPlayer before its first recorder signature.
  - The existing CI checker enforces shipped defaults: recorder 0, action trace 1, system context 2, and hardware identity/exact paths/process-context opt-ins 0, catching accidentally staged test settings.
  - Runtime checks confirmed turn/automove and save/load requests, commerce changes, scoreboard/annotation controls, advisor callbacks, Sevopedia Back/Forward, city transitions and one scoreboard baseline per tested session; Debug-opt compiled without warnings/errors and PythonErr.log stayed empty.
  - All four camera modes produced both state transitions. Flying required allowflying=1 in CivilizationIV.ini and a restart; with 0, requests were accepted without an immediate state change. Capture AllowFlying in the startup settings baseline; later records may legitimately show 0 when the user does not use Flying Camera.
  - With action recording off at level 3, action-family rows disappeared while Grid/Yields/globe-layer state remained. Rejected requests and no-op scoreboard actions were not specifically exercised; the final rename/folding compiled as Release without warnings/errors, and a post-rename sanity run confirmed revision 151, ACTION_TRACE_ENABLE=1 and emitted action/state rows.
  - Some camera/filtering test logs identify the provisional revision as 152; this work was folded into revision 151 before finalizing the amendment. Buffered final rows can still be lost on a crash; no physical flushing guarantee is provided.

### Revision 150 - SAS practical 6634

- **Date:** 2026-10-13
- **Git commit:** `5248293cd375b2e789e75f493ffa5b1c357959f8`
- **Functional:** Yes
- **Change:** Add a compact session-configuration baseline and change-only timeline, complementing existing canonical game/map-option rows without per-turn polling.
  - Schema-1 `GAME_RECORD_SESSION_SETTINGS` rows use sorted, percent-encoded values and `old>new` changes for persistent BUG settings, selected Civ4/mod-INI startup keys, and configured Civ4 player/graphics/audio/view profile values.
  - Separate configured player options from the active player's instantaneous effective state. Because the EXE can apply profile options after the GameStart baseline, effective transitions are recorded at `CvPlayer::setOption` instead of being misattributed to a later options-screen exit.
  - At recorder level 2+, add a native live-view baseline and change-only rows for grid, Bare Map, yields, scoreboard visibility, globe view, and the resolved strategy/trade/unit/resource/religion/culture layer; configured profile preferences remain separately labeled. No UI polling or shortcut inference is added.
  - BUG callbacks and Civ4 options-screen exit emit only relevant configured changes; Python reload establishes a fresh baseline. INI files are sampled only at the baseline.
  - Lazy-cache Python recorder levels after first runtime use; native hooks reuse cached integers and pre-gate logging-only state reads/formatting. Initialization checks remain live across new/load sessions.
  - Exclude free-form strings and paths, retaining numeric Field of View; preserve float precision, separate collector success from individual file readability, retain prior callback state after collection failures, and explicitly propagate shutdown/interrupt signals under Python 2.4.

  - Runtime checks confirmed audio/BUG changes, correctly timed initial player-option application, grid/Bare Map/yields/scoreboard toggles, and all six named globe layers across new/load sessions; PythonErr.log remained empty. Globe-view on/off transitions and live camera zoom/scroll tracking were not verified by these samples.

### Revision 149 - SAS practical 6633

- **Date:** 2026-10-12
- **Git commit:** `7238c4c5ed9e5f9c6bc78be847d612c9b8114e90`
- **Functional:** Yes
- **Change:** Add build-side DLL provenance and targeted graphics/runtime support context motivated by issue-reporting gaps, while reusing the recorder's existing source, binary, install, system and logging diagnostics.
  - - A configuration-local generated header embeds `BUILD`/`REBUILD`/`UNKNOWN`, pre-build object/PCH state and unfinished `*.@` marker counts directly in the DLL, alongside its existing build-configuration/compiler identity.
  - Generation precedes precompilation and invalidates the one embedding object so even a no-op build refreshes its evidence; artifact presence does not prove reuse.
  - This replaces the initial sidecar design, which required an extra manual copy when installing a DLL; no sidecar parsing, authentication, installation or `linkCompleted` claim remains.
  - IDE builds additionally keep a current full log/JSON pair, including Git identity, result/duration, recognized diagnostics, temporary artifacts and DLL hashes; post-build success/failure evidence stays outside the DLL and recorder.
  - - Independent runtime project/temp observations report directory presence, output/temp DLL size/FNV-fingerprint states, object/PCH residue, PDB presence and unfinished-marker counts.
  - Fingerprints provide practical identity evidence, not byte comparison or cryptographic authentication. Deleting/replacing build artifacts changes current observations without erasing embedded pre-build facts.
  - Compiler-warning text is not scraped because localization, parallel output and stale logs make it unreliable; failed compile/link operations can leave unfinished markers instead.
  - - `GAME_RECORD_D3D9_CONTEXT` records the loaded graphics-library identity and coarse origin (`EXE_DIRECTORY`, `WINDOWS_SYSTEM`, `OTHER`, or `UNKNOWN`) after graphics initialization; origin does not identify a particular wrapper product.
  - - At system-context level 1+, the post-Python lifecycle diagnostic records Render Quality, AA index/sample count, Globe View quality and Movie Quality after GameStart/OnLoad.
  - Level 0 skips profile access. The disabled AdvCiv Graphics Level preset and redundant resolution-profile index remain omitted.
  - - System-context level 3 retains processor-count/RAM-capacity information; hardware identity, exact paths and process inspection additionally require separate supporting defines, all defaulting off and gating collection itself.
  - Hardware opt-in records CPU vendor/model and Windows-enumerated GPU vendors/models/counts, without claiming which adapter Civ4 uses. Device IDs, serial numbers and hardware UUIDs are not emitted; RAM model collection is not implemented.
  - Path opt-in permits absolute EXE/mod/D3D9 paths. Process opt-in permits priority, affinity, debugger and development-process observations, which describe sampling time rather than permanent state.
  - - No per-turn hardware polling is added; D3D9 binary identity is cached, while existing source/binary/install/logging/save diagnostics remain complementary context.
  - Wrapper-specific logs/settings and shader-pack fingerprints remain outside the recorder to avoid coupling it to one graphics add-on.
  - - Centralize maintained samples under `Docs/examples/`: the unchanged raw SASGameRecord log and RNG-comparison report now share `sasgamerecord/`; helper output paths, documentation links and CI references follow the moves. Helper code remains in `LLM_Helpers/`.
  - Developed with ChatGPT-5.6-Sol and GPT-6.1-Sol.

### Revision 148 - SAS practical 6632

- **Date:** 2026-10-12
- **Git commit:** `9c6c31341fe24736c109520a747e686a0ca60865`
- **Functional:** No (CI and tests regrouped)
- **Change:** Group recorder checks and behavioral tests by subject, restoring blocking revision-history validation alongside the other retained CI rules and automated helper tests.
  - - Preserve recorder behavior, emitted fields and the existing revision-update policy; this revision identifies recorder-related checker/test reorganization and restored automation.
  - - Resolve the history checker's canonical branch once, sharing that result with its unavailable-ancestry notice.
  - Developed with ChatGPT-5.6-Sol; reviewed and adjusted with GPT-6.1-Sol.

### Revision 147 - SAS practical 6631

- **Date:** 2026-10-12
- **Git commit:** `25cd76ef56f04cce25b06d4c7ab5467d38656d62`
- **Functional:** No (CI simplified)
- **Change:** Simplify SASGameRecord CI to disabled logging defaults and revision/history/output synchronization, leaving detailed implementation checks to compilation, runtime testing and review.
  - - Remove retired recorder source-shape checks and their dependent tests while preserving useful behavioral regression tests for manual runs.
  - - Retain the existing downstream-update rule: intentional recorder-related code/checker/comment changes increment the revision even when recorded semantics are unchanged; standalone documentation/example/package refreshes do not.
  - Developed with ChatGPT-5.6-Sol; reviewed and adjusted with GPT-6.1-Sol.

### Revision 146 - SAS practical 6630

- **Date:** 2026-10-12
- **Git commit:** `941d30c1211e95f067bf2df302e17116a0026343`
- **Functional:** Yes
- **Change:** Make recorder settings and diagnostic vocabularies self-maintaining, and add compact level-3 performance-machine scheduling context without per-turn monitoring or gameplay work.
  - - Replace the positional `GAME_RECORD_LOG_SETTINGS` format/argument list with one iterable scalar-setting descriptor array that preserves existing getters, caching/clamping policy and field order while automatically formatting names/values.
  - Include the previously omitted scalar `SAS_GAME_RECORD_MAP_ASCII_TERRAIN_UPPERCASE_MIN_NATURE_FOOD_SURPLUS`; validated text-map palette strings remain specialized and are still reported through their resolved legends.
  - CI compares every integer `SAS_GAME_RECORD_*` XML Define against this registry, so a future scalar recorder setting cannot silently disappear from session provenance.
  - - At system-context level 3, add the quoted CPU brand/model plus a one-shot Civ4 process priority-class and process/system affinity-mask sample. Query failure remains explicit (`-` / availability 0), and lower privacy levels retain the same uncollected sentinels.
  - - Generate private `BuildingFocusTypes` independent bits and the recorder descriptor table from one local X-macro list while keeping composite `BUILDINGFOCUS_WORLDWONDER` explicit; all inherited bit values, names, iteration order and behavior remain unchanged.
  - - Generate the existing shared AI-strategy descriptors and enum bits from one canonical list too, retaining the getter/iteration APIs, zero sentinel, bit values and ordering; CI checks both generators and the recorder consumers.
  - - Give 25 recorder-owned reason/source/action vocabularies shared enum/label lists too, preserving numeric values, schema labels, sentinels and fallback behavior; existing switches/indexed arrays remain compile-time generated with no added runtime setup.
  - Shared Found-log contexts, autoplay-end causes, war-declaration causes, tech-acquisition causes and research-target-change causes use the same approach; legitimate UNKNOWN enum entries retain their existing labels.
  - Developed with ChatGPT-5.6-Sol; reviewed and adjusted with GPT-6.1-Sol.

### Revision 145 - SAS practical 6629

- **Date:** 2026-10-11
- **Git commit:** `225fc8b07664876a78b51f0bad9b86dea4b9d16c`
- **Functional:** Yes
- **Change:** Make each SASGameRecord session self-describing about diagnostic/logging overhead, build instrumentation and save-stream format without adding per-turn monitoring.
  - - Add one finalized new/load `GAME_RECORD_DIAGNOSTIC_CONTEXT` row after Python lifecycle handlers finish, so Autolog running state reflects the current session.
  - Reuse BBAI's iterable registry to distinguish configured levels from effective categories when its master switch is off.
  - Include the BBAI session sequence, timestamped files, score-interval activity and whether the later-city Food-support audit and high-war-utility logging are armed; one supporting-options group shares readers and profile formatting with `BBAI_LOG_SUPPORTING_SETTINGS`, retaining each option's policy and runtime cache.
  - - Record the DLL-readable CivilizationIV.ini logging state (`MessageLog`, `RandLog`, `SynchLog`, `OverwriteLogs`), map-stat/per-player logging gates, BUG screen/file logging levels and Autolog master/running state. The DLL cannot read the top-level `LoggingEnabled` INI key, so the row records that limitation explicitly rather than inferring a value.
  - - Extend shared `DLL_CONTEXT` with MSVC version and internal/TSC/AI-autoplay profiler and ReproTest compile switches so performance runs can distinguish instrumented builds as well as Debug-opt/Release/Profile configuration.
  - - Share DLL/EXE binary-identity formatting and read actual numeric file/product version resources when available; these are binary metadata, distinct from source and save-format revisions. AdvCiv links the DLL resource only for `Final_Release`, so absent resources remain `-`.
  - - Use one runtime/display row schema at every context level, retaining explicit uncollected fields (`-1` / `-`) while keeping OS/hardware/process queries behind their existing detail gates.
  - - At system-context level 3 only, extend `GAME_RECORD_RUNTIME_CONTEXT` with debugger presence and a point-in-time boolean sample for `VCExpress`, `devenv`, `MSBuild`, `nmake`, `cl` and `link`. No PIDs, window titles or unrelated process names are recorded, and process presence is not interpreted as an active build.
  - - Add `GAME_RECORD_SAVE_FORMAT`: the mod/replay `SAVE_VERSION` Define, the current CvGame stream-layout write flag and, for loaded saves, the exact stream flag read from that save. The existing hardcoded write value remains 27 and is centralized as the constant used directly by the writer and diagnostics; serialized bytes do not change.
  - `GAME_RECORD_SAVE_COMPONENT_FORMATS` adds the current write markers for core/AI objects, statistics, UWAI, Rise & Fall and replay records, using one iterable `SASSaveStreamFormat.h` registry shared with their writers.
  - Existing values, encoded marker arithmetic and read/write layouts remain unchanged; CI rejects registered writers that revert to separate literals and recognizable gameplay serializers missing from the registry; XML-info cache writers remain outside its scope.
  - These are current writer markers, including optional inactive subsystems, not values captured from every loaded object or a complete save-schema compatibility certificate; exact source/DLL provenance still identifies the implementation as a whole.
  - - Keep `GAME_RECORD_LOG_SETTINGS` explicit in revision 145 rather than forcing it into BBAI's homogeneous category-level registry; revision 146 later gives recorder scalars their own lightweight iterable descriptor array while retaining each getter's policy.
  - Developed with ChatGPT-5.6-Sol; reviewed and adjusted with GPT-6.1-Sol, after the revision-144 Reddit/empire-management audit and the BBAI logging-performance investigation.

### Revision 144 - SAS practical 6628

- **Date:** 2026-10-11
- **Git commit:** `a80bd0e525d5f2a710a15f53d86a5e905b22b048`
- **Functional:** Yes
- **Change:** Add compact empire-cost/city-management context for expansion analysis without inferring player neglect or logging UI behavior.
  - - `GAME_RECORD_CITIES` now separates pre-city-modifier maintenance into distance, number-of-cities, colony and corporation components while retaining actual total maintenance, and counts zero-Food-surplus cities, cities with assigned specialists, their overlap, citizen/production automation, and cities whose maintenance is currently waived.
  - - Level-3 `GAME_RECORD_CITY` exposes the same maintenance decomposition, maintenance-waiver state and the two automation flags; existing Food surplus and specialist fields remain the authoritative city-level state.
  - - `GAME_RECORD_CITIES_DELTAS` adds actual total-maintenance change so periodic empire-cost movement is visible without comparing full aggregate rows manually.
  - - `GAME_RECORD_ECONOMY` now exposes gold-commerce/deal income, exact inflated costs, native unit cost/supply, city maintenance, civic upkeep and inflation rate. `inflatedCosts` is reconstructed from the existing gold-rate identity while the economy row reuses the player snapshot's already-computed gold rate, removing the former duplicate Python extra-expenses callback.
  - - Split the two longest recorder format strings into logical field groups using adjacent C++ literals; emitted rows remain byte-identical.
  - - These are direct current-state calculations/getters only. No persistent gameplay state, AI choices, RNG, screen-inspection telemetry or inferred "neglected for N turns" state is added; existing happiness timers, production target history and periodic city snapshots remain the appropriate evidence for those questions.
  - Developed with ChatGPT-5.6-Sol; reviewed and adjusted with GPT-6.1-Sol, from a Civ IV empire-management/administrative-burden telemetry audit.

### Revision 143 - SAS practical 6627

- **Date:** 2026-10-11
- **Git commit:** `f2e68580627b2e6754f0f6663b045210823a0615`
- **Functional:** No (code moved, same rows)
- **Change:** Centralize recorder-only chooser context, diplomacy/deal serialization, and resource-trade bookkeeping in `SASGameRecordLog.*` without changing emitted rows, AI choices, level gates, RNG, or gameplay behavior.
  - - Move technology/espionage chooser contexts into the recorder header; AI headers retain forward declarations.
  - - Centralize raw deal/trade-item/diplomacy-event formatting and deal-invalidation capture; existing gameplay call sites and pre-gates remain unchanged.
  - - Move bonus-trade initialization and winner/runner-up tracking onto its recorder-owned context without adding initialization when logging is disabled.
  - - Fold the Settler duplicate-destination wrapper into its recorder helper, retaining pre-dispatch timing because founding can consume the unit.
  - - Keep shared gameplay/BBAI utilities and local decision-data gathering at their existing sites. No row/schema changes beyond the revision marker.

### Revision 142 - SAS practical 6626

- **Date:** 2026-10-11
- **Git commit:** `93847322da1d5e9313f7e4e42d2f5ebfac715899`
- **Functional:** Yes
- **Change:** Preserve compact founded-site Food-support evidence and fresh quality for one cached alternative at level 2+, following the KI#144.3/KI#178.2/KI#144.4 Settler investigations.
  - - `GAME_RECORD_CITY_SITE_FOOD_SUPPORT` records player-known 3/6/10/14 worked-plot budgets for the founded site and, when present, the first cached alternative: value-ranked potential/natural Food surplus, food-ranked selected-potential surplus, projected unsupported worked value, and the applied capital Food-support adjustment. City-center yields are free; consumption uses the current engine define.
  - `evaluationAvailable=0` marks a rejected/incomplete rescore; `coreAvailable=0` marks insufficient accepted non-home plots, whose zero surplus placeholders are unavailable. A measured surplus of `-1` is valid; `unsupportedProjectedScore=-1` means the comparison is unavailable/infeasible.
  - Budgets measure sustain-only capacity, excluding growth paths, health/happiness, technology timing and empire-wide shared-plot allocation. Food ranking reorders selected improvements rather than finding the absolute maximum Food; projected gaps are explanatory scores, not additional penalties.
  - - `GAME_RECORD_CITY_SITE_ALTERNATIVE_QUALITY` compares one alternative's cached value with its fresh score and 1/2/3/6/10/14 plot-value distribution under the same player-known, planned-site-ignoring settings. It is not a path-tested winner or the original decision score.
  - - The Settler investigations showed that cached rankings and larger-core Food gaps need this context before implying a bad founding choice; numerical examples remain in the referenced KIs. Exhaustive candidate histories and detailed resource components remain BBAI diagnostics.
  - - All added work remains behind the existing pre-founding level-2 gate: reuse the founded site's player-known pass and rescore at most one alternative; periodic snapshots do no additional evaluation. No new XML settings, serialized state, AI decisions or RNG draws are introduced.
  - Developed with GPT-6.1-Sol, building on ChatGPT-5.6-Sol and GPT-6.1-Sol's Settler investigation.

### Revision 141 - SAS practical 6617

- **Date:** 2026-10-10
- **Git commit:** `dcf1bb459586b5a9a27dfaf5f158a1f9e6293a29`
- **Functional:** Yes
- **Change:** Persist and emit exact save-checkpoint identity without adding another autosave system or guessing native Civ4 filenames.
  - Every `CvGame` serialization embeds a private checkpoint trailer only in the serialized copy of game script data; the trailer is stripped immediately when loading, so Python-visible `getScriptData()` remains unchanged. Checkpoint persistence is independent of SASGameRecord logging so archival saves created with logging disabled remain identifiable later.
  - The checkpoint records saved turn/elapsed turn, millisecond UTC and both authoritative RNG states, while existing initial map/sync seeds identify the game lineage.
  - At level 1+, `GAME_RECORD_SAVE_CHECKPOINT_SERIALIZED` records the checkpoint as serialization occurs and `GAME_RECORD_SAVE_CHECKPOINT_LOADED` exposes the same stable `checkpointId` after a later load. Native Civ4 filenames remain unknown at this boundary and therefore keep `filenameKnown=0` rather than being inferred.
  - SASFastSave always passes its already-chosen basename/reason into the DLL around the synchronous save; fast-save checkpoints therefore carry `kind=SAS_FAST_SAVE`, `filenameKnown=1`, `reason` and `originalBasename` without duplicating Python filename construction, even if SASGameRecord is disabled when the save is created.
  - Disabled logging skips only the `GAME_RECORD_SAVE_CHECKPOINT_SERIALIZED` output. Loading always extracts any valid current-format trailer to keep Python-visible script data unchanged; if logging is enabled for that later session, the loaded checkpoint can then be reported. Saves without a valid trailer report `available=0`; earlier draft formats are not supported.

### Revision 140 - SAS practical 6616

- **Date:** 2026-10-10
- **Git commit:** `2ffe5568570ef82aa0d514cb316db790e6c6c9bf`
- **Functional:** Yes
- **Change:** Maintained shared first-city scouting expected-gain summaries and the optional linear-opportunity output only when Settler BBAI level 2+ or SASGameRecord level 2+ consumes them; recorded fields and AI decisions are unchanged.
  - The gated values feed `scoutExpectedGain`, `bestScoutExpectedGain` and `scoutOpportunityLinearPercent` in `GAME_RECORD_AI_FIRST_CITY_SCOUT_STEP` and `_SCOUT_END`.
  - With both off, `SAS_getFirstCityScoutRemainingOpportunityPercent` no longer computes the linear-opportunity output.

### Revision 139 - SAS practical 6615

- **Date:** 2026-10-10
- **Git commit:** `38aba896ef201c61bfc2a43f963a5ac105cc42d0`
- **Functional:** Yes
- **Change:** Added compact realized Settler-scout provenance and rare loaded-transport defender-selection diagnostics without changing AI or combat behavior.
  - Settler scouting now preserves only realized actions rather than BBAI's rejected-candidate search:
  - - `GAME_RECORD_AI_FIRST_CITY_CORE_SCOUT_STEP` records the bounded stronger-growth-core investigation that can begin a capital search.
  - - `GAME_RECORD_AI_FIRST_CITY_SCOUT_STEP` records chosen capital-scout moves with the already-computed settle-now quality, information/upside and delay terms.
  - - `GAME_RECORD_AI_FIRST_CITY_SCOUT_END` records stops caused by the hard deadline, low expected upside, or absence of a safe scout step.
  - - `GAME_RECORD_AI_SETTLER_FOG_SCOUT_STEP` separately records later promising-fog detours with the selected-site versus scout-site evidence that caused the move.
  - At level 3, `GAME_RECORD_NAVAL_TRANSPORT_DEFENDER_SELECTION` is emitted only when a sea attack selects among at least two eligible defenders and at least one is carrying cargo.
  - The row preserves the chosen ship and best alternative with damage, level/experience/leader state, cargo count/asset value, LFB defender odds/rank, value-adjustment applicability, relative-value/healer/defensive adjustments and the explicit cargo-protection penalty.
  - It is deliberately diagnostic-only: transported cargo is already excluded from defender candidates and inherited K-Mod LFB already applies loaded-transport protection, so an external report alone is not evidence for changing defender choice.

### Revision 138 - SAS practical 6611

- **Date:** 2026-10-10
- **Git commit:** `2cfce0006eacdadca77c5ab7601287622ca6661f`
- **Functional:** No (comment reflow)
- **Change:** Reflowed AdvCiv-SAS custom prose comments in recorder implementation, declarations, call sites and checker code at logical sentence boundaries as part of the shared source-comment maintenance pass.
  - Preserves technical wording, credits and KI references while separating substantial sentences and joining arbitrary physical wraps. Recorder fields, recording conditions and emitted rows are unchanged; this revision signals the intentional recorder-related code-comment update.

### Revision 137 - SAS practical 6601

- **Date:** 2026-10-08
- **Git commit:** `124cfe178cf1fc151e79faa0f9d62f79ea15cce0`
- **Functional:** Yes
- **Change:** Following the KI#505.2 Found-logging fix/refactor, review of the resulting diagnostic sample exposed a remaining SASGameRecord gap: later site values did not preserve the original decision that sent a Settler there. Added one compact founding-target decision row to bridge assignment-time values to later founding-time values.
  - `GAME_RECORD_AI_SETTLER_SITE_DECISION` records level-2+ ordinary `AI_found` destination assignments and retargets, suppressing repeated travel toward the same active target. ChatGPT-5.6-Sol's validation-log review found changed cached values in 31 of 62 matched later foundings, ranging from -720 to +800; preserving the original decision therefore makes later founding-time values interpretable.
  - It reuses computed raw/scenario-adjusted/path-adjusted scores, path turns and safety, plus maintained shortlist/cache and previous-target context, without additional evaluation, pathfinding or RNG. Logging-only winning-score copies are captured only when level-2+ recording is enabled.
  - Current-plot rechecks are identified separately; `pathAdjustedScore=-1` means no path-adjusted comparison was used.
  - The row captures intent before mission dispatch; actual founding remains recorded separately.
  - Shortlist counts and rejected-candidate reasoning were deliberately not added: they describe the candidate search, which BBAI already covers, rather than the original chosen destination missing from this compact history. Further recorder fields should address a demonstrated missing-history case rather than duplicate detailed BBAI traces.

### Revision 136 - SAS practical 6600

- **Date:** 2026-10-08
- **Git commit:** `89a9db59b34b98a14fe7a9e5f9c08acab9a523d8`
- **Functional:** No (labels and types, same format)
- **Change:** Labeled the recorder's existing known-map and true-map founding rescores for the Found diagnostic redesign, and clarified their hypothetical context. See KI#505.2.
  - The recorder retains its existing comparison calculations and row layout. Their evaluator traces now use typed contexts converted to `RECORD_KNOWN_MAP_COMPARISON` and `RECORD_TRUE_MAP_COMPARISON` only during enabled output, while ordinary Found diagnostics capture actual evaluations separately.
  - The revision records the intentional recorder implementation/comment update; it does not signify a new serialized format.

### Revision 135 - SAS practical 6599

- **Date:** 2026-10-07
- **Git commit:** `7c684d203aae30dfc6c8ec15dd1c2179ff1b0463`
- **Functional:** No (logging guard layout only)
- **Change:** Normalized simple explicit diagnostic logging guards and short log-call layout after the caller pre-gating pass.
  - One-statement BBAI/SASGameRecord/domain logging guards now keep the explicit logging pre-gate and log-call head together, while long argument tails remain multiline. The formatter recognizes logging families rather than only `logBBAI`, but intentionally leaves semantic-only inner predicates, inherited `IFLOG` control flow, and UWAI's separate report system unchanged.
  - This is formatting/tooling only: statement ordering/behavior, emitted SASGameRecord rows, and log-level semantics are unchanged.

### Revision 134 - SAS practical 6598

- **Date:** 2026-10-07
- **Git commit:** `6b90bb0070a1640f6117e370ed4867141ebbfa5c`
- **Functional:** Yes
- **Change:** Led independent BBAI/SASGameRecord diagnostic conditions with their cached logging gates and added conservative pre-gate/formatting review helpers.
  - Disabled diagnostics now short-circuit before unrelated semantic checks wherever the predicates are independent, while existing outer gates continue to skip whole logging-only scans without duplicating per-call checks. This is a pre-gating/readability optimization only: emitted SASGameRecord rows and log-level semantics are unchanged.
  - The accompanying advisory helpers detect obvious missing/late caller gates and compact simple explicit logging pre-gates without rewriting semantic-only branches or making heuristic style checks blocking CI. Inherited `IFLOG` control-flow macros and UWAI's separate report system remain intentionally outside this revision for dedicated follow-up passes.

### Revision 133 - SAS practical 6588

- **Date:** 2026-10-06
- **Git commit:** `688c7bc797821ef641e6ba5cd5ef0d967b586901`
- **Functional:** Yes
- **Change:** Aligned production-upgrade telemetry with the KI#882 repair of an inherited BtS destination-production overwrite.
  - Obsolete-unit production now accumulates into an upgrade target instead of replacing production already stored there. `PRODUCTION_UPGRADED` and interval production-flow rows consequently report destination production preserved by the repair rather than obsolete overwrite-loss fields; the existing level gates and upgrade scan remain unchanged.
  - See [KI#882](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-882).

### Revision 132 - SAS practical 6587

- **Date:** 2026-10-06
- **Git commit:** `e3d8fe69e2ea7c6479693d70ee95075a1a66deff`
- **Functional:** Yes
- **Change:** Added one cheap authoritative completed-turn marker at every enabled level and clarified recorder evidence semantics after a full backlog audit.
  - `GAME_RECORD_TURN_COMPLETED` is emitted once at the end of each fully processed game turn, after autoplay/synchronization cleanup and the level-3 RNG/state checkpoint when present, but before `incrementGameTurn`.
  - This gives level 1/2 truncated or crashed records the same unambiguous last-completed-turn boundary without adding a snapshot, state scan, pathfinding, RNG, or other expensive work; level 3 keeps the uniform marker beside its richer checkpoint.
  - Consumer guidance now explicitly distinguishes exact/realized rows from snapshots/checkpoints and derived diagnostic context rather than widening every runtime row with repeated metadata. The corresponding build check pins the completion marker to its authoritative `CvGame::doTurn` position.

### Revision 131 - SAS practical 6585

- **Date:** 2026-10-06
- **Git commit:** `fdcd91c772f0038430f64288a8d04cc0c9aa5a8f`
- **Functional:** Yes
- **Change:** Added compact Great-Merchant trade provenance and tightened recurring C++ GlobalDefine caching.
  - Level-2 Great Person decision rows now preserve the winning Trade Mission city's raw gold, full path length, final target versus current waypoint, and the already-used commerce/continuation/random factors behind the transformed Trade score. Completed Trade Missions additionally record the live trade-profit and unit-formula components needed to explain the final gold payout.
  - The recorder reuses the existing AI scan and computed values: no candidate dump, repeated valuation/pathfinding, or additional synchronized RNG is introduced, and realized payout anatomy is gathered only for completed level-2+ missions.
  - Recurring recorder paths now cache stable string-backed GlobalDefine lookups when repeated name lookup would otherwise be paid for each city/action (including `TEMP_HAPPY` and `CAPITAL_TRADE_MODIFIER`). Enum-backed `CvGlobals` define reads remain direct because that overload already uses the global integer cache; one-shot or intentionally mutable reads remain uncached.

### Revision 130 - SAS practical 6584

- **Date:** 2026-10-06
- **Git commit:** `bc01b185a11cb546696af3904d459dd454c74d8c`
- **Functional:** Yes
- **Change:** Added compact realized AI building-choice history after the building-value and production-policy audit replaced broad hard gates with inherited valuation plus targeted cures.
  - At level 2+, `GAME_RECORD_PRODUCTION_FLOW` now aggregates actual AI building commitments by loaded building type, chooser origin, regular/National/Team/World-Wonder category, stored/required production and a compact overlapping `aiBuildingChoiceEffects` vocabulary.
  - Effects distinguish actual health-food relief and starvation prevention, happiness relief, food retention, maintenance/trade/production effects, Government Centers/Palaces/National-Park-style buildings, defense, military/domain production and free experience without widening the interval row for every future mechanic.
  - The two full validation runs showed that a separate current-health-relief family was structurally identical to health-food relief, so revision 130 retains only the latter.
  - At level 3, `GAME_RECORD_AI_BUILDING_CHOICE` preserves each realized commitment's helper/direct origin, readable and numeric focus, selected same-pass score when available, actual production progress and city food/happiness/health/maintenance state, projected happiness and both actual-current-bonus and AI-assumed-strategic health changes, loaded-XML yield/commerce/domain/military/economic effects, unit-combat experience, bonus-specific production modifiers and improvement-granted free-specialist potential.
  - Palace choices additionally identify the current capital being replaced. Helper-only max-turn/threshold/odds/random fields are explicitly `-1` for direct chooser origins rather than overloading one field with unrelated branch-local meanings.
  - Direct border-culture, proactive-fortification and opportunistic-Wonder branches are included because they bypass `AI_chooseBuilding`.
  - The recorder reuses the required chooser pass, its winning score and real RNG result. It does not repeat candidate building valuation, placement comparison, threat search, rank refresh or RNG; rejected candidates and exact inherited value-component attribution remain in BBAI.
  - Every choice call is explicitly pre-gated at the caller: level 2 owns aggregation, level 3 alone constructs readable focus/detail strings, and the emitter intentionally performs no hidden log-level guard/assert. This keeps disabled-path cost and future contract regressions visible at call sites.
  - While adding the shared focus vocabulary, the inherited local `BUILDINGFOCUS_*` preprocessor constants were replaced with an ordinary local enum and one canonical focus descriptor table, paralleling the earlier AI-strategy diagnostic macro cleanup while keeping the private building-choice mask inside `CvCityAI`.
  - The same audit consolidated AI-strategy values and raw names into one shared descriptor table. SASGameRecord state hashes, periodic strategy checkpoints, exact strategy-transition rows and the existing strategy UI now iterate that table instead of maintaining separate lowest/highest-bit ranges; adding a future strategy therefore has one canonical diagnostic registration point.
  - Corrected revision-provenance validation to use the repository's canonical default-branch ancestry instead of feature-branch `HEAD`. This preserves the real mainline hash when a feature branch contains a rewritten or cherry-picked counterpart; local checks visibly abstain from ancestry validation when the default branch is unavailable.

### Revision 129 - SAS practical 6581

- **Date:** 2026-10-02
- **Git commit:** `a3292818a85573483763800cc87f0714e92c74f6`
- **Functional:** No (CI checker only)
- **Change:** Added a full-history CI check that recorded revision commit hashes remain ancestors of the checked source, and that hashes from the explicit-marker era identify a source with the matching revision.
  - Only the latest entry may remain pending, since a commit cannot contain its own final hash; finalized older entries must resolve after amend/rebase.
  - Strengthened the existing revision/documentation check to reject malformed headings and incomplete latest-entry metadata, with regression tests for a source-only bump, a missing history entry and a stale emitted revision example.

### Revision 128 - SAS practical 6577

- **Date:** 2026-09-26
- **Git commit:** `f48b79828be7be2ea0e6832d066ea7da4bda6c82`
- **Functional:** Yes
- **Change:** Replaced named metal/mount context in AI bonus-trade and tribute decisions with the buyer's shared player-specific ordinary and short-term trade marginal bonus values, while retaining `iAIObjective` as explicit manual XML-policy context.
  - The new fields follow current civilization unlocks, technology readiness, substitutes, obsolescence, health and happiness instead of assuming fixed Copper/Iron/Horse/Camel/Elephants families.
  - The obsolete named-resource configuration was removed after its final gameplay consumer became XML-driven too; `iAIObjective` remains visible because nonzero values now provide an additive shared author/mod-mod override.

### Revision 127 - SAS practical 6576

- **Date:** 2026-09-25
- **Git commit:** `cbdc0dd36c778c694fa8eb5faf62210981c89bb9`
- **Functional:** Yes
- **Change:** Added compact per-player/per-turn completed Worker-build history so improvement churn and irrigation outcomes remain reconstructible between periodic territory snapshots.
  - At level 2+, `GAME_RECORD_WORKER_BUILDS_COMPLETED` aggregates the exact realized Builds and improvement transitions, separating new improvements, outright removals and replacements, with replacements also split into worked versus unworked plots.
  - It also retains direct/within-5-turn completed reversals observed from replacement history available in the current log session, route changes, feature removals, BFC/bonus context, matching bonus-improvement results, irrigation-carrier results and losses, and XML-defined maturation-chain results/replacements.
  - The reversal fields are per emitted player/turn row rather than cumulative session totals; pre-load replacement history is intentionally not invented.
  - One row covers all Builds completed by one player in a turn; rejected candidates and numeric AI scoring remain in dedicated BBAI diagnostics.

### Revision 126 - SAS practical 6569

- **Date:** 2026-09-25
- **Git commit:** `6a2f1747805760d905517f0581f689eb80b2027e`
- **Functional:** Yes
- **Change:** Expanded broad settlement, vassal-freedom and exact-battle context without copying detailed BBAI decision spam.
  - At level 2+, new `GAME_RECORD_CITY_SITE_QUALITY` rows describe only the site actually founded: coastal/known-versus-omniscient-seafood/area/nearest-city context plus player-known and diagnostic-omniscient founding-time rescored values and `best1/2/3/6/10/14` BFC quality. The existing `GAME_RECORD_CITY_SITE_CHOICE` remains authoritative for the cached shortlist/rank context that led to founding.
  - One-per-session `GAME_RECORD_VASSAL_RULES` records the loaded freedom thresholds and native master-land semantics. `GAME_RECORD_VASSAL_STATUS` records active relationships at creation and periodic team snapshots with current/stamped land, population ratios, capitulation state and the native relative-size/loss-rule results.
  - At level 3, exact lethal/nonlethal battle rows also retain the attacker's pre-combat origin and separate river-crossing/amphibious condition-versus-penalty facts. Level-2 luck-only tracking performs no extra tactical-context work.

### Revision 125 - SAS practical 6567

- **Date:** 2026-09-23
- **Git commit:** `6cb9809003a45d95e7fdb0182f42134c7d3247ba`
- **Functional:** Yes
- **Change:** Routed final SASGameRecord emission through the shared literal-safe diagnostic log boundary so already-formatted percent signs cannot be reinterpreted by Civ4's EXE logger.
  - `emitSASGameRecordLine` now uses `logSASDiagnosticLiteralLine`, shared with BBAI. The helper doubles each literal `%` only after the recorder's own `CvString::formatv`/row assembly is complete, so dynamic text or future fields containing percent signs reach the log literally rather than becoming a second printf conversion.
  - This changes no GameRecord schema and adds no work while SASGameRecord is disabled; it hardens only enabled diagnostic emission. Structured fields should still prefer explicit names such as `Percent`/`X100` where that is clearer for machine readers, but that convention is no longer relied upon for memory safety.
  - See also [KI#375.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-375.3).

### Revision 124 - SAS practical 6565

- **Date:** 2026-09-23
- **Git commit:** `0e0379b78b74cd03827feb1ed1ed94d0b5b93c75`
- **Functional:** Yes
- **Change:** Generalized periodic territory irrigation reporting from hardcoded Farms to every improvement whose loaded XML sets `bCarriesIrrigation`, and added compact city-network component rows.
  - `GAME_RECORD_TERRITORY_DEVELOPMENT` now reports irrigation carriers and their irrigated/dry, bonus, BFC, suburb and by-improvement breakdowns. This matches the Worker evaluator's XML-driven irrigation model, so mod-added food, production or commerce carriers remain visible without new C++ type branches.
  - The same existing territory scan also splits routes on Worker-developable land into periodic BFC and suburb counts, deltas, percentages and route-type lists, making useful city development distinguishable from outer-territory routing.
  - New `GAME_RECORD_CITY_NETWORK` rows directly list all known cities sharing each `CvPlotGroup` that contains one of the player's cities, along with component plot, route, river-network and terrain-network composition.
  - The implementation reuses the existing expansion map scan and performs no diagnostic pathfinding; conduit counts describe infrastructure present in the connected component rather than claiming an exact mode for every city pair.

### Revision 123 - SAS practical 6552

- **Date:** 2026-09-21
- **Git commit:** `37448599d5f14a155645fe08838df74f41f9db82`
- **Functional:** Yes
- **Change:** Added bounded level-3 checkpoint-plus-delta encoding for the five largest repetitive periodic city-detail families while retaining ordinary full rows as self-contained recovery points.
  - `GAME_RECORD_CITY`, `GAME_RECORD_CITY_DEVELOPMENT`, `GAME_RECORD_CITY_HAPPINESS`, `GAME_RECORD_CITY_HEALTH`, and `GAME_RECORD_CITY_BUILDINGS` now emit a full row on the first observation of each city/family in a log session and every tenth observation thereafter.
  - Intermediate `*_DELTA` rows keep `(player, cityId)`, `previousTurn`, `fullBaseTurn`, `changed`, and only serialized fields that changed.
  - New/load log rolls clear every chain; a lifecycle generation guard prevents reused/reacquired city identities from inheriting stale state. `GAME_RECORD_CITY_TRADE_PARTNERS` deliberately remains full because its small payload became larger with delta metadata.
  - The level-3-only compressor runs after the ordinary city snapshot is already computed/formatted, so levels 0-2 add no city scan, AI query, pathfinding, or RNG work.
  - `LLM_Helpers/diagnostics/expand_sasgamerecord_city_deltas.py` is the strict reference expander: it validates `previousTurn`/`fullBaseTurn`, fails closed on missing bases/links, copies unrelated rows byte-for-byte, and restores the five encoded families to ordinary full rows for older/simple consumers.
  - Runtime validation used the actual revision-123 C++ output: 14,835 delta rows and 2,200 full city-detail checkpoints compressed a 59,726,600-byte expanded record to 53,805,598 bytes, saving 5,921,002 bytes (about 9.9% overall).
  - Against the revision-122 same-parent control, all 425 state checkpoints, all 425 gameplay-significant RNG checkpoints, and all 37,458 pre-existing factual actions matched after ignoring timing/sequence-only fields.
  - Expansion reproduced the logical city-detail history; its byte-level comparison also exposed a separate pre-existing exact-boundary `CvString::formatv` termination defect, left for a dedicated source fix rather than mixed into this format revision. See also [KI#375.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-375.2).

### Revision 122 - SAS practical 6551

- **Date:** 2026-09-21
- **Git commit:** `21c841ea2b4d431c130489bc0410e3d26a3e326a`
- **Functional:** Yes
- **Change:** Bundled small SASGameRecord consumer/reproducibility improvements after the broad AI-intent sweep reached saturation: richer opt-in multi-GPU display topology, self-locating structured text-map frames, and explicit supported-scope/parser guidance.
  - Level-3 `GAME_RECORD_DISPLAY_CONTEXT` now preserves the number of non-mirroring Windows display adapters, desktop-attached-adapter count, recognized vendor-family count, Windows-primary adapter vendor and the existing deduplicated vendor-family list.
  - This makes hybrid/multi-GPU support cases such as Intel + NVIDIA laptops distinguishable and can help explain graphics/performance anomalies when multiple adapters or drivers coexist (for example a less-suitable or problematic adapter being selected), without recording GPU model names or claiming that the Windows-primary adapter is necessarily the exact Direct3D adapter Civ4 selected.
  - Levels 0-2 retain stable placeholder fields and pay no adapter enumeration.
  - Structured `GAME_RECORD_MAP_ASCII_LEGEND`, `GAME_RECORD_MAP_ASCII_LAYER_BEGIN`, `GAME_RECORD_MAP_ASCII_LAYER_END` and map-config-error rows now repeat `turn`, matching the existing map-block begin/end chronology and making grep/parser slices self-locating without decorating or widening the raw fixed-width `|...|` drawing rows.
  - Consumer notes document player-local city/unit ID namespaces, field-specific `-`/`-1` semantics, the choice to keep static schema guidance in docs/source rather than emit an exhaustive runtime manifest, and the deliberate scope boundary that full causal war-plan provenance follows supported foreground UWAI rather than inherited K-Mod/Legacy compatibility modes.
  - No gameplay, synchronized RNG, pathfinding or AI valuation is changed.

### Revision 121 - SAS practical 6526

- **Date:** 2026-09-20
- **Git commit:** `873f0e52db90c8a59576dc4331826646b201d587`
- **Functional:** Yes
- **Change:** Added compact level-2 `GAME_RECORD_AI_SPACESHIP_LAUNCH_DECISION` provenance for realized AI spaceship launch timing.
  - The row distinguishes launches made after reaching 100% success from the native urgent-rival override that can launch below 100% when the nearest rival spaceship is due at or before our own travel delay.
  - It preserves the selected victory, live launch-success percentage, nearest rival team/countdown and whether that rival deadline is at or before our arrival threshold immediately before `launch()` mutates the team's victory countdown/can-launch state. The following factual launch row remains authoritative for our exact travel time.
  - Recording reuses `AI_launch`'s existing nearest-rival scan and retained gate values and performs no extra rival scan, spaceship valuation or synchronized RNG. With logging disabled, the urgent-rival route still skips the launch-success project scan exactly as before.
  - Level 2 performs that scan only when needed to classify a realized urgent launch. Existing `SPACESHIP_LAUNCHED` remains authoritative for the actual post-launch countdown, arrival turn and component state; deeper spaceship strategy remains BBAI/source-analysis territory.

### Revision 120 - SAS practical 6525

- **Date:** 2026-09-20
- **Git commit:** `42c5fb7554dfce7d223fc71bd8adef7afb3648de`
- **Functional:** Yes
- **Change:** Added compact level-2 `GAME_RECORD_AI_RELIGION_SPREAD_TARGET` provenance for realized/new Missionary religion-spread destinations and Missionary airlift reroutes.
  - Ordinary land targeting preserves the selected religion/city, target scope/player, already-computed player multiplier, path turns and final target score only when `AI_spreadReligion` assigns a new or different `MISSIONAI_SPREAD` destination. Continuing the same long-lived destination stays silent, and the eventual `RELIGION_SPREAD_ATTEMPT` remains authoritative for the actual spread outcome.
  - The same row preserves the realized target/score when `AI_spreadReligionAirlift` deliberately reroutes a Missionary by air. No religion/player/city multiplier decomposition, rejected-target list, target search, pathfinding or RNG is repeated solely for recording; deeper spread-target scoring remains UnitAI/BBAI/source-analysis territory.

### Revision 119 - SAS practical 6524

- **Date:** 2026-09-20
- **Git commit:** `8a9b6393a942851a05ca6b0086478523460082c5`
- **Functional:** Yes
- **Change:** Added compact level-2 `GAME_RECORD_AI_COLONY_SPLIT_DECISION` provenance for realized AI colony / split-empire decisions.
  - The row distinguishes ordinary positive-value colony creation from UWAI's unique forced pre-capitulation colony-liberation path. It preserves the selected area's already-computed aggregate `AI_splitEmpireValue` together with its pre-transfer city/population scale and the parent's total city/population context before `splitEmpire()` moves the cities and obscures that decision boundary.
  - Recording is reached only after the native positive-value/forced gate and `canSplitArea` checks select the area, immediately before the committed split. The recorder does not rerun `AI_splitEmpireValue`, rescan candidate areas, or duplicate the downstream player/vassal/city/unit consequences; detailed split-value components remain BBAI/source-analysis territory.

### Revision 118 - SAS practical 6523

- **Date:** 2026-09-20
- **Git commit:** `409944dbf0748f03f730afe7688956e5e3426f16`
- **Functional:** Yes
- **Change:** Added compact level-2 `GAME_RECORD_AI_DRAFT_DECISION` provenance for realized AI city conscription.
  - The row distinguishes turtle-strategy drafting, local-danger drafting when nearby enemy attack strength exceeds local defense, the final non-critical randomized/value route, and the existing forced-caller API exit.
  - Ordinary decisions preserve the already-computed conscript unit/population cost, danger and land-war state, good-value/excess-population context, poor worked plots, happiness allowance, unit-cost pressure, and the trigger-specific local-strength or `AI_buildUnitProb` input.
  - Recording is reached only immediately before an actual `conscript()` call. Rejected/no-draft city turns remain intentionally unlogged; the live poor-plot count is cached once and reused by gameplay/BBAI/recorder consumers; and no draft valuation, local-strength query or synchronized RNG is repeated solely for recording.
  - Validation also exposed an older factual-source ambiguity: `CvPlayer::splitEmpire` creates free colony defenders through the same `initConscriptedUnit()` helper, so they had been counted and labeled as ordinary conscription.
  - Unit-completion provenance now uses explicit `PRODUCTION`, `CONSCRIPT` and `COLONY_FREE_DEFENDER` sources; level-2 production flow keeps separate colony-defender count/material/type buckets, while true `AI_doDraft` rows continue to pair with `UNIT_COMPLETED source=CONSCRIPT`.

### Revision 117 - SAS practical 6522

- **Date:** 2026-09-20
- **Git commit:** `5aa5122bee1e089e723de0926a0572209673b0a3`
- **Functional:** Yes
- **Change:** Added compact level-2 `GAME_RECORD_AI_HURRY_DECISION` provenance for realized AI/automated-governor city hurries.
  - The row distinguishes panic-forced hurries, population whipping that immediately relieves unhappiness or food loss, and ordinary unit/building value decisions.
  - Value-based rows preserve the already-computed subjective population/gold costs, final target value, valued overflow and value-minus-cost margin together with live happiness/food context; the following `CITY_HURRIED` action remains authoritative for the actual production/population/treasury/anger mutation.
  - Recording is reached only immediately before an actual `hurry()` call. Rejected hurry types remain intentionally unlogged, no target/building valuation or synchronized RNG is repeated solely for recording, and ordinary no-hurry city turns pay no recorder-only state collection.

### Revision 116 - SAS practical 6521

- **Date:** 2026-09-20
- **Git commit:** `7b12ec59733e99164ea2badfeac4d35420a97be3`
- **Functional:** Yes
- **Change:** Added compact level-2 `GAME_RECORD_AI_VASSAL_RESOURCE_TRIBUTE` provenance for the master's automatic vassal-resource chooser.
  - The row preserves the selected missing resource and its already-computed `AI_bonusTradeVal` together with the runner-up/value margin and eligible-candidate count.
  - This chooser is separate from ordinary negotiated resource trading: after other diplomacy gates, the master scans resources its vassal can provide, requires the master to have none, and deterministically chooses the highest-valued tradeable resource.
  - For an AI vassal, the row is emitted immediately before the existing one-sided resource deal. For a human vassal, `delivery=HUMAN_POPUP` records the selected tribute request before `BUTTONPOPUP_VASSAL_GRANT_TRIBUTE`; a later transfer still depends on the human response.
  - Candidate/runner-up bookkeeping is level-2-only, every `AI_bonusTradeVal` result is reused from the native scan, and no resource valuation, tradeability query, counterproposal or synchronized RNG is added solely for recording.

### Revision 115 - SAS practical 6518

- **Date:** 2026-09-20
- **Git commit:** `f3cf0b1a0a8f07110e2850188f8b25d93402e136`
- **Functional:** Yes
- **Change:** Added compact level-2 realized `GAME_RECORD_AI_MAP_TRADE_DECISION` provenance for proactive AI map swaps.
  - The row preserves the two live pre-exchange `AI_mapTradeVal` results: how much the proposer values the target map and how much the target values the proposer map. It also records their value advantage and the strict `DIPLOMACY_VALUE_REMAINDER` threshold applied to the target's received-map value.
  - A final `MAPS <-> MAPS` package cannot reconstruct those inputs because implementing the deal reveals both maps and changes subsequent map valuation. Existing generic `CONTACT_TRADE_MAP`/deal actions remain authoritative for delivery and payload.
  - The native contact roll, bilateral trade-denial checks, two map valuations and acceptance inequalities remain unchanged, and no map valuation or synchronized RNG is repeated solely for recording.

### Revision 114 - SAS practical 6516

- **Date:** 2026-09-20
- **Git commit:** `8af8c0f70bc2cbc8bf6d0efaab1f28f35031a6cd`
- **Functional:** Yes
- **Change:** Added compact level-2 realized `GAME_RECORD_AI_VASSALAGE_DECISION` provenance for AI-originated vassalage and capitulation.
  - The row distinguishes ordinary `AI_doDiplo` voluntary-vassal contact, UWAI's `tryFindingMaster` third-party protector path, and legacy/UWAI capitulation to the current enemy. It preserves the enemy/war-age context where applicable, the live voluntary-contact probability multiplier/rank inputs, human-capitulation counterproposal result, and final AI-gives/AI-receives package.
  - Automatic colony/system vassalage is intentionally excluded because it is not an AI diplomatic decision. Existing generic contact/deal/vassalage actions remain authoritative for delivery and state transition, detailed UWAI protector/capitulation reasoning remains in BBAI, and no denial, target search, counterproposal or synchronized RNG is repeated solely for recording.

### Revision 113 - SAS practical 6514

- **Date:** 2026-09-20
- **Git commit:** `0372d02af23b9eb891d1ec7053f0b54c7f5225b4`
- **Functional:** Yes
- **Change:** Added compact level-2 realized `GAME_RECORD_DEAL_INVALIDATION` provenance for automatic `CvDeal::verify()` teardown.
  - The row distinguishes a resource-supply deficit, lost trade network, giver- or recipient-side resource obsolescence, AdvC's broke-GPT enforcement, and ordinary peace-treaty expiry. It preserves the exact first failing direction/item plus already-live bonus-count or GPT gold/rate boundary where applicable.
  - Existing `DIPLO_DEAL_ENDED` actions remain authoritative for the ended deal payload. The live validity tests retain their inherited short-circuit order, and no bonus/network/obsolescence/gold-rate/treaty query or synchronized RNG is repeated solely for recording.

### Revision 112 - SAS practical 6512

- **Date:** 2026-09-19
- **Git commit:** `6784e785cb05d6028454a0dc96a1def3878b286d`
- **Functional:** Yes
- **Change:** Added compact level-2 realized `GAME_RECORD_AI_DEAL_CANCELLATION_DECISION` provenance for AI deal teardown/renegotiation decisions in `AI_checkCancel` and the later per-rival GPT-cap pass.
  - The row distinguishes offer-rejection renegotiation, dual-agreement denial, outgoing-resource denial, an incoming resource no longer needed, and GPT-limit cancellation. It preserves the triggering trade item/denial when one exists, the static 20%/40%/immediate dual-denial cancellation chance, and the already-live GPT overdraft/deal amount boundary.
  - Existing `DIPLO_DEAL_ENDED` actions remain authoritative for the ended deal payload. No offer valuation, denial/resource query, GPT-cap query or synchronized RNG is repeated solely for recording.

### Revision 111 - SAS practical 6509

- **Date:** 2026-09-19
- **Git commit:** `3518d2d93b81fe89b212df40b4cc75dcb3fc8e8a`
- **Functional:** Yes
- **Change:** Added compact level-2 realized `GAME_RECORD_AI_TECH_TRADE_DECISION` provenance for the three live `CONTACT_TRADE_TECH` outcomes in `AI_doDiplo`: a directly acceptable randomized technology proposal, that same proposal after successful `AI_counterPropose` balancing, and AdvC's separate research-progress technology-for-gold purchase.
  - The row preserves the net live contact-probability multiplier and known-tech percentage, the pre-locus randomized receive-technology winner and its existing random score, whether that winner was suppressed by the master/vassal-locus preference, the already-selected high-progress fallback technology/raw research-point amount and whether locus policy suppresses it, and the main proposal's selected give technology/recipient-side trade values/value-match delta or the progress purchase's live receive-tech value/max-gold boundary.
  - Revision 100 remains authoritative for the final package, including counterproposal additions. No technology candidate scan, trade valuation, counterproposal search or synchronized RNG is repeated solely for recording.

### Revision 110 - SAS practical 6508

- **Date:** 2026-09-19
- **Git commit:** `2129ec3e1161b5d872d53e8a89328b844a34f624`
- **Functional:** Yes
- **Change:** Added compact level-2 realized `GAME_RECORD_AI_GIVE_HELP_DECISION` provenance for the three live `CONTACT_GIVE_HELP` algorithms in `AI_doDiplo`: relation-based resource aid, relation-based technology aid, and ordinary proactive technology aid.
  - The row preserves which algorithm produced the realized gift together with the already-selected random score and algorithm-specific live gate state: relationship direction and pre-gift bonus ownership for resource aid, tech-score ratio/gift probability for relation technology aid, and the contact-probability multiplier plus asset/attitude gate context for proactive technology aid.
  - Revision 100 remains authoritative for the actual gifted package. All specialized formatting/derived factual context is level-2 pre-gated, and no candidate scan, trade valuation or synchronized RNG is repeated solely for recording.

### Revision 109 - SAS practical 6503

- **Date:** 2026-09-19
- **Git commit:** `fbe6e098a3c0bc1efb7d2d18701a43641042f558`
- **Functional:** Yes
- **Change:** Added compact level-2 realized AI help/tribute request provenance around `AI_askHelp` and `AI_demandTribute`, complementing revision 100's final `CONTACT_ASK_FOR_HELP` / `CONTACT_DEMAND_TRIBUTE` packages with the live chooser state and caller origin that disappear afterward.
  - Help rows distinguish ordinary `AI_doDiplo` from UWAI `amendTensions`, retain the competing best city/technology and their live values, liberation context, whether the existing 2/3 city-preference roll was reached/passed, and the selected item.
  - Tribute rows preserve the same caller origin, `AIDemandTypes` route, minimum/final deal value, and the already-computed technology/map chooser context where meaningful; revision 87 remains authoritative for detailed resource-candidate selection.
  - Optional recorder contexts are supplied only at level 2+, and the helpers reuse existing live valuations/results without repeating candidate scans or synchronized RNG.

### Revision 108 - SAS practical 6500

- **Date:** 2026-09-19
- **Git commit:** `1c4cd80537b784a902896235d20833dfd672c7e1`
- **Functional:** Yes
- **Change:** Added one compact level-2 realized AI-to-human embargo-request provenance row that distinguishes ordinary `CONTACT_STOP_TRADING` initiation from the two intentional `AI_proposeJointWar` fallback redirects that revision 100's generic embargo subject cannot reconstruct.
  - The row records direct contact versus joint-war attitude/UWAI redirect origin, the actual current worst-enemy embargo target and team-attitude gap used by `AI_proposeEmbargo`, plus the already-selected joint-war target/score and cached UWAI denial when a rejected war request caused the fallback.
  - The generic revision-100 `CONTACT_STOP_TRADING` row remains authoritative for the actual embargo subject. Recording occurs only after the existing embargo helper has succeeded; direct calls add no chooser work, and the UWAI path merely retains the denial result it already computes rather than evaluating it twice.

### Revision 107 - SAS practical 6499

- **Date:** 2026-09-19
- **Git commit:** `067d8ed44e57c3c5db3e6c0ecad57639a65ba276`
- **Functional:** Yes
- **Change:** Added one compact level-2 realized AI-to-human joint-war request row at `AI_proposeJointWar`, complementing revision 100's generic `CONTACT_JOIN_WAR` subject with the live cadence and target-selection rationale that cannot be reconstructed afterward.
  - The row preserves the shared-war-adjusted mean war age used to scale contact probability, personality contact divisor, selected enemy's combined random/war-duration score and derived random component, selected-war age, the human team's peace counter with that target, and whether UWAI's reasonableness screen was active.
  - It emits only after the existing attitude/UWAI gates have accepted a real request and derives cheap current counters immediately before diplomacy begins; no contact roll, recent-peace gate, target RNG or UWAI denial evaluation is repeated.

### Revision 106 - SAS practical 6498

- **Date:** 2026-09-19
- **Git commit:** `edd5314594c785f02e5d13b79b5e93583cbae6cf`
- **Functional:** Yes
- **Change:** Added one compact level-2 realized AI joint-war-hiring provenance row at `AI_proposeWarTrade`, complementing revision 100's generic `CONTACT_JOIN_WAR` package with the live target-selection and payment rationale that cannot be reconstructed afterward.
  - The row records full-UWAI versus legacy selection, the adjusted minimum war-age/cadence denominator, selected war target, UWAI joint-war value or legacy randomized target score, the hireling's cached war price, candidate technology payment, and whether the realized deal used ordinary tech/gold balancing or the rare city/counterproposal fallback.
  - Ordinary deals also preserve the final two live balance values used by the existing 75% acceptance test; city fallback rows preserve war-success rating, selected city and its existing acquire-minus-keep fitness instead.
  - The existing generic `GAME_RECORD_AI_DIPLO_CONTACT` row remains authoritative for the final trade package, so revision 106 adds no duplicate trade-list serialization, target valuation, balancing search or synchronized RNG.

### Revision 105 - SAS practical 6496

- **Date:** 2026-09-19
- **Git commit:** `55670b590461b121aa56ea097e17fb6e4ef436c7`
- **Functional:** Yes
- **Change:** Added one compact level-2 realized AI city-trade intent row at `AI_proposeCityTrade`, covering free liberation, strategic one-way gifts, city swaps/negotiated city-centered packages, and same-team forced completion without pretending they belong to a generic `ContactTypes` class.
  - The row records the selected sorted-pair rank/count, signed initial cede-value gap, whether selection had fallen back to the inverse gap sign, initial city ids, liberation/evacuation/team/negotiability context, exact formation path, and final AI-gives/AI-receives package.
  - It emits only after a real human contact or immediate AI deal has been formed and reuses live state already computed by gameplay; no city valuation, `AI_intendsToCede`, counterproposal search or RNG is repeated for recording. Existing canonical deal/offer/rejection rows remain responsible for the downstream outcome.

### Revision 104 - SAS practical 6495

- **Date:** 2026-09-19
- **Git commit:** `f6f3372d294b3660650c6faf95636e6231a8db20`
- **Functional:** Yes
- **Change:** Removed two exact duplicate Great General Academy/Instructor helper passes accidentally introduced in practical 5081, avoiding repeated city/specialist/building valuation and pathfinding after the identical earlier helper had already failed with unchanged relevant state.
  - The structured row fields are unchanged, but the live Great General stage vocabulary is reduced from 17 to 15 values: the now-dead revision-103 `SECOND_ACADEMY` and `SECOND_INSTRUCTOR` labels are removed together with the duplicate gameplay stages that could emit them.
  - CI now guards the 11 live helper-preparation stages, the reduced helper-pass counts and the absence of those deleted labels. This SAS-specific practical-5081 performance/tidiness fix was found while reviewing SASGameRecord revision 103 Great General provenance and is documented as KI#69 Update 2.

### Revision 103 - SAS practical 6494

- **Date:** 2026-09-19
- **Git commit:** `437d6eb6bfe50d1435215c47658f036765d3061b`
- **Functional:** Yes
- **Change:** Added compact level-2 Great General decision provenance from `AI_generalMove`: the realized ordered policy stage (Instructor, Academy, danger/offensive attachment, progressively looser fallback, retreat/stranded/safety/skip) plus the already-selected helper target, value/path context, attachment criteria, late construct roll and previous mission state.
  - The helper bridges expose only live results already computed by gameplay and do not repeat candidate scans, valuation, pathfinding or RNG. Also corrected Great General and ordinary Great Person fallback waypoint reporting to use the realized post-helper action plot rather than often-empty or longer-term MissionAI target metadata.

### Revision 102 - SAS practical 6493

- **Date:** 2026-09-19
- **Git commit:** `09b183d2cc6fb69a7d53b0788d7e1692a21f4a83`
- **Functional:** Yes
- **Change:** Added compact level-2 ordinary-AI Great Person action provenance from `AI_greatPersonMove`: the realized scored action or movement continuation plus the already-computed Slow/Discover/Golden-Age/Trade/Great-Work values, threshold, slow-action target metadata and previous mission state.
  - Later danger/recon/retreat/stranded/safety/skip fallbacks are explicit without pretending they won the earlier score comparison; Great Generals remain on their separate decision path.

### Revision 101 - SAS practical 6491

- **Date:** 2026-09-18
- **Git commit:** `41e6193015c2c71402eeb453316d1a1d6999c1fa`
- **Functional:** Yes
- **Change:** Added a compact level-2 row for each realized AI captured-city KEEP/RAZE/LIBERATE decision, reusing the values conquest valuation already computed:
  - `GAME_RECORD_AI_CONQUER_CITY_DECISION` names the city, its previous and original owners, `outcome` and `reason`, such as `CANNOT_RAZE`, `CULTURE_VICTORY` or `NORMAL_VALUE`.
  - Normal valuations add `razeValueBeforeRandom`, `random`, `razeValue` and component deltas; forced rules leave `valueValid=0`.
  - `barbarianRollPassed` and `liberationPlayer` record the existing Barbarian roll and liberation recipient without another RNG draw.

### Revision 100 - SAS practical 6490

- **Date:** 2026-09-18
- **Git commit:** `a8452813b9aa0819ad20e454d8e7a34cbd4d3d27`
- **Functional:** Yes
- **Change:** Added compact level-2 realized proactive AI diplomatic-contact provenance: contact class, human-contact versus immediate AI-deal delivery, current attitude, optional non-package subject, and the final AI-gives/AI-receives package.
  - Existing deeper peace and proactive resource-trade rows remain authoritative rather than being duplicated.

### Revision 99 - SAS practical 6489

- **Date:** 2026-09-18
- **Git commit:** `c4cc6993fa06974fa9c91a8c45cde8f5c57c1f5a`
- **Functional:** Yes
- **Change:** Added compact level-2 AI AP/UN proposal-selection and real-ballot provenance: AI secretaries preserve the selected valid proposal's existing random/victory-boost score, while actual AI ballots preserve a typed live decision cause plus already-computed value/threshold/roll context where available and join directly to the triggered vote by id.

### Revision 98 - SAS practical 6488

- **Date:** 2026-09-18
- **Git commit:** `b6cff05de7004bc0c8039bafbbdc87ef512d7fea`
- **Functional:** Yes
- **Change:** Added compact level-2 foreground-UWAI war-plan lifecycle provenance for realized preparation conclusion/cancellation, target switching, active plan-type switching, imminent-war cancellation and victory-denial direct declaration, reusing already-computed UWAI values immediately before the authoritative mutation.

### Revision 97 - SAS practical 6487

- **Date:** 2026-09-18
- **Git commit:** `c154939e23a030b1654b40ac4fbf5c492c2add65`
- **Functional:** Yes
- **Change:** Added exact level-2 per-player/per-area AI target-city history for normal area search, K-Mod random clearing, diplomacy coordination, area reassignment and effective clears when a referenced city is removed, plus compact periodic target checkpoints with the city-target refresh timer.
  - Normal search exposes its already-computed winning target value through an optional diagnostic output; old-target provenance remains level-2 gated without duplicating the refresh loop.

### Revision 96 - SAS practical 6486

- **Date:** 2026-09-18
- **Git commit:** `86485bdd6be96fcb0c3bb7d92ad6885a0fc197a2`
- **Functional:** Yes
- **Change:** Added exact level-2 AreaAI theater-posture transitions from the two authoritative writers (`CALCULATED` and UWAI land/naval alignment), plus compact periodic non-neutral AreaAI checkpoints and a shared canonical raw enum-name helper.
  - Initial `NO_AREAAI` setup assignment is omitted from transition history; disabled logging keeps the original inner calculation loop.

### Revision 95 - SAS practical 6485

- **Date:** 2026-09-18
- **Git commit:** `084b2bc93ce3734416f2a205eac6b035b3fe7c2d`
- **Functional:** Yes
- **Change:** Extended the opt-in level-3 active-viewer trade-market snapshot with `GAME_RECORD_TRADE_STRATEGIC`: exact bilateral denial state for maps/vassalage/capitulation/open borders/defensive pacts/permanent alliances/disengagement, city ids the rival will currently cede or refuse with denial reasons, and Glance-style third-party war-for-hire targets/denials.
  - The scan reuses the existing Foreign-Advisor market gate and viewer scope rather than evaluating every possible observer. Derived willingness is periodic rather than presented as an exact transition because Civ4 computes these queries on demand instead of storing one authoritative willingness state.

### Revision 94 - SAS practical 6484

- **Date:** 2026-09-18
- **Git commit:** `da80e04a653cfed2ec20621d9b8c6185acf33903`
- **Functional:** Yes
- **Change:** Added complete periodic level-3 AI attitude-component provenance.
  - `GAME_RECORD_DIPLO_ATTITUDE_BREAKDOWN` reconstructs each known cross-team major-AI relationship from the same additive components and order used by `CvPlayerAI::AI_updateAttitude` (first impression, rank/team size, close borders, peace/war, religion, resource/open-border/defensive-pact effects, rival pacts/vassals, expansionism, shared war, favorite civic, trade/rival trade, aggregate memories and attitude-extra), plus the pre-clamp component sum, its normal -100..100 clamped value, cached raw value and gameplay-effective value.
  - This makes fluctuating diplomacy such as different religion ("heathen"), open borders and fair trade explainable from the record rather than exposing only the final attitude number.
  - The existing `GAME_RECORD_DIPLO_MEMORIES` row remains the per-memory detail and now shares the same memory scan with the broader breakdown instead of recomputing it separately. Full breakdowns are level-3-only and limited to gameplay-active major AI players (including AI Auto Play); ordinary human outgoing pseudo-attitudes and same-team forced relations are not presented as additive AI reasoning.
  - No extra attitude work is added when level 3 is disabled.

### Revision 93 - SAS practical 6483

- **Date:** 2026-09-18
- **Git commit:** `56f4bce56342897f452363f8f6a52a31c8e52b1c`
- **Functional:** Yes
- **Change:** Added exact level-2 team worst-enemy transition history.
  - `GAME_RECORD_WORST_ENEMY_CHANGE` records only the final committed `AI_updateWorstEnemy` replacement as `oldEnemyTeam` -> `newEnemyTeam`, together with the old/new enmity values already computed by the real selection pass plus `recursiveRecheck=0/1`.
  - AdvCiv's optional recursive reevaluation after enemy-trade-memory decay therefore cannot emit its tentative first-pass candidate; the recursive final pass commits and records the authoritative result.
  - The bridge adds no enemy scan, attitude/enmity evaluation, RNG or pathfinding solely for logging. Existing periodic `GAME_RECORD_DIPLO_STATUS worstEnemyTeam=` fields remain the checkpoint for loaded saves and truncated logs.

### Revision 92 - SAS practical 6482

- **Date:** 2026-09-18
- **Git commit:** `d4a67ae0effbeaf879061e9f24c4382da83a7efe`
- **Functional:** Yes
- **Change:** Added exact readable AI victory-route stage history at level 2.
  - `GAME_RECORD_AI_VICTORY_STAGE_CHANGE` records each final Culture/Space/Conquest/Domination/Diplomacy 0..4 stage transition after `AI_updateVictoryStageHash` finishes, including authoritative resets caused by invalid/capitulated/no-capital state; the existing periodic `GAME_RECORD_AI_VICTORY_STAGES` row remains the loaded-save/truncated-log checkpoint.
  - The bridge compares only the already-computed before/after victory-stage bitfields and repeats no victory evaluation, RNG or pathfinding.
  - The periodic and exact rows now share one AI/AI-Auto-Play eligibility helper. The revision checker also verifies the revision history's current emitted `recordRevision` example against the source constant so that descriptive marker cannot silently lag after a revision bump.

### Revision 91 - SAS practical 6481

- **Date:** 2026-09-18
- **Git commit:** `9a2348b4029ec5e4bc1c609e00018235d62d0123`
- **Functional:** Yes
- **Change:** Added complete readable AI-strategy history at level 2.
  - `GAME_RECORD_AI_STRATEGY_CHANGE` records each final gameplay-active non-default `AIStrategy` bit that starts/stops after `AI_updateStrategyHash` finishes its validity cleanup, while periodic `GAME_RECORD_AI_STRATEGIES` checkpoints preserve the complete active set without requiring replay from turn 0.
  - Existing specialized decision rows remain for local context and BBAI retains its detailed K-Mod transition diagnostics/trigger values.
  - A shared `getSASAIStrategyType` helper in `CvGameCoreUtils` now provides canonical raw enum names to both logs, replacing the fragile BBAI stringification macros without changing their emitted strategy names.
  - Existing SASGameRecord strategy predicates share one AI-Auto-Play-aware wrapper, and the build check guards the contiguous strategy-bit layout, enum-name coverage, and all complete strategy scans against future `AIStrategy` additions.
  - No AI strategy evaluation, RNG or pathfinding is repeated solely for recording.

### Revision 90 - SAS practical 6480

- **Date:** 2026-09-17
- **Git commit:** `e25c3e02b18e1252d873e5b5eb978edf40225d37`
- **Functional:** No (argument wrapping only)
- **Change:** Source-readability maintenance only.
  - Oversized `logSASGameRecord(...)` argument lists are wrapped at top-level argument boundaries while their format strings remain unchanged.
  - A conservative helper now preserves this argument-layout convention alongside the matching BBAI cleanup while deliberately leaving existing prose-comment layout untouched.
  - Emitted SASGameRecord row text, fields, conditions, and gameplay behavior are unchanged.

### Revision 89 - SAS practical 6477

- **Date:** 2026-09-17
- **Git commit:** `18e8765652b15b1726e3c97724f2a150656ef6ad`
- **Functional:** Yes
- **Change:** Tightened disabled-recorder overhead after the expanded provenance work. `SAS_GAME_RECORD_LOG_LEVEL` is now cached once after all GlobalDefines/module overrides load, making the widespread level gates direct integer reads instead of out-of-line getter calls in ordinary non-LTCG Release builds.
  - Caller-gated plot/random-event placeholder states no longer initialize unused fields at level 0/1, the plot-owner cause scope avoids an unused disabled-path member write, and unit-event before/after snapshots now live wholly inside the enabled branch.
  - Tiny empty vectors that must span gameplay mutation remain intentionally accepted and locally documented; they perform no recorder scan/allocation/population while logging is disabled.
  - Emitted record semantics are unchanged.

### Revision 88 - SAS practical 6476

- **Date:** 2026-09-17
- **Git commit:** `d8a8df2f2dc046fa57ba8d4679e7d98cf130ab33`
- **Functional:** Yes
- **Change:** Added compact AI civic/revolution provenance.
  - `GAME_RECORD_AI_CIVIC_DECISION` records live `AI_doCivics` switch candidates from the already-computed current/best civic values, percent threshold, absolute/anarchy slack, bundle-anarchy state and first/recheck pass; accepted candidates are level 2 while rejected/wanted-but-rejected candidates are level 3.
  - `GAME_RECORD_AI_CIVIC_OUTCOME` records meaningful accepted-bundle outcomes: actual revolution, delaying for an imminent researched civic, insufficient-gold blocking, or an unexpected final `canRevolution` block, including the pending/final civic bundle and real timer/anarchy/research/gold context; `BLOCKED_GOLD` also records the net deal gold-per-turn actually used by its reserve formula.
  - No civic valuation or revolution eligibility search is repeated solely for recording.
  - The same call-site review also gates older BBAI-only financial-trouble/war-state diagnostic lookups so ordinary player-log-disabled gameplay no longer performs that diagnostic work.

### Revision 87 - SAS practical 6475

- **Date:** 2026-09-17
- **Git commit:** `727e094fdc31b3e785825433407b47bacdeccaf8`
- **Functional:** Yes
- **Change:** Added compact AI resource-trade choice provenance.
  - `GAME_RECORD_AI_BONUS_TRADE_DECISION` records the real proactive `AI_proposeResourceTrade` receive/give chooser winners and runner-ups from already-computed buyer trade value, seller keep-value estimate, bias, probability gate and random final score, then joins them to the actual counterproposal terms that are about to be shown to a human or implemented between AIs.
  - Winner-only factual resource/strategic context is gathered only when an event is emitted; the shared `AI_bonusTradeVal` function itself remains uninstrumented.
  - `GAME_RECORD_AI_BONUS_DEMAND_DECISION` separately records the different tribute chooser's randomized sorted winner/runner-up, non-surplus sorting adjustment, selected resource bundle/value, minimum threshold and final deal valuation. Existing periodic `GAME_RECORD_TRADE_MARKET` remains the resolved availability/denial/price view.
  - The new rows repeat no bonus valuation, counterproposal search or RNG solely for recording.

### Revision 86 - SAS practical 6474

- **Date:** 2026-09-17
- **Git commit:** `318c4c070c954a548fd44ae819b59819981d3e1f`
- **Functional:** Yes
- **Change:** Added compact AI research/free-technology choice provenance.
  - `GAME_RECORD_AI_RESEARCH_DECISION` identifies teammate coordination, Python overrides and the real `AI_bestTech` fallback; the latter preserves the chosen/requested technology, actual current research after queueing, deeper strategic aim, chooser/path values, distinct runner-up and chooser breadth from values already computed by gameplay.
  - Level 3 additionally serializes each distinct returned-tech candidate with its chooser/path value and deeper aim, while free-tech choices use the same depth-1 machinery.
  - No technology valuation or chooser RNG is repeated for recording.
  - The technology-path diagnostic also recovers the actual deepest endpoint after K-Mod backfills/reorders paths with unrelated depth-0 technologies, rather than assuming `path.front()` is always the long-term aim; AdvCiv's rare scenario fallback likewise reports the path actually selected rather than always path 0. These are diagnostic/provenance corrections only and do not change research selection.

### Revision 85 - SAS practical 6473

- **Date:** 2026-09-17
- **Git commit:** `f94667171d4523a595a9153e253ad68c5486680b`
- **Functional:** Yes
- **Change:** Added compact AI espionage mission-choice and mission-phase interception provenance.
  - `GAME_RECORD_AI_ESPIONAGE_DECISION` retains the scored chooser winner/runner-up and both candidates' already-computed valuation/randomization/overhead/cost components plus chooser risk/EP/strategy context without rerunning valuation or RNG; the separate K-Mod tactical city-revolt path emits `GAME_RECORD_AI_ESPIONAGE_TACTICAL_DECISION` with its factual remaining-defense gate instead of fabricated scores.
  - `GAME_RECORD_SPY_INTERCEPTION_CHECK` records every real before/after-mission base/final chance and authoritative result/draw plus counterespionage, counter-Spy-defense/Spy, city-defense and recent-mission context; successful non-interceptions are therefore visible alongside existing completed-mission and caught-Spy outcomes.
  - The ordinary logging-disabled/travel-interception path keeps the original `SyncRandSuccess10000` behavior, and logging-only plot/unit scans remain level-2 gated.

### Revision 84 - SAS practical 6472

- **Date:** 2026-09-17
- **Git commit:** `b93cfcd8ae7a6279729c067373532f66d884ea8d`
- **Functional:** Yes
- **Change:** Added compact AI corporation operational provenance.
  - `GAME_RECORD_AI_CORPORATION_DECISION` records actual Executive production commits, new/retargeted `AI_spreadCorporation` destinations and deliberate Executive airlift/sea-transport routing with only already-computed chooser scores/path context; no corporation valuation or pathfinding is repeated for logging.
  - Periodic `GAME_RECORD_CORPORATION_POSTURE` separates policy-enabled corporations from actually present corporation types/city instances/headquarters and preserves persistent Executive spread missions, including Executive cargo carried by sea transports, at-target/waiting-gold/ready state and level-3 compact targets across loaded saves; it stays absent before meaningful corporation/Executive state exists.

### Revision 83 - SAS practical 6471

- **Date:** 2026-09-17
- **Git commit:** `23a3c7abe45b7f775a7c03f4ab904fe8a31bb1a3`
- **Functional:** Yes
- **Change:** Added explicit AI fog-control / anti-Barbarian map-control provenance.
  - `GAME_RECORD_AI_MAP_CONTROL_DECISION` records real `AI_guardCitySite` and `AI_guardYield` assignment/retarget changes with their already-computed site/guard/yield, defense/sight/fog-distance, path and action context, without extra target search, pathfinding or fog scans.
  - Periodic `GAME_RECORD_BARBARIAN_PRESSURE` also identifies persistent city-site `MISSIONAI_GUARD_CITY` posture, including level-3 site/guard/current coordinates, so loaded saves retain ongoing fog-control state.

### Revision 82 - SAS practical 6470

- **Date:** 2026-09-17
- **Git commit:** `a864aa13593c9e80df49d4ff8967b7139bd8d00d`
- **Functional:** Yes
- **Change:** Added compact AI religion-choice provenance at the real `AI_doReligion` boundary.
  - Level 2 records meaningful switch/spread-block decisions with the pre-spread best and runner-up post-bias scores, current/selected religions, favorite/missionary/flavor context, best-religion spread/holy-city state, the raw values actually used by gameplay for switch probability, the real conversion probability/roll and realized outcome.
  - Level 3 additionally serializes every eligible religion's already-computed chooser score.
  - The recorder performs no extra religion valuation or RNG and suppresses routine keep-current evaluations to avoid per-turn noise.

### Revision 81 - SAS practical 6469

- **Date:** 2026-09-16
- **Git commit:** `3bcaa9af2c70561ee62b2c60e938cce216949849`
- **Functional:** Yes
- **Change:** Added compact peace-decision provenance and knowledge-limited barbarian pressure.
  - `GAME_RECORD_AI_PEACE_DECISION` records the real shared peace-negotiation boundary at level 2: UWAI versus legacy source, war age, initial/final end-war benefit values, provisional reparations, human-counterproposal use, final trade lists when available, and resolved outcomes such as victory-denial block, insufficient reparations/counterproposal, offer sent or AI-AI peace implemented/rejected.
  - It reuses the live negotiation values/package rather than rerunning UWAI or trade valuation.
  - `GAME_RECORD_BARBARIAN_PRESSURE` complements the omniscient global barbarian rows with what each player's team can actually know: visible/non-invisible barbarian units and city proximity, revealed/visible/actionable-known barbarian cities, explore/city-attack UnitAI state, `MISSIONAI_EXPLORE` groups, and the AI's existing barbarian-defense-focus/attacker-need predicates.
  - `BARBARIAN_UNIT_SPAWNED` also records plot ownership/terrain/feature, revealed/visible major-team counts and the nearest major-civilization city.
  - The new observations add no spawn reevaluation, pathfinding or barbarian target scoring.

### Revision 80 - SAS practical 6468

- **Date:** 2026-09-16
- **Git commit:** `1cb708ab8dfc36d7200bd0b4e02cd70c4d6f62b1`
- **Functional:** Yes
- **Change:** Added privacy-tiered runtime/install provenance and compact naval operational intent.
  - `GAME_RECORD_EXE_CONTEXT` fingerprints the loaded `Civ4BeyondSword.exe`; level 2 records Windows/Wine runtime/build/update and process/native architecture plus coarse distribution/Steam AppID-build-beta metadata, while level 3 additionally records coarse CPU/GPU vendors, logical processors/RAM and exact EXE/mod paths.
  - `GAME_RECORD_DISPLAY_CONTEXT` now retries after loaded-save graphics initialization so short sessions do not omit display/GPU context.
  - Level-3 naval posture also records each assault group's existing MissionAI destination, target team/city, cargo/capacity, support/base and ocean capability without new pathfinding or AI evaluation; war-start context now reuses the shared spaceship-parts-percent helper.
  - Note: Steam detection/path/build metadata are runtime-validated; GOG, Firaxis retail/other and Wine/Proton branches are source-reviewed but not yet runtime-tested.

### Revision 79 - SAS practical 6465

- **Date:** 2026-09-16
- **Git commit:** `439081be51b7ec481f72cda74688fce4ca8b5b33`
- **Functional:** Yes
- **Change:** Added explicit territory/BFC/suburb unimproved-development totals and level-3 `GAME_RECORD_CITY_DEVELOPMENT` rows with owned/assigned-radius gaps, development/improvement coverage, remaining feature/resource types and bounded plot coordinates.
  - Level 3 also serializes each already-maintained AI city-site shortlist as rank/coordinates/current found value.
  - These are descriptive/cached-state additions only: no Worker build-legality/value scan, city-site reevaluation or pathfinding.

### Revision 78 - SAS practical 6464

- **Date:** 2026-09-16
- **Git commit:** `fb4c3dcb0b8d8fe9f085620a7bdcaf2ea059bc63`
- **Functional:** Yes
- **Change:** Added compact strategic AI intent: current team war plans/ages, remaining high-level military-strategy flags, selected UWAI war-target context, and level-3 best-target `DEFERRED_ROLL` events without logging exhaustive rejected candidates.
  - Espionage snapshots now distinguish foreign Spy locations from stored attack/recon/guard MissionAI intent.
  - The RNG/state comparator also requires equal explicit `recordRevision` values before recipe-sensitive combined interpretation.

### Revision 77 - SAS practical 6463

- **Date:** 2026-09-16
- **Git commit:** `989eb50ce43e551708d7f573db4b140e28902307`
- **Functional:** Yes
- **Change:** Added compact expansion/city-site intent: maintained shortlist/threshold/primary-site context, settler `MISSIONAI_FOUND` targets/ranks/cached values, normal founding choice plus two cached alternatives, and exact barbarian chooser winner/two runner-ups with raw/area/final values and random/site-spacing context.
  - All reuse already-computed state/scans, adding no map-wide rescoring or pathfinding; also removed a duplicate `CvInfo_Symbol.h` include.

### Revision 76 - SAS practical 6461

- **Date:** 2026-09-14
- **Git commit:** `66f72899345d54e552c3a40da59b26d7cbdac270`
- **Functional:** Yes
- **Change:** Strengthened runtime provenance with a compact tracked code/rules/scripts diff fingerprint and byte count in `GAME_RECORD_SOURCE_CONTEXT`, scoped to `CvGameCoreDLL`, `Assets/Config`, `Assets/Python`, `Assets/XML`, and `PrivateMaps`.
  - This distinguishes different edits to the same runtime-relevant dirty paths and, together with the independent exact-byte loaded-DLL fingerprint, makes stale/unrebuilt DLL mistakes directly visible without hashing docs/LLM helpers or adding per-file timestamp noise.

### Revision 75 - SAS practical 6460

- **Date:** 2026-09-14
- **Git commit:** `40b3580cfa826150dfdb659452ec9f9fcf85cbd3`
- **Functional:** Yes
- **Change:** Added compact periodic naval-assault posture covering assault lift/capacity/loading, current open-ocean capability, fleet-group loading/base-location/mission/support state and exact transported unit composition; also recorded the SAS UWAI naval-logistics deployment gameplay toggle in the canonical war-AI settings row.

### Revision 74 - SAS practical 6455

- **Date:** 2026-09-14
- **Git commit:** `320e73215cf08fa5b5af9fb4231c612a7cebf8f8`
- **Functional:** Yes
- **Change:** Added one compact all-city `CITY_PRODUCTION_NO_TARGET` outcome at control-path-aware turn boundaries.
  - Manual human cities are sampled before end-turn production processing, while AI-controlled and production-automated cities are sampled afterward; disorder is suppressed, and detailed legality/chooser-path evidence is kept in the dedicated BBAI category.

### Revision 73 - SAS practical 6446

- **Date:** 2026-09-12
- **Git commit:** `f8329120b31aad17a867ff5d1a679b474640108e`
- **Functional:** Yes
- **Change:** Canonicalized invalid `TEAM_MET` first-contact coordinate pairs as `-1,-1` instead of serializing values that are undefined when their validity flags are false; ordinary valid coordinates and gameplay behavior are unchanged.
  - In `GAME_RECORD_ACTION type=TEAM_MET`, `meetDataPlot1` or `meetDataPlot2` now prints `-1,-1` whenever its in-map check `meetDataPlot1Valid` or `meetDataPlot2Valid` is 0; the flags themselves are unchanged.
  - Ported from the sasgamerecord-1.14 bug fix.

### Revision 72 - SAS practical 6443

- **Date:** 2026-09-10
- **Git commit:** `8ee577a98bdb2b362b20c3fbe68cdcd52c8521b4`
- **Functional:** Yes
- **Change:** Added exact level-3 plot-ownership transition history with conservative immediate mechanism/source provenance, expanded causal transactions across city founding/culture expansion/flips, war/peace, vassalage and direct Python/WorldBuilder ownership chains, and extended CORE plot fingerprints with contested second-owner/forced-unowned state.

### Revision 71 - SAS practical 6442

- **Date:** 2026-09-10
- **Git commit:** `ac49c56121108e58b021d9bd127440ad03d68700`
- **Functional:** Yes
- **Change:** Added level-3 semantic CORE state checkpoints at the existing authoritative-RNG lifecycle boundaries:
  - `GAME_RECORD_STATE_CHECKPOINT` follows each `GAME_RECORD_RNG_CHECKPOINT` with its `reason`, object counts, an `FNV1A64` fingerprint per component (game, teams, players, cities, units, groups, plots, deals), `combinedFingerprint` and `computeMilliseconds`.
  - The hashes also cover latent AI state such as war plans, strategies and civic timers.
  - `compare_sasgamerecord_rng.py` validates the fingerprints and reports the first RNG-versus-state divergence and the compute cost.

### Revision 70 - SAS practical 6441

- **Date:** 2026-09-10
- **Git commit:** `e7c316b1988fca98dc8baa1271ab47049b26d2d0`
- **Functional:** Yes
- **Change:** Added a session-local monotonic `seq` to every emitted structured `GAME_RECORD_*` row, and generic causal `tx` scopes, at first around city acquisition and raze. Filtered records then keep exact chronology, and related city-transfer consequences stay joinable:
  - `seq` is assigned when a row is actually written, so buffered initialization rows keep their order; raw ASCII-map drawing lines stay undecorated.
  - At level 2, rows inside a scope share one `tx`, between `GAME_RECORD_TRANSACTION_BEGIN` and `_END` rows with `kind=CITY_ACQUISITION` or `CITY_RAZE`. An immediate AI or automatic raze joins the acquisition's transaction.

### Revision 69 - SAS practical 6440

- **Date:** 2026-09-10
- **Git commit:** `9337aece920266486be61a7bf60ec9f96e406bb9`
- **Functional:** Yes
- **Change:** Added revision tracking so downstream copies can cheaply detect any later official SASGameRecord-related code update:
  - The public `SAS_GAME_RECORD_REVISION` constant (69) in `SASGameRecordLog.h` is written as the `recordRevision` field of `GAME_RECORD_SOURCE_CONTEXT`. It is separate from the source-context fields, which identify the exact running tree.
  - The committed history `README_SASGameRecord_Revisions.md` rebuilt revisions 1-68 from commit history and adds maintenance guidance. The `sas_game_record_log.py` build check requires the constant, a contiguous history and the emitted field to agree.

### Revision 68 - SAS practical 6439

- **Date:** 2026-09-10
- **Git commit:** `03b44b8932a0715be234e8c5332fcb8a1d1cf3b2`
- **Functional:** No (provenance headers only)
- **Change:** Standardized provenance headers across active AdvCiv-SAS files. `SASGameRecordLog.cpp`, `SASGameRecordLog.h` and `compare_sasgamerecord_rng.py` now say "(Simple Advanced Strategy)" in their first header line, and the `sas_game_record_log.py` build checker got the full current two-line header.
  - Recorded output was unchanged, but the SASGameRecord-related code artifacts changed and therefore count under the current strict revision policy.

### Revision 67 - SAS practical 6438

- **Date:** 2026-09-10
- **Git commit:** `6673cf44c57730764b1da664e24673c9bd68a835`
- **Functional:** Yes
- **Change:** Added level-3 authoritative map and synchronized RNG checkpoints with call, fingerprint and stream provenance, corrected session-rollover finalization, and added the SASGameRecord RNG comparison/validation helper:
  - `GAME_RECORD_RNG_CHECKPOINT` is written at turn and lifecycle boundaries. Per stream, interval and session it gives state, call counts (NULL-message, external, deterministic-range), seed sets and FNV-1a stream and call fingerprints.
  - `GAME_RECORD_RNG_SEED_SET` records each seed replacement, and `GAME_RECORD_GAME_RNG` gained `initialMapRandSeed` and `initialSyncRandSeed`.
  - The session now finalizes at every non-constructor `CvGame` reset, before the EXE zeroes the old states. `compare_sasgamerecord_rng.py` reports the first divergence between two records.

### Revision 66 - SAS practical 6437

- **Date:** 2026-09-10
- **Git commit:** `c6d05a34b95b9da2df330d9c4ab537527310933c`
- **Functional:** Yes
- **Change:** Added independently tunable initial geography overviews and a native geography map:
  - Two overviews at `SAS_GAME_RECORD_MAP_ASCII_OVERVIEW_1_SCALE_PERCENT` and `_2_SCALE_PERCENT` per dimension (25% and 50%) of the bounded full preview, resampled directly from the source plot grid, between `GAME_RECORD_MAP_ASCII_OVERVIEW_BEGIN`/`_END` rows.
  - `SAS_GAME_RECORD_MAP_ASCII_NATIVE_GEOGRAPHY_ENABLE` adds one cell per real plot with explicit extents (`GAME_RECORD_MAP_ASCII_NATIVE_BEGIN`/`_END`), omitted when the full preview is already native.

### Revision 65 - SAS practical 6434

- **Date:** 2026-09-09
- **Git commit:** `04ed39adfe019a482136a72b4903c1c667d46bb8`
- **Functional:** Yes
- **Change:** Expanded realized random-event and nuclear consequences:
  - `GAME_RECORD_NUKE_CITY_EFFECT` (level 2) gives population killed and buildings destroyed per city; `GAME_RECORD_NUKE_UNIT_EFFECT` (level 3) gives each unit's damage, death and cause.
  - Accepted EventInfos add before/after rows: `GAME_RECORD_RANDOM_EVENT_CITY_RESULT`, `_UNIT_RESULT`, `_PLAYER_RESULT`, `_FREE_PROMOTION_RESULT` and `_BUILDING_MODIFIER_RESULT`; city rows appear only when captured state changes.

### Revision 64 - SAS practical 6432

- **Date:** 2026-09-09
- **Git commit:** `6efad6885ae140d115578b91291e2a2539fdef9d`
- **Functional:** Yes
- **Change:** Added financial-strike and citizen state:
  - `GAME_RECORD_PLAYER` adds `financialStrike` and `cumulativeStrikeTurns`; a level-2 `FINANCIAL_STRIKE_TURN` action row records each strike turn with treasury before and after the clamp and units disbanded.
  - `GAME_RECORD_CITY` and `GAME_RECORD_CITIES` add `angryPopulation`, `workingPopulation`, `assignedSpecialists`, `freeSpecialistInstances` and `freeSpecialistAllowance`, with by-type lists per city, `disorderCities` empire-wide and matching `GAME_RECORD_CITIES_DELTAS`.

### Revision 63 - SAS practical 6431

- **Date:** 2026-09-09
- **Git commit:** `22aec5ffbb588a2d280e8a68480d1195642c3c87`
- **Functional:** Yes
- **Change:** Added realized Civ4 random-event lifecycle history at level 2, excluding speculative AI valuation:
  - `GAME_RECORD_RANDOM_EVENT_TRIGGERED` gives each delivered trigger's delivery path, scope and target context. `_NO_SELECTION` records an AI trigger that selected no EventInfo.
  - `_APPLY` gives the selected EventInfo, `applyPath`, `disposition`, `canDoEvent`, target validity, and trigger and occurrence state before and after.
  - `_GOLD_RESULT`, `_TECH_RESULT`, `_PILLAGE_RESULT`, `_FREE_UNITS_RESULT` and `_COUNTDOWN_SCHEDULED` give results and follow-ups; `_OCCURRENCE_CLEARED` and `_EXPIRED` record occurrence clearing and meaningful expiry.

### Revision 62 - SAS practical 6399

- **Date:** 2026-09-04
- **Git commit:** `11fb13b1d07d8d706b5a41b57409c57de60636c4`
- **Functional:** Yes
- **Change:** Optimized SASGameRecord implementation overhead; intended record semantics remain unchanged:
  - Recorder-only calculations and pre-mutation state captures are now gated at their callers. This includes the Python trade lists `DiplomacyUtil.py` builds for rejected AI offers.
  - Repeated predicates are cached, such as the level-3 promotion-detail gate. Redundant production, bonus, trade-route, Worker, Settler and combat calculations were removed.
  - `SASGameRecordAIProductionChoiceScope` moved its disabled path inline into the header and keeps the level-2+ capture out of line.

### Revision 61 - SAS practical 6398

- **Date:** 2026-09-04
- **Git commit:** `1ffe3c616ef20ae99d343df6a4667363e9f8e77c`
- **Functional:** Yes
- **Change:** Expanded city population and state history with exact growth, starvation and prevented growth, stored and granary food, maintenance, occupation, disorder, culture, religion, corporation, commerce, timers and richer empire aggregates:
  - Level 2 adds per-interval `GAME_RECORD_CITY_POPULATION_FLOW` totals and `GAME_RECORD_ACTION type=CITY_CULTURE_EXPANDED`. Level 3 adds each `type=CITY_POPULATION_CHANGED` with food before and after.
  - `GAME_RECORD_CITY` gained ownership history, food stored and kept, growth threshold, `avoidGrowth`, maintenance, occupation, disorder, culture, religions, corporations and per-commerce rates. `_HAPPINESS` and `_HEALTH` gained anger and unhealth timers.
  - `GAME_RECORD_CITIES` gained total food stored and kept, maintenance, `occupiedCities` and `avoidGrowthCities`.

### Revision 60 - SAS practical 6397

- **Date:** 2026-09-04
- **Git commit:** `c8dd8a9a52e273e274234f58df2ea708cd9d959f`
- **Functional:** Yes
- **Change:** Added level-3 `GAME_RECORD_TRADE_MARKET` snapshots of the active player's resource and technology market with each known rival, gated by `SAS_GAME_RECORD_TRADE_MARKET_ENABLE`:
  - Pair state: willingness to talk, trade network, gold and tech trading, the rival's maximum gold and GPT, and the pair's GPT balance.
  - Resources and technologies are each listed as offerable, refused (`otherBonusDenials`, `otherTechDenials`) or unavailable, with reasons.
  - Optional GPT ask/pay quotes and AI technology values are gated by `SAS_GAME_RECORD_TRADE_MARKET_BONUS_GPT_QUOTES_ENABLE` and `_AI_TECH_VALUES_ENABLE`. `GAME_RECORD_LOG_SETTINGS` reports all three defines.

### Revision 59 - SAS practical 6396

- **Date:** 2026-09-04
- **Git commit:** `8abdbb31564245987390c96a182b14fc761d9e10`
- **Functional:** Yes
- **Change:** Added special-unit attempt provenance:
  - `RELIGION_SPREAD_ATTEMPT` rows record each Missionary attempt with unit, target city, spread chance, religions before and `outcome` (`SPREAD`, `FAILED` or K-Mod's `SPREAD_AND_DISPLACE` with `displacedReligion`).
  - `CORPORATION_SPREAD_ATTEMPT` rows record Executive attempts, failed ones included, with spread chance, gold cost and treasury before/after.
  - `SPY_INTERCEPTED` adds `mission`, `targetKind`, `target` and `extraData`.

### Revision 58 - SAS practical 6394

- **Date:** 2026-09-04
- **Git commit:** `1ef349e7cf12b3be45f5b18f294cc74adac4ba42`
- **Functional:** Yes
- **Change:** Added level-2 consequential action history for city hurry, pillage and realized gold, naval blockades, unit gifts, religion/corporation membership changes and circumnavigation, as new `GAME_RECORD_ACTION` types:
  - `CITY_HURRIED` gives production, gold, population and hurry anger before and after. `UNIT_PILLAGE` gives the unit, the victim, the improvement or route lost and `goldGained`.
  - `NAVAL_BLOCKADE_STARTED`/`_ENDED` give scope, affected teams and cities, duration and accumulated plunder, and `NAVAL_BLOCKADE_PLUNDER` gives each plunder. `GAME_RECORD_UNIT_POSTURE` gained `blockadingUnits`.
  - `UNIT_GIFTED`, `RELIGION_`/`CORPORATION_SPREAD` and `_REMOVED`, and `CIRCUMNAVIGATION_COMPLETED` with the sea-movement bonus applied.

### Revision 57 - SAS practical 6393

- **Date:** 2026-09-04
- **Git commit:** `5e5e5463de7b3871bd5f4d50f48b2a5545293462`
- **Functional:** Yes
- **Change:** Added complete diplomatic vote lifecycle history at level 2, with one trigger row and one result row per vote:
  - `GAME_RECORD_ACTION type=DIPLO_VOTE_TRIGGERED` gives the vote source, religion, host city, Secretary General and proposer, target, `effects`, eligible teams and required/possible votes.
  - `type=DIPLO_VOTE_RESULT` gives `result` (PASSED, DEFIED, FAILED or CANCELLED), `thresholdPassed`/`resolutionPassed`, the election winner, yes/no/abstain/never totals, `defaultedAbstain`, `defiers`, `endorsers` and the weighted `ballots`.
  - Its `operation` field reports persistent effects as ACTIVATE, DEACTIVATE, KEEP_ACTIVE or NO_CHANGE, and one-shot effects as APPLY_ONE_SHOT.

### Revision 56 - SAS practical 6392

- **Date:** 2026-09-04
- **Git commit:** `a44fa2d733e09d6065c434d1f2e361973948ccf8`
- **Functional:** Yes
- **Change:** Added starting-density and rival context:
  - `GAME_RECORD_START_DENSITY_SUMMARY` and per-civilization `GAME_RECORD_PLAYER_START_DENSITY` rows give land and habitable plots per start, inhabited and uninhabited landmasses, isolated starts, and pairwise and nearest-start distances, whole-map and same-landmass.
  - `GAME_RECORD_EXPANSION` adds other-team (teammates excluded) territory, met rivals versus rivals with known cities, and the nearest other-team/enemy territory and known foreign cities from the capital.

### Revision 55 - SAS practical 6391

- **Date:** 2026-09-03
- **Git commit:** `00dcf84d8f7664a1cd5c88103e4a49803506f441`
- **Functional:** Yes
- **Change:** Added production lifecycle history:
  - `GAME_RECORD_PRODUCTION_FLOW` counts AI target switches, production parked and resumed, decay, invalidations and obsolete-unit transfers.
  - Level 3 adds `AI_PRODUCTION_TARGET_CHANGED` (switch, clear or resumption with stored production parked or restored), `PRODUCTION_DECAY` and `GAME_RECORD_PRODUCTION_PARKED` inventories.
  - `GAME_RECORD_PRODUCTION_PIPELINE` snapshots active and parked investment; `PRODUCTION_INVALIDATED` and `PRODUCTION_UPGRADED` record lost and transferred production.

### Revision 54 - SAS practical 6390

- **Date:** 2026-09-03
- **Git commit:** `041a6f470867001f47919c24bae1664a42f2d4cc`
- **Functional:** Yes
- **Change:** Expanded military quality and combat history with XP, levels, promotions, leadership, wounds, nonlethal combat and expected-versus-observed combat luck:
  - `GAME_RECORD_UNIT_POSTURE` gained military-only XP, level, promotion-ready, Great-General-led, production and health fields.
  - `GAME_RECORD_MILITARY_FLOW` adds combat and noncombat XP, XP prevented by caps, `promotionChoices`, `enemyXpDestroyed` and `ownXpLost`. `GAME_RECORD_BATTLE_SUMMARY` adds withdrawals, combat-limit fights, `expectedWinsX1000` from pre-combat odds, and upsets.
  - Level 3 adds `GAME_RECORD_BATTLE_NONLETHAL`, `type=UNIT_PROMOTED`, and battle odds, XP and levels.

### Revision 53 - SAS practical 6385

- **Date:** 2026-09-02
- **Git commit:** `1a54feb6433383e3799f89b61f7fe1109affcee0`
- **Functional:** Yes
- **Change:** Greatly expanded city-raze history. The level-2 `GAME_RECORD_ACTION type=CITY_RAZED` row is now captured before the city is disbanded and written after it, so one row holds both the city's state and the consequences:
  - The ambiguous `oldOwner` became `razer`, `previousOwner` and `originalOwner`, each with its team, plus `razeMode`. The old `oldOwner` was read after conquest and could repeat the razer.
  - City context: population history, age, occupation, culture shares, capital connection and distances, maintenance, building and wonder counts, religions, holy cities, corporations and headquarters.
  - Before/after player and team cities, land and population, land/population shares, AI victory stages and victory progress, and `cityPlotOwnerAfter`.

### Revision 52 - SAS practical 6384

- **Date:** 2026-09-02
- **Git commit:** `7ca547151beb63f258d1062a4bdf84f56a5b79d0`
- **Functional:** Yes
- **Change:** Added realized goody outcomes and exact partial-research progress at level 2, and expanded periodic current-tech progress/cost context:
  - `GAME_RECORD_ACTION type=GOODY_RECEIVED` gives each hut's actual effects: `gold`, `newlyRevealedPlots`, `experienceGained`, `damageHealed`, tech progress before/added/after or `techCompleted`, free and promoted units, and hostile Barbarian units. It also carries AdvCiv's `upgradeApplied` and `followup` flags.
  - `type=GOODY_NO_OUTCOME` records a hut that resolved with no valid outcome.
  - `GAME_RECORD_ECONOMY` gained `currentResearchTeamProgress` and `currentResearchCost`; `GAME_RECORD_BARBARIAN_SUMMARY` gained `partialResearchTechs` and `partialResearch`.

### Revision 51 - SAS practical 6382

- **Date:** 2026-09-02
- **Git commit:** `ce3eb23439961915555570664aeb29623f3ed34e`
- **Functional:** Yes
- **Change:** Added research lifecycle history at level 2+:
  - `RESEARCH_COMPLETED` rows give exact completion accounting: research cost, team progress before, fresh modified research, incoming and outgoing overflow, research modifier and stored progress after.
  - `RESEARCH_TARGET_CHANGED` rows record redirections away from incomplete techs with invested progress, with team context (`oldTeamResearchersAfter`) and a `reason` such as Great Person or free-tech reevaluation, diplomacy, a player command, or `UNKNOWN`.

### Revision 50 - SAS practical 6381

- **Date:** 2026-09-02
- **Git commit:** `c629781a52a463a4ef0be4dcce09f78450300db4`
- **Functional:** Yes
- **Change:** Added `DIPLO_OFFER_REJECTED` action rows for ordinary AI-to-human trade offers a human rejects: `proposer`, `responder`, the exact `proposerGives`/`responderGives` items in SASGameRecord's own trade format, both attitude values and `atWar`.
  - BUG's `DealRejected` event passes the raw trade items through a new `CyGame.logSASGameRecordRejectedAIOffer` bridge, only at level 2+.

### Revision 49 - SAS practical 6380

- **Date:** 2026-09-02
- **Git commit:** `4cd378ab4d7a152f90a7b252f897cc0642091f58`
- **Functional:** Yes
- **Change:** Replaced generic diplomacy-event history with semantic resolved interactions, accepted/refused outcomes, before/after relationship state, submitted human offers and exact AI counterproposals, at level 2:
  - For help, demand, religion, civic, join-war and stop-trading events, `GAME_RECORD_ACTION type=DIPLO_INTERACTION` replaces the generic `type=DIPLO_EVENT` row. It gives `interaction`, `outcome`, `subject`, before>after attitude values, `memoryChanges`, war plans and `atWar`.
  - `type=DIPLO_OFFER_EVALUATED` records each submitted human-to-AI trade package with both sides' items and whether it was accepted. `type=DIPLO_COUNTERPROPOSAL` gives the original package and the items the AI added.

### Revision 48 - SAS practical 6379

- **Date:** 2026-09-02
- **Git commit:** `5d43e0ce2eedf80d37e56ab1026974d5f9379190`
- **Functional:** Yes
- **Change:** Added random/manual civilization and leader provenance, exact team-merge boundaries, nuclear-launch context and realized nuclear explosion consequences:
  - `GAME_RECORD_PLAYER_SETUP` gained `civLeaderChoiceKnown`, `civChosenRandomly` and `leaderChosenRandomly`; older or imported setups report the choice as unknown rather than manual.
  - Level 2 `GAME_RECORD_ACTION type=TEAM_MERGED` lists both teams' players before the absorbed team's players are reassigned.
  - Level 2 `type=NUKE_LAUNCHED` gives the target plot and city, `affectedTeams`, `intercepted` and `interceptionChance`. `GAME_RECORD_NUKE_EFFECTS` counts fallout plots, destroyed improvements, features and buildings, units damaged and killed, cities affected and population killed.

### Revision 47 - SAS practical 6358

- **Date:** 2026-08-31
- **Git commit:** `94f6359e28ab8c4b3cce757cff6ff148273fd9bf`
- **Functional:** Yes
- **Change:** Added persistent savegame source-version history: a `GAME_RECORD_SAVE_VERSION_HISTORY` row (`entries`) and one `GAME_RECORD_SAVE_VERSION_HISTORY_ENTRY` per entry, with `role` (`CREATION` or `TRANSITION`), `turn`, `version`, `commit` and `dirty`.
  - The history is stored in the save, so the source a game was created with and later version/SHA changes survive loads; it is logged at new-game start and after each load.

### Revision 46 - SAS practical 6357

- **Date:** 2026-08-31
- **Git commit:** `3a8b85dab7557eff3b135533bdfec269d3a27cbd`
- **Functional:** Yes
- **Change:** Added automatic source provenance as a `GAME_RECORD_SOURCE_CONTEXT` row right after the mod context: practical `version`, `commit`, `shortCommit`, `branch`, `commitDate`, `metadataSource`, and `dirty`, `dirtyTrackedCount` and `dirtyFiles` for the tracked tree.
  - The DLL resolves these from a local Git checkout or from a Git archive's exported metadata, once per loaded mod path; BBAI shares the same fields.

### Revision 45 - SAS practical 6353

- **Date:** 2026-08-31
- **Git commit:** `d8358a19dc29cdb44f55a05d298e2428c3d30eeb`
- **Functional:** Yes
- **Change:** Further compacted initialization and timing output: `sessionWallMilliseconds` leaves ordinary rows for boundary rows, player identities precede team data, and identical starting-tech sets share one row:
  - `sessionWallMilliseconds` stays on session, turn, map-block, autoplay and initialization rows and on raw setup actions; `TURN_END` adds `snapshotWallMilliseconds`, `MAP_ASCII_END` `mapBlockWallMilliseconds`.
  - `GAME_RECORD_INITIAL_TEAM_TECHS` lists `teams` and `teamCount` per tech set; the summary reports `techGroupRows` and `techTeamsCovered`.
  - New `GAME_RECORD_TECH_CAPABILITY_SOURCES` names the techs that enable each trading ability.

### Revision 44 - SAS practical 6351

- **Date:** 2026-08-31
- **Git commit:** `9068ad28635d8be44965efadf9bce1738e1b412d`
- **Functional:** Yes
- **Change:** Replaced routine new-game setup chatter with finalized `INITIAL_*` team, technology and deal state shared with BBAI, and moved quoting, list, filename, team and trade serialization helpers into `CvGameCoreUtils`:
  - Per team `GAME_RECORD_INITIAL_TEAM_STATE` (members, contacts, wars, force-peace, vassals, trading abilities) and `GAME_RECORD_INITIAL_TEAM_TECHS` (`techLevels`); `GAME_RECORD_INITIAL_DEAL` per starting deal.
  - `GAME_RECORD_INITIAL_STATE_SUMMARY` counts these rows and the collapsed Advanced Start peace deals; raw buffered setup actions remain only when initialization does not complete.

### Revision 43 - SAS practical 6347

- **Date:** 2026-08-31
- **Git commit:** `78378a2e3c9521680f9d478214c7e6c88617047b`
- **Functional:** Yes
- **Change:** Added loaded-DLL provenance through helpers now shared with BBAI in `CvGameCoreUtils`, which also holds the common UTC and elapsed-time helpers:
  - New `GAME_RECORD_DLL_CONTEXT`: `build` target (Debug to Final_Release, stamped per nmake target), `fassertEnabled`, `debugDefine`, `ndebugDefine`, `fileSizeBytes`, `dllLastWriteUtc`, `peTimestampUtc` and a cached FNV-1a 64-bit `dllFingerprint`.
  - `GAME_RECORD_MOD_CONTEXT` keeps its fields from the shared helper; both rows open each record, before game and setup context.

### Revision 42 - SAS practical 6345

- **Date:** 2026-08-31
- **Git commit:** `5a71f874e5c716d183338fbe07c30ee501b8ba65`
- **Functional:** Yes
- **Change:** Added `sessionWallMilliseconds`, milliseconds since the record session began, to the end of every row, plus Debug-mode transition history and per-request autoplay wall time:
  - `GAME_RECORD_TURN_BEGIN` drops its own `sessionWallMilliseconds` and keeps `snapshotIntervalWallMilliseconds`.
  - Level-2 `GAME_RECORD_ACTION` type `DEBUG_MODE_CHANGED` (`old`, `new`, `activePlayer`), logged where `CvGame` toggles Debug mode.
  - Autoplay start, change and end rows gain `autoplayWallMilliseconds` (`-1` without a tracked request); buffered initialization actions keep the time they occurred.

### Revision 41 - SAS practical 6343

- **Date:** 2026-08-30
- **Git commit:** `bfa4dfdeef990a67279600891674d8716326b90d`
- **Functional:** Yes
- **Change:** Expanded setup provenance with custom map-script options, Advanced Start points and the resolved war AI, and held back initialization actions until the finalized setup context is written:
  - `GAME_RECORD_MAP_OPTIONS`, then one `GAME_RECORD_MAP_OPTION` per option: `value`, `scriptDefault`, `isScriptDefault`, `hidden` and both descriptions.
  - `GAME_RECORD_GAME_SETTINGS` gains `advancedStartConfiguredPoints` and `advancedStartXmlDefaultPoints`; new `GAME_RECORD_WAR_AI_SETTINGS` gives `warPeaceAI`, `uwaiMode` and the underlying settings.
  - Actions logged during initialization follow a `GAME_RECORD_INITIALIZATION_ACTIONS` header (`count`, `contextComplete=0` when flushed early).

### Revision 40 - SAS practical 6328

- **Date:** 2026-08-30
- **Git commit:** `98ee0c269abf6dc0459e4d8c5062ab0a39d38445`
- **Functional:** Yes
- **Change:** Unified diagnostic UTC identity with BBAI: `GAME_RECORD_NEW_GAME_INITIALIZING`, `GAME_RECORD_NEW_GAME_STARTED` and `GAME_RECORD_SAVE_LOADED` gain `processUtc`, one DLL-load timestamp shared with BBAI logs, beside the session's own `utc`. The recorder's private timestamp code was replaced by the shared `createSASUtcTimestamp` formatter. See KI#629.

### Revision 39 - SAS practical 6326

- **Date:** 2026-08-29
- **Git commit:** `66b46c22d2485e744d2703f8c9a9773cb15ae16b`
- **Functional:** Yes
- **Change:** Changed `GAME_RECORD_MOD_CONTEXT` from `modName`/`modPath` to `displayName`, `folderName` and `modPath`: `displayName` is the branded name from the new `SAS_MOD_DISPLAY_NAME`, while `folderName` is the actual loaded mod folder, so a renamed install folder remains visible without changing the product name.

### Revision 38 - SAS practical 6293

- **Date:** 2026-08-27
- **Git commit:** `617843aa2bc9c108530719f7783c6467b1c85ea7`
- **Functional:** Yes
- **Change:** Hardened military counting: a unit with no plot is skipped before its combat state is read, so it no longer counts toward military posture. A failed Partisans `initUnit(NO_UNIT)` had left such an unplaced object in the owner's unit container, and the end-turn snapshot crashed while reading it. See KI#524.6.

### Revision 37 - SAS practical 6250

- **Date:** 2026-08-24
- **Git commit:** `f0ee784b6444e9a0ebedb67722fa4b89f9e29314`
- **Functional:** Yes
- **Change:** Fixed six record defects (KI#377 to KI#382):
  - Failed attacks and battles carry the actual combat target, correcting their coordinates, city-battle counts, Settler-group context and the death rows that follow.
  - Battle-summary ranges use the real inclusive boundary; `totalGoldenAgeTurns` and `totalAnarchyTurns` become `loggedGoldenAgeTurns` and `loggedAnarchyTurns`, as they count only this log session.
  - Unavailable `MAX_INT` production costs and turn estimates become `-1`; process conversion is not reported for a city in disorder; buffered bombard, plot-change and map-revelation observations are finalized against the old map before a new game or load.

### Revision 36 - SAS practical 6249

- **Date:** 2026-08-24
- **Git commit:** `f2d72e7f90a8640dce6600f1afe0c85b62cb3887`
- **Functional:** Yes
- **Change:** Fixed three recorder correctness and safety defects (KI#374 to KI#376):
  - `GAME_RECORD_CITY_UNITS` judges `visibleEnemiesR2`, `visibleCombatEnemiesR2` and the nearest enemy by hostility on each unit's own plot rather than the city's.
  - Rows longer than 2047 bytes are written whole by grow-and-retry formatting instead of being truncated.
  - `GAME_RECORD_ESPIONAGE` counts `stationarySpies` and `maxFortifyTurns` only for ordinary Spies on a valid espionage plot, no longer for Great Spies or Spies fortified at home.

### Revision 35 - SAS practical 6124

- **Date:** 2026-08-18
- **Git commit:** `234f87f13c4d7c23411c83faa13186f4f5bc7823`
- **Functional:** Yes
- **Change:** Moved exact per-completion overflow onto the completion rows, so routine standalone overflow rows are no longer written:
  - `UNIT_COMPLETED`, `BUILDING_COMPLETED` and `PROJECT_BUILT` gain `rawModifiedOverflow`, `unmodifiedOverflow`, `keptOverflow`, `lostProduction`, `unusedOverflowCapacity` and `overflowGold`; `BUILDING_COMPLETED` now also covers limited buildings.
  - Standalone `PRODUCTION_OVERFLOW` remains only at level 2, for production lost or turned to gold and for Barbarian cities, and no longer for projects.
  - The interval `GAME_RECORD_PRODUCTION_FLOW` aggregate is kept.

### Revision 34 - SAS practical 6123

- **Date:** 2026-08-18
- **Git commit:** `574e50ba532286ada297fca3a49a9af375c1bcc5`
- **Functional:** Yes
- **Change:** Improved Great Person/Great General provenance: `GREAT_PERSON_BORN` rows gain the newborn's `unitId` and spawn `x`/`y`, so one Great Person can be followed from birth to its later BBAI decisions and join, attach or death rows.
  - A defenseless Great Person killed directly by another player outside combat, which the combat hook missed, now gets a level-2 `GREAT_PERSON_DIED` row with `cause=NONCOMBAT_PLAYER_KILL`. See KI#204.

### Revision 33 - SAS practical 6119

- **Date:** 2026-08-16
- **Git commit:** `3ffd61d7959e56861c8a056237981310642bcee1`
- **Functional:** Yes
- **Change:** Added explicit autoplay run identity and outcome to the `AUTOPLAY_STARTED`/`AUTOPLAY_ENDED` action rows: `requestId`, `requestedTurns`, `completedTurns`, `elapsedGameTurns`, start turn and player, active-player change counts and an `endCause` such as `SCHEDULED`, `USER_INTERRUPTED`, `VICTORY` or `ACTIVE_PLAYER_DEFEATED`.
  - New `ACTIVE_PLAYER_CHANGED` and `AUTOPLAY_INFORMATIONAL_POPUP_DISMISSED` action rows. See KI#203.

### Revision 32 - SAS practical 6118

- **Date:** 2026-08-15
- **Git commit:** `e67adf522de45321fad3d46ce137796f3ab83e48`
- **Functional:** Yes
- **Change:** Made each text-map layer independently optional: `SAS_GAME_RECORD_MAP_ASCII_<LAYER>_ENABLE` for `GEOGRAPHY`, `TERRAIN`, `RIVER`, `BONUS`, `FEATURE` and `POLITICAL` (since KI#1001.2 `SAS_SGR_MAP_ASCII_<LAYER>_ON`), so recorder output can omit selected layers intentionally.
  - `GAME_RECORD_LOG_SETTINGS` records all six switches; a map block whose layers are all off is skipped, and width or height 0 still turns off every map.

### Revision 31 - SAS practical 6111

- **Date:** 2026-08-12
- **Git commit:** `8ab3703280e87ffb7a8a8cc3fb9c349c7ffa165a`
- **Functional:** Yes
- **Change:** Encoded natural food quality in terrain-map letter case: a letter is capitalized when natural food reaches `FOOD_CONSUMPTION_PER_POPULATION` plus `SAS_GAME_RECORD_MAP_ASCII_TERRAIN_UPPERCASE_MIN_NATURE_FOOD_SURPLUS` (default 0).
  - Natural food counts hills, features, lakes, rivers and permanent plot yields, not improvements or bonuses; resampled cells use the dominant terrain's average.
  - The terrain legend adds `uppercaseFoodSymbols`, `uppercaseMinNatureFoodSurplus` and `foodPerPopulation`; Coast's default symbol became `c`.

### Revision 30 - SAS practical 6110

- **Date:** 2026-08-11
- **Git commit:** `ea2f16e4e5904286e8facc7e026d259cf5e5f573`
- **Functional:** Yes
- **Change:** Added directional river maps, exact river-edge totals and coordinates, and records of rare later river edits:
  - A RIVERS map layer uses `SAS_GAME_RECORD_MAP_ASCII_RIVER_SYMBOLS` to draw each plot's south and east river boundaries; its `GAME_RECORD_MAP_ASCII_LAYER_END` gives the source south, east and total edge counts.
  - `GAME_RECORD_MAP_RIVER_EDGES` lists every setup river edge as `(x,y):S/E/SE` in chunks, which a bounded map picture can merge.
  - Level-2 `GAME_RECORD_RIVER_EDGE_CHANGE` records any river edge changed after the game starts, with old and new boundaries.

### Revision 29 - SAS practical 6109

- **Date:** 2026-08-11
- **Git commit:** `129d438d80ac106aa77b3acebe613eb9fab3b6e2`
- **Functional:** Yes
- **Change:** Added initial bonus maps, runtime-validated symbol legends, type totals, resampling/collision information and per-layer quantitative counts:
  - A BONUSES layer from `SAS_GAME_RECORD_MAP_ASCII_BONUS_SYMBOLS` shows every bonus, including unrevealed ones (`includesUnrevealedBonuses=1`); a cell holding different bonus types gets a dedicated multiple marker.
  - Terrain, feature and bonus legends list `SYMBOL=ID:TYPE` with each type's runtime count; geography lists its source plot types.
  - `GAME_RECORD_MAP_ASCII_LAYER_END` gained `previewCells`, `drawingCharacters` and per-symbol `previewCellCounts`.

### Revision 28 - SAS practical 6108

- **Date:** 2026-08-11
- **Git commit:** `404d43461d2c67af87862341b7609ac882782b0e`
- **Functional:** Yes
- **Change:** Added configurable terrain and evolving feature map layers, with the changing feature and political layers repeatable during the run.
  - At level 3, TERRAIN and FEATURES layers join GEOGRAPHY and POLITICAL, with palettes from `SAS_GAME_RECORD_MAP_ASCII_TERRAIN_SYMBOLS` and `_FEATURE_SYMBOLS`; ice has its own symbol in each layer.
  - Geography and terrain are written only once, at setup (`reason=initialContext`); later passes repeat only features and political.
  - `GAME_RECORD_MAP_ASCII_BEGIN`/`_END` gained `reason` and `layers`.
  - The political legend now maps symbols to player IDs only, since `GAME_RECORD_PLAYER_SETUP` already holds the names.

### Revision 27 - SAS practical 6107

- **Date:** 2026-08-11
- **Git commit:** `ad20f152bd488a871c26a72c4471e5d3beba63cd`
- **Functional:** Yes
- **Change:** Added aspect-correct ASCII map pictures to SASGameRecord, with explicit player, civilization and name mappings.
  - At level 3, a one-time GEOGRAPHY layer and a POLITICAL layer are written between `GAME_RECORD_MAP_ASCII_BEGIN` and `_END`, each with a `GAME_RECORD_MAP_ASCII_LEGEND`.
  - The political legend maps each player symbol to the player ID, civilization and name.
  - The new `SAS_GAME_RECORD_MAP_ASCII_*` defines set the maximum width and height, the characters per cell and the symbol palettes.
  - An invalid palette writes `GAME_RECORD_MAP_ASCII_CONFIG_ERROR`.

### Revision 26 - SAS practical 6106

- **Date:** 2026-08-11
- **Git commit:** `a7a071f1be63b652070811ccb7eda27a7b1cfbdf`
- **Functional:** Yes
- **Change:** Expanded Barbarian history with cities, spawns, positions, units and combat pressure.
  - Each periodic snapshot adds `GAME_RECORD_BARBARIAN_SUMMARY`, with Barbarian cities, population, animals and other units by territory and type, and one `GAME_RECORD_BARBARIAN_CITY` row per city with its defense, defenders and production.
  - At level 3 it adds `GAME_RECORD_BARBARIAN_POSITIONS` (unit coordinate lists) and the actions `BARBARIAN_UNIT_SPAWNED`, with a `cause` such as `LAND_FOG` or `GOODY_HUT`, and `BARBARIAN_COMBAT`.

### Revision 25 - SAS practical 6105

- **Date:** 2026-08-11
- **Git commit:** `724500d4a0ac6604f0df2e817629981a09e42ec9`
- **Functional:** Yes
- **Change:** Added calendar, start turn and start year, player colors, and final-score context to the record.
  - `GAME_RECORD_GAME_SETTINGS` gained `calendar`, `startTurn` and `startYear`.
  - `GAME_RECORD_PLAYER_SETUP` gained the assigned `playerColor`, its `primaryColor` and `primaryColorRGB`.
  - A new `GAME_RECORD_FINAL_SCORE` row, written once at victory for every civilization player ever alive, eliminated ones included, gives `score`, `normalizedScore` and `winner`; ReplayInfo keeps these only for the selected player.

### Revision 24 - SAS practical 6104

- **Date:** 2026-08-11
- **Git commit:** `a84d4747204a99de6214942f94a80e7c2360745f`
- **Functional:** Yes
- **Change:** Added millisecond timing and tunable, privacy-tiered system and performance context:
  - `GAME_RECORD_TURN_BEGIN` gained snapshot `utc` (with milliseconds), `sessionWallMilliseconds` and `snapshotIntervalWallMilliseconds`.
  - `SAS_GAME_RECORD_PERFORMANCE_METRICS_ENABLE` adds process memory, system memory load, available address space and foreground/minimized state at full snapshots; when off, those fields stay as -1.
  - `SAS_GAME_RECORD_SYSTEM_CONTEXT_LEVEL` (0-3) controls `GAME_RECORD_DISPLAY_CONTEXT` (resolution, fullscreen, graphics options) and `GAME_RECORD_RUNTIME_CONTEXT` (Windows versus Wine/Proton, pointer width, CPU count, RAM).

### Revision 23 - SAS practical 6103

- **Date:** 2026-08-11
- **Git commit:** `e990260efc0d4f22d0718a443d18e66b522e0e79`
- **Functional:** Yes
- **Change:** Added level-2 `GAME_RECORD_WAR_SUMMARY`, one synthetic row per war between `teamA` and `teamB` when it ends or the record stops, covering duration, war success, losses, city-plot battles, conquests and captured population:
  - Start and end: `startTurn`, `elapsedTurns`, `declarerTeam`, `startCause`, `initialWarPlan`, `endCause` (`PEACE`, `BROKERED_PEACE`, `CAPITULATION`, `RANDOM_EVENT`, `STATE_CHANGE`), `brokerTeam`, `reparations`.
  - Per side: war success at start and end, `unitsDestroyedBy`, `unitProductionCostDestroyedBy`, `cityPlotWins`, `citiesCapturedBy`, `populationCapturedBy`.
  - `status=ONGOING` rows for wars still running at victory or autoplay end; wars already under way in a loaded save start as `PREEXISTING_ON_LOAD`. `WAR_ENDED` gains capitulation, broker, reparations and war success.

### Revision 22 - SAS practical 6102

- **Date:** 2026-08-10
- **Git commit:** `fd869b094ef88b16a9c7bc4952462e9fba0d6106`
- **Functional:** Yes
- **Change:** Added a lasting record of the session's game type and mode, multiplayer format and options, and turn handling, and standardized the shared enum tokens. The new `GAME_RECORD_SESSION_CONTEXT` row gives:
  - `gameType`, such as `GAME_SP_LOAD`, and `gameMode`, such as `GAMEMODE_NORMAL`, from new shared token helpers;
  - the new/saved/scenario flags, hotseat, PBEM, Pitboss, simultaneous team turns and `mpOptions`.
  - It does not guess whether a game was started as a Simple Game or a Custom Game, since Civ4 does not save that.

### Revision 21 - SAS practical 6101

- **Date:** 2026-08-10
- **Git commit:** `5d00ec19e86215271fb6aa37b4933f1a55c7e3ac`
- **Functional:** Yes
- **Change:** Added explicit technology-acquisition provenance.
  - Each `TECH_ACQUIRED` action now carries `source=`, which is passed through research completion and direct tech grants.
  - Its values are `RESEARCH`, `TRADE`, `FREE_CHOICE`, `GOODY`, `GREAT_PERSON`, `ESPIONAGE`, `RANDOM_EVENT`, `TECH_SHARE`, `TEAM_MERGE`, `INHERITANCE`, `ADVANCED_START`, `BARBARIAN_RESEARCH`, `GAME_SETUP`, `DEBUG` or `UNKNOWN`.

### Revision 20 - SAS practical 6100

- **Date:** 2026-08-10
- **Git commit:** `d24d15505cd41a53df3579aa9844c347cb618025`
- **Functional:** Yes
- **Change:** Added compact interval production and military flow histories, plus history of civic, religion and war-plan changes, while keeping the detailed evidence at level 3:
  - Level 2: `GAME_RECORD_PRODUCTION_FLOW` and `GAME_RECORD_MILITARY_FLOW` per snapshot interval (`range=start-end`), with units, buildings and projects completed, overflow and losses, combat wins and losses, and units upgraded, scrapped or captured.
  - Level 2: `WAR_PLAN_CHANGED`, `CIVIC_CHANGED` and `LAST_STATE_RELIGION_CHANGED` actions.
  - Level 3: per-item `UNIT_COMPLETED` and `BUILDING_COMPLETED`, plus `UNIT_SCRAPPED`, `UNIT_UPGRADED` and routine `PRODUCTION_OVERFLOW` rows.

### Revision 19 - SAS practical 6097

- **Date:** 2026-08-09
- **Git commit:** `c7bfe6cc181619ccc59a9f0694b4b8b898558ae2`
- **Functional:** Yes
- **Change:** Added exact winner and loser unit IDs to `GAME_RECORD_BATTLE` (`winnerUnitId`, `loserUnitId`), so combat results can be joined reliably to unit-specific attack-order diagnostics. The commit used them with BBAI's level-3 `WAR_ATTACK_ORDER` rows to check the new ordering, in which risky AI stack attacks spend obsolete expendable units first (KI#200).

### Revision 18 - SAS practical 6096

- **Date:** 2026-08-09
- **Git commit:** `b5a184403ef9fdd75d3dd30c5e3a3ef070b56f55`
- **Functional:** Yes
- **Change:** Renamed the snapshot-interval define `SAS_GAME_RECORD_TURN_INTERVAL` to `SAS_GAME_RECORD_INTERVAL_TURNS_UNSCALED_GAMESPEED`, the form the new `turn_define_gamespeed.py` check requires for a literal turn count that game speed does not scale. `GAME_RECORD_LOG_SETTINGS` reports it under the new name; its value and use are unchanged.

### Revision 17 - SAS practical 6092

- **Date:** 2026-08-07
- **Git commit:** `c30e4e1ef0d37675aba12d668ca8b514e079ce26`
- **Functional:** Yes
- **Change:** Added current and undamaged city-defense and bombard state, combined consecutive city-bombard sequences, and individual air-strike, interception and plot-air-bomb history:
  - `GAME_RECORD_CITY` gained `defenseModifier`, `totalDefense`, `defenseDamage`, `defenseDamageMax` and `bombarded`.
  - Level-3 `GAME_RECORD_ACTION` types: `CITY_BOMBARD`, with one row per bombard sequence giving the number of actions, unit types and defense before and after; `AIR_STRIKE`, with damage dealt and air combat limit; `AIR_INTERCEPTION`, with both units' damage and deaths; and `AIR_BOMB_PLOT`, with its target and success.

### Revision 16 - SAS practical 6091

- **Date:** 2026-08-07
- **Git commit:** `63eef1e11158ca8a0b69d415f927fab70c5a7bb9`
- **Functional:** Yes
- **Change:** Added `UnitCombat` composition shares, a compact air/missile/nuclear posture including cargo, and per-city air-unit occupancy and capacity, without new rows.
  - `GAME_RECORD_UNIT_COMPOSITION` gained `unitCombatTotal` and `unitCombatPercentX100`.
  - `GAME_RECORD_UNIT_POSTURE` gained attack, defense, carrier and missile air units, `icbm`, `nukes`, carrier and missile-carrier ships, and their air and missile cargo.
  - `GAME_RECORD_CITY` gained `airUnits`, `airCapacity` and `airSpaceAvailable`.

### Revision 15 - SAS practical 6090

- **Date:** 2026-08-07
- **Git commit:** `1a80ca7cff111011fa27c8f19ebf19fe44b5fe0b`
- **Functional:** Yes
- **Change:** Added initial map/landmass geography and resource/yield context, recorded once per new game or loaded save:
  - `GAME_RECORD_GEOGRAPHY_SUMMARY`: counts and shares of land, sea, coast, ocean, lake and ice plots, map wrap, and the largest landmass.
  - Per landmass: `GAME_RECORD_LANDMASS` (size, center, habitable plots, starting players, coast-connected landmasses), `_NAVIGATION` (connections blocked by ice), `_COMPOSITION` (hills, peaks, rivers, fresh water, terrain and feature shares), `_YIELDS` (average food/production/commerce, raw and with bonus improvements), `_BONUS_SUMMARY` and `_BONUS_COORDS`.
  - Two legend rows explain the yield and composition fields.

### Revision 14 - SAS practical 6086

- **Date:** 2026-08-05
- **Git commit:** `bff444456275a42631f5ad449fec942dfb6ff310`
- **Functional:** Yes
- **Change:** Corrected SASGameRecord army accounting by separating true `combatUnits` from Civ4's narrower XML-based `militarySupportUnits` concept.
  - In `GAME_RECORD_PLAYER`, `militaryUnits`/`militaryUnitsDelta` became `combatUnits`/`combatUnitsDelta`, which count combat-capable units, and `militarySupportUnits`/`militarySupportUnitsDelta`, which count Civ4's `bMilitarySupport` units.
  - The old count could badly undercount late armies: at victory, Kublai had 81 combat units but 38 military-support units.

### Revision 13 - SAS practical 6085

- **Date:** 2026-08-05
- **Git commit:** `f651eeade3e95dcb49670625ee2fd5dcaa3a92dd`
- **Functional:** Yes
- **Change:** Added AI military-production information to SASGameRecord, alongside the BBAI diagnostics.
  - The new `GAME_RECORD_AI_MILITARY_PRODUCTION` row is part of each AI player's level-2 periodic snapshot; human players are skipped.
  - It gives `personalityBuildProb`, `unitSpending` against `maxUnitSpendingNoArea` and their gap, the Aggressive AI option, `financialTrouble`, strategy flags such as `economyFocus`, `dagger`, `alert1`/`alert2` and `finalWar`, the total-war plan counts, and the sneak-attack state.

### Revision 12 - SAS practical 6084

- **Date:** 2026-08-05
- **Git commit:** `b67e6210638191af81b21fd1c8079344c48365b1`
- **Functional:** Yes
- **Change:** Extended existing rows with espionage context, without adding rows. `GAME_RECORD_ESPIONAGE` gained `spending`, the actual rounded EP spent against each rival beside the existing allocation `weights`, and the AI strategy flags `bigEspionage` and `espionageEconomy`. `GAME_RECORD_CITY` gained each city's `espionageRate`, `espionageRateModifier` and `espionageDefenseModifier`.

### Revision 11 - SAS practical 6083

- **Date:** 2026-08-05
- **Git commit:** `cac3fa4d2bdd225f744c7ee3bc5231e63aad37d0`
- **Functional:** Yes
- **Change:** Renamed the feature from `SASGameSummary` to `SASGameRecord` throughout file names, symbols, XML defines and row names (`GAME_SUMMARY_*` -> `GAME_RECORD_*`).
  - This covers `SASGameSummaryLog.cpp/.h` (now `SASGameRecordLog.cpp/.h`), the `SAS_GAME_SUMMARY_*` defines (now `SAS_GAME_RECORD_LOG_LEVEL`, `SAS_GAME_RECORD_TURN_INTERVAL` and `SAS_GAME_RECORD_LOG_USE_TIMESTAMPED_FILENAME`), the `SASGameRecord_*.log` file names and the CI check `sas_game_record_log.py`.
  - The rows' fields are unchanged.

### Revision 10 - SAS practical 6077

- **Date:** 2026-07-22
- **Git commit:** `b80afdad17c550772150ccfc41ed01067897335c`
- **Functional:** Yes
- **Change:** Added territory development, runtime and mod identity, victory and game-limit context, AI victory stages and player-wide health and happiness sources:
  - Level-2 `GAME_SUMMARY_TERRITORY_DEVELOPMENT`: improved land and water shares, BFC vs suburb, `roaded`, irrigated and dry Farms, improved bonuses; level-3 `GAME_SUMMARY_TERRITORY_LANDSCAPE` with terrain, feature and bonus counts.
  - New `GAME_SUMMARY_MOD_CONTEXT` and `GAME_SUMMARY_SLOT_CONSTANTS`; `GAME_SUMMARY_GAME_SETTINGS` gains `victories`, `maxTurns` and `targetScore`, and `GAME_SUMMARY_PLAYER_SETUP` gains `traits` and `favoriteReligion`.
  - Level-2 `GAME_SUMMARY_AI_VICTORY_STAGES`; `GAME_SUMMARY_POLICIES` gains `playerExtraHealth`, `playerExtraHappiness` and their sources; `WAR_STARTED` gains the target's victory stage and spaceship parts.

### Revision 9 - SAS practical 6075

- **Date:** 2026-07-22
- **Git commit:** `22dc2f0abd71e870dcb333a5c82ed6c9338f5f18`
- **Functional:** Yes
- **Change:** Expanded state reporting with production overflow and loss, production-to-commerce conversion, wonder and project fail gold, pollution sources, city buildings, trade-capability unlocks, research overflow and clearer human or autoplay control:
  - `GAME_SUMMARY_ACTION` types `PRODUCTION_OVERFLOW` (kept, lost and unused overflow, gold; at level 2 only for loss or gold, every overflow at level 3) and level-2 `PRODUCTION_FAILED_TO_GOLD`.
  - Level 3 per city: new `GAME_SUMMARY_CITY_BUILDINGS`, `productionConversionX100` on `GAME_SUMMARY_CITY` and power fields on `GAME_SUMMARY_CITY_HEALTH`; level-2 `GAME_SUMMARY_POLLUTION` per player by source.
  - `techTrading`/`goldTrading` on team rows and `TECH_ACQUIRED`, `researchOverflow` on player and economy rows, and `humanSlot`/`autoplayControlled` on player rows.

### Revision 8 - SAS practical 6058

- **Date:** 2026-07-20
- **Git commit:** `0b7a1566d7c17085171cc0ea49a30ffe419aed33`
- **Functional:** Yes
- **Change:** Added war-declaration origins and sponsors, diplomacy memories, broader victory-progress context, project-victory reset/failure context and compact full-map revelation history:
  - `WAR_STARTED` now names the declarer, target, `cause`, war plan, sponsor, random event and masters; `WAR_ENDED` gives each side's remaining wars.
  - Level-3 `GAME_SUMMARY_DIPLO_MEMORIES` lists each AI's memories and their attitude toward each player.
  - `GAME_SUMMARY_VICTORY_PROGRESS_GENERAL` covers score, time, conquest, culture and diplomatic victory; actions record a spaceship reset when the capital is lost, or a failed launch.
  - `GAME_SUMMARY_MAP_REVELATION` replaces `GAME_SUMMARY_EXPLORATION`, separating incremental exploration from a full-map reveal by a tech.

### Revision 7 - SAS practical 6057

- **Date:** 2026-07-19
- **Git commit:** `05b03177383c158c0962000fb2979a06850456ef`
- **Functional:** Yes
- **Change:** Added final victory snapshots, project-victory progress, exploration history and map/environment change reporting, all at level 2:
  - On victory, a complete snapshot is forced at once, so the final state of every civilization is recorded.
  - `GAME_SUMMARY_VICTORY_PROGRESS` gained spaceship parts, launch, countdown, arrival turn and success chance; a new `SPACESHIP_LAUNCHED` action records the launch.
  - Plot changes and newly explored plots are buffered and written once per turn as coordinate lists (`GAME_SUMMARY_PLOT_CHANGES`, `GAME_SUMMARY_EXPLORATION`); unusual causes get a before/after `GAME_SUMMARY_PLOT_CHANGE` row.
  - `GAME_SUMMARY_ENVIRONMENT_TURN` gives each turn's pollution and global-warming values.

### Revision 6 - SAS practical 6046

- **Date:** 2026-07-16
- **Git commit:** `559ee966cbc17bcf6b9891acf367a9e0bfa10f24`
- **Functional:** Yes
- **Change:** Added factual army-concentration, attack-stack, Great Person use and espionage-action information to the structured record, alongside the matching BBAI diagnostics:
  - Level-3 `GAME_SUMMARY_CITY_UNIT_COMPOSITION` for cities holding 6+ military units: unit types, UnitAI types, group count, and the largest group's size, head AI, mission, mission plot and wounded units.
  - Level-2 `GAME_SUMMARY_ACTION` types: `GREAT_PERSON_USED` (with `use=` such as `DISCOVER_TECH` or `GOLDEN_AGE`), `GREAT_PERSON_DIED`, `ESPIONAGE_MISSION`, `SPY_INTERCEPTED` and `UNIT_CAPTURED`.
  - `GAME_SUMMARY_ESPIONAGE` gained spy counts, spies in foreign territory and cities, and fortify turns.

### Revision 5 - SAS practical 6034

- **Date:** 2026-07-13
- **Git commit:** `cecab8af1e29b99c0996bbf68418aebbb66dd0d7`
- **Functional:** No (helper refactor, same output)
- **Change:** Moved the local token switches `getSASGameSummaryTradeItemName` (`CvDeal.cpp`) and `getSASGameSummaryDiploEventName`/`getSASGameSummaryWarPlanName` (`CvPlayer.cpp`) into shared `getSASTradeItemType`, `getSASDiploEventType` and `getSASWarPlanType` in `CvGameCoreUtils`, which the new BBAI war logging also uses.
  - They return the same tokens, so the output is unchanged; downstream copied implementations should still review the helper change.

### Revision 4 - SAS practical 6033

- **Date:** 2026-07-13
- **Git commit:** `d8bdd0602e765b4d945e6a4e25f447415b074241`
- **Functional:** Yes
- **Change:** Made free-text fields parser-safe and added run-status and lifecycle rows, so stopped runs can be read without inferring from missing snapshots:
  - City, player, civilization, map-script and log-file names are quoted, with quotes, backslashes and line breaks escaped; XML type and count fields stay unquoted.
  - New `GAME_SUMMARY_RUN_STATUS` at each snapshot and lifecycle change: `reason`, alive and `eliminatedPlayers`, `winnerTeam`, `victory`, top score and power.
  - Level-2 `GAME_SUMMARY_ACTION` types `PLAYER_APPEARED`, `PLAYER_REVIVED`, `PLAYER_ELIMINATED` and `AUTOPLAY_STARTED`/`_ENDED`/`_CHANGED` with turns left.

### Revision 3 - SAS practical 6030

- **Date:** 2026-07-12
- **Git commit:** `26b0d5967d691fc5d59a350856ffc7597b47c290`
- **Functional:** Yes
- **Change:** Added Worker danger and death context (in BBAI's `WORKER_DEATH_CONTEXT` row, not in the record) and recorded in-game bonus appearances and disappearances.
  - The new level-2 `GAME_SUMMARY_BONUS_CHANGE` row is written only after elapsed turns start, so the initial map placement is skipped.
  - Its `action` is `appeared`, `disappeared` or `changed`, with `oldBonus`/`newBonus` and the plot's position, area, owner, terrain, feature, improvement, route, river, and working and plot city.

### Revision 2 - SAS practical 6026

- **Date:** 2026-07-11
- **Git commit:** `876158dff2f27852320810189730865c68fd69e7`
- **Functional:** Yes
- **Change:** Added AI Settler security context to the structured record, including nearby-unit and defender counts, to show whether Settlers were adequately protected:
  - New level-2 `GAME_SUMMARY_CITY_UNITS` row when a city builds or acquires a unit (`reason=built`/`acquired`): defenders (healthy/wounded), settlers, workers, attackers, best defender, visible enemies within 2 plots, nearest enemy and nearest other own city.
  - `GAME_SUMMARY_CITY` and `GAME_SUMMARY_CITIES` gained unit counts on city plots (`militaryUnits`, `civilianUnits`, `defenders`, `settlers`, `workers`).
  - `GAME_SUMMARY_ACTION type=SETTLER_GROUP_ATTACKED` gives each combat involving a Settler: the Settler's group size and defenders, units on the plot, and both sides' unit, AI type, strength and damage.

### Revision 1 - SAS practical 6022

- **Date:** 2026-07-10
- **Git commit:** `c023244d86276285ac0a6511f02316d71047dabc`
- **Functional:** Yes
- **Change:** Introduced the structured `SASGameSummary` recorder, independent of BBAI, writing `GAME_SUMMARY_*` rows to `SASGameSummary_*.log`:
  - Settings: `SAS_GAME_SUMMARY_LOG_LEVEL` (0 off), `SAS_GAME_SUMMARY_TURN_INTERVAL` for periodic snapshots and `SAS_GAME_SUMMARY_LOG_USE_TIMESTAMPED_FILENAME`.
  - Lifecycle and setup rows such as `GAME_SUMMARY_NEW_GAME_STARTED`, `GAME_SUMMARY_SAVE_LOADED`, `GAME_SUMMARY_GAME_SETTINGS` and `GAME_SUMMARY_PLAYER_SETUP`; level-2 `GAME_SUMMARY_ACTION` rows for techs, city ownership, wars, Great People, upgrades and victory.
  - Snapshot rows including `GAME_SUMMARY_ECONOMY`, `_EXPANSION`, `_WORKED_PLOTS`, `_STATISTICS`, `_CITY`, `_BATTLE_SUMMARY` and `_UNIT_COMPOSITION`.

## Maintenance template

The entry template, the `pending` commit and the other [shared rules](/_1_AdvCiv-SAS/Docs/revisions/README.md#shared-rules) apply; increment `SAS_SGR_REVISION` once for the next qualifying commit.

Current runtime Git/source identity is recorded independently by `GAME_RECORD_SOURCE_CONTEXT`.
