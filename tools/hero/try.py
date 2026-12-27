"""Shows the recipes on a model without baking textures, to tune them quickly.
    blender -b --factory-startup -P try.py -- gas_cylinder source.glb info.json out.png [whole,close]
Instead of whole or close, degrees around:degrees up:x:y:z:width in metres shows any other place, and its picture is called out_1.png, out_2.png, and so on.
WIDTH, SAMPLES, and THREADS can be set from outside."""
import bpy, math, os, sys, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from asset import Asset
from bake import say
from nodes import Live
from stage import Stage
import large, shape, views
name, source, info, out, *which = sys.argv[sys.argv.index("--") + 1:]; W, S = int(os.environ.get("WIDTH", 900)), int(os.environ.get("SAMPLES", 24)); A = Asset(name, source, info); BIG = large.prepare(A, A.own); sc = bpy.context.scene; Live.size = A.radius, A.near, A.far; mats = []
for i, l in enumerate(A.looks):
    if i in BIG: mats.append(large.dressed(l, BIG[i], 512)); continue
    m = bpy.data.materials.new(l.name + "_try"); l.dress(Live(m), A.thing); mats.append(m)
for o in A.nodes:
    first = A.first[o.data]; q = A.parts[o.data]; me = first.get("made") and bpy.data.meshes[first["made"]]
    if not me:
        me = shape.build(o.name + "_try", q, mats); first["made"] = me.name; me.uv_layers.remove(me.uv_layers["Hero"]); axis, part = shape.traits(q)
        for k, a in (("axis", axis), ("part", np.repeat(part[:, None], 3, 1))): x = me.attributes.new(k, "FLOAT_VECTOR", "FACE"); x.data.foreach_set("vector", a.astype(np.float32).ravel())
    x = bpy.data.objects.new(o.name + "_try", me); x.matrix_world = o.matrix_world @ first.matrix_world.inverted(); sc.collection.objects.link(x)
for o in A.nodes: o.hide_render = True
P = np.concatenate([(lambda q, W: (q["P"].astype(float).reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]).reshape(-1, 3, 3))(A.parts[o.data], np.array(o.matrix_world @ A.first[o.data].matrix_world.inverted())) for o in A.nodes]); M = np.concatenate([A.parts[o.data]["M"] for o in A.nodes]); st = Stage(A.size, A.low, W, W * 2 // 3, S); st.middle = (A.lo + A.hi) / 2; way = views.view(name)["whole"]; say("scene")
for i, k in enumerate((which or ["close"])[0].split(",")):
    if ":" in k: a, e, *at, span = map(float, k.split(":")); st.place((a, e), np.array(at), span * .085 / .036, focus=True); st.shoot(out.replace(".png", f"_{i + 1}.png"), W, W * 3 // 4)
    elif k == "whole": st.place(way, *st.fit(P.reshape(-1, 3)[:: max(1, len(P) // 7000)], way)); st.shoot(out.replace(".png", "_whole.png"))
    else: st.place(*views.closeup(st, name, A.lo, A.hi, P, M, np.array([.5 if l.kind == "print" else 0. for l in A.looks])), focus=True); st.shoot(out, W, W)
    say("picture", k)
