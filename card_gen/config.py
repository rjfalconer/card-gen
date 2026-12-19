"""Card dimensions and input style."""

from dataclasses import dataclass, field

RANKS = ("A", *map(str, range(2, 11)), "J", "Q", "K")


@dataclass
class Config:
    card_values: list[str] = field(default_factory=lambda: list(RANKS))
    total_suits: int = 4
    style: str = "poker"
    royalty_size: int | tuple[int, int] | None = None
    frame_horizontal_margin: int = 100
    frame_vertical_margin: int = 100
    indicator_number_margin: int = 10
    mini_suit_width: int = 60
    mini_suit_height: int = 70
    number_width: int = 54
    number_height: int = 74
    suit_indicator_width: int = 170
    suit_indicator_height: int = 170
    horizontal_margin: int = 15
    vertical_margin: int = 60
    support_left_handed: bool = True

    def validate(self) -> None:
        if self.total_suits < 1:
            raise ValueError("total_suits must be at least 1")
        if not self.style or self.style in {".", ".."} or any(c in self.style for c in "/\\"):
            raise ValueError("style must be a single directory name")
        if not self.card_values:
            raise ValueError("card_values cannot be empty")
        if set(self.card_values) - set(RANKS):
            raise ValueError("card_values must contain standard playing-card ranks")
        if len(set(self.card_values)) != len(self.card_values):
            raise ValueError("card_values cannot contain duplicates")

        if isinstance(self.royalty_size, tuple):
            if len(self.royalty_size) != 2 or any(
                not isinstance(dimension, int) or dimension <= 0 for dimension in self.royalty_size
            ):
                raise ValueError("royalty_size must contain a positive width and height")
        elif self.royalty_size is not None and (not isinstance(self.royalty_size, int) or self.royalty_size <= 0):
            raise ValueError("royalty_size must be positive")

        for name, value in vars(self).items():
            if name.endswith("_margin") and value < 0:
                raise ValueError(f"{name} cannot be negative")
            if name.endswith(("_width", "_height")) and value <= 0:
                raise ValueError(f"{name} must be positive")
