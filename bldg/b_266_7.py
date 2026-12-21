"""266-7: Mallinckrodt Laboratory (Harvard Chemistry, 12 Oxford St, Coolidge Shepley Bulfinch & Abbott 1927) - modelled as a
Georgian-Revival red-brick lab block on its double-H plan: granite water table, limestone base course and belt courses,
12-over-12 double-hung sash in deep brick reveals with limestone sills and splayed keystoned lintels, small square attic
windows, convex-corner limestone quoins, modillioned limestone cornice, balustraded parapet, giant Ionic-pilastered
pedimented frontispiece with entrance on the Oxford Street (east) front, flat roof with brick mechanical penthouse and fume stacks."""
from sc_lib import *
import math
import sc_site

K = "b266_7_"
W = "c_brick1"
Z_WT = 1.1           # granite water table top
Z_B1 = 5.0           # ground floor belt course
Z_AT = 13.6          # attic belt
Z_CO = 16.0          # cornice base
ROWS = [(1.8, 4.2, "g"), (5.9, 8.6, "u"), (9.8, 12.5, "u"), (14.1, 15.3, "a")]


def materials(M):
    M[K + "stone"] = mat_concrete(K + "stone", (0.68, 0.64, 0.56), joint_u=1.2, joint_v=0.45, rough=0.8, stain=0.35, speck=0.1)
    M[K + "trim"] = mat_concrete(K + "trim", (0.72, 0.68, 0.60), rough=0.75, stain=0.3, speck=0.08)
    M[K + "sash"] = mat_paint(K + "sash", (0.72, 0.71, 0.67), rough=0.4, dirt=0.15)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.72, 0.71, 0.67), rough=0.4, dirt=0.1)
    M[K + "baluster"] = mat_concrete(K + "baluster", (0.72, 0.68, 0.60), rough=0.75, stain=0.3, speck=0.05)
    M[K + "modillion"] = mat_concrete(K + "modillion", (0.72, 0.68, 0.60), rough=0.75, stain=0.25, speck=0.05)
    M[K + "door"] = mat_paint(K + "door", (0.03, 0.05, 0.035), rough=0.35)
    M[K + "louver"] = mat_paint(K + "louver", (0.25, 0.25, 0.24), rough=0.5, metallic=0.4)
    M[K + "stack"] = mat_paint(K + "stack", (0.45, 0.45, 0.44), rough=0.5, metallic=0.6, dirt=0.3)


def _win(B, F, a, b, zb, zt, kind):
    T, S, Mu = K + "trim", K + "sash", K + "muntin"
    d = 0.32
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(T, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; f0, f1 = -d + 0.01, -d + 0.08
    B.fbox(S, F, a, b, f0, f1, zb, zb + t); B.fbox(S, F, a, b, f0, f1, zt - t, zt)
    B.fbox(S, F, a, a + t, f0, f1, zb, zt); B.fbox(S, F, b - t, b, f0, f1, zb, zt)
    nv = 3 if kind != "a" else 2
    if kind == "a":
        nh = [0.5]
    else:
        zm = (zb + zt) / 2
        B.fbox(S, F, a, b, f0, f1 + 0.03, zm - 0.04, zm + 0.04)                 # meeting rail
        nh = [k / 8 for k in range(1, 8) if k != 4]
    for k in range(1, nv):
        s_ = a + (b - a) * k / nv
        B.fbox(Mu, F, s_ - 0.016, s_ + 0.016, f0, f0 + 0.04, zb, zt)
    for f in nh:
        z_ = zb + (zt - zb) * f
        B.fbox(Mu, F, a, b, f0, f0 + 0.04, z_ - 0.016, z_ + 0.016)
    B.fbox(T, F, a - 0.1, b + 0.1, -0.02, 0.09, zb - 0.14, zb)                      # sill
    if kind != "a":                                                                 # splayed lintel + keystone
        B.hexa(T, [F.p(a, -0.01, zt), F.p(b, -0.01, zt), F.p(b, 0.03, zt), F.p(a, 0.03, zt),
                   F.p(a - 0.18, -0.01, zt + 0.42), F.p(b + 0.18, -0.01, zt + 0.42), F.p(b + 0.18, 0.03, zt + 0.42), F.p(a - 0.18, 0.03, zt + 0.42)])
        c = (a + b) / 2
        B.hexa(T, [F.p(c - 0.13, 0, zt - 0.06), F.p(c + 0.13, 0, zt - 0.06), F.p(c + 0.13, 0.08, zt - 0.06), F.p(c - 0.13, 0.08, zt - 0.06),
                   F.p(c - 0.19, 0, zt + 0.5), F.p(c + 0.19, 0, zt + 0.5), F.p(c + 0.19, 0.08, zt + 0.5), F.p(c - 0.19, 0.08, zt + 0.5)])


def _wall(B, F, L, cols, skip_rows=()):
    """Brick wall for one edge with window columns cols=[(a,b)], z from Z_WT to Z_CO."""
    zs = [Z_WT]
    rows = [r for i, r in enumerate(ROWS) if i not in skip_rows]
    for zb, zt, _ in rows: zs += [zb, zt]
    zs.append(Z_CO)
    for j in range(0, len(zs) - 1, 2):
        B.poly(W, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for zb, zt, kind in rows:
        cur = 0.0
        for a, b in cols:
            aa, bb = (a + 0.12, b - 0.12) if kind == "a" else (a, b)
            if aa > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(aa, 0, zb), F.p(aa, 0, zt), F.p(cur, 0, zt)])
            _win(B, F, aa, bb, zb, zt, kind); cur = bb
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])


