shader_type spatial;
// The wet air under a street lamp. A cone of it, thickest in the middle and near the lamp.
render_mode unshaded, blend_add, depth_draw_never, cull_front, shadows_disabled, fog_disabled;
#include "res://shaders/common.gdshaderinc"

global uniform float ns_rain;
uniform vec3 colour = vec3(1.0, 0.5, 0.17);
uniform float level = 1.0;

void fragment() {
	float across = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float down = UV.y;
	ALBEDO = colour * level * pow(across, 1.6) * pow(1.0 - down, 1.5) * (0.05 + 0.09 * ns_rain);
}
