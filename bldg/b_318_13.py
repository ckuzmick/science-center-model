"""318-13: Memorial Church, Harvard Yard (Coolidge, Shepley, Bulfinch & Abbott, dedicated 11 Nov 1932).
Georgian Revival: Flemish-bond red brick with white-painted wood trim.  Nave runs (roughly) east-west on the north
side of Tercentenary Theatre; the broad south front facing Widener carries a heavy hexastyle Doric portico with a
pediment, and behind it the white steeple (brick tower -> balustrade -> square belfry with arched louvred openings
-> smaller square second stage -> octagonal arcaded lantern -> very tall slender octagonal spire, gilded vane).
A second, tetrastyle Doric porch is the west entrance; Appleton Chapel is the lower hip-roofed block at the east end.
Tall round-arched multi-pane windows with brick arches + stone keystones, granite water table, modillion cornice,
slate roofs.
All geometry is authored in a church-local frame (u = along the nave, towards true east; v = towards true north),
read off the GIS footprint, and rotated into the model frame."""
from sc_lib import *
import math

PFX = "b318_13_"
BRICK = "c_brick1"
LIME = "c_lime"
GRAN = "g_curb"
SLATE = "c_slate"
GLASS = PFX + "glass"
WH = PFX + "white"
MUN = PFX + "muntin"
SASH = PFX + "sash"
DOOR = PFX + "door"
INT = PFX + "int"
LOUV = PFX + "louver"
RAIL = PFX + "rail"
MOD = PFX + "modillion"
FLASH = PFX + "flash"
GOLD = "c_gold"

ANG = math.radians(-28.7)                     # nave axis in the model frame (from the long footprint edges)
CU, SU = math.cos(ANG), math.sin(ANG)


def materials(M):
    M[GLASS] = mat_glass("B318_13_Glass", tint=(0.55, 0.6, 0.6), reflect=0.55, dark=0.35)
    M[WH] = mat_paint("B318_13_WhiteTrim", (0.80, 0.79, 0.75), rough=0.5, dirt=0.18)
    M[SASH] = mat_paint("B318_13_Sash", (0.84, 0.83, 0.79), rough=0.4, dirt=0.1)
    M[MUN] = mat_paint("B318_13_muntin", (0.84, 0.83, 0.79), rough=0.4, dirt=0.05)
    M[DOOR] = mat_paint("B318_13_Door", (0.035, 0.05, 0.04), rough=0.35, dirt=0.08)
    M[INT] = mat_flat("B318_13_Interior", (0.035, 0.03, 0.025), rough=0.9)
    M[LOUV] = mat_paint("B318_13_Louver", (0.55, 0.55, 0.52), rough=0.6, dirt=0.3)
    M[RAIL] = mat_paint("B318_13_rail", (0.80, 0.79, 0.75), rough=0.5, dirt=0.15)
    M[MOD] = mat_paint("B318_13_modillion", (0.80, 0.79, 0.75), rough=0.5, dirt=0.2)
    M[FLASH] = mat_paint("B318_13_Flashing", (0.16, 0.17, 0.17), rough=0.5, metallic=0.6, dirt=0.2)


# ------------------------------------------------------------------ local frame helpers
def W(u, v, z=0.0):
    return (u * CU - v * SU, u * SU + v * CU, z)


def LF(u, v, tu, tv):
    x, y, _ = W(u, v); tx, ty, _ = W(tu, tv)
    return Frame(x, y, tx, ty)


def lbox(B, m, u0, u1, v0, v1, z0, z1):
    if u1 < u0: u0, u1 = u1, u0
    if v1 < v0: v0, v1 = v1, v0
    B.hexa(m, [W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0),
               W(u0, v0, z1), W(u1, v0, z1), W(u1, v1, z1), W(u0, v1, z1)])


def lathe(B, m, cx, cy, prof, seg=16, rot=0.0, cap=True):
    """Surface of revolution about the vertical through world (cx, cy); prof = [(r, z), ...] bottom to top."""
    rings = [[(cx + r * math.cos(rot + 2 * math.pi * i / seg), cy + r * math.sin(rot + 2 * math.pi * i / seg), z) for i in range(seg)] for r, z in prof]
    for k in range(len(rings) - 1):
        a, b = rings[k], rings[k + 1]
        for i in range(seg):
            j = (i + 1) % seg
            if prof[k + 1][0] < 1e-4: B.poly(m, [a[i], a[j], b[i]])
            elif prof[k][0] < 1e-4: B.poly(m, [a[i], b[j], b[i]])
            else: B.poly(m, [a[i], a[j], b[j], b[i]])
    if cap and prof[-1][0] > 1e-4: B.poly(m, rings[-1])


def fhexa(B, m, F, q):
    """hexa from 8 frame points (s, d, z): low ring outer-left, outer-right, inner-right, inner-left; then high ring."""
    B.hexa(m, [F.p(*p) for p in q])


def sloped(B, m, F, s0, z0, s1, z1, d0, d1, h):
    """Sloped bar in a wall frame: underside line (s0,z0)->(s1,z1), depth d0..d1 (d1 outward), thickness h."""
    fhexa(B, m, F, [(s0, d1, z0), (s1, d1, z1), (s1, d0, z1), (s0, d0, z0),
                    (s0, d1, z0 + h), (s1, d1, z1 + h), (s1, d0, z1 + h), (s0, d0, z0 + h)])


# ------------------------------------------------------------------ walls with deep arched openings
def wall(B, F, L, z0, z1, T, ops, m=BRICK):
    """Solid wall (thickness T behind the face plane) with openings ops = [(a, b, zb, zt, arch)], zt = springing.
    Openings sharing the same s-range are stacked in one column (e.g. a door with a window above it)."""
    cols = {}
    for o in ops:
        cols.setdefault((round(o[0], 3), round(o[1], 3)), []).append(o)
    cur = 0.0
    for (a, b) in sorted(cols):
        if a > cur + 1e-4: B.fbox(m, F, cur, a, -T, 0, z0, z1)
        zc = z0
        for (_, _, zb, zt, arch) in sorted(cols[(a, b)], key=lambda o: o[2]):
            if zb > zc + 1e-4: B.fbox(m, F, a, b, -T, 0, zc, zb)
            if arch:
                r = (b - a) / 2; c = (a + b) / 2; ztop = zt + r + 0.02; n = 10
                for k in range(n):
                    t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
                    s0, s1 = c - r * math.cos(t0), c - r * math.cos(t1)
                    q0, q1 = zt + r * math.sin(t0), zt + r * math.sin(t1)
                    fhexa(B, m, F, [(s0, 0, q0), (s1, 0, q1), (s1, -T, q1), (s0, -T, q0),
                                    (s0, 0, ztop), (s1, 0, ztop), (s1, -T, ztop), (s0, -T, ztop)])
                zc = ztop
            else:
                zc = zt
        if z1 > zc: B.fbox(m, F, a, b, -T, 0, zc, z1)
        cur = max(cur, b)
    if L > cur + 1e-4: B.fbox(m, F, cur, L, -T, 0, z0, z1)


