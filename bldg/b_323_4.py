"""323-4: long Georgian-Revival red-brick academic hall on the east side of Harvard Yard / Quincy St (Emerson-Hall type).
Four storeys of Flemish-bond brick; the long east front is articulated by shallow brick pilasters (the GIS bumps) with
limestone bases/caps; deep-reveal 6-over-6 double-hung sash with stone sills and splayed keystone lintels; granite
water table, limestone belt course over the ground floor, modillioned limestone cornice, low slate hip roof with
copper-capped dormers and brick chimneys; pedimented entrance with granite steps on the longest walls."""
from sc_lib import *
import math, random
import sc_site

K = "b323_4_"
NF = 4


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.34, 0.13, 0.08), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.62, 0.58, 0.52))
    M[K + "granite"] = mat_concrete(K + "granite", (0.42, 0.41, 0.40), rough=0.75, stain=0.25, speck=0.3)
    M[K + "sash"] = mat_paint(K + "sash", (0.72, 0.71, 0.67), rough=0.4, dirt=0.15)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.72, 0.71, 0.67), rough=0.4, dirt=0.1)
    M[K + "modillion"] = mat_paint(K + "modillion", (0.66, 0.64, 0.59), rough=0.6, dirt=0.25)
    M[K + "door"] = mat_paint(K + "door", (0.03, 0.05, 0.035), rough=0.3, dirt=0.05)
    M[K + "roof"] = M.get("c_slate") or mat_paint(K + "roof", (0.11, 0.11, 0.12))
    M[K + "copper"] = M.get("c_copper") or mat_paint(K + "copper", (0.13, 0.26, 0.2))


