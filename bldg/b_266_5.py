"""266-5: Cruft Laboratory (Harvard physics / electronics lab, Oxford St, 1915) - modelled as a four-storey
Georgian Revival red-brick block: granite water table, limestone belt courses, punched 12-over-12 sash windows with
deep reveals, splayed brick jack arches with limestone keystones, stone sills, pedimented limestone entrance with
panelled double doors and fanlight, modillioned wood cornice, slate hipped roof with copper-capped dormers,
brick chimneys and a small rooftop antenna mast."""
from sc_lib import *
import math, random
import sc_site

K = "b266_5_"
NF = 4


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.40, 0.15, 0.10), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.70, 0.66, 0.58), rough=0.8, stain=0.3, speck=0.1)
    M[K + "sash"] = mat_paint(K + "sash", (0.90, 0.89, 0.85), rough=0.45)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.90, 0.89, 0.85), rough=0.45)
    M[K + "cornice"] = mat_paint(K + "cornice", (0.88, 0.87, 0.82), rough=0.5)
    M[K + "modillion"] = mat_paint(K + "modillion", (0.88, 0.87, 0.82), rough=0.5)
    M[K + "door"] = mat_paint(K + "door", (0.08, 0.14, 0.10), rough=0.4)
    M[K + "metal"] = mat_paint(K + "metal", (0.12, 0.12, 0.12), rough=0.4, metallic=0.8)


def _window(B, F, a, b, zb, zt, W, top_arch=True):
    d = 0.3
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "stone", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    S = K + "sash"; t = 0.07
    B.fbox(S, F, a, b, -d, -d + 0.08, zb, zb + t); B.fbox(S, F, a, b, -d, -d + 0.08, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, -d + 0.08, zb, zt); B.fbox(S, F, b - t, b, -d, -d + 0.08, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, -d + 0.02, -d + 0.12, zm - 0.035, zm + 0.035)            # meeting rail (upper sash proud)
    M = K + "muntin"
    for k in (1, 2):                                                             # 3 lights wide
        s_ = a + (b - a) * k / 3
        B.fbox(M, F, s_ - 0.015, s_ + 0.015, -d + 0.01, -d + 0.06, zb, zt)
    for z0_, z1_ in ((zb, zm), (zm, zt)):                                        # 2 lights high per sash -> 12/12
        for k in (1,):
            zz = z0_ + (z1_ - z0_) * k / 2
            B.fbox(M, F, a, b, -d + 0.01, -d + 0.06, zz - 0.015, zz + 0.015)
    B.fbox(K + "stone", F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.14, zb)          # sill
    if top_arch:                                                                 # splayed jack arch + keystone
        h = 0.42; sp = 0.18
        B.hexa(W, [F.p(a - sp, 0, zt + h), F.p(a, 0, zt), F.p(b, 0, zt), F.p(b + sp, 0, zt + h),
                   F.p(a - sp, 0.04, zt + h), F.p(a, 0.04, zt), F.p(b, 0.04, zt), F.p(b + sp, 0.04, zt + h)][::1]) if False else None
        B.poly(W, [F.p(a, 0.035, zt), F.p(b, 0.035, zt), F.p(b + sp, 0.035, zt + h), F.p(a - sp, 0.035, zt + h)])
        B.poly(W, [F.p(a - sp, 0.035, zt + h), F.p(b + sp, 0.035, zt + h), F.p(b + sp, 0, zt + h), F.p(a - sp, 0, zt + h)])
        B.poly(W, [F.p(b, 0.035, zt), F.p(a, 0.035, zt), F.p(a, 0, zt), F.p(b, 0, zt)])
        c = (a + b) / 2
        B.fbox(K + "stone", F, c - 0.13, c + 0.13, 0.0, 0.08, zt - 0.05, zt + h + 0.05)


