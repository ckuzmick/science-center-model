"""318-7: Holworthy Hall (1812, Loammi Baldwin), north end of the Old Yard.
Federal four-storey red-brick dormitory: Flemish-bond walls on a granite water table, granite sills and flat lintels,
white-painted 12-over-12 double-hung sashes in deep reveals, three granite-framed entries with fanlights and steps,
white wooden modillion cornice, hipped slate roof with brick ridge chimneys."""
from sc_lib import *
import math, random
import sc_site

K = "b318_7_"
NF = 4


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.36, 0.14, 0.09), rough=0.85)
    M[K + "granite"] = M.get("g_curb") or mat_concrete(K + "granite", (0.55, 0.54, 0.52), rough=0.8)
    M[K + "sash"] = mat_paint(K + "sash", (0.88, 0.87, 0.83), rough=0.45)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.88, 0.87, 0.83), rough=0.45)
    M[K + "cornice"] = mat_paint(K + "cornice", (0.90, 0.89, 0.85), rough=0.5)
    M[K + "modillion"] = mat_paint(K + "modillion", (0.90, 0.89, 0.85), rough=0.5)
    M[K + "flash"] = mat_paint(K + "flash", (0.25, 0.2, 0.15), rough=0.5, metallic=0.6)
    M[K + "door"] = mat_paint(K + "door", (0.10, 0.13, 0.10), rough=0.4)


def _window(B, F, a, b, zb, zt, W):
    d = 0.24; S = K + "sash"; Mu = K + "muntin"
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "granite", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; f0, f1 = -d - 0.01, -d + 0.06
    B.fbox(S, F, a, b, f0, f1, zb, zb + t); B.fbox(S, F, a, b, f0, f1, zt - t, zt)
    B.fbox(S, F, a, a + t, f0, f1, zb, zt); B.fbox(S, F, b - t, b, f0, f1, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, -d, -d + 0.08, zm - 0.035, zm + 0.035)             # meeting rail (upper sash proud)
    w = b - a
    for k in (1, 2):                                                       # 3 panes wide
        s = a + w * k / 3
        B.fbox(Mu, F, s - 0.014, s + 0.014, -d, -d + 0.04, zb + t, zt - t)
    for (z0, z1) in ((zb + t, zm - 0.035), (zm + 0.035, zt - t)):         # 4 panes high per sash -> 12/12
        for k in (1, 2, 3):
            z = z0 + (z1 - z0) * k / 4
            B.fbox(Mu, F, a, b, -d, -d + 0.04, z - 0.014, z + 0.014)
    B.fbox(K + "granite", F, a - 0.06, b + 0.06, -0.02, 0.07, zb - 0.1, zb)          # granite sill
    B.fbox(K + "granite", F, a - 0.14, b + 0.14, -0.01, 0.025, zt, zt + 0.3)          # flat granite lintel


def _entry(B, F, c, W):
    dw = 1.2; a, b = c - dw / 2, c + dw / 2; zt = 2.65; zf = 3.2; d = 0.35
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, 0.45), F.p(s_, -d, 0.45), F.p(s_, -d, zf), F.p(s_, 0, zf)])
    B.poly(W, [F.p(a, 0, zf), F.p(b, 0, zf), F.p(b, -d, zf), F.p(a, -d, zf)])
    B.fbox(K + "door", F, a, c - 0.01, -d, -d + 0.06, 0.45, zt)
    B.fbox(K + "door", F, c + 0.01, b, -d, -d + 0.06, 0.45, zt)
    for s0 in (a + 0.12, c + 0.13):                                        # raised panels
        for z0 in (0.65, 1.65):
            B.fbox(K + "door", F, s0, s0 + 0.34, -d + 0.06, -d + 0.09, z0, z0 + 0.8)
    B.fbox(K + "sash", F, a, b, -d, -d + 0.08, zt, zt + 0.08)
    B.poly("c_glass", [F.p(a, -d + 0.02, zt + 0.08), F.p(b, -d + 0.02, zt + 0.08), F.p(b, -d + 0.02, zf), F.p(a, -d + 0.02, zf)])
    for k in range(1, 6):                                                  # fanlight glazing bars
        s = a + dw * k / 6
        B.fbox(K + "muntin", F, s - 0.015, s + 0.015, -d, -d + 0.05, zt + 0.08, zf)
    G = K + "granite"
    B.fbox(G, F, a - 0.3, a, 0.0, 0.1, 0.45, zf + 0.1); B.fbox(G, F, b, b + 0.3, 0.0, 0.1, 0.45, zf + 0.1)
    B.fbox(G, F, a - 0.45, b + 0.45, 0.0, 0.2, zf + 0.1, zf + 0.45)
    B.fbox(G, F, a - 0.55, b + 0.55, 0.0, 0.28, zf + 0.45, zf + 0.55)
    for k in range(3):
        B.fbox(G, F, a - 0.5, b + 0.5, 0.0, 0.38 * (3 - k), 0.15 * k, 0.15 * (k + 1))


