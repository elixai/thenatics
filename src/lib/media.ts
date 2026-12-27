import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { url } from "./paths";
import type { MediaInfo } from "./types";

/**
 * Build-time lookup of an exercise's media in public/media/exercises/.
 * scripts/build-media.mjs puts <slug>.mp4 (a moving clip) or <slug>.webp (a still) there, with
 * <slug>-poster.webp, from your masters in media/clips/ (the masters themselves aren't published).
 * No clip yet → null, and pages show a placeholder.
 */
export function exerciseMedia(slug: string): MediaInfo | null {
  const dir = join(process.cwd(), "public/media/exercises");
  const has = (file: string) => existsSync(join(dir, file));
  // ?v= is a fingerprint of the file, so a replaced clip gets a new address and phones that saved
  // the old one fetch the new one straight away.
  const versioned = (file: string) => {
    const v = createHash("sha1")
      .update(readFileSync(join(dir, file)))
      .digest("hex")
      .slice(0, 8);
    return `${url(`media/exercises/${file}`)}?v=${v}`;
  };
  const poster = has(`${slug}-poster.webp`)
    ? versioned(`${slug}-poster.webp`)
    : undefined;
  if (has(`${slug}.mp4`)) return { video: versioned(`${slug}.mp4`), poster };
  if (has(`${slug}.webp`)) return { image: versioned(`${slug}.webp`), poster };
  return null;
}

/** The files a phone saves to show this media offline. */
export const mediaFiles = (m: MediaInfo | null): string[] =>
  m ? [m.video ?? m.image, m.poster].filter((u): u is string => !!u) : [];