def _entry(B, F, c):
    dw = 1.9; zt = 2.9
    a, b = c - dw / 2, c + dw / 2
    B.fbox(K + "door", F, a, c - 0.01, -0.35, -0.28, 0.75, zt)
    B.fbox(K + "door", F, c + 0.01, b, -0.35, -0.28, 0.75, zt)
    for s0 in (a + 0.12, c + 0.12):                                              # door panels
        for z0 in (0.95, 1.9):
            B.fbox(K + "door", F, s0, s0 + dw / 2 - 0.25, -0.28, -0.25, z0, z0 + 0.75)
    B.fbox(K + "metal", F, c - 0.12, c - 0.06, -0.28, -0.2, 1.7, 1.78)
    B.fbox(K + "metal", F, c + 0.06, c + 0.12, -0.28, -0.2, 1.7, 1.78)
    B.fbox("c_glass", F, a, b, -0.33, -0.3, zt + 0.1, zt + 0.9)                   # transom light
    for k in range(1, 5):
        s_ = a + dw * k / 5
        B.fbox(K + "muntin", F, s_ - 0.02, s_ + 0.02, -0.33, -0.27, zt + 0.1, zt + 0.9)
    B.fbox(K + "sash", F, a, b, -0.35, -0.27, zt, zt + 0.1)
    for s_ in (a, b):                                                             # reveals
        B.fbox(K + "stone", F, s_ - 0.02 if s_ == a else s_, s_ if s_ == a else s_ + 0.02, -0.35, 0.0, 0.75, zt + 0.9)
    # stone surround: pilasters, entablature, triangular pediment
    for s0, s1 in ((a - 0.55, a), (b, b + 0.55)):
        B.fbox(K + "stone", F, s0, s1, 0.0, 0.22, 0.75, zt + 0.9)
        B.fbox(K + "stone", F, s0 - 0.05, s1 + 0.05, 0.0, 0.28, 0.75, 1.0)
        B.fbox(K + "stone", F, s0 - 0.05, s1 + 0.05, 0.0, 0.28, zt + 0.75, zt + 0.9)
    ze = zt + 0.9
    B.fbox(K + "stone", F, a - 0.65, b + 0.65, 0.0, 0.3, ze, ze + 0.55)
    B.fbox(K + "stone", F, a - 0.75, b + 0.75, 0.0, 0.4, ze + 0.55, ze + 0.7)
    zp = ze + 0.7; hp = 0.9; s0, s1 = a - 0.75, b + 0.75
    B.hexa(K + "stone", [F.p(s0, 0, zp), F.p(s1, 0, zp), F.p(s1, 0.4, zp), F.p(s0, 0.4, zp),
                         F.p(c - 0.01, 0, zp + hp), F.p(c + 0.01, 0, zp + hp), F.p(c + 0.01, 0.4, zp + hp), F.p(c - 0.01, 0.4, zp + hp)])
    for k in range(5):                                                            # granite steps
        B.fbox("g_curb", F, a - 1.0 - 0.15 * (4 - k), b + 1.0 + 0.15 * (4 - k), 0.0, 0.35 * (5 - k) + 0.1, 0.15 * k, 0.15 * (k + 1))
    for s_ in (a - 1.2, b + 1.2):                                                 # iron handrails
        B.pipe(K + "metal", F.p(s_, 1.9, 0.9), F.p(s_, 0.1, 1.65), 0.025, seg=6)
        B.pipe(K + "metal", F.p(s_, 1.9, 0.0), F.p(s_, 1.9, 0.9), 0.02, seg=6)


