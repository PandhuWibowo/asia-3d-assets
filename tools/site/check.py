"""Checks asset folders before they go in. Needs only Python.
    python3 tools/site/check.py bamboo_bench      the ones listed
    python3 tools/site/check.py                   everything that is present
    python3 tools/site/check.py --since origin/main    assets changed since a commit
Errors end with exit code 1; notes are hints. On GitHub the table also goes to the page of the run."""
import json, math, os, pathlib, re, struct, subprocess, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import blend
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent; SIDES = dict(length=2, width=0, height=1)
KINDS = {".glb": b"glTF", ".png": b"\x89PNG\r\n\x1a\n", ".webp": b"RIFF", ".json": b"", ".blend": b""}  # what may lie in the folder of an asset, and how it begins
def read(path):
    with open(path, "rb") as f:
        head = f.read(12)
        if len(head) < 12 or head[:4] != b"glTF" or head[4] != 2: raise ValueError("it is not a glTF 2.0 binary file")
        n, _ = struct.unpack("<II", f.read(8)); return json.loads(f.read(n))
def times(a, b): return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def matrix(o):
    if "matrix" in o: m = o["matrix"]; return [[m[j * 4 + i] for j in range(4)] for i in range(4)]
    t, (x, y, z, w), s = o.get("translation", (0, 0, 0)), o.get("rotation", (0, 0, 0, 1)), o.get("scale", (1, 1, 1))
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[i][j] * s[j] for j in range(3)] + [t[i]] for i in range(3)] + [[0, 0, 0, 1]]
def measure(g):
    """Triangles, and the box around everything (from the corners of each part, so it can be a little too large when parts are turned)."""
    count, lo, hi = 0, [math.inf] * 3, [-math.inf] * 3
    def walk(i, m):
        nonlocal count
        o = g["nodes"][i]; m = times(m, matrix(o))
        for p in g["meshes"][o["mesh"]]["primitives"] if "mesh" in o else ():
            a = g["accessors"][p["attributes"]["POSITION"]]; count += g["accessors"][p["indices"]]["count"] // 3 if "indices" in p else a["count"] // 3; k = {5122: 32767, 5123: 65535, 5120: 127, 5121: 255}.get(a["componentType"], 1) if a.get("normalized") else 1
            for c in range(8):
                v = [a["max" if c >> j & 1 else "min"][j] / k for j in range(3)] + [1]
                for r in range(3): q = sum(m[r][j] * v[j] for j in range(4)); lo[r] = min(lo[r], q); hi[r] = max(hi[r], q)
        for c in o.get("children", ()): walk(c, m)
    for i in g["scenes"][g.get("scene", 0)]["nodes"]: walk(i, [[float(a == b) for b in range(4)] for a in range(4)])
    return count, lo, hi
