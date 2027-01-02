import {
  AnimationMixer,
  DirectionalLight,
  LoopOnce,
  LoopRepeat,
  MathUtils,
  Mesh,
  PCFSoftShadowMap,
  PerspectiveCamera,
  PMREMGenerator,
  Scene,
  SkinnedMesh,
  SRGBColorSpace,
  TextureLoader,
  Vector3,
  NoToneMapping,
  WebGLRenderer,
  Skeleton,
  type AnimationAction,
  type Bone,
  type Material,
  type MeshStandardMaterial,
  type Object3D,
} from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import type { AthleteFiles, GearName, MoveInfo, Pose } from '../../lib/types';
import { Floor } from './floor';
import {
  backBand,
  backBar,
  backWall,
  band,
  barbell,
  bench,
  box,
  commandoBar,
  dipBars,
  dumbbell,
  dumbbells,
  farBench,
  declineBench,
  footBand,
  footBench,
  footBox,
  Gear,
  flatBench,
  handBench,
  handBand,
  handBox,
  headPost,
  HUNG,
  hungBands,
  hungRings,
  lowBar,
  parallettes,
  pole,
  post,
  pullUpBar,
  sitBench,
  sitBox,
  stepBox,
  stool,
  wall,
  pressBar,
  tallBox,
} from './gear';
import { POSES, route } from './poses';

/**
 * What he should do with an exercise: perform it, get into its starting position and wait,
 * or stand and catch his breath.
 */
export type Mode = 'perform' | 'ready' | 'rest';

interface Task {
  move: MoveInfo;
  mode: Mode;
  mirror: boolean;
}

/** On his way between two neighboring positions. Played backward when he is coming out of `far`. */
interface Travel {
  near: Pose;
  far: Pose;
  to: Pose;
  action: AnimationAction;
  done: Promise<void>;
  end: () => void;
}

interface Climb {
  action: AnimationAction;
  leaving: boolean;
  /** The moments, in seconds, at which he stands as he did at the start. */
  exits: number[];
  /** Where in the movement he gets out, once he is leaving. */
  exit: number;
  /** What he uses in it: it stays until he is out. */
  gear: GearName[];
  done: Promise<void>;
  end: () => void;
}

/**
 * Equipment that stands around him: the positions in which he is using it, and those in which it can
 * already wait for him. Anywhere else it would be in his way.
 */
const PLACES: Partial<Record<GearName, { used: Pose[]; waits: Pose[] }>> = {
  parallettes: { used: ['tuck-hold', 'straddle', 'straddle-lean', 'feet-in-bands-high'], waits: ['stand'] },
  'dip-bars': { used: ['support', 'dip-stand', 'bars-behind', 'support-lean'], waits: ['stand'] },
  wall: { used: ['handstand'], waits: ['stand', 'plank'] },
  'back-wall': { used: ['wall-sit', 'wall-sit-flat'], waits: ['stand'] },
  'low-bar': {
    used: [
      'low-bar', 'low-bar-wide', 'low-bar-close', 'low-bar-mixed', 'low-bar-one-arm', 'low-bar-box',
      'low-bar-top', 'low-bar-wide-top', 'low-bar-close-top', 'face-pull',
      'low-bar-chin', 'low-bar-chin-wide', 'low-bar-chin-close', 'low-bar-chin-box', 'low-bar-curl', 'bar-support', 'bar-lean',
    ],
    waits: ['stand'],
  },
  'back-bar': { used: ['reverse-bar', 'reverse-bar-chin'], waits: ['stand'] },
  'foot-box': { used: ['low-bar-box', 'low-bar-chin-box'], waits: ['stand', 'low-bar', 'low-bar-chin'] },
  bench: { used: ['bench', 'bench-reversed', 'two-benches', 'one-arm-bench', 'split', 'split-barbell', 'split-dumbbells'], waits: ['stand'] },
  'foot-bench': { used: ['two-benches', 'lean-hold'], waits: ['stand', 'seated'] },
  'far-bench': { used: ['bench-plank'], waits: ['stand'] },
  'decline-bench': { used: ['decline-plank'], waits: ['stand'] },
  stool: { used: ['stool'], waits: ['stand'] },
  box: { used: ['box-pike', 'diamond-pike', 'wide-pike', 'box-plank', 'box-diamond', 'split-box', 'split-goblet'], waits: ['stand'] },
  'hand-box': { used: ['incline-diamond', 'incline-plank', 'box-tricep', 'incline-pseudo', 'box-reverse'], waits: ['stand', 'seated'] },
  'tall-box': { used: ['tall-tricep'], waits: ['stand'] },
  'hand-bench': { used: ['incline-bench', 'incline-wide'], waits: ['stand'] },
  'flat-bench': { used: ['bench-barbell', 'bench-dumbbells', 'bench-hold'], waits: ['stand'] },
  'commando-bar': { used: ['commando-hang'], waits: ['stand'] },
  'sit-bench': { used: ['sit-dumbbells'], waits: ['stand', 'stand-guard'] },
  'sit-box': { used: [], waits: ['stand', 'pistol', 'stand-guard'] },
  'step-box': { used: [], waits: ['stand'] },
  pole: { used: ['pistol-post'], waits: ['stand'] },
  band: { used: [], waits: ['stand', 'seated', 'twist-bent', 'lying', 'legs-in', 'flat', 'post-hold'] },
  'head-post': { used: ['post-hold'], waits: ['stand', 'seated', 'flat'] },
  'hung-bands': { used: ['feet-in-bands'], waits: ['stand', 'plank', 'planche'] },
  'hung-bands-high': { used: ['feet-in-bands-high'], waits: ['stand', 'straddle'] },
  'hung-rings': { used: ['feet-in-rings'], waits: ['stand', 'plank', 'planche'] },
};

