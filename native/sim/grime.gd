class_name Grime
extends RefCounted
## The floor, as a fine grid of dirt and water.

const CELLS := 16
## Where the edge of the mop starts to miss, as a share of its radius.
const _RIM := 0.72

var tw: int
var td: int
var w: int
var h: int
## Two bytes per cell, dirt then wet, in the layout the floor shader reads directly.
## Water dries a few tiles at a time, so a tile here can be a fifth of a second behind.
## wet_at() always knows the truth, and settle() brings the lot up to date.
var data := PackedByteArray()
## With the rule of the same name (Rules.dirt): what walks over the floor leaves prints on it, faint ones and never
## darker than so much, instead of adding mud for as long as people come.
var light := false
## Of what one print was in the browser version, and as dark as prints on top of prints can get.
const _FAINT := {"shoe": 0.5, "dust": 0.6, "soil": 0.75, "birds": 0.6, "plinth": 0.6, "claw": 0.6, "pads": 0.6}
const _DARKEST := {"shoe": 96, "dust": 100, "soil": 190, "birds": 110, "plinth": 110, "claw": 110, "pads": 110}
## Set whenever the picture needs uploading again.
var changed := true
var _drain := 0.0
## How much has dried off since the start, how much of that each tile has had taken off, and
## the wettest any cell in each tile can be. A dry tile costs nothing.
var _dried := 0
var _had := PackedInt32Array()
var _wettest := PackedByteArray()
var _next := 0
## Footprints ready to press down, left and right of each kind.
static var _prints: Dictionary[String, Array] = {}
var _fades: Dictionary[Array, PackedInt32Array] = {}


func _init(tw_: int, td_: int) -> void:
	tw = tw_
	td = td_
	w = tw * CELLS
	h = td * CELLS
	data.resize(w * h * 2)
	_had.resize(tw * td)
	_wettest.resize(tw * td)


## One footprint. Muddy feet add dirt; wet feet rinse it off and leave a shine. `damp` is water on ordinary shoes, 0..1.
func stamp(kind: String, x: float, z: float, heading: float, left: bool, mud: float, damp := 0.0) -> void:
	if x < -0.5 or z < -0.5 or x > tw + 0.5 or z > td + 0.5:
		return
	if not _prints.has(kind):
		_prints[kind] = [_print_of(kind, false), _print_of(kind, true)]
	var m: PackedByteArray = _prints[kind][int(left)]
	var mh := Data.MASKS[kind].size()
	var mw := m.size() / mh
	var s := JsMath.sin(heading)
	var c := JsMath.cos(heading)
	var side := Data.GAIT[kind].side * (1.0 if left else -1.0)
	var px := (x + c * side) * CELLS
	var pz := (z - s * side) * CELLS
	# Only the cells the turned print can reach.
	var ex := (absf(c) * mw + absf(s) * mh) / 2.0 + 0.001
	var ez := (absf(s) * mw + absf(c) * mh) / 2.0 + 0.001
	var x0 := maxi(0, ceili(px - ex - 0.5))
	var x1 := mini(w - 1, floori(px + ex - 0.5))
	var z0 := maxi(0, ceili(pz - ez - 0.5))
	var z1 := mini(h - 1, floori(pz + ez - 0.5))
	var wet := kind == "wet" or kind == "frost"
	if wet:
		_soak(x0, z0, x1, z1, 235)
	var add := mud * (90.0 if kind == "dust" else 190.0 if kind == "soil" else 150.0)
	var most := 238.0
	if light and not wet:
		add *= _FAINT[kind]
		most = _DARKEST[kind]
	var water := int(damp * 235.0)
	if water:
		_soak(x0, z0, x1, z1, water)
	for gz in range(z0, z1 + 1):
		var dz := gz + 0.5 - pz
		var zs := dz * s
		var zc := dz * c
		for gx in range(x0, x1 + 1):
			var dx := gx + 0.5 - px
			# Heading 0 walks toward +z.
			var u := floori(dx * c - zs + mw / 2.0)
			var v := floori(mh / 2.0 - (dx * s + zc))
			if u < 0 or v < 0 or u >= mw or v >= mh or not m[v * mw + u]:
				continue
			var k := (gz * w + gx) * 2
			if wet:
				data[k] = int(data[k] * 0.4 + mud * 26.0)
				data[k + 1] = maxi(data[k + 1], 235)
			else:
				# In the browser version something splashed darker than a print can get is a print darker.
				if not light or data[k] < most:
					data[k] = int(minf(most, data[k] + add))
				if data[k + 1] < water:
					data[k + 1] = water
	changed = true


