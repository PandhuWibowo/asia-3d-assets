"""Forms for the hero characters: the build of adults of any age and height, all with the same points, and the joints of our skeleton in them. Clothes are measured and hung on them.
The base mesh and its shapes come from MakeHuman (released as CC0 by its makers); only that data is used, none of the program. This script reads the text files once and writes one small file:
    python3 tools/people/bodies.py FOLDER_WITH_MAKEHUMAN/makehuman/data tools/people/bodies.npz
Between the collarbones and the thighs every form is as plain as a tailor's dummy (dummy): nobody sees that part, clothes always cover it, and it is left out of every model.
In the file: metres, z = up, the person looks to -Y and stands on z = 0 with the feet flat."""
import json, os, sys
import numpy as np
DATA, OUT = sys.argv[1:3]; F64 = np.float64
# gender 0 = woman, 1 = man; age in years; muscle and weight -1..1 (0 = average); height in metres; more = further shapes of the base mesh with their strength
# fit = what a tailor would measure, in centimetres: the distance of the shoulder joints and the way around chest, waist, and hips. Values of Indonesian adults; the base mesh alone gives broad shoulders and narrow waists.
PEOPLE = {
    "man_slim":    dict(gender=1, age=27, muscle=-.15, weight=-.35, height=1.69, fit=dict(shoulder=34.6, chest=88, waist=73, hips=88)),
    "man_fit":     dict(gender=1, age=30, muscle=.40, weight=-.05, height=1.72, fit=dict(shoulder=36.4, chest=95, waist=77, hips=92)),
    "man_average": dict(gender=1, age=38, muscle=.05, weight=.15, height=1.68, fit=dict(shoulder=35.2, chest=92, waist=81, hips=92)),
    "man_stout":   dict(gender=1, age=48, muscle=.05, weight=.86, height=1.66, fit=dict(shoulder=35.4, chest=99, waist=93, hips=97)),
    "man_old":     dict(gender=1, age=66, muscle=-.30, weight=-.25, height=1.63, fit=dict(shoulder=33.8, chest=88, waist=80, hips=88)),
    "woman_slim":  dict(gender=0, age=26, muscle=-.10, weight=-.35, height=1.57, fit=dict(shoulder=30.2, chest=81, waist=65, hips=87)),
    "woman_average": dict(gender=0, age=36, muscle=0, weight=.10, height=1.56, fit=dict(shoulder=30.4, chest=86, waist=73, hips=92)),
    "woman_stout": dict(gender=0, age=46, muscle=0, weight=.74, height=1.55, fit=dict(shoulder=30.8, chest=94, waist=85, hips=99)),
    "woman_old":   dict(gender=0, age=66, muscle=-.25, weight=.15, height=1.52, fit=dict(shoulder=29.6, chest=86, waist=79, hips=92)),
}
# ---------------------------------------------------------------- the base mesh
def read(path):
    v, t, q, qt, groups, g = [], [], [], [], [], None
    for l in open(path):
        w = l.split()
        if not w: continue
        if w[0] == "v": v.append([float(x) for x in w[1:4]])
        elif w[0] == "vt": t.append([float(x) for x in w[1:3]])
        elif w[0] == "g": g = w[1]
        elif w[0] == "f": c = [x.split("/") for x in w[1:]]; c = c + c[-1:] * (4 - len(c)); q.append([int(x[0]) - 1 for x in c]); qt.append([int(x[1]) - 1 for x in c]); groups.append(g)
    return np.array(v), np.array(t), np.array(q), np.array(qt), np.array(groups)
V0, UV, Q, QT, G = read(f"{DATA}/3dobjs/base.obj"); BODY = G == "body"; N = Q[BODY].max() + 1
assert N == 13380, N
CACHE = {}
def shape(path):
    """One shape of the base mesh: how far every point moves."""
    if path not in CACHE:
        f = f"{DATA}/targets/{path}.target"; d = np.zeros_like(V0)
        if os.path.exists(f):
            for l in open(f):
                if l[0] == "#" or not l.strip(): continue
                i, *x = l.split(); d[int(i)] = [float(k) for k in x]
        else: MISSING.add(path)
        CACHE[path] = d
    return CACHE[path]
