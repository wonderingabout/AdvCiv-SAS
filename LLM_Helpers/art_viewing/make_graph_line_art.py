#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Writes the colored lines and arrow heads of the Technology Advisor and the Sevopedia's trees, one pair per color: the interface cannot tint an image.
# To change a color, edit it here and run this; a new one also needs its two entries in CIV4ArtDefines_Interface.xml and COLORS in SASGraphLines.py. See KI#1082.6. (Claude code Opus 5.5) -->

# <!-- custom: pathlib finds the folder, Pillow draws and writes the images. (Claude code Opus 5.5) -->
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[2] / "Assets" / "Art" / "AdvCiv_SAS" / "Interface" / "Graph_Lines"
# <!-- custom: Light, for the dark backgrounds, and no red, for the Renaissance one; see SASGraphLines.py.
# Nine, where there were 7 until 2026-12-04: more of them keep one color's lines further apart, and these differ more to the eye than the 7 did, whose closest two, pink and lilac, looked alike on thin lines. See KI#1082.6. (Claude code Opus 5.5) -->
COLORS = ("F0F0F0", "FFD83A", "4DA3FF", "45E05A", "FF9ACB", "FF8040", "D070FF", "3CF0D8", "ACC777")
# <!-- custom: The head is drawn four times larger, then shrunk, for a smooth edge. (Claude code Opus 5.5) -->
HEAD, SCALE = 8, 4


def main():
	OUT.mkdir(parents=True, exist_ok=True)
	for index, color in enumerate(COLORS):
		rgb = tuple(int(color[at:at + 2], 16) for at in (0, 2, 4))
		Image.new("RGBA", (HEAD, HEAD), rgb + (255,)).save(OUT / f"line_{index}.dds")
		mask = Image.new("L", (HEAD * SCALE, HEAD * SCALE), 0)
		ImageDraw.Draw(mask).polygon([(0, 0), (HEAD * SCALE - 1, HEAD * SCALE // 2), (0, HEAD * SCALE - 1)], fill=255)
		head = Image.new("RGBA", (HEAD, HEAD), rgb + (255,))
		head.putalpha(mask.resize((HEAD, HEAD), Image.LANCZOS))
		head.save(OUT / f"head_{index}.dds")
	# <!-- custom: The Foreign Diplomacy Advisor's Relations tab draws its lines over this, as they were hard to see on its beige. See KI#134.6 and KI#1082.7. (Claude code Opus 5.5) -->
	Image.new("RGBA", (HEAD, HEAD), (26, 32, 42, 255)).save(OUT / "background.dds")
	print(f"wrote {len(COLORS) * 2 + 1} images to {OUT}")


if __name__ == "__main__":
	main()
