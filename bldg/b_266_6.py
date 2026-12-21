"""266-6: Langdell Hall (Harvard Law School library, Shepley Rutan & Coolidge 1906-29) - modelled as a long
Neoclassical Indiana-limestone block on an H/cross plan: granite plinth, rusticated ground storey with banded joints,
punched steel casements with muntin grids and stone architraves on the second storey, tall round-headed reading-room
windows with archivolts and keystones above, giant engaged Ionic colonnade on the west front of the central wing,
full entablature with dentils, balustraded parapet, low slate hipped roof with skylight monitors."""
from sc_lib import *
import math, random
import sc_site

K = "b266_6_"


def materials(M):
    M[K + "stone"] = mat_concrete(K + "stone", (0.70, 0.66, 0.58), joint_u=1.5, joint_v=0.6, rough=0.8, stain=0.3, speck=0.1)
    M[K + "rust"] = mat_concrete(K + "rust", (0.66, 0.62, 0.55), joint_u=1.8, joint_v=0.55, rough=0.85, stain=0.35, speck=0.12, joint_w=0.03)
    M[K + "trim"] = mat_concrete(K + "trim", (0.74, 0.70, 0.62), rough=0.75, stain=0.25, speck=0.08)
    M[K + "col"] = mat_concrete(K + "col", (0.76, 0.72, 0.64), rough=0.7, stain=0.3, speck=0.08)
    M[K + "dentil"] = mat_concrete(K + "dentil", (0.74, 0.70, 0.62), rough=0.75, stain=0.2, speck=0.05)
    M[K + "baluster"] = mat_concrete(K + "baluster", (0.74, 0.70, 0.62), rough=0.75, stain=0.3, speck=0.05)
    M[K + "sash"] = mat_paint(K + "sash", (0.10, 0.11, 0.10), rough=0.4, metallic=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.10, 0.11, 0.10), rough=0.4, metallic=0.4)
    M[K + "door"] = mat_paint(K + "door", (0.16, 0.10, 0.06), rough=0.45)
    M[K + "skylight"] = mat_glass(K + "skylight", tint=(0.55, 0.62, 0.62))


Z_PL = 1.0          # granite plinth top
Z_G = 5.2           # top of rusticated ground storey
Z_2 = 9.6           # second floor top / reading-room base
ROWS = [(1.9, 4.2, "g"), (6.2, 8.7, "2"), (10.6, 14.6, "arch")]


