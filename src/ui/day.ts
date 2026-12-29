// The shop between nights. The picture is the editor: drag things about in it,
// click them to change what they hold. The panel beside it is the wholesaler's list.
import * as THREE from 'three';
import type { Settings } from '../core/settings';
import { autoPlace, buyUpgrade, forecast, holderFor, freePlace, moveFixture, place, putOut, sellFixture } from '../sim/day';
import { allowedSlips, CLEAN_GOAL, goalPay } from '../sim/night';
import { FIXTURES, type FixtureKind } from '../sim/data/fixtures';
import { IMPULSE, PRODUCT_IDS, PRODUCTS, type ProductId } from '../sim/data/products';
import { SPECIES } from '../sim/data/species';
import { APRONS, COUNTERS, FLOORS, SIGNS, WALLS } from '../sim/data/style';
import { UPGRADE_IDS, UPGRADES } from '../sim/data/upgrades';
import {
  allSlots, assign, capOf, deliveryCost, dims, footprint, isStocked, keepsIn, missingStock, placeProblem, wantedBy,
  type PlaceProblem, type Rot, type Save, type SlotRef,
} from '../sim/shop';
import type { Photographer } from '../view/photo';
import type { World } from '../view/world';
import type { Sound } from '../audio/sound';
import { add, euro, euro2, h, key, pic, type Kid } from './el';
import { aim, ARROWS, cycle, step } from './focus';

type Tab = 'shelves' | 'fittings' | 'kit' | 'look';
const TABS: [Tab, string][] = [['shelves', 'Shelves'], ['fittings', 'Fittings'], ['kit', 'Improvements'], ['look', 'Look']];

const WHY: Record<PlaceProblem, string> = {
  outside: 'That’s through the wall',
  taken: 'Something is there already',
  door: 'The doorway has to stay clear',
  counter: 'That’s where people stand to be served',
  blocks: 'Nobody could get past that',
  buries: 'You couldn’t reach the shelf behind it',
};

interface Moving {
  kind: FixtureKind;
  /** Null for something not paid for yet. */
  uid: number | null;
  x: number;
  z: number;
  rot: Rot;
  why: PlaceProblem | null;
  from: { x: number; z: number; rot: Rot } | null;
  ghost: THREE.Object3D | null;
  /** Where on the thing the pointer took hold. */
  ox: number;
  oz: number;
  held: boolean;
}

export interface DayHost {
  ui: HTMLElement;
  world: World;
  photo: Photographer;
  sound: Sound;
  settings: Settings;
  save: () => Save;
  touch: () => boolean;
  /** Open the doors for the night. */
  open: () => void;
  menu: () => void;
  notes: () => void;
  /** Something about the shop changed and should be remembered. */
  keep: () => void;
}

export class Day {
  readonly root = h('section', { class: 'day', 'aria-label': 'Before the shift' });
  private readonly head = h('header');
  private readonly money = h('div', { class: 'sticker num' });
  private readonly title = h('h2');
  private readonly tabs = h('nav', { class: 'tabs', role: 'tablist' });
  private readonly pane = h('div', { class: 'pane' });
  private readonly foot = h('footer');
  private readonly tip = h('div', { class: 'tipline', hidden: true });
  private tab: Tab = 'shelves';
  private sel: { uid: number; index: number } | null = null;
  private mv: Moving | null = null;
  private grab: { uid: number; index: number; x: number; y: number } | null = null;
  /** Whatever the mouse is over. */
  private over: { uid: number; index: number } | null = null;
  private sure = false;
  private shown = -1;
  on = false;
  private readonly p = new THREE.Vector3();
  private readonly q = { x: 0, y: 0 };

  constructor(private readonly g: DayHost) {
    this.root.hidden = true;
    const menu = h('button', { type: 'button', class: 'plainish', text: 'Menu', on: { click: () => g.menu() } });
    const notes = h('button', { type: 'button', class: 'plainish', text: 'Notes', on: { click: () => g.notes() } });
    add(this.head, [h('div', null, this.title, h('div', { class: 'mini' }, notes, menu)), this.money]);
    add(this.root, [this.head, this.tabs, this.pane, this.foot]);
    g.ui.append(this.root, this.tip);
  }

  private get save(): Save {
    return this.g.save();
  }

  open(): void {
    this.on = true;
    this.root.hidden = false;
    this.tab = 'shelves';
    this.sel = null;
    this.sure = false;
    this.shown = this.save.money;
    this.paint();
    this.pane.scrollTop = 0;
  }

