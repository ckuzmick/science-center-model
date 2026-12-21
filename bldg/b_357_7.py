"""357-7: Harvard Square commercial block (long brick mixed-use building on the Brattle St / JFK St wedge).
Five storeys: a continuous ground-floor shopfront arcade (granite-based brick piers, recessed plate glass on panelled
bulkheads, transoms, sign band, awnings, recessed shop doors), four upper floors of buff-red brick with 1-over-1 double-hung
sash in deep reveals with limestone sills/lintels, limestone belt courses, bracketed sheet-metal cornice, brick parapet with
coping, flat membrane roof with a brick mechanical penthouse, rooftop units and vents; rounded GIS corners kept as faceted walls."""
from sc_lib import *
import math, random
import sc_site

K = "b357_7_"
GF = 4.6          # ground-floor (shop) height


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.36, 0.15, 0.09), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.62, 0.58, 0.52))
    M[K + "granite"] = mat_concrete(K + "granite", (0.40, 0.39, 0.38), rough=0.7, stain=0.25, speck=0.35)
    M[K + "cornice"] = mat_paint(K + "cornice", (0.20, 0.22, 0.20), rough=0.5, dirt=0.25)
    M[K + "bracket"] = mat_paint(K + "bracket", (0.20, 0.22, 0.20), rough=0.5, dirt=0.25)
    M[K + "shopframe"] = mat_paint(K + "shopframe", (0.05, 0.06, 0.055), rough=0.35, dirt=0.1)
    M[K + "mullion"] = mat_paint(K + "mullion", (0.05, 0.06, 0.055), rough=0.35, dirt=0.05)
    M[K + "door"] = mat_paint(K + "door", (0.04, 0.045, 0.04), rough=0.3, dirt=0.05)
    M[K + "awning"] = mat_paint(K + "awning", (0.06, 0.16, 0.10), rough=0.85, dirt=0.2)
    M[K + "roof"] = M.get("c_roofflat") or mat_membrane(K + "roof")
    M[K + "mech"] = mat_paint(K + "mech", (0.55, 0.56, 0.55), rough=0.45, metallic=0.4, dirt=0.3)


def _wq(B, m, F, s0, s1, z0, z1, d=0.0):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3:
        B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def _band(B, W, F, L, z0, z1, holes):
    """Wall strip z0..z1 with rectangular holes [(a,b,zb,zt)] that share zb,zt."""
    if not holes:
        _wq(B, W, F, 0, L, z0, z1); return
    zb, zt = holes[0][2], holes[0][3]
    _wq(B, W, F, 0, L, z0, zb); _wq(B, W, F, 0, L, zt, z1)
    cur = 0.0
    for a, b, _, _ in holes:
        _wq(B, W, F, cur, a, zb, zt); cur = b
    _wq(B, W, F, cur, L, zb, zt)


