"""318-12: Hollis Hall (1762-63, Thomas Dawes), Old Yard west row, Harvard.
NOTE: this GIS footprint (32.7 x 14.8 m, 4 storeys, eave 11.6 m) is Hollis Hall, not Holden Chapel
(Holden is the small 16 x 11 m footprint 318-3 west of the Hollis/Stoughton gap; Wikipedia 42.37528,-71.11806).
Georgian red-brick dormitory: four storeys of 12-over-12 sash in deep brick reveals under splayed rubbed-brick
jack arches with granite sills, granite base course, a shallow centre pavilion on both long fronts crowned by a
pediment with an oculus (Yard front organised round a false centre door flanked by two entries), white wooden
modillion/dentil cornice, hipped slate roof with four tall brick chimney stacks."""
from sc_lib import *
import sc_site
import math, random

K = "b318_12_"
WALL = K + "brick"
ARCH = K + "arch"
DR = 0.30                    # window reveal depth (solid brick bearing wall)
FL = [0.78, 3.58, 6.28, 8.92]  # finished floor levels
WIN = [(1.45, 3.35, 4), (4.25, 6.05, 4), (6.90, 8.60, 4), (9.45, 10.82, 3)]   # (sill, head, lite rows per sash)


def materials(M):
    M[WALL] = mat_pbr("Hollis_Brick", "red_brick_03", 1.25, (0.25, 0.092, 0.058), sat=1.0, streak=0.35,
                      ao=0.45, ao_dist=0.5, mottle=0.25, nstrength=1.3, rot2=0.0, stains=0.15)
    M[ARCH] = mat_pbr("Hollis_Rubbed_Brick", "red_brick_03", 0.9, (0.33, 0.14, 0.085), sat=0.9, mottle=0.1,
                      nstrength=0.5, rot2=0.0, ao=0.3)
    M[K + "sash"] = mat_paint("Hollis_Sash", (0.80, 0.79, 0.75), rough=0.38, dirt=0.12)
    M[K + "muntin"] = mat_paint("Hollis_Muntin", (0.80, 0.79, 0.75), rough=0.38, dirt=0.06)
    M[K + "trim"] = mat_paint("Hollis_Trim", (0.78, 0.77, 0.73), rough=0.45, dirt=0.25)
    M[K + "modillion"] = mat_paint("Hollis_Modillion", (0.76, 0.75, 0.71), rough=0.45, dirt=0.3)
    M[K + "dentil"] = mat_paint("Hollis_Dentil", (0.76, 0.75, 0.71), rough=0.45, dirt=0.3)
    M[K + "door"] = mat_paint("Hollis_Door", (0.035, 0.06, 0.045), rough=0.3, dirt=0.08)
    M[K + "rail"] = mat_paint("Hollis_Rail", (0.02, 0.02, 0.02), rough=0.45, metallic=0.5)
    M[K + "granite"] = mat_pbr("Hollis_Granite", "granite_tile", 1.2, (0.34, 0.33, 0.31), sat=0.3, streak=0.25,
                               mottle=0.15, ao=0.4, ao_dist=0.3)
    M[K + "flash"] = mat_paint("Hollis_Lead", (0.10, 0.10, 0.10), rough=0.6, dirt=0.2)


# ------------------------------------------------------------------ helpers
def _wall(B, F, L, z0, z1, ops):
    """Solid brick wall slab (d -DR..0) from z0..z1 with rectangular openings ops=[(a,b,zb,zt)]; built from closed
    boxes so normals are consistent and the box sides form the window reveals, heads and sill beds."""
    zs = sorted(set([z0, z1] + [max(z0, min(z1, o[2])) for o in ops] + [max(z0, min(z1, o[3])) for o in ops]))
    for i in range(len(zs) - 1):
        za, zb = zs[i], zs[i + 1]
        cuts = sorted((o[0], o[1]) for o in ops if o[2] <= za + 1e-6 and o[3] >= zb - 1e-6)
        cur = 0.0
        for a, b in cuts:
            if a > cur + 1e-4: B.fbox(WALL, F, cur, a, -DR, 0.0, za, zb)
            cur = max(cur, b)
        if L > cur + 1e-4: B.fbox(WALL, F, cur, L, -DR, 0.0, za, zb)


