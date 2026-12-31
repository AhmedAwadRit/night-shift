shader_type spatial;
render_mode world_vertex_coords, ambient_light_disabled, cull_back, depth_draw_never;
// Ice on the shop floor: a skin that grew outwards from somebody's feet. Clear in the middle,
// because what is reflected there is the point; frost feathers come in from the edge. Cracks
// lie in it at two depths. See view/room/ice.gd.
#include "res://shaders/common.gdshaderinc"

instance uniform float reach = 1.7;    // how far it goes now, in tiles
instance uniform float melt = 0.0;     // 0 hard frozen, 1 nearly water

varying vec3 at;

void vertex() { at = VERTEX; }

// How far inside the edge this is, in tiles. Less than nothing: outside.
float inside(vec2 q, vec2 p) {
	float lobes = (ns_noise(p * 1.7 + 3.0) - 0.5) * 0.62 + (ns_noise(p * 5.3) - 0.5) * 0.2 + (ns_noise(p * 15.0) - 0.5) * 0.06;
	return reach * (0.9 + lobes * 0.55) - length(q);
}

// How far it is to the nearest border between two plates of ice.
float plates(vec2 p) {
	vec2 c = floor(p), f = fract(p), nearest = vec2(0.0);
	float best = 9.0;
	for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
		vec2 g = vec2(float(i), float(j)), o = vec2(ns_hash(c + g), ns_hash(c + g + 17.3)) * 0.8 + 0.1;
		vec2 r = g + o - f;
		float d = dot(r, r);
		if (d < best) { best = d; nearest = r; }
	}
	float edge = 9.0;
	for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
		vec2 g = vec2(float(i), float(j)), o = vec2(ns_hash(c + g), ns_hash(c + g + 17.3)) * 0.8 + 0.1;
		vec2 r = g + o - f, d = r - nearest;
		if (dot(d, d) > 0.0001) edge = min(edge, dot(0.5 * (nearest + r), normalize(d)));
	}
	return edge;
}

void fragment() {
	vec2 p = at.xz, q = p - NODE_POSITION_WORLD.xz;
	float d = inside(q, p);
	if (d < 0.0) discard;
	ivec2 px = ivec2(FRAGCOORD.xy);
	float dot_ = max(length(dFdx(p)), length(dFdy(p)));    // one drawn pixel, in tiles
	float grain = ns_bayer(px);

	// Frost: feathers growing in from the rim, thicker where the edge is near.
	vec2 way = normalize(q + 0.0001);
	float ribs = 1.0 - abs(ns_noise(way * 11.0 + ns_noise(p * 3.0) * 1.2) - 0.5) * 2.0;
	float barbs = 1.0 - abs(ns_noise(p * vec2(12.0, 14.0)) - 0.5) * 2.0;
	float hem = 1.0 - smoothstep(0.0, 0.5 + 0.35 * ns_noise(p * 2.3 + 8.0), d);
	float frost = hem * (0.3 + 0.75 * smoothstep(0.62, 0.98, ribs) + 0.4 * smoothstep(0.7, 1.0, barbs));
	frost = clamp(floor(frost * 4.0 + grain * 0.9 + 0.5) / 4.0, 0.0, 1.0) * (1.0 - 0.7 * melt);

	// Cracks: white on top, and the same ones seen again further down, darker and to one side.
	vec2 bent = p * 1.15 + (vec2(ns_noise(p * 4.0), ns_noise(p * 4.0 + 31.0)) - 0.5) * 0.24;
	float broken = smoothstep(0.4, 0.55, ns_noise(p * 1.9 + 5.0)) * smoothstep(0.05, 0.3, d);
	float top = step(plates(bent), dot_ * 0.62) * broken;
	float low = step(plates(bent + vec2(0.035, 0.06)), dot_ * 0.75) * broken * (1.0 - top);

	// Air that was in the water: strings of bubbles, a pixel or two each.
	vec2 cell = floor(p * 21.0);
	float air = step(0.965, ns_hash(cell)) * smoothstep(0.55, 0.7, ns_noise(p * 2.6 + 12.0)) * step(0.12, d);

	// The rim is a step up from the floor: it catches the light, and melting leaves it wet.
	float rim = step(d, dot_ * 1.3) * (0.45 + 0.4 * ns_noise(p * 9.0));

	vec3 blue = vec3(0.33, 0.56, 0.68), white = vec3(0.8, 0.92, 0.96);
	float pale = max(max(frost, top * 0.8), max(air * 0.7, rim));
	ALBEDO = mix(blue, white, pale);
	ALPHA = clamp(0.15 + 0.62 * frost + 0.45 * top + 0.4 * air + 0.55 * rim, 0.0, 0.85) * (1.0 - 0.35 * melt);
	if (low > 0.5) {
		ALBEDO = vec3(0.05, 0.16, 0.24);
		ALPHA = 0.34;
	}
	vec3 up = vec3(0.0, 1.0, 0.0);
	EMISSION = ALBEDO * ns_bounce(at, up) * 1.15;
	ROUGHNESS = 1.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
}

void light() {
	DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR * 0.318;
}
