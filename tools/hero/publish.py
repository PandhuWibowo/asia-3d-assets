"""Takes finished hero models into the pack. Look at the pictures first, they are in the artifacts look-<name> of the run.
    python3 tools/hero/publish.py angkot becak --run 1234567890 [--photos 1234567999]
Moves the GLB files to a release on GitHub (they do not pass through your computer; hero.json says which release), puts hero.json and the pictures into the folders of the assets, and refreshes the lists. Then commit the folders. --photos = the run that took the pictures again. With --run release only the pictures change, and with --web only the light copies for the gallery and the game. Needs gh."""
import argparse, json, pathlib, re, shutil, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
def gh(*args): return subprocess.run(["gh", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout
def runs(): return json.loads(gh("run", "list", "--workflow", "hero-release.yml", "--limit", "20", "--json", "databaseId,status,conclusion,displayTitle"))
def homes():
    """The releases with hero models and the sizes of their files. A release takes 1000 files, so there are several."""
    tags = [r["tagName"] for r in json.loads(gh("release", "list", "--limit", "100", "--json", "tagName")) if re.fullmatch(r"hero(-\d+)?", r["tagName"])]
    return {t: {f["name"]: f["size"] for f in json.loads(gh("release", "view", t, "--json", "assets"))["assets"]} for t in tags}
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("names", nargs="+"); p.add_argument("--run", required=True); p.add_argument("--photos"); p.add_argument("--web", action="store_true"); a = p.parse_args(); made = {}
    with tempfile.TemporaryDirectory() as t:
        for n in a.names:
            gh("run", "download", a.photos or a.run, "--name", f"look-{n}", "--dir", f"{t}/{n}"); to = next(ROOT.glob(f"assets/*/{n}")); made[n] = json.loads(pathlib.Path(t, n, "hero.json").read_text())
            if a.web: made[n] = {**json.loads((to / "hero.json").read_text()), "web": made[n]["web"]}; (to / "hero.json").write_text(json.dumps(made[n], indent=1) + "\n"); continue
            for f in "hero.json", "hero.webp", "hero_closeup.webp": shutil.copy(pathlib.Path(t, n, f), to / f)
    before = {r["databaseId"] for r in runs()} if a.run != "release" else set(); title = "Publish hero: " + " ".join(a.names); run = dict(status="completed", conclusion="success") if a.run == "release" else None
    if not run: gh("workflow", "run", "hero-release.yml", "-f", f"run={a.run}", "-f", f"assets={' '.join(a.names)}")
    while not run or run["status"] != "completed": time.sleep(8); run = next((r for r in runs() if title.startswith(r["displayTitle"].rstrip("…. ")) and r["databaseId"] not in before), None)  # GitHub cuts long titles
    if run["conclusion"] != "success": sys.exit(f"The upload failed, see: gh run view {run['databaseId']} --log-failed")
    there = homes()
    for n, h in made.items():
        want = {f"{n}_hero_{k}.glb": size for k, size in {**h["files"], "web": h["web"]}.items()}; h["release"] = next((tag for tag, has in there.items() if want.items() <= has.items()), None)
        if not h["release"]: sys.exit(f"No release has the files of {n} in the sizes that hero.json gives")
        (next(ROOT.glob(f"assets/*/{n}")) / "hero.json").write_text(json.dumps(h, indent=1) + "\n")
    subprocess.run([sys.executable, ROOT / "tools/catalog.py"], check=True); print("ready to commit:", " ".join(str(next(ROOT.glob(f"assets/*/{n}")).relative_to(ROOT)) for n in a.names), "assets/catalog.json CATALOG.md README.md")
if __name__ == "__main__": main()
