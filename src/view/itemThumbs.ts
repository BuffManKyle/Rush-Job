// Small rendered pictures of gear for the loadout cards: each piece from the kit (gear.glb, masks.glb,
// vests.glb), lit like a product shot and framed on its bounds. Rendered once into data URLs and cached.
import * as THREE from 'three';
import type { Kit } from './kit';

export type ThumbView = 'side' | 'front' | 'three';

/** Camera direction per view. Held gear points +Z (side view shows the profile); masks and vests face +Z. */
const VIEWS: Record<ThumbView, THREE.Vector3> = {
  side: new THREE.Vector3(1, 0.35, 0.15),
  front: new THREE.Vector3(0.35, 0.12, 1),
  three: new THREE.Vector3(0.9, 0.75, 1.1),
};

const cache = new Map<string, string>();

export class ThumbRenderer {
  private renderer: THREE.WebGLRenderer | null = null;
  private scene = new THREE.Scene();
  private cam = new THREE.PerspectiveCamera(24, 1, 0.01, 50);

  constructor(
    private kit: Kit | null,
    private size = 160,
  ) {
    this.scene.add(new THREE.HemisphereLight(0xcfe0ff, 0x2a3048, 2.2));
    const key = new THREE.DirectionalLight(0xffe2c0, 2.6);
    key.position.set(2, 3, 2.5);
    const rim = new THREE.DirectionalLight(0x2fd0c0, 1.8); // teal rim, same as the locker, so dark gear separates
    rim.position.set(-2.5, 1.5, -2);
    this.scene.add(key, rim);
  }

  /** Data URL of `piece` (cached), or '' if the kit doesn't have it. */
  get(piece: string, view: ThumbView = 'three'): string {
    const id = `${piece}:${view}`;
    const hit = cache.get(id);
    if (hit !== undefined) return hit;
    const obj = this.kit?.clone(piece);
    if (!obj) {
      cache.set(id, '');
      return '';
    }
    if (!this.renderer) {
      this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
      this.renderer.setSize(this.size, this.size);
      this.renderer.setClearColor(0x000000, 0);
      this.renderer.outputColorSpace = THREE.SRGBColorSpace;
      this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
      this.renderer.toneMappingExposure = 1.5; // gear is mostly dark metal and fabric: lift it for a small card
    }
    obj.traverse((o) => ((o as THREE.Mesh).frustumCulled = false));
    this.scene.add(obj);
    obj.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(obj);
    const center = box.getCenter(new THREE.Vector3());
    const radius = box.getSize(new THREE.Vector3()).length() / 2 || 0.1;
    const dist = (radius / Math.sin(((this.cam.fov / 2) * Math.PI) / 180)) * 1.02;
    this.cam.position.copy(center).addScaledVector(VIEWS[view].clone().normalize(), dist);
    this.cam.near = dist / 50;
    this.cam.far = dist * 4;
    this.cam.lookAt(center);
    this.cam.updateProjectionMatrix();
    this.renderer.render(this.scene, this.cam);
    const url = this.renderer.domElement.toDataURL('image/png');
    this.scene.remove(obj);
    cache.set(id, url);
    return url;
  }

  dispose(): void {
    this.renderer?.dispose();
    this.renderer?.forceContextLoss();
    this.renderer = null;
  }
}
