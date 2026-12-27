# Thenatics

Mobile-first calisthenics programs: a static Astro + Markdown site with a workout overview and a
full-screen workout player. Progress is stored only on the phone (IndexedDB).

**Status:** all 8 Beginner programs are built: 241 workouts with an overview page and player, and
320 exercises. The site installs to a phone's home screen and works offline. Exercise clips are next.
Live: https://elixai.github.io/thenatics/

## Requirements

- Node 22 or newer

## Commands

| Command | What it does |
| --- | --- |
| `npm install` | Install dependencies |
| `npm run dev` | Process clips, then start the dev server at http://localhost:4321 |
| `npm test` | Run the timeline and player tests (Vitest) |
| `npm run typecheck` | TypeScript check |
| `npm run media` | Turn the clips in `media/clips/` into the WebP files the site serves |
| `npm run build` | `media` + production build into `dist/` + service worker (`dist/sw.js`) |
| `npm run icons` | Redraw the home-screen icons in `public/icons/` |
| `npm run check:size` | Fail if `dist/` is over 900 MB (GitHub Pages allows 1 GB) |

To try it on your phone during development, run `npm run dev -- --host` and open the
Network URL it prints on a phone on the same Wi-Fi. Over plain `http://` the phone treats the
page as insecure, so the screen-on lock and the share sheet are off; everything else works.
Offline saving also needs HTTPS. Test those three on the live site.

## Project layout

```
src/
  content/
    programs/*.md            one file per program: level, category, weeks and day slots
    workouts/<program>/*.yaml one file per workout: blocks, sets, exercises, rest
    exercises/*.md           one file per exercise: name, muscles, equipment, sided
  data/muscles.yaml          muscle list (ids used by exercises and the body map)
  data/equipment.yaml        equipment list
  content.config.ts          collections + Zod schemas (src/lib/schema.ts)
  lib/
    timeline.ts              buildTimeline(): blocks × sets × items → flat steps
    player-machine.ts        pure reducer for the player (tested)
    progress-store.ts        IndexedDB history; the one place to change for sync later
  scripts/player/            <workout-player> element, sound, screen wake lock
  pages/                     home, program, overview, player, heatmap, backup
media/clips/                 your clip masters: <exercise-slug>.webp or .png, or a <exercise-slug>/ folder of frames
scripts/                     clip pipeline (→ WebP), service worker builder, icons, size check
public/manifest.webmanifest  home-screen app details
.github/workflows/deploy.yml test → build → size check → deploy to Pages
```

## Adding content

**An exercise:** add `src/content/exercises/<slug>.md`:

```yaml
---
name: Shoulder Taps
muscles: [abs, obliques, shoulders]   # ids from src/data/muscles.yaml
equipment: []                         # ids from src/data/equipment.yaml
sided: true                           # done on each side; the player can mirror its clip
---
```

**A workout:** copy `src/content/workouts/neh-beginner/w1-upper-body.yaml`. Each block repeats
its items `sets` times; `rest` is seconds after an item; `restAfterBlock` replaces the last rest.
Prescriptions (`work`):

```yaml
{ type: time, seconds: 30 }                  # 30 Seconds
{ type: time, seconds: 30, perSide: true }   # left, 5 s switch, right
{ type: reps, reps: 10, perSide: true }      # 10 Reps each
{ type: maxReps }                            # Max reps
{ type: maxHold }                            # count-up stopwatch
{ type: reps, reps: 20, load: weighted vest }
```

Then link it from the program's day slot: `{ title: Lower Body, workout: neh-beginner/w1-lower-body }`.
Days without a `workout` show as "coming soon". The build stops with a clear error on a typo in
any exercise, muscle, equipment or workout id.

## Adding clips

Clips are WebP or PNG files and are published only as WebP. GIFs aren't used.

1. Record or draw the exercise: one or two clean reps, 3–6 seconds, or a single still picture,
   with the same framing and background for every exercise. For sided exercises, show one side;
   the player mirrors it for the other.
2. Save it in `media/clips/`, named after the exercise's slug: its file name in
   `src/content/exercises/` without `.md` (for example `australian-pull-ups`). It can be:
   - **One WebP**, still or animated: `media/clips/shoulder-taps.webp`
   - **One PNG**, still or animated (APNG): `media/clips/shoulder-taps.png`
   - **A folder of frames** (PNG or WebP): `media/clips/shoulder-taps/0001.png`, `0002.png` …
     played in file-name order at 10 frames a second. For another rate, put the number in
     `media/clips/shoulder-taps/fps.txt` (for example `12`). Every frame must be the same size.

   From a video, ffmpeg makes an animated WebP (12 fps, 480 px wide):

   ```sh
   ffmpeg -i shoulder-taps.mov -vf "fps=12,scale=480:-1:flags=lanczos" -loop 0 -quality 80 media/clips/shoulder-taps.webp
   ```

3. Run `npm run media` (or just `npm run dev`). The script writes `public/media/exercises/<slug>.webp`
   and a `-poster.webp` (the first frame, for thumbnails). It scales animations to at most 480 px
   wide and stills to 960 px, encodes them lossy (quality 75), and keeps a lossless version instead
   when that is smaller; a WebP that needs no scaling is published unchanged if that is smaller
   still. It prints each clip's size. Exercises without a clip show a striped placeholder with
   their name.

A clip whose name doesn't match an exercise yet is kept in `media/clips/` but not built; the
script lists these as "waiting for their exercise", and builds each one as soon as
`src/content/exercises/<name>.md` exists. Waiting now:

