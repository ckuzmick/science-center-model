"""357-9: Harvard Cooperative Society (The Coop), 1400 Mass Ave / Palmer St, Harvard Square.
Neo-Georgian red-brick commercial block: limestone base with bronze shopfronts, four brick upper storeys with
recessed 6/6 sash in limestone surrounds, belt courses, modillion cornice, brick parapet, flat roof with
penthouse and mechanicals."""
from sc_lib import *
import random

K = "b357_9_"


def materials(M):
    M[K + "sash"] = mat_paint(K + "sash", (0.90, 0.89, 0.84), rough=0.4)
    M[K + "mun"] = mat_paint(K + "mun", (0.90, 0.89, 0.84), rough=0.4)
    M[K + "bronze"] = mat_paint(K + "bronze", (0.10, 0.07, 0.04), rough=0.35, metallic=0.7)
    M[K + "awn"] = mat_paint(K + "awn", (0.32, 0.04, 0.05), rough=0.8)
    M[K + "roof"] = mat_membrane(K + "roof", (0.42, 0.42, 0.40))
    M[K + "mech"] = mat_paint(K + "mech", (0.62, 0.63, 0.62), rough=0.5, metallic=0.4)
    M[K + "dent"] = mat_paint(K + "dent", (0.80, 0.77, 0.70), rough=0.6)


def _ccw(P):
    a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return P if a > 0 else P[::-1]


BR, LI, G = "c_brick2", "c_lime", "c_glass"


def _window(B, F, a, b, z0, z1, rv=-0.22):
    S, M = K + "sash", K + "mun"
    # reveal
    B.fbox(BR, F, a - 0.02, a, rv, 0.0, z0, z1); B.fbox(BR, F, b, b + 0.02, rv, 0.0, z0, z1)
    B.poly(G, [F.p(a, rv, z0), F.p(b, rv, z0), F.p(b, rv, z1), F.p(a, rv, z1)])
    t = 0.06
    B.fbox(S, F, a, b, rv, rv + 0.07, z0, z0 + t); B.fbox(S, F, a, b, rv, rv + 0.07, z1 - t, z1)
    B.fbox(S, F, a, a + t, rv, rv + 0.07, z0, z1); B.fbox(S, F, b - t, b, rv, rv + 0.07, z0, z1)
    zm = (z0 + z1) / 2
    B.fbox(S, F, a, b, rv, rv + 0.09, zm - 0.03, zm + 0.03)        # meeting rail
    for j in (1, 2):
        s = a + (b - a) * j / 3
        B.fbox(M, F, s - 0.015, s + 0.015, rv, rv + 0.05, z0, z1)
    for zz in ((z0 + zm) / 2, (zm + z1) / 2):
        B.fbox(M, F, a, b, rv, rv + 0.05, zz - 0.015, zz + 0.015)
    B.fbox(LI, F, a - 0.08, b + 0.08, -0.05, 0.07, z0 - 0.12, z0)    # sill
    B.fbox(LI, F, a - 0.15, b + 0.15, -0.02, 0.05, z1, z1 + 0.32)    # flat-arch lintel
    B.fbox(LI, F, (a + b) / 2 - 0.14, (a + b) / 2 + 0.14, -0.02, 0.08, z1, z1 + 0.36)  # keystone


