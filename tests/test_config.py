import pytest

from card_gen import Config


def test_defaults_generate_a_full_poker_deck() -> None:
    config = Config()
    config.validate()

    assert config.card_values == ["A", *map(str, range(2, 11)), "J", "Q", "K"]
    assert config.total_suits == 4
    assert config.style == "poker"
    assert config.royalty_size is None
    assert config.support_left_handed


@pytest.mark.parametrize(
    ("options", "error"),
    [
        ({"card_values": []}, "card_values cannot be empty"),
        ({"card_values": ["J", "J"]}, "card_values cannot contain duplicates"),
        ({"card_values": ["X"]}, "standard playing-card ranks"),
        ({"total_suits": 0}, "total_suits must be at least 1"),
        ({"royalty_size": -10}, "royalty_size must be positive"),
        ({"royalty_size": (80, 0)}, "royalty_size must contain a positive width and height"),
        ({"royalty_size": (80,)}, "royalty_size must contain a positive width and height"),
        ({"style": ""}, "style must be a single directory name"),
        ({"style": "../poker"}, "style must be a single directory name"),
        ({"frame_horizontal_margin": -5}, "frame_horizontal_margin cannot be negative"),
        ({"mini_suit_width": 0}, "mini_suit_width must be positive"),
    ],
)
def test_invalid_configuration(options: dict, error: str) -> None:
    with pytest.raises(ValueError, match=error):
        Config(**options).validate()
