// The line for the computer somebody is sitting at is the one that is lit.
if (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints < 2) {
  for (const a of document.querySelectorAll('.board [data-for]')) a.classList.toggle('lit', a.dataset.for === 'mac');
}

// The muddy floor lies over the clean one, and whoever wipes takes it off. Without this the floor is simply clean.
const box = document.querySelector('.mop');
const mud = box.querySelector('canvas');
const hint = box.querySelector('.hint');
const all = document.querySelector('.floor button');
const g = mud.getContext('2d');
const picture = new Image();
/** Where the mop was last, or nothing when it is off the floor. */
let last = null;
let clean = false;

function spill() {
  g.globalCompositeOperation = 'source-over';
  g.drawImage(picture, 0, 0, mud.width, mud.height);
  clean = false;
  all.textContent = 'Mop all of it';
}

/** One wet patch, soft at the rim. */
function dab(x, y, r) {
  const soft = g.createRadialGradient(x, y, r * 0.55, x, y, r);
  soft.addColorStop(0, '#000');
  soft.addColorStop(1, '#0000');
  g.fillStyle = soft;
  g.fillRect(x - r, y - r, r * 2, r * 2);
}

function wipe(e) {
  const at = mud.getBoundingClientRect();
  const x = ((e.clientX - at.left) / at.width) * mud.width;
  const y = ((e.clientY - at.top) / at.height) * mud.height;
  // As wide on a phone as on a big screen, where the finger covers more of the picture.
  const r = Math.max(90, (38 / at.width) * mud.width);
  const from = last ?? { x, y };
  const steps = Math.ceil(Math.hypot(x - from.x, y - from.y) / (r * 0.3)) || 1;
  g.globalCompositeOperation = 'destination-out';
  for (let i = 1; i <= steps; i++) dab(from.x + ((x - from.x) * i) / steps, from.y + ((y - from.y) * i) / steps, r);
  last = { x, y };
  hint.classList.add('gone');
}

const lift = () => (last = null);
mud.addEventListener('pointerdown', wipe);
mud.addEventListener('pointermove', wipe);
for (const e of ['pointerleave', 'pointercancel']) mud.addEventListener(e, lift);
mud.addEventListener('pointerup', (e) => e.pointerType !== 'mouse' && lift());

all.addEventListener('click', () => {
  hint.classList.add('gone');
  if (clean) return spill();
  g.clearRect(0, 0, mud.width, mud.height);
  clean = true;
  all.textContent = 'Let people walk over it';
});

picture.onload = () => {
  spill();
  mud.hidden = hint.hidden = all.hidden = false;
};
picture.src = './pictures/floor-muddy.webp';
