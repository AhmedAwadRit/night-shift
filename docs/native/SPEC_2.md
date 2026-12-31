<!-- The owner's second brief, 1 January 2027, word for word. Where it and SPEC.md differ, this one counts. -->

Act as the lead developer, game designer and creative director
of Night Shift.

I have personally tested the current demo and identified several
gameplay issues, missing interactions and opportunities to make
the game considerably more entertaining, immersive and replayable.

IMPORTANT EXISTING DEVELOPMENT CONTEXT:

You were already working on improving the game's models,
animations, atmosphere, presentation and overall visual quality.

I paused that development to provide additional feedback.

RESUME YOUR EXISTING DEVELOPMENT WORK.

Do not abandon, overwrite or forget the previous development
objectives.

Continue improving the existing models, animations, lighting,
environment, graphics and mechanics while incorporating all
the following requests into the same development cycle.

Treat this prompt as an extension and refinement of the previous
development instructions.

============================================================
0. DEVELOPMENT EFFICIENCY — EXTREMELY IMPORTANT
============================================================

Previous development sessions have taken approximately two
days because of excessive checks, repeated inspections,
unnecessary research, documentation and agent coordination.

I want this update completed considerably more efficiently.

Use the following development strategy:

- Maximum TWO parallel subagents in addition to the lead.
- Use fewer agents whenever sufficient.
- Resume existing work instead of restarting it.
- Reuse installed MCP servers and Claude Code skills.
- Do not reinstall working dependencies.
- Do not repeat completed research.
- Do not repeat the original environment audit.
- Do not perform unnecessary repository-wide inspections.
- Read only files relevant to the current implementation.
- Reuse established systems and architectures.
- Do not unnecessarily rebuild working components.
- Avoid creating extensive development documentation.
- Avoid unnecessarily large agent prompts and reports.
- Do not repeatedly render unchanged assets.
- Do not perform exhaustive visual scoring ceremonies.
- Do not repeatedly execute the entire regression suite.
- Prioritize actual implementation over planning.
- Minimize unnecessary context consumption.
- Keep progress reports concise.

Use efficient scripts to perform repetitive operations.

For example, when modifying many similar models, products,
animations or customer entries, write reusable scripts that
apply the necessary changes and return concise results.

Do not manually process thousands of lines of repetitive data
through the language model when code can perform the work.

Use targeted verification after each meaningful change.

Perform essential integration testing before delivery.

Do not spend more time administrating the project than
developing the game.

Produce a playable intermediate build as early as practical.

Do not sacrifice gameplay quality or intentionally leave
features incomplete to save time.

============================================================
1. PRESERVE THE EXISTING GAME
============================================================

I have only been able to play approximately the first five
minutes of Night Shift.

I have not experienced every existing night, customer,
mechanic, supernatural encounter, upgrade or ending.

My suggestions are not an exhaustive description of the game.

Do not assume a system is missing because I have not
mentioned it.

Inspect the relevant existing implementation before adding
duplicate functionality.

Preserve:

- Existing nights.
- Existing supernatural customers.
- Existing customer identities.
- Existing dialogue.
- Existing storyline.
- Existing secrets.
- Existing endings.
- Existing progression.
- Existing upgrades.
- Existing economic systems.
- Existing reflection mechanics.
- Existing successful animations.
- Existing visual improvements.
- Existing save compatibility.

Continue using the established native desktop game architecture.

Do not convert Night Shift back into a browser game.

Preserve the existing isometric perspective and pixelated
32-bit-inspired 3D aesthetic.

Preserve the gloomy nighttime atmosphere.

============================================================
2. STOCKROOM DOOR JITTER
============================================================

The stockroom door is jittering severely during gameplay.

Investigate the actual cause.

Check for:

- Conflicting animation tracks.
- Multiple scripts writing to the same transform.
- Physics and animation conflicts.
- Incorrect hinge placement.
- Collision overlap.
- Repeated open and close triggers.
- Player detection boundary oscillation.
- Navigation collisions.
- Incorrect interpolation.
- Duplicate door geometry.

Correct the root cause.

Implement stable opening and closing behavior.

Use a clear door state system:

- Closed.
- Opening.
- Open.
- Closing.
- Blocked, where necessary.

Prevent repeated interaction spam.

Prevent automatic doors from repeatedly changing direction
when the player stands near the activation boundary.

Ensure the door remains stable when idle.

Verify repeated entry and exit through the stockroom.

============================================================
3. PLAYER-CONTROLLED SHIFT START
============================================================

The current game immediately places pressure on the player.

There is insufficient time to clean, restock, explore or
prepare the store before customers begin arriving.

Introduce a dedicated PRE-SHIFT PREPARATION PHASE.

Every normal shift should begin with the player arriving
at the shop before opening.

During preparation, allow the player to:

