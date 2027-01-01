class_name Folk
extends RefCounted
## Who comes back, and what they remember. People with a story of their own (FOLK) come on the night they said they would;
## the eight regulars say something now and then. All of it is in save.folk, by name:
## {visits, last, trust, flags, next, visit, done, words, heard, seen}. Whoever has never been there simply has no entry, so
## older saves need nothing.

static var _all := {}


static func book() -> Dictionary:
	if not _all:
		_all = JSON.parse_string(FileAccess.get_file_as_string("res://data/talk.json"))
		_all.REGULARS.merge(JSON.parse_string(FileAccess.get_file_as_string("res://data/talk_newcomers.json")).REGULARS)
	return _all


## What is remembered of somebody. Made up as empty the first time; `keep` also puts it in the save.
static func of(s: Save, who: String, keep := false) -> Dictionary:
	var m: Dictionary = s.folk.get(who, {})
	for k: Array in [["visits", 0], ["last", 0], ["trust", 0], ["flags", []], ["next", 0], ["visit", "first"], ["done", false], ["words", {}], ["heard", []]]:
		if not m.has(k[0]):
			m[k[0]] = k[1].duplicate() if k[1] is Array or k[1] is Dictionary else k[1]
	if keep:
		s.folk[who] = m
	return m


## What there is to be seen in the shop, for the ifs. `clean`: the floor at their feet shows them.
static func facts(s: Save, clean := false, rain := true) -> Dictionary:
	var f := {"clean": clean, "rain": rain, "card": letter_came(s, "card"), "tea": letter_came(s, "tea"), "statue": s.met.has("statue")}
	for x in s.fixtures:
		f[x.kind] = true
		for q in x.slots:
			if q.product:
				f[q.product] = true
	for q in s.backbar:
		if q.product:
			f[q.product] = true
	for who: String in book().FOLK:
		f[who] = s.folk.has(who)
	var h := s.history
	f.moved = s.taught.has("moved-%d" % s.night)
	f.looked = s.taught.has("looked-%d" % s.night)
	# What hangs where somebody hung it, and what the clerk has on: "hung.radio", "wears.driver".
	for hook: String in s.hung:
		f["hung." + s.hung[hook] if hook != "light" else s.hung[hook]] = true
	for part: String in s.look:
		if not part.ends_with("_colour"):
			f["wears." + str(s.look[part])] = true
	f.busy = h.size() > 0 and h[-1].served >= 10
	return f


## Who with a story comes tonight: at most two, whoever has waited longest first.
static func tonight(s: Save) -> Array[String]:
	var out: Array[String] = []
	for who: String in book().FOLK:
		var b: Dictionary = book().FOLK[who]
		var m := of(s, who)
		if s.night >= b.from and not m.done and s.night >= m.next:
			out.append(who)
	out.sort_custom(func(a: String, b: String) -> bool:
		var x: int = of(s, a).next if of(s, a).next else book().FOLK[a].from
		var y: int = of(s, b).next if of(s, b).next else book().FOLK[b].from
		return x < y if x != y else a < b)
	return out.slice(0, 2)


static func talk(s: Save, who: String, f: Dictionary) -> Talk:
	var b: Dictionary = book().FOLK[who]
	var m := of(s, who)
	return Talk.new(b.nodes, b.visits[m.visit], m.flags, f, m.words)


## It is over: what of it lasts. Call it once, when they turn to go or have said what they want.
static func remember(s: Save, who: String, t: Talk) -> void:
	var m := of(s, who, true)
	m.visits += 1
	m.last = s.night
	m.flags = t.flags.duplicate()
	m.words = t.words.duplicate()
	for p in t.done_of("trust"):
		m.trust += int(p[0])
	if t.did.has("done"):
		m.done = true
	var back := t.done_of("back")
	if back:
		m.next = s.night + int(back[-1][0])
		m.visit = back[-1][1]
	elif not m.done:
		# They had to leave in the middle of it. Tomorrow, then, from the start.
		m.next = s.night + 1
	if t.facts.get("clean") or book().FOLK[who].seen.any(func(f: String) -> bool: return m.flags.has(f)):
		m.seen = true
	for p in t.done_of("keep"):
		if not s.taught.has("keep-" + p[0]):
			s.taught.append("keep-" + p[0])
	for p in t.done_of("mail"):
		post(s, p[0])
	if who == "headland" and m.visits == 1:
		post(s, "card")
	for f: Array in [["towed", "towed"], ["helped", "running"], ["retired", "bench"], ["found", "notice"]]:
		if m.flags.has(f[0]):
			post(s, f[1])


