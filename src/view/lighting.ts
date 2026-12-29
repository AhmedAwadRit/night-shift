// One lighting model for the whole game, applied to every material.
//
// The base is a plain Lambert surface with one shadowed key light. On top of
// that, brightness and colour depend on WHERE a point is: under a working tube,
// in the window spill on the pavement, under a street lamp, in the void behind
// the shop. That gives baked-looking light that still changes when a tube dies.
import * as THREE from 'three';
import { DOOR } from '../sim/shop';

export const MAX_TUBES = 8;
export const MAX_LAMPS = 4;

export const world = {
  /** Shop interior size in tiles: width (x), depth (z). */
  uShop: { value: new THREE.Vector2(9, 8) },
  /** Ceiling tubes: x, z, intensity, radius. */
  uTubes: { value: Array.from({ length: MAX_TUBES }, () => new THREE.Vector4(0, 0, 0, 1)) },
  /** Street lamps: x, z, intensity, radius. */
  uLamps: { value: Array.from({ length: MAX_LAMPS }, () => new THREE.Vector4(0, 0, 0, 1)) },
  /** Bus: centre x, side z, half length, interior brightness. */
  uBus: { value: new THREE.Vector4(0, -4, 5, 0) },
  /** Headlight brightness. */
  uHead: { value: 0 },
  uTime: { value: 0 },
  /** 1 normally, 0 in a power cut. */
  uPower: { value: 1 },
  uIndoor: { value: new THREE.Color('#e9fff2') },
  /** 0 the middle of the night, 1 full morning. */
  uDawn: { value: 0 },
};

export const LIGHT_GLSL = /* glsl */ `
uniform vec2 uShop;
uniform vec4 uTubes[${MAX_TUBES}];
uniform vec4 uLamps[${MAX_LAMPS}];
uniform vec4 uBus;
uniform float uHead;
uniform float uTime;
uniform float uPower;
uniform vec3 uIndoor;
uniform float uDawn;

#define DOOR_X ${DOOR.x.toFixed(2)}

float insideShop(vec3 p) {
  float x = smoothstep(-0.32, -0.2, p.x) * (1.0 - smoothstep(uShop.x + 0.2, uShop.x + 0.32, p.x));
  float z = smoothstep(-0.5, 0.15, p.z) * (1.0 - smoothstep(uShop.y + 0.2, uShop.y + 0.32, p.z));
  return x * z;
}

// The sun comes up behind the depot, low enough to throw the window frames
// right across the shop. Walk back along the light to the plane of the glass and
// see what is there: pane, frame, wall or door.
float sunThrough(vec3 p) {
  float k = max(p.z, 0.0) / 0.84;
  vec2 h = vec2(p.x + 0.5 * k, p.y + 0.33 * k);
  float x0 = DOOR_X - 1.0, x1 = DOOR_X + 1.0;
  float door = step(x0, h.x) * step(h.x, x1);
  float a = h.x < x0 ? 0.0 : (door > 0.5 ? x0 : x1);
  float b = h.x < x0 ? x0 : (door > 0.5 ? x1 : uShop.x);
  float n = door > 0.5 ? 2.0 : max(1.0, floor((b - a) / 1.6 + 0.5));
  float gap = (b - a) / n;
  float bar = abs(fract((h.x - a) / gap + 0.5) - 0.5) * gap;
  float soft = 0.02 + 0.012 * k;
  float s = smoothstep(0.03, 0.03 + soft, bar) * step(0.0, h.x) * step(h.x, uShop.x);
  float low = mix(0.57, 0.13, door), top = mix(2.42, 2.12, door);
  s *= smoothstep(low, low + soft, h.y) * (1.0 - smoothstep(top - soft, top, h.y));
  s *= 1.0 - (1.0 - door) * (1.0 - smoothstep(0.02, 0.02 + soft, abs(h.y - 1.975)));
  return s;
}

vec3 zoneLight(vec3 p) {
  // Indoors: sum of tubes over a low ambient.
  float t = 0.0;
  for (int i = 0; i < ${MAX_TUBES}; i++) {
    vec2 d = p.xz - uTubes[i].xy;
    t += uTubes[i].z * exp(-dot(d, d) / (uTubes[i].w * uTubes[i].w));
  }
  t = t / (0.55 + t) * 1.42;
  vec3 indoor = uIndoor * (0.2 + t * uPower);
  indoor = mix(vec3(0.16, 0.075, 0.06) + 0.05 * uIndoor, indoor, 0.12 + 0.88 * uPower);
  float up = smoothstep(0.35, 1.0, uDawn);
  if (up > 0.0) indoor += up * (vec3(0.1, 0.055, 0.03) + vec3(1.25, 0.66, 0.3) * sunThrough(p));

  // Outdoors: night, street lamps, shop windows, bus windows, headlights.
  vec3 outdoor = mix(vec3(0.075, 0.125, 0.15), vec3(0.98, 0.68, 0.5), uDawn * uDawn) + vec3(0.02, 0.05, 0.12) * uDawn * (1.0 - uDawn) * 4.0;
  for (int i = 0; i < ${MAX_LAMPS}; i++) {
    vec2 d = p.xz - uLamps[i].xy;
    outdoor += vec3(1.0, 0.6, 0.25) * uLamps[i].z * (1.0 - 0.85 * uDawn) * exp(-dot(d, d) / (uLamps[i].w * uLamps[i].w));
  }
  float front = smoothstep(-1.5, 1.0, p.x) * (1.0 - smoothstep(uShop.x - 1.0, uShop.x + 1.5, p.x));
  outdoor += uIndoor * 0.85 * (1.0 - 0.6 * uDawn) * front * exp(min(p.z, 0.0) * 0.62) * step(p.z, 0.2) * (0.15 + 0.85 * uPower);
  float along = 1.0 - smoothstep(uBus.z - 0.8, uBus.z + 1.0, abs(p.x - uBus.x));
  outdoor += vec3(1.0, 0.83, 0.55) * uBus.w * 0.6 * along * exp(-abs(p.z - uBus.y) * 0.75);
  float ahead = p.x - (uBus.x + uBus.z);
  outdoor += vec3(1.0, 0.92, 0.7) * uHead * smoothstep(0.0, 0.8, ahead) * exp(-max(ahead, 0.0) * 0.2)
    * exp(-pow((p.z - uBus.y + 1.25) / (0.9 + max(ahead, 0.0) * 0.22), 2.0));

  // South, east and west of the shop there is nothing at all.
  float gone = max(p.z - uShop.y, 0.0) * 1.0;
  gone += max(p.x - uShop.x, 0.0) * step(0.0, p.z) * 0.9 + max(-p.x, 0.0) * step(0.0, p.z) * 0.9;
  outdoor *= exp(-gone * 1.6);

  return mix(outdoor, indoor, insideShop(p));
}
`;

