import sc_site_v1
"""366-18: Lowell House (1930, Coolidge Shepley Bulfinch & Abbott), river houses -- Neo-Georgian residential ranges
around courtyards: red brick (Harvard brick) with granite water table, limestone belt courses, quoins, stone sills/lintels,
6-over-6 sash, entrances with pedimented stone frontispieces, modillion cornice + copper gutter, steep slate hip roof
with shed dormers and tall end chimneys."""
from sc_lib import *
import sc_site, random, math

WALL = "c_brick2"
PFX = "b366_18_"


def materials(M):
    M[PFX + "cornice"] = mat_paint(PFX + "cornice", (0.86, 0.84, 0.78), rough=0.55)       # painted wood cornice
    M[PFX + "modillion"] = mat_paint(PFX + "modillion", (0.83, 0.81, 0.75), rough=0.55)
    M[PFX + "gutter"] = mat_paint(PFX + "gutter", (0.20, 0.32, 0.27), rough=0.4, metallic=0.5)
    M[PFX + "lead"] = mat_paint(PFX + "lead", (0.30, 0.31, 0.31), rough=0.6, metallic=0.3)
    M[PFX + "rail"] = mat_paint(PFX + "rail", (0.05, 0.05, 0.05), rough=0.5, metallic=0.6)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _cornice(B, F, L, He):
    c, b = PFX + "cornice", PFX + "modillion"
    B.fbox(c, F, -0.05, L + 0.05, 0.0, 0.10, He - 0.85, He - 0.40)          # frieze
    B.fbox(c, F, -0.10, L + 0.10, 0.0, 0.22, He - 0.40, He - 0.30)          # bed moulding
    B.fbox(c, F, -0.10, L + 0.10, 0.0, 0.60, He - 0.12, He + 0.10)          # corona
    B.fbox(c, F, -0.10, L + 0.10, 0.0, 0.68, He + 0.10, He + 0.22)          # cymatium
    B.fbox(PFX + "gutter", F, -0.10, L + 0.10, 0.56, 0.74, He + 0.22, He + 0.34)
    n = max(1, int(L / 0.75))
    for i in range(n + 1):
        s = 0.2 + (L - 0.4) * i / n
        B.fbox(b, F, s - 0.07, s + 0.07, 0.0, 0.55, He - 0.30, He - 0.12)


def _quoins(B, F, L, He):
    z = 0.65; k = 0
    while z < He - 1.3:
        w = 0.7 if k % 2 == 0 else 0.42
        B.fbox("c_lime", F, -0.02, w, 0.0, 0.04, z, z + 0.34)
        B.fbox("c_lime", F, L - w, L + 0.02, 0.0, 0.04, z, z + 0.34)
        z += 0.40; k += 1


def _frontispiece(B, F, c):
    B.fbox("c_lime", F, c - 1.7, c - 0.85, 0.0, 0.30, 0.45, 3.9)             # pilasters
    B.fbox("c_lime", F, c + 0.85, c + 1.7, 0.0, 0.30, 0.45, 3.9)
    B.fbox("c_lime", F, c - 1.7, c + 1.7, 0.0, 0.30, 3.6, 3.9)
    B.fbox("c_door", F, c - 0.85, c + 0.85, -0.25, -0.18, 0.45, 2.85)        # recessed panelled door pair
    B.fbox("c_trim", F, c - 0.03, c + 0.03, -0.18, -0.12, 0.45, 2.85)
    for zz in (0.9, 1.9):
        for s in (c - 0.6, c + 0.15):
            B.fbox("c_trim", F, s, s + 0.45, -0.18, -0.14, zz, zz + 0.7)
    B.fbox("c_glass", F, c - 0.85, c + 0.85, -0.24, -0.20, 2.95, 3.55)       # transom
    B.fbox("c_trim", F, c - 0.85, c + 0.85, -0.2, -0.16, 2.85, 2.95)
    B.fbox("c_lime", F, c - 0.85, c + 0.85, -0.25, 0.0, 0.45, 0.47)
    B.fbox("c_lime", F, c - 0.85, -0.0 + c - 0.83, -0.25, 0.0, 0.45, 3.6)
    B.fbox("c_lime", F, c + 0.83, c + 0.85, -0.25, 0.0, 0.45, 3.6)
    B.fbox("c_lime", F, c - 0.85, c + 0.85, -0.25, 0.0, 3.55, 3.6)
    B.fbox("c_lime", F, c - 2.0, c + 2.0, 0.0, 0.5, 3.9, 4.2)                 # entablature
    B.poly("c_lime", [F.p(c - 2.0, 0.5, 4.2), F.p(c + 2.0, 0.5, 4.2), F.p(c, 0.5, 5.1)])
    B.poly("c_lime", [F.p(c + 2.0, 0.0, 4.2), F.p(c + 2.0, 0.5, 4.2), F.p(c, 0.5, 5.1), F.p(c, 0.0, 5.1)])
    B.poly("c_lime", [F.p(c, 0.0, 5.1), F.p(c, 0.5, 5.1), F.p(c - 2.0, 0.5, 4.2), F.p(c - 2.0, 0.0, 4.2)])
    for k_ in range(3): B.fbox("g_curb", F, c - 2.0, c + 2.0, 0.0, 0.35 * (3 - k_) + 0.3, 0.15 * k_, 0.15 * (k_ + 1))
    for s in (c - 2.0, c + 2.0):                                             # iron handrails
        B.pipe(PFX + "rail", F.p(s, 1.4, 0.0), F.p(s, 1.4, 0.95), 0.025, seg=6)
        B.pipe(PFX + "rail", F.p(s, 1.4, 0.95), F.p(s, 0.2, 1.4), 0.025, seg=6)


