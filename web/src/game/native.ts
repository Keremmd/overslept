export type Haptic = 'tick' | 'light' | 'medium' | 'success' | 'warning';
export const haptic = (k: Haptic) => { try { window.webkit?.messageHandlers?.haptic?.postMessage(k); } catch { /* web */ } };
