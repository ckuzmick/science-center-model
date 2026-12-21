"""Memorial Hall, Harvard (Ware & Van Brunt 1870-78): Annenberg Hall (nave), Memorial Transept, Sanders Theatre apse,
crossing tower (spire burnt 1956, rebuilt to the 1878 design 1999 by CBT: no clocks; copper lucarnes, finials, iron cresting).
High Victorian Gothic: red brick with bands of tar-dipped black brick and buff Ohio/Nova Scotia sandstone, polychrome slate.
Geometry derived from sc_landmarks.memorial_hall; all material keys remapped to the b266_20_ prefix via a Builder proxy."""
import math
import sc_landmarks as LM
from sc_landmarks import (LF, Frame, shape, wall, reveal, arch_bar, offset_outline, gothic_window, course, gable_roof,
                          cresting, pinnacle, buttress, corbel_cornice, base_course, gable_coping, _pbr, _bands,
                          _poly_slate_post, _leaded_glass, mat_paint, mat_pbr, BRICK_MH)

T = "b266_20_"
REN = {"cap": "cap_dentil", "clockhand": "clockhand_rail", "lead": "lead", "iron": "iron_rail", "gold": "gold_crest"}
def key(m):
    if isinstance(m, str) and m.startswith("lm_"):
        k = m[3:]; return T + REN.get(k, k)
    return m

class KB:
    """Builder proxy: rewrites lm_* material keys to this module's own keys."""
    def __init__(s, B): s._B = B
    def __getattr__(s, n):
        f = getattr(s._B, n)
        if not callable(f): return f
        def g(m, *a, **k): return f(key(m), *a, **k)
        return g

def materials(M):
    sand = (0.50, 0.42, 0.31)
    M.update({
        T + "mh_brick": _pbr("B266_20_Brick", "brick_wall_02", 1.8, BRICK_MH, sat=1.05, streak=0.22, ao=0.5, ao_dist=0.5, mottle=0.16, nstrength=1.2,
                             post=_bands([(0.0, (1, 1, 1)), (0.80, (0.30, 0.28, 0.28)), (0.86, (1, 1, 1))], 1.45)),
        T + "sand": _pbr("B266_20_Sandstone", "white_plaster_02", 1.4, sand, sat=0.6, streak=0.35, ao=0.5, ao_dist=0.3, mottle=0.18, joint_v=0.55, joint_u=0.9, joint_w=0.008),
        T + "tracery": _pbr("B266_20_Tracery", "white_plaster_02", 1.0, (0.46, 0.39, 0.29), sat=0.6, streak=0.3, mottle=0.15),
        T + "cap_dentil": _pbr("B266_20_Carved", "white_plaster_02", 1.0, (0.48, 0.41, 0.31), sat=0.6, streak=0.25, mottle=0.1),
        T + "slate_poly": _pbr("B266_20_Slate_Poly", "roof_slates_02", 1.6, (0.105, 0.10, 0.11), sat=0.35, mottle=0.25, nstrength=1.3, rough_min=0.4, post=_poly_slate_post),
        T + "slate": _pbr("B266_20_Slate", "roof_slates_02", 1.6, (0.10, 0.10, 0.11), sat=0.35, mottle=0.3, nstrength=1.3, rough_min=0.4),
        T + "lead": _leaded_glass("B266_20_Leaded"),
        T + "glass": LM._sash_glass("B266_20_Sash"),
        T + "iron_rail": mat_paint("B266_20_Iron", (0.018, 0.018, 0.017), rough=0.5, metallic=0.6, dirt=0.05),
        T + "crest": mat_paint("B266_20_Cresting", (0.02, 0.022, 0.02), rough=0.5, metallic=0.6, dirt=0.05),
        T + "gold_crest": mat_paint("B266_20_Gilding", (0.85, 0.60, 0.22), rough=0.22, metallic=1.0, dirt=0.03),
        T + "copper": mat_pbr("B266_20_Copper", "rust_coarse_01", 2.0, (0.17, 0.32, 0.25), sat=0.35, mottle=0.3, streak=0.4, rough_min=0.45),
        T + "oak": mat_pbr("B266_20_Oak", "painted_plaster_wall", 1.0, (0.09, 0.045, 0.022), sat=0.8, joint_u=0.16, joint_w=0.01, streak=0.2, rot2=0.0),
        T + "granite": _pbr("B266_20_Granite", "granite_tile", 1.2, (0.33, 0.32, 0.31), sat=0.3, streak=0.2, mottle=0.12, joint_v=0.6, joint_u=1.3, joint_w=0.006),
        T + "white": mat_pbr("B266_20_Paint", "painted_plaster_wall", 2.0, (0.72, 0.71, 0.67), sat=0.2, streak=0.2, ao=0.35, mottle=0.05, rot2=0.0),
        T + "roof": mat_pbr("B266_20_Roof_Flat", "concrete_floor_worn_001", 3.0, (0.34, 0.34, 0.33), sat=0.2, stains=0.5, stain_size=12.0, seams=0.4, mottle=0.15),
    })

def build(B, r, P, He, Ht):
    memorial_hall(KB(B), r, P, He, Ht)

