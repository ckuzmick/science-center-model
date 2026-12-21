"""266-21: Harvard Law School residence hall north of the Science Center (Everett St area) - H-plan Georgian-revival
brick dormitory: five storeys of red brick in Flemish bond tone, limestone base/belt courses and window trim,
6-over-6 double-hung sash with muntins, keystoned lintels, projecting end pavilions, pedimented limestone entrances
on the long faces, modillioned cornice, slate hipped roof with shed dormers and paired brick chimneys."""
from sc_lib import *
import sc_site
import random

WALL = "c_brick2"
LIME = "c_lime"
PFX = "b266_21_"


def materials(M):
    M[PFX + "sash"] = mat_paint(PFX + "sash", (0.88, 0.86, 0.80), rough=0.4)
    M[PFX + "muntin"] = mat_paint(PFX + "muntin", (0.90, 0.88, 0.82), rough=0.4)
    M[PFX + "cornice"] = mat_paint(PFX + "cornice", (0.84, 0.82, 0.76), rough=0.5)
    M[PFX + "door"] = mat_paint(PFX + "door", (0.06, 0.10, 0.07), rough=0.35)
    M[PFX + "metal"] = mat_paint(PFX + "metal", (0.04, 0.04, 0.04), rough=0.5, metallic=0.6)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.05, 0.045, 0.04))


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _window(B, F, a, b, zb, zt, key=True):
    d = 0.25
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(LIME, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm = PFX + "sash"; t = 0.07
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.05, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.05, zb, zt)
    zm = zb + (zt - zb) * 0.5
    B.fbox(fm, F, a, b, -d, -d + 0.09, zm - 0.04, zm + 0.04)
    mm = PFX + "muntin"; w = b - a
    for k in (1, 2):                                   # 6-over-6: two vertical muntins, one horizontal per sash
        s = a + w * k / 3
        B.fbox(mm, F, s - 0.015, s + 0.015, -d + 0.01, -d + 0.04, zb, zt)
    for zz in ((zb + zm) / 2, (zm + zt) / 2):
        B.fbox(mm, F, a, b, -d + 0.01, -d + 0.04, zz - 0.015, zz + 0.015)
    B.fbox(PFX + "interior", F, a, b, -d - 0.7, -d - 0.65, zb, zt)
    B.fbox(LIME, F, a - 0.12, b + 0.12, -0.02, 0.08, zb - 0.14, zb)              # sill
    B.fbox(LIME, F, a - 0.18, b + 0.18, -0.01, 0.05, zt, zt + 0.34)              # flat-arch lintel
    if key:
        B.fbox(LIME, F, (a + b) / 2 - 0.12, (a + b) / 2 + 0.12, 0.0, 0.09, zt - 0.05, zt + 0.4)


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
    dw = 1.8; zt = 3.2; z0 = 0.6
    B.fbox(PFX + "door", F, c - dw / 2, c + dw / 2, -0.36, -0.30, z0, zt)
    for s_ in (c - dw / 2, c + dw / 2):
        B.poly(WALL, [F.p(s_, 0, z0), F.p(s_, -0.34, z0), F.p(s_, -0.34, zt + 0.8), F.p(s_, 0, zt + 0.8)])
    B.poly(WALL, [F.p(c - dw / 2, 0, zt + 0.8), F.p(c + dw / 2, 0, zt + 0.8), F.p(c + dw / 2, -0.34, zt + 0.8), F.p(c - dw / 2, -0.34, zt + 0.8)])
    B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.34, -0.30, zt + 0.05, zt + 0.8)
    for k in range(-3, 4):                                                        # fanlight bars
        B.fbox(PFX + "muntin", F, c + k * 0.25 - 0.015, c + k * 0.25 + 0.015, -0.30, -0.27, zt + 0.05, zt + 0.8)
    B.fbox(PFX + "sash", F, c - 0.03, c + 0.03, -0.30, -0.26, z0, zt)
    for sg in (-1, 1):                                                            # door panels
        for zz in ((z0 + 0.25, 1.7), (1.9, zt - 0.2)):
            B.fbox(PFX + "door", F, c + sg * 0.12 - (0.68 if sg > 0 else 0) , c + sg * 0.12 + (0.68 if sg < 0 else 0), -0.30, -0.27, zz[0], zz[1])
    B.fbox(PFX + "metal", F, c - 0.12, c - 0.06, -0.30, -0.22, 1.5, 1.6)
    B.fbox(PFX + "metal", F, c + 0.06, c + 0.12, -0.30, -0.22, 1.5, 1.6)
    for sg in (-1, 1):                                                            # limestone pilasters / columns
        s = c + sg * (dw / 2 + 0.35)
        B.fbox(LIME, F, s - 0.3, s + 0.3, 0.0, 0.12, z0, zt + 1.0)
        x, y, _ = F.p(s, 0.55, 0)
        B.cyl(LIME, x, y, 0.2, z0 + 0.3, zt + 0.95, seg=16)
        B.box(LIME, x - 0.28, x + 0.28, y - 0.28, y + 0.28, z0, z0 + 0.3)
        B.box(LIME, x - 0.28, x + 0.28, y - 0.28, y + 0.28, zt + 0.95, zt + 1.15)
    B.fbox(LIME, F, c - dw / 2 - 0.85, c + dw / 2 + 0.85, 0.0, 0.85, zt + 1.15, zt + 1.5)   # entablature
    B.fbox(PFX + "cornice", F, c - dw / 2 - 0.95, c + dw / 2 + 0.95, 0.0, 0.95, zt + 1.5, zt + 1.62)
    hw = dw / 2 + 0.95; zp = zt + 1.62                                                       # pediment
    for dd in (0.0, 0.9):
        B.poly(LIME, [F.p(c - hw, dd, zp), F.p(c + hw, dd, zp), F.p(c, dd, zp + 1.0)][::(-1 if dd == 0 else 1)])
    for sg in (-1, 1):
        B.poly(PFX + "cornice", [F.p(c, -0.02, zp + 1.0), F.p(c, 0.98, zp + 1.0), F.p(c + sg * (hw + 0.05), 0.98, zp - 0.02), F.p(c + sg * (hw + 0.05), -0.02, zp - 0.02)][::(1 if sg < 0 else -1)])
    for k in range(4):                                                                       # granite steps
        B.fbox("g_curb", F, c - dw / 2 - 0.9, c + dw / 2 + 0.9, 0.0, 0.32 * (4 - k) + 0.5, 0.15 * k, 0.15 * (k + 1))
    for sg in (-1, 1):                                                                       # iron railings
        s = c + sg * (dw / 2 + 0.75)
        B.pipe(PFX + "metal", F.p(s, 1.8, 0.95), F.p(s, 0.4, 1.5), 0.025, seg=6)
        for q in (0.5, 1.15, 1.75):
            B.pipe(PFX + "metal", F.p(s, q, 0.0), F.p(s, q, 1.55 - (q - 0.4) * 0.4), 0.02, seg=6)


