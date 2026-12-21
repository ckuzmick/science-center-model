"""266-14: Harvard Law School, Austin Hall (H.H. Richardson, 1883) - Richardsonian Romanesque.
Rock-faced Longmeadow brownstone walls with buff Ohio sandstone banding and voussoirs, round-arched windows
with deep reveals, stone mullions and sash, a projecting triple-arched entrance porch on the south front,
a steep red-brown slate roof with gabled dormers, a ridge cresting and stone chimneys."""
from sc_lib import *
import math, random
import sc_site

K = "b266_14_"
FG, FH = 4.6, 4.2


def materials(M):
    M[K + "stone"] = mat_concrete(K + "stone", (0.30, 0.15, 0.10), rough=0.9, stain=0.45, speck=0.2, joint_u=0.9, joint_v=0.42)
    M[K + "buff"] = mat_concrete(K + "buff", (0.62, 0.52, 0.38), rough=0.85, stain=0.4, speck=0.15)
    M[K + "sash"] = mat_paint(K + "sash", (0.10, 0.12, 0.08), rough=0.4)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.10, 0.12, 0.08), rough=0.4)
    M[K + "door"] = mat_paint(K + "door", (0.20, 0.10, 0.05), rough=0.45)
    M[K + "crest"] = mat_paint(K + "crest", (0.05, 0.05, 0.05), rough=0.5, metallic=0.6)


