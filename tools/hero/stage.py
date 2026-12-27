"""A dark photo studio for hero models: a round backdrop without a horizon, a soft key light that grazes the surface, and two strips from behind that draw the edges.
The lights turn with the camera. fit() keeps the whole model in the picture, and find() looks for the spot with the most to see."""
import bpy, math, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
LENS, SENSOR = .085, .036
def _light(name, power, w, h, color=(1, 1, 1)): L = bpy.data.lights.new(name, "AREA"); L.shape = "RECTANGLE"; L.size, L.size_y, L.energy, L.color = w, h, power, color; o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); return o
class Stage:
    def __init__(s, size, low, width, height, samples):
        """size = diagonal of the model, low = height of the floor"""
        s.size, s.low, s.W, s.H = size, low, width, height; sc = s.sc = bpy.context.scene; sc.render.engine = "CYCLES"; c = sc.cycles; c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.use_denoising = True; c.max_bounces = 8; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", os.cpu_count())); sc.render.image_settings.file_format = "PNG"
        sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .25
        w = bpy.data.worlds.new("stage"); sc.world = w; w.use_nodes = True; N = w.node_tree; t = N.nodes.new("ShaderNodeTexEnvironment"); t.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles/studiolights/world/studio.exr")); N.links.new(t.outputs[0], N.nodes["Background"].inputs[0]); N.nodes["Background"].inputs[1].default_value = .30
        line = [(0, 0)] + [(r, .075 * max(r - 1.5, 0) ** 2) for r in np.linspace(1.5, 11, 40)]; k = 96; V = [(r * size * math.cos(2 * math.pi * i / k), r * size * math.sin(2 * math.pi * i / k), low + z * size) for r, z in line for i in range(k)]; F = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(line) - 1) for i in range(k)]
        me = bpy.data.meshes.new("backdrop"); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [True] * len(F)); m = bpy.data.materials.new("backdrop"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.072, .076, .082, 1); b.inputs["Roughness"].default_value = .48; me.materials.append(m); s.back = bpy.data.objects.new("backdrop", me); sc.collection.objects.link(s.back)
        q = size * size; s.lights = [(_light("key", 62 * q, .9 * size, .9 * size, (1, .97, .93)), (-58, 42, 1.75)), (_light("fill", 13 * q, 1.5 * size, 1.2 * size, (.86, .93, 1)), (62, 18, 2.1)), (_light("strip", 40 * q, .16 * size, 1.5 * size, (.92, .96, 1)), (142, 26, 1.7)), (_light("strip2", 30 * q, .16 * size, 1.5 * size, (1, .97, .94)), (-138, 34, 1.7)), (_light("top", 14 * q, 1.3 * size, .8 * size), (180, 78, 1.8)), (_light("glow", 30 * q, 1.2 * size, 1.2 * size, (.80, .88, 1)), None)]
        s.cam = bpy.data.objects.new("stage", bpy.data.cameras.new("stage")); sc.collection.objects.link(s.cam); sc.camera = s.cam; s.cam.data.lens = LENS * 1000; s.cam.data.sensor_width = SENSOR * 1000
    def axes(s, direction): a, e = (math.radians(v) for v in direction); out = np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); right = np.array((math.cos(a), math.sin(a), 0.)); return out, right, np.cross(out, right)
    def fit(s, points, direction, fill=.86):
        """(target, distance) so that all points lie inside the picture."""
        out, right, up = s.axes(direction); tx, ty = SENSOR / 2 / LENS * fill, SENSOR / 2 / LENS * fill * s.H / s.W; t, d = points.mean(0), s.size * 2.5
        for _ in range(40): p = points - (t + out * d); z = -(p @ out); x, y = p @ right / z, p @ up / z; t = t + right * (x.max() + x.min()) / 2 * d * .8 + up * (y.max() + y.min()) / 2 * d * .8; d *= 1 + .8 * (max((x.max() - x.min()) / 2 / tx, (y.max() - y.min()) / 2 / ty) - 1)
        return t, d
    def place(s, direction, target, distance, focus=False):
        """The camera looks at target from distance; the lights go with it."""
        out, right, up = s.axes(direction); c = np.asarray(target, float) + out * distance; s.cam.location = c; s.cam.rotation_euler = Vector(-out).to_track_quat("-Z", "Y").to_euler(); D = s.cam.data; D.clip_start, D.clip_end = distance / 500, s.size * 40; D.dof.use_dof = focus and s.size < 30; D.dof.focus_distance = distance; D.dof.aperture_fstop = 5.5 / distance; mid = np.array((0., 0., s.low + s.size * .22)) + np.r_[s.middle[:2], 0]
        for o, where in s.lights:
            if where is None: far, aim = mid - np.r_[out[:2] / np.linalg.norm(out[:2]), 0] * s.size * 2.2 + (0, 0, s.size * 2.6), mid - np.r_[out[:2] / np.linalg.norm(out[:2]), 0] * s.size * 6.5 + (0, 0, s.size * .8)
            else: a, _, _ = s.axes((direction[0] + where[0], where[1])); far, aim = mid + a * where[2] * s.size, mid
            o.location = far; o.rotation_euler = Vector(aim - far).to_track_quat("-Z", "Y").to_euler()
    def shoot(s, path, width=None, height=None): r = s.sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = width or s.W, height or s.H, 100; r.filepath = path; bpy.ops.render.render(write_still=True)
    def find(s, P, M, bonus, directions, spans=(.38, .27, .18), n=72):
        """The direction, target, and distance of a square close-up where many things meet. P = triangles, M = their materials, bonus = extra weight of each material."""
        tree = BVHTree.FromPolygons([Vector(p) for p in P.reshape(-1, 3)], [(i, i + 1, i + 2) for i in range(0, len(P) * 3, 3)]); best = None; F = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); pts = P.reshape(-1, 3)[:: max(1, len(P) // 7000)]
        for direction in directions:
            t, d = s.fit(pts, direction); out, right, up = s.axes(direction); c = t + out * d; half = d * SENSOR / 2 / LENS; hit = np.full((n, n), -1); far = np.zeros((n, n)); N = np.zeros((n, n, 3))
            for j in range(n):
                for i in range(n):
                    q, m, k, r = tree.ray_cast(Vector(c), Vector(t + right * ((i + .5) / n * 2 - 1) * half + up * ((j + .5) / n * 2 - 1) * half - c))
                    if k is not None: hit[j, i], far[j, i], N[j, i] = k, r, m
            on = hit >= 0; mat = np.where(on, M[np.maximum(hit, 0)], -1); e = np.zeros((n, n))
            for ax in 0, 1: a, b = (np.s_[1:, :], np.s_[:-1, :]) if ax == 0 else (np.s_[:, 1:], np.s_[:, :-1]); both = on[a] & on[b]; e[a] += both * ((mat[a] != mat[b]) * 1. + (np.abs((N[a] * N[b]).sum(-1)) < .88) * .7 + (np.abs(far[a] - far[b]) > s.size * .02) * .4)
            e += on * bonus[np.maximum(mat, 0)] * .6
            for span in spans:
                w = max(6, int(n * span)); S = lambda a: (lambda c: c[w:, w:] - c[:-w, w:] - c[w:, :-w] + c[:-w, :-w])(np.pad(a, ((1, 0), (1, 0))).cumsum(0).cumsum(1)); score = S(e) / w * (S(on.astype(float)) / w ** 2) ** 1.3 * span ** .8; j, i = np.unravel_index(score.argmax(), score.shape)
                if best is None or score[j, i] > best[0]:
                    u = (i + w / 2) / n * 2 - 1, (j + w / 2) / n * 2 - 1; box = far[j:j + w, i:i + w][on[j:j + w, i:i + w]]; depth = float(np.median(box)) if len(box) else d; ray = t + right * u[0] * half + up * u[1] * half - c; at = c + ray / np.linalg.norm(ray) * depth; best = score[j, i], direction, at, depth * w / n
        return best[1:]
