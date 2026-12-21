import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

export type Instance = {
  asset: string;
  p: [number, number, number];
  r: number;
  s: number;
  h: number | null;
  rad: number | null;
};

type Kind = "tree" | "smalltree" | "conifer" | "shrub" | "rock" | "lamp" | "bin" | "hydrant" | "bench" | "table" | "other";

function kindOf(asset: string): Kind | null {
  const a = asset.toLowerCase();
  if (a.startsWith("veh_") || a.startsWith("ppl_")) return null; // real low-poly models: see loadAssetProps
  if (a.includes("grass")) return null; // ground cover is too dense for the web; the lawn texture covers it
  if (a.includes("pine") || a.includes("fir")) return "conifer";
  if (a.includes("tree_small") || a.includes("island_tree_02") || a.includes("island_tree_03")) return "smalltree";
  if (a.includes("tree")) return "tree";
  if (a.includes("shrub") || a.includes("bush") || a.includes("hedge")) return "shrub";
  if (a.includes("boulder") || a.includes("rock") || a.includes("stone")) return "rock";
  if (a.includes("lamp")) return "lamp";
  if (a.includes("trash") || a.includes("bin")) return "bin";
  if (a.includes("hydrant")) return "hydrant";
  if (a.includes("bench") || a.includes("seating")) return "bench";
  if (a.includes("table") || a.includes("chair")) return "table";
  return "other";
}

/** Deterministic pseudo-random from a seed. */
function rng(seed: number) {
  let s = seed >>> 0 || 1;
  return () => {
    s ^= s << 13; s ^= s >>> 17; s ^= s << 5;
    return ((s >>> 0) % 100000) / 100000;
  };
}

function paint(g: THREE.BufferGeometry, c: THREE.Color): THREE.BufferGeometry {
  const g2 = g.index ? g.toNonIndexed() : g;
  const n = g2.attributes.position.count;
  const arr = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { arr[i * 3] = c.r; arr[i * 3 + 1] = c.g; arr[i * 3 + 2] = c.b; }
  g2.setAttribute("color", new THREE.BufferAttribute(arr, 3));
  g2.deleteAttribute("uv");
  return g2;
}

function blob(radius: number, seed: number, detail = 2): THREE.BufferGeometry {
  const g = new THREE.IcosahedronGeometry(radius, detail);
  const r = rng(seed);
  const pos = g.attributes.position as THREE.BufferAttribute;
  const v = new THREE.Vector3();
  const offs = new Map<string, number>();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const key = `${v.x.toFixed(3)},${v.y.toFixed(3)},${v.z.toFixed(3)}`;
    let k = offs.get(key);
    if (k === undefined) { k = 0.78 + r() * 0.4; offs.set(key, k); }
    v.multiplyScalar(k);
    pos.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals();
  return g;
}

const C = (r: number, g: number, b: number) => new THREE.Color().setRGB(r, g, b, THREE.LinearSRGBColorSpace);

/** Unit-height geometries (y up, base at 0). */
function treeGeom(seed: number): THREE.BufferGeometry {
  const r = rng(seed);
  const parts: THREE.BufferGeometry[] = [];
  const trunk = new THREE.CylinderGeometry(0.022, 0.035, 0.5, 7, 1);
  trunk.translate(0, 0.25, 0);
  parts.push(paint(trunk, C(0.07, 0.05, 0.035)));
  const leaf = C(0.06, 0.11, 0.03);
  const blobs = 3 + Math.floor(r() * 3);
  for (let i = 0; i < blobs; i++) {
    const a = r() * Math.PI * 2, d = 0.06 + r() * 0.12;
    const rad = 0.17 + r() * 0.1;
    const b = blob(rad, seed * 7 + i, 1);
    b.scale(1, 0.8, 1);
    b.translate(Math.cos(a) * d, 0.55 + r() * 0.25, Math.sin(a) * d);
    parts.push(paint(b, leaf.clone().multiplyScalar(0.85 + r() * 0.3)));
  }
  const top = blob(0.2, seed * 13, 1);
  top.translate(0, 0.78, 0);
  parts.push(paint(top, leaf.clone().multiplyScalar(1.1)));
  return mergeGeometries(parts)!;
}