def _wall(B, F, L, He, W, door):
    FG = 4.6; FH = (He - 1.2 - FG) / (NF - 1)
    rows = [(1.2 + 1.0, 1.2 + FG - 0.9)]
    for k in range(1, NF):
        z = 1.2 + FG + (k - 1) * FH
        rows.append((z + 0.85, z + FH - 0.75 if k < NF - 1 else z + FH - 1.1))
    bay = 2.8; ww = 1.25
    n = int((L - 0.8) // bay)
    if n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        B.fbox("g_curb", F, -0.05, L + 0.05, 0, 0.08, 0, 1.2); return
    margin = (L - n * bay) / 2
    dbay = n // 2 if (door and n >= 3) else None
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        B.poly(W, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for a, b, i in cols:
            if ri == 0 and i == dbay:
                continue
            if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt, W, ri < NF - 1); cur = b
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dbay is not None:
        c = margin + dbay * bay + bay / 2
        # entrance recess: cut wall back where the door is by a dark recess plane (door sits in reveal)
        B.fbox(K + "stone", F, c - 0.97, c + 0.97, -0.36, -0.34, 0.7, 3.8)
        _entry(B, F, c)
    B.fbox("g_curb", F, -0.06, L + 0.06, 0.0, 0.1, 0.0, 1.2)                       # granite water table
    B.fbox("g_curb", F, -0.08, L + 0.08, 0.0, 0.14, 1.1, 1.25)
    zg = 1.2 + FG
    B.fbox(K + "stone", F, -0.06, L + 0.06, 0.0, 0.16, zg - 0.1, zg + 0.3)        # second-floor belt course
    za = rows[-1][0] - 0.2
    B.fbox(K + "stone", F, -0.04, L + 0.04, 0.0, 0.1, za - 0.18, za)               # top-floor sill course
    for s0, s1 in ((-0.02, 0.55), (L - 0.55, L + 0.02)):                           # brick quoin pilasters
        B.fbox(W, F, s0, s1, 0.0, 0.08, 1.25, He - 0.6)
    # modillioned cornice
    C = K + "cornice"
    B.fbox(C, F, -0.1, L + 0.1, 0.0, 0.18, He - 0.75, He - 0.45)                  # frieze board
    B.fbox(C, F, -0.15, L + 0.15, 0.0, 0.28, He - 0.45, He - 0.35)                # bed moulding
    B.fbox(C, F, -0.55, L + 0.55, 0.0, 0.75, He - 0.2, He)                        # corona
    B.fbox(C, F, -0.6, L + 0.6, 0.0, 0.82, He, He + 0.12)                         # cymatium / gutter
    nm = int(L / 0.55)
    for k in range(nm):
        s_ = (k + 0.5) * L / nm
        B.fbox(K + "modillion", F, s_ - 0.08, s_ + 0.08, 0.28, 0.7, He - 0.35, He - 0.2)
    nd = int(L / 0.2)
    for k in range(0, nd, 1):
        s_ = (k + 0.5) * L / nd
        B.fbox(K + "modillion", F, s_ - 0.05, s_ + 0.05, 0.18, 0.26, He - 0.62, He - 0.5)


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    P = sc_site.simplify(P, 0.5)
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("266-5")
    n = len(P)
    best, bi = -1e9, None                                                         # entrance on the long front facing south
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L > 12 and -(a[1] + b[1]) / 2 > best: best, bi = -(a[1] + b[1]) / 2, i
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i == bi)
    # roof: slate hip from eave (outset a bit under the cornice)
    zr = He + 0.12
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    Po = []
    for i in range(n):                                                            # outset footprint by 0.6 m
        p0, p1, p2 = P[i - 1], P[i], P[(i + 1) % n]
        def nrm(u, v):
            dx, dy = v[0] - u[0], v[1] - u[1]; l = math.hypot(dx, dy) or 1; return (dy / l, -dx / l)
        n1, n2 = nrm(p0, p1), nrm(p1, p2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]; bl = math.hypot(bx, by) or 1
        k = 0.6 / max(0.3, (bx * n1[0] + by * n1[1]) / bl)
        Po.append((p1[0] + bx / bl * k, p1[1] + by / bl * k))
    zt_ = Ht
    if len(Po) == 4:                                                              # explicit hipped roof on the quad
        L0 = math.hypot(Po[1][0] - Po[0][0], Po[1][1] - Po[0][1]); L1 = math.hypot(Po[2][0] - Po[1][0], Po[2][1] - Po[1][1])
        Q = Po if L0 >= L1 else Po[1:] + Po[:1]                                   # Q[0]-Q[1] long edge
        A, Bq, C, D = Q
        mS = ((A[0] + D[0]) / 2, (A[1] + D[1]) / 2); mE = ((Bq[0] + C[0]) / 2, (Bq[1] + C[1]) / 2)
        lx, ly = mE[0] - mS[0], mE[1] - mS[1]; LL = math.hypot(lx, ly); hw = 0.5 * (math.hypot(D[0] - A[0], D[1] - A[1]) + math.hypot(C[0] - Bq[0], C[1] - Bq[1])) / 2
        r0 = (mS[0] + lx / LL * hw, mS[1] + ly / LL * hw, zt_); r1 = (mE[0] - lx / LL * hw, mE[1] - ly / LL * hw, zt_)
        a3, b3, c3, d3 = [(p[0], p[1], zr) for p in (A, Bq, C, D)]
        for face in ([a3, b3, r1, r0], [b3, c3, r1], [c3, d3, r0, r1], [d3, a3, r0]):
            B.poly("c_slate", face)
        B.pipe("c_copper", r0, r1, 0.09, seg=8)                                   # copper ridge roll
        for p, rr in ((a3, r0), (b3, r1), (c3, r1), (d3, r0)):
            B.pipe("c_copper", p, rr, 0.07, seg=6)                                # copper hip rolls
    else:
        sc_site.hip_roof(B, Po, zr, Ht - zr, m="c_slate", pitch=40.0)
    B.poly("c_slate", [(p[0], p[1], zr) for p in Po][::-1])                       # soffit
    for i in range(n):                                                            # copper-capped dormers
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 7: continue
        tn = math.tan(math.radians(40)); setb = 0.9
        nd = 3 if L > 20 else 1
        for j in range(nd):
            c = L * (j + 1) / (nd + 1); w = 1.5
            zf = zr + 1.25; zt = zf + 1.6
            q = (zt + 0.3 - zr) / tn - 0.6
            B.fbox(K + "cornice", F, c - w / 2, c + w / 2, -q, -setb + 0.05, zr, zt)
            B.fbox("c_glass", F, c - w / 2 + 0.2, c + w / 2 - 0.2, -setb + 0.04, -setb + 0.07, zf + 0.3, zt - 0.2)
            B.fbox(K + "muntin", F, c - 0.025, c + 0.025, -setb + 0.05, -setb + 0.09, zf + 0.3, zt - 0.2)
            B.fbox(K + "muntin", F, c - w / 2 + 0.2, c + w / 2 - 0.2, -setb + 0.05, -setb + 0.09, zf + 1.0, zf + 1.05)
            hp = 0.55                                                             # gable pediment roof in copper
            for sg in (-1, 1):
                B.hexa("c_copper", [F.p(c, -q, zt + hp), F.p(c, -setb + 0.25, zt + hp), F.p(c + sg * (w / 2 + 0.15), -setb + 0.25, zt - 0.05), F.p(c + sg * (w / 2 + 0.15), -q, zt - 0.05),
                                    F.p(c, -q, zt + hp + 0.06), F.p(c, -setb + 0.25, zt + hp + 0.06), F.p(c + sg * (w / 2 + 0.15), -setb + 0.25, zt + 0.01), F.p(c + sg * (w / 2 + 0.15), -q, zt + 0.01)][:: 1] if sg > 0 else
                       [F.p(c + sg * (w / 2 + 0.15), -q, zt - 0.05), F.p(c + sg * (w / 2 + 0.15), -setb + 0.25, zt - 0.05), F.p(c, -setb + 0.25, zt + hp), F.p(c, -q, zt + hp),
                        F.p(c + sg * (w / 2 + 0.15), -q, zt + 0.01), F.p(c + sg * (w / 2 + 0.15), -setb + 0.25, zt + 0.01), F.p(c, -setb + 0.25, zt + hp + 0.06), F.p(c, -q, zt + hp + 0.06)])
            B.poly(K + "cornice", [F.p(c - w / 2, -setb + 0.05, zt), F.p(c + w / 2, -setb + 0.05, zt), F.p(c, -setb + 0.05, zt + hp - 0.05)])
    # chimneys at the hip ends, antenna mast
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    for x in (min(xs) + 3.0, max(xs) - 3.0):
        sc_site.chimney(B, x, cy, He, Ht + 1.2, W)
    B.cyl(K + "metal", cx + 2, cy, 0.05, Ht - 0.5, Ht + 6.0, seg=8)
    for zz in (Ht + 2.0, Ht + 4.0):
        B.box(K + "metal", cx + 1.2, cx + 2.8, cy - 0.02, cy + 0.02, zz, zz + 0.04)
