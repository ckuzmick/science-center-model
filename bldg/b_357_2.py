"""357-2: Holyoke Center / Smith Campus Center (1966, Sert, Jackson & Gourley), Harvard Square.
Exposed board-formed concrete frame on a 1.5 m module: deep column fins and spandrel ledges, recessed bronze-framed
glazing with Sert's coloured infill panels and projecting sun-shade hoods, a recessed glazed ground-floor arcade,
coped parapet, flat membrane roof with concrete mechanical penthouse and rooftop units."""
from sc_lib import *
import math, random

K = "b357_2_"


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


def _ccw(P):
    a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return P if a > 0 else P[::-1]


def _wall(B, F, L, He, ZG, NF, FH, rnd):
    C, C2, G = K + "conc", K + "conc2", "c_glass"
    if L < 2.2:
        B.fbox(C, F, 0, L, -0.3, 0.0, 0, He); return
    n = max(1, round(L / 3.0)); bw = L / n
    # ground-floor arcade: recessed storefront, piers, soffit, fascia
    dr = -1.6
    B.poly(G, [F.p(0, dr, 0), F.p(L, dr, 0), F.p(L, dr, ZG - 0.6), F.p(0, dr, ZG - 0.6)])
    B.fbox(K + "frame", F, 0, L, dr - 0.05, dr + 0.06, ZG - 0.6, ZG - 0.45)
    B.fbox(C2, F, 0, L, dr - 0.05, dr, ZG - 0.45, ZG)
    B.fbox(K + "frame", F, 0, L, dr - 0.05, dr + 0.06, 0, 0.12)
    B.poly(K + "soffit", [F.p(0, dr, ZG), F.p(0, 0.0, ZG), F.p(L, 0.0, ZG), F.p(L, dr, ZG)])
    for i in range(n + 1):
        s = min(max(i * bw, 0.25), L - 0.25)
        B.fbox(C, F, s - 0.25, s + 0.25, -0.25, 0.25, 0, ZG)               # arcade pier
        B.fbox(K + "frame", F, s - 0.04, s + 0.04, dr, dr + 0.08, 0, ZG - 0.45)
        if i < n:
            m = i * bw + bw / 2
            B.fbox(K + "mull", F, m - 0.025, m + 0.025, dr, dr + 0.06, 0, ZG - 0.6)
            if i % 4 == 1:
                B.fbox("c_door", F, m - 0.9, m + 0.9, dr, dr + 0.04, 0, 2.4)  # entry pair
                B.fbox(K + "mull", F, m - 0.02, m + 0.02, dr, dr + 0.08, 0, 2.4)
    B.fbox(C, F, 0, L, -0.3, 0.12, ZG - 0.05, ZG + 0.9)                     # first-floor fascia
    # upper floors
    for i in range(n + 1):                                                  # column fins, full height
        s = min(max(i * bw, 0.18), L - 0.18)
        B.fbox(C, F, s - 0.18, s + 0.18, -0.35, 0.38, ZG, He)
    for k in range(NF):
        z0 = ZG + k * FH; zs = z0 + 0.95; zt = z0 + FH
        if k > 0: B.fbox(C, F, 0, L, -0.35, 0.22, z0 - 0.05, zs)            # spandrel ledge
        for i in range(n):
            a, b = i * bw + 0.18, (i + 1) * bw - 0.18
            if b - a < 0.4: continue
            r = rnd.random()
            if r < 0.07:
                B.fbox(rnd.choice((K + "red", K + "yel", K + "blu")), F, a, b, -0.35, -0.3, zs, zt); continue
            dd = -0.35
            B.poly(G, [F.p(a, dd, zs), F.p(b, dd, zs), F.p(b, dd, zt - 0.25), F.p(a, dd, zt - 0.25)])
            B.fbox(C2, F, a, b, dd - 0.05, dd + 0.02, zt - 0.25, zt)          # head panel
            t = 0.05; S = K + "frame"
            B.fbox(S, F, a, b, dd, dd + 0.07, zs, zs + t); B.fbox(S, F, a, b, dd, dd + 0.07, zt - 0.25 - t, zt - 0.25)
            c = (a + b) / 2
            B.fbox(K + "mull", F, c - 0.025, c + 0.025, dd, dd + 0.06, zs, zt - 0.25)
            B.fbox(K + "mull", F, a, b, dd, dd + 0.06, zs + 0.55, zs + 0.59)  # hopper rail
            if (i + k) % 3 == 0:                                              # Sert sun-shade hood
                B.fbox(C, F, a, b, -0.35, 0.55, zt - 0.32, zt - 0.22)
    B.fbox(C, F, 0, L, -0.35, 0.25, He - 0.05, He + 1.1)                    # parapet band
    B.fbox(C2, F, -0.05, L + 0.05, -0.4, 0.3, He + 1.1, He + 1.2)           # coping


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P]); rnd = random.Random(3572)
    ZG = 4.6; NF = 9; FH = (He - ZG) / NF
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        _wall(B, F, L, He, ZG, NF, FH, rnd)
    B.poly(K + "roof", [(p[0], p[1], He + 0.4) for p in P])
    B.poly(K + "soffit", [(p[0], p[1], ZG - 0.01) for p in P][::-1])
    # mechanical penthouse along slab axis
    cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    F = Frame(cx, cy, 0.618, 0.786)
    B.fbox(K + "conc", F, -14, 14, -5, 5, He + 0.4, Ht - 0.3)
    B.fbox(K + "conc2", F, -14.2, 14.2, -5.2, 5.2, Ht - 0.3, Ht)
    for j in range(-13, 14, 2):
        B.fbox("louver", F, j - 0.7, j + 0.7, 5.0, 5.08, He + 2.0, Ht - 1.5)
        B.fbox("louver", F, j - 0.7, j + 0.7, -5.08, -5.0, He + 2.0, Ht - 1.5)
    for (s, d) in ((-22, 0), (20, -2), (22, 3), (-20, 4)):
        B.fbox(K + "mech", F, s - 2, s + 2, d - 1.2, d + 1.2, He + 0.4, He + 2.4)
        B.cyl(K + "mech", F.p(s, d, 0)[0], F.p(s, d, 0)[1], 0.7, He + 2.4, He + 2.7, seg=16)
