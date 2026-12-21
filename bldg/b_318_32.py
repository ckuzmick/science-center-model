import sc_site_v1
"""318-32: long three-storey brick commercial/residential block on the Mass Ave edge south of Harvard Yard
(Harvard Square streetscape): shopfronts with awnings, two upper floors of double-hung sash in stone trim,
corbelled brick cornice, coped parapet, flat membrane roof with mechanicals."""
from sc_lib import *
import random
import sc_site

W = "c_brick2"


def materials(M):
    M["b318_32_unit"] = mat_paint("b318_32_unit", (0.52, 0.53, 0.51), rough=0.5, metallic=0.3)
    M["b318_32_louver"] = mat_paint("b318_32_louver", (0.18, 0.18, 0.19), rough=0.5)
    M["b318_32_cornice"] = mat_paint("b318_32_cornice", (0.16, 0.20, 0.17), rough=0.45)
    M["b318_32_rail"] = mat_paint("b318_32_rail", (0.05, 0.05, 0.05), rough=0.4, metallic=0.6)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    rnd = random.Random(31832)
    n = len(P)
    edges = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        edges.append((L, F, i))
    order = sorted(edges, key=lambda e: -e[0])
    street = {order[0][2], order[1][2]}
    for L, F, i in edges:
        if L < 0.05: continue
        if i in street and L > 8:
            z0 = sc_site_v1.shopfront(B, F, L, W, rnd)
            sc_site_v1.facade(B, F, L, He, W, "brick", rnd, detail=True, z_start=z0)
            B.fbox("c_lime", F, -0.04, L + 0.04, 0.0, 0.08, z0 - 0.15, z0 + 0.05)       # sign-band cap
        else:
            sc_site_v1.facade(B, F, L, He, W, "brick", rnd, detail=L > 4, entrance=L > 9)
        if L < 0.6:
            B.poly(W, [F.p(0, 0, He), F.p(L, 0, He), F.p(L, 0, He + 1.0), F.p(0, 0, He + 1.0)]); continue
        # corbelled brick cornice: three stepped courses + painted metal crown
        for k, (d, h) in enumerate(((0.06, 0.18), (0.12, 0.18), (0.18, 0.18))):
            zc = He - 0.75 + k * 0.18
            B.fbox(W, F, -d, L + d, 0.0, d, zc, zc + h)
        # dentils under the crown
        if L > 2:
            nd = int(L / 0.45)
            for j in range(nd):
                s = (j + 0.5) * L / nd
                B.fbox("b318_32_cornice", F, s - 0.09, s + 0.09, 0.18, 0.30, He - 0.21, He - 0.07)
        B.fbox("b318_32_cornice", F, -0.36, L + 0.36, 0.0, 0.36, He - 0.07, He + 0.12)
        # parapet with stone coping
        B.fbox(W, F, 0.0, L, -0.3, 0.0, He + 0.12, He + 1.0)
        B.fbox("c_lime", F, -0.05, L + 0.05, -0.35, 0.05, He + 1.0, He + 1.1)
    # roof deck
    B.poly("c_roofflat", [(p[0], p[1], He + 0.25) for p in P])
    # mechanicals along the spine of the longest wall, kept inside
    L0, F0, _ = order[0]
    zr = He + 0.25
    for k, s in enumerate((0.18, 0.42, 0.66, 0.85)):
        c = L0 * s
        dd = -4.5
        w, dep, h = (3.2, 2.0, min(2.2, max(1.4, Ht - zr))) if k % 2 == 0 else (1.8, 1.6, 1.4)
        B.fbox("b318_32_unit", F0, c - w / 2, c + w / 2, dd - dep, dd, zr, zr + h)
        for j in range(5):                                                       # louvre slats on the face
            zz = zr + 0.25 + j * (h - 0.4) / 5
            B.fbox("b318_32_louver", F0, c - w / 2 + 0.15, c + w / 2 - 0.15, dd, dd + 0.04, zz, zz + 0.06)
        if k % 2 == 0:
            B.cyl("b318_32_louver", *F0.p(c, dd - dep / 2, 0)[:2], 0.45, zr + h, zr + h + 0.25, seg=16)
    # stair/elevator bulkhead
    c = L0 * 0.53
    B.fbox(W, F0, c - 2.0, c + 2.0, -8.0, -5.2, zr, Ht)
    B.fbox("c_lime", F0, c - 2.08, c + 2.08, -8.08, -5.12, Ht, Ht + 0.1)
    B.fbox("c_door", F0, c - 0.45, c + 0.45, -5.2, -5.15, zr, zr + 2.1)
    # vent stacks and a roof hatch
    for s in (0.1, 0.3, 0.75, 0.93):
        x, y, _ = F0.p(L0 * s, -2.0, 0)
        B.cyl("b318_32_rail", x, y, 0.08, zr, zr + 0.9, seg=10)
