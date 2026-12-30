"""Makes the hero version of an asset: the same thing for a close camera, with rounder shapes and textures up to 8K.
    python3 tools/hero/hero.py becak --size 4096 --out dist/hero      writes becak_hero_4k.glb, _2k, _1k, and a folder look with pictures
    python3 tools/hero/hero.py becak --look --out dist/hero           only pictures of the recipes, in a few minutes (WIDTH, SAMPLES)
    python3 tools/hero/hero.py becak --photos --out dist/hero         takes the pictures of a finished model again, whose GLB files lie in that folder
    python3 tools/hero/hero.py becak --web --out dist/hero            makes only the light copy for the gallery and the game again, from becak_hero_2k.glb in that folder
    python3 tools/hero/hero.py --check angkot becak                   only looks whether the names are right (for the workflow)
The angkot has a shape of its own (MADE), and what is computed paints itself: the broken roads (tools/lib/broken_road.py), the water (tools/lib/water.py), the plants that are grown again leaf by leaf (tools/hero/shapes with tools/lib/plants.py), and the people with their hair and clothes (tools/lib/person.py, hairdo.py, folk.py) and the single things they wear (parted.py). Everything else is built again by its own script with sharper labels, and make.py rounds and paints it.
BLENDER names the program if it is not on the path, THREADS limits the processor."""
import argparse, json, os, pathlib, re, shutil, struct, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; MADE = {"angkot": HERE / "angkot.sh"}  # assets with a shape of their own
HEAVY = 320000  # triangles; the light copy of anything above gets a leaner shape
BLENDER = os.environ.get("BLENDER") or shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"; ENV = {**os.environ, "BLENDER": BLENDER, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONWARNINGS": "ignore"}
def blender(script, *args, env={}):
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", HERE / script, "--", *map(str, args)], env={**ENV, **env}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); print("\n".join(l for l in r.stdout.splitlines() if l.startswith("HERO")), flush=True)
    if r.returncode: sys.exit(r.stdout[-4000:])
def script(name): return next((p for p in [HERE / "shapes" / f"{name}.py", *sorted(ROOT.glob(f"tools/*/{name}.py"))] if p.exists() and p.parent.name not in ("hero", "lib", "farm", "site", "characters", "heads")), None)
def source(name, work):
    """The asset, built again with labels four times as sharp."""
    src = work / "src"; r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", script(name), "--", src], env={**ENV, "SHARP": "4", "FAST": "1", "CPU": "1", "DETAIL": "0"}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); glb = next(src.glob(f"*/{name}/{name}.glb"), None)
    if not glb: sys.exit(r.stdout[-4000:])
    return glb, glb.with_name("info.json")
def make(name, work, out, size):
    made = source(name, work); blender("make.py", name, *made, work, out, size)
    if heavy(next(out / f"{name}_hero_{k}.glb" for k in ("1k", "2k", "4k") if (out / f"{name}_hero_{k}.glb").exists())): twin(name, work, out, *made)
def twin(name, work, out, glb, info):
    """The light copy of a model with very many triangles: its shape without those that nobody misses, painted again."""
    to = work / "twin"; (to / "made").mkdir(parents=True, exist_ok=True); lean = to / f"{name}.glb"; blender("lighter.py", glb, lean, 220000, 12000, 3); blender("make.py", name, lean, info, to, to / "made", 4096, env={"TWIN": "1"}); blender("web.py", to / "made" / f"{name}_hero_2k.glb", out / f"{name}_hero_web.glb")
def paints_itself(name): return name not in MADE and re.search(r"^from (broken_road|water|plants|rice|floors|sewn|paved|film|person|hairdo|folk|parted|paper) import", script(name).read_text(), re.M)
def lives(name): return name not in MADE and re.search(r"^from (person|hairdo|folk) import", script(name).read_text(), re.M)  # people have bones, expressions, and clips; their hair is made of them too
def grows(name): return paints_itself(name) and re.search(r"^from (plants|rice|paved) import", script(name).read_text(), re.M)
def lean(name, work, out):
    """The light copy of a plant with very many triangles, or of a person: grown again with fewer leaves and simpler grains, or with fewer hairs."""
    to = work / "lean"; to.mkdir(parents=True, exist_ok=True); paint(name, work / "lean_work", to, 2048, "1"); blender("alive.py" if lives(name) else "web.py", to / f"{name}_hero_2k.glb", out / f"{name}_hero_web.glb")
