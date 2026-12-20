import type { Step } from './types';

export type SegmentMark = 'done' | 'skipped';

export interface PlayerState {
  status: 'idle' | 'running' | 'paused' | 'complete';
  index: number;
  /** Wall-clock time (ms) when the current timed step ends, while running. */
  endsAt: number | null;
  /** Time left on the current timed step, while paused. */
  remainingMs: number | null;
  /** When the current step began (shifted forward by pauses). Used for count-up steps. */
  stepStartedAt: number | null;
  startedAt: number | null;
  pausedAt: number | null;
  pausedTotalMs: number;
  /** A timed exercise has run out but Auto-Toggle is off, so it waits for Complete Exercise. */
  timeUp: boolean;
  segments: Record<number, SegmentMark>;
  completedAt: number | null;
}

export type PlayerEvent =
  | { type: 'START'; now: number }
  | { type: 'TICK'; now: number }
  | { type: 'COMPLETE'; now: number }
  | { type: 'SKIP_REST'; now: number }
  | { type: 'ADD_TIME'; now: number; deltaMs: number }
  | { type: 'PAUSE'; now: number }
  | { type: 'RESUME'; now: number }
  | { type: 'JUMP'; now: number; index: number }
  | { type: 'FINISH'; now: number };

export interface MachineContext {
  steps: Step[];
  autoAdvance: boolean;
}

export function initialState(): PlayerState {
  return {
    status: 'idle',
    index: 0,
    endsAt: null,
    remainingMs: null,
    stepStartedAt: null,
    startedAt: null,
    pausedAt: null,
    pausedTotalMs: 0,
    timeUp: false,
    segments: {},
    completedAt: null,
  };
}

const isRestLike = (step: Step | undefined) =>
  !!step && (step.kind === 'rest' || step.kind === 'switch' || step.kind === 'ready');

/** Enter step `index`, which starts at `at` (not necessarily now: see TICK). */
function enter(state: PlayerState, ctx: MachineContext, index: number, at: number): PlayerState {
  if (index >= ctx.steps.length) {
    return { ...state, status: 'complete', index: ctx.steps.length, endsAt: null, remainingMs: null, timeUp: false, completedAt: at };
  }
  const step = ctx.steps[index];
  const duration = 'durationMs' in step ? step.durationMs : undefined;
  return {
    ...state,
    index,
    endsAt: duration != null ? at + duration : null,
    remainingMs: null,
    stepStartedAt: at,
    timeUp: false,
  };
}

/** Leave the current step normally: a finished work step marks its segment done. */
function leave(state: PlayerState, ctx: MachineContext, at: number): PlayerState {
  const step = ctx.steps[state.index];
  let segments = state.segments;
  // The left side of a per-side hold doesn't finish the segment; the right side does.
  if (step?.kind === 'work' && step.side !== 'left') {
    segments = { ...segments, [step.segment]: 'done' };
  }
  return enter({ ...state, segments }, ctx, state.index + 1, at);
}

