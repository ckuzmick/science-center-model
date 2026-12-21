"""318-35: Neo-Georgian brick residence hall south of Mass Ave (Randolph Hall / Adams House block, Bow & Plympton Sts).
Red Harvard brick, limestone water table + belt course, 12-over-12 sash with splayed stone lintels & keystones,
white modillion cornice, slate hip roof with pedimented dormers and tall chimneys, pedimented entrances."""
from sc_lib import *
import math, random
import sc_site

K = "b318_35_"

def materials(M):
    M[K + "mullion"] = mat_paint("B318_35_Muntin_White", (0.72, 0.71, 0.67), rough=0.4, dirt=0.12)
    M[K + "modillion"] = mat_paint("B318_35_Modillion", (0.70, 0.69, 0.65), rough=0.45, dirt=0.2)
    M[K + "quoin"] = mat_pbr("B318_35_Quoin_Lime", "white_plaster_02", 1.5, (0.55, 0.52, 0.46), sat=0.5, streak=0.4, ao=0.5, ao_dist=0.3, mottle=0.12)

WALL = "c_brick1"
FLOORS = (0.9, 4.4, 8.0)        # sill-level floor bases: ground (raised basement), 2nd, 3rd
WH = 2.15; WW = 1.05; BAY = 3.0

def window(B, F, a, b, zb, zt):
    d = 0.24
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; f = "c_trim"
    B.fbox(f, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t); B.fbox(f, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(f, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt); B.fbox(f, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(f, F, a, b, -d + 0.01, -d + 0.07, zm - 0.035, zm + 0.035)          # meeting rail (upper sash proud)
    m = K + "mullion"
    for k in (1, 2):                                                          # 6-over-6 muntins: 2 verticals, 1 horizontal per sash
        s = a + (b - a) * k / 3
        B.fbox(m, F, s - 0.015, s + 0.015, -d, -d + 0.04, zb, zt)
    for zz in ((zb + zm) / 2, (zm + zt) / 2):
        B.fbox(m, F, a, b, -d, -d + 0.04, zz - 0.015, zz + 0.015)
    B.fbox("c_lime", F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.1, zb)          # stone sill
    # splayed flat-arch lintel with keystone
    B.poly("c_lime", [F.p(a - 0.22, 0.02, zt + 0.34), F.p(a, 0.02, zt), F.p(b, 0.02, zt), F.p(b + 0.22, 0.02, zt + 0.34)])
    B.poly("c_lime", [F.p(a - 0.22, 0.0, zt + 0.34), F.p(a - 0.22, 0.02, zt + 0.34), F.p(b + 0.22, 0.02, zt + 0.34), F.p(b + 0.22, 0.0, zt + 0.34)])
    c = (a + b) / 2
    B.fbox(K + "quoin", F, c - 0.11, c + 0.11, 0.0, 0.06, zt - 0.04, zt + 0.42)

def entrance(B, F, c):
    dw = 1.5
    B.fbox(WALL, F, c - 1.4, c + 1.4, -0.05, 0.0, 0.0, 0.01)
    B.fbox("c_door", F, c - dw / 2, c + dw / 2, -0.25, -0.18, 0.9, 3.4)
    for s_ in (c - dw / 2, c + dw / 2):
        B.poly(WALL, [F.p(s_, 0, 0.9), F.p(s_, -0.25, 0.9), F.p(s_, -0.25, 4.0), F.p(s_, 0, 4.0)])
    B.poly(WALL, [F.p(c - dw / 2, 0, 4.0), F.p(c + dw / 2, 0, 4.0), F.p(c + dw / 2, -0.25, 4.0), F.p(c - dw / 2, -0.25, 4.0)])
    B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.24, -0.2, 3.45, 4.0)               # transom
    for k in range(1, 4): B.fbox(K + "mullion", F, c - dw / 2 + dw * k / 4 - 0.015, c - dw / 2 + dw * k / 4 + 0.015, -0.2, -0.17, 3.45, 4.0)
    for k in range(2):                                                                  # door panels
        for j in range(2):
            s0 = c - dw / 2 + 0.12 + k * dw / 2; z0 = 1.05 + j * 1.15
            B.fbox("c_door", F, s0, s0 + dw / 2 - 0.24, -0.18, -0.15, z0, z0 + 0.95)
    for s_ in (c - dw / 2 - 0.55, c + dw / 2 + 0.25):                                   # pilasters
        B.fbox("c_white", F, s_, s_ + 0.3, 0.0, 0.18, 0.9, 4.2)
        B.fbox("c_white", F, s_ - 0.05, s_ + 0.35, 0.0, 0.24, 4.05, 4.25)
    B.fbox("c_white", F, c - dw / 2 - 0.7, c + dw / 2 + 0.7, 0.0, 0.32, 4.25, 4.75)   # entablature
    w = dw / 2 + 0.8
    B.hexa("c_white", [F.p(c - w, 0.0, 4.75), F.p(c + w, 0.0, 4.75), F.p(c + w, 0.4, 4.75), F.p(c - w, 0.4, 4.75),
                       F.p(c - 0.01, 0.0, 5.55), F.p(c + 0.01, 0.0, 5.55), F.p(c + 0.01, 0.4, 5.55), F.p(c - 0.01, 0.4, 5.55)])
    for k in range(4):                                                                  # granite steps
        B.fbox("g_curb", F, c - dw / 2 - 0.9, c + dw / 2 + 0.9, 0.0, 0.32 * (4 - k) + 0.3, 0.225 * k, 0.225 * (k + 1))
    for sd in (-1, 1):                                                                  # iron handrails
        s_ = c + sd * (dw / 2 + 0.75)
        B.pipe("g_fence", F.p(s_, 1.6, 0.95), F.p(s_, 0.3, 1.85), 0.025)
        B.pipe("g_fence", F.p(s_, 1.6, 0.0), F.p(s_, 1.6, 0.95), 0.025)

def wall_run(B, F, L, He, rnd, door):
    n = int((L - 1.0) // BAY)
    if n < 1:
        B.poly(WALL, [F.p(0, 0, 0), F.p(L, 0, 0), F.p(L, 0, He), F.p(0, 0, He)])
        return
    m0 = (L - n * BAY) / 2
    dbay = n // 2 if door else None
    rows = [(z, z + WH) for z in FLOORS]
    cols = {}
    for ri, (zb, zt) in enumerate(rows):
        cols[ri] = [(m0 + i * BAY + (BAY - WW) / 2, m0 + i * BAY + (BAY + WW) / 2) for i in range(n) if not (ri == 0 and i == dbay)]
    zs = [0.0]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):
        B.poly(WALL, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for ri, (zb, zt) in enumerate(rows):
        cur = 0.0
        for a, b in cols[ri]:
            B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            window(B, F, a, b, zb, zt); cur = b
        B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if dbay is not None:
        entrance(B, F, m0 + dbay * BAY + BAY / 2)
    for i in range(n):                                                         # basement areaway grilles under ground-floor windows
        if i == dbay: continue
        a = m0 + i * BAY + (BAY - WW) / 2
        B.fbox("louver", F, a, a + WW, -0.05, 0.01, 0.2, 0.6)
    B.fbox("c_lime", F, -0.05, L + 0.05, 0.0, 0.09, 0.0, 0.75)                 # limestone water table
    B.fbox("c_lime", F, -0.04, L + 0.04, 0.0, 0.08, 0.75, 0.85)
    B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.06, 3.75, 4.05)                # belt course above ground floor
    # quoins at wall ends
    for s0, s1 in ((0.0, 0.0), (L, L)):
        z = 0.85; k = 0
        while z < He - 1.0:
            w_ = 0.55 if k % 2 == 0 else 0.35
            if s0 == 0.0: B.fbox(K + "quoin", F, 0.0, w_, 0.0, 0.035, z, z + 0.3)
            else: B.fbox(K + "quoin", F, L - w_, L, 0.0, 0.035, z, z + 0.3)
            z += 0.34; k += 1
    # modillion cornice
    B.fbox("c_white", F, -0.1, L + 0.1, 0.0, 0.25, He - 0.55, He - 0.3)
    B.fbox("c_white", F, -0.25, L + 0.25, 0.0, 0.6, He - 0.12, He + 0.05)
    B.fbox("c_white", F, -0.3, L + 0.3, 0.0, 0.7, He + 0.05, He + 0.15)
    s = 0.3
    while s < L - 0.3:
        B.fbox(K + "modillion", F, s - 0.06, s + 0.06, 0.25, 0.55, He - 0.3, He - 0.12); s += 0.6

def roof(B, P, z, rise, pitch):
    """Hipped roof with flat top: miter-offset the CCW eave ring inward by t and raise it."""
    per = sum(math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) for i in range(len(P)))
    t = min(0.9 * abs(sc_site.area(P)) / per, rise / math.tan(math.radians(pitch)))
    n = len(P); Q = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        l1 = math.hypot(b[0] - a[0], b[1] - a[1]); l2 = math.hypot(c[0] - b[0], c[1] - b[1])
        n1 = (-(b[1] - a[1]) / l1, (b[0] - a[0]) / l1); n2 = (-(c[1] - b[1]) / l2, (c[0] - b[0]) / l2)   # inward (left) normals
        mx, my = n1[0] + n2[0], n1[1] + n2[1]; dd = mx * n1[0] + my * n1[1]
        k = t / max(dd, 0.35)
        Q.append((b[0] + mx * k, b[1] + my * k))
    zt = z + t * math.tan(math.radians(pitch))
    for i in range(n):
        B.poly("c_slate", [(P[i - 1][0], P[i - 1][1], z), (P[i][0], P[i][1], z), (Q[i][0], Q[i][1], zt), (Q[i - 1][0], Q[i - 1][1], zt)])
    sc_site.cap(B, "c_roofflat", Q, [], zt)
    for i in range(n): B.pipe("c_copper", (*Q[i - 1], zt), (*Q[i], zt), 0.06, seg=6)
    return t

