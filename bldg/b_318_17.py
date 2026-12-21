"""318-17: Sever Hall, Harvard Yard (H. H. Richardson, 1878-80; builders Norcross Bros.).
176 x 74 ft, three storeys of deep orange-red moulded brick laid in red ("blood") mortar, with a fourth storey in a
~38 degree hipped roof of red-orange Akron tile (terra-cotta hips, ridge and cresting, copper gutters).
Each long front is split into three wide bays by two low cylindrical towers with steep conical caps.
West (Yard / Tercentenary Theatre) front: central pavilion with the deeply recessed round "whispering arch" entrance,
a vertical tier of triple windows above, and a pediment-gable with the carved "SEVER HALL" panel.  East (Quincy St)
front the same but with a simpler rectangular entrance.  Windows in groups of 4-5 separated by moulded brick
mullions, flat brownstone lintels and continuous brownstone sill courses; carved brick panels; corbelled brick cornice.
Plain ends: a central tier of triple windows (south), a triplet and large carved coat-of-arms panel (north).
Two big end chimneys, two hipped dormers per long side and one per end.

Local frame: origin = GIS corner at the north end of the west front, x along the building to the south end (0..54.21),
y across from the west face (0) to the east face (23.40); west towers bulge to y<0, east towers to y>23.4."""
import math
from mathutils import Vector, geometry as mgeo
from sc_lib import *
import sc_site

T = "b318_17_"
BR, CARV, STN, TILE, TC, SASH, MUN, DOOR, INT, GUT, CREST, IRON = (T + k for k in (
    "brick", "carved", "stone", "tile", "terracotta", "sash", "muntin", "door", "int", "gutter", "crest", "rail"))

LX, LY = 54.21, 23.40
HE = 14.94                       # eave / cornice top
OV = 0.55                        # roof overhang beyond wall face
PITCH = 38.0
TOW = (13.6, 40.6)               # tower centre x
TR = 2.72                        # tower radius
PAV = (22.59, 31.73)             # west entrance pavilion (projects 0.43)
PAVD = 0.43
FLOORS = [(1.55, 4.45), (5.95, 8.85), (10.30, 12.75)]   # (sill, head) of window openings per storey
LINT = 0.30                      # flat brownstone lintel height


def materials(M):
    M[BR] = mat_pbr(BR, "red_brick_03", 0.9, (0.235, 0.085, 0.048), sat=1.05, streak=0.18, ao=0.45, ao_dist=0.4,
                    mottle=0.16, stains=0.12, rot2=0.0)
    M[CARV] = mat_pbr(CARV, "red_brick_03", 0.45, (0.21, 0.075, 0.045), sat=1.0, ao=0.8, ao_dist=0.12, mottle=0.25,
                      nstrength=2.5, rot2=0.9)
    M[STN] = mat_pbr(STN, "concrete_wall_003", 1.6, (0.17, 0.085, 0.06), sat=0.8, streak=0.3, ao=0.5, ao_dist=0.3,
                     mottle=0.18)
    M[TILE] = mat_pbr(TILE, "roof_slates_02", 2.0, (0.25, 0.085, 0.045), sat=0.8, mottle=0.28, nstrength=1.4,
                      stains=0.2, rot2=0.0)
    M[TC] = mat_pbr(TC, "concrete_wall_003", 1.0, (0.22, 0.075, 0.04), sat=0.8, mottle=0.2, ao=0.4)
    M[CREST] = mat_paint(CREST, (0.20, 0.07, 0.04), rough=0.7)
    M[SASH] = mat_paint(SASH, (0.055, 0.05, 0.04), rough=0.45)
    M[MUN] = mat_paint(MUN, (0.055, 0.05, 0.04), rough=0.45)
    M[DOOR] = mat_pbr(DOOR, "concrete_floor_worn_001", 1.0, (0.075, 0.04, 0.022), sat=0.8, mottle=0.2, rough_add=-0.2)
    M[INT] = mat_flat(INT, (0.012, 0.011, 0.01), 0.9)
    M[GUT] = mat_pbr(GUT, "rust_coarse_01", 2.0, (0.13, 0.25, 0.19), sat=0.4, mottle=0.3, streak=0.4, rough_min=0.45)
    M[IRON] = mat_paint(IRON, (0.02, 0.02, 0.02), rough=0.5, metallic=0.6)


# ---------------------------------------------------------------- local frame
class _L:
    def __init__(self, B):
        self.B = B; a = math.radians(241.23); self.c, self.s = math.cos(a), math.sin(a); self.o = (19.44, -221.12)
    def w(self, x, y, z=0.0):
        return (self.o[0] + self.c * x - self.s * y, self.o[1] + self.s * x + self.c * y, z)
    def frame(self, x0, y0, x1, y1):
        return Frame.between(self.w(x0, y0)[:2], self.w(x1, y1)[:2])
    def poly(self, m, pts, uvs=None):
        return self.B.poly(m, [self.w(*p) for p in pts], uvs)
    def hexa(self, m, pts):
        self.B.hexa(m, [self.w(*p) for p in pts])
    def box(self, m, x0, x1, y0, y1, z0, z1):
        W = self.w
        self.B.hexa(m, [W(x0, y0, z0), W(x1, y0, z0), W(x1, y1, z0), W(x0, y1, z0), W(x0, y0, z1), W(x1, y0, z1), W(x1, y1, z1), W(x0, y1, z1)])


# ---------------------------------------------------------------- wall helpers
def shape(a, b, zb, zs, kind, n=14):
    w = b - a; m = (a + b) / 2
    if kind == "rect": return [(a, zb), (b, zb), (b, zs), (a, zs)]
    return [(a, zb), (b, zb)] + [(m + w / 2 * math.cos(math.pi * i / n), zs + w / 2 * math.sin(math.pi * i / n)) for i in range(n + 1)]


