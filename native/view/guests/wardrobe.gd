extends RefCounted
# What the clerk has on. ClerkView.wear() is the way in; everything to choose from is in
# res://data/looks.json, the parts are meshes in people/wardrobe.glb (art/people/wardrobe.py).
#
# As long as nothing is different from the first evening the clerk is the clerk's own model and none
# of this is loaded. Otherwise that body is hidden and parts hang on its skeleton in its place. Their
# face takes over the looking and the talking, and the apron is the chosen one.
#
# The floor shows an empty apron with a badge on it. That is kept here as well as in ClerkView: whatever
# is put on is seen above the floor only, unless the body says that it has its name back (WHOLE).

const Models := preload("res://view/room/models.gd")
const Cut := preload("res://view/guests/cut.gd")
const LIST := "res://data/looks.json"
## On every node this has hung up.
const MARK := "look"
## On hair that is there for the floor only.
const UNDER := "under"
## On a body that the floor may show from head to foot.
const WHOLE := "whole"
## Handed back and chosen are never both on the same spot in the floor: what was handed back is worn.
const INSTEAD := {"moth": "look_extra_scarf", "beetroot": "look_shoes_", "pigeons": "look_hat_", "frost": "look_extra_gloves", "statue": "look_extra_watch"}
## A colour can be chosen for these. The others come as they are.
const COLOURED := ["hat", "shirt", "trousers", "shoes"]

static var _list := {}
static var _rail := {}      # mesh name -> [Mesh, Skin]
static var _pictures := {}
static var _stuffs := {}


## Everything there is: PARTS, COLOURS, and PAINT for this file only.
static func list() -> Dictionary:
	if _list.is_empty():
		_list = JSON.parse_string(FileAccess.get_file_as_string(LIST))
	return _list


## May these two be worn together? As "part.id" each.
static func fits(a: String, b: String) -> bool:
	return not b in _thing(a).get("not", []) and not a in _thing(b).get("not", [])


static func _thing(what: String) -> Dictionary:
	var at := what.split(".")
	return list().PARTS[at[0]].of[at[1]]


## A look without gaps: the first of its kind for whatever is missing or not known, and of two things
## that cannot go together only the one that comes first in the list.
static func tidy(look: Dictionary) -> Dictionary:
	var out := {}
	for part: String in list().PARTS:
		var of: Dictionary = list().PARTS[part].of
		var id: Variant = look.get(part)
		if not id is String or not of.has(id):
			id = of.keys()[0]
		for p: String in out:
			if list().PARTS.has(p) and not fits(part + "." + id, p + "." + out[p]):
				id = of.keys()[0]
				break
		out[part] = id
	for kind: String in list().COLOURS:
		var c: Variant = look.get(kind + "_colour")
		if not c is String or not c.to_lower() in list().COLOURS[kind]:
			c = list().PARTS[kind].of[out[kind]].get("colour", "") if kind in COLOURED else ""
		out[kind + "_colour"] = c.to_lower() if c != "" else list().COLOURS[kind][0]
	return out


## On any body made from "clerk", again and again. apron: its colour.
static func put_on(b: Body, look: Dictionary, apron: String) -> void:
	if b.skeleton == null:
		return
	for n in b.skeleton.get_children():
		if n.has_meta(MARK):
			b.skeleton.remove_child(n)
			n.free()
	var l := tidy(look)
	var first := tidy({})
	var own := Models.part(b.model, "clerk") as MeshInstance3D
	var bib := Models.part(b.model, "apron") as MeshInstance3D
	var as_ever := l == first
	own.visible = as_ever
	bib.visible = l.apron == first.apron and l.badge == first.badge
	# Seen where the clerk's own body and apron are seen, but never in the floor by mistake.
	if not b.get_meta(WHOLE, false) and own.layers & (Stage.BOTH | Stage.BELOW):
		own.layers = own.layers & ~(Stage.BOTH | Stage.BELOW | Stage.SOMEBODY) | Stage.ABOVE
	if not bib.visible:
		_hang(b, "apron_" + l.apron, {}, bib.layers)
		_hang(b, "badge_" + l.badge + ("_low" if _thing("apron." + l.apron).get("low", false) else ""), {}, bib.layers)
	if not as_ever:
		_body(b, l, own.layers)
	Cut.fit(b, l.body == "woman")
	_face(b, as_ever)
	_colour(b, apron)


