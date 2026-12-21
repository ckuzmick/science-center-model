import sc_site_v1
"""318-36: Neo-Georgian two-storey brick block with projecting end pavilions (Bow/Plympton St area, south of the Square).
Flemish-bond red brick, granite water table, limestone belt course, 6-over-6 sash with stone sills & splayed lintels,
white modillion cornice, slate hipped roof with cross-hipped pavilions, shed dormers, end chimneys, pedimented doorways."""
from sc_lib import *
import math, random
import sc_site

def materials(M):
    M["b318_36_muntin"] = mat_paint("B318_36_Muntin_White", (0.72, 0.71, 0.67), rough=0.4, dirt=0.12)
    M["b318_36_modillion"] = mat_paint("B318_36_Modillion", (0.70, 0.69, 0.65), rough=0.45, dirt=0.2)
    M["b318_36_lamp"] = mat_paint("B318_36_Lantern_Black", (0.015, 0.015, 0.015), rough=0.35, metallic=0.6, dirt=0.05)
    M["b318_36_gutter"] = mat_paint("B318_36_Copper_Gutter", (0.12, 0.22, 0.17), rough=0.5, metallic=0.4, dirt=0.2)

WALL = "c_brick1"
Z1, Z2 = 3.5, 7.1          # floor levels: ground 0-3.5, upper 3.5-eave

def window(B, F, a, b, zb, zt):
    sc_site_v1.opening(B, F, a, b, zb, zt, WALL, True, "brick")
    d = 0.2; w = b - a; h = zt - zb
    zm = (zb + zt) / 2
    for k in (1, 2):                                                    # 6-over-6: two extra glazing bars per sash
        s = a + w * k / 3
        B.fbox("b318_36_muntin", F, s - 0.015, s + 0.015, -d, -d + 0.03, zb, zt)
    for z in (zb + (zm - zb) / 2, zm + (zt - zm) / 2):
        B.fbox("b318_36_muntin", F, a, b, -d, -d + 0.03, z - 0.015, z + 0.015)
    # splayed brick-and-keystone flat arch (over the plain stone lintel from opening())
    B.fbox("c_lime", F, (a + b) / 2 - 0.13, (a + b) / 2 + 0.13, 0.0, 0.05, zt - 0.02, zt + 0.36)

def door(B, F, c):
    dw = 1.2
    B.poly(WALL, [F.p(c - dw / 2, 0, 0.45), F.p(c - dw / 2, -0.35, 0.45), F.p(c - dw / 2, -0.35, 2.7), F.p(c - dw / 2, 0, 2.7)])
    B.poly(WALL, [F.p(c + dw / 2, 0, 2.7), F.p(c + dw / 2, -0.35, 2.7), F.p(c + dw / 2, -0.35, 0.45), F.p(c + dw / 2, 0, 0.45)])
    B.fbox("c_door", F, c - dw / 2, c + dw / 2, -0.37, -0.33, 0.45, 2.7)
    for s in (c - dw / 4, c + dw / 4):                                  # raised panels
        for z0, z1 in ((0.65, 1.45), (1.6, 2.5)):
            B.fbox("c_door", F, s - 0.2, s + 0.2, -0.33, -0.3, z0, z1)
    # fanlight
    n = 10; r = dw / 2; zc = 2.75
    pts = [F.p(c + r * math.cos(math.pi * i / n), -0.3, zc + r * 0.8 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    B.poly("c_glass", pts)
    for i in range(1, 5):
        ang = math.pi * i / 5
        B.beam("b318_36_muntin", F.p(c, -0.29, zc), F.p(c + r * math.cos(ang), -0.29, zc + r * 0.8 * math.sin(ang)), 0.025, 0.025)
    # pilasters + entablature + triangular pediment
    for s0 in (c - dw / 2 - 0.4, c + dw / 2 + 0.1):
        B.fbox("c_white", F, s0, s0 + 0.3, 0.0, 0.12, 0.45, 3.35)
        B.fbox("c_white", F, s0 - 0.04, s0 + 0.34, 0.0, 0.16, 0.45, 0.7)
        B.fbox("c_white", F, s0 - 0.04, s0 + 0.34, 0.0, 0.16, 3.2, 3.35)
    B.fbox("c_white", F, c - dw / 2 - 0.5, c + dw / 2 + 0.5, 0.0, 0.25, 3.35, 3.7)
    x0, x1 = c - dw / 2 - 0.6, c + dw / 2 + 0.6
    B.hexa("c_white", [F.p(x0, 0, 3.7), F.p(x1, 0, 3.7), F.p(x1, 0.3, 3.7), F.p(x0, 0.3, 3.7),
                       F.p(c - 0.01, 0, 4.45), F.p(c + 0.01, 0, 4.45), F.p(c + 0.01, 0.3, 4.45), F.p(c - 0.01, 0.3, 4.45)])
    for k in range(4):                                                  # granite steps
        B.fbox("g_curb", F, c - dw / 2 - 0.6, c + dw / 2 + 0.6, 0.0, 0.4 * (4 - k) + 0.1, 0.12 * k - 0.05, 0.12 * (k + 1))
    B.fbox("b318_36_lamp", F, c - dw / 2 - 0.8, c - dw / 2 - 0.62, 0.15, 0.4, 2.2, 2.65)
    B.fbox("b318_36_lamp", F, c + dw / 2 + 0.62, c + dw / 2 + 0.8, 0.15, 0.4, 2.2, 2.65)

def wall_face(B, F, L, He, entrance):
    bay = 2.8; ww = 1.0
    rows = [(0.95, 2.85), (Z1 + 0.75, Z1 + 2.65)]
    n = int((L - 1.0) // bay)
    if n < 1:
        B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)]); return
    m = (L - n * bay) / 2
    cols = [(m + i * bay + (bay - ww) / 2, m + i * bay + (bay + ww) / 2) for i in range(n)]
    dc = n // 2 if (entrance and n >= 3) else None
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for i, (a, b) in enumerate(cols):
            if a > cur: B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            if ri == 0 and i == dc:
                c = (a + b) / 2
                B.poly(WALL, [F.p(a, 0, zb), F.p(b, 0, zb), F.p(b, 0, zt), F.p(a, 0, zt)])
            else:
                window(B, F, a, b, zb, zt)
            cur = b
        if L > cur: B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dc is not None:
        a, b = cols[dc]; c = (a + b) / 2
        # cut: door wall drawn over window-row wall; door recess faces sit behind (d<0); patch facade in front
        door(B, F, c)
    # granite water table, limestone belt course, brick corner quoins
    B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.08, -0.1, 0.6)
    B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.06, Z1 + 0.05, Z1 + 0.3)
    for s0 in (0.0, L - 0.55):
        for k in range(int(He / 0.6)):
            w = 0.55 if k % 2 == 0 else 0.35
            B.fbox("c_brick2", F, s0 if s0 == 0 else L - w, (s0 + w) if s0 == 0 else L, 0.0, 0.03, k * 0.6 + 0.62, k * 0.6 + 1.18)
    # modillion cornice
    B.fbox("c_white", F, -0.1, L + 0.1, 0.0, 0.12, He - 0.55, He - 0.25)                # frieze/architrave
    B.fbox("c_white", F, -0.25, L + 0.25, 0.0, 0.5, He - 0.25, He - 0.12)               # soffit
    B.fbox("c_white", F, -0.3, L + 0.3, 0.0, 0.6, He - 0.12, He + 0.08)                 # crown fascia
    B.fbox("b318_36_gutter", F, -0.3, L + 0.3, 0.6, 0.72, He - 0.05, He + 0.12)
    k = 0.4
    while k < L - 0.3:
        B.fbox("b318_36_modillion", F, k - 0.06, k + 0.06, 0.12, 0.45, He - 0.37, He - 0.25); k += 0.55

