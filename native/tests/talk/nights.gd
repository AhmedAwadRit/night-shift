extends SceneTree
# The people with a story in real nights, played by a bot that answers anything: they come, they order, they are served,
# they are remembered, and no night waits for them for ever.
#   python tools/native/gd.py headless res://tests/talk/nights.gd [nights] [each]

const STEP := 1.0 / 30.0

var checks := 0
var wrong := 0


func ok(yes: bool, what: String) -> void:
	checks += 1
	if not yes:
		wrong += 1
		print("WRONG  ", what)


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var last := int(args[0]) if args else 16
	var each := args.has("each")
	var chats := 0
	for luck in 3:
		var s := Shop.new_save(7 + luck)
		var told := 0
		var ordered := 0
		var served := 0
		while s.night <= last:
			Bot.day_shift(s)
			for l in Post.due(s):
				# Her last letter brings the last bus, and a question no bot can answer.
				if l.id != "last":
					Post.read(s, l)
			var due := Folk.tonight(s)
			var n := Night.new(s, s.night * 91 + 5 + luck * 13, false, Rules.new())
			ok(n.visits.filter(func(v: Footfall.Visit) -> bool: return v.pax.folk != "").size() == due.size(), "night %d: %s are in the plan" % [s.night, due])
			var b := Bot.new(n, Bot.DECENT, Rng.new(5 + luck))
			var who := {}
			for i in 30 * 1500:
				if n.phase == "over":
					break
				n.update(STEP, b.step(STEP))
				for e in n.events:
					var g: Guest = e.get("g")
					if e.e == "chat":
						chats += 1
						if each:
							print("  %s: %s" % [g.species, g.says.text])
					if not g or not g.folk:
						continue
					if e.e == "story":
						told += 1
						who[g.folk] = "told"
					elif e.e == "ask":
						ordered += 1
						who[g.folk] = "asked: %s %s" % [g.says.text, g.order]
						ok(g.says.text != "" and g.want().item != "", "%s says what they want: %s" % [g.folk, g.says.text])
					elif e.e == "serve":
						served += 1
						who[g.folk] += " served €%.2f: %s" % [e.price + e.tip, g.says.text]
						ok(Folk.of(s, g.folk).last == s.night, "%s is remembered" % g.folk)
					elif e.e == "farewell" or e.e == "walkout":
						who[g.folk] = "%s %s" % [who.get(g.folk, ""), e.e]
				n.events.clear()
			ok(n.phase == "over", "night %d ends: %s" % [s.night, n.guests.map(func(g: Guest) -> String: return "%s%s %s" % [g.species, g.folk, g.state])])
			for w in due:
				ok(who.has(w), "%s was here on night %d" % [w, s.night])
			if each:
				print("night %d: %s" % [s.night, who])
			ok(n.tally.served <= n.tally.total, "nobody is served twice: %d of %d" % [n.tally.served, n.tally.total])
			n.finish()
			s = Save.from_data(JSON.parse_string(JSON.stringify(s.to_data())))
		print("save %d: %d told, %d orders, %d served; %s" % [luck, told, ordered, served, s.folk.keys().filter(func(k: String) -> bool: return Folk.book().FOLK.has(k)).map(func(k: String) -> String: return "%s %d times%s, trust %d" % [k, s.folk[k].visits, " to the end" if s.folk[k].done else "", s.folk[k].trust])])
	ok(chats > 10, "the regulars say something: %d" % chats)
	print("%d checks, %d wrong; %d remarks by regulars" % [checks, wrong, chats])
	quit(1 if wrong else 0)
