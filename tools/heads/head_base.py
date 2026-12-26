"""Shared head tools: loads Rocketbox heads, blends their faces, and describes the hairline.
All male heads share one skull and all female heads share another, so every hairstyle fits every head of that group."""
import bpy, bmesh, glob, math, os
import numpy as np
from mathutils import Vector

BASE = {"m": "Male_Adult_14", "f": "Female_Adult_09"}
EYE_UV, FACE_UV = (.263, .07), ((.5, .67), (.17, .18))
def smoothstep(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def hex_rgb(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def luminance(c): return c @ np.array((.3, .59, .11))
def blur(a, r):
    a = a.astype(np.float64); flat = a.ndim == 2; a = a[..., None] if flat else a
    for ax in (0, 1):
        n = a.shape[ax]; c = np.cumsum(np.concatenate([np.take(a, range(-r - 1, 0), ax), a, np.take(a, range(r), ax)], ax), ax); a = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * r + 1)
    return a[..., 0] if flat else a
def noise(n, seed, size):
    """Smooth value noise, 0..1, n cells across an image of the given size."""
    g = np.random.default_rng(seed).random((n, n)); i = np.linspace(0, n, size, endpoint=False); a = i.astype(int); f = i - a; f = f * f * (3 - 2 * f); b = (a + 1) % n; q = g[a][:, a] * (1 - f) + g[a][:, b] * f; w = g[b][:, a] * (1 - f) + g[b][:, b] * f; return q * (1 - f)[:, None] + w * f[:, None]

class Head:
    """Head part of one Rocketbox character in world space, origin between the eyes, facing -Y."""
    def __init__(self, sources, name):
        self.folder = f"{sources}/rb/{name}"; before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=glob.glob(self.folder + "/*_facial.fbx")[0], use_anim=False)
        new = [o for o in bpy.data.objects if o not in before]; rig = next(o for o in new if o.type == "ARMATURE"); o = next(o for o in new if o.type == "MESH"); me = o.data; bpy.context.view_layer.update()
        M, R = np.array(o.matrix_world), rig.matrix_world; bone = lambda b: np.array((R @ rig.data.bones["Bip01 " + b].head_local)[:]); eyes = (bone("LEye") + bone("REye")) / 2
        def coords(k): a = np.empty(len(me.vertices) * 3, np.float32); k.data.foreach_get("co", a); return a.reshape(-1, 3).astype(np.float64) @ M[:3, :3].T + M[:3, 3] - eyes
        kb = me.shape_keys.key_blocks; self.mesh, self.P = me, coords(kb[0]); self.key = lambda n: coords(next(k for k in kb if k.name.startswith("AK_" if n[0] != "_" else "AA_") and k.name.split("_")[-1] == n.strip("_"))) - self.P
        self.eye, self.neck, self.head = np.abs(bone("LEye") - eyes), bone("Neck") - eyes, bone("Head") - eyes
        slot = lambda s: next((i for i, m in enumerate(me.materials) if m.name.endswith(s)), -1); self.slot = {s: slot(s) for s in ("head", "opacity")}; uv = me.uv_layers[0].data; self.uv = {}
        for p in me.polygons:
            if p.material_index == self.slot["head"]:
                for l in p.loop_indices:
                    # Vertices on the lips also belong to the mouth lining; the face side wins.
                    v, u = me.loops[l].vertex_index, tuple(uv[l].uv)
                    if v not in self.uv or face_weight(np.array(u)) > face_weight(np.array(self.uv[v])): self.uv[v] = u
        groups = {g.index: g.name for g in o.vertex_groups}
        self.body = np.array([sum(g.weight for g in v.groups if any(s in groups[g.group] for s in ("Neck", "Spine", "Clavicle", "UpperArm"))) for v in me.vertices]); self.object, self.rig = o, rig
    def discard(self):
        for o in (self.object, self.rig): bpy.data.objects.remove(o)
    def image(self, kind, n=2048):
        f = glob.glob(f"{self.folder}/*_{kind}.tga")
        im = bpy.data.images.load(f[0]); im.colorspace_settings.name = "Non-Color"
        if tuple(im.size) != (n, n): im.scale(n, n)
        a = np.empty(n * n * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(n, n, 4)

def face_weight(uv, a=.72, b=1.12):
    """1 inside the face, fading to 0 before the skull and neck."""
    (cx, cy), (rx, ry) = FACE_UV; return 1 - smoothstep(np.hypot((uv[..., 0] - cx) / rx, (uv[..., 1] - cy) / ry), a, b)
def blend_faces(base, others):
    """Mix face shapes: others = [(Head, weight)], matched through the shared UV layout."""
    ids = np.array(sorted(base.uv)); uv = np.array([base.uv[i] for i in ids]); w = face_weight(uv); out = base.P.copy(); total = sum(k for _, k in others); mix = np.zeros((len(ids), 3))
    for h, k in others:
        j = np.array(sorted(h.uv)); q = np.array([h.uv[i] for i in j]); d = np.hypot(uv[:, None, 0] - q[None, :, 0], uv[:, None, 1] - q[None, :, 1]); near = d.argmin(1); w = np.where(d.min(1) < .006, w, 0); mix += h.P[j[near]] * k / total
    out[ids] += (mix - base.P[ids]) * w[:, None]; return out

def drag_mouth(base, P):
    """Move the mouth lining and teeth along with the reshaped lips."""
    ids = np.array(sorted(base.uv)); uv = np.array([base.uv[i] for i in ids]); face = ids[face_weight(uv) > .99]; lining = ids[(uv[:, 0] < .24) & (uv[:, 1] < .42) & (np.hypot(uv[:, 0] - EYE_UV[0], uv[:, 1] - EYE_UV[1]) > .085)]; D = P - base.P
    d = np.linalg.norm(base.P[lining][:, None] - base.P[face][None], axis=-1); k = 1 / (d + .001) ** 3; P[lining] = base.P[lining] + (k @ D[face]) / k.sum(1)[:, None]; return P

SKULL = {"m": (np.array((0, .085, .035)), 1.0), "f": (np.array((0, .083, .033)), .95)}
HAIRLINE = {"m": [(0, 21), (18, 22), (34, 24), (48, 12), (60, -6), (68, -26), (76, -30), (84, -18), (104, -15), (116, -30), (140, -48), (180, -55)], "f": [(0, 19), (18, 20), (34, 20), (48, 8), (60, -8), (68, -22), (76, -26), (84, -16), (104, -13), (116, -28), (140, -46), (180, -53)]}
def _smooth(table):
    a = np.arange(0, 181.); k = np.array(table, float); e = np.interp(a, k[:, 0], k[:, 1]); g = np.exp(-(np.arange(-15, 16) / 5.) ** 2); return np.convolve(np.pad(e, 15, mode="reflect"), g / g.sum(), "valid")
HAIRLINE = {k: _smooth(v) for k, v in HAIRLINE.items()}
def polar(p, group):
    """Azimuth (0 = front, 180 = back) and elevation in degrees around the skull centre."""
    q = p - SKULL[group][0]; return np.degrees(np.arctan2(np.abs(q[..., 0]), -q[..., 1])), np.degrees(np.arctan2(q[..., 2], np.hypot(q[..., 0], q[..., 1])))
def hairline(p, group, recede=0.0):
    """Degrees above the hairline: positive = scalp with hair, negative = bare skin."""
    a, e = polar(p, group); return e - np.interp(a, np.arange(0, 181.), HAIRLINE[group]) - recede * np.exp(-((a - 28) / 16) ** 2)
def is_ear(p, uv):
    return (np.abs(uv[..., 0] - .5) > .19) & (np.abs(uv[..., 0] - .5) < .315) & (np.abs(uv[..., 1] - .66) < .075)

def raster(tris_uv, values, size):
    """Paint per-corner values into UV space; returns the image and the covered mask, grown past the seams."""
    A = np.zeros((size, size, values.shape[-1]), np.float32); done = np.zeros((size, size), bool)
    for t, v in zip(tris_uv * size, values):
        x0, y0 = np.maximum(np.floor(t.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(t.max(0)).astype(int) + 2, size); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, c = t; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9 or X.size == 0: continue
        w1 = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / d; k = (w1 > -.02) & (w2 > -.02) & (w1 + w2 < 1.02); A[y0:y1, x0:x1][k] = (v[0] + w1[..., None] * (v[1] - v[0]) + w2[..., None] * (v[2] - v[0]))[k]; done[y0:y1, x0:x1] |= k
    inside = done.copy()
    for _ in range(max(4, size // 128)):
        for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): B, b = np.roll(A, s, ax), np.roll(done, s, ax); k = b & ~done; A[k] = B[k]; done |= k
    return A, inside

def _strokes():
    """Wrinkles of an old face as lines in UV space: (points, width, depth). u is the distance from the middle of the face; every line is drawn on both sides."""
    out = []; arc = lambda f, a, b, n=9: [f(t) for t in np.linspace(a, b, n)]
    for i, v in enumerate((.779, .793, .808, .824, .840)): out.append((arc(lambda t: (t, v + .006 * np.cos(t * 26 + i) - .10 * t * t + .0015 * np.sin(t * 95 + 2 * i)), 0, .112 - .008 * i), .0026, .95 - .08 * i))
    out += [([(.011, .733), (.013, .747), (.010, .764)], .0026, .9), ([(.020, .738), (.022, .752)], .0022, .5), ([(0, .7225), (.016, .7205)], .0020, .55), ([(0, .7155), (.014, .7135)], .0018, .4)]
    for x, y in ((.158, .752), (.166, .738), (.168, .722), (.163, .706), (.154, .692)): out.append(([(.117, .717 + (y - .72) * .18), ((.117 + x) / 2, .719 + (y - .72) * .62), (x, y)], .0024, .8))
    for d, k in ((.024, .9), (.033, .6), (.043, .45)): out.append((arc(lambda t: (.070 + (.044 + d * .35) * np.cos(t), .722 - (.004 + d) * np.sin(t)), .25, 2.75), .0024, k))
    out += [([(.034, .668), (.049, .650), (.061, .627), (.068, .602), (.070, .580)], .0042, 1.25), ([(.080, .668), (.093, .645), (.099, .617), (.099, .590)], .0032, .6), ([(.112, .672), (.121, .650), (.124, .625)], .0028, .4)]
    return out
def wrinkle_map(size, seed=11):
    """Height of the skin in UV space: creases below zero, the folds beside them slightly above."""
    H = np.zeros((size, size)); rng = np.random.default_rng(seed); wob = (noise(40, seed, size) - .5) * .004, (noise(40, seed + 1, size) - .5) * .004; rub = .55 + .75 * noise(26, seed + 2, size)
    for pts, w, k in _strokes():
        for sg in (-1, 1):
            q = np.array(pts) * (sg, 1) + (.5, 0); k_ = k * rng.uniform(.8, 1.15); lo, hi = np.floor((q.min(0) - .03) * size).astype(int), np.ceil((q.max(0) + .03) * size).astype(int); Y, X = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]; box = np.s_[lo[1]:hi[1], lo[0]:hi[0]]; U, V = X / size + wob[0][box], Y / size + wob[1][box]; best = np.full(U.shape, 9.); at = np.zeros(U.shape); n = len(q) - 1
            for i in range(n):
                d = q[i + 1] - q[i]; t = np.clip(((U - q[i, 0]) * d[0] + (V - q[i, 1]) * d[1]) / (d @ d), 0, 1); r = np.hypot(U - q[i, 0] - t * d[0], V - q[i, 1] - t * d[1]); at = np.where(r < best, (i + t) / n, at); best = np.minimum(best, r)
            middle = abs(q[0, 0] - .5) < 1e-6; fade = np.clip((1 - at) / .3, 0, 1) * (1 if middle else np.clip(at / .12 + .25, 0, 1)); x = best / w; H[box] = np.minimum(H[box], 0) + np.maximum(H[box], 0) + k_ * fade * rub[box] * (.38 * np.exp(-((x - 2.1) / 1.2) ** 2) - np.exp(-x ** 2)) * (.5 if middle else 1)
    return H