function coniferGeom(): THREE.BufferGeometry {
  const parts: THREE.BufferGeometry[] = [];
  const trunk = new THREE.CylinderGeometry(0.015, 0.03, 0.35, 6);
  trunk.translate(0, 0.175, 0);
  parts.push(paint(trunk, C(0.06, 0.04, 0.03)));
  for (let i = 0; i < 4; i++) {
    const c = new THREE.ConeGeometry(0.22 - i * 0.045, 0.38, 9);
    c.translate(0, 0.32 + i * 0.17, 0);
    parts.push(paint(c, C(0.025, 0.06, 0.03)));
  }
  return mergeGeometries(parts)!;
}

function lampGeom(): THREE.BufferGeometry {
  // height 1 == 3.9 m
  const parts: THREE.BufferGeometry[] = [];
  const pole = new THREE.CylinderGeometry(0.012, 0.02, 0.9, 8);
  pole.translate(0, 0.45, 0);
  parts.push(paint(pole, C(0.02, 0.02, 0.02)));
  const head = new THREE.CylinderGeometry(0.03, 0.05, 0.1, 8);
  head.translate(0, 0.95, 0);
  parts.push(paint(head, C(0.9, 0.85, 0.7)));
  const cap = new THREE.ConeGeometry(0.06, 0.05, 8);
  cap.translate(0, 1.02, 0);
  parts.push(paint(cap, C(0.02, 0.02, 0.02)));
  return mergeGeometries(parts)!;
}

function boxGeom(w: number, h: number, d: number, c: THREE.Color): THREE.BufferGeometry {
  const g = new THREE.BoxGeometry(w, h, d);
  g.translate(0, h / 2, 0);
  return paint(g, c);
}

function benchGeom(): THREE.BufferGeometry {
  const wood = C(0.25, 0.13, 0.06), iron = C(0.02, 0.02, 0.02);
  const parts = [
    boxGeom(1.0, 0.05, 0.4, wood).translate(0, 0.42, 0),
    boxGeom(1.0, 0.35, 0.05, wood).translate(0, 0.5, -0.2),
    boxGeom(0.05, 0.45, 0.45, iron).translate(-0.45, 0, 0),
    boxGeom(0.05, 0.45, 0.45, iron).translate(0.45, 0, 0),
  ];
  return mergeGeometries(parts)!;
}

function tableGeom(): THREE.BufferGeometry {
  const metal = C(0.05, 0.08, 0.05);
  const parts = [
    boxGeom(0.7, 0.03, 0.7, metal).translate(0, 0.72, 0),
    boxGeom(0.05, 0.72, 0.05, metal),
    boxGeom(0.45, 0.04, 0.45, metal).translate(0, 0.45, 0.65),
    boxGeom(0.45, 0.45, 0.04, metal).translate(0, 0.45, 0.88),
    boxGeom(0.45, 0.04, 0.45, metal).translate(0, 0.45, -0.65),
    boxGeom(0.45, 0.45, 0.04, metal).translate(0, 0.45, -0.88),
  ];
  return mergeGeometries(parts)!;
}

