#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: an XML file keeps each custom explanation once; its copies point to it.
# <!-- custom: CIV4HandicapInfo.xml gained the same three-sentence iUnitUpgradePercent comment on all 11 handicaps (KI#962.2), and a count found 126 more such copies in XML data, such as "Building this on Marsh drains it first, ..." on 12 Builds: each repeat must be read in full to see it says nothing new, and a later edit to one leaves the others stale.
# The first copy keeps the full text, and the others point to it, such as "was 50; see HANDICAP_ROOKIE's iAIUnitUpgradePercent and KI#962.2.", which still shows at a glance that the value changed.
# Only comments a change adds are judged: the repeats left in the repository are short "was X" notes, existing pointers and pairs such as a unit and its unique unit, which read fine (the user, 2026-12-06). See KI#1111. (Claude code Opus 5.5) -->

# <!-- custom: argparse reads the range options, pathlib finds the repository, re finds the comments, sys reports the result and loads the shared Git context. (Claude code Opus 5.5) -->
import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
# <!-- custom: The same base resolution and historical-text decoding as the other change-range checks. (Claude code Opus 5.5) -->
import git_context

ROOT = Path(__file__).resolve().parents[4]
COMMENT = re.compile(r"<!-- custom:(.*?)-->", re.S)
CREDIT = re.compile(r"\s*\([^()]*\)\s*$")
# <!-- custom: A pointer names where the full text is, with "see", so it may repeat; the comments marking each place a fix touched are in C++ and Python, which this check does not read. (Claude code Opus 5.5) -->
POINTER = re.compile(r"\b[Ss]ee\b")
MIN_WORDS = 8
SKIPPED = ("LLM_Helpers/context/",)


def custom_comments(text):
    found = []
    for match in COMMENT.finditer(text):
        body = " ".join(match.group(1).split())
        found.append((body, text.count("\n", 0, match.start()) + 1))
    return found


def repeat_errors(path, old_text, new_text):
    # <!-- custom: A body counts as added when the file holds more copies of it than before, so moving or rewording an existing repeat passes, and a new copy of an old explanation fails. (Claude code Opus 5.5) -->
    old_counts = {}
    for body, _line in custom_comments(old_text or ""):
        old_counts[body] = old_counts.get(body, 0) + 1
    lines = {}
    for body, line in custom_comments(new_text):
        lines.setdefault(body, []).append(line)
    errors = []
    for body, where in lines.items():
        if len(where) < 2 or len(where) <= old_counts.get(body, 0) or POINTER.search(body) or len(CREDIT.sub("", body).split()) < MIN_WORDS:
            continue
        for line in where[1:]:
            errors.append("%s:%d: repeats the custom comment at line %d; keep the full text there and point to it here, such as \"was 50; see HANDICAP_ROOKIE's iAIUnitUpgradePercent and KI#962.2.\"" % (path, line, where[0]))
    return errors


def changed_xml(repo, base):
    names = git_context.run_git(repo, "diff", "--name-only", "--diff-filter=AM", base, "HEAD", "--", "*.xml").stdout.decode("utf-8").splitlines()
    return [name for name in names if not name.startswith(SKIPPED)]


def main():
    parser = argparse.ArgumentParser(description="Fail when a change copies a custom XML comment of eight words or more that the file already holds, rather than pointing to it.")
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--base-ref")
    parser.add_argument("--event-name")
    args = parser.parse_args()
    repo = args.repo_root.resolve()
    base = git_context.ensure_base(repo, args.base_ref, args.event_name)
    if base is None:
        print("PASS repeated XML comments (no base commit to compare with)")
        return 0
    errors = []
    for name in changed_xml(repo, base):
        new_text = git_context.git_text(repo, "HEAD", name)
        if new_text is not None:
            errors.extend(repeat_errors(name, git_context.git_text(repo, base, name), new_text))
    for error in errors:
        print("ERROR: " + error)
    if errors:
        print("FAIL repeated XML comments (%d)" % len(errors))
        return 1
    print("PASS repeated XML comments")
    return 0


if __name__ == "__main__":
    sys.exit(main())
