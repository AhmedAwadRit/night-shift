// Ties the night, the picture, the sound and the interface together.
import * as THREE from 'three';
import { Coach } from './coach';
import { Controls } from './core/input';
import { loadSettings, storeSettings, type Settings } from './core/settings';
import { Sound } from './audio/sound';
import { PRODUCTS } from './sim/data/products';
import { SPECIES } from './sim/data/species';
import { Bot, dayShift, DECENT, EXPERT, NOVICE } from './sim/bot';
import { Night } from './sim/night';
import { Rng } from './sim/rng';
import { dims, load, newSave, spotZ, SPOT_X, store, type Save } from './sim/shop';
import type { Ev, Guest, Input, Target } from './sim/types';
import { Hud } from './ui/hud';
import { h, pic } from './ui/el';
import { Photographer } from './view/photo';
import { World } from './view/world';

export class Game {
  readonly world: World;
  readonly photo: Photographer;
  readonly settings: Settings = loadSettings();
  readonly sound: Sound;
  readonly controls: Controls;
  readonly ui = document.getElementById('ui')!;
  readonly hud: Hud;
  save: Save;
  night: Night | null = null;
  coach: Coach | null = null;
  /** Something is open on top and the shop should wait. */
  paused = false;
  private bot: Bot | null = null;
  private slow = 1;
  private slowFor = 0;
  private focus: { x: number; z: number; view: number; t: number } | null = null;
  private speed = 1;
  private readonly a = new THREE.Vector3();
  private readonly b = new THREE.Vector3();
  private readonly q = new URLSearchParams(location.search);

  constructor() {
    this.save = this.q.has('fresh') || this.q.has('night') ? newSave(7) : load() ?? newSave(Date.now() & 0xffff);
    if (this.q.has('night')) this.jump(Number(this.q.get('night')));
    this.world = new World(document.getElementById('view') as HTMLCanvasElement);
    this.photo = new Photographer(this.world.stage.pipe.renderer);
    this.sound = new Sound(this.settings);
    this.controls = new Controls(document.getElementById('view')!);
    this.hud = new Hud(this.ui, this.world, this.photo, this.settings);
    this.speed = Number(this.q.get('speed') ?? 1);
    this.wire();
    this.resize();
    addEventListener('resize', () => this.resize());
  }

  /** Dev only: play earlier nights without a picture, to arrive somewhere later on. */
  private jump(to: number): void {
    const skill = { novice: NOVICE, decent: DECENT, expert: EXPERT }[this.q.get('skill') ?? 'decent'] ?? DECENT;
    const rng = new Rng(11);
    while (this.save.night < to) {
      dayShift(this.save);
      const n = new Night(this.save, this.save.night * 91 + 5);
      const b = new Bot(n, skill, rng);
      for (let i = 0; i < 60 * 900 && n.phase !== 'over'; i++) {
        n.update(1 / 30, b.step(1 / 30));
        n.events.length = 0;
      }
      n.finish();
    }
    dayShift(this.save);
    this.save.taught.push('basics', 'late', 'empty', 'wrong');
  }

  private wire(): void {
    const c = this.controls;
    c.onTouch = (on) => this.hud.setTouch(on);
    c.onTap = (x, y) => this.tap(x, y);
    this.hud.onTag = () => {
      const t = this.night?.clerk.target;
      if (t && this.night) this.night.interact(t);
    };
    this.hud.onHand = (i) => {
      const H = this.night?.clerk.hands;
      if (H) H.push(...H.splice(i, 1));
    };
    this.hud.mopKey.addEventListener('click', () => {
      c.mopLock = !c.mopLock;
      this.hud.mopKey.classList.toggle('on', c.mopLock);
      this.hud.mopKey.blur();
    });
    this.hud.skipKey.addEventListener('click', () => c.press('skip'));
  }

  resize(): void {
    const p = this.world.stage.pipe;
    p.targetHeight = this.settings.detail;
    p.resize();
    const dpr = window.devicePixelRatio || 1;
    // Lettering never drops below a comfortable size, whatever the picture does.
    const min = Math.ceil((this.settings.bigText ? 1.9 : 1.4) * dpr);
    const dev = Math.max(this.settings.bigText ? Math.ceil(p.scale * 1.25) : p.scale, min);
    const u = dev / dpr;
    document.documentElement.style.setProperty('--u', `${u}px`);
    this.ui.classList.toggle('narrow', innerWidth / u < 430);
    this.hud.size(u, dpr, innerWidth, innerHeight);
  }

  // ------------------------------------------------------------- the night

