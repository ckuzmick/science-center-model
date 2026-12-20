# Harvard Science Center: Blender model + walkable web version

A procedural Blender model of the Harvard Science Center (Sert, Jackson & Associates, 1972–73), set in its real
neighbourhood. The surroundings are rebuilt from the City of Cambridge GIS basemap: building footprints with surveyed
eave and ridge heights, roads, sidewalks, curbs, walls, fences, the street-tree inventory and the Charles River.
Textures and vegetation are Poly Haven CC0 assets.

## Files
- `sc_build.py`: the Science Center itself, plus sky, lighting, cameras and render settings
- `sc_lib.py`: mesh builder and materials (scanned PBR textures with procedural weathering)
- `sc_site.py`: the neighbourhood from GIS (ground classes, buildings with windows, dormers, chimneys, towers, shopfronts, furniture, grass)
- `gis/`: `extract.py` (GIS -> local frame), `landcover.py` (road vs lawn), `region.py` (detailed-model extent), processed `site.json` / `landcover.json`
- `fetch_assets.py`, `sc_assets.py`: download and convert the CC0 assets
- `export_web.py`: export the built scene for the web app
- `web/`: Next.js + three.js first-person walk-through

## Build
```
python3 fetch_assets.py
blender -b -P sc_assets.py -- jacaranda_tree island_tree_01 island_tree_02 island_tree_03 tree_small_02 shrub_01 shrub_02 shrub_03 shrub_04 boulder_01 rock_07 rock_09 grass_medium_01 street_lamp_01 metal_trash_can fire_hydrant painted_wooden_bench outdoor_table_chair_set_01 pine_tree_01
blender -b -P sc_build.py -- preview            # all cameras, 1280x720
blender -b -P sc_build.py -- final 01,11 golden # 4K, chosen cameras, golden-hour sky
blender -b science_center.blend -P export_web.py
cd web && npm install && npm run dev
```
