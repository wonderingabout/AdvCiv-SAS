#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: a shipped Python tool that reaches into .github/, which downloads leave out, says why with a ci_checkout_only: note.

# <!-- custom: .gitattributes export-ignores .github/, so player archives and GitHub's ZIP downloads have no CI code, while LLM_Helpers/ and SASPilot/ ship.
# On 2026-12-02 civ4_paths.py, added that morning in .github/workflows/lib/, was imported by SASPilotClient.py, desktop_windows.py, run_autoplay.py and 11 other shipped tools, so each failed at import from a download; it moved to LLM_Helpers/lib/.
# simple_game_scripts.py had hit the same trap on 2026-11-12 (KI#1082), and nothing caught the second time.
# Some tools need the checkout by design, such as those loading a CI check or reading Git history, so a path into .github/ passes with a ci_checkout_only: note saying why, and an unexplained one fails.
# Codex suggested starting the tools from an archive copy instead; that needs Windows for desktop_windows.py and a list of tools to keep, while this reads every shipped file on any runner. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
# <!-- custom: The shipping-file list and the marker spelling are shared with exe_internals_placement.py and the other checks. (Claude code Opus 5.5) -->
sys.path.insert(0, str(ROOT / ".github" / "workflows" / "build" / "exe_patches"))
sys.path.insert(0, str(ROOT / ".github" / "workflows" / "lib"))
from exe_internals_placement import shipping_files
from ci_markers import CHECKOUT_ONLY

# <!-- custom: A string starting with .github as a path, such as ".github" / "workflows" or ".github/workflows/build/...", on a line that is not a comment; prose naming .github in a comment or message does not run. (Claude code Opus 5.5) -->
GITHUB_PATH = re.compile(r"""['"]\.github(?:['"/\\]|$)""")


def check(repo: Path) -> list[str]:
	failures = []
	for rel in shipping_files(repo):
		if not rel.endswith(".py"):
			continue
		text = (repo / rel).read_text(encoding="utf-8", errors="replace")
		if CHECKOUT_ONLY in text:
			continue
		for number, line in enumerate(text.splitlines(), 1):
			if not line.lstrip().startswith("#") and GITHUB_PATH.search(line):
				failures.append("%s:%d: a shipped tool reaches into .github/, which downloads leave out; move what it needs out of .github (as civ4_paths.py went to LLM_Helpers/lib), or say why it needs the checkout with a '%s' comment" % (rel, number, CHECKOUT_ONLY))
	return failures


def main() -> int:
	parser = argparse.ArgumentParser(description="Check that shipped Python tools do not reach into .github/ without saying why.")
	parser.add_argument("--repo-root", type=Path, default=ROOT)
	args = parser.parse_args()
	failures = check(args.repo_root)
	if failures:
		print("FAIL shipped tools reaching into .github")
		for failure in failures:
			print("  - " + failure)
		return 1
	print("PASS shipped tools reaching into .github")
	return 0


if __name__ == "__main__":
	sys.exit(main())
