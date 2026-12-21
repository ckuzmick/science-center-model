"""498-15: Neo-Georgian river-house range (Winthrop House area, south of Mt Auburn St), ~1913-31.
Red-brick 5-storey dormitory range with a long stepped (saw-tooth) entry-front: granite water table,
limestone belt course over the ground floor, 6/6 double-hung sash in stone-silled, flat-arched openings
with keystones, pedimented stone entrance doorways, modillioned stone cornice, brick parapet with
stone coping and balustrade panels, flat roof with brick chimneys, stair bulkheads and mechanicals."""
from sc_lib import *
import math, random

PFX = "b498_15_"


def materials(M):
    M.update({
        PFX + "muntin": mat_paint("B498_15_Muntin_White", (0.74, 0.73, 0.69), rough=0.4, dirt=0.12),
        PFX + "sash": mat_paint("B498_15_Sash_White", (0.70, 0.69, 0.65), rough=0.42, dirt=0.15),
        PFX + "modil": mat_paint("B498_15_Modillion_Stone", (0.64, 0.61, 0.54), rough=0.6, dirt=0.25),
        PFX + "balust": mat_paint("B498_15_Baluster_Stone", (0.66, 0.63, 0.56), rough=0.6, dirt=0.25),
        PFX + "door": mat_paint("B498_15_Door_Green", (0.03, 0.07, 0.045), rough=0.3, dirt=0.08),
        PFX + "mech": mat_paint("B498_15_Mech_Grey", (0.42, 0.43, 0.43), metallic=0.6, rough=0.45, dirt=0.3),
    })


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    a2 = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))
    if a2 < 0: P = P[::-1]                                             # CCW: outward normal right of tangent
    n = len(P); rnd = random.Random(49815)
    wall = "c_brick2"; stone = "c_lime"; mu = PFX + "muntin"; sa = PFX + "sash"
    zc = He - 1.3                                                      # cornice line; parapet above to He
    fg, fh = 4.0, 3.55                                                 # floor heights
    floors = [0.0] + [fg + i * fh for i in range(10) if fg + i * fh < zc - 2.4]
    ww, wh, bay = 1.1, 1.95, 3.0
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    # longest edge gets main doorways
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    door_edges = set(sorted(range(n), key=lambda i: -lens[i])[:3])

    def window(F, a, b, zb, zt):
        d = 0.24
        B.poly(wall, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(a, -d, zt), F.p(a, 0, zt)])
        B.poly(wall, [F.p(b, 0, zt), F.p(b, -d, zt), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
        B.poly(stone, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        t = 0.065; f0, f1 = -d - 0.01, -d + 0.05
        B.fbox(sa, F, a, b, f0, f1, zb, zb + t + 0.03); B.fbox(sa, F, a, b, f0, f1, zt - t, zt)
        B.fbox(sa, F, a, a + t, f0, f1, zb, zt); B.fbox(sa, F, b - t, b, f0, f1, zb, zt)
        zm = (zb + zt) / 2
        B.fbox(sa, F, a, b, -d, -d + 0.075, zm - 0.035, zm + 0.035)          # meeting rail
        for k in (1, 2):                                                     # 6/6: 2 vertical bars
            s = a + (b - a) * k / 3
            B.fbox(mu, F, s - 0.016, s + 0.016, -d + 0.005, -d + 0.035, zb, zt)
        for z_ in ((zb + zm) / 2, (zm + zt) / 2):
            B.fbox(mu, F, a, b, -d + 0.005, -d + 0.035, z_ - 0.016, z_ + 0.016)
        B.fbox(stone, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.12, zb)       # sill
        # flat brick jack arch with stone keystone
        B.poly(wall, [F.p(a - 0.18, 0.02, zt), F.p(b + 0.18, 0.02, zt), F.p(b + 0.28, 0.02, zt + 0.38), F.p(a - 0.28, 0.02, zt + 0.38)])
        c = (a + b) / 2
        B.hexa(stone, [F.p(c - 0.12, 0.0, zt - 0.05), F.p(c + 0.12, 0.0, zt - 0.05), F.p(c + 0.12, 0.06, zt - 0.05), F.p(c - 0.12, 0.06, zt - 0.05),
                       F.p(c - 0.17, 0.0, zt + 0.42), F.p(c + 0.17, 0.0, zt + 0.42), F.p(c + 0.17, 0.06, zt + 0.42), F.p(c - 0.17, 0.06, zt + 0.42)][::1])

    def doorway(F, c, z0, dh):
        dw = 1.4
        a, b = c - dw / 2, c + dw / 2; d = 0.35
        B.poly(wall, [F.p(a, 0, z0), F.p(a, -d, z0), F.p(a, -d, dh), F.p(a, 0, dh)])
        B.poly(wall, [F.p(b, 0, dh), F.p(b, -d, dh), F.p(b, -d, z0), F.p(b, 0, z0)])
        B.poly(wall, [F.p(a, 0, dh), F.p(b, 0, dh), F.p(b, -d, dh), F.p(a, -d, dh)])
        B.poly(stone, [F.p(a, 0, z0), F.p(a, -d, z0), F.p(b, -d, z0), F.p(b, 0, z0)])
        B.fbox(PFX + "door", F, a, b, -d, -d + 0.06, z0, dh - 0.55)
        for k in range(2):                                                    # raised panels
            for j in range(3):
                s0 = a + 0.12 + k * dw / 2; zp = z0 + 0.15 + j * 0.55
                B.fbox(PFX + "door", F, s0, s0 + dw / 2 - 0.24, -d + 0.06, -d + 0.09, zp, zp + 0.42)
        B.poly("c_glass", [F.p(a, -d + 0.03, dh - 0.55), F.p(b, -d + 0.03, dh - 0.55), F.p(b, -d + 0.03, dh), F.p(a, -d + 0.03, dh)])
        for k in range(1, 4): B.fbox(mu, F, a + dw * k / 4 - 0.015, a + dw * k / 4 + 0.015, -d + 0.03, -d + 0.06, dh - 0.55, dh)
        # stone surround: pilasters, entablature, triangular pediment
        for s0 in (a - 0.45, b + 0.15):
            B.fbox(stone, F, s0, s0 + 0.3, 0.0, 0.16, z0, dh + 0.1)
            B.fbox(stone, F, s0 - 0.05, s0 + 0.35, 0.0, 0.2, z0, z0 + 0.3)
            B.fbox(stone, F, s0 - 0.04, s0 + 0.34, 0.0, 0.2, dh + 0.1, dh + 0.3)
        B.fbox(stone, F, a - 0.5, b + 0.5, 0.0, 0.18, dh + 0.3, dh + 0.75)
        B.fbox(stone, F, a - 0.62, b + 0.62, 0.0, 0.28, dh + 0.75, dh + 0.9)
        pk = dh + 0.9 + 0.85
        B.hexa(stone, [F.p(a - 0.62, 0.0, dh + 0.9), F.p(c, 0.0, pk), F.p(c, 0.0, pk), F.p(b + 0.62, 0.0, dh + 0.9),
                       F.p(a - 0.62, 0.28, dh + 0.9), F.p(c, 0.28, pk), F.p(c, 0.28, pk), F.p(b + 0.62, 0.28, dh + 0.9)])
        for k in range(5):                                                    # granite steps
            B.fbox("g_curb", F, a - 0.7, b + 0.7, 0.0, 0.35 * (5 - k), z0 / 5 * k, z0 / 5 * (k + 1))
        B.cyl(PFX + "mech", F.p(c, 0.35, 0)[0], F.p(c, 0.35, 0)[1], 0.02, dh + 0.9, dh + 1.0, seg=6)

    for i in range(n):
        A, Bp = P[i], P[(i + 1) % n]
        F, L = Frame.between(A, Bp)
        if L < 0.05: continue
        nb = int((L - 0.6) // bay) if L >= 3.0 else 0
        if nb < 1:                                                            # short jog: plain brick, granite base
            B.poly(wall, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, zc), F.p(0, 0, zc)])
            B.fbox("g_curb", F, 0, L, 0.0, 0.07, 0, 0.65)
        else:
            m = (L - nb * bay) / 2
            dbay = nb // 2 if (i in door_edges and nb >= 3) else None
            cols = [(m + k * bay + (bay - ww) / 2, m + k * bay + (bay + ww) / 2) for k in range(nb)]
            rows = []
            for fi, z in enumerate(floors):
                zb = z + (1.0 if fi == 0 else 0.85); zt = zb + wh + (0.25 if fi == 0 else 0)
                if zt < zc - 0.5: rows.append((fi, zb, zt))
            zs = [0.0]
            for _, zb, zt in rows: zs += [zb, zt]
            zs.append(zc)
            for j in range(0, len(zs) - 1, 2):
                B.poly(wall, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
            for fi, zb, zt in rows:
                cur = 0.0
                for k, (a, b) in enumerate(cols):
                    if fi == 0 and k == dbay:
                        c_ = (a + b) / 2
                        B.poly(wall, [F.p(cur, 0, zb), F.p(c_ - 0.7, 0, zb), F.p(c_ - 0.7, 0, zt), F.p(cur, 0, zt)])
                        cur = c_ + 0.7; continue
                    if a > cur: B.poly(wall, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                    window(F, a, b, zb, zt); cur = b
                if L > cur: B.poly(wall, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
            # door bay: fill the skipped ground opening as wall, then add the doorway in front
            if dbay is not None:
                fi, zb, zt = rows[0]
                a, b = cols[dbay]
                doorway(F, (a + b) / 2, zb, zt)
            B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.08, 0.0, 0.7)        # granite water table
            B.fbox(stone, F, -0.04, L + 0.04, 0.0, 0.1, fg - 0.15, fg + 0.15)  # belt course over ground floor
            B.fbox(stone, F, -0.03, L + 0.03, 0.0, 0.06, floors[-1] + 0.05, floors[-1] + 0.2) if len(floors) > 2 else None
            for k in range(int(L / 0.6)):                                    # cornice modillions
                s = 0.3 + k * 0.6
                if s < L - 0.2: B.fbox(PFX + "modil", F, s - 0.07, s + 0.07, 0.0, 0.38, zc - 0.3, zc - 0.1)
        # cornice: frieze, bed moulding, corona, cymatium (stepped profile)
        for (d0, d1, z0, z1) in ((0.0, 0.08, zc - 0.75, zc - 0.3), (0.0, 0.16, zc - 0.3, zc - 0.22), (0.0, 0.45, zc - 0.1, zc + 0.12), (0.0, 0.52, zc + 0.12, zc + 0.22)):
            B.fbox(stone if d1 < 0.4 else "c_lime", F, -d1, L + d1, d0, d1, z0, z1)
        # parapet + coping + balustrade panels on long runs
        B.poly(wall, [F.p(0, 0, zc), F.p(L, 0, zc), F.p(L, 0, He), F.p(0, 0, He)])
        B.poly(wall, [F.p(L, -0.35, zc + 0.22), F.p(0, -0.35, zc + 0.22), F.p(0, -0.35, He), F.p(L, -0.35, He)])
        B.fbox(stone, F, -0.05, L + 0.05, -0.42, 0.06, He, He + 0.14)
        if L > 6:
            npan = int(L // 5.0)
            for k in range(npan):
                s0 = (L - npan * 5.0) / 2 + k * 5.0 + 1.0; s1 = s0 + 3.0
                B.fbox(stone, F, s0, s1, 0.0, 0.05, zc + 0.35, zc + 0.42)
                B.fbox(stone, F, s0, s1, 0.0, 0.05, He - 0.18, He - 0.1)
                for q in range(9):
                    s = s0 + 0.17 + q * (2.66 / 8)
                    B.cyl(PFX + "balust", F.p(s, 0.05, 0)[0], F.p(s, 0.05, 0)[1], 0.07, zc + 0.42, He - 0.18, seg=8, r_top=0.055)

    # roof membrane, inset slightly so it sits inside the parapet
    B.poly("c_roofflat", [(p[0], p[1], zc + 0.22) for p in P])
    # chimneys + stair bulkheads + mechanicals placed on interior points
    def inside(x, y):
        c = False
        for i in range(n):
            (x1, y1), (x2, y2) = P[i - 1], P[i]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
        return c
    def clear(x, y, rr):
        return all(inside(x + rr * math.cos(t), y + rr * math.sin(t)) for t in [k * math.pi / 4 for k in range(8)]) and inside(x, y)
    import sc_site
    zr = zc + 0.22
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    placed = []
    tries = 0
    while len(placed) < 14 and tries < 4000:
        tries += 1
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if not clear(x, y, 3.2) or any(math.hypot(x - a, y - b) < 9 for a, b in placed): continue
        placed.append((x, y))
    for k, (x, y) in enumerate(placed):
        if k % 3 == 0:
            sc_site.chimney(B, x, y, zr, He + 2.4, wall)
        elif k % 3 == 1:                                                      # stair bulkhead w/ door
            B.box(wall, x - 1.6, x + 1.6, y - 1.3, y + 1.3, zr, zr + 2.6)
            B.box(stone, x - 1.7, x + 1.7, y - 1.4, y + 1.4, zr + 2.6, zr + 2.75)
            B.box(PFX + "door", x - 0.45, x + 0.45, y - 1.34, y - 1.3, zr, zr + 2.1)
        else:                                                                 # rooftop AHU / fan
            B.box(PFX + "mech", x - 1.2, x + 1.2, y - 0.8, y + 0.8, zr, zr + 1.3)
            B.cyl(PFX + "mech", x, y, 0.45, zr + 1.3, zr + 1.7, seg=16)
            B.pipe(PFX + "mech", (x + 1.2, y, zr + 0.6), (x + 2.6, y, zr + 0.6), 0.15)
