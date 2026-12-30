class_name UiShopStandIn
extends RefCounted
# The browser version's camera, worked out from the pictures behind the gallery, and nights made up to look like them.

const VIEWS := {
	"start": [4.093, 3.838, 8.331], "first": [4.093, 3.838, 8.331], "moth": [3.001, 3.861, 5.414], "busy": [4.678, 4.285, 9.665],
}


class Eye:
	extends RefCounted
	var pos: Vector3
	var f: Vector3
	var r: Vector3
	var u: Vector3
	var px: Vector2
	var k: float

	func _init(size: Vector2, tx: float, tz: float, view: float) -> void:
		var yaw := deg_to_rad(28.0)
		var pitch := deg_to_rad(35.0)
		var d := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
		pos = Vector3(tx, 0.6, tz) + d * (view / 2.0 / tan(deg_to_rad(12.0)))
		f = -d
		r = f.cross(Vector3.UP).normalized()
		u = r.cross(f)
		px = size
		k = size.y / 2.0 / tan(deg_to_rad(12.0))

	func see(p: Vector3) -> Vector2:
		var v := p - pos
		var c := v.dot(f)
		return Vector2(px.x / 2.0 + v.dot(r) * k / c, px.y / 2.0 - v.dot(u) * k / c)

	## The place on the floor behind a pixel.
	func floor_at(q: Vector2) -> Vector2:
		var d := f + r * ((q.x - px.x / 2.0) / k) + u * ((px.y / 2.0 - q.y) / k)
		var p := pos - d * (pos.y / d.y)
		return Vector2(p.x, p.z)


static func eye(plate: String, size: Vector2) -> Eye:
	var v: Array = VIEWS[plate]
	return Eye.new(size, v[0], v[1], v[2])


static func shop_on(night: int) -> Save:
	var s := Shop.new_save(7)
	s.night = night
	s.money = 128.5
	s.taught.append_array(["basics", "late", "empty", "wrong"])
	if night > 4:
		s.up.assign({"room": 2, "basket": 2, "floor": 2, "mop": 1, "deep": 1})
	for sp in Data.SPECIES_IDS:
		if Data.SPECIES[sp].night < night:
			s.met.append(sp)
			s.trust[sp] = 5.0 if Data.SPECIES[sp].night < night - 3 else 2.5
	return s


## The people in a picture, standing where they stand in it. `says` is their words by species: [text, tone].
static func people(n: Night, plate: String, says := {}) -> void:
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/ui/standins/plates/%s.json" % plate))
	var e := eye(plate, Vector2(1920, 1080))
	for d: Dictionary in j.guests:
		var g := Guest.new()
		g.id = int(d.id)
		g.species = d.species
		g.state = d.state
		g.need = d.need
		var at := e.floor_at(Vector2(d.feet[0], d.feet[1]))
		g.x = at.x
		g.z = at.y
		if g.state == "waiting":
			for i in n.dm.spots:
				if absf(Shop.spot_z(i, n.dm) - g.z) < 0.6:
					g.spot = i
		var w: Array = says.get(d.species, [d.says.text, d.says.tone] if d.says else [])
		if w:
			g.says = Guest.Says.new(w[0], w[1])
		n.guests.append(g)
	if j.clerk:
		var c := e.floor_at(Vector2(j.clerk.feet[0], j.clerk.feet[1]))
		n.clerk.x = c.x
		n.clerk.z = c.y
