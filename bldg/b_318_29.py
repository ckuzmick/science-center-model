"""318-29: Georgian-Revival brick block on the Mass Ave edge of Harvard Yard (Straus Hall type):
4 storeys of red Flemish-bond brick, granite water table, limestone belt courses, 12-over-12 sash windows with
splayed limestone lintels + keystones, modillioned wood cornice, slate hip roof with dormers, chimneys, pedimented entrance."""
from sc_lib import *
import math, random
import sc_site

WALL = "c_brick2"
MUN = "b318_29_muntin"
SASH = "b318_29_sash"
CORN = "b318_29_cornice"


def materials(M):
    M[MUN] = mat_paint(MUN, (0.82, 0.81, 0.76), rough=0.5)
    M[SASH] = mat_paint(SASH, (0.80, 0.79, 0.74), rough=0.45)
    M[CORN] = mat_paint(CORN, (0.84, 0.83, 0.78), rough=0.5, dirt=0.25)


def window(B, F, a, b, zb, zt, top_row=False):
    d = 0.24
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; f0, f1 = -d - 0.01, -d + 0.06
    B.fbox(SASH, F, a, b, f0, f1, zb, zb + t); B.fbox(SASH, F, a, b, f0, f1, zt - t, zt)
    B.fbox(SASH, F, a, a + t, f0, f1, zb, zt); B.fbox(SASH, F, b - t, b, f0, f1, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(SASH, F, a, b, -d, -d + 0.08, zm - 0.04, zm + 0.04)               # meeting rail (upper sash proud)
    w = b - a
    for k in (1, 2):                                                          # 3 lights across
        s = a + w * k / 3
        B.fbox(MUN, F, s - 0.016, s + 0.016, -d, -d + 0.035, zb + t, zt - t)
    for z0, z1 in ((zb, zm), (zm, zt)):                                       # 4 lights high per sash -> 12/12 (3 rows: 9/9 if short)
        n = 3 if (zt - zb) > 1.9 else 2
        for k in range(1, n):
            z = z0 + (z1 - z0) * k / n
            B.fbox(MUN, F, a + t, b - t, -d, -d + 0.035, z - 0.016, z + 0.016)
    B.fbox("c_lime", F, a - 0.1, b + 0.1, -0.03, 0.07, zb - 0.1, zb)          # stone sill
    B.fbox("c_lime", F, a - 0.06, b + 0.06, -0.03, 0.06, zb - 0.16, zb - 0.1)
    if not top_row:                                                           # splayed flat-arch lintel with keystone
        h = 0.38
        B.hexa("c_lime", [F.p(a, 0.0, zt), F.p(b, 0.0, zt), F.p(b, 0.03, zt), F.p(a, 0.03, zt),
                          F.p(a - 0.22, 0.0, zt + h), F.p(b + 0.22, 0.0, zt + h), F.p(b + 0.22, 0.03, zt + h), F.p(a - 0.22, 0.03, zt + h)])
        c = (a + b) / 2
        B.hexa("c_lime", [F.p(c - 0.12, 0.0, zt - 0.06), F.p(c + 0.12, 0.0, zt - 0.06), F.p(c + 0.12, 0.07, zt - 0.06), F.p(c - 0.12, 0.07, zt - 0.06),
                          F.p(c - 0.17, 0.0, zt + h + 0.04), F.p(c + 0.17, 0.0, zt + h + 0.04), F.p(c + 0.17, 0.07, zt + h + 0.04), F.p(c - 0.17, 0.07, zt + h + 0.04)])
    else:
        B.fbox("c_lime", F, a - 0.12, b + 0.12, -0.01, 0.03, zt, zt + 0.22)


def entrance(B, F, c):
    dw = 1.5; z0 = 0.6
    hw = dw / 2
    # door set proud of the wall face, inside a stone surround
    B.fbox("c_door", F, c - hw, c + hw, 0.0, 0.08, z0, 2.85)
    for k in (-1, 1):                                                         # door panels
        for zz in ((0.8, 1.7), (1.9, 2.7)):
            B.fbox("c_door", F, c + k * hw / 2 - 0.25, c + k * hw / 2 + 0.25, 0.08, 0.11, zz[0], zz[1])
    B.fbox(SASH, F, c - 0.02, c + 0.02, 0.08, 0.12, z0, 2.85)
    B.poly("c_glass", [F.p(c - hw, 0.05, 2.9), F.p(c + hw, 0.05, 2.9), F.p(c + hw, 0.05, 3.4), F.p(c - hw, 0.05, 3.4)])
    for k in range(1, 5):
        s = c - hw + dw * k / 5
        B.fbox(MUN, F, s - 0.015, s + 0.015, 0.05, 0.08, 2.9, 3.4)
    B.fbox(SASH, F, c - hw, c + hw, 0.04, 0.1, 2.85, 2.92)
    B.fbox(SASH, F, c - hw, c + hw, 0.04, 0.1, 3.38, 3.45)
    # Doric pilasters, entablature, pediment
    for s_ in (c - hw - 0.45, c + hw + 0.1):
        B.fbox("c_lime", F, s_, s_ + 0.35, 0.0, 0.18, z0, 3.5)
        B.fbox("c_lime", F, s_ - 0.04, s_ + 0.39, 0.0, 0.22, z0, z0 + 0.3)
        B.fbox("c_lime", F, s_ - 0.04, s_ + 0.39, 0.0, 0.22, 3.35, 3.5)
    B.fbox("c_lime", F, c - hw - 0.55, c + hw + 0.55, 0.0, 0.25, 3.5, 4.0)
    B.fbox("c_lime", F, c - hw - 0.65, c + hw + 0.65, 0.0, 0.38, 4.0, 4.12)
    L0, L1, zp = c - hw - 0.65, c + hw + 0.65, 4.12
    B.hexa("c_lime", [F.p(L0, 0.0, zp), F.p(L1, 0.0, zp), F.p(L1, 0.38, zp), F.p(L0, 0.38, zp),
                      F.p(c - 0.01, 0.0, zp + 0.9), F.p(c + 0.01, 0.0, zp + 0.9), F.p(c + 0.01, 0.38, zp + 0.9), F.p(c - 0.01, 0.38, zp + 0.9)])
    for k in range(4):                                                        # granite steps
        B.fbox("g_curb", F, c - hw - 0.8, c + hw + 0.8, 0.0, 0.35 * (4 - k) + 0.1, 0.15 * k, 0.15 * (k + 1))
    for s_ in (c - hw - 0.75, c + hw + 0.75):                                 # iron handrails
        B.pipe("louver", F.p(s_, 1.5, 0.9), F.p(s_, 0.2, 1.5), 0.025, seg=6)
        for dd in (1.5, 0.85, 0.2):
            B.pipe("louver", F.p(s_, dd, 0.6 - dd * 0.35), F.p(s_, dd, 1.5 - dd * 0.4), 0.015, seg=6)
    # lantern
    for s_ in (c - hw - 0.9, c + hw + 0.9):
        B.box("louver", *(lambda p: (p[0] - 0.12, p[0] + 0.12, p[1] - 0.12, p[1] + 0.12))(F.p(s_, 0.25, 0)), 2.6, 3.0)


def wall_edge(B, F, L, He, rows, rnd, door):
    if L < 2.6:
        B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)]); return
    bay = 3.0; ww = 1.15
    n = max(1, int((L - 0.8) // bay)); margin = (L - n * bay) / 2
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2) for i in range(n)]
    dcol = n // 2 if door else None
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for ci, (a, b) in enumerate(cols):
            if ri == 0 and ci == dcol:
                continue                                                      # solid brick pier here; entrance drawn proud of it
            if a > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            window(B, F, a, b, zb, zt, top_row=(ri == len(rows) - 1)); cur = b
        if L > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dcol is not None:
        a, b = cols[dcol]; c = (a + b) / 2
        entrance(B, F, c)
    # granite water table + basement band, limestone belt courses, quoin-like corner strips
    B.fbox("g_curb", F, -0.06, L + 0.06, 0.0, 0.08, 0.0, 0.75)
    B.fbox("g_curb", F, -0.08, L + 0.08, 0.0, 0.12, 0.70, 0.82)
    for zz in (4.1, ):
        B.fbox("c_lime", F, -0.05, L + 0.05, 0.0, 0.1, zz - 0.1, zz + 0.12)
    zz = 4.1 + 3.4
    while zz < He - 1.5:
        B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.05, zz - 0.08, zz + 0.04); zz += 3.4
    # modillioned cornice
    e = 0.7
    B.fbox("c_lime", F, -0.05, L + 0.05, 0.0, 0.08, He - 0.95, He - 0.85)         # architrave strip
    B.fbox(CORN, F, -0.1, L + 0.1, 0.0, 0.12, He - 0.45, He - 0.3)                # bed moulding
    B.fbox(CORN, F, -0.2, L + 0.2, 0.0, 0.2, He - 0.3, He - 0.18)
    k = 0.3
    while k < L - 0.2:
        B.fbox(CORN, F, k - 0.06, k + 0.06, 0.0, 0.5, He - 0.18, He)            # modillions
        k += 0.55
    B.fbox(CORN, F, -e, L + e, 0.0, e, He, He + 0.18)                             # corona
    B.fbox(CORN, F, -e - 0.05, L + e + 0.05, 0.0, e + 0.06, He + 0.18, He + 0.3)  # cymatium / gutter
    B.fbox("c_copper", F, -e - 0.05, L + e + 0.05, e - 0.05, e + 0.1, He + 0.1, He + 0.32)


