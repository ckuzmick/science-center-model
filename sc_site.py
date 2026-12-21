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
import walk as WALK
_F = os.environ.get("SC_FOCUS")                          # "x,y,r": quick partial build, only things within r metres of (x, y)
FOCUS = tuple(float(v) for v in _F.split(",")) if _F else None
def far(x, y):
    return bool(FOCUS) and math.hypot(x - FOCUS[0], y - FOCUS[1]) > FOCUS[2]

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

# ------------------------------------------------------------------ per-building varied materials
# Every face of a context building carries a FACE float attribute "bldg" (random per building, written by Tagger below);
# window panes additionally carry "win" (random per window).  One material per key then varies its colour per building
# (brick batches, house paint, roof shingles, trim, doors) and per window (blinds, curtains, lit rooms) without extra keys.
import sc_lib as _L

def _attr(nb, name="bldg"):
    a = nb.n("ShaderNodeAttribute"); a.attribute_type = "GEOMETRY"; a.attribute_name = name
    return a.outputs["Fac"]

def _fr(nb, x, k, off=0.0):                              # derived pseudo-random in [0,1) from a random attribute
    return nb.math("FRACT", nb.math("ADD", nb.math("MULTIPLY", x, k), off))

def _palette(nb, fac, cols):
    n = nb.nt.nodes.new("ShaderNodeValToRGB"); cr = n.color_ramp; cr.interpolation = "CONSTANT"
    k = len(cols); el = cr.elements
    el[0].position = 0.0; el[0].color = (*cols[0], 1)
    el[1].position = 1.0 / k if k > 1 else 1.0; el[1].color = (*cols[min(1, k - 1)], 1)
    for i in range(2, k):
        e = el.new(i / k); e.color = (*cols[i], 1)
    nb.link(fac, n.inputs[0]); return n.outputs[0]

def _pos(nb):
    g = nb.n("ShaderNodeNewGeometry"); s = nb.n("ShaderNodeSeparateXYZ"); nb.link(g.outputs["Position"], s.inputs[0])
    return g.outputs["Position"], s.outputs[2]

def _lum(nb, c):
    r = nb.n("ShaderNodeRGBToBW"); nb.link(c, r.inputs[0]); return r.outputs[0]

def _weather(nb, col, uvv, ob, z, streak=0.25, ground=0.0, ao=0.4, ao_dist=0.5, mottle=0.12, soot=0.0):
    """Rain streaks, splash-back grime near the ground, corner/under-ledge grime (AO) and large-scale mottling."""
    if mottle:
        mm = nb.n("ShaderNodeMapRange"); mm.inputs["To Min"].default_value = 1 - mottle; mm.inputs["To Max"].default_value = 1 + mottle * 0.6
        nb.link(nb.noise(ob, 0.07, 5, 0.6), mm.inputs["Value"]); col = _L._vmul(nb, col, mm.outputs[0])
    if streak:
        st = nb.noise(uvv, 1.0, 6, 0.6, sx=4.0, sy=0.18)
        st2 = nb.noise(uvv, 0.25, 3, 0.5, sx=3.0, sy=0.4)
        k = nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.48, 0.85, st), nb.math("SMOOTHSTEP", 0.35, 0.7, st2))
        col = nb.mixc(nb.math("MULTIPLY", k, streak), col, (0.025, 0.022, 0.02), "MULTIPLY")
        col = nb.mixc(nb.math("MULTIPLY", k, streak * 0.6), col, (0.03, 0.028, 0.025))
    if ground:                                           # splash-back + dust: darker and browner in the bottom metre
        g = nb.math("SUBTRACT", 1.0, nb.math("SMOOTHSTEP", 0.05, 1.1, z))
        g = nb.math("MULTIPLY", g, nb.math("ADD", 0.55, nb.math("MULTIPLY", nb.noise(ob, 2.5, 4), 0.6)))
        col = nb.mixc(nb.math("MULTIPLY", g, ground, clamp=True), col, (0.045, 0.038, 0.03))
    if soot:                                             # broad soot / weathering blotches (older urban masonry)
        s = nb.math("SMOOTHSTEP", 0.5, 0.75, nb.noise(ob, 0.18, 4, 0.6))
        col = nb.mixc(nb.math("MULTIPLY", s, soot), col, (0.035, 0.03, 0.028))
    if ao:
        aon = nb.n("ShaderNodeAmbientOcclusion"); aon.samples = 6; aon.inputs["Distance"].default_value = ao_dist
        occ = nb.math("SMOOTHSTEP", 0.05, 0.7, nb.math("SUBTRACT", 1.0, aon.outputs["AO"]))
        occ = nb.math("MULTIPLY", occ, nb.math("ADD", 0.5, nb.noise(ob, 1.3, 5)))
        col = nb.mixc(nb.math("MULTIPLY", occ, ao, clamp=True), col, (0.04, 0.037, 0.032))
    return col

