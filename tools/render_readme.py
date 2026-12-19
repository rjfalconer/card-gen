"""Render the README examples with the bundled styles, excluding special cards."""

import argparse
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont

from card_gen import CardGenerator, Config
from card_gen.card_generator import fit, load_art

WIDTH = 1440
# Keep the same suits for the lettered and illustrated courts.
COURTS = [(3, "J"), (1, "Q"), (2, "K")]
SAMPLES = [(2, "7"), (0, "10"), *COURTS, (0, "A")]


def canvas(height):
    return Image.new("RGB", (WIDTH, height), "#e9eef2")


def label(sheet, x, y, text, anchor="lm"):
    ImageDraw.Draw(sheet).text(
        (x, y), text, font=ImageFont.load_default(size=28), fill="#213b47", anchor=anchor
    )


def place(sheet, card, centre_x, top, width):
    height = round(card.height * width / card.width)
    thumb = card.resize((width, height), Image.Resampling.LANCZOS)
    sheet.paste(thumb, (centre_x - width // 2, top), thumb)


def read_card(folder, suit, rank):
    return load_art(folder / f"suit_{suit}_card_{rank}.png")


# Each group highlights one part of a real card. Positions are fractions
# of the space a fitted pip can travel, measured from the top left.
CENTRE = (0.5,)
SIDES = (0, 1)
GROUPS = [
    ("A", "Centre letter", "Ace", (), (), "Centre the letter in\nthe printable area."),
    ("2", "End singles", "2 and 3", CENTRE, (0, 1), "One pip at each end\nof the centre column."),
    ("4", "End pairs", "4 to 10", SIDES, (0, 1), "Use both side columns\nat the top and bottom."),
    ("3", "Centre single", "3, 5 and 9", CENTRE, (0.5,), "One upright pip halfway\nacross and down."),
    ("6", "Middle pair", "6, 7 and 8", SIDES, (0.5,), "Both side pips stay\nupright at halfway."),
    ("7", "Upper single", "7 only", CENTRE, (0.25,), "Halfway to the middle.\nNo lower partner."),
    ("8", "Inner pair", "8 and 10", CENTRE, (0.25, 0.75), "Turn the upper pip 180°\nabout the card centre."),
    ("10", "Inner side rows", "9 and 10", SIDES, (1 / 3, 2 / 3), "Divide each side into\nthree equal intervals."),
]

INK = "#153044"
BLUE = "#195f99"
OUTLINE = "#399384"
GUIDE = "#839cad"
FRACTIONS = {0: "0", 0.25: "1/4", 1 / 3: "1/3", 0.5: "1/2", 2 / 3: "2/3", 0.75: "3/4", 1: "1"}


def text(draw, x, y, value, size=34, colour=INK, anchor="mm"):
    font = ImageFont.load_default(size=size)
    draw.multiline_text((x, y), value, fill=colour, font=font, anchor=anchor, align="center", spacing=9)


def dashed(draw, a, b, colour=GUIDE):
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    count = max(1, max(abs(dx), abs(dy)) // 21)
    for n in range(count):
        start, end = n / count, (n + 0.55) / count
        draw.line((x + dx * start, y + dy * start, x + dx * end, y + dy * end), fill=colour, width=3)


def tint(pip, colour):
    mark = Image.new("RGBA", pip.size, colour)
    mark.putalpha(pip.getchannel("A"))
    return mark


def draw_diagrams(art_root, poker):
    config = Config()
    generator = CardGenerator(config, art_root)
    frame = load_art(art_root / "poker" / "frame.png")
    w, h = frame.size
    suit = load_art(art_root / "poker" / "suit-0" / "suit.png")
    pip = fit(suit, (config.suit_indicator_width, config.suit_indicator_height))
    left, top = config.frame_horizontal_margin, config.frame_vertical_margin
    area = (left, top, w - left, h - top)
    dx, dy = w - 2 * left - pip.width, h - 2 * top - pip.height
    lower = tint(pip, BLUE).transpose(Image.Transpose.ROTATE_180)
    other = tint(pip, "#b4c5d1")
    sheet = Image.new("RGB", (2240, 1860), "#f2f6f9")
    draw = ImageDraw.Draw(sheet)
    # The key uses the same fitted marks as the diagrams.
    draw.rectangle((70, 40, 124, 83), outline=OUTLINE, width=4)
    text(draw, 148, 60, "Printable area", 35, anchor="lm")
    dashed(draw, (490, 62), (600, 62))
    text(draw, 620, 60, "Halfway", 35, anchor="lm")
    for x, mark, label in [(900, pip, "Upright"), (1250, lower, "Rotated 180°"), (1730, other, "Other pips")]:
        icon = mark.resize((55, 55), Image.Resampling.LANCZOS)
        sheet.paste(icon, (x, 34), icon)
        text(draw, x + 72, 60, label, 35, anchor="lm")
    draw.line((48, 120, 2192, 120), fill="#c6d4dc", width=2)

    width = 376
    scale = width / w
    for index, (rank, heading, ranks, columns, rows, explanation) in enumerate(GROUPS):
        col, row = index % 4, index // 4
        cx = 290 + col * 552
        y = 258 + row * 802
        text(draw, cx, y - 87, heading, 44)
        text(draw, cx, y - 37, ranks, 35, BLUE)
        text(draw, cx, y + 605, explanation, 34)
        x = cx - 32
        card = read_card(poker, 0, rank)
        if rank != "A":
            # Keep the unselected pips in view so each group has context.
            card.paste(frame.crop(area), area)
            generator._draw_pips(card, other, rank)
        place(sheet, card, x, y, width)
        card_left = x - width // 2
        x0, y0 = card_left + round(left * scale), y + round(top * scale)
        x1, y1 = card_left + round((w - left) * scale), y + round((h - top) * scale)
        draw.rectangle((x0, y0, x1, y1), outline=OUTLINE, width=3)
        if rank == "A":
            continue

        ruler = x + width // 2 + 18
        mid = y + round(h * scale / 2)
        dashed(draw, (card_left, mid), (ruler, mid))
        first = y + round((top + pip.height / 2) * scale)
        last = y + round((top + dy + pip.height / 2) * scale)
        draw.line((ruler, first, ruler, last), fill=GUIDE, width=3)
        for fraction in sorted({0, 0.5, 1, *rows}):
            line = y + round((top + round(fraction * dy) + pip.height / 2) * scale)
            active = fraction in rows
            colour = INK if active else "#597488"
            if active and fraction != 0.5:
                draw.line((x0, line, x1, line), fill="#a5bcca", width=2)
            draw.line((ruler - 9, line, ruler + 9, line), fill=colour, width=4)
            text(draw, ruler + 20, line, FRACTIONS[fraction], 30, colour, "lm")
        for fraction in rows:
            mark = lower if fraction > 0.5 else pip
            for column in columns:
                px = card_left + round((left + round(column * dx) + pip.width / 2) * scale)
                py = y + round((top + round(fraction * dy)) * scale)
                place(sheet, mark, px, py, round(pip.width * scale))

    draw.rectangle((0, 1732, 2240, 1860), fill="#deebf1")
    dimensions = [
        f"Frame {w} x {h} px",
        f"Printable area {w - 2 * left} x {h - 2 * top} px",
        f"Pip {pip.width} x {pip.height} px",
        f"Travel {dx} x {dy} px",
    ]
    text(draw, 1120, 1770, "     |     ".join(dimensions), 35)
    text(draw, 1120, 1820, "Read each scale from the centre of the top pip to the centre of the bottom pip.", 34)
    return sheet, draw_geometry(frame, pip, lower, config)


def draw_geometry(frame, pip, lower, config):
    """Measure travel from pip centre to pip centre on the bundled frame."""
    w, h = frame.size
    mx, my = config.frame_horizontal_margin, config.frame_vertical_margin
    pw, ph = w - 2 * mx, h - 2 * my
    dx, dy = pw - pip.width, ph - pip.height
    gap = 140
    sheet = Image.new("RGB", (3 * (w + gap), h + 334), "#f2f6f9")
    draw = ImageDraw.Draw(sheet)
    top = 124
    y0 = top + my + pip.height // 2
    y1 = y0 + dy
    ym = y0 + round(dy / 2)
    for i, heading in enumerate(("The printable area", "Pip travel", "A half-turn")):
        left = gap // 2 + i * (w + gap)
        mid = left + w // 2
        text(draw, mid, 61, heading, 52)
        sheet.paste(frame, (left, top), frame)
        draw.rectangle((left + mx, top + my, left + mx + pw, top + my + ph), outline=OUTLINE, width=5)
        x0 = left + mx + pip.width // 2
        x1 = x0 + dx

        if i == 0:
            text(draw, mid, top + my // 2, f"{my} px", 36, BLUE)
            text(draw, left + mx // 2, ym, f"{mx}\npx", 36, BLUE)
            draw.rectangle((left + mx, top + my, left + mx + pip.width, top + my + pip.height),
                           fill="#fde6e6", outline="#ba3838", width=4)
            sheet.paste(pip, (left + mx, top + my), pip)
            text(draw, left + mx + pip.width + 24, y0, f"{pip.width} x {pip.height} px", 37, anchor="lm")
            text(draw, mid, ym, f"{pw} x {ph} px", 52, OUTLINE)
            text(draw, mid, y1 + pip.height // 2 + my // 2, f"{w} x {h} px frame", 36)
            caption = "Measure in from the frame.\nThe whole pip square must fit."
        elif i == 1:
            draw.rectangle((x0, y0, x1, y1), fill="#e7f0f6", outline=BLUE, width=4)
            dashed(draw, (x0, ym), (x1, ym))
            dashed(draw, (mid, y0), (mid, y1))
            text(draw, mid, y0 - 44, f"{dx} px", 40, BLUE)
            text(draw, x1 + pip.width // 4, ym, f"{dy}\npx", 35, BLUE)
            for x, label in zip((x0, mid, x1), ("0", "1/2", "1")):
                text(draw, x, y1 + 43, label, 39)
                for y in (y0, ym, y1):
                    draw.ellipse((x - 10, y - 10, x + 10, y + 10), fill=BLUE)
            for y, label in zip((y0, ym, y1), ("0", "1/2", "1")):
                text(draw, x0 - 42, y, label, 39)
            caption = (f"Across   {pw} - {pip.width} = {dx} px\n"
                       f"Down   {ph} - {pip.height} = {dy} px")
        else:
            a = y0 + round(dy / 3)
            b = y0 + round(2 * dy / 3)
            dashed(draw, (left + mx, ym), (left + mx + pw, ym))
            draw.line((x0, a, x1, b), fill=INK, width=5)
            draw.ellipse((mid - 12, ym - 12, mid + 12, ym + 12), fill=INK)
            text(draw, mid, ym - 64, "180°", 44)
            for x, y, mark in ((x0, a, pip), (x1, b, lower)):
                sheet.paste(mark, (x - pip.width // 2, y - pip.height // 2), mark)
            text(draw, x0, a - 136, "(0, 1/3)", 41)
            text(draw, x1, b + 136, "(1, 2/3)", 41, BLUE)
            caption = "Swap left and right, top and bottom.\nTurn the pip upside down."
        text(draw, mid, top + h + 97, caption, 41)
    return sheet


def render(art_root, output):
    decks = canvas(798)
    illustrated = canvas(398)
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as folder:
        scratch = Path(folder)
        empty = scratch / "empty"
        empty.mkdir()
        for index, style in enumerate(("poker", "tichu")):
            letters = scratch / style
            pictures = scratch / f"{style}-illustrated"
            generator = CardGenerator(Config(style=style), art_root)
            generator.generate_cards(letters, preview=style == "poker", specials_dir=empty)
            generator = CardGenerator(Config(style=style, card_values=list("JQK")), art_root)
            generator.generate_cards(pictures, preview=False, illustrated=True, specials_dir=empty)

            y = index * 386
            label(decks, 30, y + 38, style.title())
            for column, (suit, rank) in enumerate(SAMPLES):
                place(decks, read_card(letters, suit, rank), 140 + 232 * column, y + 68, 216)

            x = index * 708
            label(illustrated, x + 30, 38, style.title())
            for column, (suit, rank) in enumerate(COURTS):
                place(illustrated, read_card(pictures, suit, rank), x + 138 + 228 * column, 68, 212)

        poker = scratch / "poker"
        copyfile(poker / "preview.png", output / "sample-poker.png")
        reference, geometry = draw_diagrams(art_root, poker)
        reference.save(output / "construction-reference.png")
        geometry.save(output / "pip-construction.png")
    decks.save(output / "sample-decks.png")
    illustrated.save(output / "sample-illustrated-courts.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--art-root", type=Path, default=Path("art"))
    parser.add_argument("--output", type=Path, default=Path("doc"))
    args = parser.parse_args()
    render(args.art_root, args.output)
