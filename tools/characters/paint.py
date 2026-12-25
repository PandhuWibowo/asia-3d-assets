# Clothes painted on the body texture. Run from character.py (uses C, rig, P, position_map, flat, and others).
import fabrics as F
from fabrics import rgb, step
class Painter:
    """Paints in body space: every texel knows its position, so details cross the texture seams cleanly."""
    def __init__(s, c, G):
        X = position_map(MI["body"]).astype(np.float64); X = np.stack([flat(X[..., i], 2) for i in range(3)], -1); s.c, s.G, s.h = c, G, C["height"]; s.metal = np.zeros(c.shape[:2]); s.gloss = np.zeros(c.shape[:2]); s.raw = c.copy(); L = lum(c); s.shade = np.clip(L / np.maximum(flat(L, 60), .03), .55, 1.5)
        s.x, s.y, s.z = X[..., 0], X[..., 1], X[..., 2]; s.ax = np.abs(s.x); b = rig.data.bones; s.neck = np.array(b["neck_01"].head_local); a, e, w = (np.array(b[n].head_local) for n in ("upperarm_l", "lowerarm_l", "hand_l")); s.sign = 1 if a[0] > 0 else -1; m = np.array((s.sign, 1, 1))
        Q = np.stack([s.ax, s.y, s.z], -1); l1, l2 = np.linalg.norm(e - a), np.linalg.norm(w - e); d1, d2 = (e - a) / l1 * m, (w - e) / l2 * m; t1, t2 = (Q - a * m) @ d1, (Q - e * m) @ d2; s.t = np.where(t1 < l1, t1, l1 + np.maximum(t2, 0)); s.elbow, s.wrist = l1, l1 + l2
        o1, o2 = Q - a * m - t1[..., None] * d1, Q - e * m - t2[..., None] * d2; o = np.where((t1 < l1)[..., None], o1, o2); s.arc = np.arctan2(o[..., 1], o @ np.cross(d1, (0, 1, 0))) * .05; skin_like = G("hand_part")
        s.arm = (G("arm_part") | ((np.linalg.norm(o, axis=-1) < .10) & (s.t > .035) & ~G("bottom") & ~G("leg") & (s.z > .5 * s.h) & (s.ax > abs(a[0]) + .012))) | (skin_like & (s.t < s.wrist)); s.hand = skin_like & ~s.arm; s.cuff = (s.arm | s.hand) & (s.t > s.wrist - .012) & ((s.t < s.wrist + .03) & (np.ptp(flat(c, 2), axis=-1) < .13)); s.torso = G("top") & ~s.arm; s.legs, s.shoes = G("bottom"), G("leg")
        zs = np.linspace(.45 * s.h, .86 * s.h, 24); core = P[np.isin(main_part, (4,)) & (np.abs(P[:, 0]) < .12)]; mid = [(lambda q: (q[:, 1].min() + q[:, 1].max()) / 2 if len(q) else np.nan)(core[np.abs(core[:, 2] - z) < .03]) for z in zs]; mid = np.array(mid); ok = ~np.isnan(mid); s.mid = np.interp(s.z, zs[ok], mid[ok]); s.front = s.y < s.mid; s.around = np.arctan2(s.x, -(s.y - np.mean(mid[ok]))) * .155
        s.top = s.torso | s.arm; s.waist = C.get("waist", .60) * s.h; s.chest = .745 * s.h
    def soft(s, m): return flat(np.asarray(m, float), 1)
    def cloth(s, m, colour, keep=.75, gloss=0.):
        """Plain cloth: keeps the folds of the original photo, drops its colour and print."""
        a = s.soft(m); q = rgb(colour) * DARKEN * (1 + (s.shade - 1) * keep)[..., None]; s.c = s.c + (np.clip(q, 0, 1) - s.c) * a[..., None]; s.metal *= 1 - a; s.gloss += (gloss - s.gloss) * a
    def printed(s, m, cloth, u, v, keep=.6):
        """Patterned cloth from fabrics.py, sampled in metres."""
        c, g = cloth[0], cloth[1]; W, H = cloth[2] if len(cloth) > 2 else (1, 1); h, w = g.shape; i, j = ((v / H) % 1 * h).astype(int) % h, ((u / W) % 1 * w).astype(int) % w; a = s.soft(m); q = c[i, j] * DARKEN * (1 + (s.shade - 1) * keep)[..., None]; s.c = s.c + (np.clip(q, 0, 1) - s.c) * a[..., None]; s.metal += (g[i, j] - s.metal) * a
    def ink(s, sd, colour, on=1., metal=0.):
        a = np.clip(.5 - sd / .0022, 0, 1) * on; q = rgb(colour) * DARKEN * (.35 + .65 * s.shade)[..., None]; s.c = s.c + (np.clip(q, 0, 1) - s.c) * a[..., None]; s.metal += (metal - s.metal) * a
    def seam(s, sd, on=1.): s.c = s.c * (1 - .45 * np.exp(-(sd / .0016) ** 2) * on)[..., None]
    def box(s, cx, cz, w, h, r=.003): a, b = np.abs(s.x - cx) - w / 2 + r, np.abs(s.z - cz) - h / 2 + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
    # ---------- Shared parts ----------
    def buttons(s, z0, z1, n, colour, r=.0045, metal=0., x0=0.):
        on = s.torso & s.front
        for z in np.linspace(z0, z1, n): s.ink(np.hypot(s.x - x0, s.z - z) - r, colour, on, metal)
    def uniform(s, shirt, trousers, sleeve=None, belt=None, pocket=True, button=None, shoes="#141416", keep=.7):
        """Tucked-in shirt with placket, two flap pockets, and trousers. sleeve: length along the arm."""
        sleeve = sleeve or s.wrist - .012; s.cloth(s.torso | (s.arm & (s.t < sleeve)), shirt, keep); s.cloth(s.legs | (s.torso & (s.z < s.waist)), trousers, keep); s.cloth(s.shoes, shoes, .5, .5); on = s.torso & s.front & (s.z > s.waist)
        s.seam(s.ax - .016, on & (s.z < s.neck[2] - .07)); s.buttons(s.waist + .05, s.neck[2] - .10, 5, button or "#d8cfb8"); s.seam(s.t - sleeve + .02, s.arm); s.seam(s.ax, s.torso & s.front & (s.z < s.waist) & (s.z > s.waist - .16))
        if pocket:
            for q in (-1, 1): s.seam(np.abs(s.box(q * .082, s.chest - .062, .092, .105)), on); s.seam(np.abs(s.box(q * .082, s.chest - .024, .096, .034)), on); s.ink(np.hypot(s.x - q * .082, s.z - s.chest + .034) - .004, button or "#d8cfb8", on)
    def shoulder_flag(s, side=1): on = s.arm & (s.x * s.sign * side > 0); u, v = s.arc + .0, s.t - .085; d = np.maximum(np.abs(u) - .026, np.abs(v) - .017); s.ink(d, "#c8202c", on); s.ink(np.maximum(d, -(v)), "#efeeea", on)
    def shoulder_badge(s, side, a="#c9a24a", b="#24324a", at=.10):
        """Invented shield badge: no real emblem."""
        on = s.arm & (s.x * s.sign * side > 0); u, v = s.arc, s.t - at; d = np.maximum(np.abs(u) * 1.05 - .024, np.maximum(-v - .024, np.abs(u) * .7 + v - .032)); s.ink(d, a, on); s.ink(d + .0035, b, on); s.ink(F.star(u, v + .002, .012), a, on)
    def edging(s, neck=.0, cuff=.05, front=.028, gold="#d9a941", back="#101014", hem=None):
        """Gold embroidery along the collar, front opening, and cuffs."""
        scroll = lambda a, b: np.minimum(np.abs(np.hypot(F.tile(a, .026), b) - .0085) - .0014, np.hypot(F.tile(a + .013, .026), b) - .0038); on = s.torso & s.front; r = np.hypot(s.x / 1.15, s.y - s.neck[1] + .02); col = s.top & (s.z > s.neck[2] - .085) & (r < .135)
        def border(d, along, w, m): s.ink(np.abs(d - w / 2) - w / 2, back, m); s.ink(scroll(along, d - w / 2), gold, m, .85); s.ink(np.abs(d - .002) - .0018, gold, m, .85); s.ink(np.abs(d - w + .002) - .0018, gold, m, .85)
        if front: border(s.ax, s.z, front, on)
        if neck: border(r - .095, s.around, neck, col & ~(on & (s.ax < front)))
        if cuff: border(s.wrist - .014 - s.t, s.arc, cuff, s.arm & (s.t < s.wrist - .012))
        if hem: border(s.z - hem, s.around, .05, s.torso)
