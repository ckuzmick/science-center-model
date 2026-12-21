"""333-1  Harvard Art Museums (Fogg, 32 Quincy St) -- 1927 Coolidge Shepley Georgian Revival brick block with limestone
trim, rusticated ground storey, stone cornice + balustraded parapet, and the 2014 Renzo Piano sloped glass roof lantern."""
from sc_lib import *
import math
import sc_site

def materials(M):
    M.update({
        "b333_1_brick": mat_pbr("B333_1_Fogg_Brick", "red_brick_03", 1.3, (0.21, 0.075, 0.05), sat=1.0, streak=0.3, ao=0.5, ao_dist=0.5, mottle=0.2, nstrength=1.2, rot2=0.0),
        "b333_1_stone": mat_pbr("B333_1_Limestone", "white_plaster_02", 1.5, (0.60, 0.57, 0.50), sat=0.5, streak=0.4, ao=0.5, ao_dist=0.3, mottle=0.1),
        "b333_1_rust": mat_pbr("B333_1_Rusticated_Stone", "white_plaster_02", 1.5, (0.55, 0.52, 0.46), sat=0.5, joint_v=0.55, joint_u=1.4, joint_w=0.02, streak=0.4, ao=0.5, mottle=0.12),
        "b333_1_sash": mat_paint("B333_1_Sash_White", (0.72, 0.71, 0.67), rough=0.4, dirt=0.15),
        "b333_1_mullion": mat_paint("B333_1_Muntin_White", (0.72, 0.71, 0.67), rough=0.4, dirt=0.1),
        "b333_1_baluster": mat_pbr("B333_1_Baluster_Stone", "white_plaster_02", 1.0, (0.60, 0.57, 0.50), sat=0.5, mottle=0.1),
        "b333_1_glassroof": mat_glass("B333_1_Piano_Glass_Roof", tint=(0.70, 0.76, 0.78), reflect=1.0, dark=0.35),
        "b333_1_steel": mat_paint("B333_1_Roof_Steel_Grey", (0.32, 0.33, 0.34), rough=0.35, metallic=0.8, dirt=0.1),
        "b333_1_door": mat_paint("B333_1_Door_Bronze", (0.07, 0.045, 0.03), rough=0.35, metallic=0.6, dirt=0.1),
    })

W, S, T, MU = "b333_1_brick", "b333_1_stone", "b333_1_sash", "b333_1_mullion"
Z_GF = 5.2          # rusticated ground storey
FLOORS = [(Z_GF, 9.6), (9.6, 14.0), (14.0, 18.4)]   # upper brick storeys
Z_COR = 19.4        # main cornice
Z_PAR = 21.0        # balustrade top

def window(B, F, a, b, zb, zt, wall, d=0.32, panes=(3, 3), arch=False):
    # reveals + head + stone sill
    for s_ in (a, b): B.poly(wall, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(S, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07
    B.fbox(T, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t); B.fbox(T, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(T, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt); B.fbox(T, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(T, F, a, b, -d, -d + 0.07, zm - 0.04, zm + 0.04)          # meeting rail
    nx, ny = panes
    for i in range(1, nx):
        s = a + (b - a) * i / nx; B.fbox(MU, F, s - 0.016, s + 0.016, -d, -d + 0.035, zb, zt)
    for half in ((zb, zm), (zm, zt)):
        for j in range(1, ny):
            z = half[0] + (half[1] - half[0]) * j / ny; B.fbox(MU, F, a, b, -d, -d + 0.035, z - 0.016, z + 0.016)
    B.fbox(S, F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.12, zb)       # projecting sill
    # flat-arch stone lintel with keystone
    B.fbox(S, F, a - 0.15, b + 0.15, -0.01, 0.03, zt, zt + 0.38)
    c = (a + b) / 2; B.fbox(S, F, c - 0.14, c + 0.14, -0.01, 0.07, zt - 0.05, zt + 0.48)

def wall_run(B, F, L, z0, z1, wall, cols, zb, zt, **kw):
    if z1 <= z0 + 1e-3: return
    if not cols or zb >= z1 or zt <= z0:
        B.poly(wall, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)]); return
    B.poly(wall, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, zb), F.p(0, 0, zb)])
    B.poly(wall, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, z1), F.p(0, 0, z1)])
    cur = 0.0
    for a, b in cols:
        B.poly(wall, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
        window(B, F, a, b, zb, zt, wall, **kw); cur = b
    B.poly(wall, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])

