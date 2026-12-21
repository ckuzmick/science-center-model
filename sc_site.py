"""Surroundings of the Science Center, rebuilt from the City of Cambridge GIS basemap (2018 photogrammetry, see gis/):
ground plane classes (road / sidewalk / brick sidewalk / plaza / paths / parking / lawn / tree wells), granite curbs,
walls, iron fences and hedges, every neighbouring building extruded to its surveyed eave/ridge height with real recessed
windows, hipped slate roofs and cornices, the city street-tree inventory, street furniture, near-camera grass and a
procedural far field out to the horizon.  All in the building-local frame (+X building east, +Y building north, metres)."""
import bpy, bmesh, math, random, json, os
from mathutils import Vector, geometry as mgeo
from sc_lib import *

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(HERE, "gis", "site.json")))
LAND = json.load(open(os.path.join(HERE, "gis", "landcover.json")))
SC_BOX = (-90.5, 43.0, -48.5, 29.0)                     # model's own footprint (+ margin): GIS context is skipped inside
FOUNTAIN = (-7.5, -57.5, 9.0)                            # Tanner Fountain centre / radius measured on the 2019 aerial
R_DETAIL = 520.0
import sys as _sys; _sys.path.insert(0, os.path.join(HERE, 'gis')); import region
import importlib as _il
def _plugin(name):                                       # optional detail modules (sc_landmarks, sc_street, ...)
    try: return _il.import_module(name)
    except ImportError as e:
        if e.name != name: raise
        return None
LMK = _plugin("sc_landmarks"); STREET = _plugin("sc_street")
import bldg as BLDG

def _h(s):                                               # stable per-feature hash in [0,1)
    return (sum(ord(c) * (i + 7) for i, c in enumerate(str(s))) * 2654435761 % 2 ** 32) / 2 ** 32

def in_sc(x, y, pad=0.0):
    return SC_BOX[0] - pad < x < SC_BOX[1] + pad and SC_BOX[2] - pad < y < SC_BOX[3] + pad