# ---------- One function per outfit ----------
def tunic(p):
    """Long collarless shirt and trousers in one colour, gold studs."""
    k = C["colours"]; p.cloth((~p.hand & ~p.shoes & ~p.legs & (~p.arm | (p.t < p.wrist - .008))) | p.cuff, k[0], .8, .35); p.cloth(p.legs, k[1] if len(k) > 1 else k[0], .8, .35); p.cloth(p.shoes, "#17171a", .5, .5); p.seam(p.ax - .014, p.torso & p.front & (p.z > .66 * p.h)); p.buttons(.68 * p.h, p.neck[2] - .055, 5, "#d9a941", .005, .9)
    if "lurik" in C: p.printed(p.top & (p.t < p.wrist - .008), (*F.stripes(.3, .3, *C["lurik"], px=512), (.3, .3)), np.where(p.arm, p.arc, p.around), np.where(p.arm, p.t, p.z), .8); p.seam(p.ax - .014, p.torso & p.front); p.buttons(.60 * p.h, p.neck[2] - .055, 6, "#2a2019", .005)
def embroidered(p):
    tunic(p); p.edging(neck=.034, cuff=.075, front=.03, back=C["colours"][0]); p.ink(np.abs(p.z - .05 * p.h - .012) - .010, "#d9a941", p.legs, .85)
    a, b = F.tile(p.around, .085), F.tile(p.z, .085); p.ink(F.star(a, b, .016), "#d9a941", p.torso & (p.ax > .04), .85); p.ink(F.star(a, b, .007), C["colours"][0], p.torso & (p.ax > .04))
