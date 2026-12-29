// Sheets that open over the shop, one on top of another. The top one gets the
// keys; whatever is underneath waits, and gets its focus back afterwards.
import { h } from './el';

export interface Sheet {
  el: HTMLElement;
  /** Shut with Escape, or by clicking outside. False keeps it open. */
  dismiss?: boolean;
  onClose?: () => void;
  /** A key the sheet wants first. Return true to keep it. */
  onKey?: (code: string) => boolean;
  /** The day screen is a sheet too, but the shop behind it stays live. */
  see?: boolean;
}

export class Stack {
  private readonly list: { s: Sheet; veil: HTMLElement; back: Element | null }[] = [];
  onChange: (depth: number) => void = () => {};
  /** Tick sounds. */
  onMove: () => void = () => {};
  onPick: () => void = () => {};
  onShut: () => void = () => {};

  constructor(private readonly host: HTMLElement) {
    host.addEventListener('click', (e) => {
      if ((e.target as HTMLElement).closest('button')) this.onPick();
    });
  }

  get top(): Sheet | null {
    return this.list.at(-1)?.s ?? null;
  }

  get depth(): number {
    return this.list.length;
  }

  has(el: HTMLElement): boolean {
    return this.list.some((x) => x.s.el === el);
  }

  open(s: Sheet): void {
    const veil = h('div', { class: s.see ? 'veil see' : 'veil' }, s.el);
    veil.addEventListener('pointerdown', (e) => {
      if (e.target === veil && s.dismiss && this.top === s) this.close(s);
    });
    s.el.setAttribute('role', 'dialog');
    s.el.setAttribute('aria-modal', s.see ? 'false' : 'true');
    this.list.push({ s, veil, back: document.activeElement });
    this.host.append(veil);
    this.aim(s.el);
    this.onChange(this.depth);
  }

  /** Focus whatever the sheet marked, or its first control. */
  aim(el: HTMLElement): void {
    const f = el.querySelector<HTMLElement>('[data-first]') ?? this.items(el)[0];
    f?.focus({ preventScroll: true });
  }

  close(s: Sheet | null = this.top): void {
    const i = this.list.findIndex((x) => x.s === s);
    if (i < 0) return;
    const [x] = this.list.splice(i, 1);
    x.veil.remove();
    this.onShut();
    this.onChange(this.depth);
    x.s.onClose?.();
    if (x.back instanceof HTMLElement && x.back.isConnected) x.back.focus({ preventScroll: true });
    else if (this.top) this.aim(this.top.el);
    else (document.activeElement as HTMLElement | null)?.blur?.();
  }

  clear(): void {
    for (const x of this.list.splice(0)) x.veil.remove();
    this.onChange(0);
  }

  private items(el: HTMLElement): HTMLElement[] {
    return [...el.querySelectorAll<HTMLElement>('button, input, select, [tabindex="0"]')].filter((e) => !(e as HTMLButtonElement).disabled && e.offsetParent !== null);
  }

  key(code: string): boolean {
    const t = this.top;
    if (!t) return false;
    if (t.onKey?.(code)) return true;
    if (code === 'Escape') {
      if (t.dismiss) this.close(t);
      return true;
    }
    const dir = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0], KeyW: [0, -1], KeyS: [0, 1], KeyA: [-1, 0], KeyD: [1, 0] }[code];
    if (dir) {
      this.move(t.el, dir[0], dir[1]);
      return true;
    }
    if (code === 'KeyE') {
      const a = document.activeElement;
      if (a instanceof HTMLElement && t.el.contains(a)) a.click();
      return true;
    }
    return false;
  }

  /** Nearest control in a direction, by where things are on the screen. */
  private move(el: HTMLElement, dx: number, dy: number): void {
    const a = document.activeElement as HTMLElement | null;
    const all = this.items(el);
    if (!a || !el.contains(a)) {
      this.aim(el);
      return;
    }
    if (a instanceof HTMLInputElement && a.type === 'range' && dx) {
      a.value = String(Number(a.value) + dx * (Number(a.step) || 1));
      a.dispatchEvent(new Event('input', { bubbles: true }));
      return;
    }
    const r = a.getBoundingClientRect();
    let best: HTMLElement | null = null;
    let bs = 1e9;
    for (const e of all) {
      if (e === a) continue;
      const q = e.getBoundingClientRect();
      const mx = q.left + q.width / 2 - (r.left + r.width / 2);
      const my = q.top + q.height / 2 - (r.top + r.height / 2);
      const along = mx * dx + my * dy;
      if (along <= 2) continue;
      // Overlap on the cross axis beats a short diagonal.
      const off = dx ? Math.max(0, Math.max(r.top, q.top) - Math.min(r.bottom, q.bottom)) : Math.max(0, Math.max(r.left, q.left) - Math.min(r.right, q.right));
      const side = Math.abs(mx * dy + my * dx);
      const s = along + off * 3 + side * 0.25;
      if (s < bs) [bs, best] = [s, e];
    }
    if (best) {
      best.focus({ preventScroll: true });
      best.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      this.onMove();
    }
  }
}
