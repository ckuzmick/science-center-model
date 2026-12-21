"""Pedestrians for the Science Center model.

  blender -b -P sc_people.py [-- name ...]   builds assets/ppl_<variant>.blend (one collection each, feet on z=0 at the
                                             origin, facing +X; seated figures have the hip joint above the origin)
  placements(SITE, SITE_DATA)                pure-python crowd layout -> [(asset, x, y, None, scale, rot, z), ...]

Bodies are signed-distance sculptures: a posed skeleton (gait curves for walkers, contrapposto / phone / coffee / chat
poses for standers, chair / bench / lawn sitters) drives anatomically proportioned round cones and ellipsoids (pelvis,
buttocks, rib cage, trapezius, deltoids, biceps, calves, skull, jaw, nose, brow, ears ...) blended with smooth unions;
garments are offset shells of the body cut at hems (sleeves, collars, waistbands, rolled cuffs, skirts, open jackets),
shoes have proud soles, hair is a shaped cap / long / ponytail / bun / curls; backpacks, totes, phones and cups.
The field is meshed with OpenVDB (convertToPolygons), decimated to <= ~22k faces, and every garment gets its own
material whose colour comes from Object Info > Random through realistic palettes, so 24 meshes give hundreds of looks."""
import math, os, random, json

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

# ====================================================================================== variants
# kind: walk / stand / sit_chair / sit_bench / sit_ground ; pose details in 'pose'
VARIANTS = [
    # --- walkers (several gait phases) ---
    dict(name="ppl_walk_m1", H=1.78, sex="m", build=1.00, pose=("walk", 0.05), top="tee", bottom="jeans", shoes="sneaker", hair="short", acc=["backpack"]),
    dict(name="ppl_walk_f1", H=1.65, sex="f", build=0.95, pose=("walk", 0.55), top="tee", bottom="shorts", shoes="sneaker", hair="pony", acc=["tote_L"]),
    dict(name="ppl_walk_m2", H=1.83, sex="m", build=1.12, pose=("walk", 0.30), top="shirt", bottom="chinos", shoes="leather", hair="short", acc=["phone_R"]),
    dict(name="ppl_walk_f2", H=1.68, sex="f", build=0.92, pose=("walk", 0.80), top="tee", bottom="skirt", shoes="flat", hair="long", acc=["crossbody"]),
    dict(name="ppl_walk_m3", H=1.74, sex="m", build=0.95, pose=("walk", 0.62), top="jacket", bottom="jeans", shoes="sneaker", hair="curly", acc=["backpack"]),
    dict(name="ppl_walk_f3", H=1.60, sex="f", build=1.08, pose=("walk", 0.15), top="long", bottom="jeans", shoes="sneaker", hair="bun", acc=["cup_R"]),
    dict(name="ppl_walk_m4", H=1.76, sex="m", build=1.20, pose=("walk", 0.42), top="tee", bottom="shorts", shoes="sneaker", hair="bald", acc=["cap"]),
    dict(name="ppl_walk_f4", H=1.71, sex="f", build=0.90, pose=("walk", 0.92), top="dress", bottom=None, shoes="flat", hair="bob", acc=["tote_L"]),
    dict(name="ppl_walk_m5", H=1.70, sex="m", build=0.98, pose=("walk", 0.72), top="hoodie", bottom="pants", shoes="sneaker", hair="short", acc=["backpack"]),
    dict(name="ppl_walk_f5", H=1.63, sex="f", build=1.00, pose=("walk", 0.35), top="jacket", bottom="pants", shoes="boot", hair="long", acc=["phone_R"]),
    dict(name="ppl_walk_m6", H=1.80, sex="m", build=1.05, pose=("walk", 0.88), top="long", bottom="chinos", shoes="leather", hair="grey", acc=["crossbody"]),
    dict(name="ppl_walk_k1", H=1.22, sex="k", build=1.00, pose=("walk", 0.25), top="tee", bottom="shorts", shoes="sneaker", hair="short", acc=[]),
    # --- standers ---
    dict(name="ppl_stand_m1", H=1.79, sex="m", build=1.02, pose=("stand", "phone"), top="tee", bottom="jeans", shoes="sneaker", hair="short", acc=["backpack"]),
    dict(name="ppl_stand_f1", H=1.66, sex="f", build=0.95, pose=("stand", "cup"), top="jacket", bottom="jeans", shoes="boot", hair="long", acc=["crossbody"]),
    dict(name="ppl_stand_m2", H=1.75, sex="m", build=1.10, pose=("stand", "pockets"), top="shirt", bottom="chinos", shoes="leather", hair="grey", acc=[]),
    dict(name="ppl_stand_f2", H=1.62, sex="f", build=0.98, pose=("stand", "talk"), top="tee", bottom="skirt", shoes="sneaker", hair="pony", acc=["tote_L"]),
    dict(name="ppl_stand_m3", H=1.82, sex="m", build=0.95, pose=("stand", "relaxed"), top="hoodie", bottom="shorts", shoes="sneaker", hair="curly", acc=["cap"]),
    dict(name="ppl_stand_f3", H=1.69, sex="f", build=1.05, pose=("stand", "phone"), top="dress", bottom=None, shoes="flat", hair="bun", acc=[]),
    dict(name="ppl_stand_k1", H=1.05, sex="k", build=1.00, pose=("stand", "relaxed"), top="tee", bottom="pants", shoes="sneaker", hair="bob", acc=[]),
    # --- sitters ---
    dict(name="ppl_sit_chair_m1", H=1.77, sex="m", build=1.05, pose=("sit_chair", "table"), top="tee", bottom="jeans", shoes="sneaker", hair="short", acc=[]),
    dict(name="ppl_sit_chair_f1", H=1.64, sex="f", build=0.95, pose=("sit_chair", "phone"), top="long", bottom="skirt", shoes="flat", hair="long", acc=[]),
    dict(name="ppl_sit_chair_m2", H=1.73, sex="m", build=1.00, pose=("sit_chair", "cup"), top="jacket", bottom="chinos", shoes="leather", hair="curly", acc=[]),
    dict(name="ppl_sit_bench_f1", H=1.67, sex="f", build=1.00, pose=("sit_bench", "phone"), top="tee", bottom="jeans", shoes="sneaker", hair="pony", acc=[]),
    dict(name="ppl_sit_bench_m1", H=1.80, sex="m", build=1.10, pose=("sit_bench", "relaxed"), top="shirt", bottom="pants", shoes="leather", hair="grey", acc=[]),
    dict(name="ppl_sit_ground_f1", H=1.65, sex="f", build=0.95, pose=("sit_ground", "lean"), top="tee", bottom="shorts", shoes="sneaker", hair="long", acc=[]),
    dict(name="ppl_sit_ground_m1", H=1.78, sex="m", build=1.00, pose=("sit_ground", "knees"), top="tee", bottom="jeans", shoes="sneaker", hair="short", acc=[]),
]
SEAT_CHAIR = 0.395       # outdoor_table_chair_set_01 seat top (ray-cast)
SEAT_BENCH = 0.652       # painted_wooden_bench seat top (ray-cast; a tall hall bench)