  close(): void {
    this.drop();
    this.on = false;
    this.root.hidden = true;
    this.tip.hidden = true;
    this.sel = null;
    this.over = null;
    this.hand('');
    this.g.world.outline(null);
  }

  private hand(c: '' | 'grab' | 'grabbing' | 'pointer'): void {
    document.getElementById('view')!.style.cursor = c;
  }

  /** How much of the window the panel takes, so the camera can use the rest. */
  inset(): { right: number; bottom: number } {
    const r = this.root.getBoundingClientRect();
    return r.width > innerWidth * 0.7 ? { right: 0, bottom: r.height } : { right: r.width, bottom: 0 };
  }

  // ------------------------------------------------------------- drawing the panel

  private changed(): void {
    this.sure = false;
    this.g.world.setSave(this.save);
    this.g.keep();
    this.paint();
  }

  paint(): void {
    if (!this.on) return;
    const at = (document.activeElement as HTMLElement | null)?.dataset?.k;
    const top = this.pane.scrollTop;
    const s = this.save;
    this.title.textContent = `Before night ${s.night}`;
    this.coins();
    this.tabs.replaceChildren(...TABS.map(([id, name]) => {
      const on = !this.sel && !this.mv && this.tab === id;
      return h('button', { type: 'button', role: 'tab', 'aria-selected': String(on), 'data-k': `t.${id}`, text: name, on: { click: () => this.go(id) } });
    }));
    this.pane.replaceChildren();
    if (this.mv) this.moving();
    else if (this.sel) this.inspect();
    else if (this.tab === 'shelves') this.shelves();
    else if (this.tab === 'fittings') this.fittings();
    else if (this.tab === 'kit') this.kit();
    else this.look();
    this.footer();
    this.pane.scrollTop = top;
    if (at) this.root.querySelector<HTMLElement>(`[data-k="${at}"]`)?.focus({ preventScroll: true });
    const tidy = s.night <= 3 && !this.mv;
    this.tip.hidden = !tidy;
    if (tidy) this.tip.replaceChildren(this.g.touch() ? 'Drag anything to move it. Tap a shelf to change what’s on it.' : 'Drag anything to move it. Click a shelf to change what’s on it.');
  }

  private coins(): void {
    const m = this.save.money;
    this.money.textContent = euro2(m);
    if (Math.abs(m - this.shown) > 0.001) {
      this.money.classList.remove('up', 'down');
      void this.money.offsetWidth;
      this.money.classList.add(m > this.shown ? 'up' : 'down');
      this.shown = m;
    }
  }

  private go(t: Tab): void {
    this.drop();
    this.sel = null;
    this.tab = t;
    this.g.sound.sfx('tab');
    this.paint();
    this.pane.scrollTop = 0;
  }

  private footer(): void {
    const s = this.save;
    const cost = deliveryCost(s);
    const miss = missingStock(s);
    const short = cost > s.money + 0.001;
    let line: Kid[];
    let warn = false;
    if (this.sure && miss.length) {
      warn = true;
      line = [`People will ask for ${miss.length === 1 ? PRODUCTS[miss[0]].name.toLowerCase() : `${miss.length} things`} you haven’t put out. Press again to open anyway.`];
    } else if (short) {
      warn = true;
      line = [`A full delivery is ${euro(cost)}. You’ll get what ${euro(s.money)} buys.`];
    } else line = [cost ? `Tonight’s delivery comes to ${euro(cost)}` : 'Shelves are full'];
    const go = h('button', { type: 'button', class: 'label notch', 'data-k': 'open' }, this.g.touch() ? null : key('Enter'), 'Open up');
    go.addEventListener('click', () => {
      if (missingStock(this.save).length && !this.sure) {
        this.sure = true;
        this.g.sound.sfx('no');
        this.footer();
        this.foot.querySelector<HTMLElement>('.label')?.focus({ preventScroll: true });
        return;
      }
      this.g.open();
    });
    this.foot.replaceChildren(h('p', { class: warn ? 'warn' : 'dim' }, line), go);
  }

  /** One line of the wholesaler's list. */
  private item(o: { k: string; img: string; name: string; text: Kid; price?: number; note?: string; off?: boolean; action?: string; go?: () => void }): HTMLElement {
    const s = this.save;
    const poor = o.price !== undefined && s.money < o.price;
    const right = o.note !== undefined ? h('span', { class: 'when', text: o.note })
      : h('span', { class: `flash num${poor ? ' poor' : ''}` }, o.action ? h('small', { text: o.action }) : null, o.price === undefined ? null : h('b', { text: euro(o.price) }));
    const el = h(o.go ? 'button' : 'div', { class: `item${o.off ? ' off' : ''}`, 'data-k': o.k, ...(o.go ? { type: 'button', 'aria-disabled': String(poor) } : {}) },
      pic(o.img), h('span', { class: 'txt' }, h('b', { text: o.name }), h('span', { class: 'dim' }, o.text)), right);
    if (o.go) el.addEventListener('click', () => {
      if (poor) {
        this.refuse();
        return;
      }
      o.go!();
    });
    return el;
  }

