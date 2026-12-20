import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { url } from './paths';
import type { MediaInfo } from './types';

/**
 * Build-time lookup of an exercise's media in public/media/exercises/.
 * scripts/build-media.mjs puts <slug>.gif, <slug>.webp and <slug>-poster.webp there
 * from your GIF masters in media/gifs/. No GIF yet → null, and pages show a placeholder.
 */
export function exerciseMedia(slug: string): MediaInfo | null {
  const dir = join(process.cwd(), 'public/media/exercises');
  const has = (file: string) => existsSync(join(dir, file));
  if (!has(`${slug}.gif`)) return null;
  return {
    gif: url(`media/exercises/${slug}.gif`),
    webp: has(`${slug}.webp`) ? url(`media/exercises/${slug}.webp`) : undefined,
    poster: has(`${slug}-poster.webp`) ? url(`media/exercises/${slug}-poster.webp`) : undefined,
  };
}
