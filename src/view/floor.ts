// The star of the show. A lit, shadowed floor that mixes in the mirror pass
// according to how clean, how wet and how good the flooring is at each point.
import * as THREE from 'three';
import { patchLighting, world, LAYER } from './lighting';
import { floorTexture, type FloorPattern, type Pal3 } from './textures';

const NOISE = /* glsl */ `
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}
float bay(vec2 p) {
  ivec2 i = ivec2(mod(p, 4.0));
  int m[16] = int[16](0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5);
  return (float(m[i.x + i.y * 4]) + 0.5) / 16.0 - 0.5;
}
`;

export interface FloorUniforms {
  tMirror: { value: THREE.Texture };
  uMirror: { value: THREE.Matrix4 };
  tGrime: { value: THREE.Texture | null };
  tAO: { value: THREE.Texture | null };
  /** Reflectivity when clean and dry. */
  uGloss: { value: number };
  /** Blur when clean and dry, in screen fractions. */
  uBlur: { value: number };
  uRain: { value: number };
  /** 1 when the reflection is the whole point of the shot. */
  uDeep: { value: number };
  /** Everyone standing on it: x, z, height, how much they count. */
  uWho: { value: THREE.Vector4[] };
  uWhos: { value: number };
}

const CROWD = 14;

function mirrorVertex(s: THREE.WebGLProgramParametersWithUniforms): void {
  s.vertexShader = s.vertexShader
    .replace('#include <common>', '#include <common>\nuniform mat4 uMirror;\nvarying vec4 vMirror;')
    .replace('vWPos = (modelMatrix * wp).xyz;', 'vWPos = (modelMatrix * wp).xyz;\n  vMirror = uMirror * vec4(vWPos, 1.0);');
}

export class Floor {
  readonly group = new THREE.Group();
  readonly uniforms: FloorUniforms;
  private mesh: THREE.Mesh<THREE.PlaneGeometry, THREE.MeshLambertMaterial>;
  private street: THREE.Mesh;
  private grime!: THREE.DataTexture;
  private aoCanvas = document.createElement('canvas');
  private ao: THREE.CanvasTexture;

  constructor(mirror: THREE.Texture, mirrorMatrix: THREE.Matrix4) {
    this.ao = new THREE.CanvasTexture(this.aoCanvas);
    this.uniforms = {
      tMirror: { value: mirror },
      uMirror: { value: mirrorMatrix },
      tGrime: { value: null },
      tAO: { value: this.ao },
      uGloss: { value: 0.4 },
      uBlur: { value: 0.012 },
      uRain: { value: 1 },
      uDeep: { value: 0 },
      uWho: { value: Array.from({ length: CROWD }, () => new THREE.Vector4()) },
      uWhos: { value: 0 },
    };

    const m = new THREE.MeshLambertMaterial({ vertexColors: false });
    patchLighting(
      m,
      (s) => {
        Object.assign(s.uniforms, this.uniforms);
        mirrorVertex(s);
        s.fragmentShader = s.fragmentShader
          .replace(
            '#include <common>',
            /* glsl */ `#include <common>
            uniform sampler2D tMirror; uniform sampler2D tGrime; uniform sampler2D tAO;
            uniform float uGloss; uniform float uBlur; uniform float uDeep;
            uniform vec4 uWho[${CROWD}]; uniform int uWhos;
            varying vec4 vMirror;
            ${NOISE}
            // Does the sight line, bounced off this point, run into anybody?
            float somebody(vec3 p) {
              vec3 v = p - cameraPosition;
              float run = length(v.xz), rise = -v.y / run, best = 0.0;
              vec2 along = v.xz / run;
              for (int i = 0; i < uWhos; i++) {
                vec4 w = uWho[i];
                vec2 to = w.xy - p.xz;
                float s = dot(to, along), off = abs(to.x * along.y - to.y * along.x);
                best = max(best, w.w * (1.0 - smoothstep(0.42, 0.95, off)) * smoothstep(-0.3, 0.05, s) * (1.0 - smoothstep(w.z - 0.05, w.z + 0.45, s * rise)));
              }
              return best;
            }`,
          )
          .replace(
            '/*AFTER_LIGHT*/',
            /* glsl */ `
            {
              vec2 fuv = vWPos.xz / uShop;
              vec2 gr = texture2D(tGrime, fuv).rg;
              vec3 zl = zoneLight(vWPos);
              outgoingLight *= texture2D(tAO, vec2(fuv.x, 1.0 - fuv.y)).r;

              float speck = h21(floor(vWPos.xz * 26.0));
              float dirt = gr.r;
              float mud = smoothstep(0.1, 0.62, dirt + (speck - 0.5) * 0.42 * smoothstep(0.02, 0.2, dirt));
              vec3 mudCol = mix(vec3(0.17, 0.115, 0.06), vec3(0.26, 0.19, 0.11), speck) * zl;
              outgoingLight = mix(outgoingLight, mudCol, mud * 0.82);

              float clean = 1.0 - smoothstep(0.04, 0.42, dirt);
              float wet = gr.g * clean;
              float k = clean * mix(uGloss, max(uGloss, 0.93), wet);
              float blur = mix(uBlur, 0.0006, sqrt(wet));

              vec2 muv = vMirror.xy / vMirror.w;
              vec2 cell = floor(vWPos.xz);
              muv += (vec2(h21(cell), h21(cell + 9.1)) - 0.5) * 0.004 * (1.0 - wet * 0.6);
              muv.x += sin(vWPos.z * 9.0 + uTime * 1.7) * 0.0011 * wet;
              float dx = bay(gl_FragCoord.xy), dy = bay(gl_FragCoord.yx + vec2(1.0, 2.0));
              vec3 r = texture2D(tMirror, muv + vec2(dx, dy) * blur * 2.0).rgb;
              r += texture2D(tMirror, muv + vec2(-dy, dx) * blur * 2.0).rgb;
              r += texture2D(tMirror, muv + vec2(dy, -dx) * blur).rgb;
              r /= 3.0;
              float lum = dot(r, vec3(0.3, 0.59, 0.11));
              r = max(mix(vec3(lum), r, 1.3), 0.0);
              // Where somebody is reflected, the floor forgets its own pattern.
              float who = somebody(vWPos);
              float own = (1.0 - k * mix(0.78, 0.985, uDeep)) * (1.0 - 0.92 * who * clean);
              outgoingLight = outgoingLight * own + r * k * mix(1.06, 1.18, who);
              outgoingLight += vec3(0.5, 0.75, 0.68) * wet * 0.018;
            }`,
          );
      },
      'floor',
    );
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m);
    this.mesh.receiveShadow = true;
    this.mesh.layers.set(LAYER.LIE);
    this.group.add(this.mesh);