def suit(p):
    """Dark suit; the shirt area of the original photo becomes the inner shirt."""
    k = C["colours"]; inner = flat((p.raw[..., 2] - p.raw[..., 1] > .05).astype(float), 2) * p.torso; p.cloth(p.top & (p.t < p.wrist - .004), k[0], .35); p.cloth(p.legs, k[1], .35); p.cloth(p.shoes, "#141416", .5, .5); p.cloth(inner > .4, k[2], .5)
    if "tie" in C: q = p.neck[2] - p.z; p.ink(np.maximum(p.ax - np.where(q < .075, .017, .013 + (q - .075) * .10), .045 - q), C["tie"], ((inner > .3) | (p.ax < .035)) & (p.z > .67 * p.h) & p.front & p.torso)
    if "stripes" in C:
        for i in range(C["stripes"]): p.ink(np.abs(p.wrist - .035 - i * .018 - p.t) - .0055, "#d9a941", p.arm, .85)
        p.buttons(.60 * p.h, .665 * p.h, 2, "#d9a941", .008, .9, .03); p.buttons(.60 * p.h, .665 * p.h, 2, "#d9a941", .008, .9, -.03)
def shirt(p):
    k = C["colours"]; p.uniform(k[0], k[1], {"short": p.elbow - .05, "half": p.elbow + .01}.get(C.get("sleeve")), pocket=C.get("pocket", True), button=C.get("button")); f = p.torso & p.front
    if C.get("name_tag"): p.ink(p.box(-.082 * 1, p.chest - .001, .062, .015, .001), "#141416", f); p.ink(p.box(-.082, p.chest - .001, .044, .0035, .001), "#e8e4d8", f)
    if C.get("badges"): p.shoulder_badge(1, *C["badges"]); p.shoulder_badge(-1, *C["badges"][::-1])
    if C.get("flag"): p.shoulder_flag()
def camouflage(p):
    """Field uniform in an invented camouflage print, with high boots."""
    k = C["colours"]; cells = lambda n, seed: (lambda g, q: (lambda i, f: sum(g[tuple((i[..., a] + o[a]) % 32 for a in range(3))] * np.prod([f[..., a] if o[a] else 1 - f[..., a] for a in range(3)], 0) for o in np.ndindex(2, 2, 2)))(np.floor(q).astype(int), (lambda t: t * t * (3 - 2 * t))(q - np.floor(q))))(np.random.default_rng(seed).random((32, 32, 32)), np.stack([p.x * n * .75, p.y * n * .75, p.z * n * 1.3], -1) + 16)
    m = (p.top & (p.t < p.wrist - .012)) | p.legs; p.cloth(m, k[0], .8)
    for i, (n, cut) in enumerate(((13, .56), (17, .61), (23, .66))): p.ink((cut - (cells(n, i + 1) * .75 + cells(n * 2.7, i + 9) * .25)) * .06, k[1 + i], m)
    f = p.torso & p.front; p.seam(p.ax - .018, f); p.seam(p.z - p.waist, p.torso)
    for q in (-1, 1): p.seam(np.abs(p.box(q * .082, p.chest - .062, .10, .115)), f); p.seam(np.abs(p.box(q * .082, p.chest - .022, .104, .036)), f); p.ink(p.box(q * .082, p.chest + .010, .088, .018, .001), "#2a2f1e", f); p.ink(p.box(q * .082, p.chest + .010, .05, .004, .001), "#b9b08a", f)
    p.cloth(p.shoes | (p.legs & (p.z < .155 * p.h)), "#15140f", .5, .35); p.seam(p.z - .155 * p.h, p.legs); p.shoulder_flag(); p.shoulder_badge(-1, "#7d7a4e", "#2a2f1e")
