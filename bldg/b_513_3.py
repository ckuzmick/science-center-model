"""513-3: Baker Library / Bloomberg Center, Harvard Business School (McKim, Mead & White, 1927).
Georgian Revival: red Harvard brick in Flemish bond, limestone base/belt courses/window surrounds, tall
12-over-12 white sash with muntins and keystoned flat arches, white modillioned wood cornice with a balustraded
parapet, low slate-coloured roof, central brick tower with white clock stage, lantern and gilded vane, and a
river-facing tetrastyle limestone portico."""
from sc_lib import *
import sc_site
import math

WALL = "c_brick2"
LIME = "c_lime"
PFX = "b513_3_"


def materials(M):
    M[PFX + "sash"] = mat_paint(PFX + "sash", (0.90, 0.89, 0.85), rough=0.4)
    M[PFX + "muntin"] = mat_paint(PFX + "muntin", (0.90, 0.89, 0.85), rough=0.4)
    M[PFX + "cornice"] = mat_paint(PFX + "cornice", (0.88, 0.87, 0.83), rough=0.45)
    M[PFX + "baluster"] = mat_paint(PFX + "baluster", (0.88, 0.87, 0.83), rough=0.45)
    M[PFX + "door"] = mat_paint(PFX + "door", (0.06, 0.07, 0.06), rough=0.3)
    M[PFX + "metal"] = mat_paint(PFX + "metal", (0.04, 0.04, 0.04), rough=0.5, metallic=0.6)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.05, 0.045, 0.04))
    M[PFX + "roof"] = mat_flat(PFX + "roof", (0.20, 0.21, 0.22), rough=0.95)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _window(B, F, a, b, zb, zt, nv=3, nh=4):
    d = 0.3
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(LIME, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm = PFX + "sash"; t = 0.07
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = zb + (zt - zb) * 0.5
    B.fbox(fm, F, a, b, -d, -d + 0.09, zm - 0.04, zm + 0.04)
    mm = PFX + "muntin"
    for k in range(1, nv):
        s = a + (b - a) * k / nv
        B.fbox(mm, F, s - 0.012, s + 0.012, -d + 0.01, -d + 0.04, zb, zt)
    for half in ((zb, zm), (zm, zt)):
        for k in range(1, nh // 2):
            z = half[0] + (half[1] - half[0]) * k / (nh // 2)
            B.fbox(mm, F, a, b, -d + 0.01, -d + 0.04, z - 0.012, z + 0.012)
    B.fbox(PFX + "interior", F, a, b, -d - 0.7, -d - 0.65, zb, zt)
    B.fbox(LIME, F, a - 0.12, b + 0.12, -0.02, 0.09, zb - 0.14, zb)                       # sill
    B.fbox(LIME, F, a - 0.2, b + 0.2, -0.01, 0.04, zt, zt + 0.42)                         # flat arch
    B.fbox(LIME, F, (a + b) / 2 - 0.14, (a + b) / 2 + 0.14, 0.0, 0.08, zt - 0.05, zt + 0.5)  # keystone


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
            _window(B, F, a, b, zb, zt, nh=4 if zt - zb < 2.6 else 6); cur = b
        if L > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])


def _portico(B, F, c, He):
    """Tetrastyle limestone portico with pediment, doors and granite steps."""
    w = 13.0; dp = 3.6; zc = min(He - 2.5, 11.0)
    s0, s1 = c - w / 2, c + w / 2
    for k in range(5):
        B.fbox("g_curb", F, s0 - 1.0, s1 + 1.0, 0.0, dp + 0.4 * (5 - k), 0.17 * k, 0.17 * (k + 1))
    zp = 0.85
    for k in range(4):
        s = s0 + 0.9 + k * (w - 1.8) / 3
        x, y, _ = F.p(s, dp - 0.6, 0)
        B.box(LIME, x - 0.55, x + 0.55, y - 0.55, y + 0.55, zp, zp + 0.5)
        B.cyl(LIME, x, y, 0.45, zp + 0.5, zc - 0.6, seg=20, r_top=0.38)
        B.box(LIME, x - 0.55, x + 0.55, y - 0.55, y + 0.55, zc - 0.6, zc)
    B.fbox(LIME, F, s0, s1, 0.0, dp, zc, zc + 1.3)                      # entablature
    B.fbox(PFX + "cornice", F, s0 - 0.2, s1 + 0.2, 0.0, dp + 0.2, zc + 1.3, zc + 1.6)
    zt = zc + 1.6; ap = zt + 3.0                                         # pediment
    a = F.p(s0 - 0.2, dp + 0.2, zt); b = F.p(s1 + 0.2, dp + 0.2, zt); m = F.p(c, dp + 0.2, ap)
    B.poly(LIME, [a, b, m])
    a2 = F.p(s0 - 0.2, 0, zt); b2 = F.p(s1 + 0.2, 0, zt); m2 = F.p(c, 0, ap)
    B.poly("c_slate", [b, b2, m2, m]); B.poly("c_slate", [a2, a, m, m2])
    B.fbox(PFX + "cornice", F, s0 + 0.2, c, dp, dp + 0.35, zt, zt + 0.15)
    sc_site.cap(B, LIME, [F.p(s0, 0, 0)[:2], F.p(s0, dp, 0)[:2], F.p(s1, dp, 0)[:2], F.p(s1, 0, 0)[:2]][::-1], [], zc)
    # doors
    for dc in (c - 3.2, c, c + 3.2):
        B.fbox(PFX + "door", F, dc - 0.9, dc + 0.9, -0.05, 0.02, zp, zp + 3.4)
        B.fbox(LIME, F, dc - 1.15, dc + 1.15, 0.0, 0.15, zp + 3.4, zp + 3.8)
        B.fbox("c_glass", F, dc - 0.9, dc + 0.9, -0.05, 0.03, zp + 3.8, zp + 5.2)
        B.fbox(PFX + "sash", F, dc - 0.03, dc + 0.03, 0.0, 0.05, zp + 3.8, zp + 5.2)
    B.fbox(PFX + "metal", F, c - 0.3, c + 0.3, dp - 0.5, dp - 0.4, zc - 1.6, zc - 0.7)  # lantern


def _balustrade(B, F, L, z):
    bm = PFX + "baluster"
    B.fbox(PFX + "cornice", F, 0, L, -0.3, 0.05, z, z + 0.18)
    B.fbox(PFX + "cornice", F, 0, L, -0.33, 0.08, z + 0.85, z + 1.0)
    n = int(L / 0.32)
    for k in range(n):
        s = (k + 0.5) * L / n
        if k % 12 == 0:
            B.fbox(PFX + "cornice", F, s - 0.22, s + 0.22, -0.3, 0.05, z + 0.18, z + 0.85)
        else:
            x, y, _ = F.p(s, -0.12, 0)
            B.cyl(bm, x, y, 0.075, z + 0.18, z + 0.85, seg=6, r_top=0.055, cap=False)


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify(r["p"], tol=0.5))
    n = len(P)
    He = max(He, 14.0)
    fg = 4.6; fh = 4.0
    rows = [(1.2, 3.8)]
    z = fg
    while z + fh <= He - 1.4:
        rows.append((z + 0.9, z + 0.9 + 2.5)); z += fh
    edges = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.02: edges.append((i, F, L))
    # portico on the longest north-facing (river) edge
    def nscore(e):
        F, L = e[1], e[2]
        return L * max(0.0, F.n[1])
    fr = max(edges, key=nscore)
    bay, ww = 3.1, 1.45
    for (i, F, L) in edges:
        if L < 1.9:
            cols = []
        elif L < 4.2:
            w = min(ww, L - 0.6); cols = [(L / 2 - w / 2, L / 2 + w / 2)]
        else:
            nb = max(1, int((L - 0.8) // bay)); m = (L - nb * bay) / 2
            cols = [(m + k * bay + (bay - ww) / 2, m + k * bay + (bay + ww) / 2) for k in range(nb)]
        if i == fr[0] and L > 18:
            c = L / 2
            g = [cc for cc in cols if abs((cc[0] + cc[1]) / 2 - c) > 7.2]
            _wall(B, F, L, g, rows, 0.0, He)
            # infill wall behind portico has its own upper windows
            _portico(B, F, c, He)
        else:
            _wall(B, F, L, cols, rows, 0.0, He)
        e = 0.03 if L > 1.0 else 0.0
        B.fbox(LIME, F, -e, L + e, 0.0, 0.12, 0.0, 1.0)                     # limestone water table
        B.fbox(LIME, F, -e, L + e, 0.0, 0.16, 1.0, 1.12)
        B.fbox(LIME, F, -e, L + e, 0.0, 0.12, fg - 0.35, fg)               # belt course
        cm = PFX + "cornice"
        B.fbox(cm, F, -e, L + e, 0.0, 0.12, He - 1.0, He - 0.7)             # architrave/frieze
        B.fbox(cm, F, -e * 2, L + e * 2, 0.0, 0.3, He - 0.7, He - 0.5)
        B.fbox(cm, F, -e * 3, L + e * 3, 0.0, 0.75, He - 0.35, He - 0.15)
        B.fbox(cm, F, -e * 4, L + e * 4, 0.0, 0.85, He - 0.15, He)
        if L > 0.9:
            nbk = int(L / 0.6)
            for k in range(nbk):
                s = (k + 0.5) * L / nbk
                B.fbox(cm, F, s - 0.07, s + 0.07, 0.25, 0.68, He - 0.5, He - 0.35)   # modillions
        B.poly(WALL, [F.p(0, 0, He), F.p(L, 0, He), F.p(L, 0, He + 0.4), F.p(0, 0, He + 0.4)])
        _balustrade(B, F, L, He + 0.4)
    sc_site.cap(B, PFX + "roof", P, [], He + 0.2)
    sc_site.cap(B, PFX + "interior", P[::-1], [], 0.02)
    # central tower: set back from the portico on the main block's axis
    F, L = fr[1], fr[2]
    tx, ty, _ = F.p(L / 2, -9.0, 0)
    ang = math.atan2(F.t[1], F.t[0])
    sc_site.tower(B, tx, ty, 7.0, He, Ht, "cupola", WALL, ang=ang, cupola="copper")
    # chimneys & rooftop units
    for (s, d) in ((L * 0.2, -6), (L * 0.8, -6), (L * 0.35, -20), (L * 0.65, -20)):
        x, y, _ = F.p(s, d, 0)
        sc_site.chimney(B, x, y, He, He + 3.0, WALL, ang=ang)
    for k in range(3):
        x, y, _ = F.p(L / 2 - 6 + k * 3.5, -24, 0)
        B.box(PFX + "metal", x - 1.2, x + 1.2, y - 0.8, y + 0.8, He + 0.2, He + 1.4)
