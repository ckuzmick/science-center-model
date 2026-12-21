"""355-11: Loeb Drama Center (64 Brattle St, Hugh Stubbins 1960) - modernist theatre block.
Dark brick body with white precast concrete floor bands and coping, glazed ground-floor lobby with
aluminium curtain wall, the signature white concrete vertical-fin screen across the Brattle St front,
slot windows on the side/back walls, flat membrane roof with parapet, tall brick fly tower over the stage,
rooftop mechanicals, loading door."""
from sc_lib import *
import sc_site

PFX = "b355_11_"
BR = "c_brick2"
CON = "c_modern"


def materials(M):
    M[PFX + "alu"] = mat_paint(PFX + "alu", (0.30, 0.31, 0.31), rough=0.35, metallic=0.9, dirt=0.1)
    M[PFX + "fin"] = mat_paint(PFX + "fin", (0.66, 0.65, 0.61), rough=0.6, dirt=0.25)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.06, 0.055, 0.05))
    M[PFX + "lobby"] = mat_flat(PFX + "lobby", (0.55, 0.45, 0.32), 0.7, emission=0.6)
    M[PFX + "roof"] = mat_membrane(PFX + "roof", (0.45, 0.45, 0.44))
    M[PFX + "mech"] = mat_paint(PFX + "mech", (0.50, 0.51, 0.50), rough=0.5, metallic=0.4)
    M[PFX + "door"] = mat_paint(PFX + "door", (0.08, 0.09, 0.10), rough=0.4, metallic=0.3)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _wq(B, m, F, s0, s1, z0, z1, d=0.0):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3:
        B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def _opening(B, F, a, b, zb, zt, d=0.25, mull=None, glass="c_glass", back=PFX + "interior"):
    """Recessed opening with reveals, aluminium frame and optional mullions/transom."""
    for s_ in (a, b):
        B.poly(BR, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(CON, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(CON, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    _wq(B, glass, F, a, b, zb, zt, -d)
    B.fbox(back, F, a, b, -d - 0.7, -d - 0.65, zb, zt)
    fm = PFX + "alu"; t = 0.06
    B.fbox(fm, F, a, b, -d, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d, -d + 0.06, zb, zt)
    if mull:
        n = max(1, int(round((b - a) / mull)))
        for k in range(1, n):
            s = a + k * (b - a) / n
            B.fbox(fm, F, s - 0.035, s + 0.035, -d, -d + 0.09, zb, zt)
    B.fbox(CON, F, a - 0.05, b + 0.05, -0.02, 0.06, zb - 0.1, zb)          # precast sill


def _wall(B, F, L, cols, zb, zt, z0, z1, **kw):
    _wq(B, BR, F, 0, L, z0, zb); _wq(B, BR, F, 0, L, zt, z1)
    cur = 0.0
    for a, b in cols:
        _wq(B, BR, F, cur, a, zb, zt); _opening(B, F, a, b, zb, zt, **kw); cur = b
    _wq(B, BR, F, cur, L, zb, zt)


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify(r["p"], tol=0.5))
    n = len(P)
    edges = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.05: edges.append((F, L))
    front = max(edges, key=lambda e: e[1])
    zg = 4.4                                    # lobby storey
    levels = [zg]
    while levels[-1] + 4.2 < He - 1.5: levels.append(levels[-1] + 4.2)
    levels.append(He)
    for (F, L) in edges:
        isf = F is front[0]
        # ---------------- ground storey
        if isf or L > 14:
            m = 0.8; cols = [(m, L - m)] if L > 2 else []
            _wall(B, F, L, cols, 0.15, zg - 0.6, 0.0, zg, d=0.9 if isf else 0.3, mull=1.6,
                  back=PFX + ("lobby" if isf else "interior"))
            if isf:
                B.fbox(PFX + "alu", F, m, L - m, -0.9, -0.82, 2.7, 2.78)   # transom
                c = L / 2
                for sg in (-1, 1):
                    B.fbox(PFX + "alu", F, c + sg * 0.05, c + sg * 1.0, -0.88, -0.84, 0.15, 2.6)
                    B.fbox(PFX + "alu", F, c + sg * 0.75, c + sg * 0.8, -0.84, -0.78, 0.9, 1.5)   # door pulls
                B.fbox(CON, F, -0.1, L + 0.1, -0.9, 0.9, zg - 0.6, zg - 0.3)              # canopy slab
        elif L > 5:
            nb = int(L / 4.0); sp = L / nb
            cols = [(k * sp + sp / 2 - 0.6, k * sp + sp / 2 + 0.6) for k in range(nb)]
            _wall(B, F, L, cols, 0.9, 2.9, 0.0, zg)
        else:
            _wq(B, BR, F, 0, L, 0, zg)
        B.fbox("g_curb", F, -0.02, L + 0.02, 0.0, 0.06, 0.0, 0.35)
        # ---------------- upper storeys
        for j in range(len(levels) - 1):
            z0, z1 = levels[j], levels[j + 1]
            if isf:
                _wall(B, F, L, [(0.6, L - 0.6)] if L > 2 else [], z0 + 0.5, z1 - 0.3, z0, z1, d=0.3, mull=1.2)
            elif L > 8:
                nb = int(L / 3.6); sp = L / nb
                cols = [(k * sp + sp / 2 - 0.45, k * sp + sp / 2 + 0.45) for k in range(nb)]
                _wall(B, F, L, cols, z0 + 0.7, z1 - 0.6, z0, z1, mull=None)
            else:
                _wq(B, BR, F, 0, L, z0, z1)
            B.fbox(CON, F, -0.03, L + 0.03, 0.0, 0.12, z0 - 0.3, z0 + 0.12)        # floor band
        # coping / parapet
        _wq(B, BR, F, 0, L, He, He + 1.0)
        _wq(B, BR, F, L, 0, He, He + 1.0, -0.3)
        B.fbox(CON, F, -0.04, L + 0.04, -0.34, 0.12, He + 1.0, He + 1.25)
        B.fbox(CON, F, -0.04, L + 0.04, 0.0, 0.14, He - 0.5, He)
        # ---------------- front fin screen (white precast)
        if isf:
            nf = int((L - 0.6) / 0.75)
            for k in range(nf + 1):
                s = 0.3 + k * (L - 0.6) / nf
                B.fbox(PFX + "fin", F, s - 0.07, s + 0.07, 0.9, 1.6, zg, He - 0.5)
            for z in (zg - 0.3, He - 0.5):
                B.fbox(PFX + "fin", F, 0.0, L, 0.0, 1.7, z, z + 0.3)
            for k in range(0, nf + 1, 6):
                s = 0.3 + k * (L - 0.6) / nf
                B.fbox(PFX + "alu", F, s - 0.03, s + 0.03, 0.12, 0.9, (zg + He) / 2 - 0.03, (zg + He) / 2 + 0.03)
            for k in range(3):                                                         # entrance steps
                B.fbox("g_curb", F, L / 2 - 6, L / 2 + 6, 0.0, 1.2 + 0.4 * (2 - k), 0.05 * k, 0.05 * (k + 1))
    sc_site.cap(B, PFX + "roof", P, [], He + 0.1)
    sc_site.cap(B, PFX + "interior", P[::-1], [], 0.03)
    # ---------------- fly tower over the stage (oriented to front)
    Ff = front[0]
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    tx, ty = Ff.t; nx, ny = Ff.n
    def pt(s, d): return (cx + tx * s + nx * d, cy + ty * s + ny * d)
    W, D = 13.0, 9.0
    T = [pt(-W, -D - 3), pt(W, -D - 3), pt(W, D - 3), pt(-W, D - 3)]
    T = _ccw(T)
    for i in range(4):
        F, L = Frame.between(T[i], T[(i + 1) % 4])
        _wq(B, BR, F, 0, L, He, Ht - 0.35)
        for z in (He + 3.0, Ht - 2.5):
            B.fbox(CON, F, -0.03, L + 0.03, 0.0, 0.12, z - 0.2, z + 0.15)
        B.fbox(CON, F, -0.05, L + 0.05, -0.2, 0.14, Ht - 0.35, Ht)
        for k in range(2):                                                              # louvred vents
            s = L * (0.3 + 0.4 * k)
            _opening(B, F, s - 0.8, s + 0.8, Ht - 2.1, Ht - 0.9, glass=PFX + "mech", d=0.2)
            for q in range(5):
                zq = Ht - 2.0 + q * 0.22
                B.fbox(PFX + "alu", F, s - 0.8, s + 0.8, -0.2, -0.1, zq, zq + 0.05)
    sc_site.cap(B, PFX + "roof", T, [], Ht - 0.2)
    # ---------------- rooftop mechanicals, loading door
    for (s, d, w, h, hh) in ((-W - 7, -10, 3.5, 2.5, 2.2), (W + 6, 2, 4.0, 3.0, 2.6), (W + 9, -9, 2.2, 2.2, 1.5)):
        q = _ccw([pt(s - w / 2, d - h / 2), pt(s + w / 2, d - h / 2), pt(s + w / 2, d + h / 2), pt(s - w / 2, d + h / 2)])
        if True:
            B.prism(PFX + "mech", q, He + 0.1, He + hh)
            c = pt(s, d)
            for k in range(3):
                B.cyl(PFX + "alu", c[0] + (k - 1) * 0.9 * tx, c[1] + (k - 1) * 0.9 * ty, 0.35, He + hh, He + hh + 0.25, seg=16)
    back = max(edges, key=lambda e: e[1] if e[0] is not Ff else 0)
    Fb, Lb = back
    B.fbox(PFX + "door", Fb, Lb / 2 - 2.0, Lb / 2 + 2.0, 0.02, 0.08, 0.0, 4.0) if Lb > 6 else None
