"""Street-level detail for the Science Center neighbourhood (plugged into sc_site.build via STREET.build(B, SITE)).
Everything on and along the carriageways, derived from the surveyed road polygon (gis/streets.py -> gis/streets.json
centreline graph + gis/roadmask.npz raster):
  road markings   double-yellow centre lines, white lane / parking lines, green bike lanes with bike symbols, stop bars,
                  continental crosswalks, turn arrows and BUS / ONLY legends - worn thermoplastic decals 6 mm above the asphalt
  asphalt         utility-cut patches with sealed seams, crack-sealant squiggles, oil-drip lane stains, manhole lids,
                  curb-side catch basins
  traffic control mast-arm and post-mounted signals (3-section heads, visors, yellow-bordered backplates), pedestrian
                  signals + push buttons, stop signs, green street-name blades, parking / regulation signs
  sidewalk        pay stations, inverted-U bike racks, a Bluebikes station, MBTA bus shelters, bollards, newspaper boxes,
                  cast-iron tree grates, yellow tactile pads at the curb ramps
  Harvard Square  the 1928 kiosk (Out of Town News) and the MBTA headhouse
All in the building-local frame (+X building east, +Y building north, metres).  Material keys are prefixed st_;
MICRO lists the tiny-detail keys a web export can drop."""
import bpy, bmesh, math, random, json, os
import numpy as np
from mathutils import Vector, geometry as mgeo
import sc_lib
from sc_lib import Frame, NB, mat_pbr, mat_paint, mat_flat

HERE = os.path.dirname(os.path.abspath(__file__))
import sys as _sys; _sys.path.insert(0, os.path.join(HERE, "gis")); import region

MICRO = ["st_lens_r", "st_lens_y", "st_lens_g", "st_lens_off", "st_ped", "st_sigborder", "st_seal", "st_oil", "st_tactile",
         "st_iron", "st_grate", "st_signtext", "st_screen", "st_rack", "st_newsbox", "st_bikeblue", "st_tire", "st_button"]

Z_PAINT = 0.006
# ====================================================================================== materials
def _nt(name):
    return sc_lib._nt(name)

def mat_roadpaint(name, color, wear=0.35, rough=0.5):
    """Thermoplastic road paint: slightly raised, glass-bead sheen, worn through in the wheel paths (shows the asphalt)."""
    m, nt, out = _nt(name); nb = NB(nt)
    ob = nb.obj()
    big = nb.noise(ob, 0.6, 4, 0.6); fine = nb.noise(ob, 9.0, 5, 0.7); grit = nb.noise(ob, 60.0, 3)
    w = nb.math("ADD", nb.math("MULTIPLY", big, 0.55), nb.math("MULTIPLY", fine, 0.45))
    keep = nb.math("SMOOTHSTEP", 0.5 + wear * 0.25 - 0.06, 0.5 + wear * 0.25 + 0.02, w)      # 1 = paint worn away
    dirt = nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.35, 0.75, nb.noise(ob, 1.7, 5)), 0.45)
    col = nb.mixc(dirt, color, tuple(c * 0.55 for c in color))
    col = nb.mixc(nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.55, 0.8, grit), 0.6), col, (0.05, 0.05, 0.05))
    bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.002; nb.link(grit, bp.inputs["Height"]); nb.link(bp.outputs[0], bs.inputs["Normal"])
    tr = nb.n("ShaderNodeBsdfTransparent")
    mx = nb.n("ShaderNodeMixShader"); nb.link(keep, mx.inputs[0]); nb.link(bs.outputs[0], mx.inputs[1]); nb.link(tr.outputs[0], mx.inputs[2])
    nb.link(mx.outputs[0], out.inputs[0])
    return m

