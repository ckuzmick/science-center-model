"""318-20: Hollis Hall (1763), Old Yard west row along Mass Ave - Georgian red-brick dormitory:
raised granite basement, 3 storeys of 6-over-6 sash under splayed brick jack arches, granite sills,
stone belt course, modillioned wood cornice, hipped slate roof with paired chimneys, panelled entries
with fanlights on the Yard (east) side."""
from sc_lib import *
import math
import sc_site

PFX = "b318_20_"


def materials(M):
    M[PFX + "brick"] = M.get("c_brick1")
    M[PFX + "sash"] = mat_paint(PFX + "sash", (0.72, 0.71, 0.67), rough=0.4, dirt=0.12)
    M[PFX + "muntin"] = mat_paint(PFX + "muntin", (0.74, 0.73, 0.69), rough=0.4, dirt=0.1)
    M[PFX + "arch"] = mat_pbr(PFX + "arch", "red_brick_03", 1.0, (0.30, 0.12, 0.08), sat=1.0, mottle=0.1)
    M[PFX + "cornice"] = mat_paint(PFX + "cornice", (0.70, 0.69, 0.64), rough=0.45, dirt=0.2)
    M[PFX + "modillion"] = mat_paint(PFX + "modillion", (0.70, 0.69, 0.64), rough=0.45, dirt=0.2)
    M[PFX + "door"] = mat_paint(PFX + "door", (0.03, 0.06, 0.035), rough=0.3, dirt=0.08)


def _opening(B, F, a, b, zb, zt, W):
    d = 0.24
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm, mm = PFX + "sash", PFX + "muntin"
    t = 0.07
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t + 0.04)
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt)
    B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.07, zm - 0.035, zm + 0.035)          # meeting rail
    # 6-over-6 muntins
    for k in (1, 2):
        s = a + (b - a) * k / 3
        B.fbox(mm, F, s - 0.014, s + 0.014, -d, -d + 0.035, zb, zt)
    for z0, z1 in ((zb, zm), (zm, zt)):
        zz = (z0 + z1) / 2
        B.fbox(mm, F, a, b, -d, -d + 0.035, zz - 0.014, zz + 0.014)
    # granite sill + splayed brick jack arch with keystone-less flat soffit
    B.fbox("c_lime", F, a - 0.08, b + 0.08, -0.03, 0.07, zb - 0.1, zb)
    sp = 0.18
    B.poly(PFX + "arch", [F.p(a - 0.02, 0.025, zt), F.p(b + 0.02, 0.025, zt), F.p(b + sp, 0.025, zt + 0.34), F.p(a - sp, 0.025, zt + 0.34)])
    B.poly(PFX + "arch", [F.p(a - 0.02, 0.0, zt), F.p(a - 0.02, 0.025, zt), F.p(a - sp, 0.025, zt + 0.34), F.p(a - sp, 0.0, zt + 0.34)])
    B.poly(PFX + "arch", [F.p(b + sp, 0.0, zt + 0.34), F.p(b + sp, 0.025, zt + 0.34), F.p(b + 0.02, 0.025, zt), F.p(b + 0.02, 0.0, zt)])
    B.poly(PFX + "arch", [F.p(a - sp, 0.025, zt + 0.34), F.p(b + sp, 0.025, zt + 0.34), F.p(b + sp, 0.0, zt + 0.34), F.p(a - sp, 0.0, zt + 0.34)])


