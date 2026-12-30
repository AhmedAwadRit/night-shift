// Copies the shop's printed matter out of the browser version, so that nobody has to type it again.
//
//   npx tsx tools/native/parity/export_data.ts            write native/data/*.json
//   npx tsx tools/native/parity/export_data.ts --check    say whether what is there is still the same
//
// Every file in src/sim/data becomes a file of the same name holding everything it exports that is
// not code. A few words and tables live inside code instead: those are read from the source, or
// caught by running it.
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { NAMES, SHOP, SONGS } from '../../../src/audio/music';
import { Coach } from '../../../src/coach';
import { GAIT } from '../../../src/sim/grime';
import { Night } from '../../../src/sim/night';
import { newSave } from '../../../src/sim/shop';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const OUT = join(ROOT, 'native/data');
const source = (p: string) => readFileSync(join(ROOT, 'src', p), 'utf8').replace(/\r\n/g, '\n');
const need = <T>(v: T | null | undefined, what: string): T => {
  if (v === null || v === undefined) throw new Error(`could not find ${what}: has the browser version changed?`);
  return v;
};
const literal = (code: string): unknown => new Function(`return (${code});`)();

/** A table that a module keeps to itself, read from its source. */
const table = (file: string, name: string): unknown =>
  literal(need(source(file).match(new RegExp(`^const ${name}(?:: [^=]+)? = ([\\s\\S]*?^[\\]}]);$`, 'm')), `${name} in ${file}`)[1]);

/** Every quoted string in a bit of code. */
const strings = (code: string): string[] => (code.match(/'(?:[^'\\]|\\.)*'/g) ?? []).map((q) => literal(q) as string);

/** The browser marks up keys and stress in HTML. Here a button is named by what it does, so whatever it is bound to can be shown. */
export const plain = (html: string): string => {
  const t = html.replace('<kbd>Space</kbd>', '{mop}').replace('<kbd>E</kbd>', '{act}').replace('<kbd>Tab</kbd>', '{notes}').replace(/<(\/?)b>/g, '[$1b]');
  if (/<\/?\w+>/.test(t)) throw new Error(`markup nobody expected: ${html}`);
  return t;
};

/** Walks a coach through a first night with nobody real in it, and writes down what it says. */
function hints(touch: boolean): Record<string, string> {
  const out: Record<string, string> = {};
  let said = '';
  const save = newSave();
  const n = { frozen: false, clerk: { hands: [] as string[] }, guests: [] as { species: string; state: string }[], tally: { mopped: 0, served: 0 }, sight: () => 0 };
  const c = new Coach(n as never, save, { say: (t: string) => void (said = t) } as never, () => touch);
  const hear = (id: string, dt = 0.1) => {
    said = '';
    c.update(dt);
    out[id] = plain(need(said || null, `the coach's words for "${id}"`));
  };
  hear('mop');
  n.tally.mopped = 2;
  hear('mopped');
  n.guests = [{ species: 'person', state: 'waiting' }];
  c.update(0.1);
  hear('take');
  n.clerk.hands = ['sandwich'];
  c.update(0.1);
  hear('give');
  // Only the version for thumbs says what is being handed over.
  out.give = out.give.replace('cheese sandwich', '{item}');
  if (touch !== out.give.includes('{item}')) throw new Error('the coach names what is being handed over in other places now');
  n.tally.served = 1;
  hear('easy');
  n.guests = [{ species: 'moth', state: 'waiting' }];
  c.update(0.1);
  hear('look');
  n.sight = () => 1;
  c.update(0.1);
  hear('same', 3);
  n.guests = [];
  n.tally.served = 4;
  hear('notes');
  return out;
}

/** What the game itself explains the first time it happens, and the one line for the last bus. */
function tips(): Record<string, unknown> {
  const src = source('game.ts');
  const out: Record<string, unknown> = {};
  for (const m of src.matchAll(/coach\?\.tip\('(\w+)', (.+), ([\d.]+)\);/g)) {
    const said = strings(m[2].includes('?') && !m[2].startsWith('\'') ? m[2].slice(m[2].indexOf('?')) : m[2]).map(plain);
    if (said.length === 2) out[m[1]] = { machine: said[0], shelf: said[1], secs: Number(m[3]) };
    else if (said.length === 1) out[m[1]] = { text: said[0], secs: Number(m[3]) };
    else throw new Error(`cannot read the tip about "${m[1]}"`);
  }
  const want = ['late', 'empty', 'crate', 'wrong', 'tube', 'power', 'strand', 'ice'];
  if (Object.keys(out).sort().join() !== [...want].sort().join()) throw new Error(`expected tips about ${want}, found ${Object.keys(out)}`);
  out['last-bus'] = { text: need(src.match(/case 'last-bus':[\s\S]*?hud\.say\(('.*?')\);/), 'the line for the last bus')[1].replace(/^'|'$/g, '') };
  return out;
}

