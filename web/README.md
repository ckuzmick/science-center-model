# Harvard Science Center — web walk-through

First-person three.js (Next.js App Router) walk around the Blender model in the parent folder.

## Run

```bash
cd web
npm install
npm run dev          # http://localhost:3000
npm run build && npm start   # production
```

Controls: click to start · **WASD** move · mouse look · **Shift** run · **Space** jump (fly: up) · **F** toggle fly ·
**C** fly down · **Esc** release mouse. If the browser refuses pointer lock, the game falls back to drag-to-look.

## Regenerate the assets from Blender

The web scene is exported from `science_center.blend` (written by `sc_build.py`):

```bash
# from the repo root
blender -b -P sc_build.py -- preview 00_none   # rebuilds + saves science_center.blend (camera filter skips renders)
blender -b science_center.blend -P export_web.py
```

`export_web.py` writes:

| file | contents |
|---|---|
| `public/models/scene.glb` | every `SC_*` mesh (modifiers applied, Draco-compressed, UVs in metres), materials by name only |
| `public/models/materials.json` | per material: texture set, tile size (m), linear tint, roughness, metalness, glass / emissive flags |
| `public/models/instances.json` | every collection instance (trees, lamps, benches, boulders …) as asset, position (three Y-up), rotation, scale, height |
| `public/textures/*.jpg` | the used Poly Haven scans (diff / nor / rough) resized to 1024 px |

Procedural Cycles shaders do not survive glTF, so `src/game/materials.ts` rebuilds them as `MeshStandardMaterial`
from `materials.json`, and `src/game/props.ts` draws instances as low-poly `InstancedMesh` stand-ins.

## Code

- `src/game/engine.ts` – renderer, sky/sun/shadows, loading, BVH collision (three-mesh-bvh), walk/fly controller
- `src/game/materials.ts` – material reconstruction
- `src/game/props.ts` – instanced trees, shrubs, rocks, lamps, benches, bins, hydrants, café tables
- `src/components/Game.tsx` – React overlay / HUD; `GameLoader.tsx` – client-only dynamic import
