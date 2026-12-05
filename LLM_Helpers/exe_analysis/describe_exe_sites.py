#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: Describes EXE addresses with headless Ghidra: the containing function, the instructions around each address and the decompiled function, written as one text file an agent can read.
# It runs ghidra_scripts/DescribeAddresses.java on the project dump_exe_image.py's copy was imported into, read-only and without re-analysis, so a run takes seconds after Ghidra starts. (Claude code Opus 5.5) -->
import argparse
# <!-- custom: os for the environment, subprocess to run Ghidra, sys for exit codes, tempfile for the address list and script copy, and Path for files. (Claude code Opus 5.5) -->
import os
# <!-- custom: shutil moves a finished report into place, from the temporary folder, which may sit on another drive than the report. (Claude code Opus 5.5) -->
import shutil
import subprocess
import sys
import tempfile
# <!-- custom: time stamps the default report names. (Claude code Opus 5.5) -->
import time
from pathlib import Path

GHIDRA_DIR = Path(r"C:\Tools\ghidra_12.2_PUBLIC")
JDK_ROOT = Path(r"C:\Program Files\Eclipse Adoptium")
ANALYSIS_DIR = Path.home() / "Downloads" / "AdvCiv-SAS_LLM" / "exe_analysis"
# <!-- custom: One Ghidra project per EXE build: "steam" holds dump_exe_image.py's decrypted Steam copy (V2) and "gog" a plain copy of the GOG EXE (V1), which needs no decrypting, imported on 2026-12-02 for KI#106. (Claude code Opus 5.5) -->
# <!-- custom: "vanilla" and "warlords" hold the GOG copies of Civilization4.exe and Civ4Warlords.exe, imported on 2026-12-02 for KI#106's archaeology, to tell whether a BtS EXE bug came from an earlier game. (Claude code Opus 5.5) -->
EXE_PROJECTS = {"steam": ("Civ4BtS", "Civ4BeyondSword_decrypted.exe"), "gog": ("Civ4BtS_GOG", "Civ4BeyondSword_gog.exe"), "vanilla": ("Civ4_Vanilla_GOG", "Civilization4_gog.exe"), "warlords": ("Civ4Warlords_GOG", "Civ4Warlords_gog.exe")}


def find_jdk():
	# <!-- custom: Ghidra 12.2 needs Java 25, while an older Amazon Corretto JDK 21 comes first on PATH, so JAVA_HOME is set to the newest Temurin 25+ explicitly. (Claude code Opus 5.5) -->
	candidates = sorted(path for path in JDK_ROOT.glob("jdk-*") if path.name.split("-")[1].split(".")[0].isdigit() and int(path.name.split("-")[1].split(".")[0]) >= 25)
	if not candidates:
		sys.exit("no JDK 25 or later under %s; install it with: winget install EclipseAdoptium.Temurin.25.JDK" % JDK_ROOT)
	return candidates[-1]


