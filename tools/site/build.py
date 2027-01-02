"""Builds the gallery (GitHub Pages) and the wiki from every info.json, the pages in wiki/, and the files in site/.
    python3 tools/site/build.py OUT
Writes OUT/gallery and OUT/wiki. Needs only Python and cwebp, and only the asset folders that are present."""
import json, math, os, pathlib, re, shutil, struct, subprocess, sys, tarfile, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html import escape
from statistics import median
from check import offered
import play
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
REPO = os.environ.get("GITHUB_REPOSITORY", "PandhuWibowo/asia-3d-assets"); OWNER, NAME = REPO.split("/")
SIZES = "8k", "4k", "2k", "1k"  # textures of the hero models; HERO holds their light copies for the 3D view, from the release
HERO = pathlib.Path(os.environ.get("HERO", ROOT / "dist/hero-web")); HUB = f"https://github.com/{REPO}"; RAW = f"https://raw.githubusercontent.com/{REPO}/main"; GALLERY = f"https://{OWNER.lower()}.github.io/{NAME}"
# Order of the categories in the gallery and the wiki; new folders follow after these.
ORDER = ["landmarks", "buildings", "vehicles", "characters", "instruments", "street", "nature", "water", "products", "market", "furniture", "interiors", "heads", "hair", "clothing", "gear", "parts", "textiles"]
# Low models that are shown as a turnable 3D block on their wiki page.
TURN = dict(landmarks="borobudur_stupa_open", buildings="split_gate", instruments="saron", furniture="wooden_chair", products="tea_bottle", street="traffic_light", gear="delivery_bag")

# ---------------------------------------------------------------- data
def glb_json(path):
    with open(path, "rb") as f: f.read(12); n, _ = struct.unpack("<II", f.read(8)); return json.loads(f.read(n))
def since():
    """The day on which each asset came into the repository. A model that moved to another folder keeps its first day. Empty in a copy without the history, where every file would look as old as the last commit."""
    def git(*a): r = subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True); return r.stdout if r.returncode == 0 else ""
    if git("rev-parse", "--is-shallow-repository").strip() != "false": return {}
    days = {}; day = ""
    for line in git("log", "-m", "--diff-filter=A", "--no-renames", "--format=@%cs", "--name-only", "--", "assets/*/*/info.json").splitlines():
        if line.startswith("@"): day = line[1:]
        elif line: n = line.split("/")[2]; days[n] = min(day, days.get(n, day))
    return days
def load():
    items = []; days = since(); games = [(g["name"], g["link"], set(g["uses"])) for g in json.loads((ROOT / "site/made.json").read_text())["games"]]
    for f in offered():
        d = json.loads(f.read_text()); here = f.parent; name = d["name"]; sizes = {p.name: p.stat().st_size for p in sorted(here.glob("*.glb"))}; s = d.get("size_m") or {}
        steps = [(name + x + ".glb", d.get("triangles" + x)) for x in ("", "_lod1", "_lod2") if name + x + ".glb" in sizes]
        h = here / "hero.json"; h = json.loads(h.read_text()) if h.exists() else None; hero = h and dict(tri=h["triangles"], files=h["files"], release=h["release"], web=h["web"] if (HERO / f"{name}_hero_web.glb").exists() else 0)
        items.append(dict(name=name, title=d["title"], cat=here.parent.name, hero=hero, style=d.get("style", ""), size=[s.get("width"), s.get("height"), s.get("length")] if s else None, steps=[dict(file=n, tri=t, bytes=sizes[n]) for n, t in steps],
            blend=(here / f"{name}.blend").exists(), place=d.get("location"), region=d.get("region"), author=d.get("author"), rights=d.get("rights"), notes=d.get("rights") or d.get("notes") or "", also=" ".join(t for t, on in (("Outlines and position from OpenStreetMap contributors, ODbL.", d.get("location")), ("Contains parts of Microsoft Rocketbox, MIT (see LICENSE-Rocketbox.txt).", "Rocketbox" in d.get("based_on", "")), ("The hero version contains the face shape of ICT-FaceKit, MIT (see LICENSE-ICT-FaceKit.txt).", hero and here.parent.name in ("heads", "characters"))) if on), **{k: d[k] for k in ("mounts", "inside", "motion") if k in d}, **{k: v for k, v in dict(added=days.get(name), used=[g[:2] for g in games if name in g[2]], parts=d["parts"] if len(d.get("parts", [])) > 1 else None, speed=d.get("speed_m_per_s"), faces=d.get("expressions")).items() if v}, **(dict(fits=d["fits"]) if here.parent.name == "hair" and "fits" in d else {})))
    return items
