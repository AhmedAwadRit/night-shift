class_name HouseMaterial
# The house look for anything that comes out of Blender. What a material needs is said
# by the end of its name (see TEAM_BRIEF.md), so models carry no engine settings.
# One ending is not in the brief: _puddle, for ground outside that the rain falls on. It
# gets the puddles, which tell the truth like the floor does.
#
# Every surface in the game is drawn by shaders/house.gdshaderinc. To change one while
# playing, set these on the material, or the last three on a single copy of the model:
#
#   material.set_shader_parameter("albedo_texture", texture)    also: albedo, emission_energy
#   instance.set_instance_shader_parameter("tint", Color)       multiplies the paint
#   instance.set_instance_shader_parameter("glow", 0.0 to 1.0)  anything that shines, on or off
#   instance.set_instance_shader_parameter("lift", 0.0 to 1.0)  picked out under the pointer

const PLAIN := preload("res://shaders/house.gdshader")
const TWO := preload("res://shaders/house_two.gdshader")
const CUT := preload("res://shaders/house_cut.gdshader")
const CUT_TWO := preload("res://shaders/house_cut_two.gdshader")
const PUDDLE := preload("res://shaders/house_puddle.gdshader")
const GLASS := preload("res://shaders/house_glass.gdshader")
const GLASS_TWO := preload("res://shaders/house_glass_two.gdshader")


## The house version of a material as it came from a file.
static func dress(m: BaseMaterial3D) -> ShaderMaterial:
	var tags := m.resource_name.to_lower().split("_")
	var two := "two" in tags
	var out := ShaderMaterial.new()
	out.resource_name = m.resource_name
	if "glass" in tags:
		out.shader = GLASS_TWO if two else GLASS
		out.render_priority = 1
	elif "cut" in tags:
		out.shader = CUT_TWO if two else CUT
	elif "puddle" in tags:
		out.shader = PUDDLE
	else:
		out.shader = TWO if two else PLAIN
	out.set_shader_parameter("albedo", m.albedo_color)
	if m.albedo_texture:
		out.set_shader_parameter("albedo_texture", sharp(m.albedo_texture))
	out.set_shader_parameter("vertex_colour", m.vertex_color_use_as_albedo)
	out.set_shader_parameter("shine", 0.75 if "wet" in tags else 0.9 if "glass" in tags else 0.06)
	if "emit" in tags:
		var e := m.emission if m.emission != Color.BLACK else m.albedo_color
		out.set_shader_parameter("emission", Color(1, 1, 1) if m.albedo_texture else Color(e, 1.0))
		out.set_shader_parameter("emission_texture", sharp(m.emission_texture if m.emission_texture else m.albedo_texture) if m.emission_texture or m.albedo_texture else null)
		out.set_shader_parameter("emission_energy", maxf(1.0, m.emission_energy_multiplier))
	return out


## A plain painted surface, for things made in code.
static func plain(colour: Color) -> ShaderMaterial:
	var out := ShaderMaterial.new()
	out.shader = PLAIN
	out.set_shader_parameter("albedo", colour)
	return out


## Pictures loaded straight from a .glb come without smaller copies of themselves, and
## crawl when far away. Give them some.
static func sharp(t: Texture2D) -> Texture2D:
	if t is ImageTexture and not t.get_image().has_mipmaps():
		var im: Image = t.get_image()
		if im.is_compressed():
			im.decompress()
		im.generate_mipmaps()
		return ImageTexture.create_from_image(im)
	return t


## Every material under a node, including ones worn as overrides. Whatever hangs on a
## skeleton is somebody, and is marked so: the floor treats their reflection with care.
static func dress_all(n: Node, done := {}, body := false) -> void:
	body = body or n is Skeleton3D
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m: Material = n.get_active_material(i)
			if m is BaseMaterial3D:
				if not done.has(m):
					done[m] = dress(m)
					if body or n.skin:
						done[m].set_shader_parameter("body", 1.0)
				if n.get_surface_override_material(i):
					n.set_surface_override_material(i, done[m])
				else:
					n.mesh.surface_set_material(i, done[m])
	for c in n.get_children():
		dress_all(c, done, body)