static func _print_of(kind: String, left: bool) -> PackedByteArray:
	var m := PackedByteArray()
	for row: String in Data.MASKS[kind]:
		for ch in (row if left else row.reverse()):
			m.append(int(ch == "#"))
	return m


## Mop a round patch. Returns roughly how many tiles' worth of dirt came up.
func mop(x: float, z: float, r: float, dt: float, shine := 1.0) -> float:
	var cx := x * CELLS
	var cz := z * CELLS
	var cr := r * CELLS
	var x0 := maxi(0, floori(cx - cr))
	var x1 := mini(w - 1, ceili(cx + cr))
	var z0 := maxi(0, floori(cz - cr))
	var z1 := mini(h - 1, ceili(cz + cr))
	_soak(x0, z0, x1, z1, 255)
	var k := 1.0 - JsMath.exp(-dt * 11.0)
	var keep := 1.0 - k
	var wet := int(255.0 * shine)
	# Most of the patch is plainly inside the rim or plainly out of reach. Only what is
	# left needs its distance worked out properly.
	var inside := cr * cr * (_RIM * _RIM - 1e-9)
	var reach := cr * cr * (1.0 + 1e-9)
	var up := 0
	for j in range(z0, z1 + 1):
		var dz := absf(j + 0.5 - cz)
		var zz := dz * dz
		if zz > reach:
			continue
		var half := sqrt(reach - zz)
		var i0 := maxi(x0, ceili(cx - 0.5 - half))
		var i1 := mini(x1, floori(cx - 0.5 + half))
		# Nothing inside, unless this row crosses it.
		var in0 := i1 + 1
		var in1 := i1
		if zz < inside:
			half = sqrt(inside - zz)
			var a := maxi(x0, ceili(cx - 0.5 - half))
			var b := mini(x1, floori(cx - 0.5 + half))
			if a <= b:
				in0 = a
				in1 = b
		var row := j * w
		for at in range((row + in0) * 2, (row + in1 + 1) * 2, 2):
			var was := data[at]
			if was:
				var left := int(was * keep)
				up += was - left
				data[at] = left
			if data[at + 1] < wet:
				data[at + 1] = wet
		var i := i0
		while i <= i1:
			if i == in0:
				i = in1 + 1
				continue
			var at := (row + i) * 2
			var was := data[at]
			if not was and data[at + 1] >= wet:
				i += 1
				continue
			var dx := absf(i + 0.5 - cx)
			var q := dx / dz if dx < dz else dz / dx
			var d := sqrt(1.0 + q * q) * (dz if dx < dz else dx) / cr
			if d <= 1.0:
				var t := maxf(0.0, (d - _RIM) / (1.0 - _RIM))
				var e := 1.0 - t * t * (3.0 - 2.0 * t)
				if was:
					var left := int(was * (1.0 - k * e))
					up += was - left
					data[at] = left
				var v := int(255.0 * e * shine)
				if data[at + 1] < v:
					data[at + 1] = v
			i += 1
	changed = true
	return up / 255.0 / (CELLS * CELLS)


## Something lands on the floor: soil, water, crumbs.
func splash(x: float, z: float, r: float, dirt: float, wet: float, rng: Rng) -> void:
	var cx := x * CELLS
	var cz := z * CELLS
	var cr := r * CELLS
	var x0 := maxi(0, floori(cx - cr))
	var x1 := mini(w - 1, ceili(cx + cr))
	var z0 := maxi(0, floori(cz - cr))
	var z1 := mini(h - 1, ceili(cz + cr))
	if wet > 0.0:
		_soak(x0, z0, x1, z1, 255)
	var reach := cr * cr * (1.0 + 1e-9)
	var most := dirt * 255.0
	var wets := wet * 255.0
	for j in range(z0, z1 + 1):
		var dz := absf(j + 0.5 - cz)
		if dz * dz > reach:
			continue
		var half := sqrt(reach - dz * dz)
		var i0 := maxi(x0, ceili(cx - 0.5 - half))
		var i1 := mini(x1, floori(cx - 0.5 + half))
		for i in range(i0, i1 + 1):
			var d := JsMath.hypot(i + 0.5 - cx, dz) / cr
			if d > 1.0:
				continue
			var at := (j * w + i) * 2
			var e := (1.0 - d * d) * (0.55 + rng.next() * 0.9)
			if dirt > 0.0:
				data[at] = int(minf(240.0, data[at] + most * e))
			elif dirt < 0.0:
				data[at] = int(maxf(0.0, data[at] + most * e))
			if wet > 0.0 and e > 0.25:
				data[at + 1] = maxi(data[at + 1], int(minf(255.0, wets * (0.6 + e * 0.5))))
	changed = true


