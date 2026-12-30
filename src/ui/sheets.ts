// Things handed to you: Odete's notes, the till receipt, what people give back.
import { SPECIES, type Species } from '../sim/data/species';
import type { Note } from '../sim/data/story';
import type { Save } from '../sim/shop';
import type { Result } from '../sim/types';
import type { Settings } from '../core/settings';
import type { Photographer } from '../view/photo';
import { add, euro2, h, key, pic, type Kid } from './el';
import type { Sheet, Stack } from './stack';

const go = (label: string, k: string, touch: boolean, f: () => void): HTMLButtonElement => {
  const b = h('button', { type: 'button', class: 'label notch', 'data-first': true }, touch ? null : key(k), label);
  b.addEventListener('click', f);
  return b;
};

/** Pink sticky notes are always from the day shift. */
export function openNote(stack: Stack, n: Note, touch: boolean, done: () => void, label = 'Got it'): void {
  const el = h('section', { class: 'sheet odete', 'aria-label': 'A note from Odete' });
  const sheet: Sheet = { el, dismiss: true, onClose: done };
  add(el, [h('p', { text: n.text }), n.ps ? h('p', { class: 'ps', text: n.ps }) : null, h('p', { class: 'sig', text: 'Odete, days' }), go(label, 'E', touch, () => stack.close(sheet))]);
  stack.open(sheet);
}

export function openReceipt(stack: Stack, r: Result, save: Save, touch: boolean, tick: () => void, done: () => void): void {
  const t = r.tally;
  const lines: Kid[] = [];
  const line = (a: string, b: string, cls = '') => lines.push(h('div', { class: `ln ${cls}` }, h('span', { text: a }), h('span', { text: b })));
  const rule = () => lines.push(h('div', { class: 'ln rule' }));
  const plus = (v: number) => (v < 0 ? `-${euro2(-v)}` : euro2(v));
  lines.push(h('div', { class: 'ln mid', text: save.style.sign.toUpperCase() || 'BAY 4' }), h('div', { class: 'ln mid', text: `Night ${r.night}, closed at 06:00` }));
  rule();
  line(`Served ${t.served} of ${t.total}`, plus(t.sales));
  line('Tips', plus(t.tips));
  if (t.impulse) line('Grabbed in passing', plus(t.impulse));
  if (t.coins) line('Coin machines', plus(t.coins));
  if (t.stock) line('Stock used', plus(-t.stock));
  rule();
  for (const g of r.goals) line(g.name, g.done ? `+${euro2(g.pay)}` : g.missed, g.done ? 'yes' : 'not');
  rule();
  line('Made tonight', plus(r.takings - t.stock + r.bonus), 'sum');
  line('In the till', euro2(save.money), 'sum');
  rule();
  line('Right first time', `${t.perfect} of ${t.total}`);
  line('Best run', String(t.best));
  if (t.helped) line('Stayed to help', String(t.helped));

  const paper = h('div', { class: 'paper' }, lines);
  const el = h('section', { class: 'sheet receipt', 'aria-label': `Receipt for night ${r.night}` });
  const sheet: Sheet = { el, onClose: done };
  const b = go('Lock up', 'E', touch, () => stack.close(sheet));
  add(el, [paper, b]);
  // Prints a line at a time, with a pause where a till would pause.
  const rows = [...paper.children] as HTMLElement[];
  rows.forEach((e) => (e.hidden = true));
  let i = 0;
  const step = () => {
    if (!stack.has(el)) return;
    if (i >= rows.length) {
      // On a small screen, leave the last line and the way out both in view.
      el.scrollTop = el.scrollHeight;
      return;
    }
    rows[i].hidden = false;
    rows[i].scrollIntoView({ block: 'nearest' });
    tick();
    setTimeout(step, rows[i].classList.contains('rule') ? 150 : 62);
    i++;
  };
  sheet.onKey = (c) => {
    if ((c === 'KeyE' || c === 'Enter' || c === 'Space') && i < rows.length) {
      rows.forEach((e) => (e.hidden = false));
      i = rows.length;
      return true;
    }
    return false;
  };
  stack.open(sheet);
  step();
}

