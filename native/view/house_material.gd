class_name HouseMaterial
# The house look for anything that comes out of Blender. What a material needs is said
# by the end of its name (see TEAM_BRIEF.md), so models carry no engine settings.


static func dress(m: BaseMaterial3D) -> void:
	var tags := m.resource_name.to_lower().split("_")
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
	m.metallic = 0.0
	m.metallic_specular = 0.25
	m.roughness = 0.9
	m.cull_mode = BaseMaterial3D.CULL_BACK
	m.transparency = BaseMaterial3D.TRANSPARENCY_DISABLED
	if "cut" in tags:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		m.alpha_scissor_threshold = 0.5
	if "two" in tags:
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
	if "wet" in tags:
		m.roughness = 0.25
		m.metallic_specular = 0.6
	if "glass" in tags:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.roughness = 0.12
		m.metallic_specular = 0.7
	if "emit" in tags:
		m.emission_enabled = true
		if m.albedo_texture and not m.emission_texture:
			m.emission = Color.BLACK
			m.emission_operator = BaseMaterial3D.EMISSION_OP_ADD
			m.emission_texture = m.albedo_texture
		elif not m.emission_texture:
			m.emission = m.albedo_color
		m.emission_energy_multiplier = 1.0


## Every material under a node, including ones worn as overrides.
static func dress_all(n: Node) -> void:
	if n is MeshInstance3D and n.mesh:
		for i in n.mesh.get_surface_count():
			var m: Material = n.get_active_material(i)
			if m is BaseMaterial3D:
				dress(m)
	for c in n.get_children():
		dress_all(c)