def _window(B, F, a, b, zb, zt, W, key=True):
    d = 0.32
    S = K + "stone"
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(S, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; m = K + "sash"
    B.fbox(m, F, a, b, -d, -d + 0.09, zb, zb + t); B.fbox(m, F, a, b, -d, -d + 0.09, zt - t, zt)
    B.fbox(m, F, a, a + t, -d, -d + 0.09, zb, zt); B.fbox(m, F, b - t, b, -d, -d + 0.09, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(m, F, a, b, -d + 0.02, -d + 0.08, zm - 0.04, zm + 0.04)               # meeting rail
    mu = K + "muntin"
    for k in (1, 2):                                                           # 6-over-6 muntins
        s_ = a + (b - a) * k / 3
        B.fbox(mu, F, s_ - 0.015, s_ + 0.015, -d + 0.02, -d + 0.05, zb, zt)
    for z_ in ((zb + zm) / 2, (zm + zt) / 2):
        B.fbox(mu, F, a, b, -d + 0.02, -d + 0.05, z_ - 0.015, z_ + 0.015)
    B.fbox(S, F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.12, zb)                   # projecting sill
    # splayed flat-arch lintel with keystone
    B.poly(S, [F.p(a - 0.18, 0.03, zt), F.p(b + 0.18, 0.03, zt), F.p(b + 0.3, 0.03, zt + 0.38), F.p(a - 0.3, 0.03, zt + 0.38)])
    B.fbox(S, F, a - 0.18, b + 0.18, 0.0, 0.03, zt, zt + 0.38)
    if key:
        c = (a + b) / 2
        B.poly(S, [F.p(c - 0.12, 0.08, zt - 0.05), F.p(c + 0.12, 0.08, zt - 0.05), F.p(c + 0.17, 0.08, zt + 0.42), F.p(c - 0.17, 0.08, zt + 0.42)])
        B.fbox(S, F, c - 0.12, c + 0.12, 0.0, 0.08, zt - 0.05, zt + 0.42)


def _entry(B, F, c, W):
    S = K + "stone"; dw = 1.7; zt = 3.0
    B.fbox(K + "door", F, c - dw / 2, c - 0.02, -0.25, -0.19, 0.0, zt)
    B.fbox(K + "door", F, c + 0.02, c + dw / 2, -0.25, -0.19, 0.0, zt)
    for k in range(3):                                                         # door panels
        for s0 in (c - dw / 2 + 0.12, c + 0.14):
            B.fbox(K + "muntin", F, s0, s0 + dw / 2 - 0.26, -0.19, -0.16, 0.3 + k * 0.9, 0.95 + k * 0.9)
    for s_ in (c - dw / 2, c + dw / 2):
        B.poly(W, [F.p(s_, 0, 0), F.p(s_, -0.25, 0), F.p(s_, -0.25, zt + 0.8), F.p(s_, 0, zt + 0.8)])
    B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.24, -0.2, zt, zt + 0.8)          # transom light
    B.fbox(K + "muntin", F, c - dw / 2, c + dw / 2, -0.2, -0.16, zt, zt + 0.08)
    B.poly(W, [F.p(c - dw / 2, 0, zt + 0.8), F.p(c + dw / 2, 0, zt + 0.8), F.p(c + dw / 2, -0.25, zt + 0.8), F.p(c - dw / 2, -0.25, zt + 0.8)])
    # pilasters + entablature + pediment
    for s0 in (c - dw / 2 - 0.55, c + dw / 2 + 0.1):
        B.fbox(S, F, s0, s0 + 0.45, 0.0, 0.22, 0.6, zt + 0.8)
        B.fbox(S, F, s0 - 0.05, s0 + 0.5, 0.0, 0.27, 0.6, 0.9)
        B.fbox(S, F, s0 - 0.05, s0 + 0.5, 0.0, 0.27, zt + 0.65, zt + 0.8)
    a, b = c - dw / 2 - 0.75, c + dw / 2 + 0.75
    B.fbox(S, F, a, b, 0.0, 0.35, zt + 0.8, zt + 1.35)
    h = 0.9; z0 = zt + 1.35
    B.hexa(S, [F.p(a, 0.0, z0), F.p(b, 0.0, z0), F.p(b, 0.4, z0), F.p(a, 0.4, z0),
               F.p(c - 0.01, 0.0, z0 + h), F.p(c + 0.01, 0.0, z0 + h), F.p(c + 0.01, 0.4, z0 + h), F.p(c - 0.01, 0.4, z0 + h)])
    for k in range(4):                                                         # granite steps
        B.fbox(K + "granite", F, a - 0.3 + 0.0, b + 0.3, 0.0, 0.35 * (4 - k), 0.15 * k, 0.15 * (k + 1))


def _wall(B, F, L, He, W, rows, door):
    S = K + "stone"
    bay = 3.0; ww = 1.15
    n = int((L - 0.6) // bay) if L >= 2.6 else 0
    if n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        if L > 1.2:                                                            # pilaster-bump face: limestone cap
            B.fbox(S, F, -0.05, L + 0.05, 0.0, 0.1, He - 1.3, He - 1.05)
    else:
        margin = (L - n * bay) / 2
        dbay = n // 2 if door and n >= 3 else None
        cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
        zs = [0.0]
        for zb, zt in rows: zs += [zb, zt]
        zs.append(He)
        de = None
        if dbay is not None:
            c = margin + dbay * bay + bay / 2; de = (c - 0.85, c + 0.85, 3.8)
        for j in range(0, len(zs) - 1, 2):
            z0, z1 = zs[j], zs[j + 1]
            if z1 <= z0 + 1e-3: continue
            if de and z0 < de[2]:
                B.poly(W, [F.p(0, 0, z0), F.p(de[0], 0, z0), F.p(de[0], 0, z1), F.p(0, 0, z1)])
                B.poly(W, [F.p(de[1], 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(de[1], 0, z1)])
                if z1 > de[2]: B.poly(W, [F.p(de[0], 0, de[2]), F.p(de[1], 0, de[2]), F.p(de[1], 0, z1), F.p(de[0], 0, z1)])
            else:
                B.poly(W, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])
        for ri, (zb, zt) in enumerate(rows):
            cur = 0.0
            for a, b, i in cols:
                if i == dbay and zb < de[2]:
                    lo = max(zb, de[2])
                    B.poly(W, [F.p(cur, 0, zb), F.p(de[0], 0, zb), F.p(de[0], 0, zt), F.p(cur, 0, zt)])
                    if zt > lo: B.poly(W, [F.p(de[0], 0, lo), F.p(de[1], 0, lo), F.p(de[1], 0, zt), F.p(de[0], 0, zt)])
                    cur = de[1]; continue
                if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                _window(B, F, a, b, zb, zt, W, key=(ri > 0)); cur = b
            if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
        if de: _entry(B, F, (de[0] + de[1]) / 2, W)
    # water table, belt course over ground floor, frieze band
    B.fbox(K + "granite", F, -0.06, L + 0.06, 0.0, 0.09, 0.0, 0.75)
    B.fbox(S, F, -0.05, L + 0.05, 0.0, 0.08, 0.75, 0.85)
    zf = He / NF
    B.fbox(S, F, -0.05, L + 0.05, 0.0, 0.07, zf - 0.1, zf + 0.25)
    # cornice: architrave, frieze, modillion bed, corona with cymatium
    B.fbox(S, F, -0.03, L + 0.03, 0.0, 0.06, He - 1.0, He - 0.8)
    B.fbox(S, F, -0.08, L + 0.08, 0.0, 0.18, He - 0.45, He - 0.3)
    B.fbox(S, F, -0.3, L + 0.3, 0.0, 0.75, He - 0.3, He - 0.12)
    B.fbox(S, F, -0.35, L + 0.35, 0.0, 0.82, He - 0.12, He)
    if L > 1.0:
        nm = max(1, int(L / 0.6))
        for k in range(nm):
            s_ = (k + 0.5) * L / nm
            B.fbox(K + "modillion", F, s_ - 0.07, s_ + 0.07, 0.18, 0.65, He - 0.45, He - 0.3)


def _hip(B, P, z, rise, pitch):
    import bmesh
    per = sum(math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) for i in range(len(P)))
    t = min(3.2, 0.9 * abs(sc_site.area(P)) / per, rise / math.tan(math.radians(pitch)))
    h = t * math.tan(math.radians(pitch))
    bm = bmesh.new(); vs = [bm.verts.new((p[0], p[1], z)) for p in P]
    f = bm.faces.new(vs)
    bmesh.ops.inset_individual(bm, faces=[f], thickness=t, depth=0.0, use_even_offset=True)
    for v in bm.verts:
        if all(math.hypot(v.co.x - p[0], v.co.y - p[1]) > 1e-3 for p in P): v.co.z = z + h
    for face in bm.faces:
        B.poly(K + "roof", [tuple(v.co) for v in face.verts])
    bm.free(); return t


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("323-4")
    n = len(P)
    fh = He / NF
    rows = []
    for k in range(NF):
        zb = k * fh + (1.15 if k == 0 else 0.85); zt = zb + (fh - 1.6 if k == 0 else fh - 1.45)
        rows.append((zb, min(zt, He - 1.3)))
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    order = sorted(range(n), key=lambda i: -lens[i])
    doors = set(order[:3])
    sc_site.cap(B, K + "roof", P, [], He - 0.01)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, rows, i in doors)
    # low slate hip roof over a de-bumped outline (drop the shallow pilaster jogs)
    R = sc_site.simplify(P, tol=6.0)
    rise = max(1.5, Ht - He)
    t = _hip(B, R, He, rise, 32.0)
    tn = math.tan(math.radians(32.0))
    # dormers on long walls, copper-roofed
    for i in order[:4]:
        if lens[i] < 12: continue
        F, L = Frame.between(P[i], P[(i + 1) % n])
        nd = int((L - 6) // 6)
        for k in range(nd):
            c = 3 + (L - 6) * (k + 0.5) / nd; w = 1.5; setb = 1.0
            zf = He + setb * tn * 0.6; zt = zf + 1.5
            q = min(max(t, 1.6) - 0.2, (zt - He) / tn + 0.3)
            if q < setb + 0.4: continue
            B.fbox(W, F, c - w / 2, c + w / 2, -q, -setb, He, zt)
            B.poly("c_glass", [F.p(c - w / 2 + 0.2, -setb + 0.02, zf + 0.15), F.p(c + w / 2 - 0.2, -setb + 0.02, zf + 0.15),
                                F.p(c + w / 2 - 0.2, -setb + 0.02, zt - 0.25), F.p(c - w / 2 + 0.2, -setb + 0.02, zt - 0.25)])
            B.fbox(K + "sash", F, c - w / 2 + 0.12, c + w / 2 - 0.12, -setb, -setb + 0.06, zf + 0.08, zf + 0.15)
            B.fbox(K + "muntin", F, c - 0.02, c + 0.02, -setb, -setb + 0.05, zf + 0.15, zt - 0.25)
            B.fbox(K + "muntin", F, c - w / 2 + 0.2, c + w / 2 - 0.2, -setb, -setb + 0.05, (zf + zt) / 2 - 0.02, (zf + zt) / 2 + 0.02)
            B.hexa(K + "copper", [F.p(c - w / 2 - 0.15, -setb + 0.3, zt), F.p(c + w / 2 + 0.15, -setb + 0.3, zt), F.p(c + w / 2 + 0.15, -q, zt), F.p(c - w / 2 - 0.15, -q, zt),
                                  F.p(c - w / 2 - 0.15, -setb + 0.3, zt + 0.12), F.p(c + w / 2 + 0.15, -setb + 0.3, zt + 0.12), F.p(c - 0.01, -q, zt + 0.75), F.p(c + 0.01, -q, zt + 0.75)][:4] +
                   [F.p(c - w / 2 - 0.15, -setb + 0.3, zt + 0.12), F.p(c + w / 2 + 0.15, -setb + 0.3, zt + 0.12), F.p(c + w / 2 + 0.15, -q, zt + 0.12), F.p(c - w / 2 - 0.15, -q, zt + 0.12)])
    # chimneys near the ends of the longest wall, set inside the roof
    F0, L0 = Frame.between(P[order[0]], P[(order[0] + 1) % n])
    ang = math.atan2(F0.t[1], F0.t[0])
    for s_ in (0.15, 0.5, 0.85):
        x, y, _ = F0.p(L0 * s_, -max(2.5, t * 0.8), 0)
        if sc_site._pip(x, y, P):
            sc_site.chimney(B, x, y, He, He + t * tn + 1.5, W, ang)
