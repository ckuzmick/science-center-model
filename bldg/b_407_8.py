"""407-8: Randolph Hall / Adams House 'Gold Coast' block (Bow St / Plympton St), courtyard plan.
Five-storey red-brick Georgian-revival dormitory around a central court: limestone ground storey with granite
water table, 6-over-6 double-hung sash in deep reveals with stone sills and keystoned splayed flat arches,
stone belt courses, dentilled modillion cornice, slate mansard band with copper flashing, flat roof behind,
brick chimneys and rooftop units; arched stone entrance portals with panelled doors and fanlights."""
from sc_lib import *
import math, random
import sc_site

K = "b407_8_"
FG = 4.1          # ground storey
FH = 3.45         # upper storeys


def materials(M):
    M[K + "brick"] = M.get("c_brick2") or mat_paint(K + "brick", (0.32, 0.12, 0.07), rough=0.85)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "dentil"] = M.get("c_lime") or mat_paint(K + "dentil", (0.7, 0.66, 0.58))
    M[K + "roof"] = mat_membrane(K + "roof", (0.40, 0.40, 0.39))
    M[K + "mech"] = mat_paint(K + "mech", (0.58, 0.59, 0.58), rough=0.5, metallic=0.4)


def _cw(R, ccw=False):
    R = [tuple(p) for p in R]
    return R[::-1] if (sc_site.area(R) > 0) != ccw else R


def _offset(R, d):
    """Offset a CW ring inward (into the building mass, -normal) by d with mitred corners."""
    n = len(R); out = []
    for i in range(n):
        a, b, c = R[i - 1], R[i], R[(i + 1) % n]
        def nrm(p, q):
            L = math.hypot(q[0] - p[0], q[1] - p[1]) or 1.0
            return ((q[1] - p[1]) / L, -(q[0] - p[0]) / L)
        n1, n2 = nrm(a, b), nrm(b, c)
        k = 1.0 + n1[0] * n2[0] + n1[1] * n2[1]
        k = max(k, 0.35)
        vx, vy = (n1[0] + n2[0]) / k, (n1[1] + n2[1]) / k
        m = math.hypot(vx, vy)
        if m > 1.6: vx, vy = vx / m * 1.6, vy / m * 1.6                    # tame spikes at sharp / jogged corners
        out.append((b[0] - d * vx, b[1] - d * vy))
    return out


def _sash(B, F, a, b, zb, zt, W, arch=True):
    d = 0.32
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; S = "c_trim"; dd = -d + 0.06
    B.fbox(S, F, a, b, -d, dd, zb, zb + t); B.fbox(S, F, a, b, -d, dd, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, dd, zb, zt); B.fbox(S, F, b - t, b, -d, dd, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, -d, dd + 0.03, zm - 0.035, zm + 0.035)                  # meeting rail (upper sash proud)
    m = K + "muntin"
    for k in (1, 2):                                                           # 6-over-6 glazing bars
        s_ = a + (b - a) * k / 3
        B.fbox(m, F, s_ - 0.016, s_ + 0.016, -d, -d + 0.035, zb, zt)
    for z_ in ((zb + zm) / 2, (zm + zt) / 2):
        B.fbox(m, F, a, b, -d, -d + 0.035, z_ - 0.016, z_ + 0.016)
    B.fbox("c_lime", F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.12, zb)          # stone sill
    if arch:                                                                   # splayed flat arch + keystone
        c = (a + b) / 2
        B.poly("c_lime", [F.p(a - 0.18, 0.025, zt + 0.32), F.p(a, 0.025, zt), F.p(b, 0.025, zt), F.p(b + 0.18, 0.025, zt + 0.32)])
        B.fbox("c_lime", F, c - 0.13, c + 0.13, 0.0, 0.06, zt - 0.05, zt + 0.40)