def check(here):
    """Returns the info, the errors, and the notes for one folder."""
    name, cat, errors, notes, info, broken = here.name, here.parent.name, [], [], {}, False
    if here.is_file(): return info, [], [f"`{name}` has to lie in the folder of its asset, `assets/<category>/<name>/`"], []
    known = sorted(p.stem for p in (ROOT / "wiki/category").glob("*.md"))
    if known and cat not in known: errors.append(f"`{cat}` is not a category. Use one of these: {', '.join(known)}. For a new one, add `wiki/category/{cat}.md`")
    if not re.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)*", name): errors.append(f"the folder name `{name}` has to be lower case with underscores")
    for f in (f"{name}.glb", "info.json", "preview.png"):
        if not (here / f).exists(): errors.append(f"`{f}` is missing")
    try: info = json.loads((here / "info.json").read_text()) if (here / "info.json").exists() else {}
    except ValueError as e: broken = True; errors.append(f"`info.json` is not valid JSON: {e}")
    if info:
        if info.get("name") != name: errors.append(f'`name` in info.json is "{info.get("name")}", the folder is "{name}"')
        if info.get("category") != cat: errors.append(f'`category` in info.json is "{info.get("category")}", the folder is in "{cat}"')
        if not info.get("title"): errors.append("`title` is missing in info.json")
        if (cat == "landmarks" or info.get("location")) and not info.get("rights"): errors.append("`rights` is missing in info.json: say in one or two sentences why a model of this real building can be shared, see the wiki page Building rights")
        if info.get("author") == "YOUR-NAME": errors.append("put your GitHub name in `author`, or remove it")
        elif info.get("author") and not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}", str(info["author"])): errors.append("`author` has to be a GitHub name: only letters, digits, and hyphens")
    for f in sorted(here.rglob("*")) if here.is_dir() else ():
        if f.name == ".DS_Store" or f.is_dir() and not f.is_symlink(): continue
        if f.is_symlink() or f.suffix not in KINDS: errors.append(f"`{f.name}` does not belong here. The folder of an asset holds only these files: {', '.join(sorted(KINDS))}"); continue
        with open(f, "rb") as h:
            if not h.read(8).startswith(KINDS[f.suffix]): errors.append(f"`{f.name}` is not really a {f.suffix[1:]} file")
        if f.suffix == ".blend": errors += [f"`{f.name}` {w}" for w in blend.look(f)]
        if f.stat().st_size > 50e6: errors.append(f"`{f.name}` is {f.stat().st_size / 1e6:.0f} MB, the limit is 50 MB")
    if (here / "hero.json").exists():
        try: h = json.loads((here / "hero.json").read_text())
        except ValueError as e: h = {}; errors.append(f"`hero.json` is not valid JSON: {e}")
        if h and (set(h.get("files", {})) != {"8k", "4k", "2k", "1k"} or not all(h.get(k) for k in ("triangles", "web", "release"))): errors.append("`hero.json` needs `triangles`, `web`, `release`, and `files` with 8k, 4k, 2k, and 1k")
        errors += [f"`{f}` is missing" for f in ("hero.webp", "hero_closeup.webp") if not (here / f).exists()]
    counts = []
    for x in ("", "_lod1", "_lod2"):
        f = here / f"{name}{x}.glb"
        if not f.exists(): continue
        try: g = read(f); n, lo, hi = measure(g)
        except Exception as e: errors.append(f"`{f.name}` cannot be read: {e}"); continue
        packed = {"KHR_mesh_quantization", "KHR_draco_mesh_compression", "EXT_meshopt_compression"} & set(g.get("extensionsRequired", []))
        if packed: errors.append(f"`{f.name}` needs {', '.join(sorted(packed))}, which Godot cannot open; export it without compression")
        counts.append(n); said = info.get("triangles" + x)
        if any("uri" in i for i in g.get("images", []) + g.get("buffers", [])): errors.append(f"`{f.name}` links to files outside the GLB; pack them inside")
        if said is None: broken or (errors if not x else notes).append(f"`triangles{x}` is missing in info.json, the GLB has {n:,}")
        elif abs(said - n) > max(2, n * .005): errors.append(f"`triangles{x}` says {said:,}, `{f.name}` has {n:,}")
        if not x and not g.get("skins") and "origin" not in info:
            size = info.get("size_m")
            if not size: broken or notes.append("`size_m` is missing in info.json")
            else:
                off = [f"{k} {size.get(k)} m, the GLB has {hi[i] - lo[i]:.2f} m" for k, i in SIDES.items() if abs((size.get(k) or 0) - (hi[i] - lo[i])) > max(.02, (hi[i] - lo[i]) * .05)]
                if off: notes.append("`size_m` differs: " + "; ".join(off))
            tall = max(hi[1] - lo[1], .01)
            if abs(lo[1]) > max(.02, tall * .02): notes.append(f"the lowest point is at y = {lo[1]:.2f} m, not on the ground")
    a, b = (here / f"{name}{x}.glb" for x in ("", "_lod1"))
    if a.exists() and b.exists() and a.stat().st_size > 5e5 and b.stat().st_size > .8 * a.stat().st_size: notes.append(f"`{b.name}` is nearly as large as the full model ({b.stat().st_size / 1e6:.1f} of {a.stat().st_size / 1e6:.1f} MB); smaller pictures inside make it lighter")
    missing = [f"`{name}{x}.glb`" for x in ("_lod1", "_lod2") if not (here / f"{name}{x}.glb").exists()]
    if missing and not info.get("motion"): notes.append("lighter versions are missing: " + ", ".join(missing))
    said = " / ".join(f"{c:,}" for c in counts)
    if any(b > a for a, b in zip(counts, counts[1:])): errors.append("a lighter version is heavier than the one before: " + said)
    elif any(b == a for a, b in zip(counts, counts[1:])) and counts[0] > 100: notes.append("a lighter version has as many triangles as the one before: " + said)
    return info, counts, errors, notes
def offered():
    """The info.json of every asset, without those that git ignores: they are not part of the pack."""
    files = sorted((ROOT / "assets").glob("*/*/info.json")); private = subprocess.run(["git", "check-ignore", "--stdin"], input="\n".join(map(str, files)), cwd=ROOT, capture_output=True, text=True).stdout.splitlines()
    return [f for f in files if str(f) not in private]
def changed(since):
    """The asset folders with a change, and files that lie outside of one. What is gone completely needs no check."""
    files = subprocess.run(["git", "diff", "--name-only", "--no-renames", "-z", f"{since}...HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\0")
    return sorted({p for f in files if f.startswith("assets/") and f != "assets/catalog.json" and (p := ROOT / "/".join(f.split("/")[:3])).exists()})
def main(args):
    if args[:1] == ["--since"]: folders = changed(args[1])
    elif args: folders = [p for n in args for p in ([*(ROOT / "assets").glob(f"*/{n}")] or [ROOT / "assets/unknown" / n])]
    else: folders = [f.parent for f in offered()]
    rows, bad = [], 0
    for f in folders:
        _, counts, errors, notes = check(f); bad += bool(errors); word = "ERROR" if errors else "note" if notes else "ok"; print(f"{word:6}{f.parent.name}/{f.name}  " + " / ".join(f"{c:,}" for c in counts)); [print("        error:", e) for e in errors]; [print("        note: ", n) for n in notes]
        rows.append(f"| `{f.name}` | {' / '.join(f'{c:,}' for c in counts)} | {'Fix first' if errors else 'Ready'} | {'<br>'.join(['**' + e + '**' for e in errors] + notes)} |")
    end = f"{len(folders)} checked, {bad} with errors" if folders else "No asset folders changed."; print(end); page = os.environ.get("GITHUB_STEP_SUMMARY")
    if page:
        with open(page, "a") as f: f.write("## Asset check\n\n" + ("| Asset | Triangles | Result | Details |\n|---|---|---|---|\n" + "\n".join(rows) + "\n\n" if rows else "") + end + "\n")
    return 1 if bad else 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
