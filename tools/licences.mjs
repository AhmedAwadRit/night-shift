// Gathers the licences of everything the built page carries into one file.
//   node tools/licences.mjs
import { readFileSync, writeFileSync } from 'node:fs';

const USED = [
  ['three.js', 'three', 'https://threejs.org'],
  ['Jersey 10', '@fontsource/jersey-10', 'https://github.com/scfried/soft-type-jersey'],
  ['Jersey 20', '@fontsource/jersey-20', 'https://github.com/scfried/soft-type-jersey'],
  ['Departure Mono', '@fontsource/departure-mono', 'https://departuremono.com'],
];

const out = USED.map(([name, pkg, url]) => {
  const v = JSON.parse(readFileSync(`node_modules/${pkg}/package.json`, 'utf8')).version;
  const text = readFileSync(`node_modules/${pkg}/LICENSE`, 'utf8').replace(/\r\n/g, '\n').trim();
  return `${name} (${pkg} ${v})\n${url}\n\n${text}\n`;
});
writeFileSync('public/licences.txt', `Night Shift carries these with it. Everything else in it, the models, pictures, music and sounds, is made by its own code.\n\n${out.join(`\n${'-'.repeat(72)}\n\n`)}`);
