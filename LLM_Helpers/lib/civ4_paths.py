# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

import os
from pathlib import Path

# <!-- custom: Where the Civ4 install and its user folder are, for every script that needs them.
# Before (2026-12-02) each script worked them out itself: desktop_windows.py held Steam's folder and found the install from the repository's place, art_preview.py, civ4_assets.py and inherited_files.py each took the repository's parents, debug_dll.py spelled out GOG's folder, repository_hygiene.py Steam's, and eight scripts spelled out My Games.
# Moving the mod from Steam to GOG would have meant finding each one, so they now read this module, and a later move needs no script change. (Claude code Opus 5.5) -->
# <!-- custom: In LLM_Helpers/lib/, not .github/workflows/lib/ where it began the same day: .github is left out of player and GitHub ZIP downloads, so SASPilotClient.py, desktop_windows.py, run_autoplay.py and 11 other shipped tools failed at import there; the audit of what SASPilot runs where found it, and CI imports it from here.
# shipped_checkout_imports.py now fails a shipped tool reaching into .github without saying why. (Claude code Opus 5.5 + GPT-6.2-Sol) -->

REPO_ROOT = Path(__file__).resolve().parents[2]
EXE_NAME = "Civ4BeyondSword.exe"
STEAM_BTS_DIR = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword")
GOG_BTS_DIR = Path(r"C:\Program Files\GOG Galaxy\Games\Civilization IV Complete\Civ4\Beyond the Sword")


# <!-- custom: SAS_CIV4_DIR if set, else the install whose Mods folder holds this repository, else GOG's, the development install from 2026-12-02.
# The repository's real path decides, so a junction to it in another install's Mods does not count.
# Tools taking --civ4-dir still override it per run.
# A clone outside any install first fell back to GOG always, which Codex's review found pointed a Steam-only machine at a missing install; it now takes GOG's if installed, else Steam's if installed, else GOG's. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def bts_dir():
	override = os.environ.get("SAS_CIV4_DIR")
	if override:
		return Path(override)
	mods = REPO_ROOT.parent
	if mods.name.lower() == "mods" and (mods.parent / EXE_NAME).is_file():
		return mods.parent
	for candidate in (GOG_BTS_DIR, STEAM_BTS_DIR):
		if (candidate / EXE_NAME).is_file():
			return candidate
	return GOG_BTS_DIR


# <!-- custom: BTS_DIR is the Beyond the Sword folder, which holds the EXE and Mods; CIV4_ROOT is the folder above it, which holds vanilla's Assets and Warlords. (Claude code Opus 5.5) -->
BTS_DIR = bts_dir()
CIV4_ROOT = BTS_DIR.parent
MODS_DIR = BTS_DIR / "Mods"

# <!-- custom: Windows' Documents folder, as Civ4 and BUG's BugPath.py find it, which a user can move away from the home folder: the tools assumed home\Documents, so a moved one would have hidden the logs, saves and SASPilot's mailbox from them (Codex's review, 2026-12-02).
# SHGetFolderPathW with CSIDL_PERSONAL (5) returns it; outside Windows, as on CI's Linux runners, or if the call fails, home\Documents stays. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
def documents_dir():
	if os.name == "nt":
		import ctypes
		buffer = ctypes.create_unicode_buffer(260)
		if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buffer) == 0 and buffer.value:
			return Path(buffer.value)
	return Path.home() / "Documents"


# <!-- custom: Both installs share this user folder, so the logs, saves, screenshots and CivilizationIV.ini are the same whichever game runs. (Claude code Opus 5.5) -->
USER_DIR = documents_dir() / "My Games" / "beyond the sword"
LOGS_DIR = USER_DIR / "Logs"
