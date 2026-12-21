import { clear, createStore, entries, get, set, setMany } from 'idb-keyval';
import { isLive, makeBackup, mergeBackup, parseBackup, type Completion, type Stored } from './backup';

export type { Completion } from './backup';

/**
 * All workout history lives here, on the phone, in IndexedDB.
 * Records are keyed by UUID so they can be merged with a sync backend later without conflicts.
 * Deleting marks a record (deletedAt) rather than erasing it, so Undo works and a deletion
 * travels with backups. Swap this module's internals to add sync.
 */

const store = () => createStore('thenatics', 'progress');
const PREFIX = 'completion:';
const SESSION_PREFIX = 'thenatics:session:';

/** crypto.randomUUID() only exists on HTTPS and localhost; phones testing over LAN http need a fallback. */
function uuid(): string {
  if (typeof crypto.randomUUID === 'function') return crypto.randomUUID();
  const b = crypto.getRandomValues(new Uint8Array(16));
  b[6] = (b[6] & 0x0f) | 0x40; // version 4
  b[8] = (b[8] & 0x3f) | 0x80; // variant
  const h = Array.from(b, (x) => x.toString(16).padStart(2, '0')).join('');
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`;
}

export async function addCompletion(record: Omit<Completion, 'id'>): Promise<Completion> {
  const full = { ...record, id: uuid() };
  await set(PREFIX + full.id, full, store());
  return full;
}

/** Every record, deleted ones included. */
async function allRecords(): Promise<Stored[]> {
  try {
    const all = await entries<string, Stored>(store());
    return all.filter(([key]) => String(key).startsWith(PREFIX)).map(([, value]) => value);
  } catch {
    return []; // IndexedDB unavailable (some private modes)
  }
}

/** Workouts in history (not deleted), oldest first. */
export async function listCompletions(): Promise<Completion[]> {
  return (await allRecords()).filter(isLive).sort((a, b) => a.completedAt - b.completedAt);
}

/** Distinct workouts of a program finished at least once. */
export async function finishedWorkoutIds(programId: string): Promise<Set<string>> {
  const list = await listCompletions();
  return new Set(list.filter((c) => c.programId === programId && !c.endedEarly).map((c) => c.workoutId));
}

export async function deleteCompletion(id: string): Promise<void> {
  const r = await get<Stored>(PREFIX + id, store());
  if (r && isLive(r)) await set(PREFIX + id, { ...r, deletedAt: Date.now() }, store());
}

/** Undo a delete. */
export async function restoreCompletion(id: string): Promise<void> {
  const r = await get<Stored>(PREFIX + id, store());
  if (r && 'workoutId' in r) {
    const { deletedAt: _, ...rest } = r;
    await set(PREFIX + id, rest, store());
  }
}

/**
 * Deletes every workout, keeping only each record's id and deletion time, and any paused
 * workouts waiting to be resumed. Returns how many workouts were deleted.
 */
export async function deleteAllHistory(): Promise<number> {
  const all = await allRecords();
  const now = Date.now();
  const live = all.filter(isLive).length;
  await clear(store());
  await setMany(all.map((r) => [PREFIX + r.id, { id: r.id, deletedAt: r.deletedAt ?? now }]), store());
  for (const key of Object.keys(localStorage)) if (key.startsWith(SESSION_PREFIX)) localStorage.removeItem(key);
  return live;
}

export async function exportJSON(): Promise<string> {
  return makeBackup(await allRecords());
}

/** Adds the workouts in a backup and applies its deletions. Throws if the file isn't a backup. */
export async function importJSON(text: string): Promise<{ added: number; removed: number }> {
  const { put, added, removed } = mergeBackup(await allRecords(), parseBackup(text));
  await setMany(put.map((r) => [PREFIX + r.id, r]), store());
  return { added, removed };
}
