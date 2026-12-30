shader_type spatial;
// The ceiling. Nobody ever looks at it directly: it exists only in the floor.
render_mode world_vertex_coords, unshaded, cull_disabled, shadows_disabled;
#include "res://shaders/common.gdshaderinc"

uniform vec3 paint : source_color = vec3(0.16, 0.34, 0.31);

varying vec3 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 g = at.xz / 0.6, f = fract(g);
	float rail = step(f.x, 0.05) + step(f.y, 0.05);
	float h = ns_hash(floor(g));
	// One tile in twenty is stained, and two are missing. Never brown: seen in the floor, that
	// would look like dirt that no mop can reach.
	float stain = step(0.94, h) * smoothstep(0.62, 0.3, length(f - 0.5 + 0.12 * (ns_noise(at.xz * 7.0) - 0.5)));
	float gone = step(h, 0.018);
	vec3 c = paint * (0.86 + 0.24 * h);
	c *= 1.0 - stain * 0.35;
	c = mix(c, vec3(0.01), gone * (1.0 - min(rail, 1.0)));
	c = mix(c, paint * 1.7, min(rail, 1.0));
	ALBEDO = c * (ns_bounce(at - vec3(0.0, 0.25, 0.0), vec3(0.0, -1.0, 0.0)) * 1.1 + 0.03);
}
