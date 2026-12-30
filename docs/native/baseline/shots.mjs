// What each baseline picture is and how to get it. `url` is after http://localhost:5188/ ,
// `js` runs in the page first (the short names in it are explained at the top of take.mjs).

/** A shop with nothing standing in the way of the counter, and nobody known yet. */
const OPEN_FLOOR = `
  await shut();
  G.save.fixtures = G.save.fixtures.filter((f) => f.z < 1 || f.x > 5);
  G.save.found = []; G.save.trust = {}; G.save.met = []; G.save.money = 120;
  G.openUp(); await nap(900); await shut();
`;

/** A regular at the counter with the floor in front clean and wet, framed the way the game frames a first sighting. */
const regular = (sp, route, need, line, seed, what) => ({
  name: `regular-${sp}`,
  url: '?day=8&stop&seed=4',
  js: `${OPEN_FLOOR}
    const { ROUTES } = await import('/src/sim/data/routes.ts');
    bring(['${sp}', '${need}', ${JSON.stringify(line)}, ${seed}]);
    G.night.plan[0].route = ROUTES.${route};
    until(waiting()); G.skip(1.6);
    const n = G.night, g = n.guests.find((q) => q.state === 'waiting');
    Object.assign(n.clerk, { x: 0.55, z: g.z, heading: Math.PI / 2 }); G.skip(0.5);
    shine(g.x + 0.7, g.z + 1.1, 2.6, 0.75);
    freeze(); close(g);
    return [g.species, g.spot, n.sight(g).toFixed(2)];`,
  wait: 1800,
  what,
});

/** Clears the look page and gives back what is needed to stand models up in front of a plain backdrop. */
const STUDIO = `
  const T = window.THREE, S = window.stage;
  const C = await import('/src/view/creatures.ts'), P = await import('/src/view/people.ts'), K = await import('/src/view/cast.ts');
  const { still } = await import('/src/view/actor.ts');
  const { setLayer, LAYER } = await import('/src/view/lighting.ts');
  for (const o of S.scene.children) if (!o.isLight && o.children.length) o.visible = false;
  S.street.root.visible = S.shell.root.visible = S.floor.group.visible = false;
  document.getElementById('wait')?.remove();
  S.pipe.renderer.setClearColor('#26332f', 1);
  const model = async (k, seed) => {
    if (k === 'clerk') return new P.Person(P.CLERK);
    return k === 'person' ? new P.Person(P.stranger(seed)) : C.creature(k);
  };
  const stand = (a, x, y, z, ry, m = {}, shadow = true) => {
    const g = new T.Group();
    g.position.set(x, y, z); g.rotation.y = ry; g.add(a.root); S.scene.add(g);
    setLayer(a.root, LAYER.SHARED);
    g.traverse((o) => { if (o.isMesh && !shadow) o.castShadow = false; });
    for (let i = 0; i < 90; i++) a.update(1 / 60, { ...still(), t: 1.2, ...m });
    return g;
  };
  const words = (t, x, y, big) => { const d = document.createElement('div'); d.textContent = t; d.style.cssText = 'position:fixed;transform:translateX(-50%);left:' + x + 'px;top:' + y + 'px;color:#e9f3ec;font:' + (big ? '33px "Jersey 20"' : '22px "Departure Mono"') + ';white-space:pre;text-align:center;z-index:9'; document.body.append(d); };
`;

/** The disguise above, the true form below: front, three-quarter, side, back. */
const sheet = (sp, seed, name) => ({
  name: `sheet-${sp}`,
  what: `${sp[0].toUpperCase()}${sp.slice(1)}: what everybody sees (top) and what the floor sees (bottom), from the front, three-quarter, side and back.`,
  url: '?look&set=decor&nobus&px=540',
  js: `${STUDIO}
    const look = K.disguise('${sp}', ${seed});
    const turns = [0, -0.75, -Math.PI / 2, Math.PI];
    for (const [i, ry] of turns.entries()) {
      const d = new P.Person(look);
      if ('${sp}' === 'beetroot') {
        const leaf = (await import('/src/view/kit.ts')), { SOLID2 } = await import('/src/view/lighting.ts'), { part } = await import('/src/view/actor.ts');
        part(d.head, leaf.at(leaf.join(...[-1, 0.2, 1].map((s, j) => leaf.tris([[0, 0, 0], [s * 0.05 - 0.03, 0.1, 0.01], [s * 0.1, 0.2 + j * 0.02, -0.01], [s * 0.05 + 0.04, 0.09, 0]], [[0, 1, 2], [0, 2, 3]], ['#3f9a44', '#5fbf52', '#2f7a3a'][j]))), 0.02, 0.4, 0), SOLID2);
      }
      stand(d, 1.5 + i * 2, 2.42, 4, ry, {}, false);
      stand(await model('${sp}'), 1.5 + i * 2, 0, 4, ry);
    }
    S.cut({ x: 4.5, y: 2.12, z: 4, yaw: 0, pitch: 7, view: 5.0 });
    words(${JSON.stringify(name)}, 960, 14, true);
    ['front', 'three-quarter', 'side', 'back'].forEach((t, i) => words(t, 960 + (i - 1.5) * 432, 1040));
  `,
  wait: 900,
});

/** The eight in the order the game introduces them. */
const EIGHT = `['moth', 'reservoir', 'beetroot', 'pigeons', 'frost', 'statue', 'fossil', 'signal']`;

