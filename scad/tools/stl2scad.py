#!/usr/bin/env python3
"""
stl2scad.py - embed the NICE!PAD v2 case STLs into one self-contained
OpenSCAD Customizer file (for MakerWorld Parametric Model Maker / Bambu Studio).

Input layout:   <cad>/<variant>/<part>.stl
                variant = {6k,9k}-{knob,noknob}-{091,096}-{wired,wireless}
Output:         <out> (default scad/nicepad_v2.scad)
                <manifest> (default scad/build/manifest.json, used by verify.py)

What it does
  * loads every STL, strips zero-volume internal sheets left by Fusion's
    tessellation (cad/tools/clean_stl.py, the same step as orient_stls.py)
    and rotates it into its print orientation from
    cad/orientation.json (shared with cad/tools/orient_stls.py, which writes
    the matching cad/<variant>/print/<part>.stl copies), then welds vertices on a grid of --quant mm (default 0.001),
    drops degenerate/duplicate triangles
  * moves each mesh so its bounding-box minimum sits at the origin and puts it
    in a canonical order, then hashes it: identical parts shared by several
    variants (even if they sit at different positions) are emitted only once
  * optional decimation (--max-dev MM) via fast_simplification: each unique
    mesh is reduced as far as it can while staying within MM of the exact
    surface, watertight, and within 0.1 % volume; deviation is reported
  * writes integer coordinates (units of --quant mm) inside scale(), which is
    the most compact plain-text polyhedron encoding

Usage
  python stl2scad.py                       # defaults relative to this repo
  python stl2scad.py --cad DIR --out FILE  # e.g. for testing with dummy STLs
"""
import argparse
import hashlib
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
SCAD_DIR = HERE.parent
REPO = SCAD_DIR.parent

sys.path.insert(0, str(REPO / "cad" / "tools"))
from orient_stls import load_clean, load_orientation, rotation_for  # noqa: E402

VARIANT_RE = re.compile(r"^(6k|9k)-(knob|noknob)-(091|096)-(wired|wireless)$")
ALL_VARIANTS = [f"{k}-{n}-{o}-{w}"
                for k in ("6k", "9k") for n in ("knob", "noknob")
                for o in ("091", "096") for w in ("wired", "wireless")]

# Friendly labels for the "part" dropdown; unknown names get Title Case.
PART_LABELS = {
    "top": "Top case",
    "top_case": "Top case",
    "bottom": "Bottom case",
    "bottom_case": "Bottom case",
    "case": "Case",
    "plate": "Switch plate",
    "switch_plate": "Switch plate",
    "oled_retainer": "OLED retainer",
    "oled_cover": "OLED cover",
    "oled_window": "OLED window",
    "knob": "Knob",
    "encoder_knob": "Encoder knob",
    "lid": "Lid",
    "battery_cover": "Battery cover",
    "switch_cap": "Power switch cap",
    "feet": "Feet",
}


def label_for(part):
    return PART_LABELS.get(part, part.replace("_", " ").replace("-", " ").title())


# ---------------------------------------------------------------- meshes

def load_quantized(path, q, R=None):
    """Load an STL, strip zero-volume sheets (clean_stl, same as the print/
    copies), rotate it by R (print orientation)
    -> (int vertices, faces, source mesh, n dropped, min corner mm, clean report)."""
    src, crep = load_clean(path)
    v = np.asarray(src.vertices, dtype=np.float64)
    if R is not None:
        v = v @ np.asarray(R, dtype=np.float64).T
    f = np.asarray(src.faces, dtype=np.int64)
    vmin = v.min(axis=0)  # translate before rounding so shifted copies hash equal
    qi = np.round((v - vmin) / q).astype(np.int64)
    uniq, inv = np.unique(qi, axis=0, return_inverse=True)  # sorted, welded
    inv = inv.reshape(-1)
    f = inv[f]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    dropped = int((~ok).sum())
    f = f[ok]
    return uniq, f, src, dropped, vmin, crep


