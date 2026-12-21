"""241-45: Mallinckrodt Laboratory (1927-28, Coolidge Shepley Bulfinch & Abbott), 12 Oxford Street.
Long Georgian-Revival red-brick chemistry laboratory with east wings (comb plan). Limestone water table and raised
basement, granite-like base, limestone belt course over the ground storey, regular bays of 12-over-12 double-hung
sash with stone sills and splayed flat-arch keystone lintels, limestone entrance frontispiece with pilasters and
pediment on Oxford Street, modillioned stone cornice, brick parapet with stone coping, flat roof with brick
penthouses, fume-hood exhaust stacks and mechanical units."""
from sc_lib import *
import math

K = "b241_45_"
BAY = 3.2
ZB = 1.3          # raised basement / water table


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.34, 0.13, 0.08), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.6, 0.57, 0.5))
    M[K + "sash"] = mat_paint(K + "sash", (0.86, 0.85, 0.80), rough=0.4, dirt=0.12)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.86, 0.85, 0.80), rough=0.4, dirt=0.12)
    M[K + "door"] = mat_paint(K + "door", (0.06, 0.09, 0.07), rough=0.35)
    M[K + "roof"] = mat_membrane(K + "roof", (0.42, 0.42, 0.40))
    M[K + "mech"] = mat_paint(K + "mech", (0.62, 0.63, 0.62), rough=0.5, metallic=0.4)
    M[K + "stack"] = mat_paint(K + "stack", (0.55, 0.56, 0.56), rough=0.35, metallic=0.8)
    M[K + "modillion"] = M[K + "stone"]


def _window(B, F, a, b, zb, zt, W):
    d = 0.3
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    S = K + "sash"; t = 0.08; dd = -d + 0.08
    B.fbox(S, F, a, b, -d, dd, zb, zb + t); B.fbox(S, F, a, b, -d, dd, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, dd, zb, zt); B.fbox(S, F, b - t, b, -d, dd, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, -d, dd + 0.03, zm - 0.04, zm + 0.04)          # meeting rail
    m = K + "muntin"
    for j in (1, 2, 3):
        s = a + (b - a) * j / 4
        B.fbox(m, F, s - 0.015, s + 0.015, -d, dd - 0.01, zb, zt)
    for z0, z1 in ((zb, zm), (zm, zt)):
        for j in (1, 2):
            z = z0 + (z1 - z0) * j / 3
            B.fbox(m, F, a, b, -d, dd - 0.01, z - 0.015, z + 0.015)
    B.fbox(K + "stone", F, a - 0.1, b + 0.1, -0.02, 0.09, zb - 0.13, zb)     # sill
    # splayed flat arch with keystone
    c = (a + b) / 2
    B.poly(K + "stone", [F.p(a - 0.18, 0.03, zt + 0.42), F.p(a, 0.03, zt), F.p(b, 0.03, zt), F.p(b + 0.18, 0.03, zt + 0.42)])
    B.fbox(K + "stone", F, a - 0.18, b + 0.18, 0.0, 0.03, zt, zt + 0.42)
    B.fbox(K + "stone", F, c - 0.14, c + 0.14, 0.0, 0.07, zt - 0.05, zt + 0.48)


