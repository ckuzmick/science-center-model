import sc_site_v1
"""376-1: Harvard Square commercial block (Brattle / Church St area), approx. 1920s five-storey brick
office-retail building with a rounded street corner. Ground-floor shopfronts with awnings, brick upper storeys with
cast-stone sills/lintels and 1-over-1 sash, stone belt course over the shops, bracketed sheet-metal cornice, coped
parapet, flat membrane roof with stair/elevator bulkhead, mechanical units and vents."""
from sc_lib import *
import math, random
import sc_site

K = "b376_1_"


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.36, 0.15, 0.09), rough=0.85)
    M[K + "stone"] = mat_concrete(K + "stone", (0.70, 0.66, 0.58), rough=0.8, stain=0.35, speck=0.1)
    M[K + "sash"] = mat_paint(K + "sash", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "cornice"] = mat_paint(K + "cornice", (0.20, 0.22, 0.20), rough=0.45, metallic=0.3)
    M[K + "bracket"] = mat_paint(K + "bracket", (0.20, 0.22, 0.20), rough=0.45, metallic=0.3)
    M[K + "roof"] = mat_membrane(K + "roof", (0.40, 0.40, 0.38))
    M[K + "mech"] = mat_paint(K + "mech", (0.60, 0.61, 0.60), rough=0.5, metallic=0.4)


ZS = 4.4          # top of shop storey (incl. belt course)
NUP = 4           # upper floors


def _win(B, F, a, b, zb, zt, W):
    d = 0.24
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    S = K + "sash"; t = 0.07
    B.fbox(S, F, a, b, -d, -d + 0.07, zb, zb + t); B.fbox(S, F, a, b, -d, -d + 0.07, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, -d + 0.07, zb, zt); B.fbox(S, F, b - t, b, -d, -d + 0.07, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, -d + 0.02, -d + 0.1, zm - 0.035, zm + 0.035)              # meeting rail
    B.fbox(K + "muntin", F, a, b, -d + 0.07, -d + 0.1, zt - 0.03, zt)             # upper sash offset
    B.fbox(K + "stone", F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.1, zb)          # sill
    B.fbox(K + "stone", F, a - 0.15, b + 0.15, -0.01, 0.04, zt, zt + 0.3)          # lintel
    B.fbox(K + "stone", F, (a + b) / 2 - 0.12, (a + b) / 2 + 0.12, 0.0, 0.07, zt, zt + 0.34)  # keystone


def _upper(B, F, L, He, W):
    fh = (He - ZS - 1.0) / NUP
    bay = 2.6; ww = 1.15
    n = int((L - 0.8) // bay)
    if n < 1:
        B.poly(W, [F.p(0, 0, ZS), F.p(L, 0, ZS), F.p(L, 0, He), F.p(0, 0, He)]); return
    m0 = (L - n * bay) / 2
    rows = [(ZS + k * fh + 0.85, ZS + k * fh + 0.85 + min(2.0, fh - 1.2)) for k in range(NUP)]
    zs = [ZS]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        if zs[j + 1] > zs[j] + 1e-3:
            B.poly(W, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for zb, zt in rows:
        cur = 0.0
        for i in range(n):
            a = m0 + i * bay + (bay - ww) / 2; b = a + ww
            B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _win(B, F, a, b, zb, zt, W); cur = b
        B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])


def _ground(B, F, L, W, rnd):
    if L < 3.0:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, ZS), F.p(0, 0, ZS)]); return
    zt = sc_site_v1.shopfront(B, F, L, W, rnd)
    if zt < ZS: B.poly(W, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, ZS), F.p(0, 0, ZS)])


def _trim(B, F, L, He, W):
    e = 0.02
    B.fbox(K + "stone", F, -e, L + e, 0.0, 0.12, ZS - 0.35, ZS)                    # belt over shops
    B.fbox(K + "stone", F, -e, L + e, 0.0, 0.06, ZS + 0.0, ZS + 0.12)
    B.fbox(W, F, -e, L + e, 0.0, 0.06, He - 0.9, He - 0.6)                        # corbelled brick
    B.fbox(K + "cornice", F, -e, L + e, 0.0, 0.18, He - 0.6, He - 0.3)            # frieze
    B.fbox(K + "cornice", F, -e, L + e, 0.0, 0.55, He - 0.3, He - 0.18)           # soffit
    B.fbox(K + "cornice", F, -e, L + e, 0.0, 0.62, He - 0.18, He)                 # crown
    if L > 1.2:
        nb = max(1, int(L // 1.3))
        for k in range(nb + 1):
            s = L * k / nb if nb else 0
            s = min(max(s, 0.1), L - 0.1)
            B.fbox(K + "bracket", F, s - 0.07, s + 0.07, 0.15, 0.52, He - 0.62, He - 0.3)
    zp = He + 1.0                                                                # parapet
    B.poly(W, [F.p(0, 0, He), F.p(L, 0, He), F.p(L, 0, zp), F.p(0, 0, zp)])
    B.poly(W, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, zp), F.p(L, -0.3, zp)])
    B.fbox(K + "stone", F, -0.04, L + 0.04, -0.34, 0.06, zp, zp + 0.12)


def _house(B, cx, cy, w, l, z0, z1, ang, m, cap):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))]
    B.prism(m, pts, z0, z1, cap_m=cap)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"; rnd = random.Random("376-1")
    n = len(P)
    sc_site.cap(B, K + "roof", P, [], He + 0.02)
    lens = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n]); lens.append(L)
        if L < 0.02: continue
        _ground(B, F, L, W, rnd)
        _upper(B, F, L, He, W)
        _trim(B, F, L, He, W)
    i0 = max(range(n), key=lambda i: lens[i])
    F0, _ = Frame.between(P[i0], P[(i0 + 1) % n]); ang = math.atan2(F0.t[1], F0.t[0])
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    if not sc_site._pip(cx, cy, P): cx, cy = F0.p(lens[i0] / 2, -6, 0)[:2]
    _house(B, cx, cy, 2.2, 3.0, He, max(Ht, He + 2.8), ang, W, K + "roof")       # stair / elevator bulkhead
    for k, (du, dv) in enumerate(((5.0, 0.0), (-5.0, 2.0), (0.0, -6.0))):
        c, s = math.cos(ang), math.sin(ang)
        ux, uy = cx + c * du - s * dv, cy + s * du + c * dv
        if sc_site._pip(ux, uy, P):
            _house(B, ux, uy, 1.1, 0.8, He, He + 1.4, ang, K + "mech", K + "mech")
            B.cyl(K + "mech", ux, uy, 0.45, He + 1.4, He + 1.55, seg=16)
    for i in range(10):
        x = rnd.uniform(min(p[0] for p in P), max(p[0] for p in P)); y = rnd.uniform(min(p[1] for p in P), max(p[1] for p in P))
        if sc_site._pip(x, y, P):
            B.cyl(K + "mech", x, y, 0.09, He, He + 0.8, seg=10)
