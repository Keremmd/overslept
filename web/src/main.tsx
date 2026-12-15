import './ui/style.css';
import { useEffect, useState } from 'react'; import { createRoot } from 'react-dom/client'; import { Canvas } from '@react-three/fiber';
import { loadAssets } from './game/assets'; import { game } from './game/game'; import { PALS } from './game/palette'; import { unlock } from './game/audio'; import { ui, setUi } from './game/store'; import { Scene } from './scene/Scene'; import { Ui } from './ui/Ui';
function App() {
  const [s, set] = useState('load'); useEffect(() => { (async () => { try { await loadAssets(); await game.init(); game.home(undefined, true); set('in'); setTimeout(() => set('ok'), 900); if (__BOT__) window.__g = { game, ui, setUi, PALS }; } catch (e) { console.error(e); set('This phone could not open the game. Close it and try again.'); } })(); addEventListener('pointerdown', unlock); document.addEventListener('gesturestart', (e) => e.preventDefault()); }, []);
  const up = s === 'in' || s === 'ok'; return <>{up && <Canvas shadows="basic" flat dpr={Math.min(devicePixelRatio, 2.5)} gl={{ antialias: false, stencil: false, powerPreference: 'high-performance' }}><Scene /></Canvas>}{up && <Ui />}{s !== 'ok' && <div className={up ? 'load bye' : 'load'}>{s === 'load' || up ? '' : s}</div>}</>;
}
createRoot(document.getElementById('root')!).render(<App />);