MISSING = set()
def ages(a):
    """How much of the four ages of the base mesh (1, 10, 25, and 90 years) a person has."""
    k = [1, 10, 25, 90]; n = ["baby", "child", "young", "old"]; i = int(np.clip(np.searchsorted(k, a) - 1, 0, 2)); t = np.clip((a - k[i]) / (k[i + 1] - k[i]), 0, 1); return [(x, w) for x, w in ((n[i], 1 - t), (n[i + 1], t)) if w > 1e-4]
def level(x, low, middle, high): return [(n, w) for n, w in ((low, max(-x, 0)), (middle, 1 - abs(x)), (high, max(x, 0))) if w > 1e-4]
def person(gender, age, muscle, weight, height, ideal=.5, more={}, fit=None):
    """The shape of one person. With fit the sliders of the base mesh for shoulders, chest, waist, and hips are moved until the measures are right."""
    if not fit: return shaped(gender, age, muscle, weight, height, ideal, more)
    have = {k: 0. for k in fit}; at = lambda h: shaped(gender, age, muscle, weight, height, ideal, {**more, **sliders(h)}); now = measured(at(have)[0])
    for _ in range(9):
        for k in fit:
            step = .2 if have[k] <= 0 else -.2; other = measured(at({**have, k: have[k] + step})[0]); slope = (other[k] - now[k]) / step; have[k] = float(np.clip(have[k] + np.clip((fit[k] - now[k]) / slope if abs(slope) > .05 else 0, -.6, .6), -1.7, 1.7)); now = measured(at(have)[0])
    print("   fitted:", {k: (round(now[k], 1), fit[k], round(have[k], 2)) for k in fit}); return at(have)
SLIDER = dict(shoulder=("measure/measure-shoulder-dist",), chest=("measure/measure-bust-circ", "measure/measure-underbust-circ"), waist=("measure/measure-waist-circ",), hips=("measure/measure-hips-circ",))
def sliders(have): return {f"{n}-{'incr' if h > 0 else 'decr'}": abs(h) for k, h in have.items() for n in SLIDER[k]}
def rope(P):
    """The way around the points P (x, y)."""
    P = sorted(map(tuple, P)); out = []
    for Q in (P, P[::-1]):
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        out += h[:-1]
    h = np.array(out); return float(np.linalg.norm(np.roll(h, -1, 0) - h, axis=1).sum()) * 100
def measured(V):
    """What a tailor measures, in centimetres."""
    J = dict(zip(BONES, joints(V)[0])); V = V[:N]; trunk = ARM < .5; z = V[:, 2]; hip, arm = J["thigh_l"][2], J["upperarm_l"][2]; tall = np.ptp(z); a = lambda h: rope(V[trunk & (np.abs(z - h) < .011 * tall / 1.6)][:, :2]); pit = float(V[(ARM > .3) & (ARM < .7) & (V[:, 0] > 0)][:, 2].min())
    return dict(shoulder=200 * abs(J["upperarm_l"][0]), chest=max(a(h) for h in np.linspace(pit - .08, pit + .01, 7)), waist=min(a(h) for h in np.linspace(hip + .05, pit - .08, 14)), hips=max(a(h) for h in np.linspace(hip - .10, hip + .07, 9)))
def shaped(gender, age, muscle, weight, height, ideal=.5, more={}):
    sexes = [(n, w) for n, w in (("female", 1 - gender), ("male", gender)) if w > 1e-4]; V = V0.copy(); tall = np.zeros_like(V0); small = np.zeros_like(V0)
    for s, a in sexes:
        for y, b in ages(age):
            V += a * b * shape(f"macrodetails/asian-{s}-{y}")
            for m, c in level(muscle, "minmuscle", "averagemuscle", "maxmuscle"):
                for w, d in level(weight, "minweight", "averageweight", "maxweight"):
                    k = a * b * c * d; V += k * shape(f"macrodetails/universal-{s}-{y}-{m}-{w}"); V += k * ideal * shape(f"macrodetails/proportions/{s}-{y}-{m}-{w}-idealproportions")
                    tall += k * shape(f"macrodetails/height/{s}-{y}-{m}-{w}-maxheight"); small += k * shape(f"macrodetails/height/{s}-{y}-{m}-{w}-minheight")
    for p, k in more.items(): V += k * shape(p)
    high = lambda W: (W[:N, 1].max() - W[:N, 1].min()) / 10; lo, hi = -1., 1.  # the base mesh counts in decimetres
    for _ in range(40): t = (lo + hi) / 2; W = V + (tall * t if t > 0 else -small * t); lo, hi = (t, hi) if high(W) < height else (lo, t)
    f = height / high(W); W = W * f / 10; W[:, 1] -= W[:N, 1].min(); return np.stack([W[:, 0], -W[:, 2], W[:, 1]], 1), t, f
