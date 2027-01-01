extends RefCounted
# Which body a guest gets: whose coat, and which of its faces. Chosen by the guest's own number,
# so that the same night looks the same every time, and never the same twice at the counter if
# there is another face to be had.
#
# Another face of the same customer is a file beside the first:
#   people/moth_2.glb, moth_3.glb …       another model, or
#   people/moth_2.png  (moth_2_light.png)  another painting of the same one
# and the same for what the floor shows, in creatures/. Until there are three of a kind the ones
# there are differ a little in height and in how worn the cloth is.
# Strangers are people/person_1, person_2 … as many as there are.
# Who has given their coat away comes in what they had on under it: see AFTER.

const Models := preload("res://view/room/models.gd")
const ROOT := "res://assets/models/"

## What the coat is made of, for when it comes off: cloth, and collar or whatever else is on it.
const CLOTH := {
	"moth": ["#4c572f", "#c9bd97"], "reservoir": ["#2f4c5a", "#6f98a6"], "beetroot": ["#5a3b2c", "#8d7350"], "pigeons": ["#4c515c", "#7d8592"],
	"frost": ["#7f8b97", "#c4ced6"], "statue": ["#63675f", "#8f938b"], "fossil": ["#8a7049", "#b89a63"], "signal": ["#26344a", "#c4642c"],
	"fossil_shirt": ["#b9b3a2", "#6b4630"],
	"sleeper": ["#a9855a", "#c6d4dc"], "vampire": ["#3a2638", "#ecefe8"], "wax": ["#26362f", "#e9d6a4"], "backwards": ["#a24a33", "#a07a3a"],
	"tailor": ["#4b4460", "#efc733"], "windup": ["#b32c34", "#d9a93a"],
}
## Those the floor shows in some other way than by another body in the same place:
## nothing at all, the same person the right way round, the same person in bed.
const ODD := {"vampire": "nothing", "backwards": "turned", "sleeper": "bed"}
## What somebody comes in once they have handed their own coat back.
const AFTER := {"fossil": "fossil_shirt"}
## Who can be gone as, in felt and foam: people/costume_<species>. Whoever has nothing made for them yet
## comes as one of these instead.
const SUITS: Array[String] = ["moth", "reservoir", "beetroot", "pigeons"]
const SIZES := [1.0, 0.955, 1.04, 0.98, 1.025]
const WEAR := [Color(1, 1, 1), Color(0.86, 0.9, 0.94), Color(1.06, 0.98, 0.88)]

static var _counts := {}
static var _paints := {}


class Look:
	## What they are dressed as: the species, or what AFTER says.
	var kind := ""
	## people/<id>, and creatures/<id> or nothing for somebody who is what they look like.
	var coat := ""
	var truth := ""
	## Another painting for either of them: [picture, its own light or null], or nothing.
	var coat_paint: Array = []
	var truth_paint: Array = []
	var size := 1.0
	var tint := Color.WHITE
	## One of ODD, or "dressed_up", or nothing.
	var odd := ""
	## people/<id> inside the costume.
	var wearer := ""
	## Tells it from the others of its kind on the scene.
	var face := 0


## `found`: whose things have been handed back already.
static func of(g: Guest, there: Array[int], found: Array = []) -> Look:
	var l := Look.new()
	l.kind = AFTER.get(g.species, "") if g.species in found else ""
	if not l.kind or not Models.real("people", l.kind):
		l.kind = g.species
	var n := posmod(g.seed, 997)
	if g.folk:
		var b: Dictionary = Folk.book().FOLK[g.folk]
		l.face = 100 + g.seed
		l.coat = b.coat if Models.real("people", b.get("coat", "")) else "person_%d" % (n % strangers() + 1)
		l.truth = b.truth if Models.real("creatures", b.truth) else ""
		return l
	if g.species == "person":
		l.face = _other(n, strangers(), there)
		l.coat = "person_%d" % (l.face + 1)
		l.size = SIZES[(n / 8) % SIZES.size()]
		if g.costume:
			l.odd = "dressed_up"
			l.wearer = l.coat
			l.coat = suit(g.costume, n)
			l.size = 1.0
		return l
	var kinds := maxi(3, faces("people", g.species))
	l.face = _other(n, kinds, there)
	l.coat = _file("people", l.kind, l.face)
	l.coat_paint = _paint("people", l.kind, l.face)
	l.odd = ODD.get(g.species, "")
	if l.odd:
		# Two of a kind are enough: these are not in a pattern of eight, and a few sizes do the rest.
		l.size = SIZES[l.face % SIZES.size()] if l.odd != "turned" else 1.0
		return l
	l.truth = _file("creatures", g.species, l.face)
	l.truth_paint = _paint("creatures", g.species, l.face)
	if l.face > 0 and l.coat == l.kind and l.coat_paint.is_empty():
		l.size = SIZES[l.face % SIZES.size()]
		l.tint = WEAR[l.face % WEAR.size()]
	return l


