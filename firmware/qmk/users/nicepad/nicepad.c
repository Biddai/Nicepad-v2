// Copyright 2025 Biddai
// SPDX-License-Identifier: GPL-2.0-or-later
//
// Shared OLED screens for the Nicepad family. See nicepad.h.
//
//   0.96" (128x64)                       0.91" (128x32)
//   unnamed layer: logo + the keymap's   unnamed layer: big number tabs
//                  original number image  named layer: name + small tabs
//   named layer:   logo + name + tabs    (the logo shows as a splash at boot)
//
// Tabs: one per layer; the active one is tall and holds its number, like the
// original 0.96" pictures.

#include "nicepad.h"
#include <string.h>
#include "nicepad_font.h"
// Text font, chosen in the keymap's config.h (fonts/make_fonts.py builds both):
//   default             the NICE!PAD logo's capitals: small 5 px, large 10 px, digits 20 px
//   NICEPAD_FONT_UNSCII unscii, upper and lower case: small 8 px, large 16 px, digits 21 px
#ifdef NICEPAD_FONT_UNSCII
#    include "fonts/unscii/font_small.h"
#    include "fonts/unscii/font_large.h"
#    include "fonts/unscii/font_digits.h"
#else
#    include "fonts/caps/font_small.h"
#    include "fonts/caps/font_large.h"
#    include "fonts/caps/font_digits.h"
#endif

#ifdef OLED_ENABLE

#    ifndef LAYER_NAME_MACRO_BASE
#        define LAYER_NAME_MACRO_BASE (DYNAMIC_KEYMAP_MACRO_COUNT - DYNAMIC_KEYMAP_LAYER_COUNT)
#    endif
#    ifndef NICEPAD_SPLASH_MS
#        define NICEPAD_SPLASH_MS 1500
#    endif
#    define LAYER_NAME_MAX_LEN 32
#    define LAYER_NAME_REFRESH_MS 500 // re-read names this often, so Vial edits show up
#    define SCREEN_W OLED_DISPLAY_WIDTH

__attribute__((weak)) bool nicepad_draw_layer_image(uint8_t layer) {
    return false;
}

// ---------------------------------------------------------------- layer names

static uint8_t macro_byte(uint16_t offset) {
    uint8_t c;
    dynamic_keymap_macro_get_buffer(offset, 1, &c);
    return c;
}

// Copy the plain-text characters of Vial macro `id` into `out`.
// Key taps, delays and other non-text actions in the macro are skipped.
static uint8_t read_macro_text(uint8_t id, char *out, uint8_t max_len) {
    uint16_t size = dynamic_keymap_macro_get_buffer_size();
    uint16_t pos  = 0;
    uint8_t  len  = 0;

    // Macros are stored back to back, each one ending with a 0 byte.
    while (id > 0 && pos < size) {
        if (macro_byte(pos++) == 0) id--;
    }
    while (pos < size && len < max_len) {
        uint8_t c = macro_byte(pos++);
        if (c == 0) break;
        if (c == SS_QMK_PREFIX) {
            uint8_t action = pos < size ? macro_byte(pos++) : 0;
            if (action == 0) break;
            pos += (action == SS_TAP_CODE || action == SS_DOWN_CODE || action == SS_UP_CODE) ? 1 : 2;
            continue;
        }
        if (c > ' ' && c <= '~') {
            out[len++] = (char)c;
        } else if (c == ' ' && len > 0) { // drop leading spaces
            out[len++] = ' ';
        }
    }
    while (len > 0 && out[len - 1] == ' ') len--; // and trailing ones
    out[len] = '\0';
    return len;
}

// The layer's name, or "" when its macro is empty.
static void get_layer_name(uint8_t layer, char *out) {
    out[0]         = '\0';
    uint16_t macro = LAYER_NAME_MACRO_BASE + layer;
    if (macro < dynamic_keymap_macro_get_count()) {
        read_macro_text(macro, out, LAYER_NAME_MAX_LEN);
    }
}

// ---------------------------------------------------------------- drawing

static void draw_frame(uint8_t x0, uint8_t y0, uint8_t x1, uint8_t y1) {
    for (uint8_t x = x0; x <= x1; x++) {
        oled_write_pixel(x, y0, true);
        oled_write_pixel(x, y1, true);
    }
    for (uint8_t y = y0; y <= y1; y++) {
        oled_write_pixel(x0, y, true);
        oled_write_pixel(x1, y, true);
    }
}

static const nicepad_glyph_t *glyph(const nicepad_font_t *font, char c) {
    if (c < ' ' || c > '~') c = '?';
    return &font->glyphs[c - ' '];
}

