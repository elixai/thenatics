// Backup files and merging, kept free of IndexedDB so they can be tested.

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
  /** Set when deleted. The record stays (Undo, and so an older backup can't bring it back). */
  deletedAt?: number;
}

/** What "Delete all history" leaves of a record: enough to keep it deleted on import or sync. */
export interface Tombstone {
  id: string;
  deletedAt: number;
}

export type Stored = Completion | Tombstone;

export const isDeleted = (r: Stored) => typeof r.deletedAt === 'number';
export const isLive = (r: Stored): r is Completion => !isDeleted(r) && 'workoutId' in r;

export interface Backup {
  completions: Completion[];
  deleted: Tombstone[];
}

export function makeBackup(all: Stored[], exportedAt = new Date()): string {
  const completions = all.filter(isLive);
  const deleted = all.filter(isDeleted).map((r) => ({ id: r.id, deletedAt: r.deletedAt! }));
  return JSON.stringify({ app: 'thenatics', format: 2, exportedAt: exportedAt.toISOString(), completions, deleted }, null, 2);
}

const validCompletion = (c: unknown): c is Completion => {
  const r = c as Completion;
  return typeof r?.id === 'string' && typeof r.workoutId === 'string' && typeof r.completedAt === 'number';
};

/** Reads a backup file (format 1 had no deletions). Throws on anything else. */
export function parseBackup(text: string): Backup {
  const data = JSON.parse(text);
  if (data?.app !== 'thenatics' || !Array.isArray(data.completions)) throw new Error('Not a Thenatics backup file.');
  const deleted = Array.isArray(data.deleted)
    ? (data.deleted as Tombstone[]).filter((t) => typeof t?.id === 'string' && typeof t.deletedAt === 'number')
    : [];
  return { completions: (data.completions as unknown[]).filter(validCompletion), deleted };
}

/**
 * What to write when importing a backup into the phone's history. Records already on the phone stay as
 * they are, and a deletion on either side wins: a deleted workout never comes back from a backup.
 */
export function mergeBackup(local: Stored[], incoming: Backup): { put: Stored[]; added: number; removed: number } {
  const byId = new Map(local.map((r) => [r.id, r]));
  const deletedIn = new Map(incoming.deleted.map((t) => [t.id, t.deletedAt]));
  const put: Stored[] = [];
  let added = 0;
  let removed = 0;
  for (const c of incoming.completions) {
    if (byId.has(c.id) || deletedIn.has(c.id)) continue;
    put.push({ ...c, deletedAt: undefined });
    added++;
  }
  for (const [id, deletedAt] of deletedIn) {
    const mine = byId.get(id);
    if (!mine) put.push({ id, deletedAt });
    else if (!isDeleted(mine)) {
      put.push({ ...mine, deletedAt });
      removed++;
    }
  }
  return { put: put.map((r) => JSON.parse(JSON.stringify(r)) as Stored), added, removed };
}
