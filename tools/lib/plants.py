"""Trees and plants of Southeast Asia: trunks whose branches grow towards free light, painted bark, and leaves that are drawn one by one with their veins.
Blender coordinates in metres, z = up, the trunk stands at the origin. LEVEL: 0 = hero, 1 = normal, 2 and 3 = lighter. release.py saves the result."""
from mathutils import kdtree
from exporter import *
from solid import *
from ground import *
from release import release
def garden(size, wh):
    """The place for the photos of a hero: sun, sky, and a dry field. Roots that go into the ground stay there."""
    import scenery; k = scenery.outdoors(size, wh); bpy.data.objects["_floor"].location.z = -.002; bpy.context.scene.view_settings.exposure = .35; bpy.data.objects["_sun"].rotation_euler = (math.radians(50), 0, math.radians(-50)); return k
UP = np.array((0., 0., 1.)); ring = (slice(1, -1),) * 2
def smooth_unit(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
# ---------------------------------------------------------------- wood
class Wood:
    """A skeleton: places P, the place each one grew from, and a radius for each."""
    def __init__(w, P, parent): w.P, w.parent = [np.asarray(p, float) for p in P], list(parent)
    def line(w, points, start=-1):
        """Adds a line of places that starts at place number `start`. Gives their numbers."""
        out = []
        for p in points: w.P.append(np.asarray(p, float)); w.parent.append(start); start = len(w.P) - 1; out.append(start)
        return out
    def grow(w, goals, step=.3, near=.5, reach=3., lift=.0, wild=.12, seed=1, rounds=300, first=0):
        """Space colonisation: every free place pulls at the nearest branch, and disappears once a branch is near. first = number of the first place that may grow."""
        q = np.random.default_rng(seed); G = np.asarray(goals, float); far = np.full(len(G), 1e9); who = np.zeros(len(G), int)
        def see(new):
            for k in range(0, len(new), 256): i = np.array(new[k:k + 256]); d = np.linalg.norm(G[:, None] - np.array([w.P[j] for j in i])[None], axis=2); m = d.argmin(1); d = d[np.arange(len(G)), m]; b = d < far; far[b] = d[b]; who[b] = i[m[b]]
        see(range(first, len(w.P))); kept = np.ones(len(G), bool)
        for _ in range(rounds):
            kept &= far > near; pull = kept & (far < reach)
            if not pull.any():
                if not kept.any() or reach > 40: break
                reach *= 1.6; continue
            k, at = np.unique(who[pull], return_inverse=True); D = np.zeros((len(k), 3)); np.add.at(D, at, smooth_unit(G[pull] - np.array([w.P[j] for j in who[pull]]))); D = smooth_unit(smooth_unit(D) + UP * lift + q.normal(0, wild, D.shape)); new = []
            for j, d in zip(k, D):
                p = w.P[j] + d * step
                if min((np.linalg.norm(p - w.P[c]) for c in w.kids.get(j, ())), default=9.) < step * .45: far[who == j] = np.where(far[who == j] < near * 2.2, 0, far[who == j]); continue
                w.P.append(p); w.parent.append(j); new.append(len(w.P) - 1); w.kids.setdefault(j, []).append(new[-1])
            if not new: reach *= 1.3; near *= 1.12; continue
            see(new)
        return w
    @property
    def kids(w):
        if not hasattr(w, "_kids"): w._kids = {}; [w._kids.setdefault(p, []).append(i) for i, p in enumerate(w.parent) if p >= 0]
        return w._kids
    def thick(w, trunk, tip=.005):
        """Radii: the cross sections of all twigs behind a place add up, so that the lowest place gets the radius `trunk`."""
        n = len(w.P); tips = np.zeros(n); w.kids_ = {}; [w.kids_.setdefault(p, []).append(i) for i, p in enumerate(w.parent) if p >= 0]; order = np.argsort(w.depth()); tips[[i for i in range(n) if i not in w.kids_]] = 1
        for i in order[::-1]:
            if w.parent[i] >= 0: tips[w.parent[i]] += tips[i]
        e = math.log(tips.max()) / math.log(trunk / tip); w.R = tip * tips ** (1 / e); w.tips = tips; w.dead = np.zeros(n, bool)
        for i, p in enumerate(w.parent): w.dead[i] = p >= 0 and (w.dead[p] or (tips[i] < 4 and w.R[p] > trunk * .22))  # a lonely twig on thick wood
        return w
    def soften(w, rounds=4, fixed=3):
        """Takes the corners out of the branches. The first `fixed` places stay where they are."""
        P = np.array(w.P); up = np.maximum(np.array(w.parent), 0); last = np.array([i not in w.kids_ for i in range(len(P))]); down = np.array([max(w.kids_.get(i, [i]), key=lambda k: w.R[k]) for i in range(len(P))])
        for _ in range(rounds): Q = P * .5 + (P[up] + P[down]) * .25; Q[last] = P[last]; Q[:fixed] = P[:fixed]; P = Q
        w.P = list(P); return w
    def depth(w):
        d = np.zeros(len(w.P), int)
        for i, p in enumerate(w.parent): d[i] = 0 if p < 0 else d[p] + 1
        return d
    def lines(w):
        """Lines of places from the root outwards; each follows its thickest child, and side branches begin inside the branch they come from."""
        P, R, todo, out = np.array(w.P), w.R.copy(), [i for i, p in enumerate(w.parent) if p < 0 and not w.dead[i]], []
        while todo:
            i = todo.pop(); up = w.parent[i]; l = [up] if up >= 0 else []; deep = int(up >= 0 and w.parent[up] >= 0 and R[i] > .28 * R[up]); l = [w.parent[up]] * deep + l; r0 = len(l); l.append(i)  # a thick branch begins one place lower, inside the wood, and comes out without a ring
            while (c := sorted((k for k in w.kids_.get(l[-1], ()) if not w.dead[k]), key=lambda k: -R[k])): todo += c[1:]; l.append(c[0])
            r = R[l].copy(); m = min(4, len(r) // 2); r = np.exp(np.convolve(np.pad(np.log(r), m, mode="edge"), np.ones(2 * m + 1) / (2 * m + 1), "valid")) if m else r  # no shoulder where a branch leaves
            R[l[r0:]] = r[r0:]
            if r0: r[r0 - 1] = min(R[up] * (.90 if deep else .82), r[r0] * 1.35)
            if deep: r[0] = min(R[l[0]], R[up]) * .55
            out.append((P[l], r, R[up] if r0 else 0., P[max(up, 0)]))
        return out
def curve(P, r, n):
    """More places on a line, without corners (Catmull-Rom)."""
    if n < 2 or len(P) < 3: return P, r
    A = np.c_[P, r]; A = np.r_[2 * A[:1] - A[1:2], A, 2 * A[-1:] - A[-2:-1]]; t = (np.arange(n) / n)[None, :, None]; a, b, c, d = (A[k:len(A) - 3 + k, None] for k in range(4)); Q = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3); Q = np.r_[Q.reshape(-1, 4), A[-2:-1]]; return Q[:, :3], np.maximum(Q[:, 3], r.min() * .8)
def limb(P, r, mat, sides, tile=(.8, 1.6), shape=None, start=0.):
    """A branch along the places P with the radii r. shape(angle, metres along it) -> factor for the radius. The bark runs along it and closes around it."""
    P, r = np.asarray(P, float), np.asarray(r, float); T = smooth_unit(np.gradient(P, axis=0)); u = np.zeros_like(P); a = np.cross(T[0], (0., 0., 1.) if abs(T[0][2]) < .9 else (1., 0., 0.))
    for i, t in enumerate(T): a = smooth_unit(a - t * (a @ t)); u[i] = a
    v = np.cross(T, u); k = np.linspace(0, 2 * np.pi, sides + 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))] + start; N = u[:, None] * np.cos(k)[None, :, None] + v[:, None] * np.sin(k)[None, :, None]; f = np.ones((len(P), sides + 1)) if shape is None else shape(k[None], l[:, None]); f[:, -1] = f[:, 0]; G = P[:, None] + N * (r[:, None] * f)[..., None]; 
    if shape is not None: da, db = np.gradient(G, axis=0), np.gradient(G[:, :-1], axis=1); db[:, 0], db[:, -1] = (G[:, 1] - G[:, -2]) / 2, (G[:, 0] - G[:, -3]) / 2; n = smooth_unit(np.cross(db, da[:, :-1])); N = np.concatenate([n, n[:, :1]], 1); N *= np.sign(np.sum(N * (G - P[:, None]), 2, keepdims=True).mean())
    U = np.stack(np.broadcast_arrays(k[None] / 6.28319 * max(1, round(6.28319 * r.max() / tile[0])), l[:, None] / tile[1]), -1); I = np.arange(len(P) * (sides + 1)).reshape(len(P), sides + 1); q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); return piece(G.reshape(-1, 3), np.r_[q[:, :3], q[:, [0, 2, 3]]], mat, N.reshape(-1, 3), U.reshape(-1, 2))
