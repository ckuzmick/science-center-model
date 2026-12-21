"""401-10: Neo-Georgian Harvard river-house residential wing (Lowell/Mather area, Coolidge Shepley Bulfinch & Abbott idiom).
Red Harvard brick, limestone water table / belt course / sills / keystoned flat arches, white 6-over-6 sash with muntins,
white modillioned cornice, slate hip roof with shed dormers, brick chimneys and a white octagonal cupola."""
from sc_lib import *
import sc_site
import math

WALL = "c_brick1"
LIME = "c_lime"
PFX = "b401_10_"


def materials(M):
    M[PFX + "sash"] = mat_paint(PFX + "sash", (0.90, 0.89, 0.85), rough=0.4)
    M[PFX + "muntin"] = mat_paint(PFX + "muntin", (0.90, 0.89, 0.85), rough=0.4)
    M[PFX + "cornice"] = mat_paint(PFX + "cornice", (0.88, 0.87, 0.83), rough=0.45)
    M[PFX + "modillion"] = mat_paint(PFX + "modillion", (0.88, 0.87, 0.83), rough=0.45)
    M[PFX + "door"] = mat_paint(PFX + "door", (0.05, 0.09, 0.06), rough=0.3)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.05, 0.045, 0.04))


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _window(B, F, a, b, zb, zt):
    d = 0.28
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(LIME, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm = PFX + "sash"; t = 0.07
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(fm, F, a, b, -d, -d + 0.09, zm - 0.04, zm + 0.04)
    mm = PFX + "muntin"
    for k in (1, 2):
        s = a + (b - a) * k / 3
        B.fbox(mm, F, s - 0.012, s + 0.012, -d + 0.01, -d + 0.04, zb, zt)
    for h0, h1 in ((zb, zm), (zm, zt)):
        z = (h0 + h1) / 2
        B.fbox(mm, F, a, b, -d + 0.01, -d + 0.04, z - 0.012, z + 0.012)
    B.fbox(PFX + "interior", F, a, b, -d - 0.7, -d - 0.65, zb, zt)
    B.fbox(LIME, F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.12, zb)                      # sill
    B.fbox(LIME, F, a - 0.18, b + 0.18, -0.01, 0.04, zt, zt + 0.36)                    # flat arch
    B.fbox(LIME, F, (a + b) / 2 - 0.12, (a + b) / 2 + 0.12, 0.0, 0.07, zt - 0.04, zt + 0.44)


def _door(B, F, c, z0=0.0):
    dw = 1.3
    B.fbox(PFX + "door", F, c - dw / 2, c + dw / 2, -0.25, -0.18, 0.45, 2.85)
    for s_ in (c - dw / 2, c + dw / 2):
        B.poly(WALL, [F.p(s_, 0, 0.45), F.p(s_, -0.25, 0.45), F.p(s_, -0.25, 3.5), F.p(s_, 0, 3.5)])
    B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.24, -0.2, 2.9, 3.5)
    B.fbox(PFX + "sash", F, c - dw / 2, c + dw / 2, -0.24, -0.17, 2.85, 2.92)
    B.fbox(LIME, F, c - dw / 2 - 0.4, c - dw / 2, 0.0, 0.18, 0.45, 3.6)                 # pilasters
    B.fbox(LIME, F, c + dw / 2, c + dw / 2 + 0.4, 0.0, 0.18, 0.45, 3.6)
    B.fbox(LIME, F, c - dw / 2 - 0.55, c + dw / 2 + 0.55, 0.0, 0.3, 3.6, 3.95)          # entablature
    B.fbox(PFX + "cornice", F, c - dw / 2 - 0.7, c + dw / 2 + 0.7, 0.0, 0.45, 3.95, 4.1)
    for k in range(3):
        B.fbox("g_curb", F, c - dw / 2 - 0.5, c + dw / 2 + 0.5, 0.0, 0.35 * (3 - k), 0.15 * k, 0.15 * (k + 1))


def _wall(B, F, L, cols, rows, door, z0, z1):
    zs = [z0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(z1)
    for j in range(0, len(zs) - 1, 2):
        if zs[j + 1] > zs[j] + 1e-3:
            if j == 0 and door is not None:
                c = door; dw = 0.65
                B.poly(WALL, [F.p(0, 0, zs[0]), F.p(c - dw, 0, zs[0]), F.p(c - dw, 0, zs[1]), F.p(0, 0, zs[1])])
                B.poly(WALL, [F.p(c + dw, 0, zs[0]), F.p(L, 0, zs[0]), F.p(L, 0, zs[1]), F.p(c + dw, 0, zs[1])])
                B.poly(WALL, [F.p(c - dw, 0, 3.5), F.p(c + dw, 0, 3.5), F.p(c + dw, 0, zs[1]), F.p(c - dw, 0, zs[1])])
                B.poly(WALL, [F.p(c - dw, -0.25, 3.5), F.p(c + dw, -0.25, 3.5), F.p(c + dw, 0, 3.5), F.p(c - dw, 0, 3.5)][::-1])
            else:
                B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for a, b in cols:
            if ri == 0 and door is not None and a < door < b:
                continue
            if a > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt); cur = b
        if L > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])


