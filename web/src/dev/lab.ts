import { loadAssets, names } from '../game/assets'; import { solve, tune } from './solve'; import { drive, perform, place, plan, replay, still, swing } from './plan';
await loadAssets(); window.__g = { solve, tune, names, drive, perform, place, plan, replay, still, swing }; document.body.textContent = 'lab';