def white_coat(p):
    k = C["colours"]; inner = p.torso & (flat(lum(p.raw), 3) > .52); skin = p.torso & (p.raw[..., 0] - p.raw[..., 2] > .22) & (p.raw[..., 0] > .6); p.cloth(p.top & (p.t < p.wrist - .008) & ~skin & ~inner, k[0], .45); p.cloth((p.hand | p.arm) & (p.t > p.wrist - .03) & (p.t < p.wrist + .05) & ((np.ptp(p.raw, axis=-1) < .20) | (p.raw[..., 0] < .5)), k[0], .3); p.cloth(inner & ~skin, k[2], .5); p.cloth(p.legs, k[1], .7); p.ink(p.box(-.095, p.chest - .03, .05, .016, .001), "#1f4e79", p.torso & p.front)
def bodice(p):
    """Close-fitting kebaya or blouse painted over bare arms and shoulders. neckline: depth of the V."""
    k = C["colours"]; d = C.get("neckline", .10); q = p.neck[2] - .012 - p.z; on = p.top & (p.t < p.wrist - .01); open_ = np.maximum(p.ax - np.clip(.078 * (1 - q / d), 0, .078), -q - .05) if d else p.ax * 0 + 1; rim = np.hypot(p.x, p.y - p.neck[1]) - .078; high = p.z > p.neck[2] - .035; m = on & ~(p.front & (open_ < 0) & (q < d)) & ~(high & (rim < 0))
    if d < 0: m = p.torso & (p.z < p.neck[2] + d - .02)
    p.cloth(on & ~m, C["skin"], .3); p.gloss *= 0
    p.c = p.c + (np.clip(rgb(k[0]) * DARKEN * (1 + (p.shade - 1) * np.where(p.arm, .35, .5))[..., None], 0, 1) - p.c) * p.soft(m)[..., None]; p.gloss += .25 * m
    if "lace" in C: p.printed(m, (*F.flowers(.4, .4, k[0], C["lace"], C["lace"], 8, 26, .017, 768, C.get("gold_lace", False)), (.4, .4)), np.where(p.arm, p.arc, p.around), np.where(p.arm, p.t, p.z), .5)
    trim = C.get("trim")
    if trim:
        g = .5 if trim == "#d9a941" else 0
        if d > 0: p.ink(np.abs(np.where(q < d, open_, p.ax)) - .007, trim, m & p.front & (q > -.03), g); p.ink(np.abs(rim) - .006, trim, m & high & ~p.front, g)
        else: p.ink(np.abs(p.neck[2] + d - .032 - p.z) - .010, trim, m, g)
        p.ink(np.abs(p.wrist - .018 - p.t) - .008, trim, p.arm & m, g)
    if "panel" in C: p.cloth(p.torso & p.front & (p.ax < .030) & (q > d * .72) , C["panel"], .4); p.seam(p.ax - .030, p.torso & p.front & (q > d * .72))
    p.cloth(p.legs & (p.z < .31 * p.h), C["skin"], .3); p.cloth(p.shoes, C.get("shoes", "#5a3a22"), .5, .3)
def hijab_uniform(p): k = C["colours"]; scarf = flat(((np.ptp(p.raw, axis=-1) < .10) & (lum(p.raw) > .35)).astype(float), 3) > .5; p.cloth(~p.hand & ~p.shoes & (~p.arm | (p.t < p.wrist - .008)) | p.cuff, k[0], .8); p.cloth(p.legs, k[1], .8); p.cloth(scarf & ~p.hand & ~p.shoes & ~p.legs, C["fabric"], .8); p.cloth(p.shoes, "#17171a", .5, .5); p.shoulder_badge(1, *C["badges"]); p.shoulder_badge(-1, *C["badges"][::-1])
def paint_clothes(c, G):
    p = Painter(c, G); globals()[C["paint"]](p); return np.clip(p.c, 0, 1), p.metal, p.gloss
