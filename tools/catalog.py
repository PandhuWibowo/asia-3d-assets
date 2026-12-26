"""Writes assets/catalog.json and CATALOG.md from every info.json, and refreshes README.md."""
import json, pathlib, subprocess, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "site"))
from check import offered
root = pathlib.Path(__file__).resolve().parent.parent; items = []
for f in offered():
    d = json.loads(f.read_text()); d["folder"] = str(f.parent.relative_to(root)); d["files"] = {p.name: p.stat().st_size for p in sorted(f.parent.glob("*.glb"))}; items.append(d)
(root / "assets/catalog.json").write_text(json.dumps(items, indent=2, ensure_ascii=False) + "\n")
lines = ["# Catalog\n"]
for category in dict.fromkeys(d["category"] for d in items):
    lines += [f"\n## {category.capitalize()}\n", "| | Name | Triangles | File |", "|---|---|---|---|"]
    for d in items:
        if d["category"] == category: path = f"{d['folder']}/{d['name']}.glb"; size = d["files"].get(d["name"] + ".glb", 0); lines.append(f"| <img src=\"{d['folder']}/preview.png\" width=\"220\"> | {d['title']} | {d['triangles']:,} | [{d['name']}.glb]({path}) ({size / 1e6:.1f} MB) |")
(root / "CATALOG.md").write_text("\n".join(lines) + "\n"); print(len(items), "assets")
subprocess.run([sys.executable, str(root / "tools/site/readme.py")], check=True)
