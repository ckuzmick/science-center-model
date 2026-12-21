"""318-1: Canaday Hall (1974, Ben Thompson / TAC), north-east Harvard Yard.
Zig-zag plan of four-storey red-brick dormitory entries; deep punched windows with dark bronze aluminium frames and
mullions, cast-stone sills and soffits, brick soldier course belts, recessed entry porches, flat roof behind a
coped parapet with brick stair/elevator penthouses and rooftop mechanical units."""
from sc_lib import *
import math, random
import sc_site

K = "b318_1_"
NF = 4


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.34, 0.13, 0.08), rough=0.85)
    M[K + "stone"] = mat_concrete(K + "stone", (0.62, 0.58, 0.52), rough=0.8, stain=0.3, speck=0.1)
    M[K + "frame"] = mat_paint(K + "frame", (0.07, 0.06, 0.05), rough=0.35, metallic=0.6)
    M[K + "mullion"] = mat_paint(K + "mullion", (0.07, 0.06, 0.05), rough=0.35, metallic=0.6)
    M[K + "door"] = mat_paint(K + "door", (0.12, 0.08, 0.05), rough=0.4)
    M[K + "roof"] = mat_membrane(K + "roof", (0.42, 0.42, 0.40))
    M[K + "mech"] = mat_paint(K + "mech", (0.62, 0.63, 0.62), rough=0.5, metallic=0.4)


