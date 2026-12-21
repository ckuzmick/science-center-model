"""318-16: University Hall, Harvard Yard (Charles Bulfinch, 1813-15) + the John Harvard statue (D. C. French, 1884).

University Hall (NRHP nomination): 140 x 50 ft, white Chelmsford granite ashlar, three storeys over an elevated
rusticated basement, hipped slate roof.  Both long (east/west) elevations: 13 bays = 3-bay wings + 7-bay centre.
Centre: four giant white-painted wooden Ionic pilasters, wooden balustrade on the roof above; two flights of stone
steps in the end bays of the centre lead to round-arched doors set in rusticated stonework.  First-storey windows
have flat arches; second-storey centre windows are very tall and round-headed (the old chapel / Faculty Room);
wing windows are rectangular with small oblong third-storey windows above.

John Harvard statue: seated bronze figure (17th-c. dress, cloak thrown back, open book on the knee, books under the
chair, rubbed shiny left shoe) on a ~6 ft fine-hammered granite pedestal inscribed JOHN HARVARD - FOUNDER - 1638,
in front of the west facade, on axis, facing west towards Johnston Gate."""
from sc_lib import *
import math, random
import sc_site
from mathutils import Vector, Matrix

PFX = "b318_16_"
GR = PFX + "granite"; ST = PFX + "stone"; WH = PFX + "white"; SASH = PFX + "sash"; MUN = PFX + "muntin"
GL = PFX + "glass"; DK = PFX + "dark"; BL = PFX + "blind"; DOOR = PFX + "door"; SL = PFX + "slate"; CU = PFX + "copper"
IRON = PFX + "rail_iron"; BAL = PFX + "rail_baluster"; BRZ = PFX + "bronze"; TOE = PFX + "toe"; PED = PFX + "pedestal"
TXT = PFX + "crest_text"; GUT = PFX + "gutter"

# vertical datum (m above grade)
ZW = 2.05            # first-floor level = top of the granite water table over the rusticated basement
ZB1, ZT1 = 2.62, 4.80            # first storey windows (flat arches)
ZBELT = 5.35                     # belt course under the second storey
ZB2, ZT2 = 6.10, 8.55            # second storey (wing) windows
ZB3, ZT3 = 9.35, 10.45           # third storey small oblong windows (wings)
ZBC, ZTC = 6.05, 10.45           # tall round-headed centre windows (top of arch)
ZARCH = 10.92                    # architrave bottom
REV = 0.36                       # window reveal depth (thick granite wall)


def materials(M):
    M.update({
        GR: mat_pbr("B318_16_Chelmsford_Granite", "granite_tile", 1.5, (0.63, 0.62, 0.59), sat=0.25, streak=0.28, ao=0.55, ao_dist=0.5,
                    mottle=0.14, joint_v=0.48, joint_u=1.37, joint_w=0.006, stains=0.18, stain_size=9.0),
        ST: mat_pbr("B318_16_Granite_Trim", "granite_tile", 1.2, (0.68, 0.67, 0.64), sat=0.2, streak=0.2, ao=0.5, ao_dist=0.3, mottle=0.1),
        PED: mat_pbr("B318_16_Pedestal_Granite", "granite_tile", 0.8, (0.40, 0.395, 0.38), sat=0.2, streak=0.12, ao=0.4, ao_dist=0.3, mottle=0.08),
        WH: mat_pbr("B318_16_White_Paint", "painted_plaster_wall", 2.0, (0.74, 0.73, 0.69), sat=0.2, streak=0.2, ao=0.45, ao_dist=0.4, mottle=0.05, rot2=0.0),
        BAL: mat_paint("B318_16_Baluster", (0.72, 0.71, 0.67), rough=0.5, dirt=0.15),
        SASH: mat_paint("B318_16_Sash", (0.80, 0.79, 0.75), rough=0.4, dirt=0.12),
        MUN: mat_paint("B318_16_Muntin", (0.80, 0.79, 0.75), rough=0.4, dirt=0.05),
        GL: mat_glass("B318_16_Glass", tint=(0.55, 0.60, 0.60), dark=0.35),
        DK: mat_flat("B318_16_Interior", (0.03, 0.028, 0.025), 0.9),
        BL: mat_flat("B318_16_Blind", (0.62, 0.58, 0.50), 0.8),
        DOOR: mat_paint("B318_16_Door", (0.035, 0.05, 0.04), rough=0.3, dirt=0.08),
        SL: mat_pbr("B318_16_Slate", "roof_slates_02", 2.0, (0.085, 0.088, 0.095), sat=0.4, mottle=0.25, nstrength=1.3, rot2=0.0, streak=0.2),
        CU: mat_pbr("B318_16_Copper", "rust_coarse_01", 2.0, (0.13, 0.25, 0.20), sat=0.4, mottle=0.3, streak=0.4, rough_min=0.45),
        IRON: mat_paint("B318_16_Iron", (0.015, 0.015, 0.015), rough=0.45, metallic=0.5, dirt=0.1),
        GUT: mat_paint("B318_16_Gutter", (0.13, 0.22, 0.17), rough=0.5, metallic=0.4, dirt=0.3),
        BRZ: mat_paint("B318_16_Bronze", (0.060, 0.050, 0.034), rough=0.38, metallic=0.9, dirt=0.35),
        TOE: mat_paint("B318_16_Polished_Toe", (0.80, 0.55, 0.30), rough=0.18, metallic=1.0, dirt=0.0),
        PFX + "dentil": mat_pbr("B318_16_Dentil", "granite_tile", 1.2, (0.68, 0.67, 0.64), sat=0.2, mottle=0.1),
        TXT: mat_paint("B318_16_Inscription", (0.55, 0.42, 0.20), rough=0.3, metallic=0.8, dirt=0.0),
    })


# ====================================================================== wall pieces
def _quad(B, m, F, s0, s1, z0, z1, d=0.0):
    if s1 - s0 < 1e-4 or z1 - z0 < 1e-4: return
    B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])


def _arc(c, zs, r, n, a0=math.pi, a1=0.0):
    return [(c + r * math.cos(a0 + (a1 - a0) * i / n), zs + r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def _wall_column(B, F, s0, s1, z0, z1, ops, m=GR):
    """Wall face of one bay column [s0,s1] x [z0,z1] with openings ops = [(a, b, zb, zt, arched)]."""
    cur = z0
    for (a, b, zb, zt, arched) in sorted(ops, key=lambda o: o[2]):
        _quad(B, m, F, s0, s1, cur, zb)
        _quad(B, m, F, s0, a, zb, zt); _quad(B, m, F, b, s1, zb, zt)
        if arched:
            r = (b - a) / 2; c = (a + b) / 2; zs = zt - r
            pts = _arc(c, zs, r, 12)                 # (a,zs) .. over the top .. (b,zs)
            left = [(a, zs), (a, zt), (c, zt)] + pts[5:0:-1]
            right = [(c, zt), (b, zt), (b, zs)] + pts[11:6:-1]
            for poly in (left, right):
                B.poly(m, [F.p(s, 0, z) for s, z in poly])
        cur = zt
    _quad(B, m, F, s0, s1, cur, z1)


def _opening_reveal(B, F, a, b, zb, zt, arched, m=GR, D=REV):
    """Granite reveal (jambs, head/soffit, sill bed) for an opening, depth D."""
    zs = zt - (b - a) / 2 if arched else zt
    for s_ in (a, b):
        B.poly(m, [F.p(s_, 0, zb), F.p(s_, -D, zb), F.p(s_, -D, zs), F.p(s_, 0, zs)])
    B.poly(m, [F.p(a, 0, zb), F.p(a, -D, zb), F.p(b, -D, zb), F.p(b, 0, zb)])
    if arched:
        r = (b - a) / 2; c = (a + b) / 2; pts = _arc(c, zs, r, 12)
        for (s1_, z1_), (s2_, z2_) in zip(pts[:-1], pts[1:]):
            B.poly(m, [F.p(s1_, 0, z1_), F.p(s2_, 0, z2_), F.p(s2_, -D, z2_), F.p(s1_, -D, z1_)])
    else:
        B.poly(m, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -D, zt), F.p(a, -D, zt)])