def _wall(B, F, L, He, W, doors):
    FG = He / NF
    rows = []
    for k in range(NF):
        zb = k * FG + (0.95 if k == 0 else 0.75); zt = zb + (1.85 if k < 3 else 1.6)
        rows.append((zb, zt))
    bay = 2.55; ww = 1.0
    n = int((L - 1.0) // bay)
    if L < 3.0 or n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        B.fbox(K + "granite", F, -0.03, L + 0.03, 0.0, 0.06, 0.0, 0.6)
        return
    margin = (L - n * bay) / 2
    dset = set()
    if doors and n >= 7: dset = {n // 6, n // 2, n - 1 - n // 6}
    elif doors and n >= 3: dset = {n // 2}
    ent = [margin + i * bay + bay / 2 for i in sorted(dset)]
    zf = 3.2
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        z0, z1 = zs[j], zs[j + 1]
        if z1 <= z0 + 1e-3: continue
        cut = [c for c in ent] if z0 < zf else []
        cur = 0.0
        for c in cut:
            lo = max(z0, zf) if z1 > zf else None
            B.poly(W, [F.p(cur, 0, z0), F.p(c - 0.6, 0, z0), F.p(c - 0.6, 0, z1), F.p(cur, 0, z1)])
            if lo is not None: B.poly(W, [F.p(c - 0.6, 0, lo), F.p(c + 0.6, 0, lo), F.p(c + 0.6, 0, z1), F.p(c - 0.6, 0, z1)])
            if z0 < 0.45: B.poly(W, [F.p(c - 0.6, 0, z0), F.p(c + 0.6, 0, z0), F.p(c + 0.6, 0, min(z1, 0.45)), F.p(c - 0.6, 0, min(z1, 0.45))])
            cur = c + 0.6
        B.poly(W, [F.p(cur, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(cur, 0, z1)])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for i in range(n):
            c = margin + i * bay + bay / 2
            if ri == 0 and i in dset:
                B.poly(W, [F.p(cur, 0, zb), F.p(c - 0.6, 0, zb), F.p(c - 0.6, 0, zt), F.p(cur, 0, zt)])
                if zt > zf: B.poly(W, [F.p(c - 0.6, 0, zf), F.p(c + 0.6, 0, zf), F.p(c + 0.6, 0, zt), F.p(c - 0.6, 0, zt)])
                cur = c + 0.6; continue
            a, b = c - ww / 2, c + ww / 2
            if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt, W); cur = b
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    for c in ent: _entry(B, F, c, W)
    # granite water table (broken at doors) and a thin brick belt at 2nd floor
    cur = -0.04
    for c in ent:
        B.fbox(K + "granite", F, cur, c - 0.9, 0.0, 0.07, 0.0, 0.6); cur = c + 0.9
    B.fbox(K + "granite", F, cur, L + 0.04, 0.0, 0.07, 0.0, 0.6)
    B.fbox(W, F, -0.02, L + 0.02, 0.0, 0.04, FG - 0.05, FG + 0.17)


def _cornice(B, F, L, He):
    C = K + "cornice"
    B.fbox(C, F, -0.05, L + 0.05, 0.0, 0.08, He - 0.55, He - 0.25)        # frieze board
    B.fbox(C, F, -0.12, L + 0.12, 0.0, 0.16, He - 0.25, He - 0.15)        # bed moulding
    B.fbox(C, F, -0.45, L + 0.45, 0.0, 0.48, He - 0.15, He - 0.07)        # soffit
    B.fbox(C, F, -0.5, L + 0.5, 0.0, 0.55, He - 0.07, He + 0.12)          # crown fascia
    B.fbox(C, F, -0.52, L + 0.52, 0.45, 0.6, He + 0.05, He + 0.18)        # cymatium / gutter
    n = int(L // 0.55)
    for k in range(n):                                                    # modillion blocks
        s = (L - (n - 1) * 0.55) / 2 + k * 0.55
        B.fbox(K + "modillion", F, s - 0.06, s + 0.06, 0.12, 0.44, He - 0.25, He - 0.15)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("318-7")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    order = sorted(range(n), key=lambda i: -lens[i])
    doors = {i for i in range(n) if lens[i] > 12.0}
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i in doors)
        if L > 1.0: _cornice(B, F, L, He)
    sc_site.cap(B, W, P, [], He - 0.01)
    # hipped slate roof over the oriented bounding rectangle of the plan
    F0, L0 = Frame.between(P[order[0]], P[(order[0] + 1) % n])
    tx, ty = F0.t; nx, ny = -ty, tx
    us = [p[0] * tx + p[1] * ty for p in P]; vs = [p[0] * nx + p[1] * ny for p in P]
    u0, u1, v0, v1 = min(us) - 0.3, max(us) + 0.3, min(vs) - 0.3, max(vs) + 0.3
    def Q(u, v, z): return (u * tx + v * nx, u * ty + v * ny, z)
    ze = He + 0.12; h = (v1 - v0) / 2; vm = (v0 + v1) / 2; rz = Ht - 1.2
    ua, ub = u0 + h, u1 - h
    if ub < ua: ua = ub = (u0 + u1) / 2
    S = "c_slate"
    B.poly(S, [Q(u0, v0, ze), Q(u1, v0, ze), Q(ub, vm, rz), Q(ua, vm, rz)])
    B.poly(S, [Q(u1, v1, ze), Q(u0, v1, ze), Q(ua, vm, rz), Q(ub, vm, rz)])
    B.poly(S, [Q(u1, v0, ze), Q(u1, v1, ze), Q(ub, vm, rz)])
    B.poly(S, [Q(u0, v1, ze), Q(u0, v0, ze), Q(ua, vm, rz)])
    B.poly(S, [Q(u0, v0, ze - 0.01), Q(u0, v1, ze - 0.01), Q(u1, v1, ze - 0.01), Q(u1, v0, ze - 0.01)])
    for (pa, pb) in ((Q(ua, vm, rz), Q(ub, vm, rz)), (Q(u0, v0, ze), Q(ua, vm, rz)), (Q(u1, v0, ze), Q(ub, vm, rz)),
                     (Q(u0, v1, ze), Q(ua, vm, rz)), (Q(u1, v1, ze), Q(ub, vm, rz))):
        B.beam(K + "flash", (pa[0], pa[1], pa[2] + 0.03), (pb[0], pb[1], pb[2] + 0.03), 0.16, 0.06)   # lead ridge / hip rolls
    t = h
    # ridge chimneys: four along the long axis
    ang = math.atan2(F0.t[1], F0.t[0])
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    A = sc_site.area(P); Lx = max(L0, 10.0)
    for f in (-0.36, -0.12, 0.12, 0.36):
        x, y = cx + F0.t[0] * f * Lx, cy + F0.t[1] * f * Lx
        if sc_site._pip(x, y, P):
            sc_site.chimney(B, x, y, rz - 1.5, max(Ht - 0.5, rz + 1.2), W, ang)
