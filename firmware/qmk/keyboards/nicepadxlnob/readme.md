# Nicepad XL Knob

9-key Nicepad with a layer key (the knob's push switch) and a rotary knob, RP2040-Zero, SSD1306 OLED (0.96" 128x64 with `vial`, 0.91" 128x32 with `vial_091`).

| Part | Pin |
|---|---|
| OLED SDA | GP2 |
| OLED SCL | GP3 |
| Knob CLK (A) | GP5 |
| Knob DT (B) | GP6 |
| Knob push = layer key | GP7 |
| Left column top / middle / bottom | GP8 / GP9 / GP10 |
| Middle column top / middle / bottom | GP11 / GP12 / GP13 |
| Right column top / middle / bottom | GP14 / GP15 / GP26 |

Switches go between the pin and GND. OLED runs on 3.3V. SW / DT / CLK are GP7 / GP6 / GP5, three pins in a row in the KY-040 header order. If the knob turns the wrong way, swap `pin_a` and `pin_b` in `keyboard.json`.

USB VID:PID 0x5049:0x0004. Same pins as `nicepadxl`, plus the encoder on GP5 / GP6. v1 had encoder B on GP4.

* Keyboard Maintainer: [Biddai](https://github.com/Biddai)

Build: `make nicepadxlnob:vial` (0.96") or `make nicepadxlnob:vial_091` (0.91")
