"""318-23: neo-Georgian three-storey brick hall south-east of the Yard (Harvard 1920s-30s Coolidge Shepley style).
Flemish-bond red brick, limestone trim, 12-over-12 sash windows with jack arches + keystones, granite water table,
limestone belt course, modillion/dentil cornice, slate hip roof with gabled dormers, end chimneys, white cupola,
classical entrance portico on the long front."""
from sc_lib import *
import sc_site

WALL = "c_brick2"
LIME = "c_lime"


def materials(M):
    M["b318_23_muntin"] = mat_paint("b318_23_muntin", (0.86, 0.85, 0.80), rough=0.4)
    M["b318_23_sash"] = mat_paint("b318_23_sash", (0.90, 0.89, 0.85), rough=0.4)
    M["b318_23_cornice"] = mat_paint("b318_23_cornice", (0.88, 0.87, 0.82), rough=0.5)
    M["b318_23_door"] = mat_paint("b318_23_door", (0.05, 0.09, 0.06), rough=0.35)
    M["b318_23_metal"] = mat_paint("b318_23_metal", (0.03, 0.03, 0.03), rough=0.5, metallic=0.6)


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _window(B, F, a, b, zb, zt, arch=True):
    d = 0.24
    for s_ in (a, b):
        B.poly(WALL, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(WALL, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly(LIME, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    t = 0.07; fm = "b318_23_sash"
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.06, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.06, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.06, zb, zt)
    zm = (zb + zt) / 2
    B.fbox(fm, F, a, b, -d, -d + 0.08, zm - 0.035, zm + 0.035)                       # meeting rail (upper sash proud)
    mm = "b318_23_muntin"
    w = b - a
    for k in (1, 2, 3):                                                                # 12-over-12: 4 lites wide, 3 high per sash
        s = a + w * k / 4
        B.fbox(mm, F, s - 0.014, s + 0.014, -d, -d + 0.035, zb, zt)
    for z0, z1 in ((zb, zm), (zm, zt)):
        for k in (1, 2):
            z = z0 + (z1 - z0) * k / 3
            B.fbox(mm, F, a, b, -d, -d + 0.035, z - 0.014, z + 0.014)
    B.fbox(LIME, F, a - 0.1, b + 0.1, -0.03, 0.07, zb - 0.11, zb)                       # stone sill
    B.fbox(LIME, F, a - 0.06, a, -0.03, 0.07, zb - 0.2, zb - 0.11); B.fbox(LIME, F, b, b + 0.06, -0.03, 0.07, zb - 0.2, zb - 0.11)
    if arch:                                                                            # splayed brick jack arch + stone keystone
        B.poly(WALL, [F.p(a - 0.18, 0.02, zt + 0.32), F.p(a, 0.02, zt), F.p(b, 0.02, zt), F.p(b + 0.18, 0.02, zt + 0.32)])
        B.fbox(WALL, F, a - 0.18, b + 0.18, 0.0, 0.02, zt, zt + 0.32)
        c = (a + b) / 2
        B.hexa(LIME, [F.p(c - 0.12, 0.0, zt - 0.05), F.p(c + 0.12, 0.0, zt - 0.05), F.p(c + 0.12, 0.06, zt - 0.05), F.p(c - 0.12, 0.06, zt - 0.05),
                      F.p(c - 0.17, 0.0, zt + 0.36), F.p(c + 0.17, 0.0, zt + 0.36), F.p(c + 0.17, 0.06, zt + 0.36), F.p(c - 0.17, 0.06, zt + 0.36)][::1])
    # shallow interior so glass is not see-through-dark void at grazing angles
    B.fbox("b318_23_door", F, a, b, -d - 0.5, -d - 0.45, zb, zt)


def _wall_with_openings(B, F, L, z0, z1, cols, zb, zt, arch=True):
    B.poly(WALL, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, zb), F.p(0, 0, zb)])
    B.poly(WALL, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, z1), F.p(0, 0, z1)])
    cur = 0.0
    for a, b in cols:
        if a > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
        _window(B, F, a, b, zb, zt, arch); cur = b
    if L > cur + 1e-3: B.poly(WALL, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])


def _plain(B, F, L, z0, z1):
    B.poly(WALL, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])


