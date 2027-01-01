/**
 * The exercise library (pages/exercises.astro): searching, filtering with chips, and one sheet in which the
 * athlete performs the exercise that was tapped. The search and the chips are kept in the page's address,
 * so they survive a reload and can be shared.
 */
import type { MediaInfo, MoveInfo } from '../lib/types';
import { CHIP_KINDS, filterLibrary, fromSearchParams, isFiltered, levelNames, NO_FILTER, toSearchParams, type ChipKind, type LibraryEntry, type LibraryFilter } from '../lib/library';
import { createStage, setStage } from './athlete/stage';
import { closableSheets, openDialog } from './dialog';

interface Entry extends LibraryEntry {
  muscleNames: string[];
  equipmentNames: string[];
  media: MediaInfo & { move: MoveInfo };
}

const $ = <T extends HTMLElement>(selector: string) => document.querySelector<T>(selector)!;
const entries = JSON.parse($('#library').textContent!) as Entry[];
const byId = new Map(entries.map((e) => [e.id, e]));

const form = $<HTMLFormElement>('[data-filter-form]');
const input = form.querySelector('input')!;
const clearSearch = $('[data-clear-search]');
const count = $('[data-count]');
const list = $('[data-list]');
const empty = $('[data-empty]');
const chips = [...form.querySelectorAll<HTMLButtonElement>('[data-kind]')];
const rows = new Map([...list.querySelectorAll<HTMLElement>('[data-exercise]')].map((b) => [b.dataset.exercise!, b.closest('li')!]));

// ---------- searching and filtering ----------

const chipIds = (kind: ChipKind) => chips.filter((c) => c.dataset.kind === kind).map((c) => c.value);
let filter: LibraryFilter = fromSearchParams(location.search, { levels: chipIds('levels'), muscles: chipIds('muscles'), equipment: chipIds('equipment') });

function show() {
  const hits = filterLibrary(entries, filter);
  list.replaceChildren(...hits.map((e) => rows.get(e.id)!));
  list.hidden = !hits.length;
  empty.hidden = !!hits.length;
  const filtered = isFiltered(filter);
  count.textContent = `${filtered ? `${hits.length} of ` : ''}${entries.length} exercises`;
  $('.lib-status [data-clear]').hidden = !filtered || !hits.length; // with no results there's a bigger one
  clearSearch.hidden = !input.value;
  for (const c of chips) c.setAttribute('aria-pressed', String(filter[c.dataset.kind as ChipKind].includes(c.value)));
}

let saving = 0;
function change(next: Partial<LibraryFilter>) {
  filter = { ...filter, ...next };
  show();
  // Results start at the top of the list, just below the search and the chips.
  const top = $('.topbar').offsetHeight;
  if (scrollY > top) scrollTo({ top, behavior: 'instant' });
  // Not on every letter: browsers limit how often the address may change.
  clearTimeout(saving);
  saving = window.setTimeout(() => history.replaceState(history.state, '', location.pathname + toSearchParams(filter)), 300);
}

input.addEventListener('input', () => change({ query: input.value }));
clearSearch.addEventListener('click', () => {
  input.value = '';
  change({ query: '' });
  input.focus();
});
form.addEventListener('submit', (e) => {
  e.preventDefault();
  input.blur(); // puts the phone's keyboard away
});
for (const chip of chips) {
  chip.addEventListener('click', () => {
    const kind = chip.dataset.kind as ChipKind;
    const on = filter[kind].includes(chip.value);
    change({ [kind]: on ? filter[kind].filter((c) => c !== chip.value) : [...filter[kind], chip.value] });
  });
}
document.querySelectorAll('[data-clear]').forEach((button) =>
  button.addEventListener('click', () => {
    input.value = '';
    change(NO_FILTER);
  }),
);

input.value = filter.query;
show();
// A chip chosen earlier may be out of sight at the end of its row.
for (const kind of CHIP_KINDS) {
  const first = chips.find((c) => c.dataset.kind === kind && filter[kind].includes(c.value));
  if (first) first.parentElement!.scrollLeft = first.offsetLeft - first.parentElement!.offsetLeft - 60;
}

// ---------- the exercise itself ----------

const sheet = $<HTMLDialogElement>('#exercise');
const tag = (text: string, className = '') => Object.assign(document.createElement('li'), { textContent: text, className });

list.addEventListener('click', (e) => {
  const id = (e.target as HTMLElement).closest<HTMLElement>('[data-exercise]')?.dataset.exercise;
  if (!id) return;
  const { name, media, levels, muscleNames, equipmentNames } = byId.get(id)!;
  sheet.setAttribute('aria-label', name);
  sheet.querySelector('h2')!.textContent = name;
  sheet.querySelector('.ex-dialog__tags')!.replaceChildren(
    ...levelNames(levels).map((l) => tag(l, 'level')),
    ...muscleNames.map((m) => tag(m)),
    ...equipmentNames.map((q) => tag(q, 'eq')),
  );
  // A new place each time: there he starts at once instead of first walking over from the last exercise.
  const stage = createStage();
  sheet.querySelector('.ex-dialog__media')!.replaceChildren(stage);
  setStage(stage, media, name, 'perform');
  openDialog(sheet);
});
closableSheets();
