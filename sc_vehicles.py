"""Vehicles for the Science Center neighbourhood: procedurally modelled cars, vans, MBTA buses and bicycles.

  blender -b -P sc_vehicles.py [-- kind ...]   builds the libraries assets/veh_<kind>.blend (one collection each, origin at
                                               the vehicle centre on the ground, facing +X, so instance rot = heading)
  placements(SITE, SITE_DATA)                  pure-python placement (parked cars along the curbs, traffic in the lanes,
                                               buses on Mass Ave / JFK St, cars in the lots, bicycles), used by sc_build.

Bodies are lofted from ~150 cross-sections (plan superellipse x side-profile curves, rounded corners, tumblehome
greenhouse, wheel arches cut into the section bottoms), materials assigned per face by position (glass, pillars, lamps,
grille, cladding), door / bonnet / boot shut lines drawn in the paint shader, colour picked per instance from a
realistic palette with Object Info > Random.  Wheels are lathed tyres with tread, alloy rims with spokes, brake discs.
"""
import math, os, random, json, bisect

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")


# ====================================================================== interpolation
def pchip(knots):
    """Monotone cubic through (x, y) knots: smooth but never overshoots at a sharp step (cab back of a pickup)."""
    k = sorted(knots); xs = [a for a, _ in k]; ys = [b for _, b in k]; n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n; m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = bisect.bisect_right(xs, x) - 1; t = (x - xs[i]) / h[i]
        t2 = t * t; t3 = t2 * t
        return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1]
    return f


# ====================================================================== vehicle specs
# x forward, y left, z up; metres.  top/belt/bot: centre-line roof, shoulder (beltline) and underside profiles.
# pf/pr: plan superellipse exponents front/rear.  tumble: roof half-width / body half-width.
CAR_PALETTE = [  # (weight, colour, metallic) — US car-colour mix
    (0.22, (0.82, 0.82, 0.80), 0.0),   # white
    (0.05, (0.70, 0.69, 0.66), 0.3),   # pearl white
    (0.19, (0.012, 0.012, 0.013), 0.3),  # black
    (0.15, (0.20, 0.205, 0.21), 0.8),  # grey metallic
    (0.04, (0.07, 0.075, 0.08), 0.7),  # gunmetal
    (0.14, (0.52, 0.53, 0.54), 0.9),   # silver
    (0.06, (0.02, 0.04, 0.12), 0.7),   # dark blue
    (0.03, (0.06, 0.16, 0.38), 0.6),   # mid blue
    (0.07, (0.35, 0.02, 0.025), 0.5),  # red
    (0.02, (0.05, 0.11, 0.07), 0.6),   # dark green
    (0.02, (0.30, 0.26, 0.20), 0.6),   # beige / champagne
    (0.01, (0.40, 0.18, 0.05), 0.5),   # orange-brown
]
VAN_PALETTE = [(0.72, (0.80, 0.80, 0.78), 0.0), (0.10, (0.52, 0.53, 0.54), 0.9), (0.08, (0.15, 0.16, 0.17), 0.6),
               (0.05, (0.04, 0.07, 0.16), 0.5), (0.05, (0.55, 0.55, 0.52), 0.0)]
TAXI_PALETTE = [(1.0, (0.80, 0.80, 0.78), 0.0)]
BUS_PALETTE = [(1.0, (0.50, 0.51, 0.52), 0.8)]

SEDAN = dict(
    name="sedan", L=4.88, W=1.84, R=0.335, tw=0.225, axles=(1.46, -1.365), pf=4.0, pr=5.0,
    top=[(2.44, 0.64), (2.42, 0.75), (2.33, 0.815), (2.0, 0.87), (1.5, 0.925), (1.02, 0.96), (0.85, 1.05), (0.5, 1.25),
         (0.15, 1.395), (-0.2, 1.44), (-0.6, 1.435), (-0.95, 1.39), (-1.3, 1.24), (-1.62, 1.09), (-1.86, 1.035), (-2.2, 1.03),
         (-2.37, 1.0), (-2.44, 0.88)],
    belt=[(2.44, 0.62), (2.38, 0.74), (2.15, 0.82), (1.5, 0.875), (1.0, 0.91), (0, 0.95), (-1.0, 0.985), (-1.9, 1.0),
          (-2.3, 0.985), (-2.44, 0.86)],
    bot=[(2.44, 0.36), (2.3, 0.21), (2.0, 0.185), (0.0, 0.18), (-2.0, 0.22), (-2.3, 0.30), (-2.44, 0.42)],
    tumble=0.76, sh=0.92, crown=0.035, rail_r=0.07,
    glass=(-1.12, 0.98), pillars=[(-0.07, 0.03)], rear_dark=None, cowl=1.0,
    seams=[("x", 0.985, (0.30, 0.93), 0.55), ("x", -0.03, (0.20, 0.98), 0.55), ("x", -0.90, (0.62, 0.98), 0.55),
           ("xt", 1.02, 0.70), ("yt", 0.66, (1.02, 2.35)), ("xt", -1.84, 0.70), ("yt", 0.66, (-2.38, -1.84))],
    handles=[0.62, -0.42], mirror_x=0.86,
    head=dict(x=0.36, dz=(-0.12, -0.015), y=0.46), tail=dict(x=0.24, dz=(-0.15, -0.02), y=0.38),
    grille=dict(z=(0.40, 0.66), y=0.46), intake=dict(z=(0.24, 0.36), y=0.62),
    plate_f=0.38, plate_r=0.70, seats=[(0.05, 0.42), (-0.80, 0.42)], dash=(0.95, 0.45),
    rim="alloy5", palette=CAR_PALETTE,
)
HATCH = dict(SEDAN,
    name="hatchback", L=4.30, W=1.79, R=0.32, tw=0.215, axles=(1.33, -1.31), pf=4.0, pr=4.0,
    top=[(2.15, 0.64), (2.13, 0.75), (2.04, 0.82), (1.7, 0.88), (1.25, 0.95), (0.95, 0.985), (0.75, 1.09), (0.4, 1.30),
         (0.05, 1.44), (-0.4, 1.46), (-1.05, 1.435), (-1.42, 1.38), (-1.72, 1.24), (-1.98, 1.08), (-2.10, 1.0), (-2.15, 0.88)],
    belt=[(2.15, 0.60), (2.08, 0.72), (1.85, 0.81), (1.2, 0.88), (0.0, 0.94), (-1.3, 0.99), (-1.9, 1.0), (-2.1, 0.95), (-2.15, 0.84)],
    bot=[(2.15, 0.36), (2.0, 0.21), (1.7, 0.18), (-1.7, 0.21), (-2.05, 0.30), (-2.15, 0.42)],
    tumble=0.77, glass=(-1.40, 0.92), pillars=[(-0.08, 0.02), (-1.40, -0.98)],
    seams=[("x", 0.93, (0.30, 0.94), 0.55), ("x", -0.05, (0.20, 0.99), 0.55), ("x", -0.95, (0.60, 1.0), 0.55),
           ("xt", 0.97, 0.70), ("yt", 0.64, (0.97, 2.05)), ("x", -2.05, (0.55, 1.4), 0.0)],
    handles=[0.55, -0.45], mirror_x=0.80, cowl=0.95,
    plate_f=0.38, plate_r=0.62, seats=[(-0.05, 0.42), (-0.85, 0.42)], dash=(0.90, 0.42), rim="alloy10",
)
SUV = dict(SEDAN,
    name="suv", L=4.62, W=1.86, R=0.36, tw=0.235, axles=(1.43, -1.26), pf=3.5, pr=4.5,
    top=[(2.31, 0.78), (2.29, 0.92), (2.18, 1.01), (1.8, 1.07), (1.35, 1.11), (1.05, 1.14), (0.85, 1.26), (0.5, 1.50),
         (0.2, 1.64), (-0.2, 1.68), (-1.2, 1.67), (-1.8, 1.62), (-2.1, 1.52), (-2.25, 1.30), (-2.29, 1.05), (-2.31, 0.95)],
    belt=[(2.31, 0.74), (2.23, 0.92), (1.9, 1.02), (1.2, 1.07), (0.0, 1.10), (-1.4, 1.15), (-2.1, 1.16), (-2.28, 1.08), (-2.31, 0.95)],
    bot=[(2.31, 0.48), (2.1, 0.30), (1.8, 0.27), (-1.8, 0.29), (-2.15, 0.36), (-2.31, 0.50)],
    tumble=0.80, glass=(-2.0, 1.0), pillars=[(-0.08, 0.04), (-1.22, -1.08)], rear_dark=-0.15,
    seams=[("x", 0.98, (0.40, 1.08), 0.6), ("x", -0.06, (0.30, 1.12), 0.6), ("x", -1.0, (0.75, 1.15), 0.6),
           ("xt", 1.07, 0.85), ("yt", 0.70, (1.07, 2.2)), ("x", -2.22, (0.60, 1.62), 0.0)],
    handles=[0.60, -0.48], mirror_x=0.88, cowl=1.05, clad=0.45, roof_rails=True,
    head=dict(x=0.42, dz=(-0.14, -0.02), y=0.44), tail=dict(x=0.26, dz=(-0.14, 0.03), y=0.42),
    grille=dict(z=(0.55, 0.85), y=0.45), intake=dict(z=(0.33, 0.47), y=0.60),
    plate_f=0.50, plate_r=0.86, seats=[(0.05, 0.55), (-0.85, 0.55)], dash=(1.0, 0.45), rim="alloy5",
)
LSUV = dict(SEDAN,
    name="suv_large", L=5.35, W=2.05, R=0.40, tw=0.265, axles=(1.72, -1.39), pf=6.0, pr=8.0,
    top=[(2.675, 0.98), (2.66, 1.10), (2.55, 1.18), (2.0, 1.22), (1.4, 1.25), (1.15, 1.27), (0.95, 1.40), (0.6, 1.66),
         (0.3, 1.86), (0.0, 1.92), (-1.5, 1.92), (-2.3, 1.89), (-2.55, 1.82), (-2.64, 1.55), (-2.665, 1.20), (-2.675, 1.05)],
    belt=[(2.675, 0.96), (2.6, 1.12), (2.2, 1.19), (1.0, 1.24), (-1.0, 1.26), (-2.4, 1.27), (-2.62, 1.22), (-2.675, 1.05)],
    bot=[(2.675, 0.50), (2.5, 0.38), (2.1, 0.34), (-2.0, 0.36), (-2.45, 0.42), (-2.675, 0.55)],
    tumble=0.83, sh=0.94, glass=(-2.48, 1.12), pillars=[(-0.10, 0.04), (-1.36, -1.22)], rear_dark=-0.2,
    seams=[("x", 1.12, (0.45, 1.24), 0.7), ("x", -0.08, (0.36, 1.28), 0.7), ("x", -1.30, (0.82, 1.28), 0.7),
           ("xt", 1.22, 1.0), ("yt", 0.80, (1.22, 2.6)), ("x", -2.60, (0.70, 1.85), 0.0)],
    handles=[0.72, -0.55], mirror_x=0.98, cowl=1.18, roof_rails=True,
    head=dict(x=0.30, dz=(-0.20, -0.04), y=0.52), tail=dict(x=0.20, dz=(-0.30, 0.25), y=0.62),
    grille=dict(z=(0.62, 1.06), y=0.52), intake=dict(z=(0.40, 0.55), y=0.70), chrome_grille=True,
    plate_f=0.52, plate_r=0.95, seats=[(0.05, 0.62), (-0.95, 0.62), (-1.85, 0.62)], dash=(1.15, 0.5), rim="alloy10",
)
PICKUP = dict(SEDAN,
    name="pickup", L=5.90, W=2.03, R=0.40, tw=0.265, axles=(1.93, -1.75), pf=7.0, pr=14.0,
    top=[(2.95, 1.00), (2.93, 1.16), (2.82, 1.25), (2.4, 1.29), (1.6, 1.33), (1.32, 1.35), (1.1, 1.50), (0.75, 1.76),
         (0.45, 1.93), (0.1, 1.97), (-0.95, 1.96), (-1.06, 1.90), (-1.10, 1.70), (-1.13, 1.40), (-1.17, 1.33),
         (-2.85, 1.33), (-2.93, 1.30), (-2.95, 1.20)],
    belt=[(2.95, 0.98), (2.88, 1.18), (2.5, 1.26), (1.0, 1.30), (-1.1, 1.32), (-2.9, 1.33), (-2.95, 1.20)],
    bot=[(2.95, 0.52), (2.75, 0.42), (2.3, 0.40), (-2.5, 0.45), (-2.95, 0.55)],
    tumble=0.84, sh=0.95, glass=(-1.02, 1.28), pillars=[(-0.08, 0.04)], rear_dark=-0.15,
    seams=[("x", 1.28, (0.48, 1.30), 0.7), ("x", -0.06, (0.40, 1.32), 0.7), ("x", -1.08, (0.45, 1.33), 0.7),
           ("x", -1.20, (0.45, 1.34), 0.0), ("xt", 1.34, 1.1), ("yt", 0.82, (1.34, 2.88)), ("x", -2.88, (0.60, 1.32), 0.0)],
    handles=[0.85, -0.42], mirror_x=1.16, cowl=1.34, tonneau=(-2.9, -1.2),
    head=dict(x=0.30, dz=(-0.22, -0.04), y=0.52), tail=dict(x=0.10, dz=(-0.40, -0.02), y=0.80),
    grille=dict(z=(0.68, 1.14), y=0.56), intake=dict(z=(0.42, 0.58), y=0.72), chrome_grille=True,
    plate_f=0.55, plate_r=0.70, seats=[(0.1, 0.66), (-0.75, 0.66)], dash=(1.30, 0.5), rim="alloy5",
)
MINIVAN = dict(SEDAN,
    name="minivan", L=5.16, W=1.99, R=0.355, tw=0.235, axles=(1.52, -1.51), pf=3.6, pr=6.0,
    top=[(2.58, 0.72), (2.56, 0.85), (2.45, 0.93), (2.1, 1.00), (1.75, 1.04), (1.45, 1.10), (1.1, 1.33), (0.7, 1.60),
         (0.3, 1.74), (-0.2, 1.78), (-1.7, 1.77), (-2.25, 1.72), (-2.47, 1.58), (-2.55, 1.20), (-2.58, 0.95)],
    belt=[(2.58, 0.70), (2.5, 0.86), (2.2, 0.96), (1.5, 1.02), (0.0, 1.06), (-1.6, 1.10), (-2.45, 1.12), (-2.58, 0.95)],
    bot=[(2.58, 0.40), (2.4, 0.24), (2.1, 0.21), (-2.1, 0.23), (-2.4, 0.30), (-2.58, 0.45)],
    tumble=0.80, glass=(-2.32, 1.40), pillars=[(0.30, 0.40), (-0.92, -0.82)], rear_dark=-0.9,
    seams=[("x", 1.38, (0.30, 1.04), 0.65), ("x", 0.33, (0.24, 1.06), 0.65), ("x", -0.88, (0.24, 1.10), 0.65),
           ("xt", 1.45, 0.90), ("yt", 0.72, (1.45, 2.5)), ("x", -2.50, (0.55, 1.70), 0.0)],
    handles=[0.85, -0.70], mirror_x=1.30, cowl=1.45, track=(-0.95, -2.1),
    head=dict(x=0.40, dz=(-0.15, -0.01), y=0.46), tail=dict(x=0.15, dz=(-0.1, 0.45), y=0.70),
    grille=dict(z=(0.40, 0.70), y=0.50), intake=dict(z=(0.24, 0.36), y=0.62),
    plate_f=0.40, plate_r=0.80, seats=[(0.55, 0.50), (-0.40, 0.50), (-1.45, 0.50)], dash=(1.40, 0.5), rim="alloy10",
)
VAN = dict(SEDAN,
    name="van", L=5.93, W=2.02, R=0.37, tw=0.235, axles=(1.98, -1.68), pf=6.0, pr=30.0,
    top=[(2.965, 0.75), (2.95, 0.90), (2.85, 1.0), (2.55, 1.10), (2.30, 1.18), (2.10, 1.36), (1.75, 1.82), (1.55, 2.05),
         (1.35, 2.40), (1.1, 2.62), (0.7, 2.68), (-2.8, 2.68), (-2.93, 2.60), (-2.965, 2.40)],
    belt=[(2.965, 0.74), (2.9, 0.92), (2.6, 1.06), (2.2, 1.14), (1.0, 1.18), (-2.9, 1.18), (-2.965, 1.10)],
    bot=[(2.965, 0.42), (2.8, 0.30), (2.4, 0.28), (-2.4, 0.42), (-2.965, 0.48)],
    tumble=0.95, sh=0.975, crown=0.03, rail_r=0.12, glass=(1.15, 2.12), pillars=[], rear_dark=None,
    seams=[("x", 2.20, (0.40, 1.95), 0.8), ("x", 1.12, (0.32, 2.10), 0.8), ("x", 0.95, (0.32, 2.45), 0.8),
           ("x", -0.65, (0.40, 2.45), 0.8), ("xt", 2.28, 1.0), ("x", -2.95, (0.55, 2.45), 0.0)],
    handles=[1.35, 0.80], mirror_x=2.10, cowl=2.25, no_rear_glass=True,
    head=dict(x=0.28, dz=(-0.22, -0.02), y=0.55), tail=dict(x=0.06, dz=(-0.62, 0.0), y=0.86),
    grille=dict(z=(0.58, 0.90), y=0.52), intake=dict(z=(0.30, 0.45), y=0.72),
    plate_f=0.42, plate_r=0.70, seats=[(1.60, 0.58)], dash=(2.20, 0.4), rim="steel", palette=VAN_PALETTE,
)
TAXI = dict(SEDAN, name="taxi", palette=TAXI_PALETTE, taxi=True, rim="cover",
            bands=[((0.62, 0.70), (0.03, 0.22, 0.10)), ((0.705, 0.725), (0.75, 0.60, 0.05))])
