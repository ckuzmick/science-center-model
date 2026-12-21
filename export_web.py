"""Export the built scene for the three.js walk-around (web/).
Run after sc_build.py has saved science_center.blend:
    blender -b science_center.blend -P export_web.py
Writes web/public/models/{scene.glb, instances.json, materials.json} and web/public/textures/*.jpg (1024 px).
Procedural Cycles node trees do not survive glTF, so materials are exported by NAME only and described in
materials.json (texture set, tile size in metres, linear tint, roughness, metalness); the web app rebuilds them.
"""
import bpy, json, os, re, subprocess, math

HERE = os.path.dirname(os.path.abspath(bpy.data.filepath or __file__))
OUT = os.path.join(HERE, "web", "public")
MODELS = os.path.join(OUT, "models"); TEXOUT = os.path.join(OUT, "textures")
os.makedirs(MODELS, exist_ok=True); os.makedirs(TEXOUT, exist_ok=True)
_mf = os.path.join(HERE, "textures", "means.json")
MEANS = json.load(open(_mf)) if os.path.exists(_mf) else {}
SKIP = {"SC_inter", "SC_furn", "SC_partition", "SC_core", "SC_ceil", "SC_floor", "SC_blind", "SC_red"}   # interior-only dressing
# neighbourhood micro-detail that costs millions of faces but reads as texture in a browser: sash frames, shutters, chimney pots
SKIP |= {"SC_c_trim", "SC_c_shutter0", "SC_c_shutter1", "SC_c_terracotta", "SC_lamp", "SC_lampw"}
# micro-detail from the landmark / street / per-building modules (muntins, tracery, lenses, lettering, railings ...)
MICRO_RE = re.compile(r"(muntin|baluster|tracery|bracket|dentil|modillion|crest|clockhand|lens|signtext|tactile|seal|oil|grate|rack|tire|button|_ped$|sigborder|screen|_iron|_cap$|_rail|blind|curtain|gutter|^c_ac$|irail|prail|^c_fan$|^c_vent$)")
def _skip(name): return name in SKIP or bool(MICRO_RE.search(name[3:]))

# ------------------------------------------------------------------ materials.json
def _principled(nt):
    return next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)

def _upstream(sock, seen=None):
    """All nodes feeding a socket (breadth first)."""
    seen = seen if seen is not None else []
    for l in sock.links:
        n = l.from_node
        if n in seen: continue
        seen.append(n)
        for s in n.inputs:
            if s.is_linked: _upstream(s, seen)
    return seen

