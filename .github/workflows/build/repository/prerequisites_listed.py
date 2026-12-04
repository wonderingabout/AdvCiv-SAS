#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: every third-party package the desktop Python imports is in LLM_Helpers/lib/prerequisites.py, and Python 2.4's path only there.

# <!-- custom: The list is what SASPilot's 'start' checks, so a package left out of it could go missing unseen, as orjson did in a Python upgrade (the user's idea, 2026-12-04). (Claude code Opus 5.5) -->
# <!-- custom: argparse and sys for the command line, ast finds the imports, pathlib reads the files and subprocess asks Git for them. (Claude code Opus 5.5) -->
import argparse
import ast
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[4]
PREREQUISITES = "LLM_Helpers/lib/prerequisites.py"
# <!-- custom: The game's own Python, run by Civ4's 2.4, and kept sources that nothing here runs. (Claude code Opus 5.5) -->
NOT_DESKTOP = ("Assets/", "PrivateMaps/", "SASPilot/game/", "SASPilot/checks/", "LLM_Helpers/context/", "_0_Legacy/", "_1_AdvCiv-SAS/")
# <!-- custom: pip comes with Python, and build is this folder's parent, which a check test imports from. (Claude code Opus 5.5) -->
WITH_PYTHON = {"pip", "build"}
PYTHON24_PATH = "python24" + "/python.exe"


def imported(text: str) -> set[str]:
	names = set()
	for node in ast.walk(ast.parse(text)):
		if isinstance(node, ast.Import):
			names.update(alias.name.split(".")[0] for alias in node.names)
		elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
			names.add(node.module.split(".")[0])
	return names


def own_modules(names: list[str]) -> set[str]:
	# <!-- custom: Every Python file of the repository, the game's included, as some tools import those, and the folders with an __init__.py. (Claude code Opus 5.5) -->
	return {Path(name).stem for name in names} | {Path(name).parent.name for name in names if name.endswith("/__init__.py")}


def check(files: dict[str, str], listed: set[str], own: set[str]) -> list[str]:
	failures = []
	used = set()
	for name, text in sorted(files.items()):
		for module in sorted(imported(text) - sys.stdlib_module_names - own - WITH_PYTHON):
			used.add(module)
			if module not in listed:
				failures.append("%s imports %s, which %s does not list" % (name, module, PREREQUISITES))
		if name not in (PREREQUISITES, ".github/workflows/build/repository/prerequisites_listed.py") and PYTHON24_PATH in text.lower().replace("\\", "/"):
			failures.append("%s spells out Python 2.4's path; use prerequisites.PYTHON24" % name)
	failures += ["%s lists %s, which nothing imports" % (PREREQUISITES, module) for module in sorted(listed - used)]
	return failures


def main() -> int:
	parser = argparse.ArgumentParser(description="Check that every third-party package the desktop Python imports is in LLM_Helpers/lib/prerequisites.py.")
	parser.add_argument("--repo-root", type=Path, default=ROOT)
	args = parser.parse_args()
	root = args.repo_root
	names = subprocess.run(["git", "ls-files", "*.py"], cwd=root, capture_output=True, text=True, check=True).stdout.splitlines()
	files = {name: (root / name).read_text(encoding="utf-8") for name in names if not name.startswith(NOT_DESKTOP) and (root / name).is_file()}
	sys.path.insert(0, str(root / "LLM_Helpers" / "lib"))
	# <!-- custom: The list itself, from the folder the line above adds. (Claude code Opus 5.5) -->
	import prerequisites
	failures = check(files, {row[0] for row in prerequisites.PACKAGES}, own_modules(names))
	if failures:
		print("FAIL prerequisites listed")
		for failure in failures:
			print("  - " + failure)
		return 1
	print("PASS prerequisites listed: %d packages, %d files" % (len(prerequisites.PACKAGES), len(files)))
	return 0


if __name__ == "__main__":
	sys.exit(main())
