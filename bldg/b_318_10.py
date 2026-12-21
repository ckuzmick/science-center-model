"""318-10: three-storey Georgian Revival brick hall at the north edge of Harvard Yard (between the Science Center
plaza and the Yard). Harvard brick in Flemish-bond colour on a granite water table, limestone belt courses and
quoins, recessed 12-over-12 sash with white frames, limestone sills and splayed keystone lintels, white wooden
modillion cornice, slate hipped roof with shed dormers and brick chimneys, pedimented entrance on the long side."""
from sc_lib import *
import math, random
import sc_site

K = "b318_10_"
FG, FH = 4.0, 3.7


def materials(M):
    M[K + "brick"] = M.get("c_brick1") or mat_paint(K + "brick", (0.34, 0.12, 0.08), rough=0.85)
    M[K + "lime"] = M.get("c_lime") or mat_concrete(K + "lime", (0.62, 0.58, 0.50), rough=0.8)
    M[K + "sash"] = mat_paint(K + "sash", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.86, 0.85, 0.80), rough=0.4)
    M[K + "cornice"] = mat_paint(K + "cornice", (0.84, 0.83, 0.78), rough=0.5, dirt=0.25)
    M[K + "modillion"] = mat_paint(K + "modillion", (0.84, 0.83, 0.78), rough=0.5, dirt=0.25)
    M[K + "door"] = mat_paint(K + "door", (0.05, 0.07, 0.05), rough=0.35)
    M[K + "brass"] = mat_paint(K + "brass", (0.75, 0.55, 0.25), rough=0.3, metallic=1.0)


def _window(B, F, a, b, zb, zt, W, top):
    d = 0.26; S = K + "sash"; Mu = K + "muntin"
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.075
    B.fbox(S, F, a, b, -d, -d + 0.08, zb, zb + t); B.fbox(S, F, a, b, -d, -d + 0.08, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, -d + 0.08, zb, zt); B.fbox(S, F, b - t, b, -d, -d + 0.08, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, -d, -d + 0.1, zm - 0.045, zm + 0.045)
    for k in (1, 2, 3):                                              # 4 lights wide
        s = a + (b - a) * k / 4
        B.fbox(Mu, F, s - 0.016, s + 0.016, -d, -d + 0.05, zb, zt)
    for z0, z1 in ((zb, zm), (zm, zt)):                              # 3 lights high per sash
        for k in (1, 2):
            z = z0 + (z1 - z0) * k / 3
            B.fbox(Mu, F, a, b, -d, -d + 0.05, z - 0.016, z + 0.016)
    L = K + "lime"
    B.fbox(L, F, a - 0.1, b + 0.1, -0.02, 0.09, zb - 0.13, zb)       # sill
    # splayed flat-arch lintel with keystone
    B.poly(L, [F.p(a - 0.18, 0.03, zt + 0.36), F.p(a, 0.03, zt), F.p(b, 0.03, zt), F.p(b + 0.18, 0.03, zt + 0.36)])
    B.poly(L, [F.p(a - 0.18, 0.0, zt + 0.36), F.p(a - 0.18, 0.03, zt + 0.36), F.p(b + 0.18, 0.03, zt + 0.36), F.p(b + 0.18, 0.0, zt + 0.36)])
    c = (a + b) / 2
    B.fbox(L, F, c - 0.12, c + 0.12, 0.0, 0.07, zt - 0.04, zt + 0.42)


