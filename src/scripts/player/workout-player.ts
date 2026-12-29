import { buildTimeline, nextWorkIndex } from '../../lib/timeline';
import {
  countMarks,
  elapsedMs,
  initialState,
  reduce,
  remainingMs,
  stepElapsedMs,
  type PlayerEvent,
  type PlayerState,
} from '../../lib/player-machine';
import { clock, formatRest, formatWork, sideLabel } from '../../lib/format';
import { loadSettings, saveSettings } from '../../lib/settings';
import { addCompletion } from '../../lib/progress-store';
import type { Block, ExerciseInfo, MediaInfo, MoveInfo, Step, Timeline } from '../../lib/types';
import { Sound } from './sound';
import { ScreenWake } from './screen-wake';
import { onSwipe } from '../swipe';
import { openDialog } from '../dialog';
import { createClip } from '../clip';
import { createStage, pauseAthlete, prepareMove, setStage } from '../athlete/stage';
import { travelSeconds } from '../athlete/poses';

interface PlayerData {
  workoutId: string;
  programId: string;
  title: string;
  overviewUrl: string;
  progressUrl: string;
  blocks: Block[];
  exercises: Record<string, ExerciseInfo & { sided: boolean }>;
}

interface SavedSession {
  version: string;
  state: PlayerState;
  savedAt: number;
}

type WorkStep = Extract<Step, { kind: 'work' }>;

/** Seconds before a rest ends at which the athlete is in position. */
const READY_EARLY = 1.2;

const SESSION_TTL_MS = 12 * 60 * 60 * 1000;
const reducedMotion = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

const hasMove = (media: MediaInfo | null | undefined): media is MediaInfo & { move: MoveInfo } => !!media?.move;

class WorkoutPlayer extends HTMLElement {
  private data!: PlayerData;
  private timeline!: Timeline;
  private state: PlayerState = initialState();
  private settings = loadSettings();
  private sound = new Sound();
  private wake = new ScreenWake();
  private el: Record<string, HTMLElement> = {};
  private raf = 0;
  private lastTickSecond = -1;
  private written = false;
  private endedEarly = false;
  private sessionKey = '';
  private lastPersist = 0;
  private discarded = false;
  private text = new WeakMap<HTMLElement, string>();
  /** The 3D athlete's place, moved between the exercise and rest screens. */
  private stage: HTMLElement | null = null;
  private gettingReady = false;

  connectedCallback() {
    this.data = JSON.parse(this.querySelector('script[type="application/json"]')!.textContent!);
    this.timeline = buildTimeline({ title: this.data.title, blocks: this.data.blocks }, { warmup: this.settings.warmup });
    this.sessionKey = `thenatics:session:${this.data.workoutId}`;
    this.querySelectorAll<HTMLElement>('[data-el]').forEach((node) => (this.el[node.dataset.el!] = node));
    this.sound.enabled = this.settings.sound;
    this.classList.toggle('is-muted', !this.settings.sound);

    this.buildSegbar();
    this.addEventListener('click', this.onClick);
    this.el.queue.addEventListener('click', (e) => {
      if (e.target === this.el.queue) (this.el.queue as HTMLDialogElement).close();
    });

    // Swipe up on the Next Exercise sheet for the full list; swipe down on the list to close it.
    onSwipe(this.el.sheet, { direction: 'up', follow: this.el.sheet, onSwipe: () => this.openQueue() });
    onSwipe(this.el.queueTop, {
      direction: 'down',
      follow: this.el.queue,
      maxFollow: 160,
      onSwipe: () => (this.el.queue as HTMLDialogElement).close(),
    });

    // Keep the main area clear of the sheet, whatever its height.
    new ResizeObserver(([entry]) => {
      const h = entry.borderBoxSize?.[0]?.blockSize ?? this.el.sheet.offsetHeight;
      if (h > 0) this.style.setProperty('--sheet-h', `${Math.round(h)}px`);
    }).observe(this.el.sheet);
    document.addEventListener('visibilitychange', this.onVisibility);
    window.addEventListener('pagehide', () => this.persist());
    this.showStart(this.restore());
  }

  disconnectedCallback() {
    cancelAnimationFrame(this.raf);
    document.removeEventListener('visibilitychange', this.onVisibility);
    void this.wake.release();
  }

