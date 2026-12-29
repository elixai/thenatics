/**
 * Places on a page where the 3D athlete appears. There is only one of him, so he goes to the stage
 * being looked at: an open sheet first, then whatever is on screen. The others show a still of him,
 * which is also what a phone sees while he loads, when it can't show 3D, or with reduced motion
 * (then with a play button).
 *
 * Markup (ExerciseMedia.astro and createStage below):
 *   <div class="athlete" data-athlete='{…MoveInfo}'><img class="athlete__still" …>
 *   <button class="clip-play" hidden>…</button></div>
 *
 * This file is small. The 3D code and his model load when a stage is first on screen.
 */
import type { AthleteFiles, MediaInfo, MoveInfo } from '../../lib/types';
import type { Athlete, Mode } from './viewer';

export interface Act {
  move: MoveInfo;
  mode: Mode;
  mirror: boolean;
}

const PLAY_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>';
const acts = new WeakMap<HTMLElement, Act>();
const visible = new Set<HTMLElement>();
let loading: Promise<Athlete> | null = null;
let athlete: Athlete | null = null;
let paused = false;

/** Reduced motion or the phone's data saver: nothing plays until it's asked to. */
const still = () =>
  matchMedia('(prefers-reduced-motion: reduce)').matches ||
  !!(navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData;

const observer =
  'IntersectionObserver' in window
    ? new IntersectionObserver(
        (entries) => {
          for (const { target, isIntersecting } of entries) {
            if (isIntersecting) visible.add(target as HTMLElement);
            else visible.delete(target as HTMLElement);
          }
          void update();
        },
        { threshold: 0.25 },
      )
    : null;

function load(): Promise<Athlete> {
  return (loading ??= import('./viewer')
    .then(({ Athlete }) => Athlete.create(JSON.parse(document.getElementById('athlete-files')!.textContent!) as AthleteFiles))
    .then((a) => {
      a.paused = paused;
      return (athlete = a);
    })
    .catch((error) => {
      loading = null; // no connection yet, perhaps: the next stage tries again
      throw error;
    }));
}

/** The stage he belongs on now. */
function pick(): HTMLElement | null {
  let best: HTMLElement | null = null;
  for (const el of visible) {
    const play = el.querySelector<HTMLButtonElement>('.clip-play');
    const allowed = !still() || el.dataset.chosen === '1';
    if (play) play.hidden = allowed;
    if (!allowed) continue;
    if (!best || el.closest('dialog[open]') || !best.closest('dialog[open]')) best = el;
  }
  return best;
}

async function update() {
  if (!pick()) return athlete?.stop();
  try {
    const him = athlete ?? (await load());
    const el = pick(); // may have changed while he loaded
    if (!el) return him.stop();
    him.attach(el);
    him.start();
    await him.show(acts.get(el)!);
  } catch (error) {
    console.warn('The 3D athlete could not be shown; the still stays.', error);
  }
}

function watch(el: HTMLElement) {
  if (el.dataset.ready) return;
  el.dataset.ready = '1';
  if (!acts.has(el)) acts.set(el, { move: JSON.parse(el.dataset.athlete!) as MoveInfo, mode: 'perform', mirror: false });
  el.querySelector('.clip-play')?.addEventListener('click', () => {
    el.dataset.chosen = '1';
    void update();
  });
  if (observer) observer.observe(el);
  else {
    visible.add(el);
    void update();
  }
}

/** A stage for the workout player, which keeps one and changes what he does on it. */
export function createStage(): HTMLElement {
  const el = document.createElement('div');
  el.className = 'athlete';
  const img = document.createElement('img');
  img.className = 'athlete__still';
  img.alt = '';
  const play = document.createElement('button');
  play.type = 'button';
  play.className = 'clip-play';
  play.hidden = true;
  play.innerHTML = PLAY_ICON;
  el.append(img, play);
  return el;
}

/** Change what he does on a stage. On the stage he's already on, he goes from one thing to the next by himself. */
export function setStage(el: HTMLElement, media: MediaInfo & { move: MoveInfo }, name: string, mode: Mode, mirror = false) {
  acts.set(el, { move: media.move, mode, mirror });
  el.setAttribute('role', 'group');
  el.setAttribute('aria-label', `${name} demonstration`);
  el.querySelector('.clip-play')!.setAttribute('aria-label', `Play: ${name} demonstration`);
  const img = el.querySelector<HTMLImageElement>('.athlete__still')!;
  if (media.poster && img.getAttribute('src') !== media.poster) img.src = media.poster;
  img.style.transform = mirror ? 'scaleX(-1)' : '';
  watch(el);
  if (visible.has(el)) void update();
}

/** Freeze him, or let him carry on. */
export function pauseAthlete(value: boolean) {
  paused = value;
  if (athlete) athlete.paused = value;
}

/** Fetch an exercise's movement before it's needed. */
export function prepareMove(move: MoveInfo) {
  if (athlete) athlete.prepare(move);
  else fetch(move.file).catch(() => {});
}

document.querySelectorAll<HTMLElement>('[data-athlete]').forEach(watch);