def _door(B, F, c, W):
    dw, zb = 1.2, 0.75
    zt = zb + 2.35
    d = 0.3
    for s_ in (c - dw / 2, c + dw / 2):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt + 0.6), F.p(s_, 0, zt + 0.6)])
    B.poly(W, [F.p(c - dw / 2, 0, zt + 0.6), F.p(c + dw / 2, 0, zt + 0.6), F.p(c + dw / 2, -d, zt + 0.6), F.p(c - dw / 2, -d, zt + 0.6)])
    B.fbox(PFX + "door", F, c - dw / 2, c + dw / 2, -d, -d + 0.05, zb, zt)
    for k in range(2):                                                         # raised panels
        for j in range(3):
            s0 = c - dw / 2 + 0.1 + k * (dw / 2 - 0.05); z0 = zb + 0.15 + j * 0.72
            B.fbox(PFX + "door", F, s0, s0 + dw / 2 - 0.15, -d + 0.05, -d + 0.08, z0, z0 + 0.6)
    B.fbox(PFX + "sash", F, c - dw / 2, c + dw / 2, -d, -d + 0.07, zt, zt + 0.08)
    B.poly("c_glass", [F.p(c - dw / 2, -d + 0.01, zt + 0.08), F.p(c + dw / 2, -d + 0.01, zt + 0.08), F.p(c + dw / 2, -d + 0.01, zt + 0.6), F.p(c - dw / 2, -d + 0.01, zt + 0.6)])
    for k in range(1, 5):
        s = c - dw / 2 + dw * k / 5
        B.fbox(PFX + "muntin", F, s - 0.015, s + 0.015, -d + 0.01, -d + 0.04, zt + 0.08, zt + 0.6)
    # pilasters + entablature + pediment
    for s0 in (c - dw / 2 - 0.42, c + dw / 2 + 0.1):
        B.fbox(PFX + "cornice", F, s0, s0 + 0.32, 0.0, 0.14, zb, zt + 0.6)
        B.fbox(PFX + "cornice", F, s0 - 0.04, s0 + 0.36, 0.0, 0.18, zt + 0.6 - 0.12, zt + 0.6)
    B.fbox(PFX + "cornice", F, c - dw / 2 - 0.5, c + dw / 2 + 0.5, 0.0, 0.22, zt + 0.6, zt + 0.95)
    zp = zt + 0.95; hw = dw / 2 + 0.6
    B.hexa(PFX + "cornice", [F.p(c - hw, 0.3, zp), F.p(c + hw, 0.3, zp), F.p(c + hw, 0.0, zp), F.p(c - hw, 0.0, zp),
                             F.p(c, 0.3, zp + 0.55), F.p(c, 0.3, zp + 0.55), F.p(c, 0.0, zp + 0.55), F.p(c, 0.0, zp + 0.55)])
    for k in range(4):                                                          # granite steps
        B.fbox("g_curb", F, c - dw / 2 - 0.5, c + dw / 2 + 0.5, 0.0, 0.35 * (4 - k) + 0.1, 0.1 + 0.16 * k - 0.1, 0.1 + 0.16 * (k + 1))
    # iron handrails
    for s_ in (c - dw / 2 - 0.45, c + dw / 2 + 0.45):
        B.pipe(PFX + "muntin" if False else "c_door", F.p(s_, 1.5, 0.95), F.p(s_, 0.1, zb + 0.9), 0.02, seg=6)
        B.pipe("c_door", F.p(s_, 1.5, 0.1), F.p(s_, 1.5, 0.95), 0.018, seg=6)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = PFX + "brick"
    n = len(P)
    zbase = 0.75                       # raised granite basement / water table
    fl = (He - zbase - 0.5) / 3.0      # three storeys
    rows = []
    for k in range(3):
        z = zbase + k * fl
        zb = z + 0.75; zt = min(zb + 1.85, z + fl - 0.45)
        rows.append((zb, zt))
    # find the main Yard-side (east-facing) long walls for entrances
    edges = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        edges.append((F, L))
    door_edges = sorted([i for i in range(n) if edges[i][1] > 9 and edges[i][0].n[0] > 0.5], key=lambda i: -edges[i][1])[:2]
    bay = 2.55; ww = 1.05
    for i, (F, L) in enumerate(edges):
        if L < 0.05: continue
        # granite basement
        B.fbox("g_curb", F, 0, L, -0.02, 0.06, 0.0, zbase)
        B.fbox("g_curb", F, 0, L, -0.02, 0.1, zbase - 0.08, zbase + 0.04)
        nb = int((L - 0.8) // bay)
        door = None
        if i in door_edges and nb >= 3: door = nb // 2
        cols = []
        if nb >= 1:
            m = (L - nb * bay) / 2
            cols = [(m + j * bay + (bay - ww) / 2, m + j * bay + (bay + ww) / 2, j) for j in range(nb)]
        zs = [zbase]
        for zb, zt in rows: zs += [zb, zt]
        zs.append(He)
        if not cols:
            B.poly(W, [F.p(0, 0, zbase), F.p(L, 0, zbase), F.p(L, 0, He), F.p(0, 0, He)])
            continue
        for j in range(0, len(zs) - 1, 2):
            B.poly(W, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
        for ri, (zb, zt) in enumerate(rows):
            cur = 0.0
            for a, b, j in cols:
                if ri == 0 and j == door:
                    continue
                if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                _opening(B, F, a, b, zb, zt, W); cur = b
            if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
        if door is not None:
            c = (cols[door][0] + cols[door][1]) / 2
            dw = 1.2
            z0, z1 = rows[0]
            # wall pieces around door opening within row 0 band
            a0, b0 = c - dw / 2, c + dw / 2
            prev_b = max([cb for ca, cb, j in cols if cb <= a0 + 1e-6] + [0.0])
            next_a = min([ca for ca, cb, j in cols if ca >= b0 - 1e-6] + [L])
            # row-0 loop skipped door bay: fill pier from previous window to next
            B.poly(W, [F.p(prev_b, 0, z0), F.p(a0, 0, z0), F.p(a0, 0, z1), F.p(prev_b, 0, z1)])
            B.poly(W, [F.p(b0, 0, z0), F.p(next_a, 0, z0), F.p(next_a, 0, z1), F.p(b0, 0, z1)])
            # the base band below row 0 (zbase..z0) already drawn as solid; door cut is illustrated as recessed door set on face
            _door(B, F, c, W)
        # stone belt course between 1st and 2nd storey
        zbelt = zbase + fl
        B.fbox("c_lime", F, -0.04, L + 0.04, 0.0, 0.07, zbelt - 0.1, zbelt + 0.12)
        # wooden cornice: fascia, bed mould, modillions, corona, cymatium
        B.fbox(PFX + "cornice", F, -0.05, L + 0.05, 0.0, 0.08, He - 0.45, He - 0.15)
        B.fbox(PFX + "cornice", F, -0.1, L + 0.1, 0.0, 0.16, He - 0.15, He - 0.05)
        nm = int(L / 0.45)
        for k in range(nm):
            s = (k + 0.5) * L / nm
            B.fbox(PFX + "modillion", F, s - 0.05, s + 0.05, 0.16, 0.42, He - 0.05, He + 0.05)
        B.fbox(PFX + "cornice", F, -0.5, L + 0.5, 0.0, 0.5, He + 0.05, He + 0.2)
        B.fbox(PFX + "cornice", F, -0.55, L + 0.55, 0.0, 0.56, He + 0.2, He + 0.3)
    # oriented frame along the long axis
    i0 = max(range(n), key=lambda i: edges[i][1])
    F0, L0 = edges[i0]
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    ang = math.atan2(F0.t[1], F0.t[0])
    tx, ty = F0.t; nx, ny = -ty, tx
    ss = [(p[0] - cx) * tx + (p[1] - cy) * ty for p in P]
    nn = [(p[0] - cx) * nx + (p[1] - cy) * ny for p in P]
    smin, smax, nmin, nmax = min(ss), max(ss), min(nn), max(nn)
    def W2(s, q, z): return (cx + tx * s + nx * q, cy + ty * s + ny * q, z)
    # roof deck over the full plan (closes notches), then hipped slate roof on the oriented rectangle
    zr = He + 0.3
    sc_site.cap(B, PFX + "cornice", P, [], zr)
    e = 0.35
    s0, s1, q0, q1 = smin - e, smax + e, nmin - e, nmax + e
    hw = (q1 - q0) / 2; qm = (q0 + q1) / 2
    zt = max(zr + 2.0, Ht)
    rs = hw * 0.95
    A, Bq, C, D = W2(s0, q0, zr), W2(s1, q0, zr), W2(s1, q1, zr), W2(s0, q1, zr)
    R0, R1 = W2(s0 + rs, qm, zt), W2(s1 - rs, qm, zt)
    B.poly("c_slate", [A, Bq, R1, R0]); B.poly("c_slate", [C, D, R0, R1])
    B.poly("c_slate", [Bq, C, R1]); B.poly("c_slate", [D, A, R0])
    B.poly("c_slate", [A, D, C, Bq])
    # copper ridge and hip flashing
    B.pipe("c_copper", R0, R1, 0.07, seg=8)
    for pc, pr in ((A, R0), (D, R0), (Bq, R1), (C, R1)):
        B.pipe("c_copper", pc, pr, 0.05, seg=6)
    # gutters (half-round copper) along eaves
    for p1, p2 in ((A, Bq), (Bq, C), (C, D), (D, A)):
        B.pipe("c_copper", (p1[0], p1[1], zr - 0.05), (p2[0], p2[1], zr - 0.05), 0.08, seg=8)
    # roof dormers? Hollis has none; add roof hatch + lightning rods at ridge ends
    for R in (R0, R1):
        B.pipe("c_door", R, (R[0], R[1], R[2] + 1.2), 0.012, seg=4)
    for f in (0.22, 0.42, 0.58, 0.78):
        s = smin + (smax - smin) * f
        x, y, _ = W2(s, qm, 0)
        for side in (-1.0, 1.0):
            xx = x + nx * side * 1.0; yy = y + ny * side * 1.0
            sc_site.chimney(B, xx, yy, zr, zt + 1.3, W, ang)
