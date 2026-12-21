import { describe, expect, it } from 'vitest';
import { addDays, dayHeading, dayKey, monthGrid, muscleRecency, restAfterEach, streaks, timeAgo, totalTime } from './history';

/** Noon local time on a day, so tests don't depend on the machine's time zone. */
const at = (key: string, hour = 12) => {
  const [y, m, d] = key.split('-').map(Number);
  return new Date(y, m - 1, d, hour).getTime();
};
const w = (key: string, restAfter = 0, hour = 12) => ({ completedAt: at(key, hour), restAfter });

describe('day keys', () => {
  it('uses the local day and steps across month ends', () => {
    expect(dayKey(at('2026-12-20', 23))).toBe('2026-12-20');
    expect(addDays('2026-12-31', 1)).toBe('2027-01-01');
    expect(addDays('2026-03-01', -1)).toBe('2026-02-28');
  });
});

describe('streaks', () => {
  it('is zero with no workouts', () => {
    expect(streaks([], '2026-12-20')).toEqual({ current: 0, longest: 0 });
  });

  it('counts back-to-back days, and today without a workout yet does not break it', () => {
    const e = [w('2026-12-18'), w('2026-12-19'), w('2026-12-20')];
    expect(streaks(e, '2026-12-20')).toEqual({ current: 3, longest: 3 });
    expect(streaks(e, '2026-12-21')).toEqual({ current: 3, longest: 3 });
    expect(streaks(e, '2026-12-22')).toEqual({ current: 0, longest: 3 });
  });

  it('keeps going over the rest days the program schedules, and counts them', () => {
    // Week 1: Mon Upper, Tue Lower, Wed rest, Thu Full Body.
    const e = [w('2026-12-14'), w('2026-12-15', 1), w('2026-12-17')];
    expect(streaks(e, '2026-12-17')).toEqual({ current: 4, longest: 4 });
  });

  it('breaks when the days off run past the scheduled rest', () => {
    const e = [w('2026-12-14'), w('2026-12-15', 1), w('2026-12-18')];
    // 14–15 plus the rest day 16 = 3; then 18 starts again.
    expect(streaks(e, '2026-12-18')).toEqual({ current: 1, longest: 3 });
  });

  it('counts a scheduled rest day that is today or has just passed', () => {
    const e = [w('2026-12-18'), w('2026-12-19', 2)];
    expect(streaks(e, '2026-12-20').current).toBe(3);
    expect(streaks(e, '2026-12-21').current).toBe(4);
    expect(streaks(e, '2026-12-22').current).toBe(4); // today not over yet
    expect(streaks(e, '2026-12-23').current).toBe(0);
  });

  it('takes the rest allowance from the last workout of the day', () => {
    const e = [w('2026-12-14', 0, 9), w('2026-12-14', 2, 18), w('2026-12-17')];
    expect(streaks(e, '2026-12-17').current).toBe(4);
  });
});

describe('restAfterEach', () => {
  it('counts the rest days that follow each workout', () => {
    const r = restAfterEach(['a', 'b', null, 'c', null, null, 'd']);
    expect([...r]).toEqual([
      ['a', 0],
      ['b', 1],
      ['c', 2],
      ['d', 0],
    ]);
  });
});

describe('muscleRecency', () => {
  it('shades by the most recent workout for each muscle', () => {
    const r = muscleRecency(
      [
        { completedAt: at('2026-12-10'), muscles: ['quads', 'abs'] },
        { completedAt: at('2026-12-18'), muscles: ['abs'] },
        { completedAt: at('2026-12-19'), muscles: ['chest'] },
      ],
      '2026-12-20',
    );
    expect(Object.fromEntries(r)).toEqual({ quads: 3, abs: 2, chest: 1 });
  });
});

describe('monthGrid', () => {
  it('starts weeks on Sunday', () => {
    const g = monthGrid(2026, 11); // December 2026 starts on a Tuesday
    expect(g.slice(0, 3)).toEqual([null, null, '2026-12-01']);
    expect(g.length).toBe(2 + 31);
  });
});

describe('labels', () => {
  it('names days', () => {
    expect(dayHeading('2026-12-20', '2026-12-20')).toBe('Today, 20 December');
    expect(dayHeading('2026-12-19', '2026-12-20')).toBe('Yesterday, 19 December');
    expect(dayHeading('2026-12-18', '2026-12-20')).toBe('Friday, 18 December');
    expect(dayHeading('2025-12-18', '2026-12-20')).toBe('Thursday, 18 December 2025');
  });

  it('says how long ago', () => {
    const now = at('2026-12-20', 18);
    expect(timeAgo(now - 20_000, now)).toBe('Just now');
    expect(timeAgo(now - 40 * 60_000, now)).toBe('40 minutes ago');
    expect(timeAgo(now - 3 * 3_600_000, now)).toBe('3 hours ago');
    expect(timeAgo(at('2026-12-19', 20), now)).toBe('Yesterday');
    expect(timeAgo(at('2026-12-16'), now)).toBe('4 days ago');
  });

  it('totals time', () => {
    expect(totalTime(40 * 60_000)).toBe('40 min');
    expect(totalTime(200 * 60_000)).toBe('3 h 20 min');
  });
});
