"""318-25 - Lehman Hall (Harvard Yard SW corner, on Mass Ave by Johnston Gate; Dudley House / Georgian Revival 1925).
Red brick Flemish-bond walls on a granite base, limestone belt course + splayed keystone lintels, 12-over-12 white sash
in deep reveals, modillioned wooden cornice, slate hip roof with pedimented dormers and paired chimneys, columned entrance."""
from sc_lib import *
import math, random
import sc_site

PF = "b318_25_"


def materials(M):
    M[PF + "brick"] = mat_pbr("B318_25_Brick", "red_brick_03", 1.3, (0.21, 0.075, 0.05), sat=1.05, streak=0.25, ao=0.45,
                              ao_dist=0.5, mottle=0.2, nstrength=1.2, rot2=0.0)
    M[PF + "muntin"] = mat_paint("B318_25_Muntin", (0.72, 0.71, 0.67), rough=0.4, dirt=0.12)
    M[PF + "modillion"] = mat_paint("B318_25_Modillion", (0.70, 0.69, 0.65), rough=0.45, dirt=0.2)
    M[PF + "column"] = mat_paint("B318_25_Column", (0.74, 0.73, 0.69), rough=0.4, dirt=0.15)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _window(B, F, a, b, zb, zt, W, rows=2, cols=3, ground=False):
    d = 0.24
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm, mu = "c_trim", PF + "muntin"; t = 0.07
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(fm, F, a, b, -d + 0.01, -d + 0.07, zm - 0.035, zm + 0.035)          # meeting rail (upper sash proud)
    for k in range(1, cols):                                                    # 12-over-12 muntins
        s = a + (b - a) * k / cols
        B.fbox(mu, F, s - 0.015, s + 0.015, -d + 0.01, -d + 0.045, zb, zt)
    for half in ((zb, zm), (zm, zt)):
        for k in range(1, rows + 0):
            z = half[0] + (half[1] - half[0]) * k / rows
            B.fbox(mu, F, a, b, -d + 0.01, -d + 0.045, z - 0.015, z + 0.015)
    B.fbox("c_lime", F, a - 0.1, b + 0.1, -0.03, 0.07, zb - 0.1, zb)             # stone sill
    # splayed flat-arch lintel with keystone
    h = 0.42; sp = 0.18
    B.hexa("c_lime", [F.p(a - sp, 0.0, zt), F.p(b + sp, 0.0, zt), F.p(b + sp, 0.03, zt), F.p(a - sp, 0.03, zt),
                      F.p(a - sp - 0.18, 0.0, zt + h), F.p(b + sp + 0.18, 0.0, zt + h), F.p(b + sp + 0.18, 0.03, zt + h), F.p(a - sp - 0.18, 0.03, zt + h)])
    c = (a + b) / 2
    B.hexa("c_lime", [F.p(c - 0.13, 0.0, zt - 0.06), F.p(c + 0.13, 0.0, zt - 0.06), F.p(c + 0.13, 0.07, zt - 0.06), F.p(c - 0.13, 0.07, zt - 0.06),
                      F.p(c - 0.19, 0.0, zt + h + 0.04), F.p(c + 0.19, 0.0, zt + h + 0.04), F.p(c + 0.19, 0.07, zt + h + 0.04), F.p(c - 0.19, 0.07, zt + h + 0.04)])