def _jack(B, F, a, b, zt, h=0.34, sp=0.13):
    """Splayed rubbed-brick flat arch, a hair proud of the wall, with a soffit."""
    B.hexa(ARCH, [F.p(a, 0.025, zt), F.p(b, 0.025, zt), F.p(b, -0.02, zt), F.p(a, -0.02, zt),
                  F.p(a - sp, 0.025, zt + h), F.p(b + sp, 0.025, zt + h), F.p(b + sp, -0.02, zt + h), F.p(a - sp, -0.02, zt + h)])


def _window(B, F, a, b, zb, zt, rows, r):
    sm, mm = K + "sash", K + "muntin"
    B.fbox(K + "granite", F, a, b, -DR, -0.03, zb, zb + 0.015)
    B.fbox(K + "granite", F, a - 0.09, b + 0.09, -0.04, 0.07, zb - 0.12, zb)                   # granite sill
    _jack(B, F, a, b, zt)
    # cased frame (boxed for counterweights) set back in the reveal
    sc_site.ring(B, sm, F, a, b, zb, zt, 0.075, -DR + 0.10, -DR - 0.02)
    a2, b2, zb2, zt2 = a + 0.075, b - 0.075, zb + 0.075, zt - 0.075
    zm = (zb2 + zt2) / 2; Hh = zt2 - zb2
    sc_site.sash(B, F, a2, b2, zm - 0.025, zt2, -DR + 0.07, 3, rows, r, 0, 1, (zm - 0.025 - zb2) / Hh, 1, sm, mm, w=0.05)
    sc_site.sash(B, F, a2, b2, zb2, zm + 0.025, -DR + 0.03, 3, rows, r, 0, 1, 0, (zm + 0.025 - zb2) / Hh, sm, mm, w=0.05, wb=0.075)
    B.fbox(sm, F, a2 - 0.02, b2 + 0.02, -DR + 0.06, -DR + 0.10, zb, zb + 0.06)                  # wooden subsill


