"""266-4: round-ended six-storey institutional block north of the Science Center (Harvard Law / Everett St area).
Rectangular south wing with a semicircular north apse; red brick over a cast-stone base, punched windows with deep
reveals, bronze frames, mullions and transoms, cast-stone sills and lintels, stone belt courses at the second floor and
below the attic, a projecting cornice and coped parapet; flat membrane roof with a brick stair/elevator penthouse,
mechanical units and vent stacks; glazed main entrance with canopy on the south front."""
from sc_lib import *
import math, random
import sc_site

K = "b266_4_"
NF = 6


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or M.get("c_brick1") or mat_paint(K + "brick", (0.36, 0.14, 0.09), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.66, 0.62, 0.55), rough=0.8, stain=0.3, speck=0.1)
    M[K + "frame"] = mat_paint(K + "frame", (0.09, 0.07, 0.05), rough=0.35, metallic=0.6)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.09, 0.07, 0.05), rough=0.35, metallic=0.6)
    M[K + "door"] = mat_paint(K + "door", (0.10, 0.08, 0.06), rough=0.35, metallic=0.5)
    M[K + "roof"] = mat_membrane(K + "roof", (0.45, 0.45, 0.43))
    M[K + "mech"] = mat_paint(K + "mech", (0.62, 0.63, 0.62), rough=0.5, metallic=0.4)
    M[K + "coping"] = mat_paint(K + "coping", (0.30, 0.31, 0.30), rough=0.4, metallic=0.7)


