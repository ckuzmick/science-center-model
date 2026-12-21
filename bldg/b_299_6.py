"""299-6: Gund Hall, Harvard Graduate School of Design (John Andrews, 1972), Quincy St / Cambridge St.
Board-formed exposed concrete frame with projecting column fins, deep horizontal spandrels and recessed
ribbon glazing with aluminium mullions; ground-floor glazed entrance; flat concrete parapet roof carrying
the famous stepped "trays" of studio skylights (stepped glazed risers with sloped metal-and-glass roofs),
plus rooftop mechanical penthouses and ducts."""
from sc_lib import *
import sc_site

PFX = "b299_6_"
CON = PFX + "conc"
MUL = PFX + "mull"
GL = "c_glass"


def materials(M):
    M[CON] = mat_concrete(PFX + "conc", (0.36, 0.35, 0.32), joint_u=1.2, joint_v=0.6, rough=0.85, stain=0.45)
    M[MUL] = mat_paint(PFX + "mull", (0.10, 0.10, 0.10), rough=0.4, metallic=0.7, dirt=0.1)
    M[PFX + "roofmetal"] = mat_paint(PFX + "roofmetal", (0.42, 0.43, 0.44), rough=0.45, metallic=0.8, dirt=0.25)
    M[PFX + "interior"] = mat_flat(PFX + "interior", (0.06, 0.06, 0.055))
    M[PFX + "skylight"] = mat_glass(PFX + "skylight", tint=(0.60, 0.68, 0.70))


def _ccw(P):
    return P if sc_site.area(P) > 0 else P[::-1]


def _pip(x, y, P):
    c = False; n = len(P)
    for i in range(n):
        (x1, y1), (x2, y2) = P[i], P[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1: c = not c
    return c


def _band(B, F, L, z0, z1, m=CON):
    B.poly(m, [F.p(0, 0, z0), F.p(L, 0, z0), F.p(L, 0, z1), F.p(0, 0, z1)])


def _ribbon(B, F, L, zb, zt, rec=0.55):
    """Recessed ribbon window with reveals, mullions and interior backing."""
    for s_ in (0.0, L):
        B.poly(CON, [F.p(s_, 0, zb), F.p(s_, -rec, zb), F.p(s_, -rec, zt), F.p(s_, 0, zt)][::(1 if s_ == 0 else -1)])
    B.poly(CON, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, -rec, zt), F.p(0, -rec, zt)])     # soffit
    B.poly(CON, [F.p(0, 0, zb), F.p(0, -rec, zb), F.p(L, -rec, zb), F.p(L, 0, zb)])     # sill
    B.poly(GL, [F.p(0, -rec, zb), F.p(L, -rec, zb), F.p(L, -rec, zt), F.p(0, -rec, zt)])
    B.fbox(PFX + "interior", F, 0, L, -rec - 1.2, -rec - 1.15, zb, zt)
    n = max(1, int(round(L / 1.55)))
    for k in range(n + 1):
        s_ = L * k / n
        B.fbox(MUL, F, max(0, s_ - 0.04), min(L, s_ + 0.04), -rec - 0.02, -rec + 0.07, zb, zt)
    B.fbox(MUL, F, 0, L, -rec - 0.02, -rec + 0.06, zb, zb + 0.08)
    B.fbox(MUL, F, 0, L, -rec - 0.02, -rec + 0.06, zt - 0.08, zt)
    zt2 = zb + (zt - zb) * 0.78                                                        # transom
    B.fbox(MUL, F, 0, L, -rec - 0.02, -rec + 0.06, zt2 - 0.035, zt2 + 0.035)