def wall(B, F, m, outer, holes=()):
    loops = [[Vector((s, z, 0.0)) for s, z in outer]] + [[Vector((s, z, 0.0)) for s, z in h] for h in holes]
    flat = [v for l in loops for v in l]
    try: tris = mgeo.tessellate_polygon(loops)
    except Exception: return
    for t in tris:
        B.poly(m, [F.p(flat[i].x, 0.0, flat[i].y) for i in (t[0], t[1], t[2])])


def reveal(B, F, pts, d, m, skip_bottom=True, d0=0.0):
    n = len(pts)
    for i in range(n):
        if skip_bottom and i == 0: continue
        p, q = pts[i], pts[(i + 1) % n]
        B.poly(m, [F.p(p[0], d0, p[1]), F.p(q[0], d0, q[1]), F.p(q[0], -d, q[1]), F.p(p[0], -d, p[1])])


def course(B, F, s0, s1, z0, z1, d, m, gaps=()):
    segs = [(s0, s1)]
    for ga, gb in sorted(gaps):
        new = []
        for a, b in segs:
            if gb <= a or ga >= b: new.append((a, b)); continue
            if ga > a: new.append((a, ga))
            if gb < b: new.append((gb, b))
        segs = new
    for a, b in segs:
        if b - a > 0.05: B.fbox(m, F, a, b, -0.02, d, z0, z1)


_rn = [0]
def _r():
    _rn[0] += 1; return ((_rn[0] * 0.61803398875) % 1.0)