// Width in pixels of the first `len` characters (1 px between characters).
static uint16_t text_width(const nicepad_font_t *font, const char *s, uint8_t len) {
    uint16_t w = 0;
    for (uint8_t i = 0; i < len; i++) {
        uint8_t gw = glyph(font, s[i])->width;
        if (gw) w += gw + 1;
    }
    return w ? w - 1 : 0;
}

// How many characters of `s` fit in `max_w` pixels.
static uint8_t chars_that_fit(const nicepad_font_t *font, const char *s, uint8_t len, uint16_t max_w) {
    uint16_t w = 0;
    for (uint8_t i = 0; i < len; i++) {
        uint8_t gw = glyph(font, s[i])->width;
        if (!gw) continue;
        if (w + gw > max_w) return i;
        w += gw + 1;
    }
    return len;
}

static void draw_text(const nicepad_font_t *font, uint8_t x, uint8_t y, const char *s, uint8_t len) {
    for (uint8_t i = 0; i < len; i++) {
        const nicepad_glyph_t *g   = glyph(font, s[i]);
        const uint8_t         *col = font->data + g->offset;
        for (uint8_t cx = 0; cx < g->width; cx++, col += font->bytes_per_col) {
            uint32_t bits = 0;
            for (uint8_t b = 0; b < font->bytes_per_col; b++) {
                bits |= (uint32_t)col[b] << (8 * b);
            }
            for (uint8_t row = 0; row < font->height; row++) {
                if (bits & (1UL << row)) oled_write_pixel(x + cx, y + row, true);
            }
        }
        if (g->width) x += g->width + 1;
    }
}

static void draw_text_centered(const nicepad_font_t *font, uint8_t y, const char *s, uint8_t len) {
    uint16_t w = text_width(font, s, len);
    draw_text(font, w < SCREEN_W ? (SCREEN_W - w) / 2 : 0, y, s, len);
}

#    define NAME_LINE_GAP 1

__attribute__((unused)) static bool name_fits_one_line(const char *name) { // 0.91" layout only
    return text_width(&font_large, name, strlen(name)) <= SCREEN_W;
}

// Where a name too long for one line breaks: at the last space that fits,
// else wherever the line is full. Returns the length of the first line and
// sets *rest to the start of the second.
static uint8_t split_name(const nicepad_font_t *font, const char *name, uint8_t len, const char **rest) {
    uint8_t fit   = chars_that_fit(font, name, len, SCREEN_W);
    uint8_t split = fit;
    for (uint8_t i = fit; i > 0; i--) {
        if (name[i] == ' ') {
            split = i;
            break;
        }
    }
    *rest = name + split + (name[split] == ' ' ? 1 : 0);
    return split;
}

static bool two_lines_fit(const nicepad_font_t *font, const char *name, uint8_t len, uint8_t h) {
    if (2 * font->height + NAME_LINE_GAP > h) return false;
    const char *rest;
    split_name(font, name, len, &rest);
    uint8_t rest_len = len - (rest - name);
    return chars_that_fit(font, rest, rest_len, SCREEN_W) == rest_len;
}

static void draw_two_lines(const nicepad_font_t *font, const char *name, uint8_t len, uint8_t y0, uint8_t h) {
    const char *rest;
    uint8_t     first    = split_name(font, name, len, &rest);
    uint8_t     rest_len = chars_that_fit(font, rest, len - (rest - name), SCREEN_W);
    uint8_t     top      = y0 + (h - (2 * font->height + NAME_LINE_GAP)) / 2;
    draw_text_centered(font, top, name, first);
    draw_text_centered(font, top + font->height + NAME_LINE_GAP, rest, rest_len);
}

// The name, centred in rows y0..y0+h-1, using the first of these that fits:
// one large line, two large lines, one small line, two small lines. If none
// does, the small font is used and the end is cut off.
static void draw_name(const char *name, uint8_t y0, uint8_t h) {
    const nicepad_font_t *fonts[] = {&font_large, &font_small};
    uint8_t               len     = strlen(name);

    for (uint8_t f = 0; f < 2; f++) {
        const nicepad_font_t *font = fonts[f];
        if (font->height <= h && chars_that_fit(font, name, len, SCREEN_W) == len) {
            draw_text_centered(font, y0 + (h - font->height) / 2, name, len);
            return;
        }
        if (two_lines_fit(font, name, len, h)) {
            draw_two_lines(font, name, len, y0, h);
            return;
        }
    }
    if (2 * font_small.height + NAME_LINE_GAP <= h) {
        draw_two_lines(&font_small, name, len, y0, h);
    } else {
        draw_text_centered(&font_small, y0 + (h - font_small.height) / 2, name, chars_that_fit(&font_small, name, len, SCREEN_W));
    }
}

