shader_type spatial;
render_mode ambient_light_disabled, cull_disabled;
// The house surface for somebody who is no longer in one piece: only what lies between two planes is
// drawn, and where one of them goes through, there is flesh, with a bone in it. Also for whoever is
// pulled down through the floor: this one may go below it. See carve.gd.
#include "res://shaders/common.gdshaderinc"

uniform vec4 albedo : source_color = vec4(1.0);
uniform sampler2D albedo_texture : source_color, filter_nearest_mipmap, repeat_enable, hint_default_white;
uniform bool vertex_colour = false;
uniform sampler2D emission_texture : source_color, filter_nearest_mipmap, repeat_enable, hint_default_white;
uniform vec4 emission : source_color = vec4(0.0, 0.0, 0.0, 1.0);
uniform float emission_energy = 1.0;
uniform float shine = 0.06;
uniform float body = 0.0;
uniform bool holes = false;
instance uniform vec4 tint : source_color = vec4(1.0);
// In its own space: a direction, and how far along it. Drawn is what lies above the first and below the second.
instance uniform vec4 above = vec4(0.0, 1.0, 0.0, -99.0);
instance uniform vec4 below = vec4(0.0, 1.0, 0.0, 99.0);
// Two bones that the cut goes through: where, and how thick.
instance uniform vec4 bone_a = vec4(0.0, -99.0, 0.0, 0.03);
instance uniform vec4 bone_b = vec4(0.0, -99.0, 0.0, 0.03);
instance uniform vec4 inside : source_color = vec4(0.5, 0.03, 0.035, 1.0);
instance uniform float jag = 0.012;

varying vec3 own;
varying vec3 eye;

void vertex() {
	own = VERTEX;
	eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
}

float bone(vec3 q, vec4 b) {
	return length(q - b.xyz) / max(b.w, 0.001);
}

void fragment() {
	float rag = (ns_noise(own.xz * 38.0 + own.y * 11.0) - 0.5) * jag * 2.0;
	float a = dot(own, above.xyz) - above.w + rag, b = below.w - dot(own, below.xyz) + rag;
	if (a < 0.0 || b < 0.0) discard;
	vec4 c = texture(albedo_texture, UV) * albedo * tint;
	if (vertex_colour) c.rgb *= COLOR.rgb;
	if (holes && c.a < 0.5) discard;
	vec3 n = normalize(NORMAL);
	float wet = shine;
	vec3 glow = texture(emission_texture, UV).rgb * emission.rgb * emission_energy;
	if (!FRONT_FACING) {
		n = -n;
		if (above.w > -90.0 || below.w < 90.0) {
			// We look into the hollow: pretend there is a lid on it, where the plane is.
			vec3 way = normalize(own - eye);
			vec4 p = dot(way, below.xyz) < 0.0 && below.w < 90.0 ? below : above;
			float far = (p.w - dot(eye, p.xyz)) / (abs(dot(way, p.xyz)) < 0.0001 ? 0.0001 : dot(way, p.xyz));
			vec3 q = eye + way * far;
			vec2 g = floor(q.xz * 60.0 + q.y * 31.0);
			c.rgb = inside.rgb * (0.62 + 0.55 * ns_hash(g));
			float d = min(bone(q, bone_a), bone(q, bone_b));
			if (d < 1.0) c.rgb = d < 0.42 ? inside.rgb * 0.5 : vec3(0.78, 0.7, 0.55);
			n = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(dot(way, p.xyz) < 0.0 ? p.xyz : -p.xyz, 0.0)).xyz);
			wet = 0.85;
			glow = vec3(0.0);
		} else {
			c.rgb *= 0.35;
		}
	}
	NORMAL = n;
	vec3 at = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// What has gone through the floor is not to be seen standing on its other side.
	if (at.y < 0.0 && CAMERA_POSITION_WORLD.y < 0.0) discard;
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = c.rgb;
	EMISSION = c.rgb * ns_bounce(max(at, vec3(at.x, 0.05, at.z)), wn) + glow;
	ROUGHNESS = 1.0 - wet;
	if (body > 0.5 && CAMERA_POSITION_WORLD.y < 0.0) {
		ALBEDO = -max(ALBEDO, vec3(0.001));
		EMISSION = -EMISSION - 0.002;
	}
}

void light() {
	float d = clamp(dot(NORMAL, LIGHT) * 0.86 + 0.14, 0.0, 1.0), sign_ = 1.0;
	if (ALBEDO.r < 0.0) {
		sign_ = -1.0;
		if (!LIGHT_IS_DIRECTIONAL) d *= 0.4;
	}
	DIFFUSE_LIGHT += d * ATTENUATION * LIGHT_COLOR * 0.318;
	vec3 h = normalize(LIGHT + VIEW);
	float s = 1.0 - ROUGHNESS;
	SPECULAR_LIGHT += pow(max(dot(NORMAL, h), 0.0), 8.0 + s * 90.0) * s * ATTENUATION * LIGHT_COLOR * 0.4 * sign_;
}
