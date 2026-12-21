"""438-1: Winthrop House - Standish/Gore Hall wing (1913-14, Shepley Rutan & Coolidge, neo-Georgian), along the river.
Long bent five-storey bar of red Flemish-bond brick on a granite water table, limestone belt course over the ground
floor, white 6-over-6 double-hung sash with stone sills and splayed brick flat arches with keystones, pedimented
limestone entrances, modillioned white wooden cornice, steep slate hipped roof with dormers and brick chimneys."""
from sc_lib import *
import sc_site
import random

WALL = "c_brick2"
STONE = "c_lime"
FG, FH = 4.0, 3.6


def materials(M):
    M["b438_1_sash"] = mat_paint("b438_1_sash", (0.86, 0.85, 0.81), rough=0.45, dirt=0.15)
    M["b438_1_muntin"] = mat_paint("b438_1_muntin", (0.88, 0.87, 0.83), rough=0.45, dirt=0.1)
    M["b438_1_cornice"] = mat_paint("b438_1_cornice", (0.84, 0.83, 0.79), rough=0.5, dirt=0.25)
    M["b438_1_modillion"] = mat_paint("b438_1_modillion", (0.84, 0.83, 0.79), rough=0.5, dirt=0.25)
    M["b438_1_arch"] = mat_paint("b438_1_arch", (0.30, 0.10, 0.07), rough=0.85, dirt=0.3)
    M["b438_1_door"] = mat_paint("b438_1_door", (0.05, 0.08, 0.06), rough=0.4)
    M["b438_1_gutter"] = mat_paint("b438_1_gutter", (0.25, 0.38, 0.33), rough=0.5, metallic=0.6)


