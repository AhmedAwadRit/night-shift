shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;
// A whole shop full of water, seen from outside as a block of it. Blood in it is a cloud round one place:
// how red a dot is depends on how near our line of sight comes to that. See reservoir.gd.
#include "res://shaders/common.gdshaderinc"

uniform vec3 blood_at = vec3(0.0);
uniform float blood_r = 0.0;
uniform float now = 0.0;
uniform float top = 1.0;

varying vec3 at;
varying vec3 wn;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = NORMAL;
}

float n3(vec3 p) {
	float z = floor(p.z), f = fract(p.z);
	return mix(ns_noise(p.xy + z * 17.3), ns_noise(p.xy + (z + 1.0) * 17.3), f * f * (3.0 - 2.0 * f));
}

void fragment() {
	vec3 q = floor(at * 32.0) / 32.0;
	vec3 eye = CAMERA_POSITION_WORLD, way = normalize(at - eye);
	float bayer = ns_bayer(ivec2(FRAGCOORD.xy));
	bool lid = wn.y > 0.5;
	vec3 c = mix(vec3(0.010, 0.060, 0.085), vec3(0.030, 0.17, 0.19), clamp(q.y / 2.4, 0.0, 1.0));
	float a = lid ? 0.50 : 0.56;
	// Light that wanders on it.
	vec2 s = lid ? q.xz : vec2(q.x + q.z, q.y);
	float web = abs(ns_noise(s * 3.2 + vec2(now * 0.35, now * 0.22)) - ns_noise(s * 2.7 - vec2(now * 0.27, now * 0.3) + 9.0));
	if (web < 0.035) { c += vec3(0.10, 0.26, 0.26) * (lid ? 1.0 : 0.5); a += 0.14; }
	float edge = lid ? 0.0 : top - at.y;
	if (!lid && edge < 0.05) { c = vec3(0.42, 0.72, 0.70); a = 0.85; }
	if (blood_r > 0.0) {
		vec3 near = eye + way * max(dot(blood_at - eye, way), 0.0);
		near.y = clamp(near.y, 0.0, top);
		float d = length(near - blood_at) / blood_r;
		vec3 w = floor(near * 24.0) / 24.0;
		float smoke = n3(w * 2.6 + vec3(0.0, -now * 0.5, now * 0.3)) * 0.6 + n3(w * 6.0 - vec3(now * 0.2)) * 0.25;
		float red = clamp((1.10 - d) * 1.3 + (smoke - 0.43) * 2.6, 0.0, 1.0);
		float step_ = floor(red * 5.0 + bayer * 0.9 + 0.5) / 5.0;
		c = mix(c, mix(vec3(0.26, 0.012, 0.016), vec3(0.10, 0.002, 0.006), clamp(1.3 - d * 1.4, 0.0, 1.0)), step_);
		a = mix(a, 0.93, step_ * clamp(1.45 - d, 0.42, 1.0));
	}
	ALBEDO = c;
	ALPHA = a;
}
