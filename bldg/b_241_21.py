"""241-21: Harvard Biological Laboratories, 16 Divinity Ave (Coolidge Shepley Bulfinch & Abbott 1931) - Art Deco
U-plan red-brick lab block: continuous vertical window strips between full-height brick piers, recessed brick spandrels,
steel multi-light sash, limestone animal frieze below a coped parapet, granite base, flat roof with brick penthouses."""
from sc_lib import *
import math, random


def materials(M):
    M["b241_21_brick"] = mat_pbr("B241_21_Brick", "red_brick_03", 1.3, (0.21, 0.08, 0.055), sat=1.0, streak=0.3, ao=0.45,
                                  ao_dist=0.5, mottle=0.2, nstrength=1.2, rot2=0.0)
    M["b241_21_span"] = mat_pbr("B241_21_Spandrel", "red_brick_03", 1.1, (0.16, 0.06, 0.045), sat=0.95, streak=0.2, ao=0.5,
                                 ao_dist=0.4, mottle=0.25, nstrength=1.4, rot2=0.0)
    M["b241_21_stone"] = mat_pbr("B241_21_Limestone", "white_plaster_02", 1.5, (0.55, 0.50, 0.42), sat=0.5, streak=0.35, ao=0.5,
                                  ao_dist=0.3, mottle=0.12)
    M["b241_21_sash"] = mat_paint("B241_21_Sash", (0.05, 0.06, 0.05), rough=0.45, metallic=0.3)
    M["b241_21_muntin"] = mat_paint("B241_21_Muntin", (0.05, 0.06, 0.05), rough=0.45, metallic=0.3)
    M["b241_21_bronze"] = mat_paint("B241_21_Bronze", (0.16, 0.10, 0.05), rough=0.35, metallic=0.9)
    M["b241_21_roof"] = mat_membrane("B241_21_Roof", (0.34, 0.33, 0.31))
    M["b241_21_louver"] = mat_paint("B241_21_Louver", (0.35, 0.36, 0.36), rough=0.5, metallic=0.6)


def _ccw(P):
    a = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))
    return P if a > 0 else P[::-1]


