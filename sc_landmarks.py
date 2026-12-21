"""Hand-modelled landmark buildings around the Harvard Science Center (plug-in for sc_site.buildings()).

Every landmark is authored in its own local frame (s along the main axis, t across it, z up, metres) that is
fitted to the City of Cambridge GIS footprint, then built from walls with real openings (reveals, sills, sash
frames, muntins, tracery), mouldings, buttresses and true roof shapes.  Tiny parts that a web export can skip
are kept in their own material keys (see MICRO).

Hook (sc_site.py):  materials(M) adds the lm_* materials;  handles(bid) / build(B, bid, r, P, He, Ht)
replace the generic extruded building for the GIS footprint `bid`.
"""
import bpy, math, random
from mathutils import Vector, geometry as mgeo
from sc_lib import Frame, NB, _nt, _img, _mapping, _vmul, _MEANS, mat_paint, mat_flat, mat_pbr

MICRO = ("lm_muntin", "lm_tracery", "lm_iron", "lm_cap", "lm_baluster", "lm_clockhand", "lm_crest")

# ====================================================================== materials
def _pbr(name, tex, size, target, sat=1.0, streak=0.0, ao=0.0, ao_dist=0.5, mottle=0.12, nstrength=1.0,
         rough_add=0.0, rough_min=0.0, rot2=0.0, post=None, joint_u=0.0, joint_v=0.0, joint_w=0.012, metallic=0.0):
    """Scanned PBR set re-tinted to `target`, with an optional `post(nb, col, pos, u, v) -> col` colour hook
    (world-position bands for polychrome brick and slate)."""
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv(); ob = nb.obj()
    va = _mapping(nb, uvv, 1.0 / size)
    vb = _mapping(nb, uvv, 1.0 / (size * (1.618 if rot2 else 1.0)), rot=rot2, loc=(0.37, 0.71, 0))
    A = _img(nb, tex, "diff", va, "sRGB"); Bt = _img(nb, tex, "diff", vb, "sRGB")
    N = _img(nb, tex, "nor", va, "Non-Color"); R = _img(nb, tex, "rough", va, "Non-Color")
    mask = nb.math("SMOOTHSTEP", 0.38, 0.62, nb.noise(ob, 0.11, 4))
    col = nb.mixc(mask, A.outputs[0], Bt.outputs[0])
    if sat != 1.0:
        hsv = nb.n("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat
        nb.link(col, hsv.inputs["Color"]); col = hsv.outputs[0]
    mean = _MEANS.get(tex, [0.3, 0.3, 0.3]); lum = sum(mean) / 3
    mcol = tuple(lum + (c - lum) * sat for c in mean)
    col = _vmul(nb, col, tuple(t / max(c, 1e-3) for t, c in zip(target, mcol)))
    if mottle:
        mm = nb.n("ShaderNodeMapRange"); mm.inputs["To Min"].default_value = 1 - mottle; mm.inputs["To Max"].default_value = 1 + mottle * 0.6
        nb.link(nb.noise(ob, 0.07, 5, 0.6), mm.inputs["Value"]); col = _vmul(nb, col, mm.outputs[0])
    if post: col = post(nb, col, ob, u, v)
    if streak:
        st = nb.noise(uvv, 1.0, 6, 0.6, sx=5.0, sy=0.22)
        col = nb.mixc(nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.45, 0.85, st), streak), col, tuple(c * 0.35 for c in target))
    height = None
    for coord, sp in ((u, joint_u), (v, joint_v)):
        if sp:
            j = nb.joints(coord, sp, joint_w); height = j if height is None else nb.math("MAXIMUM", height, j)
    if height is not None:
        col = nb.mixc(nb.math("MULTIPLY", height, 0.55), col, tuple(c * 0.45 for c in target))
        height = nb.math("MULTIPLY", height, -2.0)
    if ao:
        aon = nb.n("ShaderNodeAmbientOcclusion"); aon.samples = 6; aon.inputs["Distance"].default_value = ao_dist
        occ = nb.math("SMOOTHSTEP", 0.05, 0.7, nb.math("SUBTRACT", 1.0, aon.outputs["AO"]))
        occ = nb.math("MULTIPLY", occ, nb.math("ADD", 0.5, nb.noise(ob, 1.3, 5)))
        col = nb.mixc(nb.math("MULTIPLY", occ, ao, clamp=True), col, (0.045, 0.042, 0.036))
    nb.link(col, bsdf.inputs["Base Color"])
    nb.link(nb.math("MAXIMUM", nb.math("ADD", R.outputs[0], rough_add, clamp=True), rough_min), bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metallic
    nm = nb.n("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nm.inputs["Strength"].default_value = nstrength
    nb.link(N.outputs[0], nm.inputs["Color"])
    if height is not None:
        bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.004
        nb.link(height, bp.inputs["Height"]); nb.link(nm.outputs[0], bp.inputs["Normal"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    else:
        nb.link(nm.outputs[0], bsdf.inputs["Normal"])
    return m

def _zcoord(nb, ob):
    s = nb.n("ShaderNodeSeparateXYZ"); nb.link(ob, s.inputs[0]); return s.outputs[2]

def _bands(stops, period):
    """Colour hook: constant colour ramp over fract(z / period) multiplied into the texture detail."""
    def post(nb, col, ob, u, v):
        z = _zcoord(nb, ob)
        f = nb.math("FRACT", nb.math("DIVIDE", z, period))
        r = nb.n("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"
        el = r.color_ramp.elements
        el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
        el[1].position, el[1].color = stops[1][0], (*stops[1][1], 1)
        for p_, c_ in stops[2:]:
            e = el.new(p_); e.color = (*c_, 1)
        nb.link(f, r.inputs[0])
        return nb.mixc(1.0, col, r.outputs[0], "MULTIPLY")
    return post

def _poly_slate_post(nb, col, ob, u, v):
    """Memorial Hall roofs: grey slate with courses of red and green slate and a band of diamonds, in world z."""
    z = _zcoord(nb, ob)
    f = nb.math("FRACT", nb.math("DIVIDE", z, 3.3))
    r = nb.n("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; el = r.color_ramp.elements
    G, RD, GR, BK = (1.0, 1.0, 1.05), (2.3, 0.85, 0.72), (0.85, 1.35, 1.0), (0.55, 0.55, 0.6)
    el[0].position, el[0].color = 0.0, (*G, 1); el[1].position, el[1].color = 0.36, (*RD, 1)
    for p_, c_ in ((0.52, G), (0.62, BK), (0.68, GR), (0.84, G)):
        e = el.new(p_); e.color = (*c_, 1)
    nb.link(f, r.inputs[0])
    # diamonds of red slate inside the plain grey course (|du| + |dz| < k)
    du = nb.math("ABSOLUTE", nb.math("SUBTRACT", nb.math("FRACT", nb.math("DIVIDE", u, 1.1)), 0.5))
    dz = nb.math("ABSOLUTE", nb.math("SUBTRACT", nb.math("FRACT", nb.math("DIVIDE", nb.math("ADD", z, 0.95), 3.3)), 0.5))
    dia = nb.math("LESS_THAN", nb.math("ADD", du, nb.math("MULTIPLY", dz, 5.5)), 0.42)
    c2 = nb.mixc(dia, r.outputs[0], (*RD, 1) if False else RD)
    return nb.mixc(1.0, col, c2, "MULTIPLY")

def _leaded_glass(name, tint=(0.30, 0.33, 0.32), pane=(0.32, 0.42), dark=0.02):
    """Stained / leaded glass seen from outside: dark glossy quarries in a lead lattice."""
    m, nt, out = _nt(name); nb = NB(nt)
    uvv, u, v = nb.uv(); ob = nb.obj()
    a = nb.math("ADD", u, v); b = nb.math("SUBTRACT", u, v)
    la = nb.joints(a, pane[0], 0.018); lb = nb.joints(b, pane[0], 0.018)
    lead = nb.math("MAXIMUM", la, lb)
    vor = nb.n("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 2.5; nb.link(ob, vor.inputs["Vector"])
    icol = nb.mixc(nb.math("MULTIPLY", vor.outputs["Distance"], 0.8), (dark * 1.6, dark * 1.1, dark * 0.9), (dark * 0.7, dark * 0.9, dark * 1.6))
    df = nb.n("ShaderNodeBsdfDiffuse"); nb.link(icol, df.inputs["Color"])
    gl = nb.n("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.06; gl.inputs["Color"].default_value = (*tint, 1)
    vm = nb.n("ShaderNodeVectorMath"); vm.operation = "SUBTRACT"; nb.link(vor.outputs["Color"], vm.inputs[0]); vm.inputs[1].default_value = (0.5, 0.5, 0.5)
    vs = nb.n("ShaderNodeVectorMath"); vs.operation = "SCALE"; nb.link(vm.outputs[0], vs.inputs[0]); vs.inputs["Scale"].default_value = 0.06
    geo = nb.n("ShaderNodeNewGeometry")
    va = nb.n("ShaderNodeVectorMath"); va.operation = "ADD"; nb.link(geo.outputs["Normal"], va.inputs[0]); nb.link(vs.outputs[0], va.inputs[1])
    vn = nb.n("ShaderNodeVectorMath"); vn.operation = "NORMALIZE"; nb.link(va.outputs[0], vn.inputs[0])
    nb.link(vn.outputs[0], gl.inputs["Normal"])
    fr = nb.n("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.52; nb.link(vn.outputs[0], fr.inputs["Normal"])
    mx = nb.n("ShaderNodeMixShader"); nb.link(nb.math("ADD", nb.math("MULTIPLY", fr.outputs[0], 1.3), 0.08, clamp=True), mx.inputs[0])
    nb.link(df.outputs[0], mx.inputs[1]); nb.link(gl.outputs[0], mx.inputs[2])
    lb_ = nb.n("ShaderNodeBsdfPrincipled"); lb_.inputs["Base Color"].default_value = (0.03, 0.03, 0.03, 1); lb_.inputs["Roughness"].default_value = 0.5
    mx2 = nb.n("ShaderNodeMixShader"); nb.link(lead, mx2.inputs[0]); nb.link(mx.outputs[0], mx2.inputs[1]); nb.link(lb_.outputs[0], mx2.inputs[2])
    nb.link(mx2.outputs[0], out.inputs[0])
    return m

def _sash_glass(name, tint=(0.50, 0.55, 0.56)):
    """Old crown glass in sash windows: slightly wavy mirror over dim rooms, a few with blinds / lights."""
    m, nt, out = _nt(name); nb = NB(nt)
    geo = nb.n("ShaderNodeNewGeometry"); ob = nb.obj()
    vor = nb.n("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 0.8; nb.link(geo.outputs["Position"], vor.inputs["Vector"])
    sep = nb.n("ShaderNodeSeparateColor"); nb.link(vor.outputs["Color"], sep.inputs[0])
    wav = nb.noise(ob, 6.0, 2)
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.01; bp.inputs["Strength"].default_value = 0.08; nb.link(wav, bp.inputs["Height"])
    vm = nb.n("ShaderNodeVectorMath"); vm.operation = "SUBTRACT"; nb.link(vor.outputs["Color"], vm.inputs[0]); vm.inputs[1].default_value = (0.5, 0.5, 0.5)
    vs = nb.n("ShaderNodeVectorMath"); vs.operation = "SCALE"; nb.link(vm.outputs[0], vs.inputs[0]); vs.inputs["Scale"].default_value = 0.03
    va = nb.n("ShaderNodeVectorMath"); va.operation = "ADD"; nb.link(bp.outputs[0], va.inputs[0]); nb.link(vs.outputs[0], va.inputs[1])
    vn = nb.n("ShaderNodeVectorMath"); vn.operation = "NORMALIZE"; nb.link(va.outputs[0], vn.inputs[0])
    gl = nb.n("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.015; gl.inputs["Color"].default_value = (*tint, 1); nb.link(vn.outputs[0], gl.inputs["Normal"])
    lit = nb.math("SMOOTHSTEP", 0.82, 0.96, sep.outputs[0])
    icol = nb.mixc(lit, (0.010, 0.010, 0.009), (0.32, 0.27, 0.19))
    icol = nb.mixc(nb.math("SMOOTHSTEP", 0.6, 0.9, sep.outputs[1]), icol, (0.22, 0.21, 0.18))     # drawn blinds / curtains
    df = nb.n("ShaderNodeBsdfDiffuse"); nb.link(icol, df.inputs["Color"])
    fr = nb.n("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.52; nb.link(vn.outputs[0], fr.inputs["Normal"])
    mx = nb.n("ShaderNodeMixShader"); nb.link(nb.math("ADD", nb.math("MULTIPLY", fr.outputs[0], 1.4), 0.07, clamp=True), mx.inputs[0])
    nb.link(df.outputs[0], mx.inputs[1]); nb.link(gl.outputs[0], mx.inputs[2]); nb.link(mx.outputs[0], out.inputs[0])
    return m

def _clock_face(name):
    """Clock dial: cream enamel with a black chapter ring and hour marks, from object-space radius around each dial."""
    m, nt, out = _nt(name); nb = NB(nt)
    bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bs.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv()
    bs.inputs["Base Color"].default_value = (0.72, 0.70, 0.62, 1); bs.inputs["Roughness"].default_value = 0.35
    return m

BRICK_MH = (0.27, 0.095, 0.06)
def materials(M):
    sand = (0.50, 0.42, 0.31)
    M.update({
        # Memorial Hall: red brick with bands of black brick and buff Nova Scotia sandstone
        "lm_mh_brick": _pbr("LM_MemHall_Brick", "brick_wall_02", 1.8, BRICK_MH, sat=1.05, streak=0.22, ao=0.5, ao_dist=0.5, mottle=0.16, nstrength=1.2,
                            post=_bands([(0.0, (1, 1, 1)), (0.80, (0.32, 0.30, 0.30)), (0.86, (1, 1, 1))], 1.45)),
        "lm_sand": _pbr("LM_Sandstone_Buff", "white_plaster_02", 1.4, sand, sat=0.6, streak=0.35, ao=0.5, ao_dist=0.3, mottle=0.18, joint_v=0.55, joint_u=0.9, joint_w=0.008),
        "lm_tracery": _pbr("LM_Tracery_Stone", "white_plaster_02", 1.0, (0.46, 0.39, 0.29), sat=0.6, streak=0.3, mottle=0.15),
        "lm_slate_poly": _pbr("LM_Slate_Polychrome", "roof_slates_02", 1.6, (0.105, 0.10, 0.11), sat=0.35, mottle=0.25, nstrength=1.3, rough_min=0.4, post=_poly_slate_post),
        "lm_slate": _pbr("LM_Slate_Grey", "roof_slates_02", 1.6, (0.10, 0.10, 0.11), sat=0.35, mottle=0.3, nstrength=1.3, rough_min=0.4),
        "lm_lead": _leaded_glass("LM_Leaded_Glass"),
        "lm_glass": _sash_glass("LM_Sash_Glass"),
        "lm_iron": mat_paint("LM_Wrought_Iron", (0.018, 0.018, 0.017), rough=0.5, metallic=0.6, dirt=0.05),
        "lm_crest": mat_paint("LM_Iron_Cresting", (0.02, 0.022, 0.02), rough=0.5, metallic=0.6, dirt=0.05),
        "lm_gold": mat_paint("LM_Gilding", (0.85, 0.60, 0.22), rough=0.22, metallic=1.0, dirt=0.03),
        "lm_clock": _clock_face("LM_Clock_Dial"),
        "lm_clockhand": mat_paint("LM_Clock_Hands", (0.02, 0.02, 0.02), rough=0.4, metallic=0.4, dirt=0.0),
        "lm_oak": mat_pbr("LM_Oak_Door", "painted_plaster_wall", 1.0, (0.09, 0.045, 0.022), sat=0.8, joint_u=0.16, joint_w=0.01, streak=0.2, rot2=0.0),
        "lm_granite": _pbr("LM_Granite_Base", "granite_tile", 1.2, (0.33, 0.32, 0.31), sat=0.3, streak=0.2, mottle=0.12, joint_v=0.6, joint_u=1.3, joint_w=0.006),
        # Georgian Harvard: water-struck red brick, white wood, brownstone and granite trims
        "lm_brick": _pbr("LM_Brick_Georgian", "red_brick_03", 1.3, (0.25, 0.085, 0.055), sat=1.0, streak=0.25, ao=0.45, ao_dist=0.5, mottle=0.2, nstrength=1.2),
        "lm_brick_old": _pbr("LM_Brick_Colonial", "red_brick_03", 1.3, (0.21, 0.075, 0.05), sat=0.95, streak=0.35, ao=0.5, ao_dist=0.5, mottle=0.28, nstrength=1.3),
        "lm_brick_dk": _pbr("LM_Brick_Dark", "brick_wall_02", 1.6, (0.16, 0.06, 0.04), sat=1.0, streak=0.3, ao=0.45, ao_dist=0.5, mottle=0.2, nstrength=1.2),
        "lm_white": mat_pbr("LM_Painted_Wood", "painted_plaster_wall", 2.0, (0.72, 0.71, 0.67), sat=0.2, streak=0.2, ao=0.35, mottle=0.05, rot2=0.0),
        "lm_muntin": mat_paint("LM_Sash_Bars", (0.74, 0.73, 0.69), rough=0.4, dirt=0.05),
        "lm_lime": _pbr("LM_Limestone", "white_plaster_02", 1.6, (0.55, 0.52, 0.45), sat=0.5, streak=0.3, ao=0.5, ao_dist=0.35, mottle=0.1, joint_v=0.62, joint_u=1.25, joint_w=0.006),
        "lm_cap": _pbr("LM_Carved_Stone", "white_plaster_02", 1.0, (0.55, 0.52, 0.45), sat=0.5, streak=0.25, mottle=0.1),
        "lm_brown": _pbr("LM_Brownstone", "white_plaster_02", 1.4, (0.20, 0.11, 0.08), sat=0.8, streak=0.3, ao=0.4, mottle=0.15, joint_v=0.5, joint_w=0.006),
        "lm_ugranite": _pbr("LM_Chelmsford_Granite", "granite_tile", 1.6, (0.47, 0.46, 0.44), sat=0.25, streak=0.3, ao=0.5, ao_dist=0.4, mottle=0.12, joint_v=0.52, joint_u=1.5, joint_w=0.007),
        "lm_baluster": mat_pbr("LM_Balusters", "painted_plaster_wall", 2.0, (0.70, 0.69, 0.65), sat=0.2, rot2=0.0),
        "lm_shutter": mat_paint("LM_Shutter_Green", (0.015, 0.035, 0.022), rough=0.45, dirt=0.1),
        "lm_door": mat_paint("LM_Door_Black", (0.012, 0.012, 0.012), rough=0.25, dirt=0.05),
        "lm_door_red": mat_paint("LM_Door_Red", (0.16, 0.015, 0.012), rough=0.3, dirt=0.05),
        "lm_copper": mat_pbr("LM_Copper_Verdigris", "rust_coarse_01", 2.0, (0.16, 0.30, 0.24), sat=0.35, mottle=0.3, streak=0.4, rough_min=0.45),
        "lm_tile": mat_pbr("LM_Roof_Tile_Red", "roof_slates_02", 1.2, (0.22, 0.07, 0.04), sat=0.8, mottle=0.3, nstrength=1.4, rot2=0.0),
        "lm_dome_blue": mat_paint("LM_Dome_Blue", (0.035, 0.12, 0.30), rough=0.3, metallic=0.4, dirt=0.12),
        "lm_dome_red": mat_paint("LM_Dome_Red", (0.30, 0.035, 0.025), rough=0.3, metallic=0.3, dirt=0.12),
        "lm_modglass": _sash_glass("LM_Curtain_Glass", tint=(0.45, 0.55, 0.58)),
        "lm_alu": mat_paint("LM_Aluminium", (0.55, 0.56, 0.57), rough=0.35, metallic=0.7, dirt=0.05),
        "lm_roof": mat_pbr("LM_Roof_Flat", "concrete_floor_worn_001", 3.0, (0.34, 0.34, 0.33), sat=0.2, stains=0.5, stain_size=12.0, seams=0.4, mottle=0.15),
    })

# ====================================================================== geometry kit
class LF:
    """Local frame: x along the building's main axis, y across, z up.  Origin + rotation fitted to the footprint."""
    def __init__(self, B, ox, oy, ang_deg):
        self.B = B; a = math.radians(ang_deg); self.c, self.s = math.cos(a), math.sin(a); self.o = (ox, oy)
    def w(self, x, y, z=0.0):
        return (self.o[0] + self.c * x - self.s * y, self.o[1] + self.s * x + self.c * y, z)
    def loc(self, X, Y):
        dx, dy = X - self.o[0], Y - self.o[1]; return (self.c * dx + self.s * dy, -self.s * dx + self.c * dy)
    def box(self, m, x0, x1, y0, y1, z0, z1):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        W = self.w
        self.B.hexa(m, [W(x0, y0, z0), W(x1, y0, z0), W(x1, y1, z0), W(x0, y1, z0), W(x0, y0, z1), W(x1, y0, z1), W(x1, y1, z1), W(x0, y1, z1)])
    def hexa(self, m, pts):
        self.B.hexa(m, [self.w(*p) for p in pts])
    def poly(self, m, pts, uvs=None):
        return self.B.poly(m, [self.w(*p) for p in pts], uvs)
    def frame(self, x0, y0, x1, y1):
        return Frame.between(self.w(x0, y0)[:2], self.w(x1, y1)[:2])
    def ngon_prism(self, m, x, y, r, z0, z1, n=8, rot=None, r_top=None, cap=True, bottom=False):
        rot = math.pi / n if rot is None else rot; rt = r if r_top is None else r_top
        a0 = [self.w(x + r * math.cos(rot + 2 * math.pi * i / n), y + r * math.sin(rot + 2 * math.pi * i / n), z0) for i in range(n)]
        a1 = [self.w(x + rt * math.cos(rot + 2 * math.pi * i / n), y + rt * math.sin(rot + 2 * math.pi * i / n), z1) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n; self.B.poly(m, [a0[i], a0[j], a1[j], a1[i]])
        if cap and rt > 1e-4: self.B.poly(m, a1)
        if bottom: self.B.poly(m, a0[::-1])
    def pyramid(self, m, x, y, r, z0, apex, n=4, rot=None):
        rot = math.pi / n if rot is None else rot
        a0 = [self.w(x + r * math.cos(rot + 2 * math.pi * i / n), y + r * math.sin(rot + 2 * math.pi * i / n), z0) for i in range(n)]
        for i in range(n): self.B.poly(m, [a0[i], a0[(i + 1) % n], self.w(x, y, apex)])

def shape(a, b, zb, zs, kind, n=10):
    """Opening outline (s, z), CCW seen from outside, starting bottom-left.  zs = springing (top of the jambs)."""
    w = b - a; m = (a + b) / 2
    if kind == "rect":
        return [(a, zb), (b, zb), (b, zs), (a, zs)]
    if kind == "round":
        return [(a, zb), (b, zb)] + [(m + w / 2 * math.cos(math.pi * i / n), zs + w / 2 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    if kind == "seg":                                                    # segmental arch, rise = w/8
        rise = w / 8; R = (w * w / 4 + rise * rise) / (2 * rise); zc = zs + rise - R; t0 = math.asin((w / 2) / R)
        return [(a, zb), (b, zb)] + [(m + R * math.sin(t0 - 2 * t0 * i / n), zc + R * math.cos(t0 - 2 * t0 * i / n)) for i in range(n + 1)]
    if kind in ("pointed", "lancet", "drop"):                            # two arcs, radius = k * w, centres on the springing line
        k = {"pointed": 1.0, "lancet": 1.35, "drop": 0.72}[kind]; R = k * w
        cr, cl = b - R, a + R                                            # right side arc centred at cr, left at cl
        top = (R * R - (m - cr) ** 2) ** 0.5
        tr = math.atan2(top, m - cr); tl = math.atan2(top, m - cl)
        h = n // 2
        right = [(cr + R * math.cos(tr * i / h), zs + R * math.sin(tr * i / h)) for i in range(h + 1)]
        left = [(cl + R * math.cos(tl + (math.pi - tl) * i / h), zs + R * math.sin(tl + (math.pi - tl) * i / h)) for i in range(1, h + 1)]
        return [(a, zb), (b, zb)] + right + left
    raise ValueError(kind)

def apex(a, b, zs, kind):
    w = b - a
    if kind == "rect": return zs
    if kind == "round": return zs + w / 2
    if kind == "seg": return zs + w / 8
    k = {"pointed": 1.0, "lancet": 1.35, "drop": 0.72}[kind]; R = k * w; m = (a + b) / 2
    return zs + (R * R - (m - (b - R)) ** 2) ** 0.5

def wall(B, F, m, outer, holes=()):
    """Planar wall in frame F: outer outline + hole outlines in (s, z); triangulated with holes."""
    loops = [[Vector((s, z, 0.0)) for s, z in outer]] + [[Vector((s, z, 0.0)) for s, z in h] for h in holes]
    flat = [v for l in loops for v in l]
    try: tris = mgeo.tessellate_polygon(loops)
    except Exception: return
    for t in tris:
        B.poly(m, [F.p(flat[i].x, 0.0, flat[i].y) for i in (t[0], t[1], t[2])])

def reveal(B, F, pts, d, m, skip_bottom=True):
    n = len(pts)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        if skip_bottom and i == 0: continue
        B.poly(m, [F.p(p[0], 0, p[1]), F.p(q[0], 0, q[1]), F.p(q[0], -d, q[1]), F.p(p[0], -d, p[1])])

def arch_bar(B, F, pts, d0, d1, th, m):
    """Moulding / tracery bar following an (s, z) polyline at depth d0..d1 (outward +), thickness th in the wall plane."""
    o = F.p(0, (d0 + d1) / 2, 0)
    B.sweep(m, (o[0], o[1]), F.t, [(s, z) for s, z in pts], abs(d1 - d0), th)

def offset_outline(pts, k):
    """Grow an arch outline outward by k (approximate: push each point away from the centroid of its arch)."""
    xs = [p[0] for p in pts]; a, b = min(xs), max(xs); m = (a + b) / 2; zb = pts[0][1]
    zs = min(p[1] for p in pts[2:]) if len(pts) > 2 else zb
    out = []
    for s, z in pts:
        if z <= zs + 1e-6:
            out.append((s - k if s < m else s + k, z))
        else:
            dx, dz = s - m, z - zs; L = math.hypot(dx, dz) or 1
            out.append((s + dx / L * k, z + dz / L * k))
    return out

# ---------------------------------------------------------------------- windows
def gothic_window(B, F, a, b, zb, zs, kind="pointed", lights=2, d=0.35, glass="lm_lead", wallrev="lm_mh_brick",
                  stone="lm_sand", hood=True, rose=True, sill=True):
    """Pointed window with a stone surround, hood mould, mullions, sub-arches and an oculus in the head."""
    pts = shape(a, b, zb, zs, kind, 16)
    reveal(B, F, pts, d, stone)
    B.poly(glass, [F.p(s, -d, z) for s, z in pts])
    w = b - a; ap = apex(a, b, zs, kind)
    if sill: B.fbox(stone, F, a - 0.15, b + 0.15, -0.05, 0.14, zb - 0.22, zb)
    if hood:                                                            # label / hood mould over the arch + voussoir ring
        ring = offset_outline(pts[2:], 0.16)
        arch_bar(B, F, ring, 0.0, 0.10, 0.32, stone)
        lab = offset_outline(pts[2:], 0.42)
        arch_bar(B, F, lab, 0.0, 0.16, 0.13, stone)
        B.fbox(stone, F, lab[0][0] - 0.25, lab[0][0] + 0.05, 0.0, 0.16, lab[0][1] - 0.18, lab[0][1] + 0.05)
        B.fbox(stone, F, lab[-1][0] - 0.05, lab[-1][0] + 0.25, 0.0, 0.16, lab[-1][1] - 0.18, lab[-1][1] + 0.05)
    if lights < 2: return pts
    dt = -d + 0.12; th = 0.11 if w < 3 else 0.16
    lw = w / lights
    for i in range(1, lights):                                          # mullions up to the springing
        s_ = a + lw * i
        B.fbox("lm_tracery", F, s_ - th / 2, s_ + th / 2, -d + 0.02, -d + 0.22, zb, zs + 0.05)
    sub_zs = zs + 0.05
    for i in range(lights):                                             # sub-arches over each light
        sa, sb = a + lw * i, a + lw * (i + 1)
        sp = shape(sa, sb, zb, sub_zs, "pointed", 10)[2:]
        arch_bar(B, F, sp, -d + 0.03, -d + 0.21, th, "lm_tracery")
    if rose:                                                            # oculus with cusps in the head
        top_sub = apex(a, a + lw, sub_zs, "pointed")
        cz = (top_sub + ap) / 2 + 0.05; r = min((ap - top_sub) / 2 - 0.08, w / 4)
        if r > 0.18:
            cpts = [(a + w / 2 + r * math.cos(2 * math.pi * i / 20), cz + r * math.sin(2 * math.pi * i / 20)) for i in range(21)]
            arch_bar(B, F, cpts, -d + 0.03, -d + 0.21, th, "lm_tracery")
            for k in range(4 if lights < 4 else 6):                     # foils
                ang = 2 * math.pi * k / (4 if lights < 4 else 6) + math.pi / 2
                fx, fz = a + w / 2 + r * 0.52 * math.cos(ang), cz + r * 0.52 * math.sin(ang)
                fpts = [(fx + r * 0.42 * math.cos(2 * math.pi * i / 12), fz + r * 0.42 * math.sin(2 * math.pi * i / 12)) for i in range(13)]
                arch_bar(B, F, fpts, -d + 0.05, -d + 0.17, th * 0.6, "lm_tracery")
    return pts

def sash_window(B, F, a, b, zb, zt, d=0.24, cols=3, rows=4, kind="rect", frame="lm_white", glass="lm_glass",
                sill="lm_lime", lintel=None, keystone=False, shutters=None):
    """Double-hung sash (default 12-over-12): boxed frame, meeting rail, muntin grid, stone sill, flat-arch lintel."""
    pts = shape(a, b, zb, zt, kind, 10)
    B.poly(glass, [F.p(s, -d - 0.04, z) for s, z in pts])
    reveal(B, F, pts, d, frame if kind == "rect" else frame, skip_bottom=True)
    t = 0.07; zm = (zb + zt) / 2
    B.fbox(frame, F, a, b, -d - 0.02, -d + 0.06, zb, zb + t * 1.4)
    B.fbox(frame, F, a, a + t, -d - 0.02, -d + 0.06, zb, zt); B.fbox(frame, F, b - t, b, -d - 0.02, -d + 0.06, zb, zt)
    if kind == "rect": B.fbox(frame, F, a, b, -d - 0.02, -d + 0.06, zt - t, zt)
    B.fbox(frame, F, a + t, b - t, -d - 0.04, -d + 0.04, zm - 0.04, zm + 0.04)      # meeting rail
    ga, gb = a + t, b - t
    for half, (z0, z1, dd) in enumerate(((zb + t * 1.4, zm - 0.04, -d - 0.02), (zm + 0.04, zt - t, -d + 0.02))):
        for i in range(1, cols):
            s_ = ga + (gb - ga) * i / cols
            B.fbox("lm_muntin", F, s_ - 0.016, s_ + 0.016, dd - 0.02, dd + 0.02, z0, z1 if kind == "rect" or half == 0 else min(z1, zt))
        for j in range(1, rows):
            z_ = z0 + (z1 - z0) * j / rows
            B.fbox("lm_muntin", F, ga, gb, dd - 0.02, dd + 0.02, z_ - 0.016, z_ + 0.016)
    if sill: B.fbox(sill, F, a - 0.1, b + 0.1, -0.04, 0.09, zb - 0.12, zb)
    if lintel:                                                           # splayed flat arch (jack arch) / stone lintel
        lm, h = lintel
        B.hexa(lm, [F.p(a - 0.05, 0.0, zt), F.p(b + 0.05, 0.0, zt), F.p(b + 0.05, 0.035, zt), F.p(a - 0.05, 0.035, zt),
                    F.p(a - 0.25, 0.0, zt + h), F.p(b + 0.25, 0.0, zt + h), F.p(b + 0.25, 0.035, zt + h), F.p(a - 0.25, 0.035, zt + h)])
        if keystone: B.fbox(lm, F, (a + b) / 2 - 0.13, (a + b) / 2 + 0.13, 0.0, 0.07, zt - 0.05, zt + h + 0.06)
    if shutters:
        sw = (b - a) / 2
        B.fbox(shutters, F, a - sw - 0.05, a - 0.05, 0.0, 0.04, zb, zt); B.fbox(shutters, F, b + 0.05, b + sw + 0.05, 0.0, 0.04, zb, zt)
    return pts

def door(B, F, a, b, z0, zt, kind="rect", d=0.45, m="lm_door", fan=False, surround="lm_white", pilasters=True, pediment=None):
    """Panelled double door in a reveal; optional fanlight, pilasters and pediment."""
    pts = shape(a, b, z0, zt, kind, 12)
    reveal(B, F, pts, d, surround)
    B.poly(m, [F.p(s, -d, z) for s, z in pts if z <= zt + 1e-6] if kind == "rect" else [F.p(s, -d, min(z, zt)) for s, z in pts[:3]] + [F.p(a, -d, zt)])
    if kind != "rect":
        B.poly("lm_glass", [F.p(s, -d + 0.01, z) for s, z in [(a, zt)] + [(s_, z_) for s_, z_ in pts[2:]] if z >= zt - 1e-6])
    w = b - a; ph = zt - z0
    for k in range(2):                                                   # door leaves: raised panels
        la, lb = a + w * k / 2 + 0.1, a + w * (k + 1) / 2 - 0.1
        for (pz0, pz1) in ((z0 + 0.25, z0 + ph * 0.42), (z0 + ph * 0.5, zt - 0.2)):
            if pz1 - pz0 > 0.2: B.fbox(m, F, la, lb, -d, -d + 0.035, pz0, pz1)
    if pilasters:
        for s_ in (a - 0.45, b + 0.05):
            B.fbox(surround, F, s_, s_ + 0.4, 0.0, 0.14, z0, zt + 0.1)
            B.fbox(surround, F, s_ - 0.04, s_ + 0.44, 0.0, 0.18, zt + 0.1, zt + 0.3)
        top = apex(a, b, zt, kind)
        B.fbox(surround, F, a - 0.6, b + 0.6, 0.0, 0.22, top + 0.05, top + 0.55)           # entablature
        if pediment:
            pz = top + 0.55; ph_ = (b - a + 1.4) * 0.22
            B.hexa(surround, [F.p(a - 0.75, 0.0, pz), F.p(b + 0.75, 0.0, pz), F.p(b + 0.75, 0.3, pz), F.p(a - 0.75, 0.3, pz),
                              F.p((a + b) / 2, 0.0, pz + ph_), F.p((a + b) / 2, 0.0, pz + ph_), F.p((a + b) / 2, 0.3, pz + ph_), F.p((a + b) / 2, 0.3, pz + ph_)])
    return pts

def course(B, F, s0, s1, z0, z1, d, m, gaps=()):
    """Horizontal string course from s0..s1, interrupted at gaps [(a, b), ...]."""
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

def gable_roof(L, m, x0, x1, y0, y1, ze, ridge, ov=0.4, along="x", end0="gable", end1="gable", uvs=True):
    """Pitched roof over a rectangle in a local frame L, ridge along x (or y).  Ends: 'gable' or 'hip'."""
    if along == "y":
        # swap axes via a tiny adapter
        class _A:
            def __init__(s, L): s.L = L
            def poly(s, m_, pts, uv=None): return s.L.poly(m_, [(p[1], p[0], p[2]) for p in pts][::-1], uv[::-1] if uv else None)
        return gable_roof(_A(L), m, y0, y1, x0, x1, ze, ridge, ov, "x", end0, end1, uvs)
    yc = (y0 + y1) / 2; hw = (y1 - y0) / 2 + ov; rise = ridge - ze; slope = math.hypot(hw, rise)
    zlo = ze - ov * rise / ((y1 - y0) / 2)                                # eave drops by the overhang
    hx0 = x0 - ov if end0 == "gable" else x0 - ov + hw * 0.0
    a0 = x0 - ov; a1 = x1 + ov
    r0 = a0 + (hw if end0 == "hip" else 0.0); r1 = a1 - (hw if end1 == "hip" else 0.0)
    def uv(pts):
        return [(p[0], (abs(p[1] - yc) * -1 + hw) / hw * slope) for p in pts] if uvs else None
    S = [(a0, yc - hw, zlo), (a1, yc - hw, zlo), (r1, yc, ridge), (r0, yc, ridge)]
    N = [(a1, yc + hw, zlo), (a0, yc + hw, zlo), (r0, yc, ridge), (r1, yc, ridge)]
    L.poly(m, S, uv(S)); L.poly(m, N, uv(N))
    if end0 == "hip": L.poly(m, [(a0, yc + hw, zlo), (a0, yc - hw, zlo), (r0, yc, ridge)])
    if end1 == "hip": L.poly(m, [(a1, yc - hw, zlo), (a1, yc + hw, zlo), (r1, yc, ridge)])
    # soffits (underside) so the eaves read from below
    L.poly(m, [(a0, yc - hw, zlo - 0.02), (a1, yc - hw, zlo - 0.02), (a1, y0, ze - 0.02), (a0, y0, ze - 0.02)])
    L.poly(m, [(a1, yc + hw, zlo - 0.02), (a0, yc + hw, zlo - 0.02), (a0, y1, ze - 0.02), (a1, y1, ze - 0.02)])

def cresting(L, x0, x1, y, z, h=0.55, step=0.32, m="lm_crest"):
    """Iron ridge cresting: top rail, posts, and fleur finials at intervals."""
    if x1 < x0: x0, x1 = x1, x0
    L.box(m, x0, x1, y - 0.02, y + 0.02, z + h - 0.04, z + h)
    L.box(m, x0, x1, y - 0.02, y + 0.02, z + 0.08, z + 0.12)
    n = max(1, int((x1 - x0) / step))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        L.box(m, x - 0.015, x + 0.015, y - 0.015, y + 0.015, z, z + h + (0.18 if i % 4 == 0 else 0.0))
        if i % 4 == 0: L.pyramid(m, x, y, 0.06, z + h + 0.18, z + h + 0.34, 4)

def pinnacle(L, x, y, z0, h, r, m="lm_sand", roof="lm_slate_poly", n=8, spire=2.2):
    """Gothic pinnacle: octagonal shaft, gabletted cap ring, steep spirelet with a finial."""
    L.ngon_prism(m, x, y, r, z0, z0 + h, n)
    L.ngon_prism(m, x, y, r * 1.18, z0 + h, z0 + h + 0.25, n)
    L.pyramid(roof, x, y, r * 1.1, z0 + h + 0.25, z0 + h + 0.25 + spire * r * 2, n)
    L.ngon_prism("lm_iron", x, y, 0.025, z0 + h + 0.2 + spire * r * 2, z0 + h + 0.7 + spire * r * 2, 4)

def buttress(L, x, y, nx, ny, w, d, z0, z1, m, cap="lm_sand", steps=2):
    """Stepped buttress at (x, y) on a wall with outward normal (nx, ny): depth d, width w, set-offs with sloped caps."""
    tx, ty = -ny, nx
    for k in range(steps):
        dd = d * (steps - k) / steps; za = z0 + (z1 - z0) * k / steps; zb_ = z0 + (z1 - z0) * (k + 1) / steps
        p = lambda s_, e_, z_: (x + tx * s_ + nx * e_, y + ty * s_ + ny * e_, z_)
        L.hexa(m, [p(-w / 2, 0, za), p(w / 2, 0, za), p(w / 2, dd, za), p(-w / 2, dd, za),
                   p(-w / 2, 0, zb_ - 0.5), p(w / 2, 0, zb_ - 0.5), p(w / 2, dd, zb_ - 0.5), p(-w / 2, dd, zb_ - 0.5)])
        dn = d * (steps - k - 1) / steps                                 # weathered set-off
        L.hexa(cap, [p(-w / 2 - 0.03, 0, zb_ - 0.5), p(w / 2 + 0.03, 0, zb_ - 0.5), p(w / 2 + 0.03, dd + 0.05, zb_ - 0.5), p(-w / 2 - 0.03, dd + 0.05, zb_ - 0.5),
                     p(-w / 2 - 0.03, 0, zb_ + 0.02), p(w / 2 + 0.03, 0, zb_ + 0.02), p(w / 2 + 0.03, dn + 0.02, zb_ + 0.02), p(-w / 2 - 0.03, dn + 0.02, zb_ + 0.02)])

def clock(L, x, y, z, nx, ny, r, face="lm_clock"):
    """Clock dial facing (nx, ny): disc, chapter ring, 12 hour marks and two hands."""
    tx, ty = -ny, nx
    def P(u, v, e): return (x + tx * u + nx * e, y + ty * u + ny * e, z + v)
    seg = 24
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        L.poly(face, [P(0, 0, 0.06), P(r * math.cos(a0), r * math.sin(a0), 0.06), P(r * math.cos(a1), r * math.sin(a1), 0.06)])
        for (r0, r1, mm) in ((r, r * 1.12, "lm_sand"),):
            L.hexa(mm, [P(r0 * math.cos(a0), r0 * math.sin(a0), 0.0), P(r1 * math.cos(a0), r1 * math.sin(a0), 0.0), P(r1 * math.cos(a1), r1 * math.sin(a1), 0.0), P(r0 * math.cos(a1), r0 * math.sin(a1), 0.0),
                        P(r0 * math.cos(a0), r0 * math.sin(a0), 0.14), P(r1 * math.cos(a0), r1 * math.sin(a0), 0.14), P(r1 * math.cos(a1), r1 * math.sin(a1), 0.14), P(r0 * math.cos(a1), r0 * math.sin(a1), 0.14)])
    for k in range(12):
        a = 2 * math.pi * k / 12; c, s = math.cos(a), math.sin(a); l0 = r * (0.78 if k % 3 else 0.7)
        L.hexa("lm_clockhand", [P(c * l0 - s * 0.03, s * l0 + c * 0.03, 0.06), P(c * r * 0.92 - s * 0.03, s * r * 0.92 + c * 0.03, 0.06), P(c * r * 0.92 + s * 0.03, s * r * 0.92 - c * 0.03, 0.06), P(c * l0 + s * 0.03, s * l0 - c * 0.03, 0.06),
                                P(c * l0 - s * 0.03, s * l0 + c * 0.03, 0.09), P(c * r * 0.92 - s * 0.03, s * r * 0.92 + c * 0.03, 0.09), P(c * r * 0.92 + s * 0.03, s * r * 0.92 - c * 0.03, 0.09), P(c * l0 + s * 0.03, s * l0 - c * 0.03, 0.09)])
    for (ang, ln, wd) in ((math.radians(60), 0.55, 0.05), (math.radians(-80), 0.82, 0.035)):   # ten past two
        c, s = math.cos(ang), math.sin(ang)
        L.hexa("lm_clockhand", [P(-s * wd, c * wd, 0.1), P(c * r * ln - s * wd * 0.4, s * r * ln + c * wd * 0.4, 0.1), P(c * r * ln + s * wd * 0.4, s * r * ln - c * wd * 0.4, 0.1), P(s * wd, -c * wd, 0.1),
                                P(-s * wd, c * wd, 0.13), P(c * r * ln - s * wd * 0.4, s * r * ln + c * wd * 0.4, 0.13), P(c * r * ln + s * wd * 0.4, s * r * ln - c * wd * 0.4, 0.13), P(s * wd, -c * wd, 0.13)])

def lframe(L, x0, y0, x1, y1):
    F, Ln = L.frame(x0, y0, x1, y1); return F, Ln

def corbel_cornice(B, F, s0, s1, z, m="lm_sand", step=0.7, d=0.45):
    """Stone eave cornice carried on a corbel table (small brackets every `step`)."""
    B.fbox(m, F, s0 - 0.1, s1 + 0.1, -0.02, d, z - 0.05, z + 0.32)
    B.fbox(m, F, s0 - 0.05, s1 + 0.05, -0.02, d * 0.55, z - 0.22, z - 0.05)
    n = int((s1 - s0) / step)
    for i in range(n):
        c = s0 + (s1 - s0) * (i + 0.5) / n
        B.fbox("lm_cap", F, c - 0.11, c + 0.11, -0.02, d * 0.5, z - 0.6, z - 0.22)

def base_course(B, F, s0, s1, m="lm_granite", h=0.85, d=0.08, gaps=()):
    course(B, F, s0, s1, 0.0, h, d, m, gaps)
    course(B, F, s0, s1, h, h + 0.12, d * 0.6, "lm_sand" if m == "lm_granite" else m, gaps)

def gable_coping(B, F, pts, m="lm_sand", w=0.75, th=0.28):
    arch_bar(B, F, pts, -0.3, w - 0.3, th, m)

# ====================================================================== MEMORIAL HALL (Ware & Van Brunt, 1870-78)
def memorial_hall(B, r, P, He, Ht):
    L = LF(B, 55.5, -84.6, -25.3)
    TC = 10.6; YS, YN = 3.0, 18.2               # nave clerestory walls
    AS, AN = -0.3, 21.5                          # aisle outer walls
    X0, XT0, XT1 = -6.0, 48.0, 62.0              # west front, transept walls
    EN, ER = 17.2, 28.5                          # nave eave / ridge
    AE, AR = 7.0, 9.0                            # aisle eave / lean-to top
    TE, TR = 19.0, 29.6                          # transept eave / ridge
    TY0, TY1 = -7.3, 27.4                        # transept gable ends
    bays = [0.0 + 7.0 * i for i in range(7)]      # buttress lines along the nave
    Wb = "lm_mh_brick"

    # ---------------- nave clerestory walls (south and north)
    for side in (0, 1):
        y = YS if side == 0 else YN
        F, Ln = L.frame(X0, y, XT0, y) if side == 0 else L.frame(XT0, y, X0, y)
        S = (lambda x: x - X0) if side == 0 else (lambda x: XT0 - x)
        holes = []; gaps = []
        for i in range(6):
            xc = (bays[i] + bays[i + 1]) / 2; a, b = S(xc) - 1.7, S(xc) + 1.7
            if a > b: a, b = b, a
            pts = gothic_window(B, F, a, b, 9.6, 13.4, "pointed", lights=2, d=0.4)
            holes.append(pts); gaps.append((a - 0.3, b + 0.3))
        wall(B, F, Wb, [(0, AE), (Ln, AE), (Ln, EN), (0, EN)], holes)
        course(B, F, 0, Ln, 9.35, 9.62, 0.12, "lm_sand", gaps)                 # sill course
        course(B, F, 0, Ln, 13.3, 13.55, 0.08, "lm_sand", gaps)                # springing band
        corbel_cornice(B, F, 0, Ln, EN)
        for xb in bays:                                                        # clerestory buttresses + pinnacles
            s_ = S(xb)
            B.fbox(Wb, F, s_ - 0.45, s_ + 0.45, 0.0, 0.75, AR - 0.6, EN - 0.2)
            B.hexa("lm_sand", [F.p(s_ - 0.5, 0.0, EN - 0.9), F.p(s_ + 0.5, 0.0, EN - 0.9), F.p(s_ + 0.5, 0.8, EN - 0.9), F.p(s_ - 0.5, 0.8, EN - 0.9),
                               F.p(s_ - 0.5, 0.0, EN - 0.2), F.p(s_ + 0.5, 0.0, EN - 0.2), F.p(s_ + 0.5, 0.8, EN - 0.2), F.p(s_ - 0.5, 0.8, EN - 0.2)])
            px, py, _ = F.p(s_, 0.38, 0)
            lx, ly = L.loc(px, py)
            pinnacle(L, lx, ly, EN - 0.2, 2.6, 0.42, n=4)
    # ---------------- aisles
    for side in (0, 1):
        y = AS if side == 0 else AN
        F, Ln = L.frame(X0, y, XT0, y) if side == 0 else L.frame(XT0, y, X0, y)
        S = (lambda x: x - X0) if side == 0 else (lambda x: XT0 - x)
        holes = []; gaps = []
        for i in range(6):
            xc = (bays[i] + bays[i + 1]) / 2
            if side == 0 and i in (1, 4):                                       # doors to the aisle corridor
                a, b = sorted((S(xc) - 1.0, S(xc) + 1.0))
                pts = shape(a, b, 0.0, 2.9, "pointed", 12); reveal(B, F, pts, 0.5, "lm_sand")
                B.poly("lm_oak", [F.p(s, -0.5, z) for s, z in pts])
                arch_bar(B, F, offset_outline(pts[2:], 0.2), 0.0, 0.12, 0.35, "lm_sand")
                holes.append(pts); gaps.append((a - 0.4, b + 0.4))
                continue
            for k in (-1, 1):
                c = S(xc) + k * 1.3; a, b = c - 0.55, c + 0.55
                pts = gothic_window(B, F, a, b, 2.3, 4.7, "pointed", lights=1, d=0.3, hood=True)
                holes.append(pts); gaps.append((a - 0.25, b + 0.25))
        wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, AE), (0, AE)], holes)
        base_course(B, F, 0, Ln, gaps=[g for g in gaps if g[1] - g[0] > 2.0])
        course(B, F, 0, Ln, 2.05, 2.32, 0.1, "lm_sand", gaps)
        course(B, F, 0, Ln, AE - 0.35, AE, 0.25, "lm_sand")
        for xb in bays[:-1] + [bays[-1]]:
            nx, ny = (0, -1) if side == 0 else (0, 1)
            buttress(L, xb, y, nx, ny, 0.9, 1.1, 0.0, AE - 0.4, Wb, steps=2)
        # lean-to roof
        yo = y + (-0.35 if side == 0 else 0.35); yi = YS if side == 0 else YN
        q = [(X0, yo, AE - 0.15), (XT0, yo, AE - 0.15), (XT0, yi, AR), (X0, yi, AR)]
        L.poly("lm_slate_poly", q if side == 0 else q[::-1])
    # ---------------- nave roof + cresting + lucarnes
    L_ = L
    gable_roof(L, "lm_slate_poly", X0 + 0.4, XT0, YS, YN, EN, ER, ov=0.45)
    cresting(L, X0 + 0.6, XT0, TC, ER)
    for i in range(6):                                                          # small gabled ventilator lucarnes on the roof
        xc = (bays[i] + bays[i + 1]) / 2
        for side in (-1, 1):
            yf = TC + side * 4.1; zf = EN + (7.6 - 4.1) * (ER - EN) / 7.6
            L.box("lm_sand", xc - 0.6, xc + 0.6, yf - 0.05, yf + 0.05, zf - 0.3, zf + 1.1)
            L.box("lm_iron", xc - 0.4, xc + 0.4, yf - 0.1, yf + 0.1, zf, zf + 0.85)
            yb = TC + side * 2.2
            L.poly("lm_slate_poly", [(xc - 0.75, yf + side * 0.15, zf + 1.1), (xc - 0.75, yb, zf + 1.1 + 0.0), (xc, yb, zf + 1.9), (xc, yf + side * 0.15, zf + 1.9)])
            L.poly("lm_slate_poly", [(xc + 0.75, yf + side * 0.15, zf + 1.1), (xc, yf + side * 0.15, zf + 1.9), (xc, yb, zf + 1.9), (xc + 0.75, yb, zf + 1.1)])
    # ---------------- west front
    F, Ln = L.frame(X0, AN, X0, AS)                    # s = AN - y
    sy = lambda y: AN - y
    gz = lambda s: ER + 0.6 - abs(s - sy(TC)) * (ER - EN) / 7.6
    outer = [(0, 0), (Ln, 0), (Ln, AE), (sy(YS), AR), (sy(YS), EN), (sy(TC), ER + 0.6), (sy(YN), EN), (sy(YN), AR), (0, AE)]
    holes = []
    c = sy(TC)
    holes.append(gothic_window(B, F, c - 3.2, c + 3.2, 8.4, 13.6, "pointed", lights=4, d=0.55))
    dp = shape(c - 1.4, c + 1.4, 0.0, 3.3, "pointed", 14); reveal(B, F, dp, 0.9, "lm_sand")
    B.poly("lm_oak", [F.p(s, -0.9, z) for s, z in dp]); holes.append(dp)
    for k in range(3): arch_bar(B, F, offset_outline(dp[2:], 0.12 + 0.22 * k), 0.0, 0.1 + 0.08 * k, 0.2, "lm_sand")
    B.fbox("lm_tracery", F, c - 0.08, c + 0.08, -0.9, -0.7, 0.0, 3.3)
    for k in (-1, 1):
        s_ = c + k * 3.1; holes.append(gothic_window(B, F, s_ - 0.55, s_ + 0.55, 1.8, 4.6, "pointed", lights=1, d=0.3))
        s_ = c + k * 9.0; holes.append(gothic_window(B, F, s_ - 0.6, s_ + 0.6, 2.3, 4.7, "pointed", lights=1, d=0.3))
    zo = 24.0; ro = 1.15                                                       # oculus in the gable
    op = [(c + ro * math.cos(2 * math.pi * i / 24), zo + ro * math.sin(2 * math.pi * i / 24)) for i in range(24)]
    reveal(B, F, op + [], 0.4, "lm_sand", skip_bottom=False); B.poly("lm_lead", [F.p(s, -0.4, z) for s, z in op]); holes.append(op)
    arch_bar(B, F, op + [op[0]], 0.0, 0.12, 0.3, "lm_sand")
    for k in range(6):
        a_ = 2 * math.pi * k / 6
        B.fbox("lm_tracery", F, c - 0.05, c + 0.05, -0.38, -0.25, zo - 0.05, zo + 0.05)
        arch_bar(B, F, [(c, zo), (c + ro * math.cos(a_), zo + ro * math.sin(a_))], -0.38, -0.25, 0.09, "lm_tracery")
    wall(B, F, Wb, outer, holes)
    gable_coping(B, F, [(sy(YS) - 0.3, EN), (sy(TC), ER + 0.6), (sy(YN) + 0.3, EN)])
    base_course(B, F, 0, Ln, gaps=[(c - 1.6, c + 1.6)])
    course(B, F, 0, Ln, 7.9, 8.2, 0.12, "lm_sand", [(c - 3.6, c + 3.6)])
    L.ngon_prism("lm_sand", X0 - 0.3, TC, 0.5, ER + 0.4, ER + 1.6, 4)            # gable cross base
    L.box("lm_sand", X0 - 0.35, X0 - 0.25, TC - 0.08, TC + 0.08, ER + 1.6, ER + 3.0)
    L.box("lm_sand", X0 - 0.35, X0 - 0.25, TC - 0.5, TC + 0.5, ER + 2.3, ER + 2.48)
    for y in (YS, YN):                                                          # octagonal stair turrets at the gable corners
        L.ngon_prism(Wb, X0 + 0.2, y, 1.15, 0.0, EN + 2.4, 8)
        for zz in (AE - 0.3, EN - 0.4): L.ngon_prism("lm_sand", X0 + 0.2, y, 1.25, zz, zz + 0.3, 8)
        L.ngon_prism("lm_sand", X0 + 0.2, y, 1.3, EN + 2.4, EN + 2.75, 8)
        L.pyramid("lm_slate_poly", X0 + 0.2, y, 1.3, EN + 2.75, EN + 8.5, 8)
        L.ngon_prism("lm_iron", X0 + 0.2, y, 0.03, EN + 8.4, EN + 9.4, 4)
        for k in range(8):                                                     # slit windows
            a_ = math.pi / 8 + 2 * math.pi * k / 8
            if k % 2: continue
            for zz in (9.5, 13.5):
                px, py = X0 + 0.2 + 1.16 * math.cos(a_), y + 1.16 * math.sin(a_)
                L.box("lm_lead", px - 0.12, px + 0.12, py - 0.12, py + 0.12, zz, zz + 1.6)
    for y in (AS, AN):
        buttress(L, X0, y + (0.45 if y == AS else -0.45), -1, 0, 0.9, 1.0, 0.0, AE - 0.3, Wb)

    # ---------------- transept
    for side, y in ((0, TY0), (1, TY1)):                                       # gable fronts with porches
        F, Ln = L.frame(XT0, y, XT1, y) if side == 0 else L.frame(XT1, y, XT0, y)
        c = Ln / 2
        outer = [(0, 0), (Ln, 0), (Ln, TE), (c, TR + 0.6), (0, TE)]
        holes = [gothic_window(B, F, c - 3.0, c + 3.0, 9.8, 15.2, "pointed", lights=4, d=0.55)]
        op = [(c + 1.0 * math.cos(2 * math.pi * i / 24), 23.9 + 1.0 * math.sin(2 * math.pi * i / 24)) for i in range(24)]
        reveal(B, F, op, 0.4, "lm_sand", skip_bottom=False); B.poly("lm_lead", [F.p(s, -0.4, z) for s, z in op]); holes.append(op)
        arch_bar(B, F, op + [op[0]], 0.0, 0.12, 0.28, "lm_sand")
        dps = []
        for k in (-1, 0, 1):                                                   # three doorways inside the porch
            s_ = c + k * 3.0; dp = shape(s_ - 1.05, s_ + 1.05, 0.0, 3.4, "pointed", 12)
            reveal(B, F, dp, 0.35, "lm_sand"); B.poly("lm_oak", [F.p(s, -0.35, z) for s, z in dp]); holes.append(dp)
        for k in (-1, 1):
            s_ = c + k * 5.0; holes.append(gothic_window(B, F, s_ - 0.5, s_ + 0.5, 9.8, 13.8, "lancet", lights=1, d=0.3))
        wall(B, F, Wb, outer, holes)
        gable_coping(B, F, [(-0.3, TE), (c, TR + 0.6), (Ln + 0.3, TE)])
        base_course(B, F, 0, Ln, gaps=[(c + k * 3.0 - 1.15, c + k * 3.0 + 1.15) for k in (-1, 0, 1)])
        course(B, F, 0, Ln, 9.5, 9.82, 0.12, "lm_sand", [(c - 3.4, c + 3.4)] + [(c + k * 5.0 - 0.75, c + k * 5.0 + 0.75) for k in (-1, 1)])
        corbel_cornice(B, F, 0, Ln, TE)
        # porch: three open arches under a parapeted gable
        PD = 2.6; PW0, PW1 = c - 5.2, c + 5.2; PH = 6.8
        Fp = Frame(F.p(PW0, PD, 0)[0], F.p(PW0, PD, 0)[1], F.t[0], F.t[1])
        ph = []
        for k in (-1, 0, 1):
            s_ = c + k * 3.0 - PW0; ap_ = shape(s_ - 1.2, s_ + 1.2, 0.0, 3.6, "pointed", 12); ph.append(ap_)
            reveal(B, Fp, ap_, PD, "lm_sand")
            for j in range(2): arch_bar(B, Fp, offset_outline(ap_[2:], 0.1 + 0.2 * j), 0.0, 0.1 + 0.06 * j, 0.18, "lm_sand")
            for e in (-1, 1):                                                  # polished granite colonnettes
                B.fbox("lm_granite", Fp, ap_[0][0] - 0.14 if e < 0 else ap_[1][0] - 0.02, ap_[0][0] + 0.02 if e < 0 else ap_[1][0] + 0.14, -0.2, 0.1, 0.0, 3.6)
        pw = PW1 - PW0
        wall(B, Fp, "lm_sand", [(0, 0), (pw, 0), (pw, PH), (pw / 2, PH + 3.2), (0, PH)], ph)
        gable_coping(B, Fp, [(-0.2, PH), (pw / 2, PH + 3.2), (pw + 0.2, PH)], th=0.22)
        for k in range(5):                                                     # blind arcade band in the porch gable
            s_ = pw / 2 + (k - 2) * 0.9
            B.fbox("lm_tracery", Fp, s_ - 0.06, s_ + 0.06, 0.0, 0.08, PH + 0.3, PH + 0.3 + 2.4 * (1 - abs(k - 2) / 3.2))
        for s_ in (0.0, pw):                                                   # porch side walls
            q0 = F.p(PW0 + s_, 0, 0); q1 = F.p(PW0 + s_, PD, 0)
            Fs, Ls_ = Frame.between(q0[:2], q1[:2]) if s_ == 0 else Frame.between(q1[:2], q0[:2])
            wall(B, Fs, "lm_sand", [(0, 0), (Ls_, 0), (Ls_, PH), (0, PH)])
            px, py = L.loc(*F.p(PW0 + s_, PD, 0)[:2]); pinnacle(L, px, py, 0.0, PH + 0.8, 0.55, m="lm_sand", n=4)
        # porch roof (ridge perpendicular to the front)
        a0 = F.p(PW0, PD + 0.2, PH); a1 = F.p(PW1, PD + 0.2, PH); rt = F.p(c, PD + 0.2, PH + 2.9)
        b0 = F.p(PW0, 0, PH); b1 = F.p(PW1, 0, PH); rb = F.p(c, 0, PH + 2.9)
        B.poly("lm_slate_poly", [a0, rt, rb, b0]); B.poly("lm_slate_poly", [rt, a1, b1, rb])
        B.fbox("lm_sand", F, PW0 - 0.3, PW1 + 0.3, -0.3, PD, -0.05, 0.25)          # porch floor / step
        for k in range(3): B.fbox("lm_granite", F, PW0 - 0.3, PW1 + 0.3, PD, PD + 0.4 * (3 - k), -0.4 + 0.15 * k, -0.25 + 0.15 * k)
    for side, x in ((0, XT0), (1, XT1)):                                       # transept side walls
        F, Ln = L.frame(x, TY1, x, TY0) if side == 0 else L.frame(x, TY0, x, TY1)
        sy = (lambda y: TY1 - y) if side == 0 else (lambda y: y - TY0)
        holes = []
        segs = [(TY0, AS if side == 0 else TC - 16.2 + 0.3), (AN if side == 0 else TC + 16.2 - 0.3, TY1)]
        for (ya, yb) in segs:
            yc = (ya + yb) / 2; a, b = sorted((sy(yc) - 0.75, sy(yc) + 0.75))
            if yb - ya > 2.5:
                if not (side == 0 and ya == TY0): holes.append(gothic_window(B, F, a, b, 2.4, 5.0, "pointed", lights=1, d=0.3))
                holes.append(gothic_window(B, F, a - 0.2, b + 0.2, 10.2, 14.6, "lancet", lights=1, d=0.3))
        wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, TE), (0, TE)], holes)
        corbel_cornice(B, F, 0, Ln, TE)
        base_course(B, F, 0, Ln)
        for (ya, yb) in segs:
            for yy in (ya, yb):
                pass
    gable_roof(L, "lm_slate_poly", XT0, XT1, TY0, TY1, TE, TR, ov=0.45, along="y")
    for (x, y) in ((XT0, TY0), (XT1, TY0), (XT0, TY1), (XT1, TY1)):          # corner turrets of the transept
        L.ngon_prism(Wb, x, y, 0.95, 0.0, TE + 1.5, 8)
        for zz in (AE - 0.3, 9.5, TE - 0.4): L.ngon_prism("lm_sand", x, y, 1.05, zz, zz + 0.3, 8)
        pinnacle(L, x, y, TE + 1.5, 1.6, 0.95, m="lm_sand", n=8, spire=2.6)

    # ---------------- crossing tower
    tx, ty, hw = 55.0, TC, 5.4
    z_a, z_b, z_c, z_s = 31.8, 35.0, 42.4, 43.1           # arcade stage, belfry, cornice, spire base
    for k in range(4):                                     # four faces
        ang = k * math.pi / 2
        nx, ny = math.cos(ang - math.pi / 2), math.sin(ang - math.pi / 2)       # k=0 -> south face
        txx, tyy = -ny, nx
        p0 = (tx + nx * hw - txx * hw, ty + ny * hw - tyy * hw); p1 = (tx + nx * hw + txx * hw, ty + ny * hw + tyy * hw)
        F, Ln = L.frame(p0[0], p0[1], p1[0], p1[1])
        holes = []
        for j in range(5):                                 # blind arcade: five narrow lancets
            s_ = 1.6 + j * 1.9; pts = shape(s_ - 0.45, s_ + 0.45, z_a + 0.4, z_a + 2.2, "pointed", 8)
            reveal(B, F, pts, 0.25, Wb); B.poly(Wb, [F.p(s, -0.25, z) for s, z in pts]); holes.append(pts)
            arch_bar(B, F, offset_outline(pts[2:], 0.08), 0.0, 0.06, 0.14, "lm_sand")
        for j in (-1, 1):                                  # belfry: two tall louvred lancets
            s_ = Ln / 2 + j * 1.55; a, b = s_ - 0.85, s_ + 0.85
            pts = shape(a, b, z_b + 0.6, z_b + 4.6, "lancet", 12); holes.append(pts)
            reveal(B, F, pts, 0.6, "lm_sand"); B.poly("lm_iron", [F.p(s, -0.6, z) for s, z in pts])
            for q in range(14):
                zq = z_b + 0.8 + q * 0.38
                if zq > z_b + 4.6 + 0.8: break
                B.hexa("lm_oak", [F.p(a, -0.5, zq), F.p(b, -0.5, zq), F.p(b, -0.25, zq + 0.18), F.p(a, -0.25, zq + 0.18),
                                  F.p(a, -0.5, zq + 0.05), F.p(b, -0.5, zq + 0.05), F.p(b, -0.25, zq + 0.23), F.p(a, -0.25, zq + 0.23)])
            for e in range(3): arch_bar(B, F, offset_outline(pts[2:], 0.12 + 0.2 * e), 0.0, 0.09 + 0.06 * e, 0.17, "lm_sand")
            B.fbox("lm_granite", F, a - 0.25, a - 0.05, 0.0, 0.18, z_b + 0.6, z_b + 4.6); B.fbox("lm_granite", F, b + 0.05, b + 0.25, 0.0, 0.18, z_b + 0.6, z_b + 4.6)
        wall(B, F, Wb, [(0, 19.0), (Ln, 19.0), (Ln, z_c), (0, z_c)], holes)
        course(B, F, -0.2, Ln + 0.2, z_a, z_a + 0.3, 0.14, "lm_sand"); course(B, F, -0.2, Ln + 0.2, z_b, z_b + 0.55, 0.16, "lm_sand")
        course(B, F, -0.2, Ln + 0.2, z_b + 0.55 - 0.02, z_b + 0.62, 0.22, "lm_sand")
        corbel_cornice(B, F, -0.2, Ln + 0.2, z_c, step=0.55, d=0.55)
        B.fbox("lm_sand", F, -0.3, Ln + 0.3, -0.1, 0.6, z_c + 0.3, z_s)                 # parapet band
        for j in range(12):                                                            # parapet quatrefoil panels (shallow)
            s_ = 0.6 + j * (Ln - 1.2) / 11
            B.fbox("lm_cap", F, s_ - 0.15, s_ + 0.15, 0.6, 0.65, z_c + 0.4, z_s - 0.1)
    for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):                               # clasping corner buttresses + pinnacles
        cx, cy = tx + a * hw, ty + b * hw
        L.box(Wb, cx - 0.85, cx + 0.85, cy - 0.85, cy + 0.85, 19.0, z_s)
        for zz in (z_a, z_b, z_c - 0.2): L.box("lm_sand", cx - 0.92, cx + 0.92, cy - 0.92, cy + 0.92, zz, zz + 0.3)
        L.ngon_prism("lm_sand", cx, cy, 0.95, z_s, z_s + 3.4, 8)
        for q in range(8):                                                             # gablets round the pinnacle
            aa = math.pi / 8 + 2 * math.pi * q / 8
            L.box("lm_tracery", cx + 0.96 * math.cos(aa) - 0.04, cx + 0.96 * math.cos(aa) + 0.04, cy + 0.96 * math.sin(aa) - 0.04, cy + 0.96 * math.sin(aa) + 0.04, z_s + 0.3, z_s + 2.9)
        L.ngon_prism("lm_sand", cx, cy, 1.08, z_s + 3.4, z_s + 3.7, 8)
        L.pyramid("lm_slate_poly", cx, cy, 1.0, z_s + 3.7, z_s + 9.6, 8)
        L.ngon_prism("lm_iron", cx, cy, 0.03, z_s + 9.5, z_s + 10.6, 4)
        L.ngon_prism("lm_gold", cx, cy, 0.09, z_s + 10.0, z_s + 10.2, 6)
    # spire with gabled clock lucarnes
    SH = hw - 0.25; apx = 61.6
    L.pyramid("lm_slate_poly", tx, ty, SH * math.sqrt(2), z_s, apx, 4, rot=math.pi / 4)
    for k in range(4):
        ang = k * math.pi / 2; nx, ny = math.cos(ang - math.pi / 2), math.sin(ang - math.pi / 2); txx, tyy = -ny, nx
        def P(u, e, z): return (tx + nx * (SH - e) + txx * u, ty + ny * (SH - e) + tyy * u, z)
        lw, l0, l1, lg = 1.9, z_s, z_s + 4.3, z_s + 6.6
        dep = (lg - z_s) / ((apx - z_s) / SH) + 0.6                                    # how far the lucarne ridge runs into the spire
        L.hexa(Wb, [P(-lw, 0, l0), P(lw, 0, l0), P(lw, dep, l0), P(-lw, dep, l0), P(-lw, 0, l1), P(lw, 0, l1), P(lw, dep, l1), P(-lw, dep, l1)])
        L.poly(Wb, [P(-lw, 0, l1), P(lw, 0, l1), P(0, 0, lg)])                             # gable
        L.poly("lm_slate_poly", [P(-lw - 0.25, -0.3, l1 - 0.15), P(0, -0.3, lg + 0.1), P(0, dep, lg + 0.1), P(-lw - 0.25, dep, l1 - 0.15)])
        L.poly("lm_slate_poly", [P(lw + 0.25, -0.3, l1 - 0.15), P(lw + 0.25, dep, l1 - 0.15), P(0, dep, lg + 0.1), P(0, -0.3, lg + 0.1)])
        for (u0, u1) in ((-lw - 0.3, 0.0), (0.0, lw + 0.3)):                            # stone coping on the gable
            pass
        L.hexa("lm_sand", [P(-lw - 0.2, -0.1, l1 - 0.25), P(lw + 0.2, -0.1, l1 - 0.25), P(lw + 0.2, 0.2, l1 - 0.25), P(-lw - 0.2, 0.2, l1 - 0.25),
                           P(-lw - 0.2, -0.1, l1), P(lw + 0.2, -0.1, l1), P(lw + 0.2, 0.2, l1), P(-lw - 0.2, 0.2, l1)])
        cx_, cy_, _ = P(0, -0.02, 0)
        clock(L, cx_, cy_, z_s + 2.3, nx, ny, 1.35)
        L.ngon_prism("lm_iron", *P(0, -0.05, 0)[:2], 0.025, lg, lg + 1.2, 4)
    L.ngon_prism("lm_iron", tx, ty, 0.06, apx - 0.3, apx + 2.4, 6)
    L.ngon_prism("lm_gold", tx, ty, 0.22, apx + 0.6, apx + 0.95, 8)
    for q in range(4):                                                                  # weather-vane arms
        a_ = q * math.pi / 2
        L.box("lm_iron", tx, tx + 0.7 * math.cos(a_) + 0.001, ty - 0.02, ty + 0.02, apx + 1.6, apx + 1.65) if q % 2 == 0 else \
            L.box("lm_iron", tx - 0.02, tx + 0.02, ty, ty + 0.7 * math.sin(a_) + 0.001, apx + 1.6, apx + 1.65)

    # ---------------- Sanders Theatre apse
    AX, Ro, Ri, AE2, DE, DR = 72.0, 16.2, 11.6, 9.5, 19.5, 31.0
    def ring(R, n=5):
        return [(AX + R * math.cos(math.radians(-90 + 180 * i / n)), TC + R * math.sin(math.radians(-90 + 180 * i / n))) for i in range(n + 1)]
    for (R, z1, zlo, kind) in ((Ro, AE2, 0.0, "amb"), (Ri, DE, AE2 + 1.0, "drum")):
        pts = [(XT1, TC - R)] + ring(R) + [(XT1, TC + R)]
        for i in range(len(pts) - 1):
            a, b = pts[i], pts[i + 1]
            F, Ln = L.frame(a[0], a[1], b[0], b[1])
            holes = []
            if kind == "amb":
                if Ln > 3:
                    for k in ((-1, 1) if Ln > 7 else (0,)):
                        s_ = Ln / 2 + k * Ln / 4.5; holes.append(gothic_window(B, F, s_ - 0.6, s_ + 0.6, 2.3, 5.2, "pointed", lights=1, d=0.3))
                wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, z1), (0, z1)], holes)
                base_course(B, F, 0, Ln)
                course(B, F, 0, Ln, z1 - 0.35, z1, 0.25, "lm_sand")
            else:
                s_ = Ln / 2; holes.append(gothic_window(B, F, s_ - 1.6, s_ + 1.6, 12.6, 15.8, "pointed", lights=2, d=0.45))
                wall(B, F, Wb, [(0, zlo), (Ln, zlo), (Ln, z1), (0, z1)], holes)
                course(B, F, 0, Ln, 12.35, 12.6, 0.1, "lm_sand", [(s_ - 1.9, s_ + 1.9)])
                corbel_cornice(B, F, 0, Ln, z1)
        for i, (x, y) in enumerate(ring(R)):
            nx, ny = (x - AX) / R, (y - TC) / R
            if kind == "amb":
                buttress(L, x, y, nx, ny, 0.9, 1.0, 0.0, AE2 - 0.3, Wb)
            else:
                L.box(Wb, x - 0.5, x + 0.5, y - 0.5, y + 0.5, AE2, DE)
                pinnacle(L, x, y, DE - 0.2, 2.3, 0.45, n=4)
    # lean-to over the ambulatory, half-decagon roof over the drum
    oR = [(XT1, TC - Ro - 0.3)] + ring(Ro + 0.3) + [(XT1, TC + Ro + 0.3)]
    iR = [(XT1, TC - Ri)] + ring(Ri) + [(XT1, TC + Ri)]
    for i in range(len(oR) - 1):
        L.poly("lm_slate_poly", [(*oR[i], AE2 - 0.1), (*oR[i + 1], AE2 - 0.1), (*iR[i + 1], AE2 + 2.0), (*iR[i], AE2 + 2.0)])
    eR = [(XT1 - 1.6, TC - Ri - 0.45)] + ring(Ri + 0.45) + [(XT1 - 1.6, TC + Ri + 0.45)]
    zE = DE - 0.35
    for i in range(1, len(eR) - 2):
        L.poly("lm_slate_poly", [(*eR[i], zE), (*eR[i + 1], zE), (AX, TC, DR)])
    L.poly("lm_slate_poly", [(*eR[0], zE), (*eR[1], zE), (AX, TC, DR), (XT1 - 1.6, TC, DR)])
    L.poly("lm_slate_poly", [(*eR[-2], zE), (*eR[-1], zE), (XT1 - 1.6, TC, DR), (AX, TC, DR)])
    cresting(L, XT1 - 1.0, AX, TC, DR)
    for i in range(1, 5):                                                             # hip cresting stubs + finial
        x, y = ring(Ri + 0.45)[i]
        L.ngon_prism("lm_crest", x + (AX - x) * 0.02, y + (TC - y) * 0.02, 0.03, zE, zE + 0.6, 4)
    L.ngon_prism("lm_iron", AX, TC, 0.05, DR, DR + 2.2, 6); L.ngon_prism("lm_gold", AX, TC, 0.16, DR + 1.4, DR + 1.7, 8)

    # ---------------- north service wing (flat roof, plain brick)
    poly = [(3.3, AN), (24.4, AN), (24.4, 45.8), (22.8, 48.6), (16.5, 45.5), (11.1, 42.4), (7.7, 39.8), (4.5, 36.6), (3.3, 36.5)]
    WH = 10.2
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        if i == 0: continue
        F, Ln = L.frame(a[0], a[1], b[0], b[1])
        holes = []
        n = int(Ln // 3.0)
        for k in range(n):
            s_ = (Ln - n * 3.0) / 2 + 3.0 * (k + 0.5)
            for (zb, zs) in ((1.4, 3.4), (5.6, 7.9)):
                pts = shape(s_ - 0.6, s_ + 0.6, zb, zs, "seg", 8); holes.append(pts)
                reveal(B, F, pts, 0.25, "lm_sand"); B.poly("lm_glass", [F.p(s, -0.25, z) for s, z in pts])
                B.fbox("lm_white", F, s_ - 0.6, s_ + 0.6, -0.23, -0.17, (zb + zs) / 2 - 0.04, (zb + zs) / 2 + 0.04)
                B.fbox("lm_sand", F, s_ - 0.75, s_ + 0.75, -0.03, 0.1, zb - 0.15, zb)
                arch_bar(B, F, offset_outline(pts[2:], 0.12), 0.0, 0.06, 0.24, "lm_sand")
        wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, WH), (0, WH)], holes)
        base_course(B, F, 0, Ln)
        B.fbox("lm_sand", F, -0.1, Ln + 0.1, -0.05, 0.25, WH - 0.2, WH + 0.25)
    from sc_site import cap as _cap
    _cap(B, "lm_roof", [L.w(*p)[:2] for p in poly], [], WH - 0.3)
    # flat roof fill between transept side parts and the aisle (keeps the massing closed)
    L.box("lm_roof", XT0 - 5.3, XT0, TY0, AS, AE - 0.4, AE - 0.3)
    for (x0_, x1_, y0_, y1_) in ((XT0 - 5.3, XT0, TY0, AS),):
        F, Ln = L.frame(x0_, y0_, x1_, y0_); wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, AE - 0.3), (0, AE - 0.3)], [gothic_window(B, F, Ln / 2 - 0.6, Ln / 2 + 0.6, 2.3, 4.8, "pointed", lights=1, d=0.3)])
        base_course(B, F, 0, Ln)
        F, Ln = L.frame(x0_, y1_, x0_, y0_); wall(B, F, Wb, [(0, 0), (Ln, 0), (Ln, AE - 0.3), (0, AE - 0.3)])
        B.fbox("lm_sand", *L.frame(x0_, y0_, x1_, y0_)[:1], -0.1, x1_ - x0_ + 0.1, -0.05, 0.25, AE - 0.6, AE - 0.25)


