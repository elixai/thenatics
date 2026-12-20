/** Prefix a site path with the configured base (e.g. "/thenatics/" on GitHub Pages). */
export function url(path = ''): string {
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  return `${base}/${path.replace(/^\//, '')}`;
}

export const programPath = (programId: string) => url(`programs/${programId}/`);

export const workoutPath = (programId: string, week: number, slug: string) =>
  url(`programs/${programId}/week-${week}/${slug}/`);

export const playPath = (programId: string, week: number, slug: string) =>
  url(`programs/${programId}/week-${week}/${slug}/play/`);