def _window(B, F, a, b, zb, zt, W, wb):
    d = 0.28
    for s_ in (a, b):
        B.poly(W if wb else K + "stone", [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(K + "stone", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; S = K + "frame"
    B.fbox(S, F, a, b, -d, -d + 0.09, zb, zb + t); B.fbox(S, F, a, b, -d, -d + 0.09, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, -d + 0.09, zb, zt); B.fbox(S, F, b - t, b, -d, -d + 0.09, zb, zt)
    c = (a + b) / 2
    B.fbox(S, F, c - 0.04, c + 0.04, -d, -d + 0.09, zb, zt)                       # central mullion
    zh = zt - 0.55
    B.fbox(S, F, a, b, -d, -d + 0.09, zh - 0.04, zh + 0.04)                       # transom
    for s_ in ((a + c) / 2, (c + b) / 2):                                          # muntins in the sashes
        B.fbox(K + "muntin", F, s_ - 0.015, s_ + 0.015, -d + 0.02, -d + 0.07, zb, zh)
    zm = (zb + zh) / 2
    B.fbox(K + "muntin", F, a, b, -d + 0.02, -d + 0.07, zm - 0.015, zm + 0.015)
    B.fbox(K + "stone", F, a - 0.08, b + 0.08, -0.03, 0.07, zb - 0.12, zb)       # projecting sill
    B.fbox(K + "stone", F, a - 0.12, b + 0.12, -0.01, 0.03, zt, zt + 0.32)        # flat lintel
    B.fbox(K + "stone", F, (a + b) / 2 - 0.14, (a + b) / 2 + 0.14, 0.03, 0.06, zt, zt + 0.32)  # keystone


def _entry(B, F, c, W):
    a, b = c - 1.6, c + 1.6; d = 1.0; zt = 3.4
    for s_ in (a, b):
        B.poly(K + "stone", [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(K + "stone", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("g_curb", [F.p(a, 0, 0.02), F.p(a, -d, 0.02), F.p(b, -d, 0.02), F.p(b, 0, 0.02)])
    for k in range(2):
        s0 = a + 0.15 + k * 1.5
        B.fbox("c_glass", F, s0, s0 + 1.4, -d, -d + 0.04, 0.02, 2.4)
        B.fbox(K + "door", F, s0, s0 + 0.08, -d, -d + 0.09, 0.02, 2.4); B.fbox(K + "door", F, s0 + 1.32, s0 + 1.4, -d, -d + 0.09, 0.02, 2.4)
        B.fbox(K + "door", F, s0 + 0.3, s0 + 1.1, -d + 0.05, -d + 0.12, 1.0, 1.06)   # push bar
    B.fbox(K + "frame", F, a, b, -d, -d + 0.09, 2.4, 2.52)
    B.fbox("c_glass", F, a, b, -d, -d + 0.03, 2.52, zt)
    for s_ in (a, c, b):
        B.fbox(K + "frame", F, s_ - 0.06, s_ + 0.06, -d, -d + 0.09, 2.52, zt)
    B.fbox(K + "coping", F, a - 0.6, b + 0.6, 0.0, 1.8, zt + 0.1, zt + 0.35)          # canopy
    for s_ in (a - 0.3, b + 0.3):
        B.pipe(K + "coping", F.p(s_, 0, zt + 2.2), F.p(s_, 1.7, zt + 0.35), 0.03, seg=8)   # tie rods
    for k in range(3):                                                                # steps
        B.fbox(K + "stone", F, a - 0.4, b + 0.4, 0, 0.35 * (3 - k), 0.0, 0.15 * (k + 1) - 0.13)


def _wall(B, F, L, He, W, door):
    FG = (He - 1.4) / NF
    zb0 = 0.6
    rows = []
    for k in range(NF):
        zb = zb0 + k * FG + 0.8; zt = zb + FG - 1.35
        rows.append((zb, zt))
    bay = 3.0; ww = 1.5
    n = int((L - 0.6) // bay)
    if L < 2.0 or n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        B.fbox(K + "stone", F, -0.03, L + 0.03, 0.0, 0.08, 0.0, zb0 + FG)
        return
    margin = (L - n * bay) / 2
    dbay = n // 2 if (door and n >= 3) else None
    ze = 3.4; dc = margin + (dbay or 0) * bay + bay / 2
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        z0, z1 = zs[j], zs[j + 1]
        if z1 <= z0 + 1e-3: continue
        m = W
        if dbay is not None and z0 < ze:
            B.poly(m, [F.p(0, 0, z0), F.p(dc - 1.6, 0, z0), F.p(dc - 1.6, 0, z1), F.p(0, 0, z1)])
            B.poly(m, [F.p(dc + 1.6, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(dc + 1.6, 0, z1)])
            if z1 > ze:
                B.poly(m, [F.p(dc - 1.6, 0, ze), F.p(dc + 1.6, 0, ze), F.p(dc + 1.6, 0, z1), F.p(dc - 1.6, 0, z1)])
        else:
            B.poly(m, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for a, b, i in cols:
            if i == dbay and zb < ze:
                lo, hi = max(zb, ze), zt
                B.poly(W, [F.p(cur, 0, zb), F.p(dc - 1.6, 0, zb), F.p(dc - 1.6, 0, zt), F.p(cur, 0, zt)])
                if hi > lo: B.poly(W, [F.p(dc - 1.6, 0, lo), F.p(dc + 1.6, 0, lo), F.p(dc + 1.6, 0, hi), F.p(dc - 1.6, 0, hi)])
                cur = dc + 1.6; continue
            if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt, W, ri > 0); cur = b
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dbay is not None:
        _entry(B, F, dc, W)
    # rusticated cast-stone ground storey (skin over brick), with joints
    zg = zb0 + FG
    if dbay is not None:
        segs = [(-0.03, dc - 1.6), (dc + 1.6, L + 0.03)]
    else:
        segs = [(-0.03, L + 0.03)]
    for s0, s1 in segs:
        for zz0, zz1 in ((0.0, rows[0][0]), (rows[0][1], zg)):
            B.fbox(K + "stone", F, s0, s1, 0.0, 0.08, zz0, zz1)
        for a, b, i in cols:                                                          # stone piers between ground windows
            if i == dbay: continue
            for p0, p1 in ((max(s0, a - 0.75), a), (b, min(s1, b + 0.75))):
                if p1 > p0: B.fbox(K + "stone", F, p0, p1, 0.0, 0.08, rows[0][0], rows[0][1])
        nz = int(zg / 0.6)
        for k in range(1, nz):
            B.fbox(K + "stone", F, s0, s1, 0.08, 0.1, k * 0.6 - 0.02, k * 0.6) if False else None
    B.fbox(K + "stone", F, -0.05, L + 0.05, 0.0, 0.2, zg, zg + 0.35)              # belt course at 2nd floor
    za = rows[-1][0] - 0.45
    B.fbox(K + "stone", F, -0.04, L + 0.04, 0.0, 0.12, za, za + 0.22)              # sill course below attic
    B.fbox(K + "stone", F, -0.1, L + 0.1, 0.0, 0.25, He - 0.55, He - 0.35)         # cornice: fascia
    B.fbox(K + "stone", F, -0.2, L + 0.2, 0.0, 0.5, He - 0.35, He - 0.15)          # cornice: corona
    B.fbox(K + "stone", F, -0.25, L + 0.25, 0.0, 0.6, He - 0.15, He)               # cornice: cymatium
    nd = int(L / 0.9)
    for k in range(nd):                                                            # dentils
        s_ = (k + 0.5) * L / nd
        B.fbox(K + "muntin" if False else K + "stone", F, s_ - 0.12, s_ + 0.12, 0.25, 0.42, He - 0.6, He - 0.35)


def _parapet(B, F, L, He):
    W = K + "brick"; zp = He + 1.0
    B.poly(W, [F.p(0, 0.05, He), F.p(L, 0.05, He), F.p(L, 0.05, zp), F.p(0, 0.05, zp)])
    B.poly(W, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, zp), F.p(L, -0.3, zp)])
    B.fbox(K + "coping", F, -0.05, L + 0.05, -0.35, 0.12, zp, zp + 0.1)


def _house(B, cx, cy, w, l, z0, z1, ang, W, mat_roof):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))]
    B.prism(W, pts, z0, z1, cap_m=mat_roof)
    B.prism(K + "coping", [(cx + c * u * 1.03 - s * v * 1.03, cy + s * u * 1.03 + c * v * 1.03) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))],
            z1, z1 + 0.15)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("266-4")
    n = len(P)
    sc_site.cap(B, K + "roof", P, [], He + 0.02)
    # main entrance on the long south front (lowest-y long edge)
    best, bi = 1e9, None
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L > 15 and (a[1] + b[1]) / 2 < best: best, bi = (a[1] + b[1]) / 2, i
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i == bi)
        _parapet(B, F, L, He)
    # rooftop penthouse (stair/elevator/mechanical), mechanical units, stacks
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
    _house(B, cx, cy - 2.0, 5.0, 3.5, He, Ht - 0.15, 0.0, W, K + "roof")
    for k in range(4):
        B.box("c_glass", cx - 4.0 + k * 2.2, cx - 3.0 + k * 2.2, cy - 5.52, cy - 5.48, He + 1.2, Ht - 1.0)
    for ux, uy in ((cx - 8, cy + 4), (cx + 8, cy + 4), (cx, cy + 8)):
        if sc_site._pip(ux, uy, P):
            _house(B, ux, uy, 1.6, 1.0, He, He + 1.8, 0.0, K + "mech", K + "mech")
            for k in range(2):
                B.cyl(K + "mech", ux - 0.7 + 1.4 * k, uy, 0.4, He + 1.8, He + 1.95, seg=16)
    for i in range(10):
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if all(sc_site._pip(x + dx, y + dy, P) for dx in (-1, 1) for dy in (-1, 1)):
            B.cyl(K + "mech", x, y, 0.1, He, He + 0.8, seg=10)