BUS = dict(SEDAN,
    name="bus", L=12.20, W=2.59, R=0.50, tw=0.30, axles=(3.75, -3.22), pf=28.0, pr=40.0, arch_gap=0.06,
    top=[(6.10, 2.96), (6.07, 3.03), (5.9, 3.08), (-5.8, 3.08), (-6.06, 3.02), (-6.10, 2.90)],
    belt=[(6.10, 1.10), (5.6, 1.15), (-6.10, 1.15)],
    bot=[(6.10, 0.42), (5.8, 0.33), (-5.6, 0.36), (-6.10, 0.46)],
    tumble=0.985, sh=0.995, crown=0.07, rail_r=0.30, glass=(-5.2, 5.8), pillars=[], rear_dark=None,
    seams=[("x", 5.62, (0.36, 2.62), 1.0), ("x", 4.48, (0.36, 2.62), 1.0), ("x", -1.05, (0.36, 2.62), 1.0),
           ("x", -2.30, (0.36, 2.62), 1.0)],
    handles=[], mirror_x=5.9, cowl=5.9, bus=True, no_rear_glass=True,
    head=dict(x=0.12, dz=(-0.62, -0.42), y=0.85), tail=dict(x=0.06, dz=(-0.75, 0.10), y=1.12),
    grille=None, intake=None, plate_f=0.55, plate_r=0.60, seats=[], dash=None, rim="bus", palette=BUS_PALETTE,
    bands=[((1.00, 1.11), (0.85, 0.62, 0.02)), ((0.36, 0.55), (0.015, 0.015, 0.015))],
)
KINDS = {s["name"]: s for s in (SEDAN, HATCH, SUV, LSUV, PICKUP, MINIVAN, VAN, TAXI, BUS)}
CARS = ["sedan", "hatchback", "suv", "suv_large", "pickup", "minivan", "van"]
CAR_MIX = [("sedan", 0.30), ("hatchback", 0.14), ("suv", 0.27), ("suv_large", 0.08), ("pickup", 0.06), ("minivan", 0.07), ("van", 0.08)]
LENGTH = {k: s["L"] for k, s in KINDS.items()}; WIDTH = {k: s["W"] for k, s in KINDS.items()}