  private get steps() {
    return this.timeline.steps;
  }

  private get ctx() {
    return { steps: this.steps, autoAdvance: this.settings.autoAdvance };
  }

  // ---------- state ----------

  private dispatch(event: PlayerEvent) {
    const prev = this.state;
    const next = reduce(prev, event, this.ctx);
    if (next === prev) return;
    this.state = next;

    const entered = prev.index !== next.index || prev.status === 'idle';
    if (next.status === 'complete') this.finish();
    else if (entered) this.onEnterStep();
    if (next.timeUp && !prev.timeUp) this.sound.beep('end');

    this.persist();
    this.render();
  }

  private loop = () => {
    const now = Date.now();
    this.dispatch({ type: 'TICK', now });
    this.renderFrame(now);
    if (now - this.lastPersist > 5000) this.persist(); // so a reload resumes within a few seconds
    if (this.state.status !== 'complete') this.raf = requestAnimationFrame(this.loop);
  };

  private begin(resume: boolean) {
    this.sound.unlock();
    void this.wake.request();
    const now = Date.now();
    this.dispatch(resume ? { type: 'RESUME', now } : { type: 'START', now });
    if (resume) this.onEnterStep(); // re-show the current exercise's clip
    cancelAnimationFrame(this.raf);
    this.raf = requestAnimationFrame(this.loop);
  }

  private onVisibility = () => {
    if (document.visibilityState === 'hidden') this.persist();
    if (document.visibilityState === 'visible') {
      this.dispatch({ type: 'TICK', now: Date.now() });
      void this.wake.reacquire();
    }
  };

  // ---------- persistence ----------

  private persist() {
    this.lastPersist = Date.now();
    if (this.discarded) return;
    try {
      if (this.state.status === 'running' || this.state.status === 'paused') {
        const saved: SavedSession = { version: this.timeline.version, state: this.state, savedAt: Date.now() };
        localStorage.setItem(this.sessionKey, JSON.stringify(saved));
      } else {
        localStorage.removeItem(this.sessionKey);
      }
    } catch {
      /* storage unavailable */
    }
  }

  /** Restore an unfinished session as paused. Returns true when there is one. */
  private restore(): boolean {
    try {
      const saved = JSON.parse(localStorage.getItem(this.sessionKey) ?? 'null') as SavedSession | null;
      if (!saved || saved.version !== this.timeline.version) return false;
      if (Date.now() - saved.savedAt > SESSION_TTL_MS) return false;
      const s = saved.state;
      if (s.status === 'running') {
        this.state = {
          ...s,
          status: 'paused',
          pausedAt: saved.savedAt,
          remainingMs: s.endsAt != null ? Math.max(0, s.endsAt - saved.savedAt) : null,
          endsAt: null,
        };
      } else if (s.status === 'paused') {
        this.state = s;
      } else return false;
      return true;
    } catch {
      return false;
    }
  }

  private clearSession() {
    try {
      localStorage.removeItem(this.sessionKey);
    } catch {
      /* ignore */
    }
  }

  // ---------- step effects ----------

  private onEnterStep() {
    const step = this.steps[this.state.index];
    if (!step) return;
    this.lastTickSecond = -1;
    navigator.vibrate?.(step.kind === 'work' ? 120 : 60);

    if (step.kind === 'work') {
      const ex = this.data.exercises[step.exercise];
      this.showMedia(this.el.media, step.exercise, this.mirrorFor(step), 'full');
      this.sound.beep('go');
      const side = step.side ? `, ${sideLabel(step.side).toLowerCase()}` : '';
      const cue = `${ex.name}${side}. ${formatWork(step.work, false)}.`;
      this.sound.say(cue);
      this.announce(cue);
      this.preloadNext();
    } else {
      const next = this.nextWork();
      const nextName = next ? this.data.exercises[next.exercise].name : '';
      const cue =
        step.kind === 'switch'
          ? 'Switch sides.'
          : step.kind === 'ready'
            ? `Get ready. First up, ${nextName}.`
            : next
              ? `Rest. Next, ${nextName}.`
              : 'Rest.';
      if (step.kind !== 'ready') this.sound.beep('rest');
      this.rest(step, next);
      this.sound.say(cue);
      this.announce(cue);
      this.preloadNext();
    }
  }

