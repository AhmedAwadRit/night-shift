# The specification

The owner's words, unedited, as given on 30 December 2026. Everything here outranks
every other document in this folder.

```text
Act as the lead developer, creative director, technical director
and art director of Night Shift.

I want you to undertake a comprehensive native redevelopment,
visual refinement, 3D modeling, animation, atmosphere and
presentation overhaul of the existing game.

IMPORTANT: Read this entire specification before continuing
development.

The existing game is practically complete in terms of its
gameplay, nights, customers, progression, upgrades and story.

I am satisfied with the fundamental concept, artistic direction,
supernatural reflection mechanic and overall gameplay identity.

I am dissatisfied with:

- The browser-based implementation.
- The extremely simplistic character models.
- The lack of detail in character clothing and anatomy.
- The simplistic product models.
- The lack of environmental detail.
- The limited character animations.
- The lack of satisfying physical interactions.
- The unpolished user interface.
- The lack of a professional title screen.
- The lack of sufficient atmospheric depth.
- The overall unfinished presentation.

Your responsibility is to elevate the existing game to the
quality of a professionally produced commercial indie game
without destroying its existing identity.

You are authorized to research, install relevant free tools,
configure MCP servers, install Claude Code skills, inspect the
existing implementation, develop original assets, implement
improvements, perform testing and produce development builds.

Do not purchase software, subscribe to services, spend paid API
credits or publicly release the game without my permission.

Do not simply provide a development plan.

Execute the work.

============================================================
1. CRITICAL PLATFORM CORRECTION
============================================================

I DO NOT WANT A BROWSER GAME.

Night Shift must become a genuine standalone native Windows
desktop video game.

I do not want:

- WebGL
- A WebGPU browser application
- HTML5 gameplay
- A localhost server
- Electron
- Tauri web wrappers
- A packaged website
- Browser-dependent gameplay
- A requirement for an internet connection

The target platform is:

- Windows x86_64
- Godot 4, current stable compatible release
- Native rendering
- Forward+ renderer where appropriate
- Vulkan on supported hardware
- Native executable
- Offline gameplay
- Local save files

Use Blender for 3D asset production.

Use Godot's native systems for gameplay, lighting, animations,
materials, shaders, UI, audio and scene management.

The game must support:

- Fullscreen
- Borderless windowed mode
- Windowed mode
- Resolution selection
- Configurable graphics settings
- Configurable audio settings
- Keyboard and mouse
- Controller support
- Adjustable controls
- Persistent save files
- Pause functionality
- Main menu
- Native application exit

The existing browser application should be preserved as a
reference implementation.

Do not continue developing the browser version as the primary
release platform.

============================================================
2. PRESERVE THE EXISTING GAME
============================================================

Before implementing the native migration, inspect and document
the complete existing project.

Create a recoverable backup and dedicated native development
branch or isolated development directory.

Do not delete or overwrite the original implementation.

Preserve:

- All existing nights.
- All existing customers.
- All supernatural identities.
- All customer requests.
- All existing dialogue.
- All story progression.
- All existing endings.
- All upgrade systems.
- All economic systems.
- All item interactions.
- All stock and restocking systems.
- All bus arrival and departure schedules.
- The wet floor system.
- The mopping mechanic.
- The supernatural reflection mechanic.
- Existing secrets.
- Existing audio assets.
- Existing save data and progression where possible.
- All established gameplay rules.
- The existing isometric perspective.

Create a detailed feature parity matrix.

Use the existing browser version to verify the behavior of
the new native implementation.

Reuse compatible source assets, data and logic wherever
appropriate.

Investigate a browser-save export and native-save import
solution if saves already exist.

Do not restart the game design from scratch.

This is a platform migration and comprehensive quality overhaul
of an existing game.

============================================================
3. GAME IDENTITY
============================================================

Night Shift is an atmospheric supernatural convenience store
game set at a bus terminus.

The player works inside a small convenience store during
night shifts.

Customers initially appear human.

Mopping the floor reveals their true supernatural identities
through the reflections on the wet floor.

Some examples include:

- A moth wearing a coat.
- Seven pigeons sharing a single coat.
- A fossil.
- A body of water.
- Other existing supernatural customers.

Customer requests may mean different things depending on their
actual supernatural identity.

For example, a customer saying they are freezing may require
coffee if they are human or salt if they are a body of water.

The player's own reflection is an empty apron with nobody
inside it.

Discovering why is an important part of the existing narrative.

CRITICAL:

The supernatural reflections are INTENTIONAL.

They are not rendering errors.

They are not incorrect character models.

Do not replace supernatural reflections with normal human
reflections.

Do not remove the supernatural creatures.

Do not make the reflections identical to the customers.

Preserve the existing customer-to-monster relationships.

The visual distinction between the ordinary customer and
their supernatural reflection is the central mechanic of
the entire game.

Preserve the mystery and existing narrative reveals.

============================================================
4. ARTISTIC DIRECTION
============================================================

The intended aesthetic is a highly polished, 32-bit-inspired,
pixelated 3D indie game.

I want:

- A gloomy nighttime atmosphere.
- Low ambient illumination.
- Moody fluorescent lighting.
- Detailed pixelated 3D models.
- Deliberate retro rendering.
- Dark teal and green environmental tones.
- Warm orange exterior lighting.
- Wet reflective surfaces.
- Dark and atmospheric surroundings.
- Subtle supernatural horror.
- A sense of loneliness.
- A feeling of working somewhere familiar yet unsettling.
- Strong environmental storytelling.
- Deliberately crafted low-resolution textures.
- Detailed silhouettes.
- Smooth and responsive gameplay.

Preserve the current isometric camera.

Preserve the general shop layout and recognizable visual
identity shown in my attached screenshots.

I do not want:

- Photorealistic graphics.
- A first-person game.
- A generic modern convenience store simulator.
- Generic low-poly AI-generated assets.
- Mobile-game aesthetics.
- Excessively cute cartoon characters.
- LEGO-like characters.
- Characters constructed from primitive shapes.
- Excessive neon lighting.
- Oversaturated colors.
- Excessive bloom.
- Excessive visual noise.
- A uniformly bright retail environment.
- An unnecessarily dark environment where gameplay is unclear.

The game should look deliberately retro and artistically
detailed.

Low-resolution rendering must never be used as an excuse for
poor modeling, poor anatomy or missing details.

============================================================
5. VISUAL REFERENCE RESEARCH
============================================================

Conduct substantial visual and technical research into:

- Crow Country
- SIGNALIS
- Mouthwashing
- The Closing Shift
- The Convenience Store
- Paratopic
- Coffee Talk
- Papers, Please
- Death and Taxes
- Dredge
- Dave the Diver

Study specific artistic and technical qualities:

Crow Country:
- Retro character modeling.
- Dense environmental detail.
- Carefully composed environments.
- Readable silhouettes.

SIGNALIS:
- Restrained color grading.
- Pixelated visual presentation.
- Atmospheric lighting.
- Interface consistency.

Mouthwashing:
- Distinct character designs.
- Character personality.
- Environmental tension.

The Closing Shift and The Convenience Store:
- Retail atmosphere.
- Nighttime isolation.
- Environmental audio.
- Mundane interactions becoming unsettling.

Coffee Talk:
- Character expression.
- Customer interactions.
- Dialogue presentation.

Papers, Please and Death and Taxes:
- Physical interfaces.
- Tactile gameplay interactions.
- Context-sensitive information.

Dredge:
- Gradual supernatural escalation.
- Atmospheric changes.
- Environmental unease.

Dave the Diver:
- Detailed interactive animations.
- Responsive gameplay feedback.
- Environmental activity.

Collect relevant reference screenshots, study development
techniques and create a project-specific visual reference board.

Develop an original visual identity.

Do not reproduce proprietary game assets, characters,
environments, interfaces or music.

============================================================
6. DEVELOPMENT TOOLS, MCP SERVERS AND SKILLS
============================================================

Before beginning implementation, inspect the available
development environment.

Identify:

- Operating system
- CPU
- GPU
- Available memory
- Blender version
- Godot version
- Python environment
- Existing MCP servers
- Existing Claude Code skills
- Existing project dependencies
- Current repository state

Research, inspect, install and configure the following relevant
free tools where compatible.

Check their current documentation, maintenance status,
compatibility and licenses before installation.

Prefer project-scoped configuration.

Avoid unnecessary duplicate servers and conflicting extensions.

Verify functionality through actual execution.

Do not claim a tool has been successfully configured simply
because its files have been downloaded.

------------------------------------------------------------
6.1 BLENDER MCP
------------------------------------------------------------

https://github.com/ahujasid/mcp-for-blender

Use for:

- Direct Blender control.
- Python-based modeling.
- Custom mesh construction.
- Existing mesh inspection.
- Vertex and edge manipulation.
- UV editing.
- Material development.
- Character rigging.
- Multi-angle visual inspection.
- Wireframe inspection.
- Animation inspection.
- Reference matching.
- Rendering.

Typical installation:

claude mcp add blender uvx mcp-for-blender

uvx mcp-for-blender install-addon

Verify the current installation instructions.

If the live MCP cannot be configured, use Blender background
Python execution and rendered image inspection.

Do not replace unavailable modeling capabilities with final
primitive placeholders.

------------------------------------------------------------
6.2 BLENDER GAME ASSET PRODUCTION
------------------------------------------------------------

https://github.com/majidmanzarpour/blender-game-skills

Primary skill:

blender-image-to-3d

Typical installation:

npx skills add majidmanzarpour/blender-game-skills --skill blender-image-to-3d -a claude-code

Use its available reference-based production workflow.

Inspect and use its relevant scripts where compatible:

- review_render.py
- compose_review.py
- world_gate.py
- validate.py
- bake_maps.py
- export_delivery.py
- roundtrip.py

Use these for:

- Proportion verification.
- Reference comparison.
- Silhouette verification.
- Geometry validation.
- UV validation.
- Texture baking.
- Rigging verification.
- Export verification.
- Reimport testing.

------------------------------------------------------------
6.3 SPECIALIST BLENDER SKILLS
------------------------------------------------------------

https://github.com/arjun988/blender-skills

Install or make available the relevant specialist skills.

Prioritize:

- blender-director
- blender-modeler
- character-artist
- character-archetypes
- creature-artist
- prop-artist
- environment-artist
- vehicle-artist
- hard-surface
- vegetation-artist
- archviz
- sculpting
- retopology
- uv-workflow
- texture-workflow
- materials
- lookdev
- cloth-sim
- hair-groom
- geometry-nodes
- lighting
- camera-cinematography
- rendering
- animation
- rigging
- compositing
- vfx-fx
- physics-sim
- export-pipeline

Verify actual skill availability.

Activate specialists according to the work being performed.

------------------------------------------------------------
6.4 HUMAN CHARACTER CREATION
------------------------------------------------------------

MPFB2:

https://extensions.blender.org/add-ons/mpfb/

https://github.com/makehumancommunity/mpfb2

Dedicated MCP:

https://github.com/makehumancommunity/mpfb-mcp

Use these where compatible for:

- Anatomical base meshes.
- Natural body proportions.
- Human facial structure.
- Character variation.
- Skeletons and rigging.
- Animation-ready topology.

Transform the resulting geometry into the game's distinctive
stylized retro aesthetic.

Do not import generic realistic humans directly into the game.

Use anatomical references as a foundation for deliberately
stylized character creation.

------------------------------------------------------------
6.5 GODOT MCP
------------------------------------------------------------

Primary:

https://github.com/OREBRON/godot-mcp

Alternative if necessary:

https://github.com/slangwald/godot-mcp

Choose a compatible implementation.

Use for:

- Scene creation.
- Runtime inspection.
- Node management.
- Material inspection.
- Shader development.
- Input simulation.
- Gameplay testing.
- Frame inspection.
- Native game screenshots.
- Debugging.

Do not rely exclusively on Blender previews.

Inspect the final result inside the actual Godot runtime.

------------------------------------------------------------
6.6 GODOT CLAUDE SKILLS
------------------------------------------------------------

https://github.com/alexmeckes/godot-claude-skills

Prioritize:

- godot-shader
- godot-scene-design
- godot-interactive
- godot-live-edit

Use compatible specialist workflows for:

- GDScript architecture.
- Native rendering.
- Pixelation shaders.
- Wet floor rendering.
- Alternate reflections.
- Lighting.
- Animation.
- Camera composition.
- Native interface development.
- Runtime testing.

------------------------------------------------------------
6.7 PIXEL ART AND TEXTURE PRODUCTION
------------------------------------------------------------

Use Aseprite if already installed and licensed.

Otherwise evaluate compatible free tools such as LibreSprite,
Krita and Python Pillow.

Use for:

- Custom pixel-art textures.
- Product labels.
- Store advertisements.
- Fictional brands.
- Customer portraits.
- Facial expressions.
- Interface icons.
- Bitmap typography.
- Animated UI assets.
- Signage.
- Environmental decals.

Create a consistent pixel density.

Avoid uncontrolled image filtering and blurry textures.

------------------------------------------------------------
6.8 AUDIO PRODUCTION
------------------------------------------------------------

REAPER MCP:

https://github.com/xDarkzx/Reaper-MCP

Freesound MCP:

https://github.com/MuShan-bit/freesound-mcp

Game SFX Skill:

https://github.com/GhazaGG/Game-Sound-Effect-for-Claude

Sonniss game audio collections:

https://sonniss.com/gameaudiogdc/

Use appropriately licensed audio assets.

Prioritize original recordings, licensed Foley and CC0 assets.

Use REAPER only if installed and appropriately licensed or
within an authorized evaluation period.

Use available free alternatives where necessary.

------------------------------------------------------------
6.9 ASSET VALIDATION
------------------------------------------------------------

https://github.com/KhronosGroup/glTF-Validator

https://github.com/donmccurdy/glTF-Transform

https://github.com/zeux/meshoptimizer

Use compatible tools for:

- Asset validation.
- Mesh inspection.
- Texture optimization.
- Geometry optimization.
- Animation compatibility.
- Export verification.

Protect the deliberately pixelated aesthetic.

Do not automatically smooth or filter away intentional
low-resolution visual details.

============================================================
7. MULTI-AGENT DEVELOPMENT TEAM
============================================================

Act as the lead developer and orchestrate actual specialist
subagents using available Claude Code agent capabilities.

Use up to 10 concurrent subagents where available.

Respect actual concurrency and usage limits.

Use coordinated development waves when necessary.

Do not merely simulate multiple specialist roles within one
response.

Establish the following specialist roster:

1. Lead Technical Architect
2. Godot Native Migration Engineer
3. Gameplay Preservation Engineer
4. Creative Director
5. Retro Graphics Specialist
6. Visual Reference Researcher
7. Blender Character Artist
8. Blender Creature Artist
9. Clothing and Accessories Artist
10. Character Rigging Specialist
11. Character Animation Specialist
12. Environment and Interior Artist
13. Product and Prop Artist
14. Exterior and Bus Terminus Artist
15. Pixel Art Texture Artist
16. Lighting and Atmosphere Artist
17. Reflection Shader Engineer
18. Wet Floor and Water Specialist
19. Supernatural Visual Effects Artist
20. UI/UX Designer
21. Graphic Design and Typography Specialist
22. Title Screen and Cinematic Designer
23. Interaction Designer
24. Audio Director
25. Foley and Environmental Audio Specialist
26. Narrative Preservation Reviewer
27. Performance Optimization Engineer
28. Gameplay QA Engineer
29. Independent Visual Quality Reviewer
30. Native Build and Packaging Engineer

Each agent must:

- Inspect the relevant existing implementation.
- Read applicable skills.
- Research appropriate technical references.
- Identify weaknesses.
- Implement authorized changes.
- Verify results.
- Produce evidence.
- Report unresolved issues.

Maintain isolated worktrees, separate asset files or
non-overlapping file ownership.

Do not allow multiple agents to overwrite the same Blender
file or simultaneously modify the same live scene.

The lead developer must coordinate dependencies, review work,
merge changes and perform integration testing.

============================================================
8. COMPLETE CHARACTER MODEL OVERHAUL
============================================================

THIS IS ONE OF THE HIGHEST PRIORITIES.

Refer to my attached screenshots.

The current character models appear extremely simplistic.

Their bodies resemble tapered primitive shapes.

Their clothing lacks construction and detail.

Their hands, feet, faces, hair and silhouettes are insufficiently
developed.

Several customers look almost identical.

I want a complete remodeling of the player and human customers.

Preserve their established identities, color schemes,
recognizable clothing and narrative roles.

The pixelated art direction must remain intact.

------------------------------------------------------------
8.1 CHARACTER ANATOMY
------------------------------------------------------------

Create actual connected character geometry with properly
constructed:

- Head
- Neck
- Shoulders
- Torso
- Waist
- Hips
- Upper arms
- Elbows
- Forearms
- Wrists
- Hands
- Legs
- Knees
- Ankles
- Feet

Maintain intentionally stylized proportions.

Avoid:

- Cylinder torsos.
- Sphere heads as final models.
- Cone-shaped coats.
- Primitive tube arms.
- Floating hands.
- Featureless faces.
- Identical body shapes.
- Unnaturally straight limbs.
- Intersecting clothing.
- Floating feet.

Use proper topology and deformation-friendly geometry.

------------------------------------------------------------
8.2 HEAD AND FACE
------------------------------------------------------------

Develop recognizable facial structures.

Include appropriate:

- Jawlines
- Cheek shapes
- Noses
- Ears
- Eyebrows
- Eyes
- Mouths
- Hairlines
- Facial hair
- Age variation
- Facial proportions

Use deliberate pixel-art facial textures where appropriate.

Allow simple animated expressions:

- Blinking
- Looking around
- Talking
- Smiling
- Frowning
- Impatience
- Confusion
- Suspicion
- Surprise

Ensure expressions remain readable at the actual gameplay
camera distance.

------------------------------------------------------------
8.3 HAIR AND CLOTHING
------------------------------------------------------------

Create individual hairstyles using intentionally modeled
stylized hair clumps and appropriate pixel textures.

Develop actual garment geometry.

Include relevant:

- Shirt collars
- Jacket collars
- Lapels
- Sleeves
- Cuffs
- Coat openings
- Buttons
- Pockets
- Seams
- Waistbands
- Belts
- Clothing folds
- Layered garments
- Trouser construction
- Shoe soles
- Laces
- Hat brims
- Bags
- Straps
- Accessories

Raincoats should look like constructed garments with shoulders,
sleeves, openings and believable folds.

Do not use a single elongated cone as a finished coat.

Differentiate customers through:

- Height.
- Weight.
- Posture.
- Age.
- Clothing.
- Hairstyles.
- Accessories.
- Walking style.
- Facial expressions.
- Body language.

------------------------------------------------------------
8.4 PLAYER CHARACTER
------------------------------------------------------------

Preserve the recognizable convenience store employee design.

Improve:

- Orange visor.
- Hair beneath the visor.
- Employee shirt.
- Apron straps.
- Apron pockets.
- Name badge.
- Trousers.
- Shoes.
- Hands.
- Clothing folds.
- Uniform stitching.
- Individual animations.

Preserve the supernatural empty-apron reflection.

Do not prematurely reveal the explanation for this reflection.

------------------------------------------------------------
8.5 CHARACTER GEOMETRY TARGETS
------------------------------------------------------------

Use adjustable initial modeling targets:

Player:
5,000–12,000 triangles.

Ordinary customers:
3,000–8,000 triangles.

Important customers:
5,000–15,000 triangles.

Supernatural creatures:
5,000–18,000 triangles where justified.

These are flexible starting budgets.

Do not increase triangle counts without a corresponding
improvement in visible quality.

Prioritize silhouette, texture readability, animation and
appearance at the actual pixelated gameplay resolution.

============================================================
9. SUPERNATURAL CREATURE MODEL OVERHAUL
============================================================

Preserve every existing supernatural identity.

The monsters appearing in the reflections are correct.

Improve their modeling, individual details, material treatment
and animation.

They should feel mysterious, imaginative and occasionally
uncomfortable.

Avoid turning every supernatural customer into a generic
horror monster.

Some should feel strange, vulnerable, funny, beautiful,
melancholic or unsettling depending on their existing identity.

------------------------------------------------------------
9.1 MOTH CUSTOMER
------------------------------------------------------------

Develop:

- Detailed wing silhouettes.
- Symmetrical wing patterns.
- Antennae.
- Segmented body.
- Small legs.
- Fur-like stylized surface treatment.
- Wing movement.
- Attraction toward light.
- Subtle independent movements.

------------------------------------------------------------
9.2 SEVEN PIGEONS
------------------------------------------------------------

Preserve exactly seven pigeons.

Create recognizable individual birds with:

- Beaks.
- Wings.
- Feet.
- Feather patterns.
- Different head movements.
- Individual blinking.
- Subtle color variation.

Animate the birds coordinating inside a shared coat.

Occasionally allow their movements to become slightly
unsynchronized.

------------------------------------------------------------
9.3 BODY OF WATER
------------------------------------------------------------

Develop:

- Fluid silhouette.
- Internal water movement.
- Small droplets.
- Subtle refraction.
- Surface waves.
- Changing transparency.
- Ripples caused by movement.
- Independent liquid behavior.

Preserve readability within the wet floor reflection.

------------------------------------------------------------
9.4 FOSSIL
------------------------------------------------------------

Develop:

- Recognizable fossilized anatomy.
- Mineral deposits.
- Cracks.
- Petrified surfaces.
- Stone texture variation.
- Ancient structural details.
- Restrained unsettling movement.

Apply equivalent artistic attention to every other existing
supernatural customer.

Each creature must be individually reviewed.

============================================================
10. COMPLETE ANIMATION OVERHAUL
============================================================

Replace stiff, minimal or sliding movements with deliberate
character animation.

Use proper skeletons, weight painting, animation blending,
inverse kinematics and attachment points where appropriate.

Preserve a retro animation character.

Experiment with stepped character animation at approximately
12–18 animation frames per second while maintaining responsive
gameplay and smooth camera movement.

Evaluate the visual result before choosing the final cadence.

------------------------------------------------------------
10.1 PLAYER ANIMATIONS
------------------------------------------------------------

Implement appropriate animations for:

- Idle breathing.
- Weight shifting.
- Looking around.
- Walking.
- Running.
- Turning.
- Starting and stopping.
- Picking up products.
- Inspecting products.
- Carrying products.
- Placing products.
- Returning products.
- Handing products to customers.
- Operating the cash register.
- Scanning products.
- Receiving payment.
- Opening refrigerators.
- Closing refrigerators.
- Mopping.
- Restocking.
- Carrying boxes.
- Looking at reflections.
- Adjusting the apron.
- Checking the time.
- Tiredness.
- Yawning.
- Clocking in.
- Clocking out.

Mop animations must use both hands where appropriate.

The mop head must remain in believable contact with the floor.

The wet floor effect must follow the mop's actual movement.

Products must align correctly with the player's hands.

------------------------------------------------------------
10.2 CUSTOMER ANIMATIONS
------------------------------------------------------------

Implement:

- Entering the store.
- Walking.
- Looking around.
- Browsing shelves.
- Examining products.
- Approaching the counter.
- Talking.
- Waiting.
- Checking the time.
- Adjusting clothing.
- Looking toward the bus.
- Tapping feet.
- Showing impatience.
- Accepting products.
- Rejecting incorrect products.
- Paying.
- Reacting emotionally.
- Leaving the store.
- Boarding the bus.

Give different customers individual movement personalities.

Avoid synchronized identical idle animations.

------------------------------------------------------------
10.3 ENVIRONMENTAL ANIMATIONS
------------------------------------------------------------

Implement relevant environmental movement:

- Automatic sliding doors.
- Refrigerator doors.
- Refrigerator interior lighting.
- Ceiling fan.
- Wall clock.
- Fluorescent light flickering.
- Coffee machine.
- Steam.
- Cash drawer.
- Receipt printer.
- Bus doors.
- Bus suspension.
- Bus headlights.
- Windshield wipers.
- Rain striking windows.
- Water droplets moving down glass.
- Passing traffic.
- Paper movement.
- Exterior wind.
- LED departure board.

These animations should make the world feel alive without
distracting from gameplay.

============================================================
11. COMPLETE SHOP ENVIRONMENT OVERHAUL
============================================================

Use my attached screenshots as the baseline.

Preserve the existing camera angle, recognizable arrangement,
checkout counter, shelves, refrigerators and storefront.

Substantially increase environmental detail.

Avoid blocking important interaction paths and sightlines.

Respect the ability to rearrange and upgrade the shop.

------------------------------------------------------------
11.1 CHECKOUT COUNTER
------------------------------------------------------------

Replace the generic empty countertop with a detailed workplace.

Create appropriate:

- Cash register with physical buttons.
- Customer-facing price display.
- Barcode scanner.
- Receipt printer.
- Opening cash drawer.
- Credit card terminal.
- Coin tray.
- Customer service bell.
- Chocolate display.
- Chewing gum.
- Small snacks.
- Plastic bags.
- Employee mug.
- Pens.
- Handwritten notes.
- Shift schedule.
- Small desk fan.
- Old security monitor.
- Under-counter storage.
- Loose receipts.
- Cable connections.
- Worn countertop edges.
- Scratches.
- Subtle stains.

Give important objects functional animations.

Maintain sufficient free surface space for transactions.

------------------------------------------------------------
11.2 SHELVES
------------------------------------------------------------

Improve the construction of every shelving unit.

Include:

- Metal supports.
- Adjustable shelf brackets.
- Shelf lips.
- Price rails.
- Individual price labels.
- Product dividers.
- Wear on corners.
- Support feet.
- Back panels where appropriate.
- Small promotional signs.

Make shelves dynamically reflect actual inventory levels.

Products should disappear when picked up and return when
restocked.

Maintain correct interactions after shelves are rearranged.

------------------------------------------------------------
11.3 PRODUCT MODELING
------------------------------------------------------------

The current product models are insufficiently detailed.

Avoid using generic colored boxes and featureless cylinders
as completed product assets.

Create a recognizable original product library covering
the existing inventory.

Develop relevant:

- Sandwiches in triangular packaging.
- Transparent sandwich wrappers.
- Crisp packets.
- Chocolate bars.
- Biscuit packages.
- Bottled water.
- Soda cans.
- Juice cartons.
- Milk cartons.
- Coffee cups.
- Instant noodles.
- Salt containers.
- Sugar packets.
- Tissues.
- Batteries.
- Additional existing products.
- Supernatural items already present in the game.

Create original fictional brands.

Each product should have:

- Recognizable packaging geometry.
- Distinct silhouettes.
- Pixel-art labels.
- Appropriate materials.
- Consistent scale.
- Individual color schemes.
- Product icons.
- Shelf price tags.

Ensure products remain visually distinguishable at gameplay
resolution.

Reuse optimized assets and texture atlases.

------------------------------------------------------------
11.4 REFRIGERATORS
------------------------------------------------------------

Improve:

- Glass doors.
- Door handles.
- Rubber door seals.
- Interior shelving.
- Product arrangement.
- Exterior housing.
- Condensation.
- Vents.
- Compressor grille.
- Manufacturer labels.
- Temperature indicator.
- Interior lights.
- Opening and closing animations.
- Subtle cold mist where appropriate.

------------------------------------------------------------
11.5 WALLS AND ARCHITECTURE
------------------------------------------------------------

Improve:

- Wall tile geometry and textures.
- Tile grout.
- Corners.
- Baseboards.
- Door frames.
- Window seals.
- Ceiling construction where visible.
- Structural supports.
- Electrical outlets.
- Electrical conduits.
- Ventilation.
- Air-conditioning units.
- Security cameras.
- Fire extinguishers.
- Emergency signs.
- Wall clocks.
- Advertising posters.
- Employee notices.
- Bus route maps.
- Missing-person posters.
- Old calendars.
- Cleaning schedules.
- Handwritten notices.
- Slight discoloration.
- Worn paint.
- Water damage.
- Torn poster edges.

Use intentional storytelling through environmental details.

Avoid excessive clutter that compromises the composition.

============================================================
12. EXTERIOR BUS TERMINUS OVERHAUL
============================================================

The exterior is visible through the storefront and must
receive significant artistic attention.

Develop:

- Detailed bus shelter.
- Waiting benches.
- Departure boards.
- Ticket machines.
- Route information.
- Trash bins.
- Public signage.
- Road markings.
- Curbs.
- Drainage.
- Wet asphalt.
- Puddles.
- Lamps.
- Security barriers.
- Abandoned luggage.
- Utility infrastructure.
- Distant buildings.
- Passing vehicles.
- Waiting passengers.
- Flickering advertisements.
- Rain effects.
- Atmospheric distance.

Improve the existing orange bus.

Include:

- Detailed body construction.
- Front windshield.
- Window frames.
- Passenger entrance.
- Folding or sliding doors.
- Interior seats.
- Driver area.
- Handrails.
- Wheels.
- Tires.
- Headlights.
- Indicators.
- Destination display.
- Mirrors.
- Wipers.
- Interior lights.
- Subtle suspension movement.

Make arrivals and departures physically convincing.

Use appropriate acceleration, braking, door operation,
passenger movement and audio.

Preserve the existing departure timing and gameplay deadlines.

============================================================
13. ATMOSPHERE AND LIGHTING OVERHAUL
============================================================

I particularly like gloomy, low-ambient environments.

The store should feel like a small illuminated space surrounded
by a much larger, darker and quieter world.

Create an atmosphere that is initially comforting but gradually
becomes unsettling.

Use:

- Dark teal shadows.
- Fluorescent mint lighting.
- Subtle green color casts.
- Warm orange exterior lights.
- Dim blue nighttime surroundings.
- Localized illuminated areas.
- Darker corners.
- Soft ambient shadows.
- Controlled reflections.
- Rain and moisture.
- Subtle atmospheric haze.
- Occasional lighting instability.

Preserve readability of products, customer silhouettes,
interaction prompts and supernatural reflections.

------------------------------------------------------------
13.1 LIGHTING TECHNIQUES
------------------------------------------------------------

Evaluate and implement compatible:

- Baked indirect lighting.
- Dynamic localized lights.
- Reflection probes.
- Contact shadows.
- Ambient occlusion.
- Controlled bloom.
- Atmospheric fog.
- Light cookies.
- Animated emissive materials.
- Pixel-compatible dithering.
- Color grading.
- Controlled exposure.
- Wet surface highlights.

Avoid excessive reliance on post-processing.

Do not brighten every surface.

Do not artificially crush shadow information.

Do not wash out the floor through excessive glossy reflections.

Maintain an intentional contrast between the ordinary shop
and the supernatural world beneath it.

------------------------------------------------------------
13.2 PIXELATED RENDERING
------------------------------------------------------------

Preserve genuine pixelated 3D presentation.

Develop a controlled internal rendering resolution.

Evaluate:

- Low-resolution viewport rendering.
- Integer scaling.
- Nearest-neighbor upscaling.
- Pixel-perfect texture sampling.
- Controlled texture filtering.
- Stable pixel-grid alignment.
- Limited color banding.
- Subtle ordered dithering.
- Retro animation cadence.
- Consistent pixel density.
- Sharp pixel-art interfaces.

Avoid:

- Blurry upscaling.
- Excessive texture shimmer.
- Unstable pixel crawling.
- Heavy screen noise.
- Unnecessary anti-aliasing that destroys pixel clarity.
- Artificial distortion that compromises gameplay.

Keep the UI readable independently of the internal 3D
rendering resolution.

============================================================
14. SUPERNATURAL REFLECTION SYSTEM
============================================================

THIS IS THE CENTRAL GAMEPLAY MECHANIC.

Inspect the current reflection implementation carefully.

Preserve all existing customer-to-creature mappings.

Improve its visual quality without changing the rules.

Evaluate a dedicated reflected camera with separate visibility
layers and a custom wet floor shader.

The normal camera should display the ordinary customer.

The reflection rendering system should display the corresponding
supernatural character.

The reflection must respect:

- Customer position.
- Customer rotation.
- Ground contact.
- Camera perspective.
- Animation.
- Occlusion.
- Floor boundaries.
- Wetness.
- Surface distortion.

The supernatural creature should remain readable.

Avoid reflections appearing excessively detached, distorted,
blurry or hidden by unnecessary glare.

------------------------------------------------------------
14.1 WET FLOOR SIMULATION
------------------------------------------------------------

Improve:

- Physical mop streaks.
- Local wetness masks.
- Uneven water distribution.
- Water spreading.
- Gradual drying.
- Individual wet footprints.
- Small droplets.
- Localized ripples.
- Surface distortion.
- Reflection strength.
- Reflection clarity.
- Tile variation.
- Wetness-dependent roughness.
- Fluorescent light reflections.

Ensure gameplay-critical supernatural information remains
visible when the player correctly mops the area.

Do not allow visual effects to accidentally reveal supernatural
identities before the appropriate gameplay conditions.

------------------------------------------------------------
14.2 INDEPENDENT REFLECTION ANIMATION
------------------------------------------------------------

Develop subtle independent supernatural behavior.

Examples:

- Moth wings moving while the human stands still.
- Pigeons repositioning beneath the coat.
- Water moving independently of its human silhouette.
- Fossil fragments shifting slightly.
- A reflection looking in another direction.
- A reflection blinking independently.

Introduce additional supernatural anomalies only where compatible
with the existing narrative and progression.

Possible rare events:

- A reflection remaining briefly after a customer leaves.
- A reflected bus appearing moments before the real one.
- A reflection looking toward the player.
- An unusual product appearing only in the reflection.
- The empty apron moving independently.

Keep these events rare and deliberately timed.

Do not undermine established story reveals.

Do not turn the game into a repetitive jumpscare experience.

============================================================
15. COMPLETE UI AND UX REDESIGN
============================================================

The current interface shown in my screenshots is functional
but lacks professional visual cohesion.

The current money box, interaction labels, tutorial instructions,
speech bubbles and control prompts feel disconnected.

Redesign the entire interface around:

- Bus departure boards.
- Convenience store signage.
- Printed receipts.
- Old cash registers.
- Employee documents.
- Pixel-art typography.
- Retro retail equipment.

Create a consistent native Godot UI design system.

Use reusable themes, components, spacing rules, typography
hierarchy, color definitions and animation transitions.

------------------------------------------------------------
15.1 COLOR PALETTE
------------------------------------------------------------

Initial proposed palette:

Deep petrol: #102A2A
Storefront teal: #236B5D
Fluorescent mint: #B6E4C5
Receipt cream: #F3EBD5
Terminal orange: #E86A32
LED amber: #FFB84A
Warning red: #C94B42
Midnight blue: #172333

Refine through actual visual inspection.

------------------------------------------------------------
15.2 TYPOGRAPHY
------------------------------------------------------------

Evaluate:

- Pixelify Sans.
- Silkscreen.
- VT323.
- Original bitmap fonts.

Select a consistent combination with excellent readability.

Use appropriately licensed locally packaged font files.

Create custom pixel-art typography for special signage and
the main logo.

Avoid excessive font variety.

------------------------------------------------------------
15.3 DEPARTURE BOARD
------------------------------------------------------------

Preserve the existing departure board concept.

Redesign it as a polished animated LED terminal.

Include:

- Individual LED cells.
- Animated letter changes.
- Route numbers.
- Departure times.
- Destination names.
- Upcoming buses where appropriate.
- Warning states.
- Animated countdown.
- Final departure alerts.
- Subtle electrical flickering.
- Audio announcement integration.

Ensure urgent information remains immediately readable.

------------------------------------------------------------
15.4 MONEY DISPLAY
------------------------------------------------------------

Replace the plain orange money rectangle with a compact,
stylized cash register-inspired display.

Include:

- Dark LCD housing.
- Pixelated numerical display.
- Animated transaction changes.
- Brief income and expenditure feedback.
- Appropriate sound feedback.

Preserve accurate existing currency and economy values.

------------------------------------------------------------
15.5 CUSTOMER DIALOGUE
------------------------------------------------------------

Redesign the speech bubble system.

Use:

- Custom pixel-art speech bubbles.
- Consistent typography.
- Optional customer portraits.
- Animated text appearance.
- Customer-specific dialogue sounds.
- Impatience feedback.
- Expression changes.
- Automatic positioning to avoid overlap.
- Clear indication of the speaking customer.

Do not obstruct supernatural reflections.

Do not reveal hidden customer identities through interface
elements before discovery.

Preserve all existing dialogue content.

------------------------------------------------------------
15.6 INTERACTION PROMPTS
------------------------------------------------------------

Replace oversized instructional strips with compact contextual
interaction prompts.

Examples:

[E] Pick up
[E] Return sandwich
[E] Hand over
[E] Open fridge
[Space] Mop

Use a deliberately designed pixel-art keycap system.

Provide subtle highlighting for interactable objects.

Update control prompts dynamically according to input device
and user key bindings.

Avoid unnecessary information permanently occupying the screen.

------------------------------------------------------------
15.7 INVENTORY
------------------------------------------------------------

Create detailed pixel-art product illustrations.

When holding an item, display a compact animated item card.

Include relevant:

- Product illustration.
- Product name.
- Quantity.
- Contextual action.
- Product condition where applicable.

Animate the card appearing when picked up and disappearing
when handed over.

------------------------------------------------------------
15.8 TUTORIALS AND HINTS
------------------------------------------------------------

Replace generic permanent tutorial banners with:

- Temporary employee handbook notes.
- Animated sticky notes.
- Contextual instructions.
- Optional training assistance.
- A readable employee manual.

Allow experienced players to reduce tutorial assistance.

------------------------------------------------------------
15.9 END-OF-SHIFT SCREEN
------------------------------------------------------------

Create a fully animated receipt-based shift summary.

The cash register should print a receipt containing appropriate:

- Shift number.
- Customers served.
- Correct orders.
- Incorrect orders.
- Missed buses.
- Sales.
- Expenses.
- Profit.
- Remaining stock.
- New upgrades.
- Discovered supernatural identities.
- Existing progression information.

Use actual receipt paper animation and printer sound.

Allow the player to tear off or collect the receipt to continue.

Do not invent statistics unavailable from the game.

------------------------------------------------------------
15.10 OTHER INTERFACES
------------------------------------------------------------

Redesign:

- Pause menu.
- Settings.
- Shop upgrades.
- Shop rearrangement.
- Restocking.
- Customer tracking.
- Customer journal.
- Save selection.
- Shift records.
- Loading transitions.
- Confirmation dialogs.
- Credits.
- Ending screens.

Use physical, in-world presentation where practical.

Avoid generic web dashboard aesthetics.

Avoid excessive rounded cards, gradients, oversized buttons,
emoji icons and unnecessarily complicated layouts.

============================================================
16. CINEMATIC TITLE SCREEN — THE LAST BUS
============================================================

THE GAME CURRENTLY DOES NOT HAVE A TITLE SCREEN.

Create a fully functional, professionally designed cinematic
main menu.

This should be one of the most memorable parts of the game.

Use the actual detailed 3D convenience store environment.

The camera should initially be positioned outside the store,
looking through its rain-covered storefront windows.

The scene should include:

- Nighttime darkness.
- Falling rain.
- Wet pavement.
- Reflected store lighting.
- Illuminated convenience store windows.
- A parked orange bus.
- Idling bus engine.
- Moving windshield wipers.
- Bus departure signs.
- Fluorescent ceiling lights.
- Occasional electrical flickering.
- A lone customer inside the shop.
- Subtle environmental movement.
- Moody atmospheric audio.

Keep the composition restrained and cinematic.

------------------------------------------------------------
16.1 ORIGINAL TITLE LOGO
------------------------------------------------------------

Design a custom original NIGHT SHIFT logo.

The logo should resemble an illuminated convenience store sign.

Include:

- Original pixel-art lettering.
- Warm cream illumination.
- Dark teal structural elements.
- Muted orange accents.
- Slightly aged sign housing.
- Individual letter illumination.
- Occasional subtle flickering.
- A wet pavement reflection.

Do not simply type NIGHT SHIFT using a downloaded font.

Develop a recognizable original logo suitable for:

- Main menu.
- Storefront signage.
- Application icon.
- Promotional graphics.
- Future store page artwork.

------------------------------------------------------------
16.2 MENU OPTIONS
------------------------------------------------------------

Create:

- Continue Shift
- New Game
- Load Game
- Shift Records
- Settings
- Credits
- Quit

Only display options that are functional.

Disable Continue appropriately when no valid save exists.

Require confirmation before overwriting existing progress.

Integrate the menu into the bus terminus aesthetic.

Evaluate an animated mechanical or LED departure board
presentation where menu letters change as the player navigates.

Implement:

- Mouse hover.
- Keyboard navigation.
- Controller navigation.
- Selection animation.
- Subtle audio feedback.
- Clear selected states.
- Smooth transitions.

------------------------------------------------------------
16.3 IDLE SUPERNATURAL DETAILS
------------------------------------------------------------

If the player remains on the title screen for an extended
period, introduce rare subtle anomalies.

The most important proposed event:

A customer stands completely still inside the convenience
store.

Their reflection in the wet pavement slowly turns toward
the camera.

The actual customer does not move.

Do not add a loud jumpscare.

Do not explain the event.

Allow it to occur infrequently enough that it feels like
a discovery.

Other subtle events may include:

- A destination briefly disappearing.
- An unexplained light turning on.
- A reflected passenger without a visible counterpart.
- A shadow moving behind the glass.

Avoid spoiling the central narrative.

------------------------------------------------------------
16.4 GAMEPLAY TRANSITION
------------------------------------------------------------

When Continue Shift or New Game is selected, implement a
cinematic transition where appropriate.

The camera moves toward the storefront, enters the convenience
store and transitions into the existing isometric gameplay
perspective.

Ensure transitions can be skipped.

Preserve fast loading and responsiveness.

============================================================
17. MORE INTERACTIVE GAMEPLAY PRESENTATION
============================================================

Improve the physical satisfaction of existing mechanics.

Use:

- Animated product pickup.
- Products visibly held by the player.
- Handing items to customers.
- Register scanning.
- Customer payment.
- Receipt printing.
- Opening refrigerator doors.
- Taking products from shelves.
- Returning products.
- Physically moving shop fixtures.
- Opening stock boxes.
- Restocking visible shelves.
- Physically mopping the floor.
- Turning toward reflections.

Consider integrating existing interfaces into physical objects:

Restocking:
Supplier catalog or stock delivery interface.

Customer tracking:
Employee notebook.

Shift summary:
Printed receipt.

Upgrades:
Physical equipment catalog.

Saving:
Existing save system presented through a clocking-out action.

Time:
Wall clock and departure board.

Keep existing gameplay efficient.

Do not turn frequently repeated actions into unnecessarily
long mandatory animations.

Allow animation cancellation or acceleration where appropriate.

Maintain existing shift timing and customer difficulty.

============================================================
18. AUDIO AND ATMOSPHERIC SOUND DESIGN
============================================================

Preserve existing successful audio work.

Improve weak, repetitive, missing or generic sound effects.

Develop layered 3D positional audio.

------------------------------------------------------------
18.1 SHOP AMBIENCE
------------------------------------------------------------

Include:

- Refrigerator compressor.
- Electrical humming.
- Fluorescent buzzing.
- Ceiling fan.
- Distant road traffic.
- Rain on glass.
- Rain on roofing.
- Coffee machine.
- Wall clock.
- Occasional building movement.
- Exterior wind.
- Distant bus announcements.
- Automatic door mechanisms.

Avoid playing every sound continuously.

Use variation, spatial positioning and controlled silence.

------------------------------------------------------------
18.2 INTERACTION SOUNDS
------------------------------------------------------------

Include:

- Product packaging.
- Plastic bottle movement.
- Soda cans.
- Sandwich wrappers.
- Cash register buttons.
- Barcode scanner.
- Coin movement.
- Cash drawer.
- Receipt printer.
- Refrigerator doors.
- Cardboard boxes.
- Mop movement.
- Water splashing.
- Wet footsteps.
- Dry footsteps.
- Shelf restocking.

Use multiple variations where appropriate.

------------------------------------------------------------
18.3 SUPERNATURAL AUDIO
------------------------------------------------------------

Develop customer-specific sound identities:

- Very faint moth wing movement.
- Muffled pigeon cooing.
- Internal water movement.
- Mineral cracking.
- Unexplained fabric movement.
- Reflections producing subtly different sounds.

Avoid constant horror stingers.

Create tension through changes in familiar environmental audio.

Use silence intentionally.

Preserve important gameplay cues.

------------------------------------------------------------
18.4 MUSIC
------------------------------------------------------------

Use original or appropriately licensed music only.

Develop restrained atmospheric musical direction where
appropriate.

Consider sparse ambient textures, distant melancholic tones
and quiet nighttime atmosphere.

Avoid overwhelming the shop environment.

Provide separate settings for:

- Master volume.
- Music.
- Environmental ambience.
- Sound effects.
- Dialogue or vocalizations.
- Interface sounds.

============================================================
19. EXPLICIT MULTI-AGENT DEVELOPMENT WAVES
============================================================

WAVE 0 — PRESERVATION AND INFRASTRUCTURE

- Inspect existing implementation.
- Preserve all current work.
- Create a recoverable baseline.
- Inventory every existing gameplay feature.
- Capture screenshots of the current game.
- Verify development tools.
- Configure MCP servers and skills.
- Establish native project architecture.

WAVE 1 — NATIVE MIGRATION

- Create the Godot project.
- Establish the Windows export pipeline.
- Migrate existing data.
- Reproduce the isometric camera.
- Migrate the shop.
- Migrate player controls.
- Migrate customers and gameplay.
- Reproduce supernatural reflections.
- Produce an early native executable.

WAVE 2 — GAMEPLAY PARITY

- Verify every existing night.
- Verify all customer identities.
- Verify customer interactions.
- Verify mopping and reflections.
- Verify inventory.
- Verify restocking.
- Verify upgrades.
- Verify bus schedules.
- Verify progression.
- Verify existing narrative.
- Verify saves.

WAVE 3 — VISUAL BENCHMARK

Create a complete representative benchmark containing:

- One fully remodeled player character.
- One fully remodeled customer.
- One fully remodeled supernatural reflection.
- One detailed checkout counter.
- One detailed shelf.
- One detailed refrigerator.
- Several detailed original products.
- Improved lighting.
- Improved wet floor.
- Improved movement animations.
- Improved interaction prompts.

Capture Blender renders and actual Godot screenshots.

Conduct independent visual review.

Refine the benchmark before applying its techniques across
the entire project.

WAVE 4 — CHARACTERS AND CREATURES

- Remodel every existing customer.
- Remodel every supernatural identity.
- Develop character-specific clothing.
- Complete rigs.
- Implement expressions.
- Implement individual movement personalities.

WAVE 5 — ENVIRONMENT

- Overhaul the shop.
- Overhaul all products.
- Overhaul shelves and counter.
- Improve storefront.
- Improve exterior.
- Remodel the bus.
- Add environmental storytelling.

WAVE 6 — ANIMATION AND INTERACTION

- Player animations.
- Customer animations.
- Creature animations.
- Item handling.
- Cash register interaction.
- Refrigerator interaction.
- Restocking.
- Mopping.
- Environmental animations.

WAVE 7 — LIGHTING AND REFLECTIONS

- Gloomy nighttime atmosphere.
- Fluorescent lighting.
- Dynamic shadows.
- Wet floor improvement.
- Supernatural reflection quality.
- Rain.
- Exterior lighting.
- Pixelated rendering refinement.

WAVE 8 — UI AND TITLE SCREEN

- Original logo.
- Cinematic title screen.
- Functional menu.
- Complete interface redesign.
- Animated departure board.
- Cash register money display.
- Dialogue system.
- Inventory cards.
- Receipt summary.
- Animated transitions.

WAVE 9 — AUDIO

- Environmental sound.
- Spatial positioning.
- Foley.
- Customer vocalizations.
- Supernatural sound.
- Bus audio.
- UI audio.
- Audio mixing.

WAVE 10 — INTEGRATION AND OPTIMIZATION

- Performance profiling.
- Geometry optimization.
- Texture optimization.
- Shader optimization.
- Reflection optimization.
- Memory management.
- Loading optimization.
- Resolution testing.

WAVE 11 — INDEPENDENT QA

- Full gameplay testing.
- Narrative verification.
- Visual regression.
- Save testing.
- Input testing.
- Audio testing.
- Native launch testing.
- Performance testing.
- Independent artistic review.

WAVE 12 — FINAL CORRECTIONS AND PACKAGING

- Resolve outstanding defects.
- Repeat all relevant tests.
- Create native Windows development build.
- Prepare comparison screenshots.
- Prepare technical documentation.
- Prepare launch instructions.
- Preserve complete editable source assets.

Independent workstreams may overlap when safe.

Do not stop after the first wave or after delegating work.

============================================================
20. MANDATORY VISUAL QUALITY CONTROL
============================================================

The current model quality is unacceptable.

I want measurable and visible improvement.

Do not declare a model finished simply because a Python
generation script executed successfully.

Every important model must be rendered and visually inspected.

For characters:

- Front.
- Back.
- Left.
- Right.
- Three-quarter.
- Close-up.
- Clay render.
- Wireframe.
- Textured render.
- Animation poses.
- Actual gameplay camera.

For supernatural creatures:

- Individual model renders.
- Animated inspection.
- Actual reflected appearance.
- Wetness variation.
- Gameplay visibility.

For environments:

- Original screenshot recreation angle.
- Wide gameplay view.
- Counter close-up.
- Product close-up.
- Refrigerator close-up.
- Exterior.
- Night lighting.
- Reflection visibility.

For UI:

- Main menu.
- Hover states.
- Controller selection.
- Dialogue.
- Inventory.
- Interaction prompts.
- Shift summary.
- Settings.
- Different resolutions.

Follow this mandatory workflow:

CREATE
RENDER
INSPECT
COMPARE AGAINST REFERENCES
IDENTIFY DEFECTS
CORRECT
RENDER AGAIN
VERIFY IN GODOT

If the current modeling technique repeatedly produces
unacceptable results, change the modeling technique.

Do not repeatedly subdivide a fundamentally incorrect mesh.

Do not accept a featureless model because it technically
qualifies as low-poly.

Do not replace missing artistic detail with post-processing.

============================================================
21. INDEPENDENT ARTISTIC REVIEW
============================================================

Assign an independent visual reviewer.

Assess:

- Character silhouette.
- Character anatomy.
- Facial readability.
- Clothing construction.
- Creature detail.
- Product recognizability.
- Environmental density.
- Texture quality.
- Pixel-art consistency.
- Animation quality.
- Lighting.
- Atmosphere.
- Reflection quality.
- UI readability.
- Artistic cohesion.
- Gameplay clarity.

Use an internal target of 8.5/10 overall.

Any critical category below 7/10 requires further investigation
and correction.

Every assessment must include specific evidence and screenshots.

Scores are internal review aids.

Do not artificially inflate scores.

Do not claim subjective artistic quality is objectively
proven through automated tests.

Compare against the two screenshots I provided at the beginning
of this development cycle.

The improvement must be immediately visible at normal gameplay
resolution.

============================================================
22. PERFORMANCE AND NATIVE ACCEPTANCE
============================================================

Target stable 60 FPS on suitable Windows hardware.

Measure performance on actual available hardware.

Optimize:

- Rendering resolution.
- Draw calls.
- Reflection rendering.
- Character animation.
- Texture memory.
- Shader complexity.
- Lighting.
- Shadows.
- Particle systems.
- Loading.
- Scene transitions.
- Memory consumption.

Provide appropriate graphics configuration.

Test:

- 1280 × 720
- 1920 × 1080
- 2560 × 1440
- 3840 × 2160 where available
- Windowed mode.
- Fullscreen.
- Borderless mode.

Verify that pixel scaling and UI readability remain consistent.

Confirm the exported Windows executable launches without:

- A browser.
- A local web server.
- Node.js.
- An internet connection.
- A development environment.
- The Godot editor.
- Blender.

Do not claim native acceptance if Windows execution has not
actually been verified.

============================================================
23. DOCUMENTATION AND PERSISTENCE
============================================================

Maintain:

- NATIVE_MIGRATION.md
- FEATURE_PARITY.md
- ART_DIRECTION.md
- CHARACTER_ROSTER.md
- SUPERNATURAL_IDENTITIES.md
- ASSET_INVENTORY.md
- ASSET_LICENSES.md
- ANIMATION_LIBRARY.md
- UI_DESIGN_SYSTEM.md
- LIGHTING_SPECIFICATION.md
- REFLECTION_SYSTEM.md
- AUDIO_DESIGN.md
- PERFORMANCE_REPORT.md
- VISUAL_QA.md
- AGENT_TASK_BOARD.md
- DEVELOPMENT_PROGRESS.md
- KNOWN_ISSUES.md
- HANDOVER.md

Preserve:

- Editable Blender source files.
- Original textures.
- Pixel artwork.
- Character rigs.
- Animation clips.
- Godot source.
- Original narrative content.
- Previous functional builds.
- Baseline screenshots.
- Before-and-after comparisons.

Create recoverable Git checkpoints.

Do not overwrite unrelated user changes.

If usage limits interrupt development, save the current state,
completed work, unfinished objectives, active specialist tasks
and precise continuation instructions.

============================================================
24. FINAL DEVELOPMENT DIRECTIVE
============================================================

Treat Night Shift as a serious commercial indie game approaching
release.

The gameplay concept is established.

The narrative is established.

The supernatural reflection mechanic is established.

The game does not need to be reinvented.

It needs professional production quality.

I want players to remember the atmosphere of working alone
inside a small convenience store while the rain falls outside,
the fluorescent lights hum and the last bus waits at the
terminus.

I want ordinary customers to have personality.

I want their supernatural reflections to feel like discoveries.

I want every product to be recognizable.

I want every interaction to feel satisfying.

I want the store to feel inhabited.

I want the interface to belong to the game world.

I want the title screen to immediately establish the game's
identity.

I want the graphics to remain intentionally pixelated while
being significantly more detailed.

I want subtle, psychological supernatural horror rather than
constant jumpscares.

I want the existing story and mystery preserved.

I want a genuine standalone Windows PC game.

Do not deliver another browser game.

Do not deliver a website wrapped inside a desktop application.

Do not settle for primitive character models.

Do not settle for static, lifeless environments.

Do not settle for generic interfaces.

Do not stop after creating a development roadmap.

Do not stop after configuring tools.

Do not stop after generating the first models.

Do not stop after exporting an executable.

Do not stop after delegating to subagents.

Implement, inspect, review, correct and verify.

Continue through the development waves until the requested
overhaul is complete or a genuine external blocker prevents
further progress.

Begin Wave 0 immediately.
```
