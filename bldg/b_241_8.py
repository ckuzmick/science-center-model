"""241-8: Mallinckrodt chemistry complex, south block on Oxford St (Coolidge Shepley Bulfinch & Abbott, 1927-29).
Four-storey Georgian-Revival red-brick laboratory: limestone water table with basement windows, rusticated limestone
belt course, regular bays of white 6-over-6 / 9-over-9 double-hung sash in deep brick reveals with limestone sills,
brick flat-arch lintels and limestone keystones, limestone pedimented entrance frontispiece with pilasters, quarter-round
corner pavilion, modillioned limestone cornice, brick parapet with coping and balustrade panels, flat roof with a brick
mechanical penthouse, lab fume stacks and rooftop units."""
from sc_lib import *
import math
import sc_site

K = "b241_8_"
BAY = 3.1
FL = [1.25, 4.95, 8.55, 12.05, 15.45]      # floor levels: ground .. 4th + top of 4th windows region


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.30, 0.12, 0.08), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.6, 0.57, 0.5))
    M[K + "sash"] = mat_paint(K + "sash", (0.72, 0.71, 0.67), rough=0.4, dirt=0.15)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.72, 0.71, 0.67), rough=0.4, dirt=0.15)
    M[K + "door"] = mat_paint(K + "door", (0.03, 0.06, 0.04), rough=0.3, dirt=0.08)
    M[K + "roof"] = mat_membrane(K + "roof", (0.42, 0.42, 0.40))
    M[K + "mech"] = mat_paint(K + "mech", (0.58, 0.59, 0.58), rough=0.5, metallic=0.4)
    M[K + "louver"] = mat_paint(K + "louver", (0.22, 0.23, 0.22), rough=0.5, metallic=0.5)
    M[K + "baluster"] = M.get("c_lime") or mat_concrete(K + "baluster", (0.6, 0.57, 0.5))


def _window(B, F, a, b, zb, zt, W, lights=3, key=True):
    d = 0.3
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    S = K + "sash"; t = 0.08; f0, f1 = -d, -d + 0.09
    B.fbox(S, F, a, b, f0, f1, zb, zb + t); B.fbox(S, F, a, b, f0, f1, zt - t, zt)
    B.fbox(S, F, a, a + t, f0, f1, zb, zt); B.fbox(S, F, b - t, b, f0, f1, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, f0 + 0.02, f1 + 0.03, zm - 0.045, zm + 0.045)          # meeting rail
    m = K + "muntin"
    for j in range(1, lights):
        s = a + (b - a) * j / lights
        B.fbox(m, F, s - 0.014, s + 0.014, f0, f1 - 0.02, zb, zt)
    for half in ((zb, zm), (zm, zt)):
        z = (half[0] + half[1]) / 2
        B.fbox(m, F, a, b, f0, f1 - 0.02, z - 0.014, z + 0.014)
    B.fbox(K + "stone", F, a - 0.1, b + 0.1, -0.03, 0.07, zb - 0.13, zb)        # limestone sill
    # brick flat arch (soldier course, slightly proud) with limestone keystone
    B.fbox(W, F, a - 0.12, b + 0.12, 0.0, 0.03, zt, zt + 0.38)
    if key:
        c = (a + b) / 2
        B.poly(K + "stone", [F.p(c - 0.13, 0.06, zt - 0.06), F.p(c + 0.13, 0.06, zt - 0.06),
                             F.p(c + 0.18, 0.06, zt + 0.44), F.p(c - 0.18, 0.06, zt + 0.44)])
        B.fbox(K + "stone", F, c - 0.13, c + 0.13, 0.0, 0.06, zt - 0.06, zt + 0.40)


def _strip(B, F, W, s0, s1, z0, z1):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3:
        B.poly(W, [F.p(s0, 0, z0), F.p(s1, 0, z0), F.p(s1, 0, z1), F.p(s0, 0, z1)])


