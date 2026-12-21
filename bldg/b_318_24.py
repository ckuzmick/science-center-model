"""318-24: Harry Elkins Widener Memorial Library, Harvard Yard (Horace Trumbauer / Julian Abele, 1913-15).
Massive hollow-rectangle block around two long light courts with a central range between them.  High rusticated
limestone basement, red Harvard-brick main storeys with limestone window architraves (cornice-capped on the main
floor), full limestone entablature with modillion cornice and a plain attic, low copper hip roofs behind.
North front on Tercentenary Theatre: a colonnade of twelve fluted Corinthian columns on a podium reached by a
monumental full-width flight of granite steps; projecting corner pavilions, the E/W ones each carrying four engaged
Corinthian columns (28 columns in all)."""
from sc_lib import *
import sc_site, math, random

T = "b318_24_"
BR = T + "brick"
LI = T + "lime"            # rusticated / ashlar limestone (jointed)
LS = T + "stone"           # smooth limestone (columns, trim, entablature)
GR = T + "granite"
CU = T + "copper"
SA = T + "sash"
MU = T + "muntin"
DR = T + "door"
IN = T + "interior"
RL = T + "rail"
MOD = T + "modillion"
DEN = T + "dentil"
BRK = T + "bracket"
DECK = T + "deck"

ANG = math.radians(-28.56)          # building axes vs model axes (from the GIS footprint)
ZW, ZB, ZBE = 0.45, 3.6, 4.0        # water table, basement top (podium / belt), belt top
ZM0, ZM1 = 4.9, 10.2                # main-floor windows
ZU0, ZU1 = 11.5, 14.2               # upper windows
ZE = 15.0                           # entablature bottom (column tops)
ZA0, ZA1 = 17.13, 18.35             # attic
ZD = 17.9                           # roof deck


def materials(M):
    M[BR] = sc_site.mat_var("b318_24_brick", "red_brick_03", 0.945,
                            [(0.38, 0.13, 0.07), (0.34, 0.115, 0.06), (0.41, 0.15, 0.085), (0.31, 0.11, 0.065), (0.36, 0.14, 0.09)],
                            sat=1.0, vjit=0.14, nstrength=1.3, streak=0.25, ground=0.6, ao=0.45, ao_dist=0.5, mottle=0.14, soot=0.15,
                            shift=(0.4, 6 / 14))
    M[LI] = mat_pbr("b318_24_lime", "white_plaster_02", 1.5, (0.60, 0.56, 0.48), sat=0.5, joint_u=1.45, joint_v=0.5,
                    joint_w=0.018, streak=0.35, ao=0.5, ao_dist=0.3, mottle=0.14)
    M[LS] = mat_pbr("b318_24_stone", "white_plaster_02", 1.5, (0.63, 0.59, 0.50), sat=0.5, streak=0.3, ao=0.55,
                    ao_dist=0.25, mottle=0.12)
    M[GR] = mat_pbr("b318_24_granite", "concrete_floor_worn_001", 2.0, (0.40, 0.39, 0.37), sat=0.3, mottle=0.15)
    M[CU] = mat_paint("b318_24_copper", (0.075, 0.15, 0.115), rough=0.7, dirt=0.35)
    M[DECK] = mat_pbr("b318_24_deck", "concrete_floor_worn_001", 3.0, (0.30, 0.30, 0.29), sat=0.2, mottle=0.2)
    M[SA] = mat_paint("b318_24_sash", (0.035, 0.045, 0.04), rough=0.4)
    M[MU] = mat_paint("b318_24_muntin", (0.035, 0.045, 0.04), rough=0.4)
    M[DR] = mat_paint("b318_24_door", (0.10, 0.07, 0.04), rough=0.35, metallic=0.7)
    M[IN] = mat_flat("b318_24_interior", (0.03, 0.028, 0.025))
    M[RL] = mat_paint("b318_24_rail", (0.03, 0.03, 0.03), rough=0.45, metallic=0.6)
    M[MOD] = mat_pbr("b318_24_modillion", "white_plaster_02", 1.5, (0.60, 0.56, 0.48), sat=0.5, ao=0.5, ao_dist=0.2)
    M[DEN] = mat_pbr("b318_24_dentil", "white_plaster_02", 1.5, (0.60, 0.56, 0.48), sat=0.5, ao=0.5, ao_dist=0.2)
    M[BRK] = mat_pbr("b318_24_bracket", "white_plaster_02", 1.5, (0.60, 0.56, 0.48), sat=0.5, ao=0.5, ao_dist=0.2)


# ------------------------------------------------------------------ local frame
class LF:
    def __init__(self, r):
        P = r["p"]; self.cx = sum(p[0] for p in P) / len(P); self.cy = sum(p[1] for p in P) / len(P)
        self.c, self.s = math.cos(ANG), math.sin(ANG)

    def w(self, u, v):
        return (self.cx + u * self.c - v * self.s, self.cy + u * self.s + v * self.c)

    def w3(self, u, v, z):
        x, y = self.w(u, v); return (x, y, z)

    def frame(self, u0, v0, u1, v1):
        return Frame.between(self.w(u0, v0), self.w(u1, v1))

    def box(self, B, m, u0, u1, v0, v1, z0, z1):
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        c = [self.w3(u0, v0, z0), self.w3(u1, v0, z0), self.w3(u1, v1, z0), self.w3(u0, v1, z0),
             self.w3(u0, v0, z1), self.w3(u1, v0, z1), self.w3(u1, v1, z1), self.w3(u0, v1, z1)]
        B.hexa(m, c)


