import {
  BoxGeometry,
  BufferAttribute,
  BufferGeometry,
  CylinderGeometry,
  ExtrudeGeometry,
  Group,
  LatheGeometry,
  Matrix4,
  Mesh,
  MeshStandardMaterial,
  Shape,
  SphereGeometry,
  TorusGeometry,
  Vector2,
  Vector3,
  type Object3D,
} from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

/**
 * His equipment, built from simple shapes and faded in when an exercise needs it.
 * Positions are in meters and match where his hands close and his feet land (BAR, PX, PY, PZ, DX, DY, DZ and WALL in
 * tools/athlete/lib/moves.py; BX, BH, SH, FX, FAR and BOX in moves2.py; LB, RB and BOXX in moves3.py; WX in moves5.py;
 * the split squats in moves6.py stand at the same bench and box).
 */
export class Gear {
  readonly group = new Group();
  /** For something that moves with him: called before each picture in which it shows. */
  follow?: () => void;
  private shown = 0;
  private materials = new Set<MeshStandardMaterial>();

  constructor(build?: (add: Add) => void) {
    build?.((geometry, material, x, y, z, along) => {
      const mesh = new Mesh(geometry, material);
      mesh.position.set(x, y, z);
      if (along === 'z') mesh.rotation.x = Math.PI / 2;
      if (along === 'x') mesh.rotation.z = Math.PI / 2;
      this.take(mesh);
      return mesh;
    });
    this.group.visible = false;
  }

  /** Add a finished object to it. */
  take(mesh: Mesh) {
    const m = mesh.material as MeshStandardMaterial;
    mesh.castShadow = mesh.receiveShadow = true;
    m.transparent = this.shown < 1;
    m.opacity = this.shown;
    this.materials.add(m);
    this.group.add(mesh);
  }

  /** Fade in or out over about a third of a second; returns true while it changes. */
  update(want: boolean, dt: number): boolean {
    const before = this.shown;
    this.shown = Math.min(1, Math.max(0, before + ((want ? 1 : -1) * dt) / 0.35));
    if (this.shown === before) return false;
    this.group.visible = this.shown > 0.01;
    for (const m of this.materials) {
      m.opacity = this.shown;
      const transparent = this.shown < 1;
      if (m.transparent !== transparent) {
        m.transparent = transparent;
        m.needsUpdate = true;
      }
    }
    for (const mesh of this.group.children) mesh.castShadow = this.shown > 0.5;
    return true;
  }
}

type Add = (g: BufferGeometry, m: MeshStandardMaterial, x: number, y: number, z: number, along?: 'x' | 'z') => Mesh;

const material = (color: string, roughness: number, metalness = 0) =>
  new MeshStandardMaterial({ color, roughness, metalness, transparent: true, opacity: 0 });
const tube = (radius: number, length: number) => new CylinderGeometry(radius, radius, length, 28);

export const pullUpBar = () =>
  new Gear((add) => {
    const steel = material('#1b1b1b', 0.42, 0.35);
    const x = 0.245;
    const y = 2.215;
    const half = 0.78;
    add(tube(0.016, half * 2), steel, x, y, 0, 'z');
    for (const s of [-1, 1]) {
      add(tube(0.034, 2.33), steel, x, 1.165, s * half);
      add(new SphereGeometry(0.034, 20, 10, 0, Math.PI * 2, 0, 1.6), steel, x, 2.33, s * half);
      add(tube(0.027, 0.05), steel, x, y, s * (half - 0.045), 'z');
      add(new BoxGeometry(0.86, 0.045, 0.075), steel, x, 0.021, s * half);
    }
  });

/** A bar at the height of his waist, for leaning back from. */
const lowBarAt = (x: number) =>
  new Gear((add) => {
    const steel = material('#1b1b1b', 0.42, 0.35);
    const y = 1.1;
    const half = 0.86;
    const top = y + 0.13;
    add(tube(0.016, half * 2), steel, x, y, 0, 'z');
    for (const s of [-1, 1]) {
      add(tube(0.034, top), steel, x, top / 2, s * half);
      add(new SphereGeometry(0.034, 20, 10, 0, Math.PI * 2, 0, 1.6), steel, x, top, s * half);
      add(tube(0.027, 0.05), steel, x, y, s * (half - 0.045), 'z');
      add(new BoxGeometry(0.62, 0.04, 0.075), steel, x, 0.019, s * half);
    }
  });
/** In front of him. */
export const lowBar = () => lowBarAt(-0.1);
/** Behind his back. */
export const backBar = () => lowBarAt(0.5);

