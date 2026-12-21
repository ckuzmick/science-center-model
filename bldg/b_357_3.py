"""357-3: Holyoke Center / Smith Campus Center (1966 Sert, Jackson & Gourley; 2018 Hopkins renovation) -
southern tower wing, Harvard Square. Exposed board-formed concrete frame on a 1.5 m module: full-height column
fins, spandrel ledges, recessed bronze-framed glazing with hopper rails, Sert's coloured infill panels and sun-shade
hoods, recessed glazed ground-floor arcade, coped parapet, flat roof with mechanical penthouse. Walls shared with
the main block (357-2) are omitted to avoid double faces."""
from sc_lib import *
import math, random, json, os

K = "b357_3_"


def materials(M):
    M[K + "conc"] = mat_concrete(K + "conc", (0.55, 0.53, 0.49), joint_u=1.5, joint_v=0.0, rough=0.85, stain=0.45, speck=0.12)
    M[K + "conc2"] = mat_concrete(K + "conc2", (0.50, 0.48, 0.45), rough=0.85, stain=0.5, speck=0.1)
    M[K + "frame"] = mat_paint(K + "frame", (0.08, 0.065, 0.05), rough=0.35, metallic=0.6)
    M[K + "mull"] = mat_paint(K + "mull", (0.08, 0.065, 0.05), rough=0.35, metallic=0.6)
    M[K + "red"] = mat_paint(K + "red", (0.42, 0.06, 0.04), rough=0.5)
    M[K + "yel"] = mat_paint(K + "yel", (0.62, 0.45, 0.06), rough=0.5)
    M[K + "blu"] = mat_paint(K + "blu", (0.05, 0.12, 0.30), rough=0.5)
    M[K + "roof"] = mat_membrane(K + "roof", (0.45, 0.45, 0.43))
    M[K + "mech"] = mat_paint(K + "mech", (0.60, 0.61, 0.60), rough=0.5, metallic=0.4)
    M[K + "soffit"] = mat_concrete(K + "soffit", (0.42, 0.41, 0.39), rough=0.9, stain=0.3)
    M[K + "louv"] = mat_paint(K + "louv", (0.30, 0.30, 0.29), rough=0.6, metallic=0.3)


def _ccw(P):
    a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return P if a > 0 else P[::-1]


