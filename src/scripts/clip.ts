/**
 * Exercise clips are short, muted MP4s that loop. A clip plays while it's on screen and pauses when it
 * isn't (a closed sheet, a page scrolled past it), so only the clips in view use the phone's battery.
 * When the phone won't start a video by itself (an iPhone in Low Power Mode) or asks for reduced
 * motion, the clip shows its first frame with a play button instead.
 *
 * Markup (ExerciseMedia.astro and createClip below):
 *   <div class="clip" data-clip><video class="media-img" muted loop playsinline …></video>
 *   <button class="clip-play" hidden>…</button></div>
 */
import type { MediaInfo } from '../lib/types';

const reducedMotion = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const PLAY_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>';

const observer =
  'IntersectionObserver' in window
    ? new IntersectionObserver(
        (entries) => {
          for (const entry of entries) {
            const wrap = entry.target as HTMLElement;
            if (entry.isIntersecting) start(wrap);
            else wrap.querySelector('video')?.pause();
          }
        },
        { threshold: 0.25 },
      )
    : null;

/** Plays the clip, or shows its play button when that isn't allowed or wanted. */
function start(wrap: HTMLElement) {
  const video = wrap.querySelector('video');
  const button = wrap.querySelector<HTMLButtonElement>('.clip-play');
  if (!video || !button) return;
  if (reducedMotion() && !wrap.dataset.chosen) {
    button.hidden = false;
    return;
  }
  video.play().then(
    () => (button.hidden = true),
    () => (button.hidden = false), // autoplay refused: the first tap plays it
  );
}

/** Sets up one clip: its play button, and playing while it's on screen. */
export function watchClip(wrap: HTMLElement) {
  if (wrap.dataset.clipReady) return;
  wrap.dataset.clipReady = '1';
  const video = wrap.querySelector('video');
  if (!video) return;
  // Some browsers only allow a video to start by itself when this property is set, not just the attribute.
  video.muted = true;
  const choose = () => {
    wrap.dataset.chosen = '1';
    start(wrap);
  };
  wrap.querySelector('.clip-play')?.addEventListener('click', choose);
  video.addEventListener('click', () => video.paused && choose());
  if (observer) observer.observe(wrap);
  else start(wrap);
}

/** A clip element for media added by a script (the workout player). */
export function createClip(media: MediaInfo & { video: string }, label: string): HTMLElement {
  const wrap = document.createElement('div');
  wrap.className = 'clip';
  wrap.dataset.clip = '';
  const video = document.createElement('video');
  video.className = 'media-img';
  video.muted = true;
  video.loop = true;
  video.playsInline = true;
  video.preload = 'auto';
  video.setAttribute('disablepictureinpicture', '');
  video.setAttribute('disableremoteplayback', '');
  video.setAttribute('aria-label', label);
  if (media.poster) video.poster = media.poster;
  video.src = media.video;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'clip-play';
  button.hidden = true;
  button.setAttribute('aria-label', `Play: ${label}`);
  button.innerHTML = PLAY_ICON;
  wrap.append(video, button);
  watchClip(wrap);
  return wrap;
}

document.querySelectorAll<HTMLElement>('[data-clip]').forEach(watchClip);
