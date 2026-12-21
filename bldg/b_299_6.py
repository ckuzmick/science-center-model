"""299-6: George Gund Hall, Harvard Graduate School of Design (John Andrews, 1969-72), 48 Quincy St.
Exposed board-formed cast-in-place concrete + glass.  Five-storey office/library block on Quincy St (west) whose
upper floors cantilever over a recessed two-storey base behind a tall colonnade of round concrete columns;
behind it the studio "trays": four/five terraced levels under a stepped glass roof carried on 125-ft sloping
tubular steel trusses, stepping DOWN to the east with glazed east-facing clerestory risers and a glazed east wall.
North (Kirkland side) and south (Cambridge St side) end walls follow the stepped silhouette.
Model frame: u = east-south-east (away from Quincy St), v = along Quincy St from the north end to Cambridge St."""
from sc_lib import *
import sc_site

PFX = "b299_6_"
CON = PFX + "conc"
CONB = PFX + "concband"
MUL = PFX + "mull"
MULR = PFX + "muntin"          # thin glazing bars (droppable)
MET = PFX + "metal"
TRUSS = PFX + "truss"
INT = PFX + "interior"
FLR = PFX + "floor"
GL = PFX + "glass"
SKY = PFX + "skyglass"
ROOF = "c_roofflat"

# ---- building frame from the GIS ring: origin at NW corner on Quincy St, v along the Quincy facade
A0 = (184.69, -79.45)
TV = (-0.41379, -0.91037)
TU = (0.91037, -0.41379)

U_WW = 12.6           # back of the Quincy St block
U_E = 40.75           # east glass wall of the trays
V_N, V_S = -1.45, 73.8
Z_PAR = 19.9          # Quincy block parapet top (GIS eave 19.05 = roof)
NSTEP = 5
RISE = 2.55
SLOPE = 0.30          # tread fall to the east
Z_EW = 4.6            # east (Prescott side) low wing roof


def W(u, v):
    return (A0[0] + TU[0] * u + TV[0] * v, A0[1] + TU[1] * u + TV[1] * v)


def W3(u, v, z):
    x, y = W(u, v); return (x, y, z)


def FR(u0, v0, u1, v1):
    """Wall frame from (u0,v0) to (u1,v1); outward normal to the right.  Walk the ring
    west(+v) -> south(+u) -> east(-v) -> north(-u) for outward normals."""
    a, b = W(u0, v0), W(u1, v1)
    return Frame.between(a, b)


def materials(M):
    M[CON] = mat_pbr(PFX + "conc", "concrete_floor_worn_001", 2.4, (0.255, 0.245, 0.228), sat=0.35, joint_v=0.152, joint_w=0.0025,
                     streak=0.45, stains=0.25, stain_size=9.0, stain_color=(0.20, 0.19, 0.17), mottle=0.18, ao=0.55, ao_dist=0.5, nstrength=1.1)
    M[CONB] = mat_pbr(PFX + "concband", "concrete_floor_worn_001", 2.4, (0.285, 0.275, 0.255), sat=0.35, joint_u=2.44, joint_w=0.008,
                      streak=0.5, mottle=0.15, ao=0.5, ao_dist=0.4, nstrength=1.0)
    M[MUL] = mat_paint(PFX + "mull", (0.045, 0.045, 0.045), rough=0.4, metallic=0.6, dirt=0.1)
    M[MULR] = mat_paint(PFX + "muntin", (0.05, 0.05, 0.05), rough=0.4, metallic=0.6, dirt=0.1)
    M[MET] = mat_paint(PFX + "metal", (0.30, 0.31, 0.32), rough=0.45, metallic=0.8, dirt=0.25)
    M[TRUSS] = mat_paint(PFX + "truss", (0.70, 0.70, 0.68), rough=0.5, metallic=0.2, dirt=0.15)
    M[INT] = mat_flat(PFX + "interior", (0.09, 0.085, 0.08))
    M[FLR] = mat_flat(PFX + "floor", (0.30, 0.29, 0.27), rough=0.8)
    M[GL] = mat_glass(PFX + "glass", tint=(0.55, 0.62, 0.62), dark=0.6)
    M[SKY] = mat_glass(PFX + "skyglass", tint=(0.55, 0.64, 0.66))
    M[PFX + "rail"] = mat_paint(PFX + "rail", (0.25, 0.26, 0.27), rough=0.5, metallic=0.7, dirt=0.2)
    M[PFX + "gutter"] = mat_paint(PFX + "gutter", (0.34, 0.35, 0.36), rough=0.45, metallic=0.8, dirt=0.3)


