"""Holworthy Hall (1812), north end of the Old Yard, Harvard - Federal red-brick dormitory.
4 storeys of 12/12 double-hung sash in deep brick reveals with granite sills and splayed brownstone lintels,
granite water table, brick belt courses at each floor, panelled entrances with fanlights and granite steps,
white wooden cornice with modillions, hipped slate roof with copper ridge and brick chimney stacks."""
from sc_lib import *
import sc_site
import math

K = "b318_12_"


def materials(M):
    M[K + "brick"] = mat_pbr("Holworthy_Brick", "red_brick_03", 1.3, (0.20, 0.072, 0.05), sat=1.05, streak=0.3,
                             ao=0.45, ao_dist=0.5, mottle=0.22, nstrength=1.2, rot2=0.0)
    M[K + "sash"] = mat_paint("Holworthy_Sash", (0.75, 0.74, 0.70), rough=0.38, dirt=0.1)
    M[K + "muntin"] = mat_paint("Holworthy_Muntin", (0.75, 0.74, 0.70), rough=0.38, dirt=0.05)
    M[K + "brkt"] = mat_paint("Holworthy_Modillion", (0.73, 0.72, 0.68), rough=0.4, dirt=0.2)
    M[K + "door"] = mat_paint("Holworthy_Door", (0.06, 0.07, 0.06), rough=0.3, dirt=0.05)
    M[K + "lintel"] = mat_paint("Holworthy_Lintel", (0.42, 0.38, 0.33), rough=0.8, dirt=0.3)


def _wall(B, m, F, L, z0, z1, ops, d=0.34):
    zs = sorted(set([z0, z1] + [o[2] for o in ops] + [o[3] for o in ops]))
    for i in range(len(zs) - 1):
        za, zb = zs[i], zs[i + 1]
        cuts = sorted((o[0], o[1]) for o in ops if o[2] <= za + 1e-6 and o[3] >= zb - 1e-6)
        cur = 0.0
        for a, b in cuts:
            if a > cur + 1e-4: B.poly(m, [F.p(cur, 0, za), F.p(a, 0, za), F.p(a, 0, zb), F.p(cur, 0, zb)])
            cur = max(cur, b)
        if L > cur + 1e-4: B.poly(m, [F.p(cur, 0, za), F.p(L, 0, za), F.p(L, 0, zb), F.p(cur, 0, zb)])
    for a, b, zb, zt in ops:
        B.poly(m, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(a, -d, zt), F.p(a, 0, zt)])
        B.poly(m, [F.p(b, -d, zb), F.p(b, 0, zb), F.p(b, 0, zt), F.p(b, -d, zt)])
        B.poly(m, [F.p(a, 0, zt), F.p(a, -d, zt), F.p(b, -d, zt), F.p(b, 0, zt)])
        B.poly(m, [F.p(a, -d, zb), F.p(a, 0, zb), F.p(b, 0, zb), F.p(b, -d, zb)])


