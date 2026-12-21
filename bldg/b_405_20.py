import sc_site_v1
"""405-20: mid-rise Harvard Square commercial/office block south of the Square (Mt Auburn / JFK St area), c.1920s-80s
Cambridge type: six storeys of red brick over a limestone-clad shopfront base, punched 1-over-1 windows with stone sills and
soldier-course lintels, limestone belt course over the base and under the attic storey, copper-capped stone cornice and
brick parapet, flat membrane roof with a set-back brick penthouse storey, elevator/mechanical bulkhead, RTUs and a water tower."""
from sc_lib import *
import sc_site, math, random

WALL = "c_brick2"
LIME = "c_lime"
BASE = 4.4                    # shopfront base height
FL = 3.35                     # typical floor height
BAY = 3.0


def materials(M):
    M["b405_20_sash"] = mat_paint("b405_20_sash", (0.16, 0.17, 0.17), rough=0.35, metallic=0.6)
    M["b405_20_mull"] = mat_paint("b405_20_mull", (0.14, 0.15, 0.15), rough=0.35, metallic=0.6)
    M["b405_20_soldier"] = mat_pbr("b405_20_soldier", "brick", 2.0, (0.42, 0.18, 0.12)) if False else mat_paint("b405_20_soldier", (0.36, 0.15, 0.10), rough=0.85)
    M["b405_20_roof"] = mat_membrane("b405_20_roof", (0.50, 0.50, 0.49))
    M["b405_20_mech"] = mat_paint("b405_20_mech", (0.62, 0.63, 0.62), rough=0.5, metallic=0.3)
    M["b405_20_wood"] = mat_paint("b405_20_wood", (0.32, 0.24, 0.17), rough=0.8)


def _offset(R, t):
    n = len(R); out = []
    for i in range(n):
        a, b, c = R[i - 1], R[i], R[(i + 1) % n]
        d1 = (b[0] - a[0], b[1] - a[1]); l1 = math.hypot(*d1) or 1
        d2 = (c[0] - b[0], c[1] - b[1]); l2 = math.hypot(*d2) or 1
        n1 = (-d1[1] / l1, d1[0] / l1); n2 = (-d2[1] / l2, d2[0] / l2)
        m = (n1[0] + n2[0], n1[1] + n2[1]); ml = math.hypot(*m)
        if ml < 1e-6: m = n1; ml = 1
        m = (m[0] / ml, m[1] / ml); cos = m[0] * n1[0] + m[1] * n1[1]
        k = t / max(cos, 0.45)
        out.append((b[0] + m[0] * k, b[1] + m[1] * k))
    return out


def _window(B, F, a, b, zb, zt):
    d = 0.22
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(LIME, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.06; fm = "b405_20_sash"
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.05, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.05, zb, zt)
    zm = zb + (zt - zb) * 0.55
    B.fbox("b405_20_mull", F, a, b, -d, -d + 0.07, zm - 0.035, zm + 0.035)             # 1-over-1 meeting rail
    B.fbox(LIME, F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.1, zb)                       # stone sill
    B.fbox("b405_20_soldier", F, a - 0.05, b + 0.05, -0.005, 0.02, zt, zt + 0.24)       # soldier-course lintel


def _wallstrip(B, F, s0, s1, z0, z1):
    if s1 > s0 + 1e-3 and z1 > z0 + 1e-3:
        B.poly(WALL, [F.p(s0, 0, z0), F.p(s1, 0, z0), F.p(s1, 0, z1), F.p(s0, 0, z1)])


