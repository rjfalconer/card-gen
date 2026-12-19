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

Open `preview.png` in either output directory to see the whole deck. Individual cards have names such as `suit_0_card_10.png`. Use `--no-preview` to skip the sheet.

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

The ace has a large centre letter. On cards 2 to 10, the large suit marks are called pips. Those on the centre line stay upright and those below it rotate 180°.

![Hearts from ace to ten with the end pips, middle rows and inner pairs highlighted. The scales beside 7 to 10 show the spacing between pip centres.](doc/construction-reference.png)

Measure from the centre of the top row to the centre of the bottom row. On 7, 8 and 10, the upper centre pip sits a quarter of the way down. On 8 and 10 it has a rotated partner three quarters of the way down. On 9 and 10 the four pips in each side column divide the same distance into thirds.

<details>
<summary>How the ten of hearts is assembled</summary>

Rotating a copy of the five upper pips by 180° supplies the lower five. The generator adds the corner indices last.

![The ten of hearts built from a frame, five upper pips, five rotated pips and four corner indices, followed by the layouts for 2 to 10](doc/pip-construction.png)

</details>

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

Run `python tools/render_readme.py` with Pillow 10.1 or later to rebuild the four README images in `doc/`. The script uses an empty specials directory so local special cards and backs stay out of the examples.

[MIT licence](LICENSE)
