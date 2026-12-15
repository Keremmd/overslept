export interface Save { stars: number[]; open: number; sound: boolean; music: boolean; done: boolean }
const KEY = 'overslept.v1', base: Save = { stars: Array(12).fill(0), open: 1, sound: true, music: true, done: false };
/** stars[i]: bit mask of the stars found in hour i. -1 bit 8 marks the hour as finished. */
export const save: Save = (() => { try { return { ...base, ...JSON.parse(localStorage.getItem(KEY) ?? '{}') }; } catch { return { ...base }; } })();
export const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch { /* private tab */ } };
export const FINISHED = 8; export const count = (m: number) => (m & 1) + ((m >> 1) & 1) + ((m >> 2) & 1);
export const total = () => save.stars.reduce((a, m) => a + count(m), 0);