def _entrance(B, F, c, W):
    a, b = c - 1.0, c + 1.0; d = 0.6; zt = 3.4
    st = K + "stone"
    for s_ in (a, b):
        B.poly(st, [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(st, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("g_curb", [F.p(a, 0, 0.6), F.p(a, -d, 0.6), F.p(b, -d, 0.6), F.p(b, 0, 0.6)])
    B.fbox(K + "door", F, a + 0.05, c - 0.01, -d, -d + 0.07, 0.6, 2.9)
    B.fbox(K + "door", F, c + 0.01, b - 0.05, -d, -d + 0.07, 0.6, 2.9)
    for s0, s1 in ((a + 0.25, c - 0.25), (c + 0.25, b - 0.25)):
        B.fbox("c_glass", F, s0, s1, -d + 0.06, -d + 0.08, 1.7, 2.7)
        B.fbox(st, F, s0, s1, -d + 0.07, -d + 0.1, 0.9, 1.45)                 # raised lower panels
    B.fbox(K + "sash", F, a, b, -d, -d + 0.08, 2.9, 3.0)
    B.fbox("c_glass", F, a, b, -d, -d + 0.03, 3.0, zt)                        # transom
    for k in range(1, 5):
        s = a + (b - a) * k / 5
        B.fbox(K + "muntin", F, s - 0.02, s + 0.02, -d, -d + 0.06, 3.0, zt)
    # pilasters, entablature and triangular pediment
    for s0, s1 in ((a - 0.75, a - 0.25), (b + 0.25, b + 0.75)):
        B.fbox(st, F, s0 - 0.06, s1 + 0.06, 0.0, 0.32, 0.6, 0.95)                # plinth
        B.fbox(st, F, s0, s1, 0.0, 0.25, 0.95, 3.85)                             # shaft
        B.fbox(st, F, s0 - 0.06, s1 + 0.06, 0.0, 0.32, 3.85, 4.05)               # capital
    B.fbox(st, F, a - 0.95, b + 0.95, 0.0, 0.25, 0.0, 0.6)                       # surround base
    B.fbox(st, F, a - 0.25, b + 0.25, 0.0, 0.12, 0.6, 4.05)                      # architrave field
    B.fbox(st, F, a - 0.9, b + 0.9, 0.0, 0.3, 4.05, 4.55)                        # frieze
    B.fbox(st, F, a - 1.0, b + 1.0, 0.0, 0.42, 4.55, 4.7)                        # cornice
    h = 1.0; L0, L1 = a - 1.0, b + 1.0
    for dd in (0.0, 0.42):
        B.poly(st, [F.p(L0, dd, 4.7), F.p(L1, dd, 4.7), F.p(c, dd, 4.7 + h)])
    B.poly(st, [F.p(L0, 0, 4.7), F.p(c, 0, 4.7 + h), F.p(c, 0.42, 4.7 + h), F.p(L0, 0.42, 4.7)])
    B.poly(st, [F.p(c, 0, 4.7 + h), F.p(L1, 0, 4.7), F.p(L1, 0.42, 4.7), F.p(c, 0.42, 4.7 + h)])
    # granite steps
    for k in range(4):
        B.fbox("g_curb", F, a - 1.1, b + 1.1, 0.0, 1.6 - 0.35 * k, 0.15 * k, 0.15 * (k + 1))


def _edge(B, F, L, He, W, entrance):
    st = K + "stone"
    WT = FL[0]
    B.fbox(st, F, 0, L, 0.0, 0.1, 0.0, WT - 0.15)                               # water table
    B.fbox(st, F, -0.02, L + 0.02, 0.0, 0.16, WT - 0.15, WT)
    n = int(L // BAY)
    bays = []
    if n >= 1 and L >= 2.4:
        m = (L - n * BAY) / 2
        bays = [(m + i * BAY + BAY / 2) for i in range(n)]
    ent = bays[len(bays) // 2] if (entrance and len(bays) >= 5) else None
    ww = 1.25
    if ent is not None:
        _entrance(B, F, ent, W)
    # basement windows inside the water table
    for c in bays:
        if c == ent: continue
        B.fbox("c_glass", F, c - 0.55, c + 0.55, 0.06, 0.12, 0.3, 0.85)
        for j in (1, 2):
            s = c - 0.55 + 1.1 * j / 3
            B.fbox(K + "muntin", F, s - 0.015, s + 0.015, 0.1, 0.13, 0.3, 0.85)
    # storey windows: (sill, head, lights)
    rows = [(FL[0] + 0.7, FL[1] - 0.55, 3), (FL[1] + 0.7, FL[2] - 0.6, 3), (FL[2] + 0.7, FL[3] - 0.6, 3),
            (FL[3] + 0.6, FL[4] - 0.35, 3)]
    z = WT
    for k, (zb, zt) in enumerate([(r[0], r[1]) for r in rows]):
        ops = [(c - ww / 2, c + ww / 2) for c in bays if not (k == 0 and c == ent)]
        if k == 0 and ent is not None:
            ops_e = (ent - 1.0 - 0.95, ent + 1.0 + 0.95)
        else:
            ops_e = None
        _strip(B, F, W, 0, L, z, zb)
        top = (rows[k + 1][0] if k + 1 < len(rows) else He)
        _strip(B, F, W, 0, L, zt, top)
        prev = 0.0
        for (a, b) in ops:
            _strip(B, F, W, prev, a, zb, zt); _window(B, F, a, b, zb, zt, W, lights=3, key=(k != 3)); prev = b
        _strip(B, F, W, prev, L, zb, zt)
        z = top
    if ent is not None:
        # ground wall behind entrance is the strip; cut-in is drawn proud by the frontispiece
        pass
    # rusticated limestone belt course above ground storey and sill band below 4th floor
    B.fbox(st, F, -0.03, L + 0.03, 0.0, 0.12, FL[1] - 0.05, FL[1] + 0.3)
    B.fbox(st, F, -0.03, L + 0.03, 0.0, 0.06, FL[3] + 0.42, FL[3] + 0.6)
    # brick quoins at long-wall ends
    if L > 6:
        for k in range(int((He - WT) / 0.6)):
            zq = WT + 0.6 * k
            w_ = 0.75 if k % 2 == 0 else 0.45
            B.fbox(W, F, 0.0, w_, 0.0, 0.035, zq + 0.02, zq + 0.56)
            B.fbox(W, F, L - w_, L, 0.0, 0.035, zq + 0.02, zq + 0.56)
    # modillioned limestone cornice
    B.fbox(st, F, -0.1, L + 0.1, 0.0, 0.18, He - 0.9, He - 0.55)                # frieze band / architrave
    B.fbox(st, F, -0.3, L + 0.3, 0.0, 0.32, He - 0.55, He - 0.4)
    for i in range(int(L / 0.6)):
        s = 0.3 + 0.6 * i
        if s > L - 0.2: break
        B.fbox(K + "baluster", F, s - 0.07, s + 0.07, 0.3, 0.55, He - 0.4, He - 0.25)   # modillions
    B.fbox(st, F, -0.6, L + 0.6, 0.0, 0.65, He - 0.25, He - 0.05)
    B.fbox(st, F, -0.65, L + 0.65, 0.0, 0.7, He - 0.05, He + 0.05)
    # parapet: brick with limestone coping, balustraded panels over the bays on long walls
    zp0, zp1 = He + 0.05, He + 1.15
    if L > 12 and bays:
        prev = 0.0
        for c in bays[1:-1:2]:
            a, b = c - 1.2, c + 1.2
            B.fbox(W, F, prev, a, -0.35, 0.0, zp0, zp1); prev = b
            B.fbox(st, F, a, b, -0.3, -0.05, zp0, zp0 + 0.18)
            for q in range(10):
                sq = a + 0.12 + q * 0.24
                B.cyl(K + "baluster", *F.p(sq, -0.175, 0)[:2], 0.065, zp0 + 0.18, zp1 - 0.12, seg=8, cap=False)
        B.fbox(W, F, prev, L, -0.35, 0.0, zp0, zp1)
    else:
        B.fbox(W, F, 0, L, -0.35, 0.0, zp0, zp1)
    B.fbox(st, F, -0.05, L + 0.05, -0.4, 0.07, zp1 - 0.12, zp1 + 0.05)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    edges = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        F, L = Frame.between(a, b)
        if L > 0.05: edges.append((F, L, a, b))
    # entrance on the longest south-facing wall
    ent_i = max(range(len(edges)), key=lambda i: edges[i][1] * (1.0 if edges[i][0].n[1] < -0.7 else 0.3))
    for i, (F, L, a, b) in enumerate(edges):
        if L < 2.4:
            _strip(B, F, W, 0, L, 0.0, He)
            B.fbox(K + "stone", F, -0.05, L + 0.05, 0.0, 0.16, 0.0, FL[0])
            B.fbox(K + "stone", F, -0.3, L + 0.3, 0.0, 0.65, He - 0.55, He + 0.05)
            B.fbox(W, F, -0.05, L + 0.05, -0.35, 0.0, He + 0.05, He + 1.15)
            B.fbox(K + "stone", F, -0.1, L + 0.1, -0.4, 0.07, He + 1.03, He + 1.2)
            B.fbox(K + "stone", F, -0.03, L + 0.03, 0.0, 0.12, FL[1] - 0.05, FL[1] + 0.3)
        else:
            _edge(B, F, L, He, W, i == ent_i)
    # flat roof
    B.poly(K + "roof", [(p[0], p[1], He + 0.06) for p in P])
    # brick mechanical penthouse over the main bar
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    x0, x1 = 110.0, 134.0; y0, y1 = 25.0, 37.0
    if not (min(xs) < x0 and max(xs) > x1): x0, x1 = min(xs) + 8, max(xs) - 8
    if not (min(ys) < y0 and max(ys) > y1): y0, y1 = min(ys) + 6, max(ys) - 6
    zt = max(He + 3.0, Ht - 0.3)
    B.box(W, x0, x1, y0, y1, He, zt)
    B.box(K + "stone", x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, zt, zt + 0.25)
    B.box(K + "roof", x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.2, zt + 0.25, zt + 0.3)
    for Fr, Lr in rect_frames(x0, x1, y0, y1).values():
        nl = int(Lr // 4.0)
        for j in range(nl):
            c = (j + 0.5) * Lr / nl
            B.fbox(K + "louver", Fr, c - 0.9, c + 0.9, 0.0, 0.04, He + 1.2, zt - 0.8)
            for q in range(int((zt - 2.0 - He) / 0.15)):
                zq = He + 1.25 + q * 0.15
                B.fbox(K + "louver", Fr, c - 0.88, c + 0.88, 0.04, 0.1, zq, zq + 0.04)
            B.fbox(K + "stone", Fr, c - 1.0, c + 1.0, 0.0, 0.12, He + 1.05, He + 1.2)
    # lab fume stacks along the penthouse and rooftop units
    for j in range(6):
        sx = x0 + 2.0 + j * (x1 - x0 - 4.0) / 5
        B.cyl(K + "mech", sx, y1 + 1.5, 0.28, He, zt + 2.2, seg=14)
        B.cyl(K + "mech", sx, y1 + 1.5, 0.34, zt + 2.2, zt + 2.35, seg=14)
        B.box(K + "mech", sx - 0.4, sx + 0.4, y1 + 1.1, y1 + 1.9, He, He + 0.5)
    for (ux, uy) in ((x0 - 5.0, y0 + 2.5), (x1 + 4.0, y0 + 4.0), (x0 - 5.0, y1 - 2.0)):
        if min(xs) + 2 < ux < max(xs) - 2:
            B.box(K + "mech", ux - 1.6, ux + 1.6, uy - 1.0, uy + 1.0, He + 0.06, He + 1.8)
            B.box(K + "louver", ux - 1.5, ux + 1.5, uy - 1.02, uy - 0.98, He + 0.3, He + 1.6)
            B.cyl(K + "louver", ux, uy, 0.7, He + 1.8, He + 2.0, seg=16)