def outline(a, b, zb, zt, arch, n=12):
    pts = [(a, zb), (b, zb)]
    if arch:
        r = (b - a) / 2; c = (a + b) / 2
        pts += [(c + r * math.cos(math.pi * k / n), zt + r * math.sin(math.pi * k / n)) for k in range(n + 1)]
    else:
        pts += [(b, zt), (a, zt)]
    return pts


def glaze(B, F, a, b, zb, zt, arch, dg, T, nx=4, pane=0.55, ring=True):
    """Sash window filling an opening: glass at depth dg, white frame, muntin grid, dark room behind."""
    o = outline(a, b, zb, zt, arch)
    B.poly(GLASS, [F.p(s, -dg, z) for s, z in o])
    B.poly(INT, [F.p(s, -T - 0.8, z) for s, z in o])
    fw = 0.09; fd0, fd1 = -dg - 0.04, -dg + 0.07
    B.fbox(SASH, F, a, a + fw, fd0, fd1, zb, zt); B.fbox(SASH, F, b - fw, b, fd0, fd1, zb, zt)
    B.fbox(SASH, F, a, b, fd0, fd1, zb, zb + fw)
    r = (b - a) / 2; c = (a + b) / 2
    if arch:
        n = 10
        for k in range(n):
            t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
            ro, ri = r, r - fw
            fhexa(B, SASH, F, [(c - ro * math.cos(t0), fd1, zt + ro * math.sin(t0)), (c - ro * math.cos(t1), fd1, zt + ro * math.sin(t1)),
                               (c - ro * math.cos(t1), fd0, zt + ro * math.sin(t1)), (c - ro * math.cos(t0), fd0, zt + ro * math.sin(t0)),
                               (c - ri * math.cos(t0), fd1, zt + ri * math.sin(t0)), (c - ri * math.cos(t1), fd1, zt + ri * math.sin(t1)),
                               (c - ri * math.cos(t1), fd0, zt + ri * math.sin(t1)), (c - ri * math.cos(t0), fd0, zt + ri * math.sin(t0))])
        B.fbox(SASH, F, a, b, fd0, fd1, zt - fw / 2, zt + fw / 2)                 # transom at the springing
    else:
        B.fbox(SASH, F, a, b, fd0, fd1, zt - fw, zt)
    # muntins
    mw = 0.022; md0, md1 = -dg - 0.02, -dg + 0.035
    for k in range(1, nx):
        s = a + (b - a) * k / nx
        top = zt + (math.sqrt(max(0.0, r * r - (s - c) ** 2)) if arch else 0.0)
        B.fbox(MUN, F, s - mw, s + mw, md0, md1, zb, top)
    rows = max(1, int(round((zt - zb) / pane)))
    for k in range(1, rows):
        z = zb + (zt - zb) * k / rows
        B.fbox(MUN, F, a, b, md0, md1, z - mw, z + mw)
    if arch and ring:                                                             # inner fanlight ring
        ri = r * 0.5; n = 8
        for k in range(n):
            t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
            fhexa(B, MUN, F, [(c - ri * math.cos(t0), md1, zt + ri * math.sin(t0)), (c - ri * math.cos(t1), md1, zt + ri * math.sin(t1)),
                              (c - ri * math.cos(t1), md0, zt + ri * math.sin(t1)), (c - ri * math.cos(t0), md0, zt + ri * math.sin(t0)),
                              (c - ri * math.cos(t0), md1, zt + ri * math.sin(t0) + 2 * mw), (c - ri * math.cos(t1), md1, zt + ri * math.sin(t1) + 2 * mw),
                              (c - ri * math.cos(t1), md0, zt + ri * math.sin(t1) + 2 * mw), (c - ri * math.cos(t0), md0, zt + ri * math.sin(t0) + 2 * mw)])


def arch_trim(B, F, a, b, zt, sill_z=None, key=True, band=0.42, m=BRICK):
    """Rubbed-brick arch ring (slightly proud), stone keystone + imposts, stone sill."""
    r = (b - a) / 2; c = (a + b) / 2; n = 10
    for k in range(n):
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
        ri, ro = r, r + band
        fhexa(B, m, F, [(c - ri * math.cos(t0), 0.035, zt + ri * math.sin(t0)), (c - ri * math.cos(t1), 0.035, zt + ri * math.sin(t1)),
                        (c - ri * math.cos(t1), 0.0, zt + ri * math.sin(t1)), (c - ri * math.cos(t0), 0.0, zt + ri * math.sin(t0)),
                        (c - ro * math.cos(t0), 0.035, zt + ro * math.sin(t0)), (c - ro * math.cos(t1), 0.035, zt + ro * math.sin(t1)),
                        (c - ro * math.cos(t1), 0.0, zt + ro * math.sin(t1)), (c - ro * math.cos(t0), 0.0, zt + ro * math.sin(t0))])
    if key:
        kz = zt + r
        fhexa(B, LIME, F, [(c - 0.16, 0.08, kz - 0.06), (c + 0.16, 0.08, kz - 0.06), (c + 0.16, 0.0, kz - 0.06), (c - 0.16, 0.0, kz - 0.06),
                           (c - 0.24, 0.08, kz + band + 0.08), (c + 0.24, 0.08, kz + band + 0.08), (c + 0.24, 0.0, kz + band + 0.08), (c - 0.24, 0.0, kz + band + 0.08)])
        for s0, s1 in ((a - band - 0.05, a + 0.02), (b - 0.02, b + band + 0.05)):
            B.fbox(LIME, F, s0, s1, 0.0, 0.06, zt - 0.22, zt)
    if sill_z is not None:
        B.fbox(LIME, F, a - 0.12, b + 0.12, -0.05, 0.09, sill_z - 0.14, sill_z)


def window(B, F, a, b, zb, zt, T, nx=4):
    glaze(B, F, a, b, zb, zt, True, 0.28, T, nx=nx)
    arch_trim(B, F, a, b, zt, sill_z=zb)


