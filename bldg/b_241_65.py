"""241-65: Northwest Science Building (52 Oxford St, Harvard, 2008, Skidmore Owings & Merrill).
Large irregular lab block: glazed ground floor, upper floors of horizontal ribbon glazing between pale stone
spandrel bands with projecting aluminium fins, recessed glass with mullions, flat membrane roof, parapet with
metal coping, screened mechanical penthouse and rooftop air-handling units."""
from sc_lib import *
import sc_site

STONE = "c_lime"
K = "b241_65_"


def materials(M):
    M[K + "frame"] = mat_paint(K + "frame", (0.10, 0.11, 0.115), rough=0.35, metallic=0.7)
    M[K + "mull"] = mat_paint(K + "mull", (0.12, 0.13, 0.135), rough=0.35, metallic=0.7)
    M[K + "fin"] = mat_paint(K + "fin", (0.55, 0.57, 0.58), rough=0.35, metallic=0.8)
    M[K + "roof"] = mat_membrane(K + "roof", (0.58, 0.58, 0.56))
    M[K + "mech"] = mat_paint(K + "mech", (0.60, 0.61, 0.61), rough=0.5, metallic=0.4)
    M[K + "louvre"] = mat_paint(K + "louvre", (0.32, 0.34, 0.35), rough=0.5, metallic=0.5)
    M[K + "inner"] = mat_flat(K + "inner", (0.04, 0.04, 0.04))


