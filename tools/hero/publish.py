"""Takes finished hero models into the pack. Look at the pictures first, they are in the artifacts look-<name> of the run.
    python3 tools/hero/publish.py angkot becak --run 1234567890
Moves the GLB files to the release on GitHub (they do not pass through your computer), puts hero.json and the pictures into the folders of the assets, and refreshes the lists. Then commit the folders. Needs gh."""
import argparse, json, pathlib, shutil, subprocess, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
def gh(*args): return subprocess.run(["gh", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout
def runs(): return json.loads(gh("run", "list", "--workflow", "hero-release.yml", "--limit", "20", "--json", "databaseId,status,conclusion,displayTitle"))
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("names", nargs="+"); p.add_argument("--run", required=True); a = p.parse_args(); made = {}
    with tempfile.TemporaryDirectory() as t:
        for n in a.names:
            gh("run", "download", a.run, "--name", f"look-{n}", "--dir", f"{t}/{n}"); to = next(ROOT.glob(f"assets/*/{n}")); made[n] = json.loads(pathlib.Path(t, n, "hero.json").read_text())
            for f in "hero.json", "hero.webp", "hero_closeup.webp": shutil.copy(pathlib.Path(t, n, f), to / f)
    before = {r["databaseId"] for r in runs()}; gh("workflow", "run", "hero-release.yml", "-f", f"run={a.run}", "-f", f"assets={' '.join(a.names)}"); title = "Publish hero: " + " ".join(a.names); run = None
    while not run or run["status"] != "completed": time.sleep(8); run = next((r for r in runs() if r["displayTitle"] == title and r["databaseId"] not in before), None)
    if run["conclusion"] != "success": sys.exit(f"The upload failed, see: gh run view {run['databaseId']} --log-failed")
    there = {f["name"]: f["size"] for f in json.loads(gh("release", "view", "hero", "--json", "assets"))["assets"]}
    for n, h in made.items():
        for k, size in {**h["files"], "web": h["web"]}.items():
            if there.get(f"{n}_hero_{k}.glb") != size: sys.exit(f"{n}_hero_{k}.glb on the release does not have {size} bytes")
    subprocess.run([sys.executable, ROOT / "tools/catalog.py"], check=True); print("ready to commit:", " ".join(str(next(ROOT.glob(f"assets/*/{n}")).relative_to(ROOT)) for n in a.names), "assets/catalog.json CATALOG.md README.md")
if __name__ == "__main__": main()