- Walk around freely.
- Explore the store.
- Inspect available products.
- Learn product locations.
- Clean the floor.
- Restock shelves.
- Open stock boxes.
- Review available inventory.
- Order supplies.
- Customize the shop.
- Rearrange furniture where permitted.
- Read discoveries and customer notes.
- Prepare equipment.
- Customize their character.

During normal preparation:

- Do not start the main shift countdown.
- Do not start customer deadlines.
- Do not penalize the player for taking time.
- Do not accumulate unnecessary dirt.
- Do not start mandatory customer arrivals.
- Do not pressure the player into immediately opening.

Create an interactive method of starting the shift.

Preferred concept:

An employee punch clock near the counter.

The player approaches it and interacts.

Display:

"Clock in and begin Night 1?"

Offer Begin Shift and Continue Preparing.

Play a satisfying punch-card animation and mechanical sound.

Other appropriate methods include:

- Flipping the CLOSED sign to OPEN.
- Activating the cash register.
- Turning on the shop's main sign.

Choose the most appropriate solution for the existing shop.

Ensure intentional narrative exceptions remain functional.

============================================================
4. CUSTOMER ARRIVAL SYSTEM
============================================================

Customers should not only appear when buses arrive.

The shop is located at a bus terminus, but the entire
neighborhood should feel alive.

Develop a varied customer arrival system.

Customers may arrive:

- From incoming buses.
- From nearby streets.
- From the sidewalk.
- From the waiting area.
- From nearby buildings.
- Independently throughout the night.
- In small groups.
- Through unusual supernatural circumstances.

Retain the existing bus system.

The bus remains important to the game's identity.

However, distinguish between:

- Passengers who need to catch an upcoming bus.
- Customers who have just arrived.
- Local customers with no immediate bus deadline.
- Recurring regular customers.
- Story-specific customers.
- Rare supernatural visitors.

Introduce natural variation in arrival frequency.

Create:

- Quiet periods.
- Moderate customer activity.
- Occasional rushes.
- Short opportunities to restock.
- Unsettling periods of unexpected silence.

Avoid spawning overwhelming numbers of customers constantly.

Preserve appropriate increasing difficulty across later nights.

Avoid spawning customers directly in front of the player
where it would break immersion unless deliberately supernatural.

============================================================
5. CUSTOMER INTERACTION SYSTEM
============================================================

Currently customers immediately announce their orders.

I want the player to initiate conversations.

Customers should enter the shop, browse, look around,
approach the counter or wait.

They should not automatically reveal their request the
moment they appear.

Instead, show a subtle indication when they are ready
to interact.

For example:

- Looking toward the employee.
- Raising a hand.
- Approaching the counter.
- A small speech bubble indicator.
- Ringing the counter bell after waiting.

When the player approaches and presses the interaction key:

- The customer acknowledges the player.
- A conversation begins.
- The customer communicates their request.
- Relevant dialogue options may appear.
- The player can investigate their intentions.
- The existing order system activates.

Allow the player to revisit the request if forgotten.

Maintain a compact active order reminder where appropriate.

Avoid multiple customers simultaneously displaying large
dialogue boxes.

Prevent duplicate order creation from repeated interactions.

Maintain narrative exceptions for scripted events and
customers who deliberately interrupt the player.

============================================================
6. MANDATORY FIRST-SHIFT TUTORIAL
============================================================

Develop a short, interactive and approachable tutorial.

Currently the player may have difficulty understanding what
products are, where they are located and how the game works.

Do not leave new players wandering around clueless.

Teach through actual gameplay.

Avoid large paragraphs and intrusive instruction screens.

Present one objective at a time.

Advance when the player performs the relevant action.

------------------------------------------------------------
6.1 TUTORIAL SEQUENCE
------------------------------------------------------------

STAGE 1 — WELCOME TO THE SHOP

Introduce:

- Player movement.
- Camera.
- Interaction.
- Counter.
- Stockroom.
- Store layout.

STAGE 2 — UNDERSTANDING PRODUCTS

Teach the player how to identify:

- Food.
- Drinks.
- Refrigerated products.
- Snacks.
- Household products.
- Special products.
- Existing inventory categories.

When hovering over a product, display:

- Product name.
- Small product illustration.
- Category.
- Price where relevant.
- Available quantity where appropriate.

Highlight one shelf at a time.

Teach the player how to pick up and return products.

STAGE 3 — STOCKROOM

Introduce:

- Storage boxes.
- Available inventory.
- Restocking.
- Empty shelf indicators.
- Ordering additional supplies.

STAGE 4 — CLEANING

Teach:

- Equipping the mop.
- Cleaning the floor.
- Recognizing wet areas.
- Understanding floor drying.

Introduce the supernatural reflection mechanic through
a carefully directed discovery.

Do not spoil the entire story or immediately explain every
supernatural identity.

STAGE 5 — STARTING THE SHIFT

