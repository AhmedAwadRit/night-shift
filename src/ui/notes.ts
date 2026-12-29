// Who wants what, kept the way a shop would keep it: as a plan of a shelf.
// Every answer you work out puts one more thing on it.
import { PRODUCTS } from '../sim/data/products';
import { needsOf } from '../sim/data/routes';
import { NEED_LABEL, SPECIES, SPECIES_IDS, type Need, type Species } from '../sim/data/species';
import { has, learnedKey, trustLevel, type Save } from '../sim/shop';
import type { Photographer } from '../view/photo';
import { h, key, pic } from './el';
import { glyphImg } from './glyphs';
import type { Sheet, Stack } from './stack';

const NEEDS: Need[] = ['hungry', 'thirsty', 'freezing', 'sore', 'bored'];

export function openNotes(stack: Stack, save: Save, photo: Photographer, touch: boolean, start: Species | null = null): void {
  const known = (s: Species) => save.met.includes(s) || save.burned.includes(s) || has(save, s);
  const rows = SPECIES_IDS.filter((s) => known(s) || SPECIES[s].night <= save.night);
  const card = h('aside', { class: 'who' });
  let sel: Species = start ?? [...rows].reverse().find(known) ?? 'person';

  const show = (s: Species) => {
    sel = s;
    const d = SPECIES[s];
    const lvl = s === 'person' ? 0 : trustLevel(save, s);
    for (const r of plan.querySelectorAll('.row')) r.classList.toggle('on', (r as HTMLElement).dataset.s === s);
    if (!known(s)) {
      card.replaceChildren(
        h('div', { class: 'face' }, pic(photo.shadow(s, 72, 92))),
        h('h3', { text: 'Not served yet' }),
        h('p', { text: 'Somebody new is on the buses. Look down when they come in.' }),
      );
      return;
    }
    const never = !d.harm.length ? null : save.burned.includes(s) ? h('p', { class: 'never' }, d.harmNote) : h('p', { class: 'dim', text: 'Something sets them off. You haven’t found out what.' });
    card.replaceChildren(
      h('div', { class: 'face' }, pic(photo.species(s, 72, 92), d.name)),
      h('h3', { text: lvl > 0 && s !== 'person' ? `${d.name}, or “${d.nick}”` : d.name }),
      h('p', { text: d.tell }),
      ...(never ? [never] : []),
      ...(s === 'person' ? [] : [
        h('div', { class: 'trust', 'aria-label': `Trust ${lvl} of 3` }, ...[1, 2, 3].map((i) => h('i', { class: i <= lvl ? 'on' : '' })), h('span', { text: ['Hardly knows you', 'Remembers you', 'Likes it here', 'Trusts you'][lvl] })),
      ]),
      ...d.notes.slice(0, s === 'person' ? 1 : lvl).map((t) => h('p', { text: t })),
      ...(d.keepsake && has(save, s) ? [h('p', { class: 'kept' }, h('b', { text: `${d.keepsake.item}. ` }), `${d.keepsake.perk}.`)] : []),
    );
  };

  const head = h('div', { class: 'row head' }, h('span'), ...NEEDS.map((n) => h('span', null, glyphImg(n, '#dcefe4'), NEED_LABEL[n])));
  const plan = h('div', { class: 'plan' }, head, ...rows.map((s) => {
    const can = needsOf(s, save.night);
    const r = h('button', { type: 'button', class: 'row', 'data-s': s, 'aria-label': known(s) ? SPECIES[s].name : 'Not served yet' },
      h('span', { class: 'mug' }, pic(known(s) ? photo.species(s, 34, 30, s === 'pigeons' || s === 'beetroot' ? undefined : 0.82) : photo.shadow(s, 34, 30, 0.82))),
      ...NEEDS.map((n) => {
        const w = SPECIES[s].wants[n];
        if (!w || !can.includes(n)) return h('span', { class: 'cell none' });
        if (!save.learned.includes(learnedKey(s, n))) return h('span', { class: 'cell what' }, h('em', { text: '?' }));
        return h('span', { class: 'cell' }, pic(photo.product(w.item, 28), PRODUCTS[w.item].name), h('small', { text: PRODUCTS[w.item].name }));
      }),
    );
    r.addEventListener('focus', () => show(s));
    r.addEventListener('pointerenter', () => show(s));
    r.addEventListener('click', () => show(s));
    return r;
  }));

  const close = h('button', { type: 'button', class: 'shut' }, touch ? null : key('Tab'), 'Close');
  const el = h('section', { class: 'sheet notes notch', 'aria-label': 'Who wants what' }, h('header', null, h('h2', { text: 'Who wants what' }), close), h('div', { class: 'cols' }, plan, card));
  const sheet: Sheet = {
    el, dismiss: true,
    onKey: (c) => {
      if (c !== 'Tab' && c !== 'KeyN') return false;
      stack.close(sheet);
      return true;
    },
  };
  close.addEventListener('click', () => stack.close(sheet));
  plan.querySelector(`[data-s="${sel}"]`)?.setAttribute('data-first', '');
  show(sel);
  stack.open(sheet);
}
