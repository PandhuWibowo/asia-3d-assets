"""Spare parts of the downhill bike, each one an asset of its own. They come from the builders of the bike, so they fit together at their real size.
`mounts` in info.json says where a part sits on the bike: position and rotation (x, y, z, w) along the axes of the GLB. A part of one end only has one mount, a tyre has two. `inside` names the parts that already contain it."""
import bmesh, json, math, os, sys
from exporter import *
from solid import *
from downhill import bike, frame as F, fork as K, wheels as W, drive as V, parts as A, livery as L
import solid; solid.ROUND, solid.COUNT, solid.LOOSE = (1.5, .46, .30, .18), (1.7, .13, .040, .013), (3e-6, 4e-5, 2e-4, 7e-4); solid.GRID[0] = .55  # seen alone and close, a part needs more detail than on the bike
UP, FRONT, LEFT, RIGHT = (0, 0, 1), (1, 0, 0), (0, 1, 0), (0, -1, 0); flat = bike.flat; RW, FW, BB = flat(F.RW), flat(F.FW), flat(F.BB); HERE = [("", np.eye(3), np.zeros(3))]; EYE = F.link_plan()[0]((431, 243))[0]  # upper end of the shock
def about_x(degrees): c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees)); return np.array([(c, 0, s), (0, 1, 0), (-s, 0, c)])
def only(p, *names):
    """The triangles of these materials."""
    q = p.copy(); on = np.isin(p.M, [number(n) for n in names]); q.P, q.N, q.U, q.M = p.P[on], p.N[on], p.U[on], p.M[on]; return q
