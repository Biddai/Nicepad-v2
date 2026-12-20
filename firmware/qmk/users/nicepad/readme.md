# Nicepad shared OLED code

The screens for every Nicepad (0.96" 128x64 and 0.91" 128x32), shared by all
`vial` and `vial_091` keymaps through `USER_NAME := nicepad` in their `rules.mk`.
Copy this folder to `vial-qmk/users/nicepad` next to the keyboards.

## Layer names

Vial and VIA have no layer names, so the names live in the last 4 Vial macros:

| Board | Layer 1 | Layer 2 | Layer 3 | Layer 4 |
|-------|---------|---------|---------|---------|
| Nicepad (24 macros) | M20 | M21 | M22 | M23 |
| Nicepad XL / XL Knob (36 macros) | M32 | M33 | M34 | M35 |

Open Vial → Macros, type the name as plain text, save. The OLED picks it up
within half a second. Leave a macro empty and that layer shows its number
screen instead. A long name wraps onto a second line, then drops to the
smaller size if it still doesn't fit.

## Fonts

Two fonts are built in; pick one per keymap in its `config.h`:

| | Logo capitals (default) | unscii (`#define NICEPAD_FONT_UNSCII`) |
|---|---|---|
| Look | the NICE!PAD logo's own lettering | heavier, bolder pixel font |
| Name size | 10 px | 16 px |
| Case | capitals only | upper and lower case |
| Characters per line | about 13 | about 9-10 |

Only the chosen font is compiled in. To try one without editing `config.h`:
`make nicepad:vial EXTRAFLAGS=-DNICEPAD_FONT_UNSCII`.

`fonts/nicepad_caps.txt` is the hand-drawn 4x5 logo font (N I C E ! P A D copied
from the logo, the rest drawn to match): edit a glyph there as `#`/`.` rows.
`fonts/unscii-8.ttf` is unscii (public domain, http://viznut.fi/unscii/).
After changing either, regenerate both sets from the `fonts` folder:

    python make_fonts.py

`fontconv.py` converts any TTF/OTF too; pixel fonts look best on a 1-bit OLED.
Mind the font's license if you publish the firmware.
