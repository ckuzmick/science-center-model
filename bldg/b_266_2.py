"""266-2: Converse Memorial Laboratory (Harvard Chemistry, 1927-28, Coolidge Shepley Bulfinch & Abbott), behind
Mallinckrodt on the Oxford St science quarter north of the Science Center. Georgian-Revival four-storey red-brick lab
block on an irregular L plan: Flemish-bond brick, granite steps, limestone water table and belt course, tall 12-over-12
double-hung sash in deep reveals with limestone sills and keystoned flat-arch lintels, white sash and muntins,
pedimented limestone entrances, modillioned limestone cornice, brick parapet with stone coping, flat membrane roof with
brick stair/elevator houses, chimneys and fume-hood stacks."""
from sc_lib import *
import math, random
import sc_site

K = "b266_2_"
NF = 4


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.36, 0.14, 0.09), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.66, 0.62, 0.55), rough=0.8, stain=0.3, speck=0.1)
    M[K + "sash"] = mat_paint(K + "sash", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "door"] = mat_paint(K + "door", (0.10, 0.13, 0.09), rough=0.35)
    M[K + "roof"] = mat_membrane(K + "roof", (0.40, 0.40, 0.39))
    M[K + "mech"] = mat_paint(K + "mech", (0.6, 0.61, 0.6), rough=0.5, metallic=0.4)
    M[K + "modillion"] = M[K + "stone"]


def _window(B, F, a, b, zb, zt, W):
    d = 0.32
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    S = K + "sash"; t = 0.07; d0 = -d; d1 = -d + 0.1
    B.fbox(S, F, a, b, d0, d1, zb, zb + t); B.fbox(S, F, a, b, d0, d1, zt - t, zt)
    B.fbox(S, F, a, a + t, d0, d1, zb, zt); B.fbox(S, F, b - t, b, d0, d1, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, d0 + 0.02, d1 + 0.02, zm - 0.04, zm + 0.04)     # meeting rail
    m = K + "muntin"
    w = b - a
    for k in (1, 2):
        s = a + w * k / 3
        B.fbox(m, F, s - 0.015, s + 0.015, d0, d1 - 0.03, zb, zt)
    for zz in [zb + (zm - zb) * q / 2 for q in (1,)] + [zm + (zt - zm) * q / 2 for q in (1,)] + [zb + (zm - zb) * q / 4 for q in (1, 3)] + [zm + (zt - zm) * q / 4 for q in (1, 3)]:
        B.fbox(m, F, a, b, d0, d1 - 0.03, zz - 0.015, zz + 0.015)
    # stone sill, flat-arch lintel with keystone
    B.fbox(K + "stone", F, a - 0.1, b + 0.1, -0.03, 0.08, zb - 0.12, zb)
    B.fbox(K + "stone", F, a - 0.15, b + 0.15, 0.0, 0.04, zt, zt + 0.32)
    c = (a + b) / 2
    B.fbox(K + "stone", F, c - 0.12, c + 0.12, 0.0, 0.07, zt - 0.05, zt + 0.40)