/** What hangs from above, and the position in which his feet are in it. */
const HELD_UP = [['hung-bands', 'feet-in-bands'], ['hung-bands-high', 'feet-in-bands-high'], ['hung-rings', 'feet-in-rings']] as const;

const STANDING: MoveInfo['view'] = { x: 0.26, y: 0.88, w: 1, h: 1.95, turn: -46 };
const FADE = 0.3;
/** His clothes gather when both thighs come up: from the first angle at his hips, fully at the second (tools/athlete/lib/tuck.py). */
const TUCK = [112, 130] as const;
/** How much faster than usual he goes back to the start of a movement he can't leave halfway. */
const UNWIND = 2.4;
/** The same for a movement that is never far from it, such as a lunge: there he keeps closer to his own pace. */
const UNWIND_NEAR = 1.5;
/** The moments at which he can leave a movement he can't leave halfway, its start and end included. */
const exits = (unwind: NonNullable<MoveInfo['unwind']>, duration: number) =>
  Array.isArray(unwind) ? [0, ...unwind, duration] : Array.from({ length: Number(unwind) + 1 }, (_, i) => (i * duration) / Number(unwind));
/** Sitting with his feet where a band from the post goes around them. */
const SITTING: Pose[] = ['seated', 'twist-bent'];
/** Hanging from the high bar. */
const HANGING: Pose[] = ['hang', 'hanging-l', 'hanging-tuck', 'reverse-hang', 'hang-wide', 'chin-hang', 'chin-hang-wide', 'chin-hang-close', 'chin-hang-one-arm', 'inverted-hang', 'chin-top', 'pull-top'];
/** Positions high up: the camera waits until he is down again before it turns to what comes next. */
const UP_THERE: Pose[] = [...HANGING, 'commando-hang', 'handstand'];
const passesTheFloor = (from: Pose, to: Pose) => route(from, to).some((p) => !UP_THERE.includes(p));
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

/** The 3D athlete: one model and one canvas, moved to wherever he is needed. */
export class Athlete {
  readonly canvas: HTMLCanvasElement;
  host: HTMLElement | null = null;

  private scene = new Scene();
  private camera = new PerspectiveCamera(26, 1, 0.1, 40);
  private sun = new DirectionalLight('#fff', 3.3);
  private floor = new Floor(this.scene);
  /** All his equipment. 'band' is the post it's tied to; 'strap' is the band itself. */
  private gear: Record<GearName | 'strap', Gear> = {
    'pull-up-bar': pullUpBar(),
    'commando-bar': commandoBar(),
    parallettes: parallettes(),
    'dip-bars': dipBars(),
    wall: wall(),
    'back-wall': backWall(),
    'low-bar': lowBar(),
    'back-bar': backBar(),
    bench: bench(),
    'foot-bench': footBench(),
    'far-bench': farBench(),
    'decline-bench': declineBench(),
    stool: stool(),
    box: box(),
    'foot-box': footBox(),
    'hand-box': handBox(),
    'tall-box': tallBox(),
    'hand-bench': handBench(),
    'flat-bench': flatBench(),
    'sit-bench': sitBench(),
    'sit-box': sitBox(),
    'step-box': stepBox(),
    pole: pole(),
    'head-post': headPost(),
    band: post(),
    // these need him, so create() makes them
    strap: new Gear(),
    'back-band': new Gear(),
    'foot-band': new Gear(),
    'side-band': new Gear(),
    'hand-band': new Gear(),
    'hung-bands': new Gear(),
    'hung-bands-high': new Gear(),
    'hung-rings': new Gear(),
    dumbbell: new Gear(),
    'dumbbell-ends': new Gear(),
    'dumbbell-upright': new Gear(),
    dumbbells: new Gear(),
    barbell: new Gear(),
    'press-bar': new Gear(),
    'weighted-vest': new Gear(),
  };
  private man!: Object3D;
  private skull!: Object3D;
  /** Pelvis, then hip and knee on each side. */
  private hips!: Object3D[];
  private ends!: Object3D[]; // head and feet
  private clothes: Mesh | null = null;
  private v = [new Vector3(), new Vector3(), new Vector3()];
  private vest: Promise<void> | null = null;
  private skeletons = new Set<Skeleton>();
  private mixer!: AnimationMixer;
  private actions = new Map<string, Promise<AnimationAction>>();

