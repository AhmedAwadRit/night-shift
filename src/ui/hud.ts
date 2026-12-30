// What sits on top of the shop while it is open: the bus board, the takings,
// what is in your hands, what people are saying, and what the button would do.
import * as THREE from 'three';
import { PRODUCTS, type ProductId } from '../sim/data/products';
import type { Species } from '../sim/data/species';
import { BUS, type Night } from '../sim/night';
import { capOf, has, STOCK_DOOR } from '../sim/shop';
import type { Guest, Target } from '../sim/types';
import type { Settings } from '../core/settings';
import type { Photographer } from '../view/photo';
import type { World } from '../view/world';
import { add, euro, euro2, h, key, pic, type Kid, hug } from './el';
import { glyphImg } from './glyphs';
import { Led } from './led';

const RED = '#ff4a2a';
const GREEN = '#6dff8f';

/** Seven-lamp portraits for whoever can see further down the road. */
const FACES: Record<Species, [string, string[]]> = {
  person: ['#ffd9a0', ['..###..', '..###..', '..###..', '.#####.', '#######', '#######', '#######']],
  moth: ['#ff9a4a', ['#.....#', '.#...#.', '#######', '###.###', '#######', '.#####.', '..#.#..']],
  reservoir: ['#5fd0ff', ['...#...', '..###..', '..###..', '.#####.', '#######', '#######', '.#####.']],
  beetroot: ['#ff5fa8', ['.#.#.#.', '..###..', '.#####.', '#######', '#######', '.#####.', '...#...']],
  pigeons: ['#b9c6e6', ['..##...', '.####..', '##.##..', '.######', '..#####', '..####.', '...##..']],
  frost: ['#e6fbff', ['#..#..#', '.#.#.#.', '..###..', '#######', '..###..', '.#.#.#.', '#..#..#']],
  statue: ['#e9e6da', ['..###..', '..###..', '.#####.', '#.###.#', '..###..', '.#####.', '#######']],
  fossil: ['#9be06a', ['..####.', '..#.###', '..#####', '####...', '#######', '.####..', '.#..#..']],
  signal: ['#ff6fd0', ['#.....#', '.#...#.', '..#.#..', '#######', '#.....#', '#.....#', '#######']],
};

interface Bubble {
  el: HTMLDivElement;
  body: HTMLDivElement;
  wait: HTMLElement | null;
  text: string;
  tone: string;
  w: number;
  h: number;
}

export class Hud {
  readonly root = h('div', { class: 'hud' });
  private readonly led = new Led(160, 13);
  private readonly board = h('div', { class: 'board' }, this.led.el);
  private readonly money = h('div', { class: 'sticker num', text: '€0' });
  private readonly run = h('div', { class: 'run notch', hidden: true });
  private readonly tray = h('div', { class: 'tray notch' });
  private readonly name = h('div', { class: 'name' });
  private readonly hands = h('div', { class: 'hands', hidden: true }, this.tray, this.name);
  private readonly tag = h('div', { class: 'tag notch', hidden: true });
  private readonly people = h('div', { class: 'people' });
  private readonly pays = h('div');
  private readonly slip = h('div', { class: 'slip gone', role: 'status' });
  private readonly news = h('div', { class: 'news', 'aria-live': 'polite' });
  readonly mopKey = h('button', { type: 'button', 'aria-label': 'Mop' });
  readonly bookKey = h('button', { type: 'button', 'aria-label': 'Who wants what' });
  readonly skipKey = h('button', { type: 'button', hidden: true });
  readonly menuKey = h('button', { type: 'button', class: 'menukey', 'aria-label': 'Pause' });
  private readonly keys = h('div', { class: 'keys' }, this.skipKey, this.mopKey, this.bookKey, this.menuKey);
  /** Bottom right. With touch, the prompt comes down here too, by the thumbs. */
  private readonly dock = h('div', { class: 'dock' }, this.keys);
  private bubbles = new Map<number, Bubble>();
  private floats: { el: HTMLElement; at: THREE.Vector3; t: number; dur: number; w: number; hang: number }[] = [];
  private shownMoney = -1;
  private wasBoard = '';
  private wasHands = '';
  private wasTag = '';
  private slipText = '';
  private touch = false;
  private readonly v = new THREE.Vector3();
  private readonly p = { x: 0, y: 0 };
  /** CSS pixels per interface unit. */
  u = 2;
  private dpr = 1;
  private W = 0;
  private H = 0;
  /** What a notch takes off either side. */
  private L = 0;
  private R = 0;
  /** Set when a click on the label should count as the button. */
  onTag: () => void = () => {};
  onHand: (i: number) => void = () => {};

