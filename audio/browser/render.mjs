// Renders the browser version's sounds to 32-bit WAV files, in a private, silent, headless Edge.
//   node audio/browser/render.mjs <jobs.json> <out folder> <scratch folder> [port]
// Jobs are described in page.ts. Give a jobs file holding "facts" to be told what exists.
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';

const [jobsFile, outDir, scratch, portArg] = process.argv.slice(2);
if (!scratch) {
  console.log('node audio/browser/render.mjs <jobs.json> <out folder> <scratch folder> [port]');
  process.exit(1);
}
const here = dirname(fileURLToPath(import.meta.url));
const port = Number(portArg ?? 5231);
const jobs = JSON.parse(readFileSync(jobsFile, 'utf8'));
mkdirSync(outDir, { recursive: true });
// The table of throats is private to its file. In the bundle, and only there, it is let out.
const throats = {
  name: 'throats',
  setup: (b) => b.onLoad({ filter: /src[\\/]audio[\\/]voices\.ts$/ }, (a) => ({ contents: readFileSync(a.path, 'utf8') + '\nexport { THROAT };\n', loader: 'ts' })),
};
const code = (await build({ plugins: [throats], entryPoints: [join(here, 'page.ts')], bundle: true, write: false, format: 'iife', target: 'es2022', logLevel: 'error' })).outputFiles[0].text;

const wav = (f32) => {
  const head = Buffer.alloc(58);
  head.write('RIFF', 0); head.writeUInt32LE(50 + f32.length, 4); head.write('WAVEfmt ', 8);
  head.writeUInt32LE(18, 16); head.writeUInt16LE(3, 20); head.writeUInt16LE(2, 22); head.writeUInt32LE(44100, 24); head.writeUInt32LE(44100 * 8, 28); head.writeUInt16LE(8, 32); head.writeUInt16LE(32, 34); head.writeUInt16LE(0, 36);
  head.write('fact', 38); head.writeUInt32LE(4, 42); head.writeUInt32LE(f32.length / 8, 46); head.write('data', 50); head.writeUInt32LE(f32.length, 54);
  return Buffer.concat([head, f32]);
};

let at = 0, failed = 0;
const t0 = Date.now();
let finished;
const done = new Promise((r) => (finished = r));
const server = createServer((q, r) => {
  const u = new URL(q.url, 'http://x');
  const id = u.searchParams.get('id');
  const parts = [];
  q.on('data', (d) => parts.push(d));
  q.on('end', () => {
    const body = Buffer.concat(parts);
    const file = (ext) => {
      const p = resolve(outDir, `${id}.${ext}`);
      mkdirSync(dirname(p), { recursive: true });
      return p;
    };
    if (u.pathname === '/') return r.setHeader('content-type', 'text/html').end('<!doctype html><meta charset="utf-8"><title>render</title><script src="/page.js"></script>');
    if (u.pathname === '/page.js') return r.setHeader('content-type', 'text/javascript').end(code);
    if (u.pathname === '/facts') writeFileSync(join(outDir, 'facts.json'), body);
    if (u.pathname === '/next') {
      const j = at < jobs.length ? jobs[at++] : null;
      if (!j) setTimeout(finished, 200);
      if (j && at % 100 === 0) console.log(`${at}/${jobs.length}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
      return r.setHeader('content-type', 'application/json').end(JSON.stringify(j));
    }
    if (u.pathname === '/done') writeFileSync(file('wav'), wav(body));
    if (u.pathname === '/log') writeFileSync(file('json'), body);
    if (u.pathname === '/fail') { failed++; console.log('FAILED', id, body.toString().slice(0, 400)); }
    r.end('ok');
  });
}).listen(port, '127.0.0.1');

// A profile of its own for every run: the last one can stay locked for a moment after its browser has gone.
const profile = join(scratch, `edge-${port}-${process.pid}`);
mkdirSync(profile, { recursive: true });
const exe = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
if (!existsSync(exe)) throw new Error('Edge is not where it usually is');
const edge = spawn(exe, ['--headless=new', `--user-data-dir=${profile}`, '--no-first-run', '--no-default-browser-check', '--mute-audio', '--disable-extensions', '--disable-sync', '--disable-background-networking', '--disable-component-update', '--disable-gpu', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', `http://127.0.0.1:${port}/`], { stdio: 'ignore' });
const stop = () => { try { edge.kill(); } catch { /* already gone */ } };
process.on('SIGINT', () => { stop(); process.exit(1); });
const limit = setTimeout(() => { console.log(`gave up at ${at}/${jobs.length}`); stop(); process.exit(1); }, 1000 * Number(process.env.NS_LIMIT ?? 1500));
await done;
clearTimeout(limit);
const gone = new Promise((r) => edge.once('exit', r));
stop();
await Promise.race([gone, new Promise((r) => setTimeout(r, 5000))]);
server.close();
try { rmSync(profile, { recursive: true, force: true, maxRetries: 8, retryDelay: 300 }); } catch { console.log(`left behind: ${profile}`); }
console.log(`${jobs.length} asked for, ${failed} failed, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
process.exit(failed ? 1 : 0);