  private finish() {
    cancelAnimationFrame(this.raf);
    void this.wake.release();
    this.clearSession();
    this.sound.beep('end');
    this.sound.say(this.endedEarly ? 'Workout ended.' : 'Workout complete. Great job.');
    if (this.written) return;
    this.written = true;
    const { done, skipped } = countMarks(this.state);
    if (done === 0) return; // nothing worth recording
    addCompletion({
      programId: this.data.programId,
      workoutId: this.data.workoutId,
      timelineVersion: this.timeline.version,
      warmup: this.settings.warmup,
      startedAt: this.state.startedAt ?? Date.now(),
      completedAt: this.state.completedAt ?? Date.now(),
      elapsedMs: elapsedMs(this.state, Date.now()),
      segmentsDone: done,
      segmentsSkipped: skipped,
      segmentsTotal: this.timeline.segments,
      endedEarly: this.endedEarly,
    })
      .then((record) => {
        // Show "Workout complete" for a moment, then My Progress with this workout on it.
        const next = `${this.data.progressUrl}?new=${encodeURIComponent(record.id)}`;
        (this.el.doneLink as HTMLAnchorElement).href = next;
        setTimeout(() => location.replace(next), 1600);
      })
      .catch(() => {}); // history unavailable (some private modes): stay on the done screen
  }

  private nextWork(): WorkStep | null {
    const i = nextWorkIndex(this.steps, this.state.index);
    return i === -1 ? null : (this.steps[i] as WorkStep);
  }

  private mirrorFor(step: WorkStep) {
    return step.side === 'right' && this.data.exercises[step.exercise]?.sided;
  }

  /** A new element each time, so a clip always starts on its first frame. */
  private showMedia(container: HTMLElement, slug: string, mirror: boolean | undefined, variant: 'full' | 'thumb') {
    const ex = this.data.exercises[slug];
    const media = ex.media;
    let node: HTMLElement;
    if (variant === 'full' && hasMove(media)) {
      this.stage ??= createStage();
      if (this.stage.parentElement !== container) container.replaceChildren(this.stage);
      setStage(this.stage, media, ex.name, 'perform', mirror);
      return;
    }
    if (!media) {
      node = document.createElement('div');
      node.className = 'ph';
      node.setAttribute('role', 'img');
      node.setAttribute('aria-label', `${ex.name}: clip coming soon`);
      const label = document.createElement('span');
      label.textContent = variant === 'thumb' ? ex.name.split(/\s+/).slice(0, 2).map((w) => w[0]).join('') : ex.name;
      node.append(label);
    } else if (variant === 'full' && media.video) {
      // Plays while on screen; with reduced motion or when the phone blocks autoplay it shows a play button.
      node = createClip({ ...media, video: media.video }, `${ex.name} demonstration`);
    } else {
      const img = document.createElement('img');
      img.className = 'media-img';
      img.src = (variant === 'thumb' ? (media.poster ?? media.image) : (media.image ?? media.poster)) ?? '';
      img.alt = variant === 'thumb' ? '' : `${ex.name} demonstration`;
      img.decoding = 'async';
      node = img;
    }
    // Mirror the picture only, so a clip's play button isn't flipped.
    if (mirror) (node.querySelector('video') ?? node).style.transform = 'scaleX(-1)';
    container.replaceChildren(node);
  }

  /**
   * Between exercises the athlete stands and catches his breath, then gets into position in time for
   * the next one. When there's no time to stand up and get back down, he goes straight there.
   */
  private rest(step: Exclude<Step, WorkStep>, next: WorkStep | null) {
    const media = next && this.data.exercises[next.exercise].media;
    this.el.restStage.hidden = !hasMove(media);
    if (!next || !hasMove(media)) return;
    this.stage ??= createStage();
    if (this.stage.parentElement !== this.el.restStage) this.el.restStage.replaceChildren(this.stage);
    const travel = travelSeconds('stand', media.move.from);
    this.gettingReady = step.durationMs / 1000 < 2 * travel + READY_EARLY + 1.5;
    setStage(this.stage, media, this.data.exercises[next.exercise].name, this.gettingReady ? 'ready' : 'rest', this.mirrorFor(next));
  }

