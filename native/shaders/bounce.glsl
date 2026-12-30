#[compute]
#version 450
// Light that has bounced. A grid of points fills the shop and the pavement in front of it.
// From each, lines go out in every direction, meet boxes (walls, counter, fittings), and ask
// how much light falls there from each lamp. What comes back is kept per lamp, so that
// turning one off, flickering it or changing its colour later costs next to nothing.
layout(local_size_x = 64) in;

// Four vectors a box: low corner + how much gets through it, high corner + 0, paint colour + 0,
// glow colour + 0. A wire rack is a box that lets most of the light through.
layout(set = 0, binding = 0, std430) restrict readonly buffer Boxes { vec4 box[]; };
// Three vectors a lamp: place + half length, reach + falloff + where it is counted +
// strength, cosine of half its cone + how the cone fades.
layout(set = 0, binding = 1, std430) restrict readonly buffer Lamps { vec4 lamp[]; };
// Twelve numbers a point and source: for red, green, blue the even part and its lean.
layout(set = 0, binding = 2, std430) restrict buffer Store { float store[]; };

layout(push_constant, std430) uniform P {
	ivec4 dim;    // points across, up, deep; which pass this is
	vec4 from;    // first point, spacing
	ivec4 n;      // boxes, lamps, rays a pass, sources
	vec4 room;    // width, depth, share of the new pass, ceiling height
	vec4 rays;    // rays in all passes together, passes
} p;

const int TUBES = 6;
const int GLOW = 6;
const int NIGHT = 7;
const int DAWN = 8;
const int BUS = 9;
const int SOURCES = 10;

struct Hit { float t; vec3 n; vec3 paint; vec3 glow; bool sky; };

vec2 slab(vec3 o, vec3 inv, vec3 lo, vec3 hi) {
	vec3 a = (lo - o) * inv, b = (hi - o) * inv;
	vec3 s = min(a, b), l = max(a, b);
	return vec2(max(max(s.x, s.y), s.z), min(min(l.x, l.y), l.z));
}

Hit trace(vec3 o, vec3 d, float luck) {
	Hit h;
	h.t = 60.0;
	h.sky = true;
	h.glow = vec3(0.0);
	h.paint = vec3(0.0);
	h.n = vec3(0.0, 1.0, 0.0);
	vec3 inv = 1.0 / (d + vec3(equal(d, vec3(0.0))) * 1e-6);
	if (d.y < 0.0) {
		h.t = -o.y / d.y;
		h.sky = false;
		vec3 q = o + d * h.t;
		bool inside = q.x > 0.0 && q.z > 0.0 && q.x < p.room.x && q.z < p.room.y;
		h.paint = inside ? vec3(0.36, 0.38, 0.32) : vec3(0.1, 0.11, 0.12);
	}
	for (int i = 0; i < p.n.x; i++) {
		vec2 s = slab(o, inv, box[i * 4].xyz, box[i * 4 + 1].xyz);
		if (s.x < s.y && s.x > 0.001 && s.x < h.t && fract(luck + float(i) * 0.7548777) >= box[i * 4].w) {
			h.t = s.x;
			h.sky = false;
			vec3 q = o + d * s.x;
			vec3 m = (box[i * 4].xyz + box[i * 4 + 1].xyz) * 0.5, e = (box[i * 4 + 1].xyz - box[i * 4].xyz) * 0.5;
			vec3 k = (q - m) / e, a = abs(k);
			h.n = a.x > a.y && a.x > a.z ? vec3(sign(k.x), 0.0, 0.0) : a.y > a.z ? vec3(0.0, sign(k.y), 0.0) : vec3(0.0, 0.0, sign(k.z));
			h.paint = box[i * 4 + 2].rgb;
			h.glow = box[i * 4 + 3].rgb;
		}
	}
	return h;
}

// How much of what sets out from a arrives at b.
float clear(vec3 a, vec3 b) {
	float left = 1.0;
	vec3 d = b - a;
	vec3 inv = 1.0 / (d + vec3(equal(d, vec3(0.0))) * 1e-6);
	for (int i = 0; i < p.n.x; i++) {
		vec2 s = slab(a, inv, box[i * 4].xyz, box[i * 4 + 1].xyz);
		if (s.x < s.y && s.y > 0.001 && s.x < 0.995 && s.x > -0.001) left *= box[i * 4].w;
		if (left < 0.01) return 0.0;
	}
	return left;
}

// How much of a lamp falls on a point, by the same sum the engine does for the lamp itself:
// light leaves it downwards, thins with distance and stops at its reach.
float falls(vec3 at, vec3 n, int i, float along) {
	vec4 l = lamp[i * 3], k = lamp[i * 3 + 1], m = lamp[i * 3 + 2];
	vec3 to = l.xyz + vec3(along * l.w, 0.0, 0.0) - at;
	float dist = length(to);
	if (dist > k.x || k.w <= 0.0) return 0.0;
	vec3 w = to / dist;
	float facing = max(dot(n, w), 0.0);
	if (facing <= 0.0 || w.y <= m.x) return 0.0;
	float r = dist / k.x;
	r *= r; r *= r;
	r = max(1.0 - r, 0.0);
	float cone = 1.0 - pow(max(1e-4, (1.0 - w.y) / (1.0 - m.x)), m.y);
	float e = r * r * pow(dist, -k.y) * facing * cone * k.w;
	return e < 0.0005 ? 0.0 : e * clear(at + n * 0.01, l.xyz + vec3(along * l.w, -0.02, 0.0));
}