# ------------------------------------------------------------------ outlines (u = building east, v = building north)
ROOF = [(-36.5, -40.2), (-28.28, -40.2), (-28.28, -42.6), (19.27, -42.6), (19.27, -40.2), (27.75, -40.2),
        (27.75, -25.5), (25.85, -25.5), (25.85, 19.5), (27.75, 19.5), (27.75, 36.3), (16.85, 36.3),
        (16.85, 38.24), (-25.2, 38.24), (-25.2, 36.3), (-36.5, 36.3), (-36.5, 19.5), (-34.55, 19.5),
        (-34.55, -25.5), (-36.5, -25.5)]
VW = 35.0          # colonnade back wall
WALL = [(u, VW if abs(v - 38.24) < 1e-3 else v) for (u, v) in ROOF]
COL_V = 37.45
COL_D = 1.12
COL_U = [-24.3 + i * (40.2 / 11) for i in range(12)]


def wband(B, m, F, L, z0, z1, holes, za=None, zb=None, d=0.0):
    """Wall plane z0..z1 with rectangular holes (a, b) spanning za..zb."""
    if not holes:
        sc_site.wq(B, m, F, 0, L, z0, z1, d); return
    sc_site.wq(B, m, F, 0, L, z0, za, d); sc_site.wq(B, m, F, 0, L, zb, z1, d)
    cur = 0.0
    for a, b in sorted(holes):
        sc_site.wq(B, m, F, cur, a, za, zb, d); cur = b
    sc_site.wq(B, m, F, cur, L, za, zb, d)


def reveal(B, F, a, b, za, zb, dep, m, sill_m=None):
    for s_, sg in ((a, 1), (b, -1)):
        if sg > 0: B.poly(m, [F.p(s_, 0, za), F.p(s_, -dep, za), F.p(s_, -dep, zb), F.p(s_, 0, zb)])
        else: B.poly(m, [F.p(s_, -dep, za), F.p(s_, 0, za), F.p(s_, 0, zb), F.p(s_, -dep, zb)])
    B.poly(m, [F.p(a, 0, zb), F.p(b, 0, zb), F.p(b, -dep, zb), F.p(a, -dep, zb)])
    B.poly(sill_m or m, [F.p(a, -dep, za), F.p(b, -dep, za), F.p(b, 0, za), F.p(a, 0, za)])
    sc_site.wq(B, IN, F, a, b, za, zb, -dep - 0.7)


def window(B, F, a, b, za, zb, rnd, head=None, sur=0.24, dep=0.38, lites=(2, 3), transom=False):
    reveal(B, F, a, b, za, zb, dep, LS)
    r = rnd.random(); d = -dep + 0.1
    if transom:                                       # fixed transom light over a double-hung window
        zt = zb - (zb - za) * 0.24
        sc_site.sash(B, F, a, b, zt, zb, d, lites[0], 1, r, 0, 1, 0.76, 1, SA, MU, w=0.07)
        sc_site.hbar(B, SA, F, a, b, zt, d + 0.01, w=0.09, dep=0.06)
        zt0 = zt - 0.04
    else:
        zt0 = zb
    zm = (za + zt0) / 2
    sc_site.sash(B, F, a, b, za, zm + 0.03, d - 0.05, lites[0], lites[1], r, 0, 1, 0, 0.5, SA, MU, w=0.065, wb=0.09)
    sc_site.sash(B, F, a, b, zm - 0.03, zt0, d, lites[0], lites[1], r, 0, 1, 0.5, 0.76 if transom else 1, SA, MU, w=0.065)
    # limestone architrave surround (stepped: outer fascia + inner bead)
    B.fbox(LS, F, a - sur, a, 0, 0.07, za, zb + sur); B.fbox(LS, F, b, b + sur, 0, 0.07, za, zb + sur)
    B.fbox(LS, F, a - sur, b + sur, 0, 0.07, zb, zb + sur)
    B.fbox(LS, F, a - 0.05, a, 0.07, 0.11, za, zb + 0.05); B.fbox(LS, F, b, b + 0.05, 0.07, 0.11, za, zb + 0.05)
    B.fbox(LS, F, a - 0.05, b + 0.05, 0.07, 0.11, zb, zb + 0.05)
    B.fbox(LS, F, a - sur - 0.1, b + sur + 0.1, -0.02, 0.16, za - 0.16, za)            # sill
    B.fbox(LS, F, a - sur + 0.02, a - 0.02, 0, 0.05, za - 0.45, za - 0.16)              # sill blocks
    B.fbox(LS, F, b + 0.02, b + sur - 0.02, 0, 0.05, za - 0.45, za - 0.16)
    if head == "cornice":
        zh = zb + sur
        B.fbox(LS, F, a - sur, b + sur, 0, 0.06, zh, zh + 0.38)                          # frieze
        B.fbox(LS, F, a - sur - 0.06, b + sur + 0.06, 0, 0.14, zh + 0.38, zh + 0.46)    # bed mould
        B.fbox(LS, F, a - sur - 0.2, b + sur + 0.2, 0, 0.32, zh + 0.46, zh + 0.62)      # corona
        B.fbox(LS, F, a - sur - 0.24, b + sur + 0.24, -0.02, 0.36, zh + 0.62, zh + 0.68)
        for s_ in (a - sur, b + sur - 0.16):                                            # consoles
            B.hexa(BRK, [F.p(s_, 0, zh - 0.55), F.p(s_ + 0.16, 0, zh - 0.55), F.p(s_ + 0.16, 0.12, zh - 0.55), F.p(s_, 0.12, zh - 0.55),
                         F.p(s_, 0, zh + 0.46), F.p(s_ + 0.16, 0, zh + 0.46), F.p(s_ + 0.16, 0.3, zh + 0.46), F.p(s_, 0.3, zh + 0.46)])
    elif head == "key":
        c = (a + b) / 2
        B.hexa(LS, [F.p(c - 0.14, 0, zb - 0.05), F.p(c + 0.14, 0, zb - 0.05), F.p(c + 0.14, 0.13, zb - 0.05), F.p(c - 0.14, 0.13, zb - 0.05),
                    F.p(c - 0.19, 0, zb + sur + 0.06), F.p(c + 0.19, 0, zb + sur + 0.06), F.p(c + 0.19, 0.13, zb + sur + 0.06), F.p(c - 0.19, 0.13, zb + sur + 0.06)])