def doorway(B, F, a, b, z0, zt, T, surround=True):
    """Arched doorway: panelled double door, fanlight, white architrave surround with entablature/keystone."""
    dg = 0.3
    B.fbox(DOOR, F, a, b, -dg - 0.06, -dg, z0, zt)
    c = (a + b) / 2
    B.fbox(DOOR, F, c - 0.015, c + 0.015, -dg, -dg + 0.03, z0, zt)
    for s0, s1 in ((a + 0.12, c - 0.1), (c + 0.1, b - 0.12)):                    # raised panels
        for z_0, z_1 in ((z0 + 0.25, z0 + 1.0), (z0 + 1.2, zt - 0.3)):
            B.fbox(DOOR, F, s0, s1, -dg, -dg + 0.035, z_0, z_1)
    glaze(B, F, a, b, zt, zt, True, dg, T, nx=4, pane=10, ring=True)
    B.fbox(SASH, F, a, b, -dg - 0.04, -dg + 0.07, zt - 0.1, zt + 0.02)
    if surround:
        r = (b - a) / 2; ztop = zt + r
        B.fbox(WH, F, a - 0.28, a, -0.02, 0.1, z0, ztop + 0.2); B.fbox(WH, F, b, b + 0.28, -0.02, 0.1, z0, ztop + 0.2)
        B.fbox(WH, F, a - 0.28, b + 0.28, -0.02, 0.1, ztop + 0.02, ztop + 0.2)
        B.fbox(WH, F, a - 0.36, b + 0.36, -0.02, 0.18, ztop + 0.2, ztop + 0.7)    # frieze
        B.fbox(WH, F, a - 0.5, b + 0.5, -0.02, 0.32, ztop + 0.7, ztop + 0.9)      # cornice
        for k in range(1, 9):                                                    # spandrel infill panels (white)
            pass
        fhexa(B, WH, F, [(a, 0.05, zt), (b, 0.05, zt), (b, -0.01, zt), (a, -0.01, zt),
                         (a, 0.05, zt + 0.0001), (b, 0.05, zt + 0.0001), (b, -0.01, zt + 0.0001), (a, -0.01, zt + 0.0001)])
        n = 8
        for k in range(n):                                                       # white spandrels between arch and square head
            t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
            s0, s1 = c - r * math.cos(t0), c - r * math.cos(t1)
            fhexa(B, WH, F, [(s0, 0.04, zt + r * math.sin(t0)), (s1, 0.04, zt + r * math.sin(t1)), (s1, -0.01, zt + r * math.sin(t1)), (s0, -0.01, zt + r * math.sin(t0)),
                             (s0, 0.04, ztop + 0.02), (s1, 0.04, ztop + 0.02), (s1, -0.01, ztop + 0.02), (s0, -0.01, ztop + 0.02)])
        B.hexa(LIME, [F.p(c - 0.15, 0.1, ztop - 0.25), F.p(c + 0.15, 0.1, ztop - 0.25), F.p(c + 0.15, 0.0, ztop - 0.25), F.p(c - 0.15, 0.0, ztop - 0.25),
                      F.p(c - 0.2, 0.1, ztop + 0.2), F.p(c + 0.2, 0.1, ztop + 0.2), F.p(c + 0.2, 0.0, ztop + 0.2), F.p(c - 0.2, 0.0, ztop + 0.2)])
    # stone threshold
    B.fbox(LIME, F, a - 0.1, b + 0.1, -dg - 0.05, 0.12, z0 - 0.04, z0 + 0.02)


# ------------------------------------------------------------------ classical members
def cornice(B, F, s0, s1, zb, proj=0.75, mods=True, frieze=True):
    """Georgian eave entablature on a wall face (d=0 plane): frieze, bed mould, modillions, corona, cyma."""
    z = zb
    if frieze:
        B.fbox(WH, F, s0, s1, -0.05, 0.06, z, z + 0.55); z += 0.55
    B.fbox(WH, F, s0 - 0.08, s1 + 0.08, -0.05, 0.16, z, z + 0.14); z += 0.14       # bed mould
    if mods:
        k = int((s1 - s0) / 0.6)
        for i in range(k + 1):
            s = s0 + (s1 - s0) * i / max(k, 1)
            B.fbox(MOD, F, s - 0.07, s + 0.07, 0.16, proj - 0.1, z, z + 0.2)
    B.fbox(WH, F, s0 - proj * 0.6, s1 + proj * 0.6, 0.0, proj, z + 0.2, z + 0.42)  # corona
    B.fbox(WH, F, s0 - proj * 0.6, s1 + proj * 0.6, 0.0, proj + 0.1, z + 0.42, z + 0.52)  # cymatium
    return z + 0.52


def doric_column(B, cx, cy, z0, z1, D=1.2, seg=24):
    """Roman Doric column on a square plinth: torus base, entasis shaft, astragal, echinus, abacus (world xy)."""
    r = D / 2; H = z1 - z0
    lb = r * 1.25
    B.hexa(WH, _sq(cx, cy, lb, z0, z0 + 0.22))
    prof = [(r * 1.12, z0 + 0.22), (r * 1.14, z0 + 0.30), (r * 1.08, z0 + 0.38), (r * 1.02, z0 + 0.42), (r, z0 + 0.5)]
    hs = z1 - 0.62 - (z0 + 0.5)
    for k in range(1, 7):
        t = k / 6
        prof.append((r * (1.0 - 0.15 * max(0.0, (t - 0.33) / 0.67) ** 1.4), z0 + 0.5 + hs * t))
    zn = z1 - 0.62; rn = prof[-1][0]
    prof += [(rn * 1.08, zn), (rn * 1.08, zn + 0.07), (rn, zn + 0.07), (rn, zn + 0.22), (rn * 1.05, zn + 0.24),
             (r * 1.18, zn + 0.38), (r * 1.2, zn + 0.42)]
    lathe(B, WH, cx, cy, prof, seg=seg)
    la = r * 1.32
    B.hexa(WH, _sq(cx, cy, la, z1 - 0.2, z1))


def _sq(cx, cy, h, z0, z1):
    pts = [(-h, -h), (h, -h), (h, h), (-h, h)]
    lo = [(cx + a * CU - b * SU, cy + a * SU + b * CU, z0) for a, b in pts]
    hi = [(cx + a * CU - b * SU, cy + a * SU + b * CU, z1) for a, b in pts]
    return lo + hi


