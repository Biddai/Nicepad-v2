# NICE!PAD v2 – Wiring

Every switch goes **one pin → its controller pin** and **the other pin → the GND bus** (the bare copper wire). No diodes, no matrix.

Positions are as seen from the **front** of the NICE!PAD. You wire from underneath, so **left and right are mirrored**.

One rule covers every variant: **the 6-key is the 9-key without its bottom row**, and **the knob variants add two encoder wires**. The knob's push switch takes the place of the layer key, on the same pin. The OLED size (`091` or `096`) doesn't change the wiring, only the case and the firmware.

The tables are generated from [`firmware/qmk/pinout.json`](../firmware/qmk/pinout.json) (wired) and [`firmware/zmk/pinout.json`](../firmware/zmk/pinout.json) (wireless). If you built a v1 Nicepad, see [Pinout changes from v1](CHANGELOG.md#pinout-changes-from-v1).

- [Wired (Pi Pico Zero, QMK)](#wired-pi-pico-zero--qmk)
- [Wireless (nice!nano v2, ZMK)](#wireless-nicenano-v2--zmk)
- [KY-040 knob header](#ky-040-knob-header)

---

## Wired (Pi Pico Zero + QMK)

Covers `6k-noknob-*-wired`, `6k-knob-*-wired`, `9k-noknob-*-wired` and `9k-knob-*-wired` (both OLED sizes).

| Wire (position from the front) | 6k-noknob | 6k-knob | 9k-noknob | 9k-knob |
|---|---|---|---|---|
| OLED SDA | GP2 | GP2 | GP2 | GP2 |
| OLED SCK (SCL) | GP3 | GP3 | GP3 | GP3 |
| OLED VCC | 3V3 | 3V3 | 3V3 | 3V3 |
| OLED GND | GND | GND | GND | GND |
| Layer key / knob push (SW) | GP7 | GP7 *(knob SW)* | GP7 | GP7 *(knob SW)* |
| Top row left | GP8 | GP8 | GP8 | GP8 |
| Top row middle | GP11 | GP11 | GP11 | GP11 |
| Top row right | GP14 | GP14 | GP14 | GP14 |
| Middle row left *(6k: bottom row)* | GP9 | GP9 | GP9 | GP9 |
| Middle row middle *(6k: bottom row)* | GP12 | GP12 | GP12 | GP12 |
| Middle row right *(6k: bottom row)* | GP15 | GP15 | GP15 | GP15 |
| Bottom row left | – | – | GP10 | GP10 |
| Bottom row middle | – | – | GP13 | GP13 |
| Bottom row right | – | – | GP26 | GP26 |
| Knob CLK (A) | – | GP5 | – | GP5 |
| Knob DT (B) | – | GP6 | – | GP6 |
| Knob + | – | 3V3 *(optional)* | – | 3V3 *(optional)* |
| Knob GND, switch GND bus | GND | GND | GND | GND |

- **Ground:** the OLED, the switch bus (and the knob, if you have one) all need GND. Either use a Y-shaped wire from the Zero's GND pad to the OLED GND and the copper bus, or solder the OLED and knob GND straight onto the bus and run one wire from the bus to the Zero.
- **Knob +:** only feeds the KY-040 module's pull-up resistors. It can be left off, because QMK uses the RP2040's internal pull-ups.
- **Knob direction:** if the knob turns the wrong way, swap the CLK and DT wires, or swap `pin_a` and `pin_b` in the board's `keyboard.json`.

---

## Wireless (nice!nano v2 + ZMK)

There is no wireless build guide yet. The steps are the same as the wired build; only the controller, the pins and the battery are different.

Pin names are the nice!nano / Pro Micro **D** names; the nRF pin in brackets is what many clones print on the board (for example `022` for P0.22).

**Power – all wireless variants**

| From | To |
|---|---|
| Battery **+** (red) | On/off switch, middle pin |
| On/off switch, outer pin | nice!nano **B+** |
| Battery **−** (black) | nice!nano **B−** |

- **Battery:** a 3.7 V LiPo with a protection circuit. Recommended: a **401730** (~170 mAh, about 4 × 17 × 30 mm). Larger: a **602030** (~300 mAh, about 6 × 20 × 30 mm), a tight fit, so test-fit it before closing the case. The pocket is 32.5 × 21.0 mm with about 10.5 mm of headroom, so the cell's total length including its protection PCB must be 32 mm or less. Cells come with a **JST-PH 2.0** plug or bare solder tabs; check the plug's polarity. Details in the [README BOM](../README.md#wireless).
- **On/off switch:** an SS12D00-class SPDT slide switch (8.6 × 3.6 × 3.5 mm body) fits the case cut-out.
- **nice!nano:** the pocket is 33.3 × 18.2 mm, a snug fit for the 33.3 × 18 mm board.

Covers `6k-noknob-*-wireless`, `6k-knob-*-wireless`, `9k-noknob-*-wireless` and `9k-knob-*-wireless` (both OLED sizes).

| Wire (position from the front) | 6k-noknob | 6k-knob | 9k-noknob | 9k-knob |
|---|---|---|---|---|
| OLED SDA | D2 (P0.17) | D2 (P0.17) | D2 (P0.17) | D2 (P0.17) |
| OLED SCK (SCL) | D3 (P0.20) | D3 (P0.20) | D3 (P0.20) | D3 (P0.20) |
| OLED VCC | VCC | VCC | VCC | VCC |
| OLED GND | GND | GND | GND | GND |
| Layer key / knob push (SW) | D4 (P0.22) | D4 (P0.22) *(knob SW)* | D4 (P0.22) | D4 (P0.22) *(knob SW)* |
| Top row left | D5 (P0.24) | D5 (P0.24) | D5 (P0.24) | D5 (P0.24) |
| Top row middle | D6 (P1.00) | D6 (P1.00) | D6 (P1.00) | D6 (P1.00) |
| Top row right | D15 (P1.13) | D15 (P1.13) | D15 (P1.13) | D15 (P1.13) |
| Middle row left *(6k: bottom row)* | D7 (P0.11) | D7 (P0.11) | D7 (P0.11) | D7 (P0.11) |
| Middle row middle *(6k: bottom row)* | D14 (P1.11) | D14 (P1.11) | D14 (P1.11) | D14 (P1.11) |
| Middle row right *(6k: bottom row)* | D16 (P0.10) | D16 (P0.10) | D16 (P0.10) | D16 (P0.10) |
| Bottom row left | – | – | D8 (P1.04) | D8 (P1.04) |
| Bottom row middle | – | – | D19 (P0.02) | D19 (P0.02) |
| Bottom row right | – | – | D10 (P0.09) | D10 (P0.09) |
| Knob CLK (A) | – | D21 (P0.31) | – | D21 (P0.31) |
| Knob DT (B) | – | D20 (P0.29) | – | D20 (P0.29) |
| Knob + | – | VCC | – | VCC |
| Knob GND, switch GND bus | GND | GND | GND | GND |

- **VCC** is the nice!nano's switched 3.3 V output. ZMK turns it off when the board goes to sleep, which saves battery.
- The 9-key no-knob pins are the same as the original [zmk-config](https://github.com/Biddai/zmk-config) wireless Nicepad, so existing builds keep working.
- The Bluetooth names match the wired USB names: **Nicepad**, **Nicepad_Knob**, **NicepadXL** and **NicepadXL_Knob**.
- **Knob direction:** if the knob turns the wrong way, swap the CLK and DT wires. More detail in the [ZMK README](../firmware/zmk/README.md#pinout).

---

## KY-040 knob header

The KY-040's five pins, in header order, are **GND, +, SW, DT, CLK**.

| KY-040 pin | Wired (Pi Pico Zero) | Wireless (nice!nano) |
|---|---|---|
| GND | GND bus | GND bus |
| + | 3V3 *(optional)* | VCC |
| SW | GP7 | D4 (P0.22) |
| DT (B) | GP6 | D20 (P0.29) |
| CLK (A) | GP5 | D21 (P0.31) |

On the wired boards, **SW / DT / CLK go to GP7 / GP6 / GP5**: three pins in a row, in the same order as the KY-040's header. On the wireless boards, DT / CLK are D20 / D21, next to each other on the VCC side of the nice!nano, and SW is the layer-key pin D4.