  private refuse(): void {
    this.g.sound.sfx('no');
    this.money.classList.remove('up', 'down', 'poor');
    void this.money.offsetWidth;
    this.money.classList.add('poor');
  }

  private head2(text: string, sub = ''): HTMLElement {
    return h('h3', { class: 'part' }, text, sub ? h('small', { text: sub }) : null);
  }

  // ------------------------------------------------------------- shelves

  private shelves(): void {
    const s = this.save;
    const f = forecast(s);
    const known = (sp: (typeof f.who)[number]['species']) => s.met.includes(sp) || s.burned.includes(sp);
    const routes = [...new Map(f.buses.map((b) => [b.route.id, b.route])).values()];
    add(this.pane, [
      h('div', { class: 'due' },
        h('p', null, `${f.buses.length} buses, ${f.people} people. `, h('span', { class: 'dim', text: `${routes.map((r) => r.no).join(', ')}.` })),
        h('div', { class: 'faces' }, ...f.who.map(({ species: sp, n }) => h('span', { title: known(sp) ? SPECIES[sp].name : 'Somebody new' },
          pic(known(sp) ? this.g.photo.species(sp, 34, 30, sp === 'pigeons' || sp === 'beetroot' ? undefined : 0.82) : this.g.photo.shadow(sp, 34, 30, 0.82), known(sp) ? SPECIES[sp].name : 'Somebody new'), h('i', { text: `×${n}` })))),
        h('p', { class: 'dim bonus', text: `Bonus of ${euro(goalPay(s.night))} each if nobody misses the bus, you hand over at most ${allowedSlips(f.people)} wrong ${allowedSlips(f.people) === 1 ? 'thing' : 'things'}, and the floor is ${CLEAN_GOAL * 100}% clean at dawn.` }),
      ),
    ]);
    const miss = missingStock(s);
    if (miss.length) {
      this.pane.append(this.head2('Needed tonight, not out yet'));
      for (const id of miss) {
        const free = freePlace(s, id);
        const kind = holderFor(id);
        this.pane.append(this.item({
          k: `m.${id}`, img: this.g.photo.product(id, 36), name: PRODUCTS[id].name,
          text: free ? PRODUCTS[id].blurb : `Needs a ${FIXTURES[kind].name.toLowerCase()} to go on.`,
          price: free ? undefined : FIXTURES[kind].price, action: free ? 'Put out' : 'Buy one',
          go: () => this.put(id),
        }));
      }
    }
    this.pane.append(this.head2('On the shelves'));
    const list = h('div', { class: 'grid' });
    for (const r of allSlots(s)) {
      if (r.kind === 'coffee' || r.kind === 'grill') continue;
      const id = r.state.product;
      list.append(h('button', { type: 'button', class: `cellb${id ? '' : ' empty'}`, 'data-k': `s.${r.uid}.${r.index}`, on: { click: () => this.select(r.uid, r.index) } },
        id ? pic(this.g.photo.product(id, 28)) : h('em', { text: '+' }), h('span', { text: id ? PRODUCTS[id].name : r.kind === 'backbar' ? 'Empty till shelf' : `Empty ${FIXTURES[r.kind].name.toLowerCase()}` })));
    }
    this.pane.append(list);
  }

  private put(id: ProductId): void {
    const r = putOut(this.save, id);
    if (!r) {
      this.g.sound.sfx('no');
      this.say('No room left on the floor for another one. Move something first.');
      return;
    }
    this.g.sound.sfx(r.bought ? 'buy' : 'restock');
    this.changed();
    this.puff(r.ref.x, r.ref.z);
  }

  private say(text: string): void {
    const p = this.foot.querySelector('p')!;
    p.className = 'warn';
    p.textContent = text;
  }

  private puff(x: number, z: number, y = 0.1): void {
    this.g.world.fx.burst(x, y, z, { n: 12, colors: ['#ffffff', '#dcefe4', '#ffe14a'], speed: 1.5, up: 1.6, life: 0.5, size: 0.05 });
  }

