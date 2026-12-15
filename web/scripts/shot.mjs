// Geliştirme yardımcı betiği: node scripts/shot.mjs <url> <çıktı> [w] [h] [bekle ms] [js]
import { chromium } from 'playwright';
const [url, out, w = 402, h = 874, wait = 1500, js] = process.argv.slice(2);
const b = await chromium.launch({ channel: 'chromium', args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 2, hasTouch: true });
p.on('console', (m) => ['error', 'warning'].includes(m.type()) && console.log(m.type(), m.text().slice(0, 600))); p.on('pageerror', (e) => console.log('HATA', e.message.slice(0, 900), e.stack?.slice(0, 400)));
await p.goto(url); await p.waitForTimeout(+wait);
const times = (js ?? '').split('@@'); for (let i = 0; i < times.length; i++) { if (times[i]) { const r = await p.evaluate(times[i]); if (r !== undefined) console.log(JSON.stringify(r)); await p.waitForTimeout(+(process.env.STEP ?? 1200)); } await p.screenshot({ path: times.length > 1 ? `${out}_${i}.png` : `${out}.png` }); }
await b.close();