# ====================================================================================== library builder (bpy)
def build_library(names=None):
    import numpy as np, bpy, bmesh, time
    import pyopenvdb as vdb

    # ---------------------------------------------------------------- linear algebra
    def Rx(a):
        c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    def Ry(a):
        c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    def Rz(a):
        c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    D = math.radians
    def nrm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
    def frame_from(xa, za):                       # orthonormal frame with x along xa, z close to za
        x = nrm(xa); y = nrm(np.cross(za, x)); z = np.cross(x, y); return np.stack([x, y, z], 1)

    # ---------------------------------------------------------------- primitive SDFs (broadcasting X, Y, Z)
    def sd_roundcone(X, Y, Z, a, b, r1, r2):
        ba = b - a; l2 = float(ba @ ba); rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1.0 / l2
        px, py, pz = X - a[0], Y - a[1], Z - a[2]
        y = px * ba[0] + py * ba[1] + pz * ba[2]; z = y - l2
        qx, qy, qz = px * l2 - ba[0] * y, py * l2 - ba[1] * y, pz * l2 - ba[2] * y
        x2 = qx * qx + qy * qy + qz * qz; y2 = y * y * l2; z2 = z * z * l2
        k = math.copysign(1, rr) * rr * rr * x2
        d3 = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1
        d1 = np.sqrt(x2 + z2) * il2 - r2
        d2 = np.sqrt(x2 + y2) * il2 - r1
        return np.where(np.sign(z) * a2 * z2 > k, d1, np.where(np.sign(y) * a2 * y2 < k, d2, d3))
    def local(X, Y, Z, c, R):
        px, py, pz = X - c[0], Y - c[1], Z - c[2]
        return (px * R[0, 0] + py * R[1, 0] + pz * R[2, 0], px * R[0, 1] + py * R[1, 1] + pz * R[2, 1], px * R[0, 2] + py * R[1, 2] + pz * R[2, 2])
    def sd_ellipsoid(X, Y, Z, c, R, r):
        u, v, w = local(X, Y, Z, c, R)
        k0 = np.sqrt((u / r[0]) ** 2 + (v / r[1]) ** 2 + (w / r[2]) ** 2)
        k1 = np.sqrt((u / r[0] ** 2) ** 2 + (v / r[1] ** 2) ** 2 + (w / r[2] ** 2) ** 2)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)
    def sd_roundbox(X, Y, Z, c, R, h, rad):
        u, v, w = local(X, Y, Z, c, R)
        qx, qy, qz = np.abs(u) - (h[0] - rad), np.abs(v) - (h[1] - rad), np.abs(w) - (h[2] - rad)
        out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
        return out + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - rad
    def sd_torus(X, Y, Z, c, R, Rr, r):
        u, v, w = local(X, Y, Z, c, R)
        return np.sqrt((np.sqrt(u * u + v * v) - Rr) ** 2 + w * w) - r
    def sd_cyl(X, Y, Z, c, R, r, h, rad=0.002):         # rounded capped cylinder along local z, centre c, half height h
        u, v, w = local(X, Y, Z, c, R)
        dx = np.sqrt(u * u + v * v) - (r - rad); dy = np.abs(w) - (h - rad)
        return np.minimum(np.maximum(dx, dy), 0) + np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2) - rad
    def smin(a, b, k):
        if k <= 0: return np.minimum(a, b)
        h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
        return b * (1 - h) + a * h - k * h * (1 - h)
    def smax(a, b, k):
        return -smin(-a, -b, k)

    class P:                                           # one primitive
        def __init__(s, kind, *a, tag="", k=None, cuts=(), sub=False):
            s.kind, s.a, s.tag, s.k, s.cuts, s.sub = kind, a, tag, k, list(cuts), sub
        def infl(s, t, tag=None, cuts=None, k="keep"):
            a = s.a
            if s.kind == "rc": a = (a[0], a[1], a[2] + t, a[3] + t)
            elif s.kind == "el": a = (a[0], a[1], np.asarray(a[2]) + t)
            elif s.kind == "rb": a = (a[0], a[1], np.asarray(a[2]) + t, a[3] + t)
            elif s.kind == "cyl": a = (a[0], a[1], a[2] + t, a[3] + t)
            elif s.kind == "tor": a = (a[0], a[1], a[2], a[3] + t)
            return P(s.kind, *a, tag=tag if tag is not None else s.tag, k=s.k if k == "keep" else k, cuts=cuts if cuts is not None else s.cuts)
        def d(s, X, Y, Z):
            a = s.a
            if s.kind == "rc": r = sd_roundcone(X, Y, Z, *a)
            elif s.kind == "el": r = sd_ellipsoid(X, Y, Z, *a)
            elif s.kind == "rb": r = sd_roundbox(X, Y, Z, *a)
            elif s.kind == "tor": r = sd_torus(X, Y, Z, *a)
            elif s.kind == "cyl": r = sd_cyl(X, Y, Z, *a)
            for (c, n) in s.cuts:                       # keep the side (p - c).n <= 0
                r = np.maximum(r, (X - c[0]) * n[0] + (Y - c[1]) * n[1] + (Z - c[2]) * n[2])
            return r
        def aabb(s):
            a = s.a
            if s.kind == "rc":
                lo = np.minimum(a[0] - a[2], a[1] - a[3]); hi = np.maximum(a[0] + a[2], a[1] + a[3])
            elif s.kind == "el":
                R, r = a[1], np.asarray(a[2]); e = np.abs(R) @ r; lo, hi = a[0] - e, a[0] + e
            elif s.kind == "rb":
                R, h = a[1], np.asarray(a[2]); e = np.abs(R) @ h; lo, hi = a[0] - e, a[0] + e
            elif s.kind == "tor":
                e = np.full(3, a[2] + a[3]); lo, hi = a[0] - e, a[0] + e
            elif s.kind == "cyl":
                e = np.full(3, math.hypot(a[2], a[3])); lo, hi = a[0] - e, a[0] + e
            return lo, hi
    def EL(c, R, r, **kw): return P("el", np.asarray(c, float), np.asarray(R, float), np.asarray(r, float), **kw)
    def RC(a, b, r1, r2, **kw): return P("rc", np.asarray(a, float), np.asarray(b, float), float(r1), float(r2), **kw)
    def SP(c, r, **kw): return P("el", np.asarray(c, float), np.eye(3), np.array([r, r, r], float), **kw)
    def RB(c, R, h, rad, **kw): return P("rb", np.asarray(c, float), np.asarray(R, float), np.asarray(h, float), float(rad), **kw)

    class G:                                           # a material group: smooth union of primitives, cuts, noise
        def __init__(s, name, mat, k=0.0, prims=(), cuts=(), noise=0.0, nfreq=30.0, seed=0, hem=None):
            s.name, s.mat, s.k, s.prims, s.cuts, s.noise, s.nfreq, s.seed, s.hem = name, mat, k, list(prims), list(cuts), noise, nfreq, seed, hem

    # ---------------------------------------------------------------- skeleton & pose
    def gait(t):
        """Sagittal joint angles (deg) for one leg at gait phase t (0 = heel strike), after Winter's normative curves."""
        def per(keys, t):
            t %= 1.0
            ks = keys + [(keys[0][0] + 1.0, keys[0][1])]
            for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
                if t0 <= t <= t1:
                    u = (t - t0) / (t1 - t0); u = u * u * (3 - 2 * u); return v0 + (v1 - v0) * u
            return keys[0][1]
        hip = per([(0.0, 28), (0.15, 22), (0.5, -11), (0.62, -4), (0.85, 32)], t)
        knee = per([(0.0, 4), (0.14, 17), (0.40, 4), (0.62, 40), (0.72, 60), (0.90, 15)], t)
        ank = per([(0.0, 0), (0.08, -6), (0.42, 10), (0.62, -18), (0.75, 0)], t)
        return hip, knee, ank

    def pose_angles(spec):
        kind, var = spec["pose"]; rnd = random.Random(spec["name"])
        A = dict(pel_yaw=0, pel_pitch=0, pel_roll=0, tor_yaw=0, tor_pitch=D(2), tor_roll=0, head_yaw=0, head_pitch=0, head_roll=0,
                 shift=(0.0, 0.0), sit=None, plant=())
        for s in "LR":
            A["hip_fl_" + s] = 0; A["hip_ab_" + s] = D(3); A["hip_rot_" + s] = 0; A["knee_" + s] = D(3); A["foot_e_" + s] = None
            A["splay_" + s] = D(7); A["sh_fl_" + s] = D(4); A["sh_ab_" + s] = D(7); A["sh_rot_" + s] = D(15); A["elbow_" + s] = D(12)
            A["wrist_" + s] = D(5); A["hand_" + s] = "relaxed"
        if kind == "walk":
            ph = var
            for s, off in (("R", 0.0), ("L", 0.5)):
                h, k, a = gait(ph + off)
                A["hip_fl_" + s] = D(h); A["knee_" + s] = D(k); A["ank_" + s] = D(a); A["hip_ab_" + s] = D(1.5)
                A["splay_" + s] = D(6)
                hs, _, _ = gait(ph + off + 0.5)               # arm swings with the opposite leg
                A["sh_fl_" + s] = D(0.55 * (hs - 9)); A["elbow_" + s] = D(14 + max(0, 0.6 * (hs - 9)))
                A["sh_ab_" + s] = D(8)
            hR = gait(ph)[0]; hL = gait(ph + 0.5)[0]
            A["pel_yaw"] = D(0.22 * (hR - hL) * 0.5) * -1    # pelvis rotates forward with the swinging leg
            A["tor_yaw"] = -A["pel_yaw"] * 0.8
            A["tor_pitch"] = D(4); A["head_pitch"] = D(-3)
            A["pel_roll"] = D(2.5 * math.sin(2 * math.pi * ph))
            A["walk"] = True
        elif kind == "stand":
            w = rnd.choice("LR"); o = "R" if w == "L" else "L"
            A["pel_roll"] = D(4 if w == "R" else -4); A["shift"] = (0.0, (-0.025 if w == "R" else 0.025))
            A["tor_roll"] = -A["pel_roll"] * 0.6
            A["hip_ab_" + w] = D(1); A["knee_" + w] = D(2)
            A["hip_fl_" + o] = D(8); A["knee_" + o] = D(14); A["hip_ab_" + o] = D(7); A["splay_" + o] = D(16); A["hip_rot_" + o] = D(10)
            A["plant"] = (w, o)
            A["head_yaw"] = D(rnd.uniform(-20, 20))
            if var == "phone":
                for s in "LR":
                    A["sh_fl_" + s] = D(22); A["sh_ab_" + s] = D(6); A["sh_rot_" + s] = D(38); A["elbow_" + s] = D(98); A["wrist_" + s] = D(-10)
                A["hand_R"] = "phone"; A["hand_L"] = "hold"; A["head_pitch"] = D(28); A["head_yaw"] = 0; A["tor_pitch"] = D(6)
            elif var == "cup":
                A["sh_fl_R"] = D(12); A["sh_ab_R"] = D(10); A["sh_rot_R"] = D(25); A["elbow_R"] = D(92); A["hand_R"] = "cup"
            elif var == "pockets":
                for s in "LR":
                    A["sh_fl_" + s] = D(-6); A["sh_ab_" + s] = D(14); A["sh_rot_" + s] = D(10); A["elbow_" + s] = D(38); A["wrist_" + s] = D(0)
                    A["hand_" + s] = "pocket"
            elif var == "talk":
                A["sh_fl_R"] = D(25); A["sh_ab_R"] = D(14); A["sh_rot_R"] = D(30); A["elbow_R"] = D(78); A["wrist_R"] = D(-25); A["hand_R"] = "open"
                A["head_yaw"] = D(12); A["head_pitch"] = D(-4)
        elif kind == "sit_chair" or kind == "sit_bench":
            seat = SEAT_CHAIR if kind == "sit_chair" else SEAT_BENCH
            A["sit"] = seat; A["pel_pitch"] = D(-12); A["tor_pitch"] = D(-2 if var != "table" else 8)
            for s in "LR":
                A["hip_ab_" + s] = D(7); A["splay_" + s] = D(10); A["hip_rot_" + s] = D(4)
                A["sh_fl_" + s] = D(20); A["sh_ab_" + s] = D(10); A["sh_rot_" + s] = D(30); A["elbow_" + s] = D(55)
            A["plant"] = ("L", "R")
            if var == "table":
                for s in "LR":
                    A["sh_fl_" + s] = D(38); A["sh_rot_" + s] = D(40); A["elbow_" + s] = D(75); A["wrist_" + s] = D(-10)
            elif var == "phone":
                for s in "LR":
                    A["sh_fl_" + s] = D(20); A["sh_rot_" + s] = D(40); A["elbow_" + s] = D(100)
                A["hand_R"] = "phone"; A["hand_L"] = "hold"; A["head_pitch"] = D(30)
            elif var == "cup":
                A["sh_fl_R"] = D(25); A["sh_rot_R"] = D(30); A["elbow_R"] = D(105); A["hand_R"] = "cup"
                A["sh_fl_L"] = D(30); A["sh_rot_L"] = D(45); A["elbow_L"] = D(65)
            elif var == "relaxed":
                for s in "LR":
                    A["sh_fl_" + s] = D(18); A["sh_rot_" + s] = D(35); A["elbow_" + s] = D(50)
                A["head_yaw"] = D(-15)
        elif kind == "sit_ground":
            A["sit"] = 0.0
            if var == "lean":                                   # legs out, leaning back on the hands
                A["pel_pitch"] = D(-25); A["tor_pitch"] = D(-22)
                for s in "LR":
                    A["sh_fl_" + s] = D(-38); A["sh_ab_" + s] = D(14); A["sh_rot_" + s] = D(-10); A["elbow_" + s] = D(5); A["wrist_" + s] = D(-70)
                    A["hip_ab_" + s] = D(6); A["splay_" + s] = D(18)
                A["knee_L"] = D(25); A["knee_R"] = D(70); A["head_pitch"] = D(10)
                A["groundleg"] = True
            else:                                               # knees up, forearms on the knees
                A["pel_pitch"] = D(-20); A["tor_pitch"] = D(12)
                for s in "LR":
                    A["knee_" + s] = D(115); A["hip_ab_" + s] = D(12); A["splay_" + s] = D(10)
                    A["sh_fl_" + s] = D(50); A["sh_ab_" + s] = D(8); A["sh_rot_" + s] = D(35); A["elbow_" + s] = D(35)
                A["groundleg"] = True
        return A

    def skeleton(spec, A):
        H = spec["H"]; sex = spec["sex"]; kid = sex == "k"; fem = sex == "f"
        sH = H / 1.75
        fh = 0.495 if kid else 0.52                        # hip joint height / H
        fw = 0.585 if kid else 0.605                       # waist
        fs = 0.79 if kid else 0.815                        # shoulder joint
        fn = 0.81 if kid else 0.835                        # neck base
        ah = 0.045 * H
        Lt = 0.49 * (fh * H - ah); Ls = 0.51 * (fh * H - ah)
        Lu = (0.180 if kid else 0.186) * H; Lf = (0.140 if kid else 0.146) * H; Lh = 0.105 * H
        hw = (0.055 if fem else 0.05) * H                  # hip joint half spacing
        sw = (0.087 if fem else 0.095) * H * (0.95 if kid else 1.0)
        J = dict(H=H, sH=sH, ah=ah, Lt=Lt, Ls=Ls, Lu=Lu, Lf=Lf, Lh=Lh, fem=fem, kid=kid)
        Rp = Rz(A["pel_yaw"]) @ Ry(A["pel_pitch"]) @ Rx(A["pel_roll"])
        Rt = Rz(A["tor_yaw"]) @ Ry(A["tor_pitch"]) @ Rx(A["tor_roll"])
        Rh = Rt @ Rz(A["head_yaw"]) @ Ry(A["head_pitch"]) @ Rx(A["head_roll"])
        J.update(Rp=Rp, Rt=Rt, Rh=Rh)
        P0 = np.array([A["shift"][0], A["shift"][1], fh * H])
        def legs(P0):
            for s, sg in (("L", 1), ("R", -1)):
                hip = P0 + Rp @ np.array([0, sg * hw, 0])
                fl, ab, kn = A["hip_fl_" + s], A["hip_ab_" + s], A["knee_" + s]
                Ry_yaw = Rz(A["pel_yaw"] + sg * A["hip_rot_" + s])
                if A.get("sit") is not None or A.get("groundleg"): Ry_yaw = Rz(A["pel_yaw"] + sg * A["hip_rot_" + s])
                Mt = Ry_yaw @ Rx(sg * ab) @ Ry(-fl); Ms = Ry_yaw @ Rx(sg * ab) @ Ry(-(fl - kn))
                knee = hip + Lt * (Mt @ np.array([0, 0, -1.0])); ank = knee + Ls * (Ms @ np.array([0, 0, -1.0]))
                a_s = fl - kn
                e = A["foot_e_" + s]
                if e is None: e = a_s + A.get("ank_" + s, 0.0) if A.get("walk") else 0.0
                if A.get("sit") is not None and not A.get("groundleg"): e = 0.0
                if A.get("groundleg"): e = a_s + D(-20)
                Rf = Rz(A["pel_yaw"] + sg * (A["splay_" + s] + A["hip_rot_" + s])) @ Ry(-e)
                J["hip" + s], J["knee" + s], J["ank" + s], J["Rf" + s], J["Mt" + s], J["Ms" + s] = hip, knee, ank, Rf, Mt, Ms
        def sole_min():
            m = 1e9
            for s in "LR":
                for fx in (-0.06, 0.20):
                    p = J["ank" + s] + J["Rf" + s] @ (np.array([fx * sH, 0, -ah]))
                    m = min(m, p[2])
            return m
        if A.get("sit") is not None and not A.get("groundleg"):
            seat = A["sit"]; P0[2] = seat + 0.088 * sH
            # find thigh flexion / knee so the feet just reach the floor (perch on tall seats)
            for s in "LR":
                best = None
                for fl in np.linspace(D(92), D(35), 40):
                    for kn in np.linspace(D(60), D(115), 45):
                        A["hip_fl_" + s], A["knee_" + s] = fl, kn
                        legs(P0)
                        p = J["ank" + s] + J["Rf" + s] @ np.array([0.0, 0, -ah])
                        err = abs(p[2] - 0.0) + 0.15 * abs(fl - D(85)) + 0.05 * abs(kn - D(95))
                        if best is None or err < best[0]: best = (err, fl, kn)
                A["hip_fl_" + s], A["knee_" + s] = best[1], best[2]
            legs(P0)
        elif A.get("groundleg"):
            P0[2] = 0.095 * sH
            for s in "LR":
                A["hip_fl_" + s] = D(80) if A["knee_" + s] < D(90) else D(105)
            for s in "LR":
                if A["knee_" + s] > D(90): A["hip_fl_" + s] = D(118)
            legs(P0)
            for s in "LR":                                   # drop the heel onto the ground
                if J["ank" + s][2] > ah:
                    pass
        else:
            legs(P0); P0[2] -= sole_min(); legs(P0)
            for _ in range(3):                                 # plant the free foot (standing)
                for s in A.get("plant", ())[1:2]:
                    best = None
                    for kn in np.linspace(0, D(40), 41):
                        A["knee_" + s] = kn; A["hip_fl_" + s] = D(3) + kn * 0.45
                        legs(P0)
                        mz = min((J["ank" + s] + J["Rf" + s] @ np.array([fx * sH, 0, -ah]))[2] for fx in (-0.06, 0.2))
                        if best is None or abs(mz) < best[0]: best = (abs(mz), kn)
                    A["knee_" + s] = best[1]; A["hip_fl_" + s] = D(3) + best[1] * 0.45
                legs(P0); P0[2] -= sole_min(); legs(P0)
        J["P0"] = P0
        L = P0 + Rp @ np.array([0, 0, (fw - fh) * H]); J["L"] = L
        J["N"] = L + Rt @ (np.array([-0.022 * sH, 0, (fn - fw) * H]))
        J["Oh"] = J["N"] + Rt @ np.array([0.02 * sH, 0, 0.03 * H])
        for s, sg in (("L", 1), ("R", -1)):
            S = L + Rt @ np.array([-0.012 * sH, sg * sw, (fs - fw) * H])
            Mu = Rt @ Rx(sg * A["sh_ab_" + s]) @ Ry(-A["sh_fl_" + s]) @ Rz(-sg * A["sh_rot_" + s])
            E = S + Lu * (Mu @ np.array([0, 0, -1.0]))
            Mf = Mu @ Ry(-A["elbow_" + s]); W = E + Lf * (Mf @ np.array([0, 0, -1.0]))
            Mh = Mf @ Ry(-A["wrist_" + s])
            J["sh" + s], J["el" + s], J["wr" + s], J["Mu" + s], J["Mf" + s], J["Mh" + s] = S, E, W, Mu, Mf, Mh
        return J

    # ---------------------------------------------------------------- anatomy
    def body(spec, J):
        """Skin primitives (tagged by region) for the posed skeleton."""
        sH = J["sH"]; fem, kid = J["fem"], J["kid"]; b = spec["build"]
        Rp, Rt, Rh = J["Rp"], J["Rt"], J["Rh"]; P0, L = J["P0"], J["L"]
        g = sH * (0.9 + 0.1 * b)                           # girth scale
        wl = sH * b ** 0.5                                 # lateral scale for soft tissue
        pr = []
        def tp(v): return P0 + Rp @ (np.asarray(v) * np.array([sH, 1, sH]))
        def tt(v): return L + Rt @ (np.asarray(v) * np.array([sH, 1, sH]))
        hipw = (0.175 if fem else 0.158) * wl
        # pelvis block + buttocks + lower belly
        pr.append(EL(tp([-0.008, 0, 0.055]), Rp, [0.108 * g, hipw, 0.125 * sH], tag="pelvis"))
        for sg in (1, -1):
            pr.append(EL(tp([-0.052, sg * 0.062 * wl / sH, -0.025]), Rp, [(0.075 if fem else 0.066) * g, (0.084 if fem else 0.074) * wl, 0.09 * sH], tag="pelvis"))
            pr.append(EL(tp([0.0, sg * 0.105 * wl / sH, -0.03]), Rp, [0.075 * g, 0.06 * wl, 0.09 * sH], tag="pelvis"))       # hip / trochanter mass
        # abdomen / waist
        waist_w = (0.128 if fem else 0.142) * wl
        pr.append(EL(tt([0.004, 0, 0.03]), Rt, [0.098 * g * (b ** 0.8), waist_w, 0.12 * sH], tag="torso"))
        if b > 1.05:
            pr.append(EL(tt([0.035 * b, 0, 0.0]), Rt, [0.08 * g * b, 0.12 * wl, 0.1 * sH], tag="torso"))
        # rib cage / chest
        chw = (0.138 if fem else 0.158) * wl
        pr.append(EL(tt([-0.002, 0, 0.195]), Rt @ Ry(D(-4)), [0.105 * g, chw, 0.165 * sH], tag="torso"))
        pr.append(EL(tt([-0.016, 0, 0.29]), Rt, [0.082 * g, chw * 0.98, 0.07 * sH], tag="torso"))         # upper chest / shoulder girdle
        if not fem and not kid:
            for sg in (1, -1):                                                                      # pectorals
                pr.append(EL(tt([0.055, sg * 0.065, 0.245]), Rt @ Rx(sg * D(-12)), [0.05 * g, 0.075 * sH, 0.055 * sH], tag="torso"))
                pr.append(EL(tt([-0.06, sg * 0.075, 0.23]), Rt, [0.05 * g, 0.075 * sH, 0.11 * sH], tag="torso"))   # lats / scapula
        if fem:
            for sg in (1, -1):                                                                      # bust
                pr.append(EL(tt([0.07, sg * 0.058, 0.215]), Rt @ Rx(sg * D(-10)) @ Ry(D(20)), [0.058 * g, 0.064 * sH, 0.06 * sH], tag="torso"))
                pr.append(EL(tt([-0.055, sg * 0.07, 0.235]), Rt, [0.045 * g, 0.07 * sH, 0.1 * sH], tag="torso"))
        # trapezius / neck
        Nb = J["N"]
        for sg in (1, -1):
            S = J["sh" + ("L" if sg > 0 else "R")]
            pr.append(RC(Nb + Rt @ np.array([-0.012 * sH, 0, 0.035 * sH]), S + Rt @ np.array([-0.012 * sH, -sg * 0.035 * sH, 0.008 * sH]), 0.045 * g, 0.03 * g, tag="torso"))
        pr.append(RC(Nb - Rt @ np.array([0, 0, 0.03 * sH]), J["Oh"] + Rh @ np.array([-0.01 * sH, 0, 0.03 * sH]), (0.062 if not fem else 0.053) * g, (0.056 if not fem else 0.047) * g, tag="neck"))
        # arms
        for s, sg in (("L", 1), ("R", -1)):
            S, E, W = J["sh" + s], J["el" + s], J["wr" + s]; Mu, Mf, Mh = J["Mu" + s], J["Mf" + s], J["Mh" + s]
            ar = (0.88 if fem else 1.0) * g * (0.92 + 0.08 * b)
            pr.append(EL(S + Mu @ np.array([0.0, sg * 0.004 * sH, -0.04 * sH]), Mu, [0.047 * ar, 0.047 * ar, 0.072 * sH], tag="ua" + s))    # deltoid
            M1 = S + (E - S) * 0.45
            pr.append(RC(S + (E - S) * 0.1, M1 + Mu @ np.array([0.006 * sH, 0, 0]), 0.046 * ar, 0.044 * ar, tag="ua" + s))
            pr.append(RC(M1 + Mu @ np.array([0.006 * sH, 0, 0]), E, 0.044 * ar, 0.035 * ar, tag="ua" + s))
            F1 = E + (W - E) * 0.3
            pr.append(RC(E, F1, 0.037 * ar, 0.04 * ar, tag="fa" + s))
            pr.append(RC(F1, W, 0.04 * ar, 0.026 * ar, tag="fa" + s))
            # hand: palm, finger mitt, thumb
            hs = (0.92 if fem else 1.0) * sH * (1.08 if kid else 1.0)
            hd = Mh @ np.array([0, 0, -1.0]); lat = Mh @ np.array([0, sg * 1.0, 0]); fwd = Mh @ np.array([1.0, 0, 0])
            Rhand = np.stack([fwd, lat, -hd], 1)          # local x = palm front, y = lateral, z = up the arm
            hk = spec["_hands"].get(s, "relaxed")
            pr.append(EL(W + hd * 0.045 * hs, Rhand, [0.017 * hs, 0.043 * hs, 0.05 * hs], tag="hand" + s))
            if hk in ("phone", "cup", "hold", "pocket"):
                tipd = nrm(hd * 0.4 + fwd * 0.9)
                pr.append(RC(W + hd * 0.08 * hs, W + hd * 0.1 * hs + tipd * 0.045 * hs, 0.02 * hs, 0.015 * hs, tag="hand" + s))
            else:
                tipd = nrm(hd + fwd * (0.35 if hk == "relaxed" else 0.05))
                pr.append(RC(W + hd * 0.08 * hs, W + hd * 0.08 * hs + tipd * 0.075 * hs, 0.019 * hs, 0.011 * hs, tag="hand" + s))
            th0 = W + hd * 0.03 * hs + fwd * 0.018 * hs - lat * 0.012 * hs
            pr.append(RC(th0, th0 + nrm(hd + fwd * 0.9 - lat * 0.3) * 0.05 * hs, 0.013 * hs, 0.009 * hs, tag="hand" + s))
        # legs
        for s, sg in (("L", 1), ("R", -1)):
            Hp, K, An = J["hip" + s], J["knee" + s], J["ank" + s]; Mt, Ms = J["Mt" + s], J["Ms" + s]
            lr = g * (1.04 if fem else 1.0) * (0.9 + 0.1 * b)
            T1 = Hp + (K - Hp) * 0.45
            pr.append(RC(Hp + Rp @ np.array([0, sg * 0.01, 0]), T1, 0.088 * lr, 0.07 * lr, tag="th" + s))
            pr.append(RC(T1, K - (K - Hp) * 0.06, 0.07 * lr, 0.05 * lr, tag="th" + s))
            pr.append(SP(K + Mt @ np.array([0.012 * sH, 0, 0.005]), 0.047 * lr, tag="th" + s))          # knee cap
            C1 = K + (An - K) * 0.32 + Ms @ np.array([-0.012 * sH, 0, 0])
            pr.append(RC(K, C1, 0.047 * lr, 0.055 * lr, tag="sh" + s))
            pr.append(RC(C1, An, 0.055 * lr, 0.03 * lr, tag="sh" + s))
            pr.append(SP(An, 0.032 * sH, tag="sh" + s))
        # head
        hs = sH ** 0.35 * (0.965 if fem else 1.0) * (0.86 / sH ** 0.35 * (J["H"] / 1.2) ** 0.25 if kid else 1.0)
        J["hs"] = hs
        Oh = J["Oh"]
        def th(v): return Oh + Rh @ (np.asarray(v) * hs)
        pr.append(EL(th([0.0, 0, 0.132]), Rh, [0.098 * hs, 0.077 * hs, 0.095 * hs], tag="head"))                    # cranium
        pr.append(EL(th([0.03, 0, 0.075]), Rh @ Ry(D(14)), [0.074 * hs, 0.063 * hs, 0.082 * hs], tag="head"))       # face mass
        pr.append(EL(th([0.06, 0, 0.012]), Rh @ Ry(D(-25)), [0.03 * hs, 0.034 * hs, 0.024 * hs], tag="head"))       # chin / jaw front
        for sg in (1, -1):
            pr.append(RC(th([0.06, sg * 0.03, 0.012]), th([-0.004, sg * 0.058, 0.045]), 0.022 * hs, 0.02 * hs, tag="head"))   # jaw line
            pr.append(SP(th([0.068, sg * 0.043, 0.088]), 0.022 * hs, tag="head"))                                      # cheekbone
            pr.append(EL(th([0.085, sg * 0.032, 0.123]), Rh, [0.015 * hs, 0.022 * hs, 0.011 * hs], tag="head"))        # brow
            pr.append(EL(th([0.0, sg * 0.079, 0.1]), Rh @ Rz(sg * D(18)), [0.019 * hs, 0.008 * hs, 0.03 * hs], tag="head"))  # ear
        pr.append(RC(th([0.095, 0, 0.118]), th([0.119, 0, 0.078]), 0.009 * hs, 0.012 * hs, tag="head"))             # nose bridge
        pr.append(EL(th([0.108, 0, 0.074]), Rh, [0.012 * hs, 0.017 * hs, 0.011 * hs], tag="head"))                  # nostrils
        pr.append(EL(th([0.096, 0, 0.042]), Rh, [0.006 * hs, 0.02 * hs, 0.006 * hs], tag="head"))                  # lips
        for sg in (1, -1):                                                                                          # eye sockets
            pr.append(SP(th([0.097, sg * 0.032, 0.104]), 0.0115 * hs, tag="head", sub=True))
        J["eyes"] = [th([0.082, sg * 0.032, 0.103]) for sg in (1, -1)]
        return pr

    # ---------------------------------------------------------------- garments & accessories
    def plane(c, n): return (np.asarray(c, float), nrm(n))

    def dress_up(spec, J, skin):
        sH = J["sH"]; Rp, Rt, Rh = J["Rp"], J["Rt"], J["Rh"]; P0, L = J["P0"], J["L"]; hs = J["hs"]
        rnd = random.Random(spec["name"] + "dress")
        groups = []
        up_t = Rt @ np.array([0, 0, 1.0]); up_p = Rp @ np.array([0, 0, 1.0])
        def by(tags): return [p for p in skin if any(p.tag.startswith(t) for t in tags) and not p.sub]
        top, bottom = spec["top"], spec["bottom"]
        # ---- legs: trousers / shorts / skirt
        waist_c = L - up_p * 0.02 * sH
        if bottom in ("jeans", "chinos", "pants", "shorts"):
            t = 0.011 if bottom != "shorts" else 0.02
            prims = []
            for p in by(["pelvis"]): prims.append(p.infl(t, cuts=[plane(waist_c, up_p)]))
            for p in by(["torso"]):
                if p.kind == "el" and np.linalg.norm(p.a[0] - L) < 0.09 * sH: prims.append(p.infl(t, cuts=[plane(waist_c, up_p)]))
            for s in "LR":
                Hp, K, An = J["hip" + s], J["knee" + s], J["ank" + s]
                if bottom == "shorts":
                    cut_c = Hp + (K - Hp) * (0.62 if spec["sex"] != "f" else 0.5)
                    cut = plane(cut_c, nrm(K - Hp))
                    for p in by(["th" + s]):
                        if p.kind == "rc": prims.append(p.infl(t + 0.01 * (1 if p.a[1] is not None else 0), cuts=[cut]))
                else:
                    sd = nrm(An - K); cut = plane(An + sd * (0.0 if bottom == "jeans" else -0.012) * sH, sd)
                    for p in by(["th" + s]): prims.append(p.infl(t, cuts=[]))
                    # trouser legs hang as straight tubes from the knee (no calf shape), breaking on the shoe
                    rk = {"jeans": 0.06, "chinos": 0.064, "pants": 0.068}[bottom] * sH * (0.95 + 0.05 * spec["build"])
                    ra = {"jeans": 0.05, "chinos": 0.056, "pants": 0.06}[bottom] * sH
                    for p in by(["sh" + s]):
                        if p.kind == "rc": prims.append(p.infl(t, cuts=[cut]))
                        else: prims.append(p.infl(t))
                    prims.append(RC(K + (Hp - K) * 0.25, An + sd * 0.02, rk, ra, cuts=[cut]))
                    if bottom == "jeans" and rnd.random() < 0.6:          # rolled cuff
                        prims.append(P("tor", An - sd * 0.012 * sH, frame_from(np.cross([0, 1.0, 0.0], sd), sd) if False else np.stack([nrm(np.cross([0, 1.0, 0], sd)), nrm(np.cross(sd, np.cross([0, 1.0, 0], sd))), sd], 1), ra - 0.004, 0.012, tag="cuff"))
            mat = {"jeans": "PPL_Denim", "chinos": "PPL_Chino", "pants": "PPL_Trousers", "shorts": "PPL_Shorts"}[bottom]
            groups.append(G("bottom", mat, k=0.02, prims=prims, noise=0.0022, nfreq=38, seed=1, hem=0.0035))
            # belt
            if bottom in ("jeans", "chinos") and top in ("tee", "shirt") and rnd.random() < 0.5:
                pass
        elif bottom == "skirt" or top == "dress":
            prims = []
            if bottom == "skirt":
                for p in by(["pelvis"]): prims.append(p.infl(0.018, cuts=[plane(waist_c, up_p)]))
            kn = (J["kneeL"] + J["kneeR"]) / 2; spread = np.linalg.norm(J["kneeL"] - J["kneeR"]) / 2
            hem_c = kn + up_p * (0.06 if rnd.random() < 0.5 else -0.04) * sH
            top_c = P0 + up_p * 0.03 * sH
            r1 = (0.185 if spec["sex"] == "f" else 0.17) * sH * spec["build"] ** 0.5
            r2 = max(r1 * 1.15, spread + 0.1 * sH)
            ax = nrm(hem_c - top_c)
            prims.append(RC(top_c, hem_c - ax * 0.05, r1, r2, cuts=[plane(hem_c, ax)], tag="skirt"))
            groups.append(G("skirt", "PPL_Dress" if top == "dress" else "PPL_Skirt", k=0.05, prims=prims, noise=0.004, nfreq=22, seed=2, hem=0.003))
        # ---- upper body
        if top in ("tee", "shirt", "long", "jacket", "hoodie", "dress"):
            t = {"tee": 0.008, "shirt": 0.009, "long": 0.008, "jacket": 0.017, "hoodie": 0.02, "dress": 0.008}[top]
            hem_drop = {"tee": 0.07, "shirt": 0.06, "long": 0.06, "jacket": 0.01, "hoodie": 0.03, "dress": 0.0}[top]
            hem = plane(P0 - up_p * (-hem_drop) * sH - up_p * 0.0, -up_p)        # keep above the hem
            hem = plane(P0 + up_p * (hem_drop - 0.0) * sH * 0.0 + up_p * (0.09 - hem_drop) * sH, -up_p)
            prims = []
            for p in by(["torso"]): prims.append(p.infl(t, cuts=[hem]))
            # drape: fabric falls from chest / shoulder blades straight to the hem instead of following the waist
            fit = {"tee": 0.97, "shirt": 1.0, "long": 0.96, "jacket": 1.04, "hoodie": 1.06, "dress": 0.93}[top] * (0.95 if spec["sex"] == "f" else 1.0)
            b = spec["build"]
            chw = (0.138 if spec["sex"] == "f" else 0.158) * sH * b ** 0.5
            prims.append(EL(L + Rt @ np.array([0.0, 0, 0.07 * sH]), Rt, [0.104 * sH * fit * (0.9 + 0.1 * b) + t, chw * fit + t, 0.22 * sH], cuts=[hem], k=0.06))
            for p in by(["pelvis"]):
                if top != "dress": prims.append(p.infl(max(t, 0.016) + 0.006, cuts=[hem]))
            if top == "dress":
                for p in by(["pelvis"]): prims.append(p.infl(t + 0.006, cuts=[plane(P0 - up_p * 0.03 * sH, -up_p)]))
            sleeve = {"tee": 0.42, "shirt": 1.0, "long": 1.0, "jacket": 1.0, "hoodie": 1.0, "dress": 0.0}[top]
            if top == "shirt" and rnd.random() < 0.5: sleeve = 0.55          # rolled sleeves
            for s in "LR":
                S, E, W = J["sh" + s], J["el" + s], J["wr" + s]
                if sleeve == 0.0:
                    for p in by(["ua" + s]):
                        if p.kind == "el": prims.append(p.infl(t, cuts=[plane(S + (E - S) * 0.18, nrm(E - S))]))
                    continue
                if sleeve <= 0.5:
                    cpt = S + (E - S) * sleeve * 1.9 if sleeve < 0.5 else E
                    cut = plane(S + (E - S) * (sleeve * 1.0 + 0.1), nrm(E - S))
                    for p in by(["ua" + s]): prims.append(p.infl(t + 0.007, cuts=[cut]))
                    prims.append(RC(S + (E - S) * 0.15, S + (E - S) * 0.6, 0.05 * sH + t, 0.049 * sH + t, cuts=[cut], k=0.03))
                else:
                    for p in by(["ua" + s]): prims.append(p.infl(t + 0.003, cuts=[]))
                    if sleeve >= 0.99:
                        cut = plane(W - nrm(W - E) * 0.012 * sH, nrm(W - E))
                    else:
                        cut = plane(E + (W - E) * 0.35, nrm(W - E))
                    for p in by(["fa" + s]): prims.append(p.infl(t + 0.005, cuts=[cut]))
                    # sleeve tube: loose fabric from upper arm to the cuff
                    prims.append(RC(S + (E - S) * 0.3, E, 0.05 * sH + t, 0.046 * sH + t, k=0.03))
                    prims.append(RC(E, W, 0.046 * sH + t, 0.036 * sH + t, cuts=[cut], k=0.03))
            mat = {"tee": "PPL_Tee", "shirt": "PPL_Shirt", "long": "PPL_Tee", "jacket": "PPL_Jacket", "hoodie": "PPL_Hoodie", "dress": "PPL_Dress"}[top]
            g_top = G("top", mat, k=0.03, prims=prims, noise=0.0025 if top != "jacket" else 0.003, nfreq=26, seed=3, hem=0.003)
            # collar opening: subtract a sphere at the neck base
            g_top.prims.append(SP(J["N"] + up_t * (0.045 if top in ("tee", "dress", "long") else 0.06) * sH + Rt @ np.array([0.03 * sH, 0, 0]), (0.072 if top != "dress" else 0.09) * sH, sub=True, k=0.008))
            groups.append(g_top)
            if top in ("jacket", "hoodie", "shirt"):
                if top == "shirt":                                            # collar band
                    groups.append(G("collar", "PPL_Shirt", k=0.0, prims=[P("tor", J["N"] + up_t * 0.035 * sH, Rt @ Ry(D(-12)), 0.062 * sH, 0.012)], noise=0, seed=4))
                if top == "hoodie":                                           # hood lying on the back
                    groups[-1].prims.append(EL(J["N"] + Rt @ np.array([-0.085 * sH, 0, 0.0]), Rt @ Ry(D(25)), [0.05 * sH, 0.12 * sH, 0.1 * sH], tag="hood"))
                    groups[-1].prims.append(RB(L + Rt @ np.array([0.115 * sH, 0, 0.06 * sH]), Rt, [0.02 * sH, 0.1 * sH, 0.07 * sH], 0.015))   # kangaroo pocket
                if top == "jacket":                                           # open front showing the tee underneath
                    under = [p.infl(0.01, cuts=[hem]) for p in by(["torso"])]
                    groups.append(G("under", "PPL_Tee", k=0.03, prims=under, noise=0.002, seed=5))
                    gap = RB(L + Rt @ np.array([0.2 * sH, 0, 0.17 * sH]), Rt, [0.1 * sH, 0.05 * sH, 0.32 * sH], 0.02, sub=True, k=0.006)
                    g_top.prims.append(gap)
                    groups[-1].prims  # keep
                    g_top.prims.append(P("tor", J["N"] + up_t * 0.04 * sH + Rt @ np.array([-0.01 * sH, 0, 0]), Rt @ Ry(D(-15)), 0.075 * sH, 0.018))   # collar
        # ---- shoes
        shoe, sole = [], []
        for s, sg in (("L", 1), ("R", -1)):
            An, Rf = J["ank" + s], J["Rf" + s]; ah = J["ah"]; k = sH * (0.95 if spec["sex"] == "f" else 1.0)
            def tf(v): return An + Rf @ np.asarray(v)
            boot = spec["shoes"] == "boot"
            if spec["shoes"] == "flat": k *= 0.95
            base = -ah
            sp = [EL(tf([-0.035 * k, 0, base + 0.045 * k]), Rf, [0.058 * k, 0.041 * k, 0.05 * k]),
                  RC(tf([-0.02 * k, 0, base + 0.038 * k]), tf([0.135 * k, 0, base + 0.026 * k]), 0.042 * k, 0.036 * k),
                  EL(tf([0.15 * k, 0, base + 0.022 * k]), Rf, [0.055 * k, 0.04 * k, 0.024 * k])]
            if spec["shoes"] == "flat":
                sp = [EL(tf([-0.03 * k, 0, base + 0.03 * k]), Rf, [0.056 * k, 0.036 * k, 0.032 * k]),
                      RC(tf([-0.02 * k, 0, base + 0.02 * k]), tf([0.15 * k, 0, base + 0.015 * k]), 0.036 * k, 0.026 * k),
                      RC(An - Rf @ np.array([0, 0, 0.02]), An - Rf @ np.array([-0.06 * k, 0, ah - 0.035 * k]), 0.033 * k, 0.03 * k)]
            if boot:
                sd = nrm(An - J["knee" + s])
                sp.append(RC(An - sd * 0.02, An - sd * 0.11 * k, 0.042 * k, 0.045 * k))
            sole_cut = plane(tf([0, 0, base]), -(Rf @ np.array([0, 0, 1.0])))
            for p in sp:
                p.cuts = [sole_cut]; shoe.append(p)
            st = 0.022 if spec["shoes"] == "sneaker" else (0.014 if spec["shoes"] in ("leather", "flat") else 0.028)
            for p in sp[:3] if spec["shoes"] != "flat" else sp[:2]:
                q = p.infl(0.004, cuts=[sole_cut, plane(tf([0, 0, base + st]), Rf @ np.array([0, 0, 1.0]))])
                sole.append(q)
        groups.append(G("shoe", {"sneaker": "PPL_Sneaker", "leather": "PPL_Leather", "flat": "PPL_Leather", "boot": "PPL_Leather"}[spec["shoes"]], k=0.025, prims=shoe, noise=0.0, seed=6))
        groups.append(G("sole", "PPL_Sole" if spec["shoes"] == "sneaker" else "PPL_SoleDark", k=0.02, prims=sole, noise=0.0, seed=7))
        # ---- hair
        hair = spec["hair"]; Oh = J["Oh"]
        def th(v): return Oh + Rh @ (np.asarray(v) * hs)
        crane = EL(th([0.0, 0, 0.132]), Rh, [0.098 * hs, 0.077 * hs, 0.095 * hs])
        fwd_h = Rh @ np.array([1.0, 0, 0]); up_h = Rh @ np.array([0, 0, 1.0]); lat_h = Rh @ np.array([0, 1.0, 0])
        hp = []
        if hair != "bald":
            thick = {"short": 0.009, "grey": 0.008, "buzz": 0.004, "long": 0.014, "pony": 0.01, "bun": 0.01, "bob": 0.014, "curly": 0.03}[hair]
            hairline = plane(th([0.068, 0, 0.13]), nrm(fwd_h - up_h * 0.55))
            side = plane(th([0.0, 0, 0.095]), nrm(-up_h + fwd_h * 0.35))
            nape = plane(th([-0.06, 0, 0.035]), nrm(-up_h - fwd_h * 0.25))
            cuts = [hairline, side] if hair not in ("long", "bob") else [hairline, plane(th([0.0, 0, 0.1]), nrm(-up_h + fwd_h * 0.8))]
            hp.append(crane.infl(thick * hs, cuts=cuts))
            if hair in ("short", "grey", "buzz", "curly"):
                hp.append(EL(th([-0.04, 0, 0.09]), Rh, [0.075 * hs, (0.077 + thick) * hs, 0.06 * hs], cuts=[nape, plane(th([0.0, 0, 0.06]), nrm(fwd_h))]))
            if hair == "long":
                hp.append(EL(th([-0.05, 0, 0.02]), Rh @ Ry(D(8)), [0.065 * hs, 0.088 * hs, 0.16 * hs], cuts=[plane(th([0.03, 0, 0]), fwd_h)]))
                for sg in (1, -1):
                    hp.append(EL(th([0.0, sg * 0.075, 0.04]), Rh, [0.04 * hs, 0.022 * hs, 0.11 * hs], cuts=[plane(th([0.045, 0, 0]), fwd_h)]))
            if hair == "bob":
                hp.append(EL(th([-0.02, 0, 0.08]), Rh, [0.105 * hs, 0.092 * hs, 0.085 * hs], cuts=[plane(th([0.055, 0, 0]), fwd_h), plane(th([0, 0, 0.012]), -up_h)]))
            if hair == "pony":
                hp.append(RC(th([-0.1, 0, 0.14]), th([-0.15, 0, -0.04]), 0.028 * hs, 0.014 * hs))
            if hair == "bun":
                hp.append(SP(th([-0.085, 0, 0.19]), 0.04 * hs))
            groups.append(G("hair", "PPL_Hair", k=0.025, prims=hp, noise=0.004 if hair == "curly" else 0.0015, nfreq=90 if hair == "curly" else 160, seed=8))
        if "cap" in spec["acc"]:
            cp = [crane.infl(0.014 * hs, cuts=[plane(th([0, 0, 0.14]), nrm(-up_h - fwd_h * 0.15))]),
                  EL(th([0.1, 0, 0.142]), Rh @ Ry(D(8)), [0.075 * hs, 0.085 * hs, 0.006 * hs], cuts=[plane(th([0.035, 0, 0]), -fwd_h)])]
            groups.append(G("cap", "PPL_Cap", k=0.01, prims=cp, seed=9))
        # eyes
        groups.append(G("eye", "PPL_Eye", k=0.0, prims=[SP(e, 0.0118 * hs) for e in J["eyes"]]))
        # ---- accessories
        acc = spec["acc"]
        if "backpack" in acc:
            back = L + Rt @ np.array([-0.17 * sH, 0, 0.2 * sH])
            bp = [RB(back, Rt @ Ry(D(-4)), [0.075 * sH, 0.15 * sH, 0.21 * sH], 0.06 * sH),
                  RB(back + Rt @ np.array([-0.065 * sH, 0, -0.07 * sH]), Rt, [0.04 * sH, 0.11 * sH, 0.1 * sH], 0.035 * sH)]
            groups.append(G("bag", "PPL_Backpack", k=0.02, prims=bp, noise=0.002, seed=10))
            st = []
            for s, sg in (("L", 1), ("R", -1)):
                S = J["sh" + s]
                a = S + Rt @ np.array([-0.05 * sH, -sg * 0.045 * sH, 0.045 * sH])
                f = S + Rt @ np.array([0.07 * sH, -sg * 0.05 * sH, -0.02 * sH])
                f2 = S + Rt @ np.array([0.05 * sH, -sg * 0.02 * sH, -0.2 * sH])
                st += [RC(back + Rt @ np.array([0.03 * sH, sg * 0.08 * sH, 0.2 * sH]), a, 0.011, 0.011), RC(a, f, 0.011, 0.011), RC(f, f2, 0.011, 0.011),
                       RC(f2, back + Rt @ np.array([0.0, sg * 0.12 * sH, -0.17 * sH]), 0.009, 0.009)]
            groups.append(G("strap", "PPL_Strap", k=0.01, prims=st, seed=11))
        if "tote_L" in acc or "crossbody" in acc:
            S = J["shL"]
            if "tote_L" in acc:
                bag_c = S + Rt @ np.array([-0.01 * sH, 0.07 * sH, -0.42 * sH])
                prims = [RB(bag_c, Rt @ Rz(D(8)), [0.05 * sH, 0.03 * sH, 0.17 * sH], 0.012)]
                st = [RC(S + Rt @ np.array([0.03 * sH, -0.01 * sH, 0.035 * sH]), bag_c + Rt @ np.array([0.035 * sH, 0.02 * sH, 0.16 * sH]), 0.008, 0.008),
                      RC(S + Rt @ np.array([-0.04 * sH, -0.01 * sH, 0.035 * sH]), bag_c + Rt @ np.array([-0.035 * sH, 0.02 * sH, 0.16 * sH]), 0.008, 0.008)]
                prims = [RB(bag_c, Rt @ Rz(D(90)), [0.18 * sH, 0.03 * sH, 0.17 * sH], 0.012)] if False else [RB(bag_c, Rt, [0.03 * sH, 0.17 * sH, 0.17 * sH], 0.012)]
                bag_c2 = bag_c + Rt @ np.array([0, 0.02 * sH, 0])
                prims = [RB(bag_c2, Rt, [0.035 * sH, 0.03 * sH, 0.17 * sH], 0.01)] if False else prims
                prims = [RB(bag_c + Rt @ np.array([0, 0.04 * sH, 0]), Rt @ Rz(D(90)), [0.17 * sH, 0.03 * sH, 0.16 * sH], 0.012)]
                groups.append(G("tote", "PPL_Tote", k=0.0, prims=prims, noise=0.003, seed=12))
                groups.append(G("strap2", "PPL_Tote", k=0.0, prims=st, seed=12))
            else:
                hipR = J["hipR"] + Rt @ np.array([0.0, -0.1 * sH, 0.12 * sH])
                prims = [RB(hipR, Rt, [0.035 * sH, 0.025 * sH, 0.075 * sH], 0.012)] if False else [RB(hipR, Rt @ Rz(D(90)), [0.11 * sH, 0.03 * sH, 0.08 * sH], 0.015)]
                a = J["shL"] + Rt @ np.array([0.0, -0.02 * sH, 0.04 * sH])
                m1 = L + Rt @ np.array([0.13 * sH, 0.0, 0.12 * sH]); m2 = L + Rt @ np.array([-0.125 * sH, 0.0, 0.1 * sH])
                st = [RC(a, m1, 0.008, 0.008), RC(m1, hipR + Rt @ np.array([0.0, 0.06 * sH, 0.06 * sH]), 0.008, 0.008),
                      RC(a, m2, 0.008, 0.008), RC(m2, hipR + Rt @ np.array([-0.02 * sH, 0.06 * sH, 0.06 * sH]), 0.008, 0.008)]
                groups.append(G("cross", "PPL_Leatherbag", k=0.0, prims=prims + st, seed=13))
        for s in "LR":
            hk = spec["_hands"].get(s)
            if hk not in ("phone", "cup"): continue
            W, Mh = J["wr" + s], J["Mh" + s]; hd = Mh @ np.array([0, 0, -1.0]); fwd = Mh @ np.array([1.0, 0, 0]); lat = Mh @ np.array([0, 1.0, 0])
            if hk == "phone":
                c = W + hd * 0.07 * sH + fwd * 0.012
                R = np.stack([nrm(hd), nrm(np.cross(fwd, hd)), nrm(fwd)], 1)
                R = np.stack([nrm(hd), lat, nrm(np.cross(hd, lat))], 1)
                groups.append(G("phone" + s, "PPL_Phone", k=0.0, prims=[RB(c + lat * 0.0 + nrm(np.cross(hd, lat)) * 0.0, frame_from(hd, nrm(np.cross(hd, lat))), [0.075, 0.036, 0.004], 0.003)]))
            else:
                c = W + hd * 0.06 * sH + fwd * 0.035
                groups.append(G("cup" + s, "PPL_Cup", k=0.0, prims=[RC(c - np.array([0, 0, 0.055]), c + np.array([0, 0, 0.06]), 0.03, 0.04)]))
                groups.append(G("lid" + s, "PPL_Lid", k=0.0, prims=[P("cyl", c + np.array([0, 0, 0.064]), np.eye(3), 0.042, 0.006)]))
        return groups

    # ---------------------------------------------------------------- field evaluation & meshing
    def field_grid(groups, lo, vs, shape, band):
        X = (lo[0] + vs * np.arange(shape[0], dtype=np.float32))[:, None, None]
        Y = (lo[1] + vs * np.arange(shape[1], dtype=np.float32))[None, :, None]
        Z = (lo[2] + vs * np.arange(shape[2], dtype=np.float32))[None, None, :]
        total = np.full(shape, band, np.float32)
        for gr in groups:
            arr = np.full(shape, band, np.float32)
            glo = np.full(3, 1e9); ghi = np.full(3, -1e9)
            for p in gr.prims:
                plo, phi = p.aabb(); m = band + (p.k if p.k else gr.k)
                i0 = np.clip(((plo - m - lo) / vs).astype(int), 0, shape); i1 = np.clip(((phi + m - lo) / vs).astype(int) + 2, 0, shape)
                if np.any(i1 <= i0): continue
                if not p.sub: glo = np.minimum(glo, i0); ghi = np.maximum(ghi, i1)
                sl = (slice(i0[0], i1[0]), slice(i0[1], i1[1]), slice(i0[2], i1[2]))
                d = p.d(X[sl[0]], Y[:, sl[1]], Z[:, :, sl[2]]).astype(np.float32)
                if p.sub: arr[sl] = smax(arr[sl], -d, p.k or 0.006)
                else: arr[sl] = smin(arr[sl], d, p.k if p.k is not None else gr.k)
            if glo[0] > 1e8: continue
            sl = tuple(slice(int(a), int(b)) for a, b in zip(glo, ghi))
            sub = arr[sl]
            Xs, Ys, Zs = X[sl[0]], Y[:, sl[1]], Z[:, :, sl[2]]
            for (c, n) in gr.cuts: sub = np.maximum(sub, (Xs - c[0]) * n[0] + (Ys - c[1]) * n[1] + (Zs - c[2]) * n[2])
            if gr.noise: sub = sub - gr.noise * noise3(Xs, Ys, Zs, gr.nfreq, gr.seed)
            total[sl] = np.minimum(total[sl], sub)
        return total

    def noise3(X, Y, Z, f, seed):
        r = random.Random(seed * 7 + 1); acc = 0
        for i in range(5):
            d = nrm([r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-0.4, 1.6)]); ff = f * r.uniform(0.6, 1.6); ph = r.uniform(0, 6.28)
            acc = acc + np.sin((X * d[0] + Y * d[1] + Z * d[2]) * ff + ph) * (0.5 if i else 0.7)
        return acc / 2.2

    def field_points(groups, pts):
        X, Y, Z = pts[:, 0], pts[:, 1], pts[:, 2]; out = []
        for gr in groups:
            arr = np.full(len(pts), 1.0)
            for p in gr.prims:
                d = p.d(X, Y, Z)
                if p.sub: arr = smax(arr, -d, p.k or 0.006)
                else: arr = smin(arr, d, p.k if p.k is not None else gr.k)
            for (c, n) in gr.cuts: arr = np.maximum(arr, (X - c[0]) * n[0] + (Y - c[1]) * n[1] + (Z - c[2]) * n[2])
            if gr.noise: arr = arr - gr.noise * noise3(X, Y, Z, gr.nfreq, gr.seed)
            out.append(arr)
        return np.stack(out, 1)

    # ---------------------------------------------------------------- materials
    MATS = {}
    def palette_node(nt, rnd_out, seed, cols, x=-600, y=0):
        wn = nt.nodes.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"; wn.location = (x - 400, y)
        mth = nt.nodes.new("ShaderNodeMath"); mth.operation = "ADD"; mth.inputs[1].default_value = seed * 0.6180339 + 0.123; mth.location = (x - 600, y)
        nt.links.new(rnd_out, mth.inputs[0]); nt.links.new(mth.outputs[0], wn.inputs["W"])
        cr = nt.nodes.new("ShaderNodeValToRGB"); cr.location = (x - 200, y); cr.color_ramp.interpolation = "CONSTANT"
        tot = sum(w for w, c in cols); acc = 0.0; els = cr.color_ramp.elements
        while len(els) < len(cols): els.new(0.5)
        for i, (w, c) in enumerate(cols):
            els[i].position = acc / tot; els[i].color = (*c, 1.0); acc += w
        nt.links.new(wn.outputs["Value"], cr.inputs["Fac"])
        return cr.outputs["Color"]
    def make_mat(name, cols, seed, rough=0.8, sheen=0.0, bump=0.05, bscale=300.0, sss=0.0, metal=0.0, aniso=0.0, kind="", val=1.25):
        if name in MATS: return MATS[name]
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (400, 0)
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (100, 0)
        nt.links.new(bs.outputs[0], out.inputs[0])
        oi = nt.nodes.new("ShaderNodeObjectInfo"); oi.location = (-1300, 0)
        col = palette_node(nt, oi.outputs["Random"], seed, cols)
        tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-1300, -400)
        # large-scale tonal variation (wear, shading of the weave)
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0; nz.inputs["Detail"].default_value = 3.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 0.25
        nt.links.new(col, mix.inputs["A"]); nt.links.new(nz.outputs["Fac"], mix.inputs["B"])
        hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Value"].default_value = val
        nt.links.new(mix.outputs["Result"], hsv.inputs["Color"])
        base = hsv.outputs["Color"]
        if kind == "denim":                                              # twill: diagonal ribs, lighter threads, faded highlights
            wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "DIAGONAL"; wv.inputs["Scale"].default_value = 260.0
            wv.inputs["Distortion"].default_value = 1.5; nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
            mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.blend_type = "SCREEN"; mx2.inputs["Factor"].default_value = 0.12
            nt.links.new(base, mx2.inputs["A"]); nt.links.new(wv.outputs["Color"], mx2.inputs["B"]); base = mx2.outputs["Result"]
            bmp_src = wv.outputs["Fac"]
        elif kind == "hair":
            wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = "BANDS"; wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = 140.0
            wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 4.0; nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
            mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.blend_type = "MULTIPLY"; mx2.inputs["Factor"].default_value = 0.45
            nt.links.new(base, mx2.inputs["A"]); nt.links.new(wv.outputs["Color"], mx2.inputs["B"]); base = mx2.outputs["Result"]
            bmp_src = wv.outputs["Fac"]
        else:
            nf = nt.nodes.new("ShaderNodeTexNoise"); nf.inputs["Scale"].default_value = bscale; nf.inputs["Detail"].default_value = 2.0
            nt.links.new(tc.outputs["Object"], nf.inputs["Vector"]); bmp_src = nf.outputs["Fac"]
        nt.links.new(base, bs.inputs["Base Color"])
        if bump:
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
            nt.links.new(bmp_src, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        bs.inputs["Roughness"].default_value = rough; bs.inputs["Metallic"].default_value = metal
        if sheen: bs.inputs["Sheen Weight"].default_value = sheen; bs.inputs["Sheen Roughness"].default_value = 0.4
        if sss:
            bs.inputs["Subsurface Weight"].default_value = sss; bs.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.18); bs.inputs["Subsurface Scale"].default_value = 0.012
        if aniso: bs.inputs["Anisotropic"].default_value = aniso
        MATS[name] = m; return m

    WH = (0.68, 0.67, 0.64); BK = (0.018, 0.018, 0.02); NV = (0.022, 0.03, 0.07); GR = (0.2, 0.2, 0.2); CH = (0.07, 0.07, 0.075)
    BE = (0.45, 0.37, 0.26); OL = (0.11, 0.12, 0.055); CR = (0.33, 0.02, 0.025); LB = (0.3, 0.42, 0.6); FG = (0.03, 0.09, 0.05)
    MU = (0.5, 0.33, 0.05); PK = (0.62, 0.3, 0.33); SB = (0.09, 0.2, 0.42); BR = (0.12, 0.06, 0.03); TL = (0.04, 0.2, 0.2); LV = (0.32, 0.27, 0.45)
    PAL = {
        "PPL_Skin": dict(cols=[(1.0, (0.56, 0.39, 0.30)), (1.4, (0.48, 0.32, 0.23)), (1.1, (0.41, 0.26, 0.175)), (0.9, (0.34, 0.21, 0.13)),
                               (0.8, (0.25, 0.15, 0.09)), (0.7, (0.155, 0.088, 0.055)), (0.6, (0.09, 0.052, 0.034)), (0.3, (0.055, 0.032, 0.022))],
                         rough=0.5, sss=0.3, bump=0.03, bscale=900.0, val=1.05),
        "PPL_Hair": dict(cols=[(3, (0.010, 0.008, 0.007)), (2.5, (0.03, 0.018, 0.011)), (1.6, (0.065, 0.038, 0.022)), (0.8, (0.12, 0.075, 0.042)),
                               (0.6, (0.28, 0.19, 0.10)), (0.3, (0.11, 0.04, 0.018)), (0.5, (0.22, 0.21, 0.2))], rough=0.38, aniso=0.6, bump=0.25, kind="hair"),
        "PPL_Tee": dict(cols=[(3, WH), (2.5, BK), (2, GR), (2, NV), (1, LB), (1.2, CR), (0.6, OL), (0.7, BE), (0.4, FG), (0.4, MU), (0.5, PK), (0.4, SB), (0.3, LV), (0.3, TL)],
                        rough=0.85, sheen=0.5, bump=0.06),
        "PPL_Shirt": dict(cols=[(3, (0.62, 0.65, 0.68)), (2, LB), (1.5, WH), (1, NV), (0.8, (0.45, 0.47, 0.5)), (0.6, PK), (0.6, BE), (0.5, OL)], rough=0.7, sheen=0.3, bump=0.04),
        "PPL_Jacket": dict(cols=[(3, BK), (2, NV), (1.4, OL), (1.2, BE), (1, CH), (0.8, (0.06, 0.12, 0.25)), (0.6, CR), (0.4, (0.25, 0.1, 0.04)), (0.4, MU)], rough=0.6, sheen=0.2, bump=0.05),
        "PPL_Hoodie": dict(cols=[(2.5, GR), (2, BK), (2, CR), (1.5, NV), (0.7, FG), (0.6, BE), (0.4, PK), (0.3, MU)], rough=0.9, sheen=0.6, bump=0.08, bscale=120.0),
        "PPL_Dress": dict(cols=[(2, BK), (1.2, NV), (1, (0.55, 0.12, 0.1)), (1, (0.12, 0.25, 0.18)), (0.8, WH), (0.8, (0.5, 0.42, 0.3)), (0.6, PK), (0.6, SB), (0.4, MU), (0.3, LV)], rough=0.75, sheen=0.4, bump=0.04),
        "PPL_Skirt": dict(cols=[(2, BK), (1.4, (0.06, 0.1, 0.2)), (1, BE), (0.8, OL), (0.6, (0.4, 0.08, 0.06)), (0.6, GR), (0.4, PK)], rough=0.8, sheen=0.3, bump=0.04),
        "PPL_Denim": dict(cols=[(3, (0.03, 0.055, 0.12)), (2.5, (0.06, 0.1, 0.19)), (1.5, (0.14, 0.2, 0.3)), (1.2, (0.02, 0.025, 0.04)), (0.6, (0.25, 0.3, 0.38)), (0.4, GR)],
                          rough=0.85, bump=0.3, kind="denim"),
        "PPL_Chino": dict(cols=[(3, (0.38, 0.31, 0.21)), (2, NV), (1.5, CH), (1.2, OL), (1, (0.2, 0.2, 0.19)), (0.6, (0.3, 0.12, 0.08))], rough=0.8, sheen=0.25, bump=0.05),
        "PPL_Trousers": dict(cols=[(3, BK), (2, CH), (1.5, NV), (1, GR), (0.8, (0.3, 0.26, 0.2))], rough=0.75, sheen=0.25, bump=0.04),
        "PPL_Shorts": dict(cols=[(2, (0.38, 0.31, 0.21)), (2, NV), (1.4, (0.06, 0.1, 0.19)), (1.2, BK), (1, GR), (0.8, OL), (0.6, (0.12, 0.2, 0.3)), (0.4, CR), (0.4, WH)], rough=0.85, sheen=0.3, bump=0.05),
        "PPL_Sneaker": dict(cols=[(4, (0.72, 0.72, 0.7)), (3, BK), (1.4, GR), (0.8, NV), (0.6, (0.5, 0.45, 0.38)), (0.4, CR)], rough=0.55, bump=0.03),
        "PPL_Leather": dict(cols=[(3, (0.012, 0.01, 0.01)), (2, (0.08, 0.035, 0.015)), (1, (0.16, 0.08, 0.035)), (0.6, (0.25, 0.18, 0.12))], rough=0.38, bump=0.02),
        "PPL_Sole": dict(cols=[(4, (0.75, 0.74, 0.71)), (1, BK), (0.5, (0.35, 0.2, 0.08))], rough=0.7, bump=0.0),
        "PPL_SoleDark": dict(cols=[(3, (0.02, 0.018, 0.016)), (1, (0.06, 0.035, 0.02))], rough=0.7, bump=0.0),
        "PPL_Backpack": dict(cols=[(3, BK), (2, NV), (1.4, GR), (0.8, CR), (0.6, OL), (0.5, (0.35, 0.3, 0.2)), (0.4, SB), (0.3, MU)], rough=0.6, sheen=0.1, bump=0.1, bscale=500.0),
        "PPL_Strap": dict(cols=[(1, (0.015, 0.015, 0.015))], rough=0.6, bump=0.0),
        "PPL_Tote": dict(cols=[(3, (0.62, 0.56, 0.45)), (1.5, BK), (1, NV), (0.8, CR), (0.6, WH)], rough=0.9, sheen=0.3, bump=0.1, bscale=600.0),
        "PPL_Leatherbag": dict(cols=[(3, (0.015, 0.012, 0.012)), (1.5, (0.12, 0.05, 0.02)), (1, (0.3, 0.2, 0.12))], rough=0.4, bump=0.02),
        "PPL_Phone": dict(cols=[(2, (0.01, 0.01, 0.012)), (1, (0.5, 0.5, 0.52)), (0.5, (0.35, 0.3, 0.45))], rough=0.18, metal=0.3, bump=0.0),
        "PPL_Cup": dict(cols=[(3, (0.75, 0.73, 0.68)), (1.5, (0.3, 0.18, 0.09)), (0.6, (0.02, 0.15, 0.08))], rough=0.6, bump=0.0),
        "PPL_Lid": dict(cols=[(2, (0.02, 0.02, 0.02)), (1, (0.75, 0.74, 0.72))], rough=0.4, bump=0.0),
        "PPL_Cap": dict(cols=[(2, NV), (2, BK), (1.4, CR), (1, (0.5, 0.45, 0.35)), (0.8, WH), (0.5, (0.12, 0.2, 0.12))], rough=0.8, sheen=0.3, bump=0.05),
        "PPL_Eye": dict(cols=[(1, (0.02, 0.014, 0.01))], rough=0.15, bump=0.0),
    }
    def get_mat(name):
        p = dict(PAL[name]); cols = p.pop("cols")
        return make_mat(name, cols, seed=(sum(map(ord, name)) % 97), **p)

    # ---------------------------------------------------------------- build one variant
    def build_variant(spec):
        t0 = time.time()
        A = pose_angles(spec)
        spec["_hands"] = {s: A["hand_" + s] for s in "LR"}
        J = skeleton(spec, A)
        skin = body(spec, J)
        groups = [G("skin", "PPL_Skin", k=0.022, prims=skin)]
        groups += dress_up(spec, J, skin)
        # per-prim smooth factors for skin: torso blends wider
        for p in skin:
            if p.tag in ("torso", "pelvis", "neck") and p.k is None: p.k = 0.035
            elif p.tag == "head" and not p.sub and p.k is None: p.k = 0.012
            elif p.sub and p.k is None: p.k = 0.008
        # bounds
        lo = np.full(3, 1e9); hi = np.full(3, -1e9)
        for gr in groups:
            for p in gr.prims:
                a, b = p.aabb(); lo = np.minimum(lo, a); hi = np.maximum(hi, b)
        vs = 0.0052 if spec["sex"] != "k" else 0.0042
        band = 0.03
        lo = lo - 0.04; hi = hi + 0.04
        lo[2] = max(lo[2], -0.02)
        shape = tuple(int(v) for v in np.ceil((hi - lo) / vs) + 1)
        F = field_grid(groups, lo, vs, shape, band)
        Z = (lo[2] + vs * np.arange(shape[2]))[None, None, :]
        F = np.maximum(F, -(Z - 0.0)) if A.get("sit") != 0.0 else np.maximum(F, -(Z + 0.0))      # flat bottom at the ground
        grid = vdb.FloatGrid(band); grid.copyFromArray(F.astype(np.float32)); grid.gridClass = vdb.GridClass.LEVEL_SET
        pts, tris, quads = grid.convertToPolygons(isovalue=0.0, adaptivity=0.0)
        pts = np.asarray(pts, float) * vs + lo
        faces = [tuple(int(i) for i in t) for t in tris] + [tuple(int(i) for i in q) for q in quads]
        me = bpy.data.meshes.new(spec["name"]); me.from_pydata(pts.tolist(), [], faces); me.update()
        ob = bpy.data.objects.new(spec["name"], me); bpy.context.scene.collection.objects.link(ob)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        nf = len(me.polygons); target = 21000
        if nf * (2 if quads is not None and len(quads) else 1) > target:
            md = ob.modifiers.new("dec", "DECIMATE"); md.ratio = target / (len(tris) + 2 * len(quads))
            bpy.context.view_layer.objects.active = ob
            with bpy.context.temp_override(object=ob, active_object=ob): bpy.ops.object.modifier_apply(modifier="dec")
        me = ob.data
        # materials: nearest garment group at each face centre
        cen = np.array([p.center for p in me.polygons])
        Dg = field_points(groups, cen)
        lab = np.argmin(Dg, 1)
        names = []
        for gr in groups:
            if gr.mat not in names: names.append(gr.mat)
        for n in names: me.materials.append(get_mat(n))
        idx = np.array([names.index(gr.mat) for gr in groups])[lab]
        me.polygons.foreach_set("material_index", idx.astype(np.int32))
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.update()
        ob.data.validate()
        # collection
        col = bpy.data.collections.new(spec["name"]); bpy.context.scene.collection.children.link(col)
        for c in list(ob.users_collection): c.objects.unlink(ob)
        col.objects.link(ob)
        mn = pts.min(0); mx = pts.max(0)
        col["height"] = float(mx[2]); col["zmin"] = 0.0; col["radius"] = float(max(abs(mn[0]), abs(mx[0]), abs(mn[1]), abs(mx[1])))
        col["kind"] = spec["pose"][0]
        print("PERSON", spec["name"], "faces", len(me.polygons), "grid", shape, "h", round(float(mx[2]), 3), round(time.time() - t0, 1), "s", flush=True)
        return col

    todo = [v for v in VARIANTS if not names or v["name"] in names]
    for spec in todo:
        bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
        col = build_variant(dict(spec))
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ASSETS, spec["name"] + ".blend"), compress=True)


