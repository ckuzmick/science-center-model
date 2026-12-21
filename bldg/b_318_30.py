import sc_site_v1
"""318-30: three-storey Georgian-revival brick block with rounded corner bay (Mass Ave / Plympton-Bow St area),
slate hipped roof with dormers and chimneys, granite base, limestone belt courses, modillion cornice."""
from sc_lib import *
import math, random
import sc_site

def materials(M):
    M["b318_30_brick"] = M.get("c_brick2") or mat_paint("b318_30_brick", (0.30, 0.10, 0.07))
    M["b318_30_cornice"] = mat_paint("b318_30_cornice", (0.86, 0.85, 0.80), rough=0.5)
    M["b318_30_deck"] = mat_membrane("b318_30_deck")
    M["b318_30_modillion"] = mat_paint("b318_30_modillion", (0.86, 0.85, 0.80), rough=0.5)

def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    rnd = random.Random(31830)
    n = len(P)
    wall = "b318_30_brick"
    n = len(P)
    edges = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        edges.append((F, L))
    longest = max(L for F, L in edges)
    for F, L in edges:
        if L > 2.5:
            sc_site_v1.facade(B, F, L, He, wall, "brick", rnd, detail=True, entrance=(L == longest))
        else:                                               # curved corner bay: narrow segments, one window per floor
            B.poly(wall, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
            B.fbox("g_curb", F, -0.02, L + 0.02, 0.0, 0.07, 0.0, 0.65)
            for zz in (4.2, 7.4):
                B.fbox("c_lime", F, -0.02, L + 0.02, 0.0, 0.05, zz - 0.12, zz + 0.06)
        if L > 2.5:                                          # attic-storey windows (third floor) on the facade bays
            bay, ww = sc_site_v1.STYLES["brick"][0], sc_site_v1.STYLES["brick"][1]
            k = int((L - 0.9) // bay); mg = (L - k * bay) / 2
            for j in range(k):
                a = mg + j * bay + (bay - ww) / 2; b = a + ww; zb, zt2 = 7.95, 9.55
                B.poly("c_glass", [F.p(a, 0.012, zb), F.p(b, 0.012, zb), F.p(b, 0.012, zt2), F.p(a, 0.012, zt2)])
                for (s0, s1, z0, z1) in ((a, b, zb, zb + 0.06), (a, b, zt2 - 0.06, zt2), (a, a + 0.06, zb, zt2), (b - 0.06, b, zb, zt2),
                                         (a, b, (zb + zt2) / 2 - 0.03, (zb + zt2) / 2 + 0.03), ((a + b) / 2 - 0.018, (a + b) / 2 + 0.018, zb, zt2)):
                    B.fbox("c_trim", F, s0, s1, 0.0, 0.05, z0, z1)
                B.fbox("c_lime", F, a - 0.08, b + 0.08, 0.0, 0.08, zb - 0.09, zb)
                B.fbox("c_lime", F, a - 0.12, b + 0.12, 0.0, 0.03, zt2, zt2 + 0.26)
        # cornice: frieze, modillions, crown
        B.fbox("b318_30_cornice", F, -0.05, L + 0.05, 0.0, 0.12, He - 0.75, He - 0.35)
        B.fbox("b318_30_cornice", F, -0.15, L + 0.15, 0.0, 0.45, He - 0.35, He - 0.2)
        B.fbox("b318_30_cornice", F, -0.2, L + 0.2, 0.0, 0.6, He - 0.2, He)
        k = int(L // 0.6)
        for j in range(k):
            s = (L - k * 0.6) / 2 + j * 0.6 + 0.3
            B.fbox("b318_30_modillion", F, s - 0.07, s + 0.07, 0.12, 0.42, He - 0.35 - 0.14, He - 0.35)
    # mansard-hipped slate roof: offset ring (mitred) rises to a flat membrane deck with copper ridge roll
    rise = max(1.5, Ht - He); t = 3.2; zt = He + rise
    def offset(Q, d):
        out = []
        for i in range(len(Q)):
            a, b, c = Q[i - 1], Q[i], Q[(i + 1) % len(Q)]
            def nl(p, q):
                L = math.hypot(q[0] - p[0], q[1] - p[1]); return (-(q[1] - p[1]) / L, (q[0] - p[0]) / L)
            n1, n2 = nl(a, b), nl(b, c); mx, my = n1[0] + n2[0], n1[1] + n2[1]; ml = math.hypot(mx, my)
            if ml < 1e-6: mx, my, ml = n1[0], n1[1], 1.0
            mx, my = mx / ml, my / ml; cs = max(0.35, mx * n1[0] + my * n1[1])
            out.append((b[0] + mx * d / cs, b[1] + my * d / cs))
        return out
    E = offset(P, -0.25)                                    # eave overhang
    I = offset(P, t)
    for i in range(n):
        j = (i + 1) % n
        B.poly("c_slate", [(*E[i], He), (*E[j], He), (*I[j], zt), (*I[i], zt)])
        B.poly("b318_30_cornice", [(*P[j], He - 0.001), (*P[i], He - 0.001), (*E[i], He - 0.001), (*E[j], He - 0.001)])
        B.beam("c_copper", (*I[i], zt + 0.05), (*I[j], zt + 0.05), w=0.18, h=0.12)
    sc_site.cap(B, "b318_30_deck", I, [], zt)
    pitch = math.degrees(math.atan2(rise, t + 0.25))
    tn = (rise) / (t + 0.25)
    # pedimented dormers on the slope, aligned over window bays
    for F, L in edges:
        if L < 8: continue
        k = int((L - 2) // 3.6)
        for j in range(k):
            c = 1 + (L - 2) * (j + 0.5) / k; w = 1.3
            dz = 1.0; zf = He + 0.9 * tn; zr = zf + 1.5; q = min(t, (zr + 0.3 - He) / tn - 0.25)
            B.fbox(wall, F, c - w / 2, c + w / 2, -q, -0.9, zf - 0.6, zr)
            B.poly("c_glass", [F.p(c - w / 2 + 0.2, -0.88, zf), F.p(c + w / 2 - 0.2, -0.88, zf), F.p(c + w / 2 - 0.2, -0.88, zr - 0.2), F.p(c - w / 2 + 0.2, -0.88, zr - 0.2)])
            B.fbox("c_trim", F, c - w / 2 + 0.15, c + w / 2 - 0.15, -0.9, -0.84, zf - 0.05, zf)
            B.fbox("c_trim", F, c - 0.025, c + 0.025, -0.9, -0.86, zf, zr - 0.2)
            B.fbox("c_trim", F, c - w / 2 + 0.2, c + w / 2 - 0.2, -0.9, -0.86, (zf + zr) / 2 - 0.02, (zf + zr) / 2 + 0.02)
            B.fbox("b318_30_cornice", F, c - w / 2 - 0.1, c + w / 2 + 0.1, -0.95, -0.8, zr, zr + 0.12)
            B.hexa("c_slate", [F.p(c - w / 2 - 0.15, -0.8, zr + 0.12), F.p(c + w / 2 + 0.15, -0.8, zr + 0.12), F.p(c + 0.05, -0.8, zr + 0.7), F.p(c - 0.05, -0.8, zr + 0.7),
                               F.p(c - w / 2 - 0.15, -q - 0.1, zr + 0.12), F.p(c + w / 2 + 0.15, -q - 0.1, zr + 0.12), F.p(c + 0.05, -q - 0.1, zr + 0.7), F.p(c - 0.05, -q - 0.1, zr + 0.7)])
    # chimneys at the ends of the longest wall; rooftop units on the deck
    for F, L in edges:
        if L == longest:
            for s in (2.5, L - 2.5):
                x, y, _ = F.p(s, -t - 0.6, 0)
                sc_site.chimney(B, x, y, He, zt + 1.6, wall, math.atan2(F.t[1], F.t[0]))
    cx = sum(p[0] for p in I) / n; cy = sum(p[1] for p in I) / n
    B.box("unit", cx - 1.4, cx + 1.4, cy - 0.9, cy + 0.9, zt, zt + 1.3)
    B.box("louver", cx - 1.3, cx + 1.3, cy - 0.92, cy - 0.9, zt + 0.2, zt + 1.1)
    B.cyl("alu", cx + 3, cy, 0.35, zt, zt + 1.0, seg=12)
