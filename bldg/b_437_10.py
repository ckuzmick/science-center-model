"""437-10: Harvard Kennedy School complex (Littauer / Belfer / Rubenstein wings, JFK St & Eliot St).
Post-modern neo-Georgian: diagonal brick wings, five storeys, red brick with limestone water table, belt courses
and window heads, deep-set punched windows with dark green frames and 2x3 muntins, arched ground-floor openings,
stone cornice, low hipped slate roof (top only ~1.7 m above eave) with copper hip rolls, chimneys and rooftop plant."""
from sc_lib import *
import sc_site

WALL = "c_brick1"
LIME = "c_lime"
FR = "b437_10_frame"
MU = "b437_10_muntin"


def materials(M):
    M[FR] = mat_paint(FR, (0.05, 0.10, 0.08), rough=0.4)
    M[MU] = mat_paint(MU, (0.06, 0.11, 0.09), rough=0.4)
    M["b437_10_cornice"] = mat_paint("b437_10_cornice", (0.62, 0.59, 0.53), rough=0.6)
    M["b437_10_metal"] = mat_paint("b437_10_metal", (0.32, 0.33, 0.33), rough=0.5, metallic=0.5)
    M["b437_10_inner"] = mat_flat("b437_10_inner", (0.04, 0.035, 0.03))


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _window(B, F, a, b, zb, zt, arch=False):
    d = 0.28
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(LIME, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.fbox("b437_10_inner", F, a, b, -d - 0.6, -d - 0.55, zb, zt)
    t = 0.08
    B.fbox(FR, F, a, b, -d - 0.01, -d + 0.07, zb, zb + t); B.fbox(FR, F, a, b, -d - 0.01, -d + 0.07, zt - t, zt)
    B.fbox(FR, F, a, a + t, -d - 0.01, -d + 0.07, zb, zt); B.fbox(FR, F, b - t, b, -d - 0.01, -d + 0.07, zb, zt)
    zm = zb + (zt - zb) * 0.62
    B.fbox(FR, F, a, b, -d, -d + 0.09, zm - 0.04, zm + 0.04)                          # transom rail
    c = (a + b) / 2
    B.fbox(FR, F, c - 0.035, c + 0.035, -d, -d + 0.08, zb, zt)                        # mullion
    for s in (a + (b - a) / 4, a + 3 * (b - a) / 4):
        B.fbox(MU, F, s - 0.014, s + 0.014, -d, -d + 0.04, zm, zt)
    B.fbox(MU, F, a, b, -d, -d + 0.04, (zm + zt) / 2 - 0.014, (zm + zt) / 2 + 0.014)
    B.fbox(LIME, F, a - 0.12, b + 0.12, -0.03, 0.08, zb - 0.12, zb)                    # stone sill
    if arch:                                                                           # round-headed ground-floor opening: stone voussoir band
        n = 8; r = (b - a) / 2
        for k in range(n):
            t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
            p0 = (c + r * math.cos(t0), zt + r * math.sin(t0)); p1 = (c + r * math.cos(t1), zt + r * math.sin(t1))
            B.poly("c_glass", [F.p(c, -d, zt), F.p(p0[0], -d, p0[1]), F.p(p1[0], -d, p1[1])])
            q0 = (c + (r + 0.35) * math.cos(t0), zt + (r + 0.35) * math.sin(t0)); q1 = (c + (r + 0.35) * math.cos(t1), zt + (r + 0.35) * math.sin(t1))
            B.poly(LIME, [F.p(p0[0], 0.03, p0[1]), F.p(q0[0], 0.03, q0[1]), F.p(q1[0], 0.03, q1[1]), F.p(p1[0], 0.03, p1[1])])
            B.poly(WALL, [F.p(p0[0], 0, p0[1]), F.p(p1[0], 0, p1[1]), F.p(p1[0], -d, p1[1]), F.p(p0[0], -d, p0[1])])
            B.fbox(MU, F, (p0[0] + c) / 2 - 0.015, (p0[0] + c) / 2 + 0.015, -d, -d + 0.04, zt, zt + 0.02)
        B.fbox(FR, F, c - r, c + r, -d, -d + 0.07, zt, zt + 0.06)
    else:                                                                              # flat stone lintel w/ keystone
        B.fbox(LIME, F, a - 0.15, b + 0.15, -0.01, 0.04, zt, zt + 0.3)
        B.fbox(LIME, F, c - 0.13, c + 0.13, 0.0, 0.08, zt - 0.04, zt + 0.36)


def _wall(B, F, L, z0, z1, cols, zb, zt, arch=False):
    ztop = zt + ((cols[0][1] - cols[0][0]) / 2 if (arch and cols) else 0)
    B.poly(WALL, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, zb), F.p(0, 0, zb)])
    if arch:
        # wall around round heads: fill spandrels between arcs as polygons per bay
        B.poly(WALL, [F.p(0, 0, ztop + 0.0), F.p(L, 0, ztop), F.p(L, 0, z1), F.p(0, 0, z1)])
    else:
        B.poly(WALL, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, z1), F.p(0, 0, z1)])
    cur = 0.0
    for a, b in cols:
        if a > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, ztop if arch else zt), F.p(cur, 0, ztop if arch else zt)])
        if arch:
            c, r = (a + b) / 2, (b - a) / 2; n = 8
            for k in range(n):
                t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
                p0 = (c + r * math.cos(t0), zt + r * math.sin(t0)); p1 = (c + r * math.cos(t1), zt + r * math.sin(t1))
                side = b if k < n // 2 else a
                B.poly(WALL, [F.p(p1[0], 0, p1[1]), F.p(p0[0], 0, p0[1]), F.p(p0[0], 0, ztop), F.p(p1[0], 0, ztop)])
        _window(B, F, a, b, zb, zt, arch); cur = b
    if L > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, ztop if arch else zt), F.p(cur, 0, ztop if arch else zt)])