def _wall(B, F, L, He, floors, entrance):
    if L < 3.5:
        _band(B, F, L, 0, He); B.fbox(CON, F, 0, L, 0, 0.25, He - 0.1, He + 1.0); return
    _band(B, F, L, 0, 0.5, "g_curb")
    z = 0.5
    for i, (zb, zt) in enumerate(floors):
        _band(B, F, L, z, zb); z = zt
        if i == 0 and entrance:                                                         # glazed lobby
            _ribbon(B, F, L, zb, zt, rec=1.6)
            c = L / 2
            B.fbox(MUL, F, c - 2.2, c + 2.2, -1.6, -1.5, zb, zb + 2.6)
            B.fbox(GL, F, c - 2.1, c + 2.1, -1.52, -1.48, zb, zb + 2.5)
            for sg in (-1, 1):
                B.fbox(MUL, F, c + sg * 0.03 - 0.03, c + sg * 0.03 + 0.03, -1.5, -1.42, zb, zb + 2.5)
                B.fbox(MUL, F, c + sg * 0.5 - 0.02, c + sg * 0.5 + 0.02, -1.42, -1.35, zb + 0.9, zb + 1.1)
            B.fbox(CON, F, c - 4.0, c + 4.0, 0, 1.8, zt - 0.15, zt + 0.25)                # canopy slab
            continue
        _ribbon(B, F, L, zb, zt)
    _band(B, F, L, z, He)
    # projecting column fins at the structural bay
    nb = max(1, int(round(L / 7.6)))
    for k in range(nb + 1):
        s_ = L * k / nb
        a, b = max(0.0, s_ - 0.35), min(L, s_ + 0.35)
        B.fbox(CON, F, a, b, 0, 0.32, 0.5, He + 0.3)
    # deep spandrel bands at each floor line
    for zb, zt in floors[1:]:
        B.fbox(CON, F, 0, L, 0, 0.12, zb - 1.0, zb)
    # parapet with coping
    B.fbox(CON, F, 0, L, -0.3, 0.12, He, He + 1.0)
    B.fbox(PFX + "roofmetal", F, -0.05, L + 0.05, -0.35, 0.17, He + 1.0, He + 1.06)