PITCH = [40.0]


def hip(B, P, z, rise):
    """Hipped slate roof over a CCW convex ring: vertices pushed inward along bisectors to (almost) a ridge."""
    n = len(P)
    ins = []
    for i in range(n):                                                        # inward normal of edge i (CCW ring -> left of tangent)
        a, b = P[i], P[(i + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        ins.append((-(b[1] - a[1]) / L, (b[0] - a[0]) / L))
    hw = min(math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)) / 2
    t = 0.97 * hw
    PITCH[0] = math.degrees(math.atan2(rise, t))
    W = []
    for i in range(n):
        n1, n2 = ins[i - 1], ins[i]
        k = 1.0 + n1[0] * n2[0] + n1[1] * n2[1]
        W.append((P[i][0] + t * (n1[0] + n2[0]) / k, P[i][1] + t * (n1[1] + n2[1]) / k, z + rise))
    for i in range(n):
        j = (i + 1) % n
        B.poly("c_slate", [(P[j][0], P[j][1], z), (P[i][0], P[i][1], z), W[i], W[j]])
    B.poly("c_slate", W[::-1])
    # copper ridge / hip rolls
    for i in range(n):
        B.pipe("c_copper", (P[i][0], P[i][1], z), W[i], 0.07, seg=6)
    for i in range(n):
        j = (i + 1) % n
        if math.hypot(W[j][0] - W[i][0], W[j][1] - W[i][1]) > 0.5: B.pipe("c_copper", W[i], W[j], 0.08, seg=6)
    return t


def build(B, r, P, He, Ht):
    rnd = random.Random(31829)
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]                                       # CCW ring -> Frame normal points outward
    rows = []
    z_floor = [0.6, 4.1, 7.5, 10.9]
    for i, zf in enumerate(z_floor):
        zb = zf + (0.95 if i else 0.9)
        h = 2.25 if i == 0 else (2.15 if i < 3 else 1.85)
        zt = min(zb + h, He - 1.15)
        rows.append((zb, zt))
    n = len(P)
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    # entrance on the longest edge facing north-ish (towards the Yard) else longest
    best = max(range(n), key=lambda i: lens[i])
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        wall_edge(B, F, L, He, rows, rnd, door=(i == best))
    # roof
    zr = He + 0.3
    B.prism(CORN, P, He, zr, top=False)
    t = hip(B, P, zr, Ht - zr)
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 9:
            sc_site.dormers(B, F, L, zr, t, WALL, "brick", rnd, pitch=PITCH[0])
    # chimneys: at two ends of the ridge
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    lng = max(range(n), key=lambda i: lens[i])
    a, b = P[lng], P[(lng + 1) % n]; ux, uy = (b[0] - a[0]) / lens[lng], (b[1] - a[1]) / lens[lng]
    ang = math.atan2(uy, ux)
    for s in (-1, 1):
        x, y = cx + ux * s * 5.5, cy + uy * s * 5.5
        sc_site.chimney(B, x, y, zr + 2.0, Ht + 1.6, WALL, ang)
