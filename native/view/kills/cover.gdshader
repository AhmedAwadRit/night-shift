shader_type spatial;
render_mode world_vertex_coords, ambient_light_disabled, cull_back;
// Something that lies over somebody or something else: a second skin, drawn once more on top of it.
// frost grows up from the feet, wax runs down from the top, thread is wound round, blood is where it was
// hit from one place, and a glow is inside. Set as material_overlay, see KillScene.cover().
#include "res://shaders/common.gdshaderinc"

uniform int kind = 0;             // 0 frost, 1 blood, 2 wax, 3 thread, 4 glow, 5 wet, 6 marble, 7 snow (a bad picture), 8 pale
uniform float amount = 0.0;       // 0 nothing yet, 1 all over
uniform vec3 from = vec3(0.0);    // blood and glow: where it comes from. the others: where the feet are
uniform float reach = 1.7;        // and how far it gets, or how tall they are
uniform vec3 colour : source_color = vec3(0.8, 0.9, 0.96);
uniform vec3 second : source_color = vec3(0.45, 0.66, 0.8);
uniform float grow = 0.004;
uniform float body = 0.0;
uniform float now = 0.0;          // snow: what moves it
uniform float red = 0.0;          // marble: how far it has run down from `from`. wax and thread: how much has soaked through
uniform mat4 space = mat4(1.0);   // from the world into whatever it is on, so that it goes along with it

varying vec3 wn;

void vertex() {
	VERTEX.y = max(VERTEX.y, ns_ground(VERTEX));
	wn = NORMAL;
	VERTEX += NORMAL * grow * (kind == 2 || kind == 3 ? 0.25 + 0.75 * amount : 1.0);
}

float n3(vec3 p) {
	float z = floor(p.z), f = fract(p.z);
	return mix(ns_noise(p.xy + z * 17.3), ns_noise(p.xy + (z + 1.0) * 17.3), f * f * (3.0 - 2.0 * f));
}

