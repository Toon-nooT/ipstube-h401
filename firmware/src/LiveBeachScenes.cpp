#include "LiveCanvas.h"
#include "LivePebbles.h"

/*
 * A beach of round pebbles, see LiveScenes.cpp. The digits are pebbles too, light and warm ones among the dark, and it's the
 * sea that turns them: under the foam of a wave a pebble gets the colour of the next digit.
 *
 * The sea is on the right. With each second a small wave comes in, and when more changes it comes as far as that.
 */

// Six kinds of stone that are everywhere, and six that make the digit, of 14 shades each
static const uint8_t STONES = 6, TINTS = 14, FOAMS = 168, SAND = 192;

void LiveClock::setBeachColors() {
	static const uint8_t kinds[2 * STONES][3] = {		// In the middle of their shades
		{ 62, 74, 88 }, { 78, 88, 98 }, { 48, 60, 76 }, { 66, 80, 82 }, { 88, 98, 106 }, { 54, 68, 72 },
		{ 244, 196, 150 }, { 250, 214, 176 }, { 238, 168, 120 }, { 252, 226, 196 }, { 246, 182, 128 }, { 240, 200, 168 } };
	for (int32_t k = 0; k < 2 * STONES; k++) {
		for (int32_t i = 0; i < TINTS; i++) {
			int32_t rgb[3];
			for (uint8_t p = 0; p < 3; p++) {
				int32_t v = kinds[k][p];
				rgb[p] = i < 8 ? v * (10 + i * 13) / 101 : v + (236 - v) * (i - 7) * (i - 7) / 44;
			}
			uint8_t r = within(rgb[0], 0, 255), g = within(rgb[1], 0, 255), b = within(rgb[2], 0, 255);
			colors[k * TINTS + i] = (r >> 3) << 11 | (g >> 2) << 5 | b >> 3;
		}
	}
	// The water over them, from deep to shallow, and foam. Before that the sand in between.
	static const Tone tones[] = { { 0, 14, 44, 54 }, { 8, 40, 104, 112 }, { 15, 150, 200, 196 }, { 23, 255, 255, 255 } };
	uint16_t foam[256];
	mixTones(foam, tones);
	for (int32_t i = 0; i < 24; i++) {
		colors[FOAMS + i] = foam[i];
	}
	for (int32_t i = 0; i < 8; i++) {
		int32_t v = 16 + i * 9;
		colors[SAND + i] = (v >> 3) << 11 | (v * 7 / 8 >> 2) << 5 | (v * 3 / 4) >> 3;
	}
}

// What each pebble of a display is: which kind of stone now, and in the digit before. In the map of wireOf(), that a beach doesn't need.
void LiveClock::sortPebbles(uint8_t d) {
	uint8_t *kinds = wireOf(d), side = d & 1;
	int32_t from = pebbleTiles[side], n = pebbleTiles[side + 1] - from;
	const uint8_t (*p)[2] = pointsOf(shapes[d]);
	for (int32_t i = 0; i < n; i++) {
		const uint8_t *q = pebbles[from + i];
		int32_t x = q[0] - 20, y = q[1] - 8, near = 9999;
		if (d & 2) {			// Two layouts, that also lie the other way around
			x = WIDTH - 1 - x;
		}
		if (d == 4 || d == 1) {
			y = HEIGHT - 1 - y;
		}
		for (uint8_t k = 0; p != nullptr && k < POINTS; k++) {
			int32_t dx = p[k][0] - x, dy = p[k][1] - y;
			near = least(near, dx * dx + dy * dy);
		}
		uint32_t s = chance(i, d + 5);
		bool in = near < 13 * 13;
		kinds[n + i] = masked[d] ? kinds[i] : 255;
		kinds[i] = (in ? STONES : 0) + s % STONES;
		if (!masked[d]) {
			kinds[n + i] = kinds[i];
		}
	}
	masked[d] = true;
	flipDrawn[d] = shapes[d];
}