/** A full-size shop on a late night: every sort of shelf, half the decorations, a patterned floor. */
const LATE_SHOP = `
  await shut();
  const s = G.save, D = await import('/src/sim/day.ts'), R = await import('/src/sim/shop.ts');
  Object.assign(s.up, { room: 2, deep: 1, floor: 2, mop: 2, basket: 2, backbar: 3, trolley: 1, flap: 1, brew: 1 });
  s.style = { ...s.style, floor: 'rosette', floorPal: 0, wall: 'azulejo', wallPal: 0, counter: '#2f5f86', apron: '#e4572e', sign: 'LAMPLIT', signColor: '#1f5fa8' };
  s.fixtures.length = 0; s.found = []; s.trust = {}; s.money = 9000;
  const put = (kind, x, z, rot, ...ids) => {
    const f = D.place(s, kind, x, z, rot);
    if (!f) throw new Error('no room for ' + kind + ' at ' + x + ',' + z);
    ids.forEach((id, i) => { f.slots[i] = { product: id, qty: 99 }; });
  };
  put('coffee', 0, 0, 0); put('fridge', 7, 0, 0, 'sandwich'); put('fridge', 8, 0, 0, 'water'); put('fridge', 9, 0, 0, 'fizz'); put('fridge', 10, 0, 0, 'milk');
  put('rack', 6, 2, 0, 'socks', 'bulb'); put('rack', 6, 4, 0, 'newspaper', 'painkillers'); put('rack', 6, 6, 0, 'fishflakes', 'plantfood');
  put('rack', 9, 2, 0, 'birdseed', 'biscuits'); put('rack', 9, 4, 0, 'candles', 'salt'); put('freezer', 9, 6, 0, 'ice', 'peas');
  put('grill', 10, 8, 0); put('gumball', 5, 0, 0); put('jukebox', 6, 0, 0); put('plant', 2, 9, 0); put('cat', 3, 9, 0); put('bench', 4, 9, 0); put('aquarium', 6, 9, 0);
  while (s.backbar.length < 3) s.backbar.push({ product: null, qty: 0 });
  ['chocolate', 'crisps', 'batteries'].forEach((id, i) => { s.backbar[i] = { product: id, qty: 99 }; });
  for (const r of R.allSlots(s)) if (r.state.product) r.state.qty = R.capOf(s, r.kind);
  s.money = 212.5;
`;

/** Hand a regular the worst thing in the shop and stop the clock part of the way through what follows. */
const incident = (sp, need, item, secs, what, o = {}) => ({
  name: `incident-${sp}`, url: '?day=8&stop&seed=4', wait: 90, what,
  js: `${OPEN_FLOOR}
    bring(['${sp}', '${need}', '', ${o.seed ?? 20}]);
    until(waiting()); G.skip(1.2);
    const n = G.night, g = n.guests.find((q) => q.state === 'waiting');
    Object.assign(n.clerk, { x: 0.55, z: g.z, heading: Math.PI / 2 }); G.skip(0.3);
    shine(g.x + 0.7, g.z + 1.1, 3, 0.75);
    G.save.taught.push('wrong', 'ice', 'tube', 'power', 'empty', 'crate');
    n.clerk.hands = ['${item}']; n.offer(g);
    G.skip(${secs});
    freeze(); ${o.cam ?? 'cam(g.x + 0.6, 0.72, g.z + 0.7, 6)'};
    return [g.species, g.state, g.act && +g.act.t.toFixed(2)];`,
});

/** A shop with all eight keepsakes, at the very end of a night: the last bus comes next. */
const LAST = `
  await shut();
  const n = G.night;
  G.save.name = 'Bo'; G.save.ended = null; if (!G.save.taught.includes('last')) G.save.taught.push('last');
  for (const sp of ${EIGHT}) if (!G.save.found.includes(sp)) G.save.found.push(sp);
  n.guests.length = 0; n.bus.i = n.plan.length - 1; n.bus.phase = 'away'; n.phase = 'dawn'; n.dawn = 0.01; n.clock = 29 * 60 + 58;
`;

/** A grid of things from the shop with their names under them. \`make\` gives [name, object, scale] for each. */
const catalogue = (name, what, make, o = {}) => ({
  name, what, url: '?look&set=decor&nobus&px=540', wait: 900,
  js: `${STUDIO}
    const list = await (async () => { ${make} })();
    const cols = ${o.cols ?? 6}, dx = ${o.dx ?? 1}, dy = ${o.dy ?? 1.1};
    const view = ${o.view ?? 'dy * Math.ceil(list.length / cols) + 0.1'};
    const rows = Math.ceil(list.length / cols);
    const cx = 4.5, cy = ${o.cy ?? 'rows * dy / 2'};
    const lift = ${o.lift ?? 0.24};
    for (const [i, [label, ob, k = 1]] of list.entries()) {
      const c = i % cols, r = Math.floor(i / cols);
      const x = cx + (c - (cols - 1) / 2) * dx, y = (rows - 1 - r) * dy + ${o.lift ?? 0.24};
      const g = new T.Group(); g.position.set(x, y, 4); g.rotation.set(${o.tilt ?? 0.3}, ${o.turn ?? -0.45}, 0, 'XYZ'); g.scale.setScalar(k); g.add(ob); S.scene.add(g);
      setLayer(g, LAYER.SHARED);
      words(label, 960 + (c - (cols - 1) / 2) * dx * 1080 / view, 540 - (y - ${o.lift ?? 0.24} - cy) * 1080 / view - ${o.up ?? 34});
    }
    S.cut({ x: cx, y: cy, z: 4, yaw: 0, pitch: 0, view: view });
    return list.length;`,
});

