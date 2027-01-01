class_name UiThings
extends UiScreen
## What you have bought and what you have been given, on a bay of shelving beside the board at the stop. Nothing else is
## opened by it: you look, you put on a hat, you go back to the board.
##
## In: save. Out: wear {part, id}, back.
## Somebody has to do the wearing and then refresh({"save": …}).

var _slip: UiDay.Slip


func _init() -> void:
	super()
	veil = 0.3


func wide() -> float:
	return [284.0, 292.0, 336.0][Ui.text_size]


## [{id, sort, name, picture, note, look, count, text, sum, part, wear}], in the order they stand there.
static func all(s: Save) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for part: String in Wardrobe.parts():
		var p: Dictionary = Wardrobe.parts()[part]
		var on := Wardrobe.worn(s, part)
		for id: String in p.of:
			if not s.owned.has("%s.%s" % [part, id]):
				continue
			var it: Dictionary = p.of[id]
			var mine := id == on
			out.append({"id": "%s.%s" % [part, id], "sort": "wear", "name": it.name, "picture": UiDay._worn(part, id), "text": it.get("blurb", ""),
				"note": "On" if mine else "Put on", "look": "mint" if mine else "ticket", "part": part, "wear": Wardrobe.first(part) if mine else id,
				"sum": "For you: %s. %s" % [(p.name as String).to_lower(), "Press to take it off." if mine else "Press to put it on."]})
	for id: String in Data.DECOR:
		var d := Data.DECOR[id]
		if not Daytime.has_decor(s, id):
			continue
		var hook: Variant = s.hung.find_key(id)
		out.append({"id": "decor." + id, "sort": "decor", "name": d.name, "picture": UiDay._small(id, str(hook)), "text": d.blurb,
			"note": "" if hook else "In a drawer", "sum": "For the shop: %s." % (Data.HOOKS[hook].name as String).to_lower() if hook else "For the shop. By day you can put it up."})
	# What was here when you came was never bought.
	var had: Dictionary[String, int] = {}
	for q in Shop.new_save().fixtures:
		had[q.kind] = had.get(q.kind, 0) + 1
	for kind: String in Data.FIXTURES:
		var f := Data.FIXTURES[kind]
		var stands := s.fixtures.filter(func(q: Placed) -> bool: return q.kind == kind).size()
		var put_by: int = s.stored.get(kind, 0)
		var n: int = stands + put_by - had.get(kind, 0)
		if n > 0:
			out.append({"id": "fixture." + kind, "sort": "fixture", "name": f.name, "picture": UiPhotos.take("fixture_" + kind), "text": f.blurb, "count": "×%d" % n if n > 1 else "",
				"note": "" if stands else "Put away", "sum": {"fittings": "A fitting for the shop.", "decor": "For the shop.", "floor": "For the floor of the shop."}.get(f.group, "For the shop.")})
	for id in Data.UPGRADE_IDS:
		var u := Data.UPGRADES[id]
		var lv := mini(s.up.get(id, 0), u.steps.size())
		if lv > 0:
			var step := u.steps[lv - 1]
			out.append({"id": "upgrade." + id, "sort": "upgrade", "name": step.name, "picture": UiPhotos.take("upgrade_%s_%d" % [id, lv]), "text": step.blurb,
				"sum": {"floor": "An improvement: the floor.", "kit": "An improvement: what you work with.", "building": "An improvement: the building."}.get(u.group, "An improvement.")})
	for sp in s.found:
		var k: Variant = Data.SPECIES[sp].keepsake
		if k:
			out.append({"id": "found." + sp, "sort": "found", "name": k.item, "picture": UiPhotos.or_piece("keepsake_" + sp, "kept_" + sp), "text": str(k.perk).trim_suffix(".") + ".", "sum": "Yours from before. %s brought it back." % Data.SPECIES[sp].name})
	return out


const NOTHING := "Nothing yet. By day, before you open up, there are clothes to buy, things for the walls and better tools. Whatever you buy there stands here from then on."
const SORTS := [["wear", "To wear"], ["decor", "On the walls and the counter"], ["fixture", "Fittings"], ["upgrade", "Improvements"], ["found", "Handed back to you"]]


func build() -> void:
	var s: Save = data.save
	var w := wide()
	var x := size.x - w - 8.0
	var r := UiRail.new()
	add_child(r)
	var t: UiTicket = r.add(UiTicket.new("Back", back))
	t.key = "back"
	t.named("back")
	r.size = Vector2(w + 8.0, r.get_combined_minimum_size().y)
	r.position = Vector2(size.x - r.size.x, size.y - r.size.y)
	var goods := all(s)
	_slip = UiDay.Slip.new()
	_slip.size = Vector2(w - 18.0, UiDay.Slip.high() if goods else 0.0)
	_slip.position = Vector2(x + 9.0, r.position.y + 5.0 - _slip.size.y)
	_slip.visible = not goods.is_empty()
	_slip.usual = {"text": "Everything you have bought, and everything you were given."}
	add_child(_slip)
	move_child(_slip, r.get_index())
	var bay := UiBay.new()
	add_child(bay)
	move_child(bay, _slip.get_index())
	var foot_ := _slip.position.y + 2.0 if goods else r.position.y + 5.0
	var nothing := UiInk.lay(NOTHING, "read", w - 44.0)
	var high := minf(foot_ - 8.0, 470.0 if goods else nothing.size.y + Ui.face("head").line + 40.0)
	bay.position = Vector2(x, foot_ - high)
	bay.size = Vector2(w, high)
	bay.pad = Vector4(5, 8, 3, 2)
	var list := UiBay.List.new(6)
	bay.add_child(list)
	var col := list.rows
	var head := HBoxContainer.new()
	head.mouse_filter = MOUSE_FILTER_IGNORE
	col.add_child(head)
	var name_ := UiWords.new("Your things", "head", Ui.LIGHT)
	head.add_child(name_)
	if not goods:
		var words := UiWords.new(NOTHING, "read", Ui.MINT, w - 44.0)
		words.size_flags_horizontal = SIZE_EXPAND_FILL
		col.add_child(words)
		return
	for sort: Array in SORTS:
		var here := goods.filter(func(d: Dictionary) -> bool: return d.sort == sort[0])
		if not here:
			continue
		var h := UiWords.new(sort[1], "strong", Ui.LIGHT)
		h.lead = 2.0
		col.add_child(h)
		var shelf := UiShelf.new(4 if Ui.text_size < 2 else 3)
		col.add_child(shelf)
		for d: Dictionary in here:
			var g := UiGood.new(d.name, d.picture if d.picture else "empty")
			g.room = Vector2(56, 42)
			g.note = d.get("note", "")
			g.look = d.get("look", "ticket")
			g.count = d.get("count", "")
			g.info = {"name": d.name, "text": d.text, "sum": d.sum}
			g.named(d.id)
			g.told.connect(func(i: Dictionary) -> void: _slip.info = i)
			if d.has("wear"):
				g.chosen.connect(func() -> void:
					Ui.cue("ui_press")
					act("wear", {"part": d.part, "id": d.wear}))
			else:
				# To look at.
				g.owned = true
			shelf.add(g)


func first() -> Control:
	var goods := all(data.save)
	return UiScreen._named(self, goods[0].id if goods else "back")