def mat_var(name, tex, size, palette, sat=1.0, keep=1.0, vjit=0.22, lap=0.0, lapk=0.45, nstrength=1.0, rough_min=0.0, rough_add=0.0,
            mottle=0.12, streak=0.25, ground=0.0, ao=0.4, ao_dist=0.5, soot=0.0, metallic=0.0, seed=7.31, shift=(0.43, 0.37),
            seams=0.0, rib=0.0):
    """Scanned texture normalised to unit mean, multiplied by a per-building palette colour (+ value jitter), weathered.
    keep < 1 flattens the scan's own albedo variation (paint); lap > 0 adds lapped-board relief (clapboard) every `lap` m of v."""
    m, nt, out = _L._nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv(); ob = nb.obj(); P, z = _pos(nb)
    va = _L._mapping(nb, uvv, 1.0 / size)
    vb = _L._mapping(nb, uvv, 1.0 / size, rot=0.0, loc=(shift[0], shift[1], 0))      # same courses, other units (joints stay aligned)
    A = _L._img(nb, tex, "diff", va, "sRGB"); Bt = _L._img(nb, tex, "diff", vb, "sRGB")
    NA = _L._img(nb, tex, "nor", va, "Non-Color"); NBm = _L._img(nb, tex, "nor", vb, "Non-Color")
    R = _L._img(nb, tex, "rough", va, "Non-Color")
    mask = nb.math("SMOOTHSTEP", 0.42, 0.58, nb.noise(ob, 0.13, 4))
    col = nb.mixc(mask, A.outputs[0], Bt.outputs[0])
    ncol = nb.mixc(mask, NA.outputs[0], NBm.outputs[0])
    if sat != 1.0:
        hsv = nb.n("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat
        nb.link(col, hsv.inputs["Color"]); col = hsv.outputs[0]
    mean = _L._MEANS.get(tex, [0.3, 0.3, 0.3]); lum = sum(mean) / 3
    mcol = tuple(max(1e-3, lum + (c - lum) * sat) for c in mean)
    col = _L._vmul(nb, col, tuple(1.0 / c for c in mcol))                               # unit-mean texture
    if keep != 1.0: col = nb.mixc(keep, (1.0, 1.0, 1.0), col)
    at = _attr(nb)
    pal = _palette(nb, _fr(nb, at, 1.0), palette)
    jit = nb.math("ADD", 1.0 - vjit, nb.math("MULTIPLY", _fr(nb, at, seed), 2 * vjit))
    pal = _L._vmul(nb, pal, jit)
    col = nb.mixc(1.0, col, pal, "MULTIPLY")
    height = None
    if lap:                                              # lapped boards: butt edge proud, shadow line under each butt
        f = nb.math("FRACT", nb.math("DIVIDE", v, lap))
        col = _L._vmul(nb, col, nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.82, 1.0, f), lapk)))
        col = _L._vmul(nb, col, nb.math("ADD", 0.9, nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.0, 0.12, f), 0.1)))
        height = nb.math("SUBTRACT", 1.0, f)
    if rib:
        f = nb.math("FRACT", nb.math("DIVIDE", u, rib)); prof = nb.math("POWER", nb.math("SINE", nb.math("MULTIPLY", f, math.pi)), 0.6)
        height = prof if height is None else nb.math("ADD", height, prof)
        col = nb.mixc(nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, prof), 0.3), col, (0.0, 0.0, 0.0))
    if seams:
        sj = nb.math("MAXIMUM", nb.joints(v, 3.05, 0.04), nb.joints(u, 15.2, 0.04, offset=2.0))
        col = nb.mixc(nb.math("MULTIPLY", sj, seams), col, (0.03, 0.03, 0.03))
        height = sj if height is None else nb.math("ADD", height, sj)
    col = _weather(nb, col, uvv, ob, z, streak, ground, ao, ao_dist, mottle, soot)
    nb.link(col, bsdf.inputs["Base Color"])
    rr = nb.math("MAXIMUM", nb.math("ADD", R.outputs[0], rough_add, clamp=True), rough_min)
    nb.link(rr, bsdf.inputs["Roughness"]); bsdf.inputs["Metallic"].default_value = metallic
    nm = nb.n("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nm.inputs["Strength"].default_value = nstrength
    nb.link(ncol, nm.inputs["Color"])
    if height is not None:
        bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.01 if lap else 0.004
        nb.link(height, bp.inputs["Height"]); nb.link(nm.outputs[0], bp.inputs["Normal"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    else:
        nb.link(nm.outputs[0], bsdf.inputs["Normal"])
    return m

def mat_roofing(name, palette, row, width, gap=0.008, var=0.22, tex="roof_slates_02", tsize=3.4, grain=0.5, rough=0.72,
                streak=0.3, moss=0.0, seed=3.7, step=0.45):
    """Slate / asphalt-shingle courses laid in UV metres (u along the eave, v up the slope): per-unit tone, butt shadow lines,
    keyway gaps, scanned grain, down-slope run-off streaks; colour per building from `palette`."""
    m, nt, out = _L._nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv(); ob = nb.obj(); P, z = _pos(nb)
    br = nb.n("ShaderNodeTexBrick"); br.offset = 0.5; br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = gap; br.inputs["Mortar Smooth"].default_value = 0.2
    br.inputs["Brick Width"].default_value = width; br.inputs["Row Height"].default_value = row
    br.inputs["Color1"].default_value = (1 - var, 1 - var, 1 - var, 1); br.inputs["Color2"].default_value = (1 + var * 0.5, 1 + var * 0.5, 1 + var * 0.5, 1)
    br.inputs["Mortar"].default_value = (0.25, 0.25, 0.25, 1); br.inputs["Bias"].default_value = 0.0
    nb.link(uvv, br.inputs["Vector"])
    gi = _L._img(nb, tex, "diff", _L._mapping(nb, uvv, 1.0 / tsize), "sRGB")
    mean = _L._MEANS.get(tex, [0.5, 0.5, 0.5]); gl = sum(mean) / 3
    g = nb.math("ADD", 1.0 - grain, nb.math("MULTIPLY", nb.math("DIVIDE", _lum(nb, gi.outputs[0]), gl), grain))
    at = _attr(nb)
    pal = _L._vmul(nb, _palette(nb, _fr(nb, at, 1.0), palette), nb.math("ADD", 0.8, nb.math("MULTIPLY", _fr(nb, at, seed), 0.4)))
    col = nb.mixc(1.0, pal, br.outputs["Color"], "MULTIPLY")
    col = _L._vmul(nb, col, g)
    f = nb.math("FRACT", nb.math("DIVIDE", v, row))
    col = _L._vmul(nb, col, nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.78, 1.0, f), step)))
    if moss:
        ms = nb.math("SMOOTHSTEP", 0.55, 0.8, nb.noise(ob, 0.5, 5, 0.65))
        col = nb.mixc(nb.math("MULTIPLY", ms, moss), col, (0.05, 0.06, 0.03))
    col = _weather(nb, col, uvv, ob, z, streak, 0.0, 0.0, 0.5, 0.18, 0.0)
    nb.link(col, bsdf.inputs["Base Color"])
    rr = nb.math("ADD", rough, nb.math("MULTIPLY", br.outputs["Fac"], 0.15)); nb.link(rr, bsdf.inputs["Roughness"])
    h = nb.math("SUBTRACT", nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", f, 0.5)), nb.math("MULTIPLY", br.outputs["Fac"], 0.6))
    h = nb.math("ADD", h, nb.math("MULTIPLY", _lum(nb, gi.outputs[0]), 0.4))
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.012
    nb.link(h, bp.inputs["Height"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    return m

def mat_paintv(name, palette, rough=0.4, dirt=0.15, metallic=0.0, seed=5.1, vjit=0.08, panel=0.0):
    """Painted wood / metal whose colour comes from a per-building palette (window sashes, doors, trim, cornices)."""
    m, nt, out = _L._nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv(); ob = nb.obj(); P, z = _pos(nb)
    at = _attr(nb)
    col = _L._vmul(nb, _palette(nb, _fr(nb, at, 1.0), palette), nb.math("ADD", 1 - vjit, nb.math("MULTIPLY", _fr(nb, at, seed), 2 * vjit)))
    fine = nb.noise(ob, 30.0, 3, 0.6)
    col = _L._vmul(nb, col, nb.math("ADD", 0.94, nb.math("MULTIPLY", fine, 0.12)))
    col = _weather(nb, col, uvv, ob, z, dirt, dirt, 0.35, 0.25, 0.06, 0.0)
    nb.link(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = metallic
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.0015
    h = fine
    if panel:                                            # raised-and-fielded door panels from UV
        pu = nb.joints(u, panel, 0.05); pv = nb.joints(v, panel * 1.6, 0.05)
        h = nb.math("SUBTRACT", h, nb.math("MULTIPLY", nb.math("MAXIMUM", pu, pv), 4.0))
        bp.inputs["Distance"].default_value = 0.004
    nb.link(h, bp.inputs["Height"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    return m

def mat_window(name, reflect=(0.55, 0.6, 0.62), shop=False, curtain_wall=False):
    """Opaque double-hung glazing for context buildings.  Each pane has UV 0..1 over its whole window and a random "win"
    attribute that picks what is behind the glass: venetian blinds pulled down to a random height, side curtains in one of
    several fabrics, sheers, a dark room with a bit of depth, or (rarely) a lit room.  Fresnel mirror on top, every pane
    tilted a hair differently so reflections break up window to window like real float glass in old sashes."""
    m, nt, out = _L._nt(name); nb = NB(nt)
    uvv, u, v = nb.uv(); ob = nb.obj()
    r = _attr(nb, "win"); r1 = _fr(nb, r, 1.0); r2 = _fr(nb, r, 13.37); r3 = _fr(nb, r, 71.31); r4 = _fr(nb, r, 297.7); r5 = _fr(nb, r, 1031.3)
    geo = nb.n("ShaderNodeNewGeometry")
    # room: dark, lighter toward the floor, faint furniture blobs; brightness varies per window
    base = nb.math("ADD", 0.012, nb.math("MULTIPLY", r3, 0.03))
    room = nb.math("MULTIPLY", base, nb.math("ADD", 0.6, nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, v), 0.8)))
    blob = nb.math("SMOOTHSTEP", 0.55, 0.7, nb.noise(uvv, 2.2, 3, 0.5, sx=1.0, sy=1.0))
    room = nb.math("MULTIPLY", room, nb.math("ADD", 1.0, nb.math("MULTIPLY", blob, 1.2)))
    roomc = nb.mixc(r5, (0.9, 0.85, 0.75), (1.0, 1.0, 1.0))
    roomc = _L._vmul(nb, roomc, room)
    if shop:                                             # lit shop interior: shelves / racks, warm or cool light
        sh = nb.math("SMOOTHSTEP", 0.4, 0.6, nb.noise(uvv, 6.0, 2, 0.5, sx=1.0, sy=0.15))
        rows = nb.math("LESS_THAN", nb.math("FRACT", nb.math("MULTIPLY", v, 5.0)), 0.18)
        lit = nb.math("ADD", 0.25, nb.math("MULTIPLY", nb.math("MAXIMUM", sh, rows), 0.5))
        roomc = nb.mixc(r2, (0.30, 0.25, 0.18), (0.24, 0.25, 0.26))
        roomc = _L._vmul(nb, roomc, nb.math("MULTIPLY", lit, nb.math("ADD", 0.4, nb.math("MULTIPLY", r3, 0.6))))
        roomc = nb.mixc(nb.math("MULTIPLY", nb.math("LESS_THAN", r4, 0.12), 0.85), roomc, (0.01, 0.01, 0.01))   # a few closed
        em_k = 1.0
    else:
        litm = nb.math("GREATER_THAN", r4, 0.93)
        roomc = nb.mixc(litm, roomc, nb.mixc(r2, (0.30, 0.22, 0.13), (0.22, 0.22, 0.20)))
        em_k = 1.0
    emis = roomc
    if curtain_wall:                                     # office floors: ceiling light strip near the top of each pane
        strip = nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.86, 0.9, v), nb.math("GREATER_THAN", r2, 0.35))
        emis = nb.mixc(strip, emis, (0.35, 0.36, 0.36))
    diff = (0.0, 0.0, 0.0); dmask = None
    if not shop and not curtain_wall:
        # blinds: pulled down from the head to a random height (35 % of windows)
        blind_on = nb.math("LESS_THAN", r1, 0.36)
        drop = nb.math("ADD", 0.08, nb.math("MULTIPLY", r2, 0.9))
        bm_ = nb.math("MULTIPLY", blind_on, nb.math("GREATER_THAN", v, nb.math("SUBTRACT", 1.0, drop)))
        slat = nb.math("SMOOTHSTEP", 0.0, 0.25, nb.math("FRACT", nb.math("MULTIPLY", v, 38.0)))
        bcol = nb.mixc(r3, (0.50, 0.48, 0.42), (0.62, 0.60, 0.55))
        bcol = _L._vmul(nb, bcol, nb.math("ADD", 0.7, nb.math("MULTIPLY", slat, 0.3)))
        # curtains: two side panels of a random fabric (25 %), sheers over the whole window (8 %)
        cur_on = nb.math("MULTIPLY", nb.math("GREATER_THAN", r1, 0.36), nb.math("LESS_THAN", r1, 0.62))
        cw = nb.math("ADD", 0.14, nb.math("MULTIPLY", r3, 0.22))
        side = nb.math("MAXIMUM", nb.math("LESS_THAN", u, cw), nb.math("GREATER_THAN", u, nb.math("SUBTRACT", 1.0, cw)))
        cm = nb.math("MULTIPLY", cur_on, side)
        fold = nb.math("ADD", 0.7, nb.math("MULTIPLY", nb.math("ABSOLUTE", nb.math("SINE", nb.math("MULTIPLY", u, 70.0))), 0.3))
        fab = _L._vmul(nb, _palette(nb, r2, [(0.45, 0.40, 0.30), (0.30, 0.06, 0.05), (0.10, 0.14, 0.22), (0.55, 0.52, 0.45),
                                             (0.20, 0.25, 0.15), (0.40, 0.25, 0.12), (0.12, 0.10, 0.09)]), fold)
        sheer = nb.math("GREATER_THAN", r1, 0.92)
        dcol = nb.mixc(bm_, (0.0, 0.0, 0.0), bcol)
        dcol = nb.mixc(cm, dcol, fab)
        dcol = nb.mixc(nb.math("MULTIPLY", sheer, 0.75), dcol, (0.55, 0.54, 0.50))
        dmask = nb.math("MAXIMUM", nb.math("MAXIMUM", bm_, cm), nb.math("MULTIPLY", sheer, 0.75))
        emis = nb.mixc(dmask, emis, (0.0, 0.0, 0.0))
        diff = dcol
    df = nb.n("ShaderNodeBsdfDiffuse")
    if isinstance(diff, tuple): df.inputs["Color"].default_value = (*diff, 1)
    else: nb.link(diff, df.inputs["Color"])
    em = nb.n("ShaderNodeEmission"); nb.link(emis, em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0 * em_k
    add = nb.n("ShaderNodeAddShader"); nb.link(df.outputs[0], add.inputs[0]); nb.link(em.outputs[0], add.inputs[1])
    # per-pane tilt from the window hash
    cx = nb.n("ShaderNodeCombineXYZ")
    for i, rr in enumerate((r2, r3, r5)): nb.link(nb.math("SUBTRACT", rr, 0.5), cx.inputs[i])
    vs = nb.n("ShaderNodeVectorMath"); vs.operation = "SCALE"; nb.link(cx.outputs[0], vs.inputs[0]); vs.inputs["Scale"].default_value = 0.05 if not curtain_wall else 0.02
    wav = nb.noise(ob, 0.8, 2)
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.01; bp.inputs["Strength"].default_value = 0.2; nb.link(wav, bp.inputs["Height"])
    va = nb.n("ShaderNodeVectorMath"); va.operation = "ADD"; nb.link(bp.outputs[0], va.inputs[0]); nb.link(vs.outputs[0], va.inputs[1])
    vn = nb.n("ShaderNodeVectorMath"); vn.operation = "NORMALIZE"; nb.link(va.outputs[0], vn.inputs[0])
    gl = nb.n("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.03; gl.inputs["Color"].default_value = (*reflect, 1)
    nb.link(vn.outputs[0], gl.inputs["Normal"])
    fr = nb.n("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.52; nb.link(vn.outputs[0], fr.inputs["Normal"])
    k = nb.math("ADD", nb.math("MULTIPLY", fr.outputs[0], 1.3), 0.12 if curtain_wall else 0.05, clamp=True)
    if dmask is not None: k = nb.math("MULTIPLY", k, nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", dmask, 0.35)))
    mx = nb.n("ShaderNodeMixShader"); nb.link(k, mx.inputs[0]); nb.link(add.outputs[0], mx.inputs[1]); nb.link(gl.outputs[0], mx.inputs[2])
    nb.link(mx.outputs[0], out.inputs[0])
    return m

def mat_rail(name, color, spacing=0.11, picket=0.035, rails=((0.05, 0.05), (0.95, 0.06)), metal=False):
    """Railing / balustrade on a single quad: UV u in metres along the rail, v 0..1 over its height; gaps transparent."""
    m, nt, out = _L._nt(name); nb = NB(nt)
    uvv, u, v = nb.uv()
    pick = nb.math("LESS_THAN", nb.math("FRACT", nb.math("DIVIDE", u, spacing)), picket / spacing)
    mask = pick
    for (pos, w) in rails:
        mask = nb.math("MAXIMUM", mask, nb.math("LESS_THAN", nb.math("ABSOLUTE", nb.math("SUBTRACT", v, pos)), w / 2))
    bs = nb.n("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = 0.45 if metal else 0.55; bs.inputs["Metallic"].default_value = 0.5 if metal else 0.0
    tr = nb.n("ShaderNodeBsdfTransparent")
    mx = nb.n("ShaderNodeMixShader"); nb.link(mask, mx.inputs[0]); nb.link(tr.outputs[0], mx.inputs[1]); nb.link(bs.outputs[0], mx.inputs[2])
    nb.link(mx.outputs[0], out.inputs[0])
    return m

def mat_sign(name):
    """Shop sign band: painted board in a per-shop colour with a band of contrasting 'lettering' (blocky noise) in the middle."""
    m, nt, out = _L._nt(name); nb = NB(nt)
    uvv, u, v = nb.uv(); r = _attr(nb, "win")
    bg = _palette(nb, _fr(nb, r, 1.0), [(0.02, 0.02, 0.02), (0.20, 0.02, 0.02), (0.02, 0.06, 0.03), (0.02, 0.03, 0.10), (0.55, 0.52, 0.45),
                                       (0.30, 0.15, 0.05), (0.06, 0.06, 0.06), (0.45, 0.33, 0.08)])
    fg = _palette(nb, _fr(nb, r, 7.7), [(0.75, 0.73, 0.68), (0.62, 0.45, 0.12), (0.75, 0.73, 0.68), (0.03, 0.03, 0.03)])
    # lettering: square-ish cells in a band, on/off by noise -> reads as text at a distance
    cell = nb.n("ShaderNodeTexVoronoi"); cell.feature = "F1"; cell.distance = "CHEBYCHEV"; cell.inputs["Scale"].default_value = 1.0
    mp = nb.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (7.0, 3.0, 1.0); nb.link(uvv, mp.inputs[0]); nb.link(mp.outputs[0], cell.inputs["Vector"])
    on = nb.math("GREATER_THAN", nb.math("FRACT", nb.math("MULTIPLY", _lum(nb, cell.outputs["Color"]), 9.0)), 0.3)
    band = nb.math("MULTIPLY", nb.math("GREATER_THAN", v, 0.2), nb.math("LESS_THAN", v, 0.8))
    edge = nb.math("MULTIPLY", nb.math("GREATER_THAN", u, 0.6), nb.math("LESS_THAN", nb.math("FRACT", nb.math("MULTIPLY", u, 0.13)), 0.75))
    txt = nb.math("MULTIPLY", nb.math("MULTIPLY", on, band), edge)
    col = nb.mixc(txt, bg, fg)
    bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.4
    nb.link(bs.outputs[0], out.inputs[0])
    return m

def mat_ac(name):
    """Window air-conditioner: off-white painted steel case with louvred front."""
    m, nt, out = _L._nt(name); nb = NB(nt)
    uvv, u, v = nb.uv(); ob = nb.obj()
    r = _attr(nb, "bldg")
    col = nb.mixc(nb.math("GREATER_THAN", _fr(nb, r, 31.3), 0.7), (0.55, 0.54, 0.50), (0.42, 0.42, 0.41))
    lv = nb.math("FRACT", nb.math("DIVIDE", v, 0.025))
    col = _L._vmul(nb, col, nb.math("ADD", 0.75, nb.math("MULTIPLY", lv, 0.25)))
    st = nb.noise(uvv, 1.0, 4, 0.6, sx=6.0, sy=0.5)
    col = nb.mixc(nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.5, 0.8, st), 0.5), col, (0.12, 0.10, 0.08))
    bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.45
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.004; nb.link(lv, bp.inputs["Height"]); nb.link(bp.outputs[0], bs.inputs["Normal"])
    nb.link(bs.outputs[0], out.inputs[0])
    return m

BRICK = (0.235, 0.085, 0.055)
PAINT_TRIM = [(0.70, 0.69, 0.65)] * 6 + [(0.62, 0.58, 0.47), (0.035, 0.06, 0.045), (0.025, 0.025, 0.025), (0.16, 0.035, 0.03), (0.34, 0.34, 0.33), (0.66, 0.65, 0.60)]
SASH_BRICK = [(0.70, 0.69, 0.65)] * 5 + [(0.025, 0.025, 0.025), (0.03, 0.055, 0.04), (0.62, 0.58, 0.47), (0.16, 0.035, 0.03)]
DOORS = [(0.012, 0.012, 0.012), (0.012, 0.012, 0.012), (0.02, 0.06, 0.035), (0.22, 0.025, 0.02), (0.02, 0.03, 0.08), (0.16, 0.08, 0.035),
         (0.65, 0.64, 0.60), (0.09, 0.045, 0.02), (0.25, 0.20, 0.06)]
def materials(M):
    BR1 = [(0.235, 0.085, 0.055), (0.20, 0.075, 0.05), (0.26, 0.10, 0.065), (0.22, 0.09, 0.07), (0.18, 0.068, 0.05), (0.25, 0.08, 0.05)]
    BR2 = [(0.17, 0.065, 0.045), (0.14, 0.06, 0.045), (0.16, 0.075, 0.06), (0.19, 0.07, 0.05), (0.13, 0.07, 0.055)]
    BR3 = [(0.30, 0.13, 0.075), (0.26, 0.12, 0.08), (0.33, 0.15, 0.09), (0.24, 0.10, 0.065), (0.28, 0.16, 0.11), (0.22, 0.12, 0.09)]
    CL0 = [(0.58, 0.53, 0.40), (0.62, 0.55, 0.30), (0.50, 0.45, 0.36), (0.68, 0.67, 0.63), (0.55, 0.47, 0.38)]
    CL1 = [(0.25, 0.32, 0.37), (0.20, 0.23, 0.26), (0.38, 0.38, 0.36), (0.07, 0.10, 0.16), (0.32, 0.40, 0.45)]
    CL2 = [(0.33, 0.36, 0.27), (0.20, 0.22, 0.13), (0.06, 0.11, 0.07), (0.25, 0.06, 0.04), (0.45, 0.33, 0.10), (0.40, 0.42, 0.33)]
    CL3 = [(0.68, 0.67, 0.63), (0.64, 0.63, 0.58), (0.50, 0.51, 0.50), (0.35, 0.31, 0.26), (0.60, 0.60, 0.56)]
    SL = [(0.10, 0.10, 0.11), (0.085, 0.09, 0.10), (0.12, 0.11, 0.12), (0.12, 0.10, 0.11), (0.11, 0.12, 0.10), (0.075, 0.075, 0.08)]
    SH = [(0.06, 0.06, 0.06), (0.13, 0.13, 0.13), (0.12, 0.085, 0.06), (0.16, 0.14, 0.12), (0.075, 0.09, 0.075), (0.10, 0.10, 0.11), (0.13, 0.06, 0.045)]
    RF = [(0.58, 0.58, 0.56), (0.36, 0.36, 0.35), (0.06, 0.06, 0.06), (0.30, 0.27, 0.22), (0.48, 0.48, 0.47), (0.22, 0.22, 0.21)]
    brick = dict(sat=1.0, vjit=0.14, nstrength=1.3, streak=0.3, ground=0.7, ao=0.45, ao_dist=0.5, mottle=0.16, soot=0.25)
    clap = dict(sat=0.3, keep=0.25, vjit=0.08, lap=0.115, lapk=0.5, nstrength=0.4, streak=0.18, ground=0.6, ao=0.4, ao_dist=0.4, mottle=0.06, rough_min=0.45)
    M.update({
        "c_brick1": mat_var("Ctx_Brick_Harvard", "red_brick_03", 0.945, BR1, shift=(0.4, 6 / 14), **brick),
        "c_brick2": mat_var("Ctx_Brick_Dark", "red_brick_03", 0.945, BR2, shift=(0.6, 4 / 14), **brick),
        "c_brick3": mat_var("Ctx_Brick_Common", "brick_wall_02", 1.34, BR3, shift=(3 / 7, 8 / 20), **brick),
        "c_clap0": mat_var("Ctx_Clapboard_Light", "painted_plaster_wall", 2.0, CL0, **clap),
        "c_clap1": mat_var("Ctx_Clapboard_Blue", "painted_plaster_wall", 2.0, CL1, **clap),
        "c_clap2": mat_var("Ctx_Clapboard_Earth", "painted_plaster_wall", 2.0, CL2, **clap),
        "c_clap3": mat_var("Ctx_Clapboard_White", "painted_plaster_wall", 2.0, CL3, **clap),
        "c_shwall": mat_var("Ctx_Shingle_Siding", "roof_slates_02", 3.6, [(0.20, 0.15, 0.10), (0.27, 0.26, 0.24), (0.30, 0.33, 0.36), (0.16, 0.12, 0.09), (0.45, 0.44, 0.40)],
                            sat=0.4, keep=0.7, vjit=0.1, nstrength=1.2, streak=0.2, ground=0.6, ao=0.4, mottle=0.1, shift=(0.3, 9 / 26)),
        "c_modern": mat_var("Ctx_Precast_Modern", "concrete_floor_worn_001", 3.0, [(0.50, 0.49, 0.46), (0.58, 0.56, 0.50), (0.42, 0.42, 0.41), (0.46, 0.42, 0.36)],
                            sat=0.3, keep=0.8, nstrength=0.4, rough_min=0.5, streak=0.4, ground=0.4, ao=0.5, mottle=0.12, seams=0.0),
        "c_lime": mat_pbr("Ctx_Limestone_Trim", "white_plaster_02", 1.5, (0.52, 0.49, 0.43), sat=0.5, streak=0.4, ao=0.55, ao_dist=0.3, mottle=0.14),
        "c_trim": mat_paintv("Ctx_Window_Trim", PAINT_TRIM, rough=0.4, dirt=0.15),
        "c_sash": mat_paintv("Ctx_Sash_Paint", SASH_BRICK, rough=0.35, dirt=0.12, seed=9.3),
        "c_glass": mat_window("Ctx_Window_Glass"),
        "c_shopglass": mat_window("Ctx_Shop_Glazing", reflect=(0.6, 0.63, 0.64), shop=True),
        "c_cwglass": mat_window("Ctx_Curtainwall_Glass", reflect=(0.45, 0.55, 0.6), curtain_wall=True),
        "c_storm": mat_glass("Ctx_Storm_Glass", tint=(0.9, 0.92, 0.92), reflect=0.8, dark=1.0),
        "c_spandrel": mat_pbr("Ctx_Spandrel_Panel", "concrete_floor_worn_001", 3.0, (0.13, 0.14, 0.15), sat=0.2, nstrength=0.3, rough_min=0.25, streak=0.2, metallic=0.4),
        "c_mullion": mat_paintv("Ctx_Mullion", [(0.55, 0.56, 0.56), (0.05, 0.05, 0.05), (0.10, 0.075, 0.05), (0.35, 0.36, 0.37)], rough=0.35, metallic=0.7, dirt=0.05),
        "c_slate": mat_roofing("Ctx_Roof_Slate", SL, 0.17, 0.30, gap=0.006, var=0.25, grain=0.35, step=0.5, moss=0.15),
        "c_shingle": mat_roofing("Ctx_Roof_Asphalt_Shingle", SH, 0.14, 0.33, gap=0.012, var=0.14, grain=0.45, rough=0.85, step=0.4, streak=0.4, seed=11.3),
        "c_ridge": mat_paintv("Ctx_Roof_Ridge_Cap", [(0.06, 0.06, 0.06), (0.10, 0.10, 0.10), (0.09, 0.07, 0.06)], rough=0.7, dirt=0.2),
        "c_roofflat": mat_var("Ctx_Roof_Membrane", "concrete_floor_worn_001", 3.0, RF, sat=0.2, keep=0.7, vjit=0.1, seams=0.45,
                              streak=0.0, ao=0.65, ao_dist=1.0, mottle=0.2, nstrength=0.5, rough_min=0.5),
        "c_porch": mat_paintv("Ctx_Porch_Deck", [(0.20, 0.21, 0.22), (0.30, 0.28, 0.24), (0.12, 0.10, 0.08), (0.40, 0.40, 0.38)], rough=0.6, dirt=0.3),
        "c_found": mat_pbr("Ctx_Foundation", "concrete_wall_003", 2.5, (0.25, 0.24, 0.22), sat=0.4, streak=0.4, ao=0.5, mottle=0.2),
        "c_corn": mat_paintv("Ctx_Cornice", [(0.62, 0.60, 0.53), (0.08, 0.10, 0.08), (0.20, 0.15, 0.10), (0.35, 0.34, 0.31), (0.60, 0.59, 0.55), (0.12, 0.05, 0.03)], rough=0.45, dirt=0.3),
        "c_bracket": None,                                # micro-detail keys share the material of their parent part (set below)
        "c_muntin": None,
        "c_gutter": mat_paintv("Ctx_Gutter_Downspout", [(0.62, 0.62, 0.60), (0.12, 0.08, 0.05), (0.30, 0.30, 0.30), (0.15, 0.10, 0.06)], rough=0.35, metallic=0.4, dirt=0.25),
        "c_ac": mat_ac("Ctx_Window_AC"),
        "c_iron": mat_paint("Ctx_Black_Iron", (0.018, 0.018, 0.018), rough=0.5, metallic=0.4, dirt=0.25),
        "c_irail": mat_rail("Ctx_Iron_Railing", (0.015, 0.015, 0.015), spacing=0.12, picket=0.02, rails=((0.04, 0.04), (0.96, 0.06)), metal=True),
        "c_prail": mat_rail("Ctx_Porch_Balustrade", (0.66, 0.65, 0.61), spacing=0.13, picket=0.045, rails=((0.06, 0.08), (0.94, 0.1))),
        "c_fan": mat_flat("Ctx_Fan_Grille", (0.02, 0.02, 0.022), 0.5),
        "c_vent": mat_paint("Ctx_Roof_Vent", (0.35, 0.35, 0.35), rough=0.4, metallic=0.7, dirt=0.3),
        "c_sign": mat_sign("Ctx_Shop_Sign"),
        "c_glass_shop_frame": None,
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
        "c_white": mat_pbr("Painted_Wood_White", "painted_plaster_wall", 2.0, (0.68, 0.67, 0.63), sat=0.2, streak=0.25, ao=0.4, mottle=0.06, rot2=0.0),
        "c_shutter0": mat_paintv("Shutter_Dark", [(0.02, 0.022, 0.02), (0.02, 0.05, 0.03), (0.03, 0.04, 0.07), (0.12, 0.03, 0.025), (0.05, 0.05, 0.05)], rough=0.45, dirt=0.1, seed=17.0),
        "c_shutter1": mat_paint("Shutter_Green", (0.02, 0.05, 0.03), rough=0.45, dirt=0.1),
        "c_door": mat_paintv("Door_Paint", DOORS, rough=0.28, dirt=0.06, seed=23.0, panel=0.42),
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
    M["c_bracket"] = M["c_corn"]; M["c_muntin"] = M["c_sash"]; M["c_glass_shop_frame"] = M["c_mullion"]
    M["c_dentil"] = M["c_corn"]; M["c_hmuntin"] = M["c_trim"]

MICRO_KEYS = ("c_muntin", "c_hmuntin", "c_bracket", "c_gutter", "c_ac", "c_iron", "c_irail", "c_prail", "c_fan", "c_vent", "c_dentil")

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
class Tagger:
    """Writes a per-building random value into a FACE float attribute ("bldg") of every face created between begin() and
    end(); applied in one pass at the end (faces are appended in creation order, so index ranges identify them)."""
    def __init__(self, B): self.B = B; self.ranges = []; self.snap = {}
    def begin(self): self.snap = {k: len(bm.faces) for k, bm in self.B.bm.items()}
    def end(self, val):
        for k, bm in self.B.bm.items():
            s = self.snap.get(k, 0); e = len(bm.faces)
            if e > s: self.ranges.append((k, s, e, val))
    def apply(self, name="bldg"):
        by = {}
        for k, s, e, v in self.ranges: by.setdefault(k, []).append((s, e, v))
        for k, lst in by.items():
            bm = self.B.bm[k]; lay = bm.faces.layers.float.get(name) or bm.faces.layers.float.new(name)
            bm.faces.ensure_lookup_table(); fs = bm.faces
            for s, e, v in lst:
                for i in range(s, min(e, len(fs))): fs[i][lay] = v

_WINL = {}
def _winlayer(B, m):
    bm, _ = B._get(m)
    if _WINL.get(m, (None,))[0] is not bm:
        _WINL[m] = (bm, bm.faces.layers.float.get("win") or bm.faces.layers.float.new("win"))
    return _WINL[m][1]

def pane(B, F, s0, s1, z0, z1, d, r, u0=0.0, u1=1.0, v0=0.0, v1=1.0, m="c_glass"):
    lay = _winlayer(B, m)
    f = B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    if f is not None: f[lay] = r
    return f

def wq(B, m, F, s0, s1, z0, z1, d=0.0):
    if s1 - s0 > 1e-3 and z1 - z0 > 1e-3: B.poly(m, [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)])

def ring(B, m, F, s0, s1, z0, z1, w, d0, d1, outer=False, wb=None, bottom=True):
    """Rectangular frame member: front faces at d0 plus the inner (and optionally outer) returns back to d1."""
    wb = w if wb is None else wb
    o = ((s0, z0), (s1, z0), (s1, z1), (s0, z1)); i = ((s0 + w, z0 + wb), (s1 - w, z0 + wb), (s1 - w, z1 - w), (s0 + w, z1 - w))
    if not bottom: i = ((s0 + w, z0), (s1 - w, z0), (s1 - w, z1 - w), (s0 + w, z1 - w))
    for k in range(4):
        if k == 0 and not bottom: continue
        a, b = o[k], o[(k + 1) % 4]; c, d = i[(k + 1) % 4], i[k]
        B.poly(m, [F.p(a[0], d0, a[1]), F.p(b[0], d0, b[1]), F.p(c[0], d0, c[1]), F.p(d[0], d0, d[1])])
        B.poly(m, [F.p(d[0], d0, d[1]), F.p(c[0], d0, c[1]), F.p(c[0], d1, c[1]), F.p(d[0], d1, d[1])])
        if outer: B.poly(m, [F.p(b[0], d0, b[1]), F.p(a[0], d0, a[1]), F.p(a[0], d1, a[1]), F.p(b[0], d1, b[1])])

def vbar(B, m, F, s, z0, z1, d, w=0.024, dep=0.03):
    a, b = s - w / 2, s + w / 2
    B.poly(m, [F.p(a, d, z0), F.p(b, d, z0), F.p(b, d, z1), F.p(a, d, z1)])
    B.poly(m, [F.p(a, d - dep, z0), F.p(a, d, z0), F.p(a, d, z1), F.p(a, d - dep, z1)])
    B.poly(m, [F.p(b, d, z0), F.p(b, d - dep, z0), F.p(b, d - dep, z1), F.p(b, d, z1)])

def hbar(B, m, F, s0, s1, z, d, w=0.024, dep=0.03):
    a, b = z - w / 2, z + w / 2
    B.poly(m, [F.p(s0, d, a), F.p(s1, d, a), F.p(s1, d, b), F.p(s0, d, b)])
    B.poly(m, [F.p(s0, d, b), F.p(s1, d, b), F.p(s1, d - dep, b), F.p(s0, d - dep, b)])
    B.poly(m, [F.p(s0, d - dep, a), F.p(s1, d - dep, a), F.p(s1, d, a), F.p(s0, d, a)])

def sash(B, F, s0, s1, z0, z1, d, nx, ny, r, ua, ub, va, vb, fm, mm, w=0.048, wb=None, gm="c_glass"):
    """One sash: frame ring, glass set back in it, glazing bars (nx x ny panes).  ua..vb: the pane's UV within its window."""
    if s1 - s0 < 0.15 or z1 - z0 < 0.15: return
    ring(B, fm, F, s0, s1, z0, z1, w, d, d - 0.045, wb=wb)
    g0, g1, h0, h1 = s0 + w, s1 - w, z0 + (wb if wb is not None else w), z1 - w
    W, Hh = s1 - s0, z1 - z0
    pane(B, F, g0, g1, h0, h1, d - 0.03, r, ua + (ub - ua) * w / W, ub - (ub - ua) * w / W, va + (vb - va) * (h0 - z0) / Hh, vb - (vb - va) * w / Hh, gm)
    for i in range(1, nx): vbar(B, mm, F, g0 + (g1 - g0) * i / nx, h0, h1, d - 0.012)
    for j in range(1, ny): hbar(B, mm, F, g0, g1, h0 + (h1 - h0) * j / ny, d - 0.012)

STYLES = {   # bay, window w, window h, ground-floor h, floor h, sill
    "brick": (2.9, 1.05, 2.0, 4.2, 3.6, 0.85),
    "house": (2.4, 0.82, 1.55, 3.0, 2.9, 0.8),
    "modern": (1.6, 1.32, 1.85, 4.5, 3.8, 0.9),
    "gothic": (4.2, 1.5, 5.2, 7.5, 6.0, 1.6),
}
SHOP_ZONES = []          # (x0, x1, y0, y1): ground floors become shopfronts (Harvard Square, Mass Ave) - filled in below
LANDMARKS = {}           # BldgID -> overrides, see end of file

def opening_gothic(B, F, a, b, zb, zt, wall, r):
    d = 0.3
    for s_ in (a, b):
        B.poly(wall, [F.p(s_, 0, zb), F.p(s_, -d, zb), F.p(s_, -d, zt), F.p(s_, 0, zt)])
    B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -d, zt), F.p(a, -d, zt)])
    B.poly("c_lime", [F.p(a, 0, zb), F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, 0, zb)])
    m_, h_ = (a + b) / 2, (b - a) * 0.75
    lay = _winlayer(B, "c_glass")
    f = B.poly("c_glass", [F.p(a, -d, zb), F.p(b, -d, zb), F.p(b, -d, zt), F.p(m_, -d, zt + h_), F.p(a, -d, zt)],
               [(0, 0), (1, 0), (1, 0.85), (0.5, 1.0), (0, 0.85)])
    if f is not None: f[lay] = r
    B.poly("c_lime", [F.p(a - 0.15, 0.03, zt), F.p(a, 0.03, zt), F.p(m_, 0.03, zt + h_), F.p(b, 0.03, zt), F.p(b + 0.15, 0.03, zt), F.p(m_, 0.03, zt + h_ + 0.25)])
    B.fbox("c_lime", F, m_ - 0.05, m_ + 0.05, -d, -d + 0.06, zb, zt + h_ * 0.8)
    B.fbox("c_lime", F, a - 0.1, b + 0.1, -0.02, 0.08, zb - 0.12, zb)
    for k in range(1, int((zt - zb) / 1.1) + 1): hbar(B, "c_iron", F, a, b, zb + k * (zt - zb) / (int((zt - zb) / 1.1) + 1), -d + 0.02, 0.02, 0.02)

def ac_unit(B, F, a2, b2, z0, dr):
    c = (a2 + b2) / 2; w = min(0.64, b2 - a2 - 0.1)
    B.fbox("c_ac", F, c - w / 2, c + w / 2, -dr - 0.35, 0.2, z0, z0 + 0.40)
    if c - w / 2 > a2 + 0.01: wq(B, "c_ac", F, a2, c - w / 2, z0, z0 + 0.40, -dr - 0.05)        # accordion side panels
    if c + w / 2 < b2 - 0.01: wq(B, "c_ac", F, c + w / 2, b2, z0, z0 + 0.40, -dr - 0.05)

def window(B, F, a, b, zb, zt, S, wall, r, ac=False):
    """A real window in a wall opening: reveals, sill/lintel or casing per style, frame, double-hung sashes (upper sash on
    the outer track, lower on the inner) with glazing bars, per-window interior shader; optional window AC unit."""
    st = S["style"]
    if st == "gothic": opening_gothic(B, F, a, b, zb, zt, wall, r); return
    dr = S["dr"]; fm = S["sash"]
    jm = "c_trim" if st == "house" else wall
    B.poly(jm, [F.p(a, 0, zb), F.p(a, -dr, zb), F.p(a, -dr, zt), F.p(a, 0, zt)])
    B.poly(jm, [F.p(b, -dr, zb), F.p(b, 0, zb), F.p(b, 0, zt), F.p(b, -dr, zt)])
    B.poly(jm, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -dr, zt), F.p(a, -dr, zt)])
    if st == "brick":
        B.fbox("c_lime", F, a - 0.07, b + 0.07, -dr, 0.06, zb - 0.1, zb)                       # stone sill
        L = S["lintel"]
        if L == "stone": B.fbox("c_lime", F, a - 0.1, b + 0.1, 0.0, 0.025, zt, zt + 0.26)
        elif L == "keystone":
            B.fbox("c_lime", F, a - 0.1, b + 0.1, 0.0, 0.02, zt, zt + 0.24)
            c = (a + b) / 2; B.hexa("c_lime", [F.p(c - 0.09, 0.06, zt - 0.06), F.p(c + 0.09, 0.06, zt - 0.06), F.p(c + 0.09, 0.0, zt - 0.06), F.p(c - 0.09, 0.0, zt - 0.06),
                                             F.p(c - 0.14, 0.06, zt + 0.3), F.p(c + 0.14, 0.06, zt + 0.3), F.p(c + 0.14, 0.0, zt + 0.3), F.p(c - 0.14, 0.0, zt + 0.3)])
        elif L == "arch": B.fbox(wall, F, a - 0.08, b + 0.08, 0.0, 0.018, zt, zt + 0.23)       # soldier-course flat arch
        elif L == "hood":
            B.fbox("c_lime", F, a - 0.14, b + 0.14, 0.0, 0.09, zt + 0.02, zt + 0.2); B.fbox("c_lime", F, a - 0.18, b + 0.18, 0.0, 0.14, zt + 0.2, zt + 0.27)
    elif st == "house":
        B.poly("c_trim", [F.p(a, 0, zb), F.p(a, -dr, zb), F.p(b, -dr, zb), F.p(b, 0, zb)])
        ring(B, "c_trim", F, a - 0.1, b + 0.1, zb, zt + 0.1, 0.1, 0.028, 0.0, outer=True, bottom=False)   # flat casing
        B.fbox("c_trim", F, a - 0.15, b + 0.15, -0.02, 0.07, zb - 0.05, zb)                     # sill
        B.fbox("c_trim", F, a - 0.15, b + 0.15, 0.0, 0.07, zt + 0.1, zt + 0.17)                  # drip cap
        if S.get("shutters"):
            B.fbox("c_shutter0", F, a - 0.5, a - 0.1, 0.0, 0.035, zb, zt + 0.08); B.fbox("c_shutter0", F, b + 0.1, b + 0.5, 0.0, 0.035, zb, zt + 0.08)
    else:
        B.poly(wall, [F.p(a, 0, zb), F.p(a, -dr, zb), F.p(b, -dr, zb), F.p(b, 0, zb)])
        B.fbox("alu", F, a - 0.02, b + 0.02, -0.03, 0.04, zb - 0.06, zb)                       # metal sill flashing
    fw = 0.055 if st != "modern" else 0.05
    ring(B, fm, F, a, b, zb, zt, fw, -dr + 0.012, -dr - 0.07)
    a2, b2, zb2, zt2 = a + fw, b - fw, zb + fw, zt - fw
    W, Hh = b2 - a2, zt2 - zb2
    if S["win"] == "dh":
        zm = (zb2 + zt2) / 2; nx, ny = S["mun"]
        vm = (zm - 0.025 - zb2) / Hh
        sash(B, F, a2, b2, zm - 0.025, zt2, -dr - 0.005, nx, ny, r, 0, 1, vm, 1, fm, S["mm"])
        lift = 0.0
        if ac: lift = 0.42; ac_unit(B, F, a2, b2, zb2, dr)
        sash(B, F, a2, b2, zb2 + lift, zm + 0.025 + lift, -dr - 0.05, nx, ny, r, 0, 1, lift / Hh, (zm + 0.025 - zb2 + lift) / Hh, fm, S["mm"], wb=0.07)
        if S.get("storm"):                                                                     # aluminium storm sash outside
            ring(B, "alu", F, a + 0.005, b - 0.005, zb + 0.005, zt - 0.005, 0.035, -0.012, -0.05)
            hbar(B, "alu", F, a + 0.04, b - 0.04, zm, -0.015, 0.035, 0.03)
            B.poly("c_storm", [F.p(a + 0.04, -0.03, zb + 0.04), F.p(b - 0.04, -0.03, zb + 0.04), F.p(b - 0.04, -0.03, zt - 0.04), F.p(a + 0.04, -0.03, zt - 0.04)])
    else:                                                                                       # fixed / awning units (modern)
        zt3 = zt2 - 0.5 if Hh > 1.6 else zt2
        pane(B, F, a2, b2, zb2, zt3, -dr - 0.03, r, 0, 1, 0, (zt3 - zb2) / Hh)
        if zt3 < zt2:
            hbar(B, fm, F, a2, b2, zt3, -dr - 0.005, 0.05, 0.05)
            pane(B, F, a2, b2, zt3 + 0.025, zt2, -dr - 0.03, r, 0, 1, (zt3 - zb2) / Hh, 1)
        if W > 1.4: vbar(B, fm, F, (a2 + b2) / 2, zb2, zt2, -dr - 0.005, 0.05, 0.05)