const VERT_DECL = /* glsl */ `
varying vec3 vWPos;
`;
const VERT_BODY = /* glsl */ `
{
  vec4 wp = vec4(transformed, 1.0);
  #ifdef USE_INSTANCING
    wp = instanceMatrix * wp;
  #endif
  vWPos = (modelMatrix * wp).xyz;
}
`;

export type Patch = (shader: THREE.WebGLProgramParametersWithUniforms) => void;

export function patchLighting(m: THREE.Material, extra?: Patch, key = ''): void {
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, world);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\n' + VERT_DECL)
      .replace('#include <project_vertex>', '#include <project_vertex>\n' + VERT_BODY);
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWPos;\n' + LIGHT_GLSL)
      .replace(
        '#include <opaque_fragment>',
        /* glsl */ `
        outgoingLight = (outgoingLight - totalEmissiveRadiance) * zoneLight(vWPos) + totalEmissiveRadiance;
        /*AFTER_LIGHT*/
        #include <opaque_fragment>`,
      );
    extra?.(s);
  };
  m.customProgramCacheKey = () => 'ns-' + key;
}

export interface LitOpts {
  map?: THREE.Texture;
  color?: THREE.ColorRepresentation;
  emissive?: THREE.ColorRepresentation;
  emissiveMap?: THREE.Texture;
  emissiveIntensity?: number;
  alphaTest?: number;
  transparent?: boolean;
  opacity?: number;
  side?: THREE.Side;
  depthWrite?: boolean;
  vertexColors?: boolean;
}

/** The standard surface. Vertex colours on unless told otherwise. */
export function lit(o: LitOpts = {}): THREE.MeshLambertMaterial {
  const m = new THREE.MeshLambertMaterial({
    vertexColors: o.vertexColors ?? true,
    map: o.map ?? null,
    color: o.color ?? 0xffffff,
    emissive: o.emissive ?? 0x000000,
    emissiveMap: o.emissiveMap ?? null,
    emissiveIntensity: o.emissiveIntensity ?? 1,
    alphaTest: o.alphaTest ?? 0,
    transparent: o.transparent ?? false,
    opacity: o.opacity ?? 1,
    side: o.side ?? THREE.FrontSide,
    depthWrite: o.depthWrite ?? true,
  });
  patchLighting(m);
  return m;
}

/** Shared default surface: most of the game is drawn with this one material. */
export const SOLID = lit();
export const SOLID2 = lit({ side: THREE.DoubleSide });

/** Self-lit surface, ignores all lighting. Lamps, screens, signs. */
export function glow(o: { color?: THREE.ColorRepresentation; map?: THREE.Texture; transparent?: boolean; opacity?: number; additive?: boolean; vertexColors?: boolean; side?: THREE.Side; depthWrite?: boolean } = {}): THREE.MeshBasicMaterial {
  return new THREE.MeshBasicMaterial({
    color: o.color ?? 0xffffff,
    map: o.map ?? null,
    vertexColors: o.vertexColors ?? true,
    transparent: o.transparent ?? o.additive ?? false,
    opacity: o.opacity ?? 1,
    side: o.side ?? THREE.FrontSide,
    depthWrite: o.depthWrite ?? !(o.additive || o.transparent),
    blending: o.additive ? THREE.AdditiveBlending : THREE.NormalBlending,
  });
}

/** Render layers. The mirror sees SHARED + TRUTH, the player sees SHARED + LIE. */
export const LAYER = { SHARED: 0, LIE: 1, TRUTH: 2 } as const;

export function setLayer(o: THREE.Object3D, layer: number): void {
  o.traverse((c) => c.layers.set(layer));
}
