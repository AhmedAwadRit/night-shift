// Bay 4: pavement, road, lamps, rain, and the bus.
import * as THREE from 'three';
import { at, ball, box, card, cyl, ground, join, loft, tube, type Geo } from './kit';
import { glow, LAYER, lit, SOLID, world } from './lighting';
import { node, part } from './actor';
import { canvas, dots, drawDots, HALO, hash, pixels, tex, toTexture } from './textures';
import { DOOR_X } from './shell';

export const BUS_Z = -4.55;
export const KERB_Z = -3;
/** Bus doors relative to its centre: middle for getting off, front for getting on. */
export const BUS_DOORS = { off: 0.3, on: 3.75 };
export const BUS_STOP_X = DOOR_X - BUS_DOORS.off + 0.2;

export class Street {
  readonly root = new THREE.Group();
  readonly bus = new Bus();
  private rain: THREE.LineSegments;
  private rainMat: THREE.ShaderMaterial;
  private halo = HALO();
  private lampGlows: THREE.Sprite[] = [];

  constructor() {
    const g: Geo[] = [];
    const lamps: [number, number][] = [[-3.2, -2.5], [13.2, -2.5], [4.6, -10.6]];
    lamps.forEach(([x, z], i) => {
      const dir = z < -5 ? 1 : -1;
      g.push(at(join(
        cyl(0.11, 0.09, 0.4, '#2b4a42', 8), tube([[0, 0.3, 0], [0, 4.2, 0], [0, 4.7, dir * 0.3], [0, 4.8, dir * 0.95]], [0.06, 0.05, 0.045, 0.04], { c: '#3c5a51', seg: 6 }), at(box(0.22, 0.1, 0.5, '#3c5a51'), 0, 4.72, dir * 1.1),
      ), x, 0, z));
      part(this.root, at(box(0.17, 0.03, 0.42, '#ffc06a'), x, 4.69, z + dir * 1.1), glow({ color: '#ffffff' }), false);
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.halo, color: '#ff9a3a', blending: THREE.AdditiveBlending, transparent: true, opacity: 0.55, depthWrite: false }));
      s.position.set(x, 4.6, z + dir * 1.1);
      s.scale.setScalar(2.6);
      this.root.add(s);
      this.lampGlows.push(s);
      world.uLamps.value[i].set(x, z + dir * 1.1, 0.9, 2.7);
    });
    // Shelter, bench, stop flag.
    const sx = 10.6;
    g.push(
      ...[-1.5, 1.5].flatMap((e) => [at(box(0.07, 2.35, 0.07, '#2f6f5e'), sx + e, 0, -1.9), at(box(0.07, 2.35, 0.07, '#2f6f5e'), sx + e, 0, -0.85)]),
      at(box(3.3, 0.08, 1.5, '#2f6f5e'), sx, 2.35, -1.4), at(box(2.2, 0.06, 0.34, '#c98a4b'), sx, 0.45, -1.05), ...[-0.9, 0.9].map((e) => at(box(0.06, 0.45, 0.28, '#2b4a42'), sx + e, 0, -1.05)),
      at(tube([[0, 0, 0], [0, 2.6, 0]], 0.035, { c: '#dfe5e2', seg: 6 }), 7.5, 0, -2.55), at(box(0.5, 0.42, 0.05, '#e4572e'), 7.5, 2.3, -2.55), at(box(0.36, 0.5, 0.05, '#fff6df'), 7.5, 1.25, -2.55),
      at(cyl(0.18, 0.2, 0.75, '#2f6f5e', 9), -1.4, 0, -2.45), at(cyl(0.21, 0.2, 0.06, '#1b322d', 9), -1.4, 0.75, -2.45),
      // Far kerb and railings.
      at(box(60, 0.14, 0.3, '#59665f'), 4, 0, -9.4),
      ...Array.from({ length: 30 }, (_, i) => at(box(0.05, 0.95, 0.05, '#2b4a42'), -11 + i, 0.1, -9.9)), at(box(30, 0.05, 0.05, '#2b4a42'), 3.5, 1.02, -9.9), at(box(30, 0.05, 0.05, '#2b4a42'), 3.5, 0.55, -9.9),
    );
    part(this.root, ground(join(g), 0, 0.6, 0.7));
    const bay = tex(16, 16, (c) => {
      c.fillStyle = '#e4572e';
      c.fillRect(0, 0, 16, 16);
      c.save();
      c.scale(2, 2);
      drawDots(c, '4', 2, 0, '#fff6df');
      c.restore();
    });
    part(this.root, at(card(0.46, 0.38), 7.5, 2.32, -2.52), glow({ map: bay }), false);

    // The town, seen only from the title camera: a row of dark blocks and a mast.
    const W = 512;
    const H = 128;
    const sky = pixels(W, H, (x, y) => {
      const v = y / H;
      const b = Math.floor(x / 34);
      const bh = 0.52 + hash(b, 1) * 0.3 - (hash(b, 2) > 0.8 ? 0.16 : 0);
      if (v > bh) {
        const wx = x % 34;
        const wy = Math.floor((v - bh) * H);
        if (wx < 2) return '#04100f';
        if (wx % 6 > 2 && wx % 6 < 5 && wy % 9 > 3 && wy % 9 < 7 && hash(Math.floor(x / 6), Math.floor(wy / 9), b) > 0.86) return hash(x >> 3, wy >> 3, 5) > 0.4 ? '#d99a45' : '#7fae9c';
        return ['#071615', '#0a1c1a', '#081917'][b % 3];
      }
      const n = hash(x, y, 2);
      const k = v * 1.5;
      if (n > 0.9988 && v < 0.4) return '#6f8f8c';
      return `rgb(${Math.floor(6 + k * 26 + n * 2)},${Math.floor(16 + k * 30 + n * 2)},${Math.floor(22 + k * 26 + n * 2)})`;
    });
    sky.minFilter = THREE.NearestFilter;
    sky.generateMipmaps = false;
    this.backdrop = part(this.root, at(card(76, 19), 4, -1.5, 0), glow({ map: sky }), false);
    this.backdrop.visible = false;

    this.root.add(this.bus.root);

    const N = 900;
    const pos = new Float32Array(N * 6);
    for (let i = 0; i < N; i++) {
      const x = -9 + hash(i, 1) * 28;
      const z = -0.5 - Math.pow(hash(i, 2), 0.8) * 11;
      const y = hash(i, 3) * 9;
      const L = 0.22 + hash(i, 4) * 0.22;
      pos.set([x, y, z, x + 0.02, y + L, z], i * 6);
    }
    const rg = new THREE.BufferGeometry();
    rg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    this.rainMat = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      blending: THREE.AdditiveBlending,
      uniforms: { uTime: world.uTime, uAmt: { value: 1 } },
      vertexShader: 'uniform float uTime; varying float vA; void main(){ vec3 p = position; float k = fract(p.x * 13.7 + p.z * 3.1); float sp = 11.0 + k * 4.0; float base = p.y - fract(p.y) ; p.y = mod(p.y - uTime * sp, 9.0); vA = 0.10 + 0.16 * k; p.x += p.y * 0.05; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0); }',
      fragmentShader: 'uniform float uAmt; varying float vA; void main(){ gl_FragColor = vec4(vec3(0.62, 0.82, 0.86) * vA * uAmt, 1.0); }',
    });
    this.rain = new THREE.LineSegments(rg, this.rainMat);
    this.rain.frustumCulled = false;
    this.rain.layers.set(LAYER.LIE);
    this.root.add(this.rain);
  }

  readonly backdrop: THREE.Mesh;

  /** Title view: the camera stands in the road, so the backdrop goes behind the shop. */
  titleMode(on: boolean): void {
    this.backdrop.visible = false;
    void on;
  }

  setRain(k: number): void {
    this.rainMat.uniforms.uAmt.value = k;
    this.rain.visible = k > 0.01;
  }

  update(dt: number, t: number): void {
    this.lampGlows.forEach((s, i) => {
      const f = i === 0 && Math.sin(t * 0.7) > 0.93 ? (Math.sin(t * 60) > 0 ? 0.25 : 0.55) : 0.55;
      s.material.opacity = f * (1 - world.uDawn.value * 0.9);
      world.uLamps.value[i].z = f * 1.65;
    });
    this.bus.update(dt, t);
  }
}

