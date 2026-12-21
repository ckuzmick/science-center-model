import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/examples/jsm/loaders/DRACOLoader.js";
import { PointerLockControls } from "three/examples/jsm/controls/PointerLockControls.js";
import { Sky } from "three/examples/jsm/objects/Sky.js";
import { acceleratedRaycast, computeBoundsTree, disposeBoundsTree } from "three-mesh-bvh";
import { buildMaterial, type MatSpec } from "./materials";
import { buildProps, loadAssetProps, type Instance } from "./props";

THREE.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree;
THREE.BufferGeometry.prototype.disposeBoundsTree = disposeBoundsTree;
THREE.Mesh.prototype.raycast = acceleratedRaycast;

// Sun: 16:00 EDT, 15 August. Building-local azimuth 265.5 deg (clockwise from local north +Y), elevation ~45 deg.
const SUN_AZ = THREE.MathUtils.degToRad(265.5);
const SUN_EL = THREE.MathUtils.degToRad(45);
// Blender (x, y, z) -> three (x, z, -y)
const SUN_DIR = new THREE.Vector3(
  Math.sin(SUN_AZ) * Math.cos(SUN_EL),
  Math.sin(SUN_EL),
  -Math.cos(SUN_AZ) * Math.cos(SUN_EL),
).normalize();

const EYE = 1.7;
const RADIUS = 0.35;
const STEP = 0.55;
const GRAVITY = 22;
const WALK = 4.2;
const RUN = 9;
const FLY = 30;

export type HudState = {
  progress: number;
  loaded: boolean;
  locked: boolean;
  fly: boolean;
  pos: [number, number, number]; // building-local metres (x east, y north, z up)
  heading: number; // degrees, building-local, clockwise from north
  fps: number;
};

export class Game {
  private renderer: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private camera: THREE.PerspectiveCamera;
  private controls: PointerLockControls;
  private sun!: THREE.DirectionalLight;
  private colliders: THREE.Mesh[] = [];
  private keys = new Set<string>();
  private vel = new THREE.Vector3();
  private onGround = false;
  private fly = false;
  private timer = new THREE.Timer();
  private freeLook = false;
  private dragging = false;
  private euler = new THREE.Euler(0, 0, 0, "YXZ");
  private raf = 0;
  private ray = new THREE.Raycaster();
  private hud: HudState = { progress: 0, loaded: false, locked: false, fly: false, pos: [0, 0, 0], heading: 0, fps: 0 };
  private fpsAcc = 0;
  private fpsFrames = 0;
  private disposed = false;

  constructor(private container: HTMLElement, private onHud: (h: HudState) => void) {
    this.renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
    this.renderer.setSize(container.clientWidth, container.clientHeight);
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 0.85;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    container.appendChild(this.renderer.domElement);

    this.camera = new THREE.PerspectiveCamera(70, container.clientWidth / container.clientHeight, 0.1, 6000);
    this.controls = new PointerLockControls(this.camera, this.renderer.domElement);
    this.controls.addEventListener("lock", () => this.emit({ locked: true }));
    this.controls.addEventListener("unlock", () => this.emit({ locked: false }));
    this.ray.firstHitOnly = true;

    this.setupSky();
    window.addEventListener("resize", this.onResize);
    window.addEventListener("keydown", this.onKeyDown);
    window.addEventListener("keyup", this.onKeyUp);
    this.renderer.domElement.addEventListener("mousedown", this.onMouseDown);
    window.addEventListener("mouseup", this.onMouseUp);
    window.addEventListener("mousemove", this.onMouseMove);
    this.load();
    this.loop();
  }

  /** Pointer lock when the browser allows it; otherwise fall back to drag-to-look. */
  lock() {
    const el = this.renderer.domElement as HTMLCanvasElement & { requestPointerLock(): Promise<void> | void };
    const enterFree = () => {
      this.freeLook = true;
      this.emit({ locked: true });
    };
    try {
      const r = el.requestPointerLock();
      if (r && typeof (r as Promise<void>).catch === "function") (r as Promise<void>).catch(enterFree);
    } catch {
      enterFree();
    }
  }

