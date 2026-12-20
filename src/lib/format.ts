import type { Side, Work } from './types';

const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? '' : 's'}`;

/** "30 Seconds", "10 Reps each", "Max reps": the overview list style. */
export function formatWork(work: Work, capitalise = true): string {
  const cap = (s: string) => (capitalise ? s.replace(/\b(second|rep)/g, (m) => m[0].toUpperCase() + m.slice(1)) : s);
  let text: string;
  switch (work.type) {
    case 'time':
      text = cap(plural(work.seconds, 'second')) + (work.perSide ? ' each side' : '');
      break;
    case 'reps':
      text = cap(plural(work.reps, 'rep')) + (work.perSide ? ' each' : '');
      break;
    case 'maxReps':
      text = 'Max reps' + (work.perSide ? ' each' : '');
      break;
    case 'maxHold':
      text = 'Max hold' + (work.perSide ? ' each side' : '');
      break;
  }
  return work.load ? `${text} · ${work.load}` : text;
}

/** "Rest 45 seconds" */
export function formatRest(seconds: number): string {
  if (seconds <= 0) return 'No rest';
  return `Rest ${plural(seconds, 'second')}`;
}

/** "2m", "1m 30s", "45s" for block-level rest pills. */
export function formatShortDuration(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  if (m && s) return `${m}m ${s}s`;
  if (m) return `${m}m`;
  return `${s}s`;
}

/** 00:55, 1:02:03 */
export function clock(ms: number): string {
  const total = Math.floor(ms / 1000);
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  const mm = String(m).padStart(2, '0');
  const ss = String(s).padStart(2, '0');
  return h ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
}

export const sideLabel = (side?: Side) => (side ? (side === 'left' ? 'Left side' : 'Right side') : '');

export function slugify(text: string): string {
  return text
    .toLowerCase()
    .replace(/&/g, 'and')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/(^-|-$)/g, '');
}