static func _body(b: Body, l: Dictionary, layers: int) -> void:
	var skin := _swap("skin", l.skin_colour)
	var hair := _swap("hair", l.hair_colour)
	var skull := hair
	if l.hair == "bald":
		skull = {}
		var was: Array = list().PAINT.hair[list().COLOURS.hair[0]]
		var now: Array = list().PAINT.scalp[l.skin_colour]
		for i in was.size():
			skull[_rgb(was[i])] = _rgb(now[i])
	_hang(b, "look_face_" + l.face, {skin_ = [skin, skull], eyes_cut = [skin, hair], mouth_cut = [skin], hair_ = [hair]}, layers)
	_hang(b, "look_arms_" + _thing("shirt." + l.shirt).get("arms", "rolled"), {skin_ = [skin]}, layers)
	if l.hair != "bald":
		var cut: String = "look_hair_" + l.hair
		_hang(b, cut if l.hat == "none" else cut + "_under_" + l.hat, {hair_ = [hair]}, layers)
	for part: String in COLOURED:
		if l[part] != "none":
			_hang(b, "look_%s_%s" % [part, l[part]], {part + "_": [_swap(part, l[part + "_colour"])]}, layers)
	for part: String in ["glasses", "extra"]:
		if l[part] != "none":
			_hang(b, "look_%s_%s" % [part, l[part]], {}, layers)


## One mesh onto the skeleton. paint: by how a material's name begins, the colours to be swapped in it.
static func _hang(b: Body, id: String, paint: Dictionary, layers: int) -> void:
	if _rail.is_empty():
		var all := Models.get_one("people", "wardrobe")
		for m: MeshInstance3D in all.find_children("*", "MeshInstance3D", true, false):
			_rail[String(m.name)] = [m.mesh, m.skin]
		all.free()
	if not _rail.has(id):
		push_warning("wardrobe: no %s" % id)
		return
	var n := MeshInstance3D.new()
	n.name = id
	n.mesh = _rail[id][0]
	n.skin = _rail[id][1]
	n.layers = layers
	n.set_meta(MARK, true)
	b.skeleton.add_child(n)
	n.skeleton = ^".."
	for i in n.mesh.get_surface_count():
		var stuff := n.mesh.surface_get_material(i) as ShaderMaterial
		for k: String in paint:
			if stuff and stuff.resource_name.begins_with(k):
				var swap := {}
				for s: Dictionary in paint[k]:
					swap.merge(s)
				if not swap.is_empty():
					n.set_surface_override_material(i, _painted(stuff, swap))


## Eyes and mouth belong to whichever face is showing. Body goes on as if nothing had happened.
static func _face(b: Body, as_ever: bool) -> void:
	if not b.has_meta("own_face"):
		b.set_meta("own_face", b._faces.duplicate())
	var was: Dictionary = b._shown.duplicate()
	if as_ever:
		b._faces = b.get_meta("own_face").duplicate()
	else:
		for n in b.skeleton.get_children():
			if n.has_meta(MARK) and n.name.begins_with("look_face_"):
				for i: int in n.mesh.get_surface_count():
					var stuff := n.get_active_material(i) as ShaderMaterial
					for k: String in ["eyes", "mouth"]:
						if stuff.resource_name.begins_with(k + "_cut"):
							var mine: ShaderMaterial = stuff.duplicate()
							n.set_surface_override_material(i, mine)
							b._faces[k] = [mine, stuff.get_shader_parameter("albedo_texture")]
	b._shown.clear()
	for k: String in was:
		b._cell(k, was[k])