# ====================================================================== GEORGIAN generator (Harvard Yard)
def fit_rect(P):
    """Minimum-area oriented rectangle of a footprint -> (ox, oy, ang_deg, Lx, Ly) with Lx >= Ly, origin at a corner."""
    best = None
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        if math.hypot(dx, dy) < 1.0: continue
        ang = math.atan2(dy, dx); c, s = math.cos(ang), math.sin(ang)
        xs = [c * p[0] + s * p[1] for p in P]; ys = [-s * p[0] + c * p[1] for p in P]
        A = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if best is None or A < best[0]: best = (A, ang, min(xs), max(xs), min(ys), max(ys))
    A, ang, x0, x1, y0, y1 = best
    if (x1 - x0) < (y1 - y0):                                            # make x the long axis
        ang += math.pi / 2; c, s = math.cos(ang), math.sin(ang)
        xs = [c * p[0] + s * p[1] for p in P]; ys = [-s * p[0] + c * p[1] for p in P]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    c, s = math.cos(ang), math.sin(ang)
    return (c * x0 - s * y0, s * x0 + c * y0, math.degrees(ang), x1 - x0, y1 - y0)

def sides4(L, Lx, Ly):
    """CCW wall frames of the local rectangle: S (y=0), E, N, W -> (key, Frame, length)."""
    return [("S",) + L.frame(0, 0, Lx, 0), ("E",) + L.frame(Lx, 0, Lx, Ly), ("N",) + L.frame(Lx, Ly, 0, Ly), ("W",) + L.frame(0, Ly, 0, 0)]

