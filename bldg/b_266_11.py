"""266-11: mid-century modernist 8-storey slab (Law School / Everett St area, NW of the Science Center) with a
rounded west stair/lounge drum. Dark-red brick spandrels between exposed precast concrete floor bands, punched
aluminium-framed windows in recessed reveals with concrete sills, recessed glazed ground-floor lobby behind
concrete piers, flat roof with coping parapet, brick mechanical penthouse, cooling unit, vents and rail."""
from sc_lib import *
import math
import sc_site

K = "b266_11_"
FG, FH = 4.2, 2.9


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.2, 0.08, 0.05), rough=0.85)
    M[K + "conc"] = M.get("c_modern") or mat_concrete(K + "conc", (0.55, 0.54, 0.5))
    M[K + "frame"] = mat_paint(K + "frame", (0.08, 0.085, 0.09), rough=0.35, metallic=0.6)
    M[K + "mullion"] = mat_paint(K + "mullion", (0.08, 0.085, 0.09), rough=0.35, metallic=0.6)
    M[K + "door"] = mat_paint(K + "door", (0.15, 0.15, 0.16), rough=0.3, metallic=0.8)
    M[K + "mech"] = mat_paint(K + "mech", (0.55, 0.56, 0.55), rough=0.5, metallic=0.3, dirt=0.3)
    M[K + "rail"] = mat_paint(K + "rail", (0.3, 0.3, 0.3), rough=0.5, metallic=0.7)


