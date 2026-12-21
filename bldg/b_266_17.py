"""266-17: Littauer Center (1938, Harvard economics / former Kennedy School), north of the Yard across Cambridge St,
north-west of the Science Center. Long, set-back Georgian-revival block in red brick on a rusticated limestone
ground storey: limestone belt course, tall 12-over-12 sash in deep reveals with stone sills, flat-arch lintels
and keystones, a giant-order limestone Ionic portico with pediment on the long front, a modillioned limestone
cornice with a balustraded parapet, and a flat roof with a brick mechanical penthouse and skylight."""
from sc_lib import *
import math
import sc_site

K = "b266_17_"
Z1 = 4.3        # top of rusticated limestone base
ZB = 4.6        # top of belt course
ZC = 11.4       # bottom of cornice
DR = 0.32       # window reveal depth


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.32, 0.12, 0.07), rough=0.85)
    M[K + "lime"] = M.get("c_lime") or mat_concrete(K + "lime", (0.72, 0.69, 0.62))
    M[K + "sash"] = mat_paint(K + "sash", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "door"] = M.get("c_door") or mat_paint(K + "door", (0.08, 0.1, 0.08), rough=0.3)
    M[K + "baluster"] = M.get("c_lime") or mat_concrete(K + K + "bal", (0.72, 0.69, 0.62))
    M[K + "modillion"] = M.get("c_lime") or mat_concrete(K + "mod", (0.72, 0.69, 0.62))
    M[K + "metal"] = mat_paint(K + "metal", (0.12, 0.12, 0.12), rough=0.4, metallic=0.8)
    M[K + "copper"] = M.get("c_copper") or mat_paint(K + "copper", (0.3, 0.5, 0.42), rough=0.5)


def _sash(B, F, a, b, zb, zt, nx, ny):
    S = K + "sash"; Mu = K + "muntin"; d = -DR; t = 0.07
    B.poly("c_glass", [F.p(a, d, zb), F.p(b, d, zb), F.p(b, d, zt), F.p(a, d, zt)])
    B.fbox(S, F, a, b, d, d + 0.09, zb, zb + t); B.fbox(S, F, a, b, d, d + 0.09, zt - t, zt)
    B.fbox(S, F, a, a + t, d, d + 0.09, zb, zt); B.fbox(S, F, b - t, b, d, d + 0.09, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, d, d + 0.11, zm - 0.04, zm + 0.04)                     # meeting rail
    for half in ((zb + t, zm - 0.04), (zm + 0.04, zt - t)):
        h0, h1 = half
        for i in range(1, nx):
            s = a + (b - a) * i / nx
            B.fbox(Mu, F, s - 0.015, s + 0.015, d, d + 0.05, h0, h1)
        for j in range(1, ny):
            z = h0 + (h1 - h0) * j / ny
            B.fbox(Mu, F, a, b, d, d + 0.05, z - 0.015, z + 0.015)


def _row(B, F, L, z0, z1, wins, W, zb, zt, stone_base=False):
    """wall strip z0..z1 with openings (a,b) between zb..zt, reveals lined in W."""
    cur = 0.0
    B.poly(W, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, zb), F.p(0, 0, zb)])
    B.poly(W, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, z1), F.p(0, 0, z1)])
    for a, b in wins:
        B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
        for s_, sg in ((a, 1), (b, -1)):
            q = [F.p(s_, 0, zb), F.p(s_, -DR, zb), F.p(s_, -DR, zt), F.p(s_, 0, zt)]
            B.poly(W, q if sg > 0 else q[::-1])
        B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -DR, zt), F.p(a, -DR, zt)])
        B.poly(K + "lime", [F.p(a, 0, zb), F.p(a, -DR, zb), F.p(b, -DR, zb), F.p(b, 0, zb)])
        cur = b
    B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])


