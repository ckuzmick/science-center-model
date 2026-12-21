"""345-7: Sheraton Commander Hotel (1927), 16 Garden St facing Cambridge Common.
Six-storey Colonial Revival red-brick hotel: limestone ground storey with belt course, punched 6/6 sash windows
with stone sills and splayed keystone lintels, white modillion cornice, brick parapet with stone coping and
balustrade panels, white columned entrance portico with pediment, flat roof with brick penthouse and a white
octagonal cupola with copper dome and weathervane."""
from sc_lib import *
import math
import sc_site

PFX = "b345_7_"


def materials(M):
    M.update({
        PFX + "muntin": mat_paint("B345_7_Muntin", (0.74, 0.73, 0.70), rough=0.4, dirt=0.1),
        PFX + "modil": mat_paint("B345_7_Modillion", (0.70, 0.69, 0.65), rough=0.5, dirt=0.2),
        PFX + "bal": mat_paint("B345_7_Baluster", (0.72, 0.71, 0.67), rough=0.5, dirt=0.25),
        PFX + "door": mat_paint("B345_7_Door", (0.03, 0.05, 0.035), rough=0.3, dirt=0.08),
        PFX + "brass": mat_paint("B345_7_Brass", (0.55, 0.42, 0.18), rough=0.3, metallic=1.0, dirt=0.05),
        PFX + "awning": mat_paint("B345_7_Awning", (0.12, 0.03, 0.03), rough=0.8, dirt=0.1),
    })


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    n = len(P)
    wall, stone, trim, mu = "c_brick1", "c_lime", "c_trim", PFX + "muntin"
    zg = 4.4                                    # top of limestone ground storey
    nfl = 5
    fh = (He - 0.9 - zg) / nfl                  # upper floor height
    zpar = He + 1.1                             # parapet top

    # ---------------------------------------------------------------- helpers
    def wall_face(F, L, z0, z1, voids, m):
        cuts = sorted(set([0.0, L] + [v[0] for v in voids] + [v[1] for v in voids]))
        for s0, s1 in zip(cuts[:-1], cuts[1:]):
            if s1 - s0 < 1e-4: continue
            spans = [(z0, z1)]
            for v in voids:
                if not (v[0] <= s0 + 1e-4 and v[1] >= s1 - 1e-4): continue
                new = []
                for (za, zb) in spans:
                    if v[3] <= za or v[2] >= zb: new.append((za, zb)); continue
                    if v[2] > za: new.append((za, v[2]))
                    if v[3] < zb: new.append((v[3], zb))
                spans = new
            for za, zb in spans:
                if zb - za > 1e-4:
                    B.poly(m, [F.p(s0, 0, za), F.p(s1, 0, za), F.p(s1, 0, zb), F.p(s0, 0, zb)])

    def window(F, a, b, zb, zt, m, lintel=True, rows=3):
        d = 0.28
        for s_ in (a, b):
            B.poly(m, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)] if s_ == b else
                   [F.p(s_, 0, zt), F.p(s_, -d, zt), F.p(s_, -d, zb), F.p(s_, 0, zb)])
        B.poly(m, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
        B.poly(stone, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        t = 0.07; f0, f1 = -d - 0.01, -d + 0.06
        B.fbox(trim, F, a, b, f0, f1, zb, zb + t); B.fbox(trim, F, a, b, f0, f1, zt - t, zt)
        B.fbox(trim, F, a, a + t, f0, f1, zb, zt); B.fbox(trim, F, b - t, b, f0, f1, zb, zt)
        zm = (zb + zt) / 2
        B.fbox(trim, F, a, b, -d, -d + 0.08, zm - 0.035, zm + 0.035)          # meeting rail (upper sash proud)
        for k in (1, 2):                                                        # 3 lights wide
            s = a + (b - a) * k / 3
            B.fbox(mu, F, s - 0.016, s + 0.016, -d + 0.01, -d + 0.045, zb + t, zt - t)
        for lo, hi in ((zb + t, zm - 0.035), (zm + 0.035, zt - t)):            # 6/6 (or 9/9)
            for k in range(1, rows // 3 + 1 if rows > 3 else 2):
                z = lo + (hi - lo) * k / (2 if rows == 3 else 3)
                B.fbox(mu, F, a, b, -d + 0.01, -d + 0.045, z - 0.016, z + 0.016)
        B.fbox(stone, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.1, zb)          # stone sill
        if lintel:                                                               # splayed lintel + keystone
            B.prism(stone, [F.p(a - 0.18, 0, 0)[:2], F.p(b + 0.18, 0, 0)[:2], F.p(b + 0.18, 0.035, 0)[:2],
                            F.p(a - 0.18, 0.035, 0)[:2]][::-1], zt, zt + 0.32)
            B.fbox(stone, F, (a + b) / 2 - 0.12, (a + b) / 2 + 0.12, 0.0, 0.07, zt - 0.04, zt + 0.42)

    def bays(L, pitch=3.0, margin=1.2):
        k = int((L - 2 * margin) // pitch)
        if L < 3.0 or k < 1:
            return [L / 2] if L >= 2.4 else []
        k += 1
        sp = (L - 2 * margin) / (k - 1) if k > 1 else 0
        return [margin + i * sp for i in range(k)]

    # ---------------------------------------------------------------- main entrance edge = longest edge
    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    ient = max(range(n), key=lambda i: lens[i])

    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.3: continue
        cs = bays(L)
        ent = (i == ient)
        ec = L / 2
        if ent:                                                   # keep the entrance bay clear
            cs = [c for c in cs if abs(c - ec) > 2.6]
        # ---- ground storey (limestone), tall 9/9 windows
        gv = []
        for c in cs:
            gv.append((c - 0.75, c + 0.75, 1.1, 3.5))
        if ent: gv.append((ec - 1.0, ec + 1.0, 0.25, 3.2))
        wall_face(F, L, 0.0, zg, gv, stone)
        for (a, b, zb, zt) in gv:
            if ent and abs((a + b) / 2 - ec) < 0.01:
                continue
            window(F, a, b, zb, zt, stone, lintel=False, rows=9)
            B.fbox(stone, F, a - 0.25, b + 0.25, 0.0, 0.06, zt, zt + 0.5)          # flat stone head
        # rustication grooves + granite water table
        for zz in (1.0, 1.85, 2.7):
            B.fbox(stone, F, 0, L, 0.0, 0.03, zz - 0.05, zz)
        B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.08, 0.0, 0.6)
        B.fbox(stone, F, -0.1, L + 0.1, 0.0, 0.14, zg - 0.05, zg + 0.25)         # belt course
        B.fbox(stone, F, -0.1, L + 0.1, 0.0, 0.18, zg + 0.25, zg + 0.33)
        # ---- brick upper floors
        uv = []
        for f in range(nfl):
            z0 = zg + 0.33 + f * fh
            for c in cs + ([ec] if ent else []):
                uv.append((c - 0.6, c + 0.6, z0 + 0.75, z0 + 0.75 + min(1.8, fh - 1.25)))
        wall_face(F, L, zg + 0.33, He, uv, wall)
        for (a, b, zb, zt) in uv:
            window(F, a, b, zb, zt, wall)
        # sixth-floor sill course
        zs6 = zg + 0.33 + (nfl - 1) * fh + 0.62
        B.fbox(stone, F, -0.05, L + 0.05, 0.0, 0.08, zs6 - 0.1, zs6)
        # ---- modillion cornice
        for d, za, zb, m in ((0.06, He - 0.9, He - 0.55, trim), (0.12, He - 0.55, He - 0.45, trim),
                             (0.2, He - 0.45, He - 0.38, trim), (0.62, He - 0.38, He - 0.2, trim),
                             (0.7, He - 0.2, He - 0.1, trim)):
            B.fbox(m, F, -d, L + d, 0.0, d, za, zb)
        s = 0.3
        while s < L - 0.2:
            B.fbox(PFX + "modil", F, s - 0.06, s + 0.06, 0.2, 0.56, He - 0.45, He - 0.38)
            B.fbox(PFX + "modil", F, s - 0.06, s + 0.06, 0.12, 0.28, He - 0.55, He - 0.45)
            s += 0.45
        # ---- parapet: brick with stone coping and balustrade panels over the bays
        B.fbox(wall, F, 0.0, L, -0.35, 0.0, He - 0.1, zpar - 0.12)
        B.fbox(stone, F, -0.05, L + 0.05, -0.4, 0.06, zpar - 0.12, zpar)
        for c in cs:
            a, b = c - 0.9, c + 0.9
            B.fbox(stone, F, a, b, -0.02, 0.04, He + 0.02, He + 0.12)
            B.fbox(stone, F, a, b, -0.02, 0.04, zpar - 0.26, zpar - 0.16)
            k = 7
            for j in range(k):
                x = a + 0.13 + j * (b - a - 0.26) / (k - 1)
                p = F.p(x, 0.0, 0)
                B.cyl(PFX + "bal", p[0], p[1], 0.055, He + 0.12, zpar - 0.26, seg=8, r_top=0.04)
        # ---- entrance: portico with 4 Doric columns + pediment, panelled double door, awning lamps
        if ent:
            a, b, zb, zt = ec - 1.0, ec + 1.0, 0.25, 3.2
            d = 0.35
            B.poly(stone, [F.p(a, 0, zt), F.p(a, -d, zt), F.p(a, -d, zb), F.p(a, 0, zb)])
            B.poly(stone, [F.p(b, 0, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(b, 0, zt)])
            B.poly(stone, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
            B.poly("c_glass", [F.p(a, -d, 2.55), F.p(b, -d, 2.55), F.p(b, -d, zt), F.p(a, -d, zt)])
            B.fbox(PFX + "door", F, a, b, -d - 0.02, -d + 0.04, zb, 2.55)
            for h0, h1 in ((a + 0.1, ec - 0.05), (ec + 0.05, b - 0.1)):
                B.fbox("c_glass", F, h0 + 0.1, h1 - 0.1, -d + 0.04, -d + 0.05, 1.3, 2.4)
                B.fbox(PFX + "door", F, h0 + 0.1, h1 - 0.1, -d + 0.04, -d + 0.07, zb + 0.2, 1.15)
                B.fbox(PFX + "brass", F, (ec - 0.12 if h1 < ec else ec + 0.06), (ec - 0.06 if h1 < ec else ec + 0.12),
                       -d + 0.04, -d + 0.12, 1.0, 1.6)
            pd = 3.2                                                    # portico depth
            for k_, c in enumerate((ec - 2.4, ec - 1.3, ec + 1.3, ec + 2.4)):
                p = F.p(c, pd - 0.4, 0)
                B.box(stone, p[0] - 0.36, p[0] + 0.36, p[1] - 0.36, p[1] + 0.36, 0.25, 0.55)
                B.cyl(trim, p[0], p[1], 0.27, 0.55, 3.75, seg=20, r_top=0.23)
                B.box(trim, p[0] - 0.32, p[0] + 0.32, p[1] - 0.32, p[1] + 0.32, 3.75, 3.95)
                q = F.p(c, 0.05, 0)                                     # wall pilasters
                B.fbox(trim, F, c - 0.25, c + 0.25, 0.0, 0.12, 0.55, 3.95)
            B.fbox(stone, F, ec - 3.3, ec + 3.3, 0.0, pd + 0.5, 0.0, 0.08)          # steps
            B.fbox(stone, F, ec - 3.1, ec + 3.1, 0.0, pd + 0.1, 0.08, 0.17)
            B.fbox(stone, F, ec - 2.9, ec + 2.9, 0.0, pd - 0.1, 0.17, 0.25)
            B.fbox(trim, F, ec - 2.9, ec + 2.9, 0.0, pd, 3.95, 4.45)                # entablature
            B.fbox(trim, F, ec - 3.05, ec + 3.05, 0.0, pd + 0.15, 4.45, 4.6)
            sp = ec - 2.9
            while sp < ec + 2.9:                                                   # triglyphs
                B.fbox(PFX + "modil", F, sp, sp + 0.18, pd, pd + 0.04, 4.0, 4.4)
                sp += 0.7
            rise = 1.4
            for dd, mm in ((pd + 0.15, trim), (pd + 0.02, trim)):
                pass
            tri = [F.p(ec - 3.05, pd + 0.15, 4.6), F.p(ec + 3.05, pd + 0.15, 4.6), F.p(ec, pd + 0.15, 4.6 + rise)]
            B.poly(trim, tri)
            tri_b = [F.p(ec - 3.05, 0.0, 4.6), F.p(ec, 0.0, 4.6 + rise), F.p(ec + 3.05, 0.0, 4.6)]
            B.poly(trim, tri_b)
            for sg in (-1, 1):                                                     # raking slopes (copper)
                e0 = F.p(ec + sg * 3.2, pd + 0.25, 4.55); e1 = F.p(ec, pd + 0.25, 4.65 + rise)
                e2 = F.p(ec, -0.05, 4.65 + rise); e3 = F.p(ec + sg * 3.2, -0.05, 4.55)
                quad = [e0, e1, e2, e3] if sg < 0 else [e1, e0, e3, e2]
                B.poly("c_copper", quad)
                B.poly(trim, [e0, F.p(ec + sg * 3.2, pd + 0.25, 4.45), F.p(ec, pd + 0.25, 4.55 + rise), e1][::(1 if sg > 0 else -1)])
            B.fbox(trim, F, ec - 2.9, ec + 2.9, 0.0, pd, 3.94, 3.95)                # soffit
            for sg in (-1, 1):                                                     # lanterns
                p = F.p(ec + sg * 1.45, 0.25, 0)
                B.cyl(PFX + "brass", p[0], p[1], 0.12, 2.3, 2.75, seg=8)
                B.cyl("c_glass", p[0], p[1], 0.1, 2.35, 2.7, seg=8)

    # ---------------------------------------------------------------- roof
    sc_site.cap(B, "c_roofflat", P, [], He - 0.1)
    for i in range(n):                                          # inner parapet face
        F, L = Frame.between(P[i], P[(i + 1) % n])
    # penthouse + cupola, centred on footprint centroid, aligned to entrance edge
    A = sc_site.area(P)
    cx = sum((P[i][0] + P[(i + 1) % n][0]) * (P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1]) for i in range(n)) / (6 * A)
    cy = sum((P[i][1] + P[(i + 1) % n][1]) * (P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1]) for i in range(n)) / (6 * A)
    a_, b_ = P[ient], P[(ient + 1) % n]
    ux, uy = (b_[0] - a_[0]) / lens[ient], (b_[1] - a_[1]) / lens[ient]
    vx, vy = -uy, ux
    W = lambda u, v: (cx + u * ux + v * vx, cy + u * uy + v * vy)
    hw, hd = 7.0, 4.5
    ph = He + 4.2
    R = [W(-hw, -hd), W(hw, -hd), W(hw, hd), W(-hw, hd)]
    for k in range(4):
        F, L = Frame.between(R[k], R[(k + 1) % 4])
        vv = [(c - 0.5, c + 0.5, He + 1.2, He + 2.9) for c in bays(L, 3.2, 1.6)]
        wall_face(F, L, He - 0.1, ph, vv, wall)
        for (a, b, zb, zt) in vv:
            window(F, a, b, zb, zt, wall)
        B.fbox(trim, F, -0.3, L + 0.3, 0.0, 0.3, ph - 0.35, ph)
        B.fbox(stone, F, -0.05, L + 0.05, -0.2, 0.05, ph, ph + 0.5)
    sc_site.cap(B, "c_roofflat", R, [], ph + 0.3)
    # rooftop mechanicals
    for (u, v) in ((-hw - 5, 2), (hw + 4, -3)):
        p = W(u, v)
        B.box("unit", p[0] - 1.3, p[0] + 1.3, p[1] - 0.9, p[1] + 0.9, He - 0.1, He + 1.6)
        B.box("louver", p[0] - 1.32, p[0] + 1.32, p[1] - 0.92, p[1] + 0.92, He + 0.3, He + 1.2)
    # octagonal cupola: base, arched-louvre drum, entablature, copper dome, finial
    rb, zb0 = 2.4, ph + 0.3
    zd0 = zb0 + 2.2
    zd1 = zd0 + 3.0
    oct8 = lambda rr, ang0=math.pi / 8: [(cx + rr * math.cos(ang0 + math.radians(15.5) + k * math.pi / 4),
                                         cy + rr * math.sin(ang0 + math.radians(15.5) + k * math.pi / 4)) for k in range(8)]
    B.prism(trim, oct8(rb), zb0, zd0, top=True)
    B.prism(trim, oct8(rb + 0.15), zd0 - 0.2, zd0, top=True)
    B.prism(trim, oct8(rb - 0.35), zd0, zd1)
    O = oct8(rb - 0.35)
    for k in range(8):                                            # louvred arched openings + corner pilasters
        F, L = Frame.between(O[k], O[(k + 1) % 8])
        B.fbox("louver", F, 0.3, L - 0.3, 0.0, 0.03, zd0 + 0.3, zd1 - 0.6)
        for j in range(8):
            z = zd0 + 0.4 + j * 0.25
            B.fbox(PFX + "bal", F, 0.32, L - 0.32, 0.02, 0.08, z, z + 0.06)
        B.fbox(trim, F, -0.08, 0.18, 0.0, 0.1, zd0, zd1)
    B.prism(trim, oct8(rb - 0.1), zd1, zd1 + 0.5)
    B.prism(trim, oct8(rb), zd1 + 0.5, zd1 + 0.65)
    zt = Ht - 1.8
    rings = 7
    for j in range(rings):                                        # ogee-ish copper dome
        t0, t1 = j / rings, (j + 1) / rings
        r0 = (rb - 0.2) * math.cos(t0 * math.pi / 2) ** 0.8 + 0.08
        r1 = (rb - 0.2) * math.cos(t1 * math.pi / 2) ** 0.8 + 0.08
        z0 = zd1 + 0.65 + (zt - zd1 - 0.65) * math.sin(t0 * math.pi / 2)
        z1 = zd1 + 0.65 + (zt - zd1 - 0.65) * math.sin(t1 * math.pi / 2)
        B.cyl("c_copper", cx, cy, r0, z0, z1, seg=16, r_top=r1, cap=(j == rings - 1))
    B.cyl(PFX + "brass", cx, cy, 0.12, zt, zt + 0.25, seg=10)
    B.cyl(PFX + "brass", cx, cy, 0.03, zt + 0.25, Ht - 0.3, seg=6)
    B.cyl(PFX + "brass", cx, cy, 0.14, Ht - 0.95, Ht - 0.7, seg=10)
    B.pipe(PFX + "brass", (cx - 0.6, cy, Ht - 0.4), (cx + 0.6, cy, Ht - 0.4), 0.03)   # weathervane arrow
    B.box(PFX + "brass", cx + 0.3, cx + 0.62, cy - 0.01, cy + 0.01, Ht - 0.55, Ht - 0.25)
