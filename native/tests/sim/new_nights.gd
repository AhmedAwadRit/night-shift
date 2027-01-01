extends SceneTree
## Bots through the nights as the game now plays them: how often the lamps go out, who it was, what there is to spend.
##
##   python tools/native/gd.py headless res://tests/sim/new_nights.gd [novice|decent|expert] [seed] [nights] [from]

const STEP := 1.0 / 30.0


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var who: String = a[0] if a else "decent"
	var skill: Bot.Skill = {"novice": Bot.NOVICE, "decent": Bot.DECENT, "expert": Bot.EXPERT}[who]
	var seed_ := int(a[1]) if a.size() > 1 else 1
	var nights := int(a[2]) if a.size() > 2 else 13
	var s := Shop.new_save(seed_)
	for k in range(1, int(a[3]) if a.size() > 3 else 1):
		# The nights before are taken as read, with an ordinary evening's money for each.
		Bot.day_shift(s)
		s.night += 1
		s.money += 55.0
		s.taught.append("mop")
		for sp: String in Data.SPECIES:
			if Data.SPECIES[sp].night <= k:
				if not s.met.has(sp):
					s.met.append(sp)
				for need: String in Data.SPECIES[sp].wants:
					if not s.learned.has(sp + "." + need) and hash([sp, need, seed_]) % 3:
						s.learned.append(sp + "." + need)
		for id: String in s.ordered:
			Stockroom.put(s, id, s.ordered[id])
		s.ordered.clear()
	var tries := 0
	while s.night <= nights and tries < nights * 4:
		tries += 1
		if s.night > 1:
			Daytime.top_up(s)
			Bot.day_shift(s)
		var was := s.to_data().duplicate(true)
		var n := Night.new(s, seed_ * 100 + s.night + tries * 1000, false, Rules.new())
		var bot := Bot.new(n, skill, Rng.new(seed_ + tries * 7))
		var left := 30 * 60 * 25
		var seen := {}
		var wrongs := PackedStringArray()
		while n.phase != "over" and n.phase != "doom" and left:
			n.update(STEP, bot.step(STEP))
			for e: Dictionary in n.events:
				var k: String = e.e
				if k in ["refuse", "harm"]:
					var g: Guest = e.g
					wrongs.append("%s %s%s wanted %s%s, saw %s, got %s, hands %s" % [k, g.species, " (has %s)" % g.main.id if g.main else " (listed)" if g.also else "", g.want().item, " +" + ",".join(g.also) if g.also else "", bot._sees.get(g.id, "-"), e.id, n.clerk.hands])
				if k == "lamp":
					k = "-" + e.why if e.lamps < e.was else "+"
				elif k == "quirk":
					k = "quirk:%s%s" % [e.species, "(first)" if e.first else ""]
				elif k == "lodger":
					k = "lodger:" + e.what
				elif k == "doom":
					k = "DOOM:" + e.by
				elif k == "fault":
					k = "fault:%s:%s" % [e.kind, "on" if e.on else "off"]
				elif k == "rule":
					k = "rule:" + e.id
				elif k == "change":
					k = "change" if e.right else "change!"
				elif not k in ["inspected", "unpaid", "walkout", "strand", "spoilt", "kept", "laid", "woke", "phone-answer", "half", "sorry", "basket", "invited", "emptied", "no-basket"]:
					continue
				seen[k] = seen.get(k, 0) + 1
			n.events.clear()
			left -= 1
		var t := n.tally
		print("%s night %d try %d  %s  %.1f min  served %d/%d  wrong %d+%d  lamps %.1f  streak %d  money %.1f  clean %.2f" % [who, s.night, tries, n.phase, n.t / 60.0, t.served, t.total, t.refused, t.harmed, n.danger.lamps, t.best, s.money, n.clean_share()])
		var words := PackedStringArray()
		for k: String in seen:
			words.append("%s %d" % [k, seen[k]] if seen[k] > 1 else k)
		print("    ", ", ".join(words))
		if wrongs:
			print("    w: ", "; ".join(wrongs))
		if n.phase == "doom":
			s = Daytime.rewind(s, was)
		elif n.phase == "over":
			n.finish()
		else:
			print("    STUCK in ", n.phase, " bus ", n.bus.phase, " ", n.bus.i, " guests ", n.guests.map(func(g: Guest) -> String: return g.species + "." + g.state))
			break
	quit()
