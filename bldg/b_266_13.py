"""266-13: Hemenway Gymnasium (Harvard, rebuilt 1938, Georgian Revival), behind Austin Hall north-west of the
Science Center. Red brick on a granite water table, limestone belt course, tall round-arched gym-hall windows with
brick voussoirs, limestone keystones, impost blocks and white multi-light sash with radiating fanlight muntins,
12-light rectangular ground-floor sash with stone sills and splayed lintels, limestone entrance surround with a
pediment, limestone frieze + dentilled modillion cornice, low slate hip roof with brick chimneys and roof vents."""
from sc_lib import *
import math
import sc_site

K = "b266_13_"
BAY = 4.3; WW = 1.9; Z1 = 4.9


def materials(M):
    M[K + "sash"] = mat_paint(K + "sash", (0.72, 0.71, 0.67), rough=0.4, dirt=0.2)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.72, 0.71, 0.67), rough=0.4, dirt=0.2)
    M[K + "dentil"] = mat_paint(K + "dentil", (0.70, 0.69, 0.64), rough=0.5, dirt=0.25)
    M[K + "vent"] = mat_paint(K + "vent", (0.25, 0.26, 0.26), rough=0.5, metallic=0.5)


def _q(F, c, zs, rr, t, d):
    return F.p(c - rr * math.cos(t), d, zs + rr * math.sin(t))


def _arch_win(B, F, a, b, zb, zs, W):
    d = 0.32; S = K + "sash"; Mu = K + "muntin"; n = 12
    r = (b - a) / 2; c = (a + b) / 2; top = zs + r
    A0 = [_q(F, c, zs, r, math.pi * i / n, 0) for i in range(n + 1)]
    A1 = [_q(F, c, zs, r, math.pi * i / n, -d) for i in range(n + 1)]
    B.poly(W, [F.p(a, 0, top)] + A0[: n // 2 + 1])
    B.poly(W, A0[n // 2:] + [F.p(b, 0, top)])
    for i in range(n):
        B.poly(W, [A0[i + 1], A0[i], A1[i], A1[i + 1]])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb)] + A1[::-1])
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zs), F.p(s_, 0, zs)][:: 1 if s_ == b else -1])
    B.poly("c_lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    # brick voussoir ring (slightly proud) + limestone keystone + impost blocks
    for i in range(n):
        t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
        B.hexa(W, [_q(F, c, zs, r, t0, 0), _q(F, c, zs, r + 0.42, t0, 0), _q(F, c, zs, r + 0.42, t1, 0), _q(F, c, zs, r, t1, 0),
                   _q(F, c, zs, r, t0, 0.05), _q(F, c, zs, r + 0.42, t0, 0.05), _q(F, c, zs, r + 0.42, t1, 0.05), _q(F, c, zs, r, t1, 0.05)])
    B.fbox("c_lime", F, c - 0.18, c + 0.18, 0.0, 0.1, top - 0.08, top + 0.5)
    for s_ in (a, b):
        B.fbox("c_lime", F, s_ - 0.22 if s_ == a else s_ - 0.05, s_ + 0.05 if s_ == a else s_ + 0.22, 0.0, 0.08, zs - 0.25, zs)
    # sash frame, fanlight muntins, lower sash grid
    t = 0.07; dd = -d
    B.fbox(S, F, a, b, dd, dd + 0.08, zb, zb + t)
    B.fbox(S, F, a, a + t, dd, dd + 0.08, zb, zs); B.fbox(S, F, b - t, b, dd, dd + 0.08, zb, zs)
    B.fbox(S, F, a, b, dd, dd + 0.09, zs - 0.05, zs + 0.05)
    for k in range(1, 4):
        th = math.pi * k / 4
        B.beam(Mu, F.p(c, dd + 0.03, zs), _q(F, c, zs, r - 0.03, th, dd + 0.03), w=0.035, h=0.035, up=(F.n[0], F.n[1], 0))
    for k in range(13):
        th = math.pi * k / 12
        if k < 12:
            p0 = _q(F, c, zs, r * 0.45, th, dd + 0.03); p1 = _q(F, c, zs, r * 0.45, th + math.pi / 12, dd + 0.03)
            B.beam(Mu, p0, p1, w=0.03, h=0.03, up=(F.n[0], F.n[1], 0))
    zm = (zb + zs) / 2
    B.fbox(S, F, a, b, dd, dd + 0.1, zm - 0.04, zm + 0.04)
    for k in (1, 2):
        s_ = a + (b - a) * k / 3
        B.fbox(Mu, F, s_ - 0.018, s_ + 0.018, dd, dd + 0.05, zb, zs)
    for z0, z1 in ((zb, zm), (zm, zs)):
        for k in (1, 2):
            z = z0 + (z1 - z0) * k / 3
            B.fbox(Mu, F, a, b, dd, dd + 0.05, z - 0.018, z + 0.018)
    B.fbox("c_lime", F, a - 0.12, b + 0.12, -0.02, 0.1, zb - 0.16, zb)
    return top


def _rect_win(B, F, a, b, zb, zt, W):
    d = 0.28; S = K + "sash"; Mu = K + "muntin"
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)][:: 1 if s_ == b else -1])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; dd = -d
    B.fbox(S, F, a, b, dd, dd + 0.08, zb, zb + t); B.fbox(S, F, a, b, dd, dd + 0.08, zt - t, zt)
    B.fbox(S, F, a, a + t, dd, dd + 0.08, zb, zt); B.fbox(S, F, b - t, b, dd, dd + 0.08, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, dd, dd + 0.1, zm - 0.035, zm + 0.035)
    for k in (1, 2):
        s_ = a + (b - a) * k / 3
        B.fbox(Mu, F, s_ - 0.018, s_ + 0.018, dd, dd + 0.05, zb, zt)
    for z0, z1 in ((zb, zm), (zm, zt)):
        z = (z0 + z1) / 2
        B.fbox(Mu, F, a, b, dd, dd + 0.05, z - 0.018, z + 0.018)
    B.fbox("c_lime", F, a - 0.1, b + 0.1, -0.02, 0.09, zb - 0.14, zb)
    # splayed limestone lintel with keystone
    B.poly("c_lime", [F.p(a - 0.18, 0.03, zt), F.p(b + 0.18, 0.03, zt), F.p(b + 0.32, 0.03, zt + 0.42), F.p(a - 0.32, 0.03, zt + 0.42)])
    B.fbox("c_lime", F, a - 0.32, b + 0.32, 0.0, 0.03, zt, zt + 0.42)
    B.fbox("c_lime", F, (a + b) / 2 - 0.16, (a + b) / 2 + 0.16, 0.0, 0.07, zt - 0.05, zt + 0.5)


