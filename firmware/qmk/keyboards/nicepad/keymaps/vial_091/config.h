// Vial UID
#define VIAL_KEYBOARD_UID {0x3C, 0xFC, 0x7D, 0x4D, 0xF3, 0x88, 0xA4, 0xF1}
#define VIAL_UNLOCK_COMBO_ROWS {1,1}
#define VIAL_UNLOCK_COMBO_COLS {1,1}
#define DYNAMIC_KEYMAP_MACRO_COUNT 24
//#define OLED_BRIGHTNESS 128

// Layer names: type a name into macro M20 for layer 0, M21 for layer 1, and so on.
// Leave a macro empty to show the layer number.
#define LAYER_NAME_MACRO_BASE 20

// 0.91" OLED: 128x32 instead of the keyboard's default 128x64
#undef OLED_DISPLAY_128X64

// OLED text font: unscii on the 0.91" (bigger, upper and lower case).
// Comment this out to use the NICE!PAD logo's capitals instead.
#define NICEPAD_FONT_UNSCII
