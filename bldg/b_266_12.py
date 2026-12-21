"""266-12: Pound Hall, Harvard Law School (Benjamin Thompson Assoc., 1968), Mass Ave / Everett St north of the
Science Center (attributed from location/height). Late-modernist exposed board-formed concrete frame: square
columns and deep floor spandrels expressed on every face, red-brown brick infill panels, recessed bronze-anodised
paired windows with deep reveals, concrete sills and operable vents, a recessed ground-floor arcade with glazed
storefront and entrance, a heavy concrete roof fascia, flat membrane roof with brick-clad mechanical penthouse,
louvres, cooling units, vents and a safety rail."""
from sc_lib import *
import math
import sc_site

K = "b266_12_"
FG = 4.4          # ground (arcade) storey


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.22, 0.09, 0.06), rough=0.85)
    M[K + "conc"] = M.get("c_modern") or mat_concrete(K + "conc", (0.58, 0.56, 0.52))
    M[K + "frame"] = mat_paint(K + "frame", (0.11, 0.08, 0.055), rough=0.35, metallic=0.7)
    M[K + "mullion"] = mat_paint(K + "mullion", (0.11, 0.08, 0.055), rough=0.35, metallic=0.7)
    M[K + "door"] = mat_paint(K + "door", (0.12, 0.09, 0.06), rough=0.3, metallic=0.8)
    M[K + "mech"] = mat_paint(K + "mech", (0.55, 0.56, 0.55), rough=0.5, metallic=0.3, dirt=0.3)
    M[K + "rail"] = mat_paint(K + "rail", (0.3, 0.3, 0.3), rough=0.5, metallic=0.7)


