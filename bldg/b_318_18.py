"""Massachusetts Hall (1720), Harvard Yard - oldest Harvard building.
Georgian red brick, 10 bays x 3 storeys below the eave, gambrel roof with gabled dormers, flat deck with
balustraded roof walk, paired end chimneys rising from the gambrel end walls, 12/12 sash windows with
brick flat arches, brick belt courses, granite water table, white wood modillion cornice and doorcases."""
from sc_lib import *
import math

K = "b318_18_"


def materials(M):
    M[K + "brick"] = mat_pbr("MassHall_Brick", "red_brick_03", 1.3, (0.21, 0.075, 0.05), sat=1.05, streak=0.3,
                             ao=0.45, ao_dist=0.5, mottle=0.22, nstrength=1.2, rot2=0.0)
    M[K + "arch"] = mat_pbr("MassHall_RubbedBrick", "red_brick_03", 0.9, (0.25, 0.10, 0.065), sat=1.0, mottle=0.1,
                            nstrength=0.8, rot2=0.0)
    M[K + "sash"] = mat_paint("MassHall_Sash", (0.74, 0.73, 0.69), rough=0.38, dirt=0.1)
    M[K + "muntin"] = mat_paint("MassHall_Muntin", (0.74, 0.73, 0.69), rough=0.38, dirt=0.05)
    M[K + "brkt"] = mat_paint("MassHall_Modillion", (0.72, 0.71, 0.67), rough=0.4, dirt=0.2)
    M[K + "bal"] = mat_paint("MassHall_Baluster", (0.72, 0.71, 0.67), rough=0.4, dirt=0.15)
    M[K + "door"] = mat_paint("MassHall_Door", (0.05, 0.06, 0.055), rough=0.3, dirt=0.05)


def _wall(B, m, F, L, z0, z1, ops, d=0.32):
    """Wall plane between z0..z1 with rectangular openings ops=[(a,b,zb,zt)]; reveals + soffits + sills."""
    zs = sorted(set([z0, z1] + [o[2] for o in ops] + [o[3] for o in ops]))
    for i in range(len(zs) - 1):
        za, zb = zs[i], zs[i + 1]
        cuts = sorted((o[0], o[1]) for o in ops if o[2] <= za + 1e-6 and o[3] >= zb - 1e-6)
        cur = 0.0
        for a, b in cuts:
            if a > cur + 1e-4: B.poly(m, [F.p(cur, 0, za), F.p(a, 0, za), F.p(a, 0, zb), F.p(cur, 0, zb)])
            cur = max(cur, b)
        if L > cur + 1e-4: B.poly(m, [F.p(cur, 0, za), F.p(L, 0, za), F.p(L, 0, zb), F.p(cur, 0, zb)])
    for a, b, zb, zt in ops:
        B.poly(m, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(a, -d, zt), F.p(a, 0, zt)])
        B.poly(m, [F.p(b, -d, zb), F.p(b, 0, zb), F.p(b, 0, zt), F.p(b, -d, zt)])
        B.poly(m, [F.p(a, 0, zt), F.p(a, -d, zt), F.p(b, -d, zt), F.p(b, 0, zt)])
        B.poly(m, [F.p(a, -d, zb), F.p(a, 0, zb), F.p(b, 0, zb), F.p(b, -d, zb)])