def modillion_cornice(B, F, s0, s1, z, d=0.55, m="lm_white", step=0.42, dentils=True):
    """Georgian eave cornice: bed moulding, dentils, modillions under a projecting corona with cymatium."""
    B.fbox(m, F, s0 - 0.05, s1 + 0.05, -0.02, 0.14, z - 0.42, z - 0.12)           # frieze board / bed
    B.fbox(m, F, s0 - d, s1 + d, -0.02, d, z - 0.04, z + 0.16)                      # corona
    B.fbox(m, F, s0 - d - 0.06, s1 + d + 0.06, -0.02, d + 0.06, z + 0.16, z + 0.27)  # cymatium
    n = int((s1 - s0) / step)
    for i in range(n + 1):
        c = s0 + (s1 - s0) * i / max(n, 1)
        B.fbox("lm_cap", F, c - 0.05, c + 0.05, 0.12, d - 0.04, z - 0.14, z - 0.04)  # modillion
    if dentils:
        nd = int((s1 - s0) / 0.14)
        for i in range(0, nd, 1):
            c = s0 + (s1 - s0) * (i + 0.5) / nd
            B.fbox("lm_cap", F, c - 0.035, c + 0.035, 0.12, 0.2, z - 0.32, z - 0.2)

def roof_hip(L, m, Lx, Ly, ze, rise, ov=0.45, kind="hip", flat=None):
    """Hip / gable roof over the local rectangle, with real eave overhang; uvs in metres along / up the slope."""
    hw = Ly / 2 + ov; zl = ze - ov * rise / (Ly / 2); yc = Ly / 2; sl = math.hypot(hw, rise)
    x0, x1 = -ov, Lx + ov
    if kind == "hip":
        r0, r1 = x0 + hw, x1 - hw
    else:
        r0, r1 = x0, x1
    zr = ze + rise
    if flat:                                                             # truncated (deck) roof: flat top at zr
        k = flat; yi0, yi1 = yc - k, yc + k; zr = zl + (hw - k) / hw * (zr - zl)
        r0, r1 = (x0 + hw - k, x1 - hw + k) if kind == "hip" else (x0, x1)
        L.poly(m, [(x0, -ov, zl), (x1, -ov, zl), (r1, yi0, zr), (r0, yi0, zr)], [(x0, 0), (x1, 0), (r1, sl), (r0, sl)])
        L.poly(m, [(x1, Ly + ov, zl), (x0, Ly + ov, zl), (r0, yi1, zr), (r1, yi1, zr)], [(-x1, 0), (-x0, 0), (-r0, sl), (-r1, sl)])
        L.poly("lm_roof", [(r0, yi0, zr), (r1, yi0, zr), (r1, yi1, zr), (r0, yi1, zr)])
        if kind == "hip":
            L.poly(m, [(x1, -ov, zl), (x1, Ly + ov, zl), (r1, yi1, zr), (r1, yi0, zr)])
            L.poly(m, [(x0, Ly + ov, zl), (x0, -ov, zl), (r0, yi0, zr), (r0, yi1, zr)])
        return zr
    L.poly(m, [(x0, -ov, zl), (x1, -ov, zl), (r1, yc, zr), (r0, yc, zr)], [(x0, 0), (x1, 0), (r1, sl), (r0, sl)])
    L.poly(m, [(x1, Ly + ov, zl), (x0, Ly + ov, zl), (r0, yc, zr), (r1, yc, zr)], [(-x1, 0), (-x0, 0), (-r0, sl), (-r1, sl)])
    if kind == "hip":
        L.poly(m, [(x1, -ov, zl), (x1, Ly + ov, zl), (r1, yc, zr)], [(0, 0), (Ly + 2 * ov, 0), (Ly / 2 + ov, sl)])
        L.poly(m, [(x0, Ly + ov, zl), (x0, -ov, zl), (r0, yc, zr)], [(0, 0), (Ly + 2 * ov, 0), (Ly / 2 + ov, sl)])
    L.poly(m, [(x0, -ov, zl - 0.03), (x1, -ov, zl - 0.03), (x1, 0, ze - 0.03), (x0, 0, ze - 0.03)])
    L.poly(m, [(x1, Ly + ov, zl - 0.03), (x0, Ly + ov, zl - 0.03), (x0, Ly, ze - 0.03), (x1, Ly, ze - 0.03)])
    return zr

