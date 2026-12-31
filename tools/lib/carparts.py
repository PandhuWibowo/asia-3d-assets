"""Spare parts of the angkot, the cars, and the buses, each one an asset of its own. Shapes: roadwheel.py, alloywheel.py, cardoor.py, angkot*.py, bus*.py, and coach.py; pose, levels of detail, and photos: make() in downhill/spares.py.
`mounts` in info.json says where a part sits on the vehicle: position and rotation (x, y, z, w) along the axes of the GLB."""
import numpy as np
from downhill import spares
import alloywheel as A, angkotbody as B, angkotcabin as I, angkotdoors as D, angkotframe as F, busbody as H, buscabin as K, busdoors as G, busframe as J, cardoor as C, coach as N, roadwheel as W
OUT, UP = (0, 1, 0), (0, 0, 1)  # the outside of a wheel looks at the camera
TURN = np.diag([-1., -1., 1.])  # a wheel of the left side, turned for the right one
def corners(vehicle, wide, front, rear, R):
    """The places of the wheels: half the distance between them across, how far forward of the middle the axles are (or None), and their height."""
    return [(f"{side}_{end}", np.eye(3) if side == "left" else TURN, np.array((s, wide * (1 if side == "left" else -1), R)), vehicle) for end, s in (("front", front), ("rear", rear)) if s is not None for side in ("left", "right")]
