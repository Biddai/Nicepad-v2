// Copyright 2025 Biddai
// SPDX-License-Identifier: GPL-2.0-or-later
//
// Shared OLED screens for the Nicepad family (0.96" 128x64 and 0.91" 128x32).
//
// Layer names come from Vial macros: macro LAYER_NAME_MACRO_BASE names layer 0,
// the next one layer 1, and so on (by default the last 4 macros). Type the name
// as plain text in Vial's Macros tab. An empty macro shows the layer number.
#pragma once

#include QMK_KEYBOARD_H

// Each keymap provides its 128x16 logo, drawn at the current cursor.
void nicepad_draw_logo(void);

// Optional: a keymap can draw its own full-screen picture for an unnamed layer
// (the 0.96" keymaps use their original 128x48 number images). Return false to
// get the generated number screen instead.
bool nicepad_draw_layer_image(uint8_t layer);
