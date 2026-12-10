#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: A Python binding file near VC2003's debug-information limit may not grow: one more .def in CyCityInterface1.cpp, at 404 live ones, failed the Debug-opt build with C1067, "debug information module size exceeded" (2026-11-29), and one more than 369 did in CyGameInterface.cpp on the SASPilot branch (2026-12-03).
# CI cannot measure debug information without compiling, and the .def count is only a proxy, so a file is taken as full from SAFE_DEFS, below the lowest count that failed; a new binding then goes to the class's next numbered file, such as CyCityInterface2.cpp.
# Two files were listed by hand until 2026-12-03, each after its build had failed; the user asked whether the check could find them itself. See KI#38.8. (Claude code Opus 5.5) -->

# <!-- custom: argparse parses the options, os reads GitHub's environment, pathlib finds the files, re counts the bindings, sys reports the result. (Claude code Opus 5.5) -->
import argparse
import os
from pathlib import Path
import re
import sys

# <!-- custom: git_context gives the commit to compare with and its files, as for the other change checks. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from git_context import ensure_base, git_text, has_commit, run_git

ROOT = Path(__file__).resolve().parents[4]
DLL = Path("CvGameCoreDLL")
# <!-- custom: Whitespace-tolerant, counted after C++ comments are blanked, so a commented-out .def does not count and ".def (" does (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
DEF = re.compile(r"\.def\s*\(")
COMMENT = re.compile(r"//[^\n]*|/\*.*?\*/", re.DOTALL)
# <!-- custom: The classes a file binds; the CyInfoInterface files bind many, so their types weigh differently (CyInfoInterface3.cpp built with 562 on the SASPilot branch) and they are left out. (Claude code Opus 5.5) -->
BOUND = re.compile(r"python::class_<\s*(\w+)")
SAFE_DEFS = 350
# <!-- custom: CyGameInterface.cpp binds a second, small class beside CyGame, and the CyInfoInterface files 14 or more. (Claude code Opus 5.5) -->
MAX_CLASSES = 3


def def_count(text):
	return len(DEF.findall(COMMENT.sub("", text)))


def next_file(name):
	# <!-- custom: CyCityInterface1.cpp's bindings go on in CyCityInterface2.cpp, and CyGameInterface.cpp's in CyGameInterface2.cpp. (Claude code Opus 5.5) -->
	match = re.fullmatch(r"(Cy\w+?Interface)(\d*)\.cpp", name)
	return "%s%d.cpp" % (match.group(1), int(match.group(2) or 1) + 1)


# <!-- custom: old_count is the fewest bindings the file held before this change, 0 for a new file. (Claude code Opus 5.5) -->
def size_errors(name, text, old_count):
	if len(set(BOUND.findall(COMMENT.sub("", text)))) > MAX_CLASSES:
		return []
	count = def_count(text)
	if count <= max(SAFE_DEFS, old_count):
		return []
	return ["%s has %d .def bindings and was near the compiler's debug-information limit (C1067) before; put new bindings in %s, a new file if it does not exist. See KI#38.8." % (DLL / name, count, next_file(name))]


def default_branch_base():
	for ref in ("origin/HEAD", "origin/main"):
		if has_commit(ROOT, ref):
			merge_base = run_git(ROOT, "merge-base", ref, "HEAD", check=False)
			if merge_base.returncode == 0:
				return merge_base.stdout.decode("ascii").strip()
	return None


def renamed_from(base):
	# <!-- custom: New path to old path, for the binding files Git sees as renamed since the base, the working tree included. (Claude code Opus 5.5) -->
	result = run_git(ROOT, "diff", "--name-status", "-M", base, "--", DLL.as_posix(), check=False)
	renamed = {}
	for line in result.stdout.decode("utf-8", errors="replace").splitlines():
		fields = line.split("\t")
		if fields[0].startswith("R") and len(fields) == 3:
			renamed[fields[2]] = fields[1]
	return renamed


def main():
	parser = argparse.ArgumentParser(description="Fail when a Python binding file near VC2003's debug-information limit (C1067) gains a .def. See KI#38.8.")
	parser.add_argument("--base-ref")
	parser.add_argument("--event-name", default=os.environ.get("GITHUB_EVENT_NAME", "local"))
	args = parser.parse_args()
	# <!-- custom: A new branch's push gives no commit to compare with, so the newest commit it shares with the default branch stands in; only the parent was compared at first, which let an earlier commit of that push enlarge a full file (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	base = ensure_base(ROOT, args.base_ref, args.event_name) or default_branch_base() or ensure_base(ROOT, None, args.event_name)
	if base is None:
		print("PASS Python binding file size (no commit to compare with)")
		return 0
	renamed = renamed_from(base)
	errors = []
	for path in sorted((ROOT / DLL).glob("Cy*Interface*.cpp")):
		name = "%s/%s" % (DLL.as_posix(), path.name)
		# <!-- custom: The base is read under the file's old name when Git sees a rename, as an unchanged renamed file looked grown from zero; HEAD is counted too, so a file that shrank in the last commit may not grow back in the working tree (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		old_counts = [def_count(old_text) for old_text in (git_text(ROOT, base, renamed.get(name, name)), git_text(ROOT, "HEAD", name)) if old_text is not None]
		errors += size_errors(path.name, path.read_text(encoding="utf-8", errors="replace"), min(old_counts or [0]))
	if errors:
		print("FAIL Python binding file size")
		for error in errors:
			print("  - " + error)
		return 1
	print("PASS Python binding file size")
	return 0


if __name__ == "__main__":
	sys.exit(main())
