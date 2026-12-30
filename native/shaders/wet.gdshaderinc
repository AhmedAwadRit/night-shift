// Rain lying on the ground outside. For the road and pavement, and for anything flat whose
// material name ends in _puddle. Puddles are whole mirrors and show the truth, like the floor;
// between them lies a thin film in which only lamps, signs and lit windows are strong enough
// to show, drawn out towards us.
#include "res://shaders/mirror.gdshaderinc"

global uniform float ns_rain;

struct Wet { float dull; vec3 shine; float puddle; };

// One drop to a cell, each on its own clock: where its ring pushes, and the moment it lands.
vec3 ns_drop(vec2 p, float n) {
	vec2 g = p * (1.7 + n * 0.9) + n * 7.3, id = floor(g), f = fract(g) - 0.5;
	float ph = ns_hash(id + n), t = fract(ns_time * (0.55 + ph * 0.5) + ph * 7.0);
	vec2 d = f - (vec2(ns_hash(id + 3.1), ns_hash(id + 5.7)) - 0.5) * 0.6;
	float r = length(d);
	return vec3(normalize(d + 1e-4) * exp(-pow((r - t * 0.34) * 26.0, 2.0)) * max(0.0, 1.0 - t * 1.6), step(t, 0.06) * step(r, 0.035));
}

float ns_puddle(vec2 p) {
	return ns_noise(p * 0.55 + 3.7) * 0.66 + ns_noise(p * 1.7) * 0.26 + ns_noise(p * 5.0) * 0.08;
}

Wet ns_wet(vec3 at, ivec2 px, vec3 eye, mat4 view, mat4 proj, vec2 size) {
	Wet w;
	vec2 p = at.xz;
	float soak = clamp(ns_rain * 1.6, 0.0, 1.0);
	float deepness = ns_puddle(p) - mix(0.72, 0.56, soak);
	w.puddle = smoothstep(0.0, 0.012, deepness);
	// The mirror's camera looks through height nought. The road lies lower, so what it shows
	// is found a little further up the picture: by twice the drop, at this distance.
	vec4 a = proj * view * vec4(at, 1.0), b = proj * view * vec4(at.x, at.y * -1.0, at.z, 1.0);
	float down = sign(at.y) * abs(b.y / b.w - a.y / a.w) * 0.5 * size.y;
	vec3 one = ns_drop(p, 0.0), two = ns_drop(p, 1.0);
	vec2 ring = (one.xy + two.xy) * ns_rain;
	vec3 whole = ns_reflect(px, ivec2(round(vec2(ring.x * 4.0, down + ring.y * 3.0)))).rgb;
	// The film: look straight up the picture at five places and keep the brightest.
	float jag = ns_hash(floor(p * 9.0));
	vec3 film = vec3(0.0);
	float best = 0.0;
	for (int i = 0; i < 5; i++) {
		float up = (float(i) + jag) * 13.0;
		vec3 c = ns_reflect(px, ivec2(int(round((jag - 0.5) * 3.0)), int(round(down - up)))).rgb * (1.0 - float(i) * 0.13);
		float l = max(c.r, max(c.g, c.b));
		if (l > best) { best = l; film = c; }
	}
	film *= smoothstep(0.25, 1.1, best);
	float slant = 1.0 - normalize(eye - at).y;
	float rim = smoothstep(-0.012, 0.0, deepness) * (1.0 - smoothstep(0.0, 0.014, deepness));
	w.dull = mix(1.0, mix(0.72, 0.3, w.puddle), soak);
	w.shine = mix(film * 0.42 * (0.55 + 0.6 * jag), whole * 0.82, w.puddle) * (0.7 + 0.6 * slant) * soak;
	w.shine += (length(ring) * 0.028 * w.puddle + (one.z + two.z) * 0.07 * ns_rain + rim * 0.02 * step(0.6, ns_noise(p * 4.0))) * vec3(0.75, 0.95, 1.0) * (0.35 + best);
	return w;
}