def entrance(B, F, c, S, wall, rnd, z0=0.45):
    """Front door: panelled door in a projecting surround (stone for brick, painted wood for houses), fanlight/transom,
    granite stoop with iron railings."""
    st = S["style"]; dw = 1.2 if st == "brick" else 0.95; sm = "c_lime" if st == "brick" else "c_trim"
    dt = z0 + 2.3; pj = 0.3 if st == "brick" else 0.12
    B.fbox(sm, F, c - dw / 2 - 0.3, c - dw / 2, 0.0, pj, z0, dt + 0.7)                        # pilasters
    B.fbox(sm, F, c + dw / 2, c + dw / 2 + 0.3, 0.0, pj, z0, dt + 0.7)
    B.poly(sm, [F.p(c - dw / 2, pj, dt), F.p(c - dw / 2, 0.02, dt), F.p(c - dw / 2, 0.02, z0), F.p(c - dw / 2, pj, z0)])
    B.poly(sm, [F.p(c + dw / 2, 0.02, dt), F.p(c + dw / 2, pj, dt), F.p(c + dw / 2, pj, z0), F.p(c + dw / 2, 0.02, z0)])
    B.fbox(sm, F, c - dw / 2 - 0.42, c + dw / 2 + 0.42, 0.0, pj + 0.12, dt + 0.7, dt + 0.95)   # entablature
    if rnd.random() < 0.4:                                                                     # pediment
        B.hexa(sm, [F.p(c - dw / 2 - 0.45, pj + 0.14, dt + 0.95), F.p(c + dw / 2 + 0.45, pj + 0.14, dt + 0.95), F.p(c + dw / 2 + 0.45, 0, dt + 0.95), F.p(c - dw / 2 - 0.45, 0, dt + 0.95),
                    F.p(c - 0.02, pj + 0.14, dt + 1.5), F.p(c + 0.02, pj + 0.14, dt + 1.5), F.p(c + 0.02, 0, dt + 1.5), F.p(c - 0.02, 0, dt + 1.5)])
    B.poly("c_door", [F.p(c - dw / 2, 0.02, z0), F.p(c + dw / 2, 0.02, z0), F.p(c + dw / 2, 0.02, dt), F.p(c - dw / 2, 0.02, dt)],
           [(0, 0), (dw, 0), (dw, dt - z0), (0, dt - z0)])
    B.poly(sm, [F.p(c - dw / 2, 0.02, dt), F.p(c + dw / 2, 0.02, dt), F.p(c + dw / 2, pj, dt), F.p(c - dw / 2, pj, dt)])
    pane(B, F, c - dw / 2, c + dw / 2, dt + 0.08, dt + 0.62, 0.025, rnd.random() * 0.3 + 0.62)   # transom light (no blind)
    hbar(B, "c_trim", F, c - dw / 2, c + dw / 2, dt + 0.04, 0.05, 0.08, 0.03)
    for k in range(3): vbar(B, "c_muntin", F, c - dw / 2 + dw * (k + 1) / 4, dt + 0.08, dt + 0.62, 0.04, 0.025, 0.02)
    if z0 > 0.1:
        n = max(2, int(round(z0 / 0.16)))
        for k in range(n):
            B.fbox("g_curb", F, c - dw / 2 - 0.45, c + dw / 2 + 0.45, 0.0, pj + 0.3 * (n - k), z0 * k / n, z0 * (k + 1) / n)
        D = pj + 0.3 * n
        for s in (c - dw / 2 - 0.4, c + dw / 2 + 0.4):                                           # iron stoop railings
            B.poly("c_irail", [F.p(s, D, 0.12), F.p(s, pj, z0), F.p(s, pj, z0 + 0.92), F.p(s, D, 0.12 + 0.92)],
                   [(0, 0), (D - pj, 0), (D - pj, 1), (0, 1)])
            B.fbox("c_iron", F, s - 0.025, s + 0.025, D - 0.05, D, 0.0, 1.05)

