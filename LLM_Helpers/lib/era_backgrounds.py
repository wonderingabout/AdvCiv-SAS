#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: What make_era_backgrounds.py, which draws the diplomacy screen's era backgrounds, and CI's check of them share: which pictures there are, the theme file that lists them, and their fingerprint.
# Apart from the drawing, as CI has no Pillow. See KI#1082.3. (Claude code Opus 5.5) -->

# <!-- custom: hashlib makes the fingerprint, re reads the color settings' defaults, Path finds the pictures. (Claude code Opus 5.5) -->
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# <!-- custom: In the order of CIV4EraInfos.xml, as the theme's styles and SelfMod.cpp number them. (Claude code Opus 5.5) -->
ERA_NAMES = ("ancient", "classical", "medieval", "renaissance", "industrial", "modern", "future")
FOLDER = ROOT / "Assets" / "Art" / "AdvCiv_SAS" / "Diplomacy" / "Eras"
THEME = ROOT / "Resource" / "Civ4Theme_SASDiploEras.thm"
PALETTE = ROOT / "_1_AdvCiv-SAS" / "Images" / "ui_other" / "1.970_diplomacy_backgrounds_palette.PNG"
# <!-- custom: The palette, the picture showing every color and picture, was called the sheet until 2026-12-03 (the user named it).
# The name under which its PNG keeps the fingerprint of the pictures it shows. (Claude code Opus 5.5) -->
PALETTE_KEY = "sas-era-backgrounds"
# <!-- custom: The page showing each background in game, and its screenshots, made by capture_diplomacy.py --backgrounds: the palette's small pictures were hard to judge (the user, 2026-12-03). (Claude code Opus 5.5) -->
DOC = ROOT / "_1_AdvCiv-SAS" / "Docs" / "README_Diplomacy_Backgrounds.md"
# <!-- custom: The screenshots, the pictures' and the colors' each in a folder of their own, so their names can be short, such as pictures/1.970_ancient_01_cave_paintings.jpg; they were all in diplo_era_backgrounds, as 1.970_diplomacy_background_ancient_01_cave_paintings.jpg (the user found them too long, 2026-12-03). (Claude code Opus 5.5) -->
CAPTURES = ROOT / "_1_AdvCiv-SAS" / "Images" / "diplo_backgrounds"
# <!-- custom: The plain colors, shared by all eras rather than copied into each era's folder, for SAS_EXE_P_DYNAM_DIPLO_BG 1, a color per era (the user's idea, 2026-12-03).
# Their styles are P and the number, such as P01. (Claude code Opus 5.5) -->
COLORS = ROOT / "Assets" / "Art" / "AdvCiv_SAS" / "Diplomacy" / "Colors"


def folder(era):
	# <!-- custom: Numbered from 0, as in the game, so the eras sort in their order rather than by name.
	# The screenshots have the same number in their prefix, from 1.970 for Ancient, the prefix of the other diplomacy screen images, to 1.976 for Future (the user, 2026-12-03). (Claude code Opus 5.5) -->
	return FOLDER / ("%d_%s" % (ERA_NAMES.index(era), era))


def capture_path(era, file):
	return CAPTURES / "pictures" / ("1.97%d_%s_%s.jpg" % (ERA_NAMES.index(era), era, file.stem))


def color_capture_path(file):
	# <!-- custom: After Future's 1.976, so the colors sort after the eras. (Claude code Opus 5.5) -->
	return CAPTURES / "colors" / ("1.977_%s.jpg" % file.stem)


def capture_mark(file):
	# <!-- custom: Kept as the screenshot's comment, to see whether the background changed since it was taken. (Claude code Opus 5.5) -->
	return b"sas-era-background " + hashlib.sha256(file.read_bytes()).hexdigest().encode("ascii")


def is_captured(era, file):
	# <!-- custom: era None is a color. (Claude code Opus 5.5) -->
	capture = color_capture_path(file) if era is None else capture_path(era, file)
	return capture.is_file() and capture_mark(file) in capture.read_bytes()


# <!-- custom: Pictures the user liked besides an era's default, marked on the page: the aurora for Future, while the default stays space, plainer and fine (2026-12-03). (Claude code Opus 5.5) -->
ALSO_LIKED = (("future", 8),)


