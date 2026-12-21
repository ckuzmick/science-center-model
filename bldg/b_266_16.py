"""266-16: tall 1960s Harvard science-lab slab on the Oxford St science quarter, north-east of the Science Center
(narrow 20 x 71 m N-S block, stepped north end; plausibly the Gordon McKay / Engineering Sciences lab tower).
Modelled as a nine-storey concrete-framed lab: exposed precast concrete floor spandrels and projecting vertical
concrete fins, red-brick infill panels, paired aluminium-framed windows with hopper rails in deep reveals,
recessed glazed ground storey behind concrete columns with a canopied entrance, coped parapet, flat roof with a
large louvred mechanical penthouse, exhaust stacks, cooling units and a guard rail."""
from sc_lib import *
import math
import sc_site

K = "b266_16_"
FG = 4.4


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.25, 0.1, 0.06), rough=0.85)
    M[K + "conc"] = M.get("c_modern") or mat_concrete(K + "conc", (0.6, 0.59, 0.55))
    M[K + "frame"] = mat_paint(K + "frame", (0.62, 0.63, 0.64), rough=0.3, metallic=0.9)
    M[K + "mullion"] = mat_paint(K + "mullion", (0.6, 0.61, 0.62), rough=0.3, metallic=0.9)
    M[K + "door"] = mat_paint(K + "door", (0.12, 0.12, 0.13), rough=0.3, metallic=0.8)
    M[K + "mech"] = mat_paint(K + "mech", (0.58, 0.59, 0.57), rough=0.5, metallic=0.3, dirt=0.3)
    M[K + "louver"] = mat_paint(K + "louver", (0.35, 0.36, 0.36), rough=0.45, metallic=0.6)
    M[K + "rail"] = mat_paint(K + "rail", (0.3, 0.3, 0.3), rough=0.5, metallic=0.7)


