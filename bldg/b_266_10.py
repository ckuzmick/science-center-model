import sc_site_v1
"""266-10: Hastings Hall (Harvard Law School dormitory, Cabot & Chandler 1888), Mass Ave / Everett St.
Richardsonian Romanesque: red brick over a rock-faced brownstone base, brownstone belt courses, sills and lintels,
2-over-2 sash, corbelled brick eave with brownstone cap, steep slate hip roof with shed dormers, tall brick chimneys,
round-arched brownstone entrance porch on the long front."""
from sc_lib import *
import sc_site, random

WALL = "c_brick1"
PFX = "b266_10_"


def materials(M):
    M[PFX + "brown"] = mat_paint(PFX + "brown", (0.23, 0.12, 0.09), rough=0.85, dirt=0.35)
    M[PFX + "corbel"] = mat_paint(PFX + "corbel", (0.30, 0.11, 0.08), rough=0.85, dirt=0.3)
    M[PFX + "gutter"] = mat_paint(PFX + "gutter", (0.14, 0.20, 0.17), rough=0.4, metallic=0.4)
    M[PFX + "door"] = mat_paint(PFX + "door", (0.20, 0.10, 0.06), rough=0.4)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _eave(B, F, L, He):
    bs, cb = PFX + "brown", PFX + "corbel"
    B.fbox(bs, F, -0.05, L + 0.05, 0.0, 0.08, He - 1.30, He - 1.10)           # brownstone string course
    n = max(1, int(L / 0.55))
    for i in range(n + 1):                                                    # corbel table
        s = 0.15 + (L - 0.3) * i / n
        B.fbox(cb, F, s - 0.11, s + 0.11, 0.0, 0.12, He - 0.75, He - 0.45)
        B.fbox(cb, F, s - 0.08, s + 0.08, 0.0, 0.07, He - 0.95, He - 0.75)
    B.fbox(WALL, F, -0.15, L + 0.15, 0.0, 0.20, He - 0.45, He - 0.20)
    B.fbox(bs, F, -0.35, L + 0.35, 0.0, 0.42, He - 0.20, He + 0.05)          # cap
    B.fbox(PFX + "gutter", F, -0.38, L + 0.38, 0.30, 0.48, He + 0.05, He + 0.20)


def _base(B, F, L):
    bs = PFX + "brown"
    B.fbox(bs, F, -0.06, L + 0.06, 0.0, 0.10, 0.0, 1.0)                       # rock-faced brownstone base
    B.fbox(bs, F, -0.08, L + 0.08, 0.0, 0.14, 1.0, 1.18)


def _porch(B, F, L):
    bs = PFX + "brown"
    c = L / 2; w = 3.4; h = 4.4; dp = 1.6
    B.fbox(bs, F, c - w / 2 - 0.6, c - w / 2, 0.0, dp, 0.0, h)                # piers
    B.fbox(bs, F, c + w / 2, c + w / 2 + 0.6, 0.0, dp, 0.0, h)
    seg = 12
    for k in range(seg):                                                     # round arch voussoirs
        a0 = math.pi * k / seg; a1 = math.pi * (k + 1) / seg
        r0, r1 = w / 2, w / 2 + 0.55; zc = h - w / 2 + 0.2
        pts = []
        for d in (0.0, dp):
            pts.append([F.p(c - r0 * math.cos(a0), d, zc + r0 * math.sin(a0)), F.p(c - r0 * math.cos(a1), d, zc + r0 * math.sin(a1)),
                        F.p(c - r1 * math.cos(a1), d, zc + r1 * math.sin(a1)), F.p(c - r1 * math.cos(a0), d, zc + r1 * math.sin(a0))])
        B.hexa(bs, pts[0] + pts[1])
    zc = h - w / 2 + 0.2
    B.fbox(bs, F, c - w / 2 - 0.6, c + w / 2 + 0.6, 0.0, dp, zc + w / 2 + 0.55, zc + w / 2 + 0.85)   # parapet cap
    for side in (-1, 1):                                                     # spandrel fill
        B.fbox(WALL, F, *sorted((c + side * (w / 2 + 0.6), c + side * 0.2)), 0.05, dp - 0.05, h, zc + w / 2 + 0.55) if False else None
    B.fbox(PFX + "door", F, c - 0.75, c + 0.75, -0.25, -0.18, 0.3, 2.9)
    B.fbox("c_glass", F, c - 0.75, c + 0.75, -0.25, -0.17, 2.95, 3.5)
    for k_ in range(3):
        B.fbox("g_curb", F, c - w / 2 - 0.6, c + w / 2 + 0.6, 0.0, dp + 0.35 * (3 - k_), 0.1 * k_, 0.1 * (k_ + 1))


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    rnd = random.Random(26610)
    n = len(P)
    edges = [Frame.between(P[i], P[(i + 1) % n]) for i in range(n)]
    front = max(range(n), key=lambda i: edges[i][1])
    for i, (F, L) in enumerate(edges):
        if L < 0.05: continue
        sc_site_v1.facade(B, F, L, He - 1.30, WALL, "brick", rnd, detail=L > 2.5)
        B.poly(WALL, [F.p(0, 0, He - 1.30), F.p(L, 0, He - 1.30), F.p(L, 0, He), F.p(0, 0, He)])
        if L > 1.0:
            _eave(B, F, L, He)
            _base(B, F, L)
        if i == front: _porch(B, F, L)
    rise = max(3.0, Ht - He)
    t = sc_site.hip_roof(B, P, He + 0.05, rise, m="c_slate", pitch=45.0)
    if t <= 0:
        B.prism("c_slate", P, He, He + 0.3)
    for i, (F, L) in enumerate(edges):
        if L > 9: sc_site.dormers(B, F, L, He + 0.05, t, WALL, "brick", rnd, pitch=45.0)
    # chimneys: tall Romanesque stacks along the walls of the main block and wing
    for (x, y) in ((-172.0, 180.0), (-172.0, 170.5), (-161.0, 160.5), (-146.0, 152.0), (-146.0, 165.0)):
        sc_site.chimney(B, x, y, He + 0.5, Ht + 1.8, WALL, math.radians(0))
