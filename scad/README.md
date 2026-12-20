# NICE!PAD v2 OpenSCAD customizer

`nicepad_v2.scad` is **generated**. It is one self-contained file for MakerWorld's
Parametric Model Maker, Bambu Studio and the OpenSCAD Customizer. Its options:
keys 6/9, knob, OLED 0.91/0.96, wireless, part, spacing, plate size.

## Regenerate

Requires Python with `numpy`, `scipy`, `trimesh`, plus `fast_simplification`
if you decimate. You also need OpenSCAD; a recent nightly is recommended
because it matches the MakerWorld Manifold backend.

One command does everything, from the raw Fusion exports to a verified file.
Re-run it whenever the STLs in `cad/<variant>/` are re-exported:

```sh
python scad/tools/build_all.py           # clean + orient -> stl2scad -> verify, stops at the first failure
python scad/tools/build_all.py --skip-verify      # without the OpenSCAD renders
python scad/tools/build_all.py --max-dev 0.02     # if the file gets too big for MakerWorld (see PMM_NOTES.md)
```

The same steps one at a time:

```sh
python cad/tools/orient_stls.py          # cleans + orients -> cad/<variant>/print/<part>.stl
python scad/tools/stl2scad.py --repo-url https://github.com/Biddai/Nicepad-v2
                                         # reads cad/<variant>/<part>.stl, cleans, rotates per cad/orientation.json -> scad/nicepad_v2.scad
python scad/tools/verify.py              # renders every variant/part and compares with the print/ STLs
```

The raw `cad/<variant>/<part>.stl` files are never modified. Both
`orient_stls.py` and `stl2scad.py` pass every mesh through
`cad/tools/clean_stl.py` first. It strips zero-volume internal sheets that
Fusion's tessellation can leave behind; the wireless bottoms have one, a
buried coincident cone-face pair. A sheet is only removed if the result is
watertight and the volume is unchanged (within 0.01 mm³, or tolerance × sheet
area for a verified double-sided sheet). Parts that are already watertight
pass through untouched. To check a single STL:
`python cad/tools/clean_stl.py cad/<variant>/bottom.stl`.

* `templates/nicepad_v2.scad.in`: header, Customizer parameters and layout
  code. Edit this file, not the generated one.
* `../cad/tools/clean_stl.py`: the mesh clean-up step (see above).
* `../cad/orientation.json`: print orientation per part type (derived from the
  v1 Bambu Studio projects). Both `orient_stls.py` and `stl2scad.py` read it.
* `build/manifest.json`: maps each variant/part to its mesh, with the original
  position and mesh stats.
* `PMM_NOTES.md`: MakerWorld constraints and the reasoning behind the design.