| Clip | For |
|---|---|
| `burpee-advanced.webp` | Burpee (Advanced), used in the Intermediate and Advanced programs |
| `burpees-no-jump-no-push-up.webp` | Burpees (No Jump, No Push Up), for the planned all-exercises page |
| `jump-burpee-across.webp` | Jump Burpee (Across), used in the Intermediate programs |
| `high-knee-raise-pull-up.webp` | High Knee Raise Pull Up, not in the Thenx programs; for the planned all-exercises page |
| `lunge-with-reach.webp` | Lunge With Reach, not in the Thenx programs; for the planned all-exercises page |
| `upward-dog.webp` | Upward Dog, not in the Thenx programs; for the planned all-exercises page |
| `single-leg-burpee.webp` | Single Leg Burpee, used in the Intermediate and Advanced programs |
| `side-to-side-burpees.webp` | Side To Side Burpees, not in the Thenx programs; for the planned all-exercises page |
| `pigeon-pose.webp` | Pigeon Pose, not in the Thenx programs; for the planned all-exercises page |
| `seated-torso-twist.webp` | Seated Torso Twist, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-back-lever-drops.webp` | Advanced Tuck Back Lever Drops, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-back-lever-hold.webp` | Advanced Tuck Back Lever Hold, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-front-lever.webp` | Advanced Tuck Front Lever, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-front-lever-pull-ups.webp` | Advanced Tuck Front Lever Pull Ups, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-front-lever-raises.webp` | Advanced Tuck Front Lever Raises, not in the Thenx programs; for the planned all-exercises page |
| `archer-pull-ups.webp` | Archer Pull Ups, used in the Intermediate and Advanced programs |
| `archer-pull-ups-weighted-vest.webp` | Archer Pull Ups Weighted Vest, used in the Intermediate and Advanced programs |
| `around-the-world-pull-up.webp` | Around The World Pull Up, called "Around The World" in the Advanced programs; give that exercise this slug when it is added |
| `around-the-world-australian-pull-up.webp` | Around The World Australian Pull Up, not in the Thenx programs; for the planned all-exercises page |
| `arm-leg-raise.webp` | Arm Leg Raise, not in the Thenx programs; for the planned all-exercises page |


Only the files in `public/media/exercises/` are published; your masters stay in the repo. Generated files in
`public/media/exercises/` are git-ignored and rebuilt by the deploy workflow, which caches them,
so a clip is only re-encoded when its PNGs change (`.cache/clips-manifest.json` records what each
clip was made from).

## Deploying to GitHub Pages

1. The repository is public (GitHub Pages on the Free plan needs a public repository; a private
   one needs GitHub Pro or Team).
2. In the repository: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. Every push to `main` runs tests, builds, checks the size budget and deploys.
   The base path (`/<repo>/`) is set automatically; a custom domain also works.

## Phone notes

- The **Start** tap unlocks sound (iOS requires a tap) and keeps the screen on with the Screen Wake
  Lock API (iOS Safari 16.4+, home-screen apps from iOS 18.4).
- Timers are wall-clock based, so a locked phone doesn't drift; on return, the player catches up.
- A workout in progress is saved every few seconds; reopening offers **Resume workout**.
- Animated images can't be paused or rewound, so the player inserts a fresh image for each
  exercise to restart the loop. Confirm this on an iPhone once your first clips are in.
- History lives on one phone. **My Progress** (`/progress/`) shows it: totals, the Personal Heatmap
  (shaded by how recently each muscle was trained), a calendar with streaks, past workouts with a ⋯
  menu to delete one (with Undo), and Next Up. Finishing a workout forwards there.
- Streaks count calendar days; a program's scheduled rest days keep a streak going and count towards
  it. The logic is in `src/lib/history.ts` (tested).
- Deleting marks a record rather than erasing it, so Undo works and a deletion travels with backups.
  **Settings** exports and imports a JSON file and has **Delete all history**.

## Offline and home screen

- `public/manifest.webmanifest` and `public/icons/` make the site installable (Safari: Share → Add
  to Home Screen; Chrome: Install app).
- `scripts/build-sw.mjs` runs after `astro build` and writes `dist/sw.js` listing the main pages,
  scripts and styles, which the first visit saves. Opening a program saves all its workout pages,
  so a program you follow works with no signal. A new deploy replaces saved copies on the next visit.
- Clips are saved separately: opening a workout saves its clips, and **Settings → Save all clips**
  saves every one. Pages load network first; clips and scripts load from the saved copy first.

## Content source and assumptions

The workouts mirror the 8 Beginner programs on app.thenx.com (read on 20 Dec 2026): weeks or
parts, rest days, lessons and challenges, exercises, sets and prescriptions as listed there, and
each workout's muscle tags (`muscles:` in the YAML). The web pages don't show rest times, so every
workout uses the same pattern: 30 s between warm-up exercises, 2 min after the warm-up, 45 s
between round exercises and sets. Program summaries are written for this site.
Two prescriptions look like typos on Thenx and were kept as written: Plate Squats 40 reps (week 7
HIIT) and Broad Jumps 40 reps (week 8 HIIT). Exercise muscle lists and equipment are my best
reading of each exercise name; adjust them in `src/content/exercises/` once your clips show the
movement.

## Next

Your clips for the Beginner exercises (the gate before Intermediate), real-device testing, then
the Intermediate and Advanced programs.
