# Goods

The 25 things on sale, and a second copy of six of them (`_b`: crisps, socks, sandwich,
newspaper, peas, ice) so that no two alike stand side by side. 31 models in
`native/assets/models/products/`, 82 to 684 triangles each, 128 texels a unit.

| File | What it is |
| --- | --- |
| `first.py`, `more.py` | the goods, one function each |
| `kit.py` | shapes with a flat place for every label, light and dirt baked into the paint, drawings in seconds |
| `brands.py` | lettering, barcodes, small marks |
| `ship.py` | writes the `.glb` for the game and the `.blend` to open |
| `lineup.py` | all of them at once: colour, grey, shadow, labels covered |
| `shelf.tscn` | all of them in the shop, in its own light |

    python art/products/lineup.py                               no Blender, about four minutes
    python tools/native/bl.py art/products/ship.py [id ...]     write the models, all or some
    node tools/native/gltf/check.mjs native/assets/models/products
    python tools/native/gd.py shot <repository>/art/products/shelf.tscn --view all --view near --out x_{view}.png

To look at one while working on it, in Python: `study(more.MAKE['peas'](), 'peas.png')`, from
`kit`. Never edit a `.blend` in `blend/`: the next build writes over it. Change the function.

## In the game

Origin under the middle, front towards +z. One mesh, one painted material, and `<id>_glass` where
something can be seen through. Nothing moves. `label` sits on the barcode, or on the front of
what is made in the shop (coffee, hot dog); its own front looks away from the goods.

## Who is who

Known by outline first, then by colour, then by name. No two on the same fitting share a main
colour, and what comes closest in colour differs in height and outline.

| Id | Name on it | Outline | Colours |
| --- | --- | --- | --- |
| `sandwich` | SEQUEIRA | the only slope | bread `#e8c98f`, cheese `#ffc91f`, brown card `#8a5a2b` |
| `water` | FONTES | waisted bottle | clear blue, navy band |
| `fizz` | GASPAR, GINJA | short can | crimson `#d0173f`, white wave, silver top |
| `milk` | LEITE | gabled carton | white, black patches `#1f262b`, blue foot `#2f86e0` |
| `newspaper` | VESPERA | flat, folded | grey white |
| `painkillers` | DORES | box with a blister sheet sticking out | red `#d9382f`, white band |
| `socks` | CORDEIRO, WOOL | a pair of feet | red and cream stripes |
| `bulb` | LUZ | ball over a box | honey glass `#ffe07a`, blue `#2359b5` and yellow box |
| `candles` | CANDEIAS | bundle with an uneven top | cream wax, indigo band `#2f3a8c`, gold flame |
| `fishflakes` | ROBALO | tub under a wide lid | lemon lid, orange `#f27a22`, blue band |
| `salt` | SALT | tin with a spout | blue `#1f63c4`, white |
| `plantfood` | HORTA | jug, handle, neck to one side | green `#2b9444`, white cap, cream label |
| `pickles` | CEBOLA | round jar | white onions in green, old brass lid `#b98529` |
| `birdseed` | PARDAL | tall sack, folded top | brown paper `#d9b67c`, green top, blue bird |
| `biscuits` | BISCAIA | roll with a clear end | pink `#ee6f96`, biscuit |
| `crisps` | BATATA | blown-up bag, two frilled ends | yellow `#ffc81f`, red ends |
| `chocolate` | FINO | thin slab, bitten foil | purple `#8b47c9`, gold, brown squares |
| `glue` | PEGADO | bottle on a card with a peak | yellow and black stripes, red nozzle |
| `batteries` | FAISCA | four in a row, with nubs | copper `#e0812c`, cyan `#2fd0da`, black feet |
| `foil` | PRATA | long box, lid standing up | silver, red `#dd3524`, cream lid |
| `ice` | NEVE, ICE | knotted bag | clear blue, blue tie |
| `peas` | VERDE | soft square bag | green `#2c9a3e` right to the top |
| `lolly` | FRIAS | narrow, on a stick | red, amber, green |
| `coffee` | PIRES | cup with a lid | brown lid `#705645` and sleeve, cream cup |
| `hotdog` | LOBO | long and low | sausage red, bun, paper boat |

The names are ordinary surnames, and people sell what they are called. Dry small print is
welcome. Nothing on a label may give away what a customer is.

## Traps

- **Letters bleed.** At playing size four texels become one, so white letters turn a dark field
  pale. Where the colour has to carry, keep the letters near it in tone, or leave them out: the
  plus on the batteries and the cup on the coffee are the same brown, darker.
- **A freezer shows the upper half, a rack the front, a turned rack the back.** The peas are green
  at the top for that reason. All four sides and the underside are painted.
- **The lower third of a soft bag looks at the floor** and is always dark. No name there.
- **Yellow goes olive in the dark end of the shop.** `finish()` shades yellow and red towards
  burnt umber, everything else towards petrol. Stripes on yellow stay thinner than the yellow.
- **Glass** has no back: it needs a painted wall on its far side (`inward=True`) and something in
  it. Under about 50 of 255 it vanishes, over about 120 it is milk.
- **Racks are 0.43 between shelves, places in the fridge 0.36 apart.** Nothing is over 0.38 tall,
  and the sandwich is a little narrower than its first drawing so that two fit.
- `prism()` counts its thickness backwards from `y`, the front.