def base_window(B, F, a, b, za, zb, rnd):
    reveal(B, F, a, b, za, zb, 0.5, LI, LS)
    sc_site.sash(B, F, a, b, za, zb, -0.4, 2, 2, rnd.random(), 0, 1, 0, 1, SA, MU, w=0.06)
    n = 5
    for i in range(1, n):                                                               # iron grille
        s_ = a + (b - a) * i / n
        B.fbox(RL, F, s_ - 0.016, s_ + 0.016, -0.2, -0.17, za, zb)
    B.fbox(RL, F, a, b, -0.2, -0.17, za + (zb - za) * 0.5 - 0.02, za + (zb - za) * 0.5 + 0.02)
    B.fbox(LS, F, a - 0.08, b + 0.08, 0, 0.1, za - 0.14, za)


def door(B, F, a, b, za, zb, rnd):
    reveal(B, F, a, b, za, zb, 0.7, LS)
    zt = za + (zb - za) * 0.66
    sc_site.wq(B, DR, F, a, b, za, zt, -0.62)                                           # bronze double doors
    m = (a + b) / 2
    for s0, s1 in ((a, m), (m, b)):
        for z0, z1 in ((za + 0.25, za + 1.6), (za + 1.8, zt - 0.2)):
            sc_site.ring(B, DR, F, s0 + 0.15, s1 - 0.15, z0, z1, 0.06, -0.57, -0.62)
    B.fbox(DR, F, m - 0.03, m + 0.03, -0.62, -0.56, za, zt)
    B.fbox(DR, F, a, b, -0.66, -0.52, zt, zt + 0.22)                                    # transom bar
    sc_site.sash(B, F, a, b, zt + 0.22, zb, -0.55, 3, 2, rnd.random(), 0, 1, 0, 1, DR, DR, w=0.07)
    sur = 0.38
    B.fbox(LS, F, a - sur, a, 0, 0.1, za, zb + sur); B.fbox(LS, F, b, b + sur, 0, 0.1, za, zb + sur)
    B.fbox(LS, F, a - sur, b + sur, 0, 0.1, zb, zb + sur)
    B.fbox(LS, F, a - 0.07, a, 0.1, 0.16, za, zb + 0.07); B.fbox(LS, F, b, b + 0.07, 0.1, 0.16, za, zb + 0.07)
    B.fbox(LS, F, a - 0.07, b + 0.07, 0.1, 0.16, zb, zb + 0.07)
    zh = zb + sur
    B.fbox(LS, F, a - sur, b + sur, 0, 0.08, zh, zh + 0.5)
    B.fbox(LS, F, a - sur - 0.25, b + sur + 0.25, 0, 0.42, zh + 0.5, zh + 0.72)
    B.fbox(LS, F, a - sur - 0.3, b + sur + 0.3, -0.02, 0.46, zh + 0.72, zh + 0.8)
    for s_ in (a - sur, b + sur - 0.2):
        B.hexa(BRK, [F.p(s_, 0, zh - 0.8), F.p(s_ + 0.2, 0, zh - 0.8), F.p(s_ + 0.2, 0.14, zh - 0.8), F.p(s_, 0.14, zh - 0.8),
                     F.p(s_, 0, zh + 0.5), F.p(s_ + 0.2, 0, zh + 0.5), F.p(s_ + 0.2, 0.4, zh + 0.5), F.p(s_, 0.4, zh + 0.5)])


