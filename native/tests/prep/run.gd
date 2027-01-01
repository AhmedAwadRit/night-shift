extends SceneTree
# Making things by hand, without a picture.   python tools/native/gd.py headless res://tests/prep/run.gd

var checks := 0
var wrong := 0


func ok(yes: bool, what: String) -> void:
	checks += 1
	if not yes:
		wrong += 1
		print("WRONG  ", what)


func _init() -> void:
	var rng := RandomNumberGenerator.new()
	for i in 200:
		rng.seed = i
		var o := CoffeePrep.ask(rng, i == 0)
		if i % 5 == 0:
			o.extra = ["salt", "plantfood", "can"][i % 3]
		var r := _follow(CoffeePrep.new(o, i % 2 == 1))
		ok(r.grade == "right", "doing what it says gives what they asked for: %s %s" % [o, r])
		var d := HotdogPrep.ask(rng, i == 0)
		r = _follow(HotdogPrep.new(d, i % 2 == 1))
		ok(r.grade == "right", "and a hot dog: %s %s" % [d, r])
		r = _follow(CoffeePrep.new({"drink": "tea", "cup": "small", "milk": i % 3 > 0, "sugar": i % 2, "extra": ""}, i % 2 == 1))
		ok(r.grade == "right", "and a tea: %s" % r)
		var b := SandwichPrep.ask(rng, i == 0)
		r = _follow(SandwichPrep.new(b))
		ok(r.grade == "right", "and a sandwich: %s %s" % [b, r])
		for id: String in ["noodles", "slush", "waffle", "meal"]:
			var q: Dictionary = Handmade._work(id).call("ask", rng, i == 0)
			r = _follow(Handmade.prep(id, q, i % 2 == 1))
			ok(r.grade == "right", "and %s: %s %s" % [id, q, r])
			ok(Handmade.said(id, q) != "", "%s can be asked for" % id)
			ok(Handmade.judge(id, q, Handmade.rightly(id, q)).grade == "right", "%s made by somebody who knows how: %s" % [id, q])
		for kind in Faults.KINDS:
			r = _follow(Mend.of(kind, i))
			ok(r.grade == "right", "the %s works again" % kind)
	_slips()
	_sandwiches()
	print("%d checks, %d wrong" % [checks, wrong])
	quit(1 if wrong else 0)


## Do whatever it points at until there is nothing left.
func _follow(p: Prep) -> Dictionary:
	for turn in 40:
		var id := p.next()
		for f in 400:
			if id:
				break
			p.tick(1.0 / 60.0)
			id = p.next()
		p.press(id)
		if p.finished:
			break
		for f in 400:
			if not p.held:
				break
			p.tick(1.0 / 60.0)
			if not p.by_itself and p.next() != p.held:
				p.release()
	ok(p.finished, "it comes to an end: %s" % p.order)
	return p.done()


## What they say about one that is not theirs, and the one out of the fridge.
func _sandwiches() -> void:
	var mine := {"bread": "white", "in": ["cheese", "pickle"], "crusts": true}
	for c: Array in [[{"bread": "brown"}, "nearly"], [{"in": ["cheese"]}, "nearly"], [{"in": ["pickle", "cheese"]}, "right"], [{"in": ["cheese", "pickle", "crisps"]}, "nearly"],
			[{"crusts": false}, "nearly"], [{"bread": "brown", "in": ["crisps"]}, "wrong"]]:
		var p := SandwichPrep.new(mine.merged(c[0], true))
		_follow(p)
		p.order = mine
		ok(p.done().grade == c[1], "%s is %s: %s" % [c[0], c[1], p.done()])
	var p := SandwichPrep.new(mine)
	p.press("cheese")
	p.press("top")
	ok(not p.made["in"] and not p.made.top, "nothing without bread")
	p.press("brown")
	p.press("top")
	ok(not p.made.top, "two slices and nothing between them is not a sandwich")
	p.press("clear")
	ok(_follow(p).grade == "right", "start again, and it is")
	ok(SandwichPrep.said(mine) == "Cheese and pickle, on white", SandwichPrep.said(mine))
	ok(SandwichPrep.said({"bread": "brown", "in": ["cheese", "pickle", "salad"], "crusts": false}) == "Cheese, pickle and salad, on brown, no crusts", "said in one breath")
	ok(Handmade.judge("sandwich", mine, {"made": SandwichPrep.PACKET}).grade == "nearly", "one out of the fridge is not quite it")
	ok(Handmade.judge("sandwich", SandwichPrep.ask(RandomNumberGenerator.new(), true), {"made": SandwichPrep.PACKET}).grade == "right", "unless that is what they wanted")


## What goes wrong costs a cup and nothing else, and what they say about it is true.
func _slips() -> void:
	var black := {"cup": "small", "milk": false, "sugar": 0, "extra": ""}
	var p := CoffeePrep.new(black)
	p.press("black")
	ok(p.held == "" and p.level() == 0.0, "no coffee without a cup")
	p.press("small")
	p.press("lid")
	ok(not p.made.lid, "no lid on an empty cup")
	p.press("black")
	for i in 300:
		p.tick(1.0 / 60.0)
	ok(p.made.spilt and p.held == "" and p.level() <= 1.001, "too much runs over, and it stops")
	ok(p.next() == "clear", "then one starts again")
	p.press("clear")
	ok(not p.made.cup and not p.made.spilt, "with nothing lost")
	ok(_follow(p).grade == "right", "and it can still be right")
	for c: Array in [[{"cup": "large"}, "nearly"], [{"milk": true}, "nearly"], [{"sugar": 2}, "nearly"], [{"milk": true, "sugar": 2}, "wrong"], [{"extra": "can"}, "wrong"]]:
		var q := CoffeePrep.new(black.merged(c[0], true))
		_follow(q)
		q.order = black
		ok(q.done().grade == c[1], "%s instead of a small black one is %s: %s" % [c[0], c[1], q.done()])
	var tea := CoffeePrep.new({"drink": "tea", "cup": "small", "milk": true, "sugar": 0, "extra": ""})
	for id: String in ["small", "milk", "bag", "water"]:
		tea.press(id)
		tea.tick(0.35 if id == "milk" else 1.0)
		tea.release()
	tea.tick(3.0)
	ok(tea.done().faults == (["Milk last."] as Array[String]), "milk first is noticed: %s" % tea.done())
	p = CoffeePrep.new()
	p.press("small")
	p.press("black")
	p.tick(1.4)
	p.release()
	p.press("lid")
	p.press("take")
	ok(p.done().grade == "right", "for the counter it may be anything")
