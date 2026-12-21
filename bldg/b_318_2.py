"""318-2: Thayer Hall (Ryder & Harris 1870), east side of the north Old Yard, Harvard - long Victorian brick dormitory.
Five storeys of red brick on a granite base, light granite belt courses, sills and keyed flat-arch lintels, recessed
6-over-6 sash, corbelled brick cornice with dentils, slate hipped roof with dormers and tall brick chimneys, granite-framed entries."""
from sc_lib import *
import math, random
import sc_site

K = "b318_2_"
FG, FH = 4.2, 3.8             # ground floor / upper floor heights (5 floors to the 19.8 m eave)


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.32, 0.12, 0.08), rough=0.85)
    M[K + "brown"] = mat_concrete(K + "brown", (0.50, 0.48, 0.44), rough=0.8, stain=0.3, speck=0.2)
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
    for f_ in (1 / 3, 2 / 3):                                       # 6-over-6: two vertical, two horizontal bars
        s_ = a + (b - a) * f_
        B.fbox(K + "muntin", F, s_ - 0.018, s_ + 0.018, -d, -d + 0.05, zb, zt)
    for z_ in ((zb + zm) / 2, (zm + zt) / 2):
        B.fbox(K + "muntin", F, a, b, -d, -d + 0.05, z_ - 0.018, z_ + 0.018)
    # brownstone sill on corbels and a keyed flat-arch lintel
    B.fbox(K + "brown", F, a - 0.1, b + 0.1, -0.02, 0.09, zb - 0.12, zb)
    for s_ in (a - 0.02, b - 0.1):
        B.fbox(K + "brown", F, s_, s_ + 0.12, 0.0, 0.07, zb - 0.26, zb - 0.12)
    B.fbox(K + "brown", F, a - 0.16, b + 0.16, -0.01, 0.04, zt, zt + 0.34)
    B.fbox(K + "brown", F, c - 0.13, c + 0.13, 0.0, 0.07, zt - 0.05, zt + 0.42)  # keystone
    if top_row:                                                     # projecting hood moulding on the top floor
        B.fbox(K + "brown", F, a - 0.22, b + 0.22, 0.0, 0.12, zt + 0.34, zt + 0.42)


def _door(B, F, c, W):
    dw, dh = 1.5, 3.0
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
    for k in range(5):
        z = 0 if k == 0 else FG + (k - 1) * FH
        zb = z + (1.05 if k == 0 else 0.85); zt = zb + (2.4 if k == 0 else 2.2)
        rows.append((zb, zt))
    bay = 2.9
    n = int((L - 0.7) // bay)
    if L < 2.0 or n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.08, 0.0, 0.75)
        for k in range(1, 5):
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
                c = margin + dbay * bay + bay / 2; zd = 0.45 + 3.0 + 0.8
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
            _window(B, F, a, b, zb, zt, W, ri == 4); cur = b
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dbay is not None:
        _door(B, F, margin + dbay * bay + bay / 2, W)
    # granite water table, brownstone belt courses (sill-level band above ground floor)
    B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.08, 0.0, 0.75)
    for k in range(1, 5):
        zz = FG + (k - 1) * FH
        B.fbox(K + "brown", F, -0.03, L + 0.03, 0.0, 0.06, zz - 0.1, zz + 0.12)


