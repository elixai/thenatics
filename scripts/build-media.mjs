#!/usr/bin/env node
// Turns your PNG masters (media/png/) into what the site serves:
//   public/media/exercises/<slug>.webp         the clip (animated WebP, or a still)
//   public/media/exercises/<slug>-poster.webp  first frame, for thumbnails and reduced motion
//
// A master is either
//   media/png/<slug>.png   one PNG: a still image or an animated PNG (APNG), or
//   media/png/<slug>/      a folder of PNG frames, played in file-name order (0001.png, 0002.png …)
//                          at 10 frames a second, or at the rate written in <slug>/fps.txt.
//
// Each clip is encoded lossy, and also lossless when that comes out smaller (flat graphics often
// do). Frames wider than 480 px are scaled down. The PNGs stay in the repo as masters and aren't
// published. A clip is re-encoded only when its PNGs or these settings change: .cache/clips-manifest.json
// remembers what each clip was made from, and the deploy workflow caches it with the clips.
// Run: npm run media
import { mkdir, readdir, readFile, stat, unlink, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join, extname, basename } from 'node:path';
import { createHash } from 'node:crypto';
import sharp from 'sharp';
import UPNG from 'upng-js';

const SRC = 'media/png';
const OUT = 'public/media/exercises';
const MAX_WIDTH = 480;
const POSTER_WIDTH = 480;
const DEFAULT_FPS = 10;
const LOSSY = { quality: 75, alphaQuality: 90, effort: 5 };
const MANIFEST = '.cache/clips-manifest.json'; // outside public/, so it isn't published
// Change this when the encoding below changes, so every clip is made again.
const SETTINGS = `v1 width ${MAX_WIDTH} poster ${POSTER_WIDTH} fps ${DEFAULT_FPS} ${JSON.stringify(LOSSY)}`;

const kb = (bytes) => `${Math.round(bytes / 1024)} KB`;
const SLUG = /^[a-z0-9-]+$/;
const byName = (a, b) => a.localeCompare(b, 'en', { numeric: true });

/** Every master in media/png/, with the files it's made of. */
async function findMasters() {
  if (!existsSync(SRC)) return [];
  const masters = [];
  for (const entry of (await readdir(SRC, { withFileTypes: true })).sort((a, b) => byName(a.name, b.name))) {
    if (entry.name.startsWith('.')) continue;
    if (entry.isDirectory()) {
      const dir = join(SRC, entry.name);
      const frames = (await readdir(dir)).filter((f) => extname(f).toLowerCase() === '.png').sort(byName);
      if (!frames.length) {
        console.warn(`media: skipping "${entry.name}/": no PNG frames in it`);
        continue;
      }
      masters.push({ slug: entry.name, kind: 'frames', dir, files: frames.map((f) => join(dir, f)) });
    } else if (extname(entry.name).toLowerCase() === '.png') {
      masters.push({ slug: basename(entry.name, extname(entry.name)), kind: 'png', files: [join(SRC, entry.name)] });
    }
  }
  return masters.filter((m) => {
    if (SLUG.test(m.slug)) return true;
    console.warn(`media: skipping "${m.slug}": name it after the exercise slug, e.g. shoulder-taps.png`);
    return false;
  });
}

/** True when a PNG holds an animation (it has an acTL chunk before its image data). */
function isAnimatedPng(buf) {
  for (let at = 8; at + 8 <= buf.length; ) {
    const length = buf.readUInt32BE(at);
    const type = buf.toString('latin1', at + 4, at + 8);
    if (type === 'acTL') return true;
    if (type === 'IDAT') return false;
    at += 12 + length;
  }
  return false;
}

/** One frame, scaled down to MAX_WIDTH if wider, as an uncompressed PNG ready to join. */
const prepare = (input, options) =>
  sharp(input, options).resize({ width: MAX_WIDTH, withoutEnlargement: true }).png({ compressionLevel: 0 }).toBuffer();

/**
 * The master's frames (already scaled) and each frame's duration in milliseconds.
 * Frames are scaled one by one because sharp can't resize an image it has just joined.
 */
