"""Render the README examples with the bundled styles, excluding special cards."""

import argparse
from pathlib import Path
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


# The highlighted group on each card uses the same horizontal and vertical
# fractions as the renderer. A box can span several pips, e.g. a whole row.
REFERENCE = [
    ("A", "Centre letter", "Use a large copy of\nthe corner letter.", []),
    ("2", "End pips", "Centre one pip at the top\nand one at the bottom.", [(0.5, 0, 0.5, 0)]),
    ("3", "Centre pip", "Add an upright pip\nbetween the end pips.", [(0.5, 0.5, 0.5, 0.5)]),
    ("4", "End pairs", "Place two pips at the top\nand two at the bottom.", [(0, 0, 1, 0)]),
    ("5", "Pairs and centre", "Add an upright pip\nbetween the pairs.", [(0.5, 0.5, 0.5, 0.5)]),
    ("6", "Middle pair", "Both pips on the centre\nline stay upright.", [(0, 0.5, 1, 0.5)]),
    ("7", "Upper centre pip", "Add one pip a quarter\nof the way down.", [(0.5, 0.25, 0.5, 0.25)]),
    ("8", "Inner pair", "Place the two inner pips\nat 1/4 and 3/4.", [(0.5, 0.25, 0.5, 0.75)]),
    ("9", "Four per side", "Space each side in thirds.\nAdd one centre pip.", [(0, 0, 0, 1), (1, 0, 1, 1)]),
    ("10", "Thirds and quarters", "Space the sides in thirds.\nAdd inner pips at 1/4 and 3/4.", [(0.5, 0.25, 0.5, 0.75)]),
]


def draw_scale(draw, rank, x, first, span):
    divisions = 3 if rank == "9" else 4
    draw.line((x, first, x, first + span), fill="#7798ae", width=3)
    for tick in range(divisions + 1):
        y = round(first + span * tick / divisions)
        draw.line((x - 9, y, x + 9, y), fill="#7798ae", width=3)
        if tick == 1 or (rank != "7" and tick == divisions - 1):
            draw.ellipse((x - 8, y - 8, x + 8, y + 8), fill="#176093")


def draw_reference(art_root, poker):
    sheet = Image.new("RGB", (2200, 1500), "#f0f4f8")
    draw = ImageDraw.Draw(sheet, "RGBA")
    title = ImageFont.load_default(size=40)
    detail = ImageFont.load_default(size=31)
    config = Config()
    suit = load_art(art_root / "poker" / "suit-0" / "suit.png")
    pip = fit(suit, (config.suit_indicator_width, config.suit_indicator_height))
    # Use the visible heart bounds, excluding the transparent sides of its PNG.
    start_x, _, end_x, _ = pip.getbbox()
    left = config.frame_horizontal_margin
    top = config.frame_vertical_margin
    width = 356
    for index, (rank, heading, description, boxes) in enumerate(REFERENCE):
        x = 244 + index % 5 * 428
        y = 168 if index < 5 else 716
        caption = 46 if index < 5 else 1276
        draw.text((x, caption), heading, fill="#142f43", font=title, anchor="mm")
        draw.multiline_text(
            (x, caption + 65), description, fill="#344e61", font=detail, anchor="mm", align="center", spacing=8
        )
        card = read_card(poker, 0, rank)
        place(sheet, card, x, y, width)
        dx = card.width - 2 * left - pip.width
        dy = card.height - 2 * top - pip.height
        scale = width / card.width
        for x1, y1, x2, y2 in boxes:
            box = (
                x - width // 2 + round((left + x1 * dx + start_x) * scale) - 5,
                y + round((top + y1 * dy) * scale) - 6,
                x - width // 2 + round((left + x2 * dx + end_x) * scale) + 5,
                y + round((top + y2 * dy + pip.height) * scale) + 6,
            )
            draw.rounded_rectangle(box, radius=7, fill=(40, 125, 200, 24), outline="#176093", width=3)

        if rank in {"7", "8", "9", "10"}:
            first = y + (top + pip.height / 2) * scale
            draw_scale(draw, rank, x + width // 2 + 23, first, dy * scale)

        if index in (4, 9):
            centre = y + round(card.height * scale / 2)
            for start in range(28, sheet.width - 28, 24):
                draw.line((start, centre, start + 14, centre), fill=(25, 105, 155, 145), width=3)

    draw.rectangle((0, 1410, sheet.width, sheet.height), fill="#dae7f0")
    key = ("Measure between the centres of the top and bottom rows.  "
           "Pips on the dashed line stay upright.  Those below rotate 180°.")
    draw.text((1100, 1454), key, font=detail, fill="#163d5c", anchor="mm")
    return sheet


def draw_layouts(art_root, poker):
    sheet = canvas(760)
    generator = CardGenerator(Config(style="poker"), art_root)
    frame = load_art(art_root / "poker" / "frame.png")
    hearts = load_art(art_root / "poker" / "suit-0" / "suit.png")

    # Reveal the actual pip layer in two halves so the diagram tracks the renderer.
    pips = Image.new("RGBA", frame.size)
    generator._draw_pips(pips, hearts, "10")
    upper = frame.copy()
    upper.alpha_composite(pips.crop((0, 0, frame.width, frame.height // 2)))
    stages = [
        ("1. Frame", frame),
        ("2. Upper pips", upper),
        ("3. Rotate copies 180°", Image.alpha_composite(frame, pips)),
        ("4. Corner indices", read_card(poker, 0, "10")),
    ]
    for index, (title, card) in enumerate(stages):
        x = 180 + index * 360
        label(sheet, x, 40, title, "mm")
        place(sheet, card, x, 76, 282)

    for index, rank in enumerate(range(2, 11)):
        place(sheet, read_card(poker, 0, rank), 96 + index * 156, 530, 140)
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
            generator.generate_cards(letters, preview=False, specials_dir=empty)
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

        draw_reference(art_root, scratch / "poker").save(output / "construction-reference.png")
        draw_layouts(art_root, scratch / "poker").save(output / "pip-construction.png")
    decks.save(output / "sample-decks.png")
    illustrated.save(output / "sample-illustrated-courts.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--art-root", type=Path, default=Path("art"))
    parser.add_argument("--output", type=Path, default=Path("doc"))
    args = parser.parse_args()
    render(args.art_root, args.output)
