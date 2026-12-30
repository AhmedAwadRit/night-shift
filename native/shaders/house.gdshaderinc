// The house surface: painted colour, lit by the tubes, filled by what bounces.
// Included by the house*.gdshader files, which only choose how it is drawn.
#include "res://shaders/common.gdshaderinc"
#ifdef HOUSE_PUDDLE
#include "res://shaders/wet.gdshaderinc"
#endif
#ifdef HOUSE_GLASS
global uniform float ns_rain;

// Rain on the shopfront. Drops one or two pixels big that sit, let go and run, in steps
// ten times a second. Only on upright glass in the wall towards the road.
float drops(vec3 p, vec3 n) {
	if (abs(n.z) < 0.7 || p.z > 0.12 || p.z < -0.5 || ns_rain < 0.02) return 0.0;
	float beat = floor(ns_time * 10.0) / 10.0;
	vec2 g = floor(p.xy * vec2(30.0, 26.0));
	float h = ns_hash(g + floor(beat * 0.25 + ns_hash(g.yx) * 9.0) * 3.0);
	float sit = step(1.0 - 0.022 * ns_rain, h);
	float col = floor(p.x * 15.0), s = ns_hash(vec2(col, 7.0));
	float head = 2.6 - fract(beat * (0.05 + 0.12 * s) + s * 7.0) * 3.4;
	float x = fract(p.x * 15.0) - 0.5 + sin(floor(p.y * 12.0) * 1.7 + s * 20.0) * 0.18;
	float above = p.y - head;
	float run = step(abs(x), 0.17) * step(0.0, above) * step(above, 0.05 + 0.5 * s) * step(0.66, s) * step(0.02, ns_rain);
	return max(sit * 0.7, run * (1.0 - above * 1.4));
}
#endif

uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D albedo_texture : source_color, filter_nearest_mipmap, repeat_enable, hint_default_white;
uniform bool vertex_colour = false;
uniform sampler2D emission_texture : source_color, filter_nearest_mipmap, repeat_enable, hint_default_white;
uniform vec4 emission : source_color = vec4(0.0, 0.0, 0.0, 1.0);
uniform float emission_energy = 1.0;
// How shiny: 0 cloth and paper, 1 wet.
uniform float shine = 0.06;
// One copy of a model can differ from the next without a material of its own.
instance uniform vec4 tint : source_color = vec4(1.0);
instance uniform float glow = 1.0;
instance uniform float lift = 0.0;

void vertex() {
	VERTEX.y = max(VERTEX.y, ns_ground(VERTEX));
}

void fragment() {
	vec4 c = texture(albedo_texture, UV) * albedo * tint;
	if (vertex_colour) c.rgb *= COLOR.rgb;
#ifdef HOUSE_CUT
	if (c.a < 0.5) discard;
#endif
	vec3 n = normalize(NORMAL);
	if (!FRONT_FACING) n = -n;
	NORMAL = n;
	vec3 at = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = c.rgb;
	EMISSION = c.rgb * ns_bounce(at, wn) * (1.0 + lift * 0.8) + texture(emission_texture, UV).rgb * emission.rgb * emission_energy * glow + c.rgb * lift * 0.12;
#ifdef HOUSE_GLASS
	float f = pow(1.0 - clamp(dot(n, normalize(VIEW)), 0.0, 1.0), 3.0);
	float wet = drops(at, wn);
	ALPHA = clamp(c.a + f * 0.35, 0.0, 1.0);
	ALPHA = mix(ALPHA, 0.5, wet * 0.7);
	EMISSION += vec3(0.5, 0.75, 0.72) * wet * (0.02 + ns_bounce(at, vec3(0.0, 0.0, 1.0)) * 0.45);
#endif
#ifdef HOUSE_PUDDLE
	if (wn.y > 0.8) {
		Wet w = ns_wet(at, ivec2(FRAGCOORD.xy), CAMERA_POSITION_WORLD, VIEW_MATRIX, PROJECTION_MATRIX, VIEWPORT_SIZE);
		ALBEDO *= w.dull;
		EMISSION = EMISSION * w.dull + w.shine;
	}
#endif
	ROUGHNESS = 1.0 - shine;
}

void light() {
	// Tubes are long, so light creeps a little way round every form.
	float d = clamp(dot(NORMAL, LIGHT) * 0.86 + 0.14, 0.0, 1.0);
	DIFFUSE_LIGHT += d * ATTENUATION * LIGHT_COLOR * 0.318;
	vec3 h = normalize(LIGHT + VIEW);
	float s = 1.0 - ROUGHNESS;
	SPECULAR_LIGHT += pow(max(dot(NORMAL, h), 0.0), 8.0 + s * 90.0) * s * ATTENUATION * LIGHT_COLOR * 0.4;
}
