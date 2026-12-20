# Changelog

## v2 – NICE!PAD v2

New repo, new name. Everything from v1 is still here, plus:

### Added
- **16 variants** from four choices: 6 or 9 keys, knob or no knob, 0.91″ or 0.96″ OLED, wired or wireless. Each has its own case folder in `cad/<variant>/` and its own firmware file in `ready-firmware/`.
- **Variant names** used everywhere (folders, firmware files, docs): `<keys>-<knob>-<oled>-<connection>`, for example `6k-noknob-096-wired` or `9k-knob-091-wireless`.
- **Knob option:** a KY-040 rotary encoder replaces the layer key, on both the 6-key and the 9-key. Turn to scroll/change volume, push to change layers.
- **0.91″ 128×32 OLED option** next to the 0.96″ 128×64, with its own case and firmware.
- **Wireless option:** nice!nano v2 clone running ZMK, with an on/off switch and a LiPo (401730 ~170 mAh recommended, or a 602030 ~300 mAh for a tight fit). Remap and rename layers in ZMK Studio. BOM and wiring only, no build guide yet.
- **OpenSCAD customizer** (`scad/`): one self-contained file that builds any of the 16 cases, for MakerWorld's Parametric Model Maker / Bambu Studio.
- **Docs:** wiring tables for every variant (`docs/wiring.md`), a MakerWorld listing draft (`docs/makerworld.md`), this changelog.

### Changed
- Repo layout: `3D Print Files` → `cad/` + `scad/`, `QMK Source` → `firmware/qmk/`, `Ready Firmware` → `ready-firmware/wired/` and `ready-firmware/wireless/`. The ZMK config from [zmk-config](https://github.com/Biddai/zmk-config) moves into `firmware/zmk/`.
- Firmware files are named after the variant instead of the QMK keyboard name (`nicepadxlnob_vial_091.uf2` → `9k-knob-091-wired.uf2`).
- **One unified pinout** for every variant (see below and [`wiring.md`](wiring.md)): the 6-key is the 9-key without its bottom row, and the knob boards add two encoder wires, with the knob push on the layer-key pin.
- **USB and Bluetooth names and IDs:** each wired board has its own USB PID (`nicepad` 0x0001, `nicepadknob` 0x0002, `nicepadxl` 0x0003, `nicepadxlnob` 0x0004, VID 0x5049) and its own Vial UID. The `vial` and `vial_091` builds of one board share its UID. Wireless boards advertise the same names as the wired ones: Nicepad, Nicepad_Knob, NicepadXL, NicepadXL_Knob.
- BOM split into common, wired, knob and wireless parts.

### Fixed (known fixes)
- wireless bottom STLs: buried zero-volume surface from Fusion tessellation stripped in the export pipeline; geometry unchanged

### Pinout changes from v1
Wired (Pi Pico Zero, QMK). All boards now use the layer key / knob push on GP7, top row GP8 / GP11 / GP14, middle row GP9 / GP12 / GP15 (the 6-key's bottom row), bottom row GP10 / GP13 / GP26 (9-key only), knob CLK / DT on GP5 / GP6.
- **6-key, no knob:** moved from GP8 (layer key) + GP9–GP14 to the layout above. **v1 6-key builders must rewire**, or keep using the v1 firmware.
- **6-key Knob** (not in v1; this affects earlier builds of its firmware): the middle and right columns moved: GP10 / GP11 → GP11 / GP12 and GP12 / GP13 → GP14 / GP15.
- **9-key Knob:** encoder B (DT) moved from GP4 to GP6, so SW / DT / CLK are GP7 / GP6 / GP5, in the KY-040 header order.
- **9-key, no knob:** unchanged from v1.

Wireless (nice!nano v2, ZMK): the 9-key no-knob keeps the [zmk-config](https://github.com/Biddai/zmk-config) pins. The new 6-key drops its bottom row, and the knob variants add knob CLK / DT on D21 / D20, with the push switch on the layer-key pin D4.

### Same as v1
- Hand-wired, no PCB, no diodes: every switch direct to a controller pin, with a bare copper GND bus.
- The 9-key no-knob wired pinout, and the OLED on GP2 / GP3 for every wired board.
- Assembly steps, screws and inserts; the [v1 build guide](https://github.com/Biddai/Nicepad/blob/main/docs/build-guide.md) applies apart from the controller.
- Layer names on the OLED (Vial: last 4 macros; ZMK: Studio layer names).

## v1 – Nicepad
- [Biddai/Nicepad](https://github.com/Biddai/Nicepad): 6-key and XL (9-key) remix of the Printed Pad, RP2040 Pi Pico Zero, QMK/Vial, 0.96″ OLED. Later additions: 0.91″ OLED firmware, XL Knob, OLED retainer, quick and full build guides.