# ---------------------------------------------------------------- facades
def make_spec(style, wall, rnd, He, A, bid):
    S = {"style": style, "wall": wall, "dims": STYLES[style]}
    if style == "brick":
        S.update(dr=0.23, sash="c_sash", mm="c_muntin", win="dh", mun=rnd.choice([(3, 2), (3, 2), (2, 1), (1, 1), (2, 2), (3, 3)]),
                 lintel=rnd.choice(["stone", "stone", "arch", "keystone", "hood", "arch"]), belts=rnd.random() < 0.6,
                 cornice=rnd.choice(["bracket", "stone", "corbel", "stone", "bracket"]), ac=0.07 if He < 24 else 0.02,
                 fire=(9 < He < 25 and A > 150 and rnd.random() < 0.3), quoins=rnd.random() < 0.15)
    elif style == "house":
        S.update(dr=0.1, sash="c_trim", mm="c_hmuntin", win="dh", mun=rnd.choice([(1, 1), (1, 1), (2, 1), (3, 2), (2, 2), (1, 1)]),
                 storm=rnd.random() < 0.55, shutters=rnd.random() < 0.3, ac=0.05)
        S["dims"] = (rnd.uniform(2.2, 2.7), rnd.uniform(0.78, 0.9), rnd.uniform(1.45, 1.65), 3.0, 2.95, 0.8)
    elif style == "modern":
        S.update(dr=0.16, sash="c_mullion", mm="c_mullion", win="fixed", mun=(1, 1), ac=0.0,
                 cw=(wall == "c_modern" and rnd.random() < 0.5))
    else:
        S.update(dr=0.3, sash="c_trim", mm="c_trim", win="dh", mun=(1, 1), ac=0.0)
    return S