def _win(B, F, a, b, zb, zt, W, kind):
    d = 0.35
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "trim", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    S, M = K + "sash", K + "muntin"; t = 0.07
    B.fbox(S, F, a, b, -d, -d + 0.07, zb, zb + t); B.fbox(S, F, a, b, -d, -d + 0.07, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, -d + 0.07, zb, zt); B.fbox(S, F, b - t, b, -d, -d + 0.07, zb, zt)
    nv = 3; nh = max(2, int((zt - zb) / 0.55))
    for k in range(1, nv):
        s_ = a + (b - a) * k / nv
        B.fbox(M if k != 0 else S, F, s_ - 0.018, s_ + 0.018, -d + 0.01, -d + 0.05, zb, zt)
    for k in range(1, nh):
        z_ = zb + (zt - zb) * k / nh
        B.fbox(M, F, a, b, -d + 0.01, -d + 0.05, z_ - 0.018, z_ + 0.018)
    B.fbox(K + "trim", F, a - 0.12, b + 0.12, -0.02, 0.12, zb - 0.16, zb)           # sill
    if kind == "2":                                                                # architrave + cornice cap
        T = K + "trim"
        B.fbox(T, F, a - 0.2, a, 0.0, 0.07, zb, zt); B.fbox(T, F, b, b + 0.2, 0.0, 0.07, zb, zt)
        B.fbox(T, F, a - 0.2, b + 0.2, 0.0, 0.07, zt, zt + 0.2)
        B.fbox(T, F, a - 0.32, b + 0.32, 0.0, 0.2, zt + 0.35, zt + 0.5)
        B.fbox(T, F, a - 0.25, b + 0.25, 0.0, 0.08, zt + 0.2, zt + 0.35)
    elif kind == "g":                                                              # voussoir keystone in rustication
        c = (a + b) / 2
        B.fbox(K + "trim", F, c - 0.2, c + 0.2, 0.0, 0.1, zt - 0.05, zt + 0.55)
    elif kind == "arch":                                                           # round head: glass lunette + archivolt
        c, r = (a + b) / 2, (b - a) / 2; n = 10
        arc = [(c - r * math.cos(math.pi * i / n), zt + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
        B.poly("c_glass", [F.p(s, 0.005, z) for s, z in arc])
        for i in range(n):
            s0, z0 = arc[i]; s1, z1 = arc[i + 1]
            B.fbox(M, F, min(s0, s1), max(s0, s1) + 0.001, 0.006, 0.03, min(z0, z1), min(z0, z1) + 0.03) if False else None
        for k in range(1, 3):                                                      # fan muntins
            ang = math.pi * k / 3
            B.poly(M, [F.p(c - 0.02, 0.012, zt), F.p(c + 0.02, 0.012, zt),
                       F.p(c - r * math.cos(ang) + 0.02, 0.012, zt + r * math.sin(ang)), F.p(c - r * math.cos(ang) - 0.02, 0.012, zt + r * math.sin(ang))])
        B.fbox(S, F, a, b, 0.0, 0.03, zt - 0.04, zt + 0.04)
        R0, R1 = r, r + 0.35
        for i in range(n):                                                         # archivolt ring
            t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
            q = [(c - R0 * math.cos(t0), zt + R0 * math.sin(t0)), (c - R0 * math.cos(t1), zt + R0 * math.sin(t1)),
                 (c - R1 * math.cos(t1), zt + R1 * math.sin(t1)), (c - R1 * math.cos(t0), zt + R1 * math.sin(t0))]
            B.hexa(K + "trim", [F.p(s, 0.0, z) for s, z in q] + [F.p(s, 0.1, z) for s, z in q])
        B.fbox(K + "trim", F, c - 0.18, c + 0.18, 0.0, 0.16, zt + r - 0.1, zt + r + 0.55)   # keystone
        for s_ in (a - 0.3, b):                                                    # impost blocks
            B.fbox(K + "trim", F, s_, s_ + 0.3, 0.0, 0.14, zt - 0.25, zt)


def _entry(B, F, c):
    dw = 2.6; zt = 4.0; a, b = c - dw / 2, c + dw / 2; d = 0.6
    B.fbox(K + "door", F, a, c - 0.02, -d, -d + 0.08, 0.0, zt - 1.0)
    B.fbox(K + "door", F, c + 0.02, b, -d, -d + 0.08, 0.0, zt - 1.0)
    for s0 in (a + 0.15, c + 0.15):
        for z0 in (0.3, 1.6):
            B.fbox(K + "door", F, s0, s0 + dw / 2 - 0.32, -d + 0.08, -d + 0.11, z0, z0 + 1.0)
    B.fbox("c_glass", F, a, b, -d, -d + 0.03, zt - 0.95, zt)
    for k in range(1, 4):
        B.fbox(K + "muntin", F, a + dw * k / 4 - 0.02, a + dw * k / 4 + 0.02, -d + 0.03, -d + 0.07, zt - 0.95, zt)
    for s_ in (a, b):
        B.poly(K + "trim", [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(K + "trim", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    T = K + "trim"
    B.fbox(T, F, a - 0.45, a, 0.0, 0.18, 0.0, zt); B.fbox(T, F, b, b + 0.45, 0.0, 0.18, 0.0, zt)
    B.fbox(T, F, a - 0.45, b + 0.45, 0.0, 0.18, zt, zt + 0.5)
    B.fbox(T, F, a - 0.7, b + 0.7, 0.0, 0.5, zt + 0.5, zt + 0.75)
    for k in range(4):
        B.fbox("g_curb", F, a - 1.2, b + 1.2, 0.0, 0.4 * (4 - k) + 0.1, -0.6 + 0.15 * k, 0.15 * (k + 1) - 0.6 + 0.6 * (k == 3) * 0)


def _wall(B, F, L, He, door):
    W, R = K + "stone", K + "rust"
    T = K + "trim"
    if L < 2.6:
        B.poly(R, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, Z_G), F.p(0, 0, Z_G)])
        B.poly(W, [F.p(0, 0, Z_G), F.p(L, 0, Z_G), F.p(L, 0, He), F.p(0, 0, He)])
    else:
        bay, ww = 3.4, 1.55
        n = int((L - 0.6) // bay); margin = (L - n * bay) / 2
        dbay = n // 2 if (door and n >= 3) else None
        cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
        zs = [0.0]
        for zb, zt, _ in ROWS: zs += [zb, zt]
        zs.append(He)
        for j in range(0, len(zs) - 1, 2):                                          # solid bands, split at Z_G
            z0, z1 = zs[j], zs[j + 1]
            for (u0, u1, m) in ((z0, min(z1, Z_G), R), (max(z0, Z_G), z1, W)):
                if u1 > u0 + 1e-3: B.poly(m, [F.p(0, 0, u0), F.p(L, 0, u0), F.p(L, 0, u1), F.p(0, 0, u1)])
        for zb, zt, kind in ROWS:
            m = R if kind == "g" else W; cur = 0.0
            for a, b, i in cols:
                if kind == "g" and i == dbay:
                    if a - 0.55 > cur: B.poly(m, [F.p(cur, 0, zb), F.p(a - 0.55, 0, zb), F.p(a - 0.55, 0, zt), F.p(cur, 0, zt)])
                    cur = b + 0.55; continue
                if a > cur + 1e-3: B.poly(m, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                _win(B, F, a, b, zb, zt, m, kind); cur = b
            if L > cur + 1e-3: B.poly(m, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
        if dbay is not None:
            c = margin + dbay * bay + bay / 2
            B.poly(W, [F.p(c - 1.85, 0, 0), F.p(c + 1.85, 0, 0), F.p(c + 1.85, 0, 1.9), F.p(c - 1.85, 0, 1.9)][::-1]) if False else None
            _entry(B, F, c)
        # rustication channels (horizontal V-joints across ground storey)
        z = Z_PL + 0.55
        segs = []; cur = 0.0
        for a, b, i in cols:
            ea, eb = (a - 0.55, b + 0.55) if i == dbay else (a - 0.12, b + 0.12)
            segs.append((cur, ea)); cur = eb
        segs.append((cur, L))
        while z < Z_G - 0.2:
            inwin = ROWS[0][0] - 0.2 < z < ROWS[0][1] + 0.6
            for u0, u1 in (segs if inwin else [(0.0, L)]):
                if u1 > u0 + 0.05: B.fbox(T, F, u0 - 0.01, u1 + 0.01, 0.0, 0.025, z, z + 0.04)
            z += 0.6
        # pilaster strips between reading-room bays
        for i in range(n + 1):
            s_ = margin + i * bay
            if 0.3 < s_ < L - 0.3:
                B.fbox(W, F, s_ - 0.35, s_ + 0.35, 0.0, 0.12, Z_2 + 0.4, He - 1.9)
                B.fbox(T, F, s_ - 0.45, s_ + 0.45, 0.0, 0.2, He - 2.2, He - 1.9)
    B.fbox("g_curb", F, -0.06, L + 0.06, 0.0, 0.12, -0.6, Z_PL)                     # granite plinth
    B.fbox(T, F, -0.06, L + 0.06, 0.0, 0.25, Z_G - 0.1, Z_G + 0.35)                # ground-storey cornice
    B.fbox(T, F, -0.04, L + 0.04, 0.0, 0.18, Z_2 + 0.2, Z_2 + 0.55)               # reading-room sill course
    # entablature: architrave, frieze, dentils, corona, then balustraded parapet
    B.fbox(T, F, -0.05, L + 0.05, 0.0, 0.12, He - 1.9, He - 1.3)
    B.fbox(T, F, -0.08, L + 0.08, 0.0, 0.18, He - 1.3, He - 1.2)
    B.fbox(T, F, -0.3, L + 0.3, 0.0, 0.45, He - 0.55, He - 0.35)
    B.fbox(T, F, -0.6, L + 0.6, 0.0, 0.85, He - 0.35, He)
    nd = int(L / 0.28)
    for k in range(nd):
        s_ = (k + 0.5) * L / nd
        B.fbox(K + "dentil", F, s_ - 0.08, s_ + 0.08, 0.18, 0.4, He - 0.8, He - 0.55)
    B.fbox(T, F, -0.15, L + 0.15, 0.0, 0.3, He - 0.85, He - 0.8)
    zp = He; hb = 1.1
    B.fbox(T, F, -0.3, L + 0.3, -0.2, 0.3, zp, zp + 0.22)                         # plinth of balustrade
    B.fbox(T, F, -0.35, L + 0.35, -0.25, 0.35, zp + hb - 0.18, zp + hb)            # rail
    npost = max(1, int(L / 3.4))
    for k in range(npost + 1):
        s_ = k * L / npost
        B.fbox(T, F, s_ - 0.3, s_ + 0.3, -0.2, 0.3, zp + 0.22, zp + hb - 0.18)
    nb = int(L / 0.32)
    for k in range(nb):
        s_ = (k + 0.5) * L / nb
        if min(abs(s_ - j * L / npost) for j in range(npost + 1)) < 0.4: continue
        B.cyl(K + "baluster", *F.p(s_, 0.05, 0)[:2], 0.085, zp + 0.22, zp + hb - 0.18, seg=6, r_top=0.06)


def _colonnade(B, F, L, He):
    """Giant engaged Ionic order (Langdell's west front): columns standing proud of the wall over the rustication."""
    n = 8; z0, z1 = Z_G + 0.35, He - 1.9; r = 0.62
    C = K + "col"
    for i in range(n):
        s_ = 1.6 + (L - 3.2) * i / (n - 1)
        x, y, _ = F.p(s_, 1.4, 0)
        B.box(K + "trim", x - 0.8, x + 0.8, y - 0.8, y + 0.8, z0, z0 + 0.35)           # plinth
        B.cyl(C, x, y, r + 0.12, z0 + 0.35, z0 + 0.6, seg=20)                          # torus
        B.cyl(C, x, y, r, z0 + 0.6, z1 - 0.5, seg=20, r_top=r * 0.86)                  # shaft (entasis taper)
        B.cyl(C, x, y, r * 0.95, z1 - 0.5, z1 - 0.3, seg=20)                           # echinus
        B.fbox(C, F, s_ - 0.85, s_ + 0.85, 1.4 - 0.55, 1.4 + 0.55, z1 - 0.32, z1 - 0.12)  # volute band
        for sg in (-1, 1):
            vx, vy, _ = F.p(s_ + sg * 0.72, 1.4 + 0.6, 0)
            B.pipe(C, (vx, vy, z1 - 0.38), F.p(s_ + sg * 0.72, 1.4 - 0.6, z1 - 0.38), 0.2, seg=10)
        B.fbox(C, F, s_ - 0.8, s_ + 0.8, 1.4 - 0.8, 1.4 + 0.8, z1 - 0.12, z1)          # abacus
    B.fbox(K + "trim", F, 0.4, L - 0.4, 0.0, 2.3, z1, He - 1.2)                         # projecting entablature
    B.fbox(K + "trim", F, 0.2, L - 0.2, 0.0, 2.6, He - 0.4, He)
    for k in range(int((L - 0.4) / 0.28)):
        s_ = 0.3 + k * 0.28
        B.fbox(K + "dentil", F, s_, s_ + 0.16, 2.2, 2.45, He - 0.7, He - 0.45)
    B.fbox(K + "trim", F, 0.3, L - 0.3, 0.0, 2.35, He - 1.2, He - 0.7)
    B.fbox(K + "trim", F, 0.2, L - 0.2, 0.0, 2.5, He - 0.45, He - 0.4)
    B.fbox("g_curb", F, -1.0, L + 1.0, 0.0, 3.0, -0.3, Z_G + 0.35 - 4.0) if False else None
    for k in range(5):                                                                   # broad granite steps
        B.fbox("g_curb", F, 0.5, L - 0.5, 0.0, 3.0 + 0.45 * (4 - k), -0.6 + 0.15 * k, -0.45 + 0.15 * k + 0.15)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    P = sc_site.simplify(P, 0.6)
    if sc_site.area(P) < 0: P = P[::-1]
    n = len(P)
    # colonnade on the longest west-facing edge of the central cross wing; entrances on the east wing ends
    best, bi = -1, None
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if F.n[0] < -0.9 and L > 12 and L > best: best, bi = L, i
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        door = L > 14 and abs(F.n[1]) > 0.9 and i != bi
        _wall(B, F, L, He, door)
        if i == bi: _colonnade(B, F, L, He)
    # flat roof deck behind the balustrade, then a low slate hip over the inner block with skylight monitors
    zr = He + 0.2
    sc_site.cap(B, "c_roofflat", P, [], zr) if hasattr(sc_site, "cap") else None
    Pin = []
    for i in range(n):                                                                    # inset footprint 1.2 m
        p0, p1, p2 = P[i - 1], P[i], P[(i + 1) % n]
        def nrm(u, v):
            dx, dy = v[0] - u[0], v[1] - u[1]; l = math.hypot(dx, dy) or 1; return (dy / l, -dx / l)
        n1, n2 = nrm(p0, p1), nrm(p1, p2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]; bl = math.hypot(bx, by) or 1
        k = 1.2 / max(0.3, (bx * n1[0] + by * n1[1]) / bl)
        Pin.append((p1[0] - bx / bl * k, p1[1] - by / bl * k))
    # skylight monitors along the spine ridge (reading-room lanterns)
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    cx = (min(xs) + max(xs)) / 2 + 0.0
    for y0, y1 in ((140, 180), (215, 260)):
        x0, x1 = -117.5, -113.5
        B.box(K + "trim", x0, x1, y0, y1, Ht - 1.6, Ht - 1.2)
        B.hexa(K + "skylight", [(x0, y0, Ht - 1.2), (x1, y0, Ht - 1.2), (x1, y1, Ht - 1.2), (x0, y1, Ht - 1.2),
                                 (cx * 0 + (x0 + x1) / 2 - 0.05, y0 + 0.5, Ht + 0.3), ((x0 + x1) / 2 + 0.05, y0 + 0.5, Ht + 0.3),
                                 ((x0 + x1) / 2 + 0.05, y1 - 0.5, Ht + 0.3), ((x0 + x1) / 2 - 0.05, y1 - 0.5, Ht + 0.3)])
        for y in range(int(y0) + 2, int(y1), 2):
            B.beam(K + "muntin", ((x0 + x1) / 2, y, Ht + 0.32), (x0, y, Ht - 1.18), w=0.05, h=0.05)
            B.beam(K + "muntin", ((x0 + x1) / 2, y, Ht + 0.32), (x1, y, Ht - 1.18), w=0.05, h=0.05)
    # rooftop mechanical penthouse on the cross wing
    B.box("c_roofflat", -150, -142, 194, 204, zr, zr + 2.6)
    for k in range(3):
        B.cyl(K + "sash", -148 + k * 2.5, 199, 0.35, zr + 2.6, zr + 3.4, seg=10)
