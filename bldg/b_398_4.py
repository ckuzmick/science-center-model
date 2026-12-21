"""398-4: The Charles Hotel (1 Bennett St, Charles Square, Cambridge Seven 1985).
Ten-storey red-brick hotel slab on the west side of Charles Square: tall glazed lobby base with cast-stone
water table and piers, punched hotel-room windows (dark bronze frames, meeting rail, cast-stone sills,
soldier-course brick heads), cast-stone belt courses, a recessed top storey under a projecting cornice,
membrane roof with parapet, brick-clad penthouse, cooling towers, ducts and the entrance canopy."""
from sc_lib import *
import sc_site

WALL = "c_brick2"
HEAD = "c_brick3"
STONE = "c_lime"


def materials(M):
    M["b398_4_frame"] = mat_paint("b398_4_frame", (0.07, 0.055, 0.045), rough=0.4, metallic=0.5)
    M["b398_4_mullion"] = mat_paint("b398_4_mullion", (0.06, 0.05, 0.04), rough=0.4, metallic=0.5)
    M["b398_4_roof"] = mat_membrane("b398_4_roof", (0.56, 0.56, 0.54))
    M["b398_4_mech"] = mat_paint("b398_4_mech", (0.60, 0.61, 0.60), rough=0.5, metallic=0.3)
    M["b398_4_canopy"] = mat_paint("b398_4_canopy", (0.12, 0.13, 0.13), rough=0.35, metallic=0.7)
    M["b398_4_blind"] = mat_flat("b398_4_blind", (0.55, 0.50, 0.42))


FG = 4.8
FH = 2.95


def _ring(P):
    return P if sc_site.area(P) > 0 else P[::-1]   # CCW -> outward normal on the right of the tangent