Guide the player toward the punch clock or opening mechanism.

Explain that the player controls when normal shifts begin.

STAGE 6 — FIRST CUSTOMER

Introduce a beginner-friendly customer.

Guide the player through:

- Approaching the customer.
- Initiating conversation.
- Understanding the request.
- Finding the correct product.
- Picking it up.
- Returning to the counter.
- Serving the customer.
- Receiving payment.

STAGE 7 — PREPARING AN ORDER

Introduce a simple equipment-based order such as coffee.

Teach the relevant preparation minigame.

STAGE 8 — SUPERNATURAL CUSTOMER

Introduce a customer whose actual request differs from
their apparent human request.

Teach the player to observe their reflection and interpret
available clues.

Provide reasonable assistance without automatically revealing
every solution.

STAGE 9 — END OF SHIFT

Explain:

- Sales.
- Earnings.
- Stock consumption.
- Customer satisfaction.
- Upgrades.
- Customization.
- Preparing for the next night.

Preserve the first completion state.

Allow tutorial replay through settings.

Allow experienced returning players to skip previously
completed introductory sections.

Pause or suspend relevant deadlines during tutorial instruction.

============================================================
7. FLOOR CLEANING AND WETNESS BALANCING
============================================================

The current floor becomes dirty far too quickly.

Cleaning should be a satisfying supporting mechanic and
a method of supernatural discovery.

It should not become an exhausting repetitive chore.

Inspect the current dirt generation and drying systems.

Reduce excessive dirt accumulation substantially.

As an initial tuning direction, evaluate reducing the current
dirt accumulation rate by approximately 50–70%.

Adjust according to the actual implementation.

Separate:

- Dirt.
- Wetness.
- Footprints.
- Reflection visibility.

A clean floor should remain clean for a reasonable period.

Wetness should gradually dry independently.

Customers should not completely ruin a freshly cleaned area
immediately after walking across it.

Generate logical localized dirt through:

- Wet footwear.
- Muddy customers.
- Spilled drinks.
- Accidental messes.
- Specific supernatural customers.
- Weather conditions.

Avoid globally generating dirt for no apparent reason.

Allow the player to deliberately wet an already clean floor
to investigate supernatural reflections.

Preserve the reflection mechanic.

Ensure the player does not need to repeatedly mop the same
tile every few seconds.

Improve:

- Mop movement.
- Wet streaks.
- Water spreading.
- Floor drying.
- Localized footprints.
- Reflection clarity.
- Cleaning feedback.

Consider upgrades such as:

- Improved mop.
- Larger mop head.
- Improved floor coating.
- Better entrance mats.
- Longer-lasting wetness.

Keep cleaning manageable even without purchased upgrades.

============================================================
8. INTERACTIVE ORDER PREPARATION MINIGAMES
============================================================

I want certain customer orders to involve actual preparation.

The current process of simply collecting products and handing
them over can become repetitive.

Develop a reusable minigame framework.

Keep ordinary packaged products quick to sell.

Only introduce preparation minigames where they contribute
to the experience.

Use short, satisfying, visually polished interactions.

Avoid long mandatory waiting periods.

Avoid excessive repetitive inputs.

------------------------------------------------------------
8.1 COFFEE MACHINE
------------------------------------------------------------

This is the first priority minigame.

When the player interacts with the coffee machine, transition
into a detailed close-up interaction.

Preserve the pixelated visual aesthetic.

Allow the player to:

- Select a cup.
- Place the cup underneath the dispenser.
- Select the appropriate coffee.
- Activate the machine.
- Control the pouring amount.
- Add requested ingredients.
- Apply a lid where appropriate.
- Collect the finished drink.

Create:

- Physical button movement.
- Filling liquid animation.
- Steam.
- Machine vibration.
- Pouring audio.
- Cup placement sounds.
- Satisfying completion feedback.

Support relevant supernatural variations using fictional
in-game ingredients and mechanics.

Do not display the correct supernatural recipe automatically
before it has been discovered.

------------------------------------------------------------
8.2 ADDITIONAL MINIGAMES
------------------------------------------------------------

Evaluate existing products and develop appropriate preparation
interactions such as:

SANDWICHES

- Choose appropriate ingredients.
- Assemble layers.
- Apply requested extras.
- Wrap the sandwich.

INSTANT NOODLES

- Open container.
- Select seasoning.
- Add water.
- Prepare requested ingredients.

TEA

- Select the correct tea.
- Prepare the cup.
- Control brewing and ingredients.

SLUSHIES

- Choose flavors.
- Control dispensing.
- Combine flavors.
- Apply lid and straw.

HOT FOOD

- Select product.
- Prepare it using existing equipment.
- Add appropriate condiments.
- Package it.

SUPERNATURAL ORDERS

Create unusual preparation methods connected to specific
customer identities.

