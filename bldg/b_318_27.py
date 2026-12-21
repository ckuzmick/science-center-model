import sc_site_v1
"""318-27: Georgian-revival brick residential hall (Adams House area, Bow/Plympton St) with rounded corner bay,
slate hip roof, shed dormers, chimneys, modillion cornice, stone belt courses and 6-over-6 sash."""
from sc_lib import *
import random, math
import sc_site

def materials(M):
    M["b318_27_cornice"] = mat_paint("b318_27_cornice", (0.80, 0.78, 0.72), rough=0.5, dirt=0.25)
    M["b318_27_modillion"] = mat_paint("b318_27_modillion", (0.80, 0.78, 0.72), rough=0.5, dirt=0.25)
    M["b318_27_deck"] = mat_membrane("b318_27_deck")
    M["b318_27_gutter"] = mat_paint("b318_27_gutter", (0.12, 0.22, 0.17), rough=0.4, metallic=0.6, dirt=0.3)

def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]

def _inset(P, t):
    n = len(P); out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1 = (b[0] - a[0], b[1] - a[1]); l1 = math.hypot(*e1); e1 = (e1[0] / l1, e1[1] / l1)
        e2 = (c[0] - b[0], c[1] - b[1]); l2 = math.hypot(*e2); e2 = (e2[0] / l2, e2[1] / l2)
        n1 = (-e1[1], e1[0]); n2 = (-e2[1], e2[0])          # inward (left) normals for CCW
        bx, by = n1[0] + n2[0], n1[1] + n2[1]; bl = math.hypot(bx, by) or 1.0
        bx, by = bx / bl, by / bl; c_ = max(0.35, bx * n1[0] + by * n1[1])
        out.append((b[0] + bx * t / c_, b[1] + by * t / c_))
    return out

def build(B, r, P, He, Ht):
    rnd = random.Random(31827)
    P = _ccw([tuple(p) for p in P])
    wall = "c_brick2"
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        if L < 2.4:                                          # short arc / jog segments: plain brick + trim bands
            B.poly(wall, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
            B.fbox("g_curb", F, 0, L, 0.0, 0.07, 0, 0.65)
            continue
        sc_site_v1.facade(B, F, L, He - 0.9, wall, "brick", rnd, detail=True, entrance=(L > 12))
        B.poly(wall, [F.p(0, 0, He - 0.9), F.p(L, 0, He - 0.9), F.p(L, 0, He), F.p(0, 0, He)])
        # corner quoins (limestone)
        for k in range(int(He // 0.6)):
            w = 0.45 if k % 2 == 0 else 0.3
            z = k * 0.6 + 0.65
            if z + 0.5 > He - 0.9: break
            B.fbox("c_lime", F, 0, w, 0.0, 0.04, z, z + 0.5)
            B.fbox("c_lime", F, L - w, L, 0.0, 0.04, z, z + 0.5)
        # entablature: frieze, bed moulding, modillions, corona
        B.fbox("b318_27_cornice", F, -0.05, L + 0.05, 0.0, 0.08, He - 0.75, He - 0.35)
        B.fbox("b318_27_cornice", F, -0.1, L + 0.1, 0.0, 0.16, He - 0.35, He - 0.25)
        m = int(L / 0.5)
        for k in range(m):
            s = (k + 0.5) * L / m
            B.fbox("b318_27_modillion", F, s - 0.07, s + 0.07, 0.16, 0.42, He - 0.25, He - 0.12)
        B.fbox("b318_27_cornice", F, -0.3, L + 0.3, 0.0, 0.5, He - 0.12, He + 0.05)
        B.fbox("b318_27_gutter", F, -0.3, L + 0.3, 0.5, 0.62, He - 0.02, He + 0.12)
        # downpipe at the start of long walls
        if L > 8:
            B.pipe("b318_27_gutter", F.p(0.6, 0.65, He), F.p(0.6, 0.12, He - 0.3), 0.05, seg=8)
            B.pipe("b318_27_gutter", F.p(0.6, 0.12, He - 0.3), F.p(0.6, 0.12, 0.1), 0.05, seg=8)
    # roof deck under the hip (closes the eave)
    R = _ccw(sc_site.simplify(P, tol=3.0))
    rise = max(1.5, Ht - He - 0.3)
    t = 3.2; zt = He + 0.05 + t * math.tan(math.radians(42.0))
    Q = _inset(R, t)
    m_ = len(R)
    for i in range(m_):
        j = (i + 1) % m_
        B.poly("c_slate", [(R[i][0], R[i][1], He + 0.05), (R[j][0], R[j][1], He + 0.05), (Q[j][0], Q[j][1], zt), (Q[i][0], Q[i][1], zt)])
        B.pipe("c_copper", (R[i][0], R[i][1], He + 0.08), (Q[i][0], Q[i][1], zt + 0.03), 0.06, seg=6)   # copper hip rolls
    sc_site.cap(B, "c_slate", P, [], He + 0.04)
    sc_site.cap(B, "b318_27_deck", Q, [], zt)
    for i in range(m_):
        j = (i + 1) % m_
        B.pipe("c_copper", (Q[i][0], Q[i][1], zt + 0.05), (Q[j][0], Q[j][1], zt + 0.05), 0.07, seg=6)    # deck curb
    if t > 0:
        for i in range(n):
            a, b = P[i], P[(i + 1) % n]
            F, L = Frame.between(a, b)
            if L > 9 and L < 40:
                sc_site.dormers(B, F, L, He + 0.05, t, wall, "brick", rnd, pitch=42.0)
    # chimneys along the long axis
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    best = max(range(n), key=lambda i: math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    a, b = P[best], P[(best + 1) % n]
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); ux, uy = math.cos(ang), math.sin(ang)
    for k in (-8.0, 8.0):
        sc_site.chimney(B, cx + ux * k, cy + uy * k, He, Ht + 0.9, wall, ang)
    # copper-capped cupola at the centre
    sc_site.chimney  # noqa
    B.box("c_trim", cx - 1.0, cx + 1.0, cy - 1.0, cy + 1.0, He + 4.0, Ht + 1.4)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        pass
    B.cyl("c_copper", cx, cy, 1.3, Ht + 1.4, Ht + 2.8, seg=8, r_top=0.05)
