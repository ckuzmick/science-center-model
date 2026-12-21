"""325-6: The Inn at Harvard (1991, Graham Gund), Harvard St / Mass Ave.
Four-storey red-brick block with a big quarter-round corner facing Massachusetts Avenue; cast-stone water table,
belt course over the tall ground floor, stone sills and keyed lintels, white double-hung sash with muntins, a
projecting stone cornice and coped parapet; flat roof around a hipped glass skylight over the central atrium,
rooftop mechanical units; main entrance with canopy on the rounded corner."""
from sc_lib import *
import math
import sc_site

K = "b325_6_"
GF = 4.3                 # ground floor height
FH = 3.35                # upper floor height


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.34, 0.13, 0.08), rough=0.85)
    M[K + "stone"] = M.get("c_lime") or mat_concrete(K + "stone", (0.62, 0.58, 0.52))
    M[K + "sash"] = mat_paint(K + "sash", (0.72, 0.71, 0.67), rough=0.4, dirt=0.15)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.72, 0.71, 0.67), rough=0.4, dirt=0.15)
    M[K + "door"] = mat_paint(K + "door", (0.03, 0.06, 0.04), rough=0.3)
    M[K + "canopy"] = mat_paint(K + "canopy", (0.03, 0.05, 0.035), rough=0.6)
    M[K + "roof"] = mat_membrane(K + "roof", (0.45, 0.45, 0.43))
    M[K + "mech"] = mat_paint(K + "mech", (0.62, 0.63, 0.62), rough=0.5, metallic=0.4)
    M[K + "skyframe"] = mat_paint(K + "skyframe", (0.12, 0.13, 0.13), rough=0.35, metallic=0.6)


def _dp(pts, eps):
    if len(pts) < 3: return pts
    a, b = Vector((*pts[0], 0)), Vector((*pts[-1], 0)); ab = b - a; L = ab.length
    best, bi = -1, 0
    for i in range(1, len(pts) - 1):
        p = Vector((*pts[i], 0))
        d = (p - a).length if L < 1e-9 else abs(ab.x * (p.y - a.y) - ab.y * (p.x - a.x)) / L
        if d > best: best, bi = d, i
    if best <= eps: return [pts[0], pts[-1]]
    return _dp(pts[:bi + 1], eps)[:-1] + _dp(pts[bi:], eps)


def outline(raw):
    pts = [tuple(p) for p in raw]
    # split the ring at its two farthest points so DP works on open chains
    i0 = 0; i1 = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
    out = _dp(pts[i0:i1 + 1], 0.3)[:-1] + _dp(pts[i1:] + [pts[0]], 0.3)[:-1]
    if sc_site.area(out) < 0: out = out[::-1]
    return out