Prioritize existing products and mechanics before expanding
the inventory unnecessarily.

------------------------------------------------------------
8.3 MINIGAME DESIGN RULES
------------------------------------------------------------

Target approximately 5–15 seconds for familiar routine
preparations.

Allow additional time during the player's first attempt.

Provide:

- Clear controls.
- Satisfying sound.
- Physical movement.
- Appropriate feedback.
- Recoverable mistakes.
- Accessible controls.
- A way to cancel.
- Correct inventory consumption.

Ensure preparation does not unfairly cause customers to miss
their buses.

Balance deadlines around actual preparation times.

Consider equipment upgrades that make familiar preparations
faster and more efficient.

Avoid turning the game into a stressful collection of
quick-time events.

============================================================
9. COMPLETE INVENTORY AND STOCK MANAGEMENT
============================================================

Inspect existing inventory systems before implementing changes.

Develop or expand finite product inventory.

Each product should maintain relevant:

- Product identifier.
- Category.
- Shelf quantity.
- Shelf capacity.
- Stockroom quantity.
- Purchase cost.
- Selling price.
- Supplier availability.
- Ordered quantity.
- Delivery status.

When a product is sold:

- Reduce the corresponding inventory.
- Update its physical shelf appearance.
- Remove the relevant visible product.
- Update the available quantity.

When a shelf becomes empty:

- Show an empty product location.
- Retain its price label.
- Allow the player to restock it.

Products should not magically regenerate.

------------------------------------------------------------
9.1 PHYSICAL RESTOCKING
------------------------------------------------------------

Allow the player to:

- Enter the stockroom.
- Identify stored products.
- Pick up a box.
- Carry it into the shop.
- Approach a compatible shelf.
- Transfer products.
- Observe products appearing on the shelf.
- Return unused inventory where appropriate.

Use short, satisfying restocking animations.

Allow batch restocking to prevent unnecessary repetition.

Prevent:

- Negative quantities.
- Inventory duplication.
- Selling nonexistent products.
- Products disappearing during cancellation.
- Losing inventory when a shelf is moved.
- Stock resetting incorrectly between shifts.

------------------------------------------------------------
9.2 ONLINE SUPPLIER
------------------------------------------------------------

Create an in-game supplier ordering system.

Integrate it into a physical computer or appropriate shop
terminal.

The player should be able to:

- Browse product categories.
- View wholesale prices.
- View current shelf quantities.
- View existing stockroom inventory.
- Select quantities.
- Add products to a cart.
- Review total costs.
- Confirm purchases.
- Receive deliveries.

Use the existing game economy.

Provide a clear distinction between:

- Available money.
- Product costs.
- Delivery costs where applicable.
- Remaining balance.

Deliver stock to the stockroom through an appropriately
presented delivery system.

Avoid real-world waiting requirements.

Allow sensible delivery timing between shifts and emergency
restocking where necessary.

Ensure the player cannot permanently softlock the career by
running out of ordinary stock.

Protect story-critical orders and required progression.

============================================================
10. END-OF-SHIFT SHOP AND BUSINESS PROGRESSION
============================================================

After completing a shift, provide a polished business
management and purchasing experience.

Preserve existing upgrade systems.

Expand them into an organized in-game shop.

Present the end-of-shift summary through an animated printed
receipt where compatible with existing development.

Display:

- Total sales.
- Wholesale costs.
- Expenses.
- Net profit.
- Correct orders.
- Incorrect orders.
- Customers served.
- Missed opportunities.
- New discoveries.
- New unlocks.
- Remaining money.

Then allow the player to:

- Purchase stock.
- Purchase equipment.
- Purchase decorations.
- Upgrade the shop.
- Rearrange the store.
- Customize their character.
- Review regular customers.
- Prepare for the next shift.

Do not automatically launch the next night immediately.

Give the player time to decide how to spend their earnings.

============================================================
11. STORE CUSTOMIZATION AND LAYOUT
============================================================

Develop or expand a functional store customization system.

The player should feel ownership of the convenience store.

Allow appropriate purchasing and customization of:

- Shelving units.
- Refrigerators.
- Counter equipment.
- Coffee machines.
- Snack displays.
- Flooring.
- Wall colors.
- Posters.
- Plants.
- Decorations.
- Rugs.
- Entrance mats.
- Clocks.
- Lighting fixtures.
- Signs.
- Furniture.
- Decorative objects.
- Existing shop equipment.

Create a dedicated arrangement mode.

Allow the player to:

- Select eligible objects.
- Pick them up.
- Preview placement.
- Rotate objects.
- Move shelves.
- Change the arrangement.
- Confirm placement.
- Cancel changes.
- Undo the latest placement.
- Store unused furniture.

Implement:

- Grid snapping where suitable.
- Valid placement indicators.
- Collision checks.
- Navigation validation.
- Customer path protection.
- Entrance clearance.
- Stockroom access protection.
- Counter accessibility.
- Save persistence.

