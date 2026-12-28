"""Takes a picture of the front and of the back of assets, so that a reviewer sees them without opening a file.
    python3 tools/site/look.py --since origin/main --out dist/look     the assets that changed
    python3 tools/site/look.py becak joglo --out dist/look             the ones listed
BLENDER names the program if it is not on the path. Only the GLB files are opened, never a .blend."""
import argparse, math, os, pathlib, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve(); MOST = 12  # assets in one go
def picture(glb, out):
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=glb); s = bpy.context.scene; P = [o.matrix_world @ Vector(c) for o in s.objects if o.type == "MESH" for c in o.bound_box]; lo, hi = (Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)); mid, size = (lo + hi) / 2, max((hi - lo).length, 1e-3)
    r = s.render; r.engine = "CYCLES"; s.cycles.samples = 24; s.cycles.use_denoising = False; r.resolution_x, r.resolution_y = 900, 675; w = s.world = bpy.data.worlds.new("sky"); w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value, b.inputs[1].default_value = (.62, .72, .85, 1), .7
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.2; cam = s.camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera")); cam.data.lens, cam.data.clip_start, cam.data.clip_end = 45, size / 1000, size * 20; [s.collection.objects.link(o) for o in (sun, cam)]
    for side, turn in ("front", 32), ("back", 212):
        a = math.radians(turn); d = Vector((math.sin(a) * .94, -math.cos(a) * .94, .34)); cam.location = mid + d * size * 1.45; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sun.rotation_euler = (math.radians(48), 0, a - math.radians(35)); r.filepath = f"{out}_{side}.png"; bpy.ops.render.render(write_still=True)
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("names", nargs="*"); p.add_argument("--since"); p.add_argument("--out", default="dist/look"); a = p.parse_args(); sys.path.insert(0, str(HERE.parent)); import check
    root = check.ROOT; out = pathlib.Path(a.out).resolve(); blender = os.environ.get("BLENDER") or shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"
    if a.since: subprocess.run(["git", "-c", "core.quotepath=off", "sparse-checkout", "list"], cwd=root, capture_output=True).returncode or subprocess.run(["git", "sparse-checkout", "add", "--", *folders(root, a.since)], cwd=root, check=True); found = check.changed(a.since)
    else: found = [f for n in a.names for f in (root / "assets").glob(f"*/{n}")]
    glbs = [g for f in found if (g := f / f"{f.name}.glb").is_file() and not g.is_symlink()]; print(len(glbs), "assets to look at" + (f", only the first {MOST}" if len(glbs) > MOST else "")); out.mkdir(parents=True, exist_ok=True); bad = 0
    for g in glbs[:MOST]:
        r = subprocess.run([blender, "-b", "--factory-startup", "--disable-autoexec", "--python-exit-code", "1", "-P", HERE, "--", g, out / g.stem], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); bad += bool(r.returncode); print(f"{'ERROR' if r.returncode else 'ok':6}{g.stem}" + ("\n" + r.stdout[-1500:] if r.returncode else ""), flush=True)
    return 1 if bad else 0
def folders(root, since):
    """The folders of the changed assets, also when they are not on the disk yet."""
    files = subprocess.run(["git", "diff", "--name-only", "--no-renames", "-z", f"{since}...HEAD", "--", "assets"], cwd=root, capture_output=True, text=True, check=True).stdout.split("\0"); return sorted({"/".join(f.split("/")[:3]) for f in files if f.count("/") > 2}) or ["tools"]
if __name__ == "__main__": picture(*sys.argv[sys.argv.index("--") + 1:]) if "bpy" in sys.modules or "--factory-startup" in sys.argv else sys.exit(main())
