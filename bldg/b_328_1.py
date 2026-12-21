"""328-1: Cambridge Rindge and Latin School (Broadway / Ellery St), the large five-storey school block east of
the Harvard Art Museums.  Red brick over a cast-stone base, cast-stone belt courses at each floor line,
punched paired aluminium windows (dark bronze frames, mullions, transoms) in deep brick reveals with
cast-stone sills, curtain-wall glass entrances at grade, brick parapet with stone coping, flat membrane roof
with rooftop air handlers, ducts, stair/elevator bulkheads and railings."""
from sc_lib import *
import math, random
import sc_site

K = "b328_1_"


def materials(M):
    M[K + "brick"] = M.get("c_brick3") or mat_paint(K + "brick", (0.30, 0.13, 0.08), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.60, 0.57, 0.50))
    M[K + "frame"] = mat_paint(K + "frame", (0.035, 0.03, 0.025), rough=0.35, metallic=0.6)
    M[K + "mull"] = mat_paint(K + "mull", (0.035, 0.03, 0.025), rough=0.35, metallic=0.6)
    M[K + "mech"] = mat_paint(K + "mech", (0.48, 0.49, 0.48), rough=0.5, metallic=0.4, dirt=0.3)
    M[K + "rail"] = mat_paint(K + "rail", (0.25, 0.26, 0.26), rough=0.5, metallic=0.6)
    M[K + "panel"] = mat_paint(K + "panel", (0.20, 0.30, 0.34), rough=0.4, metallic=0.3)


def _ccw(P):
    a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    return P if a > 0 else P[::-1]