def category(name):
    p = ROOT / f"wiki/category/{name}.md"; text = p.read_text().strip() if p.exists() else ""; text, _, notes = text.partition("<!-- below the models -->"); first, _, rest = text.partition("\n"); return dict(id=name, title=name.capitalize(), about=first.strip(), more=rest.strip(), notes=notes.strip())

# ---------------------------------------------------------------- text helpers
def number(n): return f"{n:,}" if n is not None else ""
def megabytes(b): return f"{b / 1e6:.1f} MB" if b >= 1e5 else f"{b / 1e3:.0f} kB"
def metres(v): return f"{v * 100:.0f} cm" if v < .995 else f"{v:.1f} m" if v < 20 else f"{v:.0f} m"
def folder(a): return f"assets/{a['cat']}/{a['name']}"
def hero_links(a, size=False): return " · ".join(f'<a href="{HUB}/releases/download/{a["hero"]["release"]}/{a["name"]}_hero_{k}.glb">{k.upper()}</a>' + (f' {megabytes(a["hero"]["files"][k])}' if size else "") for k in SIZES if k in a["hero"]["files"])
def new_asset(title): return f"{HUB}/issues/new?" + urllib.parse.urlencode(dict(template="asset.yml", title=f"Asset: {title}", what=title))

# ---------------------------------------------------------------- a small model as an ASCII STL block, which GitHub shows in 3D
def stl(path, name, short=False):
    """short: one line for each triangle and fewer decimals, for a page that people also edit by hand."""
    data = path.read_bytes(); n = struct.unpack("<I", data[12:16])[0]; g = json.loads(data[20:20 + n]); body = data[28 + n:]; form = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}; out = []
    def read(i, width):
        a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; f = "<" + form[a["componentType"]] * width; step = v.get("byteStride") or struct.calcsize(f); at = v.get("byteOffset", 0) + a.get("byteOffset", 0); k = {5122: 32767., 5123: 65535., 5120: 127., 5121: 255.}.get(a["componentType"], 1.) if a.get("normalized") else 1.
        return [tuple(x / k for x in struct.unpack_from(f, body, at + step * j)) if width > 1 else struct.unpack_from(f, body, at + step * j)[0] for j in range(a["count"])]
    def times(a, b): return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    def local(o):
        if "matrix" in o: m = o["matrix"]; return [[m[j * 4 + i] for j in range(4)] for i in range(4)]
        t, (x, y, z, w), s = o.get("translation", (0, 0, 0)), o.get("rotation", (0, 0, 0, 1)), o.get("scale", (1, 1, 1)); r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]; return [[r[i][j] * s[j] for j in range(3)] + [t[i]] for i in range(3)] + [[0, 0, 0, 1]]
    def walk(i, m):
        o = g["nodes"][i]; m = times(m, local(o))
        for p in g["meshes"][o["mesh"]]["primitives"] if "mesh" in o else ():
            pts = [[sum(m[r][c] * q for c, q in enumerate((*v, 1))) for r in range(3)] for v in read(p["attributes"]["POSITION"], 3)]; ids = read(p["indices"], 1) if "indices" in p else range(len(pts))
            for j in range(0, len(ids) - 2, 3): out.append([pts[ids[j + k]] for k in range(3)])
        for c in o.get("children", ()): walk(c, m)
    for r in g["scenes"][g.get("scene", 0)]["nodes"]: walk(r, [[float(i == j) for j in range(4)] for i in range(4)])
    top = max(abs(q) for t in out for p in t for q in p); k = 100 / top; lines = [f"solid {name}"]
    for t in out:
        a, b, c = [(x * k, -z * k, y * k) for x, y, z in t]; u, v = [[q[i] - a[i] for i in range(3)] for q in (b, c)]; n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; size = math.hypot(*n)
        if size > 1e-6: d = 1 if short else 2; one = ["facet normal " + " ".join(f"{q / size:.{d}f}" for q in n), "outer loop"] + ["vertex " + " ".join(f"{q:.{d}f}" for q in p) for p in (a, b, c)] + ["endloop", "endfacet"]; lines += [" ".join(one)] if short else one
    return "\n".join(["```stl"] + lines + [f"endsolid {name}", "```"])

