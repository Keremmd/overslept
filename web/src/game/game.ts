import * as THREE from 'three';
import RAPIER from '@dimforge/rapier3d-compat';
import { G } from './assets';
import { LEVELS, Shade, N, cx, cz, ix, type Level } from './shade';
import { save, persist, FINISHED } from './save';
import { setUi, ui } from './store';
import { haptic } from './native';
import { setRoot, sfx } from './audio';

const { clamp, lerp } = THREE.MathUtils, STEP = 1 / 60, WALK = 2.5, RUN = 5, GRACE = 1.2;
const wrap = (a: number) => ((((a + 180) % 360) + 360) % 360) - 180;
interface Snap { az: number; el: number; x: number; z: number; t: number; heat: number; bob: number[] | null }
type Ev = { star: number; burn: void; win: void; puff: { x: number; z: number; n: number; kind: 'smoke' | 'spark' } };

class Game {
  L: Level = LEVELS[0]; shade!: Shade; hour = 0;
  az = 150; el = 32; tAz = 150; tEl = 32; vAz = 0; private tickI = 0; dragging = false; grow = 0; growV = 0; spin = 0; private next: (() => void) | null = null;
  x = 0; z = 0; vx = 0; vz = 0; face = 0; heat = 0; lit = false; mood: 'sleep' | 'idle' | 'walk' | 'run' | 'dive' | 'gone' = 'sleep'; goalKind = -1; private goal = 0; private path: number[] = []; private n = 0; private think = 0; private stepAcc = 0; dive = 0; calm = 0;
  got = 0; t = 0; rewind = false; private back = 0; private hist: Snap[] = []; sunset = 0; moved = 0;
  bob: THREE.Vector3 | null = null; private world: RAPIER.World | null = null; private body: RAPIER.RigidBody | null = null; private acc = 0; private ls: any = {}; private shades = new Map<number, Shade>();
  on<K extends keyof Ev>(k: K, f: (e: Ev[K]) => void) { const a = (this.ls[k] ??= []); a.push(f); return () => { a.splice(a.indexOf(f), 1); }; } emit<K extends keyof Ev>(k: K, e: Ev[K]) { this.ls[k]?.forEach((f: any) => f(e)); }
  async init() { await RAPIER.init(); }