def _sash(B, F, a, b, zb, zt, d=0.32, nx=3, ny=4):
    """Double-hung 12/12 sash in the reveal: glass, frame, meeting rail, muntins, sill, brick flat arch."""
    g = -d + 0.08
    B.poly("c_glass", [F.p(a, g - 0.02, zb), F.p(b, g - 0.02, zb), F.p(b, g - 0.02, zt), F.p(a, g - 0.02, zt)])
    t = 0.07; s = K + "sash"
    B.fbox(s, F, a, b, g - 0.03, g + 0.03, zb, zb + t + 0.03); B.fbox(s, F, a, b, g - 0.03, g + 0.03, zt - t, zt)
    B.fbox(s, F, a, a + t, g - 0.03, g + 0.03, zb, zt); B.fbox(s, F, b - t, b, g - 0.03, g + 0.03, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(s, F, a, b, g - 0.01, g + 0.05, zm - 0.035, zm + 0.035)
    for half, (h0, h1) in enumerate(((zb + t + 0.03, zm - 0.035), (zm + 0.035, zt - t))):
        dd = g + (0.03 if half == 0 else -0.01)
        for i in range(1, nx):
            x = a + t + (b - a - 2 * t) * i / nx
            B.fbox(K + "muntin", F, x - 0.015, x + 0.015, dd - 0.015, dd + 0.015, h0, h1)
        for j in range(1, ny // 2 + (0 if ny % 2 == 0 else 1)):
            pass
        for j in range(1, 2):
            z = h0 + (h1 - h0) * j / 2
            B.fbox(K + "muntin", F, a + t, b - t, dd - 0.015, dd + 0.015, z - 0.015, z + 0.015)
    B.fbox("c_lime", F, a - 0.06, b + 0.06, -0.06, 0.07, zb - 0.1, zb)                  # stone sill
    B.fbox(K + "arch", F, a - 0.14, b + 0.14, -0.01, 0.025, zt, zt + 0.34)              # flat gauged-brick arch
    B.fbox(K + "arch", F, (a + b) / 2 - 0.09, (a + b) / 2 + 0.09, 0.0, 0.035, zt + 0.02, zt + 0.36)   # keystone


def _door(B, F, a, b, zb, zt):
    d = 0.32
    B.fbox(K + "door", F, a, b, -d, -d + 0.06, zb, zt - 0.55)
    for k in range(2):                                                                   # raised panels
        for j in range(3):
            pa = a + 0.1 + k * (b - a - 0.2) / 2 + 0.06; pb = a + 0.1 + (k + 1) * (b - a - 0.2) / 2 - 0.06
            h0 = zb + 0.15 + j * (zt - 0.55 - zb - 0.3) / 3 + 0.06; h1 = zb + 0.15 + (j + 1) * (zt - 0.55 - zb - 0.3) / 3 - 0.06
            B.fbox(K + "door", F, pa, pb, -d + 0.06, -d + 0.09, h0, h1)
    B.poly("c_glass", [F.p(a, -d + 0.05, zt - 0.5), F.p(b, -d + 0.05, zt - 0.5), F.p(b, -d + 0.05, zt), F.p(a, -d + 0.05, zt)])
    B.fbox(K + "sash", F, a, b, -d + 0.04, -d + 0.1, zt - 0.55, zt - 0.47)
    for i in range(1, 4):
        x = a + (b - a) * i / 4; B.fbox(K + "muntin", F, x - 0.015, x + 0.015, -d + 0.05, -d + 0.09, zt - 0.5, zt)
    w = "c_white"                                                                        # pilastered doorcase + entablature
    B.fbox(w, F, a - 0.32, a, 0.0, 0.12, zb, zt + 0.05); B.fbox(w, F, b, b + 0.32, 0.0, 0.12, zb, zt + 0.05)
    B.fbox(w, F, a - 0.36, a + 0.04, 0.0, 0.16, zb, zb + 0.25); B.fbox(w, F, b - 0.04, b + 0.36, 0.0, 0.16, zb, zb + 0.25)
    B.fbox(w, F, a - 0.36, b + 0.36, 0.0, 0.14, zt + 0.05, zt + 0.4)
    B.fbox(w, F, a - 0.5, b + 0.5, 0.0, 0.3, zt + 0.4, zt + 0.55)
    B.fbox(w, F, a - 0.42, b + 0.42, 0.0, 0.22, zt + 0.55, zt + 0.62)
    for k in range(3):                                                                   # granite steps
        B.fbox("g_curb", F, a - 0.55, b + 0.55, 0.0, 0.38 * (3 - k), 0.2 * k, 0.2 * (k + 1))


def build(B, r, P, He, Ht):
    # oriented rectangle fit along the longest edge of the outline
    n = len(P); best = max(range(n), key=lambda i: math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    ax, ay = P[(best + 1) % n][0] - P[best][0], P[(best + 1) % n][1] - P[best][1]; l = math.hypot(ax, ay); ex = (ax / l, ay / l)
    ey = (-ex[1], ex[0])
    us = [p[0] * ex[0] + p[1] * ex[1] for p in P]; vs = [p[0] * ey[0] + p[1] * ey[1] for p in P]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    W = lambda u, v: (ex[0] * u + ey[0] * v, ex[1] * u + ey[1] * v)
    C = [W(u0, v0), W(u1, v0), W(u1, v1), W(u0, v1)]                                     # CCW
    Lu, Lv = u1 - u0, v1 - v0
    long_s = Lu >= Lv
    if not long_s:                                                                       # rotate so C[0]->C[1] is long
        C = C[1:] + C[:1]; Lu, Lv = Lv, Lu
    wall = K + "brick"
    z1 = 0.65; rows = [(1.25, 3.05), (4.05, 5.85), (6.75, 8.3)]
    zA, iA = He + 3.4, 1.6                                                               # gambrel break
    zD, iD = He + 5.6, 4.3                                                               # roof deck
    if iD * 2 > Lv - 2.5: iD = Lv / 2 - 1.25
    for e in range(4):
        F, L = Frame.between(C[e], C[(e + 1) % 4])
        longside = e in (0, 2)
        ops, wins, doors = [], [], []
        if longside:
            nb = 10; bay = L / nb
            for i in range(nb):
                c = (i + 0.5) * bay
                for ri, (zb, zt) in enumerate(rows):
                    if ri == 0 and i in (2, nb - 3):
                        doors.append((c - 0.62, c + 0.62, z1, 3.25)); continue
                    wins.append((c - 0.52, c + 0.52, zb, zt))
        else:
            for c in (L / 2 - 1.7, L / 2 + 1.7):
                for zb, zt in rows: wins.append((c - 0.5, c + 0.5, zb, zt))
        ops = wins + doors
        _wall(B, wall, F, L, z1, He, ops)
        B.fbox("g_curb", F, -0.08, L + 0.08, -0.3, 0.08, -0.2, z1)                      # granite water table
        B.fbox("c_lime", F, -0.1, L + 0.1, -0.3, 0.1, z1 - 0.06, z1 + 0.02)
        for zb_ in (3.55, 6.35):                                                          # brick belt courses
            cut = [(a, b) for a, b, zb, zt in ops if zb < zb_ + 0.1 and zt > zb_ - 0.1]
            cur = -0.04
            for a, b in sorted(cut) + [(L + 0.04, L + 0.04)]:
                if a > cur: B.fbox(wall, F, cur, a, 0.0, 0.05, zb_ - 0.08, zb_ + 0.1)
                cur = max(cur, b)
        for w_ in wins: _sash(B, F, *w_)
        for d_ in doors: _door(B, F, *d_)
        if longside:                                                                     # modillion cornice
            B.fbox("c_white", F, -0.2, L + 0.2, -0.05, 0.06, He - 0.55, He - 0.25)
            B.fbox("c_white", F, -0.3, L + 0.3, -0.05, 0.18, He - 0.25, He - 0.15)
            B.hexa("c_white", [F.p(-0.4, 0.55, He - 0.05), F.p(L + 0.4, 0.55, He - 0.05), F.p(L + 0.4, -0.05, He - 0.05), F.p(-0.4, -0.05, He - 0.05),
                               F.p(-0.4, 0.62, He + 0.12), F.p(L + 0.4, 0.62, He + 0.12), F.p(L + 0.4, -0.05, He + 0.25), F.p(-0.4, -0.05, He + 0.25)])
            B.fbox("c_white", F, -0.3, L + 0.3, -0.05, 0.42, He - 0.15, He - 0.05)
            s = 0.1
            while s < L - 0.05:
                B.fbox(K + "brkt", F, s, s + 0.11, 0.1, 0.4, He - 0.15 - 0.12, He - 0.15); s += 0.5
            # gambrel roof slopes (slate) + copper-capped break
            B.poly("c_slate", [F.p(-0.4, 0.6, He + 0.1), F.p(L + 0.4, 0.6, He + 0.1), F.p(L + 0.4, -iA, zA), F.p(-0.4, -iA, zA)])
            B.poly("c_slate", [F.p(-0.4, -iA, zA), F.p(L + 0.4, -iA, zA), F.p(L + 0.4, -iD, zD), F.p(-0.4, -iD, zD)])
            B.beam("c_copper", F.p(-0.4, -iA, zA + 0.03), F.p(L + 0.4, -iA, zA + 0.03), 0.18, 0.08)
            # gabled dormers on the lower slope
            for i in range(nb):
                if i in (2, nb - 3): continue
                c = (i + 0.5) * bay; w = 1.25; df = -0.55; db = -iA - 0.2
                zfb = He + 0.2; zr = He + 2.35; zp = zr + 0.55
                B.fbox("c_white", F, c - w / 2, c + w / 2, db, df, zfb, zr)
                B.poly("c_glass", [F.p(c - 0.38, df + 0.01, zfb + 0.55), F.p(c + 0.38, df + 0.01, zfb + 0.55), F.p(c + 0.38, df + 0.01, zr - 0.22), F.p(c - 0.38, df + 0.01, zr - 0.22)])
                B.fbox(K + "sash", F, c - 0.45, c + 0.45, df, df + 0.05, zfb + 0.47, zfb + 0.57)
                B.fbox(K + "sash", F, c - 0.45, c + 0.45, df, df + 0.05, zr - 0.25, zr - 0.17)
                for x in (c - 0.45, c + 0.38): B.fbox(K + "sash", F, x, x + 0.07, df, df + 0.05, zfb + 0.5, zr - 0.2)
                B.fbox(K + "muntin", F, c - 0.015, c + 0.015, df, df + 0.03, zfb + 0.55, zr - 0.22)
                B.fbox(K + "muntin", F, c - 0.38, c + 0.38, df, df + 0.03, (zfb + zr) / 2 + 0.15, (zfb + zr) / 2 + 0.18)
                for sd in (-1, 1):                                                       # dormer roof planes
                    xo = c + sd * (w / 2 + 0.12)
                    pts = [F.p(c, df + 0.15, zp), F.p(xo, df + 0.15, zr - 0.08), F.p(xo, db, zr - 0.08), F.p(c, db, zp)]
                    B.hexa("c_slate", pts + [(q[0], q[1], q[2] + 0.07) for q in pts] if sd < 0 else
                           [pts[1], pts[0], pts[3], pts[2]] + [(q[0], q[1], q[2] + 0.07) for q in (pts[1], pts[0], pts[3], pts[2])])
                B.poly("c_white", [F.p(c - w / 2, df + 0.02, zr), F.p(c + w / 2, df + 0.02, zr), F.p(c, df + 0.02, zp - 0.05)])
                B.fbox("c_white", F, c - w / 2 - 0.08, c + w / 2 + 0.08, df, df + 0.1, zr - 0.1, zr)
        else:                                                                            # gambrel end wall
            g = [F.p(0, 0, He), F.p(L, 0, He), F.p(L - iA, 0, zA), F.p(L - iD, 0, zD), F.p(iD, 0, zD), F.p(iA, 0, zA)]
            B.poly(wall, g)
            for a_, b_, za, zb_ in ((0, iA, He, zA), (iA, iD, zA, zD)):                 # raking verge boards
                B.beam("c_white", F.p(a_ - 0.25, 0.12, za + 0.05), F.p(b_, 0.12, zb_ + 0.05), 0.24, 0.2)
                B.beam("c_white", F.p(L - a_ + 0.25, 0.12, za + 0.05), F.p(L - b_, 0.12, zb_ + 0.05), 0.24, 0.2)
            B.fbox("c_white", F, iD - 0.1, L - iD + 0.1, 0.0, 0.18, zD - 0.05, zD + 0.12)
            for c in (L / 2 - 1.0, L / 2 + 1.0):                                        # attic windows
                _wall_ops = (c - 0.4, c + 0.4, zA - 1.6, zA - 0.3)
                B.fbox("c_glass", F, c - 0.4, c + 0.4, -0.05, 0.02, zA - 1.6, zA - 0.3)
                B.fbox(K + "sash", F, c - 0.48, c + 0.48, 0.0, 0.06, zA - 1.68, zA - 1.6)
                B.fbox(K + "sash", F, c - 0.48, c + 0.48, 0.0, 0.06, zA - 0.3, zA - 0.22)
                for x in (c - 0.48, c + 0.4): B.fbox(K + "sash", F, x, x + 0.08, 0.0, 0.06, zA - 1.6, zA - 0.3)
                B.fbox(K + "muntin", F, c - 0.015, c + 0.015, 0.0, 0.04, zA - 1.6, zA - 0.3)
                B.fbox(K + "muntin", F, c - 0.4, c + 0.4, 0.0, 0.04, zA - 0.97, zA - 0.93)
                B.fbox(K + "arch", F, c - 0.55, c + 0.55, 0.0, 0.03, zA - 0.22, zA + 0.08)
                B.fbox("c_lime", F, c - 0.5, c + 0.5, 0.0, 0.08, zA - 1.78, zA - 1.68)
            for c in (2.2, L - 2.2):                                                     # paired end chimneys
                B.fbox(wall, F, c - 0.75, c + 0.75, -0.95, 0.06, He, Ht - 0.4)
                B.fbox(wall, F, c - 0.85, c + 0.85, -1.05, 0.16, Ht - 0.7, Ht - 0.55)
                B.fbox("c_lime", F, c - 0.88, c + 0.88, -1.08, 0.19, Ht - 0.4, Ht - 0.25)
                B.fbox(wall, F, c - 0.7, c + 0.7, -0.9, 0.01, Ht - 0.55, Ht - 0.4)
                for k in (-0.35, 0.35): B.cyl("c_terracotta", *F.p(c + k, -0.45, 0)[:2], 0.12, Ht - 0.25, Ht, seg=8)
    # roof deck + balustraded roof walk
    F0, L0 = Frame.between(C[0], C[1])
    D = [F0.p(-0.4, -iD, zD), F0.p(L0 + 0.4, -iD, zD), F0.p(L0 + 0.4, -(Lv - iD), zD), F0.p(-0.4, -(Lv - iD), zD)]
    B.poly("c_slate", D)
    zb0, zb1 = zD + 0.1, zD + 0.95
    R = [F0.p(1.2, -iD - 0.25, 0), F0.p(L0 - 1.2, -iD - 0.25, 0), F0.p(L0 - 1.2, -(Lv - iD) + 0.25, 0), F0.p(1.2, -(Lv - iD) + 0.25, 0)]
    for i in range(4):
        a, b = R[i], R[(i + 1) % 4]
        B.beam(K + "bal", (a[0], a[1], zD + 0.05), (b[0], b[1], zD + 0.05), 0.16, 0.12)
        B.beam("c_white", (a[0], a[1], zb1), (b[0], b[1], zb1), 0.2, 0.1)
        B.box("c_white", a[0] - 0.13, a[0] + 0.13, a[1] - 0.13, a[1] + 0.13, zD, zb1 + 0.2)
        Ls = math.hypot(b[0] - a[0], b[1] - a[1]); nbal = int(Ls / 0.28)
        for j in range(1, nbal):
            x = a[0] + (b[0] - a[0]) * j / nbal; y = a[1] + (b[1] - a[1]) * j / nbal
            B.cyl(K + "bal", x, y, 0.045, zD + 0.11, zb1 - 0.05, seg=6, r_top=0.03)
