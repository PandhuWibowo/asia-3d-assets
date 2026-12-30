"""Writes assets/catalog.json and CATALOG.md from every info.json, and refreshes README.md."""
import json, pathlib, subprocess, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "site"))
from check import offered
from build import HUB, SIZES
root = pathlib.Path(__file__).resolve().parent.parent; items = []
for f in offered():
    d = json.loads(f.read_text()); d["folder"] = str(f.parent.relative_to(root)); d["files"] = {p.name: p.stat().st_size for p in sorted(f.parent.glob("*.glb"))}; h = f.parent / "hero.json"
    if h.exists():
        d["hero"] = json.loads(h.read_text()); d["hero"]["url"] = f"{HUB}/releases/download/{d['hero']['release']}/{d['name']}_hero_{{size}}.glb"
    items.append(d)
(root / "assets/catalog.json").write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n")
def hero(d): return "<br>Hero: " + " · ".join(f"[{k.upper()}]({d['hero']['url'].format(size=k)})" for k in SIZES) if "hero" in d else ""
kinds = list(dict.fromkeys(d["category"] for d in items)); many = lambda c=None: [f"{sum(ok(d) and c in (None, d['category']) for d in items):,}" for ok in (bool, lambda d: "hero" in d)]
lines = [f"# Catalog\n\n{many()[0]} models in {len(kinds)} categories, all of them GLB files at real size. {many()[1]} of them also have a [hero version]({HUB}/wiki/Hero-models) with textures up to 8K.\n", "| Category | Models | With a hero version |", "|---|--:|--:|"]
lines += [f"| [{c.capitalize()}](#{c}) | {' | '.join(many(c))} |" for c in kinds] + [f"| **Total** | **{'** | **'.join(many())}** |"]
for category in kinds:
    lines += [f"\n## {category.capitalize()}\n", "| | Name | Triangles | File |", "|---|---|---|---|"]
    for d in items:
        if d["category"] == category: path = f"{d['folder']}/{d['name']}.glb"; size = d["files"].get(d["name"] + ".glb", 0); lines.append(f"| <img src=\"{d['folder']}/preview.png\" width=\"220\"> | {d['title']} | {d['triangles']:,} | [{d['name']}.glb]({path}) ({size / 1e6:.1f} MB){hero(d)} |")
(root / "CATALOG.md").write_text("\n".join(lines) + "\n"); print(len(items), "assets")
subprocess.run([sys.executable, str(root / "tools/site/readme.py")], check=True)