# ------------------------------------------------------------------ Corinthian column
def _ringpts(Lc, u, v, z, rad_fn, n):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        rr = rad_fn(i)
        out.append(Lc.w3(u + rr * math.cos(t + ANG * 0), v + rr * math.sin(t), z))
    return out


def _loft(B, m, rings):
    n = len(rings[0])
    for k in range(len(rings) - 1):
        A, C = rings[k], rings[k + 1]
        for i in range(n):
            j = (i + 1) % n
            B.poly(m, [A[i], A[j], C[j], C[i]])


def _disc(B, m, Lc, u, v, r0, r1, z0, z1, n=32):
    rings = [_ringpts(Lc, u, v, z0, lambda i: r0, n), _ringpts(Lc, u, v, z1, lambda i: r1, n)]
    _loft(B, m, rings); B.poly(m, rings[1])


def column(B, Lc, u, v, z0, z1, D, fluted=True):
    r = D / 2
    H = z1 - z0
    # Attic base on a square plinth
    zp = z0 + 0.16 * D
    Lc.box(B, LS, u - 0.7 * D, u + 0.7 * D, v - 0.7 * D, v + 0.7 * D, z0, zp)
    _disc(B, LS, Lc, u, v, 0.66 * D, 0.64 * D, zp, zp + 0.12 * D)
    _disc(B, LS, Lc, u, v, 0.56 * D, 0.54 * D, zp + 0.12 * D, zp + 0.2 * D)
    _disc(B, LS, Lc, u, v, 0.6 * D, 0.55 * D, zp + 0.2 * D, zp + 0.3 * D)
    zs0 = zp + 0.3 * D
    Hc = 1.15 * D
    zs1 = z1 - Hc
    # fluted shaft with entasis (24 flutes)
    off = [0.15, 0.3, 0.5, 0.7, 0.85]; rf = [1.0, 0.955, 0.935, 0.955, 1.0]
    nf = 24
    rings = []
    for k, f in enumerate((0.0, 0.33, 0.66, 1.0)):
        z = zs0 + (zs1 - zs0) * f
        R = r * (1.0 - 0.14 * max(0.0, (f - 0.33) / 0.67) ** 1.3)
        pts = []
        for fl in range(nf):
            for o, q in zip(off, rf if fluted else [1] * 5):
                t = 2 * math.pi * (fl + o) / nf
                pts.append(Lc.w3(u + R * q * math.cos(t), v + R * q * math.sin(t), z))
        rings.append(pts)
    _loft(B, LS, rings)
    rt = r * 0.86
    _disc(B, LS, Lc, u, v, rt * 1.08, rt * 1.08, zs1 - 0.06, zs1 + 0.04, 24)           # astragal
    # bell
    zc0, zc1 = zs1 + 0.04, z1 - 0.17 * D
    _disc(B, LS, Lc, u, v, rt, r * 0.98, zc0, zc1, 32)
    # acanthus: two rows of eight leaves curling outward
    for row, (h0, h1, ph, out) in enumerate(((0.0, 0.42, 0.5, 0.07), (0.25, 0.72, 0.0, 0.11))):
        for k in range(8):
            t = 2 * math.pi * (k + ph) / 8
            ct, st = math.cos(t), math.sin(t)
            za_, zb_ = zc0 + (zc1 - zc0) * h0, zc0 + (zc1 - zc0) * h1
            ra = rt * 1.0 + 0.02 + (r * 0.98 - rt) * h0
            p1 = Lc.w3(u + ra * ct, v + ra * st, za_)
            p2 = Lc.w3(u + (ra + out) * ct, v + (ra + out) * st, zb_)
            B.beam(BRK, p1, p2, w=0.3 * D, h=0.06)
            p3 = Lc.w3(u + (ra + out + 0.07) * ct, v + (ra + out + 0.07) * st, zb_ - 0.08)
            B.beam(BRK, p2, p3, w=0.24 * D, h=0.05)
    # corner volutes + central helices
    for k in range(4):
        t = math.pi / 4 + k * math.pi / 2
        ct, st = math.cos(t), math.sin(t)
        rc = 0.86 * D
        p1 = Lc.w3(u + r * 0.85 * ct, v + r * 0.85 * st, zc0 + (zc1 - zc0) * 0.55)
        p2 = Lc.w3(u + rc * ct, v + rc * st, zc1 - 0.08)
        c = Lc.w3(u + rc * ct, v + rc * st, zc1 - 0.12)
        tx, ty = -st, ct
        a0 = (c[0] - 0.07 * (tx * Lc.c - ty * Lc.s), c[1] - 0.07 * (tx * Lc.s + ty * Lc.c), c[2])
        a1 = (c[0] + 0.07 * (tx * Lc.c - ty * Lc.s), c[1] + 0.07 * (tx * Lc.s + ty * Lc.c), c[2])
        B.pipe(BRK, a0, a1, 0.15 * D, seg=12)
        t2 = k * math.pi / 2                                                            # abacus flower
        B.box(BRK, *(lambda q: (q[0] - 0.06, q[0] + 0.06, q[1] - 0.06, q[1] + 0.06))(Lc.w(u + r * 1.02 * math.cos(t2), v + r * 1.02 * math.sin(t2))),
              zc1 - 0.04, zc1 + 0.12)
    # abacus with concave sides
    h = 0.72 * D; cut = 0.1 * D; inn = 0.08 * D
    pts2 = []
    for (sx, sy) in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
        # corner (clipped) then side midpoint
        pass
    sq = [(h, -h + cut), (h - inn, 0), (h, h - cut), (h - cut, h), (0, h - inn), (-h + cut, h), (-h, h - cut), (-h + inn, 0),
          (-h, -h + cut), (-h + cut, -h), (0, -h + inn), (h - cut, -h)]
    ring0 = [Lc.w3(u + a_, v + b_, zc1) for a_, b_ in sq]
    ring1 = [Lc.w3(u + a_, v + b_, z1) for a_, b_ in sq]
    _loft(B, LS, [ring0, ring1]); B.poly(LS, ring1); B.poly(LS, ring0[::-1])