# ====================================================================================== crowd layout (pure python)
SC_BOX = (-90.5, 43.0, -48.5, 29.0)                     # = sc_site.SC_BOX (Science Center model footprint)
FOUNTAIN = (-7.5, -57.5, 9.0)                            # = sc_site.FOUNTAIN
EYE_CAMS = [(-112, -54), (-48, -92), (-15, -72), (62, -8), (-56, -110), (76, -132), (-55, -262), (-80, -230), (-236, -320),
            (174, -264), (-98, -42), (-345, -786)]
SQUARE = (-283.0, -283.0)                                # Harvard Square (the Pit)
MASS_AVE = ((-283.0, -283.0), (-40.0, -470.0))           # Mass Ave along the south side of the Yard
YARD = [(-250, -45), (95, -45), (95, -435), (-250, -435)]

def _seg_d(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

def _pip_rings(x, y, rings):
    c = False
    for P in rings:
        n = len(P); j = n - 1
        for i in range(n):
            xi, yi = P[i]; xj, yj = P[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi: c = not c
            j = i
    return c

def _dens(x, y):
    """People per m2 of walkable ground on a late-summer weekday afternoon."""
    d = 0.0035
    if -125 < x < 45 and -100 < y < -40: d = 0.045                                   # Science Center Plaza
    q = math.hypot(x - SQUARE[0], y - SQUARE[1])
    if q < 170: d = max(d, 0.07 * (1 - q / 170) ** 0.7 + 0.01)                      # Harvard Square
    (ax, ay), (bx, by) = MASS_AVE
    if _seg_d(x, y, ax, ay, bx, by) < 35: d = max(d, 0.03)                          # Mass Ave shops
    if _pip_rings(x, y, [YARD]): d = max(d, 0.012)                                   # Yard paths
    if math.hypot(x, y + 200) > 420: d *= 0.45                                       # far away: sparse
    return d

def placements(SITE, SITE_DATA):
    """Deterministic busy-afternoon crowd: walkers along sidewalks / Yard paths, standing groups, cafe and bench sitters,
    people on the Yard lawns, a few waiting at the curb.  Returns furniture-style tuples (asset, x, y, None, scale, rot, z)."""
    import sys
    sys.path.insert(0, os.path.join(HERE, "gis"))
    import region
    rnd = random.Random(1636)
    CELL = 6.0
    def cells(x0, y0, x1, y1):
        for gx in range(int(math.floor(x0 / CELL)), int(math.floor(x1 / CELL)) + 1):
            for gy in range(int(math.floor(y0 / CELL)), int(math.floor(y1 / CELL)) + 1): yield (gx, gy)
    walk = []
    for key, z in (("sidewalks", 0.15), ("plazas", 0.08), ("footpaths", 0.12)):
        for r in SITE[key]:
            t = r.get("TYPE", "")
            if key == "sidewalks" and t not in ("SW-CONCRETE", "SW-BRICK", "SW-BITMINOUS"): continue
            rings = [r["p"]] + r.get("h", [])
            xs = [p[0] for p in r["p"]]; ys = [p[1] for p in r["p"]]
            walk.append(dict(rings=rings, z=z, kind=key, bbox=(min(xs), min(ys), max(xs), max(ys))))
    edges = {}
    def add_seg(a, b, owner):
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-6: return
        for c in cells(min(a[0], b[0]) - 1, min(a[1], b[1]) - 1, max(a[0], b[0]) + 1, max(a[1], b[1]) + 1):
            edges.setdefault(c, []).append((a[0], a[1], b[0], b[1], owner))
    wgrid = {}
    for k, w in enumerate(walk):
        for ring in w["rings"]:
            for a, b in zip(ring, ring[1:] + ring[:1]): add_seg(a, b, k)
        for c in cells(*w["bbox"]): wgrid.setdefault(c, []).append(k)
    for w in walk:
        x0, y0, x1, y1 = w["bbox"]; sp = []; tot = 0.0
        yy = math.floor(y0) + 0.5
        while yy < y1:
            xs = []
            for ring in w["rings"]:
                n = len(ring)
                for i in range(n):
                    a = ring[i]; b = ring[(i + 1) % n]
                    if (a[1] > yy) != (b[1] > yy): xs.append(a[0] + (yy - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                if xs[i + 1] - xs[i] > 0.05: tot += xs[i + 1] - xs[i]; sp.append((tot, yy, xs[i], xs[i + 1]))
            yy += 1.0
        w["spans"] = sp; w["area"] = tot
    block = {}
    def add_block(P):
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        for c in cells(min(xs), min(ys), max(xs), max(ys)): block.setdefault(c, []).append(P)
        for a, b in zip(P, P[1:] + P[:1]): add_seg(a, b, -1)
    for r in SITE["buildings"]: add_block(r["p"])
    for r in SITE["sidewalks"]:
        if r.get("TYPE") == "TREE-WELL": add_block(r["p"])
    for r in SITE["stairs"]: add_block(r["p"])
    for key in ("walls", "fences"):
        for r in SITE[key]:
            P = r["p"]
            for a, b in zip(P, P[1:]): add_seg(a, b, -1)
    pts = {}
    def add_pt(x, y, rad):
        pts.setdefault((int(math.floor(x / CELL)), int(math.floor(y / CELL))), []).append((x, y, rad))
    for t in SITE_DATA.get("trees", []): add_pt(t[1], t[2], 0.55)
    RAD = {"street_lamp_01": 0.3, "metal_trash_can": 0.45, "fire_hydrant": 0.35, "painted_wooden_bench": 0.75,
           "outdoor_table_chair_set_01": 1.05, "boulder_01": 0.8}
    for it in SITE_DATA.get("furniture", []):
        a_ = str(it[0]).lower()
        if a_.startswith("ppl_"): continue
        r_ = RAD.get(a_, 2.6 if any(k in a_ for k in ("car", "vehicle", "bus", "truck", "van", "taxi", "suv", "sedan", "pickup")) else 0.5)
        add_pt(it[1], it[2], r_ * (it[4] or 1.0))
    def clear(x, y, rad, pad_edges=0.4):
        if region.margin(x, y) < 8: return False
        if SC_BOX[0] - 0.5 < x < SC_BOX[1] + 0.5 and SC_BOX[2] - 0.5 < y < SC_BOX[3] + 0.5: return False
        if math.hypot(x - FOUNTAIN[0], y - FOUNTAIN[1]) < FOUNTAIN[2] + 0.6 + rad: return False
        for cx, cy in EYE_CAMS:
            if math.hypot(x - cx, y - cy) < 7.0: return False
        c = (int(math.floor(x / CELL)), int(math.floor(y / CELL)))
        for P in block.get(c, []):
            if _pip_rings(x, y, [P]): return False
        for gx in (c[0] - 1, c[0], c[0] + 1):
            for gy in (c[1] - 1, c[1], c[1] + 1):
                for (px, py, pr) in pts.get((gx, gy), []):
                    if (x - px) ** 2 + (y - py) ** 2 < (pr + rad) ** 2: return False
        for (ax, ay, bx, by, o) in edges.get(c, []):
            if _seg_d(x, y, ax, ay, bx, by) < (pad_edges if o >= 0 else rad + 0.1): return False
        return True
    def walk_at(x, y):
        best = None
        for k in wgrid.get((int(math.floor(x / CELL)), int(math.floor(y / CELL))), []):
            w = walk[k]; b = w["bbox"]
            if not (b[0] <= x <= b[2] and b[1] <= y <= b[3]): continue
            if _pip_rings(x, y, w["rings"]) and (best is None or w["z"] > best[0]): best = (w["z"], k)
        return best
    def heading(x, y, k):
        c = (int(math.floor(x / CELL)), int(math.floor(y / CELL))); best = None
        for gx in (c[0] - 1, c[0], c[0] + 1):
            for gy in (c[1] - 1, c[1], c[1] + 1):
                for (ax, ay, bx, by, o) in edges.get((gx, gy), []):
                    if o != k or math.hypot(bx - ax, by - ay) < 0.8: continue
                    d = _seg_d(x, y, ax, ay, bx, by)
                    if best is None or d < best[0]: best = (d, math.atan2(by - ay, bx - ax))
        return best[1] if best else rnd.uniform(-math.pi, math.pi)
    WALK = [v["name"] for v in VARIANTS if v["pose"][0] == "walk"]
    STAND = [v["name"] for v in VARIANTS if v["pose"][0] == "stand"]
    CHAIR = [v["name"] for v in VARIANTS if v["pose"][0] == "sit_chair"]
    BENCH = [v["name"] for v in VARIANTS if v["pose"][0] == "sit_bench"]
    GROUND = [v["name"] for v in VARIANTS if v["pose"][0] == "sit_ground"]
    def pick(lst):
        while True:
            n = rnd.choice(lst)
            if "_k" not in n or rnd.random() < 0.35: return n
    out = []
    def put(n, x, y, z, rot, rad=0.32):
        out.append((n, x, y, None, rnd.uniform(0.95, 1.05), rot, z)); add_pt(x, y, rad)
    # seated at cafe tables and benches
    for it in list(SITE_DATA.get("furniture", [])):
        a_, fx, fy, _, fs, fr, fz = it
        c_, s_ = math.cos(fr), math.sin(fr)
        def tw(lx, ly): return fx + c_ * lx - s_ * ly, fy + s_ * lx + c_ * ly
        if a_ == "outdoor_table_chair_set_01" and rnd.random() < 0.62:
            seats = [((-0.07, -0.60), fr + math.pi / 2), ((-0.02, 0.58), fr - math.pi / 2 - 0.4)]
            k = rnd.choice([1, 2, 2]); rnd.shuffle(seats)
            for (lx, ly), rot in seats[:k]:
                x, y = tw(lx, ly); out.append((pick(CHAIR), x, y, None, 1.0, rot + rnd.uniform(-0.1, 0.1), fz))
        elif a_ == "painted_wooden_bench" and rnd.random() < 0.6:
            slots = [-0.28, 0.28] if rnd.random() < 0.45 else [rnd.uniform(-0.2, 0.2)]
            for lx in slots:
                x, y = tw(lx, 0.07); out.append((pick(BENCH), x, y, None, 1.0, fr - math.pi / 2 + rnd.uniform(-0.1, 0.1), fz))
    # walkers / standers
    for k, w in enumerate(walk):
        if w["area"] < 1.0: continue
        x0, y0, x1, y1 = w["bbox"]
        if not region.inside((x0 + x1) / 2, (y0 + y1) / 2, -80): continue
        dmax = max(_dens(x, y) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, (y0 + y1) / 2)))
        if w["area"] > 2000 or (x1 - x0) > 120 or (y1 - y0) > 120: dmax = 0.08
        ncand = w["area"] * dmax; n = int(ncand) + (1 if rnd.random() < ncand - int(ncand) else 0)
        sp = w["spans"]; tot = sp[-1][0]
        for _ in range(n):
            u = rnd.uniform(0, tot); lo_, hi_ = 0, len(sp) - 1
            while lo_ < hi_:
                mid = (lo_ + hi_) // 2
                if sp[mid][0] < u: lo_ = mid + 1
                else: hi_ = mid
            _, yy, xa, xb = sp[lo_]
            x = rnd.uniform(xa, xb); y = yy + rnd.uniform(-0.5, 0.5)
            if rnd.random() * dmax > _dens(x, y): continue
            wa = walk_at(x, y)
            if wa is None: continue
            z = wa[0]; u = rnd.random()
            if u < 0.68:
                h = heading(x, y, wa[1]) + (math.pi if rnd.random() < 0.5 else 0.0) + rnd.uniform(-0.1, 0.1)
                if walk[wa[1]]["kind"] == "plazas": h = rnd.uniform(-math.pi, math.pi)
                if not clear(x, y, 0.33): continue
                if rnd.random() < 0.22:
                    x2, y2 = x - math.sin(h) * 0.62, y + math.cos(h) * 0.62
                    wa2 = walk_at(x2, y2)
                    if wa2 and clear(x2, y2, 0.33):
                        n1 = pick(WALK); n2 = pick([v for v in WALK if v != n1])
                        put(n1, x, y, z, h); put(n2, x2, y2, wa2[0], h + rnd.uniform(-0.06, 0.06)); continue
                put(pick(WALK), x, y, z, h)
            elif u < 0.84 or walk[wa[1]]["kind"] == "plazas" and u < 0.92:
                m = rnd.choice([2, 2, 2, 3, 3, 4]); R = 0.42 + 0.1 * m
                if not clear(x, y, R + 0.3): continue
                a0 = rnd.uniform(0, 2 * math.pi); names = rnd.sample(STAND, min(m, len(STAND)))
                for i, nm in enumerate(names):
                    a = a0 + 2 * math.pi * i / m + rnd.uniform(-0.3, 0.3)
                    px, py = x + R * math.cos(a), y + R * math.sin(a)
                    wa2 = walk_at(px, py)
                    if not wa2: continue
                    out.append((nm, px, py, None, rnd.uniform(0.95, 1.05), a + math.pi + rnd.uniform(-0.35, 0.35), wa2[0]))
                add_pt(x, y, R + 0.3)
            else:
                if not clear(x, y, 0.35): continue
                put(pick(STAND), x, y, z, rnd.uniform(-math.pi, math.pi), rad=0.35)
    # sitting on the Yard lawns
    LAND = json.load(open(os.path.join(HERE, "gis", "landcover.json")))
    rows = {}
    for (lx0, lx1, ly0, ly1) in LAND["lawn"]:
        if _pip_rings((lx0 + lx1) / 2, ly0, [YARD]): rows.setdefault(round(ly0 * 2), []).append((lx0, lx1))
    def on_lawn(x, y, m=1.0):
        for dy in (-m, 0, m):
            if not any(a + m <= x <= b - m for (a, b) in rows.get(round(math.floor((y + dy) * 2)), [])): return False
        return True
    lawn_rows = [(k / 2.0, a, b) for k, v in rows.items() for (a, b) in v if b - a > 3]
    ng = 0
    for _ in range(4000):
        if ng >= 34 or not lawn_rows: break
        yy, a, b = rnd.choice(lawn_rows); x = rnd.uniform(a, b); y = yy + 0.25
        if not on_lawn(x, y, 1.5) or not clear(x, y, 1.6, pad_edges=1.0): continue
        m = rnd.choice([1, 2, 2, 3]); a0 = rnd.uniform(0, 2 * math.pi)
        for i in range(m):
            a = a0 + 2 * math.pi * i / m; R = 0.0 if m == 1 else 0.75
            px, py = x + R * math.cos(a), y + R * math.sin(a)
            rot = a + math.pi + rnd.uniform(-0.4, 0.4) if m > 1 else rnd.uniform(-math.pi, math.pi)
            px -= 0.35 * math.cos(rot); py -= 0.35 * math.sin(rot)
            out.append((rnd.choice(GROUND), px, py, None, 1.0, rot, 0.10))
        add_pt(x, y, 1.6); ng += 1
    # waiting at the curb in the busy zones
    for r in SITE["curbs"]:
        P = r["p"]
        for a, b in zip(P, P[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 3: continue
            mx_, my_ = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            if _dens(mx_, my_) < 0.03 or rnd.random() > 0.12: continue
            tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            for sg in (1, -1):
                nx, ny = sg * ty, -sg * tx
                x, y = mx_ + nx * 0.8, my_ + ny * 0.8
                wa = walk_at(x, y)
                if wa and walk[wa[1]]["kind"] == "sidewalks" and clear(x, y, 0.35, pad_edges=0.3):
                    put(pick(STAND), x, y, wa[0], math.atan2(-ny, -nx) + rnd.uniform(-0.3, 0.3), rad=0.35); break
    return out


if __name__ == "__main__":
    import sys
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build_library(args or None)
