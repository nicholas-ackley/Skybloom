shader_type canvas_item;

// Draws see-through shading over grass and path tiles. Everything is worked out
// from the pixel's place on the map, so it's random but never changes.

uniform sampler2D kinds : filter_nearest, repeat_disable; // see ground_detail.gd
uniform ivec2 first_cell;

uniform vec4 grass_dark : source_color = vec4(0.23, 0.42, 0.24, 1.0);
uniform vec4 grass_light : source_color = vec4(0.72, 0.84, 0.42, 1.0);
uniform vec4 path_dark : source_color = vec4(0.52, 0.38, 0.24, 1.0);
uniform vec4 path_light : source_color = vec4(0.96, 0.88, 0.70, 1.0);
// How strong it all is. 0 = plain tiles again.
uniform float strength : hint_range(0.0, 2.0) = 1.0;

const float GRASS = 0.5;
const float PATH = 1.0;

varying vec2 map_position;

void vertex() {
	map_position = VERTEX;
}

// A random number from 0 to 1 that is always the same for the same spot
float random(vec2 spot) {
	vec3 p = fract(vec3(spot.xyx) * 0.1031);
	p += dot(p, p.yzx + 33.33);
	return fract((p.x + p.y) * p.z);
}

// Soft blobs, about `size` pixels across
float blobs(vec2 pixel, float size) {
	vec2 p = pixel / size;
	vec2 cell = floor(p);
	vec2 f = smoothstep(0.0, 1.0, p - cell);
	return mix(
		mix(random(cell), random(cell + vec2(1.0, 0.0)), f.x),
		mix(random(cell + vec2(0.0, 1.0)), random(cell + vec2(1.0, 1.0)), f.x),
		f.y);
}

float kind_at(vec2 pixel) {
	ivec2 spot = ivec2(floor(pixel / 16.0)) - first_cell;
	ivec2 size = textureSize(kinds, 0);
	if (spot.x < 0 || spot.y < 0 || spot.x >= size.x || spot.y >= size.y) {
		return 0.0;
	}
	return texelFetch(kinds, spot, 0).r;
}

bool is_kind(float kind, float wanted) {
	return abs(kind - wanted) < 0.1;
}

// Is there grass within `reach` pixels?
bool near_grass(vec2 pixel, float reach) {
	return is_kind(kind_at(pixel + vec2(reach, 0.0)), GRASS)
		|| is_kind(kind_at(pixel - vec2(reach, 0.0)), GRASS)
		|| is_kind(kind_at(pixel + vec2(0.0, reach)), GRASS)
		|| is_kind(kind_at(pixel - vec2(0.0, reach)), GRASS);
}

// Patches of lighter and darker color with speckled edges
vec4 patches(vec2 pixel, float size, vec4 dark, vec4 light) {
	float shade = blobs(pixel, size) * 0.65 + blobs(pixel + 300.0, size * 0.4) * 0.35;
	shade += (random(pixel + 71.0) - 0.5) * 0.09;
	if (shade < 0.30) return vec4(dark.rgb, 0.26);
	if (shade < 0.42) return vec4(dark.rgb, 0.13);
	if (shade > 0.72) return vec4(light.rgb, 0.34);
	if (shade > 0.60) return vec4(light.rgb, 0.17);
	return vec4(0.0);
}

vec4 grass(vec2 pixel) {
	// One little "v" of grass blades in some of these boxes, at a random spot
	vec2 box = floor(pixel / vec2(9.0, 8.0));
	if (random(box + 17.0) < 0.42) {
		vec2 corner = box * vec2(9.0, 8.0)
			+ floor(vec2(random(box + 3.0), random(box + 5.0)) * vec2(5.0, 5.0));
		vec2 p = pixel - corner;
		bool blade = (p.y == 2.0 && p.x == 1.0) || (p.y == 1.0 && (p.x == 0.0 || p.x == 2.0))
			|| (p.y == 0.0 && p.x == 3.0);
		if (blade) {
			return random(box + 9.0) < 0.6 ? vec4(grass_dark.rgb, 0.5) : vec4(grass_light.rgb, 0.65);
		}
	}
	return patches(pixel, 34.0, grass_dark, grass_light);
}

vec4 path(vec2 pixel) {
	// Pebbles: a light top with a dark line under it
	vec2 box = floor(pixel / vec2(11.0, 9.0));
	if (random(box + 41.0) < 0.35) {
		vec2 corner = box * vec2(11.0, 9.0)
			+ floor(vec2(random(box + 13.0), random(box + 19.0)) * vec2(7.0, 6.0));
		vec2 p = pixel - corner;
		float width = random(box + 23.0) < 0.5 ? 2.0 : 3.0;
		if (p.x >= 0.0 && p.x < width) {
			if (p.y == 0.0) return vec4(path_light.rgb, 0.7);
			if (p.y == 1.0) return vec4(path_dark.rgb, 0.45);
		}
	}
	return patches(pixel, 20.0, path_dark, path_light);
}

void fragment() {
	vec2 pixel = floor(map_position);
	float kind = kind_at(pixel);
	vec4 color = vec4(0.0);
	if (is_kind(kind, GRASS)) {
		color = grass(pixel);
	} else if (is_kind(kind, PATH)) {
		// Worn, uneven edge where the path meets the grass
		float edge = 1.0 + floor(blobs(pixel + 900.0, 5.0) * 4.0);
		color = near_grass(pixel, edge) ? vec4(path_dark.rgb, 0.42) : path(pixel);
	}
	COLOR = vec4(color.rgb, min(color.a * strength, 1.0));
}
