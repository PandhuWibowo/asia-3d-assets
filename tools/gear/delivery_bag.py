"""Ojol food delivery bag: a padded fabric box with a lid, zippers, and straps."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from shapes import *; from exporter import *
clear_scene(); OUT = sys.argv[sys.argv.index("--") + 1]; L, W, H = .40, .42, .40
def fabric_box(n, z, h, mat, bulge=.012, extra=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = n; o.scale = (W + extra, L + extra, h); o.location = (0, 0, z + h / 2); bpy.ops.object.transform_apply(); m = o.modifiers.new("b", "BEVEL"); m.width = .022; m.segments = 4; apply_all(o)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .1], cuts=14, use_grid_fill=True); rnd = np.random.default_rng(4)
    for v in bm.verts:
        a = [abs(v.co.x) / (W / 2), abs(v.co.y) / (L / 2), abs(v.co.z - z - h / 2) / (h / 2)]; k = int(np.argmax(a)); b = [a[i] for i in range(3) if i != k]; e = max(0, (1 - b[0] ** 4) * (1 - b[1] ** 4)); d = bulge * e + .0022 * e * math.sin(v.co.x * 31 + v.co.z * 23) * math.cos(v.co.y * 27 - v.co.z * 19); v.co[k] += math.copysign(d, v.co[k] - (z + h / 2 if k == 2 else 0))
    bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.materials.append(material(mat)); smooth_all(o, 50); return o
o = [fabric_box("body_main", 0, .335, "fabric_colored"), fabric_box("cover_lid", .335, .070, "fabric_colored", .008, .012)]
perimeter = lambda d, z, r=.03: [(sx * (L / 2 + d - (r if k in q else 0)), sy * (W / 2 + d - (0 if k in q else r)), z) for sx, sy, q in ((1, 1, (1,)), (1, -1, (0,)), (-1, -1, (1,)), (-1, 1, (0,))) for k in (0, 1)]
for z, m, r in ((.336, "plastic", .0055), (.018, "plastic", .006), (.392, "plastic", .005)): o.append(tube("trim", perimeter(.013, z), r, m, 8, 4, cover_lid=True))
o += [box("reflective", (L / 2 + .013, 0, .10), (.006, W * .86, .030), "reflective", .002), box("reflective_side_of", (0, W / 2 + .013, .10), (L * .86, .006, .030), "reflective", .002, mirror=True), box("pocket", (L / 2 + .012, 0, .215), (.010, .26, .15), "plastic", .004), tube("handle", [(.07, 0, .415), (.055, 0, .445), (-.055, 0, .445), (-.07, 0, .415)], .010, "plastic", 10), box("zipper_pull", (L / 2 + .016, .12, .333), (.006, .012, .03), "steel", .002)]
o.append(tube("strap", [(-L / 2 - .008, .11, .36), (-L / 2 - .055, .12, .30), (-L / 2 - .065, .12, .17), (-L / 2 - .008, .12, .04)], .024, "plastic", 10, mirror=True, flatten_z=.28)); o[-1].name = "strap"
export_asset(f"{OUT}/gear/delivery_bag", "delivery_bag", [merge_parts("delivery_bag", o)], dict(title="Food delivery bag", category="gear", style="fabric delivery box, unbranded"), color={"fabric_colored": "#0a8f3c"})
