"""553-4: Large neo-Georgian brick block across the Charles (Harvard Business School campus style).
Four storeys of red Flemish-bond brick on a granite water table, limestone belt course above the ground
floor, recessed 6/6 white sash windows with stone sills, flat-arch brick lintels with limestone keystones,
classical modillion cornice, brick parapet with limestone coping, pedimented entrances on the long fronts,
flat membrane roof with penthouses, AHUs and vents."""
from sc_lib import *
import math
import sc_site

PFX = "b553_4_"


def materials(M):
    M.update({
        PFX + "muntin": mat_paint("B553_4_Muntin_White", (0.74, 0.73, 0.69), rough=0.4, dirt=0.12),
        PFX + "modil": mat_paint("B553_4_Modillion", (0.70, 0.68, 0.62), rough=0.5, dirt=0.2),
        PFX + "roof": mat_membrane("B553_4_Roof"),
        PFX + "mech": mat_paint("B553_4_Mech", (0.42, 0.43, 0.42), rough=0.55, metallic=0.4, dirt=0.3),
        PFX + "door": mat_paint("B553_4_Door", (0.04, 0.06, 0.05), rough=0.3, dirt=0.08),
    })


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]                        # CCW so frame normal points outward
    n = len(P)
    wall = "c_brick1"; stone = "c_lime"; gran = "c_slate"; mu = PFX + "muntin"; trim = "c_trim"
    zp = He                                                    # roof deck / cornice top
    zpar = min(Ht, He + 1.6)
    floors = [0.0, 4.2, 7.9, 11.6]
    win_h = [2.5, 2.3, 2.3, 2.0]
    sill0 = [1.1, 0.95, 0.95, 0.95]

    def wall_face(F, L, z0, z1, voids):
        cuts = sorted(set([0.0, L] + [max(0, min(L, v[0])) for v in voids] + [max(0, min(L, v[1])) for v in voids]))
        for s0, s1 in zip(cuts[:-1], cuts[1:]):
            if s1 - s0 < 1e-4: continue
            hit = [v for v in voids if v[0] <= s0 + 1e-4 and v[1] >= s1 - 1e-4]
            spans = [(z0, z1)]
            for v in hit:
                new = []
                for (za, zb) in spans:
                    if v[3] <= za or v[2] >= zb: new.append((za, zb)); continue
                    if v[2] > za: new.append((za, v[2]))
                    if v[3] < zb: new.append((v[3], zb))
                spans = new
            for za, zb in spans:
                if zb - za > 1e-4:
                    B.poly(wall, [F.p(s0, 0, za), F.p(s1, 0, za), F.p(s1, 0, zb), F.p(s0, 0, zb)])

    def window(F, a, b, zb, zt, cols=3, rows=2):
        dep = 0.28
        # reveals
        B.poly(wall, [F.p(a, 0, zb), F.p(a, -dep, zb), F.p(a, -dep, zt), F.p(a, 0, zt)])
        B.poly(wall, [F.p(b, 0, zt), F.p(b, -dep, zt), F.p(b, -dep, zb), F.p(b, 0, zb)])
        B.poly(wall, [F.p(a, 0, zt), F.p(a, -dep, zt), F.p(b, -dep, zt), F.p(b, 0, zt)])
        B.poly(stone, [F.p(a, 0, zb), F.p(b, 0, zb), F.p(b, -dep, zb), F.p(a, -dep, zb)])
        B.poly("c_glass", [F.p(a, -dep, zb), F.p(b, -dep, zb), F.p(b, -dep, zt), F.p(a, -dep, zt)])
        t = 0.08; df = -dep + 0.07
        B.fbox(trim, F, a, a + t, -dep - 0.01, df, zb, zt); B.fbox(trim, F, b - t, b, -dep - 0.01, df, zb, zt)
        B.fbox(trim, F, a, b, -dep - 0.01, df, zb, zb + 0.1); B.fbox(trim, F, a, b, -dep - 0.01, df, zt - 0.08, zt)
        zm = (zb + zt) / 2
        B.fbox(trim, F, a, b, -dep, df + 0.03, zm - 0.04, zm + 0.04)          # meeting rail
        for k in range(1, cols):
            s = a + (b - a) * k / cols
            B.fbox(mu, F, s - 0.017, s + 0.017, -dep + 0.01, df - 0.01, zb + 0.1, zt - 0.08)
        for z0_, z1_ in ((zb + 0.1, zm - 0.04), (zm + 0.04, zt - 0.08)):
            for k in range(1, rows):
                z = z0_ + (z1_ - z0_) * k / rows
                B.fbox(mu, F, a, b, -dep + 0.01, df - 0.01, z - 0.016, z + 0.016)
        B.fbox(stone, F, a - 0.08, b + 0.08, 0.0, 0.07, zb - 0.13, zb)         # sill
        # flat-arch gauged brick lintel + keystone
        B.fbox("c_brick2", F, a - 0.12, b + 0.12, 0.0, 0.025, zt, zt + 0.34)
        c = (a + b) / 2
        B.fbox(stone, F, c - 0.13, c + 0.13, 0.0, 0.05, zt - 0.02, zt + 0.40)

    def door(F, a, b, zt):
        dep = 0.45
        B.poly(stone, [F.p(a, 0, 0), F.p(a, -dep, 0), F.p(a, -dep, zt), F.p(a, 0, zt)])
        B.poly(stone, [F.p(b, 0, zt), F.p(b, -dep, zt), F.p(b, -dep, 0), F.p(b, 0, 0)])
        B.poly(stone, [F.p(a, 0, zt), F.p(a, -dep, zt), F.p(b, -dep, zt), F.p(b, 0, zt)])
        zd = zt - 0.9
        c = (a + b) / 2
        B.fbox(PFX + "door", F, a, c - 0.01, -dep - 0.05, -dep, 0.15, zd)
        B.fbox(PFX + "door", F, c + 0.01, b, -dep - 0.05, -dep, 0.15, zd)
        for s in (a + 0.15, c + 0.15):                                          # raised panels
            for z0_, z1_ in ((0.4, 1.2), (1.4, zd - 0.2)):
                B.fbox(trim, F, s, s + (b - a) / 2 - 0.32, -dep, -dep + 0.03, z0_, z1_)
        B.poly("c_glass", [F.p(a, -dep, zd), F.p(b, -dep, zd), F.p(b, -dep, zt), F.p(a, -dep, zt)])  # transom
        B.fbox(trim, F, a, b, -dep - 0.02, -dep + 0.05, zd, zd + 0.1)
        for k in range(1, 5):
            s = a + (b - a) * k / 5
            B.fbox(mu, F, s - 0.02, s + 0.02, -dep + 0.01, -dep + 0.04, zd, zt)
        # pilasters + entablature + pediment
        for s in (a - 0.6, b + 0.05):
            B.fbox(stone, F, s, s + 0.55, 0.0, 0.18, 0.15, zt + 0.1)
            B.fbox(stone, F, s - 0.05, s + 0.6, 0.0, 0.24, 0.0, 0.5)
            B.fbox(stone, F, s - 0.05, s + 0.6, 0.0, 0.24, zt + 0.1, zt + 0.3)
        B.fbox(stone, F, a - 0.75, b + 0.75, 0.0, 0.3, zt + 0.3, zt + 0.9)
        B.fbox(stone, F, a - 0.85, b + 0.85, 0.0, 0.42, zt + 0.9, zt + 1.05)
        w = (b - a) / 2 + 0.85; zr = zt + 1.05; rise = 1.1
        for sgn in (-1, 1):
            p0 = F.p(c + sgn * w, 0.42, zr); p1 = F.p(c, 0.42, zr + rise)
            B.beam(stone, F.p(c + sgn * w, 0.21, zr + 0.08), F.p(c, 0.21, zr + rise + 0.08), w=0.42, h=0.18,
                   up=(0, 0, 1))
        B.poly(stone, [F.p(c - w, 0.15, zr), F.p(c + w, 0.15, zr), F.p(c, 0.15, zr + rise)])
        # granite steps
        for k in range(3):
            B.fbox(gran, F, a - 1.2 + 0.1 * k, b + 1.2 - 0.1 * k, 0.0, 1.5 - 0.4 * k, -0.45 + 0.15 * k, -0.30 + 0.15 * k + 0.15)

    # longest edges get entrances
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    entr = set(sorted(range(n), key=lambda i: -lens[i])[:3])

    for i in range(n):
        a_, b_ = P[i], P[(i + 1) % n]
        F, L = Frame.between(a_, b_)
        if L < 0.05: continue
        voids = []
        if L >= 2.6:
            nb = max(1, int((L - 1.0) // 3.3))
            bay = L / nb
            ww = min(1.35, bay * 0.45)
            dmid = (nb // 2) if i in entr and nb >= 3 else -1
            for k in range(nb):
                c = bay * (k + 0.5)
                if k == dmid:
                    dw = min(2.0, bay * 0.55)
                    door(F, c - dw / 2, c + dw / 2, 3.2)
                    voids.append((c - dw / 2, c + dw / 2, 0.0, 3.2))
                    fl = range(1, 4)
                else:
                    fl = range(4)
                for f in fl:
                    zb = floors[f] + sill0[f]; zt = zb + win_h[f]
                    window(F, c - ww / 2, c + ww / 2, zb, zt, cols=3, rows=3 if f < 3 else 2)
                    voids.append((c - ww / 2, c + ww / 2, zb, zt))
        wall_face(F, L, 0.0, zp, voids)
        # granite water table, belt course, cornice
        B.fbox(gran, F, -0.12, L + 0.12, 0.0, 0.12, -0.5, 0.75)
        B.fbox(stone, F, -0.06, L + 0.06, 0.0, 0.06, 0.75, 0.85)
        B.fbox(stone, F, -0.08, L + 0.08, 0.0, 0.10, floors[1] - 0.35, floors[1] - 0.05)
        B.fbox(stone, F, -0.10, L + 0.10, 0.0, 0.14, floors[1] - 0.05, floors[1] + 0.05)
        lay = [(0.06, zp - 0.75, zp - 0.4), (0.12, zp - 0.4, zp - 0.3), (0.18, zp - 0.3, zp - 0.22),
               (0.55, zp - 0.22, zp - 0.08), (0.62, zp - 0.08, zp + 0.02)]
        for d, za, zb in lay:
            B.fbox(trim, F, -d * 0.0, L, 0.0, d, za, zb)
        if L > 1.0:
            s = 0.3
            while s < L - 0.25:
                B.fbox(PFX + "modil", F, s - 0.06, s + 0.06, 0.18, 0.5, zp - 0.3, zp - 0.22)
                s += 0.5
        # parapet with coping
        B.fbox(wall, F, 0.0, L, -0.35, 0.0, zp + 0.02, zpar - 0.12)
        B.fbox(stone, F, -0.02, L + 0.02, -0.4, 0.05, zpar - 0.12, zpar)
        # quoin-like corner pilasters at long edges
        if L > 12:
            for s0 in (0.0, L - 0.6):
                z = 0.85
                k = 0
                while z + 0.3 < zp - 0.8:
                    ln = 0.6 if k % 2 == 0 else 0.35
                    ss = s0 if s0 == 0.0 else L - ln
                    B.fbox(stone, F, ss, ss + ln, 0.0, 0.035, z + 0.01, z + 0.29)
                    z += 0.3; k += 1

    # roof deck
    sc_site.cap(B, PFX + "roof", list(P), [], zp + 0.02)
    # rooftop mechanicals on interior points
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)

    def inside(x, y):
        c = False
        for i in range(n):
            (ax, ay), (bx, by) = P[i], P[(i + 1) % n]
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax: c = not c
        return c

    def deep(x, y, m):
        return all(inside(x + dx, y + dy) for dx in (-m, 0, m) for dy in (-m, 0, m))

    import random
    rnd = random.Random(5534)
    placed = []
    for _ in range(400):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1)
        if not deep(x, y, 7.0): continue
        if any(math.hypot(x - px, y - py) < 13 for px, py in placed): continue
        placed.append((x, y))
        kind = len(placed) % 3
        if kind == 0:   # brick penthouse
            w, d, h = 7.0, 5.0, 3.2
            B.box(wall, x - w / 2, x + w / 2, y - d / 2, y + d / 2, zp, zp + h)
            B.box(stone, x - w / 2 - 0.1, x + w / 2 + 0.1, y - d / 2 - 0.1, y + d / 2 + 0.1, zp + h, zp + h + 0.2)
        elif kind == 1:  # AHU
            w, d, h = 6.0, 2.6, 2.2
            B.box(PFX + "mech", x - w / 2, x + w / 2, y - d / 2, y + d / 2, zp, zp + h)
            for k in range(3):
                B.cyl(PFX + "mech", x - w / 3 + k * w / 3, y, 0.7, zp + h, zp + h + 0.4, seg=16)
        else:            # exhaust vents
            for k in range(4):
                B.cyl(PFX + "mech", x + (k % 2) * 1.6, y + (k // 2) * 1.6, 0.3, zp, zp + 1.4, seg=12)
        if len(placed) >= 12: break