  constructor(private readonly host: HTMLElement, private readonly world: World, private readonly photo: Photographer, private readonly settings: Settings) {
    add(this.root, [this.board, h('div', { class: 'purse' }, this.money, this.run), this.hands, this.dock]);
    this.host.append(this.people, this.tag, this.pays, this.root, this.slip, this.news);
    this.tag.addEventListener('pointerdown', (e) => {
      e.stopPropagation();
      this.onTag();
    });
    this.setTouch(false);
  }

  setTouch(on: boolean): void {
    this.touch = on;
    this.host.classList.toggle('touch', on);
    if (on) {
      this.dock.prepend(this.tag);
      this.root.append(this.skipKey);
    } else {
      this.pays.before(this.tag);
      this.keys.prepend(this.skipKey);
    }
    this.tag.removeAttribute('style');
    this.mopKey.replaceChildren(on ? glyphImg('mop', '#dcefe4') : key('Space'), 'Mop');
    this.bookKey.replaceChildren(on ? glyphImg('book', '#dcefe4') : key('Tab'), on ? 'Notes' : 'Who wants what');
    this.menuKey.replaceChildren(...(on ? ['Pause'] : [key('Esc'), 'Pause']));
    this.skipText = '';
    this.keys.classList.toggle('touch', on);
    this.wasTag = '';
  }

  size(u: number, dpr: number, W: number, H: number): void {
    this.u = u;
    this.dpr = dpr;
    this.W = W;
    this.H = H;
    const s = getComputedStyle(this.host);
    this.L = parseFloat(s.paddingLeft) || 0;
    this.R = parseFloat(s.paddingRight) || 0;
    let pitch = Math.max(2, Math.round(u * dpr * 1.5));
    while (pitch > 2 && ((161 * pitch) / dpr) > W - this.L - this.R - u * 20) pitch--;
    this.led.size(pitch, dpr);
    for (const b of this.bubbles.values()) b.w = 0;
    this.wasBoard = '';
  }

  show(on: boolean): void {
    this.root.classList.toggle('off', !on);
    this.people.hidden = this.tag.hidden = !on;
    this.pays.hidden = !on;
    if (!on) this.say('');
  }

  reset(money: number): void {
    for (const b of this.bubbles.values()) b.el.remove();
    this.bubbles.clear();
    for (const f of this.floats) f.el.remove();
    this.floats.length = 0;
    this.news.replaceChildren();
    this.shownMoney = money;
    this.money.textContent = euro2(money);
    this.wasBoard = this.wasHands = this.wasTag = '';
  }

  private snap(v: number): number {
    return Math.round(v * this.dpr) / this.dpr;
  }

  // ------------------------------------------------------------- one-off things

  /** One instruction at a time, bottom centre. */
  say(html: string): void {
    if (html === this.slipText) return;
    this.slipText = html;
    if (html) {
      const words = h('span');
      words.innerHTML = html;
      this.slip.replaceChildren(words);
      hug(words);
    }
    this.slip.classList.toggle('gone', !html);
  }

  tell(kids: Kid[], warn = false, secs = 4.2): void {
    const e = h('div', { class: warn ? 'warn notch' : 'notch' }, kids);
    this.news.append(e);
    while (this.news.children.length > 3) this.news.firstElementChild!.remove();
    setTimeout(() => {
      e.style.opacity = '0';
      setTimeout(() => e.remove(), 260);
    }, secs * 1000);
  }

  /** Money going up. What a customer pays hangs to the left of the point, because their thanks go up to the right of it. */
  pay(at: THREE.Vector3, amount: number, extra = '', sale = false): void {
    const el = h('div', { class: `pay num${amount < 0 ? ' cost' : ''}` }, amount < 0 ? `−${euro(-amount)}` : euro(amount), extra ? h('small', { text: extra }) : null);
    this.pays.append(el);
    this.floats.push({ el, at: at.clone(), t: 0, dur: 1.25, w: el.offsetWidth, hang: sale ? 1 : 0.5 });
  }

  shout(at: THREE.Vector3, text: string): void {
    const el = h('div', { class: 'pay bad', text });
    this.pays.append(el);
    this.floats.push({ el, at: at.clone(), t: 0, dur: 1.4, w: el.offsetWidth, hang: 0.5 });
  }

