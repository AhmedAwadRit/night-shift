// Copies of the browser version's own models, for standing in until the real ones come.
//   node native/dev/bench_export/export.mjs            writes native/assets/models/stand_in/<group>/<id>.glb
// Reads src/ and never writes to it. Uses its own small server and an Edge with no window.
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../../..');
const out = join(root, 'native/assets/models/stand_in');
const tmp = mkdtempSync(join(tmpdir(), 'ns-export-'));
const fwd = (p) => p.replaceAll('\\', '/');
let finish;
const finished = new Promise((r) => (finish = r));

const server = await createServer({
  root, configFile: false, cacheDir: join(tmp, 'vite'), logLevel: 'warn', optimizeDeps: { noDiscovery: true },
  resolve: { alias: [
    { find: /^three$/, replacement: fwd(join(root, 'node_modules/three/build/three.module.js')) },
    { find: /^three\/addons\/(.*)$/, replacement: fwd(join(root, 'node_modules/three/examples/jsm')) + '/$1' },
  ] },
  server: { port: 5291, strictPort: false, hmr: false, host: '127.0.0.1' },
  plugins: [{ name: 'take', configureServer(s) {
    s.middlewares.use((q, r, next) => {
      const u = new URL(q.url, 'http://x');
      if (u.pathname === '/export.html') {
        r.setHeader('content-type', 'text/html');
        r.end('<!doctype html><title>exporting</title><script type="module" src="/native/dev/bench_export/page.js"></script>');
        return;
      }
      if (u.pathname !== '/save') return next();
      const parts = [];
      q.on('data', (c) => parts.push(c));
      q.on('end', () => {
        const name = u.searchParams.get('name');
        if (name && /^[a-z]+\/[a-z0-9_]+$/.test(name)) {
          const f = join(out, name + '.glb');
          mkdirSync(dirname(f), { recursive: true });
          writeFileSync(f, Buffer.concat(parts));
          console.log(name, Buffer.concat(parts).length >> 10, 'KB');
        } else finish(u.searchParams.get('failed') ?? 'ok');
        r.end('ok');
      });
    });
  } }],
});
await server.listen();
const url = server.resolvedUrls.local[0] + 'export.html';
const edge = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', '--disable-gpu', '--no-first-run', '--mute-audio', `--user-data-dir=${join(tmp, 'edge')}`, url], { stdio: 'ignore' });
const timer = setTimeout(() => finish('took too long'), 120000);
const said = await finished;
clearTimeout(timer);
edge.kill();
await server.close();
console.log(said);
process.exit(said === 'ok' ? 0 : 1);
