#!/usr/bin/env python3
# AI, UI, logging, or other modifications first developed in AdvCiv-SAS (Simple Advanced Strategy)
# (c) 2026 wonderingabout & AI/LLM helpers (see Authors in AdvCiv-SAS's root README.md)

# <!-- custom: Draws the diplomacy screen's seven era backgrounds, one seamless texture per era, as the .tga files the theme reads, with several to choose from in each era's folder (the user's ideas, 2026-12-03).
# --add puts any picture beside them, such as a .dds from another mod, a .png or a .jpg: the theme showed nothing for a .dds, so it is written as a 32-bit .tga, the only kind that worked.
# Drawn by this script rather than taken from a picture, so there is no other artist's work in them, and a color or pattern is changed here and drawn again.
# They are dark and low in contrast, as white, red and green text is read on them. See KI#1082.3. (Claude code Opus 5.5) -->

# <!-- custom: argparse reads the output folder, random draws the same grain each time from a fixed seed, math makes waves, sys and Path find the shared module, and Pillow draws. (Claude code Opus 5.5) -->
import argparse
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageStat, PngImagePlugin

# <!-- custom: era_backgrounds, shared with CI's check, knows the pictures and writes the theme file; it needs no noqa: E402, which allows an import after a sys.path insert. (Claude code Opus 5.5) -->
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
import era_backgrounds

SIZE = 256
# <!-- custom: How strongly a pattern shows over its own average color, in percent: at full strength the text was harder to read than on the plain blue (the user, 2026-12-03).
# --strength changes it. (Claude code Opus 5.5) -->
STRENGTH_PCT = 55


def blurred(image, radius):
	# <!-- custom: Blurred on a 3 x 3 sheet of itself, so the edges still meet when the texture repeats. (Claude code Opus 5.5) -->
	sheet = Image.new(image.mode, (SIZE * 3, SIZE * 3))
	for x in range(3):
		for y in range(3):
			sheet.paste(image, (x * SIZE, y * SIZE))
	return sheet.filter(ImageFilter.GaussianBlur(radius)).crop((SIZE, SIZE, SIZE * 2, SIZE * 2))


def noise(rng, radius, spread):
	# <!-- custom: Soft grey noise around 128; a blur flattens it, so it is stretched back to the spread. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	image.putdata([rng.randrange(256) for _ in range(SIZE * SIZE)])
	if radius:
		image = blurred(image, radius)
	low, high = image.getextrema()
	image = image.point(lambda v: int(128 + ((v - low) / float(max(1, high - low)) - 0.5) * 2 * spread))
	# <!-- custom: A wide blur leaves few shades, which the stretch turns into steps with hard edges, so it is blurred again. (Claude code Opus 5.5) -->
	return blurred(image, radius / 3.0) if radius >= 8 else image


def tint(grey, color):
	# <!-- custom: 128 in the grey picture gives the color itself. (Claude code Opus 5.5) -->
	return Image.merge("RGB", [grey.point(lambda v, c=c: max(0, min(255, int(c * v / 128.0)))) for c in color])


def add(*images):
	total = images[0]
	for image in images[1:]:
		total = ImageChops.add(total, image, 1, -128)
	return total


def lines(draw_lines, radius=0):
	image = Image.new("L", (SIZE, SIZE), 128)
	draw_lines(ImageDraw.Draw(image))
	return blurred(image, radius) if radius else image


def clay(rng, color):
	# <!-- custom: Fired clay. (Claude code Opus 5.5) -->
	return tint(add(noise(rng, 14, 26), noise(rng, 3, 16), noise(rng, 0, 7)), color)


def greek_key(rng, color):
	# <!-- custom: Purple marble, Rome's imperial color, with faint bands of Greek key: plain blue marble looked dull and close to the modern steel (the user, 2026-12-03). (Claude code Opus 5.5) -->
	def draw_keys(draw):
		for top in (24, 152):
			for y in (top - 10, top + 50):
				draw.line((0, y, SIZE, y), fill=158, width=2)
			for x in range(0, SIZE, 64):
				key = [(0, 40), (0, 0), (48, 0), (48, 28), (20, 28), (20, 14), (34, 14)]
				draw.line([(x + 4 + kx, top + ky) for (kx, ky) in key], fill=158, width=4)
				draw.line((x + 4, top + 40, x + 68, top + 40), fill=158, width=4)
	return tint(add(lines(draw_keys, 0.8), noise(rng, 20, 22), noise(rng, 6, 14), noise(rng, 0, 4)), color)


def stone(rng, color):
	# <!-- custom: Stone blocks. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE), 128)
	draw = ImageDraw.Draw(image)
	for row in range(4):
		for column in range(-1, 2):
			x, y = column * 128 + (row % 2) * 64, row * 64
			shade = random.Random(row * 10 + column % 2).randrange(116, 142)
			draw.rectangle((x, y, x + 127, y + 63), fill=shade)
			draw.rectangle((x, y, x + 127, y + 63), outline=84, width=2)
			draw.line((x + 3, y + 3, x + 124, y + 3), fill=shade + 14)
	return tint(add(blurred(image, 1), noise(rng, 5, 16), noise(rng, 0, 6)), color)


def wood(rng, color):
	# <!-- custom: Walnut planks. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	pixels = image.load()
	for plank in range(4):
		phase, bend = rng.random() * 6.28, rng.randrange(3, 8)
		for x in range(plank * 64, plank * 64 + 64):
			for y in range(SIZE):
				wave = math.sin((x - plank * 64) / 3.2 + phase + bend * 0.15 * math.sin(2 * math.pi * y / SIZE))
				pixels[x, y] = int(126 + 9 * wave) if x % 64 > 1 else 70
	return tint(add(blurred(image, 1), noise(rng, 8, 14), noise(rng, 0, 5)), color)


def iron(rng, color):
	# <!-- custom: Riveted iron plates. (Claude code Opus 5.5) -->
	def draw_plates(draw):
		for x in (0, 128):
			for y in (0, 128):
				draw.rectangle((x, y, x + 127, y + 127), outline=92, width=2)
				draw.line((x + 2, y + 2, x + 125, y + 2), fill=148)
				for (rx, ry) in ((12, 12), (115, 12), (12, 115), (115, 115), (64, 12), (64, 115)):
					draw.ellipse((x + rx - 4, y + ry - 4, x + rx + 4, y + ry + 4), fill=150, outline=96)
	return tint(add(lines(draw_plates, 0.6), noise(rng, 12, 20), noise(rng, 1, 8)), color)


def steel(rng, color):
	# <!-- custom: Brushed steel. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	pixels = image.load()
	for y in range(SIZE):
		shade = rng.randrange(112, 145)
		for x in range(SIZE):
			pixels[x, y] = shade
	return tint(add(blurred(image, 0.7), noise(rng, 20, 10), noise(rng, 0, 4)), color)


def circuits(rng, color):
	# <!-- custom: Green circuit lines with a faint glow, kept dim: brighter ones crossed the light text and made it hard to read (the user, 2026-12-03). (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE), 100)
	draw = ImageDraw.Draw(image)
	for _ in range(26):
		x, y = rng.randrange(16) * 16 + 8, rng.randrange(16) * 16 + 8
		for _ in range(3):
			dx, dy = rng.choice(((1, 0), (0, 1), (-1, 0), (0, -1)))
			length = rng.randrange(1, 5) * 16
			for (ox, oy) in ((0, 0), (SIZE, 0), (-SIZE, 0), (0, SIZE), (0, -SIZE)):
				draw.line((x + ox, y + oy, x + dx * length + ox, y + dy * length + oy), fill=138, width=1)
			x, y = (x + dx * length) % SIZE, (y + dy * length) % SIZE
		draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=156)
	glow = blurred(image, 4)
	return tint(add(image, ImageChops.subtract(glow, Image.new("L", (SIZE, SIZE), 100), 1, 128)), color)


def wrapped(draw_shapes, radius=0.6, base=128):
	# <!-- custom: Draws the shapes on a 3 x 3 sheet and keeps the middle, so what leaves one side comes back at the other. (Claude code Opus 5.5) -->
	sheet = Image.new("L", (SIZE * 3, SIZE * 3), base)
	draw = ImageDraw.Draw(sheet)
	for x in range(3):
		for y in range(3):
			draw_shapes(draw, x * SIZE, y * SIZE)
	return sheet.filter(ImageFilter.GaussianBlur(radius)).crop((SIZE, SIZE, SIZE * 2, SIZE * 2))


def carvings(rng, color):
	# <!-- custom: Sandstone with carved spirals and waves. (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		for (cx, cy) in ((64, 64), (192, 192)):
			points = [(ox + cx + (4 + a * 1.7) * math.cos(a), oy + cy + (4 + a * 1.7) * math.sin(a)) for a in [k * 0.2 for k in range(95)]]
			draw.line(points, fill=96, width=4)
		for (cx, cy) in ((192, 64), (64, 192)):
			for row in (-16, 0, 16):
				draw.line([(ox + cx - 44 + k * 11, oy + cy + row + (8 if k % 2 else -8)) for k in range(9)], fill=98, width=4)
	return tint(add(wrapped(shapes, 0.9), noise(rng, 12, 18), noise(rng, 1, 10)), color)


def reeds(rng, color):
	# <!-- custom: Woven reeds. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	pixels = image.load()
	for x in range(SIZE):
		for y in range(SIZE):
			across = (x // 32 + y // 32) % 2
			pixels[x, y] = int(124 + 16 * math.sin(math.pi * ((y if across else x) % 8) / 8.0) - (22 if (x if across else y) % 32 < 2 else 0))
	return tint(add(image, noise(rng, 10, 12), noise(rng, 0, 5)), color)


def heraldry(rng, color):
	# <!-- custom: Lozenges with crosses, like a coat of arms. (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		for (cx, cy) in ((0, 0), (64, 64), (128, 0), (192, 64), (0, 128), (64, 192), (128, 128), (192, 192)):
			(x, y) = (ox + cx, oy + cy)
			draw.polygon([(x, y - 60), (x + 60, y), (x, y + 60), (x - 60, y)], outline=150)
			for (dx, dy) in ((0, 14), (14, 0)):
				draw.line((x - dx, y - dy, x + dx, y + dy), fill=154, width=5)
			for (dx, dy) in ((14, 0), (-14, 0), (0, 14), (0, -14)):
				draw.ellipse((x + dx - 5, y + dy - 5, x + dx + 5, y + dy + 5), fill=154)
	return tint(add(wrapped(shapes), noise(rng, 8, 12), noise(rng, 0, 6)), color)


def mail(rng, color):
	# <!-- custom: Chain mail. (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		for row in range(16):
			for column in range(16):
				(x, y) = (ox + column * 16 + (row % 2) * 8, oy + row * 16)
				draw.ellipse((x - 10, y - 10, x + 10, y + 10), outline=150, width=2)
	return tint(add(wrapped(shapes, 0.8, 108), noise(rng, 12, 12)), color)


def chart(rng, color):
	# <!-- custom: A sea chart's compass lines on old parchment. (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		(x, y) = (ox + 128, oy + 128)
		for k in range(16):
			(dx, dy) = (math.cos(k * math.pi / 8), math.sin(k * math.pi / 8))
			draw.line((x, y, x + dx * 180, y + dy * 180), fill=106, width=1)
		for (radius, width) in ((62, 2), (54, 1)):
			draw.ellipse((x - radius, y - radius, x + radius, y + radius), outline=98, width=width)
		for k in range(8):
			a = k * math.pi / 4
			reach = 50 if k % 2 == 0 else 32
			draw.polygon([(x + reach * math.cos(a), y + reach * math.sin(a)), (x + 9 * math.cos(a + 0.5), y + 9 * math.sin(a + 0.5)), (x, y), (x + 9 * math.cos(a - 0.5), y + 9 * math.sin(a - 0.5))], fill=98)
	return tint(add(wrapped(shapes), noise(rng, 18, 20), noise(rng, 2, 8)), color)


def damask(rng, color):
	# <!-- custom: Damask cloth, with leaves around a flower. (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		for (cx, cy) in ((64, 64), (192, 192)):
			(x, y) = (ox + cx, oy + cy)
			for k in range(8):
				a = k * math.pi / 4
				(px, py) = (x + 24 * math.cos(a), y + 24 * math.sin(a))
				draw.ellipse((px - 10, py - 10, px + 10, py + 10), fill=146)
			draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill=112)
		for (cx, cy) in ((192, 64), (64, 192)):
			(x, y) = (ox + cx, oy + cy)
			for side in (-1, 1):
				for level in (-1, 0, 1):
					draw.polygon([(x, y + level * 26 + 18), (x + side * 18, y + level * 26 + 4), (x + side * 34, y + level * 26 - 18), (x + side * 10, y + level * 26 - 8)], fill=146)
			draw.line((x, y - 44, x, y + 52), fill=146, width=3)
	return tint(add(wrapped(shapes, 0.9), noise(rng, 10, 8), noise(rng, 0, 6)), color)