# ------------------------------------------------------------------ facade pieces
def ribbon(B, F, s0, s1, zb, zt, t=0.45, rec=0.30, pitch=1.52, transom=None):
    """Recessed ribbon window in a wall of thickness t (wall boxes above/below provide sill/soffit reveals)."""
    if s1 - s0 < 0.6: B.fbox(CON, F, s0, s1, -t, 0, zb, zt); return
    B.fbox(CON, F, s0, s0 + 0.15, -t, 0, zb, zt); B.fbox(CON, F, s1 - 0.15, s1, -t, 0, zb, zt)
    a, b = s0 + 0.15, s1 - 0.15
    B.poly(GL, [F.p(a, -rec, zb), F.p(b, -rec, zb), F.p(b, -rec, zt), F.p(a, -rec, zt)])
    B.fbox(INT, F, a, b, -rec - 1.6, -rec - 1.55, zb, zt)
    B.fbox(FLR, F, a, b, -rec - 1.6, -rec - 0.05, zb - 0.02, zb)
    n = max(1, int(round((b - a) / pitch)))
    for k in range(n + 1):
        s = a + (b - a) * k / n
        B.fbox(MUL, F, max(a, s - 0.035), min(b, s + 0.035), -rec - 0.02, -rec + 0.09, zb, zt)
    B.fbox(MUL, F, a, b, -rec - 0.02, -rec + 0.07, zb, zb + 0.07)
    B.fbox(MUL, F, a, b, -rec - 0.02, -rec + 0.07, zt - 0.07, zt)
    if transom:
        B.fbox(MULR, F, a, b, -rec - 0.02, -rec + 0.05, transom - 0.03, transom + 0.03)
    B.fbox(MET, F, a, b, -0.02, 0.03, zb - 0.02, zb + 0.015)                         # sill flashing


def curtain(B, F, s0, s1, zb, zt, d=0.0, pitch=1.52, hz=(), fin=0.16):
    """Flush glazed curtain wall: glass plane at d, deep mullion fins outside, horizontal rails."""
    if s1 - s0 < 0.3 or zt - zb < 0.3: return
    B.poly(GL, [F.p(s0, d, zb), F.p(s1, d, zb), F.p(s1, d, zt), F.p(s0, d, zt)])
    n = max(1, int(round((s1 - s0) / pitch)))
    for k in range(n + 1):
        s = s0 + (s1 - s0) * k / n
        B.fbox(MUL, F, max(s0, s - 0.04), min(s1, s + 0.04), d - 0.02, d + fin, zb, zt)
    for z in (zb + 0.04, zt - 0.04) + tuple(hz):
        B.fbox(MUL, F, s0, s1, d - 0.02, d + 0.08, z - 0.04, z + 0.04)


def plain(B, F, s0, s1, z0, z1, t=0.45, m=CON):
    if s1 - s0 > 0.01 and z1 - z0 > 0.01: B.fbox(m, F, s0, s1, -t, 0, z0, z1)


def coping(B, F, s0, s1, z, t=0.45):
    B.fbox(CONB, F, s0 - 0.02, s1 + 0.02, -t - 0.03, 0.06, z, z + 0.12)
    B.fbox(MET, F, s0 - 0.02, s1 + 0.02, -t - 0.04, 0.08, z + 0.12, z + 0.16)


# ------------------------------------------------------------------ the Quincy St block
FL_W = [(0.0, 3.9), (3.9, 7.6), (7.6, 11.4), (11.4, 15.2), (15.2, 19.05)]
REC = 3.6            # set-back of the two-storey base behind the colonnade
BAY = 7.62           # 25 ft structural bay