def paint(name, work, out, size, detail="0"):
    """Roads, water, and plants paint their large pictures themselves, straight from the simulated ground, the waves, and the drawn leaves."""
    r = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", script(name), "--", work], env={**ENV, "HERO": str(out), "SHARP": str(size // 1024), "FAST": "1", "CPU": "1", "DETAIL": detail}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); print("\n".join(l for l in r.stdout.splitlines() if l.startswith(("HERO", "PARTS"))), flush=True)
    if r.returncode or not (out / f"{name}_hero.json").exists(): sys.exit(r.stdout[-4000:])
def try_(name, work, out): to = out / "look" / name; to.mkdir(parents=True, exist_ok=True); blender("try.py", name, *source(name, work), to / "close.png", "whole,close")
def surfaces(glb):
    """What a GLB file draws: for each surface its triangles and the names of its numbers."""
    with open(glb, "rb") as f: j = json.loads(f.read(4 + struct.unpack("<I", f.read(16)[12:])[0])[4:])
    return [(j["accessors"][p["indices"]]["count"] // 3, p["attributes"]) for n in j["nodes"] if "mesh" in n for p in j["meshes"][n["mesh"]]["primitives"]]
def count(glb): return sum(n for n, _ in surfaces(glb))
def heavy(glb): return count(glb) > HEAVY and not any("TEXCOORD_1" in a for _, a in surfaces(glb))  # buildings with repeating pictures stay as they are
def look(name, out, photos=True):
    """The light copy for the gallery, the pictures, and hero.json with everything the lists need."""
    glb = lambda k: out / f"{name}_hero_{k}.glb"; to = out / "look" / name; to.mkdir(parents=True, exist_ok=True); best = lambda *a: next(glb(k) for k in a if glb(k).exists()); glb("web").exists() or blender("web.py", best("2k", "1k"), glb("web"))
    files = {k: glb(k).stat().st_size for k in ("8k", "4k", "2k", "1k") if glb(k).exists()}; (to / "hero.json").write_text(json.dumps(dict(triangles=count(best("1k", "2k", "4k")), release="hero", files=files, web=glb("web").stat().st_size), indent=1) + "\n")
    normal = next(ROOT.glob(f"assets/*/{name}/{name}.glb"), None)
    if normal and photos: blender("photo.py", name, normal, best(*(["8k"] if lives(name) else []), "4k", "2k", "1k"), to)
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("names", nargs="+"); p.add_argument("--size", type=int, default=8192); p.add_argument("--out", default="dist/hero"); p.add_argument("--work", help="keep the steps in between in this folder"); p.add_argument("--look", action="store_true"); p.add_argument("--photos", action="store_true"); p.add_argument("--web", action="store_true"); p.add_argument("--check", action="store_true"); a = p.parse_args()
    wrong = [n for n in a.names if n not in MADE and not script(n)]
    if wrong: sys.exit(f"No hero version for: {', '.join(wrong)}. Of characters, heads, hair, and clothes only those in tools/hero/shapes are supported.")
    if a.check: return print("names=" + json.dumps(list(dict.fromkeys(a.names))))
    out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    for n in a.names:
        with tempfile.TemporaryDirectory() as t:
            work = pathlib.Path(a.work or t).resolve()
            if a.photos: look(n, out); continue
            if a.web:
                (out / f"{n}_hero_web.glb").unlink(missing_ok=True)
                if lives(n): lean(n, work, out)
                elif n not in MADE and heavy(out / f"{n}_hero_2k.glb") and (grows(n) or not paints_itself(n)): lean(n, work, out) if grows(n) else twin(n, work, out, *source(n, work))
                look(n, out, False); continue
            if a.look: print(f"{n} has no recipes to look at") if paints_itself(n) else try_(n, work, out); continue
            if n in MADE: subprocess.run(["bash", MADE[n], work, out, str(a.size)], check=True, env=ENV)
            elif paints_itself(n):
                paint(n, work, out, a.size)
                if lives(n) or grows(n) and heavy(out / f"{n}_hero_1k.glb"): lean(n, work, out)
            else: make(n, work, out, a.size)
        look(n, out)
if __name__ == "__main__": main()
