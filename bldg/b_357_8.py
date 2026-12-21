"""357-8: Harvard Square commercial block (Church St / Mass Ave edge, NW of the Square).
Five-storey early-20th-century brick commercial building: tall ground-floor shopfronts between brick piers with
granite bases, signboards and awnings; four upper floors of paired double-hung windows with limestone sills and
lintels, limestone belt course over the shops, a bracketed sheet-metal cornice with modillions and dentils,
brick parapet with stone coping, flat membrane roof with stair bulkhead, elevator penthouse and HVAC units."""
from sc_lib import *
import math, random
import sc_site

K = "b357_8_"
ZG = 4.6           # ground floor (shop) height
NU = 4             # upper floors


def materials(M):
    M[K + "brick"] = M.get("c_brick3") or mat_paint(K + "brick", (0.30, 0.13, 0.08), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.6, 0.57, 0.5))
    M[K + "cornice"] = mat_paint(K + "cornice", (0.20, 0.19, 0.16), rough=0.45, dirt=0.25)
    M[K + "bracket"] = mat_paint(K + "bracket", (0.20, 0.19, 0.16), rough=0.45, dirt=0.25)
    M[K + "sash"] = mat_paint(K + "sash", (0.05, 0.06, 0.05), rough=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.05, 0.06, 0.05), rough=0.4)
    M[K + "shopframe"] = mat_paint(K + "shopframe", (0.03, 0.03, 0.03), rough=0.3, metallic=0.5)
    M[K + "sign"] = mat_paint(K + "sign", (0.04, 0.10, 0.07), rough=0.4)
    M[K + "awning"] = mat_paint(K + "awning", (0.25, 0.03, 0.03), rough=0.8, dirt=0.2)
    M[K + "roof"] = mat_membrane(K + "roof", (0.40, 0.40, 0.38))
    M[K + "mech"] = mat_paint(K + "mech", (0.60, 0.61, 0.60), rough=0.5, metallic=0.4)
    M[K + "lamp"] = mat_flat(K + "lamp", (1.0, 0.85, 0.62), 0.5, emission=2.5)


def _wallq(B, W, F, s0, s1, z0, z1):
    if s1 > s0 + 1e-3 and z1 > z0 + 1e-3:
        B.poly(W, [F.p(s0, 0, z0), F.p(s1, 0, z0), F.p(s1, 0, z1), F.p(s0, 0, z1)])


def _window(B, F, a, b, zb, zt, W):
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
    B.fbox(S, F, a, b, -d, -d + 0.09, zm - 0.035, zm + 0.035)                 # meeting rail
    M_ = K + "muntin"; c = (a + b) / 2
    B.fbox(M_, F, c - 0.015, c + 0.015, -d, -d + 0.05, zm, zt)               # 2-over-1 upper sash
    B.fbox(K + "stone", F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.1, zb)     # sill
    B.fbox(K + "stone", F, a - 0.14, b + 0.14, -0.01, 0.04, zt, zt + 0.32)    # lintel
    B.fbox(K + "stone", F, c - 0.1, c + 0.1, 0.03, 0.06, zt + 0.02, zt + 0.34)  # keystone


def _upper(B, F, L, He, W):
    fh = (He - 0.9 - ZG) / NU
    rows = [(ZG + k * fh + 0.85, ZG + k * fh + 0.85 + min(1.85, fh - 1.2)) for k in range(NU)]
    bay = 2.6; ww = 1.05
    n = int((L - 0.8) // bay)
    if n < 1:
        _wallq(B, W, F, 0, L, ZG, He); return
    margin = (L - n * bay) / 2
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2) for i in range(n)]
    zs = [ZG]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2): _wallq(B, W, F, 0, L, zs[j], zs[j + 1])
    for zb, zt in rows:
        cur = 0.0
        for a, b in cols:
            _wallq(B, W, F, cur, a, zb, zt); _window(B, F, a, b, zb, zt, W); cur = b
        _wallq(B, W, F, cur, L, zb, zt)
    # corner quoins-like brick pilasters
    for s0, s1 in ((0, 0.55), (L - 0.55, L)):
        B.fbox(W, F, s0, s1, 0.0, 0.08, ZG + 0.3, He - 0.9)
    # belt course over shops and sill course at 2nd floor
    B.fbox(K + "stone", F, -0.05, L + 0.05, 0.0, 0.14, ZG - 0.1, ZG + 0.35)
    B.fbox(K + "stone", F, -0.03, L + 0.03, 0.0, 0.06, ZG + fh * 3 + 0.65, ZG + fh * 3 + 0.75)