def branches(w, mat, tile=(.8, 1.6), least=None, round_=(30, 16, 9, 6), fine=(3, 1, 1, 1), trunk=None, bark2=None):
    """All branches that are thicker than `least`, thick ones rounder than thin ones. trunk = shape of the first line."""
    out = []; least = pick(*(least or (.0, .009, .022, .05))); top = w.R.max()
    for j, (P, r, big, root) in enumerate(w.lines()):
        keep = r >= least if j else np.ones(len(r), bool); n = len(r) if keep.all() else int(np.argmin(keep)) + (1 if r[0] >= least else 0)
        if n < 2: continue
        P, r = curve(P[:n], r[:n], pick(*fine))
        if big: away = np.linalg.norm(P - root, axis=1); away[:int(away.argmin())] = 9.; r = np.minimum(r * (1 + .75 * np.exp(-np.maximum(away - big * .75, 0) / (big * .42 + r)) * ss(r / big, .04, .40)), np.maximum(big * .92, r))  # the collar where it leaves the thicker branch
        step = pick(1, 1, 2, 3); k = np.unique(np.r_[np.arange(0, len(P), step), len(P) - 1]); P, r = P[k], r[k]; at, long = 0, 0.
        while at < len(P) - 1:  # a new piece wherever the branch has lost half of its radius, so that the bark is never squeezed
            thin = np.flatnonzero(r[at:] < r[at] * .5); to = min(at + (int(thin[0]) if len(thin) else len(P)), len(P) - 1); to = max(to, at + 1); sides = max(3, int(round(pick(*round_) * (r[at] / top) ** .45))); sides = max(sides, pick(6, 4, 3, 3), pick(72, 26, 0, 0) if trunk and j == 0 and at == 0 else 0); out.append(limb(P[at:to + 1], r[at:to + 1], mat if bark2 is None or r[at] > bark2[1] else bark2[0], sides, tile, faded(trunk, np.linalg.norm(np.diff(P[:to + 1], axis=0), axis=1).sum()) if trunk and j == 0 and at == 0 else None, long)); long += np.linalg.norm(np.diff(P[at:to + 1], axis=0), axis=1).sum(); at = to
    return bag(*out)
