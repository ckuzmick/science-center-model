"""One-off: convert the downloaded Poly Haven glTF models into fast-loading .blend libraries (one collection each).
Run: blender -b -P sc_assets.py -- name [name ...]"""
import bpy, sys, os, time
from mathutils import Vector
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
for n in sys.argv[sys.argv.index("--") + 1:]:
    t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f"{A}/{n}/{n}.gltf")
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    col = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(col)
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3); polys = 0
    for o in obs:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o); polys += len(o.data.polygons)
        for c in o.bound_box:
            wv = mw @ Vector(c)
            for i in range(3): mn[i] = min(mn[i], wv[i]); mx[i] = max(mx[i], wv[i])
    col["height"] = mx.z - mn.z; col["zmin"] = mn.z; col["radius"] = max(mx.x - mn.x, mx.y - mn.y) / 2
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=f"{A}/{n}.blend")
    print("ASSET", n, len(obs), "objs", polys, "polys", "bbox", [round(v, 2) for v in mn], [round(v, 2) for v in mx], "mats", sorted({m.name for o in obs for m in o.data.materials}), round(time.time() - t, 1), "s", flush=True)