def _entry(B, F, c, W, ze):
    a, b = c - 0.9, c + 0.9; d = 0.6
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, ze), F.p(s_, 0, ze)])
    B.poly(W, [F.p(a, 0, ze), F.p(b, 0, ze), F.p(b, -d, ze), F.p(a, -d, ze)])
    B.fbox(K + "door", F, a + 0.05, c - 0.01, -d, -d + 0.06, 0.0, 2.5)
    B.fbox(K + "door", F, c + 0.01, b - 0.05, -d, -d + 0.06, 0.0, 2.5)
    for s in (a + 0.25, c - 0.25, c + 0.25, b - 0.25):                  # raised panels
        B.fbox(K + "sash", F, s - 0.15, s + 0.15, -d + 0.06, -d + 0.09, 0.3, 1.1)
        B.fbox(K + "sash", F, s - 0.15, s + 0.15, -d + 0.06, -d + 0.09, 1.3, 2.3)
    B.fbox(K + "sash", F, a, b, -d, -d + 0.1, 2.5, 2.6)
    B.fbox("c_glass", F, a, b, -d, -d + 0.03, 2.6, ze)
    for k in range(1, 6):                                                # fanlight muntins
        s = a + (b - a) * k / 6
        B.fbox(K + "muntin", F, s - 0.015, s + 0.015, -d, -d + 0.06, 2.6, ze)
    # stone surround: pilasters and entablature/pediment
    B.fbox(K + "stone", F, a - 0.45, a - 0.05, 0.0, 0.18, 0.0, ze + 0.1)
    B.fbox(K + "stone", F, b + 0.05, b + 0.45, 0.0, 0.18, 0.0, ze + 0.1)
    B.fbox(K + "stone", F, a - 0.6, b + 0.6, 0.0, 0.3, ze + 0.1, ze + 0.5)
    B.fbox(K + "stone", F, a - 0.7, b + 0.7, 0.0, 0.38, ze + 0.5, ze + 0.62)
    B.poly(K + "stone", [F.p(a - 0.7, 0.38, ze + 0.62), F.p(b + 0.7, 0.38, ze + 0.62), F.p(c, 0.38, ze + 1.3)])
    B.poly(K + "stone", [F.p(b + 0.7, 0.38, ze + 0.62), F.p(b + 0.7, 0.0, ze + 0.62), F.p(c, 0.0, ze + 1.3), F.p(c, 0.38, ze + 1.3)])
    B.poly(K + "stone", [F.p(a - 0.7, 0.0, ze + 0.62), F.p(a - 0.7, 0.38, ze + 0.62), F.p(c, 0.38, ze + 1.3), F.p(c, 0.0, ze + 1.3)])
    # granite steps
    for k in range(3):
        B.fbox("g_curb", F, a - 0.6, b + 0.6, 0.0, 0.3 * (3 - k) + 0.1, 0.0, -0.0 + 0.16 * (k + 1) - 0.48 + 0.48)


def _wall(B, F, L, He, W, door):
    FG = He / NF
    rows = []
    for k in range(NF):
        zb = k * FG + 0.9 + (0.3 if k == 0 else 0); zt = zb + min(2.9, FG - 1.5)
        rows.append((zb, zt))
    bay = 2.6; ww = 1.05
    n = int((L - 0.8) // bay)
    if L < 2.0 or n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        return
    margin = (L - n * bay) / 2
    dbay = n // 2 if (door and n >= 3) else None
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
    ze = 3.2
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    cd = margin + (dbay if dbay is not None else 0) * bay + bay / 2
    for j in range(0, len(zs) - 1, 2):
        z0, z1 = zs[j], zs[j + 1]
        if z1 <= z0 + 1e-3: continue
        if dbay is not None and z0 < ze:
            B.poly(W, [F.p(0, 0, z0), F.p(cd - 0.9, 0, z0), F.p(cd - 0.9, 0, z1), F.p(0, 0, z1)])
            B.poly(W, [F.p(cd + 0.9, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(cd + 0.9, 0, z1)])
            if z1 > ze:
                B.poly(W, [F.p(cd - 0.9, 0, ze), F.p(cd + 0.9, 0, ze), F.p(cd + 0.9, 0, z1), F.p(cd - 0.9, 0, z1)])
        else:
            B.poly(W, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for a, b, i in cols:
            if i == dbay and zb < ze:
                lo, hi = max(zb, ze), zt
                B.poly(W, [F.p(cur, 0, zb), F.p(cd - 0.9, 0, zb), F.p(cd - 0.9, 0, zt), F.p(cur, 0, zt)])
                if hi > lo: B.poly(W, [F.p(cd - 0.9, 0, lo), F.p(cd + 0.9, 0, lo), F.p(cd + 0.9, 0, hi), F.p(cd - 0.9, 0, hi)])
                cur = cd + 0.9; continue
            if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt, W); cur = b
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dbay is not None:
        _entry(B, F, cd, W, ze)
        sk = (0, cd - 1.6, cd + 1.6, L)
    else:
        sk = (0, L)
    # limestone water table and belt course above ground floor (skip door)
    for j in range(0, len(sk), 2):
        s0, s1 = sk[j], sk[j + 1]
        B.fbox(K + "stone", F, s0 - 0.03, s1 + 0.03, 0.0, 0.08, 0.0, 0.8)
        B.fbox(K + "stone", F, s0 - 0.03, s1 + 0.03, 0.0, 0.1, 0.8, 0.9)
    zbelt = He / NF
    B.fbox(K + "stone", F, -0.04, L + 0.04, 0.0, 0.1, zbelt + 0.2, zbelt + 0.45)
    # corner quoins (brick-proud)
    for s0 in (0.0, L - 0.5):
        for k in range(int(He / 0.6)):
            if k % 2: continue
            z = k * 0.6
            B.fbox(W, F, s0, s0 + 0.5, 0.0, 0.03, z, z + 0.6)


def _cornice(B, F, L, He, W):
    S = K + "stone"
    B.fbox(S, F, -0.05, L + 0.05, 0.0, 0.12, He - 0.7, He - 0.45)      # architrave
    B.fbox(S, F, -0.1, L + 0.1, 0.0, 0.25, He - 0.2, He)                # bed moulding
    B.fbox(S, F, -0.15, L + 0.15, 0.0, 0.6, He, He + 0.22)              # corona
    B.fbox(S, F, -0.15, L + 0.15, 0.0, 0.66, He + 0.22, He + 0.3)       # cymatium
    n = int(L / 0.6)
    for k in range(n):
        s = (L - (n - 1) * 0.6) / 2 + k * 0.6
        B.fbox(K + "modillion", F, s - 0.08, s + 0.08, 0.25, 0.55, He - 0.18, He)
    zp = He + 1.1
    B.poly(W, [F.p(0, 0, He + 0.3), F.p(L, 0, He + 0.3), F.p(L, 0, zp), F.p(0, 0, zp)])
    B.poly(W, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, zp), F.p(L, -0.3, zp)])
    B.fbox(S, F, -0.05, L + 0.05, -0.35, 0.06, zp, zp + 0.12)