def _facade(B, F, L, He, rnd, main=False):
    # base: limestone shopfront (or plain rusticated stone on short walls)
    if L >= 6.0:
        sc_site_v1.shopfront(B, F, L, LIME, rnd)
        B.poly(LIME, [F.p(0, 0, 4.2), F.p(L, 0, 4.2), F.p(L, 0, BASE), F.p(0, 0, BASE)])
    else:
        B.poly(LIME, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, BASE), F.p(0, 0, BASE)])
    k = 0.6
    while k < BASE - 0.1:                                                                 # rustication joints
        B.fbox("g_curb", F, 0, L, 0.0, 0.012, k, k + 0.03) if L < 6.0 else None; k += 0.6
    B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.06, -0.05, 0.45)                          # granite plinth
    B.fbox(LIME, F, -0.06, L + 0.06, 0.0, 0.22, BASE - 0.05, BASE + 0.3)                  # belt course over base
    B.fbox(LIME, F, -0.03, L + 0.03, 0.0, 0.1, BASE + 0.3, BASE + 0.4)
    # upper storeys
    z0 = BASE + 0.4; zc = He - 1.1                                                        # cornice zone above
    nfl = max(1, int((zc - BASE) // FL))
    rows = []
    for f in range(nfl):
        zf = BASE + f * FL
        rows.append((zf + 0.95, zf + 0.95 + 1.85))
    n = int((L - 0.6) // BAY)
    if n < 1:
        _wallstrip(B, F, 0, L, z0, zc); return
    m = (L - n * BAY) / 2; ww = 1.25
    cols = [(m + i * BAY + (BAY - ww) / 2, m + i * BAY + (BAY + ww) / 2) for i in range(n)]
    zs = [z0]
    for zb, zt in rows: zs += [max(zb, z0), zt]
    zs.append(zc)
    for j in range(0, len(zs) - 1, 2): _wallstrip(B, F, 0, L, zs[j], zs[j + 1])
    for zb, zt in rows:
        cur = 0.0
        for a, b in cols:
            _wallstrip(B, F, cur, a, zb, zt); _window(B, F, a, b, zb, zt); cur = b
        _wallstrip(B, F, cur, L, zb, zt)
    # stone belt under top storey, corner quoins
    zt5 = BASE + (nfl - 1) * FL + 0.75
    B.fbox(LIME, F, -0.03, L + 0.03, 0.0, 0.09, zt5 - 0.08, zt5 + 0.1)
    for s0, s1 in ((0.0, 0.55), (L - 0.55, L)):
        z = BASE + 0.4
        while z < zc - 0.3:
            w = 0.55 if int((z - BASE) / 0.5) % 2 == 0 else 0.38
            a_, b_ = (s0, s0 + w) if s0 == 0.0 else (s1 - w, s1)
            B.fbox(LIME, F, a_, b_, 0.0, 0.035, z + 0.02, z + 0.48); z += 0.5
    # entablature + cornice + parapet
    B.fbox(LIME, F, -0.02, L + 0.02, 0.0, 0.08, zc - 0.05, zc + 0.45)                     # frieze
    B.fbox(LIME, F, -0.12, L + 0.12, 0.0, 0.2, zc + 0.45, zc + 0.6)
    B.fbox(LIME, F, -0.3, L + 0.3, 0.0, 0.5, zc + 0.6, zc + 0.85)                         # corona
    k = 0.35
    while k < L - 0.2:                                                                    # dentils
        B.fbox("b405_20_soldier", F, k - 0.05, k + 0.05, 0.1, 0.3, zc + 0.48, zc + 0.6); k += 0.3
    B.fbox("c_copper", F, -0.32, L + 0.32, 0.0, 0.52, zc + 0.85, zc + 0.9)
    _wallstrip(B, F, 0, L, zc + 0.9, He + 0.9)                                            # brick parapet
    B.fbox(LIME, F, -0.05, L + 0.05, -0.35, 0.05, He + 0.9, He + 1.02)                   # coping


def build(B, r, P, He, Ht):
    rnd = random.Random(40520)
    O = P if sc_site.area(P) > 0 else P[::-1]
    for i in range(len(O)):
        F, L = Frame.between(O[i], O[(i + 1) % len(O)])
        if L < 0.05: continue
        _facade(B, F, L, He, rnd)
    # parapet inner face + roof deck
    Oi = _offset(O, 0.3)
    sc_site.ring_walls(B, WALL, Oi[::-1], He - 0.2, He + 0.9)
    sc_site.cap(B, "b405_20_roof", Oi, [], He - 0.2)
    # set-back penthouse storey (brick, ribbon of windows) and mechanical bulkhead
    Pi = _offset(O, 4.5)
    zp = He - 0.2; zp1 = min(Ht - 3.4, zp + 3.8)
    for i in range(len(Pi)):
        F, L = Frame.between(Pi[i], Pi[(i + 1) % len(Pi)])
        if L < 0.3: continue
        _wallstrip(B, F, 0, L, zp, zp1)
        n = int(L // 2.4)
        for j in range(n):
            a = (L - n * 2.4) / 2 + j * 2.4 + 0.45; b = a + 1.5
            B.poly("c_glass", [F.p(a, 0.02, zp + 0.9), F.p(b, 0.02, zp + 0.9), F.p(b, 0.02, zp + 2.9), F.p(a, 0.02, zp + 2.9)])
            B.fbox("b405_20_sash", F, a - 0.05, b + 0.05, 0.0, 0.06, zp + 0.85, zp + 0.92)
            B.fbox("b405_20_sash", F, a - 0.05, b + 0.05, 0.0, 0.06, zp + 2.88, zp + 2.95)
        B.fbox(LIME, F, -0.1, L + 0.1, 0.0, 0.15, zp1 - 0.25, zp1)
    sc_site.cap(B, "b405_20_roof", Pi, [], zp1)
    cx = sum(p[0] for p in Pi) / len(Pi); cy = sum(p[1] for p in Pi) / len(Pi)
    # elevator / stair bulkhead up to Ht
    B.box(WALL, cx - 3.0, cx + 3.0, cy - 2.5, cy + 2.5, zp1, Ht - 0.3)
    B.box(LIME, cx - 3.15, cx + 3.15, cy - 2.65, cy + 2.65, Ht - 0.3, Ht)
    B.box("louver", cx - 1.5, cx + 1.5, cy - 2.56, cy - 2.5, zp1 + 1.0, zp1 + 2.6)
    # RTUs, ducts, water tower
    for dx, dy in ((-8, 4), (6, -5), (7, 5), (-7, -4)):
        x, y = cx + dx * 0.8, cy + dy * 0.8
        B.box("b405_20_mech", x - 1.3, x + 1.3, y - 0.9, y + 0.9, zp1, zp1 + 1.4)
        B.box("louver", x - 1.32, x + 1.32, y - 0.6, y + 0.6, zp1 + 0.3, zp1 + 1.1)
        B.cyl("louver", x + 0.6, y, 0.4, zp1 + 1.4, zp1 + 1.55, seg=16)
    B.pipe("b405_20_mech", (cx - 6.4, cy + 3.2, zp1 + 0.8), (cx - 3.0, cy + 1.0, zp1 + 0.8), 0.25)
    wx, wy = cx + 2.0, cy - 6.0
    for ox, oy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        B.pipe("b405_20_mech", (wx + ox * 1.0, wy + oy * 1.0, zp1), (wx + ox * 0.9, wy + oy * 0.9, zp1 + 2.4), 0.07, seg=6)
    B.cyl("b405_20_wood", wx, wy, 1.45, zp1 + 2.4, zp1 + 5.0, seg=24, r_top=1.35)
    B.cyl("b405_20_wood", wx, wy, 1.5, zp1 + 5.0, zp1 + 6.0, seg=24, r_top=0.15)
    for z in (zp1 + 2.8, zp1 + 3.7, zp1 + 4.6):
        B.cyl("louver", wx, wy, 1.47, z, z + 0.06, seg=24, cap=False)
