#!/usr/bin/env node
// Turns your clip masters (media/clips/) into what the site serves:
//   public/media/exercises/<slug>.mp4          a moving clip: H.264, muted, looped by the page
//   public/media/exercises/<slug>.webp         a still picture, for exercises shown as a photo
//   public/media/exercises/<slug>-poster.webp  first frame, for thumbnails, loading and reduced motion
//
// A master is named after the exercise's slug (its file name in src/content/exercises/). A clip
// whose exercise doesn't exist yet stays in media/clips/ and is built once the exercise is added.
// A master is
//   media/clips/<slug>.mp4   the moving clip, already trimmed to its loop. Keep it at high quality
//                            (it isn't published); the site gets a smaller copy made from it.
//   media/clips/<slug>.webp  or .png: a still picture.
// Animated WebP or PNG masters and GIFs aren't used any more: supply moving clips as MP4.
//
// An exercise the 3D athlete performs (src/data/moves.yaml) doesn't use its clip, so that clip isn't built;
// its master stays in media/clips/.
//
// Clips are scaled down to 480 px wide at most, stills to 960 px. A clip is encoded again only when
// its master or these settings change: .cache/clips-manifest.json remembers what each clip was made
// from, and the deploy workflow caches it with the clips. Needs ffmpeg (set FFMPEG to use another one).
// Run: npm run media
import { mkdir, readdir, readFile, stat, unlink, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { join, extname, basename } from 'node:path';
import { createHash } from 'node:crypto';
import sharp from 'sharp';
import { parse } from 'yaml';

const run = promisify(execFile);
const FFMPEG = process.env.FFMPEG ?? 'ffmpeg';
const SRC = 'media/clips';
const EXERCISES = 'src/content/exercises';
const STILL = new Set(['.png', '.webp']);
const OUT = 'public/media/exercises';
const MAX_WIDTH = 480; // clips
const STILL_MAX_WIDTH = 960; // a still costs little, so it keeps enough detail for sharp phone screens
const POSTER_WIDTH = 480;
const CRF = 26; // H.264 quality: lower is better and bigger
const STILL_WEBP = { quality: 75, alphaQuality: 90, effort: 5 };
const MANIFEST = '.cache/clips-manifest.json'; // outside public/, so it isn't published
// Change this when the encoding below changes, so every clip is made again.
const SETTINGS = `v3 mp4 width ${MAX_WIDTH} crf ${CRF} still ${STILL_MAX_WIDTH} poster ${POSTER_WIDTH} ${JSON.stringify(STILL_WEBP)}`;

const kb = (bytes) => `${Math.round(bytes / 1024)} KB`;
const SLUG = /^[a-z0-9-]+$/;
const byName = (a, b) => a.localeCompare(b, 'en', { numeric: true });

/** Exercises the 3D athlete performs instead. */
const performed = new Set(parse(await readFile('src/data/moves.yaml', 'utf8')).map((m) => m.id));
const replaced = [];

/** Clips kept for an exercise the site doesn't have yet. They're built once it does. */
const waiting = [];

/** Every master in media/clips/ whose exercise exists. */
async function findMasters() {
  if (!existsSync(SRC)) return [];
  const masters = [];
  for (const entry of (await readdir(SRC, { withFileTypes: true })).sort((a, b) => byName(a.name, b.name))) {
    if (entry.name.startsWith('.') || entry.isDirectory()) continue;
    const ext = extname(entry.name).toLowerCase();
    const file = join(SRC, entry.name);
    const slug = basename(entry.name, extname(entry.name));
    if (ext === '.mp4') masters.push({ slug, kind: 'clip', file });
    else if (STILL.has(ext)) {
      if (await isAnimated(file)) {
        console.warn(`media: skipping "${entry.name}": animated ${ext.slice(1).toUpperCase()} isn't used any more; supply the clip as ${slug}.mp4`);
        continue;
      }
      masters.push({ slug, kind: 'still', file });
    } else if (ext === '.gif') console.warn(`media: skipping "${entry.name}": GIFs aren't used; supply the clip as ${slug}.mp4`);
  }
  return masters.filter((m) => {
    if (!SLUG.test(m.slug)) {
      console.warn(`media: skipping "${basename(m.file)}": name it after the exercise slug, e.g. shoulder-taps.mp4`);
      return false;
    }
    if (!existsSync(join(EXERCISES, `${m.slug}.md`))) {
      waiting.push(m.slug);
      return false;
    }
    if (performed.has(m.slug)) {
      replaced.push(m.slug);
      return false;
    }
    return true;
  });
}

/** True for an animated WebP, or a PNG with an animation chunk (acTL) before its image data. */
async function isAnimated(file) {
  const buf = await readFile(file);
  if (extname(file).toLowerCase() === '.webp') return ((await sharp(buf).metadata()).pages ?? 1) > 1;
  for (let at = 8; at + 8 <= buf.length; ) {
    const type = buf.toString('latin1', at + 4, at + 8);
    if (type === 'acTL') return true;
    if (type === 'IDAT') return false;
    at += 12 + buf.readUInt32BE(at);
  }
  return false;
}

async function ffmpeg(args, options = {}) {
  try {
    return await run(FFMPEG, ['-v', 'error', '-nostdin', '-y', ...args], { maxBuffer: 64 * 1024 * 1024, ...options });
  } catch (error) {
    if (error.code === 'ENOENT') throw new Error(`media: ffmpeg isn't installed (or set FFMPEG to its path); it's needed to build clips`);
    throw new Error(`media: ffmpeg failed on ${args[args.indexOf('-i') + 1]}: ${error.stderr || error.message}`);
  }
}

/**
 * The clip as phones play it: H.264 (High profile, plays everywhere), 4:2:0 colour, no sound,
 * no metadata, and its index at the start (+faststart) so it starts playing before it has all loaded.
 */
async function encodeClip(master, out) {
  await ffmpeg([
    '-i', master,
    '-an', '-map_metadata', '-1',
    '-vf', `scale='min(${MAX_WIDTH},iw)':-2:flags=lanczos,format=yuv420p`,
    '-c:v', 'libx264', '-preset', 'veryslow', '-crf', String(CRF), '-profile:v', 'high',
    '-tag:v', 'avc1', '-movflags', '+faststart',
    out,
  ]);
}

/** The first frame of a clip, as a PNG. */
async function firstFrame(master) {
  const { stdout } = await ffmpeg(['-i', master, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], { encoding: 'buffer' });
  return stdout;
}

/** A fingerprint of a master and the encoding settings. */
async function fingerprint(file) {
  return createHash('sha1').update(SETTINGS).update(await readFile(file)).digest('hex');
}

await mkdir(OUT, { recursive: true });
await mkdir('.cache', { recursive: true });
const manifest = existsSync(MANIFEST) ? JSON.parse(await readFile(MANIFEST, 'utf8')) : {};
const masters = await findMasters();

if (waiting.length) {
  console.log(`media: waiting for their exercise, not built yet: ${waiting.join(', ')}`);
  console.log(`media: (a clip is built once src/content/exercises/<name>.md exists; check the spelling if one should be live)`);
}
if (replaced.length) console.log(`media: performed by the 3D athlete, clip not used: ${replaced.join(', ')}`);
if (!masters.length) console.log(`media: no clips in ${SRC}/ yet; pages will show placeholders.`);

/** Files each built exercise owns in OUT; everything else there is removed. */
const keep = new Set();
let masterBytes = 0;
let outBytes = 0;
for (const master of masters) {
  if (keep.has(`${master.slug}-poster.webp`)) {
    console.warn(`media: "${master.slug}" has more than one master; using ${basename(master.file)} only if it came first`);
    continue;
  }
  const main = join(OUT, `${master.slug}.${master.kind === 'clip' ? 'mp4' : 'webp'}`);
  const poster = join(OUT, `${master.slug}-poster.webp`);
  keep.add(basename(main)).add(basename(poster));
  const print = await fingerprint(master.file);
  let note = 'up to date';
  if (manifest[master.slug] !== print || !existsSync(main) || !existsSync(poster)) {
    let first;
    if (master.kind === 'clip') {
      await encodeClip(master.file, main);
      first = await firstFrame(master.file);
      note = 'clip';
    } else {
      first = await readFile(master.file);
      await sharp(first).resize({ width: STILL_MAX_WIDTH, withoutEnlargement: true }).webp(STILL_WEBP).toFile(main);
      note = 'still';
    }
    await sharp(first).resize({ width: POSTER_WIDTH, withoutEnlargement: true }).webp({ quality: 78 }).toFile(poster);
    manifest[master.slug] = print;
  }
  const m = (await stat(master.file)).size;
  const o = (await stat(main)).size;
  masterBytes += m;
  outBytes += o;
  console.log(`media: ${master.slug}  ${extname(master.file).slice(1)} ${kb(m)} → ${extname(main).slice(1)} ${kb(o)}  (${note})`);
}

// Remove outputs whose master was deleted or changed kind (an old WebP clip, say).
for (const out of await readdir(OUT)) {
  if (!out.startsWith('.') && !keep.has(out)) await unlink(join(OUT, out));
}
const built = new Set(masters.map((m) => m.slug));
for (const slug of Object.keys(manifest)) if (!built.has(slug)) delete manifest[slug];
await writeFile(MANIFEST, JSON.stringify(manifest, null, 2) + '\n');

if (built.size) console.log(`media: ${built.size} exercises, masters ${kb(masterBytes)}, published ${kb(outBytes)} (plus posters)`);
