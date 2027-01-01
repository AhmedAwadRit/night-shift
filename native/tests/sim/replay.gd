extends RefCounted
## Plays a trace of the browser version again on the native rules, and compares everything.
## What the lines mean is written at the top of tools/native/parity/trace.ts.

const State := preload("res://tests/sim/state.gd")
const TRACES := "res://tests/sim/traces/"
const PROBLEMS := {"": ".", "outside": "o", "taken": "t", "door": "d", "counter": "c", "blocks": "b", "buries": "B"}

var nights := 0
var steps := 0
var events := 0
var checks := 0
var deeds := 0
## One line about each thing that came out differently.
var wrong: Array[String] = []
## Nights with something different in them.
var nights_wrong := 0
## Microseconds spent in the rules themselves, and the worst single step.
var spent := 0
var worst := 0

## Set these to compare one night number by number, with a file from trace.ts --detail.
var detail_night := 0
var detail: Dictionary[int, String] = {}

var _name: String
var _lines: PackedStringArray
var _at := 0
var _s: Save
var _astray := false


static func runs() -> PackedStringArray:
	var out := PackedStringArray()
	for f in DirAccess.get_files_at(TRACES):
		if f.ends_with(".txt.gz"):
			out.append(f.trim_suffix(".txt.gz"))
	return out


func play(run: String) -> void:
	_name = run
	_lines = FileAccess.get_file_as_bytes(TRACES + run + ".txt.gz").decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP).get_string_from_utf8().split("\n", false)
	_at = 0
	while _at < _lines.size():
		var l := _lines[_at]
		_at += 1
		var word := l.get_slice(" ", 0)
		var rest := l.substr(word.length() + 1)
		match word:
			"run":
				pass
			"new":
				_s = Shop.new_save(int(rest))
			"set":
				var d: Dictionary = JSON.parse_string(rest)
				_s = Save.from_data(d)
				_same_save(d, "reading a save")
			"do":
				deeds += 1
				_expect("is " + text(_do(JSON.parse_string(rest))), "after " + rest)
			"save":
				_same_save(JSON.parse_string(rest), "the save")
			"night":
				_night(JSON.parse_string(rest))
			_:
				# Only if a night went differently and was left early.
				pass
	# A mistake in a script ends whatever it is in without a word, and what never happened never differed.
	var there := {"night": 0, "ev": 0, "h": 0, "do": 0}
	for l in _lines:
		var word := l.get_slice(" ", 0)
		if there.has(word):
			there[word] += 1
	var played := [nights, events, checks, deeds]
	if played != there.values() and not wrong:
		wrong.append("%s stopped short: %s nights, events, checks and deeds, of %s" % [run, played, there.values()])


# ------------------------------------------------------------- comparing


func _expect(got: String, when: String) -> bool:
	var want := _lines[_at] if _at < _lines.size() else "(nothing)"
	_at += 1
	if got == want:
		return true
	wrong.append("%s, night %d, %s\n      browser: %s\n      native:  %s" % [_name, _s.night, when, want.left(700), got.left(700)])
	return false


func _same_save(want: Dictionary, what: String) -> void:
	var got := _s.to_data()
	var d := _differs(want, got, "save")
	if d:
		# After a night that went differently the save is bound to be off. Say so once.
		if not _astray:
			wrong.append("%s, night %d, %s: %s" % [_name, _s.night, what, d])
		_s = Save.from_data(want)
	_astray = false


static func _differs(a: Variant, b: Variant, path: String) -> String:
	if a is Dictionary and b is Dictionary:
		if a.keys() != b.keys():
			return "%s has %s, not %s" % [path, b.keys(), a.keys()]
		for k in a:
			var d := _differs(a[k], b[k], "%s.%s" % [path, k])
			if d:
				return d
		return ""
	if a is Array and b is Array:
		if a.size() != b.size():
			return "%s has %d things, not %d" % [path, b.size(), a.size()]
		for i in a.size():
			var d := _differs(a[i], b[i], "%s[%d]" % [path, i])
			if d:
				return d
		return ""
	var numbers := (a is int or a is float) and (b is int or b is float)
	return "" if (numbers or typeof(a) == typeof(b)) and a == b else "%s is %s, not %s" % [path, b, a]


# ------------------------------------------------------------- the same words as the browser's side


