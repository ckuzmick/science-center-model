"""241-17: Harvard Biological Laboratories (1931, Coolidge Shepley Bulfinch & Abbott), 16 Divinity Avenue.
Large E/U-plan five-storey Art-Deco red-brick laboratory block around courtyards. Continuous brick piers rising the full
height between bays of tall steel multi-pane lab windows with recessed brick spandrels, limestone base course and sills,
the carved-brick animal frieze band (Katharine Lane Weems) below a stepped corbelled brick cornice, coped parapet,
limestone-framed entrances, flat roof with brick penthouses, fume-hood stacks and mechanical units."""
from sc_lib import *
import math, random
import sc_site

K = "b241_17_"
NF = 5
BAY = 3.3          # pier-to-pier module
PIER = 0.75        # pier width
PD = 0.18          # pier projection


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.34, 0.13, 0.08), rough=0.85)
    M[K + "spandrel"] = M.get("c_brick2") or mat_paint(K + "spandrel", (0.2, 0.08, 0.05), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.6, 0.57, 0.5))
    M[K + "frieze"] = mat_concrete(K + "frieze", (0.36, 0.16, 0.10), rough=0.85, stain=0.35, speck=0.1)
    M[K + "frame"] = mat_paint(K + "frame", (0.10, 0.11, 0.10), rough=0.4, metallic=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.10, 0.11, 0.10), rough=0.4, metallic=0.4)
    M[K + "door"] = mat_paint(K + "door", (0.20, 0.13, 0.07), rough=0.35, metallic=0.5)
    M[K + "roof"] = mat_membrane(K + "roof", (0.40, 0.40, 0.38))
    M[K + "mech"] = mat_paint(K + "mech", (0.6, 0.61, 0.6), rough=0.5, metallic=0.4)


def _window(B, F, a, b, zb, zt, W):
    d = 0.28
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; S = K + "frame"; dd = -d + 0.07
    B.fbox(S, F, a, b, -d, dd, zb, zb + t); B.fbox(S, F, a, b, -d, dd, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, dd, zb, zt); B.fbox(S, F, b - t, b, -d, dd, zb, zt)
    # steel sash: 3 lights wide, 4 high, with a heavier meeting rail at the hopper
    m = K + "muntin"
    for j in (1, 2):
        s = a + (b - a) * j / 3
        B.fbox(m, F, s - 0.018, s + 0.018, -d, dd - 0.02, zb, zt)
    for j in (1, 2, 3):
        z = zb + (zt - zb) * j / 4
        w = 0.035 if j == 2 else 0.016
        B.fbox(m, F, a, b, -d, dd - 0.02, z - w, z + w)
    B.fbox(K + "stone", F, a - 0.08, b + 0.08, -0.02, 0.08, zb - 0.12, zb)   # limestone sill