# ---------------------------------------------------------------- wiki pages
def turn_block(name):
    found = next(ROOT.glob(f"assets/*/{name}/{name}_lod2.glb"), None); return stl(found, name) if found else f"(`{name}` is not in this copy.)"
def cards(items, across=3):
    """Pictures in rows of three. The picture opens the gallery, the links download."""
    rows = ["<table>"]
    for i in range(0, len(items), across):
        rows.append("<tr>")
        for a in items[i:i + across]:
            facts = [f"{metres(a['size'][1])} tall" if a["size"] and a["size"][1] >= .01 else "", " / ".join(number(s["tri"]) for s in a["steps"] if s["tri"]) + " triangles"]
            links = [f'<a href="{RAW}/{folder(a)}/{s["file"]}">{"GLB" if j == 0 else s["file"][:-4].rsplit("_", 1)[1].upper()}</a>' for j, s in enumerate(a["steps"])] + ([f'<a href="{RAW}/{folder(a)}/{a["name"]}.blend">Blend</a>'] if a["blend"] else []) + [f'<a href="{HUB}/tree/main/{folder(a)}">Folder</a>']
            hero = f'<br><sub>Hero: {hero_links(a)}</sub>' if a["hero"] else ""
            by = f'<br><sub>by <a href="https://github.com/{a["author"]}">{a["author"]}</a></sub>' if a["author"] else ""
            rows.append(f'<td width="{100 // across}%" valign="top"><a href="{GALLERY}/#{a["name"]}"><img src="{GALLERY}/thumbs/{a["name"]}.webp" width="270" alt="{escape(a["title"])}"></a><br><b>{escape(a["title"])}</b><br><code>{a["name"]}</code><br><sub>{"<br>".join(f for f in facts if f)}</sub><br><sub>{" · ".join(links)}</sub>{hero}{by}</td>')
        rows.append("</tr>")
    return "\n".join(rows + ["</table>"])
def faces(cats, items):
    """The asset that stands for each category."""
    best = dict(landmarks="borobudur", buildings="joglo", vehicles="bakso_cart", characters="balinese_woman", instruments="gamelan_set", street="utility_pole", nature="coconut_palm", water="water_crown", products="instant_noodle_cup", market="market_umbrella", furniture="wooden_chair", interiors="office_room", heads="head_woman_01", hair="hair_ponytail", clothing="ojol_jacket_chevron", gear="ojol_helmet")
    return {c["id"]: next((a for a in items if a["name"] == best.get(c["id"])), next(a for a in items if a["cat"] == c["id"])) for c in cats}
def index(cats, items, across=5):
    rows = ["<table>"]
    for i in range(0, len(cats), across):
        rows.append("<tr>")
        for c in cats[i:i + across]: rows.append(f'<td width="{100 // across}%" valign="top"><a href="{HUB}/wiki/{c["title"]}"><img src="{GALLERY}/thumbs/category-{c["id"]}.webp" width="160" alt=""><br><b>{c["title"]}</b></a> {sum(a["cat"] == c["id"] for a in items)}</td>')
        rows.append("</tr>")
    return "\n".join(rows + ["</table>"])
def world_map(items):
    spots = [a for a in items if a["cat"] == "landmarks" and a["place"]]; points = [dict(type="Feature", geometry=dict(type="Point", coordinates=[a["place"]["lon"], a["place"]["lat"]]), properties={"name": a["title"], "asset": a["name"], "height": metres(a["size"][1]), "front faces": f'{a["place"]["heading_deg"]:.0f} degrees'}) for a in spots]
    return "```geojson\n" + json.dumps(dict(type="FeatureCollection", features=points), ensure_ascii=False) + "\n```"
def places(items):
    rows = ["| Landmark | Latitude, longitude | Front faces | Width x length x height |", "|---|---|---|---|"]
    for a in items:
        if a["cat"] == "landmarks" and a["place"]: p = a["place"]; w, h, l = a["size"]; rows.append(f'| [{a["title"]}]({GALLERY}/#{a["name"]}) | {p["lat"]:.6f}, {p["lon"]:.6f} | {p["heading_deg"]:.0f}° | {w:.0f} x {l:.0f} x {h:.0f} m |')
    return "\n".join(rows)
