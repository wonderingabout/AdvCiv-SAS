#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Saves one screenshot in several formats and shows what each does to a region, its contrast raised so a difference of one or two levels shows, beside each format's size, to choose how to save a screenshot for the docs.
# Written on 2026-12-08, when the README's diplomacy background crops, JPGs at quality 85, showed lighter patches on their dark plain colors that the game does not: raised 12 times, JPG turned the background's faint grain into 8 x 8 blocks of one shade each, at any quality, while PNG kept it (the user's idea to keep it as a tool). See KI#7.4. (Claude code Opus 5.5) -->

# <!-- custom: argparse reads the options, io keeps each encoding in memory, statistics averages the error, Path names the files, and PIL (Pillow) encodes, compares and draws the sheet. (Claude code Opus 5.5) -->
import argparse
import io
import statistics
from pathlib import Path

from PIL import Image, ImageDraw

# <!-- custom: The formats compared: JPG at the quality the README crops used (85) and higher, with its default 4:2:0 color subsampling or none (4:4:4), PNG, and PNG reduced to 256 colors, often near PNG's look at a third of its size. (Claude code Opus 5.5) -->
FORMATS = (
	("JPG q85 4:2:0", "JPEG", {"quality": 85}),
	("JPG q95 4:2:0", "JPEG", {"quality": 95}),
	("JPG q90 4:4:4", "JPEG", {"quality": 90, "subsampling": 0}),
	("JPG q95 4:4:4", "JPEG", {"quality": 95, "subsampling": 0}),
	("PNG", "PNG", {"optimize": True}),
	("PNG 256 colors", "PNG256", {"optimize": True}),
)


def encode(image, kind, options):
	buffer = io.BytesIO()
	if kind == "PNG256":
		image.quantize(256).save(buffer, "PNG", **options)
	else:
		image.save(buffer, kind, **options)
	return buffer.getvalue()


def raised(region, means, gain):
	# <!-- custom: Each channel spread around the original region's mean, so the same shade reads the same in every tile and only the format's changes stand out. (Claude code Opus 5.5) -->
	return Image.merge("RGB", [band.point(lambda value, mean=mean: max(0, min(255, int(128 + (value - mean) * gain)))) for band, mean in zip(region.split(), means)])


def main():
	parser = argparse.ArgumentParser(description="Save an image in several formats and show, contrast raised, what each does to a region, with each format's size.")
	parser.add_argument("image", type=Path, help="the screenshot to compare, best a PNG, so the original is exact")
	parser.add_argument("--out", type=Path, required=True, help="the comparison sheet to write, a PNG")
	parser.add_argument("--box", type=int, nargs=4, metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"), help="the region to look at, such as a plain background; the whole image by default")
	parser.add_argument("--width", type=int, help="scale the image to this width before saving it, as for a docs crop")
	parser.add_argument("--gain", type=float, default=12.0, help="how much to raise the contrast around the region's mean (default 12)")
	args = parser.parse_args()

	image = Image.open(args.image).convert("RGB")
	if args.width:
		image = image.resize((args.width, round(image.height * args.width / image.width)), Image.LANCZOS)
	box = tuple(args.box) if args.box else (0, 0, image.width, image.height)
	original = image.crop(box)
	means = [statistics.fmean(band.tobytes()) for band in original.split()]
	original_pixels = original.tobytes()

	tiles = [("original", None, 0.0, raised(original, means, args.gain))]
	for (label, kind, options) in FORMATS:
		data = encode(image, kind, options)
		region = Image.open(io.BytesIO(data)).convert("RGB").crop(box)
		error = statistics.fmean(abs(a - b) for a, b in zip(original_pixels, region.tobytes()))
		print("%-15s %7d KB  mean error %.3f levels" % (label, round(len(data) / 1024), error))
		tiles.append((label, len(data), error, raised(region, means, args.gain)))

	# <!-- custom: Tiles side by side, each under its label, size and error, scaled to a readable height when the region is small. (Claude code Opus 5.5) -->
	scale = max(1, 300 // max(1, original.height))
	width, height = original.width * scale, original.height * scale
	sheet = Image.new("RGB", (len(tiles) * (width + 10), height + 50), "white")
	draw = ImageDraw.Draw(sheet)
	for (index, (label, size, error, tile)) in enumerate(tiles):
		x = index * (width + 10)
		sheet.paste(tile.resize((width, height), Image.NEAREST), (x, 50))
		draw.text((x, 2), label, fill="black")
		draw.text((x, 16), "" if size is None else "%d KB" % round(size / 1024), fill="black")
		draw.text((x, 30), "x%g contrast" % args.gain if size is None else "error %.3f" % error, fill="black")
	args.out.parent.mkdir(parents=True, exist_ok=True)
	sheet.save(args.out)
	print("wrote %s" % args.out)


if __name__ == "__main__":
	main()
