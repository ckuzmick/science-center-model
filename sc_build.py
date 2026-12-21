"""Harvard Science Center (Sert, Jackson & Associates, 1972-73; LWA additions) — Blender model.
Run:  blender -b -P sc_build.py -- [preview|final] [cam,cam,...]
Geometry sources: Cambridge GIS footprint, USGS 3DEP LiDAR (2021) roof heights, Esri aerial, photographs.
Local frame: +X building east, +Y building north (building north is 15.5 deg west of true north). Metres.
"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
EXPOSURE = 0.75
import importlib, sc_lib; importlib.reload(sc_lib)
from sc_lib import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "preview"
CAMS = argv[1].split(",") if len(argv) > 1 and argv[1] not in ("all", "") else None
LIGHT = argv[2] if len(argv) > 2 else "day"          # day | golden
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(1973)
B = Builder()

# ------------------------------------------------------------------ levels (LiDAR: 3.89 m storeys, 5.3 m ground floor)
F = [0.0, 5.30, 9.19, 13.08, 16.97, 20.86, 24.75, 28.64, 32.53, 36.62]   # F[n] = top of level n / floor of level n+1
H = 3.89
SW_, SE_ = -23.5, -6.0            # stem west / east faces
BAR_S, BAR_N = 7.5, 25.6          # north bar south / north faces
STEP = [-47.2, -47.2, -47.2, -36.3, -27.3, -18.3, -9.3, -0.8, -0.8]   # south face of level n+1 (index n)
TOP_N = 16.3

# ------------------------------------------------------------------ materials
TAN = (0.42, 0.365, 0.265)
M = {
    "tan":     mat_pbr("Precast_Tan", "gravel_concrete", 2.12, TAN, sat=0.9, joint_u=1.825, streak=0.38, ao=0.55, ao_dist=0.45, nstrength=0.8),
    "tan2":    mat_pbr("Concrete_Tan_Plain", "gravel_concrete", 2.12, tuple(c * 0.93 for c in TAN), sat=0.7, streak=0.45, ao=0.6, ao_dist=0.45, nstrength=0.8),
    "brown":   mat_pbr("Precast_Aggregate_Brown", "gravel_concrete_02", 1.6, (0.092, 0.072, 0.064), sat=0.75, joint_u=1.22, joint_w=0.018, streak=0.35, stains=0.3, stain_size=11.0, stain_color=(0.15, 0.14, 0.13), mottle=0.22, ao=0.5, ao_dist=0.5, nstrength=1.4),
    "brownG":  mat_pbr("Precast_Aggregate_Grid", "gravel_concrete_02", 1.6, (0.098, 0.077, 0.069), sat=0.75, joint_u=1.52, joint_v=1.52, joint_w=0.018, streak=0.4, stains=0.35, stain_size=11.0, stain_color=(0.16, 0.15, 0.14), mottle=0.25, ao=0.6, ao_dist=0.6, nstrength=1.4),
    "brownR":  mat_pbr("Precast_Aggregate_Ribbed", "gravel_concrete_02", 1.6, (0.084, 0.065, 0.058), sat=0.75, joint_u=1.22, rib=0.102, streak=0.3, ao=0.5, ao_dist=0.5, nstrength=1.4),
    "white":   mat_pbr("Fin_White_Precast", "concrete_floor_worn_001", 3.0, (0.66, 0.65, 0.61), sat=0.25, streak=0.25, ao=0.5, ao_dist=0.3, nstrength=0.5, rough_min=0.45),
    "alu":     mat_paint("Mullion_Aluminium", (0.72, 0.73, 0.73), rough=0.35, metallic=0.6, dirt=0.05),
    "glass":   mat_glass("Glazing"),
    "sglass":  mat_glass("Skylight_Glazing", tint=(0.55, 0.75, 0.72), dark=0.8),
    "channel": mat_channel_glass("Channel_Glass"),
    "steel":   mat_pbr("Truss_Weathering_Steel", "rust_coarse_01", 2.2, (0.060, 0.036, 0.026), sat=0.8, streak=0.3, mottle=0.25, nstrength=1.0, rough_min=0.55),
    "hanger":  mat_pbr("Truss_Hangers", "rust_coarse_01", 2.2, (0.055, 0.034, 0.026), sat=0.8, rough_min=0.55),
    "pavers":  mat_pbr("Terrace_Pavers", "gravel_concrete", 1.3, (0.27, 0.245, 0.20), sat=0.6, pavers=(0.61, 0.61, 0.22, 0.012), stains=0.55, stain_size=9.0, ao=0.6, ao_dist=0.6, mottle=0.2),
    "plaza":   mat_pbr("Plaza_Paving", "concrete_pavement", 1.8, (0.27, 0.265, 0.255), sat=0.2, stains=0.3, stain_size=30.0, mottle=0.15, ao=0.5, ao_dist=0.8),
    "roof":    mat_pbr("Roof_Membrane_White", "concrete_floor_worn_001", 3.0, (0.52, 0.53, 0.53), sat=0.15, stains=0.5, stain_size=17.0, stain_color=(0.085, 0.085, 0.08), seams=0.45, patches=0.10, ao=0.85, ao_dist=1.4, mottle=0.14, nstrength=0.6, rough_min=0.5),
    "roofd":   mat_pbr("Roof_Dark_Ballast", "bitumen", 20.0, (0.085, 0.08, 0.075), sat=0.5, stains=0.4, stain_size=12.0, ao=0.6, mottle=0.2),
    "roofr":   mat_pbr("Roof_Red_Deck", "concrete_floor_worn_001", 3.0, (0.30, 0.125, 0.085), sat=0.3, stains=0.6, stain_size=8.0, seams=0.3, ao=0.8, ao_dist=1.0, mottle=0.2),
    "dome":    mat_paint("Dome_Metal", (0.62, 0.63, 0.62), rough=0.38, metallic=0.85, dirt=0.25),
    "stack":   mat_pbr("Stack_White_Ribbed", "concrete_floor_worn_001", 3.0, (0.66, 0.66, 0.64), sat=0.15, rib=0.15, streak=0.5, ao=0.4, nstrength=0.3, rough_min=0.4),
    "unit":    mat_pbr("Rooftop_Unit_Painted", "concrete_floor_worn_001", 3.0, (0.52, 0.53, 0.52), sat=0.15, streak=0.45, ao=0.6, ao_dist=0.4, nstrength=0.3, rough_min=0.35, metallic=0.2),
    "duct":    mat_paint("Duct_Galvanised", (0.46, 0.47, 0.48), rough=0.38, metallic=0.85, dirt=0.3),
    "umb":     mat_flat("Umbrella_Blue", (0.03, 0.09, 0.22), 0.7),
    "inter":   mat_flat("Interior_Dark", (0.035, 0.033, 0.03)),
    "core":    mat_flat("Interior_Core_Wall", (0.42, 0.40, 0.36), 0.9),
    "floor":   mat_flat("Interior_Floor", (0.16, 0.13, 0.11), 0.5),
    "partition": mat_flat("Interior_Partition", (0.55, 0.54, 0.50), 0.9),
    "furn":    mat_flat("Interior_Furniture", (0.20, 0.15, 0.10), 0.6),
    "lamp":    mat_flat("Luminaire_Cool", (1.0, 0.97, 0.90), 0.5, emission=3.5),
    "lampw":   mat_flat("Luminaire_Warm", (1.0, 0.78, 0.50), 0.5, emission=3.0),
    "ceil":    mat_flat("Interior_Ceiling", (0.62, 0.61, 0.57), 0.9),
    "lawn":    mat_pbr("Lawn", "leafy_grass", 2.4, (0.075, 0.115, 0.035), sat=0.9, mottle=0.3, nstrength=1.5, stains=0.25, stain_size=22.0, stain_color=(0.10, 0.09, 0.04)),
    "asphalt": mat_pbr("Asphalt", "aerial_asphalt_01", 12.0, (0.075, 0.075, 0.08), sat=0.5, mottle=0.2, stains=0.3, stain_size=25.0),
    "blind":   mat_flat("Blinds", (0.40, 0.39, 0.35), 0.8),
    "red":     mat_flat("Interior_Red", (0.55, 0.05, 0.04), 0.5),
    "spandrel": mat_flat("Spandrel_Glass_Pale", (0.50, 0.58, 0.60), 0.25),
    "louver":  mat_paint("Louver_Dark", (0.10, 0.10, 0.10), rough=0.5, metallic=0.5),
    "grass":   mat_flat("Sedum", (0.10, 0.16, 0.05), 1.0),
    "ground":  mat_membrane("Ground_Far", (0.13, 0.15, 0.10)),
}
PROUD = 0.18

# ------------------------------------------------------------------ facade generators
def band(Fr, s0, s1, z, lip=True, top=None, m="tan", ext=PROUD - 0.005):
    """Horizontal precast spandrel centred on a floor line z: covers z-0.38 .. z+0.92 (or up to `top`)."""
    zt = z + 0.92 if top is None else top
    B.fbox(m, Fr, s0 - ext, s1 + ext, -0.30, PROUD, z - 0.08, zt)
    if lip: B.fbox(m, Fr, s0 - ext + 0.05, s1 + ext - 0.05, -0.30, PROUD - 0.07, z - 0.40, z - 0.08)

def parapet(Fr, s0, s1, zroof, h=0.92, m="tan"):
    B.fbox(m, Fr, s0 - PROUD + 0.005, s1 + PROUD - 0.005, -0.30, PROUD, zroof - 0.45, zroof + h)
    B.fbox("tan2", Fr, s0 - PROUD - 0.024, s1 + PROUD + 0.024, -0.34, PROUD + 0.03, zroof + h, zroof + h + 0.07)

def window(Fr, a, b, z0, z1, d=-0.14, lights=None, blind=True, mull="white"):
    """Glazed opening with frame + mullions; random blinds behind."""
    w = b - a
    B.poly("glass", [Fr.p(a, d, z0), Fr.p(b, d, z0), Fr.p(b, d, z1), Fr.p(a, d, z1)])
    fr = 0.055
    B.fbox(mull, Fr, a, b, d - 0.03, d + 0.05, z0, z0 + fr); B.fbox(mull, Fr, a, b, d - 0.03, d + 0.05, z1 - fr, z1)
    n = lights or max(1, round(w / 0.9))
    for i in range(n + 1):
        s = a + (w - fr) * i / n
        B.fbox(mull, Fr, s, s + fr, d - 0.03, d + 0.05, z0, z1)
    if blind and random.random() < 0.55:
        drop = random.choice([0.25, 0.4, 0.6, 1.0]) * (z1 - z0)
        B.poly("blind", [Fr.p(a, d - 0.12, z1 - drop), Fr.p(b, d - 0.12, z1 - drop), Fr.p(b, d - 0.12, z1), Fr.p(a, d - 0.12, z1)])

def fac_precast(Fr, s0, s1, z0, h=H, bay=3.65, dens=0.75, panel="brownR", posts=True, lip=True, wide=0.25):
    """Tan spandrel + recessed dark ribbed aggregate panels + syncopated white-framed windows."""
    band(Fr, s0, s1, z0, lip=lip)
    za, zb = z0 + 0.92, z0 + h - 0.40
    L = s1 - s0; n = max(1, round(L / bay)); step = L / n
    for i in range(n):
        a, b = s0 + i * step, s0 + (i + 1) * step
        if posts: B.fbox("tan", Fr, a - 0.15, a + 0.15, -0.30, PROUD - 0.02, za, zb)
        a2, b2 = a + (0.15 if posts else 0), b - (0.15 if posts else 0)
        wins = []
        r = random.random()
        if r < dens:
            ww = random.choice([0.95, 1.9, 1.9]) if random.random() > wide else min(b2 - a2 - 0.5, 2.85)
            pos = random.choice([0.0, 0.5, 1.0])
            ws = a2 + 0.25 + (b2 - a2 - 0.5 - ww) * pos
            wins.append((ws, ws + ww))
        cur = a2
        for (wa, wb) in wins:
            if wa > cur + 0.01: B.fbox(panel, Fr, cur, wa, -0.30, 0.0, za, zb)
            window(Fr, wa, wb, za, zb)
            B.fbox("tan2", Fr, wa, wb, -0.30, -0.02, za - 0.02, za + 0.04)
            cur = wb
        if b2 > cur + 0.01: B.fbox(panel, Fr, cur, b2, -0.30, 0.0, za, zb)
    if posts: B.fbox("tan", Fr, s1 - 0.15, s1 + 0.15, -0.30, PROUD - 0.02, za, zb)
    B.fbox("tan", Fr, s0 - 0.288, s0, -0.30, -0.012, za, zb); B.fbox("tan", Fr, s1, s1 + 0.288, -0.30, -0.012, za, zb)

def fac_fins(Fr, s0, s1, z0, h=H, bay=1.75, pier0=1.3, pier1=1.3, lip=True, shelf=True):
    """Full-height glazing behind white precast fins with grille sun-shelves (Sert brise-soleil)."""
    band(Fr, s0, s1, z0, lip=lip, top=z0 + 0.30)
    za, zb = z0 + 0.30, z0 + h - 0.40
    if pier0: B.fbox("brownR", Fr, s0, s0 + pier0, -0.30, 0.0, za, zb)
    if pier1: B.fbox("brownR", Fr, s1 - pier1, s1, -0.30, 0.0, za, zb)
    a0, a1 = s0 + pier0, s1 - pier1
    B.fbox("brownR", Fr, s0 - 0.294, s0, -0.30, -0.006, za, zb); B.fbox("brownR", Fr, s1, s1 + 0.294, -0.30, -0.006, za, zb)
    n = max(1, round((a1 - a0) / bay)); step = (a1 - a0) / n
    gd = -0.22; zs = zb - 0.72
    B.poly("glass", [Fr.p(a0, gd, za), Fr.p(a1, gd, za), Fr.p(a1, gd, zb), Fr.p(a0, gd, zb)])
    B.fbox("spandrel", Fr, a0, a1, gd - 0.10, gd - 0.03, za, za + 0.62)
    B.fbox("alu", Fr, a0, a1, gd - 0.03, gd + 0.05, za + 0.62, za + 0.68)
    B.fbox("alu", Fr, a0, a1, gd - 0.03, gd + 0.05, zs - 0.03, zs + 0.03)
    B.fbox("alu", Fr, a0, a1, gd - 0.03, gd + 0.05, za, za + 0.05); B.fbox("alu", Fr, a0, a1, gd - 0.03, gd + 0.05, zb - 0.05, zb)
    B.fbox("red", Fr, a0, a1, gd - 0.9, gd - 0.8, za + 1.0, za + 1.12)          # the red handrail seen through the glass
    for i in range(n + 1):
        s = a0 + i * step
        B.fbox("white", Fr, s - 0.075, s + 0.075, gd, 0.42, za - 0.25, zb + 0.30)   # fin
        if i < n:
            B.fbox("alu", Fr, s + step / 2 - 0.025, s + step / 2 + 0.025, gd - 0.03, gd + 0.04, za, zs)
            if shelf:
                for k in range(4):                                                # slatted shelf
                    d0 = 0.04 + k * 0.10
                    B.fbox("white", Fr, s + 0.075, s + step - 0.075, d0, d0 + 0.055, zs - 0.02, zs + 0.06)
                B.fbox("white", Fr, s + 0.075, s + step - 0.075, 0.44, 0.48, zs - 0.05, zs + 0.09)
            if random.random() < 0.5:
                drop = random.choice([0.2, 0.3, 0.45]) * (zb - za)
                B.poly("blind", [Fr.p(s + 0.1, gd - 0.15, zb - drop), Fr.p(s + step - 0.1, gd - 0.15, zb - drop), Fr.p(s + step - 0.1, gd - 0.15, zb), Fr.p(s + 0.1, gd - 0.15, zb)])

def fac_curtain(Fr, s0, s1, z0, h=H, mod=1.22, spandrels=True, lip=False, bandm="tan"):
    """Aluminium curtain wall with tan precast spandrel panels in a syncopated pattern."""
    gd = -0.12
    B.fbox(bandm, Fr, s0, s1, -0.30, 0.02, z0 - 0.30, z0 + 0.12)
    za, zb = z0 + 0.12, z0 + h - 0.30
    B.poly("glass", [Fr.p(s0, gd, za), Fr.p(s1, gd, za), Fr.p(s1, gd, zb), Fr.p(s0, gd, zb)])
    n = max(1, round((s1 - s0) / mod)); step = (s1 - s0) / n
    for zz in (za, za + 0.85, zb - 0.75, zb - 0.06):
        B.fbox("alu", Fr, s0, s1, gd - 0.03, gd + 0.07, zz, zz + 0.06)
    i = 0
    while i < n:
        s = s0 + i * step
        B.fbox("alu", Fr, s - 0.03, s + 0.03, gd - 0.03, gd + 0.09, za, zb)
        r = random.random()
        if spandrels and r < 0.33:
            k = min(random.choice([1, 2]), n - i)
            B.fbox("tan", Fr, s + 0.03, s + k * step - 0.03, gd - 0.02, 0.05, za, za + 0.85)
        elif r < 0.55:
            B.poly("red" if random.random() < 0.5 else "blind", [Fr.p(s + 0.05, gd - 0.2, za + 0.9), Fr.p(s + step - 0.05, gd - 0.2, za + 0.9), Fr.p(s + step - 0.05, gd - 0.2, zb - 0.8 * random.random()), Fr.p(s + 0.05, gd - 0.2, zb - 0.8 * random.random())])
        i += 1
    B.fbox("alu", Fr, s1 - 0.03, s1 + 0.03, gd - 0.03, gd + 0.09, za, zb)
    B.fbox("alu", Fr, s0 - 0.28, s0, -0.30, -0.02, za, zb); B.fbox("alu", Fr, s1, s1 + 0.28, -0.30, -0.02, za, zb)

def fac_channel(Fr, s0, s1, z0, h=H, dens=0.55, trim=True):
    """Cast channel-glass rainscreen with tall slot windows (LWA additions)."""
    za, zb = z0, z0 + h
    L = s1 - s0; n = max(1, round(L / 2.1)); step = L / n
    cur = s0
    for i in range(n):
        a = s0 + i * step
        if random.random() < dens:
            wa = a + random.uniform(0.3, step - 1.0); wb = wa + 0.62
            if wa > cur: B.fbox("channel", Fr, cur, wa, -0.25, 0.0, za, zb)
            B.fbox("channel", Fr, wa, wb, -0.25, 0.0, za, za + 0.75); B.fbox("channel", Fr, wa, wb, -0.25, 0.0, zb - 0.45, zb)
            window(Fr, wa, wb, za + 0.75, zb - 0.45, d=-0.10, lights=1, mull="alu")
            B.fbox("alu", Fr, wa, wb, -0.13, -0.07, za + 1.75, za + 1.80)
            cur = wb
    if s1 > cur: B.fbox("channel", Fr, cur, s1, -0.25, 0.0, za, zb)
    B.fbox("channel", Fr, s0 - 0.242, s0, -0.25, -0.008, za, zb); B.fbox("channel", Fr, s1, s1 + 0.242, -0.25, -0.008, za, zb)
    if trim: B.fbox("alu", Fr, s0, s1, -0.02, 0.03, za - 0.04, za + 0.04)

def fac_blank(Fr, s0, s1, z0, z1, m="brown", d=0.0):
    B.fbox(m, Fr, s0, s1, -0.30, d, z0, z1)

def fac_ground(Fr, s0, s1, z0=0.0, z1=F[1], setback=2.6, bay=7.3, door=None):
    """Recessed glazed ground floor behind tan columns, deep tan beam above."""
    zb = z1 - 0.95
    B.fbox("tan", Fr, s0 - PROUD, s1 + PROUD, -0.30, PROUD, zb, z1 - 0.08)
    B.fbox("tan2", Fr, s0, s1, -setback - 0.2, -0.30, zb + 0.5, zb + 0.56)          # soffit
    gd = -setback
    B.poly("glass", [Fr.p(s0, gd, z0 + 0.1), Fr.p(s1, gd, z0 + 0.1), Fr.p(s1, gd, zb), Fr.p(s0, gd, zb)])
    n = max(1, round((s1 - s0) / bay)); step = (s1 - s0) / n
    for i in range(n + 1):
        s = s0 + i * step
        B.fbox("tan", Fr, s - 0.3, s + 0.3, -0.65, -0.05, z0, zb)
    m = max(1, round((s1 - s0) / 1.83)); st = (s1 - s0) / m
    for i in range(m + 1):
        B.fbox("louver", Fr, s0 + i * st - 0.03, s0 + i * st + 0.03, gd - 0.04, gd + 0.08, z0, zb)
    for zz in (z0 + 0.1, z0 + 2.5, zb - 0.06):
        B.fbox("louver", Fr, s0, s1, gd - 0.04, gd + 0.08, zz, zz + 0.07)
    B.fbox("red", Fr, s0, s1, gd - 1.2, gd - 1.1, z0 + 1.0, z0 + 1.12)

def interior(x0, x1, y0, y1, zs, inset=4.0):
    """Floor plates, dark core, room partitions and ceiling luminaires so glazing reads with real depth."""
    rnd = random.Random(int(abs(x0 * 13 + y0 * 7 + zs[0] * 3)) + 5)
    deep = x1 - x0 > 2 * inset + 1 and y1 - y0 > 2 * inset + 1
    for i in range(len(zs) - 1):
        z, zc = zs[i], zs[i + 1] - 0.75
        B.box("ceil", x0 + 0.35, x1 - 0.35, y0 + 0.35, y1 - 0.35, zc, zs[i + 1] - 0.45)
        B.box("floor", x0 + 0.35, x1 - 0.35, y0 + 0.35, y1 - 0.35, z - 0.05, z + 0.12)
        if not deep: continue
        # rooms along the four perimeter bands
        for (a0, a1, fixed0, fixed1, along_x) in ((x0, x1, y0, y0 + inset, True), (x0, x1, y1 - inset, y1, True),
                                                  (y0 + inset, y1 - inset, x0, x0 + inset, False), (y0 + inset, y1 - inset, x1 - inset, x1, False)):
            n = max(1, round((a1 - a0) / 3.65)); st = (a1 - a0) / n
            for k in range(n):
                a = a0 + k * st
                if k and rnd.random() < 0.7:
                    if along_x: B.box("partition", a - 0.06, a + 0.06, fixed0 + 0.5, fixed1, z + 0.12, zc)
                    else: B.box("partition", fixed0 + 0.5, fixed1, a - 0.06, a + 0.06, z + 0.12, zc)
                if rnd.random() < 0.55:                                   # this room has its lights on
                    lm = "lampw" if rnd.random() < 0.25 else "lamp"
                    for t in (0.3, 0.7):
                        c = a + st * t; m0, m1 = fixed0 + 1.0, fixed1 - 0.6
                        if along_x: B.box(lm, c - 0.08, c + 0.08, m0, m1, zc - 0.04, zc - 0.005)
                        else: B.box(lm, m0, m1, c - 0.08, c + 0.08, zc - 0.04, zc - 0.005)
                if rnd.random() < 0.5:                                    # desks / benches / shelving silhouettes
                    c = a + st * 0.5; f = fixed0 + 1.2 if (fixed0 in (y0, x0)) else fixed1 - 1.9
                    hh = rnd.choice([0.75, 0.9, 1.9])
                    if along_x: B.box("furn", c - st * 0.35, c + st * 0.35, f, f + 0.7, z + 0.12, z + 0.12 + hh)
                    else: B.box("furn", f, f + 0.7, c - st * 0.35, c + st * 0.35, z + 0.12, z + 0.12 + hh)
    if deep:
        B.box("core", x0 + inset, x1 - inset, y0 + inset, y1 - inset, zs[0], zs[-1])
    else:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if x1 - x0 < y1 - y0: B.box("core", cx - 0.3, cx + 0.3, y0 + 1.5, y1 - 1.5, zs[0], zs[-1])
        else: B.box("core", x0 + 1.5, x1 - 1.5, cy - 0.3, cy + 0.3, zs[0], zs[-1])

def roof(x0, x1, y0, y1, z, m="roof", par=0.0, sides="NESW", pm="tan"):
    B.box(m, x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, z - 0.3, z)
    if par:
        fr = rect_frames(x0, x1, y0, y1)
        for k in sides:
            Fr, L = fr[k]; parapet(Fr, 0, L, z, par, pm)

# ====================================================================================== STEM (terraced wing)
def stem():
    Fw = Frame(SW_, BAR_S, 0, -1)      # west face, walking south (outward = west)
    Fe = Frame(SE_, -47.2, 0, 1)       # east face, walking north
    for n in range(1, 9):              # level n+1 occupies F[n]..F[n+1]
        z0 = F[n]; ys = STEP[n]
        yn = BAR_S if n < 7 else TOP_N
        Lw = yn - ys
        fins_n = 2 if n >= 7 else 0
        # south (terrace-front) face: fin glazing
        Fs = Frame(SW_, ys, 1, 0)
        fac_fins(Fs, 0, SE_ - SW_, z0, pier0=1.25, pier1=1.25)
        # west + east faces
        Fw_n = Frame(SW_, yn, 0, -1)
        if n >= 7:
            fac_fins(Fw_n, Lw - 12.3, Lw, z0, pier0=0, pier1=1.25)
            fac_precast(Fw_n, 0, Lw - 12.3, z0, dens=0.7)
            fac_fins(Fe, STEP[n] + 47.2, STEP[n] + 47.2 + 12.3, z0, pier0=1.25, pier1=0)
            fac_precast(Fe, STEP[n] + 47.2 + 12.3, yn + 47.2, z0, dens=0.7)
            Fn = Frame(SE_, yn, -1, 0); fac_precast(Fn, 0, SE_ - SW_, z0, dens=0.5)
        else:
            fac_precast(Fw_n, 0, Lw, z0, dens=0.8)
            fac_precast(Fe, ys + 47.2, yn + 47.2, z0, dens=0.9, wide=0.5)
        interior(SW_, SE_, ys, yn, [z0, F[n + 1]], inset=4.5)
    # terrace roofs + parapets
    for n in range(3, 8):
        ys, yn = STEP[n - 1], STEP[n]
        z = F[n] + 0.1
        B.box("pavers", SW_ + 0.3, SE_ - 0.3, ys + 0.3, yn, z - 0.3, z)
        for Fr, L in ((Frame(SW_, ys, 1, 0), SE_ - SW_), (Frame(SW_, yn, 0, -1), yn - ys), (Frame(SE_, ys, 0, 1), yn - ys)):
            parapet(Fr, 0, L, z, 0.95)
        # small stair/vent hoods and planters on the terraces
        B.box("tan2", SE_ - 4.2, SE_ - 1.4, yn - 2.2, yn - 0.2, z, z + 2.3)
        for k in range(3): B.cyl("louver", SW_ + 4 + k * 3.2, ys + 3.0 + (k % 2) * 1.6, 0.55, z, z + 0.5, seg=16)
    # top roof with observatory domes
    zt = F[9]
    B.box("roofr", SW_ + 0.3, SE_ - 0.3, STEP[8] + 0.3, 11.2, zt + 0.5, zt + 0.88)
    B.box("roof", SW_ + 0.3, SE_ - 0.3, 11.2, TOP_N - 0.3, zt - 0.2, zt + 0.1)
    for Fr, L in ((Frame(SW_, STEP[8], 1, 0), SE_ - SW_), (Frame(SW_, TOP_N, 0, -1), TOP_N - STEP[8]), (Frame(SE_, STEP[8], 0, 1), TOP_N - STEP[8]), (Frame(SE_, TOP_N, -1, 0), SE_ - SW_)):
        parapet(Fr, 0, L, zt + 0.1, 1.55)
    dome(-19.0, 5.5, 3.55, zt + 0.88, 41.55)
    dome(-9.5, 5.5, 2.5, zt + 0.88, 41.83)
    B.box("tan2", -16.6, -11.9, 11.6, 15.6, zt, zt + 2.6); B.box("louver", -22.6, -18.2, 12.0, 15.2, zt, zt + 1.9)
    B.cyl("alu", -14.6, 13.2, 0.06, zt + 2.6, 42.5, seg=8)
    for (x, y) in ((-23.0, -0.3), (-6.5, -0.3), (-23.0, 11.0), (-6.5, 11.0)):          # roof-edge guard rail posts
        B.cyl("alu", x, y, 0.03, zt + 1.6, zt + 2.6, seg=6)
    # ground floor: main south entrance under the fin block
    Fs = Frame(SW_, -47.2, 1, 0)
    fac_ground(Fs, 0, SE_ - SW_, setback=3.2, bay=(SE_ - SW_) / 3)
    B.fbox("brown", Fs, 11.6, 16.9, -3.4, -0.5, 0, F[1] - 0.95)                       # dark aggregate pier beside the doors
    B.fbox("louver", Fs, 2.0, 10.0, -3.25, -3.1, 2.55, 3.1)                           # entrance sign band
    Fw1 = Frame(SW_, -38.2, 0, -1); fac_ground(Fw1, 0, 9.0, setback=1.0, bay=4.5)
    interior(SW_, SE_, -47.2, BAR_S, [0, F[1]], inset=5.5)

def dome(cx, cy, r, zbase, ztop):
    zc = ztop - r
    B.cyl("tan2", cx, cy, r + 0.25, zbase, zbase + 0.5, seg=48)
    if zc > zbase + 0.5: B.cyl("dome", cx, cy, r, zbase + 0.5, zc, seg=48, cap=False)
    bm, uvl = B._get("dome")
    seg, rings = 48, 14
    for j in range(rings):
        a0, a1 = (math.pi / 2) * j / rings, (math.pi / 2) * (j + 1) / rings
        for i in range(seg):
            t0, t1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
            def P(t, a): return (cx + r * math.cos(a) * math.cos(t), cy + r * math.cos(a) * math.sin(t), zc + r * math.sin(a))
            if j == rings - 1: B.poly("dome", [P(t0, a0), P(t1, a0), P(t0, a1)])
            else: B.poly("dome", [P(t0, a0), P(t1, a0), P(t1, a1), P(t0, a1)])
    for i in range(0, seg, 4):                                                      # standing ribs
        t = 2 * math.pi * i / seg
        for j in range(rings - 1):
            a0, a1 = (math.pi / 2) * j / rings, (math.pi / 2) * (j + 1) / rings
            p0 = (cx + (r + .02) * math.cos(a0) * math.cos(t), cy + (r + .02) * math.cos(a0) * math.sin(t), zc + (r + .02) * math.sin(a0))
            p1 = (cx + (r + .02) * math.cos(a1) * math.cos(t), cy + (r + .02) * math.cos(a1) * math.sin(t), zc + (r + .02) * math.sin(a1))
            B.beam("dome", p0, p1, 0.05, 0.05)
    B.box("dome", cx - 0.5, cx + 0.5, cy - r * 0.95, cy, zc + r * 0.55, zc + r * 0.98)   # shutter housing

# ====================================================================================== NORTH BAR
SHAFTS = [(-65.55, 19.6), (-58.25, 19.8), (-51.0, 23.6), (-43.7, 23.5), (-36.3, 23.6), (-28.95, 23.5), (-21.75, 23.6),
          (-14.4, 23.5), (-7.05, 23.4), (0.25, 23.6), (7.6, 19.6), (14.85, 19.4), (22.15, 19.3), (29.5, 19.4), (36.7, 19.6)]

def north_bar():
    X0, X1 = -70.5, 41.2
    # --- north facade with service-shaft towers every 7.3 m
    Fn = Frame(X1, BAR_N, -1, 0)                    # s = X1 - x
    for n in range(0, 6):
        z0 = F[n] if n else 0.0
        h = F[n + 1] - z0
        edges = [X0] + [c + d for c, _ in SHAFTS for d in (-1.15, 1.15)] + [X1]
        for i in range(0, len(edges), 2):
            a, b = edges[i], edges[i + 1]
            if b - a < 0.5: continue
            if n == 0: fac_precast(Fn, X1 - b, X1 - a, z0, h=h, dens=0.2, bay=5.0, lip=False, panel="brown")
            elif n == 5: band(Fn, X1 - b, X1 - a, z0); fac_blank(Fn, X1 - b, X1 - a, z0 + 0.9, F[6] + 0.6, "brown", 0.0)
            else: fac_precast(Fn, X1 - b, X1 - a, z0, dens=0.3, bay=5.0, wide=0.3, panel="brown")
    for c, ht in SHAFTS:
        B.box("tan", c - 1.15, c + 1.15, BAR_N - 0.2, 28.0, 0, ht)
        B.box("tan2", c - 1.2, c + 1.2, BAR_N - 0.2, 28.05, ht, ht + 0.12)
        for z in F[1:6]:
            pass
    # --- south face: three curtain-wall storeys (L3-L5) above the fan roof / courtyard, brown band (L6) on top
    Fs = Frame(X0, BAR_S, 1, 0)                      # s = x - X0
    segs = [(-70.5, -23.5 - 0.0), (SE_, 41.2)]
    for (a, b) in segs:
        for n in (2, 3, 4):
            fac_curtain(Fs, a - X0, b - X0, F[n])
        B.fbox("tan", Fs, a - X0, b - X0, -0.3, 0.35, F[5] - 0.45, F[5] + 0.05)       # beam under the brown band
    # mid sections: roof 24.82, brown ribbed band 20.9 .. 25.4
    for (a, b) in ((-59.0, SW_), (SE_, 5.5)):
        fac_blank(Fs, a - X0, b - X0, F[5] + 0.05, F[6] + 0.65, "brown", 0.30)
        roof(a, b, BAR_S, BAR_N, F[6] + 0.07, "roof")
        B.box("brown", a, b, BAR_N - 0.3, BAR_N, F[6] - 0.5, F[6] + 0.65)
    B.box("brown", SE_ - 0.0, SE_ + 0.3, BAR_S, BAR_N, F[6], F[6] + 0.65)
    # light well east of the tall box
    B.box("roofd", -59.0, -52.5, 11.0, BAR_N - 0.4, F[6] - 0.2, F[6] + 0.12) if False else None
    # behind the stem (L7 roof 28.23, parapet 29.6)
    Fn2 = Frame(SE_, BAR_N, -1, 0)
    band(Fn2, 0, SE_ - SW_, F[6]); fac_blank(Fn2, 0, SE_ - SW_, F[6] + 0.9, F[7] + 1.0, "brown")
    for (xx, t) in ((SW_, (0, -1)), (SE_, (0, 1))):
        Fr = Frame(xx, TOP_N if t[1] < 0 else TOP_N, 0, 1) if xx == SE_ else Frame(xx, BAR_N, 0, -1)
        band(Fr, 0, BAR_N - TOP_N, F[6]); fac_blank(Fr, 0, BAR_N - TOP_N, F[6] + 0.9, F[7] + 1.0, "brown")
    B.box("roof", SW_ + 0.3, SE_ - 0.3, TOP_N, BAR_N - 0.3, F[7] - 0.6, F[7] - 0.41)
    B.box("tan2", -19.5, -16.0, 16.4, 19.0, F[7] - 0.4, 33.5)
    # --- tall open-topped mechanical enclosure (west) : ribbed brown precast walls 20.9 .. 31.6, cantilevered south
    enclosure(-70.5, -59.0, 6.3, BAR_N, 31.6, deck=19.8, beams=True)
    B.box("tan", -70.5, -59.0, 6.1, BAR_S + 0.2, F[5] - 0.55, F[5] + 0.05)
    # --- cooling-tower enclosure (north-east)
    enclosure(5.5, 17.6, 6.3, BAR_N, 31.6, deck=30.4)
    enclosure(29.2, 42.5, 6.3, BAR_N + 1.0, 31.6, deck=31.3)
    B.box("tan", 41.2, 42.55, 6.1, BAR_N + 1.05, F[5] - 0.75, F[5] + 0.05); B.box("tan", 29.2, 42.55, BAR_N, BAR_N + 1.05, F[5] - 0.75, F[5] + 0.05)
    B.box("brown", 17.6, 29.2, 6.3, 6.7, F[5] + 0.05, 25.0); B.box("brown", 17.6, 29.2, BAR_N - 0.4, BAR_N, F[5] + 0.05, 25.0)
    B.box("roofd", 17.6, 29.2, 6.7, BAR_N - 0.4, 19.5, 19.8)
    B.box("tan", 5.5, 41.2, 6.1, BAR_S + 0.2, F[5] - 0.55, F[5] + 0.05)
    for (cx, cy, r, zt, zb) in ((11.7, 12.9, 4.0, 34.4, 30.4), (12.1, 22.2, 2.6, 32.0, 30.4), (35.4, 21.6, 3.9, 34.4, 31.3), (35.4, 12.2, 3.9, 34.4, 31.3)):
        B.cyl("stack", cx, cy, r, zb, zt, seg=40, cap=False); B.cyl("louver", cx, cy, r - 0.25, zb, zt - 0.8, seg=24)
    # east end wall of the bar (Oxford Street side)
    Fe = Frame(41.2, 6.3, 0, 1)
    for n in range(0, 5):
        z0 = F[n] if n else 0.0
        (band(Fe, 0, BAR_N - 6.3, z0, lip=False, top=z0 + 0.35) if n else None); fac_blank(Fe, 0, BAR_N - 6.3, z0 + (0.35 if n else 0), F[n + 1] - 0.08, "brown")
    band(Fe, 0, BAR_N - 6.3, F[5])
    # --- oblong white exhaust stacks either side of the stem (top 37.7)
    for (xa, xb) in ((-38.6, -35.4), (-1.6, 1.6)):
        stack(xa, xb, 13.0, 25.0, F[6], 37.7)
    B.box("unit", -45.3, -42.7, 15.2, 18.8, F[6], 28.4)
    for k in range(4): B.box("unit", -50 + k * 3.4, -48.2 + k * 3.4, 10.2, 12.0, F[6] + 0.3, F[6] + 1.6)
    interior(X0, X1, BAR_S, BAR_N, F[0:7], inset=5.0)

def enclosure(x0, x1, y0, y1, ztop, deck, beams=False, zbot=None):
    zb = F[5] + 0.05 if zbot is None else zbot
    t = 0.4
    B.box("brownR", x0, x1, y0, y0 + t, zb, ztop); B.box("brownR", x0, x1, y1 - t, y1, zb, ztop)
    B.box("brownR", x0, x0 + t, y0 + t, y1 - t, zb, ztop); B.box("brownR", x1 - t, x1, y0 + t, y1 - t, zb, ztop)
    for (a, b, c, d) in ((x0 - .03, x1 + .03, y0 - .03, y0 + t + .03), (x0 - .03, x1 + .03, y1 - t - .03, y1 + .03), (x0 - .03, x0 + t + .03, y0 + t + .03, y1 - t - .03), (x1 - t - .03, x1 + .03, y0 + t + .03, y1 - t - .03)):
        B.box("tan2", a, b, c, d, ztop, ztop + 0.08)
    B.box("roofd", x0 + t, x1 - t, y0 + t, y1 - t, deck - 0.3, deck)
    if beams:
        B.box("tan2", x0, x1, (y0 + y1) / 2 + 1.0, (y0 + y1) / 2 + 1.5, ztop - 0.9, ztop - 0.1)
        for xx in (x0 + (x1 - x0) / 3, x0 + 2 * (x1 - x0) / 3):
            B.box("tan2", xx - 0.25, xx + 0.25, y0, y1, ztop - 0.9, ztop - 0.1)

def stack(x0, x1, y0, y1, zb, zt):
    r = (x1 - x0) / 2; cx = (x0 + x1) / 2
    pts = []
    for i in range(13): a = math.pi + math.pi * i / 12; pts.append((cx + r * math.cos(a), y0 + r + r * math.sin(a)))
    for i in range(13): a = math.pi * i / 12; pts.append((cx + r * math.cos(a), y1 - r + r * math.sin(a)))
    B.prism("stack", pts, zb, zt)
    B.prism("louver", [((p[0] - cx) * 0.8 + cx, (p[1] - (y0 + y1) / 2) * 0.96 + (y0 + y1) / 2) for p in pts], zt, zt + 0.02)

# ====================================================================================== WEST ADDITION
def west_addition():
    x0, x1 = -81.5, -70.5
    fr = rect_frames(x0, x1, BAR_S, BAR_N)
    for k in "SWN":
        Fr, L = fr[k]
        for n in (0, 1):
            z0 = F[n]; band(Fr, 0, L, z0) if n else None
            fac_blank(Fr, 0, L, z0 + (0.9 if n else 0), F[n + 1] - 0.08, "brown")
        band(Fr, 0, L, F[2])
        for n in (2, 3):
            fac_channel(Fr, 0, L, F[n] + (0.9 if n == 2 else 0), h=H - (0.9 if n == 2 else 0) + (0.9 if n == 3 else 0))
    roof(x0, x1, BAR_S, BAR_N, F[4] + 0.75, "roof")
    interior(x0, x1, BAR_S, BAR_N, F[0:5])
    # glazed corner annex
    ax0, ax1, ay0, ay1 = -87.8, -81.5, 8.3, 13.8
    fa = rect_frames(ax0, ax1, ay0, ay1)
    for k in "SWN":
        Fr, L = fa[k]
        fac_blank(Fr, 0, L, 0, F[2], "brown"); band(Fr, 0, L, F[2])
        fac_curtain(Fr, 0, L, F[2] + 0.9, h=F[4] - F[2] - 0.6, spandrels=False)
    roof(ax0, ax1, ay0, ay1, F[4] + 0.3, "roof"); interior(ax0, ax1, ay0, ay1, [0, F[2], F[4]])

# ====================================================================================== EAST WING + SE BLOCK + COURTYARD
def east_side():
    # east wing (LWA channel-glass expansion over the original base): roof 17.02
    x0, x1, y0, y1 = 23.5, 41.2, -25.4, 6.3
    fr = rect_frames(x0, x1, y0, y1)
    for k in "ESW":
        Fr, L = fr[k]
        if k == "E": fac_precast(Fr, 0, L, 0.0, h=F[1], dens=0.6, lip=False)
        elif k == "W": fac_curtain(Fr, 0, L, 1.2, h=F[1] - 1.2, spandrels=False)
        band(Fr, 0, L, F[1])
        for n in (1, 2, 3):
            if k == "S" and n == 1: continue
            fac_channel(Fr, 0, L, F[n] + (0.9 if n == 1 else 0), h=H - (0.9 if n == 1 else 0))
        B.fbox("alu", Fr, 0, L, -0.3, 0.06, F[4] - 0.02, F[4] + 0.85)
    roof(x0, x1, y0, y1, F[4] + 0.07, "roof")
    for k in range(3): B.box("alu", 30.5, 33.5, -17 + k * 7.2, -14.5 + k * 7.2, F[4], F[4] + 1.4)
    interior(x0, x1, y0, y1, F[0:5])
    # south-east block (Cabot library level 1-2): roof 9.17
    x0, x1, y0, y1 = SE_, 41.1, -47.0, -25.4
    Fs = Frame(x0, y0, 1, 0); L = x1 - x0
    fac_ground(Fs, 0, L, setback=2.4)
    fac_fins(Fs, 0, L, F[1], pier0=0, pier1=1.3)
    parapet(Fs, 0, L, F[2] + 0.02, 0.9)
    Fe = Frame(x1, y0, 0, 1); Le = y1 - y0
    fac_precast(Fe, 0, Le, 0.0, h=F[1], dens=0.5, lip=False); fac_precast(Fe, 0, Le, F[1], dens=0.8); parapet(Fe, 0, Le, F[2] + 0.02, 0.9)
    Fn = Frame(23.3, y1, -1, 0); fac_curtain(Fn, 0, 23.3 - 0.6, 1.2, h=F[1] - 1.2, spandrels=False); fac_curtain(Fn, 0, 23.3 - 0.6, F[1], spandrels=False)
    parapet(Fn, 0, 23.3 - 0.6, F[2] + 0.02, 0.9)
    B.box("roof", x0, x1 - 0.3, y0 + 0.3, y1 - 0.3, F[2] - 0.3, F[2] - 0.02)
    # wedge monitor + PV array on the roof
    B.hexa("louver", [(10, -43, F[2]), (16.2, -43, F[2]), (16.2, -34.6, F[2]), (10, -34.6, F[2]),
                      (10, -43, 16.7), (16.2, -43, 16.7), (16.2, -34.6, 11.2), (10, -34.6, 11.2)])
    for i in range(6):
        for j in range(3):
            xa, ya = 19 + i * 3.3, -44.5 + j * 5.2
            B.hexa("louver", [(xa, ya, F[2] + .1), (xa + 3, ya, F[2] + .1), (xa + 3, ya + 3.6, F[2] + .1), (xa, ya + 3.6, F[2] + .1),
                              (xa, ya, F[2] + .25), (xa + 3, ya, F[2] + .25), (xa + 3, ya + 3.6, F[2] + .95), (xa, ya + 3.6, F[2] + .95)])
    interior(x0, x1, y0, y1, F[0:3], inset=6)
    # courtyard: raised garden deck (1.2 m) with sedum mounds + greenhouse lean-tos
    B.box("plaza", SE_, 23.5, -25.4, BAR_S, 0.0, 1.2)
    for (cx, cy, rx, ry) in ((6, -3, 4, 2.2), (12, -12, 3.5, 5), (5, -19, 3.5, 2.5), (17, -20, 4, 2.5), (16, 0.5, 5, 1.6)):
        pts = [(cx + rx * math.cos(2 * math.pi * i / 24), cy + ry * math.sin(2 * math.pi * i / 24)) for i in range(24)]
        B.prism("grass", pts, 1.2, 1.45)
    leanto((SE_, -24.5), (SE_, -7.2), 6.6, 8.1, 5.2, 1.2)                # west side, against the stem
    leanto((23.5, BAR_S), (SE_, BAR_S), 3.2, 8.4, 5.4, 1.2)             # north side, against the bar

def leanto(a, b, depth, z_hi, z_lo, z_floor, mod=1.22):
    """Sloped greenhouse glazing from a wall (line a->b, outward to the right) down to a vertical glazed front."""
    Fr, L = Frame.between(a, b)
    B.poly("sglass", [Fr.p(0, 0, z_hi), Fr.p(L, 0, z_hi), Fr.p(L, depth, z_lo), Fr.p(0, depth, z_lo)][::-1])
    if z_lo - z_floor > 0.3:
        B.poly("glass", [Fr.p(0, depth, z_floor), Fr.p(L, depth, z_floor), Fr.p(L, depth, z_lo), Fr.p(0, depth, z_lo)][::-1])
    n = max(1, round(L / mod))
    for i in range(n + 1):
        s = L * i / n
        B.beam("white", Fr.p(s, 0, z_hi + 0.03), Fr.p(s, depth, z_lo + 0.03), 0.06, 0.14)
        if z_lo - z_floor > 0.3: B.beam("white", Fr.p(s, depth, z_floor), Fr.p(s, depth, z_lo), 0.06, 0.1)
    B.beam("white", Fr.p(0, depth, z_lo), Fr.p(L, depth, z_lo), 0.1, 0.16)
    B.beam("white", Fr.p(0, depth * 0.5, (z_hi + z_lo) / 2 + 0.03), Fr.p(L, depth * 0.5, (z_hi + z_lo) / 2 + 0.03), 0.05, 0.08)
    B.beam("white", Fr.p(0, 0.05, z_hi), Fr.p(L, 0.05, z_hi), 0.1, 0.2)

# ====================================================================================== LECTURE-HALL FAN (Halls B/C/D)
C = Vector((-60.8, -28.2)); RIBS = [-50 + 20 * i for i in range(9)]
def pol(az, r): a = math.radians(az); return (C.x + r * math.sin(a), C.y + r * math.cos(a))
def roof_z(r):  # LiDAR profile of the folded roof
    if r < 8: return 5.0
    if r <= 24: return 5.3 + (7.0 - 5.3) * (r - 8) / 16
    if r <= 33: return 7.0 + (5.4 - 7.0) * (r - 24) / 9
    return 5.4

def fan():
    # outline (CCW). Stage wall = straight line at azimuth 120 through (-88.9,-12.9)
    P = [(SW_, -38.2), (SW_, 4.3), (-85.5, 4.3), (-85.5, -6.3), (-88.9, -9.4), (-88.9, -12.9),
         (-66.9, -25.6), (-55.0, -32.5), (-35.5, -43.8), (-30.9, -43.9), (-29.9, -38.2)]
    ZF = 5.35
    B.prism("roof", P, ZF - 0.4, ZF, top=True, bottom=False)
    # perimeter walls (dark aggregate, gridded joints), with parapet
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if i in (0,): continue                                   # against the stem
        Fr, L = Frame.between(b, a)                              # reversed so outward is outside for CCW polygon
        if i == 1:                                               # under the bar skylight: internal
            continue
        B.fbox("brownG", Fr, 0, L, -0.35, 0.0, 0, ZF + 0.55)
        B.fbox("tan2", Fr, -0.02, L + 0.02, -0.38, 0.03, ZF + 0.55, ZF + 0.63)
    # folded fan roof between ribs (r 8..33), az -60..120
    azs = [-60] + RIBS + [120]
    radii = [8, 24, 33]
    for i in range(len(azs) - 1):
        a0, a1 = azs[i], azs[i + 1]
        for j in range(2):
            r0, r1 = radii[j], radii[j + 1]
            p = [(*pol(a0, r0), roof_z(r0)), (*pol(a0, r1), roof_z(r1)), (*pol(a1, r1), roof_z(r1)), (*pol(a1, r0), roof_z(r0))]
            B.poly("roof", p[::-1])
        # eave fascia where the fan stands above the flat roof / wall
        e0, e1 = pol(a0, 33), pol(a1, 33)
        Fr, L = Frame.between(e1, e0)
        B.fbox("brown", Fr, 0, L, -0.3, 0.0, ZF - 0.2, 5.4 + 0.5)
        B.fbox("tan2", Fr, 0, L, -0.33, 0.03, 5.9, 5.98)
    # stage wall with top following the roof fold (the sloping wall heads seen from the plaza)
    for az in (-60, 120):
        for k in range(0, 25):
            r0, r1 = 8 + k, 9 + k
            p0, p1 = pol(az, r0), pol(az, r1)
            z0, z1 = roof_z(r0) + 0.45, roof_z(r1) + 0.45
            if az == 120: p0, p1, z0, z1 = p1, p0, z1, z0
            nx, ny = math.sin(math.radians(az + (-90 if az == -60 else 90))), math.cos(math.radians(az + (-90 if az == -60 else 90)))
            q0 = (p0[0] - nx * 0.35, p0[1] - ny * 0.35); q1 = (p1[0] - nx * 0.35, p1[1] - ny * 0.35)
            B.hexa("brownG", [(*p0, 0), (*p1, 0), (*q1, 0), (*q0, 0), (*p0, z0), (*p1, z1), (*q1, z1), (*q0, z0)] if az == -60 else
                            [(*q0, 0), (*q1, 0), (*p1, 0), (*p0, 0), (*q0, z0), (*q1, z1), (*p1, z1), (*p0, z0)])
    # exposed steel trusses ("spider legs"): chord 6.4 @ r8.5 -> 11.15 @ r24 -> 8.1 @ r32.3 -> bearing on the wall head
    for az in RIBS:
        a = math.radians(az); dirv = (math.sin(a), math.cos(a))
        # one mitred, watertight girder per rib: stub leg sunk into the roof -> rising chord -> falling chord -> leg into the wall head
        prof = [(8.6, 4.85), (8.6, 6.45), (24.0, 10.75), (32.4, 7.75), (33.05, 5.55)]
        B.sweep("steel", (C.x, C.y), dirv, prof, 0.5, 1.0)
        for r in (13.7, 18.8, 24.0, 28.2):                                          # hangers: sunk 10 cm into the roof, ending inside the girder
            zt = 6.45 + (10.75 - 6.45) * (r - 8.6) / 15.4 if r <= 24 else 10.75 + (7.75 - 10.75) * (r - 24) / 8.4
            B.cyl("hanger", *pol(az, r), 0.06, roof_z(r) - 0.10, zt - 0.15, seg=10, cap=False)
            B.cyl("hanger", *pol(az, r), 0.13, roof_z(r) - 0.10, roof_z(r) + 0.06, seg=10)   # base plate
    # hub: tan precast mechanical tower on the fan's focus (top 9.94)
    hub = [(-59.5, -34.9), (-54.6, -25.0), (-61.7, -21.5), (-66.6, -31.4)]
    for i in range(4):
        Fr, L = Frame.between(hub[i], hub[(i + 1) % 4])
        B.fbox("tan", Fr, 0, L, -0.35, 0.0, 0, 9.94)
        if i in (0, 3): B.fbox("louver", Fr, L * 0.25, L * 0.75, -0.1, 0.03, 5.6, 8.6)
    B.prism("roof", hub, 9.6, 9.75)
    # triangular egress-stair walls along the stage wall
    for (az, rr) in ((-60, 14.0), (-60, 25.5), (120, 13.0), (120, 23.0)):
        nx, ny = (math.sin(math.radians(210)), math.cos(math.radians(210)))
        p = pol(az, rr); t = (math.sin(math.radians(az)), math.cos(math.radians(az)))
        for off in (0.0, 1.6):
            a = (p[0] + t[0] * off, p[1] + t[1] * off)
            B.hexa("tan", [(a[0] + t[0] * 0.25, a[1] + t[1] * 0.25, 0), (a[0] + nx * 4.6 + t[0] * 0.25, a[1] + ny * 4.6 + t[1] * 0.25, 0), (a[0] + nx * 4.6, a[1] + ny * 4.6, 0), (a[0], a[1], 0),
                           (a[0] + t[0] * 0.25, a[1] + t[1] * 0.25, 3.4), (a[0] + nx * 4.6 + t[0] * 0.25, a[1] + ny * 4.6 + t[1] * 0.25, 0.25), (a[0] + nx * 4.6, a[1] + ny * 4.6, 0.25), (a[0], a[1], 3.4)])
    # raised link beside the stem + skylight lean-to along the bar
    corner_skylight(ZF)
    leanto((-35.0, BAR_S), (-83.0, BAR_S), 3.2, 8.4, 5.5, 5.4)
    # glazed arcade under the lean-to: floor, back wall and gallery edge so the glass shows a lit interior, not a void
    B.box("pavers", -83.0, -35.0, 4.3, BAR_S, 0.0, 0.12)
    B.box("tan2", -83.0, -35.0, BAR_S - 0.05, BAR_S + 0.25, 0.12, F[2])
    B.box("white", -83.0, -35.0, 6.2, BAR_S, F[1] - 0.25, F[1])
    B.box("brownG", -83.0, -35.0, 4.3, 4.6, 0.12, ZF)
    # west entrance canopy between stem and fan
    B.box("tan", -30.9, SW_, -44.6, -38.2, F[1] - 1.0, F[1] - 0.05)
    B.box("glass", -30.2, SW_, -43.2, -43.15, 0, F[1] - 1.0)

def corner_skylight(zroof):
    """Triangular sloped glass roof in the re-entrant corner between the bar and the stem (over the arcade crossing).
    High against the two walls, falling to a low glazed front along the diagonal. LiDAR: 6.8 .. 8.3 m."""
    P = [(-35.0, BAR_S), (-35.0, 4.3), (-25.3, -8.0), (SW_, -8.0), (SW_, BAR_S)]       # CCW, plan
    a, b = Vector(P[1]), Vector(P[2]); t = (b - a).normalized(); nrm = Vector((t.y, -t.x))   # points toward the corner
    if (Vector(P[4]) - a).dot(nrm) < 0: nrm = -nrm
    dmax = (Vector(P[4]) - a).dot(nrm); Z_LO, Z_HI = 6.8, 8.4
    def zz(p): return Z_LO + (Z_HI - Z_LO) * max(0.0, (Vector(p[:2]) - a).dot(nrm)) / dmax
    B.poly("sglass", [(p[0], p[1], zz(p)) for p in P])
    def clip(o, d):                                       # clip infinite line o + s*d to the convex polygon
        s0, s1 = -1e9, 1e9
        for i in range(len(P)):
            q0, q1 = Vector(P[i]), Vector(P[(i + 1) % len(P)]); e = q1 - q0; inw = Vector((-e.y, e.x))
            den = d.dot(inw); num = (q0 - o).dot(inw)
            if abs(den) < 1e-9:
                if num > 0: return None
                continue
            s = num / den
            if den > 0: s0 = max(s0, s)
            else: s1 = min(s1, s)
        return (o + d * s0, o + d * s1) if s1 - s0 > 0.05 else None
    k = 0.0
    while k < dmax:                                       # closely spaced glazing bars parallel to the front
        seg = clip(a + nrm * k, t)
        if seg:
            p0, p1 = seg
            B.beam("white", (p0.x, p0.y, zz(p0) + 0.04), (p1.x, p1.y, zz(p1) + 0.04), 0.05, 0.08)
        k += 0.62
    L = (b - a).length; n = max(1, round(L / 2.4))
    for i in range(n + 1):                                # rafters running up the slope
        seg = clip(a + t * (L * i / n) + nrm * 0.01, nrm)
        if seg:
            p0, p1 = seg
            B.beam("white", (p0.x, p0.y, zz(p0)), (p1.x, p1.y, zz(p1)), 0.08, 0.18)
    for i in (0, 1, 2):                                   # vertical glazed fronts: west stub, diagonal, south stub
        q0, q1 = P[i], P[i + 1]
        Fr, Lw = Frame.between(q1, q0)
        z0w, z1w = zz(q1), zz(q0)
        B.poly("glass", [Fr.p(0, 0, zroof - 0.05), Fr.p(Lw, 0, zroof - 0.05), Fr.p(Lw, 0, z1w), Fr.p(0, 0, z0w)])
        m = max(1, round(Lw / 1.22))
        for j in range(m + 1):
            sx = Lw * j / m; zt = z0w + (z1w - z0w) * j / m
            B.fbox("white", Fr, sx - 0.03, sx + 0.03, -0.04, 0.05, zroof - 0.05, zt)
        B.beam("white", Fr.p(0, 0, z0w), Fr.p(Lw, 0, z1w), 0.1, 0.14)
        B.fbox("tan2", Fr, 0, Lw, -0.15, 0.1, zroof - 0.05, zroof + 0.3)

# ====================================================================================== SITE
SITE = True          # plaza trees, lawn and the Tanner Fountain boulders (set False for the bare building)

GROUND_CAMS = [(-112, -54), (-48, -92), (-98, -42), (-15, -72), (62, -8), (-56, -110), (-5, -80), (-55, -262), (-80, -230), (-236, -320), (174, -264), (76, -132)]   # eye-level viewpoints: real grass near these
def site():
    """Surroundings from the Cambridge GIS basemap (sc_site.py)."""
    global SITE_DATA
    import sc_site; importlib.reload(sc_site)
    import walk
    SITE_DATA = sc_site.build(B, M, (GROUND_CAMS + [tuple(c[1][:2]) for c in walk.cams()]) if SITE else [])

def place_assets():
    """Instance scanned vegetation / boulders (Poly Haven CC0) as collection instances."""
    if not SITE: return
    import sc_site
    lib = {}
    def load(n):
        if n in lib: return lib[n]
        path = os.path.join(HERE, "assets", n + ".blend")
        if not os.path.exists(path): print("MISSING ASSET", n); lib[n] = None; return None
        with bpy.data.libraries.load(path, link=False) as (src, dst): dst.collections = [n]
        lib[n] = dst.collections[0]
        for o in lib[n].objects:                                         # adapt scanned materials to this scene
            for m_ in o.data.materials:
                if not m_ or not m_.use_nodes or m_.get("sc_done"): continue
                m_["sc_done"] = True; nt_ = m_.node_tree
                bs = next((x for x in nt_.nodes if x.type == "BSDF_PRINCIPLED"), None)
                if not bs or not bs.inputs["Base Color"].is_linked: continue
                src = bs.inputs["Base Color"].links[0].from_socket
                hs = nt_.nodes.new("ShaderNodeHueSaturation"); nt_.links.new(src, hs.inputs["Color"])
                if "leaves" in m_.name:                                  # thin leaves: brighter, light passes through them
                    hs.inputs["Value"].default_value = 1.5; hs.inputs["Saturation"].default_value = 0.95
                    outn = next(x for x in nt_.nodes if x.type == "OUTPUT_MATERIAL"); surf = outn.inputs["Surface"].links[0].from_socket
                    tr = nt_.nodes.new("ShaderNodeBsdfTranslucent"); nt_.links.new(hs.outputs[0], tr.inputs["Color"])
                    mx_ = nt_.nodes.new("ShaderNodeMixShader"); mx_.inputs[0].default_value = 0.4
                    nt_.links.new(surf, mx_.inputs[1]); nt_.links.new(tr.outputs[0], mx_.inputs[2]); nt_.links.new(mx_.outputs[0], outn.inputs["Surface"])
                elif "twig" in m_.name or "grass" in m_.name:               # grass blades / needles also transmit light
                    hs.inputs["Value"].default_value = 1.1
                    outn = next(x for x in nt_.nodes if x.type == "OUTPUT_MATERIAL"); surf = outn.inputs["Surface"].links[0].from_socket
                    tr = nt_.nodes.new("ShaderNodeBsdfTranslucent"); nt_.links.new(hs.outputs[0], tr.inputs["Color"])
                    mx_ = nt_.nodes.new("ShaderNodeMixShader"); mx_.inputs[0].default_value = 0.3
                    nt_.links.new(surf, mx_.inputs[1]); nt_.links.new(tr.outputs[0], mx_.inputs[2]); nt_.links.new(mx_.outputs[0], outn.inputs["Surface"])
                elif "boulder" in m_.name or "rock" in m_.name:          # Tanner Fountain stones are pale grey granite fieldstone
                    hs.inputs["Saturation"].default_value = 0.25; hs.inputs["Value"].default_value = 1.6
                nt_.links.new(hs.outputs[0], bs.inputs["Base Color"])
        return lib[n]
    holder = bpy.data.collections.new("Site"); bpy.context.scene.collection.children.link(holder)
    def put(n, x, y, height=None, scale=None, rot=0.0, z=0.0):
        if sc_site.far(x, y): return                                     # SC_FOCUS quick build
        c = load(n)
        if c is None: return
        k = scale if scale else height / c["height"]
        e = bpy.data.objects.new(n + "_inst", None); e.instance_type = "COLLECTION"; e.instance_collection = c
        e.location = (x, y, z - c["zmin"] * k); e.scale = (k, k, k); e.rotation_euler = (0, 0, rot); holder.objects.link(e)
    rnd = random.Random(42)
    for (a_, x, y, h, rot) in SITE_DATA["trees"]:                      # the city street-tree inventory (genus + trunk diameter)
        hh = h * rnd.uniform(0.92, 1.08)
        put(a_, x, y, height=hh, rot=rot, z=0.1 - (0.025 * hh if a_ == "island_tree_01" else 0.0))   # sink the scanned root flare
    for (x, y, h) in SITE_DATA["far_trees"]:
        put("jacaranda_tree" if rnd.random() < 0.6 else "island_tree_01", x, y, height=h, rot=rnd.uniform(0, 6.28))
    for modname in ("sc_vehicles", "sc_people"):                       # cars / people: (asset, x, y, None, scale, rot, z) like furniture
        try: mod = importlib.import_module(modname)
        except ImportError as e:
            if e.name != modname: raise
            continue
        SITE_DATA["furniture"] += mod.placements(sc_site.SITE, SITE_DATA)
    for (a_, x, y, h, sc_, rot, z) in SITE_DATA["furniture"]:
        put(a_, x, y, scale=sc_, rot=rot, z=z)
    for t in range(3, 60, 4):                                           # shrub bed along the lecture-hall wall
        if 27 < t < 41: continue
        x, y = -88.9 + 0.866 * t - 0.5 * 2.2, -12.9 - 0.5 * t - 0.866 * 2.2
        put(rnd.choice(["shrub_02", "shrub_01", "shrub_03"]), x, y, scale=rnd.uniform(0.7, 1.1), rot=rnd.uniform(0, 6.28), z=0.3)
    fx, fy, fr = sc_site.FOUNTAIN
    for k in range(110):                                                # Tanner Fountain: 159 granite boulders in concentric rings
        a = rnd.uniform(0, 6.283); r = fr * math.sqrt(rnd.uniform(0.02, 0.97))
        put("boulder_01", fx + r * math.cos(a), fy + r * math.sin(a), height=rnd.uniform(0.5, 0.85), rot=rnd.uniform(0, 6.28), z=0.0)
    grass_field(SITE_DATA["grass"], load("grass_medium_01"))

def grass_field(pts, coll):
    """Real grass clumps instanced (geometry nodes) on the lawns near the eye-level cameras."""
    if not pts or coll is None: return
    me = bpy.data.meshes.new("GrassPoints"); me.from_pydata(pts, [], []); ob = bpy.data.objects.new("GrassPoints", me)
    bpy.context.scene.collection.objects.link(ob)
    ng = bpy.data.node_groups.new("GrassScatter", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes; L = ng.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    m2p = N.new("GeometryNodeMeshToPoints")
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = coll
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    inst = N.new("GeometryNodeInstanceOnPoints"); inst.inputs["Pick Instance"].default_value = True
    rid = N.new("FunctionNodeRandomValue"); rid.data_type = "INT"; rid.inputs["Max"].default_value = 40
    rrot = N.new("FunctionNodeRandomValue"); rrot.data_type = "FLOAT_VECTOR"; rrot.inputs["Max"].default_value = (0.08, 0.08, 6.283); rrot.inputs["Min"].default_value = (-0.08, -0.08, 0)
    rsc = N.new("FunctionNodeRandomValue"); rsc.data_type = "FLOAT"; rsc.inputs["Min"].default_value = 0.7; rsc.inputs["Max"].default_value = 1.4
    L.new(gi.outputs[0], m2p.inputs[0]); L.new(m2p.outputs[0], inst.inputs["Points"]); L.new(ci.outputs[0], inst.inputs["Instance"])
    L.new(rid.outputs[2], inst.inputs["Instance Index"]); L.new(rrot.outputs[0], inst.inputs["Rotation"]); L.new(rsc.outputs[1], inst.inputs["Scale"])
    L.new(inst.outputs[0], go.inputs[0])
    md = ob.modifiers.new("Grass", "NODES"); md.node_group = ng
    print("GRASS points", len(pts))

def roof_plant(x0, x1, y0, y1, z, n_units=4, n_ducts=3, n_vents=10, n_pipes=2, avoid=(), seed=0):
    """Rooftop mechanical clutter: air handlers on curbs, galvanised duct runs on sleepers, pipe runs, mushroom vents, hatches."""
    rnd = random.Random(seed); placed = list(avoid)
    def free(a, b, c, d):
        for (p, q, r, t) in placed:
            if a < q + 0.4 and b > p - 0.4 and c < t + 0.4 and d > r - 0.4: return False
        return a > x0 and b < x1 and c > y0 and d < y1
    k = 0; tries = 0
    while k < n_units and tries < 200:
        tries += 1
        w, l, h = rnd.uniform(1.5, 2.6), rnd.uniform(2.6, 5.2), rnd.uniform(1.3, 2.3)
        if rnd.random() < 0.5: w, l = l, w
        a, c = rnd.uniform(x0, x1 - w), rnd.uniform(y0, y1 - l)
        if not free(a, a + w, c, c + l): continue
        placed.append((a, a + w, c, c + l)); k += 1
        B.box("tan2", a - 0.1, a + w + 0.1, c - 0.1, c + l + 0.1, z, z + 0.25)
        B.box("unit", a, a + w, c, c + l, z + 0.25, z + 0.25 + h)
        B.box("louver", a + 0.15, a + w - 0.15, c - 0.02, c, z + 0.6, z + 0.25 + h - 0.25)
        if rnd.random() < 0.6: B.cyl("duct", a + w / 2, c + l / 2, min(w, l) * 0.3, z + 0.25 + h, z + 0.25 + h + 0.25, seg=20)
    for _ in range(n_ducts):
        yy = rnd.uniform(y0 + 0.5, y1 - 1.2); a = rnd.uniform(x0, x0 + (x1 - x0) * 0.5); b = min(x1 - 0.3, a + rnd.uniform(5, 14))
        ww, hh = rnd.uniform(0.5, 0.9), rnd.uniform(0.4, 0.6)
        if not free(a, b, yy, yy + ww): continue
        placed.append((a, b, yy, yy + ww))
        B.box("duct", a, b, yy, yy + ww, z + 0.45, z + 0.45 + hh)
        xx = a + 0.5
        while xx < b:
            B.box("tan2", xx - 0.1, xx + 0.1, yy - 0.15, yy + ww + 0.15, z, z + 0.45); xx += 2.4
            B.box("duct", xx - 1.2 - 0.02, xx - 1.2 + 0.02, yy - 0.015, yy + ww + 0.015, z + 0.44, z + 0.46 + hh)
    for _ in range(n_pipes):
        xx = rnd.uniform(x0 + 0.5, x1 - 0.5); a = rnd.uniform(y0, (y0 + y1) / 2); b = min(y1 - 0.3, a + rnd.uniform(4, 12))
        B.pipe("duct", (xx, a, z + 0.3), (xx, b, z + 0.3), 0.07, seg=8); B.pipe("duct", (xx + 0.22, a, z + 0.3), (xx + 0.22, b, z + 0.3), 0.05, seg=8)
        yy = a
        while yy < b: B.box("tan2", xx - 0.2, xx + 0.45, yy - 0.08, yy + 0.08, z, z + 0.22); yy += 2.0
    for _ in range(n_vents):
        a, c = rnd.uniform(x0 + 0.3, x1 - 0.3), rnd.uniform(y0 + 0.3, y1 - 0.3); r = rnd.uniform(0.14, 0.32)
        if not free(a - r, a + r, c - r, c + r): continue
        if rnd.random() < 0.3:
            B.box("tan2", a - 0.5, a + 0.5, c - 0.5, c + 0.5, z, z + 0.3); B.box("unit", a - 0.55, a + 0.55, c - 0.55, c + 0.55, z + 0.3, z + 0.38)   # hatch
        else:
            B.cyl("duct", a, c, r * 0.6, z, z + rnd.uniform(0.35, 0.7), seg=10, cap=False); B.cyl("duct", a, c, r, z + 0.55, z + 0.72, seg=12)
        B.cyl("louver", a + 0.9, c + 0.4, 0.11, z - 0.02, z + 0.012, seg=10)        # roof drain

def tower_fan(cx, cy, r, z):
    B.cyl("unit", cx, cy, 0.55, z - 0.5, z + 0.25, seg=16)
    for i in range(8):
        a = 2 * math.pi * i / 8
        p0 = (cx + 0.4 * math.cos(a), cy + 0.4 * math.sin(a), z); p1 = (cx + (r - 0.35) * math.cos(a), cy + (r - 0.35) * math.sin(a), z)
        B.beam("unit", p0, p1, 0.75, 0.07, up=(math.cos(a + 1.1) * 0.35, math.sin(a + 1.1) * 0.35, 1))
    B.beam("duct", (cx - r + 0.3, cy, z - 0.45), (cx + r - 0.3, cy, z - 0.45), 0.25, 0.3)

def rooftops():
    z6 = F[6] + 0.07
    roof_plant(-51.5, -24.5, 8.5, 24.5, z6, n_units=7, n_ducts=6, n_vents=22, n_pipes=4, seed=11,
               avoid=[(-39.2, -34.8, 12.4, 25.6), (-45.8, -42.2, 14.7, 19.3), (-50.5, -36.0, 9.8, 12.4)])
    roof_plant(-5.2, 4.8, 8.5, 24.5, z6, n_units=2, n_ducts=2, n_vents=8, n_pipes=2, seed=12, avoid=[(-2.2, 2.2, 12.4, 25.6)])
    roof_plant(SW_ + 0.8, SE_ - 0.8, 19.5, 24.8, F[7] - 0.41, n_units=1, n_ducts=1, n_vents=5, n_pipes=1, seed=13)
    roof_plant(24.5, 40.2, -24.4, 5.3, F[4] + 0.07, n_units=2, n_ducts=3, n_vents=12, n_pipes=2, seed=14, avoid=[(30, 34, -17.5, 0.5)])
    roof_plant(SE_ + 1, 40.0, -46.0, -26.5, F[2] - 0.02, n_units=2, n_ducts=2, n_vents=14, n_pipes=2, seed=15, avoid=[(9.5, 16.7, -43.5, -34), (18.5, 39.5, -45, -29)])
    roof_plant(-80.8, -71.2, 8.3, 24.8, F[4] + 0.75, n_units=1, n_ducts=1, n_vents=6, n_pipes=1, seed=16)
    roof_plant(-84.5, -66.0, -5.5, 3.5, 5.35, n_units=1, n_ducts=1, n_vents=5, n_pipes=1, seed=17)
    roof_plant(-34.0, -24.5, -37.0, -9.5, 5.35, n_units=1, n_ducts=1, n_vents=6, n_pipes=1, seed=18)
    for (cx, cy, r, zt) in ((11.7, 12.9, 4.0, 34.4), (12.1, 22.2, 2.6, 32.0), (35.4, 21.6, 3.9, 34.4), (35.4, 12.2, 3.9, 34.4)):
        tower_fan(cx, cy, r - 0.25, zt - 0.7)
    for k, yy in enumerate((9.5, 12.0, 16.5, 21.5)):                                  # condenser-water mains crossing the cooling-tower well
        B.pipe("stack", (17.9, yy, 21.2 + 0.5 * (k % 2)), (29.0, yy, 21.2 + 0.5 * (k % 2)), 0.32, seg=14)
    B.pipe("stack", (22.0, 9.5, 21.2), (22.0, 21.5, 21.2), 0.28, seg=14)
    rnd = random.Random(5)
    for n in range(3, 8):                                                             # terrace furniture: café umbrellas and tables
        ys, yn = STEP[n - 1], STEP[n]; z = F[n] + 0.1
        for k in range(rnd.choice([1, 2, 3])):
            ux, uy = rnd.uniform(SW_ + 3, SE_ - 6), rnd.uniform(ys + 2.2, yn - 2.5)
            B.cyl("alu", ux, uy, 0.025, z, z + 2.3, seg=6, cap=False)
            B.cyl("umb", ux, uy, 1.35, z + 2.05, z + 2.45, seg=8, r_top=0.05)
            B.cyl("unit", ux + 0.5, uy + 0.3, 0.45, z + 0.70, z + 0.74, seg=14); B.cyl("alu", ux + 0.5, uy + 0.3, 0.03, z, z + 0.7, seg=6, cap=False)

stem(); north_bar(); west_addition(); east_side(); fan(); rooftops(); site()

def sign(text, x, y, z, size):
    cu = bpy.data.curves.new("Sign", "FONT"); cu.body = text; cu.size = size; cu.extrude = 0.015; cu.align_x = "CENTER"
    o = bpy.data.objects.new("Sign", cu); bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z); o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(M["white"]); return o
sign("SCIENCE  CENTER", SW_ + 6.0, -50.47, 2.66, 0.32)

col = bpy.data.collections.new("ScienceCenter"); bpy.context.scene.collection.children.link(col)
objs = B.finish(M, col, bevel={"unit": 0.02, "brownG": 0.01, "tan": 0.014, "tan2": 0.012, "white": 0.008, "brown": 0.01, "brownR": 0.01, "duct": 0.01, "channel": 0.006},
                smooth=("dome",), weld=("steel",))
print("OBJECTS", {k: len(o.data.polygons) for k, o in objs.items()})
place_assets()

# ------------------------------------------------------------------ sun: 16:00 EDT, 15 August, 42.376N 71.117W  -> el 40.2, az 250.0 (true)
sc = bpy.context.scene
EL = math.radians(48.0); AZ = math.radians(228.0 + 15.5)    # ~14:45 EDT mid-August: sun SW, rakes the south front        # azimuth in the building-local frame
w = bpy.data.worlds.new("Sky"); w.use_nodes = True; sc.world = w
nt = w.node_tree; bg = nt.nodes["Background"]
# sky presets: Poly Haven CC0 pure-sky HDRIs (no baked ground), sun position measured as the brightest texel (u, elevation deg)
SKIES = {"day":    ("kloofendal_48d_partly_cloudy_puresky", 0.59509, 47.86, 0.0),     # broken cumulus, mid-afternoon
         "golden": ("qwantani_late_afternoon_puresky", 0.60022, 19.12, 0.35)}         # low warm sun, long shadows
SKY, HDRI_U, HDRI_EL_D, EXPO_ADJ = SKIES.get(LIGHT, SKIES["day"]); HDRI_EL = math.radians(HDRI_EL_D)
EL = HDRI_EL                                                     # keep the photographed sky's own sun height (no horizon tilt)
th = (HDRI_U - 0.5) * 2 * math.pi
ang_h = math.atan2(math.sin(th), -math.cos(th)) + math.pi; ang_w = math.atan2(math.cos(AZ), math.sin(AZ))
s_w = Vector((math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)))
k_axis = s_w.cross(Vector((0, 0, 1))).normalized()
tcw = nt.nodes.new("ShaderNodeTexCoord")
vr = nt.nodes.new("ShaderNodeVectorRotate"); vr.rotation_type = "AXIS_ANGLE"
vr.inputs["Axis"].default_value = k_axis; vr.inputs["Angle"].default_value = 0.0
mpw = nt.nodes.new("ShaderNodeMapping"); mpw.vector_type = "POINT"; mpw.inputs["Rotation"].default_value = (0, 0, ang_h - ang_w)
env = nt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(os.path.join(HERE, "assets", f"{SKY}_{'8k' if MODE == 'final' else '4k'}.hdr"), check_existing=True)
nt.links.new(tcw.outputs["Generated"], vr.inputs["Vector"]); nt.links.new(vr.outputs["Vector"], mpw.inputs["Vector"])
nt.links.new(mpw.outputs["Vector"], env.inputs["Vector"]); nt.links.new(env.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0

sc.render.engine = "CYCLES"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"; prefs.get_devices()
    for d in prefs.devices: d.use = True
    sc.cycles.device = "GPU"
except Exception as e:
    print("GPU unavailable:", e)
final = MODE == "final"
sc.cycles.samples = 160 if final else 40
sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
try: sc.cycles.denoising_use_gpu = True
except Exception: pass
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02 if final else 0.06
sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 24; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.sample_clamp_indirect = 6.0; sc.cycles.blur_glossy = 1.0
sc.render.use_persistent_data = True                         # BVH + textures stay loaded between cameras
sc.render.resolution_x, sc.render.resolution_y = (3840, 2160) if final else (1280, 720)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = os.environ.get("SC_LOOK", "AgX - Base Contrast")
sc.view_settings.exposure = EXPOSURE + EXPO_ADJ + float(os.environ.get("SC_EXPO", "0"))
sc.render.image_settings.file_format = "PNG"

def compositor():
    sc.use_nodes = True; t = sc.node_tree
    for n in list(t.nodes): t.nodes.remove(n)
    bpy.context.view_layer.use_pass_mist = True
    w.mist_settings.start = 60; w.mist_settings.depth = 2600; w.mist_settings.falloff = "QUADRATIC"
    rl = t.nodes.new("CompositorNodeRLayers")
    hz = t.nodes.new("CompositorNodeMixRGB"); hz.inputs[2].default_value = (0.57, 0.65, 0.77, 1)       # horizon radiance of the HDRI
    mm = t.nodes.new("CompositorNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.85
    bpy.context.view_layer.use_pass_environment = True                     # sky pixels: leave the photographed sky untouched
    bw = t.nodes.new("CompositorNodeRGBToBW"); t.links.new(rl.outputs["Env"], bw.inputs[0])
    sk = t.nodes.new("CompositorNodeMath"); sk.operation = "LESS_THAN"; sk.inputs[1].default_value = 1e-4; t.links.new(bw.outputs[0], sk.inputs[0])
    m2 = t.nodes.new("CompositorNodeMath"); m2.operation = "MULTIPLY"
    t.links.new(rl.outputs["Mist"], mm.inputs[0]); t.links.new(mm.outputs[0], m2.inputs[0]); t.links.new(sk.outputs[0], m2.inputs[1])
    t.links.new(m2.outputs[0], hz.inputs[0]); t.links.new(rl.outputs["Image"], hz.inputs[1])
    gl = t.nodes.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.quality = "HIGH"; gl.threshold = 6.0; gl.size = 7; gl.mix = -0.92
    t.links.new(hz.outputs[0], gl.inputs[0])
    ld = t.nodes.new("CompositorNodeLensdist"); ld.use_fit = True; ld.inputs["Dispersion"].default_value = 0.004; ld.inputs["Distortion"].default_value = 0.0
    t.links.new(gl.outputs[0], ld.inputs["Image"])
    el = t.nodes.new("CompositorNodeEllipseMask"); el.width = 0.98; el.height = 0.98
    bl = t.nodes.new("CompositorNodeBlur"); bl.use_relative = True; bl.factor_x = 22; bl.factor_y = 22; bl.filter_type = "FAST_GAUSS"
    t.links.new(el.outputs[0], bl.inputs[0])
    mr = t.nodes.new("CompositorNodeMapRange"); mr.inputs[3].default_value = 0.78; mr.inputs[4].default_value = 1.0
    t.links.new(bl.outputs[0], mr.inputs[0])
    vg = t.nodes.new("CompositorNodeMixRGB"); vg.blend_type = "MULTIPLY"; vg.inputs[0].default_value = 1.0
    t.links.new(ld.outputs[0], vg.inputs[1]); t.links.new(mr.outputs[0], vg.inputs[2])
    out = t.nodes.new("CompositorNodeComposite"); t.links.new(vg.outputs[0], out.inputs[0])
try:
    compositor()
except Exception as e:
    print("COMPOSITOR FAILED", e); sc.use_nodes = False

def cam(name, loc, target, lens, shift_y=0.0):
    c = bpy.data.cameras.new(name); c.lens = lens; c.clip_end = 5000; c.sensor_width = 36; c.shift_y = shift_y
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.location = loc
    d = Vector(target) - Vector(loc)
    if shift_y: d.z = 0                       # keep verticals parallel like an architectural shift lens
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o
cams = [
    cam("01_plaza_southwest", (-112, -54, 1.7), (-40, 0, 1.7), 24, 0.17),
    cam("02_yard_entrance", (-48, -92, 1.7), (-8, -30, 1.7), 28, 0.24),
    cam("03_aerial_south", (-70, -190, 120), (-18, -5, 8), 50),
    cam("04_fan_trusses", (-98, -42, 9), (-52, -8, 8), 35),
    cam("05_aerial_southeast", (95, -150, 85), (-8, -8, 10), 45),
    cam("06_aerial_northwest", (-150, 95, 75), (-25, 0, 10), 45),
    cam("07_terraces_detail", (-48, -62, 22), (-14, -18, 24), 70),
    cam("08_top_down", (-23, -10, 420), (-23, -10, 0), 100),
    cam("09_roof_closeup", (-78, -52, 62), (-34, 6, 8), 50),
    cam("10_roof_terraces", (18, -75, 70), (-14, -12, 20), 60),
    cam("11_fountain", (-15, -72, 1.65), (-10, -20, 1.65), 26, 0.22),
    cam("12_oxford_street", (62, -8, 1.65), (30, 40, 1.65), 30, 0.18),
    cam("13_from_the_yard", (-56, -110, 1.65), (-30, -20, 1.65), 30, 0.22),
    cam("14_context_aerial", (260, -420, 230), (-20, -20, 5), 40),
    cam("15_memorial_hall", (76, -132, 1.65), (108, -84, 1.65), 20, 0.30),
    cam("16_tercentenary", (-55, -262, 1.65), (-19, -184, 1.65), 22, 0.30),
    cam("17_widener", (-80, -230, 1.65), (-90, -280, 1.65), 22, 0.18),
    cam("18_harvard_square", (-236, -320, 1.65), (-149, -370, 1.65), 24, 0.15),
    cam("19_crls", (174, -264, 1.65), (232, -296, 1.65), 22, 0.15),
    cam("20_river_dunster", (-345, -786, 3.0), (-190, -842, 14), 35),
    cam("21_neighbourhood_aerial", (450, -1250, 420), (-150, -450, 10), 35),
    cam("22_st_harvard_sq", (-252.2, -308.0, 1.65), (-285, -262, 1.65), 26, 0.12),
    cam("23_st_quincy_broadway", (186.6, -308.8, 1.65), (145, -292, 1.65), 26, 0.12),
    cam("24_st_oxford_kirkland", (60.1, -45.7, 1.65), (130, -30, 1.65), 26, 0.12),
    cam("25_st_cambridge_crls", (197.2, -192.0, 1.65), (264, -212, 1.65), 26, 0.12),
    cam("26_st_square_oblique", (-226, -322, 22), (-276, -262, 0), 28),
    cam("40_residential_street", (158, -1072, 1.65), (203.8, -1014.4, 1.65), 24, 0.12),
    cam("41_triple_deckers", (371, -188, 1.65), (317.1, -161.7, 1.65), 24, 0.12),
    cam("42_shop_street", (-323, -463, 1.65), (-285.2, -416.4, 1.65), 26, 0.12),
    cam("43_residential_aerial", (470, -90, 55), (330, -240, 4), 35),
    cam("44_houses_closeup", (166, -1061, 1.65), (165.0, -1001.0, 1.65), 35, 0.1),
    cam("30_mh_west", (18, -62, 1.65), (70, -82, 1.65), 22, 0.28),
    cam("31_mh_oblique", (15, -190, 72), (95, -90, 22), 32),
    cam("32_mh_apse", (148, -136, 1.65), (118, -98, 1.65), 20, 0.30),
    cam("33_mh_tower", (62, -150, 42), (108, -94, 44), 45),
    cam("34_old_yard", (-162, -202, 1.65), (-185, -150, 1.65), 22, 0.25),
    cam("35_yard_aerial", (-106, -318, 70), (-160, -190, 8), 35),
    cam("36_univ_hall", (-74, -228, 1.65), (-107, -209, 1.65), 22, 0.22),
]
import walk as _walk                                                     # walk/w_*.py review cameras (names start with 5)
cams += [cam(n, tuple(l), tuple(t), lens, sh) for (n, l, t, lens, sh) in _walk.cams()]
os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)
OUTDIR = os.environ.get("SC_OUT") or os.path.join(HERE, "renders")    # SC_OUT: write renders elsewhere and skip saving the .blend
os.makedirs(OUTDIR, exist_ok=True)
if not os.environ.get("SC_OUT"): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "science_center.blend"))
for c in cams:
    if CAMS and not any(c.name.startswith(k) for k in CAMS): continue
    sc.camera = c
    sc.render.filepath = os.path.join(OUTDIR, ("" if final else "preview_") + c.name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)