def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    n = len(P)
    longest = max(range(n), key=lambda i: math.dist(P[i], P[(i + 1) % n]))
    for i in range(n):
        A, Bp = P[i], P[(i + 1) % n]
        F, L = Frame.between(A, Bp)
        if L < 0.3: continue
        bay = 3.4; nb = int((L - 1.0) // bay)
        margin = (L - nb * bay) / 2 if nb > 0 else 0
        centres = [margin + (k + 0.5) * bay for k in range(nb)]
        door_k = nb // 2 if (i == longest and nb >= 5) else None
        # rusticated ground storey with tall windows
        gcols = [(c - 0.75, c + 0.75) for k, c in enumerate(centres) if k != door_k]
        wall_run(B, F, L, 0.0, Z_GF, "b333_1_rust", gcols, 1.1, 4.2, d=0.4, panes=(3, 2))
        B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.09, 0.0, 0.7)                     # granite base
        B.fbox(S, F, -0.05, L + 0.05, 0.0, 0.16, Z_GF - 0.35, Z_GF)                       # belt course
        # brick storeys
        for fi, (z0, z1) in enumerate(FLOORS):
            hh = (2.9, 2.6, 1.9)[fi]; zb = z0 + 0.9
            cols = [(c - 0.68, c + 0.68) for c in centres]
            wall_run(B, F, L, z0, z1, W, cols, zb, zb + hh, d=0.3, panes=(3, 3 if fi < 2 else 2))
        wall_run(B, F, L, FLOORS[-1][1], Z_COR, W, [], 0, 0)
        # stone quoins at wall ends
        for s0 in (0.0, L - 0.6):
            if L > 3:
                z = Z_GF
                while z < Z_COR - 0.5:
                    w_ = 0.6 if int((z - Z_GF) / 0.5) % 2 == 0 else 0.4
                    ss = s0 if s0 == 0.0 else L - w_
                    B.fbox(S, F, ss, ss + w_, 0.0, 0.04, z, z + 0.45); z += 0.5
        # entablature / cornice
        B.fbox(S, F, -0.05, L + 0.05, 0.0, 0.08, Z_COR - 0.9, Z_COR - 0.3)               # frieze
        B.fbox(S, F, -0.1, L + 0.1, 0.0, 0.25, Z_COR - 0.3, Z_COR - 0.1)
        B.fbox(S, F, -0.2, L + 0.2, 0.0, 0.55, Z_COR - 0.1, Z_COR)                       # corona
        for k in range(int(L / 0.6)):                                                     # modillions
            s = 0.3 + k * 0.6; B.fbox("b333_1_baluster", F, s - 0.07, s + 0.07, 0.25, 0.5, Z_COR - 0.3, Z_COR - 0.1)
        # balustraded parapet
        B.fbox(S, F, 0.0, L, -0.35, 0.0, Z_COR, Z_COR + 0.25)
        B.fbox(S, F, 0.0, L, -0.35, 0.05, Z_PAR - 0.2, Z_PAR)
        nbal = int(L / 0.32)
        for k in range(nbal):
            s = (k + 0.5) * L / nbal
            if k % 12 == 0: B.fbox(S, F, s - 0.22, s + 0.22, -0.33, 0.0, Z_COR + 0.25, Z_PAR - 0.2); continue
            B.fbox("b333_1_baluster", F, s - 0.07, s + 0.07, -0.25, -0.1, Z_COR + 0.25, Z_PAR - 0.2)
        B.poly(S, [F.p(0, -0.35, Z_COR + 0.25), F.p(L, -0.35, Z_COR + 0.25), F.p(L, -0.35, Z_PAR), F.p(0, -0.35, Z_PAR)][::-1])
        # main entrance: Georgian portal with columns and pediment
        if door_k is not None:
            c = centres[door_k]
            B.fbox("b333_1_door", F, c - 1.1, c + 1.1, -0.35, -0.3, 0.3, 3.6)
            B.fbox("c_glass", F, c - 1.1, c + 1.1, -0.35, -0.29, 3.7, 4.4)
            for sx in (-1.0, 1.0):
                p0 = F.p(c + sx * 1.65, 0.45, 0)
                B.cyl(S, p0[0], p0[1], 0.24, 0.3, 4.4, seg=16, r_top=0.21)
                B.fbox(S, F, c + sx * 1.65 - 0.3, c + sx * 1.65 + 0.3, 0.15, 0.75, 4.4, 4.6)
            B.fbox(S, F, c - 2.1, c + 2.1, 0.0, 0.8, 4.6, 5.1)
            B.hexa(S, [F.p(c - 2.2, 0.0, 5.1), F.p(c + 2.2, 0.0, 5.1), F.p(c + 2.2, 0.85, 5.1), F.p(c - 2.2, 0.85, 5.1),
                       F.p(c, 0.0, 6.2), F.p(c, 0.0, 6.2), F.p(c, 0.85, 6.2), F.p(c, 0.85, 6.2)])
            for k_ in range(3): B.fbox("g_curb", F, c - 2.6, c + 2.6, 0.0, 0.4 * (3 - k_) + 0.6, 0.1 * k_, 0.1 * (k_ + 1))
    # roof deck behind parapet
    sc_site.cap(B, "c_roofflat", P, [], Z_COR + 0.2)
    # Renzo Piano glass roof: inset hipped glass lantern rising from a setback brick/stone attic to Ht
    attic = sc_site.simplify(P, tol=2.5)
    per = sum(math.dist(attic[i], attic[i - 1]) for i in range(len(attic)))
    import bmesh
    bm = bmesh.new(); vs = [bm.verts.new((p[0], p[1], Z_COR + 0.2)) for p in attic]
    f = bm.faces.new(vs)
    bmesh.ops.inset_region(bm, faces=[f], thickness=1.5, depth=0.0, use_even_offset=True)
    inner = [tuple(v.co[:2]) for v in f.verts]
    bm.free()
    za = He - 2.5
    for i in range(len(inner)):
        a, b = inner[i], inner[(i + 1) % len(inner)]
        Fa, La = Frame.between(a, b)
        if La < 0.3: continue
        B.poly("b333_1_steel", [Fa.p(0, 0, Z_COR + 0.2), Fa.p(La, 0, Z_COR + 0.2), Fa.p(La, 0, za), Fa.p(0, 0, za)])
        B.poly("b333_1_glassroof", [Fa.p(0, 0.02, Z_COR + 2.5), Fa.p(La, 0.02, Z_COR + 2.5), Fa.p(La, 0.02, za - 0.5), Fa.p(0, 0.02, za - 0.5)])
        k = 0.0
        while k <= La:
            B.fbox("b333_1_steel", Fa, k - 0.05, k + 0.05, 0.0, 0.12, Z_COR + 2.5, za - 0.5); k += 1.6
        B.fbox("b333_1_steel", Fa, 0, La, 0.0, 0.25, za - 0.3, za)
    bm = bmesh.new(); vs = [bm.verts.new((p[0], p[1], za)) for p in inner]
    f = bm.faces.new(vs)
    ar = abs(sc_site.area(inner)); pr = sum(math.dist(inner[i], inner[i - 1]) for i in range(len(inner)))
    t = min(0.9 * ar / pr, (Ht - za) / math.tan(math.radians(25)))
    bmesh.ops.inset_region(bm, faces=[f], thickness=t, depth=t * math.tan(math.radians(25)), use_even_offset=True)
    for face in bm.faces:
        pts = [tuple(v.co) for v in face.verts]
        B.poly("b333_1_glassroof", pts)
        if len(pts) == 4 and pts[0][2] == pts[1][2] == za:                  # rafters across each slope
            (x0, y0, _), (x1, y1, _), (x2, y2, _), (x3, y3, _) = pts
            L0 = math.dist(pts[0][:2], pts[1][:2]); nr = max(1, int(L0 / 1.8))
            for j in range(nr + 1):
                u = j / nr
                p1 = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, za + 0.1)
                p2 = (x3 + (x2 - x3) * u, y3 + (y2 - y3) * u, pts[3][2] + 0.1)
                if math.dist(p1, p2) > 0.2: B.beam("b333_1_steel", p1, p2, w=0.12, h=0.18)
    bm.free()
