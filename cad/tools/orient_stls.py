#!/usr/bin/env python3
"""
orient_stls.py - write print-oriented copies of the NICE!PAD v2 case STLs.

Reads   cad/<variant>/<part>.stl        (Fusion component frame, untouched)
Writes  cad/<variant>/print/<part>.stl  (cleaned by clean_stl.clean_mesh,
                                         rotated per cad/orientation.json,
                                         lowest point on z=0, centred in XY)

Cleaning strips zero-volume internal sheets that Fusion's tessellation can
leave behind (all wireless bottoms have one). Parts that are already
watertight are not touched. The table shows the triangles removed and the
volume before/after; a part with non-manifold edges that cannot be cleaned
safely is written uncleaned and counted as a warning.

The rotation per part type comes from cad/orientation.json (derived from the
v1 Bambu Studio projects, see the comment there). It is the same for every
variant. For each part the script reports the bed contact area (facets lying
on z=0) and warns if the measured deck tilt of a re-export differs from
orientation.json, or if a part type has no entry (it is then left unrotated).

stl2scad.py imports load_orientation()/rotation_for()/load_clean() from this
file, so the customizer and the print/ STLs always share one definition.

Usage
  python cad/tools/orient_stls.py                 # all variants
  python cad/tools/orient_stls.py --cad DIR       # other cad folder
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from clean_stl import clean_mesh  # noqa: E402

CAD = HERE.parent
VARIANT_RE = re.compile(r"^(6k|9k)-(knob|noknob)-(091|096)-(wired|wireless)$")
TILT_TOL_DEG = 0.02


def _axis_rot(axis, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    # snap exact multiples of 90 deg so flips stay exact
    if abs(deg % 90) < 1e-9:
        c, s = round(c), round(s)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)
    if axis == "z":
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
    raise ValueError(f"bad axis {axis!r}")


def load_orientation(path=None):
    """-> (dict part -> 3x3 rotation, raw json)."""
    path = Path(path) if path else CAD / "orientation.json"
    cfg = json.loads(path.read_text(encoding="utf-8"))
    tilt = float(cfg["deck_tilt_deg"])
    rots = {}
    for part, spec in cfg["parts"].items():
        R = np.eye(3)
        for axis, deg in spec["steps"]:
            if isinstance(deg, str):
                sign = -1.0 if deg.startswith("-") else 1.0
                if deg.lstrip("+-") != "deck_tilt":
                    raise ValueError(f"{part}: unknown angle {deg!r}")
                deg = sign * tilt
            R = _axis_rot(axis, float(deg)) @ R
        rots[part] = R
    return rots, cfg


def rotation_for(rots, part, warn=print):
    if part not in rots:
        warn(f"WARNING: no orientation for part '{part}' in orientation.json; left as exported")
        return np.eye(3)
    return rots[part]


def measure_tilt(mesh):
    """Area-weighted deck tilt (deg) of faces whose normal is ~3.4 deg off +-Z about Y."""
    n, a = mesh.face_normals, mesh.area_faces
    out = []
    for sgn in (1, -1):
        ref = np.array([0.06 * sgn, 0, sgn]) / np.hypot(0.06, 1)
        sel = n @ ref > 0.9999
        if a[sel].sum() < 50:
            continue
        nn = (n[sel] * a[sel, None]).sum(0)
        out.append(np.degrees(np.arctan2(sgn * nn[0], sgn * nn[2])))
    return float(np.mean(out)) if out else None


def bed_contact(mesh, tol=0.02):
    """Area (mm^2) of facets lying on z = zmin and facing down."""
    tri = mesh.triangles
    z0 = mesh.bounds[0, 2]
    sel = (tri[:, :, 2].max(axis=1) < z0 + tol) & (mesh.face_normals[:, 2] < -0.999)
    return float(mesh.area_faces[sel].sum())


def largest_flat(mesh):
    """(area, unit normal) of the largest group of coplanar-direction facets."""
    q = np.round(mesh.face_normals * 200) / 200
    keys, inv = np.unique(q, axis=0, return_inverse=True)
    ar = np.bincount(inv.ravel(), weights=mesh.area_faces)
    i = int(np.argmax(ar))
    return float(ar[i]), keys[i]


def load_clean(path):
    """Load a raw STL and strip zero-volume sheets -> (mesh, clean report)."""
    src = trimesh.load_mesh(path, process=False)
    if isinstance(src, trimesh.Scene):
        src = src.dump(concatenate=True)
    return clean_mesh(src)


def orient_mesh(mesh, R):
    """Rotate, put on the bed and centre in XY. Returns a new mesh."""
    m = mesh.copy()
    T = np.eye(4)
    T[:3, :3] = R
    m.apply_transform(T)
    b = m.bounds
    m.apply_translation([-(b[0, 0] + b[1, 0]) / 2, -(b[0, 1] + b[1, 1]) / 2, -b[0, 2]])
    return m


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cad", type=Path, default=CAD)
    ap.add_argument("--orientation", type=Path, default=None,
                    help="default: <cad>/orientation.json")
    args = ap.parse_args()

    rots, cfg = load_orientation(args.orientation or args.cad / "orientation.json")
    tilt_cfg = float(cfg["deck_tilt_deg"])
    warnings = 0
    print(f"{'variant':<24}{'part':<15}{'size x*y*z mm':>22}{'bed mm2':>9}"
          f"{'largest flat':>13}  {'tilt':<9}{'tris rm':>8}{'vol before':>13}{'vol after':>13}")
    cleaned = []
    for d in sorted(p for p in args.cad.iterdir() if p.is_dir()):
        if not VARIANT_RE.match(d.name):
            continue
        out_dir = d / "print"
        out_dir.mkdir(exist_ok=True)
        for stl in sorted(d.glob("*.stl")):
            part = stl.stem.lower()
            src, crep = load_clean(stl)
            tilt = measure_tilt(src)
            R = rotation_for(rots, part)
            m = orient_mesh(src, R)
            m.export(out_dir / stl.name)
            contact = bed_contact(m)
            flat_a, flat_n = largest_flat(m)
            note = ""
            if tilt is not None and abs(tilt - tilt_cfg) > TILT_TOL_DEG:
                note += f"  WARNING deck tilt {tilt:.4f} != {tilt_cfg}"
                warnings += 1
            if contact < 0.1 * flat_a:
                note += "  WARNING small bed contact"
                warnings += 1
            if crep["nonmanifold_edges"] and not crep["changed"]:
                note += f"  WARNING not cleaned: {crep['status']}"
                warnings += 1
            elif not crep["watertight_after"]:
                note += "  WARNING not watertight"
                warnings += 1
            if crep["changed"]:
                cleaned.append((d.name, part, crep))
            e = m.extents
            nz = flat_n[2] / np.linalg.norm(flat_n)
            where = "on bed" if nz < -0.9999 else ("up" if nz > 0.9999 else "tilted")
            print(f"{d.name:<24}{part:<15}{e[0]:>8.1f}{e[1]:>7.1f}{e[2]:>7.1f}"
                  f"{contact:>9.0f}{flat_a:>7.0f} {where:<7}"
                  f"{'' if tilt is None else f'{tilt:.4f}':<8}{crep['removed']:>8}"
                  f"{crep['vol_before']:>13.4f}{crep['vol_after']:>13.4f}{note}")
    if cleaned:
        print(f"\ncleaned {len(cleaned)} part(s) (raw STLs untouched):")
        for v, part, crep in cleaned:
            dv = crep["vol_after"] - crep["vol_before"]
            print(f"  {v:<24}{part:<15}-{crep['removed']} tris, volume {dv:+.4f} mm3 "
                  f"(limit {crep['vol_limit']:.4f}), watertight")
    print(f"\ndone, {warnings} warning(s)")
    sys.exit(1 if warnings else 0)


if __name__ == "__main__":
    main()
