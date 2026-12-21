"""489-18: Mather House low-rise (1970, Shepley Bulfinch Richardson & Abbott), Cowperthwaite St / Memorial Drive.
Brutalist precast-concrete residential block: board-marked precast panels, every floor expressed by a projecting
slab band, closely-spaced full-height precast fins framing deep-set dark-bronze aluminium windows (fixed light over
an operable hopper), a recessed glazed ground storey behind concrete piers, heavy fascia/parapet, flat membrane roof
with stair/elevator bulkheads, mechanical units and vent stacks."""
from sc_lib import *
import math, random
import sc_site

K = "b489_18_"
BAY = 2.6
FIN = 0.32
FIN_D = 0.45
G = 4.2            # ground storey
FL = 2.85          # typical floor


def materials(M):
    M[K + "conc"] = mat_concrete(K + "conc", (0.46, 0.44, 0.40), joint_u=BAY, joint_v=FL, rough=0.85, stain=0.45, speck=0.15)
    M[K + "fin"] = mat_concrete(K + "fin", (0.50, 0.48, 0.44), rough=0.85, stain=0.4, speck=0.12)
    M[K + "band"] = mat_concrete(K + "band", (0.42, 0.40, 0.37), rough=0.85, stain=0.5, speck=0.12)
    M[K + "frame"] = mat_paint(K + "frame", (0.09, 0.07, 0.05), rough=0.4, metallic=0.6)
    M[K + "mullion"] = mat_paint(K + "mullion", (0.09, 0.07, 0.05), rough=0.4, metallic=0.6)
    M[K + "door"] = mat_paint(K + "door", (0.12, 0.09, 0.06), rough=0.35, metallic=0.6)
    M[K + "roof"] = mat_membrane(K + "roof", (0.42, 0.42, 0.40))
    M[K + "mech"] = mat_paint(K + "mech", (0.62, 0.63, 0.62), rough=0.5, metallic=0.4)


def _quad(B, m, F, a, b, z0, z1, d=0.0):
    B.poly(m, [F.p(a, d, z0), F.p(b, d, z0), F.p(b, d, z1), F.p(a, d, z1)])