/** Build instanced, flat-shaded stand-ins for every collection instance placed in Blender. */
export function buildProps(list: Instance[]): THREE.Group {
  const group = new THREE.Group();
  group.name = "props";
  const buckets = new Map<string, Instance[]>();
  for (const it of list) {
    const k = kindOf(it.asset);
    if (!k) continue;
    // two tree variants so the canopy shapes do not all match
    const variant = k === "tree" || k === "smalltree" ? `${k}${Math.abs(Math.round(it.p[0] * 7 + it.p[2] * 3)) % 3}` : k;
    if (!buckets.has(variant)) buckets.set(variant, []);
    buckets.get(variant)!.push(it);
  }
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, metalness: 0 });
  const rockMat = new THREE.MeshStandardMaterial({ color: C(0.42, 0.41, 0.38), roughness: 0.9, flatShading: true });
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3();
  const up = new THREE.Vector3(0, 1, 0);
  for (const [key, items] of buckets) {
    let geom: THREE.BufferGeometry; let material: THREE.Material = mat;
    let unitH = 1; // height the geometry represents at scale 1
    let defaultH = 1;
    if (key.startsWith("smalltree")) { geom = treeGeom(31 + Number(key.slice(-1))); defaultH = 6; }
    else if (key.startsWith("tree")) { geom = treeGeom(7 + Number(key.slice(-1)) * 11); defaultH = 14; }
    else if (key === "conifer") { geom = coniferGeom(); defaultH = 15; }
    else if (key === "shrub") { geom = paint(blob(0.5, 5, 1).translate(0, 0.35, 0), C(0.05, 0.09, 0.03)); unitH = 0.85; defaultH = 1.2; }
    else if (key === "rock") { geom = new THREE.DodecahedronGeometry(0.5, 0).translate(0, 0.4, 0); geom.scale(1.2, 0.9, 1); material = rockMat; unitH = 0.85; defaultH = 0.8; }
    else if (key === "lamp") { geom = lampGeom(); defaultH = 3.9; }
    else if (key === "bin") { geom = paint(new THREE.CylinderGeometry(0.28, 0.25, 0.95, 12).translate(0, 0.475, 0), C(0.03, 0.05, 0.03)); unitH = 0.95; defaultH = 0.95; }
    else if (key === "hydrant") { geom = paint(new THREE.CylinderGeometry(0.12, 0.14, 0.8, 10).translate(0, 0.4, 0), C(0.5, 0.05, 0.03)); unitH = 0.8; defaultH = 0.8; }
    else if (key === "bench") { geom = benchGeom(); unitH = 0.85; defaultH = 0.85; }
    else if (key === "table") { geom = tableGeom(); unitH = 0.9; defaultH = 0.9; }
    else { geom = boxGeom(0.5, 1, 0.5, C(0.3, 0.3, 0.3)); defaultH = 1; }
    const mesh = new THREE.InstancedMesh(geom, material, items.length);
    mesh.name = `props_${key}`;
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    const col = new THREE.Color();
    items.forEach((it, i) => {
      const h = it.h ?? defaultH;
      const k = h / unitH;
      const fixedSize = key === "lamp" || key === "bin" || key === "hydrant" || key === "bench" || key === "table";
      const sx = fixedSize ? k : k * (key.includes("tree") ? 0.95 + ((i * 37) % 10) / 50 : 1);
      p.set(it.p[0], it.p[1], it.p[2]);
      q.setFromAxisAngle(up, it.r);
      s.set(sx, k, sx);
      m4.compose(p, q, s);
      mesh.setMatrixAt(i, m4);
      const v = 0.82 + ((i * 7919) % 100) / 280;
      col.setRGB(v, v * (0.95 + ((i * 31) % 10) / 100), v, THREE.LinearSRGBColorSpace);
      mesh.setColorAt(i, col);
    });
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    group.add(mesh);
  }
  return group;
}

const SKIN: [number, number, number][] = [[0.60, 0.40, 0.30], [0.45, 0.28, 0.18], [0.25, 0.14, 0.08], [0.12, 0.07, 0.04], [0.55, 0.36, 0.24]];
const HAIR: [number, number, number][] = [[0.02, 0.015, 0.01], [0.06, 0.03, 0.015], [0.15, 0.08, 0.03], [0.35, 0.25, 0.12], [0.3, 0.3, 0.3]];
const CLOTH: [number, number, number][] = [[0.02, 0.025, 0.05], [0.015, 0.015, 0.015], [0.2, 0.2, 0.2], [0.05, 0.08, 0.15], [0.7, 0.7, 0.68],
  [0.35, 0.28, 0.18], [0.5, 0.05, 0.04], [0.06, 0.15, 0.07], [0.6, 0.45, 0.1], [0.1, 0.17, 0.3]];
