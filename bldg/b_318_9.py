"""318-9: Holworthy Hall (1812, Loammi Baldwin), north side of the Old Yard.
Federal-style four-storey red-brick dormitory: regular rows of 12-over-12 double-hung sash in plain brick reveals with
granite sills and flat granite lintels, granite water table, three granite-framed entries on the Yard (south) front,
white wooden modillion cornice, low hipped slate roof with paired brick chimney stacks along the ridge."""
from sc_lib import *
import math, random
import sc_site

K = "b318_9_"
NF = 4


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.33, 0.12, 0.07), rough=0.85)
    M[K + "granite"] = M.get("g_curb") or mat_concrete(K + "granite", (0.55, 0.54, 0.52))
    M[K + "sash"] = mat_paint(K + "sash", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "cornice"] = mat_paint(K + "cornice", (0.88, 0.87, 0.83), rough=0.45)
    M[K + "modillion"] = mat_paint(K + "modillion", (0.88, 0.87, 0.83), rough=0.45)
    M[K + "door"] = mat_paint(K + "door", (0.10, 0.07, 0.05), rough=0.35)


def _window(B, F, a, b, zb, zt, W):
    d = 0.32
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(W, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    S = K + "sash"; t = 0.07; f0, f1 = -d, -d + 0.07
    B.fbox(S, F, a, b, f0, f1, zb, zb + t); B.fbox(S, F, a, b, f0, f1, zt - t, zt)
    B.fbox(S, F, a, a + t, f0, f1, zb, zt); B.fbox(S, F, b - t, b, f0, f1, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, f0, f1 + 0.03, zm - 0.035, zm + 0.035)                 # meeting rail
    Mu = K + "muntin"
    for k in (1, 2, 3):                                                       # 4 lights wide
        s_ = a + (b - a) * k / 4
        B.fbox(Mu, F, s_ - 0.013, s_ + 0.013, f0, f0 + 0.04, zb, zt)
    for z0, z1 in ((zb, zm), (zm, zt)):                                       # 3 lights high per sash -> 12/12
        for k in (1, 2):
            z = z0 + (z1 - z0) * k / 3
            B.fbox(Mu, F, a, b, f0, f0 + 0.04, z - 0.013, z + 0.013)
    B.fbox(K + "granite", F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.1, zb)  # granite sill
    B.fbox(K + "granite", F, a - 0.14, b + 0.14, 0.0, 0.03, zt, zt + 0.3)    # flat granite lintel


def _entry(B, F, c, W):
    dw = 1.2; zt = 2.75; d = 0.35; a, b = c - dw / 2, c + dw / 2
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, 0.45), F.p(s_, -d, 0.45), F.p(s_, -d, zt + 0.55), F.p(s_, 0, zt + 0.55)])
    B.poly(W, [F.p(a, 0, zt + 0.55), F.p(b, 0, zt + 0.55), F.p(b, -d, zt + 0.55), F.p(a, -d, zt + 0.55)])
    B.fbox(K + "door", F, a, c - 0.01, -d, -d + 0.06, 0.45, zt)               # pair of panelled leaves
    B.fbox(K + "door", F, c + 0.01, b, -d, -d + 0.06, 0.45, zt)
    for s0 in (a, c):
        for z0, z1 in ((0.65, 1.45), (1.65, 2.55)):
            B.fbox(K + "sash", F, s0 + 0.1, s0 + dw / 2 - 0.1, -d + 0.06, -d + 0.08, z0, z1)
    B.fbox(K + "sash", F, a, b, -d, -d + 0.08, zt, zt + 0.07)
    B.poly("c_glass", [F.p(a, -d + 0.02, zt + 0.07), F.p(b, -d + 0.02, zt + 0.07), F.p(b, -d + 0.02, zt + 0.55), F.p(a, -d + 0.02, zt + 0.55)])
    for k in (1, 2, 3):
        s_ = a + dw * k / 4
        B.fbox(K + "muntin", F, s_ - 0.015, s_ + 0.015, -d, -d + 0.05, zt + 0.07, zt + 0.55)
    G = K + "granite"
    B.fbox(G, F, a - 0.3, a, 0.0, 0.08, 0.45, zt + 0.55)                      # granite jambs
    B.fbox(G, F, b, b + 0.3, 0.0, 0.08, 0.45, zt + 0.55)
    B.fbox(G, F, a - 0.4, b + 0.4, 0.0, 0.14, zt + 0.55, zt + 0.95)          # lintel
    B.fbox(G, F, a - 0.5, b + 0.5, 0.0, 0.2, zt + 0.95, zt + 1.05)           # cap
    for k in range(3):                                                        # granite steps
        B.fbox(G, F, a - 0.5, b + 0.5, 0.0, 0.38 * (3 - k), 0.15 * k, 0.15 * (k + 1))


