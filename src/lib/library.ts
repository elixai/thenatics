/**
 * The exercise library (pages/exercises.astro): its categories, and what a search and the chosen chips leave over.
 * Runs in the browser and in tests; it knows nothing about the page.
 */

/** Muscle chips, in the order they're shown. A chip covers one or more muscles of src/data/muscles.yaml. */
export const MUSCLE_CATEGORIES = [
  { id: 'chest', name: 'Chest', muscles: ['chest'] },
  // Rear delts work in pulling exercises, so that's where people look for them.
  { id: 'back', name: 'Back', muscles: ['back', 'traps', 'lower-back', 'rear-deltoid'] },
  { id: 'shoulders', name: 'Shoulders', muscles: ['shoulders', 'medial-deltoid'] },
  { id: 'biceps', name: 'Biceps', muscles: ['biceps'] },
  { id: 'triceps', name: 'Triceps', muscles: ['triceps'] },
  { id: 'forearms', name: 'Forearms', muscles: ['forearms'] },
  { id: 'abs', name: 'Abs', muscles: ['abs', 'obliques'] },
  { id: 'glutes', name: 'Glutes', muscles: ['glutes'] },
  { id: 'legs', name: 'Legs', muscles: ['quads', 'hamstrings', 'calves'] },
];

/** The equipment chip for exercises that need none. */
export const NO_EQUIPMENT = 'none';

/** The muscle chips an exercise belongs to. */
export const muscleCategories = (muscles: string[]): string[] =>
  MUSCLE_CATEGORIES.filter((c) => c.muscles.some((m) => muscles.includes(m))).map((c) => c.id);

export interface LibraryEntry {
  id: string;
  name: string;
  /** Chips it belongs to. */
  muscles: string[];
  equipment: string[];
  /** What else it can be found by: the names of its muscles and equipment. */
  tags: string[];
}

export interface LibraryFilter {
  query: string;
  muscles: string[];
  equipment: string[];
}

export const NO_FILTER: LibraryFilter = { query: '', muscles: [], equipment: [] };

export const isFiltered = (f: LibraryFilter) => !!(words(f.query).length || f.muscles.length || f.equipment.length);

/** Lower-case words without punctuation or a plural s: "Seated In & Outs" and "seated in and out" are the same. */
export const words = (text: string): string[] =>
  text
    .toLowerCase()
    .replace(/[&+]/g, ' and ')
    .split(/[^a-z0-9]+/)
    .filter(Boolean)
    .map((w) => (w.length > 3 && /[^s]s$/.test(w) ? w.slice(0, -1) : w));

/** 2 when every searched word is in its name, 1 when some are only in its muscles or equipment, 0 when one is nowhere. */
function rank(entry: LibraryEntry, search: string[]): 0 | 1 | 2 {
  const name = words(entry.name);
  const joined = name.join('');
  const tags = entry.tags.flatMap(words);
  let best: 1 | 2 = 2;
  for (const word of search) {
    // "pushup" and "pullups" as one word are fine too
    if (name.some((n) => n.startsWith(word)) || (word.length > 4 && joined.includes(word))) continue;
    if (!tags.some((t) => t.startsWith(word))) return 0;
    best = 1;
  }
  return best;
}

/**
 * The entries that match, those found by name first and otherwise in the order given.
 * Chips of one kind widen the choice (chest or back); the two kinds and the search narrow it
 * (chest or back, and no equipment).
 */
export function filterLibrary<T extends LibraryEntry>(entries: T[], { query, muscles, equipment }: LibraryFilter): T[] {
  const search = words(query);
  const any = (chosen: string[], has: string[]) => !chosen.length || chosen.some((c) => has.includes(c));
  const hits = entries
    .filter((e) => any(muscles, e.muscles) && any(equipment, e.equipment))
    .map((e) => ({ e, r: rank(e, search) }))
    .filter(({ r }) => r > 0);
  return [...hits.filter(({ r }) => r === 2), ...hits.filter(({ r }) => r === 1)].map(({ e }) => e);
}

/** The filter as the end of the page's address: "?q=push+up&muscles=chest,back", or "" for none. */
export function toSearchParams({ query, muscles, equipment }: LibraryFilter): string {
  const parts = [
    query.trim() && `q=${encodeURIComponent(query.trim()).replace(/%20/g, '+')}`,
    muscles.length && `muscles=${muscles.join(',')}`,
    equipment.length && `equipment=${equipment.join(',')}`,
  ].filter(Boolean);
  return parts.length ? `?${parts.join('&')}` : '';
}

/** And back. Chips the page doesn't have are left out. */
export function fromSearchParams(search: string, chips: { muscles: string[]; equipment: string[] }): LibraryFilter {
  const params = new URLSearchParams(search);
  const list = (key: 'muscles' | 'equipment') => {
    const asked = (params.get(key) ?? '').split(',');
    return chips[key].filter((c) => asked.includes(c));
  };
  return { query: params.get('q') ?? '', muscles: list('muscles'), equipment: list('equipment') };
}
