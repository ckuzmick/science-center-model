"""457-13: Neo-Georgian river-house residential hall south of Mt Auburn St (Harvard house, c.1930, Coolidge Shepley style).
Five storeys of Harvard red brick on a granite water table, limestone belt course over the ground floor,
recessed 6/6 double-hung sash windows with white frames, muntins, stone sills and splayed jack-arch lintels with keystones,
pedimented entrances with fanlights and granite steps, white modillioned wooden cornice, slate hip roof with
copper-roofed dormers and paired brick chimneys."""
from sc_lib import *
import math, random
import sc_site

PFX = "b457_13_"


def materials(M):
    M.update({
        PFX + "muntin": mat_paint("B457_13_Muntin", (0.74, 0.73, 0.69), rough=0.4, dirt=0.12),
        PFX + "trim": mat_paint("B457_13_Trim", (0.70, 0.69, 0.64), rough=0.45, dirt=0.18),
        PFX + "modil": mat_paint("B457_13_Modillion", (0.68, 0.67, 0.62), rough=0.5, dirt=0.2),
        PFX + "door": mat_paint("B457_13_Door", (0.05, 0.08, 0.05), rough=0.3, dirt=0.08),
    })


def build(B, r, P, He, Ht):
    rnd = random.Random(45713)
    P = [tuple(p) for p in P]
    a2 = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))
    if a2 < 0: P = P[::-1]                                              # CCW: outward normal right of tangent
    wall = "c_brick1"; stone = "c_lime"; mu = PFX + "muntin"; tr = PFX + "trim"
    n = len(P)
    fg, fh = 4.0, 3.65                                                  # ground floor, upper floors
    floors = [0.0]
    while floors[-1] + (fg if len(floors) == 1 else fh) < He - 2.0:
        floors.append(floors[-1] + (fg if len(floors) == 1 else fh))
    zc = He - 1.0                                                       # cornice base (frieze band above)
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    lengths = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    door_edges = set(sorted(range(n), key=lambda i: -lengths[i])[:2])

    def window(F, a, b, zb, zt):
        d = 0.24
        for s_ in (a, b):
            B.poly(wall, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)][::-1 if s_ == b else 1])
        B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
        B.poly(stone, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        t = 0.08
        B.fbox(tr, F, a, b, -d - 0.01, -d + 0.07, zb, zb + t); B.fbox(tr, F, a, b, -d - 0.01, -d + 0.07, zt - t, zt)
        B.fbox(tr, F, a, a + t, -d - 0.01, -d + 0.07, zb, zt); B.fbox(tr, F, b - t, b, -d - 0.01, -d + 0.07, zb, zt)
        zm = (zb + zt) / 2
        B.fbox(tr, F, a, b, -d - 0.01, -d + 0.06, zm - 0.04, zm + 0.04)                # meeting rail
        for k in (1, 2):                                                               # 6/6 muntins
            s_ = a + (b - a) * k / 3
            B.fbox(mu, F, s_ - 0.016, s_ + 0.016, -d, -d + 0.04, zb, zt)
        for zz in ((zb + zm) / 2, (zm + zt) / 2):
            B.fbox(mu, F, a, b, -d, -d + 0.04, zz - 0.016, zz + 0.016)
        B.fbox(stone, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.1, zb)                   # sill
        B.hexa(stone, [F.p(a - 0.18, 0.0, zt), F.p(b + 0.18, 0.0, zt), F.p(b + 0.18, 0.03, zt), F.p(a - 0.18, 0.03, zt),
                       F.p(a - 0.32, 0.0, zt + 0.36), F.p(b + 0.32, 0.0, zt + 0.36), F.p(b + 0.32, 0.03, zt + 0.36), F.p(a - 0.32, 0.03, zt + 0.36)])
        c = (a + b) / 2
        B.fbox(stone, F, c - 0.13, c + 0.13, 0.0, 0.07, zt - 0.03, zt + 0.42)          # keystone

    def entrance(F, c):
        dw = 1.5; zt = 2.85
        B.poly("c_glass", [F.p(c - dw / 2, -0.3, zt), F.p(c + dw / 2, -0.3, zt), F.p(c + dw / 2, -0.3, zt + 0.7), F.p(c - dw / 2, -0.3, zt + 0.7)])
        B.fbox(PFX + "door", F, c - dw / 2, c + dw / 2, -0.32, -0.26, 0.45, zt)
        for k in range(4):                                                             # door panels
            s0 = c - dw / 2 + 0.1 + (dw - 0.2) * (k % 2) / 2
            z0 = 0.7 + (k // 2) * 1.05
            B.fbox(PFX + "door", F, s0 + 0.05, s0 + (dw - 0.2) / 2 - 0.05, -0.26, -0.23, z0, z0 + 0.9)
        for s_ in (c - dw / 2, c + dw / 2):
            B.poly(stone, [F.p(s_, 0, 0.45), F.p(s_, -0.3, 0.45), F.p(s_, -0.3, zt + 0.7), F.p(s_, 0, zt + 0.7)][::-1 if s_ > c else 1])
        B.poly(stone, [F.p(c - dw / 2, 0, zt + 0.7), F.p(c + dw / 2, 0, zt + 0.7), F.p(c + dw / 2, -0.3, zt + 0.7), F.p(c - dw / 2, -0.3, zt + 0.7)])
        for sg in (-1, 1):                                                             # pilasters
            s0 = c + sg * (dw / 2 + 0.1)
            B.fbox(stone, F, min(s0, s0 + sg * 0.4), max(s0, s0 + sg * 0.4), 0.0, 0.16, 0.45, zt + 0.9)
            B.fbox(stone, F, min(s0, s0 + sg * 0.4) - 0.05, max(s0, s0 + sg * 0.4) + 0.05, 0.0, 0.22, 0.45, 0.75)
        e = dw / 2 + 0.65
        B.fbox(stone, F, c - e, c + e, 0.0, 0.3, zt + 0.9, zt + 1.25)                   # entablature
        B.hexa(stone, [F.p(c - e - 0.1, 0.0, zt + 1.25), F.p(c + e + 0.1, 0.0, zt + 1.25), F.p(c + e + 0.1, 0.36, zt + 1.25), F.p(c - e - 0.1, 0.36, zt + 1.25),
                       F.p(c - 0.05, 0.0, zt + 2.0), F.p(c + 0.05, 0.0, zt + 2.0), F.p(c + 0.05, 0.36, zt + 2.0), F.p(c - 0.05, 0.36, zt + 2.0)])
        for k in range(3):
            B.fbox("g_curb", F, c - e, c + e, 0.0, 0.4 * (3 - k), 0.15 * k, 0.15 * (k + 1))

    for i in range(n):
        A, Bp = P[i], P[(i + 1) % n]
        F, L = Frame.between(A, Bp)
        if L < 0.05: continue
        bay = 2.85; ww = 1.1
        nb = int((L - 0.8) // bay) if L > 3.4 else 0
        rows = []
        for k, z in enumerate(floors):
            h = fg if k == 0 else fh
            zb = z + (1.0 if k == 0 else 0.9); zt = zb + (2.15 if k == 0 else 1.95)
            if zt < zc - 0.5: rows.append((zb, zt))
        if nb < 1 or not rows:
            B.poly(wall, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, zc), F.p(0, 0, zc)])
        else:
            margin = (L - nb * bay) / 2
            door = nb // 2 if (i in door_edges and nb >= 3) else None
            cols = [(margin + j * bay + (bay - ww) / 2, margin + j * bay + (bay + ww) / 2, j) for j in range(nb)]
            zs = [0.0]
            for zb, zt in rows: zs += [zb, zt]
            zs.append(zc)
            for j in range(0, len(zs) - 1, 2):
                B.poly(wall, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
            for ri, (zb, zt) in enumerate(rows):
                cur = 0.0
                for (a, b, j) in cols:
                    if ri == 0 and j == door:
                        continue
                    if a > cur: B.poly(wall, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                    window(F, a, b, zb, zt); cur = b
                if L > cur: B.poly(wall, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
            if door is not None:
                c = margin + door * bay + bay / 2
                # cut: door void spans zb..zt of row 0 within the solid strip; add a recessed door opening in front
                entrance(F, c)
        # water table, belt course, frieze, cornice
        B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.08, 0.0, 0.75)
        B.fbox(stone, F, -0.04, L + 0.04, 0.0, 0.07, fg - 0.2, fg + 0.1)
        B.fbox(wall, F, 0.0, L, -0.01, 0.0, zc, He) if False else B.poly(wall, [F.p(0, 0, zc), F.p(L, 0, zc), F.p(L, 0, He), F.p(0, 0, He)])
        B.fbox(tr, F, -0.05, L + 0.05, 0.0, 0.12, zc - 0.15, zc + 0.35)                  # architrave
        B.fbox(tr, F, -0.15, L + 0.15, 0.0, 0.25, He - 0.35, He - 0.15)                 # bed moulding
        B.fbox(tr, F, -0.45, L + 0.45, 0.0, 0.6, He - 0.15, He + 0.12)                 # corona
        B.fbox(tr, F, -0.5, L + 0.5, 0.0, 0.66, He + 0.12, He + 0.22)                  # cymatium
        m = int(L // 0.6)
        for k in range(m):
            s_ = (k + 0.5) * L / m
            B.fbox(PFX + "modil", F, s_ - 0.06, s_ + 0.06, 0.25, 0.55, He - 0.33, He - 0.15)

    # ---- roof: slate hip with dormers, chimneys
    S = sc_site.simplify(P, tol=1.5)
    if sum(S[k - 1][0] * S[k][1] - S[k][0] * S[k - 1][1] for k in range(len(S))) < 0: S = S[::-1]
    zr = He + 0.22
    t = 2.6; rise = min(Ht - zr, t * math.tan(math.radians(38.0)))
    m_ = len(S); I = []
    for k in range(m_):                                                 # mitred inward offset of the eave line
        p0, p1, p2 = S[k - 1], S[k], S[(k + 1) % m_]
        d1 = (p1[0] - p0[0], p1[1] - p0[1]); l1 = math.hypot(*d1); d1 = (d1[0] / l1, d1[1] / l1)
        d2 = (p2[0] - p1[0], p2[1] - p1[1]); l2 = math.hypot(*d2); d2 = (d2[0] / l2, d2[1] / l2)
        n1 = (-d1[1], d1[0]); n2 = (-d2[1], d2[0])                      # inward (left) normals for CCW
        bx, by = n1[0] + n2[0], n1[1] + n2[1]; bl = math.hypot(bx, by) or 1.0
        bx, by = bx / bl, by / bl; c = max(0.35, bx * n2[0] + by * n2[1])
        I.append((p1[0] + bx * t / c, p1[1] + by * t / c))
    for k in range(m_):
        a, b = S[k], S[(k + 1) % m_]; ia, ib = I[k], I[(k + 1) % m_]
        B.poly("c_slate", [(a[0], a[1], zr), (b[0], b[1], zr), (ib[0], ib[1], zr + rise), (ia[0], ia[1], zr + rise)])
        B.pipe("c_copper", (ia[0], ia[1], zr + rise + 0.03), (ib[0], ib[1], zr + rise + 0.03), 0.06, seg=6)
    B.poly("c_slate", [(p[0], p[1], zr + rise - 0.02) for p in S])                  # deck (hidden at edges by the slopes)
    for k in range(len(S)):
        F, L = Frame.between(S[k], S[(k + 1) % len(S)])
        if L > 9: sc_site.dormers(B, F, L, zr, t, wall, "brick", rnd, pitch=38.0)
    S2 = sorted(range(len(S)), key=lambda k: -math.hypot(S[(k + 1) % len(S)][0] - S[k][0], S[(k + 1) % len(S)][1] - S[k][1]))[:3]
    for k in S2:
        F, L = Frame.between(S[k], S[(k + 1) % len(S)])
        for f in (0.25, 0.75):
            x, y, _ = F.p(L * f, -min(t, 3.0) * 0.9, 0)
            ang = math.atan2(F.t[1], F.t[0])
            sc_site.chimney(B, x, y, He, Ht + 1.4, wall, ang)