def facade(B, F, L, He, S, rnd, z_start=0.0, door=False, skip=(), plinth=True):
    """Punched-window wall: horizontal solid bands + piers around real openings; water table, belt courses, entrance."""
    st = S["style"]; wall = S["wall"]
    bay, ww, wh, fg, fh, sill = S["dims"]
    if L < 2.0 or He - z_start < 2.6:
        wq(B, wall, F, 0, L, z_start, He); return []
    rows = []; z = z_start; k = 0 if z_start == 0 else 1
    while True:
        h = fg if k == 0 else fh
        if z + min(h, wh + sill + 0.3) > He - 0.2: break
        zb = z + (sill if k else max(sill, 0.75)); zt = min(zb + wh + (0.3 if k == 0 and st in ("brick", "modern") else 0), z + h - 0.4, He - (1.2 if st == "gothic" else 0.45))
        if zt - zb > 0.8: rows.append((zb, zt, z))
        z += h; k += 1
    n = int((L - 0.9) // bay)
    if n < 1 or not rows:
        wq(B, wall, F, 0, L, z_start, He); return []
    margin = (L - n * bay) / 2
    blind = 0.07 if st in ("brick", "house") else 0.0
    if S.get("outbldg"): blind = 0.5
    sk = set(i for i in range(n) if rnd.random() < blind)
    dcol = None
    if door and z_start == 0 and st in ("brick", "house") and n >= 1:
        dcol = n // 2; sk.add(dcol)
    def clear(a, b): return all(b < s0 or a > s1 for (s0, s1) in skip)
    if st == "modern": cols = [(margin + i * bay + 0.16, margin + (i + 1) * bay - 0.16) for i in range(n)]
    else: cols = [(margin + i * bay + (bay - ww) / 2, margin + i * bay + (bay + ww) / 2) for i in range(n) if i not in sk]
    cols = [c for c in cols if clear(*c)]
    zs = [z_start]
    for zb, zt, _ in rows: zs += [zb, zt]
    zs.append(He)
    for j in range(0, len(zs) - 1, 2): wq(B, wall, F, 0, L, zs[j], zs[j + 1])
    for ri, (zb, zt, zf) in enumerate(rows):
        cur = 0.0
        for (a, b) in cols:
            wq(B, wall, F, cur, a, zb, zt)
            window(B, F, a, b, zb, zt, S, wall, rnd.random(), ac=(ri > 0 and S["win"] == "dh" and rnd.random() < S.get("ac", 0)))
            cur = b
        wq(B, wall, F, cur, L, zb, zt)
    if st in ("brick", "gothic"):
        if plinth and z_start == 0: B.fbox("g_curb", F, -0.04, L + 0.04, 0.0, 0.07, 0.0, 0.62)                  # granite water table
        if S.get("belts") and len(rows) > 1:
            for zb, zt, zf in rows[1:]: B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.05, zf - 0.1, zf + 0.06)
        if S.get("quoins"):
            for s0 in (0.0, L - 0.55):
                zq = z_start + 0.62
                while zq < He - 0.8:
                    w_ = 0.55 if int(zq / 0.35) % 2 == 0 else 0.35
                    B.fbox("c_lime", F, s0 if s0 == 0 else L - w_, w_ if s0 == 0 else L, 0.0, 0.03, zq, zq + 0.33); zq += 0.36
    elif st == "modern" and plinth:
        B.fbox("g_curb", F, -0.02, L + 0.02, 0.0, 0.04, 0.0, 0.45)
    elif st == "house" and z_start == 0:
        B.fbox("c_found", F, -0.03, L + 0.03, 0.0, 0.04, -0.05, 0.62)
        B.fbox("c_trim", F, -0.03, L + 0.03, 0.0, 0.05, 0.62, 0.8)                                   # water board
    if dcol is not None:
        c = margin + dcol * bay + bay / 2
        if clear(c - 1, c + 1): entrance(B, F, c, S, wall, rnd, 0.45 if st == "brick" else 0.6)
    if st == "brick" and z_start == 0 and plinth and not S.get("shop") and rnd.random() < 0.6:        # basement lights in the water table
        for (a, b) in cols:
            if b - a < 0.6: continue
            pane(B, F, a + 0.05, b - 0.05, 0.12, 0.5, 0.072, 0.98)
            ring(B, "c_sash", F, a + 0.05, b - 0.05, 0.12, 0.5, 0.04, 0.078, 0.07)
            for k in range(1, 5): vbar(B, "c_iron", F, a + 0.05 + (b - a - 0.1) * k / 5, 0.12, 0.5, 0.1, 0.018, 0.02)
    return rows

def cw_facade(B, F, L, He, S, rnd, z_start=0.0):
    """Curtain wall: spandrel bands at each slab, vision glass per module, pressure-cap mullions and transoms."""
    fh = 3.9; n = max(1, int(round(L / 1.52))); md = L / n
    z = z_start; zz = []
    if z_start == 0:                                                                           # lobby: tall glass, low granite base
        B.fbox("g_curb", F, -0.02, L + 0.02, 0.0, 0.05, 0.0, 0.3)
        for i in range(n): pane(B, F, i * md, (i + 1) * md, 0.3, 4.4, -0.25, rnd.random(), m="c_shopglass")
        wq(B, "c_spandrel", F, 0, L, 4.4, 5.2, 0.0); zz += [0.3, 4.4, 5.2]
        for s in (0.0, L): B.poly("c_spandrel", [F.p(s, 0, 0.3), F.p(s, -0.25, 0.3), F.p(s, -0.25, 4.4), F.p(s, 0, 4.4)])
        z = 5.2
    while z < He - 1.6:
        z1 = min(z + fh - 1.0, He - 0.9)
        for i in range(n): pane(B, F, i * md, (i + 1) * md, z, z1, -0.02, rnd.random(), m="c_cwglass")
        z2 = min(z1 + 1.0, He); wq(B, "c_spandrel", F, 0, L, z1, z2, 0.0); zz += [z, z1]
        z = z2
    wq(B, "c_spandrel", F, 0, L, z, He, 0.0)
    for zt_ in zz: B.fbox("c_mullion", F, 0.0, L, 0.0, 0.07, zt_ - 0.035, zt_ + 0.035)
    for i in range(n + 1): B.fbox("c_mullion", F, i * md - 0.035, i * md + 0.035, 0.0, 0.14, z_start, He)
    B.fbox("c_mullion", F, -0.05, L + 0.05, -0.3, 0.12, He, He + 0.12)

