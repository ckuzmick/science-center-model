"""398-2: Charles Square / The Charles Hotel complex (Bennett St / University Rd, 1985, Cambridge Seven).
Large courtyard block of red brick with cast-stone banding: retail ground floor with dark storefront glazing,
punched paired windows with cast-stone sills/heads, belt courses, a projecting cornice band at the eave,
flat membrane roof with stepped parapet, penthouse and rooftop mechanicals."""
from sc_lib import *
import sc_site

WALL = "c_brick1"
STONE = "c_lime"


def materials(M):
    M["b398_2_frame"] = mat_paint("b398_2_frame", (0.06, 0.07, 0.07), rough=0.4, metallic=0.5)
    M["b398_2_mullion"] = mat_paint("b398_2_mullion", (0.05, 0.055, 0.055), rough=0.4, metallic=0.5)
    M["b398_2_inner"] = mat_flat("b398_2_inner", (0.05, 0.045, 0.04))
    M["b398_2_roof"] = mat_membrane("b398_2_roof", (0.55, 0.55, 0.53))
    M["b398_2_mech"] = mat_paint("b398_2_mech", (0.62, 0.63, 0.62), rough=0.5, metallic=0.3)
    M["b398_2_awn"] = mat_paint("b398_2_awn", (0.10, 0.18, 0.14), rough=0.7)


FG = 4.5     # retail floor
FH = 3.05    # typical floor


def _ring(P, cw):
    a = sc_site.area(P)
    return (P[::-1] if a > 0 else P) if cw else (P if a > 0 else P[::-1])


def _window(B, F, a, b, zb, zt):
    d = 0.22
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(STONE, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(STONE, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    fm, t = "b398_2_frame", 0.06
    B.fbox(fm, F, a, b, -d, -d + 0.05, zb, zb + t); B.fbox(fm, F, a, b, -d, -d + 0.05, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d, -d + 0.05, zb, zt); B.fbox(fm, F, b - t, b, -d, -d + 0.05, zb, zt)
    c = (a + b) / 2
    B.fbox("b398_2_mullion", F, c - 0.025, c + 0.025, -d, -d + 0.04, zb, zt)
    zm = zb + (zt - zb) * 0.7
    B.fbox("b398_2_mullion", F, a, b, -d, -d + 0.04, zm - 0.02, zm + 0.02)
    B.fbox(STONE, F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.1, zb)                    # cast-stone sill
    B.fbox(STONE, F, a - 0.1, b + 0.1, 0.0, 0.03, zt, zt + 0.3)                        # cast-stone head


def _shopfront(B, F, L):
    zt = FG - 0.9
    n = max(1, int(L // 6.0)); st = L / n
    for i in range(n):
        a, b = i * st + 0.5, (i + 1) * st - 0.5
        B.fbox(WALL, F, i * st, a, -0.35, 0.0, 0.0, FG); B.fbox(WALL, F, b, (i + 1) * st, -0.35, 0.0, 0.0, FG)
        B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, 0, FG), F.p(a, 0, FG)])
        B.poly(WALL, [F.p(a, 0, zt), F.p(a, -0.35, zt), F.p(b, -0.35, zt), F.p(b, 0, zt)][::-1])
        B.poly("c_glass", [F.p(a, -0.35, 0.5), F.p(b, -0.35, 0.5), F.p(b, -0.35, zt), F.p(a, -0.35, zt)])
        B.fbox("b398_2_frame", F, a, b, -0.37, -0.3, 0.0, 0.5)
        B.fbox("b398_2_frame", F, a, b, -0.37, -0.3, zt - 0.08, zt)
        for k in (1, 2):
            s = a + (b - a) * k / 3
            B.fbox("b398_2_mullion", F, s - 0.04, s + 0.04, -0.37, -0.3, 0.5, zt)
        if (i * 7 + int(F.o[0])) % 3 == 0:
            B.hexa("b398_2_awn", [F.p(a, 0.0, zt + 0.1), F.p(b, 0.0, zt + 0.1), F.p(b, 1.2, zt - 0.4), F.p(a, 1.2, zt - 0.4),
                                  F.p(a, 0.0, zt + 0.2), F.p(b, 0.0, zt + 0.2), F.p(b, 1.2, zt - 0.3), F.p(a, 1.2, zt - 0.3)])
    B.fbox("g_curb", F, -0.02, L + 0.02, 0.0, 0.05, 0.0, 0.5)


def _upper(B, F, L, He, retail):
    z0 = FG if retail else 0.0
    if not retail:
        z0 = 0.0
    rows = []
    z = z0 if retail else 0.0
    k = 0
    while z + FH <= He - 1.2:
        zb = z + 0.85; zt = z + 2.45
        rows.append((zb, zt)); z += FH; k += 1
    bay = 2.6; ww = 1.55
    n = int((L - 0.8) // bay)
    if n < 1 or not rows:
        B.poly(WALL, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, He), F.p(0, 0, He)]); return
    m = (L - n * bay) / 2
    cols = [(m + i * bay + (bay - ww) / 2, m + i * bay + (bay + ww) / 2) for i in range(n)]
    zs = [z0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        if zs[j + 1] > zs[j] + 1e-3:
            B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for zb, zt in rows:
        cur = 0.0
        for a, b in cols:
            B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt); cur = b
        B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    # belt courses: heavy one over retail base, thin ones every 3 floors
    B.fbox(STONE, F, -0.05, L + 0.05, 0.0, 0.14, z0 - 0.05, z0 + 0.45)
    for i, (zb, zt) in enumerate(rows):
        if i % 3 == 2:
            B.fbox(STONE, F, -0.03, L + 0.03, 0.0, 0.06, zt + 0.35, zt + 0.55)


