// Copyright 2025 Biddai
// SPDX-License-Identifier: GPL-2.0-or-later
#pragma once

#include <stdint.h>
#include "progmem.h"

// A 1-bit proportional font made by fonts/fontconv.py.
// Each glyph is stored as columns, bit 0 = top row, `bytes_per_col` bytes per column.
typedef struct {
    uint16_t offset; // into data, in bytes
    uint8_t  width;  // in columns; 0 = glyph missing
} nicepad_glyph_t;

typedef struct {
    const uint8_t         *data;
    const nicepad_glyph_t *glyphs; // ASCII 32..126
    uint8_t                height;
    uint8_t                bytes_per_col;
} nicepad_font_t;