# ------------------------------------------------------------------ entablature / cornice along an edge
def entablature(B, F, L, rnd):
    e = 0.06
    # architrave: three fascias
    B.fbox(LS, F, -e, L + e, -0.4, 0.0, ZE, ZE + 0.25)
    B.fbox(LS, F, -e - 0.03, L + e + 0.03, -0.4, 0.03, ZE + 0.25, ZE + 0.5)
    B.fbox(LS, F, -e - 0.06, L + e + 0.06, -0.4, 0.06, ZE + 0.5, ZE + 0.74)
    B.fbox(LS, F, -e - 0.1, L + e + 0.1, -0.4, 0.1, ZE + 0.74, ZE + 0.84)
    # frieze
    zf0, zf1 = ZE + 0.84, ZE + 1.52
    B.fbox(LS, F, -e, L + e, -0.4, 0.02, zf0, zf1)
    # cornice
    zc = zf1
    B.fbox(LS, F, -0.12, L + 0.12, -0.4, 0.12, zc, zc + 0.1)                           # cymatium under dentils
    B.fbox(LS, F, -0.16, L + 0.16, -0.4, 0.16, zc + 0.1, zc + 0.12)
    n = int(L / 0.22)
    for i in range(n):                                                                  # dentils
        s = (i + 0.5) * L / n
        B.fbox(DEN, F, s - 0.065, s + 0.065, 0.12, 0.26, zc + 0.12, zc + 0.3)
    B.fbox(LS, F, -0.2, L + 0.2, -0.4, 0.3, zc + 0.3, zc + 0.36)                       # ovolo
    B.fbox(LS, F, -0.3, L + 0.3, -0.4, 0.34, zc + 0.36, zc + 0.42)
    zo = zc + 0.42
    B.fbox(LS, F, -0.95, L + 0.95, -0.4, 0.95, ZA0 - 0.2, ZA0 - 0.05)                  # corona
    B.fbox(LS, F, -1.0, L + 1.0, -0.4, 1.0, ZA0 - 0.05, ZA0)                            # cymatium
    B.fbox(LS, F, -0.9, L + 0.9, -0.4, 0.92, ZA0 - 0.25, ZA0 - 0.2)
    n = int(L / 0.62)
    for i in range(n):                                                                  # modillions
        s = (i + 0.5) * L / n
        B.hexa(MOD, [F.p(s - 0.09, 0.32, zo), F.p(s + 0.09, 0.32, zo), F.p(s + 0.09, 0.32, ZA0 - 0.25), F.p(s - 0.09, 0.32, ZA0 - 0.25)][::-1] +
               [F.p(s - 0.09, 0.85, ZA0 - 0.38), F.p(s + 0.09, 0.85, ZA0 - 0.38), F.p(s + 0.09, 0.85, ZA0 - 0.25), F.p(s - 0.09, 0.85, ZA0 - 0.25)][::-1])
    # soffit between modillions is the corona's underside; fill the gap behind bed mould
    B.fbox(LS, F, -0.5, L + 0.5, -0.4, 0.5, zo, ZA0 - 0.25)
    # attic
    B.fbox(LS, F, -0.05, L + 0.05, -0.55, 0.0, ZA0, ZA1 - 0.2)
    B.fbox(LS, F, -0.1, L + 0.1, -0.6, 0.06, ZA0, ZA0 + 0.2)                           # attic base moulding
    B.fbox(LS, F, -0.12, L + 0.12, -0.62, 0.1, ZA1 - 0.2, ZA1)                         # coping


