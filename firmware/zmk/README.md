# NICE!PAD v2 – wireless firmware (ZMK)

ZMK config for the wireless NICE!PAD v2, built for a **nice!nano v2** or a
nice!nano v2 clone (nRF52840 "SuperMini"). One config covers all eight
variants: 6 or 9 keys, with or without a knob, with a 0.96" or 0.91" OLED.

Ready-to-flash files are in [`../../ready-firmware/wireless/`](../../ready-firmware/wireless/).

## Variants

| Variant (artifact / `.uf2` name) | Keys | Knob | OLED | `shield:` in `build.yaml` |
| --- | --- | --- | --- | --- |
| `6k-noknob-096-wireless` | 6 + layer key | – | 0.96" 128x64 | `nicepad6_noknob` |
| `6k-noknob-091-wireless` | 6 + layer key | – | 0.91" 128x32 | `nicepad6_noknob nicepad_oled_091` |
| `6k-knob-096-wireless` | 6 + knob push | KY-040 | 0.96" 128x64 | `nicepad6_knob` |
| `6k-knob-091-wireless` | 6 + knob push | KY-040 | 0.91" 128x32 | `nicepad6_knob nicepad_oled_091` |
| `9k-noknob-096-wireless` | 9 + layer key | – | 0.96" 128x64 | `nicepad9_noknob` |
| `9k-noknob-091-wireless` | 9 + layer key | – | 0.91" 128x32 | `nicepad9_noknob nicepad_oled_091` |
| `9k-knob-096-wireless` | 9 + knob push | KY-040 | 0.96" 128x64 | `nicepad9_knob` |
| `9k-knob-091-wireless` | 9 + knob push | KY-040 | 0.91" 128x32 | `nicepad9_knob nicepad_oled_091` |
| `settings-reset` | – | – | – | `settings_reset` (ZMK built-in) |

All eight builds have **ZMK Studio** enabled and unlocked over USB.

## Pinout

Every switch goes between its pin and **GND** (the firmware uses internal
pull-ups, no diodes). The OLED and the knob run from **VCC (3.3 V)** and GND.
The wiring is the same on every variant: the 6-key is the 9-key without its
bottom row, and the knob variants only add the two encoder wires (the knob's
push switch takes the place of the layer key).

| Function | nice!nano pin | nRF pin (clone silkscreen) | 6k | 9k | Knob variants |
| --- | --- | --- | :-: | :-: | --- |
| OLED SDA | D2 | P0.17 (`017`) | ✓ | ✓ | |
| OLED SCL | D3 | P0.20 (`020`) | ✓ | ✓ | |
| Layer key (top) | D4 | P0.22 (`022`) | ✓ | ✓ | knob push switch (SW) |
| Row 1 left | D5 | P0.24 (`024`) | ✓ | ✓ | |
| Row 1 middle | D6 | P1.00 (`100`) | ✓ | ✓ | |
| Row 1 right | D15 | P1.13 (`113`) | ✓ | ✓ | |
| Row 2 left | D7 | P0.11 (`011`) | ✓ | ✓ | |
| Row 2 middle | D14 | P1.11 (`111`) | ✓ | ✓ | |
| Row 2 right | D16 | P0.10 (`010`) | ✓ | ✓ | |
| Row 3 left | D8 | P1.04 (`104`) | | ✓ | |
| Row 3 middle | D19 | P0.02 (`002`) | | ✓ | |
| Row 3 right | D10 | P0.09 (`009`) | | ✓ | |
| Knob A / CLK | D21 | P0.31 (`031`) | | | ✓ |
| Knob B / DT | D20 | P0.29 (`029`) | | | ✓ |

```
                 USB
         D1  P0.06  ┌──┐  B+ / RAW
         D0  P0.08  │  │  GND
         GND        │  │  RST
         GND        │  │  VCC (3.3V)  -> OLED VCC, knob +
 SDA     D2  P0.17  │  │  P0.31 D21   knob A / CLK
 SCL     D3  P0.20  │  │  P0.29 D20   knob B / DT
 layer   D4  P0.22  │  │  P0.02 D19   row 3 middle (9k)
 r1 left D5  P0.24  │  │  P1.15 D18   (free)
 r1 mid  D6  P1.00  │  │  P1.13 D15   row 1 right
 r2 left D7  P0.11  │  │  P1.11 D14   row 2 middle
 r3 left D8  P1.04  │  │  P0.10 D16   row 2 right
 (free)  D9  P1.06  └──┘  P0.09 D10   row 3 right (9k)
```

Why these pins:

- The 9-key no-knob pins are unchanged from the original wireless nicepad
  config (`Biddai/zmk-config`), so existing builds keep working.
- The 6-key uses the same pins minus the bottom row, so one wiring guide
  covers both.
- The knob uses D21/D20, two adjacent free pins on the VCC side, next to
  where VCC/GND for the encoder come from. D0/D1 (UART), D9 and D18 are left free.
- Avoided: P0.13 (nice!nano v2 VCC power control, not on a header),
  P0.04 (battery sense), P0.15 (LED), P0.18 (reset).
- D10/D16 (P0.09/P0.10) are the NFC pins; the nice!nano board files already
  set them as normal GPIOs.

`pinout.json` has the same data in machine-readable form for each variant.

### Battery and power switch

