// Reading the picture taken from under the floor. It has as many pixels as the picture
// above it and stands upside down, so the pixel that belongs here is simply the same one
// counted from the bottom. Offsets are in drawn pixels, never fractions of one.
//
// People are marked in it: house.gdshaderinc stores their colours as negative numbers, so
// that the floor knows to a pixel where somebody is reflected and where only something is.

global uniform sampler2D ns_mirror : filter_nearest, repeat_disable;

// The colour, and 1 where it belongs to somebody.
vec4 ns_reflect(ivec2 p, ivec2 off) {
	ivec2 s = textureSize(ns_mirror, 0);
	ivec2 q = clamp(ivec2(p.x + off.x, s.y - 1 - p.y - off.y), ivec2(0), s - 1);
	vec3 c = texelFetch(ns_mirror, q, 0).rgb;
	return vec4(abs(c), step(c.r + c.g + c.b, -0.0001));
}
