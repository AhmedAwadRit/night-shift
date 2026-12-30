// Ties the nights, the days, the picture, the sound and the interface together.
import * as THREE from 'three';
import { Sound, type Mood } from './audio/sound';
import { Coach } from './coach';
import { Controls } from './core/input';
import { Pace } from './core/pace';
import { loadSettings, storeSettings, type Settings } from './core/settings';
import { Bot, dayShift, DECENT, EXPERT, NOVICE } from './sim/bot';
import { SPECIES, type Species } from './sim/data/species';
import { AFTER_LEFT, AFTER_STAYED, ENDING_GO, ENDING_STAY, FLOAT_NOTE, FOUND_NOTES, LAST_NOTE, NOTES, REVEAL, type Note } from './sim/data/story';
import { nightSeed, topUp } from './sim/day';
import { BUS, Night } from './sim/night';
import { Rng } from './sim/rng';
import { deliver, dims, load, newSave, spotZ, store, wipe, type Save } from './sim/shop';
import type { Ev, Guest, Input, Target } from './sim/types';
import { Day } from './ui/day';
import { pic } from './ui/el';
import { Hud } from './ui/hud';
import { openNotes } from './ui/notes';
import { openKeepsake, openNote, openReceipt, openSettings } from './ui/sheets';
import { Stack } from './ui/stack';
import { Lines, Title } from './ui/title';
import { Photographer } from './view/photo';
import type { Shot } from './view/stage';
import { World } from './view/world';

type Mode = 'title' | 'night' | 'after' | 'day' | 'ending';

const FRONT: Shot = { x: 4.4, y: 2.15, z: 0, yaw: 192, pitch: 5, view: 7.6 };
/** The d-pad isn't here: it goes through the stick, which knows how to repeat. */
const PAD: Record<string, string> = { a: 'Enter', b: 'Escape', x: 'KeyR', y: 'KeyM', lb: 'KeyQ', rb: 'KeyQ', start: 'Escape', select: 'Tab' };
const DEV = import.meta.env.DEV;

export class Game {
  readonly world: World;
  readonly photo: Photographer;
  readonly settings: Settings = loadSettings();
  readonly sound: Sound;
  readonly controls: Controls;
  readonly ui = document.getElementById('ui')!;
  readonly hud: Hud;
  readonly stack: Stack;
  readonly title: Title;
  readonly day: Day;
  readonly lines: Lines;
  save: Save;
  mode: Mode = 'title';
  night: Night | null = null;
  coach: Coach | null = null;
  private saved: Save | null = null;
  private bot: Bot | null = null;
  private slow = 1;
  private slowFor = 0;
  private focus: { x: number; z: number; view: number; t: number } | null = null;
  private speed = 1;
  private readonly a = new THREE.Vector3();
  private readonly b = new THREE.Vector3();
  private readonly q = new URLSearchParams(DEV ? location.search : '');
  /** Dev runs from the address bar never touch the real save. */
  private readonly scratch = ['night', 'day', 'fresh', 'bot'].some((k) => this.q.has(k));
  private readonly gifts: { species: Species; g: Guest }[] = [];
  private readonly view = document.getElementById('view') as HTMLCanvasElement;
  private met: Species | null = null;
  private poor = false;
  private pace!: Pace;
  private room = { right: 0, bottom: 0 };
  private end: { kind: 'left' | 'stayed'; t: number; said: boolean; shot: Shot } | null = null;

  constructor() {
    this.saved = this.scratch ? null : load();
    this.save = this.saved ?? newSave(this.scratch ? 7 : Date.now() & 0xffff);
    if (DEV && this.q.has('night')) this.jump(Number(this.q.get('night')), true);
    if (DEV && this.q.has('day')) this.jump(Number(this.q.get('day')), false);
    const view = this.view;
    this.world = new World(view);
    this.photo = new Photographer(this.world.stage.pipe.renderer);
    this.sound = new Sound(this.settings);
    this.sound.where = (x, z) => this.pan(x, z);
    this.controls = new Controls(view);
    this.hud = new Hud(this.ui, this.world, this.photo, this.settings);
    this.title = new Title(this.ui, { start: () => this.play(), settings: () => this.menu(), move: () => this.sound.sfx('move') });
    this.day = new Day({
      ui: this.ui, world: this.world, photo: this.photo, sound: this.sound, settings: this.settings,
      save: () => this.save, touch: () => this.controls.touch, open: () => this.openUp(), menu: () => this.menu(), notes: () => this.notes(),
      keep: () => {
        this.persist();
        this.measure();
      },
    });
    this.lines = new Lines(this.ui);
    this.stack = new Stack(this.ui);
    this.speed = Number(this.q.get('speed') ?? 1);
    this.world.onTubeOff = (i) => this.sound.sfx('tube-off', { gain: 0.7, pitch: 1 + i * 0.03 });
    this.wire();
    const p = this.q.get('thrift');
    this.pace = new Pace((k) => {
      this.world.stage.pipe.thrift = k;
      this.resize();
    }, DEV && p !== null ? Number(p) : null);
    this.resize();
    addEventListener('resize', () => this.resize());
  }