// -------------------------------------------------------------------- bus

const LEN = 10.4;
const HGT = 2.95;
const WID = 2.5;

export class Bus {
  readonly root = new THREE.Group();
  private wheels: THREE.Group[] = [];
  private doorOff: THREE.Group[] = [];
  private doorOn: THREE.Group[] = [];
  private lcd: HTMLCanvasElement;
  private lcdTex: THREE.CanvasTexture;
  private lcdFront: THREE.CanvasTexture;
  private lcdFrontC: HTMLCanvasElement;
  private flares: THREE.Sprite[] = [];
  private tails: THREE.Sprite[] = [];
  private body: THREE.Group;
  private winMat: THREE.MeshBasicMaterial;
  open = 0;
  lights = 0;
  braking = 0;
  sway = 0;

  constructor() {
    this.body = node(this.root);
    const O = '#e4572e';
    const OD = '#b83f1c';
    const CR = '#fff0d0';
    const side = WID / 2;
    const g: Geo[] = [
      // Chassis, lower body, waist stripe, roof.
      at(box(LEN - 0.2, 0.3, WID - 0.24, '#15191a'), 0, 0.26, 0),
      at(loft([{ y: 0.42, rx: LEN / 2, rz: side, n: 14 }, { y: 1.2, rx: LEN / 2, rz: side, n: 14 }], { c: O, seg: 40, capTop: false }), 0, 0, 0),
      at(loft([{ y: 1.2, rx: LEN / 2 + 0.01, rz: side + 0.01, n: 14 }, { y: 1.33, rx: LEN / 2 + 0.01, rz: side + 0.01, n: 14 }], { c: CR, seg: 40, capTop: false, capBottom: false }), 0, 0, 0),
      at(loft([{ y: 2.35, rx: LEN / 2, rz: side, n: 14 }, { y: 2.74, rx: LEN / 2 - 0.02, rz: side - 0.01, n: 12 }, { y: HGT, rx: LEN / 2 - 0.22, rz: side - 0.22, n: 8 }], { c: O, seg: 40, capBottom: false }), 0, 0, 0),
      at(box(LEN - 1.6, 0.1, 1.2, OD), -0.2, HGT, 0),
      at(box(1.7, 0.16, 1.0, CR), -2.8, HGT, 0),
    ];
    // Pillars.
    for (const s of [-1, 1]) for (let i = 0; i <= 8; i++) g.push(at(box(0.09, 1.04, 0.05, O), -LEN / 2 + 0.16 + i * ((LEN - 0.32) / 8), 1.32, s * (side - 0.02)));
    // Bumpers, mirrors, grille.
    g.push(at(box(0.14, 0.22, WID - 0.1, '#22282a'), LEN / 2, 0.42, 0), at(box(0.14, 0.22, WID - 0.1, '#22282a'), -LEN / 2, 0.42, 0), at(box(0.08, 0.34, 0.14, '#15191a'), LEN / 2 + 0.16, 1.7, side + 0.12), at(tube([[LEN / 2 - 0.05, 2.3, side - 0.05], [LEN / 2 + 0.16, 2.24, side + 0.12], [LEN / 2 + 0.16, 2.02, side + 0.12]], 0.02, { c: '#15191a', seg: 4 })));
    part(this.body, ground(join(g), 0.2, 1.1, 0.62));

    // Glazing: one warm strip, painted with seats and heads.
    const win = tex(208, 20, (c, W, H) => {
      const gr = c.createLinearGradient(0, 0, 0, H);
      gr.addColorStop(0, '#fff3cf');
      gr.addColorStop(1, '#e8b566');
      c.fillStyle = gr;
      c.fillRect(0, 0, W, H);
      for (let x = 0; x < W; x += 13) {
        c.fillStyle = '#9c5a34';
        c.fillRect(x + 3, H - 8, 7, 8);
        c.fillStyle = '#7a4428';
        c.fillRect(x + 3, H - 8, 2, 8);
        if (hash(x, 5) > 0.55) {
          c.fillStyle = ['#3a2f36', '#2f3a40', '#40352c'][x % 3];
          c.fillRect(x + 4, H - 13, 5, 7);
          c.fillRect(x + 3, H - 8, 7, 4);
        }
      }
      c.fillStyle = '#d99a3a';
      c.fillRect(0, 3, W, 1);
      for (let x = 6; x < W; x += 9) c.fillRect(x, 4, 1, 3);
    });
    this.winMat = glow({ map: win });
    for (const s of [-1, 1]) part(this.body, at(card(LEN - 0.24, 1.03), 0, 1.33, s * (side - 0.05), 0, s > 0 ? 0 : Math.PI), this.winMat, false);
    part(this.body, join(at(card(WID - 0.2, 1.0, '#cfe9e0'), LEN / 2 - 0.02, 1.34, 0, 0, Math.PI / 2), at(card(WID - 0.3, 0.8, '#ffe9b8'), -LEN / 2 + 0.02, 1.45, 0, 0, -Math.PI / 2)), glow(), false);

    // Wheels.
    for (const x of [-3.1, 2.55]) for (const s of [-1, 1]) {
      const w = node(this.body, x, 0.48, s * (side - 0.16));
      part(w, at(join(cyl(0.48, 0.48, 0.26, '#101314', 14), at(cyl(0.26, 0.26, 0.28, '#9aa6a6', 10), 0, -0.01, 0), ...[0, 1, 2, 3, 4].map((i) => at(cyl(0.035, 0.035, 0.3, '#5f6b6b', 5), Math.cos(i * 1.26) * 0.16, -0.02, Math.sin(i * 1.26) * 0.16))), 0, 0, -0.13, Math.PI / 2));
      part(this.body, at(box(1.16, 0.62, 0.04, '#15191a', 0.8, 1), x, 0.42, s * (side + 0.005)));
      this.wheels.push(w);
    }

    // Folding doors on the shop side.
    const door = (x: number, list: THREE.Group[]) => {
      part(this.body, at(box(1.26, 1.96, 0.03, '#ffe2a0'), x, 0.42, side - 0.03), glow(), false);
      part(this.body, at(box(1.34, 0.07, 0.3, '#22282a'), x, 0.33, side + 0.06));
      for (const s of [-1, 1]) {
        const d = node(this.body, x + s * 0.64, 0.42, side + 0.02);
        part(d, join(at(box(0.6, 0.16, 0.04, O), -s * 0.31, 0, 0), at(box(0.6, 0.1, 0.04, O), -s * 0.31, 1.84, 0), at(box(0.07, 1.94, 0.04, O), -s * 0.03, 0, 0), at(box(0.07, 1.94, 0.04, O), -s * 0.6, 0, 0)));
        part(d, at(card(0.5, 1.68, '#d9b06a'), -s * 0.31, 0.16, 0.0), glow({ transparent: true, opacity: 0.55 }), false);
        list.push(d);
      }
    };
    door(BUS_DOORS.off, this.doorOff);
    door(BUS_DOORS.on, this.doorOn);

    // Destination boards.
    this.lcd = canvas(110, 11, () => {});
    this.lcdTex = toTexture(this.lcd);
    this.lcdFrontC = canvas(76, 11, () => {});
    this.lcdFront = toTexture(this.lcdFrontC);
    for (const t of [this.lcdTex, this.lcdFront]) {
      t.minFilter = THREE.NearestFilter;
      t.generateMipmaps = false;
    }
    part(this.body, at(box(2.9, 0.34, 0.03, '#0c0a06'), 1.95, 2.4, side - 0.005));
    part(this.body, at(card(2.8, 0.28), 1.95, 2.43, side + 0.014), glow({ map: this.lcdTex }), false);
    part(this.body, at(box(0.03, 0.36, 2.06, '#0c0a06'), LEN / 2 - 0.02, 2.38, 0));
    part(this.body, at(card(1.98, 0.29), LEN / 2 + 0.012, 2.41, 0, 0, Math.PI / 2), glow({ map: this.lcdFront }), false);

    const halo = HALO();
    const sprite = (c: string, x: number, y: number, z: number, s: number, list: THREE.Sprite[]) => {
      const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, color: c, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }));
      m.position.set(x, y, z);
      m.scale.setScalar(s);
      this.body.add(m);
      list.push(m);
    };
    for (const s of [-1, 1]) {
      part(this.body, at(cyl(0.13, 0.13, 0.04, '#fffbe6', 10), LEN / 2 + 0.03, 0.78, s * 0.86, 0, 0, -Math.PI / 2), glow(), false);
      part(this.body, at(box(0.03, 0.26, 0.14, '#ff2a1a'), -LEN / 2 - 0.02, 0.74, s * 1.0), glow(), false);
      sprite('#ffe9b0', LEN / 2 + 0.2, 0.78, s * 0.86, 1.7, this.flares);
      sprite('#ff2a10', -LEN / 2 - 0.12, 0.86, s * 1.0, 1.1, this.tails);
    }
    this.setRoute('N1', 'TOWN CENTRE');
    this.root.position.set(-30, 0, BUS_Z);
    this.root.visible = false;
  }

  setRoute(no: string, name: string): void {
    const put = (cv: HTMLCanvasElement, s: string) => {
      const c = cv.getContext('2d')!;
      c.fillStyle = '#0c0a06';
      c.fillRect(0, 0, cv.width, cv.height);
      const w = dots(s).length;
      drawDots(c, s, Math.max(1, Math.floor((cv.width - w) / 2)), 2, '#ffb21e');
    };
    put(this.lcd, `${no} ${name}`.trim());
    put(this.lcdFrontC, no ? `${no} ${name}`.slice(0, 13).trim() : name.slice(0, 13));
    this.lcdTex.needsUpdate = this.lcdFront.needsUpdate = true;
  }

  setX(x: number): void {
    const dx = x - this.root.position.x;
    this.root.position.x = x;
    for (const w of this.wheels) w.rotation.z -= dx / 0.48;
  }

  update(_dt: number, t: number): void {
    const v = this.root.visible;
    this.body.position.y = v ? Math.sin(t * 26) * 0.004 + this.open * -0.05 : 0;
    this.body.rotation.z = this.sway;
    for (const list of [this.doorOff, this.doorOn])
      list.forEach((d, i) => (d.rotation.y = (i % 2 ? 1 : -1) * this.open * 1.42));
    for (const s of this.flares) s.material.opacity = 0.75 * this.lights;
    for (const s of this.tails) s.material.opacity = 0.35 + 0.6 * this.braking;
    this.winMat.color.setScalar(0.5 + 0.5 * this.lights);
    world.uBus.value.set(this.root.position.x, BUS_Z + WID / 2, LEN / 2, v ? 0.75 * this.lights + 0.35 * this.open : 0);
    world.uHead.value = v ? this.lights * 0.9 : 0;
  }
}
void SOLID;
void lit;
void ball;
