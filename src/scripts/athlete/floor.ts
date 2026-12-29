import {
  DoubleSide,
  Mesh,
  MeshBasicMaterial,
  MeshDepthMaterial,
  NoBlending,
  OrthographicCamera,
  PlaneGeometry,
  ShaderMaterial,
  ShadowMaterial,
  Vector2,
  WebGLRenderTarget,
  type Scene,
  type WebGLRenderer,
} from 'three';

/** The area under him that gets a contact shadow, in meters, and its resolution. */
const AREA = { x: 0.35, width: 3, depth: 1.8, height: 0.42, pixels: 512 };

/**
 * The floor. It has no color of its own, so whatever is behind the canvas shows through:
 *  - it hides everything below it, so hands and shoes press into the floor instead of hovering;
 *  - it catches his cast shadow;
 *  - it carries a contact shadow: he is drawn from under the floor, darker where he is closer, then blurred.
 */
export class Floor {
  private mask: Mesh;
  private cast: Mesh;
  private contact: Mesh;
  private a: WebGLRenderTarget;
  private b: WebGLRenderTarget;
  private under: OrthographicCamera;
  private closeness: MeshDepthMaterial;
  private blur: ShaderMaterial;
  private quad: Mesh;
  private quadCamera = new OrthographicCamera(-1, 1, 1, -1, 0, 1);

  constructor(private scene: Scene) {
    const flat = new PlaneGeometry(30, 30).rotateX(-Math.PI / 2);
    this.mask = new Mesh(flat, new MeshBasicMaterial({ colorWrite: false }));
    this.mask.renderOrder = -2;
    this.cast = new Mesh(flat, new ShadowMaterial({ opacity: 0.13 }));
    this.cast.position.y = 0.0006;
    this.cast.receiveShadow = true;
    this.cast.renderOrder = 1;

    const target = () => new WebGLRenderTarget(AREA.pixels, Math.round((AREA.pixels * AREA.depth) / AREA.width));
    this.a = target();
    this.b = target();
    this.under = new OrthographicCamera(-AREA.width / 2, AREA.width / 2, AREA.depth / 2, -AREA.depth / 2, 0, AREA.height);
    this.under.position.set(AREA.x, 0, 0);
    this.under.rotation.x = Math.PI / 2;

    this.closeness = new MeshDepthMaterial({ side: DoubleSide });
    this.closeness.onBeforeCompile = (s) => {
      s.fragmentShader = s.fragmentShader.replace(
        'gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );',
        'float k = 1.0 - fragCoordZ; gl_FragColor = vec4( 0.0, 0.0, 0.0, k * k * k );',
      );
    };
    this.blur = new ShaderMaterial({
      uniforms: { map: { value: null }, step: { value: new Vector2() } },
      depthTest: false,
      depthWrite: false,
      blending: NoBlending,
      vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: `uniform sampler2D map; uniform vec2 step; varying vec2 u;
        void main(){ float a = 0., w = 0.;
          for (int i = -6; i <= 6; i++) { float g = exp(-float(i * i) / 14.); a += g * texture2D(map, u + step * float(i)).a; w += g; }
          gl_FragColor = vec4(0., 0., 0., a / w); }`,
    });
    this.quad = new Mesh(new PlaneGeometry(2, 2), this.blur);
    this.quad.frustumCulled = false;

    this.contact = new Mesh(
      new PlaneGeometry(AREA.width, AREA.depth).rotateX(-Math.PI / 2),
      new MeshBasicMaterial({ map: this.a.texture, transparent: true, opacity: 0.62, depthWrite: false, side: DoubleSide }),
    );
    this.contact.position.set(AREA.x, 0.0012, 0);
    this.contact.scale.z = -1;
    this.contact.renderOrder = 2;
    scene.add(this.mask, this.cast, this.contact);
  }

  /** Redraw the contact shadow for his current pose. Call before drawing the scene. */
  update(renderer: WebGLRenderer) {
    const { scene } = this;
    const mine = [this.mask, this.cast, this.contact];
    const autoShadows = renderer.shadowMap.autoUpdate;
    for (const m of mine) m.visible = false;
    renderer.shadowMap.autoUpdate = false;
    scene.overrideMaterial = this.closeness;
    renderer.setRenderTarget(this.a);
    renderer.clear();
    renderer.render(scene, this.under);
    scene.overrideMaterial = null;
    const { map, step } = this.blur.uniforms;
    for (const radius of [1.1, 2.4]) {
      map.value = this.a.texture;
      step.value.set(radius / this.a.width, 0);
      renderer.setRenderTarget(this.b);
      renderer.render(this.quad, this.quadCamera);
      map.value = this.b.texture;
      step.value.set(0, radius / this.a.height);
      renderer.setRenderTarget(this.a);
      renderer.render(this.quad, this.quadCamera);
    }
    renderer.setRenderTarget(null);
    renderer.shadowMap.autoUpdate = autoShadows;
    for (const m of mine) m.visible = true;
  }
}