/** The small notices the game puts up: missed buses, new notes, people warming to you. */
function notices(): Record<string, unknown> {
  const src = source('game.ts');
  const one = (from: string) => strings(need(src.match(new RegExp(`case '${from}':[\\s\\S]*?hud\\.tell\\(\\[([^\\]]*)\\]`)), `the notice for ${from}`)[1])[0];
  const learned = strings(need(src.match(/case 'learned':[\s\S]*?hud\.tell\((.*)\);/), 'the notices for notes')[1]);
  const what = need(src.match(/const what = (.+);\n\s*this\.hud\.tell\(\[.*?`(.+?)`\]/), 'the notice about trust');
  const trust = (level: number, many: boolean) => {
    const verb = new Function('e', 'many', `return ${what[1]};`)({ level }, many) as string;
    return what[2].replace(/\$\{SPECIES.+?\}/, '{name}').replace('${what}', verb);
  };
  return {
    broke: one('broke'), strand: one('strand'), walkout: one('walkout'), met: learned[0], learned: learned[1],
    trust: { one: [trust(1, false), trust(2, false)], many: [trust(1, true), trust(2, true)] },
  };
}

/** What people say on their way home, and how the three aims read on the receipt. */
function night(): Record<string, unknown> {
  const said = [...source('sim/night.ts').matchAll(/this\.goHome\(g, (.+)\);/g)].map((m) => strings(m[1].slice(m[1].indexOf('?') + 1)));
  if (said.map((s) => s.length).join() !== '2,1,1') throw new Error('people go home with different words now');
  const n = new Night({ ...newSave(), night: 9 }, 1);
  const read = (total: number, served: number, refused: number, stranded: number) => {
    Object.assign(n.tally, { total, served, refused, stranded });
    return n.goals().map((g) => [g.name, g.missed].map((t) => t.replaceAll('%', '%%').replace(/\d+/, '%d')));
  };
  const some = read(20, 9, 0, 0);
  const few = read(9, 9, 5, 1);
  return {
    HOME: { helped: said[0][0], stranded: said[0][1], fed_up: said[1][0], after: said[2][0] },
    GOALS: {
      'nobody-left': { name: some[0][0], stranded: few[0][1], left: some[0][1] },
      'first-time': { name: some[1][0], name_one: few[1][0], wrong: few[1][1], served: some[1][1] },
      'clean-floor': { name: some[2][0], clean: some[2][1] },
    },
  };
}

async function everything(): Promise<Map<string, unknown>> {
  const files = new Map<string, unknown>();
  for (const f of readdirSync(join(ROOT, 'src/sim/data')).sort()) {
    const m = (await import(pathToFileURL(join(ROOT, 'src/sim/data', f)).href)) as Record<string, unknown>;
    files.set(f.replace('.ts', ''), Object.fromEntries(Object.entries(m).filter(([, v]) => typeof v !== 'function')));
  }
  Object.assign(files.get('routes') as object, { SHAPE: table('sim/data/routes.ts', 'SHAPE'), RUN: table('sim/data/routes.ts', 'RUN'), OPENING: table('sim/data/routes.ts', 'OPENING') });
  files.set('grime', { MASKS: table('sim/grime.ts', 'MASKS'), GAIT });
  files.set('night', night());
  files.set('coach', { HINTS: { keys: hints(false), touch: hints(true) }, TIPS: tips(), NOTICES: notices() });
  files.set('music', { SONGS, SHOP, NAMES });
  return files;
}

export async function main(check: boolean): Promise<boolean> {
  const files = await everything();
  mkdirSync(OUT, { recursive: true });
  const wrong: string[] = [];
  for (const [name, data] of files) {
    const p = join(OUT, `${name}.json`);
    // Short lists read better on one line.
    const text = `${JSON.stringify(data, null, '\t').replace(/\[\n\s*([^[\]{}]*?)\n\s*\]/g, (_, s: string) => `[${s.replace(/,\n\s*/g, ', ')}]`)}\n`;
    if (JSON.stringify(JSON.parse(text)) !== JSON.stringify(data)) throw new Error(`${name} did not survive being written down`);
    if (!check) writeFileSync(p, text);
    else if (!existsSync(p) || readFileSync(p, 'utf8').replace(/\r\n/g, '\n') !== text) wrong.push(`${name}.json`);
  }
  for (const f of readdirSync(OUT)) if (f.endsWith('.json') && !files.has(f.replace('.json', ''))) wrong.push(`${f} (nothing exports it)`);
  if (check) console.log(wrong.length ? `not what the browser version says: ${wrong.join(', ')}` : `${files.size} data files match the browser version`);
  else console.log(`wrote ${files.size} files to ${OUT}`);
  return !wrong.length;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main(process.argv.includes('--check')).then((ok) => process.exit(ok ? 0 : 1));