def mat_soft(name, color, alpha=0.6, rough=0.6):
    """Soft-edged stain decal: UV v runs 0..1 across the strip; opacity peaks in the middle and breaks up with noise."""
    m, nt, out = _nt(name); nb = NB(nt)
    uvv, u, v = nb.uv(); ob = nb.obj()
    edge = nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", nb.math("ABSOLUTE", nb.math("SUBTRACT", v, 0.5)), 2.0))
    a = nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.0, 0.8, edge), nb.math("SMOOTHSTEP", 0.3, 0.7, nb.noise(ob, 0.9, 5, 0.6)))
    a = nb.math("MULTIPLY", a, alpha)
    bs = nb.n("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (*color, 1); bs.inputs["Roughness"].default_value = rough
    tr = nb.n("ShaderNodeBsdfTransparent")
    mx = nb.n("ShaderNodeMixShader"); nb.link(a, mx.inputs[0]); nb.link(tr.outputs[0], mx.inputs[1]); nb.link(bs.outputs[0], mx.inputs[2])
    nb.link(mx.outputs[0], out.inputs[0])
    return m

def mat_iron(name, kind="lid"):
    """Cast iron in local UV metres centred on the casting: 'lid' = round manhole cover (rings + waffle), 'grate' = slotted grate."""
    m, nt, out = _nt(name); nb = NB(nt)
    uvv, u, v = nb.uv(); ob = nb.obj()
    if kind == "lid":
        r = nb.math("SQRT", nb.math("ADD", nb.math("MULTIPLY", u, u), nb.math("MULTIPLY", v, v)))
        ring = nb.math("MAXIMUM", nb.joints(r, 0.11, 0.014), nb.math("GREATER_THAN", r, 0.31))
        waf = nb.math("MAXIMUM", nb.joints(nb.math("ADD", u, v), 0.045, 0.012), nb.joints(nb.math("SUBTRACT", u, v), 0.045, 0.012))
        h = nb.math("ADD", nb.math("MULTIPLY", ring, 1.0), nb.math("MULTIPLY", waf, nb.math("LESS_THAN", r, 0.29)))
        dark = nb.math("MULTIPLY", nb.math("GREATER_THAN", r, 0.315), nb.math("LESS_THAN", r, 0.33))
    else:
        h = nb.math("SUBTRACT", 1.0, nb.joints(u, 0.06, 0.028))                   # bars along v, slots between
        frame = nb.math("MAXIMUM", nb.math("GREATER_THAN", nb.math("ABSOLUTE", v), 0.36), nb.math("GREATER_THAN", nb.math("ABSOLUTE", u), 0.26))
        h = nb.math("MAXIMUM", h, frame); dark = nb.math("SUBTRACT", 1.0, h)
    rust = nb.math("SMOOTHSTEP", 0.45, 0.75, nb.noise(ob, 6.0, 5, 0.65))
    col = nb.mixc(rust, (0.035, 0.033, 0.03), (0.09, 0.05, 0.03))
    col = nb.mixc(nb.math("MULTIPLY", h, 0.5), col, (0.11, 0.105, 0.10))          # polished high spots
    col = nb.mixc(dark, col, (0.004, 0.004, 0.004))
    bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(col, bs.inputs["Base Color"])
    nb.link(nb.math("SUBTRACT", 0.75, nb.math("MULTIPLY", h, 0.35)), bs.inputs["Roughness"]); bs.inputs["Metallic"].default_value = 0.5
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.01; nb.link(h, bp.inputs["Height"]); nb.link(bp.outputs[0], bs.inputs["Normal"])
    nb.link(bs.outputs[0], out.inputs[0])
    return m

def mat_tactile(name):
    """Detectable-warning pad: safety-yellow polymer with truncated domes on a 6 cm grid (UV metres)."""
    m, nt, out = _nt(name); nb = NB(nt)
    uvv, u, v = nb.uv(); ob = nb.obj()
    fu = nb.math("SUBTRACT", nb.math("FRACT", nb.math("DIVIDE", u, 0.06)), 0.5); fv = nb.math("SUBTRACT", nb.math("FRACT", nb.math("DIVIDE", v, 0.06)), 0.5)
    r = nb.math("SQRT", nb.math("ADD", nb.math("MULTIPLY", fu, fu), nb.math("MULTIPLY", fv, fv)))
    dome = nb.math("SUBTRACT", 1.0, nb.math("SMOOTHSTEP", 0.25, 0.38, r))
    dirt = nb.math("SMOOTHSTEP", 0.4, 0.8, nb.noise(ob, 3.0, 4))
    col = nb.mixc(nb.math("MULTIPLY", dirt, 0.6), (0.62, 0.42, 0.04), (0.25, 0.19, 0.06))
    bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.55
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.004; nb.link(dome, bp.inputs["Height"]); nb.link(bp.outputs[0], bs.inputs["Normal"])
    nb.link(bs.outputs[0], out.inputs[0])
    return m

def mat_emit(name, color, strength):
    m, nt, out = _nt(name); nb = NB(nt)
    bs = nb.n("ShaderNodeBsdfPrincipled"); bs.inputs["Base Color"].default_value = (*color, 1); bs.inputs["Roughness"].default_value = 0.15
    bs.inputs["Emission Color"].default_value = (*color, 1); bs.inputs["Emission Strength"].default_value = strength
    nb.link(bs.outputs[0], out.inputs[0]); return m

def mat_signface(name, kind):
    """Retroreflective sheeting with procedural legend in local UV metres (u along the sign, v up, origin at the centre):
    'blade' green street-name blade with a white word row, 'reg' white regulatory panel with black text rows and a red roundel,
    'bus' MBTA bus-stop flag, 'ad' backlit poster."""
    m, nt, out = _nt(name); nb = NB(nt)
    uvv, u, v = nb.uv(); ob = nb.obj()
    def textrow(vc, hh, pitch, seed, width=1.0):
        inrow = nb.math("LESS_THAN", nb.math("ABSOLUTE", nb.math("SUBTRACT", v, vc)), hh)
        glyph = nb.math("LESS_THAN", nb.math("FRACT", nb.math("DIVIDE", nb.math("ADD", u, seed), pitch)), 0.7)
        # strokes inside each glyph cell: vertical stems + one bar, so letters read as letters, not blocks
        cell = nb.math("FRACT", nb.math("DIVIDE", nb.math("ADD", u, seed), pitch))
        stem = nb.math("MAXIMUM", nb.math("LESS_THAN", cell, 0.2), nb.math("GREATER_THAN", nb.math("MULTIPLY", cell, glyph), 0.5))
        bar = nb.math("LESS_THAN", nb.math("ABSOLUTE", nb.math("SUBTRACT", nb.math("FRACT", nb.math("DIVIDE", nb.math("SUBTRACT", v, vc - hh), hh)), 0.5)), 0.18)
        nz = nb.n("ShaderNodeTexWhiteNoise"); nz.noise_dimensions = "1D"
        nb.link(nb.math("FLOOR", nb.math("DIVIDE", nb.math("ADD", u, seed), pitch)), nz.inputs["W"])
        word = nb.math("GREATER_THAN", nz.outputs["Value"], 0.12)                    # occasional word space
        inside = nb.math("LESS_THAN", nb.math("ABSOLUTE", u), width)
        return nb.math("MULTIPLY", nb.math("MULTIPLY", nb.math("MULTIPLY", inrow, nb.math("MAXIMUM", stem, nb.math("MULTIPLY", bar, glyph))), word), inside)
    if kind == "blade":
        base, ink = (0.0, 0.16, 0.06), (0.75, 0.76, 0.74)
        t = textrow(0.0, 0.055, 0.075, 0.3, 0.38)
        border = nb.math("GREATER_THAN", nb.math("ABSOLUTE", v), 0.085)
        t = nb.math("MAXIMUM", t, border)
    elif kind == "reg":
        base, ink = (0.72, 0.72, 0.70), (0.01, 0.01, 0.01)
        t = nb.math("MAXIMUM", textrow(0.12, 0.03, 0.04, 0.1, 0.11), textrow(0.0, 0.025, 0.035, 0.7, 0.12))
        t = nb.math("MAXIMUM", t, textrow(-0.12, 0.03, 0.04, 0.4, 0.11))
        border = nb.math("MAXIMUM", nb.math("GREATER_THAN", nb.math("ABSOLUTE", v), 0.215), nb.math("GREATER_THAN", nb.math("ABSOLUTE", u), 0.14))
        t = nb.math("MAXIMUM", t, border)
    elif kind == "bus":
        base, ink = (0.72, 0.72, 0.70), (0.02, 0.02, 0.02)
        t = textrow(-0.12, 0.05, 0.07, 0.2, 0.2)
    else:
        base, ink = (0.55, 0.50, 0.42), (0.05, 0.08, 0.15)
        t = nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.4, 0.6, nb.noise(uvv, 1.2, 3)), 1.0)
    col = nb.mixc(t, base, ink)
    if kind == "reg":                                                        # red roundel (no-parking / tow-zone style) in the top band
        rr = nb.math("SQRT", nb.math("ADD", nb.math("MULTIPLY", u, u), nb.math("MULTIPLY", nb.math("SUBTRACT", v, 0.0), nb.math("SUBTRACT", v, 0.0))))
        ringm = nb.math("MULTIPLY", nb.math("LESS_THAN", nb.math("ABSOLUTE", nb.math("SUBTRACT", rr, 0.09)), 0.014), 1.0)
        col = nb.mixc(ringm, col, (0.5, 0.02, 0.02))
    if kind == "bus":
        top = nb.math("GREATER_THAN", v, 0.0)
        col = nb.mixc(top, col, (0.02, 0.02, 0.02))
        tee = nb.math("MULTIPLY", nb.math("LESS_THAN", nb.math("ABSOLUTE", u), 0.1), nb.math("LESS_THAN", nb.math("ABSOLUTE", nb.math("SUBTRACT", v, 0.13)), 0.1))
        circ = nb.math("LESS_THAN", nb.math("SQRT", nb.math("ADD", nb.math("MULTIPLY", u, u), nb.math("MULTIPLY", nb.math("SUBTRACT", v, 0.13), nb.math("SUBTRACT", v, 0.13)))), 0.1)
        tl = nb.math("MAXIMUM", nb.math("MULTIPLY", nb.math("LESS_THAN", nb.math("ABSOLUTE", u), 0.02), nb.math("LESS_THAN", v, 0.17)),
                     nb.math("MULTIPLY", nb.math("LESS_THAN", nb.math("ABSOLUTE", u), 0.065), nb.math("LESS_THAN", nb.math("ABSOLUTE", nb.math("SUBTRACT", v, 0.17)), 0.018)))
        col = nb.mixc(circ, col, (0.75, 0.75, 0.73)); col = nb.mixc(nb.math("MULTIPLY", circ, tl), col, (0.01, 0.01, 0.01))
    dirt = nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.45, 0.8, nb.noise(ob, 4.0, 4)), 0.3)
    col = nb.mixc(dirt, col, (0.1, 0.1, 0.09))
    bs = nb.n("ShaderNodeBsdfPrincipled"); nb.link(col, bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.35
    if kind == "ad":
        bs.inputs["Emission Color"].default_value = (1.0, 0.95, 0.85, 1); nb.link(col, bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.2
    nb.link(bs.outputs[0], out.inputs[0])
    return m

def materials(M):
    M.update({
        "st_paint_w": mat_roadpaint("Road_Paint_White", (0.70, 0.70, 0.66), wear=0.35),
        "st_paint_y": mat_roadpaint("Road_Paint_Yellow", (0.62, 0.40, 0.04), wear=0.3),
        "st_green":   mat_roadpaint("Bike_Lane_Green", (0.06, 0.24, 0.09), wear=0.45, rough=0.6),
        "st_patch":   mat_pbr("Asphalt_Patch_Fresh", "asphalt_02", 3.0, (0.035, 0.035, 0.037), sat=0.3, mottle=0.2, rough_min=0.5),
        "st_patch2":  mat_pbr("Asphalt_Patch_Old", "asphalt_02", 3.5, (0.095, 0.093, 0.09), sat=0.3, mottle=0.25, stains=0.3, stain_size=6.0, rough_min=0.6),
        "st_seal":    mat_paint("Crack_Sealant", (0.012, 0.012, 0.012), rough=0.28, dirt=0.3),
        "st_oil":     mat_soft("Lane_Oil_Stain", (0.018, 0.018, 0.02), alpha=0.55, rough=0.45),
        "st_iron":    mat_iron("Manhole_Lid", "lid"),
        "st_grate":   mat_iron("Catch_Basin_Grate", "grate"),
        "st_pole":    mat_paint("Signal_Pole_Black", (0.018, 0.02, 0.019), rough=0.4, metallic=0.4, dirt=0.25),
        "st_galv":    mat_pbr("Galvanised_Steel", "rust_coarse_01", 1.5, (0.36, 0.37, 0.37), sat=0.05, mottle=0.25, rough_min=0.35, metallic=0.8, nstrength=0.3),
        "st_conc":    mat_pbr("Pole_Footing_Concrete", "concrete_pavement", 1.2, (0.36, 0.35, 0.33), sat=0.2, mottle=0.2),
        "st_sighead": mat_paint("Signal_Housing_Black", (0.012, 0.012, 0.012), rough=0.35, dirt=0.1),
        "st_sigborder": mat_flat("Backplate_Retroreflective_Yellow", (0.75, 0.55, 0.02), 0.35),
        "st_lens_r":  mat_emit("Signal_Red_Lit", (1.0, 0.05, 0.02), 30.0),
        "st_lens_y":  mat_emit("Signal_Amber_Lit", (1.0, 0.45, 0.02), 30.0),
        "st_lens_g":  mat_emit("Signal_Green_Lit", (0.05, 1.0, 0.55), 30.0),
        "st_lens_off": mat_flat("Signal_Lens_Off", (0.02, 0.02, 0.018), 0.08),
        "st_ped":     mat_emit("Ped_Signal_Hand", (1.0, 0.35, 0.05), 10.0),
        "st_button":  mat_paint("Push_Button_Yellow", (0.6, 0.45, 0.03), rough=0.4),
        "st_stop":    mat_flat("Stop_Sign_Red", (0.42, 0.012, 0.012), 0.35),
        "st_signw":   mat_flat("Sign_White", (0.75, 0.75, 0.73), 0.35),
        "st_signtext": mat_flat("Sign_Legend_White", (0.80, 0.80, 0.78), 0.35),
        "st_blade":   mat_signface("Street_Name_Blade", "blade"),
        "st_reg":     mat_signface("Regulatory_Sign", "reg"),
        "st_busflag": mat_signface("MBTA_Bus_Stop_Sign", "bus"),
        "st_ad":      mat_signface("Shelter_Ad_Panel", "ad"),
        "st_tactile": mat_tactile("Tactile_Warning_Pad"),
        "st_meter":   mat_paint("Pay_Station_Grey", (0.10, 0.11, 0.12), rough=0.35, metallic=0.5, dirt=0.15),
        "st_screen":  mat_flat("Pay_Station_Screen", (0.01, 0.015, 0.03), 0.08),
        "st_rack":    mat_paint("Bike_Rack_Black", (0.02, 0.02, 0.02), rough=0.35, metallic=0.6, dirt=0.15),
        "st_bikeblue": mat_paint("Bluebikes_Blue", (0.0, 0.11, 0.42), rough=0.3, metallic=0.2, dirt=0.1),
        "st_tire":    mat_flat("Tyre_Rubber", (0.015, 0.015, 0.015), 0.8),
        "st_glass":   sc_lib.mat_glass("Shelter_Glass", tint=(0.8, 0.85, 0.85), reflect=0.6, dark=0.9),
        "st_frame":   mat_paint("Shelter_Frame_Bronze", (0.05, 0.045, 0.04), rough=0.4, metallic=0.5, dirt=0.2),
        "st_newsbox": mat_paint("Newsbox_Red", (0.35, 0.02, 0.02), rough=0.4, dirt=0.25),
        "st_newsbox2": mat_paint("Newsbox_Blue", (0.02, 0.06, 0.25), rough=0.4, dirt=0.25),
        "st_newsbox3": mat_paint("Newsbox_Green", (0.02, 0.15, 0.06), rough=0.4, dirt=0.25),
        "st_bollard": mat_paint("Bollard_Black", (0.015, 0.016, 0.016), rough=0.4, metallic=0.5, dirt=0.3),
        "st_treegrate": mat_iron("Tree_Grate", "grate"),
        "st_copper":  mat_pbr("Kiosk_Copper_Roof", "rust_coarse_01", 2.0, (0.10, 0.22, 0.17), sat=0.4, mottle=0.3, streak=0.3, rough_min=0.45),
        "st_stone":   mat_pbr("Kiosk_Limestone", "white_plaster_02", 1.5, (0.50, 0.47, 0.41), sat=0.5, streak=0.3, ao=0.5, ao_dist=0.3, mottle=0.1),
    })

# ====================================================================================== data
ST = json.load(open(os.path.join(HERE, "gis", "streets.json")))
_mk = np.load(os.path.join(HERE, "gis", "roadmask.npz"))
_shape = tuple(int(v) for v in _mk["shape"]); MX0, MY1, MRES = [float(v) for v in _mk["geo"]]
MASK = np.unpackbits(_mk["m"])[: _shape[0] * _shape[1]].reshape(_shape).astype(bool)

def is_road(x, y):
    c = int((x - MX0) / MRES); r = int((MY1 - y) / MRES)
    if r < 0 or c < 0 or r >= _shape[0] or c >= _shape[1]: return False
    return bool(MASK[r, c])

def ray_to_curb(x, y, dx, dy, maxd=25.0, step=0.25):
    """Distance from a road point along (dx,dy) to the first non-road cell (the curb face)."""
    d = 0.0
    while d < maxd:
        if not is_road(x + dx * d, y + dy * d): return d
        d += step
    return maxd

def ok_zone(x, y):
    return region.inside(x, y, 2.0) and not _in_sc(x, y, 3.0)

def _in_sc(x, y, pad=0.0):
    import sc_site
    return sc_site.in_sc(x, y, pad)

class Grid:
    """Spatial hash of polygons (point-in-polygon) or points (clearance)."""
    def __init__(self, cell=20.0):
        self.c = cell; self.g = {}; self.items = []
    def add_poly(self, P, tag=None):
        k = len(self.items); self.items.append((P, tag))
        xs = [p[0] for p in P]; ys = [p[1] for p in P]
        for gx in range(int(min(xs) // self.c), int(max(xs) // self.c) + 1):
            for gy in range(int(min(ys) // self.c), int(max(ys) // self.c) + 1): self.g.setdefault((gx, gy), []).append(k)
    def hit(self, x, y):
        for k in self.g.get((int(x // self.c), int(y // self.c)), []):
            if _pip(x, y, self.items[k][0]): return self.items[k][1] if self.items[k][1] is not None else True
        return None

def _pip(x, y, P):
    c = False; n = len(P); j = n - 1
    for i in range(n):
        if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1] + 1e-12) + P[i][0]: c = not c
        j = i
    return c

class Occ:
    """Clearance bookkeeping for props: circles in a hash grid."""
    def __init__(self): self.g = {}
    def add(self, x, y, r):
        self.g.setdefault((int(x // 4), int(y // 4)), []).append((x, y, r))
    def free(self, x, y, r):
        i, j = int(x // 4), int(y // 4)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for (px, py, pr) in self.g.get((i + a, j + b), []):
                    if math.hypot(px - x, py - y) < r + pr: return False
        return True

# ====================================================================================== geometry helpers
def strip(B, m, P, w, z, off=0.0, uv01=False):
    """Flat ribbon of width w along polyline P (list of (x,y)), centred `off` to the left; UV u = arclength, v across."""
    if len(P) < 2: return
    n = len(P); L = []
    for i in range(n):
        a = P[max(0, i - 1)]; b = P[min(n - 1, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]; l = math.hypot(tx, ty) or 1.0
        L.append((-ty / l, tx / l))
    s = 0.0
    for i in range(n - 1):
        a, b = P[i], P[i + 1]; seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if seg < 1e-4: continue
        na, nb_ = L[i], L[i + 1]
        lo, hi = off - w / 2, off + w / 2
        pts = [(a[0] + na[0] * lo, a[1] + na[1] * lo, z), (b[0] + nb_[0] * lo, b[1] + nb_[1] * lo, z),
               (b[0] + nb_[0] * hi, b[1] + nb_[1] * hi, z), (a[0] + na[0] * hi, a[1] + na[1] * hi, z)]
        if uv01: uvs = [(s, 0), (s + seg, 0), (s + seg, 1), (s, 1)]
        else: uvs = [(p[0], p[1]) for p in pts]
        B.poly(m, pts, uvs); s += seg

def rect(B, m, cx, cy, tx, ty, l, w, z, uv="world"):
    """Flat rectangle centred (cx,cy), length l along unit (tx,ty), width w across."""
    nx, ny = -ty, tx
    pts = [(cx - tx * l / 2 - nx * w / 2, cy - ty * l / 2 - ny * w / 2, z), (cx + tx * l / 2 - nx * w / 2, cy + ty * l / 2 - ny * w / 2, z),
           (cx + tx * l / 2 + nx * w / 2, cy + ty * l / 2 + ny * w / 2, z), (cx - tx * l / 2 + nx * w / 2, cy - ty * l / 2 + ny * w / 2, z)]
    if uv == "local": uvs = [(-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2)]
    else: uvs = None
    B.poly(m, pts, uvs)

def disc(B, m, cx, cy, r, z, seg=24):
    pts = [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)]
    B.poly(m, pts, [(p[0] - cx, p[1] - cy) for p in pts])

def vdisc(B, m, F, s, d, z, r, seg=16):
    """Disc in a vertical wall frame (facing +d)."""
    pts = [F.p(s + r * math.cos(2 * math.pi * i / seg), d, z + r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    B.poly(m, pts[::-1], [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg)) for i in range(seg)][::-1])

def ffr(x, y, fx, fy):
    """Frame at (x,y) whose +d axis faces (fx,fy)."""
    return Frame(x, y, -fy, fx)

def post(B, m, x, y, z0, z1, r=0.045, seg=8):
    B.cyl(m, x, y, r, z0, z1, seg=seg)

# ====================================================================================== road graph
class Edge:
    def __init__(self, i, e):
        self.i = i; self.a = e["a"]; self.b = e["b"]
        P = np.array(e["p"], float); hw = np.array(e["hw"], float)
        if len(P) >= 7:                                                       # extra smoothing: straight, calm centre lines
            Q = P.copy()
            for k in range(1, len(P) - 1):
                lo, hi = max(0, k - 3), min(len(P), k + 4); Q[k] = P[lo:hi].mean(0)
            P = Q
        self.P = P; self.hw_raw = hw
        n = len(hw); med = np.empty(n)
        for k in range(n):
            lo, hi = max(0, k - 8), min(n, k + 9); med[k] = np.median(hw[lo:hi])
        self.hw = med
        d = np.diff(P, axis=0); seg = np.hypot(d[:, 0], d[:, 1]); self.s = np.concatenate(([0], np.cumsum(seg))); self.L = float(self.s[-1])
        T = np.zeros_like(P); T[1:-1] = P[2:] - P[:-2]; T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]
        T /= np.maximum(np.hypot(T[:, 0], T[:, 1]), 1e-9)[:, None]; self.T = T
        self.N = np.stack([-T[:, 1], T[:, 0]], 1)                             # left normal
        core = med[n // 5: max(n // 5 + 1, n - n // 5)]
        self.W = 2.0 * float(np.median(core))
        self.s0 = 0.0; self.s1 = self.L                                       # marking extent (trimmed at junctions)

    def at(self, s):
        s = min(max(s, 0.0), self.L)
        k = int(np.searchsorted(self.s, s)); k = min(max(k, 1), len(self.s) - 1)
        f = (s - self.s[k - 1]) / max(self.s[k] - self.s[k - 1], 1e-9)
        p = self.P[k - 1] * (1 - f) + self.P[k] * f
        t = self.T[k - 1] * (1 - f) + self.T[k] * f; t /= max(np.hypot(*t), 1e-9)
        hw = self.hw[k - 1] * (1 - f) + self.hw[k] * f
        return float(p[0]), float(p[1]), float(t[0]), float(t[1]), float(hw)

    def offset(self, o, s0, s1, step=2.0, mask=None):
        """Polyline(s) offset `o` to the left (o may be a function of s); split where mask(s) is False."""
        out, cur = [], []
        n = max(2, int((s1 - s0) / step) + 1)
        for k in range(n):
            s = s0 + (s1 - s0) * k / (n - 1)
            x, y, tx, ty, hw = self.at(s)
            oo = o(s, hw) if callable(o) else o
            good = (mask is None or mask(s)) and ok_zone(x, y)
            if good: cur.append((x - ty * oo, y + tx * oo))
            elif cur:
                if len(cur) > 1: out.append(cur)
                cur = []
        if len(cur) > 1: out.append(cur)
        return out

def dashes(P, on, off, phase=0.0):
    """Split polyline P into dashes of length `on` separated by `off`."""
    out = []; cur = []; s = -phase; period = on + off
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-6: continue
        t = 0.0
        while t < L:
            pos = (s + t) % period; inside = pos < on
            nxt = (on - pos) if inside else (period - pos)
            t2 = min(L, t + nxt)
            pa = (a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L); pb = (a[0] + (b[0] - a[0]) * t2 / L, a[1] + (b[1] - a[1]) * t2 / L)
            if inside:
                if not cur: cur = [pa]
                cur.append(pb)
                if t2 - t >= nxt - 1e-9: out.append(cur); cur = []
            t = t2 + 1e-9
        s += L
    if len(cur) > 1: out.append(cur)
    return out

def road_graph():
    E = [Edge(i, e) for i, e in enumerate(ST["edges"])]
    N = {}
    for e in E:
        for end, nid in ((0, e.a), (1, e.b)):
            if nid is None: continue
            N.setdefault(nid, []).append((e, end))
    return E, N

def out_dir(e, end):
    """Unit direction leaving the node along edge e (end 0 = edge starts at the node)."""
    if end == 0: return float(e.T[0][0]), float(e.T[0][1])
    return float(-e.T[-1][0]), float(-e.T[-1][1])

def s_from(e, end, d):
    """Arclength on e at distance d from the node end."""
    return d if end == 0 else e.L - d

# ====================================================================================== build
def build(B, SITE):
    import time; t0 = time.time()
    import sc_site
    rnd = random.Random(2024)
    E, N = road_graph()
    ctx = Ctx(B, SITE, E, N, rnd)
    ctx.junctions()
    ctx.markings()
    ctx.asphalt()
    ctx.traffic_control()
    ctx.sidewalk_props()
    ctx.square()
    print("STREET built in %.1f s" % (time.time() - t0), {k: len(v.faces) for k, v in B.bm.items() if k.startswith("st_")})
    return ctx.instances

class Ctx:
    def __init__(self, B, SITE, E, N, rnd):
        import sc_site
        self.B, self.SITE, self.E, self.N, self.rnd = B, SITE, E, N, rnd
        self.instances = []; self.occ = Occ()
        self.sw = Grid(); self.bld = Grid(); self.plz = Grid()
        for r in SITE["sidewalks"]:
            if r.get("TYPE") in ("SW-CONCRETE", "SW-BRICK", "SW-BITMINOUS"): self.sw.add_poly(r["p"], r.get("TYPE"))
        for r in SITE["plazas"]: self.plz.add_poly(r["p"], "PLAZA")
        for r in SITE["buildings"]:
            if region.inside(r["p"][0][0], r["p"][0][1], -40): self.bld.add_poly(r["p"], "B")
        self.wells = Grid(10.0)
        for r in SITE["sidewalks"]:
            if r.get("TYPE") == "TREE-WELL": self.wells.add_poly(r["p"], "W")
        for t in SITE["trees"]: self.occ.add(t["x"], t["y"], 0.6)
        for it in sc_site.street_furniture(): self.occ.add(it[1], it[2], 0.5)       # existing lamps, bins, hydrants
        self.shop = [Z for Z in sc_site.SHOP_ZONES]
        self.J = {}                                                                  # node -> junction info

    def in_shop(self, x, y):
        return any(_pip(x, y, Z) for Z in self.shop)

    def sidewalk_at(self, x, y):
        """Walkable paved surface (not road, not a building, not a tree well)."""
        if is_road(x, y): return False
        if self.bld.hit(x, y) or self.wells.hit(x, y): return False
        return bool(self.sw.hit(x, y) or self.plz.hit(x, y))

    def clear_of_buildings(self, x, y, r):
        for a in range(8):
            if self.bld.hit(x + r * math.cos(a * math.pi / 4), y + r * math.sin(a * math.pi / 4)): return False
        return True

    # ---------------------------------------------------------------- junction analysis
    def junctions(self):
        for nid, inc in self.N.items():
            node = ST["nodes"].get(str(nid))
            if node is None or len(inc) < 3: continue
            nx_, ny_ = node["x"], node["y"]
            if not ok_zone(nx_, ny_): continue
            arms = []
            for (e, end) in inc:
                if e.L < 6: continue
                # walk out of the junction bulge: until the road narrows back to the street's own width
                d = 2.0; lim = min(e.L * 0.5, 40.0)
                while d < lim:
                    s = s_from(e, end, d); k = int(np.clip(np.searchsorted(e.s, s), 0, len(e.s) - 1))
                    if e.hw_raw[k] <= e.W / 2 * 1.08 + 0.35: break
                    d += 0.5
                arms.append({"e": e, "end": end, "d": d, "dir": out_dir(e, end), "W": e.W})
            if len(arms) < 3: continue
            Wmax = max(a["W"] for a in arms)
            big = sum(1 for a in arms if a["W"] >= 9.5); med = sum(1 for a in arms if a["W"] >= 7.5)
            shop = self.in_shop(nx_, ny_)
            signal = (big >= 3 and Wmax >= 11.5) or (shop and med >= 3 and Wmax >= 10.0)
            allway = not signal and Wmax - min(a["W"] for a in arms) < 1.5
            for a in arms:                                                      # crosswalk clear of the other streets' mouths
                others = [b["W"] for b in arms if b is not a and abs(b["dir"][0] * a["dir"][0] + b["dir"][1] * a["dir"][1]) < 0.8]
                if others: a["d"] = max(a["d"], 0.5 * max(others) + 1.0)
                a["minor"] = a["W"] < Wmax - 1.5
                a["xwalk"] = signal or allway or a["minor"] or shop
                a["control"] = "signal" if signal else ("stop" if (allway or a["minor"]) else None)
            self.J[nid] = {"x": nx_, "y": ny_, "arms": arms, "signal": signal, "allway": allway, "Wmax": Wmax, "shop": shop}
            for a in arms:
                e, end = a["e"], a["end"]
                cw = a["d"] + 0.4                                               # crosswalk starts just past the curb return
                a["cw0"], a["cw1"] = cw, cw + 3.0
                a["stop"] = cw + (4.2 if a["xwalk"] else 0.6)
                trim = a["stop"] + 0.8 if (a["xwalk"] or a["control"]) else a["d"]
                if end == 0: e.s0 = max(e.s0, trim)
                else: e.s1 = min(e.s1, e.L - trim)

    # ---------------------------------------------------------------- markings
    def markings(self):
        B = self.B; z = Z_PAINT
        for e in self.E:
            if e.s1 - e.s0 < 4.0: continue
            W = e.W; hw = W / 2
            raw = e.hw_raw; S = e.s
            def calm(s, tol=1.0):                                              # no edge lines across driveways / bulges / junction mouths
                k = int(np.clip(np.searchsorted(S, s), 0, len(S) - 1))
                return raw[k] < e.hw[k] + tol
            if W >= 8.6:                                                       # two-way: double yellow centre line
                for P in e.offset(0.11, e.s0, e.s1): strip(B, "st_paint_y", P, 0.10, z)
                for P in e.offset(-0.11, e.s0, e.s1): strip(B, "st_paint_y", P, 0.10, z)
            if W >= 11.5:                                                      # arterial: parking lane + green bike lane each side
                park = hw >= 8.0
                for side in (1, -1):
                    if park:
                        for P in e.offset(lambda s, h, sd=side: sd * (h - 2.4), e.s0, e.s1, mask=calm): strip(B, "st_paint_w", P, 0.10, z)
                        lo, hi = 2.45, 3.95
                    else:
                        lo, hi = 0.0, 1.55
                    for P in e.offset(lambda s, h, sd=side, a=lo, b=hi: sd * (h - (a + b) / 2), e.s0, e.s1, mask=calm):
                        strip(B, "st_green", P, hi - lo - 0.12, z - 0.001)
                    for P in e.offset(lambda s, h, sd=side, b=hi: sd * (h - b), e.s0, e.s1, mask=calm): strip(B, "st_paint_w", P, 0.15, z)
                    trav = hw - hi
                    if trav >= 6.2:                                            # two travel lanes: dashed divider
                        for P in e.offset(lambda s, h, sd=side, b=hi: sd * (0.15 + (h - b - 0.15) / 2), e.s0, e.s1):
                            for D in dashes(P, 3.0, 9.0): strip(B, "st_paint_w", D, 0.10, z)
                    # bike symbols in the bike lane every ~70 m, the first one just after the junction (traffic keeps right)
                    s = e.s1 - 6.0 if side == 1 else e.s0 + 6.0
                    while e.s0 + 4 < s < e.s1 - 4:
                        x, y, tx, ty, h = e.at(s)
                        o = side * (h - (lo + hi) / 2)
                        cx, cy = x - ty * o, y + tx * o
                        if ok_zone(cx, cy): self.bike_symbol(cx, cy, -tx * side, -ty * side, z + 0.0005)
                        s -= 70.0 * side
            # oil-drip stains down the middle of each travel lane (wheel paths stay clean)
            if W >= 11.5:
                edge_ = 3.95 if hw >= 8.0 else 1.55; tw = hw - edge_ - 0.15
                offs = [0.15 + tw / 4, 0.15 + 3 * tw / 4] if tw >= 6.2 else [0.15 + tw / 2]
                offs = offs + [-o for o in offs]
            elif W >= 8.6: offs = [hw * 0.42, -hw * 0.42]
            else: offs = [0.0]
            for o in offs:
                for P in e.offset(o, e.s0 + 2, e.s1 - 2, step=3.0):
                    strip(B, "st_oil", P, 0.9, z - 0.003, uv01=True)
        for nid, J in self.J.items():
            for a in J["arms"]:
                self.crosswalk(J, a)

    def crosswalk(self, J, a):
        e, end = a["e"], a["end"]; B = self.B; z = Z_PAINT
        sc = s_from(e, end, (a["cw0"] + a["cw1"]) / 2)
        if sc <= 1 or sc >= e.L - 1: return
        x, y, tx, ty, hw = e.at(sc)
        nx, ny = -ty, tx
        l = ray_to_curb(x, y, nx, ny); r = ray_to_curb(x, y, -nx, -ny)
        if l + r > 40 or l + r < 4: return
        a["cw_pts"] = ((x + nx * l, y + ny * l), (x - nx * r, y - ny * r), (tx, ty), (x, y))
        # continental bars: 0.6 m wide, 0.6 m gaps, running parallel to traffic
        o = -r + 0.35
        while a["xwalk"] and o < l - 0.35:
            cx, cy = x + nx * (o + 0.3), y + ny * (o + 0.3)
            if ok_zone(cx, cy): rect(B, "st_paint_w", cx, cy, tx, ty, 3.0, 0.6, z)
            o += 1.2
        # stop bar across the approach half (traffic drives on the right: approach lane is on the right of the inbound direction)
        if a["control"]:
            ss = s_from(e, end, a["stop"])
            x2, y2, tx2, ty2, hw2 = e.at(ss)
            dx_, dy_ = (-tx2, -ty2) if end == 0 else (tx2, ty2)              # inbound direction (towards the node)
            rx, ry = dy_, -dx_                                                # right of inbound
            rr = ray_to_curb(x2, y2, rx, ry)
            if 1.5 < rr < 20:
                c0 = 0.25 if e.W >= 8.6 else -ray_to_curb(x2, y2, -rx, -ry) + 0.2
                mid = (c0 + rr - 0.2) / 2
                rect(B, "st_paint_w", x2 + rx * mid, y2 + ry * mid, rx, ry, rr - 0.2 - c0, 0.6, z)
                a["stop_xy"] = (x2, y2, dx_, dy_, rr)
                if J["signal"] and e.W >= 11.5:
                    self.arrows(e, end, a, rr)

    def J_signalised_or_stop(self, J, a):
        return J["signal"] or a["W"] < J["Wmax"] - 1.0 or J["Wmax"] < 9.5

    def arrows(self, e, end, a, rr):
        """Lane-use arrows 6 m and 30 m upstream of the stop bar in the inbound travel lane."""
        for back in (6.5, 30.0):
            d = a["stop"] + back
            if d > e.L - 8: continue
            x, y, tx, ty, hw = e.at(s_from(e, end, d))
            dx_, dy_ = (-tx, -ty) if end == 0 else (tx, ty); rx, ry = dy_, -dx_
            o = (0.3 + (hw - (3.95 if hw >= 8 else 1.55))) / 2 if e.W >= 11.5 else hw / 2
            cx, cy = x + rx * o, y + ry * o
            if ok_zone(cx, cy): self.arrow(cx, cy, dx_, dy_, kind="LT" if back < 10 and (a.get("idx", 0) % 2) else "S")

    def arrow(self, cx, cy, dx, dy, kind="S"):
        """MUTCD straight / straight-left arrow, 2.4 m long, painted in the direction of travel."""
        B = self.B; z = Z_PAINT; nx, ny = -dy, dx
        def P(a, b): return (cx + dx * a + nx * b, cy + dy * a + ny * b, z)
        B.poly("st_paint_w", [P(-1.2, -0.08), P(0.6, -0.08), P(0.6, 0.08), P(-1.2, 0.08)])
        B.poly("st_paint_w", [P(0.55, -0.3), P(1.2, 0.0), P(0.55, 0.3)])
        if kind == "LT":
            B.poly("st_paint_w", [P(-0.2, 0.06), P(0.25, 0.45), P(0.35, 0.36), P(-0.05, 0.0)])
            B.poly("st_paint_w", [P(0.1, 0.55), P(0.55, 0.62), P(0.4, 0.2)])

    def bike_symbol(self, cx, cy, dx, dy, z):
        """Bike-lane legend: bicycle (two wheels + frame) with a chevron arrow ahead of it, white on the green lane."""
        B = self.B; nx, ny = -dy, dx
        def P(a, b): return (cx + dx * a + nx * b, cy + dy * a + ny * b, z)
        for wc in (-0.75, 0.35):
            seg = 16; r0, r1 = 0.30, 0.38
            for i in range(seg):
                t0, t1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
                B.poly("st_paint_w", [P(wc + r0 * math.sin(t0), r0 * math.cos(t0)), P(wc + r0 * math.sin(t1), r0 * math.cos(t1)),
                                      P(wc + r1 * math.sin(t1), r1 * math.cos(t1)), P(wc + r1 * math.sin(t0), r1 * math.cos(t0))])
        for (a0, b0, a1, b1) in ((-0.75, 0.0, -0.25, 0.0), (-0.25, 0.0, 0.15, 0.45), (-0.75, 0.0, -0.35, 0.45), (-0.35, 0.45, 0.2, 0.45), (0.35, 0.0, 0.15, 0.55), (-0.4, 0.45, -0.45, 0.6)):
            l = math.hypot(a1 - a0, b1 - b0); ua, ub = (a1 - a0) / l, (b1 - b0) / l; va, vb = -ub * 0.05, ua * 0.05
            B.poly("st_paint_w", [P(a0 + va, b0 + vb), P(a1 + va, b1 + vb), P(a1 - va, b1 - vb), P(a0 - va, b0 - vb)])
        for (a0, b0) in ((1.3, 0.0),):                                        # chevron arrow
            B.poly("st_paint_w", [P(a0, -0.35), P(a0 + 0.6, 0.0), P(a0, 0.35), P(a0 + 0.15, 0.0)][::-1])

    # ---------------------------------------------------------------- asphalt
    def asphalt(self):
        """Utility-cut patches with sealed seams, trench patches along the gutter, crack-sealant squiggles, manholes, catch basins."""
        B, rnd = self.B, self.rnd
        for e in self.E:
            hw0 = e.W / 2
            s = rnd.uniform(0, 15)
            while s < e.L:
                x, y, tx, ty, hw = e.at(s); nx, ny = -ty, tx
                u = rnd.random()
                if ok_zone(x, y):
                    if u < 0.32:                                               # rectangular utility-cut patch
                        l, w = rnd.uniform(1.2, 4.5), rnd.uniform(0.8, 2.6); o = rnd.uniform(-hw + w / 2 + 0.3, hw - w / 2 - 0.3)
                        a = rnd.uniform(-0.05, 0.05); ca, sa = math.cos(a), math.sin(a); dx, dy = tx * ca - ty * sa, tx * sa + ty * ca
                        cx, cy = x + nx * o, y + ny * o
                        if is_road(cx, cy): self.patch(cx, cy, dx, dy, l, w, "st_patch" if rnd.random() < 0.55 else "st_patch2")
                    elif u < 0.62:                                             # crack sealant: longitudinal joint or transverse crack
                        if rnd.random() < 0.5:
                            o = rnd.choice([0.0, 0.0, hw * 0.5, -hw * 0.5, hw - 1.0, -(hw - 1.0)]) + rnd.uniform(-0.3, 0.3)
                            self.crack(x + nx * o, y + ny * o, tx, ty, rnd.uniform(3, 9))
                        else:
                            o = rnd.uniform(-hw + 0.5, hw - 0.5)
                            self.crack(x + nx * o, y + ny * o, nx, ny, rnd.uniform(1.5, min(5.0, 2 * hw - 1)))
                    if rnd.random() < 0.13:                                    # manhole in a travel lane
                        o = rnd.choice([1.0, -1.0]) * rnd.uniform(0.5, max(0.6, hw - 2.5))
                        cx, cy = x + nx * o, y + ny * o
                        if is_road(cx, cy) and is_road(cx + 0.6, cy) and is_road(cx - 0.6, cy):
                            disc(B, "st_iron", cx, cy, 0.36, Z_PAINT - 0.002, seg=24)
                            if rnd.random() < 0.5: self.patch(cx, cy, tx, ty, 1.3, 1.3, "st_patch2", seal=False)
                s += rnd.uniform(9, 16)
            if rnd.random() < 0.25 and e.L > 30:                               # gas / water trench patch near the gutter
                side = rnd.choice([1, -1]); s0 = rnd.uniform(0, e.L * 0.5); s1 = min(e.L, s0 + rnd.uniform(15, 60))
                for P in e.offset(lambda s_, h, sd=side: sd * (h - 1.4), s0, s1, step=2.0):
                    strip(B, "st_patch2", P, 0.9, 0.0035)
                    strip(B, "st_seal", P, 0.05, 0.004, off=0.47); strip(B, "st_seal", P, 0.05, 0.004, off=-0.47)
            # catch basins along both gutters every ~55 m (and at every junction approach)
            for side in (1, -1):
                s = rnd.uniform(10, 40)
                while s < e.L - 5:
                    self.catch_basin(e, s, side); s += rnd.uniform(45, 70)
        for J in self.J.values():
            for a in J["arms"]:
                d = a.get("stop", a["d"]) + 1.0
                if d < a["e"].L - 3:
                    s_ = s_from(a["e"], a["end"], d)
                    din = (-a["dir"][0], -a["dir"][1])
                    x, y, tx, ty, hw = a["e"].at(s_)
                    side = 1 if (tx * din[0] + ty * din[1]) < 0 else -1           # right-hand gutter of the inbound lane
                    self.catch_basin(a["e"], s_, side)

    def patch(self, cx, cy, dx, dy, l, w, m, seal=True):
        B = self.B; nx, ny = -dy, dx
        def P(a, b, z): return (cx + dx * a + nx * b, cy + dy * a + ny * b, z)
        B.poly(m, [P(-l / 2, -w / 2, 0.0032), P(l / 2, -w / 2, 0.0032), P(l / 2, w / 2, 0.0032), P(-l / 2, w / 2, 0.0032)])
        if seal:
            c = [(-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2), (-l / 2, -w / 2)]
            strip(B, "st_seal", [P(a, b, 0)[:2] for a, b in c], 0.06, 0.0042)

    def crack(self, x, y, dx, dy, L):
        """Random-walk sealant line (routed crack filled with tar)."""
        rnd = self.rnd; P = [(x, y)]; ang = math.atan2(dy, dx); w = rnd.uniform(0.035, 0.07)
        n = max(2, int(L / 0.4))
        for k in range(n):
            ang += rnd.uniform(-0.35, 0.35) * 0.5 + (math.atan2(dy, dx) - ang) * 0.25
            x += 0.4 * math.cos(ang); y += 0.4 * math.sin(ang)
            if not is_road(x, y): break
            P.append((x, y))
        if len(P) > 2: strip(self.B, "st_seal", P, w, 0.0045)
        if len(P) > 6 and rnd.random() < 0.4:                                   # a branch
            k = rnd.randrange(2, len(P) - 2); bx, by = P[k]; ba = ang + rnd.choice([1, -1]) * rnd.uniform(0.5, 1.0)
            Q = [(bx, by)]
            for _ in range(rnd.randint(3, 8)):
                ba += rnd.uniform(-0.3, 0.3); bx += 0.35 * math.cos(ba); by += 0.35 * math.sin(ba)
                if not is_road(bx, by): break
                Q.append((bx, by))
            if len(Q) > 2: strip(self.B, "st_seal", Q, w * 0.8, 0.0045)

    def catch_basin(self, e, s, side):
        x, y, tx, ty, hw = e.at(s); nx, ny = -ty * side, tx * side
        if not ok_zone(x, y): return
        d = ray_to_curb(x, y, nx, ny)
        if d > 14 or d < 1.5: return
        cx, cy = x + nx * (d - 0.45), y + ny * (d - 0.45)
        if not is_road(cx, cy): return
        rect(self.B, "st_grate", cx, cy, nx, ny, 0.6, 0.9, Z_PAINT - 0.001, uv="local")
        # curb inlet throat: dark slot in the curb face behind the grate
        fx, fy = x + nx * (d - 0.06), y + ny * (d - 0.06)
        self.B.poly("st_tire", [(fx - tx * 0.55, fy - ty * 0.55, 0.02), (fx + tx * 0.55, fy + ty * 0.55, 0.02),
                                (fx + tx * 0.55, fy + ty * 0.55, 0.12), (fx - tx * 0.55, fy - ty * 0.55, 0.12)])

    # ---------------------------------------------------------------- traffic control
    def text_polys(self, text, size):
        """Glyph outlines from Blender's built-in font, triangulated, as lists of (x, y) centred on the origin."""
        key = (text, size)
        if not hasattr(self, "_txt"): self._txt = {}
        if key in self._txt: return self._txt[key]
        cu = bpy.data.curves.new("tmp_txt", "FONT"); cu.body = text; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"
        ob = bpy.data.objects.new("tmp_txt", cu); bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh()
        polys = [[tuple(me.vertices[i].co[:2]) for i in p.vertices] for p in me.polygons]
        ob.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
        self._txt[key] = polys; return polys

    def vquad(self, m, F, s0, s1, d, z0, z1, back=False):
        """Vertical sign face in frame F at depth d facing +d (or -d with back=True); UV local, centred."""
        sc, zc = (s0 + s1) / 2, (z0 + z1) / 2
        pts = [F.p(s0, d, z0), F.p(s1, d, z0), F.p(s1, d, z1), F.p(s0, d, z1)]
        uvs = [(s0 - sc, z0 - zc), (s1 - sc, z0 - zc), (s1 - sc, z1 - zc), (s0 - sc, z1 - zc)]
        if back: pts, uvs = pts[::-1], uvs[::-1]
        if not back: pts, uvs = [pts[1], pts[0], pts[3], pts[2]], [uvs[1], uvs[0], uvs[3], uvs[2]]   # normal +d
        self.B.poly(m, pts, uvs)

    def signal_head(self, x, y, z0, fx, fy, lit, sections=3, back=True):
        """12-inch three-section head facing (fx,fy): housing, tunnel visors, lenses, yellow-bordered backplate. z0 = bottom."""
        B = self.B; F = ffr(x, y, fx, fy); H = 0.36 * sections
        B.fbox("st_sighead", F, -0.19, 0.19, -0.16, 0.10, z0, z0 + H)
        if back:
            B.fbox("st_sighead", F, -0.36, 0.36, -0.19, -0.165, z0 - 0.13, z0 + H + 0.13)
            for (a0, a1, b0, b1) in ((-0.36, 0.36, z0 - 0.13, z0 - 0.08), (-0.36, 0.36, z0 + H + 0.08, z0 + H + 0.13), (-0.36, -0.31, z0 - 0.13, z0 + H + 0.13), (0.31, 0.36, z0 - 0.13, z0 + H + 0.13)):
                B.fbox("st_sigborder", F, a0, a1, -0.164, -0.158, b0, b1)
        cols = ["st_lens_r", "st_lens_y", "st_lens_g"][:sections] if sections == 3 else ["st_lens_r", "st_lens_y", "st_lens_g", "st_lens_g"]
        for k in range(sections):
            zc = z0 + H - 0.18 - 0.36 * k
            m = cols[k] if k == lit else "st_lens_off"
            vdisc(B, m, F, 0.0, 0.102, zc, 0.135, seg=14)
            seg = 7; r = 0.16
            for i in range(seg):                                          # tunnel visor (upper 3/4 circle)
                a0, a1 = math.pi * (-0.15 + 1.3 * i / seg), math.pi * (-0.15 + 1.3 * (i + 1) / seg)
                p = [F.p(r * math.cos(a0), 0.10, zc + r * math.sin(a0)), F.p(r * math.cos(a1), 0.10, zc + r * math.sin(a1)),
                     F.p(r * math.cos(a1), 0.34, zc + r * math.sin(a1)), F.p(r * math.cos(a0), 0.34, zc + r * math.sin(a0))]
                B.poly("st_sighead", p)

    def ped_head(self, x, y, z0, fx, fy, walk):
        B = self.B; F = ffr(x, y, fx, fy)
        B.fbox("st_sighead", F, -0.23, 0.23, -0.18, 0.06, z0, z0 + 0.46)
        for i in range(4):                                                   # egg-crate visor rim
            B.fbox("st_sighead", F, -0.23, 0.23, 0.06, 0.16, z0 + 0.0 + 0.44 * (i // 3), z0 + 0.02 + 0.44 * (i // 3)) if i in (0, 3) else None
        B.fbox("st_sighead", F, -0.23, -0.21, 0.06, 0.16, z0, z0 + 0.46); B.fbox("st_sighead", F, 0.21, 0.23, 0.06, 0.16, z0, z0 + 0.46)
        # symbol: orange hand (left) or white walker (right); countdown digits off
        if walk:
            self.vquad("st_signtext", F, 0.03, 0.17, 0.065, z0 + 0.1, z0 + 0.36)
        else:
            self.vquad("st_ped", F, -0.17, -0.03, 0.065, z0 + 0.12, z0 + 0.34)
        self.vquad("st_lens_off", F, -0.2, 0.2, 0.062, z0 + 0.03, z0 + 0.43)

    def push_button(self, x, y, z, fx, fy):
        F = ffr(x, y, fx, fy)
        self.B.fbox("st_button", F, -0.06, 0.06, 0.0, 0.07, z, z + 0.16)
        self.vquad("st_reg", F, -0.07, 0.07, 0.072, z + 0.18, z + 0.36)
        self.B.cyl("st_sighead", *F.p(0, 0.09, 0)[:2], 0.025, z + 0.05, z + 0.08, seg=8) if False else None

    def mast(self, x, y, ax, ay, L, heads, fx, fy, lit, name=True):
        """Mast-arm signal pole at (x,y) with an arm of length L along (ax,ay); heads at fractions of L facing (fx,fy)."""
        B = self.B
        B.box("st_conc", x - 0.35, x + 0.35, y - 0.35, y + 0.35, 0.05, 0.22)
        B.cyl("st_pole", x, y, 0.17, 0.22, 7.2, seg=12, r_top=0.13)
        B.cyl("st_pole", x, y, 0.22, 0.22, 0.5, seg=12)                                       # base collar
        za = 6.4
        B.pipe("st_pole", (x, y, za), (x + ax * L, y + ay * L, za + 0.25), 0.1, seg=8)
        B.pipe("st_pole", (x, y, za + 0.75), (x + ax * L * 0.45, y + ay * L * 0.45, za + 0.15), 0.035, seg=6)   # tie rod
        for f in heads:
            hx, hy = x + ax * L * f, y + ay * L * f; zt = za + 0.25 * f
            B.pipe("st_pole", (hx, hy, zt), (hx, hy, zt - 0.18), 0.03, seg=6)
            self.signal_head(hx, hy, zt - 0.18 - 1.08, fx, fy, lit)
        if name and L > 4.5:                                                                  # overhead street-name sign on the arm
            mx, my = x + ax * L * 0.22, y + ay * L * 0.22; F = ffr(mx, my, fx, fy)
            B.fbox("st_galv", F, -0.9, 0.9, -0.03, -0.01, za - 0.55, za - 0.08)
            self.vquad("st_blade", F, -0.9, 0.9, 0.0, za - 0.55, za - 0.08)
        return (x, y)

    def ped_post(self, x, y, fx, fy, walk, extra_head=None):
        B = self.B
        B.box("st_conc", x - 0.22, x + 0.22, y - 0.22, y + 0.22, 0.12, 0.2)
        B.cyl("st_pole", x, y, 0.075, 0.2, 3.3 if extra_head is None else 4.3, seg=10)
        B.cyl("st_pole", x, y, 0.09, 3.3 if extra_head is None else 4.3, 3.36 if extra_head is None else 4.36, seg=10)
        self.ped_head(x + fx * 0.12, y + fy * 0.12, 2.35, fx, fy, walk)
        self.push_button(x + fx * 0.08, y + fy * 0.08, 1.0, fx, fy)
        if extra_head is not None:
            gx, gy, lit = extra_head
            self.signal_head(x + gx * 0.2, y + gy * 0.2, 3.05, gx, gy, lit)
        self.occ.add(x, y, 0.4)

    def sign_post(self, x, y, top=2.6):
        B = self.B
        B.box("st_galv", x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.1, top)
        self.occ.add(x, y, 0.35)

    def stop_sign(self, x, y, fx, fy, blades=None):
        B = self.B; F = ffr(x, y, fx, fy)
        self.sign_post(x, y, 2.75 if blades else 2.45)
        zc = 2.05; R = 0.38
        oc = [F.p(R * math.cos(math.pi / 8 + k * math.pi / 4), 0.04, zc + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        ic = [F.p(0.9 * R * math.cos(math.pi / 8 + k * math.pi / 4), 0.042, zc + 0.9 * R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        B.poly("st_signtext", oc[::-1]); B.poly("st_stop", ic[::-1])
        bk = [F.p(R * math.cos(math.pi / 8 + k * math.pi / 4), 0.03, zc + R * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
        B.poly("st_galv", bk)
        for poly in self.text_polys("STOP", 0.23):
            B.poly("st_signtext", [F.p(-px_, 0.044, zc + py_) for px_, py_ in poly][::-1] if False else [F.p(px_ * 0.92, 0.044, zc + py_ * 1.05) for px_, py_ in poly])
        if blades: self.blades(x, y, 2.6, blades)

    def blades(self, x, y, z, dirs):
        """Two green street-name blades crossing on top of a post, each parallel to its street."""
        B = self.B
        for k, (dx, dy) in enumerate(dirs[:2]):
            F = Frame(x, y, dx, dy); zz = z + 0.24 * k
            B.fbox("st_galv", F, -0.03, 0.03, -0.03, 0.03, zz - 0.02, zz + 0.24)
            self.vquad("st_blade", F, -0.46, 0.46, 0.008, zz, zz + 0.2)
            self.vquad("st_blade", F, -0.46, 0.46, -0.008, zz, zz + 0.2, back=True)
        B.box("st_galv", x - 0.025, x + 0.025, y - 0.025, y + 0.025, z - 0.3, z + 0.5)

    def traffic_control(self):
        B = self.B
        for nid, J in self.J.items():
            arms = J["arms"]; main = max(arms, key=lambda a: a["W"]); md = main["dir"]
            named = False
            for a in arms:
                if "cw_pts" not in a and "stop_xy" not in a: continue
                din = (-a["dir"][0], -a["dir"][1]); rx, ry = din[1], -din[0]
                along_main = abs(din[0] * md[0] + din[1] * md[1]) > 0.7
                lit = 2 if along_main else 0
                if a["control"] == "signal":
                    # far-side mast arm: across the junction on the right-hand curb, arm reaching back over the inbound lanes
                    opp = [b for b in arms if b is not a and (b["dir"][0] * din[0] + b["dir"][1] * din[1]) > 0.7 and "cw_pts" in b]
                    if opp:
                        b = opp[0]; cx, cy = b["cw_pts"][3]; tx_, ty_ = b["cw_pts"][2]
                        sgn = 1 if (tx_ * b["dir"][0] + ty_ * b["dir"][1]) > 0 else -1
                        cx, cy = cx + b["dir"][0] * 2.4, cy + b["dir"][1] * 2.4
                    else:
                        cx, cy = J["x"], J["y"]
                    dcurb = ray_to_curb(cx, cy, rx, ry)
                    if dcurb < 16:
                        px_, py_ = cx + rx * (dcurb + 0.75), cy + ry * (dcurb + 0.75)
                        for sh in (0.0, 1.2, -1.2, 2.4, -2.4):              # slide along the curb clear of lamps / hydrants
                            if self.occ.free(px_ + din[0] * sh, py_ + din[1] * sh, 0.7): px_, py_ = px_ + din[0] * sh, py_ + din[1] * sh; break
                        if (self.sidewalk_at(px_, py_) or not is_road(px_, py_)) and self.occ.free(px_, py_, 0.7):
                            L = min(11.0, dcurb + 0.75 - 0.6)
                            heads = [0.45, 0.85] if L > 6 else [0.8]
                            self.mast(px_, py_, -rx, -ry, L, heads, a["dir"][0], a["dir"][1], lit)
                            self.occ.add(px_, py_, 0.8)
                    # near-side post head on the right corner + ped signals at both crosswalk ends
                if "cw_pts" in a and a["xwalk"] and J["signal"]:
                    (lx, ly), (rx2, ry2), (tx_, ty_), (cx, cy) = a["cw_pts"]
                    walk = not along_main
                    for (ex, ey, ox, oy) in ((lx, ly, lx - cx, ly - cy), (rx2, ry2, rx2 - cx, ry2 - cy)):
                        ol = math.hypot(ox, oy) or 1; ox, oy = ox / ol, oy / ol
                        # post sits behind the curb, on the junction side of the crosswalk
                        bx, by = ex + ox * 0.75 - a["dir"][0] * 1.9, ey + oy * 0.75 - a["dir"][1] * 1.9
                        if not ok_zone(bx, by) or is_road(bx, by) or not self.occ.free(bx, by, 0.5): continue
                        self.ped_post(bx, by, -ox, -oy, walk)
                        self.tactile(ex, ey, ox, oy, tx_, ty_)
                elif "cw_pts" in a and a["xwalk"]:
                    (lx, ly), (rx2, ry2), (tx_, ty_), (cx, cy) = a["cw_pts"]
                    for (ex, ey) in ((lx, ly), (rx2, ry2)):
                        ox, oy = ex - cx, ey - cy; ol = math.hypot(ox, oy) or 1
                        self.tactile(ex, ey, ox / ol, oy / ol, tx_, ty_)
                if a["control"] == "stop" and "stop_xy" in a:
                    x2, y2, dx_, dy_, rr = a["stop_xy"]
                    px_, py_ = x2 + dy_ * (rr + 0.6) - dx_ * 0.3, y2 - dx_ * (rr + 0.6) - dy_ * 0.3
                    if ok_zone(px_, py_) and not is_road(px_, py_) and self.occ.free(px_, py_, 0.3):
                        bl = None
                        if not named:
                            others = [b for b in arms if abs(b["dir"][0] * a["dir"][0] + b["dir"][1] * a["dir"][1]) < 0.7]
                            if others: bl = [a["dir"], others[0]["dir"]]; named = True
                        self.stop_sign(px_, py_, -dx_, -dy_, bl)
            if not named:                                                        # street-name blades on their own post at one corner
                a = arms[0]
                if "cw_pts" in a:
                    (lx, ly), _, _, (cx, cy) = a["cw_pts"]; ox, oy = lx - cx, ly - cy; ol = math.hypot(ox, oy) or 1
                    px_, py_ = lx + ox / ol * 0.9 - a["dir"][0] * 1.0, ly + oy / ol * 0.9 - a["dir"][1] * 1.0
                    others = [b for b in arms if abs(b["dir"][0] * a["dir"][0] + b["dir"][1] * a["dir"][1]) < 0.7]
                    if others and ok_zone(px_, py_) and not is_road(px_, py_) and self.occ.free(px_, py_, 0.4):
                        self.sign_post(px_, py_, 2.6); self.blades(px_, py_, 2.6, [a["dir"], others[0]["dir"]])

    def tactile(self, ex, ey, ox, oy, tx, ty):
        """Yellow detectable-warning pad at the back of the curb at a crosswalk end."""
        cx, cy = ex + ox * 0.55, ey + oy * 0.55
        if not ok_zone(cx, cy) or is_road(cx, cy): return
        nx, ny = ox, oy
        pts = [(cx - nx * 0.3 - tx * 0.75, cy - ny * 0.3 - ty * 0.75, 0.157), (cx + nx * 0.3 - tx * 0.75, cy + ny * 0.3 - ty * 0.75, 0.157),
               (cx + nx * 0.3 + tx * 0.75, cy + ny * 0.3 + ty * 0.75, 0.157), (cx - nx * 0.3 + tx * 0.75, cy - ny * 0.3 + ty * 0.75, 0.157)]
        if (pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[1][1] - pts[0][1]) * (pts[2][0] - pts[0][0]) < 0: pts = pts[::-1]
        self.B.poly("st_tactile", pts)
        self.B.poly("st_conc", [(p[0], p[1], 0.1565) for p in [
            (cx - nx * 0.42 - tx * 0.9, cy - ny * 0.42 - ty * 0.9), (cx + nx * 0.42 - tx * 0.9, cy + ny * 0.42 - ty * 0.9),
            (cx + nx * 0.42 + tx * 0.9, cy + ny * 0.42 + ty * 0.9), (cx - nx * 0.42 + tx * 0.9, cy - ny * 0.42 + ty * 0.9)]][::(1 if pts[0][2] else 1)])

    # ---------------------------------------------------------------- sidewalk props
    def curb_spot(self, e, s, side, back):
        """Point `back` metres behind the curb on `side` of edge e at arclength s, plus the curb-parallel and outward axes."""
        x, y, tx, ty, hw = e.at(s); nx, ny = -ty * side, tx * side
        if not ok_zone(x, y): return None
        d = ray_to_curb(x, y, nx, ny)
        if d > 16: return None
        return (x + nx * (d + back), y + ny * (d + back), tx, ty, nx, ny, d)

    def sidewalk_props(self):
        rnd = self.rnd; B = self.B
        near = lambda x, y: math.hypot(x + 150, y + 300) < 700
        for e in self.E:
            if e.s1 - e.s0 < 12: continue
            art = e.W >= 11.5
            for side in (1, -1):
                s = e.s0 + rnd.uniform(4, 14)
                while s < e.s1 - 4:
                    sp = self.curb_spot(e, s, side, 0.55)
                    step = rnd.uniform(22, 34)
                    if sp:
                        x, y, tx, ty, nx, ny, d = sp
                        shop = self.in_shop(x, y)
                        if self.sidewalk_at(x, y) and self.clear_of_buildings(x, y, 1.6) and self.occ.free(x, y, 0.7) and near(x, y):
                            u = rnd.random()
                            if shop or art:
                                if u < 0.3: self.pay_station(x, y, -nx, -ny)
                                elif u < 0.55: self.reg_sign(x, y, -nx, -ny, 2 if rnd.random() < 0.4 else 1)
                                elif u < 0.8:
                                    bx, by = x + nx * 0.5, y + ny * 0.5
                                    if self.sidewalk_at(bx + nx * 0.6, by + ny * 0.6) and self.clear_of_buildings(bx, by, 2.2): self.rack_group(bx, by, tx, ty, nx, ny, rnd.randint(2, 4))
                                else:
                                    if shop: self.newsbox_group(x + nx * 0.1, y + ny * 0.1, tx, ty, -nx, -ny, rnd.randint(2, 4))
                                    else: self.reg_sign(x, y, -nx, -ny, 1)
                            else:
                                if u < 0.7: self.reg_sign(x, y, -nx, -ny, 1 if rnd.random() < 0.7 else 2)
                                elif u < 0.8 and math.hypot(x + 50, y + 150) < 350:
                                    bx, by = x + nx * 0.5, y + ny * 0.5
                                    if self.sidewalk_at(bx + nx * 0.6, by + ny * 0.6) and self.clear_of_buildings(bx, by, 2.2): self.rack_group(bx, by, tx, ty, nx, ny, 2)
                    s += step
        self.bus_shelters(); self.bluebikes(); self.tree_grates(); self.bollards()

    def pay_station(self, x, y, fx, fy):
        B = self.B; F = ffr(x, y, fx, fy)
        B.fbox("st_conc", F, -0.25, 0.25, -0.2, 0.2, 0.1, 0.2)
        B.fbox("st_meter", F, -0.17, 0.17, -0.12, 0.12, 0.2, 1.45)
        B.fbox("st_meter", F, -0.2, 0.2, -0.15, 0.15, 1.45, 1.52)
        self.vquad("st_screen", F, -0.1, 0.1, 0.122, 1.12, 1.3)
        self.vquad("st_reg", F, -0.12, 0.12, 0.122, 0.7, 1.0)
        B.hexa("st_screen", [F.p(-0.2, -0.15, 1.52), F.p(0.2, -0.15, 1.52), F.p(0.2, 0.15, 1.52), F.p(-0.2, 0.15, 1.52),
                              F.p(-0.2, -0.15, 1.62), F.p(0.2, -0.15, 1.62), F.p(0.2, 0.15, 1.52 + 0.02), F.p(-0.2, 0.15, 1.52 + 0.02)])   # solar panel
        self.sign_post(x - fx * 0.05 + fy * 0.0, y - fy * 0.05, 1.55) if False else None
        self.occ.add(x, y, 0.5)

    def reg_sign(self, x, y, fx, fy, n=1):
        """Parking regulation sign(s) on a galvanised post, face turned to oncoming traffic (perpendicular to the curb)."""
        self.sign_post(x, y, 2.1 + 0.5 * n)
        F = Frame(x, y, fx, fy)                                                  # face along the curb
        for k in range(n):
            z0 = 1.75 + 0.5 * k
            self.B.fbox("st_galv", F, -0.155, 0.155, 0.026, 0.032, z0, z0 + 0.46)
            self.vquad("st_reg", F, -0.15, 0.15, 0.034, z0, z0 + 0.45)

    def rack_group(self, x, y, tx, ty, nx, ny, n):
        """Cambridge inverted-U racks perpendicular to the curb, 0.95 m apart."""
        B = self.B
        for k in range(n):
            o = (k - (n - 1) / 2) * 0.95; cx, cy = x + tx * o, y + ty * o
            if not self.occ.free(cx, cy, 0.4): continue
            p = lambda a, z: (cx + nx * a, cy + ny * a, z)
            pts = [p(-0.33, 0.15), p(-0.33, 0.78), p(-0.26, 0.9), p(0.26, 0.9), p(0.33, 0.78), p(0.33, 0.15)]
            for a_, b_ in zip(pts, pts[1:]): B.pipe("st_rack", a_, b_, 0.025, seg=8)
            self.occ.add(cx, cy, 0.45)

    def newsbox_group(self, x, y, tx, ty, fx, fy, n):
        B = self.B; rnd = self.rnd
        for k in range(n):
            o = (k - (n - 1) / 2) * 0.55; cx, cy = x + tx * o, y + ty * o
            if not self.sidewalk_at(cx, cy) or not self.occ.free(cx, cy, 0.3): continue
            F = ffr(cx, cy, fx, fy); m = rnd.choice(["st_newsbox", "st_newsbox2", "st_newsbox3", "st_meter", "st_signw"])
            for (a, b) in ((-0.2, -0.17), (0.17, 0.2)):
                B.fbox("st_rack", F, a, b, -0.18, -0.15, 0.15, 0.45); B.fbox("st_rack", F, a, b, 0.15, 0.18, 0.15, 0.45)
            B.fbox(m, F, -0.25, 0.25, -0.22, 0.22, 0.45, 1.1)
            B.fbox(m, F, -0.26, 0.26, -0.24, 0.22, 1.1, 1.16)
            B.fbox("st_glass", F, -0.19, 0.19, 0.22, 0.23, 0.75, 1.05)
            B.fbox("st_meter", F, 0.12, 0.22, 0.22, 0.26, 1.05, 1.15)
            self.occ.add(cx, cy, 0.3)

    def bus_shelters(self):
        """MBTA shelters on the arterials around the Square: steel frame, glass back + one glass end, backlit ad panel, bench."""
        rnd = random.Random(77); done = []
        for e in self.E:
            if e.W < 11.0 or e.s1 - e.s0 < 30: continue
            for side in (1, -1):
                s = e.s0 + 15
                while s < e.s1 - 12:
                    sp = self.curb_spot(e, s, side, 0.0)
                    s += 9.0
                    if not sp: continue
                    x, y, tx, ty, nx, ny, d = sp
                    if math.hypot(x + 200, y + 330) > 420 or any(math.hypot(x - a, y - b) < 160 for a, b in done): continue
                    ok = all(self.sidewalk_at(x + nx * dd + tx * ss, y + ny * dd + ty * ss) for dd in (0.8, 2.0, 3.0) for ss in (-2.5, 0, 2.5))
                    ok = ok and self.clear_of_buildings(x + nx * 2.4, y + ny * 2.4, 1.2) and all(self.occ.free(x + nx * 1.6 + tx * ss, y + ny * 1.6 + ty * ss, 1.1) for ss in (-1.8, 0, 1.8))
                    if not ok: continue
                    self.shelter(x + nx * 1.6, y + ny * 1.6, tx, ty, nx, ny); done.append((x, y))
                    self.bus_flag(x + nx * 0.5 + tx * 4.0, y + ny * 0.5 + ty * 4.0, -nx, -ny)
                    s += 150
        print("STREET bus shelters", done)

    def shelter(self, x, y, tx, ty, nx, ny):
        B = self.B; F = Frame(x, y, -tx, -ty)            # d axis = +n (away from the road)... Frame normal = (t.y,-t.x)
        F = ffr(x, y, -nx, -ny)                           # +d faces the road
        L, D, H = 4.6, 1.5, 2.55
        for s_ in (-L / 2, L / 2):
            for d_ in (-D / 2, D / 2):
                B.fbox("st_frame", F, s_ - 0.04, s_ + 0.04, d_ - 0.04, d_ + 0.04, 0.15, H)
        B.fbox("st_frame", F, -0.04, 0.04, -D / 2 - 0.04, -D / 2 + 0.04, 0.15, H)
        B.hexa("st_frame", [F.p(-L / 2 - 0.2, -D / 2 - 0.15, H), F.p(L / 2 + 0.2, -D / 2 - 0.15, H), F.p(L / 2 + 0.2, D / 2 + 0.25, H + 0.12), F.p(-L / 2 - 0.2, D / 2 + 0.25, H + 0.12),
                            F.p(-L / 2 - 0.2, -D / 2 - 0.15, H + 0.12), F.p(L / 2 + 0.2, -D / 2 - 0.15, H + 0.12), F.p(L / 2 + 0.2, D / 2 + 0.25, H + 0.22), F.p(-L / 2 - 0.2, D / 2 + 0.25, H + 0.22)][::1])
        B.fbox("st_glass", F, -L / 2, L / 2, -D / 2 - 0.01, -D / 2 + 0.01, 0.3, H - 0.15)                  # back glazing
        B.fbox("st_frame", F, -L / 2, L / 2, -D / 2 - 0.02, -D / 2 + 0.02, 0.25, 0.32)
        B.fbox("st_glass", F, L / 2 - 0.01, L / 2 + 0.01, -D / 2, D / 2 - 0.3, 0.3, H - 0.15)              # glass end
        B.fbox("st_frame", F, -L / 2 - 0.13, -L / 2 + 0.13, -D / 2, D / 2 - 0.1, 0.15, 2.2)               # ad light box
        Fe = ffr(*F.p(-L / 2, 0, 0)[:2], -F.t[0], -F.t[1])
        self.vquad("st_ad", Fe, -0.55 + 0.05, 0.55 - 0.05, 0.135, 0.35, 2.05)
        Fi = ffr(*F.p(-L / 2, 0, 0)[:2], F.t[0], F.t[1])
        self.vquad("st_ad", Fi, -0.5, 0.5, 0.135, 0.35, 2.05)
        B.fbox("st_galv", F, -1.3, 1.3, -D / 2 + 0.05, -D / 2 + 0.45, 0.44, 0.48)                          # bench
        for s_ in (-1.1, 1.1): B.fbox("st_frame", F, s_ - 0.03, s_ + 0.03, -D / 2 + 0.1, -D / 2 + 0.4, 0.15, 0.44)
        self.occ.add(x, y, 2.4)

    def bus_flag(self, x, y, fx, fy):
        self.sign_post(x, y, 2.9)
        F = Frame(x, y, fx, fy)
        self.B.fbox("st_galv", F, -0.2, 0.2, 0.026, 0.032, 2.1, 2.85)
        self.vquad("st_busflag", F, -0.19, 0.19, 0.034, 2.12, 2.84)
        self.vquad("st_busflag", F, -0.19, 0.19, 0.024, 2.12, 2.84, back=True)

    def bluebikes(self):
        """One Bluebikes station in the parking lane of Mass Ave by the Square: kiosk + docks + a few bikes, flex posts."""
        best = None
        for e in self.E:
            if e.W < 13 or e.s1 - e.s0 < 22: continue
            for side in (1, -1):
                for k in range(int((e.s1 - e.s0 - 20) / 4)):
                    s = e.s0 + 10 + 4 * k; x, y, tx, ty, hw = e.at(s)
                    dd = math.hypot(x + 265, y + 235)
                    if dd < 140 and (best is None or dd < best[0]):
                        best = (dd, e, s, side)
        if not best: return
        _, e, s, side = best; B = self.B; rnd = random.Random(5)
        x, y, tx, ty, hw = e.at(s); nx, ny = -ty * side, tx * side
        d = ray_to_curb(x, y, nx, ny); cx, cy = x + nx * (d - 1.3), y + ny * (d - 1.3)
        F = ffr(cx, cy, -nx, -ny)                                                # +d faces the travel lane
        n = 11
        B.fbox("st_meter", F, -n * 0.4 - 1.0, n * 0.4 + 0.6, -0.55, 0.15, 0.0, 0.06)                  # base plates
        for k in range(n):
            s_ = -n * 0.4 + 0.4 + k * 0.8
            B.fbox("st_bikeblue", F, s_ - 0.09, s_ + 0.09, -0.45, -0.25, 0.06, 0.9)                      # dock
            B.fbox("st_meter", F, s_ - 0.06, s_ + 0.06, -0.25, -0.2, 0.55, 0.75)
            if rnd.random() < 0.7: self.bike(F, s_, rnd)
        B.fbox("st_bikeblue", F, -n * 0.4 - 0.9, -n * 0.4 - 0.3, -0.45, -0.1, 0.06, 2.1)                   # kiosk with map panel
        B.hexa("st_screen", [F.p(-n * 0.4 - 1.0, -0.5, 2.1), F.p(-n * 0.4 - 0.2, -0.5, 2.1), F.p(-n * 0.4 - 0.2, 0.1, 2.25), F.p(-n * 0.4 - 1.0, 0.1, 2.25),
                              F.p(-n * 0.4 - 1.0, -0.5, 2.14), F.p(-n * 0.4 - 0.2, -0.5, 2.14), F.p(-n * 0.4 - 0.2, 0.1, 2.29), F.p(-n * 0.4 - 1.0, 0.1, 2.29)])
        self.vquad("st_ad", F, -n * 0.4 - 0.85, -n * 0.4 - 0.35, -0.095, 0.9, 1.9)
        for s_ in (-n * 0.4 - 2.5, n * 0.4 + 2.0):                                                        # white flex posts
            p = F.p(s_, 0.4, 0)
            B.cyl("st_signw", p[0], p[1], 0.05, 0.0, 0.9, seg=8)
            B.cyl("st_sigborder", p[0], p[1], 0.052, 0.7, 0.78, seg=8)
        print("STREET bluebikes at", round(cx, 1), round(cy, 1))

    def bike(self, F, s_, rnd):
        """Bluebikes bike docked nose-in: two wheels, step-through frame, front basket, fenders."""
        B = self.B
        def P(a, d, z): return F.p(s_ + a, d, z)
        for (d0, ) in ((-0.15,), (1.1,)):
            zc = 0.36; r = 0.33
            for i in range(14):
                a0, a1 = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14
                B.pipe("st_tire", P(0, d0 + r * math.cos(a0), zc + r * math.sin(a0)), P(0, d0 + r * math.cos(a1), zc + r * math.sin(a1)), 0.025, seg=5)
            B.pipe("st_galv", P(-0.04, d0, zc), P(0.04, d0, zc), 0.03, seg=6)
        pts = [P(0, -0.15, 0.36), P(0, 0.05, 0.85), P(0, 0.55, 0.45), P(0, 0.95, 0.75), P(0, 1.1, 0.36)]
        for a_, b_ in zip(pts, pts[1:]): B.pipe("st_bikeblue", a_, b_, 0.032, seg=6)
        B.pipe("st_bikeblue", P(0, 0.95, 0.75), P(0, 0.9, 1.0), 0.03, seg=6)
        B.pipe("st_rack", P(-0.28, 0.9, 1.02), P(0.28, 0.9, 1.02), 0.018, seg=6)                       # handlebar
        B.pipe("st_bikeblue", P(0, 0.55, 0.45), P(0, 0.45, 0.88), 0.03, seg=6)
        B.fbox("st_tire", F, s_ - 0.09, s_ + 0.09, 0.32, 0.58, 0.88, 0.95)                               # saddle
        B.fbox("st_bikeblue", F, s_ - 0.2, s_ + 0.2, -0.45, -0.05, 0.75, 0.95)                           # front basket / carrier

    def tree_grates(self):
        """Cast-iron grates over the small tree wells of the commercial streets (radial slots, mulch showing through)."""
        n = 0
        for (P, tag) in self.wells.items:
            xs = [p[0] for p in P]; ys = [p[1] for p in P]; cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
            A = abs(sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))) / 2
            if A > 9 or A < 0.8 or not ok_zone(cx, cy) or not (self.in_shop(cx, cy) or math.hypot(cx + 150, cy + 330) < 260): continue
            loops = [[Vector((p[0], p[1], 0.152)) for p in P]]
            try: tris = mgeo.tessellate_polygon(loops)
            except Exception: continue
            flat = loops[0]
            for t in tris:
                pts = [tuple(flat[i]) for i in t]
                self.B.poly("st_treegrate", pts[::-1] if False else pts, [(p[0] - cx, p[1] - cy) for p in pts])
            n += 1
        print("STREET tree grates", n)

    def bollards(self):
        """Black cast-iron bollards along the plaza edges of Harvard Square where they meet the carriageway."""
        B = self.B; n = 0
        for r in self.SITE["plazas"]:
            P = r["p"]; xs = [p[0] for p in P]; ys = [p[1] for p in P]
            if not ok_zone(sum(xs) / len(xs), sum(ys) / len(ys)) or not self.in_shop(sum(xs) / len(xs), sum(ys) / len(ys)): continue
            acc = 0.0
            for i in range(len(P)):
                a, b = P[i], P[(i + 1) % len(P)]; L = math.hypot(b[0] - a[0], b[1] - a[1])
                if L < 1e-3: continue
                tx, ty = (b[0] - a[0]) / L, (b[1] - a[1]) / L; s = 2.0 - acc
                while s < L:
                    x, y = a[0] + tx * s, a[1] + ty * s
                    for sg in (1, -1):
                        nx, ny = -ty * sg, tx * sg
                        if is_road(x + nx * 0.9, y + ny * 0.9) and not is_road(x - nx * 0.45, y - ny * 0.45):
                            bx, by = x - nx * 0.45, y - ny * 0.45
                            if self.occ.free(bx, by, 0.4):
                                B.cyl("st_bollard", bx, by, 0.11, 0.0, 0.85, seg=12); B.cyl("st_bollard", bx, by, 0.13, 0.85, 0.92, seg=12, r_top=0.06)
                                B.cyl("st_bollard", bx, by, 0.135, 0.15, 0.3, seg=12); self.occ.add(bx, by, 0.3); n += 1
                            break
                    s += 2.2
                acc = (acc + L) % 2.2
        print("STREET bollards", n)

    # ---------------------------------------------------------------- Harvard Square
    def square(self):
        """The 1928 Harvard Square kiosk (Out of Town News) and the round glass MBTA elevator headhouse, replacing the
        generic extrusions of their GIS footprints."""
        import sc_site
        for r in self.SITE["buildings"]:
            bid = r.get("BldgID")
            if bid not in ("357-1", "999-878"): continue
            if sc_site.LMK and getattr(sc_site.LMK, "handles", lambda b: False)(bid): continue
            P = r["p"]; self.erase(P, 0.7, 9.0)
            if bid == "357-1": self.kiosk(P)
            else: self.headhouse(P)

    def erase(self, P, margin, zmax):
        """Delete already-built faces standing on a footprint (generic context building) - keeps the ground slabs."""
        xs = [p[0] for p in P]; ys = [p[1] for p in P]; cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        Q = [(cx + (p[0] - cx) * (1 + margin / max(math.hypot(p[0] - cx, p[1] - cy), 1e-3)), cy + (p[1] - cy) * (1 + margin / max(math.hypot(p[0] - cx, p[1] - cy), 1e-3))) for p in P]
        for k, bm in self.B.bm.items():
            if k.startswith("st_"): continue
            qx0, qx1, qy0, qy1 = min(q[0] for q in Q), max(q[0] for q in Q), min(q[1] for q in Q), max(q[1] for q in Q)
            kill = [f for f in bm.faces if all(qx0 < v.co.x < qx1 and qy0 < v.co.y < qy1 for v in f.verts) and max(v.co.z for v in f.verts) > 0.25 and max(v.co.z for v in f.verts) < zmax and all(_pip(v.co.x, v.co.y, Q) for v in f.verts)]
            if kill: bmesh.ops.delete(bm, geom=kill, context="FACES")

    def kiosk(self, P):
        B = self.B
        # oriented rectangle of the rounded footprint
        best = None
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 2: continue
            ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            s_ = [p[0] * ux + p[1] * uy for p in P]; t_ = [-p[0] * uy + p[1] * ux for p in P]
            A = (max(s_) - min(s_)) * (max(t_) - min(t_))
            if best is None or A < best[0]: best = (A, ux, uy, min(s_), max(s_), min(t_), max(t_))
        _, ux, uy, s0, s1, t0, t1 = best
        cs, ct = (s0 + s1) / 2, (t0 + t1) / 2; cx, cy = cs * ux - ct * uy, cs * uy + ct * ux
        Lh, Wh = (s1 - s0) / 2 - 0.3, (t1 - t0) / 2 - 0.3
        rr = 1.4                                                                       # rounded ends
        def ring(ex, ey, z, n=6):
            pts = []
            for (qx, qy, a0) in ((Lh - rr, Wh - rr, 0), (-(Lh - rr), Wh - rr, 90), (-(Lh - rr), -(Wh - rr), 180), (Lh - rr, -(Wh - rr), 270)):
                for k in range(n + 1):
                    a = math.radians(a0 + 90 * k / n); lx, ly = qx + (rr + ex) * math.cos(a), qy + (rr + ey) * math.sin(a)
                    pts.append((cx + lx * ux - ly * uy, cy + lx * uy + ly * ux, z))
            return pts
        def band(m, e0, z0, z1):
            R0 = ring(e0, e0, z0); R1 = ring(e0, e0, z1)
            for i in range(len(R0)):
                j = (i + 1) % len(R0); B.poly(m, [R0[i], R0[j], R1[j], R1[i]])
        band("g_curb", 0.05, 0.12, 0.65)                                                  # granite base
        B.poly("g_curb", ring(0.05, 0.05, 0.65))
        R0 = ring(0.0, 0.0, 0.65); R1 = ring(0.0, 0.0, 3.0)
        for i in range(len(R0)):                                                          # glazed bays between copper-clad mullions
            j = (i + 1) % len(R0)
            B.poly("glass" if "glass" in B.bm or True else "c_glass", [R0[i], R0[j], R1[j], R1[i]])
            if i % 2 == 0:
                B.beam("st_copper", (R0[i][0], R0[i][1], 1.8), (R1[i][0], R1[i][1], 1.8), 0.12, 2.35, up=(0, 0, 1)) if False else B.cyl("st_copper", R0[i][0], R0[i][1], 0.07, 0.65, 3.0, seg=6)
        band("st_copper", 0.0, 1.0, 1.05); band("st_stone", 0.06, 3.0, 3.45)               # transom bar, stone frieze
        band("st_copper", 0.75, 3.45, 3.6)                                                 # eave fascia
        E0 = ring(0.75, 0.75, 3.6); E1 = ring(-Wh * 0.55, -Wh * 0.55, 4.5)                  # flared copper roof
        for i in range(len(E0)):
            j = (i + 1) % len(E0); B.poly("st_copper", [E0[i], E0[j], E1[j], E1[i]])
        B.poly("st_copper", E1)
        B.cyl("st_copper", cx, cy, 0.5, 4.5, 5.1, seg=8); B.cyl("st_copper", cx, cy, 0.62, 5.1, 5.25, seg=8, r_top=0.1)
        Fs = ffr(cx, cy, uy * 0 - uy, ux) if False else None
        print("STREET kiosk at", round(cx, 1), round(cy, 1))

    def headhouse(self, P):
        B = self.B
        xs = [p[0] for p in P]; ys = [p[1] for p in P]; cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        r = max(math.hypot(p[0] - cx, p[1] - cy) for p in P) - 0.1
        B.cyl("g_curb", cx, cy, r + 0.1, 0.1, 0.35, seg=32)
        B.cyl("st_glass", cx, cy, r, 0.35, 3.3, seg=32, cap=False)
        for k in range(12):
            a = 2 * math.pi * k / 12; B.cyl("st_frame", cx + r * math.cos(a), cy + r * math.sin(a), 0.06, 0.35, 3.3, seg=6)
        B.cyl("st_frame", cx, cy, r + 0.05, 1.05, 1.12, seg=32, cap=False)
        B.cyl("st_frame", cx, cy, r + 0.3, 3.3, 3.55, seg=32); B.cyl("st_frame", cx, cy, r + 0.3, 3.55, 4.6, seg=32, r_top=0.5)
        # MBTA "T" roundel on a mast beside the entrance
        a = 2.2; px_, py_ = cx + (r + 1.2) * math.cos(a), cy + (r + 1.2) * math.sin(a)
        B.cyl("st_pole", px_, py_, 0.06, 0.1, 3.6, seg=8)
        F = ffr(px_, py_, math.cos(a), math.sin(a))
        vdisc(B, "st_signtext", F, 0, 0.07, 3.3, 0.34, seg=24); vdisc(B, "st_rack", F, 0, 0.075, 3.3, 0.3, seg=24)
        for (a0, a1, b0, b1) in ((-0.2, 0.2, 3.42, 3.5), (-0.045, 0.045, 3.1, 3.45)):
            self.vquad("st_signtext", F, a0, a1, 0.08, b0, b1)
        print("STREET headhouse at", round(cx, 1), round(cy, 1))
