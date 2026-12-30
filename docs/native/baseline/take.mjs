// Takes the baseline pictures of the browser version again, or any of them by name.
//   node docs/native/baseline/take.mjs --shots <driver's shots folder> [name ...]
// Needs the dev server on 5188 and a test browser that takes commands on 5197 (see README.md).
// Nothing in here touches the game: it opens a page, moves things about through window.game, and looks.
import { copyFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { SHOTS } from './shots.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const at = args.indexOf('--shots');
if (at < 0) throw new Error('say where the test browser writes its pictures: --shots <folder>');
const [, folder] = args.splice(at, 2);
const BASE = 'http://localhost:5188/';

const send = async (steps) => {
  const r = await fetch('http://127.0.0.1:5197/', { method: 'POST', body: JSON.stringify(steps) });
  const t = await r.text();
  if (!r.ok) throw new Error(t.slice(0, 1500));
  return JSON.parse(t);
};
const nap = (ms) => new Promise((r) => setTimeout(r, ms));

/** Short names for the things every recipe needs. */
const HELP = `
const G = window.game, UI = document.getElementById('ui');
const nap = (ms) => new Promise((r) => setTimeout(r, ms));
const shut = async () => { for (let i = 0; i < 30 && G.stack.depth; i++) { G.stack.close(G.stack.top); await nap(60); } };
const until = (f, secs = 120) => G.skip(secs, f);
const waiting = (k = 1) => (n) => n.guests.filter((g) => g.state === 'waiting').length >= k;
const sign = () => { const n = G.night, p = n.plannedBus, bus = G.world.stage.street.bus; if (n.phase === 'last') bus.setRoute('', 'NOT IN SERVICE'); else if (p && n.phase === 'shift') bus.setRoute(p.route.no, p.route.name); };
const freeze = () => { sign(); G.night.frozen = true; };
const bare = () => { UI.style.visibility = 'hidden'; };
const cam = (x, y, z, view, yaw = 28, pitch = 35) => { const s = { x, y, z, view, yaw, pitch }; G.wantShot = () => s; G.world.stage.cut(s); };
const close = (g, view = 5.3, dx = 0.55, dz = 0.75, y = 0.72) => { G.focus = { x: g.x, z: g.z, view, t: 1e9 }; cam(g.x + dx, y, g.z + dz, view); };
const shine = (x, z, r = 3, wet = 1) => G.night.grime.splash(x, z, r, -1, wet, G.night.rng);
const foul = (x, z, r = 3) => G.night.grime.splash(x, z, r, 1, 0, G.night.rng);
const bring = (...pax) => { const n = G.night; n.plan.length = 1; n.plan[0].pax = pax.map(([species, need, line, seed = 1, open = false]) => ({ species, need, line, seed, open })); n.plan[0].dwell = 90; n.tally.total = pax.length; n.bus.wait = 0.1; };
`;

const js = async (code) => {
  const [v] = await send([{ do: 'js', code: HELP + code }]);
  if (v && typeof v === 'object' && v.error) throw new Error(v.error);
  return v;
};
const nav = async (url, ready) => {
  await send([{ do: 'nav', url }]);
  for (let i = 0; i < 120; i++) {
    await nap(250);
    const [v] = await send([{ do: 'js', code: `return location.href === ${JSON.stringify(url)} && document.readyState === 'complete' && !!(${ready})` }]).catch(() => [false]);
    if (v === true) return nap(1300);
  }
  throw new Error(`${url} never got going`);
};

await send([{ do: 'size', w: 1920, h: 1080, dpr: 1, mobile: false }, { do: 'inset' }]);
mkdirSync(join(folder, 'baseline'), { recursive: true });
const want = args.length ? SHOTS.filter((s) => args.some((a) => s.name === a || (a.endsWith('*') && s.name.startsWith(a.slice(0, -1))))) : SHOTS;
let open = '';
for (const s of want) {
  try {
    if (s.before) {
      await nav(BASE + s.before.url, 'window.game');
      await js(s.before.js);
      open = '';
    }
    const url = BASE + s.url;
    if (!(s.stay && open === url)) await nav(url, s.url.startsWith('?look') ? 'window.stage' : 'window.game');
    open = url;
    const said = s.js ? await js(s.js) : null;
    await nap(s.wait ?? 500);
    if (s.then) await js(s.then);
    await send([{ do: 'shot', name: `baseline/${s.name}` }]);
    copyFileSync(join(folder, 'baseline', `${s.name}.jpg`), join(here, `${s.name}.jpg`));
    if (s.after) await js(s.after);
    console.log(s.name, said === null || said === undefined ? '' : JSON.stringify(said).slice(0, 3000));
  } catch (e) {
    open = '';
    console.log('FAILED', s.name, String(e).slice(0, 600));
  }
}
