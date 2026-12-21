"""253-6: Wasserstein Hall / Caspersen Student Center / Clinical Wing (Harvard Law School, Mass Ave, 2011, Robert A.M. Stern).
Large L-shaped law-school block: granite base with a fully glazed ground storey (aluminium curtain wall + entrances),
four upper storeys of buff limestone/brick cladding with a regular grid of tall recessed windows (aluminium frames,
transoms, mullions, stone sills), limestone belt course over the base, deep stone cornice, curved glazed bay on the
curving south-east face, flat membrane roof with parapet coping, mechanical penthouses, louvres and rooftop units."""
from sc_lib import *
import sc_site

PFX = "b253_6_"
WALL = PFX + "stone"
LIME = "c_lime"


def materials(M):
    M[WALL] = mat_concrete(WALL, (0.62, 0.55, 0.45), joint_u=1.5, joint_v=0.6, rough=0.75, stain=0.25)
    M[PFX + "base"] = mat_concrete(PFX + "base", (0.36, 0.34, 0.32), joint_u=1.2, joint_v=0.8, rough=0.6, stain=0.2)
    M[PFX + "frame"] = mat_paint(PFX + "frame", (0.16, 0.17, 0.17), rough=0.35, metallic=0.7)
    M[PFX + "mull"] = mat_paint(PFX + "mull", (0.16, 0.17, 0.17), rough=0.35, metallic=0.7)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.06, 0.055, 0.05))
    M[PFX + "roof"] = mat_membrane(PFX + "roof", (0.55, 0.55, 0.53))
    M[PFX + "mech"] = mat_paint(PFX + "mech", (0.52, 0.53, 0.52), rough=0.5, metallic=0.3)
    M[PFX + "louver"] = mat_paint(PFX + "louver", (0.22, 0.23, 0.23), rough=0.5, metallic=0.5)
    M[PFX + "glass"] = mat_glass(PFX + "glass", tint=(0.55, 0.64, 0.64))


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _pip(x, y, P):
    c = False; n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-12) + a[0]: c = not c
    return c


