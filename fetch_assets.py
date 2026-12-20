"""Download Poly Haven CC0 textures (2k diff/nor_gl/rough), models (glTF 2k) and HDRIs via curl.
Then convert the models:  blender -b -P sc_assets.py -- <model names>"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def api(n): return json.loads(subprocess.check_output(["curl", "-s", f"https://api.polyhaven.com/files/{n}"]))
def get(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 0: return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    subprocess.check_call(["curl", "-sL", "-o", dst, url])
TEX = ["red_brick_03", "brick_wall_02", "brick_pavement_02", "rectangular_paving", "asphalt_02", "roof_slates_02", "granite_tile",
       "gravel_road", "brown_mud_leaves_01", "concrete_tiles", "white_plaster_02", "painted_plaster_wall"]
MODELS = ["jacaranda_tree", "island_tree_02", "shrub_02", "boulder_01", "rock_07", "rock_09", "island_tree_01", "island_tree_03", "tree_small_02", "shrub_01", "shrub_03", "shrub_04", "grass_medium_01", "street_lamp_01",
          "metal_trash_can", "fire_hydrant", "painted_wooden_bench", "outdoor_table_chair_set_01", "pine_tree_01"]
HDRI = {"kloofendal_48d_partly_cloudy_puresky": ["4k", "8k"], "qwantani_late_afternoon_puresky": ["4k", "8k"]}
for n in TEX:
    d = api(n)
    for kind, key in (("diff", "Diffuse"), ("nor", "nor_gl"), ("rough", "Rough")):
        get(d[key]["2k"]["jpg"]["url"], f"{HERE}/textures/{n}_{kind}.jpg")
    print("TEX", n, flush=True)
for n in MODELS:
    d = api(n)["gltf"]["2k"]["gltf"]
    get(d["url"], f"{HERE}/assets/{n}/{n}.gltf")
    for rel, f in d["include"].items(): get(f["url"], f"{HERE}/assets/{n}/{rel}")
    print("MODEL", n, flush=True)
for n, res in HDRI.items():
    d = api(n)["hdri"]
    for r in res: get(d[r]["hdr"]["url"], f"{HERE}/assets/{n}_{r}.hdr")
    print("HDRI", n, flush=True)
