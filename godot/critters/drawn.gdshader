shader_type canvas_item;
// A drawn critter's picture (drawn.gd): numbers, one byte a pixel, and a table saying what colour each number is, a row a look.
// Numbers cannot be blended, so the four nearest are looked up and their colours blended. taps 2: the picture is about twice
// the size it is drawn at, so that is done at four places in each pixel of the screen, as mipmaps would have it.
// cut: what the head covers of a thing at the neck. `into` takes a place on the sprite to the head's outline as a circle.
uniform sampler2D colours : filter_nearest, repeat_disable;
uniform int look = 0;
uniform int taps = 2;
uniform bool cut = false;
uniform mat3 into = mat3(1.0);
// ground: how far below the floor a place on the sprite is, in its pixels. Nothing is shown there, and the pen (pen wide) goes along the edge.
uniform vec3 ground = vec3(0.0, 0.0, -999.0);
uniform float pen = 2.0;
// shade: a shadow of it instead, in this colour (the Behaviour Book's unseen pages, gui/book_stage.gd), but for its eyes: each eye's
// middle and how wide and high it is, on the sprite; below 0 high it is shut, and only its lid shows.
uniform vec4 shade = vec4(0.0);
uniform vec4 eye_a = vec4(0.0);
uniform vec4 eye_b = vec4(0.0);
const vec3 LID = vec3(0.1686, 0.1373, 0.1882);
const vec3 INK = vec3(0.4196, 0.2902, 0.2275);
varying vec2 place;
varying vec4 tint;                // the node's modulate: Settings, Desk, Opacity, and a critter fading as it goes

vec4 with_eye(vec4 so_far, vec3 own, vec4 eye) {
	if (eye.w == 0.0) {
		return so_far;
	}
	float r = length((place - eye.xy) / abs(eye.zw));
	float in_it = 1.0 - smoothstep(-0.5, 0.5, (r - 1.0) / max(fwidth(r), 0.0001));
	if (eye.w < 0.0) {
		in_it *= 1.0 - smoothstep(0.38, 0.5, dot(own, vec3(0.3, 0.59, 0.11)));
		own = LID;
	}
	return vec4(mix(so_far.rgb, own, in_it), so_far.a);
}

void vertex() {
	place = VERTEX;
	tint = COLOR;
}

void fragment() {
	ivec2 s = textureSize(TEXTURE, 0);
	vec2 dx = dFdx(UV) * 0.5, dy = dFdy(UV) * 0.5;
	int places = taps * taps;
	vec4 c = vec4(0.0);
	for (int k = 0; k < places; k++) {
		vec2 uv = taps == 1 ? UV : UV + dx * (float(k & 1) - 0.5) + dy * (float(k >> 1) - 0.5);
		vec2 q = uv * vec2(s) - 0.5;
		vec2 f = fract(q);
		ivec2 i = ivec2(floor(q));
		for (int j = 0; j < 4; j++) {
			ivec2 d = ivec2(j & 1, j >> 1);
			float n = texelFetch(TEXTURE, clamp(i + d, ivec2(0), s - 1), 0).r;
			vec4 one = texelFetch(colours, ivec2(int(n * 255.0 + 0.5), look), 0);
			c += vec4(one.rgb * one.a, one.a) * mix(1.0 - f.x, f.x, float(d.x)) * mix(1.0 - f.y, f.y, float(d.y)) / float(places);
		}
	}
	if (cut) {
		float r = length((into * vec3(place, 1.0)).xy);
		c *= smoothstep(-0.5, 0.5, (r - 1.0) / max(fwidth(r), 0.0001));
	}
	float deep = dot(ground, vec3(place, 1.0));
	c.rgb = mix(c.rgb, INK * c.a, clamp(deep + pen + 0.5, 0.0, 1.0));
	c *= clamp(0.5 - deep, 0.0, 1.0);
	c.rgb /= max(c.a, 0.001);
	if (shade.a > 0.0) {
		c = with_eye(with_eye(vec4(shade.rgb, c.a), c.rgb, eye_a), c.rgb, eye_b);
	}
	COLOR = c * tint;
}
