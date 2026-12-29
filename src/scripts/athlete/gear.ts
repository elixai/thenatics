import {
  BoxGeometry,
  CylinderGeometry,
  ExtrudeGeometry,
  Group,
  Mesh,
  MeshStandardMaterial,
  Shape,
  SphereGeometry,
  TorusGeometry,
  Vector2,
  type BufferGeometry,
} from 'three';

/**
 * His equipment, built from simple shapes and faded in when an exercise needs it.
 * Positions are in meters and match where his hands close and his feet land (BAR, PX, PY, PZ, DX, DY, DZ and WALL in
 * tools/athlete/lib/moves.py).
 */
export class Gear {
  readonly group = new Group();
  private shown = 0;
  private materials: MeshStandardMaterial[];

  constructor(build: (add: Add) => void) {
    const materials = new Set<MeshStandardMaterial>();
    build((geometry, material, x, y, z, along) => {
      const mesh = new Mesh(geometry, material);
      mesh.position.set(x, y, z);
      if (along === 'z') mesh.rotation.x = Math.PI / 2;
      if (along === 'x') mesh.rotation.z = Math.PI / 2;
      mesh.castShadow = mesh.receiveShadow = true;
      materials.add(material);
      this.group.add(mesh);
    });
    this.materials = [...materials];
    this.group.visible = false;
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

type Add = (g: BufferGeometry, m: MeshStandardMaterial, x: number, y: number, z: number, along?: 'x' | 'z') => void;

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

/** A piece of wall behind him, for walking his feet up. */
export const wall = () =>
  new Gear((add) => {
    const height = 2.35;
    add(new BoxGeometry(0.1, height, 1.7), material('#8c8c8c', 0.95), 1.453, height / 2, 0);
    add(new BoxGeometry(0.006, height, 1.7), material('#cfcfcf', 0.95), 1.403, height / 2, 0);
  });