  startNight(): void {
    const q = this.q;
    this.world.setSave(this.save);
    const n = new Night(this.save, q.has('seed') ? Number(q.get('seed')) : this.save.seed * 31 + this.save.night * 977);
    this.night = n;
    this.world.startNight(n);
    this.hud.reset(this.save.money);
    this.hud.show(true);
    this.coach = new Coach(n, this.save, this.hud, () => this.controls.touch);
    this.coach.onReveal = (g) => this.reveal(g);
    this.frame(true);
    const b = q.get('bot');
    this.bot = b ? new Bot(n, { novice: NOVICE, decent: DECENT, expert: EXPERT }[b] ?? DECENT, new Rng(5)) : null;
  }

  private reveal(g: Guest): void {
    this.slow = 0.3;
    this.slowFor = 2.4;
    this.focus = { x: g.x + 0.5, z: g.z + 1.0, view: 4.4, t: 2.4 };
    this.sound.sfx('reveal');
  }

  private frame(cut = false): void {
    const n = this.night;
    const s = this.world.stage;
    const dm = dims(this.save);
    const k = Math.max(dm.w / 9, dm.d / 8);
    const cx = dm.w / 2 - 0.25;
    const cz = dm.d / 2 - 0.55;
    const c = n?.clerk;
    const f = this.focus;
    const w = f
      ? { x: f.x, z: f.z, y: 0.4, view: f.view, yaw: 28, pitch: 35 }
      : { x: cx + (c ? (c.x - cx) * 0.12 : 0), z: cz + (c ? (Math.max(-1, c.z) - cz) * 0.14 : 0), y: 0.6, view: 8.3 * (0.35 + 0.65 * k), yaw: 28, pitch: 35 };
    if (c && c.outside && c.z < 0) Object.assign(w, { x: 5, z: -0.6, view: 7.4 });
    s.ease = f ? 5 : 3;
    if (cut) s.cut(w);
    else Object.assign(s.want, w);
  }

  // ------------------------------------------------------------- pointer

  private readonly px = { x: 0, y: 0 };

  /** The usable thing nearest to a point on the screen. */
  private under(x: number, y: number): Target | null {
    const n = this.night!;
    const u = this.hud.u;
    let best: Target | null = null;
    let bd = 24 * u;
    const near = (t: Target, wx: number, wy: number, wz: number, r = 1) => {
      this.world.stage.project(this.a.set(wx, wy, wz), this.px);
      const d = Math.hypot(this.px.x - x, (this.px.y - y) * 0.8) / r;
      if (d < bd) [bd, best] = [d, t];
    };
    for (const g of n.guests) if (g.state === 'waiting' || g.state === 'stranded') {
      near({ kind: 'guest', guest: g }, g.x, 1.1, g.z, 1.1);
      near({ kind: 'guest', guest: g }, g.x, 0.5, g.z, 1.1);
    }
    for (const s of n.slots) {
      if (s.uid < 0) near({ kind: 'slot', ref: s }, s.x + 0.1, 1.7, s.z);
      else {
        near({ kind: 'slot', ref: s }, s.x, 0.5, s.z + 0.2);
        if (s.kind === 'fridge' || s.kind === 'coffee' || s.kind === 'grill') near({ kind: 'slot', ref: s }, s.x, 1.2, s.z + 0.2);
      }
    }
    near({ kind: 'stock' }, 0.2, 1, n.dm.d - 0.85, 1.2);
    if (n.clerk.hands.includes('bulb')) n.tubes.forEach((v, i) => v < 0.5 && near({ kind: 'tube', i }, n.tubeAt[i][0], 0, n.tubeAt[i][1], 1.6));
    if (n.clerk.hands.includes('salt')) for (const o of n.zones) if (o.kind === 'ice') near({ kind: 'ice', zone: o }, o.x, 0, o.z, 1.8);
    if (n.phase === 'last' && n.bus.phase === 'open') {
      near({ kind: 'board' }, 7.9, 1, -3.4, 2.4);
      near({ kind: 'stay' }, 1.4, 1, 1.4, 1.2);
    }
    return best;
  }

  private tap(x: number, y: number): void {
    const n = this.night;
    if (!n || this.paused || n.frozen) return;
    const t = this.under(x, y);
    if (t) {
      n.walkTo(0, 0, t);
      return;
    }
    if (this.world.stage.pick(x, y, this.b)) n.walkTo(this.b.x, this.b.z);
  }