## What the clerk has written down about somebody: one line for each thing that happened.
static func noted(s: Save, who: String) -> Array[String]:
	var out: Array[String] = []
	for n: Dictionary in book().FOLK[who].notes:
		if _all_true(n.get("if", []), of(s, who).flags, {}):
			out.append(n.say)
	return out


## What is still open between the two of you, or "".
static func open_with(s: Save, who: String) -> String:
	var m := of(s, who)
	return "" if m.done or not m.visits else book().FOLK[who].open.get(m.visit, "")


## Everybody with a story who has been in.
static func known(s: Save) -> Array[String]:
	var out: Array[String] = []
	for who: String in book().FOLK:
		if of(s, who).visits:
			out.append(who)
	return out


# ------------------------------------------------------------- the post

static func post(s: Save, id: String) -> void:
	if not s.taught.has("mail-" + id) and not s.taught.has("due-" + id):
		s.taught.append("due-" + id)


## Letters of Odete's that have to do with them, due this morning: [{id, text, ps}]. Post shows them and calls read().
static func letters(s: Save) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id: String in book().MAIL:
		if s.taught.has("due-" + id):
			out.append({"id": id, "text": book().MAIL[id].text, "ps": book().MAIL[id].get("ps", "")})
	return out


static func read(s: Save, id: String) -> void:
	s.taught.erase("due-" + id)
	if not s.taught.has("mail-" + id):
		s.taught.append("mail-" + id)


static func letter_came(s: Save, id: String) -> bool:
	return s.taught.has("mail-" + id)


# ------------------------------------------------------------- the regulars

## What one of the regulars comes out with once they have been served: {say}, {talk, id}, or nothing.
static func small_talk(s: Save, species: String, f: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var b: Dictionary = book().REGULARS.get(species, {})
	if not b:
		return {}
	var m := of(s, species)
	var dice := rng.randf()
	if m.last and s.night - m.last >= 1:
		for t: Dictionary in b.talks:
			if s.night >= t.from and not m.heard.has(t.id) and dice < 0.5 and Talk.new(t.nodes, t.start, m.flags, f).allows(t.get("if", [])):
				return {"talk": Talk.new(t.nodes, t.start, m.flags, f), "id": t.id}
	var fits: Array = b.chat.filter(func(c: Dictionary) -> bool: return not m.heard.has(c.say) and _all_true(c.get("if", []), m.flags, f))
	if not fits:
		# They have said everything they had to say. From the top, in a week or so.
		m.heard = m.heard.filter(func(h: String) -> bool: return b.talks.any(func(t: Dictionary) -> bool: return t.id == h))
		return {}
	# What they see in this shop comes before what they would say anywhere.
	var here := fits.filter(func(c: Dictionary) -> bool: return c.has("if"))
	if here and rng.randf() < 0.6:
		fits = here
	return {"say": fits[rng.randi() % fits.size()].say}


static func _all_true(all: Array, flags: Array, f: Dictionary) -> bool:
	return Talk.new({}, "", flags, f).allows(all)


## After it: what was said is not said again soon.
static func heard(s: Save, species: String, what: Dictionary) -> void:
	var m := of(s, species, true)
	m.visits += 1
	m.last = s.night
	if what.has("say"):
		m.heard.append(what.say)
	elif what.has("talk"):
		var t: Talk = what.talk
		m.heard.append(what.id)
		m.flags = t.flags.duplicate()
		for p in t.done_of("trust"):
			m.trust += int(p[0])