def window(B, F, a, b, zb, zt, d=0.30, up=(2, 2), low=(1, 1), sill=True):
    """Recessed double-hung window: brick reveals, stone sill, dark painted frame, upper sash with small lights."""
    reveal(B, F, shape(a, b, zb, zt, "rect"), d, BR)
    B.poly(STN, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    if sill: B.fbox(STN, F, a - 0.04, b + 0.04, -d, 0.05, zb - 0.07, zb)
    fw = 0.075
    B.fbox(SASH, F, a, b, -d, -d + 0.09, zb, zb + fw); B.fbox(SASH, F, a, b, -d, -d + 0.09, zt - fw, zt)
    B.fbox(SASH, F, a, a + fw, -d, -d + 0.09, zb, zt); B.fbox(SASH, F, b - fw, b, -d, -d + 0.09, zb, zt)
    zm = zb + (zt - zb) * 0.52; r = _r()
    sc_site.sash(B, F, a + fw, b - fw, zm - 0.02, zt - fw, -d + 0.07, up[0], up[1], r, 0, 1, 0.5, 1, SASH, MUN)
    sc_site.sash(B, F, a + fw, b - fw, zb + fw, zm + 0.02, -d + 0.03, low[0], low[1], r, 0, 1, 0, 0.5, SASH, MUN)
    B.fbox(INT, F, a - 0.2, b + 0.2, -d - 0.7, -d - 0.65, zb - 0.2, zt + 0.2)
    return shape(a, b, zb, zt, "rect")


def group(n, c, ww=1.05, mw=0.36):
    W = n * ww + (n - 1) * mw; s = c - W / 2
    return [(s + i * (ww + mw), s + i * (ww + mw) + ww) for i in range(n)]


def facade(B, F, L, groups, z0=0.0, z1=HE, extra_holes=(), basement=True, extra_gaps=()):
    """groups: list of (floor index, [(a,b), ...]).  Builds wall with openings, sills, lintels, courses."""
    holes = list(extra_holes)
    sgaps = {0: [], 1: [], 2: []}
    for fi, ws in groups:
        zb, zt = FLOORS[fi]
        if fi == 2: zt2 = zt
        for a, b in ws:
            holes.append(window(B, F, a, b, zb, zt, up=(2, 2) if fi < 2 else (2, 1)))
            if basement and fi == 0:
                holes.append(window(B, F, a + 0.1, b - 0.1, 0.35, 0.85, d=0.22, up=(2, 1), low=(1, 1), sill=False))
        # flat brownstone lintel spanning the group (cut into voussoir blocks by shallow joints)
        a0, b1 = ws[0][0], ws[-1][1]
        B.fbox(STN, F, a0 - 0.12, b1 + 0.12, -0.01, 0.035, zt, zt + LINT)
        for a, b in ws:
            B.fbox(STN, F, a - 0.03, b + 0.03, -0.012, 0.0, zt, zt + LINT)
    wall(B, F, BR, [(0, z0), (L, z0), (L, z1), (0, z1)], holes)
    # basement plinth of brownstone with chamfered cap; continuous brownstone sill courses
    bgaps = [(a + 0.1, b - 0.1) for fi, ws in groups if fi == 0 and basement for a, b in ws]
    course(B, F, 0, L, 0.0, 0.35, 0.07, STN, list(extra_gaps))
    course(B, F, 0, L, 0.35, 0.85, 0.07, STN, bgaps + list(extra_gaps))
    course(B, F, 0, L, 0.85, 1.05, 0.04, STN, list(extra_gaps))
    for fi, (zb, zt) in enumerate(FLOORS):
        course(B, F, 0, L, zb - 0.22, zb - 0.07, 0.07, STN, [g for g in extra_gaps if fi == 0])


def corbel_cornice(B, F, s0, s1, top=HE):
    """Richardson's brick cornice: plain frieze, corbel table of moulded brick, projecting cap + copper gutter."""
    z = top
    B.fbox(BR, F, s0, s1, -0.01, 0.10, z - 1.25, z - 0.95)        # brick string
    n = max(1, int((s1 - s0) / 0.42))
    for i in range(n):
        c = s0 + (s1 - s0) * (i + 0.5) / n
        B.fbox(BR, F, c - 0.1, c + 0.1, 0.0, 0.16, z - 0.78, z - 0.55)
        B.fbox(BR, F, c - 0.13, c + 0.13, 0.0, 0.26, z - 0.55, z - 0.42)
    B.fbox(BR, F, s0, s1, 0.0, 0.30, z - 0.42, z - 0.30)
    B.fbox(STN, F, s0 - 0.05, s1 + 0.05, 0.0, 0.42, z - 0.30, z - 0.08)
    B.fbox(BR, F, s0, s1, 0.0, 0.18, z - 0.30, z)                  # backing


def carved_panel(B, F, a, b, z0, z1, d=0.05, kind="leaf"):
    """Raised carved-brick panel: border frame + field of relief blocks (foliate scroll pattern)."""
    B.fbox(STN, F, a, b, 0.0, d, z0, z0 + 0.08); B.fbox(STN, F, a, b, 0.0, d, z1 - 0.08, z1)
    B.fbox(STN, F, a, a + 0.08, 0.0, d, z0, z1); B.fbox(STN, F, b - 0.08, b, 0.0, d, z0, z1)
    B.fbox(CARV, F, a + 0.08, b - 0.08, 0.0, d * 0.5, z0 + 0.08, z1 - 0.08)
    W, H = b - a - 0.3, z1 - z0 - 0.3
    nx = max(2, int(W / 0.32)); ny = max(1, int(H / 0.32))
    for i in range(nx):
        for j in range(ny):
            s = a + 0.15 + (i + 0.5) * W / nx; z = z0 + 0.15 + (j + 0.5) * H / ny
            k = 0.09 + 0.05 * math.sin(i * 1.7 + j * 2.3)
            if kind == "leaf" or (i + j) % 2 == 0:
                B.fbox(CARV, F, s - k, s + k, d * 0.5, d * 0.5 + 0.05, z - k * 0.8, z + k * 0.8)


def tower(L, B, cx, cy, sgn, has_door=False):
    """Cylindrical tower bulging out of a long wall.  sgn=-1 bulges to -y (west), +1 to +y (east)."""
    N = 24
    out = []
    for i in range(N):
        a0 = 2 * math.pi * i / N; a1 = 2 * math.pi * (i + 1) / N
        p0 = (cx + TR * math.cos(a0), cy + TR * math.sin(a0)); p1 = (cx + TR * math.cos(a1), cy + TR * math.sin(a1))
        am = (a0 + a1) / 2
        if sgn * math.sin(am) < -0.05: continue                    # inside the building
        out.append((p0, p1, am))
    facing = -math.pi / 2 if sgn < 0 else math.pi / 2
    for p0, p1, am in out:
        F, Lf = L.frame(p0[0], p0[1], p1[0], p1[1])
        dang = (am - facing + math.pi) % (2 * math.pi) - math.pi
        win = abs(dang) < 0.9 and (round(dang / (2 * math.pi / N) - 0.5) % 2 == 0)
        holes = []
        if win:
            a, b = 0.12, Lf - 0.12
            for fi, (zb, zt) in enumerate(FLOORS):
                holes.append(window(B, F, a, b, zb, zt, d=0.28, up=(1, 2), low=(1, 1)))
                B.fbox(STN, F, a - 0.08, b + 0.08, -0.01, 0.035, zt, zt + LINT)
        wall(B, F, BR, [(0, 0), (Lf, 0), (Lf, HE), (0, HE)], holes)
        course(B, F, -0.02, Lf + 0.02, 0.0, 0.85, 0.07, STN); course(B, F, -0.02, Lf + 0.02, 0.85, 1.05, 0.04, STN)
        for zb, zt in FLOORS:
            course(B, F, -0.02, Lf + 0.02, zb - 0.22, zb - 0.07, 0.07, STN)
            if not win: course(B, F, -0.02, Lf + 0.02, zt, zt + LINT, 0.035, STN)
        corbel_cornice(B, F, -0.03, Lf + 0.03)
        if not win and abs(dang) < 1.2:
            carved_panel(B, F, 0.1, Lf - 0.1, 4.75, 5.55, kind="dot")
    # steep conical cap of tile, with terra-cotta finial
    zc = HE - 0.05; Rc = TR + 0.55; apex = HE + 6.3; Nc = 32
    for i in range(Nc):
        a0 = 2 * math.pi * i / Nc; a1 = 2 * math.pi * (i + 1) / Nc
        q0 = (cx + Rc * math.cos(a0), cy + Rc * math.sin(a0), zc); q1 = (cx + Rc * math.cos(a1), cy + Rc * math.sin(a1), zc)
        sl = math.hypot(Rc, apex - zc); arc = Rc * (a1 - a0)
        L.poly(TILE, [q0, q1, (cx, cy, apex)], [(Rc * a0, 0), (Rc * a0 + arc, 0), (Rc * a0 + arc / 2, sl)])
        L.poly(TILE, [(q0[0], q0[1], zc - 0.12), (q1[0], q1[1], zc - 0.12), q1, q0])
        L.poly(BR, [(q1[0], q1[1], zc - 0.12), (q0[0], q0[1], zc - 0.12), (cx, cy, zc - 0.12)])
        if i % 4 == 0:                                             # terra-cotta hip rolls on the cone
            L.B.beam(TC, L.w(q0[0], q0[1], zc + 0.06), L.w(cx, cy, apex + 0.05), w=0.12, h=0.1)
    # copper gutter ring
    for i in range(Nc):
        a0 = 2 * math.pi * i / Nc; a1 = 2 * math.pi * (i + 1) / Nc
        L.B.beam(GUT, L.w(cx + (Rc + 0.05) * math.cos(a0), cy + (Rc + 0.05) * math.sin(a0), zc - 0.05),
                 L.w(cx + (Rc + 0.05) * math.cos(a1), cy + (Rc + 0.05) * math.sin(a1), zc - 0.05), w=0.16, h=0.15)
    x, y, _ = L.w(cx, cy)
    L.B.cyl(TC, x, y, 0.22, apex - 0.4, apex + 0.3, seg=12, r_top=0.12)
    L.B.cyl(TC, x, y, 0.16, apex + 0.3, apex + 0.55, seg=12, r_top=0.03)
    L.B.pipe(IRON, (x, y, apex + 0.5), (x, y, apex + 1.6), 0.025, seg=6)


def build(B, r, P, He, Ht):
    L = _L(B)
    # ======================================================= WEST FRONT (Yard)
    # north part 0..PAV[0], south part PAV[1]..LX  (frame s runs with +x, outward -y)
    for x0, x1, gl in ((0.0, PAV[0], [(5.45, 5), (19.45, 3)]), (PAV[1], LX, [(LX - 19.45, 3), (LX - 5.45, 5)])):
        F, Ln = L.frame(x0, 0.0, x1, 0.0)
        groups = []
        for xc, n in gl:
            for fi in range(3): groups.append((fi, group(n, xc - x0)))
        facade(B, F, Ln, groups)
        corbel_cornice(B, F, -0.4 if x0 == 0 else 0.0, Ln + (0.4 if x1 == LX else 0.0))
    # entrance pavilion with the whispering arch
    F, Ln = L.frame(PAV[0], -PAVD, PAV[1], -PAVD)
    c = Ln / 2
    aw = 4.3; zs = 2.55                                              # arch: 4.3 m span, springing 2.55 m
    arch = shape(c - aw / 2, c + aw / 2, 0.0, zs, "round", 24)
    tri = group(3, c, ww=1.1, mw=0.4)
    groups = [(1, tri), (2, tri)]
    holes = [arch]
    for fi, ws in groups:
        zb, zt = FLOORS[fi]
        for a, b in ws: holes.append(window(B, F, a, b, zb, zt))
        B.fbox(STN, F, ws[0][0] - 0.12, ws[-1][1] + 0.12, -0.01, 0.035, zt, zt + LINT)
    wall(B, F, BR, [(0, 0), (Ln, 0), (Ln, HE), (0, HE)], holes)
    gap = [(c - aw / 2 - 0.9, c + aw / 2 + 0.9)]
    course(B, F, 0, Ln, 0.0, 0.85, 0.07, STN, gap); course(B, F, 0, Ln, 0.85, 1.05, 0.04, STN, gap)
    for fi, (zb, zt) in enumerate(FLOORS[1:]):
        course(B, F, 0, Ln, zb - 0.22, zb - 0.07, 0.07, STN)
    # deep arch: outer orders of moulded brick stepping in, then a long barrel to the doors
    depth = 2.6
    rings = [(0.0, 0.75, 0.0), (0.25, 0.45, -0.25), (0.5, 0.2, -0.5)]
    for k in range(len(rings) - 1):
        off, _, dd = rings[k]; off2, _, dd2 = rings[k + 1]
        o1 = shape(c - aw / 2 + off, c + aw / 2 - off, 0.0, zs, "round", 24)
        o2 = shape(c - aw / 2 + off2, c + aw / 2 - off2, 0.0, zs, "round", 24)
        reveal(B, F, o1, -dd2, BR, d0=dd)
        # step face between orders
        wall(B, Frame(*F.p(0, dd2, 0)[:2], *F.t), BR, o1, [o2])
    inner = shape(c - aw / 2 + 0.5, c + aw / 2 - 0.5, 0.0, zs, "round", 24)
    reveal(B, F, inner, depth, BR, d0=-0.5)
    # whispering grooves: two shallow stone bands running round the barrel
    for zz in (1.05, 1.9):
        for sgn in (-1, 1):
            s_ = c + sgn * (aw / 2 - 0.5)
            B.fbox(STN, F, s_ - 0.02 if sgn > 0 else s_, s_ if sgn > 0 else s_ + 0.02, -depth, -0.5, zz, zz + 0.12)
    # archivolt: projecting moulded-brick hood ring + brownstone impost blocks
    hood = [(c + (aw / 2 + 0.8) * math.cos(math.pi * i / 24), zs + (aw / 2 + 0.8) * math.sin(math.pi * i / 24)) for i in range(25)]
    hood_in = [(c + (aw / 2 + 0.05) * math.cos(math.pi * i / 24), zs + (aw / 2 + 0.05) * math.sin(math.pi * i / 24)) for i in range(25)]
    for i in range(24):
        q = [hood_in[i], hood[i], hood[i + 1], hood_in[i + 1]]
        B.hexa(BR if i % 2 else CARV, [F.p(q[0][0], 0.0, q[0][1]), F.p(q[3][0], 0.0, q[3][1]), F.p(q[3][0], 0.12, q[3][1]), F.p(q[0][0], 0.12, q[0][1]),
                                      F.p(q[1][0], 0.0, q[1][1]), F.p(q[2][0], 0.0, q[2][1]), F.p(q[2][0], 0.12, q[2][1]), F.p(q[1][0], 0.12, q[1][1])])
    for sgn in (-1, 1):
        s_ = c + sgn * (aw / 2 + 0.45)
        B.fbox(STN, F, s_ - 0.5, s_ + 0.5, 0.0, 0.14, zs - 0.3, zs)
        B.fbox(STN, F, s_ - 0.55, s_ + 0.55, 0.0, 0.10, 0.0, 1.05)
    # carved spandrel panels and big panel above the arch
    carved_panel(B, F, 0.45, c - aw / 2 - 0.95, 2.4, 4.3)
    carved_panel(B, F, c + aw / 2 + 0.95, Ln - 0.45, 2.4, 4.3)
    # stone floor of the porch, granite steps, doors at the back
    zf = 0.72
    B.fbox(STN, F, c - aw / 2 + 0.5, c + aw / 2 - 0.5, -depth, 0.0, 0.0, zf)
    for k in range(4):
        B.fbox("g_curb", F, c - aw / 2 - 0.4, c + aw / 2 + 0.4, 0.0, 1.5 - 0.36 * k, 0.18 * k, 0.18 * (k + 1))
    Fd = Frame(*F.p(0, -depth, 0)[:2], *F.t)
    dw = aw - 1.0
    wall(B, Fd, BR, inner, [shape(c - 1.0, c + 1.0, zf, zf + 3.0, "rect")])
    B.fbox(DOOR, Fd, c - 1.0, c + 1.0, -0.12, -0.08, zf, zf + 3.0)
    for sgn in (-1, 1):
        for zz in (zf + 0.25, zf + 1.6):
            B.fbox(DOOR, Fd, c + sgn * 0.1 - (0 if sgn > 0 else 0.78), c + sgn * 0.1 + (0.78 if sgn > 0 else 0), -0.08, -0.04, zz, zz + 1.15)
    B.fbox(STN, Fd, c - 1.1, c + 1.1, -0.1, 0.02, zf + 3.0, zf + 3.2)
    # fanlight in the tympanum
    fan = [(p[0], p[1]) for p in inner[2:]]
    lay = sc_site._winlayer(B, "c_glass")
    pts = [Fd.p(c - dw / 2, -0.15, zf + 3.2), Fd.p(c + dw / 2, -0.15, zf + 3.2)] + [Fd.p(s, -0.15, max(z, zf + 3.2)) for s, z in fan[1:-1]][::-1]
    B.poly("c_glass", [Fd.p(c + dw / 2, -0.15, zf + 3.2), Fd.p(c - dw / 2, -0.15, zf + 3.2), Fd.p(c - dw / 2, -0.15, zs)] +
           [Fd.p(s, -0.15, z) for s, z in fan[::-1][1:-1]] + [Fd.p(c + dw / 2, -0.15, zs)])
    for k in range(-3, 4):
        ang = math.pi / 2 + k * math.pi / 8
        B.beam(MUN, Fd.p(c, -0.1, zf + 3.2), Fd.p(c + (dw / 2) * math.cos(ang), -0.1, zs + (dw / 2) * math.sin(ang)), w=0.05, h=0.05)
    for sgn in (-1, 1):                                               # pavilion side returns
        s_ = 0.0 if sgn < 0 else Ln
        Fr, Lr = L.frame(PAV[0], 0.0, PAV[0], -PAVD) if sgn < 0 else L.frame(PAV[1], -PAVD, PAV[1], 0.0)
        B.poly(BR, [Fr.p(0, 0, 0), Fr.p(Lr, 0, 0), Fr.p(Lr, 0, HE), Fr.p(0, 0, HE)])
    corbel_cornice(B, F, -0.3, Ln + 0.3)
    _gable(L, B, PAV[0], PAV[1], -PAVD, sgn=-1)

    # ======================================================= EAST FRONT (Quincy St)
    F, Ln = L.frame(LX, LY, 0.0, LY)                                  # s runs from the south end to the north end
    groups = []
    for xc, n in ((5.45, 5), (19.45, 3), (LX - 19.45, 3), (LX - 5.45, 5)):
        for fi in range(3): groups.append((fi, group(n, LX - xc)))
    c = LX - (PAV[0] + PAV[1]) / 2
    tri = group(3, c, ww=1.1, mw=0.4)
    groups += [(1, tri), (2, tri)]
    door_h = shape(c - 1.25, c + 1.25, 0.0, 3.6, "rect")
    gap = [(c - 1.9, c + 1.9)]
    facade(B, F, Ln, groups, extra_holes=[door_h], extra_gaps=gap)
    reveal(B, F, door_h, 0.9, STN)
    Fd = Frame(*F.p(0, -0.9, 0)[:2], *F.t)
    B.fbox(STN, F, c - 1.25, c + 1.25, -0.9, 0.0, 0.0, 0.72)
    for k in range(4):
        B.fbox("g_curb", F, c - 1.9, c + 1.9, 0.0, 1.5 - 0.36 * k, 0.18 * k, 0.18 * (k + 1))
    B.fbox(DOOR, Fd, c - 1.25, c + 1.25, -0.05, 0.0, 0.72, 3.0)
    for sgn in (-1, 1):
        for zz in (0.95, 1.95):
            B.fbox(DOOR, Fd, c + (0.08 if sgn > 0 else -1.1), c + (1.1 if sgn > 0 else -0.08), 0.0, 0.04, zz, zz + 0.85)
    sc_site.sash(B, Fd, c - 1.25, c + 1.25, 3.05, 3.6, 0.02, 5, 1, _r(), 0, 1, 0, 1, SASH, MUN)
    B.fbox(STN, F, c - 1.6, c + 1.6, -0.01, 0.12, 3.6, 4.1)                  # massive brownstone lintel
    B.fbox(STN, F, c - 1.75, c + 1.75, 0.0, 0.18, 4.1, 4.22)
    carved_panel(B, F, c - 2.6, c - 1.75, 1.3, 3.9, kind="dot"); carved_panel(B, F, c + 1.75, c + 2.6, 1.3, 3.9, kind="dot")
    corbel_cornice(B, F, -0.4, Ln + 0.4)
    _gable(L, B, PAV[0], PAV[1], LY, sgn=1)

    # ======================================================= ENDS
    # south end (faces Mass Ave): central tier of triple windows, pairs either side
    F, Ln = L.frame(LX, 0.0, LX, LY)
    c = Ln / 2; groups = []
    for fi in range(3):
        groups += [(fi, group(3, c, ww=1.0, mw=0.36)), (fi, group(2, 4.2)), (fi, group(2, Ln - 4.2))]
    facade(B, F, Ln, groups)
    corbel_cornice(B, F, -0.4, Ln + 0.4)
    # north end: a triplet, the great carved coat-of-arms panel above, pairs either side
    F, Ln = L.frame(0.0, LY, 0.0, 0.0)
    c = Ln / 2; groups = [(0, group(3, c, ww=1.0, mw=0.36))]
    for fi in range(3):
        groups += [(fi, group(2, 4.2)), (fi, group(2, Ln - 4.2))]
    facade(B, F, Ln, groups)
    carved_panel(B, F, c - 2.4, c + 2.4, 5.9, 11.6, d=0.08)
    corbel_cornice(B, F, -0.4, Ln + 0.4)

    # ======================================================= towers
    for x in TOW:
        tower(L, B, x, 0.33, -1)
        tower(L, B, x, LY - 0.33, 1)

    # ======================================================= hipped tile roof
    x0, x1, y0, y1 = -OV, LX + OV, -OV, LY + OV
    ze = HE - 0.05
    t = (y1 - y0) / 2; rise = t * math.tan(math.radians(PITCH)); zr = ze + rise; ym = (y0 + y1) / 2
    R0, R1 = (x0 + t, ym, zr), (x1 - t, ym, zr)
    A, Bq, C, D = (x0, y0, ze), (x1, y0, ze), (x1, y1, ze), (x0, y1, ze)
    sl = math.hypot(t, rise)
    def slope_uv(pts, e0, e1):
        # u along the eave edge e0->e1, v up the slope
        ex, ey = e1[0] - e0[0], e1[1] - e0[1]; el = math.hypot(ex, ey); ex, ey = ex / el, ey / el
        return [((p[0] - e0[0]) * ex + (p[1] - e0[1]) * ey, (p[2] - ze) / rise * sl) for p in pts]
    for pts, e0, e1 in (((A, Bq, R1, R0), A, Bq), ((Bq, C, R1), Bq, C), ((C, D, R0, R1), C, D), ((D, A, R0), D, A)):
        L.poly(TILE, list(pts), slope_uv(pts, e0, e1))
    L.poly(BR, [A, D, C, Bq])                                          # soffit
    for e0, e1 in ((A, Bq), (Bq, C), (C, D), (D, A)):                 # fascia + copper gutter
        L.poly(TC, [e0, e1, (e1[0], e1[1], ze - 0.12), (e0[0], e0[1], ze - 0.12)])
        L.B.beam(GUT, L.w(e0[0], e0[1], ze - 0.06), L.w(e1[0], e1[1], ze - 0.06), w=0.2, h=0.17)
    # terra-cotta hip rolls, ridge roll and cresting
    for e0, e1 in ((A, R0), (Bq, R1), (C, R1), (D, R0)):
        L.B.beam(TC, L.w(e0[0], e0[1], e0[2] + 0.08), L.w(e1[0], e1[1], e1[2] + 0.08), w=0.2, h=0.14)
    L.B.beam(TC, L.w(R0[0] - 0.1, ym, zr + 0.08), L.w(R1[0] + 0.1, ym, zr + 0.08), w=0.3, h=0.18)
    n = int((R1[0] - R0[0]) / 0.45)
    for i in range(n + 1):
        x = R0[0] + (R1[0] - R0[0]) * i / n
        L.hexa(CREST, [(x - 0.06, ym - 0.03, zr + 0.15), (x + 0.06, ym - 0.03, zr + 0.15), (x + 0.06, ym + 0.03, zr + 0.15), (x - 0.06, ym + 0.03, zr + 0.15),
                       (x - 0.1, ym - 0.03, zr + 0.62), (x + 0.1, ym - 0.03, zr + 0.62), (x + 0.1, ym + 0.03, zr + 0.62), (x - 0.1, ym + 0.03, zr + 0.62)])
    L.box(CREST, R0[0], R1[0], ym - 0.035, ym + 0.035, zr + 0.4, zr + 0.48)
    for x in (R0[0], R1[0]):
        xw, yw, _ = L.w(x, ym)
        B.cyl(TC, xw, yw, 0.2, zr, zr + 0.9, seg=10, r_top=0.1)
        B.cyl(TC, xw, yw, 0.14, zr + 0.9, zr + 1.2, seg=10, r_top=0.02)

    tn = math.tan(math.radians(PITCH))
    def zroof_y(y):                                                    # roof height over a long-side point
        return ze + (min(y - y0, y1 - y)) * tn
    # dormers: two per long side (between tower and pavilion), one on each hipped end - all quadruple
    for xc in (19.3, LX - 19.3):
        _dormer(L, B, xc, 0, ze, tn, side="W")
        _dormer(L, B, xc, 0, ze, tn, side="E")
    _dormer(L, B, 0, ym, ze, tn, side="N")
    _dormer(L, B, LX, ym, ze, tn, side="S")
    # two great end chimneys (twin flues joined below the roof), rising through the hip
    for xc in (7.6, LX - 7.6):
        _chimney(L, B, xc, ym, ze + (xc if xc < LX / 2 else LX - xc + 0.0) * tn * 0.0 + 4.0, 25.9)


def _gable(L, B, xa, xb, yface, sgn):
    """Pediment-gable over the central pavilion rising through the eave, with the carved SEVER HALL panel.
    sgn=-1: west (face at yface, outward -y); +1: east."""
    w = xb - xa; c = (xa + xb) / 2; hg = 4.9; zb = HE - 0.05
    if sgn < 0: F, Ln = L.frame(xa, yface, xb, yface)
    else: F, Ln = L.frame(xb, yface, xa, yface)
    zt = zb + hg
    wall(B, F, BR, [(0, zb - 0.4), (Ln, zb - 0.4), (Ln / 2, zt)], [
        shape(Ln / 2 - 1.9, Ln / 2 - 0.75, zb + 0.35, zb + 2.0, "round", 10),
        shape(Ln / 2 - 0.55, Ln / 2 + 0.55, zb + 0.35, zb + 2.25, "round", 10),
        shape(Ln / 2 + 0.75, Ln / 2 + 1.9, zb + 0.35, zb + 2.0, "round", 10)])
    for a, b, zs in ((Ln / 2 - 1.9, Ln / 2 - 0.75, zb + 2.0), (Ln / 2 - 0.55, Ln / 2 + 0.55, zb + 2.25), (Ln / 2 + 0.75, Ln / 2 + 1.9, zb + 2.0)):
        pts = shape(a, b, zb + 0.35, zs, "round", 10)
        reveal(B, F, pts, 0.28, BR)
        B.poly(STN, [F.p(a, 0, zb + 0.35), F.p(a, -0.28, zb + 0.35), F.p(b, -0.28, zb + 0.35), F.p(b, 0, zb + 0.35)])
        lay = sc_site._winlayer(B, "c_glass"); r = _r()
        f = B.poly("c_glass", [F.p(s, -0.24, z) for s, z in pts], [((s - a) / (b - a), (z - zb - 0.35) / (zs + (b - a) / 2 - zb - 0.35)) for s, z in pts])
        if f is not None: f[lay] = r
        B.fbox(MUN, F, a, b, -0.24, -0.2, zs - 0.02, zs + 0.02)
        B.fbox(MUN, F, (a + b) / 2 - 0.02, (a + b) / 2 + 0.02, -0.24, -0.2, zb + 0.35, zs + (b - a) / 2)
        # radiating brick voussoirs
        rr = (b - a) / 2; m = (a + b) / 2
        for i in range(9):
            a0 = math.pi * i / 9; a1 = math.pi * (i + 1) / 9
            q = [(m + rr * math.cos(a0), zs + rr * math.sin(a0)), (m + (rr + 0.25) * math.cos(a0), zs + (rr + 0.25) * math.sin(a0)),
                 (m + (rr + 0.25) * math.cos(a1), zs + (rr + 0.25) * math.sin(a1)), (m + rr * math.cos(a1), zs + rr * math.sin(a1))]
            B.hexa(STN if i % 2 == 0 else BR, [F.p(q[0][0], 0, q[0][1]), F.p(q[3][0], 0, q[3][1]), F.p(q[3][0], 0.06, q[3][1]), F.p(q[0][0], 0.06, q[0][1]),
                                               F.p(q[1][0], 0, q[1][1]), F.p(q[2][0], 0, q[2][1]), F.p(q[2][0], 0.06, q[2][1]), F.p(q[1][0], 0.06, q[1][1])])
    B.fbox(STN, F, Ln / 2 - 2.1, Ln / 2 + 2.1, -0.02, 0.07, zb + 0.2, zb + 0.35)
    carved_panel(B, F, Ln / 2 - 1.5, Ln / 2 + 1.5, zb + 2.75, zb + 3.45, d=0.06, kind="dot")      # SEVER HALL panel
    # coping along the rakes
    for s0, s1 in ((0 - 0.3, Ln / 2), (Ln / 2, Ln + 0.3)):
        z0 = zb - 0.4 + (0 if s0 < Ln / 2 else hg + 0.4) - 0.0
    tg = (hg + 0.4) / (Ln / 2)
    B.hexa(STN, [F.p(-0.3, -0.05, zb - 0.55), F.p(Ln / 2, -0.05, zt - 0.15), F.p(Ln / 2, 0.22, zt - 0.15), F.p(-0.3, 0.22, zb - 0.55),
                 F.p(-0.3, -0.05, zb - 0.2), F.p(Ln / 2, -0.05, zt + 0.2), F.p(Ln / 2, 0.22, zt + 0.2), F.p(-0.3, 0.22, zb - 0.2)])
    B.hexa(STN, [F.p(Ln / 2, -0.05, zt - 0.15), F.p(Ln + 0.3, -0.05, zb - 0.55), F.p(Ln + 0.3, 0.22, zb - 0.55), F.p(Ln / 2, 0.22, zt - 0.15),
                 F.p(Ln / 2, -0.05, zt + 0.2), F.p(Ln + 0.3, -0.05, zb - 0.2), F.p(Ln + 0.3, 0.22, zb - 0.2), F.p(Ln / 2, 0.22, zt + 0.2)])
    for s_ in (-0.3, Ln - 0.25):
        B.fbox(STN, F, s_, s_ + 0.55, -0.05, 0.25, zb - 0.9, zb - 0.2)            # kneelers
    xw, yw, _ = F.p(Ln / 2, 0.08, 0)
    B.cyl(TC, xw, yw, 0.18, zt + 0.2, zt + 0.9, seg=10, r_top=0.08)
    # gable roof running back into the main hip
    back = 7.0
    yf = yface + sgn * 0.0
    ye = yface - sgn * back            # into the building
    for xe in (xa - 0.05, xb + 0.05):
        zfe = zb - 0.4 + 0.0
        pts = [(xe, yf, zb - 0.35), (c, yf, zt + 0.05), (c, ye, zt + 0.05), (xe, ye, zb - 0.35)]
        if (xe < c) == (sgn < 0): pts = pts[::-1]
        sl = math.hypot(c - xe, hg)
        L.poly(TILE, pts, [((p[1] - yf) * -sgn, (p[2] - zb + 0.35) / (hg + 0.4) * sl) for p in pts])
    L.B.beam(TC, L.w(c, yf, zt + 0.12), L.w(c, ye, zt + 0.12), w=0.24, h=0.14)


def _dormer(L, B, xc, yc, ze, tn, side):
    """Hipped dormer with four sash windows (quadruple), standing on the roof slope."""
    w = 3.3; h = 1.9; setb = 1.0
    if side in ("W", "E"):
        if side == "W": F, _ = L.frame(xc - w / 2, -OV + setb, xc + w / 2, -OV + setb)
        else: F, _ = L.frame(xc + w / 2, LY + OV - setb, xc - w / 2, LY + OV - setb)
    else:
        if side == "N": F, _ = L.frame(-OV + setb, yc + w / 2, -OV + setb, yc - w / 2)
        else: F, _ = L.frame(LX + OV - setb, yc - w / 2, LX + OV - setb, yc + w / 2)
    zf = ze + setb * tn                                               # roof surface at the dormer face
    zt = zf + h; dep = (zt + 0.3 - ze) / tn - setb + 0.5                  # back reaches into the roof
    holes = []
    ws = group(4, w / 2, ww=0.6, mw=0.17)
    for a, b in ws:
        holes.append(window(B, F, a, b, zf + 0.25, zt - 0.2, d=0.15, up=(1, 2), low=(1, 1), sill=False))
    wall(B, F, BR, [(0, zf - 0.3), (w, zf - 0.3), (w, zt), (0, zt)], holes)
    B.fbox(STN, F, 0.05, w - 0.05, -0.02, 0.06, zf + 0.12, zf + 0.25)
    B.fbox(STN, F, 0.05, w - 0.05, -0.02, 0.06, zt - 0.2, zt - 0.02)
    for s_ in (0.0, w):                                               # brick cheeks
        B.fbox(BR, F, s_ - 0.15 if s_ == 0 else s_, s_ if s_ == 0 else s_ + 0.15, -dep, 0.0, zf - 0.3, zt)
    # hipped dormer roof
    ov = 0.3; hr = 1.3
    p = [F.p(-ov, ov, zt), F.p(w + ov, ov, zt), F.p(w + ov, -dep, zt), F.p(-ov, -dep, zt)]
    q0 = F.p(w / 2 - 0.2, ov - (w / 2 + ov), zt + hr); q1 = F.p(w / 2 + 0.2, -dep, zt + hr)
    rp = F.p(w / 2, ov - (w / 2 + ov) * 0.9, zt + hr)
    apexf = F.p(w / 2, -(w / 2 + ov) + ov, zt + hr)
    apexb = F.p(w / 2, -dep, zt + hr)
    B.poly(TILE, [p[0], p[1], apexf])
    B.poly(TILE, [p[3], p[0], apexf, apexb])
    B.poly(TILE, [p[1], p[2], apexb, apexf])
    B.poly(BR, [p[0], p[3], p[2], p[1]])
    for e in (p[0], p[1]):
        B.beam(TC, (e[0], e[1], e[2] + 0.05), (apexf[0], apexf[1], apexf[2] + 0.05), w=0.12, h=0.09)
    B.beam(TC, (apexf[0], apexf[1], apexf[2] + 0.05), (apexb[0], apexb[1], apexb[2] + 0.05), w=0.16, h=0.1)
    B.beam(GUT, F.p(-ov, ov + 0.05, zt - 0.05), F.p(w + ov, ov + 0.05, zt - 0.05), w=0.12, h=0.12)


def _chimney(L, B, xc, yc, zb, zt):
    """Massive end chimney: wide brick stack with corbelled cap and two flues."""
    wx, wy = 1.5, 3.2
    L.box(BR, xc - wx / 2, xc + wx / 2, yc - wy / 2, yc + wy / 2, zb, zt - 1.4)
    L.box(STN, xc - wx / 2 - 0.08, xc + wx / 2 + 0.08, yc - wy / 2 - 0.08, yc + wy / 2 + 0.08, zt - 3.0, zt - 2.8)
    L.box(BR, xc - wx / 2 - 0.12, xc + wx / 2 + 0.12, yc - wy / 2 - 0.12, yc + wy / 2 + 0.12, zt - 1.4, zt - 1.1)
    for yy in (yc - 0.85, yc + 0.85):
        L.box(BR, xc - 0.6, xc + 0.6, yy - 0.6, yy + 0.6, zt - 1.1, zt - 0.2)
        L.box(STN, xc - 0.7, xc + 0.7, yy - 0.7, yy + 0.7, zt - 0.2, zt)
        L.box(INT, xc - 0.35, xc + 0.35, yy - 0.35, yy + 0.35, zt, zt + 0.02)
    # recessed panels on the faces (Richardson stacks are panelled)
    for s in (-1, 1):
        L.box(BR, xc - wx / 2 - 0.05, xc + wx / 2 + 0.05, yc + s * 0.15, yc + s * 1.3, zb + 1.0, zt - 2.0) if False else None
