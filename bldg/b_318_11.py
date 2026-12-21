"""318-11: two-storey 19th-c. brick institutional building north-west of the Yard (near Cambridge Common).
Two storeys of red brick on a granite base, brownstone belt courses, sills and keyed lintels, recessed 2-over-2 sash,
corbelled brick cornice with dentils, slate hipped roof with dormers and tall brick chimneys, brownstone-framed entries."""
from sc_lib import *
import math, random
import sc_site

K = "b318_11_"
FG, FH = 3.5, 3.5             # ground / upper floor heights (2 floors to the 7.0 m eave)
NF = 2


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.32, 0.12, 0.08), rough=0.85)
    M[K + "brown"] = mat_concrete(K + "brown", (0.27, 0.16, 0.11), rough=0.8, stain=0.3, speck=0.15)
    M[K + "sash"] = mat_paint(K + "sash", (0.80, 0.78, 0.72), rough=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.80, 0.78, 0.72), rough=0.4)
    M[K + "dentil"] = mat_paint(K + "dentil", (0.30, 0.13, 0.09), rough=0.8)
    M[K + "door"] = mat_paint(K + "door", (0.06, 0.12, 0.08), rough=0.35)
    M[K + "brass"] = mat_paint(K + "brass", (0.75, 0.55, 0.25), rough=0.3, metallic=1.0)


def _window(B, F, a, b, zb, zt, W, top_row):
    d = 0.24
    for s_ in (a, b):                                               # reveals
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "brown", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; S = K + "sash"
    B.fbox(S, F, a, b, -d, -d + 0.07, zb, zb + t); B.fbox(S, F, a, b, -d, -d + 0.07, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, -d + 0.07, zb, zt); B.fbox(S, F, b - t, b, -d, -d + 0.07, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, -d, -d + 0.09, zm - 0.04, zm + 0.04)          # meeting rail (upper sash proud)
    c = (a + b) / 2
    B.fbox(K + "muntin", F, c - 0.02, c + 0.02, -d, -d + 0.05, zb, zt)   # 2-over-2
    # brownstone sill on corbels and a keyed flat-arch lintel
    B.fbox(K + "brown", F, a - 0.1, b + 0.1, -0.02, 0.09, zb - 0.12, zb)
    for s_ in (a - 0.02, b - 0.1):
        B.fbox(K + "brown", F, s_, s_ + 0.12, 0.0, 0.07, zb - 0.26, zb - 0.12)
    B.fbox(K + "brown", F, a - 0.16, b + 0.16, -0.01, 0.04, zt, zt + 0.34)
    B.fbox(K + "brown", F, c - 0.13, c + 0.13, 0.0, 0.07, zt - 0.05, zt + 0.42)  # keystone
    if top_row:                                                     # projecting hood moulding on the top floor
        B.fbox(K + "brown", F, a - 0.22, b + 0.22, 0.0, 0.12, zt + 0.34, zt + 0.42)


def _door(B, F, c, W):
    dw, dh = 1.3, 2.4
    a, b = c - dw / 2, c + dw / 2
    B.fbox(K + "door", F, a, c - 0.01, -0.32, -0.26, 0.45, 0.45 + dh)
    B.fbox(K + "door", F, c + 0.01, b, -0.32, -0.26, 0.45, 0.45 + dh)
    for j in range(3):                                              # raised panels
        z0 = 0.65 + j * 0.92
        for s0 in (a + 0.12, c + 0.12):
            B.fbox(K + "sash", F, s0, s0 + dw / 2 - 0.25, -0.26, -0.24, z0, z0 + 0.7)
    B.fbox("c_glass", F, a, b, -0.31, -0.27, 0.45 + dh + 0.08, 0.45 + dh + 0.7)  # transom
    B.fbox(K + "sash", F, a, b, -0.31, -0.25, 0.45 + dh, 0.45 + dh + 0.08)
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, 0.45), F.p(s_, -0.32, 0.45), F.p(s_, -0.32, 0.45 + dh + 0.8), F.p(s_, 0, 0.45 + dh + 0.8)])
    B.poly(W, [F.p(a, 0, 0.45 + dh + 0.8), F.p(b, 0, 0.45 + dh + 0.8), F.p(b, -0.32, 0.45 + dh + 0.8), F.p(a, -0.32, 0.45 + dh + 0.8)])
    # brownstone surround: pilasters, entablature, cornice
    for s_ in (a - 0.45, b + 0.05):
        B.fbox(K + "brown", F, s_, s_ + 0.4, 0.0, 0.18, 0.45, 0.45 + dh + 0.8)
        B.fbox(K + "brown", F, s_ - 0.04, s_ + 0.44, 0.0, 0.24, 0.45, 0.85)
    B.fbox(K + "brown", F, a - 0.55, b + 0.55, 0.0, 0.22, 0.45 + dh + 0.8, 0.45 + dh + 1.25)
    B.fbox(K + "brown", F, a - 0.7, b + 0.7, 0.0, 0.38, 0.45 + dh + 1.25, 0.45 + dh + 1.45)
    for k in range(3):                                              # granite steps
        B.fbox("g_curb", F, a - 0.6 - 0.15 * k, b + 0.6 + 0.15 * k, 0.0, 0.5 + 0.38 * (2 - k) + 0.4, 0.15 * k, 0.15 * (k + 1))
    B.fbox(K + "brass", F, c + 0.12, c + 0.16, -0.26, -0.2, 1.4, 1.55)
    B.fbox(K + "brass", F, c - 0.16, c - 0.12, -0.26, -0.2, 1.4, 1.55)


