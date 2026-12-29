// Draws the icon from a small map of letters and writes it out at every size.
//   node tools/icon.mjs
// Above the line, somebody in a coat. Below it, what the floor shows.
import { deflateSync } from 'node:zlib';
import { writeFileSync } from 'node:fs';

const INK = { '.': '#12352e', '-': '#0b2520', d: '#22332f', c: '#6f7d86', C: '#59656e', s: '#e0b48c', h: '#3b444b', H: '#2c3338', w: '#dcefe4', o: '#e4572e', O: '#b83e1c', y: '#ffb21e', b: '#2f6fc0', k: '#0d1f1b', m: '#f3ead2' };
const MAP = [
  '................',
  '......HHHH......',
  '.....HhhhhH.....',
  '....HHHHHHHH....',
  '.....skssks.....',
  '....CCccccCC....',
  '...CccccccccC...',
  '...CccccccccC...',
  '....CccccccC....',
  'wwwwwwwwwwwwwwww',
  '--oo--myym--oo--',
  '-oyyoommmmooyyo-',
  '-oybyoommooybyo-',
  '--oyyoommooyyo--',
  '---ooo-kk-ooo---',
  '------y--y------',
];

const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const crc = (() => {
  const t = Array.from({ length: 256 }, (_, n) => {
    for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1;
    return n >>> 0;
  });
  return (b) => {
    let c = 0xffffffff;
    for (const x of b) c = t[(c ^ x) & 255] ^ (c >>> 8);
    return (c ^ 0xffffffff) >>> 0;
  };
})();
const chunk = (type, data) => {
  const body = Buffer.concat([Buffer.from(type), data]);
  const out = Buffer.alloc(body.length + 8);
  out.writeUInt32BE(data.length, 0);
  body.copy(out, 4);
  out.writeUInt32BE(crc(body), body.length + 4);
  return out;
};

/** Whole pixels only, with a margin of wall round the outside if they do not divide evenly. */
function png(size, pad = 0) {
  const k = Math.floor((size * (1 - pad * 2)) / 16);
  const off = Math.floor((size - k * 16) / 2);
  const rows = [];
  for (let y = 0; y < size; y++) {
    const row = Buffer.alloc(1 + size * 3);
    for (let x = 0; x < size; x++) {
      const mx = Math.min(15, Math.max(0, Math.floor((x - off) / k)));
      const my = Math.min(15, Math.max(0, Math.floor((y - off) / k)));
      rgb(INK[MAP[my][mx]]).forEach((v, i) => (row[1 + x * 3 + i] = v));
    }
    rows.push(row);
  }
  const head = Buffer.alloc(13);
  head.writeUInt32BE(size, 0);
  head.writeUInt32BE(size, 4);
  head.set([8, 2, 0, 0, 0], 8);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', deflateSync(Buffer.concat(rows), { level: 9 })), chunk('IEND', Buffer.alloc(0))]);
}

MAP.forEach((r, i) => {
  if (r.length !== 16) throw new Error(`row ${i} is ${r.length} wide`);
});
const cells = MAP.flatMap((r, y) => [...r.matchAll(/(.)\1*/g)].map((m) => `<path fill="${INK[m[1]]}" d="M${m.index} ${y}h${m[0].length}v1H${m.index}z"/>`)).join('');
writeFileSync('public/icon.svg', `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" shape-rendering="crispEdges">${cells}</svg>\n`);
writeFileSync('public/icon-192.png', png(192));
writeFileSync('public/icon-512.png', png(512));
writeFileSync('public/icon-mask.png', png(512, 0.12));
