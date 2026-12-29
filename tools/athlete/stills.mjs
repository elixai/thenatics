// Makes the athlete's still pictures (thumbnails, and what shows while he loads or when a phone can't show 3D):
//   public/media/athlete/stills/<exercise>.webp       square
//   public/media/athlete/stills/<exercise>-wide.webp  for the top of a workout page
// Needs Chrome (set CHROME to its path if it isn't found). Run from the repo: node tools/athlete/stills.mjs [exercise…]
import puppeteer from 'puppeteer-core';
import sharp from 'sharp';
import { existsSync, mkdirSync, readdirSync, statSync, unlinkSync } from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '../..');
const out = path.join(root, 'public/media/athlete/stills');
const chrome = [process.env.CHROME, '/usr/bin/google-chrome', '/usr/bin/chromium', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe'].find((p) => p && existsSync(p));
if (!chrome) throw new Error('Chrome not found: set CHROME to its path');
mkdirSync(out, { recursive: true });

process.chdir(root);
const { dev } = await import('astro');
const server = await dev({ root, logLevel: 'error', server: { port: 4399 } });
try {
  const url = `http://localhost:${server.address.port}/athlete/`;
  const browser = await puppeteer.launch({ executablePath: chrome, headless: true, args: ['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'], protocolTimeout: 300_000 });
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.error('page:', e.message));
  await page.setViewport({ width: 600, height: 900, deviceScaleFactor: 2 });
  await page.goto(url);
  await page.waitForFunction('window.preview', { timeout: 120_000 });
  const only = process.argv.slice(2);
  const ids = await page.evaluate(() => preview.moves.map((m) => m.id));
  for (const [kind, w, h] of [['', 480, 480], ['-wide', 480, 270]]) {
    await page.evaluate((w, h) => Object.assign(document.getElementById('place').style, { width: `${w}px`, height: `${h}px`, aspectRatio: 'auto' }), w, h);
    await new Promise((r) => setTimeout(r, 400));
    for (const id of ids) {
      if (only.length && !only.includes(id)) continue;
      const png = await page.evaluate((id) => { const m = preview.moves.find((m) => m.id === id); return preview.athlete.still(m, m.still ?? 0); }, id);
      const file = path.join(out, `${id}${kind}.webp`);
      await sharp(Buffer.from(png.split(',')[1], 'base64')).resize(kind ? 780 : 640).webp({ quality: 80, alphaQuality: 85, effort: 6 }).toFile(file);
      console.log(path.relative(root, file), `${Math.round(statSync(file).size / 1024)} KB`);
    }
  }
  await browser.close();
  for (const f of readdirSync(out)) if (!ids.includes(f.replace(/(-wide)?\.webp$/, ''))) unlinkSync(path.join(out, f));
} finally {
  await server.stop();
}
process.exit(process.exitCode ?? 0);