def _door(B, F, c, W):
    dw = 2.4; a, b = c - dw / 2, c + dw / 2; zt = 3.2; d = 0.4
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, 0.45), F.p(s_, -d, 0.45), F.p(s_, -d, zt + 0.9), F.p(s_, 0, zt + 0.9)][:: 1 if s_ == b else -1])
    B.poly(W, [F.p(a, 0, zt + 0.9), F.p(b, 0, zt + 0.9), F.p(b, -d, zt + 0.9), F.p(a, -d, zt + 0.9)])
    B.fbox("c_door", F, a, b, -d - 0.05, -d + 0.02, 0.45, zt)
    for s_ in (c - 0.02,):
        B.fbox(K + "sash", F, s_, s_ + 0.04, -d + 0.02, -d + 0.06, 0.45, zt)
    for k in range(2):                                                   # panel mouldings
        for z0, z1 in ((0.8, 1.8), (2.0, 3.0)):
            s0 = a + 0.2 + k * dw / 2; s1 = s0 + dw / 2 - 0.4
            B.fbox(K + "dentil", F, s0, s1, -d + 0.02, -d + 0.05, z0, z0 + 0.05)
            B.fbox(K + "dentil", F, s0, s1, -d + 0.02, -d + 0.05, z1 - 0.05, z1)
    B.poly("c_glass", [F.p(a, -d + 0.02, zt), F.p(b, -d + 0.02, zt), F.p(b, -d + 0.02, zt + 0.9), F.p(a, -d + 0.02, zt + 0.9)])
    for k in range(1, 6):
        s_ = a + dw * k / 6
        B.fbox(K + "muntin", F, s_ - 0.02, s_ + 0.02, -d + 0.02, -d + 0.06, zt, zt + 0.9)
    # limestone pilasters + entablature + triangular pediment
    for s0 in (a - 0.75, b + 0.15):
        B.fbox("c_lime", F, s0, s0 + 0.6, 0.0, 0.2, 0.45, zt + 1.1)
        B.fbox("c_lime", F, s0 - 0.06, s0 + 0.66, 0.0, 0.26, zt + 0.95, zt + 1.1)
        B.fbox("c_lime", F, s0 - 0.06, s0 + 0.66, 0.0, 0.26, 0.45, 0.75)
    e0, e1 = a - 0.95, b + 0.95; ze = zt + 1.1
    B.fbox("c_lime", F, e0, e1, 0.0, 0.3, ze, ze + 0.55)
    B.fbox("c_lime", F, e0 - 0.1, e1 + 0.1, 0.0, 0.42, ze + 0.55, ze + 0.7)
    hp = 1.2
    for dd in (0.0, 0.35):
        B.poly("c_lime", [F.p(e0, dd, ze + 0.7), F.p(e1, dd, ze + 0.7), F.p(c, dd, ze + 0.7 + hp)][:: 1 if dd else -1])
    for s0, s1 in ((e0 - 0.1, c), (c, e1 + 0.1)):
        z0 = ze + 0.7 + (0 if s0 < c else hp); z1 = ze + 0.7 + (hp if s0 < c else 0)
        B.hexa("c_lime", [F.p(s0, -0.0, z0), F.p(s1, 0.0, z1), F.p(s1, 0.45, z1), F.p(s0, 0.45, z0),
                          F.p(s0, 0.0, z0 + 0.18), F.p(s1, 0.0, z1 + 0.18), F.p(s1, 0.45, z1 + 0.18), F.p(s0, 0.45, z0 + 0.18)])
    for k in range(4):                                                   # granite steps
        B.fbox("g_curb", F, e0, e1, 0.0, 0.35 * (4 - k) + 0.3, 0.12 * k, 0.12 * (k + 1))
    for s0 in (e0 - 0.15, e1 - 0.05):                                    # iron handrails
        B.pipe(K + "vent", F.p(s0 + 0.1, 1.7, 0.95), F.p(s0 + 0.1, 0.35, 1.45), 0.025, seg=6)


