#!/usr/bin/env python3
"""
clean_stl.py - strip zero-volume internal sheets from a triangle mesh.

Why: Fusion sometimes tessellates a buried, coincident face pair (seen as a
cone-face pair in the wireless bottom case) as a double-sided zero-thickness
sheet hanging off the main shell along one edge. The B-rep is valid, but the
STL becomes non-manifold (edges shared by 4 faces) and slicers/OpenSCAD may
complain. The geometry (volume, outer surface) does not depend on the sheet,
so it can be removed losslessly.

How (no hard-coded coordinates):
  1. weld exactly-equal vertices (topology only; the output keeps the input
     vertices and faces exactly)
  2. find non-manifold edges (shared by > 2 faces); none -> mesh returned
     unchanged (same object), so clean parts are byte-identical on re-export
  3. split the faces into surface patches, connected only across manifold
     edges, i.e. cut at the non-manifold edges
  4. candidate patches = patches that touch a non-manifold edge, except the
     largest one (the main shell)
  5. a candidate (or a pair of candidates) is a "sheet" if every triangle is
     covered by a coincident, opposite-facing triangle of the same set within
     tol (zero-thickness, double-sided)
  6. remove all sheets; if that does not give a valid result, fall back to
     trying single candidates and pairs of candidates
  7. a removal is only accepted if the result is watertight and the volume
     changes by <= vol_tol mm^3 (0.01). For a verified sheet the limit is
     max(vol_tol, tol * area of one side): two sides that are everywhere
     within tol of each other cannot enclose more, and two different
     tessellations of one curved face do leave such a lens (the wireless
     bottom: ~0.012 mm^3 over 56.6 mm^2, max gap ~0.4 um). Otherwise the mesh
     is left unchanged and the report says why

Usage as a script (reports only, writes nothing unless --out is given):
  python cad/tools/clean_stl.py cad/9k-knob-096-wireless/bottom.stl
  python cad/tools/clean_stl.py IN.stl --out OUT.stl
"""
import argparse
import itertools
import sys
from pathlib import Path

import numpy as np
import trimesh

TOL = 0.001        # mm, coincidence / weld tolerance
VOL_TOL = 0.01     # mm^3, max allowed volume change
MAX_PAIR_FACES = 4000  # skip the O(n^2) coincidence test above this


# ---------------------------------------------------------------- topology

def _welded_faces(mesh):
    """Face array (same order as mesh.faces) over exactly-equal vertices merged.

    STL exporters write shared corners with bit-identical coordinates, so an
    exact weld recovers the topology. (Rounding to a grid would collapse
    sliver triangles and invent non-manifold edges.)"""
    v = np.ascontiguousarray(mesh.vertices, dtype=np.float64)
    _, inv = np.unique(v, axis=0, return_inverse=True)
    return inv.reshape(-1)[np.asarray(mesh.faces, dtype=np.int64)]