def _door(B, F, c, z0, w=1.12, h=2.30, rnd=None, real=True):
    """Georgian doorway: panelled door + 4-light transom in the reveal, painted wood surround with pilasters and
    pedimented entablature, granite steps with iron rails."""
    a, b = c - w / 2, c + w / 2; zt = z0 + h
    tr = K + "trim"; dm = K + "door"
    B.fbox(K + "granite", F, a, b, -DR, 0.0, z0, z0 + 0.02)
    sc_site.ring(B, tr, F, a, b, z0, zt, 0.08, -DR + 0.08, -DR - 0.04, bottom=False)
    zd = zt - 0.52                                                                              # transom bar
    B.fbox(tr, F, a + 0.08, b - 0.08, -DR + 0.02, -DR + 0.09, zd - 0.06, zd)
    sc_site.sash(B, F, a + 0.08, b - 0.08, zd, zt - 0.08, -DR + 0.06, 4, 1, rnd.random() if rnd else 0.3, 0, 1, 0, 1, K + "sash", K + "muntin", w=0.04)
    d0 = -DR + 0.03
    if real:
        B.fbox(dm, F, a + 0.08, b - 0.08, d0 - 0.05, d0, z0, zd - 0.06)
        hw = (b - a - 0.16) / 2
        for k in range(2):                                                                      # double-leaf, 3 panels each
            pa = a + 0.08 + k * hw
            B.fbox(dm, F, pa + hw - 0.006, pa + hw + 0.006, d0, d0 + 0.012, z0, zd - 0.06)
            zz = [z0 + 0.15, z0 + 0.75, z0 + 1.08, zd - 0.18]
            for j in range(3):
                sc_site.ring(B, dm, F, pa + 0.09, pa + hw - 0.09, zz[j], zz[j + 1] - 0.1, 0.035, d0 + 0.025, d0, outer=True)
        B.fbox(K + "rail", F, c - 0.16, c - 0.05, d0, d0 + 0.05, z0 + 1.0, z0 + 1.05)            # brass-dark pull
    else:                                                                                       # false door: blind panelled leaf
        B.fbox(dm, F, a + 0.08, b - 0.08, d0 - 0.05, d0, z0, zd - 0.06)
        for zz0, zz1 in ((z0 + 0.15, z0 + 0.8), (z0 + 0.95, zd - 0.2)):
            for k in range(2):
                pa = a + 0.18 + k * (b - a - 0.36) / 2
                sc_site.ring(B, dm, F, pa + 0.03, pa + (b - a - 0.36) / 2 - 0.03, zz0, zz1, 0.035, d0 + 0.025, d0, outer=True)
    # surround: pilasters, frieze, cornice, triangular pediment
    for s0 in (a - 0.30, b + 0.02):
        B.fbox(tr, F, s0, s0 + 0.28, 0.0, 0.10, z0, zt + 0.02)
        B.fbox(tr, F, s0 - 0.03, s0 + 0.31, 0.0, 0.13, z0, z0 + 0.22)                          # plinth
        B.fbox(tr, F, s0 - 0.03, s0 + 0.31, 0.0, 0.14, zt - 0.08, zt + 0.02)                   # capital
        B.fbox(tr, F, s0 + 0.06, s0 + 0.22, 0.10, 0.115, z0 + 0.32, zt - 0.14)                 # flute panel
    B.fbox(tr, F, a - 0.32, b + 0.32, 0.0, 0.11, zt + 0.02, zt + 0.32)                         # frieze
    B.fbox(tr, F, a - 0.42, b + 0.42, 0.0, 0.24, zt + 0.32, zt + 0.40)
    B.fbox(tr, F, a - 0.48, b + 0.48, 0.0, 0.30, zt + 0.40, zt + 0.50)                         # corona
    hw = (b - a) / 2 + 0.48; hp = hw * 0.36; zc = zt + 0.50
    B.poly(tr, [F.p(a - 0.40, 0.06, zc), F.p(b + 0.40, 0.06, zc), F.p(c, 0.06, zc + hp - 0.12)])  # tympanum
    for sg in (-1, 1):
        p0 = F.p(c + sg * (hw + 0.02), 0.15, zc + 0.02); p1 = F.p(c, 0.15, zc + hp + 0.02)
        B.beam(tr, p0, p1, 0.30, 0.13, up=(0, 0, 1))
    # granite steps down to grade, outward of the wall
    n = max(1, int(round(z0 / 0.19))); rh = z0 / n
    for k in range(n):
        B.fbox(K + "granite", F, a - 0.55, b + 0.55, 0.0, 0.34 * (n - k) + 0.05, rh * k, rh * (k + 1))
    if real:                                                                                    # wrought-iron rails
        for s in (a - 0.45, b + 0.45):
            top0 = F.p(s, 0.10, z0 + 0.9); top1 = F.p(s, 0.34 * n + 0.05, rh + 0.9)
            B.pipe(K + "rail", top0, top1, 0.022, seg=6)
            for k in range(n + 1):
                dd = 0.10 + (0.34 * n - 0.05) * k / n
                zz = z0 - rh * k
                B.pipe(K + "rail", F.p(s, dd, max(0.0, zz)), F.p(s, dd, max(0.0, zz) + 0.9), 0.012, seg=5)


