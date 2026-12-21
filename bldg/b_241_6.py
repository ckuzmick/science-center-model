"""241-6: low two-storey institutional building on a curving site north-east of the Science Center (Kirkland / Divinity
area).  Not positively identified; modelled in the local late-20th-c. campus idiom: red-brick walls following every edge of
the curved footprint, cast-stone water table, sill band and coping, deep-reveal punched windows with dark bronze aluminium
frames, transoms and mullions, a recessed glazed entrance under a steel canopy, brick parapet with cast-stone coping, flat
membrane roof with skylight strip, rooftop air-handling units, louvred penthouse and vent stacks."""
from sc_lib import *
import math, random
import sc_site

K = "b241_6_"
Z1 = 4.3          # second floor level
WT = 0.55         # water table top


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.32, 0.13, 0.09), rough=0.85)
    M[K + "stone"] = mat_concrete(K + "stone", (0.62, 0.59, 0.53), rough=0.8, stain=0.3)
    M[K + "frame"] = mat_paint(K + "frame", (0.07, 0.06, 0.05), rough=0.35, metallic=0.6, dirt=0.08)
    M[K + "mullion"] = mat_paint(K + "mullion", (0.07, 0.06, 0.05), rough=0.35, metallic=0.6, dirt=0.08)
    M[K + "roof"] = mat_membrane(K + "roof", (0.55, 0.55, 0.53))
    M[K + "mech"] = mat_paint(K + "mech", (0.60, 0.61, 0.60), rough=0.5, metallic=0.4)
    M[K + "louver"] = mat_paint(K + "louver", (0.25, 0.26, 0.25), rough=0.5, metallic=0.5)
    M[K + "canopy"] = mat_paint(K + "canopy", (0.10, 0.10, 0.10), rough=0.4, metallic=0.7)