def _shopfront(B, F, L, W, rnd, door):
    G, SF, MU = K + "granite", K + "shopframe", K + "mullion"
    pier = 0.55
    n = max(1, int(round((L - pier) / 3.4)))
    bay = (L - pier) / n
    holes = []
    zt = GF - 0.95
    for i in range(n):
        a = pier + i * bay; b = a + bay - pier
        holes.append((a, b, 0.0, zt))
    _band(B, W, F, L, 0.0, GF, holes)
    dbay = n // 2 if door else -1
    d = -0.35
    for i, (a, b, _, _) in enumerate(holes):
        for s_ in (a, b):                                                        # reveals
            B.poly(W, [F.p(s_, 0, 0), F.p(s_, d, 0), F.p(s_, d, zt), F.p(s_, 0, zt)])
        B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, d, zt), F.p(a, d, zt)])
        B.poly(G, [F.p(a, 0, 0.01), F.p(a, d, 0.01), F.p(b, d, 0.01), F.p(b, 0, 0.01)])
        sash_ring = (a + 0.06, b - 0.06)
        sc_site.ring(B, SF, F, a, b, 0.0, zt, 0.07, d, d - 0.08)
        zg = 0.55
        if i == dbay:                                                            # recessed shop door with sidelights
            c = (a + b) / 2; dw = 1.0
            B.fbox(G, F, c - dw / 2 - 0.1, c + dw / 2 + 0.1, d - 1.0, d, 0.0, 0.02)
            for s_ in (c - dw / 2, c + dw / 2):
                B.poly(SF, [F.p(s_, d, 0), F.p(s_, d - 1.0, 0), F.p(s_, d - 1.0, zt - 0.8), F.p(s_, d, zt - 0.8)])
            B.poly(SF, [F.p(c - dw / 2, d, zt - 0.8), F.p(c + dw / 2, d, zt - 0.8), F.p(c + dw / 2, d - 1.0, zt - 0.8), F.p(c - dw / 2, d - 1.0, zt - 0.8)])
            sc_site.pane(B, F, c - dw / 2 + 0.12, c + dw / 2 - 0.12, 0.25, zt - 0.95, d - 0.98, rnd.random(), m="c_shopglass")
            sc_site.ring(B, K + "door", F, c - dw / 2, c + dw / 2, 0.02, zt - 0.8, 0.12, d - 0.95, d - 1.0, wb=0.25)
            B.fbox(MU, F, c + dw / 2 - 0.25, c + dw / 2 - 0.2, d - 0.95, d - 0.9, 1.0, 1.1)          # pull
            sc_site.pane(B, F, a + 0.07, c - dw / 2, zg, zt - 0.8, d - 0.04, rnd.random(), m="c_shopglass")
            sc_site.pane(B, F, c + dw / 2, b - 0.07, zg, zt - 0.8, d - 0.04, rnd.random(), m="c_shopglass")
            for s0, s1 in ((a + 0.07, c - dw / 2), (c + dw / 2, b - 0.07)):
                B.fbox(SF, F, s0, s1, d - 0.06, d, 0.0, zg)
            B.fbox(MU, F, a + 0.07, b - 0.07, d - 0.06, d, zt - 0.85, zt - 0.75)
        else:
            B.fbox(SF, F, sash_ring[0], sash_ring[1], d - 0.06, d, 0.0, zg)      # panelled bulkhead
            B.fbox(MU, F, sash_ring[0] + 0.12, sash_ring[1] - 0.12, d, d + 0.02, 0.12, zg - 0.12)
            sc_site.pane(B, F, a + 0.07, b - 0.07, zg, zt - 0.8, d - 0.04, rnd.random(), m="c_shopglass")
            B.fbox(MU, F, a + 0.07, b - 0.07, d - 0.06, d, zt - 0.85, zt - 0.75)  # transom bar
            if b - a > 2.2:
                c = (a + b) / 2; B.fbox(MU, F, c - 0.03, c + 0.03, d - 0.06, d, zg, zt - 0.8)
        sc_site.pane(B, F, a + 0.07, b - 0.07, zt - 0.75, zt - 0.07, d - 0.04, rnd.random(), 0, 1, 0.85, 1.0, m="c_shopglass")
        for k in range(1, 4):
            s_ = a + (b - a) * k / 4; B.fbox(MU, F, s_ - 0.02, s_ + 0.02, d - 0.05, d - 0.01, zt - 0.75, zt - 0.07)
        if rnd.random() < 0.55:                                                  # canvas awning
            aw = K + "awning"
            B.poly(aw, [F.p(a + 0.05, 0.02, zt + 0.05), F.p(b - 0.05, 0.02, zt + 0.05), F.p(b - 0.05, 1.1, zt - 0.6), F.p(a + 0.05, 1.1, zt - 0.6)])
            B.poly(aw, [F.p(a + 0.05, 1.1, zt - 0.6), F.p(b - 0.05, 1.1, zt - 0.6), F.p(b - 0.05, 1.1, zt - 0.85), F.p(a + 0.05, 1.1, zt - 0.85)])
            for s_ in (a + 0.05, b - 0.05):
                B.poly(aw, [F.p(s_, 0.02, zt + 0.05), F.p(s_, 1.1, zt - 0.6), F.p(s_, 1.1, zt - 0.85), F.p(s_, 0.02, zt - 0.85)])
    # granite pier bases + stone pier caps
    for i in range(n + 1):
        s0 = 0.0 if i == 0 else holes[i - 1][1]
        s1 = holes[i][0] if i < n else L
        B.fbox(G, F, s0 - 0.03, s1 + 0.03, 0.0, 0.07, 0.0, 0.6)
        B.fbox(K + "stone", F, s0 - 0.04, s1 + 0.04, 0.0, 0.09, zt - 0.2, zt)
    # sign band and storefront cornice
    lay = sc_site._winlayer(B, "c_sign")
    f = B.poly("c_sign", [F.p(0.5, 0.06, zt + 0.12), F.p(L - 0.5, 0.06, zt + 0.12), F.p(L - 0.5, 0.06, GF - 0.3), F.p(0.5, 0.06, GF - 0.3)],
               [(0, 0), (1, 0), (1, 1), (0, 1)])
    if f is not None: f[lay] = rnd.random()
    B.fbox(SF, F, 0.3, L - 0.3, 0.0, 0.05, zt + 0.02, GF - 0.2)
    B.fbox(K + "cornice", F, -0.05, L + 0.05, 0.0, 0.22, GF - 0.25, GF - 0.05)
    B.fbox(K + "cornice", F, -0.08, L + 0.08, 0.0, 0.3, GF - 0.05, GF + 0.05)


