import type { Pose } from '../../lib/types';

/**
 * The positions exercises start from. Each is reached from another by one movement
 * (public/media/athlete/poses/<pose>.glb), which is played backward to come out again.
 */
export const POSES: Record<Pose, { after?: Pose; seconds: number }> = {
  stand: { seconds: 0 },
  plank: { after: 'stand', seconds: 1.75 },
  'forearm-plank': { after: 'plank', seconds: 1.3 },
  'hips-high': { after: 'forearm-plank', seconds: 0.5 }, // his hips above his shoulders
  pike: { after: 'plank', seconds: 1 },
  'tuck-hold': { after: 'stand', seconds: 2.6 },
  lying: { after: 'stand', seconds: 2.6 },
  hang: { after: 'stand', seconds: 1.7 },
  support: { after: 'stand', seconds: 2.1 },
  // sitting on the floor, hands behind him; then holding a weight, or with his heels on a bench and his hips up
  seated: { after: 'stand', seconds: 1.55 },
  'seated-hold': { after: 'seated', seconds: 1 },
  'lean-hold': { after: 'seated', seconds: 2.3 },
  // on straight arms in front of a bench or stool
  bench: { after: 'stand', seconds: 2.1 },
  'bench-reversed': { after: 'stand', seconds: 2.1 },
  'two-benches': { after: 'stand', seconds: 2.45 },
  'one-arm-bench': { after: 'stand', seconds: 2.35 },
  stool: { after: 'stand', seconds: 2.1 },
  // hands on the floor, feet up behind him
  'box-pike': { after: 'stand', seconds: 2.7 },
  'diamond-pike': { after: 'box-pike', seconds: 0.95 },
  'wide-pike': { after: 'box-pike', seconds: 0.95 },
  'bench-plank': { after: 'stand', seconds: 2.7 },
  // leaning back from a low bar on straight arms, by how his hands hold it; -top: chest at the bar
  'low-bar': { after: 'stand', seconds: 2.1 },
  'low-bar-wide': { after: 'low-bar', seconds: 0.9 },
  'low-bar-close': { after: 'low-bar', seconds: 0.9 },
  'low-bar-mixed': { after: 'low-bar', seconds: 0.9 },
  'low-bar-one-arm': { after: 'low-bar-close', seconds: 1.15 },
  'low-bar-top': { after: 'low-bar', seconds: 0.95 },
  'low-bar-wide-top': { after: 'low-bar-wide', seconds: 0.95 },
  'low-bar-close-top': { after: 'low-bar-close', seconds: 0.95 },
  // heels on a box; feet further out for face pulls; the bar behind his back
  'low-bar-box': { after: 'low-bar', seconds: 1.8 },
  'face-pull': { after: 'low-bar-close', seconds: 1.4 },
  'reverse-bar': { after: 'stand', seconds: 2.1 },
  'reverse-bar-chin': { after: 'stand', seconds: 1.94 },
  // leaning back on his seat with his feet up: legs long, knees bent, legs long with a dumbbell held by its ends
  twist: { after: 'seated', seconds: 1.15 },
  'twist-bent': { after: 'seated', seconds: 1.0 },
  'twist-hold': { after: 'seated', seconds: 1.25 },
  // back against the wall, thighs level, on his toes
  'wall-sit': { after: 'stand', seconds: 2.3 },
  // one foot behind him, on the bench: hands folded, a barbell on his back, a dumbbell in each hand
  split: { after: 'stand', seconds: 2.0 },
  'split-barbell': { after: 'stand', seconds: 2.0 },
  'split-dumbbells': { after: 'stand', seconds: 2.0 },
  // the same on the box: hands folded, a dumbbell under his chin
  'split-box': { after: 'stand', seconds: 2.0 },
  'split-goblet': { after: 'stand', seconds: 2.0 },
  // standing: hands behind his head, folded in front of his chin, a dumbbell in each
  'stand-head': { after: 'stand', seconds: 1.1 },
  'stand-guard': { after: 'stand', seconds: 0.85 },
  'stand-dumbbells': { after: 'stand', seconds: 0.6 },
  // the same with one dumbbell upright in front of his chest
  'stand-goblet': { after: 'stand', seconds: 0.95 },
  // a high plank with his toes on the box: from the pike he walks his hands forward
  'box-plank': { after: 'box-pike', seconds: 1.5 },
  // facing the wall, after walking up it
  handstand: { after: 'plank', seconds: 3.8 },
  // a high plank with thumbs and forefingers together; then with his chest at his hands, or on his knees
  'diamond-plank': { after: 'plank', seconds: 0.95 },
  'diamond-low': { after: 'diamond-plank', seconds: 0.95 },
  'diamond-knees': { after: 'diamond-plank', seconds: 1.1 },
  // the same with his toes on the box behind him, or his hands on one in front of him
  'box-diamond': { after: 'box-plank', seconds: 0.95 },
  'incline-diamond': { after: 'stand', seconds: 2.3 },
  // on one leg, the other out in front of him: both arms out as well, or one hand on the pole
  pistol: { after: 'stand', seconds: 1.15 },
  'pistol-post': { after: 'stand', seconds: 1.25 },
  // the low bar with his palms from below; -box: heels on a box
  'low-bar-chin': { after: 'stand', seconds: 2.1 },
  'low-bar-chin-wide': { after: 'low-bar-chin', seconds: 0.9 },
  'low-bar-chin-close': { after: 'low-bar-chin', seconds: 0.9 },
  'low-bar-chin-box': { after: 'low-bar-chin', seconds: 1.8 },
  // hanging from the high bar with his palms toward him; then upside down, his legs straight up in front of the bar
  'chin-hang': { after: 'stand', seconds: 1.7 },
  'chin-hang-wide': { after: 'stand', seconds: 1.7 },
  'chin-hang-close': { after: 'stand', seconds: 1.7 },
  'chin-hang-one-arm': { after: 'stand', seconds: 1.7 },
  'inverted-hang': { after: 'chin-hang', seconds: 1.7 },
  // the same grip, his chin over the bar
  'chin-top': { after: 'chin-hang', seconds: 0.95 },
  // on his left forearm, his other arm up; a high plank with his hands on the box
  'side-plank': { after: 'seated', seconds: 2.4 },
  'incline-plank': { after: 'stand', seconds: 2.3 },
  // on his back, legs and arms straight up
  'legs-up': { after: 'lying', seconds: 1.2 },
  // on his back, straight legs just above the floor, hands beside his hips; on his seat, body and legs a V
  flat: { after: 'seated', seconds: 1.4 },
  boat: { after: 'seated', seconds: 1.1 },
  // the wall sit with his heels down
  'wall-sit-flat': { after: 'stand', seconds: 1.96 },
  // a high plank with his toes on the bench
  'decline-plank': { after: 'stand', seconds: 2.7 },
  // hanging with his hands far apart, palms away from him; standing between the dip bars, holding them
  'hang-wide': { after: 'hang', seconds: 0.9 },
  'dip-stand': { after: 'stand', seconds: 0.9 },
  'bars-behind': { after: 'stand', seconds: 1.64 },
  // on flat hands beside his hips, straight legs out in front, off the floor
  'l-sit': { after: 'seated', seconds: 1.4 },
  // the low bar with his palms from below, his heels further out
  'low-bar-curl': { after: 'low-bar-chin', seconds: 1.1 },
  // on his knees, hands as in the high plank, feet up behind him
  'knee-plank': { after: 'plank', seconds: 1.1 },
  // a high plank with his hands on the bench
  'incline-bench': { after: 'stand', seconds: 2.3 },
  // his chin over the high bar, palms away from him
  'pull-top': { after: 'hang', seconds: 0.95 },
  // his feet close together; on his left foot, the other one up behind him
  'stand-narrow': { after: 'stand', seconds: 0.95 },
  'one-leg': { after: 'stand', seconds: 0.9 },
  // hands on the box or the tall one, arms straight, elbows in
  'box-tricep': { after: 'stand', seconds: 2.3 },
  'tall-tricep': { after: 'stand', seconds: 2.3 },
  // hips high, elbows bent, his head just off the floor
  'low-pike': { after: 'plank', seconds: 1.7 },
  // face up on straight arms and heels
  'reverse-plank': { after: 'seated', seconds: 1.6 },
  // halfway down in a push-up
  'low-plank': { after: 'plank', seconds: 0.75 },
  // on his back on the bench, a barbell over his chest
  'bench-barbell': { after: 'stand', seconds: 2.1 },
  // sitting on the bench, a dumbbell at each shoulder
  'sit-dumbbells': { after: 'stand', seconds: 1.7 },
  // standing with a barbell on his back
  'stand-barbell': { after: 'stand', seconds: 1.15 },
  // the boat with a dumbbell in front of his chest
  'boat-weight': { after: 'seated', seconds: 1.25 },
  // on straight arms on top of the low bar; leaning on it with straight arms, his feet far back
  'bar-support': { after: 'stand', seconds: 2.1 },
  'bar-lean': { after: 'stand', seconds: 2.3 },
  // hanging along the bar, one hand behind the other
  'commando-hang': { after: 'stand', seconds: 1.7 },
  // on his back on the bench, a dumbbell in each hand over his chest
  'bench-dumbbells': { after: 'stand', seconds: 2.3 },
  // standing on a band, its ends in his hands at his shoulders
  'stand-band': { after: 'stand', seconds: 1 },
  // bent over, straight legs, his hands on the floor in front of his feet
  fold: { after: 'stand', seconds: 1.2 },
  // a half squat, hands behind his head, or with one dumbbell upright in front of his chest
  crab: { after: 'stand-head', seconds: 0.8 },
  'crab-goblet': { after: 'stand-goblet', seconds: 0.8 },
  // on his seat, knees drawn up, feet off the floor, hands beside his hips
  'tuck-sit': { after: 'seated', seconds: 1.1 },
  // face down, chest up, arms long in front of him
  prone: { after: 'plank', seconds: 1.7 },
  // hanging from the high bar with his arms behind him, after going through heels over head
  'reverse-hang': { after: 'hang', seconds: 3 },
  // on straight arms between the dip bars, leaning forward, his body one line
  'support-lean': { after: 'support', seconds: 1.1 },
  // hands on the bench, far apart; on the box next to his waist, his shoulders in front of them
  'incline-wide': { after: 'stand', seconds: 2.2 },
  'incline-pseudo': { after: 'stand', seconds: 2.2 },
  // a high plank with his fingers out to the sides, on his toes; then leaning far forward
  planche: { after: 'plank', seconds: 1.5 },
  'planche-lean': { after: 'planche', seconds: 1 },
  // the same with his feet held up by bands or rings that hang from above
  'feet-in-bands': { after: 'planche', seconds: 1.5 },
  'feet-in-rings': { after: 'planche', seconds: 1.7 },
  // hands on the parallettes, legs wide apart: hips back, heels down; on his toes, leaning forward; his feet in bands
  straddle: { after: 'stand', seconds: 2.4 },
  'straddle-lean': { after: 'straddle', seconds: 0.95 },
  'feet-in-bands-high': { after: 'straddle', seconds: 1.5 },
  // standing on a band, its end in his right hand, the other hand on his chest
  'side-band': { after: 'stand', seconds: 0.8 },
  // on his left leg, the other knee up; the same with his arms straight ahead
  'knee-up': { after: 'stand', seconds: 0.85 },
  'knee-up-reach': { after: 'stand', seconds: 0.85 },
  // flat with his head and shoulders up, hands under his hips; on his elbows, legs long; arms and legs spread
  hollow: { after: 'flat', seconds: 0.95 },
  elbows: { after: 'seated', seconds: 1.2 },
  star: { after: 'flat', seconds: 0.95 },
  // lying with his feet up in front of him; flat with both hands at a post behind his head
  'legs-in': { after: 'lying', seconds: 0.72 },
  'post-hold': { after: 'flat', seconds: 1.25 },
  // hanging from the high bar, his legs level: long, or with bent knees
  'hanging-l': { after: 'hang', seconds: 1.05 },
  'hanging-tuck': { after: 'hang', seconds: 1.05 },
  // on his stomach with a band between his fists
  'prone-band': { after: 'prone', seconds: 0.5 },
  // hands on the floor, heels on the box, hips just off the floor
  'box-reverse': { after: 'seated', seconds: 2.45 },
  // on his back: on the bench, holding on to it behind his head, legs up; on the floor, thighs upright, shins level
  'bench-hold': { after: 'stand', seconds: 3.05 },
  'legs-bent': { after: 'flat', seconds: 0.8 },
};

/** A position and all those he passes on the way to it from standing. */
export const trail = (pose: Pose): Pose[] => {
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