def _wall(B, F, L, He, W, entrance):
    rows = [(1.1, 3.5, False), (Z1 + 0.9, He - 3.0, True)]
    n = int((L - 1.2) // BAY)
    if L < 3.0 or n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        return
    margin = (L - n * BAY) / 2
    cols = [(margin + i * BAY + (BAY - WW) / 2, margin + i * BAY + (BAY + WW) / 2) for i in range(n)]
    door = n // 2 if entrance and n >= 3 else None
    tops = [(zb, (zs + WW / 2) if ar else zs) for zb, zs, ar in rows]
    zl = [0.0]
    for zb, tp in tops: zl += [zb, tp]
    zl.append(He)
    for j in range(0, len(zl) - 1, 2):
        B.poly(W, [F.p(0, 0, zl[j]), F.p(L, 0, zl[j]), F.p(L, 0, zl[j + 1]), F.p(0, 0, zl[j + 1])])
    for ri, (zb, zs, ar) in enumerate(rows):
        top = tops[ri][1]; cur = 0.0
        for ci, (a, b) in enumerate(cols):
            if ri == 0 and ci == door:
                continue
            B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, top), F.p(cur, 0, top)])
            if ar: _arch_win(B, F, a, b, zb, zs, W)
            else: _rect_win(B, F, a, b, zb, zs, W)
            cur = b
        B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, top), F.p(cur, 0, top)])
    if door is not None:
        c = margin + door * BAY + BAY / 2
        _door(B, F, c, W)
    # granite water table, limestone belt course
    B.fbox("g_curb", F, -0.08, L + 0.08, 0.0, 0.12, 0.0, 0.75)
    B.fbox("c_lime", F, -0.08, L + 0.08, 0.0, 0.15, 0.75, 0.9)
    B.fbox("c_lime", F, -0.05, L + 0.05, 0.0, 0.12, Z1 - 0.15, Z1 + 0.25)
    B.fbox("c_lime", F, -0.07, L + 0.07, 0.0, 0.16, Z1 + 0.25, Z1 + 0.35)
    # brick quoin strips at corners
    for s0 in (0.0, L - 0.7):
        for k in range(int(He / 0.6)):
            if k % 2 == 0:
                B.fbox(W, F, s0 + (0.0 if s0 == 0 else 0.0), s0 + 0.7, 0.0, 0.04, k * 0.6, k * 0.6 + 0.6)
    # entablature: limestone frieze, bed mould, dentils, modillions, corona
    B.fbox("c_lime", F, -0.05, L + 0.05, 0.0, 0.08, He - 1.1, He - 0.45)
    B.fbox("c_lime", F, -0.07, L + 0.07, 0.0, 0.18, He - 0.45, He - 0.35)
    m = int(L / 0.24)
    for i in range(m):
        s0 = (i + 0.25) * L / m
        B.fbox(K + "dentil", F, s0, s0 + 0.12, 0.18, 0.3, He - 0.35, He - 0.22)
    m2 = int(L / 0.75)
    for i in range(m2):
        s0 = (i + 0.35) * L / m2
        B.fbox(K + "dentil", F, s0, s0 + 0.16, 0.3, 0.62, He - 0.22, He - 0.1)
    B.fbox("c_lime", F, -0.25, L + 0.25, 0.0, 0.32, He - 0.22, He - 0.1)
    B.fbox("c_lime", F, -0.35, L + 0.35, 0.0, 0.72, He - 0.1, He + 0.12)
    B.fbox("c_copper", F, -0.35, L + 0.35, 0.68, 0.8, He - 0.05, He + 0.15)


