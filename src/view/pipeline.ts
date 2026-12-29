// Draw small, scale up hard. Two passes over the scene (the mirror, then the
// real thing) into tiny buffers, then one pass that outlines, grades and
// dithers to 15-bit colour the way a 32-bit console would.
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { LAYER } from './lighting';

const POST_FRAG = /* glsl */ `
uniform sampler2D tColor;
uniform sampler2D tDepth;
uniform vec2 uRes;
uniform vec2 uNF;
uniform float uFade;
uniform float uFlash;
uniform vec3 uFlashColor;
uniform float uDanger;
uniform float uSat;
varying vec2 vUv;

float lin(float d) {
  float z = d * 2.0 - 1.0;
  return 2.0 * uNF.x * uNF.y / (uNF.y + uNF.x - z * (uNF.y - uNF.x));
}
float bayer(vec2 p) {
  ivec2 i = ivec2(mod(p, 4.0));
  int m[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
  return (float(m[i.x + i.y * 4]) + 0.5) / 16.0 - 0.5;
}
vec3 toSRGB(vec3 c) {
  return mix(c * 12.92, 1.055 * pow(max(c, 0.0), vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
}
void main() {
  vec2 px = 1.0 / uRes;
  vec3 c = texture2D(tColor, vUv).rgb;

  // One-pixel silhouette: darken the near side of any big depth step.
  float d = lin(texture2D(tDepth, vUv).r);
  float n = lin(texture2D(tDepth, vUv + vec2(0.0, px.y)).r);
  float s = lin(texture2D(tDepth, vUv - vec2(0.0, px.y)).r);
  float e = lin(texture2D(tDepth, vUv + vec2(px.x, 0.0)).r);
  float w = lin(texture2D(tDepth, vUv - vec2(px.x, 0.0)).r);
  float edge = max(max(n, s), max(e, w)) - d;
  c *= mix(1.0, 0.42, smoothstep(0.34, 0.6, edge));

  // Shoulder so strip lights and signs roll off instead of clipping flat.
  c = c / (1.0 + max(max(c.r, max(c.g, c.b)) - 0.8, 0.0) * 0.55);
  float g = dot(c, vec3(0.299, 0.587, 0.114));
  c = mix(vec3(g), c, uSat);
  // Night in the shadows: blacks lean bottle green.
  c += vec3(0.0015, 0.0045, 0.0045) * (1.0 - smoothstep(0.0, 0.15, g));

  c = mix(c, uFlashColor, uFlash);
  vec2 q = vUv - 0.5;
  c *= 1.0 - dot(q, q) * 0.5;
  c = mix(c, vec3(0.55, 0.06, 0.03), uDanger * smoothstep(0.12, 0.5, dot(q, q)));

  c = toSRGB(clamp(c * uFade, 0.0, 1.0));
  c = floor(c * 31.0 + 0.5 + bayer(gl_FragCoord.xy) * 0.95) / 31.0;
  gl_FragColor = vec4(c, 1.0);
}
`;

export class Pipeline {
  readonly renderer: THREE.WebGLRenderer;
  readonly cam = new THREE.PerspectiveCamera(24, 16 / 9, 4, 90);
  readonly mirrorCam = new THREE.PerspectiveCamera();
  readonly mirror: THREE.WebGLRenderTarget;
  readonly mirrorMatrix = new THREE.Matrix4();
  private main: THREE.WebGLRenderTarget;
  private quad: FullScreenQuad;
  readonly post: THREE.ShaderMaterial;
  width = 640;
  height = 360;
  /** Screen pixels per game pixel. */
  scale = 2;
  /** The same, before any economies. The lettering goes by this one. */
  proper = 2;
  /** Wanted picture height in game pixels. Settings can change it. */
  targetHeight = 400;
  /**
   * How much to leave out on a slow machine. 1: the mirror borrows the shop's
   * shadows. 2: shadows every other frame, a smaller mirror. 3: fewer pixels.
   */
  thrift = 0;
  private odd = 0;

