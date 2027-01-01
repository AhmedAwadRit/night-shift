extends SceneTree
# Every conversation, every way through it, and thirty nights of people coming back.
#   python tools/native/gd.py headless res://tests/talk/run.gd

const DO := ["flag", "trust", "mood", "back", "order", "pay", "keep", "mail", "leave", "done"]

var checks := 0
var wrong := 0


func ok(yes: bool, what: String) -> void:
	checks += 1
	if not yes:
		wrong += 1
		print("WRONG  ", what)


func _init() -> void:
	_morse()
	var book := Folk.book()
	for who: String in book.FOLK:
		var b: Dictionary = book.FOLK[who]
		_read(who, b.nodes, b.visits.values())
		for v: String in b.visits:
			var ends := {}
			_walk(who, b.nodes, b.visits[v], ends, true)
			ok(ends.size() > 0, "%s %s has an end" % [who, v])
	for sp: String in book.REGULARS:
		ok(Data.SPECIES.has(sp), "%s is somebody" % sp)
		for t: Dictionary in book.REGULARS[sp].talks:
			_read(sp + " " + t.id, t.nodes, [t.start])
			_walk(sp + " " + t.id, t.nodes, t.start, {}, false)
	for i in 60:
		_months(i)
	_outcomes()
	_mopped()
	print("%d checks, %d wrong" % [checks, wrong])
	quit(1 if wrong else 0)


func _morse() -> void:
	ok(Morse.written("tea") == "-  .  .-", "TEA is written " + Morse.written("tea"))
	ok(Morse.written("SOS SOS") == "...  ---  ...  /  ...  ---  ...", "two words")
	var b := Morse.beats("EE E", 1.0)
	ok(b.size() == 3 and b[1][0] - b[0][1] == 3.0 and b[2][0] - b[1][1] == 7.0, "three beats between letters and seven between words: %s" % [b])
	b = Morse.beats("A", 1.0)
	ok(b[0][1] == 1.0 and b[1][0] == 2.0 and b[1][1] == 5.0, "a dash is three dots long")
	ok(Morse.CODE.size() == 36, "the whole alphabet and the figures")


## What is written down makes sense by itself.
func _read(who: String, nodes: Dictionary, starts: Array) -> void:
	var used := {}
	for s: String in starts:
		used[s] = true
	for id: String in nodes:
		var n: Dictionary = nodes[id]
		ok(n.has("say") or n.has("note") or n.has("morse"), "%s %s says something" % [who, id])
		ok(str(n.get("say", "")).length() <= 104, "%s %s is short enough" % [who, id])
		ok(not n.has("if") or n.has("else"), "%s %s knows where else to go" % [who, id])
		ok(not (n.has("then") and n.has("choices")), "%s %s goes on or asks, not both" % [who, id])
		ok(n.get("choices", []).size() <= 4, "%s %s has at most four answers" % [who, id])
		for c in str(n.get("morse", "")):
			ok(c == " " or Morse.CODE.has(c), "%s %s can be knocked: %s" % [who, id, c])
		for d: String in n.get("do", []):
			ok(DO.has(d.split(":")[0]), "%s %s: what is %s?" % [who, id, d])
		for to: String in [n.get("then", ""), n.get("else", "")] + n.get("choices", []).map(func(c: Dictionary) -> String: return c.to):
			if to:
				used[to] = true
				ok(nodes.has(to), "%s %s leads to %s" % [who, id, to])
	for id: String in nodes:
		ok(used.has(id), "%s %s can be reached" % [who, id])


## Every way through, with and without everything the shop could have.
func _walk(who: String, nodes: Dictionary, start: String, ends: Dictionary, story: bool) -> void:
	for with: bool in [true, false]:
		var f := {}
		for k: String in ["clean", "rain", "card", "tea", "cat"]:
			f[k] = with
		for flags: Array in [[], ["refused"], ["plain"], ["sign"], ["saving"], ["seven"]]:
			_on(who, nodes, start, flags, f, [], ends, story)


