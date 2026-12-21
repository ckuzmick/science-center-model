"""333-2: Carpenter Center for the Visual Arts (Le Corbusier, 1963), Quincy St.
Board-formed concrete: curved studio lobes, five floors of slab edges, egg-crate brise-soleil on the straight faces,
'ondulatoire' irregular mullions on the curved glazed walls, recessed ground floor on round pilotis,
roof terrace with parapet and stair/lift penthouse, and the S-ramp approaches from Quincy and Prescott Streets."""
from sc_lib import *
import math
import sc_site

PFX = "b333_2_"


def materials(M):
    M.update({
        PFX + "conc": mat_concrete("B333_2_BoardConcrete", (0.50, 0.49, 0.46), joint_u=0.0, joint_v=0.15, rough=0.85, stain=0.45),
        PFX + "fin": mat_concrete("B333_2_FinConcrete", (0.53, 0.52, 0.49), rough=0.85, stain=0.4),
        PFX + "mull": mat_paint("B333_2_Mullion", (0.07, 0.07, 0.07), rough=0.35, metallic=0.6, dirt=0.1),
        PFX + "door": mat_paint("B333_2_Door", (0.55, 0.12, 0.06), rough=0.4, dirt=0.1),
        PFX + "rail": mat_paint("B333_2_Rail", (0.08, 0.08, 0.08), rough=0.4, metallic=0.8, dirt=0.1),
    })


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    C = PFX + "conc"; FIN = PFX + "fin"; MU = PFX + "mull"; GL = "c_cwglass"
    off = sc_site.offset_poly
    zroof = He - 0.8
    floors = [0.0, 4.0, 7.4, 10.8, 14.4, zroof]

    def tris(ring, z, m, down=False):
        sc_site.cap(B, m, ring, [], z)

    # ---------------------------------------------------------------- slabs (projecting floor edges)
    So = off(P, 0.35)
    for zf in floors[1:]:
        tris(So, zf, C); tris(So, zf - 0.45, C)
        sc_site.ring_walls(B, C, So, zf - 0.45, zf)
    # ground floor: recessed glazing + pilotis
    Gi = off(P, -2.2)
    sc_site.ring_walls(B, GL, Gi, 0.0, 3.55)
    sc_site.ring_walls(B, MU, Gi, 3.55, 3.6)
    tris(Gi, 0.02, "g_conc")
    per = 0.0
    n = len(P)
    for i in range(n):
        a, b = Gi[i], Gi[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.3: continue
        B.fbox(MU, F, -0.04, 0.04, -0.04, 0.04, 0.0, 3.55)
        k = int(L / 1.6)
        for j in range(1, k + 1):
            s = L * j / (k + 1)
            B.fbox(MU, F, s - 0.03, s + 0.03, 0.0, 0.06, 0.0, 3.55)
        B.fbox(MU, F, 0, L, 0.0, 0.05, 2.35, 2.42)
    # pilotis along the perimeter, every ~5.5 m
    acc = 0.0; nxt = 1.0
    Pc = off(P, -1.0)
    for i in range(n):
        a, b = Pc[i], Pc[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        while acc + L >= nxt:
            t = (nxt - acc) / max(L, 1e-6)
            B.cyl(C, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.32, 0.0, 3.6, seg=16)
            nxt += 5.5
        acc += L
    # entrance doors (red-painted pivot doors) on the two longest ground edges
    edges = sorted(range(n), key=lambda i: -math.hypot(Gi[(i + 1) % n][0] - Gi[i][0], Gi[(i + 1) % n][1] - Gi[i][1]))
    for i in edges[:2]:
        F, L = Frame.between(Gi[i], Gi[(i + 1) % n])
        c = L / 2
        B.fbox(PFX + "door", F, c - 1.0, c + 1.0, 0.0, 0.08, 0.0, 2.35)
        B.fbox(MU, F, c - 0.03, c + 0.03, 0.08, 0.12, 0.0, 2.35)

    # ---------------------------------------------------------------- upper floors
    Gu = off(P, -0.25)
    onds = [0.55, 0.9, 1.35, 0.7, 1.8, 0.6, 1.1, 2.1, 0.8]           # ondulatoire rhythm
    for li in range(1, len(floors) - 1):
        zA, zB = floors[li], floors[li + 1] - 0.45
        sc_site.ring_walls(B, GL, Gu, zA, zB)
        oi = li * 3
        for i in range(n):
            a, b = Gu[i], Gu[(i + 1) % n]
            F, L = Frame.between(a, b)
            if L < 0.2: continue
            B.fbox(MU, F, -0.05, 0.05, 0.0, 0.08, zA, zB)
            if L >= 4.0 and (i + li) % 3 != 0:
                # egg-crate brise-soleil: vertical fins + horizontal shelf
                s = 0.5
                while s < L - 0.3:
                    B.fbox(FIN, F, s - 0.09, s + 0.09, 0.0, 0.95, zA, zB)
                    s += 1.05
                zm = zA + (zB - zA) * 0.62
                B.fbox(FIN, F, 0.0, L, 0.0, 0.95, zm - 0.07, zm + 0.07)
                B.fbox(C, F, 0.0, L, 0.0, 0.05, zA, zA + 0.9)          # spandrel behind
            else:
                # ondulatoire glazing: irregular slim mullions + transom
                s = onds[oi % len(onds)] * 0.6
                while s < L - 0.2:
                    B.fbox(MU, F, s - 0.025, s + 0.025, 0.0, 0.1, zA, zB)
                    oi += 1; s += onds[oi % len(onds)]
                B.fbox(MU, F, 0.0, L, 0.0, 0.07, zA + 0.85, zA + 0.9)
                B.fbox(MU, F, 0.0, L, 0.0, 0.07, zB - 0.05, zB)

    # ---------------------------------------------------------------- roof terrace + parapet
    Ro = off(P, 0.35); Ri = off(P, 0.1)
    tris(Ri, zroof + 0.05, "c_roofflat")
    sc_site.ring_walls(B, C, Ro, zroof, Ht)
    sc_site.ring_walls(B, C, Ri[::-1], zroof, Ht)
    sc_site.cap(B, C, Ro, [Ri], Ht)
    # rooftop penthouse (stair / lift) near the centroid
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    B.box(C, cx - 3.5, cx + 3.5, cy - 2.5, cy + 2.5, zroof, zroof + 3.2)
    B.box(C, cx - 3.8, cx + 3.8, cy - 2.8, cy + 2.8, zroof + 3.2, zroof + 3.45)
    B.box(GL, cx + 3.5, cx + 3.52, cy - 1.6, cy + 1.6, zroof + 0.4, zroof + 2.6)
    B.box("c_ac", cx - 9, cx - 6.5, cy - 1.2, cy + 1.2, zroof, zroof + 1.4)
    # roof railing on the terrace inner edge
    Rr = off(P, -0.15)
    for i in range(n):
        F, L = Frame.between(Rr[i], Rr[(i + 1) % n])
        if L < 0.2: continue
        B.fbox(PFX + "rail", F, 0, L, -0.03, 0.0, Ht + 0.95, Ht + 1.0)
        B.fbox(PFX + "rail", F, 0, 0.04, -0.04, 0.0, Ht, Ht + 0.95)

    # ---------------------------------------------------------------- the ramp (Prescott St west, Quincy St east)
    def ramp(x0, x1, y, z0, z1, w=3.6):
        hw = w / 2
        pts = lambda yy, za, zb: [(x0, yy, za), (x1, yy, zb)]
        top = [(x0, y - hw, z0), (x1, y - hw, z1), (x1, y + hw, z1), (x0, y + hw, z0)]
        if x1 < x0: top = top[::-1]
        B.poly("g_conc", top)
        B.poly(C, [(p[0], p[1], p[2] - 0.45) for p in top[::-1]])
        for sy in (-1, 1):
            yy = y + sy * hw
            yi = yy - sy * 0.2
            for y_, d in ((yy, sy), (yi, -sy)):
                q = [(x0, y_, z0 - 0.45), (x1, y_, z1 - 0.45), (x1, y_, z1 + 1.1), (x0, y_, z0 + 1.1)]
                if (d > 0) == (x1 > x0): q = q[::-1]
                B.poly(C, q)
            B.poly(C, [(x0, yy, z0 + 1.1), (x1, yy, z1 + 1.1), (x1, yi, z1 + 1.1), (x0, yi, z0 + 1.1)][:: (1 if (sy > 0) == (x1 > x0) else -1)])
        # supporting columns
        k = int(abs(x1 - x0) / 9)
        for j in range(1, k + 1):
            t = j / (k + 1); x = x0 + (x1 - x0) * t; z = z0 + (z1 - z0) * t
            B.cyl(C, x, y, 0.35, 0.0, z - 0.45, seg=14)

    ramp(30.0, 69.6, -363.0, 0.0, floors[2] - 1.2)
    ramp(140.0, 104.6, -350.5, 0.0, floors[2] - 1.2)
    # landing slabs where the ramp meets the building
    B.box(C, 69.2, 70.0, -365.0, -361.0, 0.0, floors[2] - 1.65)
    B.box(C, 104.2, 105.0, -352.5, -348.5, 0.0, floors[2] - 1.65)
