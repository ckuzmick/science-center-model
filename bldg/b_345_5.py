"""345-5: Sheraton Commander Hotel (1927), 16 Garden St, facing Cambridge Common (probable ID from location/size).
Six-storey Georgian Revival red-brick block on an irregular L plan: limestone ground storey, 6-over-6 double-hung sash
with white trim, splayed limestone lintels with keystones, stone sills, limestone quoins and belt course, modillioned
white cornice, brick parapet with coping, entrance canopy, rooftop penthouse + mechanicals."""
from sc_lib import *
import math, random
import sc_site

K = "b345_5_"
ZG = 4.3          # ground storey height


def materials(M):
    M[K + "brick"] = M.get("c_brick1")
    M[K + "stone"] = M.get("c_lime")
    M[K + "trim"] = mat_paint(K + "trim", (0.72, 0.71, 0.67), rough=0.4, dirt=0.15)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.72, 0.71, 0.67), rough=0.4, dirt=0.1)
    M[K + "modillion"] = mat_paint(K + "modillion", (0.70, 0.69, 0.65), rough=0.45, dirt=0.2)
    M[K + "canopy"] = mat_paint(K + "canopy", (0.03, 0.06, 0.04), rough=0.5, dirt=0.1)
    M[K + "roof"] = M.get("c_roofflat")
    M[K + "mech"] = mat_paint(K + "mech", (0.60, 0.61, 0.60), rough=0.5, metallic=0.4)
    M[K + "door"] = M.get("c_door")


