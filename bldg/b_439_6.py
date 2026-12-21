"""439-6: Leverett House Towers (F/G towers, 1960, Shepley Bulfinch Richardson & Abbott) by Memorial Drive.
Twelve-storey slab-and-wing residential tower: dark red-brown brick panels framed by an exposed precast
concrete grid (slab edges every floor, piers between bays), recessed aluminium windows with a vertical
mullion and operable lower sash, a taller glazed ground floor with entrance canopy, a flat roof behind a
concrete-capped parapet, and a brick mechanical/elevator penthouse with louvres and rooftop units."""
from sc_lib import *
import sc_site

WALL = "c_brick3"
CON = "b439_6_conc"
FG, FH = 4.2, 2.85


def materials(M):
    M[CON] = mat_concrete(CON, (0.62, 0.60, 0.56), joint_u=3.0, rough=0.85, stain=0.4)
    M["b439_6_alu"] = mat_paint("b439_6_alu", (0.18, 0.18, 0.17), rough=0.4, metallic=0.7, dirt=0.1)
    M["b439_6_mull"] = mat_paint("b439_6_mull", (0.20, 0.20, 0.19), rough=0.4, metallic=0.7, dirt=0.1)
    M["b439_6_louvre"] = mat_paint("b439_6_louvre", (0.42, 0.42, 0.40), rough=0.5, metallic=0.5, dirt=0.3)
    M["b439_6_mech"] = mat_paint("b439_6_mech", (0.55, 0.56, 0.55), rough=0.5, metallic=0.4, dirt=0.35)
    M["b439_6_door"] = mat_paint("b439_6_door", (0.10, 0.10, 0.10), rough=0.35, metallic=0.6)