def bricks(rng, color):
	# <!-- custom: Sooty factory bricks. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE), 88)
	draw = ImageDraw.Draw(image)
	for row in range(8):
		for column in range(5):
			x = column * 64 - (row % 2) * 32
			shade = random.Random(row * 10 + (column % 4 if row % 2 == 0 else column % 4 + 5)).randrange(112, 142)
			draw.rectangle((x + 2, row * 32 + 2, x + 61, row * 32 + 29), fill=shade)
	return tint(add(blurred(image, 0.9), noise(rng, 12, 18), noise(rng, 0, 7)), color)


def blueprint(rng, color):
	# <!-- custom: Blueprint paper. (Claude code Opus 5.5) -->
	def grid(draw):
		for k in range(0, SIZE, 16):
			shade = 158 if k % 64 == 0 else 140
			draw.line((k, 0, k, SIZE), fill=shade)
			draw.line((0, k, SIZE, k), fill=shade)
	return tint(add(lines(grid), noise(rng, 20, 10)), color)


def camouflage(rng, color):
	# <!-- custom: Camouflage cloth. (Claude code Opus 5.5) -->
	spots = noise(rng, 11, 127).point(lambda v: 102 if v < 104 else (126 if v < 142 else 150))
	return tint(add(blurred(spots, 0.7), noise(rng, 0, 6)), color)


def hexagons(rng, color):
	# <!-- custom: Hexagonal plates with lit edges. (Claude code Opus 5.5) -->
	(width, height) = (64, 128 / 3.0)
	def shapes(draw, ox, oy):
		for row in range(6):
			for column in range(4):
				(x, y) = (ox + column * width + (row % 2) * width / 2, oy + row * height)
				shade = random.Random(row * 4 + column).randrange(118, 134)
				points = [(x + 31 * math.sin(k * math.pi / 3), y + 27 * math.cos(k * math.pi / 3)) for k in range(6)]
				draw.polygon(points, fill=shade, outline=160)
	return tint(wrapped(shapes, 0.8, 92), color)


def space(rng, color):
	# <!-- custom: Stars and a nebula. (Claude code Opus 5.5) -->
	image = tint(noise(rng, 24, 80), color)
	draw = ImageDraw.Draw(image)
	for _ in range(70):
		(x, y, shade) = (rng.randrange(2, SIZE - 2), rng.randrange(2, SIZE - 2), rng.randrange(60, 130))
		draw.ellipse((x, y, x + rng.randrange(2), y + rng.randrange(2)), fill=(shade, shade, shade + 20))
	return image


def dunes(rng, color):
	# <!-- custom: Wind ripples on sand. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	pixels = image.load()
	for x in range(SIZE):
		for y in range(SIZE):
			wave = 9 * math.sin(2 * math.pi * x / SIZE) + 5 * math.sin(6 * math.pi * x / SIZE + 1)
			pixels[x, y] = int(126 + 15 * math.sin(2 * math.pi * (y + wave) / 32) + 5 * math.sin(2 * math.pi * (y - wave) / 64))
	return tint(add(image, noise(rng, 14, 16), noise(rng, 0, 8)), color)


def cuneiform(rng, color):
	# <!-- custom: Wedges pressed into a clay tablet. (Claude code Opus 5.5) -->
	marks = [(column * 16 + 4, row * 32 + 6, rng.randrange(3), rng.random() < 0.85) for row in range(8) for column in range(16)]
	def shapes(draw, ox, oy):
		for (x, y, kind, shown) in marks:
			(x, y) = (ox + x, oy + y)
			if not shown:
				continue
			if kind == 0:
				draw.polygon([(x - 3, y), (x + 4, y), (x, y + 17)], fill=100)
			elif kind == 1:
				draw.polygon([(x - 2, y + 3), (x - 2, y + 9), (x + 11, y + 6)], fill=100)
			else:
				draw.polygon([(x + 5, y + 1), (x - 2, y + 8), (x + 5, y + 15), (x + 2, y + 8)], fill=100)
		for row in range(8):
			draw.line((ox, oy + row * 32, ox + SIZE, oy + row * 32), fill=112)
	return tint(add(wrapped(shapes, 0.8), noise(rng, 14, 18), noise(rng, 1, 7)), color)


def stained_glass(rng, color):
	# <!-- custom: Window glass in lead, each pane in a shade near the color. (Claude code Opus 5.5) -->
	points = [(rng.randrange(SIZE), rng.randrange(SIZE), [int(c * rng.uniform(0.7, 1.2)) for c in color]) for _ in range(34)]
	image = Image.new("RGB", (SIZE, SIZE))
	pixels = image.load()
	for x in range(SIZE):
		for y in range(SIZE):
			near = []
			for (px, py, shade) in points:
				(dx, dy) = (abs(x - px), abs(y - py))
				near.append((math.hypot(min(dx, SIZE - dx), min(dy, SIZE - dy)), shade))
			near.sort(key=lambda pair: pair[0])
			pixels[x, y] = (12, 12, 14) if near[1][0] - near[0][0] < 3.5 else tuple(near[0][1])
	return blurred(image, 0.7)


def curtain(rng, color):
	# <!-- custom: A theatre curtain's folds: the user saw one in the first Renaissance wood (2026-12-03). (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	pixels = image.load()
	for x in range(SIZE):
		for y in range(SIZE):
			bend = 4 * math.sin(2 * math.pi * y / SIZE)
			fold = math.sin(2 * math.pi * (x + bend) / 64) + 0.4 * math.sin(2 * math.pi * (x + bend) / 32 + 1)
			pixels[x, y] = int(116 + 34 * fold)
	return tint(add(image, noise(rng, 10, 8), noise(rng, 0, 5)), color)


def parquet(rng, color):
	# <!-- custom: Palace parquet. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	draw = ImageDraw.Draw(image)
	for column in range(4):
		for row in range(4):
			for k in range(4):
				(x, y) = (column * 64, row * 64)
				box = (x + k * 16, y, x + k * 16 + 15, y + 63) if (column + row) % 2 else (x, y + k * 16, x + 63, y + k * 16 + 15)
				draw.rectangle(box, fill=rng.randrange(112, 140), outline=92)
	return tint(add(blurred(image, 0.7), noise(rng, 8, 14), noise(rng, 0, 5)), color)


