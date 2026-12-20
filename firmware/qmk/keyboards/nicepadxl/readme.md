# NicepadXL
The NicepadXL is a complete remix of the [Printed Pad](https://protadesigns.com/products/printed-pad), which is a macropad that specializes in layering. There are 2 versions - a regular 6-keys and an XL with 9 keys.
This is the 9-key variant.

## Pins

| Part | Pin |
|---|---|
| OLED SDA | GP2 |
| OLED SCL | GP3 |
| Layer key | GP7 |
| Left column top / middle / bottom | GP8 / GP9 / GP10 |
| Middle column top / middle / bottom | GP11 / GP12 / GP13 |
| Right column top / middle / bottom | GP14 / GP15 / GP26 |

Switches go between the pin and GND. OLED runs on 3.3V. USB VID:PID 0x5049:0x0003. Unchanged from v1.

* Keyboard Maintainer: [Hiddai](https://github.com/Biddai)
* 3D printed files, BOM and guide: [Github](https://github.com/Biddai/Nicepad)

Make example for this keyboard (after setting up your build environment):

    make nicepadxl:vial

Flashing example for this keyboard:

    make nicepadxl:vial:flash

See the [build environment setup](https://docs.qmk.fm/#/getting_started_build_tools) and the [make instructions](https://docs.qmk.fm/#/getting_started_make_guide) for more information. Brand new to QMK? Start with our [Complete Newbs Guide](https://docs.qmk.fm/#/newbs).

