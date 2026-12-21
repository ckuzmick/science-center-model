"""438-6: neo-Georgian Harvard river-house residence wing (chevron plan, south of Harvard Square).
Red Harvard brick, granite water table, limestone belt course, 4 storeys of 6/6 double-hung sash in
recessed reveals with stone sills and splayed brick flat arches with keystones, white modillion cornice,
steep slate hip roof with shed dormers, brick chimneys, pedimented entrance doorways."""
from sc_lib import *
import math
import sc_site

PFX = "b438_6_"


def materials(M):
    M.update({
        PFX + "muntin": mat_paint("B438_6_Muntin_White", (0.74, 0.73, 0.69), rough=0.4, dirt=0.12),
        PFX + "cornice": mat_paint("B438_6_Cornice_White", (0.70, 0.69, 0.64), rough=0.5, dirt=0.22),
        PFX + "modil": mat_paint("B438_6_Modillion", (0.68, 0.66, 0.60), rough=0.5, dirt=0.25),
        PFX + "door": mat_paint("B438_6_Door_Black", (0.025, 0.03, 0.03), rough=0.3, dirt=0.08),
    })


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify(r["p"], tol=0.4))
    n = len(P)
    wall = "c_brick1"; arch = "c_brick2"; stone = "c_lime"; mu = PFX + "muntin"; cor = PFX + "cornice"
    fg, fh = 3.4, 3.15
    rows = [(1.0, 2.95)]
    z = fg
    while z + fh <= He - 0.5:
        rows.append((z + 0.8, z + 0.8 + 1.9)); z += fh
    bay, ww = 2.7, 1.1
    edges = []
    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L > 0.05: edges.append((i, F, L))
    long_edges = sorted(edges, key=lambda e: -e[2])
    doors = set(e[0] for e in long_edges[:2])

    def window(F, a, b, zb, zt):
        d = 0.24
        B.poly(wall, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(a, -d, zt), F.p(a, 0, zt)])
        B.poly(wall, [F.p(b, 0, zt), F.p(b, -d, zt), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
        B.poly(stone, [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb), F.p(a, 0, zb)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        t = 0.06; f0, f1 = -d - 0.005, -d + 0.06
        B.fbox("c_trim", F, a, b, f0, f1, zb, zb + t); B.fbox("c_trim", F, a, b, f0, f1, zt - t, zt)
        B.fbox("c_trim", F, a, a + t, f0, f1, zb, zt); B.fbox("c_trim", F, b - t, b, f0, f1, zb, zt)
        zm = (zb + zt) / 2
        B.fbox("c_trim", F, a, b, -d + 0.01, f1 + 0.03, zm - 0.035, zm + 0.035)          # meeting rail
        for k in (1, 2):                                                                  # 6/6 muntins
            s = a + (b - a) * k / 3
            B.fbox(mu, F, s - 0.016, s + 0.016, -d + 0.01, f1 - 0.005, zb, zt)
        for z0, z1 in ((zb, zm), (zm, zt)):
            zz = (z0 + z1) / 2
            B.fbox(mu, F, a, b, -d + 0.01, f1 - 0.005, zz - 0.016, zz + 0.016)
        B.fbox(stone, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.1, zb)                     # sill
        # splayed brick flat arch + stone keystone
        B.hexa(arch, [F.p(a - 0.04, 0, zt), F.p(b + 0.04, 0, zt), F.p(b + 0.04, 0.03, zt), F.p(a - 0.04, 0.03, zt),
                      F.p(a - 0.2, 0, zt + 0.36), F.p(b + 0.2, 0, zt + 0.36), F.p(b + 0.2, 0.03, zt + 0.36), F.p(a - 0.2, 0.03, zt + 0.36)])
        c = (a + b) / 2
        B.hexa(stone, [F.p(c - 0.1, 0, zt - 0.03), F.p(c + 0.1, 0, zt - 0.03), F.p(c + 0.1, 0.06, zt - 0.03), F.p(c - 0.1, 0.06, zt - 0.03),
                       F.p(c - 0.15, 0, zt + 0.4), F.p(c + 0.15, 0, zt + 0.4), F.p(c + 0.15, 0.06, zt + 0.4), F.p(c - 0.15, 0.06, zt + 0.4)])

    def entrance(F, c):
        dw = 1.3; zt = 2.7; d = 0.3
        a, b = c - dw / 2, c + dw / 2
        B.poly(wall, [F.p(a, 0, 0.45), F.p(a, -d, 0.45), F.p(a, -d, zt + 0.6), F.p(a, 0, zt + 0.6)])
        B.poly(wall, [F.p(b, 0, zt + 0.6), F.p(b, -d, zt + 0.6), F.p(b, -d, 0.45), F.p(b, 0, 0.45)])
        B.poly(wall, [F.p(a, 0, zt + 0.6), F.p(b, 0, zt + 0.6), F.p(b, -d, zt + 0.6), F.p(a, -d, zt + 0.6)])
        B.fbox(PFX + "door", F, a, b, -d - 0.05, -d + 0.02, 0.45, zt)
        for k in range(2):                                                                # door panels
            s0 = a + 0.1 + k * dw / 2; s1 = s0 + dw / 2 - 0.2
            for z0, z1 in ((0.65, 1.4), (1.6, 2.55)):
                B.fbox(PFX + "door", F, s0, s1, -d + 0.02, -d + 0.05, z0, z1)
        B.poly("c_glass", [F.p(a, -d + 0.01, zt), F.p(b, -d + 0.01, zt), F.p(b, -d + 0.01, zt + 0.6), F.p(a, -d + 0.01, zt + 0.6)])
        for k in (1, 2, 3):
            s = a + dw * k / 4
            B.fbox(mu, F, s - 0.015, s + 0.015, -d + 0.01, -d + 0.04, zt, zt + 0.6)
        # stone surround: pilasters, entablature, pediment
        for s0, s1 in ((a - 0.4, a - 0.05), (b + 0.05, b + 0.4)):
            B.fbox(stone, F, s0, s1, 0.0, 0.16, 0.45, zt + 0.7)
            B.fbox(stone, F, s0 - 0.04, s1 + 0.04, 0.0, 0.2, 0.45, 0.7)
            B.fbox(stone, F, s0 - 0.04, s1 + 0.04, 0.0, 0.2, zt + 0.6, zt + 0.7)
        B.fbox(stone, F, a - 0.5, b + 0.5, 0.0, 0.24, zt + 0.7, zt + 1.1)
        B.fbox(cor, F, a - 0.6, b + 0.6, 0.0, 0.34, zt + 1.1, zt + 1.22)
        z0 = zt + 1.22; ap = 0.85
        B.hexa(stone, [F.p(a - 0.6, 0, z0), F.p(b + 0.6, 0, z0), F.p(b + 0.6, 0.3, z0), F.p(a - 0.6, 0.3, z0),
                       F.p(c - 0.01, 0, z0 + ap), F.p(c + 0.01, 0, z0 + ap), F.p(c + 0.01, 0.3, z0 + ap), F.p(c - 0.01, 0.3, z0 + ap)])
        for k in range(4):                                                                # granite steps
            B.fbox("g_curb", F, a - 0.7, b + 0.7, 0.0, 0.38 * (4 - k), 0.11 * k, 0.11 * (k + 1) + 0.01)

    for (i, F, L) in edges:
        if L < 1.5:
            cols = []
        elif L < 3.5:
            w = min(ww, L - 0.6); cols = [(L / 2 - w / 2, L / 2 + w / 2)]
        else:
            nb = max(1, int((L - 0.8) // bay)); m = (L - nb * bay) / 2
            cols = [(m + k * bay + (bay - ww) / 2, m + k * bay + (bay + ww) / 2) for k in range(nb)]
        door = None
        if i in doors and len(cols) >= 3:
            door = cols[len(cols) // 2]
        # wall fill: horizontal bands + piers between openings per row
        zs = [0.0]
        for zb, zt in rows: zs += [zb, zt]
        zs.append(He)
        for j in range(0, len(zs) - 1, 2):
            za, zb_ = zs[j], zs[j + 1]
            if door is not None and j == 2:
                # band above the ground row: leave a gap above the door for the fanlight (door tops at 3.3)
                pass
            B.poly(wall, [F.p(0, 0, za), F.p(L, 0, za), F.p(L, 0, zb_), F.p(0, 0, zb_)]) if not (door is not None and j == 0) else None
        for ri, (zb, zt) in enumerate(rows):
            cur = 0.0
            for (a, b) in cols:
                if door is not None and ri == 0 and (a, b) == door:
                    continue
                if a > cur + 1e-3: B.poly(wall, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
                window(F, a, b, zb, zt); cur = b
            if L > cur + 1e-3: B.poly(wall, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
        if door is not None:
            c = (door[0] + door[1]) / 2; dw = 1.3
            a, b = c - dw / 2, c + dw / 2
            zt0 = rows[0][1]
            # base band 0..1.0 with door gap; door bay solid above the opening up to row-0 top
            B.poly(wall, [F.p(0, 0, 0), F.p(a, 0, 0), F.p(a, 0, rows[0][0]), F.p(0, 0, rows[0][0])])
            B.poly(wall, [F.p(b, 0, 0), F.p(L, 0, 0), F.p(L, 0, rows[0][0]), F.p(b, 0, rows[0][0])])
            B.poly(wall, [F.p(door[0], 0, rows[0][0]), F.p(a, 0, rows[0][0]), F.p(a, 0, zt0), F.p(door[0], 0, zt0)]) if a > door[0] else None
            B.poly(wall, [F.p(b, 0, rows[0][0]), F.p(door[1], 0, rows[0][0]), F.p(door[1], 0, zt0), F.p(b, 0, zt0)]) if door[1] > b else None
            # door opening reaches 3.3; fill above it to band
            B.poly(wall, [F.p(a, 0, 3.3), F.p(b, 0, 3.3), F.p(b, 0, rows[1][0]), F.p(a, 0, rows[1][0])])
            B.poly(wall, [F.p(a, 0, zt0), F.p(a, 0, 3.3), F.p(a, 0, zt0)]) if False else None
            entrance(F, c)
        e = 0.04 if L > 1.0 else 0.0
        B.fbox("g_curb", F, -e, L + e, 0.0, 0.08, 0.0, 0.75 if door is None else 0.45)
        B.fbox(stone, F, -e, L + e, 0.0, 0.08, fg - 0.18, fg + 0.05)                       # belt course
        B.fbox(stone, F, -e, L + e, 0.0, 0.05, rows[-1][0] - 0.1, rows[-1][0])             # top-floor sill course
        # modillion cornice
        for d, za, zb_, m in ((0.06, He - 0.75, He - 0.4, cor), (0.12, He - 0.4, He - 0.3, cor),
                              (0.2, He - 0.3, He - 0.22, cor), (0.55, He - 0.22, He - 0.08, cor), (0.62, He - 0.08, He, cor)):
            B.fbox(m, F, -d * 0.0 - e, L + e, 0.0, d, za, zb_)
        s = 0.35
        while s < L - 0.3:
            B.fbox(PFX + "modil", F, s - 0.06, s + 0.06, 0.2, 0.5, He - 0.3, He - 0.22)
            s += 0.5
    # mitre the cornice corners: corner blocks at each vertex
    for p in P:
        B.box(cor, p[0] - 0.4, p[0] + 0.4, p[1] - 0.4, p[1] + 0.4, He - 0.22, He)

    # slate hip roof from an eave polygon pushed out to the cornice line
    rise = max(2.0, Ht - He - 0.2)
    Po = []
    for k in range(n):
        a, b, c = P[k - 1], P[k], P[(k + 1) % n]
        F1, _ = Frame.between(a, b); F2, _ = Frame.between(b, c)
        nx, ny = F1.n[0] + F2.n[0], F1.n[1] + F2.n[1]
        dot = F1.n[0] * nx + F1.n[1] * ny
        o = 0.6 / max(dot, 0.4)
        Po.append((b[0] + nx * o, b[1] + ny * o))
    def offset(Q, dd):
        R = []
        for k in range(len(Q)):
            a, b, c = Q[k - 1], Q[k], Q[(k + 1) % len(Q)]
            F1, _ = Frame.between(a, b); F2, _ = Frame.between(b, c)
            nx, ny = F1.n[0] + F2.n[0], F1.n[1] + F2.n[1]
            dot = F1.n[0] * nx + F1.n[1] * ny
            o = dd / max(dot, 0.5)
            R.append((b[0] + nx * o, b[1] + ny * o))
        return R
    t = 3.4; zr = He + t * math.tan(math.radians(52.0))
    Pi = offset(P, -(t - 0.6))
    for k in range(n):                                              # steep slate slopes (mansard-style hip)
        a, b = Po[k], Po[(k + 1) % n]; c, d = Pi[(k + 1) % n], Pi[k]
        B.poly("c_slate", [(a[0], a[1], He), (b[0], b[1], He), (c[0], c[1], zr), (d[0], d[1], zr)])
        B.box(cor, 0, 0, 0, 0, 0, 0) if False else None
    sc_site.cap(B, "c_slate", Pi, [], zr)                           # flat leaded deck behind the ridge
    for k in range(n):                                              # copper ridge roll along the deck edge
        a, b = Pi[k], Pi[(k + 1) % n]
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 0.3:
            B.beam("c_copper", (a[0], a[1], zr + 0.06), (b[0], b[1], zr + 0.06), w=0.16, h=0.12)
    import random
    rnd = random.Random(4386)
    for (i, F, L) in edges:
        if L > 8:
            Fo, Lo = Frame.between(Po[i], Po[(i + 1) % n])
            sc_site.dormers(B, Fo, Lo, He, t, wall, "brick", rnd, pitch=52.0)
    # chimneys near the ridge of the longest wings
    for (i, F, L) in long_edges[:4]:
        q = F.p(L / 2, -t + 0.2, 0)
        chimney_z = Ht
        sc_site.chimney(B, q[0], q[1], He + 2.0, chimney_z, wall, ang=math.atan2(F.t[1], F.t[0]))
