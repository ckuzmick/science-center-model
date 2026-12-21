"""318-6: Holworthy Hall (1812, Loammi Baldwin), north side of Harvard Yard.
Federal-style four-storey red-brick dormitory: plain Flemish-bond walls, regular grid of 6-over-6 double-hung sash in
white-painted frames with granite sills and flat splayed granite lintels, three entries on the Yard front with
panelled doors, fanlights and granite steps, granite water table, white wooden modillion cornice, slate hip roof
with paired brick chimneys and copper ridge flashing."""
from sc_lib import *
import math
import sc_site

K = "b318_6_"
NF = 4


def materials(M):
    M[K + "brick"] = mat_pbr("B318_6_Brick", "red_brick_03", 1.3, (0.27, 0.105, 0.07), sat=1.05, streak=0.3, ao=0.45,
                             ao_dist=0.5, mottle=0.2, nstrength=1.2, rot2=0.0)
    M[K + "granite"] = M["g_curb"]
    M[K + "sash"] = mat_paint("B318_6_Sash", (0.72, 0.71, 0.67), rough=0.4, dirt=0.12)
    M[K + "muntin"] = mat_paint("B318_6_Muntin", (0.72, 0.71, 0.67), rough=0.4, dirt=0.12)
    M[K + "cornice"] = M["c_white"]
    M[K + "modillion"] = mat_paint("B318_6_Modillion", (0.70, 0.69, 0.65), rough=0.45, dirt=0.18)
    M[K + "door"] = mat_paint("B318_6_Door", (0.035, 0.05, 0.035), rough=0.3, dirt=0.08)
    M[K + "slate"] = M["c_slate"]
    M[K + "copper"] = M["c_copper"]


def _wall_holes(B, F, L, z0, z1, holes, W):
    """Fill the wall plane between z0..z1 except rectangular holes (a,b,zb,zt)."""
    xs = sorted(set([0.0, L] + [h[0] for h in holes] + [h[1] for h in holes]))
    for i in range(len(xs) - 1):
        s0, s1 = xs[i], xs[i + 1]
        if s1 - s0 < 1e-4: continue
        m = (s0 + s1) / 2
        cut = sorted((h[2], h[3]) for h in holes if h[0] <= m <= h[1])
        z = z0
        for zb, zt in cut:
            if zb > z + 1e-4: B.poly(W, [F.p(s0, 0, z), F.p(s1, 0, z), F.p(s1, 0, zb), F.p(s0, 0, zb)])
            z = max(z, zt)
        if z1 > z + 1e-4: B.poly(W, [F.p(s0, 0, z), F.p(s1, 0, z), F.p(s1, 0, z1), F.p(s0, 0, z1)])


def _window(B, F, a, b, zb, zt, W):
    d = 0.24
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "granite", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    S = K + "sash"; t = 0.07; f0, f1 = -d, -d + 0.07
    B.fbox(S, F, a, b, f0, f1, zb, zb + t); B.fbox(S, F, a, b, f0, f1, zt - t, zt)
    B.fbox(S, F, a, a + t, f0, f1, zb, zt); B.fbox(S, F, b - t, b, f0, f1, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, f0, f1 + 0.03, zm - 0.035, zm + 0.035)              # meeting rail
    Mu = K + "muntin"; w = b - a
    for k in (1, 2):                                                     # 6-over-6: 2 vertical muntins
        s = a + w * k / 3
        B.fbox(Mu, F, s - 0.016, s + 0.016, f0 + 0.01, f1 - 0.01, zb, zt)
    for z in ((zb + zm) / 2, (zm + zt) / 2):                              # one horizontal muntin per sash
        B.fbox(Mu, F, a, b, f0 + 0.01, f1 - 0.01, z - 0.016, z + 0.016)
    B.fbox(K + "granite", F, a - 0.06, b + 0.06, -0.02, 0.07, zb - 0.1, zb)     # sill
    B.hexa(K + "granite", [F.p(a - 0.1, 0, zt), F.p(b + 0.1, 0, zt), F.p(b + 0.1, 0.03, zt), F.p(a - 0.1, 0.03, zt),
                           F.p(a - 0.22, 0, zt + 0.32), F.p(b + 0.22, 0, zt + 0.32), F.p(b + 0.22, 0.03, zt + 0.32), F.p(a - 0.22, 0.03, zt + 0.32)])


def _entry(B, F, c, W):
    a, b = c - 0.75, c + 0.75; d = 0.35; zd = 0.6; zt = 3.4
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zd), F.p(s_, -d, zd), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.fbox(K + "door", F, a, c - 0.01, -d, -d + 0.06, zd, 2.85)            # double panelled doors
    B.fbox(K + "door", F, c + 0.01, b, -d, -d + 0.06, zd, 2.85)
    for s0 in (a + 0.1, c + 0.1):
        for z0 in (zd + 0.15, zd + 1.25):
            B.fbox(K + "sash", F, s0, s0 + 0.54, -d + 0.06, -d + 0.08, z0, z0 + 0.9)
    B.fbox(K + "sash", F, a, b, -d, -d + 0.1, 2.85, 2.95)
    B.poly("c_glass", [F.p(a, -d + 0.02, 2.95), F.p(b, -d + 0.02, 2.95), F.p(b, -d + 0.02, zt), F.p(a, -d + 0.02, zt)])
    for k in range(1, 5):                                                # fanlight radiating bars (simplified)
        s = a + (b - a) * k / 5
        B.fbox(K + "muntin", F, s - 0.015, s + 0.015, -d + 0.02, -d + 0.06, 2.95, zt)
    # granite surround and keyed lintel
    B.fbox(K + "granite", F, a - 0.25, a, 0.0, 0.08, zd, zt)
    B.fbox(K + "granite", F, b, b + 0.25, 0.0, 0.08, zd, zt)
    B.fbox(K + "granite", F, a - 0.35, b + 0.35, 0.0, 0.12, zt, zt + 0.4)
    B.fbox(K + "granite", F, c - 0.15, c + 0.15, 0.0, 0.16, zt - 0.05, zt + 0.5)
    for k in range(4):                                                   # granite steps
        B.fbox(K + "granite", F, a - 0.5, b + 0.5, 0.0, 0.33 * (4 - k), 0.15 * k, 0.15 * (k + 1))
    for s_ in (a - 0.45, b + 0.45):                                      # iron hand rails
        p0 = F.p(s_, 1.3, 0.95); p1 = F.p(s_, 0.1, 1.5)
        B.pipe("g_fence", p0, p1, 0.02)
        B.pipe("g_fence", F.p(s_, 1.3, 0.0), p0, 0.02)
    return (a, b, zd, zt)