## Slow fade of dirt in a circle, for drying fans. Working out the circle takes a few
## milliseconds, so do that beforehand with expect_fade().
func fade(x: float, z: float, r: float, amount: float) -> void:
	expect_fade(x, z, r, amount)
	var runs := _fades[[x, z, r, amount]]
	for n in range(0, runs.size(), 3):
		var at := runs[n]
		var to := runs[n + 1]
		var less := runs[n + 2]
		# Four at a time, as in _settle(), and whatever is left over by itself.
		var lots := less * 0x0001000100010001
		while at + 8 <= to:
			var v := data.decode_s64(at)
			var dirt := v & 0x00FF00FF00FF00FF
			if dirt:
				dirt = (dirt | 0x0100010001000100) - lots
				data.encode_s64(at, (v & ~0x00FF00FF00FF00FF) | (dirt & (((dirt >> 8) & 0x0001000100010001) * 255)))
			at += 8
		while at < to:
			var v := data[at]
			if v:
				data[at] = v - less if v > less else 0
			at += 2
	changed = true


func expect_fade(x: float, z: float, r: float, amount: float) -> void:
	var key := [x, z, r, amount]
	if not _fades.has(key):
		_fades[key] = _fade_of(x, z, r, amount)


## A fan never moves and always takes the same off each cell, so that is worked out once:
## runs of cells as from, to, how much.
func _fade_of(x: float, z: float, r: float, amount: float) -> PackedInt32Array:
	var out := PackedInt32Array()
	var cx := x * CELLS
	var cz := z * CELLS
	var cr := r * CELLS
	for j in range(maxi(0, floori(cz - cr)), mini(h - 1, ceili(cz + cr)) + 1):
		for i in range(maxi(0, floori(cx - cr)), mini(w - 1, ceili(cx + cr)) + 1):
			var d := JsMath.hypot(i + 0.5 - cx, j + 0.5 - cz) / cr
			if d > 1.0:
				continue
			# The browser stored v minus this in a byte, which drops the fraction.
			var less := ceili(maxf(1.0, amount * 255.0 * (1.0 - d * 0.6)))
			var at := (j * w + i) * 2
			if out and out[-2] == at and out[-1] == less:
				out[-2] = at + 2
			else:
				out.append_array([at, at + 2, less])
	return out


func dry(dt: float, seconds: float) -> void:
	var step := dt * 255.0 / seconds
	_drain += step
	var n := floori(_drain)
	if n >= 3:
		_drain -= n
		_dried += n
		changed = true
	# Round the whole floor about once for every time some dries off.
	for i in ceili(_had.size() * step / 3.0):
		_next = (_next + 1) % _had.size()
		_settle(_next)


## Dry everything that is due, for whoever needs the whole floor exactly right this moment.
func settle() -> void:
	for t in _had.size():
		_settle(t)


func _settle(t: int) -> void:
	var n := _dried - _had[t]
	if not n:
		return
	_had[t] = _dried
	var most := _wettest[t]
	if not most:
		return
	_wettest[t] = maxi(0, most - n)
	# Four cells at a time: their wet bytes spread out with room between them, one more bit set
	# above each so that nothing borrows from its neighbour, and those that lose it have dried.
	n = mini(n, 256) * 0x0001000100010001
	var row := (t / tw * w + t % tw) * CELLS * 2
	for j in CELLS:
		for i in range(row, row + CELLS * 2, 8):
			var v := data.decode_s64(i)
			var wet := (v >> 8) & 0x00FF00FF00FF00FF
			if wet:
				wet = (wet | 0x0100010001000100) - n
				data.encode_s64(i, (v & 0x00FF00FF00FF00FF) | ((wet & (((wet >> 8) & 0x0001000100010001) * 255)) << 8))
		row += w * 2


## Bring a patch up to date before water goes on it.
func _soak(x0: int, z0: int, x1: int, z1: int, most: int) -> void:
	for tz in range(z0 / CELLS, z1 / CELLS + 1):
		for tx in range(x0 / CELLS, x1 / CELLS + 1):
			var t := tz * tw + tx
			_settle(t)
			_wettest[t] = maxi(_wettest[t], most)


func dirt_at(x: float, z: float) -> float:
	var i := floori(x * CELLS)
	var j := floori(z * CELLS)
	if i < 0 or j < 0 or i >= w or j >= h:
		return 0.0
	return data[(j * w + i) * 2] / 255.0