def _cornice(B, F, L, He, e0, e1):
    """White wooden cornice: bed mould, dentil course, modillions under a deep corona, cyma, along one wall."""
    tr = K + "trim"
    s0, s1 = -e0, L + e1
    B.fbox(tr, F, s0 - 0.02, s1 + 0.02, 0.0, 0.06, He - 0.42, He - 0.12)                        # frieze board
    B.fbox(tr, F, s0 - 0.08, s1 + 0.08, 0.0, 0.12, He - 0.14, He - 0.06)                        # bed mould
    B.fbox(tr, F, s0 - 0.48, s1 + 0.48, 0.0, 0.52, He + 0.06, He + 0.18)                        # corona
    B.hexa(tr, [F.p(s0 - 0.56, 0.60, He + 0.18), F.p(s1 + 0.56, 0.60, He + 0.18), F.p(s1 + 0.56, 0.0, He + 0.18), F.p(s0 - 0.56, 0.0, He + 0.18),
                F.p(s0 - 0.56, 0.60, He + 0.27), F.p(s1 + 0.56, 0.60, He + 0.27), F.p(s1 + 0.56, 0.0, He + 0.33), F.p(s0 - 0.56, 0.0, He + 0.33)])
    B.poly(tr, [F.p(s0 - 0.48, 0.52, He + 0.06), F.p(s1 + 0.48, 0.52, He + 0.06), F.p(s1 + 0.48, 0.0, He + 0.06), F.p(s0 - 0.48, 0.0, He + 0.06)][::-1])
    s = s0 + 0.08
    while s < s1 - 0.1:                                                                         # dentils
        B.fbox(K + "dentil", F, s, s + 0.07, 0.10, 0.19, He - 0.06, He + 0.06); s += 0.13
    s = s0 - 0.25
    while s < s1 + 0.2:                                                                         # modillion blocks
        B.fbox(K + "modillion", F, s, s + 0.11, 0.12, 0.48, He - 0.02, He + 0.06)
        B.fbox(K + "modillion", F, s, s + 0.11, 0.12, 0.26, He - 0.10, He - 0.02); s += 0.46


def _rake(B, F, ca, cb, zc, hp, out):
    """Raking cornice of a pediment over wall span ca..cb at cornice-top zc, rising hp."""
    tr = K + "trim"; c = (ca + cb) / 2
    for sg in (-1, 1):
        e = ca if sg < 0 else cb
        p0 = F.p(e + sg * 0.62, out + 0.28, zc - 0.10); p1 = F.p(c, out + 0.28, zc + hp - 0.10 + 0.62 * hp / ((cb - ca) / 2))
        B.beam(tr, p0, p1, 0.62, 0.26)
        q0 = F.p(e + sg * 0.48, out + 0.12, zc - 0.30); q1 = F.p(c, out + 0.12, zc + hp - 0.30 + 0.48 * hp / ((cb - ca) / 2))
        B.beam(tr, q0, q1, 0.34, 0.22)
        k = 0.25
        while k < (cb - ca) / 2 - 0.3:                                                          # raking modillions
            s = e - sg * k; z = zc + hp * k / ((cb - ca) / 2) - 0.36
            B.fbox(K + "modillion", F, s - 0.05, s + 0.05, out + 0.10, out + 0.42, z, z + 0.08); k += 0.5


