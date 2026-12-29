import type { Pose } from '../../lib/types';

/**
 * The positions exercises start from. Each is reached from another by one movement
 * (public/media/athlete/poses/<pose>.glb), which is played backward to come out again.
 */
export const POSES: Record<Pose, { after?: Pose; seconds: number }> = {
  stand: { seconds: 0 },
  plank: { after: 'stand', seconds: 1.75 },
  'forearm-plank': { after: 'plank', seconds: 1.3 },
  pike: { after: 'plank', seconds: 1 },
  'tuck-hold': { after: 'stand', seconds: 2.6 },
  lying: { after: 'stand', seconds: 2.6 },
  hang: { after: 'stand', seconds: 1.7 },
  support: { after: 'stand', seconds: 2.1 },
};

const trail = (pose: Pose): Pose[] => {
  const t = [pose];
  for (let p = POSES[pose].after; p; p = POSES[p].after) t.push(p);
  return t;
};

/** Every position passed on the way from one to another, both ends included. */
export function route(from: Pose, to: Pose): Pose[] {
  const up = trail(from);
  const down = trail(to);
  const meet = up.find((p) => down.includes(p))!;
  return [...up.slice(0, up.indexOf(meet) + 1), ...down.slice(0, down.indexOf(meet)).reverse()];
}

/** Seconds he needs to get from one position to another. */
export function travelSeconds(from: Pose, to: Pose): number {
  const r = route(from, to);
  let s = 0;
  for (let i = 1; i < r.length; i++) s += POSES[POSES[r[i]].after === r[i - 1] ? r[i] : r[i - 1]].seconds;
  return s;
}
