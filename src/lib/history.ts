// Pure helpers for the My Progress page: local calendar days, streaks, heatmap recency, month grids.
// Days are 'YYYY-MM-DD' strings in the phone's time zone; arithmetic goes through day numbers
// (days since 1970-01-01) so daylight-saving changes never shift a day.

export type DayKey = string;

const pad = (n: number) => String(n).padStart(2, '0');

/** The local calendar day of a timestamp. */
export function dayKey(t: number | Date): DayKey {
  const d = typeof t === 'number' ? new Date(t) : t;
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

export function dayNumber(key: DayKey): number {
  const [y, m, d] = key.split('-').map(Number);
  return Math.round(Date.UTC(y, m - 1, d) / 86_400_000);
}

export function keyFromNumber(n: number): DayKey {
  const d = new Date(n * 86_400_000);
  return `${d.getUTCFullYear()}-${pad(d.getUTCMonth() + 1)}-${pad(d.getUTCDate())}`;
}

export const addDays = (key: DayKey, n: number) => keyFromNumber(dayNumber(key) + n);

export interface StreakEntry {
  completedAt: number;
  /** Rest days the program schedules right after this workout's day. */
  restAfter: number;
}

export interface Streaks {
  current: number;
  longest: number;
}

/**
 * Streaks in calendar days. A day without a workout keeps a streak going when the program schedules
 * a rest day there: after a workout, as many days off as the rest days that follow it in its program.
 * Those rest days count towards the streak. Today without a workout yet doesn't break it.
 */
export function streaks(entries: StreakEntry[], today: DayKey): Streaks {
  if (!entries.length) return { current: 0, longest: 0 };
  // Rest allowance per workout day: from that day's last workout.
  const allowance = new Map<number, { at: number; rest: number }>();
  for (const e of entries) {
    const n = dayNumber(dayKey(e.completedAt));
    const prev = allowance.get(n);
    if (!prev || e.completedAt >= prev.at) allowance.set(n, { at: e.completedAt, rest: Math.max(0, e.restAfter) });
  }
  const days = [...allowance.keys()].sort((a, b) => a - b);
  const rest = (n: number) => allowance.get(n)!.rest;

  let longest = 0;
  let start = days[0];
  let last = days[0];
  for (const d of days.slice(1)) {
    if (d - last - 1 <= rest(last)) {
      last = d;
      continue;
    }
    longest = Math.max(longest, last - start + 1 + rest(last));
    start = last = d;
  }
  const t = dayNumber(today);
  const alive = t - last - 1 <= rest(last);
  const length = last - start + 1 + Math.max(0, Math.min(rest(last), t - last));
  return { current: alive ? length : 0, longest: Math.max(longest, length) };
}

/** Rest days that follow each workout in a program's day-by-day schedule (null = a rest day). */
export function restAfterEach(schedule: (string | null)[]): Map<string, number> {
  const out = new Map<string, number>();
  schedule.forEach((id, i) => {
    if (!id) return;
    let n = 0;
    while (i + 1 + n < schedule.length && schedule[i + 1 + n] === null) n++;
    out.set(id, n);
  });
  return out;
}

export type Recency = 1 | 2 | 3;

/** Heatmap shade per muscle: 1 = trained today or yesterday, 2 = 2–3 days ago, 3 = 4 or more days ago. */
export function muscleRecency(entries: { completedAt: number; muscles: string[] }[], today: DayKey): Map<string, Recency> {
  const latest = new Map<string, number>();
  for (const e of entries) {
    const n = dayNumber(dayKey(e.completedAt));
    for (const m of e.muscles) latest.set(m, Math.max(latest.get(m) ?? -Infinity, n));
  }
  const t = dayNumber(today);
  const out = new Map<string, Recency>();
  for (const [m, n] of latest) {
    const ago = t - n;
    out.set(m, ago <= 1 ? 1 : ago <= 3 ? 2 : 3);
  }
  return out;
}

/** Cells of a month calendar, weeks starting on Sunday: null for the blanks before the 1st. */
export function monthGrid(year: number, month: number): (DayKey | null)[] {
  const first = new Date(Date.UTC(year, month, 1));
  const count = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();
  const cells: (DayKey | null)[] = Array(first.getUTCDay()).fill(null);
  for (let d = 1; d <= count; d++) cells.push(`${year}-${pad(month + 1)}-${pad(d)}`);
  return cells;
}

/** "Today, 20 December", "Yesterday, 19 December", "Friday, 18 December" (year added when not this year). */
export function dayHeading(key: DayKey, today: DayKey): string {
  const [y, m, d] = key.split('-').map(Number);
  const date = new Date(y, m - 1, d);
  const sameYear = key.slice(0, 4) === today.slice(0, 4);
  const dm = date.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', ...(sameYear ? {} : { year: 'numeric' }) });
  const diff = dayNumber(today) - dayNumber(key);
  const name = diff === 0 ? 'Today' : diff === 1 ? 'Yesterday' : date.toLocaleDateString('en-GB', { weekday: 'long' });
  return `${name}, ${dm}`;
}

/** "Just now", "40 minutes ago", "3 hours ago", "Yesterday", "4 days ago", then "12 Dec". */
export function timeAgo(t: number, now: number): string {
  const s = Math.max(0, Math.round((now - t) / 1000));
  if (s < 60) return 'Just now';
  const min = Math.round(s / 60);
  if (min < 60) return `${min} minute${min === 1 ? '' : 's'} ago`;
  const h = Math.round(min / 60);
  if (h < 24 && dayKey(t) === dayKey(now)) return `${h} hour${h === 1 ? '' : 's'} ago`;
  const days = dayNumber(dayKey(now)) - dayNumber(dayKey(t));
  if (days <= 1) return 'Yesterday';
  if (days < 7) return `${days} days ago`;
  return new Date(t).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });
}

/** "40 min", "3 h 20 min". */
export function totalTime(ms: number): string {
  const min = Math.round(ms / 60_000);
  if (min < 60) return `${min} min`;
  return `${Math.floor(min / 60)} h ${min % 60} min`;
}
