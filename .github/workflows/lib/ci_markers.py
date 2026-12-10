# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: The markers a commit message carries to state an intent the change alone cannot show; the checks still run and verify the change against it, unlike GitHub's [skip ci], which silences them.
# They were plain phrases before (2026-11-22): "Update DLL", taken from base AdvCiv's commits, "Edit dev log" and "Convert line endings", each in its own check, and a squash-merge intent read from "(draft)" in commit titles.
# The user wanted one recognizable family and one spelling per intent, so each is now one bracketed token, greppable as "[ci_", and kept here once for every check that reads it. (Claude code Opus 5.5) -->
UPDATE_DLL = "[ci_update_dll]"
EDIT_DEV_LOG = "[ci_edit_dev_log]"
CONVERT_LINE_ENDINGS = "[ci_convert_line_endings]"
SQUASH_PR = "[ci_squash_pr]"
# <!-- custom: Opens a reason closed by "]", such as [ci_data_no_sgr: a UI-only flag], for a commit adding data to the save that SASGameRecord needs not log; see build/diagnostics/sgr_saved_data.py. (Claude code Opus 5.5) -->
DATA_NO_SGR = "[ci_data_no_sgr:"

# <!-- custom: The markers a source comment carries to state why a line is a handled exception to a check; kept here too since 2026-11-25, so one file lists every token CI reads and ci_markers_listed.py can require each in the workflows README.
# They grew apart, each check choosing its own: resource-cache-direct: (2026-10-20), sas-ci-string-compare-exemption: (2026-11-16) and ci_define_uncached:, which the user asked to be specific, as generic words such as "Not cached:" can appear in any prose and exempt a line unnoticed. (Claude code Opus 5.5) -->
RESOURCE_CACHE_DIRECT = "resource-cache-direct:"
STRING_COMPARE_EXEMPTION = "sas-ci-string-compare-exemption:"
DEFINE_UNCACHED = "ci_define_uncached:"
# <!-- custom: A module-level call whose define reads cannot run at import, for the reason given, such as CvEventInterface's initAfterReload(), whose reads sit behind BugInit.init(), which does not succeed while the game is still initializing; python_define_reads_import.py does not follow it (2026-11-26). See KI#128.6. (Claude code Opus 5.5) -->
IMPORT_CALL = "ci_import_call:"
# <!-- custom: A module that holds plain values only and imports nothing, such as SASMagicNumbers.py and SASSessionTunables.py, so any module can import it at any time; python_pure_modules.py keeps it so. (Claude code Opus 5.5) -->
PURE_MODULE = "ci_pure_module:"
# <!-- custom: A shipped tool that needs the repository checkout by design, such as one loading a CI check or reading Git history, for the reason given; shipped_checkout_imports.py fails any other shipped tool reaching into .github/, which downloads leave out (2026-12-02). (Claude code Opus 5.5) -->
CHECKOUT_ONLY = "ci_checkout_only:"
# <!-- custom: A number in the EXE's address range that is not an EXE address, such as a DDS pixel mask, for the reason given; exe_internals_placement.py read gamefont_tga.py's red mask 0x00FF0000 as one (2026-12-08). (Claude code Opus 5.5) -->
NOT_EXE_INTERNALS = "ci_not_exe_internals:"
# <!-- custom: An image shown again in the same document on purpose, such as a screenshot in its own section and again in a gallery of every advisor; markdown_images.py fails any other repeat (the user, 2026-12-07). (Claude code Opus 5.5) -->
IMAGE_REPEAT = "ci_image_repeat:"
# <!-- custom: A bare number in new code is right as it is, for the reason given; bare_numbers.py asks for an enum or a setting otherwise. (Claude code Opus 5.5) -->
BARE_NUMBER = "ci_bare_number:"
# <!-- custom: A Sevopedia EXPAND or CLOSE button drawn without place_expand_button or place_close_button on purpose, for the reason given; sevopedia_expanded_panel_buttons.py fails any other (2026-12-10). (Claude code Opus 5.5) -->
EXPANDED_PANEL_BUTTON_DIRECT = "ci_expanded_panel_button_direct:"
