// Vial UID
#define VIAL_KEYBOARD_UID {0xF7, 0x77, 0xDD, 0x09, 0xC5, 0x15, 0xA8, 0xDD}
#define VIAL_UNLOCK_COMBO_ROWS {1,1}
#define VIAL_UNLOCK_COMBO_COLS {1,1}
#define DYNAMIC_KEYMAP_MACRO_COUNT 36

// Layer names: type a name into macro M32 for layer 0, M33 for layer 1, and so on.
// Leave a macro empty to show the layer number.
#define LAYER_NAME_MACRO_BASE 32

// 0.91" OLED: 128x32 instead of the keyboard's default 128x64
#undef OLED_DISPLAY_128X64

// OLED text font: unscii on the 0.91" (bigger, upper and lower case).
// Comment this out to use the NICE!PAD logo's capitals instead.
#define NICEPAD_FONT_UNSCII
