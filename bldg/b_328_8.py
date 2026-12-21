import sc_site_v1
"""328-8: Adams House (Westmorly Court / Randolph Hall block), Bow-Plympton-Linden St, Harvard.
Gold Coast-era (1898-1902) five-storey red-brick dormitory with rounded corner bays: granite water table,
limestone belt courses, flat-arched stone lintels and sills over double-hung sash, a modillioned limestone
cornice, steep slate roof with shed dormers and brick chimneys."""
from sc_lib import *
import math, random
import sc_site

PFX = "b328_8_"


def materials(M):
    M.update({
        PFX + "modillion": mat_paint("B328_8_Modillion_Stone", (0.55, 0.52, 0.46), rough=0.6, dirt=0.3),
        PFX + "gutter": mat_paint("B328_8_Gutter_Copper", (0.12, 0.25, 0.19), rough=0.5, metallic=0.3, dirt=0.2),
    })


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    rnd = random.Random(3288)
    wall = "c_brick1"; n = len(P)
    edges = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        edges.append((F, L))
    longest = sorted(L for _, L in edges)[-3] if len(edges) >= 3 else 0
    S = sc_site.make_spec("brick", wall, rnd, He, abs(sc_site.area(P)), "328-8")
    S.update(mun=(3, 2), lintel="keystone", belts=True, quoins=False, fire=False, ac=0.03)
    for F, L in edges:
        ent = L >= longest and L > 12
        sc_site_v1.facade(B, F, L, He, S, rnd, door=ent)
        if L < 2.4:                                              # rounded bays: granite base + belt course still wrap
            B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.07, 0.0, 0.65)
        # entablature: limestone frieze, modillions, projecting corona, copper gutter
        B.fbox("c_lime", F, -0.05, L + 0.05, 0.0, 0.10, He - 1.05, He - 0.55)
        B.fbox("c_lime", F, -0.08, L + 0.08, 0.0, 0.18, He - 0.55, He - 0.42)
        if L > 1.0:
            k = int(L / 0.6)
            for j in range(k):
                s = (j + 0.5) * L / k
                B.fbox(PFX + "modillion", F, s - 0.08, s + 0.08, 0.18, 0.48, He - 0.42, He - 0.28)
        B.fbox("c_lime", F, -0.12, L + 0.12, 0.0, 0.55, He - 0.28, He - 0.08)
        B.fbox(PFX + "gutter", F, -0.12, L + 0.12, 0.45, 0.62, He - 0.08, He + 0.05)
    # roof: steep slate mansard (hip on concave plan is unreliable) to a flat deck, dormers on long walls
    D = 1.7; hm = min(4.2, max(1.5, Ht - He - 1.0)); zt = He + hm
    Q = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1 = (b[0] - a[0], b[1] - a[1]); e2 = (c[0] - b[0], c[1] - b[1])
        l1 = math.hypot(*e1) or 1; l2 = math.hypot(*e2) or 1
        n1 = (-e1[1] / l1, e1[0] / l1); n2 = (-e2[1] / l2, e2[0] / l2)    # inward normals (CCW)
        mx, my = n1[0] + n2[0], n1[1] + n2[1]; ml = math.hypot(mx, my)
        if ml < 1e-3: mx, my, k = n1[0], n1[1], D
        else:
            mx, my = mx / ml, my / ml; k = min(D / max(0.35, mx * n1[0] + my * n1[1]), D * 2.2)
        Q.append((b[0] + mx * k, b[1] + my * k))
    for i in range(n):
        j = (i + 1) % n
        B.poly("c_slate", [(P[i][0], P[i][1], He), (P[j][0], P[j][1], He), (Q[j][0], Q[j][1], zt), (Q[i][0], Q[i][1], zt)])
    sc_site.cap(B, "c_roofflat", Q, [], zt)
    for i in range(n):
        F, L = Frame.between(Q[i], Q[(i + 1) % n])
        if L > 0.3: B.fbox("c_lime", F, 0, L, -0.05, 0.12, zt - 0.05, zt + 0.15)
    tn = hm / D
    for F, L in edges:
        if L < 7: continue
        m = int((L - 2) // 3.4)
        for j in range(m):
            c = 1 + (L - 2) * (j + 0.5) / m; w = 1.3
            zb = He + 0.6 * tn; zh = zb + 1.7; q = min(D - 0.05, (zh + 0.3 - He) / tn)
            B.fbox(wall, F, c - w / 2, c + w / 2, -q, -0.6, He, zh)                # cheeks
            B.fbox("c_trim", F, c - w / 2 + 0.1, c + w / 2 - 0.1, -0.62, -0.55, zb + 0.15, zh - 0.15)
            B.poly("c_glass", [F.p(c - w / 2 + 0.18, -0.54, zb + 0.23), F.p(c + w / 2 - 0.18, -0.54, zb + 0.23),
                               F.p(c + w / 2 - 0.18, -0.54, zh - 0.23), F.p(c - w / 2 + 0.18, -0.54, zh - 0.23)])
            B.fbox(PFX + "modillion", F, c - 0.02, c + 0.02, -0.55, -0.51, zb + 0.23, zh - 0.23)
            B.fbox(PFX + "modillion", F, c - w / 2 + 0.18, c + w / 2 - 0.18, -0.55, -0.51, (zb + zh) / 2 - 0.02, (zb + zh) / 2 + 0.02)
            # pedimented copper-capped head
            B.hexa(PFX + "gutter", [F.p(c - w / 2 - 0.1, -0.45, zh), F.p(c + w / 2 + 0.1, -0.45, zh), F.p(c + w / 2 + 0.1, -q, zh), F.p(c - w / 2 - 0.1, -q, zh),
                                    F.p(c - 0.05, -0.45, zh + 0.5), F.p(c + 0.05, -0.45, zh + 0.5), F.p(c + 0.05, -q, zh + 0.5), F.p(c - 0.05, -q, zh + 0.5)])
    # chimneys rising off the mansard deck
    for F, L in edges:
        if L < 14: continue
        for s in (L * 0.25, L * 0.75):
            x, y, _ = F.p(s, -D - 0.9, 0)
            sc_site.chimney(B, x, y, zt - 0.2, max(zt + 1.5, Ht), "c_brick2", math.atan2(F.t[1], F.t[0]))