export const parallettes = () =>
  new Gear((add) => {
    const wood = material('#6e6e6e', 0.6);
    const rubber = material('#262626', 0.75);
    const depth = 0.026;
    const outline = [[-0.078, 0], [0.078, 0], [0.078, 0.022], [0.036, 0.176], [-0.036, 0.176], [-0.078, 0.022]];
    const end = new ExtrudeGeometry(new Shape(outline.map(([a, b]) => new Vector2(a, b))), {
      depth,
      bevelEnabled: true,
      bevelSize: 0.003,
      bevelThickness: 0.003,
      bevelSegments: 2,
    }).rotateY(Math.PI / 2);
    for (const s of [-1, 1]) {
      add(tube(0.019, 0.44), wood, 0.215, 0.15, s * 0.27, 'x');
      for (const q of [-1, 1]) add(end, rubber, 0.215 + q * 0.222 - depth / 2, -0.001, s * 0.27);
    }
  });

export const dipBars = () =>
  new Gear((add) => {
    const steel = material('#1b1b1b', 0.42, 0.35);
    const x = 0.25;
    const top = 1.2;
    const half = 0.56;
    const bend = 0.12;
    const r = 0.019;
    const corner = () => new TorusGeometry(bend, r, 14, 14, Math.PI / 2);
    for (const s of [-1, 1]) {
      const z = s * 0.31;
      add(tube(r, 2 * (half - bend)), steel, x, top, z, 'x');
      add(corner(), steel, x + half - bend, top - bend, z);
      add(corner().rotateZ(Math.PI / 2), steel, x - half + bend, top - bend, z);
      for (const q of [-1, 1]) add(tube(r, top - bend), steel, x + q * half, (top - bend) / 2, z);
    }
    for (const q of [-1, 1]) add(new BoxGeometry(0.06, 0.035, 0.9), steel, x + q * half, 0.017, 0);
  });

/** A piece of wall behind him, its front at x. */
const wallAt = (x: number, height: number) =>
  new Gear((add) => {
    add(new BoxGeometry(0.1, height, 1.7), material('#8c8c8c', 0.95), x + 0.053, height / 2, 0);
    add(new BoxGeometry(0.006, height, 1.7), material('#cfcfcf', 0.95), x + 0.003, height / 2, 0);
  });
/** For walking his feet up. */
export const wall = () => wallAt(1.4, 2.35);
/** Close behind him, for sitting against. */
export const backWall = () => wallAt(0.69, 1.9);

/** A flat bench standing across, its middle at x. */
const benchAt = (x: number) =>
  new Gear((add) => {
    const cushion = material('#232323', 0.58);
    const steel = material('#161616', 0.42, 0.35);
    add(new RoundedBoxGeometry(0.3, 0.085, 1.12, 4, 0.022), cushion, x, 0.4075, 0);
    add(new BoxGeometry(0.05, 0.05, 0.86), steel, x, 0.34, 0);
    for (const s of [-1, 1]) {
      add(new BoxGeometry(0.055, 0.33, 0.055), steel, x, 0.175, s * 0.37);
      add(new RoundedBoxGeometry(0.4, 0.045, 0.07, 2, 0.01), steel, x, 0.0215, s * 0.37);
    }
  });
/** Behind him, for his hands. */
export const bench = () => benchAt(0.87);
/** In front of him, for his heels. */
export const footBench = () => benchAt(-0.485);
/** Further back, for his toes while his hands are on the floor. */
export const farBench = () => benchAt(1.08);

export const stool = () =>
  new Gear((add) => {
    const seat = material('#232323', 0.5);
    const steel = material('#8a8a8a', 0.35, 0.6);
    const x = 0.9;
    add(new RoundedBoxGeometry(0.36, 0.045, 0.46, 4, 0.018), seat, x, 0.5775, 0);
    for (const p of [-1, 1])
      for (const s of [-1, 1]) {
        const leg = add(tube(0.011, 0.565), steel, x + p * 0.165, 0.28, s * 0.21);
        leg.rotation.set(s * -0.07, 0, p * 0.07);
      }
    for (const s of [-1, 1]) add(tube(0.008, 0.34), steel, x, 0.2, s * 0.215, 'x');
    for (const p of [-1, 1]) add(tube(0.008, 0.43), steel, x + p * 0.17, 0.2, 0, 'z');
  });

/** A wooden jump box, its middle at x. */
const boxAt = (x: number) =>
  new Gear((add) => {
    const wood = material('#8f8f8f', 0.82);
    const hole = material('#1c1c1c', 0.9);
    add(new RoundedBoxGeometry(0.55, 0.5, 0.76, 2, 0.006), wood, x, 0.25, 0);
    for (const s of [-1, 1]) add(new RoundedBoxGeometry(0.12, 0.036, 0.004, 3, 0.0018), hole, x, 0.35, s * 0.3795);
  });

