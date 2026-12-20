import { defineCollection } from 'astro:content';
import { file, glob } from 'astro/loaders';
import {
  equipmentSchema,
  exerciseSchema,
  muscleSchema,
  programSchema,
  workoutSchema,
} from './lib/schema';

const programs = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/programs' }),
  schema: programSchema,
});

const workouts = defineCollection({
  // Entry ids keep the folder: "neh-beginner/w1-upper-body".
  // A custom id: Astro would otherwise use the `slug` field, which repeats across weeks.
  loader: glob({
    pattern: '**/*.yaml',
    base: './src/content/workouts',
    generateId: ({ entry }) => entry.replace(/\.ya?ml$/, ''),
  }),
  schema: workoutSchema,
});

const exercises = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/exercises' }),
  schema: exerciseSchema,
});

const muscles = defineCollection({
  loader: file('./src/data/muscles.yaml'),
  schema: muscleSchema,
});

const equipment = defineCollection({
  loader: file('./src/data/equipment.yaml'),
  schema: equipmentSchema,
});

export const collections = { programs, workouts, exercises, muscles, equipment };