def shopfront(B, F, L, S, rnd):
    """Harvard Square ground floor: per-shop design - painted timber or bronze aluminium frame, stall riser, display glass
    with mullions and transom lights, recessed entry, signboard with lettering, optional awning / blade sign."""
    wall = S["wall"]; zt = 3.7; n = max(1, int(L // 6.0)); st_ = L / n
    for i in range(n):
        x0, x1 = i * st_, (i + 1) * st_
        a, b = x0 + 0.4, x1 - 0.4
        pier = wall if rnd.random() < 0.6 else "c_lime"
        B.fbox(pier, F, x0, a, -0.0, 0.08 if pier == "c_lime" else 0.0, 0.0, zt + 0.9) if pier == "c_lime" else wq(B, wall, F, x0, a, 0.0, zt + 0.9)
        if pier != "c_lime": wq(B, wall, F, b, x1, 0.0, zt + 0.9)
        else: B.fbox(pier, F, b, x1, 0.0, 0.08, 0.0, zt + 0.9)
        for s_ in (a, b): B.poly(wall, [F.p(s_, 0, 0), F.p(s_, -0.3, 0), F.p(s_, -0.3, zt), F.p(s_, 0, zt)])
        B.poly(wall, [F.p(a, 0, zt), F.p(b, 0, zt), F.p(b, -0.3, zt), F.p(a, -0.3, zt)])
        fr = "c_glass_shop_frame" if rnd.random() < 0.5 else "c_door"
        r = rnd.random(); dpos = rnd.choice(["c", "l", "r"]) if b - a > 3.2 else "n"
        segs = []
        if dpos == "n": segs = [(a, b)]
        else:
            dc = (a + b) / 2 if dpos == "c" else (a + 1.0 if dpos == "l" else b - 1.0)
            d0, d1 = dc - 0.6, dc + 0.6
            segs = [(a, d0), (d1, b)]
            for s_ in (d0, d1): B.poly(fr, [F.p(s_, -0.3, 0.0), F.p(s_, -1.3, 0.0), F.p(s_, -1.3, zt - 0.6), F.p(s_, -0.3, zt - 0.6)])
            B.poly(fr, [F.p(d0, -0.3, zt - 0.6), F.p(d1, -0.3, zt - 0.6), F.p(d1, -1.3, zt - 0.6), F.p(d0, -1.3, zt - 0.6)])
            B.poly("g_conc", [F.p(d0, -0.3, 0.02), F.p(d1, -0.3, 0.02), F.p(d1, -1.3, 0.02), F.p(d0, -1.3, 0.02)])
            ring(B, fr, F, d0, d1, 0.0, zt - 0.6, 0.08, -1.3, -1.36, bottom=False)
            pane(B, F, d0 + 0.08, d1 - 0.08, 0.15, zt - 0.7, -1.33, r, m="c_shopglass")
            hbar(B, fr, F, d0 + 0.08, d1 - 0.08, 1.0, -1.3, 0.04, 0.03)
            wq(B, fr, F, d0, d1, zt - 0.6, zt, -0.3)
        for (s0, s1) in segs:
            if s1 - s0 < 0.3: continue
            B.fbox(fr, F, s0, s1, -0.32, -0.22, 0.0, 0.5)                                        # stall riser
            pane(B, F, s0, s1, 0.5, zt - 0.6, -0.28, r, m="c_shopglass")
            pane(B, F, s0, s1, zt - 0.55, zt - 0.05, -0.28, r, 0, 1, 0.9, 1.0, m="c_shopglass")
            ring(B, fr, F, s0, s1, 0.5, zt, 0.07, -0.24, -0.3)
            hbar(B, fr, F, s0 + 0.07, s1 - 0.07, zt - 0.575, -0.24, 0.05, 0.05)
            nm = int((s1 - s0) // 1.4)
            for k in range(1, nm + 1): vbar(B, fr, F, s0 + (s1 - s0) * k / (nm + 1), 0.5, zt, -0.24, 0.05, 0.05)
        lay = _winlayer(B, "c_sign")
        sb = B.poly("c_sign", [F.p(x0 + 0.1, 0.1, zt + 0.08), F.p(x1 - 0.1, 0.1, zt + 0.08), F.p(x1 - 0.1, 0.1, zt + 0.78), F.p(x0 + 0.1, 0.1, zt + 0.78)],
                    [(0, 0), (x1 - x0 - 0.2, 0), (x1 - x0 - 0.2, 1), (0, 1)])
        if sb is not None: sb[lay] = rnd.random()
        B.fbox("c_corn", F, x0, x1, 0.0, 0.1, zt, zt + 0.86)
        B.fbox("c_corn", F, x0 - 0.02, x1 + 0.02, 0.0, 0.2, zt + 0.86, zt + 0.98)
        if rnd.random() < 0.45:
            aw = "c_awn%d" % int(rnd.random() * 4)
            B.hexa(aw, [F.p(a, 0.0, zt - 0.05), F.p(b, 0.0, zt - 0.05), F.p(b, 1.3, zt - 0.75), F.p(a, 1.3, zt - 0.75),
                        F.p(a, 0.0, zt), F.p(b, 0.0, zt), F.p(b, 1.3, zt - 0.7), F.p(a, 1.3, zt - 0.7)])
        elif rnd.random() < 0.35:                                                                # projecting blade sign
            s_ = x0 + 0.2
            B.fbox("c_iron", F, s_ - 0.02, s_ + 0.02, 0.0, 0.9, zt + 1.45, zt + 1.5)
            lay = _winlayer(B, "c_sign")
            f = B.poly("c_sign", [F.p(s_, 0.15, zt + 0.5), F.p(s_, 0.85, zt + 0.5), F.p(s_, 0.85, zt + 1.4), F.p(s_, 0.15, zt + 1.4)], [(0, 0), (0.7, 0), (0.7, 1), (0, 1)])
            if f is not None: f[lay] = rnd.random()
    return zt + 0.98

def cornice(B, F, L, He, par, S, rnd):
    """Eave / parapet crowning of a flat-roofed wall, per building style."""
    st = S["style"]; kind = S.get("cornice", "stone"); wall = S["wall"]
    if L < 1.0: return
    if st in ("brick", "gothic"):
        if kind == "bracket":                                                                   # Italianate: frieze, brackets, box cornice
            B.fbox("c_corn", F, -0.05, L + 0.05, 0.0, 0.06, He - 0.75, He - 0.1)
            B.fbox("c_corn", F, -0.35, L + 0.35, 0.0, 0.55, He - 0.1, He + 0.22)
            B.fbox("c_corn", F, -0.4, L + 0.4, 0.0, 0.62, He + 0.22, He + 0.3)
            B.fbox("c_dentil", F, -0.05, L + 0.05, 0.0, 0.12, He - 0.22, He - 0.1)
            nb_ = max(2, int(L / 1.0)) + 1
            for k in range(nb_):
                s = 0.05 + (L - 0.1) * k / (nb_ - 1)
                B.hexa("c_bracket", [F.p(s - 0.07, 0.12, He - 0.7), F.p(s + 0.07, 0.12, He - 0.7), F.p(s + 0.07, 0.06, He - 0.7), F.p(s - 0.07, 0.06, He - 0.7),
                                     F.p(s - 0.08, 0.5, He - 0.1), F.p(s + 0.08, 0.5, He - 0.1), F.p(s + 0.08, 0.06, He - 0.1), F.p(s - 0.08, 0.06, He - 0.1)])
            if par > 0.31: B.fbox("c_lime", F, -0.02, L + 0.02, -0.28, 0.04, He + par, He + par + 0.08)
        elif kind == "corbel":                                                                  # corbelled brick table + stone coping
            B.fbox(wall, F, -0.02, L + 0.02, 0.0, 0.06, He - 0.5, He - 0.25)
            B.fbox(wall, F, -0.04, L + 0.04, 0.0, 0.12, He - 0.25, He)
            B.fbox("c_dentil", F, -0.02, L + 0.02, 0.0, 0.09, He - 0.62, He - 0.5)
            B.fbox("c_lime", F, -0.06, L + 0.06, -0.28, 0.16, He + par, He + par + 0.1)
        else:                                                                                   # stone cornice: stepped profile
            B.fbox("c_lime", F, -0.03, L + 0.03, 0.0, 0.08, He - 0.55, He - 0.3)
            B.fbox("c_lime", F, -0.08, L + 0.08, 0.0, 0.25, He - 0.3, He - 0.12)
            B.fbox("c_lime", F, -0.15, L + 0.15, 0.0, 0.42, He - 0.12, He + 0.05)
            B.fbox("c_lime", F, -0.02, L + 0.02, -0.28, 0.06, He + par, He + par + 0.08)
    elif st == "house":                                                                         # flat-roof triple-decker: bracketed cornice
        B.fbox("c_trim", F, -0.05, L + 0.05, 0.0, 0.04, He - 0.9, He - 0.3)
        B.fbox("c_corn", F, -0.3, L + 0.3, 0.0, 0.5, He - 0.3, He + 0.12)
        for k in range(max(2, int(L / 1.3)) + 1):
            s = 0.1 + (L - 0.2) * k / max(2, int(L / 1.3))
            B.hexa("c_bracket", [F.p(s - 0.06, 0.1, He - 0.85), F.p(s + 0.06, 0.1, He - 0.85), F.p(s + 0.06, 0.04, He - 0.85), F.p(s - 0.06, 0.04, He - 0.85),
                                 F.p(s - 0.07, 0.45, He - 0.3), F.p(s + 0.07, 0.45, He - 0.3), F.p(s + 0.07, 0.04, He - 0.3), F.p(s - 0.07, 0.04, He - 0.3)])
    elif st == "modern":
        B.fbox("alu", F, -0.03, L + 0.03, -0.3, 0.06, He + par, He + par + 0.08)

def fire_escape(B, F, s0, s1, levels):
    """Black steel fire escape: grated landings at each upper floor, railings, stairs between landings, drop ladder."""
    D = 1.15; prev = None
    for z in levels:
        B.fbox("c_iron", F, s0, s1, 0.02, D, z - 0.05, z)
        B.poly("c_irail", [F.p(s0, D, z), F.p(s1, D, z), F.p(s1, D, z + 0.95), F.p(s0, D, z + 0.95)], [(0, 0), (s1 - s0, 0), (s1 - s0, 1), (0, 1)])
        for s in (s0, s1):
            B.poly("c_irail", [F.p(s, 0.02, z), F.p(s, D, z), F.p(s, D, z + 0.95), F.p(s, 0.02, z + 0.95)], [(0, 0), (D, 0), (D, 1), (0, 1)])
            B.beam("c_iron", F.p(s + (0.15 if s == s0 else -0.15), 0.0, z - 0.8), F.p(s + (0.15 if s == s0 else -0.15), D - 0.05, z - 0.06), 0.04, 0.05)
        B.fbox("c_iron", F, s0, s1, D - 0.03, D + 0.01, z + 0.92, z + 0.97)
        if prev is not None:                                                                    # stair along the landing
            a0, a1 = s0 + 0.35, min(s1 - 0.35, s0 + 0.35 + (z - prev) * 0.95)
            for dd in (D - 0.72, D - 0.12):
                B.beam("c_iron", F.p(a0, dd, prev + 0.02), F.p(a1, dd, z - 0.03), 0.03, 0.18)
            B.poly("c_irail", [F.p(a0, D - 0.42, prev), F.p(a1, D - 0.42, z), F.p(a1, D - 0.42, z + 0.9), F.p(a0, D - 0.42, prev + 0.9)], [(0, 0), (2, 0), (2, 1), (0, 1)])
            n = int((z - prev) / 0.22)
            for k in range(1, n):
                t = k / n; s = a0 + (a1 - a0) * t
                B.fbox("c_iron", F, s - 0.1, s + 0.1, D - 0.7, D - 0.14, prev + (z - prev) * t - 0.02, prev + (z - prev) * t)
        prev = z
    if levels:
        z = levels[0]; s = s1 - 0.5
        for dd in (D - 0.6, D - 0.2): B.fbox("c_iron", F, s - 0.025, s + 0.025, dd - 0.02, dd + 0.02, max(2.4, z - 3.0), z + 0.9)
        B.poly("c_irail", [F.p(s, D - 0.6, max(2.4, z - 3.0)), F.p(s, D - 0.2, max(2.4, z - 3.0)), F.p(s, D - 0.2, z), F.p(s, D - 0.6, z)], [(0, 0), (0.4, 0), (0.4, 1), (0, 1)])

def porch(B, F, s0, s1, levels, He, rnd, D=2.1):
    """Front porch (stacked on triple-deckers): deck, turned columns, balustrades, lattice skirt, steps, shed roof."""
    tops = []
    for k, zf in enumerate(levels):
        ztop = (levels[k + 1] - 0.25) if k + 1 < len(levels) else min(zf + 2.75, He - 0.1)
        tops.append(ztop)
        B.fbox("c_porch", F, s0, s1, 0.0, D, zf - 0.22, zf)
        B.fbox("c_trim", F, s0 - 0.02, s1 + 0.02, 0.0, D + 0.03, zf - 0.42, zf - 0.22)
        nc = 2 + (1 if s1 - s0 > 5.5 else 0)
        for j in range(nc):
            s = s0 + 0.12 + (s1 - s0 - 0.24) * j / (nc - 1)
            B.fbox("c_trim", F, s - 0.09, s + 0.09, D - 0.3, D - 0.12, zf, ztop - 0.3)
            B.fbox("c_trim", F, s - 0.13, s + 0.13, D - 0.34, D - 0.08, zf, zf + 0.15)
        B.fbox("c_trim", F, s0, s1, 0.0, D - 0.05, ztop - 0.3, ztop)                            # header beam
        gap = (k == 0)
        if gap:
            m_ = (s0 + s1) / 2
            for (p0, p1) in ((s0 + 0.2, m_ - 0.6), (m_ + 0.6, s1 - 0.2)):
                if p1 - p0 > 0.3: B.poly("c_prail", [F.p(p0, D - 0.2, zf), F.p(p1, D - 0.2, zf), F.p(p1, D - 0.2, zf + 0.9), F.p(p0, D - 0.2, zf + 0.9)], [(0, 0), (p1 - p0, 0), (p1 - p0, 1), (0, 1)])
            n = max(2, int(zf / 0.19))
            for j in range(n):
                B.fbox("c_porch", F, m_ - 0.65, m_ + 0.65, D, D + 0.28 * (n - j), zf * j / n, zf * (j + 1) / n)
            B.poly("c_prail", [F.p(s0 + 0.05, D - 0.1, 0.0), F.p(s1 - 0.05, D - 0.1, 0.0), F.p(s1 - 0.05, D - 0.1, zf - 0.42), F.p(s0 + 0.05, D - 0.1, zf - 0.42)], [(0, 0), (s1 - s0, 0), (s1 - s0, 1), (0, 1)])
        else:
            B.poly("c_prail", [F.p(s0 + 0.2, D - 0.2, zf), F.p(s1 - 0.2, D - 0.2, zf), F.p(s1 - 0.2, D - 0.2, zf + 0.95), F.p(s0 + 0.2, D - 0.2, zf + 0.95)], [(0, 0), (s1 - s0, 0), (s1 - s0, 1), (0, 1)])
        for s in (s0 + 0.1, s1 - 0.1):
            B.poly("c_prail", [F.p(s, 0.05, zf), F.p(s, D - 0.3, zf), F.p(s, D - 0.3, zf + 0.9), F.p(s, 0.05, zf + 0.9)], [(0, 0), (D, 0), (D, 1), (0, 1)])
    zt = tops[-1]
    B.hexa("c_shingle", [F.p(s0 - 0.2, D + 0.3, zt - 0.02), F.p(s1 + 0.2, D + 0.3, zt - 0.02), F.p(s1 + 0.2, 0.0, zt + 0.42), F.p(s0 - 0.2, 0.0, zt + 0.42),
                         F.p(s0 - 0.2, D + 0.3, zt + 0.1), F.p(s1 + 0.2, D + 0.3, zt + 0.1), F.p(s1 + 0.2, 0.0, zt + 0.54), F.p(s0 - 0.2, 0.0, zt + 0.54)])
    B.fbox("c_trim", F, s0 - 0.2, s1 + 0.2, D + 0.28, D + 0.34, zt - 0.2, zt + 0.05)

def bay_window(B, F, c, wb, dep, z0, z1, levels, S, rnd):
    """Polygonal bay (Cambridge houses / triple-deckers): three canted facets with a window per floor, cornice and cap."""
    wall = S["wall"]
    pts = [(c - wb, 0.0), (c - wb + dep, dep), (c + wb - dep, dep), (c + wb, 0.0)]
    for i in range(3):
        pa, pb = F.p(pts[i][0], pts[i][1], 0), F.p(pts[i + 1][0], pts[i + 1][1], 0)
        Ff, Lf = Frame.between(pa, pb)
        w = min(0.85, Lf - 0.3) if i == 1 else min(0.62, Lf - 0.3)
        if w < 0.35:
            wq(B, wall, Ff, 0, Lf, z0, z1); continue
        a, b = (Lf - w) / 2, (Lf + w) / 2
        zs = [z0]
        for zl in levels:
            zb, zt = zl + 0.8, min(zl + 2.4, z1 - 0.5)
            if zt - zb > 0.8: zs += [zb, zt]
        zs.append(z1)
        for j in range(0, len(zs) - 1, 2): wq(B, wall, Ff, 0, Lf, zs[j], zs[j + 1])
        for j in range(1, len(zs) - 1, 2):
            wq(B, wall, Ff, 0, a, zs[j], zs[j + 1]); wq(B, wall, Ff, b, Lf, zs[j], zs[j + 1])
            window(B, Ff, a, b, zs[j], zs[j + 1], S, wall, rnd.random())
        B.fbox("c_found", Ff, -0.02, Lf + 0.02, 0.0, 0.04, -0.05, 0.62)
        B.fbox("c_trim", Ff, -0.02, Lf + 0.02, 0.0, 0.05, 0.62, 0.8)
        B.fbox("c_corn", Ff, -0.1, Lf + 0.1, 0.0, 0.3, z1 - 0.3, z1 + 0.05)
    poly = [F.p(s, d, z1 + 0.05) for (s, d) in pts]
    B.poly("c_roofflat", poly)
    for (s, d) in pts[1:3]: B.fbox("c_trim", F, s - 0.07, s + 0.07, d - 0.07, d + 0.03, 0.62, z1 - 0.3)

# ---------------------------------------------------------------- roofs
def _newell(pts):
    n = Vector((0, 0, 0))
    for i in range(len(pts)):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % len(pts)])
        n.x += (a.y - b.y) * (a.z + b.z); n.y += (a.z - b.z) * (a.x + b.x); n.z += (a.x - b.x) * (a.y + b.y)
    return n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))

def roof_poly(B, m, pts):
    """Roof facet with UV u along the eave, v up the slope (so slate / shingle courses run level)."""
    n = _newell(pts)
    if n.z < 0: n = -n
    if n.z > 0.995: uvs = [(p[0], p[1]) for p in pts]
    else:
        t = Vector((-n.y, n.x, 0)).normalized(); s = n.cross(t)
        if s.z < 0: s = -s
        uvs = [(Vector(p).dot(t), Vector(p).dot(s)) for p in pts]
    B.poly(m, [tuple(p) for p in pts], uvs)

def offset_poly(P, d):
    n = len(P); out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1 = (b[0] - a[0], b[1] - a[1]); e2 = (c[0] - b[0], c[1] - b[1])
        l1 = math.hypot(*e1) or 1; l2 = math.hypot(*e2) or 1
        n1 = (e1[1] / l1, -e1[0] / l1); n2 = (e2[1] / l2, -e2[0] / l2)
        mx, my = n1[0] + n2[0], n1[1] + n2[1]; ml = math.hypot(mx, my)
        if ml < 1e-6: mx, my = n1
        else: mx, my = mx / ml, my / ml
        k = d / max(0.5, mx * n1[0] + my * n1[1])
        out.append((b[0] + mx * k, b[1] + my * k))
    return out