HOT_ONE void LiveClock::drawPebbles(Canvas &c) {
	uint8_t d = c.display;
	if (!masked[d] || flipDrawn[d] != shapes[d]) {
		sortPebbles(d);
	}
	const uint8_t *kinds = wireOf(d);
	const uint8_t side = d & 1;
	const int32_t first = pebbleTiles[side], n = pebbleTiles[side + 1] - first;
	const bool flipX = d & 2, flipY = d == 4 || d == 1;
	const int32_t LEFT = d * PITCH;

	// The sea, on the right: a wave with each change, that goes as far as the digits that do. If there are no digits there it just comes and goes.
	int32_t last = DISPLAYS - 1;
	while (last > 0 && glyphs[last] == NONE) {
		last--;
	}
	int32_t t = 255, edge = last * PITCH + WIDTH, to = edge - WIDTH, sea, wash, young;
	for (int32_t k = last; k >= 0; k--) {
		if (pointsOf(shapes[k]) != nullptr && ages[k] <= t && ages[k] < 255) {
			t = ages[k];
			to = k * PITCH;
		}
	}
	const bool calm = t > 200;
	const int32_t COMES = 8 + (edge - WIDTH - to) / 70;
	if (calm) {
		t = frame % 110;
		int32_t far = 40 + (int32_t)(chance(frame / 110, 8) % 40);
		int32_t k = t < 30 ? 256 - (30 - t) * (30 - t) * 256 / 900 : 256 - (t - 30) * (t - 30) * 200 / 6400;
		wash = sea = edge - 14 - far * k / 256;
		young = t < 30 ? 256 : most(256 - (t - 30) * 5, 0);
	} else {
		to -= 26;
		if (t < COMES) {			// Over what's left of the one before
			wash = to + (edge + 30 - to) * (COMES - 1 - t) * (COMES - 1 - t) / (COMES * COMES);
			young = 256;
		} else {					// The further it came, the longer it takes to go
			int32_t back = t - COMES;
			wash = to + back * back * 2 / 5 * (edge - WIDTH - to + 60) / (160 + (edge - WIDTH - to) / 2);
			young = most(256 - back * 30, 0);
		}
		wash = least(wash, edge + 80);
		sea = least(wash, edge - 60);
	}

	// What's dry stays as it is. Wet pebbles dry one by one.
	const bool here = least(sea, wash) < LEFT + WIDTH + 44, changes = !calm && ages[d] == t && t < COMES;
	const int32_t dries = calm || to > LEFT + WIDTH ? 28 : within((t - COMES) / 6, 0, 28);
	uint8_t look = c.look((uint8_t)shapes[d] | (uint32_t)dries << 8 | (uint32_t)here << 14 | (uint32_t)clarity << 16);
	// Far behind a front the water only ripples: every fourth frame will do for that
	const bool front = here && (least(sea, wash) > LEFT - 50 || young > 0);
	uint8_t key = !here ? look : front ? 0 : 121 + (frame >> 2) % 120;

	uint16_t *dry = (uint16_t *)c.scratch();		// The row without water, and a bit more at each side
	uint8_t *lace = (uint8_t *)(dry + WIDTH);
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, key)) {
			continue;
		}
		// Where the fronts are on this row: tongues, and in them smaller ones
		int32_t bay2 = wave((uint8_t)(y * 3 / 2 + (frame / 25) * 47)) / 17 + wave((uint8_t)(y * 4 + (frame / 25) * 91)) / 40;
		int32_t rag = wave((uint8_t)(y * 13 + 40)) / 90 + wave((uint8_t)(y * 23)) / 160;
		bay2 += rag;
		int32_t rowWash = wash - bay2 - LEFT, rowSea = least(sea - bay2 / 2 - LEFT, rowWash);

		// Sand and shadow, then every pebble that's on this row
		Grain grain(y, d);
		for (int32_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[SAND + grain.next(4)];
		}
		int32_t line = flipY ? HEIGHT - 1 - y : y;
		for (int32_t i = 0; i < n; i++) {
			const uint8_t *q = pebbles[first + i];
			int32_t dy = (line - (q[1] - 8)) * 8, hy = q[3];
			if (dy <= -hy || dy >= hy) {
				continue;
			}
			int32_t lean = (int32_t)q[4] - 128, mid = (q[0] - 20) * 8 + dy * lean / 64, hx = q[2];
			if (flipX) {
				mid = (WIDTH - 1) * 8 - mid;
			}
			if (flipY) {
				dy = -dy;
			}
			int32_t v = dy * 256 / hy, half = hx * rootOf(65536 - v * v) / 256, middle = flipX ? WIDTH - 1 - (q[0] - 20) : q[0] - 20;
			uint32_t s = chance(i, d + 5);
			// The wave passes over it, and it's another one
			bool before = changes && middle < wash - LEFT + 22;
			int32_t kind = kinds[before ? n + i : i], base = kind * TINTS;
			bool wet = middle > rowSea - 10 || (!before && dries < 4 + (int32_t)(s >> 7) % 24);
			int32_t from = most((mid - half + 4) >> 3, 0), to = least((mid + half + 4) >> 3, WIDTH), tone = (int32_t)(s >> 12 & 3) - 1 - (wet ? 2 : 0) + (kind < STONES ? -more(3) : more(2));
			// A vein of quartz in some, and grains in others
			int32_t veined = (s >> 20) % 7 == 0, slant = (int32_t)(s >> 24 & 127) - 64, at = ((int32_t)(s >> 15 & 63) - 32) * 3, speckled = (s >> 17) % 3 == 0;
			int32_t step = 2048 / most(hx, 8), u = ((from * 8 + 4 - mid) * 256) / most(hx, 8), vv = v * v >> 8;
			uint32_t rough = s ^ (uint32_t)(line * 7919);
			for (int32_t x = from; x < to; x++, u += step) {
				int32_t rr = (u * u >> 8) + vv;		// 0 in the middle, 256 at its edge
				// Round at the edges and flatter on top. The light comes from the left, from above.
				int32_t shade = 16 * (6 + tone) - ((u * 3 + v * 4) * (60 + rr) >> 11) - (rr > 170 ? (rr - 170) * (rr - 170) >> 8 : 0) * 2;
				rough = rough * 1664525u + 1013904223u;
				shade += speckled ? (int32_t)(rough >> 27) - 16 : (int32_t)(rough >> 28) - 8;
				if (veined && size(u + (v * slant >> 6) - at) < 22) {
					shade += 40;
				}
				if (wet) {			// It shines
					int32_t gx = u + 90, gy = v + 110, shine = gx * gx + gy * gy * 2;
					shade += shine < 2600 ? 100 : shine < 5200 ? 36 : 0;
				}
				shade = (shade + (int32_t)((x ^ y) & 1) * 8) >> 4;
				c.pixels[x] = colors[base + (shade < 0 ? 0 : shade >= TINTS ? TINTS - 1 : shade)];
			}
		}

		if (here) {
			for (int32_t x = 0; x < WIDTH; x++) {
				dry[x] = c.pixels[x];
			}
			// Ripples: two patterns that go through each other. Where they meet the light comes together.
			c.clouds(y + (frame >> 1), 4, 61, LEFT + frame);
			for (int32_t x = 0; x < WIDTH; x++) {
				lace[x] = c.noise[x];
			}
			c.clouds(y + 300 - frame / 3, 3, 83, LEFT + 40);
			Grain fizz(y, frame >> 1);
			for (int32_t x = 0; x < WIDTH; x++) {
				int32_t a = lace[x], b = c.noise[x], out = x - rowSea, over = x - rowWash;
				int32_t deep = out, edgeAt = over, foam = 0;
				if (deep < 0 && over < 0) {
					if (edgeAt > -3) {			// The sand and stones just before it are dark
						c.pixels[x] = blend(c.pixels[x], colors[SAND], edgeAt > -2 ? 4 : 2);
					}
					continue;
				}
				deep = most(deep, over);
				int32_t bend = ((a - 128) * least(deep, 40)) >> 11, from = within(x + bend, 0, WIDTH - 1);
				uint16_t pixel = dry[from];
				int32_t net = size(a - b), blue = least(deep / 34 + 1, 2);
				pixel = blend(pixel, colors[FOAMS + 7 + (b >> 6)], blue);
				if (net < 12 && deep > 8) {
					pixel = blend(pixel, colors[FOAMS + 17], net < 5 ? 2 : 1);
				}
				// Foam: thick at the front, a lace of holes behind it, that opens until it's gone
				auto froth = [&](int32_t behind, int32_t much) {
					if (behind < 0 || much <= 0) {
						return 0;
					}
					int32_t thick = most(256 - behind * 256 / (60 + much / 2), 0) * much >> 8;
					// Patches with holes in them, that get larger until only shreds are left
					int32_t v = (a + b) / 2 + fizz.next(24) - 212 + thick * 5 / 8;
					return behind < 3 + (b >> 6) ? most(v * 6, 100 + much / 2) : v * 6;
				};
				foam = froth(over, young);
				if (young == 256 && over > 0 && over < 70) {
					foam = most(foam, 230 - over * 3);		// Under a breaker nothing can be seen
				}
				if (foam > 0) {
					int32_t part = least(foam / 24 + 1, 8);
					pixel = blend(pixel, colors[FOAMS + within(14 + foam / 60 + ((a - b) >> 5) + fizz.next(4), 13, 23)], part);
				}
				c.pixels[x] = pixel;
			}
		}
		c.put(y);
	}
}
