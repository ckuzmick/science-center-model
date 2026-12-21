import sc_site_v1
"""401-3: Large seven-storey Georgian-revival red-brick residence block on the slope between Mt Auburn St and the river
(Adams/Lowell House neighbourhood, south of the Square).  Irregular angled plan following the street lines.
Granite water table, limestone belt courses over the ground and top floors, 3-over-2 / 2-over-1 double-hung sash with
stone sills and flat/keystone lintels, stone-framed entrances, a projecting modillion cornice, a brick parapet with
limestone coping, and a flat membrane roof with elevator/stair bulkheads, HVAC units and vents."""
from sc_lib import *
import sc_site, random, math

K = "b401_3_"
WALL = "c_brick1"


def materials(M):
    M[K + "cornice"] = mat_paint(K + "cornice", (0.66, 0.63, 0.56), rough=0.5)
    M[K + "modillion"] = mat_paint(K + "modillion", (0.62, 0.59, 0.52), rough=0.5)
    M[K + "coping"] = M.get("c_lime") or mat_concrete(K + "coping", (0.62, 0.6, 0.54))


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _cornice(B, F, L, z):
    c, m = K + "cornice", K + "modillion"
    B.fbox(c, F, -0.1, L + 0.1, 0.0, 0.10, z - 0.75, z - 0.6)          # architrave
    B.fbox(c, F, -0.2, L + 0.2, 0.0, 0.16, z - 0.6, z - 0.3)           # frieze
    B.fbox(c, F, -0.45, L + 0.45, 0.0, 0.52, z - 0.1, z + 0.1)          # corona
    B.fbox(c, F, -0.5, L + 0.5, 0.0, 0.58, z + 0.1, z + 0.2)            # cymatium
    n = max(1, int(L / 0.7))
    for i in range(n + 1):
        s = 0.15 + (L - 0.3) * i / n
        B.fbox(m, F, s - 0.07, s + 0.07, 0.0, 0.46, z - 0.3, z - 0.1)
        B.fbox(m, F, s - 0.05, s + 0.05, 0.0, 0.24, z - 0.42, z - 0.3)


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify([tuple(p) for p in P], 0.5))
    rnd = random.Random(4013)
    A = abs(sc_site.area(P))
    n = len(P)
    ZC = He - 1.1                                  # cornice line; parapet above to He
    S = sc_site.make_spec("brick", WALL, rnd, ZC, A, "401-3")
    S.update(mun=(3, 2), lintel="keystone", belts=True, ac=0.03, fire=False, quoins=False)
    edges = [Frame.between(P[i], P[(i + 1) % n]) for i in range(n)]
    longest = sorted(range(n), key=lambda i: -edges[i][1])[:2]
    for i, (F, L) in enumerate(edges):
        if L < 0.05: continue
        sc_site_v1.facade(B, F, L, ZC, S, rnd, door=(i in longest))
        # parapet over cornice
        B.poly(WALL, [F.p(0, 0, ZC), F.p(L, 0, ZC), F.p(L, 0, He), F.p(0, 0, He)])
        B.poly(WALL, [F.p(L, -0.35, ZC + 0.2), F.p(0, -0.35, ZC + 0.2), F.p(0, -0.35, He), F.p(L, -0.35, He)])
        B.fbox(K + "coping", F, -0.05, L + 0.05, -0.42, 0.06, He, He + 0.16)
        if L > 1.0:
            _cornice(B, F, L, ZC)
            # top-floor limestone belt course
            B.fbox("c_lime", F, -0.02, L + 0.02, 0.0, 0.08, ZC - 3.9, ZC - 3.7)
    # flat roof inside the parapet
    sc_site.cap(B, "c_roofflat", P, [], ZC + 0.2)
    lng = max(edges, key=lambda e: e[1])[0]
    ang = math.atan2(lng.t[1], lng.t[0])
    sc_site.rooftop(B, P, [], ZC + 0.2, A, rnd, WALL, ang)