  // ------------------------------------------------------------- every frame

  update(dt: number, n: Night): void {
    this.setBoard(n);
    this.led.draw(dt);
    this.setMoney(n);
    this.setHands(n);
    this.setTag(n);
    this.talk(n);
    for (let i = this.floats.length - 1; i >= 0; i--) {
      const f = this.floats[i];
      f.t += dt;
      const k = f.t / f.dur;
      if (k >= 1) {
        f.el.remove();
        this.floats.splice(i, 1);
        continue;
      }
      this.world.stage.project(f.at, this.p);
      const up = (1 - Math.pow(1 - k, 3)) * 26 * this.u;
      const edge = 3 * this.u;
      const x = Math.max(this.L + edge, Math.min(this.W - this.R - f.w - edge, this.p.x - f.w * f.hang));
      f.el.style.transform = `translate(${this.snap(x)}px, ${this.snap(this.p.y - up)}px) translateY(-100%)`;
      f.el.style.opacity = k > 0.7 ? String(1 - (k - 0.7) / 0.3) : '1';
    }
  }

  private setBoard(n: Night): void {
    const b = n.bus;
    const L = this.led;
    const plan = n.plannedBus;
    const secs = (v: number) => {
      const s = Math.max(0, Math.ceil(v));
      return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
    };
    let left = '';
    let right = '';
    let fill = 0;
    let tint = '#ffb21e';
    let people: Species[] = [];
    if (n.phase === 'dawn') {
      left = 'LAST BUS GONE';
      right = 'CLOSING';
      fill = Math.max(0, n.dawn / 16);
    } else if (n.phase === 'last') {
      left = 'NOT IN SERVICE';
      right = '';
      fill = 1;
    } else if (n.phase === 'over' || !plan) {
      left = 'NO SERVICE';
    } else if (b.phase === 'away' || b.phase === 'coming') {
      left = `${plan.route.no} ${plan.route.name}`;
      const eta = b.phase === 'away' ? b.wait + BUS.coming : BUS.coming - b.t;
      right = `DUE ${secs(eta)}`;
      if (has(n.save, 'pigeons')) people = plan.pax.map((p) => p.species);
    } else {
      left = `${plan.route.no} ${plan.route.name}`;
      const t = Math.max(0, b.left);
      const going = b.phase !== 'open' || t <= 0;
      right = going ? 'LEAVING' : `LEAVES ${secs(t)}`;
      fill = going ? 0 : t / b.dwell;
      if (!going && t < 10) tint = RED;
      else if (!going && t / b.dwell > 0.5) tint = GREEN;
    }
    const cells = Math.round(fill * 156);
    const blink = tint === RED && Math.floor(b.left * 2) % 2 === 0;
    const k = `${left}|${right}|${cells}|${tint}|${people.length}|${blink}`;
    if (k === this.wasBoard) return;
    this.wasBoard = k;
    L.clear();
    L.text(left, 2, 1);
    if (right) L.text(right, 158 - Led.width(right), 1, blink ? '#ffb21e' : tint === '#ffb21e' ? undefined : tint);
    if (people.length) {
      let x = Math.min(158 - Led.width(right) - 4 - people.length * 8, 98);
      for (const s of people) {
        const [c, rows] = FACES[s];
        rows.forEach((r, y) => [...r].forEach((ch, i) => ch === '#' && L.put(x + i, y + 1, c)));
        x += 8;
      }
    }
    if (cells) L.bar(2, 10, cells, 2, tint);
    this.board.classList.toggle('late', tint === RED && !blink);
  }

  private setMoney(n: Night): void {
    const m = n.save.money;
    if (Math.abs(m - this.shownMoney) > 0.001) {
      const up = m > this.shownMoney;
      this.shownMoney = m;
      this.money.textContent = euro2(m);
      this.money.classList.remove('up', 'down');
      void this.money.offsetWidth;
      this.money.classList.add(up ? 'up' : 'down');
      this.world.stage.shell.setTill(m.toFixed(2));
    }
    const s = n.streak;
    const t = s >= 2 ? `${s} right first time  +${euro(Math.min(6, s - 1) * 0.5)}` : '';
    if (this.run.textContent !== t) {
      this.run.textContent = t;
      this.run.hidden = !t;
    }
  }