def _ring(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _window(B, F, a, b, zb, zt, top=False):
    d = 0.24
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(STONE, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm, t = "b438_1_sash", 0.07
    B.fbox(fm, F, a, b, -d, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d, -d + 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(fm, F, a, b, -d + 0.02, -d + 0.09, zm - 0.04, zm + 0.04)                        # meeting rail
    mu = "b438_1_muntin"                                                                   # 6-over-6 muntins
    for k in (1, 2):
        s = a + (b - a) * k / 3
        B.fbox(mu, F, s - 0.015, s + 0.015, -d + 0.01, -d + 0.05, zb, zt)
    for zz in ((zb + zm) / 2, (zm + zt) / 2):
        B.fbox(mu, F, a, b, -d + 0.01, -d + 0.05, zz - 0.015, zz + 0.015)
    B.fbox(STONE, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.1, zb)                           # stone sill
    if not top:                                                                            # splayed flat arch + keystone
        B.poly("b438_1_arch", [F.p(a - 0.18, 0.02, zt + 0.38), F.p(a, 0.02, zt), F.p(b, 0.02, zt), F.p(b + 0.18, 0.02, zt + 0.38)])
        c = (a + b) / 2
        B.fbox(STONE, F, c - 0.13, c + 0.13, 0.0, 0.05, zt - 0.02, zt + 0.42)


def _entrance(B, F, c):
    dw = 1.5
    B.fbox("b438_1_door", F, c - dw / 2, c + dw / 2, -0.06, 0.0, 0.5, 2.9)
    B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.05, 0.01, 2.95, 3.45)
    for k in (1,):
        B.fbox("b438_1_muntin", F, c - 0.02, c + 0.02, 0.0, 0.03, 0.5, 3.45)
    for sg in (-1, 1):                                                                      # pilasters
        x = c + sg * (dw / 2 + 0.2)
        B.fbox(STONE, F, x - 0.22, x + 0.22, 0.0, 0.22, 0.5, 3.6)
        B.fbox(STONE, F, x - 0.28, x + 0.28, 0.0, 0.28, 0.5, 0.8)
        B.fbox(STONE, F, x - 0.28, x + 0.28, 0.0, 0.28, 3.5, 3.65)
    B.fbox(STONE, F, c - dw / 2 - 0.6, c + dw / 2 + 0.6, 0.0, 0.4, 3.65, 4.0)               # entablature
    w = dw / 2 + 0.7                                                                        # triangular pediment
    B.hexa(STONE, [F.p(c - w, 0.0, 4.0), F.p(c + w, 0.0, 4.0), F.p(c + w, 0.45, 4.0), F.p(c - w, 0.45, 4.0),
                   F.p(c - 0.01, 0.0, 4.75), F.p(c + 0.01, 0.0, 4.75), F.p(c + 0.01, 0.45, 4.75), F.p(c - 0.01, 0.45, 4.75)])
    for k in range(3):
        B.fbox("g_curb", F, c - dw / 2 - 0.6, c + dw / 2 + 0.6, 0.0, 0.4 * (3 - k) + 0.3, 0.17 * k, 0.17 * (k + 1))


def _wall(B, F, L, He, entrance):
    rows = [(0.9, 3.15)] + [(FG + i * FH + 0.85, FG + i * FH + 2.75) for i in range(4)]
    bay, ww = 2.9, 1.25
    n = int((L - 0.8) // bay)
    if n < 1:
        B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
    else:
        m = (L - n * bay) / 2
        door = n // 2 if entrance and n >= 5 else None
        cols = [(m + i * bay + (bay - ww) / 2, m + i * bay + (bay + ww) / 2, i) for i in range(n)]
        zs = [0.0]
        for zb, zt in rows: zs += [zb, zt]
        zs.append(He)
        for j in range(0, len(zs) - 1, 2):
            B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
        for ri, (zb, zt) in enumerate(rows):
            cur = 0.0
            for a, b, i in cols:
                if ri == 0 and i == door:
                    continue
                B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                _window(B, F, a, b, zb, zt, top=(ri == 4)); cur = b
            B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
        if door is not None:
            _entrance(B, F, m + door * bay + bay / 2)
    B.fbox("g_curb", F, -0.06, L + 0.06, 0.0, 0.09, 0.0, 0.75)                               # granite water table
    B.fbox(STONE, F, -0.05, L + 0.05, 0.0, 0.08, FG - 0.25, FG + 0.1)                       # belt course
    B.fbox(STONE, F, -0.04, L + 0.04, 0.0, 0.05, FG + 3 * FH + 0.3, FG + 3 * FH + 0.45)      # sill course top floor
    # modillioned cornice
    B.fbox("b438_1_cornice", F, -0.1, L + 0.1, 0.0, 0.12, He - 0.75, He - 0.45)            # frieze/architrave
    B.fbox("b438_1_cornice", F, -0.25, L + 0.25, 0.0, 0.32, He - 0.45, He - 0.3)
    B.fbox("b438_1_cornice", F, -0.45, L + 0.45, 0.0, 0.72, He - 0.18, He)                  # corona
    B.fbox("b438_1_gutter", F, -0.45, L + 0.45, 0.66, 0.78, He, He + 0.14)
    k = 0.25
    while k < L - 0.2:
        B.fbox("b438_1_modillion", F, k, k + 0.12, 0.3, 0.68, He - 0.3, He - 0.18); k += 0.55


def _roof(B, ring, z, rise, pitch):
    """Hipped roof by mitred inward offset of the eave ring: slate slopes up to a flat-topped ridge deck."""
    tn = math.tan(math.radians(pitch))
    t = min(5.2, rise / tn)
    n = len(ring); inner = []
    for i in range(n):
        a, b, c = ring[i - 1], ring[i], ring[(i + 1) % n]
        def nrm(p, q):
            dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1
            return (-dy / L, dx / L)                                                 # inward normal (CCW ring)
        n1, n2 = nrm(a, b), nrm(b, c)
        mx, my = n1[0] + n2[0], n1[1] + n2[1]; ml = math.hypot(mx, my) or 1
        cosh = max(0.35, (mx * n1[0] + my * n1[1]) / ml)
        k = t / cosh
        inner.append((b[0] + mx / ml * k, b[1] + my / ml * k))
    zt = z + t * tn
    for i in range(n):
        j = (i + 1) % n
        B.poly("c_slate", [(*ring[i], z), (*ring[j], z), (*inner[j], zt), (*inner[i], zt)])
    sc_site.cap(B, "c_slate", inner, [], zt)
    sc_site.cap(B, "c_slate", ring, [], z - 0.01)
    return t


def build(B, r, P, He, Ht):
    ring = _ring(sc_site.simplify(P, tol=0.8))
    rnd = random.Random(4381)
    n = len(ring)
    edges = []
    for i in range(n):
        F, L = Frame.between(ring[i], ring[(i + 1) % n])
        if L < 0.05: continue
        edges.append((L, F))
    longest = sorted(e[0] for e in edges)[-3:] if edges else []
    for L, F in edges:
        _wall(B, F, L, He, entrance=(L in longest and L > 18))
    t = _roof(B, ring, He + 0.02, Ht - He, 52.0)
    for L, F in edges:
        sc_site.dormers(B, F, L, He + 0.02, t, WALL, "brick", rnd, pitch=52.0)
    # chimneys: pairs on long walls, rising from the slope near the ridge
    for L, F in edges:
        if L < 20: continue
        for fr in ((0.5,) if L < 45 else (0.25, 0.75)):
            x, y, _ = F.p(L * fr, -max(1.0, t - 1.2), 0)
            if sc_site._pip(x, y, ring):
                ang = math.atan2(F.t[1], F.t[0])
                sc_site.chimney(B, x, y, He, Ht + 1.2, WALL, ang)