def _door(B, F, c, W):
    a, b = c - 0.85, c + 0.85; zs = 3.0; r = 0.85; d = 0.45; seg = 10
    arc = [(c - r * math.cos(math.pi * i / seg), zs + r * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zs), F.p(s_, 0, zs)])
    for i in range(seg):                                                       # arched soffit + fanlight
        (s0, z0), (s1, z1) = arc[i], arc[i + 1]
        B.poly("c_lime", [F.p(s0, 0, z0), F.p(s1, 0, z1), F.p(s1, -d, z1), F.p(s0, -d, z0)])
        B.poly("c_glass", [F.p(c, -d, zs), F.p(s1, -d, z1), F.p(s0, -d, z0)])
        B.poly("c_lime", [F.p(s0, 0.02, z0), F.p(s1, 0.02, z1),
                          F.p(c + (s1 - c) * 1.45, 0.02, zs + (z1 - zs) * 1.45), F.p(c + (s0 - c) * 1.45, 0.02, zs + (z0 - zs) * 1.45)])
    for i in range(1, seg, 2):                                                 # fanlight radial bars
        s_, z_ = arc[i]
        B.beam(K + "muntin", F.p(c, -d + 0.03, zs), F.p(s_, -d + 0.03, z_), w=0.03, h=0.03)
    B.fbox("c_trim", F, a, b, -d, -d + 0.08, zs - 0.12, zs)
    B.fbox("c_door", F, a + 0.05, c - 0.01, -d, -d + 0.07, 0.3, zs - 0.12)
    B.fbox("c_door", F, c + 0.01, b - 0.05, -d, -d + 0.07, 0.3, zs - 0.12)
    for s0 in (a + 0.18, c + 0.14):                                            # raised panels
        for z0, z1 in ((0.55, 1.45), (1.65, 2.7)):
            B.fbox("c_door", F, s0, s0 + 0.53, -d + 0.07, -d + 0.1, z0, z1)
    B.fbox("c_lime", F, a - 0.55, a - 0.12, 0.0, 0.18, 0.3, zs)                # pilasters
    B.fbox("c_lime", F, b + 0.12, b + 0.55, 0.0, 0.18, 0.3, zs)
    B.fbox("c_lime", F, a - 0.7, b + 0.7, 0.0, 0.3, zs + r + 0.35, zs + r + 0.6)   # entablature
    for k in range(3):
        B.fbox("g_curb", F, a - 0.7, b + 0.7, -d, 0.4 * (3 - k) - 0.1, 0.1 * k, 0.1 * (k + 1))