  // ------------------------------------------------------------- one fitting

  private select(uid: number, index: number): void {
    this.drop();
    this.sel = { uid, index };
    this.g.sound.sfx('tab');
    this.paint();
    this.pane.scrollTop = 0;
    if (!this.g.touch()) this.pane.querySelector<HTMLElement>('[data-first]')?.focus({ preventScroll: true });
  }

  private inspect(): void {
    const s = this.save;
    const { uid, index } = this.sel!;
    const f = s.fixtures.find((q) => q.uid === uid);
    const slots = allSlots(s).filter((r) => r.uid === uid);
    if (uid >= 0 && !f) {
      this.sel = null;
      this.paint();
      return;
    }
    const back = h('button', { type: 'button', class: 'plainish back', 'data-k': 'back', on: { click: () => this.go(this.tab) } }, this.g.touch() ? null : key('Esc'), 'Back');
    const name = f ? FIXTURES[f.kind].name : 'Shelf behind the till';
    this.pane.append(h('div', { class: 'one' }, f ? pic(this.g.photo.fixture(f.kind, 52, 52)) : pic(this.g.photo.upgrade('backbar', 0, 52)), h('div', null, h('h3', { text: name }), h('p', { class: 'dim', text: f ? FIXTURES[f.kind].blurb : 'An arm’s length from the counter. The best place for whatever sells most.' })), back));
    if (f) {
      const price = FIXTURES[f.kind].price;
      this.pane.append(h('div', { class: 'acts' },
        h('button', { type: 'button', 'data-k': 'move', on: { click: () => this.lift(f.uid, false) } }, this.g.touch() ? null : key('M'), 'Move'),
        h('button', { type: 'button', 'data-k': 'turn', on: { click: () => this.turn(f.uid) } }, this.g.touch() ? null : key('R'), 'Turn'),
        h('button', { type: 'button', 'data-k': 'sell', on: { click: () => this.sell(f.uid) } }, `Sell for ${euro(price)}`),
      ));
    }
    if (f && (f.kind === 'coffee' || f.kind === 'grill')) return;
    if (!slots.length) return;
    if (slots.length > 1) this.pane.append(h('div', { class: 'sides' }, ...slots.map((r, i) => h('button', { type: 'button', 'data-k': `side.${i}`, 'aria-pressed': String(i === index), on: { click: () => {
      this.sel = { uid, index: i };
      this.g.sound.sfx('tab');
      this.paint();
    } } }, r.state.product ? pic(this.g.photo.product(r.state.product, 28)) : h('em', { text: '+' }), h('span', { text: r.state.product ? PRODUCTS[r.state.product].name : 'Empty' })))));
    const ref = slots[Math.min(index, slots.length - 1)];
    this.pane.append(this.head2('What goes here'));
    this.pane.append(this.range(ref));
  }

  /** Everything that could stand in one place. */
  private range(ref: SlotRef): HTMLElement {
    const s = this.save;
    const need = new Set(wantedBy(s.night));
    const ids = PRODUCT_IDS.filter((id) => PRODUCTS[id].night <= s.night && keepsIn(ref.kind, id));
    const rank = (id: ProductId) => (id === ref.state.product ? 0 : need.has(id) && !isStocked(s, id) ? 1 : !isStocked(s, id) ? 2 : 3);
    ids.sort((a, b) => rank(a) - rank(b));
    const info = h('p', { class: 'info dim' });
    const tell = (id: ProductId) => {
      const p = PRODUCTS[id];
      info.replaceChildren(h('b', { text: p.name }), ` ${p.blurb} `, h('span', { class: 'num', text: `Costs ${euro(p.cost)}, sells for ${euro(p.price)}. Holds ${capOf(s, ref.kind)}.` }));
    };
    const grid = h('div', { class: 'range' }, ...ids.map((id) => {
      const here = id === ref.state.product;
      const note = here ? '' : need.has(id) && !isStocked(s, id) ? 'needed' : IMPULSE.includes(id) && !isStocked(s, id) ? 'extra' : isStocked(s, id) ? 'out' : '';
      const b = h('button', { type: 'button', class: `prod ${note}`, 'data-k': `p.${id}`, 'aria-pressed': String(here), ...(here ? { 'data-first': true } : {}) }, pic(this.g.photo.product(id, 28)), h('span', { text: PRODUCTS[id].name }),
        note ? h('small', { text: { needed: 'Needed tonight', extra: 'Sells itself', out: 'Already out' }[note] }) : here ? h('small', { text: 'Here now' }) : null);
      b.addEventListener('click', () => {
        assign(s, ref, here ? null : id);
        this.g.sound.sfx(here ? 'putback' : 'restock');
        this.changed();
        if (!here) this.puff(ref.x, ref.z, 0.6);
      });
      b.addEventListener('pointerenter', () => tell(id));
      b.addEventListener('focus', () => tell(id));
      return b;
    }));
    if (ref.state.product) tell(ref.state.product);
    else info.textContent = 'Pick something. It arrives with tonight’s delivery.';
    return h('div', null, grid, info);
  }