Prevent placing furniture in a way that blocks essential
gameplay or traps the player.

Preserve supernatural reflection visibility and usable
mopping areas.

Maintain the gloomy convenience store aesthetic.

Allow meaningful personalization without turning the shop
into a generic bright mobile-game environment.

============================================================
12. MAIN CHARACTER CUSTOMIZATION
============================================================

Add a functional employee customization system.

Allow the player to personalize their character.

Evaluate appropriate options:

- Hairstyle.
- Hair color.
- Skin tone.
- Facial variation.
- Visor.
- Hat.
- Uniform color.
- Shirt.
- Apron design.
- Apron color.
- Trousers.
- Shoes.
- Glasses.
- Name badge.
- Small accessories.

Provide a detailed character preview.

Allow rotation of the character.

Display customization changes immediately.

Include basic starting options and additional unlockable
cosmetics.

Integrate cosmetic purchases with the shop's economy where
appropriate.

Ensure character customization:

- Persists across shifts.
- Persists across saves.
- Works with existing animations.
- Does not break item holding.
- Does not cause floating clothing.
- Does not create incorrect body intersections.

CRITICAL NARRATIVE REQUIREMENT:

The player's existing supernatural reflection is an empty
apron with nobody inside it.

Preserve this mystery.

Do not accidentally reveal the player's normal body in the
reflection through cosmetic changes.

Where appropriate, allow the empty apron to reflect the
player's selected apron appearance.

Do not undermine the existing narrative.

============================================================
13. LIVELY CUSTOMERS AND INTERACTIVE CONVERSATIONS
============================================================

This is a major creative priority.

I want the customers to feel like actual characters.

The game should have personality, humor, mystery and human
connections despite the supernatural setting.

Customers should occasionally:

- Greet the player.
- Make small talk.
- Tell jokes.
- Ask unusual questions.
- Comment on the weather.
- Comment on the store layout.
- Recognize the employee.
- Remember previous encounters.
- Comment on previous orders.
- React to an empty shelf.
- Become impatient.
- Apologize.
- Change their minds.
- Share fragments of personal stories.

Avoid giving every customer lengthy dialogue.

Preserve an appropriate balance between routine transactions,
comedy, mystery and important narrative moments.

------------------------------------------------------------
13.1 INTERACTIVE DIALOGUE SYSTEM
------------------------------------------------------------

Develop a lightweight branching dialogue system.

Support:

- Multiple player responses.
- Customer-specific personalities.
- Conditional dialogue.
- Previous choice tracking.
- Customer memory.
- Recurring visits.
- Delayed consequences.
- Different future requests.
- Friendships.
- Unresolved storylines.
- Special discoveries.

Player responses might include:

- Accepting a request.
- Refusing it.
- Asking a question.
- Making a joke.
- Offering an alternative.
- Expressing suspicion.
- Showing sympathy.
- Remaining silent.

Use dialogue options appropriate to the situation.

Choices should occasionally influence later encounters.

Do not make every decision purely cosmetic.

------------------------------------------------------------
13.2 RECURRING CUSTOMER SYSTEM
------------------------------------------------------------

Create a persistent customer relationship system.

Track relevant:

- Customer identity.
- Number of visits.
- Previous orders.
- Previous dialogue choices.
- Satisfaction.
- Trust.
- Important discoveries.
- Unresolved requests.
- Scheduled return shift.
- Whether they are willing to return.

Use the existing save system.

Some customers may return after one shift.

Others may disappear for several nights.

Some may never return following a meaningful decision.

Ensure optional relationship consequences cannot accidentally
prevent mandatory story progression.

Create meaningful recurring customer storylines.

============================================================
14. ORIGINAL SUPERNATURAL CUSTOMER ENCOUNTERS
============================================================

The following are creative directions.

Inspect existing customer identities first.

Expand existing characters rather than creating unnecessary
duplicates.

Develop additional original personalities and encounters
where appropriate.

------------------------------------------------------------
14.1 THE OLD MAN
------------------------------------------------------------

An apparently ordinary elderly man visits the store.

He politely requests coffee with gasoline.

Present this as an absurd fictional supernatural request
within the game's fantasy logic.

The player can:

- Refuse.
- Ask why.
- Offer ordinary coffee.
- Investigate his reflection.
- Respond humorously.

If refused, he becomes upset and leaves.

Two shifts later, he returns.

This time he is considerably more desperate.

He remembers that the player previously refused him.

His behavior, dialogue and supernatural identity gradually
reveal why the request matters.

Create multiple possible outcomes.

Use fictional supernatural preparation mechanics without
providing real-world hazardous preparation instructions.

------------------------------------------------------------
14.2 THE MORSE CODE CUSTOMER
------------------------------------------------------------