  constructor(readonly canvas: HTMLCanvasElement) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false });
    this.renderer.setPixelRatio(1);
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.renderer.shadowMap.autoUpdate = false;
    this.renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
    this.renderer.setClearColor(0x000000, 1);

    const rt = () =>
      new THREE.WebGLRenderTarget(4, 4, {
        type: THREE.HalfFloatType,
        minFilter: THREE.NearestFilter,
        magFilter: THREE.NearestFilter,
        generateMipmaps: false,
      });
    this.mirror = rt();
    this.mirror.texture.minFilter = this.mirror.texture.magFilter = THREE.LinearFilter;
    this.main = rt();
    this.main.depthTexture = new THREE.DepthTexture(4, 4, THREE.UnsignedIntType);

    this.cam.layers.enable(LAYER.LIE);
    this.mirrorCam.layers.enable(LAYER.TRUTH);

    this.post = new THREE.ShaderMaterial({
      uniforms: {
        tColor: { value: this.main.texture },
        tDepth: { value: this.main.depthTexture },
        uRes: { value: new THREE.Vector2() },
        uNF: { value: new THREE.Vector2() },
        uFade: { value: 1 },
        uFlash: { value: 0 },
        uFlashColor: { value: new THREE.Color(1, 1, 1) },
        uDanger: { value: 0 },
        uSat: { value: 1.12 },
      },
      vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: POST_FRAG,
      depthTest: false,
      depthWrite: false,
    });
    this.quad = new FullScreenQuad(this.post);
    this.resize();
  }

  resize(): void {
    const dpr = window.devicePixelRatio || 1;
    const W = Math.max(1, Math.round(window.innerWidth * dpr));
    const H = Math.max(1, Math.round(window.innerHeight * dpr));
    // Whole-number scaling keeps every game pixel the same size.
    const short = Math.min(H, W * 0.8);
    this.proper = Math.max(1, Math.round(short / this.targetHeight));
    this.scale = this.thrift > 2 ? Math.max(this.proper, Math.round(short / 300)) : this.proper;
    this.width = Math.ceil(W / this.scale);
    this.height = Math.ceil(H / this.scale);
    this.renderer.setSize(this.width, this.height, false);
    this.canvas.style.width = `${(this.width * this.scale) / dpr}px`;
    this.canvas.style.height = `${(this.height * this.scale) / dpr}px`;
    this.main.setSize(this.width, this.height);
    const half = this.thrift > 1 ? 2 : 1;
    this.mirror.setSize(Math.ceil(this.width / half), Math.ceil(this.height / half));
    this.cam.aspect = this.width / this.height;
    this.cam.updateProjectionMatrix();
    (this.post.uniforms.uRes.value as THREE.Vector2).set(this.width, this.height);
  }

  private readonly v1 = new THREE.Vector3();
  private readonly v2 = new THREE.Vector3();
  private readonly up = new THREE.Vector3(0, 1, 0);

  /** Put the mirror camera under the floor, looking up through it. */
  private aimMirror(): void {
    const c = this.cam;
    const m = this.mirrorCam;
    c.updateMatrixWorld();
    const pos = this.v1.setFromMatrixPosition(c.matrixWorld);
    const look = this.v2.set(0, 0, -1).transformDirection(c.matrixWorld);
    m.position.set(pos.x, -pos.y, pos.z);
    m.up.copy(this.up).transformDirection(c.matrixWorld);
    m.up.y *= -1;
    // Looking at the reflected target with a reflected up keeps handedness;
    // the picture comes out flipped and the projective matrix undoes it.
    m.lookAt(pos.x + look.x, -pos.y - look.y, pos.z + look.z);
    m.updateMatrixWorld();
    m.matrixWorldInverse.copy(m.matrixWorld).invert();
    m.projectionMatrix.copy(c.projectionMatrix);
    m.projectionMatrixInverse.copy(c.projectionMatrixInverse);
    this.mirrorMatrix
      .set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1)
      .multiply(m.projectionMatrix)
      .multiply(m.matrixWorldInverse);
  }

  /** With only the lie's shadows to go by, true forms are better off without any. */
  private unshade(scene: THREE.Scene): void {
    const only = 1 << LAYER.TRUTH;
    scene.traverse((o) => {
      const u = o.userData as { shaded?: boolean };
      if (o.layers.mask === only) {
        if (o.receiveShadow) (o.receiveShadow = false), (u.shaded = true);
      } else if (u.shaded) (o.receiveShadow = true), (u.shaded = false);
    });
  }

  render(scene: THREE.Scene): void {
    const r = this.renderer;
    this.aimMirror();
    if (this.thrift) this.unshade(scene);
    r.shadowMap.needsUpdate = !this.thrift;
    r.setRenderTarget(this.mirror);
    r.clear();
    r.render(scene, this.mirrorCam);
    r.shadowMap.needsUpdate = this.thrift < 2 || !!(this.odd ^= 1);
    r.setRenderTarget(this.main);
    r.clear();
    r.render(scene, this.cam);
    (this.post.uniforms.uNF.value as THREE.Vector2).set(this.cam.near, this.cam.far);
    r.setRenderTarget(null);
    this.quad.render(r);
  }
}
