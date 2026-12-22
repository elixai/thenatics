import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { url } from './paths';
import type { MediaInfo } from './types';

/**
 * Build-time lookup of an exercise's media in public/media/exercises/.
 * scripts/build-media.mjs puts <slug>.webp and <slug>-poster.webp there from your clip masters
 * in media/clips/ (the masters themselves aren't published). No clip yet → null, and pages show a placeholder.
 */
export function exerciseMedia(slug: string): MediaInfo | null {
  const dir = join(process.cwd(), 'public/media/exercises');
  const has = (file: string) => existsSync(join(dir, file));
  // ?v= is a fingerprint of the file, so a replaced clip gets a new address and phones that saved
  // the old one fetch the new one straight away.
  const versioned = (file: string) => {
    const v = createHash('sha1').update(readFileSync(join(dir, file))).digest('hex').slice(0, 8);
    return `${url(`media/exercises/${file}`)}?v=${v}`;
  };
  if (!has(`${slug}.webp`)) return null;
  return {
    webp: versioned(`${slug}.webp`),
    poster: has(`${slug}-poster.webp`) ? versioned(`${slug}-poster.webp`) : undefined,
  };
}