int place(ivec3 c, int s) { return ((c.z * p.dim.y + c.y) * p.dim.x + c.x) * SOURCES * 12 + s * 12; }

void main() {
	ivec3 dim = p.dim.xyz;
	int i = int(gl_GlobalInvocationID.x);
	if (i >= dim.x * dim.y * dim.z) return;
	ivec3 c = ivec3(i % dim.x, (i / dim.x) % dim.y, i / (dim.x * dim.y));
	vec3 o = p.from.xyz + vec3(c) * p.from.w;
	o.y = max(o.y, 0.03);
	// A point inside something solid moves to its nearest way out.
	for (int j = 0; j < p.n.x; j++) {
		vec3 lo = box[j * 4].xyz, hi = box[j * 4 + 1].xyz;
		if (box[j * 4].w < 0.3 && all(greaterThan(o, lo)) && all(lessThan(o, hi))) {
			vec3 a = o - lo, b = hi - o;
			float m = min(min(min(a.x, b.x), min(a.z, b.z)), b.y);
			if (m == b.y) o.y = hi.y + 0.03;
			else if (m == a.x) o.x = lo.x - 0.03;
			else if (m == b.x) o.x = hi.x + 0.03;
			else if (m == a.z) o.z = lo.z - 0.03;
			else o.z = hi.z + 0.03;
		}
	}
	vec3 even[SOURCES];
	mat3 lean[SOURCES];
	for (int s = 0; s < SOURCES; s++) { even[s] = vec3(0.0); lean[s] = mat3(0.0); }
	for (int r = 0; r < p.n.z; r++) {
		// Directions lie on a spiral over the sphere. Each pass takes every so-manieth of
		// them, so that one pass alone already looks everywhere.
		int order = r * int(p.rays.y) + p.dim.w % int(p.rays.y);
		float up = 1.0 - 2.0 * (float(order) + 0.5) / p.rays.x;
		float turn = float(order) * 2.39996322973;
		float level = sqrt(max(0.0, 1.0 - up * up));
		vec3 d = vec3(cos(turn) * level, up, sin(turn) * level);
		Hit h = trace(o, d, fract(float(order) * 0.61803399 + float(i) * 0.5698403));
		vec3 rad[SOURCES];
		for (int s = 0; s < SOURCES; s++) rad[s] = vec3(0.0);
		if (h.sky) {
			rad[NIGHT] = vec3(0.10, 0.16, 0.20) * (0.35 + 0.65 * max(d.y, 0.0));
			rad[DAWN] = mix(vec3(1.0, 0.62, 0.36), vec3(0.5, 0.62, 0.8), smoothstep(0.0, 0.7, d.y)) * (d.z < 0.0 ? 1.0 : 0.35);
		} else {
			vec3 q = o + d * h.t + h.n * 0.004;
			float along = fract(float(order) * 0.754877666) * 2.0 - 1.0;
			for (int l = 0; l < p.n.y; l++) {
				float e = falls(q, h.n, l, along);
				if (e <= 0.0) continue;
				int into = int(lamp[l * 3 + 1].z);
				if (into < TUBES) rad[into] += h.paint * e;
				else rad[NIGHT] += h.paint * e * vec3(1.0, 0.52, 0.16);
			}
			rad[GLOW] += h.glow;
			// What had already bounced onto the thing it met.
			ivec3 v = clamp(ivec3(round((q + h.n * p.from.w * 0.5 - p.from.xyz) / p.from.w)), ivec3(0), dim - 1);
			vec4 nn = vec4(1.0, h.n);
			for (int s = 0; s < SOURCES; s++) {
				int a = place(v, s);
				rad[s] += h.paint * max(vec3(
					dot(nn, vec4(store[a], store[a + 1], store[a + 2], store[a + 3])),
					dot(nn, vec4(store[a + 4], store[a + 5], store[a + 6], store[a + 7])),
					dot(nn, vec4(store[a + 8], store[a + 9], store[a + 10], store[a + 11]))), 0.0);
			}
		}
		// The bus, when it stands at the stop: a long row of lit windows.
		if (d.z < 0.0) {
			float t = (-3.3 - o.z) / d.z;
			vec3 q = o + d * t;
			if (t > 0.0 && t < h.t && q.y > 1.2 && q.y < 2.3 && q.x > -1.0 && q.x < 9.4) rad[BUS] += vec3(1.0, 0.72, 0.36) * 1.6;
		}
		for (int s = 0; s < SOURCES; s++) {
			even[s] += rad[s];
			lean[s] += outerProduct(d * 2.0, rad[s]);
		}
	}
	float w = p.room.z, f = 1.0 / float(p.n.z);
	for (int s = 0; s < SOURCES; s++) {
		int a = place(c, s);
		for (int k = 0; k < 3; k++) {
			store[a + k * 4] = mix(store[a + k * 4], even[s][k] * f, w);
			for (int j = 0; j < 3; j++) store[a + k * 4 + 1 + j] = mix(store[a + k * 4 + 1 + j], lean[s][k][j] * f, w);
		}
	}
}