# ------------------------------------------------------------------ materials
def mat_ctx_glass(name, tint=(0.55, 0.62, 0.62)):
    """Opaque window glass for context buildings: fresnel mirror over a dim interior whose brightness varies per pane."""
    m, nt, out = sc_lib_nt(name); nb = NB(nt)
    geo = nb.n("ShaderNodeNewGeometry")
    vor = nb.n("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 0.55; nb.link(geo.outputs["Position"], vor.inputs["Vector"])
    sep = nb.n("ShaderNodeSeparateColor"); nb.link(vor.outputs["Color"], sep.inputs[0])
    # per-pane tilt of the glass (oil-canning) so reflections break up like real float glass
    vm = nb.n("ShaderNodeVectorMath"); vm.operation = "SUBTRACT"; nb.link(vor.outputs["Color"], vm.inputs[0]); vm.inputs[1].default_value = (0.5, 0.5, 0.5)
    vs = nb.n("ShaderNodeVectorMath"); vs.operation = "SCALE"; nb.link(vm.outputs[0], vs.inputs[0]); vs.inputs["Scale"].default_value = 0.035
    va = nb.n("ShaderNodeVectorMath"); va.operation = "ADD"; nb.link(geo.outputs["Normal"], va.inputs[0]); nb.link(vs.outputs[0], va.inputs[1])
    vn = nb.n("ShaderNodeVectorMath"); vn.operation = "NORMALIZE"; nb.link(va.outputs[0], vn.inputs[0])
    gl = nb.n("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02; nb.link(vn.outputs[0], gl.inputs["Normal"])
    lit = nb.math("SMOOTHSTEP", 0.78, 0.95, sep.outputs[0])            # ~15 % of rooms have lights on / bright blinds
    icol = nb.mixc(lit, (0.012, 0.012, 0.011), (0.30, 0.27, 0.20))
    icol = nb.mixc(nb.math("MULTIPLY", sep.outputs[1], 0.5), icol, (0.06, 0.06, 0.055))
    df = nb.n("ShaderNodeBsdfDiffuse"); nb.link(icol, df.inputs["Color"])
    fr = nb.n("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.52; nb.link(vn.outputs[0], fr.inputs["Normal"])
    k = nb.math("ADD", nb.math("MULTIPLY", fr.outputs[0], 1.4), 0.06, clamp=True)
    gl.inputs["Color"].default_value = (*tint, 1)
    mx = nb.n("ShaderNodeMixShader"); nb.link(k, mx.inputs[0]); nb.link(df.outputs[0], mx.inputs[1]); nb.link(gl.outputs[0], mx.inputs[2])
    nb.link(mx.outputs[0], out.inputs[0])
    return m

def sc_lib_nt(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")

def mat_fence(name):
    """Black wrought-iron picket fence on a single quad: pickets + rails from the UV (u along fence, v height), rest transparent."""
    m, nt, out = sc_lib_nt(name); nb = NB(nt)
    uvv, u, v = nb.uv()
    pick = nb.math("LESS_THAN", nb.math("FRACT", nb.math("DIVIDE", u, 0.14)), 0.22)
    rail = nb.math("MAXIMUM", nb.math("LESS_THAN", nb.math("ABSOLUTE", nb.math("SUBTRACT", v, 0.12)), 0.03),
                   nb.math("LESS_THAN", nb.math("ABSOLUTE", nb.math("SUBTRACT", v, 1.28)), 0.03))
    post = nb.math("LESS_THAN", nb.math("FRACT", nb.math("DIVIDE", u, 2.4)), 0.05)
    mask = nb.math("MAXIMUM", nb.math("MAXIMUM", pick, rail), post)
    bs = nb.n("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (0.012, 0.012, 0.012, 1)
    bs.inputs["Roughness"].default_value = 0.45; bs.inputs["Metallic"].default_value = 0.6
    tr = nb.n("ShaderNodeBsdfTransparent")
    mx = nb.n("ShaderNodeMixShader"); nb.link(mask, mx.inputs[0]); nb.link(tr.outputs[0], mx.inputs[1]); nb.link(bs.outputs[0], mx.inputs[2])
    nb.link(mx.outputs[0], out.inputs[0])
    return m

def mat_far(name, color):
    """Cheap facade for the far field: tinted brick with a dark window grid (never seen closer than ~500 m)."""
    m, nt, out = sc_lib_nt(name); nb = NB(nt)
    uvv, u, v = nb.uv(); ob = nb.obj()
    wu = nb.math("LESS_THAN", nb.math("FRACT", nb.math("DIVIDE", u, 3.0)), 0.45)
    wv = nb.math("LESS_THAN", nb.math("FRACT", nb.math("DIVIDE", nb.math("SUBTRACT", v, 1.0), 3.4)), 0.55)
    win = nb.math("MULTIPLY", wu, wv)
    big = nb.noise(ob, 0.02, 3)
    col = nb.mixc(nb.math("MULTIPLY", big, 0.6), color, tuple(c * 0.6 for c in color))
    col = nb.mixc(win, col, (0.03, 0.035, 0.04))
    bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(col, bs.inputs["Base Color"])
    nb.link(nb.math("SUBTRACT", 0.85, nb.math("MULTIPLY", win, 0.75)), bs.inputs["Roughness"])
    nb.link(bs.outputs[0], out.inputs[0])
    return m

def mat_water(name):
    """River water: dark green-brown body, glassy surface with wind ripples at two scales (fresnel reflection of the sky)."""
    m, nt, out = sc_lib_nt(name); nb = NB(nt)
    ob = nb.obj()
    w1 = nb.noise(ob, 0.35, 4, 0.6, sx=1.0, sy=3.0); w2 = nb.noise(ob, 3.0, 3, 0.5, sx=1.0, sy=2.0)
    h = nb.math("ADD", w1, nb.math("MULTIPLY", w2, 0.35))
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.08; bp.inputs["Strength"].default_value = 0.35
    nb.link(h, bp.inputs["Height"])
    bs = nb.n("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (0.012, 0.02, 0.016, 1)
    bs.inputs["Roughness"].default_value = 0.04; bs.inputs["IOR"].default_value = 1.33
    nb.link(bp.outputs[0], bs.inputs["Normal"]); nb.link(bs.outputs[0], out.inputs[0])
    return m

BRICK = (0.235, 0.085, 0.055)
def materials(M):
    M.update({
        "c_brick1": mat_pbr("Ctx_Brick_Harvard", "red_brick_03", 1.4, BRICK, sat=1.0, streak=0.25, ao=0.45, ao_dist=0.5, mottle=0.18, nstrength=1.2, rot2=0.0),
        "c_brick2": mat_pbr("Ctx_Brick_Dark", "red_brick_03", 1.4, (0.17, 0.065, 0.045), sat=1.0, streak=0.3, ao=0.45, ao_dist=0.5, mottle=0.2, nstrength=1.2, rot2=0.0),
        "c_brick3": mat_pbr("Ctx_Brick_Orange", "brick_wall_02", 1.8, (0.30, 0.13, 0.075), sat=1.1, streak=0.25, ao=0.45, ao_dist=0.5, mottle=0.15, nstrength=1.2, rot2=0.0),
        "c_clap0": mat_pbr("Ctx_Clapboard_Cream", "painted_plaster_wall", 2.0, (0.58, 0.53, 0.40), sat=0.4, joint_v=0.17, joint_w=0.012, streak=0.2, ao=0.4, mottle=0.08, rot2=0.0),
        "c_clap1": mat_pbr("Ctx_Clapboard_Blue", "painted_plaster_wall", 2.0, (0.25, 0.32, 0.37), sat=0.4, joint_v=0.17, joint_w=0.012, streak=0.2, ao=0.4, mottle=0.08, rot2=0.0),
        "c_clap2": mat_pbr("Ctx_Clapboard_Sage", "painted_plaster_wall", 2.0, (0.33, 0.36, 0.27), sat=0.4, joint_v=0.17, joint_w=0.012, streak=0.2, ao=0.4, mottle=0.08, rot2=0.0),
        "c_clap3": mat_pbr("Ctx_Clapboard_White", "painted_plaster_wall", 2.0, (0.66, 0.65, 0.61), sat=0.3, joint_v=0.17, joint_w=0.012, streak=0.2, ao=0.4, mottle=0.06, rot2=0.0),
        "c_modern": mat_pbr("Ctx_Precast_Modern", "concrete_floor_worn_001", 3.0, (0.50, 0.49, 0.46), sat=0.3, nstrength=0.4, rough_min=0.5, joint_u=1.52, joint_v=3.8, streak=0.4, ao=0.5, mottle=0.12),
        "c_lime": mat_pbr("Ctx_Limestone_Trim", "white_plaster_02", 1.5, (0.56, 0.53, 0.47), sat=0.5, streak=0.35, ao=0.5, ao_dist=0.3, mottle=0.1),
        "c_trim": mat_paint("Ctx_Window_Trim_White", (0.70, 0.69, 0.65), rough=0.4, dirt=0.15),
        "c_glass": mat_ctx_glass("Ctx_Window_Glass"),
        "c_slate": mat_pbr("Ctx_Roof_Slate", "roof_slates_02", 2.2, (0.11, 0.105, 0.115), sat=0.4, mottle=0.35, stains=0.3, stain_size=9.0, nstrength=1.3, rough_min=0.45, rot2=0.0),
        "c_roofflat": mat_pbr("Ctx_Roof_Flat", "concrete_floor_worn_001", 3.0, (0.36, 0.36, 0.35), sat=0.2, stains=0.55, stain_size=14.0, seams=0.4, mottle=0.15, ao=0.6, ao_dist=1.0),
        "c_far0": mat_far("Far_Brick", (0.18, 0.08, 0.055)),
        "c_far1": mat_far("Far_Light", (0.45, 0.43, 0.38)),
        "c_far2": mat_far("Far_Clapboard", (0.42, 0.42, 0.38)),
        "g_asphalt": mat_pbr("Road_Asphalt", "asphalt_02", 4.0, (0.062, 0.062, 0.066), sat=0.4, mottle=0.25, stains=0.35, stain_size=18.0, stain_color=(0.03, 0.03, 0.03), rough_min=0.55),
        "g_conc": mat_pbr("Sidewalk_Concrete", "concrete_pavement", 1.8, (0.30, 0.29, 0.27), sat=0.25, joint_u=1.52, joint_v=1.52, joint_w=0.01, stains=0.35, stain_size=7.0, mottle=0.15, ao=0.5, ao_dist=0.6),
        "g_brick": mat_pbr("Sidewalk_Brick", "brick_pavement_02", 1.6, (0.20, 0.085, 0.06), sat=1.0, stains=0.35, stain_size=6.0, stain_color=(0.06, 0.04, 0.035), mottle=0.2, ao=0.5, ao_dist=0.6, nstrength=1.4, rot2=0.0),
        "g_plaza": mat_pbr("Plaza_Pavers", "rectangular_paving", 2.6, (0.34, 0.33, 0.31), sat=0.3, stains=0.3, stain_size=11.0, mottle=0.14, ao=0.45, ao_dist=0.8, rot2=0.0),
        "g_path": mat_pbr("Yard_Path_Stonedust", "gravel_road", 3.0, (0.25, 0.21, 0.16), sat=0.7, mottle=0.2, stains=0.25, stain_size=8.0),
        "g_paved": mat_pbr("Footpath_Asphalt", "asphalt_02", 3.0, (0.11, 0.105, 0.10), sat=0.4, mottle=0.2, stains=0.3, stain_size=10.0, rough_min=0.6),
        "g_mulch": mat_pbr("Tree_Well_Mulch", "brown_mud_leaves_01", 1.4, (0.07, 0.045, 0.028), sat=0.9, mottle=0.2, nstrength=1.5),
        "g_patio": mat_pbr("Patio_Tiles", "concrete_tiles", 1.6, (0.27, 0.25, 0.22), sat=0.5, stains=0.3, stain_size=6.0, mottle=0.15, ao=0.5, rot2=0.0),
        "g_curb": mat_pbr("Granite_Curb", "granite_tile", 1.0, (0.30, 0.30, 0.29), sat=0.3, streak=0.2, mottle=0.15, ao=0.4, ao_dist=0.3),
        "g_hedge": mat_pbr("Hedge", "leafy_grass", 0.9, (0.025, 0.055, 0.018), sat=1.0, mottle=0.35, nstrength=3.0, rough_min=0.6),
        "g_fence": mat_fence("Iron_Fence"),
        "g_far": mat_pbr("Far_Ground", "aerial_asphalt_01", 30.0, (0.06, 0.075, 0.045), sat=0.6, mottle=0.4, stains=0.5, stain_size=120.0, stain_color=(0.03, 0.05, 0.02)),
        "g_stripe": mat_flat("Road_Paint", (0.62, 0.60, 0.52), 0.6),
        "c_white": mat_pbr("Painted_Wood_White", "painted_plaster_wall", 2.0, (0.70, 0.69, 0.65), sat=0.2, streak=0.25, ao=0.4, mottle=0.06, rot2=0.0),
        "c_shutter0": mat_paint("Shutter_Black", (0.02, 0.022, 0.02), rough=0.45, dirt=0.1),
        "c_shutter1": mat_paint("Shutter_Green", (0.02, 0.05, 0.03), rough=0.45, dirt=0.1),
        "c_door": mat_paint("Door_Black_Gloss", (0.012, 0.012, 0.012), rough=0.25, dirt=0.05),
        "c_terracotta": mat_flat("Chimney_Pot", (0.30, 0.10, 0.05), 0.8),
        "c_copper": mat_pbr("Copper_Patina", "rust_coarse_01", 2.0, (0.13, 0.26, 0.20), sat=0.4, mottle=0.3, streak=0.4, rough_min=0.45),
        "c_dome_blue": mat_paint("Cupola_Blue", (0.05, 0.13, 0.26), rough=0.35, metallic=0.3, dirt=0.15),
        "c_dome_red": mat_paint("Cupola_Red", (0.30, 0.04, 0.03), rough=0.35, metallic=0.2, dirt=0.15),
        "c_gold": mat_paint("Gilded", (0.80, 0.55, 0.20), rough=0.25, metallic=1.0, dirt=0.05),
        "c_clock": mat_flat("Clock_Face", (0.75, 0.74, 0.70), 0.5),
        "c_slate_poly": mat_pbr("Slate_Polychrome", "roof_slates_02", 2.2, (0.16, 0.09, 0.08), sat=0.6, joint_v=1.6, joint_w=0.5, mottle=0.3, nstrength=1.3, rot2=0.0),
        "c_tile_red": mat_pbr("Roof_Tile_Red", "roof_slates_02", 2.2, (0.20, 0.065, 0.04), sat=0.7, mottle=0.25, nstrength=1.3, rot2=0.0),
        "c_lampshop": mat_flat("Shop_Light", (1.0, 0.85, 0.62), 0.5, emission=2.5),
        "c_awn0": mat_paint("Awning_Crimson", (0.22, 0.02, 0.02), rough=0.8, dirt=0.2),
        "c_awn1": mat_paint("Awning_Green", (0.02, 0.09, 0.05), rough=0.8, dirt=0.2),
        "c_awn2": mat_paint("Awning_Navy", (0.02, 0.03, 0.09), rough=0.8, dirt=0.2),
        "c_awn3": mat_paint("Awning_Black", (0.015, 0.015, 0.015), rough=0.8, dirt=0.2),
        "water": mat_water("Charles_River"),
    })

# ------------------------------------------------------------------ geometry helpers
def cap(B, m, outer, holes, z):
    loops = [[Vector((p[0], p[1], z)) for p in outer]] + [[Vector((p[0], p[1], z)) for p in h] for h in holes]
    flat = [v for l in loops for v in l]
    try: tris = mgeo.tessellate_polygon(loops)
    except Exception: return
    for t in tris:
        B.poly(m, [tuple(flat[i]) for i in t])

def ring_walls(B, m, ring, z0, z1, closed=True):
    n = len(ring)
    for i in range(n if closed else n - 1):
        a, b = ring[i], ring[(i + 1) % n]
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.02: continue
        B.poly(m, [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)])

def slab(B, m, rec, z, side=None):
    cap(B, m, rec["p"], rec.get("h", []), z)
    for r in [rec["p"]] + rec.get("h", []): ring_walls(B, side or m, r, z - 0.25, z)

def simplify(P, tol=0.35):
    """Drop near-duplicate and near-collinear vertices so facades get long clean walls."""
    out = []
    for p in P:
        if out and math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) < 0.5: continue
        out.append(p)
    if len(out) > 2 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) < 0.5: out.pop()
    changed = True
    while changed and len(out) > 3:
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            ab = Vector((b[0] - a[0], b[1] - a[1])); bc = Vector((c[0] - b[0], c[1] - b[1]))
            if ab.length < 1e-6 or bc.length < 1e-6: out.pop(i); changed = True; break
            cross = abs(ab.x * bc.y - ab.y * bc.x) / (ab.length + bc.length)
            if cross < tol * 0.25 and ab.dot(bc) > 0: out.pop(i); changed = True; break
    return out

def area(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))

# ------------------------------------------------------------------ ground
WATER_Z = -1.6                                           # Charles River surface (basin level) below the street grid

def ground(B):
    """Road surface across the surveyed region, far ground outside, lawns, hardscape slabs, curbs, the river and its bridges."""
    hull = region.outline()
    B.poly("g_asphalt", [(x, y, 0.0) for x, y in hull])
    outer = [(4500 * math.cos(2 * math.pi * i / 64), 4500 * math.sin(2 * math.pi * i / 64)) for i in range(64)]
    cap(B, "g_far", outer, [hull[::-1]], -0.01)
    for (x0, x1, y0, y1) in LAND["lawn"]:
        if in_sc((x0 + x1) / 2, (y0 + y1) / 2, -1.0) and x1 - x0 < 60: continue
        B.poly("lawn", [(x0, y0, 0.10), (x1, y0, 0.10), (x1, y1, 0.10), (x0, y1, 0.10)])
    LV = {"parking": ("g_asphalt", 0.03), "impervious": ("g_patio", 0.13), "footpaths": ("g_paved", 0.12), "plazas": ("g_plaza", 0.08),
          "sidewalks": ("g_conc", 0.15), "stairs": ("g_conc", 0.35), "roads": ("g_conc", 0.15)}
    for key in ("parking", "impervious", "footpaths", "plazas", "sidewalks", "roads", "stairs"):
        for r in SITE[key]:
            t = r.get("TYPE", "")
            if t == "RD-PAVED": continue                                 # the road surface itself = the base plane
            if all(in_sc(p[0], p[1], -2.0) for p in r["p"]): continue      # only drop features wholly under the modelled building
            m, z = LV[key]
            if t == "SW-BRICK": m = "g_brick"
            elif t == "SW-BITMINOUS": m = "g_paved"
            elif t == "TREE-WELL": m, z = "g_mulch", 0.13
            elif t == "UNPAVED": m = "g_path"
            elif t == "PATIO": m = "g_patio"
            elif t == "RD-TRAF-ISLAND": m = "g_conc"
            elif t == "RD-BRIDGE": m, z = "g_asphalt", 0.02
            slab(B, m, r, z, "g_curb" if key in ("sidewalks", "roads") else None)
    for r in SITE["curbs"]:                                              # granite curbs, top flush with the sidewalk
        P = r["p"]
        for a, b in zip(P, P[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.05 or in_sc(a[0], a[1], -3): continue
            B.beam("g_curb", (a[0], a[1], 0.08), (b[0], b[1], 0.08), 0.16, 0.16)
    fx, fy, fr = FOUNTAIN                                                # Tanner Fountain disc (boulders placed as assets)
    B.cyl("g_paved", fx, fy, fr, 0.0, 0.11, seg=72)
    for r in SITE["water"]:                                              # the Charles: water surface + granite river wall
        if r.get("TYPE") not in ("WATER", "POND"): continue
        P = [p for p in r["p"]]
        cap(B, "water", P, r.get("h", []), WATER_Z)
        for ring in [P] + r.get("h", []):
            for a, b in zip(ring, ring[1:] + ring[:1]):
                if region.inside(a[0], a[1], -60): B.poly("g_curb", [(a[0], a[1], WATER_Z - 1.0), (b[0], b[1], WATER_Z - 1.0), (b[0], b[1], 0.1), (a[0], a[1], 0.1)])
    for r in SITE["bridges"]:                                            # Anderson / Weeks / Western Ave bridges: deck, brick spandrels, parapets
        if r.get("TYPE") != "RIVER BRIDGE": continue
        P = r["p"]
        cap(B, "g_conc", P, [], 0.18)
        for a, b in zip(P, P[1:] + P[:1]):
            Fr, L = Frame.between(a, b)
            if L < 0.3: continue
            B.poly("c_brick3", [Fr.p(0, 0, WATER_Z - 0.5), Fr.p(L, 0, WATER_Z - 0.5), Fr.p(L, 0, 0.18), Fr.p(0, 0, 0.18)])
            B.fbox("c_brick3", Fr, 0, L, -0.45, 0.0, 0.18, 1.15); B.fbox("c_lime", Fr, 0, L, -0.5, 0.05, 1.15, 1.27)

def walls_fences(B):
    for r in SITE["walls"]:
        P = r["p"]; w = max(0.3, min(0.7, r.get("Width") or 0.45)); h = 0.75 if r.get("TYPE") == "RETWALL" else 1.35
        for a, b in zip(P, P[1:]):
            if math.hypot(b[0] - a[0], b[1] - a[1]) < 0.05 or in_sc(a[0], a[1]): continue
            B.beam("c_brick2", (a[0], a[1], h / 2), (b[0], b[1], h / 2), w, h)
            B.beam("g_curb", (a[0], a[1], h + 0.05), (b[0], b[1], h + 0.05), w + 0.08, 0.1)
    for r in SITE["fences"]:
        P = r["p"]
        for a, b in zip(P, P[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 0.05 or in_sc(a[0], a[1]): continue
            if r.get("TYPE") == "HEDGE":
                hh = 1.1 + 0.4 * _h((a, b))
                B.beam("g_hedge", (a[0], a[1], hh / 2), (b[0], b[1], hh / 2), 0.9, hh)
            else:
                Fr, L = Frame.between(a, b)
                B.poly("g_fence", [Fr.p(0, 0, 0.1), Fr.p(L, 0, 0.1), Fr.p(L, 0, 1.45), Fr.p(0, 0, 1.45)],
                       [(0, 0), (L, 0), (L, 1.35), (0, 1.35)])

# ------------------------------------------------------------------ context buildings
STYLES = {   # bay, window w, window h, ground-floor h, floor h, sill
    "brick": (2.9, 1.15, 2.05, 4.2, 3.7, 0.85),
    "house": (2.2, 0.85, 1.5, 3.0, 3.0, 0.8),
    "modern": (1.6, 1.32, 1.85, 4.5, 3.8, 0.9),
    "gothic": (4.2, 1.5, 5.2, 7.5, 6.0, 1.6),
}
SHOP_ZONES = []          # (x0, x1, y0, y1): ground floors become shopfronts (Harvard Square, Mass Ave) - filled in below
LANDMARKS = {}           # BldgID -> overrides, see end of file

def opening(B, F, a, b, zb, zt, wall, detail, style):
    d = 0.2 if style != "modern" else 0.12
    for s_ in (a, b):                                                    # reveals
        B.poly(wall, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime" if style != "house" else wall, [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    if style == "gothic":                                                # lancet: pointed head in a stone surround
        m_, h_ = (a + b) / 2, (b - a) * 0.75
        B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(m_, -d, zt + h_), F.p(a, -d, zt)])
        B.poly("c_lime", [F.p(a - 0.15, 0.03, zt), F.p(a, 0.03, zt), F.p(m_, 0.03, zt + h_), F.p(b, 0.03, zt), F.p(b + 0.15, 0.03, zt), F.p(m_, 0.03, zt + h_ + 0.25)])
        B.fbox("c_lime", F, m_ - 0.05, m_ + 0.05, -d, -d + 0.06, zb, zt + h_ * 0.8)            # mullion
        B.fbox("c_lime", F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.12, zb)
        return
    B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(a, -d, zt)])
    if not detail: return
    fm = "c_trim" if style != "modern" else "alu"
    t = 0.06
    B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zb, zb + t); B.fbox(fm, F, a, b, -d - 0.01, -d + 0.05, zt - t, zt)
    B.fbox(fm, F, a, a + t, -d - 0.01, -d + 0.05, zb, zt); B.fbox(fm, F, b - t, b, -d - 0.01, -d + 0.05, zb, zt)
    if style in ("brick", "house"):                                     # double-hung sash: meeting rail + muntin
        zm = (zb + zt) / 2
        B.fbox(fm, F, a, b, -d, -d + 0.04, zm - 0.03, zm + 0.03)
        B.fbox(fm, F, (a + b) / 2 - 0.018, (a + b) / 2 + 0.018, -d, -d + 0.03, zb, zt)
        if style == "brick":
            B.fbox("c_lime", F, a - 0.08, b + 0.08, -0.02, 0.06, zb - 0.09, zb)            # stone sill
            B.fbox("c_lime", F, a - 0.12, b + 0.12, -0.01, 0.02, zt, zt + 0.28)            # flat stone lintel
        else:
            B.fbox(fm, F, a - 0.07, b + 0.07, 0.0, 0.05, zb - 0.06, zb)
            B.fbox(fm, F, a - 0.07, b + 0.07, 0.0, 0.04, zt, zt + 0.14)
            if _h((round(a, 1), zb)) < 0.5:                              # louvred shutters, painted per house
                sh = "c_shutter0" if _h(round(F.o[0], 1)) < 0.5 else "c_shutter1"
                B.fbox(sh, F, a - 0.44, a - 0.06, 0.0, 0.035, zb, zt); B.fbox(sh, F, b + 0.06, b + 0.44, 0.0, 0.035, zb, zt)

def shopfront(B, F, L, wall, rnd):
    """Harvard Square ground floor: big display glazing between brick piers, signboard and a canvas awning per bay."""
    zt = 3.6; n = max(1, int(L // 5.5)); st = L / n
    B.poly(wall, [F.p(0, 0, zt), F.p(L, 0, zt), F.p(L, 0, zt + 0.6), F.p(0, 0, zt + 0.6)])
    for i in range(n):
        a, b = i * st + 0.45, (i + 1) * st - 0.45
        B.fbox(wall, F, i * st, a, -0.3, 0.0, 0.0, zt); B.fbox(wall, F, b, (i + 1) * st, -0.3, 0.0, 0.0, zt)
        B.poly("c_glass", [F.p(a, -0.3, 0.45), F.p(b, -0.3, 0.45), F.p(b, -0.3, zt - 0.7), F.p(a, -0.3, zt - 0.7)])
        B.fbox("c_trim", F, a, b, -0.32, -0.25, 0.0, 0.45)                                      # stall riser
        B.fbox("louver", F, a, b, -0.3, -0.24, zt - 0.7, zt)                                     # signboard
        aw = "c_awn%d" % int(rnd.random() * 4)
        B.hexa(aw, [F.p(a, 0.0, zt - 0.05), F.p(b, 0.0, zt - 0.05), F.p(b, 1.3, zt - 0.75), F.p(a, 1.3, zt - 0.75),
                     F.p(a, 0.0, zt), F.p(b, 0.0, zt), F.p(b, 1.3, zt - 0.7), F.p(a, 1.3, zt - 0.7)]) if rnd.random() < 0.7 else None
        B.poly("c_lampshop", [F.p(a + 0.3, -0.5, zt - 0.72), F.p(b - 0.3, -0.5, zt - 0.72), F.p(b - 0.3, -0.9, zt - 0.72), F.p(a + 0.3, -0.9, zt - 0.72)])
    return zt + 0.6

def facade(B, F, L, He, wall, style, rnd, detail=True, z_start=0.0, entrance=False):
    bay, ww, wh, fg, fh, sill = STYLES[style]
    if L < 2.4 or He - z_start < 2.6:
        B.poly(wall, [F.p(0, 0, z_start), F.p(L, 0, z_start), F.p(L, 0, He), F.p(0, 0, He)]); return
    rows = []; z = z_start; k = 0 if z_start == 0 else 1
    while True:
        h = fg if k == 0 else fh
        if z + min(h, wh + sill + 0.3) > He - 0.2: break
        zb = z + (sill if k else max(sill, 0.7)); zt = min(zb + (wh + (0.35 if k == 0 and style not in ("house", "gothic") else 0)), z + h - 0.35, He - (1.2 if style == "gothic" else 0.4))
        if zt - zb > 0.8: rows.append((zb, zt))
        z += h; k += 1
    n = int((L - 0.9) // bay)
    if n < 1 or not rows:
        B.poly(wall, [F.p(0, 0, z_start), F.p(L, 0, z_start), F.p(L, 0, He), F.p(0, 0, He)]); return
    margin = (L - n * bay) / 2
    skip = set(i for i in range(n) if rnd.random() < (0.08 if style not in ("modern", "gothic") else 0.0))
    door = n // 2 if (entrance and z_start == 0 and style in ("brick", "house") and n >= 3) else None
    if door is not None: skip.add(door)
    cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2) for i in range(n) if i not in skip]
    if style == "modern": cols = [(margin + i * bay + 0.14, margin + (i + 1) * bay - 0.14) for i in range(n)]
    zs = [z_start]
    for zb, zt in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2):                                      # solid horizontal bands
        if zs[j + 1] > zs[j] + 1e-3: B.poly(wall, [F.p(0, 0, zs[j]), F.p(L, 0, zs[j]), F.p(L, 0, zs[j + 1]), F.p(0, 0, zs[j + 1])])
    for ri, (zb, zt) in enumerate(rows):                                    # piers between openings
        cur = 0.0
        rc = cols
        if ri == 0 and door is not None:                                    # the door bay is solid wall in row 0; door added on top
            pass
        for (a, b) in rc:
            if a > cur + 1e-3: B.poly(wall, [F.p(cur, 0, zb), F.p(a, 0, zb), F.p(a, 0, zt), F.p(cur, 0, zt)])
            opening(B, F, a, b, zb, zt, wall, detail, style); cur = b
        if L > cur + 1e-3: B.poly(wall, [F.p(cur, 0, zb), F.p(L, 0, zb), F.p(L, 0, zt), F.p(cur, 0, zt)])
    if not detail: return
    if style in ("brick", "gothic"):                                        # granite water table + stone belt courses at each floor
        B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.07, z_start, z_start + 0.65)
        zz = z_start + fg
        while zz < He - 1.0:
            B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.05, zz - 0.12, zz + 0.06); zz += fh
    elif style == "modern":
        B.fbox("g_curb", F, -0.02, L + 0.02, 0.0, 0.04, 0.0, 0.45)
    if door is not None:                                                    # entrance: panelled door, fanlight, stone surround, granite steps
        c = margin + door * bay + bay / 2; dw = 1.25 if style == "brick" else 0.95
        B.fbox("c_door", F, c - dw / 2, c + dw / 2, -0.04, 0.02, 0.45, 2.75)
        B.fbox("c_glass", F, c - dw / 2, c + dw / 2, -0.03, 0.025, 2.78, 3.25)
        B.fbox("c_trim" if style == "house" else "c_lime", F, c - dw / 2 - 0.22, c - dw / 2, 0.0, 0.1, 0.45, 3.35)
        B.fbox("c_trim" if style == "house" else "c_lime", F, c + dw / 2, c + dw / 2 + 0.22, 0.0, 0.1, 0.45, 3.35)
        B.fbox("c_trim" if style == "house" else "c_lime", F, c - dw / 2 - 0.35, c + dw / 2 + 0.35, 0.0, 0.18, 3.3, 3.55)
        for k_ in range(3): B.fbox("g_curb", F, c - dw / 2 - 0.4, c + dw / 2 + 0.4, 0.0, 0.35 * (3 - k_), 0.15 * k_, 0.15 * (k_ + 1))