def _cornice(B, F, L, He):
    cm = "b437_10_cornice"
    B.fbox(LIME, F, -0.05, L + 0.05, 0.0, 0.08, He - 0.9, He - 0.6)
    B.fbox(cm, F, -0.10, L + 0.10, 0.0, 0.2, He - 0.45, He - 0.3)
    B.fbox(cm, F, -0.25, L + 0.25, 0.0, 0.55, He - 0.18, He + 0.04)
    B.fbox(cm, F, -0.3, L + 0.3, 0.0, 0.65, He + 0.04, He + 0.14)
    n = int(L / 0.7)
    for i in range(n):
        s = (i + 0.5) * L / n
        B.fbox(MU.replace("muntin", "cornice"), F, s - 0.08, s + 0.08, 0.15, 0.5, He - 0.3, He - 0.18)


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify(r["p"], tol=0.5))
    n = len(P)
    bay, ww = 3.1, 1.5
    rows = [(0.0, 4.4, 1.0, 3.0, True)]
    z = 4.4
    while z + 3.6 <= He - 0.3:
        rows.append((z, z + 3.6, z + 0.9, z + 3.0, False)); z += 3.6
    rows[-1] = (rows[-1][0], He, rows[-1][2], rows[-1][3], False)
    edges = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.05: edges.append((i, F, L))
    for (i, F, L) in edges:
        if L < 3.6:
            B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
            B.fbox("b437_10_cornice", F, -0.02, L + 0.02, 0.0, 0.4, He - 0.3, He + 0.1)
            continue
        nb = max(1, int((L - 1.0) // bay)); margin = (L - nb * bay) / 2
        cols = [(margin + k * bay + (bay - ww) / 2, margin + k * bay + (bay + ww) / 2) for k in range(nb)]
        for (z0, z1, zb, zt, arch) in rows:
            _wall(B, F, L, z0, z1, cols, zb, zt, arch)
        B.fbox("g_curb", F, -0.06, L + 0.06, 0.0, 0.09, 0.0, 0.7)                      # granite base
        B.fbox(LIME, F, -0.05, L + 0.05, 0.0, 0.12, 4.25, 4.6)                         # belt over ground floor
        B.fbox(LIME, F, -0.03, L + 0.03, 0.0, 0.06, 8.0 - 0.1, 8.0 + 0.05)             # sill course
        if L > 9:                                                                      # brick pilaster strips at ends
            for s0 in (0.0, L - 0.6):
                B.fbox(WALL, F, s0, s0 + 0.6, 0.0, 0.1, 4.6, He - 0.9)
        _cornice(B, F, L, He)
        if L > 20:                                                                     # entrance with canopy mid-wall
            c = L / 2
            B.fbox("b437_10_metal", F, c - 2.2, c + 2.2, 0.0, 1.8, 3.9, 4.1)
            for sg in (-1, 1):
                B.pipe("b437_10_metal", F.p(c + sg * 2.0, 1.7, 4.0), F.p(c + sg * 2.0, 0.0, 5.0), 0.03, seg=6)
            for k in range(3):
                B.fbox("g_curb", F, c - 1.8, c + 1.8, 0.0, 0.35 * (3 - k) + 0.1, 0.15 * k, 0.15 * (k + 1))
    # low hipped slate roof
    t = sc_site.hip_roof(B, sc_site.simplify(P, tol=1.2), He + 0.14, max(1.2, Ht - He - 0.14), m="c_slate", pitch=26.0)
    # chimneys + rooftop mechanical units on the long wings
    big = sorted(edges, key=lambda e: -e[2])[:6]
    for k, (i, F, L) in enumerate(big):
        x, y, _ = F.p(L * 0.3, -max(1.0, t * 0.9), 0)
        ang = math.atan2(F.t[1], F.t[0])
        sc_site.chimney(B, x, y, He, Ht + 1.6, WALL, ang)
        if k < 3:
            x, y, _ = F.p(L * 0.65, -max(1.0, t * 0.95), 0)
            B.box("b437_10_metal", x - 1.2, x + 1.2, y - 0.8, y + 0.8, Ht - 0.6, Ht + 1.0)
            B.cyl("b437_10_metal", x, y, 0.45, Ht + 1.0, Ht + 1.25, seg=14)