def _window(B, F, a, b, zb, zt, W):
    """Deep reveal opening a..b, zb..zt in wall plane d=0."""
    d = 0.34
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)][::(1 if s_ == a else -1)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "band", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    _quad(B, "c_glass", F, a, b, zb, zt, -d)
    t = 0.06; S = K + "frame"; d1 = -d + 0.08
    B.fbox(S, F, a, b, -d, d1, zb, zb + t); B.fbox(S, F, a, b, -d, d1, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, d1, zb, zt); B.fbox(S, F, b - t, b, -d, d1, zb, zt)
    zh = zb + (zt - zb) * 0.3
    B.fbox(K + "mullion", F, a, b, -d, d1 + 0.01, zh - 0.035, zh + 0.035)        # hopper transom
    if b - a > 1.4:
        c = (a + b) / 2
        B.fbox(K + "mullion", F, c - 0.03, c + 0.03, -d, d1 + 0.01, zb, zt)


def _wall(B, F, L, He, door, rnd):
    W = K + "conc"
    nf = max(1, int((He - G - 1.4) // FL))
    zr = G + nf * FL                                   # top of last floor
    n = int(L // BAY)
    if n < 1:
        _quad(B, W, F, 0, L, 0, He + 1.2)
        return
    m = (L - n * BAY) / 2
    # end strips full height
    _quad(B, W, F, 0, m, 0, He); _quad(B, W, F, L - m, L, 0, He)
    dbay = n // 2 if door else -1
    for i in range(n):
        s0 = m + i * BAY; s1 = s0 + BAY
        a = s0 + FIN / 2 + 0.12; b = s1 - FIN / 2 - 0.12
        # ground storey: recessed glazed wall behind piers
        rd = -1.6
        RF = Frame(*F.p(0, rd, 0)[:2], *F.t)
        for s_ in (s0, s1):
            pass
        B.poly(W, [F.p(s0, 0, G), F.p(s1, 0, G), F.p(s1, rd, G), F.p(s0, rd, G)][::-1])  # soffit
        _quad(B, W, RF, s0, s1, G - 0.5, G)
        if i == dbay:
            B.fbox(K + "door", RF, s0 + 0.15, s1 - 0.15, 0, 0.06, 0.0, 0.05)
            B.fbox(K + "frame", RF, s0 + 0.1, s1 - 0.1, 0, 0.08, 2.45, 2.55)
            for s_ in (s0 + 0.1, (s0 + s1) / 2 - 0.04, s1 - 0.18):
                B.fbox(K + "frame", RF, s_, s_ + 0.08, 0, 0.08, 0, G - 0.5)
            _quad(B, "c_glass", RF, s0 + 0.1, s1 - 0.1, 0.0, G - 0.5, -0.02)
            B.fbox(K + "door", RF, (s0 + s1) / 2 - 0.5, (s0 + s1) / 2 + 0.5, 0.0, 0.1, 2.0, 2.05)  # push bar
            B.fbox("g_curb", F, s0 - 0.3, s1 + 0.3, rd, 0.4, 0.0, 0.12)
        else:
            B.fbox(K + "band", RF, s0, s1, 0, 0.1, 0.0, 0.7)
            _quad(B, "c_glass", RF, s0, s1, 0.7, G - 0.5, 0.0)
            B.fbox(K + "frame", RF, s0, s1, 0, 0.07, 0.7, 0.78)
            B.fbox(K + "frame", RF, s0, s1, 0, 0.07, G - 0.58, G - 0.5)
            B.fbox(K + "mullion", RF, (s0 + s1) / 2 - 0.03, (s0 + s1) / 2 + 0.03, 0, 0.07, 0.7, G - 0.5)
        # upper floors
        for k in range(nf):
            z0 = G + k * FL; zb = z0 + 0.95 + (0.0 if k % 2 == 0 else 0.0); zt = z0 + FL - 0.35
            _quad(B, W, F, s0, s1, z0, zb); _quad(B, W, F, s0, s1, zt, z0 + FL)
            _quad(B, W, F, s0, a, zb, zt); _quad(B, W, F, b, s1, zb, zt)
            _window(B, F, a, b, zb, zt, W)
        _quad(B, W, F, s0, s1, zr, He)
    # fins: full-height precast piers at each bay line, standing on the ground
    for i in range(n + 1):
        s = m + i * BAY
        B.fbox(K + "fin", F, s - FIN / 2, s + FIN / 2, -1.6 if 0 < i < n else 0.0, FIN_D, 0.0, He - 0.2)
    # floor slab bands
    for k in range(nf + 1):
        z = G + k * FL
        B.fbox(K + "band", F, -0.05, L + 0.05, 0.0, FIN_D + 0.08, z - 0.28, z)
    # heavy fascia + parapet
    B.fbox(K + "band", F, -0.1, L + 0.1, 0.0, FIN_D + 0.2, He - 0.2, He + 1.2)
    _quad(B, W, F, L, 0, He, He + 1.0, -0.3)
    B.fbox(K + "band", F, -0.1, L + 0.1, -0.4, FIN_D + 0.2, He + 1.2, He + 1.3)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    rnd = random.Random("489-18")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    doors = set(sorted(range(n), key=lambda i: -lens[i])[:3])
    sc_site.cap(B, K + "roof", P, [], He + 0.02)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, i in doors, rnd)
    # rooftop: bulkheads, mech units, stacks
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    def inside(x, y, rr):
        return all(sc_site._pip(x + dx, y + dy, P) for dx in (-rr, 0, rr) for dy in (-rr, 0, rr))
    placed = 0
    for t in range(400):
        if placed >= 7: break
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if not inside(x, y, 6): continue
        if placed < 3:
            w, l, h = 3.5, 2.6, 3.2
            B.prism(K + "conc", [(x - w, y - l), (x + w, y - l), (x + w, y + l), (x - w, y + l)], He, He + h, cap_m=K + "roof")
            B.box(K + "band", x - w - 0.1, x + w + 0.1, y - l - 0.1, y + l + 0.1, He + h, He + h + 0.25)
            B.box(K + "door", x - 0.5, x + 0.5, y - l - 0.04, y - l, He, He + 2.1)
        else:
            B.box(K + "mech", x - 2.0, x + 2.0, y - 1.1, y + 1.1, He, He + 1.7)
            for k in range(2):
                B.cyl(K + "mech", x - 1.0 + 2.0 * k, y, 0.5, He + 1.7, He + 2.0, seg=16)
        placed += 1
    for i in range(30):
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        if inside(x, y, 2):
            h = rnd.uniform(0.8, 1.8)
            B.cyl(K + "mech", x, y, 0.12, He, He + h, seg=10)
            B.cyl(K + "mech", x, y, 0.2, He + h, He + h + 0.1, seg=10)