  private now: AnimationAction | null = null;
  private pose: Pose = 'stand';
  private travel: Travel | null = null;
  private task: Task | null = null;
  /** Goes up with every new task, so an older one that is still waiting for a file gives up. */
  private ticket = 0;

  private seen = { ...STANDING, lift: 9 };
  private goal = { ...STANDING, lift: 9 };
  /** A movement he can't leave halfway, and whether he is on his way back to its start. */
  private climb: Climb | null = null;
  /** What to show once he has let go of the bar or come down the wall; until then the camera stays on him up there. */
  private afterwards: MoveInfo['view'] | null = null;
  /** Degrees the viewer has turned him. */
  private turned = 0;

  private frame = 0;
  private last = 0;
  private stale = true;
  /** False between moving to a new place and being ready to be seen there. */
  private settled = false;
  private isPaused = false;
  private ratio = Math.min(devicePixelRatio || 1, 2);
  private pace = { frames: 0, seconds: 0, slow: 0 };
  private resize = new ResizeObserver(() => this.fit());

  private constructor(
    private files: AthleteFiles,
    private renderer: WebGLRenderer,
  ) {
    this.canvas = renderer.domElement;
    this.canvas.className = 'athlete__canvas';
    this.canvas.setAttribute('aria-hidden', 'true');
    renderer.setPixelRatio(this.ratio);
    renderer.setClearColor('#000', 0);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = PCFSoftShadowMap;
    renderer.toneMapping = NoToneMapping;

    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(640, 640);
    this.sun.shadow.radius = 5;
    this.sun.shadow.bias = -0.0006;
    this.sun.shadow.normalBias = 0.012;
    Object.assign(this.sun.shadow.camera, { near: 0.5, far: 8 });
    const rim = new DirectionalLight('#fff', 0.95);
    rim.position.set(2.4, 2.2, -2.6);
    this.scene.add(this.sun, this.sun.target, rim, ...Object.values(this.gear).map((g) => g.group));
    this.surroundings();
    this.aimSun(false);
    this.turnByDragging();

    // A phone can take the graphics away while the app is in the background: show the still until they're back.
    this.canvas.addEventListener('webglcontextlost', () => this.host?.classList.remove('is-live'));
    this.canvas.addEventListener('webglcontextrestored', () => {
      this.surroundings();
      this.stale = true;
    });
  }

