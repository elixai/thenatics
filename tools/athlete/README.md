# The 3D athlete

He is an original character: MakeHuman's open base mesh (CC0, in `makehuman/`), shaped by a recipe,
with clothes, skin and movements made by the scripts here. No video or motion recording goes into him.

**What the site uses** is only `public/media/athlete/` and `src/data/moves.yaml`. Both are in the
repo, so the site builds and deploys without anything in this folder. Come here to change him or to
teach him an exercise.

| File | What it is |
| --- | --- |
| `public/media/athlete/athlete.glb`, `skin.jpg`, `skin-normal.jpg` | him |
| `public/media/athlete/moves/<exercise>.glb` | one exercise, a seamless loop |
| `public/media/athlete/poses/<pose>.glb` | how he gets into a starting position (`stand` is him standing and breathing) |
| `public/media/athlete/stills/` | still pictures, made by `stills.mjs` |

## Setup, once

Python 3.13, Node 22, gcc and Chrome, then:

```sh
bash tools/athlete/build.sh setup
```

## Teach him an exercise

1. **Write the movement** in one of the `lib/moves*.py` files: a function that takes the time in seconds and returns a
   pose, plus a line in `MOVES` with the exercise's slug and the loop's length. Look at one that is
   close to the new one first:

   | Kind of movement | Start from |
   | --- | --- |
   | A few key poses | `_hb()` (Half Burpees) or `_jp()` (Jump Pull Ups), with `Keys` |
   | On the hands or toes | `climb()`; `planted()` keeps the toes on one spot |
   | On the forearms | `low()` |
   | On his back | `bicycles()`; `behind_head()` puts his hands there |
   | Hanging from the bar | `pull_ups()`; `_dead()` is a hang with straight arms |
   | On the dip bars | `dips()`; `_sup()` puts him on straight or bent arms |
   | Feet on the wall | `wall_walks()`; `_onwall()` places a shoe on it |
   | A jump | `jump_squats()`; `ball()` rolls the foot over its toes |
   | Both feet hopping between spots | `_hopping()` with the spots, as in Plank In And Outs |
   | Sitting on the floor | `_seated()` with the two ends of the movement; `hold_db()` for a weight at his chest |
   | Hands on a bench or stool behind him | `_bench()`; `edge()` and `backward()` place the hands |
   | Feet up on a box or bench | `_ep()` and `_far()`; `planted(base=…)` keeps the toes on top of it |
   | Leaning back from a low bar | `_pull()` with how his hands hold the bar (`hold()`) and how far he comes up; `_alt()` for one arm after the other |
   | Curling himself up to the low bar | `_curl()` with a line in `BCURL`: where his heels stay, how far he comes up, which way his elbows go |
   | A push-up on his knees, or one that leaves the floor | `_kneel()`; `_off()` keeps his arms long while his hands are in the air |
   | Extending his arms at a box | `_txbox()` with a line in `TXB`: how far away and how high the box is |
   | Weights on the bench | `_benchpress()` and `_flying()` lying down, `_overhead()` sitting, `_barsquat()` with the bar on his back |
   | On top of the low bar, or leaning on it | `_barsup()` with a line in `BDK` (shoulders, lean, elbows, legs); `_crusher()` |
   | Hanging along the bar, one hand behind the other | `_alongbar()` with `CMD`; one arm lets go in `_onearmdown()` with `ONEN`, his hands change places in `_changing()` |
   | Swinging his hips over in the forearm plank, his feet rolling along | `_swayed()` with a line in `SWAY` |
   | Standing on a band | `_bandsquat()`; `footBand()` in `src/scripts/athlete/gear.ts` draws it from his shoes to his hands |
   | Leaning forward from a bar behind him | `_rev()` |
   | The same with his palms from below, or hanging from the high bar that way | `_cpull()`; `_chin()` with a line in `CHIN` (where his shoulders go, how he leans, his elbows) |
   | Stepping onto something | `_stepup_keys()`: a list of moments, each foot on the floor, on the box or in the air |
   | Jumping onto something | `_boxjump()`: the same moments, with gravity deciding between takeoff and landing |
   | Moving across the floor, with a jump | `_broad()`: where his hips are, his arms, and each foot in moments; between takeoff and landing gravity decides |
   | On his back with long legs, or a V on his seat | `_onback()` with two `_along()` legs; `_boat()` |
   | On his side | `_sideup()`; turning about his own length is `twp`, `twc`, `twh` and `twf` (hips, chest, head, feet), 90 is his left side down; `yawp`, `yawc` and `yawh` turn hips, chest and head on the spot |
   | Jumping up to the bar and letting himself down | `_jumpset()` with the eight moments of one round; `_jumpover()` with his palms away from him |
   | Turning at the waist | `_tap()` or `_ends()` with one of the settings above them, as in Russian Twist; `twc` turns his chest, `twh` his head |
   | Back against a wall | `_wsit()`; `up` is how high his heels are (90: flat) |
   | One foot behind him on a bench or box | `_split()` with a line in `SPLIT` (lean, depth, back foot) and one in `HOLD` (what his hands do) |
   | Jumping from one lunge into the other | `_switch()` with a line in `SWITCH` (tempo, lean, depth) and one in `ARMS` |
   | Touching a shoulder with one hand while the other holds him | `_tapping()` with a line in `TAPS` (tempo, lean, where the palm lands) and one in `BASES`; for taps lower down, to his knee and toe, `_tentaps()` with `SPOTS` and `LEGS` |
   | Stepping out to one side and sitting down over that foot | `_sides()` with a line in `SIDE_` (tempo, how far, how deep) and the order of the sides |
   | Hopping between a squat and a lunge | `_squatlunge()` with a line in `HOPS` (tempo, how wide his feet land) |
   | Walking on his hands while his feet stay | `_handwalking()` with `HWK`: which hand moves when, and how far |
   | Hopping from side to side, a hand on the floor | `_sidehops()` with `SHP`; the arms swing around his shoulder in `_hoplunge()` |
   | Walking sideways in a squat | `_crabbing()` with a line in `CRB` (tempo, how wide, how deep) and `WAY`, the order of the steps |
   | Both knees up to one side, from the bar | `_corner()` with `CNR` |
   | Walking on his hands and seat | `_lwalk()` with a table in `LWK`; the picture moves along with him, so it can go on forever |
   | Face down, chest up | `_prone()` with `BSQ`; `_superman()` with `SPM` when arms and legs leave the floor too |
   | Hips and legs up a little, from the bar | `_barcrunch()` with `HBC` |
   | The bar or the dip bars behind his back | `_rearbar()` with a line in `RBAR`, `_pelican()` with `ADV` between the dip bars; `_stepback()` and `_backsteps()` get him there. Always: palms facing down in every Reverse Australian Chin Up, palms facing up in every Reverse Australian Pull Up |
   | Left and right alternating | write one half and `flip()` it, as in `low_high()` |

   Sizes are in meters. He faces -x, his left is -y, up is +z, and the floor is z = 0. Angles in a
   pose: 90 is upright, 0 face down. The first and last moment must be the same pose, and it must
   match the position the exercise starts from (listed in `src/data/moves.yaml`).

