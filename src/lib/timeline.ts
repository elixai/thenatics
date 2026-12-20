import type { Step, Timeline, WorkoutDef } from './types';

export interface TimelineOptions {
  /** Include warm-up blocks (the overview's Warm-up toggle). */
  warmup?: boolean;
  /** Get-ready countdown before the first exercise, in seconds. 0 removes it. */
  readySeconds?: number;
  /** Pause between the two sides of a timed per-side exercise, in seconds. */
  switchSeconds?: number;
}

/** Small, stable string hash (djb2), used to version a timeline. */
function hash(input: string): string {
  let h = 5381;
  for (let i = 0; i < input.length; i++) h = ((h << 5) + h + input.charCodeAt(i)) | 0;
  return (h >>> 0).toString(36);
}

/**
 * Expands blocks × sets × items into the flat list of steps the player walks through.
 * Pure and deterministic: the same workout and options always give the same timeline.
 */
export function buildTimeline(workout: WorkoutDef, options: TimelineOptions = {}): Timeline {
  const { warmup = true, readySeconds = 5, switchSeconds = 5 } = options;
  const blocks = warmup ? workout.blocks : workout.blocks.filter((b) => b.kind !== 'warmup');
  const steps: Step[] = [];
  let segment = 0;

  if (readySeconds > 0) steps.push({ kind: 'ready', durationMs: readySeconds * 1000 });

  blocks.forEach((block, blockIndex) => {
    for (let set = 1; set <= block.sets; set++) {
      block.items.forEach((item, itemIndex) => {
        const lastInBlock = set === block.sets && itemIndex === block.items.length - 1;
        const lastOverall = lastInBlock && blockIndex === blocks.length - 1;
        const base = {
          kind: 'work' as const,
          exercise: item.exercise,
          work: item.work,
          segment,
          block: blockIndex,
          blockTitle: block.title,
          set,
          sets: block.sets,
          item: itemIndex,
          rest: item.rest,
        };

        if (item.work.type === 'time' && item.work.perSide) {
          const durationMs = item.work.seconds * 1000;
          steps.push({ ...base, side: 'left', durationMs });
          steps.push({ kind: 'switch', exercise: item.exercise, durationMs: switchSeconds * 1000, segment });
          steps.push({ ...base, side: 'right', durationMs });
        } else if (item.work.type === 'time') {
          steps.push({ ...base, durationMs: item.work.seconds * 1000 });
        } else {
          steps.push(base);
        }
        segment++;

        if (!lastOverall) {
          const restSeconds = lastInBlock ? (block.restAfterBlock ?? item.rest) : item.rest;
          if (restSeconds > 0) {
            steps.push({ kind: 'rest', durationMs: restSeconds * 1000, reason: lastInBlock ? 'block' : 'item' });
          }
        }
      });
    }
  });

  const version = hash(JSON.stringify({ blocks, readySeconds, switchSeconds }));
  return { steps, segments: segment, version };
}

/** Index of the next work step after `index`, or -1 when none is left. */
export function nextWorkIndex(steps: Step[], index: number): number {
  for (let i = index + 1; i < steps.length; i++) if (steps[i].kind === 'work') return i;
  return -1;
}