Create a mysterious customer who communicates exclusively
through Morse code.

They may communicate through:

- Tapping the counter.
- Ringing a bell.
- Blinking.
- Clicking.
- Flickering lights.

Use accurate Morse code for intended messages.

Initially, their communication should be confusing but
investigable.

Provide discoverable assistance such as:

- A small Morse code reference card.
- An employee notebook entry.
- A reference poster.
- Recorded sequences.
- An optional visual representation of dots and dashes.

Allow players to replay the sequence.

Start with short understandable messages.

Gradually introduce more unusual requests and conversations
across subsequent visits.

Allow the player to respond using a bell, a button or
appropriate dialogue choices.

Consider a humorous revelation that the customer has been
asking for something extremely ordinary.

Provide accessible alternatives for players with hearing
difficulties.

Do not make prior knowledge of Morse code mandatory.

------------------------------------------------------------
14.3 SEVEN PIGEONS IN A COAT
------------------------------------------------------------

Develop their existing personality.

Each pigeon may want a different product.

They share one coat, one wallet and one apparent identity.

Possible interactions:

- Arguing over what to purchase.
- One pigeon repeatedly changing the order.
- A small feather falling onto the counter.
- The customer accidentally referring to themselves as "we."
- Individual pigeons interrupting one another.
- Seven separate opinions about the same sandwich.

Preserve exactly seven pigeons.

Use their supernatural reflection and animations to support
the humor.

------------------------------------------------------------
14.4 THE MOTH
------------------------------------------------------------

Develop a customer fascinated by artificial lighting.

Possible interactions:

- Becoming distracted by fluorescent lights.
- Asking whether the ceiling light is for sale.
- Complaining about new lighting equipment.
- Purchasing products based on brightness.
- Returning after the shop installs new lights.

------------------------------------------------------------
14.5 THE FOSSIL
------------------------------------------------------------

Develop dry, understated humor.

Possible interactions:

- Complaining that products were cheaper millions of years ago.
- Misunderstanding modern packaging.
- Asking about discontinued products.
- Remembering the location before the bus terminus existed.

------------------------------------------------------------
14.6 THE BODY OF WATER
------------------------------------------------------------

Develop an emotionally expressive supernatural customer.

Possible interactions:

- Shivering.
- Requesting salt.
- Leaving small puddles.
- Apologizing for making the floor wet.
- Becoming upset when the player immediately mops beneath them.

------------------------------------------------------------
14.7 ADDITIONAL ORIGINAL CUSTOMERS
------------------------------------------------------------

Consider additional original concepts such as:

- An invisible customer who dislikes being ignored.
- A time traveler who remembers future transactions.
- A mimic who repeats the employee's dialogue.
- A customer whose reflection arrives before they do.
- A supernatural commuter who repeatedly misses the same bus.
- A customer who pays with discontinued currency.
- A customer who only communicates through product labels.
- A customer who returns every night asking whether anyone
  has found them.

These are examples of the desired creativity.

Develop a manageable selection of polished encounters.

Prioritize quality, individuality and memorable interactions
over generating hundreds of shallow characters.

Maintain the existing mysterious storyline.

============================================================
15. CUSTOMER PERSONALITY AND ANIMATION
============================================================

Continue the existing animation improvement work that was
paused before this prompt.

Add or refine:

- Entering the store.
- Walking.
- Turning.
- Browsing.
- Picking up products.
- Reading labels.
- Checking prices.
- Looking toward the player.
- Looking toward the bus.
- Adjusting clothing.
- Checking the time.
- Tapping feet.
- Showing impatience.
- Talking.
- Reacting to dialogue.
- Accepting purchases.
- Receiving incorrect products.
- Paying.
- Leaving the store.
- Boarding buses.

Avoid identical synchronized movements.

Give recurring customers distinctive posture, walking styles
and gestures.

Preserve the deliberate retro aesthetic.

Ensure supernatural reflections retain their individual
animation identities.

============================================================
16. CONTINUE EXISTING MODEL AND GRAPHICS IMPROVEMENTS
============================================================

Resume the previous visual production tasks.

Do not restart them from scratch.

Continue using existing compatible Blender, Godot, character
creation and asset production tools.

Relevant existing workflows may include:

- Blender MCP.
- Blender Game Skills.
- Arjun Blender Skills.
- MPFB2.
- Godot MCP.
- Godot shader skills.
- Pixel-art texture tools.
- Existing audio production tools.

Use these selectively.

Do not reinstall or research tools that are already
operational.

Continue improving:

- Player model.
- Human customer models.
- Supernatural reflection models.
- Clothing.
- Hair.
- Facial details.
- Character silhouettes.
- Hands and shoes.
- Product packaging.
- Shelf construction.
- Checkout counter.
- Coffee machine.
- Refrigerators.
- Stockroom.
- Shop decorations.
- Exterior.
- Bus models.
- Bus terminus.
- Lighting.
- Environmental animations.
- Reflection quality.
- Wet floor appearance.