# ====================================================================== library building (Blender only)
def _build_libraries(kinds):
    import bpy, bmesh
    from mathutils import Vector, Matrix

    # ------------------------------------------------------------------ mesh builder
    class MB:
        def __init__(s):
            s.V = []; s.F = []; s.M = []; s.S = []; s.UV = []; s.mats = []
        def mi(s, m):
            if m not in s.mats: s.mats.append(m)
            return s.mats.index(m)
        def v(s, p):
            s.V.append((float(p[0]), float(p[1]), float(p[2]))); return len(s.V) - 1
        def f(s, idx, m, smooth=True, uv=None):
            s.F.append(list(idx)); s.M.append(s.mi(m)); s.S.append(smooth); s.UV.append(uv or [(0.0, 0.0)] * len(idx))
        def grid(s, rows, mat, closed=False, smooth=True, uvs=None):
            """rows[i][j] points; faces between rows i,i+1 and cols j,j+1 (closed: wrap cols). mat: name or fn(i, j)."""
            ids = [[s.v(p) for p in r] for r in rows]; nc = len(rows[0])
            for i in range(len(rows) - 1):
                for j in range(nc if closed else nc - 1):
                    j2 = (j + 1) % nc
                    m = mat(i, j) if callable(mat) else mat
                    if m is None: continue
                    uv = None
                    if uvs: uv = [uvs(i, j), uvs(i + 1, j), uvs(i + 1, j + 1), uvs(i, j + 1)]
                    s.f([ids[i][j], ids[i + 1][j], ids[i + 1][j2], ids[i][j2]], m, smooth, uv)
            return ids
        def lathe(s, c, prof, mat, seg=40, sgn=1.0, smooth=True, a0=0.0, a1=2 * math.pi):
            """Revolve (r, dy) profile around the y axis through c.  sgn mirrors dy (right-hand wheels)."""
            full = abs(a1 - a0 - 2 * math.pi) < 1e-6; n = seg if full else seg + 1
            rows = []
            for (r, dy) in prof:
                row = []
                for k in range(n):
                    a = a0 + (a1 - a0) * k / seg
                    row.append((c[0] + r * math.cos(a), c[1] + sgn * dy, c[2] + r * math.sin(a)))
                rows.append(row)
            return s.grid(rows, mat, closed=full, smooth=smooth,
                          uvs=lambda i, j: (j / seg, i / max(1, len(prof) - 1)))
        def bm_add(s, bm, mat, M=None, smooth=True):
            if M is not None: bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
            base = len(s.V)
            for v in bm.verts: s.V.append(tuple(v.co))
            bm.verts.index_update()
            for f in bm.faces: s.f([base + v.index for v in f.verts], mat, smooth)
            bm.free()
        def rbox(s, c, size, mat, bev=0.02, seg=2, rot=(0, 0, 0), smooth=True):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=size, verts=bm.verts)
            if bev > 0: bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bev, segments=seg, affect="EDGES", profile=0.5)
            M = Matrix.Translation(c) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
            s.bm_add(bm, mat, M, smooth)
        def cyl(s, p0, p1, r, mat, seg=12, cap=True, smooth=True, r1=None):
            p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0; L = d.length
            if L < 1e-6: return
            z = d / L; t = Vector((1, 0, 0)) if abs(z.x) < 0.9 else Vector((0, 1, 0))
            x = z.cross(t).normalized(); y = z.cross(x)
            r1 = r if r1 is None else r1
            rows = [[p0 + (x * math.cos(2 * math.pi * k / seg) + y * math.sin(2 * math.pi * k / seg)) * rr for k in range(seg)] for rr, p0 in ((r, p0), (r1, p1))]
            ids = s.grid(rows, mat, closed=True, smooth=smooth)
            if cap:
                s.f(ids[0][::-1], mat, False); s.f(ids[1], mat, False)
        def tube(s, pts, r, mat, seg=10):
            for a, b in zip(pts, pts[1:]): s.cyl(a, b, r, mat, seg, cap=True)
            for p in pts[1:-1]:
                bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=6, radius=r)
                s.bm_add(bm, mat, Matrix.Translation(p))
        def torus(s, c, R, r, mat, seg=48, rseg=10, axis="y"):
            prof = [(R + r * math.cos(2 * math.pi * k / rseg), r * math.sin(2 * math.pi * k / rseg)) for k in range(rseg)] + [(R + r, 0.0)]
            s.lathe(c, prof, mat, seg)
        def obj(s, name, M):
            me = bpy.data.meshes.new(name)
            me.from_pydata(s.V, [], s.F)
            for m in s.mats: me.materials.append(M[m])
            me.polygons.foreach_set("material_index", s.M)
            me.polygons.foreach_set("use_smooth", s.S)
            uvl = me.uv_layers.new(name="UVMap"); k = 0
            flat = []
            for uv in s.UV:
                for u in uv: flat += [u[0], u[1]]
            uvl.data.foreach_set("uv", flat)
            me.validate(); me.update()
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me); bm.free()
            me.set_sharp_from_angle(angle=math.radians(48))
            o = bpy.data.objects.new(name, me)
            return o

    # ------------------------------------------------------------------ materials
    def nodes(name):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial"); m["sc_done"] = True
        return m, nt, out
    def principled(name, color, rough=0.5, metal=0.0, coat=0.0, coat_rough=0.03, emission=None, estr=0.0, spec=0.5):
        m, nt, out = nodes(name)
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = coat_rough
        b.inputs["Specular IOR Level"].default_value = spec
        if emission:
            b.inputs["Emission Color"].default_value = (*emission, 1); b.inputs["Emission Strength"].default_value = estr
        nt.links.new(b.outputs[0], out.inputs[0])
        m.diffuse_color = (*color, 1)
        return m
    def math_(nt, op, a, b=None, clamp=False):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for k, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: nt.links.new(v, n.inputs[k])
        return n.outputs[0]
    def ramp(nt, fac, stops, constant=True):
        r = nt.nodes.new("ShaderNodeValToRGB"); cr = r.color_ramp
        if constant: cr.interpolation = "CONSTANT"
        els = cr.elements
        while len(els) > 1: els.remove(els[-1])
        els[0].position = 0.0; els[0].color = (*stops[0][1], 1)
        for p, c in stops[1:]:
            e = els.new(p); e.color = (*c, 1)
        nt.links.new(fac, r.inputs[0])
        return r.outputs[0]
    def paint(S, F):
        m, nt, out = nodes("veh_paint_" + S["name"])
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        pal = S["palette"]; tot = sum(w for w, _, _ in pal); acc = 0.0; cs = []; ms = []
        for w, c, mt in pal:
            cs.append((acc / tot, c)); ms.append((acc / tot, (mt, mt, mt))); acc += w
        col = ramp(nt, oi.outputs["Random"], cs)
        met = ramp(nt, oi.outputs["Random"], ms)
        mix_ = lambda fac, a, c2: _mix(nt, fac, a, c2)
        tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs[0])
        X, Y, Z = sx.outputs[0], sx.outputs[1], sx.outputs[2]
        AY = math_(nt, "ABSOLUTE", Y)
        for (z0, z1), bc in S.get("bands", []):
            band = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", Z, z0), math_(nt, "LESS_THAN", Z, z1))
            band = math_(nt, "MULTIPLY", band, math_(nt, "GREATER_THAN", AY, S["W"] / 2 * 0.80))
            col = mix_(band, col, bc)
        if S.get("clad"):   # SUV: unpainted black plastic wheel-arch flares and rocker cladding (crisp, in the shader)
            Ra = S["R"] + S.get("arch_gap", 0.075) + 0.065; cm = math_(nt, "LESS_THAN", Z, S["clad"])
            for xa in S["axles"]:
                dx = math_(nt, "SUBTRACT", X, xa); dz = math_(nt, "SUBTRACT", Z, S["R"])
                d2 = math_(nt, "ADD", math_(nt, "MULTIPLY", dx, dx), math_(nt, "MULTIPLY", dz, dz))
                cm = math_(nt, "MAXIMUM", cm, math_(nt, "LESS_THAN", d2, Ra * Ra))
            cm = math_(nt, "MULTIPLY", cm, math_(nt, "GREATER_THAN", AY, S["W"] / 2 * 0.70))
            col = mix_(cm, col, (0.022, 0.022, 0.023)); clad_mask = cm
        # shut lines
        mask = None; hw = 0.0035
        for sm in S.get("seams", []):
            kind, val = sm[0], sm[1]
            if kind == "x":
                d = math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", X, val))
                bx = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", Z, sm[2][0]), math_(nt, "LESS_THAN", Z, sm[2][1]))
                if sm[3] > 0: bx = math_(nt, "MULTIPLY", bx, math_(nt, "GREATER_THAN", AY, sm[3]))
            elif kind == "xt":
                d = math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", X, val))
                bx = math_(nt, "GREATER_THAN", Z, sm[2])
                bx = math_(nt, "MULTIPLY", bx, math_(nt, "LESS_THAN", AY, S["W"] / 2 * 0.9))
            else:  # yt: longitudinal line on the top at |y| = val over an x range
                d = math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", AY, val))
                bx = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", X, sm[2][0]), math_(nt, "LESS_THAN", X, sm[2][1]))
            line = math_(nt, "SUBTRACT", 1.0, math_(nt, "DIVIDE", d, hw), clamp=True)
            line = math_(nt, "MULTIPLY", line, bx)
            mask = line if mask is None else math_(nt, "MAXIMUM", mask, line)
        if mask is not None:
            col = mix_(math_(nt, "MULTIPLY", mask, 0.9), col, (0.004, 0.004, 0.004))
            bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.inputs["Distance"].default_value = 0.002
            bump.invert = True; nt.links.new(mask, bump.inputs["Height"])
            nt.links.new(bump.outputs[0], b.inputs["Normal"]); nt.links.new(bump.outputs[0], b.inputs["Coat Normal"])
        # faint road dust towards the sills, flake via fine noise in roughness
        dust = math_(nt, "SUBTRACT", 1.0, math_(nt, "DIVIDE", Z, 0.55), clamp=True)
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6.0; nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        dust = math_(nt, "MULTIPLY", dust, math_(nt, "ADD", 0.3, nz.outputs[0]))
        col = mix_(math_(nt, "MULTIPLY", dust, 0.5), col, (0.16, 0.14, 0.12))
        nt.links.new(col, b.inputs["Base Color"]); nt.links.new(met, b.inputs["Metallic"])
        b.inputs["Roughness"].default_value = 0.34
        if S.get("clad"):
            nt.links.new(math_(nt, "ADD", 0.34, math_(nt, "MULTIPLY", clad_mask, 0.3)), b.inputs["Roughness"])
            nt.links.new(math_(nt, "SUBTRACT", 1.0, clad_mask), b.inputs["Coat Weight"])
            met2 = math_(nt, "MULTIPLY", met, math_(nt, "SUBTRACT", 1.0, clad_mask)); nt.links.new(met2, b.inputs["Metallic"])
        else: b.inputs["Coat Weight"].default_value = 1.0
        b.inputs["Coat Roughness"].default_value = 0.025
        sh = b.outputs[0]
        if not S.get("bus"):     # lamps, grille, intakes and bumper lips: crisp masks in object space
            NX = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Normal"], NX.inputs[0]); NX = NX.outputs[0]
            hl = S["L"] / 2; belt = F["belt"]
            def band(x0, x1, dz, sgn):
                xa = hl - x0 if sgn > 0 else -hl + x0
                za = belt(xa); zb_ = belt(sgn * (hl - 0.02))
                slope = 0.6 * (zb_ - za) / (x0 - 0.02) * sgn
                zc = math_(nt, "ADD", za, math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", X, xa), slope))
                rel = math_(nt, "SUBTRACT", Z, zc)
                m_ = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", rel, dz[0]), math_(nt, "LESS_THAN", rel, dz[1]))
                m_ = math_(nt, "MULTIPLY", m_, math_(nt, "GREATER_THAN", X, xa) if sgn > 0 else math_(nt, "LESS_THAN", X, xa))
                return m_
            hd, tl = S["head"], S["tail"]
            head = math_(nt, "MULTIPLY", band(hd["x"], 0, hd["dz"], 1), math_(nt, "GREATER_THAN", AY, hd["y"]))
            tail = math_(nt, "MULTIPLY", band(tl["x"], 0, tl["dz"], -1), math_(nt, "GREATER_THAN", AY, tl["y"]))
            def rect(z0, z1, ymax, nmin, sgn=1):
                r_ = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", Z, z0), math_(nt, "LESS_THAN", Z, z1))
                r_ = math_(nt, "MULTIPLY", r_, math_(nt, "LESS_THAN", AY, ymax))
                return math_(nt, "MULTIPLY", r_, math_(nt, "GREATER_THAN", math_(nt, "MULTIPLY", NX, sgn), nmin))
            gr = None
            if S.get("grille"):
                gr = math_(nt, "MAXIMUM", rect(*S["grille"]["z"], S["grille"]["y"], 0.45), rect(*S["intake"]["z"], S["intake"]["y"], 0.45))
            zf = F["zbot"](hl - 0.05); zr = F["zbot"](-hl + 0.05)
            lip = math_(nt, "MAXIMUM", rect(-1, zf + 0.07, 9, 0.35), rect(-1, zr + 0.08, 9, 0.35, -1))
            refl = math_(nt, "MULTIPLY", rect(zr + 0.10, zr + 0.14, S["W"] * 0.45, 0.5, -1), math_(nt, "GREATER_THAN", AY, S["W"] * 0.32))
            tail = math_(nt, "MAXIMUM", tail, refl)
            def over(sh0, fac, sh1):
                mm = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(fac, mm.inputs[0])
                nt.links.new(sh0, mm.inputs[1]); nt.links.new(sh1, mm.inputs[2]); return mm.outputs[0]
            trim = nt.nodes.new("ShaderNodeBsdfPrincipled"); trim.inputs["Base Color"].default_value = (0.018, 0.018, 0.019, 1)
            trim.inputs["Roughness"].default_value = 0.45
            hb_ = math_(nt, "MULTIPLY", band(hd["x"] + 0.015, 0, (hd["dz"][0] - 0.014, hd["dz"][1] + 0.01), 1), math_(nt, "GREATER_THAN", AY, hd["y"] - 0.015))
            lip = math_(nt, "MAXIMUM", lip, hb_)                         # black surround of the headlamp units
            sh = over(sh, lip, trim.outputs[0])
            if gr is not None: sh = over(sh, gr, grille_bsdf(nt, S.get("chrome_grille", False)))
            sh = over(sh, head, lamp_bsdf(nt, False))
            sh = over(sh, tail, lamp_bsdf(nt, True))
        dif = nt.nodes.new("ShaderNodeBsdfDiffuse"); dif.inputs[0].default_value = (0.03, 0.03, 0.032, 1)
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
        nt.links.new(sh, mx.inputs[1]); nt.links.new(dif.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
        m.diffuse_color = (*pal[0][1], 1)
        return m
    def _mix(nt, fac, a, c2):
        n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"
        if isinstance(fac, (int, float)): n.inputs["Factor"].default_value = fac
        else: nt.links.new(fac, n.inputs["Factor"])
        if isinstance(a, tuple): n.inputs[6].default_value = (*a, 1)
        else: nt.links.new(a, n.inputs[6])
        if isinstance(c2, tuple): n.inputs[7].default_value = (*c2, 1)
        else: nt.links.new(c2, n.inputs[7])
        return n.outputs[2]
    def glass(name, tint):
        m, nt, out = nodes(name)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (*tint, 1)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.0
        fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.52
        f2 = math_(nt, "ADD", fr.outputs[0], 0.04, clamp=True)
        mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(f2, mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
        m.diffuse_color = (*[t * 0.3 for t in tint], 1)
        return m
    def tyre(name, tread):
        m, nt, out = nodes(name)
        b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (0.022, 0.022, 0.024, 1)
        b.inputs["Roughness"].default_value = 0.78
        uv = nt.nodes.new("ShaderNodeUVMap"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uv.outputs[0], sx.inputs[0])
        if tread:   # circumferential grooves (v) + lateral sipes (u)
            g = math_(nt, "SINE", math_(nt, "MULTIPLY", sx.outputs[1], 2 * math.pi * 4.0))
            g = math_(nt, "GREATER_THAN", g, 0.75)
            s_ = math_(nt, "SINE", math_(nt, "MULTIPLY", math_(nt, "ADD", sx.outputs[0], math_(nt, "MULTIPLY", sx.outputs[1], 0.01)), 2 * math.pi * 70))
            s_ = math_(nt, "GREATER_THAN", s_, 0.8)
            h = math_(nt, "MAXIMUM", g, s_)
        else:       # sidewall: faint ring lettering band
            h = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", math_(nt, "SINE", math_(nt, "MULTIPLY", sx.outputs[0], 2 * math.pi * 90)), 0.6),
                      math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", sx.outputs[1], 0.30), math_(nt, "LESS_THAN", sx.outputs[1], 0.36)))
        bump = nt.nodes.new("ShaderNodeBump"); bump.invert = True; bump.inputs["Strength"].default_value = 0.8 if tread else 0.3
        bump.inputs["Distance"].default_value = 0.004; nt.links.new(h, bump.inputs["Height"]); nt.links.new(bump.outputs[0], b.inputs["Normal"])
        cc = _mix(nt, math_(nt, "MULTIPLY", h, 0.5), (0.025, 0.025, 0.027), (0.008, 0.008, 0.008)); nt.links.new(cc, b.inputs["Base Color"])
        nt.links.new(b.outputs[0], out.inputs[0]); m.diffuse_color = (0.02, 0.02, 0.02, 1)
        return m
    def grille_mat(name, chrome):
        m, nt, out = nodes(name)
        nt.links.new(grille_bsdf(nt, chrome), out.inputs[0]); m.diffuse_color = (0.01, 0.01, 0.01, 1)
        return m
    def grille_bsdf(nt, chrome):
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs[0])
        a = math_(nt, "GREATER_THAN", math_(nt, "SINE", math_(nt, "MULTIPLY", sx.outputs[2], 2 * math.pi / 0.035)), 0.35)
        c = math_(nt, "GREATER_THAN", math_(nt, "SINE", math_(nt, "MULTIPLY", sx.outputs[1], 2 * math.pi / 0.045)), 0.35)
        h = math_(nt, "MAXIMUM", a, c)
        if chrome:
            cc = _mix(nt, h, (0.004, 0.004, 0.004), (0.85, 0.85, 0.86)); mt = math_(nt, "MULTIPLY", h, 1.0)
            nt.links.new(mt, b.inputs["Metallic"])
        else:
            cc = _mix(nt, h, (0.002, 0.002, 0.002), (0.02, 0.02, 0.022))
        nt.links.new(cc, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.2
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Distance"].default_value = 0.01; nt.links.new(h, bump.inputs["Height"])
        nt.links.new(bump.outputs[0], b.inputs["Normal"])
        return b.outputs[0]
    def lamp_mat(name, red):
        m, nt, out = nodes(name)
        nt.links.new(lamp_bsdf(nt, red), out.inputs[0]); m.diffuse_color = (0.5, 0.02, 0.02, 1) if red else (0.8, 0.8, 0.8, 1)
        return m
    def lamp_bsdf(nt, red):
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 60.0; nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        if red:
            cc = _mix(nt, math_(nt, "MULTIPLY", vor.outputs["Distance"], 0.8), (0.30, 0.004, 0.006), (0.55, 0.02, 0.02))
            b.inputs["Roughness"].default_value = 0.12; b.inputs["Emission Color"].default_value = (1.0, 0.03, 0.02, 1)
            b.inputs["Emission Strength"].default_value = 0.15
        else:  # clear lens over chrome reflectors with dark projector bowls and an LED running-light strip on top
            sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sx.inputs[0])
            ring = math_(nt, "SINE", math_(nt, "MULTIPLY", sx.outputs[1], 2 * math.pi / 0.11))
            ring = math_(nt, "MULTIPLY", math_(nt, "GREATER_THAN", ring, 0.7), 0.6)
            cc = _mix(nt, ring, (0.80, 0.82, 0.84), (0.10, 0.10, 0.11))
            b.inputs["Metallic"].default_value = 0.9; b.inputs["Roughness"].default_value = 0.1
            vor.inputs["Scale"].default_value = 25.0
        nt.links.new(cc, b.inputs["Base Color"]); b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.0
        return b.outputs[0]
    def image_mat(name, img, rough=0.35, emission=0.0):
        m, nt, out = nodes(name)
        b = nt.nodes.new("ShaderNodeBsdfPrincipled"); t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
        nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
        if emission:
            nt.links.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emission
        nt.links.new(b.outputs[0], out.inputs[0])
        return m

    # ------------------------------------------------------------------ textures drawn in python
    GLYPH = {  # 5x7 bitmap font for plates / signs
        "0": "01110100011001110101110011000101110", "1": "00100011000010000100001000010001110",
        "2": "01110100010000100010001000100011111", "3": "11111000100010000010000011000101110",
        "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110",
        "6": "00110010001000011110100011000101110", "7": "11111000010001000100010000100001000",
        "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010001001100",
        "A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110",
        "C": "01110100011000010000100001000101110", "E": "11111100001000011110100001000011111",
        "H": "10001100011000111111100011000110001", "K": "10001100101010011000101001001010001",
        "M": "10001110111010110101100011000110001", "N": "10001110011010110011100011000110001",
        "R": "11110100011000111110101001001010001", "S": "01111100001000001110000010000111110",
        "T": "11111001000010000100001000010000100", "V": "10001100011000110001100010101000100",
        "X": "10001100010101000100010101000110001", "Y": "10001100010101000100001000010000100",
        "D": "11100100101000110001100011001011100", "U": "10001100011000110001100011000101110",
        "Q": "01110100011000110001101011001001101", "L": "10000100001000010000100001000011111",
        "P": "11110100011000111110100001000010000", "W": "10001100011000110101101011010101010",
        "F": "11111100001000011110100001000010000", "G": "01110100011000010111100011000101111",
        "I": "01110001000010000100001000010001110", "O": "01110100011000110001100011000101110",
        "J": "00111000100001000010000101001001100", "Z": "11111000010001000100010001000011111",
        " ": "0" * 35, "-": "00000000000000011111000000000000000",
    }
    import numpy as np
    def text_px(arr, s, x0, y0, sc, col):
        H = arr.shape[0]
        for ci, ch in enumerate(s):
            g = GLYPH.get(ch, GLYPH[" "])
            for r in range(7):
                for c in range(5):
                    if g[r * 5 + c] == "1":
                        ys = H - (y0 + (r + 1) * sc); xs = x0 + (ci * 6 + c) * sc
                        arr[ys:ys + sc, xs:xs + sc, :3] = col
    def plate_image():
        W_, H_ = 512, 256; a = np.ones((H_, W_, 4), np.float32); a[..., :3] = (0.92, 0.92, 0.90)
        a[:6] = a[-6:] = (0.25, 0.25, 0.25, 1); a[:, :6] = a[:, -6:] = (0.25, 0.25, 0.25, 1)
        text_px(a, "MASSACHUSETTS", 60, 14, 4, (0.65, 0.05, 0.05))       # top: state name in red
        text_px(a, "4KT 921", 40, 62, 18, (0.55, 0.03, 0.05))            # registration: dark red
        text_px(a, "THE SPIRIT OF AMERICA", 70, 205, 3, (0.65, 0.05, 0.05))
        im = bpy.data.images.new("veh_ma_plate", W_, H_, alpha=True); im.pixels.foreach_set(a.ravel()); im.pack()
        return im
    def sign_image(text, w_, h_, sc, bg, fg, name):
        a = np.ones((h_, w_, 4), np.float32); a[..., :3] = bg
        tw_ = len(text) * 6 * sc
        text_px(a, text, max(2, (w_ - tw_) // 2), max(1, (h_ - 7 * sc) // 2), sc, fg)
        im = bpy.data.images.new(name, w_, h_, alpha=True); im.pixels.foreach_set(a.ravel()); im.pack()
        return im

    def make_materials(S, F):
        M = {
            "paint": paint(S, F),
            "glass": glass("veh_glass", (0.36, 0.40, 0.40)),
            "glass_dark": glass("veh_glass_privacy", (0.06, 0.065, 0.07)),
            "trim": principled("veh_trim_black", (0.018, 0.018, 0.019), 0.42),
            "black": principled("veh_black_gloss", (0.006, 0.006, 0.006), 0.12, coat=0.6),
            "under": principled("veh_underbody", (0.035, 0.033, 0.03), 0.9),
            "chrome": principled("veh_chrome", (0.90, 0.90, 0.92), 0.06, metal=1.0),
            "rim": principled("veh_rim_alloy", (0.72, 0.73, 0.74), 0.22, metal=1.0, coat=0.5),
            "rim_dark": principled("veh_rim_dark", (0.05, 0.05, 0.055), 0.4, metal=0.6),
            "disc": principled("veh_brake_disc", (0.33, 0.32, 0.31), 0.35, metal=1.0),
            "caliper": principled("veh_caliper", (0.10, 0.10, 0.11), 0.4),
            "tyre": tyre("veh_tyre_side", False), "tread": tyre("veh_tyre_tread", True),
            "head": lamp_mat("veh_headlamp", False), "tail": lamp_mat("veh_taillamp", True),
            "amber": principled("veh_indicator", (0.65, 0.25, 0.01), 0.1, coat=1.0),
            "grille": grille_mat("veh_grille", S.get("chrome_grille", False)),
            "seat": principled("veh_seat", (0.035, 0.034, 0.036), 0.85),
            "dash": principled("veh_dash", (0.02, 0.02, 0.021), 0.6),
            "liner": principled("veh_wheel_liner", (0.012, 0.012, 0.012), 0.95),
            "mirror": principled("veh_mirror_glass", (0.8, 0.8, 0.82), 0.02, metal=1.0),
            "plate": image_mat("veh_plate", plate_image(), 0.3),
            "cover": principled("veh_tonneau", (0.015, 0.015, 0.016), 0.7),
        }
        if S.get("taxi"):
            M["sign"] = image_mat("veh_taxi_sign", sign_image("TAXI", 128, 32, 4, (0.95, 0.85, 0.35), (0.05, 0.05, 0.05), "veh_taxi_sign_img"), 0.3, 1.5)
        if S.get("bus"):
            M["dest"] = image_mat("veh_bus_dest", sign_image("1 HARVARD", 256, 32, 3, (0.01, 0.01, 0.01), (1.0, 0.55, 0.05), "veh_bus_dest_img"), 0.4, 4.0)
            M["seat"] = principled("veh_bus_seat", (0.04, 0.06, 0.12), 0.8)
            M["pole"] = principled("veh_bus_pole", (0.8, 0.6, 0.05), 0.3)
            M["louvre"] = grille_mat("veh_bus_louvre", False)
        return M

    # ------------------------------------------------------------------ body loft
    def rounded(ctrl, radii, ns, nc, ls, lc):
        """Polyline through ctrl with quadratic-Bezier rounded corners; fixed point counts -> loftable sections."""
        n = len(ctrl); A = {}; B = {}
        for i in range(1, n - 1):
            P = ctrl[i]; a = ctrl[i - 1]; b = ctrl[i + 1]
            la = math.hypot(a[0] - P[0], a[1] - P[1]); lb = math.hypot(b[0] - P[0], b[1] - P[1])
            d = min(radii[i], 0.49 * la, 0.49 * lb)
            A[i] = (P[0] + (a[0] - P[0]) * d / la, P[1] + (a[1] - P[1]) * d / la) if la > 1e-9 else P
            B[i] = (P[0] + (b[0] - P[0]) * d / lb, P[1] + (b[1] - P[1]) * d / lb) if lb > 1e-9 else P
        out = []
        for i in range(n - 1):
            s0 = B[i] if i in B else ctrl[i]; s1 = A[i + 1] if (i + 1) in A else ctrl[i + 1]
            for k in range(ns[i]):
                t = k / ns[i]; out.append((s0[0] + (s1[0] - s0[0]) * t, s0[1] + (s1[1] - s0[1]) * t, ls[i]))
            if (i + 1) in A:
                a, P, b = A[i + 1], ctrl[i + 1], B[i + 1]
                for k in range(nc[i + 1]):
                    t = k / nc[i + 1]
                    out.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * P[0] + t * t * b[0],
                                (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * P[1] + t * t * b[1], lc[i + 1]))
        out.append((ctrl[-1][0], ctrl[-1][1], ls[-1]))
        return out

    def build_body(mb, S, F):
        L = S["L"]; W = S["W"]; hl = L / 2; R = S["R"]
        top, belt, bot = F["top"], F["belt"], F["bot"]
        def w(x):
            u = min(abs(x) / hl, 1.0); p = S["pf"] if x > 0 else S["pr"]
            return W / 2 * max(0.0, 1 - u ** p) ** (1 / p)
        F["w"] = w
        Ra = R + S.get("arch_gap", 0.075)
        def zbot(x):
            z = bot(x)
            for xa in S["axles"]:
                dx = abs(x - xa)
                if dx < Ra:
                    s_ = math.sqrt(Ra * Ra - dx * dx)
                    if R - s_ <= z: z = max(z, R + s_)
            return z
        F["zbot"] = zbot
        # stations: cosine spacing (dense at the nose / tail) + dense through the arches + doubled at the arch feet
        N = 130 if not S.get("bus") else 220
        xs = [hl * (0.45 * s + 0.55 * math.sin(math.pi * s / 2)) for s in [-1 + 2 * i / (N - 1) for i in range(N)]]
        for xa in S["axles"]:
            k = -Ra
            while k <= Ra: xs.append(xa + k); k += 0.018
        for g in S["glass"]: xs.append(g)
        for p0, p1 in S.get("pillars", []): xs += [p0, p1]
        xs = sorted(x for x in xs if -hl <= x <= hl)
        ded = [xs[0]]
        for x in xs[1:]:
            if x - ded[-1] > 0.006: ded.append(x)
        xs = ded
        if abs(xs[-1] - hl) > 1e-6: xs.append(hl)
        if abs(xs[0] + hl) > 1e-6: xs.insert(0, -hl)
        for xa in S["axles"]:                      # vertical edge where the arch meets the sill
            for sg in (-1, 1):
                lo, hi = 0.0, Ra
                for _ in range(40):
                    mid = (lo + hi) / 2
                    if zbot(xa + sg * mid) > bot(xa + sg * mid) + 1e-6: lo = mid
                    else: hi = mid
                xs = [x for x in xs if abs(x - (xa + sg * lo)) > 0.006]
                xs += [xa + sg * lo - sg * 0.0008, xa + sg * lo + sg * 0.0008]
        xs.sort()
        ns = [3, 8, 9, 3, 14, 12]; nc = [0, 5, 9, 5, 3, 7]
        ls = ["floor", "side", "side", "shoulder", "gside", "roof", "roof"]
        lc = [None, "floor", "side", "shoulder", "wbase", "rail"]
        rows = []; labs = None; Mh = 0
        cr = S["crown"]
        for x in xs:
            zb = zbot(x); zl = belt(x); zt = top(x); ww = w(x)
            ze = zt - cr; wr = ww * S["tumble"]; ysh = ww * S["sh"]
            zs = zb + 0.5 * (zl - zb)
            ctrl = [(0.0, zb), (ww * 0.965, zb), (ww, zs), (ww * 0.99, zl), (ysh, zl + 0.012), (wr, ze), (0.0, zt)]
            rad = [0, 0.07, 1.0, 0.045, 0.02, S["rail_r"], 0]
            half = rounded(ctrl, rad, ns, nc, ls, lc)
            if labs is None: labs = [h[2] for h in half] + [h[2] for h in half[-2:0:-1]]; Mh = len(half)
            loop = [(x, h[0], h[1]) for h in half] + [(x, -h[0], h[1]) for h in half[-2:0:-1]]
            rows.append(loop)
        nl = len(rows[0])
        def mat(i, j):
            j2 = (j + 1) % nl
            P = [rows[i][j], rows[i + 1][j], rows[i + 1][j2], rows[i][j2]]
            cx = sum(p[0] for p in P) / 4; cy = sum(p[1] for p in P) / 4; cz = sum(p[2] for p in P) / 4
            ux, uy, uz = P[2][0] - P[0][0], P[2][1] - P[0][1], P[2][2] - P[0][2]
            vx, vy, vz = P[3][0] - P[1][0], P[3][1] - P[1][1], P[3][2] - P[1][2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            if ln < 1e-12: nx, ny, nz = 0, 0, 1
            else: nx, ny, nz = nx / ln, ny / ln, nz / ln
            zm = (zbot(cx) + belt(cx)) / 2
            if nx * cx * 0.2 + ny * cy + nz * (cz - zm) < 0: nx, ny, nz = -nx, -ny, -nz
            lab = labs[j] if j < Mh - 1 else labs[j2]
            return classify(S, F, cx, cy, cz, (nx, ny, nz), lab)
        ids = mb.grid(rows, mat, closed=True)
        F["rows"] = rows; F["xs"] = xs
        return ids

    def classify(S, F, x, y, z, n, lab):
        nx, ny, nz = n; ay = abs(y); hl = S["L"] / 2
        zl = F["belt"](x); zt = F["top"](x); ze = zt - S["crown"]; ww = F["w"](x); wr = ww * S["tumble"]
        zb = F["zbot"](x)
        if lab == "floor" and nz < -0.3: return "under"
        if S.get("bus"):
            return classify_bus(S, F, x, y, z, n, lab, zl, ze, ww)
        g0, g1 = S["glass"]
        if lab == "gside" and g0 < x < g1 and zl + 0.03 < z < ze - 0.03 and ze - zl > 0.16 and abs(ny) > 0.35:
            if any(p0 < x < p1 for p0, p1 in S.get("pillars", [])): return "trim"
            if S.get("rear_dark") is not None and x < S["rear_dark"]: return "glass_dark"
            return "glass"
        if lab in ("wbase",) and g0 < x < g1 and ze - zl > 0.16: return "trim"
        # windscreen
        if nx > 0.30 and nz > 0.05 and zl + 0.05 < z < ze - 0.03 and x > 0 and x < S["cowl"] + 0.05 and lab in ("roof", "rail", "gside"):
            if ay < wr - 0.07: return "glass"
            if ay < wr - 0.02: return "trim"
        # rear window / tailgate glass
        if nx < -0.30 and x < 0 and zl + 0.06 < z < ze - 0.05 and lab in ("roof", "rail", "gside", "shoulder") and not S.get("no_rear_glass"):
            if S.get("tonneau") and x < S["tonneau"][1] - 0.2: pass
            elif ay < wr - 0.08: return "glass_dark" if S.get("rear_dark") is not None else "glass"
            elif ay < wr - 0.03: return "trim"
        if S.get("tonneau") and S["tonneau"][0] < x < S["tonneau"][1] and nz > 0.6 and z > zl - 0.05: return "cover"
        if S.get("roof_black") and lab == "roof" and z > ze - 0.01: return "trim"
        return "paint"

    def classify_bus(S, F, x, y, z, n, lab, zl, ze, ww):
        nx, ny, nz = n; ay = abs(y); hl = S["L"] / 2
        if nx > 0.5:   # front: windscreen, destination sign, headlamps, bumper
            if 2.64 < z < 2.95 and ay < 1.05: return "dest"
            if 0.95 < z < 2.62 and ay < ww - 0.08: return "glass"
            if 0.95 < z < 2.94 and ay < ww - 0.02: return "trim"
            if 0.50 < z < 0.80 and ay > 0.78: return "head"
            if z < 0.55: return "trim"
            return "paint"
        if nx < -0.5:
            if 1.0 < z < 2.3 and ay < 0.95: return "louvre"
            if 0.55 < z < 1.6 and ay > 1.0: return "tail"
            if z < 0.58: return "trim"
            return "paint"
        if y < 0 and (4.50 < x < 5.60 or -2.28 < x < -1.07) and 0.40 < z < 2.60 and abs(ny) > 0.5:     # doors (right side)
            if abs(x - 5.05) < 0.03 or abs(x + 1.675) < 0.03: return "trim"
            return "glass" if z > 0.9 else "glass_dark"
        if lab in ("gside", "rail", "wbase", "shoulder") and 1.16 < z < 2.48 and -5.3 < x < 5.55:
            k = (x + 5.3) % 1.46
            if k < 0.09: return "trim"
            return "glass_dark" if x < -3.8 else "glass"
        if lab in ("gside", "rail", "wbase") and 1.10 < z < 2.56: return "trim"
        return "paint"

    # ------------------------------------------------------------------ wheels
    def wheel(mb, S, cx, cy, sgn, rear=False):
        R = S["R"]; tw = S["tw"] * (2.05 if rear and S.get("bus") else 1.0); rr = R * (0.68 if not S.get("bus") else 0.58)
        c = (cx, cy, R)
        prof = [(rr + 0.004, -tw / 2 + 0.02), (rr + 0.03, -tw / 2 - 0.004), (R - 0.06, -tw / 2 - 0.008), (R - 0.022, -tw / 2 + 0.004),
                (R - 0.004, -tw / 2 + 0.025), (R, -tw / 2 + 0.05), (R, tw / 2 - 0.05), (R - 0.004, tw / 2 - 0.025), (R - 0.022, tw / 2 - 0.004),
                (R - 0.06, tw / 2 + 0.008), (rr + 0.03, tw / 2 + 0.004), (rr + 0.004, tw / 2 - 0.02)]
        mb.lathe(c, prof, lambda i, j: "tread" if 4 <= i <= 6 else "tyre", seg=56, sgn=sgn)
        style = S["rim"]
        rimm = "rim"
        # barrel + outer lip
        mb.lathe(c, [(rr + 0.006, -tw / 2 + 0.02), (rr, -tw / 2 + 0.03), (rr - 0.01, tw / 2 - 0.035), (rr + 0.012, tw / 2 - 0.022),
                     (rr + 0.012, tw / 2 - 0.012), (rr - 0.014, tw / 2 - 0.006)], lambda i, j: "rim_dark" if i < 2 else rimm, seg=48, sgn=sgn)
        # back plate (hub / suspension in shadow) + brake disc + caliper
        mb.lathe(c, [(0.0, -tw / 2 + 0.03), (rr - 0.005, -tw / 2 + 0.03)], "liner", seg=24, sgn=sgn)
        if style != "bus":
            dr = rr - 0.035
            mb.lathe(c, [(0.06, 0.0), (dr, 0.0), (dr, 0.022), (0.06, 0.022)], "disc", seg=36, sgn=sgn)
            cal = (cx - sgn * 0 - 0.0 + (-1 if True else 1) * 0.0, cy, R)
            a = math.radians(150)
            mb.rbox((cx + dr * 0.92 * math.cos(a), cy + sgn * 0.03, R + dr * 0.92 * math.sin(a)), (0.07, 0.05, 0.12), "caliper", 0.012, 1,
                    rot=(0, -a + math.pi / 2, 0))
        face = tw / 2 - 0.02
        if style in ("alloy5", "alloy10"):
            ns_ = 5 if style == "alloy5" else 10
            mb.lathe(c, [(0.0, face - 0.005), (0.035, face - 0.004), (0.07, face - 0.012), (0.078, face - 0.03)], lambda i, j: "rim_dark" if i == 0 else rimm, seg=24, sgn=sgn)
            for k in range(ns_):
                a = 2 * math.pi * k / ns_
                for off in ((-0.09, 0.09) if style == "alloy5" else (0.0,)):
                    a2 = a + off * 0.5 * 0.0
                    # spoke: tapered quad tube from hub to rim, dished outward
                    r0, r1 = 0.07, rr - 0.012
                    w0, w1 = (0.028, 0.022) if style == "alloy5" else (0.016, 0.013)
                    ang0 = a + (off * 0.25); ang1 = a + off * 0.45
                    def P(r, ang, dw, dy):
                        ca, sa = math.cos(ang), math.sin(ang)
                        return (cx + r * ca - dw * sa, cy + sgn * dy, R + r * sa + dw * ca)
                    d0o, d1o = face - 0.012, face - 0.006
                    d0i, d1i = d0o - 0.035, d1o - 0.03
                    q = [P(r0, ang0, -w0, d0o), P(r1, ang1, -w1, d1o), P(r1, ang1, w1, d1o), P(r0, ang0, w0, d0o),
                         P(r0, ang0, -w0, d0i), P(r1, ang1, -w1, d1i), P(r1, ang1, w1, d1i), P(r0, ang0, w0, d0i)]
                    ii = [mb.v(p) for p in q]
                    for fc in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (1, 5, 6, 2)):
                        mb.f([ii[t] for t in fc], rimm, False)
        elif style == "steel":      # van: painted steel wheel with plastic trim cap
            mb.lathe(c, [(0.0, face), (0.06, face), (0.09, face - 0.01), (rr * 0.75, face - 0.03), (rr * 0.82, face - 0.012), (rr - 0.01, face - 0.02)],
                     lambda i, j: "rim_dark" if i in (2,) else "rim", seg=40, sgn=sgn)
        elif style == "cover":      # taxi: plastic wheel cover
            mb.lathe(c, [(0.0, face + 0.004), (0.05, face + 0.002), (rr * 0.6, face - 0.006), (rr * 0.66, face - 0.02), (rr * 0.72, face - 0.004), (rr - 0.01, face - 0.016)],
                     lambda i, j: "rim_dark" if i in (2,) else "rim", seg=40, sgn=sgn)
            for k in range(8):
                a = 2 * math.pi * k / 8
                mb.rbox((cx + rr * 0.52 * math.cos(a), cy + sgn * (face - 0.008), R + rr * 0.52 * math.sin(a)), (0.05, 0.012, 0.025), "rim_dark", 0.004, 1, rot=(0, -a, 0))
        else:                        # bus: polished aluminium disc, hub dome, wheel nuts
            dish = -0.03 if not rear else -0.10
            mb.lathe(c, [(0.0, face + 0.04), (0.08, face + 0.03), (0.12, face + dish + 0.01), (0.18, face + dish), (rr - 0.04, face + dish - 0.01), (rr - 0.01, face - 0.01)],
                     "rim", seg=48, sgn=sgn)
            for k in range(10):
                a = 2 * math.pi * k / 10
                mb.cyl((cx + 0.145 * math.cos(a), cy + sgn * (face + dish), R + 0.145 * math.sin(a)), (cx + 0.145 * math.cos(a), cy + sgn * (face + dish + 0.03), R + 0.145 * math.sin(a)), 0.013, "chrome", 6)
            for k in range(8):
                a = 2 * math.pi * (k + 0.5) / 8
                mb.rbox((cx + 0.30 * math.cos(a), cy + sgn * (face + dish - 0.004), R + 0.30 * math.sin(a)), (0.07, 0.01, 0.045), "rim_dark", 0.01, 1, rot=(0, -a, 0))

    # ------------------------------------------------------------------ assembly
    def build(S):
        mb = MB(); F = {"top": pchip(S["top"]), "belt": pchip(S["belt"]), "bot": pchip(S["bot"])}
        build_body(mb, S, F)
        L, W, R, hl = S["L"], S["W"], S["R"], S["L"] / 2
        w = F["w"]; top = F["top"]; belt = F["belt"]; zbot = F["zbot"]
        Ra = R + S.get("arch_gap", 0.075)
        # wheel-well liners and wheels
        for k, xa in enumerate(S["axles"]):
            wl = w(xa) - 0.015
            rows = []
            for a in [math.pi * (-0.05 + 1.1 * t / 24) for t in range(25)]:
                rows.append([(xa + (Ra - 0.01) * math.cos(a), yy, R + (Ra - 0.01) * math.sin(a)) for yy in (-wl, wl)])
            mb.grid(rows, "liner")
            yw = w(xa) - 0.035 - S["tw"] * (2.05 if (k == 1 and S.get("bus")) else 1.0) / 2
            for sg in (1, -1): wheel(mb, S, xa, sg * yw, sg, rear=(k == 1))
            # axle / suspension silhouette between the wheels
            mb.cyl((xa, -yw + 0.1, R), (xa, yw - 0.1, R), 0.05, "under", 10)
        # plates
        zf, zr = S["plate_f"], S["plate_r"]
        if not S.get("bus"):
            for xp, zp, sg in ((hl, zf, 1), (-hl, zr, -1)):
                xp2 = xp + sg * 0.012
                q = [(xp2, -0.153 * sg, zp - 0.076), (xp2, 0.153 * sg, zp - 0.076), (xp2, 0.153 * sg, zp + 0.076), (xp2, -0.153 * sg, zp + 0.076)]
                ii = [mb.v(p) for p in q]; mb.f(ii, "plate", False, [(0, 0), (1, 0), (1, 1), (0, 1)])
                mb.rbox((xp + sg * 0.004, 0, zp), (0.014, 0.33, 0.17), "trim", 0.004, 1)
        else:
            for xp, zp, sg in ((hl, 0.62, 1), (-hl, 0.75, -1)):
                xp2 = xp + sg * 0.012
                q = [(xp2, -0.153 * sg - 0.5, zp - 0.076), (xp2, 0.153 * sg - 0.5, zp - 0.076), (xp2, 0.153 * sg - 0.5, zp + 0.076), (xp2, -0.153 * sg - 0.5, zp + 0.076)]
                ii = [mb.v(p) for p in q]; mb.f(ii, "plate", False, [(0, 0), (1, 0), (1, 1), (0, 1)])
        # mirrors
        xm = S["mirror_x"]; zl = belt(xm)
        for sg in (1, -1):
            yb = w(xm) * 0.97
            if not S.get("bus"):
                mb.rbox((xm, sg * (yb + 0.02), zl + 0.06), (0.10, 0.07, 0.07), "trim", 0.015, 2)
                mb.rbox((xm - 0.03, sg * (yb + 0.13), zl + 0.10), (0.12, 0.20, 0.13), "paint", 0.035, 3, rot=(0, 0, sg * 0.12))
                mb.rbox((xm - 0.091, sg * (yb + 0.13), zl + 0.10), (0.004, 0.17, 0.10), "mirror", 0.0, 1, rot=(0, 0, sg * 0.12))
                mb.rbox((xm + 0.005, sg * (yb + 0.17), zl + 0.065), (0.04, 0.06, 0.012), "amber", 0.004, 1)
            else:
                mb.tube([(hl - 0.05, sg * 1.0, 2.75), (hl + 0.25, sg * 1.25, 2.78), (hl + 0.32, sg * 1.38, 2.45)], 0.022, "trim")
                mb.rbox((hl + 0.30, sg * 1.42, 2.15), (0.10, 0.26, 0.48), "trim", 0.04, 2)
                mb.rbox((hl + 0.245, sg * 1.42, 2.15), (0.004, 0.22, 0.42), "mirror", 0.0, 1)
        # door handles
        for xh in S["handles"]:
            zh = belt(xh) - 0.07
            for sg in (1, -1):
                mb.rbox((xh, sg * (w(xh) * 0.995 + 0.004), zh), (0.15, 0.03, 0.028), "paint", 0.010, 2)
        # minivan sliding-door track
        if S.get("track"):
            x0, x1 = S["track"]
            for sg in (1, -1):
                zt_ = belt((x0 + x1) / 2) - 0.0
                mb.rbox(((x0 + x1) / 2, sg * (w((x0 + x1) / 2) * S["sh"] + 0.0), zt_ + 0.005), (abs(x1 - x0), 0.03, 0.025), "trim", 0.008, 1)
        # wipers
        if S.get("dash"):
            xc = S["cowl"] + 0.02; zc = top(xc) + 0.02
            for yy in (0.32, -0.25):
                mb.rbox((xc - 0.08, yy, zc + 0.04), (0.025, 0.55, 0.012), "trim", 0.004, 1, rot=(0, -0.35, 0.18))
        # roof rails
        if S.get("roof_rails"):
            tmax = max(top(S["glass"][0] + k * 0.02) for k in range(200))
            xs_r = [S["glass"][0] + k * 0.02 for k in range(200) if top(S["glass"][0] + k * 0.02) > tmax - 0.05]
            g0, g1 = xs_r[0] + 0.05, xs_r[-1] - 0.05
            for sg in (1, -1):
                pts = []
                for t in range(9):
                    x = g0 + (g1 - g0) * t / 8
                    pts.append((x, sg * (w(x) * S["tumble"] - 0.06), top(x) - S["crown"] + 0.055))
                mb.tube(pts, 0.016, "trim", 8)
                for x in (g0 + 0.05, g1 - 0.05):
                    mb.rbox((x, sg * (w(x) * S["tumble"] - 0.06), top(x) - S["crown"] + 0.02), (0.10, 0.04, 0.07), "trim", 0.01, 1)
        # taxi roof sign
        if S.get("taxi"):
            xs_ = -0.25; zs_ = top(xs_)
            mb.rbox((xs_, 0, zs_ + 0.02), (0.30, 0.40, 0.04), "trim", 0.01, 1)
            ii = []
            for sg in (1, -1):
                q = [(xs_ + sg * 0.15, -0.38 * sg, zs_ + 0.045), (xs_ + sg * 0.15, 0.38 * sg, zs_ + 0.045),
                     (xs_ + sg * 0.12, 0.36 * sg, zs_ + 0.24), (xs_ + sg * 0.12, -0.36 * sg, zs_ + 0.24)]
                ii.append([mb.v(p) for p in q]); mb.f(ii[-1], "sign", False, [(0, 0), (1, 0), (1, 1), (0, 1)])
            a, b_ = ii
            mb.f([a[3], a[2], b_[3], b_[2]], "sign", False)
            mb.f([a[1], b_[0], b_[3], a[2]], "sign", False); mb.f([b_[1], a[0], a[3], b_[2]], "sign", False)
        # interior: seats with headrests, dashboard, steering wheel, parcel shelf
        if S.get("dash"):
            xd, dd = S["dash"]; zl = belt(xd)
            mb.rbox((xd - dd / 2, 0, zl - 0.06), (dd, w(xd) * 1.75, 0.26), "dash", 0.05, 2)
            sw = (xd - dd - 0.03, 0.37, zl + 0.03); ax = (math.cos(0.45), 0.0, math.sin(0.45))   # steering wheel, column tilted 26 deg
            u_ = (0.0, 1.0, 0.0); v_ = (-ax[2], 0.0, ax[0]); rows = []
            for k in range(9):
                b_ = 2 * math.pi * k / 8; rows.append([])
                for t in range(33):
                    a_ = 2 * math.pi * t / 32; rr_ = 0.18 + 0.018 * math.cos(b_); hh = 0.018 * math.sin(b_)
                    rows[-1].append(tuple(sw[i] + rr_ * (math.cos(a_) * u_[i] + math.sin(a_) * v_[i]) + hh * ax[i] for i in range(3)))
            mb.grid(rows, "dash")
            mb.cyl(sw, (sw[0] + 0.25 * ax[0], sw[1], sw[2] + 0.25 * ax[2]), 0.035, "dash", 10)
        for (xs_, zc) in S.get("seats", []):
            zl = belt(xs_); ww = w(xs_) * 0.85
            for yy in ((-ww * 0.5, ww * 0.5) if xs_ > S["seats"][0][0] - 0.3 else (0.0,)):
                wide = 0.52 if yy != 0.0 else ww * 1.75
                mb.rbox((xs_, yy, zc), (0.52, wide, 0.14), "seat", 0.05, 2)
                hb = min(0.62, top(xs_ - 0.3) - zc - 0.28)
                mb.rbox((xs_ - 0.30, yy, zc + hb / 2 + 0.04), (0.14, wide, hb), "seat", 0.05, 2, rot=(0, -0.22, 0))
                zh = min(zc + hb + 0.15, top(xs_ - 0.40) - S["crown"] - 0.16)
                for yh in ((yy,) if yy != 0.0 else (-ww * 0.6, 0.0, ww * 0.6)):
                    mb.rbox((xs_ - 0.40, yh, zh), (0.10, 0.26, 0.18), "seat", 0.04, 2)
        if S.get("bus"):
            for x in [-4.6 + 0.80 * k for k in range(11)]:
                for yy in (0.78, -0.78):
                    if not (yy < 0 and -2.4 < x < -1.0):
                        mb.rbox((x, yy, 0.85), (0.45, 0.85, 0.10), "seat", 0.03, 1)
                        mb.rbox((x - 0.24, yy, 1.12), (0.08, 0.85, 0.55), "seat", 0.03, 1)
            for x in (-3.8, -2.2, -0.6, 1.0, 2.6):
                for yy in (0.32, -0.32):
                    mb.cyl((x, yy, 0.4), (x, yy, 2.85), 0.018, "pole", 8)
            for x0, x1 in ((-5.0, 1.0), (1.3, 2.2)):
                mb.rbox(((x0 + x1) / 2, 0, 3.18), (x1 - x0, 2.15, 0.34 if x0 < 0 else 0.26), "paint", 0.10, 3)
            mb.rbox((-5.4, 0, 3.12), (0.9, 1.6, 0.22), "trim", 0.04, 2)
            # folded bike rack on the front bumper
            mb.rbox((hl + 0.10, 0, 0.62), (0.10, 1.2, 0.06), "trim", 0.02, 1)
            for yy in (-0.5, 0.5): mb.rbox((hl + 0.14, yy, 0.9), (0.06, 0.06, 0.55), "trim", 0.02, 1)
        o = mb.obj("veh_" + S["name"], make_materials(S, F))
        return o

    # ------------------------------------------------------------------ bicycles
    def bicycle(mb, kind="bike", ox=0.0, oy=0.0, rot=0.0, lean=0.0):
        """Road/hybrid bike (or a Bluebikes share bike) along +X, wheels on the ground at y=oy."""
        cl, sl = math.cos(rot), math.sin(rot)
        def T(p):
            x, y, z = p
            y2 = y * math.cos(lean) - z * math.sin(lean); z2 = y * math.sin(lean) + z * math.cos(lean)
            return (ox + x * cl - y2 * sl, oy + x * sl + y2 * cl, z2)
        blue = kind == "bluebike"
        Rw = 0.33 if not blue else 0.31
        xr, xf = (-0.52, 0.52) if not blue else (-0.55, 0.55)
        fr = "frame"; tr = 0.017 if not blue else 0.024
        def tube(a, b, r=tr, m=fr): mb.cyl(T(a), T(b), r, m, 8)
        for xc in (xr, xf):
            ring = lambda rad, r2, m, seg=40: [mb.cyl(T((xc + rad * math.cos(2 * math.pi * k / seg), 0, Rw + rad * math.sin(2 * math.pi * k / seg))),
                                                       T((xc + rad * math.cos(2 * math.pi * (k + 1) / seg), 0, Rw + rad * math.sin(2 * math.pi * (k + 1) / seg))), r2, m, 6, cap=False) for k in range(seg)]
            ring(Rw - 0.017, 0.017, "btyre")
            ring(Rw - 0.040, 0.009, "brim")
            for k in range(24 if not blue else 32):
                a = 2 * math.pi * k / (24 if not blue else 32); sd = 0.012 if k % 2 else -0.012
                mb.cyl(T((xc, sd, Rw)), T((xc + (Rw - 0.045) * math.cos(a), 0, Rw + (Rw - 0.045) * math.sin(a))), 0.0013, "spoke", 3, cap=False)
            mb.cyl(T((xc, -0.035, Rw)), T((xc, 0.035, Rw)), 0.016, "brim", 10)
        bb = (-0.06, 0, 0.28); st = (-0.22, 0, 0.80); ht = (0.36, 0, 0.82); hb = (0.40, 0, 0.66)
        if blue:
            st = (-0.20, 0, 0.82); ht = (0.38, 0, 0.88); hb = (0.42, 0, 0.66)
            mb.tube([T(hb), T((0.15, 0, 0.36)), T(bb)], 0.026, fr)        # low step-through down tube
            tube(bb, st, 0.022); tube((-0.18, 0, 0.62), hb, 0.022)
        else:
            tube(bb, st); tube(st, ht); tube(bb, hb, 0.02); tube(ht, hb, 0.022)
        for sg in (1, -1):
            tube(bb, (xr, sg * 0.06, Rw), 0.011); tube((-0.20, 0, 0.75), (xr, sg * 0.06, Rw), 0.009)
            tube(hb, (xf, sg * 0.05, Rw), 0.012)
        # seat post + saddle, stem + bars, crank, pedals
        sp = (st[0] - 0.03, 0, st[2] + 0.12); tube(st, sp, 0.013, "metal")
        mb.rbox(T((sp[0], 0, sp[2] + 0.03)), (0.26, 0.15, 0.05), "saddle", 0.025, 2, rot=(0, 0, rot))
        stem = (ht[0] - 0.02, 0, ht[2] + 0.14 if not blue else ht[2] + 0.20); tube(ht, stem, 0.014, "metal")
        if blue:
            mb.cyl(T((stem[0] - 0.12, -0.30, stem[2])), T((stem[0] - 0.12, 0.30, stem[2])), 0.012, "metal", 8)
            mb.cyl(T(stem), T((stem[0] - 0.12, 0, stem[2])), 0.014, "metal", 8)
            mb.rbox(T((xf + 0.05, 0, 0.95)), (0.30, 0.38, 0.14), "frame", 0.03, 2, rot=(0, 0, rot))      # front basket / rack
            for xc in (xr, xf):                                                                     # fenders
                for k in range(10):
                    a0 = math.radians(20 + 14 * k); a1 = math.radians(20 + 14 * (k + 1))
                    if xc == xf: a0, a1 = math.pi - a0, math.pi - a1
                    mb.cyl(T((xc + (Rw + 0.03) * math.cos(a0), 0, Rw + (Rw + 0.03) * math.sin(a0))),
                           T((xc + (Rw + 0.03) * math.cos(a1), 0, Rw + (Rw + 0.03) * math.sin(a1))), 0.03, "white", 6, cap=False)
        else:
            mb.cyl(T((stem[0] + 0.06, -0.22, stem[2])), T((stem[0] + 0.06, 0.22, stem[2])), 0.012, "metal", 8)
            mb.cyl(T(stem), T((stem[0] + 0.06, 0, stem[2])), 0.014, "metal", 8)
            for sg in (1, -1): mb.cyl(T((stem[0] + 0.06, sg * 0.20, stem[2])), T((stem[0] + 0.06, sg * 0.25, stem[2])), 0.016, "saddle", 8)
        mb.cyl(T((bb[0], 0.03, bb[2])), T((bb[0], 0.04, bb[2])), 0.095, "metal", 24)
        for sg, a in ((1, 0.6), (-1, 0.6 + math.pi)):
            pe = (bb[0] + 0.17 * math.cos(a), sg * 0.07, bb[2] + 0.17 * math.sin(a))
            tube((bb[0], sg * 0.06, bb[2]), pe, 0.01, "metal")
            mb.rbox(T((pe[0], sg * 0.11, pe[2])), (0.09, 0.08, 0.02), "saddle", 0.005, 1, rot=(0, 0, rot))
        mb.cyl(T((bb[0], 0.04, bb[2])), T((xr, 0.04, Rw)), 0.006, "metal", 4)

    def bike_mats():
        m, nt, out = nodes("veh_bike_frame")
        b = nt.nodes.new("ShaderNodeBsdfPrincipled"); oi = nt.nodes.new("ShaderNodeObjectInfo")
        cols = [(0.0, (0.02, 0.02, 0.02)), (0.25, (0.55, 0.56, 0.58)), (0.40, (0.05, 0.10, 0.30)), (0.52, (0.40, 0.03, 0.03)),
                (0.62, (0.75, 0.75, 0.72)), (0.74, (0.05, 0.20, 0.10)), (0.82, (0.15, 0.15, 0.16)), (0.92, (0.55, 0.42, 0.20))]
        nt.links.new(ramp(nt, oi.outputs["Random"], cols), b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.3; b.inputs["Metallic"].default_value = 0.3; b.inputs["Coat Weight"].default_value = 0.5
        nt.links.new(b.outputs[0], out.inputs[0])
        return {"frame": m, "btyre": principled("veh_bike_tyre", (0.02, 0.02, 0.02), 0.8), "brim": principled("veh_bike_rim", (0.6, 0.6, 0.62), 0.25, metal=1.0),
                "spoke": principled("veh_bike_spoke", (0.7, 0.7, 0.72), 0.2, metal=1.0), "metal": principled("veh_bike_metal", (0.35, 0.35, 0.36), 0.3, metal=1.0),
                "saddle": principled("veh_bike_saddle", (0.02, 0.018, 0.016), 0.5), "white": principled("veh_bike_white", (0.8, 0.8, 0.8), 0.4),
                "rack": principled("veh_rack_steel", (0.30, 0.31, 0.32), 0.35, metal=0.9),
                "kiosk": principled("veh_bluebikes_kiosk", (0.02, 0.18, 0.45), 0.4), "dock": principled("veh_dock_grey", (0.25, 0.26, 0.27), 0.5)}

    def bluebike_mats():
        M = bike_mats()
        M["frame"] = principled("veh_bluebike_frame", (0.03, 0.22, 0.55), 0.35, coat=0.5)
        return M

    # ------------------------------------------------------------------ save
    def save(name, objs):
        col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
        mn = [1e9] * 3; mx = [-1e9] * 3; polys = 0
        for o in objs:
            col.objects.link(o); polys += len(o.data.polygons)
            for v in o.data.vertices:
                for i in range(3): mn[i] = min(mn[i], v.co[i]); mx[i] = max(mx[i], v.co[i])
        col["height"] = mx[2] - mn[2]; col["zmin"] = mn[2]; col["radius"] = max(mx[0] - mn[0], mx[1] - mn[1]) / 2
        os.makedirs(ASSETS, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ASSETS, name + ".blend"), compress=True)
        print("VEHICLE", name, polys, "polys", [round(v, 2) for v in mn], [round(v, 2) for v in mx], flush=True)

    for kind in kinds:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if kind in KINDS:
            o = build(KINDS[kind]); save("veh_" + kind, [o])
        elif kind in ("bike", "bluebike"):
            mb = MB(); bicycle(mb, kind, lean=math.radians(0.0))
            o = mb.obj("veh_" + kind, bluebike_mats() if kind == "bluebike" else bike_mats()); save("veh_" + kind, [o])
        elif kind == "bikerack":     # Cambridge inverted-U hoops, three in a row, with four bikes locked to them
            mb = MB(); rnd = random.Random(5)
            for k in range(3):
                y = (k - 1) * 0.9
                pts = [(-0.38, y, 0.0), (-0.38, y, 0.70)] + [(-0.38 * math.cos(math.pi * t / 8), y, 0.70 + 0.16 * math.sin(math.pi * t / 8)) for t in range(1, 8)] + [(0.38, y, 0.70), (0.38, y, 0.0)]
                mb.tube(pts, 0.024, "rack", 10)
            M_ = bike_mats(); objs = [mb.obj("veh_bikerack", M_)]
            for k, y in enumerate((-1.25, -0.45, 0.45, 1.27)):      # separate objects: each bike gets its own random colour
                mb = MB(); bicycle(mb, "bike", ox=rnd.uniform(-0.15, 0.15), oy=y, rot=math.pi if k % 2 else 0.0, lean=math.radians(rnd.uniform(-4, 4)))
                objs.append(mb.obj("veh_rack_bike%d" % k, M_))
            save("veh_bikerack", objs)
        elif kind == "bluebikes_station":   # dock row with share bikes + payment kiosk + map panel
            mb = MB(); M_ = bluebike_mats()
            n = 9
            mb.rbox((0, 0, 0.02), (0.6, n * 0.75 + 1.4, 0.04), "dock", 0.01, 1)
            for k in range(n):
                y = (k - (n - 1) / 2) * 0.75
                mb.rbox((0.55, y, 0.42), (0.16, 0.10, 0.84), "dock", 0.03, 2)
                mb.rbox((0.47, y, 0.70), (0.06, 0.08, 0.10), "kiosk", 0.01, 1)
                if k not in (2, 5, 6):
                    bicycle(mb, "bluebike", ox=-0.25, oy=y, rot=0.0)
            yk = (n / 2) * 0.75 + 0.35
            mb.rbox((0.45, yk, 1.05), (0.35, 0.45, 2.1), "kiosk", 0.04, 2)
            mb.rbox((0.45, yk, 2.0), (0.37, 0.47, 0.12), "white", 0.02, 1)
            mb.rbox((0.25, yk, 1.3), (0.02, 0.30, 0.45), "black", 0.005, 1)
            M_["black"] = principled("veh_kiosk_screen", (0.01, 0.01, 0.012), 0.1)
            o = mb.obj("veh_bluebikes_station", M_); save("veh_bluebikes_station", [o])


# ====================================================================== placement (pure python)
def placements(SITE, SITE_DATA=None):
    import sys
    sys.path.insert(0, os.path.join(HERE, "gis")); import region
    return Placer(SITE, SITE_DATA or {}, region).run()


class Placer:
    """Parked cars along the curbs (road side), traffic in the lanes, buses near Harvard Square, cars in the lots, bikes."""
    def __init__(self, SITE, SD, region):
        self.S = SITE; self.SD = SD; self.region = region; self.rnd = random.Random(1973)
        rp = [r for r in SITE["roads"] if r.get("TYPE") == "RD-PAVED"]
        self.road = self._index([ring for r in rp for ring in [r["p"]] + r.get("h", [])])
        isl = [r for r in SITE["roads"] if r.get("TYPE") == "RD-TRAF-ISLAND"] + [b for b in SITE["bridges"]]
        self.isl = self._index([r["p"] for r in isl])
        self.occ = {}; self.out = []
        self.hyd = [(f[1], f[2]) for f in SD.get("furniture", []) if f[0] == "fire_hydrant"]
        self.lamps = [f for f in SD.get("furniture", []) if f[0] == "street_lamp_01"]

    @staticmethod
    def _index(rings, cell=4.0):
        B = {}
        for ring in rings:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                if a[1] == b[1]: continue
                for k in range(int(min(a[1], b[1]) // cell), int(max(a[1], b[1]) // cell) + 1): B.setdefault(k, []).append((a, b))
        return (B, cell)

    @staticmethod
    def _pip(idx, x, y):
        B, cell = idx; c = False
        for a, b in B.get(int(y // cell), ()):
            if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]: c = not c
        return c

    def on_road(self, x, y):
        return self._pip(self.road, x, y) and not self._pip(self.isl, x, y)

    def free(self, x, y, r):
        for gx in range(int((x - r - 8) // 8), int((x + r + 8) // 8) + 1):
            for gy in range(int((y - r - 8) // 8), int((y + r + 8) // 8) + 1):
                for (ox, oy, orr) in self.occ.get((gx, gy), ()):
                    if math.hypot(x - ox, y - oy) < r + orr: return False
        return True

    def take(self, x, y, r):
        k = (int(x // 8), int(y // 8)); self.occ.setdefault(k, []).append((x, y, r))

    def fits(self, kind, x, y, h, inset=0.0):
        """Footprint (as three discs along the axis) on the road, clear of other vehicles."""
        L, W = LENGTH[kind], WIDTH[kind]; c, s = math.cos(h), math.sin(h)
        for u in (-L / 2 + 0.2, L / 2 - 0.2):
            for v in (-W / 2, W / 2):
                if not self.on_road(x + c * u - s * v, y + s * u + c * v): return False
        if not self.region.inside(x, y, 0): return False
        n = max(1, int(L / W)); r = W / 2 + 0.05
        pts = [(x + c * (-L / 2 + W / 2 + (L - W) * i / max(1, n - 1 if n > 1 else 1)), y + s * (-L / 2 + W / 2 + (L - W) * i / max(1, n - 1 if n > 1 else 1))) for i in range(n)] if n > 1 else [(x, y)]
        if not all(self.free(px, py, r) for px, py in pts): return False
        return pts, r

    CAMS = [(-112, -54), (-48, -92), (-15, -72), (62, -8), (-56, -110), (76, -132), (-55, -262), (-80, -230), (-236, -320), (174, -264)]

    def put(self, kind, x, y, h, z=0.0, fp=None):
        if any(math.hypot(x - cx, y - cy) < 7.0 for cx, cy in self.CAMS): return      # keep eye-level camera positions clear
        if fp:
            pts, r = fp
            for px, py in pts: self.take(px, py, r)
        self.out.append(("veh_" + kind, x, y, None, 1.0, h, z))

    def pick(self):
        u = self.rnd.random(); acc = 0.0
        for k, w in CAR_MIX:
            acc += w
            if u < acc: return k
        return "sedan"

    def width_from(self, x, y, nx, ny, maxd=40.0):
        d = 0.5
        while d < maxd and self.on_road(x + nx * d, y + ny * d): d += 0.5
        return d

    def run(self):
        rnd = self.rnd
        try:
            import sys as _s
            in_sc = _s.modules["sc_site"].in_sc
        except Exception:
            in_sc = lambda x, y, pad=0.0: (-90.5 - pad < x < 43.0 + pad and -48.5 - pad < y < 29.0 + pad)
        curbs = [r["p"] for r in self.S["curbs"] if len(r["p"]) >= 2]
        lanes = []
        for ci, P in enumerate(curbs):
            # resample polyline every 0.5 m
            pts = [];  acc = 0.0
            for a, b in zip(P, P[1:]):
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                if L < 1e-6: continue
                k = 0.0
                while k < L: pts.append((a[0] + (b[0] - a[0]) * k / L, a[1] + (b[1] - a[1]) * k / L)); k += 0.5
            pts.append(tuple(P[-1]))
            n = len(pts)
            if n < 30: continue
            if not any(self.region.inside(p[0], p[1], 0) for p in pts[::20]): continue
            i = 14; ok_run = []
            while i < n - 14:
                x, y = pts[i]
                if not self.region.inside(x, y, 3) or in_sc(x, y, 4):
                    i += 4; continue
                ax, ay = pts[i - 8]; bx, by = pts[i + 8]
                tx, ty = bx - ax, by - ay; tl = math.hypot(tx, ty)
                if tl < 1e-6: i += 1; continue
                tx, ty = tx / tl, ty / tl
                # straightness over +-7 m
                cx_, cy_ = pts[i - 14]; dx_, dy_ = pts[i + 14] if i + 14 < n else pts[-1]
                t2x, t2y = x - cx_, y - cy_; t3x, t3y = dx_ - x, dy_ - y
                a1 = math.atan2(t2y, t2x); a2 = math.atan2(t3y, t3x); da = abs((a1 - a2 + math.pi) % (2 * math.pi) - math.pi)
                nx, ny = ty, -tx
                r1 = self.on_road(x + nx * 1.5, y + ny * 1.5); r2 = self.on_road(x - nx * 1.5, y - ny * 1.5)
                if r1 == r2 or da > math.radians(10):
                    i += 2; continue
                if r2: nx, ny = -nx, -ny
                wd = self.width_from(x, y, nx, ny)
                ok_run.append((i, x, y, tx, ty, nx, ny, wd))
                i += 2
            # parked cars: walk the run
            last = -99.0
            for (i, x, y, tx, ty, nx, ny, wd) in ok_run:
                s = i * 0.5
                if s < last: continue
                if wd < 7.5 or wd > 30: continue
                if wd < 9.5 and (int(math.degrees(math.atan2(ny, nx)) + 360) % 360) < 180: continue    # narrow street: parking one side only
                if any(math.hypot(x - hx, y - hy) < 4.0 for hx, hy in self.hyd): last = s + 2; continue
                if rnd.random() > 0.72: last = s + rnd.uniform(4.5, 7.0); continue
                kind = self.pick()
                if rnd.random() < 0.015: kind = "taxi"
                L, W = LENGTH[kind], WIDTH[kind]
                off = W / 2 + rnd.uniform(0.18, 0.38)
                hx, hy = ny, -nx                                     # curb on the driver's right
                h = math.atan2(hy, hx) + rnd.uniform(-0.02, 0.02)
                cx = x + nx * off + tx * 0.0; cy = y + ny * off
                # shift the car centre half a length along the run
                sgn = 1 if (tx * hx + ty * hy) > 0 else -1
                cx += tx * sgn * 0; cy += ty * sgn * 0
                fp = self.fits(kind, cx, cy, h)
                if not fp: last = s + 1.0; continue
                self.put(kind, cx, cy, h, 0.0, fp)
                last = s + L + rnd.uniform(0.9, 2.2)
                if wd > 14: lanes.append((x, y, nx, ny, wd, True))
            for (i, x, y, tx, ty, nx, ny, wd) in ok_run[::6]:
                if 7.0 <= wd <= 30: lanes.append((x, y, nx, ny, wd, False))
        # moving traffic + buses
        nbus = 0
        for (x, y, nx, ny, wd, parked) in lanes:
            two_way = wd >= 12.5
            if not two_way:
                if (int(math.degrees(math.atan2(ny, nx)) + 360) % 360) < 180: continue
                d = wd / 2
            else:
                d = (4.1 if parked else 1.9) if wd > 2 * (4.1 if parked else 1.9) + 1.5 else wd / 4
            hq = -400 < x < -60 and -560 < y < -250
            p = (0.22 if hq else 0.09) * (1.6 if two_way else 1.0)
            if rnd.random() > p: continue
            kind = self.pick()
            if two_way and hq and nbus < 8 and rnd.random() < 0.3: kind = "bus"
            elif rnd.random() < 0.04: kind = "taxi"
            h = math.atan2(-nx, ny)
            cx, cy = x + nx * d, y + ny * d
            fp = self.fits(kind, cx, cy, h)
            if fp:
                self.put(kind, cx, cy, h, 0.0, fp); nbus += kind == "bus"
        # parking lots: rows of stalls along the longest edge
        for r in self.S["parking"]:
            P = r["p"]
            if len(P) < 3 or not self.region.inside(P[0][0], P[0][1], 5) or in_sc(P[0][0], P[0][1], 3): continue
            best = max(zip(P, P[1:] + P[:1]), key=lambda e: math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]))
            ux, uy = best[1][0] - best[0][0], best[1][1] - best[0][1]; ul = math.hypot(ux, uy)
            if ul < 1e-6: continue
            ux, uy = ux / ul, uy / ul; vx, vy = -uy, ux
            us = [(p[0] * ux + p[1] * uy) for p in P]; vs = [(p[0] * vx + p[1] * vy) for p in P]
            def inP(px, py):
                c = False; m = len(P); j = m - 1
                for k in range(m):
                    if (P[k][1] > py) != (P[j][1] > py) and px < (P[j][0] - P[k][0]) * (py - P[k][1]) / (P[j][1] - P[k][1] + 1e-12) + P[k][0]: c = not c
                    j = k
                return c
            v = min(vs) + 2.7; row = 0
            while v < max(vs) - 2.5:
                u = min(us) + 1.4
                while u < max(us) - 1.3:
                    if rnd.random() < 0.75:
                        kind = self.pick(); px, py = ux * u + vx * v, uy * u + vy * v
                        h = math.atan2(vy, vx) + (math.pi if rnd.random() < 0.5 else 0) + rnd.uniform(-0.04, 0.04)
                        L, W = LENGTH[kind], WIDTH[kind]; c_, s_ = math.cos(h), math.sin(h)
                        if all(inP(px + c_ * a - s_ * b, py + s_ * a + c_ * b) for a in (-L / 2, L / 2) for b in (-W / 2, W / 2)) and self.free(px, py, 1.0):
                            self.take(px, py, 1.2); self.out.append(("veh_" + kind, px, py, None, 1.0, h, 0.03))
                    u += 2.7
                row += 1; v += 5.4 if row % 2 else 7.0 + 5.4
        # bikes: locked to some street lamps, racks + a Bluebikes dock on the Science Center plaza
        for f in self.lamps:
            if rnd.random() < 0.12 and self.region.inside(f[1], f[2], 0):
                a = f[5] - math.pi / 2
                self.out.append(("veh_bike", f[1] + math.cos(a) * 0.35, f[2] + math.sin(a) * 0.35, None, 1.0, f[5] + rnd.uniform(-0.1, 0.1), 0.15))
        for (x, y, rot) in [(-60.0, -52.0, 0.0), (-40.0, -50.5, 0.0), (20.0, -52.0, 0.3), (25.0, -40.0, 1.6)]:
            self.out.append(("veh_bikerack", x, y, None, 1.0, rot, 0.08))
        self.out.append(("veh_bluebikes_station", 33.0, -60.0, None, 1.0, 1.57, 0.08))
        cnt = {}
        for o in self.out: cnt[o[0]] = cnt.get(o[0], 0) + 1
        print("VEHICLES", len(self.out), cnt, flush=True)
        return self.out


if __name__ == "__main__":
    import sys
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    _build_libraries(args or list(KINDS) + ["bike", "bluebike", "bikerack", "bluebikes_station"])