# ---------------------------------------------------------------- our skeleton in it
RIG = json.load(open(f"{DATA}/rigs/default.mhskel")); WEIGHTS = json.load(open(f"{DATA}/rigs/default_weights.mhw"))["weights"]
FINGERS = dict(zip(("thumb", "index", "middle", "ring", "pinky"), range(1, 6)))
BONES = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head"] + [f"{b}_{s}" for s in "lr" for b in ("clavicle", "upperarm", "lowerarm", "hand", *(f"{f}_0{k}" for f in FINGERS for k in (1, 2, 3)), "thigh", "calf", "foot", "ball")]
def ours(b):
    """The bone of ours that a bone of the base mesh belongs to."""
    n, side = (b[:-2], "_" + b[-1].lower()) if b[-2:] in (".L", ".R") else (b, "")
    if n.startswith("finger"): f, k = n[6:].split("-"); return f"{[x for x, y in FINGERS.items() if y == int(f)][0]}_0{k}{side}"
    if n.startswith("toe"): return "ball" + side
    known = dict(root="pelvis", pelvis="pelvis", spine05="pelvis", spine04="spine_01", spine03="spine_02", spine02="spine_03", spine01="spine_03", breast="spine_03", neck01="neck_01", neck02="neck_01", neck03="neck_01", clavicle="clavicle" + side, shoulder01="clavicle" + side, upperarm01="upperarm" + side, upperarm02="upperarm" + side,
        lowerarm01="lowerarm" + side, lowerarm02="lowerarm" + side, wrist="hand" + side, upperleg01="thigh" + side, upperleg02="thigh" + side, lowerleg01="calf" + side, lowerleg02="calf" + side, foot="foot" + side); return known.get(n, "hand" + side if n.startswith("metacarpal") else "head")
W = np.zeros((N, len(BONES)))
for b, p in WEIGHTS.items():
    k = BONES.index(ours(b)); i = np.array([x[0] for x in p], int); w = np.array([x[1] for x in p], float); ok = i < N; np.add.at(W[:, k], i[ok], w[ok])
W /= np.maximum(W.sum(1, keepdims=True), 1e-9); best = np.argsort(-W, 1)[:, :4]; share = np.take_along_axis(W, best, 1); share /= share.sum(1, keepdims=True)
def joints(V):
    at = lambda k: V[RIG["joints"][k]].mean(0); H = lambda b: at(b + "____head"); T = lambda b: at(b + "____tail"); J = {}
    for s, S in (("l", ".L"), ("r", ".R")):
        J.update({f"clavicle_{s}": H("clavicle" + S), f"upperarm_{s}": H("upperarm01" + S), f"lowerarm_{s}": H("lowerarm01" + S), f"hand_{s}": H("wrist" + S), f"thigh_{s}": H("upperleg01" + S), f"calf_{s}": H("lowerleg01" + S), f"foot_{s}": H("foot" + S), f"ball_{s}": np.mean([H(f"toe{i}-1{S}") for i in (1, 2, 3)], 0)})
        J.update({f"{f}_0{k}_{s}": H(f"finger{i}-{k}{S}") for f, i in FINGERS.items() for k in (1, 2, 3)})
    hip = (J["thigh_l"] + J["thigh_r"]) / 2; J["pelvis"] = hip; J["neck_01"], J["head"] = H("neck01"), H("head"); line = np.array([hip, H("spine04"), H("spine03"), H("spine02"), H("spine01"), J["neck_01"]]); z = line[:, 2]
    for n, k in (("spine_01", .192), ("spine_02", .437), ("spine_03", .681)): h = z[0] + (z[-1] - z[0]) * k; J[n] = np.array([np.interp(h, z, line[:, i]) for i in range(3)])  # the same shares of the back as in the skeleton of our characters
    return np.array([J[b] for b in BONES]), np.array([H("eye.L"), H("eye.R")]), {b: T(b) for b in ("finger1-3.L", "finger2-3.L", "finger3-3.L", "finger4-3.L", "finger5-3.L")}