  /** Holding the button down leads the clerk around by the pointer. */
  private lead(inp: Input): void {
    const c = this.controls;
    const n = this.night;
    if (!n || !c.hold || !c.dragging) return;
    if (!this.world.stage.pick(c.hold.x, c.hold.y, this.b)) return;
    const dx = this.b.x - n.clerk.x;
    const dz = this.b.z - n.clerk.z;
    const d = Math.hypot(dx, dz);
    if (d < 0.22) return;
    const k = Math.min(1, d * 1.6);
    inp.mx = (dx / d) * k;
    inp.mz = (dz / d) * k;
  }

  // ------------------------------------------------------------- what just happened

  private handle(e: Ev): void {
    const w = this.world;
    const n = this.night!;
    const fx = w.fx;
    const S = this.sound;
    const hand = () => w.clerk!.handsAt(this.a);
    const counter = (g: Guest) => this.b.set(g.spot >= 0 ? 1.7 : g.x, 1.25, g.spot >= 0 ? spotZ(g.spot, n.dm) : g.z);
    switch (e.e) {
      case 'bus-coming':
        S.sfx('bus-in');
        break;
      case 'bus-stop':
        S.sfx('bus-stop');
        break;
      case 'bus-honk':
        S.sfx('honk');
        if (n.plan.length) this.coach?.tip('late', 'The driver won’t wait. Anyone who isn’t served in time misses the bus.', 6);
        break;
      case 'bus-shut':
        S.sfx('bus-shut');
        break;
      case 'bus-gone':
        S.sfx('bus-out');
        break;
      case 'alight':
        S.sfx('step', { pitch: 0.8 });
        break;
      case 'ask':
        S.sfx(`voice-${e.g.species}`);
        break;
      case 'take':
        w.count(e.id);
        fx.fly(e.id, w.slotPoint(e.ref).clone(), () => hand(), 0.16, 0.2);
        S.sfx('take');
        break;
      case 'putback':
        w.count(e.id);
        if (e.ref) fx.fly(e.id, hand().clone(), w.slotPoint(e.ref).clone(), 0.24, 0.5);
        S.sfx('putback');
        break;
      case 'empty':
        S.sfx('no');
        this.coach?.tip('empty', e.ref.kind === 'coffee' || e.ref.kind === 'grill' ? 'It needs a moment. The light goes green when it’s ready.' : 'That shelf is empty. Fetch a crate from the stockroom door at the end of the counter, and carry it over.', 8);
        break;
      case 'full':
        S.sfx('no');
        break;
      case 'broke':
        S.sfx('no');
        this.hud.tell(['No money for stock'], true, 2.5);
        break;
      case 'crate':
        S.sfx(e.on ? 'crate' : 'drop');
        break;
      case 'restock': {
        const id = e.ref.state.product!;
        w.count(id);
        fx.fly(id, hand().clone(), w.slotPoint(e.ref).clone(), 0.2, 0.4);
        S.sfx('restock');
        this.hud.pay(w.slotPoint(e.ref, this.b).setY(1.3), -e.cost);
        break;
      }
      case 'ready':
        w.count(e.ref.state.product!);
        S.sfx('ready');
        break;
      case 'refuse':
        S.sfx('refuse');
        S.sfx(`voice-${e.g.species}`);
        this.coach?.tip('wrong', 'Wrong thing, but listen: what they say next is a clue.', 7);
        break;
      case 'serve': {
        const g = e.g;
        fx.fly(e.id, hand().clone(), counter(g).clone().setX(g.x), 0.2, 0.45);
        S.sfx('till', { pitch: 1 + Math.min(8, e.streak) * 0.04 });
        if (e.perfect) S.sfx('perfect', { pitch: 1 + Math.min(8, e.streak) * 0.06 });
        this.hud.pay(counter(g), e.price, e.tip ? `+€${e.tip % 1 ? e.tip.toFixed(2) : e.tip} tip` : '');
        fx.burst(counter(g).x, 1.15, this.b.z, { n: e.perfect ? 14 : 6, colors: ['#ffe14a', '#fff6c8', '#ffb21e'], speed: 1.1, up: 2.6, life: 0.6, size: 0.045 });
        if (e.perfect && e.streak % 5 === 0) w.clerk?.cheer();
        break;
      }
      case 'impulse':
        w.count(e.id);
        this.hud.pay(this.b.set(e.ref.x, 1.2, e.ref.z), e.price);
        S.sfx('coin');
        break;
      case 'coin':
        this.hud.pay(this.b.set(e.x, 1.5, e.z), e.amount);
        S.sfx('coin');
        break;
      case 'harm':
        S.sfx('harm');
        break;
      case 'incident':
        this.incident(e.g);
        break;
      case 'tube':
        w.flicker(e.i);
        S.sfx(e.on ? 'tube-on' : 'tube-off');
        if (!e.on) this.coach?.tip('tube', 'That light is out, and an unlit floor shows nothing. Bring a light bulb and stand under it.', 9);
        break;
      case 'knock':
        w.count(e.id);
        fx.fly(e.id, w.slotPoint(e.ref).clone(), this.b.set(e.ref.x + (Math.random() - 0.5) * 1.4, 0.05, e.ref.z + 0.6).clone(), 0.5, 0.5);
        S.sfx('drop');
        break;
      case 'power':
        S.sfx(e.on ? 'power-on' : 'power-off');
        break;
      case 'strand':
        this.hud.tell([pic(this.photo.product(PRODUCTS.coffee.id, 28)), 'Somebody missed their bus'], true);
        S.sfx('strand');
        this.coach?.tip('strand', 'They’ll wait a while. Bring them what they need and they’ll lend a hand until morning.', 9);
        break;
      case 'help':
        S.sfx('help');
        break;
      case 'walkout':
        this.hud.tell(['Somebody gave up waiting'], true);
        S.sfx('no');
        break;
      case 'learned':
        this.hud.tell([pic(this.photo.product(SPECIES[e.species].wants[e.need]!.item, 28)), 'Added to your notes'], false, 2.6);
        break;
      case 'salted':
        S.sfx('restock');
        break;
      case 'dawn':
        S.sfx('dawn');
        break;
      case 'over':
        this.close();
        break;
      default:
        break;
    }
  }

