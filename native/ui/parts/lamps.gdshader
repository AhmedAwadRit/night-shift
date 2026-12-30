shader_type canvas_item;
// Lamps on a grid, one texel each, drawn on whole pixels of the screen: a lamp, then a one-pixel gap that catches
// a little of its light.
uniform vec2 grid = vec2(120.0, 20.0);
uniform float px = 4.0;
uniform vec4 unlit : source_color = vec4(0.13, 0.09, 0.05, 1.0);
uniform vec4 glass : source_color = vec4(0.03, 0.05, 0.05, 1.0);
uniform float waver = 0.0;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void fragment() {
	vec2 p = UV * grid;
	ivec2 cell = ivec2(clamp(floor(p), vec2(0.0), grid - 1.0));
	vec2 at = floor(fract(p) * px + 0.01);
	vec4 lamp = texelFetch(TEXTURE, cell, 0);
	float gap = step(px - 1.0 - 0.01, max(at.x, at.y));
	// Larger lamps are round enough to lose their corners.
	vec2 far = abs(at - (px - 2.0) * 0.5);
	float corner = px > 4.5 ? step((px - 2.0) * 0.5 * 1.7, far.x + far.y) : 0.0;
	// No two lamps are the same age, and the whole sign breathes with the mains.
	float age = 0.88 + 0.12 * hash(vec2(cell));
	float mains = 1.0 - waver * (0.035 * step(0.93, hash(vec2(floor(TIME * 11.0), 3.0))) + 0.02 * step(0.6, hash(vec2(floor(TIME * 23.0), 7.0))));
	vec3 on = lamp.rgb * age * mains;
	vec3 off = unlit.rgb * (0.75 + 0.5 * hash(vec2(cell) + 5.0));
	vec3 c = mix(off, on, lamp.a);
	vec3 between = mix(glass.rgb, on * 0.34, lamp.a);
	COLOR = vec4(mix(c, between, max(gap, corner)), 1.0);
}
