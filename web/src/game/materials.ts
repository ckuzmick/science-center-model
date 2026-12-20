import * as THREE from "three";

export type MatSpec = {
  tex: string | null;
  size: number;
  color: [number, number, number];
  rough: number;
  metal: number;
  nor?: boolean;
  roughMap?: boolean;
  glass?: boolean;
  emissive?: number;
};

const texCache = new Map<string, THREE.Texture>();

function loadTex(
  loader: THREE.TextureLoader,
  url: string,
  size: number,
  srgb: boolean,
  aniso: number,
): THREE.Texture {
  const key = `${url}|${size}`;
  const hit = texCache.get(key);
  if (hit) return hit;
  const t = loader.load(url);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  // UVs are authored in metres, so one tile spans `size` metres
  t.repeat.set(1 / size, 1 / size);
  t.anisotropy = aniso;
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  texCache.set(key, t);
  return t;
}

/** Rebuild a renderable material from the Blender material description exported by export_web.py. */
export function buildMaterial(
  name: string,
  spec: MatSpec | undefined,
  loader: THREE.TextureLoader,
  aniso: number,
): THREE.Material {
  if (!spec) {
    return new THREE.MeshStandardMaterial({ name, color: 0x999999, roughness: 0.85, side: THREE.DoubleSide });
  }
  const color = new THREE.Color().setRGB(spec.color[0], spec.color[1], spec.color[2], THREE.LinearSRGBColorSpace);
  if (spec.glass) {
    return new THREE.MeshPhysicalMaterial({
      name,
      color: new THREE.Color().setRGB(0.04, 0.055, 0.06, THREE.LinearSRGBColorSpace),
      metalness: 0.15,
      roughness: 0.04,
      clearcoat: 1,
      clearcoatRoughness: 0.02,
      envMapIntensity: 1.6,
      reflectivity: 0.9,
      side: THREE.DoubleSide,
    });
  }
  // Blender's per-face normals are not consistently oriented (Cycles shades both sides), so render both sides
  const m = new THREE.MeshStandardMaterial({
    name,
    color,
    roughness: spec.rough ?? 0.8,
    metalness: spec.metal ?? 0,
    side: THREE.DoubleSide,
  });
  if (spec.tex) {
    const base = `/textures/${spec.tex}`;
    m.map = loadTex(loader, `${base}_diff.jpg`, spec.size, true, aniso);
    if (spec.nor) {
      m.normalMap = loadTex(loader, `${base}_nor.jpg`, spec.size, false, aniso);
      m.normalScale.set(0.8, 0.8);
    }
    if (spec.roughMap) {
      m.roughnessMap = loadTex(loader, `${base}_rough.jpg`, spec.size, false, aniso);
      m.roughness = 1;
    }
  }
  if (spec.emissive) {
    m.emissive = color.clone();
    m.emissiveIntensity = Math.min(spec.emissive, 3);
  }
  return m;
}