Maintain the established:

- Isometric perspective.
- Pixelated 3D presentation.
- Gloomy nighttime atmosphere.
- Low ambient lighting.
- Dark teal shadows.
- Fluorescent shop lighting.
- Warm orange exterior contrast.
- Rainy surroundings.

Continue improving asset quality without making the game
photorealistic.

Do not switch to a different artistic direction.

Do not add excessive clutter that interferes with customer
navigation or reflection visibility.

============================================================
17. CINEMATIC INTERACTIVE TITLE SCREEN
============================================================

Create or complete a professionally designed title screen.

Preserve the previously discussed concept:

THE LAST BUS

The camera is positioned outside the convenience store,
looking through its rain-covered windows.

Develop:

- Dark nighttime surroundings.
- Rain falling onto the pavement.
- Puddles.
- Reflected storefront lights.
- The illuminated convenience store.
- An idling orange bus.
- Moving windshield wipers.
- Fluorescent light flickering.
- Distant traffic.
- The occasional passing customer.
- Subtle supernatural anomalies.

Create an original NIGHT SHIFT logo inspired by an old
illuminated convenience store sign.

Use:

- Warm cream lettering.
- Dark teal structure.
- Muted orange highlights.
- Pixel-art typography.
- Small individual letter flickers.
- Subtle reflection on the wet pavement.

Use an animated bus departure board or equivalent thematic
menu design.

Include functional:

- Continue Shift.
- New Game.
- Load Game.
- Character Customization.
- Shift Records.
- Settings.
- Credits.
- Quit.

Display only options that are functional.

Support keyboard, mouse and existing controller inputs.

Add satisfying selection sounds and animations.

When selecting Continue or New Game, transition smoothly
from outside the store through the storefront toward the
normal gameplay camera.

Transition into the preparation phase.

Do not automatically begin customer deadlines.

Allow transitions to be skipped.

------------------------------------------------------------
17.1 SUPERNATURAL TITLE SCREEN DETAIL
------------------------------------------------------------

Occasionally, after the player remains idle on the title
screen, a customer's reflection in a puddle should slowly
turn toward the camera.

The actual customer remains completely still.

Keep this subtle.

Do not use a jumpscare.

Do not explain it.

Do not reveal important story information.

============================================================
18. INTERFACE AND FEEDBACK
============================================================

Continue the existing UI polishing work.

Use a cohesive visual identity inspired by:

- Bus departure boards.
- Printed receipts.
- Cash registers.
- Employee handbooks.
- Supplier catalogs.
- Convenience store signage.

Improve:

- Active orders.
- Customer interactions.
- Dialogue choices.
- Product identification.
- Shelf quantities.
- Low stock warnings.
- Equipment instructions.
- Preparation minigames.
- Character customization.
- Shop customization.
- Shift summaries.
- Tutorials.
- Settings.

Avoid large intrusive panels.

Display relevant contextual information.

Use readable pixel typography.

Preserve existing money, departure and progression information.

Create a compact employee notebook where appropriate for:

- Previously discovered supernatural customers.
- Known preferences.
- Previous encounters.
- Customer-related discoveries.
- Previously learned recipes.
- Outstanding requests.

Do not reveal undiscovered customer identities or provide
every puzzle solution automatically.

============================================================
19. AUDIO AND ATMOSPHERE
============================================================

Continue existing audio improvements.

Reuse available sound production tools and assets.

Develop appropriate:

- Customer-specific mumbling.
- Character reactions.
- Dialogue selection sounds.
- Coffee machine sounds.
- Cup placement.
- Product handling.
- Packaging.
- Box opening.
- Restocking.
- Refrigerator doors.
- Cash register.
- Receipt printing.
- Punch clock.
- Store opening.
- Bus arrivals.
- Bus departures.
- Ambient street activity.
- Rain.
- Electrical humming.
- Supernatural customer sounds.
- Accurate Morse code tapping.

Use controlled sound variation.

Avoid repeated identical sounds.

Maintain quiet moments and atmospheric tension.

Preserve existing successful audio work.

============================================================
20. DEVELOPMENT ASSIGNMENTS
============================================================

Use a maximum of two concurrent subagents plus the lead.

Suggested ownership:

LEAD DEVELOPER

- Integrate existing paused development.
- Shift state management.
- Customer scheduling.
- Tutorial.
- Inventory.
- Economy.
- Persistent progression.
- Final integration.

SUBAGENT 1 — GAMEPLAY AND CHARACTERS

- Customer interaction.
- Dialogue choices.
- Returning customer framework.
- Supernatural customer personalities.
- Preparation minigames.
- NPC behavior.

SUBAGENT 2 — VISUALS AND PRESENTATION

