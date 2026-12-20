import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { workoutSchema } from './schema';
import { buildTimeline, nextWorkIndex } from './timeline';
import type { WorkoutDef } from './types';

const root = join(import.meta.dirname, '../content/workouts');
const load = (path: string) => workoutSchema.parse(parse(readFileSync(join(root, path), 'utf8')));
const upperBody = load('neh-beginner/w1-upper-body.yaml');

describe('Week 1 Upper Body', () => {
  const { steps, segments } = buildTimeline(upperBody);
  const work = steps.filter((s) => s.kind === 'work');

  it('has 24 work slots: 3 warm-up sets + 7 exercises × 3 rounds', () => {
    expect(segments).toBe(24);
    expect(work).toHaveLength(24);
  });

  it('starts with a get-ready countdown, then Jumping Jacks', () => {
    expect(steps[0]).toEqual({ kind: 'ready', durationMs: 5000 });
    expect(steps[1]).toMatchObject({ kind: 'work', exercise: 'jumping-jacks', durationMs: 30000, set: 1 });
  });

  it('rests 30 s between warm-up sets and 2 min after the warm-up block', () => {
    expect(steps[2]).toEqual({ kind: 'rest', durationMs: 30000, reason: 'item' });
    const lastWarmup = steps.findLastIndex((s) => s.kind === 'work' && s.exercise === 'jumping-jacks');
    expect(steps[lastWarmup + 1]).toEqual({ kind: 'rest', durationMs: 120000, reason: 'block' });
    expect(steps[lastWarmup + 2]).toMatchObject({ kind: 'work', exercise: 'hand-walks' });
  });

  it('rests 45 s after each Round 1 exercise and not after the very last one', () => {
    const rests = steps.filter((s) => s.kind === 'rest' && s.reason === 'item' && s.durationMs === 45000);
    expect(rests).toHaveLength(20); // 21 round exercises, no rest after the final one
    expect(steps.at(-1)).toMatchObject({ kind: 'work', exercise: 'pike-push-up', set: 3 });
  });

  it('keeps rep exercises untimed', () => {
    const plank = work.find((s) => s.kind === 'work' && s.exercise === 'low-plank-to-high-plank');
    expect(plank).toMatchObject({ work: { type: 'reps', reps: 10, perSide: true } });
    expect(plank && 'durationMs' in plank ? plank.durationMs : undefined).toBeUndefined();
  });

  it('drops the warm-up when the toggle is off', () => {
    const noWarmup = buildTimeline(upperBody, { warmup: false });
    expect(noWarmup.segments).toBe(21);
    expect(noWarmup.steps[1]).toMatchObject({ kind: 'work', exercise: 'hand-walks' });
  });

  it('versions the timeline by its content and options', () => {
    expect(buildTimeline(upperBody).version).toBe(buildTimeline(upperBody).version);
    expect(buildTimeline(upperBody, { warmup: false }).version).not.toBe(buildTimeline(upperBody).version);
  });
});

describe('timed per-side exercises', () => {
  const sided: WorkoutDef = {
    title: 'Test',
    blocks: [
      {
        kind: 'round',
        title: 'Round 1',
        sets: 2,
        items: [
          { exercise: 'side-plank', work: { type: 'time', seconds: 20, perSide: true }, rest: 15 },
          { exercise: 'squat', work: { type: 'reps', reps: 10 }, rest: 15 },
        ],
      },
    ],
  };

  it('expands into left side, switch, right side in one segment', () => {
    const { steps, segments } = buildTimeline(sided, { readySeconds: 0, switchSeconds: 5 });
    expect(segments).toBe(4);
    expect(steps.slice(0, 4)).toEqual([
      expect.objectContaining({ kind: 'work', side: 'left', durationMs: 20000, segment: 0 }),
      { kind: 'switch', exercise: 'side-plank', durationMs: 5000, segment: 0 },
      expect.objectContaining({ kind: 'work', side: 'right', durationMs: 20000, segment: 0 }),
      { kind: 'rest', durationMs: 15000, reason: 'item' },
    ]);
  });

  it('finds the next work step, skipping rests and switches', () => {
    const { steps } = buildTimeline(sided, { readySeconds: 0 });
    expect(nextWorkIndex(steps, 0)).toBe(2); // left side → right side
    expect(nextWorkIndex(steps, 2)).toBe(4); // right side → squat
    expect(nextWorkIndex(steps, steps.length - 1)).toBe(-1);
  });
});

describe('every workout file', () => {
  const files = readdirSync(root, { recursive: true }).filter((f) => String(f).endsWith('.yaml'));
  it.each(files.map(String))('%s compiles', (file) => {
    const timeline = buildTimeline(load(file));
    expect(timeline.segments).toBeGreaterThan(0);
  });
});