def _door(B, F, c, W):
    dw, dh = 1.6, 2.7; a, b = c - dw / 2, c + dw / 2; z0 = 0.45
    B.fbox(K + "door", F, a, c - 0.01, -0.34, -0.28, z0, z0 + dh)
    B.fbox(K + "door", F, c + 0.01, b, -0.34, -0.28, z0, z0 + dh)
    for j in range(3):
        zz = z0 + 0.2 + j * 0.85
        for s0 in (a + 0.12, c + 0.12):
            B.fbox(K + "muntin", F, s0, s0 + dw / 2 - 0.25, -0.28, -0.26, zz, zz + 0.65)
    zf = z0 + dh
    B.fbox(K + "sash", F, a, b, -0.33, -0.26, zf, zf + 0.08)
    B.fbox("c_glass", F, a, b, -0.33, -0.29, zf + 0.08, zf + 0.75)            # transom light
    for k in range(1, 5):
        s = a + dw * k / 5
        B.fbox(K + "muntin", F, s - 0.015, s + 0.015, -0.3, -0.27, zf + 0.08, zf + 0.75)
    zt = zf + 0.8
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, 0), F.p(s_, -0.34, 0), F.p(s_, -0.34, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -0.34, zt), F.p(a, -0.34, zt)])
    B.fbox("g_curb", F, a, b, -0.34, 0.0, 0.0, z0)
    # limestone pilasters, entablature and triangular pediment
    for s_ in (a - 0.55, b + 0.1):
        B.fbox(K + "lime", F, s_, s_ + 0.45, 0.0, 0.2, z0, zt)
        B.fbox(K + "lime", F, s_ - 0.05, s_ + 0.5, 0.0, 0.26, z0, z0 + 0.4)
        B.fbox(K + "lime", F, s_ - 0.05, s_ + 0.5, 0.0, 0.26, zt - 0.2, zt)
    B.fbox(K + "lime", F, a - 0.65, b + 0.65, 0.0, 0.24, zt, zt + 0.45)
    B.fbox(K + "cornice", F, a - 0.8, b + 0.8, 0.0, 0.4, zt + 0.45, zt + 0.6)
    h = 0.9; x0, x1 = a - 0.8, b + 0.8; zp = zt + 0.6
    B.hexa(K + "cornice", [F.p(x0, 0, zp), F.p(x1, 0, zp), F.p(x1, 0.4, zp), F.p(x0, 0.4, zp),
                           F.p(c - 0.01, 0, zp + h), F.p(c + 0.01, 0, zp + h), F.p(c + 0.01, 0.4, zp + h), F.p(c - 0.01, 0.4, zp + h)])
    for k in range(4):
        B.fbox("g_curb", F, a - 0.9 - 0.2 * k, b + 0.9 + 0.2 * k, 0.0, 0.45 + 0.38 * (3 - k), 0.12 * k - 0.0, 0.12 * (k + 1) - 0.08 + 0.08 * (k == 3))
    B.fbox(K + "brass", F, c + 0.1, c + 0.14, -0.28, -0.22, 1.45, 1.6)
    B.fbox(K + "brass", F, c - 0.14, c - 0.1, -0.28, -0.22, 1.45, 1.6)
    for s_ in (a - 1.3, b + 1.3):                                     # lanterns
        B.cyl(K + "door", F.p(s_, 0.3, 0)[0], F.p(s_, 0.3, 0)[1], 0.12, 2.6, 3.1, seg=8)
        B.cyl("c_glass", F.p(s_, 0.3, 0)[0], F.p(s_, 0.3, 0)[1], 0.1, 2.7, 3.0, seg=8)


def _wall(B, F, L, He, W, door):
    rows = []
    for k in range(3):
        z = 0 if k == 0 else FG + (k - 1) * FH
        zb = z + (1.0 if k == 0 else 0.8); zt = zb + (2.2 if k == 0 else 2.0)
        rows.append((zb, zt))
    bay = 2.8; ww = 1.1
    n = int((L - 1.2) // bay)
    if L < 2.6 or n < 1:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        n = 0
    margin = (L - n * bay) / 2
    dbay = n // 2 if (door and n >= 3) else None
    if n:
        dc = margin + dbay * bay + bay / 2 if dbay is not None else None
        dh = 0.45 + 2.7 + 0.8
        cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2, i) for i in range(n)]
        zs = [0.0]
        for zb, zt in rows: zs += [zb, zt]
        zs.append(He)
        for j in range(0, len(zs) - 1, 2):
            z0, z1 = zs[j], zs[j + 1]
            if dc is not None and z0 < dh:
                zc = min(z1, dh)
                B.poly(W, [F.p(0, 0, z0), F.p(dc - 0.8, 0, z0), F.p(dc - 0.8, 0, zc), F.p(0, 0, zc)])
                B.poly(W, [F.p(dc + 0.8, 0, z0), F.p(L, 0, z0), F.p(L, 0, zc), F.p(dc + 0.8, 0, zc)])
                if z1 > zc: B.poly(W, [F.p(0, 0, zc), F.p(L, 0, zc), F.p(L, 0, z1), F.p(0, 0, z1)])
            else:
                B.poly(W, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])
        for ri, (zb, zt) in enumerate(rows):
            cur = 0.0
            for a, b, i in cols:
                if ri == 0 and i == dbay:
                    B.poly(W, [F.p(cur, 0, zb), F.p(dc - 0.8, 0, zb), F.p(dc - 0.8, 0, zt), F.p(cur, 0, zt)])
                    cur = dc + 0.8; continue
                if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                _window(B, F, a, b, zb, zt, W, ri == 2); cur = b
            if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
        if dc is not None:
            _door(B, F, dc, W)
    # granite water table, limestone belt courses
    B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.09, 0.0, 0.8)
    B.fbox(K + "lime", F, -0.05, L + 0.05, 0.0, 0.12, 0.8, 0.92)
    for zz in (FG, FG + FH):
        B.fbox(K + "lime", F, -0.03, L + 0.03, 0.0, 0.07, zz - 0.12, zz + 0.12)
    # cornice: frieze, bed moulding, modillions, corona, cyma
    if L > 0.4:
        B.fbox(K + "cornice", F, -0.02, L + 0.02, 0.0, 0.06, He - 0.75, He - 0.4)
        B.fbox(K + "cornice", F, -0.06, L + 0.06, 0.0, 0.14, He - 0.4, He - 0.3)
        m = int(L / 0.55)
        for i in range(m):
            s = (i + 0.5) * L / m
            B.fbox(K + "modillion", F, s - 0.07, s + 0.07, 0.14, 0.42, He - 0.3, He - 0.18)
        B.fbox(K + "cornice", F, -0.12, L + 0.12, 0.0, 0.5, He - 0.18, He - 0.04)
        B.fbox(K + "cornice", F, -0.14, L + 0.14, 0.0, 0.56, He - 0.04, He + 0.1)