def _neighbour_edges():
    try:
        d = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gis", "site.json")))
        for b in d["buildings"]:
            if b.get("BldgID") == "357-2":
                p = b["p"]; return [(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]
    except Exception:
        pass
    return []


def _dseg(q, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy or 1e-9
    t = max(0, min(1, ((q[0] - ax) * dx + (q[1] - ay) * dy) / L2))
    return math.hypot(q[0] - ax - t * dx, q[1] - ay - t * dy)


def _shared(a, b, E):
    pts = [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for f in (0.2, 0.5, 0.8)]
    return E and all(min(_dseg(q, *e) for e in E) < 0.6 for q in pts)


def _wall(B, F, L, He, ZG, NF, FH, rnd):
    C, C2, G = K + "conc", K + "conc2", "c_glass"
    if L < 2.2:
        B.fbox(C, F, 0, L, -0.3, 0.0, 0, He + 1.1); return
    n = max(1, round(L / 3.0)); bw = L / n
    dr = -1.6
    B.poly(G, [F.p(0, dr, 0), F.p(L, dr, 0), F.p(L, dr, ZG - 0.6), F.p(0, dr, ZG - 0.6)])
    B.fbox(K + "frame", F, 0, L, dr - 0.05, dr + 0.06, ZG - 0.6, ZG - 0.45)
    B.fbox(C2, F, 0, L, dr - 0.05, dr, ZG - 0.45, ZG)
    B.fbox(K + "frame", F, 0, L, dr - 0.05, dr + 0.06, 0, 0.12)
    B.poly(K + "soffit", [F.p(0, dr, ZG), F.p(0, 0.0, ZG), F.p(L, 0.0, ZG), F.p(L, dr, ZG)])
    for i in range(n + 1):
        s = min(max(i * bw, 0.25), L - 0.25)
        B.fbox(C, F, s - 0.25, s + 0.25, -0.25, 0.25, 0, ZG)
        B.fbox(K + "frame", F, s - 0.04, s + 0.04, dr, dr + 0.08, 0, ZG - 0.45)
        if i < n:
            m = i * bw + bw / 2
            B.fbox(K + "mull", F, m - 0.025, m + 0.025, dr, dr + 0.06, 0, ZG - 0.6)
            if i % 4 == 1:
                B.fbox("c_door", F, m - 0.9, m + 0.9, dr, dr + 0.04, 0, 2.4)
                B.fbox(K + "mull", F, m - 0.02, m + 0.02, dr, dr + 0.08, 0, 2.4)
                B.fbox(K + "frame", F, m - 0.95, m + 0.95, dr, dr + 0.08, 2.4, 2.5)
    B.fbox(C, F, 0, L, -0.3, 0.12, ZG - 0.05, ZG + 0.9)
    for i in range(n + 1):
        s = min(max(i * bw, 0.18), L - 0.18)
        B.fbox(C, F, s - 0.18, s + 0.18, -0.35, 0.38, ZG, He)
    for k in range(NF):
        z0 = ZG + k * FH; zs = z0 + 0.95; zt = z0 + FH
        if k > 0:
            B.fbox(C, F, 0, L, -0.35, 0.22, z0 - 0.05, zs)
            B.fbox(C2, F, 0, L, 0.22, 0.26, z0 - 0.05, z0 + 0.02)            # drip edge
        for i in range(n):
            a, b = i * bw + 0.18, (i + 1) * bw - 0.18
            if b - a < 0.4: continue
            if rnd.random() < 0.08:
                B.fbox(rnd.choice((K + "red", K + "yel", K + "blu")), F, a, b, -0.35, -0.3, zs, zt); continue
            dd = -0.35
            B.poly(G, [F.p(a, dd, zs), F.p(b, dd, zs), F.p(b, dd, zt - 0.25), F.p(a, dd, zt - 0.25)])
            B.fbox(C2, F, a, b, dd - 0.05, dd + 0.02, zt - 0.25, zt)
            t = 0.05; S = K + "frame"
            B.fbox(S, F, a, b, dd, dd + 0.07, zs, zs + t); B.fbox(S, F, a, b, dd, dd + 0.07, zt - 0.25 - t, zt - 0.25)
            c = (a + b) / 2
            B.fbox(K + "mull", F, c - 0.025, c + 0.025, dd, dd + 0.06, zs, zt - 0.25)
            B.fbox(K + "mull", F, a, b, dd, dd + 0.06, zs + 0.55, zs + 0.59)
            if (i + k) % 3 == 0:
                B.fbox(C, F, a, b, -0.35, 0.55, zt - 0.32, zt - 0.22)
                B.fbox(C, F, a, a + 0.06, 0.0, 0.55, zt - 0.6, zt - 0.22)
                B.fbox(C, F, b - 0.06, b, 0.0, 0.55, zt - 0.6, zt - 0.22)
    B.fbox(C, F, 0, L, -0.35, 0.25, He - 0.05, He + 1.1)
    B.fbox(C2, F, -0.05, L + 0.05, -0.4, 0.3, He + 1.1, He + 1.2)


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P]); rnd = random.Random(3573)
    E = _neighbour_edges()
    ZG = 4.6; NF = 9; FH = (He - ZG) / NF
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        if _shared(a, b, E):
            B.fbox(K + "conc", F, 0, L, -0.3, 0.0, He - 0.05, He + 1.2)    # parapet only on party wall
            continue
        _wall(B, F, L, He, ZG, NF, FH, rnd)
    B.poly(K + "roof", [(p[0], p[1], He + 0.4) for p in P])
    B.poly(K + "soffit", [(p[0], p[1], ZG - 0.01) for p in P][::-1])
    # mechanical penthouse + rooftop units, aligned with the long axis (~52 deg)
    cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    F = Frame(cx, cy, 0.618, 0.786)
    zt = max(He + 3.5, Ht - 0.3)
    B.fbox(K + "conc", F, -7, 7, -4, 4, He + 0.4, zt)
    B.fbox(K + "conc2", F, -7.2, 7.2, -4.2, 4.2, zt, zt + 0.3)
    for j in range(-6, 7, 2):
        B.fbox(K + "louv", F, j - 0.7, j + 0.7, 4.0, 4.08, He + 2.0, zt - 1.5)
        B.fbox(K + "louv", F, j - 0.7, j + 0.7, -4.08, -4.0, He + 2.0, zt - 1.5)
    for (s, d) in ((-11, 0), (11, -1.5), (11, 2.5)):
        B.fbox(K + "mech", F, s - 1.6, s + 1.6, d - 1.0, d + 1.0, He + 0.4, He + 2.2)
        x, y, _ = F.p(s, d, 0)
        B.cyl(K + "mech", x, y, 0.6, He + 2.2, He + 2.5, seg=16)