  private setHands(n: Night): void {
    const c = n.clerk;
    const k = `${c.hands.join()}|${c.crate}|${n.carry}`;
    if (k === this.wasHands) return;
    this.wasHands = k;
    this.hands.hidden = !c.hands.length && !c.crate;
    if (c.crate) {
      this.tray.hidden = true;
      this.name.replaceChildren('Stock crate', h('small', { text: c.crate > 1 ? `Fills ${c.crate} shelves` : 'Fills one shelf' }));
      return;
    }
    this.tray.hidden = false;
    const top = c.hands.length - 1;
    this.tray.replaceChildren(...c.hands.map((id, i) => {
      const e = h('button', { type: 'button', class: `held${i === top ? ' top' : ''}`, 'aria-label': PRODUCTS[id].name }, pic(this.photo.product(id, 28)));
      e.addEventListener('pointerdown', (q) => {
        q.stopPropagation();
        this.onHand(i);
      });
      return e;
    }));
    const id = c.hands[top];
    if (id) this.name.replaceChildren(PRODUCTS[id].name, ...(c.hands.length > 1 && !this.touch ? [h('small', null, 'Q  next item')] : []));
  }

  // ------------------------------------------------------------- the label

  private describe(n: Night, t: Target): { text: Kid[]; ok: boolean; at: [number, number, number] } | null {
    const c = n.clerk;
    const top = c.hands[c.hands.length - 1] as ProductId | undefined;
    switch (t.kind) {
      case 'guest':
        if (!top) return null;
        return { text: [`Give ${PRODUCTS[top].name.toLowerCase()}`], ok: true, at: [t.guest.state === 'waiting' ? 1.5 : t.guest.x, 0.95, t.guest.z] };
      case 'slot': {
        const r = t.ref;
        const id = r.state.product;
        const y = r.uid < 0 ? 1.2 : r.kind === 'fridge' ? 0.55 : r.kind === 'coffee' || r.kind === 'grill' ? 0.6 : 0.2;
        const at: [number, number, number] = [r.uid < 0 ? 0.3 : r.x, y, r.z + (r.uid < 0 ? 0 : 0.5)];
        if (!id) return c.crate ? { text: ['Nothing is kept here'], ok: false, at } : null;
        const p = PRODUCTS[id];
        const cap = capOf(n.save, r.kind);
        const machine = r.kind === 'coffee' || r.kind === 'grill';
        if (c.crate && !machine && r.state.qty < cap) {
          const cost = (cap - r.state.qty) * p.cost;
          return n.save.money < p.cost ? { text: ['No money for stock'], ok: false, at } : { text: [`Fill up ${p.name.toLowerCase()}`, h('span', { class: 'left num', text: `−${euro(Math.min(cost, Math.floor(n.save.money / p.cost) * p.cost))}` })], ok: true, at };
        }
        if (c.hands.length >= n.carry && top === id) return { text: [`Put ${p.name.toLowerCase()} back`], ok: true, at };
        if (!r.state.qty) return machine ? { text: [`${p.name}, ${Math.round(n.brewing(r) * 100)}%`], ok: false, at } : { text: [`${p.name}, sold out`], ok: false, at };
        const swap = c.hands.length >= n.carry;
        return { text: [swap ? `Swap for ${p.name.toLowerCase()}` : p.name, machine ? null : h('span', { class: 'left num', text: `${r.state.qty} left` })], ok: true, at };
      }
      case 'stock': {
        const s = STOCK_DOOR(n.dm.d);
        return { text: [c.crate ? 'Put the crate back' : 'Fetch a stock crate'], ok: true, at: [s.x, 1.1, s.z] };
      }
      case 'tube':
        return { text: ['Fit the new bulb'], ok: true, at: [n.tubeAt[t.i][0], 1.0, n.tubeAt[t.i][1]] };
      case 'ice':
        return { text: ['Salt the ice'], ok: true, at: [t.zone.x, 0.1, t.zone.z] };
      case 'board':
        return { text: ['Get on'], ok: true, at: [t.x, 1.2, BUS.side] };
      case 'stay':
        return { text: ['Stay'], ok: true, at: [1.4, 1.2, 1.42] };
    }
  }

