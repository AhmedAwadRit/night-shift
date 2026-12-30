shader_type spatial;
// The floor. It shows what customers really are, and it shows it better when it is clean,
// wet and lit. The rules in the box are the game's and match sim/grime.gd: the pictures
// may change, those numbers may not. Docs: docs/native/REFLECTION_SYSTEM.md
// Painting tiles for it: "The form floor tiles come in", docs/native/LIGHTING_SPECIFICATION.md
render_mode world_vertex_coords, ambient_light_disabled, specular_disabled;
#include "res://shaders/common.gdshaderinc"
#include "res://shaders/mirror.gdshaderinc"

const int CROWD = 16;
const int THINGS = 40;

uniform sampler2D grime : filter_nearest, repeat_disable;
// red: how much of the second colour, green: of the third, blue: lighter or darker,
// alpha: 1 none, 0.5 all joint (never less, see assets/textures/make_floors.py)
uniform sampler2D pattern : filter_nearest, repeat_enable;
// Already quietened by Stage.floor_look, so that nobody has to compete with the tiles.
uniform vec3 colour_a = vec3(0.1);
uniform vec3 colour_b = vec3(0.1);
uniform vec3 colour_c = vec3(0.07);
uniform float gloss = 0.7;
uniform float broken = 3.0;       // how far reflections break up when dry, in drawn pixels
uniform float deep = 0.0;         // 1 when the reflection is the whole point of the shot
uniform float ripples = 1.0;
uniform float things_shine = 0.72;    // how strongly fittings are reflected; lamps and people more
uniform vec2 anchor = vec2(0.0);  // drawn pixels the picture has been slid by
// Which way the mop last went over a place: red and green the direction, blue how lately.
uniform sampler2D swept : filter_linear, repeat_disable;
// x, z (the rest is not used); and how briskly each is walking.
uniform vec4 who_at[CROWD];
uniform float who_moves[CROWD];
uniform int who_count = 0;
// Footprints of what stands here: x, z, half width, half depth.
uniform vec4 things[THINGS];
uniform int thing_count = 0;

// The ceiling tubes: where they hang and how bright each is now.
uniform vec2 tube_at[6];
uniform float tube_level[6];
uniform int tube_count = 0;

varying vec3 at;

void vertex() { at = VERTEX; }

// Light on the floor here, 0 to 1. The rules' own sum: light_at in sim/night.gd.
float light_here(vec2 p) {
	float s = 0.0, n = 0.0;
	for (int i = 0; i < tube_count; i++) {
		float near = max(0.0, 1.0 - length(p - tube_at[i]) / 4.4);
		s += near * tube_level[i];
		n += near;
	}
	return n > 0.0 ? s / n : 1.0;
}