func _on(who: String, nodes: Dictionary, start: String, flags: Array, f: Dictionary, path: Array, ends: Dictionary, story: bool) -> void:
	if path.size() > 9:
		return
	var t := Talk.new(nodes, start, flags, f)
	for i: int in path + [-1]:
		for hop in 30:
			if t.over or t.choices():
				break
			t.next()
		if i >= 0:
			t.answer(i)
	if t.over:
		if story:
			ends[t.at] = true
			ok(t.done_of("order").size() == 1 or t.did.has("leave"), "%s from %s by %s: they want something, or go" % [who, start, path])
			ok(t.done_of("back").size() == 1 or t.did.has("done"), "%s from %s by %s: they come back, or it is finished" % [who, start, path])
		return
	ok(t.choices().size() > 0, "%s %s: somebody can answer" % [who, t.at])
	for i in t.choices().size():
		_on(who, nodes, start, flags, f, path + [i], ends, story)


## A month of nights with answers picked blindly, and the save written and read in between.
func _months(seed_: int) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_
	var s := Shop.new_save(seed_)
	if seed_ % 2:
		s.fixtures.append(Placed.new(90, "cat", 3, 6, 0, []))
	var came := {}
	for night in range(1, 41):
		s.night = night
		for l in Folk.letters(s):
			Folk.read(s, l.id)
		var who := Folk.tonight(s)
		ok(who.size() <= 2, "no more than two with a story in one night")
		for w in who:
			came[w] = came.get(w, 0) + 1
			var t := Folk.talk(s, w, Folk.facts(s, rng.randf() < 0.5))
			for hop in 60:
				if t.over:
					break
				if t.choices():
					t.answer(rng.randi() % t.choices().size())
				else:
					t.next()
			ok(t.over, "%s comes to an end" % w)
			Folk.remember(s, w, t)
			ok(Folk.noted(s, w).size() > 0 and Folk.known(s).has(w), "%s is in the notes" % w)
			ok(Folk.of(s, w).done or Folk.open_with(s, w) != "" or Folk.of(s, w).visit in ["first", "hook"], "and what is open with %s too: %s" % [w, Folk.of(s, w).visit])
		for sp: String in Data.SPECIES_IDS:
			var x := Folk.small_talk(s, sp, Folk.facts(s), rng)
			if x.has("talk"):
				while not x.talk.over:
					if x.talk.choices():
						x.talk.answer(0)
					else:
						x.talk.next()
			Folk.heard(s, sp, x)
		s = Save.from_data(JSON.parse_string(JSON.stringify(s.to_data())))
	for who: String in Folk.book().FOLK:
		ok(came.get(who, 0) >= 2 or Folk.of(s, who).done, "%s came back in forty nights: %s" % [who, came])