def _offset(R, d):
    """Mitred inward offset of a CCW ring by d (miter clamped)."""
    n = len(R); out = []
    for i in range(n):
        a, b, c = R[i - 1], R[i], R[(i + 1) % n]
        t1 = Vector((b[0] - a[0], b[1] - a[1])).normalized(); t2 = Vector((c[0] - b[0], c[1] - b[1])).normalized()
        n1 = Vector((-t1.y, t1.x)); n2 = Vector((-t2.y, t2.x))                  # inward (left) normals
        bis = n1 + n2
        if bis.length < 1e-4: bis = n1
        bis.normalize(); k = d / max(0.55, bis.dot(n1))
        out.append((b[0] + bis.x * k, b[1] + bis.y * k))
    return out


def _roof(B, P, z, pitch, tmax, m="c_slate"):
    """Stepped-inset hip roof: inset 0.8 m rings, lifting each by the slope, until the plan collapses; flat lead deck on top."""
    import bmesh
    tn = math.tan(math.radians(pitch)); ring = [tuple(p) for p in P]; t = 0.0; step = 0.8
    while t + step <= tmax + 1e-6:
        new = _offset(ring, step); nr = len(ring)
        for i in range(nr):                                              # collapse edges that flipped/vanished (hip meets hip)
            j = (i + 1) % nr
            ov = (ring[j][0] - ring[i][0], ring[j][1] - ring[i][1]); nv = (new[j][0] - new[i][0], new[j][1] - new[i][1])
            if ov[0] * nv[0] + ov[1] * nv[1] <= 0.05 * (ov[0] ** 2 + ov[1] ** 2):
                mid = ((new[i][0] + new[j][0]) / 2, (new[i][1] + new[j][1]) / 2); new[i] = mid; new[j] = mid
        if sc_site.area(new) < 0.15 * abs(sc_site.area(P)) or sc_site.area(new) <= 0: break
        ok = all(math.hypot(new[i][0] - ring[i][0], new[i][1] - ring[i][1]) < step * 1.9 for i in range(len(ring)))
        if not ok: break
        z0, z1 = z + t * tn, z + (t + step) * tn
        for i in range(len(ring)):
            a, b, c, d = ring[i], ring[(i + 1) % len(ring)], new[(i + 1) % len(ring)], new[i]
            q = [(a[0], a[1], z0), (b[0], b[1], z0), (c[0], c[1], z1)] + ([] if c == d else [(d[0], d[1], z1)])
            B.poly(m, q)
        ring = [p for k, p in enumerate(new) if p != new[k - 1]] if len(set(new)) > 2 else new; t += step
    sc_site.cap(B, PFX + "lead", ring, [], z + t * tn)
    return t, ring


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    rnd = random.Random(36618)
    n = len(P)
    edges = [Frame.between(P[i], P[(i + 1) % n]) for i in range(n)]
    zc = He - 0.85
    S = sc_site.make_spec("brick", WALL, rnd, He, 2434.0, r.get("BldgID"))
    S.update(mun=(3, 2), lintel="keystone", belts=True, quoins=False, fire=False, ac=0.03)
    longest = sorted(range(n), key=lambda i: -edges[i][1])[:4]
    for i, (F, L) in enumerate(edges):
        if L < 0.05: continue
        ent = i in longest and L > 12
        sc_site_v1.facade(B, F, L, zc, S, rnd)
        B.poly(WALL, [F.p(0, 0, zc), F.p(L, 0, zc), F.p(L, 0, He), F.p(0, 0, He)])
        if L > 1.0: _cornice(B, F, L, He)
        if L > 6.0: _quoins(B, F, L, zc)
        if ent: _frontispiece(B, F, L / 2)
    rise = max(2.5, Ht - He - 0.3)
    t, top = _roof(B, P, He + 0.22, 50.0, min(7.2, rise / math.tan(math.radians(50.0))))
    for i, (F, L) in enumerate(edges):
        if L > 10: sc_site.dormers(B, F, L, He + 0.22, t, WALL, "brick", rnd, pitch=50.0, S=S)
    # tall paired end chimneys on the longer walls, set in from the eave so they rise through the slope
    zt = He + 0.22 + t * math.tan(math.radians(50.0)) + 1.4
    for i in longest:
        F, L = edges[i]
        for s in (2.5, L - 2.5):
            x, y, _ = F.p(s, -max(0.9, t * 0.5), 0)
            ang = math.atan2(F.t[1], F.t[0]) if hasattr(F, "t") else 0.0
            sc_site.chimney(B, x, y, He, zt, WALL, ang)
