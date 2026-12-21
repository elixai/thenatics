#!/usr/bin/env node
// After `astro build`: writes dist/sw.js with the list of files to save for offline use on the first visit:
// the main pages, scripts, styles and icons. Workout pages are saved when their program is opened,
// and clips when their workout is opened (or all at once from Settings).
import { createHash } from 'node:crypto';
import { readFile, readdir, writeFile } from 'node:fs/promises';
import { join, relative, sep } from 'node:path';

const DIST = 'dist';

async function walk(dir) {
  const out = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const p = join(dir, entry.name);
    if (entry.isDirectory()) out.push(...(await walk(p)));
    else out.push(p);
  }
  return out;
}

const files = (await walk(DIST))
  .map((p) => relative(DIST, p).split(sep).join('/'))
  .filter((p) => !p.startsWith('media/') && p !== 'sw.js' && !p.endsWith('.map') && !p.startsWith('.'))
  // programs/<program>/<week>/<workout>/… are saved per program, not up front
  .filter((p) => !/^programs\/[^/]+\/[^/]+\/[^/]+\//.test(p))
  .sort();

// Pages are requested as directories ("programs/x/"), so list them that way.
const urls = files.map((p) => (p === 'index.html' ? '' : p.endsWith('/index.html') ? p.slice(0, -'index.html'.length) : p));

const template = await readFile('scripts/sw-template.js', 'utf8');
const hash = createHash('sha256').update(template);
for (const f of files) hash.update(f).update(await readFile(join(DIST, f)));
const version = hash.digest('hex').slice(0, 12);

const sw = template.replace("'__VERSION__'", JSON.stringify(version)).replace('__PRECACHE__', JSON.stringify(urls));
await writeFile(join(DIST, 'sw.js'), sw);
console.log(`sw: ${urls.length} files saved for offline use, version ${version}`);