def hip_roof(B, P, z, rise, m="c_slate", pitch=40.0):
    """Hipped roof: inset the eave polygon towards a ridge; inset depth from slope, clamped to the footprint. Returns inset t."""
    bm = bmesh.new(); vs = [bm.verts.new((p[0], p[1], z)) for p in P]
    try: f = bm.faces.new(vs)
    except ValueError: bm.free(); return 0.0
    per = sum(math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]) for i in range(len(P)))
    inr = abs(area(P)) / per                                                 # ~ inscribed half-width for slab-like plans
    t = min(0.92 * inr, rise / math.tan(math.radians(pitch)))
    if t < 0.4: bm.free(); return 0.0
    bmesh.ops.inset_region(bm, faces=[f], thickness=t, depth=t * math.tan(math.radians(pitch)), use_even_offset=True)
    for face in bm.faces:
        B.poly(m, [tuple(v.co) for v in face.verts])
    bm.free(); return t

def dormers(B, F, L, He, t, wall, style, rnd, pitch=40.0):
    """Shed dormers set into the roof slope above the top-floor windows (Harvard houses, Cambridge triple-deckers)."""
    tn = math.tan(math.radians(pitch)); setb = 0.7
    if L < 7 or t < setb + 1.4: return
    n = int((L - 3) // 3.6)
    for i in range(n):
        if rnd.random() < 0.35: continue
        c = 1.5 + (L - 3) * (i + 0.5) / n; w = 1.35
        zf = He + setb * tn; zt = zf + 1.45; q = min(t - 0.1, (zt + 0.25 - He) / tn)
        cm = "c_trim" if style == "house" else wall
        B.fbox(cm, F, c - w / 2, c + w / 2, -q, -setb, He, zt)
        B.poly("c_glass", [F.p(c - w / 2 + 0.18, -setb + 0.02, zf + 0.25), F.p(c + w / 2 - 0.18, -setb + 0.02, zf + 0.25),
                            F.p(c + w / 2 - 0.18, -setb + 0.02, zt - 0.2), F.p(c - w / 2 + 0.18, -setb + 0.02, zt - 0.2)])
        B.fbox("c_trim", F, c - 0.03, c + 0.03, -setb, -setb + 0.04, zf + 0.25, zt - 0.2)
        B.hexa("c_slate", [F.p(c - w / 2 - 0.12, -setb + 0.25, zt), F.p(c + w / 2 + 0.12, -setb + 0.25, zt), F.p(c + w / 2 + 0.12, -q, zt + 0.25), F.p(c - w / 2 - 0.12, -q, zt + 0.25),
                            F.p(c - w / 2 - 0.12, -setb + 0.25, zt + 0.1), F.p(c + w / 2 + 0.12, -setb + 0.25, zt + 0.1), F.p(c + w / 2 + 0.12, -q, zt + 0.35), F.p(c - w / 2 - 0.12, -q, zt + 0.35)])

def chimney(B, x, y, zb, zt, wall, ang=0.0):
    c_, s_ = math.cos(ang), math.sin(ang)
    P = [(x + c_ * a - s_ * b, y + s_ * a + c_ * b) for a, b in ((-0.55, -0.35), (0.55, -0.35), (0.55, 0.35), (-0.55, 0.35))]
    B.hexa(wall, [(*p, zb) for p in P] + [(*p, zt) for p in P])
    Q = [(x + c_ * a - s_ * b, y + s_ * a + c_ * b) for a, b in ((-0.65, -0.45), (0.65, -0.45), (0.65, 0.45), (-0.65, 0.45))]
    B.hexa("c_lime", [(*p, zt) for p in Q] + [(*p, zt + 0.15) for p in Q])
    for k in (-0.25, 0.25): B.cyl("c_terracotta", x + c_ * k, y + s_ * k, 0.11, zt + 0.15, zt + 0.5, seg=8)

def tower(B, x, y, w, z0, top, kind, wall, ang=0.0, cupola="copper"):
    """Landmark towers.  kind: 'steeple' (Georgian: brick base, white belfry stages, octagonal spire),
    'cupola' (Neo-Georgian river-house tower: brick shaft, clock stage, open lantern, coloured dome), 'gothic' (Memorial Hall)."""
    c_, s_ = math.cos(ang), math.sin(ang)
    def sq(h, ww): return [(x + c_ * a - s_ * b, y + s_ * a + c_ * b, h) for a, b in ((-ww / 2, -ww / 2), (ww / 2, -ww / 2), (ww / 2, ww / 2), (-ww / 2, ww / 2))]
    def block(m, h0, h1, ww): B.hexa(m, sq(h0, ww) + sq(h1, ww))
    def pyramid(m, h0, ww, apex, n=4):
        if n == 4: base = sq(h0, ww)
        else: base = [(x + ww / 2 * math.cos(2 * math.pi * (i + 0.5) / n + ang), y + ww / 2 * math.sin(2 * math.pi * (i + 0.5) / n + ang), h0) for i in range(n)]
        for i in range(n): B.poly(m, [base[i], base[(i + 1) % n], (x, y, apex)])
    def openings(h0, h1, ww, m="c_glass"):
        for k in range(4):
            a_ = ang + k * math.pi / 2; F_ = Frame(x + (ww / 2 + 0.01) * math.cos(a_ - math.pi / 2) - ww / 2 * math.cos(a_), y + (ww / 2 + 0.01) * math.sin(a_ - math.pi / 2) - ww / 2 * math.sin(a_), math.cos(a_), math.sin(a_))
            B.fbox(m, F_, ww * 0.3, ww * 0.7, -0.05, 0.02, h0, h1)
    H = top - z0
    if kind == "steeple":
        h1 = z0 + H * 0.35; block(wall, z0, h1, w); B.hexa("c_lime", sq(h1, w + 0.4) + sq(h1 + 0.5, w + 0.4)); openings(z0 + H * 0.2, h1 - 1.0, w)
        h2 = h1 + H * 0.14; block("c_white", h1 + 0.5, h2, w * 0.78); openings(h1 + 1.2, h2 - 0.8, w * 0.78, "louver")
        h3 = h2 + H * 0.12; B.cyl("c_white", x, y, w * 0.33, h2, h3, seg=8); B.cyl("c_white", x, y, w * 0.38, h3, h3 + 0.4, seg=8)
        pyramid("c_white", h3 + 0.4, w * 0.62, top - 1.5, 8); B.cyl("dome", x, y, 0.08, top - 1.6, top, seg=6)
    elif kind == "cupola":
        h1 = z0 + H * 0.55; block(wall, z0, h1, w); openings(z0 + H * 0.3, h1 - 2.0, w)
        B.hexa("c_white", sq(h1, w + 0.5) + sq(h1 + 0.6, w + 0.5))
        h2 = h1 + 0.6 + H * 0.13; block("c_white", h1 + 0.6, h2, w * 0.86)
        openings(h1 + 1.4, h2 - 0.6, w * 0.86, "c_clock")
        h3 = h2 + H * 0.12; B.cyl("c_white", x, y, w * 0.36, h2, h3, seg=12); openings(h2 + 0.4, h3 - 0.4, w * 0.5, "louver")
        domem = {"copper": "c_copper", "blue": "c_dome_blue", "red": "c_dome_red", "gold": "c_gold"}[cupola]
        r0 = w * 0.38; zc = h3
        rings = 8
        for j in range(rings):
            a0, a1 = (math.pi / 2) * j / rings, (math.pi / 2) * (j + 1) / rings
            for i in range(16):
                t0, t1 = 2 * math.pi * i / 16, 2 * math.pi * (i + 1) / 16
                def Pd(t, a): return (x + r0 * math.cos(a) * math.cos(t), y + r0 * math.cos(a) * math.sin(t), zc + r0 * 1.4 * math.sin(a))
                B.poly(domem, [Pd(t0, a0), Pd(t1, a0), Pd(t1, a1), Pd(t0, a1)] if j < rings - 1 else [Pd(t0, a0), Pd(t1, a0), Pd(t0, a1)])
        B.cyl("c_gold", x, y, 0.07, zc + r0 * 1.4 - 0.1, top, seg=6); B.cyl("c_gold", x, y, 0.22, top - 0.6, top - 0.3, seg=10)
    elif kind == "lantern":                                                # roof cupola: white octagonal drum + copper dome + vane
        h1 = z0 + H * 0.5; B.cyl("c_white", x, y, w / 2, z0, h1, seg=8); B.cyl("c_white", x, y, w / 2 + 0.15, h1, h1 + 0.25, seg=8)
        for i in range(8):
            a_ = 2 * math.pi * (i + 0.5) / 8; B.box("louver", x + (w / 2) * math.cos(a_) - 0.2, x + (w / 2) * math.cos(a_) + 0.2, y + (w / 2) * math.sin(a_) - 0.2, y + (w / 2) * math.sin(a_) + 0.2, z0 + H * 0.15, h1 - H * 0.08)
        B.cyl("c_copper", x, y, w / 2, h1 + 0.25, top - 1.0, seg=12, r_top=0.12); B.cyl("c_gold", x, y, 0.05, top - 1.0, top, seg=6)
    else:                                                                  # gothic
        h1 = top - H * 0.42; block(wall, z0, h1, w)
        B.hexa("c_lime", sq(h1, w + 0.5) + sq(h1 + 0.8, w + 0.5)); openings(h1 - 7.0, h1 - 1.0, w, "louver")
        for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):               # corner pinnacles
            px_, py_ = x + c_ * a * w / 2 - s_ * b * w / 2, y + s_ * a * w / 2 + c_ * b * w / 2
            B.cyl("c_lime", px_, py_, 0.45, h1, h1 + 3.5, seg=8); B.cyl("c_slate", px_, py_, 0.5, h1 + 3.5, h1 + 6.5, seg=8, r_top=0.02)
        pyramid("c_slate_poly", h1 + 0.8, w * 0.92, top - 0.8, 4); B.cyl("c_gold", x, y, 0.06, top - 1.0, top, seg=6)

