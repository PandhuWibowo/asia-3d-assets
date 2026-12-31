"""The whole city bus and the whole intercity bus, put together from their spare parts for the 8K version.
Everything that turns on the real thing is an object of its own with its axis as origin: the leaves of the doors, the steering wheel, the engine door, the flaps of the luggage hold, and the wheels, which keep the names of the normal model.
What comes back again and again (seats, side windows, flaps, wheels) is one shape for each side of the bus that many objects share, so it is stored and painted only once."""
import numpy as np
from solid import LEVEL, bag
import buscabin as K, busbody as H, busdoors as G, busframe as J, carparts as T, coach as N, roadwheel as W
NEAR, INSIDE = 1, 2  # detail of what one sees from the outside, and of what lies behind glass or under the floor
def at(level, build):
    """A part in this level of detail."""
    old = LEVEL[0]; LEVEL[0] = max(level, old) if old > 1 else level
    try: return build()
    finally: LEVEL[0] = old
def one(level, build): return bag(*(p for _, _, p, _ in at(level, build)))
def both(level, build): p = one(level, build); return bag(p, p.mirror())
def hinged(name, parts):
    """The pieces of a part as objects of their own, with `name` in front."""
    return [(f"{name}_{n}" if n != name else n, f"{name}_{on}" if on and on != name else on, p, [np.asarray(o, float)]) for n, on, p, o in parts]
def again(name, level, build, places, pivot=None):
    """The same shape in many places. For every way in which it is turned or mirrored there is one shape, and its objects differ only in where they stand. pivot = its origin in its own measures."""
    p = one(level, build); c = np.zeros(3) if pivot is None else np.asarray(pivot, float); ways = {}
    for spot, M, o, *_ in places: ways.setdefault(tuple(np.round(np.asarray(M, float), 6).ravel()), []).append((spot, o))
    out = []
    for way, where in ways.items():
        M = np.array(way).reshape(3, 3); q = p.to((0, 0, 0), *M.T); spots = [np.asarray(o, float) + M @ c for _, o in where]; out.append(([f"{name}_{s}" for s, _ in where], None, q.move(*(spots[0] - M @ c)), spots))
    return out
def wheels(vehicle):
    out = []
    for end, build, places in (("front", W.bus_wheel_front, T.FRONT), ("rear", W.bus_wheel_rear, T.REAR)):
        for (side, (_, M, o, _)) in zip(("left", "right"), [q for q in places if q[3] == vehicle]): out.append((f"wheel_{side}_{end}", None, one(INSIDE, build).to(o, *M.T), [np.asarray(o, float)]))
    return out
def steering(z):
    (_, _, column, _), (_, _, wheel, o) = at(NEAR, K.steering_wheel); return column.move(0, 0, z), ("steering_wheel", None, wheel.move(0, 0, z), [np.asarray(o, float) + (0, 0, z)])
def city_bus():
    column, wheel = steering(0.); zero = [np.zeros(3)]
    out = bag(one(NEAR, H.body), one(NEAR, G.windscreen), one(NEAR, G.sign), one(NEAR, G.window_driver), both(NEAR, G.window_corner), one(NEAR, G.window_rear), both(NEAR, G.headlight), both(NEAR, G.tail_light), one(NEAR, G.bumper_front), one(NEAR, G.bumper_rear), both(NEAR, G.mirror), one(NEAR, K.air_conditioner))
    inn = bag(one(INSIDE, J.chassis), one(NEAR, K.dashboard), one(INSIDE, K.seat_driver), column, one(INSIDE, K.handrails))
    return [("bodywork", None, out, zero), ("cabin", None, inn, zero), wheel, *hinged("door_front", at(NEAR, G.door_front)), *hinged("door_middle", at(NEAR, G.door_middle)), *hinged("engine_door", at(NEAR, G.engine_door)), *again("window", INSIDE, G.window, G.window_places()), *again("seats", NEAR, K.seat_pair, K.seat_places()), *wheels("city_bus")]
def intercity_bus():
    column, wheel = steering(N.LIFT); zero = [np.zeros(3)]; up = lambda p, z: p.move(0, 0, z)
    out = bag(one(NEAR, N.body), one(NEAR, N.windscreen_), one(NEAR, N.sign_), one(NEAR, N.window_driver_), both(NEAR, N.window_corner_), one(NEAR, N.window_rear_), both(NEAR, N.headlight_), both(NEAR, N.tail_light_), one(NEAR, N.bumper_front_), one(NEAR, N.bumper_rear_), both(NEAR, N.mirror_), up(one(NEAR, K.air_conditioner), .45))
    inn = bag(one(INSIDE, N.chassis_), one(NEAR, N.dashboard_), up(one(INSIDE, K.seat_driver), N.LIFT), column, both(INSIDE, N.rack))
    return [("bodywork", None, out, zero), ("cabin", None, inn, zero), wheel, *hinged("door", at(NEAR, N.door_entry)), *hinged("engine_door", at(NEAR, N.engine_door_)), *again("luggage_door", INSIDE, N.flap_, N.flap_places(), at(INSIDE, N.flap_)[0][3]), *again("window", INSIDE, N.window_, N.window_places_()), *again("seats", INSIDE, N.seat_pair, N.seat_places()), *wheels("intercity_bus")]
def objects(parts):
    """Blender objects; those of one shape share its mesh."""
    import bpy
    from downhill import bike
    single = [(n if isinstance(n, str) else n[0], on, p, spots[0], None) for n, on, p, spots in parts]; made = bike.objects(single, {}); out = list(made); first = {o.name: o for o in made}
    for names, _, _, spots in parts:
        if isinstance(names, str): continue
        a = first[names[0]]
        for n, o in zip(names[1:], spots[1:]): b = bpy.data.objects.new(n, a.data); b.location = (o[1], -o[0], o[2]); bpy.context.scene.collection.objects.link(b); out.append(b)
    return out
def fine_shape(name, title, brand):
    """Writes the bus as a GLB with its info.json, for tools/hero."""
    import bpy, json, os, sys
    from exporter import clear_scene, triangles
    folder = f"{sys.argv[sys.argv.index('--') + 1]}/vehicles/{name}"; os.makedirs(folder, exist_ok=True); clear_scene(); obs = objects(dict(city_bus=city_bus, intercity_bus=intercity_bus)[name]()); top = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(top)
    for o in obs: o.parent = o.parent or top
    bpy.context.view_layer.update()
    for o in [top, *obs]: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{folder}/{name}.glb", export_format="GLB", use_selection=True, export_yup=True, export_animations=False); q = np.concatenate([np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]) for o in obs]); d = q.max(0) - q.min(0); meshes = {o.data.name: o for o in obs}
    json.dump(dict(name=name, title=title, category="vehicles", brand=brand, size_m=dict(length=round(float(d[1]), 3), width=round(float(d[0]), 3), height=round(float(d[2]), 3)), triangles=sum(map(triangles, obs)), parts=[o.name for o in obs], material=sorted({m.name for o in obs for m in o.data.materials if m})), open(f"{folder}/info.json", "w"), indent=2); print("ASSETS", name, sum(map(triangles, obs)), "drawn,", sum(map(triangles, meshes.values())), "stored", d.round(3))