// The biggest of `preferred` and the small font that fits inside a tab of
// height h with some room above and below, or NULL if neither does.
static const nicepad_font_t *tab_digit_font(const nicepad_font_t *preferred, uint8_t h) {
    if (preferred->height + 4 <= h) return preferred;
    if (font_small.height + 2 <= h) return &font_small;
    return NULL;
}

// One tab per layer across rows y0..y0+h-1. The active tab is full height with
// the layer number (counting from 1) inside; the others are low_h tall.
static void draw_tabs(uint8_t layer, uint8_t y0, uint8_t h, uint8_t low_h, const nicepad_font_t *preferred_digits) {
    const uint8_t         slot   = SCREEN_W / DYNAMIC_KEYMAP_LAYER_COUNT;
    const uint8_t         bottom = y0 + h - 1;
    const nicepad_font_t *digits = tab_digit_font(preferred_digits, h);

    for (uint8_t i = 0; i < DYNAMIC_KEYMAP_LAYER_COUNT; i++) {
        uint8_t x0 = i * slot + 2;
        uint8_t x1 = (i + 1) * slot - 3;
        if (i != layer) {
            draw_frame(x0, bottom - low_h + 1, x1, bottom);
            continue;
        }
        draw_frame(x0, y0, x1, bottom);
        if (!digits) continue;
        char    num[3];
        uint8_t n = 0;
        if (i + 1 >= 10) num[n++] = '0' + (i + 1) / 10;
        num[n++]   = '0' + (i + 1) % 10;
        num[n]     = '\0';
        uint16_t w = text_width(digits, num, n);
        draw_text(digits, x0 + (x1 - x0 + 1 - w) / 2, y0 + (h - digits->height) / 2, num, n);
    }
}

// ---------------------------------------------------------------- screens

static void draw_screen(uint8_t layer, const char *name) {
    oled_clear();
#    if OLED_DISPLAY_HEIGHT >= 64
    oled_set_cursor(0, 0);
    nicepad_draw_logo(); // rows 0-15
    if (name[0]) {
        draw_name(name, 17, 23);                   // rows 17-39
        draw_tabs(layer, 42, 22, 8, &font_large);  // rows 42-63
    } else if (!nicepad_draw_layer_image(layer)) { // rows 16-63
        draw_tabs(layer, 17, 47, 8, &font_digits);
    }
#    else
    if (!name[0]) {
        if (!nicepad_draw_layer_image(layer)) {
            draw_tabs(layer, 0, 32, 8, &font_digits);
        }
    } else if (name_fits_one_line(name)) {
        draw_name(name, 0, 16);                   // rows 0-15
        draw_tabs(layer, 18, 14, 5, &font_large); // rows 18-31
    } else {
        draw_name(name, 0, 21);                  // rows 0-20, room for two lines
        draw_tabs(layer, 23, 9, 4, &font_small); // rows 23-31, slim tabs
    }
#    endif
}

bool oled_task_user(void) {
    static uint8_t  shown_layer = UINT8_MAX;
    static char     shown_name[LAYER_NAME_MAX_LEN + 1];
    static uint32_t name_timer;

#    if OLED_DISPLAY_HEIGHT < 64
    // Small screen: the logo gets its own moment at power-up.
    static bool splash_done = false;
    if (!splash_done) {
        static bool splash_drawn = false;
        if (!splash_drawn) {
            oled_clear();
            oled_set_cursor(0, 1); // rows 8-23
            nicepad_draw_logo();
            splash_drawn = true;
        }
        if (timer_read32() < NICEPAD_SPLASH_MS) return false;
        splash_done = true;
    }
#    endif

    // Redraw only when something changed, so the OLED isn't re-sent every frame.
    uint8_t layer = get_highest_layer(layer_state);
    if (layer == shown_layer && timer_elapsed32(name_timer) < LAYER_NAME_REFRESH_MS) {
        return false;
    }
    name_timer = timer_read32();

    char name[LAYER_NAME_MAX_LEN + 1];
    get_layer_name(layer, name);
    if (layer != shown_layer || strcmp(name, shown_name) != 0) {
        draw_screen(layer, name);
        shown_layer = layer;
        strcpy(shown_name, name);
    }
    return false;
}

#endif // OLED_ENABLE
