import { describe, expect, it } from 'vitest';
import { isLive, makeBackup, mergeBackup, parseBackup, type Completion, type Stored } from './backup';

const rec = (id: string, extra: Partial<Completion> = {}): Completion => ({
  id,
  programId: 'p',
  workoutId: 'p/w1-abs',
  timelineVersion: 'v',
  warmup: true,
  startedAt: 1,
  completedAt: 2,
  elapsedMs: 1,
  segmentsDone: 1,
  segmentsSkipped: 0,
  segmentsTotal: 1,
  endedEarly: false,
  ...extra,
});

describe('backup', () => {
  it('writes live records and deletions separately, and reads them back', () => {
    const all: Stored[] = [rec('a'), rec('b', { deletedAt: 9 }), { id: 'c', deletedAt: 8 }];
    const back = parseBackup(makeBackup(all));
    expect(back.completions.map((c) => c.id)).toEqual(['a']);
    expect(back.deleted).toEqual([
      { id: 'b', deletedAt: 9 },
      { id: 'c', deletedAt: 8 },
    ]);
  });

  it('reads the first backup format, which had no deletions', () => {
    const back = parseBackup(JSON.stringify({ app: 'thenatics', format: 1, completions: [rec('a'), { junk: 1 }] }));
    expect(back).toEqual({ completions: [rec('a')], deleted: [] });
  });

  it('rejects other files', () => {
    expect(() => parseBackup('{"hello":1}')).toThrow('Not a Thenatics backup file.');
  });

  it('adds new records, leaves existing ones, and lets a deletion on either side win', () => {
    const local: Stored[] = [rec('keep'), rec('gone-here', { deletedAt: 5 }), rec('delete-me')];
    const { put, added, removed } = mergeBackup(local, {
      completions: [rec('keep', { elapsedMs: 999 }), rec('gone-here'), rec('new'), rec('gone-there')],
      deleted: [
        { id: 'delete-me', deletedAt: 7 },
        { id: 'gone-there', deletedAt: 6 },
      ],
    });
    expect(added).toBe(1);
    expect(removed).toBe(1);
    const byId = Object.fromEntries(put.map((r) => [r.id, r]));
    expect(Object.keys(byId).sort()).toEqual(['delete-me', 'gone-there', 'new']);
    expect(isLive(byId.new)).toBe(true);
    expect(byId['delete-me']).toMatchObject({ workoutId: 'p/w1-abs', deletedAt: 7 });
    expect(byId['gone-there']).toEqual({ id: 'gone-there', deletedAt: 6 });
  });
});