def _cornice(B, F, L, He):
    cm = "b318_23_cornice"
    B.fbox(cm, F, -0.05, L + 0.05, 0.0, 0.10, He - 0.75, He - 0.45)                    # architrave/frieze band
    B.fbox(cm, F, -0.10, L + 0.10, 0.0, 0.22, He - 0.45, He - 0.32)                    # bed moulding
    B.fbox(cm, F, -0.25, L + 0.25, 0.0, 0.62, He - 0.18, He + 0.02)                    # corona
    B.fbox(cm, F, -0.30, L + 0.30, 0.0, 0.72, He + 0.02, He + 0.12)                    # cymatium
    n = int(L / 0.6)
    for i in range(n):                                                                  # modillions
        s = (i + 0.5) * L / n
        B.fbox("b318_23_muntin", F, s - 0.07, s + 0.07, 0.2, 0.58, He - 0.32, He - 0.18)
    m = int(L / 0.2)
    for i in range(0, m, 1):                                                            # dentils
        s = (i + 0.5) * L / m
        B.fbox("b318_23_muntin", F, s - 0.05, s + 0.05, 0.08, 0.2, He - 0.6, He - 0.48)


def _portico(B, F, c, He):
    w = 7.6; d = 3.0; zc = 7.6
    for k in range(4):                                                                  # granite steps
        B.fbox("g_curb", F, c - w / 2 - 0.4 + 0.0, c + w / 2 + 0.4, 0.0, d + 1.2 - 0.35 * k, 0.16 * k, 0.16 * (k + 1))
    zf = 0.64
    for i in range(4):                                                                  # Ionic-ish columns
        s = c - w / 2 + 0.5 + i * (w - 1.0) / 3
        x, y, _ = F.p(s, d - 0.4, 0)
        B.box(LIME, x - 0.42, x + 0.42, y - 0.42, y + 0.42, zf, zf + 0.3)
        B.cyl("b318_23_cornice", x, y, 0.32, zf + 0.3, zc - 0.5, seg=20, r_top=0.27)
        B.box("b318_23_cornice", x - 0.38, x + 0.38, y - 0.38, y + 0.38, zc - 0.5, zc - 0.25)
    for s in (c - w / 2 + 0.1, c + w / 2 - 0.1):                                        # wall pilasters
        B.fbox("b318_23_cornice", F, s - 0.3, s + 0.3, 0.0, 0.15, zf, zc - 0.25)
    B.fbox("b318_23_cornice", F, c - w / 2 - 0.2, c + w / 2 + 0.2, 0.0, d + 0.1, zc - 0.25, zc + 0.45)   # entablature
    B.fbox("b318_23_cornice", F, c - w / 2 - 0.35, c + w / 2 + 0.35, 0.0, d + 0.25, zc + 0.45, zc + 0.6)
    zp = zc + 0.6; hp = 1.7                                                             # pediment
    L0, R0, T = F.p(c - w / 2 - 0.35, d + 0.25, zp), F.p(c + w / 2 + 0.35, d + 0.25, zp), F.p(c, d + 0.25, zp + hp)
    B.poly("b318_23_cornice", [L0, R0, T])
    for sg in (-1, 1):
        e = c + sg * (w / 2 + 0.45)
        B.hexa("c_slate", [F.p(e, d + 0.35, zp - 0.05), F.p(c, d + 0.35, zp + hp), F.p(c, 0.0, zp + hp), F.p(e, 0.0, zp - 0.05),
                           F.p(e, d + 0.35, zp + 0.12), F.p(c, d + 0.35, zp + hp + 0.17), F.p(c, 0.0, zp + hp + 0.17), F.p(e, 0.0, zp + 0.12)][::1] if sg < 0 else
               [F.p(c, d + 0.35, zp + hp), F.p(e, d + 0.35, zp - 0.05), F.p(e, 0.0, zp - 0.05), F.p(c, 0.0, zp + hp),
                F.p(c, d + 0.35, zp + hp + 0.17), F.p(e, d + 0.35, zp + 0.12), F.p(e, 0.0, zp + 0.12), F.p(c, 0.0, zp + hp + 0.17)])
    B.fbox("b318_23_cornice", F, c - w / 2, c + w / 2, 0.0, d, zc - 0.3, zc - 0.25)      # soffit
    # doorway: double panelled door, fanlight, surround
    dw = 1.9
    B.fbox("b318_23_door", F, c - dw / 2, c + dw / 2, -0.25, -0.2, zf, zf + 2.9)
    for s_ in (c - dw / 2, c + dw / 2):
        B.poly(WALL, [F.p(s_, 0, zf), F.p(s_, -0.25, zf), F.p(s_, -0.25, zf + 3.8), F.p(s_, 0, zf + 3.8)])
    B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.25, -0.2, zf + 2.95, zf + 3.8)
    for k in range(-3, 4):
        B.fbox("b318_23_muntin", F, c + k * 0.13 - 0.015, c + k * 0.13 + 0.015, -0.2, -0.17, zf + 2.95, zf + 3.8)
    for sg in (-1, 1):
        for zz in (zf + 0.3, zf + 1.6):
            B.fbox("b318_23_sash", F, c + sg * 0.12, c + sg * (dw / 2 - 0.12), -0.2, -0.16, zz, zz + 1.0)
    B.fbox("b318_23_metal", F, c - 0.05, c + 0.05, -0.2, -0.1, zf + 1.3, zf + 1.45)
    B.fbox("b318_23_cornice", F, c - dw / 2 - 0.3, c + dw / 2 + 0.3, 0.0, 0.14, zf, zf + 3.95)
    for i in range(6):                                                                  # lanterns
        pass
    return c - dw / 2 - 0.3, c + dw / 2 + 0.3


