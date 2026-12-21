import sc_site_v1
from sc_lib import *
import random
import sc_site

W = "c_brick1"


def materials(M):
    M["b318_4_dentil"] = mat_paint("b318_4_dentil", (0.88, 0.86, 0.80), rough=0.5)
    M["b318_4_gutter"] = mat_paint("b318_4_gutter", (0.32, 0.45, 0.38), rough=0.4, metallic=0.6)


def build(B, r, P, He, Ht):
    """Georgian Revival brick hall (Harvard Law / Littauer precinct): Flemish-bond brick, limestone quoins,
    belt courses, dentil cornice, slate hip roof with shed dormers and paired end chimneys."""
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    rnd = random.Random(3184)
    n = len(P)
    edges = [Frame.between(P[i], P[(i + 1) % n]) for i in range(n)]
    longest = max(range(n), key=lambda i: edges[i][1])
    for i, (F, L) in enumerate(edges):
        sc_site_v1.facade(B, F, L, He, W, "brick", rnd, detail=True, entrance=(i == longest or (L > 14 and i % 2 == 0)))
        if L < 0.5: continue
        if L > 1.2:
            for s0, s1 in ((0.0, 0.5), (L - 0.5, L)):
                for k in range(int((He - 1.2) // 0.6)):
                    z = 0.7 + k * 0.6; ext = 0.14 if k % 2 == 0 else 0.0
                    B.fbox("c_lime", F, s0 - (ext if s0 == 0 else 0), s1 + (ext if s1 == L else 0), 0.0, 0.045, z, z + 0.3)
        # frieze, dentils, moulded cornice and gutter
        B.fbox("c_trim", F, -0.05, L + 0.05, 0.0, 0.10, He - 0.7, He - 0.35)
        nd = int(L / 0.3)
        for k in range(nd):
            s = (k + 0.5) * L / nd
            B.fbox("b318_4_dentil", F, s - 0.06, s + 0.06, 0.10, 0.22, He - 0.35, He - 0.22)
        B.fbox("c_trim", F, -0.25, L + 0.25, 0.0, 0.32, He - 0.22, He - 0.08)
        B.fbox("c_trim", F, -0.45, L + 0.45, 0.0, 0.50, He - 0.08, He + 0.1)
        B.fbox("b318_4_gutter", F, -0.45, L + 0.45, 0.45, 0.60, He + 0.02, He + 0.2)
    # slate hip roof springing from the cornice
    zr = He + 0.1
    pitch = 38.0
    F0, L0 = edges[longest]
    ux, uy = F0.t; vx, vy = -uy, ux
    us = [p[0] * ux + p[1] * uy for p in P]; vs = [p[0] * vx + p[1] * vy for p in P]
    u0, u1, v0, v1 = min(us) - 0.45, max(us) + 0.45, min(vs) - 0.45, max(vs) + 0.45
    W2 = (v1 - v0) / 2; rise = Ht - zr; tn = rise / W2
    def q(u, v, z): return (u * ux + v * vx, u * uy + v * vy, z)
    vm = (v0 + v1) / 2; ua, ub = u0 + W2, u1 - W2
    if ub < ua: ua = ub = (u0 + u1) / 2
    A, Bq, C, D = q(u0, v0, zr), q(u1, v0, zr), q(u1, v1, zr), q(u0, v1, zr)
    Ra, Rb = q(ua, vm, Ht), q(ub, vm, Ht)
    for f in ([A, Bq, Rb, Ra], [Bq, C, Rb], [C, D, Ra, Rb], [D, A, Ra]):
        B.poly("c_slate", f)
    B.poly("c_trim", [A, D, C, Bq])                                          # soffit
    B.beam("c_copper", Ra, Rb, w=0.22, h=0.14)                                  # ridge cap
    for e in ((A, Ra), (Bq, Rb), (C, Rb), (D, Ra)):
        B.beam("c_copper", e[0], e[1], w=0.2, h=0.1)                            # hip flashing
    # shed dormers on both long slopes
    for side in (0, 1):
        n_d = max(2, int((u1 - u0 - 2 * W2) // 3.2) + 2)
        for k in range(n_d):
            uc = u0 + W2 * 0.8 + (u1 - u0 - 1.6 * W2) * (k + 0.5) / n_d
            if side == 0: Fd = Frame(*q(uc - 0.7, v0, 0)[:2], ux, uy)
            else: Fd = Frame(*q(uc + 0.7, v1, 0)[:2], -ux, -uy)
            setb = 1.4; zf = zr + setb * tn; zt = zf + 1.5; dep = (zt + 0.2 - zr) / tn
            B.fbox("c_trim", Fd, 0.0, 1.4, -dep, -setb, zf - 0.3, zt)
            B.fbox("c_trim", Fd, -0.08, 1.48, -setb - 0.04, -setb + 0.06, zf - 0.3, zt + 0.12)
            B.poly("c_glass", [Fd.p(0.2, -setb + 0.07, zf + 0.05), Fd.p(1.2, -setb + 0.07, zf + 0.05), Fd.p(1.2, -setb + 0.07, zt - 0.15), Fd.p(0.2, -setb + 0.07, zt - 0.15)])
            B.fbox("b318_4_dentil", Fd, 0.67, 0.73, -setb + 0.06, -setb + 0.1, zf + 0.05, zt - 0.15)
            B.fbox("b318_4_dentil", Fd, 0.2, 1.2, -setb + 0.06, -setb + 0.1, (zf + zt) / 2 - 0.03, (zf + zt) / 2 + 0.03)
            B.hexa("c_slate", [Fd.p(-0.15, -setb + 0.2, zt + 0.05), Fd.p(1.55, -setb + 0.2, zt + 0.05), Fd.p(1.55, -dep - 0.3, zt + 0.3), Fd.p(-0.15, -dep - 0.3, zt + 0.3),
                               Fd.p(-0.15, -setb + 0.2, zt + 0.15), Fd.p(1.55, -setb + 0.2, zt + 0.15), Fd.p(1.55, -dep - 0.3, zt + 0.4), Fd.p(-0.15, -dep - 0.3, zt + 0.4)])
    t = W2
    # chimneys near the two ends of the long axis
    F, L = edges[longest]
    ang = math.atan2(F.t[1], F.t[0])
    dd = -min(max(t, 1.0), 4.0)
    for uc in (ua - 0.3, ub + 0.3):
        x, y, _ = q(uc, vm, 0)
        sc_site.chimney(B, x, y, He, Ht + 1.0, W, ang)
    # downspouts
    for i in range(n):
        F, L = edges[i]
        if L < 3: continue
        x, y, _ = F.p(0.75, 0.12, 0)
        B.pipe("b318_4_gutter", (x, y, 0.2), (x, y, He + 0.1), 0.05, seg=8)