def _wall(B, F, L, He, ZG, NF, FH):
    if L < 2.5:
        B.fbox(BR, F, 0, L, -0.35, 0.0, ZG, He); B.fbox(LI, F, 0, L, -0.35, 0.05, 0, ZG)
        B.fbox(LI, F, 0, L, -0.35, 0.3, He, He + 0.35); B.fbox(BR, F, 0, L, -0.35, 0.0, He + 0.35, He + 1.2)
        return
    n = max(1, int(L / 3.2)); bw = L / n
    # ---- ground floor: limestone piers + bronze shopfronts
    dr = -0.35
    for i in range(n + 1):
        s = min(max(i * bw, 0.35), L - 0.35)
        B.fbox(LI, F, s - 0.35, s + 0.35, -0.35, 0.06, 0, ZG)
        B.fbox(LI, F, s - 0.42, s + 0.42, -0.35, 0.1, 0, 0.5)       # plinth
    for i in range(n):
        a, b = i * bw + 0.35, (i + 1) * bw - 0.35
        if b - a < 0.6: continue
        B.fbox(K + "bronze", F, a, b, dr - 0.05, dr + 0.05, 0, 0.55)   # stall riser
        B.poly(G, [F.p(a, dr, 0.55), F.p(b, dr, 0.55), F.p(b, dr, ZG - 1.1), F.p(a, dr, ZG - 1.1)])
        B.fbox(K + "bronze", F, a, b, dr, dr + 0.08, ZG - 1.1, ZG - 0.95)  # transom bar
        B.poly(G, [F.p(a, dr, ZG - 0.95), F.p(b, dr, ZG - 0.95), F.p(b, dr, ZG - 0.35), F.p(a, dr, ZG - 0.35)])
        B.fbox(LI, F, a, b, dr - 0.02, 0.0, ZG - 0.35, ZG)
        for s in (a, b - 0.06):
            B.fbox(K + "bronze", F, s, s + 0.06, dr, dr + 0.08, 0.55, ZG - 0.35)
        c = (a + b) / 2
        if i % 3 == 1:
            B.fbox("c_door", F, c - 0.8, c + 0.8, dr - 0.02, dr + 0.03, 0, 2.5)
            B.fbox(K + "bronze", F, c - 0.03, c + 0.03, dr, dr + 0.07, 0, 2.5)
        else:
            B.fbox(K + "bronze", F, c - 0.025, c + 0.025, dr, dr + 0.06, 0.55, ZG - 1.1)
        if i % 2 == 0:                                                       # canvas awning
            B.poly(K + "awn", [F.p(a, 0.05, ZG - 1.0), F.p(b, 0.05, ZG - 1.0), F.p(b, 1.1, ZG - 1.6), F.p(a, 1.1, ZG - 1.6)])
            B.poly(K + "awn", [F.p(a, 1.1, ZG - 1.6), F.p(b, 1.1, ZG - 1.6), F.p(b, 1.1, ZG - 1.85), F.p(a, 1.1, ZG - 1.85)])
    B.fbox(LI, F, 0, L, -0.35, 0.16, ZG, ZG + 0.45)                       # sign band / belt
    B.fbox(LI, F, -0.05, L + 0.05, -0.35, 0.22, ZG + 0.45, ZG + 0.55)
    # ---- brick upper storeys
    B.fbox(BR, F, 0, L, -0.35, -0.22, ZG + 0.55, He)                      # back plane behind reveals
    for k in range(NF):
        z0 = ZG + 0.55 + k * FH; zs = z0 + 0.85; zt = z0 + FH - 0.55
        if k == 0: zs = z0 + 0.7
        for i in range(n):
            a, b = i * bw + 0.55, (i + 1) * bw - 0.55
            # brick wall around the window opening (faces flush at d=0)
            B.fbox(BR, F, i * bw, a, -0.22, 0.0, z0, z0 + FH)
            B.fbox(BR, F, b, (i + 1) * bw, -0.22, 0.0, z0, z0 + FH)
            B.fbox(BR, F, a, b, -0.22, 0.0, z0, zs)
            B.fbox(BR, F, a, b, -0.22, 0.0, zt, z0 + FH)
            _window(B, F, a, b, zs, zt)
        if k == 0:
            B.fbox(LI, F, 0, L, -0.22, 0.06, z0 + FH - 0.12, z0 + FH)        # belt course
    for i in (0, n):                                                         # corner quoins
        s = 0 if i == 0 else L - 0.6
        for q in range(int((He - ZG - 0.6) / 0.6)):
            if q % 2 == 0:
                B.fbox(LI, F, s, s + 0.6, -0.05, 0.03, ZG + 0.6 + q * 0.6, ZG + 1.1 + q * 0.6)
    # ---- cornice with modillions, parapet
    B.fbox(LI, F, -0.05, L + 0.05, -0.22, 0.12, He - 0.4, He - 0.15)
    B.fbox(LI, F, -0.1, L + 0.1, -0.22, 0.55, He - 0.15, He + 0.05)
    nd = int(L / 0.55)
    for j in range(nd):
        s = (j + 0.5) * L / nd
        B.fbox(K + "dent", F, s - 0.08, s + 0.08, 0.12, 0.5, He - 0.4, He - 0.15)
    B.fbox(LI, F, -0.12, L + 0.12, -0.22, 0.62, He + 0.05, He + 0.25)
    B.fbox(BR, F, 0, L, -0.35, 0.0, He + 0.25, He + 1.2)
    B.fbox(LI, F, -0.03, L + 0.03, -0.4, 0.06, He + 1.2, He + 1.32)


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    ZG = 4.8; NF = 4; FH = (He - ZG - 0.55) / NF
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        _wall(B, F, L, He, ZG, NF, FH)
    B.poly(K + "roof", [(p[0], p[1], He + 0.3) for p in P])
    B.poly(LI, [(p[0], p[1], 0.02) for p in P][::-1])
    cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    F = Frame(cx, cy, 0.62, 0.785)
    B.fbox(BR, F, -6, 6, -4, 4, He + 0.3, He + 3.4)                       # stair/elevator penthouse
    B.fbox(LI, F, -6.1, 6.1, -4.1, 4.1, He + 3.4, He + 3.6)
    for j in range(-5, 6, 2):
        B.fbox("louver", F, j - 0.6, j + 0.6, 4.0, 4.06, He + 1.2, He + 2.8)
    for (s, d) in ((-12, 3), (10, -4), (12, 4), (-11, -5)):
        B.fbox(K + "mech", F, s - 1.6, s + 1.6, d - 1.0, d + 1.0, He + 0.3, He + 2.0)
        x, y, _ = F.p(s, d, 0)
        B.cyl(K + "mech", x, y, 0.55, He + 2.0, He + 2.3, seg=16)