def cables(): pins, where, tension = V.chain_pins(); _, _, front, rear = A.brakes(); return A.cables(front, rear, V.derailleur(pins, where, tension)[1])
def lever(side): return A.lever()[0].to(*A.on_bar(.232 * side, 38))
def fork(): return [("fork", None, bag(K.crowns(), K.uppers()), F.leg(.078, 0, -.006)), ("lowers", "fork", L.fork_paint(K.lowers()), FW)]
def frame(): joints, _ = F.pivots(); return [("frame", None, bag(L.frame_paint(F.main_frame()), A.seat_clamp(), A.badge(), joints), BB), ("link", "frame", F.links().both(), flat(F.NOSE)), ("swingarm", "frame", bag(L.arm_paint(F.swingarm()), A.stay_guard()), flat(F.MAIN))]
def brake_front(): return [("lever", None, lever(1), A.on_bar(.232, 38)[0]), ("hose", "lever", cables()[0], A.on_bar(.232, 38)[0]), ("caliper", "lever", A.brakes()[0], FW)]
def brake_rear(): rest = cables()[1]; o = A.on_bar(-.232, 38)[0]; return [("lever", None, lever(-1), o), ("hose", "lever", only(rest, "hose_black", "bolt", "steel"), o), ("caliper", "lever", A.brakes()[1], RW)]
def shifter(): o = A.on_bar(-.196, 38); return [("shifter", None, A.shifter()[0].to(*o), o[0]), ("cable", "shifter", only(cables()[1], "cable_black"), o[0])]
def wheel(hub, at, more=()): return [("wheel", None, bag(hub.move(*at), *more), at), ("rim", "wheel", W.rim().move(*at), at), ("tyre", "wheel", W.tyre().move(*at), at)]
def one(name, *pieces, at=(0, 0, 0)): return [(name, None, bag(*pieces), np.asarray(at, float))]
def derailleur(): pins, where, tension = V.chain_pins(); return one("derailleur", V.derailleur(pins, where, tension)[0], V.hanger(), at=flat(V.HANG))
def cassette(): pins, where, _ = V.chain_pins(); return one("cassette", V.cassette(V.phase_of(pins, where, 1, V.RW)), at=RW)
def cranks(): pins, where, _ = V.chain_pins(); return one("cranks", V.cranks(V.phase_of(pins, where, 0, V.BB)), at=BB)
def pedal_mounts(): _, right, left = V.pedals(); return [("left", about_x(-5), left + (0, .15, 0)), ("right", about_x(3.5) @ np.diag((-1., -1., 1.)), right - (0, .15, 0))]
BOTH = [("front", np.eye(3), FW), ("rear", np.eye(3), RW)]; FORK_FRONT = (F.AHEAD[0], 0, F.AHEAD[1])
# name: title, style, how to build it, which side is up, which side looks to the front, whether it lies there as if somebody put it down, and the cameras (degrees around, degrees up, how much of the picture it fills, what it looks at)
SPARES = dict(
    bike_frame=("Downhill bike frame", "swingarm and link move, 200 mm travel", frame, UP, FRONT, False, HERE, ((-62, 12), (-90, 4), (40, 14), (-120, 16))),
    bike_fork=("Dual-crown fork", "200 mm travel, the lower legs slide", fork, FORK_FRONT, (-F.DOWN[0], 0, -F.DOWN[1]), True, HERE, ((40, 26), (-60, 30), (8, 40), (160, 24))),
    bike_shock=("Coil shock", "with a separate reservoir", lambda: one("shock", F.shock(EYE), at=flat(EYE)), LEFT, FRONT, True, HERE, ((-38, 28), (55, 28), (-90, 12), (130, 30))),
    bike_handlebar=("Handlebar and stem", "800 mm wide, lock-on grips", lambda: one("handlebar", K.cockpit(), at=F.leg(-.05, 0, .0375)), UP, FRONT, True, HERE, ((32, 24), (0, 8), (150, 26), (-60, 20))),
    bike_brake_front=("Front disc brake", "lever, hose, and four-piston caliper", brake_front, LEFT, FRONT, True, HERE, ((-40, 24), (30, 34), (90, 40), (160, 30))),
    bike_brake_rear=("Rear disc brake", "lever, hose, and four-piston caliper", brake_rear, RIGHT, FRONT, True, HERE, ((62, 20), (-60, 24), (0, 40), (140, 24))),
    bike_shifter=("Shifter with cable", "for seven or more gears", shifter, RIGHT, FRONT, True, HERE, ((62, 20), (-60, 24), (0, 40), (140, 24))),
    bike_saddle=("Bike saddle", "stitched cover on steel rails", lambda: one("saddle", A.saddle()), UP, FRONT, True, HERE, ((38, 22), (90, 8), (0, 50), (205, 14))),
    bike_seatpost=("Seatpost with clamp", "for saddles with rails", lambda: [("post", None, A.seatpost(), flat(F.SEAT)), ("clamp", "post", A.seat_clamp(), flat(F.SEAT))], LEFT, FRONT, True, HERE, ((40, 26), (-35, 24), (90, 12), (170, 24))),
    bike_crankset=("Crankset", "165 mm arms, 36 teeth", cranks, RIGHT, FRONT, True, HERE, ((30, 42), (-50, 24), (90, 14), (160, 36))),
    bike_pedal=("Flat pedal", "metal body with grub screws", lambda: one("pedal", V.pedal()), UP, FRONT, True, pedal_mounts(), ((38, 30), (0, 10), (90, 16), (-40, 60))),
    bike_chain=("Bike chain", "every link modelled", lambda: one("chain", V.chain()[0], at=BB), RIGHT, FRONT, True, HERE, ((28, 40), (0, 70), (-60, 22), (150, 34))),
    bike_cassette=("Cassette", "ten sprockets, 11 to 25 teeth", cassette, RIGHT, FRONT, True, HERE, ((35, 32), (0, 6), (-30, 70), (160, 24))),
    bike_chain_guide=("Chain guide", "two guides and a skid plate", lambda: one("guide", V.guide(), at=BB), RIGHT, FRONT, True, HERE, ((30, 44), (-45, 26), (90, 20), (170, 40))),
    bike_derailleur=("Rear derailleur", "short cage, with its hanger", derailleur, RIGHT, FRONT, True, HERE, ((25, 40), (-50, 28), (90, 24), (165, 36))),
    bike_wheel_front=("Front bike wheel", "27.5 inch, 32 spokes, 203 mm disc", lambda: wheel(W.front(), FW), UP, FRONT, False, HERE, ((58, 9), (90, 2), (20, 10), (-62, 12))),
    bike_wheel_rear=("Rear bike wheel", "27.5 inch, 32 spokes, 203 mm disc", lambda: wheel(W.rear(), RW), UP, FRONT, False, HERE, ((-58, 9), (-90, 2), (20, 10), (62, 12))),
    bike_tyre=("Downhill tyre", "27.5 by 2.4 inch, knobbly", lambda: one("tyre", W.tyre()), UP, FRONT, False, BOTH, ((52, 12), (90, 2), (0, 4), (28, 30))),
    bike_rim=("Bike rim", "27.5 inch, 32 holes, with valve", lambda: one("rim", W.rim()), UP, FRONT, False, BOTH, ((52, 12), (90, 2), (20, 8), (-55, 16))),
    bike_brake_disc=("Brake disc", "203 mm, six bolts", lambda: one("disc", W.disc(.1015)), LEFT, FRONT, True, [("front", np.eye(3), FW + (0, W.FLOTOR, 0)), ("rear", np.eye(3), RW + (0, W.RLOTOR, 0))], ((30, 40), (0, 12), (0, 78), (-50, 28))))
