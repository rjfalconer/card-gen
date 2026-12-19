from pathlib import Path

import pytest
from PIL import Image

from card_gen import CardGenerator, Config


@pytest.fixture
def art(tmp_path: Path) -> Path:
    root = tmp_path / "art"
    suit = root / "sample" / "suit-0"
    suit.mkdir(parents=True)
    Image.new("RGBA", (320, 480), "white").save(suit.parent / "frame.png")
    Image.new("RGBA", (45, 45), "blue").save(suit / "suit.png")
    for rank in ("2", "J", "Q", "K", "A"):
        Image.new("RGBA", (25, 40), "red").save(suit / f"{rank}.png")
    return root


def test_rendering_uses_rank_glyph_for_each_face_card(art: Path, tmp_path: Path) -> None:
    output = tmp_path / "deck"
    config = Config(
        style="sample", total_suits=1, card_values=["2", "J", "Q", "K", "A"],
        suit_indicator_width=80, suit_indicator_height=80,
    )
    CardGenerator(config, art).generate_cards(output)

    for rank in ("J", "Q", "K", "A"):
        with Image.open(output / f"suit_0_card_{rank}.png") as card:
            assert card.size == (320, 480)
            assert card.getpixel((160, 240)) == (255, 0, 0, 255)
    with Image.open(output / "suit_0_card_2.png") as card:
        assert card.getpixel((160, 125)) == (0, 0, 255, 255)
        assert card.getpixel((160, 240)) == (255, 255, 255, 255)
    with Image.open(output / "preview.png") as sheet:
        assert sheet.size == (1600, 480)


def test_custom_face_only_replaces_centre(art: Path, tmp_path: Path) -> None:
    faces = art / "sample" / "suit-0" / "faces"
    faces.mkdir()
    Image.new("RGBA", (70, 100), "green").save(faces / "K.png")
    output = tmp_path / "deck"
    config = Config(style="sample", total_suits=1, card_values=["K"], support_left_handed=False)
    CardGenerator(config, art).generate_cards(output, preview=False)

    with Image.open(output / "suit_0_card_K.png") as card:
        assert card.getpixel((160, 240)) == (0, 128, 0, 255)
        assert card.getpixel((45, 96)) == (255, 0, 0, 255)
        assert card.getpixel((275, 96)) == (255, 255, 255, 255)
    assert not (output / "preview.png").exists()


def test_illustrated_court_art_is_opt_in_and_custom_faces_take_precedence(art: Path, tmp_path: Path) -> None:
    style = art / "sample"
    shared = style / "illustrations"
    shared.mkdir()
    Image.new("RGBA", (70, 100), "green").save(shared / "J.png")
    Image.new("RGBA", (70, 100), "green").save(shared / "K.png")
    Image.new("RGBA", (70, 100), "green").save(shared / "A.png")
    per_suit = style / "suit-0" / "illustrations"
    per_suit.mkdir()
    Image.new("RGBA", (70, 100), "blue").save(per_suit / "K.png")
    custom = style / "suit-0" / "faces"
    custom.mkdir()
    Image.new("RGBA", (70, 100), "purple").save(custom / "Q.png")
    Image.new("RGBA", (70, 100), "green").save(per_suit / "Q.png")
    generator = CardGenerator(Config(style="sample", total_suits=1, card_values=list("JQKA")), art)
    generator.generate_cards(tmp_path / "letters", preview=False)
    generator.generate_cards(tmp_path / "illustrated", preview=False, illustrated=True)

    expected = {
        ("letters", "J"): (255, 0, 0, 255),
        ("illustrated", "J"): (0, 128, 0, 255),
        ("illustrated", "K"): (0, 0, 255, 255),
        ("illustrated", "Q"): (128, 0, 128, 255),
        ("illustrated", "A"): (255, 0, 0, 255),
    }
    for (deck, rank), centre in expected.items():
        with Image.open(tmp_path / deck / f"suit_0_card_{rank}.png") as card:
            assert card.getpixel((160, 240)) == centre
            assert card.getpixel((45, 96)) == (255, 0, 0, 255)


@pytest.mark.parametrize(
    ("size", "expected_extent"),
    [(None, (120, 240)), (60, (30, 60)), ((80, 100), (50, 100)), ((70, 170), (70, 140))],
)
def test_court_art_fits_the_centred_bounds(
    art: Path, tmp_path: Path, size: int | tuple[int, int] | None, expected_extent: tuple[int, int]
) -> None:
    suit = art / "sample" / "suit-0"
    faces = suit / "faces"
    faces.mkdir()
    Image.new("RGBA", (30, 60), "green").save(faces / "K.png")
    config = Config(style="sample", total_suits=1, card_values=["K"], royalty_size=size)
    output = tmp_path / "deck"
    CardGenerator(config, art).generate_cards(output, preview=False)

    with Image.open(output / "suit_0_card_K.png") as card:
        assert card.getpixel((45, 96)) == (255, 0, 0, 255)
        green_pixels = card.getchannel("R").point(lambda red: 255 if red == 0 else 0)
        green_pixels = green_pixels.crop((100, 100, 220, 380))
        width, height = expected_extent
        assert green_pixels.getbbox() == (
            (120 - width) // 2, (280 - height) // 2, (120 + width) // 2, (280 + height) // 2
        )


def test_optional_finished_cards_keep_their_bytes(art: Path, tmp_path: Path) -> None:
    specials = art / "sample" / "specials"
    specials.mkdir()
    dragon = specials / "dragon.png"
    Image.new("RGBA", (320, 480), "green").save(dragon)
    output = tmp_path / "deck"
    config = Config(style="sample", total_suits=1, card_values=["A"])
    CardGenerator(config, art).generate_cards(output)

    assert (output / "dragon.png").read_bytes() == dragon.read_bytes()
    assert not (output / "phoenix.png").exists()
    with Image.open(output / "preview.png") as sheet:
        assert sheet.size == (320, 960)


def test_missing_rank_art_reports_the_source_path(art: Path, tmp_path: Path) -> None:
    config = Config(style="sample", total_suits=1, card_values=["K"])
    (art / "sample" / "suit-0" / "K.png").unlink()

    with pytest.raises(FileNotFoundError, match=r"K\.png"):
        CardGenerator(config, art).generate_cards(tmp_path / "deck")
