# Nicepad
The Nicepad is a complete remix of the [Printed Pad](https://protadesigns.com/products/printed-pad), which is a macropad that specializes in layering. There are 2 versions - a regular 6-keys and an XL with 9 keys.

## Pins

| Part | Pin |
|---|---|
| OLED SDA | GP2 |
| OLED SCL | GP3 |
| Layer key | GP7 |
| Left column top / bottom | GP8 / GP9 |
| Middle column top / bottom | GP11 / GP12 |
| Right column top / bottom | GP14 / GP15 |

Switches go between the pin and GND. OLED runs on 3.3V. USB VID:PID 0x5049:0x0001. This is the 9-key (`nicepadxl`) pinout without its bottom row. v1 used GP8 for the layer key and GP9–GP14 for the keys, so v1 builds must be rewired (or keep the v1 firmware).

* Keyboard Maintainer: [Hiddai](https://github.com/Biddai)
* 3D printed files, BOM and guide: [Github](https://github.com/Biddai/Nicepad)

Make example for this keyboard (after setting up your build environment):

    make nicepad:vial

Flashing example for this keyboard:

    make nicepad:vial:flash

See the [build environment setup](https://docs.qmk.fm/#/getting_started_build_tools) and the [make instructions](https://docs.qmk.fm/#/getting_started_make_guide) for more information. Brand new to QMK? Start with our [Complete Newbs Guide](https://docs.qmk.fm/#/newbs).