def canonical(vi, f):
    """Translate to min-corner origin, drop unused verts, canonical ordering."""
    used = np.unique(f)
    remap = -np.ones(len(vi), dtype=np.int64)
    remap[used] = np.arange(len(used))
    vi = vi[used]
    f = remap[f]
    offset = vi.min(axis=0)
    vi = vi - offset
    # vertices are already lexicographically sorted (np.unique) and the
    # translation keeps that order. Rotate faces so smallest index is first
    # (keeps winding), then sort faces and drop exact duplicates.
    r = np.argmin(f, axis=1)
    idx = (np.arange(3)[None, :] + r[:, None]) % 3
    f = np.take_along_axis(f, idx, axis=1)
    f = np.unique(f, axis=0)
    return vi, f, offset


def mesh_hash(vi, f):
    h = hashlib.sha1()
    h.update(np.ascontiguousarray(vi, dtype=np.int64).tobytes())
    h.update(b"|")
    h.update(np.ascontiguousarray(f, dtype=np.int64).tobytes())
    return h.hexdigest()


def requantize(v_mm, f, q):
    """float mesh (already min-at-origin) -> welded int mesh without degenerates."""
    qi = np.round(v_mm / q).astype(np.int64)
    vi, inv = np.unique(qi, axis=0, return_inverse=True)
    f = inv.reshape(-1)[f]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    return vi, f[ok]


def deviation(a, b, n=30000):
    """Two-sided max distance between surfaces (vertices + samples)."""
    pa = np.vstack([a.vertices, a.sample(n)])
    pb = np.vstack([b.vertices, b.sample(n)])
    d1 = trimesh.proximity.closest_point(b, pa)[1].max()
    d2 = trimesh.proximity.closest_point(a, pb)[1].max()
    return float(max(d1, d2))


def decimate_within(vi, f, q, max_dev, min_faces):
    """Strongest reduction whose result stays within max_dev mm of the exact
    mesh, is watertight and keeps volume within 0.1 %. Returns (vi, f, dev)."""
    if len(f) < min_faces:
        return vi, f, 0.0
    try:
        import fast_simplification
    except ImportError:
        sys.exit("decimation needs: pip install fast_simplification")
    exact = trimesh.Trimesh(vi * q, f, process=False)
    for ratio in (0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1):
        v2, f2 = fast_simplification.simplify(
            np.asarray(exact.vertices, np.float64), np.asarray(f, np.int64),
            target_reduction=ratio)
        vi2, f2 = requantize(np.asarray(v2), np.asarray(f2, np.int64), q)
        cand = trimesh.Trimesh(vi2 * q, f2, process=False)
        if not (cand.is_watertight and cand.is_winding_consistent):
            continue
        if abs(cand.volume - exact.volume) > 0.001 * abs(exact.volume):
            continue
        dev = deviation(exact, cand)
        if dev <= max_dev:
            return vi2, f2, dev
    return vi, f, 0.0


# ---------------------------------------------------------------- emit

def fmt_list(rows):
    return ",".join("[" + ",".join(map(str, r)) + "]" for r in rows.tolist())


