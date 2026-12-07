// Records the 3D-simulation demo clips (S12-S15) from the real Next.js dashboard, fed by
// sim_gateway.py. Every clip carries a visible "3D SIMULATION" badge.
//   python3 sim_gateway.py &
//   (cd dashboard && DATA_SOURCE=gateway GATEWAY_URL=http://127.0.0.1:8099 npx next dev -p 3000) &
//   node record_3d_demo.js <outdir>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || 'footage';
const SIM = 'http://127.0.0.1:8099/sim/';
const sim = s => fetch(SIM + s).catch(() => {});
const sleep = ms => new Promise(r => setTimeout(r, ms));

const BADGE = `
(() => { if (document.getElementById('sg-sim-badge')) return;
  const s = document.createElement('style');
  s.textContent = 'nextjs-portal,[data-nextjs-toast],#__next-build-watcher{display:none!important}';
  document.head.appendChild(s);
  const b = document.createElement('div'); b.id = 'sg-sim-badge';
  b.textContent = '3D SIMULATION · ระบบจำลอง (ของจริงสาธิตในวันนำเสนอ)';
  Object.assign(b.style, {position:'fixed', right:'28px', bottom:'26px', zIndex:99999, background:'#2563EB', color:'#fff',
    font:'600 20px "IBM Plex Sans Thai", Inter, sans-serif', padding:'10px 18px', borderRadius:'8px', boxShadow:'0 6px 24px rgba(0,0,0,.18)'});
  document.body.appendChild(b); })();`;

async function clip(browser, name, url, script) {
  const dir = fs.mkdtempSync('/tmp/rec-');
  const ctx = await browser.newContext({ viewport: { width: 1920, height: 1080 }, recordVideo: { dir, size: { width: 1920, height: 1080 } } });
  const tc = Date.now();
  const p = await ctx.newPage();
  await p.goto(url, { waitUntil: 'networkidle' });
  await p.evaluate(BADGE);
  await sleep(5000);                       // let the 3D scene settle; trimmed off later
  const t0 = Date.now();
  await script(p);
  const used = (Date.now() - t0) / 1000;
  const v = p.video(); await ctx.close();
  const src = await v.path(); const dst = path.join(OUT, name + '.webm');
  fs.renameSync(src, dst);
  fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify({ start_trim_s: (t0 - tc) / 1000, length_s: used }));
  console.log(name, used.toFixed(1) + 's');
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const home = 'http://localhost:3000/';
  await sim('normal');
  // S12: live overview, values ticking
  await clip(b, 'S12', home, async p => { await sleep(9000); });
  // S13: 3D room, switch camera presets
  await clip(b, 'S13', home, async p => {
    await sleep(2500); await p.click('text=โฟกัสเตียง', { timeout: 3000 }).catch(() => {});
    await sleep(3500); await p.click('text=โฟกัสบอร์ด', { timeout: 3000 }).catch(() => {}); await sleep(3500);
  });
  // S14: mute on -> off
  await clip(b, 'S14', home, async p => { await sleep(2500); await sim('mute'); await sleep(11000); await sim('normal'); await sleep(6000); });
  // S15: alarm -> flag raised -> ack -> flag down
  await clip(b, 'S15', home, async p => {
    await p.click('text=โฟกัสบอร์ด', { timeout: 3000 }).catch(() => {});
    await sleep(2500); await sim('alarm'); await sleep(13000); await sim('ack'); await sleep(7000);
  });
  await sim('normal');
  await b.close();
})();
