shader_type spatial;
// The floor. It shows what customers really are, and it shows it better when it is clean,
// wet and lit. The rules in the box are the game's and match sim/grime.gd: the pictures
// may change, those numbers may not. Docs: docs/native/REFLECTION_SYSTEM.md
render_mode world_vertex_coords, ambient_light_disabled, specular_disabled;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/mirror.gdshaderinc"

const int CROWD = 16;
const int THINGS = 40;

uniform sampler2D grime : filter_linear, repeat_disable;
// red: how much of the second colour, green: of the third, blue: lighter or darker, alpha: joint
uniform sampler2D pattern : filter_nearest, repeat_enable;
// Already quietened by Stage.floor_look, so that nobody has to compete with the tiles.
uniform vec3 colour_a = vec3(0.1);
uniform vec3 colour_b = vec3(0.1);
uniform vec3 colour_c = vec3(0.07);
uniform float gloss = 0.7;
uniform float broken = 3.0;       // how far reflections break up when dry, in drawn pixels
uniform float deep = 0.0;         // 1 when the reflection is the whole point of the shot
uniform float ripples = 1.0;
uniform vec2 anchor = vec2(0.0);  // drawn pixels the picture has been slid by
// Which way the mop last went over a place: red and green the direction, blue how lately.
uniform sampler2D swept : filter_linear, repeat_disable;
// x, z, height, half width; and how briskly each is walking.
uniform vec4 who_at[CROWD];
uniform float who_moves[CROWD];
uniform int who_count = 0;
// Footprints of what stands here: x, z, half width, half depth.
uniform vec4 things[THINGS];
uniform int thing_count = 0;

varying vec3 at;

void vertex() { at = VERTEX; }

// Does the sight line, bounced off this point, run into anybody? x: how surely, y: how high.
vec2 somebody(vec3 p, vec3 eye) {
	vec3 v = p - eye;
	float run = length(v.xz), rise = -v.y / run;
	vec2 along = v.xz / run, best = vec2(0.0, 1.2);
	for (int i = 0; i < who_count; i++) {
		vec4 w = who_at[i];
		vec2 to = w.xy - p.xz;
		float s = dot(to, along), high = max(s, 0.0) * rise;
		// A rounded shape a hand wider than they are, not a box.
		vec2 e = vec2(abs(to.x * along.y - to.y * along.x) / (w.w + 0.2), abs(high - w.z * 0.5) / (w.z * 0.5 + 0.2));
		float k = (1.0 - smoothstep(0.62, 1.0, e.x * e.x * e.x + e.y * e.y * e.y * e.y)) * smoothstep(-0.25, 0.0, s);
		if (k > best.x) best = vec2(k, high);
	}
	return best;
}

// Rings spreading from wet feet.
vec2 rings(vec3 p) {
	vec2 o = vec2(0.0);
	for (int i = 0; i < who_count; i++) {
		if (who_moves[i] < 0.02) continue;
		vec2 d = p.xz - who_at[i].xy;
		float r = length(d);
		if (r > 1.1) continue;
		o += d / max(r, 0.05) * sin(r * 26.0 - ns_time * 9.0) * exp(-r * 3.2) * who_moves[i];
	}
	return o;
}

