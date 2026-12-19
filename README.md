# card-gen

Generate playing cards from PNG artwork. The bundled Poker and Tichu styles each produce 52 cards and a preview sheet. By default, the jack, queen, king and ace use the same lettering in the centre as in the four corners.

![Poker and Tichu cards showing the seven, ten, jack, queen, king and ace across all four suits](doc/sample-decks.png)

## Generate a deck

Run these commands from the root of the checkout with Python 3.10 or later.

```sh
python -m pip install -e .
python -m card_gen --style poker --output bin/poker
python -m card_gen --style tichu --output bin/tichu
```

Open `preview.png` in either output directory to see the whole deck, as in this [Poker preview](doc/sample-poker.png). Individual cards have names such as `suit_0_card_10.png`. Use `--no-preview` to skip the sheet.

The `card-gen` command and `python generate.py` accept the same options. The default output directory is `bin`. Use separate directories to keep one deck from overwriting another.

## Illustrated courts

Pass `--illustrated` to replace the centre letters on J, Q and K with traditional Poker courts or Qing dynasty portraits. The corner indices and the ace stay the same. [Artwork credits](art/ARTWORK.md)

![The jack, queen and king with traditional Poker illustrations and Tichu portraits](doc/sample-illustrated-courts.png)

```sh
python -m card_gen --style poker --illustrated --output bin/poker-illustrated
python -m card_gen --style tichu --illustrated --output bin/tichu-illustrated
```

### Court size

The generator centres the artwork on J, Q, K and A and preserves its aspect ratio. By default it fits the printable area, which is 484 × 781 pixels on the bundled 684 × 981 frames. Use `--court-size WIDTH HEIGHT` to set a bounding box in pixels. This example leaves more space around the Poker illustrations.

```sh
python -m card_gen --style poker --illustrated --court-size 450 650 --output bin/poker-inset
```

In Python, use `Config(royalty_size=(450, 650))`. A single integer such as `Config(royalty_size=300)` sets a square bounding box.

## Pip layouts

The ace has a large centre letter. Cards 2 to 10 combine groups of suit marks called pips. The guide highlights one group at a time. Red pips are upright, blue pips are rotated 180° and grey pips belong to other groups on the same card.

![The ace and seven pip groups, with the ranks that use each group. Outlines mark the printable area and scales show positions from top to bottom.](doc/construction-reference.png)

The seven and eight share two end pairs and an upright middle pair. The seven adds one pip a quarter of the way down the centre column. The eight adds its rotated partner at three quarters. The ten keeps that inner pair and spaces four pips down each side at equal thirds.

### Measuring a position

The 684 × 981 pixel frame has 100 pixel margins on all sides. This leaves a 484 × 781 pixel printable area. Subtract the fitted heart's 170 × 170 pixel square to find how far the pip can travel, 314 pixels across and 611 pixels down.

![The printable area inside the frame, the range of pip centres and the half-turn taking the left pip at one third to the right pip at two thirds.](doc/pip-construction.png)

For a position `(x, y)`, the top-left corner of the heart's square lands at `(100 + round(x × 314), 100 + round(y × 611))`. The upper pip on the seven is at `(1/2, 1/4)`, so its square starts at pixel `(257, 253)`.

A half-turn takes `(x, y)` to `(1 − x, 1 − y)` and turns the pip upside down. Pips on the halfway line stay upright. The single upper pip on the seven has no lower partner.

## Custom artwork

Each style has a frame and a directory for each suit. The frame sets the size of the finished card. Suit marks and rank letters keep their aspect ratios when resized. Use `--art-root` to read the styles from another directory.

```text
art/
  poker/
    frame.png
    suit-0/
      suit.png
      2.png
      ...
      10.png
      J.png
      Q.png
      K.png
      A.png
      illustrations/    optional, for this suit
      faces/            optional, for this suit
    suit-1/
    suit-2/
    suit-3/
  tichu/
    frame.png
    suit-0/ … suit-3/
    illustrations/      shared across suits
    specials/           optional, ignored by Git
```

| Suit directory | Poker | Tichu |
| --- | --- | --- |
| `suit-0` | Hearts | Red |
| `suit-1` | Diamonds | Green |
| `suit-2` | Clubs | Blue |
| `suit-3` | Spades | Black |

To replace just the centre of the king of hearts, add `art/poker/suit-0/faces/K.png`. The generator chooses the first available centre image in this order.

1. The suit's `faces/` directory for J, Q, K and A in either mode.
2. With `--illustrated`, the suit's `illustrations/` directory, then the style's shared `illustrations/` directory for J, Q and K.
3. The rank letter used in the corners.

### Tichu specials and back

Supply any of `dog.png`, `dragon.png`, `mj.png`, `phoenix.png` and `back.png` as finished cards. Put them in `art/tichu/specials/` or pass a separate directory with `--specials`. The generator copies each file unchanged and includes it in the preview.

```sh
python -m card_gen --style tichu --specials path/to/specials --output bin/tichu-complete
```

## Development

```sh
python -m pip install -e ".[dev]"
python -m pytest
```

Run `python tools/render_court_glyphs.py` to regenerate the J, Q and K lettering using each suit's ace colours.

Run `python tools/render_readme.py` with Pillow 10.1 or later to rebuild the five README images in `doc/`. The script uses an empty specials directory so local special cards and backs stay out of the examples.

[MIT licence](LICENSE)