  private turn(uid: number): void {
    const f = this.save.fixtures.find((q) => q.uid === uid)!;
    for (const d of [1, 2, 3]) {
      const rot = ((f.rot + d) % 4) as Rot;
      // Try to keep the same corner; long things may need to shuffle along by one.
      for (const [dx, dz] of [[0, 0], [-1, 0], [0, -1], [1, 0], [0, 1]]) if (moveFixture(this.save, uid, f.x + dx, f.z + dz, rot)) {
        this.g.sound.sfx('turn');
        this.changed();
        return;
      }
    }
    this.g.sound.sfx('no');
    this.say('No room to turn it there. Move it somewhere clearer.');
  }

  private sell(uid: number): void {
    const f = this.save.fixtures.find((q) => q.uid === uid)!;
    const fp = footprint(f.kind, f.rot);
    const x = f.x + fp.w / 2;
    const z = f.z + fp.d / 2;
    sellFixture(this.save, uid);
    this.sel = null;
    this.g.sound.sfx('sell');
    this.changed();
    this.puff(x, z, 0.4);
  }

  // ------------------------------------------------------------- things to buy

  private fittings(): void {
    const s = this.save;
    const all = Object.values(FIXTURES);
    const row = (k: FixtureKind) => {
      const f = FIXTURES[k];
      const have = s.fixtures.filter((q) => q.kind === k).length;
      return this.item({
        k: `f.${k}`, img: this.g.photo.fixture(k, 44, 44), name: f.name, text: [f.blurb, have ? ` You have ${have === 1 ? 'one' : have}.` : ''],
        ...(f.night <= s.night ? { price: f.price, go: () => this.buy(k) } : { note: `Night ${f.night}`, off: true }),
      });
    };
    const by = (g: 'fittings' | 'decor') => all.filter((f) => f.group === g).sort((a, b) => (a.night <= s.night ? 0 : a.night) - (b.night <= s.night ? 0 : b.night)).map((f) => row(f.kind));
    add(this.pane, [this.head2('To put things on'), by('fittings'), this.head2('To make it nicer', 'Better tips, and a few of them do something'), by('decor')]);
  }

  private buy(kind: FixtureKind): void {
    const at = autoPlace(this.save, kind);
    if (!at) {
      this.g.sound.sfx('no');
      this.say('There’s no room for one of those. Sell or move something first.');
      return;
    }
    const ghost = this.g.world.ghost(kind);
    this.g.world.stage.scene.add(ghost);
    this.mv = { kind, uid: null, ...at, why: null, from: null, ghost, ox: 0, oz: 0, held: false };
    this.g.sound.sfx('lift');
    this.show();
    this.paint();
  }

  private kit(): void {
    const s = this.save;
    const G: ['floor' | 'kit' | 'building', string][] = [['floor', 'The floor'], ['kit', 'Tools'], ['building', 'The building']];
    for (const [g, name] of G) {
      this.pane.append(this.head2(name));
      for (const id of UPGRADE_IDS.filter((u) => UPGRADES[u].group === g)) {
        const u = UPGRADES[id];
        const lv = s.up[id] ?? 0;
        const next = u.steps[lv];
        const img = this.g.photo.upgrade(id, Math.min(lv, u.steps.length - 1), 44);
        if (!next) this.pane.append(this.item({ k: `u.${id}`, img, name: u.steps[lv - 1].name, text: 'As good as it gets.', note: 'Yours', off: true }));
        else this.pane.append(this.item({
          k: `u.${id}`, img, name: next.name, text: next.blurb,
          ...(next.night <= s.night ? { price: next.price, go: () => {
            if (!buyUpgrade(s, id)) return;
            this.g.sound.sfx('buy');
            this.changed();
            const { w, d } = dims(s);
            if (id === 'floor' || id === 'room') for (let i = 0; i < 6; i++) this.puff(2 + Math.random() * (w - 2), Math.random() * d);
          } } : { note: `Night ${next.night}`, off: true }),
        }));
      }
    }
  }

  // ------------------------------------------------------------- how it looks