  // ---- scenes
  home(hour = Math.min(save.open, 12) - 1, now = false) { const go = () => { this.hour = hour; setRoot(hour); this.mood = 'sleep'; this.heat = 0; this.x = 0; this.z = 5.15; this.face = 0; this.dive = 0; this.sunset = 0; this.freeWorld(); this.az = this.tAz = this.az + wrap(-30 * (hour + 1) - this.az); this.tEl = this.el = 27; this.vAz = 0; setUi({ phase: 'home', hour, stars: 0, hint: '', rewinding: false }); }; now ? go() : this.swap(go); }
  play(hour: number) { sfx.rise(); this.swap(() => this.enter(hour)); }
  private swap(f: () => void) { if (this.next) return; this.next = f; }
  enter(hour: number) {
    this.hour = hour; const L = (this.L = LEVELS[hour]); setRoot(hour); let s = this.shades.get(hour); if (!s) { s = new Shade(L, G('L' + (hour + 1))); this.shades.set(hour, s); } this.shade = s;
    Object.assign(this, { x: L.start[0], z: L.start[1], vx: 0, vz: 0, heat: 0, lit: false, mood: 'idle', got: 0, t: 0, rewind: false, dive: 0, sunset: 0, moved: 0, calm: 0.9, goalKind: -1, vAz: 0, hist: [], path: [], think: 0 });
    this.az = this.tAz = L.sun[0]; this.el = this.tEl = L.sun[1]; this.freeWorld(); if (L.pend) this.makeBob(L.pend); this.movers(0); s.cast(this.az, this.el); this.goal = s.snap(this.x, this.z);
    setUi({ phase: 'play', hour, stars: 0, rewinding: false, hint: hour === 0 ? 'Drag to turn the sun' : hour === 2 ? 'Pull away from the dial for longer shadows' : '' });
  }
  private freeWorld() { this.world?.free(); this.world = null; this.body = null; this.bob = null; }
  private makeBob(p: NonNullable<Level['pend']>) {
    const w = (this.world = new RAPIER.World({ x: 0, y: -9.81, z: 0 })); w.timestep = STEP; const a = (p.amp * Math.PI) / 180, top = w.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(p.x, p.h, p.z));
    const b = (this.body = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(p.x - Math.sin(a) * p.L, p.h - Math.cos(a) * p.L, p.z).setCanSleep(false).setGravityScale(0.55))); w.createCollider(RAPIER.ColliderDesc.ball(p.r).setDensity(1), b);
    const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), -a); b.setRotation(q, true); w.createImpulseJoint(RAPIER.JointData.spherical({ x: 0, y: 0, z: 0 }, { x: 0, y: p.L, z: 0 }), top, b, true); this.bob = new THREE.Vector3();
  }
  private movers(dt: number) {
    const L = this.L, m = this.shade.m; if (L.rotor) m.rotor = this.t * L.rotor.v; m.clouds = (L.clouds ?? []).map((c) => { const k = 0.5 - 0.5 * Math.cos((this.t / c.T) * Math.PI * 2); return [lerp(c.a[0], c.b[0], k), lerp(c.a[1], c.b[1], k)]; });
    if (this.body && L.pend) { const b = this.body, p = L.pend; if (dt) { this.world!.step(); const v = b.linvel(), t = b.translation(), E = 0.5 * (v.x * v.x + v.y * v.y) + 9.81 * 0.55 * (t.y - (p.h - p.L)), E0 = 9.81 * 0.55 * p.L * (1 - Math.cos((p.amp * Math.PI) / 180)), k = 1 + clamp((E0 - E) / E0, -1, 1) * 0.02; b.setLinvel({ x: v.x * k, y: v.y * k, z: 0 }, true); } const t = b.translation(); this.bob!.set(t.x, t.y, t.z); m.bob = [t.x, t.y, t.z]; } else m.bob = null;
  }

  // ---- the sun
  grab() { this.dragging = true; this.vAz = 0; }
  turn(dAz: number, dEl: number) {
    if (this.rewind || this.next) return; this.tAz += dAz; this.moved += Math.abs(dAz) + Math.abs(dEl); const r = ui().phase === 'home' ? [24, 40] : this.L.el; if (!r) { this.tEl = clamp(this.tEl + dEl * 0.06, this.L.sun[1] - 1.2, this.L.sun[1] + 1.2); return; }
    const over = this.tEl < r[0] ? r[0] - this.tEl : this.tEl > r[1] ? this.tEl - r[1] : 0; this.tEl = clamp(this.tEl + dEl * (over ? 0.25 / (1 + over) : 1), r[0] - 4, r[1] + 4);
  }
  release(vAz: number) { this.dragging = false; if (ui().phase === 'home') { const aim = this.tAz + clamp(vAz, -500, 500) * 0.12; let h = ((Math.round(-aim / 30) - 1) % 12 + 12) % 12; if (h >= save.open) { const d0 = ((h - (save.open - 1)) % 12 + 12) % 12, d1 = (12 - h) % 12; h = d0 <= d1 ? save.open - 1 : 0; } this.tAz += wrap(-30 * (h + 1) - this.tAz); this.pick(h); } else this.vAz = clamp(vAz, -160, 160) * 0.35; }
  private pick(h: number) { if (h !== ui().hour) { setUi({ hour: h }); setRoot(h); haptic('light'); } this.hour = h; }
  private sun(dt: number) {
    const p = ui().phase, r = p === 'home' ? [24, 40] : this.L.el ?? [this.L.sun[1], this.L.sun[1]]; if (!this.dragging) { this.tAz += this.vAz * dt; this.vAz *= Math.exp(-dt * 7); const k = clamp(this.tEl, r[0], r[1]); this.tEl = lerp(this.tEl, k, 1 - Math.exp(-dt * 12)); }
    const f = 1 - Math.exp(-dt * (p === 'home' && !this.dragging ? 9 : 26)); this.az += (this.tAz - this.az) * f; this.el += (this.tEl - this.el) * f; const i = Math.round(this.az / 7.5); if (i !== this.tickI) { this.tickI = i; if (this.grow > 0.8) { sfx.tick(i, (this.el - 20) / 45); haptic('tick'); } }
    if (p === 'home' && this.dragging) { const h = ((Math.round(-this.az / 30) - 1) % 12 + 12) % 12; if (h !== ui().hour) { setUi({ hour: h }); haptic('light'); } }
  }

  frame(dt: number) { this.acc += Math.min(dt, 0.1); let n = 0; while (this.acc >= STEP && n++ < 7) { this.acc -= STEP; this.step(STEP); } if (n >= 7) this.acc = 0; }
  private step(dt: number) {
    // scenery rises and sinks on one spring
    const aim = this.next ? 0 : 1; if (this.next) { this.grow += (aim - this.grow) * (1 - Math.exp(-dt * 11)); this.growV = 0; this.spin += dt * 1.2; if (this.grow < 0.015) { const f = this.next; this.next = null; this.grow = 0.01; f(); sfx.rise(); } } else { this.growV += ((aim - this.grow) * 120 - this.growV * 15) * dt; this.grow += this.growV * dt; this.spin *= Math.exp(-dt * 3); }
    const p = ui().phase; if (this.rewind) { this.stepBack(); return; } this.sun(dt); if (p === 'end') { this.sunset = Math.min(1, this.sunset + dt * 0.22); return; }
    if (p === 'home') { if (this.mood !== 'sleep') this.mood = 'sleep'; return; } this.t += dt; this.movers(dt);
    if (this.mood === 'dive') { this.dive += dt; const k = 1 - Math.exp(-dt * 7); this.x += (this.L.hatch[0] - this.x) * k; this.z += (this.L.hatch[1] - this.z) * k; if (this.dive > 0.95) this.finish(); return; } if (this.mood === 'gone') return; this.creature(dt);
    if (this.n++ % 3 === 0) this.hist.push({ az: this.az, el: this.el, x: this.x, z: this.z, t: this.t, heat: this.heat, bob: this.body ? [...Object.values(this.body.translation()), ...Object.values(this.body.linvel()), ...Object.values(this.body.rotation())] : null }); if (this.hist.length > 400) this.hist.shift();
  }
  private creature(dt: number) {
    const s = this.shade; if (this.n % 2 === 0) s.cast(this.az, this.el); else s.dir.set(Math.sin(this.az * 0.0174533) * Math.cos(this.el * 0.0174533), Math.sin(this.el * 0.0174533), Math.cos(this.az * 0.0174533) * Math.cos(this.el * 0.0174533));
    const was = this.lit; this.lit = !s.dark(this.x, this.z); if (this.lit && !was && this.heat < 0.1) sfx.eek(); this.heat = clamp(this.heat + (this.lit ? dt / GRACE : -dt * 1.6), 0, 1.01); if (this.lit && Math.random() < dt * 22) this.emit('puff', { x: this.x, z: this.z, n: 1, kind: 'smoke' });
    if (this.heat >= 1) { this.emit('puff', { x: this.x, z: this.z, n: 16, kind: 'smoke' }); this.emit('burn', undefined); sfx.burn(); haptic('warning'); setTimeout(() => sfx.rewind(), 260); this.rewind = true; this.back = 0; setUi({ rewinding: true }); return; }
    this.calm -= dt; let c = s.snap(this.x, this.z), speed = 0, gx = this.x, gz = this.z; this.think -= dt;
    if (this.lit) { if (this.think <= 0 || this.mood !== 'run') { this.think = 0.08; this.path = s.flee(c); } while (this.path.length > 1 && Math.hypot(cx(this.path[0]) - this.x, cz(this.path[0]) - this.z) < CELLR) this.path.shift(); const r = this.path[Math.min(1, this.path.length - 1)]; if (r !== undefined) { gx = cx(r); gz = cz(r); speed = RUN; } this.mood = 'run'; }
    else if (this.calm <= 0) { if (this.mood === 'run') this.think = 0;
      if (this.think <= 0) { this.think = 0.1; const g = s.choose(c, this.got); if (g.kind !== this.goalKind && g.kind >= 0) { sfx.hum(); } if (g.kind >= 0 || s.dist[this.goal] > 1e8 || s.home[g.goal] + 1.2 < s.home[this.goal] || s.lit[this.goal] || s.depth[this.goal] < 2) this.goal = g.goal; this.goalKind = g.kind; this.path = []; if (s.dist[this.goal] < 1e8) { let q = this.goal, k = 0; while (q !== c && k++ < 400) { this.path.push(q); q = s.from[q]; } this.path.reverse(); } }
      while (this.path.length > 1 && Math.hypot(cx(this.path[0]) - this.x, cz(this.path[0]) - this.z) < CELLR) this.path.shift(); const k = this.path[Math.min(1, this.path.length - 1)]; if (k !== undefined) { gx = cx(k); gz = cz(k); speed = WALK; } if (this.goalKind >= 0) { const q = this.goalKind === 9 ? this.L.hatch : this.L.stars[this.goalKind]; if (Math.hypot(q[0] - this.x, q[1] - this.z) < 0.7) { gx = q[0]; gz = q[1]; } }
    }
    let dx = gx - this.x, dz = gz - this.z; const d = Math.hypot(dx, dz); if (d < 0.06) speed = 0; else { dx /= d; dz /= d; speed = Math.min(speed, d * 12); } const k = 1 - Math.exp(-dt * 14); this.vx += (dx * speed - this.vx) * k; this.vz += (dz * speed - this.vz) * k; const nx = this.x + this.vx * dt, nz = this.z + this.vz * dt; if (s.walk[ix(nx, nz)]) { this.x = nx; this.z = nz; } else if (s.walk[ix(nx, this.z)]) this.x = nx; else if (s.walk[ix(this.x, nz)]) this.z = nz; else { const q = s.snap(this.x, this.z); this.x += (cx(q) - this.x) * 0.2; this.z += (cz(q) - this.z) * 0.2; }
    const v = Math.hypot(this.vx, this.vz); if (!this.lit) this.mood = v > 0.35 ? 'walk' : 'idle'; if (v > 0.3) { const a = Math.atan2(this.vx, this.vz); this.face += Math.atan2(Math.sin(a - this.face), Math.cos(a - this.face)) * (1 - Math.exp(-dt * 12)); } if ((this.stepAcc += v * dt) > 0.62) { this.stepAcc = 0; sfx.step(); }
    this.L.stars.forEach((q, i) => { if (!(this.got & (1 << i)) && Math.hypot(q[0] - this.x, q[1] - this.z) < 0.68) { this.got |= 1 << i; setUi({ stars: this.got }); this.emit('star', i); this.emit('puff', { x: q[0], z: q[1], n: 12, kind: 'spark' }); sfx.star(i); haptic('medium'); this.think = 0; } });
    if (Math.hypot(this.L.hatch[0] - this.x, this.L.hatch[1] - this.z) < 0.85) { this.mood = 'dive'; this.dive = 0; sfx.win(); haptic('success'); this.emit('win', undefined); }
    if (ui().hint) { const h = this.hour; if ((h === 0 && this.moved > 50) || (h === 2 && this.moved > 90)) setUi({ hint: h === 0 && this.moved < 200 ? 'The night only walks in the dark' : '' }); }
  }
  private stepBack() { // time runs backwards until the last calm moment
    this.back++; for (let i = 0; i < (this.back < 10 ? 0 : this.back < 22 ? 1 : 2); i++) { const s = this.hist.pop(); if (!s) break; this.az = this.tAz = s.az; this.el = this.tEl = s.el; this.x = s.x; this.z = s.z; this.t = s.t; this.heat = s.heat; if (s.bob && this.body) { const b = s.bob; this.body.setTranslation({ x: b[0], y: b[1], z: b[2] }, true); this.body.setLinvel({ x: b[3], y: b[4], z: b[5] }, true); this.body.setRotation({ x: b[6], y: b[7], z: b[8], w: b[9] }, true); } }
    this.movers(0); this.tickI = Math.round(this.az / 7.5); const calm = this.hist.slice(-24); if ((this.back > 34 && this.heat <= 0 && calm.every((h) => h.heat <= 0)) || !this.hist.length) { this.rewind = false; this.heat = 0; this.lit = false; this.vAz = 0; this.vx = this.vz = 0; this.calm = 0.35; this.dragging = false; this.shade.cast(this.az, this.el); this.goal = this.shade.snap(this.x, this.z); setUi({ rewinding: false }); }
  }
  private finish() { this.mood = 'gone'; const h = this.hour; save.stars[h] |= this.got | FINISHED; save.open = Math.min(12, Math.max(save.open, h + 2)); persist(); if (h === 11 && !save.done) { save.done = true; persist(); } setUi({ phase: 'won', stars: this.got }); }
  ending() { setUi({ phase: 'end', hint: '' }); this.sunset = 0; sfx.win(); }
  get busy() { return !!this.next; }
}
const CELLR = 0.3; void N;
export const game = new Game();