def _gable_dormer(B, F, c, He, t, pitch):
    tn = math.tan(math.radians(pitch)); setb = 0.8; w = 1.5
    zf = He + setb * tn; zt = zf + 1.6; q = min(t - 0.2, (zt + 0.8 - He) / tn)
    B.fbox("b318_23_cornice", F, c - w / 2, c + w / 2, -q, -setb, He + 0.2, zt)
    B.poly("c_glass", [F.p(c - 0.5, -setb + 0.02, zf + 0.2), F.p(c + 0.5, -setb + 0.02, zf + 0.2),
                        F.p(c + 0.5, -setb + 0.02, zt - 0.2), F.p(c - 0.5, -setb + 0.02, zt - 0.2)])
    for s in (c - 0.17, c + 0.17):
        B.fbox("b318_23_muntin", F, s - 0.015, s + 0.015, -setb, -setb + 0.04, zf + 0.2, zt - 0.2)
    B.fbox("b318_23_muntin", F, c - 0.5, c + 0.5, -setb, -setb + 0.04, (zf + zt) / 2 - 0.015, (zf + zt) / 2 + 0.015)
    B.fbox("b318_23_sash", F, c - 0.56, c + 0.56, -setb, -setb + 0.03, zf + 0.15, zt - 0.15)
    hp = 0.75
    B.poly("b318_23_cornice", [F.p(c - w / 2, -setb + 0.01, zt), F.p(c + w / 2, -setb + 0.01, zt), F.p(c, -setb + 0.01, zt + hp)])
    for sg in (-1, 1):
        e = c + sg * (w / 2 + 0.15)
        pts = [F.p(e, -setb + 0.15, zt - 0.08), F.p(c, -setb + 0.15, zt + hp), F.p(c, -q, zt + hp), F.p(e, -q, zt - 0.08)]
        if sg > 0: pts = [pts[1], pts[0], pts[3], pts[2]]
        B.hexa("c_slate", pts + [(p[0], p[1], p[2] + 0.1) for p in pts])


def _chimney(B, x, y, zb, zt, ang):
    c_, s_ = math.cos(ang), math.sin(ang)
    def R(hw, hd): return [(x + c_ * a - s_ * b, y + s_ * a + c_ * b) for a, b in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]
    P = R(1.1, 0.5); B.hexa(WALL, [(*p, zb) for p in P] + [(*p, zt) for p in P])
    Q = R(1.25, 0.65); B.hexa(LIME, [(*p, zt - 0.5) for p in Q] + [(*p, zt - 0.35) for p in Q])
    B.hexa(LIME, [(*p, zt) for p in Q] + [(*p, zt + 0.18) for p in Q])
    for k in (-0.6, 0.0, 0.6): B.cyl("c_terracotta", x + c_ * k, y + s_ * k, 0.13, zt + 0.18, zt + 0.6, seg=10)