def doc_text():
	# <!-- custom: Each background is a subsection, listed in the menu, as the page is long; each says when it is its era's default, the pictures as the colors, so the choices the user preferred show (the user, 2026-12-03). (Claude code Opus 5.5) -->
	color_eras = setting_defaults("COLOR")
	picture_eras = setting_defaults("PIC")
	sections = [("Colors", [("Color %d: %s%s" % (number, file.stem[3:].replace("_", " "), " (default for %s)" % " and ".join(era.capitalize() for era in color_eras[number]) if number in color_eras else ""), color_capture_path(file)) for (number, file) in colors()])]
	for era in ERA_NAMES:
		sections.append((era.capitalize(), [("%s %d: %s%s" % (era.capitalize(), number, file.stem[3:].replace("_", " "), " (default)" if era in picture_eras.get(number, []) else (" (also liked)" if (era, number) in ALSO_LIKED else "")), capture_path(era, file)) for (number, file) in pictures(era)]))
	lines = ["# Diplomacy screen backgrounds", "", "## Menu", "", "- [How to choose](#how-to-choose)"]
	for (title, entries) in sections:
		lines += ["- [%s](#%s)" % (title, anchor(title))] + ["  - [%s](#%s)" % (entry, anchor(entry)) for (entry, _) in entries]
	lines += ["", "## How to choose", "", "The diplomacy screen's background follows the leader's era. `SAS_EXE_P_DYNAM_DIPLO_BG` chooses what: 0 keeps BtS's see-through panels, 1, the default, gives each era a plain color, chosen by its `SAS_EXE_P_DYNAM_DIPLO_COLOR_*` setting among the colors below, and 2 a picture, chosen by its `SAS_EXE_P_DYNAM_DIPLO_PIC_*` setting among the pictures of its era. The text reads more easily on a plain color, so it was preferred.", "", "Each era's default color and picture are marked below, and a few pictures also liked.", "", "Change a number in [SASLiveDefineOverrides.txt](/SASLiveDefineOverrides/SASLiveDefineOverrides.txt), also while playing, and open the diplomacy screen again about 10 seconds later; in multiplayer the screen keeps the background last set in single player. See [KI#1082.3](/_1_AdvCiv-SAS/Docs/README_Known_Issues.md#ki-1082.3).", "", "Every color and picture is also on one palette, with sample rows in the trade tables' colors:", "", '<img src="/%s" alt="%s" width="1000">' % (PALETTE.relative_to(ROOT).as_posix(), PALETTE.name), "", "Written by [`capture_diplomacy.py --backgrounds`](/LLM_Helpers/README.md#capture_diplomacypy)."]
	for (title, entries) in sections:
		if title == "Colors":
			lines += ["", "## Colors", "", "Shared by all eras, with `SAS_EXE_P_DYNAM_DIPLO_BG` at 1. Settings: `SAS_EXE_P_DYNAM_DIPLO_COLOR_ANCIENT` to `SAS_EXE_P_DYNAM_DIPLO_COLOR_FUTURE`."]
		else:
			lines += ["", "## " + title, "", "With `SAS_EXE_P_DYNAM_DIPLO_BG` at 2. Setting: `SAS_EXE_P_DYNAM_DIPLO_PIC_%s`." % title.upper()]
		for (entry, capture) in entries:
			lines += ["", "### " + entry, "", '<img src="/%s" alt="%s" width="1000">' % (capture.relative_to(ROOT).as_posix(), capture.name)]
	return ("\n".join(lines) + "\n").encode("utf-8")


def anchor(title):
	# <!-- custom: The anchor GitHub gives a heading: lower case, spaces to hyphens, other punctuation dropped. (Claude code Opus 5.5) -->
	return "".join(c for c in title.lower().replace(" ", "-") if c.isalnum() or c in "-_")


