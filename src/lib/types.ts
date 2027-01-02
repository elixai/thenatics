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

/**
 * An exercise's media as the site serves it, made from your master in media/clips/: a looping MP4
 * clip, or a still picture for exercises shown as a photo, plus the first frame as a WebP poster.
 */
export interface MediaInfo {
  /** The moving clip (MP4). */
  video?: string;
  /** A still picture (WebP), when the exercise has no moving clip. */
  image?: string;
  /** First frame (WebP), for thumbnails, while the clip loads, and when motion is reduced. */
  poster?: string;
  /** The 3D athlete's movement. When he knows the exercise he performs it, and there is no clip. */
  move?: MoveInfo;
  /** A wide still of the athlete, for the picture at the top of a workout. */
  posterWide?: string;
}

/** Positions an exercise can start from. The athlete gets there by himself (scripts/athlete/poses.ts). */
export const POSE_NAMES = [
  'stand', 'plank', 'forearm-plank', 'hips-high', 'pike', 'tuck-hold', 'lying', 'hang', 'support',
  'seated', 'seated-hold', 'lean-hold', 'bench', 'bench-reversed', 'two-benches', 'one-arm-bench', 'stool',
  'box-pike', 'diamond-pike', 'wide-pike', 'bench-plank',
  'low-bar', 'low-bar-wide', 'low-bar-close', 'low-bar-mixed', 'low-bar-one-arm', 'low-bar-box',
  'low-bar-top', 'low-bar-wide-top', 'low-bar-close-top', 'face-pull', 'reverse-bar',
  'twist', 'twist-bent', 'twist-hold', 'wall-sit',
  'split', 'split-box', 'split-goblet', 'split-barbell', 'split-dumbbells',
  'stand-head', 'stand-guard', 'stand-dumbbells',
  'box-plank', 'handstand', 'stand-goblet',
  'diamond-plank', 'diamond-low', 'diamond-knees', 'box-diamond', 'incline-diamond',
  'pistol', 'pistol-post',
  'low-bar-chin', 'low-bar-chin-wide', 'low-bar-chin-close', 'low-bar-chin-box',
  'chin-hang', 'chin-hang-wide', 'chin-hang-close', 'chin-hang-one-arm', 'inverted-hang', 'chin-top',
  'side-plank', 'incline-plank', 'legs-up', 'flat', 'boat', 'wall-sit-flat', 'decline-plank',
  'hang-wide', 'dip-stand', 'l-sit',
  'low-bar-curl', 'knee-plank', 'incline-bench', 'pull-top', 'stand-narrow', 'one-leg',
  'box-tricep', 'tall-tricep', 'low-pike', 'reverse-plank', 'low-plank', 'bench-barbell', 'sit-dumbbells', 'stand-barbell', 'boat-weight',
  'bar-support', 'bar-lean', 'commando-hang', 'bench-dumbbells', 'stand-band',
  'fold', 'crab', 'crab-goblet', 'tuck-sit', 'prone', 'reverse-bar-chin', 'bars-behind',
  'reverse-hang', 'support-lean', 'incline-wide', 'incline-pseudo',
  'planche', 'planche-lean', 'feet-in-bands', 'feet-in-rings', 'straddle', 'straddle-lean', 'feet-in-bands-high',
  'side-band', 'knee-up', 'knee-up-reach', 'hollow', 'elbows', 'legs-in', 'post-hold', 'star',
  'hanging-l', 'hanging-tuck', 'prone-band',
  'box-reverse', 'bench-hold', 'legs-bent',
] as const;
export type Pose = (typeof POSE_NAMES)[number];

/** Equipment around him, in his hands or on him (scripts/athlete/gear.ts). */
export const GEAR_NAMES = [
  'pull-up-bar', 'commando-bar', 'parallettes', 'dip-bars', 'wall', 'back-wall',
  'low-bar', 'back-bar', 'bench', 'foot-bench', 'far-bench', 'decline-bench', 'stool', 'box', 'foot-box', 'hand-box', 'tall-box', 'hand-bench', 'flat-bench', 'sit-bench', 'sit-box', 'step-box', 'pole', 'dumbbell', 'dumbbell-ends', 'dumbbell-upright', 'dumbbells', 'barbell', 'press-bar', 'band', 'back-band', 'foot-band', 'weighted-vest',
  'hung-bands', 'hung-bands-high', 'hung-rings', 'head-post', 'side-band', 'hand-band',
] as const;
export type GearName = (typeof GEAR_NAMES)[number];

/** One exercise as the 3D athlete performs it (src/data/moves.yaml). */
export interface MoveInfo {
  id: string;
  /** Address of the movement file. */
  file: string;
  /** The position it starts and ends in. */
  from: Pose;
  /** What the camera frames, in meters: center (x, y), width and height. turn: 0 is his side, -90 straight in front. */
  view: { x: number; y: number; w: number; h: number; turn: number };
  gear?: GearName[];
  /** Seconds to blend into the movement. */
  fade?: number;
  /**
   * He can't leave this movement halfway: he first goes back to where it started, the shorter way around.
   * A number when he comes past there more than once in a round: 2 for a lunge with each leg.
   * Those moments themselves, in seconds, when they aren't evenly spread.
   */
  unwind?: true | number | number[];
}

/** The files the athlete himself needs, whatever he performs. */
export interface AthleteFiles {
  model: string;
  skin: string;
  skinNormal: string;
  /** The weighted vest, for the exercises that need it. */
  vest: string;
  /** How he gets into each position. */
  poses: Record<Pose, string>;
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
