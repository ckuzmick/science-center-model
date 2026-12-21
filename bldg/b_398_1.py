"""398-1: Harvard Kennedy School brick block (JFK St / Eliot St, near Winthrop House).
Late-20th-c. neo-Georgian red brick, punched double-hung windows with limestone sills/lintels/keystones,
granite base, limestone belt courses, dark metal cornice with modillions, brick parapet, flat roof with
bulkheads, chimneys and mechanical units; stone-framed entrance with steps facing the street."""
from sc_lib import *
import sc_site

WALL = "c_brick2"
LIME = "c_lime"
PFX = "b398_1_"


def materials(M):
    M[PFX + "sash"] = mat_paint(PFX + "sash", (0.86, 0.84, 0.78), rough=0.4)
    M[PFX + "cornice"] = mat_paint(PFX + "cornice", (0.30, 0.24, 0.18), rough=0.5, metallic=0.2)
    M[PFX + "door"] = mat_paint(PFX + "door", (0.18, 0.08, 0.05), rough=0.35)
    M[PFX + "metal"] = mat_paint(PFX + "metal", (0.04, 0.04, 0.04), rough=0.5, metallic=0.6)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.05, 0.045, 0.04))
    M[PFX + "roof"] = mat_flat(PFX + "roof", (0.22, 0.22, 0.21), rough=0.95)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _window(B, F, a, b, zb, zt):
    d = 0.22
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(LIME, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm = PFX + "sash"; t = 0.065
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.05, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.05, zb, zt)
    zm = zb + (zt - zb) * 0.52
    B.fbox(fm, F, a, b, -d, -d + 0.08, zm - 0.035, zm + 0.035)
    B.fbox(PFX + "interior", F, a, b, -d - 0.6, -d - 0.55, zb, zt)
    B.fbox(LIME, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.12, zb)                       # sill
    B.fbox(LIME, F, a - 0.14, b + 0.14, -0.01, 0.04, zt, zt + 0.3)                       # lintel
    B.fbox(LIME, F, (a + b) / 2 - 0.1, (a + b) / 2 + 0.1, 0.0, 0.07, zt - 0.04, zt + 0.34)  # keystone


def _wall(B, F, L, cols, rows, z0, z1):
    zs = [z0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(z1)
    for j in range(0, len(zs) - 1, 2):
        if zs[j + 1] > zs[j] + 1e-3:
            B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for zb, zt in rows:
        cur = 0.0
        for a, b in cols:
            if a > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt); cur = b
        if L > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])


