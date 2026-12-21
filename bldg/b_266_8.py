import sc_site_v1
"""266-8: c.1900-1915 five-storey red-brick apartment block north of the Law School (Mass Ave / Everett St area).
Running-bond red brick, granite water table, limestone belt courses, sills and flat lintels, 2-over-1 double-hung
sash, projecting painted-metal modillion cornice, slate hip roof with shed dormers, brick chimneys, entrance with
stone surround and granite steps on the long east front."""
from sc_lib import *
import sc_site, random

WALL = "c_brick2"
PFX = "b266_8_"


def materials(M):
    M[PFX + "cornice"] = mat_paint(PFX + "cornice", (0.62, 0.58, 0.50), rough=0.5)
    M[PFX + "bracket"] = mat_paint(PFX + "bracket", (0.58, 0.54, 0.47), rough=0.5)
    M[PFX + "gutter"] = mat_paint(PFX + "gutter", (0.16, 0.24, 0.20), rough=0.4, metallic=0.4)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _cornice(B, F, L, He):
    c, b = PFX + "cornice", PFX + "bracket"
    B.fbox(c, F, -0.15, L + 0.15, 0.0, 0.10, He - 1.05, He - 0.85)        # architrave band
    B.fbox(c, F, -0.25, L + 0.25, 0.0, 0.18, He - 0.85, He - 0.40)        # frieze
    B.fbox(c, F, -0.55, L + 0.55, 0.0, 0.60, He - 0.12, He + 0.10)        # corona
    B.fbox(c, F, -0.62, L + 0.62, 0.0, 0.68, He + 0.10, He + 0.22)        # cymatium
    B.fbox(PFX + "gutter", F, -0.62, L + 0.62, 0.55, 0.72, He + 0.22, He + 0.34)
    n = max(1, int(L / 0.75))
    for i in range(n + 1):                                                  # modillions
        s = 0.2 + (L - 0.4) * i / n
        B.fbox(b, F, s - 0.08, s + 0.08, 0.0, 0.55, He - 0.40, He - 0.12)
        B.fbox(b, F, s - 0.06, s + 0.06, 0.0, 0.30, He - 0.55, He - 0.40)


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    rnd = random.Random(2668)
    n = len(P)
    edges = [Frame.between(P[i], P[(i + 1) % n]) for i in range(n)]
    longest = max(range(n), key=lambda i: edges[i][1] + (5 if edges[i][0].n[0] > 0.5 else 0))  # entrance on east front
    for i, (F, L) in enumerate(edges):
        if L < 0.05: continue
        sc_site_v1.facade(B, F, L, He - 1.05, WALL, "brick", rnd, detail=L > 2.5, entrance=(i == longest))
        B.poly(WALL, [F.p(0, 0, He - 1.05), F.p(L, 0, He - 1.05), F.p(L, 0, He), F.p(0, 0, He)])
        if L > 1.0: _cornice(B, F, L, He)
    # slate hip roof over the oriented bounding rectangle (footprint is a near-rectangle)
    lng = max(edges, key=lambda e: e[1])[0]
    ux, uy = lng.t; vx, vy = -uy, ux
    us = [p[0] * ux + p[1] * uy for p in P]; vs = [p[0] * vx + p[1] * vy for p in P]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    W = lambda u, v, z: (u * ux + v * vx, u * uy + v * vy, z)
    z0 = He + 0.22; rise = max(3.0, Ht - He - 0.2); hw = (v1 - v0) / 2; vm = (v0 + v1) / 2
    ra, rb = u0 + hw, u1 - hw
    A, Bq, C, D = W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0)
    R0, R1 = W(ra, vm, z0 + rise), W(rb, vm, z0 + rise)
    B.poly("c_slate", [A, Bq, R1, R0]); B.poly("c_slate", [C, D, R0, R1])
    B.poly("c_slate", [Bq, C, R1]); B.poly("c_slate", [D, A, R0])
    B.prism("c_slate", [(p[0], p[1]) for p in (A, Bq, C, D)], He, z0, top=False)
    B.beam(PFX + "gutter", R0, R1, w=0.12, h=0.1)                           # copper ridge cap
    for e0, e1 in ((A, R0), (Bq, R1), (C, R1), (D, R0)):
        B.beam(PFX + "gutter", e0, e1, w=0.1, h=0.08)
    rect = [W(u0, v0, 0)[:2], W(u1, v0, 0)[:2], W(u1, v1, 0)[:2], W(u0, v1, 0)[:2]]
    pitch = math.degrees(math.atan2(rise, hw))
    for i in (0, 2):                                                        # shed dormers on the long slopes
        F, L = Frame.between(rect[i], rect[(i + 1) % 4])
        sc_site.dormers(B, F, L, z0, hw, WALL, "brick", rnd, pitch=pitch)
    for k in (-0.3, 0.3):                                                   # chimneys astride the ridge
        u = (u0 + u1) / 2 + k * (u1 - u0)
        x, y, _ = W(u, vm + 0.9, 0)
        sc_site.chimney(B, x, y, z0 + rise - 1.5, z0 + rise + 1.6, WALL, math.atan2(uy, ux))