def roof_gambrel(L, m, Lx, Ly, ze, h1, h2, inset1, ov=0.35, deck=0.0):
    """Gambrel: steep lower slope rising h1 over inset1, then shallow upper slope rising h2 to the ridge (or a flat deck)."""
    yc = Ly / 2; zl = ze - 0.15; z1 = ze + h1; z2 = z1 + h2
    ya0, ya1 = inset1, Ly - inset1
    yb0, yb1 = (yc - deck, yc + deck) if deck else (yc, yc)
    s1 = math.hypot(inset1 + ov, h1)
    for (y0_, y1_, za, zb_, u0) in ((-ov, ya0, zl, z1, 0.0), (ya0, yb0, z1, z2, s1)):
        L.poly(m, [(0, y0_, za), (Lx, y0_, za), (Lx, y1_, zb_), (0, y1_, zb_)])
        L.poly(m, [(Lx, Ly - y0_, za), (0, Ly - y0_, za), (0, Ly - y1_, zb_), (Lx, Ly - y1_, zb_)])
    if deck: L.poly("lm_roof", [(0, yb0, z2), (Lx, yb0, z2), (Lx, yb1, z2), (0, yb1, z2)])
    return [(-ov, zl), (ya0, z1), (yb0, z2), (yb1, z2), (Ly - ya0, z1), (Ly + ov, zl)], z2

