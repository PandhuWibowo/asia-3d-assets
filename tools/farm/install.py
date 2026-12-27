"""Puts Blender and Godot into a folder on Linux x86-64, without root: python3 install.py /tools
Both come from their official sites and have to match the checksums below. The few system libraries that Blender expects come from the distribution, through apt."""
import hashlib, os, pathlib, shutil, subprocess, sys, tarfile, time, urllib.request, zipfile
BLENDER = "5.3.1", "sha256", "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe"
GODOT = "4.8-stable", "sha512", "3b56f9fe8f0ea24c9af9ed820d6f7897664aef4aa0fba5fa8cfc2ed6022782bba1a7a1ca69b940e680b0e942b3e154c651db1609c9eb9c96f31f2fad8352193b"
LIBRARIES = "libx11-6 libxcb1 libxau6 libxdmcp6 libxext6 libxrender1 libxxf86vm1 libxfixes3 libxi6 libxkbcommon0 libsm6 libice6 libuuid1 libbsd0 libmd0 libgl1 libglvnd0 libglx0 libegl1 libfontconfig1 libfreetype6 libexpat1 libpng16-16t64 libbrotli1".split()
to = pathlib.Path(sys.argv[1]).resolve(); work = to / "download"; shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True); start = time.time()
def say(*a): print(f"{time.time() - start:5.0f} s", *a, flush=True)
def fetch(url, kind, wanted):
    path = work / url.rsplit("/", 1)[1]; h = hashlib.new(kind)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60) as r, open(path, "wb") as f:
        while block := r.read(1 << 20): f.write(block); h.update(block)
    if h.hexdigest() != wanted: sys.exit(f"{path.name}: the checksum is wrong, nothing was installed from it")
    say(path.name, f"{path.stat().st_size / 1e6:.0f} MB, checksum right"); return path
def quiet(command, **k):
    r = subprocess.run(command, capture_output=True, text=True, **k)
    if r.returncode: sys.exit(f"{command[0]} failed: {r.stderr[-2000:]}")
    return r.stdout
def put(folder, name):
    """Takes the place of an older version only when the new one is complete."""
    shutil.rmtree(to / name, ignore_errors=True); folder.rename(to / name)
v = BLENDER[0]; path = fetch(f"https://download.blender.org/release/Blender{v.rsplit('.', 1)[0]}/blender-{v}-linux-x64.tar.xz", *BLENDER[1:])
with tarfile.open(path) as t: t.extractall(work / "blender", filter="data")
put(next((work / "blender").iterdir()), "blender"); path.unlink(); say("Blender", v)
v = GODOT[0]; path = fetch(f"https://github.com/godotengine/godot/releases/download/{v}/Godot_v{v}_linux.x86_64.zip", *GODOT[1:])
with zipfile.ZipFile(path) as z: z.extractall(work / "godot")
f = next((work / "godot").iterdir()); f.chmod(0o755); f.rename(work / "godot/godot"); put(work / "godot", "godot"); path.unlink(); say("Godot", v)
for d in "state/lists/partial", "cache/archives/partial", "debs": (work / "apt" / d).mkdir(parents=True)
apt = ["apt-get", "-q", "-o", f"Dir::State={work}/apt/state", "-o", "Dir::State::status=/var/lib/dpkg/status", "-o", f"Dir::Cache={work}/apt/cache", "-o", "Debug::NoLocking=1"]
quiet([*apt, "update"]); quiet([*apt, "download", *LIBRARIES], cwd=work / "apt/debs"); (work / "lib").mkdir()
for d in (work / "apt/debs").glob("*.deb"): quiet(["dpkg-deb", "-x", d, work / "apt/root"])
for f in (work / "apt/root").rglob("*.so.*"): shutil.copy2(f, work / "lib" / f.name, follow_symlinks=False)
put(work / "lib", "lib"); shutil.rmtree(work); say(len(LIBRARIES), "libraries")
env = {**os.environ, "LD_LIBRARY_PATH": f"{to}/lib"}
missing = [l.strip() for l in quiet(["ldd", to / "blender/blender"], env=env).splitlines() if "not found" in l]
if missing: sys.exit("Blender misses " + ", ".join(missing))
for c in [to / "blender/blender", "--version"], [to / "godot/godot", "--version", "--headless"]: say(quiet(c, env=env).strip().splitlines()[0])
print("FARM installed", BLENDER[0], GODOT[0])