def _sash(B, F, a, b, zb, zt, d=0.34):
    g = -d + 0.08
    B.poly("c_glass", [F.p(a, g - 0.02, zb), F.p(b, g - 0.02, zb), F.p(b, g - 0.02, zt), F.p(a, g - 0.02, zt)])
    t = 0.07; s = K + "sash"
    B.fbox(s, F, a, b, g - 0.03, g + 0.03, zb, zb + t + 0.03); B.fbox(s, F, a, b, g - 0.03, g + 0.03, zt - t, zt)
    B.fbox(s, F, a, a + t, g - 0.03, g + 0.03, zb, zt); B.fbox(s, F, b - t, b, g - 0.03, g + 0.03, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(s, F, a, b, g - 0.01, g + 0.05, zm - 0.035, zm + 0.035)
    for half, (h0, h1) in enumerate(((zb + t + 0.03, zm - 0.035), (zm + 0.035, zt - t))):
        dd = g + (0.03 if half == 0 else -0.01)
        for i in (1, 2):
            x = a + t + (b - a - 2 * t) * i / 3
            B.fbox(K + "muntin", F, x - 0.015, x + 0.015, dd - 0.015, dd + 0.015, h0, h1)
        z = (h0 + h1) / 2
        B.fbox(K + "muntin", F, a + t, b - t, dd - 0.015, dd + 0.015, z - 0.015, z + 0.015)
    B.fbox("c_lime", F, a - 0.06, b + 0.06, -0.06, 0.07, zb - 0.1, zb)                         # granite sill
    B.hexa(K + "lintel", [F.p(a - 0.04, -0.005, zt), F.p(b + 0.04, -0.005, zt), F.p(b + 0.04, 0.03, zt), F.p(a - 0.04, 0.03, zt),
                          F.p(a - 0.2, -0.005, zt + 0.3), F.p(b + 0.2, -0.005, zt + 0.3), F.p(b + 0.2, 0.03, zt + 0.3), F.p(a - 0.2, 0.03, zt + 0.3)])


def _door(B, F, a, b, zb, zt):
    d = 0.34
    B.fbox(K + "door", F, a, b, -d, -d + 0.06, zb, zt - 0.6)
    for k in range(2):
        for j in range(3):
            pa = a + 0.1 + k * (b - a - 0.2) / 2 + 0.06; pb = a + 0.1 + (k + 1) * (b - a - 0.2) / 2 - 0.06
            hh = (zt - 0.6 - zb - 0.3) / 3
            B.fbox(K + "door", F, pa, pb, -d + 0.06, -d + 0.09, zb + 0.15 + j * hh + 0.06, zb + 0.15 + (j + 1) * hh - 0.06)
    B.poly("c_glass", [F.p(a, -d + 0.05, zt - 0.55), F.p(b, -d + 0.05, zt - 0.55), F.p(b, -d + 0.05, zt), F.p(a, -d + 0.05, zt)])
    B.fbox(K + "sash", F, a, b, -d + 0.04, -d + 0.1, zt - 0.6, zt - 0.52)
    for i in range(1, 5):
        x = a + (b - a) * i / 5; B.fbox(K + "muntin", F, x - 0.015, x + 0.015, -d + 0.05, -d + 0.09, zt - 0.52, zt)
    w = "c_white"
    B.fbox(w, F, a - 0.3, a, 0.0, 0.12, zb, zt + 0.05); B.fbox(w, F, b, b + 0.3, 0.0, 0.12, zb, zt + 0.05)
    B.fbox(w, F, a - 0.36, b + 0.36, 0.0, 0.14, zt + 0.05, zt + 0.4)
    B.fbox(w, F, a - 0.48, b + 0.48, 0.0, 0.3, zt + 0.4, zt + 0.55)
    for k in range(3):
        B.fbox("g_curb", F, a - 0.5, b + 0.5, 0.0, 0.36 * (3 - k), 0.2 * k, 0.2 * (k + 1))


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    wall = K + "brick"
    z1 = 0.65
    rows = [(1.15, 2.75), (3.95, 5.55), (6.75, 8.3), (9.35, 10.75)]
    belts = [3.5, 6.3, 9.0]
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    door_edges = set(sorted(range(n), key=lambda i: -lens[i])[:2])
    for e in range(n):
        F, L = Frame.between(P[e], P[(e + 1) % n])
        if L < 0.05: continue
        ops, wins, doors = [], [], []
        if L >= 2.6:
            nb = max(1, int(L / 2.75)); bay = L / nb
            dset = set()
            if e in door_edges and nb >= 5: dset = {nb // 4, nb // 2, nb - 1 - nb // 4} if nb >= 9 else {nb // 2}
            for i in range(nb):
                c = (i + 0.5) * bay
                for ri, (zb, zt) in enumerate(rows):
                    if ri == 0 and i in dset:
                        doors.append((c - 0.6, c + 0.6, z1, 3.2)); continue
                    wins.append((c - 0.5, c + 0.5, zb, zt))
        ops = wins + doors
        _wall(B, wall, F, L, z1, He, ops)
        B.poly(wall, [F.p(0, 0, -0.2), F.p(L, 0, -0.2), F.p(L, 0, z1), F.p(0, 0, z1)])
        B.fbox("g_curb", F, -0.08, L + 0.08, 0.0, 0.08, -0.2, z1)                               # granite water table
        B.fbox("c_lime", F, -0.1, L + 0.1, 0.0, 0.11, z1 - 0.06, z1 + 0.02)
        for zb_ in belts:                                                                     # brick belt courses
            cut = sorted((a, b) for a, b, zb, zt in ops if zb < zb_ + 0.12 and zt + 0.3 > zb_ - 0.1)
            cur = -0.04
            for a, b in cut + [(L + 0.04, L + 0.04)]:
                a0 = a - (0.2 if b - a < 1.1 else 0.35)
                if a0 > cur: B.fbox(wall, F, cur, a0, 0.0, 0.05, zb_ - 0.08, zb_ + 0.1)
                cur = max(cur, b + (0.2 if b - a < 1.1 else 0.35))
        for w_ in wins: _sash(B, F, *w_)
        for d_ in doors: _door(B, F, *d_)
        # white wooden cornice with modillions
        B.fbox("c_white", F, -0.05, L + 0.05, 0.0, 0.08, He - 0.5, He - 0.25)
        B.fbox("c_white", F, -0.15, L + 0.15, 0.0, 0.2, He - 0.25, He - 0.15)
        B.fbox("c_white", F, -0.3, L + 0.3, 0.0, 0.5, He - 0.15, He + 0.05)
        B.hexa("c_white", [F.p(-0.4, 0.0, He + 0.05), F.p(L + 0.4, 0.0, He + 0.05), F.p(L + 0.4, 0.62, He + 0.05), F.p(-0.4, 0.62, He + 0.05),
                           F.p(-0.4, 0.0, He + 0.3), F.p(L + 0.4, 0.0, He + 0.3), F.p(L + 0.4, 0.62, He + 0.18), F.p(-0.4, 0.62, He + 0.18)])
        s = 0.15
        while s < L - 0.1:
            B.fbox(K + "brkt", F, s, s + 0.1, 0.2, 0.46, He - 0.27, He - 0.15); s += 0.45
    # hipped slate roof from the cornice line (oriented rectangle fit along the longest edge)
    zr = He + 0.28
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    e0 = max(range(n), key=lambda i: lens[i])
    ux = (P[(e0 + 1) % n][0] - P[e0][0]) / lens[e0]; uy = (P[(e0 + 1) % n][1] - P[e0][1]) / lens[e0]
    vx, vy = -uy, ux
    us = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in P]; vs = [(p[0] - cx) * vx + (p[1] - cy) * vy for p in P]
    o = 0.45
    u0, u1, v0, v1 = min(us) - o, max(us) + o, min(vs) - o, max(vs) + o
    W = lambda u, v, z: (cx + ux * u + vx * v, cy + uy * u + vy * v, z)
    hw = (v1 - v0) / 2; vm = (v0 + v1) / 2
    rise = max(2.0, Ht - zr - 1.2)
    zp = zr + rise
    r0, r1 = u0 + hw, u1 - hw
    if r1 < r0: r0 = r1 = (u0 + u1) / 2
    e = [W(u0, v0, zr), W(u1, v0, zr), W(u1, v1, zr), W(u0, v1, zr)]
    ra, rb = W(r0, vm, zp), W(r1, vm, zp)
    B.poly("c_slate", [e[0], e[1], rb, ra]); B.poly("c_slate", [e[2], e[3], ra, rb])
    B.poly("c_slate", [e[1], e[2], rb]); B.poly("c_slate", [e[3], e[0], ra])
    B.poly("c_white", [e[3], e[2], e[1], e[0]])                                             # soffit closure
    B.beam("c_copper", (ra[0], ra[1], zp + 0.02), (rb[0], rb[1], zp + 0.02), 0.22, 0.1)    # copper ridge roll
    for a_, b_ in ((e[0], ra), (e[1], rb), (e[2], rb), (e[3], ra)):                        # copper hip flashing
        B.beam("c_copper", (a_[0], a_[1], a_[2] + 0.03), (b_[0], b_[1], b_[2] + 0.03), 0.16, 0.06)
    ang = math.atan2(uy, ux)
    for f in (0.15, 0.38, 0.62, 0.85):                                                      # brick chimney stacks on the ridge line
        u = r0 + (r1 - r0) * f
        for sv in (-1, 1):
            x, y, _ = W(u, vm + sv * 1.6, 0)
            sc_site.chimney(B, x, y, zp - 2.2, zp + 1.3, wall, ang)