def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    rnd = random.Random("318-35")
    rise = max(1.5, Ht - He); pitch = 50.0
    t = roof(B, P, He + 0.15, rise, pitch)
    if not t: sc_site.cap(B, "c_roofflat", P, [], He)
    # soffit under cornice overhang
    lens = [math.hypot(P[(i + 1) % len(P)][0] - P[i][0], P[(i + 1) % len(P)][1] - P[i][1]) for i in range(len(P))]
    order = sorted(range(len(P)), key=lambda i: -lens[i])
    doors = set(order[:3])
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        F, L = Frame.between(a, b)
        if L < 0.3: continue
        wall_run(B, F, L, He, rnd, i in doors and L > 9)
        if t and L > 7:                                                        # pedimented dormers
            tn = math.tan(math.radians(pitch)); setb = 0.9
            n = int((L - 3) // BAY)
            for k in range(n):
                if k % 2: continue
                c = (L - n * BAY) / 2 + k * BAY + BAY / 2; w = 1.4
                zf = He + 0.15 + setb * tn; zt = zf + 1.5; q = min(t - 0.1, (zt + 0.6 - He) / tn)
                if q <= setb + 0.2: continue
                B.fbox("c_white", F, c - w / 2, c + w / 2, -q, -setb, He, zt)
                B.poly("c_glass", [F.p(c - w / 2 + 0.2, -setb + 0.02, zf + 0.15), F.p(c + w / 2 - 0.2, -setb + 0.02, zf + 0.15),
                                   F.p(c + w / 2 - 0.2, -setb + 0.02, zt - 0.15), F.p(c - w / 2 + 0.2, -setb + 0.02, zt - 0.15)])
                for kk in (1, 2):
                    s_ = c - w / 2 + 0.2 + (w - 0.4) * kk / 3
                    B.fbox(K + "mullion", F, s_ - 0.015, s_ + 0.015, -setb, -setb + 0.04, zf + 0.15, zt - 0.15)
                B.fbox(K + "mullion", F, c - w / 2 + 0.2, c + w / 2 - 0.2, -setb, -setb + 0.04, (zf + zt) / 2 - 0.02, (zf + zt) / 2 + 0.02)
                ww = w / 2 + 0.15                                              # gable pediment + ridge roof
                B.hexa("c_white", [F.p(c - ww, -setb + 0.1, zt), F.p(c + ww, -setb + 0.1, zt), F.p(c + ww, -setb - 0.05, zt), F.p(c - ww, -setb - 0.05, zt),
                                   F.p(c - 0.01, -setb + 0.1, zt + 0.6), F.p(c + 0.01, -setb + 0.1, zt + 0.6), F.p(c + 0.01, -setb - 0.05, zt + 0.6), F.p(c - 0.01, -setb - 0.05, zt + 0.6)])
                B.poly("c_slate", [F.p(c - ww, -setb + 0.1, zt), F.p(c, -setb + 0.1, zt + 0.62), F.p(c, -q, zt + 0.62), F.p(c - ww, -q, zt)])
                B.poly("c_slate", [F.p(c, -setb + 0.1, zt + 0.62), F.p(c + ww, -setb + 0.1, zt), F.p(c + ww, -q, zt), F.p(c, -q, zt + 0.62)])
                B.fbox(K + "mullion", F, c - ww, c + ww, -setb - 0.05, -setb + 0.12, zt - 0.08, zt)
    # tall end chimneys on the inset ridge line (pull towards centroid)
    cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
    for i in order[:4]:
        a, b = P[i], P[(i + 1) % len(P)]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        L = lens[i]; nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
        x, y = mx - nx * (t * 0.85 if t else 3), my - ny * (t * 0.85 if t else 3)
        sc_site.chimney(B, x, y, He, Ht + 1.6, WALL, math.atan2(b[1] - a[1], b[0] - a[0]))
