# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)
# <!-- custom: Puts the same regions of several screenshots side by side on one labelled sheet, so an agent reads a whole capture series in one image instead of opening each full-size PNG.
# Written on 2026-11-12 while mapping WorldBuilder, after the same crop-and-tile code had been retyped for each round of captures. (Claude code Opus 5.5) -->
from __future__ import annotations

# <!-- custom: argparse for options, Path for files; Pillow crops, scales and labels the images, with ImageFont for --label. (Claude code Opus 5.5) -->
import argparse
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont


def parse_args() -> argparse.Namespace:
	parser = argparse.ArgumentParser(description="Tile the same regions of several screenshots into one labelled sheet.", epilog="Example: contact_sheet.py --out sheet.png --region 0,30,760,560 --region 1500,30,1926,300 --columns 3 a.png b.png c.png; framed beside borderless: --region 1700,80,1910,300 --offset 3,37 --offset 0,0 --zoom 2 framed.png borderless.png")
	parser.add_argument("--out", required=True, help="Sheet PNG to write")
	parser.add_argument("--region", action="append", default=[], metavar="L,T,R,B", help="Window region to keep from each image, placed left to right; repeatable; default the whole image")
	parser.add_argument("--columns", type=int, default=3, help="Tiles per row (default 3)")
	parser.add_argument("--black-to-white", type=int, metavar="MAX", help="Paint pixels whose channels are all at most MAX (such as 12) white, to show black empty space apart from dark content")
	parser.add_argument("--scale", type=float, default=1.0, help="Scale each tile, such as 0.5 for a long series")
	parser.add_argument("--offset", action="append", default=[], metavar="X,Y", help="Where the game picture starts in each image, one per image in order (default 0,0 for all), so --region is counted in the picture: 3,37 for a framed 1080p Civ4 window, 0,0 for a borderless one; desktop_windows.client_rect gives it")
	parser.add_argument("--zoom", type=int, default=1, help="Enlarge each tile N times, pixel for pixel, so dropped pixel rows in text stay visible")
	parser.add_argument("--stretch", action="append", default=[], metavar="SX,SY", help="How much the game picture is stretched in each image, one per image in order (default 1,1), so --region stays in the game's own pixels: 2,2 for a borderless 1080p game on a 4K monitor, 2,1.913 for a maximized framed one (3840 x 2066 shown); desktop_windows.client_rect gives the shown size")
	parser.add_argument("--even", action="store_true", help="Enlarge the tiles of images not stretched (--stretch 1,1), each pixel repeated, to the most stretched one's size, so a capture at the game's own size shows what a perfect stretch would look like beside stretched ones")
	parser.add_argument("--label", action="append", default=[], help="A label per image in order, written white on a purple strip, instead of the file name in yellow")
	parser.add_argument("--gap", type=int, default=0, help="Pixels between tiles, purple with --label, as KI#7's 4K comparison images were laid out by hand")
	parser.add_argument("images", nargs="+", help="Screenshots; each tile is labelled with its file name")
	return parser.parse_args()


# <!-- custom: The label strip's purple, also behind labelled tiles and between them, as KI#7's 4K images. (Claude code Opus 5.5) -->
LABEL_PURPLE = (88, 40, 120)