def roofplane(B, m, pts, axis_pt, axis_dir):
    """Roof quad with UVs: u along axis_dir (eave direction), v up the slope distance."""
    ax, ay = axis_dir; L = math.hypot(ax, ay); ax, ay = ax / L, ay / L
    nx, ny = -ay, ax
    uvs = []
    for p in pts:
        dx, dy = p[0] - axis_pt[0], p[1] - axis_pt[1]
        u = dx * ax + dy * ay; h = dx * nx + dy * ny
        uvs.append((u, math.hypot(h, p[2] - axis_pt[2]) * (1 if p[2] >= axis_pt[2] else -1)))
    B.poly(m, pts, uvs)


def portico(B, F, Wd, depth, ncol, zf, ze, pitch, steps_out, nsteps=6, D=1.2):
    """Prostyle Doric portico in frame F: s 0..Wd across the front, d=0 front face of the entablature, -depth = wall.
    zf podium floor, ze entablature top (= nave eave)."""
    # podium + steps
    B.fbox(GRAN, F, -0.1, Wd + 0.1, -depth, 0.15, 0.0, zf)
    tr = steps_out / nsteps
    for k in range(nsteps):
        B.fbox(GRAN, F, -0.4, Wd + 0.4, 0.15, 0.15 + steps_out - k * tr, zf * k / nsteps, zf * (k + 1) / nsteps)
    for s in (-0.35, Wd + 0.35):                                                  # granite cheek blocks
        pass
    zc = ze - 2.35                                                                # column top / architrave bottom
    dc = -0.75                                                                    # column axis line
    span = Wd - 2 * 0.95
    cols = [0.95 + span * i / (ncol - 1) for i in range(ncol)]
    for s in cols:
        x, y, _ = F.p(s, dc, 0)
        doric_column(B, x, y, zf, zc, D=D)
    # antae (pilasters) against the wall behind the corner columns
    for s in (cols[0], cols[-1]):
        B.fbox(WH, F, s - 0.55, s + 0.55, -depth, -depth + 0.25, zf, zc)
        B.fbox(WH, F, s - 0.7, s + 0.7, -depth, -depth + 0.38, zf, zf + 0.35)
        B.fbox(WH, F, s - 0.68, s + 0.68, -depth, -depth + 0.36, zc - 0.35, zc)
    # side columns (one between front corner and anta) for the deep south porch
    if depth > 6.5:
        for s in (cols[0], cols[-1]):
            x, y, _ = F.p(s, dc - (depth + dc) / 2 - 0.2, 0)
            doric_column(B, x, y, zf, zc, D=D)
    # entablature on front and both returns
    ov = 0.15
    B.fbox(WH, F, -ov, Wd + ov, -depth, 0.0, zc, zc + 0.85)                       # architrave (solid beam block)
    B.fbox(WH, F, -ov - 0.03, Wd + ov + 0.03, -depth, 0.05, zc + 0.72, zc + 0.85)  # taenia
    B.fbox(WH, F, -ov, Wd + ov, -depth, -0.02, zc + 0.85, zc + 1.75)              # frieze
    # triglyphs over each column and each intercolumn, guttae under them
    tri = []
    for i, s in enumerate(cols):
        tri.append(s)
        if i < len(cols) - 1: tri.append((s + cols[i + 1]) / 2)
    tri = [-ov + 0.3] + tri + [Wd + ov - 0.3]
    for s in tri:
        B.fbox(WH, F, s - 0.3, s + 0.3, -0.02, 0.04, zc + 0.85, zc + 1.75)
        for g in (-0.12, 0.12):
            B.fbox(MUN, F, s + g - 0.025, s + g + 0.025, 0.04, 0.06, zc + 0.95, zc + 1.7)  # glyph grooves (shadow lines)
        B.fbox(MOD, F, s - 0.3, s + 0.3, 0.0, 0.08, zc + 0.62, zc + 0.72)          # regula + guttae
    for sd, Fs in ((0, None),):
        pass
    # side frieze triglyphs
    for side in (0, 1):
        sF = Frame(*F.p(Wd + ov if side == 0 else -ov, 0.0 if side == 0 else -depth, 0)[:2],
                   *((-F.n[0], -F.n[1]) if side == 0 else (F.n[0], F.n[1])))
        n = max(2, int(depth / 1.3))
        for i in range(n):
            s = 0.3 + (depth - 0.6) * i / (n - 1)
            sF_s = s
            B.fbox(WH, sF, sF_s - 0.3, sF_s + 0.3, -0.02, 0.04, zc + 0.85, zc + 1.75)
    zz = zc + 1.75
    B.fbox(WH, F, -ov - 0.1, Wd + ov + 0.1, -depth, 0.12, zz, zz + 0.12)          # bed mould
    # mutules under the corona
    for s in tri:
        B.fbox(MOD, F, s - 0.3, s + 0.3, 0.12, 0.62, zz + 0.12, zz + 0.2)
    B.fbox(WH, F, -ov - 0.65, Wd + ov + 0.65, -depth, 0.68, zz + 0.2, ze - 0.05)  # corona (wraps the returns)
    B.fbox(WH, F, -ov - 0.68, Wd + ov + 0.68, -depth, 0.72, ze - 0.05, ze)
    # pediment
    sl = math.tan(math.radians(pitch)); half = Wd / 2 + ov + 0.68; cs = Wd / 2
    zr = ze + half * sl
    B.poly(WH, [F.p(-ov, -0.25, ze), F.p(Wd + ov, -0.25, ze), F.p(cs, -0.25, ze + (Wd / 2 + ov) * sl)])   # tympanum
    B.poly(WH, [F.p(Wd + ov, -0.35, ze), F.p(-ov, -0.35, ze), F.p(cs, -0.35, ze + (Wd / 2 + ov) * sl)])
    for s0, s1 in ((-ov - 0.68, cs), (Wd + ov + 0.68, cs)):
        z0_ = ze; z1_ = ze + abs(cs - s0) * sl
        sloped(B, WH, F, s0, z0_ + 0.0, s1, z1_ + 0.0, -0.25, 0.25, 0.32)         # bed of raking cornice
        sloped(B, WH, F, s0, z0_ + 0.32, s1, z1_ + 0.32, -0.25, 0.72, 0.38)        # raking corona + cyma
        # raking modillions
        k = int(abs(cs - s0) / 0.65)
        for i in range(1, k):
            s = s0 + (s1 - s0) * i / k; z = z0_ + abs(s - s0) * sl
            B.fbox(MOD, F, s - 0.07, s + 0.07, 0.0, 0.6, z + 0.12, z + 0.32)
    # oculus in tympanum
    xo = cs; zo = ze + (Wd / 2 + ov) * sl * 0.42
    ring = [(xo + 0.75 * math.cos(2 * math.pi * k / 20), zo + 0.75 * math.sin(2 * math.pi * k / 20)) for k in range(20)]
    for k in range(20):
        a_, b_ = ring[k], ring[(k + 1) % 20]
        fhexa(B, MOD, F, [(a_[0], -0.12, a_[1]), (b_[0], -0.12, b_[1]), (b_[0], -0.25, b_[1]), (a_[0], -0.25, a_[1]),
                          (a_[0] * 1.0 + (a_[0] - xo) * 0.15, -0.12, a_[1] + (a_[1] - zo) * 0.15), (b_[0] + (b_[0] - xo) * 0.15, -0.12, b_[1] + (b_[1] - zo) * 0.15),
                          (b_[0] + (b_[0] - xo) * 0.15, -0.25, b_[1] + (b_[1] - zo) * 0.15), (a_[0] + (a_[0] - xo) * 0.15, -0.25, a_[1] + (a_[1] - zo) * 0.15)])
    B.poly(GLASS, [F.p(p[0], -0.24, p[1]) for p in ring][::-1])
    # roof over the porch: slate planes from pediment back to the wall
    ztop = zr + 0.7
    roofz = lambda s: ze + 0.7 + (half - abs(s - cs)) * sl
    sE = -ov - 0.68; sW = Wd + ov + 0.68
    a0 = F.p(sE, 0.72, roofz(sE)); a1 = F.p(cs, 0.72, roofz(cs)); a2 = F.p(cs, -depth, roofz(cs)); a3 = F.p(sE, -depth, roofz(sE))
    b0 = F.p(cs, 0.72, roofz(cs)); b1 = F.p(sW, 0.72, roofz(sW)); b2 = F.p(sW, -depth, roofz(sW)); b3 = F.p(cs, -depth, roofz(cs))
    dirv = (-F.n[0], -F.n[1])
    roofplane(B, SLATE, [a0, a1, a2, a3][::1], a0, dirv)
    roofplane(B, SLATE, [b0, b1, b2, b3], b1, dirv)
    B.poly(SLATE, [a3, a2, a1, a0]); B.poly(SLATE, [b3, b2, b1, b0])
    sloped(B, FLASH, Frame(*F.p(cs, 0.75, 0)[:2], *dirv), -0.0, roofz(cs) - 0.05, depth + 0.8, roofz(cs) - 0.05, -0.12, 0.12, 0.16) if False else None
    B.fbox(FLASH, F, cs - 0.12, cs + 0.12, -depth, 0.75, roofz(cs) - 0.06, roofz(cs) + 0.1)
    # porch ceiling (white boarded soffit)
    B.fbox(WH, F, -ov, Wd + ov, -depth, 0.0, zc + 0.8, zc + 0.85)
    return zr