def setting_defaults(kind):
	# <!-- custom: Which eras use each color or picture by default, by the number GlobalDefines_advciv_sas.xml gives their SAS_EXE_P_DYNAM_DIPLO_COLOR_* or _PIC_* setting. (Claude code Opus 5.5) -->
	defines = (ROOT / "Assets" / "XML" / "GlobalDefines_advciv_sas.xml").read_text(encoding="utf-8")
	defaults = {}
	for era in ERA_NAMES:
		value = re.search(r"<DefineName>SAS_EXE_P_DYNAM_DIPLO_%s_%s</DefineName>\s*<iDefineIntVal>(\d+)<" % (kind, era.upper()), defines)
		if value is not None:
			defaults.setdefault(int(value.group(1)), []).append(era)
	return defaults


def colors():
	# <!-- custom: Each color's number and file; the number is what an era's SAS_EXE_P_DYNAM_DIPLO_COLOR_* setting chooses. (Claude code Opus 5.5) -->
	return sorted((int(file.name[:2]), file) for file in COLORS.glob("[0-9][0-9]_*.tga"))


def fingerprint():
	digest = hashlib.sha256()
	for (_, file) in colors():
		digest.update(("colors/" + file.name).encode("utf-8"))
		digest.update(file.read_bytes())
	for era in ERA_NAMES:
		for (_, file) in pictures(era):
			digest.update((folder(era).name + "/" + file.name).encode("utf-8"))
			digest.update(file.read_bytes())
	return digest.hexdigest()


def pictures(era):
	# <!-- custom: Each picture's number and file; the number is what the era's SAS_EXE_P_DYNAM_DIPLO_PIC_* setting chooses. (Claude code Opus 5.5) -->
	return sorted((int(file.name[:2]), file) for file in folder(era).glob("[0-9][0-9]_*.tga"))


THEME_HEADER = """// AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
// (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

// <!-- custom: Written by LLM_Helpers/art_viewing/make_era_backgrounds.py: the diplomacy screen's era backgrounds, for SAS_EXE_P_DYNAM_DIPLO_BG 2, and its plain colors, for 1.
// Run it again rather than editing this file.
// Each picture has four styles, named by its era's letter (A is Ancient) and its number, such as C01, and each color by P and its number, such as P01, which SelfMod.cpp makes the EXE ask for instead of BtS's Dip; the TechEra ones are the Technology Advisor's era backdrops.
// They are the panels' nearly solid styles with the picture over the panel, as the dark one removed from Civ4Theme_Custom.thm was.
// CENTER_TILE repeats the picture; CENTER_BILINEAR would stretch it over each panel.
// The frame's Indent is half of SAS_EXE_P_DYNAM_DIPLO_CENTRE_ADD's value in GlobalDefines_advciv_sas.xml, as the theme is read once when Civ4 starts. See KI#1082.3. (Claude code Opus 5.5) -->

with GFC_Control_Panel
{
"""
PICTURE_LAYER = """				layer {
					LayerFlags		= 	GFlags(GCtrlBitmapSkin, GFC_BITMAPSKIN_CENTER_TILE, GFC_BITMAPSKIN_SIDES_NOTVISIBLE);
					DestCombine		= 	GColorCombine(BlendSource,Disable);
					Image			= 	GBitmap("../Assets/Art/AdvCiv_SAS/Diplomacy/%s", HVGrid, 1, 1, 0, 0);
					Margin			= 	GRectMargin(0,0,0,0);
					Indent			= 	GRectMargin(%d,%d,%d,%d);
					}
"""
BORDER_LAYER = """				layer {
					LayerFlags		= 	GFlags(GCtrlBitmapSkin, GFC_BITMAPSKIN_CENTER_BILINEAR, GFC_BITMAPSKIN_SIDES_BILINEAR);
					DestCombine		= 	GColorCombine(BlendSource,Disable);
					FactorCombine	= 	GColorCombine(Modulate,Modulate);
					FactorColor		= 	GColor(48,50,60,217);
					Image			= 	GBitmap("../../../../Resource/Civ4/Custom/dip_panel.tga", HVGrid, 2, 1, %d, 0);
					Margin			= 	GRectMargin(8,32,8,%d);
					}
"""
FRAME_LAYER = """				layer {
					LayerFlags		= 	GFlags(GCtrlBitmapSkin, GFC_BITMAPSKIN_CENTER_EMPTY, GFC_BITMAPSKIN_SIDES_BILINEAR);
					DestCombine		= 	GColorCombine(BlendSource,Disable);
					Image			= 	GBitmap("../../../../Resource/Civ4/Custom/dip_Cpanel.tga", HVGrid, 1, 1, 0, 0);
					Margin			= 	GRectMargin(64,17,64,164);
					Indent			=	GRectMargin(%d,0,%d,0);
					}
"""
STYLE = """	style SF_CtrlTheme_Civ4_Control_Panel_%s_%s_Style
		{
		.StyleId_Border			=	GPropertyId(GFC_Control_EmptyBorder_Style);
		.Flag_NoInnerFill		=	0;

		with GFC_CtrlTheme_Bitmap_Control_Panel_Skin_Inner
			{
			.Default
				{
%s				}
			.Disable				=	.Default;
			.Winoff					=	.Default;
			.WinoffDisable			=	.Winoff;
			}

		map GFC_CtrlTheme_Bitmap_Control_Panel		=	GFC_Control_DefaultPanel_Style;
		map GFC_Control								=	GFC_Control_DefaultPanel_Style;
		}

"""