def _entrance(B, F, c, W, zt):
    a, b = c - 0.625, c + 0.625; d = 0.6; z0 = ZB
    for s_ in (a, b):
        B.poly(K + "stone", [F.p(s_, 0, z0), F.p(s_, -d, z0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(K + "stone", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, -d, z0), F.p(a, 0, z0), F.p(b, 0, z0), F.p(b, -d, z0)])
    B.fbox(K + "door", F, a + 0.04, c - 0.01, -d, -d + 0.07, z0, zt - 1.0)
    B.fbox(K + "door", F, c + 0.01, b - 0.04, -d, -d + 0.07, z0, zt - 1.0)
    B.fbox("c_glass", F, a + 0.15, c - 0.12, -d + 0.06, -d + 0.08, z0 + 1.1, zt - 1.3)
    B.fbox("c_glass", F, c + 0.12, b - 0.15, -d + 0.06, -d + 0.08, z0 + 1.1, zt - 1.3)
    B.fbox(K + "sash", F, a, b, -d, -d + 0.09, zt - 1.0, zt - 0.88)
    B.fbox("c_glass", F, a, b, -d, -d + 0.03, zt - 0.88, zt)               # transom
    for k in range(1, 4):
        s = a + (b - a) * k / 4
        B.fbox(K + "muntin", F, s - 0.025, s + 0.025, -d, -d + 0.06, zt - 0.88, zt)
    # frontispiece: pilasters, entablature, pediment
    for s0 in (a - 0.75, b + 0.15):
        B.fbox(K + "stone", F, s0, s0 + 0.6, 0.0, 0.3, z0, z0 + 0.5)
        B.fbox(K + "stone", F, s0 + 0.05, s0 + 0.55, 0.0, 0.22, z0 + 0.5, zt + 0.2)
        B.fbox(K + "stone", F, s0, s0 + 0.6, 0.0, 0.3, zt + 0.2, zt + 0.4)
    for s0 in (a - 0.15, b):
        B.fbox(K + "stone", F, s0, s0 + 0.15, 0.0, 0.12, z0, zt + 0.4)     # door architrave
    B.fbox(K + "stone", F, a - 0.15, b + 0.15, 0.0, 0.12, zt, zt + 0.4)
    e0, e1 = a - 0.9, b + 0.9
    B.fbox(K + "stone", F, e0, e1, 0.0, 0.3, zt + 0.4, zt + 1.1)
    B.fbox(K + "stone", F, e0 - 0.1, e1 + 0.1, 0.0, 0.42, zt + 1.1, zt + 1.3)
    zp = zt + 1.3; h = 1.1
    for dd in (0.0, 0.3):
        B.poly(K + "stone", [F.p(e0, dd, zp), F.p(e1, dd, zp), F.p(c, dd, zp + h)][:: (1 if dd else -1)])
    B.poly(K + "stone", [F.p(e0 - 0.1, 0.0, zp), F.p(c, 0.0, zp + h + 0.1), F.p(c, 0.42, zp + h + 0.1), F.p(e0 - 0.1, 0.42, zp)])
    B.poly(K + "stone", [F.p(c, 0.0, zp + h + 0.1), F.p(e1 + 0.1, 0.0, zp), F.p(e1 + 0.1, 0.42, zp), F.p(c, 0.42, zp + h + 0.1)])
    for k in range(5):
        B.fbox("g_curb", F, a - 1.0, b + 1.0, 0.0, 2.2 - 0.4 * k, 0.0, ZB * (k + 1) / 5)


def _wall(B, F, L, He, W, door):
    nfl = 4
    ZC = He - 1.6                     # cornice bottom
    fh = (ZC - ZB) / nfl
    B.fbox(K + "stone", F, -0.06, L + 0.06, 0.0, 0.1, 0.0, ZB)              # water table / basement
    B.fbox(K + "stone", F, -0.06, L + 0.06, 0.0, 0.16, ZB - 0.15, ZB)
    zbelt = ZB + fh
    B.fbox(K + "stone", F, -0.04, L + 0.04, 0.0, 0.1, zbelt - 0.1, zbelt + 0.22)
    n = int((L - 0.8) // BAY)
    ww = 1.25
    if n < 1:
        B.poly(W, [F.p(0, 0, ZB), F.p(L, 0, ZB), F.p(L, 0, ZC), F.p(0, 0, ZC)])
    else:
        mg = (L - n * BAY) / 2
        dbay = n // 2 if door else None
        # window columns: wall split into vertical strips
        cols = [mg + (i + 0.5) * BAY for i in range(n)]
        edges = [0.0]
        for c in cols: edges += [c - ww / 2, c + ww / 2]
        edges.append(L)
        for k in range(nfl):
            z0 = ZB + k * fh; z1 = z0 + fh
            zb = z0 + 0.85; zt = z1 - 0.75
            if k == 0: zb = z0 + 0.75
            # solid piers between columns
            for j in range(0, len(edges), 2):
                s0, s1 = edges[j], edges[j + 1]
                if s1 > s0 + 1e-3:
                    B.poly(W, [F.p(s0, 0, z0), F.p(s1, 0, z0), F.p(s1, 0, z1), F.p(s0, 0, z1)])
            for i, c in enumerate(cols):
                a, b = c - ww / 2, c + ww / 2
                if i == dbay and k == 0:
                    a2, b2 = c - 1.1, c + 1.1
                    if a2 < edges[2 * i] + 0.05: pass
                    # widen: wall pieces around the doorway within the column
                    ze = z1 - 0.2
                    B.poly(W, [F.p(a, 0, ze), F.p(b, 0, ze), F.p(b, 0, z1), F.p(a, 0, z1)])
                    continue
                B.poly(W, [F.p(a, 0, z0), F.p(b, 0, z0), F.p(b, 0, zb), F.p(a, 0, zb)])
                B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, 0, z1), F.p(a, 0, z1)])
                _window(B, F, a, b, zb, zt, W)
            # basement windows (small, under water table)
        for i, c in enumerate(cols):
            if i == dbay: continue
            B.fbox(K + "door", F, c - 0.5, c + 0.5, 0.06, 0.11, 0.25, 0.95)
            B.fbox("c_glass", F, c - 0.42, c + 0.42, 0.11, 0.12, 0.32, 0.88)
        if dbay is not None:
            c = cols[dbay]
            # doorway replaces the window opening; brick infill between window column and door is wall strip
            _entrance(B, F, c, W, ZB + fh - 0.2 - ZB * 0 - 0.0)
    # quoins at corners
    for s in (0.0, L - 0.55):
        k = 0
        z = ZB
        while z < ZC - 0.3:
            w2 = 0.55 if k % 2 == 0 else 0.35
            ss = s if s == 0.0 else L - w2
            B.fbox(K + "stone", F, ss, ss + w2, 0.0, 0.04, z, z + 0.42)
            z += 0.5; k += 1
    # brick frieze + modillioned cornice + parapet
    B.poly(W, [F.p(0, 0, ZC), F.p(L, 0, ZC), F.p(L, 0, He), F.p(0, 0, He)])
    B.fbox(K + "stone", F, -0.1, L + 0.1, 0.0, 0.15, ZC, ZC + 0.3)
    B.fbox(K + "stone", F, -0.2, L + 0.2, 0.0, 0.3, ZC + 0.3, ZC + 0.45)
    B.fbox(K + "stone", F, -0.4, L + 0.4, 0.0, 0.62, ZC + 0.78, ZC + 1.0)
    B.fbox(K + "stone", F, -0.3, L + 0.3, 0.0, 0.5, ZC + 0.66, ZC + 0.78)
    s = 0.3
    while s < L - 0.3:
        B.fbox(K + "modillion", F, s - 0.07, s + 0.07, 0.0, 0.5, ZC + 0.45, ZC + 0.66)
        s += 0.6
    B.poly(W, [F.p(0, 0, He), F.p(L, 0, He), F.p(L, 0, He + 0.9), F.p(0, 0, He + 0.9)])
    B.poly(W, [F.p(L, -0.35, He), F.p(0, -0.35, He), F.p(0, -0.35, He + 0.9), F.p(L, -0.35, He + 0.9)])
    B.fbox(K + "stone", F, -0.05, L + 0.05, -0.42, 0.08, He + 0.9, He + 1.05)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) < 0:
        P = P[::-1]
    W = K + "brick"
    n = len(P)
    # main entrance: longest west-facing edge (Oxford Street)
    best, bi = 0, -1
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if F.n[0] < -0.9 and L > best: best, bi = L, i
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.3: continue
        _wall(B, F, L, He, W, i == bi)
    # roof
    B.poly(K + "roof", [(p[0], p[1], He - 0.05) for p in P])
    # penthouses, stacks, mech
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    zr = He
    ph = [(76.0, 86.0, 35.0, 52.0), (76.0, 86.0, 88.0, 102.0), (100.0, 112.0, 58.0, 68.0)]
    for (x0, x1, y0, y1) in ph:
        top = min(Ht, zr + 4.8)
        B.box(W, x0, x1, y0, y1, zr, top)
        B.box(K + "stone", x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, top, top + 0.2)
        for k in range(int((y1 - y0) // 3)):
            yy = y0 + 1.5 + 3 * k
            B.box(K + "mech", x1, x1 + 0.08, yy - 0.6, yy + 0.6, zr + 1.2, zr + 3.0)
    stacks = [(78, 24), (84, 24), (78, 60), (84, 66), (78, 75), (84, 82), (95, 92), (110, 95), (118, 60), (78, 110), (84, 110), (95, 63)]
    for (x, y) in stacks:
        B.cyl(K + "stack", x, y, 0.28, zr, zr + 3.6, seg=12)
        B.cyl(K + "stack", x, y, 0.36, zr + 3.6, zr + 3.75, seg=12)
    for (x, y) in ((92, 60), (105, 96), (80, 70)):
        B.box(K + "mech", x - 1.6, x + 1.6, y - 1.0, y + 1.0, zr, zr + 1.6)
        B.box(K + "mech", x - 1.4, x + 1.4, y - 0.8, y + 0.8, zr + 1.6, zr + 1.7)