def build(B, r, P, He, Ht):
    rnd = random.Random(26621)
    P = _ccw(sc_site.simplify(r["p"], tol=0.35))
    n = len(P)
    fg, fh = 3.8, 3.2
    rows = [(1.1, 3.1)]
    z = fg
    while z + fh <= He - 0.9:
        rows.append((z + 0.85, z + 0.85 + 1.9)); z += fh
    edges = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.02: edges.append((i, F, L))
    # entrances on the two longest edges (north and south faces of the centre block)
    longest = sorted(edges, key=lambda e: -e[2])[:2]
    bay, ww = 2.6, 1.1
    for (i, F, L) in edges:
        if L < 1.6:
            cols = []
        elif L < 3.4:
            w = min(ww, L - 0.6); cols = [(L / 2 - w / 2, L / 2 + w / 2)]
        else:
            nb = max(1, int((L - 0.8) // bay)); m = (L - nb * bay) / 2
            cols = [(m + k * bay + (bay - ww) / 2, m + k * bay + (bay + ww) / 2) for k in range(nb)]
        door = None
        if any(e[0] == i for e in longest) and len(cols) > 2:
            c0 = cols[len(cols) // 2]; door = (c0[0] + c0[1]) / 2
        if door is not None:
            g = [cc for cc in cols if abs((cc[0] + cc[1]) / 2 - door) > 0.5]
            _wall(B, F, L, cols, rows[1:], fg, He)
            _wall(B, F, L, g, [rows[0]], 0.0, fg)
            _entrance(B, F, door)
        else:
            _wall(B, F, L, cols, rows, 0.0, He)
        e = 0.04 if L > 1.0 else 0.0
        B.fbox(LIME, F, -e, L + e, 0.0, 0.12, 0.0, 0.9)                          # limestone water table
        B.fbox(LIME, F, -e, L + e, 0.0, 0.16, 0.9, 1.0)
        B.fbox(LIME, F, -e, L + e, 0.0, 0.12, fg - 0.3, fg)                      # belt course over ground floor
        B.fbox(LIME, F, -e, L + e, 0.0, 0.07, rows[-1][0] - 0.45, rows[-1][0] - 0.3)
        for s in ((0.0, L) if L > 4 else ()):                                    # quoins at corners
            for k in range(int((He - 1.0) / 0.6)):
                zq = 1.0 + k * 0.6; wq = 0.55 if k % 2 == 0 else 0.35
                if s == 0.0: B.fbox(LIME, F, 0.0, wq, 0.0, 0.04, zq, zq + 0.28)
                else: B.fbox(LIME, F, L - wq, L, 0.0, 0.04, zq, zq + 0.28)
        cm = PFX + "cornice"                                                     # modillioned wood cornice
        B.fbox(cm, F, -e, L + e, 0.0, 0.18, He - 0.75, He - 0.5)
        B.fbox(cm, F, -e * 2, L + e * 2, 0.0, 0.35, He - 0.5, He - 0.32)
        B.fbox(cm, F, -e * 3, L + e * 3, 0.0, 0.75, He - 0.32, He - 0.12)
        B.fbox(cm, F, -e * 4, L + e * 4, 0.0, 0.85, He - 0.12, He)
        if L > 0.9:
            nbk = int(L / 0.6)
            for k in range(nbk):
                s = (k + 0.5) * L / nbk
                B.fbox(PFX + "muntin", F, s - 0.07, s + 0.07, 0.18, 0.7, He - 0.5, He - 0.32)
    sc_site.cap(B, PFX + "interior", P[::-1], [], 0.02)
    # slate hipped roofs over the three blocks (end pavilions + recessed centre range)
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    rects = [(x0, -72.62, y0, y1), (-72.62 - 0.3, -51.83 + 0.3, 94.72, 109.87), (-51.83, x1, y0, y1)]
    rise = max(1.5, Ht - He)
    for (ax, bx, ay, by) in rects:
        R = [(ax, ay), (bx, ay), (bx, by), (ax, by)]
        pitch = math.degrees(math.atan(rise / (0.5 * min(bx - ax, by - ay))))
        t = sc_site.hip_roof(B, R, He, rise, m="c_slate", pitch=pitch)
        for side, (F, L) in rect_frames(ax, bx, ay, by).items():
            if L > 12 and not (ax < -60 < bx and side in "EW"):
                sc_site.dormers(B, F, L, He, t, WALL, "brick", rnd, pitch=pitch)
        cxr = (ax + bx) / 2
        if bx - ax > 20:
            for xx in (cxr - 5, cxr + 5):
                sc_site.chimney(B, xx, (ay + by) / 2, He + 3.0, Ht + 1.0, WALL)
        else:
            for yy in ((ay + by) / 2 - 3, (ay + by) / 2 + 3):
                sc_site.chimney(B, cxr, yy, He + 3.0, Ht + 1.0, WALL)
