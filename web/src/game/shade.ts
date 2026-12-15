// Where is it dark? The rule that the whole game rests on, kept free of rendering so the solver can use it too.
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import raw from '../levels.json';

export interface Level { name: string; sun: number[]; el: number[] | null; start: number[]; hatch: number[]; stars: number[][]; feet: { x: number; z: number; r?: number; w?: number; d?: number; ry?: number }[]; rotor?: { x: number; z: number; h: number; l: number; w: number; v: number }; clouds?: { a: number[]; b: number[]; y: number; s: number; T: number }[]; pend?: { x: number; z: number; h: number; L: number; r: number; amp: number } }
export const LEVELS = raw as unknown as Level[];
export const N = 48, CELL = 0.33, HALF = (N * CELL) / 2, RAD = 7.35, BODY = 0.3;
const D2R = Math.PI / 180; export const ix = (x: number, z: number) => Math.floor((z + HALF) / CELL) * N + Math.floor((x + HALF) / CELL);
export const cx = (c: number) => ((c % N) + 0.5) * CELL - HALF, cz = (c: number) => (Math.floor(c / N) + 0.5) * CELL - HALF;
export const sunDir = (az: number, el: number, o = new THREE.Vector3()) => o.set(Math.sin(az * D2R) * Math.cos(el * D2R), Math.sin(el * D2R), Math.cos(az * D2R) * Math.cos(el * D2R));
export const CLOUD: [number, number, number, number][] = [[0, 0, 0, 1], [-0.95, -0.12, 0.1, 0.72], [0.95, -0.1, -0.05, 0.76], [0.2, 0.1, 0.62, 0.7], [-0.3, 0.05, -0.6, 0.68]];
const NB = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, 1.42], [1, -1, 1.42], [-1, 1, 1.42], [-1, -1, 1.42]] as const;