  private setTag(n: Night): void {
    const t = n.clerk.target;
    const d = t && !n.frozen && n.phase !== 'over' ? this.describe(n, t) : null;
    this.world.mark(d ? n : null);
    if (!d) {
      this.tag.hidden = true;
      this.wasTag = '';
      return;
    }
    const k = d.text.map((q) => (q instanceof Node ? q.textContent : String(q))).join('|') + d.ok;
    if (k !== this.wasTag) {
      this.wasTag = k;
      this.tag.replaceChildren();
      add(this.tag, [this.touch ? null : key('E'), d.text]);
      this.tag.classList.toggle('no', !d.ok);
      this.tag.hidden = false;
      this.tagW = this.tag.offsetWidth;
      this.tagH = this.tag.offsetHeight;
    }
    if (this.touch) return;
    this.world.stage.project(this.v.set(...d.at), this.p);
    const x = Math.max(4, Math.min(this.W - this.tagW - 4, this.p.x - this.tagW / 2));
    const y = Math.max(4, Math.min(this.H - this.tagH - 4, this.p.y));
    this.tag.style.transform = `translate(${this.snap(x)}px, ${this.snap(y)}px)`;
  }
  private tagW = 0;
  private tagH = 0;

  // ------------------------------------------------------------- bubbles

  private speaks(g: Guest): boolean {
    if (!g.says || g.state === 'riding' || g.state === 'gone') return false;
    if (g.says.tone === 'note') return g.says.t < 4.5;
    if (g.state === 'acting') return g.says.t < 3.4 && g.says.tone === 'upset';
    if (g.says.tone === 'thanks') return g.says.t < 2.2;
    return true;
  }

  private talk(n: Night): void {
    const seen = new Set<number>();
    const list: { b: Bubble; x: number; y: number }[] = [];
    for (const g of n.guests) {
      if (!this.speaks(g)) continue;
      const v = this.world.guest(g);
      if (!v) continue;
      seen.add(g.id);
      let b = this.bubbles.get(g.id);
      if (!b) {
        const body = h('div', { class: 'in notch' });
        const el = h('div', { class: 'say' }, body, h('div', { class: 'tail' }));
        this.people.append(el);
        b = { el, body, wait: null, text: '', tone: '', w: 0, h: 0 };
        this.bubbles.set(g.id, b);
      }
      const s = g.says!;
      if (b.text !== s.text || b.tone !== s.tone) {
        b.text = s.text;
        b.tone = s.tone;
        b.el.className = `say ${s.tone}`;
        const words = h('span', { text: s.text });
        b.body.replaceChildren();
        add(b.body, [s.tone === 'ask' && this.settings.needIcons ? glyphImg(g.need) : null, words]);
        hug(words);
        b.el.classList.add('pop', ...(s.tone === 'upset' ? ['shake'] : []));
        b.w = 0;
        b.wait = null;
      }
      if (g.state === 'stranded' && !b.wait) b.body.append(h('div', { class: 'wait' }, (b.wait = h('i'))));
      else if (g.state !== 'stranded' && b.wait) {
        b.wait.parentElement!.remove();
        b.wait = null;
      }
      if (b.wait) b.wait.style.width = `${Math.max(0, (g.patience / 48) * 100)}%`;
      if (!b.w) {
        b.w = b.el.offsetWidth;
        b.h = b.el.offsetHeight;
      }
      this.world.stage.project(v.anchor(this.v), this.p);
      list.push({ b, x: this.p.x - 17 * this.u, y: this.p.y - 6 * this.u - b.h });
    }
    // Nearest first, then move the ones behind up out of the way.
    list.sort((a, b) => b.y + b.b.h - (a.y + a.b.h));
    const gap = 3 * this.u;
    for (let i = 0; i < list.length; i++) {
      const a = list[i];
      a.x = Math.max(gap + this.L, Math.min(this.W - this.R - a.b.w - gap, a.x));
      for (let j = 0; j < i; j++) {
        const o = list[j];
        if (a.x < o.x + o.b.w + gap && a.x + a.b.w + gap > o.x && a.y + a.b.h + gap > o.y && a.y < o.y + o.b.h) a.y = o.y - a.b.h - gap;
      }
      a.y = Math.max(gap, a.y);
      a.b.el.style.transform = `translate(${this.snap(a.x)}px, ${this.snap(a.y)}px)`;
      a.b.el.style.zIndex = String(50 - i);
    }
    for (const [id, b] of this.bubbles) if (!seen.has(id)) {
      b.el.remove();
      this.bubbles.delete(id);
    }
  }

  /** Say it again. */
  nudge(g: Guest): void {
    const b = this.bubbles.get(g.id);
    if (b) b.text = '';
  }

  private skipText = '';
  setSkip(text: string): void {
    this.skipKey.hidden = !text;
    if (text === this.skipText) return;
    this.skipText = text;
    if (text) this.skipKey.replaceChildren(...(this.touch ? [text] : [key('R'), text]));
  }
}