FG = 5.0     # ground floor
FH = 4.1     # lab floors


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _edge(B, F, L, He):
    pier = 0.45
    if L < 2.5:
        B.poly(STONE, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He + 1.1), F.p(0, 0, He + 1.1)])
        return
    a, b = pier, L - pier
    # end piers full height
    for s0, s1 in ((0, a), (b, L)):
        B.poly(STONE, [F.p(s0, 0, 0), F.p(s1, 0, 0), F.p(s1, 0, He + 1.1), F.p(s0, 0, He + 1.1)])
    # bands: list of (zb, zt) glazed openings
    bands = [(0.0, FG - 0.6)]
    z = FG
    nf = max(1, int((He - FG - 0.5) // 3.8)); fh = (He - FG - 0.5) / nf
    while z + fh <= He - 0.3:
        bands.append((z + 1.05, z + fh - 0.35)); z += fh
    zs = [0.0]
    for zb, zt in bands:
        zs += [zb, zt]
    zs.append(He + 1.1)
    # solid spandrels between openings (incl. parapet)
    for i in range(0, len(zs) - 1, 2):
        z0, z1 = zs[i], zs[i + 1]
        if z1 - z0 > 0.01:
            B.poly(STONE, [F.p(a, 0, z0), F.p(b, 0, z0), F.p(b, 0, z1), F.p(a, 0, z1)])
    d = 0.32
    for k, (zb, zt) in enumerate(bands):
        # reveals
        B.poly(STONE, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
        if zb > 0.01:
            B.poly(STONE, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly(STONE, [F.p(a, 0, zb), F.p(a, 0, zt), F.p(a, -d, zt), F.p(a, -d, zb)])
        B.poly(STONE, [F.p(b, 0, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(b, 0, zt)])
        B.poly(K + "inner", [F.p(a, -d - 0.8, zb), F.p(b, -d - 0.8, zb), F.p(b, -d - 0.8, zt), F.p(a, -d - 0.8, zt)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        # frame perimeter
        t = 0.08
        B.fbox(K + "frame", F, a, b, -d, -d + 0.07, zb, zb + t)
        B.fbox(K + "frame", F, a, b, -d, -d + 0.07, zt - t, zt)
        # mullions
        w = b - a
        n = max(1, int(round(w / 1.5)))
        for j in range(1, n):
            s = a + w * j / n
            B.fbox(K + "mull", F, s - 0.035, s + 0.035, -d, -d + 0.12, zb, zt)
        if k == 0:
            zt_ = zb + 3.0
            B.fbox(K + "mull", F, a, b, -d, -d + 0.1, zt_ - 0.04, zt_ + 0.04)
            # entrance canopy on long edges
            if w > 20:
                c = (a + b) / 2
                B.fbox(K + "fin", F, c - 4, c + 4, 0.0, 2.2, zt + 0.1, zt + 0.35)
                B.fbox(K + "frame", F, c - 1.6, c + 1.6, -d + 0.07, -d + 0.15, 0, 2.6)
        else:
            # sill + transom
            B.fbox(K + "fin", F, a, b, -0.02, 0.06, zb - 0.06, zb)
            zm = zb + (zt - zb) * 0.72
            B.fbox(K + "mull", F, a, b, -d, -d + 0.1, zm - 0.03, zm + 0.03)
            # vertical aluminium fins
            for j in range(0, n + 1, 2):
                s = a + w * j / n
                B.fbox(K + "fin", F, s - 0.04, s + 0.04, 0.0, 0.45, zb, zt)
    # stone belt at each floor line + base plinth
    for zb, zt in bands[1:]:
        B.fbox(STONE, F, 0, L, 0.0, 0.08, zb - 1.05 - 0.15, zb - 1.05 + 0.1)
    B.fbox("g_curb", F, 0, L, 0.0, 0.05, 0.0, 0.35)


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    n = len(P)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _edge(B, F, L, He)
        # parapet inner face + coping
        B.poly(STONE, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, He + 1.1), F.p(L, -0.3, He + 1.1)])
        B.fbox(K + "frame", F, -0.05, L + 0.05, -0.32, 0.06, He + 1.1, He + 1.2)
    B.poly(K + "roof", [(x, y, He) for x, y in P])
    B.poly(K + "inner", [(x, y, 0.05) for x, y in P][::-1])
    # mechanical penthouse along the main bar
    Fp = Frame(175, 345, 0.323, 0.946)
    s0, s1, d0, d1 = 2, 40, 6, 20
    B.fbox(K + "mech", Fp, s0, s1, d0, d1, He, Ht - 0.4)
    B.fbox(K + "frame", Fp, s0 - 0.1, s1 + 0.1, d0 - 0.1, d1 + 0.1, Ht - 0.4, Ht)
    # louvre bands on penthouse
    for zz in range(6):
        z = He + 0.8 + zz * 0.5
        B.fbox(K + "louvre", Fp, s0 + 2, s1 - 2, d0 - 0.15, d0, z, z + 0.12)
        B.fbox(K + "louvre", Fp, s0 + 2, s1 - 2, d1, d1 + 0.15, z, z + 0.12)
    # rooftop AHUs, fans and ducts
    for (cx, cy, w, h, ht) in ((232, 380, 14, 6, 2.6), (147, 312, 12, 6, 2.4), (190, 395, 8, 4, 2.0)):
        Fu = Frame(cx - w / 2 * 0.95, cy + w / 2 * 0.31, 0.95, -0.31)
        B.fbox(K + "mech", Fu, 0, w, -h / 2, h / 2, He, He + ht)
        for j in range(3):
            p = Fu.p(w * (j + 0.5) / 3, 0, 0)
            B.cyl(K + "louvre", p[0], p[1], 0.9, He + ht, He + ht + 0.5, seg=20)
        a = Fu.p(0, 0, He + ht * 0.6)
        B.pipe(K + "fin", a, (a[0] - 3 * 0.95, a[1] + 3 * 0.31, a[2]), 0.45, seg=12)
    for (cx, cy) in ((160, 300), (200, 300), (250, 372), (180, 385), (215, 385)):
        B.cyl(K + "fin", cx, cy, 0.35, He, He + 2.5, seg=14)
        B.cyl(K + "louvre", cx, cy, 0.5, He + 2.5, He + 2.8, seg=14)
