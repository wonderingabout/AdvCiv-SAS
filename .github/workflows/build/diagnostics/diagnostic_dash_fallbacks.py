#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: a diagnostic's missing-value dash goes through the shared helpers, not a ternary written again at each use.

# <!-- custom: Path/argparse/re/sys read the DLL sources; diagnostic_record_format supplies the shared comment stripper, so commented-out code is not reported. (Claude code Opus 5.5) -->
from pathlib import Path
import argparse
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnostic_record_format import active_code

# <!-- custom: The lookup audit (2026-11-11) moved these shapes to getSASDiagnosticOrDash and getSASInfoTypeOrNone, but no check kept them out, and twelve szX == NULL ? "-" : szX were back by 2026-12-01, when the user asked whether CI covered them.
# The helper also writes - for an empty string, which a bare ternary left as an empty value that broke the row's key=value fields.
# A guard that protects a dereference, such as pUnit == NULL ? "-" : getSASInfoTypeOrNone(pUnit->getUnitType()), or a test joined to another, such as bWithheld || szTarget == NULL, is not a fallback and stays. (Claude code Opus 5.5) -->
# <!-- custom: The whole ternary is matched, from an opening (, a , or an = up to the ), , or ; that ends it, with any spacing: Codex showed the first version missing szValue==NULL, flagging a joined test spaced bWithheld ||  szValue, and flagging the start of szValue == NULL ? "-" : szValue + 1. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
START = r'(?:(?<=[(,])|(?<=[^=!<>]=)|(?<=\breturn))\s*'
END = r'\s*(?=[),;])'
PATTERNS = (
    (re.compile(START + r'(\w+)\s*==\s*NULL\s*\?\s*"-"\s*:\s*\1' + END), "use getSASDiagnosticOrDash(%s)"),
    (re.compile(START + r'(e\w+)\s*==\s*NO_\w+\s*\?\s*"-"\s*:\s*GC\s*\.\s*getInfo\s*\(\s*\1\s*\)\s*\.\s*getType\s*\(\s*\)' + END), "use getSASInfoTypeOrNone(%s)"),
)


def find_fallbacks(code: str) -> list[tuple[int, str, str]]:
    found = []
    for pattern, advice in PATTERNS:
        for match in pattern.finditer(code):
            found.append((code.count("\n", 0, match.start()) + 1, match.group(0).strip(), advice % match.group(1)))
    return sorted(found)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check that DLL diagnostics write a missing value's dash through getSASDiagnosticOrDash or getSASInfoTypeOrNone.")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[4])
    args = parser.parse_args()
    errors = []
    sources = sorted((args.repo_root / "CvGameCoreDLL").glob("*.cpp")) + sorted((args.repo_root / "CvGameCoreDLL").glob("*.h"))
    for path in sources:
        text = path.read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
        for line, text_found, advice in find_fallbacks(active_code(text)):
            errors.append("CvGameCoreDLL/%s:%d: %s: %s" % (path.name, line, text_found, advice))
    if errors:
        print("FAIL diagnostic dash fallbacks")
        for error in errors:
            print("  - " + error)
        return 1
    print("PASS diagnostic dash fallbacks: %d DLL source file(s) checked" % len(sources))
    return 0


if __name__ == "__main__":
    sys.exit(main())
