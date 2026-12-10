#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: KI#90.2 was first titled "inherited AdvCiv" from AdvCiv's copy alone, while the commit_diffs corpus showed the omission first in K-Mod's snapshot 4, which brought in BUG's Sevopedia: the label named only the last layer that kept it (the user's remark, 2026-12-10, who had pointed out such slips several times).
# So a KI added, or whose heading changes, and whose heading calls it inherited must show where it came from: a commit_diffs file, a commit hash, a practical number, a BBAI revision or the Civ4CE copy, as AGENTS.md's Source analysis asks.
# Diff-only: on 2026-12-10, 465 of the 733 KIs whose heading says inherited gave no such trace, written before this rule; they are left as they were rather than rewritten in bulk. (Claude code Opus 5.5) -->
# <!-- custom: argparse reads the range options, pathlib finds the repository, re splits the entries, sys exits, git_context resolves the base as the other documentation checks do. (Claude code Opus 5.5) -->
import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import git_context

ROOT = Path(__file__).resolve().parents[4]
DOCUMENT = "_1_AdvCiv-SAS/Docs/README_Known_Issues.md"
HEADING = re.compile(r"^## KI#(\d+(?:\.\d+)*)\b[^\n]*$", re.MULTILINE)
# <!-- custom: An entry ends at the next level-two heading of any kind, and fenced code and HTML comments are left out first: Codex's review showed a final KI borrowing an appendix's "Civ4CE", a fenced "## KI#901" example cutting an entry short, and "<!-- commit deadbee -->" passing (GPT-6.2-Sol). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
LEVEL_TWO = re.compile(r"^## ", re.MULTILINE)
FENCE = re.compile(r"^```.*?^```[^\n]*$", re.MULTILINE | re.DOTALL)
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
INHERITED = re.compile(r"\binherited\b", re.IGNORECASE)
# <!-- custom: What counts as a trace: a file of the commit_diffs corpus, a Git hash of 7 to 40 hex digits in backticks or after "commit", a practical number, a Better BTS AI revision, or the Civ4CE copy of vanilla, Warlords or BtS. (Claude code Opus 5.5) -->
# <!-- custom: A bare r42 matched an asset name, so a revision counts only beside Better BTS AI's name (Codex's review, GPT-6.2-Sol); a match still needs review for relevance, as it shows a trace is named, not that it is the right one. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
TRACE = re.compile(r"commit_diffs|\b\w+_\d+_[0-9a-f]{7,}\.diff\b|BBAI_r\d+|(?:BBAI|Better BTS AI)\W+(?:SVN\s+)?(?:r|revision\s+)\d+|Civ4CE|practical \d+|`[0-9a-f]{7,40}`|\bcommit [0-9a-f]{7,40}\b", re.IGNORECASE)


def entries(text):
    # <!-- custom: Blanked rather than cut, so line numbers stay true. (Claude code Opus 5.5) -->
    def blank(match):
        return re.sub(r"[^\n]", " ", match.group(0))
    text = COMMENT.sub(blank, FENCE.sub(blank, text))
    result = {}
    for heading in HEADING.finditer(text):
        following = LEVEL_TWO.search(text, heading.end())
        end = following.start() if following else len(text)
        result[heading.group(1)] = (heading.group(0), text[heading.end():end], text.count("\n", 0, heading.start()) + 1)
    return result


def provenance_errors(old, new):
    before = entries(old) if old is not None else {}
    errors = []
    for (number, (heading, body, line)) in entries(new).items():
        if not INHERITED.search(heading):
            continue
        # <!-- custom: An entry whose heading is unchanged is left as it was, the rule being diff-only. (Claude code Opus 5.5) -->
        if number in before and before[number][0] == heading:
            continue
        if not TRACE.search(body):
            errors.append("%s:%d: KI#%s calls it inherited but shows no trace of where it came from; name the layer's copy that first has it, with its commit_diffs file, commit, practical number, BBAI revision or Civ4CE copy" % (DOCUMENT, line, number))
    return errors


def main():
    parser = argparse.ArgumentParser(description="Require a provenance trace in new or retitled KIs that say inherited.")
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--base-ref")
    parser.add_argument("--event-name", choices=("local", "push", "pull_request", "workflow_dispatch"), default="local")
    args = parser.parse_args()
    try:
        base = git_context.ensure_base(args.repo_root, args.base_ref, args.event_name)
        old = git_context.git_text(args.repo_root, base, DOCUMENT) if base else None
        path = args.repo_root / DOCUMENT
        new = path.read_text(encoding="utf-8-sig") if path.exists() else None
        errors = provenance_errors(old, new) if new is not None and old != new else []
    except (OSError, RuntimeError) as exc:
        print(f"FAIL Known Issues provenance: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("FAIL Known Issues provenance\n  - " + "\n  - ".join(errors))
        return 1
    print("PASS Known Issues provenance")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