def hip_roof(B, P, z, rise, m="c_slate", pitch=40.0, ov=0.0, caps=True):
    """Hipped roof: inset the (overhanging) eave polygon towards a ridge; UVs follow each slope; ridge + hip caps;
    boxed soffit, fascia, gutter and downspouts at the eaves.  Returns the inset depth measured from the wall line."""
    tn = math.tan(math.radians(pitch))
    Q = offset_poly(P, ov) if ov else P
    ze = z - ov * tn
    bm = bmesh.new(); vs = [bm.verts.new((p[0], p[1], ze)) for p in Q]
    try: f = bm.faces.new(vs)
    except ValueError: bm.free(); return 0.0
    per = sum(math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1]) for i in range(len(Q)))
    inr = abs(area(Q)) / per
    t = min(0.92 * inr, (rise + ov * tn) / tn)
    if t < 0.4 + ov: bm.free(); return 0.0
    bmesh.ops.inset_region(bm, faces=[f], thickness=t, depth=t * tn, use_even_offset=True, use_boundary=True)
    for face in bm.faces:
        roof_poly(B, m, [tuple(v.co) for v in face.verts])
    if caps:
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > 0.12:
                a, b = e.verts[0].co, e.verts[1].co
                B.beam("c_ridge", (a.x, a.y, a.z + 0.03), (b.x, b.y, b.z + 0.03), 0.2, 0.07)
    bm.free()
    if ov:
        for i in range(len(P)):
            a, b, qa, qb = P[i], P[(i + 1) % len(P)], Q[i], Q[(i + 1) % len(Q)]
            B.poly("c_trim", [(a[0], a[1], ze - 0.2), (b[0], b[1], ze - 0.2), (qb[0], qb[1], ze - 0.2), (qa[0], qa[1], ze - 0.2)])      # soffit
            B.poly("c_trim", [(qa[0], qa[1], ze - 0.2), (qb[0], qb[1], ze - 0.2), (qb[0], qb[1], ze + 0.02), (qa[0], qa[1], ze + 0.02)])  # fascia
            Fr, L = Frame.between(qa, qb)
            if L > 1.0:
                B.fbox("c_gutter", Fr, 0.0, L, 0.0, 0.13, ze - 0.14, ze - 0.02)
        downspouts(B, P, ze - 0.1)
    return t - ov

def downspouts(B, P, ztop, maxn=6):
    n = len(P); k = 0
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        if math.hypot(b[0] - a[0], b[1] - a[1]) < 3 or math.hypot(c[0] - b[0], c[1] - b[1]) < 3: continue
        cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if cr <= 0: continue                                                                    # convex corners only
        Fr, L = Frame.between(a, b)
        B.fbox("c_gutter", Fr, L - 0.32, L - 0.22, 0.02, 0.12, 0.05, ztop)
        B.fbox("c_gutter", Fr, L - 0.36, L - 0.18, 0.0, 0.16, 0.05, 0.2)
        k += 1
        if k >= maxn: break

def obb(P):
    best = None
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]; l = math.hypot(b[0] - a[0], b[1] - a[1])
        if l < 1.0: continue
        ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        xs = [p[0] * ux + p[1] * uy for p in P]; ys = [-p[0] * uy + p[1] * ux for p in P]
        ar = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if best is None or ar < best[0]: best = (ar, ux, uy, min(xs), max(xs), min(ys), max(ys))
    if best is None: return None
    ar, ux, uy, x0, x1, y0, y1 = best
    if (x1 - x0) < (y1 - y0):                                                                   # make u the long axis
        ux, uy = -uy, ux
        xs = [p[0] * ux + p[1] * uy for p in P]; ys = [-p[0] * uy + p[1] * ux for p in P]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
    return {"u": (ux, uy), "v": (-uy, ux), "c": (ux * xc - uy * yc, uy * xc + ux * yc), "hx": (x1 - x0) / 2, "hy": (y1 - y0) / 2, "area": ar}

def gable_roof(B, O, He, rise, m, ov=0.4, ovr=0.3, caps=True):
    """Gable roof over the oriented bounding rectangle: two slopes with true course UVs, rake + fascia boards, soffits,
    ridge cap, gutters and downspouts.  Returns z(x, y) of the roof underside for building the gable walls."""
    (ux, uy), (vx, vy), (cx, cy) = O["u"], O["v"], O["c"]; hx, hy = O["hx"], O["hy"]
    tn = rise / hy; zr = He + rise; sec = math.sqrt(1 + tn * tn)
    def W(x, y, z): return (cx + ux * x + vx * y, cy + uy * x + vy * y, z)
    ey = hy + ov; ze = He - ov * tn; X = hx + ovr
    for sd in (1, -1):
        pts = [W(-X, sd * ey, ze), W(X, sd * ey, ze), W(X, 0, zr), W(-X, 0, zr)]
        uvs = [(-X * sd, 0), (X * sd, 0), (X * sd, ey * sec), (-X * sd, ey * sec)]
        B.poly(m, pts, uvs)
        B.poly("c_trim", [W(-X, sd * ey, ze - 0.2), W(X, sd * ey, ze - 0.2), W(X, 0, zr - 0.2), W(-X, 0, zr - 0.2)])            # soffit / underside
        B.poly("c_trim", [W(-X, sd * ey, ze - 0.2), W(X, sd * ey, ze - 0.2), W(X, sd * ey, ze + 0.02), W(-X, sd * ey, ze + 0.02)])  # fascia
        for xx in (-X, X):                                                                        # rake boards
            B.poly("c_trim", [W(xx, sd * ey, ze - 0.22), W(xx, 0, zr - 0.22), W(xx, 0, zr + 0.03), W(xx, sd * ey, ze + 0.03)])
        if caps:
            B.beam("c_gutter", W(-X, sd * (ey + 0.07), ze - 0.08), W(X, sd * (ey + 0.07), ze - 0.08), 0.13, 0.12)
    if caps: B.beam("c_ridge", W(-X, 0, zr + 0.03), W(X, 0, zr + 0.03), 0.24, 0.08)
    def zf(x, y):
        yy = abs(-(x - cx) * uy + (y - cy) * ux) if False else abs((x - cx) * vx + (y - cy) * vy)
        return zr - yy * tn - 0.2
    return zf, (lambda x, y: (x - cx) * vx + (y - cy) * vy)

def gable_walls(B, P, He, zf, yloc, wall, S, rnd):
    """Close the triangle between the wall tops and the gable roof; attic window in big gables."""
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        za, zb = zf(*a), zf(*b)
        if max(za, zb) < He + 0.05 and not (yloc(*a) * yloc(*b) < 0): continue
        pts = [(a[0], a[1], He), (b[0], b[1], He), (b[0], b[1], max(He, zb))]
        ya, yb = yloc(*a), yloc(*b)
        if ya * yb < 0:                                                                          # wall crosses the ridge
            t = ya / (ya - yb); rx, ry = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            pts.append((rx, ry, zf(rx, ry)))
        pts.append((a[0], a[1], max(He, za)))
        pts = [p for k, p in enumerate(pts) if k < 2 or abs(p[2] - He) > 0.02 or k == len(pts) - 1 and False]
        if len(pts) >= 3: B.poly(wall, pts)
        Fr, L = Frame.between(a, b)
        if ya * yb < 0 and L > 3.0:
            t = ya / (ya - yb); sm = L * t; ztop = zf(rx, ry) - He
            if ztop > 2.4:
                h = min(1.3, ztop * 0.45); w = 0.7; zb_ = He + 0.35
                if S["style"] == "house":
                    ring(B, "c_trim", Fr, sm - w / 2 - 0.1, sm + w / 2 + 0.1, zb_ - 0.08, zb_ + h + 0.1, 0.1, 0.04, -0.01, outer=True)
                else:
                    B.fbox("c_lime", Fr, sm - w / 2 - 0.08, sm + w / 2 + 0.08, -0.01, 0.06, zb_ - 0.1, zb_)
                    ring(B, "c_sash", Fr, sm - w / 2, sm + w / 2, zb_, zb_ + h, 0.06, 0.02, -0.02)
                pane(B, Fr, sm - w / 2 + 0.06, sm + w / 2 - 0.06, zb_ + 0.06, zb_ + h - 0.06, 0.0, rnd.random())
                vbar(B, S["mm"], Fr, sm, zb_ + 0.06, zb_ + h - 0.06, 0.012); hbar(B, S["mm"], Fr, sm - w / 2 + 0.06, sm + w / 2 - 0.06, zb_ + h / 2, 0.012)

def dormers(B, F, L, He, t, wall, style, rnd, pitch=40.0, rm="c_slate", S=None):
    """Gabled dormers set into the roof slope above the top-floor windows (Harvard houses, Cambridge houses)."""
    tn = math.tan(math.radians(pitch)); setb = 0.7
    if L < 7 or t < setb + 1.4: return
    n = int((L - 3) // 3.6)
    for i in range(n):
        if rnd.random() < 0.35: continue
        c = 1.5 + (L - 3) * (i + 0.5) / n; w = 1.35
        zf = He + setb * tn; zt = zf + 1.45; q = min(t - 0.1, (zt + 0.6 - He) / tn)
        cm = "c_trim" if style == "house" else wall
        B.fbox(cm, F, c - w / 2, c + w / 2, -q, -setb, He, zt)
        B.fbox("c_trim", F, c - w / 2 - 0.05, c + w / 2 + 0.05, -setb, -setb + 0.04, zt - 0.15, zt)
        r = rnd.random()
        ring(B, "c_trim", F, c - w / 2 + 0.16, c + w / 2 - 0.16, zf + 0.2, zt - 0.2, 0.06, -setb + 0.03, -setb - 0.02, outer=True)
        pane(B, F, c - w / 2 + 0.22, c + w / 2 - 0.22, zf + 0.26, zt - 0.26, -setb - 0.01, r)
        vbar(B, "c_hmuntin", F, c, zf + 0.26, zt - 0.26, -setb + 0.005); hbar(B, "c_hmuntin", F, c - w / 2 + 0.22, c + w / 2 - 0.22, (zf + zt) / 2, -setb + 0.005)
        ph = 0.55                                                                                # gable roof of the dormer
        for sd in (-1, 1):
            e = c + sd * (w / 2 + 0.12)
            pts = [F.p(e, -setb + 0.2, zt), F.p(e, -q, zt), F.p(c, -q, zt + ph), F.p(c, -setb + 0.2, zt + ph)]
            if sd > 0: pts = pts[::-1]
            roof_poly(B, rm, pts)
        B.poly(cm, [F.p(c - w / 2, -setb, zt), F.p(c + w / 2, -setb, zt), F.p(c, -setb, zt + ph - 0.08)])
        B.beam("c_ridge", F.p(c, -setb + 0.2, zt + ph + 0.02), F.p(c, -q, zt + ph + 0.02), 0.14, 0.05)

def chimney(B, x, y, zb, zt, wall, ang=0.0):
    c_, s_ = math.cos(ang), math.sin(ang)
    P = [(x + c_ * a - s_ * b, y + s_ * a + c_ * b) for a, b in ((-0.55, -0.35), (0.55, -0.35), (0.55, 0.35), (-0.55, 0.35))]
    B.hexa(wall, [(*p, zb) for p in P] + [(*p, zt) for p in P])
    Q = [(x + c_ * a - s_ * b, y + s_ * a + c_ * b) for a, b in ((-0.63, -0.43), (0.63, -0.43), (0.63, 0.43), (-0.63, 0.43))]
    B.hexa(wall, [(*p, zt - 0.35) for p in Q] + [(*p, zt - 0.2) for p in Q])
    B.hexa("c_lime", [(*p, zt) for p in Q] + [(*p, zt + 0.12) for p in Q])
    for k in (-0.25, 0.25): B.cyl("c_terracotta", x + c_ * k, y + s_ * k, 0.11, zt + 0.12, zt + 0.45, seg=8)

def _inside_pt(P, holes, rnd, margin=1.5, tries=40):
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    for _ in range(tries):
        x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
        if not _pip(x, y, P) or any(_pip(x, y, h) for h in holes): continue
        ok = True
        for ring_ in [P] + list(holes):
            for i in range(len(ring_)):
                a, b = ring_[i], ring_[(i + 1) % len(ring_)]
                dx, dy = b[0] - a[0], b[1] - a[1]; l2 = dx * dx + dy * dy or 1
                t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / l2))
                if math.hypot(x - a[0] - t * dx, y - a[1] - t * dy) < margin: ok = False; break
            if not ok: break
        if ok: return x, y
    return None

def rbox(B, m, x, y, w, l, z0, z1, ang):
    c_, s_ = math.cos(ang), math.sin(ang)
    Q = [(x + c_ * a - s_ * b, y + s_ * a + c_ * b) for a, b in ((-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2))]
    B.hexa(m, [(*p, z0) for p in Q] + [(*p, z1) for p in Q])
    return Q

