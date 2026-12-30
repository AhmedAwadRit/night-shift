shader_type spatial;
// Goods on a shelf: the house's own surface, but no shadow falls on it. A wire shelf lays a net of
// shadow over everything in it, and then nobody can read from the door what is for sale.
render_mode world_vertex_coords, ambient_light_disabled, shadows_disabled, cull_disabled;
#define HOUSE_CUT
#include "res://shaders/house.gdshaderinc"
