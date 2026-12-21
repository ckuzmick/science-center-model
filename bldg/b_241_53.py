"""241-53: William James Hall (Minoru Yamasaki, 1963-65) - 15-storey white precast-concrete slab at Kirkland St /
Divinity Ave.  Modelled as: recessed glazed ground storey behind pilotis, 14 office floors of continuous slender
precast vertical fins with deep-set bronze-framed windows over precast spandrels, solid attic band with coping,
flat roof with set-back mechanical penthouse (louvred), rooftop units, and a north service-core projection."""
from sc_lib import *
import math

K = "b241_53_"


def materials(M):
    M[K + "precast"] = mat_concrete(K + "precast", (0.70, 0.69, 0.65), joint_u=0.0, joint_v=3.8, rough=0.78, stain=0.35, speck=0.1)
    M[K + "fin"] = mat_concrete(K + "fin", (0.73, 0.72, 0.68), rough=0.72, stain=0.3, speck=0.08)
    M[K + "frame"] = mat_paint(K + "frame", (0.07, 0.06, 0.05), rough=0.35, metallic=0.6)
    M[K + "mullion"] = mat_paint(K + "mullion", (0.07, 0.06, 0.05), rough=0.35, metallic=0.6)
    M[K + "louver"] = mat_paint(K + "louver", (0.32, 0.32, 0.30), rough=0.5, metallic=0.5)
    M[K + "mech"] = mat_paint(K + "mech", (0.45, 0.46, 0.45), rough=0.45, metallic=0.4)
    M[K + "door"] = mat_paint(K + "door", (0.09, 0.08, 0.07), rough=0.3, metallic=0.7)


Z_G = 4.6          # ground storey (recessed lobby)
FH = 3.8           # office floor height
NF = 14
SP = 1.05          # spandrel height
PITCH = 1.55