def dummy(V, J):
    """Makes the trunk of a form plain: round all the way about, without the hollows and the small shapes of a body, but as wide as before."""
    J = dict(zip(BONES, J)); V = V.copy(); E = Q[BODY]; E = np.concatenate([E[:, [i, (i + 1) % 4]] for i in range(4)]); E = E[E[:, 0] != E[:, 1]]; n = len(V); much = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]; own = lambda *b: W[:, [i for i, x in enumerate(BONES) if x.startswith(b)]].sum(1); trunk = own("pelvis", "spine", "thigh", "clavicle") * (own("upperarm", "neck", "head") < .35)
    pit = V[(ARM > .3) & (ARM < .7) & (V[:, 0] > 0)][:, 2].min(); mid = trunk * (np.abs(V[:, 0]) < .004); fork = V[(mid > .5) & (V[:, 2] < J["pelvis"][2])][:, 2].min(); step = lambda z, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((z - a) / (b - a), 0, 1)); z = V[:, 2]; full = trunk * step(z, pit + .020, pit - .025)
    for h in np.arange(fork + .004, pit + .03, .004):  # every slice is filled up to the line a tape measure would take
        k = np.flatnonzero((np.abs(z - h) <= .002) & (full > 0)); near = (np.abs(z - h) < .012) & (trunk > .5)
        if len(k) < 3 or near.sum() < 12: continue
        P = V[near][:, :2]; c = (P.min(0) + P.max(0)) / 2; a = np.linspace(0, 2 * np.pi, 181); D = np.stack([np.cos(a), np.sin(a)], 1); far = ((P - c) @ D.T).max(0); d = V[k, :2] - c; r = np.hypot(*d.T); t = np.arctan2(d[:, 1], d[:, 0]); reach = np.array([(far / np.maximum(np.cos(a - x), 1e-3))[np.cos(a - x) > .15].min() for x in t]); w = full[k] * step(h, fork, fork + .045) * .92; V[k, :2] = c + d * (1 + (np.maximum(reach, r) / np.maximum(r, 1e-6) - 1) * w)[:, None]
    soft = trunk * step(z, fork - .10, fork - .02) * step(z, pit + .030, pit - .010)
    for i in range(240): V += (soft * (.55 if i % 2 == 0 else -.565))[:, None] * (np.stack([np.bincount(np.r_[E[:, 0], E[:, 1]], np.r_[V[E[:, 1], a], V[E[:, 0], a]], n) for a in range(3)], 1) / much - V)
    return V
ARM = W[:, [i for i, b in enumerate(BONES) if b.split("_")[0] in ("upperarm", "lowerarm", "hand", *FINGERS)]].sum(1)
out = dict(quads=Q[BODY].astype(np.uint16), corners=QT[BODY].astype(np.uint16), uv=np.round(UV * 65535).astype(np.uint16), bones=np.array(BONES), bone=best.astype(np.uint8), share=np.round(share * 255).astype(np.uint8), unit=np.array(6.5e-5))
for name, p in PEOPLE.items():
    V, t, f = person(**p); J, eyes, _ = joints(V); before = measured(V); V[:N] = dummy(V[:N], J); print("   as a dummy:", {k: (round(before[k], 1), round(v, 1)) for k, v in measured(V).items()}); assert np.abs(V[:N]).max() < 6.5e-5 * 32767, np.abs(V[:N]).max(); out[name] = np.round(V[:N] / 6.5e-5).astype(np.int16); out[name + "_joints"] = J.astype(np.float32); out[name + "_eyes"] = eyes.astype(np.float32)
    head = V[:N][:, 2].max() - V[:N][W[:, BONES.index("head")] > .9][:, 2].min(); print(f"{name:14s} height slider {t:+.2f} rest {f:.4f}  hip {J[0][2]:.3f} head bone {J[5][2]:.3f} eyes {eyes[0].round(3)} apart {eyes[0][0] - eyes[1][0]:.4f} head {head:.3f} m = 1/{p['height'] / head:.1f}")
print("no such shape:", len(MISSING), sorted(MISSING)[:6]); np.savez_compressed(OUT, **out); print("BODIES written", OUT, f"{os.path.getsize(OUT) / 1e6:.1f} MB")