- Existing model improvements.
- Existing animation improvements.
- Stockroom door correction.
- Interactive title screen.
- Shop customization presentation.
- Character customization.
- UI polish.

Adjust ownership according to existing file architecture.

Avoid concurrent modifications of the same files.

Do not create additional layers of supervisors, coordinators
or unnecessary specialist agents.

============================================================
21. IMPLEMENTATION ORDER
============================================================

PHASE A — IMMEDIATE PLAYABILITY

1. Resume existing paused work.
2. Correct stockroom door jitter.
3. Introduce pre-shift preparation.
4. Require interaction before ordinary customer orders.
5. Improve customer arrival distribution.
6. Reduce excessive dirt accumulation.
7. Implement first-shift onboarding.

PHASE B — GAMEPLAY DEPTH

8. Implement finite shelf stock.
9. Implement physical restocking.
10. Implement supplier purchases.
11. Implement coffee preparation.
12. Implement additional suitable preparation minigames.
13. Improve customer interaction and dialogue.
14. Introduce persistent recurring customers.

PHASE C — PERSONALIZATION AND PROGRESSION

15. Expand end-of-shift purchasing.
16. Implement store layout customization.
17. Implement store decorations.
18. Implement character customization.
19. Connect purchases to existing progression.

PHASE D — CONTINUING VISUAL POLISH

20. Complete outstanding character improvements.
21. Complete outstanding animation improvements.
22. Improve relevant product and shop assets.
23. Complete the cinematic interactive title screen.
24. Integrate atmospheric audio and feedback.
25. Refine interaction presentation.

Independent work may occur simultaneously.

Do not wait for a complete phase to finish when another
task can safely proceed.

Produce a playable development checkpoint after the immediate
playability improvements are functional.

Continue developing the remaining requirements without
waiting for unnecessary approval.

============================================================
22. TARGETED QUALITY ASSURANCE
============================================================

Do not undertake another exhaustive multi-day audit.

Use focused verification for the modified features.

Confirm:

- Stockroom door remains stable.
- Preparation has no unintended deadline.
- Starting a shift requires player action.
- Tutorial teaches product locations.
- Customers wait for interaction.
- Ordinary customers arrive independently of buses.
- Existing bus passengers still work.
- Cleaning frequency is reasonable.
- Wet floors continue revealing supernatural identities.
- Coffee preparation works.
- Additional preparation interactions work.
- Finite inventory updates correctly.
- Restocking preserves quantities.
- Supplier purchases deduct correct amounts.
- Shelf rearrangement preserves navigation.
- Store customization persists.
- Character customization persists.
- Player reflection remains an empty apron.
- Customer decisions persist across nights.
- Returning customers remember relevant interactions.
- Morse code messages are accurate and accessible.
- Title screen transitions correctly.
- Existing storyline remains accessible.
- Existing saves remain compatible.

Use a temporary development save or deterministic test
fixture to test delayed customer returns.

Do not manually replay numerous complete shifts simply to
verify that a scheduled customer returns two nights later.

Use one targeted ordinary gameplay playthrough after integration.

Do not repeatedly retest completely unrelated systems.

Verify the native Windows executable where supported.

============================================================
23. DELIVERY
============================================================

Deliver:

- Updated playable native Windows build.
- Updated source code.
- Preserved previous working build.
- Concise changelog.
- Brief verification results.
- Outstanding issues where applicable.

Maintain one compact recovery and progress file if necessary.

Do not create excessive administrative documentation.

Do not publish automatically.

============================================================
24. FINAL CREATIVE AND DEVELOPMENT DIRECTIVE
============================================================

I want Night Shift to feel personal.

I want players to gradually become familiar with the people
and strange creatures who visit their shop.

I want them to recognize a regular customer walking down
the street.

I want them to remember a strange conversation they had
three nights ago.

I want customers to remember how the player treated them.

I want players to laugh at the ridiculous situations that
occur during an ordinary night shift.

I also want them to occasionally become uncomfortable when
something familiar suddenly behaves differently.

The game should balance:

- Relaxing store management.
- Meaningful customer relationships.
- Supernatural mystery.
- Unexpected comedy.
- Atmospheric horror.
- Business progression.
- Personal customization.
- Rewarding exploration.

I want the player to feel that this is their shop.

They should be able to prepare it, arrange it, decorate it,
stock it and gradually improve it.

I want every night to have the potential to produce a
memorable experience.

Do not make the player feel continuously rushed.

Do not turn the game into an endless cleaning simulator.

Do not reveal every supernatural mystery immediately.

Do not abandon the existing narrative.

Do not abandon the previous model and animation work that
was already in progress before I paused development.

Resume the existing development state and integrate these
new requests efficiently.

Do not spend excessive time preparing reports, planning,
researching or repeating tests.

Prioritize meaningful implementation and playable results.

Begin immediately.
