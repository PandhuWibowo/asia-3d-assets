"""Reads BVH motion capture (CMU) and transfers it to a skeleton that uses the MPFB 'game_engine' bone names."""
import bpy, numpy as np
from mathutils import Matrix, Vector, Quaternion

MAPS = {"pelvis": "Hips", "spine_01": "LowerBack", "spine_02": "Spine", "spine_03": "Spine1", "neck_01": "Neck1", "head": "Head"}
for s, S in (("l", "Left"), ("r", "Right")):
    MAPS.update({f"clavicle_{s}": S + "Shoulder", f"upperarm_{s}": S + "Arm", f"lowerarm_{s}": S + "ForeArm", f"hand_{s}": S + "Hand",
                 f"thigh_{s}": S + "UpLeg", f"calf_{s}": S + "Leg", f"foot_{s}": S + "Foot", f"ball_{s}": S + "ToeBase"})
CHILD = {"upperarm": "ForeArm", "lowerarm": "Hand", "thigh": "Leg", "calf": "Foot"}
C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))  # Y up -> Z up
CI = C.inverted()

def read_file(path):
    joint, stack_up, data, dt = [], [], [], 0
    row = open(path).read().split("\n"); i = 0
    while i < len(row):
        w = row[i].split(); i += 1
        if not w: continue
        if w[0] in ("ROOT", "JOINT"): joint.append({"n": w[1], "p": stack_up[-1] if stack_up else None, "ch": []})
        elif w[0] == "End": joint.append({"n": "", "p": stack_up[-1], "ch": []})
        elif w[0] == "{": stack_up.append(len(joint) - 1)
        elif w[0] == "}": stack_up.pop()
        elif w[0] == "OFFSET": joint[-1]["o"] = Vector(map(float, w[1:4]))
        elif w[0] == "CHANNELS": joint[-1]["ch"] = w[2:]
        elif w[0] == "Frame" and w[1] == "Time:": dt = float(w[2]); data = [list(map(float, b.split())) for b in row[i:] if b.strip()]; break
    return joint, data, dt

def fk(joint, value_of):
    k, W, P = 0, [], []
    for j in joint:
        R, t = Matrix.Identity(3), j["o"].copy()
        for c in j["ch"]:
            v = value_of[k]; k += 1
            if c.endswith("position"): t["XYZ".index(c[0])] = v if j["p"] is None else t["XYZ".index(c[0])] + v
            else: R = R @ Matrix.Rotation(np.radians(v), 3, c[0])
        if j["p"] is None: W.append(R); P.append(t)
        else: W.append(W[j["p"]] @ R); P.append(P[j["p"]] + W[j["p"]] @ t)
    return W, P

def extract(path, start, end, fps=30):
    """Part of a recording, seconds start..end, 30 frames per second. Frame 0 in the file is the T pose."""
    joint, data, dt = read_file(path); step = round(1 / fps / dt); id = {j["n"]: i for i, j in enumerate(joint) if j["n"]}
    a = 1 + round(start / dt); b = min(len(data), 1 + round(end / dt))
    return id, fk(joint, data[0]), [fk(joint, data[f]) for f in range(a, b, step)]

def angle_deg(id, F, G): return sum((F[0][id[n]].to_quaternion().rotation_difference(G[0][id[n]].to_quaternion()).angle) ** 2 for n in MAPS.values() if n != "Hips")

def cycle(id, clip_name, lo, hi):
    """Find a part whose end looks most like its start so it can loop."""
    best = min(((angle_deg(id, clip_name[a], clip_name[a + n]), a, n) for n in range(lo, min(hi, len(clip_name) - 1)) for a in range(0, len(clip_name) - n, 2)), key=lambda t: t[0])
    return best

