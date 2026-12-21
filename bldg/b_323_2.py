"""323-2: Robinson Hall, east side of Harvard Yard on Quincy St (McKim, Mead & White, 1904).
Georgian-Revival red brick (Flemish-bond look) on a granite water table, Indiana-limestone belt courses, sills,
keyed flat-arch lintels and modillion-style cornice; recessed 2-over-2 sash; slate hipped roof with dormers and
brick chimneys; limestone-framed entries with granite steps."""
from sc_lib import *
import math, random
import sc_site

K = "b323_2_"
FG, FH = 4.6, 4.2             # ground / upper floor heights (2 tall floors to the 8.8 m eave)
NF = 2


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.32, 0.12, 0.08), rough=0.85)
    M[K + "brown"] = M.get("c_lime") or mat_concrete(K + "brown", (0.62, 0.58, 0.50), rough=0.8, stain=0.3, speck=0.15)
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
    rnd = random.Random("323-2")
    n = len(P)
    # floor slab cap at the eave so nothing is open if the hip inset is clamped
    B.poly(K + "brown", [(p[0], p[1], He - 0.01) for p in P])
    t = sc_site.hip_roof(B, P, He + 0.02, max(1.0, Ht - He), "c_slate", 38.0)
    for i in range(n):
        A, Bp = P[i], P[(i + 1) % n]
        F, L = Frame.between(A, Bp)
        if L < 0.05: continue
        _wall(B, F, L, He, W, L > 14)
        if L > 0.6: _cornice(B, F, L, He, W)
        if L > 10 and t > 2.2: sc_site.dormers(B, F, L, He, t, W, "brick", rnd, 38.0)
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    lens = sorted(range(n), key=lambda i: -math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]))
    zc = He + max(0.5, t) * math.tan(math.radians(38.0)) + 1.6
    for i in lens[:2]:                                                       # chimneys inboard of the two long walls
        A, Bp = P[i], P[(i + 1) % n]
        F, L = Frame.between(A, Bp)
        for f in (0.25, 0.75):
            x, y, _ = F.p(L * f, -max(1.2, t * 0.8), 0)
            if sc_site._pip(x, y, P):
                sc_site.chimney(B, x, y, He, zc, W, math.atan2(F.t[1], F.t[0]))
