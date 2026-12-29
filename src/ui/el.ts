// The smallest possible way to build a page.
export type Kid = Node | string | null | undefined | false | Kid[];

type Props = {
  class?: string;
  text?: string;
  html?: string;
  style?: Partial<CSSStyleDeclaration> | string;
  on?: Partial<Record<keyof HTMLElementEventMap, (e: never) => void>>;
  [k: string]: unknown;
};

export function h<K extends keyof HTMLElementTagNameMap>(tag: K, p: Props | null = null, ...kids: Kid[]): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(p ?? {})) {
    if (v === undefined || v === null || v === false) continue;
    if (k === 'class') e.className = v as string;
    else if (k === 'text') e.textContent = v as string;
    else if (k === 'html') e.innerHTML = v as string;
    else if (k === 'style') {
      if (typeof v === 'string') e.style.cssText = v;
      else Object.assign(e.style, v);
    } else if (k === 'on') for (const [n, f] of Object.entries(v as object)) e.addEventListener(n, f as EventListener);
    else e.setAttribute(k, v === true ? '' : String(v));
  }
  add(e, kids);
  return e;
}

export function add(e: Element, kids: Kid[]): void {
  for (const k of kids) {
    if (k === null || k === undefined || k === false) continue;
    if (Array.isArray(k)) add(e, k);
    else e.append(k);
  }
}

export const euro = (v: number): string => `€${v % 1 ? v.toFixed(2) : v.toFixed(0)}`;
export const euro2 = (v: number): string => `€${v.toFixed(2)}`;

/** Lettering that wraps keeps all the width it was offered. Give back what it did not use. */
export function hug(e: HTMLElement): void {
  e.style.width = '';
  const r = document.createRange();
  r.selectNodeContents(e);
  const lines = [...r.getClientRects()];
  if (lines.length < 2) return;
  const w = Math.max(...lines.map((l) => l.right)) - Math.min(...lines.map((l) => l.left));
  e.style.width = `${(Math.ceil(w) + 1) / parseFloat(getComputedStyle(e).fontSize)}em`;
}

/** Picture made by the photographer, shown one game pixel to one unit. */
export const pic = (url: string, alt = '', cls = 'pic'): HTMLImageElement => h('img', { src: url, alt, class: cls, draggable: 'false' });

/** A key cap in running text. */
export const key = (k: string): HTMLElement => h('kbd', { text: k });