def _wall(B, F, L, He, W, door):
    rows = []
    for k in range(NF):
        z = 0 if k == 0 else FG + (k - 1) * FH
        zb = z + (0.95 if k == 0 else 0.75); zt = zb + (1.95 if k == 0 else 1.85)
        rows.append((zb, zt))
    bay = 2.75
    n = int((L - 0.7) // bay)
    if L < 2.0 or n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.08, 0.0, 0.75)
        for k in range(1, NF):
            zz = FG + (k - 1) * FH
            B.fbox(K + "brown", F, -0.03, L + 0.03, 0.0, 0.06, zz - 0.1, zz + 0.12)
        return
    margin = (L - n * bay) / 2; ww = 1.05
    dbay = n // 2 if (door and n >= 3) else None
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        if zs[j + 1] > zs[j] + 1e-3:
            if j == 0 and dbay is not None:                         # leave the door hole in the base band
                c = margin + dbay * bay + bay / 2
                B.poly(W, [F.p(0, 0, 0), F.p(c - 0.75, 0, 0), F.p(c - 0.75, 0, zs[1]), F.p(0, 0, zs[1])])
                B.poly(W, [F.p(c + 0.75, 0, 0), F.p(L, 0, 0), F.p(L, 0, zs[1]), F.p(c + 0.75, 0, zs[1])])
            elif j == 2 and dbay is not None:
                c = margin + dbay * bay + bay / 2; zd = 0.45 + 2.4 + 0.8
                B.poly(W, [F.p(0, 0, zs[2]), F.p(c - 0.75, 0, zs[2]), F.p(c - 0.75, 0, zs[3]), F.p(0, 0, zs[3])])
                B.poly(W, [F.p(c + 0.75, 0, zs[2]), F.p(L, 0, zs[2]), F.p(L, 0, zs[3]), F.p(c + 0.75, 0, zs[3])])
                B.poly(W, [F.p(c - 0.75, 0, zd), F.p(c + 0.75, 0, zd), F.p(c + 0.75, 0, zs[3]), F.p(c - 0.75, 0, zs[3])])
            else:
                B.poly(W, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for a, b, i in cols:
            if ri == 0 and i == dbay:
                c = margin + i * bay + bay / 2
                B.poly(W, [F.p(cur, 0, zb), F.p(c - 0.75, 0, zb), F.p(c - 0.75, 0, zt), F.p(cur, 0, zt)])
                cur = c + 0.75; continue
            if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _window(B, F, a, b, zb, zt, W, ri == NF - 1); cur = b
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dbay is not None:
        _door(B, F, margin + dbay * bay + bay / 2, W)
    # granite water table, brownstone belt courses (sill-level band above ground floor)
    B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.08, 0.0, 0.75)
    for k in range(1, NF):
        zz = FG + (k - 1) * FH
        B.fbox(K + "brown", F, -0.03, L + 0.03, 0.0, 0.06, zz - 0.1, zz + 0.12)


