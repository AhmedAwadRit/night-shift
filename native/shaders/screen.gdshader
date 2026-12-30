shader_type canvas_item;
// The last word on every drawn pixel: exposure, colour, steps, dither. Runs at the size of
// the drawing, before it is enlarged, so each pixel stays one clean square on the screen.

uniform sampler2D picture : filter_nearest, repeat_disable;
uniform float exposure = 1.0;
uniform float steps = 44.0;        // steps of brightness per channel; 0 for as many as there are
uniform float dither = 1.0;        // 0 off, 1 in soft gradients only, 2 everywhere
uniform float richness = 1.12;
uniform float curve = 0.12;        // darker darks, lighter lights
uniform vec3 deep : source_color = vec3(0.02, 0.05, 0.054);    // what black becomes
uniform vec4 cover : source_color = vec4(0.0, 0.0, 0.0, 0.0);  // fades and flashes
uniform vec2 anchor = vec2(0.0);   // moves the dither with the world

float bayer(ivec2 p) {
	int ax = p.x & 1, ay = p.y & 1, bx = (p.x >> 1) & 1, by = (p.y >> 1) & 1;
	int v = 4 * ((ax ^ ay) * 2 + ay) + ((bx ^ by) * 2 + by);
	return (float(v) + 0.5) / 16.0 - 0.5;
}
vec3 srgb(vec3 c) { return mix(c * 12.92, 1.055 * pow(max(c, vec3(0.0)), vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }

vec3 grade(ivec2 p) {
	vec3 c = max(texelFetch(picture, clamp(p, ivec2(0), textureSize(picture, 0) - 1), 0).rgb, vec3(0.0)) * exposure;
	// Lights roll off towards white instead of cutting; their colour goes last.
	float m = max(c.r, max(c.g, c.b));
	float t = m < 0.5 ? m : 0.5 + (1.0 - exp(-(m - 0.5) * 1.35)) * 0.5;
	c *= t / max(m, 1e-4);
	c = mix(c, vec3(t), smoothstep(1.2, 5.0, m) * 0.6);
	float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
	c = srgb(max(mix(vec3(l), c, richness), vec3(0.0)));
	c = mix(c, c * c * (3.0 - 2.0 * c), curve);
	return deep + c * (1.0 - deep);        // nothing in the shop is ever black
}

void fragment() {
	ivec2 p = ivec2(FRAGCOORD.xy);
	vec3 c = grade(p);
	if (steps > 0.0) {
		float d = dither;
		if (dither > 0.0 && dither < 1.5) {
			// Only where brightness slides: not on flat paint, where it would be a pattern,
			// and not on faces, labels and edges, where it would be dirt.
			const vec3 k = vec3(0.3, 0.59, 0.11);
			float here = dot(c, k), far = 0.0;
			far = max(far, abs(dot(grade(p + ivec2(4, 0)), k) - here));
			far = max(far, abs(dot(grade(p - ivec2(4, 0)), k) - here));
			far = max(far, abs(dot(grade(p + ivec2(0, 4)), k) - here));
			far = max(far, abs(dot(grade(p - ivec2(0, 4)), k) - here));
			far *= steps;
			d *= smoothstep(0.06, 0.24, far) * (1.0 - smoothstep(1.3, 2.4, far));
		}
		c = floor(c * steps + bayer(p + ivec2(anchor)) * d + 0.5) / steps;
	}
	COLOR = vec4(mix(c, cover.rgb, cover.a), 1.0);
}