export function reduce(state: PlayerState, event: PlayerEvent, ctx: MachineContext): PlayerState {
  const step = ctx.steps[state.index];

  switch (event.type) {
    case 'START': {
      if (state.status !== 'idle') return state;
      return enter({ ...state, status: 'running', startedAt: event.now }, ctx, 0, event.now);
    }

    case 'TICK': {
      if (state.status !== 'running') return state;
      let next = state;
      // Wall-clock catch-up: if several timed steps ran out (screen locked, tab in the
      // background), walk through them, each starting exactly when the last one ended.
      for (let guard = 0; guard < ctx.steps.length + 1; guard++) {
        const current = ctx.steps[next.index];
        if (next.status !== 'running' || next.endsAt == null || event.now < next.endsAt) break;
        if (current?.kind === 'work' && !ctx.autoAdvance) {
          if (!next.timeUp) next = { ...next, timeUp: true };
          break;
        }
        next = leave(next, ctx, next.endsAt);
        if (next.status === 'running' && next.endsAt == null) break; // a rep step waits for the user
      }
      return next;
    }

    case 'COMPLETE': {
      if (state.status !== 'running' && state.status !== 'paused') return state;
      const resumed = state.status === 'paused' ? reduce(state, { type: 'RESUME', now: event.now }, ctx) : state;
      return leave(resumed, ctx, event.now);
    }

    case 'SKIP_REST': {
      if (state.status !== 'running' && state.status !== 'paused') return state;
      if (!isRestLike(step)) return state;
      const resumed = state.status === 'paused' ? reduce(state, { type: 'RESUME', now: event.now }, ctx) : state;
      return enter(resumed, ctx, state.index + 1, event.now);
    }

    case 'ADD_TIME': {
      if (!isRestLike(step)) return state;
      if (state.status === 'running' && state.endsAt != null) {
        return { ...state, endsAt: Math.max(event.now, state.endsAt + event.deltaMs) };
      }
      if (state.status === 'paused' && state.remainingMs != null) {
        return { ...state, remainingMs: Math.max(0, state.remainingMs + event.deltaMs) };
      }
      return state;
    }

    case 'PAUSE': {
      if (state.status !== 'running') return state;
      return {
        ...state,
        status: 'paused',
        pausedAt: event.now,
        remainingMs: state.endsAt != null ? Math.max(0, state.endsAt - event.now) : null,
        endsAt: null,
      };
    }

    case 'RESUME': {
      if (state.status !== 'paused' || state.pausedAt == null) return state;
      const pausedFor = event.now - state.pausedAt;
      return {
        ...state,
        status: 'running',
        pausedAt: null,
        pausedTotalMs: state.pausedTotalMs + pausedFor,
        endsAt: state.remainingMs != null ? event.now + state.remainingMs : null,
        remainingMs: null,
        stepStartedAt: state.stepStartedAt != null ? state.stepStartedAt + pausedFor : null,
      };
    }

    case 'JUMP': {
      if (state.status !== 'running' && state.status !== 'paused') return state;
      if (event.index <= state.index || ctx.steps[event.index]?.kind !== 'work') return state;
      const segments = { ...state.segments };
      for (let i = state.index; i < event.index; i++) {
        const s = ctx.steps[i];
        if (s.kind === 'work' && !segments[s.segment]) segments[s.segment] = 'skipped';
      }
      const resumed = state.status === 'paused' ? reduce(state, { type: 'RESUME', now: event.now }, ctx) : state;
      return enter({ ...resumed, segments }, ctx, event.index, event.now);
    }

    case 'FINISH': {
      if (state.status === 'idle' || state.status === 'complete') return state;
      return { ...state, status: 'complete', endsAt: null, remainingMs: null, completedAt: event.now };
    }
  }
}

/** Total workout time so far, excluding pauses. */
export function elapsedMs(state: PlayerState, now: number): number {
  if (state.startedAt == null) return 0;
  const end = state.completedAt ?? (state.status === 'paused' && state.pausedAt != null ? state.pausedAt : now);
  return Math.max(0, end - state.startedAt - state.pausedTotalMs);
}

/** Time left on the current timed step, or null for untimed steps. */
export function remainingMs(state: PlayerState, now: number): number | null {
  if (state.status === 'paused') return state.remainingMs;
  if (state.endsAt == null) return null;
  return Math.max(0, state.endsAt - now);
}

/** Time spent in the current step so far (for count-up holds), excluding pauses. */
export function stepElapsedMs(state: PlayerState, now: number): number {
  if (state.stepStartedAt == null) return 0;
  const end = state.status === 'paused' && state.pausedAt != null ? state.pausedAt : now;
  return Math.max(0, end - state.stepStartedAt);
}

export function countMarks(state: PlayerState) {
  let done = 0;
  let skipped = 0;
  for (const mark of Object.values(state.segments)) mark === 'done' ? done++ : skipped++;
  return { done, skipped };
}