def _cupola(B, x, y, z, ang):
    c_, s_ = math.cos(ang), math.sin(ang)
    def R(h): return [(x + c_ * a - s_ * b, y + s_ * a + c_ * b) for a, b in ((-h, -h), (h, -h), (h, h), (-h, h))]
    P = R(1.5); B.hexa("b318_23_cornice", [(*p, z - 1.0) for p in P] + [(*p, z + 0.8) for p in P])
    Q = R(1.7); B.hexa("b318_23_cornice", [(*p, z + 0.8) for p in Q] + [(*p, z + 1.0) for p in Q])
    P = R(1.15); B.hexa("c_glass", [(*p, z + 1.0) for p in P] + [(*p, z + 2.6) for p in P])
    for p in R(1.2): B.box("b318_23_cornice", p[0] - 0.13, p[0] + 0.13, p[1] - 0.13, p[1] + 0.13, z + 1.0, z + 2.6)
    for i in range(4):                                                                   # arched-opening mullions per face
        a0, a1 = R(1.18)[i], R(1.18)[(i + 1) % 4]
        for f in (0.5,):
            mx, my = a0[0] + (a1[0] - a0[0]) * f, a0[1] + (a1[1] - a0[1]) * f
            B.box("b318_23_muntin", mx - 0.05, mx + 0.05, my - 0.05, my + 0.05, z + 1.0, z + 2.6)
    Q = R(1.4); B.hexa("b318_23_cornice", [(*p, z + 2.6) for p in Q] + [(*p, z + 2.85) for p in Q])
    B.cyl("c_copper", x, y, 1.3, z + 2.85, z + 4.0, seg=24, r_top=0.12)
    B.cyl("c_gold", x, y, 0.15, z + 4.0, z + 4.3, seg=10, r_top=0.05)
    B.pipe("b318_23_metal", (x, y, z + 4.3), (x, y, z + 5.4), 0.025, seg=6)
    B.pipe("c_gold", (x - 0.45 * c_, y - 0.45 * s_, z + 5.1), (x + 0.45 * c_, y + 0.45 * s_, z + 5.1), 0.03, seg=6)


