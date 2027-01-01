shader_type spatial;
// Drawn over everything solid, once, before glass and rain: a dark line round what stands
// in front of something else, a light one along edges that would catch it, and shade
// gathered in corners. One drawn pixel wide, always.
render_mode unshaded, blend_mul, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, fog_disabled;

uniform sampler2D depths : hint_depth_texture, filter_nearest, repeat_disable;
#if CURRENT_RENDERER == RENDERER_FORWARD_PLUS
uniform sampler2D normals : hint_normal_roughness_texture, filter_nearest, repeat_disable;
#endif
uniform float outline = 0.5;
uniform float edge = 0.35;
uniform float shade = 0.75;

void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0); }

float away(ivec2 p, mat4 inv, ivec2 s) {
	p = clamp(p, ivec2(0), s - 1);
	vec3 ndc = vec3((vec2(p) + 0.5) / vec2(s) * 2.0 - 1.0, texelFetch(depths, p, 0).r);
	vec4 v = inv * vec4(ndc, 1.0);
	return -v.z / v.w;
}
vec3 place(ivec2 p, mat4 inv, ivec2 s) {
	p = clamp(p, ivec2(0), s - 1);
	vec3 ndc = vec3((vec2(p) + 0.5) / vec2(s) * 2.0 - 1.0, texelFetch(depths, p, 0).r);
	vec4 v = inv * vec4(ndc, 1.0);
	return v.xyz / v.w;
}
#if CURRENT_RENDERER == RENDERER_FORWARD_PLUS
vec3 facing(ivec2 p, mat4 inv, ivec2 s) { return normalize(texelFetch(normals, clamp(p, ivec2(0), s - 1), 0).xyz * 2.0 - 1.0); }
#else
// Godot's plain way of drawing (older Macs, game/mac_start.gd) keeps no such picture, so which way a face looks is
// worked out from how far away its neighbours are: of the two on each side, the one that is more likely on it.
vec3 facing(ivec2 p, mat4 inv, ivec2 s) {
	p = clamp(p, ivec2(1), s - 2);
	vec3 c = place(p, inv, s);
	vec3 r = place(p + ivec2(1, 0), inv, s) - c, l = c - place(p - ivec2(1, 0), inv, s);
	vec3 d = place(p + ivec2(0, 1), inv, s) - c, u = c - place(p - ivec2(0, 1), inv, s);
	vec3 n = cross(abs(u.z) < abs(d.z) ? u : d, abs(l.z) < abs(r.z) ? l : r);
	return n.z < 0.0 ? -normalize(n) : normalize(n + vec3(0.0, 0.0, 1e-9));
}
#endif

void fragment() {
	ivec2 p = ivec2(FRAGCOORD.xy), s = textureSize(depths, 0);
	vec3 here = place(p, INV_PROJECTION_MATRIX, s);
	vec3 n = facing(p, INV_PROJECTION_MATRIX, s);
	const ivec2 side[4] = ivec2[4](ivec2(1, 0), ivec2(-1, 0), ivec2(0, 1), ivec2(0, -1));
	float line = 0.0, light = 0.0;
	for (int i = 0; i < 4; i++) {
		vec3 q = place(p + side[i], INV_PROJECTION_MATRIX, s);
		// Somebody stands in front of this pixel: it is the first one behind them.
		line = max(line, smoothstep(0.16, 0.42, here.z * -1.0 + q.z));
		vec3 m = facing(p + side[i], INV_PROJECTION_MATRIX, s);
		vec3 d = q - here;
		// Two faces turning away from each other, close together, make an edge that shines.
		if (abs(d.z) < 0.12) light = max(light, step(0.35, 1.0 - dot(n, m)) * step(0.004, dot(d, m - n) / max(length(d), 1e-4)));
	}
	float dark = 0.0;
	if (shade > 0.0) {
		// Sixteen looks around, near and far, the same for every pixel: no pattern in the shade.
		for (int i = 0; i < 16; i++) {
			float a = (float(i) + (i < 8 ? 0.0 : 0.5)) * 0.7854, r = i < 8 ? 3.4 : 9.0;
			vec3 q = place(p + ivec2(round(vec2(cos(a), sin(a)) * r)), INV_PROJECTION_MATRIX, s) - here;
			float len = length(q);
			dark += clamp(dot(q, n) / max(len, 1e-4) - 0.2, 0.0, 1.0) * (1.0 - smoothstep(0.08, 0.34, len)) * (i < 8 ? 1.2 : 0.8);
		}
		dark = clamp(dark / 16.0 * 2.0, 0.0, 1.0) * shade;
	}
	vec3 k = mix(vec3(1.0), vec3(0.34, 0.44, 0.46), dark);
	k *= mix(1.0, outline, line);
	k *= 1.0 + edge * light * (1.0 - line);
	ALBEDO = k;
}