def _window(B, F, a, b, zb, zt, arched=False, cols=4, rows=3, rnd=None, D=REV, back=True):
    """Double-hung sash window set deep in the reveal: casing, two sashes with muntin grid, optional fanlight."""
    _opening_reveal(B, F, a, b, zb, zt, arched, D=D)
    r = (b - a) / 2; c = (a + b) / 2
    zs = zt - r if arched else zt
    dg = -D + 0.07                              # glass plane
    cw = 0.075                                  # casing width
    # casing (frame) around the opening
    B.fbox(SASH, F, a, a + cw, -D, -D + 0.12, zb, zs); B.fbox(SASH, F, b - cw, b, -D, -D + 0.12, zb, zs)
    B.fbox(SASH, F, a, b, -D, -D + 0.16, zb, zb + 0.07)                     # wooden sill
    if not arched:
        B.fbox(SASH, F, a, b, -D, -D + 0.12, zt - cw, zt)
    else:
        pts = _arc(c, zs, r, 12); pin = _arc(c, zs, r - cw, 12)
        for i in range(12):
            q = [pts[i], pts[i + 1], pin[i + 1], pin[i]]
            B.hexa(SASH, [F.p(s, -D, z) for s, z in q] + [F.p(s, -D + 0.12, z) for s, z in q])
    ia, ib, iz0 = a + cw, b - cw, zb + 0.07
    izs = zs if arched else zt - cw
    # glass + dark room behind (so the building is not see-through)
    if arched:
        pin = _arc(c, zs, r - cw, 12)
        B.poly(GL, [F.p(ia, dg, iz0), F.p(ib, dg, iz0)] + [F.p(s, dg, z) for s, z in pin])
        if back: B.poly(DK, [F.p(ia, -D - 0.7, iz0), F.p(ib, -D - 0.7, iz0)] + [F.p(s, -D - 0.7, z) for s, z in pin])
    else:
        B.poly(GL, [F.p(ia, dg, iz0), F.p(ib, dg, iz0), F.p(ib, dg, izs), F.p(ia, dg, izs)])
        if back: _quad(B, DK, F, ia, ib, iz0, izs, d=-D - 0.7)
    # sashes: rectangular part split into lower + upper sash
    zm = (iz0 + izs) / 2 if not arched else iz0 + (izs - iz0) * 0.5
    st = 0.055
    for (z0, z1, dd) in ((iz0, zm, -D + 0.075), (zm, izs, -D + 0.035)):
        B.fbox(SASH, F, ia, ib, dd, dd + 0.05, z0, z0 + st); B.fbox(SASH, F, ia, ib, dd, dd + 0.05, z1 - st, z1)
        B.fbox(SASH, F, ia, ia + st, dd, dd + 0.05, z0, z1); B.fbox(SASH, F, ib - st, ib, dd, dd + 0.05, z0, z1)
        for k in range(1, cols):
            s = ia + (ib - ia) * k / cols
            B.fbox(MUN, F, s - 0.013, s + 0.013, dd + 0.01, dd + 0.04, z0, z1)
        for k in range(1, rows):
            z = z0 + (z1 - z0) * k / rows
            B.fbox(MUN, F, ia, ib, dd + 0.01, dd + 0.04, z - 0.013, z + 0.013)
    if arched:                                                               # fanlight: radial bars + inner ring
        B.fbox(SASH, F, ia, ib, -D + 0.035, -D + 0.09, zs - 0.03, zs + 0.03)
        rr = r - cw
        for k in range(1, 4):
            ang = math.pi * k / 4
            p1 = F.p(c, -D + 0.06, zs); p2 = F.p(c + rr * math.cos(ang), -D + 0.06, zs + rr * math.sin(ang))
            B.beam(MUN, p1, p2, w=0.03, h=0.03, up=(F.n[0], F.n[1], 0))
        ring = _arc(c, zs, rr * 0.45, 8)
        for (s1_, z1_), (s2_, z2_) in zip(ring[:-1], ring[1:]):
            B.beam(MUN, F.p(s1_, -D + 0.06, z1_), F.p(s2_, -D + 0.06, z2_), w=0.03, h=0.03, up=(F.n[0], F.n[1], 0))
    # a few drawn blinds / shades behind the glass
    if rnd is not None and rnd.random() < 0.35:
        f = rnd.uniform(0.15, 0.55)
        _quad(B, BL, F, ia + 0.02, ib - 0.02, izs - (izs - iz0) * f, izs, d=-D - 0.02)


def _sill(B, F, a, b, zb):
    B.fbox(ST, F, a - 0.09, b + 0.09, -0.02, 0.09, zb - 0.13, zb)


def _flat_arch(B, F, a, b, zt, h=0.42):
    """Splayed granite flat arch (lintel) with keystone."""
    e = 0.2
    B.hexa(ST, [F.p(a, 0.0, zt), F.p(b, 0.0, zt), F.p(b, 0.035, zt), F.p(a, 0.035, zt),
                F.p(a - e, 0.0, zt + h), F.p(b + e, 0.0, zt + h), F.p(b + e, 0.035, zt + h), F.p(a - e, 0.035, zt + h)])
    c = (a + b) / 2
    B.hexa(ST, [F.p(c - 0.13, 0.0, zt - 0.04), F.p(c + 0.13, 0.0, zt - 0.04), F.p(c + 0.13, 0.07, zt - 0.04), F.p(c - 0.13, 0.07, zt - 0.04),
                F.p(c - 0.18, 0.0, zt + h + 0.02), F.p(c + 0.18, 0.0, zt + h + 0.02), F.p(c + 0.18, 0.07, zt + h + 0.02), F.p(c - 0.18, 0.07, zt + h + 0.02)])


