#!/usr/bin/env node
// Fails the deploy before the built site reaches GitHub Pages' 1 GB limit.
// Budget defaults to 900 MB; override with SIZE_BUDGET_MB.
import { readdir, stat } from 'node:fs/promises';
import { join } from 'node:path';

const DIR = process.argv[2] ?? 'dist';
const budgetMb = Number(process.env.SIZE_BUDGET_MB ?? 900);

async function walk(dir) {
  let total = 0;
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    total += entry.isDirectory() ? await walk(path) : (await stat(path)).size;
  }
  return total;
}

const bytes = await walk(DIR);
const mb = bytes / 1024 / 1024;
console.log(`size: ${DIR}/ is ${mb.toFixed(1)} MB (budget ${budgetMb} MB, GitHub Pages limit 1 GB)`);
if (mb > budgetMb) {
  console.error('size: over budget. Shrink or remove clips before deploying.');
  process.exit(1);
}
