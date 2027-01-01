import {
  BoxGeometry,
  BufferAttribute,
  BufferGeometry,
  CylinderGeometry,
  ExtrudeGeometry,
  Group,
  LatheGeometry,
  MathUtils,
  Matrix4,
  Mesh,
  MeshStandardMaterial,
  Quaternion,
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
 * the split squats in moves6.py stand at the same bench and box; HB in moves11.py; SAT and PO in moves12.py; TXB in moves19.py;
 * HUP and HPO in moves23.py).
 */
export class Gear {
  readonly group = new Group();
  /** For something that moves with him: called before each picture in which it shows. */
  follow?: () => void;
  /** What hangs free until he is in it: true once he is. */
  worn = false;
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

/** The same bar turned: it runs from in front of him to behind him, so he hangs along it. */
export const commandoBar = () => {
  const gear = pullUpBar();
  gear.group.rotation.y = Math.PI / 2;
  gear.group.position.set(0.245, 0, 0.245);
  return gear;
};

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

/** A flat bench standing across, its middle at x, its cushion this high. */
const benchAt = (x: number, top = 0.45) =>
  new Gear((add) => {
    const cushion = material('#232323', 0.58);
    const steel = material('#161616', 0.42, 0.35);
    add(new RoundedBoxGeometry(0.3, 0.085, 1.12, 4, 0.022), cushion, x, top - 0.0425, 0);
    add(new BoxGeometry(0.05, 0.05, 0.86), steel, x, top - 0.11, 0);
    for (const s of [-1, 1]) {
      add(new BoxGeometry(0.055, top - 0.12, 0.055), steel, x, top / 2 - 0.05, s * 0.37);
      add(new RoundedBoxGeometry(0.4, 0.045, 0.07, 2, 0.01), steel, x, 0.0215, s * 0.37);
    }
  });
/** Behind him, for his hands. */
export const bench = () => benchAt(0.87);
/** In front of him, for his heels. */
export const footBench = () => benchAt(-0.485);
/** Further back, for his toes while his hands are on the floor. */
export const farBench = () => benchAt(1.08);
/** Further back still, for push-ups with his hands under his shoulders. */
export const declineBench = () => benchAt(1.245);
/** Standing the way he lies on it, from right behind him. */
export const flatBench = () =>
  new Gear((add) => {
    const cushion = material('#242424', 0.6);
    const steel = material('#3a3a3a', 0.4, 0.5);
    add(new RoundedBoxGeometry(1.08, 0.085, 0.29, 4, 0.024), cushion, 1.04, 0.4075, 0);
    add(new BoxGeometry(0.96, 0.05, 0.05), steel, 1.04, 0.34, 0);
    for (const x of [0.62, 1.46]) {
      add(new BoxGeometry(0.055, 0.33, 0.055), steel, x, 0.175, 0);
      add(new BoxGeometry(0.06, 0.03, 0.42), steel, x, 0.015, 0);
    }
  });
/** In front of him, for his hands: as high as the box there. */
export const handBench = () => benchAt(-0.495, 0.5);
/** Close behind him, for sitting down on. */
export const sitBench = () => benchAt(0.65);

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
/** In front of him, for his hands. */
export const handBox = () => boxAt(-0.62);
/** Two boxes on top of each other in front of him, for his hands (TXB in tools/athlete/lib/moves19.py). */
export const tallBox = () =>
  new Gear((add) => {
    const wood = material('#8f8f8f', 0.82);
    const hole = material('#1c1c1c', 0.9);
    for (const y of [0, 0.45]) {
      add(new RoundedBoxGeometry(0.55, 0.448, 0.76, 2, 0.006), wood, -0.475, y + 0.225, 0);
      for (const s of [-1, 1]) add(new RoundedBoxGeometry(0.12, 0.036, 0.004, 3, 0.0018), hole, -0.475, y + 0.315, s * 0.3795);
    }
  });
/** Close behind him, for sitting down on. */
export const sitBox = () => boxAt(0.775);
/** Right in front of his feet, for stepping up. */
export const stepBox = () => boxAt(-0.33);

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

/** Lying along x, its middle in the middle. */
const bar = () =>
  new Gear((add) => {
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

/** Across the top of his back, seen from the upper spine: BARB in moves6.py. */
export const barbell = (back: Object3D) => {
  const gear = bar();
  gear.group.position.set(0, 0.1626, -0.0283);
  back.add(gear.group);
  return gear;
};

/** The same bar in both hands: it goes where they go. */
export const pressBar = (left: Object3D, right: Object3D) => {
  const gear = bar();
  const ends = [new Vector3(), new Vector3()];
  const x = new Vector3(1, 0, 0);
  gear.follow = () => {
    left.localToWorld(ends[0].set(...HELD.left.at));
    right.localToWorld(ends[1].set(...HELD.right.at));
    gear.group.position.addVectors(ends[0], ends[1]).multiplyScalar(0.5);
    gear.group.quaternion.setFromUnitVectors(x, ends[1].sub(ends[0]).normalize());
  };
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

/** A tall steel post in front of him to his right, for one hand. */
export const pole = () =>
  new Gear((add) => {
    const steel = material('#1b1b1b', 0.42, 0.35);
    const [x, z, height] = [-0.14, -0.25, 1.86];
    add(tube(0.034, height), steel, x, height / 2, z);
    add(new SphereGeometry(0.034, 20, 10, 0, Math.PI * 2, 0, 1.6), steel, x, height, z);
    add(new RoundedBoxGeometry(0.34, 0.03, 0.34, 2, 0.006), steel, x, 0.0145, z);
  });

/** A post close behind his head, for both hands while he lies on his back. */
export const headPost = () =>
  new Gear((add) => {
    const steel = material('#1b1b1b', 0.42, 0.35);
    const [x, height] = [1.64, 1.3];
    add(tube(0.034, height), steel, x, height / 2, 0);
    add(new SphereGeometry(0.034, 20, 10, 0, Math.PI * 2, 0, 1.6), steel, x, height, 0);
    add(new RoundedBoxGeometry(0.34, 0.03, 0.34, 2, 0.006), steel, x + 0.1, 0.0145, 0);
  });

/** A rubber strap through a row of spots, which move with him. closed: its end is its beginning. */
const strap = (n: number, closed: boolean, half: number, color = '#171717', thick = 0.0022) => {
  const spots = Array.from({ length: n }, () => ({ p: new Vector3(), out: new Vector3(), wide: new Vector3() }));
  // Four sides, each with its own corners so its edges stay sharp.
  const geometry = new BufferGeometry();
  const position = new BufferAttribute(new Float32Array(n * 8 * 3), 3);
  const normal = new BufferAttribute(new Float32Array(n * 8 * 3), 3);
  geometry.setAttribute('position', position);
  geometry.setAttribute('normal', normal);
  const index: number[] = [];
  for (let i = 0; i < (closed ? n : n - 1); i++)
    for (let side = 0; side < 4; side++) {
      const a = i * 8 + side * 2;
      const b = ((i + 1) % n) * 8 + side * 2;
      index.push(a, a + 1, b, b, a + 1, b + 1);
    }
  geometry.setIndex(index);
  const gear = new Gear((add) => {
    const rubber = material(color, 0.6);
    rubber.side = 2;
    add(geometry, rubber, 0, 0, 0).frustumCulled = false;
  });
  const v = new Vector3();
  /** Lay it through the spots where they are now. */
  const lay = () => {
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
  return { gear, spots, lay };
};

/** Around the post and over both insteps; it stretches as his feet move. */
export const band = (left: Object3D, right: Object3D) => {
  // Up one shoe from the outer edge of its sole and across the laces, seen from the ankle: outward, up.
  const over = [[0.069, -0.08], [0.068, -0.052], [0.06, -0.024], [0.049, 0.004], [0.036, 0.034], [0.016, 0.052], [-0.022, 0.048]];
  const ahead = 0.052;
  const strand = 6;
  const around = 7;
  const { gear, spots, lay } = strap(2 * over.length + 2 * strand + around, true, 0.012);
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
    lay();
  };
  return gear;
};

/** Around the front of his ankle, where his weight rests on it, seen from the ankle: outward, ahead. */
const LOOP = Array.from({ length: 13 }, (_, i) => [0.052 * Math.cos((i * Math.PI) / 12), 0.056 * Math.sin((i * Math.PI) / 12) - 0.004]);
/** How far above the ankle joint that is. */
const ABOVE = 0.052;
const OVERHEAD = 2.9;
/** Where his feet are when he puts them in, and how they are turned then (forward: the way his toes point). */
type Hung = { x: number; y: number; z: number; pitch: number };
export const HUNG = {
  bands: { x: 1.223, y: 0.269, z: 0.095, pitch: -12.6 },
  'bands-high': { x: 1.321, y: 0.288, z: 0.095, pitch: 9.4 },
  rings: { x: 1.336, y: 0.525, z: 0.095, pitch: -18.8 },
} satisfies Record<string, Hung>;

/** His foot, or the place where it will be: what hangs there moves over to it as it comes close. */
const caught = (gear: Gear, bone: Object3D, m: number, rest: Hung) => {
  const at = new Vector3();
  const foot = new Vector3();
  const turn = new Quaternion();
  const own = new Quaternion();
  const a = MathUtils.degToRad(rest.pitch);
  // his toes point ahead (-x) when he stands, and down when the foot stands upright on them
  const ahead = new Vector3(-Math.sin(a), -Math.cos(a), 0);
  const up = new Vector3(-Math.cos(a), Math.sin(a), 0);
  turn.setFromRotationMatrix(new Matrix4().makeBasis(up.clone().cross(ahead), up, ahead));
  const free = turn.clone();
  return () => {
    at.set(rest.x, rest.y, m * rest.z);
    bone.getWorldPosition(foot);
    const near = gear.worn ? 1 : 1 - MathUtils.smoothstep(foot.distanceTo(at), 0.01, 0.15);
    at.lerp(foot, near);
    turn.slerpQuaternions(free, bone.getWorldQuaternion(own), near);
    return { at, turn };
  };
};

/** A band for each foot, hanging down from above and around the front of his ankle. */
export const hungBands = (left: Object3D, right: Object3D, rest: Hung) => {
  const strand = 10;
  const both = ([[left, 1], [right, -1]] as const).map(([bone, m]) => ({ m, bone, ...strap(LOOP.length + 2 * strand, false, 0.0105) }));
  const gear = both[0].gear;
  for (const mesh of [...both[1].gear.group.children]) gear.take(mesh as Mesh);
  const feet = both.map(({ m, bone }) => caught(gear, bone, m, rest));
  const v = new Vector3();
  const x = new Vector3(1, 0, 0);
  gear.follow = () =>
    both.forEach(({ m, spots, lay }, f) => {
      const { at, turn } = feet[f]();
      const n = LOOP.length;
      LOOP.forEach(([out, ahead], i) => {
        const spot = spots[strand + i];
        spot.p.set(m * out, ABOVE, ahead).applyQuaternion(turn).add(at);
        spot.out.set(m * out, 0, ahead + 0.004).applyQuaternion(turn).normalize();
        spot.wide.set(0, 1, 0).applyQuaternion(turn);
      });
      for (const [edge, end, way] of [[strand, 0, 1], [strand + n - 1, 2 * strand + n - 1, -1]] as const)
        for (let k = 0; k < strand; k++) {
          const spot = spots[end + way * k];
          const u = 1 - k / strand; // 1 overhead
          const from = spots[edge];
          v.set(1.16, OVERHEAD, m * (0.11 + way * 0.012));
          spot.p.lerpVectors(from.p, v, u);
          spot.wide.copy(from.wide).lerp(x, Math.min(1, 3 * u)).normalize();
          v.sub(from.p).normalize();
          spot.out.crossVectors(spot.wide, v).multiplyScalar(way * m).normalize();
        }
      lay();
    });
  return gear;
};

/** A ring for each foot on a strap from above; his ankles rest in them. */
export const hungRings = (left: Object3D, right: Object3D, rest: Hung) => {
  const R = 0.105;
  const light = material('#e6e6e6', 0.5);
  const web = material('#222', 0.8);
  const gear = new Gear();
  const both = ([[left, 1], [right, -1]] as const).map(([bone, m]) => {
    const ring = new Mesh(new TorusGeometry(R, 0.0145, 16, 56), light);
    const line = new Mesh(new BoxGeometry(0.03, 1, 0.003), web);
    gear.take(ring);
    gear.take(line);
    return { m, ring, line, foot: caught(gear, bone, m, rest) };
  });
  const v = new Vector3();
  const top = new Vector3();
  const y = new Vector3(0, 1, 0);
  const q = new Quaternion();
  const quarter = new Quaternion().setFromAxisAngle(y, Math.PI / 2);
  gear.follow = () => {
    for (const { m, ring, line, foot } of both) {
      const { at, turn } = foot();
      at.add(v.set(0, ABOVE, 0).applyQuaternion(turn));
      top.set(1.16, OVERHEAD, m * 0.1);
      v.subVectors(top, at).normalize();
      q.setFromUnitVectors(y, v);
      ring.position.copy(at).addScaledVector(v, R - 0.064);
      ring.quaternion.copy(q).multiply(quarter); // its opening faces along his leg
      v.subVectors(top, ring.position);
      const length = v.length() - R;
      line.position.copy(ring.position).addScaledVector(v.normalize(), R + length / 2);
      line.scale.y = length;
      line.quaternion.copy(q);
    }
  };
  return gear;
};

/**
 * What the band from his hands to his feet goes around, on each side: from one joint to the next, how thick he is there,
 * and which way it slips off: ahead of his arms, on the outside of his legs.
 */
const AROUND = [
  ['upperarm01', 'lowerarm01', 0.055, 0.05, 'ahead'],
  ['lowerarm01', 'wrist', 0.05, 0.036, 'ahead'],
  ['upperleg01', 'lowerleg01', 0.112, 0.084, 'aside'],
  ['lowerleg01', 'foot', 0.07, 0.05, 'aside'],
] as const;
/** Down the outside of his shoe and in under it, seen from the ankle: outward, up. */
const UNDER = [[0.062, -0.045], [0.064, -0.09], [-0.05, -0.0935]];

/** Stretched between his fists, its ends hanging out of them on the outside. */
export const handBand = (bone: (name: string) => Object3D) => {
  const loop = 16;
  const between = 10;
  const half = loop + 2;
  const { gear, spots, lay } = strap(2 * half + between, false, 0.012, '#777'); // lighter than his shirt, darker than his arms
  const sides = (['left', 'right'] as const).map((s) => ({
    hand: bone(s === 'left' ? 'wrist_L' : 'wrist_R'),
    held: HELD[s],
    grip: new Vector3(),
    out: new Vector3(),
    wide: new Vector3(),
  }));
  const up = new Vector3(0, 1, 0);
  const R = 0.05;
  gear.follow = () => {
    for (const side of sides) {
      side.grip.set(...side.held.at);
      side.hand.localToWorld(side.grip);
      side.out.set(...side.held.along).transformDirection(side.hand.matrixWorld);
    }
    const [left, right] = sides;
    sides.forEach((side, i) => {
      // the way his fist points, away from the other one
      if (side.out.dot(up.subVectors(side.grip, sides[1 - i].grip)) < 0) side.out.negate();
      up.set(0, 1, 0);
      const level = side.wide.set(side.out.x, 0, side.out.z).normalize();
      const at = (k: number) => spots[i ? spots.length - 1 - k : k];
      const edge = at(loop).p.copy(side.grip).addScaledVector(side.out, 0.045);
      for (let k = 0; k < loop; k++) {
        const a = Math.PI / 2 - (2 * Math.PI * k) / loop;
        const spot = at(k);
        spot.out.copy(level).multiplyScalar(Math.cos(a)).addScaledVector(up, Math.sin(a));
        spot.p.copy(edge).addScaledVector(level, R * 0.8 * Math.cos(a)).addScaledVector(up, R * (Math.sin(a) - 1));
        spot.p.y = Math.max(spot.p.y, 0.004);
      }
      at(loop).out.copy(up);
      at(loop + 1).out.copy(up);
      at(loop + 1).p.copy(side.grip).addScaledVector(side.out, -0.045);
      level.crossVectors(up, level);
      for (let k = 0; k < half; k++) at(k).wide.copy(level).multiplyScalar(i ? -1 : 1);
    });
    for (let k = 0; k < between; k++) {
      const spot = spots[half + k];
      const u = (k + 1) / (between + 1);
      spot.p.lerpVectors(spots[half - 1].p, spots[half + between].p, u);
      spot.wide.lerpVectors(left.wide, right.wide.clone().negate(), u).normalize();
      spot.out.copy(up);
    }
    lay();
  };
  return gear;
};

/** Under his shoes and up to his hands, or on one side only; it stretches between them. */
export const footBand = (bone: (name: string) => Object3D, only?: 'L' | 'R') => {
  const free = 26; // spots between his hand and his shoe
  const half = 2 + free + UNDER.length;
  const { gear, spots, lay } = strap(only ? half : 2 * half, false, 0.013, '#777');
  const sides = (['L', 'R'] as const).filter((s) => !only || s === only).map((s) => ({
    m: s === 'L' ? 1 : -1,
    wrist: bone(`wrist_${s}`),
    foot: bone(`foot_${s}`),
    held: HELD[s === 'L' ? 'left' : 'right'].at,
    parts: AROUND.map(([a, b, from, to, way]) => ({ a: bone(`${a}_${s}`), b: bone(`${b}_${s}`), from, to, way, at: new Vector3(), along: new Vector3(), length: 1 })),
  }));
  const v = new Vector3();
  const near = new Vector3();
  gear.follow = () => {
    for (const { m, wrist, foot, held, parts } of sides) {
      const spot = (k: number) => spots[m > 0 || only ? k : 2 * half - 1 - k];
      const hand = spot(1);
      const shoe = 2 + free;
      wrist.localToWorld(hand.p.set(...held));
      spot(0).p.copy(hand.p).addScaledVector(v.set(-0.3, 1, 0), 0.04);
      UNDER.forEach(([x, y], k) => {
        foot.localToWorld(spot(shoe + k).p.set(m * x, y, 0.035));
        if (k) spot(shoe + k).p.y = 0.004;
      });
      for (const part of parts) {
        part.a.getWorldPosition(part.at);
        part.length = part.along.copy(part.b.getWorldPosition(v)).sub(part.at).length();
        part.along.divideScalar(part.length);
      }
      for (let k = 0; k < free; k++) spot(2 + k).p.lerpVectors(hand.p, spot(shoe).p, (k + 1) / (free + 1));
      // pulled straight, but on the outside of his arm and leg
      for (let round = 0; round < 14; round++)
        for (let k = 2; k < shoe; k++) {
          const { p } = spot(k);
          if (round) p.multiplyScalar(0.4).addScaledVector(spot(k - 1).p, 0.3).addScaledVector(spot(k + 1).p, 0.3);
          for (const { at, along, length, from, to, way } of parts) {
            const u = Math.min(length, Math.max(0, v.subVectors(p, at).dot(along)));
            near.copy(at).addScaledVector(along, u);
            const r = from + ((to - from) * u) / length;
            if (v.subVectors(p, near).lengthSq() >= r * r) continue;
            if (way === 'ahead') v.x -= 0.12;
            else v.z += m * 0.06;
            v.addScaledVector(along, -v.dot(along)).normalize();
            p.copy(near).addScaledVector(v, r);
          }
        }
      for (let k = 0; k < half; k++) {
        const { out } = spot(k);
        const u = Math.min(1, Math.max(0, (k - 2) / free));
        out.set(-1 + u, 0, m * u).normalize();
        if (k > shoe) out.set(0, 1, 0);
      }
    }
    for (let i = 0; i < spots.length; i++) {
      const { out, wide } = spots[i];
      v.subVectors(spots[Math.min(i + 1, spots.length - 1)].p, spots[Math.max(i - 1, 0)].p);
      wide.crossVectors(v, out).normalize();
      out.crossVectors(wide, v).normalize();
    }
    lay();
  };
  return gear;
};

/**
 * Where the band lies on the left half of his back and his left arm, from his spine to the front of his upper arm.
 * by: the bones that carry this spot, how much each does, and where it is seen from them;
 * arm: whether it faces away from his back (0) or from the middle of his arm (1).
 */
type Bone = 'spine01' | 'clavicle' | 'upperarm01' | 'upperarm02';
const ON_BACK: { arm: number; by: [bone: Bone, share: number, x: number, y: number, z: number][] }[] = [
  { arm: 0, by: [['spine01', 1, 0, 0.0452, -0.0471]] },
  { arm: 0, by: [['spine01', 0.9, 0.0265, 0.0408, -0.0715], ['upperarm01', 0.1, -0.0338, 0.0213, -0.0112]] },
  { arm: 0.05, by: [['spine01', 0.9, 0.0808, 0.0424, -0.0695], ['upperarm01', 0.1, -0.0511, -0.0041, -0.0659]] },
  { arm: 0.35, by: [['spine01', 0.9, 0.1597, 0.0618, -0.0285], ['upperarm01', 0.1, -0.0319, -0.1375, -0.2652]] },
  { arm: 0.75, by: [['spine01', 0.6, 0.1931, 0.0833, -0.0295], ['upperarm01', 0.4, 0.0087, -0.0247, -0.1211]] },
  { arm: 1, by: [['spine01', 0.2, 0.2373, 0.0601, -0.0365], ['upperarm01', 0.2, 0.0305, 0.031, -0.2306], ['upperarm02', 0.6, -0.0048, -0.0003, -0.0469]] },
  { arm: 1, by: [['clavicle', 0.2, 0.2248, -0.0401, -0.0526], ['upperarm01', 0.2, 0.1032, 0.0797, -0.1632], ['upperarm02', 0.6, 0.0508, 0.003, -0.0548]] },
  { arm: 1, by: [['upperarm01', 0.9, 0.0964, -0.0369, -0.02], ['upperarm02', 0.1, 0.3065, 0.2612, -0.109]] },
  { arm: 1, by: [['upperarm01', 0.9, 0.1031, -0.068, 0.0038], ['upperarm02', 0.1, 0.3724, 0.3133, 0.1234]] },
];
/** From there it runs straight to his thumb and under his palm, both seen from his left wrist. */
const THUMB = [-0.0026, -0.021, 0.0795] as const;
const PALM = [0.0081, -0.0441, 0.0463] as const;
/** How far it stays from the middle of his arm, by the distance from his shoulder. */
const ARM = [[0, 0.062], [0.12, 0.056], [0.26, 0.052], [0.33, 0.05], [0.42, 0.04], [0.52, 0.034]];
const thickness = (d: number) => {
  const i = ARM.findIndex(([at]) => at >= d);
  if (i < 1) return ARM[i ? ARM.length - 1 : 0][1];
  const [[a, r], [b, q]] = [ARM[i - 1], ARM[i]];
  return r + ((q - r) * (d - a)) / (b - a);
};

/** Across his back and over his arms, its ends under his hands; it stretches as he pushes up. */
export const backBand = (bone: (name: string) => Object3D) => {
  const fine = 3; // steps between two spots on his back
  const free = 9; // and from his arm to his thumb
  const half = (ON_BACK.length - 1) * fine + free + 1; // spots on each side of his spine
  const { gear, spots, lay } = strap(2 * half + 1, false, 0.013, '#777'); // lighter than his shirt, darker than his arms
  const sides = (['L', 'R'] as const).map((s) => ({
    m: s === 'L' ? 1 : -1,
    bones: Object.fromEntries((['spine01', 'clavicle', 'upperarm01', 'upperarm02'] as const).map((b) => [b, bone(b === 'spine01' ? b : `${b}_${s}`)])) as Record<Bone, Object3D>,
    joints: ['upperarm01', 'lowerarm01', 'wrist'].map((b) => ({ bone: bone(`${b}_${s}`), at: new Vector3() })),
  }));
  const knots = ON_BACK.map(() => ({ p: new Vector3(), out: new Vector3() }));
  const back = new Vector3();
  const v = new Vector3();
  const near = new Vector3();
  const c = new Vector3();
  const thumb = new Vector3();
  type Joints = (typeof sides)[number]['joints'];
  /** The closest point in the middle of his arm goes into `near`; returns how far that is from his shoulder. */
  const middle = (p: Vector3, joints: Joints) => {
    let best = Infinity;
    let along = 0;
    let before = 0;
    for (let i = 0; i < 2; i++) {
      const a = joints[i].at;
      const d = v.subVectors(joints[i + 1].at, a);
      const length = d.length();
      const u = Math.min(1, Math.max(0, c.subVectors(p, a).dot(d) / (length * length)));
      c.copy(a).addScaledVector(d, u);
      const far = c.distanceTo(p);
      if (far < best) {
        best = far;
        near.copy(c);
        along = before + u * length;
      }
      before += length;
    }
    return along;
  };
  const curve = (to: Vector3, key: 'p' | 'out', i: number, u: number) => {
    // through the knots without corners (Catmull-Rom)
    const at = (k: number) => knots[Math.min(knots.length - 1, Math.max(0, k))][key];
    const [a, b, d, e] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
    const f = (o: 'x' | 'y' | 'z') => 0.5 * (2 * b[o] + (d[o] - a[o]) * u + (2 * a[o] - 5 * b[o] + 4 * d[o] - e[o]) * u * u + (3 * b[o] - a[o] - 3 * d[o] + e[o]) * u ** 3);
    return to.set(f('x'), f('y'), f('z'));
  };
  gear.follow = () => {
    for (const { m, bones, joints } of sides) {
      const spot = (k: number) => spots[half + m * k];
      for (const j of joints) j.bone.getWorldPosition(j.at);
      back.set(0, 0, -1).transformDirection(bones.spine01.matrixWorld);
      ON_BACK.forEach(({ arm, by }, k) => {
        const { p, out } = knots[k];
        p.set(0, 0, 0);
        for (const [b, share, x, y, z] of by) p.addScaledVector(bones[b].localToWorld(v.set(m * x, y, z)), share);
        middle(p, joints);
        out.subVectors(p, near).normalize().multiplyScalar(arm).addScaledVector(back, 1 - arm).normalize();
      });
      const last = (knots.length - 1) * fine;
      for (let k = 0; k <= last; k++) {
        const i = Math.min(Math.floor(k / fine), knots.length - 2);
        curve(spot(k).p, 'p', i, k / fine - i);
        curve(spot(k).out, 'out', i, k / fine - i).normalize();
      }
      // his forearm may be in the way of the straight line to his thumb
      const wrist = joints[2].bone;
      wrist.localToWorld(thumb.set(m * THUMB[0], THUMB[1], THUMB[2]));
      for (let k = 1; k <= free; k++) {
        const { p, out } = spot(last + k);
        const u = k / free;
        p.lerpVectors(spot(last).p, thumb, u);
        const r = thickness(middle(p, joints));
        out.subVectors(p, near);
        const d = out.length();
        out.normalize();
        if (d < r) p.addScaledVector(out, (r - d) * Math.min(1, (1 - u) / 0.3));
      }
      for (let round = 0; round < 2; round++)
        for (let k = 1; k < free; k++)
          for (const key of ['p', 'out'] as const) {
            const [a, b, d] = [spot(last + k - 1)[key], spot(last + k)[key], spot(last + k + 1)[key]];
            b.multiplyScalar(0.5).addScaledVector(a, 0.25).addScaledVector(d, 0.25);
            if (key === 'out') b.normalize();
          }
      const end = spot(last + free + 1);
      wrist.localToWorld(end.p.set(m * PALM[0], PALM[1], PALM[2]));
      end.out.set(0, 1, 0);
    }
    for (let i = 0; i < spots.length; i++) {
      const { out, wide } = spots[i];
      v.subVectors(spots[Math.min(i + 1, spots.length - 1)].p, spots[Math.max(i - 1, 0)].p);
      wide.crossVectors(v, out).normalize();
      out.crossVectors(wide, v).normalize();
    }
    lay();
  };
  return gear;
};
