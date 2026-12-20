#!/usr/bin/env node
// Draws the home-screen icons into public/icons/. Run once after changing the design: npm run icons
// Full-bleed squares: iOS and Android round the corners themselves. The "T" stays inside the
// centre 60%, so the same picture also works as a maskable icon.
import { mkdir } from 'node:fs/promises';
import sharp from 'sharp';

const svg = (size) => `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 64 64">
  <rect width="64" height="64" fill="#1c1c1c"/>
  <path d="M19 20h26v6.5H35.3V45h-6.6V26.5H19z" fill="#12c92f"/>
</svg>`;

await mkdir('public/icons', { recursive: true });
for (const [name, size] of [
  ['icon-192.png', 192],
  ['icon-512.png', 512],
  ['apple-touch-icon.png', 180],
]) {
  await sharp(Buffer.from(svg(size))).png({ compressionLevel: 9 }).toFile(`public/icons/${name}`);
  console.log(`public/icons/${name}`);
}