def emit_mesh(i, vi, f):
    # OpenSCAD wants faces clockwise seen from outside: reverse STL winding.
    f = f[:, ::-1]
    return (f"module nicepad_mesh_{i}()scale(nicepad_q())polyhedron("
            f"points=[{fmt_list(vi)}],\nfaces=[{fmt_list(f)}],convexity=10);\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cad", type=Path, default=REPO / "cad")
    ap.add_argument("--out", type=Path, default=SCAD_DIR / "nicepad_v2.scad")
    ap.add_argument("--template", type=Path,
                    default=SCAD_DIR / "templates" / "nicepad_v2.scad.in")
    ap.add_argument("--manifest", type=Path, default=None,
                    help="default: <out dir>/build/manifest.json")
    ap.add_argument("--quant", type=float, default=0.001,
                    help="vertex grid in mm (default 0.001)")
    ap.add_argument("--max-dev", type=float, default=0.0,
                    help="allow decimation up to this surface deviation in mm "
                         "(default 0 = exact meshes, no decimation)")
    ap.add_argument("--decimate-min-faces", type=int, default=5000,
                    help="only try to decimate meshes with at least this many faces")
    ap.add_argument("--max-mb", type=float, default=0.0,
                    help="warn (non-zero exit) if output exceeds this size")
    ap.add_argument("--repo-url", default="https://github.com/<user>/Nicepad-v2")
    ap.add_argument("--orientation", type=Path, default=None,
                    help="print orientations (default: <cad>/orientation.json)")
    args = ap.parse_args()

    t0 = time.time()
    q = args.quant
    manifest_path = args.manifest or (args.out.parent / "build" / "manifest.json")

    variants = {}
    for d in sorted(p for p in args.cad.iterdir() if p.is_dir()):
        if not VARIANT_RE.match(d.name):
            print(f"skip folder {d.name} (not a variant name)")
            continue
        stls = sorted({p.resolve() for p in d.iterdir() if p.suffix.lower() == ".stl"})
        if stls:
            variants[d.name] = stls
    if not variants:
        sys.exit(f"no <variant>/<part>.stl found under {args.cad}")

    meshes = []          # unique: dict(vi, f, hash, size)
    by_hash = {}
    table = {}           # variant -> list of [part, mesh_id]
    orient_path = args.orientation or (args.cad / "orientation.json")
    rots, _ = load_orientation(orient_path)
    manifest = {"quant": q, "decimate": args.max_dev,
                "orientation": str(orient_path.resolve()), "entries": []}
    total_dropped = 0
    max_dev = 0.0

    for var, stls in variants.items():
        rows = []
        for stl in stls:
            part = stl.stem.lower()
            R = rotation_for(rots, part)
            vi, f, src, dropped, vmin, crep = load_quantized(stl, q, R)
            total_dropped += dropped
            vi, f, offset = canonical(vi, f)
            h = mesh_hash(vi, f)
            if h not in by_hash:
                chk = trimesh.Trimesh(vi * q, f, process=False)
                by_hash[h] = len(meshes)
                meshes.append(dict(vi=vi, f=f, hash=h,
                                   size=(vi.max(axis=0) * q).tolist(),
                                   watertight=bool(chk.is_watertight),
                                   winding=bool(chk.is_winding_consistent),
                                   used_by=[]))
            mid = by_hash[h]
            meshes[mid]["used_by"].append(f"{var}/{part}")
            rows.append([part, mid])
            manifest["entries"].append(dict(
                variant=var, part=part, stl=str(stl.resolve()),
                print_stl=str((stl.parent / "print" / stl.name).resolve()),
                rotation=np.round(R, 12).tolist(), mesh=mid,
                offset_mm=(vmin + offset * q).tolist(), dropped_faces=dropped,
                cleaned_faces=crep["removed"]))
            if crep["changed"]:
                print(f"cleaned {var}/{part}: -{crep['removed']} tris (zero-volume sheet), "
                      f"volume {crep['vol_after'] - crep['vol_before']:+.4f} mm3")
            elif crep["nonmanifold_edges"]:
                print(f"WARNING {var}/{part}: {crep['status']}")
        # biggest footprint first: better shelf packing
        rows.sort(key=lambda r: -(meshes[r[1]]["size"][0] * meshes[r[1]]["size"][1]))
        table[var] = rows

    # ------------------------------------------------ optional decimation
    # (done per unique mesh, so shared parts stay shared)
    if args.max_dev > 0:
        for i, m in enumerate(meshes):
            n0 = len(m["f"])
            vi, f, dev = decimate_within(m["vi"], m["f"], q, args.max_dev,
                                         args.decimate_min_faces)
            if len(f) != n0:
                print(f"mesh {i}: {n0} -> {len(f)} faces, deviation {dev:.4f} mm")
                vi, f, _ = canonical(vi, f)
                m.update(vi=vi, f=f, decimation_dev_mm=dev)
                max_dev = max(max_dev, dev)

    # ------------------------------------------------ build the .scad
    parts_all = sorted({p for rows in table.values() for p, _ in rows})
    opts = ["all:All parts - one plate"] + [f"{p}:{label_for(p)}" for p in parts_all]
    part_options = "[" + ", ".join(opts) + "]"

    data = [f"function nicepad_q() = {q:g};\n"]
    data.append("function nicepad_variants() = [\n" + ",\n".join(
        f'  ["{v}", [' + ", ".join(f'["{p}", {m}]' for p, m in rows) + "]]"
        for v, rows in table.items()) + "\n];\n")
    data.append("function nicepad_mesh_size() = [\n" + ",\n".join(
        "  [" + ", ".join(f"{s:.3f}" for s in m["size"]) + "]" for m in meshes)
        + "\n];\n")
    disp = ["module nicepad_mesh(id) {"]
    for i in range(len(meshes)):
        kw = "if" if i == 0 else "else if"
        disp.append(f"  {kw} (id == {i}) nicepad_mesh_{i}();")
    disp.append("}\n")
    data.append("\n".join(disp))
    for i, m in enumerate(meshes):
        data.append(f"// mesh {i}: {len(m['f'])} faces, used by "
                    + ", ".join(m["used_by"]) + "\n")
        data.append(emit_mesh(i, m["vi"], m["f"]))

    missing = [v for v in ALL_VARIANTS if v not in table]
    info = (f"Generated {time.strftime('%Y-%m-%d %H:%M')} from {len(variants)} variants, "
            f"{sum(len(r) for r in table.values())} parts, {len(meshes)} unique meshes.")
    tpl = args.template.read_text(encoding="utf-8")
    out = (tpl.replace("{{REPO_URL}}", args.repo_url)
              .replace("{{GENERATED_INFO}}", info)
              .replace("{{PART_OPTIONS}}", part_options)
              .replace("{{DATA}}", "".join(data)))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(out, encoding="utf-8", newline="\n")
    manifest["meshes"] = [dict(id=i, hash=m["hash"], faces=int(len(m["f"])),
                               vertices=int(len(m["vi"])), size_mm=m["size"],
                               watertight=m["watertight"],
                               decimation_dev_mm=m.get("decimation_dev_mm", 0.0),
                               winding_consistent=m["winding"],
                               used_by=m["used_by"]) for i, m in enumerate(meshes)]
    manifest["missing_variants"] = missing
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=1), encoding="utf-8")

    # ------------------------------------------------ report
    mb = args.out.stat().st_size / 1e6
    print(f"\n{'id':>3} {'faces':>7} {'verts':>7} {'size mm (x,y,z)':>26} wt  used by")
    for i, m in enumerate(meshes):
        s = "{:.1f},{:.1f},{:.1f}".format(*m["size"])
        print(f"{i:>3} {len(m['f']):>7} {len(m['vi']):>7} {s:>26} "
              f"{'ok' if m['watertight'] and m['winding'] else 'NO'}  "
              + ", ".join(m["used_by"]))
    nparts = sum(len(r) for r in table.values())
    print(f"\nvariants: {len(variants)}/16   parts: {nparts}   unique meshes: {len(meshes)}")
    if missing:
        print("missing variants: " + ", ".join(missing))
    print(f"quantisation grid {q} mm (max vertex shift {q * 3 ** .5 / 2:.4f} mm); "
          f"degenerate faces dropped: {total_dropped}")
    if args.max_dev:
        print(f"decimation allowed up to {args.max_dev} mm: "
              f"max surface deviation used {max_dev:.4f} mm")
    print(f"wrote {args.out} ({mb:.2f} MB) and {manifest_path} in {time.time() - t0:.1f}s")
    bad = [i for i, m in enumerate(meshes) if not (m["watertight"] and m["winding"])]
    if bad:
        print(f"WARNING: meshes not watertight/consistent after welding: {bad}")
    if args.max_mb and mb > args.max_mb:
        print(f"WARNING: output {mb:.2f} MB exceeds --max-mb {args.max_mb}")
        sys.exit(2)


if __name__ == "__main__":
    main()
