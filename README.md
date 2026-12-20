# NICE!PAD v2
The NICE!PAD is a complete remix of the [Printed Pad](https://protadesigns.com/products/printed-pad), which is a macropad that specializes in layering. v2 takes the original [Nicepad](https://github.com/Biddai/Nicepad) and turns it into one family: 6 or 9 keys, with or without a knob, two OLED sizes, and wired or wireless.
The main goal is still the same: a complete, open-source, hand-wired macropad that everyone can make and customize as they wish.

<!-- TODO: replace with a v2 hero render/photo, e.g. cad/9k-knob-096-wired/renders/ -->
<img src="https://github.com/user-attachments/assets/ceef3b90-f3c2-455b-a835-7047c871d377" width=50% height=50%>

## What's new in v2
- **6-key or 9-key.** The regular 6-key (7 switches with the layer key) and the XL 9-key (10 switches).
- **Optional knob.** A KY-040 rotary encoder replaces the layer key; push the knob to change layers.
- **Two OLED sizes.** 0.91″ 128×32 or 0.96″ 128×64, each with its own case and firmware.
- **Wireless option.** A nice!nano v2 clone running ZMK, with a LiPo battery and an on/off switch, configured live in ZMK Studio.
- **Customizer.** One OpenSCAD file (`scad/`) builds any of the 16 cases, so you can pick your variant in MakerWorld's Parametric Model Maker and open it straight in Bambu Studio.

See the [changelog](docs/CHANGELOG.md) for the full list.

## Build guides
The build is the same as v1 apart from the microcontroller, so the v1 guides still apply:
- **[Quick guide](https://github.com/Biddai/Nicepad/blob/main/docs/quick-guide.md)** – one page for experienced builders.
- **[Full build guide](https://github.com/Biddai/Nicepad/blob/main/docs/build-guide.md)** – step by step, with photos, for first-timers.

Use the [v2 wiring tables](docs/wiring.md) instead of the v1 pinout. There is no build guide for the wireless version yet, only the [BOM](#wireless) and the [wiring table](docs/wiring.md#wireless-nicenano-v2--zmk).

# Variants
Every variant is named `<keys>-<knob>-<oled>-<connection>`, for example `6k-noknob-096-wired` or `9k-knob-091-wireless`.

| Part | Options |
|---|---|
| Keys | `6k` = 6 keys + layer key (7 switches), `9k` = XL, 9 keys + layer key (10 switches) |
| Knob | `knob` = KY-040 encoder instead of the layer key, `noknob` |
| OLED | `091` = 0.91″ 128×32, `096` = 0.96″ 128×64 |
| Connection | `wired` = RP2040 Pi Pico Zero + QMK/Vial, `wireless` = nice!nano v2 clone + ZMK |

| Variant | Case files | Firmware | Source |
|---|---|---|---|
| `6k-noknob-091-wired` | [cad/6k-noknob-091-wired](cad/6k-noknob-091-wired/) | [6k-noknob-091-wired.uf2](ready-firmware/wired/6k-noknob-091-wired.uf2) | [QMK](firmware/qmk/) |
| `6k-noknob-096-wired` | [cad/6k-noknob-096-wired](cad/6k-noknob-096-wired/) | [6k-noknob-096-wired.uf2](ready-firmware/wired/6k-noknob-096-wired.uf2) | [QMK](firmware/qmk/) |
| `6k-knob-091-wired` | [cad/6k-knob-091-wired](cad/6k-knob-091-wired/) | [6k-knob-091-wired.uf2](ready-firmware/wired/6k-knob-091-wired.uf2) | [QMK](firmware/qmk/) |
| `6k-knob-096-wired` | [cad/6k-knob-096-wired](cad/6k-knob-096-wired/) | [6k-knob-096-wired.uf2](ready-firmware/wired/6k-knob-096-wired.uf2) | [QMK](firmware/qmk/) |
| `9k-noknob-091-wired` | [cad/9k-noknob-091-wired](cad/9k-noknob-091-wired/) | [9k-noknob-091-wired.uf2](ready-firmware/wired/9k-noknob-091-wired.uf2) | [QMK](firmware/qmk/) |
| `9k-noknob-096-wired` | [cad/9k-noknob-096-wired](cad/9k-noknob-096-wired/) | [9k-noknob-096-wired.uf2](ready-firmware/wired/9k-noknob-096-wired.uf2) | [QMK](firmware/qmk/) |
| `9k-knob-091-wired` | [cad/9k-knob-091-wired](cad/9k-knob-091-wired/) | [9k-knob-091-wired.uf2](ready-firmware/wired/9k-knob-091-wired.uf2) | [QMK](firmware/qmk/) |
| `9k-knob-096-wired` | [cad/9k-knob-096-wired](cad/9k-knob-096-wired/) | [9k-knob-096-wired.uf2](ready-firmware/wired/9k-knob-096-wired.uf2) | [QMK](firmware/qmk/) |
| `6k-noknob-091-wireless` | [cad/6k-noknob-091-wireless](cad/6k-noknob-091-wireless/) | [6k-noknob-091-wireless.uf2](ready-firmware/wireless/6k-noknob-091-wireless.uf2) | [ZMK](firmware/zmk/) |
| `6k-noknob-096-wireless` | [cad/6k-noknob-096-wireless](cad/6k-noknob-096-wireless/) | [6k-noknob-096-wireless.uf2](ready-firmware/wireless/6k-noknob-096-wireless.uf2) | [ZMK](firmware/zmk/) |
| `6k-knob-091-wireless` | [cad/6k-knob-091-wireless](cad/6k-knob-091-wireless/) | [6k-knob-091-wireless.uf2](ready-firmware/wireless/6k-knob-091-wireless.uf2) | [ZMK](firmware/zmk/) |
| `6k-knob-096-wireless` | [cad/6k-knob-096-wireless](cad/6k-knob-096-wireless/) | [6k-knob-096-wireless.uf2](ready-firmware/wireless/6k-knob-096-wireless.uf2) | [ZMK](firmware/zmk/) |
| `9k-noknob-091-wireless` | [cad/9k-noknob-091-wireless](cad/9k-noknob-091-wireless/) | [9k-noknob-091-wireless.uf2](ready-firmware/wireless/9k-noknob-091-wireless.uf2) | [ZMK](firmware/zmk/) |
| `9k-noknob-096-wireless` | [cad/9k-noknob-096-wireless](cad/9k-noknob-096-wireless/) | [9k-noknob-096-wireless.uf2](ready-firmware/wireless/9k-noknob-096-wireless.uf2) | [ZMK](firmware/zmk/) |
| `9k-knob-091-wireless` | [cad/9k-knob-091-wireless](cad/9k-knob-091-wireless/) | [9k-knob-091-wireless.uf2](ready-firmware/wireless/9k-knob-091-wireless.uf2) | [ZMK](firmware/zmk/) |
| `9k-knob-096-wireless` | [cad/9k-knob-096-wireless](cad/9k-knob-096-wireless/) | [9k-knob-096-wireless.uf2](ready-firmware/wireless/9k-knob-096-wireless.uf2) | [ZMK](firmware/zmk/) |

The customizable OpenSCAD source for all 16 cases is in [`scad/`](scad/).

# Printing
The NICE!PAD is made to be easily printed with any Bambulab printers ([MakerWorld](https://makerworld.com/) link TBD). Make sure to use supports only on the bed!

**Customizer:** on MakerWorld, open the model in the **Parametric Model Maker**, pick keys, knob, OLED size and wired/wireless, and it opens the generated case in Bambu Studio. You can also open the `.scad` file from [`scad/`](scad/) in OpenSCAD and use its Customizer panel, or just grab the ready-made files from [`cad/`](cad/).

I recommend these [keycaps](https://makerworld.com/en/models/132469-xda-style-keycaps-blank?from=search#profileId-143606) as they are cute but any other mx style keycap should work.

# BOM
## Common (every variant)
| Component                     | Quantity     | Links                 |
|-------------------------------|-------------:|-----------------------|
| MX-style switches             | 7 (6k) or 10 (9k); 6 or 9 with the knob |     [Aliexpress](https://www.aliexpress.com/item/1005006425450443.html)                  |
| Mono OLED 0.96″ 128×64 I²C display (`096`)  | 1            |[Aliexpress](https://www.aliexpress.com/item/1005006117094887.html)                        |
| Mono OLED 0.91″ 128×32 I²C display (`091`)  | 1            | link TBD |
| 1.2 mm bare copper wire         | as needed    |[Aliexpress](https://www.aliexpress.com/item/1005006608203341.html)                        |
|Wires            | as needed   |[Aliexpress](https://www.aliexpress.com/item/32742543692.html)                        |
| Soldering iron & accessories  |         |    I can recommend the [Pinecil](https://pine64.com/product/pinecil-smart-mini-portable-soldering-iron/) |
| M2 heat-set inserts           | 5 for the XL, 8 for the regular |[Aliexpress](https://www.aliexpress.com/item/1005006472781064.html)      |
| M2 socket-head screws         | 1 3mm, 5 5mm, 4 6mm         |[Aliexpress](https://www.aliexpress.com/item/33022099174.html)                        |
| 8x2mm Rubber Feet| 4| [Aliexpress](https://www.aliexpress.com/item/1005007040878644.html)|

Pick **one** OLED, matching the `091`/`096` in your variant name. The insert and screw counts are the v1 numbers. <!-- TODO: confirm insert/screw counts for the knob and wireless cases once cad/ is final. -->

## Wired
| Component                     | Quantity     | Links                 |
|-------------------------------|-------------:|-----------------------|
| Raspberry Pi Pico Zero (RP2040-Zero) | 1            |[Aliexpress](http://aliexpress.com/item/1005007393402333.html)                        |

## Knob
Only for the `knob` variants. The knob's push switch takes the place of the layer key on every knob variant, wired and wireless, so you need one MX switch less than the counts above: **6** for the 6-key, **9** for the 9-key.

| Component                     | Quantity     | Links                 |
|-------------------------------|-------------:|-----------------------|
| KY-040 rotary encoder module (with push switch) | 1 | link TBD |
| Knob cap for a 6 mm D-shaft (printed or bought) | 1 | link TBD |

## Wireless
There is no build guide for the wireless version yet, just this BOM and the [wiring table](docs/wiring.md#wireless-nicenano-v2--zmk). You can skip the Pi Pico Zero.

| Component                     | Quantity     | Links                 |
|-------------------------------|-------------:|-----------------------|
| nice!nano v2 clone (nRF52840, Pro Micro footprint) | 1 | link TBD |
| SS12D00-class SPDT slide switch (on/off, 8.6 × 3.6 × 3.5 mm body) | 1 | link TBD |
| 3.7 V LiPo with protection circuit: **401730 ~170 mAh** (recommended) *or* **602030 ~300 mAh** (larger, tight fit) | 1 | link TBD |

- **On/off switch:** wire it **battery + → on/off switch → B+**. Splice it into the battery **+** wire, between the battery and the nice!nano's **B+** pad. Battery **−** goes straight to **B−**. Use the middle pin and one outer pin of the slide switch. The case's switch cut-out fits an **SS12D00-class** SPDT slide switch (8.6 × 3.6 × 3.5 mm body).
- **nice!nano fit:** the pocket is **33.3 × 18.2 mm**, a snug fit for a 33.3 × 18 mm board.
- **Battery size:** the battery pocket is **32.5 × 21.0 mm**, with about **10.5 mm** of clear height up to where the top case seats. Its floor is 3.9 mm below the main floor. The outer ~11.5 mm of the pocket sits under the first key row, where the clearance to the switch bodies hasn't been checked yet. LiPo names encode the size as thickness × width × length.
  - **Recommended – 401730, ~170 mAh**, about **4 × 17 × 30 mm**. Leaves +2.5 mm length, +4 mm width and +6.5 mm height. Most cells add 2–3 mm of protection PCB or tabs to the length, so pick one whose **total length, including the PCB, is 32 mm or less**.
  - **Larger – 602030, ~300 mAh**, about **6 × 20 × 30 mm**. Fits the pocket on paper (+2.5 mm length, +1 mm width, +4.5 mm height), but it's tight and the headroom under the key row is untested, so **test-fit it before you close the case**. The same 32 mm total-length limit applies.
  - Long, thin cells (for example 60 mm long) **do not fit** the pocket.
- **Connector:** most small cells come with either a **JST-PH 2.0** plug or bare **solder tabs/wires**. The nice!nano has solder pads, so you can cut the plug off or solder the leads directly. If you keep a JST plug, check the polarity: red is **+**, and clone cells are not always wired the same way.
- **Protection circuit:** buy a cell **with a protection circuit (PCM)**, the small board under the tape at the wire end. It protects against over-discharge and short circuits. The nice!nano charges the battery over USB.
- Never solder directly onto the cell body, don't puncture or bend it, and tape the switch and bare joints so nothing can short.

# Wiring
I like to wire the ground together for all the switches with the bare copper wire, and then direct wire every switch to its own pin on the controller.

Every variant uses the same pins on its controller: the 6-key is the 9-key without its bottom row, and the knob variants add two encoder wires (the knob's push switch goes on the layer-key pin).

| Wire (position from the front) | Wired: Pi Pico Zero | Wireless: nice!nano |
|---|---|---|
| OLED SDA / SCL | GP2 / GP3 | D2 / D3 |
| Layer key / knob push | GP7 | D4 |
| Top row: left / middle / right | GP8 / GP11 / GP14 | D5 / D6 / D15 |
| Middle row: left / middle / right *(the 6-key's bottom row)* | GP9 / GP12 / GP15 | D7 / D14 / D16 |
| Bottom row: left / middle / right *(9-key only)* | GP10 / GP13 / GP26 | D8 / D19 / D10 |
| Knob CLK (A) / DT (B) *(knob only)* | GP5 / GP6 | D21 / D20 |

The full tables for all 16 variants, with power, ground and the KY-040 header, are in **[docs/wiring.md](docs/wiring.md)**. **v1 builders:** the wired 6-key and the knob boards moved pins in v2, see [Pinout changes from v1](docs/CHANGELOG.md#pinout-changes-from-v1).

# Firmware
## Wired (QMK + Vial)
1. Hold **BOOT** on the Pi Pico Zero, plug in USB, release. A drive called `RPI-RP2` appears.
2. Drop your variant's file from [`ready-firmware/wired`](ready-firmware/wired/) onto it, for example `9k-knob-096-wired.uf2`.
3. Open [vial.rocks](https://vial.rocks) in Chrome/Edge (or the Vial desktop app), press every key and check the OLED.

The source is in [`firmware/qmk`](firmware/qmk/).

## Wireless (ZMK + ZMK Studio)
1. Plug the nice!nano into USB and double-tap its reset. On clones without a reset button, short **RST** to **GND** twice quickly with tweezers. A drive called `NICENANO` appears.
2. Drop your variant's file from [`ready-firmware/wireless`](ready-firmware/wireless/) onto it, for example `9k-knob-091-wireless.uf2`.
3. Pair it over Bluetooth like any keyboard. It shows up with the same name as the wired board: **Nicepad**, **Nicepad_Knob**, **NicepadXL** or **NicepadXL_Knob**.
4. Remap keys and rename layers in [ZMK Studio](https://zmk.studio) (or the ZMK Studio desktop app) over USB.

The source (a ZMK config) is in [`firmware/zmk`](firmware/zmk/).

### Macros
I will not include a tutorial for vial.rocks or ZMK Studio. They are their own thing. Layer names on the OLED work the same as in v1, see the [full build guide](https://github.com/Biddai/Nicepad/blob/main/docs/build-guide.md#12-vial-and-layer-names).

# Credits
- The NICE!PAD is a remix of the [Printed Pad](https://protadesigns.com/products/printed-pad) by Prota Designs, shared with their permission for non-commercial use.
- v1: [Biddai/Nicepad](https://github.com/Biddai/Nicepad).
- Firmware built on [QMK](https://qmk.fm), [Vial](https://get.vial.today) and [ZMK](https://zmk.dev).

# License
See [LICENSE](LICENSE) for the details.

- **Case files** ([`cad`](cad/) and the [`scad`](scad/) customizer) are **[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)**. Share and remix them freely with credit, but **don't sell the files or prints made from them**. The case is based on Prota Designs' Printed Pad, and their permission covers non-commercial use only.
- **Docs and scripts** are **MIT**.
- The QMK sources in [`firmware/qmk`](firmware/qmk/) are **GPL-2.0-or-later**, as their SPDX headers say, because QMK is GPL. MIT can't relicense GPL-derived code, so those files stay GPL.
- The ZMK config in [`firmware/zmk`](firmware/zmk/) is MIT, like ZMK itself.
