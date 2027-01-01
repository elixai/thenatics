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

/** Level chips, from easy to hard. An exercise can suit more than one. */
export const LEVELS = [
  { id: 'beginner', name: 'Beginner' },
  { id: 'intermediate', name: 'Intermediate' },
  { id: 'advanced', name: 'Advanced' },
] as const;

/** The names of an exercise's levels, from easy to hard. */
export const levelNames = (levels: readonly string[]): string[] => LEVELS.filter((l) => levels.includes(l.id)).map((l) => l.name);

/** The muscle chips an exercise belongs to. */
export const muscleCategories = (muscles: string[]): string[] =>
  MUSCLE_CATEGORIES.filter((c) => c.muscles.some((m) => muscles.includes(m))).map((c) => c.id);

export interface LibraryEntry {
  id: string;
  name: string;
  /** Chips it belongs to. */
  levels: string[];
  muscles: string[];
  equipment: string[];
  /** What else it can be found by: the names of its levels, muscles and equipment. */
  tags: string[];
}

/** The kinds of chips, in the order they're shown. */
export const CHIP_KINDS = ['levels', 'muscles', 'equipment'] as const;
export type ChipKind = (typeof CHIP_KINDS)[number];

export interface LibraryFilter extends Record<ChipKind, string[]> {
  query: string;
}

export const NO_FILTER: LibraryFilter = { query: '', levels: [], muscles: [], equipment: [] };

export const isFiltered = (f: LibraryFilter) => words(f.query).length > 0 || CHIP_KINDS.some((kind) => f[kind].length > 0);

/** Lower-case words without punctuation or a plural s: "Seated In & Outs" and "seated in and out" are the same. */
export const words = (text: string): string[] =>
  text
    .toLowerCase()
    .replace(/[&+]/g, ' and ')
    .split(/[^a-z0-9]+/)
    .filter(Boolean)
    .map((w) => (w.length > 3 && /[^s]s$/.test(w) ? w.slice(0, -1) : w));

/** 2 when every searched word is in its name, 1 when some are only in its levels, muscles or equipment, 0 when one is nowhere. */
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
 * Chips of one kind widen the choice (chest or back); the kinds and the search narrow it
 * (chest or back, and no equipment, and for beginners).
 */
export function filterLibrary<T extends LibraryEntry>(entries: T[], filter: LibraryFilter): T[] {
  const search = words(filter.query);
  const any = (chosen: string[], has: string[]) => !chosen.length || chosen.some((c) => has.includes(c));
  const hits = entries
    .filter((e) => CHIP_KINDS.every((kind) => any(filter[kind], e[kind])))
    .map((e) => ({ e, r: rank(e, search) }))
    .filter(({ r }) => r > 0);
  return [...hits.filter(({ r }) => r === 2), ...hits.filter(({ r }) => r === 1)].map(({ e }) => e);
}

/** The filter as the end of the page's address: "?q=push+up&levels=beginner&muscles=chest,back", or "" for none. */
export function toSearchParams(filter: LibraryFilter): string {
  const query = filter.query.trim();
  const parts = [
    query && `q=${encodeURIComponent(query).replace(/%20/g, '+')}`,
    ...CHIP_KINDS.map((kind) => filter[kind].length && `${kind}=${filter[kind].join(',')}`),
  ].filter(Boolean);
  return parts.length ? `?${parts.join('&')}` : '';
}

/** And back. Chips the page doesn't have are left out. */
export function fromSearchParams(search: string, chips: Record<ChipKind, string[]>): LibraryFilter {
  const params = new URLSearchParams(search);
  const list = (kind: ChipKind) => {
    const asked = (params.get(kind) ?? '').split(',');
    return chips[kind].filter((c) => asked.includes(c));
  };
  return { query: params.get('q') ?? '', levels: list('levels'), muscles: list('muscles'), equipment: list('equipment') };
}