def _wq(B, m, F, s0, s1, z0, z1, d=0.0):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3:
        B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def _window(B, F, a, b, zb, zt, W, rnd, transom=True):
    d = 0.28
    B.poly(W, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(a, -d, zt), F.p(a, 0, zt)])
    B.poly(W, [F.p(b, -d, zb), F.p(b, 0, zb), F.p(b, 0, zt), F.p(b, -d, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.fbox(K + "stone", F, a - 0.08, b + 0.08, -0.02, 0.06, zb - 0.12, zb)        # cast-stone sill
    B.fbox(W, F, a - 0.1, b + 0.1, 0.0, 0.015, zt, zt + 0.22)                      # soldier course
    fm = K + "frame"; fw = 0.06
    sc_site.ring(B, fm, F, a, b, zb, zt, fw, -d + 0.01, -d - 0.08)
    a2, b2, zb2, zt2 = a + fw, b - fw, zb + fw, zt - fw
    r = rnd.random()
    sc_site.pane(B, F, a2, b2, zb2, zt2, -d - 0.04, r)
    if transom and zt2 - zb2 > 1.5:
        sc_site.hbar(B, K + "mullion", F, a2, b2, zt2 - 0.5, -d - 0.01, 0.05, 0.05)
    if b2 - a2 > 1.2:
        n = 2 if b2 - a2 < 2.6 else 3
        for i in range(1, n):
            sc_site.vbar(B, K + "mullion", F, a2 + (b2 - a2) * i / n, zb2, zt2, -d - 0.01, 0.05, 0.05)


def _entrance(B, F, c, W, He):
    a, b = c - 2.2, c + 2.2; d = 1.4; zt = 3.4
    st = K + "stone"
    B.poly(W, [F.p(a, 0, 0), F.p(a, -d, 0), F.p(a, -d, zt), F.p(a, 0, zt)])
    B.poly(W, [F.p(b, -d, 0), F.p(b, 0, 0), F.p(b, 0, zt), F.p(b, -d, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("g_paved", [F.p(a, 0, 0.02), F.p(a, -d, 0.02), F.p(b, -d, 0.02), F.p(b, 0, 0.02)])
    fm = K + "frame"
    sc_site.ring(B, fm, F, a, b, 0.0, zt, 0.08, -d + 0.01, -d - 0.1, bottom=False)
    sc_site.pane(B, F, a + 0.08, b - 0.08, 0.0, zt - 0.08, -d - 0.05, 0.7)
    sc_site.hbar(B, K + "mullion", F, a + 0.08, b - 0.08, 2.5, -d - 0.02, 0.07, 0.06)
    for s in (c - 1.0, c, c + 1.0, a + 0.6, b - 0.6):
        sc_site.vbar(B, K + "mullion", F, s, 0.0, zt - 0.08, -d - 0.02, 0.07, 0.06)
    for s0, s1 in ((c - 0.98, c - 0.02), (c + 0.02, c + 0.98)):                  # door push bars
        B.fbox(K + "mullion", F, s0 + 0.1, s1 - 0.1, -d + 0.02, -d + 0.07, 1.0, 1.05)
    # flat steel canopy on two round columns
    B.fbox(K + "canopy", F, a - 0.8, b + 0.8, -d + 0.1, 2.6, zt + 0.25, zt + 0.5)
    B.fbox(K + "canopy", F, a - 0.85, b + 0.85, 2.55, 2.65, zt + 0.2, zt + 0.55)
    for s in (a - 0.4, b + 0.4):
        x, y, _ = F.p(s, 2.2, 0)
        B.cyl(K + "canopy", x, y, 0.1, 0.0, zt + 0.25, seg=16)
    B.fbox(st, F, a - 0.3, b + 0.3, 0.0, 3.0, -0.05, 0.03)                       # entry slab
    # signage band above
    B.fbox(st, F, a - 0.5, b + 0.5, 0.0, 0.05, zt + 0.9, zt + 1.4)


def _edge(B, F, L, He, W, rnd, ent):
    st = K + "stone"
    segs = [(0, L)] if ent is None else [(0, ent - 2.2), (ent + 2.2, L)]
    for s0, s1 in segs:
        B.fbox(st, F, s0 - 0.02, s1 + 0.02, 0.0, 0.08, 0.0, WT)                   # water table
        B.fbox(st, F, s0 - 0.04, s1 + 0.04, 0.0, 0.12, WT - 0.08, WT)
    rows = [(1.0, 3.5), (Z1 + 0.85, He - 0.95)]
    if L < 1.5:
        _wq(B, W, F, 0, L, WT, He)
    else:
        nb = max(1, int(round(L / 3.0)))
        bw = L / nb
        ww = min(1.9, bw - 0.6) if bw > 1.6 else bw - 0.5
        ops = [(bw * (i + 0.5) - ww / 2, bw * (i + 0.5) + ww / 2) for i in range(nb)] if ww > 0.5 else []
        if ent is not None:
            ops0 = [(a, b) for (a, b) in ops if b < ent - 2.6 or a > ent + 2.6]
            _entrance(B, F, ent, W, He)
        else:
            ops0 = ops
        z = WT
        for k, (zb, zt) in enumerate(rows):
            ol = ops0 if k == 0 else ops
            if k == 0 and ent is not None:
                ol = sorted(ol + [(ent - 2.2, ent + 2.2, "E")])
            zb_ = zb
            top = rows[k + 1][0] if k + 1 < len(rows) else He
            if k == 0 and ent is not None:
                _wq(B, W, F, 0, ent - 2.2, z, zb); _wq(B, W, F, ent + 2.2, L, z, zb)
            else:
                _wq(B, W, F, 0, L, z, zb)
            _wq(B, W, F, 0, L, zt, top)
            prev = 0.0
            for o in ol:
                a, b = o[0], o[1]
                if len(o) == 3:            # entrance void: wall below/above handled separately
                    _wq(B, W, F, prev, a, zb, zt); prev = b
                    _wq(B, W, F, a, b, WT, zb) if False else None
                    continue
                _wq(B, W, F, prev, a, zb, zt)
                _window(B, F, a, b, zb, zt, W, rnd)
                prev = b
            _wq(B, W, F, prev, L, zb, zt)
            z = top
        if ent is not None:
            pass
    # cast-stone sill band at second floor, brick corbel band below parapet
    B.fbox(st, F, -0.03, L + 0.03, 0.0, 0.1, Z1 - 0.05, Z1 + 0.25)
    B.fbox(W, F, -0.05, L + 0.05, 0.0, 0.06, He - 0.55, He - 0.35)
    B.fbox(W, F, -0.08, L + 0.08, 0.0, 0.1, He - 0.35, He - 0.25)
    # parapet
    zp1 = He + 0.9
    _wq(B, W, F, 0, L, He, zp1)
    _wq(B, W, F, L, 0, He, zp1, d=-0.35) if False else B.poly(W, [F.p(L, -0.35, He), F.p(0, -0.35, He), F.p(0, -0.35, zp1), F.p(L, -0.35, zp1)])
    B.fbox(st, F, -0.06, L + 0.06, -0.42, 0.06, zp1, zp1 + 0.12)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    rnd = random.Random(2416)
    W = K + "brick"
    He = max(He, 7.8)
    edges = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        F, L = Frame.between(a, b)
        if L > 0.05: edges.append((F, L))
    # entrance on the longest edge
    ei = max(range(len(edges)), key=lambda i: edges[i][1])
    for i, (F, L) in enumerate(edges):
        ent = L / 2 if (i == ei and L > 9) else None
        if ent is not None:
            # make sure the entrance void sits between bays: clear the ground storey wall below the door head
            pass
        _edge(B, F, L, He, W, rnd, ent)
        if ent is not None:
            _wq(B, W, F, ent - 2.2, ent + 2.2, 3.4, 3.5)
    # roof
    sc_site.cap(B, K + "roof", P, [], He + 0.02)
    cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    # find interior points for rooftop equipment (test against polygon)
    def inside(x, y):
        c = False
        for i in range(len(P)):
            (x1, y1), (x2, y2) = P[i], P[(i + 1) % len(P)]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
        return c

    def clear(x, y, R):
        return all(inside(x + dx, y + dy) for dx in (-R, 0, R) for dy in (-R, 0, R))
    pts = []
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    for gx in range(int(min(xs)) + 6, int(max(xs)) - 5, 9):
        for gy in range(int(min(ys)) + 6, int(max(ys)) - 5, 9):
            if clear(gx, gy, 5.0): pts.append((gx, gy))
    rnd.shuffle(pts)
    z0 = He + 0.02
    for k, (x, y) in enumerate(pts[:7]):
        if k == 0:     # louvred mechanical penthouse
            B.box(K + "mech", x - 3.5, x + 3.5, y - 2.5, y + 2.5, z0, z0 + 2.6)
            B.box(K + "mech", x - 3.6, x + 3.6, y - 2.6, y + 2.6, z0 + 2.6, z0 + 2.75)
            for j in range(10):
                zz = z0 + 0.4 + j * 0.18
                B.box(K + "louver", x - 3.0, x + 3.0, y - 2.56, y - 2.5, zz, zz + 0.08)
        elif k in (1, 2, 3):   # rooftop air-handling units with fans
            B.box(K + "mech", x - 2.2, x + 2.2, y - 1.1, y + 1.1, z0 + 0.3, z0 + 1.7)
            B.box(K + "louver", x - 2.3, x + 2.3, y - 1.2, y + 1.2, z0, z0 + 0.3)
            for sx in (-1.1, 1.1):
                B.cyl(K + "louver", x + sx, y, 0.55, z0 + 1.7, z0 + 1.85, seg=20)
                B.cyl(K + "mech", x + sx, y, 0.12, z0 + 1.85, z0 + 1.95, seg=10)
            B.pipe(K + "mech", (x - 2.2, y, z0 + 0.8), (x - 4.0, y, z0 + 0.8), 0.25)
            B.pipe(K + "mech", (x - 4.0, y, z0 + 0.8), (x - 4.0, y, z0 + 0.05), 0.25)
        elif k == 4:   # pitched skylight strip
            B.box(K + "frame", x - 4, x + 4, y - 1.2, y + 1.2, z0, z0 + 0.45)
            for sgn in (-1, 1):
                B.poly("c_glass", [(x - 4, y + sgn * 1.2, z0 + 0.45), (x + 4, y + sgn * 1.2, z0 + 0.45), (x + 4, y, z0 + 1.2), (x - 4, y, z0 + 1.2)][::sgn])
            B.poly(K + "frame", [(x - 4, y - 1.2, z0 + 0.45), (x - 4, y + 1.2, z0 + 0.45), (x - 4, y, z0 + 1.2)])
            B.poly(K + "frame", [(x + 4, y + 1.2, z0 + 0.45), (x + 4, y - 1.2, z0 + 0.45), (x + 4, y, z0 + 1.2)])
            for j in range(9):
                xx = x - 4 + j
                B.beam(K + "mullion", (xx, y - 1.2, z0 + 0.47), (xx, y, z0 + 1.22), 0.05, 0.05)
                B.beam(K + "mullion", (xx, y + 1.2, z0 + 0.47), (xx, y, z0 + 1.22), 0.05, 0.05)
        else:          # vent stacks and roof hatch
            for j in range(3):
                B.cyl(K + "mech", x + j * 0.8, y, 0.12, z0, z0 + 1.2, seg=12)
                B.cyl(K + "mech", x + j * 0.8, y, 0.2, z0 + 1.2, z0 + 1.32, seg=12)
            B.box(K + "mech", x - 0.5, x + 0.5, y + 1.0, y + 2.0, z0, z0 + 0.6)