def _house(B, cx, cy, w, l, z0, z1, ang, W, mat_roof):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))]
    B.prism(W, pts, z0, z1, cap_m=mat_roof)
    pts2 = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w - .1, -l - .1), (w + .1, -l - .1), (w + .1, l + .1), (-w - .1, l + .1))]
    B.prism(K + "stone", pts2, z1, z1 + 0.15)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("266-2")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    order = sorted(range(n), key=lambda i: -lens[i])
    doors = set(order[:3])
    sc_site.cap(B, K + "roof", P, [], He + 0.02)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i in doors)
        _cornice(B, F, L, He, W)
    F0, _ = Frame.between(P[order[0]], P[(order[0] + 1) % n])
    ang = math.atan2(F0.t[1], F0.t[0])
    cands = []
    for i in order[:8]:
        F, L = Frame.between(P[i], P[(i + 1) % n])
        cands.append(F.p(L / 2, -4.5, 0)[:2])
    placed = 0
    for x, y in cands:
        if placed >= 2: break
        if not all(sc_site._pip(x + dx, y + dy, P) for dx in (-2.4, 0, 2.4) for dy in (-2.4, 0, 2.4)): continue
        _house(B, x, y, 1.8, 2.2, He, max(Ht, He + 3.0), ang, W, K + "roof")
        placed += 1
    # brick chimneys near walls
    for i in order[3:9]:
        F, L = Frame.between(P[i], P[(i + 1) % n])
        x, y = F.p(L / 2, -1.2, 0)[:2]
        if not sc_site._pip(x, y, P): continue
        sc_site.chimney(B, x, y, He, He + 2.6, W, ang=ang) if hasattr(sc_site, "chimney") else None
    for i in range(10):
        x = rnd.uniform(min(p[0] for p in P), max(p[0] for p in P)); y = rnd.uniform(min(p[1] for p in P), max(p[1] for p in P))
        if sc_site._pip(x, y, P) and all(sc_site._pip(x + dx, y + dy, P) for dx in (-0.6, 0.6) for dy in (-0.6, 0.6)):
            B.cyl(K + "mech", x, y, 0.15, He, He + 2.4, seg=12); B.cyl(K + "mech", x, y, 0.22, He + 2.4, He + 2.6, seg=12)