def _edge_table(wf):
    """-> (edge id per face-edge (3n,), face per face-edge, count per edge id)."""
    e = np.sort(wf[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1)
    _, inv, cnt = np.unique(e, axis=0, return_inverse=True, return_counts=True)
    inv = inv.reshape(-1)
    face_of = np.repeat(np.arange(len(wf)), 3)
    return inv, face_of, cnt


def _patches(n_faces, inv, face_of, cnt):
    """Connected components of faces joined across manifold (count == 2) edges."""
    order = np.argsort(inv, kind="stable")
    ids, fo = inv[order], face_of[order]
    two = cnt[ids] == 2
    ids, fo = ids[two], fo[two]
    # sorted -> each manifold edge appears as two consecutive entries
    pairs = np.column_stack([fo[0::2], fo[1::2]])
    return trimesh.graph.connected_component_labels(pairs, node_count=n_faces)


def _watertight(wf):
    """Every edge shared by exactly two faces, with opposite directions."""
    if len(wf) == 0:
        return False
    d = wf[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2)
    s = np.sort(d, axis=1)
    _, inv, cnt = np.unique(s, axis=0, return_inverse=True, return_counts=True)
    if not np.all(cnt == 2):
        return False
    fwd = (d[:, 0] < d[:, 1]).astype(np.int64)
    # each edge must be used once forward and once backward (consistent winding)
    return bool(np.all(np.bincount(inv.reshape(-1), weights=fwd) == 1))


def _volume(tri):
    """Signed volume (divergence theorem) of a triangle soup (n,3,3)."""
    if len(tri) == 0:
        return 0.0
    return float(np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6.0)


# ---------------------------------------------------------------- sheet test

def _sheet_gap(tri, normals, areas, tol):
    """Is this face set a double-sided zero-thickness sheet?

    For every triangle, the distance from each of its corners to the nearest
    opposite-facing triangle of the same set (normals more than 120 deg
    apart). Corners, not centroids: when the two sides are different
    tessellations of one curved face, the corners lie on the true surface and
    a centroid sits a chord sagitta inside it. Returns (is_sheet, max gap mm
    over triangles >= 0.01 mm2). is_sheet: triangles covering >= 99.9 % of the
    area have all corners within tol of the other side (zero-area slivers,
    whose normals are meaningless, may stay uncovered)."""
    from scipy.spatial import cKDTree

    n = len(tri)
    if n < 2 or n > MAX_PAIR_FACES:
        return False, float("inf")
    c = tri.mean(axis=1)
    reach = np.linalg.norm(tri - c[:, None, :], axis=2).max() * 2 + tol
    pairs = cKDTree(c).query_pairs(reach, output_type="ndarray")
    if len(pairs) == 0:
        return False, float("inf")
    pairs = np.vstack([pairs, pairs[:, ::-1]])
    pairs = pairs[(normals[pairs[:, 0]] * normals[pairs[:, 1]]).sum(1) < -0.5]
    if len(pairs) == 0:
        return False, float("inf")
    gap = np.full(n, np.inf)
    # sample points of f: its 3 corners pulled 1 % towards the centroid
    pts = [tri[:, k] + 0.01 * (c - tri[:, k]) for k in range(3)]
    for P in pts:
        q = trimesh.triangles.closest_point(tri[pairs[:, 1]], P[pairs[:, 0]])
        d = np.linalg.norm(q - P[pairs[:, 0]], axis=1)
        best = np.full(n, np.inf)
        np.minimum.at(best, pairs[:, 0], d)
        gap = np.where(np.isfinite(gap), np.maximum(gap, best), best)
    covered = gap <= tol
    tot = areas.sum()
    real = areas >= 0.01
    gmax = float(gap[real].max()) if real.any() else float("inf")
    return bool(tot > 0 and areas[covered].sum() >= 0.999 * tot), gmax


# ---------------------------------------------------------------- main API

def clean_mesh(mesh, tol=TOL, vol_tol=VOL_TOL):
    """Remove zero-volume internal sheets.

    Returns (mesh, report). If nothing is removed the *same* mesh object is
    returned. report keys: changed, faces_before, faces_after, removed,
    vol_before, vol_after, nonmanifold_edges, watertight_before,
    watertight_after, sheets (list of dicts), status (text).
    """
    tri_all = np.asarray(mesh.triangles, dtype=np.float64)
    vol0 = _volume(tri_all)
    nf = len(mesh.faces)
    rep = dict(changed=False, faces_before=nf, faces_after=nf, removed=0,
               vol_before=vol0, vol_after=vol0, vol_limit=vol_tol, nonmanifold_edges=0,
               watertight_before=None, watertight_after=None, sheets=[],
               status="")
    if nf == 0:
        rep["status"] = "empty mesh"
        return mesh, rep

    wf = _welded_faces(mesh)
    inv, face_of, cnt = _edge_table(wf)
    wt0 = _watertight(wf)
    rep["watertight_before"] = rep["watertight_after"] = wt0
    nm_edges = np.nonzero(cnt > 2)[0]
    rep["nonmanifold_edges"] = int(len(nm_edges))
    if len(nm_edges) == 0:
        rep["status"] = "clean" if wt0 else "not watertight, but no non-manifold edges: left unchanged"
        return mesh, rep

    labels = _patches(nf, inv, face_of, cnt)
    areas = np.asarray(mesh.area_faces, dtype=np.float64)
    normals = np.asarray(mesh.face_normals, dtype=np.float64)
    patch_area = np.bincount(labels, weights=areas)
    main = int(np.argmax(patch_area))
    nm_faces = np.unique(face_of[np.isin(inv, nm_edges)])
    cands = [int(p) for p in np.unique(labels[nm_faces]) if p != main]
    cands.sort(key=lambda p: patch_area[p])
    members = {p: np.nonzero(labels == p)[0] for p in cands}

    def faces_of(ps):
        return np.concatenate([members[p] for p in ps])

    gaps = {}

    def sheet(ps):
        fi = faces_of(ps)
        ok, g = _sheet_gap(tri_all[fi], normals[fi], areas[fi], tol)
        if ok:
            gaps[tuple(ps)] = g
        return ok

    def attempt(ps):
        drop = np.zeros(nf, bool)
        drop[faces_of(ps)] = True
        keep = ~drop
        wt = _watertight(wf[keep])
        v1 = _volume(tri_all[keep])
        return keep, wt, v1

    # 5. sheets: single patches, then pairs of the leftovers (one per side)
    sheets, rest = [], []
    for p in cands:
        if sheet([p]):
            sheets.append([p])
        else:
            rest.append(p)
    used = set()
    for a, b in itertools.combinations(rest, 2):
        if a in used or b in used:
            continue
        if sheet([a, b]):
            sheets.append([a, b])
            used |= {a, b}

    tried = []
    if sheets:
        ps = [p for sh in sheets for p in sh]
        # a sheet whose two sides are everywhere within tol of each other can
        # enclose at most tol * (area of one side); allow that much (two
        # different tessellations of one curved face leave such a lens)
        side_area = float(areas[faces_of(ps)].sum()) / 2
        tried.append(("double-sided sheet", ps, max(vol_tol, tol * side_area)))
    # 6. fallback: any single candidate or pair that leaves a valid solid
    if len(cands) <= 12:
        tried += [("watertight after removal", [p], vol_tol) for p in cands]
        tried += [("watertight after removal", list(c), vol_tol)
                  for c in itertools.combinations(cands, 2)]

    last = None
    for why, ps, vlim in tried:
        keep, wt, v1 = attempt(ps)
        if not wt:
            last = last or "result not watertight"
            continue
        if abs(v1 - vol0) > vlim:
            last = f"volume would change by {v1 - vol0:+.4f} mm3 (limit {vlim:.4f})"
            continue
        out = trimesh.Trimesh(vertices=np.asarray(mesh.vertices),
                              faces=np.asarray(mesh.faces)[keep], process=False)
        out.remove_unreferenced_vertices()
        rep.update(changed=True, faces_after=int(keep.sum()), removed=int(nf - keep.sum()),
                   vol_after=v1, watertight_after=True, vol_limit=vlim, status=f"removed {why}")
        for sh in (sheets if why == "double-sided sheet" else [ps]):
            fi = faces_of(sh)
            lo, hi = tri_all[fi].reshape(-1, 3).min(0), tri_all[fi].reshape(-1, 3).max(0)
            rep["sheets"].append(dict(faces=int(len(fi)), area=float(areas[fi].sum()),
                                      max_gap=gaps.get(tuple(sh)),
                                      bbox=[lo.round(3).tolist(), hi.round(3).tolist()]))
        return out, rep

    rep["status"] = (f"{len(nm_edges)} non-manifold edges, {len(cands)} candidate patch(es), "
                     f"{len(sheets)} sheet(s); no safe removal ({last or 'no candidates'}): left unchanged")
    return mesh, rep


def format_report(rep):
    if not rep["changed"]:
        return rep["status"]
    s = (f"{rep['status']}: -{rep['removed']} tris ({rep['faces_before']} -> {rep['faces_after']}), "
         f"vol {rep['vol_before']:.4f} -> {rep['vol_after']:.4f} mm3 "
         f"(d {rep['vol_after'] - rep['vol_before']:+.2e})")
    for sh in rep["sheets"]:
        g = "" if sh["max_gap"] is None else f", max gap {sh['max_gap'] * 1000:.2f} um"
        s += (f"\n    sheet {sh['faces']} tris, {sh['area'] / 2:.2f} mm2 per side{g}, "
              f"bbox {sh['bbox'][0]} .. {sh['bbox'][1]}")
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stl", type=Path, nargs="+")
    ap.add_argument("--out", type=Path, default=None, help="write the cleaned mesh (single input only)")
    ap.add_argument("--tol", type=float, default=TOL)
    ap.add_argument("--vol-tol", type=float, default=VOL_TOL)
    args = ap.parse_args()
    if args.out and len(args.stl) != 1:
        sys.exit("--out needs exactly one input")
    bad = 0
    for p in args.stl:
        m = trimesh.load_mesh(p, process=False)
        out, rep = clean_mesh(m, args.tol, args.vol_tol)
        print(f"{p}: {format_report(rep)}")
        bad += int(rep["nonmanifold_edges"] > 0 and not rep["changed"])
        if args.out:
            out.export(args.out)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