async function load(master) {
  if (master.kind === 'frames') {
    const fpsFile = join(master.dir, 'fps.txt');
    const fps = existsSync(fpsFile) ? Number((await readFile(fpsFile, 'utf8')).trim()) : DEFAULT_FPS;
    if (!(fps > 0 && fps <= 60)) throw new Error(`${fpsFile}: expected a frame rate between 1 and 60`);
    const sizes = await Promise.all(master.files.map((f) => sharp(f).metadata()));
    const odd = sizes.findIndex((s) => s.width !== sizes[0].width || s.height !== sizes[0].height);
    if (odd > 0) throw new Error(`${master.files[odd]} is ${sizes[odd].width}×${sizes[odd].height}; every frame must match the first (${sizes[0].width}×${sizes[0].height})`);
    return { frames: await Promise.all(master.files.map((f) => prepare(f))), delays: master.files.map(() => Math.round(1000 / fps)) };
  }

  const buf = await readFile(master.files[0]);
  if (!isAnimatedPng(buf)) return { frames: [await prepare(buf)], delays: [0] };

  // Animated PNG: libvips reads only its first frame, so decode every frame here
  // (UPNG applies each frame's disposal and blending).
  const png = UPNG.decode(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length));
  const raw = { width: png.width, height: png.height, channels: 4 };
  const frames = await Promise.all(UPNG.toRGBA8(png).map((f) => prepare(Buffer.from(f), { raw })));
  return { frames, delays: png.frames.map((f) => Math.max(20, Math.round(f.delay || 100))) };
}

/**
 * The smaller of a lossy and a lossless WebP of the clip, and which one it was.
 * Lossless is first tried at the fastest effort (it's about ten times slower than lossy and rarely
 * wins for filmed clips); only when it already beats lossy is it encoded again at full effort.
 */
async function encode(frames, delays) {
  const animated = frames.length > 1;
  const image = () => (animated ? sharp(frames, { join: { animated: true } }) : sharp(frames[0]));
  const shared = animated ? { loop: 0, delay: delays } : {};
  const [lossy, quick] = await Promise.all([
    image().webp({ ...LOSSY, ...shared }).toBuffer(),
    image().webp({ lossless: true, effort: 1, ...shared }).toBuffer(),
  ]);
  if (quick.length >= lossy.length) return { data: lossy, mode: 'lossy' };
  const lossless = await image().webp({ lossless: true, effort: 5, ...shared }).toBuffer();
  return { data: lossless.length < quick.length ? lossless : quick, mode: 'lossless' };
}

/** A fingerprint of a clip's input files and the encoding settings. */
async function fingerprint(files) {
  const hash = createHash('sha1').update(SETTINGS);
  for (const f of files) hash.update(basename(f)).update(await readFile(f));
  return hash.digest('hex');
}

await mkdir(OUT, { recursive: true });
await mkdir('.cache', { recursive: true });
const manifest = existsSync(MANIFEST) ? JSON.parse(await readFile(MANIFEST, 'utf8')) : {};
const masters = await findMasters();

if (existsSync('media/gifs') && (await readdir('media/gifs')).some((f) => f.toLowerCase().endsWith('.gif'))) {
  console.warn('media: media/gifs/ is no longer read. Save clips as PNG in media/png/ instead (see README).');
}
if (!masters.length) console.log(`media: no PNGs in ${SRC}/ yet; pages will show placeholders.`);

const seen = new Set();
let pngBytes = 0;
let webpBytes = 0;
for (const master of masters) {
  if (seen.has(master.slug)) {
    console.warn(`media: "${master.slug}" has both a .png and a folder; using the first one found`);
    continue;
  }
  seen.add(master.slug);
  const webp = join(OUT, `${master.slug}.webp`);
  const poster = join(OUT, `${master.slug}-poster.webp`);
  const inputs = master.kind === 'frames' && existsSync(join(master.dir, 'fps.txt')) ? [...master.files, join(master.dir, 'fps.txt')] : master.files;

  const print = await fingerprint(inputs);
  let note = 'up to date';
  if (manifest[master.slug] !== print || !existsSync(webp) || !existsSync(poster)) {
    const { frames, delays } = await load(master);
    const { data, mode } = await encode(frames, delays);
    await writeFile(webp, data);
    await sharp(frames[0]).resize({ width: POSTER_WIDTH, withoutEnlargement: true }).webp({ quality: 78 }).toFile(poster);
    manifest[master.slug] = print;
    note = delays.length > 1 ? `${delays.length} frames, ${mode}` : `still, ${mode}`;
  }

  const p = (await Promise.all(master.files.map((f) => stat(f)))).reduce((sum, s) => sum + s.size, 0);
  const w = (await stat(webp)).size;
  pngBytes += p;
  webpBytes += w;
  console.log(`media: ${master.slug}  png ${kb(p)} → webp ${kb(w)}  (${note})`);
}

// Remove outputs whose master was deleted, and anything that isn't a WebP.
for (const out of await readdir(OUT)) {
  if (out.startsWith('.')) continue;
  const slug = out.replace(/(-poster)?\.[a-z]+$/, '');
  if (!seen.has(slug) || !out.endsWith('.webp')) await unlink(join(OUT, out));
}
for (const slug of Object.keys(manifest)) if (!seen.has(slug)) delete manifest[slug];
await writeFile(MANIFEST, JSON.stringify(manifest, null, 2) + '\n');

if (seen.size) {
  console.log(`media: ${seen.size} exercises, PNG masters ${kb(pngBytes)}, published WebP ${kb(webpBytes)}`);
}