def memorial_hall(B, r, P, He, Ht):
    L = LF(B, 55.5, -84.6, -25.3)
    TC = 10.6; YS, YN = 3.0, 18.2               # nave clerestory walls
    AS, AN = -0.3, 21.5                          # aisle outer walls
    X0, XT0, XT1 = -6.0, 48.0, 62.0              # west front, transept walls
    EN, ER = 17.2, 28.5                          # nave eave / ridge
    AE, AR = 7.0, 9.0                            # aisle eave / lean-to top
    TE, TR = 19.0, 29.6                          # transept eave / ridge
    TY0, TY1 = -7.3, 27.4                        # transept gable ends
    bays = [0.0 + 7.0 * i for i in range(7)]      # buttress lines along the nave
    Wb = "lm_mh_brick"

    # ---------------- nave clerestory walls (south and north)
    for side in (0, 1):
        y = YS if side == 0 else YN
        F, Ln = L.frame(X0, y, XT0, y) if side == 0 else L.frame(XT0, y, X0, y)
        S = (lambda x: x - X0) if side == 0 else (lambda x: XT0 - x)
        holes = []; gaps = []
        for i in range(6):
            xc = (bays[i] + bays[i + 1]) / 2; a, b = S(xc) - 1.7, S(xc) + 1.7
            if a > b: a, b = b, a
            pts = gothic_window(B, F, a, b, 9.6, 13.4, "pointed", lights=2, d=0.4)
            holes.append(pts); gaps.append((a - 0.3, b + 0.3))
        wall(B, F, Wb, [(0, AE), (Ln, AE), (Ln, EN), (0, EN)], holes)
        course(B, F, 0, Ln, 9.35, 9.62, 0.12, "lm_sand", gaps)                 # sill course
        course(B, F, 0, Ln, 13.3, 13.55, 0.08, "lm_sand", gaps)                # springing band
        corbel_cornice(B, F, 0, Ln, EN)
        for xb in bays:                                                        # clerestory buttresses + pinnacles
            s_ = S(xb)
            B.fbox(Wb, F, s_ - 0.45, s_ + 0.45, 0.0, 0.75, AR - 0.6, EN - 0.2)
            B.hexa("lm_sand", [F.p(s_ - 0.5, 0.0, EN - 0.9), F.p(s_ + 0.5, 0.0, EN - 0.9), F.p(s_ + 0.5, 0.8, EN - 0.9), F.p(s_ - 0.5, 0.8, EN - 0.9),
                               F.p(s_ - 0.5, 0.0, EN - 0.2), F.p(s_ + 0.5, 0.0, EN - 0.2), F.p(s_ + 0.5, 0.8, EN - 0.2), F.p(s_ - 0.5, 0.8, EN - 0.2)])
            px, py, _ = F.p(s_, 0.38, 0)
            lx, ly = L.loc(px, py)
            pinnacle(L, lx, ly, EN - 0.2, 2.6, 0.42, n=4)
    # ---------------- aisles
    for side in (0, 1):
        y = AS if side == 0 else AN
        F, Ln = L.frame(X0, y, XT0, y) if side == 0 else L.frame(XT0, y, X0, y)
        S = (lambda x: x - X0) if side == 0 else (lambda x: XT0 - x)
        holes = []; gaps = []
        for i in range(6):
            xc = (bays[i] + bays[i + 1]) / 2
            if side == 0 and i in (1, 4):                                       # doors to the aisle corridor
                a, b = sorted((S(xc) - 1.0, S(xc) + 1.0))
                pts = shape(a, b, 0.0, 2.9, "pointed", 12); reveal(B, F, pts, 0.5, "lm_sand")
                B.poly("lm_oak", [F.p(s, -0.5, z) for s, z in pts])
                arch_bar(B, F, offset_outline(pts[2:], 0.2), 0.0, 0.12, 0.35, "lm_sand")
                holes.append(pts); gaps.append((a - 0.4, b + 0.4))
                continue
            for k in (-1, 1):
                c = S(xc) + k * 1.3; a, b = c - 0.55, c + 0.55
                pts = gothic_window(B, F, a, b, 2.3, 4.7, "pointed", lights=1, d=0.3, hood=True)
                holes.append(pts); gaps.append((a - 0.25, b + 0.25))
        wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, AE), (0, AE)], holes)
        base_course(B, F, 0, Ln, gaps=[g for g in gaps if g[1] - g[0] > 2.0])
        course(B, F, 0, Ln, 2.05, 2.32, 0.1, "lm_sand", gaps)
        course(B, F, 0, Ln, AE - 0.35, AE, 0.25, "lm_sand")
        for xb in bays[:-1] + [bays[-1]]:
            nx, ny = (0, -1) if side == 0 else (0, 1)
            buttress(L, xb, y, nx, ny, 0.9, 1.1, 0.0, AE - 0.4, Wb, steps=2)
        # lean-to roof
        yo = y + (-0.35 if side == 0 else 0.35); yi = YS if side == 0 else YN
        q = [(X0, yo, AE - 0.15), (XT0, yo, AE - 0.15), (XT0, yi, AR), (X0, yi, AR)]
        L.poly("lm_slate_poly", q if side == 0 else q[::-1])
    # ---------------- nave roof + cresting + lucarnes
    L_ = L
    gable_roof(L, "lm_slate_poly", X0 + 0.4, XT0, YS, YN, EN, ER, ov=0.45)
    cresting(L, X0 + 0.6, XT0, TC, ER)
    for i in range(6):                                                          # small gabled ventilator lucarnes on the roof
        xc = (bays[i] + bays[i + 1]) / 2
        for side in (-1, 1):
            yf = TC + side * 4.1; zf = EN + (7.6 - 4.1) * (ER - EN) / 7.6
            L.box("lm_sand", xc - 0.6, xc + 0.6, yf - 0.05, yf + 0.05, zf - 0.3, zf + 1.1)
            L.box("lm_iron", xc - 0.4, xc + 0.4, yf - 0.1, yf + 0.1, zf, zf + 0.85)
            yb = TC + side * 2.2
            L.poly("lm_slate_poly", [(xc - 0.75, yf + side * 0.15, zf + 1.1), (xc - 0.75, yb, zf + 1.1 + 0.0), (xc, yb, zf + 1.9), (xc, yf + side * 0.15, zf + 1.9)])
            L.poly("lm_slate_poly", [(xc + 0.75, yf + side * 0.15, zf + 1.1), (xc, yf + side * 0.15, zf + 1.9), (xc, yb, zf + 1.9), (xc + 0.75, yb, zf + 1.1)])
    # ---------------- west front
    F, Ln = L.frame(X0, AN, X0, AS)                    # s = AN - y
    sy = lambda y: AN - y
    gz = lambda s: ER + 0.6 - abs(s - sy(TC)) * (ER - EN) / 7.6
    outer = [(0, 0), (Ln, 0), (Ln, AE), (sy(YS), AR), (sy(YS), EN), (sy(TC), ER + 0.6), (sy(YN), EN), (sy(YN), AR), (0, AE)]
    holes = []
    c = sy(TC)
    holes.append(gothic_window(B, F, c - 3.2, c + 3.2, 8.4, 13.6, "pointed", lights=4, d=0.55))
    dp = shape(c - 1.4, c + 1.4, 0.0, 3.3, "pointed", 14); reveal(B, F, dp, 0.9, "lm_sand")
    B.poly("lm_oak", [F.p(s, -0.9, z) for s, z in dp]); holes.append(dp)
    for k in range(3): arch_bar(B, F, offset_outline(dp[2:], 0.12 + 0.22 * k), 0.0, 0.1 + 0.08 * k, 0.2, "lm_sand")
    B.fbox("lm_tracery", F, c - 0.08, c + 0.08, -0.9, -0.7, 0.0, 3.3)
    for k in (-1, 1):
        s_ = c + k * 3.1; holes.append(gothic_window(B, F, s_ - 0.55, s_ + 0.55, 1.8, 4.6, "pointed", lights=1, d=0.3))
        s_ = c + k * 9.0; holes.append(gothic_window(B, F, s_ - 0.6, s_ + 0.6, 2.3, 4.7, "pointed", lights=1, d=0.3))
    zo = 24.0; ro = 1.15                                                       # oculus in the gable
    op = [(c + ro * math.cos(2 * math.pi * i / 24), zo + ro * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    reveal(B, F, op + [], 0.4, "lm_sand", skip_bottom=False); B.poly("lm_lead", [F.p(s, -0.4, z) for s, z in op]); holes.append(op)
    arch_bar(B, F, op + [op[0]], 0.0, 0.12, 0.3, "lm_sand")
    for k in range(6):
        a_ = 2 * math.pi * k / 6
        B.fbox("lm_tracery", F, c - 0.05, c + 0.05, -0.38, -0.25, zo - 0.05, zo + 0.05)
        arch_bar(B, F, [(c, zo), (c + ro * math.cos(a_), zo + ro * math.sin(a_))], -0.38, -0.25, 0.09, "lm_tracery")
    wall(B, F, Wb, outer, holes)
    gable_coping(B, F, [(sy(YS) - 0.3, EN), (sy(TC), ER + 0.6), (sy(YN) + 0.3, EN)])
    base_course(B, F, 0, Ln, gaps=[(c - 1.6, c + 1.6)])
    course(B, F, 0, Ln, 7.9, 8.2, 0.12, "lm_sand", [(c - 3.6, c + 3.6)])
    L.ngon_prism("lm_sand", X0 - 0.3, TC, 0.5, ER + 0.4, ER + 1.6, 4)            # gable cross base
    L.box("lm_sand", X0 - 0.35, X0 - 0.25, TC - 0.08, TC + 0.08, ER + 1.6, ER + 3.0)
    L.box("lm_sand", X0 - 0.35, X0 - 0.25, TC - 0.5, TC + 0.5, ER + 2.3, ER + 2.48)
    for y in (YS, YN):                                                          # octagonal stair turrets at the gable corners
        L.ngon_prism(Wb, X0 + 0.2, y, 1.15, 0.0, EN + 2.4, 8)
        for zz in (AE - 0.3, EN - 0.4): L.ngon_prism("lm_sand", X0 + 0.2, y, 1.25, zz, zz + 0.3, 8)
        L.ngon_prism("lm_sand", X0 + 0.2, y, 1.3, EN + 2.4, EN + 2.75, 8)
        L.pyramid("lm_slate_poly", X0 + 0.2, y, 1.3, EN + 2.75, EN + 8.5, 8)
        L.ngon_prism("lm_iron", X0 + 0.2, y, 0.03, EN + 8.4, EN + 9.4, 4)
        for k in range(8):                                                     # slit windows
            a_ = math.pi / 8 + 2 * math.pi * k / 8
            if k % 2: continue
            for zz in (9.5, 13.5):
                px, py = X0 + 0.2 + 1.16 * math.cos(a_), y + 1.16 * math.sin(a_)
                L.box("lm_lead", px - 0.12, px + 0.12, py - 0.12, py + 0.12, zz, zz + 1.6)
    for y in (AS, AN):
        buttress(L, X0, y + (0.45 if y == AS else -0.45), -1, 0, 0.9, 1.0, 0.0, AE - 0.3, Wb)

    # ---------------- transept
    for side, y in ((0, TY0), (1, TY1)):                                       # gable fronts with porches
        F, Ln = L.frame(XT0, y, XT1, y) if side == 0 else L.frame(XT1, y, XT0, y)
        c = Ln / 2
        outer = [(0, 0), (Ln, 0), (Ln, TE), (c, TR + 0.6), (0, TE)]
        holes = [gothic_window(B, F, c - 3.0, c + 3.0, 9.8, 15.2, "pointed", lights=4, d=0.55)]
        op = [(c + 1.0 * math.cos(2 * math.pi * i / 24), 23.9 + 1.0 * math.sin(2 * math.pi * i / 24)) for i in range(24)]
        reveal(B, F, op, 0.4, "lm_sand", skip_bottom=False); B.poly("lm_lead", [F.p(s, -0.4, z) for s, z in op]); holes.append(op)
        arch_bar(B, F, op + [op[0]], 0.0, 0.12, 0.28, "lm_sand")
        dps = []
        for k in (-1, 0, 1):                                                   # three doorways inside the porch
            s_ = c + k * 3.0; dp = shape(s_ - 1.05, s_ + 1.05, 0.0, 3.4, "pointed", 12)
            reveal(B, F, dp, 0.35, "lm_sand"); B.poly("lm_oak", [F.p(s, -0.35, z) for s, z in dp]); holes.append(dp)
        for k in (-1, 1):
            s_ = c + k * 5.0; holes.append(gothic_window(B, F, s_ - 0.5, s_ + 0.5, 9.8, 13.8, "lancet", lights=1, d=0.3))
        wall(B, F, Wb, outer, holes)
        gable_coping(B, F, [(-0.3, TE), (c, TR + 0.6), (Ln + 0.3, TE)])
        base_course(B, F, 0, Ln, gaps=[(c + k * 3.0 - 1.15, c + k * 3.0 + 1.15) for k in (-1, 0, 1)])
        course(B, F, 0, Ln, 9.5, 9.82, 0.12, "lm_sand", [(c - 3.4, c + 3.4)] + [(c + k * 5.0 - 0.75, c + k * 5.0 + 0.75) for k in (-1, 1)])
        corbel_cornice(B, F, 0, Ln, TE)
        # porch: three open arches under a parapeted gable
        PD = 2.6; PW0, PW1 = c - 5.2, c + 5.2; PH = 6.8
        Fp = Frame(F.p(PW0, PD, 0)[0], F.p(PW0, PD, 0)[1], F.t[0], F.t[1])
        ph = []
        for k in (-1, 0, 1):
            s_ = c + k * 3.0 - PW0; ap_ = shape(s_ - 1.2, s_ + 1.2, 0.0, 3.6, "pointed", 12); ph.append(ap_)
            reveal(B, Fp, ap_, PD, "lm_sand")
            for j in range(2): arch_bar(B, Fp, offset_outline(ap_[2:], 0.1 + 0.2 * j), 0.0, 0.1 + 0.06 * j, 0.18, "lm_sand")
            for e in (-1, 1):                                                  # polished granite colonnettes
                B.fbox("lm_granite", Fp, ap_[0][0] - 0.14 if e < 0 else ap_[1][0] - 0.02, ap_[0][0] + 0.02 if e < 0 else ap_[1][0] + 0.14, -0.2, 0.1, 0.0, 3.6)
        pw = PW1 - PW0
        wall(B, Fp, "lm_sand", [(0, 0), (pw, 0), (pw, PH), (pw / 2, PH + 3.2), (0, PH)], ph)
        gable_coping(B, Fp, [(-0.2, PH), (pw / 2, PH + 3.2), (pw + 0.2, PH)], th=0.22)
        for k in range(5):                                                     # blind arcade band in the porch gable
            s_ = pw / 2 + (k - 2) * 0.9
            B.fbox("lm_tracery", Fp, s_ - 0.06, s_ + 0.06, 0.0, 0.08, PH + 0.3, PH + 0.3 + 2.4 * (1 - abs(k - 2) / 3.2))
        for s_ in (0.0, pw):                                                   # porch side walls
            q0 = F.p(PW0 + s_, 0, 0); q1 = F.p(PW0 + s_, PD, 0)
            Fs, Ls_ = Frame.between(q0[:2], q1[:2]) if s_ == 0 else Frame.between(q1[:2], q0[:2])
            wall(B, Fs, "lm_sand", [(0, 0), (Ls_, 0), (Ls_, PH), (0, PH)])
            px, py = L.loc(*F.p(PW0 + s_, PD, 0)[:2]); pinnacle(L, px, py, 0.0, PH + 0.8, 0.55, m="lm_sand", n=4)
        # porch roof (ridge perpendicular to the front)
        a0 = F.p(PW0, PD + 0.2, PH); a1 = F.p(PW1, PD + 0.2, PH); rt = F.p(c, PD + 0.2, PH + 2.9)
        b0 = F.p(PW0, 0, PH); b1 = F.p(PW1, 0, PH); rb = F.p(c, 0, PH + 2.9)
        B.poly("lm_slate_poly", [a0, rt, rb, b0]); B.poly("lm_slate_poly", [rt, a1, b1, rb])
        B.fbox("lm_sand", F, PW0 - 0.3, PW1 + 0.3, -0.3, PD, -0.05, 0.25)          # porch floor / step
        for k in range(3): B.fbox("lm_granite", F, PW0 - 0.3, PW1 + 0.3, PD, PD + 0.4 * (3 - k), -0.4 + 0.15 * k, -0.25 + 0.15 * k)
    for side, x in ((0, XT0), (1, XT1)):                                       # transept side walls
        F, Ln = L.frame(x, TY1, x, TY0) if side == 0 else L.frame(x, TY0, x, TY1)
        sy = (lambda y: TY1 - y) if side == 0 else (lambda y: y - TY0)
        holes = []
        segs = [(TY0, AS if side == 0 else TC - 16.2 + 0.3), (AN if side == 0 else TC + 16.2 - 0.3, TY1)]
        for (ya, yb) in segs:
            yc = (ya + yb) / 2; a, b = sorted((sy(yc) - 0.75, sy(yc) + 0.75))
            if yb - ya > 2.5:
                if not (side == 0 and ya == TY0): holes.append(gothic_window(B, F, a, b, 2.4, 5.0, "pointed", lights=1, d=0.3))
                holes.append(gothic_window(B, F, a - 0.2, b + 0.2, 10.2, 14.6, "lancet", lights=1, d=0.3))
        wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, TE), (0, TE)], holes)
        corbel_cornice(B, F, 0, Ln, TE)
        base_course(B, F, 0, Ln)
        for (ya, yb) in segs:
            for yy in (ya, yb):
                pass
    gable_roof(L, "lm_slate_poly", XT0, XT1, TY0, TY1, TE, TR, ov=0.45, along="y")
    for (x, y) in ((XT0, TY0), (XT1, TY0), (XT0, TY1), (XT1, TY1)):          # corner turrets of the transept
        L.ngon_prism(Wb, x, y, 0.95, 0.0, TE + 1.5, 8)
        for zz in (AE - 0.3, 9.5, TE - 0.4): L.ngon_prism("lm_sand", x, y, 1.05, zz, zz + 0.3, 8)
        pinnacle(L, x, y, TE + 1.5, 1.6, 0.95, m="lm_sand", n=8, spire=2.6)

    # ---------------- crossing tower
    tx, ty, hw = 55.0, TC, 5.4
    z_a, z_b, z_c, z_s = 32.6, 36.4, 44.8, 45.5           # arcade stage, belfry, cornice, spire base
    for k in range(4):                                     # four faces
        ang = k * math.pi / 2
        nx, ny = math.cos(ang - math.pi / 2), math.sin(ang - math.pi / 2)       # k=0 -> south face
        txx, tyy = -ny, nx
        p0 = (tx + nx * hw - txx * hw, ty + ny * hw - tyy * hw); p1 = (tx + nx * hw + txx * hw, ty + ny * hw + tyy * hw)
        F, Ln = L.frame(p0[0], p0[1], p1[0], p1[1])
        holes = []
        for j in range(5):                                 # blind arcade: five narrow lancets
            s_ = 1.6 + j * 1.9; pts = shape(s_ - 0.45, s_ + 0.45, z_a + 0.4, z_a + 2.2, "pointed", 8)
            reveal(B, F, pts, 0.25, Wb); B.poly(Wb, [F.p(s, -0.25, z) for s, z in pts]); holes.append(pts)
            arch_bar(B, F, offset_outline(pts[2:], 0.08), 0.0, 0.06, 0.14, "lm_sand")
        for j in (-1, 1):                                  # belfry: two tall louvred lancets
            s_ = Ln / 2 + j * 1.55; a, b = s_ - 0.85, s_ + 0.85
            pts = shape(a, b, z_b + 0.6, z_b + 5.4, "lancet", 12); holes.append(pts)
            reveal(B, F, pts, 0.6, "lm_sand"); B.poly("lm_iron", [F.p(s, -0.6, z) for s, z in pts])
            for q in range(14):
                zq = z_b + 0.8 + q * 0.38
                if zq > z_b + 5.4 + 0.8: break
                B.hexa("lm_oak", [F.p(a, -0.5, zq), F.p(b, -0.5, zq), F.p(b, -0.25, zq + 0.18), F.p(a, -0.25, zq + 0.18),
                                  F.p(a, -0.5, zq + 0.05), F.p(b, -0.5, zq + 0.05), F.p(b, -0.25, zq + 0.23), F.p(a, -0.25, zq + 0.23)])
            for e in range(3): arch_bar(B, F, offset_outline(pts[2:], 0.12 + 0.2 * e), 0.0, 0.09 + 0.06 * e, 0.17, "lm_sand")
            B.fbox("lm_granite", F, a - 0.25, a - 0.05, 0.0, 0.18, z_b + 0.6, z_b + 5.4); B.fbox("lm_granite", F, b + 0.05, b + 0.25, 0.0, 0.18, z_b + 0.6, z_b + 5.4)
        wall(B, F, Wb, [(0, 19.0), (Ln, 19.0), (Ln, z_c), (0, z_c)], holes)
        course(B, F, -0.2, Ln + 0.2, z_a, z_a + 0.3, 0.14, "lm_sand"); course(B, F, -0.2, Ln + 0.2, z_b, z_b + 0.55, 0.16, "lm_sand")
        course(B, F, -0.2, Ln + 0.2, z_b + 0.55 - 0.02, z_b + 0.62, 0.22, "lm_sand")
        corbel_cornice(B, F, -0.2, Ln + 0.2, z_c, step=0.55, d=0.55)
        B.fbox("lm_sand", F, -0.3, Ln + 0.3, -0.1, 0.6, z_c + 0.3, z_s)                 # parapet band
        for j in range(12):                                                            # parapet quatrefoil panels (shallow)
            s_ = 0.6 + j * (Ln - 1.2) / 11
            B.fbox("lm_cap", F, s_ - 0.15, s_ + 0.15, 0.6, 0.65, z_c + 0.4, z_s - 0.1)
    for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                               # clasping corner buttresses + pinnacles
        cx, cy = tx + a * hw, ty + b * hw
        L.box(Wb, cx - 0.85, cx + 0.85, cy - 0.85, cy + 0.85, 19.0, z_s)
        for zz in (z_a, z_b, z_c - 0.2): L.box("lm_sand", cx - 0.92, cx + 0.92, cy - 0.92, cy + 0.92, zz, zz + 0.3)
        L.ngon_prism("lm_sand", cx, cy, 0.95, z_s, z_s + 3.4, 8)
        for q in range(8):                                                             # gablets round the pinnacle
            aa = math.pi / 8 + 2 * math.pi * q / 8
            L.box("lm_tracery", cx + 0.96 * math.cos(aa) - 0.04, cx + 0.96 * math.cos(aa) + 0.04, cy + 0.96 * math.sin(aa) - 0.04, cy + 0.96 * math.sin(aa) + 0.04, z_s + 0.3, z_s + 2.9)
        L.ngon_prism("lm_sand", cx, cy, 1.08, z_s + 3.4, z_s + 3.7, 8)
        L.pyramid("lm_slate_poly", cx, cy, 1.0, z_s + 3.7, z_s + 9.6, 8)
        L.ngon_prism("lm_iron", cx, cy, 0.03, z_s + 9.5, z_s + 10.6, 4)
        L.ngon_prism("lm_gold", cx, cy, 0.09, z_s + 10.0, z_s + 10.2, 6)
    # spire with gabled clock lucarnes
    SH = hw - 1.35; apx = 61.8                                                          # slender spire (ratio ~2.4) inside the parapet
    L.box("lm_roof", tx - hw + 0.5, tx + hw - 0.5, ty - hw + 0.5, ty + hw - 0.5, z_s - 0.3, z_s - 0.05)
    L.pyramid("lm_slate_poly", tx, ty, SH * math.sqrt(2), z_s, apx, 4, rot=math.pi / 4)
    for k in range(4):
        ang = k * math.pi / 2; nx, ny = math.cos(ang - math.pi / 2), math.sin(ang - math.pi / 2); txx, tyy = -ny, nx
        def P(u, e, z): return (tx + nx * (SH - e) + txx * u, ty + ny * (SH - e) + tyy * u, z)
        lw, l0, l1, lg = 1.7, z_s, z_s + 4.6, z_s + 7.0
        dep = (lg - z_s) / ((apx - z_s) / SH) + 0.6                                    # how far the lucarne ridge runs into the spire
        L.hexa(Wb, [P(-lw, 0, l0), P(lw, 0, l0), P(lw, dep, l0), P(-lw, dep, l0), P(-lw, 0, l1), P(lw, 0, l1), P(lw, dep, l1), P(-lw, dep, l1)])
        L.poly(Wb, [P(-lw, 0, l1), P(lw, 0, l1), P(0, 0, lg)])                             # gable
        L.poly("lm_slate_poly", [P(-lw - 0.25, -0.3, l1 - 0.15), P(0, -0.3, lg + 0.1), P(0, dep, lg + 0.1), P(-lw - 0.25, dep, l1 - 0.15)])
        L.poly("lm_slate_poly", [P(lw + 0.25, -0.3, l1 - 0.15), P(lw + 0.25, dep, l1 - 0.15), P(0, dep, lg + 0.1), P(0, -0.3, lg + 0.1)])
        for (u0, u1) in ((-lw - 0.3, 0.0), (0.0, lw + 0.3)):                            # stone coping on the gable
            pass
        L.hexa("lm_sand", [P(-lw - 0.2, -0.1, l1 - 0.25), P(lw + 0.2, -0.1, l1 - 0.25), P(lw + 0.2, 0.2, l1 - 0.25), P(-lw - 0.2, 0.2, l1 - 0.25),
                           P(-lw - 0.2, -0.1, l1), P(lw + 0.2, -0.1, l1), P(lw + 0.2, 0.2, l1), P(-lw - 0.2, 0.2, l1)])
        # 1878/1999 design: no clocks -- each lucarne holds a pair of louvred lancets in a stone surround
        for uc in (-0.75, 0.75):
            op = shape(uc - 0.5, uc + 0.5, l0 + 0.7, l1 - 0.6, "lancet", 10)
            L.poly("lm_sand", [P(u, -0.03, z) for u, z in offset_outline(op, 0.16)][::-1])
            L.poly("lm_lead", [P(u, -0.06, z) for u, z in op][::-1])
            for q in range(8):
                zq = l0 + 0.85 + q * 0.38
                if zq > l1 - 0.6: break
                L.hexa("lm_oak", [P(uc - 0.46, -0.07, zq), P(uc + 0.46, -0.07, zq), P(uc + 0.46, -0.16, zq + 0.12), P(uc - 0.46, -0.16, zq + 0.12),
                                  P(uc - 0.46, -0.07, zq + 0.05), P(uc + 0.46, -0.07, zq + 0.05), P(uc + 0.46, -0.16, zq + 0.17), P(uc - 0.46, -0.16, zq + 0.17)])
        L.ngon_prism("lm_sand", *P(0, -0.03, 0)[:2], 0.2, l0 + 0.7, l1 - 0.3, 6)              # mullion shaft
        L.ngon_prism("lm_copper", *P(0, -0.05, 0)[:2], 0.12, lg + 0.1, lg + 0.5, 8)
        L.pyramid("lm_copper", *P(0, -0.05, 0)[:2], 0.12, lg + 0.5, lg + 1.6, 8)            # copper finial on the gable
        # two tiers of small copper-roofed gabled vents higher up the spire face
        for (zz, ww) in ((z_s + 10.5, 0.75), (z_s + 15.0, 0.5)):
            e0 = (zz - z_s) / ((apx - z_s) / SH)
            hh = ww * 1.6
            L.hexa("lm_copper", [P(-ww, e0 - 0.3, zz), P(ww, e0 - 0.3, zz), P(ww, e0 + 0.9, zz), P(-ww, e0 + 0.9, zz),
                                 P(-ww, e0 - 0.3, zz + hh), P(ww, e0 - 0.3, zz + hh), P(ww, e0 + 0.9, zz + hh), P(-ww, e0 + 0.9, zz + hh)])
            L.poly("lm_copper", [P(-ww - 0.1, e0 - 0.35, zz + hh), P(ww + 0.1, e0 - 0.35, zz + hh), P(0, e0 - 0.35, zz + hh + ww * 1.3)])
            L.poly("lm_copper", [P(-ww - 0.1, e0 - 0.35, zz + hh), P(0, e0 - 0.35, zz + hh + ww * 1.3), P(0, e0 + 0.9, zz + hh + ww * 1.3), P(-ww - 0.1, e0 + 0.9, zz + hh)])
            L.poly("lm_copper", [P(ww + 0.1, e0 - 0.35, zz + hh), P(ww + 0.1, e0 + 0.9, zz + hh), P(0, e0 + 0.9, zz + hh + ww * 1.3), P(0, e0 - 0.35, zz + hh + ww * 1.3)])
            L.poly("lm_iron", [P(-ww * 0.6, e0 - 0.32, zz + 0.15), P(ww * 0.6, e0 - 0.32, zz + 0.15), P(ww * 0.6, e0 - 0.32, zz + hh), P(-ww * 0.6, e0 - 0.32, zz + hh)][::-1])
    L.ngon_prism("lm_copper", tx, ty, 0.5, apx - 1.2, apx - 0.6, 8)
    L.pyramid("lm_copper", tx, ty, 0.5, apx - 0.6, apx + 0.4, 8)
    L.ngon_prism("lm_iron", tx, ty, 0.06, apx - 0.3, apx + 2.4, 6)
    L.ngon_prism("lm_gold", tx, ty, 0.22, apx + 0.6, apx + 0.95, 8)
    for q in range(4):                                                                  # weather-vane arms
        a_ = q * math.pi / 2
        L.box("lm_iron", tx, tx + 0.7 * math.cos(a_) + 0.001, ty - 0.02, ty + 0.02, apx + 1.6, apx + 1.65) if q % 2 == 0 else \
            L.box("lm_iron", tx - 0.02, tx + 0.02, ty, ty + 0.7 * math.sin(a_) + 0.001, apx + 1.6, apx + 1.65)

    # ---------------- Sanders Theatre apse
    AX, Ro, Ri, AE2, DE, DR = 72.0, 16.2, 11.6, 9.5, 19.5, 31.0
    def ring(R, n=5):
        return [(AX + R * math.cos(math.radians(-90 + 180 * i / n)), TC + R * math.sin(math.radians(-90 + 180 * i / n))) for i in range(n + 1)]
    for (R, z1, zlo, kind) in ((Ro, AE2, 0.0, "amb"), (Ri, DE, AE2 + 1.0, "drum")):
        pts = [(XT1, TC - R)] + ring(R) + [(XT1, TC + R)]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            F, Ln = L.frame(a[0], a[1], b[0], b[1])
            holes = []
            if kind == "amb":
                if Ln > 3:
                    for k in ((-1, 1) if Ln > 7 else (0,)):
                        s_ = Ln / 2 + k * Ln / 4.5; holes.append(gothic_window(B, F, s_ - 0.6, s_ + 0.6, 2.3, 5.2, "pointed", lights=1, d=0.3))
                wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, z1), (0, z1)], holes)
                base_course(B, F, 0, Ln)
                course(B, F, 0, Ln, z1 - 0.35, z1, 0.25, "lm_sand")
            else:
                s_ = Ln / 2; holes.append(gothic_window(B, F, s_ - 1.6, s_ + 1.6, 12.6, 15.8, "pointed", lights=2, d=0.45))
                wall(B, F, Wb, [(0, zlo), (Ln, zlo), (Ln, z1), (0, z1)], holes)
                course(B, F, 0, Ln, 12.35, 12.6, 0.1, "lm_sand", [(s_ - 1.9, s_ + 1.9)])
                corbel_cornice(B, F, 0, Ln, z1)
        for i, (x, y) in enumerate(ring(R)):
            nx, ny = (x - AX) / R, (y - TC) / R
            if kind == "amb":
                buttress(L, x, y, nx, ny, 0.9, 1.0, 0.0, AE2 - 0.3, Wb)
            else:
                L.box(Wb, x - 0.5, x + 0.5, y - 0.5, y + 0.5, AE2, DE)
                pinnacle(L, x, y, DE - 0.2, 2.3, 0.45, n=4)
    # lean-to over the ambulatory, half-decagon roof over the drum
    oR = [(XT1, TC - Ro - 0.3)] + ring(Ro + 0.3) + [(XT1, TC + Ro + 0.3)]
    iR = [(XT1, TC - Ri)] + ring(Ri) + [(XT1, TC + Ri)]
    for i in range(len(oR) - 1):
        L.poly("lm_slate_poly", [(*oR[i], AE2 - 0.1), (*oR[i + 1], AE2 - 0.1), (*iR[i + 1], AE2 + 2.0), (*iR[i], AE2 + 2.0)])
    eR = [(XT1 - 1.6, TC - Ri - 0.45)] + ring(Ri + 0.45) + [(XT1 - 1.6, TC + Ri + 0.45)]
    zE = DE - 0.35
    for i in range(1, len(eR) - 2):
        L.poly("lm_slate_poly", [(*eR[i], zE), (*eR[i + 1], zE), (AX, TC, DR)])
    L.poly("lm_slate_poly", [(*eR[0], zE), (*eR[1], zE), (AX, TC, DR), (XT1 - 1.6, TC, DR)])
    L.poly("lm_slate_poly", [(*eR[-2], zE), (*eR[-1], zE), (XT1 - 1.6, TC, DR), (AX, TC, DR)])
    cresting(L, XT1 - 1.0, AX, TC, DR)
    for i in range(1, 5):                                                             # hip cresting stubs + finial
        x, y = ring(Ri + 0.45)[i]
        L.ngon_prism("lm_crest", x + (AX - x) * 0.02, y + (TC - y) * 0.02, 0.03, zE, zE + 0.6, 4)
    L.ngon_prism("lm_iron", AX, TC, 0.05, DR, DR + 2.2, 6); L.ngon_prism("lm_gold", AX, TC, 0.16, DR + 1.4, DR + 1.7, 8)

    # ---------------- north service wing (flat roof, plain brick)
    poly = [(3.3, AN), (24.4, AN), (24.4, 45.8), (22.8, 48.6), (16.5, 45.5), (11.1, 42.4), (7.7, 39.8), (4.5, 36.6), (3.3, 36.5)]
    WH = 10.2
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if i == 0: continue
        F, Ln = L.frame(a[0], a[1], b[0], b[1])
        holes = []
        n = int(Ln // 3.0)
        for k in range(n):
            s_ = (Ln - n * 3.0) / 2 + 3.0 * (k + 0.5)
            for (zb, zs) in ((1.4, 3.4), (5.6, 7.9)):
                pts = shape(s_ - 0.6, s_ + 0.6, zb, zs, "seg", 8); holes.append(pts)
                reveal(B, F, pts, 0.25, "lm_sand"); B.poly("lm_glass", [F.p(s, -0.25, z) for s, z in pts])
                B.fbox("lm_white", F, s_ - 0.6, s_ + 0.6, -0.23, -0.17, (zb + zs) / 2 - 0.04, (zb + zs) / 2 + 0.04)
                B.fbox("lm_sand", F, s_ - 0.75, s_ + 0.75, -0.03, 0.1, zb - 0.15, zb)
                arch_bar(B, F, offset_outline(pts[2:], 0.12), 0.0, 0.06, 0.24, "lm_sand")
        wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, WH), (0, WH)], holes)
        base_course(B, F, 0, Ln)
        B.fbox("lm_sand", F, -0.1, Ln + 0.1, -0.05, 0.25, WH - 0.2, WH + 0.25)
    from sc_site import cap as _cap
    _cap(B, "lm_roof", [L.w(*p)[:2] for p in poly], [], WH - 0.3)
    # flat roof fill between transept side parts and the aisle (keeps the massing closed)
    L.box("lm_roof", XT0 - 5.3, XT0, TY0, AS, AE - 0.4, AE - 0.3)
    for (x0_, x1_, y0_, y1_) in ((XT0 - 5.3, XT0, TY0, AS),):
        F, Ln = L.frame(x0_, y0_, x1_, y0_); wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, AE - 0.3), (0, AE - 0.3)], [gothic_window(B, F, Ln / 2 - 0.6, Ln / 2 + 0.6, 2.3, 4.8, "pointed", lights=1, d=0.3)])
        base_course(B, F, 0, Ln)
        F, Ln = L.frame(x0_, y1_, x0_, y0_); wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, AE - 0.3), (0, AE - 0.3)])
        B.fbox("lm_sand", *L.frame(x0_, y0_, x1_, y0_)[:1], -0.1, x1_ - x0_ + 0.1, -0.05, 0.25, AE - 0.6, AE - 0.25)


