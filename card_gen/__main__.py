"""Command-line entry point for card-gen."""

import argparse
from pathlib import Path

from .card_generator import CardGenerator
from .config import Config


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a deck from a style's PNG artwork.")
    parser.add_argument("--style", default="poker", help="style directory under the art root")
    parser.add_argument("--art-root", type=Path, default=Path("art"))
    parser.add_argument("--output", type=Path, default=Path("bin"))
    parser.add_argument("--specials", type=Path, help="directory of optional finished cards and back")
    parser.add_argument("--illustrated", action="store_true", help="use optional court illustrations")
    parser.add_argument(
        "--court-size", nargs=2, type=int, metavar=("WIDTH", "HEIGHT"),
        help="centre artwork bounds in pixels for J, Q, K and A (default: printable area)",
    )
    parser.add_argument("--no-preview", action="store_true")
    args = parser.parse_args()

    try:
        court_size = None
        if args.court_size is not None:
            width, height = args.court_size
            court_size = (width, height)
        generator = CardGenerator(Config(style=args.style, royalty_size=court_size), args.art_root)
        generator.generate_cards(
            args.output, specials_dir=args.specials, preview=not args.no_preview, illustrated=args.illustrated
        )
    except (OSError, ValueError) as error:
        parser.exit(1, f"card-gen: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