static func _colour(b: Body, apron: String) -> void:
	for m: MeshInstance3D in b.model.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count():
			var was := m.get_active_material(i) as ShaderMaterial
			if was and was.resource_name.begins_with("tint_apron"):
				var own: ShaderMaterial = was.duplicate()
				own.set_shader_parameter("albedo", Color(apron))
				m.set_surface_override_material(i, own)


## May the floor show this of somebody who has not got their name back?
static func in_floor(n: Node) -> bool:
	return n.name.begins_with("apron") or n.name.begins_with("badge")


## For somebody who wears what was handed back over what they have chosen, after the layers have been set.
## where: on which side of the floor they do, Stage.ABOVE or BELOW.
static func make_room(b: Body, have: Array, where: int) -> void:
	for n in b.skeleton.get_children():
		if n.has_meta(UNDER):
			b.skeleton.remove_child(n)
			n.free()
	for n in b.skeleton.get_children():
		if not n.has_meta(MARK):
			continue
		var gone := have.any(func(sp: String) -> bool: return INSTEAD.has(sp) and n.name.begins_with(INSTEAD[sp]))
		var layers: int = n.layers
		if layers & Stage.BOTH:
			layers = layers & ~(Stage.BOTH | Stage.SOMEBODY) | Stage.ABOVE | Stage.BELOW
		# Their hat is a stiff one: the hair goes under it as it would under the driver's cap.
		if "pigeons" in have and n.name.begins_with("look_hair_") and layers & where:
			var flat := n.name.get_slice("_under_", 0) + "_under_driver"
			if n.name != flat and _rail.has(flat):
				var pressed: MeshInstance3D = n.duplicate()
				pressed.name = flat
				pressed.mesh = _rail[flat][0]
				pressed.skin = _rail[flat][1]
				pressed.layers = where
				pressed.set_meta(UNDER, true)
				b.skeleton.add_child(pressed)
				gone = true
		if gone:
			n.layers = layers & ~where


# ------------------------------------------------------------------ colours

static func _rgb(hex: String) -> int:
	var c := Color(hex)
	return c.r8 | c.g8 << 8 | c.b8 << 16


## From every step of the first colour of a kind to the same step of another.
static func _swap(kind: String, to: String) -> Dictionary:
	var runs: Dictionary = list().PAINT[kind]
	var from: String = list().COLOURS[kind][0]
	var out := {}
	if to != from and runs.has(to):
		for i in runs[from].size():
			out[_rgb(runs[from][i])] = _rgb(runs[to][i])
	return out


static func _painted(stuff: ShaderMaterial, swap: Dictionary) -> ShaderMaterial:
	var key := [stuff, swap.hash()]
	if not _stuffs.has(key):
		var own: ShaderMaterial = stuff.duplicate()
		own.set_shader_parameter("albedo_texture", _picture(stuff.get_shader_parameter("albedo_texture"), swap))
		_stuffs[key] = own
	return _stuffs[key]


static func _picture(t: Texture2D, swap: Dictionary) -> Texture2D:
	var key := [t, swap.hash()]
	if _pictures.has(key):
		return _pictures[key]
	var im := t.get_image()
	if im.is_compressed():
		im.decompress()
	im.clear_mipmaps()
	im.convert(Image.FORMAT_RGBA8)
	var px := im.get_data().to_int32_array()
	var last := 0
	var now := 0
	for i in px.size():
		var v := px[i]
		if v != last or i == 0:
			last = v
			var n: int = swap.get(v & 0xffffff, -1)
			now = v if n < 0 else v & ~0xffffff | n
		px[i] = now
	im = Image.create_from_data(im.get_width(), im.get_height(), false, Image.FORMAT_RGBA8, px.to_byte_array())
	im.generate_mipmaps()
	_pictures[key] = ImageTexture.create_from_image(im)
	return _pictures[key]