def _ccw(P):
    a = 0.0
    for i in range(len(P)):
        x0, y0 = P[i]; x1, y1 = P[(i + 1) % len(P)]
        a += x0 * y1 - x1 * y0
    return P if a > 0 else P[::-1]


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    n = len(P)
    PC, FN, FR, MU = K + "precast", K + "fin", K + "frame", K + "mullion"
    z_top_floor = Z_G + NF * FH
    z_par = max(He, z_top_floor + 1.6)
    z_roof = z_par - 0.8
    # convexity at each vertex
    conv = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        conv.append(cr > 0)
    INS = 1.4
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.5: continue
        cs, ce = conv[i], conv[(i + 1) % n]
        # ---------------- ground storey: recessed glass wall, soffit, pilotis
        g0 = INS if cs else -INS; g1 = L - INS if ce else L + INS
        B.poly("c_glass", [F.p(g0, -INS, 0.3), F.p(g1, -INS, 0.3), F.p(g1, -INS, Z_G - 0.5), F.p(g0, -INS, Z_G - 0.5)])
        B.fbox(PC, F, g0, g1, -INS - 0.1, -INS, 0.0, 0.3)
        B.fbox(PC, F, g0, g1, -INS - 0.3, -INS + 0.05, Z_G - 0.5, Z_G - 0.3)
        nm = max(1, int((g1 - g0) / 1.8))
        for k in range(nm + 1):
            s_ = g0 + (g1 - g0) * k / nm
            B.fbox(FR, F, s_ - 0.05, s_ + 0.05, -INS, -INS + 0.08, 0.3, Z_G - 0.5)
        B.fbox(FR, F, g0, g1, -INS, -INS + 0.06, 2.6, 2.68)
        s0 = 0.0 if cs else -INS; s1 = L if ce else L + INS
        B.fbox(PC, F, s0, s1, -INS - 0.3, 0.12, Z_G - 0.3, Z_G + 0.2)            # soffit / transfer beam
        B.poly(PC, [F.p(s1, 0.12, Z_G - 0.3), F.p(s0, 0.12, Z_G - 0.3), F.p(s0, -INS - 0.3, Z_G - 0.3), F.p(s1, -INS - 0.3, Z_G - 0.3)])
        # pilotis: tapering precast columns every ~4 bays
        nb = max(1, round((L - 1.2) / PITCH))
        fins = [0.6 + (L - 1.2) * k / nb for k in range(nb + 1)]
        for k, s_ in enumerate(fins):
            if k % 4 == 0 or k == len(fins) - 1:
                B.fbox(FN, F, s_ - 0.22, s_ + 0.22, -0.5, 0.1, 0.0, Z_G - 0.3)
                B.fbox(FN, F, s_ - 0.3, s_ + 0.3, -0.55, 0.15, 0.0, 0.15)
        # entrance on the longest edge
        if L > 40:
            c = L / 2
            B.fbox(K + "door", F, c - 2.4, c + 2.4, -INS - 0.05, -INS + 0.12, 0.0, 3.0)
            for s_ in (c - 2.4, c - 1.2, c, c + 1.2, c + 2.4):
                B.fbox(FR, F, s_ - 0.04, s_ + 0.04, -INS, -INS + 0.16, 0.0, 3.0)
            B.poly("c_glass", [F.p(c - 2.35, -INS + 0.13, 0.05), F.p(c + 2.35, -INS + 0.13, 0.05), F.p(c + 2.35, -INS + 0.13, 2.85), F.p(c - 2.35, -INS + 0.13, 2.85)])
            for d_ in (-0.25, 0.25):
                B.fbox(FR, F, c - 1.25 + d_ * 2, c - 1.2 + d_ * 2, -INS + 0.14, -INS + 0.24, 1.0, 1.05)
            B.fbox(PC, F, c - 3.5, c + 3.5, -0.5, 1.8, Z_G - 1.3, Z_G - 1.1)    # thin entrance canopy
            B.fbox(PC, F, c - 4.0, c + 4.0, 0.0, 2.4, -0.05, 0.12)             # landing
        # ---------------- office floors
        sA = 0.0; sB = L
        for f in range(NF):
            z0 = Z_G + f * FH + 0.2
            B.fbox(PC, F, sA, sB, -0.3, 0.06, z0, z0 + SP)                      # spandrel
            B.fbox(PC, F, sA, sB, -0.3, 0.1, z0 + SP - 0.06, z0 + SP)          # sill ledge
            zg0, zg1 = z0 + SP, z0 + FH
            B.poly("c_glass", [F.p(sA, -0.3, zg0), F.p(sB, -0.3, zg0), F.p(sB, -0.3, zg1), F.p(sA, -0.3, zg1)])
            for k in range(len(fins) - 1):
                a_, b_ = fins[k] + 0.13, fins[k + 1] - 0.13
                if b_ - a_ < 0.3: continue
                B.fbox(FR, F, a_, b_, -0.3, -0.22, zg1 - 0.07, zg1)
                B.fbox(FR, F, a_, b_, -0.3, -0.22, zg0, zg0 + 0.07)
                zt = zg0 + 0.55
                B.fbox(MU, F, a_, b_, -0.3, -0.24, zt - 0.03, zt + 0.03)           # hopper transom
            # floor-edge reveal
        # vertical fins: continuous from soffit to attic
        for s_ in fins:
            B.fbox(FN, F, s_ - 0.13, s_ + 0.13, -0.3, 0.42, Z_G + 0.2, z_top_floor + 0.2)
            B.fbox(FN, F, s_ - 0.17, s_ + 0.17, -0.3, 0.46, z_top_floor + 0.2, z_top_floor + 0.5)   # fin capital
        # corner piers
        B.fbox(PC, F, 0, 0.47, -0.8, 0.06, Z_G + 0.2, z_top_floor + 0.2)
        B.fbox(PC, F, L - 0.47, L, -0.8, 0.06, Z_G + 0.2, z_top_floor + 0.2)
        # ---------------- attic band, coping, roof upstand
        B.fbox(PC, F, 0.0, L, -0.3, 0.14, z_top_floor + 0.2, z_par)
        B.fbox(PC, F, 0.0, L, -0.2, 0.2, z_top_floor + 0.9, z_top_floor + 1.0)
        B.fbox(PC, F, -0.0, L, -0.45, 0.24, z_par, z_par + 0.2)
    # roof
    B.poly("c_roofflat", [(p[0], p[1], z_roof) for p in P])
    # mechanical penthouse on the main slab
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    ysort = sorted(ys)
    x0, x1 = min(xs), max(xs); y0 = min(ys); y1 = ysort[-3]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, d = (x1 - x0) * 0.55, (y1 - y0) * 0.55
    hx0, hx1, hy0, hy1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    zt = max(Ht, z_roof + 3.5)
    B.box(PC, hx0, hx1, hy0, hy1, z_roof, zt - 0.3)
    B.box(PC, hx0 - 0.15, hx1 + 0.15, hy0 - 0.15, hy1 + 0.15, zt - 0.3, zt)
    for Fh, Lh in rect_frames(hx0, hx1, hy0, hy1).values():
        nl = int(Lh / 3.2)
        for k in range(nl):
            s0 = 0.6 + k * (Lh - 1.2) / nl; s1 = s0 + (Lh - 1.2) / nl - 0.5
            B.fbox(K + "louver", Fh, s0, s1, -0.05, 0.02, z_roof + 0.8, zt - 1.0)
            for j in range(10):
                zz = z_roof + 0.9 + j * (zt - 1.9 - z_roof) / 9
                B.fbox(K + "louver", Fh, s0, s1, 0.0, 0.12, zz - 0.03, zz + 0.03)
    # rooftop units and exhaust stacks
    for (ux, uy) in ((x0 + 3.0, y0 + 3.0), (x1 - 4.5, y0 + 3.0), (x0 + 3.0, y1 - 3.5)):
        B.box(K + "mech", ux, ux + 2.4, uy, uy + 1.6, z_roof, z_roof + 1.5)
        B.cyl(K + "mech", ux + 1.2, uy + 0.8, 0.45, z_roof + 1.5, z_roof + 1.8, seg=16)
    for j in range(3):
        B.cyl(K + "mech", hx1 - 1.5 - j * 1.6, hy1 - 1.2, 0.3, zt, zt + 2.2, seg=16)
    # north core projection gets its own taller stair bulkhead
    nx = [p for p in P if p[1] > y1 + 1.0]
    if nx:
        bx0 = min(p[0] for p in nx); bx1 = max(p[0] for p in nx); by1 = max(p[1] for p in nx)
        B.box(PC, bx0 + 0.8, bx1 - 0.8, y1 - 2.0, by1 - 0.8, z_roof, z_roof + 3.2)
