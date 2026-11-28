# card-gen

Generate playing cards from PNG artwork.

## Generate a deck

From the checkout, install the package into a Python 3.10+ environment and run it.

```sh
python -m pip install -e .
python -m card_gen --output bin/poker
```

The `card-gen` command and `python generate.py` accept the same arguments. The default output directory is `bin`. The generator produces files named `suit_0_card_A.png` through `suit_3_card_K.png` and a `preview.png` contact sheet. Use `--no-preview` to generate individual assets only.

Supply a frame at `art/frame.png`, one suit mark per suit at `art/suit-N.png`, and PNG rank glyphs under `numbers/suit-N/`.

## Development

```sh
python -m pip install -e ".[dev]"
python -m pytest
```

The numeric layouts use mirrored arrangements of suit marks. [Layout reference](doc/construction-reference.png)

[MIT licence](LICENSE)
