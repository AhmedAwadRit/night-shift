#[compute]
#version 450
// Adds the lamps up at their present strength, into the three textures every surface reads.
layout(local_size_x = 4, local_size_y = 4, local_size_z = 4) in;

layout(set = 0, binding = 0, std430) restrict readonly buffer Store { float store[]; };
layout(set = 0, binding = 1, rgba16f) restrict writeonly uniform image3D red;
layout(set = 0, binding = 2, rgba16f) restrict writeonly uniform image3D green;
layout(set = 0, binding = 3, rgba16f) restrict writeonly uniform image3D blue;

layout(push_constant, std430) uniform P {
	ivec4 dim;
	vec4 level[7];   // ten sources, two and a bit numbers each: see bounce.gd
} p;

const int SOURCES = 10;

void main() {
	ivec3 c = ivec3(gl_GlobalInvocationID);
	if (any(greaterThanEqual(c, p.dim.xyz))) return;
	int at = ((c.z * p.dim.y + c.y) * p.dim.x + c.x) * SOURCES * 12;
	vec3 tube = p.level[0].rgb;
	vec4 r = vec4(0.0), g = vec4(0.0), b = vec4(0.0);
	for (int s = 0; s < SOURCES; s++) {
		vec3 k = s < 6 ? tube * p.level[1 + s / 4][s % 4] : vec3(p.level[1 + s / 4][s % 4]);
		int a = at + s * 12;
		r += k.r * vec4(store[a], store[a + 1], store[a + 2], store[a + 3]);
		g += k.g * vec4(store[a + 4], store[a + 5], store[a + 6], store[a + 7]);
		b += k.b * vec4(store[a + 8], store[a + 9], store[a + 10], store[a + 11]);
	}
	imageStore(red, c, r);
	imageStore(green, c, g);
	imageStore(blue, c, b);
}
