// Keyboard, pointer, touch and pad, boiled down to what the clerk understands.
import type { Input } from '../sim/types';

type Tap = (x: number, y: number) => void;

const MOVE: Record<string, [number, number]> = {
  KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0],
};

export class Controls {
  private down = new Set<string>();
  private acts = 0;
  private cycles = 0;
  private skips = 0;
  /** Mop held by the on-screen button. */
  mopLock = false;
  /** Fingers or keys. Guessed at first, then whatever was used last. */
  touch = matchMedia('(pointer: coarse)').matches || (navigator.maxTouchPoints > 1 && /Android|iPhone|iPad|Mobile/i.test(navigator.userAgent));
  /** A finger or button held down on the floor, in CSS pixels. */
  hold: { x: number; y: number; t: number; id: number; sx: number; sy: number; moved: boolean; right: boolean } | null = null;
  onTap: Tap = () => {};
  onKey: (code: string, e: KeyboardEvent) => boolean = () => false;
  onTouch: (on: boolean) => void = () => {};
  /** Raw pointer, for whoever wants to drag things about. */
  onPoint: (kind: 'down' | 'move' | 'up' | 'hover', x: number, y: number) => void = () => {};
  /** The first press of anything. Browsers only allow sound after one. */
  onFirst: () => void = () => {};
  onPad: (b: string) => boolean = () => false;
  private padWas: boolean[] = [];
  /** The left stick, up being positive z. */
  readonly pad = { x: 0, z: 0, mop: false };

  constructor(private readonly el: HTMLElement) {
    const first = () => this.onFirst();
    addEventListener('keydown', first, true);
    addEventListener('pointerdown', (e) => {
      first();
      if (e.pointerType === 'touch') this.setTouch(true);
      else if (e.pointerType === 'mouse') this.setTouch(false);
    }, true);
    addEventListener('keydown', (e) => {
      if (e.repeat && !(e.code in MOVE)) {
        if (e.code === 'Space' || e.code === 'Tab') e.preventDefault();
        return;
      }
      const t = e.target;
      if (t instanceof HTMLInputElement) {
        // Letters belong to the box being typed in. A slider only needs left and right.
        const own = t.type === 'range' ? ['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.code) : !['Escape', 'Enter', 'Tab'].includes(e.code);
        if (own) return;
        if (this.onKey(e.code, e)) e.preventDefault();
        return;
      }
      this.setTouch(false);
      if (this.onKey(e.code, e)) {
        e.preventDefault();
        return;
      }
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      if (e.code in MOVE || e.code === 'Space' || e.code === 'Tab') e.preventDefault();
      this.down.add(e.code);
      if (e.code === 'KeyE' || e.code === 'Enter') this.acts++;
      if (e.code === 'KeyQ') this.cycles++;
      if (e.code === 'KeyR') this.skips++;
    });
    addEventListener('keyup', (e) => this.down.delete(e.code));
    addEventListener('blur', () => this.release());
    document.addEventListener('visibilitychange', () => document.hidden && this.release());

    el.addEventListener('contextmenu', (e) => e.preventDefault());
    el.addEventListener('pointerdown', (e) => {
      if (this.hold) return;
      try {
        el.setPointerCapture(e.pointerId);
      } catch {
        // Already gone. The tap still counts.
      }
      this.hold = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now(), id: e.pointerId, moved: false, right: e.button === 2 };
      this.onPoint('down', e.clientX, e.clientY);
    });
    el.addEventListener('pointerleave', () => !this.hold && this.onPoint('hover', -1, -1));
    el.addEventListener('pointermove', (e) => {
      const o = this.hold;
      if (!o) this.onPoint('hover', e.clientX, e.clientY);
      if (!o || o.id !== e.pointerId) return;
      o.x = e.clientX;
      o.y = e.clientY;
      if (Math.hypot(o.x - o.sx, o.y - o.sy) > 14) o.moved = true;
      this.onPoint('move', o.x, o.y);
    });
    const up = (e: PointerEvent) => {
      const o = this.hold;
      if (!o || o.id !== e.pointerId) return;
      this.hold = null;
      this.onPoint('up', o.x, o.y);
      if (!o.moved && !o.right && performance.now() - o.t < 350 && e.type === 'pointerup') this.onTap(o.x, o.y);
    };
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);
  }

  private setTouch(on: boolean): void {
    if (on === this.touch) return;
    this.touch = on;
    this.onTouch(on);
  }

  release(): void {
    this.down.clear();
    this.hold = null;
    this.acts = this.cycles = this.skips = 0;
  }

  press(what: 'act' | 'cycle' | 'skip'): void {
    if (what === 'act') this.acts++;
    else if (what === 'cycle') this.cycles++;
    else this.skips++;
  }

  /** True while a finger is dragging rather than tapping. */
  get dragging(): boolean {
    const o = this.hold;
    return !!o && (o.moved || o.right || performance.now() - o.t > 350);
  }

  private pollPad(): void {
    const p = navigator.getGamepads?.().find((q) => q && q.connected) ?? null;
    this.pad.x = this.pad.z = 0;
    this.pad.mop = false;
    if (!p) return;
    const dz = (v: number) => (Math.abs(v) < 0.2 ? 0 : v);
    this.pad.x = dz(p.axes[0] ?? 0) + (p.buttons[15]?.pressed ? 1 : 0) - (p.buttons[14]?.pressed ? 1 : 0);
    this.pad.z = -dz(p.axes[1] ?? 0) + (p.buttons[12]?.pressed ? 1 : 0) - (p.buttons[13]?.pressed ? 1 : 0);
    this.pad.mop = !!(p.buttons[2]?.pressed || p.buttons[7]?.pressed || p.buttons[5]?.pressed);
    p.buttons.forEach((b, i) => {
      const was = this.padWas[i];
      this.padWas[i] = b.pressed;
      if (!b.pressed || was) return;
      const name = ['a', 'b', 'x', 'y', 'lb', 'rb', 'lt', 'rt', 'select', 'start', 'l3', 'r3', 'up', 'down', 'left', 'right'][i] ?? '';
      if (this.onPad(name)) return;
      if (name === 'a') this.acts++;
      else if (name === 'y') this.cycles++;
      else if (name === 'l3' || name === 'lb') this.skips++;
    });
  }

  /** Read and clear. `yaw` is the camera's, in radians, so up means away from you. */
  read(yaw: number): Input {
    this.pollPad();
    let x = this.pad.x;
    let z = this.pad.z;
    for (const c of this.down) {
      const m = MOVE[c];
      if (m) {
        x += m[0];
        z += m[1];
      }
    }
    const L = Math.hypot(x, z);
    if (L > 1) {
      x /= L;
      z /= L;
    }
    const s = Math.sin(yaw);
    const c = Math.cos(yaw);
    const out: Input = {
      mx: x * c - z * s,
      mz: -x * s - z * c,
      mop: this.mopLock || this.pad.mop || this.down.has('Space') || this.down.has('ShiftLeft') || this.down.has('ShiftRight') || !!(this.hold?.right),
      act: this.acts > 0,
      cycle: this.cycles,
      skip: this.skips > 0,
    };
    this.acts = this.cycles = this.skips = 0;
    return out;
  }
}
