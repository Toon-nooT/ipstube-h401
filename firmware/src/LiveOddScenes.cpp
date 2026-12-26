#include "LiveCanvas.h"
#include "LiveDots.h"

/*
 * Three more scenes, see LiveScenes.cpp: something in a toilet, and two after sketches in Processing by Toon Beerten, 2025. The dots
 * are in the manner of the sleeve of 'Premiers Symptomes' by AIR.
 */

static const uint8_t WATER = 50, BROWN = 100;

void LiveClock::setOddColors() {
	switch (style) {
		case TOILET: {	// Porcelain, water from 50, what floats in it from 100, spray from 150
			static const Tone tones[] = { { 0, 70, 78, 92 }, { 20, 164, 172, 184 }, { 40, 236, 238, 240 }, { 49, 255, 255, 255 }, { 50, 22, 74, 96 }, { 75, 88, 164, 184 }, { 99, 206, 238, 240 },
				{ 100, 26, 12, 6 }, { 118, 78, 42, 18 }, { 136, 134, 80, 38 }, { 149, 206, 150, 92 }, { 150, 150, 206, 216 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case AIRDOTS: {	// The sketch's own colours, each from the background to all of it
			static const uint8_t palette[5][3] = { { 200, 70, 40 }, { 220, 100, 60 }, { 240, 140, 80 }, { 255, 180, 120 }, { 255, 200, 150 } };
			for (int32_t i = 0; i < 50; i++) {
				const uint8_t *p = palette[i / 10];
				int32_t k = i % 10, r = 42 + (p[0] - 42) * k / 9, g = 42 + (p[1] - 42) * k / 9, b = 42 + (p[2] - 42) * k / 9;
				colors[i] = (r >> 3) << 11 | (g >> 2) << 5 | b >> 3;
			}
			break;
		}
		default: {		// SQUIGGLE: white lines on black
			static const Tone tones[] = { { 0, 0, 0, 0 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
		}
	}
}

// ---- Dots that make a digit, and look for another colour every second ----

void LiveClock::drawAirdots(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const int32_t STEP = 20, ACROSS = 6, GROWS = 9;
	// A dot that goes shrinks, and one that comes grows. The sketch draws one frame a second, in colours by chance. Here each dot looks for
	// another one in its own time, so there's no moment at which all do.
	int32_t full = 71 + more(12), come = t < GROWS ? gently(t + 1, GROWS) : 256;
	auto changes = [&](int32_t i, int32_t j) {
		uint32_t s = chance(j * ACROSS + i + d * 300, 41);
		return (frame + s % 200) / (20 + (s >> 9) % 75);
	};
	uint8_t look = c.look((uint8_t)shapes[d] | (uint32_t)full << 8);
	for (int32_t y = 0; y < HEIGHT; y++) {
		int32_t j = within((y - 10) / STEP, 0, DOTS_DOWN - 1), all = 0;
		for (int32_t i = 0; i < ACROSS; i++) {
			all += changes(i, j);
		}
		if (c.same(y, t <= GROWS ? 0 : 1 + (look + all) % 120)) {
			continue;
		}
		c.fill(0);
		int32_t now = dotsOf(shapes[d], j), was = t < GROWS ? dotsOf(flipFrom[d], j) : now;
		for (int32_t i = 0; i < ACROSS; i++) {
			bool in = now >> (ACROSS - 1 - i) & 1, had = was >> (ACROSS - 1 - i) & 1;
			int32_t r = in && had ? full : in ? full * come / 256 : had ? full * (256 - come) / 256 : 0;
			if (r > 3) {
				c.cover.clear();
				int32_t dy = y * 8 + 4 - (20 + j * STEP) * 8;
				if (size(dy) < r) {
					int32_t half = rootOf(r * r - dy * dy), x = (17 + i * STEP) * 8 + 4;
					c.cover.run(x - half, x + half);
					c.paint(10 * (chance(j * ACROSS + i + d * 300, changes(i, j)) % 5) + 9);
				}
			}
		}
		c.put(y);
	}
}

// ---- Lines that squiggle, and that light pushes down ----

HOT_ONE void LiveClock::drawSquiggle(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const int32_t SPACING = 4, POINTS_WIDE = WIDTH / 2 + 1, LINES = HEIGHT / SPACING + 8, FLAT = 7, FULL = 17;
	char glyph = t < FLAT ? flipFrom[d] : shapes[d];
	if (flipDrawn[d] != glyph || !masked[d]) {
		flipDrawn[d] = glyph;
		bendWire(d, glyph);
	}
	const uint8_t *wire = wireOf(d);
	bool any = pointsOf(glyph) != nullptr;
	int32_t height = !any ? 0 : t < FLAT ? 256 - gently(t + 1, FLAT) : t < FULL ? gently(t - FLAT + 1, FULL - FLAT) : 256;
	int8_t *bend = (int8_t *)c.scratch();		// Of each line, for every 2 pixels, in 1/8 pixel
	uint8_t *bright = (uint8_t *)(bend + LINES * POINTS_WIDE), light[64];
	static_assert(SCRATCH >= (HEIGHT / 4 + 8) * (WIDTH / 2 + 1) + WIDTH + 8, "Scenes need more memory");
	for (int32_t i = 0; i < 64; i++) {			// The digit as a camera would see it: soft at its edges
		light[i] = (i < 9 ? 256 : i < 26 ? 256 - gently(i - 9, 17) : 0) * height * 15 * 2 / 65536 * 4;
	}
	// The sketch runs at 10 frames a second, and that's part of how it looks
	uint8_t tick = (frame + d) / 3 % 120;
	uint16_t slow = (frame + d) / 3;
	const int32_t strength = 24 + more(40);		// 3 pixels, in 1/8
	for (int32_t n = 0; n < LINES; n++) {
		int32_t base = (n - 4) * SPACING, row = within(base >> 1, 0, WIRE_ROWS - 1) * WIRE_COLUMNS;
		c.clouds(n * 2 + slow, 4, 5, d * PITCH);
		for (int32_t x = 0; x < POINTS_WIDE; x++) {
			int32_t up = light[wire[row + least(x, WIRE_COLUMNS - 1)] >> 2];
			bend[n * POINTS_WIDE + x] = within(up - 56 + ((c.noise[least(x * 2, WIDTH - 1)] - 128) * strength >> 7), -127, 127);
		}
	}
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, t <= FULL ? 0 : 121 + tick)) {
			continue;
		}
		__builtin_memset(bright, 0, WIDTH + 1);
		int32_t at = y * 8 + 4;
		// Which lines can get here
		for (int32_t n = most((y - 17) / SPACING + 4, 0); n <= least((y + 17) / SPACING + 4, LINES - 1); n++) {
			const int8_t *b = bend + n * POINTS_WIDE;
			int32_t off = (n - 4) * SPACING * 8 - at;
			for (int32_t x = 0; x < POINTS_WIDE - 1; x++) {
				int32_t a = off + b[x], z = off + b[x + 1], low = least(a, z), high = most(a, z);
				if (low > 9 || high < -9) {
					continue;
				}
				for (int32_t part = 0; part < 2; part++) {		// How much of this pixel is within half a pixel of the line
					int32_t v = part ? (a + z) >> 1 : a, slope = (high - low) >> 2, cover = 72 - (size(v) > slope ? size(v) - slope : 0) * 8;
					uint8_t &p = bright[x * 2 + part];
					p = cover > p ? cover : p;
				}
			}
		}
		for (int32_t x = 0; x < WIDTH; x++) {
			// The lines of the digit are white, the others not quite
			int32_t near = wire[(y >> 1) * WIRE_COLUMNS + least(x >> 1, WIRE_COLUMNS - 1)] >> 2, much = 122 + (light[near] * 77 / 120);
			c.pixels[x] = colors[least(bright[x], 64) * least(much, 199) >> 6];
		}
		c.put(y);
	}
}

// ---- What it says ----

HOT_ONE void LiveClock::drawToilet(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const bool quick = lives[d] < 40;
	// Seconds sink, the others are flushed. Then the next one falls in, piece by piece.
	const int32_t GONE = quick ? 5 : 48, FALLS = quick ? 4 : 8, EACH = quick ? 1 : 7, PIECES = 5;
	const int32_t MX = 67 * 8, MY = 126 * 8;
	struct Lump {
		int16_t x, y, r;
	};
	Lump *lumps = (Lump *)c.scratch();
	uint8_t *busy = (uint8_t *)(lumps + POINTS), *here = busy + HEIGHT / 8 + 1;
	bool old = t < GONE;
	const uint8_t (*p)[2] = pointsOf(old ? flipFrom[d] : shapes[d]);
	int32_t flush = old && !quick ? (t + 1) * 256 / GONE : 0, sinks = old && quick ? (t + 1) * 256 / GONE : 0;
	uint16_t slow = (frame + d * 5) / 5;
	bool settled = !old && t > GONE + FALLS + EACH * PIECES + 20;
	uint8_t n = 0;
	int32_t splash[PIECES][3], splashes = 0;		// Where, and how long ago
	for (uint8_t i = 0; p != nullptr && i < POINTS; i++) {
		int32_t piece = i * PIECES / POINTS, first = (piece * POINTS + PIECES - 1) / PIECES, end = ((piece + 1) * POINTS + PIECES - 1) / PIECES, on = i - first, left = end - 1 - i;
		int32_t s = chance(piece + (uint8_t)(old ? flipFrom[d] : shapes[d]) * 7, d + 2), ages_ = t - GONE - piece * EACH;
		if (!old && ages_ < 0) {
			continue;
		}
		// Thinner where it ends, and never quite even
		int32_t r = 98 + wave((uint8_t)(i * 29 + s)) / 24 + wave((uint8_t)(i * 71 + s)) / 40 - (on < 3 ? (3 - on) * 17 : 0) - (left < 3 ? (3 - left) * 17 : 0);
		int32_t x = (p[i][0] - 67) * 8 * 13 / 16, y = (p[i][1] - 134) * 8 * 13 / 16;
		// Each piece floats by itself
		x += wave((uint8_t)(slow * 5 + piece * 70)) * (5 + more(8)) / 64 + (s & 15) - 8;
		y += wave((uint8_t)(slow * 7 + piece * 110 + 40)) * (5 + more(8)) / 64 + (s >> 4 & 15) - 8;
		if (flush > 0) {			// Round and round, faster and closer
			uint8_t turn = flush * flush / 150;
			int32_t in = 256 - flush * flush / 256, cs = wave((uint8_t)(turn + 64)), sn = wave(turn), up = y * 9 / 16, nx = (x * cs - up * sn) / 256 * in / 256, ny = (x * sn + up * cs) / 256 * in / 256 * 16 / 9;		// In an oval, as the bowl is
			x = nx;
			y = ny;
			r = r * (90 + in * 166 / 256) / 256;
		} else if (!old && ages_ < FALLS) {		// From above: larger at first
			int32_t high = 256 + (FALLS - ages_) * (FALLS - ages_) * 420 / (FALLS * FALLS);
			x = x * high / 256;
			y = y * high / 256 - (high - 256) / 3;
			r = r * high / 256;
		} else if (sinks > 0) {
			r = r * (320 - sinks) / 320;
		}
		if (on == 0 && !old && ages_ >= FALLS && ages_ < FALLS + 16) {
			int32_t m = least(i + (end - first) / 2, POINTS - 1);
			splash[splashes][0] = MX + (p[m][0] - 67) * 8 * 13 / 16;
			splash[splashes][1] = MY + (p[m][1] - 134) * 8 * 13 / 16;
			splash[splashes++][2] = ages_ - FALLS;
		}
		lumps[n++] = { (int16_t)(MX + x), (int16_t)(MY + y), (int16_t)r };
	}

	// A fly, that walks along the rim, and thinks about it
	const int32_t FLIES = 1 + more(4);
	__builtin_memset(busy, 0, HEIGHT / 8 + 1);
	struct {
		int32_t x, y, dx, dy;
	} flies[5];
	for (int32_t k = 0; k < FLIES; k++) {
		int32_t turn = (frame + d * 97 + k * 400) % 1200, walks = turn % 100 < 60 ? turn % 100 : 60;
		uint8_t a = (turn / 100 * 60 + walks) * (k & 1 ? -1 : 1) / 3 + k * 50 + d * 33;
		flies[k] = { MX + wave((uint8_t)(a + 64)) * 61 * 8 / 256, 120 * 8 + wave(a) * 111 * 8 / 256, -wave(a) * (k & 1 ? -1 : 1), wave((uint8_t)(a + 64)) * (k & 1 ? -1 : 1) };
		for (int32_t y = most(flies[k].y / 8 - 6, 0); y <= least(flies[k].y / 8 + 6, HEIGHT - 1); y++) {
			busy[y >> 3] |= 1 << (y & 7);
		}
	}
	uint8_t look = c.look(1 + clarity);
	for (int32_t y = 0; y < HEIGHT; y++) {
		bool wet = size(y - 124) < 94;
		if (c.same(y, busy[y >> 3] >> (y & 7) & 1 ? 0 : wet ? settled ? 121 + slow % 120 : 0 : !old && !settled ? 0 : look)) {
			continue;
		}
		int32_t line = y * 8 + 4;
		// Tiles, the seat, the bowl, and the water
		c.fill(y % 40 == 0 ? 14 : 24);
		for (int32_t x = 20; x < WIDTH; x += 40) {
			c.dot(x, 14);
		}
		c.oval(MX + 22, 122 * 8 + 14, 66 * 8, 117 * 8, y, 9);		// Its shadow on the floor
		static const uint8_t rings[8][3] = { { 66, 117, 34 }, { 65, 116, 47 }, { 60, 110, 49 }, { 57, 106, 38 }, { 56, 105, 12 }, { 55, 103, 27 }, { 53, 99, 36 }, { 51, 95, 30 } };
		for (const uint8_t *r : rings) {
			c.oval(MX, 120 * 8 + (r[1] < 104 ? 24 : 0), r[0] * 8, r[1] * 8, y, r[2]);
		}
		int32_t wy = line - 124 * 8, level = flush > 0 ? 256 - (flush < 128 ? flush : 256 - flush) * 90 / 128 : 256, rx = 49 * 8 * level / 256, ry = 91 * 8 * level / 256;
		if (size(wy) < ry) {
			int32_t half = rx * rootOf(ry * ry - wy * wy) / ry, from = most((MX - half) >> 3, 0), to = least((MX + half) >> 3, WIDTH);
			c.clouds(y + slow, 4, 71, d * PITCH + slow / 2);
			for (int32_t x = from; x < to; x++) {
				int32_t dx = x * 8 + 4 - MX, v = 62 + (c.noise[x] >> 5) + (size(c.noise[x] - 128) < 7 ? 9 : 0), edge = least(x - from, to - 1 - x);
				if (flush > 0) {		// Stripes that wind to the middle. The angle needn't be exact.
					int32_t ax = size(dx), ay = size(wy) * 5 / 9, all = most(ax + ay, 1), a = ay * 64 / all, far = (ax + ay) / 8;
					a = dx < 0 ? 128 - a : a;
					a = wy < 0 ? 256 - a : a;
					int32_t swirl = wave((uint8_t)(a * 3 + far * 5 + t * 24)), strong = least(flush * 3, 256) * least(256 - flush + 60, 256) / 256;
					v += swirl * strong / 2600 + (swirl > 200 ? strong / 9 : 0) - most(46 - far, 0) * strong / 512;
				}
				v += edge < 3 ? 14 - edge * 4 : 0;
				c.pixels[x] = colors[within(v, WATER, 99)];
			}
		}
		for (int32_t k = 0; k < splashes; k++) {
			int32_t a = splash[k][2], r = (12 + a * 5) * 8, dy = line - splash[k][1];
			if (size(dy) < r && a < 12) {
				int32_t out = rootOf(r * r - dy * dy), in = size(dy) < r - 14 ? rootOf((r - 14) * (r - 14) - dy * dy) : 0;
				c.cover.clear();
				c.cover.run(splash[k][0] - out, splash[k][0] - in);
				c.cover.run(splash[k][0] + in, splash[k][0] + out);
				c.paint(180, most(8 - a * 2 / 3, 1));
			}
		}

		// Round, brown, and it shines: ever smaller towards the light
		if (n > 0) {
			static const uint8_t layers[6][3] = { { 0, 0, 104 }, { 14, 5, 114 }, { 30, 12, 122 }, { 46, 19, 130 }, { 62, 26, 137 }, { 80, 34, 145 } };
			uint8_t shows = sinks > 0 ? most(7 - sinks / 40, 1) : 8;
			uint8_t many = 0;			// Those that get to this row
			for (uint8_t i = 0; i < n; i++) {
				if (size(line - lumps[i].y) < lumps[i].r + 40) {
					here[many++] = i;
				}
			}
			for (uint8_t pass = 0; pass < 7 && many > 0; pass++) {
				int32_t less = pass == 0 ? 0 : layers[pass - 1][0], shift = pass == 0 ? -14 : layers[pass - 1][1];
				c.cover.clear();
				for (uint8_t k = 0; k < many; k++) {
					uint8_t i = here[k];
					int32_t r = lumps[i].r - less * lumps[i].r / 98, dy = line - lumps[i].y + shift;
					// Lumps catch the light by themselves
					r -= pass > 4 ? (int32_t)(chance(i / 2, 9) % 26) : 0;
					if (r > 0 && size(dy) < r) {
						int32_t half = rootOf(r * r - dy * dy);
						c.cover.run(lumps[i].x - shift - half, lumps[i].x - shift + half);
					}
				}
				if (pass == 0) {
					c.paint(WATER, sinks > 0 ? 2 : 4);		// Its shadow in the water
				} else {
					c.paint(most(layers[pass - 1][2] - (flush >> 5), BROWN), shows);
				}
			}
		}
		for (int32_t k = 0; k < splashes; k++) {		// Drops
			int32_t a = splash[k][2];
			for (int32_t i = 0; i < 9 && a < 9; i++) {
				uint32_t s = chance(i + k * 11, d);
				int32_t out = (20 + a * (14 + (int32_t)(s & 15))) * 2, x = splash[k][0] + wave((uint8_t)(s >> 8)) * out / 256, dy = splash[k][1] + wave((uint8_t)((s >> 8) + 64)) * out / 256 - a * (9 - a) * 9;
				c.disc(x, dy, 14 + (s >> 20) % 12, y, 190);
			}
		}
		for (int32_t k = 0; k < FLIES; k++) {
			const auto &f = flies[k];
			c.cover.clear();
			for (int32_t e = -1; e <= 1; e += 2) {		// Legs, then wings
				for (int32_t g = -1; g <= 1; g++) {
					int32_t bx = f.x + f.dx * g / 20, by = f.y + f.dy * g / 20;
					c.line(bx, by, bx - f.dy * e / 9 + f.dx * g / 40, by + f.dx * e / 9 + f.dy * g / 40, 3, y);
				}
			}
			c.paint(0);
			c.disc(f.x + f.dx / 13, f.y + f.dy / 13, 11, y, 100);
			c.oval(f.x, f.y, 15, 15, y, 0);
			c.disc(f.x - f.dx / 16, f.y - f.dy / 16, 14, y, 1);
			for (int32_t e = -1; e <= 1; e += 2) {
				c.disc(f.x - f.dx / 14 - f.dy * e / 22, f.y - f.dy / 14 + f.dx * e / 22, 10, y, 30);
			}
		}
		c.put(y);
	}
}
