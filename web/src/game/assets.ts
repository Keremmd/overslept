import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import uri from '../../assets/overslept.glb?inline';

const geo = new Map<string, THREE.BufferGeometry>(), at = new Map<string, THREE.Vector3>();
export async function loadAssets() {
  const s = atob(uri.slice(uri.indexOf(',') + 1)), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
  const l = new GLTFLoader(); l.setMeshoptDecoder(MeshoptDecoder); const g = await l.parseAsync(a.buffer, ''); g.scene.updateMatrixWorld(true);
  g.scene.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { geo.set(m.name, m.geometry); at.set(m.name, m.position.clone()); } });
}
export const G = (n: string) => geo.get(n)!, AT = (n: string) => at.get(n)!.clone();
export const names = () => [...geo.keys()];