def budget(cats, items):
    rows = ["| Category | Assets | Full | `_lod1` | `_lod2` | Full GLB |", "|---|--:|--:|--:|--:|--:|"]
    for c in cats:
        mine = [a for a in items if a["cat"] == c["id"]]; tri = [[a["steps"][i]["tri"] for a in mine if len(a["steps"]) > i and a["steps"][i]["tri"]] for i in range(3)]
        rows.append(f'| [{c["title"]}]({HUB}/wiki/{c["title"]}) | {len(mine)} | ' + " | ".join(number(round(median(t))) if t else "" for t in tri) + f' | {megabytes(median(a["steps"][0]["bytes"] for a in mine if a["steps"]))} |')
    return "\n".join(rows)
def every(items):
    rows = ["| Asset | Category | Full | `_lod1` | `_lod2` | Full GLB |", "|---|---|--:|--:|--:|--:|"]
    for a in sorted((a for a in items if a["steps"]), key=lambda a: a["steps"][0]["tri"] or 0): t = [number(s["tri"]) for s in a["steps"]] + ["", ""]; rows.append(f'| [`{a["name"]}`]({GALLERY}/#{a["name"]}) | {a["cat"]} | {t[0]} | {t[1]} | {t[2]} | {megabytes(a["steps"][0]["bytes"])} |')
    return "\n".join(rows)
def heroes(items, across=2):
    """Every hero model with the comparison picture and a link for each texture size."""
    have = [a for a in items if a["hero"]]; rows = ["<table>"]
    for i in range(0, len(have), across):
        rows.append("<tr>")
        for a in have[i:i + across]: rows.append(f'<td width="{100 // across}%" valign="top"><a href="{GALLERY}/#{a["name"]}"><img src="{RAW}/{folder(a)}/hero_closeup.webp" width="420" alt="{escape(a["title"])}, the normal model on the left and the hero on the right"></a><br><b>{escape(a["title"])}</b> <code>{a["name"]}</code><br><sub>{number(a["steps"][0]["tri"])} → {number(a["hero"]["tri"])} triangles</sub><br>{hero_links(a, True)}</td>')
        rows.append("</tr>")
    return "\n".join(rows + ["</table>"]) if have else "None yet."
def rights(items):
    rows = ["| Building | Why we can offer it |", "|---|---|"]; same = {}
    for a in items:
        if a["rights"]: same.setdefault(a["rights"], []).append(f'[{a["title"].split(",")[0]}]({GALLERY}/#{a["name"]})')
    return "\n".join(rows + [f"| {'<br>'.join(names)} | {why} |" for why, names in same.items()])
def helpers():
    """One line for every module in tools/lib, taken from its docstring."""
    import ast; rows = ["| Module | What it holds |", "|---|---|"]
    for f in sorted((ROOT / "tools/lib").glob("*.py")):
        d = " ".join((ast.get_docstring(ast.parse(f.read_text())) or "").split()); s = re.split(r"(?<=[.:]) ", d)[0].rstrip(".:"); rows.append(f"| [`{f.name}`]({HUB}/blob/main/tools/lib/{f.name}) | {s} |")
    return "\n".join(rows)