def _arch_pts(F, a, b, zs, d, n=10):
    c = (a + b) / 2; r = (b - a) / 2
    return [F.p(c - r * math.cos(math.pi * i / n), d, zs + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def _window(B, F, a, b, zb, zs, W, arch=True):
    """Window opening from zb to spring zs (+ semicircular head if arch). Wall poly for the opening area is
    provided by caller as rectangle up to zs+r; we draw spandrels, reveals, glass, sash, voussoirs."""
    d = 0.38; S = K + "sash"; Mu = K + "muntin"; BF = K + "buff"
    r = (b - a) / 2; c = (a + b) / 2; n = 10
    top = zs + r if arch else zs
    if arch:
        A0 = _arch_pts(F, a, b, zs, 0)
        A1 = _arch_pts(F, a, b, zs, -d)
        left = [F.p(a, 0, top)] + A0[: n // 2 + 1]
        B.poly(W, left)
        B.poly(W, A0[n // 2:] + [F.p(b, 0, top)])
        for i in range(n):                                              # arch soffit
            B.poly(W, [A0[i + 1], A0[i], A1[i], A1[i + 1]])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb)] + A1[::-1])
        # voussoirs, alternating buff/brown
        R0, R1 = r, r + 0.45
        for i in range(n):
            t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
            m = BF if i % 2 == 0 else K + "stone"
            def q(rr, t, dd): return F.p(c - rr * math.cos(t), dd, zs + rr * math.sin(t))
            B.hexa(m, [q(R0, t0, 0), q(R1, t0, 0), q(R1, t1, 0), q(R0, t1, 0),
                       q(R0, t0, 0.07), q(R1, t0, 0.07), q(R1, t1, 0.07), q(R0, t1, 0.07)])
        B.fbox(S, F, a, b, -d, -d + 0.1, zs - 0.06, zs + 0.06)           # transom bar at spring
        B.fbox(Mu, F, c - 0.03, c + 0.03, -d, -d + 0.06, zs, top - 0.02)
    else:
        B.poly(W, [F.p(a, 0, top), F.p(b, 0, top), F.p(b, -d, top), F.p(a, -d, top)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, top), F.p(a, -d, top)])
        B.fbox(BF, F, a - 0.15, b + 0.15, 0.0, 0.08, top, top + 0.4)
    for s_ in (a, b):                                                   # reveals
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zs), F.p(s_, 0, zs)])
    B.poly(BF, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    t = 0.07
    B.fbox(S, F, a, b, -d, -d + 0.08, zb, zb + t)
    B.fbox(S, F, a, a + t, -d, -d + 0.08, zb, zs); B.fbox(S, F, b - t, b, -d, -d + 0.08, zb, zs)
    B.fbox(BF, F, c - 0.08, c + 0.08, -d, -d + 0.16, zb, zs)              # stone mullion
    zm = (zb + zs) / 2
    B.fbox(S, F, a, b, -d, -d + 0.1, zm - 0.04, zm + 0.04)
    for z0, z1 in ((zb, zm), (zm, zs)):
        z = (z0 + z1) / 2
        B.fbox(Mu, F, a, b, -d, -d + 0.05, z - 0.015, z + 0.015)
    B.fbox(BF, F, a - 0.15, b + 0.15, -0.02, 0.12, zb - 0.18, zb)           # sill
    return top


def _wall(B, F, L, He, W):
    bay, ww = 3.4, 1.6
    n = int((L - 1.4) // bay)
    rows = [(1.3, 3.2, True), (FG + 0.9, FG + 2.7, True), (FG + FH + 0.8, FG + FH + 2.2, False)]
    rows = [rw for rw in rows if rw[1] + (ww / 2 if rw[2] else 0.45) < He - 0.6]
    if n < 1 or L < 3:
        B.poly(W, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)]); return
    margin = (L - n * bay) / 2
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2) for i in range(n)]
    zs_ = [0.0]
    for zb, zsp, ar in rows: zs_ += [zb, zsp + (ww / 2 if ar else 0.0)]
    zs_.append(He)
    for j in range(0, len(zs_) - 1, 2):
        B.poly(W, [F.p(0, 0, zs_[j]), F.p(L, 0, zs_[j]), F.p(L, 0, zs_[j + 1]), F.p(0, 0, zs_[j + 1])])
    for zb, zsp, ar in rows:
        top = zsp + (ww / 2 if ar else 0.0)
        cur = 0.0
        for a, b in cols:
            B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, top), F.p(cur, 0, top)])
            _window(B, F, a, b, zb, zsp, W, ar); cur = b
        B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, top), F.p(cur, 0, top)])
    BF = K + "buff"
    B.fbox("g_curb", F, -0.06, L + 0.06, 0.0, 0.14, 0.0, 0.9)              # rock-faced granite base
    B.fbox(BF, F, -0.05, L + 0.05, 0.0, 0.16, 0.9, 1.05)
    for zz in (FG, FG + FH):
        B.fbox(BF, F, -0.04, L + 0.04, 0.0, 0.1, zz - 0.2, zz + 0.12)
    # checkered frieze band under the eave (Richardson polychrome)
    m = max(1, int(L / 0.6))
    for i in range(m):
        s0 = i * L / m
        B.fbox(BF if i % 2 == 0 else K + "stone", F, s0, s0 + L / m, 0.0, 0.05, He - 1.0, He - 0.7)
        B.fbox(BF if i % 2 == 1 else K + "stone", F, s0, s0 + L / m, 0.0, 0.05, He - 0.7, He - 0.4)
    B.fbox(BF, F, -0.1, L + 0.1, 0.0, 0.3, He - 0.4, He - 0.15)
    B.fbox(BF, F, -0.2, L + 0.2, 0.0, 0.5, He - 0.15, He + 0.05)


