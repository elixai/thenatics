/** A single prescription, exactly as a workout file states it. */
export type Work =
  | { type: 'time'; seconds: number; perSide?: boolean; load?: string }
  | { type: 'reps'; reps: number; perSide?: boolean; load?: string }
  | { type: 'maxReps'; perSide?: boolean; load?: string }
  | { type: 'maxHold'; perSide?: boolean; load?: string };

export interface BlockItem {
  exercise: string;
  work: Work;
  /** Rest after this exercise, in seconds. */
  rest: number;
}

export interface Block {
  kind: 'warmup' | 'round';
  title: string;
  /** How many times the whole block repeats. */
  sets: number;
  /** Rest after the final set of the block, in seconds. Replaces the last item's rest. */
  restAfterBlock?: number;
  items: BlockItem[];
}

export interface WorkoutDef {
  title: string;
  blocks: Block[];
}

/** An exercise's clip as the site serves it: a WebP made from your master in media/clips/, and its first frame. */
export interface MediaInfo {
  webp: string;
  poster?: string;
}

export interface ExerciseInfo {
  name: string;
  media: MediaInfo | null;
}

export type Side = 'left' | 'right';

export type Step =
  | { kind: 'ready'; durationMs: number }
  | {
      kind: 'work';
      exercise: string;
      work: Work;
      side?: Side;
      /** One segment per exercise per set; both sides of a per-side hold share it. */
      segment: number;
      block: number;
      blockTitle: string;
      set: number;
      sets: number;
      item: number;
      /** Present for timed work only. */
      durationMs?: number;
      /** The item's rest in seconds, for the Next Exercise card. */
      rest: number;
    }
  | { kind: 'switch'; exercise: string; durationMs: number; segment: number }
  | { kind: 'rest'; durationMs: number; reason: 'item' | 'block' };

export interface Timeline {
  steps: Step[];
  segments: number;
  /** Changes whenever the workout file changes, so stale saved sessions are ignored. */
  version: string;
}