def hip(B, Lc, m, u0, u1, v0, v1, z0, z1):
    W, D = u1 - u0, v1 - v0
    if W >= D:
        h = D / 2; ra, rb = (Lc.w3(u0 + h, (v0 + v1) / 2, z1), Lc.w3(u1 - h, (v0 + v1) / 2, z1))
        a, b, c, d = Lc.w3(u0, v0, z0), Lc.w3(u1, v0, z0), Lc.w3(u1, v1, z0), Lc.w3(u0, v1, z0)
        B.poly(m, [a, b, rb, ra]); B.poly(m, [c, d, ra, rb]); B.poly(m, [b, c, rb]); B.poly(m, [d, a, ra])
    else:
        h = W / 2; ra, rb = (Lc.w3((u0 + u1) / 2, v0 + h, z1), Lc.w3((u0 + u1) / 2, v1 - h, z1))
        a, b, c, d = Lc.w3(u0, v0, z0), Lc.w3(u1, v0, z0), Lc.w3(u1, v1, z0), Lc.w3(u0, v1, z0)
        B.poly(m, [b, c, rb, ra]); B.poly(m, [d, a, ra, rb]); B.poly(m, [a, b, ra]); B.poly(m, [c, d, rb])
    # ridge + hip rolls
    B.beam(CU, ra, rb, 0.14, 0.12) if math.dist(ra, rb) > 0.01 else None


def _bays(L, pitch=3.95):
    n = max(1, int(round(L / pitch)))
    return [(L * (i + 0.5) / n) for i in range(n)], L / n