def rooftop(B, P, holes, He, A, rnd, wall, ang):
    """Flat-roof plant: stair/elevator bulkhead with door, packaged HVAC units with fan grilles, exhaust fans, hatches,
    plumbing vents, skylights - aligned with the building."""
    if A > 260:
        pt = _inside_pt(P, holes, rnd, 2.5)
        if pt:
            w, l, h = rnd.uniform(2.6, 3.6), rnd.uniform(3.2, 5.5), rnd.uniform(2.7, 3.6)
            Q = rbox(B, wall, pt[0], pt[1], w, l, He, He + h, ang)
            rbox(B, "c_lime", pt[0], pt[1], w + 0.12, l + 0.12, He + h, He + h + 0.1, ang)
            Fr, L = Frame.between(Q[0], Q[1])
            B.poly("c_door", [Fr.p(L / 2 - 0.45, 0.02, He + 0.1), Fr.p(L / 2 + 0.45, 0.02, He + 0.1), Fr.p(L / 2 + 0.45, 0.02, He + 2.2), Fr.p(L / 2 - 0.45, 0.02, He + 2.2)],
                   [(0, 0), (0.9, 0), (0.9, 2.1), (0, 2.1)])
    nu = int(min(7, A // 380))
    for _ in range(nu):
        pt = _inside_pt(P, holes, rnd, 2.0)
        if not pt: continue
        w, l, h = rnd.uniform(1.4, 2.2), rnd.uniform(2.0, 4.2), rnd.uniform(1.1, 1.7)
        rbox(B, "c_vent", pt[0], pt[1], w + 0.3, l + 0.3, He, He + 0.25, ang)                        # curb
        Q = rbox(B, "unit", pt[0], pt[1], w, l, He + 0.25, He + 0.25 + h, ang)
        nf = max(1, int(l // 1.3)); c_, s_ = math.cos(ang), math.sin(ang)
        for k in range(nf):
            off = -l / 2 + l * (k + 0.5) / nf; fx, fy = pt[0] - s_ * off, pt[1] + c_ * off
            B.cyl("c_fan", fx, fy, min(0.42, w * 0.3), He + 0.25 + h, He + 0.3 + h, seg=14)
        Fr, L = Frame.between(Q[1], Q[2])
        B.poly("louver", [Fr.p(0.15, 0.01, He + 0.4), Fr.p(L - 0.15, 0.01, He + 0.4), Fr.p(L - 0.15, 0.01, He + h), Fr.p(0.15, 0.01, He + h)])
    for _ in range(int(min(14, A // 120))):
        pt = _inside_pt(P, holes, rnd, 1.0, 12)
        if not pt: continue
        u = rnd.random()
        if u < 0.55: B.cyl("c_vent", pt[0], pt[1], rnd.uniform(0.05, 0.1), He, He + rnd.uniform(0.4, 0.9), seg=8)
        elif u < 0.75:
            B.cyl("c_vent", pt[0], pt[1], 0.35, He, He + 0.5, seg=12); B.cyl("c_vent", pt[0], pt[1], 0.5, He + 0.5, He + 0.62, seg=12, r_top=0.15)
        elif u < 0.88: rbox(B, "c_vent", pt[0], pt[1], 0.9, 0.9, He, He + 0.55, ang)
        else:
            rbox(B, "c_vent", pt[0], pt[1], 1.4, 2.6, He, He + 0.35, ang)
            Q = rbox(B, "sglass", pt[0], pt[1], 1.2, 2.4, He + 0.35, He + 0.4, ang)

# ---------------------------------------------------------------- street orientation
def _curb_grid():
    g = {}
    for r in SITE["curbs"]:
        P = r["p"]
        for a, b in zip(P, P[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / 3))
            for k in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                g.setdefault((int(x // 20), int(y // 20)), []).append((x, y))
    return g

def street_dist(G, F, L, reach=35.0):
    """Distance from a wall to the nearest curb in front of it (inf if none within reach)."""
    mx, my, _ = F.p(L / 2, 0, 0); best = 1e9; R = int(reach // 20) + 1
    gx, gy = int(mx // 20), int(my // 20)
    for i in range(gx - R, gx + R + 1):
        for j in range(gy - R, gy + R + 1):
            for (x, y) in G.get((i, j), ()):
                dx, dy = x - mx, y - my
                dn = dx * F.n[0] + dy * F.n[1]
                if dn < 0.5 or dn > reach: continue
                if abs(dx * F.t[0] + dy * F.t[1]) > L / 2 + 2: continue
                if dn < best: best = dn
    return best

def buildings(B, rnd):
    TG = Tagger(B); G = _curb_grid()
    for r in SITE["buildings"]:
        P = simplify(r["p"])
        if len(P) < 3 or abs(area(P)) < 6: continue
        cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
        if in_sc(cx, cy) or not region.inside(cx, cy, -20): continue
        if far(cx, cy): continue
        bid = r.get("BldgID") or str((round(cx), round(cy))); hsh = _h(bid); LM = LANDMARKS.get(bid, {})
        if BLDG.ready(bid):                                              # per-building hand-modelled module (bldg/b_<id>.py)
            try:
                BLDG.ready(bid).build(B, r, P, max(2.6, r.get("ELEV_GL") or 8.0), max(r.get("ELEV_GL") or 8.0, r.get("TOP_GL") or 0.0)); continue
            except Exception as e:
                print("BLDG BUILD FAILED", bid, repr(e))                 # fall back to the generic building
        if LMK and LMK.handles(bid):                                     # hand-modelled landmark replaces the generic building
            LMK.build(B, bid, r, P, max(2.6, r.get("ELEV_GL") or 8.0), max(r.get("ELEV_GL") or 8.0, r.get("TOP_GL") or 0.0)); continue
        TG.begin()
        building(B, r, P, cx, cy, bid, hsh, LM, G)
        TG.end(random.Random(bid + "#tag").random())
    TG.apply("bldg")

def building(B, r, P, cx, cy, bid, hsh, LM, G):
    He = max(2.6, r.get("ELEV_GL") or 8.0); Ht = max(He, r.get("TOP_GL") or He)
    A = abs(area(P)); pitched = (Ht - He) > 1.2 and not r.get("h") and len(P) <= 48
    if "pitched" in LM: pitched = LM["pitched"]
    lrnd = random.Random(bid)
    shopzone = He < 30 and not LM and any(_pip(cx, cy, Z) for Z in SHOP_ZONES)
    outb = r.get("TYPE") == "OUTBLDG"
    if He > 26: style, wall = "modern", "c_modern"
    elif A < 320 and pitched and He < 14: style = "house"; wall = ["c_clap0", "c_clap1", "c_clap2", "c_clap3", "c_brick1", "c_shwall", "c_clap0", "c_clap3"][int(hsh * 8)]
    elif A < 240 and not pitched and He < 12.5 and not shopzone and hsh < 0.75: style = "house"; wall = ["c_clap0", "c_clap1", "c_clap2", "c_clap3", "c_shwall"][int(hsh * 6.6)]
    elif not pitched and A > 1500 and hsh < 0.4: style, wall = "modern", "c_modern"
    else: style = "brick"; wall = ["c_brick1", "c_brick1", "c_brick2", "c_brick3"][int(hsh * 4)]
    style = LM.get("style", style); wall = LM.get("wall", wall)
    S = make_spec(style, wall, lrnd, He, A, bid)
    if outb: S["outbldg"] = True
    shop = style in ("brick", "modern") and shopzone
    S["shop"] = shop
    O = obb(P) if pitched and len(P) <= 24 else None
    gable = bool(O and abs(area(P)) / O["area"] > 0.82 and O["hx"] > 1.12 * O["hy"] and O["hy"] > 2.0 and (style == "house" or (style == "brick" and lrnd.random() < 0.6)) and "rise" not in LM)
    roofm = LM.get("roof", "c_copper" if (pitched and style == "brick" and hsh > 0.93) else ("c_shingle" if style == "house" else "c_slate"))
    pitch = LM.get("pitch", 40.0 if style != "gothic" else 55.0)
    par = 0.0 if pitched else (lrnd.choice([0.5, 0.8, 1.0]) if style in ("brick", "gothic") else (0.25 if style == "house" else 0.6))
    rise = min(Ht - He, LM.get("rise", 99.0))
    rings = [P] + [simplify(h) for h in r.get("h", [])]
    longest = max(range(len(P)), key=lambda i: math.hypot(P[(i + 1) % len(P)][0] - P[i][0], P[(i + 1) % len(P)][1] - P[i][1]))
    ex = P[(longest + 1) % len(P)][0] - P[longest][0]; ey = P[(longest + 1) % len(P)][1] - P[longest][1]; ang = math.atan2(ey, ex)
    # --- roof
    tinset = 0.0; zfun = None; ov = 0.0 if style in ("gothic",) else (0.4 if style == "house" else 0.3)
    if pitched and gable:
        rise_g = max(O["hy"] * math.tan(math.radians(24)), min(rise, O["hy"] * math.tan(math.radians(52))))
        zfun, yloc = gable_roof(B, O, He, rise_g, roofm, ov=0.4 if style == "house" else 0.3)
        tinset = O["hy"]; pitch = math.degrees(math.atan(rise_g / O["hy"]))
    elif pitched:
        tinset = hip_roof(B, P, He, rise, roofm, pitch, ov=ov if len(P) <= 24 else 0.0)
        if not tinset: cap(B, "c_roofflat", P, [], He)
    else:
        cap(B, "c_roofflat", P, r.get("h", []), He)
    # --- walls
    walls = []
    for ri, ring_ in enumerate(rings):
        for i in range(len(ring_)):
            a, b = ring_[i], ring_[(i + 1) % len(ring_)]
            Fr, L = Frame.between(a, b)
            if L < 0.05: continue
            sd = street_dist(G, Fr, L) if (ri == 0 and L > 2.5) else 1e9
            walls.append((ri, i, Fr, L, sd))
    front = min((w for w in walls if w[0] == 0 and w[3] > 3.5), key=lambda w: w[4], default=None)
    if front is not None and front[4] > 60: front = None
    nfl = max(1, int((He - 0.6) // 2.95))
    levels = [0.75 + 2.95 * k for k in range(nfl)]
    fire_wall = None
    if S.get("fire"):
        cands = [w for w in walls if w[0] == 0 and w[3] > 7 and w is not front]
        if cands: fire_wall = max(cands, key=lambda w: (w[4] > 8, w[3]))
    for (ri, i, Fr, L, sd) in walls:
        is_front = front is not None and (ri, i) == (front[0], front[1])
        z0 = 0.0; skip = []
        if shop and ri == 0 and L > 6 and sd < 22: z0 = shopfront(B, Fr, L, S, lrnd)
        if style == "house" and is_front and not outb and L > 4.0:
            if lrnd.random() < 0.55 and L > 6.5:
                c = L * (0.27 if lrnd.random() < 0.5 else 0.73); skip.append((c - 1.45, c + 1.45))
                bay_window(B, Fr, c, 1.35, 0.75, 0.0, levels[-1] + 2.55 if levels[-1] + 2.55 < He - 0.4 else He - 0.05, levels, S, lrnd)
            if lrnd.random() < 0.85:
                if skip: s0, s1 = (0.3, skip[0][0] - 0.1) if skip[0][0] > L / 2 else (skip[0][1] + 0.1, L - 0.3)
                else: s0, s1 = (0.3, min(L - 0.3, 0.3 + max(2.6, L * 0.55))) if lrnd.random() < 0.5 else (max(0.3, L - 0.3 - max(2.6, L * 0.55)), L - 0.3)
                if s1 - s0 > 2.2:
                    pl = levels if (nfl >= 3 and lrnd.random() < 0.7) else levels[:1]
                    porch(B, Fr, s0, s1, pl, He, lrnd)
                    if skip == []: skip.append((-1, -1))
                    entrance_s = (s0 + s1) / 2
                    B.poly("c_door", [Fr.p(entrance_s - 0.47, 0.02, 0.75), Fr.p(entrance_s + 0.47, 0.02, 0.75), Fr.p(entrance_s + 0.47, 0.02, 2.85), Fr.p(entrance_s - 0.47, 0.02, 2.85)],
                           [(0, 0), (0.94, 0), (0.94, 2.1), (0, 2.1)])
                    ring(B, "c_trim", Fr, entrance_s - 0.6, entrance_s + 0.6, 0.75, 2.98, 0.13, 0.04, 0.0, outer=True, bottom=False)
                    skip.append((entrance_s - 0.7, entrance_s + 0.7))
        if S.get("cw") and L > 4:
            cw_facade(B, Fr, L, He, S, lrnd, z0)
            rows = []
        else:
            rows = facade(B, Fr, L, He, S, lrnd, z0, door=(ri == 0 and (is_front or (L > 25 and sd < 25 and lrnd.random() < 0.4)) and not (style == "house" and is_front and skip)),
                          skip=skip, plinth=(z0 == 0))
        if par:
            wq(B, wall if not S.get("cw") else "c_spandrel", Fr, 0, L, He, He + par)
            B.poly(wall if not S.get("cw") else "c_spandrel", [Fr.p(L, -0.3, He), Fr.p(0, -0.3, He), Fr.p(0, -0.3, He + par), Fr.p(L, -0.3, He + par)])
        if not pitched: cornice(B, Fr, L, He, par, S, lrnd)
        elif style in ("brick", "gothic") and L > 1.0:
            B.fbox("c_lime" if style == "gothic" else "c_corn", Fr, -0.05, L + 0.05, 0.0, 0.12, He - 0.55, He - 0.2)
        if style == "house" and L > 1.0:
            for s_ in ((0.0, 0.14), (L - 0.14, L)): B.fbox("c_trim", Fr, s_[0], s_[1], 0.0, 0.03, 0.62, He)                  # corner boards
            if pitched: B.fbox("c_trim", Fr, -0.02, L + 0.02, 0.0, 0.03, He - 0.35, He)
        if pitched and ri == 0 and style in ("brick", "house") and tinset and not gable:
            dormers(B, Fr, L, He, tinset, wall, style, lrnd, pitch, roofm, S)
        if fire_wall is not None and (ri, i) == (fire_wall[0], fire_wall[1]) and len(rows) > 1:
            s0 = max(0.5, L / 2 - 3.2); s1 = min(L - 0.5, L / 2 + 3.2)
            fire_escape(B, Fr, s0, s1, [zf for (_, _, zf) in rows[1:]])
    if zfun is not None:
        gable_walls(B, P, He, zfun, yloc, wall, S, lrnd)
        downspouts(B, P, He - 0.5, 4)
    if pitched and tinset and style in ("brick", "house"):              # chimneys
        k = int(lrnd.uniform(1, 3.99)) if style == "brick" else 1
        ztop = He + tinset * math.tan(math.radians(pitch)) + 1.1
        for j in range(k):
            f = (j + 0.5) / k - 0.5
            chimney(B, cx + ex * f * 0.7, cy + ey * f * 0.7, He, ztop, wall if style == "brick" else "c_brick2", ang)
    elif not pitched and style != "gothic":
        rooftop(B, P, r.get("h", []), He, A, lrnd, wall if style != "house" else "c_clap3", ang)
    for pc in LM.get("portico", []): portico(B, *pc)
    for tw in LM.get("towers", []):
        tower(B, *tw[:4], tw[4], tw[5], LM.get("tower_wall", wall), tw[6] if len(tw) > 6 else 0.0, tw[7] if len(tw) > 7 else "copper")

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
                if h < 18 and rnd.random() < 0.6: hip_roof(B, P, h, rnd.uniform(3, 6), caps=False)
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
    WALK.materials(M)
    rnd = random.Random(1636)
    ground(B); walls_fences(B); buildings(B, rnd)
    extra = STREET.build(B, SITE) if STREET else []                    # markings, signals, signs (geometry) + instanced props
    extra = (extra or []) + WALK.build(B, SITE)                         # walk/w_*.py: hand-detailed streetscape along the Science Center -> CRLS walk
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