def _porch(B, F, L, W):
    """Projecting entrance with three round arches (Austin Hall's famous triple-arch porch)."""
    BF = K + "buff"; S = K + "stone"
    c = L / 2; w = min(L - 1.0, 12.0); a0 = c - w / 2; dep = 3.2; h = 6.2
    pier = 0.9; span = (w - 4 * pier) / 3; zs = 2.6
    for k in range(4):
        s0 = a0 + k * (pier + span)
        B.fbox(S, F, s0, s0 + pier, 0.0, dep, 0.6, zs)
        B.fbox(BF, F, s0 - 0.08, s0 + pier + 0.08, 0.0, dep + 0.08, zs - 0.3, zs)    # capitals
        B.fbox("g_curb", F, s0 - 0.08, s0 + pier + 0.08, 0.0, dep + 0.08, 0.6, 1.0)
        B.cyl(BF, *F.p(s0 + pier / 2, dep + 0.15, 0)[:2], 0.18, 1.0, zs - 0.3, seg=12)   # engaged colonnette
    for k in range(3):
        a = a0 + pier + k * (pier + span); b = a + span; r = span / 2; cc = (a + b) / 2; n = 12
        for i in range(n):
            t0, t1 = math.pi * i / n, math.pi * (i + 1) / n
            def q(rr, t, dd): return F.p(cc - rr * math.cos(t), dd, zs + rr * math.sin(t))
            m = BF if i % 2 == 0 else S
            B.hexa(m, [q(r, t0, dep), q(r + 0.55, t0, dep), q(r + 0.55, t1, dep), q(r, t1, dep),
                       q(r, t0, dep + 0.12), q(r + 0.55, t0, dep + 0.12), q(r + 0.55, t1, dep + 0.12), q(r, t1, dep + 0.12)])
            B.poly(S, [q(r, t0, dep), q(r, t1, dep), q(r, t1, 0.0), q(r, t0, 0.0)])
            # spandrel fill above the arch, to h
            p0 = q(r + 0.55, t0, dep + 0.01); p1 = q(r + 0.55, t1, dep + 0.01)
            B.poly(S, [p0, p1, (p1[0], p1[1], h), (p0[0], p0[1], h)][::-1])
    # spandrel strip over piers
    for k in range(4):
        s0 = a0 + k * (pier + span)
        B.fbox(S, F, s0 - 0.1, s0 + pier + 0.1, dep - 0.02, dep + 0.01, zs, h)
    B.fbox(S, F, a0, a0 + w, 0.0, dep, zs + span / 2 + 0.6, h)
    B.fbox(BF, F, a0 - 0.2, a0 + w + 0.2, 0.0, dep + 0.25, h, h + 0.35)
    # porch gable roof
    zr = h + 0.35; rp = 2.2
    B.poly("c_slate", [F.p(a0 - 0.3, dep + 0.4, zr), F.p(a0 + w + 0.3, dep + 0.4, zr), F.p(a0 + w + 0.3, 0.0, zr + rp), F.p(a0 - 0.3, 0.0, zr + rp)])
    B.poly(S, [F.p(a0 - 0.3, dep + 0.4, zr), F.p(a0 - 0.3, 0.0, zr + rp), F.p(a0 - 0.3, 0.0, zr)])
    B.poly(S, [F.p(a0 + w + 0.3, dep + 0.4, zr), F.p(a0 + w + 0.3, 0.0, zr), F.p(a0 + w + 0.3, 0.0, zr + rp)])
    B.fbox("g_curb", F, a0 - 0.3, a0 + w + 0.3, 0.0, dep + 0.4, 0.0, 0.6)       # porch floor
    for k in range(3):
        B.fbox("g_curb", F, a0 + 0.5, a0 + w - 0.5, dep + 0.4, dep + 0.4 + 0.35 * (3 - k), 0.2 * k, 0.2 * (k + 1))
    # recessed doors behind the arches
    for k in range(3):
        a = a0 + pier + k * (pier + span) + 0.3; b = a + span - 0.6
        B.fbox(K + "door", F, a, b, -0.05, 0.04, 0.6, zs + 0.4)
        B.fbox("c_glass", F, a + 0.1, b - 0.1, 0.04, 0.06, zs - 0.4, zs + 0.3)
        B.fbox(K + "muntin", F, (a + b) / 2 - 0.03, (a + b) / 2 + 0.03, 0.04, 0.08, 0.6, zs + 0.4)


