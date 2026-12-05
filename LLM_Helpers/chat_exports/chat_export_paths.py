# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Keep both transcript helpers on the same output path and let users configure it outside either script. (GPT-6.1-Sol) -->
# <!-- custom: re derives Claude Code's project folder name from the repository path. (Claude code Opus 5.5) -->
import os
from pathlib import Path
import re


configured_dir = os.environ.get("LLM_CHAT_EXPORT_DIR")
DEFAULT_EXPORT_DIR = Path(configured_dir).expanduser() if configured_dir else Path.home() / "Downloads" / "AdvCiv-SAS_LLM" / "llm_chat_exports"

# <!-- custom: Shared input locations too, so agents need not rediscover them: Claude Code keeps each session as <session-id>.jsonl under a per-project folder, which CLAUDE_CONFIG_DIR can relocate. (Claude code Opus 5.5) -->
# <!-- custom: Helpers now sit in LLM_Helpers folders named by job, so find the repo root from the LLM_Helpers folder instead of a fixed parent depth. (Claude code Opus 5.5) -->
REPO_ROOT = next(path for path in Path(__file__).resolve().parents if path.name == "LLM_Helpers").parent
claude_config_dir = os.environ.get("CLAUDE_CONFIG_DIR")
CLAUDE_PROJECTS_DIR = (Path(claude_config_dir).expanduser() if claude_config_dir else Path.home() / ".claude") / "projects"


def claude_project_dir(repo_root=REPO_ROOT):
    # <!-- custom: Claude Code names the folder after the repository path with every non-alphanumeric character replaced by "-"; checked against this repository's existing folder. (Claude code Opus 5.5) -->
    return CLAUDE_PROJECTS_DIR / re.sub(r"[^A-Za-z0-9]", "-", str(repo_root))


# <!-- custom: The repository moved from Steam's Mods to GOG's on 2026-12-02, which changed its project folder name, so the sessions before the move stayed in the old folder: --list then showed only the 2 sessions that had moved, out of 55.
# The app moves a session's log only when that session itself changes folder, so the old folder is read too, and a session found in both counts once, from its newest log. (Claude code Opus 5.5) -->
FORMER_REPO_ROOTS = [Path(r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\AdvCiv-SAS")]


def claude_session_logs(repo_root=REPO_ROOT):
    newest = {}
    for root in [repo_root] + FORMER_REPO_ROOTS:
        for path in claude_project_dir(root).glob("*.jsonl"):
            if path.name not in newest or path.stat().st_mtime > newest[path.name].stat().st_mtime:
                newest[path.name] = path
    return sorted(newest.values(), key=lambda path: path.stat().st_mtime)


def latest_claude_session(repo_root=REPO_ROOT):
    sessions = claude_session_logs(repo_root)
    if not sessions:
        raise SystemExit("No Claude Code session logs found in %s or the former repository paths' folders; pass the .jsonl or export ZIP explicitly." % claude_project_dir(repo_root))
    return sessions[-1]
