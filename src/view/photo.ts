// Little pictures of real models, taken in the shop's own light. The shelves,
// the planogram and the wholesaler's list all use these instead of icons.
import * as THREE from 'three';
import type { FixtureKind } from '../sim/data/fixtures';
import type { ProductId } from '../sim/data/products';
import type { Species } from '../sim/data/species';
import type { FloorKind, Pal, WallKind } from '../sim/data/style';
import type { UpgradeId } from '../sim/data/upgrades';
import { still } from './actor';
import { creature, type CreatureKind } from './creatures';
import { buildFitting } from './fittings';
import { goodsGeo } from './goods';
import { upgradeGeo } from './kitpics';
import { LAYER, setLayer, SOLID, world } from './lighting';
import { Person, stranger } from './people';
import { floorTexture, wallTexture } from './textures';

interface Shoot {
  w: number;
  h: number;
  yaw?: number;
  pitch?: number;
  /** Fraction of the frame the subject fills. */
  fill?: number;
  /** Frame only the top of a tall subject. */
  top?: number;
  outline?: string | null;
}

export class Photographer {
  private readonly scene = new THREE.Scene();
  private readonly cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 60);
  private readonly cache = new Map<string, string>();
  private readonly key = new THREE.DirectionalLight('#ffffff', 2.7);
  private readonly sky = new THREE.HemisphereLight('#f6fff9', '#9fbcae', 2.2);

  constructor(private readonly renderer: THREE.WebGLRenderer) {
    this.scene.add(this.key, this.key.target, this.sky);
    this.cam.layers.enableAll();
  }

  product(id: ProductId, size = 36): string {
    return this.memo(`p.${id}.${size}`, () => {
      const m = new THREE.Mesh(goodsGeo(id), SOLID);
      const g = new THREE.Group();
      g.add(m);
      // Boxes facing square-on look flat, so everything stands at a slight angle.
      m.rotation.y = id === 'newspaper' ? 0.5 : id === 'sandwich' ? 0.2 : -0.35;
      return this.shoot(g, { w: size, h: size, yaw: 24, pitch: id === 'newspaper' || id === 'peas' || id === 'ice' ? 42 : 24, fill: 0.88 });
    });
  }

  species(sp: Species, w = 44, h = 56, top?: number): string {
    return this.memo(`s.${sp}.${w}.${h}.${top ?? 0}`, () => {
      const a = sp === 'person' ? new Person(stranger(12)) : creature(sp as CreatureKind);
      const m = still();
      m.t = 2.2;
      m.mood = 'happy';
      for (let i = 0; i < 24; i++) a.update(1 / 30, m);
      a.root.rotation.y = 0.12;
      const url = this.shoot(a.root, { w, h, yaw: 20, pitch: 12, fill: 0.94, top });
      return url;
    });
  }

  /** Just the outline, for someone not met yet. */
  shadow(sp: Species, w = 44, h = 56, top?: number): string {
    return this.memo(`h.${sp}.${w}.${h}.${top ?? 0}`, () => {
      const im = this.pixels(() => this.species(sp, w, h, top), w, h);
      return im;
    });
  }

  fixture(kind: FixtureKind, w = 52, h = 52): string {
    return this.memo(`f.${kind}.${w}.${h}`, () => {
      const f = buildFitting(kind);
      f.tick?.(1.3, 1, 1 / 60);
      const stock: Partial<Record<FixtureKind, ProductId[]>> = {
        rack: ['pickles', 'biscuits'], stand: ['socks'], fridge: ['milk'], freezer: ['peas', 'ice'], coffee: ['coffee'], grill: ['hotdog'],
      };
      (stock[kind] ?? []).forEach((id, i) => f.slots[i]?.forEach((v) => {
        const m = new THREE.Mesh(goodsGeo(id), SOLID);
        m.position.copy(v);
        f.root.add(m);
      }));
      return this.shoot(f.root, { w, h, yaw: 30, pitch: 26, fill: 0.95 });
    });
  }

  upgrade(id: UpgradeId, level: number, size = 40): string {
    return this.memo(`u.${id}.${level}.${size}`, () => {
      const g = new THREE.Group();
      g.add(new THREE.Mesh(upgradeGeo(id, level), SOLID));
      return this.shoot(g, { w: size, h: size, yaw: 32, pitch: id === 'floor' || id === 'mat' ? 38 : 24, fill: 0.92 });
    });
  }

  /** A square of the real pattern. */
  floor(kind: FloorKind, pal: Pal): string {
    return this.memo(`fl.${kind}.${pal.join()}`, () => (floorTexture(kind, pal).image as HTMLCanvasElement).toDataURL());
  }

  wall(kind: WallKind, pal: Pal): string {
    return this.memo(`wa.${kind}.${pal.join()}`, () => (wallTexture(kind, pal).image as HTMLCanvasElement).toDataURL());
  }

  private memo(k: string, f: () => string): string {
    let v = this.cache.get(k);
    if (v === undefined) this.cache.set(k, (v = f()));
    return v;
  }

  /** Flatten a finished picture to one colour. */
  private pixels(src: () => string, w: number, h: number): string {
    const d = this.last.get(src())!;
    const out = new Uint8ClampedArray(d);
    for (let i = 0; i < out.length; i += 4) if (out[i + 3]) [out[i], out[i + 1], out[i + 2]] = [47, 111, 94];
    return this.encode(out, w, h);
  }

  private readonly last = new Map<string, Uint8ClampedArray>();

  private encode(d: Uint8ClampedArray, w: number, h: number): string {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const im = new ImageData(w, h);
    im.data.set(d);
    c.getContext('2d')!.putImageData(im, 0, 0);
    const url = c.toDataURL();
    this.last.set(url, d);
    return url;
  }

  private shoot(o: THREE.Object3D, s: Shoot): string {
    const { w, h } = s;
    const r = this.renderer;
    // Stand it in the middle of a small shop with one good light, whatever the real one is up to.
    const keep = {
      shop: world.uShop.value.clone(), tubes: world.uTubes.value.map((v) => v.clone()), power: world.uPower.value, bus: world.uBus.value.clone(), head: world.uHead.value,
      target: r.getRenderTarget(), clear: r.getClearColor(new THREE.Color()), alpha: r.getClearAlpha(), shadow: r.shadowMap.enabled,
    };
    world.uShop.value.set(9, 8);
    world.uTubes.value.forEach((v, i) => v.set(4.5, 4, i ? 0 : 1.25, 6));
    world.uPower.value = 1;
    world.uBus.value.w = 0;
    world.uHead.value = 0;
    setLayer(o, LAYER.SHARED);
    this.scene.add(o);
    o.position.set(4.5, 0, 4);
    o.updateMatrixWorld(true);

    const yaw = THREE.MathUtils.degToRad(s.yaw ?? 28);
    const pit = THREE.MathUtils.degToRad(s.pitch ?? 25);
    const dir = new THREE.Vector3(Math.sin(yaw) * Math.cos(pit), Math.sin(pit), Math.cos(yaw) * Math.cos(pit));
    const box = new THREE.Box3().setFromObject(o);
    if (s.top) box.min.y = box.max.y - s.top;
    const mid = box.getCenter(new THREE.Vector3());
    this.cam.position.copy(mid).addScaledVector(dir, 20);
    this.cam.lookAt(mid);
    this.cam.updateMatrixWorld(true);
    // Fit the frame to the corners as the camera sees them.
    const inv = this.cam.matrixWorldInverse.copy(this.cam.matrixWorld).invert();
    const lo = new THREE.Vector2(1e9, 1e9);
    const hi = new THREE.Vector2(-1e9, -1e9);
    const v = new THREE.Vector3();
    const p = new THREE.Vector3();
    o.traverse((q) => {
      const m = q as THREE.Mesh;
      if (!m.isMesh || !m.visible) return;
      const a = m.geometry.attributes.position;
      const step = Math.max(1, Math.floor(a.count / 400));
      for (let i = 0; i < a.count; i += step) {
        v.fromBufferAttribute(a, i).applyMatrix4(m.matrixWorld);
        if (s.top && v.y < box.min.y) continue;
        p.copy(v).applyMatrix4(inv);
        lo.x = Math.min(lo.x, p.x);
        lo.y = Math.min(lo.y, p.y);
        hi.x = Math.max(hi.x, p.x);
        hi.y = Math.max(hi.y, p.y);
      }
    });
    const fill = s.fill ?? 0.9;
    const cx = (lo.x + hi.x) / 2;
    const cy = (lo.y + hi.y) / 2;
    const half = Math.max((hi.x - lo.x) / 2 / fill, ((hi.y - lo.y) / 2 / fill) * (w / h));
    this.cam.left = cx - half;
    this.cam.right = cx + half;
    this.cam.top = cy + (half * h) / w;
    this.cam.bottom = cy - (half * h) / w;
    this.cam.updateProjectionMatrix();
    this.key.position.set(4.5 - 3, 9, 4 + 6);
    this.key.target.position.set(4.5, 0, 4);

    const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    r.shadowMap.enabled = false;
    r.setRenderTarget(rt);
    r.setClearColor(0x000000, 0);
    r.clear();
    r.render(this.scene, this.cam);
    const buf = new Uint16Array(w * h * 4);
    r.readRenderTargetPixels(rt, 0, 0, w, h, buf);
    rt.dispose();
    this.scene.remove(o);

    world.uShop.value.copy(keep.shop);
    keep.tubes.forEach((t, i) => world.uTubes.value[i].copy(t));
    world.uPower.value = keep.power;
    world.uBus.value.copy(keep.bus);
    world.uHead.value = keep.head;
    r.shadowMap.enabled = keep.shadow;
    r.setClearColor(keep.clear, keep.alpha);
    r.setRenderTarget(keep.target);

    const half2 = THREE.DataUtils.fromHalfFloat;
    const srgb = (c: number) => (c <= 0.0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - 0.055);
    const out = new Uint8ClampedArray(w * h * 4);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = ((h - 1 - y) * w + x) * 4;
      const j = (y * w + x) * 4;
      if (half2(buf[i + 3]) < 0.4) continue;
      let c = [half2(buf[i]), half2(buf[i + 1]), half2(buf[i + 2])];
      const g = c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114;
      const k = 1 / (1 + Math.max(Math.max(...c) - 0.8, 0) * 0.55);
      c = c.map((q) => srgb(Math.min(1, Math.max(0, g + (q - g) * 1.12) * k)));
      for (let q = 0; q < 3; q++) out[j + q] = Math.round(Math.round(c[q] * 31) * (255 / 31));
      out[j + 3] = 255;
    }
    if (s.outline !== null) {
      const c = new THREE.Color(s.outline ?? '#0b1f1b');
      const src = out.slice();
      const solid = (x: number, y: number) => x >= 0 && y >= 0 && x < w && y < h && src[(y * w + x) * 4 + 3] > 0;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
        if (solid(x, y) || !(solid(x - 1, y) || solid(x + 1, y) || solid(x, y - 1) || solid(x, y + 1))) continue;
        const j = (y * w + x) * 4;
        const hex = c.getHex(THREE.SRGBColorSpace);
        out[j] = (hex >> 16) & 255;
        out[j + 1] = (hex >> 8) & 255;
        out[j + 2] = hex & 255;
        out[j + 3] = 255;
      }
    }
    return this.encode(out, w, h);
  }
}