def run_ghidra(project_name, program_name, script_name, script_args):
	if not (ANALYSIS_DIR / "ghidra" / (project_name + ".gpr")).exists():
		sys.exit("no Ghidra project %s at %s; create it as described under dump_exe_image.py in the EXE Patches Guide" % (project_name, ANALYSIS_DIR / "ghidra"))
	java_home = find_jdk()
	env = dict(os.environ, JAVA_HOME=str(java_home), PATH=str(java_home / "bin") + os.pathsep + os.environ.get("PATH", ""))
	with tempfile.TemporaryDirectory() as temporary:
		# <!-- custom: analyzeHeadless.bat failed with "\Steam\steamapps\common\Sid était inattendu" when given the repository's script folder: cmd cannot parse "(x86)" and "Sid Meier's" in a batch argument, so the script is copied into a temporary folder first. (Claude code Opus 5.5) -->
		script_dir = Path(temporary)
		(script_dir / script_name).write_bytes((Path(__file__).resolve().parent / "ghidra_scripts" / script_name).read_bytes())
		command = [str(GHIDRA_DIR / "support" / "analyzeHeadless.bat"), str(ANALYSIS_DIR / "ghidra"), project_name, "-process", program_name, "-readOnly", "-noanalysis", "-scriptPath", str(script_dir), "-postScript", script_name] + script_args
		# <!-- custom: analyzeHeadless.bat ends with "pause" on errors; empty stdin lets that pause return instead of hanging the run. (Claude code Opus 5.5) -->
		return subprocess.run(command, env=env, stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace")


def run_listing(args, project_name, program_name, script_name, kind):
	if not args.addresses:
		sys.exit("nothing given to look up")
	out = report_path(args, kind)
	out.parent.mkdir(parents=True, exist_ok=True)
	# <!-- custom: The texts go through a file, so no text reaches analyzeHeadless.bat's argument parser; see write_report for the output (Codex's review, GPT-6.2-Sol). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	with tempfile.TemporaryDirectory() as temporary:
		request = Path(temporary) / "request.txt"
		request.write_text("\n".join(args.addresses) + "\n", encoding="utf-8")
		return write_report(out, Path(temporary), lambda fresh: run_ghidra(project_name, program_name, script_name, [str(fresh), str(request)]))


def report_path(args, kind):
	# <!-- custom: Each report gets its own timestamped name unless --out names one: they are a few KB of text, and keeping each run's result lets a later run be compared with an earlier one, which one fixed name per mode overwrote (the user, 2026-12-02). (Claude code Opus 5.5) -->
	if args.out is not None:
		return args.out
	# <!-- custom: The process ID follows the time, as two runs started within one second would otherwise share a name (Codex's review, GPT-6.2-Sol). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	return ANALYSIS_DIR / "reports" / ("%s_%s_%s_%d.txt" % (kind, args.exe, time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()), os.getpid()))


def write_report(out, temporary, run):
	# <!-- custom: Ghidra writes into a fresh file in the temporary folder, which replaces the report only once the run succeeded: a script failing before it writes cannot pass for success with an older report, and a failed run keeps the last good one (Codex's two reviews, GPT-6.2-Sol). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	fresh = (temporary / "report.txt").resolve()
	result = run(fresh)
	if result.returncode != 0 or not fresh.exists():
		sys.stderr.write(result.stdout[-4000:] + result.stderr[-2000:])
		sys.exit("Ghidra failed (exit %d); %s was left as it was" % (result.returncode, out))
	out.parent.mkdir(parents=True, exist_ok=True)
	shutil.move(str(fresh), str(out))
	print("wrote %s" % out)
	return 0


def main():
	parser = argparse.ArgumentParser(description="Describe Civ4BeyondSword.exe addresses with headless Ghidra.")
	parser.add_argument("addresses", nargs="*", help="addresses such as 0x0057C9EB, optionally with a label after a colon: 0x0057C9EB:popup_margin")
	parser.add_argument("--file", type=Path, help="tab-separated file of address and label, one per line; # starts a comment")
	parser.add_argument("--out", type=Path, help="the report's path; by default a new timestamped file in exe_analysis/reports, such as refs_gog_20261202T113400Z.txt")
	parser.add_argument("--max-chars", type=int, default=6000, help="cut each decompiled function after this many characters")
	parser.add_argument("--exe", choices=sorted(EXE_PROJECTS), default="steam", help="which EXE build's Ghidra project to read")
	parser.add_argument("--strings", action="store_true", help="treat the arguments as texts instead: list where the EXE holds each one and the code referring to it (ghidra_scripts/FindStringRefs.java)")
	parser.add_argument("--refs", action="store_true", help="list every instruction referring to each address instead, with read or write and its function, for example every place that sets a global variable (ghidra_scripts/ListRefs.java)")
	# <!-- custom: Added on 2026-12-02: the EXE calls the DLL's exports through its import table, whose names --strings cannot find, so the Staging Room's calls to CvInitCore's setters were found by name instead. (Claude code Opus 5.5) -->
	parser.add_argument("--symbols", action="store_true", help="treat the arguments as names instead, such as CvInitCore::setGameSpeed: list each symbol whose qualified name contains one, imported DLL functions included, and the code referring to it (ghidra_scripts/ListSymbolRefs.java)")
	args = parser.parse_args()
	project_name, program_name = EXE_PROJECTS[args.exe]

	if args.strings:
		return run_listing(args, project_name, program_name, "FindStringRefs.java", "strings")
	if args.refs:
		return run_listing(args, project_name, program_name, "ListRefs.java", "refs")
	if args.symbols:
		return run_listing(args, project_name, program_name, "ListSymbolRefs.java", "symbols")
	rows = []
	if args.file:
		rows.extend(args.file.read_text(encoding="utf-8").splitlines())
	for item in args.addresses:
		address, _, label = item.partition(":")
		rows.append("%s\t%s" % (address, label))
	if not [row for row in rows if row.strip() and not row.startswith("#")]:
		sys.exit("no addresses given")

	with tempfile.TemporaryDirectory() as temporary:
		address_file = Path(temporary) / "addresses.tsv"
		address_file.write_text("\n".join(rows) + "\n", encoding="utf-8")
		return write_report(report_path(args, "describe"), Path(temporary), lambda fresh: run_ghidra(project_name, program_name, "DescribeAddresses.java", [str(address_file), str(fresh), str(args.max_chars)]))


if __name__ == "__main__":
	sys.exit(main())
