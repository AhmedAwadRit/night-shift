shader_type spatial;
// Pavement, kerb and road in the rain, with puddles that read the same mirror as the floor.
// Outside tells the truth too, to anybody who looks down.
render_mode world_vertex_coords, ambient_light_disabled, specular_disabled;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/wet.gdshaderinc"

varying vec3 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 p = at.xz;
	float road = 1.0 - step(KERB_Z, p.y), kerb = step(KERB_Z, p.y) * (1.0 - step(KERB_Z + 0.28, p.y));
	// Small paving setts in waves near the shop, asphalt on the road.
	vec2 sp = p * 5.0;
	sp.x += sin(p.y * 2.4) * 0.6;
	vec2 sf = fract(sp);
	float joint = step(0.12, sf.x) * step(0.12, sf.y), sett = ns_hash(floor(sp));
	vec3 pave = mix(vec3(0.085, 0.1, 0.1), vec3(0.125, 0.14, 0.135), sett) * mix(0.62, 1.0, joint);
	pave *= mix(1.0, 0.72, step(0.5, fract((p.y + sin(p.x * 1.55) * 0.42) * 0.62)) * step(p.y, -0.2));
	vec3 tar = vec3(0.036, 0.042, 0.05) * (0.8 + 0.4 * ns_hash(floor(p * 16.0)));
	float line = step(abs(p.y + 3.35), 0.06) + step(abs(p.y + 6.75), 0.05) * step(0.45, fract(p.x * 0.3));
	line *= step(0.3, ns_noise(p * 5.0));
	tar = mix(tar, vec3(0.42, 0.3, 0.06), clamp(line, 0.0, 1.0) * 0.7);
	vec3 paint = mix(mix(pave, tar, road), vec3(0.17, 0.18, 0.17), kerb);
	Wet w = ns_wet(at, ivec2(FRAGCOORD.xy), CAMERA_POSITION_WORLD, VIEW_MATRIX, PROJECTION_MATRIX, VIEWPORT_SIZE);
	ALBEDO = paint * w.dull;
	EMISSION = ALBEDO * ns_bounce(at, vec3(0.0, 1.0, 0.0)) + w.shine;
	ROUGHNESS = 1.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
}