  private get active() { return this.controls.isLocked || this.freeLook; }

  private onMouseDown = (e: MouseEvent) => { if (this.freeLook && e.button === 0) this.dragging = true; };
  private onMouseUp = () => { this.dragging = false; };
  private onMouseMove = (e: MouseEvent) => {
    if (!this.freeLook || !this.dragging) return;
    this.euler.setFromQuaternion(this.camera.quaternion);
    this.euler.y -= e.movementX * 0.003;
    this.euler.x = THREE.MathUtils.clamp(this.euler.x - e.movementY * 0.003, -1.55, 1.55);
    this.camera.quaternion.setFromEuler(this.euler);
  };

  private emit(p: Partial<HudState>) {
    Object.assign(this.hud, p);
    this.onHud({ ...this.hud });
  }

  private setupSky() {
    const sky = new Sky();
    sky.scale.setScalar(20000);
    const u = sky.material.uniforms;
    u.turbidity.value = 4;
    u.rayleigh.value = 1.2;
    u.mieCoefficient.value = 0.004;
    u.mieDirectionalG.value = 0.82;
    u.sunPosition.value.copy(SUN_DIR);
    this.scene.add(sky);

    // reflections / ambient from the sky
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    const envScene = new THREE.Scene();
    const sky2 = new Sky();
    sky2.scale.setScalar(1000);
    Object.assign(sky2.material.uniforms.turbidity, { value: 4 });
    sky2.material.uniforms.rayleigh.value = 1.2;
    sky2.material.uniforms.mieCoefficient.value = 0.004;
    sky2.material.uniforms.mieDirectionalG.value = 0.82;
    sky2.material.uniforms.sunPosition.value.copy(SUN_DIR);
    envScene.add(sky2);
    const ground = new THREE.Mesh(new THREE.CircleGeometry(900, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: 0x3a3a36 }));
    ground.position.y = -2;
    envScene.add(ground);
    this.scene.environment = pmrem.fromScene(envScene, 0.02).texture;
    this.scene.environmentIntensity = 0.55;
    pmrem.dispose();

    this.scene.fog = new THREE.FogExp2(new THREE.Color(0.62, 0.7, 0.8), 0.0011);

