import { describe, expect, it } from 'vitest';
import { countMarks, elapsedMs, initialState, type MachineContext, type PlayerEvent, type PlayerState, reduce, remainingMs } from './player-machine';
import { buildTimeline } from './timeline';
import type { WorkoutDef } from './types';

const workout: WorkoutDef = {
  title: 'Test',
  blocks: [
    { kind: 'warmup', title: 'Warm-up', sets: 2, restAfterBlock: 60, items: [{ exercise: 'jacks', work: { type: 'time', seconds: 30 }, rest: 30 }] },
    {
      kind: 'round',
      title: 'Round 1',
      sets: 1,
      items: [
        { exercise: 'push-up', work: { type: 'reps', reps: 10 }, rest: 45 },
        { exercise: 'side-plank', work: { type: 'time', seconds: 20, perSide: true }, rest: 45 },
        { exercise: 'squat', work: { type: 'reps', reps: 15 }, rest: 45 },
      ],
    },
  ],
};
// Steps: 0 ready(5s) 1 jacks 2 rest30 3 jacks 4 rest60(block) 5 push-up 6 rest45 7 plank L 8 switch 9 plank R 10 rest45 11 squat
const { steps } = buildTimeline(workout);

function run(events: PlayerEvent[], autoAdvance = true, from: PlayerState = initialState()) {
  const ctx: MachineContext = { steps, autoAdvance };
  return events.reduce((s, e) => reduce(s, e, ctx), from);
}

describe('player state machine', () => {
  it('starts on the get-ready step with a 5 s countdown', () => {
    const s = run([{ type: 'START', now: 0 }]);
    expect(s).toMatchObject({ status: 'running', index: 0, endsAt: 5000 });
    expect(remainingMs(s, 2000)).toBe(3000);
  });

  it('advances timed steps on the clock and marks work done', () => {
    const s = run([{ type: 'START', now: 0 }, { type: 'TICK', now: 5000 }, { type: 'TICK', now: 35000 }]);
    expect(s.index).toBe(2); // rest after first jacks
    expect(s.segments).toEqual({ 0: 'done' });
    expect(s.endsAt).toBe(65000);
  });

  it('catches up through several timed steps after the screen was locked', () => {
    // 5 s ready + 30 jacks + 30 rest + 30 jacks + 60 block rest = 155 s, then push-up (reps) waits.
    const s = run([{ type: 'START', now: 0 }, { type: 'TICK', now: 200000 }]);
    expect(s.index).toBe(5);
    expect(s.endsAt).toBeNull();
    expect(s.segments).toEqual({ 0: 'done', 1: 'done' });
  });

  it('waits on a timed exercise when Auto-Toggle is off', () => {
    const s = run([{ type: 'START', now: 0 }, { type: 'TICK', now: 5000 }, { type: 'TICK', now: 40000 }], false);
    expect(s).toMatchObject({ index: 1, timeUp: true });
    const done = run([{ type: 'COMPLETE', now: 41000 }], false, s);
    expect(done).toMatchObject({ index: 2, timeUp: false, endsAt: 71000 });
  });

  it('waits on rep exercises until Complete Exercise', () => {
    let s = run([{ type: 'START', now: 0 }, { type: 'TICK', now: 200000 }]);
    s = run([{ type: 'TICK', now: 900000 }], true, s);
    expect(s.index).toBe(5);
    s = run([{ type: 'COMPLETE', now: 900000 }], true, s);
    expect(s).toMatchObject({ index: 6, endsAt: 945000 });
    expect(s.segments[2]).toBe('done');
  });

  it('adjusts and skips rests', () => {
    let s = run([{ type: 'START', now: 0 }, { type: 'TICK', now: 35000 }]); // in 30 s rest, ends at 65000
    s = run([{ type: 'ADD_TIME', now: 36000, deltaMs: 10000 }], true, s);
    expect(s.endsAt).toBe(75000);
    s = run([{ type: 'ADD_TIME', now: 36000, deltaMs: -60000 }], true, s);
    expect(s.endsAt).toBe(36000); // never earlier than now
    s = run([{ type: 'SKIP_REST', now: 37000 }], true, s);
    expect(s).toMatchObject({ index: 3, endsAt: 67000 });
  });

  it('ignores ±10 and Skip Rest during work', () => {
    const s = run([{ type: 'START', now: 0 }, { type: 'TICK', now: 5000 }]);
    expect(run([{ type: 'ADD_TIME', now: 6000, deltaMs: 10000 }], true, s)).toBe(s);
    expect(run([{ type: 'SKIP_REST', now: 6000 }], true, s)).toBe(s);
  });

  it('runs both sides of a per-side hold before marking it done', () => {
    let s = run([{ type: 'START', now: 0 }, { type: 'JUMP', now: 0, index: 7 }]);
    expect(s.index).toBe(7);
    s = run([{ type: 'TICK', now: 20000 }], true, s);
    expect(s.index).toBe(8); // switch
    expect(s.segments[3]).toBeUndefined();
    s = run([{ type: 'TICK', now: 25000 }, { type: 'TICK', now: 45000 }], true, s);
    expect(s.index).toBe(10);
    expect(s.segments[3]).toBe('done');
  });

  it('marks jumped-over work as skipped', () => {
    const s = run([{ type: 'START', now: 0 }, { type: 'TICK', now: 5000 }, { type: 'JUMP', now: 6000, index: 5 }]);
    expect(s.index).toBe(5);
    expect(s.segments).toEqual({ 0: 'skipped', 1: 'skipped' });
    expect(countMarks(s)).toEqual({ done: 0, skipped: 2 });
  });

  it('only jumps forward, onto work steps', () => {
    const s = run([{ type: 'START', now: 0 }, { type: 'TICK', now: 5000 }]);
    expect(run([{ type: 'JUMP', now: 6000, index: 0 }], true, s)).toBe(s);
    expect(run([{ type: 'JUMP', now: 6000, index: 4 }], true, s)).toBe(s); // a rest
  });

  it('pauses and resumes without losing time', () => {
    let s = run([{ type: 'START', now: 0 }, { type: 'TICK', now: 5000 }, { type: 'PAUSE', now: 15000 }]);
    expect(s).toMatchObject({ status: 'paused', remainingMs: 20000, endsAt: null });
    s = run([{ type: 'TICK', now: 100000 }], true, s);
    expect(s.index).toBe(1); // ticks do nothing while paused
    s = run([{ type: 'RESUME', now: 100000 }], true, s);
    expect(s).toMatchObject({ status: 'running', endsAt: 120000 });
    expect(elapsedMs(s, 120000)).toBe(35000);
  });

  it('completes after the last step and records the time', () => {
    let s = run([{ type: 'START', now: 0 }, { type: 'JUMP', now: 0, index: 11 }]);
    s = run([{ type: 'COMPLETE', now: 50000 }], true, s);
    expect(s).toMatchObject({ status: 'complete', completedAt: 50000 });
    expect(elapsedMs(s, 999999)).toBe(50000);
    expect(countMarks(s)).toEqual({ done: 1, skipped: 4 });
  });

  it('can finish early', () => {
    const s = run([{ type: 'START', now: 0 }, { type: 'FINISH', now: 1000 }]);
    expect(s.status).toBe('complete');
  });
});
