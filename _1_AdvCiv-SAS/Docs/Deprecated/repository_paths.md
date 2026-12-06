# Renamed repository paths

Use this reference to translate folder and file paths found in older commits, logs, discussions and historical records into the current ones.

Record a rename here when it is significant, not when it is old (the user, 2026-11-22):

- Significant: the old path reached players, modders or other readers, such as a file in a release, a path a guide or a player-facing feature names, or one many discussions and records cite. Even a short-lived path can matter if it shipped.
- Not significant: a move of development-only files no player or modder relies on, however long they sat there, such as the CI reference lists moved into `_0_Legacy/Docs/Manifests/` on 2026-11-22. The commit's own message is enough for those, and an entry here would only add noise.

## Menu

- [Legacy documentation](#legacy-documentation)
- [Modding resources](#modding-resources)
- [Dev logs](#dev-logs)
- [Better BTS AI's SVN history](#better-bts-ais-svn-history)
- [Text files with base AdvCiv's names](#text-files-with-base-advcivs-names)
- [Foreign advisors](#foreign-advisors)
- [Repository root](#repository-root)

## Legacy documentation

On 2026-11-03, commit `029cd420b` ("Reorganize legacy documentation and image namespaces") replaced `_0_Common_Docs` with a structured `_0_Legacy/Docs/` tree:

| Old path | Current path |
| --- | --- |
| `_0_Common_Docs/AdvCiv_Base_Doc/`, earlier `AdvCiv Base Doc/` | `_0_Legacy/Docs/AdvCiv/` |
| `_0_Common_Docs/BBAI_Doc/`, earlier `BBAI Doc/` | `_0_Legacy/Docs/BBAI/` |
| `_0_Common_Docs/BUG_Doc/`, earlier `BUG Doc/` | `_0_Legacy/Docs/BUG/` |
| `_0_Common_Docs/CIV4BUG_Sourceforge_net_All_Classes_Doc/civ4bug_pythonAPI_AllClasses_html.txt`, earlier in `CIV4BUG Sourceforge net All Classes Doc/` | `_0_Legacy/Docs/Civ4BUG_Python_API/all_classes_web.txt` |
| `_0_Common_Docs/K-Mod_Doc/`, earlier `K-Mod Doc/` | `_0_Legacy/Docs/K-Mod/` |
| `_0_Common_Docs/git_logs/` | `_0_Legacy/Docs/git_logs/`, since 2026-11-17 `_0_Legacy/Docs/dev_logs/`, see below |

- Why: "Common" did not say what the folder held, inherited documentation from the mods AdvCiv-SAS builds on. `_0_Legacy` names it and pairs with `_1_AdvCiv-SAS`, separating inherited reference material from our own, and its `Images/` folder took the base-AdvCiv UI screenshots in the same move.
  - The `_Doc` suffixes and the long SourceForge-derived names repeated what the folder already says, so they were shortened; the [Legacy README](/_0_Legacy/README.md) records each source.
- Our own records were updated to the new paths on 2026-11-17, the [C++ File Audit Album](/_1_AdvCiv-SAS/Docs/Source_Analysis/cpp_file_audit_album.txt) included, for easier grepping and archiving.

## Modding resources

On 2026-11-10, commit `3d6f100d1` ("Group LLM_Helpers into folders named by job, tidy the Docs folders, …") renamed the modding guides' folder and moved the two logging guides into it:

| Old path | Current path |
| --- | --- |
| `_1_AdvCiv-SAS/Docs/Modding_Ressources/` | `_1_AdvCiv-SAS/Docs/Modding_Resources/` |
| `_1_AdvCiv-SAS/Docs/README_Logging_Inventory.md` | `_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md` |
| `_1_AdvCiv-SAS/Docs/README_Logging_Flushing_Comparison.md` | `_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Flushing_Comparison.md` |

- Why: "Ressources" is the French spelling; the folder took the English one, like the rest of the repository.
- Old names remain where they match old commits: the markdownlint ignore globs for the archived changelogs and a commit-diff filtering test.
  - The user's Google Drive folder is still titled "Modding_Ressources", which AGENTS.md quotes as that folder's real title.
  - So the old spelling is not in the [retired names](/_1_AdvCiv-SAS/Docs/Deprecated/retired_names.md) check, which would fail on those correct uses.

## Dev logs

On 2026-11-17 both `git_logs` folders became `dev_logs`, and their files were renamed to match:

| Old path | Current path |
| --- | --- |
| `_0_Legacy/Docs/git_logs/git_log_anonymized_email_001_K-Mod.txt` | `_0_Legacy/Docs/dev_logs/dev_log_anonymized_email_001_K-Mod.txt` |
| `_0_Legacy/Docs/git_logs/git_log_anonymized_email_002_Base_AdvCiv.txt` | `_0_Legacy/Docs/dev_logs/dev_log_anonymized_email_002_Base_AdvCiv.txt` |
| `_1_AdvCiv-SAS/Docs/git_logs/git_log_anonymized_email_003_AdvCiv-SAS.txt` | `_1_AdvCiv-SAS/Docs/dev_logs/dev_log_anonymized_email_003_AdvCiv-SAS.txt` |

The light-source ZIP's generated files followed: `_SNAPSHOT_CONTEXT/git_log_since_tracked_advciv_sas_log.txt` became `dev_log_since_tracked_advciv_sas_log.txt`, and `pending_upstream/GIT_LOG.txt` became `DEV_LOG.txt`.

- Why: Better BTS AI (BBAI) is part of AdvCiv-SAS's older history, after Civ4CE's vanilla, Warlords and BtS code and before K-Mod, but its history came from SVN rather than Git.
  - The `commit_diffs` corpus lacked it, which showed while tracing KI#1090.2's bindings, and so did the message logs. Whether a revision came from Git or SVN, it is the same development history, so "dev" names it without the distinction.
  - Since the same change, `commit_diffs` holds its revisions as `BBAI_r<revision>.diff`, as the next section explains, and `_0_Legacy/Docs/dev_logs/dev_log_anonymized_email_000_BBAI.txt` holds their messages.
  - The two folders stay apart, as the repository splits inherited from SAS material: the pre-SAS logs are finished history, while the SAS log grows with each update. One numbering runs across both, and the same folder name finds both in one search; `commit_diffs` remains the single place to search all history at once.
- Old names remain where history needs them:
  - Commits before the rename, and so the `commit_diffs` corpus generated from them, keep the old paths.
  - The ZIP still summarizes `/git_logs/` and `/git_log_anonymized_email.txt` beside the new names, so those old commits stay summarized.
  - Our own records, the C++ File Audit Album and Known Issues included, cite the new paths; only verbatim copies such as the dev logs and published changelogs keep the old ones.

## Better BTS AI's SVN history

On the same day, Better BTS AI's SVN export moved into the `commit_diffs` corpus:

| Old path | Current path |
| --- | --- |
| `LLM_Helpers/context/svn_history/bbai/BBAI_r<revision>.diff` | `LLM_Helpers/context/commit_diffs/BBAI_r<revision>.diff` |
| `LLM_Helpers/context/svn_history/bbai/INDEX.txt` | its rows, segment `BBAI`, in `LLM_Helpers/context/commit_diffs/INDEX.txt` |
| `LLM_Helpers/context/svn_history/bbai/PATH_HISTORY_INDEX.txt` | its rows, `BBAI r<revision> …`, in `LLM_Helpers/context/commit_diffs/PATH_HISTORY_INDEX.txt` |
| `LLM_Helpers/formatting/apply_replacements.py` (renamed 2026-11-23, after the heredoc trap it avoids) | `LLM_Helpers/formatting/heredoc_safe_replace.py` |
| `Resource/Civ4Theme_DiploEras.thm` (renamed 2026-12-03, so its name says it is SAS's) | `Resource/Civ4Theme_SASDiploEras.thm` |

- Why: we used to keep separate homes for SVN and Git history, its diffs in `svn_history/` and our Git commits in `commit_diffs/`. That was brittle, easy to forget and needless: whichever system recorded it, it is all our history, and in one home a single grep covers every layer.
  - The `BBAI_r*.diff` files stay tracked there, while everything else in `commit_diffs/` is generated and Git-ignored, because our Git cannot regenerate SVN history.
  - The export's two index files were dropped: each revision file's header holds the same data, and rebuilding from the headers reproduced all 597 index rows and all 10,249 path rows exactly.
- Old names remain where history needs them: commits before the move keep the old paths, and the ZIP still keeps their patches out of our own commit diffs. Known Issues that cited the old folder now cite `commit_diffs/`.

Prepared by Claude code Opus 5.5, 2026-11-17.

## Text files with base AdvCiv's names

On 2026-11-22 the 37 text files SAS had renamed, on 2025-04-02 to `BUG_` prefixes or the `CIV4GameText_*` order and on 2026-01-15 with `_` for spaces, went back to base AdvCiv's exact names, spaces included:

| Old path | Current path |
| --- | --- |
| `Assets/XML/Text/BUG_Advanced_Combat_Odds_Options.xml` | `Assets/XML/Text/Advanced Combat Odds Options.xml` |
| `Assets/XML/Text/BUG_Advanced_Scoreboard_Options.xml` | `Assets/XML/Text/Advanced Scoreboard Options.xml` |
| `Assets/XML/Text/BUG_AdvancedCombatOdds_advc.xml` | `Assets/XML/Text/AdvancedCombatOdds_CIV4GameText.xml` |
| `Assets/XML/Text/BUG_Autolog_Options.xml` | `Assets/XML/Text/Autolog Options.xml` |
| `Assets/XML/Text/BUG_Autolog_CIV4GameText.xml` | `Assets/XML/Text/Autolog_CIV4GameText.xml` |
| `Assets/XML/Text/BUG_AutoSave_Options.xml` | `Assets/XML/Text/AutoSave Options.xml` |
| `Assets/XML/Text/BUG_Better_Espionage_Options.xml` | `Assets/XML/Text/Better Espionage Options.xml` |
| `Assets/XML/Text/BUG_Advisors_Options.xml` | `Assets/XML/Text/BUG Advisors Options.xml` |
| `Assets/XML/Text/BUG_City_Screen_Options.xml` | `Assets/XML/Text/BUG City Screen Options.xml` |
| `Assets/XML/Text/BUG_Core_Options.xml` | `Assets/XML/Text/BUG Core Options.xml` |
| `Assets/XML/Text/BUG_Main_Interface_Options.xml` | `Assets/XML/Text/BUG Main Interface Options.xml` |
| `Assets/XML/Text/BUG_Options_Screen.xml` | `Assets/XML/Text/BUG Options Screen.xml` |
| `Assets/XML/Text/BULL_Actions_Options.xml` | `Assets/XML/Text/BULL Actions Options.xml` |
| `Assets/XML/Text/BULL_City_Bar_Options.xml` | `Assets/XML/Text/BULL City Bar Options.xml` |
| `Assets/XML/Text/BULL_Misc_Hovers_Options.xml` | `Assets/XML/Text/BULL Misc Hovers Options.xml` |
| `Assets/XML/Text/BUG_Civ4lerts_Options_advc.xml` | `Assets/XML/Text/Civ4lerts Options.xml` |
| `Assets/XML/Text/CIV4GameText_Civ4lerts.xml` | `Assets/XML/Text/Civ4lerts_CIV4GameText.xml` |
| `Assets/XML/Text/CIV4GameTextInfos_CIV4PlotListEnhancementsInfo.xml` | `Assets/XML/Text/CIV4PlotListEnhancementsInfo.xml` |
| `Assets/XML/Text/CIV4GameText_Colors.xml` | `Assets/XML/Text/Colors_CIV4GameText.xml` |
| `Assets/XML/Text/BUG_CustDomAdv_Options.xml` | `Assets/XML/Text/CustDomAdv Options.xml` |
| `Assets/XML/Text/BUG_CustDomAdv.xml` | `Assets/XML/Text/CustDomAdv_CIV4GameText.xml` |
| `Assets/XML/Text/BUG_EventSigns_Options.xml` | `Assets/XML/Text/EventSigns Options.xml` |
| `Assets/XML/Text/CIV4GameText_EventSigns.xml` | `Assets/XML/Text/EventSigns_CIV4GameText.xml` |
| `Assets/XML/Text/Civ4GameText_Events_BTS_CorrectedTranslations.xml` | `Assets/XML/Text/EventText_CorrectedTranslations.xml` |
| `Assets/XML/Text/K-Mod_hints.xml` | `Assets/XML/Text/K-Mod hints.xml` |
| `Assets/XML/Text/BUG_MoreCiv4lerts_Options.xml` | `Assets/XML/Text/MoreCiv4lerts Options.xml` |
| `Assets/XML/Text/BUG_MoreCiv4lerts.xml` | `Assets/XML/Text/MoreCiv4lerts_CIV4GameText.xml` |
| `Assets/XML/Text/BUG_Not_Just_Another_Game_Clock_Options.xml` | `Assets/XML/Text/Not Just Another Game Clock Options.xml` |
| `Assets/XML/Text/BUG_Plot_List_Enhancements_Options.xml` | `Assets/XML/Text/Plot List Enhancements Options.xml` |
| `Assets/XML/Text/BUG_Reminder_Options.xml` | `Assets/XML/Text/Reminder Options.xml` |
| `Assets/XML/Text/CIV4GameText_Sevopedia.xml` | `Assets/XML/Text/Sevopedia_CIV4GameText.xml` |
| `Assets/XML/Text/CIV4GameText_Shortcuts.xml` | `Assets/XML/Text/Shortcuts_CIV4GameText.xml` |
| `Assets/XML/Text/BUG_Strategy_Overlay_Options.xml` | `Assets/XML/Text/Strategy Overlay Options.xml` |
| `Assets/XML/Text/BUG_StrategyOverlay.xml` | `Assets/XML/Text/StrategyOverlay_CIV4GameText.xml` |
| `Assets/XML/Text/BUG_TechWindow_Options.xml` | `Assets/XML/Text/TechWindow Options.xml` |
| `Assets/XML/Text/BUG_Unit_Naming_Options.xml` | `Assets/XML/Text/Unit Naming Options.xml` |
| `Assets/XML/Text/BUG_Unit_Naming.xml` | `Assets/XML/Text/Unit Naming.xml` |

- Why: the [inherited files audit](/_1_AdvCiv-SAS/Docs/Source_Analysis/inherited_files_audit.md#removed-or-renamed-from-base-advciv) listed them as removed from SAS, and with base AdvCiv's names each compares with its upstream copy by name.
- They shipped in releases and modmods may cite them, so they are recorded here.
- See also [KI#118](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-118): a rule naming game files with `_` was drafted with these renames and dropped, and its update note says why.

## Foreign advisors

On 2026-11-30 the Foreign advisors' one file was split by game topic (KI#1110):

| Old path | Current path |
| --- | --- |
| `Assets/Python/Screens/CvForeignAdvisor.py` | `Assets/Python/Screens/CvForeignTradeAdvisor.py` (F4), with F3's pages in `CvForeignDiplomacyAdvisor.py` and the shared code in the new `CvForeignAdvisorCommon.py` |

- Why: one class held both advisors' pages, and F3 was a subclass of it; the file name, kept since BtS, implied one advisor. See [KI#1110](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110).
- The old name shipped in releases, BtS and base AdvCiv use it, and many records cite it, so it is recorded here.

## Repository root

On 2026-12-02 development moved from the Steam Civ4 to the GOG one, so the repository's own folder moved:

| Old path | Current path |
| --- | --- |
| `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\AdvCiv-SAS` | `C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS` |

- Why: the GOG EXE lets a debugger stop in, step through and catch crashes in the DLL, which Steam's hides from it; see [Running SAS on the GOG copy](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md#running-sas-on-the-gog-copy).
- Records, logs and sample outputs written before the move keep the Steam path as recorded; scripts read the install from [`civ4_paths.py`](/LLM_Helpers/README.md#civ4_pathspy) rather than spelling it out.
- Claude Code names its per-project session folder after the repository's path, so sessions from before the move stay in the old folder; [`chat_export_paths.py`](/LLM_Helpers/chat_exports/chat_export_paths.py) reads both.
