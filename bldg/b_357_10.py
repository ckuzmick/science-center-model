"""357-10: Holyoke Center / Smith Campus Center tower wing (Josep Lluis Sert, 1966) off Mass Ave in Harvard Square.
Ten-storey exposed-concrete frame: projecting floor-slab bands and column fins on a ~1.5 m module, deep recessed
glazing with aluminium mullions, alternating precast solid panels, sun-shade ledges, glazed ground-floor arcade,
flat roof with concrete parapet, mechanical penthouse, cooling unit and roof rails."""
from sc_lib import *
import sc_site

PFX = "b357_10_"
CON = PFX + "concrete"


def materials(M):
    M[CON] = mat_pbr(PFX + "Concrete_Sert", "concrete_wall_003", 2.5, (0.56, 0.54, 0.50), sat=0.3, streak=0.5, ao=0.5, mottle=0.18)
    M[PFX + "mull"] = mat_paint(PFX + "mull", (0.12, 0.12, 0.12), rough=0.35, metallic=0.7)
    M[PFX + "panel"] = mat_paint(PFX + "panel", (0.62, 0.60, 0.55), rough=0.6, dirt=0.25)
    M[PFX + "accent"] = mat_paint(PFX + "accent", (0.55, 0.16, 0.10), rough=0.5, dirt=0.2)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.06, 0.055, 0.05))
    M[PFX + "metal"] = mat_paint(PFX + "metal", (0.35, 0.36, 0.37), rough=0.5, metallic=0.6, dirt=0.3)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _bay(B, F, a, b, zb, zt, kind):
    d = 0.45
    # reveal jambs / head / sill
    for s_ in (a, b):
        B.poly(CON, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(CON, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(CON, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    if kind == 0:
        B.poly("c_cwglass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        m = PFX + "mull"; t = 0.05
        B.fbox(m, F, a, b, -d, -d + 0.06, zb, zb + t); B.fbox(m, F, a, b, -d, -d + 0.06, zt - t, zt)
        B.fbox(m, F, a, a + t, -d, -d + 0.06, zb, zt); B.fbox(m, F, b - t, b, -d, -d + 0.06, zb, zt)
        zm = zb + 0.95
        B.fbox(m, F, a, b, -d, -d + 0.07, zm - 0.03, zm + 0.03)
        B.fbox(PFX + "interior", F, a, b, -d - 0.8, -d - 0.75, zb, zt)
    else:
        mk = PFX + ("accent" if kind == 2 else "panel")
        B.poly(mk, [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        B.fbox(PFX + "mull", F, a + 0.1, b - 0.1, -d, -d + 0.05, zb + 0.9, zb + 1.5)


def _face(B, F, L, He, ei):
    fh = 3.7; z0 = 4.4
    nfl = max(1, int((He - z0 - 0.3) // fh))
    zs = [z0 + i * fh for i in range(nfl + 1)]
    if L < 2.0:
        B.poly(CON, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        return
    # ground floor: recessed glazed arcade behind piers
    m = 1.55
    n = max(1, int(L // m)); m = L / n
    B.poly(CON, [F.p(0, -1.6, 0.15), F.p(L, -1.6, 0.15), F.p(L, -1.6, 0.25), F.p(0, -1.6, 0.25)])
    B.poly("c_shopglass", [F.p(0, -1.6, 0.25), F.p(L, -1.6, 0.25), F.p(L, -1.6, z0 - 0.6), F.p(0, -1.6, z0 - 0.6)])
    B.poly(CON, [F.p(0, -1.6, z0 - 0.6), F.p(L, -1.6, z0 - 0.6), F.p(L, -1.6, z0), F.p(0, -1.6, z0)])
    B.poly(CON, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, -1.6, z0), F.p(0, -1.6, z0)])   # soffit
    for k in range(n + 1):
        s = min(L - 0.2, max(0.2, k * m))
        if k % 2 == 0 or k == n:
            B.fbox(CON, F, s - 0.2, s + 0.2, -1.6, 0.0, 0.0, z0)
        B.fbox(PFX + "mull", F, k * m - 0.03, k * m + 0.03, -1.6, -1.52, 0.25, z0 - 0.6)
    B.fbox(PFX + "mull", F, 0, L, -1.6, -1.5, 2.6, 2.68)
    # upper floors: module bays between columns, slab bands
    for i in range(nfl):
        zb = zs[i] + 0.55; zt = zs[i + 1] - 0.15
        B.poly(CON, [F.p(0, 0, zs[i]), F.p(L, 0, zs[i]), F.p(L, 0, zb), F.p(0, 0, zb)])
        B.poly(CON, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, zs[i + 1]), F.p(0, 0, zs[i + 1])])
        B.fbox(CON, F, 0, L, 0.0, 0.35, zs[i] - 0.05, zs[i] + 0.25)                         # slab edge band
        B.fbox(CON, F, 0, L, 0.0, 0.25, zb - 0.06, zb)                                      # sill ledge
        cur = 0.0
        for k in range(n):
            a = k * m + 0.14; b = (k + 1) * m - 0.14
            B.poly(CON, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            h = int(sc_site._h(f"{ei}-{i}-{k}") * 100) if hasattr(sc_site, "_h") else (k * 7 + i * 3) % 100
            kind = 0 if h < 74 else (1 if h < 94 else 2)
            _bay(B, F, a, b, zb, zt, kind)
            cur = b
        B.poly(CON, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
        for k in range(0, n + 1, 2):                                                         # column fins
            s = min(L - 0.12, max(0.12, k * m))
            B.fbox(CON, F, s - 0.12, s + 0.12, 0.0, 0.3, zs[i] + 0.25, zs[i + 1] - 0.05)
    zl = zs[-1]
    if He > zl + 1e-3:
        B.poly(CON, [F.p(0, 0, zl), F.p(L, 0, zl), F.p(L, 0, He), F.p(0, 0, He)])
    # parapet
    B.fbox(CON, F, -0.1, L + 0.1, -0.3, 0.12, He, He + 1.1)
    B.fbox(PFX + "metal", F, 0, L, -0.3, 0.14, He + 1.1, He + 1.16)


def _inside(P, x, y):
    n = len(P); c = False
    for i in range(n):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): c = not c
    return c


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    N = len(P)
    for i in range(N):
        a, b = P[i], P[(i + 1) % N]
        F, L = Frame.between(a, b)
        _face(B, F, L, He, i)
    B.prism("c_roofflat", P, He - 0.2, He + 0.05, top=True)
    # mechanical penthouse along long axis (set back)
    A = 0.0; cx = cy = 0.0
    for i in range(N):
        (x0, y0), (x1, y1) = P[i], P[(i + 1) % N]; c = x0 * y1 - x1 * y0
        A += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    cx /= 3 * A; cy /= 3 * A
    # long axis from longest edge
    best = max(range(N), key=lambda i: math.dist(P[i], P[(i + 1) % N]))
    a, b = P[best], P[(best + 1) % N]
    L = math.dist(a, b); tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L
    nx, ny = ty, -tx
    def q(s, d):
        return (cx + tx * s + nx * d, cy + ty * s + ny * d)
    hl, hw = min(11.0, L * 0.3), 2.6
    pent = [q(-hl, -hw), q(hl, -hw), q(hl, hw), q(-hl, hw)]
    if sc_site.area(pent) < 0: pent = pent[::-1]
    zt = max(He + 3.0, Ht)
    B.prism(CON, pent, He + 0.05, zt - 0.4)
    B.prism(PFX + "metal", [q(-hl - 0.15, -hw - 0.15), q(hl + 0.15, -hw - 0.15), q(hl + 0.15, hw + 0.15), q(-hl - 0.15, hw + 0.15)]
            if sc_site.area([q(-hl, -hw), q(hl, -hw), q(hl, hw), q(-hl, hw)]) > 0 else
            [q(-hl - 0.15, hw + 0.15), q(hl + 0.15, hw + 0.15), q(hl + 0.15, -hw - 0.15), q(-hl - 0.15, -hw - 0.15)], zt - 0.4, zt)
    # louvre bands on penthouse
    for sg in (-1, 1):
        for k in range(12):
            z = He + 1.0 + k * 0.18
            p1 = q(-hl * 0.8, sg * (hw + 0.02)); p2 = q(hl * 0.8, sg * (hw + 0.02))
            B.beam(PFX + "metal", (p1[0], p1[1], z), (p2[0], p2[1], z), w=0.06, h=0.03)
    # cooling units and exhaust stacks on remaining roof
    for s in (-(hl + 3.2), hl + 3.2):
        c = q(s, 0)
        ok = all(_inside(P, c[0] + ex, c[1] + ey) for ex in (-1.6, 1.6) for ey in (-1.6, 1.6))
        if ok:
            B.box(PFX + "metal", c[0] - 1.4, c[0] + 1.4, c[1] - 1.4, c[1] + 1.4, He + 0.05, He + 2.2)
            B.cyl(PFX + "mull", c[0], c[1], 1.0, He + 2.2, He + 2.5, seg=24)
    for s in (-hl * 0.5, hl * 0.5):
        c = q(s, 0)
        B.cyl(PFX + "metal", c[0], c[1], 0.35, zt, zt + 1.5, seg=16)
    # roof rails
    for k in range(-3, 4):
        p1 = q(k * hl / 3, -hw - 1.3); p2 = q(k * hl / 3, hw + 1.3)
        B.pipe(PFX + "metal", (p1[0], p1[1], He + 0.4), (p2[0], p2[1], He + 0.4), 0.05, seg=6)
