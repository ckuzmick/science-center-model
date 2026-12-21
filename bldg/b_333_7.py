"""333-7: Adams House, Randolph Hall (Bow St / Plympton St, 1897) - Gold Coast Georgian-Revival red-brick
dormitory with a rounded corner tower.  Brick walls with granite water table and limestone belt courses,
recessed 6/6 sash windows with stone sills and splayed keystone lintels, arched entrance doorways,
modillion cornice, slate hip roof with dormers and chimneys, conical slate cap on the round tower."""
from sc_lib import *
import math
import sc_site

PFX = "b333_7_"


def materials(M):
    M.update({
        PFX + "muntin": mat_paint("B333_7_Muntin", (0.78, 0.77, 0.73), rough=0.4, dirt=0.1),
        PFX + "modil": mat_paint("B333_7_Modillion", (0.74, 0.73, 0.69), rough=0.5, dirt=0.2),
        PFX + "door": mat_paint("B333_7_Door", (0.05, 0.08, 0.05), rough=0.35, dirt=0.08),
        PFX + "brass": mat_paint("B333_7_Brass", (0.55, 0.42, 0.18), rough=0.3, metallic=1.0, dirt=0.05),
    })


def build(B, r, P, He, Ht):
    P = [tuple(p) for p in P]
    if sc_site.area(P) < 0: P = P[::-1]
    n = len(P)
    wall, stone, trim, mu = "c_brick2", "c_lime", "c_trim", PFX + "muntin"
    zg = 0.9; nfl = 4; fh = (He - 0.7 - zg) / nfl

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

    def window(F, a, b, zb, zt, lintel=True):
        d = 0.26
        B.poly(wall, [F.p(a, 0, zt), F.p(a, -d, zt), F.p(a, -d, zb), F.p(a, 0, zb)])
        B.poly(wall, [F.p(b, 0, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(b, 0, zt)])
        B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
        B.poly(stone, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
        t = 0.07; f0, f1 = -d - 0.01, -d + 0.06
        B.fbox(trim, F, a, b, f0, f1, zb, zb + t); B.fbox(trim, F, a, b, f0, f1, zt - t, zt)
        B.fbox(trim, F, a, a + t, f0, f1, zb, zt); B.fbox(trim, F, b - t, b, f0, f1, zb, zt)
        zm = (zb + zt) / 2
        B.fbox(trim, F, a, b, -d, -d + 0.08, zm - 0.035, zm + 0.035)
        for k in (1, 2):
            s = a + (b - a) * k / 3
            B.fbox(mu, F, s - 0.016, s + 0.016, -d + 0.01, -d + 0.045, zb + t, zt - t)
        for lo, hi in ((zb + t, zm - 0.035), (zm + 0.035, zt - t)):
            z = (lo + hi) / 2
            B.fbox(mu, F, a, b, -d + 0.01, -d + 0.045, z - 0.016, z + 0.016)
        B.fbox(stone, F, a - 0.1, b + 0.1, -0.02, 0.07, zb - 0.1, zb)
        if lintel:
            B.fbox(stone, F, a - 0.16, b + 0.16, 0.0, 0.04, zt, zt + 0.3)
            B.fbox(stone, F, (a + b) / 2 - 0.11, (a + b) / 2 + 0.11, 0.0, 0.07, zt - 0.04, zt + 0.38)

    def bays(L, pitch=2.7, margin=1.0):
        if L < 1.7: return []
        if L < 2 * margin + 1.2: return [L / 2]
        k = int((L - 2 * margin) // pitch) + 1
        sp = (L - 2 * margin) / (k - 1) if k > 1 else 0
        return [margin + i * sp for i in range(k)] if k > 1 else [L / 2]

    lens = [math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)]
    long_edges = sorted(range(n), key=lambda i: -lens[i])[:3]

    for i in range(n):
        F, L = Frame.between(P[i], P[(i + 1) % n])
        if L < 0.05: continue
        cs = bays(L)
        ent = i in long_edges[:2] and L > 12
        ec = L / 2
        if ent: cs = [c for c in cs if abs(c - ec) > 1.6]
        voids = []
        for f in range(nfl):
            z0 = zg + f * fh
            zb = z0 + 0.85; zt = z0 + fh - 0.45
            for c in cs: voids.append((c - 0.55, c + 0.55, zb, zt))
            if ent and f > 0: voids.append((ec - 0.55, ec + 0.55, zb, zt))
        if ent: voids.append((ec - 0.8, ec + 0.8, 0.3, 3.0))
        B.fbox(wall, F, 0, L, -0.02, 0.0, 0.0, 0.0001) if False else None
        wall_face(F, L, 0.0, He, voids, wall)
        for (a, b, zb, zt) in voids:
            if ent and zb < 0.5: continue
            window(F, a, b, zb, zt)
        # water table, belt courses
        B.fbox("g_curb", F, -0.05, L + 0.05, 0.0, 0.09, 0.0, zg)
        B.fbox(stone, F, -0.05, L + 0.05, 0.0, 0.12, zg - 0.08, zg + 0.08)
        zb1 = zg + fh
        B.fbox(stone, F, -0.03, L + 0.03, 0.0, 0.07, zb1 - 0.05, zb1 + 0.15)
        zb3 = zg + 3 * fh + 0.85 - 0.1
        B.fbox(stone, F, -0.03, L + 0.03, 0.0, 0.06, zb3 - 0.08, zb3)
        # quoins at long-edge ends
        if L > 6:
            for s0 in (0.0, L - 0.5):
                z = zg + 0.1
                k = 0
                while z < He - 1.0:
                    w_ = 0.5 if k % 2 == 0 else 0.32
                    ss = s0 if s0 == 0.0 else L - w_
                    B.fbox(stone, F, ss, ss + w_, 0.0, 0.04, z, z + 0.3); z += 0.36; k += 1
        # modillion cornice
        for d, za, zb_, m in ((0.06, He - 0.7, He - 0.45, trim), (0.14, He - 0.45, He - 0.35, trim),
                              (0.55, He - 0.35, He - 0.15, trim), (0.65, He - 0.15, He, trim)):
            B.fbox(m, F, -d, L + d, 0.0, d, za, zb_)
        if L > 1.0:
            s = 0.25
            while s < L - 0.2:
                B.fbox(PFX + "modil", F, s - 0.06, s + 0.06, 0.14, 0.5, He - 0.35 - 0.12, He - 0.35)
                s += 0.5
        # entrance: arched doorway w/ stone surround, fanlight, steps, lamps
        if ent:
            a, b, zb, zt = ec - 0.8, ec + 0.8, 0.3, 3.0
            d = 0.4
            B.poly(stone, [F.p(a, 0, zt), F.p(a, -d, zt), F.p(a, -d, zb), F.p(a, 0, zb)])
            B.poly(stone, [F.p(b, 0, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(b, 0, zt)])
            B.poly(stone, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
            B.fbox(PFX + "door", F, a, b, -d - 0.02, -d + 0.04, zb, 2.35)
            B.poly("c_glass", [F.p(a, -d + 0.05, 2.35), F.p(b, -d + 0.05, 2.35), F.p(b, -d + 0.05, zt), F.p(a, -d + 0.05, zt)])
            for k in range(5):
                ang = math.pi * k / 4
                B.fbox(mu, F, ec - 0.015, ec + 0.015, -d + 0.05, -d + 0.08, 2.35, zt) if k == 2 else None
            B.fbox(trim, F, a, b, -d, -d + 0.08, 2.32, 2.4)
            B.fbox(PFX + "door", F, ec - 0.015, ec + 0.015, -d + 0.03, -d + 0.07, zb, 2.32)
            for sx in (ec - 0.3, ec + 0.3):
                for z0_, z1_ in ((0.5, 1.3), (1.45, 2.2)):
                    B.fbox(PFX + "door", F, sx - 0.25, sx + 0.25, -d + 0.04, -d + 0.07, z0_, z1_)
            B.fbox(PFX + "brass", F, ec - 0.1, ec - 0.04, -d + 0.04, -d + 0.12, 1.2, 1.5)
            # pilasters + entablature + segmental pediment
            for sx in (a - 0.45, b + 0.05):
                B.fbox(stone, F, sx, sx + 0.4, 0.0, 0.18, 0.3, 3.3)
                B.fbox(stone, F, sx - 0.05, sx + 0.45, 0.0, 0.24, 0.3, 0.6)
            B.fbox(stone, F, a - 0.6, b + 0.6, 0.0, 0.3, 3.3, 3.7)
            pts = []
            for k in range(9):
                t_ = math.pi * k / 8
                pts.append((ec - (b - a + 1.2) / 2 * math.cos(t_), 3.7 + 0.6 * math.sin(t_)))
            for (s0, z0_), (s1, z1_) in zip(pts[:-1], pts[1:]):
                B.hexa(stone, [F.p(s0, 0, z0_), F.p(s1, 0, z1_), F.p(s1, 0.32, z1_), F.p(s0, 0.32, z0_),
                               F.p(s0, 0, z0_ + 0.15), F.p(s1, 0, z1_ + 0.15), F.p(s1, 0.32, z1_ + 0.15), F.p(s0, 0.32, z0_ + 0.15)])
            for k in range(3):
                B.fbox("g_curb", F, a - 0.6, b + 0.6, 0.0, 0.35 * (3 - k) + 0.1, 0.1 * k, 0.1 * (k + 1))
            for sx in (a - 0.75, b + 0.75):
                p = F.p(sx, 0.25, 0)
                B.cyl(PFX + "brass", p[0], p[1], 0.11, 2.4, 2.85, seg=8)
                B.cyl("c_glass", p[0], p[1], 0.09, 2.45, 2.8, seg=8)

    # ---------------------------------------------------------------- roof
    raw = r["p"]
    sc_site.cap(B, "c_roofflat", P, [], He - 0.02)
    # round tower: detect arc centre from raw footprint (points with consistent radius)
    tc = (26.65, -478.95); tr = 6.75
    # slate hip roof over the main block (eave polygon pushed out slightly for the cornice)
    import bmesh
    t = 3.6; rise = t * math.tan(math.radians(42.0))
    bm = bmesh.new(); vs = [bm.verts.new((p[0], p[1], He)) for p in P]
    try:
        f = bm.faces.new(vs); bm.normal_update()
        bmesh.ops.inset_region(bm, faces=[f], thickness=t, depth=rise, use_even_offset=True, use_boundary=True)
        for face in bm.faces:
            vv = [tuple(v.co) for v in face.verts]
            top = all(abs(v[2] - He - rise) < 1e-3 for v in vv)
            B.poly("c_roofflat" if top else "c_slate", vv)
            if top:                                              # copper ridge flashing round the flat deck
                for k in range(len(vv)):
                    a_, b_ = vv[k], vv[(k + 1) % len(vv)]
                    if math.hypot(b_[0] - a_[0], b_[1] - a_[1]) > 0.3:
                        B.beam("c_copper", a_, b_, w=0.25, h=0.12)
    except Exception as e:
        print('ROOFERR', repr(e)); t = 0.0
    bm.free()
    # conical slate cap and finial on the tower
    B.cyl("c_trim", tc[0], tc[1], tr + 0.5, He, He + 0.25, seg=40)
    B.cyl("c_slate", tc[0], tc[1], tr + 0.45, He + 0.25, Ht + 1.0, seg=40, r_top=0.15)
    B.cyl("c_copper", tc[0], tc[1], 0.12, Ht + 1.0, Ht + 2.5, seg=8)
    B.cyl("c_copper", tc[0], tc[1], 0.25, Ht + 1.2, Ht + 1.5, seg=10)
    # dormers on the long edges
    import random
    rnd = random.Random(3337)
    if t > 0:
        for i in long_edges:
            F, L = Frame.between(P[i], P[(i + 1) % n])
            sc_site.dormers(B, F, L, He, t, wall, "brick", rnd, pitch=42.0)
    # chimneys: at ends of the longest edges, set back into the roof
    tn = math.tan(math.radians(42.0))
    for i in long_edges[:2]:
        F, L = Frame.between(P[i], P[(i + 1) % n])
        for s in (2.5, L - 2.5):
            dd = -min(2.2, max(t - 0.6, 0.8)) if t > 0 else -1.5
            p = F.p(s, dd, 0)
            zb = He + (-dd) * tn - 0.3
            ang = math.atan2(F.t[1], F.t[0])
            sc_site.chimney(B, p[0], p[1], zb, He + rise + 1.6, wall, ang)
