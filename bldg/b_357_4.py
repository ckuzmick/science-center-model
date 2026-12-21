"""357-4: Harvard Square commercial block (Church St / Massachusetts Ave corner) - five-storey early-20th-c.
brick-and-limestone office/retail block with a rounded street corner. Limestone ground storey with tall
shopfront bays (bronze frames, transoms, stall risers, signbands, awnings), limestone belt course, four brick
upper storeys with deep-set paired 1-over-1 sash windows (stone sills, splayed lintels, muntins), quoin-like
stone end piers, modillioned metal cornice, brick parapet with coping, flat membrane roof with a set-back
mechanical penthouse up to the recorded top, rooftop units and a water tank."""
from sc_lib import *
import sc_site
import math

PFX = "b357_4_"
BR = "c_brick2"
ST = "c_lime"


def materials(M):
    M[PFX + "frame"] = mat_paint(PFX + "frame", (0.10, 0.075, 0.05), rough=0.35, metallic=0.7, dirt=0.12)
    M[PFX + "sash"] = mat_paint(PFX + "sash", (0.07, 0.07, 0.065), rough=0.4, dirt=0.1)
    M[PFX + "muntin"] = mat_paint(PFX + "muntin", (0.07, 0.07, 0.065), rough=0.4, dirt=0.1)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.05, 0.045, 0.04))
    M[PFX + "shop"] = mat_flat(PFX + "shop", (0.62, 0.50, 0.36), 0.7, emission=0.6)
    M[PFX + "sign"] = mat_paint(PFX + "sign", (0.03, 0.05, 0.04), rough=0.5, dirt=0.1)
    M[PFX + "cornice"] = mat_paint(PFX + "cornice", (0.40, 0.37, 0.31), rough=0.55, metallic=0.2, dirt=0.3)
    M[PFX + "modillion"] = mat_paint(PFX + "modillion", (0.40, 0.37, 0.31), rough=0.55, metallic=0.2, dirt=0.3)
    M[PFX + "roof"] = mat_membrane(PFX + "roof", (0.40, 0.40, 0.39))
    M[PFX + "mech"] = mat_paint(PFX + "mech", (0.52, 0.53, 0.52), rough=0.5, metallic=0.4)
    M[PFX + "awning"] = mat_paint(PFX + "awning", (0.03, 0.08, 0.05), rough=0.8, dirt=0.2)
    M[PFX + "tank"] = mat_paint(PFX + "tank", (0.22, 0.16, 0.11), rough=0.85, dirt=0.4)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _wq(B, m, F, s0, s1, z0, z1, d=0.0):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3:
        B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def _cols(L, bay, w, margin):
    if L < 2 * margin + w: return []
    n = max(1, int((L - 2 * margin) // bay))
    sp = (L - 2 * margin) / n
    return [(margin + sp * (k + 0.5) - w / 2, margin + sp * (k + 0.5) + w / 2) for k in range(n)]


def _wall_with(B, m, F, L, z0, z1, cols):
    cur = 0.0
    for a, b in cols:
        _wq(B, m, F, cur, a, z0, z1); cur = b
    _wq(B, m, F, cur, L, z0, z1)


def _sash(B, F, a, b, zb, zt, d=0.24, wall=BR):
    for s_ in (a, b):
        B.poly(wall, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(ST, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    _wq(B, "c_glass", F, a, b, zb, zt, -d)
    B.fbox(PFX + "interior", F, a, b, -d - 0.9, -d - 0.85, zb, zt)
    fm = PFX + "sash"; t = 0.065; d1 = -d + 0.06
    B.fbox(fm, F, a, b, -d, d1, zb, zb + t); B.fbox(fm, F, a, b, -d, d1, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d, d1, zb, zt); B.fbox(fm, F, b - t, b, -d, d1, zb, zt)
    zm = 0.5 * (zb + zt)
    B.fbox(fm, F, a, b, -d, d1 + 0.03, zm - 0.035, zm + 0.035)                      # meeting rail
    mu = PFX + "muntin"
    if b - a > 1.0:
        s = 0.5 * (a + b); B.fbox(mu, F, s - 0.02, s + 0.02, -d, d1 + 0.01, zm, zt)
    # stone sill + splayed lintel with keystone
    B.fbox(ST, F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.13, zb)
    B.hexa(ST, [F.p(a - 0.18, 0.04, zt), F.p(b + 0.18, 0.04, zt), F.p(b, -0.0, zt), F.p(a, -0.0, zt),
                F.p(a - 0.28, 0.04, zt + 0.32), F.p(b + 0.28, 0.04, zt + 0.32), F.p(b, 0.0, zt + 0.32), F.p(a, 0.0, zt + 0.32)])
    c = 0.5 * (a + b)
    B.fbox(ST, F, c - 0.12, c + 0.12, 0.0, 0.07, zt - 0.05, zt + 0.40)


def _shop(B, F, a, b, z0, zt, lit=True):
    d = 0.35
    for s_ in (a, b):
        B.poly(ST, [F.p(s_, 0, z0), F.p(s_, -d, z0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(ST, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(ST, [F.p(a, 0, z0), F.p(a, -d, z0), F.p(b, -d, z0), F.p(b, 0, z0)])
    B.fbox("g_curb", F, a, b, -d, -d + 0.1, z0, z0 + 0.55)                         # granite stall riser
    _wq(B, "c_glass", F, a, b, z0 + 0.55, zt, -d)
    B.fbox(PFX + ("shop" if lit else "interior"), F, a, b, -d - 2.5, -d - 2.45, z0, zt)
    fm = PFX + "frame"; t = 0.08; d1 = -d + 0.08
    B.fbox(fm, F, a, b, -d, d1, z0 + 0.55, z0 + 0.55 + t); B.fbox(fm, F, a, b, -d, d1, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d, d1, z0, zt); B.fbox(fm, F, b - t, b, -d, d1, z0, zt)
    zr = zt - 0.75
    B.fbox(fm, F, a, b, -d, d1, zr - 0.04, zr + 0.04)                                # transom bar
    n = max(1, int((b - a) / 1.3))
    for k in range(1, n):
        s = a + (b - a) * k / n
        B.fbox(PFX + "muntin", F, s - 0.03, s + 0.03, -d, d1, z0 + 0.55, zt)
        if k % 2 == 0 or n < 3: pass
    for k in range(1, max(2, int((b - a) / 0.6))):                                   # transom lights
        s = a + (b - a) * k / max(2, int((b - a) / 0.6))
        B.fbox(PFX + "muntin", F, s - 0.015, s + 0.015, -d, d1, zr, zt)


def _facade(B, F, L, zg, levels, top, rnd):
    # ----- ground storey (limestone)
    if L > 5.5:
        cols = _cols(L, 4.6, 3.6, 0.9)
        zt = zg - 1.1
        _wq(B, ST, F, 0, L, zt, zg)
        _wall_with(B, ST, F, L, 0, zt, cols)
        for i, (a, b) in enumerate(cols):
            door = (i == len(cols) // 2) and L > 14
            if door:                                                                 # recessed entrance
                d = 0.9
                for s_ in (a, b):
                    B.poly(ST, [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
                B.poly(ST, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
                B.poly("g_curb", [F.p(a, 0, 0.02), F.p(a, -d, 0.02), F.p(b, -d, 0.02), F.p(b, 0, 0.02)])
                c = 0.5 * (a + b)
                for s0, s1 in ((a, c - 0.02), (c + 0.02, b)):
                    B.fbox("c_door", F, s0, s1, -d - 0.05, -d, 0, 2.6)
                    B.fbox("c_glass", F, s0 + 0.15, s1 - 0.15, -d, -d + 0.01, 0.9, 2.35)
                    B.fbox(PFX + "frame", F, s1 - 0.25 if s0 < c else s0 + 0.1, s1 - 0.1 if s0 < c else s0 + 0.25, -d, -d + 0.05, 1.05, 1.1)
                _wq(B, "c_glass", F, a, b, 2.6, zt, -d)
                B.fbox(PFX + "frame", F, a, b, -d, -d + 0.08, 2.6, 2.7)
                B.fbox(ST, F, a - 0.35, b + 0.35, 0.0, 0.25, zt, zt + 0.35)          # entablature
            else:
                _shop(B, F, a, b, 0.0, zt, lit=(i % 2 == 0))
            if not door and rnd % 3 != 1:                                              # canvas awning
                B.hexa(PFX + "awning", [F.p(a, 0.0, zt - 0.05), F.p(b, 0.0, zt - 0.05), F.p(b, 1.3, zt - 0.8), F.p(a, 1.3, zt - 0.8),
                                        F.p(a, 0.0, zt + 0.02), F.p(b, 0.0, zt + 0.02), F.p(b, 1.3, zt - 0.73), F.p(a, 1.3, zt - 0.73)])
        B.fbox(PFX + "sign", F, 0.6, L - 0.6, 0.0, 0.06, zt + 0.2, zg - 0.25)          # signband
        for a, b in [(0, cols[0][0])] + [(cols[k][1], cols[k + 1][0]) for k in range(len(cols) - 1)] + [(cols[-1][1], L)] if cols else []:
            if b - a > 0.3:
                B.fbox(ST, F, a + 0.05, b - 0.05, 0.0, 0.1, 0, zt)                      # rusticated piers
                for z in (0.9, 1.8, 2.7):
                    B.fbox(ST, F, a + 0.05, b - 0.05, 0.1, 0.13, z - 0.03, z + 0.03)
    else:
        _wq(B, ST, F, 0, L, 0, zg)
        for z in (0.9, 1.8, 2.7, 3.6):
            if z < zg: B.fbox(ST, F, 0, L, 0.0, 0.03, z - 0.03, z + 0.03)
    B.fbox(ST, F, -0.05, L + 0.05, 0, 0.18, zg - 0.05, zg + 0.40)                     # belt course
    B.fbox(ST, F, -0.05, L + 0.05, 0.18, 0.24, zg + 0.25, zg + 0.40)
    # ----- brick upper storeys, paired sash windows
    if L >= 5.0:
        cols = []
        for a, b in _cols(L, 3.2, 2.2, 1.0):
            m = 0.5 * (a + b); cols += [(a, m - 0.14), (m + 0.14, b)]
    elif L >= 1.4:
        cols = [(0.5 * L - min(0.55, 0.5 * L - 0.3), 0.5 * L + min(0.55, 0.5 * L - 0.3))]
    else:
        cols = []
    for z0, z1 in zip(levels[:-1], levels[1:]):
        zb, zt = z0 + 0.9, z1 - 0.65
        if not cols:
            _wq(B, BR, F, 0, L, z0, z1); continue
        _wq(B, BR, F, 0, L, z0, zb); _wq(B, BR, F, 0, L, zt, z1)
        _wall_with(B, BR, F, L, zb, zt, cols)
        for a, b in cols: _sash(B, F, a, b, zb, zt)
    _wq(B, BR, F, 0, L, levels[-1], top)
    if L > 8:                                                                          # stone end piers (quoins)
        for s0, s1 in ((0, 0.7), (L - 0.7, L)):
            z = levels[0]; k = 0
            while z < levels[-1] - 0.1:
                w = 0.7 if k % 2 == 0 else 0.45
                ss0, ss1 = (s0, s0 + w) if s0 == 0 else (s1 - w, s1)
                B.fbox(ST, F, ss0, ss1, 0, 0.05, z + 0.02, z + 0.5); z += 0.52; k += 1
    # ----- cornice: frieze, modillions, corona, parapet
    zc = levels[-1]
    B.fbox(ST, F, -0.05, L + 0.05, 0, 0.08, zc + 0.05, zc + 0.25)
    B.fbox(PFX + "cornice", F, -0.1, L + 0.1, 0, 0.18, zc + 0.6, zc + 0.8)
    B.fbox(PFX + "cornice", F, -0.2, L + 0.2, 0, 0.65, zc + 0.95, zc + 1.2)
    B.fbox(PFX + "cornice", F, -0.25, L + 0.25, 0.5, 0.75, zc + 1.2, zc + 1.32)
    n = int(L / 0.6)
    for k in range(n):
        s = (k + 0.5) * L / n
        B.fbox(PFX + "modillion", F, s - 0.07, s + 0.07, 0.18, 0.6, zc + 0.8, zc + 0.95)
    B.fbox(ST, F, -0.3, L + 0.3, -0.3, 0.1, top, top + 0.12)                         # parapet coping


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify(r["p"], tol=0.35))
    n = len(P)
    zg = 4.6
    top = He
    levels = [zg]
    while levels[-1] + 3.35 < top - 1.8: levels.append(levels[-1] + 3.35)
    levels[-1] = max(levels[-1], top - 2.4) if len(levels) > 1 else levels[-1]
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _facade(B, F, L, zg, levels, top, i)
    zr = top - 1.0
    B.poly(PFX + "roof", [(p[0], p[1], zr) for p in P])
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.05: _wq(B, BR, F, 0, L, zr, top, -0.3)
    # ----- set-back mechanical penthouse to the recorded top
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    # orient along the longest edge
    li = max(range(n), key=lambda i: math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    ex, ey = P[(li + 1) % n][0] - P[li][0], P[(li + 1) % n][1] - P[li][1]
    el = math.hypot(ex, ey); ux, uy = ex / el, ey / el; vx, vy = -uy, ux

    def q(s, t): return (cx + ux * s + vx * t, cy + uy * s + vy * t)
    for ds, dt in ((0, 0), (-2, 0), (0, -2), (-2, -2), (-3, 2), (2, -3), (-4, -3)):
        if all(sc_site._pip(*q(s + ds, t + dt), P) for s, t in ((-6, -4), (6, -4), (6, 4), (-6, 4), (-10.5, 1))):
            cx, cy = q(ds, dt); break
    PH = [q(-6, -4), q(6, -4), q(6, 4), q(-6, 4)]
    if all(sc_site._pip(x, y, P) for x, y in PH):
        B.prism(BR, PH, zr, Ht - 0.3, cap_m=PFX + "roof")
        B.prism(ST, [q(-6.15, -4.15), q(6.15, -4.15), q(6.15, 4.15), q(-6.15, 4.15)], Ht - 0.3, Ht, cap_m=ST)
        Fp, Lp = Frame.between(q(-6, -4), q(6, -4))
        for a in (2.0, 5.0, 8.0):
            B.fbox(PFX + "mech", Fp, a, a + 1.6, 0.0, 0.05, zr + 1.2, zr + 2.6)           # louvres
            for z in range(7):
                B.fbox(PFX + "muntin", Fp, a, a + 1.6, 0.05, 0.09, zr + 1.25 + z * 0.2, zr + 1.3 + z * 0.2)
        Fd, _ = Frame.between(q(6, -4), q(6, 4))
        B.fbox("c_door", Fd, 3.0, 4.0, 0.0, 0.04, zr, zr + 2.1)
        # timber water tank on steel legs
        tx, ty = q(-9.5, 1.0)
        if sc_site._pip(tx, ty, P):
            for dx, dy in ((-1.2, -1.2), (1.2, -1.2), (1.2, 1.2), (-1.2, 1.2)):
                B.cyl(PFX + "frame", tx + dx, ty + dy, 0.08, zr, zr + 2.5, seg=8)
            B.cyl(PFX + "tank", tx, ty, 1.7, zr + 2.5, zr + 5.0, seg=24, r_top=1.6)
            B.cyl(PFX + "tank", tx, ty, 1.7, zr + 5.0, zr + 5.9, seg=24, r_top=0.1)
            for z in (2.9, 3.7, 4.5):
                B.cyl(PFX + "frame", tx, ty, 1.73, zr + z, zr + z + 0.06, seg=24, cap=False)
    for s, t in ((9.0, -2.0), (9.0, 2.5), (-2.0, 7.0)):                                # rooftop units
        x, y = q(s, t)
        if sc_site._pip(x, y, P) and sc_site._pip(*q(s + 1.5, t + 1.0), P) and sc_site._pip(*q(s - 1.5, t - 1.0), P):
            B.box(PFX + "mech", x - 1.2, x + 1.2, y - 0.9, y + 0.9, zr, zr + 1.4)
            B.cyl(PFX + "mech", x, y, 0.45, zr + 1.4, zr + 1.55, seg=16)