    // Pavement and road: puddles use the very same mirror.
    const st = new THREE.MeshLambertMaterial({ vertexColors: false });
    patchLighting(
      st,
      (s) => {
        Object.assign(s.uniforms, this.uniforms);
        mirrorVertex(s);
        s.fragmentShader = s.fragmentShader
          .replace(
            '#include <common>',
            /* glsl */ `#include <common>
            uniform sampler2D tMirror; uniform float uRain;
            varying vec4 vMirror;
            ${NOISE}`,
          )
          .replace(
            '#include <color_fragment>',
            /* glsl */ `#include <color_fragment>
            {
              vec2 p = vWPos.xz;
              float road = 1.0 - smoothstep(-3.06, -3.0, p.y);
              float kerb = smoothstep(-3.0, -2.98, p.y) * (1.0 - smoothstep(-2.72, -2.7, p.y));
              // Small paving setts laid in arcs near the shop, asphalt on the road.
              vec2 sp = p * 7.0; sp.x += sin(p.y * 2.4) * 0.8;
              vec2 sf = fract(sp); float joint = step(0.13, sf.x) * step(0.13, sf.y);
              float sett = h21(floor(sp));
              vec3 pave = mix(vec3(0.30, 0.33, 0.32), vec3(0.47, 0.49, 0.46), sett) * mix(0.55, 1.0, joint);
              float wv = sin(p.x * 1.55) * 0.42;
              float band = step(0.5, fract((p.y + wv) * 0.62));
              pave *= mix(1.0, 0.52, band * step(p.y, -0.2));
              vec3 tar = vec3(0.19, 0.21, 0.23) * (0.8 + 0.4 * h21(floor(p * 22.0)));
              float line = step(abs(p.y + 3.35), 0.06) + step(abs(p.y + 6.75), 0.05) * step(0.45, fract(p.x * 0.3));
              tar = mix(tar, vec3(0.86, 0.72, 0.28), clamp(line, 0.0, 1.0) * 0.8);
              diffuseColor.rgb = mix(pave, tar, road);
              diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.5, 0.52, 0.5), kerb);
            }`,
          )
          .replace(
            '/*AFTER_LIGHT*/',
            /* glsl */ `
            {
              vec2 p = vWPos.xz;
              float pud = smoothstep(0.47, 0.6, vnoise(p * 0.55 + 3.7) * 0.72 + vnoise(p * 1.7) * 0.28);
              float film = 0.24 + 0.2 * vnoise(p * 3.0);
              float k = max(pud * 0.88, film) * uRain;
              vec2 o = vec2(0.0);
              // Rain rings, one drop per cell, each on its own clock.
              for (int i = 0; i < 2; i++) {
                vec2 gp = p * (2.1 + float(i) * 1.3) + float(i) * 7.3;
                vec2 id = floor(gp); vec2 f = fract(gp) - 0.5;
                float ph = h21(id + float(i));
                float tt = fract(uTime * (0.7 + ph * 0.5) + ph * 7.0);
                vec2 c = (vec2(h21(id + 3.1), h21(id + 5.7)) - 0.5) * 0.5;
                float d = length(f - c);
                float ring = exp(-pow((d - tt * 0.42) * 22.0, 2.0)) * (1.0 - tt);
                o += normalize(f - c + 1e-4) * ring;
              }
              vec2 muv = vMirror.xy / vMirror.w + o * 0.012 * (0.4 + pud);
              muv += (vec2(bay(gl_FragCoord.xy), bay(gl_FragCoord.yx)) ) * mix(0.02, 0.0015, pud);
              vec3 r = texture2D(tMirror, muv).rgb;
              outgoingLight = outgoingLight * (1.0 - k * 0.75) + r * k + vec3(0.5, 0.6, 0.62) * length(o) * 0.05 * pud;
            }`,
          );
      },
      'street',
    );
    const g = new THREE.PlaneGeometry(60, 26);
    g.rotateX(-Math.PI / 2);
    g.translate(4, 0, -13);
    this.street = new THREE.Mesh(g, st);
    this.street.receiveShadow = true;
    this.street.layers.set(LAYER.LIE);
    this.group.add(this.street);
  }

  setSize(w: number, d: number): void {
    this.mesh.geometry.dispose();
    const g = new THREE.PlaneGeometry(w, d);
    g.rotateX(-Math.PI / 2);
    g.translate(w / 2, 0, d / 2);
    // UV in tiles; the texture holds 4x4 of them.
    const uv = g.attributes.uv;
    const p = g.attributes.position;
    for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / 4, p.getZ(i) / 4);
    this.mesh.geometry = g;
  }

  setPattern(kind: FloorPattern, pal: Pal3): void {
    this.mesh.material.map?.dispose();
    const had = !!this.mesh.material.map;
    this.mesh.material.map = floorTexture(kind, pal);
    if (!had) this.mesh.material.needsUpdate = true;
  }

  /** Grime grid from the simulation: two bytes per cell, dirt then wet. */
  bindGrime(data: Uint8Array<ArrayBuffer>, w: number, h: number): void {
    this.grime?.dispose();
    this.grime = new THREE.DataTexture(data, w, h, THREE.RGFormat, THREE.UnsignedByteType);
    this.grime.minFilter = this.grime.magFilter = THREE.LinearFilter;
    this.uniforms.tGrime.value = this.grime;
    this.grime.needsUpdate = true;
  }

  touchGrime(): void {
    this.grime.needsUpdate = true;
  }

  /** Call once a frame, then `stand` for everyone in the shop. */
  clearFloor(): void {
    this.uniforms.uWhos.value = 0;
  }

  stand(x: number, z: number, height: number, k = 1): void {
    const u = this.uniforms;
    if (u.uWhos.value < CROWD) u.uWho.value[u.uWhos.value++].set(x, z, height, k);
  }

  /** Soft contact shade under fixtures and along walls. Rects are in tiles. */
  setContacts(w: number, d: number, rects: { x: number; z: number; w: number; d: number; k?: number }[]): void {
    const S = 16;
    const cv = this.aoCanvas;
    cv.width = w * S;
    cv.height = d * S;
    const c = cv.getContext('2d')!;
    c.fillStyle = '#fff';
    c.fillRect(0, 0, cv.width, cv.height);
    c.filter = 'blur(5px)';
    c.fillStyle = 'rgba(8,24,24,0.55)';
    c.fillRect(-S, -S, S * 1.12, cv.height + S * 2);
    c.fillStyle = 'rgba(8,24,24,0.3)';
    c.fillRect(-S, -S, cv.width + 2 * S, S * 1.1);
    for (const r of rects) {
      c.fillStyle = `rgba(8,24,24,${r.k ?? 0.72})`;
      c.fillRect((r.x - 0.04) * S, (r.z - 0.04) * S, (r.w + 0.08) * S, (r.d + 0.08) * S);
    }
    c.filter = 'none';
    this.ao.dispose();
    this.ao.needsUpdate = true;
    world.uShop.value.set(w, d);
  }
}
