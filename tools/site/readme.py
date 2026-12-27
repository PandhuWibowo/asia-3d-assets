"""Fills the parts of README.md that change with the assets: the counts, the table of categories, the map, the 3D block, and a few wanted assets.
    python3 tools/site/readme.py
Reads assets/catalog.json, so tools/catalog.py runs it at the end. Everything outside the marked places is written by hand."""
import json, re, sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build import ROOT, HUB, GALLERY, ORDER, number, metres, new_asset, stl
FREE = ["Kerupuk tin", "Angkringan", "Bajaj", "Rumah gadang", "Jeepney", "Hawker centre stall"]  # taken from wiki/Wanted.md, a mix of small and large
items = json.loads((ROOT / "assets/catalog.json").read_text()); sys.stdout.reconfigure(line_buffering=True)
def table(across=5):
    have = [c for c in ORDER if any(a["category"] == c for a in items)]; rows = ["<table>"]
    for i in range(0, len(have), across):
        rows.append("  <tr>")
        for c in have[i:i + across]:
            n = sum(a["category"] == c for a in items); rows.append(f'''    <td width="{100 // across}%" align="center"><a href="{HUB}/wiki/{c.capitalize()}"><picture><source media="(prefers-reduced-motion: reduce)" srcset="docs/turn/{c}-still.webp"><img src="docs/turn/{c}.webp" width="180" alt=""></picture><br><b>{c.capitalize()}</b></a> {n}</td>''')
        rows.append("  </tr>")
    return "\n".join(rows + ["</table>"])
def world_map():
    f = [dict(type="Feature", geometry=dict(type="Point", coordinates=[a["location"]["lon"], a["location"]["lat"]]), properties=dict(name=a["title"], height=metres(a["size_m"]["height"]))) for a in items if a["category"] == "landmarks" and "location" in a]
    return "```geojson\n{\"type\": \"FeatureCollection\", \"features\": [\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in f) + "\n]}\n```"
def wanted():
    ideas = dict(re.findall(r"^- (.+?): (.*)$", (ROOT / "wiki/Wanted.md").read_text(), re.M)); return "| Asset | What to model | |\n|---|---|---|\n" + "\n".join(f"| **{n}** | {ideas[n]} | [Take this one]({new_asset(n)}) |" for n in FREE if n in ideas)
new = dict(count=number(len(items)), hero=f"{sum('hero' in a for a in items)} of {number(len(items))}", categories="\n" + table() + "\n", map="\n" + world_map() + "\n", turn="\n" + stl(ROOT / "assets/landmarks/monas/monas_lod2.glb", "monas", short=True) + "\n", wanted="\n" + wanted() + "\n"); page = ROOT / "README.md"; text = page.read_text()
for k, v in new.items(): text, n = re.subn(rf"(<!-- {k} -->).*?(<!-- /{k} -->)", lambda m: m[1] + v + m[2], text, flags=re.S); assert n == 1, k
page.write_text(text); print("README.md", len(items), "assets")
