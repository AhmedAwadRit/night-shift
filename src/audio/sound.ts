// Placeholder surface for the sound; the real thing is filled in later.
import type { Settings } from '../core/settings';
import type { Species } from '../sim/data/species';
import type { Night } from '../sim/night';

export type Sfx = string;
export type Mood = 'plain' | 'happy' | 'upset';

export class Sound {
  constructor(readonly settings: Settings) {}
  unlock(): void {}
  apply(): void {}
  duck(_on: boolean): void {}
  hush(_on: boolean): void {}
  scene(_name: 'title' | 'night' | 'dawn' | 'day' | 'ending', _night = 1): void {}
  sfx(_name: Sfx, _o: { pan?: number; pitch?: number; gain?: number; step?: number } = {}): void {}
  voice(_sp: Species, _text: string, _pan = 0, _mood: Mood = 'plain', _delay = 0): void {}
  update(_dt: number, _n: Night | null): void {}
}
