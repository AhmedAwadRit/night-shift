shader_type spatial;
// What a lit letter throws into the rain around it.
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, ambient_light_disabled, cull_disabled, fog_disabled;

uniform sampler2D shape : filter_linear, repeat_disable, hint_default_black;
uniform vec4 light : source_color = vec4(1.0);
uniform float strength = 0.3;
uniform float on = 1.0;

void fragment() {
	float g = texture(shape, UV).r;
	ALBEDO = light.rgb * g * g * strength * on;
}
