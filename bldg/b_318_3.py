"""318-3: Holden Chapel (1744), Harvard Yard north end.
Georgian red-brick chapel: steep slate gable roof, full stone pediments on both gable ends with Baroque
carved cartouche, round-arched 12/12 sash windows in gauged-brick arches with keystones, stone quoins,
granite water table, pedimented arched entrance with panelled double doors and granite steps."""
from sc_lib import *
import math

PFX = "b318_3_"


def materials(M):
    M.update({
        PFX + "muntin": mat_paint("B318_3_Muntin_White", (0.72, 0.71, 0.67), rough=0.4, dirt=0.12),
        PFX + "modil": mat_paint("B318_3_Modillion_Cream", (0.66, 0.63, 0.55), rough=0.5, dirt=0.2),
        PFX + "carve": mat_paint("B318_3_Carved_Stone", (0.58, 0.55, 0.48), rough=0.7, dirt=0.3),
        PFX + "door": mat_paint("B318_3_Door_Green", (0.03, 0.06, 0.04), rough=0.3, dirt=0.08),
    })


def build(B, r, P, He, Ht):
    # ---- oriented rectangle along the longest edge
    n = len(P)
    i0 = max(range(n), key=lambda i: math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    a_, b_ = P[i0], P[(i0 + 1) % n]
    L0 = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); ux, uy = (b_[0] - a_[0]) / L0, (b_[1] - a_[1]) / L0
    vx, vy = -uy, ux
    us = [p[0] * ux + p[1] * uy for p in P]; vs = [p[0] * vx + p[1] * vy for p in P]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    W2 = lambda u, v: (u * ux + v * vx, u * uy + v * vy)
    C = [W2(u0, v0), W2(u1, v0), W2(u1, v1), W2(u0, v1)]           # CCW
    LL, WW = u1 - u0, v1 - v0
    wall = "c_brick1"; stone = "c_lime"; mu = PFX + "muntin"
    zr = Ht - 0.25                                                    # ridge (top incl. ridge cap)
    yard = (0.31, -0.95)

    sides = []
    for k in range(4):
        F, L = Frame.between(C[k], C[(k + 1) % 4])
        sides.append((F, L, k % 2 == 1))                               # odd sides are the gable ends
    ends = [k for k in (1, 3)]
    front = max(ends, key=lambda k: sides[k][0].n[0] * yard[0] + sides[k][0].n[1] * yard[1])

    # ---------------------------------------------------------------- helpers
    def arch_pts(F, c, rad, zs, d, N=12):
        return [F.p(c - rad * math.cos(math.pi * i / N), d, zs + rad * math.sin(math.pi * i / N)) for i in range(N + 1)]

    def arched_window(F, a, b, zb, zs, door=False):
        """Void [a,b] x [zb, zs+r]; spandrels, reveals, arched soffit, sash, muntins, gauged arch, keystone, sill."""
        rad = (b - a) / 2; c = (a + b) / 2; dep = 0.32; N = 12
        top = zs + rad
        A0 = arch_pts(F, c, rad, zs, 0.0, N); A1 = arch_pts(F, c, rad, zs, -dep, N)
        # spandrels (wall plane between arch and the void's top corners)
        for i in range(N // 2):
            B.poly(wall, [F.p(a, 0, top), A0[i], A0[i + 1]])
            B.poly(wall, [F.p(b, 0, top), A0[N - i - 1], A0[N - i]][::-1])
        B.poly(wall, [F.p(a, 0, top), A0[N // 2], F.p(c, 0, top)][::-1]) if False else None
        B.poly(wall, [F.p(a, 0, top), A0[N // 2], F.p(c, 0, top)])
        B.poly(wall, [F.p(c, 0, top), A0[N // 2], F.p(b, 0, top)])
        # jamb reveals + soffit
        B.poly(wall, [F.p(a, 0, zb), F.p(a, -dep, zb), F.p(a, -dep, zs), F.p(a, 0, zs)])
        B.poly(wall, [F.p(b, 0, zs), F.p(b, -dep, zs), F.p(b, -dep, zb), F.p(b, 0, zb)])
        for i in range(N):
            B.poly(wall, [A0[i], A1[i], A1[i + 1], A0[i + 1]])
        if not door:
            B.poly(stone, [F.p(a, 0, zb), F.p(b, 0, zb), F.p(b, -dep, zb), F.p(a, -dep, zb)])
            B.fbox(stone, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.12, zb)                       # sill
            # glass + sash
            B.poly("c_glass", [F.p(a, -dep, zb), F.p(b, -dep, zb)] + [F.p(b, -dep, zs)] + A1[::-1][1:-1] + [F.p(a, -dep, zs)])
            t = 0.07; df = -dep + 0.06
            B.fbox("c_trim", F, a, a + t, -dep - 0.01, df, zb, zs); B.fbox("c_trim", F, b - t, b, -dep - 0.01, df, zb, zs)
            B.fbox("c_trim", F, a, b, -dep - 0.01, df, zb, zb + 0.09)
            B.fbox("c_trim", F, a, b, -dep - 0.01, df, zs - 0.04, zs + 0.04)                     # transom bar at springing
            zm = zb + (zs - zb) * 0.5
            B.fbox("c_trim", F, a, b, -dep, df + 0.02, zm - 0.035, zm + 0.035)                  # meeting rail
            for i in range(N):                                                                  # arched frame
                p, q = arch_pts(F, c, rad - 0.035, zs, -dep + 0.02, N)[i:i + 2]
                B.beam("c_trim", p, q, w=0.07, h=0.07, up=tuple(F.n) + (0,))
            for k in (1, 2):                                                                    # 3 lights wide
                s = a + (b - a) * k / 3
                B.fbox(mu, F, s - 0.018, s + 0.018, -dep + 0.01, df - 0.005, zb, zs)
            for half in ((zb + 0.09, zm - 0.035), (zm + 0.035, zs - 0.04)):                     # 12/12 rows
                for k in (1, 2, 3):
                    z = half[0] + (half[1] - half[0]) * k / 4
                    B.fbox(mu, F, a, b, -dep + 0.01, df - 0.005, z - 0.016, z + 0.016)
            for k in (3, 6, 9):                                                                 # fanlight radial bars
                ang = math.pi * k / 12
                p = F.p(c, -dep + 0.03, zs + 0.04); q = F.p(c - (rad - 0.05) * math.cos(ang), -dep + 0.03, zs + (rad - 0.05) * math.sin(ang))
                B.beam(mu, p, q, w=0.03, h=0.035, up=tuple(F.n) + (0,))
            B.cyl(mu, *F.p(c, -dep + 0.03, 0)[:2], 0.12, zs, zs + 0.045, seg=10) if False else None
        # gauged brick arch ring + stone keystone and imposts
        R1, R2 = rad, rad + 0.42; Nv = 15
        for i in range(Nv):
            if i == Nv // 2: continue
            t0, t1 = math.pi * i / Nv + 0.01, math.pi * (i + 1) / Nv - 0.01
            pts = []
            for d in (0.0, 0.04):
                for rr, tt in ((R1, t0), (R1, t1), (R2, t1), (R2, t0)):
                    pts.append(F.p(c - rr * math.cos(tt), d, zs + rr * math.sin(tt)))
            B.hexa("c_brick2", pts[:4][::-1] + pts[4:][::-1]) if False else B.hexa("c_brick2", [pts[0], pts[1], pts[2], pts[3], pts[4], pts[5], pts[6], pts[7]])
        B.fbox(stone, F, c - 0.16, c + 0.16, 0.0, 0.09, top - 0.06, top + 0.5)                 # keystone
        B.fbox(stone, F, a - 0.14, a + 0.05, 0.0, 0.06, zs - 0.2, zs)                           # imposts
        B.fbox(stone, F, b - 0.05, b + 0.14, 0.0, 0.06, zs - 0.2, zs)
        return top

    def wall_face(F, L, z0, z1, voids):
        """Fill the wall plane between z0..z1 around rectangular voids (a,b,zb,zt)."""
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

    def quoins(F, L):
        z = 0.6; k = 0
        while z + 0.3 < He - 0.45:
            ln = 0.62 if k % 2 == 0 else 0.36
            B.fbox(stone, F, 0.0, ln, 0.0, 0.035, z + 0.01, z + 0.29)
            B.fbox(stone, F, L - (0.36 if k % 2 == 0 else 0.62), L, 0.0, 0.035, z + 0.01, z + 0.29)
            z += 0.3; k += 1

    def cornice(F, s0, s1, z, modillions=True):
        """Stepped classical entablature cornice projecting from the wall at height z (top)."""
        lay = [(0.06, z - 0.62, z - 0.32, "c_trim"),    # frieze board
               (0.10, z - 0.32, z - 0.24, "c_trim"),    # bed moulding
               (0.16, z - 0.24, z - 0.18, "c_trim"),
               (0.52, z - 0.18, z - 0.06, "c_trim"),    # corona
               (0.60, z - 0.06, z + 0.02, "c_trim")]    # cymatium
        for d, za, zb, m in lay:
            B.fbox(m, F, s0 - d, s1 + d, 0.0, d, za, zb)
        if modillions:
            s = s0 + 0.25
            while s < s1 - 0.2:
                B.fbox(PFX + "modil", F, s - 0.06, s + 0.06, 0.16, 0.48, z - 0.24, z - 0.18 + 0.0)
                B.fbox(PFX + "modil", F, s - 0.06, s + 0.06, 0.16, 0.26, z - 0.32, z - 0.24)
                s += 0.42

    def rake(F, L, z, rise, sign):
        """Raking cornice of a pediment, from the eave corner (s=0 or L) up to the apex."""
        cz = He + 0.0
        sa, sb = (0.0, L / 2) if sign > 0 else (L, L / 2)
        for d, h, off in ((0.10, 0.18, 0.0), (0.24, 0.12, 0.18), (0.55, 0.16, 0.30), (0.62, 0.08, 0.46)):
            e = 0.6 if sign > 0 else -0.6
            pa = (sa - e, cz - 0.6 * rise / (L / 2) + off); pb = (sb, cz + rise + off)
            pts = []
            for dd in (0.0, d):
                pts += [F.p(pa[0], dd, pa[1]), F.p(pb[0], dd, pb[1])]
            c8 = [F.p(pa[0], 0, pa[1]), F.p(pb[0], 0, pb[1]), F.p(pb[0], d, pb[1]), F.p(pa[0], d, pa[1]),
                  F.p(pa[0], 0, pa[1] + h), F.p(pb[0], 0, pb[1] + h), F.p(pb[0], d, pb[1] + h), F.p(pa[0], d, pa[1] + h)]
            B.hexa("c_trim", c8)

    def cartouche(F, c, zc):
        N = 24; ax, az = 0.85, 1.05
        def ell(ra, rz, d):
            return [F.p(c + ra * math.cos(2 * math.pi * i / N), d, zc + rz * math.sin(2 * math.pi * i / N)) for i in range(N)]
        for (ra, rz, d0, d1, m) in ((ax + 0.3, az + 0.25, 0.0, 0.12, PFX + "carve"), (ax, az, 0.12, 0.2, PFX + "carve"),
                                    (ax - 0.18, az - 0.2, 0.2, 0.26, stone)):
            o0, o1 = ell(ra, rz, d0), ell(ra, rz, d1)
            for i in range(N):
                j = (i + 1) % N
                B.poly(m, [o0[i], o0[j], o1[j], o1[i]][::-1])
            B.poly(m, o1[::-1])
        for sgn in (-1, 1):                                          # scrolls / volutes
            for k in range(3):
                x = c + sgn * (ax + 0.35 + 0.12 * k); z = zc - 0.55 + 0.55 * k
                B.cyl(PFX + "carve", *F.p(x, 0.0, 0)[:2], 0.17 - 0.03 * k, z - 0.17, z + 0.17, seg=10)
            B.fbox(PFX + "carve", F, c + sgn * 0.3 - 0.25, c + sgn * 0.3 + 0.25, 0.0, 0.18, zc + az + 0.1, zc + az + 0.35)
        B.fbox(PFX + "carve", F, c - 0.5, c + 0.5, 0.0, 0.2, zc - az - 0.35, zc - az - 0.05)   # base drape

    def door(F, c):
        dw = 1.7; a, b = c - dw / 2, c + dw / 2; zb = 0.6; zs = 3.0
        top = arched_window(F, a, b, zb, zs, door=True)
        dep = 0.32
        # panelled double doors + fanlight
        B.poly("c_glass", [F.p(a, -dep, zs)] + arch_pts(F, (a + b) / 2, dw / 2, zs, -dep)[::-1][1:-1] + [F.p(b, -dep, zs)][::-1]
               if False else [F.p(a, -dep, zs)] + arch_pts(F, (a + b) / 2, dw / 2, zs, -dep)[1:-1][::-1] + [F.p(b, -dep, zs)])
        B.fbox(PFX + "door", F, a, b, -dep - 0.02, -dep + 0.04, zb, zs)
        for half in ((a + 0.1, c - 0.04), (c + 0.04, b - 0.1)):
            for (za, zb_) in ((zb + 0.2, zb + 1.0), (zb + 1.15, zs - 0.15)):
                B.fbox(PFX + "door", F, half[0], half[1], -dep + 0.04, -dep + 0.07, za, zb_)
        B.fbox("c_trim", F, a, b, -dep, -dep + 0.08, zs - 0.06, zs + 0.06)
        for k in (3, 6, 9):
            ang = math.pi * k / 12
            B.beam(mu, F.p(c, -dep + 0.02, zs), F.p(c - (dw / 2 - 0.05) * math.cos(ang), -dep + 0.02, zs + (dw / 2 - 0.05) * math.sin(ang)),
                   w=0.035, h=0.04, up=tuple(F.n) + (0,))
        B.poly(stone, [F.p(a, 0, zb), F.p(b, 0, zb), F.p(b, -dep, zb), F.p(a, -dep, zb)])
        # stone surround: Doric pilasters, entablature, triangular pediment
        for s in (a - 0.55, b + 0.15):
            B.fbox(stone, F, s - 0.05, s + 0.45, 0.0, 0.08, zb, zb + 0.35)
            B.fbox(stone, F, s, s + 0.4, 0.0, 0.14, zb, top + 0.35)
            B.fbox(stone, F, s - 0.05, s + 0.45, 0.0, 0.2, top + 0.35, top + 0.5)
        ze = top + 0.5
        B.fbox(stone, F, a - 0.7, b + 0.7, 0.0, 0.16, ze, ze + 0.45)
        B.fbox(stone, F, a - 0.8, b + 0.8, 0.0, 0.3, ze + 0.45, ze + 0.6)
        pr = 0.85; s0, s1 = a - 0.8, b + 0.8
        B.hexa(stone, [F.p(s0, 0, ze + 0.6), F.p(s1, 0, ze + 0.6), F.p(s1, 0.12, ze + 0.6), F.p(s0, 0.12, ze + 0.6),
                       F.p(c, 0, ze + 0.6 + pr), F.p(c, 0, ze + 0.6 + pr), F.p(c, 0.12, ze + 0.6 + pr), F.p(c, 0.12, ze + 0.6 + pr)])
        for sg in (-1, 1):
            B.beam(stone, F.p(c + sg * (dw / 2 + 0.85), 0.2, ze + 0.6), F.p(c, 0.2, ze + 0.6 + pr + 0.08), w=0.2, h=0.14, up=tuple(F.n) + (0,))
        # granite steps
        for k in range(4):
            B.fbox("g_curb", F, a - 0.9, b + 0.9, 0.0, 0.35 * (4 - k) + 0.1, 0.15 * k, 0.15 * (k + 1))

    # ---------------------------------------------------------------- walls
    rise = zr - He
    for k, (F, L, gable) in enumerate(sides):
        voids = []
        if not gable:
            nwin = 3; bay = L / nwin
            for i in range(nwin):
                c = bay * (i + 0.5); w = 1.55; zb, zs = 1.45, 4.55
                voids.append((c - w / 2, c + w / 2, zb, zs + w / 2))
            wall_face(F, L, 0.0, He, voids)
            for v in voids: arched_window(F, v[0], v[1], v[2], v[3] - (v[1] - v[0]) / 2)
            cornice(F, 0.0, L, He)
        else:
            c = L / 2
            if k == front:
                voids.append((c - 0.85, c + 0.85, 0.6, 3.0 + 0.85))
                for sg in (-1, 1):
                    voids.append((c + sg * 3.3 - 0.7, c + sg * 3.3 + 0.7, 1.6, 4.3 + 0.7))
            else:
                for sg in (-1, 1):
                    voids.append((c + sg * 2.6 - 0.75, c + sg * 2.6 + 0.75, 1.45, 4.55 + 0.75))
            wall_face(F, L, 0.0, He, voids)
            for v in voids:
                if v[2] < 1.0: door(F, (v[0] + v[1]) / 2)
                else: arched_window(F, v[0], v[1], v[2], v[3] - (v[1] - v[0]) / 2)
            if k != front:                                             # blind niche between rear windows
                B.fbox(stone, F, c - 0.55, c + 0.55, 0.0, 0.05, 1.3, 1.45)
                B.fbox("c_brick2", F, c - 0.5, c + 0.5, -0.12, 0.0, 1.45, 4.6)
            # tympanum (wall plane) + horizontal cornice + raking cornices
            B.poly(wall, [F.p(0, 0, He), F.p(L, 0, He), F.p(c, 0, zr)])
            cornice(F, 0.0, L, He, modillions=True)
            rake(F, L, He, rise, 1); rake(F, L, He, rise, -1)
            cartouche(F, c, He + rise * 0.38)
        # granite water table + quoins
        B.fbox("g_curb", F, -0.07, L + 0.07, 0.0, 0.07, 0.0, 0.6)
        B.fbox("g_curb", F, -0.07, L + 0.07, 0.0, 0.1, 0.52, 0.6)
        quoins(F, L)

    # ---------------------------------------------------------------- slate gable roof
    ov = 0.62; ex = 0.55; th = 0.14
    zl = He + 0.02
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    for sv in (-1, 1):
        ve = vm + sv * (WW / 2 + ov)
        p00 = W2(u0 - ex, ve); p10 = W2(u1 + ex, ve); p11 = W2(u1 + ex, vm); p01 = W2(u0 - ex, vm)
        zb_e = zl - ov * rise / (WW / 2)
        c8 = [(*p00, zb_e), (*p10, zb_e), (*p11, zr), (*p01, zr), (*p00, zb_e + th), (*p10, zb_e + th), (*p11, zr + th), (*p01, zr + th)]
        B.hexa("c_slate", c8)
        # copper drip edge / gutter
        B.pipe("c_copper", (*W2(u0 - ex, ve + sv * 0.06), zb_e - 0.04), (*W2(u1 + ex, ve + sv * 0.06), zb_e - 0.04), 0.08, seg=8)
    B.beam("c_copper", (*W2(u0 - ex, vm), zr + th + 0.03), (*W2(u1 + ex, vm), zr + th + 0.03), w=0.32, h=0.12)   # ridge roll
    # closing soffit board above the eave cornice so no gap shows
    for F, L, gable in sides:
        if not gable:
            B.fbox("c_trim", F, -0.6, L + 0.6, 0.0, 0.62, He + 0.02, He + 0.1)
    # interior cap (hidden) to keep the building closed at the eaves
    B.poly(wall, [(*C[i], He - 0.01) for i in range(4)][::-1])
