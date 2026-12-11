# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Magic numbers and numeric constants only.
# Values do not need to be shared to live here; a named home is useful when the number would otherwise be obscure, collision-prone, or likely to drift.
# Keep this module import-free so maps, advisors, Sevopedia, and utility modules can import it without pulling in CvPythonExtensions, CyGlobalContext, screen helpers, or SASUtils runtime state.
# Prefix exports with SAS_MAGIC_ to reduce accidental global-name collisions in files that use from-module import-star. (GPT-5.5) -->
# <!-- custom: ci_pure_module: python_pure_modules.py now checks the import-free rule above, as it does for SASSessionTunables.py. (Claude code Opus 5.5) -->

# <!-- custom: WIDGET_PYTHON data1 routing IDs used by Sevopedia and cross-screen pedia jumps such as Tech Chooser Build links.
# Keep these unique across pedia handlers; data1 selects the route and data2 carries the actual item/action payload.
# These were originally split between SevoPediaMain.py and SevoPediaLeader.py; centralizing them here avoids local magic IDs and duplicate aliases. (Claude Opus 4.5 / Claude code Sonnet 4.6 / Claude code Opus 4.7 / GPT-5.5) -->
# <!-- custom: 6798 (Builds) and 6799 (Traits) were WIDGET_PYTHON jump IDs; both now use native DLL widgets. See KI#113. (Claude code Opus 5.5) -->
SAS_MAGIC_PEDIA_PYTHON_MOVIE_ENTRY = 6800
SAS_MAGIC_PEDIA_PYTHON_MOVIE_PLAY = 6801
SAS_MAGIC_PEDIA_PYTHON_MUSIC_ENTRY = 6802
SAS_MAGIC_PEDIA_PYTHON_MUSIC_PLAY = 6803
SAS_MAGIC_PEDIA_PYTHON_CHART_LOG = 6804
SAS_MAGIC_PEDIA_PYTHON_LEADER_ATTITUDE = 6805
SAS_MAGIC_PEDIA_PYTHON_LEADER_ACTION = 6806
SAS_MAGIC_PEDIA_PYTHON_HISTORY_EXPAND = 6807
SAS_MAGIC_PEDIA_PYTHON_CONTENT_EXPAND = 6808
SAS_MAGIC_PEDIA_PYTHON_CONTENT_RELOAD = 6809
# <!-- custom: Sevopedia leader era art preview buttons (default/"D" + per-era index buttons).
# Routed via SevoPediaMain.handleInput -> applyLeaderEra. (Claude code Sonnet 4.6 / GPT-5.5) -->
SAS_MAGIC_PEDIA_PYTHON_LEADER_ERA = 6810
# <!-- custom: 6811 (Votes) and 6812 (Event Triggers) were WIDGET_PYTHON jump IDs; both now use native DLL widgets. See KI#113. (Claude code Opus 4.7 / GPT-5.5 + GPT-6.1-Sol + Claude code Opus 5.5) -->
SAS_MAGIC_PEDIA_PYTHON_GAME_PLAYER_ID_PREV = 6813
SAS_MAGIC_PEDIA_PYTHON_GAME_PLAYER_ID_NEXT = 6814
SAS_MAGIC_PEDIA_PYTHON_SEARCH_KEY = 6815
# <!-- custom: Sevopedia expanded-text playground controls use separate IDs for panel style, background DDS, and text color so their signed iData2 cycle deltas don't collide with expand/close dispatch. See KI#128. (Claude code Opus 4.7 + GPT-5.5) -->
SAS_MAGIC_PEDIA_PYTHON_PANEL_STYLE_CYCLE = 6816
SAS_MAGIC_PEDIA_PYTHON_BACKGROUND_CYCLE = 6817
SAS_MAGIC_PEDIA_PYTHON_TEXT_COLOR_CYCLE = 6818
# <!-- custom: The leader page's AI Personality Panel EXPAND (data2 1) and CLOSE (data2 0). (Claude code Opus 5.5) -->
SAS_MAGIC_PEDIA_PYTHON_LEADER_AI_EXPAND = 6819
# <!-- custom: The religion and civic pages' Favorites EXPAND (data2 1) and CLOSE (data2 0); one ID serves both, as only one category is shown at a time.
# The two views look different, a column per religion or a column per civic option, but the ID names the panel's button and its action, while SevoPediaMain routes it to the current page, which owns its layout and its bFavoritesExpanded; the user asked whether one ID per page would be cleaner, and Codex agreed to keep one (2026-12-05).
# The Sevopedia's rule is one ID per kind of panel, shared across categories, as SAS_MAGIC_PEDIA_PYTHON_HISTORY_EXPAND is; kinds that can be on one page at once need distinct IDs, as the religion page's Background and Favorites, or the leader page's Background, leaderhead and AI Personality Panel.
# The ID names no page, so it opens the Favorites view of the page shown, not of another category. See KI#1126.3. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
SAS_MAGIC_PEDIA_PYTHON_FAVORITES_EXPAND = 6820

# <!-- custom: Sevopedia Movie/Music packed-key type IDs.
# They are payload discriminators used by SevoPediaMain pack/unpack helpers and by Movie/Music pages, so keep them beside the WIDGET_PYTHON routing IDs instead of as SevoPediaMain instance fields. (GPT-5.5) -->
SAS_MAGIC_PEDIA_MOVIE_TYPE_VICTORY = 1
SAS_MAGIC_PEDIA_MOVIE_TYPE_WONDER = 2
SAS_MAGIC_PEDIA_MOVIE_TYPE_PROJECT = 3
SAS_MAGIC_PEDIA_MOVIE_TYPE_RELIGION = 4
SAS_MAGIC_PEDIA_MOVIE_TYPE_ERA = 5
SAS_MAGIC_PEDIA_MOVIE_TYPE_CORPORATION = 6
SAS_MAGIC_PEDIA_MUSIC_TYPE_TECH = 1
SAS_MAGIC_PEDIA_MUSIC_TYPE_ERA = 2
SAS_MAGIC_PEDIA_MUSIC_TYPE_LEADER = 3
SAS_MAGIC_PEDIA_MUSIC_TYPE_CIV = 4
SAS_MAGIC_PEDIA_MUSIC_TYPE_SCRIPT = 5
SAS_MAGIC_PEDIA_MUSIC_TYPE_SCRIPT_3D = 6
