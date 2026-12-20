"""Regenerate both OLED font sets: python make_fonts.py (run from this folder).

caps/    the NICE!PAD logo's lettering, from nicepad_caps.txt (default)
unscii/  unscii-8.ttf, public domain (http://viznut.fi/unscii/) - used with NICEPAD_FONT_UNSCII

Each set has the same three fonts, so the firmware can swap them:
  font_small   long names / slim tabs
  font_large   layer names, tab numbers
  font_digits  the big number tabs (digits only)
"""
import os
from fontconv import load_text_font, render, to_c

DIGITS = "0123456789"
SETS = {
    "caps": [  # (name, loader, scale, chars)
        ("font_small", lambda s, c: load_text_font("nicepad_caps.txt", s, c), 1, None),
        ("font_large", lambda s, c: load_text_font("nicepad_caps.txt", s, c), 2, None),
        ("font_digits", lambda s, c: load_text_font("nicepad_caps.txt", s, c), 4, DIGITS),
    ],
    "unscii": [
        ("font_small", lambda s, c: render("unscii-8.ttf", 8, s, c), 1, None),
        ("font_large", lambda s, c: render("unscii-8.ttf", 8, s, c), 2, None),
        ("font_digits", lambda s, c: render("unscii-8.ttf", 8, s, c), 3, DIGITS),
    ],
}
SOURCE = {"caps": "nicepad_caps.txt", "unscii": "unscii-8.ttf"}

for folder, fonts in SETS.items():
    os.makedirs(folder, exist_ok=True)
    for name, load, scale, chars in fonts:
        kwargs_chars = chars if chars else "".join(chr(c) for c in range(32, 127))
        height, glyphs = load(scale, kwargs_chars)
        text = to_c(name, height, glyphs, f"{SOURCE[folder]} x{scale}")
        with open(os.path.join(folder, name + ".h"), "w", newline="\n") as f:
            f.write(text)
        print(f"{folder}/{name}.h  {height}px")
