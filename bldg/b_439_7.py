"""439-7: Leverett House Towers (McKinlock/Leverett F & G towers, 1960, Shepley Bulfinch Richardson & Abbott).
Twelve-storey stepped/zig-zag residential slab by the river: buff-tan brick panels between exposed concrete floor
slab bands, punched aluminium windows in deep reveals with concrete sills, glazed ground-floor lobby, coped brick
parapet, flat membrane roof with brick elevator/mechanical penthouse, vents and railings."""
from sc_lib import *
import math, random
import sc_site

K = "b439_7_"
NF = 12
BAY = 2.6
WW = 1.25


def materials(M):
    M[K + "brick"] = mat_pbr(K + "brick", "brick_wall_02", 1.8, (0.36, 0.25, 0.16), sat=0.8, streak=0.3, ao=0.45,
                             ao_dist=0.5, mottle=0.15, nstrength=1.1, rot2=0.0) if "c_brick3" in M else mat_paint(K + "brick", (0.36, 0.25, 0.16), rough=0.85)
    M[K + "conc"] = mat_concrete(K + "conc", (0.52, 0.50, 0.46), rough=0.85, stain=0.4, speck=0.12)
    M[K + "frame"] = mat_paint(K + "frame", (0.22, 0.22, 0.21), rough=0.35, metallic=0.6)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.22, 0.22, 0.21), rough=0.35, metallic=0.6)
    M[K + "door"] = mat_paint(K + "door", (0.12, 0.12, 0.12), rough=0.3, metallic=0.6)
    M[K + "roof"] = mat_membrane(K + "roof", (0.45, 0.45, 0.43))
    M[K + "mech"] = mat_paint(K + "mech", (0.55, 0.56, 0.55), rough=0.5, metallic=0.4)
    M[K + "rail"] = mat_paint(K + "rail", (0.08, 0.08, 0.08), rough=0.4, metallic=0.6)


def _q(B, m, F, a, b, z0, z1, d=0.0):
    B.poly(m, [F.p(a, d, z0), F.p(b, d, z0), F.p(b, d, z1), F.p(a, d, z1)])


def _window(B, F, a, b, zb, zt, W):
    d = 0.22
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "conc", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    _q(B, "c_glass", F, a, b, zb, zt, -d)
    t = 0.06; S = K + "frame"; dd = -d + 0.06
    B.fbox(S, F, a, b, -d, dd, zb, zb + t); B.fbox(S, F, a, b, -d, dd, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, dd, zb, zt); B.fbox(S, F, b - t, b, -d, dd, zb, zt)
    m = K + "muntin"
    zm = zb + (zt - zb) * 0.68
    B.fbox(m, F, a, b, -d, dd, zm - 0.03, zm + 0.03)             # transom rail
    B.fbox(m, F, (a + b) / 2 - 0.025, (a + b) / 2 + 0.025, -d, dd, zb, zm)   # sliding sash meeting stile
    B.fbox(K + "conc", F, a - 0.05, b + 0.05, -0.02, 0.06, zb - 0.08, zb)   # sill