  begin(): void {
    if (this.q.has('night') || this.q.has('fresh') || this.q.has('bot')) this.startNight();
    else if (this.q.has('day')) this.openDay();
    else this.openTitle();
    this.world.stage.fade = 0;
    this.run();
  }

  /** Dev only: play earlier nights without a picture, to arrive somewhere later on. */
  private jump(to: number, stocked: boolean): void {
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
    if (stocked) dayShift(this.save);
    this.save.taught.push('basics', 'late', 'empty', 'wrong');
  }

  private wire(): void {
    const c = this.controls;
    c.onFirst = () => this.sound.unlock();
    c.onTouch = (on) => {
      this.hud.setTouch(on);
      // Not straight away: the press that told us is still landing on a button.
      setTimeout(() => this.mode === 'day' && !this.cue && this.day.paint(), 350);
    };
    this.hud.setTouch(c.touch);
    c.onTap = (x, y) => this.tap(x, y);
    c.onKey = (code, e) => this.key(code, e.shiftKey);
    c.onPad = (b) => {
      const code = PAD[b];
      if (!code) return false;
      // While serving, the pad drives the clerk. Only the menu buttons mean anything else.
      if (this.mode === 'night' && !this.stack.depth && b !== 'start' && b !== 'select') return false;
      return this.key(code, b === 'lb') || true;
    };
    c.onPoint = (k, x, y) => {
      if (this.mode === 'day' && !this.stack.depth && !this.cue) this.day.point(k, x, y);
      else if (k === 'hover') this.view.style.cursor = this.mode === 'night' && !c.touch && !this.cue && !this.night?.frozen && this.under(x, y) ? 'pointer' : '';
    };
    this.stack.onChange = (n) => {
      c.release();
      this.ui.classList.toggle('sheet-up', n > 0);
      this.sound.duck(n > 0 && this.mode === 'night');
      if (n) this.sound.sfx('open');
    };
    this.stack.onMove = () => this.sound.sfx('move');
    this.stack.onShut = () => this.sound.sfx('shut');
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
    this.hud.bookKey.addEventListener('click', () => {
      this.hud.bookKey.blur();
      this.notes();
    });
    this.hud.skipKey.addEventListener('click', () => {
      this.hud.skipKey.blur();
      c.press('skip');
    });
    this.hud.menuKey.addEventListener('click', () => {
      this.hud.menuKey.blur();
      this.menu();
    });
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && this.mode === 'night' && !this.stack.depth && !this.bot && !this.cue) this.menu();
      this.sound.hush(document.hidden);
    });
  }

  resize(): void {
    const p = this.world.stage.pipe;
    p.targetHeight = this.settings.detail;
    p.resize();
    const dpr = window.devicePixelRatio || 1;
    // Lettering never drops below a comfortable size, whatever the picture does.
    const min = Math.ceil((this.settings.bigText ? 1.9 : 1.4) * dpr);
    const dev = Math.max(this.settings.bigText ? Math.ceil(p.proper * 1.25) : p.proper, min);
    const u = dev / dpr;
    document.documentElement.style.setProperty('--u', `${u}px`);
    this.ui.classList.toggle('narrow', innerWidth / u < 430);
    this.ui.classList.toggle('thin', innerWidth / u < 330);
    this.ui.classList.toggle('short', innerHeight / u < 300 && innerWidth / u >= 430);
    this.hud.size(u, dpr, innerWidth, innerHeight);
    this.title.size(u, dpr, innerWidth);
    this.measure();
  }

  /** The panel hides part of the shop; the camera makes do with the rest. */
  private measure(): void {
    if (this.day.on) this.room = this.day.inset();
  }

  private persist(): void {
    if (!this.scratch && this.mode !== 'night' && this.mode !== 'title') store(this.save);
  }

  // ------------------------------------------------------------- from one scene to the next

  /** Waiting for the picture to go dark. */
  private cue: (() => void) | null = null;
  private bright = 1;

  private cutTo(f: () => void): void {
    if (this.cue) return;
    this.cue = f;
    this.controls.release();
    this.ui.classList.add('cut');
  }

  private fader(dt: number): void {
    const s = this.world.stage;
    const want = this.cue ? 0 : this.bright;
    const k = dt * (this.cue ? 3.6 : 2.2);
    s.fade = s.fade < want ? Math.min(want, s.fade + k) : Math.max(want, s.fade - k);
    if (this.cue && s.fade <= 0) {
      const f = this.cue;
      this.cue = null;
      this.bright = 1;
      f();
      this.pace.rest();
      this.ui.classList.remove('cut');
    }
  }

  openTitle(): void {
    this.mode = 'title';
    this.night = this.coach = this.bot = this.end = this.focus = null;
    if (!this.scratch) this.saved = load();
    this.save = this.saved ?? newSave(Date.now() & 0xffff);
    this.stack.clear();
    this.lines.close();
    this.day.close();
    this.hud.show(false);
    this.world.setSave(this.save);
    this.world.startDay(0);
    this.world.front(true);
    this.title.open(this.saved, this.controls.touch);
    this.sound.scene('title');
    this.frame(true);
  }

  private play(): void {
    if (this.cue) return;
    this.sound.sfx('start');
    this.cutTo(() => {
      this.title.close();
      if (this.saved) this.openDay();
      else {
        this.startNight();
        this.note(NOTES[1], () => {}, 'Pick up the mop');
      }
    });
  }

  startNight(): void {
    this.mode = 'night';
    this.day.close();
    this.world.front(false);
    this.world.setSave(this.save);
    const n = new Night(this.save, this.q.has('seed') ? Number(this.q.get('seed')) : nightSeed(this.save), this.settings.relaxed);
    this.night = n;
    this.world.startNight(n);
    this.hud.reset(this.save.money);
    this.hud.show(true);
    this.coach = new Coach(n, this.save, this.hud, () => this.controls.touch);
    this.coach.onReveal = (g) => this.reveal(g);
    this.focus = null;
    this.gifts.length = 0;
    this.sound.scene('night', this.save.night, this.save.fixtures.some((f) => f.kind === 'jukebox'));
    this.frame(true);
    const b = this.q.get('bot');
    this.bot = DEV && b ? new Bot(n, { novice: NOVICE, decent: DECENT, expert: EXPERT }[b] ?? DECENT, new Rng(5)) : null;
  }

  /** Dawn: pay out, print the receipt, lock the door. */
  private closeUp(): void {
    const r = this.night!.finish();
    if (this.bot && !this.q.has('stop')) {
      dayShift(this.save);
      this.startNight();
      return;
    }
    this.mode = 'after';
    this.poor = topUp(this.save);
    this.persist();
    this.hud.show(false);
    this.sound.scene('dawn');
    this.world.lightsOut();
    const till = { ...this.save, money: this.poor ? 0 : this.save.money };
    openReceipt(this.stack, r, till, this.controls.touch, () => this.sound.sfx('print'), () => this.cutTo(() => this.openDay()));
  }

  openDay(): void {
    this.mode = 'day';
    this.night = this.coach = null;
    this.focus = null;
    this.hud.show(false);
    this.world.setSave(this.save);
    this.world.front(false);
    this.world.startDay();
    this.day.open();
    this.measure();
    this.frame(true);
    this.sound.scene('day');
    this.mail();
  }

  private openUp(): void {
    if (this.cue) return;
    this.sound.sfx('open-up');
    this.cutTo(() => {
      deliver(this.save);
      this.persist();
      this.startNight();
    });
  }

  private note(n: Note, done: () => void, label?: string): void {
    openNote(this.stack, n, this.controls.touch, done, label);
  }

  /** Whatever Odete left on the till, oldest news first. */
  private mail(): void {
    const s = this.save;
    const q: Note[] = [];
    const once = (id: string) => !s.taught.includes(id) && !!s.taught.push(id);
    const after = s.ended && once('after');
    if (after) q.push(s.ended === 'left' ? AFTER_LEFT : AFTER_STAYED);
    if (this.poor) q.push(FLOAT_NOTE);
    this.poor = false;
    // The morning after an ending is about that. Her usual note can wait a day.
    const due = after ? undefined : [s.night - 1, s.night].find((k) => NOTES[k] && once(`note-${k}`));
    if (due) q.push(NOTES[due]);
    for (const sp of s.found) if (FOUND_NOTES[sp] && once(`found-${sp}`)) q.push({ text: FOUND_NOTES[sp]! });
    if (s.found.length >= 7 && !s.revealed) {
      s.revealed = true;
      q.push({ text: REVEAL });
    }
    if (s.found.length >= 8 && !s.ended && once('last')) q.push({ text: LAST_NOTE.replace('{name}', s.name || 'Nights') });
    this.persist();
    const next = () => {
      const n = q.shift();
      if (n) this.note(n, next, q.length ? 'There’s another one' : undefined);
    };
    next();
  }

  // ------------------------------------------------------------- the last bus

  private finale(kind: 'left' | 'stayed'): void {
    const n = this.night!;
    this.mode = 'ending';
    this.hud.show(false);
    this.world.mark(null);
    n.finish();
    this.persist();
    if (kind === 'left') this.world.clerk!.root.visible = false;
    this.world.sky = 0.45;
    this.sound.scene('ending');
    this.end = { kind, t: 0, said: false, shot: { ...this.world.stage.want } };
  }

  private ending(dt: number): void {
    const e = this.end!;
    const n = this.night!;
    const b = n.bus;
    e.t += dt;
    b.t += dt;
    if (b.phase === 'open' && e.t > (e.kind === 'left' ? 1.2 : 2.6)) {
      b.phase = 'shut';
      b.t = 0;
      this.sound.sfx('bus-shut');
    } else if (b.phase === 'shut' && b.t > 1.1) {
      b.phase = 'leaving';
      b.t = 0;
      this.sound.sfx('bus-out');
    } else if (b.phase === 'leaving' && b.t > 3.2) b.phase = 'done';
    if (b.phase === 'done' && !e.said) {
      e.said = true;
      const over = () => this.cutTo(() => this.openTitle());
      if (e.kind === 'left') this.cutTo(() => {
        this.world.front(true);
        e.shot = { ...FRONT, view: 7 };
        this.world.stage.cut(e.shot);
        this.bright = 0.5;
        this.lines.play(ENDING_GO, 1, over);
      });
      else {
        this.bright = 0.5;
        this.lines.play(ENDING_STAY, 0.6, over, (i) => {
          if (i === 4) this.world.clerk!.waving = true;
          if (i !== 2) return;
          // Out from behind the counter, onto the cleanest floor in town.
          const at = this.clearing();
          const a = (at.yaw * Math.PI) / 180;
          Object.assign(n.clerk, { x: at.x, z: at.z, vx: 0, vz: 0, speed: 0, heading: a, hands: [], crate: 0, mopping: false, slide: 0 });
          this.world.clerk!.split(this.save.style.apron, this.save.found);
          n.grime.splash(at.x + Math.sin(a) * 1.1, at.z + Math.cos(a) * 1.1, 3, -1, 1, n.rng);
          this.bright = 0.8;
          this.world.deep = 1;
          e.shot = { x: at.x + Math.sin(a) * 0.8, y: 0, z: at.z + Math.cos(a) * 0.8, yaw: at.yaw, pitch: 40, view: 4.1 };
          this.world.stage.cut(e.shot);
        });
      }
    }
    if (e.kind === 'left' && this.lines.open) e.shot.view += dt * 0.32;
  }

  // ------------------------------------------------------------- things that open on top

  private notes(): void {
    if (this.cue || this.stack.depth) return;
    openNotes(this.stack, this.save, this.photo, this.controls.touch);
  }

  private menu(): void {
    if (this.cue || this.stack.depth) return;
    const inNight = this.mode === 'night';
    const playing = inNight || this.mode === 'day';
    openSettings(this.stack, this.settings, this.controls.touch, {
      inNight,
      quit: playing ? () => this.cutTo(() => this.openTitle()) : undefined,
      wipe: this.mode === 'title' && this.saved ? () => {
        wipe();
        this.saved = null;
        this.save = newSave(Date.now() & 0xffff);
        this.cutTo(() => this.openTitle());
      } : undefined,
      changed: () => {
        storeSettings(this.settings);
        this.sound.apply();
        this.resize();
      },
    });
  }

  private gift(): void {
    const x = this.gifts[0];
    const n = this.night;
    if (!x || !n) return;
    n.frozen = true;
    this.focus = { x: x.g.x + 0.4, z: x.g.z + 0.7, view: 4.3, t: 1e9 };
    this.sound.sfx('keepsake');
    const take = (name: string) => {
      if (x.species === 'signal' && name) this.save.name = name;
      this.world.clerk?.addKeepsake(x.species);
      this.world.clerk?.cheer();
      this.gifts.shift();
      this.focus = null;
      n.frozen = false;
      if (this.gifts.length) this.gift();
    };
    if (this.bot && !this.q.has('stop')) take('Bo');
    else setTimeout(() => {
      if (this.night === n && this.mode === 'night') openKeepsake(this.stack, x.species, this.photo, this.controls.touch, this.save.name, take);
    }, 1300);
  }

  private key(code: string, shift = false): boolean {
    if (this.cue) return true;
    if (this.stack.depth) return this.stack.key(code, shift);
    if (this.lines.open) {
      if (code === 'Enter' || code === 'Space' || code === 'KeyE' || code === 'Escape') this.lines.next();
      return true;
    }
    switch (this.mode) {
      case 'title':
        return this.title.key(code, shift);
      case 'day':
        if (this.day.key(code, shift)) return true;
        if (code === 'Escape') this.menu();
        else if (code === 'KeyN') this.notes();
        else return false;
        return true;
      case 'night':
        if (this.night?.frozen) return true;
        if (code === 'Escape' || code === 'KeyP') this.menu();
        else if (code === 'Tab' || code === 'KeyN') this.notes();
        else return false;
        return true;
      default:
        return true;
    }
  }

  // ------------------------------------------------------------- the camera

  private reveal(g: Guest): void {
    this.slow = 0.3;
    this.slowFor = 2.4;
    this.focus = { x: g.x + 0.5, z: g.z + 1.0, view: 4.4, t: 2.4 };
    this.sound.sfx('reveal');
  }

  private wantShot(): Partial<Shot> {
    const s = this.world.stage;
    const dm = dims(this.save);
    if (this.mode === 'title') return FRONT;
    if (this.mode === 'ending' && this.end) return this.end.shot;
    if (this.mode === 'day') {
      // Fit the whole floor plan into whatever the panel leaves free.
      const W = innerWidth;
      const H = innerHeight;
      const yaw = 28;
      const pitch = 47;
      const c = Math.cos((yaw * Math.PI) / 180);
      const k = Math.sin((yaw * Math.PI) / 180);
      const p = Math.sin((pitch * Math.PI) / 180);
      const wide = (dm.w * c + dm.d * k + 1.7) / ((W - this.room.right) / H);
      const tall = ((dm.w * k + dm.d * c) * p + 2.2) / (1 - this.room.bottom / H);
      const view = Math.max(wide, tall);
      const right = (view * (this.room.right / H)) / 2;
      const down = (view * (this.room.bottom / H)) / 2 / p;
      return { x: dm.w / 2 + right * c + down * k, z: dm.d / 2 - right * k + down * c, y: 0.7, yaw, pitch, view: view / s.pull };
    }
    const f = this.focus;
    if (f) return { x: f.x, z: f.z, y: 0.4, view: f.view, yaw: 28, pitch: 35 };
    const n = this.night;
    const c = n?.clerk;
    if (c && c.outside && c.z < 0) return { x: 5, z: -0.6, y: 0.6, view: 7.4, yaw: 28, pitch: 35 };
    const k = Math.max(dm.w / 9, dm.d / 8);
    const cx = dm.w / 2 - 0.25;
    const cz = dm.d / 2 - 0.55;
    // An upright phone can't fit the whole floor, so the picture follows the clerk about more.
    // It also sits lower, nearer the thumbs, with the road filling the top.
    const tall = innerWidth < innerHeight;
    const side = tall ? 0.42 : 0.12;
    const along = innerHeight < 460 ? 0.4 : 0.14;
    const view = 8.3 * (0.35 + 0.65 * k);
    const up = tall ? (0.075 * view * s.pull) / Math.sin((35 * Math.PI) / 180) : 0;
    const yaw = (28 * Math.PI) / 180;
    return {
      x: cx + (c ? (c.x - cx) * side : 0) - Math.sin(yaw) * up,
      z: cz + (c ? (Math.max(-1, c.z) - cz) * along : 0) - Math.cos(yaw) * up,
      y: 0.6, view, yaw: 28, pitch: 35,
    };
  }

  private frame(cut = false): void {
    const s = this.world.stage;
    s.ease = this.focus ? 5 : 3;
    if (this.mode === 'night') this.world.deep = this.focus ? 1 : 0;
    const w = this.wantShot();
    if (cut) s.cut(w);
    else Object.assign(s.want, w);
  }

  /** The best stretch of open floor to stand somebody on and see them twice, whatever has been built in here. */
  private clearing(): { x: number; z: number; yaw: number } {
    const { nav, dm } = this.night!;
    let best = { x: 2.6, z: 1.8, yaw: 0 };
    let top = -1;
    for (let z = 1.4; z < dm.d - 1.8; z += 0.4) for (let x = 2.5; x < dm.w - 0.5; x += 0.5) for (const yaw of [0, 14, 28, -14]) {
      if (!nav.open(Math.floor(x), Math.floor(z), true)) continue;
      const sx = Math.sin((yaw * Math.PI) / 180);
      const cz = Math.cos((yaw * Math.PI) / 180);
      let s = -Math.hypot(x - 4.2, z - 3) * 1.2;
      // From the feet towards the camera: first the floor the reflection lies on, then whatever might stand in front of it.
      for (let t = 0; t <= 3.6; t += 0.4) for (const o of [-0.7, -0.35, 0, 0.35, 0.7]) {
        const px = x + sx * t + cz * o;
        const pz = z + cz * t - sx * o;
        const inside = pz < dm.d && px < dm.w;
        if (inside ? nav.open(Math.floor(px), Math.floor(pz), true) : t > 2.2) s += (t <= 2.2 ? 4 : 1) * (Math.abs(o) < 0.5 ? 2 : 1);
      }
      if (s > top) [top, best] = [s, { x, z, yaw }];
    }
    return best;
  }

  // ------------------------------------------------------------- pointer

  private readonly px = { x: 0, y: 0 };

  /** The usable thing at a point on the screen: people and small jobs first, then whatever it is on, then whatever it only just missed. */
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
    if (n.clerk.hands.includes('bulb')) n.tubes.forEach((v, i) => v < 0.5 && near({ kind: 'tube', i }, n.tubeAt[i][0], 0, n.tubeAt[i][1], 1.6));
    if (n.clerk.hands.includes('salt')) for (const o of n.zones) if (o.kind === 'ice') near({ kind: 'ice', zone: o }, o.x, 0, o.z, 1.8);
    if (n.phase === 'last' && n.bus.phase === 'open') {
      for (const wx of [BUS.off, BUS.on]) near({ kind: 'board', x: wx }, wx, 1, -3.4, 2.2);
      near({ kind: 'stay' }, 1.4, 1, 1.4, 1.2);
    }
    if (best && bd < 15 * u) return best;
    const on = this.world.at(x, y);
    const ref = on && n.slots.find((s) => s.uid === on.uid && s.index === on.index);
    if (ref) return { kind: 'slot', ref };
    for (const s of n.slots) {
      if (s.uid < 0) near({ kind: 'slot', ref: s }, s.x + 0.1, 1.7, s.z);
      else {
        near({ kind: 'slot', ref: s }, s.x, 0.5, s.z + 0.2);
        if (s.kind === 'fridge' || s.kind === 'coffee' || s.kind === 'grill') near({ kind: 'slot', ref: s }, s.x, 1.2, s.z + 0.2);
      }
    }
    for (const wy of [0.5, 1.1, 1.7]) near({ kind: 'stock' }, 0.1, wy, n.dm.d - 0.85, 1.2);
    return best;
  }

  private tap(x: number, y: number): void {
    const n = this.night;
    if (!n || this.mode !== 'night' || this.stack.depth || this.cue || n.frozen) return;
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

  /** A stick works like arrow keys in menus, with a repeat. */
  private stickAt = 0;
  private stick(real: number): void {
    const p = this.controls.pad;
    const on = Math.max(Math.abs(p.x), Math.abs(p.z)) > 0.55;
    this.stickAt = on ? this.stickAt - real : 0;
    if (!on || this.stickAt > 0) return;
    this.stickAt = 0.2;
    if (Math.abs(p.x) > Math.abs(p.z)) this.key(p.x > 0 ? 'ArrowRight' : 'ArrowLeft');
    else this.key(p.z > 0 ? 'ArrowUp' : 'ArrowDown');
  }

  // ------------------------------------------------------------- what just happened

  /** Where in the stereo picture something is. */
  private pan(x: number, z: number): number {
    this.world.stage.project(this.a.set(x, 1, z), this.px);
    return Math.max(-0.8, Math.min(0.8, (this.px.x / innerWidth) * 2 - 1)) * 0.7;
  }

  private portrait(sp: Species): HTMLImageElement {
    return pic(this.photo.species(sp, 34, 30, sp === 'pigeons' || sp === 'beetroot' ? undefined : 0.82), SPECIES[sp].name);
  }

  private handle(e: Ev): void {
    const w = this.world;
    const n = this.night!;
    const fx = w.fx;
    const S = this.sound;
    const hand = () => w.clerk!.handsAt(this.a);
    const say = (g: Guest, mood?: Mood, wait = 0) => S.voice(g.species, g.says?.text ?? '', this.pan(g.x, g.z), mood, wait, g.seed);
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
        S.sfx('chime', { gain: 0.8 });
        break;
      case 'ask':
        say(e.g);
        break;
      case 'talk':
        this.hud.nudge(e.g);
        say(e.g);
        break;
      case 'take':
        w.count(e.id);
        fx.fly(e.id, w.slotPoint(e.ref).clone(), () => hand(), 0.16, 0.2);
        S.sfx('take', { pan: this.pan(e.ref.x, e.ref.z) });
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
        if (e.on) this.coach?.tip('crate', 'Carry it to a shelf that’s running low and press the same button. You pay for what goes on.', 7);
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
        S.sfx('ready', { pan: this.pan(e.ref.x, e.ref.z) });
        break;
      case 'refuse':
        S.sfx('refuse');
        say(e.g, 'upset');
        this.coach?.tip('wrong', 'Wrong thing, but listen: what they say next is a clue.', 7);
        break;
      case 'serve': {
        const g = e.g;
        fx.fly(e.id, hand().clone(), counter(g).clone().setX(g.x), 0.2, 0.45);
        S.sfx('till', { pitch: 1 + Math.min(8, e.streak) * 0.04 });
        if (e.perfect) S.sfx('perfect', { step: Math.min(12, e.streak) });
        say(g, 'happy', 0.18);
        this.hud.pay(counter(g), e.price, e.tip ? `+€${e.tip % 1 ? e.tip.toFixed(2) : e.tip} tip` : '', true);
        fx.burst(counter(g).x, 1.15, this.b.z, { n: e.perfect ? 14 : 6, colors: ['#ffe14a', '#fff6c8', '#ffb21e'], speed: 1.1, up: 2.6, life: 0.6, size: 0.045 });
        if (e.perfect && e.streak % 5 === 0) {
          w.clerk?.cheer();
          S.sfx('streak');
        }
        break;
      }
      case 'impulse':
        w.count(e.id);
        this.hud.pay(this.b.set(e.ref.x, 1.2, e.ref.z), e.price);
        S.sfx('coin', { pan: this.pan(e.ref.x, e.ref.z) });
        break;
      case 'coin':
        this.hud.pay(this.b.set(e.x, 1.5, e.z), e.amount);
        S.sfx('coin', { pan: this.pan(e.x, e.z) });
        break;
      case 'harm':
        S.sfx('harm');
        say(e.g, 'upset');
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
        S.sfx('drop', { gain: 0.6 });
        break;
      case 'power':
        S.sfx(e.on ? 'power-on' : 'power-off');
        if (!e.on) this.coach?.tip('power', 'The whole street is dark. It comes back by itself, but nothing reflects until it does.', 7);
        break;
      case 'strand':
        this.hud.tell(['Somebody missed their bus'], true);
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
      case 'streak-lost':
        S.sfx('streak-lost');
        break;
      case 'met':
        this.met = e.species;
        break;
      case 'learned': {
        const item = pic(this.photo.product(SPECIES[e.species].wants[e.need]!.item, 28));
        this.hud.tell(this.met ? [this.portrait(this.met), item, 'New in your notes'] : [item, 'Added to your notes'], false, this.met ? 3.6 : 2.6);
        this.met = null;
        S.sfx('learned');
        break;
      }
      case 'trust': {
        if (e.level > 2) break;
        const many = e.species === 'pigeons';
        const what = e.level === 1 ? `remember${many ? '' : 's'} you` : `like${many ? '' : 's'} it here`;
        this.hud.tell([this.portrait(e.species), `The ${SPECIES[e.species].name.toLowerCase()} ${what}`], false, 4);
        S.sfx('trust');
        break;
      }
      case 'keepsake':
        this.gifts.push({ species: e.species, g: e.g });
        if (this.gifts.length === 1) this.gift();
        break;
      case 'salted':
        S.sfx('salt');
        break;
      case 'dawn':
        S.sfx('dawn');
        S.scene('dawn');
        break;
      case 'last-bus':
        S.sfx('bus-in');
        this.hud.say('There’s one more bus. Walk out to it, or stay behind the counter.');
        break;
      case 'board':
        this.finale('left');
        break;
      case 'stay':
        this.finale('stayed');
        break;
      case 'over':
        this.closeUp();
        break;
    }
  }

  private incident(g: Guest): void {
    const st = this.world.stage;
    if (this.settings.shake) st.shake({ person: 0, moth: 0.2, reservoir: 0.55, beetroot: 0.25, pigeons: 0.6, frost: 0.4, statue: 0.5, fossil: 0.9, signal: 0.45 }[g.species]);
    this.sound.sfx(`incident-${g.species}`, { pan: this.pan(g.x, g.z) });
    if (g.species === 'frost') this.coach?.tip('ice', 'It’s frozen the floor. You’ll slide on it. Road salt melts it.', 7);
  }

  // ------------------------------------------------------------- every frame

  run(): void {
    let last = performance.now();
    const step = (now: number) => {
      const gap = Math.max(0, now - last);
      const real = Math.min(0.1, gap / 1000);
      last = now;
      if (!document.hidden) this.pace.feed(gap);
      this.tick(real);
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  tick(real: number): void {
    const inp = this.controls.read(THREE.MathUtils.degToRad(this.world.stage.shot.yaw));
    if (this.mode !== 'night' || this.stack.depth) this.stick(real);
    this.fader(real);
    const n = this.night;
    const held = this.stack.depth > 0;
    let dt = real;
    if (this.slowFor > 0) {
      this.slowFor -= real;
      dt *= this.slow;
    }
    if (this.focus && (this.focus.t -= real) <= 0) this.focus = null;
    this.ui.classList.toggle('look', !!this.focus);
    if (n && this.mode === 'night' && !held) {
      this.lead(inp);
      // A long frame is worked through in short steps, so nothing tunnels and the clock stays honest.
      const cuts = Math.max(1, Math.ceil(dt / 0.034));
      const reps = Math.max(1, Math.round(this.speed)) * cuts;
      const bit = dt / cuts;
      for (let i = 0; i < reps && this.night === n && this.mode === 'night'; i++) {
        n.update(bit, this.bot ? this.bot.step(bit) : i ? { ...inp, act: false, cycle: 0, skip: false } : inp);
        for (const e of n.events.splice(0)) if (this.night === n) this.handle(e);
      }
      if (this.night === n) {
        this.coach?.update(dt);
        this.hud.setSkip(this.skippable(n));
      }
    }
    if (this.mode === 'ending' && !this.cue) this.ending(real);
    this.world.calm = !this.settings.flicker;
    this.frame();
    this.world.update(held && this.mode === 'night' ? 0 : dt, real);
    if (this.night && this.mode === 'night') this.hud.update(real, this.night);
    this.title.update(real, !this.settings.shake && !this.settings.flicker);
    this.lines.update(real);
    this.day.update();
    this.sound.update(real, this.mode === 'night' && !held ? n : null, this.world.air);
    this.world.stage.render();
  }

  /** What the bell would do: hurry the next bus along, or shut up shop at dawn. */
  private skippable(n: Night): string {
    if (n.phase === 'dawn') return 'Close up now';
    const idle = n.phase === 'shift' && n.bus.phase === 'away' && n.bus.wait > 3 && !n.guests.some((g) => g.state !== 'helping' && g.state !== 'leaving');
    return idle && n.save.taught.includes('basics') ? 'Next bus, please' : '';
  }

  /** Dev only: run the clock forward without drawing every frame of it. */
  skip(secs: number, until?: (n: Night) => boolean): string {
    const n = this.night;
    if (!n) return 'no night';
    const inp: Input = { mx: 0, mz: 0, mop: false, act: false, cycle: 0, skip: false };
    let t = 0;
    for (; t < secs && this.night === n && this.mode === 'night' && !this.stack.depth && !until?.(n); t += 1 / 30) {
      n.update(1 / 30, this.bot ? this.bot.step(1 / 30) : inp);
      for (const e of n.events.splice(0)) if (this.night === n) this.handle(e);
      this.coach?.update(1 / 30);
      this.world.fx.update(1 / 30);
      for (const g of n.guests) this.world.guest(g)?.update(1 / 30, n, this.world.fx);
    }
    this.tick(1 / 60);
    return JSON.stringify({ mode: this.mode, t: t.toFixed(1), bus: [n.bus.i, n.bus.phase, n.bus.left.toFixed(1)], g: n.guests.map((g) => [g.species, g.state, g.spot, g.says?.text]) });
  }
}