  private look(): void {
    const s = this.save;
    const st = s.style;
    const tier = s.up.floor ?? 0;
    const set = (o: Partial<typeof st>, dress = false) => {
      Object.assign(st, o);
      this.g.sound.sfx('paint');
      this.changed();
      if (dress) this.g.world.redress();
    };
    const pals = (list: string[][], cur: number, k: string, f: (i: number) => void) => h('div', { class: 'pals' }, ...list.map((p, i) => h('button', { type: 'button', 'data-k': `${k}.${i}`, 'aria-label': `Colours ${i + 1}`, 'aria-pressed': String(i === cur), style: `background:linear-gradient(90deg, ${p[0]} 34%, ${p[1]} 34% 67%, ${p[2]} 67%)`, on: { click: () => f(i) } })));
    const dots = (list: readonly string[], cur: string, k: string, f: (c: string) => void) => h('div', { class: 'pals' }, ...list.map((c, i) => h('button', { type: 'button', 'data-k': `${k}.${i}`, 'aria-label': `Colour ${i + 1}`, 'aria-pressed': String(c === cur), style: `background:${c}`, on: { click: () => f(c) } })));
    const floor = FLOORS.find((f) => f.kind === st.floor)!;
    const wall = WALLS.find((w) => w.kind === st.wall)!;
    const need = ['', 'Needs ceramic tile', 'Needs terrazzo', 'Needs marble'];
    add(this.pane, [
      this.head2('Floor'),
      h('div', { class: 'swatches' }, ...FLOORS.map((f) => {
        const ok = f.tier <= tier;
        return h('button', { type: 'button', class: ok ? '' : 'off', 'data-k': `fl.${f.kind}`, 'aria-pressed': String(f.kind === st.floor), 'aria-disabled': String(!ok), on: { click: () => (ok ? set({ floor: f.kind, floorPal: 0 }) : this.refuse()) } },
          h('i', { style: `background-image:url(${this.g.photo.floor(f.kind, f.kind === st.floor ? f.pals[st.floorPal] ?? f.pals[0] : f.pals[0])})` }), h('span', { text: f.name }), ok ? null : h('small', { text: need[f.tier] }));
      })),
      pals(floor.pals, st.floorPal, 'fp', (i) => set({ floorPal: i })),
      this.head2('Walls'),
      h('div', { class: 'swatches wide' }, ...WALLS.map((w) => h('button', { type: 'button', 'data-k': `w.${w.kind}`, 'aria-pressed': String(w.kind === st.wall), on: { click: () => set({ wall: w.kind, wallPal: 0 }) } },
        h('i', { style: `background-image:url(${this.g.photo.wall(w.kind, w.kind === st.wall ? w.pals[st.wallPal] ?? w.pals[0] : w.pals[0])})` }), h('span', { text: w.name })))),
      pals(wall.pals, st.wallPal, 'wp', (i) => set({ wallPal: i })),
      this.head2('Counter'), dots(COUNTERS, st.counter, 'c', (c) => set({ counter: c })),
      this.head2('Apron'), dots(APRONS, st.apron, 'a', (c) => set({ apron: c }, true)),
      this.head2('Sign outside'), this.sign(), dots(SIGNS, st.signColor, 'sc', (c) => set({ signColor: c })),
    ]);
  }

  private sign(): HTMLElement {
    const st = this.save.style;
    const i = h('input', { type: 'text', maxlength: '12', value: st.sign, class: 'signbox', 'data-k': 'sign', 'aria-label': 'Name on the sign', autocomplete: 'off', spellcheck: 'false', style: `--c:${st.signColor}` });
    i.addEventListener('input', () => (st.sign = i.value.toUpperCase()));
    i.addEventListener('keydown', (e) => {
      if (e.code !== 'Enter' && e.code !== 'Escape') return;
      e.stopPropagation();
      i.blur();
    });
    i.addEventListener('change', () => {
      st.sign = i.value.trim().toUpperCase() || 'BAY 4';
      this.changed();
    });
    return i;
  }

  // ------------------------------------------------------------- moving things about