# ------------------------------------------------------------------ build
def build(B, r, P, He, Ht):
    Lc = LF(r)
    rnd = random.Random(31824)
    n = len(WALL)
    for i in range(n):
        (u0, v0), (u1, v1) = WALL[i], WALL[(i + 1) % n]
        F, L = Lc.frame(u0, v0, u1, v1)
        porch = abs(v0 - VW) < 1e-3 and abs(v1 - VW) < 1e-3
        pav = abs(u0 - u1) < 1e-3 and abs(abs(u0 - (-4.375)) - 32.125) < 0.1     # u = -36.5 or 27.75
        if L < 3.0 or (u0 in (16.85, -25.2) and u1 == u0):
            # short returns: plain
            if not (u0 in (16.85, -25.2) and u1 == u0 and min(v0, v1) >= VW - 1e-3):
                B.fbox(GR, F, -0.08, L + 0.08, 0, 0.08, 0, ZW)
                sc_site.wq(B, LI, F, 0, L, ZW, ZB)
                B.fbox(LS, F, -0.12, L + 0.12, 0, 0.12, ZB, ZBE)
                sc_site.wq(B, BR, F, 0, L, ZBE, ZE)
            else:
                sc_site.wq(B, BR, F, 0, L, ZB, ZE)
            continue
        if porch:
            s_of = lambda u: u0 - u                                  # edge runs toward -u
            cs = sorted(s_of(u) for u in COL_U)
            mids = [(cs[k] + cs[k + 1]) / 2 for k in range(11)]
            holes_m, holes_u = [], []
            for k, s in enumerate(mids):
                if 4 <= k <= 6:
                    a, b = s - 0.95, s + 0.95; door(B, F, a, b, ZB + 0.01, 8.9, rnd); holes_m.append((a, b))
                else:
                    a, b = s - 0.85, s + 0.85; window(B, F, a, b, ZM0, ZM1 - 0.6, rnd, head="cornice", transom=True); holes_m.append((a, b))
                a, b = s - 0.8, s + 0.8; window(B, F, a, b, ZU0, ZU1, rnd, head="key"); holes_u.append((a, b))
            # doors and windows have different heights: emit wall per bay strip
            sc_site.wq(B, BR, F, 0, L, ZB, ZB + 0.01)
            cur = 0.0
            for k, s in enumerate(mids):
                a, b = holes_m[k]
                sc_site.wq(B, BR, F, cur, a, ZB, 10.75); cur = b
                ztop = 8.9 if 4 <= k <= 6 else ZM1 - 0.6
                zbot = ZB if 4 <= k <= 6 else ZM0
                sc_site.wq(B, BR, F, a, b, ztop, 10.75); sc_site.wq(B, BR, F, a, b, ZB, zbot)
            sc_site.wq(B, BR, F, cur, L, ZB, 10.75)
            wband(B, BR, F, L, 10.75, ZE, holes_u, ZU0, ZU1)
            for s in cs:                                                 # pilasters (antae) behind the columns
                B.fbox(LS, F, s - 0.5, s + 0.5, 0, 0.18, ZB, ZB + 0.5)
                B.fbox(LS, F, s - 0.45, s + 0.45, 0, 0.14, ZB + 0.5, ZE - 1.1)
                B.fbox(LS, F, s - 0.55, s + 0.55, 0, 0.2, ZE - 1.1, ZE)
            continue
        cents, bay = _bays(L)
        engaged = []
        if pav:
            engaged = [L * k / 3 for k in range(4)]
            engaged = [0.9 + (L - 1.8) * k / 3 for k in range(4)]
            cents = [(engaged[k] + engaged[k + 1]) / 2 for k in range(3)]
        ww = 1.75 if bay > 3.4 else min(1.6, bay * 0.48)
        holes_b, holes_m, holes_u = [], [], []
        for c in cents:
            a, b = c - ww / 2, c + ww / 2
            base_window(B, F, a + 0.15, b - 0.15, 1.3, 2.9, rnd); holes_b.append((a + 0.15, b - 0.15))
            window(B, F, a, b, ZM0, ZM1, rnd, head="cornice", transom=True); holes_m.append((a, b))
            window(B, F, a, b, ZU0, ZU1, rnd, head="key"); holes_u.append((a, b))
        B.fbox(GR, F, -0.08, L + 0.08, 0, 0.08, 0, ZW)
        wband(B, LI, F, L, ZW, ZB, holes_b, 1.3, 2.9)
        B.fbox(LS, F, -0.12, L + 0.12, 0, 0.12, ZB, ZB + 0.12)                          # belt course / main-floor sill band
        B.fbox(LS, F, -0.08, L + 0.08, 0, 0.08, ZB + 0.12, ZBE)
        wband(B, BR, F, L, ZBE, 10.75, holes_m, ZM0, ZM1)
        B.fbox(LS, F, -0.06, L + 0.06, 0, 0.06, 10.9, 11.1)                             # string course under upper windows
        wband(B, BR, F, L, 10.75, ZE, holes_u, ZU0, ZU1)
        for s in engaged:                                                               # engaged Corinthian columns
            pu, pv = F.p(s, 0.42, 0)[:2]
            # back to local
            dx, dy = pu - Lc.cx, pv - Lc.cy
            lu, lv = dx * Lc.c + dy * Lc.s, -dx * Lc.s + dy * Lc.c
            B.fbox(LS, F, s - 0.8, s + 0.8, 0, 0.95, ZW, ZBE)                           # pedestal
            B.fbox(LS, F, s - 0.86, s + 0.86, 0, 1.01, ZBE - 0.15, ZBE)
            column(B, Lc, lu, lv, ZBE, ZE, 1.0)
        if pav:                                                                         # corner pilasters
            for s0 in (0.0, L - 0.55):
                B.fbox(LS, F, s0, s0 + 0.55, 0, 0.12, ZBE, ZE)

    # entablature + attic along the full roof outline (bridges over the colonnade)
    nR = len(ROOF)
    for i in range(nR):
        (u0, v0), (u1, v1) = ROOF[i], ROOF[(i + 1) % nR]
        F, L = Lc.frame(u0, v0, u1, v1)
        entablature(B, F, L, rnd)
        if abs(u0 - u1) < 1e-3 and abs(abs(u0 - (-4.375)) - 32.125) < 0.1 and L > 10:     # pavilion: entablature breaks forward over the columns
            G = Frame(F.o[0] + F.n[0] * 0.9, F.o[1] + F.n[1] * 0.9, F.t[0], F.t[1])
            entablature(B, G, L, rnd)
        if abs(v0 - 38.24) < 1e-3 and abs(v1 - 38.24) < 1e-3:                         # inscription panel in the colonnade attic
            pass

    # colonnade: podium, columns, ceiling, monumental steps
    Lc.box(B, LS, -25.2, 16.85, VW, 38.24, 0, ZB)
    Lc.box(B, GR, -25.2, 16.85, VW, 38.24, ZB - 0.02, ZB + 0.01)
    for u in COL_U:
        column(B, Lc, u, COL_V, ZB + 0.01, ZE, COL_D)
    Lc.box(B, LS, -25.2, 16.85, VW, 38.24 - 0.0, ZE, ZE + 1.5)                         # porch entablature mass (soffit)
    for k in range(len(COL_U) - 1):                                                     # coffer beams
        um = (COL_U[k] + COL_U[k + 1]) / 2
        Lc.box(B, LS, COL_U[k] - 0.45, COL_U[k] + 0.45, VW, 38.24, ZE - 0.25, ZE)
    NS, rise, tread = 24, ZB / 24, 0.42
    for k in range(NS):
        Lc.box(B, GR, -25.2, 16.85, 38.24 - 0.3, 38.24 + (NS - k) * tread, k * rise, (k + 1) * rise)
    vend = 38.24 + NS * tread
    for ue in ((-26.6, -25.2), (16.85, 18.25)):                                         # cheek blocks flanking the flight
        a, b = ue
        B.hexa(LS, [Lc.w3(a, 36.3, 0), Lc.w3(b, 36.3, 0), Lc.w3(b, vend + 0.3, 0), Lc.w3(a, vend + 0.3, 0),
                    Lc.w3(a, 36.3, ZB + 0.55), Lc.w3(b, 36.3, ZB + 0.55), Lc.w3(b, vend + 0.3, 0.55), Lc.w3(a, vend + 0.3, 0.55)])
        Lc.box(B, LS, a - 0.1, b + 0.1, vend - 0.6, vend + 0.4, 0, 0.85)
    for uf in (-15.0, -4.18, 6.6):                                                     # bronze handrails down the flight
        for k in range(3):
            pass
        p0 = (uf, vend - 0.2, 0.95); p1 = (uf, 38.6, ZB + 0.95)
        B.pipe(RL, Lc.w3(*p0[:2], p0[2]), Lc.w3(*p1[:2], p1[2]), 0.03, seg=8)
        for t in (0.0, 0.33, 0.66, 1.0):
            vv = p0[1] + (p1[1] - p0[1]) * t
            k = min(NS - 1, int((vend - vv) / tread))
            zz = (k + 1) * rise if vv < vend else 0
            zt = p0[2] + (p1[2] - p0[2]) * t
            B.pipe(RL, Lc.w3(uf, vv, max(0.0, zt - 0.95)), Lc.w3(uf, vv, zt), 0.025, seg=6)

    # light courts (two long courts either side of the central range)
    for (cu0, cu1) in ((-21.55, -10.2), (1.8, 12.85)):
        cv0, cv1 = -27.2, 23.3
        B.poly(GR, [Lc.w3(cu0, cv0, 0.02), Lc.w3(cu1, cv0, 0.02), Lc.w3(cu1, cv1, 0.02), Lc.w3(cu0, cv1, 0.02)])
        cw = [(cu0, cv1), (cu1, cv1), (cu1, cv0), (cu0, cv0)]
        for j in range(4):
            (a0, b0), (a1, b1) = cw[j], cw[(j + 1) % 4]
            F, L = Lc.frame(a0, b0, a1, b1)
            cents, bay = _bays(L, 3.4)
            for zr in ((0.9, 3.0), (4.6, 7.6), (8.6, 11.2), (12.2, 14.8)):
                holes = []
                for c in cents:
                    a, b = c - 0.7, c + 0.7
                    reveal(B, F, a, b, zr[0], zr[1], 0.25, BR, LS)
                    sc_site.sash(B, F, a, b, zr[0], zr[1], -0.18, 2, 3, rnd.random(), 0, 1, 0, 1, SA, MU, w=0.06)
                    holes.append((a, b))
                wband(B, BR, F, L, zr[0] - 0.9 if zr[0] > 1 else 0, zr[1], holes, zr[0], zr[1])
            sc_site.wq(B, BR, F, 0, L, 14.8, ZD + 0.4)
            B.fbox(LS, F, -0.2, L + 0.2, -0.3, 0.2, ZD + 0.4, ZD + 0.6)

    # roof deck, copper hip roofs over the ranges, raised central range
    ranges = [(-34.55, 25.85, 23.3, 36.3), (-34.55, 25.85, -40.2, -27.2), (-34.55, -21.55, -27.2, 23.3),
              (12.85, 25.85, -27.2, 23.3), (-10.2, 1.8, -27.2, 23.3)]
    for (a, b, c, d) in ranges + [(-28.28, 19.27, -42.6, -40.2), (-36.5, -34.55, 19.5, 36.3), (-36.5, -34.55, -40.2, -25.5),
                                  (25.85, 27.75, 19.5, 36.3), (25.85, 27.75, -40.2, -25.5), (-25.2, 16.85, 36.3, 38.24)]:
        B.poly(DECK, [Lc.w3(a, c, ZD), Lc.w3(b, c, ZD), Lc.w3(b, d, ZD), Lc.w3(a, d, ZD)])
    ins = 1.4
    hip(B, Lc, CU, -34.55 + ins, 25.85 - ins, 23.3 + 0.3, 36.3 - ins, ZD, ZD + 2.4)
    hip(B, Lc, CU, -34.55 + ins, 25.85 - ins, -40.2 + ins, -27.2 - 0.3, ZD, ZD + 2.4)
    hip(B, Lc, CU, -34.55 + ins, -21.55 - 0.3, -27.2 - 3.0, 23.3 + 3.0, ZD, ZD + 2.4)
    hip(B, Lc, CU, 12.85 + 0.3, 25.85 - ins, -27.2 - 3.0, 23.3 + 3.0, ZD, ZD + 2.4)
    # central range: brick clerestory above the deck and a taller copper roof (stack / memorial-room range)
    ca, cb, cc, cd = -10.2, 1.8, -27.2, 23.3
    cr = [(ca, cc), (cb, cc), (cb, cd), (ca, cd)]
    for j in range(4):
        (a0, b0), (a1, b1) = cr[j], cr[(j + 1) % 4]
        F, L = Lc.frame(a0, b0, a1, b1)
        cents, bay = _bays(L, 3.0)
        holes = [(c - 0.8, c + 0.8) for c in cents]
        for a, b in holes:
            reveal(B, F, a, b, ZD + 0.6, ZD + 2.4, 0.25, BR, LS)
            sc_site.sash(B, F, a, b, ZD + 0.6, ZD + 2.4, -0.18, 3, 2, rnd.random(), 0, 1, 0, 1, SA, MU, w=0.06)
        wband(B, BR, F, L, ZD - 0.5, ZD + 3.0, holes, ZD + 0.6, ZD + 2.4)
        B.fbox(LS, F, -0.3, L + 0.3, -0.3, 0.3, ZD + 3.0, ZD + 3.3)
    hip(B, Lc, CU, ca - 0.25, cb + 0.25, cc - 0.25, cd + 0.25, ZD + 3.3, ZD + 6.3)
    # skylight ridge over the central range
    Lc.box(B, CU, -4.6, -3.8, cc + 7, cd - 7, ZD + 6.2, ZD + 6.5)
