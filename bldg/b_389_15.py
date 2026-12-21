"""389-15: Charles Square residential wing (University Rd / Bennett St, 1985) - mid-rise brick mixed-use block.
Orange-red brick bearing-wall look with precast-concrete belt courses and window heads, deep punched
windows in dark-bronze aluminium frames (centre mullion + transom), glazed retail base between brick piers
with signband, precast cornice band and coped parapet; flat membrane roof with a louvred mechanical penthouse,
rooftop units, ducts and vents."""
from sc_lib import *
import math
import sc_site

PFX = "b389_15_"


def materials(M):
    M.update({
        PFX + "alu": mat_paint("B389_15_Bronze_Alu", (0.045, 0.035, 0.028), rough=0.35, metallic=0.8, dirt=0.1),
        PFX + "mull": mat_paint("B389_15_Mullion", (0.05, 0.04, 0.032), rough=0.35, metallic=0.8, dirt=0.1),
        PFX + "mech": mat_paint("B389_15_Penthouse", (0.42, 0.41, 0.39), rough=0.6, dirt=0.3),
        PFX + "louver": mat_paint("B389_15_Louver", (0.16, 0.16, 0.155), rough=0.5, metallic=0.4, dirt=0.2),
        PFX + "unit": mat_paint("B389_15_RTU", (0.58, 0.58, 0.56), rough=0.45, metallic=0.3, dirt=0.25),
        PFX + "rail": mat_paint("B389_15_Rail", (0.03, 0.03, 0.03), rough=0.4, metallic=0.7, dirt=0.1),
        PFX + "sign": mat_paint("B389_15_Signband", (0.03, 0.05, 0.08), rough=0.4, dirt=0.1),
    })


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]                       # CCW => Frame normal points outward
    n = len(P)
    wall = "c_brick1"; pc = "c_lime"; alu = PFX + "alu"; mul = PFX + "mull"
    G = 4.4                                                     # retail ground floor
    zpar = He                                                   # parapet top
    zroof = He - 1.0                                            # roof deck
    nfl = max(1, round((zroof - G) / 3.25)); fh = (zroof - G) / nfl

    def wall_face(F, L, z0, z1, voids):
        cuts = sorted(set([0.0, L] + [min(max(v[0], 0), L) for v in voids] + [min(max(v[1], 0), L) for v in voids]))
        for s0, s1 in zip(cuts[:-1], cuts[1:]):
            if s1 - s0 < 1e-4: continue
            spans = [(z0, z1)]
            for v in voids:
                if not (v[0] <= s0 + 1e-4 and v[1] >= s1 - 1e-4): continue
                new = []
                for (za, zb) in spans:
                    if v[3] <= za or v[2] >= zb: new.append((za, zb)); continue
                    if v[2] > za: new.append((za, v[2]))
                    if v[3] < zb: new.append((v[3], zb))
                spans = new
            for za, zb in spans:
                if zb - za > 1e-4:
                    B.poly(wall, [F.p(s0, 0, za), F.p(s1, 0, za), F.p(s1, 0, zb), F.p(s0, 0, zb)])

    def punched(F, a, b, zb, zt):
        d = 0.28
        B.poly(wall, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(a, -d, zt), F.p(a, 0, zt)])
        B.poly(wall, [F.p(b, 0, zt), F.p(b, -d, zt), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly(wall, [F.p(a, 0, zt), F.p(a, -d, zt), F.p(b, -d, zt), F.p(b, 0, zt)])
        B.poly(pc, [F.p(a, 0, zb), F.p(b, 0, zb), F.p(b, -d, zb), F.p(a, -d, zb)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        t = 0.07; d0, d1 = -d - 0.01, -d + 0.07
        B.fbox(alu, F, a, b, d0, d1, zb, zb + t); B.fbox(alu, F, a, b, d0, d1, zt - t, zt)
        B.fbox(alu, F, a, a + t, d0, d1, zb, zt); B.fbox(alu, F, b - t, b, d0, d1, zb, zt)
        zm = zt - 0.55
        B.fbox(mul, F, a, b, d0, d1 - 0.01, zm - 0.03, zm + 0.03)                  # transom
        c = (a + b) / 2
        B.fbox(mul, F, c - 0.03, c + 0.03, d0, d1 - 0.01, zb, zm)                    # centre mullion
        B.fbox(pc, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.1, zb)                   # precast sill
        B.fbox(pc, F, a - 0.18, b + 0.18, 0.0, 0.04, zt, zt + 0.32)                  # precast head
        for s in (a - 0.18, b + 0.06):                                               # soldier-course jamb hint
            pass

    def storefront(F, a, b):
        d = 0.35; zb, zt = 0.45, 3.55
        B.poly(wall, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(a, -d, zt), F.p(a, 0, zt)])
        B.poly(wall, [F.p(b, 0, zt), F.p(b, -d, zt), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly(wall, [F.p(a, 0, zt), F.p(a, -d, zt), F.p(b, -d, zt), F.p(b, 0, zt)])
        B.poly("g_curb", [F.p(a, 0, zb), F.p(b, 0, zb), F.p(b, -d, zb), F.p(a, -d, zb)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        d0, d1 = -d - 0.01, -d + 0.08; t = 0.09
        B.fbox(alu, F, a, b, d0, d1, zb, zb + 0.25); B.fbox(alu, F, a, b, d0, d1, zt - t, zt)
        B.fbox(alu, F, a, a + t, d0, d1, zb, zt); B.fbox(alu, F, b - t, b, d0, d1, zb, zt)
        B.fbox(alu, F, a, b, d0, d1, 2.75, 2.82)                                      # transom bar
        k = max(1, int((b - a) / 1.6)); st = (b - a) / k
        for i in range(1, k):
            s = a + i * st
            B.fbox(mul, F, s - 0.035, s + 0.035, d0, d1, zb, zt)
        B.fbox(PFX + "sign", F, a + 0.2, b - 0.2, 0.0, 0.08, 3.75, 4.2)              # signband
        B.poly("c_lampshop", [F.p(a + 0.2, -d - 0.5, zt - 0.02), F.p(b - 0.2, -d - 0.5, zt - 0.02),
                              F.p(b - 0.2, -d - 2.0, zt - 0.02), F.p(a + 0.2, -d - 2.0, zt - 0.02)])

    longest = max(range(n), key=lambda i: math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        voids = []
        # ground floor
        if L >= 5.0 and (i == longest or L > 14.0):
            k = max(1, int(L // 5.2)); st = L / k
            for j in range(k):
                a, b = j * st + 0.5, (j + 1) * st - 0.5
                voids.append((a, b, 0.45, 3.55)); storefront(F, a, b)
                if i == longest and j == k // 2:                                    # main entrance canopy
                    B.fbox(alu, F, a - 0.3, b + 0.3, 0.0, 2.2, 3.6, 3.85)
                    B.fbox("c_door", F, (a + b) / 2 - 0.9, (a + b) / 2 + 0.9, -0.33, -0.3, 0.45, 2.75)
                    for s in (a - 0.2, b + 0.1):
                        B.pipe(alu, F.p(s + 0.05, 2.1, 0.0), F.p(s + 0.05, 2.1, 3.6), 0.06)
        elif L >= 2.6:
            k = max(1, int((L - 0.6) // 2.9)); st = L / k
            for j in range(k):
                c = (j + 0.5) * st; a, b = max(0.3, c - 0.8), min(L - 0.3, c + 0.8)
                if b - a < 0.7: continue
                voids.append((a, b, 1.1, 3.6)); punched(F, a, b, 1.1, 3.6)
        # upper floors
        if L >= 2.6:
            k = max(1, int((L - 0.6) // 2.9)); st = L / k
            for f in range(nfl):
                z0 = G + f * fh
                zb, zt = z0 + 0.8, z0 + fh - 0.45
                for j in range(k):
                    c = (j + 0.5) * st; a, b = c - 0.8, c + 0.8
                    if a < 0.3: a = 0.3
                    if b > L - 0.3: b = L - 0.3
                    if b - a < 0.7: continue
                    voids.append((a, b, zb, zt)); punched(F, a, b, zb, zt)
        wall_face(F, L, 0.0, zpar, voids)
        if L >= 8.0:                                                                  # brick pilasters between bays
            k = max(1, int((L - 0.6) // 2.9)); st = L / k
            for j in range(1, k):
                if j % 2: continue
                s = j * st
                B.fbox("c_brick2", F, s - 0.25, s + 0.25, 0.0, 0.1, G, zroof - 0.35)
            for f in range(nfl):                                                    # juliet rails
                z0 = G + f * fh + 0.8
                for j in range(k):
                    c = (j + 0.5) * st
                    if (j + f) % 3: continue
                    B.fbox(PFX + "rail", F, c - 0.85, c + 0.85, 0.12, 0.16, z0 + 0.95, z0 + 1.0)
                    for q in range(9):
                        x = c - 0.8 + q * 0.2
                        B.fbox(PFX + "rail", F, x - 0.012, x + 0.012, 0.13, 0.15, z0, z0 + 0.95)
        # precast / granite banding
        B.fbox("g_curb", F, -0.03, L + 0.03, 0.0, 0.08, 0.0, 0.45)
        B.fbox(pc, F, -0.04, L + 0.04, 0.0, 0.12, G - 0.2, G + 0.15)                 # retail cornice
        B.fbox(pc, F, -0.04, L + 0.04, 0.0, 0.08, G + fh - 0.1, G + fh + 0.12)        # 2nd floor belt
        B.fbox(pc, F, -0.06, L + 0.06, 0.0, 0.16, zroof - 0.35, zroof + 0.05)         # cornice band
        B.fbox(pc, F, -0.08, L + 0.08, 0.0, 0.22, zroof + 0.05, zroof + 0.18)
        B.fbox(pc, F, -0.08, L + 0.08, -0.38, 0.06, zpar, zpar + 0.12)                # coping
        B.poly(wall, [F.p(L, -0.32, zroof), F.p(0, -0.32, zroof), F.p(0, -0.32, zpar), F.p(L, -0.32, zpar)])  # parapet inner face
        if L < 5.0:                                                                    # soldier courses on the curved corners
            for f in range(nfl):
                z = G + f * fh + 0.8
                B.fbox("c_brick2", F, 0, L, 0.0, 0.03, z - 0.25, z)

    # roof deck
    sc_site.cap(B, "c_roofflat", list(P), [], zroof)

    # ---- mechanical penthouse, aligned with the longest wall, around the centroid
    a_, b_ = P[longest], P[(longest + 1) % n]
    L0 = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); ux, uy = (b_[0] - a_[0]) / L0, (b_[1] - a_[1]) / L0
    vx, vy = -uy, ux
    us = [p[0] * ux + p[1] * uy for p in P]; vs = [p[0] * vx + p[1] * vy for p in P]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    W2 = lambda u, v: (u * ux + v * vx, u * uy + v * vy)
    uc, vc = (u0 + u1) / 2, (v0 + v1) / 2
    hu, hv = (u1 - u0) * 0.15, (v1 - v0) * 0.13
    zt = max(Ht, zroof + 3.5)
    C = [W2(uc - hu, vc - hv), W2(uc + hu, vc - hv), W2(uc + hu, vc + hv), W2(uc - hu, vc + hv)]
    B.prism(PFX + "mech", C, zroof, zt - 0.3, cap_m="c_roofflat")
    B.prism(pc, [W2(uc - hu - 0.1, vc - hv - 0.1), W2(uc + hu + 0.1, vc - hv - 0.1), W2(uc + hu + 0.1, vc + hv + 0.1), W2(uc - hu - 0.1, vc + hv + 0.1)],
            zt - 0.3, zt, cap_m=pc)
    for k in range(4):
        F, L = Frame.between(C[k], C[(k + 1) % 4])
        nl = max(1, int(L // 3.5))
        for j in range(nl):
            s = (j + 0.5) * L / nl
            B.fbox(PFX + "louver", F, s - 1.0, s + 1.0, 0.0, 0.06, zroof + 1.2, zt - 1.0)
            zz = zroof + 1.3
            while zz < zt - 1.1:
                B.fbox(PFX + "louver", F, s - 0.95, s + 0.95, 0.06, 0.12, zz, zz + 0.04); zz += 0.15
        if k == 0:
            B.fbox("c_door", F, 0.8, 1.8, 0.0, 0.03, zroof, zroof + 2.2)
    # rooftop units + ducts + vents
    for (du, dv) in ((-0.32, 0.25), (0.33, -0.22), (0.3, 0.28), (-0.3, -0.27)):
        u, v = uc + du * (u1 - u0), vc + dv * (v1 - v0)
        x, y = W2(u, v)
        if not _inside(x, y, P): continue
        Q = [W2(u - 1.6, v - 1.0), W2(u + 1.6, v - 1.0), W2(u + 1.6, v + 1.0), W2(u - 1.6, v + 1.0)]
        B.prism(PFX + "unit", Q, zroof, zroof + 1.5, cap_m=PFX + "unit")
        B.cyl(PFX + "louver", *W2(u - 0.7, v), 0.45, zroof + 1.5, zroof + 1.75, seg=16)
        B.cyl(PFX + "louver", *W2(u + 0.7, v), 0.45, zroof + 1.5, zroof + 1.75, seg=16)
        px, py = W2(uc, vc)
        B.beam(PFX + "unit", (x, y, zroof + 0.45), (x + (px - x) * 0.6, y + (py - y) * 0.6, zroof + 0.45), w=0.6, h=0.6)
    for (du, dv) in ((-0.15, 0.3), (0.15, 0.3), (0.0, -0.32), (-0.38, 0.0), (0.38, 0.05)):
        x, y = W2(uc + du * (u1 - u0), vc + dv * (v1 - v0))
        if _inside(x, y, P):
            B.cyl(PFX + "louver", x, y, 0.15, zroof, zroof + 0.9, seg=10)
            B.cyl(PFX + "louver", x, y, 0.25, zroof + 0.9, zroof + 1.0, seg=10)


def _inside(x, y, P):
    c = False; n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