ANGKOT = corners("angkot", .636, 1.23, -1.17, .282)
FRONT, REAR = [[m for v, f, r in (("intercity_bus", 3.35, -2.75), ("city_bus", 3.2, -2.9)) for m in corners(v, 1.06, *((f, None) if end == "front" else (None, r)), .5)] for end in ("front", "rear")]
MPV, SUV = corners("luxury_mpv", .775, 1.53, -1.47, .37), corners("electric_suv", .782, 1.35, -1.27, .358)
HANDED = lambda spot: [(f"left_{spot}", np.eye(3), np.zeros(3), "electric_suv"), (f"right_{spot}", np.diag([1., -1., 1.]), np.zeros(3), "electric_suv")]  # built where the car has it; on the right side it is mirrored
AHEAD, BACK, RIGHT = (1, 0, 0), (-1, 0, 0), (0, -1, 0)
VAN = [("", np.eye(3), np.zeros(3), "angkot")]; PAIR = [("left", np.eye(3), np.zeros(3), "angkot"), ("right", np.diag([1., -1., 1.]), np.zeros(3), "angkot")]  # the parts of the angkot are built where it has them, too
DOOR = [(28, 10), (205, 10), (0, 4), (152, 14)]
BUS = [("", np.eye(3), np.zeros(3), "city_bus")]; BOTH = [("left", np.eye(3), np.zeros(3), "city_bus"), ("right", np.diag([1., -1., 1.]), np.zeros(3), "city_bus")]  # the same for the city bus
COACH, SIDES = [("", np.eye(3), np.zeros(3), "intercity_bus")], [(k, np.diag([1., m, 1.]), np.zeros(3), "intercity_bus") for k, m in (("left", 1.), ("right", -1.))]  # and for the intercity bus
spares.INSIDE.update(angkot_tyre=["angkot_wheel"], bus_tyre=["bus_wheel_front", "bus_wheel_rear"])
WHEEL = [(28, 12), (62, 14), (0, 4), (205, 16)]
CARPARTS = {
    "angkot_wheel": ("Angkot wheel", "Pressed steel wheel, 13 inch, with a van tyre, invented make", W.angkot_wheel, UP, OUT, False, ANGKOT, WHEEL),
    "angkot_tyre": ("Angkot tyre", "Van tyre, 165 R13, invented make", W.angkot_tyre, UP, OUT, False, ANGKOT, WHEEL),
    "bus_wheel_front": ("Bus front wheel", "Steel wheel, 22.5 inch, with a tubeless tyre, invented make", W.bus_wheel_front, UP, OUT, False, FRONT, WHEEL),
    "bus_wheel_rear": ("Bus rear wheels", "Two steel wheels side by side, 22.5 inch, invented make", W.bus_wheel_rear, UP, OUT, False, REAR, WHEEL),
    "mpv_wheel": ("MPV wheel", "Cast wheel, 20 inch, ten pairs of polished spokes, invented make", A.mpv_wheel, UP, OUT, False, MPV, WHEEL),
    "suv_wheel": ("SUV wheel", "Cast wheel, 18 inch, five pairs of polished blades with dark fins between them, invented make", A.suv_wheel, UP, OUT, False, SUV, WHEEL),
    "suv_door_front": ("SUV front door", "Left front door with window, trim, lock, hinges, and mirror; mirror it for the right side", C.front_door, UP, OUT, False, HANDED("front"), DOOR),
    "suv_door_rear": ("SUV rear door", "Left rear door with window, trim, lock, and hinges; mirror it for the right side", C.rear_door, UP, OUT, False, HANDED("rear"), DOOR),
    "angkot_body": ("Angkot body", "Bare body with folded door openings, lining, floor, step, and grille, without doors, windows, and seats", B.body, UP, AHEAD, False, VAN, [(38, 12), (-142, 16), (90, 5), (24, 30)]),
    "angkot_chassis": ("Angkot chassis", "Ladder frame with engine, gearbox, both axles on leaf springs, steering, exhaust, and fuel tank", F.chassis, UP, AHEAD, False, VAN, [(48, 26), (-130, 24), (90, 6), (20, 40)]),
    "angkot_door_front": ("Angkot front door", "Left front door with quarter window, winder, padded trim, lock, and hinges; mirror it for the right side", D.front_door, UP, OUT, False, PAIR, DOOR),
    "angkot_door_sliding": ("Angkot sliding door", "Side door with sliding window, handles, lock, and the rollers it hangs on", D.sliding_door, UP, OUT, False, VAN, DOOR),
    "angkot_tailgate": ("Angkot tailgate", "Rear door with window, number plate and its lamps, handle, lock, hinges, and gas struts", D.tailgate, UP, BACK, False, VAN, DOOR),
    "angkot_windscreen": ("Angkot windscreen", "Curved glass with a shaded band, its rubber, and two wipers", D.windscreen, UP, AHEAD, False, VAN, [(30, 12), (0, 6), (62, 10), (205, 16)]),
    "angkot_window_side": ("Angkot side window", "Sliding window in an aluminium frame with its rubber; mirror it for the right side", lambda: D.side_window(D.SMALL[0]), UP, OUT, False, PAIR, DOOR),
    "angkot_window_rear": ("Angkot rear side window", "Sliding window behind the rear wheels, in an aluminium frame; mirror it for the right side", lambda: D.side_window(D.SMALL[1]), UP, OUT, False, PAIR, DOOR),
    "angkot_window_long": ("Angkot long side window", "Wide sliding window of the right side, in an aluminium frame with its rubber", lambda: D.side_window(*D.LONG, -1), UP, RIGHT, False, VAN, DOOR),
    "angkot_headlight": ("Angkot headlight", "Two reflectors and an indicator behind one fluted lens; mirror it for the right side", D.headlight, UP, AHEAD, False, PAIR, [(24, 12), (0, 4), (60, 14), (208, 18)]),
    "angkot_tail_light": ("Angkot tail light", "Brake light, indicator, reversing light, and reflector in one lamp; mirror it for the right side", D.tail_light, UP, (-.8, .6, 0), False, PAIR, [(30, 10), (0, 4), (-60, 10), (160, 12)]),
    "angkot_mirror": ("Angkot mirror", "Large mirror on two bent tubes; mirror it for the right side", D.mirror, UP, BACK, False, PAIR, [(24, 10), (-140, 12), (0, 4), (90, 10)]),
    "angkot_seat_front": ("Angkot front seat", "Vinyl seat with sewn channels on a steel frame, with slide and recliner", I.front_seat, UP, AHEAD, False, [("driver", np.eye(3), np.zeros(3), "angkot"), ("passenger", np.eye(3), np.array((0, .72, 0)), "angkot")], [(34, 14), (205, 14), (0, 6), (90, 8)]),
    "angkot_bench_long": ("Angkot long bench", "Bench of the right side for seven, vinyl on a steel frame that goes around the wheel box", I.bench_long, UP, OUT, False, VAN, [(28, 16), (205, 16), (0, 6), (-40, 24)]),
    "angkot_bench_short": ("Angkot short bench", "Bench of the door side for four, vinyl on a steel frame that goes around the wheel box", I.bench_short, UP, RIGHT, False, VAN, [(28, 16), (205, 16), (0, 6), (-40, 24)]),
    "angkot_steering_wheel": ("Angkot steering wheel", "Three-spoke wheel that turns, on its column with stalks and ignition lock", I.steering_wheel, UP, BACK, False, VAN, [(26, 30), (90, 8), (0, 40), (205, 20)]),
    "angkot_dashboard": ("Angkot dashboard", "Dials, radio, heater, vents, switches, and glove box in a moulded dashboard", I.dashboard, UP, BACK, False, VAN, [(22, 18), (0, 10), (-32, 24), (200, 26)]),
    "city_bus_body": ("City bus body", "Bare body of a low-floor bus with roof, hatches, lining, floor, and engine platform, without doors, seats, and opening windows", H.body, UP, AHEAD, False, BUS, [(38, 12), (-142, 14), (90, 4), (30, 34)]),
    "city_bus_chassis": ("City bus chassis", "Frame below a low floor, axles on air springs with disc brakes, engine, gearbox, radiator, tanks, and exhaust", J.chassis, UP, AHEAD, False, BUS, [(44, 30), (-135, 24), (90, 10), (0, 18)]),
    "city_bus_door_front": ("City bus front door", "Two glazed leaves that turn on posts, with rubber where they meet and a yellow handle on each", G.door_front, UP, OUT, False, BUS, DOOR),
    "city_bus_door_middle": ("City bus middle door", "Two wide glazed leaves that turn on posts, with rubber where they meet and a yellow handle on each", G.door_middle, UP, OUT, False, BUS, DOOR),
    "city_bus_windscreen": ("City bus windscreen", "Laminated glass around both corners, with printed edge, shaded band, and two long wipers", G.windscreen, UP, AHEAD, False, BUS, [(30, 12), (0, 5), (62, 10), (205, 14)]),
    "city_bus_sign": ("City bus destination sign", "Board with amber lamps behind a dark pane; it reads 01 PASAR-TERMINAL", G.sign, UP, AHEAD, False, BUS, [(24, 10), (0, 4), (-30, 14), (200, 14)]),
    "city_bus_window": ("City bus side window", "Tinted pane, glued in, with a flap above that tilts inwards; mirror it for the left side", G.window, UP, RIGHT, False, G.window_places(), DOOR),
    "city_bus_window_driver": ("City bus driver window", "Tinted pane with a small sliding window for the driver", G.window_driver, UP, RIGHT, False, BUS, DOOR),
    "city_bus_window_corner": ("City bus corner window", "Tinted pane that bends around the rear corner; mirror it for the right side", G.window_corner, UP, OUT, False, BOTH, [(28, 10), (205, 10), (0, 4), (-40, 12)]),
    "city_bus_window_rear": ("City bus rear window", "Curved tinted pane with a printed edge", G.window_rear, UP, BACK, False, BUS, DOOR),
    "city_bus_engine_door": ("City bus engine door", "Rear lid with two fields of slats, latch, hinges, and gas struts", G.engine_door, UP, BACK, False, BUS, DOOR),
    "city_bus_headlight": ("City bus headlight", "Two square reflectors and an indicator behind one clear lens; mirror it for the right side", G.headlight, UP, AHEAD, False, BOTH, [(24, 12), (0, 4), (60, 14), (208, 18)]),
    "city_bus_tail_light": ("City bus tail light", "Two brake lights and an indicator on a dark base; mirror it for the right side", G.tail_light, UP, (-.8, .6, 0), False, BOTH, [(30, 10), (0, 4), (-50, 10), (160, 12)]),
    "city_bus_bumper_front": ("City bus front bumper", "Moulded bumper around both corners, with the number plate", G.bumper_front, UP, AHEAD, False, BUS, [(28, 16), (0, 6), (62, 14), (205, 24)]),
    "city_bus_bumper_rear": ("City bus rear bumper", "Moulded bumper around both corners, with the number plate", G.bumper_rear, UP, BACK, False, BUS, [(28, 16), (0, 6), (62, 14), (205, 24)]),
    "city_bus_mirror": ("City bus mirror", "Large mirror with a wide-angle pane below, on a bent arm; mirror it for the right side", G.mirror, UP, BACK, False, BOTH, [(24, 10), (-140, 12), (0, 4), (90, 10)]),
    "city_bus_seat_pair": ("City bus double seat", "Two moulded shells with cloth cushions on a steel frame, with a yellow handle on the backrest", K.seat_pair, UP, AHEAD, False, K.seat_places(), [(34, 14), (205, 14), (0, 6), (90, 8)]),
    "city_bus_dashboard": ("City bus dashboard", "Desk of the driver with dials, switches, door buttons, radio, microphone, parking brake, and pedals", K.dashboard, UP, BACK, False, BUS, [(22, 20), (0, 10), (-34, 26), (200, 30)]),
    "city_bus_handrails": ("City bus handrails", "Yellow posts and rails with hanging straps, panels at the doors, and the pane behind the driver", K.handrails, UP, AHEAD, False, BUS, [(40, 14), (-135, 14), (0, 8), (90, 6)]),
    "intercity_bus_body": ("Intercity bus body", "Bare body of a coach with high floor, steps, luggage hold, lining, and roof hatches, without doors, flaps, seats, and opening windows", N.body, UP, AHEAD, False, COACH, [(38, 12), (-142, 14), (90, 4), (30, 34)]),
    "intercity_bus_chassis": ("Intercity bus chassis", "Frame, axles on air springs with disc brakes, engine, gearbox, radiator, tanks, exhaust, and the shaft of the steering", N.chassis_, UP, AHEAD, False, COACH, [(44, 30), (-135, 24), (90, 10), (0, 18)]),
    "intercity_bus_door": ("Intercity bus door", "Two tall glazed leaves that turn on posts, with rubber where they meet and a yellow handle on each", N.door_entry, UP, OUT, False, COACH, DOOR),
    "intercity_bus_luggage_door": ("Intercity bus luggage door", "Flap of the luggage hold with sunk latch, hinges, and gas struts; eight of them fit, mirrored on the right side", N.flap_, UP, OUT, False, N.flap_places(), DOOR),
    "intercity_bus_windscreen": ("Intercity bus windscreen", "Tall laminated glass around both corners, with printed edge, shaded band, and two long wipers", N.windscreen_, UP, AHEAD, False, COACH, [(30, 12), (0, 5), (62, 10), (205, 14)]),
    "intercity_bus_sign": ("Intercity bus destination sign", "Board with amber lamps behind a dark pane; it reads ANTARKOTA - DESA", N.sign_, UP, AHEAD, False, COACH, [(24, 10), (0, 4), (-30, 14), (200, 14)]),
    "intercity_bus_window": ("Intercity bus side window", "Tinted pane, glued in, with a flap above that tilts inwards; mirror it for the left side", N.window_, UP, RIGHT, False, N.window_places_(), DOOR),
    "intercity_bus_window_driver": ("Intercity bus driver window", "Tinted pane with a small sliding window for the driver", N.window_driver_, UP, RIGHT, False, COACH, DOOR),
    "intercity_bus_window_corner": ("Intercity bus corner window", "Tinted pane that bends around the rear corner; mirror it for the right side", N.window_corner_, UP, OUT, False, SIDES, [(28, 10), (205, 10), (0, 4), (-40, 12)]),
    "intercity_bus_window_rear": ("Intercity bus rear window", "Curved tinted pane with a printed edge", N.window_rear_, UP, BACK, False, COACH, DOOR),
    "intercity_bus_engine_door": ("Intercity bus engine door", "Rear lid with two fields of slats, latch, hinges, and gas struts", N.engine_door_, UP, BACK, False, COACH, DOOR),
    "intercity_bus_headlight": ("Intercity bus headlight", "Two square reflectors and an indicator behind one clear lens; mirror it for the right side", N.headlight_, UP, AHEAD, False, SIDES, [(24, 12), (0, 4), (60, 14), (208, 18)]),
    "intercity_bus_tail_light": ("Intercity bus tail light", "Two brake lights and an indicator on a dark base; mirror it for the right side", N.tail_light_, UP, (-.8, .6, 0), False, SIDES, [(30, 10), (0, 4), (-50, 10), (160, 12)]),
    "intercity_bus_bumper_front": ("Intercity bus front bumper", "Moulded bumper around both corners, with the number plate", N.bumper_front_, UP, AHEAD, False, COACH, [(28, 16), (0, 6), (62, 14), (205, 24)]),
    "intercity_bus_bumper_rear": ("Intercity bus rear bumper", "Moulded bumper around both corners, with the number plate", N.bumper_rear_, UP, BACK, False, COACH, [(28, 16), (0, 6), (62, 14), (205, 24)]),
    "intercity_bus_mirror": ("Intercity bus mirror", "Large mirror with a wide-angle pane below, on a bent arm; mirror it for the right side", N.mirror_, UP, BACK, False, SIDES, [(24, 10), (-140, 12), (0, 4), (90, 10)]),
    "intercity_bus_seat_pair": ("Intercity bus double seat", "Two reclining seats with headrests, armrests, belts, nets, and foot rests for the row behind", N.seat_pair, UP, AHEAD, False, N.seat_places(), [(34, 14), (205, 14), (0, 6), (90, 8)]),
    "intercity_bus_dashboard": ("Intercity bus dashboard", "Desk of the driver with dials, switches, door buttons, radio, microphone, parking brake, and pedals", N.dashboard_, UP, BACK, False, COACH, [(22, 20), (0, 10), (-34, 26), (200, 30)]),
    "intercity_bus_luggage_rack": ("Intercity bus luggage rack", "Shelf above the seats of one side with a rail, reading lamps, vents, and call buttons, shown lying on its rear edge; mirror it for the right side", N.rack, RIGHT, (0, 0, -1), False, SIDES, [(34, 14), (0, 8), (-32, 20), (205, 24)]),
    "bus_seat_driver": ("Bus driver seat", "High cloth seat with headrest and belt on an air-sprung base with bellows", K.seat_driver, UP, AHEAD, False, [("", np.eye(3), np.zeros(3), "city_bus"), ("", np.eye(3), np.array((0, 0, N.LIFT)), "intercity_bus")], [(34, 14), (205, 14), (0, 6), (90, 8)]),
    "bus_steering_wheel": ("Bus steering wheel", "Large four-spoke wheel that turns, on its column with stalks and ignition lock", K.steering_wheel, UP, BACK, False, [("", np.eye(3), np.zeros(3), "city_bus"), ("", np.eye(3), np.array((0, 0, N.LIFT)), "intercity_bus")], [(26, 30), (90, 8), (0, 44), (205, 20)]),
    "bus_air_conditioner": ("Bus air conditioner", "Roof unit with a moulded cover, two fans under grids, and slats along its sides", K.air_conditioner, UP, AHEAD, False, [*BUS, ("", np.eye(3), np.array((0, 0, .45)), "intercity_bus")], [(34, 24), (-140, 20), (90, 8), (0, 60)]),
    "bus_tyre": ("Bus tyre", "Tubeless tyre, 275/70 R22.5, invented make", W.bus_tyre, UP, OUT, False, FRONT, WHEEL),
}
def make(name): spares.make(name, CARPARTS)