def _sash(B, F, a, b, zb, zt, d):
    T = K + "trim"; U = K + "muntin"; t = 0.07
    B.fbox(T, F, a, b, -d, -d + 0.07, zb, zb + t); B.fbox(T, F, a, b, -d, -d + 0.07, zt - t, zt)
    B.fbox(T, F, a, a + t, -d, -d + 0.07, zb, zt); B.fbox(T, F, b - t, b, -d, -d + 0.07, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(T, F, a, b, -d, -d + 0.09, zm - 0.035, zm + 0.035)            # meeting rail
    for k in (1, 2):                                                     # 6-over-6 muntins
        s = a + (b - a) * k / 3
        B.fbox(U, F, s - 0.015, s + 0.015, -d, -d + 0.04, zb, zt)
    for z0, z1 in ((zb, zm), (zm, zt)):
        z = (z0 + z1) / 2
        B.fbox(U, F, a, b, -d, -d + 0.04, z - 0.015, z + 0.015)


def _window(B, F, a, b, zb, zt, W, ground=False):
    d = 0.25
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    _sash(B, F, a, b, zb, zt, d - 0.02)
    S = K + "stone"
    B.fbox(S, F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.1, zb)          # sill
    if ground:
        B.fbox(S, F, a - 0.15, b + 0.15, 0.0, 0.05, zt, zt + 0.35)
        return
    # splayed flat-arch lintel with projecting keystone
    h = 0.34
    B.hexa(S, [F.p(a - 0.08, 0.0, zt), F.p(b + 0.08, 0.0, zt), F.p(b + 0.25, 0.0, zt + h), F.p(a - 0.25, 0.0, zt + h),
               F.p(a - 0.08, 0.04, zt), F.p(b + 0.08, 0.04, zt), F.p(b + 0.25, 0.04, zt + h), F.p(a - 0.25, 0.04, zt + h)])
    c = (a + b) / 2
    B.fbox(S, F, c - 0.11, c + 0.11, 0.0, 0.08, zt - 0.05, zt + h + 0.04)


def _wall(B, F, L, He, W, rows, entry):
    S = K + "stone"
    bay = 3.0; ww = 1.05
    n = int((L - 0.8) // bay)
    if L < 2.6 or n < 1:
        B.poly(S, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, ZG), F.p(0, 0, ZG)])
        B.poly(W, [F.p(0, 0, ZG), F.p(L, 0, ZG), F.p(L, 0, He), F.p(0, 0, He)])
        return
    margin = (L - n * bay) / 2
    dbay = n // 2 if (entry and n >= 3) else None
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):                                   # solid horizontal bands
        z0, z1 = zs[j], zs[j + 1]
        if z1 <= z0 + 1e-3: continue
        segs = [(z0, min(z1, ZG), S), (max(z0, ZG), z1, W)]
        for za, zb_, m in segs:
            if zb_ <= za + 1e-3: continue
            if dbay is not None and za < 3.4:
                c = margin + dbay * bay + bay / 2; zc = min(zb_, 3.4)
                B.poly(m, [F.p(0, 0, za), F.p(c - 1.1, 0, za), F.p(c - 1.1, 0, zc), F.p(0, 0, zc)])
                B.poly(m, [F.p(c + 1.1, 0, za), F.p(L, 0, za), F.p(L, 0, zc), F.p(c + 1.1, 0, zc)])
                if zb_ > zc: B.poly(m, [F.p(0, 0, zc), F.p(L, 0, zc), F.p(L, 0, zb_), F.p(0, 0, zb_)])
            else:
                B.poly(m, [F.p(0, 0, za), F.p(L, 0, za), F.p(L, 0, zb_), F.p(0, 0, zb_)])
    for ri, (zb, zt) in enumerate(rows):
        m = S if zt <= ZG + 0.01 else W
        cur = 0.0
        for a, b, i in cols:
            if ri == 0 and i == dbay:
                c = margin + i * bay + bay / 2
                B.poly(m, [F.p(cur, 0, zb), F.p(c - 1.1, 0, zb), F.p(c - 1.1, 0, zt), F.p(cur, 0, zt)])
                if zt > 3.4: B.poly(m, [F.p(c - 1.1, 0, 3.4), F.p(c + 1.1, 0, 3.4), F.p(c + 1.1, 0, zt), F.p(c - 1.1, 0, zt)])
                cur = c + 1.1; continue
            if a > cur + 1e-3: B.poly(m, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt, m, ground=(ri == 0)); cur = b
        if L > cur + 1e-3: B.poly(m, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dbay is not None:
        c = margin + dbay * bay + bay / 2; d = 0.6
        for s_ in (c - 1.1, c + 1.1):
            B.poly(S, [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, 3.4), F.p(s_, 0, 3.4)])
        B.poly(S, [F.p(c - 1.1, 0, 3.4), F.p(c + 1.1, 0, 3.4), F.p(c + 1.1, -d, 3.4), F.p(c - 1.1, -d, 3.4)])
        B.fbox(K + "door", F, c - 1.0, c - 0.02, -d, -d + 0.06, 0.15, 2.6)
        B.fbox(K + "door", F, c + 0.02, c + 1.0, -d, -d + 0.06, 0.15, 2.6)
        for s_ in (c - 0.8, c + 0.22):
            B.fbox("c_glass", F, s_, s_ + 0.58, -d + 0.05, -d + 0.07, 0.9, 2.4)
        B.fbox("c_glass", F, c - 1.1, c + 1.1, -d, -d + 0.03, 2.65, 3.4)
        B.fbox(K + "trim", F, c - 1.1, c + 1.1, -d, -d + 0.08, 2.6, 2.68)
        for s_ in (c - 1.6, c + 1.2):                                    # pilasters
            B.fbox(S, F, s_, s_ + 0.4, 0.0, 0.15, 0.0, 3.6)
        B.fbox(S, F, c - 1.8, c + 1.8, 0.0, 0.3, 3.6, 3.95)              # entablature
        # projecting canopy on posts
        B.fbox(K + "canopy", F, c - 2.0, c + 2.0, 0.0, 4.5, 3.25, 3.55)
        B.fbox(K + "trim", F, c - 2.05, c + 2.05, 0.0, 4.55, 3.55, 3.62)
        for s_ in (c - 1.9, c + 1.9):
            B.cyl(K + "trim", *F.p(s_, 4.3, 0)[:2], 0.06, 0.0, 3.25, seg=10)
        for k in range(3):
            B.fbox("g_curb", F, c - 1.3, c + 1.3, 0.0, 0.4 * (3 - k), 0.05 * k, 0.05 * (k + 1))
    # base, belt courses
    B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.08, 0.0, 0.6)
    B.fbox(S, F, -0.04, L + 0.04, 0.0, 0.12, ZG - 0.1, ZG + 0.25)       # belt over limestone storey
    B.fbox(S, F, -0.03, L + 0.03, 0.0, 0.06, ZG + 3.2 * 4 - 0.25, ZG + 3.2 * 4 - 0.05)   # sill course under top floor


