import sc_site_v1
"""318-21: Matthews Hall, Harvard Yard (Peabody & Stearns 1872) - High Victorian Gothic freshman dorm:
red brick with sandstone belt courses, stepped bays along a long N-S plan, steep polychrome slate roof with
gabled wall dormers and tall chimney stacks."""
from sc_lib import *
import random, math
import sc_site


def materials(M):
    M["b318_21_brick"] = mat_pbr("B318_Brick", "red_brick_03", 1.4, (0.22, 0.075, 0.05), sat=1.05, streak=0.3, ao=0.45,
                                  ao_dist=0.5, mottle=0.2, nstrength=1.2, rot2=0.0)
    M["b318_21_stone"] = mat_pbr("B318_Sandstone", "white_plaster_02", 1.5, (0.42, 0.33, 0.25), sat=0.6, streak=0.35, ao=0.5,
                                  ao_dist=0.3, mottle=0.12)
    M["b318_21_muntin"] = mat_paint("B318_Muntin", (0.06, 0.05, 0.04), rough=0.5)


def _ccw(P):
    a = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))
    return P if a > 0 else P[::-1]


def build(B, r, P, He, Ht):
    rnd = random.Random(31821)
    P = _ccw([tuple(p) for p in P])
    W, S = "b318_21_brick", "b318_21_stone"
    n = len(P)
    pitch = 52.0
    # --- walls with real openings ---
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L < 0.05: continue
        sc_site_v1.facade(B, F, L, He, W, "brick", rnd, detail=True, entrance=(L > 12 and i % 3 == 0))
        if L > 2.4:
            # stone string course at window-head level of each floor + a band at sill level (Victorian polychromy)
            for zz in (4.2 + 3.7 * k - 0.55 for k in range(5)):
                if zz < He - 0.8: B.fbox(S, F, -0.02, L + 0.02, 0.0, 0.04, zz, zz + 0.16)
        # corbelled brick + stone cornice at the eave
        B.fbox(W, F, -0.05, L + 0.05, 0.0, 0.12, He - 0.7, He - 0.35)
        B.fbox(S, F, -0.1, L + 0.1, 0.0, 0.22, He - 0.35, He - 0.2)
        B.fbox("c_trim", F, -0.15, L + 0.15, 0.0, 0.35, He - 0.2, He)
        # gabled wall dormers on long elevations
        if L > 7.5:
            k = max(1, int(L // 9))
            for j in range(k):
                c = L * (j + 0.5) / k; w = 3.0; h = 2.2; gh = w / 2 * math.tan(math.radians(pitch))
                d = -2.0
                B.fbox(W, F, c - w / 2, c + w / 2, d, 0.0, He, He + h)
                B.poly(W, [F.p(c - w / 2, 0, He + h), F.p(c + w / 2, 0, He + h), F.p(c, 0, He + h + gh)])
                # window in dormer face
                B.fbox("c_glass", F, c - 0.55, c + 0.55, 0.0, 0.02, He + 0.35, He + h - 0.1)
                B.fbox("b318_21_muntin", F, c - 0.03, c + 0.03, 0.02, 0.05, He + 0.35, He + h - 0.1)
                B.fbox("b318_21_muntin", F, c - 0.55, c + 0.55, 0.02, 0.05, He + 1.1, He + 1.16)
                B.fbox(S, F, c - 0.75, c + 0.75, 0.0, 0.1, He + 0.2, He + 0.35)
                B.fbox(S, F, c - 0.75, c + 0.75, 0.0, 0.08, He + h - 0.1, He + h + 0.1)
                # gable roof planes
                for sgn in (-1, 1):
                    e = c + sgn * (w / 2 + 0.2)
                    B.hexa("c_slate_poly", [F.p(c, 0.25, He + h + gh + 0.05), F.p(e, 0.25, He + h - 0.15), F.p(e, d - 1.0, He + h - 0.15), F.p(c, d - 1.0, He + h + gh + 0.05),
                                            F.p(c, 0.25, He + h + gh + 0.2), F.p(e, 0.25, He + h), F.p(e, d - 1.0, He + h), F.p(c, d - 1.0, He + h + gh + 0.2)][::1] if sgn > 0 else
                           [F.p(e, 0.25, He + h - 0.15), F.p(c, 0.25, He + h + gh + 0.05), F.p(c, d - 1.0, He + h + gh + 0.05), F.p(e, d - 1.0, He + h - 0.15),
                            F.p(e, 0.25, He + h), F.p(c, 0.25, He + h + gh + 0.2), F.p(c, d - 1.0, He + h + gh + 0.2), F.p(e, d - 1.0, He + h)])
                B.fbox("c_copper", F, c - 0.04, c + 0.04, -0.04, 0.3, He + h + gh + 0.15, He + h + gh + 0.9)   # finial
    # --- roof: flat lead deck over the jagged eave outline, steep hipped slate roof on the inset oriented rectangle ---
    B.poly("c_slate", [(p[0], p[1], He) for p in P])
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    sxx = sum((p[0] - cx) ** 2 for p in P); syy = sum((p[1] - cy) ** 2 for p in P); sxy = sum((p[0] - cx) * (p[1] - cy) for p in P)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy); ux, uy = math.cos(ang), math.sin(ang)
    proj = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in P]; lo, hi = min(proj), max(proj)
    pv = [-(p[0] - cx) * uy + (p[1] - cy) * ux for p in P]; vlo, vhi = sorted(pv)[2], sorted(pv)[-3]
    ins = 0.6
    lo2, hi2, vlo, vhi = lo + ins, hi - ins, vlo + ins, vhi - ins
    R = [(cx + ux * s_ - uy * v_, cy + uy * s_ + ux * v_) for s_, v_ in ((lo2, vlo), (hi2, vlo), (hi2, vhi), (lo2, vhi))]
    hw = (vhi - vlo) / 2
    t = hw; zr = He + min(t * math.tan(math.radians(pitch)), max(Ht - He + 1.5, 4.5))
    def Q(s_, v_, z): return (cx + ux * s_ - uy * v_, cy + uy * s_ + ux * v_, z)
    ra, rb = lo2 + t, hi2 - t
    # explicit hipped roof (CCW from above -> normals up/out)
    vm = (vlo + vhi) / 2
    vm0 = vm
    for quad in ([Q(lo2, vlo, He), Q(hi2, vlo, He), Q(rb, vm, zr), Q(ra, vm, zr)], [Q(hi2, vhi, He), Q(lo2, vhi, He), Q(ra, vm, zr), Q(rb, vm, zr)],
                 [Q(hi2, vlo, He), Q(hi2, vhi, He), Q(rb, vm, zr)], [Q(lo2, vhi, He), Q(lo2, vlo, He), Q(ra, vm, zr)]):
        B.poly("c_slate_poly", quad)
    a_ = (cx + ux * (lo2 + t) - uy * vm, cy + uy * (lo2 + t) + ux * vm); b_ = (cx + ux * (hi2 - t) - uy * vm, cy + uy * (hi2 - t) + ux * vm)
    B.beam("c_copper", (a_[0], a_[1], zr + 0.08), (b_[0], b_[1], zr + 0.08), w=0.25, h=0.18)          # copper ridge roll
    for k in range(int((hi2 - lo2 - 2 * t) // 0.6)):                                                     # ridge cresting
        s_ = lo2 + t + 0.3 + 0.6 * k
        x, y = cx + ux * s_ - uy * vm, cy + uy * s_ + ux * vm
        B.cyl("b318_21_muntin", x, y, 0.025, zr + 0.17, zr + 0.6, seg=6)
    cy0 = cy
    # tall chimney stacks along the spine
    for k in range(5):
        s = lo2 + t + (hi2 - lo2 - 2 * t) * (0.05 + 0.9 * k / 4)
        x, y = cx + ux * s - uy * vm, cy + uy * s + ux * vm
        sc_site.chimney(B, x, y, He, zr + 1.8, W, ang=ang)
        B.fbox(S, Frame(x - ux * 0.62, y - uy * 0.62, ux, uy), 0, 1.24, -0.42, 0.42, zr + 0.9, zr + 1.05)
