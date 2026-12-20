# Nicepad Knob

6-key Nicepad with a layer key (the knob's push switch) and a rotary knob, RP2040-Zero, SSD1306 OLED (0.96" 128x64 with `vial`, 0.91" 128x32 with `vial_091`).

| Part | Pin |
|---|---|
| OLED SDA | GP2 |
| OLED SCL | GP3 |
| Knob CLK (A) | GP5 |
| Knob DT (B) | GP6 |
| Knob push = layer key | GP7 |
| Left column top / bottom | GP8 / GP9 |
| Middle column top / bottom | GP11 / GP12 |
| Right column top / bottom | GP14 / GP15 |

Switches go between the pin and GND. OLED runs on 3.3V. SW / DT / CLK are GP7 / GP6 / GP5, three pins in a row in the KY-040 header order. If the knob turns the wrong way, swap `pin_a` and `pin_b` in `keyboard.json`.

USB VID:PID 0x5049:0x0002. Same pins as `nicepad` (the 6-key is the 9-key without its bottom row), plus the encoder on GP5 / GP6. Earlier builds of this firmware had the middle and right columns on GP10 / GP11 and GP12 / GP13.

Build: `make nicepadknob:vial` (0.96") or `make nicepadknob:vial_091` (0.91")
