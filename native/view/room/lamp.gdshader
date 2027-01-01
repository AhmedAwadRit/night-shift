shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// The bulb of a lamp over the counter, and the white inside of its shade: from cold glass to full light.

uniform float lit : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	vec3 cold = vec3(0.10, 0.115, 0.11);
	vec3 ember = vec3(0.95, 0.36, 0.06);
	vec3 full = vec3(1.6, 0.98, 0.34);
	ALBEDO = lit < 0.45 ? mix(cold, ember, lit / 0.45) : mix(ember, full, (lit - 0.45) / 0.55);
}