def attach(rig, name, id, T, clip_name, revolve, blend_in, calm=0.5, tight=0):
    """Write an action. revolve=(start, amount) is cut out and its end blended into the start; returns the original speed (m/s)."""
    a, n = revolve; bone = rig.data.bones; rest = {b.name: b.matrix_local.to_3x3() for b in bone}
    leg = lambda P: (P[id["LeftUpLeg"]] - P[id["LeftLeg"]]).length + (P[id["LeftLeg"]] - P[id["LeftFoot"]]).length
    scale_by = ((bone["thigh_l"].head_local - bone["calf_l"].head_local).length + (bone["calf_l"].head_local - bone["foot_l"].head_local).length) / leg(T[1])
    straighten = {}
    for t, s in MAPS.items():
        A = Matrix.Identity(3); d = t.split("_")[0]
        if d in CHILD:
            direction = C @ (T[1][id[s.replace({"upperarm": "Arm", "lowerarm": "ForeArm", "thigh": "UpLeg", "calf": "Leg"}[d], CHILD[d])]] - T[1][id[s]])
            A = (bone[t].tail_local - bone[t].head_local).rotation_difference(direction).to_matrix()
        elif d == "hand": A = straighten["lowerarm_" + t[-1]]
        straighten[t] = A
    order = [b for b in bone if b.name in MAPS]; Q, root_dir = [], []
    v = sum((C @ (P[id["LeftUpLeg"]] - P[id["RightUpLeg"]]) for _, P in clip_name[a:a + n]), Vector()); facing = Matrix.Rotation(-np.arctan2(v.y, v.x), 3, "Z")
    for f in range(a, min(a + n + blend_in, len(clip_name))):
        W, P = clip_name[f]
        q = {}
        for b in order:
            s = id[MAPS[b.name]]; D = facing @ C @ (W[s] @ T[0][s].inverted()) @ CI
            # The head is damped towards the front: the recorded gaze does not match conversation partners in a game.
            if b.name in ("neck_01", "head"): D = Quaternion().slerp(D.to_quaternion(), calm).to_matrix()
            # Legs slightly closer together; soles stay flat.
            if tight and b.name[:-2] in ("thigh", "calf"): D = Matrix.Rotation(np.radians(tight if b.name[-1] == "l" else -tight), 3, "Y") @ D
            q[b.name] = (D @ straighten[b.name] @ rest[b.name]).to_quaternion()
        Q.append(q); root_dir.append(np.array(facing @ C @ P[id["Hips"]]) * scale_by)
    root_dir = np.array(root_dir); speed = np.linalg.norm((root_dir[min(n, len(root_dir) - 1)] - root_dir[0])[:2]) / (n / 30)
    # Remove forward travel, keep the sway.
    direction = (root_dir[min(n, len(root_dir) - 1)] - root_dir[0]) / n; direction[2] = 0
    root_dir -= np.outer(np.arange(len(root_dir)), direction); middle_part = root_dir[:n].mean(0); middle_part[2] = (np.array(C @ T[1][id["Hips"]]) * scale_by)[2]; root_dir -= middle_part
    for k in range(min(blend_in, len(Q) - n)):
        w = 0.5 - 0.5 * np.cos(np.pi * (k + 1) / (blend_in + 1))
        for b in Q[k]: Q[k][b] = Q[n + k][b].slerp(Q[k][b], w)
        root_dir[k] = root_dir[n + k] * (1 - w) + root_dir[k] * w
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
    old = {}
    for f in range(n + 1):
        q = Q[f % n]
        for b in order:
            pb = rig.pose.bones[b.name]; pb.rotation_mode = "QUATERNION"; p = b.parent
            Rp = q[p.name].to_matrix() if p and p.name in q else (rest[p.name] if p else Matrix.Identity(3)); rp = rest[p.name] if p else Matrix.Identity(3)
            m = ((rp.inverted() @ rest[b.name]).inverted() @ Rp.inverted() @ q[b.name].to_matrix()).to_quaternion()
            if b.name in old and old[b.name].dot(m) < 0: m.negate()
            old[b.name] = m; pb.rotation_quaternion = m; pb.keyframe_insert("rotation_quaternion", frame=f)
        pb = rig.pose.bones["pelvis"]; pb.location = rest["pelvis"].inverted() @ Vector(root_dir[f % n]); pb.keyframe_insert("location", frame=f)
        # Fingers slightly bent, not stiff like a doll.
        if f in (0, n):
            for b in bone:
                if b.name.split("_")[0] in ("index", "middle", "ring", "pinky"):
                    pb = rig.pose.bones[b.name]; pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = lashes(rig, b); pb.keyframe_insert("rotation_quaternion", frame=f)
    rig.animation_data.action = None
    return float(speed)

def lashes(rig, b):
    s = b.name[-1]; t = rig.data.bones; hand_part = t["hand_" + s]
    width = (t["index_01_" + s].head_local - t["pinky_01_" + s].head_local).normalized(); direction = (b.tail_local - b.head_local).normalized()
    # Bend axis = palm width; its sign is chosen so the fingers move towards the thumb.
    palm = width.cross(direction); thumb_part = t["thumb_03_" + s].tail_local - t["middle_01_" + s].head_local
    angle_ = 0.32 * (1 if Matrix.Rotation(0.3, 3, width) @ direction @ thumb_part > direction @ thumb_part else -1)
    R = Matrix.Rotation(angle_, 3, width); rest = b.matrix_local.to_3x3()
    return (rest.inverted() @ R @ rest).to_quaternion()
