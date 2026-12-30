import { createHash } from "node:crypto";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { parse } from "yaml";
import { z } from "astro/zod";
import { url } from "./paths";
import { trail } from "../scripts/athlete/poses";
import { moveSchema } from "./schema";
import { POSE_NAMES, type AthleteFiles, type MediaInfo, type MoveInfo, type Pose } from "./types";

/**
 * Build-time lookup of an exercise's media:
 *   1. the 3D athlete, when src/data/moves.yaml lists the exercise (files in public/media/athlete/);
 *   2. a clip or still in public/media/exercises/, which scripts/build-media.mjs makes from your
 *      masters in media/clips/ (<slug>.mp4 or <slug>.webp, with <slug>-poster.webp);
 *   3. null: pages show a placeholder.
 */
export function exerciseMedia(slug: string): MediaInfo | null {
  const move = moves().get(slug);
  if (move) return move;
  const has = (file: string) => existsSync(join(PUBLIC, EXERCISES, file));
  const poster = has(`${slug}-poster.webp`)
    ? versioned(`${EXERCISES}/${slug}-poster.webp`)
    : undefined;
  if (has(`${slug}.mp4`))
    return { video: versioned(`${EXERCISES}/${slug}.mp4`), poster };
  if (has(`${slug}.webp`))
    return { image: versioned(`${EXERCISES}/${slug}.webp`), poster };
  return null;
}

/** The files a phone saves to show this media offline. */
export const mediaFiles = (m: MediaInfo | null): string[] => {
  if (!m) return [];
  if (!m.move) return [m.video ?? m.image, m.poster].filter((u): u is string => !!u);
  const a = athleteFiles();
  const vest = m.move.gear?.includes("weighted-vest") ? a.vest : undefined;
  // How he gets into its starting position. Between two exercises he only passes positions on the way to either.
  const ways = trail(m.move.from).map((p) => a.poses[p]);
  return [m.poster, m.posterWide, a.model, a.skin, a.skinNormal, vest, ...ways, m.move.file].filter(
    (u): u is string => !!u,
  );
};

/** The athlete himself: his model, his skin and how he gets into each position. */
export function athleteFiles(): AthleteFiles {
  return (athlete ??= {
    model: versioned(`${ATHLETE}/athlete.glb`),
    skin: versioned(`${ATHLETE}/skin.jpg`),
    skinNormal: versioned(`${ATHLETE}/skin-normal.jpg`),
    vest: versioned(`${ATHLETE}/vest.glb`),
    poses: Object.fromEntries(POSE_NAMES.map((p) => [p, versioned(`${ATHLETE}/poses/${p}.glb`)])) as Record<Pose, string>,
  });
}
let athlete: AthleteFiles | undefined;

const PUBLIC = join(process.cwd(), "public");
const EXERCISES = "media/exercises";
const ATHLETE = "media/athlete";

/**
 * A public file's address with a fingerprint of its content (?v=), so a replaced file gets a new
 * address and phones that saved the old one fetch the new one straight away.
 */
const fingerprints = new Map<string, string>();
function versioned(file: string): string {
  let address = fingerprints.get(file);
  if (!address) {
    const v = createHash("sha1").update(readFileSync(join(PUBLIC, file))).digest("hex").slice(0, 8);
    address = `${url(file)}?v=${v}`;
    // In dev, files change while the server runs.
    if (import.meta.env.PROD) fingerprints.set(file, address);
  }
  return address;
}

/** Every exercise the athlete performs, from src/data/moves.yaml. */
function moves(): Map<string, MediaInfo & { move: MoveInfo }> {
  if (known && import.meta.env.PROD) return known;
  known = new Map();
  const file = "src/data/moves.yaml";
  for (const { still: _still, like, ...move } of z.array(moveSchema).parse(parse(readFileSync(join(process.cwd(), file), "utf8")))) {
    // Fail the build early on a typo or a forgotten file.
    if (!existsSync(join(process.cwd(), `src/content/exercises/${move.id}.md`))) throw new Error(`${file}: unknown exercise "${move.id}"`);
    const movement = `moves/${like ?? move.id}.glb`;
    for (const f of [movement, `stills/${move.id}.webp`, `stills/${move.id}-wide.webp`]) {
      if (!existsSync(join(PUBLIC, ATHLETE, f))) throw new Error(`${file}: ${move.id} has no public/${ATHLETE}/${f} (see tools/athlete/README.md)`);
    }
    known.set(move.id, {
      move: { ...move, file: versioned(`${ATHLETE}/${movement}`) },
      poster: versioned(`${ATHLETE}/stills/${move.id}.webp`),
      posterWide: versioned(`${ATHLETE}/stills/${move.id}-wide.webp`),
    });
  }
  return known;
}
let known: Map<string, MediaInfo & { move: MoveInfo }> | undefined;

/** The ids of all exercises the athlete performs. */
export const performedExercises = (): string[] => [...moves().keys()];