def wanted(line): return re.sub(r"^- (.+?): (.*)$", lambda m: f"| **{m[1]}** | {m[2]} | [Take this one]({new_asset(m[1])}) |", line)
def build_wiki(out, items, cats):
    out.mkdir(parents=True, exist_ok=True)
    words = {"count": number(len(items)), "categories": str(len(cats)), "gallery": GALLERY, "hub": HUB, "raw": RAW, "repo": REPO, "folder": NAME, "blends": str(sum(a["blend"] for a in items)), "index": index(cats, items), "map": world_map(items), "places": places(items), "rights": rights(items), "heroes": heroes(items), "herocount": number(sum(bool(a["hero"]) for a in items)), "budget": budget(cats, items), "every": every(items), "helpers": helpers(), "example": (ROOT / "wiki/example.py").read_text().rstrip()}
    edit = lambda path: f"\n\n---\n<sub>[Improve this page]({HUB}/edit/main/{path}). Wiki pages are built from the repository, so edits go there.</sub>\n"
    def fill(text, path):
        text = re.sub(r"\{\{stl (\w+)\}\}", lambda m: turn_block(m[1]), text); text = re.sub(r"(?:^- .+?: .*\n?)+(?=\{\{wanted\}\})", lambda m: "| Asset | What to model | |\n|---|---|---|\n" + "\n".join(wanted(l) for l in m[0].strip().split("\n")) + "\n", text, flags=re.M).replace("{{wanted}}\n", "")
        text = re.sub(r"\{\{(\w+)\}\}", lambda m: words[m[1]], text); return text.rstrip() + (edit(path) if path else "\n")
    for p in sorted((ROOT / "wiki").glob("*.md")):
        text = p.read_text()
        if p.stem == "_Sidebar": text = text.replace("{{browse}}", "\n".join(f'- [{c["title"]}]({HUB}/wiki/{c["title"]}) {sum(a["cat"] == c["id"] for a in items)}' for c in cats))
        (out / p.name).write_text(fill(text, None if p.stem.startswith("_") else f"wiki/{p.name}"))
    for c in cats:
        mine = [a for a in items if a["cat"] == c["id"]]; parts = [c["about"], c["more"], cards(mine), c["notes"]]; turn = TURN.get(c["id"]); found = [a for a in mine if a["name"] == turn and len(a["steps"]) > 2]
        if found: parts.insert(2, f"### Turn it around\n\nDrag the model. This is `{turn}` at its lowest level of detail, without colours; the [gallery]({GALLERY}/#{turn}) has the full one.\n\n" + stl(ROOT / folder(found[0]) / found[0]["steps"][2]["file"], turn))
        (out / f"{c['title']}.md").write_text(fill("\n\n".join(p for p in parts if p), f"wiki/category/{c['id']}.md"))

# ---------------------------------------------------------------- gallery
def pack_server(out):
    """The MCP server as a package, so that npx can start it from the address of the gallery."""
    def plain(i): i.mode, i.mtime, i.uid, i.gid, i.uname, i.gname = 0o644, 0, 0, 0, "", ""; return i
    with tarfile.open(out / "mcp.tgz", "w:gz") as t:
        for name, path in (("package.json", "tools/mcp/package.json"), ("server.mjs", "tools/mcp/server.mjs"), ("LICENSE", "tools/LICENSE")): t.add(ROOT / path, f"package/{name}", filter=plain)