export interface Movers { rotor: number; clouds: [number, number][]; bob: [number, number, number] | null }
export class Shade {
  walk = new Uint8Array(N * N); lit: Uint8Array<ArrayBuffer> = new Uint8Array(N * N); depth: Uint8Array<ArrayBuffer> = new Uint8Array(N * N); home = new Float32Array(N * N); dist = new Float32Array(N * N); from = new Int32Array(N * N); cells: number[] = [];
  bvh: MeshBVH | null = null; dir = new THREE.Vector3(0, 1, 0); m: Movers = { rotor: 0, clouds: [], bob: null }; private ray = new THREE.Ray(); private heap: number[] = [];
  constructor(public L: Level, geo: THREE.BufferGeometry) {
    const p = geo.getAttribute('position'), v = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { v[i * 3] = p.getX(i); v[i * 3 + 1] = p.getY(i); v[i * 3 + 2] = p.getZ(i); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(v, 3)); g.setIndex(Array.from(geo.index!.array)); this.bvh = new MeshBVH(g);
    for (let c = 0; c < N * N; c++) { const x = cx(c), z = cz(c); if (Math.hypot(x, z) > RAD) continue; let ok = 1; for (const f of L.feet) { if (f.r) { if (Math.hypot(x - f.x, z - f.z) < f.r + BODY) ok = 0; } else { const s = Math.sin(-f.ry!), k = Math.cos(-f.ry!), dx = x - f.x, dz = z - f.z, lx = dx * k + dz * s, lz = -dx * s + dz * k; if (Math.abs(lx) < f.w! / 2 + BODY && Math.abs(lz) < f.d! / 2 + BODY) ok = 0; } } this.walk[c] = ok; if (ok) this.cells.push(c); }
    this.field(this.home, ix(L.hatch[0], L.hatch[1]), () => 1);
  }
  /** Is this point of the ground in the dark? */
  dark(x: number, z: number) {
    const d = this.dir, r = this.ray; r.origin.set(x, 0.03, z); r.direction.copy(d); if (this.bvh!.raycastFirst(r, THREE.DoubleSide)) return true;
    const { rotor, clouds } = this.L; if (rotor) { const t = (rotor.h - 0.03) / d.y, px = x + d.x * t - rotor.x, pz = z + d.z * t - rotor.z, s = Math.sin(this.m.rotor), k = Math.cos(this.m.rotor), lx = px * k - pz * s, lz = px * s + pz * k; if (Math.abs(lx) < rotor.l / 2 && Math.abs(lz) < (Math.abs(lx) > 0.95 ? rotor.w / 2 : 0.5)) return true; }
    const ball = (bx: number, by: number, bz: number, R: number, ky: number) => { const ox = x - bx, oy = (0.03 - by) / ky, oz = z - bz, dy = d.y / ky, A = d.x * d.x + dy * dy + d.z * d.z, B = ox * d.x + oy * dy + oz * d.z, C = ox * ox + oy * oy + oz * oz - R * R; return B * B - A * C > 0; };
    if (clouds) for (let i = 0; i < clouds.length; i++) { const p = this.m.clouds[i], c = clouds[i]; if (p) for (const [a, b, e, r0] of CLOUD) if (ball(p[0] + a * c.s, c.y + b * c.s, p[1] + e * c.s, r0 * c.s, 0.74)) return true; }
    if (this.m.bob && ball(this.m.bob[0], this.m.bob[1], this.m.bob[2], this.L.pend!.r, 1)) return true; return false;
  }
  cast(az: number, el: number) {
    sunDir(az, el, this.dir); const { lit, depth } = this; lit.fill(1); for (const c of this.cells) lit[c] = this.dark(cx(c), cz(c)) ? 0 : 1;
    for (const c of this.cells) { if (lit[c]) { depth[c] = 0; continue; } let d = 3; for (const [a, b] of NB) { const n = c + a + b * N; if (this.walk[n] && lit[n]) { d = 1; break; } } if (d === 3) for (const [a, b] of NB) { const n = c + 2 * a + 2 * b * N; if (n >= 0 && n < N * N && this.walk[n] && lit[n]) { d = 2; break; } } depth[c] = d; }
  }
  /** Dijkstra over walkable cells; cost(c) <= 0 means closed. */
  field(out: Float32Array, src: number, cost: (c: number) => number) {
    out.fill(1e9); const h = this.heap; h.length = 0; out[src] = 0; this.from[src] = src; h.push(src);
    const up = (i: number) => { while (i) { const p = (i - 1) >> 1; if (out[h[p]] <= out[h[i]]) break; [h[p], h[i]] = [h[i], h[p]]; i = p; } }, down = () => { let i = 0; for (;;) { let m = i; const l = 2 * i + 1; if (l < h.length && out[h[l]] < out[h[m]]) m = l; if (l + 1 < h.length && out[h[l + 1]] < out[h[m]]) m = l + 1; if (m === i) return; [h[m], h[i]] = [h[i], h[m]]; i = m; } };
    const done = new Uint8Array(N * N); while (h.length) { const c = h[0], last = h.pop()!; if (h.length) { h[0] = last; down(); } if (done[c]) continue; done[c] = 1; for (const [a, b, w] of NB) { const n = c + a + b * N; if (!this.walk[n] || done[n]) continue; if (a && b && (!this.walk[c + a] || !this.walk[c + b * N])) continue; const k = cost(n); if (k <= 0) continue; const d = out[c] + w * k; if (d < out[n] - 1e-6) { out[n] = d; this.from[n] = c; h.push(n); up(h.length - 1); } } }
  }
  /** What the creature wants: a star it can reach in the dark, else the hatch, else as near the hatch as the dark allows. */
  choose(c: number, got: number): { goal: number; kind: number } {
    this.field(this.dist, c, (n) => (this.lit[n] ? 0 : this.depth[n] === 1 ? 2.2 : 1)); let best = -1, kind = -1, bd = 1e8;
    this.L.stars.forEach((s, i) => { if (got & (1 << i)) return; const k = this.near(s[0], s[1]); if (k >= 0 && this.dist[k] < bd) { bd = this.dist[k]; best = k; kind = i; } }); if (best >= 0) return { goal: best, kind };
    const h = this.near(this.L.hatch[0], this.L.hatch[1], 2); if (h >= 0) return { goal: h, kind: 9 };
    let v = 1e9; for (const n of this.cells) if (this.dist[n] < 1e8) { const q = this.home[n] + (3 - this.depth[n]) * 1.6 + this.dist[n] * 0.02; if (q < v) { v = q; best = n; } } return { goal: best < 0 ? c : best, kind: -1 };
  }
  private near(x: number, z: number, R = 1) { const c = ix(x, z); let b = -1, d = 1e8; for (const o of R > 1 ? [0, 1, -1, N, -N, N + 1, N - 1, 1 - N, -1 - N, 2, -2, 2 * N, -2 * N] : [0, 1, -1, N, -N]) if (this.dist[c + o] < d) { d = this.dist[c + o]; b = c + o; } return b; }
  /** nearest dark cell from a lit one */
  refuge(c: number, max = 5) { let b = -1, d = max + 0.1; const X = c % N, Y = Math.floor(c / N), m = Math.ceil(max); for (let j = -m; j <= m; j++) for (let i = -m; i <= m; i++) { const x = X + i, y = Y + j; if (x < 0 || y < 0 || x >= N || y >= N) continue; const n = y * N + x, q = Math.hypot(i, j) + (this.depth[n] === 1 ? 0.35 : 0); if (this.walk[n] && !this.lit[n] && q < d) { d = q; b = n; } } return b; }
  /** the way out of the light, around whatever is in between */
  flee(c: number, max = 30) { this.field(this.dist, c, () => 1); let b = -1, d = max; for (const n of this.cells) if (!this.lit[n]) { const q = this.dist[n] + (this.depth[n] === 1 ? 0.6 : 0); if (q < d) { d = q; b = n; } } const p: number[] = []; for (let q = b, k = 0; b >= 0 && q !== c && k++ < 200; q = this.from[q]) p.push(q); return p.reverse(); }
  snap(x: number, z: number) { const c = ix(x, z); if (this.walk[c]) return c; let b = c, d = 1e9; for (const n of this.cells) { const q = Math.hypot(cx(n) - x, cz(n) - z); if (q < d) { d = q; b = n; } } return b; }
}
