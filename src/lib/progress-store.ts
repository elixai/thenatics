import { createStore, entries, set, setMany } from 'idb-keyval';

/**
 * All workout history lives here, on the phone, in IndexedDB.
 * Records are append-only and keyed by UUID so they can be merged with a sync
 * backend later without conflicts. Swap this module's internals to add sync.
 */
export interface Completion {
  id: string;
  programId: string;
  workoutId: string;
  timelineVersion: string;
  warmup: boolean;
  startedAt: number;
  completedAt: number;
  elapsedMs: number;
  segmentsDone: number;
  segmentsSkipped: number;
  segmentsTotal: number;
  /** Ended with the X button before the last exercise. Not counted as a finished workout. */
  endedEarly: boolean;
}

const store = () => createStore('thenatics', 'progress');
const PREFIX = 'completion:';

export async function addCompletion(record: Omit<Completion, 'id'>): Promise<Completion> {
  const full = { ...record, id: crypto.randomUUID() };
  await set(PREFIX + full.id, full, store());
  return full;
}

export async function listCompletions(): Promise<Completion[]> {
  try {
    const all = await entries<string, Completion>(store());
    return all
      .filter(([key]) => String(key).startsWith(PREFIX))
      .map(([, value]) => value)
      .sort((a, b) => a.completedAt - b.completedAt);
  } catch {
    return []; // IndexedDB unavailable (some private modes)
  }
}

/** Distinct workouts of a program finished at least once. */
export async function finishedWorkoutIds(programId: string): Promise<Set<string>> {
  const list = await listCompletions();
  return new Set(list.filter((c) => c.programId === programId && !c.endedEarly).map((c) => c.workoutId));
}

export async function exportJSON(): Promise<string> {
  return JSON.stringify({ app: 'thenatics', format: 1, exportedAt: new Date().toISOString(), completions: await listCompletions() }, null, 2);
}

/** Adds records from a backup; existing records with the same id are left as they are. */
export async function importJSON(text: string): Promise<number> {
  const data = JSON.parse(text);
  if (data?.app !== 'thenatics' || !Array.isArray(data.completions)) throw new Error('Not a Thenatics backup file.');
  const existing = new Set((await listCompletions()).map((c) => c.id));
  const fresh = (data.completions as Completion[]).filter(
    (c) => typeof c?.id === 'string' && typeof c.workoutId === 'string' && typeof c.completedAt === 'number' && !existing.has(c.id),
  );
  await setMany(fresh.map((c) => [PREFIX + c.id, c]), store());
  return fresh.length;
}