/** Someone hands back something that was yours. */
export function openKeepsake(stack: Stack, sp: Species, photo: Photographer, touch: boolean, name: string, done: (name: string) => void): void {
  const d = SPECIES[sp];
  const k = d.keepsake!;
  const badge = sp === 'signal';
  const input = h('input', { type: 'text', maxlength: '12', value: name, placeholder: 'Your name', 'aria-label': 'Your name', autocomplete: 'off', spellcheck: 'false' });
  const el = h('section', { class: 'sheet gift notch', 'aria-label': k.item });
  const sheet: Sheet = { el, onClose: () => done(input.value.trim()) };
  const b = go(badge ? 'That’s me' : 'Take it', 'E', touch, () => {
    if (badge && !input.value.trim()) {
      input.focus();
      return;
    }
    stack.close(sheet);
  });
  add(el, [
    h('div', { class: 'face' }, pic(photo.species(sp, 88, 112), d.name)),
    h('div', { class: 'tale' },
      h('p', { text: k.line }),
      h('p', { class: 'thing' }, h('b', { text: k.item })),
      badge ? h('p', null, 'The badge has a name on it. You can read it now.') : h('p', { class: 'dim', text: `${k.perk}.` }),
      badge ? input : null, b),
  ]);
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') b.click();
  });
  stack.open(sheet);
  if (badge) input.focus();
}

export interface PauseActs {
  resume?: () => void;
  quit?: () => void;
  wipe?: () => void;
  changed: () => void;
  inNight: boolean;
}

export function openSettings(stack: Stack, s: Settings, touch: boolean, a: PauseActs): void {
  const slider = (k: 'master' | 'music' | 'sfx' | 'ambience' | 'voices', name: string) => {
    const i = h('input', { type: 'range', min: '0', max: '1', step: '0.05', value: String(s[k]), 'aria-label': name });
    const fill = () => i.style.setProperty('--v', `${s[k] * 100}%`);
    i.addEventListener('input', () => {
      s[k] = Number(i.value);
      fill();
      a.changed();
    });
    fill();
    return h('label', { class: 'opt' }, h('span', { text: name }), i);
  };
  const toggle = (k: 'shake' | 'flicker' | 'bigText' | 'needIcons' | 'relaxed', name: string, sub: string) => {
    const b = h('button', { type: 'button', class: 'opt flip', role: 'switch', 'aria-checked': String(s[k]) }, h('span', null, name, h('small', { text: sub })), h('i'));
    b.addEventListener('click', () => {
      s[k] = !s[k];
      b.setAttribute('aria-checked', String(s[k]));
      a.changed();
    });
    return b;
  };
  const el = h('section', { class: 'sheet set notch', 'aria-label': a.inNight ? 'Paused' : 'Settings' });
  const sheet: Sheet = { el, dismiss: true, onClose: a.resume };
  const b = go(a.inNight ? 'Back to the counter' : 'Done', 'Esc', touch, () => stack.close(sheet));
  let sure = false;
  const wipe = a.wipe ? h('button', { type: 'button', class: 'plain', text: 'Start over from night 1' }) : null;
  wipe?.addEventListener('click', () => {
    if (!sure) {
      sure = true;
      wipe.textContent = 'This clears the shop you have. Press again to do it';
      wipe.classList.add('hot');
      return;
    }
    stack.close(sheet);
    a.wipe!();
  });
  const quit = a.quit ? h('button', { type: 'button', class: 'plain', text: a.inNight ? 'Leave for the title screen. Tonight starts again next time' : 'Leave for the title screen' }) : null;
  quit?.addEventListener('click', () => {
    stack.close(sheet);
    a.quit!();
  });
  const detail = h('div', { class: 'opt pick' }, h('span', { text: 'Picture' }), h('span', { class: 'picks' }, ...([[300, 'Chunky'], [400, 'Normal'], [540, 'Fine']] as const).map(([v, n]) => {
    const q = h('button', { type: 'button', text: n, 'aria-pressed': String(s.detail === v) });
    q.addEventListener('click', () => {
      s.detail = v;
      for (const o of q.parentElement!.children) o.setAttribute('aria-pressed', String(o === q));
      a.changed();
    });
    return q;
  })));
  add(el, [
    h('h2', { text: a.inNight ? 'Paused' : 'Settings' }),
    h('div', { class: 'two' },
      h('div', null, slider('master', 'Everything'), slider('music', 'Music'), slider('sfx', 'Sounds'), slider('voices', 'Voices'), slider('ambience', 'Rain and hum'), detail),
      h('div', null,
        toggle('relaxed', 'Patient drivers', 'Buses wait half as long again'),
        toggle('needIcons', 'Pictures in speech', 'Shows what kind of thing they’re after'),
        toggle('bigText', 'Bigger lettering', ''),
        toggle('flicker', 'Flickering lamps', ''),
        toggle('shake', 'Camera shake', '')),
    ),
    touch ? null : h('p', { class: 'dim keyhelp' }, key('WASD'), ' walk  ', key('E'), ' use  ', key('Space'), ' mop  ', key('Q'), ' next item  ', key('Tab'), ' notes'),
    h('div', { class: 'foot' }, b), quit, wipe,
  ]);
  stack.open(sheet);
}
