"""A small language for shader nodes: sockets that can be added, multiplied, and compared.
A graph runs on the flat copy of a model (bake.py), so position, normal, hollows, and edges come from data and need no rays."""
import bpy
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return (*[v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c], 1)
class X:
    def __init__(s, g, k): s.g, s.k = g, k
    def __add__(a, b): return a.g.math("ADD", a, b)
    def __radd__(a, b): return a.g.math("ADD", b, a)
    def __sub__(a, b): return a.g.math("SUBTRACT", a, b)
    def __rsub__(a, b): return a.g.math("SUBTRACT", b, a)
    def __mul__(a, b): return a.g.math("MULTIPLY", a, b)
    def __rmul__(a, b): return a.g.math("MULTIPLY", b, a)
    def __truediv__(a, b): return a.g.math("DIVIDE", a, b)
    def abs(a): return a.g.math("ABSOLUTE", a)
    def sin(a): return a.g.math("SINE", a)
    def frac(a): return a.g.math("FRACT", a)
    def floor(a): return a.g.math("FLOOR", a)
    def clamp(a): return a.g.math("ADD", a, 0., True)
    def max(a, b): return a.g.math("MAXIMUM", a, b)
    def min(a, b): return a.g.math("MINIMUM", a, b)
    def pow(a, b): return a.g.math("POWER", a, b)
class G:
    masks = None  # the picture from bake.masks(): red = small hollows, green = wide hollows, blue = how much the rounded edge turns away
    def __init__(s, mat): s.m = mat; mat.use_nodes = True; s.t = mat.node_tree; s.N = s.t.nodes; s.N.clear(); s.memo = {}
    def put(s, k, v):
        if isinstance(v, X): s.t.links.new(v.k, k)
        elif isinstance(v, str): k.default_value = lin(v)
        else: k.default_value = v
    def node(s, kind, **a):
        n = s.N.new("ShaderNode" + kind)
        for k, v in a.items(): setattr(n, k, v)
        return n
    def math(s, op, a, b=None, clamp=False):
        n = s.node("Math", operation=op, use_clamp=clamp); s.put(n.inputs[0], a)
        if b is not None: s.put(n.inputs[1], b)
        return X(s, n.outputs[0])
    def ss(s, x, a, b, kind="SMOOTHSTEP"):
        """0 at a, 1 at b, smooth between; a may be larger than b."""
        n = s.node("MapRange", interpolation_type=kind, clamp=True); lo, hi, p, q = (a, b, 0., 1.) if a < b else (b, a, 1., 0.); [s.put(n.inputs[i], v) for i, v in enumerate((x, lo, hi, p, q))]; return X(s, n.outputs[0])
    def lerp(s, f, a, b): n = s.node("Mix", data_type="FLOAT"); s.put(n.inputs[0], f); s.put(n.inputs[2], a); s.put(n.inputs[3], b); return X(s, n.outputs[0])
    def mix(s, f, a, b, blend="MIX"): n = s.node("Mix", data_type="RGBA", blend_type=blend); s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return X(s, n.outputs[2])
    def sep(s, v): n = s.node("SeparateXYZ"); s.put(n.inputs[0], v); return [X(s, o) for o in n.outputs]
    def vec(s, x, y, z=0.): n = s.node("CombineXYZ"); [s.put(n.inputs[i], v) for i, v in enumerate((x, y, z))]; return X(s, n.outputs[0])
    def rgb(s, c): n = s.node("SeparateColor"); s.put(n.inputs[0], c); return [X(s, o) for o in n.outputs[:3]]
    def once(s, k, f):
        if k not in s.memo: s.memo[k] = f()
        return s.memo[k]
    def attr(s, name, out="Vector"): return s.once("a" + name + out, lambda: X(s, s.node("Attribute", attribute_name=name).outputs[out]))
    def pos(s): return s.attr("pos")
    def nrm(s): return s.attr("nrm")
    def hollow(s): return s.once("masks", lambda: s.rgb(s.tex(G.masks, X(s, s.node("NewGeometry").outputs["Position"]))[0]))
    def ao(s, d, samples=0): return s.hollow()[0 if d < .1 else 1]
    def edge(s, r=0): return s.ss(s.hollow()[2], .985, .80)
    def scaled(s, v, k): n = s.node("VectorMath", operation="MULTIPLY"); s.put(n.inputs[0], v); s.put(n.inputs[1], k); return X(s, n.outputs[0])
    def shifted(s, v, k): n = s.node("VectorMath", operation="ADD"); s.put(n.inputs[0], v); s.put(n.inputs[1], k); return X(s, n.outputs[0])
    def dot(s, a, b): n = s.node("VectorMath", operation="DOT_PRODUCT"); s.put(n.inputs[0], a); s.put(n.inputs[1], b); return X(s, n.outputs["Value"])
    def cross(s, a, b): n = s.node("VectorMath", operation="CROSS_PRODUCT"); s.put(n.inputs[0], a); s.put(n.inputs[1], b); return X(s, n.outputs[0])
    def noise(s, scale, detail=3., rough=.5, stretch=None, seed=0., gain=1., at=None, warp=0.):
        """Around 0.5; gain spreads it out."""
        n = s.node("TexNoise"); v = at or s.pos()
        if stretch: v = s.scaled(v, stretch)
        if seed: v = s.shifted(v, (seed * 7.13, seed * 3.71, seed * 5.37))
        s.put(n.inputs["Vector"], v); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough; n.inputs["Distortion"].default_value = warp; x = X(s, n.outputs[0]); return x if gain == 1 else (x - .5) * gain + .5
    def dots(s, scale, seed=0., at=None, feature="F1"):
        """(distance to the nearest point, random number of that point)"""
        n = s.node("TexVoronoi", feature=feature); s.put(n.inputs["Vector"], s.shifted(at or s.pos(), (seed, seed * 2, seed * 3))); n.inputs["Scale"].default_value = scale; return X(s, n.outputs["Distance"]), (s.rgb(X(s, n.outputs["Color"]))[0] if feature == "F1" else None)
    def uv(s, name="UVMap"): return s.once("uv" + name, lambda: X(s, s.node("UVMap", uv_map=name).outputs[0]))
    def tex(s, im, at=None, smooth="Linear", edge="REPEAT"): n = s.node("TexImage", image=im, interpolation=smooth, extension=edge); s.put(n.inputs[0], at or s.uv()); return X(s, n.outputs[0]), X(s, n.outputs[1])
    def bumped(s, im, k): """A normal map of the asset, turned into the new texture layout."""; n = s.shifted(s.scaled(s.tex(im, smooth="Cubic")[0], (2 * k, 2 * k, 0)), (-k, -k, 0)); return s.vec(s.dot(s.attr("tilt_x"), n), s.dot(s.attr("tilt_y"), n))
    def finish(s, q):
        """q = color, rough, metal, height in metres, and maybe alpha, glow, and tilt. The graph hands them over as passes of one picture."""
        o, e = s.node("OutputMaterial"), s.node("Emission"); s.put(e.inputs[0], q["color"]); s.t.links.new(e.outputs[0], o.inputs[0]); unit = lambda v: v.clamp() if isinstance(v, X) else v
        a = s.node("OutputAOV", aov_name="orm"); c = s.node("CombineColor"); [s.put(c.inputs[i], unit(v)) for i, v in enumerate((q.get("alpha", 1.), q["rough"], q["metal"]))]; s.t.links.new(c.outputs[0], a.inputs[0])
        if "tilt" in q: a = s.node("OutputAOV", aov_name="tilt"); s.put(a.inputs[0], q["tilt"])
        for name, v in (("height", q["height"] * 1000.), ("scale", s.attr("scale", "Fac")), ("glow", q.get("glow", 0.))): a = s.node("OutputAOV", aov_name=name); s.put(a.inputs[1], v)
