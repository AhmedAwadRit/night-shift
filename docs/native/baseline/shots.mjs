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
  url: '?look&set=decor&nobus&px=540',
  js: `${STUDIO}
    const { LEAF } = K, look = K.disguise('${sp}', ${seed});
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
  regular('moth', 'n12', 'freezing', 'Bit cold tonight.', 11),
  regular('reservoir', 'n4', 'hungry', 'I could eat.', 12),
  regular('beetroot', 'n7', 'hungry', 'Something to eat, please.', 13),
  regular('pigeons', 'n22', 'bored', 'Two hours on that bus.', 14),
  regular('frost', 'n9', 'sore', 'Everything aches.', 15),
  regular('statue', 'n15', 'freezing', 'Can’t feel my feet.', 16),
  regular('fossil', 'n15', 'hungry', 'What’s good to eat here?', 17),
  regular('signal', 'n20', 'bored', 'I’ll need something for the ride.', 18),
  // ------------------------------------------------------------- the same eight, standing still
  sheet('moth', 11, 'MOTH    what it wears, and what it is'),
  sheet('reservoir', 12, 'RESERVOIR    what it wears, and what it is'),
  sheet('beetroot', 13, 'BEETROOT    what it wears, and what it is'),
  sheet('pigeons', 14, 'PIGEONS    what they wear, and what they are'),
  sheet('frost', 15, 'FROST    what it wears, and what it is'),
  sheet('statue', 16, 'STATUE    what it wears, and what it is'),
  sheet('fossil', 17, 'FOSSIL    what it wears, and what it is'),
  sheet('signal', 18, 'SIGNAL    what it wears, and what it is'),
];