  /** Loads him. Rejects when the phone can't show 3D or a file doesn't arrive. */
  static async create(files: AthleteFiles): Promise<Athlete> {
    const renderer = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    const athlete = new Athlete(files, renderer);
    const [model, skin, skinNormal] = await Promise.all([gltf(files.model), picture(files.skin), picture(files.skinNormal)]);
    skin.colorSpace = SRGBColorSpace;
    const man = model.scene;
    man.traverse((o: Object3D) => {
      if (!(o instanceof Mesh)) return;
      o.castShadow = o.receiveShadow = true;
      o.frustumCulled = false;
      if (o instanceof SkinnedMesh) athlete.skeletons.add(o.skeleton);
      if (o.morphTargetInfluences) athlete.clothes = o;
      const m = o.material as MeshStandardMaterial;
      if (m.name === 'skin') {
        m.map = skin;
        m.normalMap = skinNormal;
        m.needsUpdate = true;
      } else hemFirst(m);
    });
    const bone = (name: string) => man.getObjectByName(name)!;
    athlete.gear.dumbbell = dumbbell(bone('wrist_L')); // he carries it
    athlete.gear['dumbbell-ends'] = dumbbell(bone('wrist_L'), 'ends');
    athlete.gear['dumbbell-upright'] = dumbbell(bone('wrist_L'), 'upright');
    athlete.gear.dumbbells = dumbbells(bone('wrist_L'), bone('wrist_R'));
    athlete.gear.barbell = barbell(bone('spine01'));
    athlete.gear['press-bar'] = pressBar(bone('wrist_L'), bone('wrist_R'));
    athlete.gear.strap = band(bone('foot_L'), bone('foot_R'));
    athlete.gear['back-band'] = backBand(bone);
    athlete.gear['foot-band'] = footBand(bone);
    athlete.gear['side-band'] = footBand(bone, 'R');
    athlete.gear['hand-band'] = handBand(bone);
    athlete.gear['hung-bands'] = hungBands(bone('foot_L'), bone('foot_R'), HUNG.bands);
    athlete.gear['hung-bands-high'] = hungBands(bone('foot_L'), bone('foot_R'), HUNG['bands-high']);
    athlete.gear['hung-rings'] = hungRings(bone('foot_L'), bone('foot_R'), HUNG.rings);
    athlete.man = man;
    athlete.skull = bone('head');
    athlete.ends = [athlete.skull, bone('foot_L'), bone('foot_R')];
    athlete.hips = [bone('root'), ...['L', 'R'].flatMap((s) => [bone(`upperleg01_${s}`), bone(`lowerleg01_${s}`)])];
    athlete.scene.add(man, ...(['strap', 'back-band', 'foot-band', 'side-band', 'hand-band', 'hung-bands', 'hung-bands-high', 'hung-rings', 'press-bar'] as const).map((g) => athlete.gear[g].group));
    athlete.mixer = new AnimationMixer(man);
    athlete.mixer.addEventListener('finished', ({ action }) => athlete.arrive(action));
    return athlete;
  }

  // ---------- what he does ----------

  /** Move him to another place on the page. He starts there afresh, without walking over. */
  attach(host: HTMLElement) {
    if (this.host === host) return;
    this.host?.classList.remove('is-live');
    if (this.host) this.resize.unobserve(this.host);
    this.host = host;
    this.settled = false;
    this.task = null;
    host.append(this.canvas);
    this.resize.observe(host);
    this.fit();
  }

  /**
   * Give him a task. He gets there by himself, through the positions in between, or at once
   * when he has just been moved to a new place.
   */
  async show(task: Task) {
    const old = this.task;
    if (old && old.move.id === task.move.id && old.mode === task.mode && old.mirror === task.mirror) return;
    const cut = !old;
    this.task = task;
    const mine = ++this.ticket;
    const { move, mode } = task;
    if (old?.move.id !== move.id) this.turned = 0;
    this.canvas.style.transform = task.mirror ? 'scaleX(-1)' : '';

    // Fetch what comes next first; until it's here he carries on with what he was doing.
    const next = mode === 'perform' ? await this.action(move.file) : null;
    const idle = await this.action(this.files.poses.stand);
    if (move.gear?.includes('weighted-vest')) await this.tailor();
    if (mine !== this.ticket) return;

    const to: Pose = mode === 'rest' ? 'stand' : move.from;
    const view = mode === 'rest' ? STANDING : move.view;
    if (!cut && next && this.climb?.action === next) return this.climbOn(view);
    const up = UP_THERE.find((p) => this.holds(p));
    const comesDown = !cut && (!!this.climb || (!!up && passesTheFloor(up, to)));
    this.afterwards = comesDown ? view : null;
    if (!comesDown) this.aim(view, cut);
    if (cut) {
      const hold = to === 'stand' ? idle : await this.action(this.files.poses[to]);
      if (mine !== this.ticket) return;
      this.mixer.stopAllAction();
      this.now = null;
      this.travel?.end();
      this.travel = null;
      this.climb?.end();
      this.climb = null;
      this.pose = to;
      if (next) this.perform(move, next, 0);
      else if (to === 'stand') this.play(idle, 0);
      else this.play(hold, 0, { at: hold.getClip().duration, rate: 0 });
      this.equip(9);
      this.mixer.update(0);
      this.settled = true;
      this.draw();
      this.host?.classList.add('is-live');
      return;
    }

    if (this.climb) await this.comeDown(this.climb);
    if (!(await this.getTo(to, mine))) return;
    if (next) this.perform(move, next, move.fade ?? FADE);
    else if (to === 'stand') this.play(idle, 0.45);
    else {
      // Already there, or just arrived: wait in the last frame of the movement that led here.
      const hold = await this.action(this.files.poses[to]);
      if (mine === this.ticket) this.play(hold, FADE, { at: hold.getClip().duration, rate: 0 });
    }
  }

  private perform(move: MoveInfo, action: AnimationAction, fade: number) {
    this.play(action, fade);
    if (!move.unwind) return;
    let end = () => {};
    const done = new Promise<void>((resolve) => (end = resolve));
    this.climb = { action, leaving: false, exits: exits(move.unwind, action.getClip().duration), exit: 0, gear: move.gear ?? [], done, end };
  }