def faded(shape, end): return lambda k, l: 1 + (shape(k, l) - 1) * ss(l, end, end * .55)
def flare(seed=1, toes=6, high=.7, out=.9, rough=.05, long=6.):
    """The foot of a trunk: roots that spread, and a surface that is not quite round."""
    q = np.random.default_rng(seed); a = np.sort(q.uniform(0, 6.283, toes)); w = q.uniform(.7, 1.3, toes); b = q.uniform(0, 6.283, (5, 2))
    def f(k, l): near = np.exp(-np.maximum(l, 0) / high * 1.9); toe = sum(w[i] * np.exp(-((np.angle(np.exp(1j * (k - a[i])))) / .30) ** 2) for i in range(toes)); wave = sum(np.sin(k * (i + 2) + b[i, 0] + l * (1.1 - .3 * i)) * np.sin(l * (.9 + .5 * i) + b[i, 1]) / (i + 1.5) for i in range(5)); return 1 + near * (.18 + out * toe) + rough * wave * (1 + near)
    return f
# ---------------------------------------------------------------- leaves
class Spray:
    """A picture of leaves, painted from the back to the front: colour, cover, direction, roughness, and the shade that upper leaves throw on lower ones. px = pixels per metre, y points up, 0 lies in the middle of the bottom edge. The sides of a hero picture can be halved three times."""
    def __init__(s, wide, high, px): even = lambda v: max(8, round(v / 8) * 8) if HERO else round(v); s.px, s.W, s.H = px, even(wide * px), even(high * px); s.c = np.zeros((s.H, s.W, 3), F32); s.a = np.zeros((s.H, s.W), F32); s.n = np.zeros((s.H, s.W, 3), F32); s.n[..., 2] = 1; s.r = np.full((s.H, s.W), .5, F32); s.o = np.ones((s.H, s.W), F32); s.wide, s.high = wide, high
    def window(s, x0, y0, x1, y1): f = lambda v, m: int(np.clip(v, 0, m)); i0, i1, j0, j1 = f((x0 + s.wide / 2) * s.px, s.W), f((x1 + s.wide / 2) * s.px + 1, s.W), f(y0 * s.px, s.H), f(y1 * s.px + 1, s.H); return (slice(j0, j1), slice(i0, i1)), ((np.arange(i0, i1) + .5) / s.px - s.wide / 2).astype(F32)[None], ((np.arange(j0, j1) + .5) / s.px).astype(F32)[:, None]
    def leaf(s, at, angle, long, wide, look, bend=0., tilt=(0., 0.), tone=0., shade=.35, seed=0):
        """One leaf. angle: 0 = up, positive to the right (radians); bend = by how much its tip turns; tilt = how it leans (right, up); look = function (u, t, half width, size) -> (half width factor, colour, height in metres, roughness)."""
        d = np.array([math.sin(angle), math.cos(angle)]); m = long * 1.08 + wide; tip = np.array(at) + d * long; lo, hi = np.minimum(at, tip) - wide * .8 - abs(bend) * long * .45, np.maximum(at, tip) + wide * .8 + abs(bend) * long * .45; at_, x, y = s.window(*lo, *hi)
        if min(at_[0].stop - at_[0].start, at_[1].stop - at_[1].start) < 2: return s
        dx, dy = x - at[0], y - at[1]; along, across = dx * d[0] + dy * d[1], dx * d[1] - dy * d[0]
        if abs(bend) > .02: R = long / bend; g = np.arctan2(along * np.sign(R), (R - across) * np.sign(R)); across = R - np.hypot(along, R - across) * np.sign(R); along = g * R
        u = along / long; f, c, h, ro = look(np.clip(u, 0, 1), across, wide / 2, seed); half = f * wide / 2; e = np.minimum(half - np.abs(across), np.minimum(along, long - along) + .4 / s.px); on = np.clip(e * s.px + .5, 0, 1) * (half > 0)
        if shade: k = np.clip(1 - np.maximum(-e, 0) / (wide * .30 + .002), 0, 1) * (np.abs(u - .5) < .56); s.o[at_] *= 1 - shade * k * k
        gy, gx = np.gradient(h) if min(h.shape) > 1 else (0 * h, 0 * h); n = np.stack([-gx * s.px + tilt[0], -gy * s.px + tilt[1], np.ones_like(h)], -1); n = smooth_unit(n); q = on[..., None]; s.c[at_] = s.c[at_] * (1 - q) + np.clip(c * (1 + tone), 0, 1) * q; s.n[at_] = s.n[at_] * (1 - q) + n * q; s.r[at_] = s.r[at_] * (1 - on) + ro * on; s.o[at_] = s.o[at_] * (1 - on) + on; s.a[at_] = np.maximum(s.a[at_], on); return s
    def stem(s, points, r0, r1, colour, rough=.6):
        """A round stalk along a line of places."""
        Q = np.asarray(points, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
        for i, (a, b) in enumerate(zip(Q, Q[1:])):
            ra, rb = (r0 + (r1 - r0) * l[j] / l[-1] for j in (i, i + 1)); at_, x, y = s.window(*(np.minimum(a, b) - ra * 1.5), *(np.maximum(a, b) + ra * 1.5)); d = b - a; L = np.hypot(*d) + 1e-9; d = d / L; dx, dy = x - a[0], y - a[1]; t = np.clip((dx * d[0] + dy * d[1]) / L, 0, 1); k = dx * d[1] - dy * d[0]; far = np.hypot(dx - d[0] * t * L, dy - d[1] * t * L); r = ra + (rb - ra) * t; on = np.clip((r - far) * s.px + .5, 0, 1); z = np.clip(k / np.maximum(r, 1e-6), -.95, .95); n = smooth_unit(np.stack([z * d[1], -z * d[0], np.sqrt(1 - z * z)], -1)); q = on[..., None]; s.c[at_] = s.c[at_] * (1 - q) + hexa(colour) * q; s.n[at_] = s.n[at_] * (1 - q) + n * q; s.r[at_] = s.r[at_] * (1 - on) + rough * on; s.o[at_] = s.o[at_] * (1 - on) + on; s.a[at_] = np.maximum(s.a[at_], on)
        return s
    def done(s):
        """Fills the colour behind the edges, so that small sizes get no dark rims. Gives (colour with cover, direction, (shade, roughness, metal))."""
        c, a = s.c.copy(), s.a; k = a[..., None]; mean = (c * k).sum((0, 1)) / max(k.sum(), 1); flat = c * k; w, step = k.copy(), []; f, g = flat, w
        while min(f.shape[:2]) > 8 and f.shape[0] % 2 == 0 and f.shape[1] % 2 == 0: f, g = (sum(m[i::2, j::2] for i in (0, 1) for j in (0, 1)) / 4 for m in (f, g)); step.append((f, g))
        back = np.broadcast_to(mean, step[-1][0].shape) if step else mean
        for f, g in step[::-1]: q = np.where(g > .02, f / np.maximum(g, 1e-6), back); back = np.repeat(np.repeat(q, 2, 0), 2, 1)
        t = np.clip(a * 4, 0, 1)[..., None]; c = np.where(k > 0, c / np.maximum(1, 1), 0) * t + np.where(k > .02, flat / np.maximum(k, 1e-6), back) * (1 - t); return np.dstack([np.clip(c, 0, 1), a]), smooth_unit(s.n), np.dstack([.35 + .65 * s.o, s.r, 0 * s.r])
def atlas(name, sprays, light=1.):
    """Pictures side by side as one see-through material. light: thin leaves let the sun through, which the format cannot say, so they are painted a little brighter."""
    q = [s.done() for s in sprays]; c, n, o = (np.concatenate(a, 1) for a in zip(*q)); c[..., :3] = np.minimum(c[..., :3] * (.72 + .28 * o[..., :1]) * light, 1); m = skin(name, c.astype(F32), n.astype(F32), o.astype(F32), alpha=True); m.surface_render_method = "DITHERED"; cut(m); return m
def cut(m):
    """Holes with a hard edge (alpha MASK in glTF): games draw them fast and in any order."""
    N = m.node_tree; b = N.nodes["Principled BSDF"]; l = b.inputs["Alpha"].links[0]; s = l.from_socket; N.links.remove(l); g = N.nodes.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = .5; N.links.new(s, g.inputs[0]); N.links.new(g.outputs[0], b.inputs["Alpha"])
def vein_leaf(shape, tones, veins=11, lean=.55, mid=.10, gloss=.38, quilt=.0010, pale="#b9c07a", spots=.15, seed=1, veiny=.38):
    """The look of a leaf with a midrib and side veins. shape(u) -> half width 0..1. tones = (dark, light)."""
    dark, light, rib = hexa(tones[0]), hexa(tones[1]), hexa(pale); q = np.random.default_rng(seed); waves = q.uniform(0, 6.283, (40, 4))
    def look(u, t, half, k):
        w = waves[k % 40]; f = shape(u); z = np.clip(np.abs(t) / np.maximum(f * half, 1e-6), 0, 1); s = u * veins - z * lean * veins * .32 * (1 + .25 * z); g = np.abs((s + .25 * np.sin(w[0] + np.sign(t) * .8)) % 1 - .5) * 2; vein = np.exp(-((1 - g) / .13) ** 2) * (1 - z ** 3); rib_ = np.exp(-(t / (half * mid * (1.15 - u) + 1e-6)) ** 2)
        n = np.sin(u * 23 + w[1] + t / half * 5) * np.sin(u * 11 + w[2]) * .5 + np.sin(u * 61 + w[3]) * np.sin(t / half * 9 + w[0]) * .25; cell = np.sin(u * veins * 21 + n * 2) * np.sin(t / half * 26 + n * 3); c = mix(dark, light, np.clip(.46 + .22 * n + .20 * (1 - g) * .6 + .10 * u + .05 * cell, 0, 1)); c = mix(c, rib, vein * veiny); c = mix(c, rib, rib_ * min(veiny * 1.9, .85)); c = mix(c, hexa("#8a7a35"), ss(n + z * .5 + spots * 2, 1.05, 1.5) * .8); c = c * (1 - .16 * z ** 4)[..., None]
        h = (quilt * np.sqrt(np.maximum(g, 0)) * (1 - z ** 2) - rib_ * quilt * 1.2 + cell * quilt * .03) + z * z * half * .10; return f, c, h.astype(F32), (gloss + .12 * vein + .06 * cell + .10 * rib_).astype(F32)
    return look
lance = lambda u: np.sin(np.pi * np.clip(u, 0, 1) ** .78) ** .72 * (1 - .25 * ss(u, .75, 1)); egg = lambda u: np.sin(np.pi * np.clip(u, 0, 1) ** .70) ** .62; blade_ = lambda u: np.minimum(ss(u, -.02, .10), 1) * (1 - np.clip(u, 0, 1) ** 2.4) ** .85
def cards(at, along, size, mat, columns, seed=1, droop=.35, middle=None, soft=.65, shape=None, twist=.6, odds=None):
    """Leaf cards: at = where the stalk begins, along = where it points (both n x 3), size = (width, height) of the picture in metres. They bend under their weight and take most of their light from the outside of the crown."""
    q = np.random.default_rng(seed); at, along = np.asarray(at, float), smooth_unit(np.asarray(along, float)); n = len(at); a, b = shape or pick((4, 2), (2, 1), (1, 1), (1, 1)); s = smooth_unit(np.cross(along, UP + q.normal(0, twist, (n, 3)))); up = np.cross(s, along); up *= np.where(up[:, 2:] < 0, -1, 1); k = q.uniform(.82, 1.18, n); t, c = np.linspace(0, 1, a + 1), np.linspace(-.5, .5, b + 1); T, C = np.meshgrid(t, c, indexing="ij"); W, H = size; sag = droop * q.uniform(.5, 1.4, n)
    f = along[:, None, None] * (T * H)[None, ..., None]; G = at[:, None, None] + (f + s[:, None, None] * (C * W)[None, ..., None] + up[:, None, None] * (-(np.abs(C) * 2) ** 2 * W * .09)[None, ..., None]) * k[:, None, None, None]; G[..., 2] -= (sag * k)[:, None, None] * H * T[None] ** 2 * .7; out = smooth_unit(at - (np.zeros(3) if middle is None else np.asarray(middle, float))); N = smooth_unit(up * (1 - soft) + out * soft + UP * .15); N = np.broadcast_to(N[:, None, None], G.shape); e = q.choice(columns, n, p=odds); flip = np.where(q.random(n) < .5, 1, -1); U = np.stack(np.broadcast_arrays((e[:, None, None] + .5 + C[None] * flip[:, None, None] * .996) / columns, T[None]), -1); I = np.arange(G[..., 0].size).reshape(G.shape[:3]); g = np.stack([I[:, :-1, :-1], I[:, 1:, :-1], I[:, 1:, 1:], I[:, :-1, 1:]], -1).reshape(-1, 4); F = np.r_[g[:, :3], g[:, [0, 2, 3]]]; return piece(G.reshape(-1, 3), np.r_[F, F[:, ::-1]], mat, N.reshape(-1, 3), U.reshape(-1, 2))
# ---------------------------------------------------------------- bark
def bark(name, tones, size=1024, wide=.8, long=1.6, deep=.012, plate=.034, along=4.5, moss=.25, pale="#a59a88", rough=.92, seed=1):
    """Bark that closes around the trunk and repeats along it: long plates with fibres, cracks between them, moss, and pale lichen."""
    plan = Plan(wide, long); plan.tile = True
    def f(w):
        n = w.noise; warp = plate * 1.1 * n(.10, seed + 1, 4, .6, 1.6), plate * 2.2 * n(.13, seed + 2, 3); g, k = w.plates(plate, seed + 3, along, .9, warp); g2, k2 = w.plates(plate * .42, seed + 9, along * .8, .9, warp); mid, fine, grain = n(.05, seed + 4, 4, .6, 2.), n(.008, seed + 5, 3, .6, 2.5), n(.0035, seed + 6, 2, .6, 7.); spot = n(.30, seed + 7, 4, .62)
        top = ss(g + .10 * mid + .05 * fine, .04, .42); small = ss(g2 + .12 * fine, .02, .30); c = mix(hexa(tones[0]), hexa(tones[1]), np.clip(top * (.44 + .30 * k + .16 * small) + .13 * mid + .13 * fine + .12 * grain, 0, 1)); c = mix(c, hexa(pale), ss(spot + .35 * mid + .2 * fine, .55, 1.15) * top * .55); c = mix(c, hexa("#5d6733"), ss(n(.42, seed + 8, 4, .65) + .3 * mid - .3 * top, .35, 1.0) * moss * 1.6)
        h = deep * top * (.65 + .5 * k) + deep * .16 * small * top + .0014 * mid + .0007 * fine + .0004 * grain; o = np.clip(.35 + .65 * ss(g, .0, .30), 0, 1); return (c * (.50 + .50 * o)[..., None])[ring], lit(h, w.px), np.dstack([o, np.clip(rough - .06 * mid, .3, 1), 0 * o])[ring]
    c, n, o = plan.paint(size * FINER / wide, f); return skin(name, c.astype(F32), n.astype(F32), o.astype(F32))
