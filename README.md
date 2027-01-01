# Thenatics

Mobile-first calisthenics programs: a static Astro + Markdown site with a workout overview and a
full-screen workout player. Progress is stored only on the phone (IndexedDB).

**Status:** all 8 Beginner programs are built: 241 workouts with an overview page and player, and
410 exercises. The site installs to a phone's home screen and works offline. A 3D athlete performs 227 of
the exercises, which the start page's **Exercises** page lists with a search and filters; the rest show a clip or a
placeholder until he learns them.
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
| `npm run media` | Turn the clips in `media/clips/` into the MP4 (and still WebP) files the site serves |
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
    exercises/*.md           one file per exercise: name, muscles, equipment, levels, sided
  data/muscles.yaml          muscle list (ids used by exercises and the body map)
  data/equipment.yaml        equipment list
  data/moves.yaml            the exercises the 3D athlete performs, with camera and equipment
  content.config.ts          collections + Zod schemas (src/lib/schema.ts)
  lib/
    timeline.ts              buildTimeline(): blocks × sets × items → flat steps
    library.ts               the Exercises page's categories, search and filters (tested)
    player-machine.ts        pure reducer for the player (tested)
    progress-store.ts        IndexedDB history; the one place to change for sync later
  scripts/player/            <workout-player> element, sound, screen wake lock
  scripts/athlete/           the 3D athlete: stage.ts (where he appears), viewer.ts (three.js, loaded when needed)
  pages/                     home, exercises, program, overview, player, heatmap, backup
public/media/athlete/        the 3D athlete's model, movements and stills
tools/athlete/               the scripts that build him; the deploy doesn't need them
media/clips/                 your clip masters: <exercise-slug>.mp4, or .webp/.png for a still
scripts/                     clip pipeline (→ MP4), service worker builder, icons, size check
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
levels: [beginner, intermediate]      # whom it suits: beginner, intermediate, advanced; one or more
sided: true                           # done on each side; the player can mirror its clip
---
```

Where a `levels` line ends in `# estimate`, the levels are a guess; the others are as Thenx shows them. Take the
note away once you've checked one.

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

## The 3D athlete

An exercise listed in `src/data/moves.yaml` is performed by a live 3D athlete: at the top of a workout,
in the panel that opens when you tap the exercise, and in the player, where he also gets into position
during the rest before it. Drag sideways to see him from another side. The lists show stills of him.

- **Which picture an exercise gets:** the athlete if it's in `moves.yaml`, otherwise its clip, otherwise
  a placeholder. A clip he replaces stays in `media/clips/` but isn't built; remove his line from
  `moves.yaml` to bring it back.
- **Download:** about 1 MB the first time he appears, then about 40 KB per exercise. All of it is saved
  for offline use like the clips are.
- **Phones that can't show 3D** keep the still. With reduced motion or data saver on, he starts when tapped.
- **Teaching him an exercise, or changing him:** [tools/athlete/README.md](tools/athlete/README.md).

## The Exercises page

`/exercises/`, linked from the start page, lists every exercise in `moves.yaml`; a new one appears by itself. A tap
opens the athlete performing it. The search looks at names, levels, muscles and equipment. Level, muscle and equipment
chips can be combined: chips of one kind widen the list (Chest or Back), the kinds narrow it (and No equipment). The choice is
kept in the page's address. Which muscles a chip covers is in `src/lib/library.ts`; an equipment chip's label is
`short` in `src/data/equipment.yaml`.

## Adding clips

Moving clips are MP4s; stills (a single photo) are WebP or PNG. The site publishes clips as small
MP4s that loop silently, plus a WebP poster (the first frame). GIFs and animated WebP/PNG aren't used.

1. Record or download the exercise: one or two clean reps, 3–6 seconds, or a single still picture,
   with the same framing and background for every exercise. For sided exercises, show one side;
   the player mirrors it for the other.
2. Trim it to one seamless loop and save it in `media/clips/`, named after the exercise's slug:
   its file name in `src/content/exercises/` without `.md` (for example `australian-pull-ups`):
   - **A moving clip**: `media/clips/shoulder-taps.mp4`. Keep this master at high quality (it isn't
     published), for example H.264 at CRF 16, 480 px wide, no sound:

     ```sh
     ffmpeg -i shoulder-taps.mov -an -vf "fps=12,scale=480:-2:flags=lanczos" -c:v libx264 -preset veryslow -crf 16 -pix_fmt yuv420p media/clips/shoulder-taps.mp4
     ```

   - **A still**: `media/clips/shoulder-taps.webp` or `.png`.
3. Run `npm run media` (or just `npm run dev`); it needs ffmpeg. The script writes
   `public/media/exercises/<slug>.mp4` (H.264 at CRF 26, at most 480 px wide, ready to start before
   it has fully loaded) or `<slug>.webp` for a still (at most 960 px wide), and `<slug>-poster.webp`
   for thumbnails. It prints each clip's size. Exercises without a clip show a striped placeholder
   with their name.

A master can be turned into another format later (an animated WebP, say) with one ffmpeg command,
so only the MP4 is kept.

A clip whose name doesn't match an exercise yet is kept in `media/clips/` but not built; the
script lists these as "waiting for their exercise", and builds each one as soon as
`src/content/exercises/<name>.md` exists. Waiting now:

| Clip | For |
|---|---|
| `burpee-advanced.mp4` | Burpee (Advanced), used in the Intermediate and Advanced programs |
| `burpees-no-jump-no-push-up.mp4` | Burpees (No Jump, No Push Up), for the planned all-exercises page |
| `jump-burpee-across.mp4` | Jump Burpee (Across), used in the Intermediate programs |
| `high-knee-raise-pull-up.mp4` | High Knee Raise Pull Up, not in the Thenx programs; for the planned all-exercises page |
| `lunge-with-reach.mp4` | Lunge With Reach, not in the Thenx programs; for the planned all-exercises page |
| `upward-dog.mp4` | Upward Dog, not in the Thenx programs; for the planned all-exercises page |
| `single-leg-burpee.mp4` | Single Leg Burpee, used in the Intermediate and Advanced programs |
| `side-to-side-burpees.mp4` | Side To Side Burpees, not in the Thenx programs; for the planned all-exercises page |
| `pigeon-pose.mp4` | Pigeon Pose, not in the Thenx programs; for the planned all-exercises page |
| `seated-torso-twist.mp4` | Seated Torso Twist, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-back-lever-drops.mp4` | Advanced Tuck Back Lever Drops, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-back-lever-hold.mp4` | Advanced Tuck Back Lever Hold, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-front-lever.mp4` | Advanced Tuck Front Lever, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-front-lever-pull-ups.mp4` | Advanced Tuck Front Lever Pull Ups, not in the Thenx programs; for the planned all-exercises page |
| `advanced-tuck-front-lever-raises.mp4` | Advanced Tuck Front Lever Raises, not in the Thenx programs; for the planned all-exercises page |
| `archer-pull-ups.mp4` | Archer Pull Ups, used in the Intermediate and Advanced programs |
| `archer-pull-ups-weighted-vest.mp4` | Archer Pull Ups Weighted Vest, used in the Intermediate and Advanced programs |
| `around-the-world-pull-up.mp4` | Around The World Pull Up, called "Around The World" in the Advanced programs; give that exercise this slug when it is added |
| `around-the-world-australian-pull-up.mp4` | Around The World Australian Pull Up, not in the Thenx programs; for the planned all-exercises page |
| `arm-leg-raise.mp4` | Arm Leg Raise, not in the Thenx programs; for the planned all-exercises page |


Only the files in `public/media/exercises/` are published; your masters stay in the repo. Generated files in
`public/media/exercises/` are git-ignored and rebuilt by the deploy workflow, which caches them,
so a clip is only re-encoded when its master changes (`.cache/clips-manifest.json` records what each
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
- Clips play muted and inline, only while they're on screen, and each exercise in the player starts
  its clip from the first frame. An iPhone in Low Power Mode won't start videos by itself, and
  phones set to reduce motion don't autoplay them: the clip then shows its first frame with a play
  button. Safari loads videos in pieces; the service worker serves those pieces from the saved clip,
  so clips also play offline.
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