def _upper(B, F, L, W, He, rnd):
    S = {"style": "brick", "dr": 0.24, "sash": "c_sash", "mm": "c_muntin", "win": "dh", "mun": (1, 1), "lintel": "stone"}
    nf = 4; z0 = GF + 0.05; fh = (He - 1.1 - z0) / nf
    bay = 2.6; ww = 1.05
    n = int((L - 0.8) // bay)
    for k in range(nf):
        zb = z0 + k * fh + 0.85; zt = zb + fh - 1.25
        zA = z0 + k * fh; zB = zA + fh
        if n < 1:
            _wq(B, W, F, 0, L, zA, zB); continue
        m = (L - n * bay) / 2
        holes = [(m + i * bay + (bay - ww) / 2, m + i * bay + (bay + ww) / 2, zb, zt) for i in range(n)]
        _band(B, W, F, L, zA, zB, holes)
        for a, b, _, _ in holes:
            sc_site.window(B, F, a, b, zb, zt, S, W, rnd.random(), ac=rnd.random() < 0.06)
        if k == 0:
            B.fbox(K + "stone", F, -0.04, L + 0.04, 0.0, 0.08, zA, zA + 0.35)      # belt course over shops
    zc = z0 + nf * fh
    _wq(B, W, F, 0, L, zc, He + 1.0)                                             # frieze + parapet
    S2 = K + "stone"
    B.fbox(S2, F, -0.04, L + 0.04, 0.0, 0.06, zc - 0.05, zc + 0.12)
    # bracketed cornice
    C = K + "cornice"
    B.fbox(C, F, -0.1, L + 0.1, 0.0, 0.2, He - 0.55, He - 0.35)
    B.fbox(C, F, -0.25, L + 0.25, 0.0, 0.7, He - 0.35, He - 0.15)
    B.fbox(C, F, -0.3, L + 0.3, 0.0, 0.8, He - 0.15, He)
    if L > 1.5:
        nb = max(2, int(L / 1.3))
        for j in range(nb):
            s_ = 0.4 + (L - 0.8) * j / (nb - 1)
            B.hexa(K + "bracket", [F.p(s_ - 0.08, 0.0, He - 1.05), F.p(s_ + 0.08, 0.0, He - 1.05), F.p(s_ + 0.08, 0.2, He - 1.05), F.p(s_ - 0.08, 0.2, He - 1.05),
                                   F.p(s_ - 0.08, 0.0, He - 0.35), F.p(s_ + 0.08, 0.0, He - 0.35), F.p(s_ + 0.08, 0.65, He - 0.35), F.p(s_ - 0.08, 0.65, He - 0.35)])
    # parapet inner face + coping
    B.poly(W, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, He + 1.0), F.p(L, -0.3, He + 1.0)])
    B.fbox(S2, F, -0.05, L + 0.05, -0.35, 0.06, He + 1.0, He + 1.12)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("357-7")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    order = sorted(range(n), key=lambda i: -lens[i])
    doors = set(order[:4])
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        if L >= 2.4:
            _shopfront(B, F, L, W, rnd, i in doors)
        else:
            _wq(B, W, F, 0, L, 0, GF)
            B.fbox(K + "granite", F, -0.03, L + 0.03, 0.0, 0.07, 0.0, 0.6)
            B.fbox(K + "cornice", F, -0.08, L + 0.08, 0.0, 0.3, GF - 0.25, GF + 0.05)
        _upper(B, F, L, W, He, rnd)
    sc_site.cap(B, K + "roof", P, [], He + 0.15)
    sc_site.cap(B, W, P, [], 0.02)
    # mechanical penthouse aligned with the longest wall
    F0, L0 = Frame.between(P[order[0]], P[(order[0] + 1) % n])
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    t, nn = F0.t, F0.n
    ph = min(4.0, max(2.8, Ht - He - 0.6))
    def rect(c0, c1, hw, hd):
        return [(cx + t[0] * u + nn[0] * v, cy + t[1] * u + nn[1] * v) for u, v in ((c0, -hd), (c1, -hd), (c1, hd), (c0, hd))]
    pen = rect(-6.0, 4.0, 0, 3.0)
    pen = [(x, y) for x, y in pen]
    if sc_site.area(pen) < 0: pen = pen[::-1]
    if all(sc_site._pip(x, y, P) for x, y in pen):
        B.prism(W, pen, He + 0.15, He + 0.15 + ph, cap_m=K + "roof")
        for i in range(4):
            Fp, Lp = Frame.between(pen[i], pen[(i + 1) % 4])
            B.fbox(K + "stone", Fp, -0.05, Lp + 0.05, -0.1, 0.06, He + 0.15 + ph - 0.05, He + 0.25 + ph)
            if i in (0, 2):
                B.fbox(K + "mech", Fp, Lp * 0.3, Lp * 0.3 + 1.4, 0.0, 0.08, He + 0.6, He + 1.9)     # louvre
                for z_ in range(6): B.fbox(K + "mullion", Fp, Lp * 0.3, Lp * 0.3 + 1.4, 0.08, 0.12, He + 0.7 + z_ * 0.2, He + 0.76 + z_ * 0.2)
            else:
                B.fbox(K + "door", Fp, Lp / 2 - 0.45, Lp / 2 + 0.45, 0.0, 0.05, He + 0.15, He + 2.25)
    # rooftop units, vents, hatch
    for u, v, w, dd, h in ((8.0, 0.0, 2.6, 1.6, 1.4), (12.5, -1.0, 2.0, 1.4, 1.2), (-11.0, 1.0, 2.4, 1.5, 1.3)):
        q = rect(u - w / 2, u + w / 2, 0, dd / 2)
        q = [(x + nn[0] * v, y + nn[1] * v) for x, y in q]
        if sc_site.area(q) < 0: q = q[::-1]
        if all(sc_site._pip(x, y, P) for x, y in q):
            B.prism(K + "mech", q, He + 0.15, He + 0.15 + h, bottom=False)
            mx = sum(x for x, _ in q) / 4; my = sum(y for _, y in q) / 4
            B.cyl(K + "mullion", mx, my, 0.45, He + 0.15 + h, He + 0.35 + h, seg=20)
    for u in (-15.0, -3.0, 15.0):
        x, y = cx + t[0] * u + nn[0] * 1.8, cy + t[1] * u + nn[1] * 1.8
        if sc_site._pip(x, y, P):
            B.cyl(K + "mech", x, y, 0.12, He + 0.15, He + 1.0, seg=12)
            B.cyl(K + "mech", x, y, 0.22, He + 1.0, He + 1.1, seg=12)
