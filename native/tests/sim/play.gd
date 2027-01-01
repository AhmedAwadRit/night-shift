extends SceneTree
## How the nights go with the game's own rules, played by a bot: what was served, how long it took, how much of it was
## mopping, and where the dirt came from. For tuning; it checks nothing but that every night ends.
##
##   python tools/native/gd.py headless res://tests/sim/play.gd [decent] [nights] [old] [olddirt] [each]

const STEP := 1.0 / 30.0


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var who: Bot.Skill = {"novice": Bot.NOVICE, "expert": Bot.EXPERT}.get(args[0] if args else "", Bot.DECENT)
	var last := int(args[1]) if args.size() > 1 else 9
	var old := args.has("old")
	var each := args.has("each")
	for luck in 2 if last < 12 else 1:
		var s := Shop.new_save(7 + luck)
		while s.night <= last:
			Bot.day_shift(s)
			var rules := Rules.old() if old else Rules.new()
			if args.has("olddirt"):
				rules.dirt = false
			var n := Night.new(s, s.night * 91 + 5 + luck * 13, false, rules)
			var before := _dirt(n)
			var b := Bot.new(n, who, Rng.new(5 + luck))
			var mopping := 0.0
			var ready := 0.0
			var open := 0.0
			var waits: Array[float] = []
			var seen: Dictionary[String, int] = {}
			var most := 0
			var dull: Array[float] = []
			var alone := 0.0
			var silence := 0.0
			for i in 30 * 1500:
				if n.phase == "over":
					break
				n.update(STEP, b.step(STEP))
				if n.clerk.mopping and n.phase == "shift":
					mopping += STEP
				if n.phase == "prep":
					ready += STEP
				if n.phase == "shift":
					open += STEP
				if i % 30 == 0:
					for g in n.guests:
						if g.state == "waiting":
							dull.append(1.0 if n.sight(g) < 0.3 else 0.0)
				var here := 0
				for g in n.guests:
					here += int(g.z > 0.2 and g.state != "helping")
				most = maxi(most, here)
				alone = alone + STEP if not here and n.phase == "shift" else 0.0
				silence = maxf(silence, alone)
				for e in n.events:
					seen[e.e] = seen.get(e.e, 0) + 1
					if e.e == "ask":
						waits.append(e.g.t)
					if each and e.has("g") and e.e in ["arrive", "alight", "at-counter", "hail", "bell", "talk", "ask", "serve", "strand", "walkout"] or each and e.e in ["clock-in", "bus-stop", "bus-gone"]:
						print("  %6.1f %s %s" % [n.t, e.e, "%s %d%s%s" % [e.g.species, e.g.id, " (%s)" % ["near end", "", "far end"][e.g.side + 1] if e.g.side else "", " wants bus %d" % e.g.bus if e.g.bus >= 0 else " no bus"] if e.has("g") else ""])
				n.events.clear()
			if n.phase != "over":
				print("  NEVER ENDED: %s, %d guests, %s" % [n.phase, n.guests.size(), n.guests.map(func(g: Guest) -> String: return "%s %s" % [g.species, g.state])])
				quit(1)
				return
			var t := n.tally
			var clean := n.clean_share()
			var r := n.finish()
			var made := _dirt(n) - before + t.mopped
			var bad := 0.0
			for i in dull:
				bad += i
			print("  dirt at first %.1f, made %.1f in all, %.2f a customer; where people stand %2.0f %% too dull to see them in" % [before, made, made / t.total, bad / maxf(1.0, dull.size()) * 100.0])
			print("night %2d: %2d of %2d served, %2d on foot, %d stranded, %d gave up, %d harmed; open %3.0f s, before that %2.0f s, mopping %2.0f %%, clean %2.0f %%, at most %d in the shop, longest alone %2.0f s, hail %d bell %d, till %.0f, %d bonuses" % [
				r.night, t.served, t.total, n.visits.size(), t.stranded, t.walkouts, t.harmed, open, ready, mopping / open * 100.0, clean * 100.0, most, silence, seen.get("hail", 0), seen.get("bell", 0), s.money, r.goals.filter(func(g: Night.Goal) -> bool: return g.done).size()])
	quit()


## In tiles of solid dirt.
static func _dirt(n: Night) -> float:
	var sum := 0
	for i in range(0, n.grime.data.size(), 2):
		sum += n.grime.data[i]
	return sum / 255.0 / (Grime.CELLS * Grime.CELLS)
