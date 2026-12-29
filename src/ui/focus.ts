// Moving between controls with arrows, a stick, or Tab.
export function controls(el: HTMLElement): HTMLElement[] {
  return [...el.querySelectorAll<HTMLElement>('button, input, select, [tabindex="0"]')].filter((e) => !(e as HTMLButtonElement).disabled && e.offsetParent !== null);
}

/** Focus whatever is marked to go first, or the first control there is. */
export function aim(el: HTMLElement): void {
  const f = el.querySelector<HTMLElement>('[data-first]') ?? controls(el)[0];
  f?.focus({ preventScroll: true });
}

export function cycle(el: HTMLElement, back: boolean): void {
  const all = controls(el);
  if (!all.length) return;
  const i = all.indexOf(document.activeElement as HTMLElement);
  const n = all[(i + (back ? -1 : 1) + all.length) % all.length];
  n.focus();
  n.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}

/** Nearest control in a direction, by where things are on the screen. */
export function step(el: HTMLElement, dx: number, dy: number): boolean {
  const a = document.activeElement as HTMLElement | null;
  if (!a || !el.contains(a)) {
    aim(el);
    return true;
  }
  if (a instanceof HTMLInputElement && a.type === 'range' && dx) {
    a.value = String(Number(a.value) + dx * (Number(a.step) || 1));
    a.dispatchEvent(new Event('input', { bubbles: true }));
    return true;
  }
  const r = a.getBoundingClientRect();
  let best: HTMLElement | null = null;
  let bs = 1e9;
  for (const e of controls(el)) {
    if (e === a) continue;
    const q = e.getBoundingClientRect();
    const mx = q.left + q.width / 2 - (r.left + r.width / 2);
    const my = q.top + q.height / 2 - (r.top + r.height / 2);
    const along = mx * dx + my * dy;
    if (along <= 2) continue;
    // Overlap on the cross axis beats a short diagonal.
    const off = dx ? Math.max(0, Math.max(r.top, q.top) - Math.min(r.bottom, q.bottom)) : Math.max(0, Math.max(r.left, q.left) - Math.min(r.right, q.right));
    const side = Math.abs(mx * dy) + Math.abs(my * dx);
    const s = along + off * 3 + side * 0.25;
    if (s < bs) [bs, best] = [s, e];
  }
  if (!best) return false;
  best.focus({ preventScroll: true });
  best.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  return true;
}

export const ARROWS: Record<string, [number, number]> = {
  ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0], KeyW: [0, -1], KeyS: [0, 1], KeyA: [-1, 0], KeyD: [1, 0],
};
