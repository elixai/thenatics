import { getCollection, type CollectionEntry } from 'astro:content';

export type Program = CollectionEntry<'programs'>;
export type Workout = CollectionEntry<'workouts'>;
export type Exercise = CollectionEntry<'exercises'>;

/** Everything the pages need, loaded once per build. */
export async function loadCatalog() {
  const [programs, workouts, exercises, muscles, equipment] = await Promise.all([
    getCollection('programs'),
    getCollection('workouts'),
    getCollection('exercises'),
    getCollection('muscles'),
    getCollection('equipment'),
  ]);
  const exerciseById = new Map(exercises.map((e) => [e.id, e]));
  const workoutById = new Map(workouts.map((w) => [w.id, w]));
  const muscleById = new Map(muscles.map((m) => [m.id, m.data]));
  const equipmentById = new Map(equipment.map((e) => [e.id, e.data]));

  // Fail the build early on a typo in an exercise slug, muscle or equipment id.
  for (const w of workouts) {
    for (const m of w.data.muscles ?? []) if (!muscleById.has(m)) throw new Error(`Workout ${w.id}: unknown muscle "${m}"`);
    for (const b of w.data.blocks) for (const i of b.items) {
      if (!exerciseById.has(i.exercise)) throw new Error(`Workout ${w.id}: unknown exercise "${i.exercise}"`);
    }
  }
  for (const e of exercises) {
    for (const m of e.data.muscles) if (!muscleById.has(m)) throw new Error(`Exercise ${e.id}: unknown muscle "${m}"`);
    for (const q of e.data.equipment) if (!equipmentById.has(q)) throw new Error(`Exercise ${e.id}: unknown equipment "${q}"`);
  }
  for (const p of programs) {
    for (const week of p.data.weeks) for (const day of week.days) {
      if (day !== 'rest' && day.workout && !workoutById.has(day.workout)) {
        throw new Error(`Program ${p.id}: unknown workout "${day.workout}"`);
      }
    }
  }

  return { programs, workouts, exercises, exerciseById, workoutById, muscleById, equipmentById };
}

/** Exercise slugs of a workout, in order of first appearance. */
export function workoutExercises(workout: Workout): string[] {
  const seen = new Set<string>();
  for (const b of workout.data.blocks) for (const i of b.items) seen.add(i.exercise);
  return [...seen];
}

/** Muscles a workout trains: its own list if it has one, else derived from its exercises, most-used first. */
export function workoutMuscles(workout: Workout, exerciseById: Map<string, Exercise>): string[] {
  if (workout.data.muscles) return [...new Set(workout.data.muscles)];
  const count = new Map<string, number>();
  for (const slug of workoutExercises(workout)) {
    for (const m of exerciseById.get(slug)?.data.muscles ?? []) count.set(m, (count.get(m) ?? 0) + 1);
  }
  return [...count.entries()].sort((a, b) => b[1] - a[1]).map(([m]) => m);
}

/** Equipment a workout needs, each with the exercises that use it. */
export function workoutEquipment(workout: Workout, exerciseById: Map<string, Exercise>) {
  const uses = new Map<string, string[]>();
  for (const slug of workoutExercises(workout)) {
    const ex = exerciseById.get(slug);
    for (const q of ex?.data.equipment ?? []) uses.set(q, [...(uses.get(q) ?? []), ex!.data.name]);
  }
  return [...uses.entries()].map(([id, exercises]) => ({ id, exercises }));
}

/** Number of workout days in a program (rest days excluded), built or not. */
export function programWorkoutCount(program: Program): number {
  return program.data.weeks.reduce((n, w) => n + w.days.filter((d) => d !== 'rest').length, 0);
}

export const levelLabel = { beginner: 'Beginner', intermediate: 'Intermediate', advanced: 'Advanced' } as const;

/** The program's name for a week: "Week 1", "Part Three", "Introduction Lessons". */
export function weekLabel(program: Program | undefined, week: number): string {
  return program?.data.weeks[week - 1]?.label ?? `Week ${week}`;
}

/** "8 weeks", or the program's own wording ("12 parts", "5 lessons + 6 weeks"). */
export function programLength(program: Program): string {
  return program.data.length ?? `${program.data.weeks.length} weeks`;
}
