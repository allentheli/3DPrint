// node tools/lineart/lineart.mjs <jobs.json>
// Each job: {glb, out, w, h, az, el, scale, center?}; writes <out>-id.png, -normal.png, -depth.png and -names.json.
// Needs three.js here (npm install in tools/lineart) and the preinstalled Playwright Chromium.
import http from 'http';
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const root = path.dirname(new URL(import.meta.url).pathname);
const threeDir = path.join(root, 'node_modules', 'three');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
let current = null;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.glb': 'model/gltf-binary' };
const srv = http.createServer((req, res) => {
  const p = decodeURIComponent(req.url.split('?')[0]);
  let f;
  if (p === '/scene.glb') f = path.resolve(current.glb);
  else if (p.startsWith('/three/')) f = path.join(threeDir, p.slice('/three/'.length));
  else f = path.join(root, p);
  fs.readFile(f, (err, data) => {
    if (err) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); res.end(data);
  });
}).listen(0, '127.0.0.1');
await new Promise((r) => srv.on('listening', r));
const port = srv.address().port;
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const job of jobs) {
  current = job;
  const page = await browser.newPage({ viewport: { width: job.w, height: job.h } });
  page.on('console', (m) => { if (m.type() === 'error') console.log('console:', m.text()); });
  const c = job.center ? job.center.join(',') : '';
  await page.goto(`http://127.0.0.1:${port}/lineart.html?w=${job.w}&h=${job.h}&az=${job.az}&el=${job.el}&scale=${job.scale}&center=${c}`);
  await page.waitForFunction(() => document.title === 'done' || document.title.startsWith('error'), null, { timeout: 300000 });
  const t = await page.title();
  if (t !== 'done') { console.log(job.out, t); await page.close(); continue; }
  const r = await page.evaluate(() => window.result);
  for (const k of ['id', 'normal', 'depth']) fs.writeFileSync(`${job.out}-${k}.png`, Buffer.from(r[k].split(',')[1], 'base64'));
  fs.writeFileSync(`${job.out}-names.json`, JSON.stringify({ names: r.names, near: r.near, far: r.far }));
  await page.close();
  console.log('rendered', job.out);
}
await browser.close(); srv.close();