// How much of the floor within a third of a tile of here has somebody reflected in it.
float company(ivec2 px) {
	float n = 0.0;
	for (int i = 0; i < 20; i++) {
		float r = 2.5 + float(i) * 0.95, a = float(i) * 2.399963;
		n += ns_reflect(px, ivec2(round(vec2(cos(a), sin(a) * 0.75) * r))).a * (1.4 - float(i) * 0.04);
	}
	return n / 20.0;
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
	float joint = clamp(2.0 - 2.0 * pat.a, 0.0, 1.0);

	// ---- the rules ----------------------------------------------------------------
	// Read exactly where it is: claws, soles and birds' feet are drawn in it, sixteen dots to
	// a tile, and they are clues.
	vec2 gr = texelFetch(grime, ivec2(clamp(uv, 0.0, 0.9999) * vec2(textureSize(grime, 0))), 0).rg;
	// Only where water runs out, neither wet nor dry, is its edge uneven.
	gr.g = clamp(gr.g + (ns_noise(at.xz * 5.0) * 0.6 + ns_noise(at.xz * 13.0) * 0.4 - 0.5) * 3.2 * gr.g * (1.0 - gr.g), 0.0, 1.0);
	float dirt = gr.r;
	float speck = ns_hash(floor(at.xz * 26.0));
	float mud = smoothstep(0.1, 0.62, dirt + (speck - 0.5) * 0.2 * smoothstep(0.02, 0.2, dirt));
	float clean = 1.0 - smoothstep(0.04, 0.42, dirt);
	float wet = gr.g * clean;
	float k = clean * mix(gloss, max(gloss, 0.93), wet);
	float mine = 1.0 - k * mix(0.78, 0.985, deep);
	// (Between clean and muddy the floor's own paint would come back brighter than either.)
	float dull = mix(mine, 1.0 - k / max(clean, 0.05) * mix(0.78, 0.985, deep), 0.6 * smoothstep(0.12, 0.3, dirt));
	// Where somebody is reflected the floor forgets its own pattern, tiles, joints and all,
	// and goes on forgetting it for a third of a tile around them.
	float lit = light_here(at.xz);
	float near = smoothstep(0.0, 0.42, company(px) * clean) * smoothstep(0.0, 0.4, lit);
	near = floor(near * 4.0 + ns_bayer(ivec2(still)) * 0.9 + 0.5) / 4.0;
	own = mix(own, (colour_a + colour_b) * 0.5 * 0.5, near);
	joint *= 1.0 - near;
	// ------------------------------------------------------------------------------

	// Where the picture under the floor is read. Wet stone shows it whole. Dry lino breaks it
	// into strips two pixels tall that have slid sideways, as in a pond with a little wind on
	// it. People are spared: they stay whole and only their outline is ragged, because who
	// they are is the point of the game.
	vec2 tile = floor(at.xz);
	float dry = 1.0 - sqrt(wet);
	float strip = floor(still.y * 0.5);
	float slide = (ns_hash(vec2(strip, tile.x * 7.0 + tile.y)) - 0.5) + 0.6 * sin(strip * 0.9 + tile.x * 2.0);
	// No tile lies quite level with its neighbour, so what crosses a joint is broken there.
	vec2 tilt = (vec2(ns_hash(tile), ns_hash(tile + 9.1)) - 0.5) * 2.4 * (0.35 + 0.65 * dry);
	// A film of water is never perfectly still, and feet make rings in it.
	vec2 ring = rings(at) * wet * ripples;
	vec2 calm = ring * 2.8;
	vec2 rough = calm + tilt + vec2(slide * broken * dry * 0.8 + sin(still.y * 0.33 + ns_time * 1.7) * 0.55 * wet, 0.0);
	vec4 whole = ns_reflect(px, ivec2(round(calm))), torn = ns_reflect(px, ivec2(round(rough)));
	float who = max(whole.a * torn.a, torn.a * 0.5);
	vec3 r = whole.a * torn.a > 0.5 ? whole.rgb : torn.rgb;
	float lum = dot(r, vec3(0.3, 0.59, 0.11));
	// No light, no reflection of anybody: an ember is left of them.
	float theirs = k * mix(things_shine + 0.34 * smoothstep(0.6, 1.0, lum), 1.18 * (0.03 + 0.97 * lit), who);
	r = max(mix(vec3(lum), r, mix(1.3, 1.12, who)), vec3(0.0));

	// Contact: the floor darkens where something heavy stands on it, and along the walls.
	float shade = 1.0;
	for (int i = 0; i < thing_count; i++) {
		vec2 q = abs(at.xz - things[i].xy) - things[i].zw;
		float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
		shade *= 1.0 - 0.6 * exp(-max(d + 0.02, 0.0) * 8.0);
	}
	// The same round everybody: how wide they really are would tell on a floor too dirty to.
	for (int i = 0; i < who_count; i++) {
		float d = length((at.xz - who_at[i].xy) / vec2(1.0, 0.8)) - 0.11;
		shade *= 1.0 - 0.55 * exp(-max(d, 0.0) * 14.0);
	}
	shade *= 1.0 - 0.4 * exp(-at.x * 5.0) - 0.25 * exp(-at.z * 5.0);

	// Dirt is matt. It does not lie on the mirror like paint: it is where there is none.
	float patch_ = smoothstep(0.32, 0.4, mud);
	vec3 mud_colour = own * mix(vec3(0.5, 0.39, 0.25), vec3(0.74, 0.61, 0.43), speck) + vec3(0.014, 0.009, 0.004);
	vec3 paint = own * dull * (1.0 - 0.3 * wet);
	// Too little to be mud is dust: pale, and only where it is dry.
	paint += own * vec3(0.48, 0.45, 0.38) * smoothstep(0.03, 0.12, dirt) * (1.0 - smoothstep(0.2, 0.4, dirt)) * (1.0 - gr.g);
	paint = mix(paint, mud_colour, max(mud * 0.55, patch_ * 0.85));

	// Where it is drying the film has gone from the high places first: blotches a shade
	// lighter than either the wet or the dry, never a line.
	float damp = smoothstep(0.05, 0.22, gr.g) * (1.0 - smoothstep(0.3, 0.75, gr.g)) * clean;
	paint *= 1.0 + damp * smoothstep(0.4, 0.62, ns_noise(at.xz * 4.5 + 1.0)) * 0.3;

	// Where the mop has just been, the film lies in arcs across its path, a stroke apart.
	vec4 sw = texture(swept, uv);
	float heading = round(atan(sw.r - 0.5, sw.g - 0.5) * 1.2732) / 1.2732;
	vec2 go = vec2(sin(heading), cos(heading));
	float u = dot(at.xz, go), v = dot(at.xz, vec2(-go.y, go.x));
	float arc = u * 2.7 + cos(v * 4.4) * 0.42;
	float stroke = floor(arc), across = abs(fract(arc) - 0.5) * 2.0;
	float fresh = sw.b * wet;
	float ridge = smoothstep(0.88, 0.97, across) * smoothstep(0.5, 0.62, ns_noise(vec2(floor(arc + 0.5) * 5.3, v * 5.0))) * fresh;
	float band = (ns_hash(vec2(stroke, 3.0)) - 0.5) * fresh;

	// Seen more slantwise, everything shines more.
	float slant = 1.0 - normalize(eye - at).y;
	float lift = 1.0 + (slant - 0.43) * 0.55 + band * 0.22 + ridge * 0.3;
	// A joint is a groove: no mirror in it, until water fills it.
	float gap = joint * (1.0 - 0.7 * wet);

	vec3 up = vec3(0.0, 1.0, 0.0);
	vec3 fill = ns_bounce(at, up);
	ALBEDO = paint * shade;
	EMISSION = paint * shade * fill + r * theirs * lift * (1.0 - gap * 0.6) * mix(1.0, shade, 0.5)
		+ vec3(0.36, 0.56, 0.5) * (ridge * 0.12 + dot(ring, ring) * 0.05) * fill * 2.4 * (0.15 + 0.85 * ns_lit);
	ROUGHNESS = 1.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(up, 0.0)).xyz);
}