def _wall(B, F, L, W, He, door, rnd):
    rows = [(0.95, 0.95 + 2.15)]
    for k in range(4):
        z0 = FG + k * FH; rows.append((z0 + 0.75, z0 + 0.75 + 2.0))
    bay = 3.05; ww = 1.18
    n = int((L - 1.2) // bay)
    if n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)]); return
    mg = (L - n * bay) / 2
    dbay = n // 2 if door and n >= 3 else None
    cols = [(mg + i * bay + (bay - ww) / 2, mg + i * bay + (bay + ww) / 2) for i in range(n)]
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for ri, (zb, zt) in enumerate(rows):
        mat = "c_lime" if ri == 0 else W
        cur = 0.0
        for i, (a, b) in enumerate(cols):
            if ri == 0 and i == dbay: continue
            if a > cur: B.poly(mat, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            _sash(B, F, a, b, zb, zt, mat, arch=ri > 0); cur = b
        if L > cur: B.poly(mat, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    for j in range(0, len(zs) - 1, 2):
        z0, z1 = zs[j], zs[j + 1]
        mat = "c_lime" if z1 <= FG + 0.01 else W
        if z0 < FG < z1:
            B.poly("c_lime", [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, FG), F.p(0, 0, FG)])
            B.poly(W, [F.p(0, 0, FG), F.p(L, 0, FG), F.p(L, 0, z1), F.p(0, 0, z1)]); continue
        if dbay is not None and z0 < 3.0:
            c = mg + dbay * bay + bay / 2
            B.poly(mat, [F.p(0, 0, z0), F.p(c - 0.85, 0, z0), F.p(c - 0.85, 0, z1), F.p(0, 0, z1)])
            B.poly(mat, [F.p(c + 0.85, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(c + 0.85, 0, z1)])
        else:
            B.poly(mat, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])
    if dbay is not None:                                                     # fill around the door between rows
        c = mg + dbay * bay + bay / 2; zb, zt = rows[0]
        B.poly("c_lime", [F.p(cols[dbay][0], 0, zb), F.p(c - 0.85, 0, zb), F.p(c - 0.85, 0, zt), F.p(cols[dbay][0], 0, zt)])
        B.poly("c_lime", [F.p(c + 0.85, 0, zb), F.p(cols[dbay][1], 0, zb), F.p(cols[dbay][1], 0, zt), F.p(c + 0.85, 0, zt)])
        # arch area above 3.0 up to row top: wall with the arch cut is approximated by the surround
        B.poly("c_lime", [F.p(c - 0.85, 0, 3.0), F.p(c + 0.85, 0, 3.0), F.p(c + 0.85, 0, zt), F.p(c - 0.85, 0, zt)]) if False else None
        _door(B, F, c, "c_lime")
    # horizontal stonework
    B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.09, 0.0, 0.75)                  # granite water table
    B.fbox("c_lime", F, -0.05, L + 0.05, 0.0, 0.12, FG - 0.25, FG + 0.05)      # ground-storey cornice / belt
    B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.06, FG + FH - 0.08, FG + FH + 0.1)
    B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.06, FG + 3 * FH - 0.08, FG + 3 * FH + 0.1)
    for s0 in (0.0, L - 0.55):                                                # stone quoins at the wall ends
        for k in range(int((He - FG) // 0.6)):
            z0 = FG + 0.1 + k * 0.6; w_ = 0.55 if k % 2 == 0 else 0.35
            a = s0 if s0 == 0 else L - w_
            B.fbox("c_lime", F, a, a + w_, 0.0, 0.03, z0, z0 + 0.5)
    # cornice: architrave, frieze, dentils, corona, cyma
    B.fbox("c_lime", F, -0.1, L + 0.1, 0.0, 0.12, He - 0.95, He - 0.75)
    B.fbox(K + "dentil", F, -0.15, L + 0.15, 0.0, 0.18, He - 0.45, He - 0.38)
    m = 0.2
    while m < L - 0.1:
        B.fbox(K + "dentil", F, m, m + 0.1, 0.0, 0.2, He - 0.38, He - 0.24); m += 0.22
    B.fbox("c_lime", F, -0.3, L + 0.3, 0.0, 0.48, He - 0.24, He - 0.06)
    B.fbox("c_copper", F, -0.32, L + 0.32, 0.0, 0.52, He - 0.06, He + 0.02)


def build(B, r, P, He, Ht):
    rnd = random.Random(4078)
    W = K + "brick"
    outer = _cw(P, ccw=True)     # outward normal = right of tangent: outer ring CCW, courtyard rings CW
    holes = [_cw(sc_site.simplify(h)) for h in r.get("h", [])]
    rings = [(outer, True)] + [(h, False) for h in holes]
    lmax = max(math.hypot(outer[(i + 1) % len(outer)][0] - outer[i][0], outer[(i + 1) % len(outer)][1] - outer[i][1]) for i in range(len(outer)))
    for R, isout in rings:
        for i in range(len(R)):
            a, b = R[i], R[(i + 1) % len(R)]
            F, L = Frame.between(a, b)
            if L < 0.3: continue
            door = isout and L > 18 and (L >= lmax - 0.1 or L > 30)
            _wall(B, F, L, W, He, door, rnd)
    # roof: slate mansard band (wall line -> inset) + flat membrane deck
    rise = max(1.2, Ht - He); t = rise / math.tan(math.radians(55))
    insets = []
    for R, isout in rings:
        I = _offset(R, t + 0.1)
        insets.append(I)
        for i in range(len(R)):
            a, b = R[i], R[(i + 1) % len(R)]; ia, ib = I[i], I[(i + 1) % len(R)]
            B.poly("c_slate", [(a[0], a[1], He + 0.02), (b[0], b[1], He + 0.02), (ib[0], ib[1], Ht), (ia[0], ia[1], Ht)])
            B.poly("c_copper", [(ia[0], ia[1], Ht), (ib[0], ib[1], Ht), (ib[0], ib[1], Ht + 0.12), (ia[0], ia[1], Ht + 0.12)])
            B.poly("c_copper", [(ia[0], ia[1], Ht + 0.12), (ib[0], ib[1], Ht + 0.12), (ib[0], ib[1] , Ht + 0.12), (ia[0], ia[1], Ht + 0.12)])
    sc_site.cap(B, K + "roof", insets[0], insets[1:], Ht)
    # chimneys at the outer corners of the long ranges, rooftop units and a stair bulkhead
    for i in range(0, len(outer), 2):
        a, b = outer[i], outer[(i + 1) % len(outer)]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 9: continue
        F, _ = Frame.between(a, b)
        x, y, _z = F.p(L * 0.5, -(t + 0.9), 0)
        sc_site.chimney(B, x, y, He, Ht + 2.4, W, ang=math.atan2(b[1] - a[1], b[0] - a[0]))
    cx = sum(p[0] for p in insets[0]) / len(insets[0]); cy = sum(p[1] for p in insets[0]) / len(insets[0])
    # find roof points on the deck between outer and courtyard: midpoint between outer inset vertex and hole centroid
    hc = (sum(p[0] for p in holes[0]) / len(holes[0]), sum(p[1] for p in holes[0]) / len(holes[0])) if holes else (cx, cy)
    for k, p in enumerate(insets[0][::3][:4]):
        x = p[0] * 0.75 + hc[0] * 0.25; y = p[1] * 0.75 + hc[1] * 0.25
        if not sc_site._pip(x, y, outer) or any(sc_site._pip(x, y, h) for h in holes): continue
        if k == 0:
            B.box(W, x - 1.6, x + 1.6, y - 1.6, y + 1.6, Ht, Ht + 2.6)
            B.box("c_copper", x - 1.75, x + 1.75, y - 1.75, y + 1.75, Ht + 2.6, Ht + 2.8)
        else:
            B.box(K + "mech", x - 1.0, x + 1.0, y - 0.7, y + 0.7, Ht, Ht + 1.3)
            B.cyl(K + "mech", x, y, 0.45, Ht + 1.3, Ht + 1.6, seg=16)