def describe(mat):
    d = {"tex": None, "size": 2.0, "color": [0.6, 0.6, 0.6], "rough": 0.8, "metal": 0.0}
    if not mat or not mat.use_nodes:
        if mat: d["color"] = list(mat.diffuse_color[:3])
        return d
    nt = mat.node_tree; nm = mat.name.lower()
    if "glass" in nm or "glazing" in nm:
        d.update(glass=True, color=[0.30, 0.38, 0.40], rough=0.05, metal=0.0)
        if "channel" in nm: d.update(glass=False, color=[0.55, 0.70, 0.70], rough=0.25)
        return d
    bs = _principled(nt)
    if bs is None:
        return d
    d["rough"] = round(bs.inputs["Roughness"].default_value, 3) if not bs.inputs["Roughness"].is_linked else 0.8
    d["metal"] = round(bs.inputs["Metallic"].default_value, 3)
    em = bs.inputs.get("Emission Strength")
    if em is not None and em.default_value > 0:
        d["emissive"] = round(em.default_value, 2)
    bc = bs.inputs["Base Color"]
    if not bc.is_linked:
        d["color"] = [round(v, 4) for v in bc.default_value[:3]]
        return d
    up = _upstream(bc)
    imgs = [n for n in up if n.type == "TEX_IMAGE" and n.image]
    tex = None; img_node = None
    cands = []
    for n in imgs:
        m = re.match(r"(.+)_diff\.(jpg|png)$", os.path.basename(n.image.filepath))
        if m: cands.append((m.group(1), n))
    # concrete_wall_003 is only used as a stain overlay by mat_pbr; prefer the primary scan
    prim = [c for c in cands if c[0] != "concrete_wall_003"] or cands
    if prim:
        # the primary set is the one also feeding a normal map; otherwise take the first found
        tex, img_node = prim[0]
    if tex:
        d["tex"] = tex
        mp = img_node.inputs["Vector"].links[0].from_node if img_node.inputs["Vector"].is_linked else None
        if mp is not None and mp.type == "MAPPING":
            sc = mp.inputs["Scale"].default_value[0]
            if sc > 0: d["size"] = round(1.0 / sc, 3)
        # the re-tint factor (target / measured texture mean) is an unlinked VectorMath MULTIPLY constant
        tint = None
        for n in up:
            if n.type == "VECT_MATH" and n.operation == "MULTIPLY" and not n.inputs[1].is_linked:
                tint = [round(v, 4) for v in n.inputs[1].default_value[:3]]; break
        # Blender desaturates the scan (Hue/Saturation node) before multiplying by the tint, so the tint alone is
        # wrong for the raw texture. Recover the intended mean colour and re-derive a factor for the raw scan.
        sat = 1.0
        for n in up:
            if n.type == "HUE_SAT" and not n.inputs["Saturation"].is_linked:
                sat = n.inputs["Saturation"].default_value; break
        mean = MEANS.get(tex)
        if tint and mean:
            lum = sum(mean) / 3
            mcol = [lum + (c - lum) * sat for c in mean]
            target = [t * c for t, c in zip(tint, mcol)]
            d["color"] = [round(t / max(c, 1e-3), 4) for t, c in zip(target, mean)]
            d["target"] = [round(t, 4) for t in target]
        else:
            d["color"] = tint or [1.0, 1.0, 1.0]
        d["nor"] = os.path.exists(os.path.join(HERE, "textures", f"{tex}_nor.jpg"))
        d["roughMap"] = os.path.exists(os.path.join(HERE, "textures", f"{tex}_rough.jpg"))
        return d
    # procedural paint: first RGBA mix with an unlinked A colour
    for n in up:
        if n.type == "MIX" and getattr(n, "data_type", "") == "RGBA" and not n.inputs[6].is_linked:
            d["color"] = [round(v, 4) for v in n.inputs[6].default_value[:3]]; break
        if n.type == "BRICK_TEXTURE":
            d["color"] = [round(v, 4) for v in n.inputs["Color1"].default_value[:3]]; break
    return d

# materials whose colour comes from per-building attributes (Cycles only): give the browser a representative colour
WEB_COLOR = {
    "Ctx_Brick_Harvard": (0.235, 0.085, 0.055), "Ctx_Brick_Dark": (0.17, 0.065, 0.045), "Ctx_Brick_Common": (0.22, 0.10, 0.07),
    "Ctx_Precast_Modern": (0.45, 0.43, 0.40), "Ctx_Roof_Membrane": (0.33, 0.33, 0.32),
    "Ctx_Clapboard_Light": (0.62, 0.60, 0.55), "Ctx_Clapboard_Blue": (0.24, 0.32, 0.40), "Ctx_Clapboard_Earth": (0.38, 0.30, 0.22),
    "Ctx_Clapboard_White": (0.75, 0.75, 0.72), "Ctx_Roof_Slate": (0.11, 0.11, 0.12), "Ctx_Roof_Asphalt_Shingle": (0.14, 0.13, 0.12),
    "Ctx_Shingle_Siding": (0.33, 0.26, 0.19), "Ctx_Cornice": (0.70, 0.69, 0.65), "Ctx_Mullion": (0.10, 0.10, 0.11),
    "Ctx_Porch_Deck": (0.55, 0.53, 0.50), "Ctx_Roof_Ridge_Cap": (0.12, 0.12, 0.12), "Ctx_Sash_Paint": (0.75, 0.74, 0.70),
    "Ctx_Shop_Sign": (0.08, 0.12, 0.10), "Door_Paint": (0.10, 0.12, 0.10),
}
def web_fix(name, d):
    t = WEB_COLOR.get(name)
    if not t: return d
    mean = MEANS.get(d.get("tex") or "")
    d["target"] = list(t)
    d["color"] = [round(c / max(m, 1e-3), 4) for c, m in zip(t, mean)] if mean else list(t)
    return d

objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("SC_") and not _skip(o.name)
        and len(o.data.polygons) > 0]
mats = {}
for o in objs:
    for m in o.data.materials:
        if m and m.name not in mats: mats[m.name] = web_fix(m.name, describe(m))
json.dump(mats, open(os.path.join(MODELS, "materials.json"), "w"), indent=1)
print("MATERIALS", len(mats))

# ------------------------------------------------------------------ textures (1024 px copies)
used = sorted({d["tex"] for d in mats.values() if d.get("tex")})
for t in used:
    for kind in ("diff", "nor", "rough"):
        src = os.path.join(HERE, "textures", f"{t}_{kind}.jpg"); dst = os.path.join(TEXOUT, f"{t}_{kind}.jpg")
        if not os.path.exists(src): continue
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src): continue
        try:
            subprocess.run(["sips", "-Z", "1024", "-s", "formatOptions", "82", src, "--out", dst], check=True, capture_output=True)
        except Exception:
            im = bpy.data.images.load(src); im.scale(1024, 1024); im.filepath_raw = dst; im.file_format = "JPEG"; im.save()
print("TEXTURES", used)

# ------------------------------------------------------------------ instances.json (collection-instance empties)
inst = []
for o in bpy.data.objects:
    if o.instance_type != "COLLECTION" or not o.instance_collection: continue
    c = o.instance_collection; mw = o.matrix_world
    loc = mw.to_translation(); rot = mw.to_euler().z; s = mw.to_scale().z
    h = c.get("height"); r = c.get("radius")
    inst.append({"asset": c.name, "p": [round(loc.x, 2), round(loc.z, 2), round(-loc.y, 2)], "r": round(rot, 3), "s": round(s, 4),
                 "h": round(h * s, 2) if h else None, "rad": round(r * s, 2) if r else None})
json.dump(inst, open(os.path.join(MODELS, "instances.json"), "w"), separators=(",", ":"))
print("INSTANCES", len(inst))

# ------------------------------------------------------------------ vehicles / people: one decimated GLB per asset (instanced in the browser)
PROPS = os.path.join(MODELS, "props"); os.makedirs(PROPS, exist_ok=True)
for name in sorted({i["asset"] for i in inst if i["asset"].startswith(("veh_", "ppl_"))}):
    c = bpy.data.collections.get(name)
    if not c: continue
    bpy.context.scene.collection.children.link(c)
    bpy.ops.object.select_all(action="DESELECT")
    meshes = [o for o in c.all_objects if o.type == "MESH"]
    polys = sum(len(o.data.polygons) for o in meshes) or 1
    ratio = min(1.0, (4500 if name.startswith("veh_") else 3000) / polys)
    for o in meshes:
        o.select_set(True)
        if ratio < 1.0 and len(o.data.polygons) > 40:
            d = o.modifiers.new("web_decimate", "DECIMATE"); d.ratio = ratio
    bpy.context.view_layer.objects.active = meshes[0]
    out = os.path.join(PROPS, name + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                              export_materials="EXPORT", export_draco_mesh_compression_enable=True, export_cameras=False, export_lights=False)
    for o in meshes:
        m_ = o.modifiers.get("web_decimate")
        if m_: o.modifiers.remove(m_)
    bpy.context.scene.collection.children.unlink(c)
    print("PROP", name, round(os.path.getsize(out) / 1e3), "kB")

# ------------------------------------------------------------------ scene.glb
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects:
    o.hide_set(False) if o.name in bpy.context.view_layer.objects else None
for o in objs:
    if o.name in bpy.context.view_layer.objects: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
glb = os.path.join(MODELS, "scene.glb")
kw = dict(filepath=glb, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
          export_texcoords=True, export_normals=True, export_materials="EXPORT", export_image_format="NONE",
          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
          export_draco_position_quantization=16, export_draco_normal_quantization=10, export_draco_texcoord_quantization=14,
          export_cameras=False, export_lights=False, export_extras=False)
try:
    bpy.ops.export_scene.gltf(**kw)
except TypeError:
    kw.pop("export_image_format"); bpy.ops.export_scene.gltf(**kw)
print("GLB", glb, round(os.path.getsize(glb) / 1e6, 2), "MB", len(objs), "objects")