def portico(B, x0, x1, yface, n, z0, z1, depth=3.2, steps=6):
    """Colonnade + entablature + monumental steps on a face parallel to X (outward = +Y), e.g. Widener's north front."""
    for k in range(steps):                                                 # granite steps climbing to the podium
        d = depth + 0.45 * (steps - k)
        B.box("g_curb", x0 - 2, x1 + 2, yface, yface + d, z0 * k / steps, z0 * (k + 1) / steps)
    B.box("c_lime", x0 - 0.6, x1 + 0.6, yface, yface + depth, 0, z0)
    for i in range(n):
        cx = x0 + (x1 - x0) * i / (n - 1); cy = yface + depth - 1.0
        B.box("c_lime", cx - 0.75, cx + 0.75, cy - 0.75, cy + 0.75, z0, z0 + 0.6)                 # plinth
        B.cyl("c_lime", cx, cy, 0.62, z0 + 0.6, z1 - 1.3, seg=20, r_top=0.53)                     # shaft with entasis
        B.cyl("c_lime", cx, cy, 0.8, z1 - 1.3, z1 - 0.6, seg=20, r_top=0.95)                      # capital
    B.box("c_lime", x0 - 1.2, x1 + 1.2, yface, yface + depth, z1 - 0.6, z1 + 1.6)                 # entablature
    B.box("c_lime", x0 - 1.5, x1 + 1.5, yface, yface + depth + 0.3, z1 + 1.6, z1 + 2.0)           # cornice
    B.poly("c_glass", [(x0 + 3, yface + 0.02, z0), (x1 - 3, yface + 0.02, z0), (x1 - 3, yface + 0.02, z1 - 1.5), (x0 + 3, yface + 0.02, z1 - 1.5)])