def _window(B, F, a, b, zb, zt, W):
    d = 0.3
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(K + "stone", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.06; S = K + "frame"
    B.fbox(S, F, a, b, -d, -d + 0.08, zb, zb + t); B.fbox(S, F, a, b, -d, -d + 0.08, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, -d + 0.08, zb, zt); B.fbox(S, F, b - t, b, -d, -d + 0.08, zb, zt)
    c = (a + b) / 2; zh = zb + 0.45
    B.fbox(K + "mullion", F, c - 0.03, c + 0.03, -d, -d + 0.07, zb, zt)
    B.fbox(K + "mullion", F, a, b, -d, -d + 0.07, zh - 0.03, zh + 0.03)      # hopper transom
    B.fbox(K + "stone", F, a - 0.06, b + 0.06, -0.02, 0.06, zb - 0.1, zb)     # projecting sill


def _entry(B, F, c, W, zt):
    a, b = c - 1.0, c + 1.0; d = 1.2
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(K + "stone", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("g_curb", [F.p(a, 0, 0.02), F.p(a, -d, 0.02), F.p(b, -d, 0.02), F.p(b, 0, 0.02)])
    B.fbox(K + "door", F, a + 0.15, c - 0.01, -d, -d + 0.06, 0.02, 2.3)
    B.fbox("c_glass", F, c + 0.01, b - 0.15, -d, -d + 0.04, 0.02, 2.3)
    B.fbox(K + "frame", F, a, b, -d, -d + 0.08, 2.3, 2.4)
    B.fbox("c_glass", F, a, b, -d, -d + 0.03, 2.4, zt)
    B.fbox(K + "frame", F, a, a + 0.12, -d, -d + 0.08, 0.02, zt)
    B.fbox(K + "frame", F, b - 0.12, b, -d, -d + 0.08, 0.02, zt)
    B.fbox(K + "mullion", F, c + 0.08, c + 0.12, -d + 0.04, -d + 0.1, 0.9, 1.0)  # push bar
    B.fbox(K + "stone", F, a - 0.2, b + 0.2, 0.0, 0.1, zt, zt + 0.25)          # lintel


def _wall(B, F, L, He, W, door):
    FG = He / NF
    rows = []
    for k in range(NF):
        zb = k * FG + 0.85; zt = zb + min(1.75, FG - 1.15)
        rows.append((zb, zt))
    bay = 2.4; ww = 1.0
    n = int((L - 0.8) // bay)
    if L < 2.0 or n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        return
    margin = (L - n * bay) / 2
    dbay = n // 2 if (door and n >= 3) else None
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
    ze = 2.9                                     # entry opening top
    # horizontal bands between window rows
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        z0, z1 = zs[j], zs[j + 1]
        if z1 <= z0 + 1e-3: continue
        if dbay is not None and z0 < ze:
            c = margin + dbay * bay + bay / 2
            B.poly(W, [F.p(0, 0, z0), F.p(c - 1, 0, z0), F.p(c - 1, 0, z1), F.p(0, 0, z1)])
            B.poly(W, [F.p(c + 1, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(c + 1, 0, z1)])
            if z1 > ze:
                B.poly(W, [F.p(c - 1, 0, ze), F.p(c + 1, 0, ze), F.p(c + 1, 0, z1), F.p(c - 1, 0, z1)])
        else:
            B.poly(W, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for a, b, i in cols:
            if i == dbay and zb < ze:
                c = margin + i * bay + bay / 2
                lo, hi = max(zb, ze), zt
                B.poly(W, [F.p(cur, 0, zb), F.p(c - 1, 0, zb), F.p(c - 1, 0, zt), F.p(cur, 0, zt)])
                if hi > lo: B.poly(W, [F.p(c - 1, 0, lo), F.p(c + 1, 0, lo), F.p(c + 1, 0, hi), F.p(c - 1, 0, hi)])
                cur = c + 1; continue
            if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt, W); cur = b
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dbay is not None:
        _entry(B, F, margin + dbay * bay + bay / 2, W, ze)
    # base course and soldier-course belts at floor lines
    B.fbox(K + "stone", F, -0.03, L + 0.03, 0.0, 0.05, 0.0, 0.45)
    for k in range(1, NF):
        z = k * (He / NF)
        B.fbox(W, F, -0.02, L + 0.02, 0.0, 0.035, z - 0.05, z + 0.18)


def _parapet(B, F, L, He, W):
    zp = He + 1.0
    B.poly(W, [F.p(0, 0, He), F.p(L, 0, He), F.p(L, 0, zp), F.p(0, 0, zp)])
    B.poly(W, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, zp), F.p(L, -0.3, zp)])
    B.fbox(K + "stone", F, -0.05, L + 0.05, -0.35, 0.06, zp, zp + 0.12)     # coping
    B.fbox(W, F, -0.02, L + 0.02, 0.0, 0.05, He - 0.3, He)                   # corbel band


def _house(B, cx, cy, w, l, z0, z1, ang, W, mat_roof):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))]
    B.prism(W, pts, z0, z1, cap_m=mat_roof)
    B.prism(K + "stone", [(cx + (c * u - s * v) * 1.02, cy + (s * u + c * v) * 1.02) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))],
            z1, z1 + 0.15)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("318-1")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    order = sorted(range(n), key=lambda i: -lens[i])
    doors = set(order[:4])
    sc_site.cap(B, K + "roof", P, [], He + 0.02)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i in doors)
        _parapet(B, F, L, He, W)
    # rooftop: brick stair / elevator penthouses and mechanical units, aligned to the longest wall
    F0, _ = Frame.between(P[order[0]], P[(order[0] + 1) % n])
    ang = math.atan2(F0.t[1], F0.t[0])
    cands = [(sum(p[0] for p in P) / n, sum(p[1] for p in P) / n)]
    for i in order[:6]:
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        cands.append(F.p(L / 2, -4.3, 0)[:2])
    placed = 0
    for x, y in cands:
        if placed >= 3: break
        ok = all(sc_site._pip(x + dx, y + dy, P) for dx in (-2.2, 0, 2.2) for dy in (-2.2, 0, 2.2))
        if not ok: continue
        _house(B, x, y, 1.8, 2.4, He, Ht - 0.15, ang, W, K + "roof")
        placed += 1
        # mechanical unit and duct next to it
        ux, uy = x + math.cos(ang) * 3.4, y + math.sin(ang) * 3.4
        if sc_site._pip(ux, uy, P):
            _house(B, ux, uy, 1.0, 0.7, He, He + 1.4, ang, K + "mech", K + "mech")
            for k in range(3):
                gx = ux + math.cos(ang) * (-0.6 + 0.6 * k); gy = uy + math.sin(ang) * (-0.6 + 0.6 * k)
                B.cyl(K + "mech", gx, gy, 0.25, He + 1.4, He + 1.5, seg=12)
    # roof drains / vent stacks
    for i in range(8):
        x = rnd.uniform(min(p[0] for p in P), max(p[0] for p in P)); y = rnd.uniform(min(p[1] for p in P), max(p[1] for p in P))
        if sc_site._pip(x, y, P) and all(sc_site._pip(x + dx, y + dy, P) for dx in (-0.5, 0.5) for dy in (-0.5, 0.5)):
            B.cyl(K + "mech", x, y, 0.08, He, He + 0.7, seg=10)