def _hip(B, R, z, rise, ov=0.55):
    (ax, ay), _, (bx, by), _ = R
    ax -= ov; ay -= ov; bx += ov; by += ov
    w, h = bx - ax, by - ay; t = min(w, h) / 2; zt = z + rise
    if w >= h: r0, r1 = (ax + t, (ay + by) / 2), (bx - t, (ay + by) / 2)
    else: r0, r1 = ((ax + bx) / 2, ay + t), ((ax + bx) / 2, by - t)
    c = [(ax, ay, z), (bx, ay, z), (bx, by, z), (ax, by, z)]
    R0 = (*r0, zt); R1 = (*r1, zt)
    if w >= h:
        B.poly("c_slate", [c[0], c[1], R1, R0]); B.poly("c_slate", [c[1], c[2], R1])
        B.poly("c_slate", [c[2], c[3], R0, R1]); B.poly("c_slate", [c[3], c[0], R0])
    else:
        B.poly("c_slate", [c[0], c[1], R0]); B.poly("c_slate", [c[1], c[2], R1, R0])
        B.poly("c_slate", [c[2], c[3], R1]); B.poly("c_slate", [c[3], c[0], R0, R1])
    B.pipe("c_copper", R0, R1, 0.09, seg=8)                                # copper ridge roll
    for a_, b_ in ((c[0], R0 if w >= h else R0), (c[1], R1 if w >= h else R0), (c[2], R1), (c[3], R0 if w >= h else R1)):
        B.pipe("c_copper", a_, b_, 0.07, seg=6)                             # hip rolls
    for a_, b_ in ((c[0], c[1]), (c[1], c[2]), (c[2], c[3]), (c[3], c[0])):
        B.pipe("c_copper", a_, b_, 0.1, seg=8)                              # copper gutter


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    n = len(P); W = "c_brick1"
    edges = [Frame.between(P[i], P[(i + 1) % n]) for i in range(n)]
    Lmax = max(L for _, L in edges)
    # entrance on the longest south/east-facing wall
    best = max(range(n), key=lambda i: edges[i][1] * (1.0 if edges[i][0].n[1] < 0.3 else 0.3))
    for i, (F, L) in enumerate(edges):
        _wall(B, F, L, He, W, i == best)
    # roof: low slate hips over the two wings (decomposed rectangles of the L-plan) above a flat lead deck
    sc_site.cap(B, "c_lime", P, [], He + 0.12)
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    xm = -43.95 if x0 < -43.95 < x1 else (x0 + x1) / 2
    wings = [((x0, y0), (xm, y0), (xm, 51.98), (x0, 51.98)),
             ((xm, 36.95), (x1, 36.95), (x1, y1), (xm, y1))] if y1 > 60 else [((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    rise = max(1.5, Ht - He - 0.15)
    for wpts in wings:
        _hip(B, wpts, He + 0.15, rise)
    W2 = wings[-1]; rx = (W2[0][0] + W2[1][0]) / 2
    for y in (W2[0][1] + 10.0, W2[2][1] - 10.0):
        sc_site.chimney(B, rx, y, He, Ht + 1.6, W)
    W1 = wings[0]; ry = (W1[0][1] + W1[2][1]) / 2
    for x in (W1[0][0] + 12.0, W1[0][0] + 20.0, W1[0][0] + 28.0):          # gym-hall roof ventilators on the ridge
        y = ry; zr = Ht - 0.6
        B.cyl(K + "vent", x, y, 0.55, zr - 0.6, zr + 1.2, seg=16)
        B.cyl(K + "vent", x, y, 0.85, zr + 1.2, zr + 1.35, seg=16, r_top=0.3)
        for k in range(5):
            z = zr + 0.1 + 0.22 * k
            B.cyl(K + "vent", x, y, 0.6, z, z + 0.06, seg=16)
