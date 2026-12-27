"""Renders some of the samples of a Blender file and keeps them unfinished, for merge.py. Runs inside Blender:
    blender -b scene.blend --python-exit-code 1 -P part.py -- '{"samples": 256, "start": 0, "count": 64, "width": 3840, "threads": 2, "cameras": [], "out": "folder"}'
All shares follow the same sampling pattern and only start at another place in it. Their average is what one machine gets when it renders all samples.
Adaptive sampling is off, so every pixel gets every sample. Denoising has to wait until the shares are together."""
import json, os, re, sys, time, warnings
warnings.simplefilter("ignore", DeprecationWarning)
import bpy, numpy as np, OpenImageIO as oiio
PASSES = ("Combined.R", "Combined.G", "Combined.B", "Combined.A", "Denoising Albedo.R", "Denoising Albedo.G", "Denoising Albedo.B", "Denoising Normal.X", "Denoising Normal.Y", "Denoising Normal.Z")
def slim(source, target):
    """Keeps the picture and the two passes that help the denoiser, as one lossless EXR with 16-bit floats."""
    f = oiio.ImageInput.open(source); found = {}; i = 0
    while f.seek_subimage(i, 0):  # Blender writes every pass as an image of its own
        px = f.read_image(oiio.FLOAT); found |= {n.split(".", 1)[1]: px[:, :, k] for k, n in enumerate(f.spec().channelnames)}; i += 1
    f.close(); a = np.stack([found[n] for n in PASSES], 2); spec = oiio.ImageSpec(a.shape[1], a.shape[0], len(PASSES), oiio.HALF); spec.channelnames = PASSES; spec.attribute("compression", "zip")
    f = oiio.ImageOutput.create(target)
    if not (f.open(target, spec) and f.write_image(np.ascontiguousarray(a))): sys.exit(f"part.py: cannot write {target}: {f.geterror()}")
    f.close(); os.remove(source)
job = json.loads(sys.argv[sys.argv.index("--") + 1]); sc = bpy.context.scene; r, c = sc.render, sc.cycles
layers = [v for v in sc.view_layers if v.use]
if len(layers) != 1: sys.exit("part.py: the scene has to have one view layer in use")
if sc.compositing_node_group: print("FARM note: the compositing nodes of the scene are left out")
size = r.resolution_x * r.resolution_percentage // 100, r.resolution_y * r.resolution_percentage // 100
if job["width"]: size = job["width"], round(size[1] * job["width"] / size[0])
r.engine = "CYCLES"; c.device = "CPU"; r.threads_mode = "FIXED"; r.threads = job["threads"]
r.resolution_x, r.resolution_y = size; r.resolution_percentage = 100; r.use_compositing = r.use_sequencer = False
c.samples = job["samples"]; c.use_sample_subset = True; c.sample_offset = job["start"]; c.sample_subset_length = job["count"]
c.use_adaptive_sampling = c.use_denoising = False; c.time_limit = 0; layers[0].cycles.denoising_store_passes = True
s = r.image_settings; s.media_type = "MULTI_LAYER_IMAGE"; s.file_format = "OPEN_EXR_MULTILAYER"; s.color_depth = "16"; s.exr_codec = "ZIP"; r.use_file_extension = False
os.makedirs(job["out"], exist_ok=True)
state = {"name": "", "at": 0}
def progress(text, *_):
    m, t = re.search(r"Sample (\d+)/(\d+)", text), re.search(r"Rendered (\d+)/(\d+) Tiles", text); done, all_ = map(int, t.groups()) if t else (0, 1)
    if m and time.time() - state["at"] > 10: state["at"] = time.time(); print(f'FARM at {state["name"]} {done * int(m[2]) + int(m[1])}/{all_ * int(m[2])}', flush=True)
bpy.app.handlers.render_stats.append(progress)
for name in job["cameras"] or [""]:
    if name: sc.camera = bpy.data.objects[name]
    state["name"] = name or "picture"
    path = f'{job["out"]}/{name or "picture"}.{job["start"]:05d}.{job["count"]}.exr'; t = time.time()
    r.filepath = path + ".full"; bpy.ops.render.render(write_still=True); slim(path + ".full", path + ".part.exr"); os.rename(path + ".part.exr", path)
    print(f'FARM done {name or "picture"}: {job["count"]} samples at {size[0]} x {size[1]} in {time.time() - t:.0f} s', flush=True)
