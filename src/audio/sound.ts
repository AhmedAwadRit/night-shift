// Placeholder surface for the sound; the real thing is filled in later.
import type { Settings } from '../core/settings';

export type Sfx = string;

export class Sound {
  constructor(readonly settings: Settings) {}
  unlock(): void {}
  apply(): void {}
  sfx(_name: Sfx, _o: { pan?: number; pitch?: number; gain?: number } = {}): void {}
}
