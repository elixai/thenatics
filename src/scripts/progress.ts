// My Progress page: totals, Personal Heatmap, calendar with streaks, past workouts and Next Up,
// all drawn from the history stored on this phone.
import { deleteCompletion, listCompletions, restoreCompletion, type Completion } from '../lib/progress-store';
import { dayHeading, dayKey, dayNumber, keyFromNumber, monthGrid, muscleRecency, streaks, timeAgo, totalTime, type DayKey } from '../lib/history';
import { clock } from '../lib/format';
import { openDialog } from './dialog';
import { onSwipe } from './swipe';
import { toast } from './toast';

interface WorkoutInfo {
  t: string; // title
  p: string; // program id
  w: number; // week
  wl: string; // the program's name for that week ("Week 1", "Part Three")
  d: number; // day of the week in the program
  l: string; // level label
  u: string; // overview URL
  m: string[]; // muscles
  n: number; // exercise count
  r: number; // rest days scheduled after it
}
interface ProgramInfo {
  id: string;
  t: string;
  l: string;
  u: string;
  ids: string[];
}

const { info, progs } = JSON.parse(document.getElementById('mp-data')!.textContent!) as {
  info: Record<string, WorkoutInfo>;
  progs: ProgramInfo[];
};
const $ = <T extends Element = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const tpl = (id: string) => ($<HTMLTemplateElement>(`#${id}`).content.firstElementChild as Element).cloneNode(true) as Element;
const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? '' : 's'}`;
const fallback: WorkoutInfo = { t: 'Workout', p: '', w: 0, wl: '', d: 0, l: '', u: '', m: [], n: 0, r: 0 };
const about = (c: Completion) => info[c.workoutId] ?? fallback;
const percent = (c: Completion) => (c.segmentsTotal ? Math.round((c.segmentsDone / c.segmentsTotal) * 100) : 0);
const monthName = (y: number, m: number) => new Date(y, m, 1).toLocaleDateString('en-GB', { month: 'long', year: 'numeric' });
const shortDate = (t: number) => new Date(t).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });

let list: Completion[] = [];
let today: DayKey = dayKey(Date.now());
const now = new Date();
let view = { y: now.getFullYear(), m: now.getMonth() };
let selected: DayKey | null = today;
let highlight: string | null = new URLSearchParams(location.search).get('new');

async function load() {
  list = await listCompletions();
  today = dayKey(Date.now());
  renderAll();
}

function renderAll() {
  renderStats();
  renderHeat();
  renderCalendar();
  renderStreaks();
  renderFeed();
  renderNext();
}

// ---- totals
function renderStats() {
  $('[data-stat=workouts]').textContent = plural(list.length, 'Workout');
  $('[data-stat=time]').textContent = totalTime(list.reduce((n, c) => n + c.elapsedMs, 0));
  const latest = list.at(-1);
  const prog = latest && progs.find((p) => p.id === about(latest).p);
  const pill = $('[data-stat-program]');
  pill.hidden = !prog;
  if (prog) $('[data-stat=program]').textContent = `${finished(prog.id).size}/${prog.ids.length} ${prog.l}`;
}

const finished = (programId: string) =>
  new Set(list.filter((c) => !c.endedEarly && about(c).p === programId).map((c) => c.workoutId));

// ---- heatmap
function renderHeat() {
  const recency = muscleRecency(
    list.map((c) => ({ completedAt: c.completedAt, muscles: about(c).m })),
    today,
  );
  document.querySelectorAll<SVGElement>('.mp-heat__map [data-m]').forEach((shape) => {
    const r = recency.get(shape.dataset.m!);
    if (r) shape.dataset.recent = String(r);
    else delete shape.dataset.recent;
  });
  const names = (r: number) => [...recency].filter(([, v]) => v === r).map(([m]) => m.replace(/-/g, ' '));
  const parts = [
    ['in the last day', names(1)],
    ['2 to 3 days ago', names(2)],
    ['4 or more days ago', names(3)],
  ]
    .filter(([, n]) => n.length)
    .map(([when, n]) => `${when}: ${(n as string[]).join(', ')}`);
  $('.mp-heat__map svg').setAttribute('aria-label', parts.length ? `Muscles trained ${parts.join('; ')}` : 'No muscles trained yet');
}

// ---- calendar
function workoutsByDay() {
  const byDay = new Map<DayKey, Completion[]>();
  for (const c of list) {
    const k = dayKey(c.completedAt);
    byDay.set(k, [...(byDay.get(k) ?? []), c]);
  }
  return byDay;
}

function renderCalendar() {
  const byDay = workoutsByDay();
  const has = (n: number) => byDay.has(keyFromNumber(n));
  $('[data-month-label]').textContent = monthName(view.y, view.m);
  const grid = $('[data-grid]');
  grid.replaceChildren(
    ...monthGrid(view.y, view.m).map((key) => {
      if (!key) return document.createElement('span');
      const n = dayNumber(key);
      const count = byDay.get(key)?.length ?? 0;
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'mp-day';
      b.dataset.day = key;
      b.textContent = String(Number(key.slice(8)));
      b.classList.toggle('has', count > 0);
      b.classList.toggle('join-l', count > 0 && has(n - 1));
      b.classList.toggle('join-r', count > 0 && has(n + 1));
      b.classList.toggle('is-today', key === today);
      b.setAttribute('aria-pressed', String(key === selected));
      const [y, m, d] = key.split('-').map(Number);
      const label = new Date(y, m - 1, d).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' });
      b.setAttribute('aria-label', count ? `${label}, ${plural(count, 'workout')}` : label);
      return b;
    }),
  );
}

function renderStreaks() {
  const s = streaks(
    list.map((c) => ({ completedAt: c.completedAt, restAfter: about(c).r })),
    today,
  );
  $('[data-streak=current]').textContent = plural(s.current, 'Day');
  $('[data-streak=longest]').textContent = plural(s.longest, 'Day');
}

// ---- past workouts (the month shown in the calendar, newest first)
function renderFeed() {
  const feed = $('[data-feed]');
  const prefix = `${view.y}-${String(view.m + 1).padStart(2, '0')}`;
  const days = [...workoutsByDay()].filter(([k]) => k.startsWith(prefix)).sort((a, b) => (a[0] < b[0] ? 1 : -1));
  if (!days.length) {
    const p = document.createElement('p');
    p.className = 'mp-empty';
    p.textContent = list.length
      ? `No workouts in ${new Date(view.y, view.m, 1).toLocaleDateString('en-GB', { month: 'long' })}.`
      : 'No workouts yet. Finish one and it shows up here.';
    feed.replaceChildren(p);
    return;
  }
  feed.replaceChildren(
    ...days.map(([key, items]) => {
      const group = document.createElement('section');
      group.dataset.day = key;
      const h = document.createElement('h3');
      h.textContent = dayHeading(key, today);
      group.append(h, ...[...items].sort((a, b) => b.completedAt - a.completedAt).map(card));
      return group;
    }),
  );
}

function miniMap(muscles: string[]) {
  const svg = tpl('mini-map');
  const on = new Set(muscles);
  svg.querySelectorAll<SVGElement>('[data-m]').forEach((s) => s.classList.toggle('on', on.has(s.dataset.m!)));
  svg.setAttribute('aria-hidden', 'true');
  return svg;
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
}

function go() {
  const span = el('span', 'mp-go');
  span.append(tpl('icon-arrow'));
  return span;
}

function card(c: Completion) {
  const w = about(c);
  const pct = percent(c);
  const article = el('article', 'mp-card');
  article.dataset.id = c.id;
  if (c.id === highlight) article.classList.add('is-new');
  const inner = el('div', 'mp-card__inner');

  const head = el('header', 'mp-card__head');
  const who = el('div', 'mp-card__who');
  who.append(el('strong', '', w.t), el('span', '', w.wl ? `${w.wl} · Day ${w.d}` : ''));
  const time = el('time', '', timeAgo(c.completedAt, Date.now()));
  time.dateTime = new Date(c.completedAt).toISOString();
  const more = el('button', 'mp-card__more');
  more.type = 'button';
  more.setAttribute('aria-label', `Options for ${w.t}, ${shortDate(c.completedAt)}`);
  more.append(tpl('icon-more'));
  more.addEventListener('click', () => openMenu(c));
  head.append(who, time, more);

  const panel = el('a', 'mp-card__panel');
  panel.href = w.u || '#';
  panel.setAttribute('aria-label', `${w.t}: ${pct}% done in ${clock(c.elapsedMs)}. Open the workout.`);
  const ring = el('span', 'mp-ring');
  ring.innerHTML = `<svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="54" fill="#f3f3f3" stroke="#e2e2e2" stroke-width="8"/><circle cx="60" cy="60" r="54" fill="none" stroke="#1c1c1c" stroke-width="8" stroke-linecap="round" pathLength="100" stroke-dasharray="${pct} 100"/></svg>`;
  ring.append(el('b', '', `${pct}%`));
  const map = el('span', 'mp-card__map');
  map.append(miniMap(w.m));
  const title = el('span', 'mp-card__title');
  title.append(el('strong', '', c.endedEarly ? 'Ended Early' : 'Completed a Workout'), go());
  const stats = el('span', 'mp-card__stats');
  const stat = (b: string, rest: string) => {
    const s = el('span');
    s.append(el('b', '', b), document.createTextNode(rest ? ` ${rest}` : ''));
    return s;
  };
  stats.append(stat(`${pct}%`, 'Progress'), stat(clock(c.elapsedMs), 'Time'), stat(w.l, ''));
  panel.append(ring, map, title, stats);

  inner.append(head, panel);
  article.append(inner);
  return article;
}

// ---- Next Up: the next unfinished workout of each program you have started
function renderNext() {
  const box = $('[data-next]');
  const lastUsed = new Map<string, number>();
  for (const c of list) {
    const p = about(c).p;
    if (p) lastUsed.set(p, Math.max(lastUsed.get(p) ?? 0, c.completedAt));
  }
  const started = progs.filter((p) => lastUsed.has(p.id)).sort((a, b) => lastUsed.get(b.id)! - lastUsed.get(a.id)!);
  const shown = started.length ? started : progs.slice(0, 1);
  box.replaceChildren(
    ...shown.map((p) => {
      const done = finished(p.id);
      const next = p.ids.find((id) => !done.has(id));
      const wrap = el('article');
      wrap.append(
        el('p', 'mp-next__prog', started.length ? `${p.t} · ${done.size}/${p.ids.length} done` : `Start here · ${p.t}`),
      );
      const a = el('a', 'mp-next__card');
      if (next) {
        const w = info[next];
        a.href = w.u;
        const map = el('span', 'mp-next__map');
        map.append(miniMap(w.m));
        const text = el('span', 'mp-next__text');
        text.append(el('span', '', `${w.wl} · Day ${w.d}`), el('strong', '', w.t), el('span', '', plural(w.n, 'exercise')));
        a.append(map, text, go());
      } else {
        a.href = p.u;
        const text = el('span', 'mp-next__text');
        text.append(el('strong', '', 'Program complete'), el('span', '', `All ${p.ids.length} workouts done. View the program.`));
        a.append(text, go());
      }
      wrap.append(a);
      return wrap;
    }),
  );
}

// ---- ⋯ menu, delete and undo
const menu = $<HTMLDialogElement>('.mp-menu');
let menuFor: Completion | null = null;

function openMenu(c: Completion) {
  menuFor = c;
  const w = about(c);
  const when = new Date(c.completedAt);
  $('[data-menu-title]').textContent = w.t;
  $('[data-menu-meta]').textContent = [
    when.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' }),
    when.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }),
    clock(c.elapsedMs),
    `${percent(c)}%`,
  ].join(' · ');
  $<HTMLAnchorElement>('[data-menu-open]').href = w.u || '#';
  $('[data-confirm-title]').textContent = `Delete ${w.t}, ${shortDate(c.completedAt)}, ${clock(c.elapsedMs)}?`;
  showView('menu');
  openDialog(menu);
}

function showView(name: 'menu' | 'confirm') {
  menu.querySelectorAll<HTMLElement>('[data-view]').forEach((v) => (v.hidden = v.dataset.view !== name));
}

menu.addEventListener('click', (e) => {
  const t = e.target as HTMLElement;
  if (t === menu || t.closest('[data-close]')) menu.close();
});
onSwipe(menu.querySelector('.sheet-dialog__handle')!, { direction: 'down', onSwipe: () => menu.close() });
$('[data-menu-delete]').addEventListener('click', () => showView('confirm'));
$('[data-confirm-delete]').addEventListener('click', async () => {
  const c = menuFor;
  menu.close();
  if (!c) return;
  const cardEl = document.querySelector<HTMLElement>(`.mp-card[data-id="${c.id}"]`);
  const fold = new Promise((r) => {
    if (!cardEl || matchMedia('(prefers-reduced-motion: reduce)').matches) return r(null);
    cardEl.addEventListener('transitionend', r, { once: true });
    setTimeout(r, 400);
    cardEl.classList.add('is-going');
  });
  await Promise.all([deleteCompletion(c.id), fold]);
  await load();
  toast('Workout deleted', 6000, {
    label: 'Undo',
    run: async () => {
      await restoreCompletion(c.id);
      await load();
      toast('Workout restored');
    },
  });
});

// ---- calendar controls and tabs
document.querySelectorAll<HTMLButtonElement>('[data-month]').forEach((b) =>
  b.addEventListener('click', () => {
    const d = new Date(view.y, view.m + Number(b.dataset.month), 1);
    view = { y: d.getFullYear(), m: d.getMonth() };
    renderCalendar();
    renderFeed();
  }),
);
$('[data-today]').addEventListener('click', () => {
  view = { y: new Date().getFullYear(), m: new Date().getMonth() };
  selected = today;
  renderCalendar();
  renderFeed();
});
$('[data-grid]').addEventListener('click', (e) => {
  const b = (e.target as HTMLElement).closest<HTMLButtonElement>('.mp-day');
  if (!b) return;
  selected = b.dataset.day!;
  renderCalendar();
  document.querySelector(`.mp-feed section[data-day="${selected}"]`)?.scrollIntoView({ behavior: 'smooth', block: 'start' });
});

const tabs = [...document.querySelectorAll<HTMLButtonElement>('[role=tab]')];
function selectTab(tab: HTMLButtonElement) {
  for (const t of tabs) {
    const on = t === tab;
    t.setAttribute('aria-selected', String(on));
    t.tabIndex = on ? 0 : -1;
    document.getElementById(t.getAttribute('aria-controls')!)!.hidden = !on;
  }
}
tabs.forEach((t, i) => {
  t.addEventListener('click', () => selectTab(t));
  t.addEventListener('keydown', (e) => {
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    const next = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
    selectTab(next);
    next.focus();
  });
});

// Back goes where you came from on this site (after a workout: its overview), else home.
const back = document.querySelector<HTMLAnchorElement>('.topbar a[aria-label="Back"]');
back?.addEventListener('click', (e) => {
  try {
    if (document.referrer && new URL(document.referrer).origin === location.origin && history.length > 1) {
      e.preventDefault();
      history.back();
    }
  } catch {}
});

// Arriving from a workout: say so once, then drop ?new= so a reload doesn't repeat it.
load().then(() => {
  if (!highlight) return;
  const c = list.find((x) => x.id === highlight);
  if (c) toast(c.endedEarly ? `Workout saved · ${percent(c)}% done` : 'Workout complete');
  history.replaceState(null, '', location.pathname);
  setTimeout(() => {
    highlight = null;
  }, 0);
});
window.addEventListener('pageshow', (e) => {
  if (e.persisted) load();
});
