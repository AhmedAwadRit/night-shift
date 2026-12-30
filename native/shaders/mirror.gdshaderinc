// Reading the picture taken from under the floor. It has as many pixels as the picture
// above it and stands upside down, so the pixel that belongs here is simply the same one
// counted from the bottom. Offsets are in drawn pixels, never fractions of one.

global uniform sampler2D ns_mirror : filter_nearest, repeat_disable;

vec3 ns_reflect(ivec2 p, ivec2 off) {
	ivec2 s = textureSize(ns_mirror, 0);
	ivec2 q = clamp(ivec2(p.x + off.x, s.y - 1 - p.y - off.y), ivec2(0), s - 1);
	return texelFetch(ns_mirror, q, 0).rgb;
}
