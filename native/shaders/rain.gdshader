shader_type spatial;
// Falling rain. Every streak is exactly one drawn pixel wide however far away it is, and
// only as bright as the lamp, window or shopfront it happens to fall past.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
#include "res://shaders/common.gdshaderinc"

global uniform float ns_rain;
uniform vec3 lamps[3];
uniform float lamp_level[3];
uniform float bus_x = 4.1;
uniform float bus_lit = 0.0;
uniform float shop_lit = 1.0;

const float TALL = 9.0;

void vertex() {
	vec3 base = MODEL_MATRIX[3].xyz;
	float y = mod(base.y - ns_time * INSTANCE_CUSTOM.y, TALL);
	vec3 low = vec3(base.x + y * 0.05, y, base.z), high = low + vec3(0.05, 1.0, 0.0) * INSTANCE_CUSTOM.z;
	vec4 a = PROJECTION_MATRIX * VIEW_MATRIX * vec4(high, 1.0), b = PROJECTION_MATRIX * VIEW_MATRIX * vec4(low, 1.0);
	vec4 c = mix(a, b, UV.y);
	c.x += (UV.x - 0.5) * 2.0 * c.w / VIEWPORT_SIZE.x;
	vec3 light = ns_night * 1.6 + vec3(0.006, 0.009, 0.011);
	for (int i = 0; i < 3; i++) {
		vec3 d = low - lamps[i];
		float cone = 1.0 - smoothstep(0.75, 1.35, length(d.xz) / max(0.15, -d.y));
		light += vec3(1.0, 0.5, 0.16) * lamp_level[i] * cone * 0.55 / (0.6 + dot(d, d) * 0.16);
	}
	light += vec3(0.62, 0.95, 0.8) * shop_lit * exp(low.z * 0.75) * step(low.y, 2.5) * 0.3 * smoothstep(-0.5, 0.5, low.x) * (1.0 - smoothstep(ns_room.x - 0.5, ns_room.x + 0.5, low.x));
	float along = 1.0 - smoothstep(4.6, 5.8, abs(low.x - bus_x));
	light += vec3(1.0, 0.74, 0.4) * bus_lit * along * exp(-abs(low.z + 3.2) * 1.4) * step(low.y, 2.6) * 0.4;
	COLOR.rgb = light * INSTANCE_CUSTOM.w;
	COLOR.a = step(INSTANCE_CUSTOM.x, ns_rain);
	POSITION = COLOR.a > 0.5 ? c : vec4(2.0, 2.0, 2.0, 1.0);
}

void fragment() {
	ALBEDO = COLOR.rgb * mix(0.35, 1.0, UV.y);
}
