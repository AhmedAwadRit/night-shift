// The front of the shop from across the road, and a board that says what this is.
import type { Save } from '../sim/shop';
import { add, h, key } from './el';
import { aim, ARROWS, cycle, step } from './focus';
import { Led } from './led';

const NAME = 'NIGHT SHIFT';

export class Title {
  readonly root = h('section', { class: 'front', 'aria-label': 'Night Shift' });
  private readonly led: Led;
  private readonly board: HTMLElement;
  private readonly menu = h('div', { class: 'menu' });
  private readonly wide = Led.width(NAME);
  private x = 0;
  private hold = 0;

  constructor(host: HTMLElement, private readonly on: { start: () => void; settings: () => void; move: () => void }) {
    this.led = new Led(this.wide + 8, 12);
    this.board = h('div', { class: 'big' }, this.led.el);
    this.root.hidden = true;
    add(this.root, [h('h1', { class: 'sr', text: 'Night Shift' }), this.board, this.menu]);
    host.append(this.root);
  }

  size(u: number, dpr: number, W: number): void {
    const room = Math.min(W - u * 16, u * 430);
    this.led.size(Math.max(2, Math.floor((room * dpr) / (this.wide + 9))), dpr);
  }

  open(save: Save | null, touch: boolean): void {
    this.root.hidden = false;
    const go = h('button', { type: 'button', class: 'label notch', 'data-first': true }, touch ? null : key('Enter'), save ? `Continue to night ${save.night}` : 'Start the first night');
    go.addEventListener('click', () => this.on.start());
    const set = h('button', { type: 'button', class: 'plainish', text: 'Settings' });
    set.addEventListener('click', () => this.on.settings());
    this.menu.replaceChildren(go, set);
    this.x = this.led.w + 4;
    this.hold = 0;
    aim(this.root);
  }

  close(): void {
    this.root.hidden = true;
  }

  /** The name runs in from the right like any other destination, and stays. */
  update(dt: number, calm: boolean): void {
    if (this.root.hidden) return;
    const home = 4;
    this.hold += dt;
    if (calm) this.x = home;
    else if (this.hold > 0.5 && this.x > home) this.x = Math.max(home, this.x - dt * 58);
    this.led.clear();
    this.led.text(NAME, Math.round(this.x), 2);
    this.led.draw(dt);
  }

  key(code: string, shift = false): boolean {
    const a = ARROWS[code];
    if (a) {
      if (step(this.root, a[0], a[1])) this.on.move();
      return true;
    }
    if (code === 'Tab') {
      cycle(this.root, shift);
      return true;
    }
    if (code === 'Enter' || code === 'KeyE' || code === 'Space') {
      const f = document.activeElement;
      if (f instanceof HTMLElement && this.root.contains(f)) f.click();
      else this.on.start();
      return true;
    }
    return false;
  }
}

/** A few plain sentences over a dark picture, one at a time. */
export class Lines {
  readonly root = h('section', { class: 'lines', role: 'status', 'aria-live': 'polite' });
  private list: string[] = [];
  private i = -1;
  private t = 0;
  private done: () => void = () => {};
  private each: (i: number) => void = () => {};
  open = false;

  constructor(host: HTMLElement) {
    this.root.hidden = true;
    this.root.addEventListener('pointerdown', () => this.next());
    host.append(this.root);
  }

  play(list: string[], wait: number, done: () => void, each: (i: number) => void = () => {}): void {
    this.list = list;
    this.done = done;
    this.each = each;
    this.i = -1;
    this.t = -wait;
    this.open = true;
    this.root.replaceChildren();
    this.root.hidden = false;
  }

  next(): void {
    if (!this.open || this.t < 0.35) return;
    this.t = 0;
    this.i++;
    if (this.i >= this.list.length) {
      this.open = false;
      this.done();
      return;
    }
    for (const c of this.root.children) c.classList.add('old');
    this.root.append(h('p', { text: this.list[this.i] }));
    this.each(this.i);
  }

  close(): void {
    this.open = false;
    this.root.hidden = true;
  }

  update(dt: number): void {
    if (!this.open) return;
    this.t += dt;
    const now = this.i < 0 ? 0 : 2.6 + this.list[this.i].length * 0.045;
    if (this.t >= Math.max(0.36, now)) this.next();
  }
}
