import sc_site_v1
"""438-2: Harvard river house wing south of the Square (neo-Georgian, Coolidge Shepley Bulfinch & Abbott c.1930):
red Flemish-bond brick, limestone water table / belt course / cornice, 12-over-12 sash, slate hip roof with
shed dormers, end chimneys, white wood cupola-less ridge, arched entrances with limestone surrounds."""
from sc_lib import *
import random, math
import sc_site


def materials(M):
    M["b438_2_brick"] = mat_pbr("B438_2_Brick", "red_brick_03", 1.3, (0.24, 0.085, 0.055), sat=1.05, streak=0.25, ao=0.45,
                                ao_dist=0.5, mottle=0.22, nstrength=1.2, rot2=0.0)
    M["b438_2_muntin"] = mat_paint("B438_2_Muntin", (0.86, 0.85, 0.80), rough=0.45)
    M["b438_2_cornice"] = mat_paint("B438_2_Cornice", (0.88, 0.87, 0.82), rough=0.5, dirt=0.25)


def _ccw(P):
    a = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))
    return P if a > 0 else P[::-1]


def _muntins(B, F, a, b, zb, zt):
    d = -0.2 + 0.05
    for k in (1, 2):
        s = a + (b - a) * k / 3
        B.fbox("b438_2_muntin", F, s - 0.015, s + 0.015, d, d + 0.025, zb, zt)
    h = (zt - zb) / 2
    for zz in (zb + h / 2, zb + h * 1.5):
        B.fbox("b438_2_muntin", F, a, b, d, d + 0.025, zz - 0.015, zz + 0.015)


def build(B, r, P, He, Ht):
    rnd = random.Random(4382)
    P = _ccw([tuple(p) for p in P])
    W = "b438_2_brick"; C = "b438_2_cornice"
    n = len(P)
    S = sc_site.make_spec("brick", W, rnd, He, 1533.0, "438-2")
    S.update(mun=(3, 2), lintel="keystone", belts=True, cornice="stone", fire=False, quoins=False)
    longest = max(range(n), key=lambda i: math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        sc_site_v1.facade(B, F, L, He, S, rnd, door=(L > 14 and (i == longest or i % 4 == 1)))
        # limestone frieze + white wood modillion cornice
        B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.06, He - 0.9, He - 0.55)
        B.fbox(C, F, -0.08, L + 0.08, 0.0, 0.18, He - 0.55, He - 0.3)
        B.fbox(C, F, -0.2, L + 0.2, 0.0, 0.5, He - 0.3, He - 0.12)
        B.fbox(C, F, -0.3, L + 0.3, 0.0, 0.65, He - 0.12, He)
        if L > 1.5:
            for k in range(int(L / 0.6)):
                s = 0.3 + k * 0.6
                if s > L - 0.2: break
                B.fbox(C, F, s - 0.06, s + 0.06, 0.18, 0.45, He - 0.42, He - 0.3)
        # brick quoin-like pilaster strips at corners
        B.fbox(W, F, -0.02, 0.6, 0.0, 0.08, 0.65, He - 0.9)
        B.fbox(W, F, L - 0.6, L + 0.02, 0.0, 0.08, 0.65, He - 0.9)
    # roof: 45 deg slate slopes from the eave to an inset lead deck (mitred offset of the outline)
    t = 3.0; zr = He + t
    Q = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1 = (b[0] - a[0], b[1] - a[1]); l1 = math.hypot(*e1) or 1; e1 = (e1[0] / l1, e1[1] / l1)
        e2 = (c[0] - b[0], c[1] - b[1]); l2 = math.hypot(*e2) or 1; e2 = (e2[0] / l2, e2[1] / l2)
        n1 = (-e1[1], e1[0]); n2 = (-e2[1], e2[0])          # inward normals for CCW
        bx, by = n1[0] + n2[0], n1[1] + n2[1]; bl = math.hypot(bx, by) or 1
        cosh = max(0.35, (bx * n1[0] + by * n1[1]) / bl)
        k = min(t / cosh, t * 2.0)
        Q.append((b[0] + bx / bl * k, b[1] + by / bl * k))
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; qa, qb = Q[i], Q[(i + 1) % n]
        B.poly("c_slate", [(a[0], a[1], He), (b[0], b[1], He), (qb[0], qb[1], zr), (qa[0], qa[1], zr)])
    sc_site.cap(B, "c_slate", Q, [], zr)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L > 14:
            sc_site.dormers(B, F, L, He, t, W, "brick", rnd, pitch=45.0)
    # chimneys near the wing ends on the ridge-ish inset
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    for k, (x, y) in enumerate([(-246.0, -680.0), (-300.5, -681.0), (-268.0, -709.0)]):
        sc_site.chimney(B, x, y, He + 1.0, He + t + 1.6, W, ang=math.radians(-33 if k % 2 else 50))
