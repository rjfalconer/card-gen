# card-gen

Generate playing cards from PNG artwork. The included `poker` and `tichu` styles each contain a frame, suit marks and rank glyphs.

## Generate a deck

From the checkout, install the package into a Python 3.10+ environment and run it.

```sh
python -m pip install -e .
python -m card_gen --style poker --output bin/poker
python -m card_gen --style tichu --output bin/tichu
```

The `card-gen` command and `python generate.py` accept the same arguments. The default output directory is `bin`. Each style produces files named `suit_0_card_A.png` through `suit_3_card_K.png` and a `preview.png` contact sheet. Use `--no-preview` when you only need the individual assets.

## Art layout

```text
art/
  poker/
    frame.png
    suit-0/
      suit.png
      2.png
      ...
      J.png
      Q.png
      K.png
      A.png
      faces/        optional
        K.png
    suit-1/
    suit-2/
    suit-3/
  tichu/
    ...
```

The frame sets the size of the finished card. Suit marks and rank glyphs are sized to fit and keep their aspect ratios. The generator uses the glyphs in the corners and enlarges the J, Q, K and A glyphs in the centre. Place a PNG in a suit's `faces/` directory to replace the centre artwork for that rank while retaining its corner glyph. Tichu suit indices 0–3 correspond to red, green, blue and black. Use `--art-root` to read styles from another checkout or a private directory.

## Development

```sh
python -m pip install -e ".[dev]"
python -m pytest
```

The numeric layouts use mirrored arrangements of suit marks. [Layout reference](doc/construction-reference.png)

[MIT licence](LICENSE)
