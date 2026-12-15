// Everything is synthesised. Turning the sun plays the dial like a music box.
import { save } from './save';
let ac: AudioContext | null = null, fx: GainNode, mus: GainNode, wet: GainNode, noise: AudioBuffer, lastTick = 0;
const hz = (m: number) => 440 * 2 ** ((m - 69) / 12), SC = [0, 2, 4, 7, 9], CH = [[0, 7, 14, 16], [-3, 4, 12, 16], [5, 12, 16, 21], [-5, 2, 14, 19]]; let root = 57, bar = 0;
export function unlock() {
  if (ac) { if (ac.state !== 'running') void ac.resume(); return; } try { ac = new AudioContext({ latencyHint: 'interactive' }); } catch { return; }
  const out = ac.createDynamicsCompressor(); out.threshold.value = -16; out.connect(ac.destination); fx = ac.createGain(); mus = ac.createGain(); fx.connect(out); mus.connect(out);
  noise = ac.createBuffer(2, ac.sampleRate * 2.6, ac.sampleRate); for (let c = 0; c < 2; c++) { const d = noise.getChannelData(c); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.exp((-3.6 * i) / d.length); }
  const rv = ac.createConvolver(); rv.buffer = noise; wet = ac.createGain(); wet.gain.value = 0.5; wet.connect(rv).connect(out); fx.connect(wet); mus.connect(wet); volumes(); pad(); setInterval(pad, 7000);
}
export function volumes() { if (!ac) return; fx.gain.setTargetAtTime(save.sound ? 0.7 : 0, ac.currentTime, 0.03); mus.gain.setTargetAtTime(save.music ? 0.5 : 0, ac.currentTime, 0.3); }
export const suspend = (on: boolean) => { if (ac) void (on ? ac.suspend() : ac.resume()); };
export const setRoot = (hour: number) => { root = [57, 59, 55, 52][Math.floor(hour / 3)] ?? 52; };
function note(f: number, t: number, d: number, g: number, type: OscillatorType = 'sine', dst: AudioNode = fx, a = 0.004, to?: number) { if (!ac) return; const o = ac.createOscillator(), v = ac.createGain(); o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + d); v.gain.setValueAtTime(0.0001, t); v.gain.linearRampToValueAtTime(g, t + a); v.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(v).connect(dst); o.start(t); o.stop(t + d + 0.03); }
const bell = (m: number, t: number, g: number, d = 0.9) => { note(hz(m), t, d, g); note(hz(m) * 3.98, t, d * 0.22, g * 0.3); note(hz(m) * 2, t, d * 0.5, g * 0.18, 'triangle'); };
function pad() { if (!ac || ac.state !== 'running' || !save.music) return; const t = ac.currentTime + 0.05, c = CH[bar++ % 4]; c.forEach((n, i) => { const f = ac!.createBiquadFilter(); f.type = 'lowpass'; f.frequency.setValueAtTime(380, t); f.frequency.linearRampToValueAtTime(980, t + 3.4); f.frequency.linearRampToValueAtTime(320, t + 8); f.connect(mus); for (const k of [-4, 5]) { const o = ac!.createOscillator(), v = ac!.createGain(); o.type = 'sawtooth'; o.frequency.value = hz(root - 12 + n); o.detune.value = k + i; v.gain.setValueAtTime(0.0001, t); v.gain.linearRampToValueAtTime(0.028, t + 2.8); v.gain.linearRampToValueAtTime(0.0001, t + 8.4); o.connect(v).connect(f); o.start(t); o.stop(t + 8.6); } }); if (bar % 2) [3, 1, 2].forEach((k, i) => bell(root + 12 + SC[(bar + k) % 5], t + 1.6 + i * 1.15, 0.035, 2)); }
const on = <A extends unknown[]>(f: (t: number, ...a: A) => void) => (...a: A) => { if (ac && ac.state === 'running' && save.sound) f(ac.currentTime, ...a); };
export const sfx = {
  tick: on((t, i: number, hi: number) => { if (t - lastTick < 0.035) return; lastTick = t; const n = ((i % 10) + 10) % 10; bell(root + 12 + SC[n % 5] + (n > 4 ? 12 : 0), t, 0.1 + hi * 0.03, 0.55); }),
  star: on((t, k: number) => [0, 2, 4, 5].forEach((n, i) => bell(root + 24 + SC[n % 5] + (n > 4 ? 12 : 0) + k * 2, t + i * 0.075, 0.17, 1.4))),
  step: on((t) => note(170 + Math.random() * 40, t, 0.05, 0.05, 'sine', fx, 0.004, 110)),
  eek: on((t) => { note(620, t, 0.16, 0.12, 'triangle', fx, 0.01, 940); }),
  hum: on((t) => { note(330, t, 0.12, 0.09, 'triangle', fx, 0.02, 400); note(440, t + 0.13, 0.16, 0.09, 'triangle', fx, 0.02, 520); }),
  burn: on((t) => { const s = ac!.createBufferSource(), f = ac!.createBiquadFilter(), v = ac!.createGain(); s.buffer = noise; f.type = 'bandpass'; f.frequency.setValueAtTime(3200, t); f.frequency.exponentialRampToValueAtTime(500, t + 0.6); v.gain.setValueAtTime(0.35, t); v.gain.exponentialRampToValueAtTime(0.001, t + 0.7); s.connect(f).connect(v).connect(fx); s.start(t); s.stop(t + 0.75); }),
  rewind: on((t) => note(240, t, 0.8, 0.1, 'triangle', fx, 0.2, 900)),
  win: on((t) => { [0, 1, 2, 3, 4, 5, 7, 9].forEach((n, i) => bell(root + SC[n % 5] + 12 * Math.floor(n / 5) + 12, t + i * 0.085, 0.16, 2)); note(hz(root - 12), t, 2.4, 0.2, 'triangle', fx, 0.05); }),
  ui: on((t) => bell(root + 19, t, 0.12, 0.3)), rise: on((t) => { for (let i = 0; i < 5; i++) note(90 + i * 22, t + i * 0.07, 0.22, 0.09, 'triangle', fx, 0.01, 60 + i * 18); }),
};
