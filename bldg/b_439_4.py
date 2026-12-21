"""439-4: Leverett House towers (F/G Tower, Shepley Bulfinch 1960) - 12-storey brick slab with exposed concrete
floor bands, recessed aluminium windows between brick piers, flat roof with parapet and brick mechanical penthouse."""
from sc_lib import *
import math

K = "b439_4_"


def materials(M):
    M[K + "conc"] = mat_concrete(K + "conc", (0.62, 0.60, 0.56), stain=0.4)
    M[K + "alu"] = mat_paint(K + "alu", (0.30, 0.31, 0.32), metallic=0.8, rough=0.35)
    M[K + "mull"] = mat_paint(K + "mull", (0.26, 0.27, 0.28), metallic=0.8, rough=0.35)
    M[K + "core"] = mat_flat(K + "core", (0.05, 0.05, 0.05))
    M[K + "louver"] = mat_paint(K + "louver", (0.35, 0.35, 0.34), metallic=0.5)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    a2 = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    if a2 < 0: P = P[::-1]
    n = len(P)
    BR, CO, GL, AL, MU = "c_brick2", K + "conc", "c_glass", K + "alu", K + "mull"
    G = 4.2                                   # ground storey
    nf = max(1, int(round((He - 1.2 - G) / 2.85)))
    fh = (He - 1.2 - G) / nf                  # typical storey height
    levels = [0.0, G] + [G + fh * (i + 1) for i in range(nf)]
    top = levels[-1]
    # core (dark interior behind the glass)
    B.prism(K + "core", P, 0.0, top, cap_m=CO)
    # convexity per vertex
    conv = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        conv.append((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) > 0)
    D = 0.38                                   # facade depth outward of footprint
    longest = max(range(n), key=lambda i: math.dist(P[i], P[(i + 1) % n]))
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        e0 = -D if conv[i] else 0.0
        e1 = L + D if conv[(i + 1) % n] else L
        if L < 3.2:
            B.fbox(BR, F, e0, e1, 0, D, 0, He); continue
        # plinth + parapet
        B.fbox(CO, F, e0, e1, 0, D + 0.08, 0, 0.6)
        B.fbox(BR, F, e0, e1, 0, D, top, He - 0.15)
        B.fbox(CO, F, e0 - 0.06 * conv[i], e1 + 0.06 * conv[(i + 1) % n], -0.25, D + 0.06, He - 0.15, He)
        # bays
        nb = max(1, int(round((L - 1.6) / 1.75)))
        pw = 0.55
        bw = (L - 2 * 0.8) / nb
        piers = [(e0, 0.8)] + [(0.8 + k * bw - pw / 2, 0.8 + k * bw + pw / 2) for k in range(1, nb)] + [(L - 0.8, e1)]
        for s0, s1 in piers:
            B.fbox(BR, F, s0, s1, 0, D, 0.6, top)
        # concrete floor bands
        for z in levels[1:]:
            B.fbox(CO, F, e0, e1, 0, D + 0.06, z - 0.32, z + 0.02)
        for k in range(nb):
            w0, w1 = 0.8 + k * bw + (pw / 2 if k else 0), 0.8 + (k + 1) * bw - (pw / 2 if k < nb - 1 else 0)
            for f in range(len(levels) - 1):
                z0, z1 = levels[f] + (0.6 if f == 0 else 0.02), levels[f + 1] - 0.32
                if f == 0:
                    if i == longest and k in (nb // 2 - 1, nb // 2) and nb >= 3:     # entrance doors
                        B.fbox(GL, F, w0, w1, 0.12, 0.14, 0.0, z1)
                        B.fbox(AL, F, w0, w0 + 0.06, 0.08, 0.2, 0, z1); B.fbox(AL, F, w1 - 0.06, w1, 0.08, 0.2, 0, z1)
                        B.fbox(AL, F, w0, w1, 0.08, 0.2, 2.3, 2.38)
                        B.fbox(MU, F, (w0 + w1) / 2 - 0.03, (w0 + w1) / 2 + 0.03, 0.08, 0.2, 0, 2.3)
                        B.fbox(MU, F, w0 + 0.15, w1 - 0.15, 0.2, 0.24, 1.0, 1.04)
                        continue
                    B.fbox(GL, F, w0, w1, 0.12, 0.14, z0, z1)
                    B.fbox(AL, F, w0, w1, 0.08, 0.2, z0, z0 + 0.08)
                    B.fbox(AL, F, w0, w1, 0.08, 0.2, z1 - 0.08, z1)
                    B.fbox(AL, F, w0, w1, 0.08, 0.2, 2.6, 2.66)
                    continue
                # typical: low brick spandrel, recessed window with sill
                zs = z0 + 0.75
                B.fbox(BR, F, w0, w1, 0, D - 0.12, z0, zs)
                B.fbox(CO, F, w0 - 0.02, w1 + 0.02, D - 0.12, D + 0.04, zs - 0.06, zs)        # sill
                B.fbox(GL, F, w0, w1, 0.12, 0.14, zs, z1)
                fw = 0.05
                B.fbox(AL, F, w0, w0 + fw, 0.08, 0.2, zs, z1); B.fbox(AL, F, w1 - fw, w1, 0.08, 0.2, zs, z1)
                B.fbox(AL, F, w0, w1, 0.08, 0.2, zs, zs + fw); B.fbox(AL, F, w0, w1, 0.08, 0.2, z1 - fw, z1)
                zt = zs + (z1 - zs) * 0.62                                                     # hopper transom
                B.fbox(MU, F, w0, w1, 0.09, 0.19, zt - 0.025, zt + 0.025)
                m = (w0 + w1) / 2
                B.fbox(MU, F, m - 0.025, m + 0.025, 0.09, 0.19, zs, zt)
        # entrance canopy
        if i == longest and nb >= 3:
            c0, c1 = 0.8 + (nb // 2 - 1) * bw - 0.4, 0.8 + (nb // 2 + 1) * bw + 0.4
            B.fbox(CO, F, c0, c1, D, D + 2.6, 3.1, 3.35)
            B.fbox(AL, F, c0, c1, D + 2.45, D + 2.6, 2.95, 3.1)
    # roof membrane
    B.prism("c_roofflat", P, top, top + 0.05, top=True)
    # mechanical / elevator penthouse
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    Q = [(cx + (p[0] - cx) * 0.42, cy + (p[1] - cy) * 0.42) for p in P]
    Hp = min(Ht, top + 9.0)
    B.prism(BR, Q, top, Hp - 0.4, cap_m=CO)
    B.prism(CO, Q, Hp - 0.4, Hp)
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]
        F, L = Frame.between(a, b)
        if L < 3: continue
        B.fbox(CO, F, -0.1, L + 0.1, 0, 0.08, Hp - 0.5, Hp)
        # louvres
        l0, l1 = L * 0.3, L * 0.7
        for k in range(10):
            z = top + 3.0 + k * 0.2
            B.fbox(K + "louver", F, l0, l1, 0.0, 0.08, z, z + 0.06)
        B.fbox(AL, F, l0 - 0.06, l1 + 0.06, 0, 0.1, top + 2.9, top + 3.0)
        B.fbox(AL, F, l0 - 0.06, l1 + 0.06, 0, 0.1, top + 5.0, top + 5.1)
    # rooftop units, vents, antenna
    for dx, dy in ((0.7, 0.0), (-0.65, 0.1)):
        px = cx + (P[longest][0] - cx) * dx; py = cy + (P[longest][1] - cy) * dx + dy
        B.box("unit", px - 1.2, px + 1.2, py - 0.8, py + 0.8, top, top + 1.4)
    for p in P[::2]:
        vx = cx + (p[0] - cx) * 0.7; vy = cy + (p[1] - cy) * 0.7
        B.cyl(K + "alu", vx, vy, 0.18, top, top + 0.9, seg=12)
    B.pipe(K + "mull", (cx, cy, Hp), (cx, cy, Hp + 5.0), 0.06)
