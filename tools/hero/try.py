"""Shows the recipes on a model without baking textures, to tune them quickly.
    blender -b --factory-startup -P try.py -- gas_cylinder source.glb info.json out.png [whole,close]
WIDTH, SAMPLES, and THREADS can be set from outside."""
import bpy, math, os, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, f"{HERE}/../lib"]; os.environ["CPU"] = "1"
from asset import Asset
from bake import say
from exporter import photo, studio
from nodes import Live
import shape, views
name, source, info, out, *which = sys.argv[sys.argv.index("--") + 1:]; W, S = int(os.environ.get("WIDTH", 900)), int(os.environ.get("SAMPLES", 24)); A = Asset(name, source, info); sc = bpy.context.scene; Live.size = A.radius, A.near, A.far; mats = []
for l in A.looks: m = bpy.data.materials.new(l.name + "_try"); l.dress(Live(m), A.thing); mats.append(m)
for o in A.nodes:
    first = A.first[o.data]; q = A.parts[o.data]; me = first.get("made") and bpy.data.meshes[first["made"]]
    if not me:
        me = shape.build(o.name + "_try", q, mats); first["made"] = me.name; me.uv_layers.remove(me.uv_layers["Hero"]); axis, part = shape.traits(q)
        for k, a in (("axis", axis), ("part", np.repeat(part[:, None], 3, 1))): x = me.attributes.new(k, "FLOAT_VECTOR", "FACE"); x.data.foreach_set("vector", a.astype(np.float32).ravel())
    x = bpy.data.objects.new(o.name + "_try", me); x.matrix_world = o.matrix_world @ first.matrix_world.inverted(); sc.collection.objects.link(x)
for o in A.nodes: o.hide_render = True
B = A.size * .88; cam = studio(B, (W, W * 2 // 3), S); f = sc.render.image_settings; f.file_format = "PNG"; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", os.cpu_count())); v = views.view(name); say("scene")
for k in (which or ["close"])[0].split(","):
    if k == "whole": photo(cam, out.replace(".png", "_whole.png"), v["whole"], (A.lo + A.hi) / 2, B * 2.55 * v["away"])
    else: sc.render.resolution_y = W; photo(cam, out, v["close"], A.lo + (A.hi - A.lo) * np.array(v["at"]), v["span"] * A.size / (cam.data.sensor_width / cam.data.lens))
    say("picture", k)
