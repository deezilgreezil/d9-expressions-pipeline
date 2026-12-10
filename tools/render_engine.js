// Renders composites through the real engine in headless Chrome. Usage: node render_engine.js <jobs.json> <outdir>
const { chromium } = require('playwright-core');
const fs = require('fs'), path = require('path');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const out = process.argv[3]; fs.mkdirSync(out, {recursive: true});
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const page = await browser.newPage();
  const errs = []; page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); }); page.on('pageerror', e => errs.push(String(e)));
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/tools/harness.html');
  await page.evaluate(() => H.init());
  const t0 = Date.now(); let n = 0; const meta = [];
  for (const j of jobs) {
    try {
      const url = await page.evaluate(([s, c, z]) => H.png(s, c, z), [j.state, j.crop || null, j.size || 512]);
      fs.writeFileSync(path.join(out, j.file), Buffer.from(url.split(',')[1], 'base64')); n++; meta.push({file: j.file, state: j.state, ok: true});
    } catch (e) { meta.push({file: j.file, state: j.state, ok: false, error: String(e)}); }
  }
  fs.writeFileSync(path.join(out, '_render_log.json'), JSON.stringify({engine: 'live d9core.js core-2.1.0-candidate via studio-render.js v2.2.0, headless Chrome', ms: Date.now() - t0, rendered: n, errors: errs, jobs: meta}, null, 1));
  console.log('rendered', n, 'of', jobs.length, 'in', Date.now() - t0, 'ms; console errors', errs.length);
  await browser.close();
})();