def quincy_block(B):
    L = V_S - V_N
    F, _ = FR(0, V_N, 0, V_S)                                   # west face (outward -u)
    # upper three office floors cantilevered to the street line: deep spandrels + ribbon windows
    for i, (z0, z1) in enumerate(FL_W[2:]):
        zb, zt = z0 + 1.05, z1 - 0.55
        B.fbox(CONB, F, 0, L, -0.6, 0.25, z0, zb - 0.12)                                   # spandrel (proud)
        B.hexa(CONB, [F.p(0, 0.25, zb - 0.12), F.p(L, 0.25, zb - 0.12), F.p(L, -0.6, zb - 0.12), F.p(0, -0.6, zb - 0.12),
                      F.p(0, 0.05, zb), F.p(L, 0.05, zb), F.p(L, -0.6, zb), F.p(0, -0.6, zb)])  # weathered sill slope
        plain(B, F, 0, L, zt, z1, t=0.6)
        B.fbox(CONB, F, 0, L, 0.0, 0.25, z1 - 0.12, z1) if False else None
        ribbon(B, F, 0.0, L, zb, zt, t=0.6, rec=0.5, transom=zt - 0.55)
    B.fbox(CONB, F, 0, L, -0.6, 0.25, 18.65, Z_PAR - 0.16)                            # deep top fascia
    B.fbox(MET, F, -0.02, L + 0.02, -0.65, 0.3, Z_PAR - 0.16, Z_PAR - 0.1)
    # soffit of the cantilever and fascia edge
    B.fbox(CON, F, 0, L, -REC - 0.2, 0.10, 7.25, 7.6)
    B.fbox(CONB, F, 0, L, -0.35, 0.12, 6.95, 7.6)
    # recessed two-storey base: storefront glazing between concrete piers
    nb = int(round(L / BAY)); bay = L / nb
    for k in range(nb):
        s0, s1 = k * bay, (k + 1) * bay
        B.fbox(CON, F, s0, s0 + 0.5, -REC - 0.5, -REC, 0, 7.25)
        ent = (k == nb // 2)
        curtain(B, F, s0 + 0.5, s1, 0.0, 7.25, d=-REC, pitch=bay / 4 - 0.1, hz=(2.9, 3.9, 4.0), fin=0.12)
        B.fbox(INT, F, s0 + 0.5, s1, -REC - 3.0, -REC - 2.95, 0, 7.25)
        B.fbox(FLR, F, s0 + 0.5, s1, -REC - 3.0, -REC - 0.05, 3.85, 3.95)
        if ent:                                                                       # main entrance: paired doors
            c = (s0 + s1) / 2
            for sg in (-1, 1):
                for j in (0, 1):
                    a = c + sg * (0.05 + j * 1.0); b = a + sg * 0.95
                    B.fbox(MUL, F, min(a, b), min(a, b) + 0.06, -REC - 0.02, -REC + 0.1, 0, 2.5)
                    B.fbox(MUL, F, max(a, b) - 0.06, max(a, b), -REC - 0.02, -REC + 0.1, 0, 2.5)
                    B.fbox(MET, F, min(a, b) + 0.15, max(a, b) - 0.15, -REC + 0.05, -REC + 0.12, 0.95, 1.0)
            B.fbox(MUL, F, c - 2.1, c + 2.1, -REC - 0.02, -REC + 0.14, 2.45, 2.6)
            B.fbox(MET, F, c - 2.4, c + 2.4, -REC - 0.6, -REC + 0.02, -0.0, 0.03)       # mat well
    # tall round colonnade carrying the cantilever (one per bay line, on the street line)
    for k in range(nb + 1):
        s = min(max(k * bay, 0.6), L - 0.6)
        x, y, _ = F.p(s, -0.75, 0)
        B.cyl(CON, x, y, 0.42, 0.0, 7.25, seg=28)
    # paving under the colonnade
    B.fbox("g_curb", F, 0, L, -REC, 0.0, 0.0, 0.03)

    # north and south ends of the Quincy block (5 floors, ribbon windows), wall thickness 0.45
    for (Fs, Ls, s_off) in ((FR(0, V_S, U_WW, V_S), U_WW, 0.0), (FR(U_WW, V_N, 0, V_N), U_WW, 0.0)):
        Fe, Le = Fs
        plain(B, Fe, 0, Le, 0, 1.0)
        for i, (z0, z1) in enumerate(FL_W):
            zb, zt = z0 + (1.0 if i else 0.3), z1 - 0.5
            if i: plain(B, Fe, 0, Le, z0, zb)
            ribbon(B, Fe, 0.6, Le - 0.6, zb, zt)
            plain(B, Fe, 0, 0.6, zb, zt); plain(B, Fe, Le - 0.6, Le, zb, zt)
            plain(B, Fe, 0, Le, zt, z1)
        plain(B, Fe, 0, Le, 19.05, Z_PAR - 0.16)
        coping(B, Fe, 0, Le, Z_PAR - 0.16)
    # roof of the block + mechanical penthouse (reaches GIS top 22.7)
    B.poly(ROOF, [W3(0.3, V_N + 0.3, 19.05), W3(0.3, V_S - 0.3, 19.05), W3(U_WW, V_S - 0.3, 19.05), W3(U_WW, V_N + 0.3, 19.05)][::-1])
    pts = [W(2.8, 27.0), W(2.8, 47.0), W(10.4, 47.0), W(10.4, 27.0)]
    if sc_site.area(pts) < 0: pts = pts[::-1]
    B.prism(CON, pts, 19.05, 22.55)
    for (u0, v0, u1, v1) in ((2.8, 27.0, 2.8, 47.0), (10.4, 47.0, 10.4, 27.0)):
        Fp, Lp = FR(u0, v0, u1, v1)
        for k in range(3):
            a = 2.0 + k * 6.0
            B.fbox(MET, Fp, a, a + 4.0, -0.05, 0.02, 20.0, 22.0)
            for j in range(12):
                z = 20.1 + j * 0.16
                B.fbox(PFX + "rail", Fp, a, a + 4.0, 0.0, 0.06, z, z + 0.04)
    coping(B, FR(2.8, 27.0, 2.8, 47.0)[0], 0, 20.0, 22.55, t=0.3)
    for (u, v) in ((5.0, 52.0), (7.5, 55.0), (5.0, 14.0)):
        x, y = W(u, v); B.cyl(MET, x, y, 0.6, 19.05, 20.6, seg=20)
        B.cyl(MET, x, y, 0.75, 20.6, 20.7, seg=20)


# ------------------------------------------------------------------ the trays
def step_geo():
    w = (U_E - U_WW) / NSTEP
    out = []
    for k in range(NSTEP):
        ua = U_WW + k * w; ub = ua + w
        zt = Z_PAR + 0.0 - k * RISE            # tread top at its west (high) edge
        out.append((ua, ub, zt, zt - SLOPE))
    return out


def trays(B):
    S = step_geo()
    v0, v1 = V_N, V_S
    gb = 0.12                                   # glazing frame inset from the side walls
    for k, (ua, ub, za, zb) in enumerate(S):
        # sloped glass tread with aluminium glazing bars running down-slope, metal gutter/curb at each edge
        B.poly(SKY, [W3(ua + 0.25, v0 + 0.5, za + 0.05), W3(ua + 0.25, v1 - 0.5, za + 0.05),
                     W3(ub - 0.35, v1 - 0.5, zb + 0.05), W3(ub - 0.35, v0 + 0.5, zb + 0.05)][::-1])
        nb = int(round((v1 - v0 - 1.0) / 1.52))
        for j in range(nb + 1):
            v = v0 + 0.5 + (v1 - v0 - 1.0) * j / nb
            B.beam(MUL, W3(ua + 0.25, v, za + 0.09), W3(ub - 0.35, v, zb + 0.09), 0.07, 0.10)
        for f in (0.5,):
            uu = ua + 0.25 + (ub - ua - 0.6) * f; zz = za + (zb - za) * (uu - ua) / (ub - ua)
            B.beam(MULR, W3(uu, v0 + 0.5, zz + 0.08), W3(uu, v1 - 0.5, zz + 0.08), 0.06, 0.06)
        # perimeter metal: high-side flashing, low-side gutter + fascia over the riser
        B.beam(MET, W3(ua + 0.12, v0, za + 0.06), W3(ua + 0.12, v1, za + 0.06), 0.3, 0.16)
        B.beam(PFX + "gutter", W3(ub - 0.2, v0, zb + 0.02), W3(ub - 0.2, v1, zb + 0.02), 0.42, 0.2)
        Fr, Lr = FR(ub, v1, ub, v0)                                         # east-facing riser frame (outward +u)
        B.fbox(MET, Fr, 0, Lr, -0.05, 0.12, zb - 0.55, zb + 0.12)          # fascia
        for v_ in (v0, v1):                                                 # sloped edge underside fill above side walls
            pass
        if k < NSTEP - 1:
            znext = S[k + 1][2]
            curtain(B, Fr, 0.45, Lr - 0.45, znext + 0.1, zb - 0.55, d=0.0, pitch=1.52, fin=0.18)
            B.fbox(MET, Fr, 0, Lr, -0.3, 0.05, znext - 0.05, znext + 0.12)  # riser sill
            B.fbox(INT, Fr, 0.45, Lr - 0.45, -3.0, -2.95, znext - 1.5, zb - 0.55)
        # tray floor inside (seen through the glass), stepping down with the roof
        zf = za - 4.9
        B.box(FLR, 0, 0, 0, 0, 0, 0) if False else None
        B.poly(FLR, [W3(ua, v0 + 0.5, zf), W3(ua, v1 - 0.5, zf), W3(ub, v1 - 0.5, zf), W3(ub, v0 + 0.5, zf)][::-1])
        Fi, Li = FR(ub, v1 - 0.5, ub, v0 + 0.5)
        if k < NSTEP - 1:
            B.fbox(INT, Fi, 0, Li, -0.3, 0.0, S[k + 1][2] - 4.9, zf)
        # drafting-table rows on the tray (dark silhouettes under the glass)
        for j in range(int((v1 - v0 - 3) / 2.4)):
            v = v0 + 2.0 + j * 2.4
            B.box(INT, 0, 0, 0, 0, 0, 0) if False else None
            x0, y0 = W(ua + 0.8, v); x1, y1 = W(ub - 0.8, v + 0.8)
            B.hexa(INT, [W3(ua + 0.8, v, zf + 0.72), W3(ub - 0.8, v, zf + 0.72), W3(ub - 0.8, v + 0.8, zf + 0.72), W3(ua + 0.8, v + 0.8, zf + 0.72),
                         W3(ua + 0.8, v, zf + 0.78), W3(ub - 0.8, v, zf + 0.78), W3(ub - 0.8, v + 0.8, zf + 0.78), W3(ua + 0.8, v + 0.8, zf + 0.78)])

    # sloping tubular steel trusses under the glass (visible through it), one per bay along Quincy St
    nt = int(round((v1 - v0) / BAY))
    zhi = S[0][2] - 1.2; zlo = zhi - (U_E - U_WW) * RISE / ((U_E - U_WW) / NSTEP)
    for j in range(1, nt):
        v = v0 + (v1 - v0) * j / nt
        top = [W3(U_WW, v, zhi), W3(U_E, v, zlo)]
        bot = [W3(U_WW, v, zhi - 1.0), W3(U_E, v, zlo - 1.0)]
        B.pipe(TRUSS, top[0], top[1], 0.16, seg=10)
        B.pipe(TRUSS, bot[0], bot[1], 0.16, seg=10)
        npnl = 10
        for i in range(npnl):
            f0, f1 = i / npnl, (i + 1) / npnl
            def L_(a, b, f): return tuple(a[q] + (b[q] - a[q]) * f for q in range(3))
            pa = L_(*top, f0) if i % 2 == 0 else L_(*bot, f0)
            pb = L_(*bot, f1) if i % 2 == 0 else L_(*top, f1)
            B.pipe(TRUSS, pa, pb, 0.08, seg=8)
            B.pipe(TRUSS, L_(*top, f1), L_(*bot, f1), 0.07, seg=8)

    # back (west) wall of the trays = east face of the Quincy block, up to the high tread
    Fb, Lb = FR(U_WW, V_N, U_WW, V_S)       # outward -u, i.e. faces into the block -> use as inner wall
    B.fbox(CON, Fb, 0, Lb, 0.0, 0.4, 0, Z_PAR)

    # east glass wall of the lowest tray (Prescott side): full height where no low wing, above it elsewhere
    ua, ub, za, zb = S[-1]
    Fe, Le = FR(U_E, V_S, U_E, V_N)          # outward +u
    # v ranges along Fe: s = V_S - v
    low = [(V_S - 73.45, V_S - 14.8), (V_S - 8.2, V_S - 4.38)]   # s-ranges backed by the low wing
    cuts = sorted(set([0.0, Le] + [x for r in low for x in r]))
    for a, b in zip(cuts[:-1], cuts[1:]):
        backed = any(r[0] - 1e-3 <= a and b <= r[1] + 1e-3 for r in low)
        z0 = Z_EW if backed else 0.0
        if not backed:
            plain(B, Fe, a, b, 0, 0.6)
            z0 = 0.6
        curtain(B, Fe, a, b, z0, zb - 0.55, pitch=1.52, hz=(z0 + 3.4,) if zb - z0 > 5 else (), fin=0.2)
        B.fbox(INT, Fe, a, b, -5.0, -4.95, z0, zb - 0.55)
    B.fbox(CON, Fe, 0, Le, -0.6, 0.0, Z_EW - 0.5 if True else 0, Z_EW)       # edge beam over the low wing
    # columns behind the east glass
    for j in range(nt + 1):
        s = min(max(Le * j / nt, 0.4), Le - 0.4)
        x, y, _ = Fe.p(s, -0.6, 0)
        B.cyl(CON, x, y, 0.35, 0, zb - 0.55, seg=20)


def end_walls(B):
    """North (Kirkland) and south (Cambridge St) end walls of the trays: concrete with a stepped top that
    follows the roof, a clerestory ribbon under every step and storey ribbons in the lower part."""
    S = step_geo()
    for side in ("S", "N"):
        for k, (ua, ub, za, zb) in enumerate(S):
            if side == "S": F, L = FR(ua, V_S, ub, V_S); s_of = lambda u: u - ua
            else: F, L = FR(ub, V_N, ua, V_N); s_of = lambda u: ub - u
            ztop = za + 0.25
            # stepped parapet head: sloped top polygon (the wall top falls with the tread)
            zt_hi, zt_lo = za + 0.25, zb + 0.25
            # clerestory into the tray just below the step
            zct = za - 0.7
            if side == "S": hi_s, lo_s = 0.0, L
            else: hi_s, lo_s = L, 0.0
            # base wall: solid board-formed concrete with one ground-storey ribbon, then the stepped glass band
            zcb = za - 3.0
            plain(B, F, 0, L, 0, 0.9)
            ribbon(B, F, 0.0, L, 0.9, 3.0, pitch=1.9)
            plain(B, F, 0, L, 3.0, zcb)
            ribbon(B, F, 0.0, L, zcb, zct, pitch=1.52, transom=zcb + 1.0)
            # head: sloped prism between zct and the falling top
            def zt_at(s): return zt_hi + (zt_lo - zt_hi) * abs(s - hi_s) / L
            t = 0.45
            B.hexa(CONB, [F.p(0, 0.08, zct), F.p(L, 0.08, zct), F.p(L, -t, zct), F.p(0, -t, zct),
                          F.p(0, 0.08, zt_at(0)), F.p(L, 0.08, zt_at(L)), F.p(L, -t, zt_at(L)), F.p(0, -t, zt_at(0))])
            B.hexa(MET, [F.p(0, 0.10, zt_at(0)), F.p(L, 0.10, zt_at(L)), F.p(L, -t - 0.05, zt_at(L)), F.p(0, -t - 0.05, zt_at(0)),
                         F.p(0, 0.10, zt_at(0) + 0.06), F.p(L, 0.10, zt_at(L) + 0.06), F.p(L, -t - 0.05, zt_at(L) + 0.06), F.p(0, -t - 0.05, zt_at(0) + 0.06)])
            # riser end: the wall steps down at the low edge -> vertical return face (fills gap to next step's head)
            if k < NSTEP - 1:
                pass
        # vertical pier at each step edge (the riser's end) rising to the higher head
        for k, (ua, ub, za, zb) in enumerate(S):
            v = V_S if side == "S" else V_N
            if side == "S": F, L = FR(ub - 0.6, v, ub, v)
            else: F, L = FR(ub, v, ub - 0.6, v)
            B.fbox(CONB, F, 0, L, -0.45, 0.02, 0, zb + 0.25)


def low_wings(B):
    # Prescott-side low wing (lecture hall / shops), one tall storey, ribbon + concrete fascia
    for (u0, u1, v0, v1) in ((U_E, 49.3, 14.8, 73.45), (U_E, 47.78, 4.38, 8.2)):
        ring = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]       # W(+v) S(+u) E(-v) N(-u)
        sides = [(ring[1], ring[2]), (ring[2], ring[3]), (ring[3], ring[0])]
        for (a, b) in sides:
            F, L = FR(a[0], a[1], b[0], b[1])
            plain(B, F, 0, L, 0, 0.6)
            ribbon(B, F, 0.3, L - 0.3, 0.6, 3.3, pitch=1.9)
            plain(B, F, 0, 0.3, 0.6, 3.3); plain(B, F, L - 0.3, L, 0.6, 3.3)
            B.fbox(CONB, F, 0, L, -0.45, 0.12, 3.3, Z_EW)
            coping(B, F, 0, L, Z_EW)
        B.poly(ROOF, [W3(u0, v0, Z_EW - 0.1), W3(u0, v1, Z_EW - 0.1), W3(u1, v1, Z_EW - 0.1), W3(u1, v0, Z_EW - 0.1)][::-1])
    # north (Kirkland side) single-storey strip and south (Cambridge St) entry terrace wall
    for (u0, u1, v0, v1, h) in ((9.0, 40.78, -3.95, V_N, 3.5), (7.9, 40.7, V_S, 77.6, 1.1)):
        ring = [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]
        for i in range(4):
            a, b = ring[i], ring[(i + 1) % 4]
            F, L = FR(a[0], a[1], b[0], b[1])
            if h > 2:
                plain(B, F, 0, L, 0, 0.6)
                ribbon(B, F, 0.3, L - 0.3, 0.6, 2.7, pitch=1.9) if L > 3 else plain(B, F, 0, L, 0.6, 2.7)
                plain(B, F, 0, 0.3, 0.6, 2.7); plain(B, F, L - 0.3, L, 0.6, 2.7)
                B.fbox(CONB, F, 0, L, -0.45, 0.1, 2.7, h)
            else:
                plain(B, F, 0, L, 0, h, t=0.35)
            coping(B, F, 0, L, h, t=0.35 if h < 2 else 0.45)
        if h > 2:
            B.poly(ROOF, [W3(u0, v0, h - 0.1), W3(u0, v1, h - 0.1), W3(u1, v1, h - 0.1), W3(u1, v0, h - 0.1)][::-1])
        else:
            B.poly("g_curb", [W3(u0, v0, 0.04), W3(u0, v1, 0.04), W3(u1, v1, 0.04), W3(u1, v0, 0.04)][::-1])
            for j in range(9):                                     # steps down to the Cambridge St sidewalk
                pass


def build(B, r, P, He, Ht):
    quincy_block(B)
    trays(B)
    end_walls(B)
    low_wings(B)