def _win(B, F, a, b, zb, zt, W):
    d = 0.28; Fr = K + "frame"; C = K + "conc"
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(C, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.06
    B.fbox(Fr, F, a, b, -d, -d + 0.08, zb, zb + t); B.fbox(Fr, F, a, b, -d, -d + 0.08, zt - t, zt)
    B.fbox(Fr, F, a, a + t, -d, -d + 0.08, zb, zt); B.fbox(Fr, F, b - t, b, -d, -d + 0.08, zb, zt)
    c = (a + b) / 2
    B.fbox(K + "mullion", F, c - 0.03, c + 0.03, -d, -d + 0.07, zb, zt)
    zh = zb + (zt - zb) * 0.72
    B.fbox(K + "mullion", F, a, b, -d, -d + 0.07, zh - 0.03, zh + 0.03)
    B.fbox(C, F, a - 0.04, b + 0.04, -0.02, 0.06, zb - 0.07, zb)     # sill lip


def _wall(B, F, L, He, W, entr, nfl, fh):
    C = K + "conc"
    nb = max(1, int(round(L / 6.2))) if L >= 3.0 else 0
    # ---- ground arcade
    if nb:
        st = L / nb; ins = 1.6
        B.poly(C, [F.p(0, -ins, FG), F.p(L, -ins, FG), F.p(L, 0, FG), F.p(0, 0, FG)][::-1])   # soffit
        for i in range(nb + 1):
            s = i * st
            B.fbox(C, F, max(0, s - 0.35), min(L, s + 0.35), -0.7, 0.12, 0, FG)
        for i in range(nb):
            a, b = i * st + 0.35, (i + 1) * st - 0.35
            B.poly("c_glass", [F.p(a, -ins, 0.0), F.p(b, -ins, 0.0), F.p(b, -ins, FG), F.p(a, -ins, FG)])
            for z in (0.0, 2.9, FG - 0.12):
                B.fbox(K + "frame", F, a, b, -ins - 0.02, -ins + 0.1, z, z + 0.12)
            m = max(1, int((b - a) // 1.6))
            for k in range(1, m):
                s = a + (b - a) * k / m
                B.fbox(K + "mullion", F, s - 0.035, s + 0.035, -ins - 0.02, -ins + 0.12, 0, FG)
            if entr and i == nb // 2:
                c = (a + b) / 2
                B.fbox(K + "door", F, c - 1.0, c + 1.0, -ins + 0.0, -ins + 0.08, 0.0, 2.85)
                B.fbox("c_glass", F, c - 0.9, c - 0.05, -ins + 0.08, -ins + 0.1, 0.1, 2.75)
                B.fbox("c_glass", F, c + 0.05, c + 0.9, -ins + 0.08, -ins + 0.1, 0.1, 2.75)
                B.fbox(K + "rail", F, c - 0.14, c - 0.1, -ins + 0.1, -ins + 0.2, 0.9, 1.9)
                B.fbox(K + "rail", F, c + 0.1, c + 0.14, -ins + 0.1, -ins + 0.2, 0.9, 1.9)
        B.fbox("g_curb", F, 0, L, -ins, 0.3, 0.0, 0.12)
    else:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, FG), F.p(0, 0, FG)])
    # ---- upper storeys: concrete grid + brick infill + windows
    zr = FG + nfl * fh
    for f in range(nfl + 1):
        z0 = FG + f * fh
        B.fbox(C, F, -0.15 if True else 0, L + 0.15, 0.0, 0.22, z0 - 0.05, z0 + 0.55)          # spandrel beam
    if nb:
        st = L / nb
        for i in range(nb + 1):
            s = i * st
            B.fbox(C, F, max(-0.15, s - 0.3), min(L + 0.15, s + 0.3), 0.0, 0.3, FG, zr + 0.55)   # columns
    for f in range(nfl):
        z0 = FG + f * fh + 0.55; z1 = FG + (f + 1) * fh - 0.05
        if not nb:
            B.poly(W, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)]); continue
        st = L / nb
        zb, zt = z0 + 0.45, z1 - 0.25
        for i in range(nb):
            a0, b0 = i * st + 0.3, (i + 1) * st - 0.3
            B.poly(W, [F.p(a0, 0, z0), F.p(b0, 0, z0), F.p(b0, 0, zb), F.p(a0, 0, zb)])
            B.poly(W, [F.p(a0, 0, zt), F.p(b0, 0, zt), F.p(b0, 0, z1), F.p(a0, 0, z1)])
            ww = min(3.4, (b0 - a0) * 0.62); c = (a0 + b0) / 2; a, b = c - ww / 2, c + ww / 2
            B.poly(W, [F.p(a0, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(a0, 0, zt)])
            B.poly(W, [F.p(b, 0, zb), F.p(b0, 0, zb), F.p(b0, 0, zt), F.p(b, 0, zt)])
            _win(B, F, a, b, zb, zt, W)
    # parapet / fascia
    B.poly(C, [F.p(0, 0, zr + 0.55), F.p(L, 0, zr + 0.55), F.p(L, 0, He), F.p(0, 0, He)])
    B.fbox(C, F, -0.2, L + 0.2, 0.0, 0.35, zr + 0.55, He)
    B.fbox(C, F, -0.25, L + 0.25, -0.35, 0.4, He, He + 0.12)
    B.poly(C, [F.p(0, -0.35, He), F.p(L, -0.35, He), F.p(L, -0.35, He - 1.1), F.p(0, -0.35, He - 1.1)])


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"; n = len(P)
    nfl = max(1, int(round((He - FG - 1.6) / 3.35))); fh = (He - FG - 1.6) / nfl
    B.poly(K + "conc", [(p[0], p[1], 0.0) for p in P][::-1])
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    # entrance on the south face (towards the Science Center)
    mids = [((P[i][1] + P[(i + 1) % n][1]) / 2) for i in range(n)]
    ent = min((i for i in range(n) if lens[i] > 6), key=lambda i: mids[i])
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i == ent, nfl, fh)
    B.prism("c_roofflat", P, He - 1.1, He - 1.08, top=True)
    # penthouse
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    z0 = He - 1.1; ph = max(3.5, Ht - z0)
    B.box(W, cx - 6.5, cx + 4.0, cy - 4.5, cy + 4.5, z0, z0 + ph)
    B.box(K + "conc", cx - 6.7, cx + 4.2, cy - 4.7, cy + 4.7, z0 + ph, z0 + ph + 0.25)
    for k in range(4):
        x = cx - 5.8 + k * 2.4
        B.box(K + "mech", x, x + 1.8, cy - 4.55, cy - 4.5, z0 + 1.0, z0 + 2.6)
    B.box(K + "door", cx + 1.8, cx + 2.8, cy + 4.5, cy + 4.55, z0, z0 + 2.2)
    # cooling units, vents, rail
    for j in range(2):
        x = cx + 5.5 + j * 3.2
        B.box(K + "mech", x, x + 2.6, cy - 3.0, cy + 1.0, z0, z0 + 1.9)
        B.cyl(K + "mech", x + 1.3, cy - 1.0, 0.8, z0 + 1.9, z0 + 2.3, seg=20)
        B.box(K + "rail", x, x + 2.6, cy - 3.0, cy + 1.0, z0 + 2.3, z0 + 2.35)
    for k, (dx, dy) in enumerate([(-9, 7), (-4, 8), (6, 7), (-9, -7), (8, -8)]):
        x, y = cx + dx, cy + dy
        if sc_site._pip(x, y, P):
            B.cyl(K + "mech", x, y, 0.15, z0, z0 + 0.9, seg=10)
            B.cyl(K + "mech", x, y, 0.26, z0 + 0.9, z0 + 1.0, seg=10)
    for x0, x1, y0, y1 in [(cx - 7.5, cx + 13, cy - 5.5, cy - 5.45), (cx - 7.5, cx + 13, cy + 5.45, cy + 5.5)]:
        if sc_site._pip(x0, y0, P) and sc_site._pip(x1, y1, P):
            for x in [x0 + i * 2.0 for i in range(int((x1 - x0) / 2.0) + 1)]:
                B.box(K + "rail", x - 0.03, x + 0.03, y0, y1, z0, z0 + 1.07)
            B.box(K + "rail", x0, x1, y0 - 0.02, y1 + 0.02, z0 + 1.02, z0 + 1.07)
