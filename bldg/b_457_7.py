"""457-7: Neo-Georgian Harvard river-house residential wing (1930s, Shepley Bulfinch style), south of Mt Auburn St.
Red Flemish-bond brick, granite water table, limestone belt course over the ground floor, 6/6 double-hung sash in
deep reveals with limestone sills and splayed brick jack-arches with keystones, arched ground-floor entry doors with
fanlights, modillioned white wood cornice, steep slate hipped roof with copper-capped dormers and brick chimneys."""
from sc_lib import *
import math, random
import sc_site

PFX = "b457_7_"


def materials(M):
    M.update({
        PFX + "muntin": mat_paint("B457_7_Muntin_White", (0.74, 0.73, 0.69), rough=0.4, dirt=0.12),
        PFX + "modil": mat_paint("B457_7_Modillion", (0.70, 0.69, 0.64), rough=0.5, dirt=0.2),
        PFX + "door": mat_paint("B457_7_Door_Black", (0.025, 0.03, 0.03), rough=0.3, dirt=0.08),
        PFX + "arch": mat_paint("B457_7_JackArch", (0.30, 0.11, 0.07), rough=0.8, dirt=0.25),
    })


def build(B, r, P, He, Ht):
    rnd = random.Random(4577)
    wall = "c_brick1"; stone = "c_lime"; mu = PFX + "muntin"
    n = len(P)
    if sc_site.area(P) < 0: P = P[::-1]
    G = 4.0; FH = 3.0                      # ground floor height, upper floor height
    floors = [0.0] + [G + FH * k for k in range(int((He - G - 0.6) // FH) + 1)]
    floors = [z for z in floors if z + 2.2 < He]

    def wall_face(F, L, z0, z1, voids):
        cuts = sorted(set([0.0, L] + [v[0] for v in voids] + [v[1] for v in voids]))
        for s0, s1 in zip(cuts[:-1], cuts[1:]):
            if s1 - s0 < 1e-4: continue
            hit = [v for v in voids if v[0] <= s0 + 1e-4 and v[1] >= s1 - 1e-4]
            spans = [(z0, z1)]
            for v in hit:
                new = []
                for (za, zb) in spans:
                    if v[3] <= za or v[2] >= zb: new.append((za, zb)); continue
                    if v[2] > za: new.append((za, v[2]))
                    if v[3] < zb: new.append((v[3], zb))
                spans = new
            for za, zb in spans:
                if zb - za > 1e-4:
                    B.poly(wall, [F.p(s0, 0, za), F.p(s1, 0, za), F.p(s1, 0, zb), F.p(s0, 0, zb)])

    def window(F, a, b, zb, zt):
        d = 0.28
        for s_ in (a, b):
            B.poly(wall, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)][:: (1 if s_ == a else -1)])
        B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
        B.poly(stone, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        t = 0.07; f0, f1 = -d - 0.01, -d + 0.06
        B.fbox("c_trim", F, a, b, f0, f1, zb, zb + 0.1); B.fbox("c_trim", F, a, b, f0, f1, zt - t, zt)
        B.fbox("c_trim", F, a, a + t, f0, f1, zb, zt); B.fbox("c_trim", F, b - t, b, f0, f1, zb, zt)
        zm = (zb + zt) / 2
        B.fbox("c_trim", F, a, b, f0, f1 + 0.03, zm - 0.035, zm + 0.035)          # meeting rail
        for k in (1, 2):                                                       # 6/6 muntins
            s = a + (b - a) * k / 3
            B.fbox(mu, F, s - 0.016, s + 0.016, -d + 0.01, -d + 0.05, zb, zt)
        for z in ((zb + 0.1 + zm - 0.035) / 2, (zm + 0.035 + zt - t) / 2):
            B.fbox(mu, F, a, b, -d + 0.01, -d + 0.05, z - 0.016, z + 0.016)
        B.fbox(stone, F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.12, zb)        # sill
        # splayed jack arch + keystone
        c = (a + b) / 2; h = 0.36; sp = 0.14
        B.hexa(PFX + "arch", [F.p(a, 0.0, zt), F.p(b, 0.0, zt), F.p(b, 0.03, zt), F.p(a, 0.03, zt),
                              F.p(a - sp, 0.0, zt + h), F.p(b + sp, 0.0, zt + h), F.p(b + sp, 0.03, zt + h), F.p(a - sp, 0.03, zt + h)])
        B.fbox(stone, F, c - 0.11, c + 0.11, 0.0, 0.06, zt - 0.03, zt + h + 0.04)

    def door(F, c):
        dw = 1.5; a, b = c - dw / 2, c + dw / 2; zb = 0.45; zs = 2.75; rad = dw / 2; d = 0.35; N = 10
        arc = lambda dd, rr: [F.p(c - rr * math.cos(math.pi * i / N), dd, zs + rr * math.sin(math.pi * i / N)) for i in range(N + 1)]
        A0, A1 = arc(0.0, rad), arc(-d, rad)
        for s_ in (a, b):
            B.poly(stone, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zs), F.p(s_, 0, zs)][:: (1 if s_ == a else -1)])
        for i in range(N): B.poly(stone, [A0[i], A1[i], A1[i + 1], A0[i + 1]])
        B.poly("c_glass", A1[::-1])
        B.fbox(PFX + "door", F, a, b, -d - 0.02, -d + 0.05, zb, zs)
        for hs in ((a + 0.1, c - 0.04), (c + 0.04, b - 0.1)):
            for za, zz in ((zb + 0.2, zb + 1.0), (zb + 1.15, zs - 0.12)):
                B.fbox(PFX + "door", F, hs[0], hs[1], -d + 0.05, -d + 0.08, za, zz)
        B.fbox("c_trim", F, a, b, -d, -d + 0.08, zs - 0.05, zs + 0.05)
        for k in (2, 4, 6, 8):
            ang = math.pi * k / N
            B.beam(mu, F.p(c, -d + 0.03, zs), F.p(c - (rad - 0.04) * math.cos(ang), -d + 0.03, zs + (rad - 0.04) * math.sin(ang)), w=0.03, h=0.035, up=tuple(F.n) + (0,))
        # stone arch surround (voussoirs) + keystone
        Nv = 9
        for i in range(Nv):
            t0, t1 = math.pi * i / Nv + 0.01, math.pi * (i + 1) / Nv - 0.01
            pts = [F.p(c - rr * math.cos(tt), dd, zs + rr * math.sin(tt)) for dd in (0.0, 0.06) for rr, tt in ((rad, t0), (rad, t1), (rad + 0.38, t1), (rad + 0.38, t0))]
            B.hexa(stone, pts)
        B.fbox(stone, F, c - 0.15, c + 0.15, 0.0, 0.1, zs + rad - 0.05, zs + rad + 0.5)
        for s_ in (a - 0.32, b): B.fbox(stone, F, s_, s_ + 0.32, 0.0, 0.07, zb, zs)
        for k in range(3): B.fbox("g_curb", F, a - 0.5, b + 0.5, 0.0, 0.33 * (3 - k) + 0.1, 0.15 * k, 0.15 * (k + 1))
        # lantern
        B.cyl("c_copper", *F.p(c, 0.9, 0)[:2], 0.12, zs + rad + 0.55, zs + rad + 0.95, seg=8)

    def cornice(F, L):
        z = He
        for dd, za, zb in ((0.08, z - 0.55, z - 0.3), (0.16, z - 0.3, z - 0.22), (0.55, z - 0.22, z - 0.08), (0.65, z - 0.08, z + 0.02)):
            B.fbox("c_trim", F, -dd, L + dd, 0.0, dd, za, zb)
        s = 0.3
        while s < L - 0.25:
            B.fbox(PFX + "modil", F, s - 0.06, s + 0.06, 0.16, 0.5, z - 0.3, z - 0.22)
            s += 0.45

    # ---------------------------------------------------------------- walls
    edges = []
    entr_done = 0
    for i in range(n):
        A, Bp = P[i], P[(i + 1) % n]
        F, L = Frame.between(A, Bp)
        edges.append((F, L))
        if L < 2.2:
            B.poly(wall, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
            B.fbox("g_curb", F, 0, L, 0.0, 0.07, 0.0, 0.6)
            B.fbox(stone, F, 0, L, 0.0, 0.07, G - 0.15, G + 0.1)
            B.fbox("c_trim", F, 0, L, 0.0, 0.3, He - 0.4, He + 0.02)
            continue
        bay = 2.7; nb = max(1, int(L // bay)); m = (L - nb * bay) / 2
        dbay = nb // 2 if (L > 9 and entr_done < 4 and nb >= 3) else None
        if dbay is not None: entr_done += 1
        voids = []; wins = []
        for j in range(nb):
            c = m + (j + 0.5) * bay; ww = 1.05
            for fi, z in enumerate(floors):
                if fi == 0 and j == dbay:
                    voids.append((c - 0.75, c + 0.75, 0.45, 2.75 + 0.75)); continue
                zb = z + (1.0 if fi == 0 else 0.8); zt = zb + (2.1 if fi == 0 else 1.75)
                if zt > He - 0.7: continue
                voids.append((c - ww / 2, c + ww / 2, zb, zt)); wins.append((c - ww / 2, c + ww / 2, zb, zt))
        wall_face(F, L, 0.0, He, voids)
        for v in wins: window(F, *v)
        if dbay is not None:
            c = m + (dbay + 0.5) * bay; door(F, c)
            B.fbox(stone, F, -0.03, c - 1.1, 0.0, 0.07, G - 0.15, G + 0.1); B.fbox(stone, F, c + 1.1, L + 0.03, 0.0, 0.07, G - 0.15, G + 0.1)
        else:
            B.fbox(stone, F, -0.03, L + 0.03, 0.0, 0.07, G - 0.15, G + 0.1)            # belt course
        B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.08, 0.0, 0.6)                     # water table
        cornice(F, L)

    # ---------------------------------------------------------------- slate hipped roof, dormers, chimneys
    B.prism("c_trim", [tuple(p) for p in P], He - 0.02, He + 0.03, top=True)        # eave closing plate
    rise = Ht - He - 0.3; pitch = 58.0
    t = 1.5; tn = rise / t; z0 = He + 0.03; z1 = z0 + rise
    Q = []                                                                  # mitred inward offset of the eave line
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1 = (b[0] - a[0], b[1] - a[1]); l1 = math.hypot(*e1); e2 = (c[0] - b[0], c[1] - b[1]); l2 = math.hypot(*e2)
        n1 = (-e1[1] / l1, e1[0] / l1); n2 = (-e2[1] / l2, e2[0] / l2)       # inward normals (CCW)
        mx, my = n1[0] + n2[0], n1[1] + n2[1]; ml = math.hypot(mx, my) or 1.0
        mx, my = mx / ml, my / ml; cosh = max(0.35, mx * n1[0] + my * n1[1])
        Q.append((b[0] + mx * t / cosh, b[1] + my * t / cosh))
    for i in range(n):
        j = (i + 1) % n
        B.poly("c_slate", [(P[i][0], P[i][1], z0), (P[j][0], P[j][1], z0), (Q[j][0], Q[j][1], z1), (Q[i][0], Q[i][1], z1)])
    sc_site.cap(B, "c_slate", Q, [], z1)
    for i in range(n):                                                      # copper ridge/curb roll at the break
        B.pipe("c_copper", (*Q[i], z1 + 0.03), (*Q[(i + 1) % n], z1 + 0.03), 0.06, seg=6)
    for F, L in edges:
        if L < 8 or t < 1.2: continue
        nd = int((L - 2) // 5.4)
        for k in range(nd):
            c = 1 + (L - 2) * (k + 0.5) / nd; w = 1.3; setb = 0.45
            zf = He + 0.03 + setb * tn; zt = min(zf + 1.5, He + rise - 0.25); q = min(t - 0.05, (zt + 0.2 - He) / tn)
            if zt - zf < 0.9: continue
            B.fbox("c_trim", F, c - w / 2, c + w / 2, -q, -setb, He, zt)
            B.poly("c_glass", [F.p(c - w / 2 + 0.16, -setb + 0.02, zf + 0.2), F.p(c + w / 2 - 0.16, -setb + 0.02, zf + 0.2),
                               F.p(c + w / 2 - 0.16, -setb + 0.02, zt - 0.2), F.p(c - w / 2 + 0.16, -setb + 0.02, zt - 0.2)])
            B.fbox(mu, F, c - 0.02, c + 0.02, -setb, -setb + 0.04, zf + 0.2, zt - 0.2)
            B.fbox(mu, F, c - w / 2 + 0.16, c + w / 2 - 0.16, -setb, -setb + 0.04, (zf + zt) / 2 - 0.02, (zf + zt) / 2 + 0.02)
            # copper gable-ish cap
            B.hexa("c_copper", [F.p(c - w / 2 - 0.12, -setb + 0.2, zt), F.p(c + w / 2 + 0.12, -setb + 0.2, zt), F.p(c + w / 2 + 0.12, -q, zt + 0.2), F.p(c - w / 2 - 0.12, -q, zt + 0.2),
                                F.p(c - w / 2 - 0.12, -setb + 0.2, zt + 0.1), F.p(c + w / 2 + 0.12, -setb + 0.2, zt + 0.1), F.p(c + w / 2 + 0.12, -q, zt + 0.3), F.p(c - w / 2 - 0.12, -q, zt + 0.3)])
    # chimneys on the longest walls, set inside the roof slope
    longest = sorted(range(n), key=lambda i: -edges[i][1])[:4]
    for i in longest:
        F, L = edges[i]
        x, y, _ = F.p(L * 0.5, -max(0.9, t * 0.6), 0)
        sc_site.chimney(B, x, y, He, Ht + 1.4, wall, ang=math.atan2(F.n[1], F.n[0]) + math.pi / 2)