func wet_at(x: float, z: float) -> float:
	var i := floori(x * CELLS)
	var j := floori(z * CELLS)
	if i < 0 or j < 0 or i >= w or j >= h:
		return 0.0
	return maxi(0, data[(j * w + i) * 2 + 1] - _dried + _had[j / CELLS * tw + i / CELLS]) / 255.0


## Average dirt in a circle, 0..1.
func dirt_near(x: float, z: float, r: float) -> float:
	var s := 0.0
	for a in range(-2, 3):
		var i := floori((x + (a / 2.0) * r) * CELLS)
		if i < 0 or i >= w:
			continue
		for b in range(-2, 3):
			var j := floori((z + (b / 2.0) * r) * CELLS)
			if j >= 0 and j < h:
				s += data[(j * w + i) * 2] / 255.0
	return s / 25


## How well the floor shows whoever is standing on it here. Matches the shader.
func clarity_at(x: float, z: float, gloss: float) -> float:
	var t := maxf(0.0, minf(1.0, (dirt_at(x, z) - 0.04) / (0.42 - 0.04)))
	var clean := 1.0 - t * t * (3.0 - 2.0 * t)
	return clean * (gloss + (0.93 - gloss) * wet_at(x, z) * clean)


## Share of walkable floor that is properly clean. is_open takes a tile, x then z.
func clean_share(is_open: Callable) -> float:
	var ok := 0
	var n := 0
	for tz in td:
		for tx in tw:
			if not is_open.call(tx, tz):
				continue
			# Every third cell each way, counted from the second.
			for j in range(tz * CELLS + posmod(1 - tz * CELLS, 3), (tz + 1) * CELLS, 3):
				for i in range(tx * CELLS + posmod(1 - tx * CELLS, 3), (tx + 1) * CELLS, 3):
					n += 1
					ok += int(data[(j * w + i) * 2] < 46)
	return float(ok) / n if n else 1.0


## How the day shift leaves the place: a day of ordinary shoes. targets and door are [x, z].
func day_traffic(rng: Rng, amount: float, targets: Array[PackedFloat64Array], door: PackedFloat64Array) -> void:
	var most := 255.0 * amount
	var across := PackedFloat64Array()
	for i in w:
		across.append(JsMath.sin(float(i) / CELLS * 1.1 + 2.0) * 1.4)
	# The generator is written out here, being asked for a number for every cell of the floor.
	var seed_ := rng.s
	var at := 0
	for j in h:
		var z := float(j) / CELLS
		var down := JsMath.sin(z * 1.3) * 1.7
		var dz := (z - door[1]) * 0.8
		var zz := dz * dz
		var zb := z * 2.3
		for i in w:
			var x := float(i) / CELLS
			seed_ = (seed_ + Rng.STEP) & 0xFFFFFFFF
			var r := ((seed_ ^ (seed_ >> 15)) * (1 | seed_)) & 0xFFFFFFFF
			r = ((r + (r ^ (r >> 7)) * (61 | r)) & 0xFFFFFFFF) ^ r
			var luck := 0.75 + ((r ^ (r >> 14)) / 4294967296.0) * 0.5
			var near := 0.0
			var dx := x - door[0]
			if zz + dx * dx < 16.0001:
				near = 0.3 * maxf(0.0, 1.0 - JsMath.hypot(dx, dz) / 4.0)
			# Godot's own sine is a hair different from the browser's but far quicker, and a hair
			# only matters where the byte is about to turn over.
			var v := most * (0.1 + 0.34 * (0.5 + 0.25 * sin(x * 1.9 + down) + 0.25 * sin(zb + across[i])) + near) * luck
			if absf(v - roundf(v)) < 1e-6:
				v = most * (0.1 + 0.34 * (0.5 + 0.25 * JsMath.sin(x * 1.9 + down) + 0.25 * JsMath.sin(zb + across[i])) + near) * luck
			data[at] = int(v) if v < 150.0 else 150
			at += 2
	rng.s = seed_
	for k in int(JsMath.round(26.0 * amount)):
		var to: PackedFloat64Array = rng.pick(targets)
		var back := rng.chance(0.5)
		var ax := to[0] if back else door[0] + rng.range(-0.5, 0.5)
		var az := to[1] if back else door[1]
		var bx := door[0] + rng.range(-0.5, 0.5) if back else to[0]
		var bz := door[1] if back else to[1]
		var far := JsMath.hypot(bx - ax, bz - az)
		var heading := JsMath.atan2(bx - ax, bz - az)
		var s := 0.0
		var left := true
		while s < far:
			var f := s / far
			stamp("shoe", ax + (bx - ax) * f, az + (bz - az) * f, heading, left, amount * rng.range(0.35, 0.8))
			left = not left
			s += 0.44
	changed = true
