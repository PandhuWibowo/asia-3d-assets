"""AEON Mall BSD City from the inside, one asset per floor. The layout is traced from the floor maps in AEON's 2015 press
release and turned to match the OpenStreetMap outline, so every floor fits inside landmarks/aeon_mall_bsd.
Run one floor with FLOOR=gf, 1f, 2f, or 3f."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from mall import *; from plans import PLANS
P = PLANS["aeon"]; TURN = 11.3  # degrees between the building and east
STOREY = dict(gf=(0, 5.6), **{"1f": (5.6, 5.3), "2f": (10.9, 5.3), "3f": (16.2, 7.8)})  # floor level and height, estimated
# Picture coordinates of each floor map to metres in the frame of the building.
MAPS = {"gf": lambda x, y: (67 + (x - 727) / 3.22, -27.8 - (y - 513) / 3.72), "1f": lambda x, y: ((x - 116) / 3.594 - 145, 89 - (y - 95) / 3.674), "2f": lambda x, y: ((x - 30) / 3.814 - 145, 89 - (y - 58) / 3.899), "3f": lambda x, y: ((x - 62) / 3.684 - 145, 89 - (y - 66) / 3.787)}
def T(floor, text): return [MAPS[floor](*map(float, p.split(","))) for p in text.split()]
SHELL = [(x + dx, y + dy) for (x, y), (dx, dy) in zip(T("1f", "116,749 443,749 443,685 880,685 1162,405 1162,95 897,95 897,290 728,452 443,452 443,420 116,420"), ((1, 1), (-1, 1), (0, .5), (0, .5), (-1, .5), (-1, -1), (1, -1), (1, -.5), (0, -.5), (0, -.5), (0, -.5), (1, -.5)))]
ATRIUM = [(66.2 + 12.1 * math.cos(t), -27.8 + 12.1 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
WEST = [(-43.7, -43), (-28.7, -43), (-27, -31), (-31.3, -31), (-31.3, -26.9), (-41.1, -26.9), (-41.1, -31), (-44.6, -31)]; LONG = [T("1f", "577,567 663,567 663,538 577,538"), T("1f", "679,567 765,567 765,538 679,538")]
DIAG = [T("1f", "936,462 966,486 995,452 966,426"), T("1f", "1006,404 1026,416 1062,368 1032,360")]; EAST = [(112.9, 27.2), (121, 27.2), (125.4, 43.5), (112.9, 43.5), (112.9, 40.3), (109, 40.3), (109, 30.5), (112.9, 30.5)]; STORE = [(-83.9, -50.9), (-80.1, -50.9), (-80.1, -41.1), (-83.9, -41.1)]
ARC = (73.7, -34.8), math.radians(41)  # escalators of the Main Atrium: centre and direction
GAPS = [(-41.1, -28.9), (-31.3, -28.9), (111, 40.3), (111, 30.5), (-82, -50.9), (-82, -41.1)] + [(ARC[0][0] + s * 6.3 * math.cos(ARC[1]), ARC[0][1] + s * 6.3 * math.sin(ARC[1])) for s in (-1, 1)]
VOIDS = {"gf": [], "1f": [ATRIUM, WEST, *LONG, *DIAG, EAST], "2f": [ATRIUM, WEST, *LONG, *DIAG, EAST, STORE], "3f": [ATRIUM, WEST, DIAG[0], T("3f", "985,392 1012,398 1042,345 1015,330"), T("3f", "245,590 275,597 310,592 310,518 262,516 240,545")]}
# Doors in the outer walls: position in the frame of the building and the way out.
DOORS = {"gf": [(-28, -71.2, 0), (99.6, -40, 45), (50, 14.6, 225), (12.4, -8.7, 180), (72.8, 43, -90)], "1f": [], "2f": [], "3f": []}
BRANDS = """Lumira Senja Kaori Batavia Ombak Teduh Arunika Nusa Kinari Selasar Rona Tenun Langit Kelana Pesona Mirai Sora Hana Yuki Koi Marlo Vela Orbit Pixel Nada Ruang Akar Daun Biru Jingga Kopi_Lima Roti_Pagi Susu_Kita Teh_Senja Dapur_Ibu Warung_Raya Bakmi_Jaya Sate_Malam Lentera Gema Tapak Sepatu_Kota Kaca_Mata Permata Cahaya Wangi Cantika Bunga Awan Mentari Bintang Layang Kancil Ceria Bocah Mainan Pustaka Halaman Kertas Gadget_ku Sinyal Dering Raket Gowes Lari Puncak Rimba Samudra Koral Pasir Senandung Merapi Toba Bromo Rinjani Halmahera Banda Sumba Flores Alor Kei Natuna Belitung Derawan""".split()
TINTS = ["black", "white", "red", "navy", "teal", "beige", "slat", "green", "magenta", "yellow", "panel_brown", "purple", "blue", "grey", "orange"]
def shops(m, kinds):
    """Rows of (width, kind, name, colour, lettering) with invented names; '*' after a kind leaves the front open, and a number after ':' is its share."""
    out = []
    for k in kinds.split():
        k, _, share = k.partition(":"); tint = m.any(TINTS); m.count += 1; out.append((float(share or 1), k.rstrip("*"), BRANDS[(m.count * 7 + m.shift) % len(BRANDS)].replace("_", " ").upper(), tint, "black" if tint in ("white", "beige", "yellow", "slat", "grey") else "sign_white", dict(open_front=k.endswith("*"))))
    return out
def row(m, front, back, kinds, **k): m.row(T(m.floor, front), T(m.floor, back), shops(m, kinds) if isinstance(kinds, str) else kinds, **k)

def frame(m, floor_mat):
    """Slab, outer walls, columns, balconies, and ceiling with its lights."""
    holes = VOIDS[m.floor]; H = m.high; up = {"gf": "1f", "1f": "2f", "2f": "3f"}.get(m.floor)
    with m.group("floor"):
        m.slab(floor_mat, SHELL, holes); holes and m.slab("concrete", SHELL, holes, z=-.5, down=True); m.rings("concrete", [[(*p, z) for p in SHELL] for z in (-.5, 0)], top=False)
    with m.group("walls"): 
        for p, q in edges(SHELL):
            a, c = Vector(p), Vector(q); d = (c - a).normalized(); cut = sorted((Vector((x, y)) - a).dot(d) for x, y, _ in DOORS[m.floor] if abs((Vector((x, y)) - a).cross(d)) < 1.5 and 0 < (Vector((x, y)) - a).dot(d) < (c - a).length); at = [0] + [t + s for t in cut for s in (-4, 4)] + [(c - a).length]
            for u, v in zip(at[::2], at[1::2]): m.bar("wall_white", a + d * u, a + d * v, .3, 0, STOREY[m.floor][1] - .55)
    for x, y, t in DOORS[m.floor]:
        with m.group("doors"): guard(m, x, y, t)
    for h in holes: m.balcony(h, h is not STORE, GAPS)
    if holes:  # Landings that carry both ends of the escalators across the round opening
        with m.group("floor"), m.at(*ARC[0], 0, 41): [m.box("white", *sorted((s * 4.9, s * 6.9)), -1.95, 1.95, -.5, .01, bottom=True) for s in (-1, 1)]
        for s in (-1, 1):
            with m.group("balconies"), m.at(*ARC[0], 0, 41): [(m.face("glass_clear", (s * 4.9, w, .02), (s * 6.4, w, .02), (s * 6.4, w, 1.35), (s * 4.9, w, 1.35)), m.box("rubber", *sorted((s * 4.9, s * 6.4)), w - .03, w + .03, 1.35, 1.4)) for w in (-1.92, 1.92)]
    with m.group("ceiling"):
        if up:
            m.slab("ceiling_white", SHELL, VOIDS[up], z=H, down=True)
            for q in VOIDS[up]:
                if m.level < 2: m.path("led_white", offset(q if q is not ATRIUM else ATRIUM, 1.6), .16, H - .05, H - .01, True)
            for x in np.arange(-143, 145, m.pick(3.2, 6.4, 900)):
                for y in np.arange(-88, 88, m.pick(3.2, 6.4, 900)):
                    if inside(SHELL, x, y, 1) and not any(inside(q, x, y) for q in VOIDS[up]): m.face("led_white", (x - .14, y - .14, H - .012), (x - .14, y + .14, H - .012), (x + .14, y + .14, H - .012), (x + .14, y - .14, H - .012))
    if not up:  # Roof, and high windows that let daylight into the food hall
        with m.group("ceiling"): m.slab("ceiling_white", SHELL, z=7.75, down=True); m.slab("roof_slab", SHELL, z=7.8)
        with m.group("walls"):
            for p, q in edges(SHELL, 30):
                a, c = Vector(p), Vector(q); d = (c - a).normalized(); w = Vector((-d.y, d.x)) * .2; k = int((c - a).length / 3)
                for i in range(k): m.bar("stage_white", a + d * (i * 3 + .3) + w, a + d * (i * 3 + 2.9) + w, .06, 5.3, 6.9)
    with m.group("columns"):
        for t in np.linspace(0, 2 * math.pi, 12, endpoint=False) + .13: m.pillar(66.2 + 13.6 * math.cos(t), -27.8 + 13.6 * math.sin(t), H if up else STOREY["3f"][1] - 1, .7)
def moving_stairs(m):
    """Escalators from this floor to the next: West Atrium, Main Atrium, and East Atrium."""
    rise = STOREY[m.floor][1]; x, y = -36.2, -28.9; [m.escalator(x, y + s, 180 * k, rise, 9.6) for s, k in ((.9, 0), (-.9, 1))]
    (x, y), a = ARC; [m.escalator(x - s * math.sin(a), y + s * math.cos(a), 41 + 180 * k, rise, 9.8) for s, k in ((.9, 0), (-.9, 1))]
    if m.floor != "2f": x, y = 111, 35.4; [m.escalator(x + s, y, 90 + 180 * k, rise, 9.6) for s, k in ((.9, 0), (-.9, 1))]
SLANT = {"se": ((67.6, -71.6), (.717, .697), (-.697, .717), 225), "nw": ((25.3, -8.2), (.73, .683), (.683, -.73), 43)}
def slanted(wall, along, inset):
    """Point and turn for something with its back to one of the two slanted outer walls."""
    (x, y), (ux, uy), (nx, ny), turn = SLANT[wall]; return x + ux * along + nx * inset, y + uy * along + ny * inset, turn
def corridor(m, spots_):
    """Benches, plants, bins, and directories along the walkways. spots_: 'kind x,y turn' separated by ';' in map coordinates."""
    with m.group("furniture"):
        for s in spots_.split(";"):
            kind, at, *t = s.split()
            if at[:2] in SLANT: x, y, t = slanted(at[:2], float(at[2:]), 2.8 if kind == "lift" else 6.5)
            else: (x, y), t = MAPS[m.floor](*map(float, at.split(","))), float(t[0]) if t else 0
            dict(bench=lambda: m.bench(x, y, t), plant=lambda: m.planter(x, y, .5, 2), bin=lambda: m.bin(x, y), map=lambda: m.totem(x, y, t, m.floor.upper()), tree=lambda: m.tree(x, y, 3.6), atm=lambda: m.atm(x, y, t, m.any(["blue", "yellow", "teal", "red"])), stair=lambda: m.stair(x, y, t, STOREY[m.floor][1]), lift=lambda: m.lift(x, y, t, m.high), kiosk=lambda: kiosk(m, x, y, t), desk=lambda: desk(m, x, y, t), guard=lambda: guard(m, x, y, t))[kind]()
def backrooms(m, plan, share, turn=0):
    """Staff rooms and stores behind the shops: doors, racks, cartons, and pipes under the ceiling. plan: x0,y0 x1,y1 in map coordinates."""
    (x0, y1), (x1, y0) = T(m.floor, plan); total = sum(share); u = x0
    with m.group("services"):
        m.slab("concrete", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z=.014); m.bar("wall_white", (x0, y1), (x1, y1), .15, 0, m.high); m.bar("wall_white", (x0, y0), (x1, y0), .15, 0, m.high); m.bar("wall_white", (x1, y0), (x1, y1), .15, 0, m.high)
        for i, s in enumerate(share):
            v = u + (x1 - x0) * s / total; m.bar("wall_white", (u, y0), (u, y1), .15, 0, m.high); c = (u + v) / 2; m.box("grey", c - .5, c + .5, y1 - .12, y1 + .1, 0, 2.2); long = v - u - 1
            if i % 3 == 0: [m.shelf(c, y, 0, long, 2.4, .5, "steel", ["beige", "brown", "slat", "white"], 3, .6, both=True) for y in np.arange(y0 + 1.4, y1 - 2, 2.6)]
            elif i % 3 == 1: m.level < 2 and [m.cube(m.any(["beige", "slat", "brown"]), x + m.rng.uniform(-.2, .2), y + m.rng.uniform(-.2, .2), 0, .9, .8, m.rng.uniform(.5, 1.9)) for x in np.arange(u + 1, v - .6, 1.5) for y in np.arange(y0 + 1, y1 - 2.4, 1.6)]
            else: [m.table(x, (y0 + y1) / 2, 1.4, .7, top="slat") or m.chair(x, (y0 + y1) / 2 - .7, 180, "blue") for x in np.arange(u + 1.4, v - 1, 2.2)]; m.box("grey", u + .3, v - .3, y0 + .15, y0 + .6, 0, 1.9)
            m.level < 2 and m.box("steel", u + .2, v - .2, (y0 + y1) / 2 - .3, (y0 + y1) / 2 + .3, m.high - .7, m.high - .25, bottom=True); u = v
def kiosk(m, x, y, turn):
    with m.at(x, y, 0, turn):
        c = m.any(TINTS); [m.counter(0, s * 1.2, 90 + 90 * s, 3.2, c, "slat", s > 0) for s in (-1, 1)]; m.case(-1.9, 0, 90, 1.8, ("orange", "pink", "yellow", "brown")); m.shelf(0, 0, 0, 1.6, 1.5, .3, "white", GOODS, 3, .25, both=True); m.box(c, -2.2, 2.2, -1.6, -1.45, 2.3, 2.75, bottom=True); [m.cube("black", sx * 2.1, -1.5, 0, .08, .08, 2.3) for sx in (-1, 1)]; m.count += 1; m.words("sign_white" if c not in ("white", "beige", "yellow", "slat", "grey") else "black", BRANDS[m.count * 11 % len(BRANDS)].replace("_", " ").upper(), (0, -1.63, 2.42), .24)
def desk(m, x, y, turn):
    """Information counter with wheelchairs."""
    with m.at(x, y, 0, turn):
        m.lathe("slat", [(1.9, 0), (1.9, 1.02)], 0, 0, m.pick(28, 12, 6), top=False); m.lathe("white", [(1.55, 1.02), (2.0, 1.02), (2.0, 1.08), (1.55, 1.08)], 0, 0, m.pick(28, 12, 6), top=False); m.lathe("magenta", [(1.93, .3), (1.93, .42)], 0, 0, m.pick(28, 12, 6), top=False); m.tube("panel_brown", 0, 0, 0, 3.4, .3, 12); m.lathe("led_white", [(1.7, 3.3), (1.7, 3.5)], 0, 0, m.pick(28, 12, 6)); m.words("magenta", "INFORMATION", (0, -1.75, 3.55), .42)
        for i in range(3):
            with m.at(2.9 + i * .8, .3, 0, 0): m.chair(0, 0, 0, "blue", "steel"); m.level == 0 and [m.lathe("rubber", [(.3, -.02), (.3, .02)], 0, 0, 5) for _ in ()]; m.level == 0 and [m.rod("rubber", (s * .27, .05 + .3 * math.cos(a), .32 + .3 * math.sin(a)), (s * .27, .05 + .3 * math.cos(a + .63), .32 + .3 * math.sin(a + .63)), .02, 3) for s in (-1, 1) for a in np.arange(0, 6.28, .63)]
def guard(m, x, y, turn):
    """Entrance: glass doors, metal-detector gates, and a bag table."""
    with m.at(x, y, 0, turn):
        m.box("black", -4, 4, -.1, .1, 2.6, 3); [m.box("black", u - .05, u + .05, -.08, .08, 0, 2.6) for u in (-4, -2, 0, 2, 4)]; [m.box("glass_clear", u + .05, u + 1.95, -.02, .02, .02, 2.6) for u in (-4, 2)]
        for u in (-1, 1): m.box("grey", u - .55, u - .4, 1.8, 2.3, 0, 2.1); m.box("grey", u + .4, u + .55, 1.8, 2.3, 0, 2.1); m.box("grey", u - .55, u + .55, 1.8, 2.3, 2.1, 2.3)
        m.table(2.6, 2.1, 1.4, .7); m.level < 2 and m.box("rubber", -2.6, 2.6, .5, 1.6, 0, .02)

# ---- Ground floor
def supermarket(m):
    """AEON supermarket: wood portal, fruit islands, aisles, chillers, deli counters, bakery, checkouts, and the drugstore."""
    x0, x1, y0, y1 = -143, -56, -87, -1
    with m.group("floor"): m.slab("floor_white", [(x0, y0), (x1 + 6, y0), (x1 + 6, y1), (x0, y1)], z=.012)
    with m.group("store_front"):
        for y, w in ((-34, 15), (-68, 9)):
            for s in (-1, 1): m.box("slat", x1 + 4, x1 + 6, y + s * w / 2 - .7, y + s * w / 2 + .7, 0, m.high)
            m.box("slat", x1 + 4, x1 + 6, y - w / 2 + .7, y + w / 2 - .7, 3.3, m.high, bottom=True); m.words("led_cyan" if y > -40 else "led_white", "SUPERMARKET", (x1 + 6.1, y, 3.6), .8 if w > 10 else .6, 90)
        for a, c in ((-87, -73.2), (-62.8, -42.2), (-25.8, -8)): m.bar("wall_white", (x1 + 5, a), (x1 + 5, c), .3, 0, m.high); m.bar("magenta", (x1 + 5, a), (x1 + 5, c), .4, 3.2, 3.6)
        m.words("magenta", "ÆON", (x1 + 5.3, -52, 1.4), 1.6, 90)
    with m.group("stock"):
        food = [["red", "orange", "yellow", "white"], ["green", "white", "teal", "yellow"], ["blue", "white", "red"], ["brown", "beige", "orange"], ["pink", "purple", "white", "magenta"], ["yellow", "red", "green", "blue"]]
        for j, y in enumerate((-76, -62, -48.5)):
            for i in range(15): m.shelf(x0 + 16 + i * 3.9, y, 90, 10.5, 1.9, .5, "white", food[(i + j) % 6], 5, .36, both=True); m.level < 2 and (m.cube("white", x0 + 16 + i * 3.9 + 1.95, y - 5, 2.6, 1.6, .06, .4), m.cube("magenta", x0 + 16 + i * 3.9 + 1.95, y - 5.02, 2.85, 1.6, .06, .15))
        fruit = [["orange"], ["red"], ["green"], ["yellow"], ["purple"], ["green", "red"], ["orange", "yellow"]]
        for i in range(7):
            for j in range(3):
                x, y = x0 + 20 + i * 6.2, -36 + j * 4.6; m.rects("slat", [(x - 1.7, x + 1.7, y - 1, y + 1, 0), (x - 1.8, x + 1.8, y - 1.1, y + 1.1, .75)]); c = fruit[(i * 3 + j) % 7]
                if m.level < 2:
                    for u in range(m.pick(9, 4)):
                        for v in range(m.pick(5, 2)): p = (x - 1.5 + u * 3 / m.pick(8, 3), y - .8 + v * 1.6 / m.pick(4, 1)); z = .75 + .12 * (2 - abs(v - 2)) if m.level == 0 else .75; k = m.pick(.17, .35); m.lathe(m.any(c), [(k * .7, z), (k, z + k * .7), (k * .3, z + k * 1.5)], *p, 5)
                    m.cube("black", x, y, 1.9, 1.2, .04, .4); m.words("sign_white", "BUAH" if j else "SAYUR", (x, y - .04, 2.0), .22, depth=.02)
        # Chillers along the back and the west wall
        for i in range(11): m.shelf(x0 + 1.2, -80 + i * 6.2, 90, 5.8, 2.2, .8, "steel", ["white", "red", "pink", "teal", "yellow"], 5, .3); m.level < 2 and m.box("led_white", x0 + 1.6, x0 + 1.75, -82.8 + i * 6.2, -77.2 + i * 6.2, 2.22, 2.28)
        for i in range(8):
            x = x0 + 14 + i * 6.4
            with m.at(x, -85.6, 0, 180): m.box("white", -3, 3, -.6, .6, 0, .85); m.box("glass_clear", -3, 3, -.6, 0, .85, 1.3); [m.level < 2 and m.cube(m.any(["red", "pink", "white", "orange", "grey"]), -2.7 + k * m.pick(.42, 1.2), -.15, .85, m.pick(.34, .9), .6, .09) for k in range(m.pick(14, 5))]
        # Checkouts
        for i in range(14):
            y = -83 + i * 3.1
            if -73 < y < -63: continue
            m.cube("white", x1 - 1, y, 0, 3.4, .75, .85); m.cube("rubber", x1 - 1.4, y, .85, 2, .55, .02); m.level < 2 and (m.cube("screen", x1 + .5, y + .2, .95, .08, .36, .28), m.cube("magenta", x1 + .6, y, 2.1, .5, .5, .5), m.cube("steel", x1 + .6, y + .32, 0, .05, .05, 2.1), m.words("sign_white", str(i + 1), (x1 + .87, y, 2.18), .3, 90, .02))
        # Trolleys
        for i in range(m.pick(16, 6, 0)): x = x1 + 2.6; y = -58 + i * m.pick(.42, 1.1); m.cube("steel", x, y, .45, .55, .8, .45); m.cube("magenta", x, y - .42, .92, .55, .04, .05)
    with m.group("stalls"):
        for i, (n, c) in enumerate((("SUSHI & BENTO", "slat"), ("WARUNG BUNGKUS", "slat"), ("ROTI", "slat"), ("GRILL", "slat"), ("SALAD BAR", "slat"), ("JUICE", "slat"))):
            x = x0 + 14 + i * 12.2; m.stall(x, -7.5, 0, 10.5, n, c, "black", 4.6, True, 3.2)
            for k in range(3): m.cube("steel", x - 3 + k * 3, -10.6, 0, 2.2, 1.1, .85); m.level < 2 and [m.cube(m.any(["orange", "green", "red", "white", "brown", "yellow"]), x - 3 + k * 3 - .8 + u * .4, -10.8 + v * .4, .85, .3, .3, .08) for u in range(m.pick(5, 2)) for v in range(m.pick(2, 1))]
            if m.level < 2:
                for k in range(5): m.tube("steel", x - 4.4 + k * 2.2, -12.6, 0, 1, .035, 6); m.tube("steel", x - 4.4 + k * 2.2, -12.6, 0, .03, .18, 8)
                m.bar("magenta", (x - 4.4, -12.6), (x + 4.4, -12.6), .02, .88, .95)
        for x in range(6): m.dining(x0 + 14 + x * 4, -17.2, 0, 4, "slat", "white")
    with m.group("columns"): [m.pillar(x, y, m.high, .8, "white", False) for x in np.arange(x0 + 9.9, x1, 11.7) for y in (-82, -69, -55.2, -41.8, -20, -13.6)]
def food_culture(m):
    """Food Culture: 1,200 seats among 21 stalls, paper-lantern columns, a cherry tree, bamboo, and rocks."""
    x0, x1, y0, y1 = 73, 144.6, 46.5, 87.5; H = m.high; zen = [("RAMEN", "red"), ("TEMPURA", "slat"), ("BAKSO", "yellow"), ("SOTO", "green"), ("SATE", "black"), ("UDON", "navy"), ("TEPPAN", "red"), ("NASI UDUK", "teal"), ("BEBEK", "orange"), ("GYOZA", "black"), ("KARI", "yellow"), ("MARTABAK", "red"), ("DIM SUM", "red"), ("PEMPEK", "navy"), ("ES CAMPUR", "pink"), ("GUDEG", "brown"), ("OKONOMI", "purple"), ("MIE AYAM", "green"), ("RAWON", "black"), ("DONBURI", "slat"), ("KOPI TARIK", "brown")]
    with m.group("floor"): m.slab("floor_dark", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z=.012)
    k = 0
    def stall(x, y, t, w=6, d=3): nonlocal k; n, c = zen[k % 21]; k += 1; m.stall(x, y, t, w, n, c, "black" if c in ("yellow", "slat", "pink") else "sign_white", d, True, 2.9)
    [stall(x0 + 5 + i * 6.7, y1 - 3.6, 0) for i in range(10)]; [stall(x1 - 3.6, y0 + 5 + i * 6.6, -90) for i in range(5)]; [stall(x, 67.4, t, 6) for x in (91, 107.5, 124) for t in (0, 180)]
    with m.group("furniture"):
        for x in np.arange(x0 + 3.2, x1 - 7, 2.75):
            for y in np.arange(y0 + 3.6, y1 - 6, 2.15):
                if any(abs(x - c) < 4.6 and abs(y - 67.4) < 4.6 for c in (91, 107.5, 124)) or min(math.hypot(x - a, y - c) for a, c in ((99.3, 58), (115.7, 58), (82, 74), (132, 74))) < 2.4 or abs(y - 55.6) < .4: continue
                m.dining(x, y, 0, 4, "slat", m.any(["black", "slat_dark", "red"]), 1.25)
        for x, y in ((99.3, 58), (115.7, 58), (132, 74)):
            m.lathe("stone_slate", [(1.5, 0), (1.5, .5)], x, y, m.pick(20, 10, 6)); m.lathe("paper", [(1.05, .5), (1.05, H - .2)], x, y, m.pick(20, 10, 6)); m.level == 0 and [m.lathe("slat_dark", [(1.08, z), (1.08, z + .07)], x, y, 20) for z in np.arange(.6, H - .2, .42)]
            m.level < 2 and [m.words("black", "FOOD", (x + 1.12 * math.sin(math.radians(t)), y - 1.12 * math.cos(math.radians(t)), 2.5), .42, t, .03) or m.words("black", "CULTURE", (x + 1.12 * math.sin(math.radians(t)), y - 1.12 * math.cos(math.radians(t)), 1.95), .3, t, .03) for t in (0, 180)]
        m.lathe("soil", [(1.9, 0), (1.9, .4)], 82, 74, m.pick(18, 9, 6)); m.tree(82, 74, 4.2, "blossom", False); [m.lathe("stone_slate", [(r, .3), (r * .8, .3 + r * .6), (r * .2, .3 + r)], 82 + 1.2 * math.cos(a), 74 + 1.2 * math.sin(a), 6, False) for a, r in ((.4, .5), (2.2, .35), (4, .6), (5.1, .3))]
        for i in range(m.pick(46, 18, 0)): x = x0 + 1 + m.rng.uniform(0, 9); y = y0 + 1 + m.rng.uniform(-.4, .4); m.tube("green", x, y, 0, m.rng.uniform(2.6, 4), .045, 5)
        for x in np.arange(x0 + 14, x1 - 8, 9): m.slats(x, y0 + .8, 0, 5, 0, 2.4, "blossom" if int(x) % 2 else "slat", .2)
        # Timber gate on the East Atrium side
        for s in (-1, 1): m.box("slat", 104 + s * 5 - .4, 104 + s * 5 + .4, y0 - .4, y0 + .4, 0, 4)
        m.box("slat", 98, 110, y0 - .5, y0 + .5, 3.4, 4.2, bottom=True); m.words("black", "FOOD CULTURE", (104, y0 - .56, 3.58), .75); [m.lantern(104 + u, y0 - .8, 2.5, .32, .6, "red", .5) for u in (-3.6, -1.2, 1.2, 3.6)]
    with m.group("ceiling"): [m.cube("slat_dark", x, (y0 + y1) / 2, H - .35, .12, y1 - y0, .28) for x in np.arange(x0 + 1, x1, m.pick(1.4, 3, 9))]
    with m.group("furniture"): [m.lantern(x, y, 3.1, .4, .6, m.any(["red", "paper"]), .7) for x in np.arange(x0 + 6, x1 - 8, 5.5) for y in (52, 61, 73, 79)]
def ground(m):
    frame(m, "floor_cream"); moving_stairs(m); supermarket(m); food_culture(m)
    row(m, "363,497 425,497 447,527 543,527", "363,470 425,470 447,480 543,480", "cafe* beauty tech fashion gems"); row(m, "543,436 366,436", "543,480 366,470", "cafe:1.4 food:1.4 cafe food:1.2", back_wall=False)
    row(m, "560,527 640,527 675,513 694,482", "560,480 620,478 640,465 664,432", "bags beauty shoes fashion gems"); row(m, "593,436 560,436", "593,474 560,474", "cafe")
    row(m, "682,398 740,345 775,304 787,286", "640,372 696,318 733,270 748,262", "food food food:1.2 cafe:.8"); row(m, "704,430 703,416 716,398 765,355 785,358", "738,442 742,428 756,412 782,390 804,378", "food food:1.2 food"); row(m, "742,456 775,452 820,425 826,402", "738,442 756,412 782,390 804,378", "food cafe food", back_wall=False)
    row(m, "793,252 785,310 772,336", "820,252 820,310 820,345", "food cafe"); row(m, "880,362 878,340 856,300 850,252", "832,366 822,342 820,310 820,252", "food food cafe", back_wall=False); row(m, "922,352 934,300 938,240", "990,352 990,300 990,240", "food:1.3 food")
    row(m, "868,418 920,381 980,380", "896,447 945,408 984,405", "sport fashion shoes"); row(m, "790,485 815,455 852,430", "832,540 858,510 893,470", "sport bikes shoes"); row(m, "690,582 725,582 775,560 798,546", "690,634 738,634 790,585 822,556", "sport:1.2 bikes sport")
    row(m, "447,557 540,557 625,557", "447,604 540,604 625,604", "bags tech beauty market gems bank"); row(m, "637,557 660,562 686,578", "637,604 660,604 686,604", "tech shoes"); row(m, "366,566 440,566", "366,604 440,604", "cafe* beauty market salon")
    backrooms(m, "520,622 660,674", (3, 2, 3, 2, 3)); x, y = MAPS["gf"](468, 644); m.toilets(x, y, 0, 13, 8); m.toilets(*slanted("se", 80, 6.5), 9, 6)
    corridor(m, "kiosk 460,542;kiosk 520,542;kiosk 577,542;kiosk 620,542;atm 372,625;atm 376,625;atm 380,625;atm 384,625;atm 388,625;bench 490,542 90;bench 548,542 90;bench 598,542 90;map 650,542 90;map 770,470 -45;lift 396,640;lift 406,640;stair se87;stair 440,664 90;stair 700,664 90;stair 730,664 90;desk 700,545 0;plant 660,540;plant 755,490;plant 700,490;tree 716,525;tree 738,525;tree 727,508;bench 727,531;bench 712,512 90;bench 742,512 90;bin 505,535;bin 590,535;bin 760,480;bench 850,390 45;bench 900,300 90;plant 890,370;plant 905,250;map 900,265 0")
    with m.group("furniture"):  # Event floor of the Main Atrium: rays of white and wood, scattered white tiles, and a small stage
        m.lathe("floor_dark", [(12, .012)], 66.2, -27.8, m.pick(40, 20, 10))
        for t in np.linspace(0, 2 * math.pi, 16, endpoint=False):
            d = Vector((math.cos(t), math.sin(t))); n = Vector((-d.y, d.x)); c = Vector((66.2, -27.8)); m.face("floor_wood" if round(t / (math.pi / 8)) % 2 else "sign_white", *[(*(c + d * r + n * w), .02) for r, w in ((4, -.12), (11.8, -.3), (11.8, .3), (4, .12))])
        if m.level == 0:
            for _ in range(90): r, t = m.rng.uniform(4.5, 11.5), m.rng.uniform(0, 6.28); x, y = 66.2 + r * math.cos(t), -27.8 + r * math.sin(t); m.face("sign_white", (x, y, .026), (x + .3, y, .026), (x + .3, y + .3, .026), (x, y + .3, .026))
        m.lathe("slat", [(3.2, 0), (3.2, .3)], 66.2, -27.8, m.pick(28, 14, 8))

# ---- First floor
def department(m, kinds, title):
    """AEON department store: a racetrack aisle around fashion, beauty counters, and tills."""
    x0, x1, y0, y1 = -143, -56, -87, -1
    with m.group("floor"): m.slab("floor_white", [(x0, y0), (x1 + 6, y0), (x1 + 6, y1), (x0, y1)], [STORE] if m.floor == "2f" else [], z=.012); [m.slab("floor_wood", q, z=.02) for q in ([(x0 + 12, y0 + 14), (x1 - 4, y0 + 14), (x1 - 4, y0 + 17), (x0 + 12, y0 + 17)], [(x0 + 12, y1 - 17), (x1 + 6, y1 - 17), (x1 + 6, y1 - 14), (x0 + 12, y1 - 14)], [(x0 + 12, y0 + 17), (x0 + 15, y0 + 17), (x0 + 15, y1 - 17), (x0 + 12, y1 - 17)], [(x1 - 7, y0 + 17), (x1 - 4, y0 + 17), (x1 - 4, y1 - 17), (x1 - 7, y1 - 17)])]
    with m.group("store_front"):
        for a, c in ((-87, -43), (-24, -8)): m.bar("stone_tan", (x1 + 5, a), (x1 + 5, c), .4, 0, m.high)
        for y in (-43, -36.7, -30.3, -24): m.cube("stone_tan", x1 + 5.4, y, 0, 1.3, 1.3, m.high)
        m.box("magenta", x1 + 4.6, x1 + 7.4, -43.6, -23.4, 3.35, 4.3, bottom=True); m.words("sign_white", "ÆON", (x1 + 7.46, -33.5, 3.45), .85, 90)
    with m.group("stock"):
        for i in range(12): m.shelf(x0 + .9, y0 + 6 + i * 6.6, 90, 6, 2.4, .5, "slat", CLOTH, 5, .34)
        for i in range(12): m.shelf(x0 + 8 + i * 6.6, y0 + .9, 180, 6, 2.4, .5, "slat", CLOTH, 5, .34); m.shelf(x0 + 8 + i * 6.6, y1 - .9, 0, 6, 2.4, .5, "slat", CLOTH, 5, .34)
        gx = np.arange(x0 + 4.5, x1 + 1, 3.1); gy = np.arange(y0 + 4, y1 - 3, 2.45); n = 0
        for i, x in enumerate(gx):
            for j, y in enumerate(gy):
                ring = any(a < x < c and b_ < y < d for a, c, b_, d in ((x0 + 10.5, x1 - 2.5, y0 + 12.8, y0 + 18.2), (x0 + 10.5, x1 + 8, y1 - 18.2, y1 - 12.8), (x0 + 10.6, x0 + 16.4, y0 + 13, y1 - 13), (x1 - 8.4, x1 - 2.6, y0 + 13, y1 - 13)))
                if ring or (-88 < x < -76 and -56 < y < -36): continue
                n += 1; zone = kinds[int((x - x0) / 30) % 3 + 3 * int((y - y0) / 44)]
                if zone == "beauty": m.counter(x, y, 0, 1.9, "white", "white", True) if n % 3 == 0 else m.shelf(x, y, 0, 1.9, 1.4, .35, "white", ["pink", "white", "magenta", "beige"], 4, .2, both=True)
                elif zone == "shoes": m.piles(x, y, 0, 1.6, .8, ["black", "brown", "beige", "red", "white"], "white", .7) if n % 3 else m.bench(x, y, 0, 1.4)
                elif zone == "home": (m.bed(x, y) if n % 4 == 0 else m.piles(x, y, 0, 1.8, 1, ["white", "teal", "beige", "navy"], "slat"))
                elif zone == "toys": m.shelf(x, y, 0, 2, 1.5, .45, m.any(["white", "yellow", "blue"]), GOODS, 3, .34, both=True)
                elif zone == "tech": m.piles(x, y, 0, 1.8, .9, ["black", "grey", "white", "blue"], "white", .9)
                else: m.rack(x, y, 0, 1.8, CLOTH if zone == "fashion" else ["pink", "yellow", "teal", "white", "red", "blue"], 1.35 if zone == "fashion" else 1.1) if n % 4 else m.piles(x, y, 0, 1.7, .9)
        for x, y in ((x0 + 30, y0 + 31), (x0 + 30, y1 - 31), (x1 - 21, y0 + 31)): m.counter(x, y - 1, 0, 4, "slat", "white"); m.counter(x, y + 1, 180, 4, "slat", "white")
        [m.escalator(-82 + s, -46, 90 + 180 * k, STOREY[m.floor][1], 9.6) for s, k in ((.9, 0), (-.9, 1))] if m.floor == "1f" else None; [m.person_dummy(x1 + 2, y, 90) for y in np.arange(-42, -25, 1.5) if abs(y + 33.5) > 4]
    with m.group("signs"):
        for x, w in zip((x0 + 22, x0 + 45, x1 - 16), title): m.box("magenta", x - 3, x + 3, y1 - 22, y1 - 21.9, 3.1, 3.7, bottom=True); m.words("sign_white", w, (x, y1 - 22.06, 3.24), .36, depth=.03)
    with m.group("columns"): [m.pillar(x, y, m.high, .8, "white", False) for x in np.arange(x0 + 9.9, x1, 11.7) for y in (-82, -67.8, -55.2, -41.8, -31.5, -20.6)]
def anchor(m, plan, front, kind, name, tint, colour="sign_white", **k):
    with m.group("walls"): m.path("wall_white", plan, .15, 0, m.high)
    m.unit(plan, front, kind, name, tint, colour, **k)
def first(m):
    frame(m, "floor_cream"); moving_stairs(m); department(m, ["fashion", "fashion", "beauty", "shoes", "fashion", "beauty"], ("LADIES", "MEN", "BEAUTY"))
    row(m, "446,500 541,500", "446,456 541,456", "fashion fashion shoes"); row(m, "541,500 572,523 605,523", "541,456 572,456 605,456", "fashion bags"); row(m, "605,523 735,523", "605,488 735,488", "shoes fashion gems bags"); row(m, "750,523 800,523 822,497", "750,480 772,468 784,452", "fashion shoes")
    row(m, "1013,360 990,395 960,425 934,459", "968,359 944,383 920,406 898,428", "bags gems shoes")
    F = T("1f", "934,240 897,218 897,127 990,127 990,97 1160,97 1160,190 1132,190 1132,264 1108,264 1104,248 1092,240"); anchor(m, F[::-1], [F[0], F[-1]], "fashion", "TOKYO BASIC", "red")
    F = T("1f", "840,480 870,464 905,460 930,461 898,430 966,359 1013,357 1013,262 1003,255 942,255 942,300 852,388 832,364 741,450 768,474 784,456 823,494"); anchor(m, F, T("1f", "1013,357 1013,262"), "fashion", "NORDEN", "white", "red")
    row(m, "1106,270 1095,310 1075,355 1050,405 1034,430", "1160,270 1160,318 1160,362 1160,404 1088,468", "fashion:1.3 sport fashion:1.3"); row(m, "1008,452 988,475 960,508 940,530", "1030,466 1006,496 984,522 966,548", "bags gems optic shoes"); row(m, "938,545 925,575 895,588 856,594", "984,578 958,612 925,646 858,646", "fashion fashion sport")
    row(m, "472,598 505,590 540,582 628,582", "472,626 505,626 540,626 628,626", "optic fashion bags fashion"); row(m, "637,582 825,582 836,592", "637,638 825,638 836,638", "fashion shoes fashion gems fashion bags")
    with m.group("services"):  # AEON Hall: dark timber, slate wall, and rows of chairs
        x, y = MAPS["1f"](520, 632)
        with m.at(x, y - 12.4, 0): m.slab("carpet_red", [(-12, 0), (6, 0), (6, 12), (-12, 12)], z=.02); m.bar("panel_brown", (-12, 0), (-12, 12), .2, 0, m.high); m.bar("panel_brown", (6, 0), (6, 12), .2, 0, m.high); m.bar("panel_brown", (-12, 12), (-1, 12), .2, 0, m.high); m.box("stone_slate", -11.5, 5.5, .1, .3, 0, 4); m.box("slat", -7, 1, .5, 2.6, 0, .4); m.words("sign_white", "AEON HALL", (0, 12.2, 3), .5, 180); [m.chair(-10 + i * .8, 4.4 + j * 1.1, 0, "red", "steel") for i in range(18) for j in range(6)]
    backrooms(m, "448,640 474,682", (1,)); backrooms(m, "588,652 652,682", (2, 2, 3)); backrooms(m, "752,652 850,682", (2, 3, 2, 2)); backrooms(m, "608,454 640,484", (1,)); backrooms(m, "694,454 732,484", (1,))
    x, y = MAPS["1f"](700, 646); m.toilets(x, y - 9, 0, 13, 8); m.toilets(*slanted("se", 60, 6.5), 9, 6)
    corridor(m, "kiosk 565,552;kiosk 785,552;bench 671,552 90;bench 610,532;bench 720,532;plant 570,570;plant 672,536;plant 672,569;map 555,535 0;map 828,555 90;desk 812,556 0;lift 580,640;lift 592,640;lift 640,676;lift se53.5;stair se50.5;stair se67;stair nw40.5;lift nw45;lift nw48.5;lift nw52;stair nw56;stair 1140,235 90;stair 690,672 90;bench 1000,420 -45;bench 980,250;bench 1050,250;plant 1030,335;plant 940,445;plant 1020,350;kiosk 1046,353;bin 660,532;bin 760,532;bin 1000,440;map 1060,250;kiosk 985,428 -45;tree 1022,250;bench 900,585 30")

# ---- Second floor
def second(m):
    frame(m, "floor_cream"); moving_stairs(m); department(m, ["kids", "toys", "home", "kids", "toys", "home"], ("KIDS", "TOYS", "HOME"))
    row(m, "400,488 467,488", "400,442 467,442", "toys kids"); row(m, "467,488 495,490 518,513 550,513", "467,442 495,442 518,442 550,442", "play:2.2 kids"); row(m, "550,513 692,513", "550,476 692,476", "kids toys kids shoes toys"); row(m, "699,513 768,513 799,470", "699,464 732,440 768,424", "play kids")
    row(m, "794,438 800,408 850,346 897,288", "735,430 748,378 800,325 858,272", "home gems home book tech"); row(m, "807,430 822,390 898,304 930,297", "850,425 872,394 936,328 962,308", "fashion optic beauty gems"); row(m, "877,446 930,410 984,345 984,315", "850,425 872,394 936,328 962,308", "tech bags shoes tech", back_wall=False)
    F = T("2f", "985,170 862,170 862,92 955,92 955,62 1138,62 1138,130 1052,130 1052,165 1012,170"); anchor(m, F[::-1], [F[-1], F[0]], "book", "PUSTAKA RAYA", "red"); row(m, "1056,168 1080,175 1084,200", "1056,132 1136,132 1136,200", "optic cafe"); row(m, "985,232 985,172", "864,232 864,172", [(1, "market", "HARGA HEMAT", "teal")]); row(m, "908,284 965,276 982,262 982,236", "908,240 930,238 950,237 970,236", "tech gems")
    row(m, "1086,205 1080,262 1070,302", "1104,205 1104,262 1104,302", "optic cafe"); row(m, "1084,310 1062,362 1048,398 1012,420", "1136,310 1136,362 1136,396 1064,462", [(1, "home", "RUMAH NORDIK", "navy")]); row(m, "985,450 942,492 912,522 896,534", "1006,466 968,508 946,536 930,568", "fashion fashion shoes"); row(m, "910,555 880,578 838,586 817,598", "934,586 905,616 872,646 818,646", "fashion fashion sport")
    row(m, "407,610 450,583 485,573 552,573", "407,622 450,622 485,622 552,622", "gems fashion fashion fashion"); row(m, "562,573 785,573 797,585", "562,622 785,622 797,622", "fashion shoes fashion bags fashion sport fashion")
    backrooms(m, "500,632 700,680", (3, 2, 3, 2, 3, 2)); backrooms(m, "704,652 800,680", (2, 2, 2)); x, y = MAPS["2f"](470, 676); m.toilets(x, y, 0, 13, 8); m.toilets(*slanted("se", 60, 6.5), 9, 6)
    with m.group("banners"):
        for a in (150, 210, 270): x, y = 66.2 + 9.4 * math.cos(math.radians(a)), -27.8 + 9.4 * math.sin(math.radians(a)); m.cube("red", x, y, -5.2, 1.8, .05, 9.6); m.words("sign_white", "FESTIVAL", (x, y - .05, 3), .34, 0, .03); m.words("sign_white", "BSD CITY", (x, y - .05, -3), .34, 0, .03); m.level == 0 and m.cube("steel", x, y, 4.4, 2, .06, .06)
    with m.group("furniture"):  # Mothers' room and a soft play island beside the kids' shops
        for i in range(3): x, y = MAPS["2f"](1034, 188 + i * 13); m.dining(x, y, 0, 4, "slat", "yellow")
    corridor(m, "kiosk 508,542;kiosk 740,542;bench 620,542 90;bench 560,522;bench 670,522;plant 516,560;plant 620,526;plant 620,560;map 500,522 0;map 785,545 90;desk 780,512 0;lift 610,466;lift 624,466;stair 580,466 0;stair 900,88 0;lift 930,82;lift 945,82;stair se50.5;stair se67;stair 830,664 90;lift se53.5;bench 960,470 -45;bench 900,470 -45;plant 985,275;plant 1030,240;plant 890,470;kiosk 962,412 -47;kiosk 1020,333;kiosk 905,466 -47;bin 640,522;bin 960,300;map 1000,300 0;tree 996,280;bench 996,292;tree 1040,240")

# ---- Third floor
def balloon(m, x, y, z, r, mats=("red", "yellow", "green", "white", "orange", "teal")):
    n = m.pick(24, 14, 8); a = np.linspace(-.42 * math.pi, .5 * math.pi, m.pick(15, 9, 5))
    for i, (p, q) in enumerate(zip(a, a[1:])): f = lambda t: (max(.05, r * math.cos(t) * (1 if t > 0 else 1 - .15 * math.sin(-t))), z + r * 1.15 * math.sin(t)); m.lathe(mats[i % len(mats)], [f(p), f(q)], x, y, n, top=False)
    m.cube("slat", x, y, z - r * 1.9, r * .5, r * .5, r * .36)
    if m.level < 2: [m.rod("brown", (x + sx * r * .24, y + sy * r * .24, z - r * 1.55), (x + sx * r * .3, y + sy * r * .3, z - r * .95), .02, 3) for sx in (-1, 1) for sy in (-1, 1)]; m.rod("steel", (x, y, z + r * 1.15), (x, y, 9.2), .015, 3); m.words("sign_white", "FOOD CARNIVAL", (x, y - r * 1.02, z + r * .05), r * .2, 0, .05)
def airship(m, x, y, z, long, r):
    n = m.pick(16, 9, 6); u = np.linspace(0, math.pi, m.pick(13, 8, 5)); ring = lambda t: [(x - long / 2 * math.cos(t), y + max(.02, r * math.sin(t)) * math.cos(a), z + max(.02, r * math.sin(t)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    for i, (p, q) in enumerate(zip(u, u[1:])): m.rings("white" if i % 4 else "red", [ring(p), ring(q)], top=False, smooth=True)
    m.cube("blue", x, y, z - r - .5, long * .28, r * .6, .55); [m.face("blue", (x + long * .34, y, z), (x + long * .54, y + dy, z + dz), (x + long * .54, y + dy * .4, z + dz * .4), (x + long * .4, y, z)) for dy, dz in ((0, r * 1.3), (0, -r * 1.3), (r * 1.3, 0), (-r * 1.3, 0))]; m.words("blue", "FOOD CARNIVAL", (x, y - r * 1.03, z - .2), r * .5, 0, .05)
def street_lamp(m, x, y):
    m.tube("black", x, y, 0, .3, .2, 8, .12); m.tube("black", x, y, .3, 3.4, .06, 8); m.lathe("led_warm", [(.12, 3.4), (.2, 3.8)], x, y, 8); m.lathe("white", [(.48, 3.62), (.18, 4.15)], x, y, m.pick(10, 6))
def carnival(m):
    """Food Carnival: a street fair under white roof trusses, with a round bar, balloon, airship, ribbons, and lamps."""
    with m.group("floor"): m.slab("floor_grey", T("3f", "325,565 325,492 520,492 560,470 640,430 700,432 760,488 795,520 790,580 700,585 590,556 500,566 428,604 415,600"), [WEST], z=.012); [m.slab("floor_wood", T("3f", q), z=.02) for q in ("326,570 326,503 368,503 402,520 402,560 385,572", "525,492 604,492 612,515 610,545 530,540", "690,482 760,478 772,505 768,518 694,518", "676,532 770,530 783,562 730,572 662,566")]
    x, y = MAPS["3f"](648, 520)
    with m.group("furniture"):
        for r, z, c in ((9.6, .25, "slat"), (9.2, .3, "floor_wood")): m.lathe(c, [(r, .0), (r, z)], x, y, m.pick(40, 20, 10))
        m.lathe("white", [(4.6, .3), (4.6, 1.4)], x, y, m.pick(40, 18, 8), top=False); m.lathe("red", [(4.62, .9), (4.62, 1.1)], x, y, m.pick(40, 18, 8), top=False); m.lathe("slat", [(4.2, 1.4), (4.9, 1.4), (4.9, 1.46), (4.2, 1.46)], x, y, m.pick(40, 18, 8), top=False); m.tube("panel_brown", x, y, .3, 4.2, .5, 12); m.lathe("red", [(4.9, 3.6), (4.6, 3.8), (.6, 4.8)], x, y, m.pick(24, 12, 8), False); m.lathe("led_warm", [(4.9, 3.52), (4.9, 3.6)], x, y, m.pick(24, 12, 8), top=False); m.level < 2 and [(m.tube("steel", x + 5.6 * math.cos(t), y + 5.6 * math.sin(t), .3, .98, .04, 6), m.tube("red", x + 5.6 * math.cos(t), y + 5.6 * math.sin(t), .98, 1.06, .2, 9)) for t in np.linspace(0, 2 * math.pi, 26, endpoint=False)]
        [m.tube("white", x + 4.4 * math.cos(t), y + 4.4 * math.sin(t), .3, 3.55, .07, 6) for t in np.linspace(0, 2 * math.pi, 8, endpoint=False)]; [m.dining(x + 7.8 * math.cos(t), y + 7.8 * math.sin(t), math.degrees(t), 2, "white", "red", .7) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
        cx, cy = MAPS["3f"](375, 530); m.lathe("teal", [(3.4, 0), (3.4, 1.05)], cx, cy, m.pick(30, 14, 8), top=False); m.lathe("white", [(3.0, 1.05), (3.6, 1.05), (3.6, 1.1), (3.0, 1.1)], cx, cy, m.pick(30, 14, 8), top=False); m.lathe("yellow", [(3.8, 3.2), (.3, 4.4)], cx, cy, m.pick(16, 10, 6), False); m.tube("panel_brown", cx, cy, 0, 3.3, .35, 10); m.words("sign_white", "ES TELER", (cx, cy - 3.45, .4), .5)
        seats = [T("3f", q) for q in ("326,570 326,503 352,503 352,556 402,556 402,572", "525,492 600,492 604,545 530,542", "692,482 760,480 772,518 694,518", "676,532 770,530 783,562 680,568", "412,500 520,496 520,503 412,505")]
        for q in seats:
            xs, ys = zip(*q)
            for i, x_ in enumerate(np.arange(min(xs) + 1, max(xs), 2.35)):
                for y_ in np.arange(min(ys) + 1, max(ys), 2.0):
                    if inside(q, x_, y_, .75) and math.hypot(x_ - x, y_ - y) > 10.8 and math.hypot(x_ - cx, y_ - cy) > 5.2 and not inside(WEST, x_, y_, -1): m.dining(x_, y_, 0, 4, "white", m.any(["black", "white", "red"]), 1.1)
        for q in ("405,500", "420,572", "515,490", "522,560", "610,480", "690,474", "690,525", "780,524", "600,556", "330,500"): street_lamp(m, *MAPS["3f"](*map(float, q.split(","))))
        for q in ("410,560", "516,505", "560,500", "664,475", "700,575", "776,560", "740,524"): m.tree(*MAPS["3f"](*map(float, q.split(","))), 3.6)
        balloon(m, *MAPS["3f"](585, 505), 6.1, 1.7); balloon(m, *MAPS["3f"](735, 540), 6.4, 1.2, ("yellow", "pink", "white")); airship(m, *MAPS["3f"](480, 500), 6.3, 7, 1.2); [m.ribbon(*MAPS["3f"](a, c), z, 11, k) for a, c, z, k in ((400, 520, 6.6, "yellow"), (420, 540, 7, "red"), (620, 545, 6.8, "teal"), (660, 480, 6.6, "orange"), (690, 550, 7, "pink"))]
        for q in ("470,582", "610,455", "760,524"): X, Y = MAPS["3f"](*map(float, q.split(","))); m.counter(X, Y, 0, 2.2, "magenta"); m.box("magenta", X - .9, X + .9, Y - .1, Y + .1, 2.3, 2.7, bottom=True); m.cube("black", X, Y + .1, 0, .08, .08, 2.3); m.words("sign_white", "CASHIER", (X, Y - .14, 2.4), .24, depth=.02)
    north = [("NASI GORENG", "red"), ("SATE KOTA", "yellow"), ("BURGER", "orange"), ("PIZZA", "green"), ("SEOUL", "navy"), ("KEBAB", "white"), ("WAFFLE", "pink"), ("BAKSO", "red"), ("THAI TEA", "orange"), ("STEAK", "black"), ("MIE KOCOK", "yellow"), ("SEAFOOD", "teal")]
    line = [Vector(p) for p in T("3f", "333,476 400,487 450,488 558,463")]; run = [0]; [run.append(run[-1] + (q - p).length) for p, q in zip(line, line[1:])]; n = 12
    for i in range(n):
        t = (i + .5) * run[-1] / n; k = max(j for j in range(3) if run[j] <= t); p, q = line[k], line[k + 1]; c = p.lerp(q, (t - run[k]) / (run[k + 1] - run[k])); d = q - p; name, tint = north[i]; m.stall(c.x, c.y, math.degrees(math.atan2(d.y, d.x)), run[-1] / n - .25, name, tint, "black" if tint in ("yellow", "white", "pink") else "sign_white", 4.2, False, 3.3)
    with m.group("mezzanine"):  # Restaurants above the stalls, behind glass
        z = 4.0; back, front = T("3f", "333,406 400,428 450,452 558,434"), T("3f", "333,468 400,479 450,480 558,456"); plan = front + back[::-1]; m.slab("floor_wood", plan, z=z); m.slab("white", plan, z=z - .4, down=True)
        for p, q in zip(front, front[1:]): m.bar("white", p, q, .16, z - .4, z + .1); m.face("glass_clear", (*p, z + .1), (*q, z + .1), (*q, z + 1.3), (*p, z + 1.3)); m.bar("rubber", p, q, .07, z + 1.3, z + 1.36)
        with m.at(0, 0, z): [m.dining(px, py, 0, 4, "slat", "black", 1.2) for px, py in spots(plan, 34, 1.4, 5)]; 
        x_, y_ = MAPS["3f"](600, 452); m.escalator(x_, y_, 180, z, 7.2)
    with m.group("roof_trusses"):
        for px in np.arange(-73, 52, m.pick(8.4, 8.4, 25)):
            top, low, Y0, Y1 = 7.6, 6.5, -57, -9; n = m.pick(12, 6, 1); s = m.pick(5, 4, 3); m.rod("steel_white", (px, Y0, top), (px, Y1, top), .1, s); m.rod("steel_white", (px, Y0, low), (px, Y1, low), .08, s)
            for i in range(n): u, v = Y0 + (Y1 - Y0) * i / n, Y0 + (Y1 - Y0) * (i + 1) / n; w = (u + v) / 2; m.level < 2 and (m.rod("steel_white", (px, u, top), (px, w, low), .05, 3), m.rod("steel_white", (px, w, low), (px, v, top), .05, 3))
            m.level == 0 and px < 42 and [m.rod("steel_white", (px, w, top), (px + 8.4, w + 4, top), .05, 3) for w in np.arange(Y0 + 2, Y1 - 6, 8)]
def ramen(m):
    """Ramen Village: a curved wall of dark battens around seven counters with red lanterns."""
    a = T("3f", "318,590 330,584 408,584 420,594 420,735 318,735"); H = 4.2
    with m.group("floor"): m.slab("floor_dark", a, z=.02)
    with m.group("ramen_village"):
        arc = [MAPS["3f"](*p) for p in [(318, 640), (318, 606), (322, 594), (330, 587), (344, 584)]] + [MAPS["3f"](*p) for p in [(384, 584), (404, 586), (414, 594), (419, 606), (419, 640)]]
        for part in (arc[:5], arc[5:]):
            for p, q in zip(part, part[1:]):
                P_, Q_ = Vector(p), Vector(q); L = (Q_ - P_).length; c = (P_ + Q_) / 2; m.bar("black", p, q, .1, 0, H); m.slats(c.x, c.y, math.degrees(math.atan2((Q_ - P_).y, (Q_ - P_).x)), L, 0, H + .5, "slat_dark", .22)
        (x0, y0), (x1, y1) = MAPS["3f"](344, 584), MAPS["3f"](384, 584); cx = (x0 + x1) / 2; m.box("slat_dark", x0, x1, y0 - .3, y0 + .3, 3.1, H + .5, bottom=True)
        with m.at(cx, y0 + .32, 0, 180): m.words("sign_white", "ラーメンビレッジ", (0, -.06, 3.75), .62); m.words("sign_white", "RAMEN VILLAGE", (0, -.06, 3.3), .34); m.matrix = m.matrix @ Matrix.Translation((-6.6, 0, 3.0)) @ Matrix.Rotation(math.pi / 2, 4, "X"); m.lathe("red", [(.85, 0), (.85, .3)], 0, 0, m.pick(24, 12, 8))
        with m.at(cx, y0 + .32, 0, 180): [m.lantern(u, -.4, 2.2, .3, .6, "red", .4) for u in (-4, -2.4, 2.4, 4)]
        names = [("MISO", "red"), ("SHOYU", "navy"), ("TONKOTSU", "black"), ("SHIO", "teal"), ("TSUKEMEN", "slat"), ("HAKATA", "red"), ("SAPPORO", "navy")]; X0, Y1_ = MAPS["3f"](322, 604); X1, Y0_ = MAPS["3f"](416, 730)
        for i, (n, c) in enumerate(names): side = i % 2; y = Y1_ - 5 - (i // 2) * 7.6; m.stall(X1 - 3.4 if side else X0 + 3.4, y, -90 if side else 90, 6.6, n, c, "black" if c == "slat" else "sign_white", 3.2, True, 2.8)
        for j in range(12):
            y = Y1_ - 3 - j * 2.5
            for x in (cx - 4.4, cx - 1.6, cx + 1.6, cx + 4.4): m.table(x, y, 1.8, .7, top="slat", leg="slat_dark"); [m.bench(x, y + s * .68, 0, 1.7) for s in (-1, 1)]
            j % 2 == 0 and [m.lantern(x, y, 2.5, .28, .5, "red", 1) for x in (cx - 3, cx, cx + 3)]
        [m.cube("slat_dark", cx + s * 6, Y1_ - 2 - j * 7, 0, .25, .25, H) for s in (-1, 1) for j in range(5)]; [m.box("slat_dark", cx - 6.2, cx + 6.2, Y1_ - 2.1 - j * 7, Y1_ - 1.9 - j * 7, H - .3, H, bottom=True) for j in range(5)]
def cinema(m):
    """Cinema: ten halls with stepped rows and glowing screens, a carpeted lobby, ticket counter, and snack bar."""
    with m.group("floor"): m.slab("carpet_red", T("3f", "866,336 866,70 1131,70 1131,340 1050,340 1040,318 1015,314 990,340 962,362"), z=.012)
    halls = [(897, 105, 935, 165, 0), (945, 105, 985, 165, 0), (1000, 75, 1050, 155, 0), (1062, 78, 1116, 155, 0), (897, 171, 935, 232, 1), (945, 171, 985, 232, 1), (998, 166, 1048, 240, 1), (1058, 166, 1106, 240, 1), (1066, 250, 1126, 291, 2), (1066, 297, 1126, 338, 2)]
    with m.group("cinema"):
        for i, (a, c, d, e, way) in enumerate(halls):
            (x0, y1), (x1, y0) = MAPS["3f"](a, c), MAPS["3f"](d, e); w, h = (x1 - x0, y1 - y0) if way < 2 else (y1 - y0, x1 - x0)
            with m.at((x0 + x1) / 2, (y0 + y1) / 2, 0, (0, 180, 90)[way]):  # screen at +Y
                [m.bar("panel_brown", p, q, .25, 0, 5.4) for p, q in (((-w / 2, -h / 2), (-w / 2, h / 2)), ((w / 2, -h / 2), (w / 2, h / 2)), ((-w / 2, h / 2), (w / 2, h / 2)), ((-w / 2, -h / 2), (w / 2 - 2, -h / 2)))]; m.box("stage_white", -w * .42, w * .42, h / 2 - .4, h / 2 - .3, 1.1, 1.1 + min(3.6, w * .4)); m.box("black", -w * .45, w * .45, h / 2 - .29, h / 2 - .2, .9, 1.3 + min(3.6, w * .4)); n = int((h - 5) / 1.15)
                for r in range(n):
                    y = h / 2 - 4.2 - r * 1.15; z = r * .28; m.box("carpet_red", -w / 2 + .15, w / 2 - .15, y - .6, y + .55, 0, z + .02); s = int((w - 2.4) / .62)
                    if m.level == 2: m.box("red", -w / 2 + 1.2, w / 2 - 1.2, y - .3, y + .2, z, z + .8); continue
                    for k in range(s):
                        u = (k + .5) * .62 - s * .31
                        if m.level == 0: m.cube("red", u, y + .05, z + .02, .5, .48, .44); m.cube("seat_red", u, y - .26, z + .02, .5, .12, 1.0)
                    m.level == 1 and (m.box("red", -s * .31, s * .31, y - .18, y + .28, z, z + .45), m.box("red", -s * .31, s * .31, y - .32, y - .2, z, z + 1))
                m.words("led_warm", str(i + 1), (w / 2 - 1, -h / 2 - .1, 2.5), .7); m.box("panel_brown", w / 2 - 1.9, w / 2 - .15, -h / 2 - .05, -h / 2 + .05, 0, 2.3)
        x, y = MAPS["3f"](905, 292)
        with m.at(x, y, 0, 45): m.counter(0, 0, 0, 9, "gold_trim", "stone_slate"); m.box("panel_brown", -5, 5, 2.4, 2.6, 0, 4.4); [m.tv(-3.6 + k * 1.8, 2.3, 2.2, 0, 1.6) for k in range(5)]; m.words("led_warm", "TICKETS", (0, 2.3, 3.5), .5)
        x, y = MAPS["3f"](1000, 262)
        with m.at(x, y, 0, 180): m.counter(0, 0, 0, 8, "gold_trim", "stone_slate"); m.box("panel_brown", -4.5, 4.5, -2.4, -2.2, 0, .01); m.case(-2, -.7, 0, 2.4, ("yellow", "orange", "red")); m.espresso(2, 0, 1.04); m.cube("red", 3.2, 0, 1.04, .7, .5, .9)
        for p in ("948,270", "966,292", "985,300", "1035,270", "1040,295"): m.sofa(*MAPS["3f"](*map(float, p.split(","))), 0, 2.4, "red")
        x, y = MAPS["3f"](1022, 246); m.box("panel_brown", x - 7, x + 7, y - .3, y, 0, 4.4); m.box("gold_trim", x - 7.1, x + 7.1, y - .4, y - .3, 4.2, 4.4, bottom=True); m.words("led_warm", "CINEMA", (x, y - .35, 3.1), 1)
        for k in range(8): m.box("black", x - 6.7 + k * 1.7, x - 5.4 + k * 1.7, y - .36, y - .3, .7, 2.6); m.box(("red", "blue", "orange", "teal", "purple", "yellow", "navy", "pink")[k], x - 6.62 + k * 1.7, x - 5.48 + k * 1.7, y - .39, y - .36, .78, 2.52); m.level < 2 and (m.box("sign_white", x - 6.5 + k * 1.7, x - 5.7 + k * 1.7, y - .41, y - .39, .95, 1.1), m.box("led_warm", x - 6.62 + k * 1.7, x - 5.48 + k * 1.7, y - .42, y - .3, 2.64, 2.7))
        for a, c in ((940, 262), (965, 280), (1000, 285), (1025, 270), (1050, 280), (1000, 304)):  # ring lights and gold inlays of the lobby
            u, v = MAPS["3f"](a, c); m.lathe("gold_trim", [(1.5, 3.7), (1.5, 3.9)], u, v, m.pick(20, 10, 6), top=False); m.lathe("led_warm", [(1.1, 3.66), (1.46, 3.66)], u, v, m.pick(20, 10, 6), top=False); m.level < 2 and [m.rod("gold_trim", (u + 1.4 * math.cos(t), v + 1.4 * math.sin(t), 3.8), (u, v, 4.4), .02, 3) for t in (0, 2.1, 4.2)]; m.lathe("gold_trim", [(1.7, .02), (1.9, .02)], u, v, m.pick(20, 10, 6), top=False)
def arcade(m, plan, name, seed):
    F = T("3f", plan); m.slab("floor_dark", F, z=.02); r = m.rng
    with m.group("arcade"):
        for i, (x, y) in enumerate((x, y) for x in np.arange(min(p[0] for p in F) + 1.5, max(p[0] for p in F), 3.3) for y in np.arange(min(p[1] for p in F) + 1.5, max(p[1] for p in F), 3.4)):
            if not inside(F, x, y, 1.5): continue
            c = m.any(["purple", "blue", "red", "teal", "magenta", "yellow", "black"]); k = i % 5
            with m.at(x, y, 0, int(r.integers(4)) * 90):
                if k < 2: m.box(c, -.45, .45, -.1, .6, 0, 1.9); m.level < 2 and (m.box("led_cyan", -.38, .38, -.13, -.09, 1.05, 1.6), m.box("led_warm", -.42, .42, -.14, -.09, 1.65, 1.86), m.box("black", -.42, .42, -.45, -.1, .8, .92)); m.level == 0 and [m.tube(m.any(GOODS), -.2 + j * .14, -.3, .92, .96, .04, 5) for j in range(4)]
                elif k == 2: m.cube("white", 0, 0, 0, .95, .95, .75); m.cube("glass_clear", 0, 0, .75, .95, .95, 1); m.cube(c, 0, 0, 1.75, 1, 1, .3); m.level < 2 and [m.cube(m.any(GOODS), r.uniform(-.3, .3), r.uniform(-.3, .3), .75, .2, .2, r.uniform(.15, .35)) for _ in range(m.pick(9, 3))]
                elif k == 3: m.box(c, -.5, .5, -1.0, .1, 0, .25); m.cube("black", 0, -.75, .25, .55, .5, .3); m.cube("black", 0, -.98, .5, .55, .1, .7); m.box(c, -.6, .6, .1, .6, 0, 2); m.box("led_cyan", -.52, .52, .07, .1, .95, 1.7)
                else: m.cube(c, 0, 0, 0, 1.1, 2.2, .78); m.cube("sign_white", 0, 0, .78, 1, 2.1, .02); m.cube("grey", 0, 0, 2, .15, 1.6, .1); m.cube("steel", .6, 0, 0, .06, .06, 2)
    c = middle(F)
    with m.group("arcade"): m.words("led_cyan", name, (*c, 3.4), 1.0)
def third(m):
    m.high = 5; frame(m, "floor_cream"); m.high = 4.2; carnival(m); ramen(m); cinema(m)
    F = T("3f", "98,585 98,436 308,436 308,484 262,498 236,535 236,585"); anchor(m, F, [F[4], F[5], F[6]], "tech", "ELEKTRO MAX", "yellow", "black"); F = T("3f", "66,735 66,587 236,587 244,597 264,602 264,735"); anchor(m, F, [F[-2], F[-3], F[-4]], "market", "PERKAKAS", "red")
    row(m, "428,606 500,570 590,558", "428,630 500,630 590,630", "food food food food"); row(m, "600,566 650,582 700,592 800,590", "600,634 650,634 700,634 800,634", "food food cafe food food"); row(m, "765,484 803,452 846,446", "722,470 770,428 806,398", "beauty salon salon")
    row(m, "998,434 965,456 928,490 905,528", "1012,450 990,476 958,510 936,544", "home beauty tech optic"); row(m, "896,548 866,576", "934,582 900,614", "salon fashion")
    x, y = MAPS["3f"](846, 610)
    with m.group("furniture"):  # Travel lounge under a sunburst of battens
        m.slab("floor_wood", T("3f", "822,592 862,586 888,622 846,672 822,672"), z=.02); [m.rod("slat", (x + 1.2 * math.cos(t), y + 1.2 * math.sin(t), 3.9), (x + 7 * math.cos(t), y + 7 * math.sin(t), 3.7), .06, 4) for t in np.linspace(0, 2 * math.pi, m.pick(48, 24, 8), endpoint=False)]; m.tube("slat", x, y, 0, 3.95, .5, 14); [m.sofa(x + 4.6 * math.cos(t), y + 4.6 * math.sin(t), math.degrees(t) - 90, 2, "beige") for t in (0, 1.2, 2.4, 3.6, 4.8)]; m.words("black", "TRAVEL LOUNGE", (x, y + 6.8, 3.3), .5, 180)
    arcade(m, "768,362 856,272 954,368 926,402 880,442 846,436", "GAME ZONE", 3); arcade(m, "1056,346 1128,346 1128,382 1056,452 1040,424", "SKATE & PLAY", 4)
    x, y = MAPS["3f"](540, 672); m.toilets(x, y, 0, 14, 8); x, y = MAPS["3f"](745, 672); m.toilets(x, y, 0, 13, 8); m.toilets(*slanted("se", 60, 6.5), 9, 6)
    backrooms(m, "432,642 506,668", (2, 2)); backrooms(m, "576,642 710,668", (2, 3, 2, 3)); backrooms(m, "100,402 128,430", (1,)); backrooms(m, "238,402 320,430", (2, 2))
    corridor(m, "bench 300,545 90;bench 885,455 45;bench 925,470 -45;plant 890,445;plant 940,440;plant 965,430;map 800,555 90;map 970,425 0;lift 580,440;stair nw10;stair nw16;stair se67;lift 591,440;lift se70.5;bin 800,500;bin 420,600;desk 800,545 90;plant 320,580;tree 895,455;kiosk 945,412 -45;atm 720,640;atm 724,640;atm 728,640")
    with m.group("services"):  # Prayer room with rows of mats
        x, y = MAPS["3f"](180, 420)
        m.slab("floor_wood", [(x - 9, y - 3), (x + 9, y - 3), (x + 9, y + 3.6), (x - 9, y + 3.6)], z=.02); m.bar("wall_white", (x - 9, y - 3), (x + 6, y - 3), .15, 0, 4); m.words("green", "MUSHOLA", (x, y - 3.12, 2.8), .5); m.level < 2 and [m.cube("green" if (i + j) % 2 else "teal", x - 7.8 + i * .85, y - 1.6 + j * 1.6, .02, .7, 1.2, .012) for i in range(19) for j in range(3)]
MAKE = dict(gf=ground, **{"1f": first, "2f": second, "3f": third}); TITLE = dict(gf="ground floor", **{"1f": "first floor", "2f": "second floor", "3f": "third floor"})
STYLE = dict(gf="supermarket, Food Culture, restaurants, active sports, and the event floor of the Main Atrium", **{"1f": "department store, trendy fashion, and AEON Hall", "2f": "Kids' World, casual fashion, books, and home goods", "3f": "Food Carnival, Ramen Village, a ten-screen cinema, electronics, and a game centre"})
# Photos: two views into the open floor, then photos at eye height. Points are in the frame of the building.
def turned(x, y, z): a = math.radians(TURN); return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
E1 = {"gf": (((52.5, -31, 1.9), (76, -25, 2.4)), ((86, 49.5, 2.3), (108, 66, 1.4))), "1f": (((49, -34, 1.9), (76, -26, 1.2)), ((-20, -30, 1.7), (30, -33, 1.6))), "2f": (((-18, -31, 1.8), (28, -34, 1.5)), ((98.5, 1, 1.8), (115, 22, 1.2))), "3f": (((-48, -28, 2.2), (20, -32, 3)), ((109, 22, 1.8), (114, 41, 2.2)))}
def make(floor):
    def build(b):
        b.floor = floor; b.count = 0; b.shift = dict(gf=0, **{"1f": 3, "2f": 11, "3f": 29})[floor]; b.matrix = Matrix.Rotation(math.radians(TURN), 4, "Z"); b.high = STOREY[floor][1] - 1.1; MAKE[floor](b)
    return build
if __name__ == "__main__":
    for floor in ([os.environ["FLOOR"]] if os.environ.get("FLOOR") else MAKE):
        z, h = STOREY[floor]; info = dict(title=f"AEON Mall BSD City, {TITLE[floor]}", style=STYLE[floor], location=dict(lat=P["lat"], lon=P["lon"], heading_deg=180), floor_level_m=z, storey_height_m=h, fits_inside="landmarks/aeon_mall_bsd")
        export_landmark(sys.argv[sys.argv.index("--") + 1], f"aeon_mall_bsd_{floor}", make(floor), info, photo_=((0, 58, 1.95, (0, 0, 0)), (35, 38, .95, (62, -8, 0))), category="interiors", make=Mall, hide=("ceiling",), small=True, eyes=[(turned(*a), turned(*c), 22) for a, c in E1[floor]])