def _window(B, F, a, b, zb, zt, W, ground=False):
    d = 0.24; S = K + "sash"; Mn = K + "muntin"; ST = K + "stone"
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(ST, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    g = -d + 0.04
    B.poly("c_glass", [F.p(a, g, zb), F.p(b, g, zb), F.p(b, g, zt), F.p(a, g, zt)])
    t = 0.07
    B.fbox(S, F, a, b, -d, -d + 0.1, zb, zb + t); B.fbox(S, F, a, b, -d, -d + 0.1, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, -d + 0.1, zb, zt); B.fbox(S, F, b - t, b, -d, -d + 0.1, zb, zt)
    zm = (zb + zt) / 2 + (0.35 if ground else 0.0)
    B.fbox(S, F, a, b, -d + 0.02, -d + 0.12, zm - 0.04, zm + 0.04)          # meeting rail
    w = b - a
    for k in (1, 2):                                                         # 6-over-6 muntins
        s_ = a + w * k / 3
        B.fbox(Mn, F, s_ - 0.015, s_ + 0.015, -d + 0.03, -d + 0.08, zb, zt)
    for z_ in ((zb + zm) / 2, (zm + zt) / 2):
        B.fbox(Mn, F, a, b, -d + 0.03, -d + 0.08, z_ - 0.015, z_ + 0.015)
    B.fbox(ST, F, a - 0.08, b + 0.08, -0.02, 0.07, zb - 0.1, zb)             # projecting sill
    B.fbox(ST, F, a - 0.14, b + 0.14, -0.01, 0.03, zt, zt + 0.32)            # flat stone lintel
    c = (a + b) / 2
    B.fbox(ST, F, c - 0.12, c + 0.12, -0.01, 0.06, zt - 0.04, zt + 0.38)     # keystone


def _door(B, F, c, W):
    a, b = c - 1.3, c + 1.3; d = 0.5; zt = 3.2; ST = K + "stone"
    for s_ in (a, b):
        B.poly(ST, [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(ST, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.fbox(K + "door", F, a + 0.1, c - 0.02, -d, -d + 0.06, 0.0, 2.5)
    B.fbox(K + "door", F, c + 0.02, b - 0.1, -d, -d + 0.06, 0.0, 2.5)
    for s0, s1 in ((a + 0.3, c - 0.3), (c + 0.3, b - 0.3)):
        B.fbox("c_glass", F, s0, s1, -d + 0.04, -d + 0.08, 0.6, 2.2)
    B.fbox(K + "sash", F, a, b, -d, -d + 0.1, 2.5, 2.6)
    B.fbox("c_glass", F, a, b, -d + 0.02, -d + 0.05, 2.6, zt)
    B.fbox(K + "muntin", F, c - 0.02, c + 0.02, -d, -d + 0.08, 2.6, zt)
    B.fbox("c_gold", F, c - 0.1, c - 0.06, -d + 0.06, -d + 0.12, 0.9, 1.6)   # pulls
    B.fbox("c_gold", F, c + 0.06, c + 0.1, -d + 0.06, -d + 0.12, 0.9, 1.6)
    # canopy on posts
    B.fbox(K + "canopy", F, a - 1.0, b + 1.0, 0.0, 3.0, 3.4, 3.7)
    B.fbox(K + "sash", F, a - 1.05, b + 1.05, 0.0, 3.05, 3.7, 3.78)
    for s_ in (a - 0.85, b + 0.85):
        B.fbox(K + "skyframe", F, s_ - 0.07, s_ + 0.07, 2.75, 2.89, 0.0, 3.4)
    B.fbox("c_lampshop", F, a, b, 0.4, 2.6, 3.38, 3.4)
    B.fbox(ST, F, a - 0.4, b + 0.4, 0.0, 3.2, -0.05, 0.15)                   # step


def _wall(B, F, L, He, W, door_at=None):
    rows = [(0.75, GF - 0.75, True)]
    z = GF
    while z + FH <= He - 0.6:
        rows.append((z + 0.85, z + FH - 0.65, False)); z += FH
    zc = z                                                                    # cornice level
    nb = max(0, int((L - 0.8) / 2.9))
    wins = []
    if nb:
        pitch = L / nb
        for k in range(nb):
            c = pitch * (k + 0.5); ww = min(1.25, pitch - 0.9)
            if ww > 0.6: wins.append((c - ww / 2, c + ww / 2, c))
    # piers and spandrels
    edges = [0.0]
    for a, b, c in wins: edges += [a, b]
    edges.append(L)
    for i in range(0, len(edges), 2):
        s0, s1 = edges[i], edges[i + 1]
        if s1 - s0 > 1e-3: B.poly(W, [F.p(s0, 0, 0), F.p(s1, 0, 0), F.p(s1, 0, He), F.p(s0, 0, He)])
    for a, b, c in wins:
        is_door = door_at is not None and abs(c - door_at) < 0.1
        zz = 0.0
        for zb, zt, g in rows:
            zb_ = 0.0 if (is_door and g) else zb
            zt_ = 3.2 if (is_door and g) else zt
            if zb_ > zz: B.poly(W, [F.p(a, 0, zz), F.p(b, 0, zz), F.p(b, 0, zb_), F.p(a, 0, zb_)])
            if is_door and g:
                # widen door opening into pier faces is avoided: door uses window bay width
                _door_bay(B, F, a, b, c, W)
            else:
                _window(B, F, a, b, zb, zt, W, g)
            zz = zt_
        B.poly(W, [F.p(a, 0, zz), F.p(b, 0, zz), F.p(b, 0, He), F.p(a, 0, He)])
    ST = K + "stone"
    B.fbox(ST, F, -0.05, L + 0.05, 0.0, 0.12, 0.0, 0.7)                       # water table
    B.fbox(ST, F, -0.05, L + 0.05, 0.0, 0.08, GF - 0.3, GF)                   # belt course
    B.fbox(ST, F, -0.05, L + 0.05, 0.0, 0.08, rows[1][0] - 0.12, rows[1][0] - 0.0) if len(rows) > 1 else None
    B.fbox(ST, F, -0.1, L + 0.1, 0.0, 0.18, zc - 0.05, zc + 0.25)            # cornice: fascia
    B.fbox(ST, F, -0.2, L + 0.2, 0.0, 0.42, zc + 0.25, zc + 0.45)            # corona
    B.fbox(K + "muntin", F, -0.1, L + 0.1, 0.0, 0.12, zc - 0.25, zc - 0.05)  # dentil band (small)
    for k in range(int(L / 0.45)):
        s_ = 0.2 + k * 0.45
        B.fbox(ST, F, s_, s_ + 0.18, 0.12, 0.26, zc + 0.05, zc + 0.25)       # modillions
    B.fbox(ST, F, -0.05, L + 0.05, -0.3, 0.06, He, He + 0.12)                 # parapet coping
    B.poly(W, [F.p(L, -0.3, zc + 0.45), F.p(0, -0.3, zc + 0.45), F.p(0, -0.3, He), F.p(L, -0.3, He)])


def _door_bay(B, F, a, b, c, W):
    d = 0.4; zt = 3.2; ST = K + "stone"
    for s_ in (a, b):
        B.poly(ST, [F.p(s_, 0, 0), F.p(s_, -d, 0), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(ST, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.fbox(K + "door", F, a + 0.05, b - 0.05, -d, -d + 0.06, 0.0, 2.5)
    B.fbox("c_glass", F, a + 0.25, b - 0.25, -d + 0.04, -d + 0.08, 0.7, 2.2)
    B.fbox(K + "sash", F, a, b, -d, -d + 0.1, 2.5, 2.6)
    B.fbox("c_glass", F, a, b, -d + 0.02, -d + 0.05, 2.6, zt)
    B.fbox(ST, F, a - 0.2, b + 0.2, -0.01, 0.05, zt, zt + 0.45)
    B.fbox("c_gold", F, (a + b) / 2 - 0.02, (a + b) / 2 + 0.02, -d + 0.06, -d + 0.12, 0.9, 1.6)


def build(B, r, P, He, Ht):
    O = outline(r["p"])
    W = K + "brick"; n = len(O)
    lens = [math.hypot(O[(i + 1) % n][0] - O[i][0], O[(i + 1) % n][1] - O[i][1]) for i in range(n)]
    # main entrance: chord of the rounded corner closest to the corner's middle (south-east)
    cx = sum(p[0] for p in O) / n; cy = sum(p[1] for p in O) / n
    best = None
    for i in range(n):
        a, b = O[i], O[(i + 1) % n]
        if 3.5 < lens[i] < 9.0:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            sc = (mx - cx) - (my - cy)                           # south-east-most
            if best is None or sc > best[0]: best = (sc, i)
    ent = best[1] if best else max(range(n), key=lambda i: lens[i])
    side_door = max(range(n), key=lambda i: lens[i])
    for i in range(n):
        a, b = O[i], O[(i + 1) % n]
        if lens[i] < 0.05: continue
        F, L = Frame.between(a, b)
        door = None
        if i in (ent, side_door):
            nb = max(1, int((L - 0.8) / 2.9)); pitch = L / nb
            door = pitch * (nb // 2 + 0.5)
        _wall(B, F, L, He, W, door)
        if i == ent and door is not None:
            pass
    # canopies at the two entrances
    for i in (ent, side_door):
        a, b = O[i], O[(i + 1) % n]; F, L = Frame.between(a, b)
        nb = max(1, int((L - 0.8) / 2.9)); pitch = L / nb; c = pitch * (nb // 2 + 0.5)
        B.fbox(K + "canopy", F, c - 1.6, c + 1.6, 0.0, 2.4, 3.45, 3.7)
        B.fbox(K + "sash", F, c - 1.65, c + 1.65, 0.0, 2.45, 3.7, 3.78)
        for s_ in (c - 1.45, c + 1.45):
            B.fbox(K + "skyframe", F, s_ - 0.06, s_ + 0.06, 2.2, 2.32, 0.0, 3.45)
        B.fbox("c_lampshop", F, c - 1.2, c + 1.2, 0.3, 2.1, 3.43, 3.45)
    # roof deck, inset behind parapet
    zr = He - 0.55
    sc_site.cap(B, K + "roof", O, [], zr)
    # atrium skylight: hipped glass roof aligned to the longest wall
    i = side_door; a, b = O[i], O[(i + 1) % n]
    tx, ty = (b[0] - a[0]) / lens[i], (b[1] - a[1]) / lens[i]; nx, ny = -ty, tx
    hw, hd = 7.5, 6.0
    def q(u, v, z): return (cx + tx * u + nx * v, cy + ty * u + ny * v, z)
    zb = He + 0.35
    base = [q(-hw, -hd, zb), q(hw, -hd, zb), q(hw, hd, zb), q(-hw, hd, zb)]
    for k in range(4):                                                    # curb
        p0, p1 = base[k], base[(k + 1) % 4]
        B.poly(K + "skyframe", [(p0[0], p0[1], zr), (p1[0], p1[1], zr), (p1[0], p1[1], zb), (p0[0], p0[1], zb)])
    rz = max(Ht, zb + 2.0); rl = hw - hd
    r0, r1 = q(-rl, 0, rz), q(rl, 0, rz)
    B.poly("c_glass", [base[0], base[1], r1, r0]); B.poly("c_glass", [base[2], base[3], r0, r1])
    B.poly("c_glass", [base[1], base[2], r1]); B.poly("c_glass", [base[3], base[0], r0])
    B.beam(K + "skyframe", r0, r1, 0.12, 0.12)
    for p0, p1 in ((base[0], r0), (base[1], r1), (base[2], r1), (base[3], r0)):
        B.beam(K + "skyframe", p0, p1, 0.1, 0.1)
    for k in range(1, 10):                                                 # glazing bars
        u = -hw + 2 * hw * k / 10
        uu = max(-rl, min(rl, u))
        for v in (-hd, hd):
            B.beam(K + "skyframe", q(u, v, zb), q(uu, 0, rz), 0.06, 0.06)
    for p0, p1 in zip(base, base[1:] + base[:1]):
        B.beam(K + "skyframe", p0, p1, 0.1, 0.1)
    # mechanical units and stair bulkhead
    for (u, v, w, d, h) in ((-hw - 6.0, -2.0, 3.0, 2.2, 1.8), (hw + 3.5, 3.0, 2.6, 1.8, 1.5), (hw + 3.5, -3.5, 2.0, 2.0, 1.2)):
        c = [q(u - w / 2, v - d / 2, zr), q(u + w / 2, v - d / 2, zr), q(u + w / 2, v + d / 2, zr), q(u - w / 2, v + d / 2, zr)]
        B.hexa(K + "mech", c + [(p[0], p[1], zr + h) for p in c])
        for k in range(3):
            pu = u - w / 2 + w * (k + 0.5) / 3
            B.cyl("louver", *q(pu, v, 0)[:2], 0.32, zr + h, zr + h + 0.12, seg=12)
    c = [q(-hw - 2.5, hd - 1.0, zr), q(-hw - 0.5, hd - 1.0, zr), q(-hw - 0.5, hd + 2.0, zr), q(-hw - 2.5, hd + 2.0, zr)]
    B.hexa(W, c + [(p[0], p[1], zr + 2.8) for p in c])
    B.hexa(K + "stone", [(p[0] - 0.0, p[1], zr + 2.8) for p in c] + [(p[0], p[1], zr + 2.95) for p in c])