def _wall(B, m, F, s0, s1, z0, z1, d=0.0):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3:
        B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def build(B, r, P, He, Ht):
    rnd = random.Random(24121)
    P = _ccw([tuple(p) for p in P])
    W, SP, ST, SA, MU = "b241_21_brick", "b241_21_span", "b241_21_stone", "b241_21_sash", "b241_21_muntin"
    zpar = He + 1.1
    # floor rows (ground floor taller), windows as (zb, zt)
    fg, fh = 4.4, 3.9
    rows = [(1.05, 3.85)]
    z = fg
    while z + fh <= He + 0.3:
        rows.append((z + 0.85, z + 3.45)); z += fh
    zs0, zs1 = rows[0][0], rows[-1][1]
    zfr0, zfr1 = He - 0.95, He - 0.2                      # animal frieze band
    if zs1 > zfr0 - 0.25: rows[-1] = (rows[-1][0], zfr0 - 0.25); zs1 = rows[-1][1]
    n = len(P)
    Lmax = max(math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n))
    dr = 0.32                                              # reveal depth
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        # parapet inner face + coping
        _wall(B, W, F, L, 0.0, He, zpar, d=-0.3) if False else B.poly(W, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, zpar), F.p(L, -0.3, zpar)])
        B.fbox(ST, F, -0.08, L + 0.08, -0.38, 0.1, zpar, zpar + 0.16)
        nb = int(L // 3.4)
        if nb < 1 or L < 2.6:
            _wall(B, W, F, 0, L, 0, zpar)
            B.fbox("g_curb", F, -0.03, L + 0.03, 0, 0.06, 0, 0.9)
            continue
        bay = L / nb; ww = min(2.0, bay - 1.0)
        door = nb // 2 if (L >= Lmax * 0.99 or (L > 40 and i % 2 == 0)) and nb >= 3 else None
        # solid bands: base, top
        _wall(B, W, F, 0, L, 0, zs0); _wall(B, W, F, 0, L, zs1, zpar)
        cur = 0.0
        for k in range(nb):
            c = (k + 0.5) * bay; s0, s1 = c - ww / 2, c + ww / 2
            _wall(B, W, F, cur, s0, zs0, zs1); cur = s1
            zb0 = zs0 if k != door else rows[1][0] - 0.0
            if k == door:
                _wall(B, W, F, s0, s1, zs0, zb0)
            # strip reveals
            B.poly(W, [F.p(s0, 0, zb0), F.p(s0, -dr, zb0), F.p(s0, -dr, zs1), F.p(s0, 0, zs1)])
            B.poly(W, [F.p(s1, -dr, zb0), F.p(s1, 0, zb0), F.p(s1, 0, zs1), F.p(s1, -dr, zs1)])
            B.poly(W, [F.p(s0, 0, zs1), F.p(s1, 0, zs1), F.p(s1, -dr, zs1), F.p(s0, -dr, zs1)])
            B.poly(ST, [F.p(s0, 0, zb0), F.p(s0, -dr, zb0), F.p(s1, -dr, zb0), F.p(s1, 0, zb0)])
            B.fbox(ST, F, s0 - 0.06, s1 + 0.06, -0.02, 0.07, zb0 - 0.1, zb0)          # sill
            rr = rows[1:] if k == door else rows
            prev = zb0
            for (wb, wt) in rr:
                wb = max(wb, zb0)
                if wb - prev > 1e-3:                      # recessed spandrel panel with soldier course + stone diamond
                    B.fbox(SP, F, s0, s1, -dr, -0.12, prev, wb)
                    if wb - prev > 0.6:
                        B.fbox(ST, F, s0 + 0.1, s1 - 0.1, -0.12, -0.08, wb - 0.16, wb - 0.04)
                        cz = (prev + wb) / 2
                        B.poly(ST, [F.p(c, -0.1, cz - 0.22), F.p(c + 0.22, -0.1, cz), F.p(c, -0.1, cz + 0.22), F.p(c - 0.22, -0.1, cz)])
                # steel sash: glass, frame, 3 x 4 lights, opening hopper band
                B.poly("c_glass", [F.p(s0, -dr, wb), F.p(s1, -dr, wb), F.p(s1, -dr, wt), F.p(s0, -dr, wt)])
                t = 0.06
                B.fbox(SA, F, s0, s1, -dr, -dr + 0.06, wb, wb + t); B.fbox(SA, F, s0, s1, -dr, -dr + 0.06, wt - t, wt)
                B.fbox(SA, F, s0, s0 + t, -dr, -dr + 0.06, wb, wt); B.fbox(SA, F, s1 - t, s1, -dr, -dr + 0.06, wb, wt)
                for j in (1, 2):
                    sm = s0 + (s1 - s0) * j / 3
                    B.fbox(MU, F, sm - 0.02, sm + 0.02, -dr, -dr + 0.04, wb, wt)
                for j in (1, 2, 3):
                    zm = wb + (wt - wb) * j / 4
                    B.fbox(MU, F, s0, s1, -dr, -dr + (0.07 if j == 2 else 0.04), zm - 0.02, zm + 0.02)
                if rnd.random() < 0.25:                    # a few hoppers tilted open
                    zm = wb + (wt - wb) / 2
                    B.poly(SA, [F.p(s0 + 0.08, -dr + 0.02, zm), F.p(s1 - 0.08, -dr + 0.02, zm), F.p(s1 - 0.08, -dr + 0.22, zm + 0.55), F.p(s0 + 0.08, -dr + 0.22, zm + 0.55)])
                prev = wt
            if zs1 - prev > 1e-3: B.fbox(SP, F, s0, s1, -dr, -0.12, prev, zs1)
            if k == door:                                   # main entrance: limestone portal, bronze doors and grille transom
                B.poly(W, [F.p(s0, -0.6, 0), F.p(s1, -0.6, 0), F.p(s1, -0.6, zb0), F.p(s0, -0.6, zb0)]) if False else None
                B.fbox(ST, F, s0 - 0.55, s0 - 0.05, 0.0, 0.3, 0.0, 4.6); B.fbox(ST, F, s1 + 0.05, s1 + 0.55, 0.0, 0.3, 0.0, 4.6)
                B.fbox(ST, F, s0 - 0.7, s1 + 0.7, 0.0, 0.38, 4.6, 5.3)
                B.fbox(ST, F, s0 - 0.5, s1 + 0.5, 0.0, 0.45, 5.3, 5.45)
                B.fbox("b241_21_bronze", F, s0, s1, -0.05, 0.02, 0.15, 2.9)
                B.fbox("b241_21_muntin", F, c - 0.03, c + 0.03, 0.02, 0.05, 0.15, 2.9)
                B.fbox("b241_21_bronze", F, s0, s1, -0.05, 0.0, 2.9, 3.05)
                B.poly("c_glass", [F.p(s0, -0.03, 3.05), F.p(s1, -0.03, 3.05), F.p(s1, -0.03, 4.5), F.p(s0, -0.03, 4.5)])
                for j in range(1, 8):
                    sm = s0 + (s1 - s0) * j / 8
                    B.fbox("b241_21_bronze", F, sm - 0.02, sm + 0.02, -0.03, 0.01, 3.05, 4.5)
                B.fbox("b241_21_bronze", F, s0, s1, -0.03, 0.01, 3.75, 3.8)
                for q in range(3):
                    B.fbox("g_curb", F, s0 - 0.9, s1 + 0.9, 0.0, 0.35 * (3 - q) + 0.3, 0.15 * q, 0.15 * (q + 1))
        _wall(B, W, F, cur, L, zs0, zs1)
        # granite water table, stone belt over ground floor, animal frieze, brick corbel
        B.fbox("g_curb", F, -0.03, L + 0.03, 0.0, 0.06, 0.0, 0.9)
        B.fbox(ST, F, -0.03, L + 0.03, 0.0, 0.07, fg - 0.25, fg - 0.05)
        B.fbox(ST, F, -0.02, L + 0.02, 0.0, 0.04, zfr0, zfr1)
        if L > 4:
            m = int(L // 1.6)
            for j in range(m):                              # carved relief blocks (animal frieze)
                s = (j + 0.5) * L / m; w = 0.55 + 0.25 * rnd.random(); h = 0.3 + 0.2 * rnd.random()
                B.fbox(ST, F, s - w / 2, s + w / 2, 0.04, 0.09, zfr0 + 0.12, zfr0 + 0.12 + h)
                B.fbox(ST, F, s - w * 0.2, s + w * 0.35, 0.04, 0.11, zfr0 + 0.2 + h * 0.6, zfr0 + 0.25 + h)
        B.fbox(ST, F, -0.04, L + 0.04, 0.0, 0.1, zfr1, zfr1 + 0.1)
        for j in range(int(L // 0.5)):                       # dentil corbel table
            s = 0.25 + j * 0.5
            B.fbox(W, F, s - 0.12, s + 0.12, 0.0, 0.1, zfr1 + 0.1, zfr1 + 0.32)
    # roof deck
    B.poly("b241_21_roof", [(p[0], p[1], He) for p in P])
    # brick mechanical penthouses (east wing, south wing) with louvres, roof units, vents
    def penthouse(x0, x1, y0, y1, z1):
        for side, (F, L) in rect_frames(x0, x1, y0, y1).items():
            _wall(B, W, F, 0, L, He, z1)
            B.fbox(ST, F, -0.08, L + 0.08, 0.0, 0.12, z1 - 0.05, z1 + 0.12)
            if L > 5:
                for j in range(int(L // 4)):
                    s = 2 + j * 4
                    B.fbox("b241_21_louver", F, s - 0.9, s + 0.9, -0.05, 0.02, He + 1.2, z1 - 1.0)
                    for q in range(int((z1 - 2.2 - He) / 0.12)):
                        zz = He + 1.25 + q * 0.12
                        B.fbox("b241_21_muntin", F, s - 0.9, s + 0.9, 0.0, 0.06, zz, zz + 0.03)
        B.box("b241_21_roof", x0, x1, y0, y1, z1, z1 + 0.05)
    penthouse(305.5, 315.0, 168.0, 198.0, Ht)
    penthouse(250.0, 268.0, 138.5, 147.5, Ht - 2.2)
    penthouse(288.0, 300.0, 229.0, 238.5, Ht - 3.0)
    for (x, y) in ((240, 143), (282, 143), (296, 143), (310, 215), (310, 150), (280, 234), (315, 233)):
        B.box("unit", x - 1.4, x + 1.4, y - 0.9, y + 0.9, He, He + 1.6)
        B.box("b241_21_louver", x - 1.45, x + 1.45, y - 0.95, y + 0.95, He + 1.6, He + 1.7)
        B.cyl("alu", x + 0.6, y, 0.45, He + 1.7, He + 2.0, seg=16)
    for k in range(10):
        x, y = 232 + 8 * k, 137.5
        B.cyl("alu", x, y + 6, 0.15, He, He + 1.4, seg=10)
    for k in range(6):
        B.cyl("alu", 310, 205 + 5 * k, 0.15, He, He + 1.4, seg=10)
    # courtyard: the bronze rhinoceroses (Bessie & Victoria) on granite plinths flanking the entrance walk
    for (x, y) in ((280.0, 185.0), (280.0, 200.0)):
        B.box("g_curb", x - 1.5, x + 1.5, y - 0.8, y + 0.8, 0, 0.9)
        B.box("b241_21_bronze", x - 1.3, x + 0.9, y - 0.5, y + 0.5, 1.3, 2.3)
        B.box("b241_21_bronze", x + 0.9, x + 1.6, y - 0.32, y + 0.32, 1.5, 2.15)
        B.prism("b241_21_bronze", [(x + 1.45, y - 0.08), (x + 1.65, y - 0.08), (x + 1.55, y + 0.08)], 2.15, 2.5)
        for dx in (-1.0, 0.6):
            for dy in (-0.35, 0.35):
                B.box("b241_21_bronze", x + dx - 0.15, x + dx + 0.15, y + dy - 0.15, y + dy + 0.15, 0.9, 1.35)
