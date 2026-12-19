"""Render the brush court letters using each suit's ace colours."""

from math import hypot, sin
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw

# Each cubic contains four (x, y, brush radius) control points.
GLYPHS = {
    "J": (
        (((76, 70, 12), (113, 82, 18), (185, 71, 12), (225, 56, 9)),),
        (
            ((184, 69, 17), (181, 135, 19), (169, 210, 24), (163, 255, 21)),
            ((163, 255, 21), (151, 327, 25), (101, 348, 20), (48, 307, 14)),
        ),
    ),
    "Q": (
        (
            ((187, 76, 12), (120, 25, 21), (61, 79, 25), (46, 166, 22)),
            ((46, 166, 22), (30, 247, 25), (62, 309, 21), (132, 302, 19)),
            ((132, 302, 19), (200, 295, 26), (235, 225, 23), (228, 151, 20)),
        ),
        (((228, 156, 20), (223, 107, 19), (203, 84, 16), (173, 64, 14)),),
        (((141, 251, 12), (158, 266, 15), (183, 326, 22), (245, 349, 11)),),
    ),
    "K": (
        (((77, 65, 16), (74, 124, 21), (66, 235, 25), (52, 340, 18)),),
        (((221, 61, 14), (183, 98, 22), (140, 161, 19), (72, 212, 13)),),
        (((94, 199, 15), (146, 205, 12), (172, 306, 26), (236, 332, 12)),),
    ),
}


def bezier_points(controls):
    for index in range(25):
        t = index / 24
        weights = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t ** 2 * (1 - t), t ** 3)
        yield tuple(sum(value * weight for value, weight in zip(axis, weights)) for axis in zip(*controls))


def stroke(draw, segments, scale):
    points = []
    for segment in segments:
        if points:
            points.pop()
        points.extend(bezier_points(segment))

    left, right = [], []
    for index, (x, y, radius) in enumerate(points):
        before = points[max(0, index - 1)]
        after = points[min(len(points) - 1, index + 1)]
        dx, dy = after[0] - before[0], after[1] - before[1]
        distance = hypot(dx, dy)
        nx, ny = -dy / distance, dx / distance
        # Vary the two edges independently to give the stroke bristle marks.
        left_radius = radius + 1.2 * sin(index * 2.17) + 1.5 * sin(index * 0.66)
        right_radius = radius + 1.4 * sin(index * 1.72 + 0.4) - 1.2 * sin(index * 0.85)
        left.append(((x + left_radius * nx) * scale, (y + left_radius * ny) * scale))
        right.append(((x - right_radius * nx) * scale, (y - right_radius * ny) * scale))

    draw.polygon(left + right[::-1], fill=255)


def colour_rows(ace):
    cropped = ace.crop(ace.getchannel("A").getbbox())
    rows = []
    pixels = cropped.load()
    for y in range(cropped.height):
        visible = [pixels[x, y][:3] for x in range(cropped.width) if pixels[x, y][3] >= 192]
        if visible:
            rows.append(tuple(int(median(channel)) for channel in zip(*visible)))
    return rows


def render_glyph(rank, ace, colours):
    scale = 3
    coverage = Image.new("L", (270 * scale, 370 * scale))
    draw = ImageDraw.Draw(coverage)
    for segments in GLYPHS[rank]:
        stroke(draw, segments, scale)
    coverage = coverage.resize(ace.size, Image.Resampling.LANCZOS)
    _, top, _, bottom = coverage.getbbox()
    result = Image.new("RGBA", ace.size)
    ink = ImageDraw.Draw(result)
    for y in range(top, bottom):
        colour_index = (y - top) * (len(colours) - 1) // max(1, bottom - top - 1)
        ink.line((0, y, ace.width, y), fill=colours[colour_index])
    result.putalpha(coverage)
    return result


def main():
    root = Path(__file__).resolve().parents[1]
    for suit in sorted((root / "art").glob("*/suit-*")):
        with Image.open(suit / "A.png") as artwork:
            ace = artwork.convert("RGBA")
        colours = colour_rows(ace)
        for rank in GLYPHS:
            render_glyph(rank, ace, colours).save(suit / f"{rank}.png")


if __name__ == "__main__":
    main()
