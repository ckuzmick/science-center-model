"""439-16: 12-storey late-modern residential tower (river-houses area, Leverett-Towers style).
Board-marked concrete frame with exposed slab-edge bands at every floor, red-orange brick infill,
recessed aluminium windows with mullions and concrete sills, glazed recessed ground-floor lobby
between concrete piers, round concrete stair tower, flat roof with parapet + coping, mechanical
penthouse with louvres, rooftop units and vent stacks."""
from sc_lib import *
import sc_site

PFX = "b439_16_"
CONC = "c_modern"
BRICK = "c_brick3"


def materials(M):
    M[PFX + "alu"] = mat_paint(PFX + "alu", (0.20, 0.20, 0.19), rough=0.35, metallic=0.8, dirt=0.1)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.06, 0.055, 0.05))
    M[PFX + "louvre"] = mat_paint(PFX + "louvre", (0.32, 0.33, 0.33), rough=0.5, metallic=0.5)
    M[PFX + "unit"] = mat_paint(PFX + "unit", (0.62, 0.62, 0.60), rough=0.45, metallic=0.3)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _q(B, m, F, s0, s1, z0, z1, d=0.0):
    B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def _window(B, F, a, b, zb, zt):
    d = 0.22
    for s_ in (a, b):
        B.poly(CONC, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(CONC, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(CONC, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    _q(B, "c_glass", F, a, b, zb, zt, -d)
    fm = PFX + "alu"; t = 0.05
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.05, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.05, zb, zt)
    m_ = (a + b) / 2
    B.fbox(fm, F, m_ - 0.03, m_ + 0.03, -d, -d + 0.06, zb, zt)
    zh = zb + 0.45
    B.fbox(fm, F, a, b, -d, -d + 0.06, zh - 0.025, zh + 0.025)                       # hopper transom
    B.fbox(PFX + "interior", F, a, b, -d - 0.7, -d - 0.65, zb, zt)
    B.fbox(CONC, F, a - 0.05, b + 0.05, -0.02, 0.06, zb - 0.08, zb)                   # sill


def _upper(B, F, L, z0, z1, fh):
    n = max(1, int(round(L / 3.3)))
    bw = L / n
    nf = int(round((z1 - z0) / fh)); fh = (z1 - z0) / nf
    for k in range(nf):
        zf = z0 + k * fh
        B.fbox(CONC, F, 0, L, -0.05, 0.06, zf, zf + 0.35)                             # slab-edge band
        zb, zt = zf + 1.05, zf + fh - 0.25
        _q(B, BRICK, F, 0, L, zf + 0.35, zb)
        _q(B, BRICK, F, 0, L, zt, zf + fh)
        cur = 0.0
        for j in range(n):
            a, b = j * bw + 0.55, (j + 1) * bw - 0.55
            _q(B, BRICK, F, cur, a, zb, zt); _window(B, F, a, b, zb, zt); cur = b
        _q(B, BRICK, F, cur, L, zb, zt)
    for j in range(n + 1):                                                            # concrete column faces
        s = j * bw
        B.fbox(CONC, F, max(0, s - 0.2), min(L, s + 0.2), 0.0, 0.08, z0, z1)


def _ground(B, F, L, z1):
    n = max(1, int(round(L / 3.3))); bw = L / n
    _q(B, PFX + "interior", F, 0, L, 0, z1, -1.4)
    B.fbox(CONC, F, 0, L, -1.4, 0.06, z1 - 0.5, z1)                                    # transfer beam
    for j in range(n + 1):
        s = j * bw
        B.fbox(CONC, F, max(0, s - 0.25), min(L, s + 0.25), -0.5, 0.06, 0, z1 - 0.5)   # pilotis
    for j in range(n):
        a, b = j * bw + 0.25, (j + 1) * bw - 0.25
        B.fbox("c_glass", F, a, b, -1.0, -0.98, 0.1, z1 - 0.5)
        fm = PFX + "alu"
        B.fbox(fm, F, a, b, -1.0, -0.94, 0.0, 0.12); B.fbox(fm, F, a, b, -1.0, -0.94, z1 - 0.62, z1 - 0.5)
        B.fbox(fm, F, a, b, -1.0, -0.94, 2.4, 2.46)
        for s_ in (a, b, (a + b) / 2):
            B.fbox(fm, F, s_ - 0.04, s_ + 0.04, -1.0, -0.92, 0, z1 - 0.5)
    B.poly(CONC, [F.p(0, -1.4, z1 - 0.5), F.p(L, -1.4, z1 - 0.5), F.p(L, 0.06, z1 - 0.5), F.p(0, 0.06, z1 - 0.5)])


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    g = 4.2; fh = (He - 1.2 - g) / 11
    nP = len(P)
    for i in range(nP):
        a, b = P[i], P[(i + 1) % nP]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        if L < 3.0:
            _q(B, CONC if L < 1.5 else BRICK, F, 0, L, 0, He + 1.2)
            continue
        _ground(B, F, L, g)
        _upper(B, F, L, g, He, fh)
        _q(B, BRICK, F, 0, L, He, He + 1.0)                                            # parapet
        B.fbox(CONC, F, -0.05, L + 0.05, -0.35, 0.1, He + 1.0, He + 1.2)               # coping
        B.poly(BRICK, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, He + 1.0), F.p(L, -0.3, He + 1.0)])
        B.fbox(CONC, F, 0, L, -0.05, 0.12, He - 0.5, He)                               # roof fascia
    sc_site.cap(B, "c_roofflat", P, [], He)
    sc_site.cap(B, CONC, P, [], 0.02)
    # round stair tower (curved GIS bulge on the east)
    B.cyl(CONC, 6.9, -642.2, 3.9, 0.0, He + 3.6, seg=40)
    for k in range(1, 12):
        z = g + k * fh - 1.6
        B.cyl("c_glass", 6.9, -642.2, 3.93, z, z + 1.0, seg=40, cap=False)
    B.cyl(CONC, 6.9, -642.2, 4.1, He + 3.6, He + 3.9, seg=40)
    # mechanical penthouse along the longest wall, set back
    li = max(range(nP), key=lambda i: math.dist(P[i], P[(i + 1) % nP]))
    F, L = Frame.between(P[li], P[(li + 1) % nP])
    s0, s1 = L * 0.25, L * 0.75; d0, d1 = -10.0, -3.5
    zt = max(He + 4.0, Ht - 0.6)
    B.fbox(CONC, F, s0, s1, d0, d1, He, zt)
    B.fbox(CONC, F, s0 - 0.15, s1 + 0.15, d0 - 0.15, d1 + 0.15, zt, zt + 0.6)
    for k in range(int((s1 - s0 - 2) / 1.6)):                                          # louvre panels
        a = s0 + 1 + k * 1.6
        B.fbox(PFX + "louvre", F, a, a + 1.2, d1, d1 + 0.05, He + 1.5, zt - 1.0)
        for j in range(12):
            z = He + 1.6 + j * (zt - 2.6 - He) / 12
            B.fbox(PFX + "louvre", F, a, a + 1.2, d1, d1 + 0.12, z, z + 0.04)
    for k in range(4):                                                                 # rooftop units + stacks
        s = L * 0.12 + k * L * 0.25
        B.fbox(PFX + "unit", F, s, s + 2.2, -16.0, -13.5, He, He + 1.8)
        x, y, _ = F.p(s + 1.1, -18.5, 0)
        B.cyl(PFX + "unit", x, y, 0.25, He, He + 3.0, seg=12)
    x, y, _ = F.p(L * 0.5, -5, 0)
    B.box(PFX + "alu", x - 1.5, x + 1.5, y - 0.05, y + 0.05, zt + 0.6, zt + 3.5)           # antenna mast