  /** Called every frame of a rest: sends him off once it's time. */
  private getReady(leftMs: number) {
    const next = this.nextWork();
    const media = next && this.data.exercises[next.exercise].media;
    if (this.gettingReady || !this.stage || !next || !hasMove(media)) return;
    if (leftMs / 1000 > travelSeconds('stand', media.move.from) + READY_EARLY) return;
    this.gettingReady = true;
    setStage(this.stage, media, this.data.exercises[next.exercise].name, 'ready', this.mirrorFor(next));
  }

  /** Fetch the next exercise's movement or clip early, so it starts at once (the service worker also saves it). */
  private preloadNext() {
    const next = this.nextWork();
    const media = next && this.data.exercises[next.exercise].media;
    if (hasMove(media)) return prepareMove(media.move);
    const file = media && (media.video ?? media.image);
    if (file) fetch(file).catch(() => {});
  }

  private announce(text: string) {
    this.el.live.textContent = text;
  }

  // ---------- rendering ----------

  private setText(node: HTMLElement, value: string) {
    if (this.text.get(node) === value) return;
    this.text.set(node, value);
    node.textContent = value;
  }

  private screen(name: 'start' | 'work' | 'rest' | 'done') {
    this.querySelectorAll<HTMLElement>('[data-screen]').forEach((s) => (s.hidden = s.dataset.screen !== name));
    this.el.sheet.hidden = name === 'start' || name === 'done';
    this.dataset.screen = name;
  }

  private showStart(restored: boolean) {
    this.screen('start');
    const parts = [`${this.timeline.segments} exercises`];
    if (this.data.blocks.some((b) => b.kind === 'warmup')) parts.push(this.settings.warmup ? 'warm-up on' : 'warm-up off');
    this.el.startInfo.textContent = parts.join(' · ');
    this.el.startNew.hidden = restored;
    this.el.startResume.hidden = !restored;
    if (restored) {
      const step = this.steps[this.state.index];
      const target = step?.kind === 'work' ? step : this.nextWork();
      const name = target ? this.data.exercises[target.exercise].name : 'the last exercise';
      const where = step?.kind === 'work' ? name : `rest, then ${name}`;
      this.el.startInfo.textContent = `Pick up where you left off: ${where}.`;
      this.renderSegbar();
      this.setText(this.el.elapsed, clock(elapsedMs(this.state, Date.now())));
    }
  }

  private render() {
    const s = this.state;
    this.classList.toggle('is-paused', s.status === 'paused');
    pauseAthlete(s.status === 'paused');
    this.el.pauseBtn.setAttribute('aria-label', s.status === 'paused' ? 'Resume' : 'Pause');

    if (s.status === 'complete') {
      this.screen('done');
      const { done, skipped } = countMarks(s);
      this.el.doneTitle.textContent = this.endedEarly ? 'Workout ended' : 'Workout complete';
      this.el.doneTime.textContent = clock(elapsedMs(s, Date.now()));
      this.el.doneSlots.textContent =
        `${done} of ${this.timeline.segments} exercises done` + (skipped ? ` · ${skipped} skipped` : '');
      this.renderSegbar();
      return;
    }
    if (s.status === 'idle') return;

    const step = this.steps[s.index];
    if (!step) return;
    if (step.kind === 'work') {
      this.screen('work');
      const ex = this.data.exercises[step.exercise];
      this.setText(this.el.name, ex.name);
      const sub = [step.side ? sideLabel(step.side) : '', `${step.blockTitle} · Set ${step.set} of ${step.sets}`].filter(Boolean);
      this.setText(this.el.sub, sub.join(' · '));
      this.el.actionsWork.hidden = false;
      this.el.actionsRest.hidden = true;
    } else {
      this.screen('rest');
      this.setText(this.el.restLabel, step.kind === 'switch' ? 'Switch sides' : step.kind === 'ready' ? 'Get ready' : 'Rest');
      this.setText(this.el.skipLabel, step.kind === 'rest' ? 'Skip Rest' : step.kind === 'ready' ? 'Start Now' : 'Skip');
      this.el.actionsWork.hidden = true;
      this.el.actionsRest.hidden = false;
    }
    this.renderNext();
    this.renderSegbar();
    this.renderFrame(Date.now());
  }

