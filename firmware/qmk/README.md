# NICE!PAD v2 – wired firmware (QMK / Vial)

Source for the wired NICE!PAD: an RP2040-Zero ("Pi Pico Zero") running [Vial](https://get.vial.today/), a fork of QMK. You don't need any of this to use the NICE!PAD: the ready-built `.uf2` files are in [`../../ready-firmware/wired/`](../../ready-firmware/wired/). Use this folder if you want to change the firmware itself.

```
keyboards/
  nicepad/        6 keys + layer key
  nicepadknob/    6 keys + rotary knob (the knob's push switch is the layer key)
  nicepadxl/      9 keys + layer key
  nicepadxlnob/   9 keys + rotary knob (the knob's push switch is the layer key)
users/
  nicepad/        shared OLED screens, layer names and fonts (used by every vial/vial_091 keymap)
pinout.json       machine-readable pinout of every board
```

Each keyboard has two Vial keymaps:

| Keymap | OLED |
|---|---|
| `vial` | 0.96″ 128×64 SSD1306 |
| `vial_091` | 0.91″ 128×32 SSD1306 |

Each board has its own Vial UID and USB PID, so Vial and your computer can tell the four boards apart. Within one board, `vial` and `vial_091` share that board's UID, so Vial treats the two OLED sizes as the same keyboard.

| Keyboard | Name | USB VID:PID | Vial UID (`keymaps/vial*/config.h`) |
|---|---|---|---|
| `nicepad` | Nicepad | 0x5049:0x0001 | `3C FC 7D 4D F3 88 A4 F1` |
| `nicepadknob` | Nicepad_Knob | 0x5049:0x0002 | `FA 3E B6 D0 1F 08 C9 27` |
| `nicepadxl` | NicepadXL | 0x5049:0x0003 | `EB BF EC 44 FE 38 C5 26` |
| `nicepadxlnob` | NicepadXL_Knob | 0x5049:0x0004 | `F7 77 DD 09 C5 15 A8 DD` |

## Building

1. Set up a [vial-qmk](https://github.com/vial-kb/vial-qmk) build environment. On Windows, install [QMK MSYS](https://msys.qmk.fm/), then:
   ```
   git clone https://github.com/vial-kb/vial-qmk
   cd vial-qmk
   make git-submodule
   ```
   (Full guide: <https://get.vial.today/docs/porting-to-via.html> and <https://docs.qmk.fm/newbs_getting_started>.)
2. Copy the four folders from `keyboards/` into `vial-qmk/keyboards/`, and `users/nicepad/` into `vial-qmk/users/nicepad/`.
3. From the `vial-qmk` folder, build the variant you want:

| Variant | Keyboard:keymap | Build command |
|---|---|---|
| `6k-noknob-096-wired` | `nicepad:vial` | `qmk compile -kb nicepad -km vial` |
| `6k-noknob-091-wired` | `nicepad:vial_091` | `qmk compile -kb nicepad -km vial_091` |
| `6k-knob-096-wired` | `nicepadknob:vial` | `qmk compile -kb nicepadknob -km vial` |
| `6k-knob-091-wired` | `nicepadknob:vial_091` | `qmk compile -kb nicepadknob -km vial_091` |
| `9k-noknob-096-wired` | `nicepadxl:vial` | `qmk compile -kb nicepadxl -km vial` |
| `9k-noknob-091-wired` | `nicepadxl:vial_091` | `qmk compile -kb nicepadxl -km vial_091` |
| `9k-knob-096-wired` | `nicepadxlnob:vial` | `qmk compile -kb nicepadxlnob -km vial` |
| `9k-knob-091-wired` | `nicepadxlnob:vial_091` | `qmk compile -kb nicepadxlnob -km vial_091` |

`make nicepad:vial` and so on works too. The firmware lands in `vial-qmk/.build/<keyboard>_<keymap>.uf2` (and a copy in the `vial-qmk` folder).

To flash: hold the Zero's BOOT button while you plug it in (or double-tap RESET), and drag the `.uf2` onto the `RPI-RP2` drive that appears. Once Vial is running, the `QK_BOOTLOADER` key on layer 4 does the same.

The ready-built files were compiled with QMK MSYS (QMK CLI 1.1.6, arm-none-eabi-gcc 13.3.0) on vial-qmk commit `94922899b0`.

## Pinout

Every switch goes between its pin and GND (direct pins, no diodes, no matrix). Positions are as seen from the **front**; you wire from underneath, so left and right are mirrored. The same data is in [`pinout.json`](pinout.json).

All four boards use the **same pins**: the 6-key is the 9-key without its bottom row, and the knob boards add the two encoder wires (the knob's push switch takes the place of the layer key, on the same pin).

All boards: **OLED SDA → GP2, SCL → GP3**, VCC → 3V3, GND → GND.

| Position (from the front) | `nicepad` (6k) | `nicepadknob` (6k knob) | `nicepadxl` (9k) | `nicepadxlnob` (9k knob) |
|---|---|---|---|---|
| Layer key / knob push (SW) | GP7 | GP7 | GP7 | GP7 |
| Top row: left / middle / right | GP8 / GP11 / GP14 | GP8 / GP11 / GP14 | GP8 / GP11 / GP14 | GP8 / GP11 / GP14 |
| Middle row: left / middle / right | GP9 / GP12 / GP15 *(bottom row of the 6-key)* | GP9 / GP12 / GP15 *(bottom row of the 6-key)* | GP9 / GP12 / GP15 | GP9 / GP12 / GP15 |
| Bottom row: left / middle / right | – | – | GP10 / GP13 / GP26 | GP10 / GP13 / GP26 |
| Knob A (CLK) | – | GP5 | – | GP5 |
| Knob B (DT) | – | GP6 | – | GP6 |

On the knob boards, SW / DT / CLK are GP7 / GP6 / GP5: three pins in a row, in the same order as the KY-040's header. If the knob turns the wrong way, swap `pin_a` and `pin_b` in that board's `keyboard.json` (or swap the CLK and DT wires).

### Pinout changes from v1

v2 moves every board onto the one pinout above. If you built a v1 Nicepad (or an earlier build of these boards), check yours:

- **6-key, no knob (`nicepad`):** moved from GP8 (layer key) + GP9–GP14 to the layout above. v1 6-key builders must rewire, or keep using the v1 firmware.
- **6-key Knob (`nicepadknob`, new since v1; this affects earlier test builds):** the middle and right columns moved: GP10 / GP11 → GP11 / GP12 and GP12 / GP13 → GP14 / GP15. The knob push (GP7), the left column (GP8 / GP9) and the encoder (GP5 / GP6) are unchanged.
- **9-key Knob (`nicepadxlnob`):** encoder B (DT) moved from GP4 to GP6.
- **9-key, no knob (`nicepadxl`):** unchanged from v1.

Each board now also has its own USB PID (0x0001–0x0004) and Vial UID, so Vial may list a reflashed board as a new keyboard.

## Layer names and fonts

See [`users/nicepad/readme.md`](users/nicepad/readme.md): layer names come from the last four Vial macros, and each keymap's `config.h` picks the OLED font.
