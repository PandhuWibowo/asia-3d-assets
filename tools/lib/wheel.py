"""Wheels, brake discs, suspension, number plates, and mirrors for all vehicles."""
from shapes import *
def tire(name, R, width, rim, groove_=True, seg=120, round_part=.5):
    """Tire with real tread geometry. R = outer radius, rim = rim radius. Centred at (0,0,0), axis x."""
    h = R - rim; prof = []
    for t in np.linspace(-1, 1, 25):
        a = abs(t); prof.append((t * width / 2 * (1 - .10 * max(0, (a - .8) / .2) ** 2), R - h * (round_part * .42 * a ** 2.4 if a < .8 else round_part * .42 * .585 + (a - .8) / .2 * (1 - round_part * .42 * .585))))
    bm = bmesh.new(); G = []
    for i in range(seg):
        k = 2 * math.pi * i / seg; ring = []
        for j, (x, r) in enumerate(prof):
            t = -1 + j / 12
            if groove_ and abs(t) < .74:
                f = (i / seg * 30 + abs(t) * 1.5) % 1; r -= .0045 * (1 if (f < .24 and abs(t) > .16) or abs(abs(t) - .12) < .03 else 0)
            ring.append(bm.verts.new((x, math.cos(k) * r, math.sin(k) * r)))
        G.append(ring)
    for i in range(seg):
        A, B = G[i], G[(i + 1) % seg]
        for j in range(24): bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
        bm.faces.new((A[24], A[0], B[0], B[24]))
    return obj_part(name, bm, "rubber", 28)
def wheel(name, R, width, rim, wheel_rim="wheel_spoke", n=5, mat="rim", rim_width=None, brake_disc=0, seg=96):
    """One complete wheel centred at (0,0,0): tire, rim, spokes, brake disc on the right side (negative x)."""
    L = (rim_width or width * .82) / 2; o = [tire("tire", R, width, rim + .004)]
    o.append(revolve("lip", [(rim + .006, -L), (rim + .006, -L + .006), (rim - .008, -L + .010), (rim - .016, -L * .55), (rim - .016, L * .55), (rim - .008, L - .010), (rim + .006, L - .006), (rim + .006, L), (rim - .004, L + .001), (rim - .013, L - .010), (rim - .024, L * .5), (rim - .024, -L * .5), (rim - .013, -L + .010), (rim - .004, -L - .001)], (0, 0, 0), mat=mat, seg=seg, cover_lid=True))
    hub = rim * .2
    if wheel_rim == "wheel_spoke":
        for i in range(n):
            a0 = 2 * math.pi * i / n
            for d in (-1, 1):
                q = [(hub * .8, a0 + d * .16), (rim * .5, a0 + d * .15), (rim - .018, a0 + d * .27)]; bm = bmesh.new(); ring = []
                for r, a in curve_part([(r * math.cos(a), r * math.sin(a), 0) for r, a in q], False, 5)[:, :2]:
                    rr = math.hypot(r, a); t = np.array((-a, r)) / rr; w = .0085 + .004 * (rr / rim) ** 3; tb = .019 - .006 * rr / rim; ring.append([bm.verts.new((x, -(r + t[0] * w * u), a + t[1] * w * u)) for x, u in ((-tb, -.8), (-tb * .6, -1.15), (tb * .6, -1.15), (tb, -.8), (tb, .8), (tb * .6, 1.15), (-tb * .6, 1.15), (-tb, .8))])
                for A, B in zip(ring, ring[1:]):
                    for j in range(8): bm.faces.new((A[j], A[(j + 1) % 8], B[(j + 1) % 8], B[j]))
                bm.faces.new(ring[0]); bm.faces.new(ring[-1]); o.append(obj_part("wheel_spoke", bm, mat))
        o.append(revolve("hub_body", [(0, -.045), (hub * .7, -.045), (hub, -.034), (hub, .034), (hub * .7, .045), (0, .045)], (0, 0, 0), mat=mat, seg=32))
    elif wheel_rim == "spoke":
        for i in range(36):
            a = 2 * math.pi * i / 36; d = .62 * (1 if i % 4 < 2 else -1); sx = 1 if i % 2 else -1
            o.append(tube("spoke", [(math.cos(a + d) * .03, sx * .024, math.sin(a + d) * .03), (math.cos(a) * (rim - .018), 0, math.sin(a) * (rim - .018))], .0015, "chrome", 5))
        o.append(revolve("hub_body", [(.012, -.05), (.036, -.03), (.036, -.022), (.022, -.016), (.022, .016), (.05, .022), (.05, .045), (.012, .05)], (0, 0, 0), mat="steel", seg=32))
    if brake_disc:
        x = -(L * .55 + .016); o.append(revolve("brake_disc", [(brake_disc * .62, x - .002), (brake_disc, x - .002), (brake_disc, x + .002), (brake_disc * .62, x + .002)], (0, 0, 0), mat="brake_disc", seg=64, cover_lid=True))
        for i in range(5):
            a = 2 * math.pi * i / 5; o.append(tube("brake_arm", [(math.cos(a) * hub * .8, x + .004, math.sin(a) * hub * .8), (math.cos(a + .35) * brake_disc * .66, x, math.sin(a + .35) * brake_disc * .66)], .006, "steel_dark", 6))
        cs = disc_holes(brake_disc, x); o.append(cs)
    return merge_parts(name, o)
