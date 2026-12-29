"""Water with ripples, 10 x 10 m, that repeats without a visible join. Thousands of small waves run in the directions that a light wind gives them; all of them fit a whole number of times into the 10 m."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "lib"))
from plants import *
SIZE, WIND, TALL = 10., .62, .0095  # metres, direction of the wind, and how far the surface lies from its middle on average
def number(i, j, k):
    """A random number for a wave that is the same at every picture size."""
    h = (i.astype(np.int64) * 73856093) ^ (j.astype(np.int64) * 19349663) ^ (k * 83492791); h = (h ^ (h >> 13)) * 1274126177 & 0x7fffffff; h = (h ^ (h >> 16)) * 2246822519 & 0x7fffffff; return ((h ^ (h >> 13)) % 1000003 + .5) / 1000003
def waves(n, least=0.):
    """Heights on n x n places, their slopes along x and y, and how much the crests are drawn together. Waves shorter than `least` metres are left out."""
    i = np.arange(n // 2 + 1); j = np.fft.fftfreq(n, 1 / n).astype(int); I, J = np.meshgrid(i, j); k = 2 * np.pi / SIZE * np.hypot(I, J).astype(F32); k[0, 0] = 1; turn = np.arctan2(J, I) - WIND; peak = 2 * np.pi / 1.55
    a = np.exp(-.75 * (peak / k) ** 2) * k ** -2.12 * (.30 + .70 * np.cos(turn) ** 2) * (1 + .7 * np.exp(-(np.log(k / (2 * np.pi / .085)) / .55) ** 2)) * np.exp(-(k / (2 * np.pi / .012)) ** 2); a[0, 0] = 0
    if least: a = a * ss(2 * np.pi / k, least, least * 1.5)
    a[:, -1] = 0; a[n // 2] = 0; g = np.sqrt(-2 * np.log(number(I, J, 1))) * a; f = (g * np.exp(2j * np.pi * number(I, J, 2))).astype(np.complex64); f[n // 2 + 1:, 0] = np.conj(f[1:n // 2, 0][::-1]); del g; one = np.sqrt((np.abs(f[:, 1:]) ** 2).sum() * 2 + (np.abs(f[:, 0]) ** 2).sum()); f *= TALL / one
    back = lambda s: (np.fft.irfft2(s, (n, n)) * n * n).astype(F32); s = 2 * np.pi / SIZE; return back(f), back(f * 1j * I * s), back(f * 1j * J * s)
PLAN = Plan(SIZE, SIZE); PLAN.tile = True
def paint():
    n = 1024 * SHARP if HERO else 1024; h, gx, gy = waves(n); k = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); N = np.dstack([-gx * k, -gy * k, k]); del gx, gy, k; high = np.clip(h / TALL, -2.5, 2.5); high = np.stack([high] * 1)[0]
    def f(w):
        spot, mid, fine = w.noise(3.3, 41, 4, .6), w.noise(.7, 42, 4, .6), w.noise(.02, 43, 3, .6); return (spot + .5 * mid)[ring], fine[ring]
    spot, fine = PLAN.paint(n / SIZE, f); c = mix(hexa("#2c3f37"), hexa("#4d6654"), np.clip(.40 + .13 * high + .12 * spot, 0, 1)); c = c * (1 + .03 * fine)[..., None]; a = np.clip(.88 - .035 * high + .03 * spot, .74, .97); skin("water_ripples", np.dstack([c, a]).astype(F32), N, np.dstack([np.ones_like(h), np.clip(.045 + .012 * spot, .03, .09), 0 * h]).astype(F32), True)
def build():
    m = pick(150, 40, 12, 1); n = 512; h = waves(n, SIZE / m * 3.5)[0]; t = np.arange(m + 1) / m; x, y = np.meshgrid(t, t); look_ = lambda u: np.minimum((u * n).astype(int), n - 1) if m > 1 else (u * 0).astype(int)
    def at(u, v): p, q = u * n - .5, v * n - .5; i, j = np.floor(p).astype(int), np.floor(q).astype(int); a, b = p - i, q - j; g = lambda j, i: h[j % n, i % n]; return (g(j, i) * (1 - a) + g(j, i + 1) * a) * (1 - b) + (g(j + 1, i) * (1 - a) + g(j + 1, i + 1) * a) * b
    z = at(x, y) if m > 1 else 0 * x; P = np.stack([(x - .5) * SIZE, (y - .5) * SIZE, z], -1).reshape(-1, 3); k = np.arange(m * (m + 1)).reshape(m, m + 1)[:, :-1].ravel(); swap = np.abs(P[k, 2] - P[k + m + 2, 2]) > np.abs(P[k + 1, 2] - P[k + m + 1, 2]); T = np.where(swap[:, None, None], np.stack([np.stack([k, k + 1, k + m + 1], 1), np.stack([k + 1, k + m + 2, k + m + 1], 1)], 1), np.stack([np.stack([k, k + 1, k + m + 2], 1), np.stack([k, k + m + 2, k + m + 1], 1)], 1)).reshape(-1, 3); return bag(piece(P, T, "water_ripples", UP, flat_uv(P, PLAN)))
def lake(size, wh):
    """The place for the photos: the piece laid side by side with copies of itself, as in a game, on a dark lake, below a sky with thin clouds that the ripples can mirror."""
    for o in [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("_")]:
        for way in ((SIZE, 0, 0), (0, SIZE, 0)): m = o.modifiers.new("beside", "ARRAY"); m.use_relative_offset, m.use_constant_offset, m.constant_offset_displace, m.count = False, True, way, 9
        o.location = (-4 * SIZE, -4 * SIZE, 0)
    k = garden(size, wh); o = bpy.data.objects["_floor"]; o.location.z = -1.2; o.scale = (30, 30, 1); b = o.data.materials[0].node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.045, .060, .045, 1), .22; bpy.data.objects["_sun"].rotation_euler = (math.radians(62), 0, math.radians(150)); W = bpy.context.scene.world.node_tree; N, link = W.nodes, W.links.new; ramp = next(x for x in N if x.type == "VALTORGB"); bg = next(x for x in N if x.type == "BACKGROUND"); ramp.color_ramp.elements[0].color = (.80, .84, .86, 1); ramp.color_ramp.elements[1].color = (.16, .34, .64, 1)
    at, cloud, see, both = (N.new("ShaderNode" + x) for x in ("TexCoord", "TexNoise", "MapRange", "MixRGB")); cloud.inputs["Scale"].default_value, cloud.inputs["Detail"].default_value, cloud.inputs["Roughness"].default_value = 2.6, 8, .62; see.inputs[1].default_value, see.inputs[2].default_value = .50, .74; link(at.outputs["Generated"], cloud.inputs["Vector"]); link(cloud.outputs[0], see.inputs[0]); link(see.outputs[0], both.inputs[0]); link(ramp.outputs[0], both.inputs[1]); both.inputs[2].default_value = (.95, .95, .94, 1); link(both.outputs[0], bg.inputs[0]); return k
VIEWS, STAGE = ((32, 13, 0, 0, 0, 12), (0, 50)), lake
CLOSE = (20, 17, .3, -1.6, 0, 3.4)
if __name__ == "__main__": release("water_surface", "nature", "Water surface", paint, build, VIEWS, 1.2)
