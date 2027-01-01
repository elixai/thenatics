import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import {
  filterLibrary,
  fromSearchParams,
  isFiltered,
  levelNames,
  LEVELS,
  MUSCLE_CATEGORIES,
  muscleCategories,
  NO_FILTER,
  toSearchParams,
  type LibraryEntry,
} from './library';

const ALL = ['beginner', 'intermediate', 'advanced'];
const entry = (name: string, muscles: string[], equipment: string[] = ['none'], tags: string[] = [], levels = ALL): LibraryEntry => ({
  id: name,
  name,
  levels,
  muscles: muscleCategories(muscles),
  equipment,
  tags,
});
const LIST = [
  entry('Australian Pull Ups', ['back', 'biceps', 'rear-deltoid'], ['low-bar'], ['Upper back and lats', 'Biceps', 'Low bar'], ['beginner', 'intermediate']),
  entry('Diamond Push Ups - Weighted Vest', ['triceps', 'chest', 'shoulders'], ['weighted-vest'], ['Advanced', 'Triceps', 'Chest', 'Weighted vest'], ['advanced']),
  entry('Dips', ['triceps', 'chest'], ['dip-bars'], ['Triceps', 'Chest', 'Dip bars']),
  entry('Seated In & Outs', ['abs'], ['none'], ['Abs', 'No equipment']),
  entry('Squats', ['quads', 'glutes'], ['none'], ['Quads', 'Legs', 'No equipment']),
  entry('Tricep Extension', ['triceps'], ['none'], ['Triceps', 'No equipment']),
];
const find = (f: Partial<typeof NO_FILTER>) => filterLibrary(LIST, { ...NO_FILTER, ...f }).map((e) => e.name);

describe('exercise library', () => {
  it('shows everything, in order, without a filter', () => {
    expect(find({})).toEqual(LIST.map((e) => e.name));
    expect(find({ query: '  ' })).toHaveLength(LIST.length);
  });

  it('searches names whatever the spelling', () => {
    for (const query of ['push up', 'PUSH-UPS', 'pushup', 'pushups', 'vest diamond', 'diam']) expect(find({ query })).toEqual([LIST[1].name]);
    for (const query of ['seated in and outs', 'in & out']) expect(find({ query })).toEqual([LIST[3].name]);
    expect(find({ query: 'push down' })).toEqual([]);
  });

  it('finds muscles and equipment too, after the names', () => {
    expect(find({ query: 'triceps' })).toEqual(['Tricep Extension', LIST[1].name, 'Dips']);
    expect(find({ query: 'legs' })).toEqual(['Squats']);
    expect(find({ query: 'low bar' })).toEqual(['Australian Pull Ups']);
  });

  it('chips of one kind widen, the two kinds and the search narrow', () => {
    expect(find({ muscles: ['chest'] })).toEqual([LIST[1].name, 'Dips']);
    expect(find({ muscles: ['chest', 'back'] })).toEqual(['Australian Pull Ups', LIST[1].name, 'Dips']);
    expect(find({ muscles: ['chest', 'back'], equipment: ['dip-bars', 'low-bar'] })).toEqual(['Australian Pull Ups', 'Dips']);
    expect(find({ muscles: ['chest', 'back'], equipment: ['dip-bars', 'low-bar'], query: 'pull' })).toEqual(['Australian Pull Ups']);
    expect(find({ muscles: ['legs'], equipment: ['low-bar'] })).toEqual([]);
  });

  it('filters by level, where an exercise can suit more than one', () => {
    expect(find({ levels: ['beginner'] })).toEqual(['Australian Pull Ups', 'Dips', LIST[3].name, 'Squats', 'Tricep Extension']);
    expect(find({ levels: ['advanced'], muscles: ['chest'] })).toEqual([LIST[1].name, 'Dips']);
    expect(find({ levels: ['intermediate', 'advanced'] })).toHaveLength(LIST.length);
    expect(find({ levels: ['beginner'], query: 'diamond' })).toEqual([]);
    expect(find({ query: 'advanced' })).toEqual([LIST[1].name]);
    expect(levelNames(['advanced', 'beginner'])).toEqual(['Beginner', 'Advanced']);
  });

  it('keeps the filter in the address', () => {
    const chips = { levels: LEVELS.map((l) => l.id), muscles: MUSCLE_CATEGORIES.map((c) => c.id), equipment: ['none', 'low-bar'] };
    const filter = { query: 'in & outs', levels: ['beginner', 'advanced'], muscles: ['chest', 'abs'], equipment: ['none'] };
    expect(toSearchParams(filter)).toBe('?q=in+%26+outs&levels=beginner,advanced&muscles=chest,abs&equipment=none');
    expect(fromSearchParams(toSearchParams(filter), chips)).toEqual(filter);
    expect(toSearchParams(NO_FILTER)).toBe('');
    expect(fromSearchParams('?levels=expert&muscles=nose,abs&equipment=', chips)).toEqual({ ...NO_FILTER, muscles: ['abs'] });
    expect([isFiltered(filter), isFiltered(NO_FILTER)]).toEqual([true, false]);
  });

  it('has a chip for every muscle', () => {
    const ids = (parse(readFileSync('src/data/muscles.yaml', 'utf8')) as { id: string }[]).map((m) => m.id);
    expect(MUSCLE_CATEGORIES.flatMap((c) => c.muscles).sort()).toEqual([...ids].sort());
  });
});
