#!/usr/bin/env node
// Turns your GIF masters (media/gifs/<exercise-slug>.gif) into what the site serves:
//   public/media/exercises/<slug>.gif          the GIF itself (fallback)
//   public/media/exercises/<slug>.webp         animated WebP copy (smaller, served first)
//   public/media/exercises/<slug>-poster.webp  first frame, for thumbnails and reduced motion
// Skips files that are already up to date. Run: npm run media
import { copyFile, mkdir, readdir, stat, unlink } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join, basename } from 'node:path';
import sharp from 'sharp';

const SRC = 'media/gifs';
const OUT = 'public/media/exercises';
const POSTER_WIDTH = 480;

const kb = (bytes) => `${Math.round(bytes / 1024)} KB`;
const newer = async (a, b) => !existsSync(b) || (await stat(a)).mtimeMs > (await stat(b)).mtimeMs;

await mkdir(OUT, { recursive: true });
const gifs = existsSync(SRC) ? (await readdir(SRC)).filter((f) => f.toLowerCase().endsWith('.gif')) : [];

if (!gifs.length) {
  console.log(`media: no GIFs in ${SRC}/ yet; pages will show placeholders.`);
}

let gifBytes = 0;
let webpBytes = 0;
for (const file of gifs) {
  const slug = basename(file, '.gif').toLowerCase();
  if (!/^[a-z0-9-]+$/.test(slug)) {
    console.warn(`media: skipping "${file}": name it after the exercise slug, e.g. shoulder-taps.gif`);
    continue;
  }
  const src = join(SRC, file);
  const gif = join(OUT, `${slug}.gif`);
  const webp = join(OUT, `${slug}.webp`);
  const poster = join(OUT, `${slug}-poster.webp`);

  if (await newer(src, gif)) await copyFile(src, gif);
  if (await newer(src, webp)) {
    await sharp(src, { animated: true }).webp({ quality: 72, effort: 5, loop: 0 }).toFile(webp);
  }
  if (await newer(src, poster)) {
    await sharp(src, { pages: 1 }).resize({ width: POSTER_WIDTH, withoutEnlargement: true }).webp({ quality: 78 }).toFile(poster);
  }

  const g = (await stat(gif)).size;
  const w = (await stat(webp)).size;
  gifBytes += g;
  webpBytes += w;
  console.log(`media: ${slug}  gif ${kb(g)} → webp ${kb(w)}`);
}

// Remove outputs whose GIF master was deleted.
const masters = new Set(gifs.map((f) => basename(f, '.gif').toLowerCase()));
for (const out of await readdir(OUT)) {
  if (out.startsWith('.')) continue;
  const slug = out.replace(/(-poster)?\.(gif|webp)$/, '');
  if (!masters.has(slug)) await unlink(join(OUT, out));
}

if (gifs.length) {
  console.log(`media: ${gifs.length} exercises, GIFs ${kb(gifBytes)}, WebP copies ${kb(webpBytes)}`);
}