    const hemi = new THREE.HemisphereLight(0xbfd4ff, 0x4a4436, 0.35);
    this.scene.add(hemi);
    this.sun = new THREE.DirectionalLight(0xfff1dc, 2.6);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(4096, 4096);
    const sc = this.sun.shadow.camera;
    sc.left = -90; sc.right = 90; sc.top = 90; sc.bottom = -90; sc.near = 1; sc.far = 700;
    this.sun.shadow.bias = -0.0004;
    this.sun.shadow.normalBias = 0.04;
    this.scene.add(this.sun, this.sun.target);
  }

  private async load() {
    const manager = new THREE.LoadingManager();
    manager.onProgress = (_u, done, total) => this.emit({ progress: total ? done / total : 0 });
    const texLoader = new THREE.TextureLoader(manager);
    const draco = new DRACOLoader();
    draco.setDecoderPath("/draco/");
    const gltfLoader = new GLTFLoader(manager);
    gltfLoader.setDRACOLoader(draco);

    const [mats, inst, gltf] = await Promise.all([
      fetch("/models/materials.json").then((r) => r.json() as Promise<Record<string, MatSpec>>),
      fetch("/models/instances.json").then((r) => r.json() as Promise<Instance[]>).catch(() => [] as Instance[]),
      gltfLoader.loadAsync("/models/scene.glb", (e) => {
        if (e.total) this.emit({ progress: 0.8 * (e.loaded / e.total) });
      }),
    ]);
    if (this.disposed) return;
    const aniso = this.renderer.capabilities.getMaxAnisotropy();
    const cache = new Map<string, THREE.Material>();
    const matFor = (old: THREE.Material) => {
      const n = old.name;
      if (!cache.has(n)) cache.set(n, buildMaterial(n, mats[n], texLoader, aniso));
      old.dispose();
      return cache.get(n)!;
    };
    gltf.scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      m.material = Array.isArray(m.material) ? m.material.map(matFor) : matFor(m.material);
      const glassy = (Array.isArray(m.material) ? m.material : [m.material]).some((x) => (x as THREE.MeshPhysicalMaterial).isMeshPhysicalMaterial);
      m.castShadow = !glassy;
      m.receiveShadow = true;
      m.geometry.computeBoundsTree();
      this.colliders.push(m);
    });
    this.scene.add(gltf.scene);
    this.scene.add(buildProps(inst));
    loadAssetProps(inst, gltfLoader).then((g) => { if (!this.disposed) this.scene.add(g); });

    this.spawn();
    (window as unknown as { __scGame?: Game }).__scGame = this;
    this.emit({ loaded: true, progress: 1 });
  }

  /** Building-local (x east, y north) -> three world at ground level. */
  private spawn() {
    const x = -40, y = -70;
    const g = this.groundAt(new THREE.Vector3(x, 200, -y), 400);
    this.camera.position.set(x, (g ?? 0) + EYE, -y);
    // face north-east, towards the terraced stem
    this.camera.lookAt(new THREE.Vector3(x + 1, (g ?? 0) + EYE + 0.15, -y - 1));
  }

  private groundAt(from: THREE.Vector3, maxDist: number): number | null {
    this.ray.set(from, new THREE.Vector3(0, -1, 0));
    this.ray.far = maxDist;
    const hit = this.ray.intersectObjects(this.colliders, false)[0];
    return hit ? hit.point.y : null;
  }

  private blocked(origin: THREE.Vector3, dir: THREE.Vector3, dist: number): boolean {
    this.ray.set(origin, dir);
    this.ray.far = dist;
    return this.ray.intersectObjects(this.colliders, false).length > 0;
  }

  private onKeyDown = (e: KeyboardEvent) => {
    this.keys.add(e.code);
    if (e.code === "Escape" && this.freeLook) {
      this.freeLook = false;
      this.emit({ locked: false });
    }
    if (e.code === "KeyF" && this.active) {
      this.fly = !this.fly;
      this.vel.set(0, 0, 0);
      this.emit({ fly: this.fly });
    }
    if (e.code === "Space" && !this.fly && this.onGround) {
      this.vel.y = 6.5;
      this.onGround = false;
    }
  };
  private onKeyUp = (e: KeyboardEvent) => this.keys.delete(e.code);

  private onResize = () => {
    const w = this.container.clientWidth, h = this.container.clientHeight;
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h);
  };

  private update(dt: number) {
    if (!this.hud.loaded) return;
    const k = this.keys;
    const fwd = new THREE.Vector3();
    this.camera.getWorldDirection(fwd);
    const flatF = new THREE.Vector3(fwd.x, 0, fwd.z).normalize();
    const right = new THREE.Vector3().crossVectors(flatF, new THREE.Vector3(0, 1, 0)).normalize();
    const wish = new THREE.Vector3();
    if (this.active) {
      const f = this.fly ? fwd : flatF;
      if (k.has("KeyW") || k.has("ArrowUp")) wish.add(f);
      if (k.has("KeyS") || k.has("ArrowDown")) wish.sub(f);
      if (k.has("KeyD") || k.has("ArrowRight")) wish.add(right);
      if (k.has("KeyA") || k.has("ArrowLeft")) wish.sub(right);
    }
    const run = k.has("ShiftLeft") || k.has("ShiftRight");
    const pos = this.camera.position;

    if (this.fly) {
      if (this.active) {
        if (k.has("Space")) wish.y += 1;
        if (k.has("KeyC") || k.has("ControlLeft")) wish.y -= 1;
      }
      if (wish.lengthSq() > 0) wish.normalize().multiplyScalar(FLY * (run ? 3 : 1));
      this.vel.lerp(wish, Math.min(1, dt * 6));
      pos.addScaledVector(this.vel, dt);
      const g = this.groundAt(new THREE.Vector3(pos.x, pos.y + 0.5, pos.z), 50);
      if (g !== null && pos.y < g + EYE) pos.y = g + EYE;
    } else {
      if (wish.lengthSq() > 0) wish.normalize().multiplyScalar(run ? RUN : WALK);
      const accel = this.onGround ? 12 : 3;
      this.vel.x += (wish.x - this.vel.x) * Math.min(1, dt * accel);
      this.vel.z += (wish.z - this.vel.z) * Math.min(1, dt * accel);
      this.vel.y -= GRAVITY * dt;

      // horizontal move with wall checks at knee and chest height (slide along axes when blocked)
      const feet = pos.y - EYE;
      const tryMove = (dx: number, dz: number) => {
        const d = new THREE.Vector3(dx, 0, dz);
        const len = d.length();
        if (len < 1e-6) return;
        d.divideScalar(len);
        for (const hgt of [STEP + 0.05, 1.0, 1.6]) {
          if (this.blocked(new THREE.Vector3(pos.x, feet + hgt, pos.z), d, len + RADIUS)) return;
        }
        pos.x += dx; pos.z += dz;
      };
      const mx = this.vel.x * dt, mz = this.vel.z * dt;
      tryMove(mx, 0);
      tryMove(0, mz);

      // vertical: ground snap with step-up
      pos.y += this.vel.y * dt;
      const g = this.groundAt(new THREE.Vector3(pos.x, pos.y - EYE + STEP + 0.1, pos.z), 60);
      if (g !== null && pos.y - EYE <= g + 0.02 && this.vel.y <= 0) {
        pos.y = g + EYE;
        this.vel.y = 0;
        this.onGround = true;
      } else if (g !== null && this.onGround && pos.y - EYE - g < 0.35 && this.vel.y <= 0) {
        pos.y = g + EYE; // walking down steps/kerbs
        this.vel.y = 0;
      } else {
        this.onGround = false;
      }
      if (g === null && pos.y < -50) this.spawn();
    }

    // keep the shadow frustum centred on the player
    this.sun.position.copy(pos).addScaledVector(SUN_DIR, 300);
    this.sun.target.position.copy(pos);
    const sc = this.sun.shadow.camera;
    const ext = this.fly ? 220 : 90;
    if (sc.right !== ext) {
      sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext;
      sc.updateProjectionMatrix();
    }
  }

  private loop = (t?: number) => {
    this.raf = requestAnimationFrame(this.loop);
    this.timer.update(t);
    const dt = Math.min(this.timer.getDelta(), 0.05);
    this.update(dt);
    this.renderer.render(this.scene, this.camera);
    this.fpsAcc += dt; this.fpsFrames++;
    if (this.fpsAcc > 0.5) {
      const p = this.camera.position;
      const d = new THREE.Vector3();
      this.camera.getWorldDirection(d);
      const heading = (THREE.MathUtils.radToDeg(Math.atan2(d.x, -d.z)) + 360) % 360;
      this.emit({ fps: Math.round(this.fpsFrames / this.fpsAcc), pos: [p.x, -p.z, p.y - EYE], heading });
      this.fpsAcc = 0; this.fpsFrames = 0;
    }
  };

  dispose() {
    this.disposed = true;
    cancelAnimationFrame(this.raf);
    window.removeEventListener("resize", this.onResize);
    window.removeEventListener("keydown", this.onKeyDown);
    window.removeEventListener("keyup", this.onKeyUp);
    window.removeEventListener("mouseup", this.onMouseUp);
    window.removeEventListener("mousemove", this.onMouseMove);
    this.controls.dispose();
    this.renderer.dispose();
    this.renderer.domElement.remove();
  }
}
