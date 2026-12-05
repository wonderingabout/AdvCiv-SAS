#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: Every define the docs or the code comments name must exist, so a renamed or invented name cannot linger in prose: an SAS name quoted in backticks in Markdown, any upper-case name a doc calls a define, and any SAS name in a source comment.
# It exists when the current code has it: a define in the XML (the inherited ones too), a name in the code of the tracked sources (settings in SASSessionTunables.py, values in SASPilotHeuristics.py, code enums such as SAS_AUTOPLAY_END_VICTORY), or, for a plain mention, the start of one, as a log search key quotes the prefix of its rows; old names in the Deprecated rename table pass, as retired_global_define_names.py checks those on its own.
# A family such as `SAS_CULT_VICT_*` must match at least one.
# The known names come from code only, every comment left out, and not from tests or reference copies: a stale or invented name written there would otherwise vouch for itself.
# Why (the user, 2026-11-29): three Main Changes Guide entries had named CONVENIENCE_HUMAN defines for settings named SAS_HUMAN_*, a name no define ever had, and nothing caught it; a subagent naming the defines behind 60 tunable entries found it by reading each one.
# The user then asked for code comments too, and the first run found a disabled line in CvForeignAdvisor.py still naming self.SAS_ART_BUTTON_HILITE_SQUARE. (Claude code Opus 5.5) -->

# <!-- custom: argparse and sys give the CLI and exit status, fnmatch matches families, io and tokenize find Python's comments, pathlib and subprocess list the tracked files, re finds the names. (Claude code Opus 5.5) -->
import argparse
from fnmatch import fnmatchcase
import io
from pathlib import Path
import re
import subprocess
import sys
import tokenize

# <!-- custom: The historical records keep the names they had when written, as retired_global_define_names.py allows; shared from there so the two checks exempt the same files. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "xml"))
from retired_global_define_names import HISTORICAL_DIRECTORIES, HISTORICAL_FILES, load_retired_map

QUOTED = re.compile(r"`(SAS_[A-Z0-9_*]+)`")
# <!-- custom: Any upper-case name a doc calls a define, whatever its prefix and in either word order, hyphens allowed: the CONVENIENCE_HUMAN slip had no SAS_ prefix, so the SAS_ pattern alone would have missed the very case this check was written for (found while writing it); Codex's review added "the define `X`" and hyphenated names. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
CALLED_DEFINE = re.compile(r"`([A-Z][A-Z0-9_*-]+)` (?:XML |SAS |global )?defines?\b|\bdefines?:? `([A-Z][A-Z0-9_*-]+)`")
NAME = re.compile(r"\bSAS_[A-Z0-9_*]*[A-Z0-9*]")
# <!-- custom: Every define name in the XML, the inherited ones too, so "the `MIN_CITY_RANGE` define" passes as BtS's; read after the XML's comments are stripped, as a <DefineName> inside a comment is no define (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
DEFINE = re.compile(r"<DefineName>([A-Z][A-Z0-9_]*)</DefineName>")
XML_COMMENT = re.compile(r"<!--.*?-->", re.S)
SOURCE_SUFFIXES = (".cpp", ".h", ".py", ".xml")
# <!-- custom: Tests, fixtures and copies of other code: they may hold invented or old names, which must not certify a name as current (Codex reproduced a test fixture's name making a bogus doc reference pass).
# Their comments are still checked. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
NOT_CURRENT = ("LLM_Helpers/context/", ".github/workflows/tests/", "tests/", "_0_Legacy/")
# <!-- custom: Names written on purpose though no code has them, each with why; a new one belongs here only with a reason as plain. (Claude code Opus 5.5) -->
EXAMPLES = {
	"SAS_SCRAP_AI_ENABLED": "AGENTS.md's naming lesson: a rename proposed and rejected, never a define",
	"SAS_SCRAP_ABSOLUTELY_DISABLE": "AGENTS.md's naming lesson: the old name of SAS_SCRAP_AI_ABSOLUTELY_ON",
	"SAS_MAIN_UI_CITY_HIDE_PLOT_LIST": "AGENTS.md's naming lesson: the old name of SAS_MAIN_UI_CITY_SHOW_PLOT_LIST",
	"SAS_SGR_MAP_ASCII_OVERVIEW_1_SCALE_PCT": "the old name of SAS_SGR_MAP_ASCII_SCALE_1_PCT, quoted where the rename is explained",
	"SAS_TEMP_PROBE": "the EXE patches guide's marker for temporary probe code, a convention rather than a name",
	"SAS_MOD_DISPLAY_NAME": "ModName.cpp tells how it replaced this removed dependency (KI#110.2)",
	"SAS_PILOT_WATCH": "the environment variable SAS_PILOT_CONSOLE_ON replaced, named where that history is told",
	"SAS_EXE_PATCH_*": "rename_identifiers.py's example of a rename, the names before it",
	"SAS_EXE_PATCH_ON": "rename_identifiers.py's example of a rename, the names before it",
	"SAS_EXE_PATCH_SETUP_SCREEN": "rename_identifiers.py's example of a rename, the names before it",
	"SAS_UITEST_T403_SAS24_PANGAEA": "a WorldBuilder scenario file used to test SASPilot, not a define",
	"SAS_X_FONT": "audit_define_timing.py's placeholder for a family of font defines",
	"SAS_A": "cpp_define_reads_cached.py's placeholder in an example of the code it walks",
	"SAS_MAGIC_WORLDSIZE_*": "a retired family that worldsizes.py keeps from returning, named where that check is described",
	"SAS_ART_BUTTON_HILITE_SQUARE": "the attribute CvForeignAdvisor.py's disabled line used before the art moved to SASVisuals, named where that fix is told",
}


