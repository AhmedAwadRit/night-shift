extends RefCounted
# Where models come from: assets/models/<group>/<id>.glb, else the browser version's in stand_in/,
# else a plain box and one line in the log. Each file is read once and copied after that.
#
#   Models.get_one("fixtures", "rack")       a new copy, dressed for the house
#   Models.whole("products", "socks")        everything in it as one mesh, for drawing many
#   Models.goods("socks")                    the same for something on sale, which no shadow falls on
#   Models.part(node, "till")                a part by its name, wherever it is in there
#   Models.has("shop", "shell_9x8")          is there one, real or not
#   Models.real("fixtures", "rack")          is it the artists' own

const ROOT := "res://assets/models/"
## How big a box to put where there is nothing: width, height, depth.
const BOXES := {"people": Vector3(0.45, 1.6, 0.35), "creatures": Vector3(0.6, 1.6, 0.6), "fixtures": Vector3(0.86, 0.9, 0.86), "products": Vector3(0.14, 0.2, 0.12)}

## The house's surfaces, and what they are on goods.
const NO_SHADOW := {
	HouseMaterial.PLAIN: preload("res://view/room/goods.gdshader"), HouseMaterial.TWO: preload("res://view/room/goods_two.gdshader"),
	HouseMaterial.CUT: preload("res://view/room/goods_cut.gdshader"), HouseMaterial.CUT_TWO: preload("res://view/room/goods_cut_two.gdshader"),
}

static var _scenes := {}
static var _meshes := {}
## What was asked for and is a stand-in, or is not there at all.
static var stand_ins := {}
static var missing := {}


static func path(group: String, id: String) -> String:
	for p: String in [ROOT + "%s/%s.glb" % [group, id], ROOT + "stand_in/%s/%s.glb" % [group, id]]:
		if Body.there(p):
			return p
	return ""


static func has(group: String, id: String) -> bool:
	return path(group, id) != "" or load("res://view/room/machines.gd").has(group, id)


static func real(group: String, id: String) -> bool:
	return Body.there(ROOT + "%s/%s.glb" % [group, id])


static func get_one(group: String, id: String) -> Node3D:
	var key := group + "/" + id
	if not _scenes.has(key):
		_scenes[key] = _read(group, id)
	var n: Node3D = _scenes[key].instantiate()
	n.name = id.to_pascal_case()
	return n


## All of a model as one mesh, a surface to a material.
static func whole(group: String, id: String) -> Mesh:
	var key := group + "/" + id
	if not _meshes.has(key):
		var n := get_one(group, id)
		_meshes[key] = merge(n)
		n.free()
	return _meshes[key]


## A product as one mesh, wherever it is: on a shelf, in a hand, in the air.
static func goods(id: String) -> Mesh:
	var key := "goods/" + id
	if not _meshes.has(key):
		var m := whole("products", id)
		for i in m.get_surface_count():
			var was := m.surface_get_material(i) as ShaderMaterial
			if was and NO_SHADOW.has(was.shader):
				var own: ShaderMaterial = was.duplicate()
				own.shader = NO_SHADOW[was.shader]
				m.surface_set_material(i, own)
		_meshes[key] = m
	return _meshes[key]


## Everything under a node as one mesh in that node's space.
static func merge(n: Node3D) -> ArrayMesh:
	var tools := {}
	_gather(n, Transform3D(), tools)
	var out := ArrayMesh.new()
	for m: Material in tools:
		tools[m].commit(out)
		out.surface_set_material(out.get_surface_count() - 1, m)
	return out


static func _gather(n: Node, at: Transform3D, tools: Dictionary) -> void:
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m: Material = n.get_active_material(i)
			if not tools.has(m):
				tools[m] = SurfaceTool.new()
			tools[m].append_from(n.mesh, i, at)
	for c in n.get_children():
		if c is Node3D:
			_gather(c, at * c.transform, tools)


static func part(n: Node, id: String) -> Node3D:
	return n.find_child(id, true, false) as Node3D


## Where a part is, seen from the node it hangs under. Neither need be in the tree.
static func within(part_: Node3D, top: Node3D) -> Transform3D:
	var t := Transform3D()
	var n: Node = part_
	while n != top and n is Node3D:
		t = n.transform * t
		n = n.get_parent()
	return t


static func _read(group: String, id: String) -> PackedScene:
	var p := path(group, id)
	var key := group + "/" + id
	if p != "":
		if p.contains("/stand_in/"):
			stand_ins[key] = true
		if not Body.from_disk and ResourceLoader.exists(p):
			return load(p)
		return _pack(Body.scene(p))
	var made: GDScript = load("res://view/room/machines.gd")
	if made.has(group, id):
		return _pack(made.build(group, id))
	missing[key] = true
	push_warning("world: no model for %s, so a box" % key)
	var size: Vector3 = BOXES.get(group, Vector3.ONE * 0.4)
	var box := BoxMesh.new()
	box.size = size
	box.material = HouseMaterial.plain(Color("#8a8f84"))
	var n := Node3D.new()
	var m := MeshInstance3D.new()
	m.mesh = box
	m.position.y = size.y / 2.0
	n.add_child(m)
	return _pack(n)


static func _pack(n: Node) -> PackedScene:
	for c in n.find_children("*", "", true, false):
		c.owner = n
	var out := PackedScene.new()
	if out.pack(n) != OK:
		push_error("world: cannot keep a copy of %s" % n.name)
	n.free()
	return out
