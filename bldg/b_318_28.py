import sc_site_v1
from sc_lib import *
import random
import sc_site

W = "c_brick2"


def materials(M):
    M["b318_28_dentil"] = mat_paint("b318_28_dentil", (0.86, 0.84, 0.79), rough=0.5)
    M["b318_28_gutter"] = mat_paint("b318_28_gutter", (0.30, 0.42, 0.36), rough=0.4, metallic=0.6)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]                      # CCW: outward normal right of tangent
    rnd = random.Random(31828)
    n = len(P)
    edges = [Frame.between(P[i], P[(i + 1) % n]) for i in range(n)]
    longest = max(range(n), key=lambda i: edges[i][1])
    for i, (F, L) in enumerate(edges):
        sc_site_v1.facade(B, F, L, He, W, "brick", rnd, detail=True, entrance=(i == longest or (L > 14 and i % 2 == 0)))
        if L < 0.5: continue
        # brick corner quoin piers in limestone (Georgian Revival)
        for s0, s1 in ((0.0, 0.45), (L - 0.45, L)):
            for k in range(int((He - 0.7) // 0.6)):
                z = 0.7 + k * 0.6; ext = 0.12 if k % 2 == 0 else 0.0
                B.fbox("c_lime", F, s0 - (ext if s0 == 0 else 0), s1 + (ext if s1 == L else 0), 0.0, 0.04, z, z + 0.3)
        # frieze, dentils and moulded cornice
        B.fbox("c_trim", F, -0.05, L + 0.05, 0.0, 0.10, He - 0.75, He - 0.35)
        nd = int(L / 0.32)
        for k in range(nd):
            s = (k + 0.5) * L / nd
            B.fbox("b318_28_dentil", F, s - 0.07, s + 0.07, 0.10, 0.24, He - 0.35, He - 0.2)
        B.fbox("c_trim", F, -0.25, L + 0.25, 0.0, 0.30, He - 0.2, He - 0.08)
        B.fbox("c_trim", F, -0.4, L + 0.4, 0.0, 0.45, He - 0.08, He + 0.08)
        B.fbox("b318_28_gutter", F, -0.4, L + 0.4, 0.40, 0.55, He + 0.02, He + 0.18)
        # stone belt course over ground floor already from facade; add brick parapet-free eave soffit
    # flat roof behind a brick parapet with limestone coping, membrane deck, rooftop mechanicals
    zr = He + 0.08
    sc_site.cap(B, "c_roofflat", P, [], zr - 0.02)
    for i, (F, L) in enumerate(edges):
        B.fbox(W, F, 0.0, L, -0.3, 0.0, zr, zr + 0.95)
        B.fbox("c_lime", F, -0.05, L + 0.05, -0.36, 0.06, zr + 0.95, zr + 1.07)
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    F, L = edges[longest]
    for k, (s_, w_) in enumerate(((L * 0.3, 2.4), (L * 0.6, 1.6))):
        x, y, _ = F.p(s_, -3.2, 0)
        B.box("unit", x - w_ / 2, x + w_ / 2, y - 0.9, y + 0.9, zr, zr + 1.5)
        B.box("louver", x - w_ / 2 + 0.1, x + w_ / 2 - 0.1, y - 0.92, y - 0.88, zr + 0.2, zr + 1.3)
    t = 3.0
    # chimneys on the wings, near the ridge
    for i in (longest, (longest + n // 2) % n):
        F, L = edges[i]
        x, y, _ = F.p(L * 0.25, -min(t, 2.5), 0)
        ang = math.atan2(F.t[1], F.t[0])
        sc_site.chimney(B, x, y, He, zr + 2.4, W, ang)
        x, y, _ = F.p(L * 0.75, -min(t, 2.5), 0)
        sc_site.chimney(B, x, y, He, zr + 2.4, W, ang)
    # downspouts at convex corners
    for i in range(n):
        F, L = edges[i]
        x, y, _ = F.p(0.6, 0.12, 0)
        B.pipe("b318_28_gutter", (x, y, 0.3), (x, y, He + 0.1), 0.05, seg=8)