export const SHOTS = [
  // ------------------------------------------------------------- the title
  { name: 'title-new', url: '', wait: 4500, what: 'Title screen with nothing saved.' },
  {
    name: 'title-continue', url: '', wait: 4500, what: 'Title screen with a save: the shop behind it is the player’s own.',
    before: { url: '?day=14&stop&seed=4', js: `await shut(); const s = JSON.parse(JSON.stringify(G.save)); s.style = { ...s.style, sign: 'LAMPLIT', signColor: '#1f5fa8', floor: 'rosette', wall: 'azulejo', wallPal: 0, counter: '#2f5f86' }; localStorage.setItem('night-shift.save', JSON.stringify(s));` },
    after: `localStorage.removeItem('night-shift.save');`,
  },
  // ------------------------------------------------------------- the first night
  { name: 'night1-start', url: '?fresh&seed=4', what: 'Night 1 as it opens: worn lino the day shift left, nobody here, the first thing the coach says.' },
  { name: 'night1-first-customer', url: '?fresh&seed=4', js: `return until(waiting());`, wait: 700, what: 'STAND-IN FOR THE OWNER’S FIRST PICTURE. Night 1, the first customer at the counter, the N1 waiting outside.' },
  // ------------------------------------------------------------- the regulars
  regular('moth', 'n12', 'freezing', 'Bit cold tonight.', 11, 'In play the floor shows whoever is at the counter from their left side, facing the counter: here the near wing with its blue eye, the striped body, the ruff and one antenna.'),
  regular('reservoir', 'n4', 'hungry', 'I could eat.', 12, 'Standing water with a fish in it, and a lily pad for a hat. The water gives off its own light.'),
  regular('beetroot', 'n7', 'hungry', 'Something to eat, please.', 13, 'A beetroot from the side: legs, root and leaves, the tail behind, and its eyes just showing at the left edge. The disguise has a leaf sticking out of the hat.'),
  regular('pigeons', 'n22', 'bored', 'Two hours on that bus.', 14, 'Seven pigeons, one on top of another. The white one is fifth.'),
  regular('frost', 'n9', 'sore', 'Everything aches.', 15, 'A lump of frozen snow with crystals on its back. The disguise is in a T-shirt and shorts, and its breath shows.'),
  regular('statue', 'n15', 'freezing', 'Can’t feel my feet.', 16, 'Marble on a plinth, mended with gold, one arm ending at the wrist.'),
  regular('fossil', 'n15', 'hungry', 'What’s good to eat here?', 17, 'A small dinosaur’s bones, tail and all, with a museum label on its chest.'),
  regular('signal', 'n20', 'bored', 'I’ll need something for the ride.', 18, 'A radio mast with a television for a head.'),
  // ------------------------------------------------------------- the same eight, standing still
  sheet('moth', 11, 'MOTH    what it wears, and what it is'),
  sheet('reservoir', 12, 'RESERVOIR    what it wears, and what it is'),
  sheet('beetroot', 13, 'BEETROOT    what it wears, and what it is'),
  sheet('pigeons', 14, 'PIGEONS    what they wear, and what they are'),
  sheet('frost', 15, 'FROST    what it wears, and what it is'),
  sheet('statue', 16, 'STATUE    what it wears, and what it is'),
  sheet('fossil', 17, 'FOSSIL    what it wears, and what it is'),
  sheet('signal', 18, 'SIGNAL    what it wears, and what it is'),
  // ------------------------------------------------------------- the floor
  ...[
    ['floor-1-dirty', 'foul(g.x + 0.7, g.z + 1, 3); foul(g.x + 2, g.z + 2, 3);', 'Dirty: nothing shows, not even that something is being hidden.'],
    ['floor-2-clean-dry', 'shine(g.x + 0.7, g.z + 1, 3, 0);', 'Mopped, then dried: plain, but soft at the edges.'],
    ['floor-3-clean-wet', 'shine(g.x + 0.7, g.z + 1, 3, 1);', 'Just mopped, still wet: sharp. As plain as this floor ever shows anybody.'],
  ].map(([name, act, what]) => ({
    name, what, url: '?day=8&stop&seed=4', wait: 1500,
    js: `${OPEN_FLOOR}
      bring(['moth', 'freezing', 'Bit cold tonight.', 11]);
      until(waiting()); G.skip(1.6);
      const n = G.night, g = n.guests.find((q) => q.state === 'waiting');
      Object.assign(n.clerk, { x: 0.55, z: g.z, heading: Math.PI / 2 }); G.skip(0.3);
      n.grime.dry(999, 15); ${act}
      freeze(); cam(g.x + 0.55, 0.72, g.z + 0.75, 5.3);
      return n.sight(g).toFixed(2);`,
  })),
  ...[['lino', 0], ['tile', 1], ['terrazzo', 2], ['marble', 3]].map(([name, tier]) => ({
    name: `floor-tier-${tier}-${name}`, url: '?day=8&stop&seed=4', wait: 1500,
    what: `Floor upgrade ${tier} of 3, ${name}, mopped and nearly dry.`,
    js: `await shut(); G.save.up.floor = ${tier}; G.save.style.floor = '${['lino', 'checker', 'terrazzo', 'marble'][tier]}'; G.save.style.floorPal = 0;
      ${OPEN_FLOOR}
      bring(['reservoir', 'hungry', 'I could eat.', 12]);
      until(waiting()); G.skip(1.6);
      const n = G.night, g = n.guests.find((q) => q.state === 'waiting');
      Object.assign(n.clerk, { x: 0.55, z: g.z, heading: Math.PI / 2 }); G.skip(0.3);
      shine(g.x + 1.4, g.z + 1, 4, 0.2);
      freeze(); cam(g.x + 0.55, 0.72, g.z + 0.75, 5.3);
      return [n.gloss, n.sight(g).toFixed(2)];`,
  })),
  // ------------------------------------------------------------- a late night
  {
    name: 'late-night-busy', url: '?day=14&stop&seed=4', wait: 1500,
    what: 'STAND-IN FOR THE OWNER’S SECOND PICTURE. A busy late night in the full-size shop: moth, reservoir, pigeons and fossil at the counter, statue and frost waiting for a place, their reflections in the floor.',
    js: `${LATE_SHOP}
      G.openUp(); await nap(900); await shut();
      const n = G.night;
      const { ROUTES } = await import('/src/sim/data/routes.ts');
      bring(['moth', 'bored', 'Long ride ahead.', 11], ['reservoir', 'hungry', 'I could eat.', 12], ['pigeons', 'freezing', 'Cold one, isn’t it?', 14], ['fossil', 'thirsty', 'I’m parched.', 17], ['statue', 'sore', 'Everything aches.', 16], ['frost', 'bored', '', 15]);
      n.plan[0].pax[5] = { ...n.plan[0].pax[5], need: 'sore', line: 'Something hurts.' };
      n.plan[0].route = ROUTES.n15; n.streak = 4; n.clock = 25 * 60 + 50;
      n.clerk.hands = ['hotdog', 'socks', 'bulb'];
      until((q) => q.guests.filter((g) => g.state === 'waiting').length >= 4 && q.guests.filter((g) => g.state === 'browsing' && !g.path.length).length >= 2, 60);
      Object.assign(n.clerk, { x: 0.55, z: 3.4, heading: Math.PI / 2 });
      const at = (sp, x, z, h) => Object.assign(n.guests.find((g) => g.species === sp), { x, z, heading: h, face: h, path: [], t: 0 });
      at('statue', 5.1, 4.6, 1.2); at('frost', 8.4, 5.4, -1.3); G.skip(0.4);
      G.world.stage.street.bus.setRoute('N15', 'MUSEUM');
      for (const g of n.guests) shine(g.x + 0.6, g.z + 1, 1.9, 0.8);
      freeze();
      return n.guests.map((g) => [g.species, g.state, +g.x.toFixed(1), +g.z.toFixed(1), n.sight(g).toFixed(2)]);`,
  },
  // ------------------------------------------------------------- the first night, when the floor gives somebody away
  {
    name: 'night1-look-down', url: '?fresh&bot=expert&stop&seed=4', wait: 4300,
    what: 'Night 1, bus 3. The first moth is at the counter on a dirty floor, and the coach says where to look.',
    js: `until((n) => n.guests.some((g) => g.species === 'moth' && g.state === 'entering' && g.z > 1), 500);
      G.bot = null; const n = G.night;
      for (let z = 1; z < 7; z += 1.5) for (let x = 2; x < 6; x += 1.5) foul(x, z, 1.4);
      until(waiting()); G.skip(0.4); Object.assign(n.clerk, { x: 0.55, z: 3.5, heading: Math.PI / 2, hands: [] });
      for (let z = 1; z < 7; z += 1.5) for (let x = 2; x < 6; x += 1.5) foul(x, z, 1.4);
      G.skip(0.2); freeze(); return n.guests.map((g) => [g.species, g.state, n.sight(g).toFixed(2)]);`,
  },
  {
    name: 'night1-first-moth', url: '?fresh&bot=expert&stop&seed=4', wait: 1300,
    what: 'Night 1. The moment the floor first gives somebody away: time slows to a third for 2.4 seconds and the camera goes down to the reflection.',
    js: `until(() => !!G.focus, 500); G.bot = null; const n = G.night; return [n.guests.map((g) => [g.species, g.state, n.sight(g).toFixed(2)]), G.focus, n.time];`,
  },
  {
    name: 'night1-same-words', url: '?fresh&bot=expert&stop&seed=4', wait: 5200,
    what: 'Night 1, 2.6 seconds of game time later: the camera is back and the coach asks the question the whole game is about.',
    js: `until(() => !!G.focus, 500); G.bot = null; const n = G.night; Object.assign(n.clerk, { mopping: false });`,
  },
  // ------------------------------------------------------------- the day
  { name: 'day-shelves', url: '?day=3&stop&seed=4', js: `await shut(); G.day.go('shelves');`, wait: 900, what: 'Before night 3, Shelves: who is coming (faces for those served before, a dark shape and “Somebody new” for the rest), the bonus terms, what is needed and not out yet, what is on the shelves. The tip at the bottom shows up to night 3.' },
  { name: 'day-fittings', url: '?day=9&stop&seed=4', js: `await shut(); G.day.go('fittings');`, wait: 900, what: 'Before night 9, Fittings: things to put goods on first, then things to make the shop nicer.' },
  { name: 'day-fittings-2', url: '?day=9&stop&seed=4', js: `await shut(); G.day.go('fittings'); G.day.pane.scrollTop = 9999;`, wait: 900, what: 'The same list scrolled to the end.' },
  { name: 'day-kit', url: '?day=9&stop&seed=4', js: `await shut(); G.day.go('kit');`, wait: 900, what: 'Before night 9, Improvements.' },
  { name: 'day-look', url: '?day=9&stop&seed=4', js: `await shut(); G.day.go('look');`, wait: 900, what: 'Before night 9, Look: floors, walls, and colours.' },
  { name: 'day-look-2', url: '?day=9&stop&seed=4', js: `await shut(); G.day.go('look'); G.day.pane.scrollTop = 9999;`, wait: 900, what: 'The same tab scrolled to the end: counter, apron, and the sign outside.' },
  { name: 'day-inspect', url: '?day=9&stop&seed=4', js: `await shut(); const f = G.save.fixtures.find((q) => q.kind === 'rack'); G.day.select(f.uid, 0);`, wait: 900, what: 'One shelf clicked: move, turn, sell, and everything that could stand on it.' },
  { name: 'day-place', url: '?day=9&stop&seed=4', js: `await shut(); G.save.money = 400; G.day.go('fittings'); G.day.buy('stand');`, wait: 900, what: 'Placing a new fitting: a see-through copy on a green patch with the tiles it needs, and the price on the button.' },
  { name: 'day-refused', url: '?day=9&stop&seed=4', js: `await shut(); G.save.money = 400; G.day.go('fittings'); G.day.buy('rack'); G.day.to(4, 0); return G.day.mv.why;`, wait: 900, what: 'The same held over the doorway: the patch goes red and the panel says why not.' },
  // ------------------------------------------------------------- things that open on top
  { name: 'note-first', url: '', js: `G.play(); await nap(1700);`, after: `localStorage.removeItem('night-shift.save');`, what: 'Odete’s first note, over night 1.' },
  { name: 'notebook', url: '?day=9&stop&seed=4', js: `await shut(); G.notes();`, wait: 900, what: 'The notebook before night 9.' },
  { name: 'pause', url: '?night=9&stop&seed=4', js: `await shut(); G.skip(24); sign(); G.menu();`, wait: 900, what: 'Pause, in the middle of night 9.' },
  { name: 'settings', url: '', js: `G.menu();`, wait: 900, what: 'Settings from the title screen.' },
  { name: 'receipt', url: '?night=9&bot=expert&stop&seed=4', js: `await shut(); for (let i = 0; i < 20 && G.mode === 'night'; i++) { G.skip(900); if (G.mode === 'night' && G.night.frozen) { await nap(1500); await shut(); } } return G.mode;`, wait: 4200, what: 'The receipt at the end of night 9, played by the expert bot.' },
  {
    name: 'keepsake', url: '?day=8&stop&seed=4', wait: 1900,
    what: 'A keepsake handed over: the coat is off, the picture has gone in close, and 1.3 seconds later the card comes up.',
    js: `${OPEN_FLOOR}
      G.save.trust.moth = 6; bring(['moth', 'hungry', 'I could eat.', 11]);
      until(waiting()); G.skip(1);
      const n = G.night, g = n.guests.find((q) => q.state === 'waiting');
      Object.assign(n.clerk, { x: 0.55, z: g.z, heading: Math.PI / 2, hands: ['socks'] });
      shine(g.x + 0.7, g.z + 1.1, 3, 0.75); n.offer(g); return G.skip(0.1);`,
  },
  {
    name: 'keepsake-badge', url: '?day=9&stop&seed=4', wait: 1900,
    what: 'The last one, the name badge, asks for a name.',
    js: `${OPEN_FLOOR}
      G.save.found = ['moth', 'reservoir', 'beetroot', 'pigeons', 'frost', 'statue', 'fossil']; G.save.trust.signal = 6; bring(['signal', 'hungry', 'I could eat.', 18]);
      until(waiting()); G.skip(1);
      const n = G.night, g = n.guests.find((q) => q.state === 'waiting');
      Object.assign(n.clerk, { x: 0.55, z: g.z, heading: Math.PI / 2, hands: ['batteries'] });
      shine(g.x + 0.7, g.z + 1.1, 3, 0.75); n.offer(g); return G.skip(0.1);`,
  },
  // ------------------------------------------------------------- what the night does
  { name: 'bus-coming', url: '?night=9&stop&seed=4', js: `await shut(); G.night.bus.wait = 0.1; until((n) => n.bus.phase === 'coming' && n.bus.t > 2.1); freeze(); cam(5.4, 0.9, -1.2, 9);`, wait: 60, what: 'A bus pulling in, 2.1 seconds into its 3.4.' },
  { name: 'bus-open', url: '?night=9&stop&seed=4', js: `await shut(); G.night.bus.wait = 0.1; until((n) => n.guests.filter((g) => g.state !== 'riding').length >= 3); freeze(); cam(5.4, 0.9, -1.2, 9); return G.night.guests.map((g) => [g.species, g.state, +g.z.toFixed(1)]);`, wait: 900, what: 'Doors open, passengers getting off, the pavement telling on them too.' },
  {
    name: 'power-cut', url: '?day=8&stop&seed=4', wait: 1900,
    what: 'A power cut: red battery light, the machine lamps out, only the street and the bus still lit. The rules say the floor shows nothing now (sight 0.00), but the picture still does, only dimmer, and the reservoir as bright as ever. See the end of FEATURE_PARITY.md.',
    js: `${OPEN_FLOOR} bring(['moth', 'freezing', 'Bit cold tonight.', 11], ['reservoir', 'hungry', 'I could eat.', 12]);
      until(waiting(2)); const n = G.night; G.save.taught.push('power'); for (const g of n.guests) shine(g.x + 0.7, g.z + 1, 3, 0.7);
      n.dark = 9; G.skip(1.4); freeze(); return [n.power, n.guests.map((g) => n.sight(g).toFixed(2))];`,
  },
  {
    name: 'tube-out', url: '?day=8&stop&seed=4', wait: 1200,
    what: 'One strip light out, the one over the customers (x 3, z 2): that side of the shop is a little darker, and in the floor the dead tube is a dull bar where the others are white. As with the power cut, the rules say a floor without light shows nothing, and the picture shows it anyway.',
    js: `${OPEN_FLOOR} bring(['moth', 'freezing', 'Bit cold tonight.', 11], ['reservoir', 'hungry', 'I could eat.', 12]);
      until(waiting(2)); const n = G.night; for (const g of n.guests) shine(g.x + 0.7, g.z + 1, 3, 0.7);
      const g = n.guests[0]; let k = 0; n.tubeAt.forEach(([x, z], i) => { if (Math.hypot(x - g.x, z - g.z) < Math.hypot(n.tubeAt[k][0] - g.x, n.tubeAt[k][1] - g.z)) k = i; });
      n.tubes[k] = 0; G.skip(0.5); freeze(); return [k, n.tubeAt, n.guests.map((q) => [q.species, n.sight(q).toFixed(2)])];`,
  },
  {
    name: 'stranded', url: '?day=8&stop&seed=4', wait: 900,
    what: 'Missed the bus: they sit down on the bench with their patience over their head.',
    js: `await shut(); const D = await import('/src/sim/day.ts'); G.save.fixtures = G.save.fixtures.filter((f) => f.z < 1 || f.x > 5); G.save.money = 500; D.place(G.save, 'bench', 3, 7, 0); G.save.found = []; G.save.trust = {}; G.openUp(); await nap(900); await shut();
      bring(['reservoir', 'hungry', 'I could eat.', 12]); G.night.plan.push({ ...G.night.plan[0], pax: [], gap: 60 });
      until(waiting()); G.night.bus.left = 0.05; G.save.taught.push('late', 'strand');
      until((n) => n.guests.some((g) => g.state === 'stranded' && !g.path.length), 60); G.skip(9);
      const n = G.night; Object.assign(n.clerk, { x: 0.55, z: 4.5, heading: Math.PI / 2 }); G.skip(0.3); for (const g of n.guests) shine(g.x + 0.5, g.z + 0.9, 2.5, 0.8); freeze(); return n.guests.map((g) => [g.state, g.seat, +g.x.toFixed(1), +g.z.toFixed(1), +g.patience.toFixed(1)]);`,
  },
  ...[['helper-mop', 'reservoir', 'hungry', 'fishflakes', 12, "g.chore.step === 'do' && g.chore.t < 1.5", 'Looked after once the bus had gone, a reservoir does the floor until morning.'], ['helper-stock', 'moth', 'hungry', 'socks', 11, "g.got && g.chore.step === 'go' && g.path.length < 3", 'Looked after once the bus had gone, a moth keeps the shelves full.']].map(([name, sp, need, item, seed, secs, what]) => ({
    name, what, url: '?day=8&stop&seed=4', wait: 60,
    js: `await shut(); G.save.found = []; G.save.trust = {}; G.save.money = 120; G.openUp(); await nap(900); await shut();
      bring(['${sp}', '${need}', 'I could eat.', ${seed}]); G.night.plan.push({ ...G.night.plan[0], pax: [], gap: 60 });
      until(waiting()); const n = G.night; n.bus.left = 0.05; G.save.taught.push('late', 'strand');
      until((q) => q.guests.some((g) => g.state === 'stranded'), 60); G.skip(2);
      for (const r of n.slots) if (r.state.product && r.kind === 'rack') r.state.qty = 1;
      const g = n.guests[0]; n.clerk.hands = ['${item}']; n.offer(g); Object.assign(n.clerk, { x: 0.55, z: 3, heading: Math.PI / 2 });
      until(() => g.state === 'helping' && ${secs}, 60); G.skip(0.2);
      shine(g.x + 0.5, g.z + 0.9, 2.5, 0.8); freeze(); cam(Math.min(6, g.x + 0.4), 0.6, g.z + 0.6, 6); return [g.state, g.chore && g.chore.step, g.got, g.says && g.says.text];`,
  })),
  // ------------------------------------------------------------- the wrong thing
  incident('moth', 'hungry', 'candles', 1.6, 'Moth and candles: up to the nearest strip light, which breaks at 1.2 seconds.'),
  incident('reservoir', 'hungry', 'fizz', 2.2, 'Reservoir and fizzy drink: it comes apart into a wide, spotless puddle.'),
  incident('beetroot', 'hungry', 'pickles', 1.5, 'Beetroot and pickled onions: runs about, dropping soil.', { cam: 'cam(g.x + 0.5, 0.72, g.z + 0.5, 6.6)' }),
  incident('pigeons', 'freezing', 'fizz', 1.5, 'Pigeons and fizzy drink: seven separate pigeons, and the shelves with them.', { cam: 'cam(g.x + 0.9, 0.9, g.z + 0.6, 7)' }),
  incident('frost', 'freezing', 'coffee', 1.0, 'Frost and coffee: stamps, and the floor freezes round it for 34 seconds.'),
  incident('statue', 'freezing', 'pickles', 0.3, 'Statue and pickled onions: dust, then fifteen seconds of not moving at all.'),
  incident('fossil', 'hungry', 'glue', 1.1, 'Fossil and superglue: a roar that costs the bus eight seconds and three things off the shelves.'),
  incident('signal', 'sore', 'water', 0.34, 'Signal and water: sparks, just before the whole street goes dark for nine seconds.'),
  // ------------------------------------------------------------- morning, and the two ways it ends
  { name: 'dawn', url: '?night=9&stop&seed=4', js: `await shut(); const n = G.night; n.guests.length = 0; n.bus.i = n.plan.length - 1; n.bus.phase = 'away'; n.phase = 'dawn'; n.dawn = 12; n.clock = 29 * 60 + 58; n.grime.splash(4, 4, 7, -1, 0.3, n.rng); G.skip(0.2);`, wait: 2500, what: 'Dawn on night 9: the last sixteen seconds, for tidying up.' },
  { name: 'lights-out', url: '?night=9&stop&seed=4', js: `await shut(); const n = G.night; n.guests.length = 0; n.bus.i = n.plan.length - 1; n.phase = 'dawn'; n.dawn = 0.4; n.clock = 30 * 60; n.grime.splash(4, 4, 7, -1, 0.3, n.rng); G.skip(3); bare();`, wait: 1750, what: 'After closing: the strip lights go off one by one behind the receipt (the receipt is hidden here).' },
  { name: 'last-bus', url: '?night=14&stop&seed=4', js: `${LAST} until((q) => q.phase === 'last' && q.bus.phase === 'open', 60); G.skip(1.5); sign(); n.grime.splash(4, 4, 7, -1, 0.5, n.rng); return [n.phase, n.bus.phase];`, wait: 2200, what: 'All eight things found: one more bus, NOT IN SERVICE.' },
  { name: 'last-bus-outside', url: '?night=14&stop&seed=4', js: `${LAST} until((q) => q.phase === 'last' && q.bus.phase === 'open', 60); Object.assign(n.clerk, { x: 4.4, z: -2, heading: Math.PI }); G.skip(1.2); sign(); return [n.phase, n.clerk.outside];`, wait: 1800, what: 'The one time the clerk can go out of the door.' },
  { name: 'ending-left', url: '?night=14&stop&seed=4', js: `${LAST} until((q) => q.phase === 'last' && q.bus.phase === 'open', 60); n.interact({ kind: 'board', x: 4.4 }); G.tick(0.01);`, wait: 9500, what: 'Got on: the shop from outside, with nobody in it.' },
  { name: 'ending-left-name', url: '?night=14&stop&seed=4', js: `${LAST} until((q) => q.phase === 'last' && q.bus.phase === 'open', 60); n.interact({ kind: 'board', x: 4.4 }); G.tick(0.01); await nap(8200); for (let i = 0; i < 9 && G.lines.open && G.lines.i < 2; i++) { G.lines.next(); await nap(900); } return [G.mode, G.lines.i];`, wait: 1500, what: 'Got on, further into the lines. The picture keeps pulling back.' },
  { name: 'ending-stayed-1', url: '?night=14&stop&seed=4', js: `${LAST} until((q) => q.phase === 'last' && q.bus.phase === 'open', 60); n.interact({ kind: 'stay' }); G.tick(0.01);`, wait: 8900, what: 'Stayed: the bus has gone.' },
  { name: 'ending-stayed-2', url: '?night=14&stop&seed=4', js: `${LAST} until((q) => q.phase === 'last' && q.bus.phase === 'open', 60); n.interact({ kind: 'stay' }); G.tick(0.01); await nap(8200); for (let i = 0; i < 12 && G.lines.open && G.lines.i < 2; i++) { G.lines.next(); await nap(700); } return [G.mode, G.lines.i];`, wait: 1500, what: 'Stayed: out on the clean floor, and there is somebody in it.' },
  { name: 'ending-stayed-3', url: '?night=14&stop&seed=4', js: `${LAST} until((q) => q.phase === 'last' && q.bus.phase === 'open', 60); n.interact({ kind: 'stay' }); G.tick(0.01); await nap(8200); for (let i = 0; i < 14 && G.lines.open && G.lines.i < 4; i++) { G.lines.next(); await nap(700); } return [G.mode, G.lines.i];`, wait: 1500, what: 'Stayed: the reflection waves. Nobody above the floor does.' },
  {
    name: 'badge-night', url: '?day=14&stop&seed=4', wait: 1600,
    what: 'The rest of the night after the badge: everything handed back shows on the clerk above the floor as well, until the next scene is set up.',
    js: `${OPEN_FLOOR}
      const n = G.night;
      G.save.found = ${EIGHT}.slice(0, 7); G.save.met = ${EIGHT}; G.save.trust = { signal: 6.5 };
      for (const sp of G.save.found) G.world.clerk.addKeepsake(sp);
      bring(['signal', 'hungry', '', 18]);
      until(waiting()); G.skip(1.6);
      const g = n.guests.find((q) => q.state === 'waiting');
      n.clerk.hands = ['batteries']; n.offer(g); G.tick(0.02);
      for (let i = 0; i < 40 && !G.stack.depth; i++) await nap(200);
      const card = document.querySelector('#ui input'); if (card) { card.value = 'Bo'; card.dispatchEvent(new Event('input')); }
      await nap(300); G.stack.close(G.stack.top); await nap(1500);
      Object.assign(n.clerk, { x: 2.4, z: 5.4, heading: 0.5, hands: [] }); n.guests.length = 0; G.skip(0.3); shine(3, 6.3, 3, 0.8);
      freeze(); cam(2.7, 0.5, 5.7, 5);
      return [G.save.found.length, G.save.name];`,
  },
  // ------------------------------------------------------------- things to build from
  catalogue('goods', 'All 25 things the shop can sell, with their names.', `
    const { PRODUCTS } = await import('/src/sim/data/products.ts'), { goodsGeo } = await import('/src/view/goods.ts'), { SOLID } = await import('/src/view/lighting.ts');
    return Object.entries(PRODUCTS).map(([id, p]) => [p.name, new T.Mesh(goodsGeo(id), SOLID)]);`, { cols: 7, dx: 0.62, dy: 0.62, lift: 0.17, up: 30 }),
  catalogue('fittings', 'Every fitting and decoration, empty.', `
    const { FIXTURES } = await import('/src/sim/data/fixtures.ts'), { buildFitting } = await import('/src/view/fittings.ts');
    return Object.entries(FIXTURES).map(([id, f]) => { const b = buildFitting(id); b.tick?.(1.3, 1, 0.016); b.setProgress?.(1, 1); return [f.name, b.root, 0.78]; });`, { cols: 6, dx: 1.7, dy: 2.02, lift: 0.36, up: 26, tilt: 0.36, turn: -0.5, view: 6.15 }),
  catalogue('strangers', 'Sixteen of the ordinary people the game can make up: numbers 1 to 16.', `
    return Array.from({ length: 16 }, (_, i) => { const p = new P.Person(P.stranger(i + 1)); for (let k = 0; k < 60; k++) p.update(1 / 60, { ...still(), t: 1.2 }); return ['stranger(' + (i + 1) + ')', p.root]; });`, { cols: 8, dx: 0.93, dy: 2.02, lift: 0.22, up: 20, tilt: 0.12, turn: -0.5, view: 4.16 }),
  {
    name: 'clerk', url: '?look&set=decor&nobus&px=540', wait: 900, what: 'The clerk above the floor (top) and what the floor shows of the clerk before anything has been handed back (bottom): walking about, holding one thing, holding three, carrying a stock crate, mopping, and from behind.',
    js: `${STUDIO}
      const base = { x: 0, z: 0, vx: 0, vz: 0, heading: 0, speed: 0, dist: 0, hands: [], crate: 0, mopping: false, slide: 0 };
      const poses = [['standing', {}, -0.5], ['holding', { hands: ['sandwich'] }, -0.5], ['holding three', { hands: ['bulb', 'socks', 'coffee'] }, -0.5], ['stock crate', { crate: 1 }, -0.5], ['mopping', { mopping: true, speed: 1, dist: 0.3 }, -0.5], ['from behind', {}, Math.PI - 0.5]];
      for (const row of [0, 1]) for (const [i, [name, c, ry]] of poses.entries()) {
        const v = new K.ClerkView('#e4572e', [], false);
        for (let k = 0; k < 90; k++) v.update(1 / 60, { ...base, ...c });
        v.root.traverse((o) => { if (!o.isMesh) return; const lie = o.layers.isEnabled(LAYER.LIE), truth = o.layers.isEnabled(LAYER.TRUTH); if (row ? lie : truth) o.visible = false; });
        const g = new T.Group(); g.position.set(4.5 + (i - 2.5) * 1.18, row ? 0.05 : 2.15, 4); g.rotation.y = ry; g.add(v.root); S.scene.add(g); setLayer(g, LAYER.SHARED);
        if (row) words(name, 960 + (i - 2.5) * 1.18 * 1080 / 4.3, 1046);
      }
      S.cut({ x: 4.5, y: 1.98, z: 4, yaw: 0, pitch: 8, view: 4.3 });
      words('ABOVE THE FLOOR', 210, 20); words('IN THE FLOOR', 190, 560);`,
  },
  {
    name: 'keepsakes', url: '?look&set=decor&nobus&px=540', wait: 900, what: 'What the floor shows of the clerk, from nothing to everything, in the order the regulars first come in. In play the badge is seldom the last. Shown the right way up.',
    js: `${STUDIO}
      const base = { x: 0, z: 0, vx: 0, vz: 0, heading: 0, speed: 0, dist: 0, hands: [], crate: 0, mopping: false, slide: 0 };
      const names = ['nothing yet', '+ scarf', '+ umbrella', '+ boots', '+ hat', '+ mittens', '+ watch', '+ coat', '+ badge'];
      for (let i = 0; i < 9; i++) for (const row of [0, 1]) {
        const v = new K.ClerkView('#e4572e', ${EIGHT}.slice(0, i), i === 8);
        for (let k = 0; k < 90; k++) v.update(1 / 60, base);
        v.root.traverse((o) => { if (o.isMesh && o.layers.isEnabled(LAYER.LIE)) o.visible = false; });
        const g = new T.Group(); g.position.set(4.5 + (i - 4) * 0.8, row ? 0.08 : 2.12, 4); g.rotation.y = row ? Math.PI - 0.5 : -0.5; g.add(v.root); S.scene.add(g); setLayer(g, LAYER.SHARED);
        if (row) words(names[i], 960 + (i - 4) * 0.8 * 1080 / 4.2, 1044);
      }
      S.cut({ x: 4.5, y: 1.95, z: 4, yaw: 0, pitch: 6, view: 4.2 });`,
  },
  {
    name: 'keepsakes-busy', url: '?look&set=decor&nobus&px=540', wait: 900, what: 'The same reflection at work: standing, walking, holding something, carrying stock, mopping. Top: the seven things without the badge. Bottom: with it. The umbrella and the mittens go where the arms go. Shown the right way up.',
    js: `${STUDIO}
      const base = { x: 0, z: 0, vx: 0, vz: 0, heading: 0, speed: 0, dist: 0, hands: [], crate: 0, mopping: false, slide: 0 };
      const does = [['standing', {}], ['walking', { speed: 4.2, dist: 0.29 }], ['holding', { hands: ['water'] }], ['carrying stock', { crate: 1 }], ['mopping', { mopping: true }]];
      for (const [i, [name, c]] of does.entries()) for (const row of [0, 1]) {
        const v = new K.ClerkView('#e4572e', row ? ${EIGHT} : ${EIGHT}.filter((k) => k !== 'signal'), !!row);
        for (let k = 0; k < 90; k++) v.update(1 / 60, { ...base, ...c });
        v.root.traverse((o) => { if (o.isMesh && o.layers.isEnabled(LAYER.LIE)) o.visible = false; });
        const g = new T.Group(); g.position.set(4.5 + (i - 2) * 1.4, row ? 0.08 : 2.12, 4); g.rotation.y = 0.75; g.add(v.root); S.scene.add(g); setLayer(g, LAYER.SHARED);
        if (row) words(name, 960 + (i - 2) * 1.4 * 1080 / 4.2, 1044);
      }
      S.cut({ x: 4.5, y: 1.95, z: 4, yaw: 0, pitch: 6, view: 4.2 });`,
  },
  {
    name: 'line-up', url: '?look&set=decor&nobus&px=540', wait: 900, what: 'Everybody at one scale, a line every half tile: the clerk, somebody ordinary, and the eight as they come in (top) and as they are (bottom).',
    js: `${STUDIO}
      const sizes = {};
      const measure = (k, o) => { o.updateWorldMatrix(true, true); const b = new T.Box3().setFromObject(o), v = b.getSize(new T.Vector3()); sizes[k] = [v.x, v.y, v.z].map((n) => +n.toFixed(2)); };
      const kinds = ['clerk', 'person', ...${EIGHT}];
      const line = (y, c) => { const m = new T.Mesh(new T.PlaneGeometry(9, 0.012), new T.MeshBasicMaterial({ color: c })); m.position.set(4.5, y, 4); S.scene.add(m); };
      for (const r of [0, 2.55]) for (let i = 0; i <= 4; i++) line(r + i * 0.5, i % 2 ? '#64766d' : '#a9bcb1');
      for (const [i, k] of kinds.entries()) {
        const x = 4.5 + (i - 4.5) * 0.86;
        const d = k === 'clerk' ? new P.Person(P.CLERK) : new P.Person(k === 'person' ? P.stranger(5) : K.disguise(k, 10 + i));
        if (k === 'clerk') d.torso.add(P.apronMesh('#e4572e'));
        const top = stand(d, x, 2.55, 4, 0, {}, false); measure('above ' + k, top);
        top.rotation.y = -0.35;
        if (k === 'clerk' || k === 'person') { const p = new P.Person(k === 'clerk' ? P.CLERK : P.stranger(5)); if (k === 'clerk') { for (const o of [p.root]) o.traverse((q) => { if (q.isMesh) q.visible = false; }); p.torso.add(P.apronMesh('#e4572e')); } stand(p, x, 0, 4, -0.35, {}, false); }
        else { const t = await model(k); const g = stand(t, x, 0, 4, 0, {}, false); measure('below ' + k, g); g.rotation.y = -0.35; }
        words(k === 'person' ? 'anybody' : k, 960 + (i - 4.5) * 0.86 * 1080 / 5.15, 1040);
      }
      S.cut({ x: 4.5, y: 2.36, z: 4, yaw: 0, pitch: 0, view: 5.15 });
      return sizes;`,
  },
];