def _cornice(B, F, L, He):
    C = K + "cornice"
    prof = [(0.00, 0.10, He - 0.55, He - 0.35), (0.00, 0.16, He - 0.35, He - 0.25),
            (0.00, 0.45, He - 0.12, He), (0.0, 0.55, He, He + 0.12)]
    for d1_, d, z0, z1 in prof:
        B.fbox(C, F, -d, L + d, d1_, d, z0, z1)
    B.fbox(C, F, -0.3, L + 0.3, 0.0, 0.3, He - 0.25, He - 0.12)          # bed mould
    n = int(L / 0.6)
    for i in range(n):                                                   # modillions under the soffit
        s = (i + 0.5) * L / n
        B.fbox(K + "modillion", F, s - 0.06, s + 0.06, 0.16, 0.42, He - 0.2, He - 0.12)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    FG = He / NF
    # Yard front = long wall whose outward normal points most to the south
    cand = [i for i in range(n) if lens[i] > 15]
    front = min(cand, key=lambda i: Frame.between(P[i], P[(i + 1) % n])[0].n[1]) if cand else -1
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        holes = []
        bay = 3.05; ww = 1.0
        nb = int((L - 1.0) // bay)
        doors = set()
        if i == front and nb >= 7:
            doors = {nb // 6, nb // 2, nb - 1 - nb // 6}
        margin = (L - nb * bay) / 2 if nb > 0 else 0
        for k in range(NF):
            zb = k * FG + (1.0 if k == 0 else 0.85); zt = zb + (1.85 if k < NF - 1 else 1.65)
            for j in range(nb):
                c = margin + (j + 0.5) * bay
                if k == 0 and j in doors: continue
                a, b = c - ww / 2, c + ww / 2
                holes.append((a, b, zb, zt)); _window(B, F, a, b, zb, zt, W)
        for j in doors:
            holes.append(_entry(B, F, margin + (j + 0.5) * bay, W))
        # basement lights under ground-floor windows (not front entries)
        _wall_holes(B, F, L, 0.0, He, holes, W)
        B.fbox(K + "granite", F, -0.06, L + 0.06, 0.0, 0.06, 0.0, 0.55)    # granite water table
        B.fbox(K + "granite", F, -0.06, L + 0.06, 0.0, 0.1, 0.55, 0.65)
        _cornice(B, F, L, He)
    # slate hip roof on the oriented bounding rectangle (plan is a plain 43 x 11.6 m block)
    i0 = max(range(n), key=lambda i: lens[i])
    F0, L0 = Frame.between(P[i0], P[(i0 + 1) % n])
    us = [(p[0] - F0.o[0]) * F0.t[0] + (p[1] - F0.o[1]) * F0.t[1] for p in P]
    vs = [(p[0] - F0.o[0]) * F0.n[0] + (p[1] - F0.o[1]) * F0.n[1] for p in P]
    ov = 0.35; u0, u1, v0, v1 = min(us) - ov, max(us) + ov, min(vs) - ov, max(vs) + ov
    Lr = u1 - u0; Wd = v1 - v0; t = Wd / 2; z0 = He + 0.12; zr = Ht
    vm = (v0 + v1) / 2
    E = [F0.p(u0, v0, z0), F0.p(u1, v0, z0), F0.p(u1, v1, z0), F0.p(u0, v1, z0)]
    R1 = F0.p(u0 + t, vm, zr); R2 = F0.p(u1 - t, vm, zr)
    S = K + "slate"
    B.poly(S, [E[0], E[1], R2, R1][::-1]); B.poly(S, [E[2], E[3], R1, R2][::-1])
    B.poly(S, [E[1], E[2], R2][::-1]); B.poly(S, [E[3], E[0], R1][::-1])
    B.poly(S, E)                                                         # soffit underside
    B.pipe(K + "copper", R1, R2, 0.07, seg=8)
    for e in ((E[0], R1), (E[1], R2), (E[2], R2), (E[3], R1)):           # copper hip flashings
        B.pipe(K + "copper", e[0], e[1], 0.05, seg=6)
    cx, cy = F0.p((u0 + u1) / 2, vm, 0)[:2]
    ang = math.atan2(F0.t[1], F0.t[0])
    # paired chimneys straddling the ridge at quarter points (Holworthy has four stacks)
    for f in (-0.36, -0.12, 0.12, 0.36):
        x = cx + F0.t[0] * Lr * f; y = cy + F0.t[1] * Lr * f
        for side in (-0.9, 0.9):
            xx = x + F0.n[0] * side; yy = y + F0.n[1] * side
            sc_site.chimney(B, xx, yy, He + 1.0, Ht + 1.2, W, ang)