# ------------------------------------------------------------------ steeple
def steeple(B, cu, cv, z0, top):
    x, y, _ = W(cu, cv)
    def sqF(w):                                                                    # CCW square side frames (outward right)
        h = w / 2; c = [(cu - h, cv - h), (cu + h, cv - h), (cu + h, cv + h), (cu - h, cv + h)]
        return [LF(c[i][0], c[i][1], c[(i + 1) % 4][0] - c[i][0], c[(i + 1) % 4][1] - c[i][1]) for i in range(4)]
    # brick tower shaft (rises from inside the nave, through the roof)
    w0 = 7.2; zt0 = 24.2
    for F in sqF(w0):
        wall(B, F, w0, z0, zt0, 0.6, [(w0 / 2 - 0.65, w0 / 2 + 0.65, 21.2, 22.6, True)])
        glaze(B, F, w0 / 2 - 0.65, w0 / 2 + 0.65, 21.2, 22.6, True, 0.28, 0.6, nx=2, pane=0.5, ring=False)
        arch_trim(B, F, w0 / 2 - 0.65, w0 / 2 + 0.65, 22.6, sill_z=21.2, band=0.3)
        for s0 in (0.0, w0 - 0.5):                                                # brick corner pilasters
            B.fbox(BRICK, F, s0, s0 + 0.5, 0.0, 0.1, 18.0, zt0)
        B.fbox(LIME, F, -0.1, w0 + 0.1, 0.0, 0.14, 19.6, 19.85)                  # stone string course
        cornice(B, F, 0, w0, zt0 - 0.55, proj=0.6)
    zb = zt0 + 0.42 - 0.55 + 0.52 + 0.14 + 0.2                                    # top of the cornice
    zb = zt0 + 0.86
    lbox(B, WH, cu - w0 / 2 - 0.1, cu + w0 / 2 + 0.1, cv - w0 / 2 - 0.1, cv + w0 / 2 + 0.1, zt0 - 0.01, zb)
    # balustrade around the tower top
    zr0 = zb; hb = 1.0; inset = 0.25
    for F in sqF(w0 - 2 * inset):
        L = w0 - 2 * inset
        B.fbox(WH, F, 0, L, -0.3, 0.0, zr0, zr0 + 0.18)                          # plinth
        B.fbox(WH, F, -0.15, L + 0.15, -0.34, 0.04, zr0 + hb - 0.14, zr0 + hb)   # rail
        for s0 in (0, L - 0.42):
            B.fbox(WH, F, s0, s0 + 0.42, -0.36, 0.06, zr0, zr0 + hb - 0.14)      # corner posts
        n = int((L - 0.84) / 0.24)
        for i in range(n):
            s = 0.42 + 0.12 + (L - 0.84 - 0.24) * i / max(1, n - 1)
            px, py, _ = F.p(s, -0.15, 0)
            lathe(B, RAIL, px, py, [(0.07, zr0 + 0.18), (0.09, zr0 + 0.3), (0.12, zr0 + 0.42), (0.06, zr0 + 0.62), (0.05, zr0 + 0.72), (0.08, zr0 + hb - 0.14)], seg=8)
    # corner urns on the balustrade
    h = w0 / 2 - inset - 0.21
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        px, py, _ = W(cu + a * h, cv + b * h)
        urn(B, px, py, zr0 + hb, 1.3)
    # stage 1: belfry
    w1 = 5.9; z1a = zb; z1b = z1a + 8.0
    lbox(B, WH, cu - w1 / 2 - 0.15, cu + w1 / 2 + 0.15, cv - w1 / 2 - 0.15, cv + w1 / 2 + 0.15, z1a, z1a + 0.55)
    for F in sqF(w1):
        a_, b_ = w1 / 2 - 1.0, w1 / 2 + 1.0; zs = z1a + 5.0
        wall(B, F, w1, z1a + 0.55, z1b, 0.35, [(a_, b_, z1a + 1.1, zs, True)], m=WH)
        louvers(B, F, a_, b_, z1a + 1.1, zs, -0.25)
        arch_trim(B, F, a_, b_, zs, sill_z=z1a + 1.1, band=0.22, m=WH)
        B.fbox(WH, F, a_ - 0.1, b_ + 0.1, -0.05, 0.12, z1a + 0.95, z1a + 1.1)
        for s0 in (0.05, w1 - 0.75):                                              # paired corner pilasters
            for k in (0, 1):
                s = s0 + k * 0.38 if s0 < 1 else s0 + k * 0.38
                B.fbox(WH, F, s, s + 0.32, 0.0, 0.14, z1a + 0.55, z1b - 1.1)
                B.fbox(WH, F, s - 0.04, s + 0.36, 0.0, 0.2, z1b - 1.35, z1b - 1.1)   # capitals
        B.fbox(WH, F, -0.05, w1 + 0.05, 0.0, 0.14, z1b - 1.1, z1b - 0.7)          # architrave
        cornice(B, F, 0, w1, z1b - 0.7, proj=0.5, frieze=False)
        B.fbox(WH, F, 0, w1, -0.3, 0.0, z1b - 0.18, z1b + 0.05)
    lbox(B, WH, cu - w1 / 2, cu + w1 / 2, cv - w1 / 2, cv + w1 / 2, z1b - 0.2, z1b + 0.1)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        px, py, _ = W(cu + a * (w1 / 2 - 0.2), cv + b * (w1 / 2 - 0.2))
        urn(B, px, py, z1b + 0.1, 1.15)
    # stage 2: smaller square clock/oculus stage
    w2 = 4.4; z2a = z1b + 0.1; z2b = z2a + 4.6
    lbox(B, WH, cu - w2 / 2 - 0.12, cu + w2 / 2 + 0.12, cv - w2 / 2 - 0.12, cv + w2 / 2 + 0.12, z2a, z2a + 0.5)
    for F in sqF(w2):
        a_, b_ = w2 / 2 - 0.75, w2 / 2 + 0.75; zs = z2a + 2.6
        wall(B, F, w2, z2a + 0.5, z2b, 0.3, [(a_, b_, z2a + 1.0, zs, True)], m=WH)
        louvers(B, F, a_, b_, z2a + 1.0, zs, -0.2)
        arch_trim(B, F, a_, b_, zs, sill_z=z2a + 1.0, band=0.18, m=WH)
        for s0 in (0.05, w2 - 0.4):
            B.fbox(WH, F, s0, s0 + 0.35, 0.0, 0.12, z2a + 0.5, z2b - 0.8)
        B.fbox(WH, F, -0.05, w2 + 0.05, 0.0, 0.12, z2b - 0.8, z2b - 0.5)
        cornice(B, F, 0, w2, z2b - 0.5, proj=0.4, frieze=False, mods=False)
    lbox(B, WH, cu - w2 / 2, cu + w2 / 2, cv - w2 / 2, cv + w2 / 2, z2b - 0.2, z2b + 0.05)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        px, py, _ = W(cu + a * (w2 / 2 - 0.15), cv + b * (w2 / 2 - 0.15))
        urn(B, px, py, z2b + 0.05, 0.9)
    # stage 3: octagonal arcaded lantern
    R3 = 1.85; z3a = z2b + 0.05; z3b = z3a + 4.3
    rot = ANG + math.pi / 8
    lathe(B, WH, x, y, [(R3 + 0.25, z3a), (R3 + 0.25, z3a + 0.45), (R3 + 0.1, z3a + 0.5)], seg=8, rot=rot)
    oc = [(x + R3 * math.cos(rot + 2 * math.pi * i / 8), y + R3 * math.sin(rot + 2 * math.pi * i / 8)) for i in range(8)]
    side = 2 * R3 * math.sin(math.pi / 8)
    for i in range(8):
        a, b = oc[i], oc[(i + 1) % 8]
        F, L = Frame.between(a, b)
        ao, bo = L / 2 - 0.42, L / 2 + 0.42; zs = z3a + 2.7
        wall(B, F, L, z3a + 0.5, z3b, 0.22, [(ao, bo, z3a + 0.8, zs, True)], m=WH)
        louvers(B, F, ao, bo, z3a + 0.8, zs, -0.16)
        B.fbox(WH, F, -0.05, 0.12, 0.0, 0.12, z3a + 0.5, z3b - 0.6)
        B.fbox(WH, F, L - 0.12, L + 0.05, 0.0, 0.12, z3a + 0.5, z3b - 0.6)
    lathe(B, WH, x, y, [(R3 + 0.08, z3b - 0.6), (R3 + 0.1, z3b - 0.3), (R3 + 0.4, z3b - 0.15), (R3 + 0.45, z3b), (R3 - 0.1, z3b), (R3 - 0.1, z3b + 0.15)],
          seg=8, rot=rot)
    # spire
    zs0 = z3b + 0.15; zap = top - 1.6
    R4 = R3 - 0.25
    prof = [(R4, zs0), (R4 * 0.86, zs0 + (zap - zs0) * 0.15), (R4 * 0.62, zs0 + (zap - zs0) * 0.4), (R4 * 0.36, zs0 + (zap - zs0) * 0.68),
            (R4 * 0.12, zs0 + (zap - zs0) * 0.92), (0.0, zap)]
    lathe(B, WH, x, y, prof, seg=8, rot=rot)
    for t in (0.0, 0.33, 0.66):                                                    # moulded bands on the spire
        zz = zs0 + (zap - zs0) * t
        rr = _interp(prof, zz) + 0.06
        lathe(B, WH, x, y, [(rr, zz + 0.0), (rr, zz + 0.25), (rr - 0.06, zz + 0.3)], seg=8, rot=rot)
    # finial: ball, rod, gilded vane
    lathe(B, GOLD, x, y, [(0.02, zap - 0.4), (0.2, zap - 0.2), (0.26, zap), (0.2, zap + 0.2), (0.02, zap + 0.42)], seg=12)
    B.cyl(GOLD, x, y, 0.035, zap, top, seg=6)
    B.hexa(GOLD, _sq(x, y, 0.08, top - 0.9, top - 0.75))
    vx, vy = math.cos(ANG + 0.6), math.sin(ANG + 0.6)
    B.beam(GOLD, (x - vx * 0.7, y - vy * 0.7, top - 0.55), (x + vx * 0.9, y + vy * 0.9, top - 0.55), w=0.02, h=0.22)
    lathe(B, GOLD, x, y, [(0.0, top - 0.15), (0.09, top - 0.08), (0.0, top)], seg=8)