void fragment() {
	vec3 at = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 mine = (space * vec4(at, 1.0)).xyz;
	vec3 dots = floor(mine * 40.0) / 40.0;
	float h = (dots.y - from.y) / reach;
	vec3 c = colour, glow = vec3(0.0);
	float wet = 0.1;
	vec3 n = normalize(wn), m = normalize(mat3(space) * n);
	if (kind == 0) {
		float feather = n3(dots * vec3(9.0, 5.0, 9.0)) * 0.3 + n3(dots * vec3(26.0, 9.0, 26.0)) * 0.12;
		float k = amount * 1.3 - h - feather;
		if (k < 0.0) discard;
		float rime = n3(dots * 15.0);
		c = mix(second, colour, clamp(step(0.45, rime) * 0.6 + 0.4 + 0.5 * n.y - 0.5 * step(k, 0.03), 0.0, 1.0));
		glow = c * 0.1;
		wet = 0.5;
	} else if (kind == 1) {
		vec3 d = dots - from;
		float l = length(d);
		float much = amount * (1.0 - smoothstep(0.1, 1.0, l / reach)) * smoothstep(-0.35, 0.3, dot(-normalize(d), m));
		// Spots, and what runs down from them.
		float spot = n3(dots * 17.0) * 0.62 + n3(dots * 41.0) * 0.38;
		float run = n3(dots * vec3(33.0, 4.5, 33.0)) * (1.0 - abs(m.y));
		if (max(spot, run * 0.96) < 1.0 - much * 0.62) discard;
		c = mix(second, colour, step(0.5, n3(dots * 30.0)));
		wet = 0.85;
	} else if (kind == 2) {
		float way = atan(mine.x - from.x, mine.z - from.z);
		float run = ns_noise(vec2(way * 5.0, 3.0)) * 0.34 + ns_noise(vec2(way * 13.0, 9.0)) * 0.14;
		float k = amount * 1.5 - (1.0 - h) - run;
		if (k < 0.0) discard;
		c = mix(second, colour, clamp(0.55 + 0.45 * n.y + 0.3 * step(k, 0.035), 0.0, 1.0));
		glow = c * 0.07;
		wet = 0.6;
		// What is underneath finds its way out, low down first.
		float out_ = ns_noise(vec2(way * 6.0 + 1.0, dots.y * 2.0)) * 0.7 + ns_noise(vec2(way * 17.0, 5.0)) * 0.3;
		if (red > 0.0 && out_ > 0.56 && h < red * (out_ - 0.35) * 2.6) { c = mix(vec3(0.16, 0.008, 0.012), vec3(0.34, 0.02, 0.02), step(0.66, out_)); glow = vec3(0.0); wet = 0.8; }
	} else if (kind == 3) {
		float way = atan(mine.x - from.x, mine.z - from.z) / 6.2832;
		float turn_ = h * 11.0 + way;
		if (floor(turn_) + fract(turn_) * 0.2 > amount * 12.0) discard;
		float line = fract(h * 46.0 + way * 2.0 + ns_noise(dots.xy * 7.0) * 0.5), other = fract(h * 38.0 - way * 3.0);
		c = mix(second, colour, step(0.3, line) * (0.55 + 0.45 * step(0.25, other)));
		if (red > 0.0 && n3(dots * vec3(11.0, 6.0, 11.0)) * 0.7 + n3(dots * 31.0) * 0.3 < red * (0.25 + 0.75 * clamp(h, 0.0, 1.0))) c *= vec3(0.52, 0.035, 0.045);
		glow = c * 0.05;
	} else if (kind == 4) {
		float l = length(mine - from) / reach;
		float k = amount * (1.0 - smoothstep(0.1, 1.0, l)) * (0.72 + 0.28 * n3(dots * 9.0));
		// Brightest where we look straight into it, and between its dots whatever it shines through.
		float face = abs(dot(n, normalize(CAMERA_POSITION_WORLD - at)));
		k *= 0.45 + 0.55 * face;
		if (k < 0.12 + (ns_bayer(ivec2(FRAGCOORD.xy)) + 0.5) * 0.62) discard;
		c = second;
		glow = mix(second, colour, smoothstep(0.35, 0.9, k)) * (0.35 + 0.75 * k);
	} else if (kind == 6) {
		if (amount < 0.5) discard;
		vec3 q = floor(mine * 64.0) / 64.0;
		float big = n3(q * vec3(8.0, 5.0, 8.0)), vein = abs(n3(q * vec3(5.0, 8.0, 6.0) + 7.0) - 0.5);
		c = mix(second, colour, clamp(0.35 + 0.9 * (big - 0.35) + 0.35 * n.y, 0.0, 1.0));
		if (vein < 0.022) c *= 0.62;
		float way = atan(mine.x - from.x, mine.z - from.z);
		float run = ns_noise(vec2(way * 4.0 + 3.0, 1.0)) * 0.75 + ns_noise(vec2(way * 11.0, 5.0)) * 0.35;
		float d = from.y - q.y;
		if (red > 0.0 && d > -0.02 && d < red * run * reach && (run > 0.52 || d < 0.07 * red)) { c = vec3(0.30, 0.018, 0.02); wet = 0.7; }
		else wet = 0.35;
		glow = c * 0.05;
	} else if (kind == 7) {
		float line = floor(at.y * 48.0);
		float h1 = ns_hash(vec2(line, floor(now * 15.0))), h2 = ns_hash(vec2(floor(FRAGCOORD.x / 2.0) + line * 3.0, floor(now * 15.0) + line));
		if (h1 > amount * 0.75) discard;
		if (h2 > 0.62) discard;
		c = vec3(0.05);
		glow = mix(vec3(h2 * 1.5), mix(colour, second, step(0.5, h1 / max(amount * 0.75, 0.01))), 0.35);
	} else if (kind == 8) {
		// The colour goes out of them, from where it is drawn. Their face stays: this lies over it in dots.
		float k = min(amount * 1.5 - length(mine - from) / reach - n3(dots * 7.0) * 0.25, 0.60);
		if (k < ns_bayer(ivec2(FRAGCOORD.xy)) + 0.5) discard;
		c = mix(second, colour, clamp(0.5 + 0.5 * n.y, 0.0, 1.0));
		wet = 0.05;
	} else {
		if (n3(dots * 9.0) > amount * 1.2) discard;
		wet = 0.95;
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = c;
	EMISSION = c * ns_bounce(at, n) + glow;
	ROUGHNESS = 1.0 - wet;
	if (body > 0.5 && CAMERA_POSITION_WORLD.y < 0.0) {
		ALBEDO = -max(ALBEDO, vec3(0.001));
		EMISSION = -EMISSION - 0.002;
	}
}

void light() {
	float d = clamp(dot(NORMAL, LIGHT) * 0.86 + 0.14, 0.0, 1.0), sign_ = ALBEDO.r < 0.0 ? -1.0 : 1.0;
	DIFFUSE_LIGHT += d * ATTENUATION * LIGHT_COLOR * 0.318;
	vec3 h = normalize(LIGHT + VIEW);
	float s = 1.0 - ROUGHNESS;
	SPECULAR_LIGHT += pow(max(dot(NORMAL, h), 0.0), 8.0 + s * 90.0) * s * ATTENUATION * LIGHT_COLOR * 0.4 * sign_;
}