  /** Back to where he started, forward or backward, whichever is shorter. */
  private comeDown(climb: Climb): Promise<void> {
    const { action, exits } = climb;
    if (!climb.leaving) {
      climb.leaving = true;
      const away = (t: number) => Math.abs(t - action.time);
      climb.exit = exits.reduce((a, b) => (away(b) < away(a) ? b : a));
      action.setLoop(LoopOnce, 1);
      action.clampWhenFinished = true;
      action.setEffectiveTimeScale((climb.exit > action.time ? 1 : -1) * (exits.length > 2 ? UNWIND_NEAR : UNWIND));
    }
    return climb.done;
  }

  /** At the start or the end of the movement the mixer reports that he is there; in between it doesn't. */
  private getOut() {
    const { climb } = this;
    if (!climb?.leaving) return;
    const { action, exit } = climb;
    if ((action.time - exit) * action.getEffectiveTimeScale() < 0) return;
    action.time = exit;
    action.paused = true;
    this.arrive(action);
  }

  /** He was coming down, or about to, but is asked to carry on. */
  private climbOn(view: MoveInfo['view']) {
    const { action } = this.climb!;
    this.climb!.leaving = false;
    this.afterwards = null;
    this.aim(view, false);
    action.setLoop(LoopRepeat, Infinity);
    action.clampWhenFinished = false;
    action.setEffectiveTimeScale(1);
  }

  /** Fetch an exercise's movement before it's needed. */
  prepare(move: MoveInfo) {
    this.action(move.file).catch(() => {});
    if (move.gear?.includes('weighted-vest')) this.tailor().catch(() => {});
  }

  /** Fetch the weighted vest and hang it on his bones. */
  private tailor(): Promise<void> {
    this.vest ??= gltf(this.files.vest)
      .then(({ scene }) => {
        scene.traverse((o) => {
          if (!(o instanceof SkinnedMesh)) return;
          const bones = o.skeleton.bones.map((b) => this.man.getObjectByName(b.name) as Bone);
          const skeleton = new Skeleton(bones, o.skeleton.boneInverses);
          o.bind(skeleton, o.bindMatrix);
          o.frustumCulled = false;
          this.skeletons.add(skeleton);
          this.gear['weighted-vest'].take(o);
        });
        this.man.add(this.gear['weighted-vest'].group);
      })
      .catch((error) => {
        this.vest = null; // try again next time
        throw error;
      });
    return this.vest;
  }

  set paused(paused: boolean) {
    this.isPaused = paused;
  }

  private action(file: string): Promise<AnimationAction> {
    let action = this.actions.get(file);
    if (!action) {
      action = gltf(file).then((g) => this.mixer.clipAction(g.animations[0]));
      action.catch(() => this.actions.delete(file)); // try again next time
      this.actions.set(file, action);
    }
    return action;
  }

  /** Blend into a movement. `once` stops in its last frame instead of repeating; rate 0 waits in one frame. */
  private play(action: AnimationAction, fade: number, options: { at?: number; rate?: number; once?: boolean } = {}) {
    const { at = 0, rate = 1 } = options;
    const once = options.once ?? rate !== 1;
    if (action === this.now) {
      if (once) return; // already waiting there
      if (action.getEffectiveTimeScale() === rate) return; // already performing it
    }
    action.reset();
    action.time = at;
    action.enabled = true;
    action.setEffectiveTimeScale(rate).setEffectiveWeight(1);
    action.setLoop(once ? LoopOnce : LoopRepeat, Infinity);
    action.clampWhenFinished = once;
    action.play();
    if (this.now && this.now !== action) {
      if (fade) action.crossFadeFrom(this.now, fade, false);
      else this.now.stop();
    }
    this.now = action;
  }

  /** Walk from position to position, one movement at a time. A change of mind halfway turns the movement around. */
  private async getTo(goal: Pose, mine: number): Promise<boolean> {
    for (;;) {
      if (mine !== this.ticket) return false;
      if (this.travel) {
        const t = this.travel;
        const to = route(t.near, goal).length < route(t.far, goal).length ? t.near : t.far;
        if (t.to !== to) {
          t.to = to;
          t.action.setEffectiveTimeScale(to === t.far ? 1 : -1.15);
        }
      } else {
        if (this.pose === goal) return true;
        const next = route(this.pose, goal)[1];
        const far = POSES[next].after === this.pose ? next : this.pose;
        const action = await this.action(this.files.poses[far]);
        if (mine !== this.ticket) return false;
        if (this.travel) continue;
        const into = next === far;
        // Coming out of a position he is waiting in: the same movement, now played backward.
        if (action === this.now) this.now = null;
        this.play(action, 0.32, { at: into ? 0 : action.getClip().duration, rate: into ? 1 : -1.15, once: true });
        let end = () => {};
        const done = new Promise<void>((resolve) => (end = resolve));
        this.travel = { near: POSES[far].after!, far, to: next, action, done, end };
      }
      await this.travel!.done;
    }
  }

