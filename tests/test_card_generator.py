from pathlib import Path

import pytest
from PIL import Image

from card_gen import CardGenerator, Config


@pytest.fixture
def art(tmp_path: Path) -> tuple[Path, Path]:
    root = tmp_path / "art"
    ranks = tmp_path / "numbers"
    suit = ranks / "suit-0"
    root.mkdir()
    suit.mkdir(parents=True)
    Image.new("RGBA", (320, 480), "white").save(root / "frame.png")
    Image.new("RGBA", (45, 45), "blue").save(root / "suit-0.png")
    for rank in ("2", "K", "A"):
        Image.new("RGBA", (25, 40), "red").save(suit / f"{rank}.png")
    return root, ranks


def test_numeric_card_layout_and_preview(art: tuple[Path, Path], tmp_path: Path) -> None:
    output = tmp_path / "deck"
    config = Config(
        total_suits=1, card_values=["2", "A"],
        suit_indicator_width=80, suit_indicator_height=80,
    )
    CardGenerator(config, *art).generate_cards(output)

    with Image.open(output / "suit_0_card_A.png") as card:
        assert card.size == (320, 480)
        assert card.getpixel((160, 240)) == (0, 0, 255, 255)
    with Image.open(output / "suit_0_card_2.png") as card:
        assert card.getpixel((160, 125)) == (0, 0, 255, 255)
        assert card.getpixel((160, 240)) == (255, 255, 255, 255)
    with Image.open(output / "preview.png") as sheet:
        assert sheet.size == (640, 480)


def test_missing_rank_art_reports_the_source_path(art: tuple[Path, Path], tmp_path: Path) -> None:
    config = Config(total_suits=1, card_values=["K"])
    (art[1] / "suit-0" / "K.png").unlink()

    with pytest.raises(FileNotFoundError, match=r"K\.png"):
        CardGenerator(config, *art).generate_cards(tmp_path / "deck")
