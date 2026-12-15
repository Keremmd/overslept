import * as THREE from 'three';
// One scene = two inks: light and shade. Six hours of three colours each, like a printed poster.
const P = {
  morning: { top: '#ff9478', bot: '#ffc9a0', lit: '#ffe9cf', side: '#ffbd97', shade: '#8a4bab', dark: '#6a3494', acc: '#f4503f', accS: '#4d2280', sun: '#fff4d6', deep: '#34196b', ink: '#4d2280' },
  midday: { top: '#0fa89d', bot: '#7fe0c2', lit: '#fff3a0', side: '#ffd750', shade: '#0d7480', dark: '#095a6c', acc: '#ff6a3d', accS: '#064455', sun: '#fffbe0', deep: '#04394c', ink: '#064455' },
  afternoon: { top: '#d9364f', bot: '#ff9a62', lit: '#ffd58a', side: '#ffa659', shade: '#6d2068', dark: '#521556', acc: '#fff4d8', accS: '#8f3a7c', sun: '#fff0b8', deep: '#3d0f47', ink: '#fff4d8' },
  dusk: { top: '#33308c', bot: '#c45fae', lit: '#ffc3d6', side: '#ee8fc4', shade: '#383a9c', dark: '#2a2a7c', acc: '#ffd45e', accS: '#1f1f62', sun: '#ffd98a', deep: '#15144a', ink: '#ffe6ee' },
  night: { top: '#070b26', bot: '#1d2a6b', lit: '#5a6bc9', side: '#4453a8', shade: '#182154', dark: '#111842', acc: '#8fa4ff', accS: '#0c1236', sun: '#ffe2a6', deep: '#050818', ink: '#e8ecff' },
};
export type Pal = Record<keyof typeof P.morning, THREE.Color>; const make = (p: typeof P.morning) => Object.fromEntries(Object.entries(p).map(([k, v]) => [k, new THREE.Color(v)])) as Pal;
export const PALS = { morning: make(P.morning), midday: make(P.midday), afternoon: make(P.afternoon), dusk: make(P.dusk), night: make(P.night) };
export const palOf = (h: number) => [PALS.morning, PALS.midday, PALS.afternoon, PALS.dusk][Math.floor(h / 3)] ?? PALS.dusk;
