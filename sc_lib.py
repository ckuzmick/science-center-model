"""Geometry + material helpers for the Harvard Science Center model (Blender 4.x).
All geometry is authored in a building-local frame: +X = building east, +Y = building north, metres.
Every face gets UVs in metres (u along the wall / v = height) so procedural shaders can lay out
panel joints, ribs and stains at real scale.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

# ------------------------------------------------------------------ mesh builder
class Builder:
    def __init__(self):
        self.bm = {}
        self.uv = {}

    def _get(self, m):
        if m not in self.bm:
            b = bmesh.new(); self.bm[m] = b; self.uv[m] = b.loops.layers.uv.new("UVMap")
        return self.bm[m], self.uv[m]

    def poly(self, m, pts, uvs=None):
        bm, uvl = self._get(m)
        vs = [bm.verts.new(p) for p in pts]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return None
        if uvs is None:
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            if n.length < 1e-9: n = Vector((0, 0, 1))
            n.normalize()
            if abs(n.z) > 0.7:
                uvs = [(p[0], p[1]) for p in pts]
            else:
                t = Vector((-n.y, n.x, 0)); t.normalize()
                uvs = [(Vector(p).dot(t), p[2]) for p in pts]
        for l, uv in zip(f.loops, uvs): l[uvl].uv = uv
        return f

    def hexa(self, m, c):
        """c: 8 corners ordered (z-low: 00,10,11,01 ; z-high: same) counter-clockwise seen from above."""
        # eight shared vertices -> every box is a closed solid, so the Bevel modifier can chamfer its arrises
        bm, uvl = self._get(m)
        P = [tuple(p) for p in c]; V = [bm.verts.new(p) for p in P]
        for idx in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            pts = [P[i] for i in idx]
            try: f = bm.faces.new([V[i] for i in idx])
            except ValueError: continue
            n = (Vector(pts[1]) - Vector(pts[0])).cross(Vector(pts[2]) - Vector(pts[0]))
            if n.length < 1e-12: n = (Vector(pts[2]) - Vector(pts[1])).cross(Vector(pts[3]) - Vector(pts[1]))
            if n.length < 1e-12: n = Vector((0, 0, 1))
            n.normalize()
            if abs(n.z) > 0.7: uvs = [(q[0], q[1]) for q in pts]
            else:
                t = Vector((-n.y, n.x, 0)); t.normalize(); uvs = [(Vector(q).dot(t), q[2]) for q in pts]
            for l, uv in zip(f.loops, uvs): l[uvl].uv = uv

    def box(self, m, x0, x1, y0, y1, z0, z1):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        self.hexa(m, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                      (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)])

    def fbox(self, m, F, s0, s1, d0, d1, z0, z1):
        """Box in a wall frame F: s along wall, d outward (+) from the wall plane, z up."""
        if s1 < s0: s0, s1 = s1, s0
        if d1 < d0: d0, d1 = d1, d0
        if z1 < z0: z0, z1 = z1, z0
        P = F.p
        # order so that polygon is CCW seen from above: outward normal is to the right of tangent
        self.hexa(m, [P(s0, d1, z0), P(s1, d1, z0), P(s1, d0, z0), P(s0, d0, z0),
                      P(s0, d1, z1), P(s1, d1, z1), P(s1, d0, z1), P(s0, d0, z1)])

    def beam(self, m, p1, p2, w=0.4, h=0.6, up=(0, 0, 1)):
        p1, p2 = Vector(p1), Vector(p2); d = p2 - p1; L = d.length
        if L < 1e-6: return
        x = d / L; upv = Vector(up)
        y = upv.cross(x)
        if y.length < 1e-6: y = Vector((0, 1, 0)).cross(x)
        y.normalize(); z = x.cross(y)
        c = []
        for zz in (-h / 2, h / 2):
            for (xx, yy) in ((0, -w / 2), (L, -w / 2), (L, w / 2), (0, w / 2)):
                c.append(p1 + x * xx + y * yy + z * zz)
        self.hexa(m, c)

    def sweep(self, m, origin, direction, prof, w, h):
        """One closed solid swept along a bent polyline with true mitred joints (no overlapping pieces).
        prof: [(r, z), ...] in the vertical plane through `origin` along horizontal `direction`."""
        dx, dy = direction; L = math.hypot(dx, dy); dx, dy = dx / L, dy / L
        lx, ly = dy, -dx                                   # lateral (width) axis
        n = len(prof); nrm = []
        for i in range(n - 1):
            dr, dz = prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]; l = math.hypot(dr, dz)
            nrm.append((-dz / l, dr / l))
        top, bot = [], []
        for i in range(n):
            if i == 0: mr, mz = nrm[0][0] * h / 2, nrm[0][1] * h / 2
            elif i == n - 1: mr, mz = nrm[-1][0] * h / 2, nrm[-1][1] * h / 2
            else:
                ar, az = nrm[i - 1][0] + nrm[i][0], nrm[i - 1][1] + nrm[i][1]; al = math.hypot(ar, az)
                ar, az = ar / al, az / al
                c = ar * nrm[i][0] + az * nrm[i][1]         # cos(half angle)
                mr, mz = ar * h / 2 / c, az * h / 2 / c
            top.append((prof[i][0] + mr, prof[i][1] + mz)); bot.append((prof[i][0] - mr, prof[i][1] - mz))
        def P(rz, side):
            r, z = rz
            return (origin[0] + dx * r + lx * side * w / 2, origin[1] + dy * r + ly * side * w / 2, z)
        for i in range(n - 1):
            self.poly(m, [P(top[i], 1), P(top[i], -1), P(top[i + 1], -1), P(top[i + 1], 1)])
            self.poly(m, [P(bot[i], -1), P(bot[i], 1), P(bot[i + 1], 1), P(bot[i + 1], -1)])
            self.poly(m, [P(bot[i], 1), P(top[i], 1), P(top[i + 1], 1), P(bot[i + 1], 1)])
            self.poly(m, [P(top[i], -1), P(bot[i], -1), P(bot[i + 1], -1), P(top[i + 1], -1)])
        self.poly(m, [P(bot[0], 1), P(bot[0], -1), P(top[0], -1), P(top[0], 1)])
        self.poly(m, [P(top[-1], 1), P(top[-1], -1), P(bot[-1], -1), P(bot[-1], 1)])

    def prism(self, m, pts, z0, z1, cap_m=None, top=True, bottom=False):
        """Vertical prism from CCW 2D polygon."""
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            self.poly(m, [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)])
        if top: self.poly(cap_m or m, [(p[0], p[1], z1) for p in pts])
        if bottom: self.poly(cap_m or m, [(p[0], p[1], z0) for p in pts][::-1])

    def cyl(self, m, cx, cy, r, z0, z1, seg=48, r_top=None, cap=True):
        rt = r if r_top is None else r_top
        ring0 = [(cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), z0) for i in range(seg)]
        ring1 = [(cx + rt * math.cos(2 * math.pi * i / seg), cy + rt * math.sin(2 * math.pi * i / seg), z1) for i in range(seg)]
        per = 2 * math.pi * r
        for i in range(seg):
            j = (i + 1) % seg
            u0, u1 = per * i / seg, per * (i + 1) / seg
            self.poly(m, [ring0[i], ring0[j], ring1[j], ring1[i]], [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
        if cap: self.poly(m, ring1)

    def pipe(self, m, p1, p2, r, seg=12):
        """Round member between two points (ducts, pipe runs, rails)."""
        p1, p2 = Vector(p1), Vector(p2); d = p2 - p1; L = d.length
        if L < 1e-6: return
        x = d / L; y = x.orthogonal().normalized(); z = x.cross(y)
        ring = [(y * math.cos(2 * math.pi * i / seg) + z * math.sin(2 * math.pi * i / seg)) * r for i in range(seg)]
        for i in range(seg):
            j = (i + 1) % seg
            self.poly(m, [tuple(p1 + ring[i]), tuple(p1 + ring[j]), tuple(p2 + ring[j]), tuple(p2 + ring[i])])
        self.poly(m, [tuple(p1 + q) for q in ring][::-1]); self.poly(m, [tuple(p2 + q) for q in ring])

    def finish(self, mats, collection, bevel=None, smooth=(), weld=()):
        objs = {}
        for k, bm in self.bm.items():
            if k in weld:      # merge duplicate vertices so each member is one watertight solid, then orient outward
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            if k in weld:
                for e in bm.edges: e.smooth = False        # every edge hard: no shading blended across mitres
                for f in bm.faces: f.smooth = False
            me = bpy.data.meshes.new("SC_" + k); bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new("SC_" + k, me)
            if k not in mats:                                    # a module referenced a material it never defined: neutral stand-in
                print("MISSING MATERIAL", k); mats[k] = mat_flat("missing_" + k, (0.45, 0.43, 0.40))
            ob.data.materials.append(mats[k]); collection.objects.link(ob)
            if k in smooth:
                for p in me.polygons: p.use_smooth = True
            if bevel and k in bevel:
                md = ob.modifiers.new("Bevel", "BEVEL"); md.width = bevel[k]; md.segments = 2
                md.limit_method = "ANGLE"; md.angle_limit = math.radians(50); md.harden_normals = False
                md.use_clamp_overlap = True
                for p_ in me.polygons: p_.use_smooth = True
                try:
                    me.set_sharp_from_angle(angle=math.radians(40))      # smooth only across the chamfer facets
                except Exception: pass
            objs[k] = ob
        return objs


class Frame:
    """Wall frame: origin (x,y), unit tangent; outward normal is to the right of the tangent."""
    def __init__(self, ox, oy, tx, ty):
        L = math.hypot(tx, ty); self.o = (ox, oy); self.t = (tx / L, ty / L); self.n = (ty / L, -tx / L)

    def p(self, s, d, z):
        return (self.o[0] + self.t[0] * s + self.n[0] * d, self.o[1] + self.t[1] * s + self.n[1] * d, z)

    @staticmethod
    def between(a, b):
        return Frame(a[0], a[1], b[0] - a[0], b[1] - a[1]), math.hypot(b[0] - a[0], b[1] - a[1])


def rect_frames(x0, x1, y0, y1):
    """CCW frames of a rectangle keyed by side letter."""
    return {"S": (Frame(x0, y0, 1, 0), x1 - x0), "E": (Frame(x1, y0, 0, 1), y1 - y0),
            "N": (Frame(x1, y1, -1, 0), x1 - x0), "W": (Frame(x0, y1, 0, -1), y1 - y0)}


# ------------------------------------------------------------------ materials
def _nt(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out

class NB:
    """Tiny node-building helper."""
    def __init__(self, nt): self.nt = nt
    def n(self, typ, **kw):
        node = self.nt.nodes.new(typ)
        for k, v in kw.items():
            if hasattr(node, k): setattr(node, k, v)
            else: node.inputs[k].default_value = v
        return node
    def link(self, a, b): self.nt.links.new(a, b)
    def math(self, op, a, b=None, clamp=False):
        if op == "SMOOTHSTEP":          # math("SMOOTHSTEP", lo, hi, value) -> smoothstep via Map Range
            mr = self.nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
            mr.inputs["From Min"].default_value = a; mr.inputs["From Max"].default_value = b
            self.link(clamp, mr.inputs["Value"]); return mr.outputs["Result"]
        n = self.nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: self.link(v, n.inputs[i])
        return n.outputs[0]
    def mixc(self, fac, a, b, blend="MIX"):
        n = self.nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = blend
        for sock, v in ((n.inputs[0], fac), (n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, (int, float)): sock.default_value = v
            elif isinstance(v, tuple): sock.default_value = (*v, 1) if len(v) == 3 else v
            else: self.link(v, sock)
        return n.outputs[2]
    def uv(self):
        n = self.nt.nodes.new("ShaderNodeUVMap"); n.uv_map = "UVMap"
        s = self.nt.nodes.new("ShaderNodeSeparateXYZ"); self.link(n.outputs[0], s.inputs[0])
        return n.outputs[0], s.outputs[0], s.outputs[1]
    def obj(self):
        n = self.nt.nodes.new("ShaderNodeTexCoord"); return n.outputs["Object"]
    def noise(self, vec, scale, detail=6, rough=0.55, sx=1, sy=1, sz=1):
        mp = self.nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (sx, sy, sz)
        self.link(vec, mp.inputs[0])
        n = self.nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        self.link(mp.outputs[0], n.inputs["Vector"]); return n.outputs["Fac"]
    def joints(self, coord, spacing, width, offset=0.0):
        """1 inside a joint line, 0 elsewhere (lines every `spacing` metres along coord)."""
        a = self.math("ADD", coord, offset)
        f = self.math("FRACT", self.math("DIVIDE", a, spacing))
        dist = self.math("MULTIPLY", self.math("ABSOLUTE", self.math("SUBTRACT", f, 0.5)), spacing)
        return self.math("LESS_THAN", dist, width / 2)   # line at fract==0.5
    def ramp(self, fac, stops):
        n = self.nt.nodes.new("ShaderNodeValToRGB")
        el = n.color_ramp.elements
        el[0].position, el[0].color = stops[0][0], (*stops[0][1], 1)
        el[1].position, el[1].color = stops[-1][0], (*stops[-1][1], 1)
        for pos, col in stops[1:-1]:
            e = el.new(pos); e.color = (*col, 1)
        self.link(fac, n.inputs[0]); return n.outputs[0]


def mat_concrete(name, color, joint_u=0.0, joint_v=0.0, rough=0.82, stain=0.35, speck=0.12, joint_w=0.014):
    """Smooth sand-coloured precast: mottling, rain streaks, pin-hole bump, optional panel joints."""
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv(); ob = nb.obj()
    big = nb.noise(ob, 0.35, 5)                    # cloudy mottling
    fine = nb.noise(ob, 55.0, 4, 0.7)              # sand speckle
    streak = nb.noise(uvv, 1.0, 6, 0.6, sx=5.0, sy=0.22)   # vertical rain streaking
    col = nb.mixc(nb.math("MULTIPLY", big, 0.55), color, tuple(c * 0.72 for c in color))
    col = nb.mixc(nb.math("MULTIPLY", nb.math("SUBTRACT", fine, 0.5), speck * 4), col, (0.9, 0.86, 0.78), "OVERLAY")
    sm = nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.45, 0.8, streak), stain)
    col = nb.mixc(sm, col, tuple(c * 0.45 for c in color))
    hbump = nb.math("MULTIPLY", fine, 0.25)
    jmask = None
    if joint_u:
        jmask = nb.joints(u, joint_u, joint_w)
    if joint_v:
        jv = nb.joints(v, joint_v, joint_w)
        jmask = jv if jmask is None else nb.math("MAXIMUM", jmask, jv)
    if jmask is not None:
        col = nb.mixc(jmask, col, (0.05, 0.045, 0.04))
        hbump = nb.math("SUBTRACT", hbump, nb.math("MULTIPLY", jmask, 3.0))
    nb.link(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.004
    nb.link(hbump, bp.inputs["Height"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    return m


def mat_aggregate(name, base=(0.115, 0.085, 0.075), joint_u=1.22, joint_v=0.0, tint=(0.20, 0.13, 0.12)):
    """Dark purple-brown exposed-aggregate precast (pebble speckle + panel joints)."""
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv(); ob = nb.obj()
    vor = nb.n("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 70.0
    nb.link(ob, vor.inputs["Vector"])
    stones = nb.ramp(vor.outputs["Color"], [(0.0, tuple(c * 0.5 for c in base)), (0.5, base), (0.8, tint), (1.0, tuple(c * 1.7 for c in tint))])
    big = nb.noise(ob, 0.5, 5)
    col = nb.mixc(nb.math("MULTIPLY", big, 0.5), stones, tuple(c * 0.6 for c in base), "MIX")
    streak = nb.noise(uvv, 1.0, 5, 0.6, sx=6.0, sy=0.25)
    col = nb.mixc(nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.5, 0.85, streak), 0.35), col, (0.03, 0.025, 0.022))
    h = vor.outputs["Distance"]
    jmask = None
    if joint_u: jmask = nb.joints(u, joint_u, 0.02)
    if joint_v:
        jv = nb.joints(v, joint_v, 0.02); jmask = jv if jmask is None else nb.math("MAXIMUM", jmask, jv)
    hh = nb.math("MULTIPLY", h, 1.0)
    if jmask is not None:
        col = nb.mixc(jmask, col, (0.02, 0.018, 0.016)); hh = nb.math("SUBTRACT", hh, nb.math("MULTIPLY", jmask, 4.0))
    nb.link(col, bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.78
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.006
    nb.link(hh, bp.inputs["Height"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    return m


def mat_paint(name, color, rough=0.45, metallic=0.0, dirt=0.15):
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    ob = nb.obj(); uvv, u, v = nb.uv()
    streak = nb.noise(uvv, 1.0, 5, 0.6, sx=8.0, sy=0.3)
    col = nb.mixc(nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.5, 0.9, streak), dirt), color, tuple(c * 0.5 for c in color))
    nb.link(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = metallic
    return m


def mat_glass(name, tint=(0.62, 0.72, 0.70), reflect=1.0, dark=0.55):
    """Architectural glazing: fresnel-weighted mirror over tinted transparency (fast, no caustic noise)."""
    m, nt, out = _nt(name); nb = NB(nt)
    fres = nb.n("ShaderNodeFresnel"); fres.inputs["IOR"].default_value = 1.55
    gl = nb.n("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.015
    gl.inputs["Color"].default_value = (reflect, reflect, reflect, 1)
    tr = nb.n("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (tint[0] * dark, tint[1] * dark, tint[2] * dark, 1)
    # slight waviness of the float glass so reflections are not perfectly flat
    ob = nb.obj(); wav = nb.noise(ob, 0.45, 2)
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.012; bp.inputs["Strength"].default_value = 0.25
    nb.link(wav, bp.inputs["Height"])
    # every pane sits at a slightly different angle in its frame: per-cell random tilt added to the bumped normal
    vor = nb.n("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 0.7; nb.link(ob, vor.inputs["Vector"])
    vm = nb.n("ShaderNodeVectorMath"); vm.operation = "SUBTRACT"; nb.link(vor.outputs["Color"], vm.inputs[0]); vm.inputs[1].default_value = (0.5, 0.5, 0.5)
    vs = nb.n("ShaderNodeVectorMath"); vs.operation = "SCALE"; nb.link(vm.outputs[0], vs.inputs[0]); vs.inputs["Scale"].default_value = 0.03
    va = nb.n("ShaderNodeVectorMath"); va.operation = "ADD"; nb.link(bp.outputs[0], va.inputs[0]); nb.link(vs.outputs[0], va.inputs[1])
    vn = nb.n("ShaderNodeVectorMath"); vn.operation = "NORMALIZE"; nb.link(va.outputs[0], vn.inputs[0])
    nb.link(vn.outputs[0], gl.inputs["Normal"]); nb.link(vn.outputs[0], fres.inputs["Normal"])
    boost = nb.math("ADD", nb.math("MULTIPLY", fres.outputs[0], 1.6), 0.05, clamp=True)
    mix = nb.n("ShaderNodeMixShader"); nb.link(boost, mix.inputs[0])
    nb.link(tr.outputs[0], mix.inputs[1]); nb.link(gl.outputs[0], mix.inputs[2])
    nb.link(mix.outputs[0], out.inputs[0])
    return m


def mat_channel_glass(name, color=(0.62, 0.78, 0.78), rib=0.262):
    """Cast-glass channel (U-profile) wall: translucent pale blue-green with vertical ribs."""
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv()
    f = nb.math("FRACT", nb.math("DIVIDE", u, rib))
    edge = nb.math("SMOOTHSTEP", 0.0, 0.12, nb.math("MULTIPLY", nb.math("ABSOLUTE", nb.math("SUBTRACT", f, 0.5)), -2.0) if False else nb.math("SUBTRACT", 1.0, nb.math("MULTIPLY", nb.math("ABSOLUTE", nb.math("SUBTRACT", f, 0.5)), 2.0)))
    col = nb.mixc(edge, tuple(c * 0.55 for c in color), color)
    nb.link(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Specular IOR Level"].default_value = 0.8
    bsdf.inputs["Subsurface Weight"].default_value = 0.0
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.02
    prof = nb.math("POWER", nb.math("SINE", nb.math("MULTIPLY", f, math.pi)), 0.35)
    nb.link(prof, bp.inputs["Height"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    return m


def mat_steel(name, color=(0.085, 0.055, 0.045)):
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    ob = nb.obj(); n1 = nb.noise(ob, 3.0, 8, 0.7); n2 = nb.noise(ob, 40.0, 3)
    col = nb.mixc(nb.math("SMOOTHSTEP", 0.35, 0.75, n1), color, tuple(c * 1.9 for c in color))
    nb.link(col, bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.6
    bsdf.inputs["Metallic"].default_value = 0.35
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.002
    nb.link(n2, bp.inputs["Height"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    return m


def mat_pavers(name, color, su, sv, joint=0.012, var=0.12, rough=0.8, stagger=False):
    """Unit pavers / roof ballast pavers with per-unit tone variation (UV metres)."""
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv(); ob = nb.obj()
    br = nb.n("ShaderNodeTexBrick"); br.offset = 0.5 if stagger else 0.0
    br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = joint
    br.inputs["Brick Width"].default_value = su; br.inputs["Row Height"].default_value = sv
    br.inputs["Color1"].default_value = (*[c * (1 - var) for c in color], 1)
    br.inputs["Color2"].default_value = (*[min(1, c * (1 + var)) for c in color], 1)
    br.inputs["Mortar"].default_value = (0.06, 0.06, 0.055, 1); br.inputs["Mortar Smooth"].default_value = 0.1
    nb.link(uvv, br.inputs["Vector"])
    big = nb.noise(ob, 0.25, 6); fine = nb.noise(ob, 60, 3)
    col = nb.mixc(nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.4, 0.8, big), 0.35), br.outputs["Color"], tuple(c * 0.6 for c in color))
    nb.link(col, bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = rough
    bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.004
    h = nb.math("ADD", nb.math("MULTIPLY", fine, 0.3), nb.math("MULTIPLY", br.outputs["Fac"], -2.0))
    nb.link(h, bp.inputs["Height"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    return m


def mat_flat(name, color, rough=0.9, emission=0.0):
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    bsdf.inputs["Base Color"].default_value = (*color, 1); bsdf.inputs["Roughness"].default_value = rough
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*color, 1); bsdf.inputs["Emission Strength"].default_value = emission
    return m


def mat_membrane(name, color=(0.62, 0.62, 0.60)):
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv(); ob = nb.obj()
    big = nb.noise(ob, 0.18, 7, 0.65); mid = nb.noise(ob, 2.5, 5)
    col = nb.mixc(nb.math("SMOOTHSTEP", 0.35, 0.8, big), color, tuple(c * 0.62 for c in color))
    col = nb.mixc(nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.55, 0.8, mid), 0.25), col, (0.25, 0.24, 0.22))
    seam = nb.joints(u, 3.0, 0.03)
    col = nb.mixc(nb.math("MULTIPLY", seam, 0.35), col, (0.3, 0.3, 0.3))
    nb.link(col, bsdf.inputs["Base Color"]); bsdf.inputs["Roughness"].default_value = 0.7
    return m


# ------------------------------------------------------------------ photo-scanned PBR materials (Poly Haven CC0 sets in ./textures)
import os as _os, json as _json
_TEXDIR = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "textures")
_MEANS = _json.load(open(_os.path.join(_TEXDIR, "means.json"))) if _os.path.exists(_os.path.join(_TEXDIR, "means.json")) else {}

def _img(nb, name, kind, vec, colorspace):
    n = nb.nt.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(_os.path.join(_TEXDIR, f"{name}_{kind}.jpg"), check_existing=True)
    n.image.colorspace_settings.name = colorspace
    nb.link(vec, n.inputs["Vector"]); return n

def _mapping(nb, vec, scale, rot=0.0, loc=(0, 0, 0)):
    mp = nb.nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale); mp.inputs["Rotation"].default_value = (0, 0, rot)
    mp.inputs["Location"].default_value = loc; nb.link(vec, mp.inputs[0]); return mp.outputs[0]

def _vmul(nb, col, k):
    n = nb.nt.nodes.new("ShaderNodeVectorMath"); n.operation = "MULTIPLY"
    nb.link(col, n.inputs[0])
    if isinstance(k, tuple): n.inputs[1].default_value = k
    else:
        c = nb.nt.nodes.new("ShaderNodeCombineXYZ")
        for i in range(3): nb.link(k, c.inputs[i])
        nb.link(c.outputs[0], n.inputs[1])
    return n.outputs[0]

def mat_pbr(name, tex, size, target, sat=1.0, joint_u=0.0, joint_v=0.0, joint_w=0.014, streak=0.0, ao=0.0, ao_dist=1.0,
            nstrength=1.0, rough_add=0.0, rough_min=0.0, stains=0.0, stain_size=16.0, stain_color=(0.07, 0.065, 0.055),
            pavers=None, seams=0.0, patches=0.0, mottle=0.12, metallic=0.0, rib=0.0, detail=None, rot2=0.63):
    """Scanned albedo/normal/roughness, re-tinted to a measured target colour, de-tiled, with site-specific
    weathering layered on top: panel joints, rain streaks, ponding stains, sheet seams, repair patches, corner dirt."""
    m, nt, out = _nt(name); nb = NB(nt)
    bsdf = nb.n("ShaderNodeBsdfPrincipled"); nb.link(bsdf.outputs[0], out.inputs[0])
    uvv, u, v = nb.uv(); ob = nb.obj()
    va = _mapping(nb, uvv, 1.0 / size)
    vb = _mapping(nb, uvv, 1.0 / (size * (1.618 if rot2 else 1.0)), rot=rot2, loc=(0.37, 0.71, 0))   # coursed textures (brick, slate): same scale, no rotation
    A = _img(nb, tex, "diff", va, "sRGB"); Bt = _img(nb, tex, "diff", vb, "sRGB")
    N = _img(nb, tex, "nor", va, "Non-Color"); R = _img(nb, tex, "rough", va, "Non-Color")
    mask = nb.math("SMOOTHSTEP", 0.38, 0.62, nb.noise(ob, 0.11, 4))
    col = nb.mixc(mask, A.outputs[0], Bt.outputs[0])                      # two scales/rotations blended: no visible repeat
    if sat != 1.0:
        hsv = nb.n("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = sat
        nb.link(col, hsv.inputs["Color"]); col = hsv.outputs[0]
    mean = _MEANS.get(tex, [0.3, 0.3, 0.3]); lum = sum(mean) / 3
    mcol = tuple(lum + (c - lum) * sat for c in mean)
    col = _vmul(nb, col, tuple(t / max(c, 1e-3) for t, c in zip(target, mcol)) )
    height = None
    if pavers:                                                           # unit pavers: per-unit tone + tight joints
        su, sv, var, jw = pavers
        br = nb.n("ShaderNodeTexBrick"); br.offset = 0.0
        br.inputs["Scale"].default_value = 1.0; br.inputs["Mortar Size"].default_value = jw
        br.inputs["Brick Width"].default_value = su; br.inputs["Row Height"].default_value = sv
        br.inputs["Color1"].default_value = (1 - var, 1 - var, 1 - var, 1); br.inputs["Color2"].default_value = (1 + var * 0.6, 1 + var * 0.6, 1 + var * 0.6, 1)
        br.inputs["Mortar"].default_value = (0.18, 0.17, 0.15, 1); br.inputs["Mortar Smooth"].default_value = 0.05
        br.inputs["Bias"].default_value = -0.1
        nb.link(uvv, br.inputs["Vector"])
        col = _vmul(nb, col, br.outputs["Color"]) if False else nb.mixc(1.0, col, br.outputs["Color"], "MULTIPLY")
        height = nb.math("MULTIPLY", br.outputs["Fac"], -1.5)
    if patches:                                                          # re-roofed / patched rectangles of slightly different age
        pb = nb.n("ShaderNodeTexBrick"); pb.offset = 0.37
        pb.inputs["Scale"].default_value = 1.0; pb.inputs["Mortar Size"].default_value = 0.0
        pb.inputs["Brick Width"].default_value = 7.3; pb.inputs["Row Height"].default_value = 4.1
        pb.inputs["Color1"].default_value = (1 - patches, 1 - patches, 1 - patches, 1); pb.inputs["Color2"].default_value = (1 + patches * 0.4, 1 + patches * 0.4, 1 + patches * 0.35, 1)
        pb.inputs["Bias"].default_value = 0.35
        nb.link(_mapping(nb, uvv, 1.0, rot=0.0, loc=(1.3, 0.9, 0)), pb.inputs["Vector"])
        col = nb.mixc(1.0, col, pb.outputs["Color"], "MULTIPLY")
    if mottle:
        mm = nb.n("ShaderNodeMapRange"); mm.inputs["To Min"].default_value = 1 - mottle; mm.inputs["To Max"].default_value = 1 + mottle * 0.6
        nb.link(nb.noise(ob, 0.07, 5, 0.6), mm.inputs["Value"]); col = _vmul(nb, col, mm.outputs[0])
    if stains:                                                           # ponding / run-off staining taken from a scanned dirty surface
        s1 = _img(nb, "concrete_wall_003", "diff", _mapping(nb, uvv, 1.0 / stain_size, rot=0.3), "sRGB")
        s2 = _img(nb, "concrete_wall_003", "diff", _mapping(nb, uvv, 1.0 / (stain_size * 0.41), rot=1.9, loc=(0.2, 0.6, 0)), "sRGB")
        def lumv(c):
            r = nb.n("ShaderNodeRGBToBW"); nb.link(c, r.inputs[0]); return r.outputs[0]
        d1 = nb.math("SUBTRACT", 1.0, nb.math("SMOOTHSTEP", 0.25, 0.80, lumv(s1.outputs[0])))
        d2 = nb.math("SUBTRACT", 1.0, nb.math("SMOOTHSTEP", 0.30, 0.85, lumv(s2.outputs[0])))
        dd = nb.math("MULTIPLY", nb.math("MAXIMUM", d1, nb.math("MULTIPLY", d2, 0.6)), stains, clamp=True)
        col = nb.mixc(dd, col, stain_color)
    if streak:
        st = nb.noise(uvv, 1.0, 6, 0.6, sx=5.0, sy=0.22)
        col = nb.mixc(nb.math("MULTIPLY", nb.math("SMOOTHSTEP", 0.45, 0.85, st), streak), col, tuple(c * 0.35 for c in target))
    jm = None
    for coord, sp in ((u, joint_u), (v, joint_v)):
        if sp:
            j = nb.joints(coord, sp, joint_w); jm = j if jm is None else nb.math("MAXIMUM", jm, j)
    if seams:                                                            # lapped membrane sheets
        sj = nb.joints(v, 3.05, 0.035); sj2 = nb.joints(u, 15.2, 0.035, offset=2.0)
        sm = nb.math("MAXIMUM", sj, sj2)
        col = nb.mixc(nb.math("MULTIPLY", sm, seams), col, tuple(c * 0.55 for c in target))
        edge = nb.joints(v, 3.05, 0.5)                                    # dirt collecting along the laps
        col = nb.mixc(nb.math("MULTIPLY", nb.math("MULTIPLY", edge, nb.noise(ob, 0.6, 4)), seams * 0.5), col, tuple(c * 0.6 for c in target))
        height = sm if height is None else nb.math("ADD", height, sm)
    if jm is not None:
        col = nb.mixc(jm, col, (0.03, 0.028, 0.025))
        height = nb.math("MULTIPLY", jm, -3.0) if height is None else nb.math("SUBTRACT", height, nb.math("MULTIPLY", jm, 3.0))
    if rib:                                                              # fluted / corrugated profile
        f = nb.math("FRACT", nb.math("DIVIDE", u, rib)); prof = nb.math("POWER", nb.math("SINE", nb.math("MULTIPLY", f, math.pi)), 0.6)
        height = nb.math("MULTIPLY", prof, 4.0) if height is None else nb.math("ADD", height, nb.math("MULTIPLY", prof, 4.0))
        col = nb.mixc(nb.math("MULTIPLY", nb.math("SUBTRACT", 1.0, prof), 0.35), col, tuple(c * 0.5 for c in target))
    if ao:                                                               # grime where surfaces meet (parapet feet, under ledges, around plant)
        aon = nb.n("ShaderNodeAmbientOcclusion"); aon.samples = 6; aon.inputs["Distance"].default_value = ao_dist
        occ = nb.math("SMOOTHSTEP", 0.05, 0.7, nb.math("SUBTRACT", 1.0, aon.outputs["AO"]))
        occ = nb.math("MULTIPLY", occ, nb.math("ADD", 0.5, nb.noise(ob, 1.3, 5)))
        col = nb.mixc(nb.math("MULTIPLY", occ, ao, clamp=True), col, (0.045, 0.042, 0.036))
    nb.link(col, bsdf.inputs["Base Color"])
    rr = nb.math("MAXIMUM", nb.math("ADD", R.outputs[0], rough_add, clamp=True), rough_min)
    nb.link(rr, bsdf.inputs["Roughness"]); bsdf.inputs["Metallic"].default_value = metallic
    nm = nb.n("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nm.inputs["Strength"].default_value = nstrength
    nb.link(N.outputs[0], nm.inputs["Color"])
    if height is not None:
        bp = nb.n("ShaderNodeBump"); bp.inputs["Distance"].default_value = 0.004
        nb.link(height, bp.inputs["Height"]); nb.link(nm.outputs[0], bp.inputs["Normal"]); nb.link(bp.outputs[0], bsdf.inputs["Normal"])
    else:
        nb.link(nm.outputs[0], bsdf.inputs["Normal"])
    return m