def build(B, r, P, He, Ht):
    P = _ccw(sc_site.simplify(r["p"], tol=0.6))
    n = len(P)
    bay, ww = 3.0, 1.2
    rows = [(0.0, 4.3, 1.25, 3.55), (4.3, 8.2, 5.1, 7.35), (8.2, He, 8.95, 10.9)]
    edges = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        F, L = Frame.between(a, b)
        if L > 0.05: edges.append((i, F, L))
    longest = max(edges, key=lambda e: e[2])
    # front = long edge facing west/north-west (towards the Yard)
    fronts = sorted(edges, key=lambda e: -e[2])[:2]
    front = min(fronts, key=lambda e: e[1].p(e[2] / 2, 0, 0)[0])
    for (i, F, L) in edges:
        if L < 3.5:
            _plain(B, F, L, 0.0, He)
            B.fbox("b318_23_cornice", F, -0.02, L + 0.02, 0.0, 0.3, He - 0.4, He)
            continue
        nb = int((L - 1.2) // bay)
        margin = (L - nb * bay) / 2
        cols = [(margin + k * bay + (bay - ww) / 2, margin + k * bay + (bay + ww) / 2) for k in range(nb)]
        door_span = None
        if (i, L) == (front[0], front[2]):
            c = L / 2
            for ri, (z0, z1, zb, zt) in enumerate(rows):
                cc = [ab for ab in cols if not (ri == 0 and ab[1] > c - 4.0 and ab[0] < c + 4.0)]
                if ri == 0:
                    # ground floor: wall with door void
                    B.poly(WALL, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, 0.64), F.p(0, 0, 0.64)])
                    dl, dr = c - 0.95, c + 0.95
                    B.poly(WALL, [F.p(dl, 0, 0.64 + 3.8), F.p(dr, 0, 0.64 + 3.8), F.p(dr, 0, z1), F.p(dl, 0, z1)])
                    left = [ab for ab in cc if ab[1] < c]; right = [ab for ab in cc if ab[0] > c]
                    # left part 0..dl
                    _wall_with_openings(B, F, dl, 0.64, z1, left, zb, zt)
                    # right part dr..L via shifted frame
                    F2 = Frame(*F.p(dr, 0, 0)[:2], F.t[0], F.t[1])
                    _wall_with_openings(B, F2, L - dr, 0.64, z1, [(a - dr, b - dr) for a, b in right], zb, zt)
                    _portico(B, F, c, He)
                else:
                    _wall_with_openings(B, F, L, z0, z1, cc, zb, zt, arch=(ri < 2))
        else:
            for ri, (z0, z1, zb, zt) in enumerate(rows):
                _wall_with_openings(B, F, L, z0, z1, cols, zb, zt, arch=(ri < 2))
        # granite water table, limestone belt course over ground floor, sill course at 3rd floor
        B.fbox("g_curb", F, -0.06, L + 0.06, 0.0, 0.09, 0.0, 0.64)
        B.fbox(LIME, F, -0.06, L + 0.06, 0.0, 0.08, 0.6, 0.72)
        B.fbox(LIME, F, -0.04, L + 0.04, 0.0, 0.10, 4.2, 4.55)
        B.fbox(LIME, F, -0.03, L + 0.03, 0.0, 0.05, 8.78, 8.86)
        # stone quoins at both ends
        for s0, s1 in ((0.0, 0.5), (L - 0.5, L)):
            z = 0.72; k = 0
            while z < He - 0.8:
                w_ = 0.5 if k % 2 == 0 else 0.32
                aa, bb = (s0, s0 + w_) if s0 == 0.0 else (L - w_, L)
                B.fbox(LIME, F, aa, bb, 0.0, 0.04, z, z + 0.34); z += 0.4; k += 1
        _cornice(B, F, L, He)
    # roof: hipped slate roof on the oriented bounding rectangle of the plan (long axis = longest wall)
    (i0, Fl, Ll) = longest
    ang = math.atan2(Fl.t[1], Fl.t[0])
    ux, uy = Fl.t; vx, vy = -uy, ux
    us = [p[0] * ux + p[1] * uy for p in P]; vs = [p[0] * vx + p[1] * vy for p in P]
    u0, u1, v0, v1 = min(us) - 0.3, max(us) + 0.3, min(vs) - 0.3, max(vs) + 0.3
    W = (u1 - u0); D = (v1 - v0)
    if D > W: u0, u1, v0, v1 = v0, v1, u0, u1; ux, uy, vx, vy = vx, vy, -ux, -uy; W, D = D, W; ang += math.pi / 2
    def X(u, v, z): return (u * ux + v * vx, u * uy + v * vy, z)
    zb = He + 0.12; rise = max(2.0, Ht - zb); t = D / 2; pitch = math.degrees(math.atan2(rise, t))
    zr = zb + rise; vm = (v0 + v1) / 2
    A, Bq, C, Dq = X(u0, v0, zb), X(u1, v0, zb), X(u1, v1, zb), X(u0, v1, zb)
    R0, R1 = X(u0 + t, vm, zr), X(u1 - t, vm, zr)
    for pts in ((A, Bq, R1, R0), (Bq, C, R1), (C, Dq, R0, R1), (Dq, A, R0)):
        B.poly("c_slate", list(pts))
        B.poly("c_slate", [(p[0], p[1], p[2] - 0.15) for p in pts][::-1])
    B.poly("c_slate", [A, Dq, C, Bq])
    cx, cy = (X((u0 + u1) / 2, vm, 0)[0], X((u0 + u1) / 2, vm, 0)[1])
    rl = (W - 2 * t) / 2
    B.beam("c_copper", X(u0 + t - 0.1, vm, zr + 0.06), X(u1 - t + 0.1, vm, zr + 0.06), w=0.32, h=0.14)
    for e0, e1 in ((A, R0), (Bq, R1), (C, R1), (Dq, R0)):                               # copper hip rolls
        B.beam("c_copper", (e0[0], e0[1], e0[2] + 0.06), (e1[0], e1[1], e1[2] + 0.06), w=0.22, h=0.1)
    class _F: pass
    Fl = _F(); Fl.t = (ux, uy)
    # dormers on the long sides
    for (i, F, L) in edges:
        if L < 15: continue
        nb = int((L - 1.2) // bay); margin = (L - nb * bay) / 2
        for k in range(nb):
            c = margin + k * bay + bay / 2
            if c < t + 1.5 or c > L - t - 1.5: continue
            if k % 2: continue
            if (i, L) == (front[0], front[2]) and abs(c - L / 2) < 3.5: continue
            _gable_dormer(B, F, c, He + 0.12, t, pitch)
    # end chimneys straddling the ridge, cupola in the middle
    for sg in (-1, 1):
        d_ = sg * max(rl - 2.5, 3.0)
        _chimney(B, cx + ux * d_, cy + uy * d_, He, zr + 1.4, ang)
    _cupola(B, cx, cy, zr, ang)