def _wall(B, F, L, He, W, doors):
    FG = He / NF
    rows = [(k * FG + (1.15 if k == 0 else 0.85), k * FG + (1.15 if k == 0 else 0.85) + min(2.0, FG - 1.3)) for k in range(NF)]
    bay = 2.8; ww = 1.05
    n = int((L - 1.0) // bay)
    if L < 2.5 or n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)]); return
    margin = (L - n * bay) / 2
    dset = set()
    if doors and n >= 5:
        dset = {n // 6, n // 2, n - 1 - n // 6}
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    zdoor = 3.3
    for j in range(0, len(zs) - 1, 2):
        z0, z1 = zs[j], zs[j + 1]
        if z1 > z0 + 1e-3 and not (dset and z0 < zdoor):
            B.poly(W, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])
    # ground storey with doors: wall split into pieces around door openings (0.45 .. zdoor)
    if dset:
        z1 = rows[1][0]
        cur = 0.0
        for i in sorted(dset):
            c = margin + i * bay + bay / 2
            B.poly(W, [F.p(cur, 0, 0), F.p(c - 0.6, 0, 0), F.p(c - 0.6, 0, z1), F.p(cur, 0, z1)])
            B.poly(W, [F.p(c - 0.6, 0, 0), F.p(c + 0.6, 0, 0), F.p(c + 0.6, 0, 0.45), F.p(c - 0.6, 0, 0.45)])
            B.poly(W, [F.p(c - 0.6, 0, zdoor), F.p(c + 0.6, 0, zdoor), F.p(c + 0.6, 0, z1), F.p(c - 0.6, 0, z1)])
            cur = c + 0.6
        B.poly(W, [F.p(cur, 0, 0), F.p(L, 0, 0), F.p(L, 0, z1), F.p(cur, 0, z1)])
    for ri, (zb, zt) in enumerate(rows):
        if ri == 0 and dset:
            # ground row openings are cut from the solid piece above? keep simple: windows placed proud in solid wall
            for a, b, i in cols:
                if i in dset: continue
                B.poly("c_glass", [F.p(a, 0.005, zb), F.p(b, 0.005, zb), F.p(b, 0.005, zt), F.p(a, 0.005, zt)])
                _proud(B, F, a, b, zb, zt)
            continue
        cur = 0.0
        for a, b, i in cols:
            if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt, W); cur = b
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    for i in dset:
        _entry(B, F, margin + i * bay + bay / 2, W)
    B.fbox(K + "granite", F, -0.05, L + 0.05, 0.0, 0.08, 0.0, 0.75)         # granite water table
    B.fbox(K + "granite", F, -0.04, L + 0.04, 0.0, 0.06, FG - 0.1, FG + 0.08) # belt course over ground storey
    _cornice(B, F, L, He)


def _proud(B, F, a, b, zb, zt):
    """Ground-floor window on the entrance front: sash set in a shallow frame on the wall plane."""
    S = K + "sash"; t = 0.07
    B.fbox(S, F, a, b, 0.0, 0.06, zb, zb + t); B.fbox(S, F, a, b, 0.0, 0.06, zt - t, zt)
    B.fbox(S, F, a, a + t, 0.0, 0.06, zb, zt); B.fbox(S, F, b - t, b, 0.0, 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, 0.0, 0.07, zm - 0.035, zm + 0.035)
    for k in (1, 2, 3):
        s_ = a + (b - a) * k / 4
        B.fbox(K + "muntin", F, s_ - 0.013, s_ + 0.013, 0.0, 0.04, zb, zt)
    for z0, z1 in ((zb, zm), (zm, zt)):
        for k in (1, 2):
            z = z0 + (z1 - z0) * k / 3
            B.fbox(K + "muntin", F, a, b, 0.0, 0.04, z - 0.013, z + 0.013)
    B.fbox(K + "granite", F, a - 0.08, b + 0.08, 0.0, 0.1, zb - 0.1, zb)
    B.fbox(K + "granite", F, a - 0.14, b + 0.14, 0.0, 0.04, zt, zt + 0.3)


