#!/usr/bin/env python3
"""
verify.py - render every variant/part of nicepad_v2.scad with the OpenSCAD CLI
and compare the exported STL against the print-oriented copy of the source STL
(cad/<variant>/print/<part>.stl, written by cad/tools/orient_stls.py with the
same cad/orientation.json that stl2scad.py applies).

Checks per variant/part (manifest from stl2scad.py):
  * volume within --vol-tol (default 0.5 %)
  * bounding-box dimensions within --bbox-tol mm (default 0.05)
  * max vertex deviation (source <-> exported, after aligning bbox minimum)
  * exported mesh watertight
Plus, per variant, part="all" renders and its volume equals the sum of parts.

Usage
  python verify.py                         # defaults: scad/nicepad_v2.scad
  python verify.py --scad F --manifest M   # e.g. dummy test run
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
SCAD_DIR = HERE.parent
CANDIDATES = [
    r"C:\Program Files\OpenSCAD (Nightly)\openscad.com",
    r"C:\Program Files\OpenSCAD\openscad.com",
    "openscad",
]


def find_openscad(explicit):
    for c in ([explicit] if explicit else []) + CANDIDATES:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit("OpenSCAD not found; pass --openscad")


def defines(variant, part):
    k, n, o, w = variant.split("-")
    return ["-D", f"keys={k[0]}", "-D", f"knob={'true' if n == 'knob' else 'false'}",
            "-D", f"oled={o[0]}.{o[1:]}",
            "-D", f"wireless={'true' if w == 'wireless' else 'false'}",
            "-D", f'part="{part}"']


def render(osc, scad, variant, part, out, backend):
    cmd = [osc, "-o", str(out), "--export-format", "binstl"]
    if backend:
        cmd += ["--backend", backend]
    cmd += defines(variant, part) + [str(scad)]
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r, time.time() - t


def load(p):
    m = trimesh.load_mesh(p, process=True)
    if isinstance(m, trimesh.Scene):
        m = m.dump(concatenate=True)
    return m


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scad", type=Path, default=SCAD_DIR / "nicepad_v2.scad")
    ap.add_argument("--manifest", type=Path, default=None)
    ap.add_argument("--openscad", default=None)
    ap.add_argument("--backend", default="Manifold",
                    help="OpenSCAD 3D backend (Manifold like MakerWorld; '' = default)")
    ap.add_argument("--vol-tol", type=float, default=0.005)
    ap.add_argument("--bbox-tol", type=float, default=0.05)
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    ap.add_argument("--keep", type=Path, default=None, help="keep rendered STLs here")
    ap.add_argument("--no-all", action="store_true", help="skip part=all renders")
    args = ap.parse_args()

    osc = find_openscad(args.openscad)
    manifest = json.loads((args.manifest or args.scad.parent / "build" / "manifest.json")
                          .read_text(encoding="utf-8"))
    workdir = args.keep or Path(tempfile.mkdtemp(prefix="nicepad_verify_"))
    workdir.mkdir(parents=True, exist_ok=True)
    print(f"OpenSCAD: {osc}  backend: {args.backend or 'default'}  out: {workdir}")

    def check_part(e):
        out = workdir / f"{e['variant']}__{e['part']}.stl"
        r, dt = render(osc, args.scad, e["variant"], e["part"], out, args.backend)
        row = dict(variant=e["variant"], part=e["part"], mesh=e["mesh"], secs=dt)
        if r.returncode != 0 or not out.exists():
            row.update(ok=False, err=(r.stderr or "")[-400:])
            return row
        ref = e.get("print_stl")
        if not ref or not Path(ref).exists():
            row.update(ok=False, err=f"missing print-oriented STL {ref}; "
                                     "run cad/tools/orient_stls.py first")
            return row
        src, got = load(ref), load(out)
        vs, vg = abs(src.volume), abs(got.volume)
        bs = src.bounds[1] - src.bounds[0]
        bg = got.bounds[1] - got.bounds[0]
        a = src.vertices - src.bounds[0]
        b = got.vertices - got.bounds[0]
        dev = max(cKDTree(b).query(a)[0].max(), cKDTree(a).query(b)[0].max())
        vol_err = abs(vg - vs) / vs if vs else float("inf")
        bbox_err = float(np.abs(bg - bs).max())
        tol_dev = max(args.bbox_tol, 10 * manifest.get("quant", 0.001))
        if manifest.get("decimate"):
            tol_dev = float("inf")  # vertices move by design; volume/bbox still checked
        row.update(vol_src=vs, vol_out=vg, vol_err=vol_err, bbox_err=bbox_err,
                   dev=float(dev), watertight=bool(got.is_watertight),
                   warn="WARNING" in (r.stderr or ""),
                   ok=bool(vol_err <= args.vol_tol and bbox_err <= args.bbox_tol
                           and dev <= tol_dev and got.is_watertight))
        return row

    def check_all(variant, parts):
        out = workdir / f"{variant}__all.stl"
        r, dt = render(osc, args.scad, variant, "all", out, args.backend)
        row = dict(variant=variant, secs=dt)
        if r.returncode != 0 or not out.exists():
            row.update(ok=False, err=(r.stderr or "")[-400:])
            return row
        got = load(out)
        expect = sum(p["vol_src"] for p in parts if "vol_src" in p)
        ext = got.bounds[1] - got.bounds[0]
        row.update(vol_out=float(abs(got.volume)), vol_expect=expect,
                   vol_err=abs(abs(got.volume) - expect) / expect if expect else 1,
                   extent=ext.tolist(), warn="WARNING" in (r.stderr or ""))
        row["ok"] = bool(row["vol_err"] <= args.vol_tol)
        return row

    t0 = time.time()
    with ThreadPoolExecutor(args.jobs) as ex:
        rows = list(ex.map(check_part, manifest["entries"]))
    print(f"\n{'variant':<24}{'part':<16}{'mesh':>4}{'vol mm3':>12}{'vol err':>9}"
          f"{'bbox err':>10}{'max dev':>9}{'secs':>6}  result")
    for r in rows:
        if "vol_err" in r:
            print(f"{r['variant']:<24}{r['part']:<16}{r['mesh']:>4}{r['vol_src']:>12.1f}"
                  f"{r['vol_err']:>9.4%}{r['bbox_err']:>10.4f}{r['dev']:>9.4f}"
                  f"{r['secs']:>6.1f}  {'PASS' if r['ok'] else 'FAIL'}")
        else:
            print(f"{r['variant']:<24}{r['part']:<16}{r['mesh']:>4}  RENDER FAILED: {r['err']}")

    all_rows = []
    if not args.no_all:
        variants = sorted({e["variant"] for e in manifest["entries"]})
        with ThreadPoolExecutor(args.jobs) as ex:
            all_rows = list(ex.map(
                lambda v: check_all(v, [r for r in rows if r["variant"] == v]), variants))
        print(f"\n{'variant (part=all)':<24}{'vol err':>9}{'layout x*y mm':>16}{'secs':>6}  result")
        for r in all_rows:
            if "vol_err" in r:
                lay = "{:.0f}x{:.0f}".format(*r["extent"][:2])
                print(f"{r['variant']:<24}{r['vol_err']:>9.4%}{lay:>16}{r['secs']:>6.1f}  "
                      f"{'PASS' if r['ok'] else 'FAIL'}{'  (plate warning)' if r['warn'] else ''}")
            else:
                print(f"{r['variant']:<24}  RENDER FAILED: {r['err']}")

    npass = sum(r["ok"] for r in rows) + sum(r["ok"] for r in all_rows)
    ntot = len(rows) + len(all_rows)
    slow = max([r["secs"] for r in rows + all_rows] or [0])
    print(f"\n{npass}/{ntot} checks passed in {time.time() - t0:.0f}s "
          f"(slowest single render {slow:.1f}s)")
    (workdir / "verify_results.json").write_text(
        json.dumps(dict(parts=rows, all=all_rows), indent=1), encoding="utf-8")
    sys.exit(0 if npass == ntot else 1)


if __name__ == "__main__":
    main()
