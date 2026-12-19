"""Compose a deck from the artwork belonging to one style."""

from pathlib import Path
from shutil import copyfile

from PIL import Image

from .config import Config

SPECIAL_FILES = ("dog.png", "dragon.png", "mj.png", "phoenix.png", "back.png")
FACE_RANKS = frozenset("JQKA")

# Coordinates within the printable area, expressed as fractions of the
# distance the top-left corner of a pip can move. Bottom pips rotate 180°.
PIP_TOP = {
    "2": ((0.5, 0),),
    "3": ((0.5, 0),),
    "4": ((0, 0), (1, 0)),
    "5": ((0, 0), (1, 0)),
    "6": ((0, 0), (1, 0)),
    "7": ((0, 0), (1, 0)),
    "8": ((0, 0), (1, 0)),
    "9": ((0, 0), (1, 0), (0, 1 / 3), (1, 1 / 3)),
    "10": ((0, 0), (1, 0), (0, 1 / 3), (1, 1 / 3)),
}
PIP_MIDDLE = {
    "3": ((0.5, 0.5),),
    "5": ((0.5, 0.5),),
    "6": ((0, 0.5), (1, 0.5)),
    "7": ((0, 0.5), (1, 0.5), (0.5, 0.25)),
    "8": ((0, 0.5), (1, 0.5)),
    "9": ((0.5, 0.5),),
}


def load_art(path: Path) -> Image.Image:
    with Image.open(path) as art:
        return art.convert("RGBA")


def fit(art: Image.Image, size: tuple[int, int]) -> Image.Image:
    scale = min(size[0] / art.width, size[1] / art.height)
    dimensions = (max(1, round(art.width * scale)), max(1, round(art.height * scale)))
    return art.resize(dimensions, Image.Resampling.LANCZOS)


class CardGenerator:
    def __init__(self, config: Config | None = None, art_root: Path | str = "art") -> None:
        self.config = config if config is not None else Config()
        self.config.validate()
        self.art_root = Path(art_root)

    def generate_cards(
        self,
        output_dir: Path | str = "bin",
        *,
        specials_dir: Path | str | None = None,
        preview: bool = True,
        illustrated: bool = False,
    ) -> None:
        config = self.config
        config.validate()
        style = self.art_root / config.style
        frame = load_art(style / "frame.png")
        printable_width = frame.width - 2 * config.frame_horizontal_margin
        printable_height = frame.height - 2 * config.frame_vertical_margin
        if min(printable_width, printable_height) <= 0:
            raise ValueError("The frame must have space inside the printable margins")
        size = config.royalty_size
        court_size = (size, size) if isinstance(size, int) else size or (printable_width, printable_height)

        supplied = Path(specials_dir) if specials_dir is not None else style / "specials"
        if specials_dir is not None and not supplied.is_dir():
            raise FileNotFoundError(f"Special card directory does not exist: {supplied}")
        extras = [supplied / name for name in SPECIAL_FILES if (supplied / name).is_file()]

        output = Path(output_dir)
        output.mkdir(parents=True, exist_ok=True)
        sheet = None
        if preview:
            rows = config.total_suits + bool(extras)
            columns = max(len(config.card_values), len(extras))
            sheet = Image.new("RGBA", (columns * frame.width, rows * frame.height))

        for suit_index in range(config.total_suits):
            suit_dir = style / f"suit-{suit_index}"
            suit = load_art(suit_dir / "suit.png")
            for rank_index, rank in enumerate(config.card_values):
                card = self._build_card(frame, suit, suit_dir, rank, court_size, illustrated=illustrated)
                card.save(output / f"suit_{suit_index}_card_{rank}.png")
                if sheet is not None:
                    sheet.paste(card, (rank_index * frame.width, suit_index * frame.height))

        for index, artwork in enumerate(extras):
            destination = output / artwork.name
            if artwork.resolve() != destination.resolve():
                copyfile(artwork, destination)
            if sheet is not None:
                card = fit(load_art(artwork), frame.size)
                sheet.paste(card, (index * frame.width, config.total_suits * frame.height))

        if sheet is not None:
            sheet.save(output / "preview.png")

    def _build_card(
        self,
        frame: Image.Image,
        suit: Image.Image,
        suit_dir: Path,
        rank: str,
        court_size: tuple[int, int],
        *,
        illustrated: bool,
    ) -> Image.Image:
        card = frame.copy()
        glyph = load_art(suit_dir / f"{rank}.png")
        if rank in FACE_RANKS:
            portrait = suit_dir / "faces" / f"{rank}.png"
            if illustrated and rank != "A" and not portrait.is_file():
                portrait = suit_dir / "illustrations" / f"{rank}.png"
                if not portrait.is_file():
                    portrait = suit_dir.parent / "illustrations" / f"{rank}.png"
            artwork = load_art(portrait) if portrait.is_file() else glyph
            face = fit(artwork, court_size)
            card.alpha_composite(face, ((card.width - face.width) // 2, (card.height - face.height) // 2))
        else:
            self._draw_pips(card, suit, rank)

        self._draw_indices(card, glyph, suit)
        return card

    def _draw_pips(self, card: Image.Image, suit: Image.Image, rank: str) -> None:
        config = self.config
        pip = fit(suit, (config.suit_indicator_width, config.suit_indicator_height))
        upside_down = pip.transpose(Image.Transpose.ROTATE_180)
        left, top = config.frame_horizontal_margin, config.frame_vertical_margin
        width = card.width - 2 * left - pip.width
        height = card.height - 2 * top - pip.height
        positions = PIP_TOP[rank]
        if rank in {"8", "10"}:
            positions += ((0.5, 0.25),)

        for x, y in positions:
            card.alpha_composite(pip, (left + round(x * width), top + round(y * height)))
            card.alpha_composite(
                upside_down, (left + round((1 - x) * width), top + round((1 - y) * height))
            )
        for x, y in PIP_MIDDLE.get(rank, ()):
            card.alpha_composite(pip, (left + round(x * width), top + round(y * height)))

    def _draw_indices(self, card: Image.Image, glyph: Image.Image, suit: Image.Image) -> None:
        config = self.config
        number = fit(glyph, (config.number_width, config.number_height))
        marker = fit(suit, (config.mini_suit_width, config.mini_suit_height))
        width = max(config.number_width, config.mini_suit_width)
        height = config.number_height + config.indicator_number_margin + config.mini_suit_height
        index = Image.new("RGBA", (width, height))
        number_xy = ((width - number.width) // 2, (config.number_height - number.height) // 2)
        marker_y = config.number_height + config.indicator_number_margin
        index.alpha_composite(number, number_xy)
        index.alpha_composite(marker, ((width - marker.width) // 2, marker_y))

        left, top = config.horizontal_margin, config.vertical_margin
        right, bottom = card.width - left - width, card.height - top - height
        upside_down = index.transpose(Image.Transpose.ROTATE_180)
        card.alpha_composite(index, (left, top))
        card.alpha_composite(upside_down, (right, bottom))
        if config.support_left_handed:
            card.alpha_composite(index, (right, top))
            card.alpha_composite(upside_down, (left, bottom))