def _entrance(B, F, c):
    dw = 1.6; zt = 3.0
    B.fbox(PFX + "door", F, c - dw / 2, c + dw / 2, -0.32, -0.26, 0.45, zt)
    for s_ in (c - dw / 2, c + dw / 2):
        B.poly(WALL, [F.p(s_, 0, 0.45), F.p(s_, -0.3, 0.45), F.p(s_, -0.3, zt + 0.7), F.p(s_, 0, zt + 0.7)])
    B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.3, -0.26, zt + 0.05, zt + 0.7)
    for k in range(-2, 3):
        B.fbox(PFX + "sash", F, c + k * 0.27 - 0.015, c + k * 0.27 + 0.015, -0.26, -0.23, zt + 0.05, zt + 0.7)
    for sg in (-1, 1):
        B.fbox("c_glass", F, c + sg * 0.15, c + sg * (dw / 2 - 0.15), -0.26, -0.22, 1.6, 2.7)
    B.fbox(PFX + "metal", F, c - 0.05, c + 0.05, -0.26, -0.18, 1.4, 1.55)
    for sg in (-1, 1):                                                                   # stone pilasters
        B.fbox(LIME, F, c + sg * (dw / 2) - 0.3 * (sg < 0) , c + sg * (dw / 2) + 0.3 * (sg > 0), 0.0, 0.18, 0.45, zt + 0.7)
    B.fbox(LIME, F, c - dw / 2 - 0.5, c + dw / 2 + 0.5, 0.0, 0.35, zt + 0.7, zt + 1.0)
    B.fbox(LIME, F, c - dw / 2 - 0.6, c + dw / 2 + 0.6, 0.0, 0.45, zt + 1.0, zt + 1.12)
    for k in range(3):
        B.fbox("g_curb", F, c - dw / 2 - 0.6, c + dw / 2 + 0.6, 0.0, 0.35 * (3 - k) + 0.3, 0.15 * k, 0.15 * (k + 1))
    for sg in (-1, 1):                                                                   # lamps
        x, y, _ = F.p(c + sg * (dw / 2 + 0.6), 0.15, 0)
        B.box(PFX + "metal", x - 0.1, x + 0.1, y - 0.1, y + 0.1, 2.4, 2.9)


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify(r["p"], tol=0.3))
    n = len(P)
    fg, fh = 4.2, 3.4
    rows = [(0.95, 2.95)]
    z = fg
    while z + fh <= He - 0.6:
        rows.append((z + 0.8, z + 0.8 + 1.85)); z += fh
    edges = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.02: edges.append((i, F, L))
    # entrance: longest edge facing west (Mass Ave side)
    fr = max(edges, key=lambda e: e[2] - 0.3 * e[1].p(e[2] / 2, 0, 0)[0])
    bay, ww = 2.3, 1.05
    for (i, F, L) in edges:
        if L < 1.35:
            cols = []
        elif L < 3.2:
            w = min(ww, L - 0.45); cols = [(L / 2 - w / 2, L / 2 + w / 2)]
        else:
            nb = max(1, int((L - 0.6) // bay)); m = (L - nb * bay) / 2
            cols = [(m + k * bay + (bay - ww) / 2, m + k * bay + (bay + ww) / 2) for k in range(nb)]
        door = None
        if (i, L) == (fr[0], fr[2]) and cols:
            c0 = cols[len(cols) // 2]; door = (c0[0] + c0[1]) / 2
        if door is not None:
            # ground row without the door bay
            g = [cc for cc in cols if abs((cc[0] + cc[1]) / 2 - door) > 0.5]
            _wall(B, F, L, cols, rows[1:], fg, He)
            _wall(B, F, L, g, [rows[0]], 0.0, fg)
            _entrance(B, F, door)
        else:
            _wall(B, F, L, cols, rows, 0.0, He)
        e = 0.03 if L > 1.0 else 0.0
        # granite base, belt courses, cornice, parapet
        B.fbox("g_curb", F, -e, L + e, 0.0, 0.08, 0.0, 0.8)
        B.fbox(LIME, F, -e, L + e, 0.0, 0.1, fg - 0.25, fg)
        B.fbox(LIME, F, -e, L + e, 0.0, 0.06, rows[-1][1] + 0.35, rows[-1][1] + 0.5)
        cm = PFX + "cornice"
        B.fbox(cm, F, -e, L + e, 0.0, 0.15, He - 0.7, He - 0.45)
        B.fbox(cm, F, -e * 2, L + e * 2, 0.0, 0.3, He - 0.45, He - 0.3)
        B.fbox(cm, F, -e * 3, L + e * 3, 0.0, 0.7, He - 0.3, He - 0.1)
        B.fbox(cm, F, -e * 4, L + e * 4, 0.0, 0.8, He - 0.1, He)
        if L > 0.9:
            nbk = int(L / 0.7)
            for k in range(nbk):
                s = (k + 0.5) * L / nbk
                B.fbox(cm, F, s - 0.08, s + 0.08, 0.15, 0.62, He - 0.6, He - 0.3)
        B.poly(WALL, [F.p(0, 0, He), F.p(L, 0, He), F.p(L, 0, He + 1.0), F.p(0, 0, He + 1.0)])
        B.poly(WALL, [F.p(L, -0.3, He), F.p(0, -0.3, He), F.p(0, -0.3, He + 1.0), F.p(L, -0.3, He + 1.0)])
        B.fbox(LIME, F, -0.02, L + 0.02, -0.34, 0.06, He + 1.0, He + 1.12)
    sc_site.cap(B, PFX + "roof", P, [], He + 0.15)
    sc_site.cap(B, PFX + "interior", P[::-1], [], 0.02)
    # rooftop: bulkheads, chimneys, water tank
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    B.box(WALL, cx - 2.0, cx + 1.5, cy - 1.5, cy + 2.0, He, min(Ht, He + 3.8))
    B.box(LIME, cx - 2.15, cx + 1.65, cy - 1.65, cy + 2.15, min(Ht, He + 3.8), min(Ht, He + 3.8) + 0.15)
    B.box(PFX + "door", cx - 0.5, cx + 0.5, cy - 1.56, cy - 1.5, He + 0.15, He + 2.2)
    for (x, y) in ((cx - 4, cy - 12), (cx + 2, cy + 14), (cx - 6, cy + 20), (cx + 3, cy - 20), (cx + 12, cy - 4), (cx - 14, cy + 6)):
        if not all(sc_site._pip(x + dx, y + dy, P) for dx in (-3, 3) for dy in (-3, 3)): continue
        B.box(WALL, x - 0.6, x + 0.6, y - 0.4, y + 0.4, He, He + 2.4)
        B.box(LIME, x - 0.7, x + 0.7, y - 0.5, y + 0.5, He + 2.4, He + 2.55)
        B.cyl("c_terracotta", x, y, 0.14, He + 2.55, He + 2.9, seg=10)
    B.cyl(PFX + "metal", cx - 5, cy + 4, 1.3, He + 0.2, He + 2.2, seg=24)
    for k in range(3):
        B.box(PFX + "metal", cx + 4 + k * 1.6, cx + 5.2 + k * 1.6, cy - 4, cy - 2.8, He + 0.15, He + 1.1)
