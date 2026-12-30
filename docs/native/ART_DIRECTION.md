# Art direction

**The picture:** a small mint-lit room at the end of a wet road. Everything you can touch
in it is worn, specific and somebody's. Everything outside it is dark, and larger.

The owner likes the look that exists and wants it kept: pixelated 3D, bottle green, strip
light, orange bus, a floor that tells the truth. What they reject is thinness: tapered
tubes for people, plain boxes for products, bare rooms, stiff movement. So the job is
**density and construction, not a new style.**

## Five rules that decide most arguments

1. **If you can name the primitive, it is not finished.** A coat is not a cone. It has a
   back panel, two fronts that overlap, a collar that stands, sleeves set into shoulders.
2. **Build it the way it is built.** A shelf has uprights, brackets, a lip and a price
   rail because real ones do. Parts that meet have a seam, a gap or a fixing.
3. **Silhouette, then big shapes, then value, then detail.** Judge at 100 pixels tall. A
   detail that vanishes there still has to be right for the title screen, which comes
   about three times closer, but it never rescues a weak silhouette.
4. **Colour is truth.** What stands above the floor is raincoat-coloured: navy, putty,
   slate, olive, plum-brown. What the floor shows is saturated and alive. Only orange,
   yellow and mint belong to the shop itself.
5. **Worn, never dirty for its own sake.** Wear goes where hands, feet, trolleys and mops
   go. Each mark has a cause you could name.

## Light

Night. The shop is the only bright thing for miles, and it is not very bright. Pools of
mint under the tubes, falling away to teal in the corners. The fridge is colder and
bluer. The coffee machine and the till glow a little warm. Outside, sodium orange from
the lamps, warm yellow from the bus windows, and then nothing. Shadows are dark teal and
never pure black; a player must always be able to read a product, a face and a reflection.

Loneliness first. It starts as comfort: a lit room, rain on glass. It turns slowly, by
things being slightly wrong, never by a bang.

## Pixels

- About 540 lines, whole-number scaling, point sampling everywhere. Ordered dither where a
  gradient would band. No blur, no heavy bloom, no film grain, no scanlines.
- One pixel size in the whole picture. A texture finer or coarser than its neighbour
  looks pasted on.
- Textures are painted, not photographed and not noise: big flat shapes, a light edge
  where an edge would catch light, a dark line where two parts meet, a few chosen marks.
- Steps in a ramp shift in hue as well as value: shadows towards petrol, lights towards
  mint indoors and amber outdoors.

## People

About five heads tall. Heads, hands and feet a little large so they read from above;
everything else in believable proportion, with shoulders, elbows, hips and knees where
the clothes hang from and fold at. Nobody is cute. Nobody is a mannequin. Everybody has
been up since six.

From this camera you mostly see the top and one side of somebody: hair or hat, shoulders,
the hang of a coat, hands, shoes. Spend there first, then on the face.

Faces are painted pixels on modelled structure: brow, nose, cheek and jaw are geometry,
eyes and mouth are texture that can change. Two dark pixels and a line of brow must be
enough to tell tired from worried.

No two customers share a silhouette. Each disguise is the coat that customer *would have
picked*, slightly wrong in a way you notice only on the second visit.

## What the floor shows

The truth is more detailed than the lie. These are not monsters. They are tired customers
who are a moth, a lake, a beetroot, seven pigeons, some weather, a statue, a small
dinosaur and a radio programme. Strange, sad, funny, lovely, and now and then
uncomfortable. Every one of them should make somebody say "oh, *that's* who it is".

The clerk's reflection is an apron with nobody in it. It is never explained by the art.

## Objects

Every product has a made-up brand, a shape you would know in the dark, and a colour no
neighbour shares. Read order: shape, colour, then label. Type on a label may be real
words if they fit in the pixels; otherwise bars and blocks, never scribble.

The shop belongs to people. Odete works days: her mug, her handwriting, her cushion. The
lost property box is under the counter. Nothing points at it.

## Palette

`art/lib/house.py` holds these ramps, dark to light, as `RAMP`. Paint from them.

| Ramp | | For |
| --- | --- | --- |
| petrol | `#071011 #102a2a #17393a #1f4b49 #2c625c #3f7f74` | Shadow, structure |
| teal | `#0f332f #1b5549 #236b5d #2f8270 #4a9e88 #74bda5` | Shopfront, signs |
| mint | `#4f8a78 #6fa892 #8fc3aa #b6e4c5 #d6f3de #effdf2` | Tube light, enamel, tile |
| cream | `#8a7c62 #b09f80 #d3c4a2 #f3ebd5 #fbf6e6` | Paper, plastic, old white |
| orange | `#5e2313 #8f3518 #c04c22 #e86a32 #f58f52 #ffb98a` | The bus, the apron, what needs you |
| amber | `#6b3d0c #a5630f #d98a1f #ffb84a #ffd587 #fff0c4` | Sodium light, LEDs, brass |
| red | `#3f1414 #6e1f20 #9c302d #c94b42 #e0756a #f0a79b` | Warnings, few products |
| navy | `#0b1220 #172333 #243449 #35495f #4d6580 #7590a8` | Night, coats |
| putty | `#3b352c #5b5243 #7d725d #9e9379 #bdb298 #d8cfb8` | Raincoats, cardboard |
| slate | `#1b2023 #2e3639 #4a5457 #6b7678 #939d9c #c0c8c5` | Metal, coats, tarmac |
| wood | `#2c1a10 #4b2c1a #6f4526 #966239 #bb854f #d9ab74` | Crates, stools, frames |
| leaf | `#14301c #1f4d2a #2f7337 #4f9b45 #86c25b #c2e07e` | Plants, some labels |
| water | `#0c2c4a #14508a #1f7fc0 #4db4e6 #96dcf6 #d8f6ff` | Reflections, cold things |
| plum | `#2a1530 #4a2352 #743a7d #a45ba5 #cf8fc8 #efc6e3` | The world under the floor |
| bone | `#5c5a52 #8b887c #b5b1a2 #d8d4c4 #efece0` | Marble, plaster, fossil |
| skin_a, skin_b, skin_c | five steps each | People |
| hair_dark, hair_brown, hair_ginger, hair_grey | four steps each | People |

## What we are not making

Photorealism. First person. A tidy modern shop simulator. Mobile-game gloss. Cute
bobble-heads. LEGO. Neon. Bloom as a substitute for light. Noise as a substitute for
detail. A horror game that shouts.