def _hip(B, P, z, rise, pitch):
    import bmesh
    per = sum(math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) for i in range(len(P)))
    t = min(0.92 * abs(sc_site.area(P)) / per, rise / math.tan(math.radians(pitch)))
    if t < 0.4: return 0.0
    for sgn in (1, -1):
        bm = bmesh.new(); vs = [bm.verts.new((p[0], p[1], z)) for p in P]
        f = bm.faces.new(vs)
        bmesh.ops.inset_region(bm, faces=[f], thickness=t, depth=sgn * t * math.tan(math.radians(pitch)), use_even_offset=True)
        if max(v.co.z for v in bm.verts) > z + 0.5:
            for face in bm.faces:
                pts = [tuple(v.co) for v in face.verts]
                B.poly("c_slate", pts)
            bm.free(); return t
        bm.free()
    return 0.0


def _gable(B, P, z, rise, W):
    """Steep N-S gable roof over the main block, stone gable ends with buff coping."""
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    x0, x1 = min(xs) - 0.35, max(xs) + 0.35
    yb = sorted(ys); y0 = max(p[1] for p in P if p[1] < min(ys) + 4.5 and abs(p[0] - (min(xs) + max(xs)) / 2) > 8) if False else min(p[1] for p in P if p[0] < min(xs) + 1.0)
    y1 = max(ys)
    xc = (x0 + x1) / 2; zr = z + rise
    B.poly("c_slate", [(x1, y0 - 0.3, z), (x1, y1 + 0.3, z), (xc, y1 + 0.3, zr), (xc, y0 - 0.3, zr)])
    B.poly("c_slate", [(x0, y1 + 0.3, z), (x0, y0 - 0.3, z), (xc, y0 - 0.3, zr), (xc, y1 + 0.3, zr)])
    B.poly("c_slate", [(x0, y0 - 0.3, z - 0.15), (x1, y0 - 0.3, z - 0.15), (x1, y1 + 0.3, z - 0.15), (x0, y1 + 0.3, z - 0.15)][::-1])
    for y, sg in ((y0, -1), (y1, 1)):
        xa, xb = x0 + 0.35, x1 - 0.35
        pts = [(xa, y, z), (xb, y, z), (xc, y, zr - 0.3)]
        B.poly(W, pts if sg < 0 else pts[::-1])
        # coping along rakes
        for (xe, sgn) in ((xa, 1), (xb, -1)):
            B.hexa(K + "buff", [(xe - 0.1 * sgn, y - 0.45, z), (xe - 0.1 * sgn, y + 0.45, z), (xc, y + 0.45, zr), (xc, y - 0.45, zr),
                                (xe - 0.1 * sgn, y - 0.45, z + 0.35), (xe - 0.1 * sgn, y + 0.45, z + 0.35), (xc, y + 0.45, zr + 0.35), (xc, y - 0.45, zr + 0.35)])
        # gable window: triple round-arched lancets in buff stone
        F = Frame(xb, y, -1, 0) if sg > 0 else Frame(xa, y, 1, 0)
        L = xb - xa
        for k in (-1, 0, 1):
            c = L / 2 + k * 1.5; h = 2.6 if k == 0 else 2.0
            B.fbox("c_glass", F, c - 0.5, c + 0.5, 0.0, 0.04, z + 1.2, z + 1.2 + h)
            B.fbox(K + "buff", F, c - 0.65, c + 0.65, 0.0, 0.08, z + 1.2 + h, z + 1.5 + h)
            B.fbox(K + "buff", F, c - 0.65, c + 0.65, 0.0, 0.1, z + 1.05, z + 1.2)
    # gabled dormers on the long slopes
    tn = rise / ((x1 - x0) / 2)
    for x_e, sg in ((x0, -1), (x1, 1)):
        ny = int((y1 - y0) / 6.5)
        for i in range(ny):
            yc = y0 + (y1 - y0) * (i + 0.5) / ny; w = 1.6
            xf = x_e - sg * 1.2; zf = z + 1.2 * tn; zt = zf + 2.0
            xi = x_e - sg * ((zt + 1.0 - z) / tn)
            for yy in (yc - w / 2, yc + w / 2):
                B.poly(W, [(xf, yy, zf), (xi, yy, zf), (xi, yy, zt), (xf, yy, zt)])
            B.poly(W, [(xf, yc - w / 2, zf), (xf, yc + w / 2, zf), (xf, yc + w / 2, zt), (xf, yc - w / 2, zt)][:: -sg])
            B.poly("c_glass", [(xf + sg * 0.03, yc - 0.5, zf + 0.3), (xf + sg * 0.03, yc + 0.5, zf + 0.3), (xf + sg * 0.03, yc + 0.5, zt - 0.2), (xf + sg * 0.03, yc - 0.5, zt - 0.2)][:: -sg])
            B.box(K + "muntin", min(xf, xf + sg * 0.06), max(xf, xf + sg * 0.06), yc - 0.03, yc + 0.03, zf + 0.3, zt - 0.2)
            for yy, d_ in ((yc - w / 2 - 0.15, -1), (yc + w / 2 + 0.15, 1)):
                B.poly("c_slate", [(xf + sg * 0.2, yy, zt), (xi, yy, zt), (xi, yc, zt + 0.9), (xf + sg * 0.2, yc, zt + 0.9)][:: (1 if d_ * sg > 0 else -1)])
            B.poly(W, [(xf, yc - w / 2, zt), (xf, yc + w / 2, zt), (xf, yc, zt + 0.85)][:: -sg])
    return 3.0


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    W = K + "stone"
    rnd = random.Random("266-14")
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    B.poly(W, [(p[0], p[1], 0.0) for p in P][::-1])
    # porch on the southernmost edge of length >= 6
    cand = [i for i in range(n) if lens[i] >= 6]
    porch = min(cand, key=lambda i: P[i][1] + P[(i + 1) % n][1]) if cand else None
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        _wall(B, F, L, He, W)
        if i == porch: _porch(B, F, L, W)
    pitch = 52.0
    B.prism(K + "buff", P, He + 0.0, He + 0.04, top=True)
    t = _gable(B, P, He + 0.05, min(11.0, Ht - He), W)
    if t <= 0:
        B.prism("c_slate", P, He, He + 0.3)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
    # ridge cresting + chimneys
    rz = He + 0.05 + min(11.0, Ht - He)
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    used = []
    far = sorted(P, key=lambda p: -math.hypot(p[0] - cx, p[1] - cy))
    for p in far:
        x, y = p[0] + (cx - p[0]) * 0.3, p[1] + (cy - p[1]) * 0.3
        if not sc_site._pip(x, y, P) or any(math.hypot(x - u[0], y - u[1]) < 10 for u in used): continue
        sc_site.chimney(B, x, y, He, min(Ht, rz) + 0.5, W, math.radians(15.5)); used.append((x, y))
        if len(used) >= 2: break
    # finial / cresting along roof centreline (N-S main axis)
    ys = [p[1] for p in P]
    y0, y1 = min(p[1] for p in P if p[0] < min(p[0] for p in P) + 1.0), max(ys)
    cx = (min(p[0] for p in P) + max(p[0] for p in P)) / 2
    if y1 > y0:
        k = int((y1 - y0) / 0.5)
        B.box(K + "crest", cx - 0.03, cx + 0.03, y0, y1, rz, rz + 0.08)
        for i in range(k + 1):
            y = y0 + (y1 - y0) * i / max(1, k)
            B.box(K + "crest", cx - 0.02, cx + 0.02, y - 0.02, y + 0.02, rz, rz + 0.55)
        for y in (y0, y1):
            B.cyl(K + "crest", cx, y, 0.05, rz, rz + 1.4, seg=8)