def _win(B, F, a, b, zb, zt, W):
    d = 0.25; Fr = K + "frame"
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(K + "conc", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "conc", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.06
    B.fbox(Fr, F, a, b, -d, -d + 0.08, zb, zb + t); B.fbox(Fr, F, a, b, -d, -d + 0.08, zt - t, zt)
    B.fbox(Fr, F, a, a + t, -d, -d + 0.08, zb, zt); B.fbox(Fr, F, b - t, b, -d, -d + 0.08, zb, zt)
    zh = zb + (zt - zb) * 0.72
    B.fbox(K + "mullion", F, a, b, -d, -d + 0.07, zh - 0.03, zh + 0.03)
    c = (a + b) / 2
    B.fbox(K + "mullion", F, c - 0.03, c + 0.03, -d, -d + 0.07, zb, zt)
    B.fbox(K + "conc", F, a - 0.04, b + 0.04, -0.02, 0.06, zb - 0.07, zb)


def _wall(B, F, L, He, W, entr, nfl, fh):
    # ground storey: concrete columns + recessed glazing
    if L >= 3.0:
        n = max(1, int(round(L / 6.0))); st = L / n
        B.poly(K + "conc", [F.p(0, -1.5, FG - 0.4), F.p(L, -1.5, FG - 0.4), F.p(L, 0, FG - 0.4), F.p(0, 0, FG - 0.4)][::-1])
        for i in range(n + 1):
            s = i * st
            B.fbox(K + "conc", F, max(0, s - 0.3), min(L, s + 0.3), -1.5, 0.12, 0, FG - 0.4)
        for i in range(n):
            a, b = i * st + 0.3, (i + 1) * st - 0.3
            B.poly("c_glass", [F.p(a, -1.5, 0.1), F.p(b, -1.5, 0.1), F.p(b, -1.5, FG - 0.4), F.p(a, -1.5, FG - 0.4)])
            for z in (0.0, 2.75, FG - 0.5):
                B.fbox(K + "frame", F, a, b, -1.52, -1.42, z, z + 0.1)
            m = max(1, int((b - a) // 1.6))
            for k in range(1, m):
                s = a + (b - a) * k / m
                B.fbox(K + "mullion", F, s - 0.035, s + 0.035, -1.52, -1.4, 0, FG - 0.4)
            if entr and i == n // 2:
                c = (a + b) / 2
                B.fbox(K + "door", F, c - 1.0, c + 1.0, -1.48, -1.4, 0.0, 2.75)
                B.fbox("c_glass", F, c - 0.9, c - 0.05, -1.4, -1.38, 0.1, 2.65); B.fbox("c_glass", F, c + 0.05, c + 0.9, -1.4, -1.38, 0.1, 2.65)
                B.fbox(K + "rail", F, c - 0.14, c - 0.1, -1.38, -1.28, 0.9, 2.0); B.fbox(K + "rail", F, c + 0.1, c + 0.14, -1.38, -1.28, 0.9, 2.0)
                B.fbox(K + "conc", F, c - 3.0, c + 3.0, -0.2, 2.2, FG - 0.7, FG - 0.4)
                B.fbox(K + "frame", F, c - 3.0, c + 3.0, 2.15, 2.25, FG - 0.75, FG - 0.35)
                B.fbox("g_curb", F, c - 2.0, c + 2.0, -1.5, 0.8, 0.0, 0.15)
        B.fbox(K + "conc", F, -0.02, L + 0.02, 0.0, 0.15, FG - 0.4, FG + 0.2)
    else:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, FG), F.p(0, 0, FG)])
    B.fbox("g_curb", F, -0.02, L + 0.02, 0.0, 0.1, 0.0, 0.4)
    # upper storeys: bays separated by projecting concrete fins
    bay = 3.0; ww = 2.2
    nb = int(L // bay) if L >= 2.8 else 0
    m0 = (L - nb * bay) / 2
    zt0 = FG + 0.2; ztop = FG + nfl * fh
    for f in range(nfl):
        z0 = FG + f * fh; z1 = z0 + fh
        za = z0 + 0.2 if f == 0 else z0 + 0.35
        zb, zt = z0 + 1.05, z1 - 0.3
        if f: B.fbox(K + "conc", F, -0.02, L + 0.02, 0.0, 0.1, z0 - 0.1, z0 + 0.35)      # floor spandrel band
        if nb == 0:
            B.poly(W, [F.p(0, 0, za), F.p(L, 0, za), F.p(L, 0, z1 - 0.1), F.p(0, 0, z1 - 0.1)]); continue
        B.poly(W, [F.p(0, 0, za), F.p(L, 0, za), F.p(L, 0, zb), F.p(0, 0, zb)])
        B.poly(W, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, z1 - 0.1), F.p(0, 0, z1 - 0.1)])
        cur = 0.0
        for i in range(nb):
            a = m0 + i * bay + (bay - ww) / 2; b = a + ww
            B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _win(B, F, a, b, zb, zt, W); cur = b
        B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    for i in range(nb + 1):                                                            # vertical fins
        s = m0 + i * bay
        B.fbox(K + "conc", F, s - 0.15, s + 0.15, 0.0, 0.38, zt0, ztop + 0.3)
    B.fbox(K + "conc", F, -0.02, L + 0.02, 0.0, 0.12, ztop - 0.1, ztop + 0.3)
    B.poly(W, [F.p(0, 0, ztop + 0.3), F.p(L, 0, ztop + 0.3), F.p(L, 0, He), F.p(0, 0, He)])
    B.fbox(K + "conc", F, -0.08, L + 0.08, -0.32, 0.45, He, He + 0.2)                 # coping
    B.poly(W, [F.p(0, -0.3, He), F.p(L, -0.3, He), F.p(L, -0.3, He - 1.1), F.p(0, -0.3, He - 1.1)])


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"; n = len(P)
    nfl = 9; fh = (He - 1.1 - FG) / nfl
    B.poly(W, [(p[0], p[1], 0.0) for p in P][::-1])
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    longest = max(range(n), key=lambda i: lens[i])
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i == longest, nfl, fh)
    zr = He - 1.1
    B.prism("c_roofflat", P, zr, zr + 0.02, top=True)
    # mechanical penthouse centred on the long slab
    F, L = Frame.between(P[longest], P[(longest + 1) % n])
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    dn = (cx - F.o[0]) * F.n[0] + (cy - F.o[1]) * F.n[1]
    ds = (cx - F.o[0]) * F.t[0] + (cy - F.o[1]) * F.t[1]
    ph = max(3.5, Ht - zr)
    s0, s1 = ds - 14.0, ds + 14.0
    d0, d1 = dn - 6.0, dn + 6.0
    B.fbox(W, F, s0, s1, d0, d1, zr, zr + ph)
    B.fbox(K + "conc", F, s0 - 0.15, s1 + 0.15, d0 - 0.15, d1 + 0.15, zr + ph, zr + ph + 0.25)
    for side, dd in ((1, d1), (-1, d0)):
        for k in range(6):
            a = s0 + 1.5 + k * 4.4
            B.fbox(K + "louver", F, a, a + 2.8, dd - 0.02 if side > 0 else dd - 0.06, dd + 0.06 if side > 0 else dd + 0.02, zr + 0.8, zr + ph - 0.8)
            for j in range(10):
                z = zr + 0.95 + j * (ph - 1.9) / 10
                o = 0.08 * side
                B.fbox(K + "rail", F, a, a + 2.8, dd + min(0, o), dd + max(0, o), z, z + 0.04)
    B.fbox(K + "door", F, s1 - 0.05, s1, dn - 0.5, dn + 0.5, zr, zr + 2.2) if False else None
    # stacks, cooling units, rail
    for k in range(6):
        p = F.p(s0 - 3.0 - (k // 2) * 3.0, dn + (2.5 if k % 2 else -2.5), 0)
        if sc_site._pip(p[0], p[1], P):
            B.cyl(K + "mech", p[0], p[1], 0.35, zr, Ht + 2.5, seg=16)
            B.cyl(K + "mech", p[0], p[1], 0.45, Ht + 2.3, Ht + 2.5, seg=16)
    for k in range(2):
        a = s1 + 2.0 + k * 4.5
        B.fbox(K + "mech", F, a, a + 3.5, dn - 2.0, dn + 2.0, zr, zr + 2.0)
        B.fbox(K + "louver", F, a + 0.1, a + 3.4, dn - 1.9, dn + 1.9, zr + 2.0, zr + 2.1)
        for j in range(2):
            q = F.p(a + 0.9 + j * 1.7, dn, 0)
            B.cyl(K + "mech", q[0], q[1], 0.7, zr + 2.1, zr + 2.5, seg=20)
    for i in range(n):
        F2, L2 = Frame.between(P[i], P[(i + 1) % n])
        if L2 < 1.0: continue
        B.fbox(K + "rail", F2, 0.4, L2 - 0.4, -1.0, -0.95, He + 0.2, He + 1.2) if False else None