def _wall(B, F, L, He, front):
    W = K + "brick"; S = K + "lime"
    bay = 3.4; ww = 1.45
    nb = int(L // bay) if L >= 3.0 else 0
    m0 = (L - nb * bay) / 2
    wins = [(m0 + i * bay + (bay - ww) / 2, m0 + i * bay + (bay + ww) / 2) for i in range(nb)]
    por = None
    if front and nb >= 7:
        c = L / 2; por = (c - 8.6, c + 8.6)
    # rusticated limestone ground storey
    gw = [(a, b) for a, b in wins if not (por and por[0] - 0.5 < (a + b) / 2 < por[1] + 0.5)]
    if nb:
        _row(B, F, L, 0.0, Z1, gw, S, 1.0, 3.3)
        for a, b in gw:
            _sash(B, F, a, b, 1.0, 3.3, 3, 3)
            B.fbox(S, F, a - 0.1, b + 0.1, -0.02, 0.1, 0.88, 1.0)
            # voussoir flat arch + keystone
            B.fbox(S, F, a - 0.25, b + 0.25, 0.0, 0.05, 3.3, 3.75)
            c = (a + b) / 2; B.fbox(S, F, c - 0.16, c + 0.16, 0.0, 0.1, 3.25, 3.85)
    else:
        B.poly(S, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, Z1), F.p(0, 0, Z1)])
    for z in (0.6, 1.5, 2.4, 3.3):                                                  # rustication joints (proud courses)
        B.fbox(S, F, 0, L, 0.0, 0.035, z - 0.42, z - 0.04) if L > 0.5 else None
    B.fbox(S, F, -0.03, L + 0.03, 0.0, 0.12, 0.0, 0.55)                             # water table
    B.fbox(S, F, -0.06, L + 0.06, 0.0, 0.18, Z1, ZB)                                # belt course
    # brick upper storeys
    up = [(a, b) for a, b in wins if not (por and por[0] < (a + b) / 2 < por[1])]
    for zb, zt, ny in ((ZB + 0.75, ZB + 3.55, 3), (ZB + 4.3, ZB + 6.35, 2)):
        pass
    z0 = ZB
    _row(B, F, L, z0, ZB + 3.95, up if nb else [], W, ZB + 0.75, ZB + 3.55)
    _row(B, F, L, ZB + 3.95, ZC, up if nb else [], W, ZB + 4.45, ZB + 6.35)
    for a, b in (up if nb else []):
        for zb, zt, ny, lin in ((ZB + 0.75, ZB + 3.55, 3, True), (ZB + 4.45, ZB + 6.35, 2, False)):
            _sash(B, F, a, b, zb, zt, 3, ny)
            B.fbox(S, F, a - 0.12, b + 0.12, -0.03, 0.09, zb - 0.12, zb)           # sill
            if lin:
                B.fbox(S, F, a - 0.3, b + 0.3, 0.0, 0.06, zt, zt + 0.45)          # flat-arch lintel
                c = (a + b) / 2; B.fbox(S, F, c - 0.15, c + 0.15, 0.0, 0.1, zt - 0.05, zt + 0.52)
            else:
                B.fbox(S, F, a - 0.08, b + 0.08, 0.0, 0.05, zt, zt + 0.22)
    # quoins at ends
    for s in (0.0, L - 0.55):
        if L < 2: break
        for k in range(int((ZC - ZB) / 0.6)):
            z = ZB + k * 0.6; w = 0.55 if k % 2 == 0 else 0.38
            ss = s if s == 0.0 else L - w
            B.fbox(S, F, max(0, ss), min(L, ss + w), 0.0, 0.03, z + 0.02, z + 0.56)
    # cornice: architrave, frieze, modillions, corona, cymatium
    B.fbox(S, F, -0.04, L + 0.04, 0.0, 0.1, ZC, ZC + 0.3)
    B.fbox(S, F, -0.04, L + 0.04, 0.0, 0.06, ZC + 0.3, ZC + 0.7)
    B.fbox(S, F, -0.1, L + 0.1, 0.0, 0.2, ZC + 0.7, ZC + 0.82)
    n_m = int(L / 0.55)
    for i in range(n_m):
        s = (i + 0.5) * L / n_m
        B.fbox(K + "modillion", F, s - 0.07, s + 0.07, 0.2, 0.62, ZC + 0.82, ZC + 0.97)
    B.fbox(S, F, -0.5, L + 0.5, 0.0, 0.7, ZC + 0.97, He - 0.12)
    B.fbox(S, F, -0.55, L + 0.55, 0.0, 0.76, He - 0.12, He)
    # balustraded parapet
    B.fbox(S, F, -0.05, L + 0.05, -0.3, 0.05, He, He + 0.18)
    B.fbox(S, F, -0.1, L + 0.1, -0.35, 0.1, He + 0.95, He + 1.12)
    if L > 1.2:
        np_ = max(1, int(L / 3.4))
        for i in range(np_ + 1):
            s = min(max(0.25, i * L / np_), L - 0.25)
            B.fbox(S, F, s - 0.25, s + 0.25, -0.33, 0.07, He + 0.18, He + 0.95)
        nbal = int(L / 0.3)
        for i in range(nbal):
            s = (i + 0.5) * L / nbal
            p = F.p(s, -0.13, 0)
            B.cyl(K + "baluster", p[0], p[1], 0.07, He + 0.18, He + 0.95, seg=8, r_top=0.05)
    if por:
        _portico(B, F, por[0], por[1], He)