def buildings(B, rnd):
    for r in SITE["buildings"]:
        P = simplify(r["p"])
        if len(P) < 3 or abs(area(P)) < 6: continue
        cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
        if in_sc(cx, cy) or not region.inside(cx, cy, -20): continue
        bid = r.get("BldgID") or str((round(cx), round(cy))); hsh = _h(bid); LM = LANDMARKS.get(bid, {})
        if BLDG.get(bid):                                                # per-building hand-modelled module (bldg/b_<id>.py)
            try:
                BLDG.get(bid).build(B, r, P, max(2.6, r.get("ELEV_GL") or 8.0), max(r.get("ELEV_GL") or 8.0, r.get("TOP_GL") or 0.0)); continue
            except Exception as e:
                print("BLDG BUILD FAILED", bid, repr(e))                 # fall back to the generic building
        if LMK and LMK.handles(bid):                                     # hand-modelled landmark replaces the generic building
            LMK.build(B, bid, r, P, max(2.6, r.get("ELEV_GL") or 8.0), max(r.get("ELEV_GL") or 8.0, r.get("TOP_GL") or 0.0)); continue
        He = max(2.6, r.get("ELEV_GL") or 8.0); Ht = max(He, r.get("TOP_GL") or He)
        A = abs(area(P)); pitched = (Ht - He) > 1.2 and not r.get("h") and len(P) <= 48
        if "pitched" in LM: pitched = LM["pitched"]
        if He > 26: style, wall = "modern", "c_modern"
        elif A < 320 and pitched and He < 14: style = "house"; wall = ["c_clap0", "c_clap1", "c_clap2", "c_clap3", "c_brick1"][int(hsh * 5)]
        elif not pitched and A > 1500 and hsh < 0.4: style, wall = "modern", "c_modern"
        else: style = "brick"; wall = ["c_brick1", "c_brick1", "c_brick2", "c_brick3"][int(hsh * 4)]
        style = LM.get("style", style); wall = LM.get("wall", wall)
        roofm = LM.get("roof", "c_copper" if (pitched and style == "brick" and hsh > 0.93) else "c_slate")
        pitch = LM.get("pitch", 40.0 if style != "gothic" else 55.0)
        lrnd = random.Random(bid)
        shop = style in ("brick", "modern") and He < 30 and not LM and any(_pip(cx, cy, Z) for Z in SHOP_ZONES)
        par = 0.0 if pitched else (0.6 if style != "house" else 0.0)
        rise = min(Ht - He, LM.get("rise", 99.0))
        rings = [P] + [simplify(h) for h in r.get("h", [])]
        longest = max(range(len(P)), key=lambda i: math.hypot(P[(i + 1) % len(P)][0] - P[i][0], P[(i + 1) % len(P)][1] - P[i][1]))
        tinset = 0.0
        if pitched:
            tinset = hip_roof(B, P, He, rise, roofm, pitch)
            if not tinset: cap(B, "c_roofflat", P, [], He)
        else:
            cap(B, "c_roofflat", P, r.get("h", []), He)
        for ri, ring in enumerate(rings):
            for i in range(len(ring)):
                a, b = ring[i], ring[(i + 1) % len(ring)]
                Fr, L = Frame.between(a, b)
                if L < 0.05: continue
                z0 = shopfront(B, Fr, L, wall, lrnd) if (shop and ri == 0 and L > 6) else 0.0
                facade(B, Fr, L, He, wall, style, lrnd, True, z0, entrance=(ri == 0 and (i == longest or (L > 25 and lrnd.random() < 0.4))))
                if par: B.poly(wall, [Fr.p(0, 0, He), Fr.p(L, 0, He), Fr.p(L, 0, He + par), Fr.p(0, 0, He + par)])
                if style in ("brick", "gothic") and L > 1.0:                 # eave cornice / parapet coping
                    if pitched: B.fbox("c_lime" if style == "gothic" else "c_white", Fr, -0.05, L + 0.05, 0.0, 0.32, He - 0.38, He)
                    else: B.fbox("c_lime", Fr, -0.02, L + 0.02, -0.25, 0.05, He + par, He + par + 0.08)
                elif style == "house" and L > 1.0:
                    B.fbox("c_trim", Fr, -0.05, L + 0.05, 0.0, 0.25, He - 0.3, He)
                if pitched and ri == 0 and style in ("brick", "house") and tinset:
                    dormers(B, Fr, L, He, tinset, wall, style, lrnd, pitch)
        if pitched and tinset and style in ("brick", "house"):              # chimneys along the ridge
            k = int(lrnd.uniform(1, 3.99)) if style == "brick" else 1
            ex = P[(longest + 1) % len(P)][0] - P[longest][0]; ey = P[(longest + 1) % len(P)][1] - P[longest][1]; el = math.hypot(ex, ey) or 1
            ang = math.atan2(ey, ex); ztop = He + tinset * math.tan(math.radians(pitch)) + 1.3
            for j in range(k):
                f = (j + 0.5) / k - 0.5
                chimney(B, cx + ex / el * f * el * 0.7, cy + ey / el * f * el * 0.7, He, ztop, wall if style == "brick" else "c_brick2", ang)
        elif not pitched and A > 250 and style != "house":                 # rooftop bulkheads / units
            for k in range(int(min(5, A // 500) + 1)):
                px_, py_ = P[int(lrnd.random() * len(P))]
                qx, qy = cx + (px_ - cx) * lrnd.uniform(0.1, 0.5), cy + (py_ - cy) * lrnd.uniform(0.1, 0.5)
                w_, l_ = lrnd.uniform(1.5, 4.0), lrnd.uniform(1.5, 5.0)
                B.box("unit" if lrnd.random() < 0.6 else wall, qx - w_ / 2, qx + w_ / 2, qy - l_ / 2, qy + l_ / 2, He, He + lrnd.uniform(1.0, 2.8))
        for pc in LM.get("portico", []): portico(B, *pc)
        for tw in LM.get("towers", []):
            tower(B, *tw[:4], tw[4], tw[5], LM.get("tower_wall", wall), tw[6] if len(tw) > 6 else 0.0, tw[7] if len(tw) > 7 else "copper")

# ------------------------------------------------------------------ far field (procedural city out to the horizon)
def _unmapped_grid():
    """Cells (40 m) inside the survey region with no GIS buildings or trees nearby: the Boston bank beyond Cambridge's data."""
    occ = set()
    for r in SITE["buildings"]:
        for p in r["p"][::3]: occ.add((int(p[0] // 40), int(p[1] // 40)))
    for t in SITE["trees"]: occ.add((int(t["x"] // 40), int(t["y"] // 40)))
    water = [r["p"] for r in SITE["water"] if r.get("TYPE") == "WATER"]
    def free(x, y):
        i, j = int(x // 40), int(y // 40)
        if any((i + a, j + b) in occ for a in range(-1, 2) for b in range(-1, 2)): return False
        return not any(_pip(x, y, w) for w in water)
    return free

def far_field(B, rnd):
    trees = []
    free = _unmapped_grid()
    cell = 34.0
    for i in range(-80, 81):
        for j in range(-80, 81):
            x, y = i * cell + rnd.uniform(-6, 6), j * cell + rnd.uniform(-6, 6)
            r = math.hypot(x, y)
            if r > 2600: continue
            if region.inside(x, y, -25) and not (region.inside(x, y, 0) and free(x, y)): continue
            u = rnd.random()
            if u < 0.55:
                w, l = rnd.uniform(9, 22), rnd.uniform(10, 26); h = rnd.choice([7, 9, 11, 13, 16, 20]) * rnd.uniform(0.9, 1.15)
                if rnd.random() < 0.06: h *= 2.5
                ang = math.radians(15.5 + rnd.choice([0, 0, 90, 30]))
                c_, s_ = math.cos(ang), math.sin(ang)
                P = [(x + c_ * a - s_ * b, y + s_ * a + c_ * b) for a, b in ((-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2))]
                m = rnd.choice(["c_far0", "c_far0", "c_far1", "c_far2"])
                ring_walls(B, m, P, 0, h)
                if h < 18 and rnd.random() < 0.6: hip_roof(B, P, h, rnd.uniform(3, 6))
                else: cap(B, "c_roofflat", P, [], h)
            if u > 0.35:
                for _ in range(rnd.choice([1, 2, 3, 4])):
                    trees.append((x + rnd.uniform(-14, 14), y + rnd.uniform(-14, 14), rnd.uniform(9, 19)))
    return trees

# ------------------------------------------------------------------ assets: vegetation and street furniture
BIG = {"Acer", "Quercus", "Ulmus", "Tilia", "Gleditsia", "Platanus", "Fraxinus", "Zelkova", "Fagus", "Liriodendron", "Ginkgo",
       "Styphnoloblum", "Styphnolobium", "Celtis", "Populus", "Aesculus", "Nyssa", "Liquidambar", "Taxodium", "Metasequoia", "Catalpa", "Ostrya", "Carpinus", "Betula"}
SMALL = {"Malus", "Prunus", "Cornus", "Cercis", "Amelanchier", "Syringa", "Magnolia", "Pyrus", "Cladrastis", "Crataegus", "Maackia", "Koelreuteria", "Parrotia"}

def tree_list():
    out = []
    for t in SITE["trees"]:
        x, y = t["x"], t["y"]
        if in_sc(x, y, -1.0): continue
        d = float(t.get("d") or 8.0); g = t.get("g", "")
        h = max(4.0, min(25.0, 3.5 + 0.72 * d))
        hs = _h((round(x, 1), round(y, 1)))
        if g in SMALL: a = ["tree_small_02", "island_tree_02", "island_tree_03"][int(hs * 3)]; h = min(h, 9.0)
        else: a = ["jacaranda_tree", "jacaranda_tree", "jacaranda_tree", "jacaranda_tree", "island_tree_01"][int(hs * 5)]
        out.append((a, x, y, h, hs * 6.283))
    return out

def street_furniture():
    """Pedestrian lamps, litter bins and hydrants along the sidewalk side of every curb; benches + café sets on the plazas."""
    items = []
    sw = [r for r in SITE["sidewalks"] if r.get("TYPE") in ("SW-CONCRETE", "SW-BRICK", "SW-BITMINOUS")]
    grid = {}
    for k, r in enumerate(sw):
        xs = [p[0] for p in r["p"]]; ys = [p[1] for p in r["p"]]
        for gx in range(int(min(xs) // 20), int(max(xs) // 20) + 1):
            for gy in range(int(min(ys) // 20), int(max(ys) // 20) + 1): grid.setdefault((gx, gy), []).append(k)
    def on_sidewalk(x, y):
        for k in grid.get((int(x // 20), int(y // 20)), []):
            if _pip(x, y, sw[k]["p"]): return True
        return False
    acc = 0.0; rnd = random.Random(7)
    for r in SITE["curbs"]:
        P = r["p"]
        for a, b in zip(P, P[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 0.1: continue
            t = (b[0] - a[0]) / L, (b[1] - a[1]) / L; n = (t[1], -t[0])
            s = 0.0
            while s < L:
                step = 24.0 - acc
                if s + step > L: acc += L - s; break
                s += step; acc = 0.0
                x, y = a[0] + t[0] * s, a[1] + t[1] * s
                if not region.inside(x, y, 60) or in_sc(x, y, 2): continue
                for sg in (1, -1):
                    qx, qy = x + n[0] * 0.75 * sg, y + n[1] * 0.75 * sg
                    if on_sidewalk(qx, qy):
                        rot = math.atan2(n[1] * sg, n[0] * sg) + math.pi / 2
                        u = rnd.random()
                        items.append(("street_lamp_01", qx, qy, None, 1.0, rot, 0.15))
                        if u < 0.18: items.append(("metal_trash_can", qx + t[0] * 2.2, qy + t[1] * 2.2, None, 1.0, rot, 0.15))
                        elif u < 0.28: items.append(("fire_hydrant", qx + t[0] * 3.0, qy + t[1] * 3.0, None, 1.0, rot, 0.15))
                        break
    return items

def _pip(x, y, P):
    c = False; n = len(P); j = n - 1
    for i in range(n):
        if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1] + 1e-12) + P[i][0]: c = not c
        j = i
    return c

def plaza_furniture():
    """Science Center Plaza: movable café tables and benches between the fan wall and the fountain."""
    rnd = random.Random(11); out = []
    plaza = [r for r in SITE["plazas"] if any(-100 < p[0] < 40 and -80 < p[1] < -30 for p in r["p"])]
    tries = 0
    while len(out) < 34 and tries < 4000:
        tries += 1
        x, y = rnd.uniform(-95, 35), rnd.uniform(-80, -46)
        if not any(_pip(x, y, r["p"]) for r in plaza): continue
        if math.hypot(x - FOUNTAIN[0], y - FOUNTAIN[1]) < FOUNTAIN[2] + 3: continue
        if any(math.hypot(x - o[1], y - o[2]) < 3.2 for o in out): continue
        out.append(("outdoor_table_chair_set_01" if rnd.random() < 0.7 else "painted_wooden_bench", x, y, None, 1.0, rnd.uniform(0, 6.28), 0.08))
    return out

def grass_points(cams, lawn_z=0.10, radius=55.0):
    """Instance points for real grass clumps on the lawns near the eye-level cameras (density falls off with distance)."""
    rnd = random.Random(3); pts = []
    for (cx, cy) in cams:
        for (x0, x1, y0, y1) in LAND["lawn"]:
            if x1 < cx - radius or x0 > cx + radius or y1 < cy - radius or y0 > cy + radius: continue
            A = (x1 - x0) * (y1 - y0)
            dx = max(x0 - cx, 0, cx - x1); dy = max(y0 - cy, 0, cy - y1); d = math.hypot(dx, dy)
            if d > radius: continue
            dens = 9.0 * max(0.08, 1 - d / radius) ** 1.5
            k = A * dens; nk = int(k) + (1 if rnd.random() < k - int(k) else 0)
            for _ in range(nk):
                x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
                if math.hypot(x - cx, y - cy) < radius: pts.append((x, y, lawn_z))
    return pts

def build(B, M, cams_ground):
    materials(M)
    if LMK: LMK.materials(M)
    BLDG.materials(M)
    if STREET: STREET.materials(M)
    rnd = random.Random(1636)
    ground(B); walls_fences(B); buildings(B, rnd)
    extra = STREET.build(B, SITE) if STREET else []                    # markings, signals, signs (geometry) + instanced props
    far_trees = far_field(B, rnd)
    return {"trees": tree_list(), "far_trees": far_trees, "furniture": street_furniture() + plaza_furniture() + (extra or []),
            "grass": grass_points(cams_ground)}

# ------------------------------------------------------------------ landmarks (positions read off the 2019 aerial, heights from GIS TOP_GL)
LANDMARKS.update({
    # Memorial Hall (Ware & Van Brunt, 1870-78): polychrome slate, lancet windows, crossing tower with pinnacles and spire
    "266-20": {"style": "gothic", "wall": "c_brick3", "roof": "c_slate_poly", "pitch": 55.0, "rise": 14.0,
               "towers": [(111.0, -86.5, 9.5, 0.0, 64.0, "gothic", math.radians(15.5 - 15.5))]},
})

LANDMARKS.update({
    # Memorial Church (Coolidge, Shepley, Bulfinch & Abbott, 1932): Georgian brick, white steeple facing Widener
    "318-13": {"style": "brick", "wall": "c_brick1", "pitch": 35.0, "rise": 7.0,
               "towers": [(-19.0, -184.0, 6.4, 0.0, 62.0, "steeple", math.radians(-31))]},
    # Widener Library (Trumbauer, 1915): brick with limestone, copper-roofed attic, Corinthian colonnade on the north steps
    "318-24": {"style": "brick", "wall": "c_brick3", "portico": [(-112.0, -68.0, -276.0, 12, 3.0, 16.5)]},
    "318-17": {"roof": "c_tile_red", "pitch": 38.0},                     # Sever Hall (Richardson, 1880): red tile roof
    "318-15": {"roof": "c_copper"},                                       # copper-roofed neighbour of Sever (Emerson / Robinson)
    "318-16": {"wall": "c_lime", "roof": "c_slate"},                      # University Hall (Bulfinch, 1815): white granite
    "318-14": {"wall": "c_brick2", "towers": [(-183.5, -139.5, 3.4, 18.0, 24.6, "lantern")]},     # Harvard Hall cupola
    "408-5": {"wall": "c_brick1", "towers": [(35.0, -563.0, 7.5, 0.0, 49.0, "cupola", math.radians(27), "blue")]},    # Lowell House
    "513-1": {"wall": "c_brick1", "towers": [(-190.0, -842.0, 7.5, 0.0, 45.9, "cupola", math.radians(-18), "red")]},   # Dunster House
    "437-1": {"wall": "c_brick1", "towers": [(-488.0, -530.0, 7.0, 0.0, 44.1, "cupola", math.radians(40), "copper")]}, # Eliot House
    "319-19": {"style": "gothic", "wall": "c_lime", "towers": [(-305.0, -150.0, 7.0, 0.0, 46.9, "gothic", math.radians(15))]},  # First Church
    # Cambridge Rindge & Latin School: red brick with large modern window grid
    "325-4": {"style": "modern", "wall": "c_brick3"}, "325-5": {"style": "modern", "wall": "c_brick3"},
    "349-3": {"style": "modern", "wall": "c_brick3"}, "349-4": {"style": "modern", "wall": "c_brick3"},
})
SHOP_ZONES.extend([
    [(-470, -250), (-290, -250), (-150, -380), (-60, -420), (-60, -545), (-470, -545)],   # Harvard Square: Mass Ave, JFK, Brattle, Mt Auburn
])
