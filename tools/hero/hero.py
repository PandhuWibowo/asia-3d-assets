"""Makes the hero version of an asset: the same thing for a close camera, with rounder shapes and textures up to 8K.
    python3 tools/hero/hero.py angkot --size 4096 --out dist/hero     writes angkot_hero_4k.glb, _2k, _1k, and angkot_hero.json
    python3 tools/hero/hero.py --check angkot becak                   only looks whether the names are right (for the workflow)
BLENDER names the program if it is not on the path, THREADS limits the processor."""
import argparse, json, os, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; MADE = {"angkot": HERE / "angkot.sh"}  # assets with a shape of their own
BLENDER = os.environ.get("BLENDER") or shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("names", nargs="+"); p.add_argument("--size", type=int, default=8192); p.add_argument("--out", default="dist/hero"); p.add_argument("--work", help="keep the steps in between in this folder"); p.add_argument("--check", action="store_true"); a = p.parse_args()
    wrong = [n for n in a.names if n not in MADE]
    if wrong: sys.exit(f"No hero version for: {', '.join(wrong)}. There is one for: {', '.join(MADE)}")
    if a.check: return print("names=" + json.dumps(list(dict.fromkeys(a.names))))
    for n in a.names:
        with tempfile.TemporaryDirectory() as t: subprocess.run(["bash", MADE[n], a.work or t, a.out, str(a.size)], check=True, env={**os.environ, "BLENDER": BLENDER})
if __name__ == "__main__": main()