/** Behind him, for his toes. */
export const box = () => boxAt(0.935);
/** In front of him, for his heels while he hangs from the low bar. */
export const footBox = () => boxAt(-1.345);

type Triple = readonly [number, number, number];
/** Where a dumbbell is in his hand, seen from the wrist: its middle, which way it points, and a direction across it. */
const HELD: Record<'chest' | 'ends' | 'upright' | 'left' | 'right', { at: Triple; along: Triple; aside: Triple }> = {
  /** Upright at his chest, on his left hand; the right one closes on its other side (DB in tools/athlete/lib/moves2.py). */
  chest: { at: [-0.0188, -0.0747, 0.0528], along: [0.6627, -0.7483, -0.0304], aside: [-0.7484, -0.6632, 0.0078] },
  /** Crosswise in front of him, his left hand on one end and the right one on the other (END in moves4.py). */
  ends: { at: [-0.0664, -0.1204, 0.0564], along: [0.7484, 0.6632, -0.0078], aside: [0.6627, -0.7483, -0.0304] },
  /** Upright in front of his chest, both hands around its upper end (UPR in moves10.py). */
  upright: { at: [-0.0479, -0.0743, -0.0069], along: [0.4502, -0.2552, 0.8557], aside: [0.5768, -0.6484, -0.4969] },
  /** Hanging from a closed hand at his side (_hanging in moves6.py). */
  left: { at: [0.0086, -0.0573, 0.0587], along: [0.5062, -0.5788, -0.6393], aside: [0.7527, 0.6584, 0] },
  right: { at: [-0.0086, -0.0573, 0.0587], along: [0.5062, 0.5788, 0.6393], aside: [0.7527, -0.6584, 0] },
};

export const dumbbell = (hand: Object3D, held: keyof typeof HELD = 'chest') => {
  const gear = new Gear((add) => {
    const iron = material('#2b2b2b', 0.5, 0.2);
    iron.flatShading = true;
    const steel = material('#9a9a9a', 0.35, 0.7);
    add(tube(0.015, 0.14), steel, 0, 0, 0);
    for (const s of [-1, 1]) {
      add(new CylinderGeometry(0.054, 0.054, 0.05, 6), iron, 0, s * 0.085, 0);
      add(new CylinderGeometry(0.054, 0.044, 0.012, 6).scale(1, -s, 1), iron, 0, s * 0.116, 0);
    }
  });
  const { at, along, aside } = HELD[held];
  const x = new Vector3(...aside).normalize();
  const y = new Vector3(...along).normalize();
  gear.group.setRotationFromMatrix(new Matrix4().makeBasis(x, y, new Vector3().crossVectors(x, y)));
  gear.group.position.set(...at);
  hand.add(gear.group);
  return gear;
};

/** Two things that come and go together. */
class Pair extends Gear {
  constructor(private one: Gear, private other: Gear) {
    super();
  }
  override update(want: boolean, dt: number): boolean {
    const changed = this.one.update(want, dt);
    this.other.update(want, dt);
    this.group.visible = this.one.group.visible;
    return changed;
  }
}

/** One in each hand. */
export const dumbbells = (left: Object3D, right: Object3D): Gear => new Pair(dumbbell(left, 'left'), dumbbell(right, 'right'));

/** Across the top of his back, seen from the upper spine: BARB in moves6.py. */
export const barbell = (back: Object3D) => {
  const gear = new Gear((add) => {
    const steel = material('#8f8f8f', 0.32, 0.75);
    const rubber = material('#1d1d1d', 0.72);
    const hub = material('#6d6d6d', 0.4, 0.6);
    add(tube(0.014, 1.12), steel, 0, 0, 0, 'x');
    const profile = [
      [0.026, -0.024], [0.185, -0.018], [0.192, -0.027], [0.216, -0.027], [0.225, -0.018],
      [0.225, 0.018], [0.216, 0.027], [0.192, 0.027], [0.185, 0.018], [0.026, 0.024],
    ].map(([r, y]) => new Vector2(r, y));
    for (const s of [-1, 1]) {
      add(tube(0.025, 0.36), steel, s * 0.73, 0, 0, 'x');
      add(tube(0.036, 0.022), steel, s * 0.558, 0, 0, 'x');
      add(new LatheGeometry(profile, 48), rubber, s * 0.6, 0, 0, 'x');
      add(tube(0.05, 0.052), hub, s * 0.6, 0, 0, 'x');
      add(tube(0.034, 0.03), rubber, s * 0.645, 0, 0, 'x');
    }
  });
  gear.group.position.set(0, 0.1626, -0.0283);
  back.add(gear.group);
  return gear;
};