def _archivolt(B, F, a, b, zt, w=0.28, n=11, key=True, m=ST, proj=0.04, rust=False):
    """Voussoir ring around a round arch (zt = top of the opening)."""
    r = (b - a) / 2; c = (a + b) / 2; zs = zt - r
    for i in range(n):
        a0 = math.pi * (1 - i / n); a1 = math.pi * (1 - (i + 1) / n)
        gap = 0.012
        a0 -= gap / r; a1 += gap / r
        ww = w * (1.25 if rust and i % 2 else 1.0)
        q = [(c + r * math.cos(a0), zs + r * math.sin(a0)), (c + r * math.cos(a1), zs + r * math.sin(a1)),
             (c + (r + ww) * math.cos(a1), zs + (r + ww) * math.sin(a1)), (c + (r + ww) * math.cos(a0), zs + (r + ww) * math.sin(a0))]
        pr = proj * (1.8 if (key and i == n // 2) else 1.0)
        B.hexa(m, [F.p(s, 0.0, z) for s, z in q] + [F.p(s, pr, z) for s, z in q])
    if key:
        B.fbox(m, F, c - 0.14, c + 0.14, 0.0, proj * 2.2, zt - 0.05, zt + w + 0.12)


# ====================================================================== ornament
def _ionic_pilaster(B, F, s, z0, z1):
    hw = 0.40
    B.fbox(WH, F, s - hw - 0.08, s + hw + 0.08, 0.0, 0.28, z0, z0 + 0.42)          # pedestal / plinth
    B.fbox(WH, F, s - hw - 0.05, s + hw + 0.05, 0.0, 0.25, z0 + 0.42, z0 + 0.52)   # torus (squared)
    B.fbox(WH, F, s - hw - 0.02, s + hw + 0.02, 0.0, 0.22, z0 + 0.52, z0 + 0.60)
    B.fbox(WH, F, s - hw, s + hw, 0.0, 0.18, z0 + 0.60, z1 - 0.42)                 # shaft
    for k in (-2, -1, 0, 1, 2):                                                    # flutes suggested by thin fillets
        ss = s + k * 0.13
        B.fbox(WH, F, ss - 0.02, ss + 0.02, 0.18, 0.2, z0 + 0.9, z1 - 0.7)
    B.fbox(WH, F, s - hw - 0.03, s + hw + 0.03, 0.0, 0.22, z1 - 0.42, z1 - 0.34)   # astragal
    B.fbox(WH, F, s - hw + 0.02, s + hw - 0.02, 0.0, 0.27, z1 - 0.34, z1 - 0.16)   # echinus
    for sg in (-1, 1):                                                             # volutes
        x = s + sg * (hw - 0.02)
        B.pipe(WH, F.p(x, 0.0, z1 - 0.3), F.p(x, 0.31, z1 - 0.3), 0.14, seg=14)
        B.pipe(WH, F.p(x - sg * 0.02, 0.31, z1 - 0.3), F.p(x - sg * 0.02, 0.33, z1 - 0.3), 0.06, seg=10)
    B.fbox(WH, F, s - hw - 0.1, s + hw + 0.1, 0.0, 0.34, z1 - 0.16, z1)            # abacus


def _balustrade(B, F, s0, s1, z, h=1.05, d=0.12, posts=()):
    B.fbox(WH, F, s0, s1, d - 0.2, d + 0.2, z, z + 0.2)                            # plinth
    B.fbox(WH, F, s0 - 0.04, s1 + 0.04, d - 0.18, d + 0.2, z + h - 0.13, z + h)    # handrail
    B.fbox(WH, F, s0 - 0.07, s1 + 0.07, d - 0.2, d + 0.22, z + h - 0.03, z + h + 0.02)
    for p in posts:
        B.fbox(WH, F, p - 0.24, p + 0.24, d - 0.24, d + 0.24, z, z + h + 0.08)
        B.fbox(WH, F, p - 0.28, p + 0.28, d - 0.28, d + 0.28, z + h + 0.08, z + h + 0.16)
    n = int((s1 - s0) / 0.29)
    for i in range(n):
        c = s0 + (s1 - s0) * (i + 0.5) / n
        if any(abs(c - p) < 0.36 for p in posts): continue
        x, y, _ = F.p(c, d, 0)
        prof = ((z + 0.2, 0.055), (z + 0.26, 0.07), (z + 0.36, 0.105), (z + 0.55, 0.085), (z + 0.72, 0.05), (z + 0.80, 0.045), (z + 0.86, 0.065), (z + h - 0.13, 0.06))
        for (za, ra), (zb_, rb) in zip(prof[:-1], prof[1:]):
            B.cyl(BAL, x, y, ra, za, zb_, seg=8, r_top=rb, cap=False)


def _entablature(B, F, s0, s1, He):
    """Granite architrave + frieze + modillion-less Bulfinch cornice."""
    B.fbox(ST, F, s0 - 0.06, s1 + 0.06, 0.0, 0.07, ZARCH, ZARCH + 0.38)                 # architrave
    B.fbox(ST, F, s0 - 0.08, s1 + 0.08, 0.0, 0.11, ZARCH + 0.32, ZARCH + 0.40)          # architrave fillet
    B.fbox(GR, F, s0 - 0.04, s1 + 0.04, 0.0, 0.04, ZARCH + 0.40, He - 0.78)             # frieze
    B.fbox(ST, F, s0 - 0.12, s1 + 0.12, 0.0, 0.16, He - 0.78, He - 0.66)                # bed mould
    B.fbox(ST, F, s0 - 0.22, s1 + 0.22, 0.0, 0.30, He - 0.66, He - 0.52)
    n = int((s1 - s0) / 0.24)
    for i in range(n):                                                                  # dentils
        s = s0 + (i + 0.5) * (s1 - s0) / n
        B.fbox(PFX + "dentil", F, s - 0.06, s + 0.06, 0.15, 0.36, He - 0.52, He - 0.38)
    B.fbox(ST, F, s0 - 0.45, s1 + 0.45, 0.0, 0.62, He - 0.38, He - 0.12)                # corona
    B.fbox(ST, F, s0 - 0.5, s1 + 0.5, 0.0, 0.68, He - 0.12, He)                         # cymatium / gutter lip


# ====================================================================== facades
def _long_facade(B, F, L, rnd, front):
    nb = 13; bw = L / nb
    door_bays = (3, 9)
    for k in range(nb):
        s0, s1 = k * bw, (k + 1) * bw; c = (s0 + s1) / 2
        centre = 3 <= k <= 9
        ops = []
        # basement window (skip under the stairs)
        if k not in door_bays:
            a, b = c - 0.5, c + 0.5
            ops.append((a, b, 0.55, 1.55, False))
        # first storey
        if k in door_bays:
            dw = 1.80; ops.append((c - dw / 2, c + dw / 2, ZW, 5.18, True))
        else:
            ops.append((c - 0.6, c + 0.6, ZB1, ZT1, False))
        # upper storeys
        if centre:
            ops.append((c - 0.68, c + 0.68, ZBC, ZTC, True))
        else:
            ops.append((c - 0.6, c + 0.6, ZB2, ZT2, False))
            ops.append((c - 0.6, c + 0.6, ZB3, ZT3, False))
        _wall_column(B, F, s0, s1, 0.0, He_, ops)
        for (a, b, zb, zt, arched) in ops:
            if zb < 1.0:                                                        # basement: iron-barred window
                _window(B, F, a, b, zb, zt, False, cols=3, rows=2, rnd=None, D=0.3)
                _sill(B, F, a, b, zb)
                B.fbox(ST, F, a - 0.12, b + 0.12, 0.0, 0.07, zt, zt + 0.3)
                for q in range(1, 5):
                    s = a + (b - a) * q / 5
                    B.fbox(IRON, F, s - 0.012, s + 0.012, -0.06, -0.035, zb, zt)
            elif zb == ZW:                                                      # entrance
                _door(B, F, a, b, zb, zt, rnd)
            elif arched:
                _window(B, F, a, b, zb, zt, True, cols=4, rows=4, rnd=rnd)
                _sill(B, F, a, b, zb)
                _archivolt(B, F, a, b, zt, w=0.30, n=13)
                B.fbox(ST, F, a - 0.16, a + 0.02, 0.0, 0.06, zt - (b - a) / 2 - 0.22, zt - (b - a) / 2)   # imposts
                B.fbox(ST, F, b - 0.02, b + 0.16, 0.0, 0.06, zt - (b - a) / 2 - 0.22, zt - (b - a) / 2)
            else:
                small = zb == ZB3
                _window(B, F, a, b, zb, zt, False, cols=4, rows=(2 if small else 3), rnd=rnd)
                _sill(B, F, a, b, zb)
                if zb == ZB1: _flat_arch(B, F, a, b, zt, 0.42)
                elif zb == ZB2: B.fbox(ST, F, a - 0.14, b + 0.14, 0.0, 0.05, zt, zt + 0.34)
        if k in door_bays:
            _stairs(B, F, c, front)
    # rusticated basement: channelled ashlar courses between the openings
    _rustication(B, F, L, bw, door_bays)
    # water table, belt course, sill course
    B.fbox(ST, F, -0.12, L + 0.12, 0.0, 0.14, ZW - 0.22, ZW)
    B.fbox(ST, F, -0.12, L + 0.12, 0.0, 0.05, ZW - 0.30, ZW - 0.22)
    B.fbox(ST, F, -0.06, L + 0.06, 0.0, 0.10, ZBELT, ZBELT + 0.26)
    B.fbox(ST, F, -0.06, L + 0.06, 0.0, 0.05, ZBELT + 0.26, ZBELT + 0.32)
    # giant Ionic order on the centre (flanking the entrance bays), resting on the belt course
    for kk in (3, 4, 9, 10):
        _ionic_pilaster(B, F, kk * bw, ZBELT + 0.32, ZARCH)
    _entablature(B, F, 0.0, L, He_)
    # wooden balustrade above the centre on the roof edge
    posts = [kk * bw for kk in (3, 4, 9, 10)] + [kk * bw + bw / 2 for kk in (5, 6, 7, 8)]
    posts = sorted([kk * bw for kk in (3, 4, 9, 10)] + [5.5 * bw, 8.5 * bw]) + [7.0 * bw]
    _balustrade(B, F, 3 * bw - 0.2, 10 * bw + 0.2, He_, posts=sorted(posts), d=0.22)


def _rustication(B, F, L, bw, door_bays):
    """Proud channelled granite courses on the basement storey (the 'rusticated basement')."""
    zc = [0.0, 0.46, 0.92, 1.38, ZW - 0.30]
    for k in range(13):
        s0, s1 = k * bw, (k + 1) * bw; c = (s0 + s1) / 2
        segs = [(s0, s1)] if k in door_bays else [(s0, c - 0.5 - 0.0), (c + 0.5, s1)]
        for (a, b) in segs:
            for j in range(len(zc) - 1):
                z0, z1 = zc[j] + 0.016, zc[j + 1] - 0.016
                # block joints staggered per course
                off = 0.0 if j % 2 == 0 else 0.6
                cuts = [a]
                x = s0 - off
                while x < b:
                    x += 1.2
                    if a + 0.25 < x < b - 0.25: cuts.append(x)
                cuts.append(b)
                for u0, u1 in zip(cuts[:-1], cuts[1:]):
                    u0_, u1_ = u0 + (0.012 if u0 > s0 + 1e-6 or k == 0 else 0.0), u1 - (0.012 if u1 < s1 - 1e-6 or k == 12 else 0.0)
                    B.fbox(GR, F, u0_, u1_, 0.0, 0.05, z0, z1)


def _door(B, F, a, b, zb, zt, rnd):
    """Round-arched entrance in rusticated granite: panelled double doors, fanlight, voussoirs, lantern."""
    _opening_reveal(B, F, a, b, zb, zt, True, D=0.55)
    r = (b - a) / 2; c = (a + b) / 2; zs = zt - r; D = 0.55
    # double doors (6 panels each)
    B.fbox(DOOR, F, a, b, -D, -D + 0.06, zb, zs - 0.08)
    for sg in (-1, 1):
        x0, x1 = (a + 0.1, c - 0.05) if sg < 0 else (c + 0.05, b - 0.1)
        for (z0, z1) in ((zb + 0.2, zb + 0.95), (zb + 1.1, zb + 1.85), (zb + 2.0, zs - 0.25)):
            B.fbox(DOOR, F, x0 + 0.06, x1 - 0.06, -D + 0.06, -D + 0.09, z0, z1)
        B.fbox(IRON, F, c + sg * 0.12 - 0.02, c + sg * 0.12 + 0.02, -D + 0.09, -D + 0.14, zb + 1.0, zb + 1.3)
    B.fbox(DOOR, F, c - 0.02, c + 0.02, -D + 0.06, -D + 0.1, zb, zs - 0.08)
    B.fbox(SASH, F, a, b, -D, -D + 0.12, zs - 0.12, zs)                         # transom bar
    pts = _arc(c, zs, r, 14)
    B.poly(GL, [F.p(s, -D + 0.04, z) for s, z in pts])
    B.poly(DK, [F.p(s, -D - 0.6, z) for s, z in pts])
    for k in range(1, 6):                                                       # fanlight spokes
        ang = math.pi * k / 6
        B.beam(MUN, F.p(c, -D + 0.07, zs), F.p(c + (r - 0.02) * math.cos(ang), -D + 0.07, zs + (r - 0.02) * math.sin(ang)),
               w=0.035, h=0.035, up=(F.n[0], F.n[1], 0))
    ring = _arc(c, zs, 0.32, 8)
    for (s1_, z1_), (s2_, z2_) in zip(ring[:-1], ring[1:]):
        B.beam(MUN, F.p(s1_, -D + 0.07, z1_), F.p(s2_, -D + 0.07, z2_), w=0.04, h=0.04, up=(F.n[0], F.n[1], 0))
    # rusticated surround: alternating long/short jamb blocks + voussoirs with keystone
    z = zb; j = 0
    while z < zs - 0.05:
        h = min(0.44, zs - z)
        w = 0.62 if j % 2 == 0 else 0.42
        for sg in (-1, 1):
            e = a if sg < 0 else b
            s0_, s1_ = (e - w, e) if sg < 0 else (e, e + w)
            B.fbox(ST, F, s0_ + 0.012, s1_ - 0.012, 0.0, 0.08, z + 0.012, z + h - 0.012)
        z += h; j += 1
    _archivolt(B, F, a, b, zt, w=0.5, n=9, key=True, m=ST, proj=0.08, rust=True)


def _stairs(B, F, c, front):
    """Granite flight up to the first floor, with wrought-iron railings."""
    n = 12; rise = ZW / n; tread = 0.30; w = 2.7; land = 1.25
    for i in range(n):
        z1 = ZW - i * rise
        d1 = land + i * tread
        B.fbox(ST, F, c - w / 2, c + w / 2, 0.0, d1 + 0.03, 0.0, z1)
    # cheek walls
    for sg in (-1, 1):
        s0 = c + sg * w / 2; s1 = s0 + sg * 0.3
        pts = [(0.0, 0.0), (land + n * tread + 0.25, 0.0), (land + n * tread + 0.25, 0.32), (land + 0.1, ZW + 0.12), (0.0, ZW + 0.12)]
        for ss in (s0, s1):
            B.poly(ST, [F.p(ss, d, z) for d, z in pts])
        for (d1, z1), (d2, z2) in zip(pts, pts[1:] + pts[:1]):
            B.poly(ST, [F.p(s0, d1, z1), F.p(s0, d2, z2), F.p(s1, d2, z2), F.p(s1, d1, z1)])
        # iron railing on the cheek
        sr = (s0 + s1) / 2; h = 0.95
        top = [(0.0, ZW + 0.12 + h), (land + 0.1, ZW + 0.12 + h), (land + n * tread + 0.1, 0.32 + h)]
        for (d1, z1), (d2, z2) in zip(top[:-1], top[1:]):
            B.pipe(IRON, F.p(sr, d1, z1), F.p(sr, d2, z2), 0.025, seg=8)
            B.pipe(IRON, F.p(sr, d1, z1 - h + 0.12), F.p(sr, d2, z2 - h + 0.12), 0.012, seg=6)
        dd = 0.1
        while dd < land + n * tread + 0.1:
            if dd <= land + 0.1: zb_ = ZW + 0.12
            else: zb_ = ZW + 0.12 + (0.32 - ZW - 0.12) * (dd - land - 0.1) / (n * tread)
            B.box(IRON, *(lambda p: (p[0] - 0.011, p[0] + 0.011, p[1] - 0.011, p[1] + 0.011))(F.p(sr, dd, 0)), zb_, zb_ + h)
            dd += 0.13
        x, y, _ = F.p(sr, land + n * tread + 0.1, 0)
        B.cyl(IRON, x, y, 0.035, 0.32, 0.32 + h + 0.12, seg=8)
        B.cyl(IRON, x, y, 0.06, 0.32 + h + 0.12, 0.32 + h + 0.2, seg=8)


def _end_facade(B, F, L, rnd):
    nb = 4; bw = (L - 0.6) / nb
    for k in range(nb):
        s0, s1 = 0.3 + k * bw, 0.3 + (k + 1) * bw; c = (s0 + s1) / 2
        ops = [(c - 0.5, c + 0.5, 0.55, 1.55, False), (c - 0.6, c + 0.6, ZB1, ZT1, False),
               (c - 0.6, c + 0.6, ZB2, ZT2, False), (c - 0.6, c + 0.6, ZB3, ZT3, False)]
        _wall_column(B, F, s0, s1, 0.0, He_, ops)
        for (a, b, zb, zt, arched) in ops:
            if zb < 1.0:
                _window(B, F, a, b, zb, zt, False, cols=3, rows=2, D=0.3); _sill(B, F, a, b, zb)
                B.fbox(ST, F, a - 0.12, b + 0.12, 0.0, 0.07, zt, zt + 0.3)
                for q in range(1, 5):
                    s = a + (b - a) * q / 5
                    B.fbox(IRON, F, s - 0.012, s + 0.012, -0.06, -0.035, zb, zt)
                continue
            _window(B, F, a, b, zb, zt, False, cols=4, rows=(2 if zb == ZB3 else 3), rnd=rnd); _sill(B, F, a, b, zb)
            if zb == ZB1: _flat_arch(B, F, a, b, zt, 0.42)
            elif zb == ZB2: B.fbox(ST, F, a - 0.14, b + 0.14, 0.0, 0.05, zt, zt + 0.34)
    _quad(B, GR, F, 0.0, 0.3, 0.0, He_); _quad(B, GR, F, L - 0.3, L, 0.0, He_)
    # basement rustication on the end wall
    for j, (z0, z1) in enumerate(((0.0, 0.46), (0.46, 0.92), (0.92, 1.38), (1.38, ZW - 0.3))):
        for k in range(nb):
            s0, s1 = 0.3 + k * bw, 0.3 + (k + 1) * bw; c = (s0 + s1) / 2
            for (a, b) in ((s0 if k else 0.0, c - 0.5), (c + 0.5, s1 if k < nb - 1 else L)):
                B.fbox(GR, F, a + 0.012, b - 0.012, 0.0, 0.05, z0 + 0.016, z1 - 0.016)
    B.fbox(ST, F, -0.12, L + 0.12, 0.0, 0.14, ZW - 0.22, ZW)
    B.fbox(ST, F, -0.12, L + 0.12, 0.0, 0.05, ZW - 0.30, ZW - 0.22)
    B.fbox(ST, F, -0.06, L + 0.06, 0.0, 0.10, ZBELT, ZBELT + 0.26)
    B.fbox(ST, F, -0.06, L + 0.06, 0.0, 0.05, ZBELT + 0.26, ZBELT + 0.32)
    _entablature(B, F, 0.0, L, He_)


# ====================================================================== roof
def _roof(B, W, s0, s1, t0, t1, He, pitch=24.0):
    ov = 0.62
    a0, a1, b0, b1 = s0 - ov, s1 + ov, t0 - ov, t1 + ov
    h = (b1 - b0) / 2; rise = h * math.tan(math.radians(pitch)); zr = He + rise; tm = (b0 + b1) / 2
    A, Bq, C, Dq = W(a0, b0, He), W(a1, b0, He), W(a1, b1, He), W(a0, b1, He)
    R0, R1 = W(a0 + h, tm, zr), W(a1 - h, tm, zr)
    th = 0.12
    for pts in ((A, Bq, R1, R0), (Bq, C, R1), (C, Dq, R0, R1), (Dq, A, R0)):
        B.poly(SL, list(pts))
    B.poly(SL, [(p[0], p[1], p[2] - th) for p in (A, Dq, C, Bq)])
    for p, q in ((A, Bq), (Bq, C), (C, Dq), (Dq, A)):
        B.poly(SL, [p, q, (q[0], q[1], q[2] - th), (p[0], p[1], p[2] - th)])
    # copper ridge + hip rolls
    B.beam(CU, (R0[0], R0[1], zr + 0.05), (R1[0], R1[1], zr + 0.05), w=0.26, h=0.12)
    for e0, e1 in ((A, R0), (Bq, R1), (C, R1), (Dq, R0)):
        B.beam(CU, (e0[0], e0[1], e0[2] + 0.05), (e1[0], e1[1], e1[2] + 0.05), w=0.2, h=0.09)
    return zr, h, tm, rise


def _chimney(B, W, s, t, zb, zt, us):
    """Granite chimney stack with projecting cap."""
    def rect(hs, ht, z):
        return [W(s - hs, t - ht, z), W(s + hs, t - ht, z), W(s + hs, t + ht, z), W(s - hs, t + ht, z)]
    B.hexa(GR, rect(0.75, 0.55, zb) + rect(0.75, 0.55, zt - 0.35))
    B.hexa(ST, rect(0.86, 0.66, zt - 0.35) + rect(0.86, 0.66, zt - 0.2))
    B.hexa(ST, rect(0.8, 0.6, zt - 0.2) + rect(0.8, 0.6, zt))
    for k in (-0.38, 0.0, 0.38):
        x, y, _ = W(s + k, t, 0)
        B.cyl(PFX + "dark", x, y, 0.1, zt, zt + 0.02, seg=8)


# ====================================================================== John Harvard statue
def _ell(B, m, X, c, r, Rm, seg=14, rings=9, squash=None):
    """Ellipsoid in statue-local coords: centre c, radii r, rotation matrix Rm; X maps local->world."""
    V = []
    for i in range(rings + 1):
        th = math.pi * i / rings
        row = []
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            p = Vector((r[0] * math.sin(th) * math.cos(ph), r[1] * math.sin(th) * math.sin(ph), r[2] * math.cos(th)))
            if squash: p = squash(p)
            row.append(X(Vector(c) + Rm @ p))
        V.append(row)
    for i in range(rings):
        for j in range(seg):
            jj = (j + 1) % seg
            if i == 0: B.poly(m, [V[0][j], V[1][j], V[1][jj]])
            elif i == rings - 1: B.poly(m, [V[i][j], V[i + 1][j], V[i][jj]])
            else: B.poly(m, [V[i][j], V[i + 1][j], V[i + 1][jj], V[i][jj]])


def _limb(B, m, X, p1, p2, r1, r2, seg=12):
    p1, p2 = Vector(p1), Vector(p2); d = p2 - p1; L = d.length
    x = d / L; y = x.orthogonal().normalized(); z = x.cross(y)
    R1 = [X(p1 + (y * math.cos(2 * math.pi * i / seg) + z * math.sin(2 * math.pi * i / seg)) * r1) for i in range(seg)]
    R2 = [X(p2 + (y * math.cos(2 * math.pi * i / seg) + z * math.sin(2 * math.pi * i / seg)) * r2) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        B.poly(m, [R1[i], R1[j], R2[j], R2[i]])
    _ell(B, m, X, p1, (r1, r1, r1), Matrix.Identity(3), seg=seg, rings=6)
    _ell(B, m, X, p2, (r2, r2, r2), Matrix.Identity(3), seg=seg, rings=6)


def _rot(ax, ay, az):
    return (Matrix.Rotation(az, 3, "Z") @ Matrix.Rotation(ay, 3, "Y") @ Matrix.Rotation(ax, 3, "X"))


def _text(B, m, Xp, body, size, zc, depth_out):
    """Inscription letters from a Blender text curve, laid on the pedestal's front face (Xp(u, v) -> world)."""
    try:
        cu = bpy.data.curves.new("b318_16_txt", "FONT"); cu.body = body; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
        ob = bpy.data.objects.new("b318_16_txt", cu); bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
        for p in me.polygons:
            pts = [me.vertices[i].co for i in p.vertices]
            B.poly(m, [Xp(v.x, zc + v.y) for v in pts])
        ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    except Exception as e:
        print("b318_16 text failed", repr(e))


def _statue(B, base, f):
    """base = pedestal centre on the ground; f = unit forward (gaze) direction in the ground plane."""
    fx, fy = f; lx, ly = -fy, fx
    def W(a, b, z):  # a forward, b left
        return (base[0] + fx * a + lx * b, base[1] + fy * a + ly * b, z)
    def box(m, a0, a1, b0, b1, z0, z1):
        B.hexa(m, [W(a0, b0, z0), W(a1, b0, z0), W(a1, b1, z0), W(a0, b1, z0), W(a0, b0, z1), W(a1, b0, z1), W(a1, b1, z1), W(a0, b1, z1)])
    # granite pedestal (~6 ft): base step, die with moulded base and cap
    box(PED, -1.55, 1.55, -1.40, 1.40, -0.1, 0.16)                  # paving pad
    box(PED, -1.32, 1.32, -1.17, 1.17, 0.16, 0.44)                  # bottom step
    box(PED, -1.15, 1.15, -1.00, 1.00, 0.44, 0.62)                  # base moulding
    box(PED, -1.07, 1.07, -0.92, 0.92, 0.62, 0.70)
    box(PED, -1.00, 1.00, -0.85, 0.85, 0.70, 1.62)                  # die
    box(PED, -1.06, 1.06, -0.91, 0.91, 1.62, 1.70)                  # cap mouldings
    box(PED, -1.14, 1.14, -0.99, 0.99, 1.70, 1.84)
    box(PED, -1.10, 1.10, -0.95, 0.95, 1.84, 1.90)
    zt = 1.90
    # inscription on the front (west) face: JOHN HARVARD / FOUNDER / 1638
    def Xp(u, v): return W(1.0 + 0.004, u, v)
    _text(B, TXT, Xp, "JOHN HARVARD", 0.115, 1.30, 0.0)
    _text(B, TXT, Xp, "FOUNDER", 0.10, 1.11, 0.0)
    _text(B, TXT, Xp, "1638", 0.10, 0.93, 0.0)
    def Xb(u, v): return W(-1.0 - 0.004, -u, v)
    _text(B, TXT, Xb, "GIVEN BY SAMUEL JAMES BRIDGE", 0.06, 1.2, 0.0)
    # bronze seals on the side faces (Emmanuel College / Harvard Veritas)
    for sg in (-1, 1):
        x, y, _ = W(0.0, sg * 0.85, 0)
        B.pipe(BRZ, (x, y, 1.18), (x + lx * sg * 0.03, y + ly * sg * 0.03, 1.18), 0.22, seg=20)
    # bronze plinth (61 x 72 in) with the seated figure
    box(BRZ, -0.92, 0.92, -0.78, 0.78, zt, zt + 0.18)
    z0 = zt + 0.18
    S = 1.12                                                          # heroic scale vs life size
    def X(p):
        p = Vector(p) * S
        return W(p.x, p.y, z0 + p.z)
    Q = lambda *a: Vector(a)
    # ---- carved high-backed chair (flat-shaded boxes)
    def hx(m, a0, a1, b0, b1, c0, c1):
        B.hexa(m, [X((a0, b0, c0)), X((a1, b0, c0)), X((a1, b1, c0)), X((a0, b1, c0)),
                   X((a0, b0, c1)), X((a1, b0, c1)), X((a1, b1, c1)), X((a0, b1, c1))])
    for (a, b) in ((-0.46, -0.38), (-0.46, 0.38), (0.22, -0.38), (0.22, 0.38)):
        hx(BRZ, a - 0.045, a + 0.045, b - 0.045, b + 0.045, 0.0, 0.52)
    hx(BRZ, -0.47, -0.43, -0.36, 0.36, 0.06, 0.14)                    # stretchers
    hx(BRZ, 0.19, 0.25, -0.36, 0.36, 0.06, 0.14)
    hx(BRZ, -0.52, 0.30, -0.44, 0.44, 0.50, 0.60)                     # seat
    hx(BRZ, -0.60, -0.50, -0.40, 0.40, 0.60, 1.55)                    # back panel
    hx(BRZ, -0.63, -0.47, -0.45, 0.45, 1.55, 1.63)                    # crest rail
    for b in (-0.42, 0.42):
        hx(BRZ, -0.61, -0.49, b - 0.05, b + 0.05, 0.55, 1.62)          # back posts
        _sm_ell(B, BRZ, X, Q(-0.55, b, 1.70), (0.06, 0.06, 0.08), seg=12, rings=8)   # finials
        hx(BRZ, -0.50, 0.24, b - 0.045, b + 0.045, 0.86, 0.93)        # arm rests
        hx(BRZ, 0.15, 0.22, b - 0.035, b + 0.035, 0.60, 0.88)          # arm supports
    # books stacked under the chair
    for i, (a, b, w, h, ang) in enumerate(((-0.10, 0.0, 0.34, 0.09, 0.1), (-0.07, 0.02, 0.30, 0.08, -0.25), (-0.05, -0.03, 0.28, 0.07, 0.4))):
        zz = i * 0.085; c, s = math.cos(ang), math.sin(ang)
        q = [(a + c * u - s * v, b + s * u + c * v) for u, v in ((-w / 2, -w * 0.7), (w / 2, -w * 0.7), (w / 2, w * 0.7), (-w / 2, w * 0.7))]
        B.hexa(BRZ, [X((u, v, zz)) for u, v in q] + [X((u, v, zz + h)) for u, v in q])
    # ---- the figure: smooth-shaded closed surfaces
    E = lambda c, r, **k: _sm_ell(B, BRZ, X, Q(*c), r, **k)
    Lb = lambda p1, p2, r1, r2, **k: _sm_limb(B, BRZ, X, Q(*p1), Q(*p2), r1, r2, **k)
    E((-0.16, 0.0, 0.72), (0.30, 0.27, 0.14))                         # seat / hips
    # legs: left foot thrust forward (the polished shoe), right drawn back
    hipL, hipR = (-0.10, 0.14, 0.72), (-0.10, -0.14, 0.72)
    kneeL, kneeR = (0.36, 0.16, 0.74), (0.33, -0.16, 0.72)
    ankL, ankR = (0.58, 0.19, 0.10), (0.30, -0.19, 0.09)
    Lb(hipL, kneeL, 0.155, 0.11); Lb(hipR, kneeR, 0.155, 0.11)    # full breeches
    E(kneeL, (0.115, 0.115, 0.10)); E(kneeR, (0.115, 0.115, 0.10))        # breeches gathered at the knee
    Lb(kneeL, ankL, 0.085, 0.055); Lb(kneeR, ankR, 0.085, 0.055)    # stockings
    E((0.66, 0.19, 0.045), (0.15, 0.058, 0.05))                       # left shoe
    _sm_ell(B, TOE, X, Q(0.74, 0.19, 0.05), (0.08, 0.056, 0.045))     # rubbed toe
    E((0.38, -0.19, 0.045), (0.15, 0.058, 0.05))                      # right shoe
    for (a, b) in ((0.60, 0.19), (0.33, -0.19)):
        E((a, b, 0.095), (0.035, 0.05, 0.02))                         # buckles / rosettes
    # torso (doublet with skirt), very slightly leaning forward
    rings = [(0.70, -0.17, 0.24, 0.29), (0.80, -0.15, 0.23, 0.29), (0.92, -0.16, 0.19, 0.25), (1.06, -0.17, 0.18, 0.24),
             (1.22, -0.18, 0.19, 0.26), (1.36, -0.19, 0.19, 0.29), (1.46, -0.20, 0.17, 0.29), (1.53, -0.20, 0.09, 0.16)]
    _sm_loft(B, BRZ, [[X((cx + rx * math.cos(2 * math.pi * j / 20), ry * math.sin(2 * math.pi * j / 20), z)) for j in range(20)]
                      for (z, cx, rx, ry) in rings], closed=True, caps=True)
    for z in (1.02, 1.12, 1.22, 1.32):                                # doublet buttons
        E((0.0, 0.0, z), (0.012, 0.014, 0.014), seg=8, rings=5)
    # cloak thrown back over the shoulders: open shell around the back and sides, falling over the chair to the seat
    crs = [(1.56, -0.22, 0.20, 0.33, 1.05), (1.44, -0.25, 0.27, 0.40, 1.20), (1.22, -0.29, 0.33, 0.46, 1.30), (0.97, -0.33, 0.38, 0.50, 1.36),
           (0.74, -0.37, 0.42, 0.53, 1.40), (0.50, -0.42, 0.42, 0.55, 1.42), (0.25, -0.47, 0.40, 0.56, 1.42), (0.02, -0.50, 0.38, 0.57, 1.42)]
    shell = []
    for (z, cx, rx, ry, span) in crs:
        row = []
        for j in range(29):
            ang = math.pi - span * math.pi * 0.5 * (2 * j / 28 - 1)
            fold = 1.0 + 0.06 * math.sin(j * 1.9 + z * 2.0) * min(1.0, 1.6 - z)
            row.append(X((cx + rx * fold * math.cos(ang), ry * fold * math.sin(ang), z)))
        shell.append(row)
    _sm_loft(B, BRZ, shell, closed=False, caps=False, thick=(X, 0.03))
    lap = []
    for i in range(7):
        xx = -0.12 + 0.52 * i / 6
        row = []
        for j in range(13):
            u = j / 12                                                  # 0 = inner edge on the left thigh, 1 = hem outside the right leg
            ang = math.pi * 0.15 + math.pi * 0.95 * u
            zt_ = 0.83 + 0.02 * math.sin(i * 1.3)
            yy = 0.04 - 0.34 * math.sin(ang * 0.5) ** 1.2 - 0.06 * u
            zz = zt_ + 0.14 * math.cos(ang) - 1.0 * max(0.0, u - 0.5) - 0.04 * u * (i / 6)
            row.append(X((xx + 0.03 * math.sin(j * 1.7), yy, zz)))
        lap.append(row)
    _sm_loft(B, BRZ, lap, closed=False, caps=False, thick=(X, 0.025))
    E((-0.22, 0.0, 1.47), (0.21, 0.36, 0.10))                         # shoulders under the cloak
    # broad falling collar and neck
    E((-0.15, 0.0, 1.53), (0.16, 0.19, 0.035))
    Lb((-0.19, 0.0, 1.52), (-0.16, 0.0, 1.64), 0.062, 0.058)
    # head: inclined slightly forward, long hair to the collar
    E((-0.12, 0.0, 1.76), (0.115, 0.098, 0.135), seg=20, rings=14)
    E((-0.19, 0.0, 1.72), (0.12, 0.135, 0.17), seg=20, rings=14)      # hair mass falling to the collar
    E((-0.15, 0.0, 1.83), (0.12, 0.112, 0.085), seg=16, rings=10)      # crown
    E((-0.02, 0.0, 1.75), (0.025, 0.02, 0.035), seg=10, rings=6)       # nose
    E((-0.07, 0.0, 1.67), (0.05, 0.065, 0.04), seg=10, rings=6)       # chin / small beard
    # arms: left hand holds the open book on the left knee, right forearm rests on the chair arm
    shL, shR = (-0.20, 0.27, 1.40), (-0.20, -0.27, 1.40)
    elL, elR = (-0.04, 0.33, 1.06), (-0.12, -0.38, 1.03)
    hdL, hdR = (0.27, 0.16, 0.92), (0.24, -0.38, 0.97)
    Lb(shL, elL, 0.105, 0.088); Lb(elL, hdL, 0.085, 0.06)
    Lb(shR, elR, 0.105, 0.088); Lb(elR, hdR, 0.085, 0.06)
    for el, hd in ((elL, hdL), (elR, hdR)):
        el, hd = Q(*el), Q(*hd)
        Lb(el + (hd - el) * 0.70, el + (hd - el) * 0.84, 0.095, 0.095)   # turned-back cuffs
        E(hd + (hd - el).normalized() * 0.07, (0.09, 0.055, 0.035))       # hands
    # the open book on the knee (two leaves in a shallow V)
    bc = Q(0.32, 0.06, 0.90)
    for sg in (-1, 1):
        q = [(0.0, 0.0), (0.0, sg * 0.17), (0.24, sg * 0.17), (0.24, 0.0)]
        pts0 = [X((bc.x - 0.12 + u, bc.y + v, bc.z + abs(v) * 0.25)) for u, v in q]
        pts1 = [(p[0], p[1], p[2] + 0.025) for p in pts0]
        B.hexa(BRZ, pts0 + pts1)


def _sm_loft(B, m, rows, closed=True, caps=True, thick=None):
    """Smooth-shaded surface through rows of points with SHARED vertices (so smooth shading works)."""
    bm, _ = B._get(m)
    V = [[bm.verts.new(p) for p in row] for row in rows]
    n = len(rows[0]); jn = n if closed else n - 1
    def face(vs):
        try:
            f = bm.faces.new(vs); f.smooth = True
        except ValueError: pass
    for i in range(len(V) - 1):
        for j in range(jn):
            jj = (j + 1) % n
            face([V[i][j], V[i][jj], V[i + 1][jj], V[i + 1][j]])
    if caps:
        for row, rev in ((V[0], True), (V[-1], False)):
            c = sum((Vector(v.co) for v in row), Vector()) / len(row); cv = bm.verts.new(c)
            for j in range(n):
                jj = (j + 1) % n
                face([row[jj], row[j], cv] if rev else [row[j], row[jj], cv])
    if thick:   # second (inner) layer offset towards the row centroid, rims joined -> a closed shell
        _, t = thick
        V2 = []
        for row in V:
            c = sum((Vector(v.co) for v in row), Vector()) / len(row)
            V2.append([bm.verts.new(Vector(v.co) + (c - Vector(v.co)).normalized() * t) for v in row])
        for i in range(len(V2) - 1):
            for j in range(jn):
                face([V2[i][j + 1], V2[i][j], V2[i + 1][j], V2[i + 1][j + 1]])
        for j in range(jn):
            face([V[0][j], V2[0][j], V2[0][j + 1], V[0][j + 1]]); face([V[-1][j + 1], V2[-1][j + 1], V2[-1][j], V[-1][j]])
        for i in range(len(V) - 1):
            face([V[i][0], V[i + 1][0], V2[i + 1][0], V2[i][0]]); face([V[i][-1], V2[i][-1], V2[i + 1][-1], V[i + 1][-1]])


def _sm_ell(B, m, X, c, r, seg=16, rings=10):
    rows = []
    for i in range(1, rings):
        th = math.pi * i / rings
        rows.append([X(c + Vector((r[0] * math.sin(th) * math.cos(2 * math.pi * j / seg), r[1] * math.sin(th) * math.sin(2 * math.pi * j / seg),
                                   r[2] * math.cos(th)))) for j in range(seg)])
    rows.reverse()
    _sm_loft(B, m, rows, closed=True, caps=True)


def _sm_limb(B, m, X, p1, p2, r1, r2, seg=14, n=5):
    d = p2 - p1; L = d.length; x = d / L; y = x.orthogonal().normalized(); z = x.cross(y)
    rows = []
    for i in range(n + 1):
        t = i / n; r = r1 + (r2 - r1) * t; c = p1 + d * t
        rows.append([X(c + (y * math.cos(2 * math.pi * j / seg) + z * math.sin(2 * math.pi * j / seg)) * r) for j in range(seg)])
    _sm_loft(B, m, rows, closed=True, caps=True)
    _sm_ell(B, m, X, p1, (r1, r1, r1), seg=seg, rings=8)
    _sm_ell(B, m, X, p2, (r2, r2, r2), seg=seg, rings=8)


# ====================================================================== main
He_ = 12.83


def build(B, r, P, He, Ht):
    global He_
    He_ = He
    rnd = random.Random(31816)
    P = [tuple(p) for p in sc_site.simplify(r["p"], tol=0.6)]
    # long axis from the longest edge
    n = len(P); best = None
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        if best is None or L > best[0]: best = (L, (b[0] - a[0]) / L, (b[1] - a[1]) / L)
    _, ux, uy = best
    if uy < 0: ux, uy = -ux, -uy
    vx, vy = -uy, ux
    ss = [p[0] * ux + p[1] * uy for p in P]; ts = [p[0] * vx + p[1] * vy for p in P]
    s0, s1, t0, t1 = min(ss), max(ss), min(ts), max(ts)
    # trim tiny GIS jogs: use 15th/85th-ish extremes by taking the dominant side lines
    def W(s, t, z): return (s * ux + t * vx, s * uy + t * vy, z)
    Ls, Lt = s1 - s0, t1 - t0
    sides = {"S": (Frame(*W(s0, t0, 0)[:2], ux, uy), Ls), "E": (Frame(*W(s1, t0, 0)[:2], vx, vy), Lt),
             "N": (Frame(*W(s1, t1, 0)[:2], -ux, -uy), Ls), "W": (Frame(*W(s0, t1, 0)[:2], -vx, -vy), Lt)}
    # which long side faces true west (towards the Old Yard and Johnston Gate)
    tw = (-0.964, -0.267)
    west_key = "N" if (vx * tw[0] + vy * tw[1]) > 0 else "S"
    for key, (F, L) in sides.items():
        if key in ("S", "N"): _long_facade(B, F, L, rnd, key == west_key)
        else: _end_facade(B, F, L, rnd)
    # close the top of the walls under the roof
    B.poly(GR, [W(s0, t0, He - 0.2), W(s1, t0, He - 0.2), W(s1, t1, He - 0.2), W(s0, t1, He - 0.2)])
    zr, h, tm, rise = _roof(B, W, s0, s1, t0, t1, He)
    # four granite chimneys on the slopes, rising to the GIS top height
    zc = max(Ht, zr + 1.0)
    for sf in (0.27, 0.73):
        for tf in (-1, 1):
            s = s0 + Ls * sf; t = tm + tf * 2.6
            _chimney(B, W, s, t, He + 0.5, zc, (ux, uy))
    # John Harvard statue: in front of the west facade, on axis, facing west
    sm = (s0 + s1) / 2
    if west_key == "N":
        base = W(sm, t1 + 8.0, 0)[:2]; f = (vx, vy)
    else:
        base = W(sm, t0 - 8.0, 0)[:2]; f = (-vx, -vy)
    global STATUE
    STATUE = (base, f)
    _statue(B, base, f)
