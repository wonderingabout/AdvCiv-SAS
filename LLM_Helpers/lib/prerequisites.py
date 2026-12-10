# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: What SASPilot and the tools around it use beyond Python 3 itself, in one place: each with what needs it and how to install it.
# SASPilot's 'start' names the missing ones; before, orjson was lost in a Python upgrade and replies were slower with no sign of it (the user's question, 2026-12-04).
# A warning rather than an error, as SASPilot works without any of them: orjson, for one, gives the same data as Python's json module, only faster. (Claude code Opus 5.5) -->

# <!-- custom: importlib looks for a package without importing it, pathlib for Python 2.4 and shutil for a program on the PATH. (Claude code Opus 5.5) -->
import importlib.util
from pathlib import Path
import shutil

# <!-- custom: Python 2.4, which Civ4 embeds, compiles the mod's Python before Civ4 does. (Claude code Opus 5.5) -->
PYTHON24 = Path("C:/Python24/python.exe")

# <!-- custom: Import name, package, what needs it, and whether SASPilot does, as 'start' names only those.
# prerequisites_listed.py fails on a package a script imports and this list lacks. (Claude code Opus 5.5) -->
PACKAGES = (
	("orjson", "orjson", "SASPilot's large replies, such as a whole map, which are slower without it", True),
	("PIL", "pillow", "window screenshots, art previews and messages to other agents", True),
	("numpy", "numpy", "reading screenshots, models and sound", False),
	("scipy", "scipy", "SASPilotPlots.py and map_sevopedia.py", False),
	("pyte", "pyte", "git_bash_history.py", False),
	("pyffi", "PyFFI", "nif_preview.py", False),
	("yaml", "PyYAML", "ci_report.py", False),
	("zstandard", "zstandard", "openai_chat_export_to_txt.py, for compressed Codex sessions", False),
	("playwright", "playwright", "openai_chat_export_to_txt.py, for shared ChatGPT links", False),
	("packaging", "packaging", "python_versions.py", False),
)


def missing(saspilot_only=False):
	rows = []
	for module, package, use, saspilot in PACKAGES:
		if (saspilot or not saspilot_only) and importlib.util.find_spec(module) is None:
			rows.append({"name": package, "use": use, "install": "python -m pip install %s" % package})
	if shutil.which("ffmpeg") is None and not saspilot_only:
		rows.append({"name": "ffmpeg", "use": "screen and sound recordings", "install": "winget install Gyan.FFmpeg"})
	if not PYTHON24.is_file():
		rows.append({"name": "Python 2.4", "use": "finding a syntax error in the mod's Python before Civ4 starts", "install": "python.org's Python 2.4.4, into %s" % PYTHON24.parent})
	return rows


if __name__ == "__main__":
	for row in missing():
		print("missing %s, for %s: %s" % (row["name"], row["use"], row["install"]))
