"""Car bodywork from horizontal slices: each row = the outline of the car at one height."""
from wheel import *
def body_main(name, slices, bump=None, mat="paint", nd=30, ns=70, nb=20, fine=4, more=()):
    """slices: [(z, s_front, s_rear, half_width, front_corner_length, front_power, rear_corner_length, rear_power)] from bottom to top. more = parts of the straight side, as (start, end) from 0 at the front to 1, whose mesh is twice as fine."""
    side = [i / ns for i in range(1, ns)]; side = sorted(side + [t + .5 / ns for t in side if any(a <= t < b for a, b in more)])
    L = curve_part([(q[0], q[1], q[2], *q[3:]) for q in slices], False, fine); bm = bmesh.new(); R = []
    for z, sf, sr, W, Lf, pf, Lb, pb in L:
        side_of = []
        for i in range(nd + 1): t = math.pi / 2 * i / nd; side_of.append((sf - Lf + Lf * math.cos(t) ** (2 / pf), W * math.sin(t) ** (2 / pf)))
        a, b = sf - Lf, sr + Lb
        side_of += [(a + (b - a) * t, W) for t in side]
        for i in range(nb + 1): t = math.pi / 2 * i / nb; side_of.append((sr + Lb - Lb * math.sin(t) ** (2 / pb), W * math.cos(t) ** (2 / pb)))
        q = []
        for s, x in side_of:
            if bump: x = x + bump(s, z) * (1 if W else 0) * min(1, (x / W) ** 6 if W else 0)
            q.append((s, x, z))
        ring = [bm.verts.new(P(*p)) for p in q]; ring += [bm.verts.new(P(p[0], -p[1], p[2])) for p in q[-2:0:-1]]; R.append(ring)
    n = len(R[0])
    for A, B in zip(R, R[1:]):
        for j in range(n): bm.faces.new((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return obj_part(name, bm, mat, 40)
def skin(o, thickness=.03):
    """Turn the bodywork into a hollow shell so the cabin shows through the windows."""
    origin(o); k = o["origin"]; m = o.modifiers.new("t", "SOLIDIFY"); m.thickness = thickness; m.offset = -1; m.use_even_offset = False; apply_all(o); o["origin"] = k; o["thickness"] = thickness; return o