def made(out, items):
    """made.html: what other people built and wrote, and which sites list the pack, from site/made.json. A picture of a game belongs to its maker: "shots" are pictures in site/made that the licence of the game or a yes from its maker lets us show, and "licence" is that licence. "cover" is the picture that the game's own page gives out for links to it. It stays on that site; when it is gone from there, the shelf shows a model instead. "ours" are our own hero pictures of models that the game uses, for as long as there is nothing from the game itself; the first one stands for the game on the shelf. "go" is the word on the button when it is not Play. "video" is a preview of the game on YouTube, by its maker and higher than wide; it opens on this page. A video with "wide" is wider than high. A name that is not in the pack, or a picture that is not there, stops the build."""
    own = lambda n: next((ROOT / "assets").glob(f"*/{n}/hero.webp"), ROOT / n); d = json.loads((ROOT / "site/made.json").read_text()); title = {a["name"]: a["title"].split(",")[0] for a in items}; page = (ROOT / "site/made.html").read_text(); wrong = {n for e in d["games"] + d["videos"] for n in e["uses"]} - set(title) | {f for g in d["games"] for f in g.get("shots", {}) if not (ROOT / "site/made" / f).is_file()} | {n for g in d["games"] for n in g.get("ours", {}) if n not in g["uses"] or not own(n).is_file()}
    if wrong: sys.exit(f"site/made.json names models that are not in the pack, or pictures that are not in site/made: {', '.join(sorted(wrong))}")
    def cast(names): return '<ul class="cast">' + "".join(f'<li><a href="./#{n}"><img src="thumbs/{n}.webp" alt="" loading="lazy" width="540" height="360">{escape(title[n])}</a></li>' for n in names) + "</ul>"
    def face(g):
        if g.get("shots"): src = f"made/{escape(next(iter(g['shots'])))}"
        elif g.get("cover"): src = escape(g["cover"][0])
        else: n = next(iter(g["ours"])); src = f"made/{n}_card.webp"; subprocess.run(["cwebp", "-quiet", "-q", "82", "-resize", "1080", "0", str(own(n)), "-o", str(out / src)], check=True)
        return f'<a class="face" href="{escape(g["link"])}" tabindex="-1" aria-hidden="true"><img src="{src}" alt="" loading="lazy" width="1200" height="750" onerror="this.onerror=null;this.src=\'thumbs/{g["uses"][0]}.webp\'"></a>'
    def reel(g):
        if g.get("cover") and not g.get("shots"): return f'<div class="shots"><img class="cover" src="{escape(g["cover"][0])}" alt="{escape(g["cover"][1])}" loading="lazy" width="1200" height="630" onerror="this.closest(\'.shots\').remove()"><p class="rights">Title picture from {escape(g["cover"][0].split("/")[2])}</p></div>'
        if g.get("ours") and not g.get("shots"):
            for n in g["ours"]: shutil.copy(own(n), out / "made" / f"{n}.webp")
            pictures = "".join(f'<figure><a href="./#{n}"><img src="made/{n}.webp" alt="{escape(title[n])}" loading="lazy" width="1800" height="1200"></a><figcaption>{escape(say)}</figcaption></figure>' for n, say in g["ours"].items())
            return f'<div class="shots"><div class="reel" role="group" aria-label="Models in {escape(g["name"])}" tabindex="0">{pictures}</div><p class="rights">Our own pictures of models in the game, not scenes from it.</p></div>'
        if not g.get("shots"): return ""
        pictures = "".join(f'<figure><img src="made/{escape(f)}" alt="" loading="lazy" width="1200" height="800"><figcaption>{escape(say)}</figcaption></figure>' for f, say in g["shots"].items())
        return f'<div class="shots"><div class="reel" role="group" aria-label="Pictures from {escape(g["name"])}" tabindex="0">{pictures}</div>' + (f'<p class="rights">Pictures from the game by {escape(g["by"])}, <a href="{escape(g["licence"][1])}">{escape(g["licence"][0])}</a>.</p>' if g.get("licence") else "") + "</div>"
    def preview(g): return f'<a class="watch" href="https://www.youtube.com/shorts/{g["video"]}" data-video="{g["video"]}" data-title="{escape(g["name"])}, a preview by {escape(g["by"])}">Watch the preview</a>' if g.get("video") else ""
    def who(g): return f'<p class="by">by <a href="{escape(g["home"])}">{escape(g["by"])}</a></p>' if g.get("by") else ""  # a game may keep quiet about who made it
    def also(e): return f'<p class="also">{" ".join(f"""<a href="{escape(to)}">{escape(where)}</a>""" for where, to in e["also"].items())}</p>' if e.get("also") else ""
    def game(g):
        i = f"in-{re.sub(r'[^a-z0-9]+', '-', g['name'].lower()).strip('-')}"; word = g.get("go") or ("See the code" if g["link"].startswith("https://github.com/") else "Play"); name = escape(g["name"]); many = f'{len(g["uses"])} model{"s" if len(g["uses"]) != 1 else ""}'
        sheet = f'<div class="sheet" id="{i}" popover role="dialog" aria-labelledby="{i}-t"><div class="bar"><h4 id="{i}-t">{name}</h4><button type="button" popovertarget="{i}" popovertargetaction="hide" autofocus>Close</button></div>{reel(g)}<p class="uses">Uses {len(g["uses"])} of the models</p>{cast(g["uses"])}</div>'
        return f'<article class="game">{face(g)}<h3>{name}</h3>{who(g)}<p class="about">{escape(g["about"])}</p><div class="do"><a class="go" href="{escape(g["link"])}" aria-label="{word}: {name}">{word}</a>{preview(g)}<button type="button" popovertarget="{i}" aria-label="{many} in {name}">{many}</button></div>{also(g)}{sheet}</article>'
    def using(names):
        few = 4 if len(names) > 6 else 6; links = [f'<a href="./#{n}">{escape(title[n])}</a>' for n in names]; rest = links[few:]
        return (f'<p class="using">With {", ".join(links[:few])}</p>' if names else "") + (f'<details class="rest"><summary>and {len(rest)} more</summary><p>{", ".join(rest)}</p></details>' if rest else "")
    def film(v):
        return f'<article class="film"><a class="poster" href="https://www.youtube.com/{"watch?v=" if v.get("wide") else "shorts/"}{v["youtube"]}" data-video="{v["youtube"]}"{" data-wide" if v.get("wide") else ""}><span>{escape(v["maker"])}</span><h3 lang="{v["lang"]}">{escape(v["title"])}</h3><span class="press">Play</span></a><p>{escape(v["about"])}</p>{using(v["uses"])}{also(v)}</article>'
    def post(p): day = date.fromisoformat(p["date"]); return f'<li><time datetime="{day}">{day.day} {day:%b %Y}</time><span><a href="{escape(p["link"])}">{escape(p["who"])}</a> on {escape(p["where"])}</span><p>{escape(p["about"])}</p>{also(p)}</li>'
    def place(c): return f'<li><a href="{escape(c["link"])}">{escape(c["name"])}</a><p>{escape(c["about"])}</p></li>'
    words = dict(games="\n".join(map(game, d["games"])), videos="\n".join(map(film, d["videos"])), posts="\n".join(map(post, sorted(d["posts"], key=lambda p: p["date"], reverse=True))), collections="\n".join(map(place, d["collections"])), games_count=len(d["games"]), videos_count=len(d["videos"]), posts_count=len(d["posts"]), collections_count=len(d["collections"]), models=len({n for e in d["games"] + d["videos"] for n in e["uses"]}))
    (out / "made.html").write_text(re.sub(r"\{\{(\w+)\}\}", lambda m: str(words[m[1]]), page))