const CAR_PAINT: [number, number, number][] = [
  [0.80, 0.80, 0.78], [0.80, 0.80, 0.78], [0.02, 0.02, 0.02], [0.02, 0.02, 0.025], [0.45, 0.46, 0.47], [0.30, 0.31, 0.32],
  [0.12, 0.12, 0.13], [0.03, 0.06, 0.16], [0.35, 0.02, 0.02], [0.05, 0.12, 0.06], [0.40, 0.33, 0.22],
];

/** Vehicles and people: each asset is a decimated GLB (models/props/<asset>.glb), drawn as one InstancedMesh per part. */
export async function loadAssetProps(list: Instance[], loader: { loadAsync(url: string): Promise<{ scene: THREE.Object3D }> }): Promise<THREE.Group> {
  const group = new THREE.Group();
  group.name = "assetProps";
  const byAsset = new Map<string, Instance[]>();
  for (const it of list) {
    if (!it.asset.startsWith("veh_") && !it.asset.startsWith("ppl_")) continue;
    if (!byAsset.has(it.asset)) byAsset.set(it.asset, []);
    byAsset.get(it.asset)!.push(it);
  }
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3();
  const up = new THREE.Vector3(0, 1, 0);
  await Promise.all([...byAsset].map(async ([asset, items]) => {
    let gltf;
    try { gltf = await loader.loadAsync(`/models/props/${asset}.glb`); } catch { return; }
    gltf.scene.updateMatrixWorld(true);
    gltf.scene.traverse((o) => {
      const mesh = o as THREE.Mesh;
      if (!mesh.isMesh) return;
      const geom = mesh.geometry.clone().applyMatrix4(mesh.matrixWorld);
      const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      const paint = mats.some((m) => /paint/i.test(m.name)) && !/taxi|bus/.test(asset);
      if (paint) mats.forEach((m) => { if (/paint/i.test(m.name)) (m as THREE.MeshStandardMaterial).color.set(1, 1, 1); });
      // people: clothing / skin / hair colours are per-instance random in Cycles; pick from palettes here
      const pplKind = asset.startsWith("ppl_") ? (mats.map((m) => m.name).find((n) => /PPL_/.test(n)) ?? "") : "";
      const pal = /Skin/.test(pplKind) ? SKIN : /Hair/.test(pplKind) ? HAIR : /Eye|Sole/.test(pplKind) ? null : pplKind ? CLOTH : null;
      if (pal) mats.forEach((m) => (m as THREE.MeshStandardMaterial).color.set(1, 1, 1));
      const im = new THREE.InstancedMesh(geom, mesh.material, items.length);
      im.castShadow = true; im.receiveShadow = true;
      const col = new THREE.Color();
      items.forEach((it, i) => {
        p.set(it.p[0], it.p[1], it.p[2]); q.setFromAxisAngle(up, it.r); s.setScalar(it.s);
        m4.compose(p, q, s); im.setMatrixAt(i, m4);
        if (pal) {
          const c = pal[Math.abs(Math.round(it.p[0] * 17 + it.p[2] * 29 + pplKind.length * 5)) % pal.length];
          im.setColorAt(i, col.setRGB(c[0], c[1], c[2], THREE.LinearSRGBColorSpace));
        }
        if (paint) {
          const c = CAR_PAINT[Math.abs(Math.round(it.p[0] * 13 + it.p[2] * 7)) % CAR_PAINT.length];
          im.setColorAt(i, col.setRGB(c[0], c[1], c[2], THREE.LinearSRGBColorSpace));
        }
      });
      im.instanceMatrix.needsUpdate = true;
      if (im.instanceColor) im.instanceColor.needsUpdate = true;
      im.computeBoundingSphere();
      group.add(im);
    });
  }));
  return group;
}