- Battery **+** → on/off switch → **B+** pad. Battery **–** → **B–** pad (GND).
- The on/off switch sits inline on the battery + lead, so "off" really
  disconnects the battery. With the switch off the pad still runs from USB,
  but the battery only charges while the switch is on.
- Battery: a 3.7 V LiPo with a protection circuit. Recommended: a 401730
  (~170 mAh, about 4 x 17 x 30 mm). Larger: a 602030 (~300 mAh, about
  6 x 20 x 30 mm), a tight fit, so test-fit it before closing the case. The
  case pocket is 32.5 x 21.0 mm, so the cell's total length including its
  protection PCB must be 32 mm or less. See the main README's wireless BOM.

## Keymap

The top key (or the knob push on knob variants) cycles the layers:
**Base → Layer 2 → Layer 3 → Layer 4 → BT → Base**. The current layer name is
shown on the OLED, and names changed in ZMK Studio show up live.

- 9-key: keys send 1–9 on layers Base to Layer 4. The **BT** layer has
  `BT_SEL 0–4`, `BT_CLR`, `BT_PRV`, `BT_NXT`, `BT_CLR_ALL`.
- 6-key: keys send 1–6. The **BT** layer has `BT_SEL 0–2`, `BT_PRV`,
  `BT_NXT`, `BT_CLR`.
- Knob: volume up / down on every layer. Change it in
  `boards/shields/nicepad/nicepad6_keymap.dtsi` / `nicepad9_keymap.dtsi`
  (`NICEPAD_KNOB_BINDING(cw, ccw)`). ZMK Studio can remap the keys but not the
  knob.

Change keys any time with [ZMK Studio](https://zmk.studio) over USB – no rebuild needed.

## OLED

Same custom status screen on both sizes (`custom_status_screen.c`): the
NICE!PAD banner, USB/Bluetooth profile and battery on the top 16 px, and the
layer name underneath. The screen height is read from the devicetree, so the
layer area is 48 px on the 0.96" and 16 px on the 0.91". The layer name is
drawn at the biggest size that fits (20, 15, 12, 10 or 8 px, one line, then two
lines).

The 0.91" settings live in the add-on shield `boards/shields/nicepad_oled_091`
(height 32, multiplex ratio 31, `com-sequential`). Both screens are rotated
180° (`segment-remap` + `com-invdir`), like the wired QMK firmware.

## Files

```
build.yaml                         build matrix (8 variants + settings_reset)
config/west.yml                    pins ZMK v0.3
boards/shields/nicepad/
  Kconfig.shield, Kconfig.defconfig   4 shields + shared settings (display, sleep, BLE)
  nicepad_common.dtsi              OLED + I2C pins
  nicepad_6key.dtsi / nicepad_9key.dtsi   key pins + layouts
  nicepad_knob.dtsi                KY-040 encoder
  nicepad{6,9}_{noknob,knob}.overlay   each shield = common + keys (+ knob)
  nicepad{6,9}_keymap.dtsi         the layers, shared by the _noknob and _knob keymaps
  nicepad{6,9}_{noknob,knob}.keymap    include the layers (_knob adds the knob binding)
  nicepad{6,9}_{noknob,knob}.conf      2 h sleep timeout; _knob also enables the encoder driver
  custom_status_screen.c, nicepad_layer_font.h   OLED screen (both sizes)
boards/shields/nicepad_oled_091/   add-on shield for the 0.91" 128x32 OLED
pinout.json                        per-variant pin map
```

Power settings (`Kconfig.defconfig` and the shield `.conf` files): the screen
blanks after 30 s idle, the board deep-sleeps after 2 h idle (any key wakes
it), battery is reported every 5 min, Bluetooth TX power +8 dBm.

Why `_noknob` in the shield names: ZMK also tries the shorter name
(`nicepad9` for `nicepad9_knob`) when it looks for a keymap, so a plain
`nicepad9.keymap` would be picked for the knob board too.

## Building with GitHub Actions

1. Put this folder at the root of a GitHub repository (or fork it).
2. Push. The **Build ZMK firmware** workflow (`.github/workflows/build.yml`)
   runs ZMK's `build-user-config` workflow for every entry in `build.yaml`.
   You can also start it by hand from the **Actions** tab (*Run workflow*).
3. Open the finished run and download the `firmware` artifact. It holds one
   `.uf2` per variant, named as in the table above.

To build only some variants, delete the other entries from `build.yaml`.

## Flashing

1. Connect the nice!nano by USB.
2. Double-tap the reset button (or short RST to GND twice quickly). A USB drive
   called `NICENANO` appears.
3. Drag the `.uf2` for your variant onto it. The board reboots by itself when
   it's done (the drive disappears; on Windows an error about the drive can be
   ignored).
4. Pair it over Bluetooth by its name: "Nicepad" (6-key), "Nicepad_Knob", "NicepadXL" (9-key) or "NicepadXL_Knob".

### Settings reset (re-pairing problems)

If the pad won't reconnect, or you are moving it to a different variant:

1. Flash `settings-reset.uf2` the same way. It wipes the stored Bluetooth
   pairings and ZMK Studio changes.
2. Flash your variant's `.uf2` again.
3. Remove the board (e.g. "NicepadXL") from your computer's Bluetooth devices, then pair again.
