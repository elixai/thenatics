export interface Settings {
  /** Include warm-up blocks. */
  warmup: boolean;
  /** Timed exercises end on their own; rep exercises always wait for Complete Exercise. */
  autoAdvance: boolean;
  sound: boolean;
}

const KEY = 'thenatics:settings';
const defaults: Settings = { warmup: true, autoAdvance: true, sound: true };

export function loadSettings(): Settings {
  try {
    return { ...defaults, ...JSON.parse(localStorage.getItem(KEY) ?? '{}') };
  } catch {
    return { ...defaults };
  }
}

export function saveSettings(patch: Partial<Settings>): Settings {
  const next = { ...loadSettings(), ...patch };
  try {
    localStorage.setItem(KEY, JSON.stringify(next));
  } catch {
    /* private mode or storage full: settings just won't persist */
  }
  return next;
}