  private arrive(action: AnimationAction) {
    if (this.climb?.action === action) {
      const { end } = this.climb;
      this.climb = null;
      if (!UP_THERE.includes(this.pose) || !passesTheFloor(this.pose, this.bound())) this.lookAhead();
      end();
      return;
    }
    const t = this.travel;
    if (!t || t.action !== action) return;
    this.pose = t.to;
    this.travel = null;
    if (!UP_THERE.includes(this.pose)) this.lookAhead();
    t.end();
  }

  /** The position he is on his way to, or already in. */
  private bound(): Pose {
    const { task } = this;
    return !task || task.mode === 'rest' ? 'stand' : task.move.from;
  }

  private lookAhead() {
    if (this.afterwards) this.aim(this.afterwards, false);
    this.afterwards = null;
  }

  /** True while he is in a position, or on his way into or out of it. */
  private holds(pose: Pose): boolean {
    return this.pose === pose || this.travel?.far === pose;
  }

  /**
   * Fade his equipment in and out. It stays until he has let go of it, and what stands on the floor
   * where he may be lying waits until he is out of the way.
   */
  private equip(dt: number): boolean {
    const { travel, pose } = this;
    const gear = (this.task && this.task.mode !== 'rest' && this.task.move.gear) || [];
    const at = travel ? [travel.near, travel.far] : [pose];
    const wanted = (name: GearName | 'strap'): boolean => {
      switch (name) {
        case 'pull-up-bar':
          return gear.includes(name) || HANGING.some((p) => this.holds(p));
        case 'weighted-vest':
          return gear.includes(name);
        case 'strap': // once his feet are where it can go around them
          return gear.includes('band') && at.every((p) => (SITTING.includes(p) ? SITTING.includes(this.bound()) : p === this.bound()));
        case 'back-band': // once his hands are down, to hold its ends
          return gear.includes(name) && at.every((p) => p === 'diamond-plank' || p === 'incline-diamond' || p === 'box-tricep');
        case 'dumbbell': // from the moment his hands come together
          return this.inHand('seated-hold', 0.78);
        case 'dumbbell-ends':
          return this.inHand('twist-hold', 0.74) || this.inHand('split-goblet', 0.4) || this.inHand('boat-weight', 0.85);
        case 'dumbbell-upright':
          return this.inHand('stand-goblet', 0.55) || this.inHand('crab-goblet', -1); // from the one into the other he keeps it
        case 'dumbbells':
          return this.inHand('split-dumbbells', 0.1) || this.inHand('stand-dumbbells', 0.3) || this.inHand('sit-dumbbells', 0.52) || this.inHand('bench-dumbbells', 0.39);
        case 'barbell':
          return this.inHand('split-barbell', 0.39) || this.inHand('stand-barbell', 0.8);
        case 'foot-band': // once his hands are on their way up with its ends
          return this.inHand('stand-band', 0.62);
        case 'side-band':
          return this.inHand('side-band', 0.5);
        case 'hand-band':
          return this.inHand('prone-band', 0.5);
        case 'press-bar':
          return this.inHand('bench-barbell', 0.88);
      }
      const { used, waits } = PLACES[name]!;
      return !!this.climb?.gear.includes(name as GearName) || used.some((p) => this.holds(p)) || (gear.includes(name) && at.every((p) => waits.includes(p)));
    };
    for (const [name, hold] of HELD_UP) this.gear[name].worn = !travel && pose === hold;
    let changing = false;
    for (const name of Object.keys(this.gear) as (GearName | 'strap')[]) changing = this.gear[name].update(wanted(name), dt) || changing;
    return changing;
  }

  /** Whether his hands are on what he holds in this position; from: the part of the way there after which they are. */
  private inHand(hold: Pose, from: number): boolean {
    const { travel, pose } = this;
    return travel ? travel.far === hold && travel.action.time > from * travel.action.getClip().duration : pose === hold;
  }

  // ---------- drawing ----------

  start() {
    if (this.frame) return;
    this.last = 0;
    this.stale = true;
    this.frame = requestAnimationFrame(this.tick);
  }

  stop() {
    cancelAnimationFrame(this.frame);
    this.frame = 0;
  }

