# MakerWorld listing draft – NICE!PAD v2

Ready to paste into MakerWorld. Replace every `TODO` before publishing.

---

## Title
NICE!PAD v2

## Hook (summary line)
A hand-wired, open-source layering macropad: 6 or 9 keys, optional knob, OLED, wired or wireless. Pick your build in the customizer.

## Description
The NICE!PAD is a hand-wired macropad built around layers: a layer key (or a push knob) steps through your layers, and the OLED shows which one you're on, by name.

It's a remix of the [Printed Pad](https://protadesigns.com/products/printed-pad) by Prota Designs, rebuilt from scratch to be completely open source: case files, OpenSCAD source and firmware are all on GitHub.

**v2 adds:**
- 6-key or 9-key (XL) layouts
- an optional KY-040 rotary encoder knob
- 0.91″ (128×32) or 0.96″ (128×64) OLED
- a wireless option with a nice!nano v2 and ZMK
- this customizer: one model, 16 variants

No PCB and no diodes: every switch is wired straight to the controller, with a bare copper wire as a shared ground. If you can solder a wire to a pad, you can build it.

**Firmware:** ready-to-flash `.uf2` files for every variant. Wired boards run QMK with **Vial**, so you remap keys in your browser at vial.rocks. Wireless boards run **ZMK** with **ZMK Studio**, so you remap them live too, no recompiling.

Full BOM, wiring tables, firmware and the step-by-step build guide: **GitHub – TODO: https://github.com/Biddai/Nicepad-v2**

## Which variant do I print?
Open the model in **Parametric Model Maker** and pick four options:

| Option | Choose | If you want… |
|---|---|---|
| **Keys** | 6 | a small pad: 6 keys + layer key |
| | 9 (XL) | more keys per layer: 9 keys + layer key |
| **Knob** | Yes | volume/scroll on a knob; pushing it changes layers (replaces the layer key) |
| | No | a plain layer key |
| **OLED** | 0.91″ | the smaller, 128×32 screen |
| | 0.96″ | the bigger, 128×64 screen |
| **Connection** | Wired | the simplest build: RP2040 Pi Pico Zero over USB-C, configured in Vial |
| | Wireless | Bluetooth with a nice!nano v2 and a small LiPo, configured in ZMK Studio (no build guide yet, only a BOM) |

**Not sure?** Start with **9 keys, knob, 0.96″, wired**.

Buy the OLED that matches your choice: the cases are different for each screen size, and so is the firmware. The variant name (for example `9k-knob-096-wired`) is the same on GitHub, so you can find your firmware file by name.

## Print settings
<!-- TODO: only "supports on the build plate only" comes from v1; the rest are suggested defaults, confirm against your own print profile. -->
- Material: PLA or PETG
- Layer height: 0.2 mm
- Infill: 15–20 %
- Walls: 3
- **Supports: on the build plate only**
- Heat-set inserts: M2, pressed in after printing
- Prints on any Bambu Lab printer

Keycaps: any MX-style caps fit. The ones in the photos are [XDA-style blank keycaps](https://makerworld.com/en/models/132469-xda-style-keycaps-blank?from=search#profileId-143606).

## What you need (BOM summary)
**Every build**
- 7 (6-key) or 10 (9-key) MX-style switches; 6 or 9 with the knob, because its push switch replaces the layer key
- 1× 0.91″ 128×32 or 0.96″ 128×64 I²C OLED
- 1.2 mm bare copper wire + thin silicone wire
- M2 heat-set inserts (5 for the XL, 8 for the 6-key)
- M2 socket-head screws: 1× 3 mm, 5× 5 mm, 4× 6 mm
- 4× 8×2 mm rubber feet

**Wired:** 1× RP2040 Pi Pico Zero

**Knob:** 1× KY-040 rotary encoder module + a knob cap

**Wireless:** 1× nice!nano v2 (clone), 1× SS12D00-class SPDT slide switch (8.6 × 3.6 × 3.5 mm body), 1× 3.7 V LiPo with protection circuit: a 401730 ~170 mAh cell (recommended, about 4 × 17 × 30 mm) or a 602030 ~300 mAh cell (about 6 × 20 × 30 mm, a tight fit, test-fit it before closing the case). The battery pocket is 32.5 × 21 mm, so the cell's total length including its protection PCB must be 32 mm or less.

Full BOM with links: GitHub – TODO link

## Tags
`macropad`, `macro pad`, `keyboard`, `mechanical keyboard`, `hand-wired`, `handwired`, `QMK`, `Vial`, `ZMK`, `ZMK Studio`, `wireless`, `bluetooth`, `nice!nano`, `RP2040`, `OLED`, `rotary encoder`, `knob`, `stream deck`, `layers`, `customizable`, `parametric`, `OpenSCAD`, `open source`, `remix`, `Printed Pad`

## Images and renders to upload
Renders are under `cad/<variant>/renders/`.

- [ ] Hero photo of a finished build (cover image)
- [ ] Render: `9k-knob-096-wired` (recommended variant)
- [ ] Render: `9k-noknob-096-wired`
- [ ] Render: `6k-noknob-096-wired`
- [ ] Render: `6k-knob-091-wired`
- [ ] Render: a wireless variant, showing the switch cut-out
- [ ] Side-by-side of the 6-key and the 9-key
- [ ] Side-by-side of the 0.91″ and 0.96″ OLEDs
- [ ] Exploded view or printed parts laid out (see v1 `docs/images/02-printed-parts.png`)
- [ ] Wiring photo from underneath (v1 `docs/images/09-zero-wired.jpg`)
- [ ] OLED showing a layer name (v1 `docs/images/12-oled-layer-name.png`)
- [ ] Vial / ZMK Studio screenshot
- [ ] Screenshot of the Parametric Model Maker options
- [ ] Plate preview in Bambu Studio (supports on the bed only)

## Remix credit
Remixed from: **Printed Pad** by Prota Designs – https://protadesigns.com/products/printed-pad (no MakerWorld, Printables or Thingiverse original was found, so credit it in the description rather than through the "Remixed from" link).

## License
The GitHub repo is **MIT** for everything (case files, OpenSCAD source, docs and firmware configs), except the QMK firmware sources, which stay **GPL-2.0-or-later** as their headers say. See [LICENSE](../LICENSE).

**MakerWorld setting:** pick **CC BY 4.0** (Creative Commons Attribution), the closest MakerWorld option to MIT: anyone may share, remix and sell, with credit. If the upload form offers MIT itself, pick that instead. Don't use the default "Standard Digital File License", because it restricts remixing and commercial use, which MIT allows.

Text for the description: *Licensed under MIT (see LICENSE on GitHub). The QMK firmware sources are GPL-2.0-or-later.*

- TODO: the Printed Pad's license is unknown. Prota Designs sells it as a finished product and publishes no case files or license (no GitHub, Printables, MakerWorld or Thingiverse listing found; QMK's `keyboards/printedpad` has firmware only). With no license, the original design is "all rights reserved". This is fine if no Prota geometry was copied into the v2 case (the description says it was rebuilt from scratch), but confirm that, or ask Prota Designs for permission, before publishing under MIT/CC BY.