static func hex(v: float) -> String:
	return PackedFloat64Array([v]).to_byte_array().hex_encode()


static func num(v: float) -> String:
	if v * 4.0 == floorf(v * 4.0) and absf(v) < 1e12:
		return str(int(v)) if v == floorf(v) else str(v)
	return hex(v)


static func read(s: String) -> float:
	return s.hex_decode().decode_double(0) if s.length() == 16 else s.to_float()


static func text(v: Variant) -> String:
	if v == null or (v is String and not v):
		return "-"
	if v is String:
		return v
	if v is bool:
		return "yes" if v else "no"
	if v is int or v is float:
		return num(v)
	var out := PackedStringArray()
	if v is Dictionary:
		for k in v:
			out.append("%s: %s" % [k, text(v[k])])
		return "{%s}" % ", ".join(out)
	for q in v:
		out.append(text(q))
	return "[%s]" % ", ".join(out)


static func _spot(r: SlotRef) -> String:
	return "%d.%d" % [r.uid, r.index] if r else "-"


static func _event(e: Dictionary) -> String:
	var said := ""
	var out := PackedStringArray()
	for k: String in e:
		var v: Variant = e[k]
		if k == "grade":
			# Made by hand, which nothing in the browser version is.
			continue
		if k == "e":
			out.append(v)
		elif k == "ref":
			out.append("ref=" + _spot(v))
		elif k == "grade" and not v:
			continue    # only what is made by hand is any good or not
		elif k == "g":
			out.append("g=%d.%s.%s" % [v.id, v.species, v.state])
			if v.says:
				said = " \"%s\"" % v.says.text
		else:
			out.append("%s=%s" % [k, text(v)])
	return " ".join(out) + said


static func _mm(v: float) -> int:
	return int(JsMath.round(v * 1000.0))


static func _glance(n: Night) -> String:
	n.grime.settle()
	var dirt := 0
	var wet := 0
	var data := n.grime.data
	for i in range(0, data.size(), 2):
		dirt += data[i]
		wet += data[i + 1]
	var c := n.clerk
	var zones := n.zones.map(func(o: Zone) -> String: return "%s@%d,%d" % [o.kind, _mm(o.x), _mm(o.z)])
	var out := PackedStringArray([
		"clock %d" % _mm(n.clock), "money " + num(n.save.money), "clerk %d,%d" % [_mm(c.x), _mm(c.z)], "hands " + ("+".join(c.hands) if c.hands else "-"), "crate %d" % c.crate,
		"bus %d %s %d" % [n.bus.i, n.bus.phase, _mm(n.bus.left)], "power %d" % _mm(n.power), "tubes " + "".join(Array(n.tubes).map(func(q: float) -> String: return num(q))),
		"zones " + (" ".join(zones) if zones else "-"), "dirt %d" % dirt, "wet %d" % wet, "stock " + " ".join(n.slots.map(func(q: SlotRef) -> String: return str(q.state.qty))),
	])
	for g in n.guests:
		out.append("%d %s %s %d,%d" % [g.id, g.species, g.state, _mm(g.x), _mm(g.z)])
	return " | ".join(out)


static func _fate(r: Night.Result) -> String:
	var t := r.tally
	return text([
		r.night, [t.sales, t.tips, t.impulse, t.coins, t.stock, t.served, t.total, t.perfect, t.refused, t.harmed, t.stranded, t.helped, t.walkouts, t.best, t.mopped],
		r.goals.map(func(g: Night.Goal) -> Array: return [g.id, g.name, g.missed, g.done, g.pay]), r.clean, r.takings, r.bonus,
	])


static func _plan(buses: Array[Routes.BusPlan]) -> Array:
	return buses.map(func(b: Routes.BusPlan) -> Array:
		return [b.route.id, b.dwell, b.gap, b.pax.map(func(q: Routes.Passenger) -> Array: return [q.species, q.need, q.line, q.seed, q.open])])


# ------------------------------------------------------------- the daytime


func _slot(uid: int, index: int) -> SlotRef:
	for r in Shop.all_slots(_s):
		if r.uid == uid and r.index == index:
			return r
	return null