# ------------------------------------------------------------------ build
def build(B, r, P, He, Ht):
    raw = [tuple(p) for p in r["p"]]
    n = len(raw)
    lens = [math.hypot(raw[(i + 1) % n][0] - raw[i][0], raw[(i + 1) % n][1] - raw[i][1]) for i in range(n)]
    e0 = max(range(n), key=lambda i: lens[i])
    ux = (raw[(e0 + 1) % n][0] - raw[e0][0]) / lens[e0]; uy = (raw[(e0 + 1) % n][1] - raw[e0][1]) / lens[e0]
    vx, vy = -uy, ux
    east = (math.cos(math.radians(15.5)), math.sin(math.radians(15.5)))       # true east in the model frame
    if vx * east[0] + vy * east[1] > 0: ux, uy, vx, vy = -ux, -uy, -vx, -vy     # make -v the Yard (east) front
    cx = sum(p[0] for p in raw) / n; cy = sum(p[1] for p in raw) / n
    us = [(p[0] - cx) * ux + (p[1] - cy) * uy for p in raw]; vs = [(p[0] - cx) * vx + (p[1] - cy) * vy for p in raw]
    u0, u1, vmin, vmax = min(us), max(us), min(vs), max(vs)
    W = lambda u, v, z=0.0: (cx + ux * u + vx * v, cy + uy * u + vy * v, z)
    PJ = 0.30                                                       # pavilion projection
    ve, vw = vmin + PJ, vmax - PJ
    uc = (u0 + u1) / 2; PW = 14.0; pa, pb = uc - PW / 2, uc + PW / 2
    # plan outline (CCW): east front with pavilion, north end, west front with pavilion, south end
    O = [(u0, ve), (pa, ve), (pa, vmin), (pb, vmin), (pb, ve), (u1, ve), (u1, vw), (pb, vw), (pb, vmax), (pa, vmax), (pa, vw), (u0, vw)]
    rnd = random.Random("hollis")
    # bay layout along a long front (u positions): 4 end bays + 5 pavilion bays + 4 end bays
    nb_end = 4
    end_l = pa - u0; be = end_l / nb_end; bp = PW / 5
    bays = [u0 + be * (i + 0.5) for i in range(nb_end)] + [pa + bp * (i + 0.5) for i in range(5)] + [pb + be * (i + 0.5) for i in range(nb_end)]
    WW = 1.02
    zr = He + 0.33                                                  # roof springs from the top of the cornice
    for i in range(len(O)):
        A, Bq = O[i], O[(i + 1) % len(O)]
        F, L = Frame.between(W(*A), W(*Bq))
        if L < 0.05: continue
        du, dv = Bq[0] - A[0], Bq[1] - A[1]
        ops, wins, doors = [], [], []
        if abs(dv) < 1e-6 and L > 1.0:                              # a long-front segment (east if du>0, west if du<0)
            front_e = du > 0
            for k, ub in enumerate(bays):
                s = (ub - A[0]) / du * L if front_e else (A[0] - ub) / (-du) * L
                if s < 0.6 or s > L - 0.6: continue
                for fi, (zb, zt, rows) in enumerate(WIN):
                    if fi == 0 and front_e and k in (4, 6, 8):          # entries: two real + the false centre door
                        doors.append((s, k != 6)); continue
                    wins.append((s - WW / 2, s + WW / 2, zb, zt, rows))
        elif abs(du) < 1e-6 and L > 6.0:                            # end walls: 4 bays
            nbe = 4; bb = L / nbe
            for k in range(nbe):
                s = bb * (k + 0.5)
                for zb, zt, rows in WIN: wins.append((s - WW / 2, s + WW / 2, zb, zt, rows))
        ops = [(a, b, zb, zt) for a, b, zb, zt, _ in wins] + [(s - 0.56, s + 0.56, FL[0], FL[0] + 2.30) for s, _ in doors]
        _wall(B, F, L, 0.55, He, ops)
        # granite base course (foundation + water table)
        B.fbox(K + "granite", F, 0.0, L, -0.05, 0.05, -0.15, 0.55)
        B.hexa(K + "granite", [F.p(0, 0.05, 0.55), F.p(L, 0.05, 0.55), F.p(L, -0.02, 0.55), F.p(0, -0.02, 0.55),
                               F.p(0, 0.0, 0.66), F.p(L, 0.0, 0.66), F.p(L, -0.02, 0.66), F.p(0, -0.02, 0.66)])
        for a, b, zb, zt, rows in wins: _window(B, F, a, b, zb, zt, rows, rnd.random())
        for s, real in doors: _door(B, F, s, FL[0], rnd=rnd, real=real)
        _cornice(B, F, L, He, 0.0, 0.0)
    # ---- pediments over both pavilions
    hp = (PW / 2 + 0.6) * math.tan(math.radians(21.0))
    for side in (-1, 1):
        if side < 0: F, L = Frame.between(W(pa, vmin), W(pb, vmin))
        else: F, L = Frame.between(W(pb, vmax), W(pa, vmax))
        # brick tympanum
        zo = zr + hp * 0.42; ro = 0.48; seg = 20
        from mathutils import Vector, geometry as mgeo
        outer = [Vector((0, zr - 0.02, 0)), Vector((L, zr - 0.02, 0)), Vector((L / 2, zr + hp, 0))]
        hole = [Vector((L / 2 + ro * math.cos(-2 * math.pi * k / seg), zo + ro * math.sin(-2 * math.pi * k / seg), 0)) for k in range(seg)]
        flat = outer + hole
        for t in mgeo.tessellate_polygon([outer, hole]):
            B.poly(WALL, [F.p(flat[i].x, 0, flat[i].y) for i in t])
        B.fbox(WALL, F, 0.3, L - 0.3, -0.5, -0.05, zr - 0.02, zr + 0.3)                          # backing (hidden)
        _rake(B, F, 0.0, L, zr, hp, 0.0)
        # oculus: painted wood ring + glazing
        for k in range(seg):
            a0 = 2 * math.pi * k / seg; a1 = 2 * math.pi * (k + 1) / seg
            pts = []
            for rr, aa in ((ro, a0), (ro, a1), (ro + 0.16, a1), (ro + 0.16, a0)):
                pts.append(F.p(L / 2 + rr * math.cos(aa), 0.04, zo + rr * math.sin(aa)))
            B.poly(K + "trim", pts[::-1])
            B.poly(K + "trim", [F.p(L / 2 + ro * math.cos(a0), 0.04, zo + ro * math.sin(a0)), F.p(L / 2 + ro * math.cos(a1), 0.04, zo + ro * math.sin(a1)),
                                F.p(L / 2 + ro * math.cos(a1), -0.12, zo + ro * math.sin(a1)), F.p(L / 2 + ro * math.cos(a0), -0.12, zo + ro * math.sin(a0))])
        g = [F.p(L / 2 + ro * math.cos(2 * math.pi * k / seg), -0.12, zo + ro * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        f = B.poly("c_glass", g[::-1])
        if f is not None: f[sc_site._winlayer(B, "c_glass")] = 0.5
        for ang in (0, math.pi / 2):
            B.fbox(K + "muntin", F, L / 2 - ro * abs(math.cos(ang)) - 0.02 * abs(math.sin(ang)), L / 2 + ro * abs(math.cos(ang)) + 0.02 * abs(math.sin(ang)),
                   -0.12, -0.09, zo - ro * abs(math.sin(ang)) - 0.02 * abs(math.cos(ang)), zo + ro * abs(math.sin(ang)) + 0.02 * abs(math.cos(ang)))
    # ---- hipped slate roof over the main block
    o = 0.62
    a0, a1, b0, b1 = u0 - o, u1 + o, ve - o, vw + o
    hw = (b1 - b0) / 2; vm = (b0 + b1) / 2
    pitch = math.radians(31.0); rise = hw * math.tan(pitch)
    zp = zr + rise
    r0, r1 = a0 + hw, a1 - hw
    E = [W(a0, b0, zr), W(a1, b0, zr), W(a1, b1, zr), W(a0, b1, zr)]
    Ra, Rb = W(r0, vm, zp), W(r1, vm, zp)
    cp = math.cos(pitch)

    def roofq(pts, eu, ev):            # UVs: u along the eave, v up the slope (true length)
        uv = []
        for p in pts:
            du_ = p[0] - E[0][0]; dv_ = p[1] - E[0][1]
            uv.append((du_ * eu[0] + dv_ * eu[1], (p[2] - zr) / math.sin(pitch)))
        B.poly("c_slate", pts, uv)
    roofq([E[0], E[1], Rb, Ra], (ux, uy), None); roofq([E[2], E[3], Ra, Rb], (-ux, -uy), None)
    roofq([E[1], E[2], Rb], (vx, vy), None); roofq([E[3], E[0], Ra], (-vx, -vy), None)
    B.poly(K + "trim", [E[3], E[2], E[1], E[0]])                                                 # soffit
    B.beam("c_ridge", (Ra[0], Ra[1], zp + 0.03), (Rb[0], Rb[1], zp + 0.03), 0.24, 0.12)
    for p_, q_ in ((E[0], Ra), (E[1], Rb), (E[2], Rb), (E[3], Ra)):
        B.beam("c_ridge", (p_[0], p_[1], p_[2] + 0.04), (q_[0], q_[1], q_[2] + 0.04), 0.2, 0.08)
    # ---- cross-gable roofs behind each pediment, running back into the main hip
    tanp = math.tan(pitch)
    for side in (-1, 1):
        vf = (vmin - 0.66) if side < 0 else (vmax + 0.66)        # front edge (over the raking cornice)
        depth = hp / tanp + PJ + o + 1.0                          # back far enough to die into the main slope
        vb = vf - side * depth
        ga, gb = pa - 0.7, pb + 0.7
        hpp = hp + 0.7 * hp / (PW / 2)
        zf = zr - 0.02
        apex_f = W(uc, vf, zf + hpp); apex_b = W(uc, vb, zf + hpp)
        la_f, lb_f = W(ga, vf, zf), W(gb, vf, zf); la_b, lb_b = W(ga, vb, zf), W(gb, vb, zf)
        gp = math.atan2(hpp, (gb - ga) / 2)
        for pts in ([la_f, la_b, apex_b, apex_f], [lb_b, lb_f, apex_f, apex_b]):
            uv = [((p[0] - cx) * vx + (p[1] - cy) * vy, ((p[0] - cx) * ux + (p[1] - cy) * uy - uc) * 0 + (p[2] - zf) / math.sin(gp)) for p in pts]
            B.poly("c_slate", pts if side > 0 else pts[::-1], uv)
        B.beam("c_ridge", (apex_f[0], apex_f[1], apex_f[2] + 0.03), (apex_b[0], apex_b[1], apex_b[2] + 0.03), 0.24, 0.12)
    # ---- four tall brick chimney stacks astride the ridge
    zc_top = max(zp + 1.6, Ht)
    ang = math.atan2(uy, ux)
    for uu in (r0 + 0.9, r1 - 0.9):
        for sv in (-1, 1):
            x, y, _ = W(uu, vm + sv * 1.25)
            c_, s_ = math.cos(ang), math.sin(ang)
            def Q(a, b, z): return (x + c_ * a - s_ * b, y + s_ * a + c_ * b, z)
            hx, hy = 0.62, 0.42
            B.hexa(WALL, [Q(-hx, -hy, zp - 2.5), Q(hx, -hy, zp - 2.5), Q(hx, hy, zp - 2.5), Q(-hx, hy, zp - 2.5),
                          Q(-hx, -hy, zc_top - 0.45), Q(hx, -hy, zc_top - 0.45), Q(hx, hy, zc_top - 0.45), Q(-hx, hy, zc_top - 0.45)])
            for z0, z1, g in ((zc_top - 0.45, zc_top - 0.30, 0.07), (zc_top - 0.30, zc_top - 0.18, 0.12), (zc_top - 0.18, zc_top - 0.06, 0.07)):
                B.hexa(WALL, [Q(-hx - g, -hy - g, z0), Q(hx + g, -hy - g, z0), Q(hx + g, hy + g, z0), Q(-hx - g, hy + g, z0),
                              Q(-hx - g, -hy - g, z1), Q(hx + g, -hy - g, z1), Q(hx + g, hy + g, z1), Q(-hx - g, hy + g, z1)])
            B.hexa(K + "flash", [Q(-hx + 0.08, -hy + 0.08, zc_top - 0.06), Q(hx - 0.08, -hy + 0.08, zc_top - 0.06), Q(hx - 0.08, hy - 0.08, zc_top - 0.06), Q(-hx + 0.08, hy - 0.08, zc_top - 0.06),
                                 Q(-hx + 0.08, -hy + 0.08, zc_top), Q(hx - 0.08, -hy + 0.08, zc_top), Q(hx - 0.08, hy - 0.08, zc_top), Q(-hx + 0.08, hy - 0.08, zc_top)])
            for k in (-0.3, 0.3):
                B.cyl("c_terracotta", *Q(k, 0, 0)[:2], 0.10, zc_top, zc_top + 0.28, seg=8)
            B.hexa(K + "flash", [Q(-hx - 0.04, -hy - 0.04, zp - 0.9), Q(hx + 0.04, -hy - 0.04, zp - 0.9), Q(hx + 0.04, hy + 0.04, zp - 0.9), Q(-hx - 0.04, hy + 0.04, zp - 0.9),
                                 Q(-hx - 0.04, -hy - 0.04, zp - 0.75), Q(hx + 0.04, -hy - 0.04, zp - 0.75), Q(hx + 0.04, hy + 0.04, zp - 0.75), Q(-hx - 0.04, hy + 0.04, zp - 0.75)])
    # copper downspouts at the four outer corners
    for uu, vv, sgn in ((u0, ve, (1, 1)), (u1, ve, (-1, 1)), (u1, vw, (-1, -1)), (u0, vw, (1, -1))):
        x, y, _ = W(uu + sgn[0] * 0.22, vv - sgn[1] * 0.09)
        B.cyl(K + "flash", x, y, 0.05, 0.0, He - 0.15, seg=8)