  private tick = (ms: number) => {
    this.frame = requestAnimationFrame(this.tick);
    const dt = this.last ? Math.min((ms - this.last) / 1000, 0.1) : 0;
    this.last = ms;
    if (!this.settled) return;
    this.advance(dt || 0.016);
    if (dt) this.keepPace(dt);
  };

  /** One step in time, drawn when anything changed. */
  private advance(dt: number) {
    if (!this.isPaused) {
      this.mixer.update(dt);
      this.getOut();
    }
    const equipping = this.equip(dt);
    const panning = this.pan(dt);
    if (this.isPaused && !equipping && !panning && !this.stale) return;
    this.draw();
    if (!this.host?.classList.contains('is-live')) this.host?.classList.add('is-live');
  }

  private draw() {
    this.stale = false;
    this.placeCamera();
    this.scene.updateMatrixWorld();
    for (const s of this.skeletons) s.update(); // so his shadow is never a frame behind
    for (const g of Object.values(this.gear)) if (g.group.visible) g.follow?.();
    this.gather();
    this.floor.update(this.renderer);
    this.renderer.render(this.scene, this.camera);
  }

  private gather() {
    if (!this.clothes) return;
    const [pelvis, ...legs] = this.hips;
    const down = this.v[0].set(0, -1, 0).transformDirection(pelvis.matrixWorld);
    const bend = (hip: Object3D, knee: Object3D) =>
      MathUtils.radToDeg(this.v[1].setFromMatrixPosition(knee.matrixWorld).sub(this.v[2].setFromMatrixPosition(hip.matrixWorld)).angleTo(down));
    const least = Math.min(bend(legs[0], legs[1]), bend(legs[2], legs[3]));
    this.clothes.morphTargetInfluences![0] = MathUtils.smoothstep(least, ...TUCK);
  }

  private fit() {
    const w = this.host?.clientWidth ?? 0;
    const h = this.host?.clientHeight ?? 0;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    if (this.now && this.host?.classList.contains('is-live')) this.draw(); // resizing clears the canvas
    this.stale = true;
  }

  private aim(view: MoveInfo['view'], cut: boolean) {
    this.goal = { ...view, lift: view.y < 0.6 ? 13 : 9 };
    if (cut) this.seen = { ...this.goal };
    this.aimSun(view.h > 2.2);
  }

  /** The area that gets a cast shadow: larger for jumps and the pull-up bar. */
  private aimSun(tall: boolean) {
    const reach = tall ? 2.15 : 1.7;
    const area = this.sun.shadow.camera;
    if (area.right === reach) return;
    Object.assign(area, { left: -reach, right: reach, top: reach, bottom: -reach });
    area.updateProjectionMatrix();
    this.sun.position.set(-2.1, tall ? 3.85 : 3.3, 2.7);
    this.sun.target.position.set(0.3, tall ? 0.85 : 0.3, 0);
  }

  /** What the camera should show now. On his way from one position to another that includes his head and feet, also when he stands up in between. */
  private framing() {
    const { goal, travel } = this;
    const bound = this.bound();
    if (!travel && this.pose === bound) return goal;
    const upright = travel ? travel.to === 'stand' : this.pose === 'stand';
    const need = upright ? 1.87 : this.v[0].setFromMatrixPosition(this.skull.matrixWorld).y + 0.22;
    const feet = this.ends.slice(1).map((b) => this.v[0].setFromMatrixPosition(b.matrixWorld).y);
    const low = Math.min(...feet.map((y) => y - 0.18), goal.y - goal.h / 2);
    const top = Math.max(need, goal.y + goal.h / 2);
    const along = this.ends.map((b) => this.v[0].setFromMatrixPosition(b.matrixWorld).x);
    const [first, last] = [Math.min(...along) - 0.2, Math.max(...along) + 0.2];
    // Aside only as far as needed; toward the middle of him when he is longer than the picture is wide.
    const [least, most] = [last - goal.w / 2, first + goal.w / 2];
    const x = least > most ? (first + last) / 2 : MathUtils.clamp(goal.x, least, most);
    return { ...goal, x, y: (top + low) / 2, h: top - low };
  }

  /** Glide toward what the camera should show; returns true while it moves. */
  private pan(dt: number): boolean {
    const k = calm() ? 1 : 1 - Math.exp(-dt * 3.6);
    const goal = this.framing();
    let moving = false;
    for (const key of ['x', 'y', 'w', 'h', 'turn', 'lift'] as const) {
      const gap = goal[key] - this.seen[key];
      if (Math.abs(gap) < 0.0005) continue;
      this.seen[key] += gap * k;
      moving = true;
    }
    return moving;
  }