func _do(a: Array) -> Variant:
	var s := _s
	match a[0]:
		"day_shift":
			return Bot.day_shift(s)
		"top_up":
			return Daytime.top_up(s)
		"deliver":
			return Shop.deliver(s)
		"buy":
			var p := Daytime.buy_fixture(s, a[1])
			return p.uid if p else null
		"place":
			var p := Daytime.place(s, a[1], a[2], a[3], a[4])
			return p.uid if p else null
		"move":
			return Daytime.move_fixture(s, a[1], a[2], a[3], a[4])
		"sell":
			return Daytime.sell_fixture(s, a[1])
		"assign":
			Shop.assign(s, _slot(a[1], a[2]), a[3])
		"put_out":
			var r := Daytime.put_out(s, a[1])
			return [_spot(r.ref), r.bought.uid if r.bought else null] if r else null
		"upgrade":
			return Daytime.buy_upgrade(s, a[1])
		"settle":
			Daytime.settle(s)
		"auto_place":
			var at := Daytime.auto_place(s, a[1])
			return at if at else null
		"problems":
			var d := Shop.dims(s)
			var out := PackedStringArray()
			for rot in 4:
				for z in range(-1, d.d + 1):
					for x in range(-1, d.w + 1):
						out.append(PROBLEMS[Shop.place_problem(s, a[1], x, z, rot, a[2])])
			return "".join(out)
		"forecast":
			var f := Daytime.forecast(s)
			return [f.people, f.who.map(func(w: Dictionary) -> Array: return [w.species, w.n]), _plan(f.buses)]
		"questions":
			var d := Shop.dims(s)
			var kinds := Data.FIXTURES.keys()
			return [
				Daytime.night_seed(s), d.w, d.d, d.counter, range(d.spots).map(func(i: int) -> float: return Shop.spot_z(i, d)), Shop.delivery_cost(s), Shop.charm(s), Shop.missing_stock(s), Shop.wanted_by(s.night),
				Data.SPECIES_IDS.map(func(sp: String) -> int: return Shop.trust_level(s, sp)), kinds.map(func(k: String) -> int: return Shop.count(s, k)), _lay_slots(Shop.all_slots(s)),
				Data.PRODUCT_IDS.map(func(id: String) -> Array: return [_spot(Daytime.free_place(s, id)), Daytime.holder_for(id), kinds.filter(func(k: String) -> bool: return Shop.keeps_in(k, id))]),
			]
		"put":
			# Everything a trace puts straight into a save goes in by way of the save's own reader.
			var d := s.to_data()
			d[a[1]] = a[2]
			_s = Save.from_data(d)
	return null


static func _lay_slots(slots: Array[SlotRef]) -> Array:
	return slots.map(func(r: SlotRef) -> Array: return [_spot(r), r.kind, r.x, r.z])


# ------------------------------------------------------------- the night


func _target(n: Night, words: PackedStringArray) -> Variant:
	match words[0]:
		"guest":
			for g in n.guests:
				if g.id == int(words[1]):
					return {"kind": "guest", "guest": g}
		"slot":
			return {"kind": "slot", "ref": n.slots[int(words[1])]}
		"tube":
			return {"kind": "tube", "i": int(words[1])}
		"ice":
			return {"kind": "ice", "zone": n.zones[int(words[1])]}
		"board":
			return {"kind": "board", "x": read(words[1])}
		"stock", "stay":
			return {"kind": words[0]}
	return null


func _night(o: Dictionary) -> void:
	nights += 1
	_astray = not _play_night(o)
	if not _astray:
		return
	nights_wrong += 1
	while _at < _lines.size() and not _lines[_at - 1].begins_with("end ") and not _lines[_at - 1].begins_with("stop "):
		_at += 1