def _ring(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _window(B, F, a, b, zb, zt):
    d = 0.22
    for s_ in (a, b):
        B.poly(CON, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(CON, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(CON, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm, t = "b439_6_alu", 0.06
    B.fbox(fm, F, a, b, -d, -d + 0.07, zb, zb + t); B.fbox(fm, F, a, b, -d, -d + 0.07, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d, -d + 0.07, zb, zt); B.fbox(fm, F, b - t, b, -d, -d + 0.07, zb, zt)
    c = (a + b) / 2
    B.fbox("b439_6_mull", F, c - 0.035, c + 0.035, -d, -d + 0.09, zb, zt)                  # centre mullion
    zr = zb + (zt - zb) * 0.38
    B.fbox("b439_6_mull", F, a, b, -d, -d + 0.08, zr - 0.03, zr + 0.03)                    # transom / hopper rail
    B.fbox("g_curb", F, a - 0.04, b + 0.04, -0.02, 0.06, zb - 0.06, zb)                    # sill


def _wall(B, F, L, He, entrance):
    rows = [(FG + i * FH + 0.75, FG + i * FH + 2.35) for i in range(int((He - FG - 0.6) // FH))]
    bay, ww = 2.7, 1.5
    n = int((L - 0.6) // bay)
    if n < 1:
        B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
    else:
        m = (L - n * bay) / 2
        cols = [(m + i * bay + (bay - ww) / 2, m + i * bay + (bay + ww) / 2) for i in range(n)]
        # ground floor: glazed storefront between concrete piers
        B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, 0.6), F.p(0, 0, 0.6)])
        B.poly(WALL, [F.p(0, 0, 3.4), F.p(L, 0, 3.4), F.p(L, 0, FG), F.p(0, 0, FG)])
        cur = 0.0
        door = n // 2 if entrance else None
        for i in range(n):
            a = m + i * bay + 0.25; b = m + (i + 1) * bay - 0.25
            B.poly(WALL, [F.p(cur, 0, 0.6), F.p(a, 0, 0.6), F.p(a, 0, 3.4), F.p(cur, 0, 3.4)])
            if i == door:
                B.poly("c_glass", [F.p(a, -0.3, 0), F.p(b, -0.3, 0), F.p(b, -0.3, 3.4), F.p(a, -0.3, 3.4)])
                for s_ in (a, b):
                    B.poly(CON, [F.p(s_, 0, 0), F.p(s_, -0.3, 0), F.p(s_, -0.3, 3.4), F.p(s_, 0, 3.4)])
                B.poly(CON, [F.p(a, 0, 3.4), F.p(b, 0, 3.4), F.p(b, -0.3, 3.4), F.p(a, -0.3, 3.4)])
                c = (a + b) / 2
                B.fbox("b439_6_door", F, c - 0.9, c + 0.9, -0.3, -0.24, 0, 2.3)
                B.fbox("c_glass", F, c - 0.8, c + 0.8, -0.25, -0.22, 0.15, 2.15)
                B.fbox("b439_6_door", F, c - 0.03, c + 0.03, -0.24, -0.2, 0, 2.3)
                B.fbox(CON, F, a - 1.0, b + 1.0, 0, 2.4, 3.1, 3.4)                          # canopy
                B.fbox("b439_6_mull", F, a - 1.0, b + 1.0, 2.3, 2.4, 3.0, 3.1)
            else:
                _window(B, F, a, b, 0.6, 3.4)
            cur = b
        B.poly(WALL, [F.p(cur, 0, 0.6), F.p(L, 0, 0.6), F.p(L, 0, 3.4), F.p(cur, 0, 3.4)])
        # upper floors
        zs = [FG]
        for zb, zt in rows: zs += [zb, zt]
        zs.append(He)
        for j in range(0, len(zs) - 1, 2):
            B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
        for zb, zt in rows:
            cur = 0.0
            for a, b in cols:
                B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                _window(B, F, a, b, zb, zt); cur = b
            B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
        # exposed concrete frame: piers between every second bay, slab edges each floor
        for i in range(0, n + 1, 2):
            s = m + i * bay
            B.fbox(CON, F, s - 0.2, s + 0.2, 0.0, 0.14, 0.0, He)
        for k in range(len(rows) + 1):
            z = FG + k * FH
            if z < He - 0.4:
                B.fbox(CON, F, -0.03, L + 0.03, 0.0, 0.16, z - 0.3, z)
    B.fbox(CON, F, -0.04, L + 0.04, 0.0, 0.12, 0.0, 0.6)                                    # base
    B.fbox(CON, F, -0.05, L + 0.05, -0.25, 0.18, He, He + 1.05)                            # parapet
    B.fbox(CON, F, -0.08, L + 0.08, -0.3, 0.22, He + 1.05, He + 1.2)                        # coping


def _penthouse(B, ring, He, Ht):
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    best = None
    for dx in range(-12, 13, 2):                                       # find an interior spot for the penthouse
        for dy in range(-12, 13, 2):
            x, y = cx + dx, cy + dy
            ok = all(sc_site._pip(x + ox, y + oy, ring) for ox in (-7, 7) for oy in (-5, 5))
            if ok and (best is None or dx * dx + dy * dy < best[0]):
                best = (dx * dx + dy * dy, x, y)
    if best is None:
        return
    _, x, y = best
    w, h = 6.5, 4.5
    B.box(WALL, x - w, x + w, y - h, y + h, He, Ht - 0.4)
    B.box(CON, x - w - 0.1, x + w + 0.1, y - h - 0.1, y + h + 0.1, Ht - 0.4, Ht)
    for F, L in sc_lib_rect(x - w, x + w, y - h, y + h):
        for k in range(3):                                             # louvre panels
            s0 = 1.5 + k * (L - 3.0) / 3
            s1 = s0 + (L - 3.0) / 3 - 0.4
            B.fbox(CON, F, s0 - 0.1, s1 + 0.1, 0, 0.06, He + 4.0, He + 6.6)
            for j in range(12):
                z = He + 4.15 + j * 0.2
                B.fbox("b439_6_louvre", F, s0, s1, 0.06, 0.12, z, z + 0.08)
        B.fbox("b439_6_door", F, L / 2 - 0.5, L / 2 + 0.5, 0, 0.05, He, He + 2.2)
    # rooftop units / exhaust fans / stacks
    for ox, oy, a, b in ((-w - 5, 0, 2.2, 1.4), (w + 4, 2, 1.6, 1.6), (w + 4, -3, 1.6, 1.6)):
        px, py = x + ox, y + oy
        if sc_site._pip(px, py, ring):
            B.box("b439_6_mech", px - a, px + a, py - b, py + b, He, He + 1.8)
            B.box("b439_6_louvre", px - a + 0.1, px + a - 0.1, py - b + 0.1, py + b - 0.1, He + 1.8, He + 1.95)
    for ox, oy in ((-w - 2, h + 2), (w + 1.5, -h - 2), (-w + 2, -h - 2.5)):
        px, py = x + ox, y + oy
        if sc_site._pip(px, py, ring):
            B.cyl("b439_6_mech", px, py, 0.45, He, He + 1.0, seg=16)
            B.cyl("b439_6_mech", px, py, 0.6, He + 1.0, He + 1.4, seg=16, r_top=0.25)
            B.pipe("b439_6_mech", (px, py, He + 1.4), (px, py, He + 3.2), 0.12, seg=8)


def sc_lib_rect(x0, x1, y0, y1):
    return list(rect_frames(x0, x1, y0, y1).values())


def build(B, r, P, He, Ht):
    ring = _ring(sc_site.simplify(P, tol=0.8))
    n = len(ring)
    edges = []
    for i in range(n):
        F, L = Frame.between(ring[i], ring[(i + 1) % n])
        if L < 0.05: continue
        edges.append((L, F))
    longest = sorted(e[0] for e in edges)[-2:]
    for L, F in edges:
        _wall(B, F, L, He, entrance=(L in longest and L > 12))
    sc_site.cap(B, "g_curb", ring, [], He + 0.05)
    _penthouse(B, ring, He, Ht)
