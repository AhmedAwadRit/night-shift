shader_type spatial;
render_mode world_vertex_coords, ambient_light_disabled, cull_back, depth_draw_never;
// Blood on the shop floor. One sheet over all of it, thirty-two dots to a tile, written by blood.gd:
// red is when a dot gets wet, green how much lies there, blue when it is gone again. Time does the
// running, so a pool is written once and spreads by itself. Deep blood is a mirror, and tells the
// truth like the rest of the floor: in red.
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/mirror.gdshaderinc"

uniform sampler2D map : filter_nearest, repeat_disable;
uniform float now = 0.0;          // seconds, in the map's own measure: 255 is SPAN
uniform vec3 thin : source_color = vec3(0.36, 0.035, 0.03);
uniform vec3 thick : source_color = vec3(0.17, 0.006, 0.012);
const float SPAN = 12.75;

varying vec3 at;

void vertex() { at = VERTEX; }

// How much lies here at this moment, 0 to 1.
float lies(ivec2 c, ivec2 s) {
	if (c.x < 0 || c.y < 0 || c.x >= s.x || c.y >= s.y) return 0.0;
	vec3 m = texelFetch(map, c, 0).rgb;
	float on = (now - m.r * SPAN) / 0.3, off = m.b > 0.998 ? 1.0 : (m.b * SPAN - now) / 0.5;
	return m.g * clamp(on, 0.0, 1.0) * clamp(off, 0.0, 1.0);
}

void fragment() {
	ivec2 s = textureSize(map, 0), c = ivec2(floor(at.xz / ns_room * vec2(s)));
	float d = lies(c, s);
	ivec2 px = ivec2(FRAGCOORD.xy);
	float grain = ns_bayer(px);
	// Too little to cover the floor is a stain between whose dots the floor is seen.
	if (d < 0.1 || d < 0.34 && grain + 0.5 > (d - 0.02) * 2.8) discard;
	float deepness = smoothstep(0.3, 0.72, d);
	// It stands up at its edge, and the edge towards the lamps shines.
	float w = lies(c + ivec2(-1, 0), s), n = lies(c + ivec2(0, -1), s), e = lies(c + ivec2(1, 0), s), o = lies(c + ivec2(0, 1), s);
	float edge = step(min(min(w, n), min(e, o)), 0.28) * step(0.34, d);
	float bright = step(min(w, n), 0.28) * step(0.34, d);

	vec3 up = vec3(0.0, 1.0, 0.0);
	vec3 paint = mix(thin, thick, deepness) * (1.0 - 0.35 * edge * (1.0 - bright));
	paint *= 0.9 + 0.25 * ns_noise(at.xz * 9.0);
	float sway = sin(at.z * 21.0 + now * 2.2) * 0.7 * deepness;
	vec3 r = ns_reflect(px, ivec2(round(vec2(sway, 0.0)))).rgb;
	float lum = dot(r, vec3(0.3, 0.59, 0.11));
	ALBEDO = paint;
	EMISSION = paint * ns_bounce(at, up) * 1.1;
	EMISSION += (mix(vec3(lum), r, 0.55) * vec3(0.8, 0.13, 0.12) + vec3(0.5, 0.3, 0.3) * smoothstep(0.55, 1.1, lum)) * deepness * 0.75;
	EMISSION += vec3(0.5, 0.16, 0.15) * bright * (ns_bounce(at, up) + 0.04) * 0.9;
	ALPHA = d < 0.34 ? 0.8 : 1.0;
	ROUGHNESS = 1.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
}

void light() {
	DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR * 0.318;
}