def packs(items):
    """Models that belong together, from site/packs.json. A name that is not in the pack of assets stops the build."""
    d = json.loads((ROOT / "site/packs.json").read_text()); wrong = {n for p in d for n in p["models"]} - {a["name"] for a in items}
    if wrong: sys.exit(f"site/packs.json names models that are not there: {', '.join(sorted(wrong))}")
    return d
def build_gallery(out, items, cats):
    for d in ("thumbs", "models"): (out / d).mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "site").iterdir():
        if f.is_file(): shutil.copy(f, out / f.name)
    shutil.copytree(ROOT / "site/made", out / "made", dirs_exist_ok=True)
    made(out, items); play.build(out / "play"); pack_server(out)
    for f in ("street.webp", "street.json", "street-wiki.webp", "social.png"):
        if (ROOT / "docs" / f).exists(): shutil.copy(ROOT / "docs" / f, out / f)
        else: print(f"docs/{f} is not in this copy, so the gallery goes without it")
    def small(a, name, *how): subprocess.run(["cwebp", "-quiet", "-q", "80", *how, str(ROOT / folder(a) / "preview.png"), "-o", str(out / "thumbs" / f"{name}.webp")], check=True)
    for c, a in faces(cats, items).items():  # cut to one shape, so that the index of the wiki lines up
        w, h = struct.unpack(">II", (ROOT / folder(a) / "preview.png").read_bytes()[16:24]); W, H = min(w, h * 3 // 2), min(h, w * 2 // 3); small(a, f"category-{c}", "-crop", str((w - W) // 2), str((h - H) // 5), str(W), str(H), "-resize", "360", "0")
    def one(a):
        small(a, a["name"], "-resize", "540", "0")
        if a["hero"] and a["hero"]["web"]: shutil.copy(HERO / f"{a['name']}_hero_web.glb", out / "models")
        for i, s in enumerate(a["steps"]):  # one light version is served here: that of the hero, or else the lighter normal ones. The rest comes from the repository, because GitHub Pages has room for 1 GB
            if not (a["hero"] and a["hero"]["web"]) and (i or len(a["steps"]) == 1): shutil.copy(ROOT / folder(a) / s["file"], out / "models" / s["file"]); s["here"] = True
    with ThreadPoolExecutor() as pool: list(pool.map(one, items))
    (out / "data.json").write_text(json.dumps(dict(hub=HUB, raw=RAW, home=GALLERY + "/", packs=packs(items), categories=[{k: c[k] for k in ("id", "title", "about")} for c in cats], assets=items), ensure_ascii=False, separators=(",", ":"))); play.stamp(out)
if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1]); items = load(); names = {a["cat"] for a in items}; cats = [category(c) for c in [c for c in ORDER if c in names] + sorted(names - set(ORDER))]; items.sort(key=lambda a: ([c["id"] for c in cats].index(a["cat"]), a["title"]))
    build_gallery(out / "gallery", items, cats); build_wiki(out / "wiki", items, cats); print(len(items), "assets,", len(cats), "categories,", megabytes(sum(p.stat().st_size for p in (out / "gallery").rglob("*") if p.is_file())), "gallery,", len(list((out / "wiki").iterdir())), "wiki pages")