def _interp(prof, z):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
    return prof[-1][0]


def urn(B, x, y, z, h):
    s = h / 1.3
    lathe(B, WH, x, y, [(0.22 * s, z), (0.22 * s, z + 0.12 * s), (0.1 * s, z + 0.2 * s), (0.1 * s, z + 0.3 * s), (0.26 * s, z + 0.45 * s), (0.3 * s, z + 0.62 * s),
                        (0.22 * s, z + 0.82 * s), (0.12 * s, z + 0.9 * s), (0.17 * s, z + 0.98 * s), (0.08 * s, z + 1.1 * s), (0.04 * s, z + 1.25 * s), (0.0, z + 1.3 * s)], seg=10)


def louvers(B, F, a, b, zb, zt, d):
    """Sloped louvre boards filling an arched opening up to the springing, dark void behind."""
    o = outline(a, b, zb, zt, True)
    B.poly(INT, [F.p(s, d - 0.4, z) for s, z in o])
    z = zb + 0.12
    while z < zt + (b - a) / 2 - 0.15:
        c = (a + b) / 2; r = (b - a) / 2
        hw = r if z <= zt else math.sqrt(max(0.0, r * r - (z - zt) ** 2))
        if hw > 0.1:
            fhexa(B, LOUV, F, [(c - hw, d + 0.12, z - 0.11), (c + hw, d + 0.12, z - 0.11), (c + hw, d - 0.12, z + 0.11), (c - hw, d - 0.12, z + 0.11),
                               (c - hw, d + 0.12, z - 0.085), (c + hw, d + 0.12, z - 0.085), (c + hw, d - 0.12, z + 0.135), (c - hw, d - 0.12, z + 0.135)])
        z += 0.2