def chimney_stack(L, x, y, zb, zt, w=1.6, d=0.75, m="lm_brick", pots=2):
    L.box(m, x - w / 2, x + w / 2, y - d / 2, y + d / 2, zb, zt)
    L.box(m, x - w / 2 - 0.08, x + w / 2 + 0.08, y - d / 2 - 0.08, y + d / 2 + 0.08, zt - 0.55, zt - 0.4)
    L.box("lm_lime", x - w / 2 - 0.1, x + w / 2 + 0.1, y - d / 2 - 0.1, y + d / 2 + 0.1, zt, zt + 0.14)
    for k in range(pots):
        px = x + (k - (pots - 1) / 2) * (w / max(pots, 1))
        L.ngon_prism("c_terracotta", px, y, 0.13, zt + 0.14, zt + 0.55, 8, r_top=0.11)

def dormer(L, x, side, Ly, ze, pitch_t, w=1.5, h=1.9, m="lm_white", roofm="lm_slate", e=0.9):
    """Gabled dormer with a 6-over-6 sash on a roof slope.  side: -1 = slope over the y=0 wall, +1 = over y=Ly."""
    yw = 0.0 if side < 0 else Ly; iy = -side                               # iy: inward direction in y
    yf = yw + iy * e; zf = ze + e * pitch_t; zt = zf + h; zr = zt + w / 2 * 0.8
    yb = yw + iy * ((zr - ze) / pitch_t + 0.1)
    F, Ln = L.frame(x - w / 2, yf, x + w / 2, yf) if side < 0 else L.frame(x + w / 2, yf, x - w / 2, yf)
    pts = sash_window(L.B, F, 0.24, Ln - 0.24, zf + 0.12, zt - 0.14, d=0.12, cols=2, rows=3, frame="lm_white", sill=None)
    wall(L.B, F, m, [(0, zf - 0.3), (Ln, zf - 0.3), (Ln, zt), (0, zt)], [pts])
    for xx in (x - w / 2, x + w / 2):                                     # cheeks
        L.poly(m, [(xx, yf, zf - 0.3), (xx, yf, zt), (xx, yf + iy * (zt - zf + 0.3) / pitch_t, zt)])
    L.box(m, x - w / 2 - 0.15, x + w / 2 + 0.15, yf - 0.12, yf + 0.12, zt - 0.06, zt + 0.08)
    L.poly(m, [(x - w / 2 - 0.12, yf - iy * 0.1, zt + 0.08), (x + w / 2 + 0.12, yf - iy * 0.1, zt + 0.08), (x, yf - iy * 0.1, zr)])
    for k in (-1, 1):
        L.poly(roofm, [(x + k * (w / 2 + 0.22), yf - iy * 0.18, zt), (x, yf - iy * 0.18, zr + 0.1), (x, yb, zr + 0.1), (x + k * (w / 2 + 0.22), yb, zt)])

