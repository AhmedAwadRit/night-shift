shader_type canvas_item;
// The drawn picture, enlarged. First version: exposure, a shoulder, and sRGB.

float srgb(float c) { return c < 0.0031308 ? c * 12.92 : 1.055 * pow(c, 1.0 / 2.4) - 0.055; }

void fragment() {
	vec3 c = texture(TEXTURE, UV).rgb;
	c = c / (1.0 + max(max(c.r, max(c.g, c.b)) - 0.8, 0.0) * 0.55);
	COLOR = vec4(srgb(c.r), srgb(c.g), srgb(c.b), 1.0);
}