def _window(B, F, a, b, zb, zt):
    W = K + "brick"; d = 0.30; fr = K + "frame"; mu = K + "mull"
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)][::(1 if s_ == b else -1)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.06
    B.fbox(fr, F, a, b, -d, -d + 0.09, zb, zb + t); B.fbox(fr, F, a, b, -d, -d + 0.09, zt - t, zt)
    B.fbox(fr, F, a, a + t, -d, -d + 0.09, zb, zt); B.fbox(fr, F, b - t, b, -d, -d + 0.09, zb, zt)
    zt2 = zt - (zt - zb) * 0.25                                      # transom bar
    B.fbox(mu, F, a, b, -d, -d + 0.08, zt2 - 0.03, zt2 + 0.03)
    n = 2 if b - a < 2.2 else 3
    for k in range(1, n):
        s = a + (b - a) * k / n
        B.fbox(mu, F, s - 0.03, s + 0.03, -d, -d + 0.08, zb, zt)
    B.fbox(K + "stone", F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.12, zb)   # sill


def _storefront(B, F, a, b, zt):
    W = K + "brick"; d = 0.45
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zt), F.p(s_, 0, zt)][::(1 if s_ == b else -1)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_glass", [F.p(a, -d, 0), F.p(b, -d, 0), F.p(b, -d, zt), F.p(a, -d, zt)])
    n = max(2, int((b - a) / 1.5))
    for k in range(n + 1):
        s = a + (b - a) * k / n
        B.fbox(K + "mull", F, s - 0.04, s + 0.04, -d, -d + 0.15, 0, zt)
    for z in (0.0, 2.6, zt - 0.08):
        B.fbox(K + "mull", F, a, b, -d, -d + 0.15, z, z + 0.08)
    # doors: dark frame pairs and push bars
    c = (a + b) / 2
    for s0 in (c - 1.9, c - 0.95, c + 0.05, c + 1.0):
        B.fbox(K + "frame", F, s0, s0 + 0.9, -d, -d + 0.05, 0, 0.12)
        B.fbox(K + "rail", F, s0 + 0.1, s0 + 0.8, -d, -d + 0.1, 1.0, 1.04)
    # projecting canopy
    B.fbox(K + "panel", F, a - 0.6, b + 0.6, 0.0, 2.4, zt + 0.1, zt + 0.45)
    B.fbox(K + "frame", F, a - 0.6, b + 0.6, 2.3, 2.4, zt + 0.0, zt + 0.5)


def build(B, r, P, He, Ht):
    P = _ccw([list(p) for p in P])
    n = len(P)
    W = K + "brick"; S = K + "stone"
    nf = 5; zg = 4.8; fh = (He - 1.2 - zg) / (nf - 1)
    floors = [0.0] + [zg + i * fh for i in range(nf - 1)]
    zw = He - 1.2                                                    # top of facade / roof deck level
    zpar = He
    rnd = random.Random(3281)
    segs = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        segs.append((F, L))
    longest = max(range(len(segs)), key=lambda i: segs[i][1])
    second = sorted(range(len(segs)), key=lambda i: -segs[i][1])[2]
    for si, (F, L) in enumerate(segs):
        # base: cast-stone water table
        B.fbox(S, F, 0, L, 0.0, 0.06, 0.0, 1.0)
        if L < 4.0:
            B.poly(W, [F.p(0, 0, 1.0), F.p(L, 0, 1.0), F.p(L, 0, zw), F.p(0, 0, zw)])
        else:
            nb = max(1, int(round(L / 3.4))); bw = L / nb
            ww = min(2.4, bw * 0.58)
            ents = set()
            if si in (longest, second) and nb >= 5:
                ents = {nb // 2 - 1, nb // 2, nb // 2 + 1}
            cols = []
            x = 0.0
            for k in range(nb):
                c = (k + 0.5) * bw; cols.append((c - ww / 2, c + ww / 2))
            # piers between window columns, full height
            ent_span = None
            if ents:
                ent_span = (cols[min(ents)][0], cols[max(ents)][1])
            edges = [0.0] + [v for ab in cols for v in ab] + [L]
            for j in range(0, len(edges), 2):
                s0, s1 = edges[j], edges[j + 1]
                zp0 = 1.0
                if ent_span and s0 >= ent_span[0] - 1e-6 and s1 <= ent_span[1] + 1e-6: zp0 = floors[1] - 0.6
                if s1 - s0 > 1e-3:
                    B.poly(W, [F.p(s0, 0, zp0), F.p(s1, 0, zp0), F.p(s1, 0, zw), F.p(s0, 0, zw)])
            for k, (a, b) in enumerate(cols):
                zcur = 1.0
                for fi, fz in enumerate(floors):
                    top = floors[fi + 1] if fi + 1 < len(floors) else zw
                    if fi == 0 and k in ents:
                        zcur = floors[1] - 0.6
                        continue
                    zb = fz + (1.1 if fi == 0 else 0.95); zt = top - 0.75
                    if fi == 0: zb = max(zb, 1.25)
                    B.poly(W, [F.p(a, 0, zcur), F.p(b, 0, zcur), F.p(b, 0, zb), F.p(a, 0, zb)])
                    _window(B, F, a, b, zb, zt)
                    zcur = zt
                if k in ents:
                    pass
                B.poly(W, [F.p(a, 0, zcur), F.p(b, 0, zcur), F.p(b, 0, zw), F.p(a, 0, zw)])
            if ent_span:
                a, b = ent_span; zt = floors[1] - 0.6
                # fill the brick between the entrance columns at ground storey is replaced by storefront
                # (piers there remain: cover them with the recessed glass wall face)
                _storefront(B, F, a, b, zt)
        # belt courses at floor lines, top band, parapet with coping
        for fz in floors[1:]:
            B.fbox(S, F, 0, L, 0.0, 0.08, fz - 0.05, fz + 0.25)
        B.fbox(S, F, 0, L, 0.0, 0.12, zw - 0.45, zw)
        B.fbox(W, F, 0, L, -0.35, 0.0, zw, zpar - 0.1)
        B.fbox(S, F, 0, L, -0.42, 0.06, zpar - 0.1, zpar + 0.02)
    # roof deck
    sc_site.cap(B, "c_roofflat", P, [], zw)
    # rooftop: air handlers, bulkheads, ducts, railings — placed at interior points
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    def inside(x, y):
        c = False
        for i in range(n):
            (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
        return c
    def clear(x, y, h):
        return all(inside(x + dx, y + dy) for dx in (-h, 0, h) for dy in (-h, 0, h))
    M = K + "mech"; placed = 0; tries = 0
    while placed < 14 and tries < 400:
        tries += 1
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        w = rnd.uniform(3, 8); dpt = rnd.uniform(2.5, 5)
        if not clear(x, y, max(w, dpt) / 2 + 4): continue
        h = rnd.uniform(1.6, 3.2)
        B.box(M, x - w / 2, x + w / 2, y - dpt / 2, y + dpt / 2, zw, zw + h)
        B.box(K + "mull", x - w / 2 - 0.1, x + w / 2 + 0.1, y - dpt / 2 - 0.1, y + dpt / 2 + 0.1, zw, zw + 0.25)
        for f in range(int(w / 1.4)):                                # fan shrouds
            B.cyl(M, x - w / 2 + 0.7 + f * 1.4, y, 0.55, zw + h, zw + h + 0.35, seg=16)
        if placed % 3 == 0:                                          # duct run
            B.box(M, x + w / 2, x + w / 2 + 5.0, y - 0.4, y + 0.4, zw + 0.4, zw + 1.2)
        placed += 1
    # stair / elevator bulkheads in brick
    pl = 0; tries = 0
    while pl < 3 and tries < 300:
        tries += 1
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if not clear(x, y, 6): continue
        B.box(W, x - 3, x + 3, y - 2.5, y + 2.5, zw, Ht + 2.5)
        B.box(S, x - 3.15, x + 3.15, y - 2.65, y + 2.65, Ht + 2.5, Ht + 2.75)
        B.box(K + "frame", x - 0.5, x + 0.5, y - 2.56, y - 2.5, zw, zw + 2.2)
        pl += 1
    # rooftop guard rail along a few long edges, set back from the parapet
    for F, L in segs:
        if L < 15: continue
        for k in range(int(L / 2.0) + 1):
            s = min(k * 2.0, L)
            B.fbox(K + "rail", F, s - 0.03, s + 0.03, -2.0, -1.94, zw, zw + 1.1)
        B.fbox(K + "rail", F, 0, L, -2.0, -1.94, zw + 1.05, zw + 1.1)
        B.fbox(K + "rail", F, 0, L, -2.0, -1.94, zw + 0.55, zw + 0.59)