def _punched(B, F, a, b, zb, zt):
    d = 0.3
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(LIME, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly(PFX + "glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.fbox(PFX + "interior", F, a, b, -d - 0.8, -d - 0.75, zb, zt)
    fm = PFX + "frame"; t = 0.07
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = zt - (zt - zb) * 0.22
    B.fbox(PFX + "mull", F, a, b, -d, -d + 0.07, zm - 0.04, zm + 0.04)                    # transom
    m = (a + b) / 2
    B.fbox(PFX + "mull", F, m - 0.035, m + 0.035, -d, -d + 0.07, zb, zt)                  # mullion
    B.fbox(LIME, F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.12, zb)                       # stone sill


def _curtain(B, F, L, z0, z1, bay=1.6, depth=0.15):
    """Recessed aluminium curtain wall between z0..z1 (storefront ground floor / glazed bay)."""
    B.poly(PFX + "glass", [F.p(0, -depth, z0), F.p(L, -depth, z0), F.p(L, -depth, z1), F.p(0, -depth, z1)])
    B.fbox(PFX + "interior", F, 0, L, -depth - 1.5, -depth - 1.45, z0, z1)
    for s_ in (0, L):
        B.poly(PFX + "base", [F.p(s_, 0, z0), F.p(s_, -depth, z0), F.p(s_, -depth, z1), F.p(s_, 0, z1)])
    B.poly(PFX + "base", [F.p(0, 0, z1), F.p(L, 0, z1), F.p(L, -depth, z1), F.p(0, -depth, z1)])
    n = max(1, int(round(L / bay)))
    for i in range(n + 1):
        s = L * i / n
        B.fbox(PFX + "mull", F, max(0, s - 0.05), min(L, s + 0.05), -depth, -depth + 0.18, z0, z1)
    for z in (z0 + 0.05, z0 + (z1 - z0) * 0.72, z1 - 0.05):
        B.fbox(PFX + "mull", F, 0, L, -depth, -depth + 0.14, z - 0.05, z + 0.05)


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    n = len(P)
    zb = 0.9; zg = 5.0; nfl = 4; fh = (He - zg - 1.6) / nfl; zc = zg + nfl * fh
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        # granite plinth
        B.fbox(PFX + "base", F, 0, L, -0.05, 0.12, 0, zb)
        # short / curved facets: glass
        curved = L < 9.0 and L >= 2.0 and abs(P[i][0] + 90) < 6 and P[i][1] < 345
        if L < 2.0:
            B.poly(WALL, [F.p(0, 0, zb), F.p(L, 0, zb), F.p(L, 0, He), F.p(0, 0, He)])
        elif curved:
            _curtain(B, F, L, zb, He - 1.2, bay=L / max(1, round(L / 1.5)))
            B.poly(WALL, [F.p(0, 0, He - 1.2), F.p(L, 0, He - 1.2), F.p(L, 0, He), F.p(0, 0, He)])
            for k in range(1, 5):
                B.fbox(PFX + "frame", F, 0, L, -0.15, 0.15, zg + (k - 1) * fh - 0.15, zg + (k - 1) * fh + 0.15)
        else:
            # glazed ground storey with stone piers every ~7.5 m
            npier = max(1, int(round(L / 7.5)))
            ws = L / npier
            for k in range(npier):
                a, b = k * ws + 0.45, (k + 1) * ws - 0.45
                if b - a > 0.8:
                    FF = Frame(*F.p(a, 0, 0)[:2], F.t[0], F.t[1])
                    _curtain(B, FF, b - a, zb, zg, bay=(b - a) / max(1, round((b - a) / 1.6)))
                B.fbox(PFX + "base", F, max(0, k * ws - 0.45), min(L, k * ws + 0.45), -0.05, 0.12, zb, zg) if k else \
                    B.fbox(PFX + "base", F, 0, 0.45, -0.05, 0.12, zb, zg)
            B.fbox(PFX + "base", F, L - 0.45, L, -0.05, 0.12, zb, zg)
            B.poly(WALL, [F.p(0, 0, zb), F.p(L, 0, zb), F.p(L, 0, zb + 0.01), F.p(0, 0, zb + 0.01)])
            # upper storeys: punched window grid
            nb = int(L // 2.6)
            if nb >= 1:
                bw = L / nb; ww = min(1.5, bw * 0.55)
                cols = [(k * bw + (bw - ww) / 2, k * bw + (bw + ww) / 2) for k in range(nb)]
            else:
                cols = []
            zs = [zg]
            rows = []
            for f in range(nfl):
                z0 = zg + f * fh; rows.append((z0 + 0.9, z0 + fh - 0.45))
            for (wb, wt) in rows:
                pass
            zlist = [zg] + [v for rw in rows for v in rw] + [He]
            for j in range(0, len(zlist) - 1, 2):
                B.poly(WALL, [F.p(0, 0, zlist[j]), F.p(L, 0, zlist[j]), F.p(L, 0, zlist[j + 1]), F.p(0, 0, zlist[j + 1])])
            for wb, wt in rows:
                cur = 0.0
                for a, b in cols:
                    B.poly(WALL, [F.p(cur, 0, wb), F.p(a, 0, wb), F.p(a, 0, wt), F.p(cur, 0, wt)])
                    _punched(B, F, a, b, wb, wt); cur = b
                B.poly(WALL, [F.p(cur, 0, wb), F.p(L, 0, wb), F.p(L, 0, wt), F.p(cur, 0, wt)])
            # entrances: centred doors on long facades
            if L > 25:
                c = L / 2
                B.fbox(PFX + "frame", F, c - 3.2, c + 3.2, 0, 2.2, zg - 0.1, zg + 0.25)             # canopy
                for sg in (-1, 1):
                    B.fbox(PFX + "frame", F, c + sg * 0.9 - 0.05, c + sg * 0.9 + 0.05, -0.1, -0.02, 0.0, 3.2)
                B.fbox(PFX + "interior", F, c - 1.8, c + 1.8, -0.3, -0.25, 0, 3.2)
                for k in range(4):
                    B.fbox("g_curb", F, c - 3.0, c + 3.0, 0, 0.35 * (4 - k) + 0.2, 0.22 * k, 0.22 * (k + 1))
        # belt course over base, cornice, parapet
        B.fbox(LIME, F, -0.05, L + 0.05, -0.02, 0.18, zg - 0.05, zg + 0.3)
        B.fbox(LIME, F, -0.05, L + 0.05, -0.02, 0.12, zc - 0.1, zc + 0.15)
        B.fbox(LIME, F, -0.1, L + 0.1, -0.02, 0.38, He - 1.0, He - 0.7)
        B.fbox(LIME, F, -0.15, L + 0.15, -0.02, 0.55, He - 0.7, He - 0.45)
        B.fbox(WALL, F, 0, L, -0.35, 0.0, He - 0.45, He + 0.6)
        B.fbox(LIME, F, -0.05, L + 0.05, -0.42, 0.06, He + 0.6, He + 0.72)
    sc_site.cap(B, PFX + "roof", P, [], He - 0.2)
    # rooftop: mechanical penthouses, units, louvres
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    import random
    rnd = random.Random(2536)
    placed = 0
    cands = [(-150, 375, 10, 16, Ht), (-160, 340, 12, 9, Ht - 1.5), (-110, 318, 10, 8, Ht - 2.0), (-102, 335, 6, 6, He + 3.0),
             (-135, 330, 8, 6, He + 3.5), (-140, 400, 7, 8, He + 3.2)]
    for (cx, cy, w, h, top) in cands:
        corners = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
        if not all(_pip(x, y, P) for x, y in corners): continue
        B.box(PFX + "mech", cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, He - 0.2, top)
        B.box(PFX + "louver", cx - w / 2 - 0.05, cx + w / 2 + 0.05, cy - h / 2 - 0.05, cy + h / 2 + 0.05, top - 0.15, top + 0.1)
        for k in range(int(w // 0.4)):
            x = cx - w / 2 + 0.2 + k * 0.4
            B.box(PFX + "louver", x - 0.04, x + 0.04, cy - h / 2 - 0.1, cy - h / 2, He + 0.8, min(top - 0.5, He + 2.8))
        placed += 1
    for _ in range(400):
        if placed > 18: break
        x = rnd.uniform(min(xs), max(xs)); y = rnd.uniform(min(ys), max(ys))
        w, h = rnd.uniform(1.5, 3.5), rnd.uniform(1.2, 2.5)
        if all(_pip(x + dx, y + dy, P) for dx in (-w / 2 - 1.5, w / 2 + 1.5) for dy in (-h / 2 - 1.5, h / 2 + 1.5)):
            B.box("unit", x - w / 2, x + w / 2, y - h / 2, y + h / 2, He - 0.2, He + 1.4)
            B.cyl(PFX + "louver", x, y, min(w, h) * 0.3, He + 1.4, He + 1.6, seg=16)
            placed += 1
