// node tools/render3d/render.mjs <scene.glb> <out.png> [az] [el] [w] [h] [focus] [night] [exposure]
// A mock-up picture of one of our GLB models (the mockup-*.glb files the tools write). Needs three.js here, once per
// session: (cd tools/render3d && npm install). Uses the preinstalled Playwright Chromium.
//   az, el   camera turn and tilt in degrees (az -20 el 12 is a good standing view; el 35 looks down on a box)
//   w, h     picture size in pixels
//   focus    xmin,ymin,xmax,ymax[,z] in model mm (x right, y up) to frame part of the scene; empty frames it all
//   night    1 for a dark room where parts named glow* light up (lamps)
//   exposure brightness, default 1.05 (lower keeps pale colours from washing out)
// Mesh names pick materials (view.html): 'gold' and 'palegold' are metallic; anything else keeps its GLB color.
import http from 'http';
import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const [glb, out, az = '0', el = '8', w = '1200', h = '1600', focus = '', night = '0', exposure = '1.05'] = process.argv.slice(2);
const root = path.dirname(new URL(import.meta.url).pathname);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.glb': 'model/gltf-binary' };
const srv = http.createServer((req, res) => {
  let p = decodeURIComponent(req.url.split('?')[0]);
  const f = p === '/scene.glb' ? path.resolve(glb) : path.join(root, p);
  fs.readFile(f, (err, data) => {
    if (err) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); res.end(data);
  });
}).listen(0, '127.0.0.1');
await new Promise((r) => srv.on('listening', r));
const port = srv.address().port;
const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: +w, height: +h } });
page.on('console', (m) => { if (m.type() === 'error') console.log('console:', m.text()); });
await page.goto(`http://127.0.0.1:${port}/view.html?az=${az}&el=${el}&w=${w}&h=${h}&focus=${focus}&night=${night}&exposure=${exposure}`);
await page.waitForFunction(() => document.title === 'done' || document.title.startsWith('error'), null, { timeout: 240000 });
const t = await page.title();
if (t !== 'done') console.log(t);
await page.locator('canvas').screenshot({ path: out });
await browser.close(); srv.close();
console.log('wrote', out);