def _cornice(B, F, L, He, W):
    B.fbox(W, F, -0.02, L + 0.02, 0.0, 0.07, He - 0.7, He - 0.58)            # corbel course 1
    B.fbox(W, F, -0.04, L + 0.04, 0.0, 0.14, He - 0.58, He - 0.46)           # corbel course 2
    n = int(L / 0.32)
    for i in range(n):                                                       # brick dentils
        s = (i + 0.25) * L / n
        B.fbox(K + "dentil", F, s, s + 0.14, 0.0, 0.22, He - 0.46, He - 0.32)
    B.fbox(K + "brown", F, -0.08, L + 0.08, 0.0, 0.3, He - 0.32, He - 0.18)
    B.fbox(K + "sash", F, -0.12, L + 0.12, 0.0, 0.45, He - 0.18, He)         # painted wood crown / gutter


def _clip(P, f, sign):
    """Sutherland-Hodgman: keep the part of polygon P where sign*f(p) >= 0."""
    out = []
    n = len(P)
    for k in range(n):
        a, b = P[k], P[(k + 1) % n]
        fa, fb = sign * f(a), sign * f(b)
        if fa >= 0: out.append(a)
        if (fa >= 0) != (fb >= 0):
            t = fa / (fa - fb); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]                                      # CCW: outward normal to the right
    W = K + "brick"
    rnd = random.Random("318-11")
    n = len(P)
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    sxx = sum((p[0] - cx) ** 2 for p in P); syy = sum((p[1] - cy) ** 2 for p in P); sxy = sum((p[0] - cx) * (p[1] - cy) for p in P)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux
    us = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in P]
    vs = [(p[0] - cx) * vx + (p[1] - cy) * vy for p in P]
    v0 = (max(vs) + min(vs)) / 2; hw = (max(vs) - min(vs)) / 2
    rise = max(1.0, Ht - He); k = rise / hw
    fv = lambda p: (p[0] - cx) * vx + (p[1] - cy) * vy - v0
    zr = lambda p: He + k * (hw - abs(fv(p)))
    # slate gable roof: two planar halves of the footprint split along the ridge, slight eave lift
    for sg in (1, -1):
        H = _clip(P, fv, sg)
        if len(H) >= 3:
            B.poly("c_slate", [(p[0], p[1], zr(p) + 0.02) for p in H])
    # ridge cap
    a_ = (cx + ux * min(us) + vx * v0, cy + uy * min(us) + vy * v0); b_ = (cx + ux * max(us) + vx * v0, cy + uy * max(us) + vy * v0)
    B.beam(K + "brown", (a_[0], a_[1], Ht + 0.04), (b_[0], b_[1], Ht + 0.04), w=0.22, h=0.12)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    order = sorted(range(n), key=lambda i: -lens[i])
    doors = set(order[:1])
    for i in range(n):
        A, Bp = P[i], P[(i + 1) % n]
        F, L = Frame.between(A, Bp)
        if L < 0.05: continue
        _wall(B, F, L, He, W, i in doors)
        # gable infill above the eave (for walls not parallel to the ridge)
        pts = [A]
        fa, fb = fv(A), fv(Bp)
        if (fa > 0) != (fb > 0) and abs(fa - fb) > 1e-6:
            t = fa / (fa - fb); pts.append((A[0] + (Bp[0] - A[0]) * t, A[1] + (Bp[1] - A[1]) * t))
        pts.append(Bp)
        gz = [zr(p) for p in pts]
        if max(gz) > He + 0.15:
            B.poly(W, [(pts[0][0], pts[0][1], He)] + [(pts[-1][0], pts[-1][1], He)] + [(p[0], p[1], z) for p, z in zip(pts[::-1], gz[::-1])])
            for j in range(len(pts) - 1):                                  # rake trim
                p, q = pts[j], pts[j + 1]
                if abs(gz[j] - gz[j + 1]) > 0.3:
                    B.beam(K + "sash", (p[0], p[1], gz[j] + 0.05), (q[0], q[1], gz[j + 1] + 0.05), w=0.12, h=0.22)
        if L > 0.6 and max(gz) < He + 0.6: _cornice(B, F, L, He, W)
        if L > 10 and max(gz) < He + 0.6: sc_site.dormers(B, F, L, He, hw * 0.95, W, "brick", rnd, math.degrees(math.atan(k)))
    for f in (-0.82, 0.82):                                                  # end chimneys on the ridge
        u = (max(us) if f > 0 else min(us)) * abs(f) if False else f * (max(us) - min(us)) / 2 + (max(us) + min(us)) / 2
        x, y = cx + ux * u + vx * v0, cy + uy * u + vy * v0
        if sc_site._pip(x, y, P):
            sc_site.chimney(B, x, y, He, Ht + 1.4, W, ang)