  /** Per-frame: clocks, countdowns, bars, rest fill and 3-2-1 beeps. */
  private renderFrame(now: number) {
    const s = this.state;
    if (s.status !== 'running' && s.status !== 'paused') return;
    this.setText(this.el.elapsed, clock(elapsedMs(s, now)));

    const step = this.steps[s.index];
    if (!step) return;
    const left = remainingMs(s, now);

    if (step.kind === 'work') {
      const w = step.work;
      let big = '';
      let unit = '';
      let progress: number | null = null;
      if (w.type === 'time') {
        const secs = s.timeUp ? 0 : Math.ceil((left ?? 0) / 1000);
        big = String(secs);
        unit = s.timeUp ? "Time's up" : 'Seconds Left';
        progress = step.durationMs ? 1 - (left ?? 0) / step.durationMs : null;
        this.tick(secs, s.status === 'running' && !s.timeUp);
      } else if (w.type === 'reps') {
        big = String(w.reps);
        unit = w.perSide ? 'Reps each' : 'Reps';
      } else if (w.type === 'maxReps') {
        big = 'Max';
        unit = w.perSide ? 'Reps each' : 'Reps';
      } else {
        big = String(Math.floor(stepElapsedMs(s, now) / 1000));
        unit = 'Seconds held';
      }
      this.setText(this.el.big, big);
      this.setText(this.el.unit, unit);
      this.el.barWrap.classList.toggle('is-off', progress == null);
      if (progress != null) this.el.bar.style.transform = `scaleX(${Math.min(1, Math.max(0, progress))})`;
    } else {
      const secs = Math.ceil((left ?? 0) / 1000);
      this.setText(this.el.restNum, String(secs));
      const spent = stepElapsedMs(s, now);
      const total = spent + (left ?? 0);
      const fill = total > 0 ? spent / total : 1;
      const hidden = reducedMotion() ? 100 : (1 - Math.min(1, fill)) * 100;
      this.el.fill.style.clipPath = `inset(0 0 ${hidden.toFixed(2)}% 0)`;
      this.tick(secs, s.status === 'running');
      this.getReady(left ?? 0);
    }
  }

  private tick(secondsLeft: number, active: boolean) {
    if (!active || secondsLeft === this.lastTickSecond) return;
    this.lastTickSecond = secondsLeft;
    if (secondsLeft >= 1 && secondsLeft <= 3) this.sound.beep('tick');
  }

  private renderNext() {
    const next = this.nextWork();
    if (!next) {
      this.setText(this.el.nextName, 'Finish');
      this.setText(this.el.nextMeta, 'This is the last exercise');
      this.el.nextThumb.replaceChildren();
      this.el.nextThumb.dataset.slug = '';
      return;
    }
    const ex = this.data.exercises[next.exercise];
    this.setText(this.el.nextName, ex.name);
    const meta = [formatWork(next.work, false), formatRest(next.rest)];
    if (next.side) meta.unshift(sideLabel(next.side));
    this.setText(this.el.nextMeta, meta.join(' • '));
    const key = `${next.exercise}:${this.mirrorFor(next) ? 'm' : ''}`;
    if (this.el.nextThumb.dataset.slug !== key) {
      this.el.nextThumb.dataset.slug = key;
      this.showMedia(this.el.nextThumb, next.exercise, this.mirrorFor(next), 'thumb');
    }
  }

  private buildSegbar() {
    const frag = document.createDocumentFragment();
    for (let i = 0; i < this.timeline.segments; i++) frag.append(document.createElement('span'));
    this.el.segbar.replaceChildren(frag);
  }

  private renderSegbar() {
    const step = this.steps[this.state.index];
    const current =
      step?.kind === 'work' ? step.segment : step?.kind === 'switch' ? step.segment : (this.nextWork()?.segment ?? -1);
    Array.from(this.el.segbar.children).forEach((node, i) => {
      const mark = this.state.segments[i];
      node.className = mark === 'done' ? 'done' : mark === 'skipped' ? 'skipped' : i === current && this.state.status !== 'complete' ? 'current' : '';
    });
  }

