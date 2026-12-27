"""Averages the shares that part.py rendered, denoises once, and saves a PNG with the colour settings of the Blender file. Runs inside Blender:
    blender -b scene.blend --python-exit-code 1 -P merge.py -- out.png share.exr [share.exr ...]"""
import os, sys, tempfile, warnings
warnings.simplefilter("ignore", DeprecationWarning)
import bpy, numpy as np, OpenImageIO as oiio
out, *shares = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; r, c = sc.render, sc.cycles
total, sums = 0, 0
for path in shares:
    n = int(path.split(".")[-2]); f = oiio.ImageInput.open(path)
    if not f: sys.exit(f"merge.py: cannot read {path}: {oiio.geterror()}")
    sums = sums + f.read_image(oiio.FLOAT).astype(np.float64) * n; f.close(); total += n
folder = tempfile.mkdtemp(); pictures = {}
for k, channels in ("colour", slice(0, 4)), ("albedo", slice(4, 7)), ("normal", slice(7, 10)):  # the order in part.py
    a = np.ascontiguousarray((sums[:, :, channels] / total).astype(np.float32)); path = f"{folder}/{k}.exr"; spec = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.FLOAT)
    f = oiio.ImageOutput.create(path); f.open(path, spec); f.write_image(a); f.close()
    pictures[k] = bpy.data.images.load(path); pictures[k].colorspace_settings.name = "Non-Color"  # already the values that Blender calculates with
for o in list(bpy.data.objects): bpy.data.objects.remove(o)  # only the compositor runs
tree = bpy.data.node_groups.new("merge", "CompositorNodeTree"); sc.compositing_node_group = tree; tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
end, clean = tree.nodes.new("NodeGroupOutput"), tree.nodes.new("CompositorNodeDenoise")
clean.inputs["HDR"].default_value = True; clean.inputs["Prefilter"].default_value = "Accurate"; clean.inputs["Quality"].default_value = "High"
for k, socket in (("colour", "Image"), ("albedo", "Albedo"), ("normal", "Normal")):
    n = tree.nodes.new("CompositorNodeImage"); n.image = pictures[k]; tree.links.new(n.outputs["Image"], clean.inputs[socket])
tree.links.new(clean.outputs[0], end.inputs[0])
r.resolution_y, r.resolution_x = sums.shape[:2]; r.resolution_percentage = 100; r.use_border = False; r.use_compositing = True; r.use_sequencer = False; r.compositor_device = "CPU"
s = r.image_settings; s.media_type = "IMAGE"; s.file_format = "PNG"; s.color_mode = "RGBA" if r.film_transparent else "RGB"; s.color_depth = "8"; s.compression = 50
r.use_file_extension = False; r.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
print(f"FARM saved {out}: {r.resolution_x} x {r.resolution_y}, {total} samples from {len(shares)} shares")
