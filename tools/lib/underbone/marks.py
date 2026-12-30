"""Raised letters for castings and tyres, from the outlines of Blender's own font."""
from solid import *
import bpy
def outlines(words, high, fine=2):
    """Every letter as [outline, holes ...], the whole line centred, standing on 0; high = height of the capitals."""
    k = bpy.data.curves.new("t", "FONT"); k.body = words; k.align_x = "CENTER"; k.resolution_u = fine; k.offset = .012; o = bpy.data.objects.new("t", k); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = np.array([v.co[:2] for v in me.vertices]).reshape(-1, 2); E = {}
    for f in me.polygons:
        q = list(f.vertices)
        for a, b in zip(q, q[1:] + q[:1]): E[(a, b)] = True
    nxt = {a: b for a, b in E if (b, a) not in E}; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.curves.remove(k); loops = []
    while nxt:
        a = next(iter(nxt)); g = [a]
        while a in nxt: a = nxt.pop(a); g.append(a)
        loops.append(V[g[:-1]] * high / .73)
    big = [g for g in loops if area(g) > 0]; return [[g] + [h for h in loops if area(h) < 0 and _in(h.mean(0), g)] for g in big]
SLANT = .22
def lettering(words, at, high, along=(1, 0), axes=(0, 2), wide=1., slant=SLANT, track=.15, flip=1):
    """Sporty block letters as a function for panel(marks=...): at = left end of the foot line in the view `axes`, along = direction of the line, flip = -1 for a side seen from behind the plane."""
    from downhill.livery import letter, _glyph
    d = unit(np.asarray(along, float)); up = np.array((-d[1], d[0])) * flip; x, parts = 0., []
    for ch in words:
        if ch == " ": x += .45 * wide; continue
        w, shape = letter(ch); parts.append((x, w, _glyph(shape))); x += (w + track) * wide
    def f(P):
        a, b = P[:, axes[0]] - at[0], P[:, axes[1]] - at[1]; u, v = (a * d[0] + b * d[1]) / high, (a * up[0] + b * up[1]) / high; u = u - slant * v; out = np.full(len(P), .05)
        for x0, w, g in parts:
            near = (u > x0 - .3) & (u < x0 + w * wide + .3) & (v > -.35) & (v < 1.35)
            if near.any(): out[near] = np.minimum(out[near], g((u[near] - x0) / wide, v[near]) * high * min(wide, 1))
        return out
    f.long = x * high; f.fine = high * .06; return f  # letters need finer triangles than the panel around them
def _in(p, g): h = np.roll(g, -1, 0); a, b = g[:, 1] > p[1], h[:, 1] > p[1]; dz = np.where(h[:, 1] == g[:, 1], 1e-15, h[:, 1] - g[:, 1]); return ((a != b) & (p[0] < (h[:, 0] - g[:, 0]) * (p[1] - g[:, 1]) / dz + g[:, 0])).sum() % 2 == 1
def raised(words, high, thick, mat, edge=None, fine=2):
    """Letters as flat plates, from 0 to `thick` in the direction x; s runs along the line, z upwards."""
    return bag(*(plate(g, 0, thick, mat, thick * .3 if edge is None else edge, 35) for g in outlines(words, high, fine)))
