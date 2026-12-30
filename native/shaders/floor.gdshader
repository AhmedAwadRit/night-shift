shader_type spatial;
// The mirror floor. First version.
render_mode specular_disabled, ambient_light_disabled;

uniform sampler2D mirror : filter_nearest, repeat_disable;
uniform sampler2D grime : filter_linear, repeat_disable;
uniform vec2 room = vec2(9.0, 8.0);
uniform float gloss = 0.7;

varying vec3 at;

void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }

void fragment() {
	vec2 gr = texture(grime, at.xz / room).rg;
	float clean = 1.0 - smoothstep(0.04, 0.42, gr.r);
	float k = clean * mix(gloss, max(gloss, 0.93), gr.g * clean);
	vec2 cell = floor(at.xz);
	float joint = step(min(fract(at.x), fract(at.z)), 0.02);
	vec3 own = mix(vec3(0.27, 0.27, 0.19), vec3(0.2, 0.22, 0.16), mod(cell.x + cell.y, 2.0));
	own *= 1.0 - 0.3 * joint;
	ivec2 p = ivec2(FRAGCOORD.xy);
	ivec2 s = textureSize(mirror, 0);
	vec3 r = texelFetch(mirror, ivec2(p.x, s.y - 1 - p.y), 0).rgb;
	ALBEDO = own * (1.0 - k * 0.8);
	EMISSION = r * k + own * vec3(0.03, 0.06, 0.055) * (1.0 - k);
	ROUGHNESS = 1.0;
}
