/*
 * Shared bits for the NICE!PAD keymaps.
 * The knob keymaps define NICEPAD_KNOB before including the plain keymap, so
 * every layer gets a knob binding there and none on the no-knob boards.
 */
#pragma once

#include <behaviors.dtsi>
#include <dt-bindings/zmk/bt.h>
#include <dt-bindings/zmk/keys.h>

#ifdef NICEPAD_KNOB
/* clockwise, counter-clockwise */
#define NICEPAD_KNOB_BINDING(cw, ccw) sensor-bindings = <&inc_dec_kp cw ccw>;
#else
#define NICEPAD_KNOB_BINDING(cw, ccw)
#endif