def _win(B, F, a, b, zb, zt, W):
    d = 0.22; Fr = K + "frame"
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(K + "conc", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "conc", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.05
    B.fbox(Fr, F, a, b, -d, -d + 0.07, zb, zb + t); B.fbox(Fr, F, a, b, -d, -d + 0.07, zt - t, zt)
    B.fbox(Fr, F, a, a + t, -d, -d + 0.07, zb, zt); B.fbox(Fr, F, b - t, b, -d, -d + 0.07, zb, zt)
    zh = zb + (zt - zb) * 0.3                                            # hopper vent rail
    B.fbox(K + "mullion", F, a, b, -d, -d + 0.06, zh - 0.025, zh + 0.025)
    c = (a + b) / 2
    if b - a > 1.4: B.fbox(K + "mullion", F, c - 0.025, c + 0.025, -d, -d + 0.06, zb, zt)
    B.fbox(K + "conc", F, a - 0.05, b + 0.05, -0.02, 0.07, zb - 0.08, zb)  # projecting sill


def _wall(B, F, L, He, W, entr):
    nfl = max(1, int(round((He - FG - 1.0) / FH)))
    fh = (He - FG - 1.0) / nfl
    # ground storey: concrete piers + recessed glazing
    if L >= 3.0:
        n = max(1, int(L // 4.0)); st = L / n
        B.poly(K + "conc", [F.p(0, -1.2, FG - 0.3), F.p(L, -1.2, FG - 0.3), F.p(L, 0, FG - 0.3), F.p(0, 0, FG - 0.3)][::-1])
        for i in range(n + 1):
            s = i * st
            B.fbox(K + "conc", F, max(0, s - 0.25), min(L, s + 0.25), -1.2, 0.05, 0, FG - 0.3)
        for i in range(n):
            a, b = i * st + 0.25, (i + 1) * st - 0.25
            B.poly("c_glass", [F.p(a, -1.2, 0.1), F.p(b, -1.2, 0.1), F.p(b, -1.2, FG - 0.3), F.p(a, -1.2, FG - 0.3)])
            B.fbox(K + "frame", F, a, b, -1.22, -1.12, 0, 0.12); B.fbox(K + "frame", F, a, b, -1.22, -1.12, 2.7, 2.78)
            B.fbox(K + "frame", F, a, b, -1.22, -1.12, FG - 0.4, FG - 0.3)
            m = max(1, int((b - a) // 1.5))
            for k in range(1, m):
                s = a + (b - a) * k / m
                B.fbox(K + "mullion", F, s - 0.03, s + 0.03, -1.22, -1.1, 0, FG - 0.3)
            if entr and i == n // 2:
                c = (a + b) / 2
                B.fbox(K + "door", F, c - 0.95, c + 0.95, -1.18, -1.1, 0.0, 2.7)
                B.fbox("c_glass", F, c - 0.85, c - 0.05, -1.1, -1.08, 0.1, 2.6); B.fbox("c_glass", F, c + 0.05, c + 0.85, -1.1, -1.08, 0.1, 2.6)
                B.fbox(K + "rail", F, c - 0.12, c - 0.08, -1.08, -0.98, 0.9, 1.9); B.fbox(K + "rail", F, c + 0.08, c + 0.12, -1.08, -0.98, 0.9, 1.9)
                B.fbox(K + "conc", F, c - 2.0, c + 2.0, -0.2, 1.6, FG - 0.6, FG - 0.3)     # canopy
                B.fbox("g_curb", F, c - 1.6, c + 1.6, -1.2, 0.6, 0.0, 0.15)
        B.fbox(K + "conc", F, 0, L, 0.0, 0.1, FG - 0.3, FG + 0.1)
    else:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, FG), F.p(0, 0, FG)])
    B.fbox("g_curb", F, -0.02, L + 0.02, 0.0, 0.08, 0.0, 0.35)
    # upper storeys
    bay = 2.4; ww = 1.6
    nb = int(L // bay) if L >= 2.2 else 0
    for f in range(nfl):
        z0 = FG + f * fh; z1 = z0 + fh
        zb, zt = z0 + 0.95, z1 - 0.35
        B.fbox(K + "conc", F, -0.02, L + 0.02, 0.0, 0.06, z0 - 0.1 if f else z0, z0 + 0.25)   # slab band
        za = z0 + 0.25
        if nb == 0:
            B.poly(W, [F.p(0, 0, za), F.p(L, 0, za), F.p(L, 0, z1), F.p(0, 0, z1)]); continue
        m0 = (L - nb * bay) / 2
        B.poly(W, [F.p(0, 0, za), F.p(L, 0, za), F.p(L, 0, zb), F.p(0, 0, zb)])
        B.poly(W, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, z1), F.p(0, 0, z1)])
        cur = 0.0
        for i in range(nb):
            a = m0 + i * bay + (bay - ww) / 2; b = a + ww
            B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _win(B, F, a, b, zb, zt, W); cur = b
        B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    z = FG + nfl * fh
    B.fbox(K + "conc", F, -0.02, L + 0.02, 0.0, 0.06, z - 0.1, z + 0.25)
    B.poly(W, [F.p(0, 0, z + 0.25), F.p(L, 0, z + 0.25), F.p(L, 0, He), F.p(0, 0, He)])     # parapet
    B.fbox(K + "conc", F, -0.06, L + 0.06, -0.3, 0.08, He, He + 0.15)                       # coping
    B.poly(W, [F.p(0, -0.3, He), F.p(L, -0.3, He), F.p(L, -0.3, He - 1.0), F.p(0, -0.3, He - 1.0)])


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"; n = len(P)
    B.poly(W, [(p[0], p[1], 0.0) for p in P][::-1])
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    longest = max(range(n), key=lambda i: lens[i])
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i == longest)
    B.prism("c_roofflat", P, He - 1.0, He - 0.98, top=True)
    # penthouse on the long slab part (east), oriented along the longest edge
    F, L = Frame.between(P[longest], P[(longest + 1) % n])
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    dn = (cx - F.o[0]) * F.n[0] + (cy - F.o[1]) * F.n[1]                 # signed (negative = inward)
    ds = (cx - F.o[0]) * F.t[0] + (cy - F.o[1]) * F.t[1]
    hd = abs(dn)
    ph = max(3.0, Ht - He)
    s0, s1 = ds - 7.0, ds + 7.0
    d0, d1 = dn - min(4.0, hd * 0.5), dn + min(4.0, hd * 0.5)
    B.fbox(W, F, s0, s1, d0, d1, He - 1.0, He - 1.0 + ph)
    B.fbox(K + "conc", F, s0 - 0.1, s1 + 0.1, d0 - 0.1, d1 + 0.1, He - 1.0 + ph, He - 0.85 + ph)
    for k in range(4):
        s = s0 + 1.5 + k * 3.2
        B.fbox(K + "mech", F, s, s + 1.6, d1, d1 + 0.05, He + 0.2, He + 1.6)              # louvres
    B.fbox(K + "door", F, s1 - 2.0, s1 - 1.1, d0 - 0.05, d0, He - 1.0, He + 1.2)
    # cooling unit + vents
    B.fbox(K + "mech", F, s1 + 1.5, s1 + 5.0, dn - 1.4, dn + 1.4, He - 1.0, He + 1.0)
    B.fbox(K + "rail", F, s1 + 1.6, s1 + 4.9, dn - 1.3, dn + 1.3, He + 1.0, He + 1.05)
    for j in range(2):
        p = F.p(s1 + 2.4 + j * 1.7, 0, 0); q = F.p(s1 + 2.4 + j * 1.7, dn, 0)
        B.cyl(K + "mech", q[0], q[1], 0.6, He + 1.0, He + 1.3, seg=16)
    for k in range(5):
        p = F.p(s0 - 2.0 - k * 2.5, dn + (1.5 if k % 2 else -1.5), 0)
        if sc_site._pip(p[0], p[1], P):
            B.cyl(K + "mech", p[0], p[1], 0.15, He - 1.0, He - 0.2, seg=10)
            B.cyl(K + "mech", p[0], p[1], 0.25, He - 0.2, He - 0.1, seg=10)