# ------------------------------------------------------------------ build
def gable_roof(B, u0, u1, v0, v1, ze, pitch, ov=0.7, hip_e=False, hip_w=False):
    """Slate gable (or hip) roof over local rect, ridge along u."""
    vc = (v0 + v1) / 2; half = (v1 - v0) / 2 + ov; zr = ze + half * math.tan(math.radians(pitch))
    ue0 = u0 - (0.0 if not hip_w else ov); ue1 = u1 + (0.0 if not hip_e else ov)
    ur0 = ue0 + (half if hip_w else 0.0); ur1 = ue1 - (half if hip_e else 0.0)
    S = [W(ue0, v0 - ov, ze), W(ue1, v0 - ov, ze), W(ur1, vc, zr), W(ur0, vc, zr)]
    N = [W(ue1, v1 + ov, ze), W(ue0, v1 + ov, ze), W(ur0, vc, zr), W(ur1, vc, zr)]
    dU = W(1, 0)[:2]
    roofplane(B, SLATE, S, S[0], dU)
    roofplane(B, SLATE, N, N[0], (-dU[0], -dU[1]))
    dV = W(0, 1)[:2]
    if hip_e: roofplane(B, SLATE, [W(ue1, v0 - ov, ze), W(ue1, v1 + ov, ze), W(ur1, vc, zr)], W(ue1, v0 - ov, ze), dV)
    if hip_w: roofplane(B, SLATE, [W(ue0, v1 + ov, ze), W(ue0, v0 - ov, ze), W(ur0, vc, zr)], W(ue0, v1 + ov, ze), (-dV[0], -dV[1]))
    # ridge / hip flashing
    x0, y0, _ = W(ur0, vc); x1, y1, _ = W(ur1, vc)
    if ur1 - ur0 > 0.1: B.beam(FLASH, (x0, y0, zr + 0.03), (x1, y1, zr + 0.03), w=0.28, h=0.12)
    return zr