def pipes(rng, color):
	# <!-- custom: Boiler pipes with joints. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	pixels = image.load()
	for x in range(SIZE):
		for y in range(SIZE):
			joint = (y + (x // 64) * 96) % 128 < 14
			edge = 2 if joint else 8
			place = (x % 64 - edge) / float(64 - 2 * edge)
			pixels[x, y] = int(98 + 56 * math.sin(math.pi * place) + (8 if joint else 0)) if 0 < place < 1 else 74
	return tint(add(blurred(image, 0.8), noise(rng, 12, 16), noise(rng, 0, 5)), color)


def concrete(rng, color):
	# <!-- custom: Cast concrete slabs with their round holes. (Claude code Opus 5.5) -->
	def slabs(draw):
		draw.line((0, 0, SIZE, 0), fill=88, width=3)
		draw.line((0, 0, 0, SIZE), fill=88, width=3)
		for (x, y) in ((56, 56), (200, 56), (56, 200), (200, 200)):
			draw.ellipse((x - 7, y - 7, x + 7, y + 7), fill=98, outline=146)
	return tint(add(lines(slabs, 0.8), noise(rng, 22, 22), noise(rng, 1, 10)), color)


def carbon(rng, color):
	# <!-- custom: Carbon fibre. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	pixels = image.load()
	for x in range(SIZE):
		for y in range(SIZE):
			across = ((x // 8) + (y // 8)) % 4 < 2
			pixels[x, y] = int(112 + 26 * math.sin(math.pi * ((x if across else y) % 8 + 0.5) / 8.0) - (0 if across else 14))
	return tint(add(image, noise(rng, 20, 16)), color)


def digits(rng, color):
	# <!-- custom: Falling digits, for the digital feel the user asked for. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE), 104)
	draw = ImageDraw.Draw(image)
	font = ImageFont.truetype("consola.ttf", 15)
	for column in range(16):
		(start, length) = (rng.randrange(16), rng.randrange(7, 14))
		for k in range(length):
			draw.text((column * 16 + 4, ((start + k) % 16) * 16), str(rng.randrange(2)), font=font, fill=106 + 48 * (k + 1) // length)
	return tint(image, color)


def handprints(rng, color):
	# <!-- custom: Hands left on a cave wall, the first signatures. (Claude code Opus 5.5) -->
	hands = ((60, 74, -0.3, 1), (190, 60, 0.35, -1), (122, 190, 0.1, 1), (226, 206, -0.15, -1))
	def shapes(draw, ox, oy):
		for (cx, cy, turn, side) in hands:
			(x, y) = (ox + cx, oy + cy)
			draw.ellipse((x - 14, y - 13, x + 14, y + 17), fill=94)
			for (angle, reach) in ((-0.55, 35), (-0.2, 41), (0.1, 41), (0.42, 35), (1.15, 28)):
				a = turn + side * angle
				draw.line((x, y, x + reach * math.sin(a), y - reach * math.cos(a)), fill=94, width=8)
				(tx, ty) = (x + reach * math.sin(a), y - reach * math.cos(a))
				draw.ellipse((tx - 4, ty - 4, tx + 4, ty + 4), fill=94)
	return tint(add(wrapped(shapes, 1.8), noise(rng, 18, 26), noise(rng, 2, 12)), color)


def constellations(rng, color):
	# <!-- custom: Star figures, as the Greeks drew them. (Claude code Opus 5.5) -->
	figures = (((26, 40), (58, 28), (84, 52), (70, 86), (104, 100)), ((160, 24), (192, 46), (226, 34), (206, 78), (192, 46)), ((34, 160), (66, 176), (60, 214), (98, 222), (66, 176)), ((150, 150), (186, 136), (222, 164), (204, 206), (164, 198), (150, 150)))
	dots = [(rng.randrange(SIZE), rng.randrange(SIZE), rng.randrange(190, 250)) for _ in range(60)]
	def shapes(draw, ox, oy):
		for figure in figures:
			draw.line([(ox + x, oy + y) for (x, y) in figure], fill=172, width=2)
			for (x, y) in figure:
				draw.ellipse((ox + x - 3, oy + y - 3, ox + x + 3, oy + y + 3), fill=235)
		for (x, y, shade) in dots:
			draw.point((ox + x, oy + y), fill=shade)
	return tint(add(wrapped(shapes, 0.5), noise(rng, 22, 24)), color)


def vines(rng, color):
	# <!-- custom: A manuscript's painted margin. (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		for column in (0, 1):
			base = ox + 64 + column * 128
			stem = [(base + 22 * math.sin(2 * math.pi * y / 128 + column * math.pi), oy + y) for y in range(0, SIZE + 1, 4)]
			draw.line(stem, fill=152, width=3)
			for k in range(8):
				(x, y) = stem[k * 8 + 2]
				side = 1 if k % 2 else -1
				curl = [(x + side * (15 + (13 - a * 1.7) * math.cos(a + math.pi)), y + (13 - a * 1.7) * math.sin(a + math.pi)) for a in [n * 0.3 for n in range(23)]]
				draw.line(curl, fill=150, width=2)
				draw.polygon([(x, y), (x - side * 10, y - 12), (x - side * 24, y - 8), (x - side * 13, y + 3)], fill=148)
	return tint(add(wrapped(shapes), noise(rng, 16, 18), noise(rng, 1, 6)), color)


def geometry(rng, color):
	# <!-- custom: A notebook page of circles, squares and proportions, after Leonardo's time. (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		(x, y) = (ox + 96, oy + 100)
		draw.ellipse((x - 70, y - 70, x + 70, y + 70), outline=182, width=2)
		draw.rectangle((x - 58, y - 46, x + 58, y + 70), outline=182, width=2)
		for k in range(6):
			a = k * math.pi / 3
			draw.ellipse((x + 35 * math.cos(a) - 35, y + 35 * math.sin(a) - 35, x + 35 * math.cos(a) + 35, y + 35 * math.sin(a) + 35), outline=177)
		draw.line((x - 70, y, x + 70, y), fill=177)
		draw.line((x, y - 70, x, y + 70), fill=177)
		for row in range(5):
			points = [(ox + 186 + k * 4, oy + 24 + row * 14 + random.Random(row * 40 + k).randrange(-3, 4)) for k in range(16)]
			draw.line(points, fill=180)
		draw.polygon([(ox + 180, oy + 238), (ox + 244, oy + 238), (ox + 212, oy + 184)], outline=186)
		draw.ellipse((ox + 193, oy + 201, ox + 231, oy + 239), outline=180)
		for row in range(3):
			points = [(ox + 24 + k * 4, oy + 198 + row * 14 + random.Random(row * 50 + k).randrange(-3, 4)) for k in range(30)]
			draw.line(points, fill=178)
	return tint(add(wrapped(shapes, 0.5), noise(rng, 20, 20), noise(rng, 2, 8)), color)


def railway(rng, color):
	# <!-- custom: Railway tracks on gravel. (Claude code Opus 5.5) -->
	def tracks(draw):
		for y in range(4, SIZE, 32):
			draw.rectangle((44, y, 212, y + 13), fill=104 + rng.randrange(12))
		for x in (76, 170):
			draw.rectangle((x, 0, x + 9, SIZE), fill=150)
			draw.line((x + 2, 0, x + 2, SIZE), fill=172, width=2)
	return tint(add(lines(tracks, 0.8), noise(rng, 14, 12), noise(rng, 1, 16)), color)


def city_lights(rng, color):
	# <!-- custom: Windows at night, a few still lit. (Claude code Opus 5.5) -->
	image = Image.new("RGB", (SIZE, SIZE), tuple(c // 2 for c in color))
	draw = ImageDraw.Draw(image)
	for tower in range(4):
		left = tower * 64
		draw.rectangle((left + 3, 0, left + 60, SIZE), fill=tuple(int(c * (0.8 + 0.12 * (tower % 3))) for c in color))
		for column in range(4):
			for row in range(16):
				lit = rng.random()
				shade = (76, 62, 30) if lit < 0.12 else (tuple(int(c * 1.35) for c in color) if lit < 0.5 else tuple(int(c * 0.6) for c in color))
				draw.rectangle((left + 9 + column * 12, row * 16 + 4, left + 15 + column * 12, row * 16 + 11), fill=shade)
	return blurred(image, 0.6)


def orbits(rng, color):
	# <!-- custom: A solar system's orbits, with a ringed planet. (Claude code Opus 5.5) -->
	dots = [(rng.randrange(SIZE), rng.randrange(SIZE), rng.randrange(180, 250)) for _ in range(70)]
	def shapes(draw, ox, oy):
		(x, y) = (ox + 128, oy + 128)
		for (radius, angle, size) in ((34, 0.6, 4), (58, 2.5, 6), (84, 4.4, 9), (114, 5.6, 5)):
			draw.ellipse((x - radius, y - radius * 0.62, x + radius, y + radius * 0.62), outline=178, width=2)
			(px, py) = (x + radius * math.cos(angle), y + radius * 0.62 * math.sin(angle))
			draw.ellipse((px - size, py - size, px + size, py + size), fill=196)
			if size == 9:
				draw.ellipse((px - 17, py - 4, px + 17, py + 4), outline=215, width=2)
		draw.ellipse((x - 12, y - 12, x + 12, y + 12), fill=225)
		for (dx, dy, shade) in dots:
			draw.point((ox + dx, oy + dy), fill=shade)
	return tint(add(wrapped(shapes), noise(rng, 24, 34)), color)


def pyramids(rng, color):
	# <!-- custom: Pyramids in the haze, one side in the shade. (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		for (x, base, size) in ((70, 118, 62), (166, 118, 42), (206, 246, 62), (110, 246, 42), (40, 246, 26)):
			draw.polygon([(ox + x - size, oy + base), (ox + x, oy + base - size), (ox + x + size, oy + base)], fill=148)
			draw.polygon([(ox + x, oy + base - size), (ox + x + size, oy + base), (ox + x + size * 0.25, oy + base)], fill=106)
		for base in (118, 246):
			draw.line((ox, oy + base, ox + SIZE, oy + base), fill=110, width=2)
	return tint(add(wrapped(shapes, 0.8), noise(rng, 16, 16), noise(rng, 0, 8)), color)


def tesserae(rng, color):
	# <!-- custom: A mosaic floor of many colors, in rings. (Claude code Opus 5.5) -->
	palette = (color, (78, 40, 26), (70, 58, 34), (26, 56, 52))
	image = Image.new("RGB", (SIZE, SIZE), (14, 13, 13))
	draw = ImageDraw.Draw(image)
	for x in range(0, SIZE, 8):
		for y in range(0, SIZE, 8):
			ring = int(math.hypot(x - 124, y - 124) / 22)
			base = palette[ring % 4] if ring < 6 else palette[(x // 64 + y // 64) % 2]
			draw.rectangle((x + 1, y + 1, x + 6, y + 6), fill=tuple(int(c * rng.uniform(0.72, 1.1)) for c in base))
	return blurred(image, 0.4)


def rose_window(rng, color):
	# <!-- custom: A cathedral's rose window. (Claude code Opus 5.5) -->
	hues = (color, (66, 26, 34), (24, 54, 44), (70, 54, 26), (46, 28, 66))
	shades = {}
	image = Image.new("RGB", (SIZE, SIZE))
	pixels = image.load()
	rings = ((0, 16, 1), (16, 44, 8), (44, 76, 16), (76, 112, 16), (112, 400, 12))
	for x in range(SIZE):
		for y in range(SIZE):
			(dx, dy) = (x - 127.5, y - 127.5)
			(radius, angle) = (math.hypot(dx, dy), (math.atan2(dy, dx) / (2 * math.pi)) % 1.0)
			ring = [k for (k, (low, high, _)) in enumerate(rings) if low <= radius < high][0]
			(low, high, panes) = rings[ring]
			place = angle * panes + (0.5 if ring % 2 else 0)
			pane = int(place) % panes
			side = min(place % 1.0, 1 - place % 1.0) * 2 * math.pi * radius / panes if panes > 1 else 99
			if radius - low < 2.2 or high - radius < 1.2 or side < 2 or min(x, y, SIZE - 1 - x, SIZE - 1 - y) < 2:
				pixels[x, y] = (12, 12, 14)
				continue
			if (ring, pane) not in shades:
				shades[(ring, pane)] = [int(c * rng.uniform(0.85, 1.15)) for c in hues[(ring + pane % 2 * 2) % 5]]
			pixels[x, y] = tuple(shades[(ring, pane)])
	return blurred(image, 0.7)


def painted_ceiling(rng, color):
	# <!-- custom: Gold stars on a chapel's blue ceiling. (Claude code Opus 5.5) -->
	image = tint(add(noise(rng, 20, 24), noise(rng, 2, 8)), color)
	draw = ImageDraw.Draw(image)
	for row in range(4):
		for column in range(4):
			(x, y) = (column * 64 + 16 + (row % 2) * 32, row * 64 + 32)
			points = []
			for k in range(16):
				r = (12 if k % 4 == 0 else 8) if k % 2 == 0 else 3
				points.append((x + r * math.sin(k * math.pi / 8), y - r * math.cos(k * math.pi / 8)))
			draw.polygon(points, fill=(92, 74, 32))
	return blurred(image, 0.6)


def newspaper(rng, color):
	# <!-- custom: A newspaper's columns, too faint to be read as text. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE), 134)
	draw = ImageDraw.Draw(image)
	for column in range(4):
		left = column * 64 + 5
		headline = rng.randrange(4) * 64
		for y in range(3, SIZE, 7):
			if headline <= y < headline + 15:
				draw.rectangle((left, y, left + 52, y + 5), fill=96)
				continue
			x = left
			while x < left + 50:
				word = min(rng.randrange(4, 13), left + 54 - x)
				draw.line((x, y + 1, x + word, y + 1), fill=112, width=2)
				x += word + 3
		draw.line((column * 64, 0, column * 64, SIZE), fill=108)
	return tint(add(blurred(image, 0.5), noise(rng, 16, 14), noise(rng, 0, 5)), color)


def radar(rng, color):
	# <!-- custom: A radar screen with its sweep. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE))
	pixels = image.load()
	for x in range(SIZE):
		for y in range(SIZE):
			(dx, dy) = (x - 127.5, y - 127.5)
			radius = math.hypot(dx, dy)
			sweep = ((math.atan2(dy, dx) / (2 * math.pi)) % 1.0)
			pixels[x, y] = int(104 + (52 * max(0, sweep - 0.72) / 0.28 if radius < 118 else 0))
	draw = ImageDraw.Draw(image)
	for radius in (30, 60, 90, 118):
		draw.ellipse((128 - radius, 128 - radius, 128 + radius, 128 + radius), outline=150)
	draw.line((10, 128, 246, 128), fill=144)
	draw.line((128, 10, 128, 246), fill=144)
	for (x, y) in ((170, 82), (74, 100), (96, 186), (196, 160)):
		draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=205)
	return tint(blurred(image, 0.7), color)


def metro_map(rng, color):
	# <!-- custom: A city's metro lines and stations. (Claude code Opus 5.5) -->
	image = Image.new("RGB", (SIZE * 3, SIZE * 3), color)
	draw = ImageDraw.Draw(image)
	routes = (((86, 30, 30), ((0, 40), (80, 40), (140, 100), (200, 100), (256, 40))), ((24, 62, 86), ((0, 200), (60, 200), (120, 140), (256, 140), (256, 200))), ((84, 68, 24), ((60, 0), (60, 130), (110, 180), (110, 220), (60, 256))), ((28, 72, 44), ((200, 0), (200, 170), (160, 210), (160, 226), (200, 256))))
	for ox in (0, SIZE, SIZE * 2):
		for oy in (0, SIZE, SIZE * 2):
			for (hue, route) in routes:
				draw.line([(ox + x, oy + y) for (x, y) in route], fill=hue, width=6, joint="curve")
			for (x, y) in ((40, 40), (60, 90), (140, 100), (200, 60), (200, 140), (110, 200), (30, 200), (160, 218)):
				draw.ellipse((ox + x - 7, oy + y - 7, ox + x + 7, oy + y + 7), fill=(84, 84, 88))
				draw.ellipse((ox + x - 4, oy + y - 4, ox + x + 4, oy + y + 4), fill=color)
	return blurred(image.crop((SIZE, SIZE, SIZE * 2, SIZE * 2)), 0.6)


def aurora(rng, color):
	# <!-- custom: Northern lights over another world. (Claude code Opus 5.5) -->
	image = Image.new("RGB", (SIZE, SIZE))
	pixels = image.load()
	for x in range(SIZE):
		for y in range(SIZE):
			(u, v) = (2 * math.pi * x / SIZE, 2 * math.pi * y / SIZE)
			green = max(0, math.sin(v + 0.9 * math.sin(u) + 0.3 * math.sin(3 * u))) ** 2
			violet = max(0, math.sin(v + 2.4 + 0.9 * math.sin(u + 1) + 0.25 * math.sin(4 * u))) ** 2
			pixels[x, y] = (int(color[0] + 46 * violet), int(color[1] + 52 * green), int(color[2] + 26 * green + 50 * violet))
	draw = ImageDraw.Draw(image)
	for _ in range(50):
		draw.point((rng.randrange(SIZE), rng.randrange(SIZE)), fill=(110, 110, 125))
	return image


def helix(rng, color):
	# <!-- custom: Strands of DNA. (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		for (column, left) in enumerate((64, 192)):
			def strand(y, turn, left=left, column=column):
				return ox + left + 30 * math.sin(2 * math.pi * y / 128 + turn + column)
			for y in range(0, SIZE, 12):
				draw.line((strand(y, 0), oy + y, strand(y, math.pi), oy + y), fill=146, width=2)
			for turn in (0, math.pi):
				draw.line([(strand(y, turn), oy + y) for y in range(0, SIZE + 1, 4)], fill=176, width=5)
	return tint(add(wrapped(shapes), noise(rng, 22, 18)), color)


def cast(draw_shapes):
	# <!-- custom: Shapes standing out of the metal, lit from the top left like cast iron: the first gears were flat and looked like a phone's settings icon, too modern for steam (the user, 2026-12-03).
	# Drawn four times larger and reduced, for clean thin edges; draw_shapes gets a scale besides the usual offset. (Claude code Opus 5.5) -->
	k = 4
	sheet = Image.new("L", (SIZE * k, SIZE * k), 0)
	draw = ImageDraw.Draw(sheet)
	for ox in (-SIZE, 0, SIZE):
		for oy in (-SIZE, 0, SIZE):
			draw_shapes(draw, lambda x, y, ox=ox, oy=oy: ((x + ox) * k, (y + oy) * k), k)
	mask = blurred(sheet.resize((SIZE, SIZE), Image.LANCZOS), 0.6)
	light = ImageChops.subtract(ImageChops.offset(mask, -1, -1), ImageChops.offset(mask, 1, 1), 2, 128)
	body = mask.point(lambda v: 122 + v * 14 // 255)
	return ImageChops.add(light.point(lambda v: 128 + (v - 128) * 2 // 5), body, 1, -128)


def wheel(draw, at, k, x, y, radius, teeth, spokes, turn=0.0):
	# <!-- custom: A spoked wheel, with teeth if it has any; a hole is drawn by painting the ground back. (Claude code Opus 5.5) -->
	def circle(r, fill):
		draw.ellipse((*at(x - r, y - r), *at(x + r, y + r)), fill=fill)
	if teeth:
		for tooth in range(teeth):
			a = turn + 2 * math.pi * tooth / teeth
			half = math.pi / teeth * 0.5
			draw.polygon([at(x + r * math.cos(b), y + r * math.sin(b)) for (r, b) in ((radius - 2, a - half), (radius + 5, a - half * 0.6), (radius + 5, a + half * 0.6), (radius - 2, a + half))], fill=255)
	circle(radius, 255)
	circle(radius * 0.8, 0)
	for spoke in range(spokes):
		a = turn + 2 * math.pi * spoke / spokes
		(dx, dy) = (math.cos(a), math.sin(a))
		draw.polygon([at(x - dy * 4, y + dx * 4), at(x + dx * radius * 0.84 - dy * 2, y + dy * radius * 0.84 + dx * 2), at(x + dx * radius * 0.84 + dy * 2, y + dy * radius * 0.84 - dx * 2), at(x + dy * 4, y - dx * 4)], fill=255)
	circle(max(5, radius * 0.2), 255)
	circle(2.5, 0)


def cogwheels(rng, color):
	# <!-- custom: Cast-iron cogwheels turning each other, as in a mill. (Claude code Opus 5.5) -->
	def shapes(draw, at, k):
		for (x, y, radius, teeth, spokes, turn) in ((74, 78, 56, 44, 6, 0.1), (164, 122, 34, 27, 5, 0.3), (206, 206, 42, 33, 6, 0.0), (214, 46, 26, 20, 4, 0.5), (96, 200, 46, 36, 6, 0.2)):
			wheel(draw, at, k, x, y, radius, teeth, spokes, turn)
	return tint(add(cast(shapes), noise(rng, 14, 16), noise(rng, 1, 10)), color)


def steam_engine(rng, color):
	# <!-- custom: A factory's beam engine: flywheel, beam, piston and rivetted boiler. (Claude code Opus 5.5) -->
	def shapes(draw, at, k):
		def box(a, b, c, d, fill=255):
			draw.rectangle((*at(a, b), *at(c, d)), fill=fill)
		def line(points, width):
			draw.line([at(*point) for point in points], fill=255, width=width * k)
		wheel(draw, at, k, 72, 148, 54, 0, 8)
		line(((36, 58), (216, 46)), 9)
		draw.polygon([at(120, 222), at(132, 54), at(142, 54), at(156, 222)], fill=255)
		draw.polygon([at(130, 214), at(136, 84), at(139, 84), at(146, 214)], fill=0)
		line(((40, 58), (84, 140)), 4)
		line(((208, 47), (208, 122)), 4)
		box(190, 120, 226, 206)
		box(184, 116, 232, 124)
		box(184, 202, 232, 210)
		for y in range(130, 200, 12):
			for x in (196, 220):
				draw.ellipse((*at(x - 1.6, y - 1.6), *at(x + 1.6, y + 1.6)), fill=0)
		box(0, 222, 256, 228)
		for x in range(8, 256, 16):
			draw.ellipse((*at(x - 2, 236), *at(x + 2, 240)), fill=255)
		box(0, 246, 256, 249)
	return tint(add(cast(shapes), noise(rng, 14, 16), noise(rng, 1, 10)), color)


def locomotive(rng, color):
	# <!-- custom: A steam locomotive on its rail, with smoke. (Claude code Opus 5.5) -->
	smoke = [(84 + step * 12 + rng.randrange(-4, 5), 78 - step * 4 + rng.randrange(-5, 6), 8 + step * 1.3) for step in range(11)]
	def shapes(draw, at, k):
		def box(a, b, c, d, fill=255):
			draw.rectangle((*at(a, b), *at(c, d)), fill=fill)
		box(60, 120, 172, 158)
		draw.ellipse((*at(50, 120), *at(72, 158)), fill=255)
		for x in (90, 116, 142):
			box(x, 120, x + 2, 158, 0)
		draw.polygon([at(72, 88), at(94, 88), at(88, 100), at(88, 121), at(78, 121), at(78, 100)], fill=255)
		draw.ellipse((*at(112, 106), *at(132, 132)), fill=255)
		box(172, 92, 214, 170)
		box(164, 86, 222, 93)
		box(182, 102, 204, 124, 0)
		box(54, 158, 214, 170)
		draw.polygon([at(54, 166), at(54, 196), at(32, 196)], fill=255)
		for (x, radius) in ((80, 15), (114, 25), (168, 25)):
			wheel(draw, at, k, x, 199 - radius, radius, 0, 10)
		draw.line([at(80, 178), at(114, 178), at(168, 178)], fill=255, width=4 * k)
		box(0, 199, 256, 203)
		for x in range(0, 256, 16):
			box(x + 3, 206, x + 12, 211)
	image = add(cast(shapes), noise(rng, 14, 14), noise(rng, 1, 9))
	draw_smoke = wrapped(lambda draw, ox, oy: [draw.ellipse((ox + x - r, oy + y - r, ox + x + r, oy + y + r), fill=144) for (x, y, r) in smoke], 5)
	return tint(add(image, draw_smoke), color)


def cave_paintings(rng, color):
	# <!-- custom: Bison, a deer and hunters painted on a cave wall, in shades close to the rock so text stays readable over them (the user's idea, 2026-12-03). (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		def line(points, width, x0, y0, side):
			points = [(ox + x0 + side * x, oy + y0 + y) for (x, y) in points]
			draw.line(points, fill=92, width=width, joint="curve")
		def blob(points, x0, y0, side):
			draw.polygon([(ox + x0 + side * x, oy + y0 + y) for (x, y) in points], fill=92)
		for (x, y, side) in ((24, 34, 1), (236, 168, -1)):
			blob([(0, 34), (4, 22), (12, 14), (22, 4), (34, 0), (46, 6), (62, 14), (82, 14), (92, 20), (95, 32), (90, 44), (76, 46), (56, 48), (38, 52), (24, 50), (14, 46), (6, 44)], x, y, side)
			line([(10, 18), (2, 12), (4, 4)], 3, x, y, side)
			line([(16, 14), (12, 6), (16, 0)], 3, x, y, side)
			for (top, foot) in ((28, 24), (40, 42), (76, 74), (88, 92)):
				line([(top, 44), (foot, 68)], 5, x, y, side)
			line([(94, 22), (102, 32), (100, 44)], 2, x, y, side)
			line([(8, 46), (6, 56)], 4, x, y, side)
		(x, y) = (150, 40)
		blob([(20, 34), (14, 12), (4, 16), (2, 11), (14, 2), (20, 6), (30, 26), (62, 28), (70, 34), (66, 46), (52, 44), (34, 48), (24, 44)], x, y, 1)
		for (points, width) in (([(15, 4), (12, -10), (2, -18)], 2), ([(12, -8), (18, -20)], 2), ([(17, 4), (24, -8), (32, -20)], 2), ([(24, -8), (22, -22)], 2), ([(28, 44), (24, 72)], 3), ([(36, 44), (40, 72)], 3), ([(58, 42), (54, 72)], 3), ([(64, 42), (70, 72)], 3)):
			line(points, width, x, y, 1)
		for (x, y, side) in ((30, 152, 1), (64, 168, 1), (98, 150, 1)):
			draw.ellipse((ox + x - 5, oy + y - 5, ox + x + 5, oy + y + 5), fill=92)
			line([(0, 4), (-2, 30)], 5, x, y, side)
			line([(-2, 30), (-11, 50)], 4, x, y, side)
			line([(-2, 30), (9, 48)], 4, x, y, side)
			line([(-12, 20), (0, 11), (14, 8)], 3, x, y, side)
			line([(-12, 14), (32, 2)], 2, x, y, side)
	return tint(add(wrapped(shapes, 1.1), noise(rng, 18, 24), noise(rng, 2, 14)), color)


def forest(rng, color):
	# <!-- custom: Firs fading into the mist, far ones paler. (Claude code Opus 5.5) -->
	trees = []
	for (base, shade, size) in ((92, 136, 0.7), (172, 120, 0.9), (254, 102, 1.15)):
		for k in range(9):
			trees.append((k * 29 + rng.randrange(-7, 8), base + rng.randrange(-4, 5), shade + rng.randrange(-3, 4), size * rng.uniform(0.75, 1.2)))
	image = Image.new("L", (SIZE * 2, SIZE), 148)
	draw = ImageDraw.Draw(image)
	for (x, base, shade, size) in trees:
		for ox in (-SIZE, 0, SIZE, SIZE * 2):
			left = ox + x + SIZE // 2
			for layer in range(5):
				top = base - (86 - layer * 14) * size
				half = (7 + layer * 4) * size
				draw.polygon([(left, top), (left + half, top + 24 * size), (left - half, top + 24 * size)], fill=shade)
			draw.rectangle((left - 2, base - 12 * size, left + 2, base + 90), fill=shade)
	image = image.crop((SIZE // 2, 0, SIZE // 2 + SIZE, SIZE))
	return tint(add(blurred(image, 0.9), noise(rng, 18, 16), noise(rng, 1, 6)), color)


def discovery(rng, color):
	# <!-- custom: A chart from the Age of Discovery: a compass rose and its lines, a caravel and a sea serpent.
	# The damask flowers it replaced as the Renaissance's default looked weak in game (the user, 2026-12-03). (Claude code Opus 5.5) -->
	def shapes(draw, ox, oy):
		(x, y) = (ox + 188, oy + 190)
		for k in range(16):
			a = k * math.pi / 8
			draw.line((x, y, x + 182 * math.cos(a), y + 182 * math.sin(a)), fill=140)
		draw.ellipse((x - 46, y - 46, x + 46, y + 46), fill=124, outline=164, width=2)
		draw.ellipse((x - 40, y - 40, x + 40, y + 40), outline=150)
		for (reach, start) in ((30, math.pi / 4), (46, 0)):
			for k in range(4):
				a = start + k * math.pi / 2
				tip = (x + reach * math.cos(a), y + reach * math.sin(a))
				for (side, shade) in ((0.55, 168), (-0.55, 138)):
					draw.polygon([tip, (x + 9 * math.cos(a + side * 1.4), y + 9 * math.sin(a + side * 1.4)), (x, y)], fill=shade)
		(x, y) = (ox + 20, oy + 18)
		def shape(points, shade):
			draw.polygon([(x + px, y + py) for (px, py) in points], fill=shade)
		shape([(4, 72), (16, 78), (70, 78), (84, 66), (94, 64), (84, 94), (74, 101), (24, 101), (10, 92)], 160)
		for (left, top, foot) in ((28, 12, 78), (54, 0, 78), (76, 24, 72)):
			draw.line((x + left, y + top, x + left, y + foot), fill=160, width=2)
		shape([(16, 22), (30, 20), (40, 24), (44, 44), (38, 64), (28, 60), (14, 62), (22, 44)], 166)
		shape([(44, 10), (58, 8), (70, 14), (74, 38), (66, 64), (54, 60), (40, 62), (50, 38)], 166)
		shape([(76, 26), (92, 58), (76, 58)], 158)
		shape([(54, 0), (66, -4), (54, -7)], 164)
		draw.line((x + 48, y + 34, x + 72, y + 34), fill=142, width=4)
		draw.line((x + 60, y + 14, x + 58, y + 58), fill=142, width=4)
		for (wave_x, wave_y) in ((20, 126), (60, 132), (100, 126), (30, 226), (84, 238), (150, 14)):
			draw.arc((ox + wave_x, oy + wave_y, ox + wave_x + 16, oy + wave_y + 10), 180, 360, fill=152, width=2)
			draw.arc((ox + wave_x + 15, oy + wave_y, ox + wave_x + 31, oy + wave_y + 10), 180, 360, fill=152, width=2)
		(x, y) = (ox + 22, oy + 168)
		for (k, size) in enumerate((22, 18, 14)):
			draw.arc((x + 18 + k * 24, y + 22 - size, x + 18 + k * 24 + size, y + 22 + size), 180, 360, fill=158, width=6)
		draw.line([(x + 10, y + 22), (x + 6, y + 8), (x + 8, y - 6), (x + 2, y - 14), (x - 8, y - 12)], fill=158, width=6, joint="curve")
		draw.polygon([(x + 88, y + 22), (x + 98, y + 6), (x + 104, y + 14), (x + 94, y + 23)], fill=158)
	return tint(add(wrapped(shapes, 0.5), noise(rng, 20, 18), noise(rng, 1, 7)), color)


# <!-- custom: The classical era's subjects come from all over the world: the first ones, Greek keys, laurels and columns, were hard to recognize and only Western (the user, 2026-12-03). (Claude code Opus 5.5) -->
def temples(rng, color):
	# <!-- custom: A Greek temple, an Indian stupa, a Chinese pagoda, a stepped pyramid of the Americas, a Roman aqueduct and Aksum's obelisks. (Claude code Opus 5.5) -->
	def shapes(draw, at, k):
		def box(a, b, c, d, fill=255):
			draw.rectangle((*at(a, b), *at(c, d)), fill=fill)
		def poly(points, fill=255):
			draw.polygon([at(*point) for point in points], fill=fill)
		for base in (116, 244):
			box(0, base, 256, base + 3)
		box(6, 108, 90, 115)
		box(10, 103, 86, 107)
		for x in range(13, 84, 12):
			box(x, 60, x + 6, 103)
			box(x - 1, 57, x + 7, 60)
		box(9, 49, 87, 56)
		poly([(7, 48), (48, 26), (89, 48)])
		poly([(22, 45), (48, 31), (74, 45)], 0)
		draw.pieslice((*at(102, 58), *at(166, 148)), 180, 360, fill=255)
		box(98, 103, 170, 115)
		box(127, 47, 141, 58)
		for (y, half) in ((44, 12), (38, 9), (32, 6)):
			poly([(134 - half, y + 3), (134, y - 2), (134 + half, y + 3)])
		box(133, 22, 135, 46)
		for (left, right) in ((110, 114), (124, 128), (140, 144), (154, 158)):
			box(left, 107, right, 111, 0)
		for (level, half) in enumerate((31, 27, 23, 19, 15)):
			y = 115 - level * 17
			box(212 - half + 8, y - 11, 212 + half - 8, y)
			poly([(212 - half - 3, y - 14), (212 - half + 8, y - 11), (212 + half - 8, y - 11), (212 + half + 3, y - 14), (212 + half - 10, y - 17), (212 - half + 10, y - 17)])
			box(209, y - 8, 215, y - 1, 0)
		box(211, 18, 213, 32)
		for level in range(6):
			box(8 + level * 8, 232 - level * 12, 104 - level * 8, 243 - level * 12)
		box(45, 154, 67, 170)
		box(52, 160, 60, 171, 0)
		poly([(48, 172), (64, 172), (70, 243), (42, 243)], 0)
		for y in range(174, 243, 5):
			box(45, y, 67, y + 1)
		box(116, 172, 196, 243)
		for x in range(120, 190, 19):
			draw.pieslice((*at(x, 206), *at(x + 14, 222)), 180, 360, fill=0)
			box(x, 214, x + 14, 243, 0)
			draw.pieslice((*at(x, 180), *at(x + 14, 194)), 180, 360, fill=0)
			box(x, 187, x + 14, 200, 0)
		for (x, top, half) in ((214, 148, 7), (238, 176, 6)):
			box(x - half, top + half, x + half, 243)
			draw.ellipse((*at(x - half, top), *at(x + half, top + half * 2)), fill=255)
			for y in range(top + 14, 236, 14):
				box(x - 3, y, x + 3, y + 5, 0)
	return tint(add(cast(shapes), noise(rng, 16, 16), noise(rng, 1, 9)), color)


def caravan(rng, color):
	# <!-- custom: Camels on the Silk Road, which joined the classical world from China to Rome. (Claude code Opus 5.5) -->
	def shapes(draw, at, k):
		def line(points, width):
			draw.line([at(*point) for point in points], fill=255, width=int(width * k), joint="curve")
		for (top, shift) in ((92, 0), (220, 128)):
			line([(x - 128, top + 16 + 7 * math.sin(2 * math.pi * x / 256)) for x in range(0, 513, 8)], 2.5)
			line([(x - 128, top + 28 + 5 * math.sin(2 * math.pi * x / 256 + 2)) for x in range(0, 513, 8)], 1.5)
			for camel in range(3):
				x = (camel * 76 + shift) % 256 + 8
				y = top - 42
				draw.polygon([at(x + px, y + py) for (px, py) in ((10, 20), (15, 8), (19, 6), (24, 17), (30, 18), (35, 6), (39, 7), (44, 20), (45, 30), (36, 35), (20, 35), (10, 31))], fill=255)
				line([(x + 13, y + 26), (x + 4, y + 25), (x + 1, y + 10), (x - 1, y + 4)], 5)
				draw.polygon([at(x + px, y + py) for (px, py) in ((2, 0), (-9, 5), (-9, 9), (2, 9))], fill=255)
				for (leg, foot) in ((14, 11), (19, 21), (37, 34), (41, 43)):
					line([(x + leg, y + 32), (x + foot, y + 56)], 3)
				draw.rectangle((*at(x + 23, y + 18), *at(x + 31, y + 30)), fill=0)
				line([(x + 45, y + 22), (x + 49, y + 32)], 1.5)
	return tint(add(cast(shapes), noise(rng, 18, 20), noise(rng, 1, 10)), color)


def great_wall(rng, color):
	# <!-- custom: The Great Wall over misty hills. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE, SIZE), 146)
	draw = ImageDraw.Draw(image)
	for (base, height, waves, start, shade) in ((70, 18, 2, 0.4, 138), (134, 24, 1, 2.2, 124), (208, 26, 2, 4.4, 108)):
		def ridge(x, base=base, height=height, waves=waves, start=start):
			return base + height * math.sin(2 * math.pi * waves * x / SIZE + start)
		draw.polygon([(0, SIZE)] + [(x, ridge(x)) for x in range(0, SIZE + 1, 2)] + [(SIZE, SIZE)], fill=shade)
		size = 5 + (base - 60) // 16
		for x in range(0, SIZE, 2):
			draw.line((x, ridge(x) - size, x, ridge(x) + 2), fill=shade + 26, width=2)
			if x % 8 < 4:
				draw.line((x, ridge(x) - size - 3, x, ridge(x) - size), fill=shade + 26, width=2)
		for x in (40, 168):
			y = ridge(x)
			draw.rectangle((x - size, y - size * 2.4, x + size, y + 3), fill=shade + 32)
			for gap in (-size, 0, size - 3):
				draw.rectangle((x + gap, y - size * 2.4 - 3, x + gap + 3, y - size * 2.4), fill=shade + 32)
			draw.rectangle((x - 1, y - size * 1.6, x + 1, y - size), fill=shade - 8)
	return tint(add(blurred(image, 0.7), noise(rng, 18, 14), noise(rng, 1, 6)), color)


def warriors(rng, color):
	# <!-- custom: China's terracotta army. (Claude code Opus 5.5) -->
	def shapes(draw, at, k):
		for (row, base) in enumerate((124, 252)):
			for column in range(5):
				x = column * 51.2 + 25 * (row % 2) + 14
				def poly(points, fill=255):
					draw.polygon([at(x + px, base + py) for (px, py) in points], fill=fill)
				poly([(-9, 0), (-11, -34), (11, -34), (9, 0)])
				poly([(-18, -38), (-13, -72), (-5, -77), (5, -77), (13, -72), (18, -38), (12, -36), (-12, -36)])
				draw.ellipse((*at(x - 8, base - 98), *at(x + 8, base - 76)), fill=255)
				draw.ellipse((*at(x + 1, base - 106), *at(x + 8, base - 96)), fill=255)
				for y in range(-70, -40, 7):
					draw.line((*at(x - 9, base + y), *at(x + 9, base + y)), fill=0, width=k)
				draw.line((*at(x, base - 34), *at(x, base)), fill=0, width=k)
				draw.line((*at(x - 11, base - 68), *at(x - 13, base - 42)), fill=0, width=k)
				draw.line((*at(x + 11, base - 68), *at(x + 13, base - 42)), fill=0, width=k)
	return tint(add(cast(shapes), noise(rng, 14, 18), noise(rng, 1, 12)), color)


def trireme(rng, color):
	# <!-- custom: Oared warships of the Mediterranean. (Claude code Opus 5.5) -->
	def shapes(draw, at, k):
		for (x, y) in ((12, 8), (140, 136)):
			def poly(points, fill=255):
				draw.polygon([at(x + px, y + py) for (px, py) in points], fill=fill)
			def line(points, width):
				draw.line([at(x + px, y + py) for (px, py) in points], fill=255, width=int(width * k), joint="curve")
			poly([(0, 78), (10, 74), (16, 64), (26, 68), (112, 68), (124, 60), (130, 46), (136, 50), (130, 72), (118, 84), (24, 84)])
			draw.ellipse((*at(x + 18, y + 71), *at(x + 24, y + 75)), fill=0)
			line([(134, 48), (128, 40), (122, 42)], 3)
			line([(70, 8), (70, 68)], 3)
			poly([(38, 14), (102, 14), (108, 34), (102, 54), (38, 54), (44, 34)])
			for px in (54, 70, 86):
				poly([(px, 16), (px + 2, 16), (px + 5, 34), (px + 2, 53), (px, 53), (px + 3, 34)], 0)
			for px in range(32, 112, 8):
				line([(px, 80), (px - 9, 98)], 1.6)
			for px in range(-6, 130, 17):
				draw.arc((*at(x + px, y + 98), *at(x + px + 17, y + 108)), 180, 360, fill=255, width=int(1.5 * k))
	return tint(add(cast(shapes), noise(rng, 20, 18), noise(rng, 1, 6)), color)


def coins(rng, color):
	# <!-- custom: Coins of the classical world: China's with the square hole, India's punched one, Greece's star and Rome's wreath. (Claude code Opus 5.5) -->
	def shapes(draw, at, k):
		for (index, (x, y)) in enumerate(((44, 44), (172, 44), (108, 108), (236, 108), (44, 172), (172, 172), (108, 236), (236, 236))):
			def circle(r, fill):
				draw.ellipse((*at(x - r, y - r), *at(x + r, y + r)), fill=fill)
			kind = (0, 1, 2, 3, 2, 3, 0, 1)[index]
			circle(33, 255)
			circle(29, 0)
			circle(27, 150)
			if kind == 0:
				draw.rectangle((*at(x - 10, y - 10), *at(x + 10, y + 10)), fill=255)
				draw.rectangle((*at(x - 7, y - 7), *at(x + 7, y + 7)), fill=0)
				for (dx, dy) in ((0, -18), (0, 18), (-18, 0), (18, 0)):
					draw.rectangle((*at(x + dx - 4, y + dy - 1), *at(x + dx + 4, y + dy + 1)), fill=255)
					draw.rectangle((*at(x + dx - 1, y + dy - 4), *at(x + dx + 1, y + dy + 4)), fill=255)
			elif kind == 1:
				for spoke in range(12):
					a = spoke * math.pi / 6
					draw.line((*at(x, y), *at(x + 21 * math.cos(a), y + 21 * math.sin(a))), fill=255, width=2 * k)
				draw.ellipse((*at(x - 22, y - 22), *at(x + 22, y + 22)), outline=255, width=2 * k)
				circle(6, 255)
			elif kind == 2:
				draw.polygon([at(x + (20 if p % 2 == 0 else 8) * math.sin(p * math.pi / 8), y - (20 if p % 2 == 0 else 8) * math.cos(p * math.pi / 8)) for p in range(16)], fill=255)
			else:
				for leaf in range(-7, 8):
					a = math.pi / 2 + leaf * 0.38
					(lx, ly) = (x + 18 * math.cos(a), y + 18 * math.sin(a))
					draw.ellipse((*at(lx - 4, ly - 4), *at(lx + 4, ly + 4)), fill=255)
				circle(6, 255)
	return tint(add(cast(shapes), noise(rng, 16, 18), noise(rng, 1, 9)), color)


def lotus(rng, color):
	# <!-- custom: Lotus medallions, as carved on India's stupas. (Claude code Opus 5.5) -->
	def shapes(draw, at, k):
		for (x, y, size) in ((64, 64, 1.0), (192, 192, 1.0), (192, 64, 0.5), (64, 192, 0.5)):
			for (petals, inner, outer, width, turn, fill) in ((16, 30, 56, 9, 0.5, 255), (12, 16, 40, 9, 0.0, 190), (8, 6, 24, 7, 0.5, 255)):
				for petal in range(petals):
					a = 2 * math.pi * (petal + turn) / petals
					(c, s) = (math.cos(a) * size, math.sin(a) * size)
					shape = ((inner, 0), ((inner + outer) / 2, width), (outer - 5, width * 0.6), (outer, 0), (outer - 5, -width * 0.6), ((inner + outer) / 2, -width))
					points = [at(x + r * c - w * s, y + r * s + w * c) for (r, w) in shape]
					draw.polygon(points, fill=fill)
					draw.line(points + [points[0]], fill=0, width=k)
			draw.ellipse((*at(x - 8 * size, y - 8 * size), *at(x + 8 * size, y + 8 * size)), fill=255)
	return tint(add(cast(shapes), noise(rng, 16, 16), noise(rng, 1, 8)), color)


def scales(rng, color):
	# <!-- custom: Scale armour, worn from Rome to China. (Claude code Opus 5.5) -->
	image = Image.new("L", (SIZE * 2, SIZE * 2 + 64), 90)
	draw = ImageDraw.Draw(image)
	for row in range(17, -2, -1):
		for column in range(-1, 17):
			(x, y) = (column * 32 + (row % 2) * 16, row * 32)
			draw.rounded_rectangle((x + 1, y - 22, x + 31, y + 40), radius=15, fill=136 + (column * 7 + row * 5) % 3 * 4, outline=90, width=2)
			draw.line((x + 16, y + 8, x + 16, y + 34), fill=152, width=2)
	image = image.crop((0, 0, SIZE * 2, SIZE * 2)).resize((SIZE, SIZE), Image.LANCZOS)
	return tint(add(image, noise(rng, 16, 18), noise(rng, 0, 6)), color)


# <!-- custom: In the order of CIV4EraInfos.xml, as the theme's styles number them.
# Each era has several to choose from (the user's idea, 2026-12-03); the SAS_EXE_P_DYNAM_DIPLO_PIC_* settings say which is shown, chosen with the user so that each era is recognized at once.
# Add new ones at the end, as players choose them by number. (Claude code Opus 5.5) -->
def cracks(rng, count, fill=100):
	# <!-- custom: Hairline cracks wandering across the picture, wrapped so they continue over its edges. (Claude code Opus 5.5) -->
	paths = []
	for _ in range(count):
		(x, y, angle) = (rng.uniform(0, SIZE), rng.uniform(0, SIZE), rng.uniform(0, 2 * math.pi))
		points = [(x, y)]
		for _ in range(rng.randrange(8, 20)):
			angle += rng.uniform(-0.7, 0.7)
			(x, y) = (x + 7 * math.cos(angle), y + 7 * math.sin(angle))
			points.append((x, y))
		paths.append(points)

	def shapes(draw, ox, oy):
		for points in paths:
			draw.line([(ox + px, oy + py) for (px, py) in points], fill=fill, width=1)
	return wrapped(shapes, 0.5)


def weathered(pattern, wear=0.55):
	# <!-- custom: The drawn patterns looked like clean computer art, too modern for Classical (the user, 2026-12-03), so this wears one down like an old fresco or relief: blotches where it faded into the bare color, a softer edge and a few cracks. (Claude code Opus 5.5) -->
	def worn(rng, color):
		image = pattern(rng, color).filter(ImageFilter.GaussianBlur(0.9))
		bare = tint(add(noise(rng, 10, 14), noise(rng, 0, 5)), color)
		blotches = noise(rng, 16, 128).point(lambda v: max(0, min(255, int((v - 128) * 3 * wear + 128 * wear))))
		return ImageChops.multiply(Image.composite(bare, image, blotches), tint(cracks(rng, 6), (255, 255, 255)))
	return worn


def fresco(rng, color):
	# <!-- custom: Old lime plaster with a faded painted band and cracks, as on a Roman or Minoan wall. (Claude code Opus 5.5) -->
	def band(draw):
		for y in (40, 168):
			draw.rectangle((0, y, SIZE, y + 22), fill=146)
			draw.line((0, y - 4, SIZE, y - 4), fill=140, width=2)
			draw.line((0, y + 26, SIZE, y + 26), fill=140, width=2)
			for x in range(0, SIZE, 32):
				draw.ellipse((x + 10, y + 5, x + 22, y + 17), fill=120)
	return weathered(lambda rng, color: tint(add(lines(band, 1.2), noise(rng, 22, 20), noise(rng, 3, 12), cracks(rng, 10)), color), 0.4)(rng, color)


def papyrus(rng, color):
	# <!-- custom: Papyrus: strips of reed laid across each other, pressed into a sheet. (Claude code Opus 5.5) -->
	def strips(draw):
		for x in range(0, SIZE, 16):
			draw.line((x, 0, x, SIZE), fill=118 + (x // 16) % 3 * 6, width=2)
		for y in range(0, SIZE, 21):
			draw.line((0, y, SIZE, y), fill=136, width=1)
	return tint(add(lines(strips, 1.0), noise(rng, 18, 16), noise(rng, 1, 12)), color)


class Engraving(object):
	# <!-- custom: Fine ink lines with hatched shading, as the era's own engravings, drawn four times larger and reduced: the cast reliefs looked drawn on a computer (the user, 2026-12-03). (Claude code Opus 5.5) -->
	def __init__(self, ink=0):
		self.k = 4
		self.ink = ink
		self.sheet = Image.new("L", (SIZE * self.k, SIZE * self.k), 128)
		self.draw = ImageDraw.Draw(self.sheet)

	def scaled(self, points):
		return [(x * self.k, y * self.k) for (x, y) in points]

	def line(self, points, width=0.9):
		self.draw.line(self.scaled(points), fill=self.ink, width=max(1, int(width * 1.45 * self.k)), joint="curve")

	def shape(self, points, width=0.9, fill=102):
		self.draw.polygon(self.scaled(points), fill=fill)
		self.line(points + points[:1], width)

	def box(self, x0, y0, x1, y1, width=0.9, fill=102):
		self.shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], width, fill)

	def circle(self, x, y, radius, width=0.9, fill=None):
		self.draw.ellipse(self.scaled([(x - radius, y - radius), (x + radius, y + radius)]), outline=self.ink, width=max(1, int(width * 1.45 * self.k)), fill=fill)

	def hatch(self, points, step=2.9, slope=1.0, width=0.85):
		mask = Image.new("L", self.sheet.size, 0)
		ImageDraw.Draw(mask).polygon(self.scaled(points), fill=255)
		ruled = Image.new("L", self.sheet.size, 0)
		draw = ImageDraw.Draw(ruled)
		offset = -SIZE * 2.0
		while offset < SIZE * 2:
			draw.line(self.scaled([(0, offset), (SIZE, offset + SIZE * slope)]), fill=255, width=max(1, int(width * self.k)))
			offset += step * (1 + abs(slope)) ** 0.5
		self.sheet.paste(self.ink, mask=ImageChops.multiply(mask, ruled))

	def finished(self):
		return self.sheet.resize((SIZE, SIZE), Image.LANCZOS)


def engraved_beam_engine(rng, color):
	# <!-- custom: A Watt beam engine in its frame, as engraved plates of the time show it: flywheel and crank, beam on its columns, cylinder, governor and masonry. (Claude code Opus 5.5) -->
	e = Engraving()
	(wx, wy, r) = (62, 142, 47)
	for (radius, width) in ((r, 1.1), (r - 2.2, 0.6), (r - 6.5, 0.9)):
		e.circle(wx, wy, radius, width)
	for spoke in range(8):
		a = math.pi * spoke / 4 + 0.2
		(c, s) = (math.cos(a), math.sin(a))
		e.line([(wx + c * 7 - s * 2.6, wy + s * 7 + c * 2.6), (wx + c * 40 - s * 1.2, wy + s * 40 + c * 1.2)], 0.7)
		e.line([(wx + c * 7 + s * 2.6, wy + s * 7 - c * 2.6), (wx + c * 40 + s * 1.2, wy + s * 40 - c * 1.2)], 0.7)
	e.circle(wx, wy, 7, 1, 128)
	e.circle(wx, wy, 2.4, 0.8, 80)
	for x in (112, 148):
		e.box(x, 92, x + 9, 190)
		e.hatch([(x + 5, 92), (x + 9, 92), (x + 9, 190), (x + 5, 190)])
		e.box(x - 3, 86, x + 12, 92)
		e.box(x - 2, 190, x + 11, 196)
	e.box(104, 78, 166, 86)
	e.hatch([(104, 82), (166, 82), (166, 86), (104, 86)], 1.8, 0)
	beam = [(30, 58), (60, 49), (134, 42), (206, 49), (232, 58), (206, 67), (134, 75), (60, 67)]
	e.shape(beam, 1.1)
	e.line([(38, 58), (226, 58)], 0.6)
	e.hatch([(60, 60), (134, 60), (206, 60), (206, 66), (134, 73), (60, 66)])
	for x in range(56, 218, 18):
		e.line([(x, 50 + abs(x - 134) * 0.07), (x, 67 - abs(x - 134) * 0.07)], 0.6)
	e.circle(134, 58, 5.5, 0.9, 128)
	e.circle(134, 58, 2, 0.7, 80)
	e.shape([(34, 60), (39, 60), (49, 154), (42, 154)], 0.8)
	e.line([(wx, wy), (46, 154)], 2)
	e.circle(46, 154, 3, 0.8, 128)
	e.line([(220, 60), (220, 112)], 1.4)
	e.line([(200, 62), (200, 88), (220, 88)], 0.8)
	e.box(198, 118, 242, 190)
	e.hatch([(224, 118), (242, 118), (242, 190), (224, 190)], 2.2)
	e.hatch([(232, 118), (242, 118), (242, 190), (232, 190)], 2.2, -1.0)
	for (y0, y1) in ((112, 118), (150, 154), (190, 196)):
		e.box(194, y0, 246, y1)
	for x in range(199, 244, 8):
		e.circle(x, 115, 0.9, 0.6)
	e.line([(180, 196), (180, 118)], 0.9)
	for side in (-1, 1):
		e.line([(180, 120), (180 + side * 11, 136), (180, 148)], 0.7)
		e.circle(180 + side * 11, 136, 3.4, 0.7, 92)
	e.box(0, 196, 256, 202, 0.9)
	for row in range(3):
		y = 202 + row * 13
		e.line([(0, y + 13), (256, y + 13)], 0.8)
		for x in range(-16 + 16 * (row % 2), 256, 32):
			e.line([(x, y), (x, y + 13)], 0.7)
			e.hatch([(x + 24, y), (x + 32, y), (x + 32, y + 13), (x + 24, y + 13)], 2.6)
	return tint(add(e.finished(), noise(rng, 16, 14), noise(rng, 1, 7)), color)


def engraved_locomotive(rng, color):
	# <!-- custom: An early railway engine of Stephenson's kind: lagged boiler, tall chimney, slanted cylinder and tender. (Claude code Opus 5.5) -->
	e = Engraving()
	e.box(0, 196, 256, 200, 0.9)
	for x in range(4, 256, 16):
		e.box(x, 201, x + 9, 206, 0.6)
		e.hatch([(x, 201), (x + 9, 201), (x + 9, 206), (x, 206)], 2)
	e.box(54, 112, 138, 146, 1)
	for y in range(117, 146, 5):
		e.line([(54, y), (138, y)], 0.45)
	e.hatch([(54, 132), (138, 132), (138, 146), (54, 146)], 2.2)
	for x in (72, 96, 120):
		e.box(x, 112, x + 2.5, 146, 0.6)
	e.box(42, 108, 54, 150, 1)
	e.hatch([(42, 108), (54, 108), (54, 150), (42, 150)], 2)
	e.shape([(43, 108), (45, 52), (53, 52), (54, 108)], 1)
	e.hatch([(49, 52), (53, 52), (54, 108), (49, 108)], 2)
	e.shape([(41, 52), (38, 45), (60, 45), (57, 52)], 0.9)
	e.shape([(98, 112), (100, 100), (112, 100), (114, 112)], 0.8)
	e.circle(106, 98, 4, 0.7, 128)
	e.box(138, 102, 164, 160, 1)
	e.hatch([(152, 102), (164, 102), (164, 160), (152, 160)], 2.2)
	for (x, y) in ((142, 106), (160, 106), (142, 156), (160, 156)):
		e.circle(x, y, 1, 0.6)
	e.shape([(124, 128), (146, 116), (149, 122), (127, 134)], 0.9)
	e.box(40, 150, 168, 156, 0.9)
	e.box(178, 128, 238, 160, 1)
	e.hatch([(178, 146), (238, 146), (238, 160), (178, 160)], 2.2)
	e.shape([(180, 128), (186, 119), (200, 115), (214, 118), (228, 116), (236, 128)], 0.8, 104)
	e.line([(164, 154), (178, 154)], 1.4)
	for (x, radius, spokes) in ((72, 25, 12), (142, 17, 10), (194, 15, 10), (224, 15, 10)):
		y = 196 - radius
		e.circle(x, y, radius, 1.2, 128)
		e.circle(x, y, radius - 2.8, 0.6)
		for spoke in range(spokes):
			a = 2 * math.pi * spoke / spokes
			e.line([(x + math.cos(a) * 3, y + math.sin(a) * 3), (x + math.cos(a) * (radius - 3), y + math.sin(a) * (radius - 3))], 0.8)
		e.circle(x, y, 3, 0.8, 92)
	e.line([(126, 131), (80, 164)], 1.3)
	for puff in range(7):
		(x, y, radius) = (54 + puff * 24, 38 - puff * 2.4, 7 + puff * 1.4)
		for (dx, dy, part) in ((-5, 2, 0.8), (4, -3, 1.0), (9, 4, 0.7)):
			e.draw.arc(e.scaled([(x + dx - radius * part, y + dy - radius * part), (x + dx + radius * part, y + dy + radius * part)]), 170, 350, fill=70, width=4)
	return tint(add(e.finished(), noise(rng, 16, 14), noise(rng, 1, 7)), color)


def vase_ships(rng, color):
	# <!-- custom: Warships as Greek potters painted them, dark silhouettes with scratched lines between bands of meander and waves: the first trireme's flat relief looked drawn on a computer (the user, 2026-12-03). (Claude code Opus 5.5) -->
	k = 4
	sheet = Image.new("L", (SIZE * k, SIZE * k), 128)
	draw = ImageDraw.Draw(sheet)
	(ink, scratch) = (74, 124)
	for (ox, oy) in ((-SIZE, 0), (0, 0), (SIZE, 0)):
		def at(points, ox=ox):
			return [((x + ox) * k, y * k) for (x, y) in points]
		def line(points, fill, width, ox=ox):
			draw.line([((x + ox) * k, y * k) for (x, y) in points], fill=fill, width=int(width * k), joint="curve")
		for (x, y) in ((20, 12), (84, 140)):
			hull = [(0, 70), (14, 67), (19, 56), (24, 56), (27, 65), (60, 69), (104, 67), (124, 58), (134, 42), (136, 26), (128, 18), (133, 14), (142, 24), (144, 42), (138, 60), (124, 74), (98, 81), (36, 81), (16, 77)]
			draw.polygon(at([(x + px, y + py) for (px, py) in hull]), fill=ink)
			line([(x + 30, y + 71), (x + 112, y + 72)], scratch, 0.7)
			line([(x + 24, y + 76), (x + 112, y + 77)], scratch, 0.7)
			draw.ellipse(at([(x + 17, y + 68), (x + 24, y + 73)]), fill=scratch)
			draw.ellipse(at([(x + 19.4, y + 69.4), (x + 21.8, y + 71.8)]), fill=ink)
			line([(x + 74, y + 2), (x + 74, y + 68)], ink, 2)
			sail = [(x + 36, y + 10), (x + 112, y + 10), (x + 114, y + 26), (x + 106, y + 42), (x + 74, y + 46), (x + 42, y + 42), (x + 34, y + 26)]
			draw.polygon(at(sail), fill=ink)
			for px in (50, 62, 74, 86, 98):
				line([(x + px, y + 12), (x + px + (px - 74) * 0.12, y + 28), (x + px, y + 43)], scratch, 0.6)
			line([(x + 36, y + 26), (x + 112, y + 26)], scratch, 0.6)
			for (px, py) in ((34, 56), (116, 54)):
				line([(x + 74, y + 4), (x + px, y + py)], ink, 0.7)
			for px in range(34, 112, 7):
				draw.ellipse(at([(x + px - 2, y + 58), (x + px + 2, y + 62)]), fill=ink)
				line([(x + px, y + 62), (x + px, y + 69)], ink, 2.4)
				line([(x + px, y + 74), (x + px - 8, y + 94)], ink, 1.1)
			line([(x + 122, y + 66), (x + 134, y + 92)], ink, 1.8)
			for px in range(0, 256, 16):
				draw.arc(at([(px, y + 92), (px + 16, y + 104)]), 180, 350, fill=ink, width=int(1.4 * k))
		for y in (2, 130):
			for x in range(0, 256, 16):
				line([(x, y + 8), (x, y), (x + 12, y), (x + 12, y + 6), (x + 5, y + 6), (x + 5, y + 3.4)], ink, 1.3)
				line([(x, y + 8), (x + 16, y + 8)], ink, 1.3)
	return tint(add(sheet.resize((SIZE, SIZE), Image.LANCZOS), noise(rng, 16, 14), noise(rng, 2, 8), noise(rng, 0, 4)), color)


def town_wall(rng, color, mortar_shade=138, sizes=(44, 21), hues=0.05):
	# <!-- custom: A town's wall as photographed, with blocks of every size, pale mortar, small stones filling the gaps, pitted faces and a tint per stone.
	# After the photographs the user picked, one of them Wikipedia's "City wall close", as the first stone wall, and the tries before this one, looked too geometric (2026-12-03). (Claude code Opus 5.5) -->
	stones = []
	centres = []
	(wide, tall) = sizes
	# <!-- custom: Packed as a mason works: the large stones first, each tilted a little, then smaller and smaller ones into the gaps left; rows, whatever their unevenness, kept looking geometric (the user, 2026-12-03). (Claude code Opus 5.5) -->
	for scale in (1.0, 0.8, 0.62, 0.48, 0.36, 0.26, 0.19):
		for attempt in range(int(900 / scale ** 0.7)):
			half = scale * rng.uniform(0.8, 1.2)
			stretch = rng.uniform(0.72, 1.45)
			(cx, cy, rx, ry) = (rng.uniform(0, SIZE), rng.uniform(0, SIZE), wide * half * stretch, tall * half / stretch ** 0.5)
			for (ox, oy, sx, sy, _) in centres:
				dx = abs((cx - ox + SIZE * 1.5) % SIZE - SIZE / 2) / (rx + sx)
				dy = abs((cy - oy + SIZE * 1.5) % SIZE - SIZE / 2) / (ry + sy)
				if dx < 1 and dy < 1 and dx ** 4 + dy ** 4 < 0.9:
					break
			else:
				centres.append((cx, cy, rx, ry, rng.uniform(-0.16, 0.16)))
				stones.append((rng.uniform(0.76, 1.22), rng.uniform(-hues, hues)))
	nearest = [[9.0e9] * SIZE for _ in range(SIZE)]
	ids_rows = [[0] * SIZE for _ in range(SIZE)]
	for (stone, (cx, cy, rx, ry, tilt)) in enumerate(centres):
		(c, s) = (math.cos(tilt), math.sin(tilt))
		reach = int(max(rx, ry) + 24)
		for py in range(int(cy) - reach, int(cy) + reach + 1):
			(row, owners) = (nearest[py % SIZE], ids_rows[py % SIZE])
			for px in range(int(cx) - reach, int(cx) + reach + 1):
				(dx, dy) = (px - cx, py - cy)
				(u, v) = ((dx * c + dy * s) / rx, (dy * c - dx * s) / ry)
				# <!-- custom: A distance between a circle's and a square's, so stones are blocks with round corners. (Claude code Opus 5.5) -->
				distance = (math.sqrt(math.sqrt(u ** 4 + v ** 4)) - 1) * min(rx, ry)
				if distance < row[px % SIZE]:
					row[px % SIZE] = distance
					owners[px % SIZE] = stone
	bends = [noise(rng, radius, 127).load() for radius in (18, 18, 5, 5, 1.6, 1.6)]
	joints = Image.new("L", (SIZE, SIZE), 0)
	shade = Image.new("L", (SIZE, SIZE))
	warmth = Image.new("L", (SIZE, SIZE))
	(joint_pixels, shade_pixels, warmth_pixels) = (joints.load(), shade.load(), warmth.load())
	owner = []
	for y in range(SIZE):
		owner.append([ids_rows[int(y + (bends[1][x, y] - 128) / 16.0 + (bends[3][x, y] - 128) / 26.0 + (bends[5][x, y] - 128) / 60.0) % SIZE][int(x + (bends[0][x, y] - 128) / 16.0 + (bends[2][x, y] - 128) / 22.0 + (bends[4][x, y] - 128) / 60.0) % SIZE] for x in range(SIZE)])
	for y in range(SIZE):
		for x in range(SIZE):
			stone = owner[y][x]
			if owner[y][(x + 1) % SIZE] != stone or owner[(y + 1) % SIZE][x] != stone:
				joint_pixels[x, y] = 255
			shade_pixels[x, y] = int(128 * stones[stone][0])
			warmth_pixels[x, y] = int(128 + 400 * stones[stone][1])
	# <!-- custom: The joints' edges wander finely as well as widely, as lime mortar breaks off in grains. (Claude code Opus 5.5) -->
	(soft, cut) = (blurred(joints, 2.2), add(noise(rng, 6, 44), noise(rng, 1.3, 40)))
	mortar = blurred(ImageChops.subtract(soft, cut, 1, 128).point(lambda v: 255 if v > 24 else 0), 0.7)
	# <!-- custom: The stones stand out of the mortar, pitted and cracked: the light comes from above, so each has a dark line under it. (Claude code Opus 5.5) -->
	height = add(blurred(mortar, 1.5).point(lambda v: 176 - v * 3 // 5), noise(rng, 6, 40), noise(rng, 2.4, 52), noise(rng, 1, 40))
	light = ImageChops.subtract(ImageChops.offset(height, 0, -1), ImageChops.offset(height, 1, 1), 1, 128).point(lambda v: int(128 + (v - 128) * 0.85))
	stains = noise(rng, 40, 30)
	stone = add(blurred(shade, 0.8), light, stains, noise(rng, 12, 18), noise(rng, 0, 10))
	# <!-- custom: Old lime mortar, sandy, patchy and washed out of some joints, which leaves dark gaps: an even pale filling looked like modern cement (the user, 2026-12-03). (Claude code Opus 5.5) -->
	filled = add(Image.new("L", (SIZE, SIZE), mortar_shade), noise(rng, 0.8, 44), noise(rng, 3, 34), noise(rng, 10, 46), stains, light)
	washed = blurred(add(noise(rng, 7, 110), noise(rng, 1.5, 50)).point(lambda v: 255 if v > 138 else 0), 1)
	filled = Image.composite(add(Image.new("L", (SIZE, SIZE), 58), noise(rng, 1, 22)), filled, washed)
	(red, green, blue) = tint(stone, color).split()
	warmth = blurred(warmth, 1)
	red = ImageChops.multiply(red, warmth.point(lambda v: min(255, 235 + (v - 128) // 2)))
	blue = ImageChops.multiply(blue, warmth.point(lambda v: min(255, 235 - (v - 128) // 2)))
	green = green.point(lambda v: v * 235 // 255)
	plain_mortar = tint(filled, [(c + sum(color) / 3.0) / 2 for c in color])
	return Image.composite(plain_mortar, Image.merge("RGB", (red, green, blue)), mortar)


# <!-- custom: On a 256 px tile the same stones came back often enough to look like a pattern, and at the usual strength the faces lost their grain. (Claude code Opus 5.5) -->
town_wall.size = 512
town_wall.strength = 70


def sandstone_wall(rng, color):
	return town_wall(rng, color, 88, (46, 30))


def small_stone_wall(rng, color):
	return town_wall(rng, color, 96, (24, 13), 0.06)


def keep_wall(rng, color):
	return town_wall(rng, color, 92, (31, 18), 0.04)


def castle_wall(rng, color):
	# <!-- custom: Cool grey blocks with dark joints, as Empire Earth's medieval castles, whose art the user likes (2026-12-03); drawn anew. (Claude code Opus 5.5) -->
	return town_wall(rng, color, 74, (36, 17), 0.025)


for wall in (sandstone_wall, small_stone_wall, keep_wall, castle_wall):
	(wall.size, wall.strength) = (town_wall.size, town_wall.strength)


def plain(rng, color):
	# <!-- custom: The color alone with a faint grain, for a player who wants a color without a picture, as the first drafts were (the user, 2026-12-03). (Claude code Opus 5.5) -->
	return tint(add(noise(rng, 20, 8), noise(rng, 0, 3)), color)


# <!-- custom: 32 in all, a multiple of 8, with more earthy ones to try for Ancient: sand, umber, terracotta, clay, amber and gold (the user, 2026-12-03).
# Steel and stone are light, like a sword's iron or white stone, as the user found the slate too dark, like cinders, for Medieval (2026-12-03); as for the light stone picture, they allow less contrast for the red text.
# The plain colors for SAS_EXE_P_DYNAM_DIPLO_BG 1, shared by all eras, each an era's SAS_EXE_P_DYNAM_DIPLO_COLOR_* default or a distinct hue beside them (the user asked for distinct colors, 2026-12-03); 1 is the blue of the other panels.
# New ones go at the end. (Claude code Opus 5.5) -->
COLORS = (("blue", (36, 50, 84)), ("slate", (54, 56, 62)), ("green", (32, 70, 44)), ("red", (96, 34, 30)), ("purple", (64, 38, 86)), ("teal", (22, 70, 74)), ("ochre", (92, 68, 28)), ("navy", (18, 26, 66)), ("olive", (66, 70, 26)), ("charcoal", (30, 30, 32)), ("brown", (72, 44, 28)), ("wine", (82, 28, 58)), ("steel", (92, 97, 104), 1.5), ("stone", (100, 98, 93), 1.5), ("sand", (100, 84, 54), 1.55), ("umber", (78, 54, 30)), ("terracotta", (104, 50, 30)), ("clay", (88, 60, 42)), ("amber", (100, 70, 18)), ("gold", (96, 82, 28)), ("forest", (22, 50, 28)), ("sea", (16, 56, 88)), ("indigo", (40, 28, 92)), ("rose", (96, 42, 62)), ("jade", (34, 82, 62)), ("aqua", (22, 80, 92)), ("plum", (58, 28, 68)), ("crimson", (112, 24, 34)), ("rust", (100, 44, 20)), ("moss", (54, 64, 28)), ("dusk", (52, 50, 84)), ("ivory", (104, 102, 96), 1.45))

# <!-- custom: The numbers settings choose are the places in these lists, so new variants go at the end of their era, leaving the others' numbers as they were. (Claude code Opus 5.5) -->
ERAS = (
	("ancient", (("cave_paintings", cave_paintings, (84, 62, 36)), ("forest", forest, (34, 54, 36)), ("sand_carvings", carvings, (84, 64, 30)), ("sand_dunes", dunes, (86, 68, 34)), ("clay", clay, (63, 41, 28)), ("clay_carvings", carvings, (72, 46, 30)), ("clay_tablet", cuneiform, (74, 54, 38)), ("reeds", reeds, (60, 52, 28)), ("cave_handprints", handprints, (84, 58, 40)), ("pyramids", pyramids, (84, 66, 36)), ("sand_tablet", cuneiform, (84, 66, 34)), ("jade_carvings", carvings, (30, 58, 42)), ("cracked_earth", stained_glass, (68, 46, 28)))),
	("classical", (("temples", temples, (30, 58, 54)), ("silk_road", caravan, (80, 60, 30)), ("great_wall", great_wall, (44, 56, 50)), ("terracotta_army", warriors, (70, 46, 34)), ("trireme", trireme, (22, 44, 66)), ("coins", coins, (68, 54, 26)), ("lotus", lotus, (60, 32, 48)), ("scale_armour", scales, (58, 46, 30)), ("greek_key", greek_key, (52, 34, 58)), ("mosaic_floor", tesserae, (30, 48, 72)), ("constellations", constellations, (22, 34, 66)), ("temples_marble", temples, (56, 54, 50)), ("worn_temples", weathered(temples), (60, 56, 50)), ("worn_trireme", weathered(trireme), (24, 46, 66)), ("sea_chart", chart, (76, 62, 40)), ("fresco", fresco, (78, 60, 46)), ("papyrus", papyrus, (80, 68, 42)), ("worn_coins", weathered(coins), (68, 54, 26)), ("trireme_teal", trireme, (22, 70, 74)), ("vase_ships", vase_ships, (22, 70, 74)), ("vase_ships_terracotta", vase_ships, (104, 60, 34), 1.7))),
	("medieval", (("stone", stone, (51, 50, 48)), ("stained_glass", stained_glass, (38, 44, 72)), ("stone_mossy", stone, (40, 50, 34)), ("heraldry_blue", heraldry, (28, 40, 74)), ("heraldry_green", heraldry, (24, 54, 34)), ("chain_mail", mail, (50, 52, 56)), ("manuscript_vines", vines, (60, 44, 26)), ("rose_window", rose_window, (26, 40, 74)), ("stained_glass_amber", stained_glass, (74, 48, 22)), ("stained_glass_emerald", stained_glass, (22, 60, 42)), ("heraldry_purple", heraldry, (50, 28, 58)), ("stone_light", stone, (74, 73, 71), 1.65), ("stone_pale", stone, (86, 85, 82), 1.5), ("stone_warm_light", stone, (82, 76, 66), 1.55), ("town_wall", town_wall, (112, 109, 106), 1.45), ("town_wall_mauve", town_wall, (100, 90, 92), 1.45), ("sandstone_wall", sandstone_wall, (118, 102, 76), 1.42), ("small_stone_wall", small_stone_wall, (104, 108, 112), 1.45), ("keep_wall", keep_wall, (122, 111, 96), 1.42), ("castle_wall", castle_wall, (112, 116, 122), 1.36))),
	("renaissance", (("sea_chart_discovery", discovery, (18, 54, 56)), ("damask_teal", damask, (20, 56, 52)), ("damask_purple", damask, (52, 30, 56)), ("curtain", curtain, (50, 13, 17)), ("sea_chart", chart, (76, 62, 40)), ("wood", wood, (66, 40, 25)), ("parquet", parquet, (66, 46, 28)), ("geometry_sketch", geometry, (62, 46, 30)), ("painted_ceiling", painted_ceiling, (18, 32, 70)), ("curtain_blue", curtain, (22, 34, 70)), ("sea_chart_blue", chart, (30, 52, 70)), ("damask_gold", damask, (66, 52, 24)))),
	("industrial", (("steam_engine", steam_engine, (40, 41, 45)), ("steam_engine_copper", steam_engine, (74, 46, 30)), ("locomotive", locomotive, (58, 48, 40)), ("cogwheels", cogwheels, (70, 50, 30)), ("cogwheels_iron", cogwheels, (46, 48, 52)), ("bricks", bricks, (70, 44, 34)), ("bricks_sooty", bricks, (48, 46, 46)), ("iron_plates", iron, (47, 43, 40)), ("pipes", pipes, (60, 48, 36)), ("railway", railway, (52, 46, 42)), ("newspaper", newspaper, (56, 52, 44)), ("copper_plates", iron, (64, 40, 28)), ("pipes_copper", pipes, (72, 42, 28)), ("engraved_beam_engine", engraved_beam_engine, (58, 58, 60)), ("engraved_beam_engine_sepia", engraved_beam_engine, (74, 62, 44)), ("engraved_locomotive", engraved_locomotive, (58, 58, 60)))),
	("modern", (("city_lights", city_lights, (26, 30, 44)), ("blueprint", blueprint, (20, 42, 84)), ("brushed_steel", steel, (40, 48, 60)), ("camouflage_green", camouflage, (50, 56, 36)), ("camouflage_desert", camouflage, (72, 60, 42)), ("concrete", concrete, (52, 54, 56)), ("carbon_fibre", carbon, (36, 38, 44)), ("metro_map", metro_map, (22, 24, 30)), ("radar", radar, (16, 54, 32)), ("city_lights_violet", city_lights, (38, 24, 50)), ("camouflage_navy", camouflage, (34, 46, 64)))),
	("future", (("space", space, (26, 22, 56)), ("circuits_green", circuits, (14, 46, 30)), ("circuits_cyan", circuits, (14, 42, 54)), ("digits", digits, (12, 48, 24)), ("hexagons", hexagons, (16, 46, 62)), ("hexagons_violet", hexagons, (40, 30, 66)), ("orbits", orbits, (18, 30, 58)), ("aurora", aurora, (12, 16, 30)), ("dna", helix, (16, 44, 56)), ("digits_amber", digits, (54, 38, 14)), ("circuits_violet", circuits, (36, 24, 58)))),
)


def luminance(color):
	parts = [(c / 255.0 / 12.92 if c <= 10 else ((c / 255.0 + 0.055) / 1.055) ** 2.4) for c in color[:3]]
	return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def red_contrast(image):
	# <!-- custom: The WCAG contrast of the game's red text, the hardest to read, on the picture's brightest tenth: higher is easier to read, and 1 is invisible. (Claude code Opus 5.5) -->
	values = sorted(luminance(color) for color in image.resize((64, 64)).get_flattened_data())
	(red, back) = (luminance((200, 0, 0)), values[int(len(values) * 0.9)])
	return (max(red, back) + 0.05) / (min(red, back) + 0.05)


def draw_variant(variant):
	# <!-- custom: Darkened until the red text can be read on it; below 2.1 it faded into the background (2026-12-03). (Claude code Opus 5.5) -->
	(_, pattern, color) = variant[:3]
	# <!-- custom: A pattern can ask for a larger tile than the usual 256 px, as the castle walls do. (Claude code Opus 5.5) -->
	usual = SIZE
	globals()["SIZE"] = getattr(pattern, "size", usual)
	try:
		image = pattern(random.Random(1000), color)
	finally:
		globals()["SIZE"] = usual
	flat = Image.new("RGB", image.size, tuple(int(value) for value in ImageStat.Stat(image).mean[:3]))
	image = Image.blend(flat, image, max(STRENGTH_PCT, getattr(pattern, "strength", 0)) / 100.0)
	# <!-- custom: A variant can allow less, such as the lighter stone, asked for beside the dark Industrial one (the user, 2026-12-03). (Claude code Opus 5.5) -->
	while red_contrast(image) < (variant[3] if len(variant) > 3 else 2.1):
		image = image.point(lambda v: int(v * 0.96))
	return image


def write_palette():
	# <!-- custom: Each era's pictures in a row, your own included, under sample rows in the trade tables' colors, to judge both the look and the reading. (Claude code Opus 5.5) -->
	(width, height) = (270, 186)
	rows = [(era, era_backgrounds.pictures(era)) for era in era_backgrounds.ERA_NAMES] + [("color", era_backgrounds.colors())]
	sheet = Image.new("RGB", (width * max(len(files) for (_, files) in rows), height * len(rows)))
	font = ImageFont.truetype("georgia.ttf", 16)
	for (row, (era, files)) in enumerate(rows):
		for (column, (number, file)) in enumerate(files):
			image = Image.open(file).convert("RGB")
			cell = Image.new("RGB", (width - 6, height - 6))
			for x in range(0, width, image.width):
				for y in range(0, height, image.height):
					cell.paste(image, (x, y))
			draw = ImageDraw.Draw(cell)
			title = "%s %d: %s" % (era.capitalize(), number, file.stem[3:].replace("_", " "))
			for (line, (text, color)) in enumerate(((title, (255, 220, 120)), ("Copper (3)", (255, 255, 255)), ("Oil (1)", (200, 0, 0)), ("Representation", (255, 255, 255)), ("Gilgamesh", (200, 0, 0)))):
				draw.text((11, 9 + line * 30), text, font=font, fill=(0, 0, 0))
				draw.text((10, 8 + line * 30), text, font=font, fill=color)
			sheet.paste(cell, (column * width, row * height))
	# <!-- custom: The palette says which pictures it shows, so CI fails when they changed since (the user's question, 2026-12-03). (Claude code Opus 5.5) -->
	info = PngImagePlugin.PngInfo()
	info.add_text(era_backgrounds.PALETTE_KEY, era_backgrounds.fingerprint())
	sheet.save(era_backgrounds.PALETTE, pnginfo=info, optimize=True)


def main():
	names = era_backgrounds.ERA_NAMES
	parser = argparse.ArgumentParser(description="Draw the diplomacy screen's era backgrounds again, or add your own picture; the theme file and the sheet showing them all are always written again.")
	parser.add_argument("--add", nargs=2, metavar=("ERA", "PICTURE"), help="add your own .dds, .png, .jpg or .tga to an era, such as: --add modern my_picture.dds")
	parser.add_argument("--era", choices=names, help="draw only this era again")
	parser.add_argument("--refresh", action="store_true", help="only write the theme file and the palette again, after changing the pictures by hand")
	parser.add_argument("--strength", type=int, default=STRENGTH_PCT, help="how strongly the patterns show over their color, in percent (default %(default)s)")
	args = parser.parse_args()
	globals()["STRENGTH_PCT"] = args.strength
	if args.add:
		(era, source) = (args.add[0], Path(args.add[1]))
		if era not in names:
			parser.error("the eras are " + ", ".join(names))
		number = max([0] + [number for (number, _) in era_backgrounds.pictures(era)]) + 1
		# <!-- custom: Always written again with an alpha channel: the theme showed nothing for a 24-bit .tga, so the panels were see-through (the user noticed, 2026-12-03). (Claude code Opus 5.5) -->
		Image.open(source).convert("RGBA").save(era_backgrounds.folder(era) / ("%02d_%s.tga" % (number, source.stem)))
		print("added as number %d: restart Civ4 once, then set SAS_EXE_P_DYNAM_DIPLO_PIC_%s to %d" % (number, era.upper(), number))
	elif not args.refresh:
		for (era, variants) in ERAS:
			if args.era not in (None, era):
				continue
			(era_backgrounds.folder(era)).mkdir(parents=True, exist_ok=True)
			for (index, variant) in enumerate(variants):
				draw_variant(variant).convert("RGBA").save(era_backgrounds.folder(era) / ("%02d_%s.tga" % (index + 1, variant[0])))
		if args.era is None:
			era_backgrounds.COLORS.mkdir(parents=True, exist_ok=True)
			for (index, color) in enumerate(COLORS):
				draw_variant((color[0], plain) + color[1:]).convert("RGBA").save(era_backgrounds.COLORS / ("%02d_%s.tga" % (index + 1, color[0])))
	era_backgrounds.THEME.write_bytes(era_backgrounds.theme_text())
	write_palette()
	print("%d backgrounds, listed in %s and shown in %s" % (sum(len(era_backgrounds.pictures(era)) for era in names), era_backgrounds.THEME.name, era_backgrounds.PALETTE.name))


if __name__ == "__main__":
	main()