  /** Every exercise not yet done: the current one first, then the rest in order. */
  private openQueue() {
    if (this.state.status !== 'running' && this.state.status !== 'paused') return;
    const dialog = this.el.queue as HTMLDialogElement;
    if (dialog.open) return;
    const list = this.el.queueList;
    list.replaceChildren();
    const current = this.steps[this.state.index];
    let remaining = 0;

    this.steps.forEach((step, i) => {
      if (step.kind !== 'work' || step.side === 'right') return;
      const isCurrent = current?.kind === 'work' ? step.segment === current.segment : false;
      if (i < this.state.index && !isCurrent) return;
      if (this.state.segments[step.segment] === 'done') return;
      remaining++;

      const li = document.createElement('li');
      const row = document.createElement(isCurrent ? 'div' : 'button');
      row.className = 'p-queue__row' + (isCurrent ? ' is-current' : '');
      if (!isCurrent) {
        (row as HTMLButtonElement).type = 'button';
        row.dataset.act = 'jump';
        row.dataset.index = String(i);
      }
      const text = document.createElement('span');
      const name = document.createElement('strong');
      name.textContent = this.data.exercises[step.exercise].name;
      const meta = document.createElement('span');
      meta.textContent = `${formatWork(step.work, false)} · ${step.blockTitle}, set ${step.set} of ${step.sets}`;
      text.append(name, meta);
      row.append(text);
      if (isCurrent) {
        const badge = document.createElement('span');
        badge.className = 'p-queue__now';
        badge.textContent = 'Now';
        row.append(badge);
      }
      li.append(row);
      list.append(li);
    });

    this.el.queueTitle.textContent = `Remaining exercises (${remaining})`;
    openDialog(dialog);
  }

  // ---------- input ----------

  private onClick = (e: Event) => {
    const btn = (e.target as HTMLElement).closest<HTMLElement>('[data-act]');
    if (!btn) return;
    const now = Date.now();
    switch (btn.dataset.act) {
      case 'start':
        this.begin(false);
        break;
      case 'resume':
        this.begin(true);
        break;
      case 'restart':
        this.clearSession();
        this.state = initialState();
        this.begin(false);
        break;
      case 'complete':
        this.dispatch({ type: 'COMPLETE', now });
        break;
      case 'skip':
        this.dispatch({ type: 'SKIP_REST', now });
        break;
      case 'minus':
        this.dispatch({ type: 'ADD_TIME', now, deltaMs: -10_000 });
        break;
      case 'plus':
        this.dispatch({ type: 'ADD_TIME', now, deltaMs: 10_000 });
        break;
      case 'pause':
        if (this.state.status === 'paused') {
          this.sound.unlock();
          void this.wake.request();
        }
        this.dispatch({ type: this.state.status === 'paused' ? 'RESUME' : 'PAUSE', now });
        break;
      case 'sound': {
        this.settings = saveSettings({ sound: !this.settings.sound });
        this.sound.enabled = this.settings.sound;
        if (!this.settings.sound) this.sound.stopSpeech();
        else this.sound.unlock();
        this.classList.toggle('is-muted', !this.settings.sound);
        this.el.soundBtn.setAttribute('aria-pressed', String(this.settings.sound));
        break;
      }
      case 'queue':
        this.openQueue();
        break;
      case 'closeQueue':
        (this.el.queue as HTMLDialogElement).close();
        break;
      case 'jump':
        (this.el.queue as HTMLDialogElement).close();
        this.dispatch({ type: 'JUMP', now, index: Number(btn.dataset.index) });
        break;
      case 'exit':
        if (this.state.status === 'idle' || this.state.status === 'complete') location.href = this.data.overviewUrl;
        else openDialog(this.el.confirm as HTMLDialogElement);
        break;
      case 'keep':
        (this.el.confirm as HTMLDialogElement).close();
        break;
      case 'end':
        (this.el.confirm as HTMLDialogElement).close();
        this.endedEarly = true;
        this.dispatch({ type: 'FINISH', now });
        break;
      case 'discard':
        this.written = true; // don't record
        this.discarded = true;
        this.clearSession();
        location.href = this.data.overviewUrl;
        break;
    }
  };
}

customElements.define('workout-player', WorkoutPlayer);