def frame_indent():
	# <!-- custom: The portrait's frame art is indented by half of SAS_EXE_P_DYNAM_DIPLO_CENTRE_ADD on each side, as SelfMod.cpp widens the middle column by it; written as 100 here and in Civ4Theme_Custom.thm, it left a gap once the define was tuned (Codex's review, 2026-12-03).
	# Read from the XML, as SelfMod.cpp rounds it: a live override still moves the portrait alone, as themes are read once. See KI#1082.3. (Claude code Opus 5.5 + GPT-6.2-Sol) -->
	defines = (ROOT / "Assets" / "XML" / "GlobalDefines_advciv_sas.xml").read_text(encoding="utf-8")
	value = re.search(r"<DefineName>SAS_EXE_P_DYNAM_DIPLO_CENTRE_ADD</DefineName>\s*<iDefineIntVal>(-?\d+)<", defines)
	if value is None:
		raise RuntimeError("SAS_EXE_P_DYNAM_DIPLO_CENTRE_ADD is not in GlobalDefines_advciv_sas.xml")
	return (max(0, int(value.group(1))) & ~1) // 2


# <!-- custom: Each background also has a TechEra style, the picture or color alone, which the Technology Advisor draws behind each era's columns (SAS_TECH_UI_ERA_BG); the diplomacy styles carry the trade panels' borders and the portrait's frame. See KI#1082.4. (Claude code Opus 5.5) -->
def theme_text():
	indent = frame_indent()
	frame_layer = FRAME_LAYER % (indent, indent)
	text = THEME_HEADER
	for (index, era) in enumerate(ERA_NAMES):
		for (number, file) in pictures(era):
			name = "%s%02d" % ("ABCDEFG"[index], number)
			picture = FOLDER.name + "/" + folder(era).name + "/" + file.name
			text += STYLE % (name, "CenterMiddle", PICTURE_LAYER % (picture, 0, 0, 0, 0) + frame_layer)
			text += STYLE % (name, "Bottom", BORDER_LAYER % (0, 38) + PICTURE_LAYER % (picture, 4, 4, 4, 4))
			text += STYLE % (name, "Top", BORDER_LAYER % (1, 32) + PICTURE_LAYER % (picture, 4, 4, 4, 4))
			text += STYLE % (name, "TechEra", PICTURE_LAYER % (picture, 0, 0, 0, 0))
	for (number, file) in colors():
		(name, picture) = ("P%02d" % number, COLORS.name + "/" + file.name)
		text += STYLE % (name, "CenterMiddle", PICTURE_LAYER % (picture, 0, 0, 0, 0) + frame_layer)
		text += STYLE % (name, "Bottom", BORDER_LAYER % (0, 38) + PICTURE_LAYER % (picture, 4, 4, 4, 4))
		text += STYLE % (name, "Top", BORDER_LAYER % (1, 32) + PICTURE_LAYER % (picture, 4, 4, 4, 4))
		text += STYLE % (name, "TechEra", PICTURE_LAYER % (picture, 0, 0, 0, 0))
	return (text + "}\n").replace("\n", "\r\n").encode("ascii")