# <!-- custom: offset and zoom added for --offset and --zoom (2026-11-28); both default to the former behaviour. See KI#7. (Claude code Opus 5.5) -->
# <!-- custom: stretch, even_size and label added for --stretch, --even and --label (2026-12-03), to compare framed, maximized and borderless windows at 1080p and 1440p on a 4K monitor, where the game picture is stretched differently in each; they default to the former behaviour. See KI#7.3. (Claude code Opus 5.5) -->
def tile(path: Path, regions: list[tuple[int, int, int, int]], scale: float, black_max: int | None = None, offset: tuple[int, int] = (0, 0), zoom: int = 1, stretch: tuple[float, float] = (1.0, 1.0), even_size: tuple[int, int] | None = None, label: str | None = None) -> Image.Image:
	image = Image.open(path).convert("RGB")
	# <!-- custom: The world-picker globe draws its own black background inside a black panel, so the globe's real size could not be judged on 2026-11-12; the user suggested painting the black white, which shows the content's outline. (Claude code Opus 5.5) -->
	if black_max is not None:
		r, g, b = image.split()
		dark = [Image.eval(c, lambda v, m=black_max: 255 if v <= m else 0) for c in (r, g, b)]
		mask = ImageChops.multiply(ImageChops.multiply(dark[0], dark[1]), dark[2])
		image = Image.composite(Image.new("RGB", image.size, (255, 255, 255)), image, mask)
	# <!-- custom: Regions are counted from the game picture, which a framed window's title bar and border push to (3,37) at 1080p: on 2026-11-28 the KI#7 comparison first cropped the framed and borderless captures at the same window spot, so the borderless crop seemed to show less game text, as the user noticed. See KI#7. (Claude code Opus 5.5) -->
	parts = [image.crop((offset[0] + int(region[0] * stretch[0]), offset[1] + int(region[1] * stretch[1]), offset[0] + int(region[2] * stretch[0]), offset[1] + int(region[3] * stretch[1]))) for region in regions] or [image]
	# <!-- custom: Only a picture at its own size: the first version enlarged every smaller tile, so a maximized window's squeezed height was stretched back and the squeeze hid. (Claude code Opus 5.5) -->
	if even_size is not None and stretch == (1.0, 1.0):
		parts = [part.resize(even_size, Image.NEAREST) if part.size != even_size else part for part in parts]
	if zoom > 1:
		parts = [part.resize((part.width * zoom, part.height * zoom), Image.NEAREST) for part in parts]
	label_height = 36 if label else 18
	# <!-- custom: Purple behind a labelled tile, so a shorter one, such as a maximized window's squeezed picture, ends on the label colour as in KI#7's 4K images rather than on black. (Claude code Opus 5.5) -->
	out = Image.new("RGB", (sum(p.width for p in parts), max(p.height for p in parts) + label_height), LABEL_PURPLE if label else "black")
	x = 0
	for part in parts:
		out.paste(part, (x, label_height))
		x += part.width
	if label:
		# <!-- custom: Purple with white text, a colour neither the game nor a window frame uses, as KI#7's images settled after the user's review (2026-11-28). (Claude code Opus 5.5) -->
		draw = ImageDraw.Draw(out)
		draw.rectangle((0, 0, out.width, label_height - 2), fill=LABEL_PURPLE)
		draw.text((6, 5), label, fill=(255, 255, 255), font=ImageFont.truetype("arial.ttf", 22))
	else:
		ImageDraw.Draw(out).text((4, 3), path.stem, fill="yellow")
	if scale != 1.0:
		out = out.resize((max(1, int(out.width * scale)), max(1, int(out.height * scale))))
	return out


def main() -> int:
	args = parse_args()
	regions: list[tuple[int, int, int, int]] = []
	for r in args.region:
		values = [int(v) for v in r.split(",")]
		if len(values) != 4:
			raise SystemExit("--region needs L,T,R,B")
		regions.append((values[0], values[1], values[2], values[3]))
	offsets: list[tuple[int, int]] = []
	for o in args.offset:
		values = [int(v) for v in o.split(",")]
		if len(values) != 2:
			raise SystemExit("--offset needs X,Y")
		offsets.append((values[0], values[1]))
	if offsets and len(offsets) != len(args.images):
		raise SystemExit("give one --offset per image (%d images, %d offsets)" % (len(args.images), len(offsets)))
	stretches: list[tuple[float, float]] = []
	for s in args.stretch:
		values = [float(v) for v in s.split(",")]
		if len(values) != 2:
			raise SystemExit("--stretch needs SX,SY")
		stretches.append((values[0], values[1]))
	if stretches and len(stretches) != len(args.images):
		raise SystemExit("give one --stretch per image (%d images, %d stretches)" % (len(args.images), len(stretches)))
	if args.label and len(args.label) != len(args.images):
		raise SystemExit("give one --label per image (%d images, %d labels)" % (len(args.images), len(args.label)))
	even_size = None
	if args.even:
		if len(regions) != 1:
			raise SystemExit("--even needs exactly one --region")
		even_size = max(((int(regions[0][2] * s[0]) - int(regions[0][0] * s[0]), int(regions[0][3] * s[1]) - int(regions[0][1] * s[1])) for s in (stretches or [(1.0, 1.0)])), key=lambda size: size[0] * size[1])
	tiles = [tile(Path(p), regions, args.scale, args.black_to_white, offsets[i] if offsets else (0, 0), args.zoom, stretches[i] if stretches else (1.0, 1.0), even_size, args.label[i] if args.label else None) for i, p in enumerate(args.images)]
	width = max(t.width for t in tiles)
	height = max(t.height for t in tiles)
	rows = (len(tiles) + args.columns - 1) // args.columns
	# <!-- custom: --gap added (2026-12-03) at the user's request to separate the tiles as KI#7's 4K images do; 0 keeps the former layout. See KI#7.3. (Claude code Opus 5.5) -->
	columns = min(args.columns, len(tiles))
	sheet = Image.new("RGB", (width * columns + args.gap * (columns - 1), height * rows + args.gap * (rows - 1)), LABEL_PURPLE if args.label else (40, 40, 40))
	for i, t in enumerate(tiles):
		sheet.paste(t, ((i % args.columns) * (width + args.gap), (i // args.columns) * (height + args.gap)))
	sheet.save(args.out)
	print("wrote %s (%dx%d, %d tiles)" % (args.out, sheet.width, sheet.height, len(tiles)))
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
