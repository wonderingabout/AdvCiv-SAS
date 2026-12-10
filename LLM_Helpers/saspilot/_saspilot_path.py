#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# <!-- custom: Imported first by the helpers in this folder: puts SASPilot/, where SASPilotClient.py lives, on the import path, and names the repository and SASPilot folders.
# Why: these helpers sat beside SASPilotClient.py in SASPilot/ until 2026-11-28, when they moved here, as they are tools agents built on SASPilot rather than its machinery (the user's idea, Codex's grouping); a script's own folder is on its import path, the client's no longer is.
# The repository is found by walking up to LLM_Helpers, not by a fixed number of parents, so a move between folders keeps working (LLM_Helpers/README.md). (Claude code Opus 5.5 + GPT-6.2-Sol) -->

# <!-- custom: sys for the import path; Path to walk up from this file. (Claude code Opus 5.5) -->
import sys
from pathlib import Path

HELPERS = next(parent for parent in Path(__file__).resolve().parents if parent.name == "LLM_Helpers")
REPO = HELPERS.parent
SASPILOT = REPO / "SASPilot"
if str(SASPILOT) not in sys.path:
	sys.path.insert(0, str(SASPILOT))
