// Shared by every surface in the game. Values that change while playing are set by
// view/stage/stage.gd and live in project.godot under [shader_globals].

global uniform sampler3D ns_gi_r : filter_linear, repeat_disable;
global uniform sampler3D ns_gi_g : filter_linear, repeat_disable;
global uniform sampler3D ns_gi_b : filter_linear, repeat_disable;
global uniform vec3 ns_gi_from;
global uniform vec3 ns_gi_size;
global uniform vec2 ns_room;
global uniform vec3 ns_night;
global uniform float ns_time;
global uniform float ns_lit;       // how much of the shop's light is on, 0 to 1

// The road lies a kerb's height below everything else.
const float ROAD = -0.12;
const float KERB_Z = -3.0;

float ns_ground(vec3 p) { return p.z < KERB_Z ? ROAD : 0.0; }

// The number as it is, rounded, and nothing the graphics card may fold into the next sum. (Time never runs backwards, so
// what is mixed in is always nought, but only we know that.)
vec2 ns_just(vec2 v) { return uintBitsToFloat(floatBitsToUint(v) ^ uvec2(uint(max(-ns_time, 0.0)))); }

// A number from 0 to 1 that belongs to a place. A last digit rounded otherwise makes another number altogether, and Intel's
// graphics cards do round otherwise when left to themselves: the puddle under the sign then ended in the middle of SHIFT.
float ns_hash(vec2 p) {
	p = ns_just(p * vec2(123.34, 456.21));
	p = ns_just(p - floor(p));
	vec2 q = ns_just(p * ns_just(p + 45.32));
	p = ns_just(p + ns_just(vec2(q.x + q.y)));
	float m = ns_just(vec2(p.x * p.y)).x;
	return m - floor(m);
}

float ns_noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(ns_hash(i), ns_hash(i + vec2(1.0, 0.0)), f.x), mix(ns_hash(i + vec2(0.0, 1.0)), ns_hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Ordered 4x4 threshold for a drawn pixel, -0.5 to 0.5.
float ns_bayer(ivec2 p) {
	int ax = p.x & 1, ay = p.y & 1, bx = (p.x >> 1) & 1, by = (p.y >> 1) & 1;
	int v = 4 * ((ax ^ ay) * 2 + ay) + ((bx ^ by) * 2 + by);
	return (float(v) + 0.5) / 16.0 - 0.5;
}

// Light that has bounced: what reaches a surface at p facing n from walls, floor and
// fittings, worked out by view/stage/bounce.gd. Outside the shop, the night.
vec3 ns_bounce(vec3 p, vec3 n) {
	vec3 q = (p + n * 0.16 - ns_gi_from) / ns_gi_size;
	vec4 d = vec4(1.0, n.x, n.y, n.z);
	vec3 e = max(vec3(dot(texture(ns_gi_r, q), d), dot(texture(ns_gi_g, q), d), dot(texture(ns_gi_b, q), d)), 0.0);
	vec3 edge = smoothstep(vec3(0.0), vec3(0.03, 0.001, 0.05), q) * smoothstep(vec3(0.0), vec3(0.03, 0.2, 0.03), 1.0 - q);
	vec3 night = ns_night * (0.7 + 0.3 * n.y);
	return mix(night, e, edge.x * edge.y * edge.z);
}
