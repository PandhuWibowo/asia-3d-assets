"""The office interior: a furnished 8 x 6 m room. Walls and ceiling have an inside only, so you can look in from outside."""
from interior import *
def calendar_art():
    c = Canvas(384, 512, "#f6f3ea"); c.rect(0, 330, 384, 512, "#2c6b62"); c.wave(400, 18, 260, "#1f4f49"); c.oval(300, 450, 26, 26, "#f0c869"); c.text("DESEMBER", 192, 300, 30, "#a63a31", .02); [c.text(str(i + 1), 40 + (i + 2) % 7 * 51, 255 - (i + 2) // 7 * 44, 19, "#a63a31" if (i + 2) % 7 == 0 else "#30353a") for i in range(31)]; return c
def board_art():
    c = Canvas(1024, 512, "#f7f8f7"); c.text("Rapat Senin", 230, 455, 38, "#1f4f8f", .01); [c.text(t, 230, 385 - i * 62, 26, "#30353a", 0) for i, t in enumerate(("1. Stok barang", "2. Rute kirim", "3. Harga beras", "4. Jadwal toko"))]; c.line([(560, 90), (560, 420)], 5, "#30353a"); c.line([(560, 90), (970, 90)], 5, "#30353a"); c.line([(580, 130), (680, 190), (770, 170), (860, 290), (950, 370)], 7, "#a63a31"); return c
label("wall_calendar", calendar_art, .7); label("whiteboard", board_art, .15)
def office_room(m, W=8.0, D=6.0, H=2.8):
    paint_carpet(); m.box("carpet", (0, 0, .01), (W, D, .02), skip="xXyYz"); inward = (((-W / 2, D / 2), (W / 2, D / 2)), ((-W / 2, -D / 2), (-W / 2, D / 2)), ((W / 2, D / 2), (W / 2, -D / 2)), ((W / 2, -D / 2), (-W / 2, -D / 2)))
    for i, ((x0, y0), (x1, y1)) in enumerate(inward):
        L = math.dist((x0, y0), (x1, y1)); a = math.degrees(math.atan2(y1 - y0, x1 - x0)); holes = [(1.0, .9, 3.6, 2.35), (4.4, .9, 7.0, 2.35)] if i == 0 else [(.6, 0, 1.55, 2.12)] if i == 3 else []
        with m.at(x0, y0, 0, turn=a):
            x = 0; q = lambda u0, u1, v0, v1: u1 > u0 and v1 > v0 and m.quad("wall_paint", (u0, 0, v0), (u1, 0, v0), (u1, 0, v1), (u0, 0, v1))
            for u0, v0, u1, v1 in holes: q(x, u0, 0, H); q(u0, u1, 0, v0); q(u0, u1, v1, H); x = u1
            q(x, L, 0, H); [m.box("skirting", ((u0 + u1) / 2, -.006, .05), (u1 - u0, .012, .1), 1, skip="Y") for u0, u1 in (((0, .55), (1.6, L)) if i == 3 else ((0, L),))]
            for u0, v0, u1, v1 in holes if i == 0 else ():
                c = (u0 + u1) / 2; [m.box("aluminium", (x, .04, (v0 + v1) / 2), (.05, .1, v1 - v0)) for x in (u0 + .025, c, u1 - .025)]; [m.box("aluminium", (c, .04, z), (u1 - u0, .1, .05), along="x") for z in (v0 + .025, v1 - .025)]; m.box("sky_glow", (c, .10, (v0 + v1) / 2), (u1 - u0, .01, v1 - v0), skip="xXYzZ"); m.box("laminate_white", (c, -.05, v0 - .015), (u1 - u0 + .1, .22, .03), along="x")
                rbox(m, "aluminium", (c, -.035, v1 + .03), (u1 - u0 + .06, .06, .05), .008, 1)
                for k in range(int((v1 - v0) * .55 / .035)):
                    with m.at(c, -.035, v1 - .02 - k * .035, tilt=28): m.box("laminate_white", (0, 0, 0), (u1 - u0 + .02, .026, .0015), 1, along="x")
            if i == 3:
                u0, _, u1, v1 = holes[0]; m.box("door_oak", ((u0 + u1) / 2, .02, v1 / 2), (u1 - u0 - .02, .04, v1 - .01), skip="xXYzZ"); [m.box("skirting", (x, 0, v1 / 2), (.06, .04, v1), skip="Y") for x in (u0 - .03, u1 + .03)]; m.box("skirting", ((u0 + u1) / 2, 0, v1 + .03), (u1 - u0 + .12, .04, .06), skip="Y"); m.tube("chrome_leg", [(u1 - .08, 0, 1.0), (u1 - .08, -.05, 1.0), (u1 - .20, -.05, 1.0)], .009, 10, 1)
            if i == 1: rbox(m, "aluminium", (3.0, -.012, 1.5), (2.04, .02, 1.04), .008); board(m, "whiteboard", 3.0, 1.5, 1.98, .98, -.0235); rbox(m, "aluminium", (3.0, -.045, .985), (1.6, .06, .015), .004, 1); [rbox(m, c, (2.6 + j * .16, -.05, 1.0), (.12, .014, .014), .006, 2) for j, c in enumerate(("plastic_red", "plastic_blue", "plastic_black"))]
            if i == 2: board(m, "wall_calendar", 1.6, 1.6, .42, .56, -.004)
    m.quad("ceiling_white", (-W / 2, D / 2, H), (W / 2, D / 2, H), (W / 2, -D / 2, H), (-W / 2, -D / 2, H))
    for x in (-2.4, 0, 2.4):
        for y in (-1.5, 1.5): m.box("lamp_panel", (x, y, H - .012), (1.18, .28, .02), skip="Z"); [m.box("aluminium", (x, y + s * .15, H - .015), (1.22, .02, .03), 1, along="x") for s in (-1, 1)]
    rbox(m, "white_plastic", (0, D / 2 - .13, 2.58), (.95, .22, .29), .04); m.box("plastic_grey", (0, D / 2 - .235, 2.46), (.82, .03, .035), 1)
    for x, y, a in ((-2.9, 1.65, 180), (-1.3, 1.65, 180), (-2.9, .2, 0), (-1.3, .2, 0)):
        with m.at(x, y + (.3 if a else 0), .02, turn=a):
            office_desk(m)
            with m.at(-.1, .0, .74): desktop_computer(m)
            with m.at(-.52, -.12, .74, turn=12): [m.box(("paper", "folder_blue", "paper", "folder_red")[k], (0, 0, .006 + k * .011), (.215, .30, .010), 1) for k in range(3 + (x > -2))]
        with m.at(x + .05, y + (.3 if a else 0) + (.78 if a else -.78), .02, turn=a + 180 + (18 if x < -2 else -24)): light(m, office_chair, 1)
    for x in (-3.7, -2.1, -.5): rbox(m, "aluminium", (x, 1.075, .62), (.03, .04, 1.2), .004)
    for x in (-2.9, -1.3): rbox(m, "seat_fabric", (x, 1.075, .66), (1.56, .03, 1.08), .006)
    with m.at(2.15, -.55, .02, turn=90): meeting_table(m, 2.2, 1.0)
    for x, y, a in ((1.25, -1.1, 90), (1.25, 0, 90), (3.05, -1.1, -90), (3.05, 0, -90)):
        with m.at(x, y, .02, turn=a): light(m, office_chair, 1)
    for k, x in enumerate((2.55, 3.03, 3.51)):
        with m.at(x, D / 2 - .33, .02): filing_cabinet(m, 4 if k else 3)
    with m.at(2.55, D / 2 - .33, 1.03):
        for k in range(5): rbox(m, ("folder_red", "folder_blue", "folder_green")[k % 3], (-.15 + k * .062, .02, .16), (.055, .28, .32), .004, 1); m.box("paper", (-.15 + k * .062, -.121, .19), (.034, .002, .09), 2)
    with m.at(1.75, D / 2 - .30, .02): water_dispenser(m)
    for x, y in ((-3.6, -2.6), (3.65, 1.9)):
        with m.at(x, y, .02): pot_plant(m)
PLAIN["door_oak"] = PLAIN["laminate_oak"]
PLAIN["sky_glow"] = ("#cfe3f2", 0, 1, dict(glow=1.3))