def hip(B, P, z, t, pitch, m="c_slate"):
    import bmesh
    bm = bmesh.new(); vs = [bm.verts.new((q[0], q[1], z)) for q in P]
    f = bm.faces.new(vs); f.normal_update()
    if f.normal.z < 0: f.normal_flip()
    bmesh.ops.inset_region(bm, faces=[f], thickness=t, depth=t * math.tan(math.radians(pitch)), use_even_offset=True, use_boundary=True)
    for face in bm.faces:
        face.normal_update()
        pts = [tuple(v.co) for v in face.verts]
        if face.normal.z < -0.01 and len(pts) >= 3: pts = pts[::-1]
        B.poly(m, pts)
    bm.free()

def build(B, r, P, He, Ht):
    rnd = random.Random(31836)
    n = len(P)
    E = [Frame.between(P[i], P[(i + 1) % n]) for i in range(n)]
    longest = max(range(n), key=lambda i: E[i][1])
    for i, (F, L) in enumerate(E):
        wall_face(B, F, L, He, entrance=(L > 20))
    # floor slab cap beneath roof (hides interior), plinth
    sc_site.cap(B, "c_roofflat", P, [], He - 0.02)
    # main hipped roof: depth limited by the narrow middle range
    a, b = P[longest], P[(longest + 1) % n]
    Fm, Lm = E[longest]
    half = min(abs((p[0] - Fm.o[0]) * Fm.n[0] + (p[1] - Fm.o[1]) * Fm.n[1]) for j, p in enumerate(P) if abs((p[0] - Fm.o[0]) * Fm.n[0] + (p[1] - Fm.o[1]) * Fm.n[1]) > 2.0) / 2
    pitch = 45.0
    t = half * 0.95
    hip(B, P, He + 0.08, t, pitch)
    # end pavilions: cross hips rising to the GIS top
    for i in range(n):
        F, L = E[i]
        if 9.8 < L < 13.0:                                              # short end walls -> pavilion
            # pavilion rectangle: end wall extruded inward to its depth
            dep = 10.0
            Q = [P[i], P[(i + 1) % n], F.p(L, -dep, 0)[:2], F.p(0, -dep, 0)[:2]]
            Q = [tuple(q) for q in Q]
            pr = min(Ht - He - 0.1, L / 2 * 0.95 * math.tan(math.radians(pitch)))
            if sc_site.area(Q) < 0: Q = Q[::-1]
            hip(B, Q, He + 0.08, pr / math.tan(math.radians(pitch)), pitch)
            c = F.p(L / 2, -dep * 0.55, 0)
            sc_site.chimney(B, c[0], c[1], He + 2.0, Ht + 0.9, WALL, math.atan2(F.t[1], F.t[0]))
    # shed dormers on the long faces
    for i, (F, L) in enumerate(E):
        if L > 20:
            sc_site.dormers(B, F, L, He + 0.08, t, WALL, "brick", rnd, pitch=pitch)
    # rooftop: small skylight hatch + vent stacks
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    for k in (-6, 6):
        q = Fm.p(Lm / 2 + k, -half, 0)
        B.cyl("b318_36_lamp", q[0], q[1], 0.08, He + 1.5, He + half * 0.95 + 0.6, seg=8)
