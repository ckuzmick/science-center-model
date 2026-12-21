"""266-15: Littauer Center (Harvard, 1938, Coolidge Shepley Bulfinch & Abbott) - neoclassical limestone block on the
North Yard between Austin Hall and the Science Center. Rusticated ashlar ground storey, smooth ashlar upper storeys
with giant Ionic pilasters on the long fronts and an engaged Ionic colonnade portico on the main (south) front,
tall 12-light sash in deep reveals with moulded architrave surrounds, corniced hoods on the piano nobile, stone sills,
full entablature (architrave, frieze, dentils, modillions, corona), stone balustrade parapet, flat roof with mechanicals."""
from sc_lib import *
import math

K = "b266_15_"
FG = 4.6           # rusticated ground storey height


def materials(M):
    M[K + "ashlar"] = mat_pbr(K + "ashlar", "white_plaster_02", 1.5, (0.60, 0.57, 0.51), sat=0.45, joint_u=1.5, joint_v=0.6,
                              joint_w=0.006, streak=0.35, ao=0.5, ao_dist=0.4, mottle=0.1)
    M[K + "rust"] = mat_pbr(K + "rust", "white_plaster_02", 1.5, (0.55, 0.52, 0.46), sat=0.45, joint_u=1.2, joint_v=0.46,
                            joint_w=0.03, streak=0.4, ao=0.6, ao_dist=0.4, mottle=0.12)
    M[K + "trim"] = mat_pbr(K + "trim", "white_plaster_02", 1.5, (0.63, 0.60, 0.54), sat=0.4, streak=0.3, ao=0.5, ao_dist=0.25, mottle=0.08)
    M[K + "sash"] = mat_paint(K + "sash", (0.70, 0.69, 0.65), rough=0.4, dirt=0.15)
    M[K + "muntin"] = mat_paint(K + "muntin", (0.70, 0.69, 0.65), rough=0.4, dirt=0.15)
    M[K + "dentil"] = M[K + "trim"]
    M[K + "baluster"] = M[K + "trim"]
    M[K + "door"] = mat_paint(K + "door", (0.06, 0.035, 0.02), rough=0.35, dirt=0.1)
    M[K + "bronze"] = mat_paint(K + "bronze", (0.25, 0.17, 0.08), rough=0.35, metallic=1.0, dirt=0.2)
    M[K + "mech"] = mat_paint(K + "mech", (0.52, 0.53, 0.52), rough=0.5, metallic=0.3, dirt=0.3)


def _ccw(P):
    a = sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))
    return P if a > 0 else P[::-1]


