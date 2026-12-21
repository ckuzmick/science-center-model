import sc_site_v1
"""266-9: Pierce Hall (1901, Shepley Rutan & Coolidge), 29 Oxford St, north of the Science Center.
Four-storey Georgian-Revival red brick lab/classroom block: granite water table, limestone belt courses,
rusticated limestone quoins, stone sills and flat lintels, 2-over-2 sash, entrance with stone surround,
limestone modillion cornice with copper gutter, slate hip roof with shed dormers and brick chimneys."""
from sc_lib import *
import sc_site, random

WALL = "c_brick1"
PFX = "b266_9_"


def materials(M):
    M[PFX + "cornice"] = mat_paint(PFX + "cornice", (0.66, 0.62, 0.54), rough=0.6)
    M[PFX + "modillion"] = mat_paint(PFX + "modillion", (0.63, 0.59, 0.51), rough=0.6)
    M[PFX + "gutter"] = mat_paint(PFX + "gutter", (0.20, 0.30, 0.25), rough=0.4, metallic=0.5)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _cornice(B, F, L, He):
    c, b = PFX + "cornice", PFX + "modillion"
    B.fbox(c, F, -0.12, L + 0.12, 0.0, 0.08, He - 1.10, He - 0.90)        # architrave
    B.fbox(c, F, -0.20, L + 0.20, 0.0, 0.14, He - 0.90, He - 0.42)        # frieze
    B.fbox(c, F, -0.28, L + 0.28, 0.0, 0.24, He - 0.42, He - 0.30)        # bed moulding
    B.fbox(c, F, -0.60, L + 0.60, 0.0, 0.66, He - 0.12, He + 0.10)        # corona
    B.fbox(c, F, -0.68, L + 0.68, 0.0, 0.74, He + 0.10, He + 0.22)        # cymatium
    B.fbox(PFX + "gutter", F, -0.68, L + 0.68, 0.60, 0.80, He + 0.22, He + 0.34)
    n = max(1, int(L / 0.7))
    for i in range(n + 1):
        s = 0.2 + (L - 0.4) * i / n
        B.fbox(b, F, s - 0.08, s + 0.08, 0.0, 0.60, He - 0.30, He - 0.12)
        B.fbox(b, F, s - 0.06, s + 0.06, 0.0, 0.32, He - 0.42, He - 0.30)


def _quoins(B, F, L, He):
    z = 0.65; k = 0
    while z < He - 1.3:
        w = 0.75 if k % 2 == 0 else 0.45
        B.fbox("c_lime", F, -0.02, w, 0.0, 0.04, z, z + 0.36)
        B.fbox("c_lime", F, L - w, L + 0.02, 0.0, 0.04, z, z + 0.36)
        z += 0.42; k += 1


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    rnd = random.Random(2669)
    n = len(P)
    edges = [Frame.between(P[i], P[(i + 1) % n]) for i in range(n)]
    ent = max(range(n), key=lambda i: edges[i][1] + (8 if edges[i][0].n[0] > 0.5 else 0))   # entrance on Oxford St
    zc = He - 1.10
    for i, (F, L) in enumerate(edges):
        if L < 0.05: continue
        sc_site_v1.facade(B, F, L, zc, WALL, "brick", rnd, detail=L > 2.5, entrance=(i == ent))
        B.poly(WALL, [F.p(0, 0, zc), F.p(L, 0, zc), F.p(L, 0, He), F.p(0, 0, He)])
        if L > 1.0: _cornice(B, F, L, He)
        if L > 6.0: _quoins(B, F, L, zc)
        if i == ent:                                                        # pedimented stone frontispiece over entrance
            c = L / 2
            B.fbox("c_lime", F, c - 1.6, c + 1.6, 0.0, 0.28, 0.0, 3.9)
            B.fbox("c_door", F, c - 0.7, c + 0.7, 0.28, 0.30, 0.45, 2.8)    # placeholder face hidden behind surround
            B.fbox("c_lime", F, c - 1.9, c + 1.9, 0.0, 0.45, 3.9, 4.2)
            B.poly("c_lime", [F.p(c - 1.9, 0.45, 4.2), F.p(c + 1.9, 0.45, 4.2), F.p(c, 0.45, 5.1)])
            B.poly("c_lime", [F.p(c + 1.9, 0.0, 4.2), F.p(c + 1.9, 0.45, 4.2), F.p(c, 0.45, 5.1), F.p(c, 0.0, 5.1)])
            B.poly("c_lime", [F.p(c, 0.0, 5.1), F.p(c, 0.45, 5.1), F.p(c - 1.9, 0.45, 4.2), F.p(c - 1.9, 0.0, 4.2)])
            B.fbox("c_door", F, c - 0.75, c + 0.75, 0.29, 0.33, 0.45, 2.9)
            B.fbox("c_glass", F, c - 0.75, c + 0.75, 0.29, 0.34, 3.0, 3.6)
            for k_ in range(4): B.fbox("g_curb", F, c - 2.0, c + 2.0, 0.0, 0.3 * (4 - k_) + 0.3, 0.15 * k_, 0.15 * (k_ + 1))
    rise = max(2.5, Ht - He - 0.3)
    t = sc_site.hip_roof(B, P, He + 0.22, rise, m="c_slate", pitch=32.0)
    if t <= 0:
        B.prism("c_slate", P, He, He + 0.3)
    for i, (F, L) in enumerate(edges):
        if L > 10: sc_site.dormers(B, F, L, He + 0.22, t, WALL, "brick", rnd, pitch=32.0)
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    for k in (-0.35, 0.0, 0.35):
        sc_site.chimney(B, -21.0, cy + k * 42, He + 2.0, Ht + 1.4, WALL, 0.0)
