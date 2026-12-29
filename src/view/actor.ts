import * as THREE from 'three';
import type { Geo } from './kit';
import { SOLID } from './lighting';

export interface Motion {
  /** Ground speed in tiles per second. */
  speed: number;
  /** Distance walked so far. Drives every gait, so feet never slide. */
  dist: number;
  t: number;
  pose: 'none' | 'hold' | 'mop' | 'sit' | 'carry' | 'wave';
  mood: 'neutral' | 'happy' | 'upset' | 'worried';
  /** 0..1 while speaking. */
  talk: number;
  /** Head turn relative to the body, radians. */
  look: number;
}

export const still = (): Motion => ({ speed: 0, dist: 0, t: 0, pose: 'none', mood: 'neutral', talk: 0, look: 0 });

/** Anything that walks around the shop, whether or not it admits to what it is. */
export interface Actor {
  root: THREE.Group;
  height: number;
  /** Where something held in the hands should sit. */
  hands: THREE.Object3D;
  update(dt: number, m: Motion): void;
}

export function node(parent: THREE.Object3D, x = 0, y = 0, z = 0): THREE.Group {
  const g = new THREE.Group();
  g.position.set(x, y, z);
  parent.add(g);
  return g;
}

export function part(parent: THREE.Object3D, geo: Geo, mat: THREE.Material = SOLID, shadow = true): THREE.Mesh {
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = shadow;
  m.receiveShadow = shadow;
  parent.add(m);
  return m;
}

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const damp = (a: number, b: number, k: number, dt: number) => lerp(a, b, 1 - Math.exp(-k * dt));