def _pip(x, y, P):
    c = False; n = len(P)
    for i in range(n):
        x1, y1 = P[i]; x2, y2 = P[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c


def _roof(B, P, z, t, pitch):
    """Slate hipped roof slopes rising to a flat lead deck: one mitred inset ring (robust on this jogged plan)."""
    n = len(P); h = t * math.tan(math.radians(pitch)); Q = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1 = (b[0] - a[0], b[1] - a[1]); l1 = math.hypot(*e1) or 1; e2 = (c[0] - b[0], c[1] - b[1]); l2 = math.hypot(*e2) or 1
        n1 = (-e1[1] / l1, e1[0] / l1); n2 = (-e2[1] / l2, e2[0] / l2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]; bl = math.hypot(bx, by)
        if bl < 1e-6: bx, by, bl = n1[0], n1[1], 1.0
        bx /= bl; by /= bl
        k = t / max(0.35, bx * n1[0] + by * n1[1])
        k = min(k, 2.2 * t)
        Q.append((b[0] + bx * k, b[1] + by * k))
    for i in range(n):
        j = (i + 1) % n
        B.poly("c_slate", [(P[i][0], P[i][1], z), (P[j][0], P[j][1], z), (Q[j][0], Q[j][1], z + h), (Q[i][0], Q[i][1], z + h)])
    sc_site.cap(B, "c_slate", Q, [], z + h)
    return t


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify(r["p"], tol=0.6))
    n = len(P)
    fg = 4.2; fh = 3.3
    rows = [(1.3, 3.5)]
    z = fg
    while z + fh <= He - 0.9:
        rows.append((z + 0.8, z + 0.8 + 2.0)); z += fh
    bay, ww = 2.9, 1.2
    edges = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.02: edges.append((i, F, L))
    longest = sorted(edges, key=lambda e: -e[2])[:3]
    lids = set(e[0] for e in longest)
    for (i, F, L) in edges:
        if L < 1.9: cols = []
        elif L < 4.0:
            w = min(ww, L - 0.7); cols = [(L / 2 - w / 2, L / 2 + w / 2)]
        else:
            nb = max(1, int((L - 0.8) // bay)); m = (L - nb * bay) / 2
            cols = [(m + k * bay + (bay - ww) / 2, m + k * bay + (bay + ww) / 2) for k in range(nb)]
        door = None
        if i in lids and len(cols) >= 5:
            k = len(cols) // 2; door = (cols[k][0] + cols[k][1]) / 2
        _wall(B, F, L, cols, rows, door, 0.0, He)
        if door is not None: _door(B, F, door)
        e = 0.03 if L > 1.0 else 0.0
        B.fbox("g_curb", F, -e, L + e, 0.0, 0.1, 0.0, 0.9)                        # granite base
        B.fbox(LIME, F, -e, L + e, 0.0, 0.14, 0.9, 1.02)
        B.fbox(LIME, F, -e, L + e, 0.0, 0.1, fg - 0.3, fg)                         # belt course
        cm = PFX + "cornice"
        B.fbox(cm, F, -e, L + e, 0.0, 0.1, He - 0.9, He - 0.6)
        B.fbox(cm, F, -e * 2, L + e * 2, 0.0, 0.25, He - 0.6, He - 0.45)
        B.fbox(cm, F, -e * 3, L + e * 3, 0.0, 0.6, He - 0.3, He - 0.12)
        B.fbox(cm, F, -e * 4, L + e * 4, 0.0, 0.7, He - 0.12, He)
        if L > 0.9:
            nbk = int(L / 0.55)
            for k in range(nbk):
                s = (k + 0.5) * L / nbk
                B.fbox(PFX + "modillion", F, s - 0.06, s + 0.06, 0.25, 0.58, He - 0.45, He - 0.3)
        # brick quoins at corners
    # roof
    rise = max(2.0, Ht - He - 4.0)
    Pr = _ccw(sc_site.simplify(r["p"], tol=1.5))
    t = _roof(B, Pr, He - 0.02, 3.2, 50.0)
    for (i, F, L) in edges:
        if L > 10: sc_site.dormers(B, F, L, He, t, WALL, "brick", __import__("random").Random(i), pitch=50.0)
    # chimneys at alternating long-edge inset points
    zr = He + t * math.tan(math.radians(50.0))
    for (i, F, L) in edges:
        if L < 14: continue
        for s in (L * 0.2, L * 0.8):
            x, y, _ = F.p(s, -max(0.8, t * 0.5), 0)
            if _pip(x, y, P): sc_site.chimney(B, x, y, He, zr + 1.6, WALL, ang=math.atan2(F.t[1], F.t[0]))
    # octagonal white cupola on the ridge near the middle of the longest edge
    (i, F, L) = longest[0]
    x, y, _ = F.p(L / 2, -t if t > 0.5 else -3.0, 0)
    if _pip(x, y, P):
        z0 = zr - 0.2; cm = PFX + "cornice"
        B.box(cm, x - 1.6, x + 1.6, y - 1.6, y + 1.6, z0, z0 + 1.8)
        B.box(cm, x - 1.8, x + 1.8, y - 1.8, y + 1.8, z0 + 1.8, z0 + 2.05)
        zt = max(z0 + 6.0, Ht - 2.2)
        B.cyl(cm, x, y, 1.25, z0 + 2.05, zt - 0.6, seg=8)
        for k in range(8):
            a = (k + 0.5) * math.pi / 4
            B.box("c_glass", x + 1.27 * math.cos(a) - 0.25, x + 1.27 * math.cos(a) + 0.25, y + 1.27 * math.sin(a) - 0.25, y + 1.27 * math.sin(a) + 0.25, z0 + 2.6, zt - 1.2)
        B.cyl(cm, x, y, 1.45, zt - 0.6, zt - 0.4, seg=8)
        B.cyl("c_copper", x, y, 1.4, zt - 0.4, Ht - 0.6, seg=8, r_top=0.15)
        B.pipe("c_copper", (x, y, Ht - 0.6), (x, y, Ht), 0.04, seg=6)
