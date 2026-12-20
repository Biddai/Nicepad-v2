# MakerWorld Parametric Model Maker (PMM): constraints for NICE!PAD v2

Researched 2026-12-19. Bambu has no single official spec page. Facts come from
Bambu release posts on forum.bambulab.com, staff replies, and a community-kept
unofficial docs site. Each item says how sure it is.

## Constraints that matter for this project

| Topic | What we know | Confidence | Source |
|---|---|---|---|
| Engine | Recent OpenSCAD dev build with the **Manifold** backend ("Rendering Polygon Mesh using Manifold" in PMM logs). Pinned commits listed: `b550957` (manifold on, 2025-03), `c8fbef0` (v1.1.0). | staff-confirmed | [1], [2] |
| Render timeout | About **10 s** per generation. Heavy scripts that render locally can still time out. | community-observed | [3], [4] |
| Single file | Local `include`/`use` trees are **not** supported. Inline everything into one `.scad`. Several configurable `.scad` files can be attached to one model, but each is customized on its own. | staff-confirmed | [4], [5], [6] |
| Libraries | Bundled: BOSL2, UB, KeyV2, gridfinity-rebuilt, threads-scad, Getriebe, knurledFinishLib_v2. (Not needed here.) | official / community | [2] |
| Uploaded assets | Only `default.png` / `default.svg` / `default.stl`, one of each, so per-variant STLs **cannot** be imported. That is why the meshes are embedded as `polyhedron()`. | official release notes | [4], [7] |
| Customizer syntax | "Mainly follows the OpenSCAD Customizer manual": `/* [Tab] */` groups, `/* [Hidden] */`, `// [a:Label, b:Label]` dropdowns, `// [min:step:max]` sliders, booleans as checkboxes, and the comment line above a parameter as its description. PMM extras: `// color` (hex string) and `// font`. `// preview[...]` is **not** supported. | staff-confirmed (partial) | [2], [4] |
| Plate size / auto-arrange | Generation **fails if the model does not fit the plate** (since v0.9). Staff: largest working footprint about **240 x 235 mm**; 240 x 240 failed with auto-arrange. This is why `plate_size` defaults to 235. | staff-confirmed | [8] |
| Multi-color | `color()` is carried into the 3MF (v0.9.0). Bambu Studio may flag OpenSCAD 3MFs as "multiple volumes". | official / community | [9], [10] |
| Multi-plate | Modules `mw_plate_1()`, `mw_plate_2()`, ... each become a plate in the 3MF. `mw_assembly_view()` is preview only. Empty plates are dropped. **With multi-plate, users cannot download STL.** Bambu suggests publishing a second script for STL. | official release notes | [8] |
| File size | **No published limit** for the `.scad` file. MakerWorld lists 250 MB combined models / 150 MB per print profile for raw uploads. In practice the 10 s timeout is the binding limit, because OpenSCAD must parse the whole embedded mesh on every generation. | community | [11] |

## What this means for `nicepad_v2.scad`

* One self-contained file. Every mesh is written once (deduplicated across
  variants) as an integer-coordinate `polyhedron()` inside `scale(0.001)`.
* Data tables are *functions*. OpenSCAD evaluates top-level variables in order,
  so a table defined after the main code would otherwise be undefined.
* **Parse-time budget.** Measured locally with OpenSCAD 2026.12.19 + Manifold:
  a 75 MB file (2.6 M triangles) took about 11 s to render one part. That is
  roughly 0.15 s/MB, almost all of it parsing. To stay well inside the 10 s PMM
  budget, aim for **at most 20 to 25 MB** (about 0.7 to 0.8 M unique triangles,
  about 29 bytes per triangle). If the real exports are bigger, use
  `stl2scad.py --max-dev 0.02` (error-bounded decimation), or split the model
  into two configurable files (6-key and 9-key).
* "All parts" is one plate with shelf packing inside `plate_size` and an echo
  warning if it overflows. It produces one merged STL/3MF object: in Bambu
  Studio use *Split to objects* to arrange the parts. A multi-plate
  (`mw_plate_N`) version is possible, but it would remove STL download, so it
  is not used.
* Invalid or missing combinations echo a `NICE!PAD v2 WARNING` and generate
  nothing. PMM then reports an empty model instead of printing the wrong part.

## Sources

1. PMM model times out (manifold in log, 10 s): https://forum.bambulab.com/t/parametric-model-maker-model-times-out-help/211145
2. Unofficial PMM OpenSCAD docs: API / feature reference: https://nelsonjchen.github.io/unofficial-makerworld-parametric-model-maker-openscad-docs/pmm-openscad-api/ , https://nelsonjchen.github.io/unofficial-makerworld-parametric-model-maker-openscad-docs/feature-reference/
3. PMM review & feedback thread: https://forum.bambulab.com/t/parametric-model-maker-review-and-feedback/75758
4. Unofficial docs: gotchas / compatibility rules: https://nelsonjchen.github.io/unofficial-makerworld-parametric-model-maker-openscad-docs/gotchas/ , https://nelsonjchen.github.io/unofficial-makerworld-parametric-model-maker-openscad-docs/compatibility-rules/
5. PMM support for includes: https://forum.bambulab.com/t/parametric-model-maker-support-for-includes/150680
6. Create customizable models using PMM: https://forum.bambulab.com/t/create-customizable-models-on-maker-world-using-parametric-model-maker/156334
7. Referencing static resources: https://forum.bambulab.com/t/openscad-on-makerworld-referencing-static-resources-and-3mf-settings/134746/1
8. PMM v0.10.0 Multi-plate 3MF: https://forum.bambulab.com/t/parametric-model-maker-v0-10-0-multi-plate-3mf-generation/144618
9. PMM v0.9.0 Multi-color: https://forum.bambulab.com/t/paramatric-model-maker-v0-9-0-support-multi-color-modeling/100160
10. PMM OpenSCAD 3MF export issues: https://forum.bambulab.com/t/parametric-model-maker-openscad-3mf-export/235826
11. Max raw model / profile size: https://forum.bambulab.com/t/max-raw-model-and-print-profile-file-size-limit-too-low/64114