const POST = { x: -0.86, radius: 0.036, tie: 0.085 };
/** What the band is tied to. */
export const post = () =>
  new Gear((add) => {
    const steel = material('#1b1b1b', 0.42, 0.35);
    add(tube(POST.radius, 1.3), steel, POST.x, 0.65, 0);
    add(new SphereGeometry(POST.radius, 20, 10, 0, Math.PI * 2, 0, 1.6), steel, POST.x, 1.3, 0);
    add(new RoundedBoxGeometry(0.36, 0.03, 0.36, 2, 0.006), steel, POST.x, 0.0145, 0);
  });

/** Around the post and over both insteps; it stretches as his feet move. */
export const band = (left: Object3D, right: Object3D) => {
  // Up one shoe from the outer edge of its sole and across the laces, seen from the ankle: outward, up.
  const over = [[0.069, -0.08], [0.068, -0.052], [0.06, -0.024], [0.049, 0.004], [0.036, 0.034], [0.016, 0.052], [-0.022, 0.048]];
  const ahead = 0.052;
  const half = 0.012;
  const thick = 0.0022;
  const strand = 6;
  const around = 7;
  const n = 2 * over.length + 2 * strand + around;
  const spots = Array.from({ length: n }, () => ({ p: new Vector3(), out: new Vector3(), wide: new Vector3() }));

  // Four sides, each with its own corners so its edges stay sharp.
  const geometry = new BufferGeometry();
  const position = new BufferAttribute(new Float32Array(n * 8 * 3), 3);
  const normal = new BufferAttribute(new Float32Array(n * 8 * 3), 3);
  geometry.setAttribute('position', position);
  geometry.setAttribute('normal', normal);
  const index: number[] = [];
  for (let i = 0; i < n; i++)
    for (let side = 0; side < 4; side++) {
      const a = i * 8 + side * 2;
      const b = ((i + 1) % n) * 8 + side * 2;
      index.push(a, a + 1, b, b, a + 1, b + 1);
    }
  geometry.setIndex(index);

  const gear = new Gear((add) => {
    const rubber = material('#171717', 0.6);
    rubber.side = 2;
    add(geometry, rubber, 0, 0, 0).frustumCulled = false;
  });
  const v = new Vector3();
  const up = new Vector3(0, 1, 0);
  gear.follow = () => {
    let i = 0;
    const foot = (bone: Object3D, s: number, reverse: boolean) => {
      const list = reverse ? [...over].reverse() : over;
      for (const [x, y] of list) {
        const spot = spots[i++];
        bone.localToWorld(spot.p.set(s * x, y, ahead));
        spot.out.set(s * (x - 0.008), y + 0.03, 0).transformDirection(bone.matrixWorld);
        spot.wide.set(0, 0, 1).transformDirection(bone.matrixWorld);
      }
    };
    foot(left, 1, false);
    foot(right, -1, true);
    const loop = 2 * over.length;
    const away = (s: number, k: number) => {
      // s: which side of the post, k: 0 at his foot, 1 at the post
      const spot = spots[i++];
      const from = s > 0 ? spots[0] : spots[loop - 1];
      v.set(POST.x + 0.01, POST.tie, s * (POST.radius + 0.004));
      spot.p.lerpVectors(from.p, v, k);
      spot.out.copy(from.out).lerp(v.set(0, 0, s), k).normalize();
      spot.wide.copy(from.wide).lerp(up, k).normalize();
    };
    for (let k = 1; k <= strand; k++) away(-1, k / strand);
    for (let k = 1; k <= around; k++) {
      const spot = spots[i++];
      const a = Math.PI * (k / (around + 1)) + Math.PI / 2;
      spot.out.set(Math.cos(a), 0, -Math.sin(a));
      spot.p.set(POST.x, POST.tie, 0).addScaledVector(spot.out, POST.radius + 0.004);
      spot.wide.copy(up);
    }
    for (let k = strand; k >= 1; k--) away(1, k / strand);
    for (let q = 0; q < n; q++) {
      const { p, out, wide } = spots[q];
      const corner = (o: number, w: number) => v.copy(p).addScaledVector(out, o * thick).addScaledVector(wide, w * half);
      const put = (at: number, o: number, w: number, nx: Vector3, sign: number) => {
        corner(o, w);
        position.setXYZ(q * 8 + at, v.x, v.y, v.z);
        normal.setXYZ(q * 8 + at, nx.x * sign, nx.y * sign, nx.z * sign);
      };
      put(0, 1, -1, out, 1);
      put(1, 1, 1, out, 1);
      put(2, 1, 1, wide, 1);
      put(3, -1, 1, wide, 1);
      put(4, -1, 1, out, -1);
      put(5, -1, -1, out, -1);
      put(6, -1, -1, wide, -1);
      put(7, 1, -1, wide, -1);
    }
    position.needsUpdate = normal.needsUpdate = true;
  };
  return gear;
};