  private incident(g: Guest): void {
    const st = this.world.stage;
    if (this.settings.shake) st.shake({ person: 0, moth: 0.2, reservoir: 0.55, beetroot: 0.25, pigeons: 0.6, frost: 0.4, statue: 0.5, fossil: 0.9, signal: 0.45 }[g.species]);
    this.sound.sfx(`incident-${g.species}`);
  }

  private close(): void {
    const r = this.night!.finish();
    store(this.save);
    console.log('night over', r);
    this.world.endNight();
    this.night = null;
    this.startNight();
  }

  // ------------------------------------------------------------- every frame

  run(): void {
    let last = performance.now();
    const step = (now: number) => {
      const real = Math.min(0.05, (now - last) / 1000);
      last = now;
      this.tick(real);
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  tick(real: number): void {
    const n = this.night;
    const inp = this.controls.read(THREE.MathUtils.degToRad(this.world.stage.shot.yaw));
    let dt = real;
    if (this.slowFor > 0) {
      this.slowFor -= real;
      dt *= this.slow;
    }
    if (this.focus && (this.focus.t -= real) <= 0) this.focus = null;
    if (n && !this.paused) {
      this.lead(inp);
      const reps = Math.max(1, Math.round(this.speed));
      for (let i = 0; i < reps && this.night === n; i++) {
        n.update(dt, this.bot ? this.bot.step(dt) : inp);
        for (const e of n.events.splice(0)) if (this.night === n) this.handle(e);
      }
      this.coach?.update(dt);
      this.hud.setSkip(n.phase === 'shift' && n.bus.phase === 'away' && n.bus.wait > 3 && !n.guests.some((g) => g.state !== 'helping' && g.state !== 'leaving') && n.save.taught.includes('basics'));
    }
    this.world.calm = !this.settings.flicker;
    this.frame();
    this.world.update(this.paused ? 0 : dt, real);
    if (this.night) this.hud.update(real, this.night);
    this.world.stage.render();
  }

  /** Dev only: run the clock forward without drawing every frame of it. */
  skip(secs: number, until?: (n: Night) => boolean): string {
    const n = this.night;
    if (!n) return 'no night';
    const inp: Input = { mx: 0, mz: 0, mop: false, act: false, cycle: 0, skip: false };
    let t = 0;
    for (; t < secs && this.night === n && !until?.(n); t += 1 / 30) {
      n.update(1 / 30, this.bot ? this.bot.step(1 / 30) : inp);
      for (const e of n.events.splice(0)) if (this.night === n) this.handle(e);
      this.coach?.update(1 / 30);
      this.world.fx.update(1 / 30);
      for (const g of n.guests) this.world.guest(g)?.update(1 / 30, n, this.world.fx);
    }
    this.tick(1 / 60);
    return JSON.stringify({ t: t.toFixed(1), bus: [n.bus.i, n.bus.phase, n.bus.left.toFixed(1)], g: n.guests.map((g) => [g.species, g.state, g.spot, g.says?.text]) });
  }

  keep(): void {
    store(this.save);
    storeSettings(this.settings);
  }
}
void h;
void SPOT_X;