def cupola(L, x, y, z0, w, h, m="lm_white", dome="lm_copper", octag=True, clock_=False, rot=0.0):
    """Georgian roof cupola: square base, octagonal arcaded belfry with pilasters, entablature, ogee dome, vane."""
    hb = w * 0.55
    L.box(m, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z0 + hb)
    L.box(m, x - w / 2 - 0.12, x + w / 2 + 0.12, y - w / 2 - 0.12, y + w / 2 + 0.12, z0 + hb, z0 + hb + 0.18)
    if clock_:
        for k in range(4):
            a_ = rot + k * math.pi / 2; nx, ny = math.cos(a_), math.sin(a_)
            clock(L, x + nx * (w / 2 + 0.01), y + ny * (w / 2 + 0.01), z0 + hb * 0.5, nx, ny, hb * 0.33)
    zb = z0 + hb + 0.18; R = w * 0.42; hz = h * 0.42
    n = 8
    for i in range(n):                                                    # arcaded belfry: piers + arches
        a0 = rot + math.pi / n + 2 * math.pi * i / n; a1 = a0 + 2 * math.pi / n
        p0 = (x + R * math.cos(a0), y + R * math.sin(a0)); p1 = (x + R * math.cos(a1), y + R * math.sin(a1))
        F, Ln = L.frame(p0[0], p0[1], p1[0], p1[1])
        op = shape(0.18, Ln - 0.18, zb + 0.15, zb + hz - Ln * 0.45, "round", 8)
        wall(L.B, F, m, [(0, zb), (Ln, zb), (Ln, zb + hz), (0, zb + hz)], [op])
        reveal(L.B, F, op, 0.1, m)
        L.B.poly("louver" if False else "lm_iron", [F.p(s, -0.12, z) for s, z in op])
        L.B.fbox(m, F, -0.04, 0.12, 0.0, 0.06, zb, zb + hz)
        L.B.fbox("lm_baluster", F, 0.15, Ln - 0.15, -0.06, 0.0, zb + 0.15, zb + 0.75)
    zt = zb + hz
    L.ngon_prism(m, x, y, R + 0.12, zt, zt + 0.35, n, rot=rot + math.pi / n)
    L.ngon_prism(m, x, y, R + 0.22, zt + 0.35, zt + 0.5, n, rot=rot + math.pi / n)
    # ogee dome: rings of an S-curve profile
    prof = [(R + 0.05, 0.0), (R * 0.98, 0.18), (R * 0.88, 0.38), (R * 0.68, 0.58), (R * 0.45, 0.72), (R * 0.28, 0.86), (R * 0.2, 1.0), (R * 0.12, 1.15)]
    dz = zt + 0.5; H = h * 0.35
    for j in range(len(prof) - 1):
        r0, t0 = prof[j]; r1, t1 = prof[j + 1]
        for i in range(n):
            a0 = rot + math.pi / n + 2 * math.pi * i / n; a1 = a0 + 2 * math.pi / n
            L.poly(dome, [(x + r0 * math.cos(a0), y + r0 * math.sin(a0), dz + t0 * H), (x + r0 * math.cos(a1), y + r0 * math.sin(a1), dz + t0 * H),
                          (x + r1 * math.cos(a1), y + r1 * math.sin(a1), dz + t1 * H), (x + r1 * math.cos(a0), y + r1 * math.sin(a0), dz + t1 * H)])
    top = dz + 1.15 * H
    L.ngon_prism("lm_gold", x, y, 0.12, top, top + 0.35, 8, r_top=0.06)
    L.ngon_prism("lm_iron", x, y, 0.025, top + 0.35, top + 1.8, 4)
    L.ngon_prism("lm_gold", x, y, 0.1, top + 0.7, top + 0.9, 8)
    L.box("lm_gold", x - 0.5, x + 0.6, y - 0.015, y + 0.015, top + 1.25, top + 1.55)        # vane
    L.box("lm_iron", x - 0.35, x + 0.35, y - 0.01, y + 0.01, top + 1.0, top + 1.03); L.box("lm_iron", x - 0.01, x + 0.01, y - 0.35, y + 0.35, top + 1.0, top + 1.03)
    return top + 1.8