void fragment() {
	vec2 uv = at.xz / ns_room;
	vec3 eye = CAMERA_POSITION_WORLD;
	ivec2 px = ivec2(FRAGCOORD.xy);
	vec2 still = floor(FRAGCOORD.xy) + anchor;    // the same number for the same place, however the picture slides

	// The pattern, averaged over the part of it one drawn pixel covers.
	vec2 t = at.xz / 4.0, tx = dFdx(t), ty = dFdy(t);
	vec4 pat = (textureGrad(pattern, t + tx * 0.125 + ty * 0.375, tx, ty) + textureGrad(pattern, t - tx * 0.375 + ty * 0.125, tx, ty)
		+ textureGrad(pattern, t - tx * 0.125 - ty * 0.375, tx, ty) + textureGrad(pattern, t + tx * 0.375 - ty * 0.125, tx, ty)) * 0.25;
	vec3 own = colour_a * (1.0 - pat.r - pat.g) + colour_b * pat.r + colour_c * pat.g;
	own *= 1.0 + (pat.b - 0.5) * 1.3;
	float joint = pat.a;

	// ---- the rules ----------------------------------------------------------------
	vec2 gr = texture(grime, uv).rg;
	float dirt = gr.r;
	float speck = ns_hash(floor(at.xz * 26.0));
	float mud = smoothstep(0.1, 0.62, dirt + (speck - 0.5) * 0.42 * smoothstep(0.02, 0.2, dirt));
	float clean = 1.0 - smoothstep(0.04, 0.42, dirt);
	float wet = gr.g * clean;
	float k = clean * mix(gloss, max(gloss, 0.93), wet);
	vec2 seen = somebody(at, eye);
	float who = seen.x;
	float mine = 1.0 - k * mix(0.78, 0.985, deep);
	// Where somebody is reflected the floor forgets its own pattern: tiles, joints and all.
	own = mix(own, (colour_a + colour_b) * 0.5 * 0.42, who * clean);
	joint *= 1.0 - who * clean;
	float theirs = k * mix(1.06, 1.18, who);
	// ------------------------------------------------------------------------------

	// Where the picture under the floor is read. Wet stone shows it whole. Dry lino breaks it
	// into strips two pixels tall that have slid sideways, further for what is higher up:
	// you still know who it is, as in a pond with a little wind on it.
	vec2 tile = floor(at.xz);
	float dry = 1.0 - sqrt(wet);
	float strip = floor(still.y * 0.5);
	float slide = (ns_hash(vec2(strip, tile.x * 7.0 + tile.y)) - 0.5) + 0.6 * sin(strip * 0.9 + tile.x * 2.0);
	vec2 off = vec2(slide * broken * dry * (0.25 + 0.75 * smoothstep(0.0, 1.3, seen.y)), 0.0);
	// No tile lies quite level with its neighbour.
	off += (vec2(ns_hash(tile), ns_hash(tile + 9.1)) - 0.5) * 3.0 * (0.35 + 0.65 * dry) * (1.0 - who * 0.7);
	// A film of water is never perfectly still, and feet make rings in it.
	off.x += sin(still.y * 0.33 + ns_time * 1.7) * 0.55 * wet;
	vec2 ring = rings(at) * wet * ripples;
	off += ring * 2.8;
	vec3 r = ns_reflect(px, ivec2(round(off)));
	float lum = dot(r, vec3(0.3, 0.59, 0.11));
	r = max(mix(vec3(lum), r, 1.3), vec3(0.0));

	// Contact: the floor darkens where something heavy stands on it, and along the walls.
	float shade = 1.0;
	for (int i = 0; i < thing_count; i++) {
		vec2 q = abs(at.xz - things[i].xy) - things[i].zw;
		float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
		shade *= 1.0 - 0.6 * exp(-max(d + 0.02, 0.0) * 8.0);
	}
	for (int i = 0; i < who_count; i++) {
		float d = length((at.xz - who_at[i].xy) / vec2(1.0, 0.8)) - who_at[i].w * 0.35;
		shade *= 1.0 - 0.55 * exp(-max(d, 0.0) * 14.0);
	}
	shade *= 1.0 - 0.4 * exp(-at.x * 5.0) - 0.25 * exp(-at.z * 5.0);

	// Dirt is matt. It does not lie on the mirror like paint: it is where there is none.
	float patch_ = smoothstep(0.32, 0.4, mud);
	vec3 mud_colour = own * mix(vec3(0.42, 0.33, 0.22), vec3(0.66, 0.55, 0.4), speck) + vec3(0.012, 0.008, 0.004);
	vec3 paint = own * mine * (1.0 - 0.3 * wet);
	paint = mix(paint, mud_colour, max(mud * 0.55, patch_ * 0.85));

	// Water stands a little proud of the floor: a bright rim one pixel wide, broken here and there.
	float level = gr.g - 0.42 + (ns_noise(at.xz * 5.0) - 0.5) * 0.22;
	float slope = max(fwidth(level), 1e-4);
	float rim = (1.0 - smoothstep(0.35, 1.0, abs(level) / slope)) * clean * smoothstep(0.012, 0.03, slope) * step(0.3, ns_noise(at.xz * 9.0 + 4.0));

	// Where the mop has just been, the film lies in arcs.
	vec4 sw = texture(swept, uv);
	vec2 go = sw.rg * 2.0 - 1.0;
	float u = dot(at.xz, go), v = dot(at.xz, vec2(-go.y, go.x));
	float arc = u * 7.0 + cos(v * 5.5) * 1.1 + ns_noise(vec2(u * 3.0, v * 9.0)) * 0.9;
	float streak = smoothstep(0.62, 0.8, abs(fract(arc) - 0.5) * 2.0) * sw.b * wet;

	// Seen more slantwise, everything shines more.
	float slant = 1.0 - normalize(eye - at).y;
	float lift = 1.0 + (slant - 0.43) * 0.55 + streak * 0.22 - (1.0 - streak) * sw.b * wet * 0.05;
	// A joint is a groove: no mirror in it, until water fills it.
	float gap = joint * (1.0 - 0.7 * wet);

	vec3 up = vec3(0.0, 1.0, 0.0);
	vec3 fill = ns_bounce(at, up);
	ALBEDO = paint * shade;
	EMISSION = paint * shade * fill + r * theirs * lift * (1.0 - gap * 0.6) * mix(1.0, shade, 0.5)
		+ vec3(0.36, 0.56, 0.5) * (rim * 0.34 + streak * 0.035 + dot(ring, ring) * 0.05) * (0.15 + fill * 2.4);
	ROUGHNESS = 1.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
}
