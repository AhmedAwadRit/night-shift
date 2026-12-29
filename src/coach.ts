// Teaches by watching. Each tip appears when it first matters, and goes away
// once the thing has been done rather than once it has been read.
import { PRODUCTS } from './sim/data/products';
import type { Night } from './sim/night';
import type { Save } from './sim/shop';
import type { Guest } from './sim/types';
import type { Hud } from './ui/hud';

export class Coach {
  private hold = 0;
  private text = '';
  private readonly first: boolean;
  private stage: 'mop' | 'wait' | 'take' | 'give' | 'free' | 'moth' = 'free';
  private seen = 0;
  /** Called once, when the floor first gives somebody away. */
  onReveal: (g: Guest) => void = () => {};

  constructor(private readonly n: Night, private readonly save: Save, private readonly hud: Hud, private readonly touch: () => boolean) {
    this.first = save.night === 1 && !save.taught.includes('basics');
    if (this.first) this.stage = 'mop';
  }

  private k(name: string, thumb: string): string {
    return this.touch() ? `<b>${thumb}</b>` : `<kbd>${name}</kbd>`;
  }

  private once(id: string): boolean {
    if (this.save.taught.includes(id)) return false;
    this.save.taught.push(id);
    return true;
  }

  private set(text: string, secs = 0): void {
    this.text = text;
    this.hold = secs;
    this.hud.say(text);
  }

  /** Something worth explaining the first time it happens. */
  tip(id: string, text: string, secs = 7): void {
    if (this.stage !== 'free' && id !== 'late') return;
    if (this.once(id)) this.set(text, secs);
  }

  update(dt: number): void {
    const n = this.n;
    if (n.frozen) return;
    if (this.hold > 0) {
      this.hold -= dt;
      if (this.hold <= 0) this.set('');
    }
    const c = n.clerk;
    const g = n.guests.find((q) => q.state === 'waiting');
    switch (this.stage) {
      case 'mop':
        if (n.tally.mopped > 1.4) {
          this.stage = 'wait';
          this.set('Clean floor shines. The part in front of the counter matters most.', 6);
        } else if (g) this.stage = 'wait';
        else this.set(this.touch() ? `The day shift left the floor like this. Tap <b>Mop</b>, then drag to clean it.` : `The day shift left the floor like this. Hold <kbd>Space</kbd> and walk to mop it.`);
        break;
      case 'wait':
        if (g) this.stage = 'take';
        break;
      case 'take':
        if (c.hands.length) this.stage = 'give';
        else if (!g) this.stage = 'free';
        else this.set(this.touch() ? 'They want feeding. Tap a shelf to fetch something from it.' : `They want feeding. Walk up to a shelf and press ${this.k('E', '')} to take something.`);
        break;
      case 'give':
        if (n.tally.served) {
          this.stage = 'free';
          this.set('That was an easy one.', 4);
        } else if (!c.hands.length) this.stage = 'take';
        else this.set(this.touch() ? `Now tap the customer to hand over the ${PRODUCTS[c.hands[c.hands.length - 1]].name.toLowerCase()}.` : `Go round behind the counter and press ${this.k('E', '')} to hand it over.`);
        break;
      case 'free': {
        if (!this.first) break;
        const m = n.guests.find((q) => q.species === 'moth' && q.state === 'waiting');
        if (m && this.once('look')) this.stage = 'moth';
        break;
      }
      case 'moth': {
        const m = n.guests.find((q) => q.species === 'moth' && q.state === 'waiting');
        if (!m) {
          this.stage = 'free';
          if (n.tally.served >= 4 && this.once('basics')) this.set(this.touch() ? 'What you work out gets kept in your <b>notes</b>.' : `What you work out gets kept in your notes. Press ${this.k('Tab', '')} to see them.`, 8);
          break;
        }
        if (this.seen > 0) {
          this.seen += dt;
          if (this.seen > 2.6) this.set('Same words. Different customer. What would <b>that</b> eat?');
          break;
        }
        if (n.sight(m) > 0.24) {
          this.seen = 0.001;
          this.set('');
          this.onReveal(m);
        } else this.set('Look down. You can’t see them properly in that floor. Mop where they’re standing.');
        break;
      }
    }
  }
}
