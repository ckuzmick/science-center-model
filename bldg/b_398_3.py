import sc_site_v1
"""398-3: Charles Square / Charles Hotel complex block (1985), Bennett St & Eliot St, west of Harvard Square.
Post-modern red-brick mid-rise: limestone-clad base storey, punched double-hung windows with stone sills and
soldier-course lintels, cast-stone belt courses, stone cornice and parapet with coping, curved corner following the
footprint, glazed entrance with metal canopy, rooftop stair bulkhead, HVAC units and vents."""
from sc_lib import *
import math, random
import sc_site

PFX = "b398_3_"


def materials(M):
    M.update({
        PFX + "canopy": mat_paint("B398_3_Canopy_Bronze", (0.06, 0.05, 0.04), rough=0.35, metallic=0.8, dirt=0.1),
        PFX + "base": mat_paint("B398_3_CastStone", (0.62, 0.58, 0.50), rough=0.75, dirt=0.25),
    })


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]                       # CCW -> frame normals point outward
    rnd = random.Random(3983)
    wall = "c_brick2"
    S = sc_site.make_spec("brick", wall, rnd, He, 1617, "398-3")
    S.update(dims=(2.7, 1.15, 1.9, 4.4, 3.1, 0.85), lintel="arch", belts=True, cornice="stone", quoins=False,
             fire=False, ac=0.0, mun=(2, 2))
    par = 0.9
    n = len(P)
    edges = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.05: edges.append((F, L))
    front = max(range(len(edges)), key=lambda k: edges[k][1])
    for k, (F, L) in enumerate(edges):
        rows = sc_site_v1.facade(B, F, L, He, S, rnd, 0.0, door=(k == front or L > 30), plinth=True)
        if L > 1.0:
            # cast-stone base course above the ground storey + sill band at top storey
            B.fbox(PFX + "base", F, -0.04, L + 0.04, 0.0, 0.08, 4.25, 4.55)
            B.fbox(PFX + "base", F, -0.02, L + 0.02, 0.0, 0.05, 0.62, 1.0)
            if len(rows) > 2:
                zt = rows[-1][2]
                B.fbox(PFX + "base", F, -0.03, L + 0.03, 0.0, 0.06, zt - 0.15, zt + 0.1)
        # parapet (outer + inner face) and cornice
        sc_site.wq(B, wall, F, 0, L, He, He + par)
        B.poly(wall, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, He + par), F.p(L, -0.3, He + par)])
        sc_site.cornice(B, F, L, He, par, S, rnd)
        if k == front:                                          # entrance canopy on the long street face
            c = L / 2
            B.fbox(PFX + "canopy", F, c - 3.0, c + 3.0, 0.0, 2.4, 3.55, 3.8)
            B.fbox(PFX + "canopy", F, c - 3.0, c + 3.0, 2.3, 2.45, 3.3, 3.85)
            for s in (c - 2.8, c + 2.8):
                B.beam(PFX + "canopy", F.p(s, 0.05, 5.2), F.p(s, 2.35, 3.85), w=0.06, h=0.06)
    # roof membrane at eave, parapet tops capped by cornice coping
    sc_site.cap(B, "c_roofflat", P, [], He)
    ex, ey = edges[front][0].t
    sc_site.rooftop(B, P, [], He, 1617, rnd, wall, math.atan2(ey, ex))
    sc_site.downspouts(B, P, He, 6)