def build(B, r, P, He, Ht):
    ze = He                     # nave eave (top of cornice) = 13.87
    zw = ze - 1.33              # top of the brick
    T = 0.6
    pitch = 32.0
    zf = 1.02                   # porch / church floor
    # ---------------------------------------------------------------- nave (u 53.0..99.26, v -175.2..-151.5)
    u0, u1, v0, v1 = 53.0, 99.26, -175.2, -151.5
    Lu = u1 - u0; Lv = v1 - v0
    FS = LF(u0, v0, 1, 0); FE = LF(u1, v0, 0, 1); FN = LF(u1, v1, -1, 0); FW = LF(u0, v1, 0, -1)
    wb, ws, wsp = 2.3, 3.3, 9.6                      # window width, sill, springing
    # south wall: three bays each side of the porch (porch spans u 68.04..84.24 -> s 15.04..31.24)
    sw = [3.0, 7.4, 11.8, Lu - 11.8, Lu - 7.4, Lu - 3.0]
    ops = [(s - wb / 2, s + wb / 2, ws, wsp, True) for s in sw]
    pc = 76.14 - u0
    dps = [(pc - 0.95, pc + 0.95, zf, zf + 3.6, True), (pc - 5.3, pc - 3.7, zf, zf + 2.9, True), (pc + 3.7, pc + 5.3, zf, zf + 2.9, True)]
    upper = [(pc - 5.3, pc - 3.7, 7.6, 9.6, True), (pc + 3.7, pc + 5.3, 7.6, 9.6, True), (pc - 0.95, pc + 0.95, 7.0, 9.6, True)]
    wall(B, FS, Lu, 0.0, zw, T, ops + dps + upper)
    for (a, b, zb, zt, _) in ops: window(B, FS, a, b, zb, zt, T)
    for (a, b, zb, zt, _) in upper: window(B, FS, a, b, zb, zt, T, nx=3)
    for (a, b, zb, zt, _) in dps: doorway(B, FS, a, b, zb, zt, T, surround=True)
    # north wall: eight bays, central doorway in bay 4/5
    nb = 8; sp = Lu / nb
    nops = [(sp * (i + 0.5) - wb / 2, sp * (i + 0.5) + wb / 2, ws, wsp, True) for i in range(nb)]
    wall(B, FN, Lu, 0.0, zw, T, nops)
    for (a, b, zb, zt, _) in nops: window(B, FN, a, b, zb, zt, T)
    # west wall (behind the west porch): central doorway, two flanking windows, upper lunette window
    wc = Lv / 2
    wops = [(wc - 1.0, wc + 1.0, zf, zf + 3.7, True), (wc - 5.6, wc - 3.6, ws + 0.5, wsp - 1.0, True), (wc + 3.6, wc + 5.6, ws + 0.5, wsp - 1.0, True),
            (wc - 1.1, wc + 1.1, 7.6, 9.4, True)]
    wall(B, FW, Lv, 0.0, zw, T, wops)
    doorway(B, FW, *wops[0][:4], T)
    for o in wops[1:]: window(B, FW, o[0], o[1], o[2], o[3], T, nx=3)
    # east wall (mostly hidden by Appleton Chapel)
    wall(B, FE, Lv, 0.0, zw, T, [])
    # water table + plinth course
    for F, L in ((FS, Lu), (FE, Lv), (FN, Lu), (FW, Lv)):
        B.fbox(GRAN, F, -0.08, L + 0.08, -0.1, 0.08, 0.0, 0.85)
        B.fbox(GRAN, F, -0.1, L + 0.1, -0.1, 0.11, 0.85, 0.95)
        B.fbox(LIME, F, -0.02, L + 0.02, -0.05, 0.05, 6.35, 6.55)               # thin stone string course
    # eave cornices on the long walls
    for F, L in ((FS, Lu), (FN, Lu)):
        cornice(B, F, 0.0, L, zw, proj=0.75)
    # roof (gable, ridge along the nave) + brick gable walls with raking cornices
    zr = gable_roof(B, u0 - 0.6, u1 + 0.6, v0, v1, ze - 0.05, pitch, ov=0.75)
    half = Lv / 2; sl = math.tan(math.radians(pitch))
    for F, end in ((FW, 0), (FE, 1)):
        zap = ze + half * sl
        B.poly(BRICK, [F.p(0, 0, ze - 0.02), F.p(Lv, 0, ze - 0.02), F.p(Lv / 2, 0, zap)])
        B.poly(BRICK, [F.p(Lv, -T, ze - 0.02), F.p(0, -T, ze - 0.02), F.p(Lv / 2, -T, zap)])
        B.fbox(BRICK, F, 0, Lv, -T, 0, zw, ze)
        cornice(B, F, 0.0, Lv, zw, proj=0.75)                                    # horizontal cornice -> full pediment
        for s0, s1 in ((-0.75, Lv / 2), (Lv + 0.75, Lv / 2)):
            z0_ = ze + 0.0; z1_ = ze + abs(Lv / 2 - s0) * sl
            sloped(B, WH, F, s0, z0_ - 0.05, s1, z1_ - 0.05, -0.1, 0.6, 0.5)
            sloped(B, WH, F, s0, z0_ + 0.45, s1, z1_ + 0.45, -0.1, 0.75, 0.22)
        # lunette (half-round fanlight) in the nave gable
        if end == 0:
            c = Lv / 2; rr = 1.6; zb_ = ze + 1.0
            glaze(B, F, c - rr, c + rr, zb_, zb_, True, 0.06, 0.2, nx=5, pane=10)
            arch_trim(B, F, c - rr, c + rr, zb_, sill_z=zb_ + 0.02, band=0.3, m=WH)
    # ---------------------------------------------------------------- south porch (hexastyle Doric) facing Widener
    FP = LF(68.04, -183.2, 1, 0)
    portico(B, FP, 84.24 - 68.04, -175.2 - (-183.2) + 0.0, 6, zf, ze, 22.0, 2.5, nsteps=6, D=1.2)
    # ---------------------------------------------------------------- west porch (tetrastyle Doric), the west entrance
    FWp = LF(47.7, -155.2, 0, -1)
    portico(B, FWp, 16.24, 53.0 - 47.7, 4, zf, ze - 1.3, 22.0, 1.86, nsteps=6, D=1.1)
    # ---------------------------------------------------------------- Appleton Chapel (east block, hipped)
    c0, c1, d0, d1 = 99.26, 109.83, -172.87, -153.77
    zce = ze - 1.6; zcw = zce - 1.25
    Lc = c1 - c0; Ld = d1 - d0
    FcS = LF(c0, d0, 1, 0); FcE = LF(c1, d0, 0, 1); FcN = LF(c1, d1, -1, 0)
    cw = 2.2
    sops = [(Lc / 2 - cw / 2, Lc / 2 + cw / 2, ws, wsp - 1.2, True)]
    for F in (FcS, FcN):
        wall(B, F, Lc, 0.0, zcw, T, sops)
        window(B, F, *sops[0][:4], T)
    eops = [(Ld / 2 - 1.6, Ld / 2 + 1.6, ws, wsp - 0.8, True), (Ld / 2 - 5.6, Ld / 2 - 4.2, ws + 1.0, wsp - 2.2, True), (Ld / 2 + 4.2, Ld / 2 + 5.6, ws + 1.0, wsp - 2.2, True)]
    wall(B, FcE, Ld, 0.0, zcw, T, eops)
    window(B, FcE, *eops[0][:4], T, nx=6)
    for o in eops[1:]: window(B, FcE, o[0], o[1], o[2], o[3], T, nx=2)
    for F, L in ((FcS, Lc), (FcE, Ld), (FcN, Lc)):
        B.fbox(GRAN, F, -0.08, L + 0.08, -0.1, 0.08, 0.0, 0.85)
        B.fbox(GRAN, F, -0.1, L + 0.1, -0.1, 0.11, 0.85, 0.95)
        B.fbox(LIME, F, -0.02, L + 0.02, -0.05, 0.05, 6.35, 6.55)
        cornice(B, F, 0.0, L, zcw, proj=0.7)
    # brick corner quoin pilasters on the chapel's east corners
    for F, L in ((FcE, Ld),):
        for s0 in (0.0, L - 0.7):
            B.fbox(BRICK, F, s0, s0 + 0.7, 0.0, 0.12, 0.95, zcw)
    gable_roof(B, c0 - 0.3, c1, d0, d1, zce - 0.05, pitch, ov=0.7, hip_e=True)
    # ---------------------------------------------------------------- steeple behind the south pediment
    steeple(B, 76.14, -171.4, zw - 0.6, Ht)