def _cornice(B, F, L, He):
    B.fbox(STONE, F, -0.1, L + 0.1, 0.0, 0.18, He - 0.9, He - 0.6)
    B.fbox(WALL, F, -0.1, L + 0.1, 0.0, 0.08, He - 0.6, He - 0.25)
    B.fbox(STONE, F, -0.2, L + 0.2, 0.0, 0.42, He - 0.25, He)
    B.fbox(STONE, F, -0.2, L + 0.2, -0.3, 0.05, He, He + 1.0)                          # parapet
    B.fbox("b398_2_mech", F, -0.2, L + 0.2, -0.32, 0.08, He + 1.0, He + 1.08)            # metal coping


def _walls(B, ring, He, retail):
    n = len(ring)
    for i in range(n):
        F, L = Frame.between(ring[i], ring[(i + 1) % n])
        if L < 0.05: continue
        if L < 3.0:
            B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
            B.fbox(STONE, F, 0, L, 0.0, 0.18, He - 0.9, He - 0.6)
            B.fbox(STONE, F, 0, L, -0.3, 0.05, He, He + 1.0)
            continue
        if retail:
            _shopfront(B, F, L)
        _upper(B, F, L, He, retail)
        _cornice(B, F, L, He)


def build(B, r, P, He, Ht):
    outer = _ring(P, True)
    holes = [_ring(sc_site.simplify(h), False) for h in r.get("h", [])]
    _walls(B, outer, He, True)
    for h in holes:
        _walls(B, h, He, False)
    # roof
    sc_site.cap(B, "b398_2_roof", outer, holes, He)
    # penthouse block + mechanicals near the larger mass (west wing) and east wing
    xs = [p[0] for p in outer]; ys = [p[1] for p in outer]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    ph = Ht - He
    for (px, py, w, d) in ((-695, -302, 9, 7), (-620, -300, 8, 6), (-625, -365, 8, 6), (-660, -268, 7, 5)):
        if not sc_site._pip(px, py, outer) or any(sc_site._pip(px, py, h) for h in holes):
            continue
        z1 = He + max(3.0, ph)
        B.box(WALL, px - w / 2, px + w / 2, py - d / 2, py + d / 2, He, z1 - 0.6)
        B.box(STONE, px - w / 2 - 0.2, px + w / 2 + 0.2, py - d / 2 - 0.2, py + d / 2 + 0.2, z1 - 0.6, z1)
        B.box("b398_2_mech", px - w / 2 + 1, px + w / 2 - 1, py - d / 2 + 0.8, py + d / 2 - 0.8, z1, z1 + 1.6)
        for k in range(3):                                                                 # louvre slats
            B.box("b398_2_mullion", px - w / 2 + 1, px + w / 2 - 1, py - d / 2 + 0.75, py - d / 2 + 0.8, z1 + 0.3 + k * 0.4, z1 + 0.45 + k * 0.4)
    for (px, py) in ((-640, -290), (-675, -295), (-650, -360), (-610, -330), (-700, -320)):
        if not sc_site._pip(px, py, outer) or any(sc_site._pip(px, py, h) for h in holes):
            continue
        B.box("b398_2_mech", px - 1.6, px + 1.6, py - 1.0, py + 1.0, He, He + 1.5)           # rooftop units
        B.cyl("b398_2_mech", px + 2.8, py, 0.6, He, He + 1.2, seg=16)
        B.pipe("b398_2_mullion", (px - 1.6, py, He + 0.8), (px - 4.5, py, He + 0.8), 0.15, seg=8)