def _shops(B, F, L, W, rnd, idx):
    zt = ZG - 0.9
    n = max(1, int(L // 5.0)); st = L / n
    _wallq(B, W, F, 0, L, zt, ZG)
    lamp_ok = True
    for i in range(n):
        a, b = i * st + 0.5, (i + 1) * st - 0.5
        d = 0.35
        B.fbox(W, F, i * st, a, -d, 0.06, 0.0, zt); B.fbox(W, F, b, (i + 1) * st, -d, 0.06, 0.0, zt)
        B.fbox("g_curb", F, i * st - 0.02, a + 0.02, 0.06, 0.1, 0.0, 0.5); B.fbox("g_curb", F, b - 0.02, (i + 1) * st + 0.02, 0.06, 0.1, 0.0, 0.5)
        B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
        door = (i + idx) % 2 == 0 and (b - a) > 3.0
        B.fbox(K + "shopframe", F, a, b, -d, -d + 0.1, 0.0, 0.55)               # bulkhead
        if door:
            dc = b - 1.0
            B.poly("c_glass", [F.p(a, -d, 0.55), F.p(dc - 0.6, -d, 0.55), F.p(dc - 0.6, -d, zt - 0.8), F.p(a, -d, zt - 0.8)])
            B.fbox(K + "shopframe", F, dc - 0.6, dc + 0.6, -d - 0.6, -d - 0.5, 0.0, 2.4)  # recessed door
            B.fbox("c_glass", F, dc - 0.5, dc + 0.5, -d - 0.62, -d - 0.48, 0.1, 2.3)
            B.poly(K + "shopframe", [F.p(dc - 0.6, -d, 0.55), F.p(dc - 0.6, -d - 0.6, 0.55), F.p(dc - 0.6, -d - 0.6, 2.4), F.p(dc - 0.6, -d, 2.4)])
            B.poly("c_glass", [F.p(dc - 0.6, -d, 0.55), F.p(b, -d, 0.55), F.p(b, -d, 0.6), F.p(dc - 0.6, -d, 0.6)]) if False else None
            B.fbox(K + "shopframe", F, dc - 0.6, b, -d, -d + 0.08, 2.4, 2.5)
            B.poly("c_glass", [F.p(dc - 0.6, -d, 2.5), F.p(b, -d, 2.5), F.p(b, -d, zt - 0.8), F.p(dc - 0.6, -d, zt - 0.8)])
            B.poly("g_curb", [F.p(dc - 0.6, 0.0, 0.02), F.p(dc + 0.6, 0.0, 0.02), F.p(dc + 0.6, -d - 0.6, 0.02), F.p(dc - 0.6, -d - 0.6, 0.02)])
            B.fbox(K + "shopframe", F, b - 0.06, b, -d, -d + 0.1, 0.55, 2.4)
        else:
            B.poly("c_glass", [F.p(a, -d, 0.55), F.p(b, -d, 0.55), F.p(b, -d, zt - 0.8), F.p(a, -d, zt - 0.8)])
            for k in range(1, max(2, int((b - a) // 1.6))):
                s = a + (b - a) * k / max(2, int((b - a) // 1.6))
                B.fbox(K + "shopframe", F, s - 0.03, s + 0.03, -d, -d + 0.08, 0.55, zt - 0.8)
        B.fbox(K + "shopframe", F, a, b, -d, -d + 0.08, zt - 0.85, zt - 0.75)      # transom bar
        B.poly("c_glass", [F.p(a, -d + 0.01, zt - 0.75), F.p(b, -d + 0.01, zt - 0.75), F.p(b, -d + 0.01, zt), F.p(a, -d + 0.01, zt)])
        B.fbox(K + "sign", F, a - 0.1, b + 0.1, 0.0, 0.1, zt + 0.1, ZG - 0.2)       # signboard
        B.poly(K + "lamp", [F.p(a + 0.3, -d - 0.4, zt - 0.05), F.p(b - 0.3, -d - 0.4, zt - 0.05), F.p(b - 0.3, -d - 1.2, zt - 0.05), F.p(a + 0.3, -d - 1.2, zt - 0.05)])
        if rnd.random() < 0.6:                                                    # canvas awning
            B.hexa(K + "awning", [F.p(a, 0.0, zt - 0.05), F.p(b, 0.0, zt - 0.05), F.p(b, 1.4, zt - 0.8), F.p(a, 1.4, zt - 0.8),
                                  F.p(a, 0.0, zt), F.p(b, 0.0, zt), F.p(b, 1.4, zt - 0.75), F.p(a, 1.4, zt - 0.75)])
            for s_ in (a, b):
                B.poly(K + "awning", [F.p(s_, 0.0, zt - 0.05), F.p(s_, 1.4, zt - 0.8), F.p(s_, 1.4, zt - 1.0), F.p(s_, 0.0, zt - 1.0)])


def _cornice(B, F, L, He, W):
    zc = He - 0.9
    C = K + "cornice"
    B.fbox(C, F, -0.1, L + 0.1, 0.0, 0.12, zc - 0.25, zc)                   # frieze band
    B.fbox(C, F, -0.2, L + 0.2, 0.0, 0.3, zc, zc + 0.12)                     # bed mould
    for k in range(int(L / 0.25)):                                            # dentils
        s = 0.1 + k * 0.25
        if s + 0.12 < L: B.fbox(K + "bracket", F, s, s + 0.12, 0.12, 0.22, zc - 0.2, zc)
    B.fbox(C, F, -0.6, L + 0.6, 0.0, 0.75, zc + 0.42, zc + 0.6)              # corona
    B.fbox(C, F, -0.65, L + 0.65, 0.0, 0.82, zc + 0.6, zc + 0.68)             # cymatium
    nb = max(2, int(L / 1.3))
    for k in range(nb + 1):                                                   # scroll brackets
        s = 0.3 + (L - 0.6) * k / nb
        B.fbox(K + "bracket", F, s - 0.09, s + 0.09, 0.0, 0.7, zc + 0.12, zc + 0.42)
        B.fbox(K + "bracket", F, s - 0.08, s + 0.08, 0.0, 0.25, zc - 0.55, zc + 0.12)
    # parapet above
    _wallq(B, W, F, 0, L, zc + 0.68, He)
    B.poly(W, [F.p(L, -0.35, zc + 0.68), F.p(0, -0.35, zc + 0.68), F.p(0, -0.35, He), F.p(L, -0.35, He)])
    B.fbox(K + "stone", F, -0.05, L + 0.05, -0.4, 0.06, He, He + 0.12)


def _box(B, m, cx, cy, w, l, z0, z1, ang, cap=None):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))]
    B.prism(m, pts, z0, z1, cap_m=cap or m)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("357-8")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    sc_site.cap(B, K + "roof", P, [], He - 0.9 + 0.02)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        if L < 2.0:
            _wallq(B, W, F, 0, L, 0, He); B.fbox(K + "stone", F, 0, L, -0.4, 0.06, He, He + 0.12); continue
        if L >= 5.0:
            _shops(B, F, L, W, rnd, i)
        else:
            _wallq(B, W, F, 0, L, 0, ZG)
        _upper(B, F, L, He - 0.0, W) if False else _upper(B, F, L, He, W)
        _cornice(B, F, L, He, W)
    # rooftop
    zr = He - 0.9
    i0 = max(range(n), key=lambda i: lens[i])
    F0, _ = Frame.between(P[i0], P[(i0 + 1) % n])
    ang = math.atan2(F0.t[1], F0.t[0])
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    spots = [(cx, cy, 2.4, 2.0, 3.2, W), (cx + 6 * math.cos(ang), cy + 6 * math.sin(ang), 1.6, 1.1, 1.6, K + "mech"),
             (cx - 6 * math.cos(ang), cy - 6 * math.sin(ang), 1.4, 1.0, 1.5, K + "mech"),
             (cx + 4 * math.sin(ang), cy - 4 * math.cos(ang), 1.0, 1.0, 1.2, K + "mech")]
    for x, y, w, l, h, m in spots:
        if all(sc_site._pip(x + dx, y + dy, P) for dx in (-w - 0.5, w + 0.5) for dy in (-w - 0.5, w + 0.5)):
            _box(B, m, x, y, w, l, zr, zr + h, ang)
            if m == W:
                _box(B, K + "stone", x, y, w + 0.08, l + 0.08, zr + h, zr + h + 0.12, ang)
                F_, _ = Frame(x, y, math.cos(ang), math.sin(ang)), 0
                B.fbox(K + "shopframe", F_, -0.5, 0.5, l, l + 0.05, zr, zr + 2.1)   # bulkhead door
            else:
                for k in range(2):
                    B.cyl(K + "mech", x + (k - 0.5) * w * math.cos(ang), y + (k - 0.5) * w * math.sin(ang), 0.4, zr + h, zr + h + 0.15, seg=14)
    for k in range(6):
        x = cx + rnd.uniform(-9, 9); y = cy + rnd.uniform(-9, 9)
        if sc_site._pip(x, y, P):
            B.cyl(K + "mech", x, y, 0.08, zr, zr + 0.8, seg=10)