def _cornice(B, F, L, He, W):
    T = K + "trim"
    B.fbox(T, F, -0.1, L + 0.1, 0.0, 0.12, He - 0.55, He - 0.3)           # architrave/frieze
    B.fbox(T, F, -0.2, L + 0.2, 0.0, 0.30, He - 0.3, He - 0.18)
    B.fbox(T, F, -0.45, L + 0.45, 0.0, 0.65, He - 0.18, He + 0.05)        # corona
    B.fbox(T, F, -0.5, L + 0.5, 0.0, 0.72, He + 0.05, He + 0.15)          # cymatium
    n = int(L / 0.6)
    for k in range(n):
        s = (k + 0.5) * L / n
        B.fbox(K + "modillion", F, s - 0.07, s + 0.07, 0.12, 0.6, He - 0.3, He - 0.18)
    zp = He + 1.1                                                          # brick parapet
    B.poly(W, [F.p(0, 0, He + 0.15), F.p(L, 0, He + 0.15), F.p(L, 0, zp), F.p(0, 0, zp)])
    B.poly(W, [F.p(L, -0.35, He), F.p(0, -0.35, He), F.p(0, -0.35, zp), F.p(L, -0.35, zp)])
    B.fbox(K + "stone", F, -0.05, L + 0.05, -0.4, 0.08, zp, zp + 0.14)


def _quoins(B, F, L, He):
    z = ZG + 0.25; k = 0
    while z + 0.35 < He - 0.55:
        w = 0.9 if k % 2 == 0 else 0.55
        B.fbox(K + "stone", F, 0.0, w, 0.0, 0.035, z, z + 0.32)
        B.fbox(K + "stone", F, L - (0.55 if k % 2 == 0 else 0.9), L, 0.0, 0.035, z, z + 0.32)
        z += 0.36; k += 1


def _house(B, cx, cy, w, l, z0, z1, ang, m, cap_m):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))]
    B.prism(m, pts, z0, z1, cap_m=cap_m)
    pts2 = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w - 0.15, -l - 0.15), (w + 0.15, -l - 0.15), (w + 0.15, l + 0.15), (-w - 0.15, l + 0.15))]
    B.prism(K + "stone", pts2, z1, z1 + 0.2, cap_m=K + "stone")


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("345-5")
    n = len(P)
    nfl = max(1, int(round((He - ZG) / 3.2)))
    fh = (He - ZG) / nfl
    rows = [(0.9, ZG - 0.8)]
    for k in range(nfl):
        zb = ZG + k * fh + 0.75
        rows.append((zb, min(zb + 1.85, ZG + (k + 1) * fh - 0.45)))
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    order = sorted(range(n), key=lambda i: -lens[i])
    entry = {order[0]}
    sc_site.cap(B, K + "roof", P, [], He + 0.02)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He - 0.55, W, rows, i in entry)
        B.poly(W, [F.p(0, 0, He - 0.55), F.p(L, 0, He - 0.55), F.p(L, 0, He + 0.15), F.p(0, 0, He + 0.15)])
        _cornice(B, F, L, He, W)
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) > 0 and L > 3:
            _quoins(B, F, L, He)
    # rooftop: brick penthouse(s) to TOP height, mechanical units, vents
    F0, _ = Frame.between(P[order[0]], P[(order[0] + 1) % n])
    ang = math.atan2(F0.t[1], F0.t[0])
    cands = []
    for i in order[:8]:
        F, L = Frame.between(P[i], P[(i + 1) % n])
        cands.append(F.p(L / 2, -5.0, 0)[:2])
    placed = 0
    for x, y in cands:
        if placed >= 2: break
        ok = all(sc_site._pip(x + dx, y + dy, P) for dx in (-3.5, 0, 3.5) for dy in (-3.5, 0, 3.5))
        if not ok: continue
        if placed == 0:
            _house(B, x, y, 3.0, 5.0, He, Ht - 0.2, ang, W, K + "roof")
        else:
            _house(B, x, y, 2.0, 2.5, He, He + 3.6, ang, W, K + "roof")
        placed += 1
        ux, uy = x + math.cos(ang) * 5.0, y + math.sin(ang) * 5.0
        if sc_site._pip(ux, uy, P):
            _house(B, ux, uy, 1.2, 0.8, He, He + 1.5, ang, K + "mech", K + "mech")
            for k in range(3):
                gx = ux + math.cos(ang) * (-0.7 + 0.7 * k); gy = uy + math.sin(ang) * (-0.7 + 0.7 * k)
                B.cyl(K + "mech", gx, gy, 0.3, He + 1.7, He + 1.8, seg=12)
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    for i in range(14):
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if all(sc_site._pip(x + dx, y + dy, P) for dx in (-0.8, 0.8) for dy in (-0.8, 0.8)):
            B.cyl(K + "mech", x, y, 0.1, He, He + 0.9, seg=10)
