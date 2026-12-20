#!/usr/bin/env python3
"""
build_all.py - regenerate everything from the raw Fusion STLs in one go.

  1. cad/tools/orient_stls.py   clean (strip zero-volume sheets) + orient
                                -> cad/<variant>/print/<part>.stl
  2. scad/tools/stl2scad.py     -> scad/nicepad_v2.scad + scad/build/manifest.json
  3. scad/tools/verify.py       render every variant/part with OpenSCAD and
                                compare with the print/ STLs

Stops at the first step that fails (non-zero exit, e.g. orient_stls warnings
or a failed verify check) and prints a summary. Raw cad/<variant>/<part>.stl
files are never modified.

Usage (from anywhere)
  python scad/tools/build_all.py
  python scad/tools/build_all.py --max-dev 0.02        # decimate (see PMM_NOTES.md)
  python scad/tools/build_all.py --skip-verify         # no OpenSCAD renders
  python scad/tools/build_all.py --openscad PATH --jobs 4
"""
import argparse
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCAD_DIR = HERE.parent
REPO = SCAD_DIR.parent
DEFAULT_REPO_URL = "https://github.com/Biddai/Nicepad-v2"

# lines worth repeating in the summary, per step
KEY_LINES = {
    "orient": [r"^cleaned \d+ part", r"^\s+\S+\s+\S+\s+-\d+ tris", r"^done, \d+ warning", r"WARNING"],
    "stl2scad": [r"^variants:", r"^wrote ", r"WARNING"],
    "verify": [r"checks passed", r"FAIL"],
}


def run(name, cmd):
    print(f"\n=== {name}: {' '.join(str(c) for c in cmd)}", flush=True)
    t0 = time.time()
    p = subprocess.Popen([str(c) for c in cmd], cwd=REPO, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                         errors="replace", bufsize=1)
    keep = []
    pats = [re.compile(x) for x in KEY_LINES[name]]
    for line in p.stdout:
        sys.stdout.write(line)
        if any(r.search(line) for r in pats):
            keep.append(line.rstrip())
    p.wait()
    return dict(name=name, rc=p.returncode, secs=time.time() - t0, lines=keep)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo-url", default=DEFAULT_REPO_URL)
    ap.add_argument("--max-dev", type=float, default=None, help="passed to stl2scad.py")
    ap.add_argument("--openscad", default=None, help="passed to verify.py")
    ap.add_argument("--jobs", type=int, default=None, help="passed to verify.py")
    ap.add_argument("--skip-verify", action="store_true")
    args = ap.parse_args()

    py = sys.executable
    steps = [("orient", [py, REPO / "cad" / "tools" / "orient_stls.py"])]
    s2 = [py, HERE / "stl2scad.py", "--repo-url", args.repo_url]
    if args.max_dev is not None:
        s2 += ["--max-dev", args.max_dev]
    steps.append(("stl2scad", s2))
    if not args.skip_verify:
        v = [py, HERE / "verify.py"]
        if args.openscad:
            v += ["--openscad", args.openscad]
        if args.jobs:
            v += ["--jobs", args.jobs]
        steps.append(("verify", v))

    t0 = time.time()
    results = []
    for name, cmd in steps:
        r = run(name, cmd)
        results.append(r)
        if r["rc"] != 0:
            break

    print("\n" + "=" * 72 + "\nSUMMARY")
    for r in results:
        status = "OK" if r["rc"] == 0 else f"FAILED (exit {r['rc']})"
        print(f"  {r['name']:<9} {status:<16}"
              f"{r['secs']:>6.0f}s")
        for line in r["lines"][-12:]:
            print(f"      {line.strip()}")
    skipped = [n for n, _ in steps[len(results):]]
    if skipped:
        print(f"  not run: {', '.join(skipped)}")
    scad = SCAD_DIR / "nicepad_v2.scad"
    if scad.exists():
        print(f"  {scad.relative_to(REPO)}: {scad.stat().st_size / 1e6:.2f} MB")
    ok = all(r["rc"] == 0 for r in results) and not skipped
    print(f"{'ALL OK' if ok else 'FAILED'} in {time.time() - t0:.0f}s")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
