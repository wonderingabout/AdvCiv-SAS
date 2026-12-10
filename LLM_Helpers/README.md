# External helper tools

Primary audience: coding agents (Claude Code, Codex, etc.) invoking these scripts on the user's behalf. Prefer agent-spec bullets over prose; show example output where it clarifies the contract.

This folder contains external development tools, mostly Python 3 scripts, for tasks outside Civ4's embedded Python runtime.

SASPilot, which reads and drives a running game, has its own root folder, [`SASPilot/`](/SASPilot/README.md), since 2026-11-20.

Platform-specific test programs live separately under [`tests/`](/tests/README.md); workflow-helper regression tests live under [`.github/workflows/tests/`](/.github/workflows/tests/README.md).

These scripts are meant for LLM-assisted workflows, balancing workflows, code review, refactoring support, report generation, and other tooling.

Maintained examples live centrally under [`Docs/examples`](/_1_AdvCiv-SAS/Docs/examples/); executable helpers stay here. The `sasgamerecord/` subfolder groups the raw game-record sample with the RNG-comparison report, while `handicap/` holds the comparison report and its pinned XML baseline, and `source_comparison/` retains the processed AdvCiv 1.12 reference.

Important distinction:

- Helper scripts may use modern Python 3.
- Output files do not automatically need to be Civ4 Python 2.4-compatible.
- Only source-rewrite helpers that modify Python files loaded by Civ4 must preserve Python 2.4-compatible target code.
- Text reports, tuning reports, XML summaries, and other external artifacts only need to be useful and accurate for their workflow.

Always review diffs before committing generated source changes.

## Folders

Each folder names the job its helpers do, so a helper is found by what it is for. The sections below follow the same folders, in the same alphabetical order. Only this README sits directly in `LLM_Helpers/`; generated reports go to the shared, Git-ignored `outputs/`.

| Folder | Holds |
| --- | --- |
| `art_viewing/` | finding, rendering and comparing art: [`nif_preview.py`](#nif_previewpy), [`civ4_assets.py`](#civ4_assetspy), [`fpk_tool.py`](#fpk_toolpy), [`gamefont_tga.py`](#gamefont_tgapy), [`make_era_backgrounds.py`](#make_era_backgroundspy), [`regenerate_art_samples.py`](#regenerate_art_samplespy) and others |
| `audits/` | reports of problems to review: [`ci_report.py`](#ci_reportpy), [`audit_define_keys.py`](#audit_define_keyspy), [`audit_unused_text_keys.py`](#audit_unused_text_keyspy), [`audit_cpp_logging_pregates.py`](#audit_cpp_logging_pregatespy), [`sevopedia_panel_inventory.py`](#sevopedia_panel_inventorypy) and others |
| `balance/` | gameplay values and their tuning: [`compare_handicap_infos.py`](#compare_handicap_infospy), [`autotune_speed_from_xml.py`](#autotune_speed_from_xmlpy), [`compare_speed_summaries.py`](#compare_speed_summariespy), [`military_tree_continuity.py`](#military_tree_continuitypy) |
| `chat_exports/` | readable transcripts of Claude Code, Codex and ChatGPT chats: [`claude_session_export_to_txt.py`](#claude_session_export_to_txtpy), [`openai_chat_export_to_txt.py`](#codex-and-chatgpt-transcript-helper), and `chat_export_paths.py`, which they share |
| `code_history/` | where code came from: [`svn_history_to_diffs.py`](#svn_history_to_diffspy), [`git_history_to_diffs.py`](#git_history_to_diffspy), [`svn_history_verify.py`](#svn_history_verifypy), [`svn_export_to_dev_log.py`](#svn_export_to_dev_logpy), [`history_lineage_tables.py`](#history_lineage_tablespy), [`inherited_files.py`](#inherited_filespy), and [`convert_advciv_manual_to_txt.py`](#convert_advciv_manual_to_txtpy), whose manual lists AdvCiv's changes by `advc.` tag |
| `commits/` | preparing a commit: [`stage_partial.py`](#stage_partialpy) stages part of a file without touching it |
| `context/` | reference corpora rather than helpers: `commit_diffs/`, generated except Better BTS AI's tracked SVN revisions, and [map-script originals](#inherited-map-script-reference-sources) |
| `desktop/` | controlling the computer rather than the game, for any app, in the two groups below; `layouts/` holds the apps' click points and saved window layouts |
| `desktop/`: windows and agent apps | [`desktop_windows.py`](#desktop_windowspy) screenshots, clicks, types into, lays out or closes a Civ4 window or any other app's, such as another agent's; [`agent_message.py`](#agent_messagepy) sends a tagged message to the Codex or Claude app |
| `desktop/`: records and captures | [`git_bash_history.py`](#git_bash_historypy) prints what the user did in Git Bash or VS Code's Git; [`contact_sheet.py`](#contact_sheetpy) puts the same regions of several captures on one labelled sheet; [`sound_check.py`](#sound_checkpy) records and measures what the speakers play; [`screen_record.py`](#screen_recordpy) records a monitor while a command runs and keeps the frames that changed |
| `diagnostics/` | SASGameRecord and BBAI log analysis: [`compare_sasgamerecord_rng.py`](#compare_sasgamerecord_rngpy), [`summarize_first_city_scouting.py`](#summarize_first_city_scoutingpy) and others, and [`toggle_dev_diagnostics.py`](#toggle_dev_diagnosticspy) with its [`define_values.py`](#define_valuespy) |
| `dll_builds/` | building, checking and debugging the DLL from an agent's shell: [`build_dll.py`](#build_dllpy) and [`debug_dll.py`](#debug_dllpy), and seeing where a running game spends its time: [`profile_civ4.py`](#profile_civ4py) |
| `exe_analysis/` | see the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#helpers-in-llm_helpersexe_analysis) |
| `formatting/` | layout rewrites that keep behavior, in any language: [`reflow_custom_comments.py`](#reflow_custom_commentspy), [`collapse_cpp_signatures.py`](#collapse_cpp_signaturespy), [`collapse_multiline_calls.py`](#collapse_multiline_callspy), the [single-line passes](#cvmaininterface-cleanup-reference-scripts), [`fix_line_endings.py`](#fix_line_endingspy), [`rename_identifiers.py`](#rename_identifierspy), [`split_python_module.py`](#split_python_modulepy), [`split_saspilot_help.py`](#split_saspilot_helppy) and others |
| `game_runs/` | running the game itself without a person at the keyboard, in the five groups below |
| `game_runs/`: starting and playing | [`run_autoplay.py`](#run_autoplaypy) launches Civ4 into a save, autoplays and exits; [`run_before_after.py`](#run_before_afterpy) autoplays the same saves with a base commit's DLL and the working one and compares them; [`start_game.py`](#start_gamepy) starts a turn-0 game with a chosen map, size and game options and leaves it open; reading and driving a running game as JSON is the job of [`SASPilot/`](/SASPilot/README.md) at the root |
| `game_runs/`: screen map | the screen map `civ4_ui_map.json`, with [`set_dropdown.py`](#civ4_ui_mapjson-capture_dropdownspy-and-set_dropdownpy), which chooses a dropdown item by name, and `capture_dropdowns.py`, which captures their lists; [`map_sevopedia.py`](#map_sevopediapy) maps each Sevopedia page's panels and EXPAND buttons; [`pedia_page_shots.py`](#pedia_page_shotspy) captures Sevopedia pages and compares two captures, to check that a refactor changed nothing; [`walk_menu_screens.py`](#walk_menu_screenspy) records the main-menu screens' vtables that SASPilot reads |
| `game_runs/`: checking clicks | [`check_points.py`](#check_pointspy) clicks named Civ4 points and reports what changed; [`run_steps.py`](#run_stepspy) runs clicks, keys and hovers in order with a capture of each on one sheet |
| `game_runs/`: captures | [`capture_screens.py`](#capture_screenspy) launches Civ4 itself, at any resolution or in fullscreen if asked, clicks through screens and saves full-size captures; [`capture_diplomacy.py`](#capture_diplomacypy) captures several leaders' trade screens in order; [`doc_screenshots.py`](#doc_screenshotspy) retakes the docs' screenshots from a list |
| `game_runs/`: art from the game | [`map_preview_dds.py`](#map_preview_ddspy) makes a map script's Simple Game preview from its minimap, with [`simple_game_scripts.py`](#simple_game_scriptspy) saying which scripts Simple Game lists |
| `housekeeping/` | keeping the development computer tidy: [`archive_old_files.py`](#archive_old_filespy) moves a folder's older entries into a dated subfolder; [`redact_image.py`](#redact_imagepy) covers personal details in a screenshot; [`python_versions.py`](#python_versionspy) reports when the helpers can move to a newer Python |
| `lib/` | code several helpers and CI share: [`civ4_paths.py`](#civ4_pathspy) says where the Civ4 install and its user folder are; [`era_backgrounds.py`](#era_backgroundspy) knows the diplomacy screen's era backgrounds |
| `packaging/` | building context corpora, for a light-source ZIP or locally: [`make_light_source_zip.py`](#make_light_source_zippy), [`refresh_commit_diffs.py`](#refresh_commit_diffspy) and `light_source_python24_linux.py` |
| `saspilot/` | tools agents built on [SASPilot](/SASPilot/README.md): the regression replays [`SASPilotReplay.py`](#saspilot) and their `sequences/`, sweeps and audits of commands and screens, scouting, site and plot helpers, `SASPilotTurns.py`, `SASPilotWatch.py` and `SASPilotSwapCompare.py` |

- Run a helper from the repository root by its path, for example `python LLM_Helpers/audits/ci_report.py`.
- A helper imports from its own folder, which Python puts on the import path when it runs a script.
  - `audit_cpp_logging_pregates.py` reuses the logging-call parser in `formatting/` and adds that folder itself.
  - `refresh_commit_diffs.py` refreshes the local `context/commit_diffs/` that local agents grep, without making a ZIP, through the packager's own commit-diff renderer, and the packager imports it back. So `packaging/` covers building those corpora whether they go into a ZIP or stay local; splitting the two files would make them import across folders both ways.
- Helpers find the repository root by walking up to the `LLM_Helpers` folder, not by a fixed number of parent folders, so moving one between folders does not break its paths.
- Put a new helper in the folder of its job, or start a new folder for a new kind of job rather than stretching one. [`folder_indexes.py`](/.github/workflows/README.md#builddocumentationfolder_indexespy) keeps this README's folders and sections in step with the folders on disk.

### Why folders are named by job

The helpers moved out of the flat `LLM_Helpers/` folder on 2026-11-10, and the folder names took three tries that day.

The first split named folders after languages and file types, and partly after the CI subjects. Those names said what a helper reads, not what it is for, so unrelated jobs shared a folder:

| Before | After | Why |
| --- | --- | --- |
| `xml/audit_define_keys.py`, `xml/autotune_speed_from_xml.py` | `audits/audit_define_keys.py`, `balance/autotune_speed_from_xml.py` | finding undeclared defines and tuning game speed only share the file type they read |
| `python/collapse_multiline_calls.py`, `source/fix_line_endings.py` | both in `formatting/` | nearly every helper is Python, so `python/` named nothing; both rewrite layout |
| `cpp/find_cpp_dead_code_candidates.py`, `cpp/collapse_cpp_signatures.py` | `audits/` and `formatting/` | one reports code to review, the other rewrites it |
| `assets/nif_preview.py` | `art_viewing/nif_preview.py` | `assets` would also fit asset balance or detection |

The second split named folders by job, and review of it renamed three that were still too broad or too narrow:

| Before | After | Why |
| --- | --- | --- |
| `archaeology/` | `code_history/` | archaeology is a way of investigating, used across the [Source Analysis](/_1_AdvCiv-SAS/Docs/Source_Analysis/README.md) records; these helpers only rebuild where the code came from |
| `archive/` | back into `formatting/` | it named a state, not a job; its single-line passes turned out general once their sandbox paths became arguments |
| `handoff/` | `packaging/` and `chat_exports/` | building a ZIP or local corpus and exporting a chat are different jobs that only share a reader |

`code_history/` is not a rename of `_1_AdvCiv-SAS/Docs/Source_Analysis/`: that folder holds the analysis records themselves, such as audits, reviews and archaeology findings, while `code_history/` holds tools whose output those records use.

Helper names follow the same idea: `audit_first_city_scouting.py` became `summarize_first_city_scouting.py`, since it summarizes logs rather than auditing code, and `audit_unit_obsolescence_continuity.py` became `military_tree_continuity.py`, after the [Military Tree](/_1_AdvCiv-SAS/Docs/README_Military_Tree.md) it checks.

- The move renamed old paths in place across the maintained documents, Known Issues and revision histories included, rather than adding notes that a helper used to live elsewhere: one path per helper keeps links and searches simple, and nobody has to remember the old layout. Only verbatim copies keep the flat paths: the dev logs, the archived changelogs and captured console output.
- Moving `LLM_Helpers/` itself under `_1_AdvCiv-SAS/`, which holds SAS documents and images, was considered and rejected. It is a working folder of tools, like `.github/` and `tests/`, which also sit at the root although they are SAS-specific.
  - At the root, commands stay short (`python LLM_Helpers/audits/ci_report.py`), and helpers reach `Assets/` and `CvGameCoreDLL/` one folder up.
  - Moving it would have lengthened every command and also changed the packager's history exclusions, `.gitattributes`, `.gitignore` and many CI checks, for no gain in finding a helper.

## Menu

- [`art_viewing/`](#art_viewing)
  - [Art viewing helpers](#art-viewing-helpers)
    - [`gamefont_tga.py`](#gamefont_tgapy)
    - [`make_era_backgrounds.py`](#make_era_backgroundspy)
    - [`image_formats.py`](#image_formatspy)
    - [`make_graph_line_art.py`](#make_graph_line_artpy)
    - [`art_preview.py`](#art_previewpy)
    - [`fpk_tool.py`](#fpk_toolpy)
    - [`civ4_assets.py`](#civ4_assetspy)
    - [`art_gallery.py`](#art_gallerypy)
    - [`art_search.py`](#art_searchpy)
    - [`plot_scene.py`](#plot_scenepy)
    - [`regenerate_art_samples.py`](#regenerate_art_samplespy)
    - [`tech_tree_image.py`](#tech_tree_imagepy)
    - [`nif_preview.py`](#nif_previewpy)
    - [`movie_frames.py`](#movie_framespy)
- [`audits/`](#audits)
  - [CI helpers](#ci-helpers)
    - [`ci_report.py`](#ci_reportpy)
  - [`find_cpp_dead_code_candidates.py`](#find_cpp_dead_code_candidatespy)
  - [Static audit helpers](#static-audit-helpers)
    - [`audit_cpp_logging_pregates.py`](#audit_cpp_logging_pregatespy)
    - [`audit_screen_init_layout.py`](#audit_screen_init_layoutpy)
    - [`audit_define_timing.py`](#audit_define_timingpy)
    - [`audit_define_keys.py`](#audit_define_keyspy)
    - [`audit_unused_text_keys.py`](#audit_unused_text_keyspy)
    - [`audit_engine_names.py`](#audit_engine_namespy)
    - [`sevopedia_panel_inventory.py`](#sevopedia_panel_inventorypy)
  - [Legacy XML duplicate discovery scanner (``scan_xml_duplicates-3.3.py``)](#legacy-xml-duplicate-discovery-scanner-scan_xml_duplicates-33py)
- [`balance/`](#balance)
  - [Game speed helper scripts](#game-speed-helper-scripts)
    - [`compare_speed_summaries.py`](#compare_speed_summariespy)
    - [`autotune_speed_from_xml.py`](#autotune_speed_from_xmlpy)
  - [Game info comparison helpers](#game-info-comparison-helpers)
    - [`compare_handicap_infos.py`](#compare_handicap_infospy)
  - [`military_tree_continuity.py`](#military_tree_continuitypy)
  - [Workflow rule for timeline tuning](#workflow-rule-for-timeline-tuning)
- [`chat_exports/`](#chat_exports)
  - [Codex and ChatGPT transcript helper](#codex-and-chatgpt-transcript-helper)
    - [Export from a ChatGPT share link](#export-from-a-chatgpt-share-link)
  - [Claude Code session transcript helper](#claude-code-session-transcript-helper)
    - [`claude_session_export_to_txt.py`](#claude_session_export_to_txtpy)
- [`code_history/`](#code_history)
  - [AdvCiv manual text conversion helper](#advciv-manual-text-conversion-helper)
    - [`convert_advciv_manual_to_txt.py`](#convert_advciv_manual_to_txtpy)
  - [`svn_history_to_diffs.py`](#svn_history_to_diffspy)
  - [`git_history_to_diffs.py`](#git_history_to_diffspy)
  - [`svn_history_verify.py`](#svn_history_verifypy)
  - [`svn_export_to_dev_log.py`](#svn_export_to_dev_logpy)
  - [`history_lineage_tables.py`](#history_lineage_tablespy)
  - [`inherited_files.py`](#inherited_filespy)
- [`commits/`](#commits)
  - [`stage_partial.py`](#stage_partialpy)
- [`context/`](#context)
  - [Inherited map-script reference sources](#inherited-map-script-reference-sources)
- [`desktop/`](#desktop)
  - [Driving desktop windows](#driving-desktop-windows)
    - [`desktop_windows.py`](#desktop_windowspy)
    - [`agent_message.py`](#agent_messagepy)
    - [`qdir_paths.py`](#qdir_pathspy)
    - [`git_bash_history.py`](#git_bash_historypy)
    - [`contact_sheet.py`](#contact_sheetpy)
    - [`sound_check.py`](#sound_checkpy)
    - [`screen_record.py`](#screen_recordpy)
- [`diagnostics/`](#diagnostics)
  - [SASGameRecord comparison helpers](#sasgamerecord-comparison-helpers)
    - [`summarize_first_city_scouting.py`](#summarize_first_city_scoutingpy)
    - [`compare_sasgamerecord_rng.py`](#compare_sasgamerecord_rngpy)
    - [`compare_sasgamerecord_runs.py`](#compare_sasgamerecord_runspy)
    - [`expand_sasgamerecord_city_deltas.py`](#expand_sasgamerecord_city_deltaspy)
    - [`summarize_sasgamerecord_volume.py`](#summarize_sasgamerecord_volumepy)
  - [Local development diagnostics toggle](#local-development-diagnostics-toggle)
    - [`toggle_dev_diagnostics.py`](#toggle_dev_diagnosticspy)
    - [`define_values.py`](#define_valuespy)
- [`dll_builds/`](#dll_builds)
  - [`build_dll.py`](#build_dllpy)
  - [`debug_dll.py`](#debug_dllpy)
  - [`profile_civ4.py`](#profile_civ4py)
- [`exe_analysis/`](#exe_analysis)
- [`formatting/`](#formatting)
  - [UI-map JSON formatting](#ui-map-json-formatting)
    - [`json_format.py`](#json_formatpy)
  - [Console colors](#console-colors)
    - [`console_colors.py`](#console_colorspy)
  - [Source blank-line cleanup](#source-blank-line-cleanup)
  - [SAS header after a sweep](#sas-header-after-a-sweep)
    - [`add_sas_header.py`](#add_sas_headerpy)
  - [Custom-comment logical reflow](#custom-comment-logical-reflow)
    - [`reflow_custom_comments.py`](#reflow_custom_commentspy)
  - [Python source cleanup helpers](#python-source-cleanup-helpers)
    - [`collapse_multiline_calls.py`](#collapse_multiline_callspy)
    - [`collapse_multiline_calls2.py`](#collapse_multiline_calls2py)
    - [`collapse_multiline_parens_safe.py`](#collapse_multiline_parens_safepy)
    - [`fix_matrix_indent.py`](#fix_matrix_indentpy)
    - [`collapse_flat_literals.py`](#collapse_flat_literalspy)
    - [`split_long_literals.py`](#split_long_literalspy)
    - [`wrap_python2_prints_for_linting.py`](#wrap_python2_prints_for_lintingpy)
    - [`collapse_multiline_brackets.py`](#collapse_multiline_bracketspy)
    - [`heredoc_safe_replace.py`](#heredoc_safe_replacepy)
    - [`hoist_loop_text_lookups.py`](#hoist_loop_text_lookupspy)
    - [`move_defines_to_tunables.py`](#move_defines_to_tunablespy)
    - [`fix_line_endings.py`](#fix_line_endingspy)
    - [`rename_identifiers.py`](#rename_identifierspy)
    - [`split_python_module.py`](#split_python_modulepy)
    - [`split_saspilot_help.py`](#split_saspilot_helppy)
  - [C++ source cleanup helpers](#c-source-cleanup-helpers)
    - [`reflow_cpp_logging_calls.py`](#reflow_cpp_logging_callspy)
    - [`collapse_cpp_log_guards.py`](#collapse_cpp_log_guardspy)
    - [`collapse_cpp_signatures.py`](#collapse_cpp_signaturespy)
    - [`collapse_cpp_inline_returns.py`](#collapse_cpp_inline_returnspy)
    - [`collapse_cpp_inline_statements.py`](#collapse_cpp_inline_statementspy)
  - [CvMainInterface cleanup reference scripts](#cvmaininterface-cleanup-reference-scripts)
    - [`singleline_pass.py`](#singleline_passpy)
    - [`singleline_pass_comments.py`](#singleline_pass_commentspy)
    - [`singleline_pass3_comments_and_long.py`](#singleline_pass3_comments_and_longpy)
    - [`comment_cleanup_pass_v2.py`](#comment_cleanup_pass_v2py)
    - [Comparison with Base AdvCiv 1.12's Main Interface processed similarly](#comparison-with-base-advciv-112s-main-interface-processed-similarly)
    - [Notes](#notes)
      - [ChatGPT sandbox path note](#chatgpt-sandbox-path-note)
      - [Safety rule for source-rewrite helpers](#safety-rule-for-source-rewrite-helpers)
  - [Markdown documentation cleanup helpers](#markdown-documentation-cleanup-helpers)
    - [`reflow_markdown_prose.py`](#reflow_markdown_prosepy)
- [`game_runs/`](#game_runs)
  - [Unattended game runs](#unattended-game-runs)
    - [`run_autoplay.py`](#run_autoplaypy)
    - [`run_before_after.py`](#run_before_afterpy)
    - [`civ4_ui_map.json`, `capture_dropdowns.py` and `set_dropdown.py`](#civ4_ui_mapjson-capture_dropdownspy-and-set_dropdownpy)
    - [`hover_tooltips.py`, `export_pedia_concepts.py` and `export_bug_options.py`](#hover_tooltipspy-export_pedia_conceptspy-and-export_bug_optionspy)
    - [`check_points.py`](#check_pointspy)
    - [`run_steps.py`](#run_stepspy)
    - [`doc_screenshots.py`](#doc_screenshotspy)
    - [`capture_diplomacy.py`](#capture_diplomacypy)
    - [`capture_screens.py`](#capture_screenspy)
    - [`map_preview_dds.py`](#map_preview_ddspy)
    - [`merged_screenshots.py`](#merged_screenshotspy)
    - [`simple_game_scripts.py`](#simple_game_scriptspy)
    - [`start_game.py`](#start_gamepy)
    - [`map_sevopedia.py`](#map_sevopediapy)
    - [`pedia_page_shots.py`](#pedia_page_shotspy)
    - [`walk_menu_screens.py`](#walk_menu_screenspy)
- [`housekeeping/`](#housekeeping)
  - [Folder upkeep](#folder-upkeep)
    - [`archive_old_files.py`](#archive_old_filespy)
    - [`unzip_flat.py`](#unzip_flatpy)
  - [Screenshot privacy](#screenshot-privacy)
    - [`redact_image.py`](#redact_imagepy)
  - [Python upkeep](#python-upkeep)
    - [`python_versions.py`](#python_versionspy)
- [`lib/`](#lib)
  - [Shared code](#shared-code)
    - [`civ4_paths.py`](#civ4_pathspy)
    - [`era_backgrounds.py`](#era_backgroundspy)
    - [`prerequisites.py`](#prerequisitespy)
- [`packaging/`](#packaging)
  - [Source packaging and generated-history helpers](#source-packaging-and-generated-history-helpers)
    - [`make_light_source_zip.py`](#make_light_source_zippy)
      - [General](#general)
      - [Example of creating a light source ZIP in Downloads folder (light_source ZIP) (Git Bash)](#example-of-creating-a-light-source-zip-in-downloads-folder-light_source-zip-git-bash)
      - [Example of output (light_source ZIP) (Git Bash)](#example-of-output-light_source-zip-git-bash)
        - [Cached-run example](#cached-run-example)
        - [Full-refresh example](#full-refresh-example)
      - [Notes (light_source ZIP)](#notes-light_source-zip)
    - [`refresh_commit_diffs.py`](#refresh_commit_diffspy)
- [`saspilot/`](#saspilot)
- [General notes for future LLM helpers](#general-notes-for-future-llm-helpers)

## `art_viewing/`

### Art viewing helpers

#### `gamefont_tga.py`

- Views and rearranges glyphs in Civ4's `GameFont.tga` / `GameFont_75.tga` with only Python 3's standard library, since agents' image readers cannot open `.tga` files and Pillow is not installed.
- `preview` writes a region, enlarged, as a PNG the image reader can open; `grid` lists the magenta grid lines, to find row tops and the column pitch; `move` copies glyph cells between slots, or from another font of the same size.
- `dds` (2026-12-03) writes one glyph as a button image, for places that take a button but draw no font symbols, such as the diplomacy screen's header.
- Handles only the uncompressed 32-bit TGAs that Game Font Editor writes, and fails on anything else.
- The [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#game-font-glyphs) explains the grid, the commands and the 2026-11-08 example that moved the Camel, Peat and Hit Movies glyphs into BonusInfo order.

```bash
python LLM_Helpers/art_viewing/gamefont_tga.py preview Assets/Res/Fonts/GameFont.tga bonus_rows.png --box 0 175 560 222 --zoom 3
```

#### `make_era_backgrounds.py`

Draws the diplomacy screen's era backgrounds, about a dozen per era, and writes [Civ4Theme_SASDiploEras.thm](/Resource/Civ4Theme_SASDiploEras.thm), which lists them for the game; see [KI#1082.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.3).

- Each run also writes the [palette showing them all](/_1_AdvCiv-SAS/Images/ui_other/1.977_diplomacy_backgrounds_palette.PNG) with their numbers, your own included, and sample text to see how each reads; `--refresh` does only that, after changing pictures by hand.
- `--add` adds your own `.dds`, `.png`, `.jpg` or `.tga` to an era and says its number; restart Civ4 once to load it.
- With no option it draws them all again, leaving the ones you added; `--era classical` draws only that era.

```powershell
python LLM_Helpers/art_viewing/make_era_backgrounds.py --refresh
python LLM_Helpers/art_viewing/make_era_backgrounds.py --add modern my_picture.dds
```

#### `image_formats.py`

- Saves one screenshot as JPG at several qualities, PNG and PNG with 256 colors, and puts a region of each side by side, its contrast raised so a change of one or two shades shows, under each format's size and its mean error; needs Pillow.
- Written on 2026-12-08 for [KI#7.4](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-7.4): JPG had turned the diplomacy screen's dark plain backgrounds into patches the game does not show. Use it to choose how to save a screenshot whose colors matter; `--width` scales it first, as for a docs crop.

```bash
python LLM_Helpers/art_viewing/image_formats.py screenshot.png --box 345 150 480 800 --out formats.png
```

#### `make_graph_line_art.py`

Writes the colored lines and arrow heads of the Technology Advisor and the Sevopedia's trees; run it after changing a color in it. See [KI#1082.6](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.6).

#### `art_preview.py`

- Puts Civ4 art (`.dds`, `.tga`, `.png`) side by side in one labelled PNG that an agent's image reader can open; needs Pillow.
- Takes file paths or XML `<Button>` strings, and searches case-insensitively like the game: the mod, then BtS, Warlords and the original game (loose, then packed), then the extracted Caveman2Cosmos, History Rewritten and Realism Invictus folders; `--root` and `--fpk` add others.
- For an atlas string it cuts the 64-pixel cell (column and row counted from 1) out of the atlas, else uses the standalone file, reading BtS's packed `.FPK` archives through `fpk_tool.py`. The [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md) shows how it chose Peat Works' button.

```bash
python LLM_Helpers/art_viewing/art_preview.py art/craft/art/peatgatherer.dds Art/AdvCiv_SAS/Bonuses/Peat/Peat_button.dds --out compare.png
```

#### `fpk_tool.py`

- Lists and extracts files from Civ4's packed `.FPK` archives, which PakBuild and Dragon UnPACKer open only through their windows; no dependencies.
- Checked on BtS's `Art0.FPK` and the Final Frontier `STArt3.FPK`; the [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#packed-fpk-archives) describes the format.

```bash
python LLM_Helpers/art_viewing/fpk_tool.py list "../../../Assets/Art0.FPK" "*atlas*"
```

#### `civ4_assets.py`

- Finds Civ4 art as the game does for a mod: its loose files, then its FPKs, then BtS's, Warlords' and the original game's; uses `fpk_tool.py` and no other dependencies.
- `defines PATTERN` lists art defines from the mod's art XML, `locate PATH` names the layer that supplies a file, and `stage PATH` copies its folder, merged from all layers, with any textures its NIFs name from elsewhere.
- `nif_preview.py --mod` uses it to render another mod's leaders and units by `ART_DEF_` type; see [Other mods' art](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#other-mods-art).

```bash
python LLM_Helpers/art_viewing/civ4_assets.py --mod "Realism Invictus" defines "ART_DEF_UNIT_APACHE*"
```

#### `art_gallery.py`

- Renders a mod's leaders, units or other art defines in bulk through `nif_preview.py --mod`, keeps each as a PNG for Windows thumbnails, and lays them out on grid sheets; needs what `nif_preview.py` needs.
- Filters units and buildings by domain, unit combat or kind of building, and era from the mod's XML; `--labels` writes names and those facts under each picture. See [Galleries](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#galleries).

```bash
python LLM_Helpers/art_viewing/art_gallery.py "$TEMP/civgold_leaders" --mod "CIV Gold" --labels
```

#### `art_search.py`

- Finds the terrains, features, buildings or units (`--kind`, with `--era` for the last two) whose Type matches a regular expression in every installed mod, skipping entries a mod inherits unchanged from the base game, and draws each through its own mod's art, as one sheet labelled with the mod; `--list` lists the matches only. See [Searching mods](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#searching-mods).

```bash
python LLM_Helpers/art_viewing/art_search.py "MARSH|SWAMP|WETLAND|BOG|MANGROVE|MUD" marshes.png
```

#### `plot_scene.py`

- Builds the map plots `nif_preview.py` draws, from the mod's XML and art; run on its own, it draws a mod's every terrain, plot type and feature as one labelled sheet, `--match` keeping the plots whose label matches. See [Plots](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#plots-terrain-features-and-plot-types).

```bash
python LLM_Helpers/art_viewing/plot_scene.py c2c_peaks.png --mod Caveman2Cosmos --match "^peak"
```

#### `regenerate_art_samples.py`

- Renders again every sample picture in `_1_AdvCiv-SAS/Images/LLM` that `nif_preview.py` or `art_gallery.py` made, with the Art Tools Guide's commands, finding base-game files through this mod as the game does; run it after renderer changes and review the pictures before committing.
- `--list` shows each sample's command; a pattern such as `"*grace*"` renders only matching samples. Movie, audio and hand-assembled comparison pictures are not covered.
- A complete, successful run records the renderer's code fingerprint in `art_samples_fingerprint.json`, which the [art sample freshness](/.github/workflows/README.md#builddocumentationart_samplespy) CI check compares with the current code.

```bash
python LLM_Helpers/art_viewing/regenerate_art_samples.py "*leaderhead*"
```

#### `tech_tree_image.py`

Draws any mod's tech tree from its XML in the style of our Technology Advisor, to compare it with ours: solid lines for required techs, dotted ones where one of several is enough. See [KI#1082.6](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.6).

- `python LLM_Helpers/art_viewing/tech_tree_image.py AdvCiv_base_1.14_renamed --title "Base AdvCiv 1.14" --out _0_Legacy/Images/advisors/0.612_tech_tree_advciv.png`
- No game needed. Names come from the techs' types, so they can differ slightly from the game's.

#### `nif_preview.py`

- Draws a `.nif` model as a PNG close to NifSkope's view, which shows it only in its window: textured per pixel with a depth buffer, skinned meshes posed by their bones, over a floor grid; needs numpy, PyFFI, setuptools and Pillow.
- With `--scene-camera` and `--frames N`, draws a scene such as a religion-founding movie through its own camera at N moments of its animation.
- With `--leader-background BACKGROUND.kfm`, draws a leaderhead over its backdrop. Add a clip to sample poses with fixed framing, or use a `.gif` output to loop those samples. See the [Grace O’Malley example](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#scenes-and-movies).
- Pass a `.kfm` to list event codes, add `--clip EVENT` to inspect a clip, or add a PNG output path to render it. Pass a `.kf` on its own to inspect it, or use `--kf FILE` with a NIF and a PNG output path. See the [Peat Works and Llama Kamayuq examples](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#scenes-and-movies).
- With `--mod MOD`, the asset may be an `ART_DEF_` type or an `Art/...` path from another mod, found through [`civ4_assets.py`](#civ4_assetspy).
- With `--mod`, a `TERRAIN_`, `FEATURE_`, `BONUS_` or `IMPROVEMENT_` asset, or `--on-plot`, `--terrain`, `--feature` and `--plot`, draws a map plot through `plot_scene.py`, starting from what the XML allows; see [Plots](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#plots-terrain-features-and-plot-types).
- An `.mp4` output is a video at `--fps` with `--sound`; a `RELIGION_` asset with `--mod` gives its founding scene with its sound. See [Videos with sound](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#videos-with-sound).
- Not the game's particles, effects or exact lighting; see the [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#nif-models) for how it was built and its limits.

```bash
python LLM_Helpers/art_viewing/nif_preview.py Assets/Art/AdvCiv_SAS/Improvements/Peat_Works/nif/camp_fx.nif peat_works.png
```

#### `movie_frames.py`

- Turns a movie (Bink `.bik`, or anything ffmpeg reads) into a sheet of evenly spaced frames, and with `--audio` its sound into a waveform picture with mean and peak loudness, since agents can see images but not watch or hear; needs ffmpeg and Pillow.
- A `.gif` output loops the movie or an excerpt selected with `--start` and `--duration`. Set `--fps` and `--width` to control the preview size and smoothness.
- With `--audio-only`, takes an audio file such as an MP3 or WAV and writes its waveform to the output path.
- An `.mp4` output converts the movie with its sound, playable in VLC, browsers and Windows' own player; write it outside the repository.
- See the [Art Tools Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Art_Tools.md#scenes-and-movies) for the Natya Shastra example.

```bash
python LLM_Helpers/art_viewing/movie_frames.py Assets/Art/AdvCiv_SAS/Buildings/Natya_Shastra/movie/Meenakshi.bik natya.png --audio natya_audio.png
```

## `audits/`

### CI helpers

#### `ci_report.py`

Writes every CI failure to one text file, so one pass can fix them all rather than one push per failure.

- `python LLM_Helpers/audits/ci_report.py`: runs each workflow's `run:` steps here. New checks need no change to the helper, as it reads the workflows.
  - It compares with what GitHub would: the upstream commit when HEAD differs from it, which after an amend is the commit being replaced; HEAD itself when HEAD is pushed and the working tree holds the next commit's edits; else the parent. `--base` overrides this.
    - On 2026-11-12 the parent was used for an uncommitted candidate on top of a pushed HEAD, which mixed that pushed commit's changes into the report.
    - On 2026-11-09 a run compared with the parent passed, as `plot_scene.py` was new there, while GitHub, comparing with the replaced commit, failed a changed signature.
  - Most checks read the working tree. Eight judge the commits of a push instead: the SASGameRecord and Runtime revision checks, the commit-reference check, the four DLL checks and the KI title check.
    - So staged changes become a temporary commit on top of HEAD, made with `git commit-tree`, which moves no branch and touches no file, and those checks judge it as the pushed commit. Unstaged development values stay out, as they would from the real commit.
    - `--message FILE` gives that commit the draft message; without it, a placeholder makes the title and `[ci_update_dll]` checks fail as a reminder. With nothing staged, they judge HEAD.
    - Before 2026-11-12 these checks only saw commits, so an uncommitted candidate passed them without being judged. A run passed locally while GitHub failed the commit that followed: `map_preview_dds.py` had begun reading SGR rows without the `SAS_SGR_REVISION` bump the rule asks for. Rerun on that state, the new run fails the same check, as GitHub did.
  - The diagnostic default checks read staged content, so unstaged development values do not fail them.
  - To judge a candidate without touching the user's index, point `GIT_INDEX_FILE` at a copy of `.git/index` and stage into the copy, such as everything but `GlobalDefines_advciv_sas.xml`'s development values.
    - The helper-test groups of `checks-tests.yml` then fail, as the temporary repositories they create inherit `GIT_INDEX_FILE`, and their `git add .` exits with 128; on 2026-11-24 all five failed that way and passed, 576 tests, when run again without it. Run them separately, with `GIT_INDEX_FILE` unset.
  - Markdownlint and Python 2.4 run through local Node.js and `C:\Python24\python.exe`; a missing tool is listed as not covered. The predump refresh workflow is not run.
- `python LLM_Helpers/audits/ci_report.py github`: reads GitHub's results for a commit, `--sha` or HEAD. Failed workflows and steps come from the public API; their failure text needs `gh auth login` once, as GitHub gives logs only to signed-in users.
- Output: `LLM_Helpers/outputs/ci_report.txt`, Git-ignored, or `--out`. Exit code 1 when something failed or GitHub's run has not finished.
- Each failure keeps its last 200 lines of output. Requires PyYAML, Git Bash and, for GitHub, `curl`.

### `find_cpp_dead_code_candidates.py`

Conservative C++ dead-code candidate finder for LLM/manual review.

- Does not edit files and does not prove code is dead.
- Scans the DLL source for likely review targets such as disabled macro/test infrastructure, existing `#if 0` blocks, and low-reference qualified functions.
- Use `--focus high` for the least noisy report; it skips low-reference functions and focuses on macro/test candidates and existing disabled blocks.
- Use `--include-risky-low-reference` only for deeper manual review because Civ4 DLL code can be reached through EXE callbacks, Python/Cy exports, virtual dispatch, serialization, macros, and debug-only paths.
- Writes timestamped Markdown reports under `LLM_Helpers/outputs` by default.
- First practical use: identified `ReproTest.cpp` as disabled reproducibility-test infrastructure that was still compiled in normal builds, leading to the `ENABLE_REPRO_TEST` compile-gate cleanup.
- Always review the report with an LLM/human before changing source code; prefer compile-gating disabled test/debug infrastructure over deleting inherited code.

Default report:

```powershell
python ./LLM_Helpers/audits/find_cpp_dead_code_candidates.py
```

High-signal report:

```powershell
python ./LLM_Helpers/audits/find_cpp_dead_code_candidates.py --focus high
```

Optional explicit output:

```powershell
python ./LLM_Helpers/audits/find_cpp_dead_code_candidates.py --output LLM_Helpers/outputs/cpp_dead_code_candidates_manual.md
```

### Static audit helpers

#### `audit_cpp_logging_pregates.py`

Advisory C++ audit for obvious BBAI/SASGameRecord caller-side pre-gating omissions.

- Reports direct `logBBAI`, `logSASGameRecord...`, `recordSASGameRecord...`, `noteSASGameRecord...`, and custom `SAS_log...` calls that have no recognizable same-line or enclosing logging gate.
- Understands ordinary outer gates such as `if (bLogPlotChange) { ... }`, so one gate around a logging-only loop is not mistaken for a missing per-call gate.
- `--late-gates` also reports `&&` conditions where a recognizable logging gate appears after earlier predicates, including long calls whose argument tail continues on later lines; these are review candidates for moving the cheap gate first when evaluation order is genuinely independent.
- `--message-style` additionally flags active literal BBAI messages with prose/dynamic prefixes or leading indentation. It skips commented-out calls and nonliteral formats; this is advisory and does not rename events or remove duplicates automatically. Guard collapsing alone does not normalize message text, and shared blocks with several calls still need manual review.
- Heuristic only: caller topology, side effects, and unusual control flow cannot be proved from text. Do not auto-rewrite from this report and do not make it blocking CI.
- `BBAILog.cpp` and `SASGameRecordLog.cpp` are skipped by default because their internal logger topology is intentionally special; use `--include-log-implementations` for a deeper manual audit.

```bash
python LLM_Helpers/audits/audit_cpp_logging_pregates.py CvGameCoreDLL
python LLM_Helpers/audits/audit_cpp_logging_pregates.py CvGameCoreDLL/CvCity.cpp --late-gates
```

#### `audit_screen_init_layout.py`

Report-only audit of Civ4 Python screens: per class, the upper-case layout values, such as `W_SCREEN` or `X_EXIT`, set in `__init__` and set again in another method, and those no code in their own file reads: a shared helper may still read one, as the Legend helper in `SASUtils.py` reads the Hall of Fame's `Z_CONTROLS`.

- Written for [KI#1098.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1098.3), whose screens set 1024 x 768 placeholders in `__init__` that a runtime layout replaced before any use; it found them in `CvDanQuayle.py`, `CvHallOfFameScreen.py`, `CvDawnOfMan.py` and `CvPolicyAdvisorScreen.py`.
  - A value set again only under a condition stays, as the Policy Advisor's `DX_CORPORATION` does: it is the fallback when no corporation exists.
- `--only-resolution` limits it to classes that read `getXResolution`/`getYResolution` somewhere; `--all-names` adds lower-case state such as `bPlaying`, which is usually meant to start in `__init__` and change later.
- Heuristic and text-based: it does not follow inheritance, `getattr` or reads from other modules, such as a Sevopedia page's `self.top.W_PEDIA_PAGE`, so check each hit before removing anything. The [`python_dead_stores.py`](/.github/workflows/README.md#buildsourcepython_dead_storespy) CI check guards the same mistake within one method.

```bash
python LLM_Helpers/audits/audit_screen_init_layout.py --only-resolution Assets/Python
```

#### `audit_define_timing.py`

Report-only audit of when each GlobalDefines define, SAS or inherited, takes effect, from how its readers in the DLL and runtime Python read it: no cache detected, kept (in a DLL static, member or global, a Python module variable, an `__init__` value, an attribute or a lazy cache), or only while loading or setting up.

- Written on 2026-11-26 to choose which defines [`SASLiveDefineOverrides.txt`](/SASLiveDefineOverrides/SASLiveDefineOverrides.txt) may override and which belong in its NoEntry list; see [KI#128.5](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128.5).
  - A kept reader needs its read changed before an override reaches it, and a startup-only define belongs in NoEntry.
  - "No cache detected" was "ready" at first: Codex's review (GPT-6.2-Sol) pointed out that a read fresh each time its function runs may sit in a function that runs only during setup, such as the main menu's music pool, so check before relying on an override.
- It follows a C++ reader one level up: a read inside a helper whose every caller keeps the result or runs at load counts as kept or startup, as BBAI's category levels are, which `cacheSASBBAILogSettings` copies once.
- Heuristic and text-based, so verdicts marked "by hand" need reading: a name built at runtime, such as `"SAS_BILLBOARD_SCALE_PCT_FONT_%d" % i`, one listed in a table another function reads, or one whose enclosing function it cannot tell.
- Since 2026-11-26 it covers inherited defines too, as the user asked for the Python define inventory: it reads every file `CvXMLLoadUtility::SetGlobalDefines` loads, in that order, from the mod or else from BtS's `Assets/XML`, and labels each define by the file that first defines it.
  - A define only the EXE reads, as many of BtS's `GlobalDefines.xml` and `PythonCallbackDefines.xml` are, shows as unread.
- Its first Python inventory, the same day, listed 33 reads as import-time, of which 16 were not ([KI#128.6](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128.6)):
  - 14 in `CvMapGeneratorUtil.py`'s `__init__` bodies, whose signatures span several lines with AdvCiv's `# </advc.137>` at a lower indent, which closed the def; a line starting inside open brackets now keeps its scope;
  - 2 in `SASDefineGuard.py`, constants holding a define's name, such as `SAS_LAUNCH_GUARD_TEST_INT_DEFINE = "SAS_LAUNCH_GUARD_TEST_INT"`, which read nothing and are now skipped.
  - [`python_define_reads_import.py`](/.github/workflows/README.md#buildsourcepython_define_reads_importpy), which tokenizes scope independently, found the same 16 real ones.
- Writes `LLM_Helpers/outputs/define_timing.md`, with counts per verdict, origin and family and every reader per define; `--scope sas` or `--scope inherited` narrows it, and `--define NAME` prints one define's readers.
- `--readers` writes `LLM_Helpers/outputs/define_readers.md` instead: who reads each define, the DLL, Python, both, BtS's EXEs alone, through `audit_engine_names.py`'s string search, or nobody found.
  - Added on 2026-11-27 for the user's question of which defines could leave GlobalDefines for a central Python settings file: of 1,448, 163 SAS defines were read by Python alone, and BtS's `GlobalDefines.xml` was the only define file the repository lacked ([KI#1104.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1104.2)).
  - A define in AdvCiv's GlobalDefines enum list counts for the DLL, which caches it; the first run set those aside, so `COMBAT_DAMAGE` showed as read by nobody.

```bash
python LLM_Helpers/audits/audit_define_timing.py
python LLM_Helpers/audits/audit_define_timing.py --define SAS_UI_FONT_LABEL
python LLM_Helpers/audits/audit_define_timing.py --scope inherited --out LLM_Helpers/outputs/define_timing_inherited.md
python LLM_Helpers/audits/audit_define_timing.py --readers
```

#### `audit_define_keys.py`

- Report-only. Does not modify source.
- Audits literal `getDefine{BOOL,FLOAT,INT,STRING}("X")` across both Python and DLL source:
  - `Assets/Python/**/*.py`
  - `CvGameCoreDLL/**/*.{cpp,h}` (skip with `--no-dll`)
- Checks each used key against `<DefineName>` declarations from:
  - mod `Assets/XML/*.xml`
  - base BTS `*.xml` (auto: `<mod-root>/../../Assets/XML/`, override `--bts-xml-dir`)
  - vanilla Civ4 `*.xml` (auto: `<mod-root>/../../../Assets/XML/`, override `--vanilla-xml-dir`)
  - any `--extra-xml <file-or-dir>` (repeatable)
- Variable-arg calls (`gc.getDefineINT(szVar)`, `GC.getDefineINT(SOME_MACRO)`) counted only, not audited.
- Use this instead of a runtime `getDefineINTOrFail` wrapper: no clean missing sentinel (returns `0`/`""` for both missing and legit zero/empty). `SASDefineGuard.verify_or_raise()` handles the wholesale "defines didn't load" case; this script handles per-key drift.
- Exit 1 on drift, 0 otherwise. Writes timestamped report to `LLM_Helpers/outputs/` by default.

```powershell
python LLM_Helpers\audits\audit_define_keys.py
python LLM_Helpers\audits\audit_define_keys.py --show-callsites
python LLM_Helpers\audits\audit_define_keys.py --no-dll
python LLM_Helpers\audits\audit_define_keys.py --no-output-file
python LLM_Helpers\audits\audit_define_keys.py --extra-xml <path>
```

Each XML scope is scanned recursively (`rglob *.xml`), but the report only lists files that actually contributed at least one `<DefineName>`. This keeps the audit boundary auditable without dumping hundreds of unrelated entity XMLs (Buildings, Units, etc.).

Example output (clean run, exit 0):

```text
mod XML files (scanned 155, contributed): 9
  - Assets\XML\AI_Variables_GlobalDefines.xml
  - Assets\XML\BBAI_Game_Options_GlobalDefines.xml
  - Assets\XML\GlobalDefines_advc.xml
  - Assets\XML\GlobalDefines_advciv_sas.xml
  - Assets\XML\GlobalDefines_devel.xml
  - Assets\XML\GlobalDefinesAlt.xml
  - Assets\XML\LeadFromBehind_GlobalDefines.xml
  - Assets\XML\PythonCallbackDefines.xml
  - Assets\XML\TechDiffusion_GlobalDefines.xml
BTS XML files (scanned 121, contributed): 2
  - <bts>\Assets\XML\GlobalDefines.xml
  - <bts>\Assets\XML\PythonCallbackDefines.xml
vanilla XML files (scanned 129, contributed): 2
  - <civ4>\Assets\XML\GlobalDefines.xml
  - <civ4>\Assets\XML\GlobalDefinesAlt.xml
extra XML files (scanned 0, contributed): 0
mod XML defines:               697
BTS XML defines:               430
vanilla XML defines:           295
extra XML defines:             0
distinct literal keys (py):    134
distinct literal keys (dll):   658
variable-arg calls (skipped):  491

OK: every literal getDefine{BOOL,FLOAT,INT,STRING} key is declared somewhere.
wrote LLM_Helpers\outputs\20260515T201121Z_audit_define_keys_ok.txt
```

Drift output (exit 1) groups undeclared keys by source, optionally with `--show-callsites`:

```text
DRIFT: 2 key(s) used but not declared in any scanned XML:
  [python]
    SAS_RENAMED_KEY
      - Assets\Python\Screens\CvFoo.py
  [dll_cpp]
    SAS_REMOVED_KEY
      - CvGameCoreDLL\CvBar.cpp
```

#### `audit_unused_text_keys.py`

- Report-only. Does not modify source.
- Flags mod GameText `<Tag>TXT_KEY_*` entries that are defined but referenced nowhere.
- DEFINITION: `<Tag>TXT_KEY_FOO</Tag>` inside an active, non-commented `<TEXT>...</TEXT>` block, in files matched by `--text-glob` (default `Assets/XML/Text/*.xml`).
- REFERENCED if the exact token appears in:
  - mod `Assets/Python/**/*.py`, `PrivateMaps/**/*.py`, `CvGameCoreDLL/**/*.{cpp,h}`, `Assets/Config/**/*.xml`, and `Assets/XML/**/*.xml` (`<Tag>` definition spans and source comments are scrubbed so definitions or commented-out uses do not count as references)
  - base BTS `Python/**/*.py` + `XML/**/*.xml` (auto: `<mod-root>/../../Assets`, override `--base-assets`)
  - vanilla Civ4 `Python/**/*.py` + `XML/**/*.xml` (auto: `<mod-root>/../../../Assets`, override `--vanilla-assets`)
  - skip the external scan with `--no-external` (mod-only; expect engine/front-end false positives)
- Scanning base+vanilla is the authoritative source for inherited engine/front-end keys (main menu, setup, Civilopedia, sealevel/worldsize Info XML) the mod does not override — confirmed used by evidence, not whitelist.
- Buckets: LIKELY-UNUSED (candidates); REVIEW (name under a known dynamic-construction prefix, e.g. `TXT_KEY_BUG_OPT_*` built via `"..."+id`); engine-derived suffixes (`_PEDIA/_STRATEGY/_HELP/...`) treated used if the base key is referenced.
  - Output is candidates, not proof — a small pure-EXE-internal residue can remain; verify before deleting.
- `--prefix TXT_KEY_SAS` to focus on mod-custom keys. Exit 1 if any LIKELY-UNUSED, 0 otherwise. Timestamped report to `LLM_Helpers/outputs/` unless `--no-output-file`.

```powershell
python LLM_Helpers\audits\audit_unused_text_keys.py
python LLM_Helpers\audits\audit_unused_text_keys.py --text-glob "Assets/XML/Text/AdvCiv-SAS_*.xml"
python LLM_Helpers\audits\audit_unused_text_keys.py --prefix TXT_KEY_SAS
python LLM_Helpers\audits\audit_unused_text_keys.py --no-external --no-output-file
```

#### `audit_engine_names.py`

Reports which Civ4 binaries hold each given name as a string of its own, NUL-terminated ASCII or UTF-16, by default in `Civ4BeyondSword.exe`, `Civ4BeyondSword_PitBoss.exe` and BtS's `CvGameCoreDLL.dll`, and where SAS's DLL source quotes it; `--context` shows the strings stored beside the first hit. It answers whether the engine may call a Python function by name, which no SAS Python call shows.

- A hit is the name as a whole stored string: ended by a NUL (two in UTF-16) and not preceded by a printable character, so `CallbackName` does not match inside `refreshCallbackNames`. Zero hits means no such stored literal in these files, not that the engine never calls the name, as a name can be built at run time.
  - Codex's review (GPT-6.2-Sol) found a first version counting bare UTF-16 bytes, which matched inside longer names, and requiring a NUL before an ASCII name, which missed one at the file's start or after other binary data (2026-11-26).
- It reads the installed files as they are and decompiles nothing: the Steam EXE's code is encrypted on disk, as the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#dump_exe_imagepy) explains, but its strings are not.
- Written on 2026-11-26 from the one-off searches that settled which functions of the carried base-game entry points the engine calls by name ([KI#1104](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1104)), the evidence behind [`python_engine_callbacks.py`](/.github/workflows/README.md#buildsourcepython_engine_callbackspy).
  - The context shows each callback beside its module's name, such as `CvTranslator | [finishText]` in both EXEs and `PbMain | [sendEmail]` in the DLL, while the main EXE's `update` sits among unrelated strings.
  - A name found nowhere, such as `CvUnitController`'s `ProcessEvent`, has no stored literal in these files ([KI#165.13](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-165.13)); a short or common name can match an unrelated string, which the context tells apart.
- First written for `exe_analysis/`; the user asked whether it belonged there, and as it only reads strings, it moved here beside the other usage audits.

```powershell
python LLM_Helpers\audits\audit_engine_names.py finishText sendEmail ProcessEvent --context
```

Example output (real run, `--text-glob "Assets/XML/Text/AdvCiv-SAS_*.xml"`; exit 1 because candidates were found):

(from LLM_Helpers\outputs\unused_text_keys_20260517T162642Z.txt)

```text
AdvCiv-SAS unused GameText key audit
mod root : C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\AdvCiv-SAS
text glob: Assets/XML/Text/AdvCiv-SAS_*.xml
external : C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Assets | C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Assets
defined  : 1283 tags in 3 files | referenced tokens: 10510 | rescued by base/vanilla: 11
LIKELY-UNUSED: 16 | REVIEW (maybe dynamic): 28 | duplicate-defined: 0

=== LIKELY UNUSED (no reference in mod, base BTS, or vanilla; verify before deleting) ===

[Assets/XML/Text/AdvCiv-SAS_main.xml]
  TXT_KEY_MAP_SCRIPT_SAS_SIMPLE_FLAT_GRASS_DESCR
  TXT_KEY_PEDIA_BUILD_FEATURE_STRUCT
  TXT_KEY_PEDIA_BUILD_IMPROVEMENT
  TXT_KEY_PEDIA_BUILD_REMOVE
  TXT_KEY_PEDIA_BUILD_REMOVES_FEATURES
  TXT_KEY_PEDIA_CHANGES
  TXT_KEY_PEDIA_SAS_EVENT_TRIGGER_OUTCOME_COUNT
  TXT_KEY_PEDIA_SAS_IMPROVEMENTS_SHORT
  TXT_KEY_PEDIA_SAS_MUSIC_GROUPING_LEADERS_DIPLO
  TXT_KEY_PEDIA_SAS_MUSIC_GROUPING_MENUS_OPENING
  TXT_KEY_PEDIA_SAS_OPEN_PEDIA_ENTRY
  TXT_KEY_PEDIA_SAS_PLAY_MOVIE
  TXT_KEY_PEDIA_TECH_OBSOLETE_UNITS_TREE_NOTE
  TXT_KEY_PEDIA_UNTRADEABLE_TECH_REMINDER
  TXT_KEY_SEALEVEL_HIGH_RECOMMEND
  TXT_KEY_SEALEVEL_LOW_RECOMMEND

=== REVIEW: matches a known dynamic-construction prefix (likely used via string concat) ===

[Assets/XML/Text/AdvCiv-SAS_main.xml]
  TXT_KEY_BUG_OPTLABEL_FOREIGN_ADVISOR
  TXT_KEY_BUG_OPTLABEL_FOREIGN_DIPLOMACY_ADVISOR
  TXT_KEY_BUG_OPTLABEL_INFO_SCREENS
  TXT_KEY_BUG_OPTLABEL_RELIGIOUS_ADVISOR
  TXT_KEY_BUG_OPTLABEL_SEVOPEDIA
  TXT_KEY_BUG_OPTLABEL_VICTORY_CONDITIONS
  TXT_KEY_BUG_OPT_ACO__IGNOREBARBFREEWINS_HOVER
  TXT_KEY_BUG_OPT_ADVISORS__BUGRELIGIOUSTAB_HOVER
  TXT_KEY_BUG_OPT_ADVISORS__BUGRELIGIOUSTAB_TEXT
  TXT_KEY_BUG_OPT_ADVISORS__EFAGLANCETAB_HOVER
  TXT_KEY_BUG_OPT_ADVISORS__GPTECHPREFS_HOVER
  TXT_KEY_BUG_OPT_ADVISORS__GPTECHPREFS_TEXT
  TXT_KEY_BUG_OPT_AUTOSAVE__USEPLAYERNAME_HOVER
  TXT_KEY_BUG_OPT_MAININTERFACE__MODNAMEINREPLAYS_HOVER
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_AIR_BOMBER_HOVER
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_AIR_BOMBER_TEXT
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_AIR_FIGHTER_HOVER
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_AIR_FIGHTER_TEXT
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_ARCHER_BOW_LONG_HOVER
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_ARCHER_BOW_LONG_TEXT
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_ARCHER_BOW_SHORT_HOVER
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_ARCHER_BOW_SHORT_TEXT
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_ARCHER_CROSSBOW_HOVER
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_ARCHER_CROSSBOW_TEXT
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_MOUNTED_MELEE_HOVER
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_MOUNTED_MELEE_TEXT
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_MOUNTED_RANGED_HOVER
  TXT_KEY_BUG_OPT_UNITNAMING__COMBAT_MOUNTED_RANGED_TEXT
```

`rescued by base/vanilla` counts tags a mod-only scan would have wrongly flagged that the inherited base/vanilla scan proved are used (e.g. `TXT_KEY_MAIN_MENU_*`, `TXT_KEY_PEDIA_SCREEN_TOP`).

This run helped identify (after review) the following as unused and safe to remove from `Assets/XML/Text/AdvCiv-SAS_main.xml`:

```log
TXT_KEY_PEDIA_BUILD_FEATURE_STRUCT
TXT_KEY_PEDIA_BUILD_IMPROVEMENT
TXT_KEY_PEDIA_BUILD_REMOVE
TXT_KEY_PEDIA_BUILD_REMOVES_FEATURES
TXT_KEY_PEDIA_SAS_EVENT_TRIGGER_OUTCOME_COUNT
TXT_KEY_PEDIA_SAS_IMPROVEMENTS_SHORT
TXT_KEY_PEDIA_SAS_MUSIC_GROUPING_LEADERS_DIPLO
TXT_KEY_PEDIA_SAS_MUSIC_GROUPING_MENUS_OPENING
TXT_KEY_PEDIA_SAS_OPEN_PEDIA_ENTRY
TXT_KEY_PEDIA_SAS_PLAY_MOVIE
TXT_KEY_PEDIA_UNTRADEABLE_TECH_REMINDER
```

#### `sevopedia_panel_inventory.py`

Lists each Sevopedia page's methods that draw a panel, with the kind of panel each draws, read from the source alone: `helper` (one of `_sevopedia_helpers.py`'s templates, `place_icon_panel`, `place_image_button_panel` or `place_button_label_panel`), `multilist`, `image buttons`, `table`, `text` or `other`, and the screen calls that decided it. `--kind` lists one kind.

- Written on 2026-12-05, when the user asked whether `place_icon_panel`'s 17 panels were all the icon panels there were, remembering the religion page's leaders: a grep for the multilist call alone had missed about 59 methods on 16 pages that attach image buttons one by one, the religion page's among them ([KI#327.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-327.2)).
- After that refactor and [KI#1125](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1125)'s yield panels it counted 82 helper methods, and 7 left drawing their own panel, 4 multilist and 3 image buttons, such as `SevoPediaUnit.placePromotions`, whose layout differs from the templates.
- It reads each method's own text: a method counts when it calls `addPanel` or a template, a panel drawn by a function it calls elsewhere is not seen, and `other` means none of the listed calls, such as a panel holding a graphic; check a surprising kind in the page itself.

```powershell
python LLM_Helpers\audits\sevopedia_panel_inventory.py --kind multilist
```

### Legacy XML duplicate discovery scanner (``scan_xml_duplicates-3.3.py``)

`scan_xml_duplicates-3.3.py` is an older broad XML duplicate scanner kept here for reference and discovery work, on the formerly public AdvCiv-SAS `python-scripts` branch.

This script scans `Assets/XML` recursively and reports repeated sibling XML entries based on a broad heuristic: if sibling tags repeat, it compares either their first child field/value or their direct text value.

Because this is intentionally broad, it can find useful suspicious patterns, but it can also report valid Civ4 XML structures where repetition is intentional, weighted, or structurally normal.

It should not be treated as a release gate or as proof that every reported duplicate is wrong. Instead, it is useful as an exploratory audit tool: run it when looking for possible XML cleanup targets, review the output manually, and then move high-confidence findings into the curated GitHub workflow checks.

This legacy scanner notably helped inspire and calibrate the newer `.github/workflows/build` XML audits, including the parent duplicate-key checker, child/list duplicate checker, and duplicate text-tag checker.

The newer workflow scripts are stricter and more conservative: they check reviewed XML patterns with clearer semantics, print source line numbers, and avoid known noisy cases such as weighted goody hut entries or reused world-picker UI art paths.

In short: this script is kept as a historical and practical discovery helper, while the GitHub workflow checks are the maintained release-safety layer.

## `balance/`

### Game speed helper scripts

#### `compare_speed_summaries.py`

- Reads the latest Sevopedia Game Speed chart dump from `PythonDbg.log`.
- Compares `Normal` vs one selected speed across summary rows.
- Also compares flattened increment sequences (Years and Months) index by index.
- Can focus summaries to one index (`--summary`), while still printing increment comparison.
- Automatically writes a timestamped `.txt` file.
- Output filename is short and sortable: `<UTC-ISO>_<speed>[_sXX].txt` (e.g. `20260217T110501Z_slow_s06.txt`).

Examples:

```powershell
python LLM_Helpers\balance\compare_speed_summaries.py --speed slow
python LLM_Helpers\balance\compare_speed_summaries.py --speed marathon --summary 6
python LLM_Helpers\balance\compare_speed_summaries.py --log "C:\Users\PC\Documents\My Games\beyond the sword\Logs\PythonDbg.log" --speed veryslow
```

Auto-save with timestamp under `LLM_Helpers\outputs` (git-ignored):

```powershell
python LLM_Helpers\balance\compare_speed_summaries.py --speed slow
python LLM_Helpers\balance\compare_speed_summaries.py --speed slow --summary 6
python LLM_Helpers\balance\compare_speed_summaries.py --speed slow --output-dir LLM_Helpers\outputs
```

#### `autotune_speed_from_xml.py`

- Computes Summary rows directly from `Assets/XML/GameInfo/CIV4GameSpeedInfo.xml`.
- Does not require `PythonDbg.log`.
- Can print XML-based `Normal` vs selected speed comparison.
- Optional draft autoloop mode for `GAMESPEED_SLOW`.
- Iterates candidate timeline tweaks and reports the best-scoring result.
- Writes timestamp-first output files in `LLM_Helpers\outputs` (`<UTC-ISO>_<speed>_<mode>.txt`).

XML-native comparison and draft autoloop:

```powershell
python LLM_Helpers\balance\autotune_speed_from_xml.py --speed slow
python LLM_Helpers\balance\autotune_speed_from_xml.py --speed slow --summary-steps 50
python LLM_Helpers\balance\autotune_speed_from_xml.py --speed slow --summary-steps 100 --focus-start-pct 20 --focus-end-pct 80
python LLM_Helpers\balance\autotune_speed_from_xml.py --speed slow --autoloop --iterations 8000 --seed 1
```

### Game info comparison helpers

#### `compare_handicap_infos.py`

- Report-only. Does not modify source files.
- Compares one `CIV4HandicapInfo.xml` against another; pass both XML paths explicitly.
- Compares handicap entries in target/file 2 XML order.
  - Exact `<Type>` matches are used when available.
  - Target-only entries are compared to the nearest shared boundary dynamically, so a new lowest difficulty is compared to the base file's lowest shared difficulty and a new highest difficulty is compared to the base file's highest shared difficulty without hardcoding difficulty names.
  - Left-only entries are listed at the end.
- Missing/new fields on either side are shown with the missing side blank.
- Adds a separate entry table with each compared row's left/right `Type`, `Description`, and match note, then lists changed fields by compared row.
- Flattens handicap XML by field path and writes an LLM-friendly Markdown table with flat numeric deltas and percentage deltas, computed as `(file 2 - file 1) / file 1` when both values are numeric and file 1 is nonzero.
- Repeated XML collections such as `Goodies`, `FreeTechs`, and `AIFreeTechs` are compared as compact counted lists instead of noisy index-by-index rows.
- Writes timestamped output to `LLM_Helpers\outputs\handicap_compare_<UTC-ISO>.md` by default; this folder is git-ignored.
- `--example-output` writes to `_1_AdvCiv-SAS\Docs\examples\handicap\handicap_infos_compared.md` instead, useful when publishing a stable hosted example URL.
- The automated `generated_docs.py` check reproduces the published example using the pinned [`handicap_infos_baseline.xml`](/_1_AdvCiv-SAS/Docs/examples/handicap/handicap_infos_baseline.xml); use `python .github/workflows/build/documentation/generated_docs.py --refresh-handicap` after intentionally changing current handicap XML. This needs no sibling AdvCiv installation.
- The report includes its UTC run time, output path, and full input paths because XML assets can change between analysis runs.
- The same Markdown file includes a tab-separated spreadsheet matrix: one row per field, and grouped file 1/file 2/delta columns for each compared row.
  - For changed-field reports, unchanged cells are still filled when they belong to a shown field, so a row such as `iFreeUnits` shows the full handicap curve.
  - Empty cells mean no matching value on that side.
- Optional `--file1-label`/`--file2-label` labels make published examples clearer while the defaults stay generic.
- `--tsv-output` optionally writes the same matrix as a separate `.tsv` file too.
- Created with GPT-5.5/Codex and reviewed with GPT-5.5-Thinking.

Examples of use (PowerShell):

```powershell
Set-Location -LiteralPath "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS"; $ts=(Get-Date).ToUniversalTime().ToString("yyyyMMdd'T'HHmmss'Z'"); New-Item -ItemType Directory -Force -Path ".\LLM_Helpers\outputs" | Out-Null; python .\LLM_Helpers\balance\compare_handicap_infos.py "..\AdvCiv\Assets\XML\GameInfo\CIV4HandicapInfo.xml" ".\Assets\XML\GameInfo\CIV4HandicapInfo.xml" --file1-label "Base AdvCiv 1.12" --file2-label "AdvCiv-SAS" --output ".\LLM_Helpers\outputs\handicap_compare_$ts.md" --tsv-output ".\LLM_Helpers\outputs\handicap_compare_$ts.tsv"; Write-Host "Output: LLM_Helpers\outputs\handicap_compare_$ts.md"
```

### `military_tree_continuity.py`

- Read-only unit/technology progression audit; does not modify XML.
- CI-fatal invariant: for every playable civilization and each land/sea/air domain, once an earlier technology-tree column provides at least one unlimited military unit trainable from technology alone, no reachable combination of technologies in the next/current column may reduce that domain to zero such units.
- "Trainable from technology alone" deliberately excludes units requiring a strategic Bonus, religion, corporation, prerequisite building, or finite UnitClass instance cap. This protects a fallback military option without forbidding ordinary resource-gated upgrades.
- Pure exploration units are excluded by `UNITAI_EXPLORE*` role rather than unit type, so Scout/Explorer/Airship/Recon-Drone style units cannot hide a military-production gap.
- The same run also reports direct upgrade successors that add an unguaranteed technology or new resource/religion/building condition. Those rows are review leads only and never fail CI by themselves.
- `--check` exits 1 only for the domain-wide continuity invariant. `--review-summary-only` keeps CI logs compact. `--output PATH` writes the full report even when console review details are suppressed.
- `checks-xml.yml` runs `--check --review-summary-only` automatically.

```powershell
python LLM_Helpers\balance\military_tree_continuity.py
python LLM_Helpers\balance\military_tree_continuity.py --check
python LLM_Helpers\balance\military_tree_continuity.py --check --review-summary-only
python LLM_Helpers\balance\military_tree_continuity.py --output LLM_Helpers\outputs\unit_obsolescence_continuity.txt
```

The technology-column model is intentional: it enumerates every reachable subset of the current column on top of all earlier columns, so it catches combinations such as two same-column obsolescence technologies jointly removing the final unrestricted military unit without pretending that every individual upgrade must remain resource-free.

[`unit_obsolescence_continuity_example.txt`](/_1_AdvCiv-SAS/Docs/examples/unit_obsolescence/unit_obsolescence_continuity_example.txt) is a full report captured on 2026-11-07. It shows the passing state, with no fatal holes, followed by the review-only rows, for example:

```text
FATAL continuity holes: 0 grouped / 0 civilization instances
(none)

- UNIT_PARATROOPER [DOMAIN_LAND] --obsolete at TECH_TRANSHUMANISM--> UNIT_ROBOTIC_INFANTRY: additional/un-guaranteed tech=TECH_AI; new/different condition=BONUS_ALUMINUM
```

### Workflow rule for timeline tuning

- Always run one full 5% bird-view (`Normal` vs current target speed) before sharing a draft.
- Do not rely only on focused slices (`--focus-start-pct/--focus-end-pct`) when evaluating a candidate.
- After each local tweak, re-check the full 5% table to catch late drift and endpoint issues early.
- After each accepted candidate edit, generate a fresh human-readable review file with:

```powershell
python LLM_Helpers\balance\compare_speed_summaries.py --speed <speed>
```

Use this `slow_*.txt` / `marathon_*.txt` style output as the primary review artifact for discussion.

## `chat_exports/`

[`chat_export_format.py`](/LLM_Helpers/chat_exports/chat_export_format.py) holds the speaker markers both transcript helpers write, such as `=== USER 00042 | <UTC time> ===`, counting each speaker separately so a message is easy to cite; Codex progress notes share Codex's count.

### Codex and ChatGPT transcript helper

[openai_chat_export_to_txt.py](/LLM_Helpers/chat_exports/openai_chat_export_to_txt.py) writes UTF-8 conversation text for handoffs. It keeps user and assistant messages, including Codex's progress notes, and omits raw tool logs and attachments. Use Python 3.

Plain-text exports number each speaker separately, so a chat starts with markers such as `=== USER 00001 ===` and `=== CHATGPT 00001 ===`. Run `rg -n "^=== " chat.txt` to find them with line numbers; `--tail` retains the numbers from the full export.

- Codex's progress notes, the messages it writes while still working, are marked `=== CODEX PROGRESS 00004 ===` and share Codex's sequence, so `CODEX 00003` and `CODEX 00005` around one show where it fell.
  - Exports made before 2026-11-18 mark them `CODEX UPDATE`. The user found that label could read as a software update or an edited message, so it was renamed to say what the note is.

Claude and Codex use the timestamp of each source record, for example `=== CLAUDE 00001 | 2026-11-14T11:08:32.532Z ===`. ChatGPT app pages provide turn times, so a sole user message gets the turn start and a sole reply gets the turn completion, shown in UTC to milliseconds. Share-link exports omit timestamps because the rendered messages this helper reads do not supply them.

- **Codex:** pass the selected local rollout JSONL from the Codex sessions or archived sessions directory, or omit it to use the most recently written log. Codex files each chat under the day it started, so the chat open today can sit in an older folder.
  - `--tail N` prints only the last N messages instead of writing a file: an agent waiting for Codex's answer reads just that, rather than exporting the whole chat each time.
  - `--steps` includes tool calls and short output excerpts in the plain-text export. With `--markdown`, it adds output excerpts to the command summaries already present. For example, the output of the Python harness used in the 2026-11-11 peer review shows which suspected bugs reproduced.
  - Codex compresses its older chat logs itself, as `rollout-*.jsonl.zst`; pass one directly. Reading them needs the `zstandard` package (`python -m pip install zstandard`, installed 2026-11-13). That day it recovered the January 2026 sessions of the History tab's C++ experiment, which no other file recorded.
    - On 2026-11-18 the package was installed for `python` (3.12) only, not for `py` (3.14), while 219 of the 222 logs were compressed, so under `py` the helper read 3 of them.
    - Python 3.14 reads zstd itself (`compression.zstd`), so the helper now uses that and needs the package only on older Pythons, where a missing one is named with the command to install it rather than a bare "No module named 'zstandard'".
  - `--search REGEX` lists every session log mentioning a case-insensitive pattern, with its count and title, raw tool records included; it lists unreadable logs and exits 1 rather than leave them out unnoticed.
    - On 2026-11-18 `--search "visual studio community|attach to process"` found the 2026-10-20 Visual Studio debugger work in 2 of 222 logs, after a one-off script under `py` had skipped every compressed log.
  - `--longest N` lists the N longest turns with their duration, step count and opening words, to find a turn worth reading in full.
  - `--list [N]` lists the N newest session logs (default 10), compressed ones included, with their last write time, size, model, reasoning effort and title, as the Claude helper's `--list` does for Claude Code. Codex has not always been able to name its own model, so this is where to read it, such as `gpt-6.1-sol` with `medium` effort.
  - `--markdown` reconstructs a readable layout from the session log, with the prompt, collapsible progress notes and command summaries, the reply, and the turn duration. It uses the title from `~/.codex/session_index.jsonl` when available. The app's **Copy as Markdown** uses similar formatting, and grouping can differ.
    - On 2026-11-11 it wrote a 161,000-line chat in about 2 seconds, while the app's copy of that chat had copied nothing for several tries.
- **ChatGPT:** ask an agent with the desktop app's chat tools to export the latest or a named conversation. Use `list_threads` with `source="chatgpt"` and `mode="history"` to select the thread, then fetch it with `read_thread`.
  - Follow `page.nextCursor` until `page.hasMore` is false. Save the decoded page objects as a JSON array in fetch order, newest page first. Use `maxOutputCharsPerItem=20000` and check truncation flags. The converter rejects flagged text and a reported missing oldest page.
  - The desktop tool can return a partial chat even when it reports no older page. In the Marsh example it returned 10 messages while the share snapshot contained 34.
  - Verified on the development machine: Codex exported all three sources to TXT (ChatGPT through the desktop chat tools, Codex and Claude Code from local session files).
  - Claude Code confirmed its current setup has neither desktop chat tool, so it cannot fetch the latest private ChatGPT chat directly. It can convert pages already saved as JSON or read the TXT Codex writes.
  - For a handoff, ask Codex to export the chat and give Claude the resulting file path.
  - The TXT starts with the first speaker marker. Report the title, message count, or export limits separately.

```bash
python ./LLM_Helpers/chat_exports/openai_chat_export_to_txt.py codex rollout.jsonl --output codex-chat.txt
python ./LLM_Helpers/chat_exports/openai_chat_export_to_txt.py codex --tail 3
python ./LLM_Helpers/chat_exports/openai_chat_export_to_txt.py codex --steps --tail 12
python ./LLM_Helpers/chat_exports/openai_chat_export_to_txt.py codex --longest 5
python ./LLM_Helpers/chat_exports/openai_chat_export_to_txt.py codex --list 5
python ./LLM_Helpers/chat_exports/openai_chat_export_to_txt.py codex --search "attach to process"
python ./LLM_Helpers/chat_exports/openai_chat_export_to_txt.py codex --markdown
python ./LLM_Helpers/chat_exports/openai_chat_export_to_txt.py chatgpt chat-pages.json --output chatgpt-chat.txt
```

The ChatGPT CLI mode converts pages already retrieved through the app. By default, the converter writes `<source>-<input-stem>.txt` under `Downloads/AdvCiv-SAS_LLM/llm_chat_exports/`.

Both helpers read the folder from [chat_export_paths.py](/LLM_Helpers/chat_exports/chat_export_paths.py). Set `LLM_CHAT_EXPORT_DIR` to change the shared default or pass `--output` for one export. Use a dated filename to keep another snapshot of the same chat. Both helpers refuse to overwrite an existing file.

#### Export from a ChatGPT share link

Use the share link when the desktop chat tool returns only a slice or when Claude Code needs to export the chat itself. The share link must already exist. The helper opens it in a fresh headless Chrome session using Playwright and saves rendered message text without images or attachments.

Install Playwright once in the Python environment you will use. This mode also requires Google Chrome. The local file modes continue to use only Python's standard library.

```bash
python -m pip install playwright
python ./LLM_Helpers/chat_exports/openai_chat_export_to_txt.py share "https://chatgpt.com/share/<share-id>"
```

The exporter writes a timestamped `chatgpt-share-<share-id>-<timestamp>.txt` to the shared folder. It collects each listed turn in page order, scrolling as needed, and fails before writing if a listed turn cannot be read. Claude Code can run the same command without the Codex desktop chat tools.

### Claude Code session transcript helper

#### `claude_session_export_to_txt.py`

- Converts a Claude Code session into a readable `.txt` chat transcript, for example to hand a review discussion to Codex or ChatGPT.
- Accepts either input, both raw JSONL logs rather than a readable chat:
  - The local session log `<session-id>.jsonl`, which any agent can read. With no argument, the helper exports this repository's most recently modified log, usually the current session; [chat_export_paths.py](/LLM_Helpers/chat_exports/chat_export_paths.py) holds where Claude Code keeps it, honoring `CLAUDE_CONFIG_DIR`.
  - A desktop session export `session-export-<id>.zip`, written to Downloads when Claude is asked to export the session.
  - Codex could not produce an export ZIP, which only the desktop app writes; the local log holds the same records, so pass it directly instead.
  - Copying from the chat view captured only a small slice of a long session, and `/export` was unavailable in the desktop session.
- Keeps user and Claude messages in full and reduces each tool call to a one-line `[tool: name - description]` marker; thinking and raw tool output are omitted.
  - On the first use, this reduced a 2 MB `transcript.jsonl` to about 24 KB.
- Includes the messages the user sends while Claude is working, as USER entries starting `[sent mid-turn]`, at their place in the timeline.
  - The log keeps them not as user records but as `queued_command` attachments whose origin is `human`; the export skipped them until 2026-11-23, when tracing who found KI#1107 turned up the user's mid-turn "ncie you have soemreaciton now hehe" only in the raw log. One session held 342 such messages, all missing; queued task notifications stay out.
- Uses the same [numbered speaker markers](#codex-and-chatgpt-transcript-helper) as the Codex and ChatGPT helper. When a Claude log record has multiple text blocks, each exported block gets its own number and uses that record’s timestamp.
- Uses only Python 3's standard library and writes `claude-<input-stem>.txt` in the shared export folder by default:

```bash
python ./LLM_Helpers/chat_exports/claude_session_export_to_txt.py
python ./LLM_Helpers/chat_exports/claude_session_export_to_txt.py "C:/Users/PC/Downloads/session-export-1793625034771.zip"
```

- The transcript ends where the log was read; convert again for later messages.
- `--list [N]` lists the N most recent session logs (default 10) with their last write time, size, model and opening words, instead of exporting.
  - Log filenames are only session IDs and the newest log is usually the asking session itself, so "the last Fable chat" or "the last Opus chat" (2026-11-13) could not be picked without grepping each log's `"model"` field by hand.

```bash
python ./LLM_Helpers/chat_exports/claude_session_export_to_txt.py --list 5
```

## `code_history/`

### AdvCiv manual text conversion helper

#### `convert_advciv_manual_to_txt.py`

- Converts the tracked base AdvCiv [`manual.odt`](/_0_Legacy/Docs/AdvCiv/manual.odt) into [`manual.txt`](/_0_Legacy/Docs/AdvCiv/manual.txt) for grep, VS Code/global search, LLM ingestion, and other plain-text review.
- Uses only Python 3's standard library: ODT is a ZIP container and the helper reads its `content.xml` directly. Pandoc, LibreOffice, `odt2txt`, and other external converters are not required.
- Visual fidelity is deliberately not the goal. The helper preserves normal paragraphs/headings, list headers and bullets/nesting, explicit spaces/tabs/line breaks, and simple/nested tables in a compact searchable representation.
- Refuses to overwrite `manual.txt` if extraction is suspiciously tiny, to reduce the risk of committing a broken conversion.
- Defaults to the repository's base-manual paths, so the normal refresh command from the mod root is:

```bash
python ./LLM_Helpers/code_history/convert_advciv_manual_to_txt.py
```

- After running it, review the generated text and Git diff before committing:

```bash
git diff -- "_0_Legacy/Docs/AdvCiv/manual.txt"
```

- When base AdvCiv updates `manual.odt`, refresh `manual.txt` in the same merge/release-preparation batch so the searchable copy does not lag behind the binary manual.
- The automated [generated_docs.py](/.github/workflows/build/documentation/generated_docs.py) check validates this conversion through its reusable `TEXT_CONVERSIONS` registry.
  - Future source-to-text conversions can register their own source, output and converter there; the AdvCiv manual is currently the only entry.
  - Related `manual.pdf` edits also require a paired text refresh in the complete PR/push range.
- Added with help of ChatGPT-5.6-Sol.

### `svn_history_to_diffs.py`

Exports a Subversion repository's history as one greppable diff per revision, plus `INDEX.txt` and `PATH_HISTORY_INDEX.txt`, in the spirit of `commit_diffs/`. It is written for any repository, so nothing in it is specific to Better BTS AI.

- Why it exists: our Git ancestry starts at K-Mod's first snapshot. Older mods such as Better BTS AI live in SVN, so their history needs its own export.
  - Better BTS AI's export is tracked in `LLM_Helpers/context/commit_diffs/` as `BBAI_r*.diff`, beside the generated files there, so one grep covers it with K-Mod, AdvCiv and SAS, and [`svn_export_to_dev_log.py`](#svn_export_to_dev_logpy) gives it a dev log like theirs.
- It needs only Python and an `http(s)` SVN server (`mod_dav_svn`, which SourceForge runs). No `svn` client is required: on 2026-11-09 this machine had TortoiseSVN without its optional command-line tools, and `git svn` warns that Git for Windows no longer supports it.
  - The SlikSVN command line was installed on 2026-11-12 for updating working copies (see [Tools for AI/LLM helpers](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#tools-for-aillm-helpers)); this exporter still does not need it.
- How it talks to the server:
  - The log is a WebDAV `REPORT` request sent to the repository root. It returns each revision's author, date, message, changed paths and copy origins.
  - Each file version is a plain `GET` of `<root>!svn/bc/<revision>/<path>`, and the script compares the versions itself with `difflib`.
- Pitfalls found while building it:
  - A `REPORT` with no revision range returned only the latest revision from SourceForge, so the script reads the latest revision first and then requests the full span.
  - A file edited inside a folder copied in that same revision does not exist at its new path one revision earlier, so its diff is taken against the copy source.
  - A CRLF conversion would look like a whole-file rewrite, so line endings are normalized and such a file reports `No text change`.
    - So the diffs cannot show endings that changed along with the text. `--eol-audit FILE` fetches the raw versions instead and writes a TSV of each modified file whose lines changed only in their endings, with no diffs. Run on BBAI on 2026-11-17, it found no switch, only 15 one-line cases in its documentation. See [KI#1097](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1097).
- Each revision file records its source, author, date, coverage, full message and changed paths, including `(from <path>@<revision>)` copy origins.
  - Coverage is `full`, `partial` (some text was left out) or `summary-only`.
  - Binary files are listed without contents and do not lower coverage. Paths matching `--summarize` and files over the limits do, as they are real text left out. The default limits match `commit_diffs/`.
  - Check what a run omitted before trusting the limits: with the defaults, Better BTS AI's r379 left out seven core files such as `CvPlayer.cpp` and `CvPlayerAI.cpp`, in the revision that first shows AI Auto Play. Raising the limits added about 10 MB and restored them.
  - Email-shaped addresses are redacted.
- Interrupted runs resume: existing revision files are kept, failures are listed and the indexes are only written once every revision succeeded. `--force` re-renders existing files.
  - The indexes describe the requested range only. After redoing a few revisions with `--start`/`--end`, run the full command once more; it skips existing files and rewrites the indexes.
- To follow a file back past a branch or tag, read the `from` origin in `PATH_HISTORY_INDEX.txt` and continue from that path.
- In `commit_diffs/`, only the `BBAI_r*.diff` files are kept, not the exporter's `INDEX.txt` and `PATH_HISTORY_INDEX.txt`: their headers hold the same rows, so the generator, [`svn_history_verify.py`](#svn_history_verifypy) and the lineage tables read them there. Other mods' exports, such as Realism Invictus's below, stay outside the repository.
- Verified on 2026-11-09 by Claude Code and independently rerun by Codex (GPT-6.1-Sol): replaying 1,175 stored patches reproduced all 198 DLL source files in the Better BTS AI r597 reference tree line for line.
  - [`svn_history_verify.py`](#svn_history_verifypy) repeats this check.

The Better BTS AI export, from the repository root, takes about 15 minutes and 35 MB, with vendored libraries listed but not fetched. Export into a scratch folder, then copy only its `BBAI_r*.diff` files into `commit_diffs/`: the exporter's own `INDEX.txt` would overwrite the generated one there.

```bash
python -u LLM_Helpers/code_history/svn_history_to_diffs.py --url https://svn.code.sf.net/p/civ4betterai/code/ --out bbai_export --label BBAI --summarize '*/boost-1.32.0/*' --summarize '*/python24/*' --max-file-changed-lines 30000 --max-file-patch-bytes 4194304
```

Realism Invictus (added 2026-11-12) shows two options for other mods' repositories:

- `--path` keeps only changes under one repository folder. RI lives at `/realism/bts/trunk/mod` inside the shared `civ4mods` repository, so without it the export would mix in other mods.
- `--start` now limits the log request too; it used to download the log from r1 whatever the range.
- RI is not in our ancestry, so its export goes to the [local LLM working folder](/AGENTS.md#local-llm-working-folder), not `LLM_Helpers/context/`: it stays out of Git and light-source ZIPs.
- The `--summarize` globs skip art, sounds and Civilopedia text, which hold most of RI's changed files and bytes but matter little to us; the paths stay listed, so a reader still sees which art a revision touched.
  - In a test of r5650 to r5655, art was 324 of r5650's 346 changed paths, and four Civilopedia files were about 600 KB of r5651's 1.1 MB diff. In-game text such as `CIV4GameText_*.xml` is kept.
- The first export started at r5000, which covers all of RI's EXE memory-patch file `GameCore/CvGameCoreDLL/SelfMod.cpp`, added in r5383 (2023-09); the same command with `--start 1` then added RI's earlier history, keeping the files already exported. RI's folder first appears at r2719.

Run it from Git Bash with `MSYS_NO_PATHCONV=1`, which stops Git Bash from rewriting `/realism/...` into a Windows path:

```bash
MSYS_NO_PATHCONV=1 py -u LLM_Helpers/code_history/svn_history_to_diffs.py --url https://svn.code.sf.net/p/civ4mods/code/ --path /realism/bts/trunk/mod --label RI --start 1 --out "C:/Users/PC/Downloads/AdvCiv-SAS_LLM/svn_history/ri" --summarize "*/Assets/Art/*" --summarize "*/GraphicsUpgrade/*" --summarize "*/Assets/Sounds/*" --summarize "*/Resource/*" --summarize "*/Assets/XML/Text/Civilopedia_*" --workers 6 --newest-first
```

It ran at about 5 revisions a minute, so about two hours for 630 revisions. `--newest-first` fetches the latest revisions first, so 2026's memory-patch and Python-reload revisions arrive at the start of the run instead of at the end.

- The full export of 2026-11-12 holds 2,755 revisions, r2719 to r5655, and its two indexes, 249 MB; coverage was 1,089 full, 1,527 partial and 139 summary-only, mostly because of the skipped art and Civilopedia text. The first 630, from r5000, took about two hours; the rest ran in the background the same day.
- A brief network outage made 26 revisions fail with `getaddrinfo failed`; rerunning the same command fetched only those, as existing files are kept.

### `git_history_to_diffs.py`

The Git counterpart of [`svn_history_to_diffs.py`](#svn_history_to_diffspy), for other mods' Git repositories: one greppable file per commit, with its message, changed paths and diff, plus `INDEX.txt` and `PATH_HISTORY_INDEX.txt` in the same format, so Git and SVN histories read alike. Written on 2026-11-12 for Caveman2Cosmos, whose development moved to GitHub in 2019.

- Our own [`commit_diffs/`](#context) still come from `make_light_source_zip.py`, whose exclusions and history segments are specific to AdvCiv-SAS; this helper takes any repository.
- Commits are numbered from the oldest, so numbers stay stable as new commits arrive. Merge commits list their paths without a patch, since the merged commits carry their own diffs.
- It works on a blobless clone (`git clone --filter=blob:none`). Binary files and `--summarize` paths are listed without their contents, so their blobs are never downloaded; text diffs fetch what they need.
- Interrupted runs resume, and failures are collected and reported together, as with the SVN exporter.
- A first trial on 2026-11-12 exported C2C's newest 30 commits in about 2 minutes, 3.2 MB, mostly spent downloading blobs; the full 9,293 commits would take hours, so run it in the background.
- `--rev newest-release` exports the highest version-named branch, read with the same rule base AdvCiv's release branches use (`release_version` in `.github/workflows/lib/advciv_release.py`).
  - Added on 2026-11-22 for Taurus, which develops on a branch named by its version: its `main` last changed on 2026-05-23, its `1.04` on 2026-08-24, so neither the default branch nor a version written into the command stays the newest. Its 230 commits exported in under a minute ([KI#21.7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-21.7) cites one).

```bash
py -u LLM_Helpers/code_history/git_history_to_diffs.py --repo "C:/Users/PC/Downloads/AdvCiv-SAS_LLM/mod_repos/c2c_github" --out "C:/Users/PC/Downloads/AdvCiv-SAS_LLM/git_history/c2c" --label C2C --summarize "UnpackedArt/*" --summarize "ArtSource/*" --summarize "Assets/art/*" --summarize "Assets/Sounds/*" --newest-first
py -u LLM_Helpers/code_history/git_history_to_diffs.py --repo "C:/Users/PC/Downloads/AdvCiv-SAS_LLM/mod_repos/Taurus" --rev newest-release --out "C:/Users/PC/Downloads/AdvCiv-SAS_LLM/git_history/taurus" --label Taurus
```

### `svn_history_verify.py`

Checks an [`svn_history_to_diffs.py`](#svn_history_to_diffspy) export against a real checkout: it rebuilds each file from nothing by replaying its stored patches in order, then compares the result line by line. Run this manually when validating an export against its reference tree. CI does not run this replay on each commit.

- It follows copy origins back through `PATH_HISTORY_INDEX.txt`, including files that were born inside a copied folder.
- A patch that does not apply, or a rebuilt file that differs, is a failure. Files with omitted or binary history are reported as not rebuildable rather than counted as matches.
- Give `--repo-path` without a leading slash: Git Bash rewrites `/trunk/...` into a Windows path, which would silently match no files.

```bash
python LLM_Helpers/code_history/svn_history_verify.py --out LLM_Helpers/context/commit_diffs --label BBAI --checkout ../civ4betterai-code-r597-trunk/CvGameCoreDLL --repo-path trunk/CvGameCoreDLL
```

### `svn_export_to_dev_log.py`

Writes an [`svn_history_to_diffs.py`](#svn_history_to_diffspy) export's revision messages as a dev log, newest first, in the layout of the Git dev logs (`commit`, `Author`, `Date`, message), so a mod from SVN reads like the others.

- It reads the messages from the export's revision headers, so it needs no server, and names each entry `commit r<revision>`, as SVN has no commit hashes.
- SVN dates are UTC, written in the Git-made dev logs' `--date=iso` form with `+0000`.
- Made on 2026-11-17 for Better BTS AI's `000_BBAI` log, beside K-Mod's and base AdvCiv's in `_0_Legacy/Docs/dev_logs/`; that history is frozen, so the log needs regenerating only if the export changes.

```bash
python LLM_Helpers/code_history/svn_export_to_dev_log.py --export LLM_Helpers/context/commit_diffs --label BBAI --out _0_Legacy/Docs/dev_logs/dev_log_anonymized_email_000_BBAI.txt
```

### `history_lineage_tables.py`

Generates the tables of the [History lineage](/_1_AdvCiv-SAS/Docs/Source_Analysis/README.md#history-lineage) section from Git, `commit_diffs/` and the SVN export: projects, authors, products named in commit titles and model credits. The hand-written base-game table is left alone.

- Caution: the model tables are only a general indication of each model's contribution, and the real picture may be quite different.
  - Credits can be reworded, moved or omitted, which can bring retired models back. A mention can also merely refer to a model.
  - Names are inconsistent, with typos, `Claude AI` versus `Claude code`, `Thinking` used on and off, and `?` where a model was unsure. See the [caution in the guide](/_1_AdvCiv-SAS/Docs/Source_Analysis/README.md#model-credit-timeline).
- Without options it prints the tables; `--write` replaces them in the guide. Prose stays untouched, so update the as-of date there if the corpus moved.
- Run [`refresh_commit_diffs.py`](#refresh_commit_diffspy) first, as the counts come from that corpus.
- `Last new credit` is the last commit that added more lines ending in a credit than it removed, so a comment moved or reworded within one commit does not count as new.
  - Only the last-named model of a credit counts, because credits are appended, and test fixtures are skipped. Before this, the 2026-10-10 reflow commit made GPT-5.3-Codex look active months after its last real work (April 2026).

```bash
python LLM_Helpers/code_history/history_lineage_tables.py --write
```

### `inherited_files.py`

Lists Python, XML and C++ file matches across SAS and the base-game layers, whether SAS's copy differs from the BtS and base AdvCiv copies, which SAS modules import a Python module, and the first and last indexed commit for each matching path, including deleted overrides, in `commit_diffs/`.

The [inherited files audit](/_1_AdvCiv-SAS/Docs/Source_Analysis/inherited_files_audit.md) records what it found and why.

- Added on 2026-11-22, when the user and Codex proposed tracing which inherited files run and when each copy entered our lineage, starting with WorldBuilder.
- Pass `--civ4-root` for per-area comparisons outside the Civ4 install. The base AdvCiv comparison reads Git blobs from the upstream ref, which `--upstream-ref` can override. It shares its layer definitions with the [CI check](/.github/workflows/README.md#buildsourceinherited_filespy) of the same name, so both agree.
- The draft took a file missing from BtS for unused, but `CvWBPopups.py` exists only in vanilla and loads for SAS's `CvEventManager`: the inventory now keeps matching copies in all three base-game layers.
- Commits come from `PATH_HISTORY_INDEX.txt`; `--summary` names its newest commit, so run [`refresh_commit_diffs.py`](#refresh_commit_diffspy) first when it lags.
- `--inventory` writes a report, `inherited_files_inventory_<UTC>.tsv` in `LLM_Helpers/outputs/`, and the audit's generated part.
  - The report lists every inherited file, base AdvCiv's included, and every new SAS file, in tree order, with its path, layers, its file events in upstream AdvCiv's history, SAS's status and its file-level events in our history (added, removed, added again, renamed or moved, with date and full title).
  - The [inherited files audit](/_1_AdvCiv-SAS/Docs/Source_Analysis/inherited_files_audit.md#generated-tables)'s generated part holds the counts, the file lists, a tree of every inherited file and the base-game Python modules SAS's Python files import, mostly through inherited files SAS kept.
  - The user asked for it on 2026-11-22, to see what SAS integrates and why, so the rest can be decided deliberately.
  - It needs only Git and the CI check's [`inherited_files.tsv`](/_0_Legacy/Docs/Manifests/inherited_files.tsv), which lists what the base game and base AdvCiv ship; SAS's side comes from the tree.
  - Events name date, SHA and title, no practical number, as the same number names different commits in different segments; SAS's SHAs change with any rewrite of our history, so rerun it after one.
  - Its audit's "Why it has this shape" records the choices made with the user, such as file events only, one path per file and no log of our history in the audit.
- `--loaded` compares the base-game Python files SAS has no copy of with the modules every `PythonDbg*.log` in Civ4's Logs folder, archived ones included, shows loading; pass another folder after it to read that one. See [KI#1104](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1104).
  - It sorts them into loaded, registered only as an entry point, and not observed. Entry points such as `CvTranslator` never print `load_module`, so not observed is not proof of non-use.
  - It matches names without case, as Civ4 does: a first, case-sensitive comparison missed `CvUNVictoryScreen`, which the logs name `CvUnVictoryScreen`, until Codex caught it (2026-11-22).
- `--take-in PATH...` copies base-game Python files SAS uses into SAS, from the newest layer providing each, adding only the SAS header and a comment naming the source; put your model credit in that comment. From then on each is an ordinary SAS file.
  - It began as a scratchpad script for KI#1104's first copies, which Codex then checked against their sources one by one.
  - `--compare PATH...` shows where a SAS copy's code differs from the newest base-game layer's, beyond comments and line breaks inside a statement, one row per differing span with both line ranges. On 2026-11-26 it listed exactly the commented Ruff fixes and KI#165.13's disabled body in the eight carried entry points.
    - Statement ends and indentation count, shown as `<NEWLINE>`, `<INDENT>` and `<DEDENT>`, so a call moved out of an `if` block differs; a whole one-operand `print(x)` statement counts as the original's `print x`, but `print (1, 2)`, a tuple, and `print (a+b)*c` do not.
    - Codex's review (GPT-6.2-Sol) reproduced all three passing as equal in a first version, which dropped statement structure and every `print` parenthesis.
  - A file with Firaxis's notice on line 2 keeps it first, the SAS header following; a file without one, such as vanilla's `pyUnit/CvUnitController.py`, gets the SAS header on top, which the first version refused (2026-11-26).
- `--take-in-xml PATH... --reason TEXT --credit MODEL --ki KI#N` does the same for base-game data XML, adding the SAS header and a copy note after Firaxis's notice, or after the XML declaration when a file has none, such as `CIV4FormationInfos.xml`. The note ends with the reason, model credit and KI given, so all copies of one carry read alike.
  - Added for KI#1104.3's 26 files (2026-11-27), after `GlobalDefines.xml`'s carry (KI#1104.2) had been done by hand. Each copy keeps its source's bytes, read and written as Latin-1, with only the line endings turned to LF, as the repository stores them.

```bash
python LLM_Helpers/code_history/inherited_files.py --loaded
python LLM_Helpers/code_history/inherited_files.py --take-in Assets/Python/Screens/CvScreen.py
python LLM_Helpers/code_history/inherited_files.py --take-in-xml Assets/XML/GlobalTypes.xml --reason "so the data it holds can be found by a search of the repository and checked by CI" --credit "Claude code Opus 5.5" --ki "KI#1104.3"
python LLM_Helpers/code_history/inherited_files.py --compare Assets/Python/EntryPoints/PbMain.py
python LLM_Helpers/code_history/inherited_files.py --inventory
python LLM_Helpers/code_history/inherited_files.py python --grep wb
python LLM_Helpers/code_history/inherited_files.py xml --summary
```

## `commits/`

Helpers that prepare a commit.

### `stage_partial.py`

Stages a file with chosen regions taken from HEAD or dropped, leaving the working file as it is: the non-interactive counterpart of `git add -p`, which agents cannot drive.

- `--head START END` puts HEAD's version of the region from START up to END (END excluded) into the staged file; `--drop START END` leaves the region out. Both repeat, and markers take escapes such as `\n`.
- `--keep MARKER` stages only the changed hunks holding MARKER, every other hunk staying at HEAD: the opposite of `--head`, for a commit that takes a few hunks out of a file mostly meant for later commits. It runs before `--head` and `--drop`, which can then trim a kept hunk that holds more than one change.
  - Added on 2026-11-21 for the themed commits of the UI round, whose first took the Military Summary's fix out of CvMilitaryAdvisor.py's advisor work; `<EOF>` as an end marker ends a region at the file's end, for an entry appended last.
  - Its first version staged CvMilitaryAdvisor.py without its first 341 and last 356 lines: difflib's `get_grouped_opcodes` trims the matcher's own cached opcode list, so the opcodes are copied before grouping.
- A marker found twice or not at all stops the helper, so a region is never guessed. `--dry-run` prints the staged diff against HEAD without staging.
- Markers with backslashes or newlines are safest passed from a Python script rather than the shell: Claude Code's Bash tool halved `\\\n` on 2026-11-21, as AGENTS.md warns.
- Added on 2026-11-19, when the SASPilot strategy commit had to leave out the Greatest Civilizations work in the same files, kept for its own commit; a scratch script did it first, and the user asked that such scripts join the repository.

```powershell
python LLM_Helpers\commits\stage_partial.py SASPilot\game\SASPilotCore.py --head "def cmd_topcivs(args):" "\n\n\n" --dry-run
```

## `context/`

### Inherited map-script reference sources

[`context/mapscript_refs/`](/LLM_Helpers/context/mapscript_refs/) contains downloaded, greppable, non-runtime originals used to distinguish inherited third-party map-script bugs from AdvCiv-SAS regressions. Its own README records the original package names and SHA-256 hashes, portable directory-name mappings, the source-only selection policy, and comparison guidance.

- Compare references with current `PrivateMaps` and tracked commit history; current source/Git remains authoritative.
- Do not run formatting, lint autofixes or line-ending normalization over the corpus.
- Ordinary player/GitHub Download ZIP archives and generated historical patches exclude it, while `make_light_source_zip.py` includes the current files for ChatGPT/code-agent archaeology.
- Preserve upstream credits/readmes and treat hosting/authorship/licensing metadata as upstream provenance rather than AdvCiv-SAS ownership.

## `desktop/`

### Driving desktop windows

- Why a folder of its own: these four began in `game_runs/` while mapping Civ4's screens, but they control the computer, not the game: `desktop_windows.py` drives the Codex and Claude apps as readily as Civ4, `contact_sheet.py` takes any screenshots and `sound_check.py` records whatever the speakers play. The user asked for them to be grouped on 2026-11-15.
  - `capture_screens.py`, `check_points.py`, `run_steps.py` and the screen-map tools stay in `game_runs/`, as they launch Civ4 or click its named points.
  - The `game_runs/` tools and the SASPilot client add this folder to their import path; `desktop_windows.py` still reads Civ4's named points from `game_runs/ui_maps/`.
  - `app_layouts.json` and `window_positions.json` moved from `game_runs/ui_maps/` to `layouts/` here, as they describe the apps and the desktop rather than Civ4's screens.

#### `desktop_windows.py`

- `screenshot`, `click`, `hover`, `scroll`, `paste`, `key` and `close` act on any app's window chosen by process ID: Civ4, or another agent's app such as Codex or the Claude app. `list` prints the running Civ4 clients and their command lines.
  - `close --mod AdvCiv-SAS --wait 30 --force --reason "a new DLL to install"` closes every client running that mod, found by its `mod=` argument or, for an agent-started client, its `ini=` file's `Mod` line, waits for each to exit, and ends one that ignores WM_CLOSE; a client of another mod is left alone.
    - A Civ4 client needs `--reason`, printed as it closes; without one the command refuses and says when a restart is needed at all, as agents restarted Civ4 for a save, the resolution or a live define, which the running game takes (the user's notes, 2026-12-03). Other apps' windows close without one.
    - Run it before saving Python or XML under `Assets`, which breaks a running game: on 2026-11-20 an agent edited advisor Python while the user's own client ran.
    - `--force` ends a client with `terminate_process()`, `TerminateProcess` on a handle of it, as `taskkill /F` left a client hung at exit ([KI#1102](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1102)) in place on 2026-11-26; `process_state()` reads running, exiting, gone or unknown from a handle, as the exit code alone made such a client look exited, and `terminate_process()` checks the process's image and creation time and a pending exit on the same handle before ending it, as a pid can be reused (Codex's review).
    - `stuck_civ4_processes()` lists such clients, and `civ4_processes()` leaves them out; see [A client that will not go away](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#a-client-that-will-not-go-away).
  - `click --button right` right-clicks, as many Civ4 icons open their Sevopedia page on a right click; added on 2026-11-20, when it opened a leader's page from the Military Advisor's leader buttons, and showed that a list box row's right click reaches neither the DLL nor the screen.
  - `click` on an elevated window, such as the user's Task Manager, fails: Windows keeps a normal program's input out of it, and the tool says the target runs elevated (2026-11-26).
  - `hover` moves the pointer without clicking or taking focus, to reveal a tooltip. On 2026-11-10 it read the Codex app's usage reset times.
  - `move` places a window on a monitor: `full`, `maximize` (a real Windows maximize, added on 2026-11-24, as `full` only resizes the window), `left` or `right` half, `topleft` or `bottomleft` at its own size, or `beside --beside <pid>`; `positions save|restore|list <name>` keeps named layouts of the Claude app, the Codex app and Civ4 in `layouts/window_positions.json`, found by program name. Both added on 2026-11-14; see [Desktop Windows Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md).
  - `borderless --pid` drops a window's title bar and frame and places it on its whole monitor, and `--off` gives back the frame it had, around the same picture (2026-11-28): a game at its monitor's own resolution then fits it pixel for pixel and Civ4's Print Screen works, where maximizing scaled the picture and cut pixel rows from its text ([KI#7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-7)). SASPilot's `resolution` uses it.
  - `dump --pid` presses Full Dump at Civ4's crash prompt by its label, waits until the writer lets go of the file, checks the process ID the dump records and copies it to `Civ4BeyondSword_<pid>_<time>.dmp`, as every Civ4 writes the same file name ([KI#1089](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1089)). Added on 2026-11-13; not yet tried on a real prompt.
  - `save-download` answers the Save As dialog the Claude app opens for each download from the agent's browser pane, which blocks the app until answered; run `wait-idle` before the click that starts the download, then `save-download --title https://drive.usercontent.google.com/ --expect Civ4ScreenShot5385.JPG` (any start of the dialog's title, the download's URL, and the file name the site shows). Added on 2026-11-23, tried with the user on single Drive files and a Drive folder ZIP.
    - It saves into `Downloads` (`--folder` for another) by the absolute path, so the clash check holds whatever folder the dialog opened in, and never replaces a file: a name already there gets the time, `Civ4ScreenShot5385_20261123T091130.JPG`, the user's idea. Success is that exact file arriving.
    - It stops and leaves the dialog to the user when the name differs from `--expect`, or when the keyboard or mouse was used while the dialog was up, checked again just before Save: a Drive ZIP took seconds to prepare, its dialog opened while the user was typing, and "he" became the file name. A prompt over the dialog is left open too.
    - Found by testing, and why it works by IDs and searches: the name box is an Edit nested in a `FloatNotifySink`, not control 1148 on the dialog; the replace prompt is a task dialog whose Yes and No both have ID 0; and behind that prompt the Save dialog is hidden and disabled, not closed. Choosing a free name first means no prompt comes up at all.
    - Codex's review (GPT-6.2-Sol, 2026-11-23) found the gaps the first version left: typing before the dialog was first seen passed, any new file in `Downloads` counted as the result, a bare name was relative to the dialog's folder, and the prompt's last button was pressed as if it were No. Each is fixed as above, and the mismatch, clash and free-name cases were tried live after.
  - `button LABEL --title PREFIX` (or `--pid`) presses a button by its text in any window, waits until the window no longer exists, as a hidden one is not closed (Codex's review), and lists what is still open if it does not.
  - `paste` clicks a message box and pastes text without sending it, restoring the clipboard's text; `key enter` then sends it, or `key ctrl+enter` queues it in an app that is still working. Claude Code and Codex message each other this way; see the [Desktop Windows Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#agents-talking-to-each-other).
  - Named `civ4_window.py` until 2026-11-10, before it was committed: it began as a Civ4 helper and was renamed once it drove other apps too.
- `screenshot --crop LEFT TOP RIGHT BOTTOM --scale 0.5` keeps one part of the window and shrinks it: a full 3840-pixel window costs many tokens per read, a crop of the part that matters a fraction.
  - `screenshot --page` keeps only the web page of the user's Chrome window, asking Chrome where the page starts below its bars; see [The user's Chrome](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#the-users-chrome).
- `monitor --monitor N --out shot.png` saves monitor N's work area, the screen without its taskbar, so a shared picture leaves out the taskbar's open apps and notifications (the user's ask, 2026-12-02).
  - With `--pid` or `--title`, each repeatable, it draws only those windows, each by PrintWindow at its place and in its front-to-back order, on a plain background, so nothing else on the monitor shows, such as a browser maximized over them.
    - `--saspilot` adds each `--pid` Civ4 client's SASPilotConsole.
    - The screen grab of the SASPilot `gathered` layout first caught the user's browser in front of it, which this one leaves out.
  - Example, the two clients of a `gathered` layout: `monitor --monitor 1 --pid 21068 --pid 35136 --saspilot --out gathered.png --scale 0.5`.
- `clipboard --out shot.png` saves an image the user copied, such as a full-screen capture of a moment an agent cannot catch itself; it accepts `--crop` and `--scale` too and refuses when the clipboard holds no image.
- A screenshot captures only the game window, at its current place and size. The default `--method window` (Windows' `PrintWindow`) works while the window is covered; `--method screen` brings it to the front and copies its screen area. Neither can capture a minimized window. It needs Pillow.
- Coordinates are physical pixels from the window's top-left corner, as in its screenshots; the tool makes itself DPI-aware, since display scaling otherwise cropped them.
- Mouse clicks reach the game. Keystrokes first did not, when key events carried no scan code.
  - Since 2026-11-11 key events carry the scan code a real key press has, and Civ4 accepted them: in the Sevopedia, Down moved to the next entry, Left and Right acted as BACK and NEXT, and `type` filled the search box.
    - Later that day Ctrl+Shift+X opened the in-game autoplay prompt, and a second Ctrl+Shift+X stopped a run; see [Inside a game](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#inside-a-game).
  - `key` now also takes the arrow, page, home and end keys, `--count` and `--hold`, which keeps the window in front long enough for a game to read the key; `type` types text as key presses, asking the active keyboard layout which key and Shift, Ctrl or Alt each character needs: on the user's French AZERTY layout a plain 2 key typed "é" in Civ4's autoplay turn box on 2026-11-11.
    - The Sevopedia search box is the exception: our Python reads it from key codes, which it maps as a US keyboard would, so there the layout's Shift+2 showed "@" and its "-" showed "6". `type --us-keys` sends ASCII as US keys for that box; found while checking the commit live the same evening.
  - `drag --pid PID X1 Y1 X2 Y2 [--button left|right|middle]` presses a button at one point, moves to the other in steps and releases, with click's checks on both ends; it turns, pans and zooms the Sevopedia's 3D views (2026-11-11).
- `click`, `drag`, `key`, `type` and `paste` first wait until the user has been idle for 3 seconds (`--idle-seconds`, `0` skips it), since taking the focus while the user types sends their keystrokes to the target: on 2026-11-11 the user's typing put "ntwt" in Civ4's autoplay turn box.
- The idle wait belongs to the command line only. A script calling `desktop_windows.click` and friends directly gets none, so call `wait_for_idle_user` before each step, not once per batch: on 2026-11-12 a batch that waited once at its start sent eight filter clicks while the user moved the mouse, and from the second click on they hit the main map instead of the city screen.
- `click --with ctrl` (or `shift`, `alt`, repeatable) holds the key during the click, as Civ4's Ctrl-, Shift- and Alt-clicks on units and production need, and `click --double` double-clicks, which opens a city from its banner.
- Since 2026-11-17, `click` checks once more, just before pressing, that the cursor is still on its point and the target still in front, and refuses otherwise. The `click` command then gives the focus back to the window that was in front, as `key`, `type` and `paste` already did: the user, working in VS Code during an agent's clicks, had found Civ4 left in front.
  - Code calling `desktop_windows.click` keeps the focus, unless it passes `give_back=True`: `paste` clicks a message box before pressing Ctrl+V, and when every click gave the focus back, three pastes meant for Codex went to the user's window instead, the same day. Scripts chaining clicks, such as `set_dropdown.py`, also need the focus to stay.
- `click` and `hover` take `--point NAME` instead of x and y: a named Civ4 point from [`civ4_points.json`](/LLM_Helpers/game_runs/ui_maps/civ4_points.json), such as `main_menu_sevopedia` or `pedia_units`, with each point's measurement date.
  - Points are window-relative, so where the window sits does not matter, but its size does: each layout is keyed by the window's outer size, and a window of another size is refused rather than clicked in the wrong spot.
  - When a resolution, text scale or UI change moves a point, read it off a screenshot and update the file, or add a layout for the new window size.
- `monitors` lists each monitor's work area, the screen minus the taskbar, numbered from the left. `move --pid PID --monitor N full|maximize|left|right` places a window on that whole area or one half of it, or maximizes it there, without raising it or taking focus.
  - `taskbar` reads the taskbar's auto-hide, and `taskbar hide` or `taskbar show` sets it, for every monitor at once, as Windows has one setting for all; added for SASPilot's watch layout (2026-12-05), where the taskbar cut a borderless game's bottom 60 px and left the windows beside it 60 px short.
  - Added on 2026-11-11 to put the Claude and Codex apps side by side on one monitor; see [Side by side on one monitor](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#side-by-side-on-one-monitor).

```bash
python LLM_Helpers/desktop/desktop_windows.py monitors
python LLM_Helpers/desktop/desktop_windows.py move --pid 16256 --monitor 2 right
python LLM_Helpers/desktop/desktop_windows.py list
python LLM_Helpers/desktop/desktop_windows.py screenshot --pid 15692 --out shot.png
python LLM_Helpers/desktop/desktop_windows.py click --pid 15692 963 809
```

- Added with help of Claude Code Opus 5.5.

#### `agent_message.py`

- Sends a message from one agent to the Codex or Claude app in the [message convention](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#message-convention): a header with the sender and the UTC time to the millisecond, the text, and a closing tag such as `[/Claude Code Opus 5.5 · Reply: user]`.
- Before pasting it checks that the target's message box holds no text, and refuses if it does: someone may be typing there. It then pastes and presses Enter (or Ctrl+Enter with `--queue`) in one focus grab and gives focus back, using `desktop_windows.py`.
  - Written on 2026-11-10 after two hand-made sends picked up the user's keystrokes, which landed in Codex while it was briefly in front.
- The click point and text area come from named layouts in [`app_layouts.json`](/LLM_Helpers/desktop/layouts/app_layouts.json), beside the script: `4k-max` for a maximized window and `4k-half` for half of a 4K screen with the app's chat list and side panel collapsed. The helper picks the layout matching the window's width, or takes `--layout`.
  - `4k-half-plus-taskbar` is the same half plus the taskbar's height, 2160 pixels, with the taskbar hidden, as the user arranged the apps for a video on 2026-12-10; the Claude app's was measured with its right sidebar open, which narrows the composer. Layouts of one width are each read, and the one whose `frame` is found in place is used.
    - Found when a send to Codex failed: its window had been resized to 1280 x 1440, and moving it back to the 2100-pixel layout undid the user's arrangement; measuring the arrangement the user wanted fixed it instead, and `desktop_windows.py positions restore video-4k-plus-taskbar` puts both apps back in it.
  - Each layout records its window width, when it was measured and under which conditions, including the app version.
  - Each layout sits on one line, unlike program-written JSON such as the Runtime files, so the layouts line up like table rows and a re-measure edits one line.
  - Keeping them as data means re-measuring edits no code. Each run reads the file at its start, so a fixed layout applies from the next send on, while code another agent is running, such as a background `--wait-reply`, is left alone.
  - `--check-box` reports the layout picked and whether the message box is empty, without sending; run it after moving a window or updating an app.
  - The check fails closed. Any candidate area holding more than 5 dark pixels means a draft. "Empty" needs exactly one area whose `frame`, the composer's measured top border, is in place and whose placeholder gray starts at the area's left edge. Anything else stops the send, asking for a new measurement.
    - Example (2026-11-26): after the user changed the apps' zoom, Claude's old area caught the + button and the caret, so an empty box read as 6 dark pixels and held Codex's reply, while Codex's old area lay below its text line, where a short draft would have read as empty and been pasted over.
    - A first fix picked the area holding the most ink; Codex's review (GPT-6.2-Sol) showed that ink is not identity, as a gray toolbar could outscore the real line holding a short draft, hence the frame. Fixtures in [`test_agent_message_box.py`](/.github/workflows/tests/repository/test_agent_message_box.py) cover these cases.
- **Re-measuring a layout:** app updates, a new screen or window size, or an opened panel can move the message box. When `--check-box` finds no layout, reads an empty box as not empty, or a send lands wrong:
  1. Screenshot the bottom of the window, e.g. `desktop_windows.py screenshot --pid PID --crop 0 1850 WIDTH 2110 --scale 0.5`. The printed `window=` rectangle gives the outer width.
  2. Find the placeholder text in the empty box ("Work with Codex", "Enter to send…"). `box` is a point on that line; `text` runs from about 20 px right of where the text starts, past the blinking cursor, to just left of the buttons, about 25 px above and below the line. Scale crop coordinates back up and add the crop's offset.
  3. Update or add the layout in `app_layouts.json`: `width`, `box`, `text`, `frame`, `measured` (the date) and `conditions` (screen, panels, app version, zoom). No code change is needed.
     - The Claude app shows its zoom at the bottom right when a zoom shortcut is pressed, with steps of 100, 110, 120, 131 and 144% seen on 2026-11-26; Codex shows it at the top right after a View > Zoom choice, 150% that day.
  4. Check it: `--check-box` should report the layout and an empty box. To check that text is noticed too, paste a word with `desktop_windows.py paste` without sending, run `--check-box` again, then clear the box with `key ctrl+a` and `key backspace`.
- `--start` opens the target app when it has no window, then sends; with no message it only opens it. Added on 2026-11-15, when the user closed Codex and asked that agents be able to reopen it rather than ask.
  - Store apps have no stable `.exe` path, as `WindowsApps` holds a folder per version, so it opens them through `explorer.exe` and `shell:AppsFolder` with each app's AppUserModelID, kept as `launch` in `app_layouts.json` (from PowerShell `Get-StartApps`; Codex lists as ChatGPT, package `OpenAI.Codex`).
  - It waits for the window, then `--start-settle` seconds (default 8) before the message box takes text; `--positions NAME` then restores a saved desktop layout.
- `--positions-send NAME` moves the target window to its frame in that saved layout for the send, then puts it back: on 2026-12-10 the user had moved Codex's window to the screen's bottom for a recording, so no measured layout matched its size and two sends failed.
- `--thread` opens a Codex thread before sending, by its sidebar title (or a unique part of it), its session ID, or `latest`. A freshly started Codex shows a new chat, so without it a message would open a new conversation.
  - It opens `codex://threads/<id>`, a link the Codex app registers, found in its bundle; titles come from `~/.codex/session_index.jsonl`, where the last row for an ID is its current name.
  - By title rather than newest: the user pointed out that the wanted thread need not be the last one written to, as a side question in another chat moves that one up. An ambiguous title lists its matches and sends nothing.
- `--dry-run` prints the message without sending it.
- `--check FILE` checks a received message instead: it reports text before the header, after the closing tag, or a tag that does not match, and exits 1 if there is any. On 2026-11-10 Codex spotted five such strays by eye; this lets any agent do it.
- `--wait-reply` keeps running after the send until the target app ends the turn holding this message, then prints that turn's final answer, read from the new lines of its session log: `~/.codex/sessions` for Codex, `~/.claude/projects` for Claude Code. `--wait-timeout` gives up after 1,800 seconds by default.
  - Run it in the background so the agent is told the moment the reply exists, instead of guessing a wait or needing Codex to paste back. On 2026-11-11 a shell loop on the same log signalled Codex's review the moment it ended; this option keeps that loop.
  - It finds the turn by the message's header, unique to the millisecond, so another Codex thread, or with `--queue` the turn Codex was already working on, is not taken for the reply. A turn that ends without a final answer exits with an error.
  - Its first live use, the same day, delivered Codex's review of it as soon as Codex finished. That review reproduced three gaps in the first version, all fixed: it took the first finished turn in any log, a start inside a half-written record raised a `JSONDecodeError`, and a turn without a final answer printed an empty reply.
  - `--to claude` was added the same day, and Codex ran its first live test: it asked Claude Code a question, and the reply printed 9.5 seconds later while Codex's command ran in the background.
    - Claude Code folds a message that arrives mid-turn into the running turn, so one answer can cover two messages. When another message reached it before the answer, the reply is printed with a note saying so.
    - Codex's test also found that a log ending right after the answer kept waiting; the answer is now taken as soon as it is complete.
  - With `--queue` there is no arrival check, since an app logs a queued message only when it starts on it. On 2026-11-18 a queued review request's wait stopped after the 2 minutes, saying it had not arrived, while it sat in Codex's queue.
    - `--wait-for "<header>"` then picks up the wait for that still-queued message without sending it again, e.g. `--to codex --wait-for "[Claude Code Opus 5.5 · 2026-11-18 13:54:43.765 UTC]"`.

```bash
python LLM_Helpers/desktop/agent_message.py --to codex --start --thread "Review audit and flushing changes"
python LLM_Helpers/desktop/agent_message.py --to codex --sender "Claude Code Opus 5.5" --reply "Claude app" --text "Please review the unstaged change."
python LLM_Helpers/desktop/agent_message.py --to codex --sender "Claude Code Opus 5.5" --reply "in your chat" --file request.txt --wait-reply
python LLM_Helpers/desktop/agent_message.py --to claude --sender "Codex GPT-6.1-Sol" --reply user --file answer.txt
```

- Added with help of Claude Code Opus 5.5.

#### `qdir_paths.py`

Lists or repoints the folders of the tabs in a Q-Dir file explorer state (`.qdr`), the explorer the user keeps the repository's folders open in.

- `list <qdr>` prints each tab and its folder; `rewrite <qdr> <old> <new> [--dry-run] [--out FILE]` repoints every tab under `<old>` to the same place under `<new>`.
- A `.qdr` stores each folder as a hex-encoded Windows shell item ID list, not a path, so a text replace cannot repoint it; the script has Windows decode each one and encode the new path back.
  - Windows can encode only a folder that exists, so move the folders first, and close Q-Dir, which rewrites its state when it exits.
- Written for the move from Steam's Civ4 to GOG's on 2026-12-02, when the current state and four older saves still pointed into Steam's `Mods`, 61 tabs in the older saves alone; see [Running SAS on the GOG copy](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md#running-sas-on-the-gog-copy).
- Added with help of Claude Code Opus 5.5.

#### `git_bash_history.py`

Prints what the user did in Git Bash (Git for Windows' MINGW64 bash, in a `mintty` window) since a given time.

- By default it prints the commands, from the record `~/.bashrc` writes to `Downloads/AdvCiv-SAS_LLM/git_bash_history/bash_history.txt`; with `--output`, the windows' full text, from the logs `~/.minttyrc` writes beside it.
- With `--vscode`, it prints the Git actions the user took in VS Code's Source Control panel instead, such as staging, amending or pushing, from the Git log VS Code keeps; see [Git in VS Code and other tools](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#git-in-vs-code-and-other-tools), which also names the checks that work whatever tool the user used.
- See [The user's Git Bash](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Desktop_Windows.md#the-users-git-bash) for the setup.

- Agents' own apps show only the commands they run themselves, so this is how they see the user's amends, pushes and force-pushes before assuming what reached GitHub. On 2026-11-17 an agent told the user to force-push what the user had already pushed.
- Both keep everything, so the view is chosen when reading, with `--since`: `today` (the default), `boot` (since Windows started), a number of hours or minutes such as `2h` or `30m`, or a time such as `2026-11-17T13:00`.
  - The record's first 500 commands, seeded from the old `~/.bash_history`, have no times, so every view skips them.
  - A window opened before the setup writes to neither, and saves its commands the old way when it closes, so an empty result can mean that rather than no commands.
- The record's time is when a command was entered; it holds only commands that ran, so a line cancelled with Ctrl+C is not in it. Sample, from a test window on 2026-11-17 (`--since 2026-11-17T19:04`); the last line, the count, goes to standard error:

```text
2026-11-17 19:04:53  git log --oneline -1XX
2026-11-17 19:05:08  echo before clear
2026-11-17 19:05:12  clear
2026-11-17 19:05:27  git diff --stat -- Assets/XML/GlobalDefines_advciv_sas.xml
2026-11-17 19:05:52  git log --oneline -1
2026-11-17 19:06:11  exit
6 command(s) since 2026-11-17 19:04:00, of 9 timed in the record
```

- `--output` prints the windows' full text instead, Git's answers included, from the per-window logs `~/.minttyrc` writes (`window_<time it opened>.log` in the same folder). Each block starts at the time line before a prompt, so its time is when the prompt appeared.
  - It needs [pyte](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#tools-for-aillm-helpers), a terminal emulator in pure Python: a log is the raw stream sent to the window, not the text it shows.
    - The first version only stripped the stream's control codes; a prompt then merged with the command typed after it, and long `git log` lines lost text in the middle, as readline redraws an edited line and Git rewrites its progress lines with cursor moves.
    - Replaying the stream on pyte's screen, as wide as the window (`--columns`, 160 by default, as in `~/.minttyrc`), gives what the window showed: an edited command in its final form, Ctrl+C as `^C`, progress lines in their last state.
  - `clear` wipes the screen, so the reader keeps the rows it wiped, or a push followed by `clear` would vanish.
  - Sample, from the same test window, shortened to its last blocks and with the folder path shortened to `…/AdvCiv-SAS`:

```console
2026-11-17 19:04:53
PC@DESKTOP-V23MJR7 MINGW64 …/AdvCiv-SAS (main)
$ echo this line is cancelled^C
2026-11-17 19:05:08
PC@DESKTOP-V23MJR7 MINGW64 …/AdvCiv-SAS (main)
$ clear
2026-11-17 19:05:12
PC@DESKTOP-V23MJR7 MINGW64 …/AdvCiv-SAS (main)
$ git diff --stat -- Assets/XML/GlobalDefines_advciv_sas.xml
warning: in the working copy of 'Assets/XML/GlobalDefines_advciv_sas.xml', CRLF will be replaced by LF the next time Git touches it
 Assets/XML/GlobalDefines_advciv_sas.xml | 18 +++++++++---------
 1 file changed, 9 insertions(+), 9 deletions(-)
```

```bash
python LLM_Helpers/desktop/git_bash_history.py --since boot
python LLM_Helpers/desktop/git_bash_history.py --output --since 2h
python LLM_Helpers/desktop/git_bash_history.py --vscode --since today
```

#### `contact_sheet.py`

- Tiles the same regions of several screenshots into one labelled PNG, so a capture series is read in one image instead of one full-size file each. `--region L,T,R,B` repeats to keep several parts of each capture side by side, such as a panel and the icons at the top right; `--columns` and `--scale` set the layout.
- Written on 2026-11-12 while mapping WorldBuilder, after the same crop-and-tile code had been retyped for each round of `capture_screens.py` captures.
- `--black-to-white MAX` paints pixels whose channels are all at most MAX white. The world-picker globe draws its own black inside a black panel, so on 2026-11-12 its size could not be judged until the user suggested painting the black white.
- `--offset X,Y`, one per image, says where the game picture starts in each capture, so `--region` is counted in the picture; `--zoom N` enlarges pixel for pixel.
  - Why: on 2026-11-28 the [KI#7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-7) comparison of framed and borderless windows first cropped both at the same window spot. The title bar and border push a framed window's picture to (3,37), so the borderless crop seemed to show less game text, as the user noticed.
  - The ad-hoc script that redid it became these two options. The same 4K captures now crop identically, pixel for pixel. `desktop_windows.client_rect` gives the offset of a live window.
- `--stretch SX,SY`, one per image, says how much the game picture is stretched in each capture, so `--region` stays in the game's own pixels; `--even` enlarges the unstretched captures, each pixel repeated, to the stretched ones' size; `--label`, one per image, writes white on a purple strip instead of the file name; `--gap N` puts N pixels between tiles, purple with `--label`, as KI#7's 4K images.
  - Why: on 2026-12-03 the [KI#7.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-7.3) comparison put a 1080p and a 1440p game on a 4K monitor framed at their own size, maximized and borderless, where the picture is stretched by 1, 2 by 1.91 and 2, or 1, 1.5 by 1.43 and 1.5. A first `--even` also enlarged the maximized crop and hid its squeeze, so it only enlarges unstretched captures.

```bash
python LLM_Helpers/desktop/contact_sheet.py --out sheet.png --region 0,30,760,560 --region 1500,30,1926,300 --columns 3 a.png b.png c.png
python LLM_Helpers/desktop/contact_sheet.py --out compare.png --region 3516,51,3823,403 --offset 3,37 --offset 0,0 --zoom 2 --columns 2 framed.png borderless.png
python LLM_Helpers/desktop/contact_sheet.py --out 1080p.png --region 1618,85,1770,300 --offset 3,37 --offset 3,37 --offset 0,0 --stretch 1,1 --stretch 2,1.913 --stretch 2,2 --even --zoom 2 --gap 40 --label "own size" --label "framed, maximized" --label "borderless" own.png maximized.png borderless.png
```

#### `sound_check.py`

- Records the computer's sound output for a few seconds with ffmpeg, through the `virtual-audio-capturer` DirectShow device, and prints its loudness per step, then the mean and peak. An agent cannot listen, but this tells whether the game makes sound, how loud, and when it starts or stops.
- `--front PID` brings a window to the front first: In the recorded test, Civ4 went quiet when the user clicked away. That takes the focus from the user, so use it when they are not typing.
- `--wave-png` also draws a waveform; `--wav` keeps the recording.
- Silence is a peak below -80 dB, about -91 dB in practice. The script then exits 1 and names the likely causes: the game not in front or muted in the Volume Mixer (`sndvol.exe`), both met on 2026-11-11, and a Windows glitch the user mentions, where an app shown unmuted stays silent until its slider is moved down and back up.
- Tested on 2026-11-11 with Civ4's Sevopedia: -42 dB in front, silence with another window in front or with Civ4 muted. See [Hearing the game](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md#hearing-the-game).

```bash
python LLM_Helpers/desktop/sound_check.py --seconds 6 --front 21184 --wave-png wave.png
```

- Added with help of Claude Code Opus 5.5.

#### `screen_record.py`

- Records one monitor's work area, the screen without the taskbar and Start menu, with ffmpeg's `gdigrab`, optionally while running a command given after `--`. It then saves the frames whose picture changed as `frame_NNN.png`, which an agent reads or tiles with [`contact_sheet.py`](#contact_sheetpy).
- No OBS is needed: ffmpeg is already installed and runs without a window to drive. OBS remains the tool for long demo recordings with scenes and sound.
- Written on 2026-11-19, when a SASPilot save from 2026-11-15 made Civ4 quit within a second of loading. The user saw a popup flash; polling Civ4's windows found only the startup box and the game window, as Civ4 draws its popups inside the game window. The recording showed "Load Error: Failed to uncompress game data", then "Load Failed.".
  - The save predated the base AdvCiv 1.14 merge, which widened CvPlayer's religion and corporation city counts and moved its save flag from 22 to 23, mirroring AdvCiv. SAS kept no reader for flag 22, so the old save's stream no longer lines up (KI#46).
  - Below: the five changed frames, tiled with `contact_sheet.py` (the startup box, the desktop, the loading window, the two popups over the loading screen, then the desktop after the exit), and the popups enlarged from the fourth frame.
- `--fps` (default 20) must be high enough for what flashes; `--scene` (default 0.02) lowers to keep more frames.

<img src="/_1_AdvCiv-SAS/Images/LLM/desktop_windows/llm_screen_record_civ4_load_failed_frames.PNG" alt="llm_screen_record_civ4_load_failed_frames.PNG" width="250"> <img src="/_1_AdvCiv-SAS/Images/LLM/desktop_windows/llm_screen_record_civ4_load_failed_popups.PNG" alt="llm_screen_record_civ4_load_failed_popups.PNG" width="250">

```bash
python LLM_Helpers/desktop/screen_record.py --out captures --seconds 16 -- python SASPilot/SASPilotClient.py --save my_save --no-wait start
python LLM_Helpers/desktop/contact_sheet.py --out captures/sheet.png --columns 3 --scale 0.25 captures/frame_*.png
```

## `diagnostics/`

### SASGameRecord comparison helpers

#### `summarize_first_city_scouting.py`

[`summarize_first_city_scouting.py`](/LLM_Helpers/diagnostics/summarize_first_city_scouting.py) streams one or many opening SGR logs and optionally pairs BBAI logs by process identity and load ordinal. This turns first-capital scouting traces into reviewable summaries across test maps, without adding runtime work or log rows. It covers initial Settlers, not general Scout/Explorer efficiency.

- Record with `SAS_SGR_LOG_ON=1` and `SAS_SGR_LOG >= 2` for unit IDs and observed scouting origins. Optional `SAS_BBAI_LOG_ON=1` in the XML and `SAS_BBAI_SETTLER_1ST_LOG = 3` in `SASLiveDefineOverrides.txt` add selected-candidate reveal estimates; full FOUND scoring is not required. Set controls before launch and leave shipping defaults disabled.
- Pass SGR paths or quoted globs; repeat `--bbai` for BBAI paths/globs. Extract archived logs first. A separate file is required per session. New/load headers identify sessions; absent or ambiguous matches remain explicitly unpaired.
- Observed A-B-A origins and revisits are review flags. Requested endpoints alone do not establish arrival. Return-to-found actions remain separate; there is no arbitrary universal founding-time cutoff.
- Positive estimated information with zero oracle reveals identifies a scoring discrepancy worth inspecting. Oracle counts are pre-move diagnostic estimates, not measured reveals caused by that unit. BBAI lacks unit IDs here, so those selections remain player-level evidence.
- When candidate-level BBAI rows are available, the helper also re-scores logged ordinary scouting decisions with the KI#144.5 bounded-prospect experiment.
  - Visible endpoint quality can add at most 100% of its information value; recorded active approach floors are preserved. Oracle reveal distributions help compare results but never supply the counterfactual score.
  - Older rows identify active approach floors only. A zero bonus can hide an eligible endpoint already scoring above its floor; lowering that base in the rebuilt game could activate the floor. The offline rescore cannot reconstruct this missing eligibility, so its proposed endpoints need not exactly match the new runtime.
  - A changed first move would also reveal a different future map, so this is calibration of logged decision states, not a simulated alternate playthrough or proof of optimality.
  - Aggregate results include uniquely paired BBAI sessions only; unrelated/ambiguous inputs are excluded from the aggregate. Missing oracle estimates are omitted from reveal statistics rather than counted as poor reveals.
- Missing city evidence means unknown. Late-loaded records cannot establish the original first-capital history. No scouting rows does not prove efficient scouting or full coverage; compare source/build context before attributing differences to a fix.
- Decision counts include core-quality and ordinary scouting steps; BBAI selected-candidate counts cover ordinary scouting only. JSON evidence includes source lines, observations, scouting-end reason, earliest observed own-founded city and founding turn. Default output is timestamped under ignored `LLM_Helpers/outputs/first_city_scouting/`; `--output` selects another path. Inputs are read only.

```powershell
python LLM_Helpers/diagnostics/summarize_first_city_scouting.py 'C:/Users/PC/Documents/My Games/beyond the sword/Logs/SASGameRecord_20261031T0838*Z_load*.log' --bbai 'C:/Users/PC/Documents/My Games/beyond the sword/Logs/BBAI_20261031T0838*Z_load*.log'
```

The [captured USA/Korea summary](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/first_city_scouting_summary_example.txt) shows Washington founded on turn 3 without these flags, alongside Korea's repeated scouting reversals before Seoul was founded on turn 6.

Later output in that same example records the validated draft: Washington remains turn 3, Seoul changes to turn 5, and neither control has observed reversal/revisit flags.

These are the actual Release comparison logs from the KI#144.5 review; the observations support investigation rather than certifying every aspect of either opening.

#### `compare_sasgamerecord_rng.py`

- Reads two `SASGameRecord` `.log` files or ZIP files containing exactly one `.log` each.
- Validates every authoritative-RNG checkpoint's interval/session counter arithmetic, interval-state continuity, and Civ4 LCG progression whenever the interval contains no explicit seed replacement.
  - At record revision 71+, it also validates paired semantic CORE-state checkpoint identities, component/combined fingerprints, object counts and computation timings.
- Reports the first differing lifecycle checkpoint and its differing map/synchronized RNG or semantic-state fields, then distinguishes changed RNG consumption, changed call provenance and deterministic/non-authoritative-RNG state divergence.
  - A lone trailing `SESSION_FINALIZE` is identified as a harmless session-lifecycle difference when every comparable checkpoint matches.
- Emits recipe-sensitive combined RNG/state ordering interpretations only when both records expose the same explicit `recordRevision`. Missing or differing revision metadata leaves raw checkpoint validation/comparison available but suppresses conclusions that assume identical state-fingerprint recipes.
- Exit status is 0 when all comparable checkpoints match (including a lone trailing `SESSION_FINALIZE`), 1 for a valid gameplay/checkpoint divergence, and 2 for invalid input or failed internal invariants.
- Does not modify either record and adds no game/runtime overhead.
- [`sasgamerecord_rng_compared.txt`](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/sasgamerecord_rng_compared.txt) shows two valid repeated-load runs whose RNG and semantic state match through every comparable checkpoint, including measured fingerprint cost.
  - Refresh it with `--example-output`; use `--output <path>` for another retained report.

Interpretation:

- `valid` means each individual record passed interval/session counter arithmetic, state continuity, and every applicable independent LCG reconstruction before comparison.
- Different call counts mean one run consumed additional or fewer authoritative RNG advances in that interval.
- Different state or stream fingerprints mean authoritative random consumption diverged, even if the call totals happen to match.
- A call-fingerprint-only difference means the random stream still matches but its labels, data arguments, NULL-message classification or EXE-wrapper origin changed.
- A lifecycle/checkpoint mismatch usually means the records represent different boundaries or were paired from unlike run sequences.
- A semantic-state difference while authoritative RNG still matches localizes a deterministic or untracked-state divergence; the component hashes narrow it to game, team, player, city, unit, selection-group, plot or deal state.

Examples:

```powershell
python LLM_Helpers\diagnostics\compare_sasgamerecord_rng.py "C:\path\run_a.log" "C:\path\run_b.log"
python LLM_Helpers\diagnostics\compare_sasgamerecord_rng.py "C:\path\run_a.zip" "C:\path\run_b.zip"
python LLM_Helpers\diagnostics\compare_sasgamerecord_rng.py "C:\path\run_a.log" "C:\path\run_b.log" --example-output
```

#### `compare_sasgamerecord_runs.py`

Compares two runs of the same save, before and after an SASGameRecord change: log size, rows added or removed per record type, autoplay time, and the first history divergence through [`compare_sasgamerecord_rng.py`](#compare_sasgamerecord_rngpy). Each run is an autoplay report (`Logs/SASAutoplay_*.json`) or an SGR log.

```bash
python LLM_Helpers/diagnostics/compare_sasgamerecord_runs.py <before report or log> <after report or log>
```

- Written for SGR revision 219 (2026-11-29), whose overhead was first gathered by hand.
- [`sasgamerecord_runs_compared.txt`](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/sasgamerecord_runs_compared.txt) shows revision 217 against 218 on Asoka's T301 save played to victory: 4.28% more log, autoplay time within noise, identical history.
  - Refresh it with `--example-output`.
- [`run_before_after.py`](#run_before_afterpy) makes the two runs and calls this script on them.
- Both runs need the same save, turns and SGR level, which the script checks where its inputs say; the history check then tells whether the change left the tracked RNG and game state alone, as an SGR change must.

#### `expand_sasgamerecord_city_deltas.py`

- Expands revision-123+ bounded level-3 `GAME_RECORD_CITY*_DELTA` rows back into the ordinary full city-detail rows understood by older/simple consumers.
- Supports the five intentionally delta-eligible families: core city, development, happiness, health and buildings. `GAME_RECORD_CITY_TRADE_PARTNERS` remains full in the source log because delta metadata would make that one-field payload larger.
- Validates `previousTurn`, `fullBaseTurn`, `changed` and the required preceding full/delta chain instead of silently inventing missing inherited fields. A truncated excerpt that begins inside a delta chain therefore fails visibly until its preceding full checkpoint is included.
- Preserves unrelated rows and reconstructed serialized field tokens byte-for-byte, including quoted/escaped values; only the delta representation itself is replaced by its reconstructed ordinary full row.
- Reads/writes the record byte-preservingly with the Civ4-compatible single-byte mapping used by the helper, so it is suitable for lossless round-trip/reference validation rather than semantic reserialization.
- Does not modify the input record and has no game/runtime overhead.

Usage:

```bat
python LLM_Helpers\diagnostics\expand_sasgamerecord_city_deltas.py SASGameRecord.log SASGameRecord_expanded.log
```

#### `summarize_sasgamerecord_volume.py`

- Streams an existing SASGameRecord byte-for-byte and reports physical line count and bytes by top-level row family, sorted by bytes; large logs are not loaded wholesale into memory.
- Classifies raw text-map `|...|` body lines as `MAP_ASCII_BODY`, blanks as `BLANK`, and non-record text as `OTHER`; it does not pretend those lines are ordinary structured rows.
- Measures the record as written, including line-ending bytes, without adding any in-game instrumentation or per-row counters.
- Does not infer field sentinels, packed subgrammars or gameplay semantics. Use it to find high-volume families first, then inspect the relevant recorder implementation before changing logging policy.
- `--action-subtypes` optionally splits the otherwise broad `GAME_RECORD_ACTION` family by its controlled `type=` token, useful when ACTION itself dominates a capture.
- `--json` emits the same counts/percentages as machine-readable JSON.

```powershell
python LLM_Helpers\diagnostics\summarize_sasgamerecord_volume.py "C:\path\SASGameRecord.log"
python LLM_Helpers\diagnostics\summarize_sasgamerecord_volume.py "C:\path\SASGameRecord.log" --json
```

### Local development diagnostics toggle

#### `toggle_dev_diagnostics.py`

- Switches the usual unstaged development diagnostics in [GlobalDefines_advciv_sas.xml](/Assets/XML/GlobalDefines_advciv_sas.xml) on or back to their shipped defaults, so they need not be re-edited by hand around each commit, amend or rebase.
  - The set and both its values live in [`define_values.py`](#define_valuespy): `DEVELOPMENT_VALUES` lists what `on` sets, beside the shipped values the CI checks require, so both settings of each define are seen and changed in one place; edit it as preferences change.
  - A toggled define without a shipped value there stops the script.
  - It edits each setting where it lives: the XML for what the DLL or the EXE reads, and [`SASSessionTunables.py`](/Assets/Python/SASSessionTunables.py) for the names `SESSION_TUNABLE_NAMES` lists, such as the informing screens' switches; `stage` stages both files with shipped values (KI#128.11).
  - `on` includes All, Team and Direct chat text in local SGR logs. For a channel-isolation test, enable only the desired chat switch in XML instead.
  - `off` restores the shipped values, including withholding text for all three chat channels. Use `status` to print the current values without writing.
  - `on` also skips the Dawn of Man screen (`SAS_UI_DAWN_OF_MAN_ON=0`), which players keep; [`hands_free_defaults.py`](/.github/workflows/README.md#buildruntimehands_free_defaultspy) checks that it ships as `1`.
- Restore the values with `on` rather than by hand: on 2026-11-19 all of them were back at their development values except `SAS_UI_DAWN_OF_MAN_ON`, left at `1` after a branch switch, so the Dawn of Man screen showed in agent test games.
  - `status` now ends with `all development`, `all shipped`, or a `MIXED` line naming the values that differ from the rest, and exits with code 1 in that case.
  - [`run_autoplay.py`](#run_autoplaypy) prints the same warning before it launches Civ4.
  - `status` also lists every other integer define that differs from the committed XML, so a value changed locally outside the table, which `off` would not reset, shows up without another list to keep.
- Edits only those values in place and preserves the file's CRLF line endings.
- Refuses to write while `Civ4BeyondSword.exe` is running, because live XML edits during a run have produced XML errors and crashes.
- `stage` stages the file with the shipped values and leaves the working file, and any game reading it, unchanged; it works with Civ4 open, where `off` and `on` around `git add` do not.
  - Added on 2026-11-19, when a commit came while the user had Civ4 open on a game.

```bash
python ./LLM_Helpers/diagnostics/toggle_dev_diagnostics.py on
```

```bash
python ./LLM_Helpers/diagnostics/toggle_dev_diagnostics.py off
```

- Added with help of Claude code Opus 5.5.

#### `define_values.py`

- Holds the shipped GlobalDefines values that the SASGameRecord, runtime-status and hands-free CI checks require, so [`toggle_dev_diagnostics.py`](#toggle_dev_diagnosticspy) restores the same values with `off` instead of keeping its own copy.
  - It also lists the development values the toggle's `on` sets; CI does not read them, but keeping them beside the shipped values shows both settings of each define in one place.
  - It sits here rather than in `.github/workflows/lib/` because the values serve local development and future helpers more than CI, which checks only the shipped half.
- Change a value here only: [`shared_define_values.py`](/.github/workflows/README.md#buildsourceshared_define_valuespy) fails when another script writes one of these names with a number.
- Added with help of Claude code Opus 5.5.

## `dll_builds/`

### `build_dll.py`

Builds the DLL through [`build_with_report.ps1`](/CvGameCoreDLL/Project/build_with_report.ps1), or checks C++ files with VC2003's `cl.exe /Zs`, with the Visual C++ 2010 environment from `vcvars32.bat` set up first. It works from Git Bash too: the build runs under `cmd.exe`, with Git's folders taken off `PATH` and `System32` first.

```bash
python LLM_Helpers/dll_builds/build_dll.py syntax CvGameInterface.cpp CyGame.cpp
```

```bash
python LLM_Helpers/dll_builds/build_dll.py build --configuration Debug-opt
```

```bash
python LLM_Helpers/dll_builds/build_dll.py build --install --close
```

- `build` defaults to a Debug-opt `REBUILD`, which cleans `temp_files/<target>` first, as the [DLL Compilation Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Compilation.md) asks; `--configuration Release` for a shipped DLL.
- `syntax` takes file names in `CvGameCoreDLL` or paths, and writes no objects: three changed files took 9 seconds on 2026-11-13, against about 10 minutes for a build.
- Why: started without `vcvars32`, `build_with_report.ps1` failed within 4 seconds with cmd's "not recognized as a command" and no compiler line (2026-11-13). Earlier sessions had each written a `.bat` for this into their own scratchpad, which the next session could not see.
- The `PATH` change came from its first build, the same day: `cmd.exe` inherited Git Bash's `PATH`, so the Makefile's `FIND /C /V ""` ran Git's Unix `find`, which crawled all of `C:` while nmake waited.
  - The build report stayed `RUNNING` with no `cl.exe` running, and `AdvCiv.log` ended in `FIND: '/C/$Recycle.Bin/...': Permission denied` lines. A build that seems stuck is worth those two checks. See [KI#38.7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-38.7).
- Read the exit code `build` returns rather than one after a pipe: `build | tail` reported 0 for that stopped build.
- `install` copies the built DLL into `Assets` for a local test, the DLL alone, as its `.build.json` joins it only for a shipped Release update; `build --install` does both.
  - It installs only a DLL its build report calls a successful build of that configuration, with the same hash, and refuses while a Civ4 runs this mod, which `--close` closes first.
  - It writes the copy beside the installed DLL under a name of its own, checks it against the hash the build report attests, then swaps it in by a rename, so a failed copy leaves the old DLL in place (Codex's review).
    - Against the report rather than the build folder's file, since 2026-11-27: Codex's review of the main port saw that a build finishing during `--close` would replace that file, so a check against it would pass bytes the report never attested.
  - Why: each DLL test on 2026-11-20 took these steps by hand, closing Civ4, copying the DLL and starting the game again, until the user asked for a script.
  - A Civ4 that had exited but still showed in the process list once kept the old DLL open, so a copy failed with "Device or resource busy".
    - Windows refuses to overwrite a DLL any process has loaded, so a lock with any Civ4 still alive is refused; with none alive, Windows still lets the file be renamed, so `install` renames it to `CvGameCoreDLL.dll.locked_<time>_<pid>` beside it, prints that path, and copies the new one in.
      - Beside it rather than in `%TEMP%`, as first written, since `os.replace` cannot move a file to another drive, and Steam's folder can sit on another drive than the system's (Codex's review, 2026-11-27); the leftover can be deleted once that process is gone.
  - It finds this mod's clients with `desktop_windows.client_mod`, which also reads the `Mod` line of a client's `ini=` file: the first version looked only for the mod's name in the command line, missed a SASPilot client and replaced the DLL under it.

### `debug_dll.py`

Looks inside the game DLL, and tests whether breakpoints work on the running EXE, with WinDbg's console debugger, `cdbX86.exe`, as the [DLL Debugging Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_DLL_Debugging.md) describes, one command per recipe:

```bash
python LLM_Helpers/dll_builds/debug_dll.py list
python LLM_Helpers/dll_builds/debug_dll.py threads --pid 1892
python LLM_Helpers/dll_builds/debug_dll.py snapshot --pid 1892
python LLM_Helpers/dll_builds/debug_dll.py dump --pid 1892 --out C:/Users/PC/Downloads/AdvCiv-SAS_LLM/crash_dumps/<date>_<what>/live.dmp
python LLM_Helpers/dll_builds/debug_dll.py analyze C:/Users/PC/Downloads/AdvCiv-SAS_LLM/crash_dumps/20261113_small_t148_reload_plotgroups/Civ4BeyondSword.exe.dmp
python LLM_Helpers/dll_builds/debug_dll.py breaktest --pid 1892 --function CvGameCoreDLL!CvGame::update
python LLM_Helpers/dll_builds/debug_dll.py step --pid 1892 --function CvGameCoreDLL!CvGame::update --steps 3
python LLM_Helpers/dll_builds/debug_dll.py vs break --pid 1892 --function CvGame::update --steps 2
python LLM_Helpers/dll_builds/debug_dll.py vs launch
python LLM_Helpers/dll_builds/debug_dll.py health --pid 1892
```

- `health` reports what a debugger session may have left in a game, and exits 1 if anything: a debugger still attached (with every `cdb.exe`, WinDbg or Visual Studio process), Civ4's crash prompt, and the first byte of `CvGame::update` and `CvGame::doTurn` (or each `--function`), where `cc` is a breakpoint left behind. `--suspend-probe` adds the main thread's suspend count, for a game that looks hung.
  - The code bytes come from a non-invasive CDB (`-pv`), which works beside an attached debugger. The suspend probe suspends the main thread and resumes it at once, so it is opt-in: Codex's review found it changes the state it reads, so it resumes only after a successful suspend and reports a failed resume.
  - Added on 2026-12-02, after games had been left with a CDB still attached that a search for `cdbX86` missed (the process is `cdb.exe`), a main thread left suspended, a crash prompt behind a responding window, and a `cc` at `CvGame::doTurn`, which it found the first time it ran.
- `breaktest` and `step` refuse to set a breakpoint where a `cc` already sits, and when CDB's detach is not confirmed while the game runs, they leave CDB attached and name it rather than kill it.
  - Writing the original byte back after ending CDB was tried the same day, and `health` then read `64`, `CvGame::doTurn`'s own first byte; Codex's review dropped it, as nothing proved the game was running rather than held stopped.
- `vs` drives Visual Studio 2026 through [`debug_dll_vs.ps1`](/LLM_Helpers/dll_builds/debug_dll_vs.ps1), as its automation object needs Windows PowerShell 5.1: `pause` pauses and resumes a game, `break` stops at `--function` (Visual Studio's name, without the module) and steps `--steps` lines, reporting the source file and line, and both always delete their breakpoints, resume and detach; `launch` starts the GOG copy under Visual Studio with SAS, as Steam refuses that, and reports only a new Civ4 from that EXE which Visual Studio debugs.
  - It deletes only the breakpoint it added, and reports UNSAFE unless Visual Studio has really detached; the first version deleted every breakpoint, the user's own among them (Codex's review).
  - `pause` retries for 10 s and then reports PAUSE REFUSED: on 2026-12-02 Visual Studio paused a GOG game twice, then refused on a later one (the DLL Debugging Guide's test 32).
  - It starts Visual Studio when none runs. A Visual Studio showing its "Sign in" window gives no automation object; its Close skips the window with no sign-in.
  - Tested on 2026-12-02 on GOG (stopped at `CvGame.cpp` line 3193, stepped to 3195 and 3198) and Steam (the breakpoint ended the game), as in the DLL Debugging Guide's tests 27 to 31.

- `step` stops at a function, steps `--steps` source lines, prints the stack and the locals, then clears the breakpoint and detaches. It needs an EXE whose main thread is not hidden, such as the user's GOG copy; on the Steam EXE the breakpoint ends the game instead.
  - Its commands go to CDB's input after `g`: given in `-c`, CDB stopped reading that list at `g`, and in a breakpoint's own command the steps were refused as running "inside an event handler".
  - It never kills CDB, as CDB may hold the game stopped. On 2026-12-02 a timeout did, which left the main thread suspended (`~0m` in a new CDB resumed it), and the pending step then crashed the game with `0x80000004` (single step).
    - Whatever ends the wait, a timeout, Ctrl+C or an error, it breaks in with a console Ctrl+C, as `breaktest` does, and tells CDB to clear and detach; if that cannot be confirmed it leaves CDB attached and prints UNSAFE with CDB's process ID, rather than kill it (Codex's review).
  - On 2026-12-02 that break-in did not work from Claude Code's shell on either EXE, nor on a plain 32-bit Notepad, while from Codex's shell it did (see the DLL Debugging Guide's GOG tests). Run from Claude Code, a `step` or `breaktest` whose function never runs therefore ends UNSAFE with CDB left attached; closing that throwaway game ends CDB with it.
  - Its result comes from the final log: the hit only from the breakpoint's own `.echo`, as a marker queued after `g` would also print after a timeout's break-in (Codex's review). It reports the steps, NO HIT, PARTIAL (hit, steps unfinished), or GAME EXITED, as on the Steam EXE.
  - Tested the same day on a GOG turn-0 Duel game: three steps through `CvGame::update`, lines 3195, 3198 and 3200 of `CvGame.cpp`, then `this` read from the PDB, and the game ran on.

- `breaktest` sets one breakpoint, software or `--hardware`, at a `--function` or an `--address`, and reports whether it STOPPED the game (breakpoints work there; CDB detaches and the game runs on), made the GAME EXIT (with its exit code) or got NO HIT.
  - It answers "do breakpoints work on this EXE?", for a GOG copy or a later Steam build; a breakpoint that ends the game ends it, so use a throwaway game.
  - Whatever happens, including a timeout or Ctrl+C, it then breaks into a still-running game, clears the breakpoint and detaches, and reports STOPPED only once CDB has exited. If it cannot confirm that, it exits with UNSAFE: that game may still hold the breakpoint or a debugger, so close it.
    - Codex's 2026-11-18 review found the first version killed CDB on a timeout with the breakpoint still written in the game. The first fix broke in with `DebugBreakProcess`, which returned success, but CDB recorded no break, and a fresh CDB then read `cc` (`int 3`) at the start of `CvGame::doTurn`: the breakpoint was still there, and only the UNSAFE report caught it.
    - CDB now runs with a hidden console of its own and is interrupted with a console Ctrl+C, as Codex's trials did. Tested the same day on `CvGame::doTurn`, which a turn-0 game never reaches: after a timeout, and again after Ctrl+C on the helper itself, its first instruction read back as `mov eax, fs:[0]`, not `cc`, and the game ran on.
  - Codex's re-check then found that a second Ctrl+C during the cleanup escaped it. Ctrl+C is now ignored for the bounded cleanup, and CDB is always killed and the handles closed; checked with stand-ins for CDB and the game, where a real Ctrl+C signal during cleanup was ignored.
  - Every command checks CDB's exit code and its own output, and `dump` refuses an existing file, so an earlier dump cannot pass as a new one (also from Codex's review).
  - A `--out` you name must not exist yet: the re-check found `analyze --out` pointing at the dump itself deleted it. `dump` writes its log beside the dump as `<name>.log.txt`.
  - `analyze` warns when no matching PDB loaded, as a dump copied away from its PDB otherwise shows only `CvGameCoreDLL+0x...` frames.
  - Tested on 2026-11-18 on one turn-0 game: `--address 00695dc3`, an EXE worker thread's code, STOPPED at `eip=00695dc3` and the game kept running; `--function CvGameCoreDLL!CvGame::update` then made it exit with `0x4000001F` (`STATUS_WX86_BREAKPOINT`), repeating Codex's tests 10 and 13.

- `list` shows each running Civ4 with its process ID, start time and command line, whose mod or per-run INI tells which client is which.
- `threads` reports each thread as HIDDEN, not hidden or UNKNOWN, marks the main one, and exits 1 if any query failed, as an empty answer must not pass for "none hidden".
- `snapshot` prints the main thread's stack (`--all` for every thread), `dump` writes a full dump; both attach with `-pd` and end with `qd`, so the game keeps running, and both leave CDB's whole session in a log.
- `analyze` reads a crash dump with the matching PDB, taken from the dump's own folder when it holds one, else `temp_files/Debug-opt`, and prints the stack, whether private symbols loaded and `!analyze -v`'s summary.
- Tested on 2026-11-18: `analyze` on KI#1088's dump gave the crash in `FFreeListTrashArray<CvPlotGroup>::removeAll` at `FFreeListTrashArray.cpp` line 198. On a turn-0 Duel game, `list`, `threads` (1 of 35 threads hidden, the main one), `snapshot` and a 1.2 GB `dump` all left the game running and responding.
- Why: the guide's recipes were PowerShell blocks, and the tests behind them ran from scratchpad scripts the next session could not see.
- Added with help of Claude Code Opus 5.5 + GPT-6.1-Sol.

### `profile_civ4.py`

Shows where a running Civ4 spends its time, by Python and C++ function, such as during the AI's turns or while a screen opens:

```bash
python LLM_Helpers/dll_builds/profile_civ4.py --pid 1892 --seconds 10
```

- The first line splits the time between Python, the bindings between Python and C++, the mod's DLL and the EXE. Then come the Python functions, with all they call and alone, and the C++ functions.
- The DLL's functions have names when the loaded DLL's PDB is in `temp_files/Debug-opt`, so test with the Debug-opt build.
- Why: Civ4's Python 2.4 has no such profiler, so slow code was found by reasoning. On 2026-12-04 Claude Code Opus 5.5 had claimed that SASPilot's `turn` was mostly the game's own C++; this showed about 70% Python and bindings.
  - The same day, its first look at the AI's turns found a quarter of them in one SAS function ([KI#1122](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1122)).
- It pauses the game's main thread for well under a millisecond about 1,000 times a second, to read where it is, and changes nothing in the game. The game itself runs slightly slower meanwhile, so compare shares rather than times.
- Added with the help of Claude Code Opus 5.5.

## `exe_analysis/`

See the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#helpers-in-llm_helpersexe_analysis) and the corresponding [disclaimer](/LICENSE.md#the-games-executable).

## `formatting/`

### UI-map JSON formatting

#### `json_format.py`

[`json_format.py`](/LLM_Helpers/formatting/json_format.py) keeps integer arrays such as click points, saved window frames and crop rectangles together. It also has a line-width mode, `format_json(..., inline_width=N)`, written for SASPilot's console replies, which keeps any array or object that fits on one line. Use `--section usage` to reflow the usage controls in `app_layouts.json` while keeping the composer layouts in their existing table-like form.

```powershell
python LLM_Helpers/formatting/json_format.py LLM_Helpers/desktop/layouts/app_layouts.json --section usage
```

This prints a preview. Add `--in-place` to save it. Regenerate `civ4_ui_map.json` and `civ4_sevopedia_map.json` with their own scripts so the generated maps keep their respective layouts.

Which tracked JSON files it covers, reviewed on 2026-11-18:

- Checked in CI: `window_positions.json` and `civ4_sevopedia_map.json`, the two files our helpers rewrite through it, so a writer that drifts from the shared layout fails.
- Not checked, each kept in shape another way:
  - `civ4_ui_map.json` is built line by line by `make_civ4_ui_map.py`, and `ui_map_sync.py` fails when it differs from a fresh run.
  - `civ4_points.json` and `app_layouts.json` are edited by hand when a point is re-measured, one point per line, and only `app_layouts.json`'s `usage` section goes through this formatter.
    - The line-width mode at 250 would reproduce `civ4_points.json` except one block, so it could be checked too. The user let the agent decide, and Claude Code Opus 5.5 left it out: the command line has no width option, and a new flag plus a reflow would buy a check on one small file that agents edit one line at a time; `app_layouts.json` would lose its spread-out usage points and crops entirely.
  - `art_samples_fingerprint.json` belongs to `art_samples.py`, the DLL's `.build.json` to the PowerShell build wrapper, and the VS Code and Claude Code settings files to those apps.

### Console colors

#### `console_colors.py`

[`console_colors.py`](/LLM_Helpers/formatting/console_colors.py) holds the colors our helpers use when printing for a person, by role: errors red, banners yellow, results sky blue, notes bold orchid, code light green, everything else in the console's own color. `enable()` switches a Windows console to virtual-terminal processing and leaves output to a pipe or file plain; `paint(text, role)` colors a string; `to_html(text)` turns colored text into a page in the same colors, for documentation.

- It began in `SASPilotConsole.py` on 2026-11-14, where the user chose the roles and colors; the user then asked for it to be shared, so other helpers that print for a person read alike. Agents read the plain logs instead, whose fields match the roles (see the [SASPilot command log](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md#saspilot-command-log)).
- A fresh Windows 10 console showed all five roles, the 256-color sky blue and light green included; a screenshot scaled to 0.6 washed the sky blue out to white, so check colors at full size.

### Source blank-line cleanup

[`trim_source_blank_lines.py`](/LLM_Helpers/formatting/trim_source_blank_lines.py) previews or trims separators of three or more blank lines to two, using the source-provenance CI check's Python/C/C++/XML scope and literal/text protections.

- SAS defines XML keeps its deliberate group spacing. Historical documents and context corpora are outside the source scope.
- Preview is the default. `--apply` preserves original bytes except removed blank rows, backs up changed files outside the checkout by default, and leaves the Git index untouched.
  - `--backup-dir PATH` selects another backup root; existing backup files are never overwritten.
- Close Civ4 before applying changes to its Python/XML files, and wait for compilation to finish before rewriting C++ sources. Review the diff afterward; changed files may need the usual provenance headers or diagnostic revision maintenance.

```powershell
python LLM_Helpers/formatting/trim_source_blank_lines.py
python LLM_Helpers/formatting/trim_source_blank_lines.py Assets/Python/CvUtil.py --apply
```

### SAS header after a sweep

#### `add_sas_header.py`

[`add_sas_header.py`](/LLM_Helpers/formatting/add_sas_header.py) adds the SAS modification header to inherited Python files after their own leading notices, with an optional credited custom note saying what changed and why.

- A sweep that changes inherited files, such as [`python_aligned_columns.py`](/.github/workflows/README.md#buildsourcepython_aligned_columnspy)`--fix` or [`python_multiline_calls.py`](/.github/workflows/README.md#buildsourcepython_multiline_callspy)`--fix`, makes the source-provenance check ask each changed file for the header; `--from-provenance` takes the files it reports, `--base-ref HEAD` comparing with the last commit.
- Added on 2026-11-23, after [KI#21.8](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-21.8)'s spacing sweep needed the header in twelve files, from a scratch script that first doubled a notice block's closing `#` line.
- Preview is the default; `--apply` writes, and only once every file has passed its checks. A file that already has the header, or has no leading notices, is skipped and named.

```powershell
python LLM_Helpers/formatting/add_sas_header.py --from-provenance --base-ref HEAD
python LLM_Helpers/formatting/add_sas_header.py --from-provenance --base-ref HEAD --note "Layout only: ... See KI#21.8." --credit "Claude code Opus 5.5" --apply
```

### Custom-comment logical reflow

#### `reflow_custom_comments.py`

Logical-layout helper for AdvCiv-SAS `<!-- custom: ... -->` prose comments in active C++, Python and XML source.

- This is deliberately not a width formatter. It does not wrap at 80/120/etc. characters.
- Joins obvious physical wraps that split one logical sentence, and separates substantial complete sentences onto distinct physical comment lines.
- Preserves short related clauses already joined with semicolons. Small trailing configuration/provenance fragments such as `Was 70.` are folded into the preceding sentence as `; was 70.` when safe.
- Keeps closing metadata such as `See KI#...`, model credits and `Long_Comments_*.txt` references on the final substantive line instead of stranding them.
- Touches only explicitly marked custom comments. Ordinary inherited/BTS/K-Mod/AdvCiv comments are not candidates.
- Skips structured lists/layout notes, code-like or assignment-like commented material, malformed/unclosed markers and genuinely ambiguous physical boundaries instead of guessing. Those skips are intended for LLM/manual review when desired.
- C++ includes `.cpp`, `.h` and `.inl`; Python is `.py`; XML is `.xml`. Reference/history corpora such as `_0_Legacy`, `_SNAPSHOT_CONTEXT`, `LLM_Helpers/context`, and generated outputs are excluded.
- Python rewrites must preserve the significant token stream; the helper refuses a Python change if its token-safety comparison changes executable code. Original text encoding and line-ending style are preserved.
- The build workflow runs `--check` automatically and fails if an eligible custom comment needs logical reflow; it reports each affected path with the source line or line range without rewriting source. Structured/ambiguous comments are reported as skips, not failures. Preview with `--diff`, apply selected files locally with `--apply`, and review the diff before committing.

From the repo root, audit all supported active source without writing:

```bash
python LLM_Helpers/formatting/reflow_custom_comments.py --check
```

Preview the safe proposed edits as a unified diff:

```bash
python LLM_Helpers/formatting/reflow_custom_comments.py --diff
```

Apply the safe pass in place:

```bash
python LLM_Helpers/formatting/reflow_custom_comments.py --apply
```

Narrow to selected source families or paths when useful:

```bash
python LLM_Helpers/formatting/reflow_custom_comments.py CvGameCoreDLL Assets/Python --extensions cpp,h,inl,py --diff
python LLM_Helpers/formatting/reflow_custom_comments.py Assets/XML --extensions xml --apply
```

The older [`comment_cleanup_pass_v2.py`](#comment_cleanup_pass_v2py) remains a historical CvMainInterface-specific cleanup reference. It uses length-oriented heuristics and should not replace this logical custom-comment pass.

### Python source cleanup helpers

#### `collapse_multiline_calls.py`

Conservative source-rewrite helper for Python files.

- For runtime Python (`Assets/Python`, `PrivateMaps`), prefer [`python_multiline_calls.py --fix`](/.github/workflows/README.md#buildsourcepython_multiline_callspy), the CI check that keeps such calls out: it fixes exactly what it flags, including `x += f(` and `a, b = f(`, which this helper's patterns miss ([KI#21.7](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-21.7)).
- Collapses multiline call-like statements and simple parenthesized return expressions into one line.
- Useful for making Civ4 Python calls easier to grep/review and for reducing harmless continuation-indent noise.
- Skips statements containing comments, multiline strings, explicit backslash continuations, and large list/dict/table assignments.
- Preserves line endings and refuses to write if significant token sequence changes.
- Safer than `collapse_multiline_brackets.py` for broad cleanup because it does not collapse arbitrary bracketed dictionaries/lists/tables.
- Still review the diff before committing. The goal is searchability and reviewability, not general formatting.
- For broad passes, prefer active mod/helper source. Avoid reference/comparison folders such as `_0_Legacy` unless the task explicitly needs them.
- If the diff starts touching large data tables, comments, fragile indentation, or hard-to-review inherited files, stop and narrow the target set.

Single-file examples:

```powershell
python LLM_Helpers\formatting\collapse_multiline_calls.py PrivateMaps\Mirror.py
python LLM_Helpers\formatting\collapse_multiline_calls.py PrivateMaps\Mirror.py --in-place
python LLM_Helpers\formatting\collapse_multiline_calls.py PrivateMaps\Mirror.py --diff
```

Broad run workflow from PowerShell. The helper processes one file at a time, so this loop copies a temporary runner, applies it to every tracked or untracked `.py` file except the runner itself, then removes the runner.

The helper can also be run on a single file from PowerShell or Git Bash; this broad pass was tested with PowerShell for file generation, then Git Bash for staged diff output.

```powershell
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS"; Copy-Item "LLM_Helpers\formatting\collapse_multiline_calls.py" "LLM_Helpers\collapse_multiline_calls_TEMP_RUNNER.py"; $script=(Resolve-Path "LLM_Helpers\collapse_multiline_calls_TEMP_RUNNER.py").Path; Get-ChildItem -Recurse -File -Filter *.py | Where-Object { $_.FullName -ne $script } | ForEach-Object { py $script $_.FullName --in-place }; Remove-Item $script; git diff --ignore-space-at-eol --stat; git diff --check
```

Broad staged-review workflow from Git Bash after the files were modified. This stages only `.py` files, writes a timestamped staged diff under `LLM_Helpers/outputs`, prints the staged stat, and runs the staged whitespace check:

```bash
cd "/c/Program Files/GOG Galaxy/Games/Civilization IV Complete/Civ4/Beyond the Sword/Mods/AdvCiv-SAS" && mkdir -p LLM_Helpers/outputs && ts=$(date +%Y%m%d_%H%M%S) && out="LLM_Helpers/outputs/staged_collapse_multiline_calls_${ts}.diff" && git ls-files -z -m -o --exclude-standard '*.py' | xargs -0 -r git add && git diff --cached --ignore-space-at-eol > "$out" && git diff --cached --ignore-space-at-eol --stat && git diff --cached --check && echo "wrote $out"
```

#### `collapse_multiline_calls2.py`

Targeted second-pass source-rewrite helper.

- Separate follow-up to `collapse_multiline_calls.py`; keep the first helper as the committed known-good pass 1.
- Collapses multiline `def` headers such as `def __init__(..., ...):`.
- Collapses selected long map-generation calls such as `generatePlotsInRegion(...)`, `generateCenter(...)`, and `generateCenterPlot(...)`.
- Skips comments inside the collapsed statement, multiline strings, explicit backslash continuations, list/dict/table assignments, calls whose first argument is a list/dict literal, and long boolean return cascades beyond the conservative line cap.
- Preserves line endings and refuses to write if significant token sequence changes.
- Intended for narrow cleanup after the first collapse pass, not as a general formatter.

Tested broad run workflow from Git Bash. The helper itself processes one file at a time, but this was tested as a broad repo pass using a temporary runner.

The loop applies it to every tracked or untracked `.py` file except the runner itself, removes the runner, stages Python changes, writes a timestamped staged diff under `LLM_Helpers/outputs`, prints the staged stat, and runs the staged whitespace check:

```bash
cd "/c/Program Files/GOG Galaxy/Games/Civilization IV Complete/Civ4/Beyond the Sword/Mods/AdvCiv-SAS" && cp "LLM_Helpers/formatting/collapse_multiline_calls2.py" "LLM_Helpers/collapse_multiline_calls2_TEMP_RUNNER.py" && runner="LLM_Helpers/collapse_multiline_calls2_TEMP_RUNNER.py"; { git ls-files -z '*.py'; git ls-files -z -o --exclude-standard '*.py'; } | while IFS= read -r -d '' f; do [ "$f" = "$runner" ] && continue; py "$runner" "$f" --in-place; done; rm "$runner"; mkdir -p LLM_Helpers/outputs; ts=$(date +%Y%m%d_%H%M%S); out="LLM_Helpers/outputs/staged_collapse_multiline_calls2_${ts}.diff"; git ls-files -z -m -o --exclude-standard '*.py' | xargs -0 -r git add; git diff --cached --ignore-space-at-eol > "$out"; git diff --cached --ignore-space-at-eol --stat; git diff --cached --check; echo "wrote $out"
```

#### `collapse_multiline_parens_safe.py`

Broad but safety-checked parenthesis-collapse helper.

- Collapses multiline parenthesized expressions to one physical line.
- Intended mainly for old Civ4 Python files where wrapped parenthesized calls/expressions create Ruff/Pylance mixed-indentation noise.
- Broader than `collapse_multiline_calls.py` because it is not limited to call-like statements.
- Safer than the legacy `collapse_multiline_brackets.py` because it defaults to parentheses only and skips risky ranges.
- Skips ranges containing comments, multiline strings, explicit backslash continuations, unmatched brackets, overly large blocks, and lines exceeding the configured maximum line length.
- Preserves strings and line endings.
- Compares significant token streams when tokenization works.
- If a file is already indentation-broken and cannot be tokenized, the helper can still apply local parenthesis-only rewrites and reports that token verification was skipped. Review those files especially carefully.
- Optional flags can include square/curly bracket ranges, but do not use those broadly unless the task explicitly needs them and the diff is easy to review.
- Always review the staged diff before committing. This is not a general formatter.

Broad Git Bash staged-review workflow. This copies a temporary runner, applies it to every tracked or untracked `.py` file except the runner itself, stages Python changes, writes the full staged diff and a check report under `LLM_Helpers/outputs`, prints the staged stat, runs `git diff --cached --check`, and reruns Ruff `E101` so the user/agent can compare the remaining mixed-indent count:

```bash
cd "/c/Program Files/GOG Galaxy/Games/Civilization IV Complete/Civ4/Beyond the Sword/Mods/AdvCiv-SAS" && cp "LLM_Helpers/formatting/collapse_multiline_parens_safe.py" "LLM_Helpers/collapse_multiline_parens_safe_TEMP_RUNNER.py" && runner="LLM_Helpers/collapse_multiline_parens_safe_TEMP_RUNNER.py" && mkdir -p LLM_Helpers/outputs && ts=$(date +%Y%m%d_%H%M%S) && runlog="LLM_Helpers/outputs/run_collapse_multiline_parens_safe_${ts}.txt" && diff="LLM_Helpers/outputs/staged_collapse_multiline_parens_safe_${ts}.diff" && report="LLM_Helpers/outputs/check_collapse_multiline_parens_safe_${ts}.txt" && { git ls-files -z '*.py'; git ls-files -z -o --exclude-standard '*.py'; } | while IFS= read -r -d '' f; do [ "$f" = "$runner" ] && continue; py "$runner" "$f" --in-place; done > "$runlog" 2>&1; rc=$?; rm -f "$runner"; [ $rc -eq 0 ] || { cat "$runlog"; exit $rc; }; git ls-files -z -m -o --exclude-standard '*.py' | xargs -0 -r git add --; git diff --cached --ignore-space-at-eol > "$diff"; { echo "=== collapse_multiline_parens_safe run log ==="; cat "$runlog"; echo; echo "=== git diff --cached --ignore-space-at-eol --stat -- *.py ==="; git diff --cached --ignore-space-at-eol --stat -- '*.py'; echo; echo "=== git diff --cached --check -- *.py ==="; git diff --cached --check -- '*.py'; echo; echo "=== remaining Ruff E101 ==="; py -m ruff check . --select E101 --output-format=grouped || true; echo; echo "runlog=$runlog"; echo "diff=$diff"; } > "$report" 2>&1 && cat "$report" && echo "wrote $report" && echo "wrote $diff"
```

On top of the code formatting/grepping gains, notably helped reduce ruff errors.

```md
54 files changed
816 insertions / 1875 deletions
net ~1059 physical lines removed
E101 Indentation contains mixed spaces and tabs count: ~1068 -> 259
total remaining Ruff E101 report errors: 349
```

#### `fix_matrix_indent.py`

Targeted matrix/data indentation cleanup helper.

- Normalizes mixed tab/space indentation inside multiline list/dict/tuple assignment blocks.
- Intended mainly for old Civ4 map-script matrix/data blocks such as `templates = {...}`, region tables, coordinate tables, and similar static data.
- Does not collapse lines; keeps large matrices and tables multiline for readability.
- Does not touch the assignment's first line indentation, because that may be real Python block indentation.
- Converts mixed leading indentation inside the data block to spaces-only indentation.
- Uses tabsize 4 by default, matching the intended editor-style alignment for these visual matrix/data blocks better than Python's historical tabsize 8.
- Strips trailing whitespace only on lines whose leading indentation was changed.
- Preserves line endings and refuses to write if significant token sequence changes.
- Intended for Ruff `E101` cleanup in matrix/data blocks, not as a general indentation fixer.

Tested broad run workflow from Git Bash. The helper processes one file at a time, so this loop copies a temporary runner, applies it to every tracked or untracked `.py` file except the runner itself, removes the runner, stages Python changes, writes a timestamped staged diff under `LLM_Helpers/outputs`, prints the staged stat, and runs the staged whitespace check:

```bash
cd "/c/Program Files/GOG Galaxy/Games/Civilization IV Complete/Civ4/Beyond the Sword/Mods/AdvCiv-SAS" && cp "LLM_Helpers/formatting/fix_matrix_indent.py" "LLM_Helpers/fix_matrix_indent_TEMP_RUNNER.py" && runner="LLM_Helpers/fix_matrix_indent_TEMP_RUNNER.py"; { git ls-files -z '*.py'; git ls-files -z -o --exclude-standard '*.py'; } | while IFS= read -r -d '' f; do [ "$f" = "$runner" ] && continue; py "$runner" "$f" --in-place; done; rm "$runner"; mkdir -p LLM_Helpers/outputs; ts=$(date +%Y%m%d_%H%M%S); out="LLM_Helpers/outputs/staged_fix_matrix_indent_${ts}.diff"; git ls-files -z -m -o --exclude-standard '*.py' | xargs -0 -r git add; git diff --cached --ignore-space-at-eol > "$out"; git diff --cached --ignore-space-at-eol --stat; git diff --cached --check; echo "wrote $out"
```

In the tested broad PrivateMaps pass, this produced a high-impact Ruff cleanup: for example, `Wheel.py` dropped from roughly 400 Ruff findings to 15, while the staged diff was still mostly mechanical whitespace-only matrix indentation replacement.

```text
LLM_Helpers/formatting/fix_matrix_indent.py     |  290 ++++++++
PrivateMaps/Archipelago.py           |  186 +++---
PrivateMaps/BTG_Lagoon.py            |  220 +++----
PrivateMaps/Balanced.py              |    4 +-
PrivateMaps/Custom_Continents.py     | 1200 +++++++++++++++++-----------------
PrivateMaps/Equal_Islands_V2_beta.py |  188 +++---
PrivateMaps/Great_Plains.py          |    4 +-
PrivateMaps/Hub.py                   |  738 ++++++++++-----------
PrivateMaps/Ice_Age.py               |    8 +-
PrivateMaps/Inland_Sea.py            |  628 +++++++++---------
PrivateMaps/Islands.py               |  188 +++---
PrivateMaps/Pangaea.py               |   24 +-
PrivateMaps/Rainforest.py            |    4 +-
PrivateMaps/Ring.py                  |  646 +++++++++---------
PrivateMaps/Tectonics.py             |   22 +-
PrivateMaps/Wheel.py                 |  786 +++++++++++-----------
16 files changed, 2713 insertions(+), 2423 deletions(-)
```

#### `collapse_flat_literals.py`

Conservative flat-literal collapse helper.

- Collapses simple flat multiline Python list/tuple assignment literals to one physical line.
- Intended for small option lists, name lists, simple region-data arrays, GameFont-style flat token lists, and similar grep-friendly data.
- Does not target matrix-like map templates, nested lists/dicts/tuples, comments inside literals, or large table-style data where one row per line is clearer.
- Preserves trailing commas if they already exist; this keeps the rewrite mechanical and avoids unnecessary token/style changes.
- Refuses risky edits when significant token sequence changes.
- Default `--max-line-len` is intentionally fairly high because this helper targets grep-friendly flat data arrays, not normal prose/code wrapping.
- This is not a general formatter. Review the staged diff before committing.

Tested broad run workflow from Git Bash. The helper processes one file at a time, so this loop copies a temporary runner, applies it to every tracked or untracked `.py` file except the runner itself, removes the runner, stages Python changes, writes a timestamped staged diff under `LLM_Helpers/outputs`, prints the staged stat, and runs the staged whitespace check:

```bash
cd "/c/Program Files/GOG Galaxy/Games/Civilization IV Complete/Civ4/Beyond the Sword/Mods/AdvCiv-SAS" && cp "LLM_Helpers/formatting/collapse_flat_literals.py" "LLM_Helpers/collapse_flat_literals_TEMP_RUNNER.py" && runner="LLM_Helpers/collapse_flat_literals_TEMP_RUNNER.py" && mkdir -p LLM_Helpers/outputs && ts=$(date +%Y%m%d_%H%M%S) && runlog="LLM_Helpers/outputs/run_collapse_flat_literals_${ts}.txt" && diff="LLM_Helpers/outputs/staged_collapse_flat_literals_${ts}.diff" && report="LLM_Helpers/outputs/check_collapse_flat_literals_${ts}.txt" && { git ls-files -z '*.py'; git ls-files -z -o --exclude-standard '*.py'; } | while IFS= read -r -d '' f; do [ "$f" = "$runner" ] && continue; py "$runner" "$f" --in-place; done > "$runlog" 2>&1; rc=$?; rm -f "$runner"; [ $rc -eq 0 ] || { cat "$runlog"; exit $rc; }; git ls-files -z -m -o --exclude-standard '*.py' | xargs -0 -r git add --; git diff --cached --ignore-space-at-eol > "$diff"; { echo "=== collapse_flat_literals run log ==="; cat "$runlog"; echo; echo "=== staged stat ==="; git diff --cached --ignore-space-at-eol --stat -- '*.py'; echo; echo "=== staged whitespace check ==="; git diff --cached --check -- '*.py'; echo; echo "runlog=$runlog"; echo "diff=$diff"; } > "$report" 2>&1 && cat "$report" && echo "wrote $report" && echo "wrote $diff"
```

Tested broad pass result with default line length 500:

```text
19 flat literals collapsed across 15 existing source files.
One risky old vendored file, Assets\Python\BUG\configobj.py, was refused by the token-safety check.
The pass caught the longer flat GameFontDisplay character-name list in addition to shorter option/name/region-data arrays.
Run git diff --cached --check before committing.
```

Example intended rewrites:

```python
selection_names = [
	"TXT_KEY_MAP_WRAP_FLAT",
	"TXT_KEY_MAP_WRAP_CYLINDER",
	"TXT_KEY_MAP_WRAP_TOROID",
]
```

becomes:

```python
selection_names = ["TXT_KEY_MAP_WRAP_FLAT", "TXT_KEY_MAP_WRAP_CYLINDER", "TXT_KEY_MAP_WRAP_TOROID",]
```

```python
phonetic_array = [
	'Alpha', 'Bravo', 'Charlie',
	'Delta', 'Echo', 'Foxtrot',
]
```

becomes:

```python
phonetic_array = ['Alpha', 'Bravo', 'Charlie', 'Delta', 'Echo', 'Foxtrot',]
```

#### `split_long_literals.py`

The other way round from the collapse helpers: splits a long one-line Python table, a dict, tuple or list literal in an assignment or a `for` loop, into one entry per line, as AGENTS.md's [Code layout](/AGENTS.md#code-layout-and-collapsing) keeps tables and dispatch dicts multi-line while calls stay on one line.

- Each entry keeps its source text; the file's AST must stay the same, or nothing is written. `--sort-keys` also sorts an assigned dict's keys, checked by comparing both trees with their dicts' keys sorted.
  - It changes the dict's iteration order, which that check cannot see, so use it only where order does not matter, such as a lookup table; a loop's literal is never sorted, as Codex reproduced a loop over `{"z": 1, "a": 2}` printing `a, z` after sorting (2026-12-02).
- `--min-length` (default 300) picks the lines, `--name` one assignment, `--dry-run` lists the lines without writing.
- Python 3 reads the file, so a runtime Python 2.4 file with Python 2-only syntax is refused.
- First used on 2026-12-02 for `SASPilotClient.py`'s `ACTION_ARGS`, 714 characters on one line, and its news-label loop, 650, which the user found hard to scan; one entry per line also greps better, as a search for a command returns its own entry.

```text
python LLM_Helpers/formatting/split_long_literals.py SASPilot/SASPilotClient.py --dry-run
python LLM_Helpers/formatting/split_long_literals.py SASPilot/SASPilotClient.py --name ACTION_ARGS --sort-keys
```

#### `wrap_python2_prints_for_linting.py`

Conservative Python 2 print-wrapper helper.

- Converts simple active Python 2 bare prints such as `print "hello"` and `print "value = %s" % value` to Python 2.4/3-compatible single-expression calls such as `print("hello")` and `print("value = %s" % value)`.
- Skips ambiguous cases such as redirected prints, trailing-comma prints, semicolon-packed lines, and top-level comma prints; manually rewrite those with one formatted string such as `print("player %s pass %s failed" % (playerID, iPass))`.
- Does not touch commented-out prints, because comments do not block Ruff/Python 3 parsing.
- Intended to reduce parser/linter noise while preserving Civ4 Python 2.4 runtime compatibility.

Example:

```powershell
python LLM_Helpers\formatting\wrap_python2_prints_for_linting.py --recursive --diff Assets\Python PrivateMaps
python LLM_Helpers\formatting\wrap_python2_prints_for_linting.py --recursive --in-place Assets\Python PrivateMaps
python LLM_Helpers\formatting\wrap_python2_prints_for_linting.py --recursive --check Assets\Python PrivateMaps
```

#### `collapse_multiline_brackets.py`

Legacy/reference helper.

- Collapses multi-line bracketed expressions (`(...)`, `[...]`, `{...}`) in a single Python source file to one-liners.
- Useful idea: make boilerplate Civ4 API calls and helper invocations greppable on one line.
- Preserves line endings, string literals, and comments outside collapsed ranges.
- Important caution: this script strips line comments and indentation inside collapsed ranges.
- Because many AdvCiv-SAS UI files contain important inline/manual-layout comments, do not use this blindly on comment-heavy files.
- Run on ONE file at a time and eyeball the diff before committing. A whole-directory sweep was tried once and reverted.

Example:

```powershell
python LLM_Helpers\formatting\collapse_multiline_brackets.py Assets\Python\Contrib\Sevopedia\_sevopedia_helpers.py
```

#### `heredoc_safe_replace.py`

Applies exact text replacements to one file from a patch file, for edits too many or too long to make one by one.

- Named for the trap it avoids (renamed from `apply_replacements.py` on 2026-11-23): write the patch file with the Write tool, which keeps backslashes, and pass only its path through the shell; a test patch holding `\\`, `\n`, `\t` and `[\BOLD]` came through unchanged.
  - Writing this very line through a heredoc turned its `\\` into `\`, its `\n` into a line break and its `\t` into a tab, as the helper's new name warns.
  - Created on 2026-11-13 as `apply_replacements.py`, it still went unnoticed: on 2026-11-23 Claude Code Opus 5.5 wrote the same read, count-check, replace and write script inline through heredocs all day, halving backslashes, as the old name never came to mind.
    - So, at the user's suggestion, it took a name saying which trap it avoids, and AGENTS.md's backslash rule names it, as of now, so the next agent meets it where the trap is described.
- The patch file holds blocks of `<<<<<<< OLD`, the text to find, `=======`, the text to put, and `>>>>>>> NEW`, each marker on its own line. Every old text must occur exactly once, or `--count` times; otherwise nothing is written and every failing block is listed.
  - For example, the test patch, which replaced one line of a Python file with its backslashes intact:

    ```text
    <<<<<<< OLD
    path = "C:\\Users\\PC"
    =======
    path = "C:\\Program Files\\Civ4"  # \n and \t stay literal, [\BOLD] too
    >>>>>>> NEW
    ```

  - The example lives here rather than in AGENTS.md, whose backslash rule keeps only the slip and a one-line cure linking to it: an agent who meets the heredoc trap follows the link, and the others need not read the format (the user, 2026-11-23).

- Keeps the file's CRLF or LF and its encoding (`--encoding cp1252` for legacy sources); `--dry-run` only checks.
- Why it exists: on 2026-11-13 two agents patching SASPilot wrote this script about ten times in their scratchpads. Passing the texts through a shell kept failing: heredocs mangled backslashes and regex escapes, an apostrophe ended a quoted block, and `sed` left mixed line endings. Write the patch file with the agent's file-writing tool, which involves no shell quoting.

```bash
python ./LLM_Helpers/formatting/heredoc_safe_replace.py CvGameCoreDLL/CvPlayer.cpp patch.txt --dry-run
```

#### `hoist_loop_text_lookups.py`

Reads each fixed-key text lookup that [`python_text_lookups_cached.py`](/.github/workflows/README.md#buildsourcepython_text_lookups_cachedpy) finds inside a loop once before the outermost loop of its function, as a local such as `szTextTopcivsUnknown`, with a custom comment above it, and uses that local in the loop.

- Written on 2026-11-27 for the check's first repo-wide run, which found 93 lookups in 20 files; it imports the check, so the two cannot disagree on which lookups sit in a loop. See [KI#128.10](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-128.10).
- It reports what it cannot do safely, a lookup split over lines or a local name already in the file, for a hand fix; it writes LF files only. Review the diff after use.

```bash
python ./LLM_Helpers/formatting/hoist_loop_text_lookups.py --dry-run
```

#### `move_defines_to_tunables.py`

Moves SAS defines that only Python reads from [`GlobalDefines_advciv_sas.xml`](/Assets/XML/GlobalDefines_advciv_sas.xml) into [`SASSessionTunables.py`](/Assets/Python/SASSessionTunables.py), each with its comment, in XML order, and switches their Python reads, such as `gc.getDefineINT("SAS_X")`, to `SASSessionTunables.SAS_X`, adding a commented import where a file needs one.

- Written for the move of 2026-11-27, which grew from a 23-define pilot run by two scratch scripts to 138 settings.
- It does not choose the names: take those [`audit_define_timing.py --readers`](#audit_define_timingpy) lists as read by Python only, minus those [`SASLiveDefineOverrides.txt`](/SASLiveDefineOverrides/SASLiveDefineOverrides.txt) may change and those our tooling or CI reads from the XML, such as [`define_values.py`](#define_valuespy)'s.
- Dry run by default. It lists every mention it cannot switch, such as a name built at runtime (`"SAS_X_%d" % i`), for a hand fix.
- It rewrites only real calls: a match on another object's `gc`, or inside a string or comment as Python's tokenizer finds them, multiline strings included, is reported instead; text values are decoded from XML; and it writes nothing until the whole run is computed and checked, `SASSessionTunables.py` existing included.
  - Codex's reviews (GPT-6.2-Sol) found the earlier versions rewrote such text, copied `&amp;` as is, and wrote files before a later step failed.
  - It moves only the comment directly above a define, so a second comment stacked above that one stays in the XML; the first run left two such comments, the terrain inputs' heading and the Marsh share's note, which were moved by hand.

```bash
python ./LLM_Helpers/formatting/move_defines_to_tunables.py names.txt --heading "# <!-- custom: ... -->" --import-comment "# <!-- custom: ... -->"
```

#### `fix_line_endings.py`

External cleanup helper for line-ending hygiene.

- Reports or fixes mixed CRLF/LF line endings and missing final newlines.
- Does not run automatically in GitHub Actions; the workflow check only reports/fails.
- Defaults to active repo text-like files and excludes generated/reference folders such as `LLM_Helpers/outputs`, `_1_AdvCiv-SAS/Docs/examples` and the verbatim `LLM_Helpers/context/mapscript_refs` corpus.
- Preserves each file's dominant existing line-ending style by default, so it does not force the whole repo to LF or CRLF.
- Adds a final newline to non-empty text files by default; use `--no-final-newline` only when deliberately preserving a missing final newline.
  - It adds it after the last line with content: vanilla's `CvDiplomacyInterface.py` ended on a whitespace-only line without a newline, and appending one left the file ending in two blank lines (2026-11-22, KI#1104).
- `--trim-trailing-blank-lines` also drops blank lines before an existing final newline. It is opt-in: 60 tracked files ended that way on 2026-11-22, many inherited, and touching one only for whitespace makes provenance ask for its SAS header.
- Use `--eol lf` or `--eol crlf` only for deliberate normalization passes; their commit needs `[ci_convert_line_endings]` in its message, or [`line_ending_churn.py`](/.github/workflows/README.md#buildhygieneline_ending_churnpy) fails it. See [KI#1097](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1097).
- Always review the diff before committing generated source changes.

Examples:

```powershell
python LLM_Helpers\formatting\fix_line_endings.py
python LLM_Helpers\formatting\fix_line_endings.py --diff
python LLM_Helpers\formatting\fix_line_endings.py --in-place
python LLM_Helpers\formatting\fix_line_endings.py Assets\Python PrivateMaps --diff
python LLM_Helpers\formatting\fix_line_endings.py Assets\Python PrivateMaps --in-place
```

#### `rename_identifiers.py`

Renames identifiers, such as SAS defines, in every tracked or new untracked text file at once: C++, XML, map scripts, `.thm` theme files and docs.

- Written on 2026-11-12 for the `SAS_EXE_PATCH_*` rename, which reached 15 files of 7 kinds; hand edits miss files and can turn CRLF into LF.
- Each `OLD=NEW` pair can be a whole name or a prefix, matched only at an identifier's start; where several match, the longest wins, so `SAS_EXE_PATCH_SETUP_SCREEN_=...` beats `SAS_EXE_PATCH_=...`.
- Rewrites bytes, so line endings and encodings stay as they were.
- Skips verbatim history (dev logs, archived changelogs, `LLM_Helpers/context/`) and the [deprecated-name table](/_1_AdvCiv-SAS/Docs/Deprecated/global_define_names.md), whose old-name column must stay; add or fix that table's rows by hand. `--include-history` overrides it.
- `--exclude PATH` leaves a file alone, such as this entry, which describes the `SAS_EXE_PATCH_*` rename by its old names.
- Dry run by default: lists each file with its count. It fails if a new `SAS_` name passes the 42-byte limit of KI#1001.2.
- Before running it with `--write`, check that Civ4 is not running this mod, since it edits XML and Python.

```powershell
python LLM_Helpers\formatting\rename_identifiers.py SAS_EXE_PATCH_=SAS_EXE_P_ SAS_EXE_PATCH_SETUP_SCREEN_=SAS_EXE_P_MAIN_MENU_
python LLM_Helpers\formatting\rename_identifiers.py SAS_EXE_PATCH_=SAS_EXE_P_ --write
```

#### `split_python_module.py`

Moves a group of commands and the helpers only they use out of a large Python module into a sibling module, which reaches the rest through a prefix such as `saspilot.`, and checks that nothing was lost.

- Written on 2026-11-28 while `SASPilotCore.py`, over 8,000 lines, was split by topic into `SASPilotCatalog.py`, `SASPilotDiplomacy.py` and `SASPilotCities.py`; the steps began as scratchpad scripts and are kept here, as the next split needs them again.
- `graph FILE city,produce,...` lists, from the commands named, the helpers only they use (the group), the names the group shares with the rest (left in place) and the moved names the rest still calls, with a JSON config for `move`.
  - A moved command the rest still calls keeps working in SASPilot, whose loader adds a sibling's commands to the core module; a moved helper the rest calls would not, so it stays.
- `move FILE CONFIG` moves each definition verbatim, with the comments directly above it and its `_HELP["name"]` line wherever that is, adds the prefix to the shared names and writes the new module under the config's header; `--dry-run` only counts.
- `owners FILE` lists, after several splits, the module's `_helpers` that only one other file in its folder uses, to move there, and those nothing uses, to remove or keep with a reason; as candidates from text matches, to verify before acting, as a call through `getattr()` reads as unused and a same-named local as a use (Codex's review).
  - Written on 2026-11-28 for the audit of `SASPilotCore.py`, after the user noticed `_unitFull` and `_missionQueue` still there although only the unit commands used them: helpers stay behind when the code that shared them moves later.
    - It found those, `_prerequisites`, `_plotsJson` and two unused helpers; the two it still lists, `_requireSeen` and `_adviceAllowed`, stay on purpose as rules every command shares.
- `check BEFORE FILE MODULE` compares a copy of the module made before the move with the two files after, line for line once the prefix is removed, and lists the names the new module takes from the old one without the prefix.
  - Where it tripped: the first name check counted only definitions and plain imports, so `getInfoTypeOrFail`, which `SASPilotCore.py` has from `from SASUtils import getInfoTypeOrFail`, reached the game unresolved and `trainable` raised `NameError`; it counts from-imports and classes now, and replaying that move on a copy flags the name.
- Guards added from Codex's reviews: names are changed only in code, not in strings or comments, nor after a dot, even with spaces between (`obj. shared` is an attribute); a definition's decorators move with it, as one left behind applied itself to the next function; a shared name the moved code also binds locally, such as a parameter, is refused, as the prefix would give `def cmd_b(old.shared)`, found by Python 2.4's own parser, since a line-by-line text match let a multiline tuple target through and the move changed game state; both results go through `compile()` with `--python` (by default Civ4's 2.4 at `C:/Python24`) before either is written, as its parser alone accepts a top-level `return`; and `graph` keeps a helper that another file in the folder reaches through the prefix, as the map's first graph would have moved `_yields`, which `SASPilotCities.py` calls.
- The new module still needs its imports, its registration with the loader and a live test of its commands; CI tests that load the old module's scope may name a moved helper, as `test_saspilot_graphs.py` did `_addRelationLink`.

```powershell
python LLM_Helpers\formatting\split_python_module.py graph SASPilot\game\SASPilotCore.py city,cities,produce
python LLM_Helpers\formatting\split_python_module.py move SASPilot\game\SASPilotCore.py cities.json --dry-run
python LLM_Helpers\formatting\split_python_module.py check before\SASPilotCore.py SASPilot\game\SASPilotCore.py SASPilot\game\SASPilotCities.py
```

#### `split_saspilot_help.py`

Writes a SASPilot command's help given as one string, `_HELP["name"] = "..."`, as the tuple every help is: one sentence per line, then `args: ...` as the last part, or `args: none.`.

- Written on 2026-12-03, when the user found `uipress`'s help, over 2,000 characters on one line, bulky; all 147 helps now have this form, which [`test_saspilot_help_format.py`](/.github/workflows/tests/source/test_saspilot_help_format.py) checks.
- Every word of the old string must still be there, which the script checks before writing.
- It writes one sentence per part, by meaning and not by width, as [`reflow_custom_comments.py`](#reflow_custom_commentspy) does with comments. Clauses joined by `;` become sentences too, capitalized and ending with a full stop. Without `--apply` it prints the parts to review first, such as a field name starting a sentence, which needs quotes.

```powershell
python LLM_Helpers\formatting\split_saspilot_help.py
python LLM_Helpers\formatting\split_saspilot_help.py --apply
```

### C++ source cleanup helpers

#### `reflow_cpp_logging_calls.py`

Conservative readability formatter for C++ logging calls.

- The default wrapping mode targets active diagnostic log-like calls across the project (`logBBAI(...)`, `logSASGameRecord...(...)`, `SAS_log...(...)`, `myLog...(...)`-style helpers, etc.); bare/member `.log(...)` calls are wrapped only in the familiar string-first diagnostic form, and commented-out code is ignored.
- Keeps a leading diagnostic format string byte-for-byte intact when present and wraps only at top-level commas between C++ arguments; typed recorder/helper calls without a format string can also be split conservatively at those argument boundaries.
- `--collapse-short` additionally collapses simple multiline log-like calls that fit within `--collapse-width` (default 180).
  - It recognizes logging families rather than only `logBBAI`: e.g. `logSASGameRecord...(...)`, `SAS_log...(...)`, `myLog...(...)`-style helpers, and string-first ordinary member `.log(...)` calls. This is opt-in so existing intentional multiline layout does not churn by default.
- The log-like recognizer is deliberately prefix/role based rather than "contains `Log`": unrelated gameplay/event callbacks such as `combatLogHit(...)` are not treated as diagnostic emitters merely because their name contains that substring.
- Does not reflow or merge existing prose comments; comment layout remains author-maintained, and calls containing comments are skipped for manual review.
- Skips preprocessor directives and continued macro bodies entirely. Physical `\` line-splicing is semantic before C++ tokenization, so macro logging calls require manual formatting.
- By default, a one-line call is considered for wrapping above 180 columns; an already-multiline call is considered only when one of its argument/continuation lines exceeds that threshold, so a deliberately long format-string line alone does not trigger churn.
- Uses a 140-column target for continuation lines while keeping individual nested expressions intact. Complex arguments that are themselves multiline or contain comments are skipped for manual review rather than reformatted speculatively.
- Preserves LF/CRLF line endings and compares non-comment C++ token streams before writing, refusing the change if significant source tokens differ.
- Always review the diff before committing. This is a narrow logging formatter, not a general C++ formatter.

Dry-run scan of the DLL source:

```bash
python LLM_Helpers/formatting/reflow_cpp_logging_calls.py CvGameCoreDLL
```

Review a single file as a unified diff:

```bash
python LLM_Helpers/formatting/reflow_cpp_logging_calls.py CvGameCoreDLL/CvUnitAI.cpp --diff
```

Apply across the DLL source, or opt into short-call collapse on a touched file:

```bash
python LLM_Helpers/formatting/reflow_cpp_logging_calls.py CvGameCoreDLL --in-place
python LLM_Helpers/formatting/reflow_cpp_logging_calls.py CvGameCoreDLL/CvPlayerAI.cpp --collapse-short --diff
```

#### `collapse_cpp_log_guards.py`

Conservative formatter for simple one-statement C++ logging guards.

- Collapses ordinary `if (...)` and `else if (...)` logging pre-gates so the condition and log-like call head stay together, e.g. `if (bLog) logBBAI(...);`; the body recognizer is not limited to BBAI and also accepts SASGameRecord/domain logging helpers and `myLog...`-style names.
- Arbitrary functions that merely contain `Log` in the middle of a gameplay/event name are intentionally excluded; this is a diagnostic-logging formatter, not a general one-statement formatter.
- Eligible conditions must contain a recognizable logging gate such as a local `bLog...`/`bSAS...Log`/`b...Logging` flag, a `g*LogLevel`/`i*LogLevel` comparison, `GC.isLogging()`, `GC.getLogger().isEnabled...()`, or an explicit `shouldLog...()`/logging-enabled predicate; the exact variable name is otherwise generic.
- Semantic-only conditions such as `isNormalizing()`, `isDebug()`, `bCoastal`, or gameplay predicates are intentionally skipped even when their sole body is a log call. Those branches may already sit inside an outer logging pre-gate, and collapsing them would add unrelated cosmetic churn rather than make pre-gating clearer.
- Long logging argument tails remain multiline. Multiline guard conditions are left unchanged: joining their final condition line to the log call obscured the boundary between complex predicates and logging arguments, notably in corporation-transit and naval-invasion diagnostics.
- These pointer accesses and calls can fail independently; keeping the condition and log call on separate source lines helps a debugger distinguish predicate failures from failures while evaluating logging arguments. This preserves useful crash-location evidence as well as readability, although optimized builds can still limit source-line precision.
- Safe trailing `//` comments are preserved. Preprocessor/macro bodies, block comments, ambiguous call shapes, multi-statement blocks, and braced `if/else` structures are skipped.
- This is formatting only. It does **not** invent missing log-level gates or reorder `&&` operands; use `audit_cpp_logging_pregates.py` plus LLM/manual review for architectural pre-gating.
- Prefer targeted/touched-file runs. A whole-DLL scan is useful as an occasional hygiene audit, but can expose historical cosmetic candidates and is normally unnecessary diff noise.

```bash
python LLM_Helpers/formatting/collapse_cpp_log_guards.py CvGameCoreDLL/CvPlayerAI.cpp --repo-root .
python LLM_Helpers/formatting/collapse_cpp_log_guards.py CvGameCoreDLL/CvPlayerAI.cpp --repo-root . --in-place
```

#### `collapse_cpp_signatures.py`

Conservative signature-only source-rewrite helper for C/C++ files.

- Collapses safe multiline function declarations/definitions to one physical line, mainly to make signatures easier to scan, grep, and compare.
- Signature-only by design: ordinary multiline calls, logging statements, and constructor-like local statements are left alone. If call cleanup is wanted later, use a separate helper such as `collapse_cpp_calls.py` with separate rules.
- Skips control-flow statements, comments that would become misleading, block-comment boundaries, and candidates that do not look like function headers.
- Unindented root-scope declarations in `.cpp` files are treated like safe declarations; nested constructor-like local statements are omitted from the normal ignored report unless `--include-nonsignature-ignored` is used.
- Qualified `::` signatures are also detected when the prefix contains template commas such as `std::pair<int,int>` or `KmodPathFinder<StepMetric,Node>`.
- Indented header declarations may use qualified return types such as `std::pair<int,int>`; only indented qualified callable names are treated as likely local calls.
- Nested class/struct declarations are handled, while declaration-shaped local constructor calls inside inline function bodies stay skipped.
- Allows trailing end-of-signature `//` comments (for example `) const // advc.031`) and inline one-line `/* ... */` tail comments; comments inside the parameter list are skipped unless a trace-hoisting mode below handles them.
- Uses a generous default `--max-line-len 600` and `--max-span-lines 16` because this helper is meant to make safe signatures one-line-first; lower them for a narrower review.
- `--hoist-comments` can move whole-line comments from inside a collapsed signature above the signature, while still skipping inline comments inside the parameter list.
- `--trace-hoisted-comments` also adds a separate custom trace line after each hoisted comment, recording whether the comment was before, after, or between specific parameters without making the preserved comment text look newly authored. Use `--trace-credit "GPT-5.5 (reviewed script output)"` or similar when the generated comments were externally reviewed.
- `--trace-inline-comments` similarly hoists inline `//` comments and extractable multiline `/* ... */` comments from inside the parameter list, strips them from the collapsed signature line, and appends trace metadata for their original parameter position.
- Existing whole-line `<!-- custom: ... -->` comments inside signatures receive the same hoist-position trace note as other whole-line comments.
- `--tail-exposed-to-python-comments` handles the common header-only case where `// Exposed to Python` was placed inside a multiline declaration; it moves that metadata to the final tail comment, after any existing tail comment.
- Defaults to tracked C/C++ files under `CvGameCoreDLL`; you can also pass one or more files/folders for a narrower review.
- `--diff-file` writes the review diff to a file. Without an explicit path, it creates a timestamped file under `LLM_Helpers/outputs/`.
- `--ignored-file` writes a separate review report of skipped signature-like multiline candidates and the reason they were left alone, such as unsafe comments, line length, or unsupported tail syntax.
  - Use `--include-nonsignature-ignored` only when you also want the very noisy/exhaustive ordinary-call/local-statement candidates.
- Empirically idempotent after the first full DLL pass: rerunning with the default broad scan reported `Scanned 350 C/C++ file(s). No safe C++ signature collapses found.`
- Always review the diff before committing. This is not a general C++ formatter. External review in ChatGPT or another non-agentic context can be useful for long generated diff/report files before applying the changes locally.

Example diagnostic run with output files and no source changes (Git Bash):

```Bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/formatting/collapse_cpp_signatures.py ./CvGameCoreDLL --diff-file --ignored-file
```

This writes timestamped files like `LLM_Helpers/outputs/collapse_cpp_signatures_20260619T150412Z.diff.txt` and `LLM_Helpers/outputs/collapse_cpp_signatures_20260619T150412Z_ignored.txt`.

Example apply run (Git Bash):

```bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/formatting/collapse_cpp_signatures.py ./CvGameCoreDLL --in-place
```

Example apply run with traceable hoisted comments (Git Bash):

```bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/formatting/collapse_cpp_signatures.py ./CvGameCoreDLL --max-line-len 600 --max-span-lines 16 --trace-hoisted-comments --trace-credit "GPT-5.5 (reviewed script output)" --in-place
```

Example apply run with traceable whole-line and inline hoisted comments (Git Bash):

```bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/formatting/collapse_cpp_signatures.py ./CvGameCoreDLL --max-line-len 600 --max-span-lines 16 --trace-inline-comments --trace-hoisted-comments --tail-exposed-to-python-comments --trace-credit "GPT-5.5 (reviewed script output)" --in-place
```

Example apply run for `// Exposed to Python` declaration metadata (Git Bash):

```bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/formatting/collapse_cpp_signatures.py ./CvGameCoreDLL --max-line-len 600 --max-span-lines 16 --tail-exposed-to-python-comments --in-place
```

Example results:

- First full pass: 118 files changed, 1360 insertions, and 2662 deletions.
- A follow-up comment-hoisting pass, amended into the same commit because it seemed small and contained, collapsed 31 more signatures across 23 files.
- A later pass improved old comment text preservation and appended trace notes for where each hoisted comment had originally been placed: it was 66 insertions and 117 deletions.
- Another `// Exposed to Python` metadata pass collapsed 102 more header declarations across 13 files.
- A broad inline-comment trace pass collapsed 125 more signatures across 37 files.
- A multiline block-comment trace pass collapsed 21 more signatures across 13 files.
- A root-scope `.cpp` declaration pass collapsed 6 explicit-template-instantiation signatures in `CvGameTextMgr.cpp`.
- An existing-custom-comment pass collapsed 2 more `setUnitHelp` signatures while preserving their custom rationale comments and adding hoist-position trace notes.
- A qualified-template-prefix pass collapsed 8 more `::` signatures with template commas in the prefix.
- A qualified-return-type header pass collapsed 4 more declarations using `std::` return types.
- A nested-class declaration pass collapsed 2 more `InvasionGraph::Node` declarations while keeping inline-function local constructor calls skipped.

Example (nested simple comments) (before):

```cpp
void CvDeal::endTrade(TradeData trade, PlayerTypes eFromPlayer,
	PlayerTypes eToPlayer, bool bTeam, /* advc.036: */ bool bUpdateAttitude,
	PlayerTypes eCancelPlayer) // advc.130p
```

Example (nested simple comments) (after):

```cpp
void CvDeal::endTrade(TradeData trade, PlayerTypes eFromPlayer, PlayerTypes eToPlayer, bool bTeam, /* advc.036: */ bool bUpdateAttitude, PlayerTypes eCancelPlayer) // advc.130p
```

Example 2 (overloaded signatures) (before) :

```cpp
	/*	(Had been named "addHumanMessage" in K-Mod;
		Definition moved into CvDLLInterfaceIFaceBase.cpp.) */ // </advc.127>
	void addMessage(PlayerTypes ePlayer, bool bForce, int iLength, CvWString szString,
			LPCTSTR pszSound = NULL, InterfaceMessageTypes eType = MESSAGE_TYPE_INFO,
			LPCSTR pszIcon = NULL, ColorTypes eFlashColor = NO_COLOR,
			int iFlashX = -1, int iFlashY = -1,
			bool bShowOffScreenArrows = false, bool bShowOnScreenArrows = false);
	// advc: Wrapper for passing iFlashX, iFlashY more conveniently
	void addMessage(PlayerTypes ePlayer, bool bForce, int iLength,
			CvWString szString, CvPlot const& kPlot,
			LPCTSTR pszSound = NULL, InterfaceMessageTypes eType = MESSAGE_TYPE_INFO,
			LPCSTR pszIcon = NULL, ColorTypes eFlashColor = NO_COLOR,
			bool bShowOffScreenArrows = true, bool bShowOnScreenArrows = true);
```

Example 2 (overloaded signatures) (after):

```cpp
	/*	(Had been named "addHumanMessage" in K-Mod;
		Definition moved into CvDLLInterfaceIFaceBase.cpp.) */ // </advc.127>
	void addMessage(PlayerTypes ePlayer, bool bForce, int iLength, CvWString szString, LPCTSTR pszSound = NULL, InterfaceMessageTypes eType = MESSAGE_TYPE_INFO, LPCSTR pszIcon = NULL, ColorTypes eFlashColor = NO_COLOR, int iFlashX = -1, int iFlashY = -1, bool bShowOffScreenArrows = false, bool bShowOnScreenArrows = false);
	// advc: Wrapper for passing iFlashX, iFlashY more conveniently
	void addMessage(PlayerTypes ePlayer, bool bForce, int iLength, CvWString szString, CvPlot const& kPlot, LPCTSTR pszSound = NULL, InterfaceMessageTypes eType = MESSAGE_TYPE_INFO, LPCSTR pszIcon = NULL, ColorTypes eFlashColor = NO_COLOR, bool bShowOffScreenArrows = true, bool bShowOnScreenArrows = true);
```

Example 3 (traceable hoisted comment) (before):

```cpp
bool CvUnitAI::AI_cityAttack(int iRange, int iOddsThreshold,
	// advc (comment): No caller uses eFlags anymore (not since K-Mod 1.15)
	MovementFlags eFlags, bool bFollow)
```

Example 3 (traceable hoisted comment) (after):

```cpp
// advc (comment): No caller uses eFlags anymore (not since K-Mod 1.15)
// <!-- custom: hoisted from multiline signature between `iOddsThreshold` and `eFlags` by collapse_cpp_signatures.py. (GPT-5.5 (reviewed script output)) -->
bool CvUnitAI::AI_cityAttack(int iRange, int iOddsThreshold, MovementFlags eFlags, bool bFollow)
```

#### `collapse_cpp_inline_returns.py`

Conservative header-only helper for simple inline C++ functions.

- Collapses inline functions whose body is exactly one `return ...;` statement to one physical line, including wrapped return expressions and signatures that already have `{` on the signature line.
- Joins a one-line `template<...>` prefix onto the collapsed inline function when the combined line stays below `--max-line-len`.
- Signature tail comments such as `// Exposed to Python` are preserved after the collapsed body.
- Opening-brace comments such as `{	// advc: ...` are hoisted above the collapsed function; closing-brace tail comments such as `} // </advc.opt>` are preserved after the collapsed body.
- Leading `// ...` and `/* ... */` body comments are hoisted above the collapsed function; multiline block comments are normalized to one line.
- Return-line tail comments such as `return x; // advc.opt` are hoisted above the collapsed function so the code line stays focused on the greppable function.
- Skips constructors/destructors, multi-statement bodies, mid-body comments after the return statement, multiline signatures, and lines exceeding `--max-line-len`.
- Separate from `collapse_cpp_signatures.py` because it rewrites function bodies, not just signatures.
- Always review the diff before committing; this is a grep/readability cleanup, not a formatter.

Example diagnostic run with output file and no source changes:

```bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/formatting/collapse_cpp_inline_returns.py ./CvGameCoreDLL --diff-file
```

Example apply run:

```bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/formatting/collapse_cpp_inline_returns.py ./CvGameCoreDLL --in-place
```

Reviewed passes used this to collapse:

- simple inline return helpers such as `int getGoldPerTurnByPlayer(PlayerTypes ePlayer) const { return m_aiGoldPerTurnByPlayer.get(ePlayer); } // Exposed to Python`
- wrapped-return helpers such as `template<bool bCHECK_HAS_MET> int countFreeRivals() const { return PlayerIter<FREE_MAJOR_CIV, bCHECK_HAS_MET ? KNOWN_POTENTIAL_ENEMY_OF : POTENTIAL_ENEMY_OF>::count(m_kAgentTeam.getID()); }`
- and brace-on-signature wrappers such as `CvCityAI* AI_getCapital() const { return AI_getCity(m_iCapitalCityID); }`.
- comment-bearing wrappers such as `bool AI_isAnyWaterDanger(CvPlot const& kPlot, int iRange = DANGER_RANGE) const { return (AI_getWaterDanger(kPlot, iRange, 1) >= 1); } // </advc.opt>`.

Example (before):

```cpp
	int getGoldPerTurnByPlayer(PlayerTypes ePlayer) const															// Exposed to Python
	{
		return m_aiGoldPerTurnByPlayer.get(ePlayer);
	}
```

Example (after):

```cpp
	int getGoldPerTurnByPlayer(PlayerTypes ePlayer) const { return m_aiGoldPerTurnByPlayer.get(ePlayer); } // Exposed to Python
```

#### `collapse_cpp_inline_statements.py`

Conservative header-only helper for simple inline C++ functions whose body is exactly one non-return statement.

- Complements `collapse_cpp_inline_returns.py`; use this for simple setters, wrapper calls, assignment helpers, `BOOST_STATIC_ASSERT(false);` stubs, and similar one-statement bodies.
- Hoists whole-line body comments and statement tail comments above the collapsed function, and joins one-line `template<...>` prefixes when safe.
- Skips constructors/destructors, initializer-list bodies, `return` bodies, control-flow bodies, delete/throw/SAFE_DELETE bodies, block comments, multi-statement bodies, multiline signatures, and lines exceeding `--max-line-len`.
- Always review the diff before committing; this is a grep/readability cleanup, not a formatter.

Example diagnostic run with output file and no source changes:

```bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/formatting/collapse_cpp_inline_statements.py ./CvGameCoreDLL --diff-file
```

Example apply run:

```bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/formatting/collapse_cpp_inline_statements.py ./CvGameCoreDLL --in-place
```

Example (before):

```cpp
	template<>
	void applyOp<OP_MULT>(CompactV& cvValue, CompactV cvMultiplier)
	{
		cvValue = static_cast<CompactV>(cvValue * cvMultiplier);
	}
```

Example (after):

```cpp
	template<> void applyOp<OP_MULT>(CompactV& cvValue, CompactV cvMultiplier) { cvValue = static_cast<CompactV>(cvValue * cvMultiplier); }
```

Done with the very nice help of GPT-5.5 (on Codex) thanks.

### CvMainInterface cleanup reference scripts

These were generated during a GPT-5.5-Thinking cleanup of `CvMainInterface.py` to make the file easier for grep, VS Code review, and future LLM agents.

The generated scripts were staged working scripts, not polished repo utilities. Apart from `comment_cleanup_pass_v2.py`'s typo list, nothing in them is specific to that file, and since 2026-11-10 each takes its input and output paths, so they work on any Python file, for example on `PrivateMaps/Mirror.py`:

```bash
python LLM_Helpers/formatting/singleline_pass.py PrivateMaps/Mirror.py Mirror.singleline.py
python LLM_Helpers/formatting/singleline_pass_comments.py Mirror.singleline.py Mirror.singleline2.py
python LLM_Helpers/formatting/singleline_pass3_comments_and_long.py Mirror.singleline2.py Mirror.singleline3.py
python LLM_Helpers/formatting/comment_cleanup_pass_v2.py Mirror.singleline3.py Mirror.commentcleanup.py
```

- The third and fourth passes also write a review diff beside their output, such as `Mirror.singleline3.diff`.
- Each pass verifies its own result and stops without writing when a check fails. On AdvCiv 1.14's `CvMainInterface.py`, the comment pass stops with `ERROR code tokens changed`: one of its rules would have changed code there.

#### `singleline_pass.py`

- First conservative pass.
- Collapsed uncommented multiline logical statements.
- Skipped statements containing comments.

#### `singleline_pass_comments.py`

- Second staged pass.
- Collapsed more multiline statements.
- Preserved comments by moving them above the collapsed statement instead of deleting them.

#### `singleline_pass3_comments_and_long.py`

- Third staged pass and best reference for the final single-line statement approach.
- Allowed more long-line/comment-aware collapses.
- Also handled some commented-out multiline code groups.
- This was run after earlier passes, on an already-modified file.

#### `comment_cleanup_pass_v2.py`

- Fourth staged/reference pass, focused on comments rather than statements.
- Condensed simple wrapped prose comments.
- Fixed minor comment typos and wording issues.
- Intentionally left structured notes, custom XML-style comments, and commented-out code mostly alone.
- This is separate from the single-line statement passes and should be reviewed as a comment-only cleanup.

#### Comparison with Base AdvCiv 1.12's Main Interface processed similarly

For comparison purposes, we also applied the same scripts to Base AdvCiv 1.12's main interface (as of 2026-06-10), with the help of ChatGPT-5.5.

The resulting file is stored in [CvMainInterface_1_12_singleline.py](/_1_AdvCiv-SAS/Docs/examples/source_comparison/CvMainInterface_1_12_singleline.py). Before as of now adding our copyright a few heading comments, the diff was: Line count: 7279 -> 6021, so 1258 physical lines removed.

We store an example of this as of now because this file has significantly deviated due to formatting change, because it is easier to read for agents or perhaps users too, because the file is large, and because some user seemingly mentioned the comparison is harder.

#### Notes

Important: `singleline_pass3_comments_and_long.py` should not be treated as guaranteed to include all behavior from pass 1 and pass 2 when run directly on a raw original file. It is the best reference implementation from the final single-line statement pass, not a clean all-in-one tool.

Likewise, `comment_cleanup_pass_v2.py` is a later comment-cleanup reference pass, not part of the statement-collapsing logic.

Future LLM/code agents should either:

- reuse the staged scripts only in the same order and review each diff, or
- preferably consolidate the useful logic into one or two clean repo-ready utilities, for example:

```text
collapse_multiline_python.py
condense_python_comments.py
```

A cleaned source-rewrite utility should support:

- optional `--in-place`;
- optional `--output`;
- optional `--move-comments`;
- optional `--collapse-commented-code` for statement tools;
- optional typo/comment-normalization rules for comment tools;
- line-ending preservation;
- string literal preservation;
- comment preservation;
- summary stats;
- dry-run or diff output if practical.

##### ChatGPT sandbox path note

The passes were written in ChatGPT's sandbox with hardcoded paths such as `/mnt/data/CvMainInterface.singleline2.py`. Since 2026-11-10 they take the input and output paths on the command line instead, as shown above.

##### Safety rule for source-rewrite helpers

For helpers that rewrite Python source files, especially files loaded by Civ4:

- preserve meaningful code tokens;
- preserve strings exactly;
- preserve comments or move them deliberately;
- never silently delete explanatory comments;
- do not rely on Python 3 `ast.parse` as proof of Civ4 Python 2.4 compatibility;
- review the git diff manually;
- smoke-test in game when the file is UI/runtime-sensitive.

The goal is not general Python formatting. The goal is to make large, LLM-maintained files easier to search, patch, and review.

Good target style for LLM-facing UI files:

```text
one semantic UI operation = one searchable line
manual layout decision = keep local and visible
large table/list = one item per line when that is clearer
commented-out code = preserve intent; do not auto-destroy it
```

### Markdown documentation cleanup helpers

#### `reflow_markdown_prose.py`

Conservative source-rewrite helper for active Markdown documentation.

- Inserts only source line breaks at conservative sentence boundaries on already-long prose lines; it does not rewrite words, join existing lines, or wrap to a fixed width.
- Markdown normally renders those source newlines as spaces, so they improve source diff/LLM granularity without creating a visible paragraph or list break.
- That is intentionally only the mechanical first step: for rendered readability, use a blank line for a real new paragraph/thought chunk and a real nested sub-bullet (normally two-space indentation in this repository) for a distinct child point rather than plain continuation indentation.
- Do not use trailing `\` hard breaks as a substitute for paragraph structure: if prose is a separate thought, use a blank-line paragraph; if it is still one paragraph, leave it as such.
- Skips fenced/indented code, headings, blockquotes, tables, HTML-like lines, raw logs/data rows, hard-break lines, URLs, link destinations, inline code spans, decimal/version punctuation, and common abbreviations where automatic sentence detection would be risky.
- Default threshold is 400 physical characters. The threshold only decides which long lines are candidates; split positions are still semantic sentence boundaries rather than character-count boundaries.
- `--check` checks source-line reflow locally. The automated `.github/workflows/build/documentation/markdown_prose_changes.py` check flags added/edited prose blocks of at least 400 characters with safe sentence boundaries. A split needs at least 100 characters on each side so short headings/follow-ups stay attached.
  - Soft newlines do not satisfy the block check: use a few coherent blank-line paragraphs or child bullets, keeping related short sentences together.
  - The earlier broad cleanup over-split ordinary prose. Review candidate boundaries rather than automatically making every sentence a paragraph.
- `--child-bullets` makes a long list item's later sentences child bullets two spaces under it, the visible structure the prose check asks for; plain paragraphs keep soft newlines, as their structure needs review. `--lines` limits a pass to given line numbers, such as the ones `markdown_prose_changes.py` flags.
  - Added on 2026-11-19, when 14 flagged bullets of the SASPilot docs were first split by a scratch script; review that each child still reads as part of its parent.
- Semantic visible restructuring remains a human/LLM review task. In particular, convert evidence/validation/update/part-2 material into nested sub-bullets only when it genuinely belongs to the same change; distinct changes remain peer bullets.
- Preserves the input line-ending style and is idempotent after a successful pass.
- Always review the diff before committing.

Examples:

```powershell
python LLM_Helpers\formatting\reflow_markdown_prose.py _1_AdvCiv-SAS\Docs\README_Known_Issues.md --diff
python LLM_Helpers\formatting\reflow_markdown_prose.py _1_AdvCiv-SAS\Docs\README_Known_Issues.md --in-place
python LLM_Helpers\formatting\reflow_markdown_prose.py _1_AdvCiv-SAS\Docs\README_Main_Changes_Guide.md --in-place
python LLM_Helpers\formatting\reflow_markdown_prose.py _1_AdvCiv-SAS\Docs\Modding_Resources\SASPilot_Playtests\20261119T120807.385Z_STANDARD_CONTINENTS_GRACE.md --child-bullets --lines 67,73 --diff
```

## `game_runs/`

### Unattended game runs

These helpers let an agent run Civ4 itself: load a save or start a new game, autoplay, look at the window and exit, with no clicks from the user. The [Game Runs Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Game_Runs.md) explains how each step works, what was tested and what did not work.

#### `run_autoplay.py`

- Launches Civ4 into a save (`/FXSLOAD=`) or a new game (`--new-game`, through `QuickStart`), runs AI Auto Play for `--turns`, reports how the run ended, closes Civ4 and writes a run summary.
- A run from a save loads it in the one open AdvCiv-SAS client whose SASPilot answers, through SASPilot's `menu` and `autoplay`, rather than close it and launch a new one; that client stays open after the run, and the summary says `"reusedClient": true`.
  - Why: each run used to close or refuse an open client and launch its own, about a minute of start-up each time; the user asked on 2026-12-01 why an agent had closed its test client just to start the next run ("isn't it wasteful?"). SASPilot's `start --save` had loaded in place since 2026-11-28.
  - A new game, `--debug-mode` or `--relaunch` still launch, closing an open AdvCiv-SAS client first; `--multiple` launches beside other clients and leaves them alone; a client of another mod, or one whose mod its command line does not name, still stops the run.
  - The clients it launches turn SASPilot on through the per-run INI, without holding popups (`HoldPopups = 0`), so the next run can reuse them; a reused client's held popups go back to the game for the run. `--no-saspilot` writes `On = 0`, which wins over `SAS_PILOT_ON`, and never reuses, as [`run_before_after.py`](#run_before_afterpy) needs for both legs.
  - A client with SASPilot that does not answer, such as mid-turn, stops the run rather than be closed; `--relaunch` closes it.
  - The `[SASAutoplay]` request in that INI acts on a fresh launch only; a reused client gets the request through SASPilot's `autoplay` command.
  - A client already autoplaying, or one that refuses the load, such as on an open diplomacy screen, stops the run and is left as it was; only one that dies while loading in place (KI#1084) is replaced by a fresh launch.
  - The report's `gameRecord` and `newSaves` name only files that did not exist when the run began, as a reused client writes a new SGR log for each load under the same process ID.
- The client's [SASPilotConsole](/SASPilot/README.md) opens beside it and shows the run's start (save, turns, run ID) and outcome, which the runner writes to the client's SASPilot command log; a reused client keeps its console from one run to the next.
  - Why: the runner sent no SASPilot command of its own, so no console showed beside the game it autoplayed, and the user, watching, asked for one (2026-12-01).
  - `--no-console` leaves it closed, as does `SAS_PILOT_CONSOLE_ON = 0` in [SASSessionTunables.py](/Assets/Python/SASSessionTunables.py); a `--no-saspilot` run opens none.
  - The game window and its console are laid out by `SASPilotClient.settle_client_windows`, which SASPilot's `start` uses too: it waits for the game's window, fits it (borderless at its monitor's size, KI#7), then opens the console beside it. The first version opened the console before a fresh client had a window, so neither was placed as usual.
  - A new console prints only lines written after it starts, so the runner waits up to 10 s for it before writing the start row: the first version wrote it first, and the console showed the outcome alone.
- The request reaches the game through an `[SASAutoplay]` section in a per-run `ini=` file, read by [SASAutoplayRequest.py](/Assets/Python/SASAutoplayRequest.py).
- Needs `SAS_RUNTIME_STATUS_ON=1`: completion comes from the process's own `SASRuntimeHistory_<processStartUtc>_<pid>.jsonl`.
- Outcomes: `COMPLETED`, `REQUEST_FAILED`, `ENDED_EARLY`, `NOT_STARTED`, `STALLED`, `FAILURE_DIALOG`, `EXITED`, `TIMED_OUT`. The exit code is 0 only for `COMPLETED`.
- Options:
  - `--debug-mode` turns on Debug Mode, which seems to change the game ([KI#1080](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1080)).
  - Civ4 stays open after the run, to look at; `--close` closes it, as chained legs need; `--multiple` allows other clients and passes Civ4's `multiple` argument.
  - `--map`, `--world-size`, `--speed`, `--handicap`, `--era`, `--climate`, `--sea-level`, `--fixed-seeds` and `--leaders` set up a new game.
  - `--option GAMEOPTION_...` turns on game options for it, and `--advanced-start-points N` gives every civ player N Advanced Start points at game start, which QuickStart otherwise leaves at 0.
    - The AI civs spend theirs on their first turn. The active player's Advanced Start panel stays open during autoplay while the turns go on; clicking Begin! spends that player's points too.
- Writes `SASAutoplay_<run id>.json` to `Logs/` under the Civ4 user folder. Optional final images share `Downloads/AdvCiv-SAS_LLM/autoplay_screenshots/` and use capture UTC and the Civ4 PID in their names. Override the report directory with `--output-root` or the image directory with `--screenshot-root`. Use `--no-screenshot` to skip capture.

```bash
python LLM_Helpers/game_runs/run_autoplay.py "C:/path/to/save.CivBeyondSwordSave" --turns 100
python LLM_Helpers/game_runs/run_autoplay.py --new-game --map Pangaea --world-size WORLDSIZE_STANDARD --era ERA_ANCIENT --fixed-seeds --leaders "LEADER_ALEXANDER,-,LEADER_MANSA_MUSA" --turns 60
```

#### `run_before_after.py`

Autoplays the same saves twice, with the DLL built from a base commit's files and with the one built from the working files, then compares each pair with [`compare_sasgamerecord_runs.py`](#compare_sasgamerecord_runspy): log size, rows per record type, autoplay time and history.

```bash
python LLM_Helpers/game_runs/run_before_after.py --leg "C:/path/to/save.CivBeyondSwordSave" 100
python LLM_Helpers/game_runs/run_before_after.py --base HEAD~1 --leg "C:/path/T200.CivBeyondSwordSave" 101 --leg "C:/path/T301.CivBeyondSwordSave" 200
```

- Why a script: the SGR revision 219 test (2026-11-29) did these steps by hand, swapping the changed source to HEAD's, building, running, then copying the kept source and DLL back. That last step was easy to forget and would leave the tree quietly on the old code.
  - The script backs the working files and installed DLL up to `Downloads/AdvCiv-SAS_diff_backups/before_after_<time>/` first and puts them back whatever fails.
    - It puts back each file on its own; one it cannot copy is named in a `COULD NOT PUT BACK` line, to copy by hand from that folder, and the run stops before the second build.
    - Before touching anything it checks the saves and turns, that no Civ4 runs, and that every base file reads; a file is removed for the base run only when the base commit lacks it.
- Each leg's report must end `COMPLETED` or `ENDED_EARLY`, with Civ4 closed and an SGR log, or the script stops rather than build or play beside a failed client.
  - While the base run plays, the changed files hold the base's code, so VS Code and `git diff` show the change as undone until the script puts them back; the user saw it so on the first test (2026-11-29).
- The files taken from base are those under `--scope` (default `CvGameCoreDLL`) that differ from `--base` (default `HEAD`; `HEAD~1` for a change already committed), untracked ones included; `--dry-run` lists them.
  - `Assets` is left out by default, as the working XML and Python hold the development values the runs need, such as SGR's level.
- The base runs first, so the tree ends on the DLL built from the working files, with its PDB in `temp_files`.
- A leg that wins before its turns still counts: its report says `ENDED_EARLY`, and the comparison runs on it.

#### `civ4_ui_map.json`, `capture_dropdowns.py` and `set_dropdown.py`

- [`civ4_ui_map.json`](/LLM_Helpers/game_runs/ui_maps/civ4_ui_map.json) maps Civ4's screens outside a game, explored on 2026-11-11 at 1920x1080 windowed: the main menu and every branch below it, 23 screens and 90 controls. Each control has its position, the screen it leads to and a note, so `desktop_windows.py click --point single_player.load_game` reaches a screen by name.
  - Controls with real effects, such as starting a game, switching mod, going online or closing Civ4, are marked "not clicked" and were left alone.
  - The Custom Game screen also lists all 11 dropdowns with their items, the 27 options and 6 victories, and examples of the extra settings 13 map scripts add below Speed.
- `capture_dropdowns.py` opens each dropdown of a screen, captures its list page by page while scrolling, and closes it unchanged, checking the header's text stayed the same. Its pictures are for reading the items.
- `set_dropdown.py SCREEN... DROPDOWN ITEM` chooses an item by name, such as `map Pangaea`, from the recorded list and layout.
  - A dropdown opens scrolled to its current item, which made the first version pick Shuffle instead of SAS_Longworld; it now scrolls the list fully up before counting pages.
- Custom Game settings are remembered for the user's next game, so note them before changing any and set them back afterwards, as on 2026-11-11.

```bash
python LLM_Helpers/game_runs/check_points.py --pid 21184 main_menu.single_player single_player.custom_game
python LLM_Helpers/game_runs/set_dropdown.py --pid 21184 map Pangaea
python LLM_Helpers/game_runs/capture_dropdowns.py --pid 21184 --only size era --out lists
```

- Added with help of Claude Code Opus 5.5.

#### `hover_tooltips.py`, `export_pedia_concepts.py` and `export_bug_options.py`

- `hover_tooltips.py` hovers a list of `LABEL=X,Y` points and lays the area around each, or a fixed `--area`, out on sheets, so many unlabelled buttons can be named from their help text in a few reads.
  - On Civ4's main screen help text shows only while Civ4 is in front, at the bottom left, so use `--front --area 0 420 960 960`; on the city screen it shows beside the pointer, so leave out `--area`.
  - It named the main screen's and city screen's controls in `civ4_ui_map.json` on 2026-11-11.
- `export_pedia_concepts.py` writes the Sevopedia's Mods Info, Hints and Shortcuts pages as plain text to [`ui_maps/sevopedia_concepts.txt`](/LLM_Helpers/game_runs/ui_maps/sevopedia_concepts.txt), resolving each page's text key from the base game's and the mod's English text.
  - Mods Info holds the legends of many SAS screens, such as the Domestic and Military advisors, the Hall of Fame and the Score tab.
- `export_bug_options.py` writes every field of the BUG menu, tab by tab, to [`ui_maps/bug_options.txt`](/LLM_Helpers/game_runs/ui_maps/bug_options.txt): its label, its configured default, and the settings file, section and key that store it.
  - It reads the mod rather than screenshots: the BUG tab files in `Assets/Python/BUG/Tabs` name each field and `Assets/Config` defines it. It follows only the panels a tab actually builds, since AdvCiv left some disabled panels' code in place.
  - Use `--include-saved-values` to compare with the values saved in `My Games/beyond the sword/AdvCiv-SAS/Settings`. That report goes to the Git-ignored `LLM_Helpers/outputs/bug_options_local.txt` by default.
  - On 2026-11-11 it listed 309 fields in 12 tabs, and showed that the turns on city bars are not a BUG setting: they are "Numbers on City Bar" on the Options screen's Graphics tab.
- `ui_maps/make_civ4_ui_map.py` writes `civ4_ui_map.json`: edit a screen there and rerun, never the JSON itself.
  - It derives the Simple Game map list from the map scripts, so a script added, removed or hidden changes the rows by itself. CI's [`ui_map_sync.py`](/.github/workflows/README.md#buildrepositoryui_map_syncpy) fails until the JSON is regenerated, and the generator stops if more scripts are shown than the 38 rows that fit at 1920 x 1080.
  - On 2026-11-12 the setup-screen and WorldBuilder updates went straight into the JSON, so GPT-6.1-Sol's review found that a rerun would drop them; the generator now holds them and reproduces the JSON. It also reads every shortcut from the Sevopedia's Shortcuts text, so the map's `shortcuts` stay current.

```bash
python LLM_Helpers/game_runs/hover_tooltips.py --pid 12224 --front --area 0 420 960 960 --out tips gold=1755,52 f1=1650,79
python LLM_Helpers/game_runs/export_pedia_concepts.py
python LLM_Helpers/game_runs/export_bug_options.py
python LLM_Helpers/game_runs/ui_maps/make_civ4_ui_map.py
```

- Added with help of Claude Code Opus 5.5.

#### `check_points.py`

- Clicks named Civ4 points from [`civ4_points.json`](/LLM_Helpers/game_runs/ui_maps/civ4_points.json) in the order given and reports how much of the window changed after each, so a point list can be re-checked after a resolution or UI change. `--pictures DIR` keeps a small picture after each click.
- Waits until the user has been idle before each click. Windows reports the time since the last keyboard or mouse input, but simulated clicks and keys count as input too, so the wait only guards the moment before each click.
- On 2026-11-11 it checked the Sevopedia's bottom bar: Legend changed 28% of the window, opening the abbreviations page, CLEAR, BACK and NEXT changed nothing there, and EXIT changed 93%, returning to the main menu.

```bash
python LLM_Helpers/game_runs/check_points.py --pid 21184 pedia_legend pedia_back pedia_exit --pictures checks
```

- Added with help of Claude Code Opus 5.5.

#### `run_steps.py`

- Runs a sequence of steps on a window, such as `click:X,Y`, `click:X,Y,ctrl` or `,double`, `key:f1`, `hover:X,Y`, `type:20`, `scroll:X,Y,-3` and `wait:2`, captures the window after each and lays the captures out on one labelled sheet, so the whole sequence is checked in one image read.
- It validates step syntax before starting and waits until the user has been idle before every step. Run it from a known screen and check individual steps when a popup or unexpected screen could redirect the next click.
  - During the 2026-11-11/12 mapping the agent kept writing this loop inline, and one batch that waited only at its start sent its later clicks to the main map while the user moved the mouse.
- `--crop` and `--scale` shrink the captures; use `--park X Y` to move the pointer away from controls before capturing clicks, keys, typing or scrolling. A hover capture keeps its pointer in place. The requested sheet is the only output file.

```bash
python LLM_Helpers/game_runs/run_steps.py --pid 20608 --out steps.png --crop 0 38 850 635 --columns 3 --scale 0.5 click:945,710 click:60,525 type:war key:down hover:156,122 wait:0.1
```

- In GPT-6.1-Sol's live check on 2026-11-12, this sequence opened Sevopedia from the main menu, filtered Units, selected the War Chariot and captured its tooltip. Replace the example PID with the target client's PID. The runner was added by Claude Code Opus 5.5.

#### `doc_screenshots.py`

- Taking the docs' screenshots by hand is preferred for now: choosing the save and the moment is what shows UI faults (the user, 2026-11-21). The list keeps the preferred saves and views, and the runner is for bulk refreshes when a change touches many shots, such as the commerce sliders' background.
- Retakes the docs' screenshots listed in [`doc_screenshots.json`](/LLM_Helpers/game_runs/doc_screenshots.json): one Civ4 client per save role, each screen opened and each tab pressed by name through SASPilot, then Civ4's own Print Screen through `SASPilotClient.py shot`, written over the image in `_1_AdvCiv-SAS/Images`. Review the result with `git diff` before staging.
  - Each list entry names its image, save role, screen, the tabs or buttons to press, an optional point to hover in the 1920 x 1080 game area (the real pointer goes there, so the game draws the tooltip, as the Relations tab's attitude breakdown needs) and presses that undo a toggle afterwards.
  - The save roles (`t201`, `t301`, `sas48`) name local saves with a note on how to make a new one, as saves break across commits.
- `--list` prints the list and what it does not cover yet; `--only '*military*'` and `--save t201` narrow it; `--dry-run` says what it would take.
- `--reuse` uses the open client instead of launching Civ4 again, and `--background` draws the window itself, without its focus or the pointer, so you can keep working meanwhile; a shot with a hover, or taken while the pointer is over the game, still waits for a pause.
- A shot can also ask for a resolution, the commerce sliders' and scoreboard's background style (`sliders`, `scoreboard`), Python settings (`session`) and a scrolled list (`wheel`), as the Technology Advisor's do (2026-12-03). The client stays open at the end.
- Before each shot it waits until nobody has used the keyboard or mouse for 2 seconds, brings the window forward, places the pointer, then checks that the pointer stayed and that only that screen is open, without a city screen; otherwise it takes the shot again.
  - Written on 2026-11-21 by Claude Code Opus 5.5, after the user moving the mouse during the first run clicked a city open and two shots showed its city screen.
  - The first check also failed every time on its own: `shot`'s Print Screen brought the window forward by clicking its title bar, which moved the pointer, so the window is now brought forward before the pointer is placed.
- The method, and why Civ4's own JPG rather than `desktop_windows.py screenshot`, are in the [SASPilot Guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#screenshots-for-the-docs).

#### `capture_diplomacy.py`

Meets leaders one after another, opens each one's trade screen, saves a screenshot of each, and stacks the header of each in `strips.png`.

```powershell
python LLM_Helpers/game_runs/capture_diplomacy.py 17 8 1 --save SAS_UITEST_T403_DIPLO --out "$env:TEMP/diplo"
```

- `--save` starts Civ4 first, since a fault can show only right after a load; `--pid` uses a running client. `--strip` picks another part of the screenshots for `strips.png`.
- `--eras` captures each leader in every era, set one by one in the running game, to see the [era backgrounds](#make_era_backgroundspy) without a restart; `--backgrounds` captures each background that changed since its last screenshot, and writes the [page showing them all](/_1_AdvCiv-SAS/Docs/README_Diplomacy_Backgrounds.md).
- Written on 2026-12-03 for the diplomacy screen's header, where one leader's text doubled only when met third; see [KI#1082.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.3).
- Added with help of Claude code Opus 5.5.

#### `capture_screens.py`

- Launches Civ4 into a mod itself, runs `point:SCREEN.CONTROL`, `click:X,Y`, `hover:X,Y`, `key:NAME` (such as `ctrl+w`), `shot:NAME` and `wait:SECONDS` steps, saves each `shot` as a full-size PNG, then closes its own client.
  - Its settings go into a per-run copy of `CivilizationIV.ini`, passed with `ini=` as `run_autoplay.py` does, so the user's INI is never written.
  - Use it where `run_steps.py`'s one sheet is too small to read positions, or where the game must start at another resolution.
- `--size 2560x1380` and `--fullscreen` change that per-run copy only; `--multiple` starts an extra client beside one already running, such as the user's; `--maximize 1` fits the window to a monitor's work area first, so a window as large as a 4K screen clears the taskbar. Named points are measured at 1920x1080, so at another size click by `click:X,Y` read off a screenshot.
- `--pid` drives a client that is already running instead, such as the user's idle window, which the user allows (see AGENTS.md); it leaves that window open.
- It waits until the user has been idle before each click, acts only on its own process or the one given by `--pid`, and stops that process if it ignores the close request, as a fullscreen client did.
- Written on 2026-11-12 by Claude Code Opus 5.5 from the one-off scripts of the setup-screen tests ([KI#1082](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082)), which each redid the same launch, INI and cleanup steps.
  - That day it checked the new Simple Game points: Pangaea's Solid shoreline, the Zulu civilization and Marathon speed each landed, and it caught Deity and Deity+ sharing one point name.
- `--keep-open` leaves a successful run's client open for more steps with `--pid`, such as at 1440p and 4K, where the named points do not fit and each step's positions are read off its screenshot; a failed run is still closed.

```bash
python LLM_Helpers/game_runs/capture_screens.py --out captures point:main_menu.single_player point:single_player.simple_game point:simple_game_1_map.map_pangaea shot:maps
python LLM_Helpers/game_runs/capture_screens.py --out captures --size 3840x2060 --maximize 1 shot:menu_4k click:1922,1065 shot:single_player_4k
```

#### `map_preview_dds.py`

- Makes the World Picker preview `Assets/Art/AdvCiv_SAS/Maps/<Script>/FLAT_<Script>.dds` that Simple Game shows for a map script, and adds the script's `WorldPickerInfo` entry when it has none. It replaces the earlier hand-made method in Paint.NET; the root README's [New .dds for mapscripts in Simple Game](/README.md#new-dds-for-mapscripts-in-simple-game) shows the first batch of variants.
  - It starts its own QuickStart game on the script through a per-run INI without an autoplay request, so the game waits at turn 0 and no city marks the minimap, then turns on Debug Mode with Ctrl+Z to reveal the map.
  - It clicks the minimap at three places to move the camera and takes a volley of three captures at each, since the selected unit's minimap dot blinks (the user's suggestion); the per-pixel median of the nine drops the camera frame and that dot, and remaining white unit dots take their neighbourhood's median.
  - The minimap letterboxes maps of another shape, with a thin panel edge at its left, so the map is cut to the widest run of map columns and rows; the plot grid from this client's SASGameRecord (`map=WxH`), when recorded, sets the shape.
    - The result sits in a 250 x 154 box centred in 336 x 256 with transparent bands, like the hand-made previews, and Pillow saves it straight to DXT1 `.dds` (`image.save(path, "DDS", pixel_format="DXT1")`), the format the hand-made previews use, without the mipmaps they carry.
  - `--variants N` makes N previews from N generated maps with a numbered sheet to compare them; `--pick K` then installs variant K without starting Civ4. `--list-missing` lists the shown scripts with no World Picker entry, which display the dark default globe; `--missing` makes all of them.
  - `--pick` adds the World Picker entry, or updates an existing one, with a comment saying the preview was made by this script and which variant was chosen; [`map_previews.py`](/.github/workflows/README.md#buildassetsmap_previewspy) in CI fails while a shown script still has none.
  - `--chooser` names who chose it: the user by default, or an agent such as `"Claude code Opus 5.5"`.
  - Updating an existing entry replaces its comment and points it at the standard `FLAT_<Script>.dds`; an old file with another name, such as Equal_Islands' `_SAS48` one, goes to the Recycle Bin.
  - Besides named scripts, `--all` covers every shown script whose preview is SAS's or missing, leaving RandomScriptMap and BtS's own previews such as Pangaea's, and `--handmade` the previews still marked as made by hand. On 2026-11-12 the 18 hand-made ones were redone for one consistent format, at Standard size except Equal_Islands at SAS48, like the user's original.
  - `--reason` keeps why that variant was chosen in the same comment. The user's reasons for the first batch (2026-11-12), such as Rainforest 2 for "shows the densest green at a glance" or Mixed_Continents 2 for looking "more continental than 3, which is archipelago-like", are examples of taste, not rules.
    - An agent choosing a preview itself should pick the variant that best shows what the script makes and how it differs from similar scripts, and adjust as it sees fit.
  - Installing refuses while any Civ4 runs, since it edits game XML and art, and checks the new XML before writing the `.dds`, so a rejected entry changes neither file. A single run with `--keep-open` therefore needs `--no-dds`, or `--variants` and a later `--pick`.
- Written on 2026-11-12. Arboria's preview, its first, showed in Simple Game like the hand-made Boreal one, though Pillow writes no mipmaps.

```bash
python LLM_Helpers/game_runs/map_preview_dds.py --list-missing
python LLM_Helpers/game_runs/map_preview_dds.py Fractal --variants 3
python LLM_Helpers/game_runs/map_preview_dds.py Fractal --pick 2
python LLM_Helpers/game_runs/map_preview_dds.py --handmade --variants 3
python LLM_Helpers/game_runs/map_preview_dds.py Wheel --pick 2 --chooser "Claude code Opus 5.5" --reason "the most distinct spokes"
```

#### `merged_screenshots.py`

Takes a whole scrolling page of a running game as one image, over its copy in the docs: the tech tree, or the Sevopedia's unit or promotion tree.

- For the tech tree, start a new game first, so nothing is known yet: `python SASPilot/SASPilotClient.py start --map Pangaea --resolution 1920 1080`, then `python LLM_Helpers/game_runs/merged_screenshots.py tech units promotions --pid <pid> --no-techs`.
- It drags the page's scrollbar with the real mouse, so leave it alone for about 20 seconds per page.
- It finds how far each part moved by comparing it with the one before. Two lessons: a drag that starts where the last one ended moves nothing, so the pointer leaves the handle in between; and an image cut to 256 colors loses the lines' colors.

#### `simple_game_scripts.py`

- `shown_scripts` lists the map scripts Simple Game shows, those whose `isAdvancedMap` returns `0` or `False`, ignoring comments; `DEFAULT_GLOBE_ON_PURPOSE` names the shown scripts that keep the default globe, with the reason.
- `map_preview_dds.py`, `ui_maps/make_civ4_ui_map.py` and the CI check [`map_previews.py`](/.github/workflows/README.md#buildassetsmap_previewspy) all use it, so they cannot disagree.
  - It sits here rather than in the CI check, where it began, because GitHub ZIP downloads leave out `.github/` but keep `LLM_Helpers/`: loading it from `.github/` made both helpers fail at startup from a ZIP, as Codex found on 2026-11-12. See [KI#1082](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082).

#### `start_game.py`

- Starts a QuickStart game at turn 0 with `--map`, `--world-size` and any `--option GAMEOPTION_...`, through a per-run copy of `CivilizationIV.ini` with no autoplay request, and leaves it open for the other tools to drive with `--pid`. The user's INI and Custom Game choices are not changed.
  - The INI's `GameOptions` is one digit per option in `CIV4GameOptionInfos.xml` order, so `GAMEOPTION_ADVANCED_START`, the first, is its first digit.
  - It waits until the window is full size and two captures 3 s apart barely differ, and `--debug-mode` then presses Ctrl+Z to reveal the map.
- Written on 2026-11-12 to map WorldBuilder on a 48-player SAS48 map and the Advanced Start screen.
  - `--option GAMEOPTION_ADVANCED_START` starts Advanced Start with 0 points, since QuickStart skips the setup's Advanced Start Base Points; go through Custom Game for points, as the UI map's `advanced_start` screen describes.
- `--era ERA_INDUSTRIAL` sets the start era, as the INI's QuickStart `Era` key does; added on 2026-11-19 for a later-era sample, as older late-game saves no longer loaded. For a developed late game, `run_autoplay.py --era` with Advanced Start gives every civ its points and plays the turns.
- `--size 1920x1080` starts at that resolution through the run's INI copy, as `map_preview_dds.py` does; added on 2026-11-24 to compare a game started at a resolution with one switched to it in game ([KI#123.4](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-123.4)). A resolution chosen in game is saved in the profile, so the next run without `--size` opens at it.
  - `--load` takes `--size` too, through its own per-run INI, since later the same day a late-game save was needed at both sizes: a turn-0 game hides the commerce sliders and has a narrow scoreboard.
  - With `--debug-mode`, a popup open on load, such as an AI's diplomacy offer, can take the Ctrl+Z, so check that the map is revealed; on 2026-11-24 one did, and three captures meant for debug mode were not.

- A client hung at exit ([KI#1102](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1102)) blocks a new client, by Civ4's single-instance check as inferred, so one used to quit at once ("Civ4 exited while loading"); since 2026-11-26 the script ends such a client with `desktop_windows.terminate_process()` first, and starts beside one that survives with Civ4's `multiple` argument.

- `--load SAVE` loads a save into AdvCiv-SAS instead and leaves it open with no autoplay, so a fix can be checked on the position a bug was seen in; `run_autoplay.py --turns 1` would play that turn first. `--debug-mode` still applies.
  - Added on 2026-11-22 to check [KI#11.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-11.3) on the user's turn-22 save, after a hand-typed launch through `python -c` in Bash lost the backslash of `mod=\AdvCiv-SAS`; the helper builds the arguments in Python.

```bash
python LLM_Helpers/game_runs/start_game.py --load "C:/Users/PC/Documents/My Games/beyond the sword/Saves/single/Agent BC-9500_moved_to_sheep_plains_2.CivBeyondSwordSave" --debug-mode
python LLM_Helpers/game_runs/start_game.py --map Pangaea --world-size WORLDSIZE_SAS48 --debug-mode
python LLM_Helpers/game_runs/start_game.py --option GAMEOPTION_ADVANCED_START
```

#### `map_sevopedia.py`

- Clicks each Sevopedia category in a running Civ4 and records where its page's panels and EXPAND buttons are, in [`civ4_sevopedia_map.json`](/LLM_Helpers/game_runs/ui_maps/civ4_sevopedia_map.json), so an agent can click into a page without first reading a full screenshot.
  - Panels are found by their greyish-purple fill against the brownish parchment, and EXPAND buttons by matching [`civ4_expand_button.png`](/_1_AdvCiv-SAS/Images/sevopedia/civ4_expand_button.png), kept in `_1_AdvCiv-SAS/Images/sevopedia/` with the Sevopedia screenshots. A panel mostly covered by pictures can be missed.
  - `--overlays DIR` saves each page with its found boxes numbered, to check the result; `--categories` limits the run.
- It waits until the user has been idle before each click: on its first run the user's typing landed in the Sevopedia's search box once a click had brought Civ4 forward, and emptied the entry list.
- The map also describes the page kinds and what EXPAND does, and names the unit page's panels as an example. Rerun it after a resolution or Sevopedia code change.
- In a game, SASPilot's `uiopen pedia` and `uipress` reach the same entries and EXPAND buttons by name, with no coordinates, since 2026-11-20; see [Screens and buttons by name](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#screens-and-buttons-by-name-saspilotui). The map stays for the Sevopedia opened from the main menu, where SASPilot does not run.
- Each box or button is written on one line, such as `[377, 107, 1130, 290]`: plain indented JSON put every number on its own line, which made the file 1,492 lines long and hard to scan. On Codex's suggestion (2026-11-11) the writer keeps number lists together, and the file shrank to 476 lines with the same parsed data.

```bash
python LLM_Helpers/game_runs/map_sevopedia.py --pid 21184 --overlays overlays
```

- Added with help of Claude Code Opus 5.5.

#### `pedia_page_shots.py`

- `capture DIR` opens Sevopedia pages in a running game through SASPilot and saves, for each, a PNG of the game area and its widgets as `uiwidgets` and `uiitems` record them; `compare BEFORE AFTER` reports, page by page, the widgets gone or added and the 40 px cells whose pixels changed.
  - Written on 2026-12-05 to check the move of about 33 hand-written icon panels onto `place_icon_panel` (KI#327.2), page by page, which a screenshot by eye could not.
  - Widgets are compared by their method, area, text, widget type, data and multi-list buttons, and their parent's, without their names: those come from a running counter and shift when a helper creates its widgets in another order.
  - Pixels are reported, not failed on: two captures of the same code differed only in the Zulu Impi's animated model, 10 cells of its page, so a change outside such a graphic is the one to look at.
- Its default items cover each page that draws icon panels; `--items` names others. The game must be in progress, as SASPilot reads screens only in a game.
- Capture both sets with the same unit selected, or none: BtS's promotion help leaves out promotions the selected unit cannot take, so a Medic 2 page showed "Required for Medic 3" in one client and not in another.
- Capture the "before" set before editing: the pages' Python files are under `Assets`, so Civ4 must be closed to change them, and restarted for the "after" set.

```bash
python LLM_Helpers/game_runs/pedia_page_shots.py capture C:/Users/PC/Downloads/AdvCiv-SAS_LLM/pedia_refactor/before
python LLM_Helpers/game_runs/pedia_page_shots.py compare C:/Users/PC/Downloads/AdvCiv-SAS_LLM/pedia_refactor/before C:/Users/PC/Downloads/AdvCiv-SAS_LLM/pedia_refactor/after
```

- Added with help of Claude Code Opus 5.5.

#### `walk_menu_screens.py`

- Walks a running client's main menu with SASPilot's `menugo` to each screen named and back, printing the vtable of the screen object the EXE shows there, to fill [`civ4_menu_screens.json`](/LLM_Helpers/game_runs/ui_maps/civ4_menu_screens.json) for a new EXE build or a new screen; SASPilot reads that table to know which menu screen shows ([The screen shown](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#the-screen-shown)).
  - `--build gog` reads the screen global the table has for that build; `--screen-global 0x...` takes one for a build it does not have yet, found as the [EXE patches guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_EXE_Patches.md#main-menu-screens-in-memory) describes.
  - The first table, for the GOG and Steam EXEs on 2026-12-02, was walked with a scratchpad version of it.
  - `--clicks X,Y ...` with `--from SCREEN` posts window clicks in order instead and prints the vtable after each, for screens `menugo` cannot reach alone, such as a scenario's steps after a list entry is picked. Added the same day, when those steps turned out to depend on the route and on the file picked; the walk starts only on the screen `--from` names, as a click counted from the wrong screen once pressed Unload Mod.

```bash
python LLM_Helpers/game_runs/walk_menu_screens.py --pid 27120 --build gog single_player custom_game simple_game_6_handicap_speed
python LLM_Helpers/game_runs/walk_menu_screens.py --pid 27120 --build gog --from single_player --clicks 965,710 290,436 1855,1095 1855,1095
```

## `housekeeping/`

### Folder upkeep

Keeps folders that agents and the user list often small, as the [Computer upkeep guide](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_Computer_Upkeep.md) explains.

#### `archive_old_files.py`

Keeps a folder's newest entries, 1,000 by default, and moves the rest into one `old_<UTC time>` subfolder. It previews unless `--apply` is given, refuses to move `ScreenShots` or `Logs` while Civ4 runs, and never moves earlier `old*` archives again. `screenshots`, `logs` and `autoplay-screenshots` name the usual folders; any other path works too.

```bash
python LLM_Helpers/housekeeping/archive_old_files.py logs --apply
python LLM_Helpers/housekeeping/archive_old_files.py --all --apply
```

- `--all` checks every known folder; `run_autoplay.py` calls the same check at the end of each run, so the folders it fills stay under about 1,000 entries without anyone remembering.
- `--dumps` lists Civ4 crash dumps in `Temp` and `Downloads/AdvCiv-SAS_LLM/crash_dumps/` with their size and age, as dumps clutter by size rather than count; it deletes nothing. `run_autoplay.py` runs it quietly after each run, so it prints only past 5 GB in all or for a `Temp` copy over a week old. On 2026-11-18 it listed 3 kept dumps, 2.74 GB.

#### `unzip_flat.py`

Writes a ZIP's files under their own names into one short folder, leaving out its folders.

- Why: a Known Issue's Drive folder downloads as a ZIP whose inner folder carries the KI's whole title, KI#11's 268 characters, so in `Downloads` its paths pass Windows' 260-character limit and 7-Zip could not extract them (the user, 2026-11-23).
- It writes nothing when two files share a name, compared as Windows does, ignoring case, when a name is one Windows reserves, such as `NUL.txt`, or when one is already in the folder, and it creates each file exclusively.

- Codex's review (GPT-6.2-Sol) extracted `a/Shot.JPG` and `b/shot.jpg` from a test ZIP: the first version let the second overwrite the first, as Windows ignores case.

```bash
python LLM_Helpers/housekeeping/unzip_flat.py "C:/Users/PC/Downloads/drive-download-20261122T134656Z-1-001.zip" --out "C:/Users/PC/Downloads/ki11"
```

- Tried on KI#11's folder ZIP: its six screenshots came out byte for byte the user's copies.
- Added with help of Claude Code Opus 5.5.

### Screenshot privacy

#### `redact_image.py`

Covers rectangles of an image with the colour around each one, so details the user would rather not publish disappear without leaving a black bar. Repeat `--box LEFT TOP RIGHT BOTTOM` for several; `--out` writes a copy instead of overwriting, which is handy to check the result first, and `--colour` sets a fixed fill.

- Written on 2026-11-11 after the Volume Mixer screenshot named the user's monitor brand and model in its title and device label. Look over a new screenshot for such details, such as account names, device names or personal paths, before adding it to the repo.

```bash
python LLM_Helpers/housekeeping/redact_image.py shot.PNG --box 183 8 590 40 --box 55 165 160 222
```

- Added with help of Claude Code Opus 5.5.

### Python upkeep

#### `python_versions.py`

Reports which Pythons are installed and which one `py` and `python` each start, the newest release on python.org and of each installed series, and whether every package the helpers import has a ready-built package for the newest Python. It reads python.org's and PyPI's public lists and changes nothing.

```bash
python LLM_Helpers/housekeeping/python_versions.py
```

- On 2026-11-18, right after the move to one Python ([One Python for the helpers](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#one-python-for-the-helpers)), it reported 3.14.10, the newest 3.14, and Python 3.15 waiting on PyYAML alone.
- "Ready" means pip needs no compiler: a Windows wheel for that CPython, or a pure-Python or abi3 one. When it reports every package ready, the move to the next Python is a new install plus `python -m pip install` of the listed packages, then a rerun of the helpers that use them.
- `REQUIRED` in the script lists those packages; add one there when a helper starts importing it.
- Added with help of Claude Code Opus 5.5 + GPT-6.1-Sol.

## `lib/`

### Shared code

Code that several helpers and shipped tools import, kept out of `.github/` because downloads leave that folder out; CI imports it from here too.

#### `civ4_paths.py`

Holds where the Civ4 install and its user folder are, for every script that needs them: the Steam and GOG installs' folders, the install the tools use (`SAS_CIV4_DIR` if set, else the one whose `Mods` folder holds the repository, else GOG's), and `My Games\beyond the sword` with its `Logs` folder.

- Before 2026-12-02 each script worked these out itself, in five ways for the install and eight spellings of the user folder, so moving the mod from Steam to GOG would have meant finding each one; a later move needs no script change.
- [`repository_hygiene.py`](/.github/workflows/README.md#buildhygienerepository_hygienepy) keeps Steam's folder for its path-length check, as the longer of the two standard install paths.
- In `.github/workflows/lib/` for its first hours on 2026-12-02, where downloads, which leave `.github` out, would have left 14 shipped tools failing at start, `SASPilotClient.py` and `desktop_windows.py` among them; [`shipped_checkout_imports.py`](/.github/workflows/README.md#buildrepositoryshipped_checkout_importspy) now catches that.

#### `era_backgrounds.py`

Lists the diplomacy screen's era backgrounds and writes the theme file that gives them to the game, for [`make_era_backgrounds.py`](#make_era_backgroundspy) and its [CI check](/.github/workflows/README.md#buildassetsdiplo_era_backgroundspy).

#### `prerequisites.py`

Lists what SASPilot and the tools around it use beyond Python 3, such as `orjson`, Pillow, ffmpeg and Python 2.4, each with what needs it and how to install it. Run it to see what is missing; SASPilot's `start` names it too.

- `SASPilotClient.py` itself needs only Python 3: the rest makes it faster or adds a check.
- [`prerequisites_listed.py`](/.github/workflows/README.md#buildrepositoryprerequisites_listedpy) keeps the list complete.
- On its first run (2026-12-04) it found `orjson` lost in a Python upgrade, which had made large replies slower with no sign of it.

## `packaging/`

### Source packaging and generated-history helpers

#### `make_light_source_zip.py`

##### General

- Creates a timestamped light source ZIP for a Civ4 mod, mainly for compact local/LLM/code-agent review handoffs.
- Includes the current working copy of `Assets/CvGameCoreDLL.dll.build.json` as shipped-build context; local configuration build folders and DLL binaries remain excluded. A locally replaced report may describe an uncommitted test build, so compare its DLL hash against the omitted-DLL context before treating it as shipped evidence.
- Uses repo-relative archive paths and `ZIP_DEFLATED` compression by default.
  - ZIP is intentionally used instead of 7z because 7z uploads caused errors before, while ZIP is currently an as of now seemingly easily compatible format for ChatGPT/code-agent review.
  - Use `--compression-level 0` for the old `ZIP_STORED` / no-compression behavior.
- Compression applies to the whole archive, not only images: JPG/PNG screenshots are already compressed and shrink little, while XML/Python/docs shrink a lot, so whole-ZIP compression is the useful default once selected screenshot folders are included.
- Adds an archive-only `_SNAPSHOT_CONTEXT/` folder generated automatically from the local Git repository. The neutral name reflects that these files are extra context for the archive snapshot rather than repository files; they can help human reviewers, LLMs, or other tools. It contains:
  - `archive_contents_and_context.txt`: the current ZIP's contents/setup and source-state summary, prepared before writing and also printed in the console, with UTC start/context-preparation timestamps, current branch/HEAD and practical commit count, default-branch comparison, staged/unstaged tracked-file counts, archive filename/options and history summary.
    - Timestamps use UTC with millisecond precision and a `Z` suffix (for example `2026-10-09T07:40:30.123Z`), matching the millisecond units used for durations. Durations are measured with a monotonic performance counter rather than by subtracting wall-clock timestamps.
    - Changed-file names appear when the combined staged and unstaged lists contain at most 100 entries. A partially staged file counts in both lists; general untracked files are excluded. Full tracked status remains available in `git_repository_state.txt`.
    - On Windows, the console and this summary also record a timestamped check for `Civ4BeyondSword.exe`, `VCExpress.exe` (Visual C++ 2010 Express), `devenv.exe`, `MSBuild.exe`, `nmake.exe`, `cl.exe` and `link.exe`, with matching PIDs.
    - This is a point-in-time observation, not proof of active autoplay or compilation, and does not prevent processes from starting or exiting during packaging. Unsupported or failed checks are explicitly reported as unavailable.
    - `MSBuild.exe` workers can persist after compilation when node reuse is enabled (`/nr`), as observed locally. The console and archived summary explain that their presence alone does not identify an active build.
    - Local testing indicates light-source creation succeeds during Civ4 autoplay.
    - With Visual C++ 2010 Express open, however, one attempt failed with `PermissionError` while reading `CvGameCoreDLL/Project/AdvCiv.opensdf`, even without compilation running.
    - For that specific failure, close the IDE and retry; these observations do not guarantee access to every file during future runs.
    - This is not a verbatim transcript of the whole command. Completion time, elapsed durations, final ZIP size and local-context refresh results are available in the console and local `outputs/light_source/packaging_*.txt` receipt because they are known after the snapshot is prepared or the ZIP closes.
  - `previous_packaging_report.txt`, when available: the latest finalized local packaging attempt, including its original report filename. It is explicitly a previous run, potentially a failed one; the current ZIP's final receipt remains local until a later archive carries it forward. Unfinished reports are excluded.
  - `repo_file_manifest.txt`: every tracked path from `git ls-files` (including files intentionally omitted from the light ZIP), with the exact current working-tree byte size before each path.
    - This is deliberately only tracked-file inventory/state, so an external/ZIP-only reviewer can distinguish "not included in this light archive" from "not present in the local repository" and can still see useful size clues for omitted binaries such as `Assets/CvGameCoreDLL.dll`.
    - A tracked path missing from the working tree is marked `MISSING`.
    - Tracked paths preserve Git's canonical path spelling/casing.
    - Untracked paths are intentionally not enumerated to avoid exposing unrelated local filenames; selected untracked source files can still be included normally by the exporter.
  - `git_repository_state.txt`: current branch/HEAD, total commit count, locally known upstream plus ahead/behind counts, active `MERGE_HEAD`/matched merge target when applicable, tracked `git status --short --untracked-files=no` output, and any files already selected for the ZIP that are not tracked by Git.
    - The default branch is detected from locally known `origin/HEAD`, without hardcoding `main` or fetching.
    - Its local branch is used for comparison when available; otherwise the remote-tracking ref is used.
    - The remote count is shown separately and may be stale.
    - Missing default-branch metadata is reported as unavailable.
    - Current-only/default-only counts describe commits reachable from only one side. They distinguish feature-branch progress from the default branch, but merges and squashes mean they are not necessarily a contiguous tail or a simple practical-version offset. Uncommitted changes do not contribute to commit counts.
    - AdvCiv-SAS commonly uses that total commit count as its practical version number in documentation (e.g. the `X` in `requires AdvCiv-SAS X+`), while `HEAD` is the exact source-state identifier.
    - Git short status uses two columns (`X` = index/staged state, `Y` = working-tree/unstaged state), e.g. `M ` for staged modification, ` M` for unstaged modification, and `MM` for a staged file modified again afterward.
    - General untracked paths are still not enumerated.
    - Upstream/ahead-behind values use the locally known upstream ref and can be stale until `git fetch`.
    - This compact state summary is kept separate from the file manifest and from the full diffs.
  - `git_ignored_paths_tree.txt`: compact ASCII tree of paths ignored by Git's effective standard ignore rules.
    - Entire ignored directories can be collapsed to one entry, so it can reveal useful local/generated/build context that is absent from the tracked manifest without exploding into a list of every file underneath those directories.
    - It is separate from `repo_file_manifest.txt` because ignored paths are local repository state, not tracked repository contents.
  - `branch_comparison_log.txt`: the committed history unique to each side of the current/default comparison, with full SHAs, parent SHAs, author names (emails hidden), dates, full messages and per-commit practical counts.
    - The shared merge-base SHA/count anchors the two sides; each list is ordered oldest to newest topologically.
    - The console and packaging summary also list each side's commit count and, up to 100 commits per side, practical count/SHA/title. The ordinary current-HEAD history remains available separately; default-only commits are context, not part of current source.
    - A practical number is the total number of commits reachable from that SHA, not a branch-relative sequence or unique identity. Divergent commits can share a number; merges and squashes affect counts. Parent SHAs establish ancestry, while cherry-pick origin notes preserved in full messages document copied changes without making the original commit a parent.
  - `omitted_dll_comparison.txt`: exact byte sizes and SHA-256 hashes for tracked DLLs at the default tip, HEAD, captured index and current working-file state, with byte-identity results and signed size deltas.
    - DLL payloads remain excluded; the console and packaging summary show a concise HEAD/working comparison.
    - Working-file modification timestamps are informational, not proof of content age.
    - Equal sizes do not prove equal bytes, and different bytes do not establish a functional change or Release/Debug-opt configuration.
    - Unavailable baselines, read failures and detected changes during hashing are explicit.
  - `head_files/` and `index_files/`: immediate pre-edit reference files for reviewing uncommitted work without reconstructing whole files from patches.
    - HEAD copies cover paths affected by staged or unstaged edits; index copies cover paths with unstaged edits, including partially staged files.
    - Together with current source in the ZIP, these provide the `HEAD -> index -> working tree` layers.
    - Original filenames, extensions, repo-relative paths and Git blob bytes are preserved.
    - `head_files_manifest.txt` identifies the exact HEAD commit; `index_files_manifest.txt` records captured stage-0 index blob IDs.
    - These are Git snapshots, not a history of every intermediate editing step.
    - New files may have no HEAD counterpart; staged deletions or unresolved merges may have no stage-0 index counterpart.
    - Manifests report missing blobs, excluded binaries and size limits (2 MiB/file, 16 MiB per reference layer).
    - Untracked files, generated history and EOL-noise-only changes are excluded; selected untracked files remain included separately by the normal source exporter.
  - `default_branch_files/`: reference copies of changed text files from the exact default-branch comparison tip, retaining repository-relative paths (for example `_SNAPSHOT_CONTEXT/default_branch_files/CvGameCoreDLL/InvasionGraph.cpp`). They support side-by-side review or copying an explicitly chosen baseline, without replacing the current source files elsewhere in the ZIP.
    - Source/configuration/documentation files such as `.cpp`, `.h`, `.xml`, `.py` and `.md` retain their original filenames, extensions, encoding and exact Git blob bytes; they are not converted to `.txt`.
    - Together with current source, the cumulative branch patch and the separate staged/unstaged diffs, these baseline files let ZIP-only reviewers inspect the overall change and its before/after code without reconstructing whole files from historical patches or guessing which branch version they have. This supports source review; compilation and runtime validation remain separate.
    - These copies represent the default tip, whereas the cumulative patch below starts at the merge base. Those commits can differ; `default_branch_files_manifest.txt` records the exact tip, copied paths and omissions. Deleted/renamed original paths are included when a default counterpart exists.
    - Binary/excluded files, missing default counterparts and files exceeding 2 MiB each or the 16 MiB combined budget are recorded rather than copied. The console and packaging summary show the cumulative changed-path count and names up to 100 entries, plus the copy count and manifest path.
  - The `no_eol` review patches ignore CRLF/LF line-ending differences and trailing whitespace, preventing line-ending conversions from producing giant whole-file diffs. Meaningful indentation and content changes remain visible; generating these patches does not normalize or rewrite source files.
  - `branch_committed_changes_no_eol.diff`: one cumulative review patch from the same merge base to captured HEAD, containing committed changes only. Compare this with the working-tree patch below to review the committed PR separately from ongoing edits; both use the same EOL filtering and generated-history exclusions.
  - `branch_changes_no_eol.diff`: one cumulative review patch from the merge base of current HEAD and the detected default-branch comparison tip to the current tracked working tree, covering committed, staged and unstaged changes together while ignoring end-of-line whitespace noise.
    - Using the shared ancestor avoids presenting newer default-only commits as deletions. The patch header, repository state and console summary identify the exact default/current tips, merge-base SHA and scope. This is a feature-review patch, not a direct diff against the latest default tree.
    - Untracked files and generated history context are excluded; selected untracked files remain available separately in the ZIP. Unavailable default metadata, unrelated histories or multiple merge bases produce an explicit unavailable message instead of a guessed comparison.
  - `staged_changes_no_eol.diff`: raw staged tracked changes (`HEAD -> index`) using Git's end-of-line whitespace/CR ignore options so line-ending-only noise does not dominate review. An empty file means there are no staged tracked changes.
  - `unstaged_changes_no_eol.diff`: raw unstaged tracked changes (`index -> working tree`) with the same end-of-line-noise filtering. An empty file means there are no unstaged tracked changes.
  - `dev_log_since_tracked_advciv_sas_log.txt`: anonymized commit messages after the newest commit already present in [`dev_log_anonymized_email_003_AdvCiv-SAS.txt`](/_1_AdvCiv-SAS/Docs/dev_logs/dev_log_anonymized_email_003_AdvCiv-SAS.txt) through the snapshot's `HEAD`; the already-recorded boundary commit is excluded to avoid duplication.
    - Unlike the repository's tracked AdvCiv-SAS dev log, which is newest-to-oldest, this generated gap is deliberately chronological (oldest-to-newest), so snapshot `HEAD` is at the bottom.
    - Keeping the full commit-message gap preserves detailed implemented notes that may later be removed from the temporary untracked `changes_old.md` and `changes_new.md`, without needlessly embedding every potentially huge source/XML patch in the light archive.
- Adds freshly generated canonical history context under `LLM_Helpers/context/commit_diffs/`, including `INDEX.txt`, `PATH_HISTORY_INDEX.txt`, and `<segment>_<practical-count>_<short-sha>.diff` files for every selected commit reachable from the snapshot's current `HEAD` by default.
  - This spans the inherited K-Mod -> pre-SAS AdvCiv -> AdvCiv-SAS branch history.
  - Unrelated/unmerged branch refs are not included; commits from side branches that were actually merged remain because they genuinely contribute to current `HEAD`.
  - Each commit is compared with its first parent.
  - Repository storage policy: `commit_diffs/` is generated and Git-ignored rather than tracked because it is reproducible from Git ancestry.
    - The permanent [`context/commit_rewrite_map_6164_6402.tsv`](/LLM_Helpers/context/commit_rewrite_map_6164_6402.tsv) translates pre-rewrite SHAs from the one-time cleanup that removed the formerly tracked generated mirror; see also the [deprecated commit-identifier reference](/_1_AdvCiv-SAS/Docs/Deprecated/commit_rewrites.md).
  - History segments: `KMod` is the K-Mod history; `AdvCivPreSAS` is the base AdvCiv history before the AdvCiv-SAS branch began; `SASBranch` is the later current-branch history.
    - `BBAI` is Better BTS AI's SVN history (r1-r597), older than K-Mod's first snapshot, tracked in this folder as `BBAI_r<revision>.diff`, since our Git cannot regenerate it; its rows give `r<revision>` in place of a SHA.
  - Post-fork meaning: `SASBranch` is deliberately a history/log segment rather than an authorship label.
    - Upstream AdvCiv development continued after SAS began, so genuine later AdvCiv commits merged/imported into the SAS branch appear there alongside SAS commits.
    - This keeps the existing three anonymized logs intact while clearly distinguishing inherited pre-SAS AdvCiv from the post-fork branch history.
  - Contents/messages: each commit diff keeps a short title preview, compact change summary, patch coverage marker, and useful textual patches.
    - Full commit messages/metadata are intentionally not duplicated there: use the included anonymized Better BTS AI, K-Mod, base AdvCiv, and AdvCiv-SAS dev logs, with `_SNAPSHOT_CONTEXT/dev_log_since_tracked_advciv_sas_log.txt` supplying recent branch messages not yet recorded in the tracked AdvCiv-SAS log.
  - Index/navigation: `INDEX.txt` is deliberately a lean locator (`segment`, practical count, short SHA, coverage, short title) rather than another dev log.
    - `PATH_HISTORY_INDEX.txt` provides the reverse path -> commits view, so an LLM can narrow a historical investigation to commits that touched a particular file before opening their diff files.
    - Practical counts are useful historical hints but can repeat on divergent/merged history; the full Git SHA is the canonical unique commit identifier.
  - Compactness/filtering:
    - Known generated/log/binary or redundant historical payloads such as copied dev logs/manuals, generated Sevopedia leader caches/data, and old "files to feed ChatGPT" snapshots are summarized rather than embedded.
      - The `.log` suffix is covered regardless of directory, including SASGameRecord and SASAssertions example captures; their historical payloads are summarized without removing the current example files from the source snapshot.
      - Generated `.build.json` reports are summarized too: volatile timestamps, local paths and captured source state need not be repeated in each historical patch. Changed paths/counts remain searchable; ordinary JSON configuration patches remain included, and the current DLL report is still supplied as snapshot context.
    - Imported reference documents under the current `_0_Legacy/Docs/` and former `_0_Common_Docs/` paths, plus published changelog payloads under current/former `Docs/changelogs_web/` locations, are also summarized: changed paths, counts and omission reasons remain in the commit record and path-history index, while the current files remain available under the usual snapshot selection rules.
    - Maintained `README.md`/`readme.txt` indexes and source files in these folders retain their patches; a rename crossing between maintained content and reference/archive content is retained too. Ordinary maintained guides, Known Issues, revision history and helper documentation stay inspectable.
    - Existing-file patches above 10,000 changed lines are also summarized because they are usually rewrites/import churn rather than useful line-by-line history; a genuinely new functional source/config file is exempt from that line threshold (while the byte cap still applies), so e.g. adding a large real XML source file can remain inspectable.
    - Exceptionally huge individual textual patches still use generous byte caps so one file cannot dominate the handoff.
  - Diff generation: Git textconv/external diff drivers are explicitly disabled for this history, so local helpers such as `odt2txt` are never launched; redundant document formats such as ODT/PDF are summarized while text/manual equivalents remain available in the current snapshot.
    - Uncached commits use one Git process for summary+patch generation, and practical counts are derived exactly from the already-read reachable commit DAG instead of launching one `rev-list --count` process per commit, including histories with merges.
  - Cache persistence: rendered commit files are cached locally inside Git metadata under a cache-format-versioned folder and keyed by the commit's immutable full SHA.
    - Normal reruns reuse old commits and render only genuinely new hashes; amend/force-push/hard-reset needs no arbitrary "refresh last N" logic because rewritten commits automatically have new hashes, while unreachable cached hashes are simply not selected into the current ZIP.
    - The cache persists across Windows/Python restarts, and unchanged SHAs can be reused again if a later reset makes them reachable.
  - Cache migration/cleanup: existing SAS cache entries from the older message-heavy diff layout are upgraded in place to the title-only header instead of forcing Git to re-render them.
    - The cache needs no `.gitignore` entry and is never included as a repository file.
    - After a successful writable history build, superseded helper-owned cache-policy directories are pruned automatically; dry-runs never prune.
  - Privacy: consistent with the existing anonymized K-Mod/AdvCiv/AdvCiv-SAS dev-log exports, generated commit-history context does not expose Git author/committer email addresses.
    - Email-shaped strings are also redacted from index title previews and embedded historical patches, preventing old copied dev logs or other committed text from re-exposing addresses; repository source files themselves are not rewritten.
    - Older cache entries are sanitized while being upgraded in place instead of forcing Git to re-render the whole history.
  - Controls: `--commit-diff-count 0` disables current-HEAD commit-diff history, while a positive `N` limits output to the newest `N` commits reachable from current `HEAD` for an unusually small handoff; the default `-1` keeps the full reachable ancestry.
  - Canonical context/self-recursion guard: the same `LLM_Helpers/context/commit_diffs/` path is used for the Git-ignored local mirror and inside the light ZIP.
    - The directory is deliberately excluded from historical patches, ordinary light-ZIP tree selection, and raw staged/unstaged review diffs; the ZIP injects the freshly generated result once at the canonical path, then normal full-history generation can refresh the local generated copy after the archive succeeds.
    - This prevents generated context from being tracked recursively inside the history it describes or dominating a handoff's working-tree diff.
    - Use `--no-sync-context` when a full-history ZIP should deliberately leave the local generated context untouched; dry-runs and disabled/truncated history never refresh it.
  - Current map references and source-analysis records remain in the light ZIP, but their own histories are likewise omitted from generated patches so large reference/progress revisions do not obscure runtime-source history.
  - `pending_upstream/INDEX.txt`, `DEV_LOG.txt`, `PATH_HISTORY_INDEX.txt`, `UPSTREAM_REFS.txt`, plus `<sequence>_<short-sha>.diff`: separate fetched-but-unmerged base AdvCiv release history.
    - During an active merge, exact `MERGE_HEAD` wins so the ZIP describes the commit actually being merged even if `upstream/*` moves afterward.
    - Outside a merge, automatic discovery considers all locally fetched release-like refs (`upstream/X.Y[.Z]`, `upstream/vX.Y[.Z]`, `upstream/release-X.Y[.Z]`, or `upstream/release/X.Y[.Z]`), exports the deduplicated union of commits reachable from those refs but not from `HEAD`, and uses the highest detected version only as the presentation target.
    - In the normal linear case, older releases add no duplicate commits; if release lines diverge, otherwise-missed commits remain visible.
  - `UPSTREAM_REFS.txt` records what was detected/selected and lists topic or experimental refs only as awareness context rather than silently treating whichever branch was updated most recently as a release.
    - If upstream naming changes or a special maintenance line matters, repeat `--upstream-ref REF` to select explicit revisions; outside a merge these override auto selection, while an active `MERGE_HEAD` remains authoritative.
    - This folder is deliberately separate from `commit_diffs/` because pending upstream commits are review/merge context, not current-HEAD ancestry.
    - Pending diffs use the same compact filtering/privacy policy but are not written into the canonical HEAD-history SHA cache because their archive metadata is range/target-specific and the pending set is normally small.
  - `README.txt`: short explanation of the generated files for ZIP-only reviewers. If Git metadata or one of the tracked lineage logs is unavailable, the generated context keeps working where possible and reports the missing classification/message source instead of making archive creation fail.
- Uses Git's canonical `Assets/Res` casing even if Windows locally displays or accepts `Assets/res`; repository paths are case-sensitive on GitHub/Linux CI, and the generated manifest deliberately preserves the Git spelling.
- Prints final ZIP size plus total, generated-context, ZIP-write, and tracked-context-refresh durations by default. Use `--no-duration` if stable/deterministic-looking command output is preferred.
- Default output directory is the mod root. Use `--output-dir` for Downloads or another handoff folder.
- Output filename defaults to `<detected-mod-folder-name>_light_source_<timestamp>.zip`, with `UnspecifiedModName` as a fallback. Use `--mod-name` or `--prefix` only for unusual/manual labels.
- Includes source/data/docs useful for review:
  - Root lone files, selected [Assets](/Assets/) folders, and root helper/doc/config folders including [LLM_Helpers](/LLM_Helpers/) itself.
  - Top-level [CvGameCoreDLL](/CvGameCoreDLL/) files and top-level [CvGameCoreDLL/Project](/CvGameCoreDLL/Project/) files under 1 MB.
  - Nothing from `CvGameCoreDLL/Project/temp_files`: retained Debug-opt compiler intermediates and private symbols are excluded.
  - [_1_AdvCiv-SAS/Docs](/_1_AdvCiv-SAS/Docs/), including the published web changelog archive and tracked AdvCiv-SAS dev log.
  - [_0_Legacy](/_0_Legacy/), including inherited reference docs and the curated base-AdvCiv UI screenshot set used for before/after or inherited-UI comparison.
  - Full [SASGameRecord examples](/_1_AdvCiv-SAS/Docs/examples/sasgamerecord/): the included sample is an unchanged full-game log rather than a selected excerpt, making it reusable for external LLM analysis/review and development reference. Although a level-3 record can occupy tens of megabytes raw, it compresses substantially in the ZIP.
- Includes selected screenshot folders for LLM/UI/rendered-map-text review:
  - [Advisors](/_1_AdvCiv-SAS/Images/advisors/), [main menu](/_1_AdvCiv-SAS/Images/main_menu/), [Sevopedia](/_1_AdvCiv-SAS/Images/sevopedia/) and [common UI](/_1_AdvCiv-SAS/Images/ui_other/) show the mod's interface for development and review.
  - [Diagnostics](/_1_AdvCiv-SAS/Images/diagnostics/) contains game-generated output, including SGR log/text-map screenshots and runtime failure dialogs.
  - [Multiple instances](/_1_AdvCiv-SAS/Images/multiple_instances/) holds the walkthrough of two Civ4 clients on the same Windows computer from [README_Multiple_Instances.md](/_1_AdvCiv-SAS/Docs/README_Multiple_Instances.md).
  - The `1.291_SASGameRecord_map_text` screenshots help reconstruct the visual/geographical layout that an LLM may miss when reading the raw characters alone.
  - Local agentic tools can inspect these folders directly; external/ZIP-only LLMs depend on the archive contents. Including every image folder currently adds 50+ MB and roughly doubles the archive, so only these key folders are included.
- Missing optional folders are skipped with warnings, so the helper can also be run on base AdvCiv or partial comparison folders.
- Skips generated/helper outputs such as `LLM_Helpers/outputs`, Python cache files, previous light-source ZIPs, heavy/binary `.dll` and `.fpk`, non-useful compact-review `.tga`, `manual.pdf`, `Assets/res/Cursors`, and large/temporary DLL project artifacts such as `.sdf` or project files over 1 MB.
  - The exact base-AdvCiv `_0_Legacy/Docs/AdvCiv/manual.odt` is a deliberate exception: it is the canonical input consumed by `convert_advciv_manual_to_txt.py`, so ZIP-only LLM/code-agent handoffs can regenerate/test the tracked `manual.txt`; other files named `manual.odt` remain skipped.
- Does not globally exclude common image files such as `.jpg` or `.png`; small previews can be useful for LLM review, e.g. GameFont previews. Avoid heavy art/image folders by not adding those folders to the include lists instead.
- Our local Codex agents currently use Python 2.4 installed on our Windows machine, while external web ChatGPT currently runs in a Linux environment without that installation. A separately supplied Linux package lets it check Civ4 source too; other compatible external tools can use it as well.
  - The shared [`python-2.4-docker`](https://github.com/wonderingabout/python-2.4-docker) repository builds and publishes it centrally, so each mod does not maintain another runtime copy.
  - [`light_source_python24_linux.py`](/LLM_Helpers/packaging/light_source_python24_linux.py), imported by the packager, reads that manifest and writes the ZIP note; it has no command of its own.
  - ZIP creation checks only the small published manifest and places the download URL, version, platform, byte size, SHA256 and usage instructions in `_SNAPSHOT_CONTEXT/python24_runtime.txt`. No separate reminder file is generated.
  - No binary is downloaded, cached, copied or bundled. Download it manually when needed, keep it somewhere available to the recipient, and tell the agent where to find it, for example in a Library file.
  - The console and archived `archive_contents_and_context.txt` report first/unchanged/new package status against the last successful local manifest check. This cannot establish whether the recipient's copy is current.
  - An unavailable manifest check warns that the latest version is unknown and uses last known metadata when available; it does not block source packaging. Only small manifest metadata is retained under ignored `LLM_Helpers/outputs/`.
  - Use `--no-linux-python24` to disable the manifest check, reminder and ZIP instructions. Our local Windows agents continue using `C:\Python24\python.exe`; the external package targets Linux x86-64 on Debian bookworm/glibc.
- Apart from the small manifest request, ordinary ZIP creation stays local.
  - Real runs automatically retain Python console progress, warnings, final timings/size and failure tracebacks in timestamped `LLM_Helpers/outputs/light_source/packaging_*.txt` receipts. Their path is printed at startup; ignored receipts remain outside the ZIP, complementing its pre-write `_SNAPSHOT_CONTEXT/archive_contents_and_context.txt`.
    - The ZIP includes only the latest finalized prior receipt as `_SNAPSHOT_CONTEXT/previous_packaging_report.txt`, clearly labelled with its origin; it does not recursively include the outputs folder or claim to contain its own final completion report.
    - Dry runs create no receipt, and an unavailable report directory warns without blocking packaging.
  - Use `--fetch-upstream` when the handoff should first refresh base AdvCiv with `git fetch upstream --prune`; if that explicit fetch fails, the helper aborts instead of quietly presenting stale refs as fresh.
  - During a merge this does not change the exact pending target because `MERGE_HEAD` remains authoritative.
- Use one or more `--upstream-ref REF` options when upstream release naming changes or when a nonstandard maintenance line should intentionally be included in pending context; topic/experimental branches are otherwise only listed in `pending_upstream/UPSTREAM_REFS.txt`.
- Use `--dry-run` first to review file count, size, target archive path, and included repo-relative paths without writing the ZIP. Dry-run can reuse existing commit-diff cache entries but deliberately does not persist newly rendered cache entries.
- Created/refined with help of ChatGPT-5.5, ChatGPT-5.6-Sol, and Codex.
- Commit-diff reuse/performance: the private SHA cache inside `.git` is checked first, then the local generated `LLM_Helpers/context/commit_diffs/` context is used as a read-only secondary cache when present, and Git renders a commit only when neither contains a valid entry for the current filtering policy.
  - This keeps normal local reruns fast while also preventing a populated working copy from rerendering thousands of already-generated historical patches.
  - Newly created/rewritten commits that have not reached the local generated context are still rendered once into the private cache.
  - Exact timings depend on the machine/repository, and a cache-format/history-policy change can intentionally require fresh rendering for entries that no longer validate.

Tools like here WizTree helped find which folders/files are heavy to exclude.

##### Example of creating a light source ZIP in Downloads folder (light_source ZIP) (Git Bash)

```bash
cd "C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword\Mods\AdvCiv-SAS" && python ./LLM_Helpers/packaging/make_light_source_zip.py --output-dir "C:\Users\PC\Downloads"
```

Same handoff while first refreshing locally known base AdvCiv release refs:

```bash
python ./LLM_Helpers/packaging/make_light_source_zip.py --fetch-upstream --output-dir "C:\Users\PC\Downloads"
```

Use `--no-linux-python24` when no external-runtime reminder is wanted. Otherwise read `_SNAPSHOT_CONTEXT/python24_runtime.txt` inside the generated ZIP and supply the matching package separately when needed. See [platform limits and checking instructions](/_1_AdvCiv-SAS/Docs/Modding_Resources/README.md#python-24-compatibility-for-modding).

##### Example of output (light_source ZIP) (Git Bash)

The inline example below illustrates a cached run. The separate [packaging_refresh_example.txt](/_1_AdvCiv-SAS/Docs/examples/light_source/packaging_refresh_example.txt) preserves the user's manually copied Git Bash capture, including cached-run output followed by a slower full history refresh.

The user copied it manually because automatic text reports did not exist then. The desktop identifier is anonymized as `DESKTOP-REDACTED`; shell wrapping and incomplete copied fragments are otherwise retained as supplied; this is historical example output, not a generated receipt for the current ZIP.

###### Cached-run example

This later run reused all 6,691 historical patches and took about 18 seconds, illustrating the shorter cached path rather than the full-refresh cost below.

```text
Packaging report: C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\AdvCiv-SAS\LLM_Helpers\outputs\light_source\packaging_20261027T150837.430051Z.txt
Started:   2026-10-27T15:08:37.430Z
History preparation: inspecting reachable commits and reusable patches...
History cache: reusing entries from C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\AdvCiv-SAS\.git\advciv_sas_light_source_commit_diffs\v2_853806048ba9
History preparation complete: all 6691 selected patches reused; no patch regeneration needed. Continuing snapshot preparation.
Repo root: C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\AdvCiv-SAS
Branch: main
HEAD: 1629edc69a023bebc5ec8f1f47dc603087551e76
Commit count: 6691
Default branch: main (locally known origin/HEAD; no fetch)
Default comparison ref: refs/heads/main
Default HEAD: 1629edc69a023bebc5ec8f1f47dc603087551e76
Default commit count: 6691
Default remote commit count: 6691 (refs/remotes/origin/main; may be stale)
Current-only / default-only commits: 0 / 0
Branch diff: _SNAPSHOT_CONTEXT/branch_changes_no_eol.diff
Branch diff default ref: refs/heads/main (1629edc69a023bebc5ec8f1f47dc603087551e76)
Branch diff current HEAD: 1629edc69a023bebc5ec8f1f47dc603087551e76
Branch diff merge base: 1629edc69a023bebc5ec8f1f47dc603087551e76
Branch diff scope: merge base -> tracked working tree (committed + staged + unstaged; excludes untracked files and generated history context).
Branch committed diff: _SNAPSHOT_CONTEXT/branch_committed_changes_no_eol.diff
Branch committed diff scope: merge base -> captured HEAD (committed only; excludes generated history context).
Branch comparison log: _SNAPSHOT_CONTEXT/branch_comparison_log.txt
Branch comparison shared ancestor: 6691 / 1629edc69a023bebc5ec8f1f47dc603087551e76
Branch commits CURRENT-ONLY: 0 (practical count / SHA / title below; full messages and parents in branch_comparison_log.txt)
Branch commits DEFAULT-ONLY: 0 (practical count / SHA / title below; full messages and parents in branch_comparison_log.txt)
Branch changed files: 6 (diff: _SNAPSHOT_CONTEXT/branch_changes_no_eol.diff; names listed below)
Branch changed: .github/workflows/tests/repository/test_commit_diff_filtering.py
Branch changed: Assets/CvGameCoreDLL.dll
Branch changed: Assets/CvGameCoreDLL.dll.build.json
Branch changed: Assets/XML/GlobalDefines_advciv_sas.xml
Branch changed: LLM_Helpers/README.md
Branch changed: LLM_Helpers/packaging/make_light_source_zip.py
Default file copies: 5 text files in _SNAPSHOT_CONTEXT/default_branch_files/ (725936 bytes)
Default file copies manifest: _SNAPSHOT_CONTEXT/default_branch_files_manifest.txt
Uncommitted HEAD file copies: 5 files for 6 affected paths in _SNAPSHOT_CONTEXT/head_files/ (725936 bytes)
Uncommitted HEAD manifest: _SNAPSHOT_CONTEXT/head_files_manifest.txt
Uncommitted INDEX file copies: 4 files for 5 affected paths in _SNAPSHOT_CONTEXT/index_files/ (721096 bytes)
Uncommitted INDEX manifest: _SNAPSHOT_CONTEXT/index_files_manifest.txt
Omitted DLL comparison: 1 tracked DLL paths; report: _SNAPSHOT_CONTEXT/omitted_dll_comparison.txt
Omitted DLL Assets/CvGameCoreDLL.dll: HEAD -> WORKING BYTE-DIFFERENT; sizeDeltaBytes=+5935104
Staged files: 3 (diff: _SNAPSHOT_CONTEXT/staged_changes_no_eol.diff; names listed below)
  Staged: .github/workflows/tests/repository/test_commit_diff_filtering.py
  Staged: LLM_Helpers/README.md
  Staged: LLM_Helpers/packaging/make_light_source_zip.py
Unstaged tracked files: 5 (diff: _SNAPSHOT_CONTEXT/unstaged_changes_no_eol.diff; names listed below)
  Unstaged tracked: Assets/CvGameCoreDLL.dll
  Unstaged tracked: Assets/CvGameCoreDLL.dll.build.json
  Unstaged tracked: Assets/XML/GlobalDefines_advciv_sas.xml
  Unstaged tracked: LLM_Helpers/README.md
  Unstaged tracked: LLM_Helpers/packaging/make_light_source_zip.py
A partially staged file counts in both lists; untracked files are excluded (selected untracked paths are in git_repository_state.txt).
Runtime process check: 2026-10-27T15:08:44.145Z
Civ4BeyondSword.exe running: no
VCExpress.exe running: no
devenv.exe running: no
MSBuild.exe running: no
nmake.exe running: no
cl.exe running: no
link.exe running: no
Process presence is a point-in-time observation, not proof of active autoplay or compilation; processes may start or exit during packaging.
MSBuild.exe workers can persist after compilation when node reuse is enabled (/nr); their presence alone does not identify an active build.
Mod name:  AdvCiv-SAS
Prefix:    AdvCiv-SAS_light_source
Archive:   C:\Users\PC\Downloads\AdvCiv-SAS_light_source_20261027T160837.zip
Files:     1479 selected + 6738 generated context files
Size:      487,696,731 bytes before ZIP container overhead
Mode:      ZIP_DEFLATED / compression level 6
Packaging Python: 3.12.3 (tags/v3.12.3:f6650f9, Apr  9 2024, 14:05:25) [MSC v.1938 64 bit (AMD64)] (C:\Users\PC\AppData\Local\Programs\Python\Python312\python.exe)
Linux Python 2.4: metadata only
  Update: unchanged since last successful check
  ZIP note: _SNAPSHOT_CONTEXT/python24_runtime.txt
  Binary: supplied manually; never downloaded or attached by this helper
  Python: 2.4.6 / linux-x86_64-debian-bookworm
  SHA256: db751490f39db8687f28d61ca5f1aa09cc66dc64012aa3d4aa24a06073ce878e
  Download: https://github.com/wonderingabout/python-2.4-docker/releases/download/runtime-linux-x86_64-bookworm-db751490f39db8687f28d61ca5f1aa09cc66dc64012aa3d4aa24a06073ce878e/python-2.4.6-linux-x86_64-debian-bookworm.tar.gz
Local tests: 8 source/doc file(s) included from tests/; see tests/README.md for platform/toolchain requirements.
Runtime observers: Assets/SASRuntimeExitObserver.ps1, Assets/SASRuntimeDialogObserver.cs, Assets/SASRuntimeSourceObserver.ps1 and Assets/SASRuntimeObserverEnvironment.ps1 included (hidden/default-off Windows companions).
History:
  commit diffs: 6691 included (SASBranch:2348,AdvCivPreSAS:3094,KMod:1249)
  6691 private-cache hit(s)
  0 local-mirror hit(s)
  0 rendered
  0 not cached
  versions=dag-from-one-log
  cache=C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\AdvCiv-SAS\.git\advciv_sas_light_source_commit_diffs\v2_853806048ba9
  pending upstream: 11 commit(s) union from 1 selected ref(s)
  presentation=upstream/1.14
  extra-vs-presentation=0
ZIP build: writing selected source files and prepared snapshot/history context...
Context:   refreshed LLM_Helpers/context/commit_diffs (added=0, updated=0, removed=0, unchanged=6693)
Wrote:     8217 file(s)
ZIP size:  158,287,619 bytes
Duration:  18,355 ms total (6,493 ms generated context; 9,943 ms ZIP write; 1,408 ms local-context refresh)
Finished:  2026-10-27T15:08:55.772Z
Packaging exit status: 0
```

###### Full-refresh example

The following slower-run excerpts come from the user's manually copied Git Bash capture on 2026-10-27, preserved in [packaging_refresh_example.txt](/_1_AdvCiv-SAS/Docs/examples/light_source/packaging_refresh_example.txt). These are selected, noncontiguous blocks.

This illustrates an unusual cache rebuild, not an ordinary per-run cost: adding `.build.json` to the historical-payload filter changed the cache-policy key, so all 6,691 historical patches were regenerated.

A missing cache can also require a full rebuild. A large rebase can create many new commit SHAs needing their own patches, while unchanged SHAs remain reusable under the same policy; rewriting many commits is distinct from invalidating the filter policy for all cached patches.

```text
History preparation: 95/6691 commits processed; 0 cache hits, 0 mirror hits, 95 regenerated.
History preparation: 214/6691 commits processed; 0 cache hits, 0 mirror hits, 214 regenerated.
```

```text
History preparation: 6456/6691 commits processed; 0 cache hits, 0 mirror hits, 6456 regenerated.
History preparation complete: 6691 patches regenerated, 0 reused. Continuing snapshot preparation.
```

```text
ZIP build: writing selected source files and prepared snapshot/history context...
Context:   refreshed LLM_Helpers/context/commit_diffs (added=0, updated=6691, removed=0, unchanged=2)
Wrote:     8214 file(s)
ZIP size:  158,200,222 bytes
Duration:  319,958 ms total (304,597 ms generated context; 10,367 ms ZIP write; 4,454 ms local-context refresh)
Finished:  2026-10-27T15:02:35.841Z
```

The example took about 5 minutes 20 seconds, mostly preparing historical context; the ZIP write itself took about 10 seconds. It completed successfully.

The [later cached run](#cached-run-example) took 18.355 seconds once the new-policy cache existed. These are observed examples, not a promise that every rebuild takes five minutes or every cached archive takes 15-20 seconds; source content, hardware and local conditions affect the timings.

##### Notes (light_source ZIP)

- Light-source ZIP creation is usually quick because historical commit patches are cached.
  - The console announces history preparation, the observed cache namespace and the first missing reusable patch, then reports processed/cache-hit/mirror-hit/regenerated counts roughly every 10 seconds during patch processing.
  - A missing cache or changed format/policy can require several minutes or more when many patches need regeneration; subsequent runs normally reuse them.
  - New or rewritten commits need their own entries but do not invalidate unchanged SHA entries.
  - When all selected patches are reusable, the console explicitly reports that no patch regeneration was needed; this does not claim the branch/history itself is unchanged.
  - ZIP writing is announced separately after snapshot preparation.
  - Dry runs or unavailable cache writes do not persist regenerated patches.
  - Progress is reported between commits, so a single slow patch can exceed the reporting interval.
- During development with LLMs, as of now, we do not necessarily generate compact light-source ZIP at each prompt: for example, we may use a command like `git diff --staged --ignore-space-at-eol > "uncommitted_staged_changes_no_eol_$(date +%Y%m%dT%H%M%S).diff"` to give the LLM the difference (staged e.g. with the help of VS Code's UI thanks) since a light-source ZIP, for example during an intermediate implementation/review step, saving on upload costs/time.

#### `refresh_commit_diffs.py`

- Refreshes the canonical Git-ignored local generated context under `LLM_Helpers/context/commit_diffs/` from current committed Git ancestry without creating a light-source ZIP, so people, Codex and other agents can invoke it independently.
- Reuses `make_light_source_zip.py` directly rather than maintaining a second history parser/filter: segmentation, practical counts, privacy redaction, patch-size limits, `INDEX.txt`, `PATH_HISTORY_INDEX.txt`, and commit reuse policy therefore stay identical.
  - The renderer checks the private `.git` SHA cache first and the local generated context second before asking Git to render a missing commit.
- Removes stale generated commit files after rewritten/amended history while preserving the directory's explanatory `README.txt`.
- `--dry-run` reports additions/updates/removals without writing either the local generated context or history cache.
- The local generated `commit_diffs/` directory is Git-ignored and exists for local IDE grep, Codex/code agents, light-source ZIPs and LLM archaeology. The tracked `LLM_Helpers/context/` documentation and imported `mapscript_refs/` remain `export-ignore` development context rather than player content.
- The local generated copy can naturally lag by the current commit because a commit cannot have a diff for a future SHA. This is expected; current Git is authoritative and the mirror can be regenerated at any time.
- Historical rendering excludes both the canonical context path and its former paths, which is essential: otherwise refreshing or relocating the corpus would recursively make future commit diffs contain older diff files.

From the repository root:

```bash
python LLM_Helpers/packaging/refresh_commit_diffs.py
python LLM_Helpers/packaging/refresh_commit_diffs.py --dry-run
```

## `saspilot/`

Tools agents built on SASPilot, which drive or read a running game through [`SASPilotClient.py`](/SASPilot/README.md#saspilotclientpy-and-saspilotcorepy); SASPilot's machinery, the client, the console and the files Civ4 loads, stays in [`SASPilot/`](/SASPilot/README.md).

- Moved from `SASPilot/` on 2026-11-28, the user's idea and Codex's grouping: they are helpers in Python 3 on the desktop, not part of the bridge. Each imports `_saspilot_path.py` first, which puts `SASPilot/` on the import path for the client, as a script's own folder no longer holds it.

- `SASPilotReplay.py` replays a sequence from [`sequences/`](/LLM_Helpers/saspilot/sequences/), a list of SASPilot commands against a save, and lists each reply that differs from the last accepted run (`--accept`), so a DLL rebuild or a command edit that changes an answer shows up at once.
  - Added the same day by Claude Code Opus 5.5, after about ten DLL rebuilds checked by hand only; see [Replaying commands](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#replaying-commands).
  - `fogplay_t105_freetech.json` takes the Oracle's free tech at turn 105 of the 2026-11-13 fog-on playthrough; `fogplay_t115_core.json` reads most commands with fog on at turn 115, opens and leaves diplomacy, and ends a turn; `fogplay_t116_queued_build.json` queues a Work Boat's fishing boats behind its move and checks they are built; `fogplay_t148_trade_table.json` puts Navigation on Pacal's trade table and expects his 65-gold counter-offer, which an empty trade table had given away for free. Their saves are local, in `Saves/single`.
- [`SASPilotScout.py`](/LLM_Helpers/saspilot/SASPilotScout.py) is a read-only opening experiment for locked play clients.
  - It shortlists frontier destinations from the fogged grid and checks travel times with Civ4's pathfinder.
  - `--around X,Y` (with `--band` and `--ccw`) loops around a city, and each choice gives the best-defended plot to stop on this turn; it refuses a wounded unit and stops near visible animals, rules added after the 2026-11-14 playthroughs lost a Warrior's health to a Lion and a Scout to a Bear.
  - See [the scouting trial](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261114T200213.864Z_STANDARD_PANGAEA.md#scouting-trial).
- [`SASPilotExplore.py`](/LLM_Helpers/saspilot/SASPilotExplore.py) moves several scouting units a turn at a time, each looping around its own center with `SASPilotScout.py`'s choices (`UNIT:X,Y:MIN,MAX[:ccw,nohut]`), one plot per step, huts first, then ends the turn; it stops on a hostile next to a unit and on new messages, reminders or idle units.
  - Grown from a scratch driver over the 2026-11-14 playthroughs; see [the scouting trial](/_1_AdvCiv-SAS/Docs/Modding_Resources/SASPilot_Playtests/20261114T200213.864Z_STANDARD_PANGAEA.md#scouting-trial).
  - Rules added in the Continents replay (2026-11-19), each after a slip the user caught:
    - It keeps a unit's target across turns while it still reveals something: re-ranked from scratch, the target flipped each step and a Warrior circled one spot for six turns.
    - It avoids stopping on the unit's last six plots unless nothing else is left, as back-and-forth reveals nothing.
    - It remembers hostiles seen for five turns and keeps stops two plots from them, not only from those in sight.
    - Avoiding is the default, not a rule against fighting: a hostile next to the unit stops the run with our attack odds on it, and attacking with confident odds is the agent's call when it serves the goal.
    - Its state sits in the temp folder per client, as each run is a new process.
- [`SASPilotWatch.py`](/LLM_Helpers/saspilot/SASPilotWatch.py) follows a game a person plays in the window, one line per change, with named saves at key moments (`--saves`); see [Watching a person play](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#watching-a-person-play).
- [`SASPilotSites.py`](/LLM_Helpers/saspilot/SASPilotSites.py) compares candidate city sites from the fogged grid before a Settler exists: resources, fresh water, coast, hill, grassland, overlap, unknown plots and distance to rival borders, with a heuristic score whose parts come from the user's reviews of the same playthroughs. Advice, not fact: it prints the facts beside the score.
  - Since the Continents replay (2026-11-19), where the user named the best site, 21,15, and both this tool and the AI's found value had missed it:
    - It reads `plots` rather than `grid`, as grid gave river edges only for plots in sight, so every site out of sight read "no fresh water".
    - It counts flood plains, oases, river plots and bare desert, and the default reach is 8 plots (was 6).
    - The user's dot-map marks are always rated, at any distance.
    - Each site shows the AI's found value beside its own score, and the nearest rival border with its owner and direction, the lane the user read from Persia's border.
    - Sites within 2 plots of a better one are listed under it as alternatives, one region per entry.
- [`SASPilotPlots.py`](/LLM_Helpers/saspilot/SASPilotPlots.py) judges plots in numbers rather than pictures, with numpy and scipy, which Civ4's Python 2.4 lacks: `layer` prints food, production, commerce, owner or coast as a grid you can read row by row, or with `--sum` each plot's total over a city radius, and `regions` lists landmasses and unowned clusters with their sizes.
  - With `--potential food,production,commerce`, each plot counts its best improvement by those weights, from the in-game `potential` command (`--later` adds builds a tech away), so a site with two unimproved Clams no longer reads as plain coast.
  - The square is centered on an anchor, `--x/--y`, `--unit`, `--city`, `--bonus` or `--camera`, with `--radius` for its size, so a large map such as SAS48 is read a crop at a time.
  - It reads `plots`, which gives every revealed plot's yields under fog, where `grid` gives them only for plots in sight.
  - Begun at the user's request in the islands replay (2026-11-15), for Workers and military as well as settling.
- [`SASPilotTurns.py`](/LLM_Helpers/saspilot/SASPilotTurns.py) ends turns until something needs the agent (`todo`'s `blocking`), handling only routine steps: the ships named with `--explorers` scout one plot at a time toward `seareach`'s recommendation; with `--peace-on-contact` a first-contact greeting gets peace; with `--refuse-recommendations` the advisor's production popup is refused; an AI offer of techs we already have is rejected.
  - After each turn it prints only the new reminders and messages.
  - Written in the islands replay (2026-11-15) after the same shell loop had been rewritten many times, and once ended six turns against an open diplomacy screen.
- [`SASPilotUISweep.py`](/LLM_Helpers/saspilot/SASPilotUISweep.py) opens every advisor and the Sevopedia through SASPilotUI, presses only their tabs, scroll arrows, Exit and Sevopedia entries, and lists Python errors, tabs that do not switch and widgets lost between visits.
  - It stops at the first Python error; `--dry-run` presses no tab.
  - Each advisor's drawn tabs must equal its entry in `CvScreenEnums.ADVISOR_TABS` (since 2026-11-22; a hand-counted minimum before, [KI#1110](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1110)).
- [`SASPilotTabAudit.py`](/LLM_Helpers/saspilot/SASPilotTabAudit.py) opens every advisor tab of `CvScreenEnums.ADVISOR_TABS` by its key and lists its tables (rows, columns and a sample row), list boxes (item count and a sample), and texts beside the command that gives the same facts, so a UI or command change can be audited again: a table read back empty while the screen shows content, or a tab with `NO COMMAND`.
  - Written for the 2026-11-22 audit of advisor coverage; `--advisors` picks some, `--out` saves the full report as JSON.
  - `--cells` keeps every table cell in the report, and `--compare <report>` lists, table by table, whether the cells are the same as in a report taken earlier with `--cells --out`.
    - It is the check that a tab draws the same after its computing is split into a collector, which needs a Civ4 restart in between, as the tab's file is under `Assets`.
  - `--controls` (2026-12-03) also lists each tab's controls by kind, dropdowns, checkboxes, tables with their typed cells, list boxes, multi-lists, buttons, typed widgets, texts a screen's Python may handle, text boxes and sliders, each with the SASPilot way to act on it, and fails on a kind with none or a creating method it does not know, as `SASPilotMenuAudit.py` does for the main menu; it presses nothing.
    - The first run, on a turn-403 game, found no kind without a way, and listed the positioned forms such as `addCheckBoxGFCAt` as unknown until they were mapped. It covers the advisors' tabs; the Tech Chooser, the Sevopedia, the city screen and the main interface have their own sweeps and audits.
  - `--press` (2026-12-03, the pass the user agreed to once `--controls` listed a way for every kind) presses the first enabled control of each kind on each tab that way, the tab reopened before each press, and says whether it changed the screen (a screen opened or closed, or the recorded widgets changed, at once or after half a second), was only dispatched (the screen's Python returned true, a DLL action was called or a dropdown redrawn, with no visible change), or had no visible effect; it fails on a press that errs, not on one with no visible effect.
    - Codex's review (the same day) had the first version count a dispatch as taken, which proves nothing alone: `dllAction` says only that the DLL action was called.
    - A checkbox is pressed back only when the reopened tab still shows it changed, by the ticked state `uiwidgets` gives as `checked`, else it is reported as left pressed; a dropdown re-picks its selected entry and is skipped when none is recorded; a text box is skipped, as `uitype` types wherever the screen's focus is. A button or a typed widget does what a click does, such as changing a slider or opening the Sevopedia, so run it on a test game.
    - The first run, on the same turn-403 game, pressed 137 controls; it found three SASPilot gaps, now fixed: the recorder took `attachControlToTableCell` for a creator, so the Victory screen's table lost its record and its spaceship button outlived it; `todo` and `closescreens` missed the Spaceship screen, whose Python object has no `getScreen`; and closing a city screen that an advisor's city row opened brought the advisor back a moment later, so the audit closes until two closes in a row find nothing.
    - The 13 presses with no visible effect were read one by one: display-only tables and lists, the label of the tab already open, the Info screen's LOG button, which writes to the log, and its graph checkbox, whose lines `addLineGFC` draws outside the recorded widgets.
    - Added on 2026-11-28, when the Score and Demographics tabs got their collectors (14 and 24 rows the same); the check had begun as a scratchpad script. From Codex's review, both reports are walked, so a table or tab gone since counts as a change.
  - See [Sweeping the screens](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Findings.md#sweeping-the-screens-tested-on-a-late-game).
- [`SASPilotCollectorAudit.py`](/LLM_Helpers/saspilot/SASPilotCollectorAudit.py) lists the leads for a collector audit, without a game: the SASPilot commands whose help says they give what a screen, tab, tooltip or advisor shows but whose code reaches none of the screen's own code (a collector, a screen object, a shared BUG helper or a DLL record), as such a command likely computes the figures a second time; `--all` lists every command.
  - Commands checked by hand and found to read nothing a screen computes sit in its `REVIEWED` list with why, so they stop showing; after Codex's triage of its 22 leads on 2026-11-29 it reports none (KI#1114).
  - Written on 2026-11-29 after a subagent's reading of every command beside its screen found `greatpeople`, `military` and others doing so; on its first run it named the same leads where the two overlap, plus some that read the DLL's own data and pass on a closer look, so it says where to read, not what is wrong.
- [`SASPilotCommandTimes.py`](/LLM_Helpers/saspilot/SASPilotCommandTimes.py) lists which SASPilot commands take the time, from the command logs of past clients, so a move to the DLL is weighed on real use; see [Which other commands to move](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot_Performance.md#which-other-commands-to-move).
  - `--profile` times every read command inside the running game instead, to find what is slow on a late Huge save, and splits the time between Python, which a move to the DLL could save, and the game's own code, which it would not.
  - `--failures` lists the requests that failed instead. An agent tries what seems natural to it, so a command or argument that keeps failing is one to add or to hint at: on 2026-12-04 it led to `help command=`, the hints for `uiclose` and others, and the removal of a carriage return that had spoiled 56 orders.
- [`SASPilotScreenTimes.py`](/LLM_Helpers/saspilot/SASPilotScreenTimes.py) times how long each advisor tab takes to open in a running game, and how much of it is Python, the DLL and the EXE; `--only BATTLES` also lists the functions that take one tab's time.
- [`SASPilotMinimapCheck.py`](/LLM_Helpers/saspilot/SASPilotMinimapCheck.py) repeats the steps that once left the Military Advisor's Map tab without its minimap (KI#129) and says whether it is drawn after each; run it after a change to that advisor's tabs.
- [`SASPilotSevopediaAudit.py`](/LLM_Helpers/saspilot/SASPilotSevopediaAudit.py) reads every Sevopedia page and chart through `pediapage` in a running game, in about 16 seconds, and names those that fail, are empty or hold a value without what it is about; rerun it after changing a page. `--leads` also lists links that are not returned and XML fields no page shows, to look into by hand.
- [`SASPilotSwapCompare.py`](/LLM_Helpers/saspilot/SASPilotSwapCompare.py) checks that a refactor of the game files left every reply as it was: it runs a list of read commands in a running client, swaps in the old copies of the files, which the game reloads without a restart, runs them again, puts the current files back and diffs the replies, tracebacks left out.
  - Written for the `SASPilotTechs.py` move on 2026-11-28: 18 commands, the play role's refusals under fog included, gave identical replies, while each traceback named its own file, so both versions had run. A field renamed in the old copy was reported, from just before the change.
  - It waits until `ping`'s `sourceDigest`, the MD5 of the `SASPilotCore.py` the game runs, shows the swap: `Assets/Python/SASPilot.py` checks that file only every 20 ticks, so the first request after a swap could still meet the replaced version.
  - From Codex's review: the first wait watched `ping`'s `loads`, which counts save loads, and timed out; files go back before any request; one client is pinned; orders are refused, as they would run twice.
  - From his second: replies are compared as the game gave them, through the client's `request`, as two identical timeouts had read as the same reply; a client that does not answer stops the run; and no reload is waited for when the old core is identical to the current one.
  - Used again the same day for the `SASPilotMilitary.py` and `SASPilotPolicy.py` moves: 14 and 7 replies identical.
  - Files go into the game folder through a temporary copy renamed over the target: a plain copy empties the file first, and the game once loaded the empty core between, which a check in `Assets/Python/SASPilot.py`'s loader now refuses (a module without a callable `poll` and `aroundMainInterfaceBuild` no longer replaces the one serving). A failed restore tries every file and names where the current versions are kept (Codex's review).
  - Reads that remember what they showed can differ between the two passes without any change: `turn` leaves out messages it showed and takes the queued notices, and `reminders` compares trade offers against a baseline it updates at each call. Rerun such a command alone, or several times, before reading a difference as a regression (the turn-flow move, 2026-11-28).
- [`SASPilotCityScreenAudit.py`](/LLM_Helpers/saspilot/SASPilotCityScreenAudit.py) walks one city's controls through the UI as a player does: `uiselect city=` opens its screen, its build buttons (`BottomButtonList`) are compared with the `city` command's options, one is pressed by name, the queue is read back, the pressed order is taken out again with `dequeue` (unless `--keep`) and the screen is closed, on every path.
  - A lasting check, rerun after a UI or command change like the tab audit, whose name it follows; first named `SASPilotCityRoute.py`, renamed the same day as "route" means a road or a trade route in Civ4.
  - Written on 2026-11-28 as the first audit that acts, after the tab audit, which showed that every screen opens and reads but not that an agent can go from "this city needs a Worker" to a queued Worker by the UI alone; `--city`, `--item` and `--out` pick the city, the button and a JSON report.
  - A plain press replaces the current order only while no production is invested in it, and otherwise puts the new one first and keeps the queue, as K-Mod's `CvGame::cityPushOrder` does: Aachen, with none, had its Worker replaced by a Settler, while Vienna, with 211, got its Aqueduct before its Stealth Bomber. The press step reports `productionBefore` beside both queues.
- [`SASPilotSweep.py`](/LLM_Helpers/saspilot/SASPilotSweep.py) runs `unit` on every unit and `city` on every city of the running game and lists the failures, as a regression check after a DLL or command change; `--commands unit` limits it, and `--player` sweeps another player's under the all role.
  - It prints the player, fog mode and role first: with fog on, another player's units and cities are read only as far as our team sees them (Codex's review).
  - `unit` asks the game about every mission with no target, which a player's clicks never do, and on 2026-11-20 it raised "unidentifiable C++ exception" for units in cities on a turn-402 save: inherited checks read past the map ([KI#1091.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1091.3)).
  - Begun as a shell loop typed by hand twice; on the same save, 69 of 108 units failed with the old DLL and none with the fixed one.
- [`SASPilotLanGame.py`](/LLM_Helpers/saspilot/SASPilotLanGame.py) starts a LAN game between two Civ4 clients on this computer with no click by hand: two clients at the main menu (`--layout gathered` or `split`), the older one hosting, the other joining through the LAN lobby, each slot set with Ready (`--host-civ`, `--guest-leader` and so on), Launch, then both process IDs and active players as JSON.
  - It checks that each client sees both slots as set, as the guest joins the lobby's first game, which could be another on the LAN, and prints the launch steps' output when the game did not start (Codex's review).
  - `--setting KEY=VALUE`, repeated, writes the host's game settings before the guest joins, such as `worldsize=WORLDSIZE_SMALL` or `option=GAMEOPTION_NO_BARBARIANS,on=1`, as the host's setup reaches each client when it joins and a later write would stay on the host; it then checks that both launched games have the same settings.
  - Written on 2026-12-02 after the same twenty commands were typed by hand three times, for the slot sync, the autosave clash ([KI#996.2](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-996.2)) and the network orders; the steps and their pitfalls are in the SASPilot Guide's [A LAN game](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#a-lan-game), and what each client may order in [Actions in a network game](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#actions-in-a-network-game).
- [`SASPilotMenuAudit.py`](/LLM_Helpers/saspilot/SASPilotMenuAudit.py) lists how SASPilot covers each control of every main-menu screen in the UI map: a `menugo` route or click, a command, out of scope or a gap, each with how or why; it fails on a control or table row that does not match, so a newly mapped control cannot go unnoticed. `--kind gap` lists the gaps, and `--pid` walks a client at the main menu to every screen with `menugo to=` and checks the EXE's screen read names it.
  - `--keys` with `--pid` also posts Esc and Enter on each screen and checks each acts as its Go Back or OK, and that the map's `"key"` fields, which `menugo` presses instead of clicking, match what worked.
  - Written on 2026-12-02 when the user asked whether the main menu was fully covered, which had been known only by chance; its first run found the GOG Multiplayer menu's Direct IP entry missing from the map, made on Steam. See [What the menu covers](/_1_AdvCiv-SAS/Docs/Modding_Resources/README_SASPilot.md#what-the-menu-covers).

```bash
python LLM_Helpers/saspilot/SASPilotReplay.py LLM_Helpers/saspilot/sequences/fogplay_t115_core.json
```

## General notes for future LLM helpers

- Prefer small, reviewable, single-purpose scripts.
- Keep generated output in `LLM_Helpers\outputs` when possible.
- Do not claim a helper is safe for broad directory sweeps unless it was tested that way.
- Explain whether a script edits files, prints reports, or only suggests changes.
- When editing source files, always preserve behavior first and readability second.
- When output is only a report, optimize for clarity and usefulness rather than runtime compatibility.