def _portico(B, F, a, b, He):
    S = K + "lime"; D = 3.2
    B.fbox(S, F, a - 0.4, b + 0.4, 0.0, D + 0.6, 0.0, 0.45)                         # stylobate
    for k in range(3):
        B.fbox(S, F, a + 1.2, b - 1.2, D + 0.6 + k * 0.32, D + 0.92 + k * 0.32, 0.0, 0.45 - (k + 1) * 0.15)
    n = 6
    for i in range(n):
        s = a + 0.6 + (b - a - 1.2) * i / (n - 1)
        p = F.p(s, D, 0)
        B.box(S, p[0] - 0.55, p[0] + 0.55, p[1] - 0.55, p[1] + 0.55, 0.45, 0.85)   # plinth
        B.cyl(S, p[0], p[1], 0.42, 0.85, ZC - 0.45, seg=24, r_top=0.36)
        B.box(S, p[0] - 0.55, p[0] + 0.55, p[1] - 0.55, p[1] + 0.55, ZC - 0.45, ZC - 0.1)  # Ionic capital block
        for sg in (-1, 1):                                                          # volutes
            q = F.p(s + sg * 0.5, D, 0)
            B.cyl(K + "modillion", q[0], q[1], 0.16, ZC - 0.42, ZC - 0.12, seg=12)
        # pilaster on wall behind
        B.fbox(S, F, s - 0.35, s + 0.35, 0.0, 0.15, ZB, ZC)
    # entablature over columns
    B.fbox(S, F, a, b, 0.0, D + 0.55, ZC - 0.1, ZC + 0.82)
    B.fbox(S, F, a - 0.3, b + 0.3, 0.0, D + 0.95, ZC + 0.82, He)
    # pediment (triangular, faces outward)
    c = (a + b) / 2; h = 2.6; d = D + 0.9
    B.poly(S, [F.p(a, d, He), F.p(b, d, He), F.p(c, d, He + h)])
    B.poly(S, [F.p(a, 0, He), F.p(c, 0, He + h), F.p(b, 0, He)])
    for s0, s1 in ((a - 0.3, c), (c, b + 0.3)):
        z0 = He + (0 if s0 < c else h); z1 = He + (h if s0 < c else 0)
        B.poly("c_slate", [F.p(s0, d + 0.25, z0), F.p(s1, d + 0.25, z1), F.p(s1, -0.5, z1), F.p(s0, -0.5, z0)][::1] if s0 < c
               else [F.p(s0, d + 0.25, z0), F.p(s1, d + 0.25, z1), F.p(s1, -0.5, z1), F.p(s0, -0.5, z0)])
        B.beam(S, F.p(s0, d + 0.25, z0 + 0.05), F.p(s1, d + 0.25, z1 + 0.05), 0.3, 0.25)
    # entrance doors in the base behind the portico
    for s in (c - 3.4, c, c + 3.4):
        B.fbox(S, F, s - 1.2, s + 1.2, 0.0, 0.2, 0.45, 3.9)
        B.fbox(K + "door", F, s - 0.9, s + 0.9, 0.18, 0.24, 0.45, 3.1)
        B.fbox("c_glass", F, s - 0.9, s + 0.9, 0.18, 0.25, 3.15, 3.7)
        for k in range(1, 4):
            B.fbox(K + "muntin", F, s - 0.9 + 0.45 * k - 0.02, s - 0.9 + 0.45 * k + 0.02, 0.24, 0.27, 3.15, 3.7)
        B.fbox(K + "metal", F, s - 0.03, s + 0.03, 0.24, 0.3, 0.45, 3.1)
        B.fbox(S, F, s - 1.3, s + 1.3, 0.0, 0.35, 3.9, 4.1)
    # lanterns
    for s in (a + 0.2, b - 0.2):
        p = F.p(s, D + 0.6, 0)
        B.cyl(K + "metal", p[0], p[1], 0.03, 0.45, 2.2, seg=8)
        B.cyl(K + "metal", p[0], p[1], 0.2, 2.2, 2.8, seg=8, r_top=0.28)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    # front = longest edge whose outward normal faces south (towards the Yard)
    def south(i):
        F, L = Frame.between(P[i], P[(i + 1) % n]); return F.n[1] < -0.3
    cand = [i for i in range(n) if south(i)] or list(range(n))
    front = max(range(n), key=lambda i: lens[i])
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, i == front)
    B.prism("c_roofflat", P, He - 0.02, He, top=True)
    # brick penthouse + skylight near the centroid
    F, L = Frame.between(P[front], P[(front + 1) % n])
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    dn = (cx - F.o[0]) * F.n[0] + (cy - F.o[1]) * F.n[1]
    ds = (cx - F.o[0]) * F.t[0] + (cy - F.o[1]) * F.t[1]
    ph = max(3.0, Ht - He - 0.3)
    B.fbox(K + "brick", F, ds - 6, ds + 6, dn - 3.5, dn + 3.5, He, He + ph)
    B.fbox(K + "lime", F, ds - 6.15, ds + 6.15, dn - 3.65, dn + 3.65, He + ph, He + ph + 0.3)
    for k in range(4):
        a = ds - 5 + k * 2.6
        B.fbox(K + "metal", F, a, a + 1.6, dn + 3.5, dn + 3.56, He + 0.8, He + ph - 0.6)
    B.fbox(K + "copper", F, ds + 8, ds + 14, dn - 2, dn + 2, He, He + 0.6)
    q = [F.p(ds + 8.2, dn - 1.8, He + 0.6), F.p(ds + 13.8, dn - 1.8, He + 0.6), F.p(ds + 13.8, dn, He + 1.6), F.p(ds + 8.2, dn, He + 1.6)]
    B.poly("c_glass", q)
    q = [F.p(ds + 13.8, dn + 1.8, He + 0.6), F.p(ds + 8.2, dn + 1.8, He + 0.6), F.p(ds + 8.2, dn, He + 1.6), F.p(ds + 13.8, dn, He + 1.6)]
    B.poly("c_glass", q)
    for s in (ds - 12, ds - 16):
        p = F.p(s, dn, 0)
        if sc_site._pip(p[0], p[1], P):
            B.box(K + "metal", p[0] - 1.2, p[0] + 1.2, p[1] - 0.8, p[1] + 0.8, He, He + 1.5)
