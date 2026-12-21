"""345-2: First Church in Cambridge, Congregational (1870-72, Abbott & Jenney), 11 Garden St at Mass Ave by the Common.
Victorian Gothic Revival church of Roxbury puddingstone with sandstone/limestone trim: buttressed walls, tall pointed
lancet windows with hood moulds and tracery mullions, corbel-table eaves, steep slate roof, pointed-arch entrance portal,
and a square stone corner tower with louvred belfry, corner pinnacles and a slate broach spire."""
from sc_lib import *
import math, random
import sc_site

PFX = "b345_2_"


def materials(M):
    M.update({
        PFX + "stone": mat_pbr("B345_2_Puddingstone", "gravel_concrete", 1.8, (0.15, 0.115, 0.10), sat=0.8, streak=0.35,
                               ao=0.55, ao_dist=0.4),
        PFX + "trim": mat_pbr("B345_2_Sandstone", "white_plaster_02", 1.4, (0.36, 0.30, 0.23), sat=0.7, streak=0.4, ao=0.5,
                              ao_dist=0.3),
        PFX + "mull": mat_paint("B345_2_Tracery", (0.48, 0.43, 0.36), rough=0.7, dirt=0.25),
        PFX + "door": mat_paint("B345_2_Door", (0.16, 0.07, 0.04), rough=0.45, dirt=0.1),
        PFX + "iron": mat_paint("B345_2_Iron", (0.03, 0.03, 0.03), rough=0.5, metallic=0.6, dirt=0.05),
        PFX + "louver": mat_paint("B345_2_Louver", (0.12, 0.10, 0.08), rough=0.7, dirt=0.2),
    })


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    n = len(P)
    rnd = random.Random(3452)
    wall, trim, mull = PFX + "stone", PFX + "trim", PFX + "mull"
    Ez = 10.5                                   # eave of nave walls
    rise = max(4.0, He - Ez + 3.5)

    def wall_face(F, L, z0, z1, voids, m):
        cuts = sorted(set([0.0, L] + [v[0] for v in voids] + [v[1] for v in voids]))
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
                    B.poly(m, [F.p(s0, 0, za), F.p(s1, 0, za), F.p(s1, 0, zb), F.p(s0, 0, zb)])

    def lancet(F, a, b, zb, zt, door=False):
        """Pointed opening: void (a..b, zb..zt+h) already cut; spandrels, arch reveals, glazing/door, hood, tracery."""
        m_ = (a + b) / 2; h = (b - a) * 0.75; d = 0.35
        B.poly(wall, [F.p(a, 0, zt), F.p(m_, 0, zt + h), F.p(a, 0, zt + h)])
        B.poly(wall, [F.p(m_, 0, zt + h), F.p(b, 0, zt), F.p(b, 0, zt + h)])
        for s_, z_, s2, z2 in ((a, zt, m_, zt + h), (m_, zt + h, b, zt)):       # arch soffits
            B.poly(trim, [F.p(s_, 0, z_), F.p(s_, -d, z_), F.p(s2, -d, z2), F.p(s2, 0, z2)])
        B.poly(trim, [F.p(b, 0, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(b, 0, zt)])  # jambs
        B.poly(trim, [F.p(a, 0, zt), F.p(a, -d, zt), F.p(a, -d, zb), F.p(a, 0, zb)])
        if door:
            B.poly(trim, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
            B.fbox(PFX + "door", F, a, b, -d - 0.05, -d + 0.02, zb, zt)
            B.poly("c_glass", [F.p(a, -d, zt), F.p(b, -d, zt), F.p(m_, -d, zt + h)])
            B.fbox(trim, F, a, b, -d, -d + 0.1, zt - 0.1, zt)
            for k in range(1, 4):                                                 # board battens + strap hinges
                s = a + (b - a) * k / 4
                B.fbox(PFX + "door", F, s - 0.03, s + 0.03, -d + 0.02, -d + 0.06, zb, zt - 0.1)
            for z in (zb + 0.5, zt - 0.6):
                B.fbox(PFX + "iron", F, a + 0.05, m_ - 0.08, -d + 0.02, -d + 0.07, z, z + 0.06)
                B.fbox(PFX + "iron", F, m_ + 0.08, b - 0.05, -d + 0.02, -d + 0.07, z, z + 0.06)
            B.fbox(PFX + "door", F, m_ - 0.02, m_ + 0.02, -d + 0.02, -d + 0.08, zb, zt)
        else:
            B.fbox(trim, F, a - 0.08, b + 0.08, -d, 0.1, zb - 0.12, zb)           # sloped sill
            g = B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(m_, -d, zt + h), F.p(a, -d, zt)],
                       [(0, 0), (1, 0), (1, 0.85), (0.5, 1.0), (0, 0.85)])
            # two-light tracery: centre mullion, transom bands, small trefoil-ish ring in the head
            B.fbox(mull, F, m_ - 0.05, m_ + 0.05, -d + 0.01, -d + 0.1, zb, zt + h * 0.45)
            for z in (zb + (zt - zb) / 3, zb + 2 * (zt - zb) / 3):
                B.fbox(mull, F, a, b, -d + 0.01, -d + 0.06, z - 0.025, z + 0.025)
            for sg in (-1, 1):                                                     # sub-arches of the two lights
                s0 = a if sg < 0 else b
                B.poly(mull, [F.p(s0, -d + 0.06, zt), F.p(m_ + sg * 0.05, -d + 0.06, zt + h * 0.45),
                              F.p(m_ + sg * 0.05, -d + 0.06, zt + h * 0.45 + 0.08), F.p(s0, -d + 0.06, zt + 0.08)][::(1 if sg < 0 else -1)])
            for k in range(3):                                                     # leaded came lines
                z = zb + (zt - zb) * (k + 0.5) / 3
                B.fbox(PFX + "iron", F, a, b, -d + 0.005, -d + 0.02, z - 0.008, z + 0.008)
        # label (hood) mould following the arch, with stops
        ho, hw = 0.12, 0.14
        pts = [(a - ho, zt - 0.3), (a - ho, zt), (m_, zt + h + ho * 1.4), (b + ho, zt), (b + ho, zt - 0.3)]
        for (s0, z0), (s1, z1) in zip(pts[:-1], pts[1:]):
            B.poly(trim, [F.p(s0, 0.1, z0), F.p(s1, 0.1, z1), F.p(s1, 0.1, z1 + hw), F.p(s0, 0.1, z0 + hw)])
            B.poly(trim, [F.p(s0, 0, z0 + hw), F.p(s0, 0.1, z0 + hw), F.p(s1, 0.1, z1 + hw), F.p(s1, 0, z1 + hw)])
        for s_ in (a - ho, b + ho):
            B.fbox(trim, F, s_ - 0.1, s_ + 0.1, 0, 0.14, zt - 0.5, zt - 0.3)

    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    ient = max(range(n), key=lambda i: lens[i])

    # ------------------------------------------------------------ walls
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.3: continue
        nb = int(L // 4.6)
        cs = [L * (k + 0.5) / nb for k in range(nb)] if nb >= 1 and L >= 3.0 else []
        voids = []; ops = []
        for c in cs:
            if i == ient and abs(c - L / 2) < 2.4:
                continue
            w = min(1.5, L / nb - 1.6)
            if w < 0.6: continue
            zb, zt = 2.6, 7.6
            voids.append((c - w / 2, c + w / 2, zb, zt + w * 0.75)); ops.append((c - w / 2, c + w / 2, zb, zt, False))
        if i == ient:                                                   # main portal
            a, b = L / 2 - 1.3, L / 2 + 1.3
            voids.append((a, b, 0.45, 3.6 + 1.95)); ops.append((a, b, 0.45, 3.6, True))
        wall_face(F, L, 0.0, Ez, voids, wall)
        for (a, b, zb, zt, dr) in ops:
            lancet(F, a, b, zb, zt, dr)
        if i == ient:                                                   # gabled porch frame + steps
            c = L / 2
            for sg in (-1, 1):
                B.fbox(trim, F, c + sg * 1.9 - 0.3, c + sg * 1.9 + 0.3, 0.0, 0.9, 0.0, 4.2)
                B.fbox(trim, F, c + sg * 1.9 - 0.36, c + sg * 1.9 + 0.36, 0.0, 0.96, 4.2, 4.4)
            B.poly(trim, [F.p(c - 2.2, 0.95, 4.4), F.p(c + 2.2, 0.95, 4.4), F.p(c, 0.95, 6.6)])
            for sg in (-1, 1):
                e0 = F.p(c + sg * 2.4, 1.0, 4.3); e1 = F.p(c, 1.0, 6.75); e2 = F.p(c, 0.0, 6.75); e3 = F.p(c + sg * 2.4, 0.0, 4.3)
                B.poly(trim, [e0, e1, e2, e3] if sg < 0 else [e1, e0, e3, e2])
            for k, dd in enumerate((1.8, 1.4, 1.0)):
                B.fbox(trim, F, c - 2.6 + k * 0.1, c + 2.6 - k * 0.1, 0.0, dd, 0.15 * k, 0.15 * (k + 1))
        # base: granite water table + sloped plinth
        B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.14, 0.0, 0.7)
        B.fbox(trim, F, -0.05, L + 0.05, 0.0, 0.09, 0.7, 0.82)
        B.fbox(trim, F, 0.0, L, 0.0, 0.06, 2.35, 2.5)                     # sill string course
        # buttresses between bays (two set-offs) at ends and between windows
        bps = [0.0, L] + [L * k / nb for k in range(1, nb)] if nb >= 1 else [0.0, L]
        for s in bps:
            if i == ient and abs(s - L / 2) < 2.4: continue
            s0, s1 = max(0.0, s - 0.35), min(L, s + 0.35)
            if s1 - s0 < 0.3: continue
            B.fbox(wall, F, s0, s1, 0.0, 0.85, 0.0, 4.0)
            B.fbox(trim, F, s0 - 0.03, s1 + 0.03, 0.0, 0.9, 4.0, 4.15)
            B.fbox(wall, F, s0 + 0.04, s1 - 0.04, 0.0, 0.5, 4.15, 8.2)
            B.fbox(trim, F, s0 + 0.01, s1 - 0.01, 0.0, 0.55, 8.2, 8.35)
            B.fbox(wall, F, s0 + 0.08, s1 - 0.08, 0.0, 0.25, 8.35, Ez - 0.4)
        # corbel table + eave cornice
        s = 0.25
        while s < L - 0.3:
            B.fbox(trim, F, s, s + 0.2, 0.0, 0.18, Ez - 0.75, Ez - 0.45)
            s += 0.6
        B.fbox(trim, F, -0.1, L + 0.1, 0.0, 0.22, Ez - 0.45, Ez - 0.25)
        B.fbox(trim, F, -0.15, L + 0.15, 0.0, 0.3, Ez - 0.25, Ez)

    # ------------------------------------------------------------ roof
    sc_site.cap(B, "c_roofflat", P, [], Ez - 0.02)
    Q = sc_site.simplify(P, tol=4.0)
    if sc_site.area(Q) < 0: Q = Q[::-1]
    Q = sc_site.offset_poly(Q, 0.4)                                   # eave overhang
    tn = math.tan(math.radians(48.0))
    per = sum(math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1]) for i in range(len(Q)))
    t = min(0.8 * abs(sc_site.area(Q)) / per, (rise + 0.4 * tn) / tn)
    T = sc_site.offset_poly(Q, -t); ze = Ez - 0.05; zt_ = ze + t * tn
    m_ = len(Q)
    for i in range(m_):
        a_, b_, ta, tb = Q[i], Q[(i + 1) % m_], T[i], T[(i + 1) % m_]
        sc_site.roof_poly(B, "c_slate", [(a_[0], a_[1], ze), (b_[0], b_[1], ze), (tb[0], tb[1], zt_), (ta[0], ta[1], zt_)])
        B.beam("c_ridge", (a_[0], a_[1], ze + 0.03), (ta[0], ta[1], zt_ + 0.03), 0.2, 0.07)
        B.beam("c_ridge", (ta[0], ta[1], zt_ + 0.03), (tb[0], tb[1], zt_ + 0.03), 0.2, 0.07)
        Fr, L = Frame.between(a_, b_)
        if L > 1.0:
            B.fbox("c_gutter", Fr, 0.0, L, 0.0, 0.13, ze - 0.14, ze - 0.02)
            B.fbox("c_trim", Fr, 0.0, L, -0.4, 0.0, ze - 0.25, ze - 0.05)
    sc_site.cap(B, "c_slate", T, [], zt_)
    for q in range(0, len(T), max(1, len(T) // 3)):                    # roof ventilators
        p = T[q]; p = (p[0] + (sum(x[0] for x in T) / len(T) - p[0]) * 0.3, p[1] + (sum(x[1] for x in T) / len(T) - p[1]) * 0.3)
        B.cyl("c_copper", p[0], p[1], 0.45, zt_, zt_ + 1.2, seg=12)
        B.cyl("c_copper", p[0], p[1], 0.7, zt_ + 1.2, zt_ + 1.7, seg=12, r_top=0.05)
    print("B345_2 roof inset", t)

    # ------------------------------------------------------------ corner tower (NW corner, facing Garden St)
    k = max(range(n), key=lambda j: -P[j][0] + P[j][1])
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    vx, vy = cx - P[k][0], cy - P[k][1]; vl = math.hypot(vx, vy)
    w = 7.0
    tx, ty = P[k][0] + vx / vl * 2.6, P[k][1] + vy / vl * 2.6
    ang = math.atan2(P[(k + 1) % n][1] - P[k][1], P[(k + 1) % n][0] - P[k][0])
    c_, s_ = math.cos(ang), math.sin(ang)
    def sq(hw):
        return [(tx + c_ * a - s_ * b, ty + s_ * a + c_ * b) for a, b in ((-hw, -hw), (hw, -hw), (hw, hw), (-hw, hw))]
    zs = Ht - 10.0                                  # spire base
    zbel0, zbel1 = zs - 5.5, zs - 0.6
    R = sq(w / 2)
    for j in range(4):
        F, L = Frame.between(R[j], R[(j + 1) % 4])
        vd = [(L / 2 - 0.7, L / 2 + 0.7, 5.0, 8.4 + 1.05),
              (L / 2 - 0.45, L / 2 + 0.45, 11.5, 13.3 + 0.68)]
        bel = [(L / 2 - 1.5, L / 2 - 0.15, zbel0, zbel1 - 1.0 + 1.0), (L / 2 + 0.15, L / 2 + 1.5, zbel0, zbel1 - 1.0 + 1.0)]
        wall_face(F, L, 0.0, zs, vd + bel, wall)
        lancet(F, L / 2 - 0.7, L / 2 + 0.7, 5.0, 8.4)
        lancet(F, L / 2 - 0.45, L / 2 + 0.45, 11.5, 13.3)
        for (a, b, zb, zt) in bel:                                                  # louvred belfry openings
            h = (b - a) * 0.75; ztt = zt - h
            B.poly(wall, [F.p(a, 0, ztt), F.p((a + b) / 2, 0, zt), F.p(a, 0, zt)])
            B.poly(wall, [F.p((a + b) / 2, 0, zt), F.p(b, 0, ztt), F.p(b, 0, zt)])
            B.fbox(PFX + "louver", F, a, b, -0.4, -0.3, zb, ztt)
            zz = zb + 0.15
            while zz < ztt - 0.1:
                B.fbox(PFX + "louver", F, a, b, -0.3, -0.12, zz, zz + 0.05)
                zz += 0.22
            for s0, s1 in ((a - 0.05, a), (b, b + 0.05)):
                B.fbox(trim, F, s0, s1, -0.4, 0.0, zb, ztt)
            B.fbox(trim, F, a - 0.08, b + 0.08, -0.4, 0.1, zb - 0.12, zb)
        B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.14, 0.0, 0.7)
        for zz in (4.4, 10.8, zbel0 - 0.35):                                        # string courses
            B.fbox(trim, F, -0.08, L + 0.08, 0.0, 0.14, zz, zz + 0.2)
        for s0 in (-0.5, L - 0.4):                                                   # angle buttresses
            B.fbox(wall, F, max(-0.5, s0), min(L + 0.5, s0 + 0.9), 0.0, 0.5, 0.0, zbel0 - 1.5)
            B.fbox(trim, F, max(-0.5, s0), min(L + 0.5, s0 + 0.9), 0.0, 0.55, zbel0 - 1.5, zbel0 - 1.3)
        s = 0.2                                                                      # tower corbel table + parapet
        while s < L - 0.2:
            B.fbox(trim, F, s, s + 0.2, 0.0, 0.2, zs - 0.6, zs - 0.3)
            s += 0.5
        B.fbox(trim, F, -0.15, L + 0.15, 0.0, 0.3, zs - 0.3, zs)
    sc_site.cap(B, "c_roofflat", R, [], zs)
    # broach spire (octagonal slate spire with broaches over the square)
    ro = w / 2 * 0.86
    O = [(tx + ro * math.cos(ang + math.pi / 8 + q * math.pi / 4), ty + ro * math.sin(ang + math.pi / 8 + q * math.pi / 4)) for q in range(8)]
    apex = (tx, ty, Ht - 0.8)
    for q in range(8):
        a_, b_ = O[q], O[(q + 1) % 8]
        B.poly("c_slate", [(a_[0], a_[1], zs + 1.2), (b_[0], b_[1], zs + 1.2), apex])
        B.poly("c_slate", [(a_[0], a_[1], zs), (b_[0], b_[1], zs), (b_[0], b_[1], zs + 1.2), (a_[0], a_[1], zs + 1.2)])
    Rr = sq(w / 2 + 0.1)
    for j in range(4):                                                               # broaches
        cpt = Rr[j]; o1 = O[(2 * j - 1) % 8]; o2 = O[(2 * j) % 8]
        # pick the two octagon vertices nearest to this corner
        near = sorted(O, key=lambda o: math.hypot(o[0] - cpt[0], o[1] - cpt[1]))[:2]
        mid = ((near[0][0] + near[1][0]) / 2, (near[0][1] + near[1][1]) / 2)
        top = (mid[0] + (tx - mid[0]) * 0.25, mid[1] + (ty - mid[1]) * 0.25, zs + 3.2)
        tri = [(cpt[0], cpt[1], zs), (near[0][0], near[0][1], zs + 0.05), top]
        tri2 = [(cpt[0], cpt[1], zs), top, (near[1][0], near[1][1], zs + 0.05)]
        for tr in (tri, tri2):
            # orient outward: test normal z-up vs outward direction
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = tr
            nx = (y1 - y0) * (z2 - z0) - (z1 - z0) * (y2 - y0); ny = (z1 - z0) * (x2 - x0) - (x1 - x0) * (z2 - z0)
            if nx * (cpt[0] - tx) + ny * (cpt[1] - ty) < 0: tr = tr[::-1]
            B.poly("c_slate", tr)
        # corner pinnacle
        B.prism(trim, [(cpt[0] + dx, cpt[1] + dy) for dx, dy in ((-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3))], zs, zs + 1.4)
        B.cyl(trim, cpt[0], cpt[1], 0.3, zs + 1.4, zs + 3.0, seg=8, r_top=0.02)
    for q in range(4):                                                               # spire lucarnes
        aa = ang + q * math.pi / 2
        px, py = tx + math.cos(aa) * ro * 0.62, ty + math.sin(aa) * ro * 0.62
        Fz = Frame(px, py, math.cos(aa + math.pi / 2), math.sin(aa + math.pi / 2))
        B.fbox(trim, Fz, -0.5, 0.5, -0.4, 0.15, zs + 3.4, zs + 4.6)
        B.fbox(PFX + "louver", Fz, -0.35, 0.35, 0.15, 0.17, zs + 3.5, zs + 4.4)
        B.poly("c_slate", [Fz.p(-0.65, 0.25, zs + 4.6), Fz.p(0.0, 0.25, zs + 5.4), Fz.p(0.0, -0.6, zs + 5.4), Fz.p(-0.65, -0.6, zs + 4.6)][::-1])
        B.poly("c_slate", [Fz.p(0.65, 0.25, zs + 4.6), Fz.p(0.65, -0.6, zs + 4.6), Fz.p(0.0, -0.6, zs + 5.4), Fz.p(0.0, 0.25, zs + 5.4)][::-1])
    B.cyl(PFX + "iron", tx, ty, 0.08, Ht - 0.9, Ht, seg=8)                            # finial cross
    B.box(PFX + "iron", tx - 0.35, tx + 0.35, ty - 0.04, ty + 0.04, Ht - 0.35, Ht - 0.25)
