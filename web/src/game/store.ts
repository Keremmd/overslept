import { useSyncExternalStore } from 'react';
export interface Ui { phase: 'load' | 'home' | 'play' | 'won' | 'end'; hour: number; stars: number; hint: string; rewinding: boolean }
let s: Ui = { phase: 'load', hour: 0, stars: 0, hint: '', rewinding: false }; const subs = new Set<() => void>();
export const ui = () => s; export function setUi(p: Partial<Ui>) { for (const k in p) if ((s as any)[k] !== (p as any)[k]) { s = { ...s, ...p }; subs.forEach((f) => f()); return; } }
export const useUi = <T,>(f: (u: Ui) => T) => useSyncExternalStore((c) => (subs.add(c), () => subs.delete(c)), () => f(s));