def _ring_band(B, m, P, d0, d1, z0, z1):
    """Continuous projecting band around the polygon (mitred at corners)."""
    n = len(P)
    def off(i, d):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        n1 = Vector((b[1] - a[1], -(b[0] - a[0]))).normalized(); n2 = Vector((c[1] - b[1], -(c[0] - b[0]))).normalized()
        bis = n1 + n2
        if bis.length < 1e-6: bis = n1
        bis.normalize(); k = d / max(0.3, bis.dot(n1))
        return (b[0] + bis.x * k, b[1] + bis.y * k)
    outer = [off(i, d1) for i in range(n)]; inner = [off(i, d0) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        B.poly(m, [(*outer[i], z0), (*outer[j], z0), (*outer[j], z1), (*outer[i], z1)])
        B.poly(m, [(*outer[i], z1), (*outer[j], z1), (*inner[j], z1), (*inner[i], z1)])
        B.poly(m, [(*inner[i], z0), (*inner[j], z0), (*outer[j], z0), (*outer[i], z0)])


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    n = len(P)
    T = K + "trim"
    # frontispiece edge: longest edge facing east (Oxford St)
    best, bi = 0, -1
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L > 8 and (b[1] - a[1]) > 0.9 * L and L > best: best, bi = L, i
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        # granite water table + base
        B.poly("g_curb", [F.p(0, 0.0, 0), F.p(L, 0.0, 0), F.p(L, 0.0, Z_WT), F.p(0, 0.0, Z_WT)])
        if L < 2.6:
            B.poly(W, [F.p(0, 0, Z_WT), F.p(L, 0, Z_WT), F.p(L, 0, Z_CO), F.p(0, 0, Z_CO)]); continue
        bay = 3.3; nb = max(1, int((L - 0.8) // bay)); mg = (L - nb * bay) / 2
        cols = [(mg + k * bay + bay / 2 - 0.72, mg + k * bay + bay / 2 + 0.72) for k in range(nb)]
        if i == bi:
            c = L / 2
            cols = [cw for cw in cols if abs((cw[0] + cw[1]) / 2 - c) > 2.2]
            # frontispiece: centre bays between giant pilasters
            cols_c = [(c - 3.4, c - 2.2), (c - 0.6, c + 0.6), (c + 2.2, c + 3.4)]
            cols = sorted(cols + cols_c)
            _wall(B, F, L, cols)
            # entrance door replaces centre ground-floor window: cover it
            B.fbox(T, F, c - 1.25, c + 1.25, -0.05, 0.18, Z_WT, 4.6)
            B.fbox(K + "door", F, c - 0.8, c + 0.8, 0.1, 0.2, Z_WT, 3.6)
            B.fbox(K + "muntin", F, c - 0.03, c + 0.03, 0.2, 0.23, Z_WT, 3.6)
            B.fbox("c_glass", F, c - 0.8, c + 0.8, 0.1, 0.21, 3.7, 4.35)
            B.fbox(T, F, c - 1.55, c + 1.55, 0.0, 0.45, 4.6, 4.95)                  # door cornice
            for k in range(4): B.fbox("g_curb", F, c - 2.2, c + 2.2, 0.0, 0.4 * (4 - k) + 0.2, 0.0 + 0.0, Z_WT * (k + 1) / 4)
            for s_ in (c - 4.3, c - 1.45, c + 1.45, c + 4.3):                        # giant Ionic pilasters
                B.fbox(T, F, s_ - 0.4, s_ + 0.4, 0.0, 0.25, Z_WT, Z_WT + 0.5)
                B.fbox(T, F, s_ - 0.32, s_ + 0.32, 0.0, 0.2, Z_WT + 0.5, Z_CO - 0.55)
                B.fbox(T, F, s_ - 0.46, s_ + 0.46, 0.0, 0.3, Z_CO - 0.55, Z_CO - 0.3)
                for e in (-0.38, 0.38): B.cyl(K + "modillion", *F.p(s_ + e, 0.22, 0)[:2], 0.12, Z_CO - 0.55, Z_CO - 0.3, seg=10)
            # pediment above cornice
            zp = Z_CO + 1.25; w_ = 5.4; hp = 2.4
            B.fbox(T, F, c - w_, c + w_, -0.2, 0.35, Z_CO + 0.9, zp)
            tri = [(c - w_, zp), (c + w_, zp), (c, zp + hp)]
            B.poly(T, [F.p(s, 0.25, z) for s, z in tri])
            B.poly(T, [F.p(s, -1.5, z) for s, z in tri[::-1]])
            for (s0, z0), (s1, z1) in ((tri[0], tri[2]), (tri[2], tri[1])):        # raking cornices
                B.hexa(T, [F.p(s0, -1.6, z0), F.p(s0, 0.45, z0), F.p(s1, 0.45, z1), F.p(s1, -1.6, z1),
                           F.p(s0, -1.6, z0 + 0.3), F.p(s0, 0.45, z0 + 0.3), F.p(s1, 0.45, z1 + 0.3), F.p(s1, -1.6, z1 + 0.3)])
            B.fbox("c_copper", F, c - 0.7, c + 0.7, 0.25, 0.3, zp + 0.5, zp + 1.3)  # oculus plaque
        else:
            _wall(B, F, L, cols)
        # convex corner quoins at edge start
        pa = P[i - 1]
        cr = (a[0] - pa[0]) * (b[1] - a[1]) - (a[1] - pa[1]) * (b[0] - a[0])
        if cr > 0 and L > 2.6:
            z = Z_WT; k = 0
            while z < Z_CO - 0.3:
                w_ = 0.75 if k % 2 == 0 else 0.45
                B.fbox(T, F, 0, w_, 0.0, 0.04, z + 0.02, z + 0.5); z += 0.52; k += 1
            Fp, Lp = Frame.between(pa, a)
            z = Z_WT; k = 0
            while z < Z_CO - 0.3 and Lp > 2.6:
                w_ = 0.45 if k % 2 == 0 else 0.75
                B.fbox(T, Fp, Lp - w_, Lp, 0.0, 0.04, z + 0.02, z + 0.5); z += 0.52; k += 1
    # belt courses, cornice, parapet
    _ring_band(B, T, P, -0.05, 0.12, Z_WT - 0.25, Z_WT + 0.05)
    _ring_band(B, T, P, -0.05, 0.08, Z_B1 - 0.2, Z_B1 + 0.15)
    _ring_band(B, T, P, -0.05, 0.08, Z_AT - 0.15, Z_AT + 0.1)
    _ring_band(B, T, P, -0.05, 0.10, Z_CO, Z_CO + 0.35)            # architrave
    _ring_band(B, T, P, -0.05, 0.05, Z_CO + 0.35, Z_CO + 0.75)     # frieze
    _ring_band(B, T, P, -0.05, 0.25, Z_CO + 0.75, Z_CO + 0.9)
    _ring_band(B, T, P, -0.05, 0.75, Z_CO + 0.9, Z_CO + 1.15)      # corona
    zr = Z_CO + 1.15
    for i in range(n):                                             # modillions under corona
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 1.2: continue
        m_ = int(L / 0.6)
        for k in range(m_):
            s = (k + 0.5) * L / m_
            B.fbox(K + "modillion", F, s - 0.07, s + 0.07, 0.25, 0.68, Z_CO + 0.75, Z_CO + 0.9)
    # roof deck
    sc_site.cap(B, "c_roofflat", P, [], zr - 0.05)
    # balustraded parapet
    zt = zr + 1.05
    _ring_band(B, T, P, -0.3, 0.05, zr, zr + 0.18)                  # plinth
    _ring_band(B, T, P, -0.3, 0.08, zt - 0.15, zt)                  # rail
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.6: continue
        npost = max(1, int(L / 3.2))
        for k in range(npost + 1):
            s = min(max(k * L / npost, 0.25), L - 0.25)
            B.fbox(T, F, s - 0.25, s + 0.25, -0.28, 0.05, zr + 0.18, zt - 0.15)
        nb = int(L / 0.28)
        for k in range(1, nb):
            s = k * L / nb
            if min(abs(s - j * L / npost) for j in range(npost + 1)) < 0.35: continue
            x, y, _ = F.p(s, -0.12, 0)
            B.cyl(K + "baluster", x, y, 0.065, zr + 0.18, zr + 0.4, seg=6, r_top=0.1)
            B.cyl(K + "baluster", x, y, 0.1, zr + 0.4, zr + 0.6, seg=6, r_top=0.05)
            B.cyl(K + "baluster", x, y, 0.05, zr + 0.6, zt - 0.15, seg=6, r_top=0.07)
    # rooftop: brick mechanical penthouse on the central spine + fume stacks
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
    x0, x1, y0, y1 = cx - 5.5, cx + 6.0, cy - 11.0, cy + 11.0
    zp = min(Ht - 1.6, zr + 4.6)
    B.box(W, x0, x1, y0, y1, zr, zp)
    B.box(T, x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, zp, zp + 0.3)
    B.box("c_roofflat", x0, x1, y0, y1, zp + 0.3, zp + 0.32)
    for Fq, Lq in rect_frames(x0, x1, y0, y1).values():
        nl = int(Lq // 4.0)
        for k in range(nl):
            s = (k + 0.5) * Lq / nl
            B.fbox(K + "louver", Fq, s - 0.9, s + 0.9, 0.0, 0.06, zr + 1.2, zr + 3.4)
            for j in range(9):
                zz = zr + 1.3 + j * 0.23
                B.fbox(K + "louver", Fq, s - 0.85, s + 0.85, 0.06, 0.12, zz, zz + 0.05)
    for k, (sx, sy) in enumerate([(cx - 3.5, y0 + 2), (cx - 3.5, y1 - 2), (cx + 4, y0 + 2), (cx + 4, y1 - 2),
                                  (cx, cy - 25), (cx, cy + 25), (cx - 2, cy), (cx + 2, cy)]):
        zb = zp + 0.32 if (x0 < sx < x1 and y0 < sy < y1) else zr
        B.cyl(K + "stack", sx, sy, 0.35, zb, Ht, seg=16)
        B.cyl(K + "stack", sx, sy, 0.45, Ht - 0.3, Ht - 0.15, seg=16)
    for (hx, hy) in [(cx - 8, cy - 26), (cx + 8, cy - 26), (cx - 8, cy + 26), (cx + 8, cy + 26)]:  # rooftop exhaust fans
        B.box(K + "louver", hx - 1.0, hx + 1.0, hy - 1.0, hy + 1.0, zr, zr + 1.2)
        B.cyl(K + "stack", hx, hy, 0.6, zr + 1.2, zr + 1.9, seg=16)