def _cornice(B, F, L, He, W):
    B.fbox(W, F, -0.02, L + 0.02, 0.0, 0.07, He - 1.0, He - 0.8)            # corbel course 1
    B.fbox(W, F, -0.04, L + 0.04, 0.0, 0.14, He - 0.8, He - 0.62)           # corbel course 2
    n = int(L / 0.32)
    for i in range(n):                                                       # brick dentils
        s = (i + 0.25) * L / n
        B.fbox(K + "dentil", F, s, s + 0.14, 0.0, 0.22, He - 0.62, He - 0.42)
    B.fbox(K + "brown", F, -0.08, L + 0.08, 0.0, 0.3, He - 0.42, He - 0.22)
    B.fbox(K + "sash", F, -0.12, L + 0.12, 0.0, 0.45, He - 0.22, He)         # painted wood crown / gutter


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]                                      # CCW: outward normal to the right
    W = K + "brick"
    rnd = random.Random("318-2")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    order = sorted(range(n), key=lambda i: -lens[i])
    doors = set(order[:2]) | set(i for i in range(n) if lens[i] > 14)
    rise = max(1.0, Ht - He)
    sc_site.cap(B, "c_slate", P, [], He)                                       # flat lead/slate deck between pavilions
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    sxx = sum((p[0] - cx) ** 2 for p in P); syy = sum((p[1] - cy) ** 2 for p in P); sxy = sum((p[0] - cx) * (p[1] - cy) for p in P)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy); cu, su = math.cos(ang), math.sin(ang)
    U = [(p[0] - cx) * cu + (p[1] - cy) * su for p in P]; V = [-(p[0] - cx) * su + (p[1] - cy) * cu for p in P]
    def w(u, v): return (cx + u * cu - v * su, cy + u * su + v * cu)
    u0, u1, v0, v1 = min(U), max(U), min(V), max(V)
    for _ in range(80):                                                      # shrink to the largest rectangle inside the plan
        pts = [w(u0 + (u1 - u0) * i / 12, v) for i in range(13) for v in (v0, v1)] + [w(u, v0 + (v1 - v0) * j / 6) for u in (u0, u1) for j in range(7)]
        bad = [q for q in pts if not sc_site._pip(q[0], q[1], P)]
        if not bad: break
        v0 += 0.15; v1 -= 0.15; u0 += 0.2; u1 -= 0.2
    R = [w(u0, v0), w(u1, v0), w(u1, v1), w(u0, v1)]
    if sc_site.area(R) < 0: R = R[::-1]
    hw = (v1 - v0) / 2; pitch = math.degrees(math.atan2(rise, 0.88 * hw))
    vm = (v0 + v1) / 2; ri = 0.92 * hw; zr_ = He + rise                       # explicit hipped roof, ridge along the long axis
    def W3(u, v, z): return (*w(u, v), z)
    a0, a1 = u0 + ri, u1 - ri
    ov = 0.0
    B.poly("c_slate", [W3(u0, v0, He), W3(u1, v0, He), W3(a1, vm, zr_), W3(a0, vm, zr_)])
    B.poly("c_slate", [W3(u1, v1, He), W3(u0, v1, He), W3(a0, vm, zr_), W3(a1, vm, zr_)])
    B.poly("c_slate", [W3(u1, v0, He), W3(u1, v1, He), W3(a1, vm, zr_)])
    B.poly("c_slate", [W3(u0, v1, He), W3(u0, v0, He), W3(a0, vm, zr_)])
    B.beam("c_copper", W3(a0, vm, zr_ + 0.05), W3(a1, vm, zr_ + 0.05), 0.22, 0.12)        # copper ridge roll
    for (pu, pv) in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
        B.beam("c_copper", W3(pu, pv, He + 0.05), W3(a0 if pu == u0 else a1, vm, zr_ + 0.05), 0.18, 0.1)   # hip flashing
    tins = ri; pitch = math.degrees(math.atan2(rise, ri))
    for i in range(4):
        F, L = Frame.between(R[i], R[(i + 1) % 4])
        B.fbox(K + "sash", F, -0.05, L + 0.05, -0.05, 0.12, He, He + 0.12)  # roof curb / flashing
        if tins and L > 8: sc_site.dormers(B, F, L, He, tins, W, "brick", rnd, pitch)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i in doors)
        if L > 0.6: _cornice(B, F, L, He, W)
    ext = (u1 - u0) / 2; cx, cy = w((u0 + u1) / 2, (v0 + v1) / 2)
    zr = He + rise
    for f in (-0.55, -0.2, 0.2, 0.55):
        x, y = cx + math.cos(ang) * f * ext, cy + math.sin(ang) * f * ext
        if sc_site._pip(x, y, P):
            sc_site.chimney(B, x, y, He, zr + 1.6, W, ang + math.pi / 2)
