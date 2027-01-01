import { z } from 'astro/zod';
import { GEAR_NAMES, POSE_NAMES } from './types';

const common = {
  perSide: z.boolean().optional(),
  /** Free-text load note, e.g. "weighted vest". */
  load: z.string().optional(),
};

export const workSchema = z.discriminatedUnion('type', [
  z.object({ type: z.literal('time'), seconds: z.number().int().positive(), ...common }),
  z.object({ type: z.literal('reps'), reps: z.number().int().positive(), ...common }),
  z.object({ type: z.literal('maxReps'), ...common }),
  z.object({ type: z.literal('maxHold'), ...common }),
]);

export const blockSchema = z.object({
  kind: z.enum(['warmup', 'round']),
  title: z.string(),
  sets: z.number().int().positive(),
  restAfterBlock: z.number().int().nonnegative().optional(),
  items: z
    .array(
      z.object({
        exercise: z.string(),
        work: workSchema,
        rest: z.number().int().nonnegative(),
      }),
    )
    .min(1),
});

export const workoutSchema = z.object({
  title: z.string(),
  /** URL segment, e.g. "upper-body". */
  slug: z.string().regex(/^[a-z0-9-]+$/),
  program: z.string(),
  week: z.number().int().positive(),
  day: z.number().int().min(1).max(7),
  /** Muscles shown on the overview and counted in the heatmap. Missing = derived from the exercises. */
  muscles: z.array(z.string()).min(1).optional(),
  blocks: z.array(blockSchema).min(1),
});

export const levelSchema = z.enum(['beginner', 'intermediate', 'advanced']);

export const programSchema = z.object({
  title: z.string(),
  level: levelSchema,
  category: z.string(),
  order: z.number().int(),
  summary: z.string().optional(),
  /** How long it runs, e.g. "12 parts" or "5 lessons + 6 weeks". Missing = the number of weeks. */
  length: z.string().optional(),
  /** Weeks, or the parts a program is split into ("Part One"); each holds up to 7 days. */
  weeks: z.array(
    z.object({
      label: z.string(),
      days: z
        .array(
          z.union([
            z.literal('rest'),
            z.object({
              title: z.string(),
              /** Workout entry id, e.g. "neh-beginner/w1-upper-body". Missing = not built yet. */
              workout: z.string().optional(),
              /** Shown in place of "workout" on the program page. */
              kind: z.enum(['challenge', 'lesson']).optional(),
            }),
          ]),
        )
        .min(1)
        .max(7),
    }),
  ),
});

export const exerciseSchema = z.object({
  name: z.string(),
  muscles: z.array(z.string()).min(1),
  equipment: z.array(z.string()).default([]),
  /** Whom it suits: one level or more. */
  levels: z
    .array(levelSchema)
    .min(1)
    .refine((levels) => new Set(levels).size === levels.length, 'a level is listed twice'),
  /** True when the exercise is done on each side; the player can mirror its clip. */
  sided: z.boolean().default(false),
});

/** One line of src/data/moves.yaml: an exercise the 3D athlete can perform. */
export const moveSchema = z.object({
  id: z.string(),
  from: z.enum(POSE_NAMES),
  view: z.object({ x: z.number(), y: z.number(), w: z.number().positive(), h: z.number().positive(), turn: z.number() }).strict(),
  /** One piece of equipment or a list. */
  gear: z.preprocess((g) => (typeof g === 'string' ? [g] : g), z.array(z.enum(GEAR_NAMES)).optional()),
  /** Another exercise he does in exactly the same way: its movement is used. */
  like: z.string().optional(),
  fade: z.number().positive().optional(),
  unwind: z.union([z.literal(true), z.number().int().min(2), z.array(z.number().positive()).min(1)]).optional(),
  /** Second of the movement shown in its still picture. */
  still: z.number().nonnegative().default(0),
}).strict();

export const muscleSchema = z.object({
  id: z.string(),
  name: z.string(),
  region: z.string(),
  group: z.string(),
  view: z.enum(['front', 'back', 'both']),
});

export const equipmentSchema = z.object({
  id: z.string(),
  name: z.string(),
  /** Its name where there's little room. */
  short: z.string(),
  icon: z.string(),
});
