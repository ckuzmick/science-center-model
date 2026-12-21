"""Standalone test render of ONE hand-modelled building (fast; no full scene).
    blender -b -P bldg/test_one.py -- <BldgID> [outdir]
Builds bldg/b_<id>.py on a paved ground plane with its GIS neighbours as plain grey blocks, lit by the project's sky HDRI,
and renders 4 views (2 eye-level, 2 obliques) at 960x540 into outdir (default scratchpad/bldg) as <id>_<view>.png."""
import bpy, sys, os, math, json
from mathutils import Vector
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index("--") + 1:]
BID = argv[0]; OUT = argv[1] if len(argv) > 1 else "/private/tmp/claude-502/s/862340381581/scratchpad/bldg"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
from sc_lib import *
import sc_site, bldg
mod = bldg.get(BID); assert mod, "no module bldg/b_%s.py (or it failed to import)" % BID.replace("-", "_")
r = next(x for x in sc_site.SITE["buildings"] if x.get("BldgID") == BID)
P = sc_site.simplify(r["p"]); He = max(2.6, r.get("ELEV_GL") or 8.0); Ht = max(He, r.get("TOP_GL") or He)
M = {}; sc_site.materials(M)
M.setdefault("unit", mat_paint("unit", (0.5, 0.5, 0.48))); M.setdefault("louver", mat_paint("louver", (0.2, 0.2, 0.2))); M.setdefault("alu", mat_paint("alu", (0.55, 0.56, 0.57), metallic=1.0, rough=0.35))
if hasattr(mod, "materials"): mod.materials(M)
B = Builder(); mod.build(B, r, P, He, Ht)
cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
R = max(math.hypot(p[0] - cx, p[1] - cy) for p in P)
B.box("g_conc", cx - R - 60, cx + R + 60, cy - R - 60, cy + R + 60, -0.2, 0.0)
for o in ([] if os.environ.get("NO_NEIGHBOURS") else sc_site.SITE["buildings"]):   # neighbours as context blocks (NO_NEIGHBOURS=1 hides them)
    if o is r: continue
    Q = o["p"]; qx = sum(p[0] for p in Q) / len(Q); qy = sum(p[1] for p in Q) / len(Q)
    if math.hypot(qx - cx, qy - cy) < R + 60 and len(Q) >= 3:
        B.prism("g_far", [tuple(p) for p in sc_site.simplify(Q)], 0.0, max(3.0, o.get("ELEV_GL") or 8.0))
for k in list(B.bm):
    if k not in M: print("MISSING MATERIAL", k); M[k] = mat_flat(k, (0.8, 0.0, 0.8))
col = bpy.data.collections.new("T"); bpy.context.scene.collection.children.link(col)
objs = B.finish(M, col)
print("FACES", sum(len(o.data.polygons) for o in objs.values()), {k: len(o.data.polygons) for k, o in objs.items()})
sc = bpy.context.scene
w = bpy.data.worlds.new("Sky"); w.use_nodes = True; sc.world = w; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(HERE, "assets", "kloofendal_48d_partly_cloudy_puresky_4k.hdr"))
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(110)); tc = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"]); nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
sc.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices()
    for d in pr.devices: d.use = True
    sc.cycles.device = "GPU"
except Exception: pass
sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"; sc.view_settings.exposure = 0.75
# views: eye level in front of the two longest walls (outside), and two 45-degree obliques
edges = sorted(range(len(P)), key=lambda i: -math.hypot(P[(i + 1) % len(P)][0] - P[i][0], P[(i + 1) % len(P)][1] - P[i][1]))
def cam(name, loc, tgt, lens, shift=0.0):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_width = 36; c.shift_y = shift; c.clip_end = 3000
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.location = loc
    d = Vector(tgt) - Vector(loc)
    if shift: d.z = 0
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); return o
views = []
sign = 1 if sc_site.area(P) > 0 else -1                                # outward normal side depends on ring orientation
for j, i in enumerate(edges[:2]):
    a, b = P[i], P[(i + 1) % len(P)]; L = math.hypot(b[0] - a[0], b[1] - a[1]); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    nx, ny = (b[1] - a[1]) / L * sign, -(b[0] - a[0]) / L * sign
    if math.hypot(mx + nx - cx, my + ny - cy) < math.hypot(mx - cx, my - cy): nx, ny = -nx, -ny
    dist = max(18.0, min(70.0, 0.9 * max(L, Ht)))
    views.append(cam("eye%d" % j, (mx + nx * dist + (b[0] - a[0]) / L * dist * 0.35, my + ny * dist + (b[1] - a[1]) / L * dist * 0.35, 1.65), (mx, my, 1.65), 20, 0.25))
D = R + Ht
views.append(cam("oblA", (cx + D * 1.1, cy - D * 1.1, D * 0.8), (cx, cy, Ht * 0.35), 35))
views.append(cam("oblB", (cx - D * 1.1, cy + D * 1.1, D * 0.8), (cx, cy, Ht * 0.35), 35))
only = argv[2].split(",") if len(argv) > 2 else None
for v in views:
    if only and v.name not in only: continue
    sc.camera = v; sc.render.filepath = os.path.join(OUT, "%s_%s.png" % (BID, v.name))
    bpy.ops.render.render(write_still=True); print("RENDERED", sc.render.filepath)