def georgian(B, P, He, Ht, sp):
    """Parametric Georgian / Federal brick block fitted to a footprint.  sp keys:
    wall, trim (belt/sill stone), floors [(zb, zt) window rows], bays (long, short), margin, roof ('hip','gable','gambrel','deck'),
    pitch, doors [(side, bay)], pediment (side, bay0, bay1), chimneys [(fx, fy)], cupola (w, h, dome), dormers n per long side,
    quoins, arch_top (round-headed top row), lintel."""
    ox, oy, ang, Lx, Ly = sp.get("rect") or fit_rect(P)
    L = LF(B, ox, oy, ang)
    Wm = sp.get("wall", "lm_brick"); T = sp.get("trim", "lm_lime"); rows = sp["floors"]
    nl, ns = sp.get("bays", (int(Lx // 3.1), int(Ly // 3.1)))
    ww = sp.get("win_w", 1.05); mg = sp.get("margin", 1.3)
    doors = sp.get("doors", [("S", nl // 2), ("N", nl // 2)])
    ped = sp.get("pediment")
    eave = He
    for key, F, Ln in sides4(L, Lx, Ly):
        n = nl if key in ("S", "N") else ns
        if n < 1:
            wall(B, F, Wm, [(0, 0), (Ln, 0), (Ln, eave), (0, eave)]); continue
        pos = [mg + (Ln - 2 * mg) * (i + 0.5) / n for i in range(n)]
        holes = []
        for ri, (zb, zt) in enumerate(rows):
            for bi, c in enumerate(pos):
                if ri == 0 and (key, bi) in doors:
                    dw = sp.get("door_w", 1.5); dpts = shape(c - dw / 2, c + dw / 2, rows[0][0] - 0.75, zt + 0.1, sp.get("door_kind", "rect"), 12)
                    door(B, F, c - dw / 2, c + dw / 2, rows[0][0] - 0.75, zt + 0.1, sp.get("door_kind", "rect"), d=0.35, m=sp.get("door_m", "lm_door"),
                         surround=sp.get("door_trim", "lm_white"), pediment=sp.get("door_ped", True))
                    holes.append(dpts)
                    for k in range(4):                                   # granite steps
                        B.fbox("lm_granite", F, c - dw / 2 - 0.5 - 0.0, c + dw / 2 + 0.5, 0.0, 0.32 * (4 - k), (rows[0][0] - 0.75) * k / 4, (rows[0][0] - 0.75) * (k + 1) / 4)
                    continue
                if (key, bi, ri) in sp.get("blind", ()): continue
                kind = "round" if (sp.get("arch_rows") and ri in sp["arch_rows"]) else "rect"
                zt_ = zt - (ww / 2 if kind == "round" else 0)
                cols, rws = sp.get("panes", (3, 4)) if ri < len(rows) - 1 or not sp.get("top_panes") else sp["top_panes"]
                holes.append(sash_window(B, F, c - ww / 2, c + ww / 2, zb, zt_, d=0.26, cols=cols, rows=rws, kind=kind, sill=T,
                                         lintel=sp.get("lintel", (T, 0.32)) if kind == "rect" else None, keystone=sp.get("keystone", False),
                                         shutters=sp.get("shutters")))
        wall(B, F, Wm, [(0, 0), (Ln, 0), (Ln, eave), (0, eave)], holes)
        dg = [(c - 1.3, c + 1.3) for bi, c in enumerate(pos) if (key, bi) in doors]
        course(B, F, -0.05, Ln + 0.05, 0.0, rows[0][0] - 0.25, 0.07, sp.get("base", "lm_granite"), dg)     # foundation / water table
        if sp.get("belts", True):
            for ri in range(1, len(rows)):
                zz = (rows[ri - 1][1] + rows[ri][0]) / 2 + sp.get("belt_dz", 0.25)
                course(B, F, -0.04, Ln + 0.04, zz - 0.1, zz + 0.12, 0.06 if sp.get("belt_brick") is None else 0.04, sp.get("belt_brick") or T)
        if sp.get("quoins"):
            for s_ in (0.0, Ln):
                z = 0.6
                while z < eave - 0.4:
                    wq = 0.7 if int(z / 0.35) % 2 else 0.45
                    B.fbox(T, F, s_ - (0.02 if s_ == 0 else wq), s_ + (wq if s_ == 0 else 0.02), -0.02, 0.05, z, z + 0.33); z += 0.36
        if sp.get("roof", "hip") not in ("gable", "gambrel") or key in ("S", "N"):
            modillion_cornice(B, F, 0, Ln, eave, d=sp.get("cornice_d", 0.5), m=sp.get("cornice_m", "lm_white"))
        if ped and ped[0] == key:                                       # pedimented centre pavilion
            a = pos[ped[1]] - ww / 2 - 0.7; b = pos[ped[2]] + ww / 2 + 0.7
            B.fbox(Wm, F, a, b, 0.0, 0.18, rows[0][0] - 0.25, eave)
            for s_ in (a, b): B.fbox(T if sp.get("pilasters") else Wm, F, s_ - 0.3, s_ + 0.3, 0.0, 0.26, rows[0][0] - 0.25, eave - 0.4)
            ph = (b - a + 1.0) / 2 * math.tan(math.radians(22))
            pz = eave + 0.3
            B.hexa(sp.get("cornice_m", "lm_white"), [F.p(a - 0.5, 0.0, pz), F.p(b + 0.5, 0.0, pz), F.p(b + 0.5, 0.7, pz), F.p(a - 0.5, 0.7, pz),
                         F.p((a + b) / 2, 0.0, pz + ph), F.p((a + b) / 2, 0.0, pz + ph), F.p((a + b) / 2, 0.7, pz + ph), F.p((a + b) / 2, 0.7, pz + ph)])
            arch_bar(B, F, [(a - 0.6, pz), ((a + b) / 2, pz + ph + 0.12), (b + 0.6, pz)], 0.0, 0.75, 0.22, sp.get("cornice_m", "lm_white"))
            if sp.get("ped_oculus"):
                cz = pz + ph * 0.4; rr = ph * 0.28
                L.B.poly("lm_glass", [F.p((a + b) / 2 + rr * math.cos(2 * math.pi * i / 16), 0.73, cz + rr * math.sin(2 * math.pi * i / 16)) for i in range(16)])
            if sp.get("ped_clock"):
                cxp, cyp, _ = F.p((a + b) / 2, 0.74, 0); lx, ly = L.loc(cxp, cyp)
                nx, ny = F.n[0], F.n[1]
                lnx, lny = L.c * nx + L.s * ny, -L.s * nx + L.c * ny
                clock(L, lx, ly, pz + ph * 0.42, lnx, lny, ph * 0.3)
    # ---- roof
    kind = sp.get("roof", "hip"); pitch = math.radians(sp.get("pitch", 34)); tn = math.tan(pitch)
    rise = sp.get("rise", min(Ly / 2 * tn, max(2.0, Ht - He)))
    rm = sp.get("roof_m", "lm_slate")
    if kind in ("hip", "gable", "deck"):
        zr = roof_hip(L, rm, Lx, Ly, eave + 0.25, rise, ov=0.55, kind="gable" if kind == "gable" else "hip", flat=sp.get("deck"))
        if kind == "gable":
            for (x, sg) in ((0.0, -1), (Lx, 1)):
                F, Ln = L.frame(x, Ly if sg < 0 else 0, x, 0 if sg < 0 else Ly)
                wall(B, F, Wm, [(0, eave), (Ln, eave), (Ln / 2, eave + 0.25 + rise + 0.25)], [])
                arch_bar(B, F, [(-0.55, eave + 0.15), (Ln / 2, eave + rise + 0.55), (Ln + 0.55, eave + 0.15)], 0.0, 0.3, 0.3, sp.get("cornice_m", "lm_white"))
                B.fbox(sp.get("cornice_m", "lm_white"), F, -0.55, Ln + 0.55, 0.0, 0.5, eave - 0.1, eave + 0.2)
    elif kind == "gambrel":
        prof, zr = roof_gambrel(L, rm, Lx, Ly, eave, sp.get("g_h1", 3.2), sp.get("g_h2", 1.2), sp.get("g_in", 1.8), deck=sp.get("deck", 0.0))
        for (x, sg) in ((0.0, -1), (Lx, 1)):                            # gambrel end walls, carried up as parapets
            F, Ln = L.frame(x, Ly if sg < 0 else 0, x, 0 if sg < 0 else Ly)
            pts = [(0.0, eave)] + [((Ly - y) if sg < 0 else y, z) for (y, z) in prof[1:-1]][::(-1 if sg < 0 else 1)] + [(Ln, eave)]
            pts = sorted(pts[1:-1], key=lambda q: q[0])
            outer = [(0, eave), (Ln, eave)] + [(q[0], q[1] + 0.35) for q in pts[::-1]]
            wall(B, F, Wm, outer, [])
            arch_bar(B, F, [(0.0, eave + 0.1)] + [(q[0], q[1] + 0.45) for q in pts] + [(Ln, eave + 0.1)], -0.05, 0.4, 0.2, T)
    # ---- dormers, chimneys, cupola
    nd = sp.get("dormers", 0)
    if nd and kind in ("hip", "gable", "deck"):
        for side in (-1, 1):
            for i in range(nd):
                x = Lx * (i + 0.5) / nd if kind == "gable" else (Ly / 2 + 0.6) + (Lx - Ly - 1.2) * (i + 0.5) / nd
                dormer(L, x, side, Ly, eave + 0.25, rise / (Ly / 2), w=sp.get("dormer_w", 1.4), h=1.8, roofm=rm)
    for (fx, fy) in sp.get("chimneys", ()):
        x, y = fx * Lx, fy * Ly
        if kind == "gambrel": zt = zr + 1.6
        else: zt = eave + 0.25 + rise * (1 - abs(y - Ly / 2) / (Ly / 2)) + 1.5
        chimney_stack(L, x, y, eave - 1.0, zt, w=sp.get("chim_w", 1.7), m=Wm, pots=sp.get("pots", 3))
    if sp.get("cupola"):
        cw, ch, dm = sp["cupola"][:3]
        cx_ = sp["cupola"][3] * Lx if len(sp["cupola"]) > 3 else Lx / 2
        zbase = eave + 0.25 + rise - 0.6 if kind != "gambrel" else zr - 0.2
        cupola(L, cx_, Ly / 2, zbase, cw, ch, dome=dm, clock_=sp.get("cupola_clock", False))
    if sp.get("balustrade"):
        zb_ = eave + 0.27
        for key, F, Ln in sides4(L, Lx, Ly):
            balustrade(B, F, 0.0, Ln, zb_, 0.9, d=-0.3)
    return L, Lx, Ly

def balustrade(B, F, s0, s1, z, h=0.95, d=0.0, m="lm_white", step=0.3, post=3.0):
    """Rail, plinth, turned balusters (octagonal prisms with a swelling) and posts every `post` m."""
    B.fbox(m, F, s0, s1, d - 0.22, d + 0.08, z, z + 0.16)
    B.fbox(m, F, s0 - 0.05, s1 + 0.05, d - 0.26, d + 0.12, z + h - 0.14, z + h)
    n = int((s1 - s0) / step)
    for i in range(n):
        c = s0 + (s1 - s0) * (i + 0.5) / n
        if (i % int(post / step)) == 0:
            B.fbox(m, F, c - 0.16, c + 0.16, d - 0.24, d + 0.1, z, z + h + 0.06); continue
        x, y, _ = F.p(c, d - 0.07, 0)
        for (za, zb_, r0, r1) in ((z + 0.16, z + 0.33, 0.06, 0.09), (z + 0.33, z + 0.55, 0.09, 0.05), (z + 0.55, z + h - 0.14, 0.05, 0.045)):
            seg = 6
            ring0 = [(x + r0 * math.cos(2 * math.pi * k / seg), y + r0 * math.sin(2 * math.pi * k / seg), za) for k in range(seg)]
            ring1 = [(x + r1 * math.cos(2 * math.pi * k / seg), y + r1 * math.sin(2 * math.pi * k / seg), zb_) for k in range(seg)]
            for k in range(seg):
                B.poly("lm_baluster", [ring0[k], ring0[(k + 1) % seg], ring1[(k + 1) % seg], ring1[k]])

def rows_for(He, n, base=0.9, top=0.75, win=0.6, top_short=0.85):
    """Window rows (bottom, top) for n storeys between a raised ground floor at `base` and the eave."""
    h = (He - base - top + 0.35) / n; out = []
    for k in range(n):
        z0 = base + k * h; wh = h * win * (top_short if k == n - 1 and n > 2 else 1.0)
        zb = z0 + 0.75 if k else z0 + 0.65
        out.append((zb, zb + wh))
    return out

def G(**kw):
    def f(B, r, P, He, Ht): georgian(B, r["p"], He, Ht, kw)
    return f

YARD = {
    # Harvard Hall (1766): pedimented pavilion, white cupola
    "318-14": G(wall="lm_brick", trim="lm_brown", floors=rows_for(11.7, 3, base=0.9, win=0.62), bays=(9, 5), roof="gable", pitch=33,
                doors=[("S", 4), ("N", 4)], pediment=("N", 3, 5), ped_oculus=True, chimneys=[(0.04, 0.35), (0.04, 0.65), (0.96, 0.35), (0.96, 0.65)],
                cupola=(2.9, 6.0, "lm_copper"), lintel=("lm_brown", 0.3)),
}
YARD["318-16"] = G(wall="lm_ugranite", trim="lm_ugranite", floors=rows_for(12.6, 3, base=1.2, win=0.6), bays=(13, 5), roof="hip", pitch=22,
                  doors=[("S", 6), ("N", 6)], pediment=("S", 5, 7), pilasters=True, chimneys=[(0.25, 0.5), (0.75, 0.5)],
                  lintel=("lm_ugranite", 0.32), base="lm_ugranite", cornice_m="lm_white", door_trim="lm_ugranite")
# scope: other agents own the remaining Yard buildings (bldg/b_<id>.py); keep only the landmarks assigned here
YARD = {k: v for k, v in YARD.items() if k in ("318-14", "318-16")}

# ====================================================================== registry
HANDLERS = {
    "266-20": memorial_hall,
}
HANDLERS.update(YARD)

def handles(bid):
    return bid in HANDLERS

def build(B, bid, r, P, He, Ht):
    HANDLERS[bid](B, r, P, He, Ht)