def _quoins(B, P, He):
    n = len(P)
    for i in range(n):
        A, Bp = P[i - 1], P[i]; C = P[(i + 1) % n]
        cr = (Bp[0] - A[0]) * (C[1] - Bp[1]) - (Bp[1] - A[1]) * (C[0] - Bp[0])
        if cr <= 0.2: continue                                        # convex (outside) corners only
        F1, L1 = Frame.between(A, Bp); F2, L2 = Frame.between(Bp, C)
        if L1 < 1.5 or L2 < 1.5: continue
        z = 0.92; k = 0
        while z + 0.32 < He - 0.8:
            w1 = 0.65 if k % 2 == 0 else 0.4; w2 = 0.4 if k % 2 == 0 else 0.65
            B.fbox(K + "lime", F1, L1 - w1, L1, 0.0, 0.04, z, z + 0.3)
            B.fbox(K + "lime", F2, 0.0, w2, 0.0, 0.04, z, z + 0.3)
            z += 0.34; k += 1


def _roof(B, P, z, rise, pitch):
    """Truncated slate hip (walk-top deck with a railing), built with a correctly oriented inset."""
    import bmesh
    per = sum(math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) for i in range(len(P)))
    t = min(0.85 * abs(sc_site.area(P)) / per, rise / math.tan(math.radians(pitch)))
    bm = bmesh.new(); f = bm.faces.new([bm.verts.new((p[0], p[1], z)) for p in P]); f.normal_update()
    if f.normal.z < 0: bmesh.ops.reverse_faces(bm, faces=[f]); f.normal_update()
    bmesh.ops.inset_individual(bm, faces=[f], thickness=t, depth=t * math.tan(math.radians(pitch)), use_even_offset=True)
    for face in bm.faces:
        vs = [tuple(v.co) for v in face.verts]
        top = all(abs(v[2] - vs[0][2]) < 1e-3 for v in vs) and vs[0][2] > z + 0.1
        B.poly(K + "lime" if top else "c_slate", vs)
        if top:                                                       # deck railing
            for k in range(len(vs)):
                a, b = vs[k], vs[(k + 1) % len(vs)]
                B.beam(K + "cornice", (a[0], a[1], a[2] + 0.9), (b[0], b[1], b[2] + 0.9), w=0.08, h=0.08)
                L = math.hypot(b[0] - a[0], b[1] - a[1]); m = max(1, int(L / 0.3))
                for j in range(m):
                    q = (a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m)
                    B.box(K + "muntin", q[0] - 0.025, q[0] + 0.025, q[1] - 0.025, q[1] + 0.025, a[2], a[2] + 0.86)
    bm.free(); return t


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "brick"
    rnd = random.Random("318-10")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    door = max(range(n), key=lambda i: lens[i])
    B.poly(W, [(p[0], p[1], 0.0) for p in P][::-1])
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W, i == door)
    _quoins(B, P, He)
    rise = max(1.5, Ht - He)
    B.prism(K + "cornice", P, He + 0.1, He + 0.12, top=False)
    pitch = 38.0
    t = _roof(B, P, He + 0.12, rise, pitch)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 9 and t > 2.2: sc_site.dormers(B, F, L, He + 0.1, t, W, "brick", rnd, pitch)
    # chimneys near wing ends (inside the footprint)
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    far = sorted(P, key=lambda p: -math.hypot(p[0] - cx, p[1] - cy))
    used = []
    for p in far:
        x, y = p[0] + (cx - p[0]) * 0.22, p[1] + (cy - p[1]) * 0.22
        if not sc_site._pip(x, y, P) or any(math.hypot(x - u[0], y - u[1]) < 8 for u in used): continue
        sc_site.chimney(B, x, y, He, Ht + 1.0, W, math.radians(29)); used.append((x, y))
        if len(used) >= 3: break
