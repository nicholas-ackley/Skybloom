shader_type canvas_item;

// Swaps exact colors in the picture for other ones. Set by character_look.gd.

uniform vec4 from_colors[8] : source_color;
uniform vec4 to_colors[8] : source_color;

void fragment() {
	vec4 pixel = texture(TEXTURE, UV);
	for (int i = 0; i < 8; i++) {
		if (distance(pixel.rgb, from_colors[i].rgb) < 0.006) {
			COLOR.rgb = to_colors[i].rgb;
		}
	}
}
