shader_type spatial;
render_mode world_vertex_coords, ambient_light_disabled, cull_back;
// A hole in the floor, full of what nobody mopped. Black, as round as spilt water is, and somebody's blood
// turns it red from the middle. See lodger.gd.
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/mirror.gdshaderinc"

uniform vec3 middle = vec3(0.0);
uniform float r = 0.0;            // how wide it is open
uniform float red = 0.0;
uniform float now = 0.0;
uniform float boil = 0.0;

varying vec3 at;

void vertex() { at = VERTEX; }

void fragment() {
	vec2 q = floor((at.xz - middle.xz) * 32.0) / 32.0 + 1.0 / 64.0;
	float a = atan(q.y, q.x), l = length(q);
	float rim = r * (1.0 + 0.09 * sin(a * 3.0 + 1.0) + 0.06 * sin(a * 5.0 + now * 0.7) + 0.04 * sin(a * 11.0 - now));
	if (l > rim) discard;
	float k = l / max(rim, 0.001);
	float wave = sin(l * 34.0 - now * 7.0) * 0.5 + 0.5;
	float bubble = step(0.72, ns_noise(q * 11.0 + vec2(now * 1.3, -now * 0.8))) * boil;
	vec3 deep = mix(vec3(0.004, 0.007, 0.008), vec3(0.16, 0.004, 0.008), red * (1.0 - 0.35 * k));
	vec3 lip = mix(vec3(0.05, 0.065, 0.05), vec3(0.36, 0.03, 0.03), red);
	vec3 c = mix(deep, lip, step(1.0 - 1.6 / (32.0 * max(r, 0.1)), k));
	c += lip * (0.25 * step(0.86, wave) * (1.0 - k) + 0.9 * bubble);
	vec3 up = vec3(0.0, 1.0, 0.0);
	ALBEDO = c;
	ivec2 off = ivec2(int(round(sin(at.z * 19.0 + now * 5.0) * 2.0)), 0);
	EMISSION = c * ns_bounce(at, up) * 1.4 + ns_reflect(ivec2(FRAGCOORD.xy), off).rgb * mix(vec3(0.10, 0.12, 0.11), vec3(0.34, 0.03, 0.03), red) * (1.0 - bubble);
	ROUGHNESS = 1.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
}

void light() {
	DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR * 0.318;
}