def _window(B, F, a, b, zb, zt, W, hood=False, ground=False):
    d = 0.32
    for s_ in (a, b):
        B.poly(W, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(W, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(K + "trim", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    S, Mu = K + "sash", K + "muntin"; t = 0.07; dd = -d + 0.06
    B.fbox(S, F, a, b, -d, dd, zb, zb + t); B.fbox(S, F, a, b, -d, dd, zt - t, zt)
    B.fbox(S, F, a, a + t, -d, dd, zb, zt); B.fbox(S, F, b - t, b, -d, dd, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(S, F, a, b, -d, dd + 0.02, zm - 0.04, zm + 0.04)                     # meeting rail
    for k in (1, 2):                                                               # 6-over-6 muntins
        s = a + (b - a) * k / 3
        B.fbox(Mu, F, s - 0.015, s + 0.015, -d, dd - 0.01, zb, zt)
    for zz in (zb + (zm - zb) / 2, zm + (zt - zm) / 2):
        B.fbox(Mu, F, a, b, -d, dd - 0.01, zz - 0.015, zz + 0.015)
    B.fbox(K + "trim", F, a - 0.1, b + 0.1, -0.02, 0.1, zb - 0.14, zb)             # sill
    for zz in (zb - 0.3, zb - 0.14):
        B.fbox(K + "trim", F, a - 0.02, a + 0.12, 0.0, 0.06, zz, zb - 0.14) if zz == zb - 0.3 else None
    B.fbox(K + "trim", F, b - 0.12, b + 0.02, 0.0, 0.06, zb - 0.3, zb - 0.14)
    if ground:                                                                     # keystoned flat arch in the rustication
        c = (a + b) / 2
        B.fbox(K + "trim", F, c - 0.2, c + 0.2, 0.0, 0.1, zt - 0.05, zt + 0.55)
        return
    w = 0.16                                                                       # moulded architrave surround
    B.fbox(K + "trim", F, a - w, a, 0.0, 0.07, zb, zt + w); B.fbox(K + "trim", F, b, b + w, 0.0, 0.07, zb, zt + w)
    B.fbox(K + "trim", F, a - w, b + w, 0.0, 0.07, zt, zt + w)
    B.fbox(K + "trim", F, a - w - 0.03, b + w + 0.03, 0.0, 0.03, zt + w, zt + w + 0.04)
    if hood:                                                                       # frieze + cornice hood with consoles
        B.fbox(K + "trim", F, a - w, b + w, 0.0, 0.05, zt + w, zt + w + 0.3)
        B.fbox(K + "trim", F, a - w - 0.15, b + w + 0.15, 0.0, 0.28, zt + w + 0.3, zt + w + 0.45)
        for s_ in (a - w - 0.08, b + w + 0.08):
            B.fbox(K + "dentil", F, s_ - 0.07, s_ + 0.07, 0.0, 0.24, zt - 0.2, zt + w + 0.3)


def _wall(B, F, L, zs, cols, W, rows):
    """Wall plane between z0..z1 with openings `cols` in each row (zb, zt)."""
    z0, z1 = zs
    if not rows or not cols:
        B.poly(W, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)]); return
    zz = [z0]
    for zb, zt in rows: zz += [zb, zt]
    zz.append(z1)
    for j in range(0, len(zz) - 1, 2):
        if zz[j + 1] > zz[j] + 1e-3:
            B.poly(W, [F.p(0, 0, zz[j]), F.p(L, 0, zz[j]), F.p(L, 0, zz[j + 1]), F.p(0, 0, zz[j + 1])])
    for zb, zt in rows:
        cur = 0.0
        for a, b in cols:
            if a > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            cur = b
        if L > cur + 1e-3: B.poly(W, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])


def _column(B, F, s, d, z0, z1, r):
    x, y, _ = F.p(s, d, 0)
    B.box(K + "trim", x - r * 1.35, x + r * 1.35, y - r * 1.35, y + r * 1.35, z0, z0 + 0.35)          # plinth
    B.cyl(K + "trim", x, y, r * 1.2, z0 + 0.35, z0 + 0.55, seg=20)                                   # torus base
    B.cyl(K + "trim", x, y, r, z0 + 0.55, z1 - 0.6, seg=20, r_top=r * 0.86)                         # tapered shaft
    B.cyl(K + "trim", x, y, r * 1.0, z1 - 0.6, z1 - 0.45, seg=20)                                    # astragal/echinus
    B.box(K + "trim", x - r * 1.45, x + r * 1.45, y - r * 0.9, y + r * 0.9, z1 - 0.45, z1 - 0.2)     # ionic volute block
    for sx in (-1, 1):
        B.pipe(K + "dentil", (x + sx * r * 1.3, y - r, z1 - 0.38), (x + sx * r * 1.3, y + r, z1 - 0.38), 0.16, seg=10)
    B.box(K + "trim", x - r * 1.35, x + r * 1.35, y - r * 1.35, y + r * 1.35, z1 - 0.2, z1)          # abacus


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    zc = He - 1.25                 # top of cornice / roof deck
    ze = zc - 1.6                  # bottom of entablature
    nfl = 3; fh = (ze - FG) / nfl
    A, W = K + "ashlar", K + "rust"
    edges = []
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        F, L = Frame.between(a, b)
        if L > 0.05: edges.append((F, L))
    # main front = longest edge facing roughly south (outward normal -y)
    front = max(range(len(edges)), key=lambda i: edges[i][1] * (1.0 if edges[i][0].n[1] < -0.5 else 0.2))
    for ei, (F, L) in enumerate(edges):
        bay = 3.4
        n = int(L // bay) if L >= 3.2 else 0
        m0 = (L - n * bay) / 2
        is_front = ei == front
        cols = [(m0 + i * bay + 0.95, m0 + (i + 1) * bay - 0.95) for i in range(n)]
        door_i = n // 2 if (is_front and n >= 3) else None
        # ground storey (rusticated)
        gcols = [c for i, c in enumerate(cols) if i != door_i]
        grow = [(1.0, FG - 0.9)]
        _wall(B, F, L, (0.0, FG), gcols, W, grow if gcols else [])
        if door_i is not None:     # door bay: solid wall above door opening is covered by the surround
            pass
        for a, b in gcols: _window(B, F, a, b, 1.0, FG - 0.9, W, ground=True)
        # upper storeys
        rows = []
        for f in range(nfl):
            z = FG + f * fh
            rows.append((z + 0.75, z + fh - (0.75 if f == 0 else 0.6)))
        _wall(B, F, L, (FG, ze), cols, A, rows)
        for f, (zb, zt) in enumerate(rows):
            for a, b in cols: _window(B, F, a, b, zb, zt, A, hood=(f == 0))
        # entablature wall
        B.poly(A, [F.p(0, 0, ze), F.p(L, 0, ze), F.p(L, 0, zc), F.p(0, 0, zc)])
        # mouldings along every edge
        B.fbox("g_curb", F, -0.03, L + 0.03, 0.0, 0.18, 0.0, 0.55)                       # granite base
        B.fbox(K + "trim", F, -0.03, L + 0.03, 0.0, 0.14, FG - 0.25, FG + 0.1)            # belt course
        B.fbox(K + "trim", F, -0.03, L + 0.03, 0.0, 0.2, FG + 0.1, FG + 0.22)
        B.fbox(K + "trim", F, -0.02, L + 0.02, 0.0, 0.06, FG + fh + 0.1, FG + fh + 0.25)   # sill course
        B.fbox(K + "trim", F, -0.02, L + 0.02, 0.0, 0.1, ze, ze + 0.5)                     # architrave
        B.fbox(K + "trim", F, -0.02, L + 0.02, 0.0, 0.14, ze + 0.45, ze + 0.55)
        B.fbox(K + "trim", F, -0.02, L + 0.02, 0.0, 0.2, ze + 1.05, ze + 1.15)            # frieze top / bed mould
        B.fbox(K + "trim", F, -0.05, L + 0.05, 0.0, 0.85, zc - 0.32, zc - 0.12)           # corona
        B.fbox(K + "trim", F, -0.05, L + 0.05, 0.0, 0.95, zc - 0.12, zc)                  # cymatium
        if L > 0.6:
            k = int(L / 0.24)
            for j in range(k):                                                            # dentils
                s = (j + 0.5) * L / k
                B.fbox(K + "dentil", F, s - 0.065, s + 0.065, 0.2, 0.34, ze + 1.15, ze + 1.3)
            k = int(L / 0.75)
            for j in range(k):                                                            # modillions
                s = (j + 0.5) * L / k
                B.fbox(K + "dentil", F, s - 0.09, s + 0.09, 0.2, 0.8, ze + 1.3, zc - 0.32)
        # balustrade parapet
        zp = zc
        B.fbox(K + "trim", F, 0, L, -0.45, 0.05, zp, zp + 0.25)
        B.fbox(K + "trim", F, 0, L, -0.45, 0.08, He - 0.18, He)
        if L > 1.0:
            npst = max(1, int(L // 3.4))
            for j in range(npst + 1):
                s = min(max(j * L / npst, 0.25), L - 0.25)
                B.fbox(K + "trim", F, s - 0.25, s + 0.25, -0.45, 0.05, zp + 0.25, He - 0.18)
            nb = int(L / 0.3)
            for j in range(nb):
                s = (j + 0.5) * L / nb
                x, y, _ = F.p(s, -0.2, 0)
                B.cyl(K + "baluster", x, y, 0.085, zp + 0.25, zp + 0.55, seg=8, r_top=0.11, cap=False)
                B.cyl(K + "baluster", x, y, 0.11, zp + 0.55, He - 0.18, seg=8, r_top=0.07, cap=False)
        else:
            B.fbox(K + "trim", F, 0, L, -0.45, 0.05, zp + 0.25, He - 0.18)
        # giant Ionic pilasters between bays on long secondary fronts
        if n >= 3 and not is_front:
            for i in range(n + 1):
                s = m0 + i * bay
                if s < 0.4 or s > L - 0.4: continue
                B.fbox(K + "trim", F, s - 0.33, s + 0.33, 0.0, 0.14, FG + 0.22, ze)
                B.fbox(K + "trim", F, s - 0.42, s + 0.42, 0.0, 0.22, ze - 0.35, ze)
                B.fbox(K + "trim", F, s - 0.42, s + 0.42, 0.0, 0.22, FG + 0.22, FG + 0.55)
        if is_front and n >= 3:
            # engaged Ionic colonnade over the centre bays + attic pediment
            nc = min(n - 1, 6) if n >= 7 else n - 1
            i0 = (n - nc) // 2
            for i in range(i0, i0 + nc + 1):
                s = m0 + i * bay
                _column(B, F, s, 0.5, FG + 0.22, ze, 0.42)
            s0, s1 = m0 + i0 * bay - 0.7, m0 + (i0 + nc) * bay + 0.7
            B.fbox(K + "trim", F, s0, s1, 0.0, 1.05, ze, ze + 0.55)
            B.fbox(K + "trim", F, s0, s1, 0.0, 0.9, ze + 0.55, ze + 1.15)
            # pediment above the cornice
            zb_ = zc; hp = 2.3; c = (s0 + s1) / 2
            for dd, mm in ((1.0, K + "trim"),):
                B.hexa(mm, [F.p(s0, dd, zb_), F.p(s1, dd, zb_), F.p(s1, -1.0, zb_), F.p(s0, -1.0, zb_),
                            F.p(c - 0.01, dd, zb_ + hp), F.p(c + 0.01, dd, zb_ + hp), F.p(c + 0.01, -1.0, zb_ + hp), F.p(c - 0.01, -1.0, zb_ + hp)])
            for sgn in (-1, 1):                                                        # raking cornices
                e0 = s0 if sgn < 0 else s1
                B.beam(K + "trim", F.p(e0 - sgn * 0.2, 1.1, zb_ + 0.05), F.p(c, 1.1, zb_ + hp + 0.15), w=0.35, h=0.3)
            B.fbox(K + "dentil", F, c - 1.2, c + 1.2, 1.0, 1.06, zb_ + 0.5, zb_ + 1.2)   # tympanum cartouche
            # entrance: bronze-framed doors in a stone surround, granite steps
            if door_i is not None:
                for di in (door_i - 1, door_i, door_i + 1) if n >= 5 else (door_i,):
                    if di < 0 or di >= n: continue
                    a, b = cols[di][0] - 0.15, cols[di][1] + 0.15
                    for s_ in (a, b):
                        B.poly(W, [F.p(s_, 0, 0.45), F.p(s_, -0.35, 0.45), F.p(s_, -0.35, 3.3), F.p(s_, 0, 3.3)])
                    B.poly(W, [F.p(a, 0, 3.3), F.p(b, 0, 3.3), F.p(b, -0.35, 3.3), F.p(a, -0.35, 3.3)])
                    B.fbox(K + "door", F, a, b, -0.4, -0.35, 0.45, 2.75)
                    B.fbox("c_glass", F, a + 0.05, b - 0.05, -0.38, -0.34, 2.8, 3.25)
                    B.fbox(K + "bronze", F, a, b, -0.36, -0.32, 2.75, 2.82)
                    B.fbox(K + "bronze", F, (a + b) / 2 - 0.03, (a + b) / 2 + 0.03, -0.36, -0.32, 0.45, 2.75)
                    for s_ in (a + 0.25, b - 0.25):
                        B.fbox(K + "bronze", F, s_ - 0.02, s_ + 0.02, -0.35, -0.25, 1.0, 1.9)
                    B.fbox(K + "trim", F, a - 0.25, a, 0.0, 0.12, 0.45, 3.5); B.fbox(K + "trim", F, b, b + 0.25, 0.0, 0.12, 0.45, 3.5)
                    B.fbox(K + "trim", F, a - 0.35, b + 0.35, 0.0, 0.3, 3.3, 3.7)
                    B.fbox(K + "trim", F, a - 0.45, b + 0.45, 0.0, 0.45, 3.7, 3.85)
                    _wall(B, F, L, (0, 0), [], W, [])  # no-op keeps API symmetrical
                da, db = cols[max(0, door_i - 1)][0] - 1.0, cols[min(n - 1, door_i + 1)][1] + 1.0
                for k_ in range(3):
                    B.fbox("g_curb", F, da - 0.3 * (3 - k_), db + 0.3 * (3 - k_), 0.0, 0.4 * (3 - k_) + 0.4, 0.15 * k_, 0.15 * (k_ + 1))
                for s_ in (da - 1.0, db + 1.0):                                            # bronze lanterns
                    x, y, _ = F.p(s_, 0.4, 0)
                    B.cyl(K + "bronze", x, y, 0.05, 0.45, 2.6, seg=8)
                    B.cyl(K + "bronze", x, y, 0.2, 2.6, 3.2, seg=8, r_top=0.26)
    # roof deck + mechanicals
    B.poly("c_roofflat", [(p[0], p[1], zc - 0.02) for p in P])
    cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    B.box(K + "ashlar", cx - 5, cx + 5, cy - 3, cy + 3, zc, zc + 2.8)                      # stair/elevator penthouse
    B.box(K + "trim", cx - 5.15, cx + 5.15, cy - 3.15, cy + 3.15, zc + 2.8, zc + 3.0)
    B.box(K + "mech", cx + 8, cx + 12, cy - 2, cy + 1.5, zc, zc + 1.6)
    for k_ in range(3):
        B.cyl(K + "mech", cx + 8.8 + k_ * 1.2, cy - 0.25, 0.45, zc + 1.6, zc + 1.9, seg=12)
    B.box(K + "mech", cx - 13, cx - 9, cy - 1.5, cy + 1.5, zc, zc + 1.2)
    B.pipe(K + "mech", (cx - 9, cy, zc + 0.8), (cx - 5, cy, zc + 0.8), 0.25)