  private moving(): void {
    const m = this.mv!;
    const f = FIXTURES[m.kind];
    const t = this.g.touch();
    const ok = !m.why;
    const done = h('button', { type: 'button', class: 'label notch', 'data-k': 'place', disabled: !ok, on: { click: () => this.land() } }, t ? null : key('E'), m.uid === null ? `Put it here for ${euro(f.price)}` : 'Put it here');
    this.pane.append(
      h('div', { class: 'one' }, pic(this.g.photo.fixture(m.kind, 52, 52)), h('div', null, h('h3', { text: f.name }), h('p', { class: ok ? 'dim' : 'warn', text: ok ? (t ? 'Drag it where you want it.' : 'Move it with the mouse or the arrow keys.') : `${WHY[m.why!]}.` }))),
      h('div', { class: 'acts' },
        h('button', { type: 'button', 'data-k': 'spin', on: { click: () => this.spin() } }, t ? null : key('R'), 'Turn'),
        h('button', { type: 'button', 'data-k': 'cancel', on: { click: () => this.cancel() } }, t ? null : key('Esc'), 'Never mind')),
      done,
    );
  }

  /** Pick something up to move it. */
  private lift(uid: number, held: boolean): void {
    const f = this.save.fixtures.find((q) => q.uid === uid);
    if (!f) return;
    this.mv = { kind: f.kind, uid, x: f.x, z: f.z, rot: f.rot, why: null, from: { x: f.x, z: f.z, rot: f.rot }, ghost: null, ox: 0, oz: 0, held };
    this.sel = null;
    this.g.sound.sfx('lift');
    this.show();
    this.paint();
  }

  /** Draw it where it would go. */
  private show(): void {
    const m = this.mv!;
    const w = this.g.world;
    m.why = placeProblem(this.save, m.kind, m.x, m.z, m.rot, m.uid ?? -1);
    const root = m.ghost ?? w.fixtureRoot(m.uid!);
    if (root) {
      w.putFixture(root, m.kind, m.x, m.z, m.rot);
      if (m.uid !== null) w.stock();
    }
    w.planner.show(this.save, m.kind, m.x, m.z, m.rot, !m.why);
  }

  private to(x: number, z: number): void {
    const m = this.mv!;
    const { w, d } = dims(this.save);
    const fp = footprint(m.kind, m.rot);
    const nx = Math.max(0, Math.min(w - fp.w, x));
    const nz = Math.max(0, Math.min(d - fp.d, z));
    if (nx === m.x && nz === m.z) return;
    const was = m.why;
    m.x = nx;
    m.z = nz;
    this.show();
    this.g.sound.sfx('nudge');
    if (was !== m.why) this.paint();
  }

  private spin(): void {
    const m = this.mv!;
    const a = footprint(m.kind, m.rot);
    m.rot = ((m.rot + 1) % 4) as Rot;
    const b = footprint(m.kind, m.rot);
    // Keep it under the pointer as it turns.
    const { w, d } = dims(this.save);
    m.x = Math.max(0, Math.min(w - b.w, Math.round(m.x + (a.w - b.w) / 2)));
    m.z = Math.max(0, Math.min(d - b.d, Math.round(m.z + (a.d - b.d) / 2)));
    this.show();
    this.g.sound.sfx('turn');
    this.paint();
  }

  private land(): void {
    const m = this.mv!;
    if (m.why) {
      this.g.sound.sfx('no');
      return;
    }
    const s = this.save;
    let uid = m.uid;
    if (uid === null) {
      const p = place(s, m.kind, m.x, m.z, m.rot);
      if (!p) {
        this.refuse();
        return;
      }
      uid = p.uid;
      m.ghost?.removeFromParent();
    } else moveFixture(s, uid, m.x, m.z, m.rot);
    const fresh = m.uid === null;
    const fp = footprint(m.kind, m.rot);
    this.mv = null;
    this.g.world.planner.hide();
    this.g.sound.sfx(fresh ? 'buy' : 'place');
    // A new shelf is no use empty, so go straight on to filling it.
    this.sel = fresh && FIXTURES[m.kind].slots && m.kind !== 'coffee' && m.kind !== 'grill' ? { uid, index: 0 } : null;
    this.changed();
    for (let i = 0; i < 3; i++) this.puff(m.x + (fp.w * (i + 0.5)) / 3, m.z + fp.d - 0.1);
  }

  private cancel(): void {
    this.drop();
    this.g.sound.sfx('putback');
    this.paint();
  }

  /** Put back whatever is being carried, without fuss. */
  private drop(): void {
    const m = this.mv;
    if (!m) return;
    this.mv = null;
    m.ghost?.removeFromParent();
    this.g.world.planner.hide();
    this.g.world.setSave(this.save);
    if (m.uid !== null) this.g.world.stock();
  }

  // ------------------------------------------------------------- pointer and keys