def _wall(B, F, L, He, W, door):
    ZG = 3.6
    FH = (He - 0.6 - ZG) / (NF - 1)
    # ground floor: concrete piers + glazing
    n = max(1, int(L // BAY))
    m = (L - n * BAY) / 2
    if L < 2.0:
        _q(B, W, F, 0, L, 0, He + 1.0)
        return
    # ground storey
    gl = door or L > 8
    if gl:
        _q(B, K + "conc", F, 0, L, 0, 0.5)
        _q(B, K + "conc", F, 0, L, ZG - 0.5, ZG)
        _q(B, "c_glass", F, 0, L, 0.5, ZG - 0.5, -0.35)
        for s_ in (0, L):
            pass
        B.poly(K + "conc", [F.p(0, 0, ZG - 0.5), F.p(L, 0, ZG - 0.5), F.p(L, -0.35, ZG - 0.5), F.p(0, -0.35, ZG - 0.5)])
        B.poly(K + "conc", [F.p(0, -0.35, 0.5), F.p(L, -0.35, 0.5), F.p(L, 0, 0.5), F.p(0, 0, 0.5)])
        for i in range(n + 1):
            s = m + i * BAY
            B.fbox(K + "conc", F, max(0, s - 0.2), min(L, s + 0.2), -0.35, 0.0, 0.5, ZG - 0.5)
            if 0 < i:
                for k in (1, 2):
                    ss = m + (i - 1) * BAY + BAY * k / 3
                    B.fbox(K + "muntin", F, ss - 0.03, ss + 0.03, -0.35, -0.28, 0.5, ZG - 0.5)
        B.fbox(K + "muntin", F, 0, L, -0.35, -0.28, 2.6, 2.66)
        if door:
            c = L / 2
            B.fbox(K + "door", F, c - 1.0, c + 1.0, -0.36, -0.30, 0.0, 2.3)
            B.fbox("c_glass", F, c - 0.9, c + 0.9, -0.31, -0.29, 0.1, 2.2)
            B.fbox(K + "conc", F, c - 2.2, c + 2.2, 0.0, 1.8, ZG - 0.25, ZG)   # canopy
            B.fbox("g_curb", F, c - 1.6, c + 1.6, 0.0, 1.2, 0.0, 0.15)
    else:
        _q(B, W, F, 0, ZG, 0, ZG) if False else _q(B, W, F, 0, L, 0, ZG)
    # typical floors
    B.fbox(K + "conc", F, -0.02, L + 0.02, 0.0, 0.1, ZG, ZG + 0.35)
    for k in range(NF - 1):
        z0 = ZG + 0.35 + k * FH
        z1 = z0 + FH - 0.35
        zb, zt = z0 + 0.85, z1 - 0.25
        B.fbox(K + "conc", F, -0.02, L + 0.02, 0.0, 0.1, z1, z1 + 0.35)   # floor slab band
        _q(B, W, F, 0, L, z0, zb); _q(B, W, F, 0, L, zt, z1)
        edges = [0.0]
        for i in range(n):
            c = m + i * BAY + BAY / 2
            a, b = c - WW / 2, c + WW / 2
            edges += [a, b]
            _window(B, F, a, b, zb, zt, W)
        edges.append(L)
        for j in range(0, len(edges), 2):
            if edges[j + 1] > edges[j]:
                _q(B, W, F, edges[j], edges[j + 1], zb, zt)
    # parapet
    zp = He + 1.0
    _q(B, W, F, 0, L, He - 0.6 + 0.35 + 0.0, zp) if False else None
    top = ZG + 0.35 + (NF - 1) * FH
    _q(B, W, F, 0, L, top, zp)
    B.poly(W, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, zp), F.p(L, -0.3, zp)])
    B.fbox(K + "conc", F, -0.05, L + 0.05, -0.36, 0.08, zp, zp + 0.15)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("439-7")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    doors = set(sorted(range(n), key=lambda i: -lens[i])[:2])
    sc_site.cap(B, K + "roof", P, [], He + 0.02)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i in doors)
    # rooftop: brick elevator/stair penthouse(s) + mechanical
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    spots = []
    for x, y in [(cx, cy), (-45, -606), (-22, -622), (-30, -612)]:
        if all(sc_site._pip(x + dx, y + dy, P) for dx in (-4, 0, 4) for dy in (-4, 0, 4)):
            spots.append((x, y))
    ang = math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0])
    c_, s_ = math.cos(ang), math.sin(ang)
    for j, (x, y) in enumerate(spots[:2]):
        w, l = (3.5, 2.6) if j == 0 else (2.4, 2.0)
        pts = [(x + c_ * u - s_ * v, y + s_ * u + c_ * v) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))]
        z1 = Ht if j == 0 else He + 3.5
        B.prism(W, pts, He, z1, cap_m=K + "roof")
        B.prism(K + "conc", [(x + c_ * u * 1.03 - s_ * v * 1.04, y + s_ * u * 1.03 + c_ * v * 1.04) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))], z1, z1 + 0.2)
        B.box(K + "mech", x - 1.0, x + 1.0, y - 1.0, y + 1.0, z1 + 0.2, z1 + 1.0)
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    for i in range(30):
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if all(sc_site._pip(x + dx, y + dy, P) for dx in (-1.2, 1.2) for dy in (-1.2, 1.2)):
            if i % 3 == 0:
                B.box(K + "mech", x - 0.9, x + 0.9, y - 0.6, y + 0.6, He, He + 1.1)
                B.cyl(K + "mech", x, y, 0.45, He + 1.1, He + 1.3, seg=14)
            else:
                h = rnd.uniform(0.6, 1.5)
                B.cyl(K + "mech", x, y, 0.15, He, He + h, seg=10)
                B.cyl(K + "mech", x, y, 0.24, He + h, He + h + 0.1, seg=10)
