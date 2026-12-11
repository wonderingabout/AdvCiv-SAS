#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Filenames mentioned only as generic companion JSON were difficult to locate, even when their features were documented.
# Require searchable output paths in the two overview documents; scan only the owned Runtime publishers and build-report wrapper, not unrelated JSON settings, captures or generated files. (GPT-6.1-Sol) -->
# <!-- custom: pathlib/argparse provide the scoped repository CLI; re recognizes native format strings and same-line PowerShell concatenations, while sys imports the existing Markdown fence/comment filters. (GPT-6.1-Sol) -->
import argparse
from pathlib import Path
import re
import sys

# <!-- custom: Reuse documentation parsing so examples and hidden comments cannot substitute for visible filename/path guidance. (GPT-6.1-Sol) -->
import markdown_links as markdown

ROOT = Path(__file__).resolve().parents[4]
DOCUMENTS = ("README.md", "_1_AdvCiv-SAS/Docs/Modding_Resources/README_Logging_Inventory.md")
# <!-- custom: The logs below are named here too, each in a line that links to the inventory (the user, 2026-12-04). (Claude code Opus 5.5) -->
GUIDE = "_1_AdvCiv-SAS/Docs/README_Main_Changes_Guide.md"
RUNTIME_NAME = re.compile(r"\b(SASRuntime[A-Za-z]+)(_[^\r\n]*?)?(\.jsonl?)\b")
# <!-- custom: The logs named by process, by the DLL or by SASPilot and the helpers, such as SASXMLErrors_%s_%lu.log, which was in the inventory but not in the README until the user asked (2026-12-04).
# The message asks for its reason too, as that of SASXMLErrors, that each start empties xml.log, was first told unclearly.
# SASGameRecord's and BBAI's names are built by getSASDiagnosticLogName (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
LOG_NAME = re.compile(r'\b(SAS[A-Za-z]+_)%[^\"\r\n]*\.(?:log|jsonl?)\b|getSASDiagnosticLogName\("([A-Za-z]+)"')


# <!-- custom: Replace process-specific suffix expressions with a wildcard, retaining exact fixed filenames and JSON versus JSONL.
# This covers existing C++ printf strings and PowerShell concatenations without pretending to parse arbitrary executable path-building code. (GPT-6.1-Sol) -->
def runtime_paths(source):
    return {"Logs/" + match[1] + ("_*" if match[2] else "") + match[3]
            for match in RUNTIME_NAME.finditer(source)}


def missing_paths(paths, text):
    visible = markdown.strip_html_comments(markdown.without_fenced_code(text))
    return [path for path in sorted(paths) if "`" + path + "`" not in visible]


def check(root):
    # <!-- custom: Include every shipped top-level PowerShell/C# companion, not only today's SASRuntime-prefixed script names; a newly named observer must not evade output discoverability checks. (GPT-6.1-Sol) -->
    publishers = [root / "CvGameCoreDLL/SASRuntimeStatus.cpp", *sorted(path for path in (root / "Assets").iterdir() if path.is_file() and path.suffix.lower() in (".ps1", ".cs"))]
    paths = set()
    for publisher in publishers:
        paths.update(runtime_paths(publisher.read_text(encoding="utf-8")))
    if not paths:
        return ["No Runtime output names discovered; review the publisher scope/extraction before accepting an empty audit."], 0
    wrapper = (root / "CvGameCoreDLL/Project/build_with_report.ps1").read_text(encoding="utf-8")
    if not re.search(r"[\"']CvGameCoreDLL\.dll\.build\.json[\"']", wrapper):
        return ["Build-report filename construction changed; review its documented output paths."], len(paths)
    paths.update(("CvGameCoreDLL/Project/Release/CvGameCoreDLL.dll.build.json", "Assets/CvGameCoreDLL.dll.build.json"))
    logs = {match[1] or match[2] + "_" for path in [*(root / "CvGameCoreDLL").glob("*.cpp"), *(root / "SASPilot").rglob("*.py"), *(root / "LLM_Helpers").glob("*/*.py")] for match in LOG_NAME.finditer(path.read_text(encoding="cp1252", errors="replace"))}
    errors = []
    for document in DOCUMENTS:
        text = (root / document).read_text(encoding="utf-8")
        errors.extend(f"{document}: explicitly name `{path}` beside its relevant feature/location guidance" for path in missing_paths(paths, text))
    for document in (*DOCUMENTS, GUIDE):
        visible = markdown.strip_html_comments(markdown.without_fenced_code((root / document).read_text(encoding="utf-8")))
        errors.extend(f"{document}: name `{log}*` and say briefly what it is for; the inventory also says why no log that exists could hold it" for log in sorted(logs) if "`" + log not in visible and "`Logs/" + log not in visible)
    return errors, len(paths) + len(logs)


def main():
    parser = argparse.ArgumentParser(description="Require explicit Runtime JSON/JSONL and DLL build-report paths in README and Logging Inventory.")
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    args = parser.parse_args()
    errors, count = check(args.repo_root)
    print(f"{'FAIL' if errors else 'PASS'} diagnostic output names ({count} paths across both documents)")
    for error in errors:
        print("  - " + error)
    return bool(errors)


if __name__ == "__main__":
    sys.exit(main())