def _cornice(B, F, L, He):
    C = K + "cornice"
    B.fbox(C, F, -0.05, L + 0.05, 0.0, 0.08, He - 0.55, He - 0.25)           # frieze board
    B.fbox(C, F, -0.15, L + 0.15, 0.0, 0.18, He - 0.25, He - 0.15)           # bed moulding
    B.fbox(C, F, -0.45, L + 0.45, 0.0, 0.5, He - 0.12, He + 0.02)            # soffit / corona
    B.fbox(C, F, -0.5, L + 0.5, 0.0, 0.55, He + 0.02, He + 0.14)             # cymatium
    n = int(L / 0.6)
    for k in range(n):
        s_ = (k + 0.5) * L / n
        B.fbox(K + "modillion", F, s_ - 0.06, s_ + 0.06, 0.18, 0.45, He - 0.22, He - 0.12)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    # entrance front: long wall facing the Yard (outward normal pointing south)
    best, bi = -1e9, None
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        sc_ = L * (-F.n[1])
        if sc_ > best: best, bi = sc_, i
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i == bi)
    # eave slab under the roof overhang, then low hipped slate roof
    sc_site.cap(B, K + "cornice", P, [], He + 0.14)
    rise = max(2.5, Ht - He - 0.3)
    i0 = max(range(n), key=lambda i: lens[i])
    F0, L0 = Frame.between(P[i0], P[(i0 + 1) % n])
    tx, ty = F0.t; nx, ny = -ty, tx                                           # long axis / inward normal
    us = [p[0] * tx + p[1] * ty for p in P]; vs = [p[0] * nx + p[1] * ny for p in P]
    o = 0.5; u0, u1, v0, v1 = min(us) - o, max(us) + o, min(vs) - o, max(vs) + o
    hw = (v1 - v0) / 2; vm = (v0 + v1) / 2; zr = He + 0.14 + rise; ze = He + 0.14
    X = lambda u, v, z: (u * tx + v * nx, u * ty + v * ny, z)
    ra, rb = u0 + hw, u1 - hw
    R = "c_slate"
    for th in (0.0, 0.1):
        fs = [[X(u0, v0, ze + th), X(u1, v0, ze + th), X(rb, vm, zr + th), X(ra, vm, zr + th)],
              [X(u1, v1, ze + th), X(u0, v1, ze + th), X(ra, vm, zr + th), X(rb, vm, zr + th)],
              [X(u1, v0, ze + th), X(u1, v1, ze + th), X(rb, vm, zr + th)],
              [X(u0, v1, ze + th), X(u0, v0, ze + th), X(ra, vm, zr + th)]]
        for q in fs: B.poly(R if th else K + "cornice", q if th else q[::-1])
    for a_, b_ in ((X(ra, vm, zr), X(rb, vm, zr)), (X(u0, v0, ze), X(ra, vm, zr)), (X(u1, v0, ze), X(rb, vm, zr)),
                   (X(u0, v1, ze), X(ra, vm, zr)), (X(u1, v1, ze), X(rb, vm, zr))):
        B.beam("c_slate", (a_[0], a_[1], a_[2] + 0.1), (b_[0], b_[1], b_[2] + 0.1), w=0.18, h=0.1)
    ang = math.atan2(ty, tx)
    um = (u0 + u1) / 2
    for f in (-0.36, -0.12, 0.12, 0.36):
        u = um + f * (u1 - u0)
        x, y, _ = X(u, vm, 0)
        sc_site.chimney(B, x, y, He + 0.5, zr + 1.6, W, ang)