  point(kind: 'down' | 'move' | 'up' | 'hover', x: number, y: number): void {
    const w = this.g.world;
    const m = this.mv;
    const floor = () => w.stage.pick(x, y, this.p);
    if (m) {
      this.hand(kind === 'up' ? '' : 'grabbing');
      const fp = footprint(m.kind, m.rot);
      if (kind === 'down') {
        m.held = true;
        // Take hold of the thing itself if that is what was pressed.
        w.stage.project(this.p.set(m.x + fp.w / 2, 0.3, m.z + fp.d / 2), this.q);
        const near = Math.hypot(this.q.x - x, this.q.y - y) < 60;
        if (floor()) [m.ox, m.oz] = near ? [this.p.x - (m.x + fp.w / 2), this.p.z - (m.z + fp.d / 2)] : [0, 0];
      }
      if ((kind === 'move' && m.held) || kind === 'hover' || kind === 'down') if (floor()) this.to(Math.round(this.p.x - m.ox - fp.w / 2), Math.round(this.p.z - m.oz - fp.d / 2));
      if (kind === 'up') {
        const was = m.held;
        m.held = false;
        m.ox = m.oz = 0;
        // A dragged thing lands where it is let go. A new one on a touch screen waits for the button.
        if (was && m.from) {
          if (m.why) {
            this.g.sound.sfx('no');
            this.drop();
            this.paint();
          } else this.land();
        } else if (was && !this.g.touch()) this.land();
      }
      return;
    }
    if (kind === 'hover') {
      this.over = this.g.touch() ? null : w.at(x, y);
      this.hand(!this.over ? '' : this.over.uid < 0 ? 'pointer' : 'grab');
      return;
    }
    if (kind === 'down') {
      const t = w.at(x, y);
      this.grab = t ? { ...t, x, y } : null;
      return;
    }
    if (kind === 'move' && this.grab && this.grab.uid >= 0 && Math.hypot(x - this.grab.x, y - this.grab.y) > 9) {
      const g = this.grab;
      this.grab = null;
      this.lift(g.uid, true);
      const v = this.mv as Moving | null;
      if (v && w.stage.pick(g.x, g.y, this.p)) {
        const fp = footprint(v.kind, v.rot);
        v.ox = this.p.x - (v.x + fp.w / 2);
        v.oz = this.p.z - (v.z + fp.d / 2);
      }
      // A quick flick may be the only movement there is.
      if (v) this.point('move', x, y);
      return;
    }
    if (kind === 'up') {
      if (this.grab) this.select(this.grab.uid, this.grab.index);
      else if (this.sel) this.go(this.tab);
      this.grab = null;
    }
  }

  key(code: string, shift = false): boolean {
    if (this.mv) {
      const a = ARROWS[code];
      if (a) this.to(this.mv.x + a[0], this.mv.z + a[1]);
      else if (code === 'KeyR' || code === 'KeyQ') this.spin();
      else if (code === 'KeyE' || code === 'Enter' || code === 'Space') this.land();
      else if (code === 'Escape') this.cancel();
      return true;
    }
    if (this.sel && code === 'Escape') {
      this.go(this.tab);
      return true;
    }
    if (this.sel && this.sel.uid >= 0) {
      if (code === 'KeyR') {
        this.turn(this.sel.uid);
        return true;
      }
      if (code === 'KeyM') {
        this.lift(this.sel.uid, false);
        return true;
      }
    }
    if (code === 'KeyQ') {
      const i = TABS.findIndex(([t]) => t === this.tab);
      this.go(TABS[(i + (shift ? 3 : 1)) % 4][0]);
      return true;
    }
    if (code === 'Tab') {
      cycle(this.root, shift);
      return true;
    }
    const a = ARROWS[code];
    if (a) {
      if (step(this.root, a[0], a[1])) this.g.sound.sfx('move');
      return true;
    }
    if (code === 'KeyE' || code === 'Enter' || code === 'Space') {
      const f = document.activeElement;
      if (f instanceof HTMLElement && this.root.contains(f)) f.click();
      else if (code === 'Enter') this.foot.querySelector<HTMLElement>('.label')?.click();
      else aim(this.pane);
      return true;
    }
    return false;
  }

  update(): void {
    if (!this.on) return;
    const uid = this.over?.uid ?? this.sel?.uid;
    const f = uid === undefined ? null : (this.save.fixtures.find((q) => q.uid === uid) ?? this.save.fixtures.find((q) => q.uid === this.sel?.uid));
    if (f && !this.mv) {
      const fp = footprint(f.kind, f.rot);
      this.g.world.outline({ x: f.x, z: f.z, w: fp.w, d: fp.d });
    } else this.g.world.outline(null);
  }
}
