// Sheets that open over the shop, one on top of another. The top one gets the
// keys; whatever is underneath waits, and gets its focus back afterwards.
import { h } from './el';
import { aim, ARROWS, cycle, step } from './focus';

export interface Sheet {
  el: HTMLElement;
  /** Shut with Escape, or by clicking outside. */
  dismiss?: boolean;
  onClose?: () => void;
  /** A key the sheet wants first. Return true to keep it. */
  onKey?: (code: string) => boolean;
}

export class Stack {
  private readonly list: { s: Sheet; veil: HTMLElement; back: Element | null }[] = [];
  onChange: (depth: number) => void = () => {};
  onMove: () => void = () => {};
  onShut: () => void = () => {};

  constructor(private readonly host: HTMLElement) {}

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
    const veil = h('div', { class: 'veil' }, s.el);
    veil.addEventListener('pointerdown', (e) => {
      if (e.target === veil && s.dismiss && this.top === s) this.close(s);
    });
    s.el.setAttribute('role', 'dialog');
    s.el.setAttribute('aria-modal', 'true');
    this.list.push({ s, veil, back: document.activeElement });
    this.host.append(veil);
    aim(s.el);
    this.onChange(this.depth);
  }

  close(s: Sheet | null = this.top): void {
    const i = this.list.findIndex((x) => x.s === s);
    if (i < 0) return;
    const [x] = this.list.splice(i, 1);
    x.veil.remove();
    this.onShut();
    this.onChange(this.depth);
    if (x.back instanceof HTMLElement && x.back.isConnected) x.back.focus({ preventScroll: true });
    else if (this.top) aim(this.top.el);
    else (document.activeElement as HTMLElement | null)?.blur?.();
    x.s.onClose?.();
  }

  clear(): void {
    for (const x of this.list.splice(0)) x.veil.remove();
    this.onChange(0);
  }

  /** Every key belongs to the top sheet while there is one. */
  key(code: string, shift = false): boolean {
    const t = this.top;
    if (!t) return false;
    if (t.onKey?.(code)) return true;
    if (code === 'Escape') {
      if (t.dismiss) this.close(t);
      return true;
    }
    if (code === 'Tab') {
      cycle(t.el, shift);
      return true;
    }
    const dir = ARROWS[code];
    if (dir) {
      if (step(t.el, dir[0], dir[1])) this.onMove();
      return true;
    }
    if (code === 'KeyE' || code === 'Enter' || code === 'Space') {
      const a = document.activeElement;
      if (a instanceof HTMLElement && t.el.contains(a)) a.click();
      else aim(t.el);
      return true;
    }
    return true;
  }
}
