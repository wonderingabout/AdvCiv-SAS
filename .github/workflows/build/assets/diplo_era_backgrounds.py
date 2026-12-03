#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
#
# Build check: the diplomacy screen's era backgrounds are readable by the theme, listed in it, and shown on their sheet.

# <!-- custom: Asked for by the user on 2026-12-03, so the palette players choose from cannot show old pictures.
# A 24-bit picture is caught too, as the theme showed nothing for it. See KI#1082.3. (Claude code Opus 5.5) -->
# <!-- custom: re reads the defines, struct the PNG's blocks, sys returns the result and finds the module shared with make_era_backgrounds.py, Path builds paths. (Claude code Opus 5.5) -->
import re
import struct
import sys
from pathlib import Path

# <!-- custom: era_backgrounds, shared with make_era_backgrounds.py, lists the pictures and colors and writes the theme file; its noqa: E402 is gone, as it suppressed nothing. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "LLM_Helpers" / "lib"))
import era_backgrounds

REFRESH = "run python LLM_Helpers/art_viewing/make_era_backgrounds.py --refresh"


def palette_fingerprint(path):
	data = path.read_bytes()
	place = 8
	while place + 8 <= len(data):
		(length, kind) = struct.unpack(">I4s", data[place:place + 8])
		if kind == b"tEXt":
			(key, value) = data[place + 8:place + 8 + length].split(b"\0", 1)
			if key.decode("latin-1") == era_backgrounds.PALETTE_KEY:
				return value.decode("latin-1")
		place += length + 12
	return None


def main():
	failures = []
	defines = (era_backgrounds.ROOT / "Assets" / "XML" / "GlobalDefines_advciv_sas.xml").read_text(encoding="utf-8")
	for era in era_backgrounds.ERA_NAMES:
		files = dict(era_backgrounds.pictures(era))
		# <!-- custom: The number names the picture's styles, so two alike would hide one of them (Codex's review). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
		if len(files) != len(era_backgrounds.pictures(era)):
			failures.append("%s has two pictures with the same number" % era)
		for file in files.values():
			header = file.read_bytes()[:18]
			if len(header) < 18 or header[2] != 2 or header[16] != 32:
				failures.append("%s/%s is not an uncompressed 32-bit .tga, so the theme would show nothing; add it with make_era_backgrounds.py --add" % (era, file.name))
		name = "SAS_EXE_P_DYNAM_DIPLO_PIC_" + era.upper()
		value = re.search(r"<DefineName>%s</DefineName>\s*<iDefineIntVal>(\d+)<" % name, defines)
		if value is None or int(value.group(1)) not in files:
			failures.append("%s does not name a picture in %s" % (name, era))
		# <!-- custom: Likewise each era's plain color, among the shared ones. (Claude code Opus 5.5) -->
		name = "SAS_EXE_P_DYNAM_DIPLO_COLOR_" + era.upper()
		value = re.search(r"<DefineName>%s</DefineName>\s*<iDefineIntVal>(\d+)<" % name, defines)
		if value is None or int(value.group(1)) not in dict(era_backgrounds.colors()):
			failures.append("%s does not name a color in %s" % (name, era_backgrounds.COLORS.name))
	# <!-- custom: The colors as the pictures: two with one number would write two styles of one name, and a 24-bit one would show nothing; checked for the pictures only at first (Codex's review, 2026-12-03). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	colors = era_backgrounds.colors()
	if len(dict(colors)) != len(colors):
		failures.append("%s has two colors with the same number" % era_backgrounds.COLORS.name)
	for (_, file) in colors:
		header = file.read_bytes()[:18]
		if len(header) < 18 or header[2] != 2 or header[16] != 32:
			failures.append("%s/%s is not an uncompressed 32-bit .tga, so the theme would show nothing" % (era_backgrounds.COLORS.name, file.name))
	# <!-- custom: The stock-style frames in Civ4Theme_Custom.thm are written by hand, so their inset is checked against the define as the generated theme's is (Codex's review, 2026-12-03). (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	indent = era_backgrounds.frame_indent()
	custom = (era_backgrounds.ROOT / "Resource" / "Civ4Theme_Custom.thm").read_text(encoding="latin-1")
	frames = re.findall(r'dip_Cpanel\.tga"[^}]*?Indent\s*=\s*GRectMargin\((\d+),0,(\d+),0\)', custom)
	if not frames or any(frame != (str(indent), str(indent)) for frame in frames):
		failures.append("Civ4Theme_Custom.thm's portrait frames are indented by %s, not %d, half of SAS_EXE_P_DYNAM_DIPLO_CENTRE_ADD" % (sorted(set(frames)), indent))
	if era_backgrounds.THEME.read_text(encoding="ascii") != era_backgrounds.theme_text().decode("ascii").replace("\r\n", "\n"):
		failures.append("%s does not list the pictures as they are; %s" % (era_backgrounds.THEME.name, REFRESH))
	if not era_backgrounds.PALETTE.is_file() or palette_fingerprint(era_backgrounds.PALETTE) != era_backgrounds.fingerprint():
		failures.append("%s does not show the pictures as they are; %s" % (era_backgrounds.PALETTE.name, REFRESH))
	# <!-- custom: The page showing each background in game, and its screenshots (the user's idea, 2026-12-03). (Claude code Opus 5.5) -->
	wanted = {era_backgrounds.capture_path(era, file) for era in era_backgrounds.ERA_NAMES for (_, file) in era_backgrounds.pictures(era)} | {era_backgrounds.color_capture_path(file) for (_, file) in era_backgrounds.colors()}
	old = [file.name for era in era_backgrounds.ERA_NAMES for (_, file) in era_backgrounds.pictures(era) if not era_backgrounds.is_captured(era, file)] + [file.name for (_, file) in era_backgrounds.colors() if not era_backgrounds.is_captured(None, file)]
	if old:
		failures.append("no current screenshot of %s; run python LLM_Helpers/game_runs/capture_diplomacy.py 1 --backgrounds --save YOUR_SAVE" % ", ".join(old))
	for extra in sorted(set(era_backgrounds.CAPTURES.rglob("*.jpg")) - wanted):
		failures.append("%s shows a background that does not exist; delete it" % extra.name)
	if not era_backgrounds.DOC.is_file() or era_backgrounds.DOC.read_text(encoding="utf-8") != era_backgrounds.doc_text().decode("utf-8"):
		failures.append("%s does not list the pictures as they are; capture_diplomacy.py --backgrounds writes it again" % era_backgrounds.DOC.name)
	if failures:
		print("FAIL diplomacy era backgrounds")
		for failure in failures:
			print("  - " + failure)
		return 1
	print("PASS diplomacy era backgrounds")
	return 0


if __name__ == "__main__":
	sys.exit(main())
