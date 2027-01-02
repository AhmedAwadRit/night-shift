extends Node3D
# Boxes standing about the shop and the one in the clerk's arms, each with its goods showing over the edge and as many
# of them as there are. They come from the rules (Night.boxes, Clerk.box); nothing in here decides anything.

const Models := preload("res://view/room/models.gd")
const HIGH := 0.236
## Where five stand in a crate: two rows, and the ones from the trolley on top.
const PLACES: Array[Vector3] = [Vector3(-0.15, 0.03, 0.06), Vector3(0.0, 0.03, 0.06), Vector3(0.15, 0.03, 0.06), Vector3(-0.08, 0.03, -0.07), Vector3(0.08, 0.03, -0.07)]
## Something laid down by the clerk is first let go of.
const LANDS := 0.36

var _there: Dictionary[GoodsBox, Node3D] = {}
var _since: Dictionary[GoodsBox, float] = {}
var _in_arms: Node3D


func _init() -> void:
	name = "Boxes"


func show_all(boxes: Array[GoodsBox], dt: float, fresh := false) -> void:
	for b: GoodsBox in _there.keys():
		if not boxes.has(b):
			_there[b].queue_free()
			_there.erase(b)
			_since.erase(b)
	for b in boxes:
		if not _there.has(b):
			var n := Models.get_one("fixtures", "crate")
			add_child(n)
			var brought := Delivery.by_door(b)
			n.rotation.y = turned(b.level) if brought else [0.12, -0.16, 0.07][b.level % 3]
			_there[b] = n
			_since[b] = LANDS if fresh or brought else 0.0
		var q := _there[b]
		_since[b] = minf(LANDS, _since[b] + dt)
		q.visible = _since[b] >= LANDS
		q.position = Vector3(b.x, b.level * HIGH, b.z)
		fill(q, b.id, b.n)


## How the driver leaves them.
static func turned(level: int) -> float:
	return [0.05, -0.07, 0.03][level % 3]


func clear() -> void:
	for b: GoodsBox in _there:
		_there[b].queue_free()
	_there.clear()
	_since.clear()


## So many of these in this crate instead of what the artist put there.
static func fill(crate: Node3D, id: String, n: int) -> void:
	var key := "%s %d" % [id, n]
	if crate.get_meta("holds", "") == key:
		return
	var was: String = str(crate.get_meta("holds", "")).get_slice(" ", 0)
	crate.set_meta("holds", key)
	var usual := Models.part(crate, "crate_goods")
	if usual:
		usual.visible = id == "" and n > 0
	var goods := crate.get_node_or_null("ours") as Node3D
	if goods and was != id:
		crate.remove_child(goods)
		goods.queue_free()
		goods = null
	if not goods and id:
		goods = Node3D.new()
		goods.name = "ours"
		crate.add_child(goods)
		for p in PLACES:
			var g := Models.get_one("products", id)
			g.position = p
			g.rotation.y = p.x * 2.0 + p.z * 5.0
			goods.add_child(g)
	if goods:
		for i in goods.get_child_count():
			goods.get_child(i).visible = i < n
