"""318-5: Gannett House (1838), Harvard Law School, on Massachusetts Ave.
Greek Revival two-storey white clapboard house: gable-front temple form with a full pediment carried on
four fluted columns over a granite porch, corner pilasters, plain entablature cornice, 6/6 sash windows
with moulded casings, louvered black shutters, slate gable roof with brick chimneys."""
from sc_lib import *
import math

PFX = "b318_5_"


def materials(M):
    M.update({
        PFX + "muntin": mat_paint("B318_5_Muntin_White", (0.72, 0.71, 0.67), rough=0.4, dirt=0.12),
        PFX + "louver": mat_paint("B318_5_Shutter_Black", (0.018, 0.02, 0.018), rough=0.45, dirt=0.1),
        PFX + "col": mat_paint("B318_5_Column_White", (0.74, 0.73, 0.69), rough=0.45, dirt=0.18),
    })


def build(B, r, P, He, Ht):
    n = len(P)
    i0 = max(range(n), key=lambda i: math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    a_, b_ = P[i0], P[(i0 + 1) % n]
    L0 = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); ux, uy = (b_[0] - a_[0]) / L0, (b_[1] - a_[1]) / L0
    vx, vy = -uy, ux
    us = [p[0] * ux + p[1] * uy for p in P]; vs = [p[0] * vx + p[1] * vy for p in P]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    W2 = lambda u, v: (u * ux + v * vx, u * uy + v * vy)
    W3 = lambda u, v, z: W2(u, v) + (z,)
    vm = (v0 + v1) / 2; WW = v1 - v0
    # portico at the southern gable end (towards Mass Ave / the Yard)
    yS = (W2(u0, vm)[1], W2(u1, vm)[1])
    front_hi = yS[1] < yS[0]
    D = 2.7
    bu0, bu1 = (u0, u1 - D) if front_hi else (u0 + D, u1)
    ufr = u1 if front_hi else u0                 # pediment face
    sg = 1 if front_hi else -1                   # outward along u at the front
    wall = "c_clap3"; trim = "c_trim"; mu = PFX + "muntin"; sh = PFX + "louver"
    zp = 0.75                                    # porch / first floor level
    zr = Ht - 0.15
    ov = 0.35

    C = [W2(bu0, v0), W2(bu1, v0), W2(bu1, v1), W2(bu0, v1)]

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

    def window(F, a, b, zb, zt, shutters=True, rows=2):
        dep = 0.16
        B.poly(trim, [F.p(a, 0, zb), F.p(a, -dep, zb), F.p(a, -dep, zt), F.p(a, 0, zt)])
        B.poly(trim, [F.p(b, 0, zt), F.p(b, -dep, zt), F.p(b, -dep, zb), F.p(b, 0, zb)])
        B.poly(trim, [F.p(a, 0, zt), F.p(a, -dep, zt), F.p(b, -dep, zt), F.p(b, 0, zt)])
        B.poly(trim, [F.p(b, 0, zb), F.p(b, -dep, zb), F.p(a, -dep, zb), F.p(a, 0, zb)])
        B.poly("c_glass", [F.p(a, -dep, zb), F.p(b, -dep, zb), F.p(b, -dep, zt), F.p(a, -dep, zt)])
        t = 0.06; d0, d1 = -dep, -dep + 0.07
        B.fbox(trim, F, a, a + t, d0, d1, zb, zt); B.fbox(trim, F, b - t, b, d0, d1, zb, zt)
        B.fbox(trim, F, a, b, d0, d1, zb, zb + 0.08); B.fbox(trim, F, a, b, d0, d1, zt - 0.06, zt)
        zm = (zb + zt) / 2
        B.fbox(trim, F, a, b, d0 - 0.0, d1 + 0.02, zm - 0.035, zm + 0.035)
        for k in (1, 2):
            s = a + (b - a) * k / 3
            B.fbox(mu, F, s - 0.015, s + 0.015, d0 + 0.01, d1 - 0.01, zb, zt)
        if rows == 2:
            for za, zb2 in ((zb + 0.08, zm - 0.035), (zm + 0.035, zt - 0.06)):
                z = (za + zb2) / 2
                B.fbox(mu, F, a, b, d0 + 0.01, d1 - 0.01, z - 0.015, z + 0.015)
        # Greek Revival casing: flat boards, cap with small cornice, sill
        cw = 0.13
        B.fbox(trim, F, a - cw, a, 0.0, 0.035, zb - 0.02, zt); B.fbox(trim, F, b, b + cw, 0.0, 0.035, zb - 0.02, zt)
        B.fbox(trim, F, a - cw, b + cw, 0.0, 0.035, zt, zt + 0.2)
        B.fbox(trim, F, a - cw - 0.05, b + cw + 0.05, 0.0, 0.09, zt + 0.2, zt + 0.26)
        B.fbox(trim, F, a - cw - 0.04, b + cw + 0.04, 0.0, 0.08, zb - 0.07, zb)
        if shutters:
            w = (b - a) / 2
            for s0 in (a - cw - w - 0.02, b + cw + 0.02):
                B.fbox(sh, F, s0, s0 + w, 0.03, 0.06, zb, zt)
                z = zb + 0.12
                while z < zt - 0.1:
                    B.fbox(sh, F, s0 + 0.05, s0 + w - 0.05, 0.06, 0.08, z, z + 0.035)
                    z += 0.09

    def door(F, c, zb):
        a, b, zt = c - 0.55, c + 0.55, zb + 2.35
        B.poly(trim, [F.p(a, 0, zb), F.p(a, -0.2, zb), F.p(a, -0.2, zt), F.p(a, 0, zt)])
        B.poly(trim, [F.p(b, 0, zt), F.p(b, -0.2, zt), F.p(b, -0.2, zb), F.p(b, 0, zb)])
        B.poly(trim, [F.p(a, 0, zt), F.p(a, -0.2, zt), F.p(b, -0.2, zt), F.p(b, 0, zt)])
        B.fbox("c_door", F, a, b, -0.22, -0.18, zb, zt - 0.5)
        for s0, s1 in ((a + 0.1, c - 0.05), (c + 0.05, b - 0.1)):
            for z0, z1 in ((zb + 0.15, zb + 0.85), (zb + 0.95, zt - 0.6)):
                B.fbox("c_door", F, s0, s1, -0.18, -0.16, z0, z1)
        B.poly("c_glass", [F.p(a, -0.2, zt - 0.5), F.p(b, -0.2, zt - 0.5), F.p(b, -0.2, zt), F.p(a, -0.2, zt)])
        B.fbox(trim, F, a, b, -0.2, -0.14, zt - 0.53, zt - 0.47)
        for k in range(1, 5):
            s = a + (b - a) * k / 5
            B.fbox(mu, F, s - 0.015, s + 0.015, -0.19, -0.15, zt - 0.47, zt)
        B.fbox(trim, F, a - 0.25, a, 0.0, 0.08, zb, zt + 0.1); B.fbox(trim, F, b, b + 0.25, 0.0, 0.08, zb, zt + 0.1)
        B.fbox(trim, F, a - 0.3, b + 0.3, 0.0, 0.1, zt + 0.1, zt + 0.45)
        B.fbox(trim, F, a - 0.38, b + 0.38, 0.0, 0.18, zt + 0.45, zt + 0.55)

    z1b, z1t = zp + 0.75, zp + 2.6
    z2b, z2t = He - 2.65, He - 0.85
    # ---------------------------------------------------------------- body walls
    for k in range(4):
        F, L = Frame.between(C[k], C[(k + 1) % 4])
        is_end = k % 2 == 1
        is_front = is_end and ((k == 1) == front_hi)
        voids = []
        if is_end:
            xs = [L * 0.27, L * 0.73] if not is_front else [L * 0.2, L * 0.8]
        else:
            nb = max(2, int(round(L / 3.3)))
            xs = [L * (i + 0.5) / nb for i in range(nb)]
        ww = 0.95
        for x in xs:
            voids.append((x - ww / 2, x + ww / 2, z1b, z1t)); voids.append((x - ww / 2, x + ww / 2, z2b, z2t))
        if is_front:
            voids.append((L / 2 - 0.55, L / 2 + 0.55, zp, zp + 2.35))
            voids.append((L / 2 - 0.45, L / 2 + 0.45, z2b, z2t))
        wall_face(F, L, 0.0, He, voids)
        for x in xs:
            window(F, x - ww / 2, x + ww / 2, z1b, z1t)
            window(F, x - ww / 2, x + ww / 2, z2b, z2t)
        if is_front:
            door(F, L / 2, zp)
            window(F, L / 2 - 0.45, L / 2 + 0.45, z2b, z2t, shutters=False)
        # granite foundation, corner pilasters, entablature
        B.fbox("g_curb", F, -0.08, L + 0.08, 0.0, 0.08, -0.2, zp - 0.05)
        B.fbox(trim, F, -0.1, L + 0.1, 0.0, 0.05, zp - 0.05, zp + 0.15)
        B.fbox(trim, F, 0.0, 0.42, 0.0, 0.07, zp, He - 0.7)
        B.fbox(trim, F, L - 0.42, L, 0.0, 0.07, zp, He - 0.7)
        B.fbox(trim, F, -0.06, 0.48, 0.0, 0.11, He - 0.85, He - 0.7)
        B.fbox(trim, F, L - 0.48, L + 0.06, 0.0, 0.11, He - 0.85, He - 0.7)
        if not is_end:
            B.fbox(trim, F, -0.05, L + 0.05, 0.0, 0.06, He - 0.7, He - 0.15)       # frieze
            B.fbox(trim, F, -0.05, L + 0.05, 0.0, 0.12, He - 0.75, He - 0.68)      # architrave fillet

    # ---------------------------------------------------------------- gable walls (back end, behind portico)
    def gable_tri(uu, flip):
        pts = [W3(uu, v0, He), W3(uu, v1, He), W3(uu, vm, zr - 0.25)]
        B.poly(wall, pts if not flip else pts[::-1])

    ub = bu0 if front_hi else bu1
    uf = bu1 if front_hi else bu0
    # outward of back end is -sg; poly order: check by normal direction
    gable_tri(ub, sg > 0)
    gable_tri(uf, sg < 0)
    # back attic lunette-like small window
    Fb, Lb = Frame.between(C[3], C[0]) if front_hi else Frame.between(C[1], C[2])
    B.fbox(trim, Fb, Lb / 2 - 0.5, Lb / 2 + 0.5, 0.0, 0.08, He + 0.6, He + 1.5)
    B.fbox("c_glass", Fb, Lb / 2 - 0.38, Lb / 2 + 0.38, 0.0, 0.09, He + 0.72, He + 1.38)
    B.fbox(sh, Fb, Lb / 2 - 0.38, Lb / 2 + 0.38, 0.09, 0.11, He + 0.72, He + 1.38)
    # back gable rake trim + eave return
    for (va, za), (vb, zb) in (((v0 - 0.1, He - 0.1), (vm, zr - 0.15)), ((v1 + 0.1, He - 0.1), (vm, zr - 0.15))):
        B.beam(trim, W3(ub - sg * 0.12, va, za), W3(ub - sg * 0.12, vb, zb), w=0.18, h=0.3)

    # ---------------------------------------------------------------- portico
    up0, up1 = (uf, ufr) if sg > 0 else (ufr, uf)
    B.prism("g_curb", [W2(up0, v0 - 0.1), W2(up1, v0 - 0.1), W2(up1, v1 + 0.1), W2(up0, v1 + 0.1)], -0.2, zp)
    # steps
    for i in range(4):
        uo = ufr + sg * (0.32 * (i + 1))
        zz = zp - 0.19 * (i + 1)
        uA, uB = sorted((ufr, uo))
        B.prism("g_curb", [W2(uA, vm - 1.4), W2(uB, vm - 1.4), W2(uB, vm + 1.4), W2(uA, vm + 1.4)], -0.2, zz + 0.0)
    ucol = ufr - sg * 0.45
    zc1 = He - 0.75
    for k in range(4):
        vv = v0 + 0.45 + (WW - 0.9) * k / 3
        x, y = W2(ucol, vv)
        B.prism(trim, [W2(ucol - 0.32, vv - 0.32), W2(ucol + 0.32, vv - 0.32), W2(ucol + 0.32, vv + 0.32), W2(ucol - 0.32, vv + 0.32)], zp, zp + 0.15)
        B.cyl(PFX + "col", x, y, 0.27, zp + 0.15, zp + 0.3, seg=20)
        B.cyl(PFX + "col", x, y, 0.24, zp + 0.3, zc1 - 0.3, seg=20, r_top=0.2)
        # flutes
        for f in range(12):
            ang = 2 * math.pi * f / 12
            p = (x + 0.235 * math.cos(ang), y + 0.235 * math.sin(ang), zp + 0.35)
            q = (x + 0.197 * math.cos(ang), y + 0.197 * math.sin(ang), zc1 - 0.35)
            B.pipe(PFX + "col", p, q, 0.018, seg=4)
        B.cyl(PFX + "col", x, y, 0.22, zc1 - 0.3, zc1 - 0.18, seg=20, r_top=0.3)
        B.prism(trim, [W2(ucol - 0.34, vv - 0.34), W2(ucol + 0.34, vv - 0.34), W2(ucol + 0.34, vv + 0.34), W2(ucol - 0.34, vv + 0.34)], zc1 - 0.18, zc1)
    # entablature over columns, wrapping
    uA, uB = sorted((uf, ufr))
    B.prism(trim, [W2(uA, v0 - 0.05), W2(uB, v0 - 0.05), W2(uB, v1 + 0.05), W2(uA, v1 + 0.05)], zc1, He - 0.15, top=False, bottom=True)
    B.prism(trim, [W2(uA, v0 - 0.12), W2(uB + 0.0, v0 - 0.12), W2(uB, v1 + 0.12), W2(uA, v1 + 0.12)], zc1 - 0.02, zc1 + 0.08)
    B.poly("c_white", [W3(uA, v0, zc1 - 0.02), W3(uB, v0, zc1 - 0.02), W3(uB, v1, zc1 - 0.02), W3(uA, v1, zc1 - 0.02)][::-1])
    # pediment tympanum + horizontal cornice + raking cornices
    uped = ufr
    tri = [W3(uped, v0, He), W3(uped, v1, He), W3(uped, vm, zr - 0.3)]
    B.poly(wall, tri if sg < 0 else tri[::-1])
    Ff = Frame(*W2(uped, v1), *(W2(uped, v0)[0] - W2(uped, v1)[0], W2(uped, v0)[1] - W2(uped, v1)[1]))
    if (Ff.n[0] * ux + Ff.n[1] * uy) * sg < 0:
        Ff = Frame(*W2(uped, v0), *(W2(uped, v1)[0] - W2(uped, v0)[0], W2(uped, v1)[1] - W2(uped, v0)[1]))
    B.fbox(trim, Ff, -0.25, WW + 0.25, 0.0, 0.25, He - 0.2, He + 0.05)
    B.fbox(trim, Ff, -0.3, WW + 0.3, 0.0, 0.32, He + 0.05, He + 0.15)
    # small semicircular-ish fan vent in the tympanum
    B.fbox(trim, Ff, WW / 2 - 0.6, WW / 2 + 0.6, 0.0, 0.06, He + 1.1, He + 1.7)
    for k in range(7):
        B.fbox(sh, Ff, WW / 2 - 0.5, WW / 2 + 0.5, 0.06, 0.08, He + 1.18 + k * 0.07, He + 1.21 + k * 0.07)

    # ---------------------------------------------------------------- roof
    ua, ub2 = (bu0 - 0.3, ufr + 0.3) if sg > 0 else (ufr - 0.3, bu1 + 0.3)
    slope = (zr - He) / (WW / 2)
    ze = He - ov * slope
    for vE in (v0 - ov, v1 + ov):
        q = [W3(ua, vE, ze), W3(ub2, vE, ze), W3(ub2, vm, zr), W3(ua, vm, zr)]
        if vE > vm: q = q[::-1]
        if vE < vm: q = [q[0], q[1], q[2], q[3]]
        # ensure upward normal: (v0 side) going u+ then to ridge -> normal points to -v,+z ok
        B.poly("c_slate", q if vE < vm else [W3(ua, vE, ze), W3(ua, vm, zr), W3(ub2, vm, zr), W3(ub2, vE, ze)])
        # thickness/fascia
        zf = ze - 0.25
        B.poly(trim, [W3(ua, vE, zf), W3(ub2, vE, zf), W3(ub2, vE, ze), W3(ua, vE, ze)] if vE < vm else
               [W3(ub2, vE, zf), W3(ua, vE, zf), W3(ua, vE, ze), W3(ub2, vE, ze)])
        # soffit
        vin = v0 if vE < vm else v1
        B.poly(trim, [W3(ua, vE, zf), W3(ua, vin, zf), W3(ub2, vin, zf), W3(ub2, vE, zf)] if vE < vm else
               [W3(ub2, vE, zf), W3(ub2, vin, zf), W3(ua, vin, zf), W3(ua, vE, zf)])
        # crown moulding gutter
        B.beam(trim, W3(ua, vE + (-0.05 if vE < vm else 0.05), ze - 0.05), W3(ub2, vE + (-0.05 if vE < vm else 0.05), ze - 0.05), w=0.14, h=0.16)
    # rake boards on both gable faces + ridge cap
    for uu in (ua, ub2):
        for vE in (v0 - ov, v1 + ov):
            B.beam(trim, W3(uu, vE, ze - 0.12), W3(uu, vm, zr - 0.12), w=0.12, h=0.32)
    B.beam("c_slate", W3(ua, vm, zr + 0.02), W3(ub2, vm, zr + 0.02), w=0.22, h=0.08)
    # chimneys (one at each end of the main body, on the ridge)
    for uu in (bu0 + 2.2, bu1 - 2.2):
        x, y = W2(uu, vm + 1.0)
        z0c = He
        pts = [W2(uu - 0.4, vm + 0.7), W2(uu + 0.4, vm + 0.7), W2(uu + 0.4, vm + 1.4), W2(uu - 0.4, vm + 1.4)]
        B.prism("c_brick1", pts, z0c, zr + 1.1)
        cp = [W2(uu - 0.48, vm + 0.62), W2(uu + 0.48, vm + 0.62), W2(uu + 0.48, vm + 1.48), W2(uu - 0.48, vm + 1.48)]
        B.prism("c_brick2", cp, zr + 1.1, zr + 1.22)
        for dv in (0.88, 1.22):
            cx, cy = W2(uu, vm + dv)
            B.cyl("c_terracotta", cx, cy, 0.1, zr + 1.22, zr + 1.5, seg=10)