def build(B, r, P, He, Ht):
    P = _ccw([tuple(p) for p in P])
    n = len(P)
    nfl = 4
    fh = (He - 0.5) / nfl
    floors = [(0.5 + i * fh + 0.95, 0.5 + (i + 1) * fh - 0.25) for i in range(nfl)]
    floors[0] = (0.5 + 0.1, 0.5 + fh - 0.35)
    # longest edge gets the entrance
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    ent = max(range(n), key=lambda i: lens[i])
    for i in range(n):
        if lens[i] < 0.3: continue
        F, L = Frame.between(P[i], P[(i + 1) % n])
        _wall(B, F, L, He, floors, i == ent)
    sc_site.cap(B, "c_roofflat", P, [], He)

    # ---- stepped studio trays: principal axis via PCA
    cx = sum(p[0] for p in P) / n; cy = sum(p[1] for p in P) / n
    sxx = sum((p[0] - cx) ** 2 for p in P); syy = sum((p[1] - cy) ** 2 for p in P)
    sxy = sum((p[0] - cx) * (p[1] - cy) for p in P)
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    ux, uy = math.cos(ang), math.sin(ang); vx, vy = -uy, ux
    us = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in P]
    vs = [(p[0] - cx) * vx + (p[1] - cy) * vy for p in P]
    u0, u1, v0, v1 = min(us) + 6, max(us) - 6, min(vs) + 5, max(vs) - 5

    def W(u, v): return (cx + ux * u + vx * v, cy + uy * u + vy * v)

    def ok(a, b, c, d):
        return all(_pip(*W(u, v), P) for u in (a, (a + b) / 2, b) for v in (c, (c + d) / 2, d))
    for _ in range(40):
        if ok(u0, u1, v0, v1): break
        u0 += 1.0; u1 -= 1.0; v0 += 0.6; v1 -= 0.6
    if u1 - u0 > 10 and v1 - v0 > 6:
        ns = 5
        du = (u1 - u0) / ns
        for k in range(ns):
            a = u0 + k * du; b = a + du
            zr = He + 0.8 + (Ht - He - 0.8) * k / (ns - 1)      # riser bottom (previous tray)
            zt = He + 0.8 + (Ht - He - 0.8) * (k + 1) / ns + 0.0
            zt = max(zt, zr + 1.6)
            zlo = He
            pa0, pa1, pb0, pb1 = W(a, v0), W(a, v1), W(b, v0), W(b, v1)
            # glazed riser facing -u (low side) : outward normal -u
            Fr = Frame(pa1[0], pa1[1], pa0[0] - pa1[0], pa0[1] - pa1[1]); Lr = v1 - v0
            B.poly(CON, [Fr.p(0, 0, zlo), Fr.p(Lr, 0, zlo), Fr.p(Lr, 0, zr), Fr.p(0, 0, zr)])
            B.poly(GL, [Fr.p(0, 0, zr), Fr.p(Lr, 0, zr), Fr.p(Lr, 0, zt - 0.3), Fr.p(0, 0, zt - 0.3)])
            B.fbox(CON, Fr, 0, Lr, -0.2, 0.05, zt - 0.3, zt)
            B.fbox(PFX + "interior", Fr, 0, Lr, -1.5, -1.45, zr, zt - 0.3)
            nm = max(1, int(Lr / 1.8))
            for j in range(nm + 1):
                s_ = Lr * j / nm
                B.fbox(MUL, Fr, max(0, s_ - 0.04), min(Lr, s_ + 0.04), -0.02, 0.08, zr, zt - 0.3)
            B.fbox(MUL, Fr, 0, Lr, -0.02, 0.08, zr, zr + 0.1)
            # side walls (concrete) of the tray, +v side and -v side
            Fs1 = Frame(pa0[0], pa0[1], pb0[0] - pa0[0], pb0[1] - pa0[1])   # normal -v
            Fs2 = Frame(pb1[0], pb1[1], pa1[0] - pb1[0], pa1[1] - pb1[1])   # normal +v
            for Fs in (Fs1, Fs2):
                B.poly(CON, [Fs.p(0, 0, zlo), Fs.p(du, 0, zlo), Fs.p(du, 0, zt), Fs.p(0, 0, zt)])
                B.fbox(PFX + "roofmetal", Fs, 0, du, -0.05, 0.08, zt, zt + 0.06)
            # sloped roof of the tray: metal deck with long skylight strips, gently pitched to the low side
            zs = zt - 0.25
            roof = [(*W(a, v0), zt), (*W(b, v0), zs), (*W(b, v1), zs), (*W(a, v1), zt)]
            B.poly(PFX + "roofmetal", roof)
            nsk = max(2, int((v1 - v0) / 5.0))
            for j in range(nsk):
                c = v0 + (j + 0.5) * (v1 - v0) / nsk
                for (aa, bb) in ((a + 0.6, b - 0.6),):
                    q0 = W(aa, c - 0.9); q1 = W(bb, c - 0.9); q2 = W(bb, c + 0.9); q3 = W(aa, c + 0.9)
                    za = zt - 0.25 * (aa - a) / du + 0.04; zb_ = zt - 0.25 * (bb - a) / du + 0.04
                    B.poly(PFX + "skylight", [(*q0, za + 0.25), (*q1, zb_ + 0.25), (*q2, zb_ + 0.25), (*q3, za + 0.25)])
                    for (qa, qb) in ((q0, q3), (q1, q2)):
                        pass
                    for (p1, p2, z1_, z2_) in ((q0, q1, za, zb_), (q3, q2, za, zb_)):
                        B.poly(MUL, [(*p1, z1_), (*p2, z2_), (*p2, z2_ + 0.25), (*p1, z1_ + 0.25)])
        # high end closing wall at u1
        pe0, pe1 = W(u1, v0), W(u1, v1)
        Fe = Frame(pe0[0], pe0[1], pe1[0] - pe0[0], pe1[1] - pe0[1])
        B.poly(CON, [Fe.p(0, 0, He), Fe.p(v1 - v0, 0, He), Fe.p(v1 - v0, 0, Ht), Fe.p(0, 0, Ht)])
        # mechanical penthouses on the remaining low roof
        for (uu, vv, w, d, h) in ((u0 - 3.5, 0.0, 4.0, 6.0, 2.6), (u1 + 3.0, v0 + 2, 3.0, 4.0, 2.2)):
            x, y = W(uu, vv)
            if _pip(x, y, P):
                pts = [W(uu - w / 2, vv - d / 2), W(uu + w / 2, vv - d / 2), W(uu + w / 2, vv + d / 2), W(uu - w / 2, vv + d / 2)]
                B.prism(PFX + "roofmetal", pts, He, He + h)
                for t in range(6):
                    q = W(uu - w / 2 - 0.05, vv - d / 2 + 0.5 + t * (d - 1) / 5)
                    B.box(MUL, q[0] - 0.05, q[0] + 0.05, q[1] - 0.05, q[1] + 0.05, He + 0.4, He + h - 0.3)
    # duct runs along the parapet line
    for i in range(0, n, 3):
        a, b = P[i], P[(i + 1) % n]
        if lens[i] > 8:
            F, L = Frame.between(a, b)
            p1 = F.p(1.5, -1.5, He + 0.5); p2 = F.p(L - 1.5, -1.5, He + 0.5)
            B.pipe(PFX + "roofmetal", p1, p2, 0.3)
