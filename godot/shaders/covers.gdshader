// The planks and tarps over the Warren's alleys. They fade out in a soft
// circle around Bram, so he is never lost underneath them.
shader_type canvas_item;

uniform vec2 player_px = vec2(-1000.0);
uniform float inner = 18.0;
uniform float outer = 42.0;

varying vec2 world_px;

void vertex() {
	world_px = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float d = distance(world_px, player_px);
	c.a *= mix(0.12, 1.0, smoothstep(inner, outer, d));
	COLOR = c;
}