def _entry(B, F, c, W, zt):
    a, b = c - 1.2, c + 1.2; d = 0.9
    for s_ in (a, b):
        B.poly(K + "stone", [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(K + "stone", [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("g_curb", [F.p(a, 0, 0.02), F.p(a, -d, 0.02), F.p(b, -d, 0.02), F.p(b, 0, 0.02)])
    B.fbox(K + "door", F, a + 0.1, c - 0.01, -d, -d + 0.06, 0.02, 2.5)
    B.fbox(K + "door", F, c + 0.01, b - 0.1, -d, -d + 0.06, 0.02, 2.5)
    B.fbox("c_glass", F, a + 0.3, c - 0.3, -d + 0.05, -d + 0.07, 1.0, 2.2)
    B.fbox("c_glass", F, c + 0.3, b - 0.3, -d + 0.05, -d + 0.07, 1.0, 2.2)
    B.fbox(K + "frame", F, a, b, -d, -d + 0.08, 2.5, 2.62)
    B.fbox("c_glass", F, a, b, -d, -d + 0.03, 2.62, zt)
    for k in range(1, 4):
        s = a + (b - a) * k / 4
        B.fbox(K + "muntin", F, s - 0.03, s + 0.03, -d, -d + 0.07, 2.62, zt)
    # stepped limestone surround (Deco), plaque panel above, granite steps
    B.fbox(K + "stone", F, a - 0.45, a, 0.0, 0.25, 0.0, zt + 0.5)
    B.fbox(K + "stone", F, b, b + 0.45, 0.0, 0.25, 0.0, zt + 0.5)
    B.fbox(K + "stone", F, a - 0.45, b + 0.45, 0.0, 0.25, zt, zt + 0.5)
    B.fbox(K + "stone", F, a - 0.2, b + 0.2, 0.25, 0.32, zt + 0.08, zt + 0.42)
    B.fbox(K + "stone", F, a - 0.6, b + 0.6, 0.0, 0.25, zt + 0.5, zt + 0.62)
    for k in range(3):
        B.fbox("g_curb", F, a - 0.3 + 0.0 * k, b + 0.3, 0.0, 1.4 - 0.4 * k, 0.0, 0.15 * (k + 1) - 0.13)


def _plain(B, F, L, z0, z1, W):
    B.poly(W, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])


def _wall(B, F, L, He, W, door):
    ZB = 1.2                                       # limestone base
    ZF = He - 2.6                                  # frieze band bottom
    FG = (ZF - ZB) / NF
    B.fbox(K + "stone", F, -0.05, L + 0.05, 0.0, 0.08, 0.0, ZB)
    B.fbox(K + "stone", F, -0.05, L + 0.05, 0.0, 0.14, ZB - 0.12, ZB)
    n = int((L - 0.4) // BAY)
    if L < 3.0 or n < 1:
        _plain(B, F, L, ZB, He, W); _top(B, F, L, He, ZF, W)
        return
    margin = (L - n * BAY) / 2
    dbay = n // 2 if (door and n >= 3) else None
    ze = 3.4
    # brick ground behind the base course, edges and piers
    _plain(B, F, L, 0.0, ZB, W)
    starts = [margin + i * BAY for i in range(n + 1)]
    # end strips
    _plain(B, F, margin, ZB, ZF, W)
    B.poly(W, [F.p(starts[-1], 0, ZB), F.p(L, 0, ZB), F.p(L, 0, ZF), F.p(starts[-1], 0, ZF)])
    for i in range(n):
        s0 = starts[i]; s1 = starts[i + 1]
        a = s0 + PIER / 2; b = s1 - PIER / 2           # bay between pier half-widths
        # pier face (left half handled by each bay's left side): full-height pier boxes at each pier line
        B.poly(W, [F.p(s0, 0, ZB), F.p(a, 0, ZB), F.p(a, 0, ZF), F.p(s0, 0, ZF)])
        B.poly(W, [F.p(b, 0, ZB), F.p(s1, 0, ZB), F.p(s1, 0, ZF), F.p(b, 0, ZF)])
        # recessed bay: spandrels set back 0.1
        rd = -0.1
        for s_ in (a, b):
            B.poly(W, [F.p(s_, 0, ZB), F.p(s_, rd, ZB), F.p(s_, rd, ZF), F.p(s_, 0, ZF)])
        BF = Frame(*F.p(0, rd, 0)[:2], *F.t)
        wa, wb = a + 0.12, b - 0.12
        for k in range(NF):
            z0 = ZB + k * FG; zb = z0 + 0.75; zt = z0 + FG - 0.45
            if i == dbay and k == 0:
                c = (a + b) / 2
                B.poly(W, [BF.p(a, 0, z0), BF.p(c - 1.2, 0, z0), BF.p(c - 1.2, 0, ze), BF.p(a, 0, ze)])
                B.poly(W, [BF.p(c + 1.2, 0, z0), BF.p(b, 0, z0), BF.p(b, 0, ze), BF.p(c + 1.2, 0, ze)])
                B.poly(W, [BF.p(a, 0, ze), BF.p(b, 0, ze), BF.p(b, 0, z0 + FG), BF.p(a, 0, z0 + FG)])
                _entry(B, BF, c, W, ze)
                continue
            sp = K + "spandrel"
            B.poly(sp, [BF.p(a, 0, z0), BF.p(b, 0, z0), BF.p(b, 0, zb), BF.p(a, 0, zb)])
            B.poly(W, [BF.p(a, 0, zt), BF.p(b, 0, zt), BF.p(b, 0, z0 + FG), BF.p(a, 0, z0 + FG)])
            B.poly(W, [BF.p(a, 0, zb), BF.p(wa, 0, zb), BF.p(wa, 0, zt), BF.p(a, 0, zt)])
            B.poly(W, [BF.p(wb, 0, zb), BF.p(b, 0, zb), BF.p(b, 0, zt), BF.p(wb, 0, zt)])
            _window(B, BF, wa, wb, zb, zt, W)
            # Deco spandrel: projecting soldier-course panel with diamond-ish header
            B.fbox(sp, BF, a + 0.25, b - 0.25, 0.0, 0.04, z0 + 0.15, zb - 0.25)
        # bay head at frieze: stepped corbel
        B.fbox(W, BF, a, b, 0.0, 0.05, ZF - 0.25, ZF)
    # pier projections
    for s in starts:
        p0, p1 = max(0, s - PIER / 2), min(L, s + PIER / 2)
        B.fbox(W, F, p0, p1, 0.0, PD, ZB, ZF + 0.3)
        B.fbox(K + "stone", F, p0 - 0.02, p1 + 0.02, 0.0, PD + 0.03, ZF + 0.3, ZF + 0.45)   # pier cap
    _top(B, F, L, He, ZF, W)


def _top(B, F, L, He, ZF, W):
    # frieze band of carved brick animal panels, stepped corbel cornice, parapet with coping
    _plain(B, F, L, ZF, He + 1.1, W)
    B.fbox(K + "stone", F, -0.03, L + 0.03, 0.0, 0.1, ZF, ZF + 0.12)
    B.fbox(K + "stone", F, -0.03, L + 0.03, 0.0, 0.1, ZF + 1.45, ZF + 1.57)
    np_ = int(L // 2.2)
    for j in range(np_):
        s = (L - np_ * 2.2) / 2 + j * 2.2
        B.fbox(K + "frieze", F, s + 0.25, s + 1.95, 0.0, 0.06, ZF + 0.25, ZF + 1.35)
        B.fbox(K + "frieze", F, s + 0.6, s + 1.6, 0.06, 0.11, ZF + 0.45, ZF + 1.05)   # relief figure mass
        B.fbox(K + "frieze", F, s + 0.75, s + 1.1, 0.06, 0.1, ZF + 1.05, ZF + 1.2)
    for k, (z, dd) in enumerate(((He - 0.75, 0.06), (He - 0.55, 0.12), (He - 0.35, 0.18))):
        B.fbox(W, F, -0.02, L + 0.02, 0.0, dd, z, z + 0.2)
    zp = He + 1.1
    B.poly(W, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, zp), F.p(L, -0.3, zp)])
    B.fbox(K + "stone", F, -0.05, L + 0.05, -0.36, 0.08, zp, zp + 0.14)


def _house(B, cx, cy, w, l, z0, z1, ang, W, mat_roof, coping=True):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-w, -l), (w, -l), (w, l), (-w, l))]
    B.prism(W, pts, z0, z1, cap_m=mat_roof)
    if coping:
        B.prism(K + "stone", [(cx + (c * u - s * v) * 1.0, cy + (s * u + c * v) * 1.0)
                              for u, v in ((-w - .1, -l - .1), (w + .1, -l - .1), (w + .1, l + .1), (-w - .1, l + .1))], z1, z1 + 0.15)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("241-17")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    order = sorted(range(n), key=lambda i: -lens[i])
    doors = set(order[:4])
    sc_site.cap(B, K + "roof", P, [], He + 0.02)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i in doors)
    # rooftop penthouses, mechanical units, fume stacks
    ang = 0.0
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    placed = 0
    for x, y in [(130, 140), (195, 140), (130, 235), (195, 232), (130, 205), (130, 170), (160, 233), (160, 145)]:
        if not all(sc_site._pip(x + dx, y + dy, P) for dx in (-4, 0, 4) for dy in (-4, 0, 4)): continue
        if placed < 4:
            _house(B, x, y, 3.2, 2.4, He, Ht - 0.2, ang, W, K + "roof")
        else:
            _house(B, x, y, 2.0, 1.2, He, He + 1.8, ang, K + "mech", K + "mech", coping=False)
            for k in range(3):
                B.cyl(K + "mech", x - 1.2 + 1.2 * k, y, 0.42, He + 1.8, He + 2.1, seg=14)
        placed += 1
    for i in range(40):
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if all(sc_site._pip(x + dx, y + dy, P) for dx in (-1, 1) for dy in (-1, 1)):
            h = rnd.uniform(1.5, 3.2)
            B.cyl(K + "mech", x, y, 0.18, He, He + h, seg=10)
            B.cyl(K + "mech", x, y, 0.28, He + h, He + h + 0.12, seg=10)
