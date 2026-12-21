"""433-12: Leverett House Towers (McKinlock / F & G towers, 1960) - 13-storey brick tower with exposed concrete
floor bands and columns, punched aluminium windows, flat roof with parapet and mechanical penthouse."""
from sc_lib import *
import math


def materials(M):
    M["b433_12_alu"] = mat_paint("B433_12_Alu_Frame", (0.30, 0.30, 0.29), rough=0.35, metallic=0.8, dirt=0.2)
    M["b433_12_mull"] = mat_paint("B433_12_Alu_Mullion", (0.26, 0.26, 0.25), rough=0.35, metallic=0.8, dirt=0.2)
    M["b433_12_louver"] = mat_paint("B433_12_Louver", (0.20, 0.20, 0.19), rough=0.5, metallic=0.5, dirt=0.3)
    M["b433_12_unit"] = mat_paint("B433_12_RTU", (0.52, 0.52, 0.50), rough=0.45, metallic=0.3, dirt=0.3)


def _area(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


def _window(B, F, s0, s1, z0, z1, mull=True):
    w = s1 - s0
    B.fbox("c_glass", F, s0, s1, 0.02, 0.05, z0, z1)
    fw = 0.07
    B.fbox("b433_12_alu", F, s0, s1, 0.05, 0.12, z0, z0 + fw)
    B.fbox("b433_12_alu", F, s0, s1, 0.05, 0.12, z1 - fw, z1)
    B.fbox("b433_12_alu", F, s0, s0 + fw, 0.05, 0.12, z0, z1)
    B.fbox("b433_12_alu", F, s1 - fw, s1, 0.05, 0.12, z0, z1)
    if mull:
        m = (s0 + s1) / 2
        B.fbox("b433_12_mull", F, m - 0.035, m + 0.035, 0.05, 0.11, z0, z1)
        zt = z0 + (z1 - z0) * 0.3                                   # hopper transom
        B.fbox("b433_12_mull", F, s0, s1, 0.05, 0.11, zt - 0.03, zt + 0.03)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if _area(P) < 0: P = P[::-1]
    n = len(P)
    D = 0.24                                    # brick skin depth proud of core
    zg = 4.6                                    # ground floor height
    zpar = He                                   # roof level
    nf = max(1, round((zpar - zg - 0.3) / 3.1)); fh = (zpar - zg - 0.3) / nf
    floors = [zg + i * fh for i in range(nf)]
    B.prism("c_brick2", P, 0.0, zpar, cap_m="c_roofflat")
    edges = sorted(range(n), key=lambda i: -math.dist(P[i], P[(i + 1) % n]))
    entry = edges[0]
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        # ground-floor base: cast concrete plinth with storefront glazing
        B.fbox("c_modern", F, 0, L, 0, 0.36, 0, 0.45)
        B.fbox("c_modern", F, 0, L, 0, 0.36, zg - 0.35, zg + 0.3)          # 2nd-floor slab edge
        # parapet & coping
        B.fbox("c_brick1", F, 0, L, 0, D, zpar, zpar + 1.1)
        B.fbox("c_modern", F, -0.05, L + 0.05, -0.25, D + 0.06, zpar + 1.1, zpar + 1.3)
        B.fbox("c_modern", F, 0, L, 0, 0.34, zpar - 0.3, zpar)
        if L < 3.0:
            B.fbox("c_brick1", F, 0, L, 0, D, zg + 0.3, zpar - 0.3)
            B.fbox("c_modern", F, 0, L, 0, D, 0.45, zg - 0.35)
            continue
        nb = max(1, round(L / 3.2)); bw = L / nb
        # concrete columns at every second bay line (and wall ends)
        cols = [k * bw for k in range(0, nb + 1, 2)]
        if nb % 2: cols.append(L)
        for s in cols:
            s0, s1 = max(0, s - 0.28), min(L, s + 0.28)
            B.fbox("c_modern", F, s0, s1, 0, 0.36, 0.45, zpar - 0.3)
        # ground floor storefront / lobby
        for k in range(nb):
            s0, s1 = k * bw + 0.3, (k + 1) * bw - 0.3
            if s1 - s0 < 0.6: continue
            if i == entry and k == nb // 2:
                B.fbox("c_door", F, s0 + 0.2, s1 - 0.2, 0.0, 0.06, 0.45, 2.8)
                B.fbox("b433_12_alu", F, (s0 + s1) / 2 - 0.04, (s0 + s1) / 2 + 0.04, 0.06, 0.12, 0.45, 2.8)
                for sx in (s0 + 0.5, s1 - 0.5):
                    B.fbox("b433_12_mull", F, sx - 0.06, sx + 0.06, 0.06, 0.14, 0.95, 1.0)   # push bars
                _window(B, F, s0, s1, 2.9, zg - 0.45, mull=False)
                B.fbox("c_modern", F, s0 - 0.6, s1 + 0.6, 0.0, 2.2, 3.0, 3.25)          # canopy slab
                B.fbox("b433_12_alu", F, s0 - 0.6, s1 + 0.6, 2.15, 2.25, 2.9, 3.3)
                B.fbox("c_modern", F, s0 - 0.6, s1 + 0.6, 0.0, 2.6, 0.0, 0.15)          # entry step
            else:
                B.fbox("c_modern", F, s0, s1, 0, 0.2, 0.45, 0.9)
                _window(B, F, s0, s1, 0.9, zg - 0.45)
        # typical floors: brick piers / sill panels / lintels with punched windows
        for z in floors:
            z1 = z + fh
            B.fbox("c_modern", F, 0, L, 0, 0.32, z1 - 0.12, z1 + 0.12) if z1 < zpar - 0.4 else None
            for k in range(nb):
                a0, a1 = k * bw + (0.28 if k % 2 == 0 else 0.0), (k + 1) * bw - (0.28 if (k + 1) % 2 == 0 or k == nb - 1 else 0.0)
                ws0, ws1 = k * bw + 0.55, (k + 1) * bw - 0.55
                wz0, wz1 = z + 0.95, z1 - 0.45
                B.fbox("c_brick1", F, a0, a1, 0, D, z + 0.3 if z > zg else z + 0.3, wz0)        # sill panel
                B.fbox("c_brick1", F, a0, a1, 0, D, wz1, z1 - 0.12)                          # lintel band
                B.fbox("c_brick1", F, a0, ws0, 0, D, wz0, wz1)                               # piers
                B.fbox("c_brick1", F, ws1, a1, 0, D, wz0, wz1)
                B.fbox("c_lime", F, ws0 - 0.04, ws1 + 0.04, 0, D + 0.06, wz0 - 0.08, wz0)    # precast sill
                _window(B, F, ws0, ws1, wz0, wz1)
                if (k + int(z)) % 5 == 0:                                                     # through-wall AC sleeve
                    B.fbox("b433_12_louver", F, ws0 + 0.15, ws0 + 0.75, 0.0, 0.1, z + 0.45, z + 0.85)
    # ---- roof: mechanical penthouse aligned with the longest wall
    a, b = P[entry], P[(entry + 1) % n]
    tx, ty = b[0] - a[0], b[1] - a[1]; tl = math.hypot(tx, ty); tx, ty = tx / tl, ty / tl
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    hw, hd = 8.0, 4.5
    Fp = Frame(cx - tx * hw + ty * hd, cy - ty * hw - tx * hd, tx, ty)        # frame along penthouse south face
    def rect(F, s0, s1, d0, d1, z0, z1, m): B.fbox(m, F, s0, s1, d0, d1, z0, z1)
    # build penthouse as a box in frame coordinates: s 0..2hw, d -2hd..0 (inward)
    rect(Fp, 0, 2 * hw, -2 * hd, 0, zpar, Ht - 0.3, "c_brick1")
    rect(Fp, -0.15, 2 * hw + 0.15, -2 * hd - 0.15, 0.15, Ht - 0.3, Ht, "c_modern")
    for k in range(4):                                   # louvre banks on the long sides
        s0 = 1.5 + k * 3.5
        for d0, d1 in ((0, 0.12), (-2 * hd - 0.12, -2 * hd)):
            rect(Fp, s0, s0 + 2.4, d0, d1, zpar + 1.8, zpar + 3.8, "b433_12_louver")
            for j in range(9):
                zz = zpar + 1.85 + j * 0.22
                rect(Fp, s0, s0 + 2.4, d0 - 0.02 if d0 < -1 else d1, (d0 if d0 < -1 else d1 + 0.06), zz, zz + 0.05, "b433_12_mull")
    rect(Fp, 2 * hw - 2.0, 2 * hw - 1.0, 0, 0.06, zpar, zpar + 2.2, "c_door")     # roof access door
    # rooftop units, vents, cooling tower
    for (s, d, w, dd, h) in ((-4.0, 3.0, 2.4, 1.6, 1.4), (2 * hw + 2.0, 2.5, 2.0, 1.4, 1.2), (5.0, 3.5, 1.2, 1.2, 0.9),
                             (12.0, -2 * hd - 3.0, 2.6, 1.8, 1.6)):
        rect(Fp, s, s + w, d, d + dd, zpar, zpar + h, "b433_12_unit")
        rect(Fp, s + 0.2, s + w - 0.2, d + 0.2, d + dd - 0.2, zpar + h, zpar + h + 0.08, "b433_12_louver")
    for s, d in ((-2.0, -2 * hd - 1.5), (18.0, -3.0), (1.0, 5.0)):
        p = Fp.p(s, d, 0)
        B.cyl("b433_12_alu", p[0], p[1], 0.18, zpar, zpar + 0.9, seg=12)
        B.cyl("b433_12_alu", p[0], p[1], 0.3, zpar + 0.9, zpar + 1.05, seg=12)
    # antenna mast
    p = Fp.p(hw, -hd, 0)
    B.pipe("b433_12_alu", (p[0], p[1], Ht), (p[0], p[1], Ht + 4.0), 0.06, seg=8)