2. **Look at it** without a full build. From `tools/athlete/.work/` (run the build once first):

   ```sh
   python3 ../lib/quick.py look.jpg "jump-squats:0,.4,.8,1.2" --az=-46      # pictures of those moments
   python3 ../lib/check.py jump-squats                                      # floor contact, slipping, smoothness
   ```

   In the numbers, hands and shoes that carry weight should read about -1 to -2 mm (pressed into the
   floor), and "loop gap" should be 0.

3. **Build**: `bash tools/athlete/build.sh`, about 25 minutes. It fits his body and clothes to every
   movement again, so list a movement with unusual poses in `COUNT` in `lib/fit.py` with more
   moments. For new movements in ordinary poses, or small changes,
   `bash tools/athlete/build.sh moves` with their names, such as `bar-curls to-low-bar-curl`, takes
   a minute and leaves everything else as it is; without names it redoes all movements in 15 minutes. An exercise that isn't in `src/content/exercises/` yet is built but not published.

4. **Add it to `src/data/moves.yaml`**: starting position, camera and equipment. From then on it
   replaces the exercise's clip. An exercise done exactly like another one, such as a version with
   the weighted vest, needs no movement of its own: name the other one in `like`.

5. **Check it and make its stills**: `npm run dev`, then open http://localhost:4321/athlete/ (this
   page exists only on the dev server). Stop the server and run:

   ```sh
   node tools/athlete/stills.mjs jump-squats
   ```

6. Commit `public/media/athlete/`, `src/data/moves.yaml` and `lib/`.

New equipment goes in `src/scripts/athlete/gear.ts` and `GEAR_NAMES` in `src/lib/types.ts`, and its
measurements in the `lib/moves*.py` file that uses it, so his hands close where the bar is. `PLACES` in
`viewer.ts` says in which positions it's there. A new starting position needs a movement named
`to-<pose>` in `MOVES`, a line in `src/scripts/athlete/poses.ts` and its name in `POSE_NAMES`.

## The scripts

| Script | Does |
| --- | --- |
| `lib/mhbody.py`, `lib/assets.py`, `lib/legsplit.py`, `lib/hair.py` | body, clothes, shoes, eyebrows → `.work/assets.pkl` |
| `lib/rig.py`, `lib/moves.py`, `lib/moves2.py`, `lib/moves3.py`, `lib/moves4.py`, `lib/moves5.py`, `lib/moves6.py`, `lib/moves7.py`, `lib/moves8.py`, `lib/moves9.py`, `lib/moves10.py`, `lib/moves11.py`, `lib/moves12.py`, `lib/moves13.py`, `lib/moves14.py`, `lib/moves15.py`, `lib/moves16.py`, `lib/moves17.py`, `lib/moves18.py`, `lib/moves19.py`, `lib/moves20.py`, `lib/moves21.py`, `lib/moves22.py`, `lib/moves23.py`, `lib/moves24.py`, `lib/moves25.py`, `lib/pose.py`, `lib/motion.py` | the skeleton solver and all movements |
| `lib/anim.py`, `lib/skin.py`, `lib/scene.py` | the full-quality skin and cloth a phone couldn't run, used as the target |
| `lib/fit.py`, `lib/simp.mjs` | fits a light model to that target over all movements |
| `lib/bake.py`, `lib/rast.c` | skin texture, normal map and soft shading |
| `lib/tuck.py` | how shirt and shorts gather when both knees come up |
| `lib/vest.py` | the weighted vest, cut from the shirt |
| `lib/pack.py`, `lib/publish.mjs` | writes and compresses the files the site serves |
| `lib/quick.py`, `lib/zb.c`, `lib/check.py` | pictures and measurements for checking |
| `stills.mjs` | still pictures, through the site's own viewer |

`makehuman/` holds the parts of [MakeHuman](https://github.com/makehumancommunity/makehuman) (commit
`a8bc2d5`) that he needs. MakeHuman's assets are CC0; see `makehuman/LICENSE.md`.
