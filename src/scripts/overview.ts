import { loadSettings, saveSettings, type Settings } from '../lib/settings';
import { finishedWorkoutIds } from '../lib/progress-store';
import { toast } from './toast';
import { onSwipe } from './swipe';
import { openDialog } from './dialog';
import { saveForOffline } from './offline';

// Toggles: Warm-up and Auto-Toggle Exercise, saved on the phone.
const settings = loadSettings();
document.querySelectorAll<HTMLInputElement>('input[data-setting]').forEach((input) => {
  const key = input.dataset.setting as keyof Settings;
  input.checked = Boolean(settings[key]);
  input.addEventListener('change', () => saveSettings({ [key]: input.checked }));
});

// "18/38 Workouts Done" from local history.
const progress = document.querySelector<HTMLElement>('[data-progress]');
if (progress) {
  const { program, total } = progress.dataset;
  finishedWorkoutIds(program!).then((ids) => {
    progress.textContent = `${ids.size}/${total} Workouts Done`;
  });
}

// Share button: native share sheet, or copy the link.
document.querySelector('[data-share]')?.addEventListener('click', async () => {
  const data = { title: document.title, url: location.href };
  try {
    if (navigator.share) await navigator.share(data);
    else {
      await navigator.clipboard.writeText(location.href);
      toast('Link copied');
    }
  } catch {
    /* share sheet dismissed */
  }
});

// Exercise sheets: open from the list, close by handle, backdrop tap or Escape.
document.querySelectorAll<HTMLButtonElement>('[data-open]').forEach((btn) => {
  btn.addEventListener('click', () => {
    const dialog = document.getElementById(btn.dataset.open!) as HTMLDialogElement | null;
    if (dialog) openDialog(dialog);
  });
});
document.querySelectorAll<HTMLDialogElement>('dialog.sheet-dialog').forEach((dialog) => {
  dialog.addEventListener('click', (e) => {
    const target = e.target as HTMLElement;
    if (target === dialog || target.closest('[data-close]')) dialog.close();
  });
  onSwipe(dialog, { direction: 'down', follow: dialog, maxFollow: 200, onSwipe: () => dialog.close() });
});

// Save the player and this workout's clips so it still runs with no signal.
const offline = document.querySelector<HTMLElement>('[data-offline]')?.dataset.offline;
if (offline) {
  const start = () => saveForOffline(JSON.parse(offline) as string[]);
  if ('requestIdleCallback' in window) requestIdleCallback(() => void start(), { timeout: 3000 });
  else setTimeout(() => void start(), 1500);
}