  private placeCamera() {
    const { x, y, w, h, turn, lift } = this.seen;
    const around = MathUtils.degToRad(turn + this.turned);
    const up = MathUtils.degToRad(lift);
    // Seen from the front he takes less width than from the side.
    const width = w * (0.45 + 0.55 * Math.abs(Math.cos(around)));
    const half = Math.tan(MathUtils.degToRad(this.camera.fov / 2));
    const away = Math.max(h / 2 / half, width / 2 / half / this.camera.aspect) * 1.03 + 0.35;
    this.camera.position.set(
      x + Math.sin(around) * Math.cos(up) * away,
      y + Math.sin(up) * away,
      Math.cos(around) * Math.cos(up) * away,
    );
    this.camera.lookAt(x, y, 0);
  }

  /** An older phone that can't keep up gets a slightly softer picture instead of a stutter. */
  private keepPace(dt: number) {
    const p = this.pace;
    p.frames++;
    p.seconds += dt;
    if (p.seconds < 1) return;
    // Low Power Mode holds every page at 30 frames per second, which isn't slowness.
    p.slow = p.frames / p.seconds < 26 ? p.slow + 1 : 0;
    p.frames = p.seconds = 0;
    if (p.slow < 3 || this.ratio <= 1) return;
    p.slow = 0;
    this.ratio = Math.max(1, this.ratio - 0.5);
    this.renderer.setPixelRatio(this.ratio);
    this.fit();
  }

  private surroundings() {
    const maker = new PMREMGenerator(this.renderer);
    this.scene.environment = maker.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environmentIntensity = 0.52;
    maker.dispose();
  }

  /** Drag sideways to see him from another side. Up and down stay free for scrolling and closing sheets. */
  private turnByDragging() {
    const { canvas } = this;
    let id: number | null = null;
    let from = { x: 0, y: 0 };
    let turning = false;
    canvas.addEventListener('pointerdown', (e) => {
      if (id !== null || e.button !== 0) return;
      id = e.pointerId;
      from = { x: e.clientX, y: e.clientY };
      turning = false;
    });
    canvas.addEventListener('pointermove', (e) => {
      if (e.pointerId !== id) return;
      const dx = e.clientX - from.x;
      if (!turning) {
        if (Math.abs(e.clientY - from.y) > 8 && Math.abs(e.clientY - from.y) > Math.abs(dx)) id = null;
        else if (Math.abs(dx) > 6) {
          turning = true;
          canvas.setPointerCapture(e.pointerId);
        }
        if (!turning) return;
      }
      e.stopPropagation(); // the sheet he stands in doesn't follow the finger
      from.x = e.clientX;
      this.turned -= dx * 0.45 * (this.task?.mirror ? -1 : 1);
      this.stale = true;
    });
    const end = (e: PointerEvent) => {
      if (e.pointerId === id) id = null;
    };
    canvas.addEventListener('pointerup', end);
    canvas.addEventListener('pointercancel', end);
  }

  // ---------- for the tools ----------

  /** Draws one moment of an exercise and returns it as a PNG address (tools/athlete/stills.mjs). */
  async still(move: MoveInfo, second: number): Promise<string> {
    this.stop();
    this.task = null;
    await this.show({ move, mode: 'perform', mirror: false });
    this.mixer.setTime(second);
    this.draw();
    this.draw(); // the soft shadow of a band is one picture behind
    return this.canvas.toDataURL('image/png');
  }
}

async function gltf(url: string) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url}: ${res.status}`);
  return loader.parseAsync(await res.arrayBuffer(), '');
}

async function picture(url: string) {
  const texture = await new TextureLoader().loadAsync(url);
  texture.flipY = false;
  texture.anisotropy = 4;
  return texture;
}

/**
 * The lower shirt hangs over the shorts. Where the two nearly touch, the shirt is drawn a little
 * closer, so its hem stays clean. The model marks those points in the alpha of its vertex colors.
 * Whatever hangs lower than the floor lies flat on it, as when he is on his back.
 */
function hemFirst(m: Material) {
  m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace(
      '#include <project_vertex>',
      `#include <project_vertex>
      { vec4 w = modelMatrix * vec4(transformed, 1.); if (w.y < .0015) { w.y = .0015 + .02 * w.y; mvPosition = viewMatrix * w; gl_Position = projectionMatrix * mvPosition; } }
      #ifdef USE_COLOR_ALPHA
      { vec4 q = projectionMatrix * vec4(mvPosition.xy, mvPosition.z + (1. - color.a) * .026, 1.); gl_Position.z = q.z / q.w * gl_Position.w; }
      #endif`,
    );
  };
}