def _door(B, F, c, W):
    dw, dh = 1.7, 2.75
    a, b = c - dw / 2, c + dw / 2; d = 0.35
    for s_ in (a, b): B.poly(W, [F.p(s_, 0, 0.6), F.p(s_, -d, 0.6), F.p(s_, -d, dh + 0.8), F.p(s_, 0, dh + 0.8)])
    B.poly(W, [F.p(a, 0, dh + 0.8), F.p(b, 0, dh + 0.8), F.p(b, -d, dh + 0.8), F.p(a, -d, dh + 0.8)])
    B.poly("c_door", [F.p(a, -d, 0.6), F.p(b, -d, 0.6), F.p(b, -d, dh), F.p(a, -d, dh)])
    for k in range(2):                                                          # double leaves, raised panels
        s0 = a + k * dw / 2
        for zz in ((0.8, 1.9), (2.05, 2.95)):
            B.fbox("c_door", F, s0 + 0.12, s0 + dw / 2 - 0.12, -d, -d + 0.04, zz[0], zz[1])
    B.fbox("c_trim", F, a, b, -d, -d + 0.06, dh, dh + 0.08)
    B.poly("c_glass", [F.p(a, -d, dh + 0.08), F.p(b, -d, dh + 0.08), F.p(b, -d, dh + 0.8), F.p(a, -d, dh + 0.8)])   # transom
    for k in range(1, 5):
        s = a + dw * k / 5; B.fbox(PF + "muntin", F, s - 0.02, s + 0.02, -d, -d + 0.05, dh + 0.08, dh + 0.8)
    # portico: two Doric columns + pilasters, entablature, triangular pediment
    for s in (a - 0.55, b + 0.55):
        B.cyl(PF + "column", *F.p(s, 1.6, 0)[:2], 0.22, 0.6, 4.0, seg=20, r_top=0.19)
        B.box("c_lime", *(lambda p: (p[0] - 0.3, p[0] + 0.3, p[1] - 0.3, p[1] + 0.3))(F.p(s, 1.6, 0)), 0.45, 0.6)
        B.fbox("c_white", F, s - 0.22, s + 0.22, 0.0, 0.12, 0.6, 4.0)
    B.fbox("c_white", F, a - 0.95, b + 0.95, 0.0, 1.95, 4.0, 4.55)
    B.fbox(PF + "modillion", F, a - 1.05, b + 1.05, 0.0, 2.05, 4.55, 4.68)
    l, r_ = a - 1.05, b + 1.05; m = (l + r_) / 2; ph = 1.1
    B.poly("c_white", [F.p(l, 2.05, 4.68), F.p(r_, 2.05, 4.68), F.p(m, 2.05, 4.68 + ph)])
    B.hexa("c_slate", [F.p(l - 0.1, 2.15, 4.66), F.p(m, 2.15, 4.68 + ph + 0.05), F.p(m, 0.0, 4.68 + ph + 0.05), F.p(l - 0.1, 0.0, 4.66),
                       F.p(l - 0.1, 2.15, 4.78), F.p(m, 2.15, 4.78 + ph + 0.05), F.p(m, 0.0, 4.78 + ph + 0.05), F.p(l - 0.1, 0.0, 4.78)])
    B.hexa("c_slate", [F.p(m, 2.15, 4.68 + ph + 0.05), F.p(r_ + 0.1, 2.15, 4.66), F.p(r_ + 0.1, 0.0, 4.66), F.p(m, 0.0, 4.68 + ph + 0.05),
                       F.p(m, 2.15, 4.78 + ph + 0.05), F.p(r_ + 0.1, 2.15, 4.78), F.p(r_ + 0.1, 0.0, 4.78), F.p(m, 0.0, 4.78 + ph + 0.05)])
    for k in range(4):                                                          # granite steps
        B.fbox("g_curb", F, a - 1.0 - 0.3 * (3 - k), b + 1.0 + 0.3 * (3 - k), 0.0, 2.6 - 0.3 * k + 0.6, 0.15 * k, 0.15 * (k + 1))


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    W = PF + "brick"; rnd = random.Random(31825)
    n = len(P)
    floors = [(0.0, 4.4), (4.4, 8.5), (8.5, He)]
    wins = [(1.15, 3.55), (5.05, 7.65), (9.05, 11.35)]
    bay = 3.1; ww = 1.15
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    # entrance on the longest wall facing east (Yard side, +x)
    best = None
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 8 and (best is None or F.n[0] * L > best[1]): best = (i, F.n[0] * L)
    door_i = best[0] if best else max(range(n), key=lambda i: lens[i])
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        nb = int((L - 1.2) // bay)
        if nb < 1:
            B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        else:
            mg = (L - nb * bay) / 2
            door_b = nb // 2 if (i == door_i and nb >= 3) else None
            cols = [(mg + k * bay + (bay - ww) / 2, mg + k * bay + (bay + ww) / 2) for k in range(nb)]
            zs = [0.0]
            for zb, zt in wins: zs += [zb, zt]
            zs.append(He)
            for j in range(0, len(zs) - 1, 2):
                if j == 0 and door_b is not None:                               # ground band split around door
                    c = cols[door_b][0] + ww / 2
                    B.poly(W, [F.p(0, 0, 0), F.p(c - 0.85, 0, 0), F.p(c - 0.85, 0, zs[1]), F.p(0, 0, zs[1])])
                    B.poly(W, [F.p(c + 0.85, 0, 0), F.p(L, 0, 0), F.p(L, 0, zs[1]), F.p(c + 0.85, 0, zs[1])])
                    B.poly(W, [F.p(c - 0.85, 0, 0), F.p(c + 0.85, 0, 0), F.p(c + 0.85, 0, 0.6), F.p(c - 0.85, 0, 0.6)])
                    B.poly(W, [F.p(c - 0.85, -0.35, 0.6), F.p(c + 0.85, -0.35, 0.6), F.p(c + 0.85, 0, 0.6), F.p(c - 0.85, 0, 0.6)])
                    continue
                if j == 2 and door_b is not None:
                    pass
                B.poly(W, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
            for ri, (zb, zt) in enumerate(wins):
                cur = 0.0
                for k, (a, b) in enumerate(cols):
                    if ri == 0 and k == door_b:
                        c = (a + b) / 2
                        B.poly(W, [F.p(cur, 0, zb), F.p(c - 0.85, 0, zb), F.p(c - 0.85, 0, zt), F.p(cur, 0, zt)])
                        B.poly(W, [F.p(c + 0.85, 0, zt), F.p(c + 0.85, 0, wins[0][1]), F.p(c + 0.85, 0, zb), F.p(c + 0.85, 0, zb)]) if False else None
                        cur = c + 0.85; continue
                    if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                    _window(B, F, a, b, zb, zt, W, rows=2 if ri else 2, cols=3)
                    cur = b
                if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
            if door_b is not None:
                c = cols[door_b][0] + ww / 2
                # wall between door opening top (3.1+0.9=4.0) and first-floor band top (3.55) -> fill above opening
                B.poly(W, [F.p(c - 0.85, 0, 4.0), F.p(c + 0.85, 0, 4.0), F.p(c + 0.85, 0, wins[1][0]), F.p(c - 0.85, 0, wins[1][0])]) if False else None
                _door(B, F, c, W)
        # granite base, belt course, quoins, cornice
        e = 0.06
        B.fbox("g_curb", F, -e, L + e, 0.0, 0.08, 0.0, 0.75)
        B.fbox("c_lime", F, -e, L + e, 0.0, 0.05, 0.75, 0.85)
        B.fbox("c_lime", F, -e, L + e, 0.0, 0.1, 4.2, 4.5)                        # belt course
        B.fbox("c_lime", F, -e, L + e, 0.0, 0.06, 8.35, 8.5)
        cz = He - 0.55
        B.fbox("c_white", F, -0.1, L + 0.1, 0.0, 0.12, cz - 0.45, cz)             # frieze
        B.fbox("c_white", F, -0.25, L + 0.25, 0.0, 0.22, cz, cz + 0.12)           # bed moulding
        B.fbox("c_white", F, -0.6, L + 0.6, 0.0, 0.62, cz + 0.32, cz + 0.45)      # corona soffit
        B.fbox("c_white", F, -0.7, L + 0.7, 0.0, 0.72, cz + 0.45, He)             # crown / fascia
        B.fbox("c_trim", F, -0.72, L + 0.72, 0.6, 0.74, He - 0.16, He + 0.02)    # gutter
        nm = int(L / 0.6)
        for k in range(nm):
            s = (k + 0.5) * L / nm
            B.fbox(PF + "modillion", F, s - 0.07, s + 0.07, 0.12, 0.55, cz + 0.14, cz + 0.32)
        if L > 6:                                                              # brick quoin-like end piers in limestone
            for s0, s1 in ((0.0, 0.0), (L, L)):
                for q in range(9):
                    z0 = 0.85 + q * 1.3; wq = 0.6 if q % 2 == 0 else 0.4
                    if z0 + 0.4 > cz - 0.45: break
                    sa = s0 if s0 == 0 else s0 - wq
                    B.fbox("c_lime", F, sa, sa + wq, 0.0, 0.035, z0, z0 + 0.4)
    # roof: slate hip with pedimented dormers and chimneys
    rise = max(2.5, Ht - He)
    t = sc_site.hip_roof(B, P, He, rise, m="c_slate", pitch=45.0)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 10:
            sc_site.dormers(B, F, L, He, t, "c_white", "house", rnd, pitch=45.0)
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    cx, cy = sum(xs) / n, sum(ys) / n
    for f in (-0.33, 0.33):
        # chimneys along the long axis (N-S), on the ridge
        x, y = cx + 0.0, cy + f * (max(ys) - min(ys))
        sc_site.chimney(B, x, y, He + 1.0, Ht + 1.4, W, ang=math.radians(-17))