## The old man can end up in any of three places, and the tea comes of asking.
func _outcomes() -> void:
	for c: Array in [[[0, 1], ["runs", "runs2"], "running"], [[3], ["begs"], ""], [[2], ["begs"], ""]]:
		var s := Shop.new_save(1)
		s.night = 3
		var t := _say(s, "oldman", c[0])
		ok(s.folk.oldman.visit == c[1][0] and s.folk.oldman.next == 5, "after %s he comes back in two nights: %s" % [c[0], s.folk.oldman])
		ok(not c[2] or s.taught.has("due-" + c[2]), "and Odete notices")
		ok(t.done_of("order").is_empty() == t.did.has("leave"), "he goes without, or has ordered")
	var s := Shop.new_save(1)
	s.night = 3
	_say(s, "oldman", [3])
	s.night = 5
	_say(s, "oldman", [3])
	ok(s.folk.oldman.visit == "hook" and s.taught.has("due-towed"), "twice no, and there is a lorry: %s" % s.folk.oldman)
	ok(Folk.noted(s, "oldman").has("I said no.") and not Folk.noted(s, "oldman").has("Found him the can."), "the notes say what was said: %s" % [Folk.noted(s, "oldman")])
	ok(Folk.open_with(s, "oldman") == "", "nobody writes down that a lorry came twice")
	s.night = 8
	_say(s, "oldman", [])
	ok(s.folk.oldman.done and s.taught.has("keep-bell_push") and Daytime.has_decor(s, "bell_push"), "the bell push is there to be put on the counter: %s" % [s.taught])
	ok(Daytime.hang(s, "counter", "bell_push") and s.hung.counter == "bell_push", "and stands on it")
	s = Shop.new_save(1)
	s.night = 20
	# What somebody hung up and put on gets a word, and nothing that isn't there does.
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var lines := {}
	for i in 400:
		lines[Folk.small_talk(s, "person", Folk.facts(s), rng).get("say", "")] = true
	ok(not lines.has("I've seen that film. It turns out it was the bus."), "nobody talks about a poster that isn't there")
	s.hung = {"poster_0": "film", "light": "light_rose"} as Dictionary[String, String]
	s.look = {"hat": "driver"}
	for i in 400:
		lines[Folk.small_talk(s, "person", Folk.facts(s), rng).get("say", "")] = true
	ok(lines.has("I've seen that film. It turns out it was the bus.") and lines.has("Sorry, I thought you were the driver. Is it the hat? It's the hat."), "but about one that is")
	for sp: String in Folk.book().REGULARS:
		for c: Dictionary in Folk.book().REGULARS[sp].chat:
			for k: String in c.get("if", []):
				var id := k.get_slice(".", 1)
				ok(not k.contains("hung.") or Data.DECOR.has(id), "%s: there is a %s to hang up" % [sp, id])
				ok(not k.contains("wears.") or Wardrobe.parts().values().any(func(q: Dictionary) -> bool: return q.of.has(id)), "%s: there is a %s to wear" % [sp, id])
	s.fixtures.append(Placed.new(90, "cat", 3, 6, 0, []))
	s.folk.biscuit = {"visits": 1, "last": 15, "visit": "third", "next": 18}
	_say(s, "biscuit", [])
	ok(s.taught.has("keep-notice") and Daytime.has_decor(s, "notice"), "the notice was left behind: %s" % [s.taught])
	s = Shop.new_save(1)
	s.night = 4
	_say(s, "headland", [3, 1])
	ok(s.taught.has("due-card"), "after the knocking there is a card")
	Folk.read(s, "card")
	s.night = 6
	_say(s, "headland", [0, 2])
	ok(s.taught.has("due-tea") and s.folk.headland.visit == "tea", "asked about the sign: %s" % s.folk.headland)
	ok(Save.from_data(Shop.new_save(2).to_data()).folk.is_empty() and not Shop.new_save(2).to_data().has("folk"), "a save from before knows nobody, and says nothing about it")


## A mop where somebody stands: one word about it from each kind, and then they wait to be asked as before.
func _mopped() -> void:
	for sp: String in Folk.book().REGULARS:
		ok(Folk.book().MOPPED.has(sp), "%s has something to say about the mop" % sp)
	var s := Shop.new_save(1)
	s.night = 6
	s.taught.append("basics")
	var n := Night.new(s, 11, false, Rules.new())
	n.clock_in()
	var g: Guest = null
	for i in 60 * 240:
		n.update(1.0 / 60.0, NightInput.new())
		for o in n.guests:
			if o.state == "waiting" and o.ready and o.t > 1.0 and o.species != "person" and not o.folk:
				g = o
		if g:
			break
	ok(g != null, "somebody is waiting to be asked")
	if not g:
		return
	n.callers.mopped(g.x + 2.0, g.z)
	ok(g.says == null, "a mop over there is nobody's business")
	n.callers.mopped(g.x + 0.2, g.z)
	ok(g.says and Folk.book().MOPPED[g.species].has(g.says.text), "%s minds" % g.species)
	for i in 60 * 4:
		n.update(1.0 / 60.0, NightInput.new())
	ok(g.ready and g.says == null, "and is still waiting to be asked")
	n.callers.mopped(g.x + 0.2, g.z)
	ok(g.says == null, "once is enough")


func _say(s: Save, who: String, picks: Array) -> Talk:
	var t := Folk.talk(s, who, Folk.facts(s))
	for hop in 40:
		if t.over:
			break
		if t.choices():
			t.answer(picks.pop_front() if picks else 0)
		else:
			t.next()
	Folk.remember(s, who, t)
	return t
