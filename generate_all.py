"""Run all urchin generators (Windows, macOS, Linux).

    python generate_all.py OUTDIR [--count 30] [--seed 1] [--blender PATH]

Writes OUTDIR/<species>/*.glb and a log per species. Blender is taken from --blender, the BLENDER environment
variable, or PATH.
"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("outdir")
ap.add_argument("--count", type=int, default=30)
ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--blender", default=os.environ.get("BLENDER") or shutil.which("blender"))
a = ap.parse_args()
if not a.blender:
    sys.exit("Blender not found: pass --blender \"C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe\" "
             "or put blender on PATH")

out = Path(a.outdir)
for g in sorted((Path(__file__).resolve().parent / "generators").glob("*.py")):
    d = out / g.stem
    d.mkdir(parents=True, exist_ok=True)
    with open(out / f"{g.stem}.log", "w") as log:
        rc = subprocess.call([a.blender, "-b", "--python", str(g), "--", str(d),
                              "--count", str(a.count), "--seed", str(a.seed)], stdout=log, stderr=subprocess.STDOUT)
    n = len(list(d.glob("*.glb")))
    print(f"{g.stem}: {n} glbs" + ("" if rc == 0 else f" (blender exit {rc}, see {out / (g.stem + '.log')})"))
