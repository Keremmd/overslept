declare module '*.glb?inline' { const uri: string; export default uri; }
declare module '*.woff2?inline' { const uri: string; export default uri; }
declare const __BOT__: boolean;
interface Window { webkit?: { messageHandlers?: Record<string, { postMessage(v: unknown): void }> }; __g?: any }
