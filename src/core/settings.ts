// How it looks and sounds for this person. Kept apart from the save.

export interface Settings {
  master: number;
  music: number;
  sfx: number;
  ambience: number;
  voices: number;
  /** Camera shake and screen flashes. */
  shake: boolean;
  /** Flickering lamps. */
  flicker: boolean;
  /** Bigger lettering. */
  bigText: boolean;
  /** Little pictures in speech bubbles showing what kind of need it is. */
  needIcons: boolean;
  /** Buses wait half as long again. */
  relaxed: boolean;
  /** Game pixels from top to bottom. */
  detail: 300 | 400 | 540;
}

const KEY = 'night-shift.settings';

const calm = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;

export const DEFAULTS: Settings = {
  master: 0.8, music: 0.7, sfx: 0.9, ambience: 0.7, voices: 0.8,
  shake: !calm, flicker: !calm, bigText: false, needIcons: true, relaxed: false, detail: 400,
};

export function loadSettings(): Settings {
  try {
    return { ...DEFAULTS, ...(JSON.parse(localStorage.getItem(KEY) ?? '{}') as Partial<Settings>) };
  } catch {
    return { ...DEFAULTS };
  }
}

export function storeSettings(s: Settings): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(s));
  } catch {
    // Private windows may refuse. Settings then last until the tab closes.
  }
}