class Live(G):
    """The same language on the real model, with rays instead of masks: for try.py, which shows a recipe without baking it."""
    size = .0035, .05, .55
    def pos(s): return s.once("pos", lambda: X(s, s.node("NewGeometry").outputs["Position"]))
    def nrm(s): return s.once("nrm", lambda: X(s, s.node("NewGeometry").outputs["Normal"]))
    def bevel(s): return s.once("bevel", lambda: s._bevel())
    def _bevel(s): b = s.node("Bevel", samples=4); b.inputs["Radius"].default_value = s.size[0]; return X(s, b.outputs[0])
    def hollow(s):
        def ao(d): a = s.node("AmbientOcclusion", samples=3); a.inputs["Distance"].default_value = d; return X(s, a.outputs["AO"])
        return s.once("masks", lambda: [ao(s.size[1]), ao(s.size[2]), s.dot(s.bevel(), s.nrm())])
    def bumped(s, im, k): n = s.node("NormalMap"); s.put(n.inputs["Color"], s.tex(im, smooth="Cubic")[0]); n.inputs["Strength"].default_value = k; return X(s, n.outputs[0])
    def finish(s, q):
        o, p, b = s.node("OutputMaterial"), s.node("BsdfPrincipled"), s.node("Bump"); s.put(b.inputs["Height"], q["height"]); b.inputs["Distance"].default_value = 1.; s.put(b.inputs["Normal"], q.get("tilt") or s.bevel())
        for k, v in (("Base Color", q["color"]), ("Roughness", q["rough"]), ("Metallic", q["metal"]), ("Alpha", q.get("alpha", 1.)), ("Normal", X(s, b.outputs[0]))): s.put(p.inputs[k], v)
        glow, screen = getattr(s, "shine", ((0, 0, 0), False)); top = max(glow)
        if top > 0: p.inputs["Emission Strength"].default_value = top; s.put(p.inputs["Emission Color"], q["color"] if screen else (*(v / top for v in glow), 1))
        if getattr(s, "fuzz", None): p.inputs["Sheen Weight"].default_value, p.inputs["Sheen Roughness"].default_value, p.inputs["Sheen Tint"].default_value = 1., .45, (*s.fuzz, 1)
        s.t.links.new(p.outputs[0], o.inputs[0])