def disc_holes(c, x):
    bm = bmesh.new()
    for i in range(24):
        a = 2 * math.pi * i / 24; r = c * (.76 + .12 * (i % 2)); q = [[bm.verts.new((x + s * .0025, -(math.cos(a) * r + math.cos(k) * .0035), math.sin(a) * r + math.sin(k) * .0035)) for k in np.linspace(0, 2 * math.pi, 8, endpoint=False)] for s in (-1, 1)]
        for f in q: bm.faces.new(f)
    return obj_part("hole", bm, "rubber")
def put(o, s, x, z): o.location = P(s, x, z); return o
def spring(name, a, b, r=.026, wire=.0045, lilit=8, mat="steel_dark", mirror=False):
    A, B = np.array(a, float), np.array(b, float); d = B - A; L = np.linalg.norm(d); d /= L; u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); t = np.linspace(.16, .80, lilit * 12)
    q = [tuple(A + d * L * k + (u * math.cos(i / 12 * 2 * math.pi) + w * math.sin(i / 12 * 2 * math.pi)) * r) for i, k in enumerate(t)]; o = [tube("thread", q, wire, mat, 6, fine=False, mirror=mirror), tube("rod", [tuple(A + d * .004), tuple(A + d * L * .6)], r * .62, "steel_dark", 14, mirror=mirror), tube("as", [a, b], r * .34, "chrome", 10, mirror=mirror), tube("cover_lid", [tuple(A + d * L * .80), tuple(A + d * L * .97)], r * 1.1, "plastic", 14, mirror=mirror)]
    return merge_parts(name, o)
def plate(name, s, z, slant=20, w=.275, h=.11, text="AB 1234 XY", front=False):
    """White number plate with a made-up number (AB 1234 XY)."""
    o = [box("board", (0, 0, 0), (.003, w, h), "plate", .001)]
    for t, uk, zz in ((text, w * .165, .012), ("12.30", w * .07, -h * .34)):
        c = bpy.data.curves.new("letters", "FONT"); c.body = t; c.size = uk; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .0006; k = bpy.data.objects.new("letters", c); bpy.context.scene.collection.objects.link(k); k.rotation_euler = (math.pi / 2, 0, 0 if front else math.pi); k.location = P(.0024 if front else -.0024, 0, zz); bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(k.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(k.matrix_world); bpy.data.objects.remove(k); x = bpy.data.objects.new("letters", me); bpy.context.scene.collection.objects.link(x); me.materials.clear(); me.materials.append(material("plate_text")); o.append(x)
    k = merge_parts(name, o); k.data.transform(Matrix.Translation(P(s, 0, z)) @ Matrix.Rotation(math.radians(-slant if front else slant), 4, "X") @ (Matrix.Identity(4))); return k