## The first one from here on that nobody else has got.
static func _other(n: int, of_: int, there: Array[int]) -> int:
	for i in of_:
		if not (n + i) % of_ in there:
			return (n + i) % of_
	return n % of_


static func suit(species: String, n := 0) -> String:
	var id := "costume_" + species
	return id if Models.real("people", id) else "costume_" + SUITS[n % SUITS.size()]


static func strangers() -> int:
	if not _counts.has("person"):
		var n := 0
		while Models.has("people", "person_%d" % (n + 1)):
			n += 1
		_counts["person"] = maxi(1, n)
	return _counts["person"]


## How many different ones of this there are.
static func faces(group: String, id: String) -> int:
	var key := group + "/" + id
	if not _counts.has(key):
		var n := 1
		while Models.real(group, "%s_%d" % [id, n + 1]) or Body.there("%s%s/%s_%d.png" % [ROOT, group, id, n + 1]):
			n += 1
		_counts[key] = n
	return _counts[key]


static func _file(group: String, id: String, face: int) -> String:
	var other := "%s_%d" % [id, face + 1]
	return other if face > 0 and Models.real(group, other) else id


static func _paint(group: String, id: String, face: int) -> Array:
	if face == 0:
		return []
	var p := "%s%s/%s_%d.png" % [ROOT, group, id, face + 1]
	if not _paints.has(p):
		_paints[p] = [_picture(p), _picture(p.replace(".png", "_light.png"))] if Body.there(p) else []
	return _paints[p]


static func _picture(p: String) -> Texture2D:
	if not Body.there(p):
		return null
	if not Body.from_disk and ResourceLoader.exists(p):
		return load(p)
	var im := Image.load_from_file(ProjectSettings.globalize_path(p))
	im.generate_mipmaps()
	return ImageTexture.create_from_image(im)


## Another painting of a thing that is not a body.
static func repaint(n: Node3D, group: String, id: String, face: int) -> void:
	_over(n, _paint(group, id, face), Color.WHITE)


## Paint a body over. Eyes and mouths keep their own sheets.
static func dress(b: Body, paint: Array, tint: Color) -> void:
	_over(b.model, paint, tint)


static func _over(n: Node3D, paint: Array, tint: Color) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if tint != Color.WHITE:
			m.set_instance_shader_parameter("tint", tint)
		if paint.is_empty() or not m.mesh:
			continue
		for i in m.mesh.get_surface_count():
			var was := m.get_active_material(i) as ShaderMaterial
			if not was or was.resource_name.begins_with("eyes") or was.resource_name.begins_with("mouth"):
				continue
			var key := [was, paint[0]]
			if not _paints.has(key):
				var now: ShaderMaterial = was.duplicate()
				now.set_shader_parameter("albedo_texture", paint[0])
				if was.get_shader_parameter("emission_texture"):
					now.set_shader_parameter("emission_texture", paint[1] if paint[1] else paint[0])
				_paints[key] = now
			m.set_surface_override_material(i, _paints[key])


## The same for somebody with a story.
static func files_of(who: String) -> PackedStringArray:
	var out := PackedStringArray()
	var b: Dictionary = Folk.book().FOLK[who]
	for m: Array in [["people", b.get("coat", "")], ["creatures", b.truth]]:
		if m[1] and Models.real(m[0], m[1]):
			out.append(Models.path(m[0], m[1]))
	return out


## Every model this kind of guest may come in, for reading them beforehand.
static func files(species: String) -> PackedStringArray:
	var out := PackedStringArray()
	if species == "person":
		for i in strangers():
			out.append(Models.path("people", "person_%d" % (i + 1)))
		return out
	if ODD.get(species, "") == "bed":
		out.append(Models.path("creatures", "bed"))
	for group: String in ["people", "creatures"]:
		if group == "creatures" and ODD.has(species):
			break
		out.append(Models.path(group, species))
		for i in range(1, faces(group, species)):
			if Models.real(group, "%s_%d" % [species, i + 1]):
				out.append(Models.path(group, "%s_%d" % [species, i + 1]))
	if AFTER.has(species) and Models.real("people", AFTER[species]):
		for i in faces("people", AFTER[species]):
			out.append(Models.path("people", _file("people", AFTER[species], i)))
	return out