def get_default_repo_root() -> Path:
	return Path(__file__).resolve().parents[4]


def tracked(repo: Path) -> list[str]:
	return subprocess.run(["git", "ls-files"], cwd=repo, capture_output=True, text=True, check=True).stdout.splitlines()


def historical(name: str) -> bool:
	return name in HISTORICAL_FILES or name.startswith(HISTORICAL_DIRECTORIES)


def split_python(text: str) -> tuple[str, list[tuple[int, str]]]:
	# <!-- custom: Python's own tokenizer, so a comment after code on the same line is a comment too; the first version took only full-line comments, and a trailing one vouched for itself (Codex's review).
	# Python 2 code tokenizes too; a file it cannot read falls back to the # lines. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	code = []
	comments = []
	try:
		for token in tokenize.generate_tokens(io.StringIO(text).readline):
			if token.type == tokenize.COMMENT:
				comments.append((token.start[0], token.string))
			else:
				code.append(token.string)
		return (" ".join(code), comments)
	except (tokenize.TokenError, IndentationError, SyntaxError):
		lines = text.splitlines()
		return ("\n".join(line for line in lines if not line.strip().startswith("#")), [(i, line) for (i, line) in enumerate(lines, 1) if line.strip().startswith("#")])


def split_cpp(text: str) -> tuple[str, list[tuple[int, str]]]:
	# <!-- custom: A small scanner that knows string and character literals and both comment kinds, as a block comment's lines need not start with * (Codex reproduced one vouching for itself). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	code = []
	comments = []
	i = 0
	iLine = 1
	n = len(text)
	while i < n:
		c = text[i]
		if text.startswith("//", i):
			end = text.find("\n", i)
			end = n if end < 0 else end
			comments.append((iLine, text[i:end]))
			i = end
		elif text.startswith("/*", i):
			end = text.find("*/", i + 2)
			end = n if end < 0 else end + 2
			comments.append((iLine, text[i:end]))
			iLine += text.count("\n", i, end)
			i = end
		elif c in "\"'":
			j = i + 1
			while j < n and text[j] != c and text[j] != "\n":
				j += 2 if text[j] == "\\" else 1
			code.append(text[i:j + 1])
			i = j + 1
		else:
			if c == "\n":
				iLine += 1
			code.append(c)
			i += 1
	return ("".join(code), comments)


def split_source(name: str, text: str) -> tuple[str, list[tuple[int, str]]]:
	if name.endswith(".xml"):
		return (XML_COMMENT.sub("", text), [(text[:m.start()].count("\n") + 1, m.group(0)) for m in XML_COMMENT.finditer(text)])
	if name.endswith(".py"):
		return split_python(text)
	return split_cpp(text)


def exists(name: str, known: set[str], bExact: bool) -> bool:
	if name in EXAMPLES or name in known:
		return True
	if "*" in name or name.endswith("_"):
		pattern = name if "*" in name else name + "*"
		return bool([k for k in known if fnmatchcase(k, pattern)])
	# <!-- custom: A name a doc calls a define must be one exactly: "the `X` define" passed while only X_ON existed (Codex's review); a plain mention may be a prefix, as log search keys are. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	if bExact:
		return False
	return bool([k for k in known if k.startswith(name + "_")])


def main() -> int:
	parser = argparse.ArgumentParser(description="Check that every define the docs or the code comments name exists.")
	parser.add_argument("--repo-root", type=Path, default=get_default_repo_root())
	args = parser.parse_args()
	repo = args.repo_root
	files = tracked(repo)
	known: set[str] = set()
	comments: list[tuple[str, int, str]] = []
	for name in files:
		if not name.endswith(SOURCE_SUFFIXES) or name.startswith("LLM_Helpers/context/"):
			continue
		try:
			text = (repo / name).read_text(encoding="utf-8", errors="replace")
		except OSError:
			continue
		(code, fileComments) = split_source(name, text)
		if not name.startswith(NOT_CURRENT):
			known.update(NAME.findall(code))
			if name.endswith(".xml"):
				known.update(DEFINE.findall(code))
		if not historical(name):
			comments.extend([(name, iLine, comment) for (iLine, comment) in fileComments])
	(retired, errors) = load_retired_map(repo)
	known.update(retired)
	problems = []
	for name in files:
		if not name.endswith(".md") or historical(name):
			continue
		for (iLine, line) in enumerate((repo / name).read_text(encoding="utf-8").splitlines(), 1):
			called = set([a or b for (a, b) in CALLED_DEFINE.findall(line)])
			for quoted in sorted(set(QUOTED.findall(line)) | called):
				if not exists(quoted, known, quoted in called):
					problems.append("%s:%d: `%s` is no define, setting, heuristic or source name" % (name, iLine, quoted))
	for (name, iLine, comment) in comments:
		for mentioned in sorted(set(NAME.findall(comment))):
			if not exists(mentioned, known, False):
				problems.append("%s:%d: the comment names %s, which no code has" % (name, iLine, mentioned))
	for problem in errors + problems:
		print("  - " + problem)
	if errors or problems:
		print("FAIL define mentions: %d problem(s); fix or rename the mention, or, for a name written on purpose, add it to EXAMPLES with why" % (len(errors) + len(problems)))
		return 1
	print("PASS define mentions")
	return 0


if __name__ == "__main__":
	sys.exit(main())
