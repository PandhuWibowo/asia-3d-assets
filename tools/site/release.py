"""Packs dist/monochrome/ into one ZIP per asset and one per category, and puts them on the GitHub release `monochrome`. Needs the output of tools/monochrome.py.
    python3 tools/site/release.py             packs, and shows what would change
    python3 tools/site/release.py --upload    also uploads what is new or different, and removes the ZIPs of assets that are gone
The ZIPs come out the same for the same input, so only real changes are uploaded. The folders inside are those of assets/, so unpacking all of them gives a second set with the same names."""
import hashlib, json, os, pathlib, shutil, subprocess, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from build import GALLERY, HUB, ORDER, REPO, ROOT, category, load
TAG = "monochrome"; SOURCE = ROOT / "dist/monochrome"; OUT = ROOT / "dist/monochrome-zip"; BATCH = 30  # GitHub allows about 80 uploads a minute
def gh(*a, **k): return subprocess.run(["gh", *a, "--repo", REPO], capture_output=True, text=True, **k)
def licence(assets):
    lines = [f'"{a["title"]}" from Asia 3D Assets by PandhuWibowo{" and " + a["author"] if a["author"] else ""}, {HUB}, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changed: colours turned to grey.{" " + a["also"] if a["also"] else ""}' for a in assets]
    return "Put this in your credits:\n\n" + "\n".join(lines) + "\n"
def pack(job):
    name, assets = job; path = OUT / f"{name}.zip"; members = [("LICENCE.txt", licence(assets).encode())]
    if any("Rocketbox" in a["also"] for a in assets): members.append(("LICENSE-Rocketbox.txt", (ROOT / "LICENSE-Rocketbox.txt").read_bytes()))
    if any("ICT-FaceKit" in a["also"] for a in assets): members.append(("LICENSE-ICT-FaceKit.txt", (ROOT / "LICENSE-ICT-FaceKit.txt").read_bytes()))
    with zipfile.ZipFile(path, "w") as z:
        def add(n, data): z.writestr(zipfile.ZipInfo(n, (2020, 1, 1, 0, 0, 0)), data, zipfile.ZIP_DEFLATED, 6)
        for n, data in members: add(n, data)
        for a in assets:
            for f in sorted(p for p in (SOURCE / a["cat"] / a["name"]).rglob("*") if p.is_file()): add(str(f.relative_to(SOURCE)), f.read_bytes())
    return path.name, "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
def notes(assets):
    cats = [c for c in ORDER if any(a["cat"] == c for a in assets)] + sorted({a["cat"] for a in assets} - set(ORDER)); link = f"{HUB}/releases/download/{TAG}"
    rows = [f'| {category(c)["title"]} | {sum(a["cat"] == c for a in assets)} | [all-{c}.zip]({link}/all-{c}.zip) ({(OUT / f"all-{c}.zip").stat().st_size / 1e6:.0f} MB) |' for c in cats]
    return f"""Every asset in shades of grey, with the same shapes, levels of detail, animations, glass, and lamps as the ones in colour. The files keep their names, so they can take the place of the coloured ones.

[Look at them in the gallery]({GALLERY}/?mono). The button there downloads a single asset. These are whole categories:

| Category | Assets | Download |
|---|--:|---|
{chr(10).join(rows)}

For everything at once, with the [GitHub CLI](https://cli.github.com): `gh release download {TAG} --repo {REPO} --pattern "all-*.zip"`

The models are CC BY 4.0, and each ZIP holds the line for your credits. GitHub Actions makes these files again when an asset changes.
"""
if __name__ == "__main__":
    assets = [a for a in load() if (SOURCE / a["cat"] / a["name"]).is_dir()]; missing = len(load()) - len(assets)
    if not assets: sys.exit("dist/monochrome/ is empty: run tools/monochrome.py first")
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True); jobs = [(a["name"], [a]) for a in assets] + [(f"all-{c}", [a for a in assets if a["cat"] == c]) for c in sorted({a["cat"] for a in assets})]
    with ThreadPoolExecutor(4) as pool: made = dict(pool.map(pack, jobs))
    found = gh("release", "view", TAG, "--json", "assets"); there = {a["name"]: a.get("digest") for a in json.loads(found.stdout)["assets"]} if found.returncode == 0 else {}
    if found.returncode and "not found" not in found.stderr: sys.exit(found.stderr)
    new = sorted(n for n in made if there.get(n) != made[n]); gone = sorted(set(there) - set(made)) if not missing else []
    print(f"{len(made)} ZIPs, {sum(p.stat().st_size for p in OUT.iterdir()) / 1e6:.0f} MB. To upload: {len(new)}. To remove: {len(gone)}." + (f" {missing} assets have no monochrome copy." if missing else ""))
    (OUT / "notes.md").write_text(notes(assets))
    if "--upload" not in sys.argv: sys.exit()
    how = ("edit",) if found.returncode == 0 else ("create", "--target", os.environ.get("GITHUB_SHA", "main")); gh("release", how[0], TAG, *how[1:], "--title", "Black and white", "--notes-file", str(OUT / "notes.md"), "--latest=false", check=True)
    for i in range(0, len(new), BATCH):
        start = time.time(); batch = [str(OUT / n) for n in new[i:i + BATCH]]
        for attempt in range(4):
            done = gh("release", "upload", TAG, *batch, "--clobber")
            if done.returncode == 0: break
            print(done.stderr.strip(), flush=True); time.sleep(60 * (attempt + 1))
        else: sys.exit("the upload did not go through")
        print(f"{min(i + BATCH, len(new))} of {len(new)} uploaded", flush=True)
        if i + BATCH < len(new): time.sleep(max(0, 30 - (time.time() - start)))
    for n in gone: gh("release", "delete-asset", TAG, n, "--yes", check=True)