func _play_night(o: Dictionary) -> bool:
	var n := Night.new(_s, o.seed, o.patient)
	var bot: Bot = null
	if o.bot:
		bot = Bot.new(n, Bot.Skill.new(o.bot[0], o.bot[1], o.bot[2]), Rng.new(o.botSeed), o.hurry)
	var coach: Coach = null
	if o.coach:
		coach = Coach.new(n, _s)
		coach.touch = o.coach == "touch"
		coach.reveal.connect(func(g: Guest) -> void: _expect("reveal %d" % g.id, "the coach"))
	if not _expect("plan " + text(_plan(n.plan)), "the timetable"):
		return false
	if not _expect("lay " + text([
		n.dm.w, n.dm.d, n.dm.spots, n.gloss, n._mult, n._mud_in, n.carry, n.pace, _lay_slots(n.slots), n.tube_at, n._fans,
		n._seats.map(func(q: Night.Seat) -> Array: return [q.x, q.z, q.h]), n._coins.map(func(q: Night.Coin) -> Array: return [q.x, q.z, q.p, q.pay]),
	]), "the building"):
		return false
	var dt := read(o.dt)
	var jitter: Rng = Rng.new(o.jitter) if o.jitter else null
	# Whoever takes over from the bot for the last bus starts with nothing pressed.
	var keys := NightInput.new()
	var words := ""
	var step := 0
	var sum := HashingContext.new()
	sum.start(HashingContext.HASH_MD5)
	sum.update(State.row(n, bot).to_byte_array())
	if not _stamp(n, sum, 0):
		return false
	while n.phase != "over":
		if _at < _lines.size() and _lines[_at].begins_with("stop "):
			return _expect("stop %d" % step, "step %d" % step)
		step += 1
		var bit := jitter.range(0.004, 0.034) if jitter else dt
		var was := Time.get_ticks_usec()
		if bot and n.phase != "last":
			n.update(bit, bot.step(bit))
		else:
			_press(n, keys, step)
			n.update(bit, keys)
		was = Time.get_ticks_usec() - was
		spent += was
		worst = maxi(worst, was)
		if n.events:
			var now := n.events.duplicate()
			n.events.clear()
			events += now.size()
			for e: Dictionary in now:
				if not _expect("ev %d %s" % [step, _event(e)], "step %d" % step):
					return false
				if coach:
					coach.hear(e)
		if coach:
			coach.update(bit)
			if coach.text != words:
				words = coach.text
				if not _expect("say %d %s" % [step, words if words else "-"], "step %d" % step):
					return false
		var row := State.row(n, bot)
		if detail and nights == detail_night and detail.has(step) and not _same_row(row, step):
			return false
		sum.update(row.to_byte_array())
		if (step % 30 == 0 or n.phase == "over") and not _stamp(n, sum, step):
			return false
		if step % 300 == 0 and not _expect("at %d %s" % [step, _glance(n)], "step %d" % step):
			return false
		steps += 1
	return _expect("end %d %s" % [step, _fate(n.finish())], "the reckoning")


func _press(n: Night, inp: NightInput, step: int) -> void:
	while _at < _lines.size():
		var w := _lines[_at].split(" ")
		if w.size() < 2 or int(w[1]) != step or not w[0] in ["freeze", "tag", "go", "in"]:
			return
		_at += 1
		match w[0]:
			"freeze":
				n.frozen = w[2] == "yes"
			"tag":
				n.interact(n.clerk.target)
			"go":
				var ok := n.walk_to(read(w[2]), read(w[3]), _target(n, w.slice(4)))
				if text(ok) != w[-1]:
					wrong.append("%s, night %d, step %d: walking to %s %s gave %s" % [_name, _s.night, step, w[2], w[3], ok])
			"in":
				inp.mx = read(w[2])
				inp.mz = read(w[3])
				inp.mop = w[4] == "yes"
				inp.act = w[5] == "yes"
				inp.cycle = int(w[6])
				inp.skip = w[7] == "yes"


func _stamp(n: Night, sum: HashingContext, step: int) -> bool:
	n.grime.settle()
	var floor_ := HashingContext.new()
	floor_.start(HashingContext.HASH_MD5)
	floor_.update(n.grime.data)
	checks += 1
	var ok := _expect("h %d %s %s" % [step, sum.finish().hex_encode().left(16), floor_.finish().hex_encode().left(16)], "somewhere in steps %d to %d of night %d of the run" % [maxi(0, step - 29), step, nights])
	sum.start(HashingContext.HASH_MD5)
	return ok


func _same_row(row: PackedFloat64Array, step: int) -> bool:
	var want := detail[step].split("\t")
	for i in range(1, want.size()):
		var label := want[i].get_slice("=", 0)
		var v := read(want[i].get_slice("=", 1))
		if i > row.size() or hex(v) != hex(row[i - 1]):
			wrong.append("%s, night %d, step %d: %s is %s, not %s" % [_name, _s.night, step, label, "missing" if i > row.size() else String.num(row[i - 1], 17), String.num(v, 17)])
			return false
	if want.size() - 1 != row.size():
		wrong.append("%s, step %d: %d numbers, not %d" % [_name, step, row.size(), want.size() - 1])
		return false
	return true
