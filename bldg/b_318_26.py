"""318-26: Georgian-revival brick block on Massachusetts Ave between the Yard and Harvard Square
(5 storeys, flat roof): limestone-faced ground storey with arched shop/entrance bays, brick upper storeys
with stone-trimmed 6/6 double-hung windows, belt courses, modillioned cornice, brick parapet with stone coping,
membrane roof with mechanical penthouse, stair bulkhead, rooftop units and vents."""
from sc_lib import *
import math
import sc_site

K = "b318_26_"


def materials(M):
    M[K + "muntin"] = mat_paint(K + "muntin", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "sash"] = mat_paint(K + "sash", (0.12, 0.13, 0.12), rough=0.4)
    M[K + "modillion"] = mat_paint(K + "modillion", (0.80, 0.78, 0.72), rough=0.55)
    M[K + "mech"] = mat_paint(K + "mech", (0.55, 0.56, 0.55), metallic=0.6, rough=0.45)
    M[K + "roof"] = mat_membrane(K + "roof", (0.42, 0.42, 0.40))


def _wall_edge(B, F, L, zs, rows, wall, bays, wwin, stone=False):
    """Wall strip on [zs[0], zs[-1]] with window rows; rows = [(zb, zt)] inside. bays = window centres."""
    z0, z1 = zs
    if not bays:
        B.poly(wall, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)]); return
    zc = z0
    for (zb, zt) in rows:                                             # spandrels between rows
        B.poly(wall, [F.p(0, 0, zc), F.p(L, 0, zc), F.p(L, 0, zb), F.p(0, 0, zb)])
        s = 0.0
        for c in bays:                                                # piers
            a, b = c - wwin / 2, c + wwin / 2
            B.poly(wall, [F.p(s, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(s, 0, zt)]); s = b
        B.poly(wall, [F.p(s, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(s, 0, zt)])
        zc = zt
    B.poly(wall, [F.p(0, 0, zc), F.p(L, 0, zc), F.p(L, 0, z1), F.p(0, 0, z1)])


def _window(B, F, a, b, zb, zt, d=0.22, panes=3):
    """Recessed 6/6 double-hung sash in a brick opening, stone sill + splayed keystone lintel."""
    for s_ in (a, b):
        B.poly("c_brick2", [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly("c_brick2", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; fm = K + "sash"
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(fm, F, a, b, -d, -d + 0.09, zm - 0.04, zm + 0.04)              # meeting rail (upper sash proud)
    mm = K + "muntin"
    for i in range(1, panes):
        s = a + (b - a) * i / panes
        B.fbox(mm, F, s - 0.015, s + 0.015, -d + 0.01, -d + 0.04, zb, zt)
    for zz in ((zb + zm) / 2, (zm + zt) / 2):
        B.fbox(mm, F, a, b, -d + 0.01, -d + 0.04, zz - 0.015, zz + 0.015)
    B.fbox("c_lime", F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.12, zb)             # sill
    m_ = (a + b) / 2
    B.poly("c_lime", [F.p(a - 0.18, 0.03, zt + 0.32), F.p(a - 0.02, 0.03, zt), F.p(b + 0.02, 0.03, zt), F.p(b + 0.18, 0.03, zt + 0.32)])
    B.poly("c_lime", [F.p(a - 0.18, 0.0, zt), F.p(a - 0.02, 0.0, zt), F.p(a - 0.02, 0.03, zt), F.p(a - 0.18, 0.03, zt + 0.32)])
    B.fbox("c_lime", F, m_ - 0.14, m_ + 0.14, 0.0, 0.07, zt - 0.05, zt + 0.38)    # keystone


def _arch(B, F, a, b, zb, zs, door=False, d=0.35):
    """Ground-storey round-headed opening in rusticated limestone: shop glazing or panelled double door + fanlight."""
    r = (b - a) / 2; m_ = (a + b) / 2; n = 10
    pts = [(m_ - r * math.cos(math.pi * i / n), zs + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for s_ in (a, b):
        B.poly("c_lime", [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zs), F.p(s_, 0, zs)])
    for i in range(n):                                                    # arch soffit
        (s1, z1), (s2, z2) = pts[i], pts[i + 1]
        B.poly("c_lime", [F.p(s1, 0, z1), F.p(s2, 0, z2), F.p(s2, -d, z2), F.p(s1, -d, z1)])
    for i in range(n):                                                    # voussoir ring
        (s1, z1), (s2, z2) = pts[i], pts[i + 1]
        o1 = (m_ + (s1 - m_) * 1.28, zs + (z1 - zs) * 1.28); o2 = (m_ + (s2 - m_) * 1.28, zs + (z2 - zs) * 1.28)
        B.hexa("c_lime", [F.p(s1, 0.0, z1), F.p(s2, 0.0, z2), F.p(o2[0], 0.0, o2[1]), F.p(o1[0], 0.0, o1[1]),
                          F.p(s1, 0.06, z1), F.p(s2, 0.06, z2), F.p(o2[0], 0.06, o2[1]), F.p(o1[0], 0.06, o1[1])])
    B.fbox("c_lime", F, m_ - 0.2, m_ + 0.2, 0.0, 0.1, zs + r - 0.05, zs + r * 1.28 + 0.12)   # keystone
    # infill
    fan = [F.p(s, -d, z) for (s, z) in pts]
    B.poly("c_glass", [F.p(a, -d, zs)] + fan[1:-1] + [F.p(b, -d, zs)])
    fm = K + "sash"
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.08, zs - 0.08, zs + 0.04)
    for k in range(1, 4):                                                 # fanlight radial bars
        ang = math.pi * k / 4; s = m_ - r * math.cos(ang) * 0.95; z = zs + r * math.sin(ang) * 0.95
        B.beam(K + "muntin", F.p(m_, -d + 0.03, zs), F.p(s, -d + 0.03, z), w=0.04, h=0.04)
    if door:
        B.poly("c_door", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zs - 0.08), F.p(a, -d, zs - 0.08)])
        for (p0, p1) in ((a + 0.12, m_ - 0.06), (m_ + 0.06, b - 0.12)):
            for (q0, q1) in ((0.25, 1.1), (1.3, zs - 0.3)):
                B.fbox("c_door", F, p0, p1, -d, -d + 0.05, zb + q0, zb + q1)
        B.fbox(K + "mech", F, m_ - 0.25, m_ - 0.05, -d + 0.05, -d + 0.1, zb + 1.0, zb + 1.06)
        B.box("c_lime", *_bb(F, a - 0.4, b + 0.4, 0.0, 0.9, -0.01, 0.16))          # step
    else:
        B.poly("c_glass", [F.p(a, -d, zb + 0.5), F.p(b, -d, zb + 0.5), F.p(b, -d, zs - 0.08), F.p(a, -d, zs - 0.08)])
        B.poly("c_lime", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zb + 0.5), F.p(a, -d, zb + 0.5)])
        B.fbox(fm, F, a, b, -d - 0.01, -d + 0.08, zb + 0.5, zb + 0.58)
        for s in (a, b - 0.08, m_ - 0.04):
            B.fbox(fm, F, s, s + 0.08, -d - 0.01, -d + 0.08, zb + 0.5, zs)


def _bb(F, s0, s1, d0, d1, z0, z1):
    ps = [F.p(s, d, 0) for s in (s0, s1) for d in (d0, d1)]
    return (min(p[0] for p in ps), max(p[0] for p in ps), min(p[1] for p in ps), max(p[1] for p in ps), z0, z1)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) > 0: P = P[::-1]                                  # CW so Frame normal points outward
    W = "c_brick2"
    zg = 4.4                                                             # ground storey (limestone)
    fl = [zg + 3.4 * i for i in range(5)]                                # floor lines: 4.4 7.8 11.2 14.6 (18.0)
    zc = He - 0.9                                                        # cornice base
    zp = Ht + 0.5                                                        # parapet top (slightly above GIS top)
    edges = []
    for i in range(len(P)):
        F, L = Frame.between(P[i], P[(i + 1) % len(P)]); edges.append((F, L))
    longest = sorted(range(len(edges)), key=lambda i: -edges[i][1])[:2]
    for i, (F, L) in enumerate(edges):
        if L < 0.05: continue
        # bays
        nb = int((L - 1.2) // 3.1) if L > 4.0 else 0
        cs = [L / 2 + (k - (nb - 1) / 2) * (L / max(nb, 1)) for k in range(nb)] if nb else []
        nga = int((L - 1.0) // 4.2) if L > 5.0 else 0
        gs = [L / 2 + (k - (nga - 1) / 2) * (L / max(nga, 1)) for k in range(nga)] if nga else []
        # ground storey: rusticated limestone with arched openings
        gw = 2.3; r_ = gw / 2; zs = 2.9; dc = gs[len(gs) // 2] if (i in longest and gs) else None
        ops = [(c - gw / 2, c + gw / 2, c) for c in gs]
        piers = []; s_ = 0.0
        for (a, b, c) in ops: piers.append((s_, a)); s_ = b
        piers.append((s_, L))
        for (a, b) in piers:
            if b - a < 0.01: continue
            B.poly("c_lime", [F.p(a, 0, 0), F.p(b, 0, 0), F.p(b, 0, zg), F.p(a, 0, zg)])
            for z in [0.6 + 0.55 * k for k in range(7)]:                 # rusticated blocks
                B.fbox("c_lime", F, a, b, 0.0, 0.035, z, z + 0.48)
            B.fbox("c_lime", F, a, b, 0.0, 0.12, 0.0, 0.6)              # water table
        for (a, b, c) in ops:
            n = 10; m_ = c
            pts = [(m_ - r_ * math.cos(math.pi * k / n), zs + r_ * math.sin(math.pi * k / n)) for k in range(n + 1)]
            B.poly("c_lime", [F.p(a, 0, zs + r_), F.p(b, 0, zs + r_), F.p(b, 0, zg), F.p(a, 0, zg)])
            half = n // 2                                                 # spandrel corners above arch
            B.poly("c_lime", [F.p(a, 0, zs + r_)] + [F.p(s, 0, z) for (s, z) in pts[:half + 1]])
            B.poly("c_lime", [F.p(s, 0, z) for (s, z) in pts[half:]] + [F.p(b, 0, zs + r_)])
            if c != dc:
                B.poly("c_lime", [F.p(a, 0, 0), F.p(b, 0, 0), F.p(b, 0, 0.6), F.p(a, 0, 0.6)])
                B.fbox("c_lime", F, a, b, 0.0, 0.12, 0.0, 0.6)
            _arch(B, F, a, b, 0.0 if c == dc else 0.6, zs, door=(c == dc))
        # ground-to-first belt course
        B.fbox("c_lime", F, -0.12, L + 0.12, 0.0, 0.22, zg - 0.15, zg + 0.35)
        B.fbox("c_lime", F, -0.16, L + 0.16, 0.0, 0.3, zg + 0.35, zg + 0.45)
        # brick upper storeys
        rows = [(f + 0.85, f + 2.75) for f in fl[:4]]
        ww = 1.15
        _wall_edge(B, F, L, (zg + 0.45, zc), rows, W, cs, ww)
        # wall behind arch heads (arch window top at 2.9 + r)
        for c in cs:
            for (zb, zt) in rows:
                _window(B, F, c - ww / 2, c + ww / 2, zb, zt)
        # belt course at 4th floor and stone quoin-like corner pilasters on long edges
        B.fbox("c_lime", F, -0.05, L + 0.05, 0.0, 0.1, fl[3] + 0.15, fl[3] + 0.4)
        if L > 8:
            for s0 in (0.0, L - 0.7):
                for k in range(int((zc - zg - 0.5) // 0.6)):
                    w_ = 0.7 if k % 2 == 0 else 0.45
                    s_a = s0 if s0 == 0.0 else L - w_
                    B.fbox("c_lime", F, s_a, s_a + w_, 0.0, 0.05, zg + 0.5 + k * 0.6, zg + 0.5 + k * 0.6 + 0.54)
        # entablature: architrave, frieze, modillioned cornice
        B.fbox("c_lime", F, -0.05, L + 0.05, 0.0, 0.1, zc, zc + 0.25)
        B.fbox(K + "modillion", F, -0.05, L + 0.05, 0.0, 0.05, zc + 0.25, zc + 0.7)
        B.fbox(K + "modillion", F, -0.3, L + 0.3, 0.0, 0.35, zc + 0.7, zc + 0.8)
        B.fbox(K + "modillion", F, -0.6, L + 0.6, 0.0, 0.65, zc + 0.8, zc + 0.98)
        B.fbox(K + "modillion", F, -0.7, L + 0.7, 0.0, 0.75, zc + 0.98, zc + 1.08)
        for k in range(int(L // 0.6)):
            s = 0.3 + k * 0.6
            B.fbox(K + "modillion", F, s - 0.07, s + 0.07, 0.35, 0.62, zc + 0.68, zc + 0.8)
        # parapet
        B.poly(W, [F.p(0, 0, zc + 1.08), F.p(L, 0, zc + 1.08), F.p(L, 0, zp), F.p(0, 0, zp)])
        B.poly(W, [F.p(L, -0.35, zc + 1.08), F.p(0, -0.35, zc + 1.08), F.p(0, -0.35, zp), F.p(L, -0.35, zp)])
        B.fbox("c_lime", F, -0.05, L + 0.05, -0.42, 0.08, zp, zp + 0.14)
    # roof
    sc_site.cap(B, K + "roof", P, [], zc + 1.1)
    cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    sxx = sum((p[0] - cx) ** 2 for p in P); syy = sum((p[1] - cy) ** 2 for p in P); sxy = sum((p[0] - cx) * (p[1] - cy) for p in P)
    th = 0.5 * math.atan2(2 * sxy, sxx - syy); t = (math.cos(th), math.sin(th))
    ok = lambda s_, d_: sc_site._pip(*fr.p(s_, d_, 0)[:2], P)
    fr = Frame(cx - t[0] * 4, cy - t[1] * 4, t[0], t[1])
    z = zc + 1.1
    # mechanical penthouse (brick) with louvres, stair bulkhead, RTUs, vents
    B.fbox(W, fr, 0, 8, -2.5, 2.5, z, z + 3.0)
    B.fbox("c_lime", fr, -0.1, 8.1, -2.6, 2.6, z + 3.0, z + 3.15)
    for k in range(3):
        B.fbox("louver", fr, 1 + k * 2.4, 2.6 + k * 2.4, 2.5, 2.54, z + 0.8, z + 2.4)
        for j in range(8):
            B.fbox("louver", fr, 1 + k * 2.4, 2.6 + k * 2.4, 2.5, 2.6, z + 0.9 + j * 0.19, z + 0.94 + j * 0.19)
    B.fbox(W, fr, 10, 13, -1.5, 1.5, z, z + 2.8)
    B.fbox("c_lime", fr, 9.9, 13.1, -1.6, 1.6, z + 2.8, z + 2.95)
    B.fbox("c_door", fr, 13.0, 13.04, -0.5, 0.5, z, z + 2.1)
    for (s, d) in ((-10, 1.5), (-6, -2.0), (15, 0.5), (-13, -2.5)):
        if not (ok(s - 1, d - 1) and ok(s + 3.4, d + 2.4)): continue
        B.fbox(K + "mech", fr, s, s + 2.4, d, d + 1.4, z, z + 1.2)
        B.fbox("louver", fr, s + 0.2, s + 2.2, d + 0.2, d + 1.2, z + 1.2, z + 1.25)
        B.cyl("louver", *fr.p(s + 1.2, d + 0.7, 0)[:2], 0.4, z + 1.2, z + 1.35, seg=16)
    for (s, d) in ((-14, -3), (-2, 3), (5, -4), (12, -3), (16, 3), (-8, 4)):
        if not ok(s, d): continue
        x, y, _ = fr.p(s, d, 0)
        B.cyl(K + "mech", x, y, 0.12, z, z + 0.9, seg=10); B.cyl(K + "mech", x, y, 0.2, z + 0.9, z + 1.05, seg=10)