INSIDE = dict.fromkeys(("bike_tyre", "bike_rim", "bike_brake_disc"), ["bike_wheel_front", "bike_wheel_rear"])  # what the wheels already have
def resting(P, up):
    """Which direction points up when a part lies on the ground by itself: of all sides that it does not tip over from, the one nearest to `up`."""
    T = P.reshape(-1, 3, 3); area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); heavy = (T.mean(1) * area[:, None]).sum(0) / area.sum(); V_ = P.reshape(-1, 3) - heavy; i = np.arange(3000) + .5; z = 1 - 2 * i / 3000; a = math.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - z * z)
    ways = np.stack([r * np.cos(a), r * np.sin(a), z], 1); Q = V_[np.unique(np.concatenate([(V_ @ w.T).argmax(0) for w in np.array_split(ways, 30)]))]; bm = bmesh.new(); [bm.verts.new(q) for q in Q]; bmesh.ops.convex_hull(bm, input=bm.verts); best = None; size = np.ptp(Q, 0).max()
    for f in bm.faces:
        n = np.array(f.normal)
        if f.calc_area() < 1e-9 or n @ np.asarray(up) > -.2: continue
        d = Q @ n; S = Q[d > d.max() - size * .002]; e = unit(np.cross(n, (1, 0, 0) if abs(n[0]) < .8 else (0, 1, 0))); g = np.cross(n, e); s = np.stack([S @ e, S @ g], 1); ring_ = np.sort(np.arctan2(s[:, 1], s[:, 0])); gap = np.diff(np.r_[ring_, ring_[0] + 2 * math.pi]).max()  # the heaviest point is inside if no gap around it is as wide as a half turn
        if len(S) > 2 and gap < math.pi - .02 and (best is None or -n @ np.asarray(up) > best[0]): best = -n @ np.asarray(up), -n
    bm.free(); return best[1] if best else np.asarray(up, float)
def seen(points, way, fill, res):
    """Distance of the camera at which the part fills this share of the picture, and the point it looks at."""
    a, e = math.radians(way[0]), math.radians(way[1]); back = np.array((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); right = np.array((math.cos(a), math.sin(a), 0)); up = np.cross(back, right); h = 18 / 70; v = h * res[1] / res[0]; look = (points.min(0) + points.max(0)) / 2; far = 0
    for _ in range(6):
        q = points - look; b, x, y = q @ back, q @ right, q @ up; far = max((b + np.abs(x) / (h * fill)).max(), (b + np.abs(y) / (v * fill)).max()); px, py = x / (far - b), y / (far - b); look = look + right * (px.min() + px.max()) / 2 * far + up * (py.min() + py.max()) / 2 * far
    return look, far
def make(name, table=None):
    """table = other parts than those of the bike; the fourth value of its mounts names the vehicle."""
    title, style, build, up, front, lying, mounts, views = (table or SPARES)[name]; folder = f"{sys.argv[sys.argv.index('--') + 1]}/parts/{name}"; os.makedirs(folder, exist_ok=True); first = LEVEL[0]
    def lie():
        """All levels of detail lie the same way, the hero too: like the light version, because a finer shape can come to rest on another side."""
        LEVEL[0] = 2; clear_scene(); P = np.concatenate([p.P for _, _, p, _ in build()]); u = unit(resting(P, up) if lying else np.asarray(up, float)); f = np.asarray(front, float); f = unit(f - u * (f @ u)); M = np.array([f, np.cross(u, f), u]); Q = P.reshape(-1, 3) @ M.T; lo, hi = Q.min(0), Q.max(0); return M, np.array((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    def write(level):
        LEVEL[0] = level; clear_scene(); parts = build(); obs = bike.objects([(n, on, p.to(o, *M.T), np.asarray(at, float) @ M.T + o, None) for n, on, p, at in parts], {}); top = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(top); obs[0].parent = top; bpy.context.view_layer.update()
        for x in [top, *obs]: x.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}{f'_lod{level - 1}' if level > 1 else ''}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False); return obs
    M, o = lie(); lighter = {} if FAST else {f"triangles_lod{k - 1}": sum(map(triangles, write(k))) for k in (2, 3)}; obs = write(first); q = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in obs]); lo, hi = q.min(0), q.max(0); d = hi - lo; D = np.array([(0, 1, 0), (0, 0, 1), (1, 0, 0)], float); where = []
    for spot, R, t, *vehicle in mounts:
        turn_ = D @ R @ M.T @ D.T; at = D @ (R @ (-M.T @ o) + t); other = np.linalg.det(turn_) < 0; r = Matrix((turn_ @ np.diag((-1., 1., 1.)) if other else turn_).tolist()).to_quaternion()  # a part for the other side is mirrored first, then turned
        where.append(dict(on=vehicle[0] if vehicle else "downhill_bike", **dict(spot=spot) if spot else {}, position=[round(float(x), 5) for x in at], rotation=[round(float(x), 6) for x in (r.x, r.y, r.z, r.w)], **(dict(scale=[-1, 1, 1]) if other else {})))
    info = dict(name=name, title=title, category="parts", style=style, size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=sum(map(triangles, obs)), parts=[x.name for x in obs], material=sorted({m.name for x in obs for m in x.data.materials if m}), mounts=where, **(dict(inside=INSIDE[name]) if name in INSIDE else {}), **lighter); json.dump(info, open(f"{folder}/info.json", "w"), indent=2, ensure_ascii=False); print("ASSETS", name, info["triangles"], info["size_m"])
    B = float(np.linalg.norm(d)) * .88; cam = studio(B); res = (1200, 800)
    for i, way in enumerate(views[:1] if FAST else views): look, far = seen(q, way, .86, res); photo(cam, f"{folder}/preview{f'_{i}' if i else ''}.png", way, look, far)