def _window(B, F, a, b, zb, zt, k):
    d = 0.24
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)] if s_ == a else
               [F.p(s_, -d, zb), F.p(s_, 0, zb), F.p(s_, 0, zt), F.p(s_, -d, zt)])
    B.poly(HEAD, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(STONE, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    if k % 5 in (1, 3):   # drawn curtains/blinds behind some panes
        zz = zt - (zt - zb) * (0.25 + 0.15 * (k % 3))
        B.poly("b398_4_blind", [F.p(a + 0.08, -d - 0.12, zz), F.p(b - 0.08, -d - 0.12, zz), F.p(b - 0.08, -d - 0.12, zt - 0.06), F.p(a + 0.08, -d - 0.12, zt - 0.06)])
    fm, t = "b398_4_frame", 0.07
    B.fbox(fm, F, a, b, -d, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d, -d + 0.06, zb, zt)
    zm = zb + (zt - zb) * 0.52
    B.fbox("b398_4_mullion", F, a, b, -d + 0.02, -d + 0.09, zm - 0.035, zm + 0.035)    # meeting rail
    B.fbox(STONE, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.12, zb)                      # sill
    B.fbox(HEAD, F, a - 0.12, b + 0.12, 0.0, 0.025, zt, zt + 0.24)                      # soldier course


def _lobby(B, F, L, entrance):
    zt = FG - 0.7
    n = max(1, int(L // 5.0)); st = L / n
    for i in range(n):
        a, b = i * st + 0.45, (i + 1) * st - 0.45
        B.fbox(STONE, F, i * st, a, -0.4, 0.04, 0.0, FG); B.fbox(STONE, F, b, (i + 1) * st, -0.4, 0.04, 0.0, FG)
        B.poly(STONE, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, 0, FG), F.p(a, 0, FG)])
        B.poly(STONE, [F.p(a, 0, zt), F.p(a, -0.4, zt), F.p(b, -0.4, zt), F.p(b, 0, zt)][::-1])
        B.poly("c_glass", [F.p(a, -0.4, 0.35), F.p(b, -0.4, 0.35), F.p(b, -0.4, zt), F.p(a, -0.4, zt)])
        B.fbox("b398_4_frame", F, a, b, -0.42, -0.34, 0.0, 0.35)
        B.fbox("b398_4_frame", F, a, b, -0.42, -0.34, zt - 0.08, zt)
        B.fbox("b398_4_frame", F, a, b, -0.42, -0.34, 2.7, 2.78)                         # transom bar
        for k in (1, 2):
            s = a + (b - a) * k / 3
            B.fbox("b398_4_mullion", F, s - 0.04, s + 0.04, -0.42, -0.34, 0.35, zt)
    B.fbox(STONE, F, -0.05, L + 0.05, 0.0, 0.12, 0.0, 0.6)                              # water table
    B.fbox(STONE, F, -0.05, L + 0.05, 0.0, 0.16, FG - 0.1, FG + 0.35)                    # base cornice
    if entrance:
        c = L / 2; w = min(9.0, L * 0.4)
        B.fbox("b398_4_canopy", F, c - w / 2, c + w / 2, 0.0, 4.5, 3.7, 3.95)
        B.fbox("b398_4_frame", F, c - w / 2, c + w / 2, 4.4, 4.55, 3.55, 3.95)
        for s in (c - w / 2 + 0.3, c + w / 2 - 0.3):
            B.fbox("b398_4_canopy", F, s - 0.1, s + 0.1, 4.0, 4.2, 0.0, 3.7)
        for j in range(6):                                                                   # glass panes on canopy
            s = c - w / 2 + (j + 0.5) * w / 6
            B.fbox("b398_4_mullion", F, s - 0.04, s + 0.04, 0.2, 4.4, 3.95, 4.05)
        B.fbox("g_curb", F, c - w / 2 - 0.5, c + w / 2 + 0.5, 0.0, 1.5, 0.0, 0.15)


def _upper(B, F, L, He, ei):
    rows = []
    z = FG
    while z + FH <= He - 1.6:
        rows.append((z + 0.8, z + 2.35)); z += FH
    bay = 3.0; ww = 1.4
    n = int((L - 0.8) // bay)
    if n < 1 or not rows:
        B.poly(WALL, [F.p(0, 0, FG), F.p(L, 0, FG), F.p(L, 0, He), F.p(0, 0, He)]); return
    m = (L - n * bay) / 2
    cols = [(m + i * bay + (bay - ww) / 2, m + i * bay + (bay + ww) / 2) for i in range(n)]
    zs = [FG]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        if zs[j + 1] > zs[j] + 1e-3:
            B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for r_, (zb, zt) in enumerate(rows):
        cur = 0.0
        for i, (a, b) in enumerate(cols):
            B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt, i * 7 + r_ * 3 + ei); cur = b
        B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
        if r_ in (1, len(rows) - 2):                                                         # cast-stone belt courses
            B.fbox(STONE, F, -0.03, L + 0.03, 0.0, 0.07, zt + 0.32, zt + 0.55)
    # brick pilasters at the wall ends (corner quoin piers)
    for s0, s1 in ((0.0, 0.6), (L - 0.6, L)):
        B.fbox(WALL, F, s0, s1, 0.0, 0.1, FG + 0.35, He - 0.9)


def _cornice(B, F, L, He):
    B.fbox(STONE, F, -0.1, L + 0.1, 0.0, 0.2, He - 0.95, He - 0.7)
    B.fbox(HEAD, F, -0.1, L + 0.1, 0.0, 0.1, He - 0.7, He - 0.35)
    for i in range(int(L // 0.9)):                                                          # dentils
        s = 0.3 + i * 0.9
        B.fbox(STONE, F, s, s + 0.3, 0.1, 0.3, He - 0.55, He - 0.35)
    B.fbox(STONE, F, -0.25, L + 0.25, 0.0, 0.5, He - 0.35, He)
    B.fbox(WALL, F, -0.2, L + 0.2, -0.35, 0.05, He, He + 1.1)                              # parapet
    B.fbox("b398_4_mech", F, -0.22, L + 0.22, -0.38, 0.08, He + 1.1, He + 1.18)            # metal coping


def build(B, r, P, He, Ht):
    ring = _ring(P)
    n = len(ring)
    lens = [math.hypot(ring[(i + 1) % n][0] - ring[i][0], ring[(i + 1) % n][1] - ring[i][1]) for i in range(n)]
    ent = lens.index(max(lens))
    for i in range(n):
        F, L = Frame.between(ring[i], ring[(i + 1) % n])
        if L < 0.05: continue
        if L < 3.2:
            B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
            B.fbox(STONE, F, 0, L, 0.0, 0.12, 0.0, 0.6)
            B.fbox(STONE, F, 0, L, 0.0, 0.2, He - 0.95, He - 0.7)
            B.fbox(STONE, F, 0, L, 0.0, 0.5, He - 0.35, He)
            B.fbox(WALL, F, 0, L, -0.35, 0.05, He, He + 1.1)
            continue
        _lobby(B, F, L, i == ent)
        _upper(B, F, L, He, i)
        _cornice(B, F, L, He)
    sc_site.cap(B, "b398_4_roof", ring, [], He)
    # rooftop: penthouses / mechanicals on interior sample points
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    pts = []
    for gx in range(int(min(xs)) + 6, int(max(xs)) - 5, 9):
        for gy in range(int(min(ys)) + 6, int(max(ys)) - 5, 9):
            ok = sc_site._pip(gx, gy, ring) and all(sc_site._pip(gx + dx, gy + dy, ring) for dx in (-5, 5) for dy in (-5, 5))
            if ok: pts.append((gx, gy))
    zp = max(He + 3.5, Ht)
    for j, (px, py) in enumerate(pts):
        if j % 4 == 0:   # brick penthouse with stone cap and louvres
            B.box(WALL, px - 3.5, px + 3.5, py - 2.8, py + 2.8, He, zp - 0.4)
            B.box(STONE, px - 3.7, px + 3.7, py - 3.0, py + 3.0, zp - 0.4, zp)
            for k in range(4):
                B.box("b398_4_mullion", px - 2.5, px + 2.5, py - 2.85, py - 2.8, He + 1.0 + k * 0.45, He + 1.2 + k * 0.45)
            B.box("b398_4_frame", px + 3.5, px + 3.55, py - 0.5, py + 0.5, He, He + 2.1)    # door
        elif j % 4 == 1:  # cooling tower
            B.box("b398_4_mech", px - 2.2, px + 2.2, py - 1.6, py + 1.6, He, He + 2.4)
            for k in range(5):
                B.box("b398_4_mullion", px - 2.25, px + 2.25, py - 1.65, py - 1.6, He + 0.3 + k * 0.35, He + 0.45 + k * 0.35)
            for c in (-1.1, 1.1):
                B.cyl("b398_4_mech", px + c, py, 0.85, He + 2.4, He + 3.0, seg=20)
                B.cyl("b398_4_mullion", px + c, py, 0.75, He + 3.0, He + 3.02, seg=20)
        elif j % 4 == 2:  # AHU + duct
            B.box("b398_4_mech", px - 1.8, px + 1.8, py - 1.0, py + 1.0, He, He + 1.6)
            B.box("b398_4_mech", px + 1.8, px + 5.0, py - 0.35, py + 0.35, He + 0.9, He + 1.5)
            for k in range(3):
                B.box("b398_4_mech", px - 2.6 + k * 0.4, px - 2.4 + k * 0.4, py - 0.6, py + 0.6, He, He + 0.3)
        else:             # vent stacks
            for k in range(3):
                B.cyl("b398_4_mech", px + k * 1.2 - 1.2, py, 0.18, He, He + 2.2, seg=12)
                B.cyl("b398_4_frame", px + k * 1.2 - 1.2, py, 0.26, He + 2.2, He + 2.35, seg=12)
