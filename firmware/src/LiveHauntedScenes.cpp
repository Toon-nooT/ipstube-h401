#include "LiveCanvas.h"
#include "LiveCreepster.h"

/*
 * Eight more scenes, see LiveScenes.cpp: writing in the sand of a desert, slime mould, circles that draw, foam, and four for
 * Halloween
 */

void LiveClock::setHauntedColors() {
	switch (style) {
		case SAHARA: {	// As measured in a photo of sand: how light it is, less 36
			static const Tone tones[] = { { 0, 44, 26, 10 }, { 12, 70, 43, 20 }, { 44, 106, 75, 47 }, { 92, 153, 120, 89 }, { 124, 185, 152, 117 }, { 156, 217, 183, 146 }, { 172, 232, 198, 162 }, { 199, 255, 230, 198 } };
			mixTones(colors, tones);
			break;
		}
		case BONES: {	// The night over a graveyard, the mist on it, and bone from 100
			static const Tone tones[] = { { 0, 20, 8, 44 }, { 50, 66, 24, 104 }, { 99, 96, 168, 118 }, { 100, 34, 24, 40 }, { 130, 128, 112, 100 }, { 165, 226, 214, 184 }, { 199, 255, 252, 238 } };
			mixTones(colors, tones);
			break;
		}
		case EYES: {	// The dark, lids from 20, the white of an eye from 60
			static const Tone tones[] = { { 0, 3, 1, 6 }, { 19, 22, 6, 26 }, { 20, 40, 12, 20 }, { 59, 116, 40, 44 }, { 60, 190, 120, 84 }, { 120, 246, 226, 180 }, { 199, 255, 255, 246 } };
			mixTones(colors, tones);
			break;
		}
		case COBWEB: {	// An attic by moonlight, the spider from 60, silk from 100
			static const Tone tones[] = { { 0, 6, 8, 20 }, { 59, 48, 62, 98 }, { 60, 4, 3, 6 }, { 99, 92, 60, 52 }, { 100, 34, 44, 72 }, { 150, 164, 184, 222 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case SLIME: {	// Agar in the dark, the mould from 30, from a film to thick veins, and oat flakes from 140
			static const Tone tones[] = { { 0, 9, 12, 14 }, { 29, 30, 36, 36 }, { 30, 44, 38, 8 }, { 69, 150, 116, 6 }, { 95, 222, 178, 10 }, { 118, 255, 220, 40 }, { 139, 255, 250, 170 }, { 140, 104, 82, 52 }, { 170, 196, 168, 120 }, { 199, 240, 224, 184 } };
			mixTones(colors, tones);
			break;
		}
		case FOURIER: {	// Graph paper, the arms from 60, what they draw from 100
			static const Tone tones[] = { { 0, 6, 16, 52 }, { 39, 12, 34, 92 }, { 40, 20, 52, 122 }, { 59, 44, 92, 176 }, { 60, 60, 74, 120 }, { 80, 236, 150, 40 }, { 99, 255, 216, 120 }, { 100, 14, 60, 120 }, { 140, 40, 170, 230 }, { 175, 150, 236, 255 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case FOAM: {	// Something purple, and what comes out of it from 60
			static const Tone tones[] = { { 0, 20, 6, 44 }, { 59, 74, 22, 116 }, { 60, 84, 60, 170 }, { 110, 128, 150, 232 }, { 150, 176, 220, 252 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case KAWAII:
		case MOLE:
		case KITTEN:
		case DUCKLINGS: setCuteColors(); break;
		case PEBBLES: setBeachColors(); break;
		case TOILET:
		case AIRDOTS:
		case SQUIGGLE: setOddColors(); break;
		case MEGACITY: setCityColors(); break;
		case FAIR: setFairColors(); break;
		case HONEYBEES: setBeeColors(); break;
		case DELAUNAY: setMeshColors(); break;
		case FILMS: setFilmColors(); break;
		case FERRO:
		case INKDROP: setFluidColors(); break;
		case DIORAMA: setDioramaColors(); break;
		default: {	// GRAVES: the sky, the moon from 40, stone from 60, earth from 110, moss and what gives light from 140
			static const Tone tones[] = { { 0, 5, 2, 12 }, { 14, 34, 12, 54 }, { 26, 78, 32, 74 }, { 39, 150, 84, 52 }, { 40, 120, 84, 50 }, { 52, 226, 184, 104 }, { 59, 255, 236, 172 }, { 60, 12, 12, 18 }, { 85, 64, 70, 80 }, { 109, 146, 154, 156 }, { 110, 14, 8, 8 }, { 139, 82, 56, 38 }, { 140, 16, 34, 16 }, { 153, 46, 96, 34 }, { 170, 66, 214, 60 }, { 199, 232, 255, 190 } };
			mixTones(colors, tones);
		}
	}
}

// The digit in the map of wireOf(), from one of its points to another. What was in the map stays, so it can be written bit by bit.
void LiveClock::writeWire(uint8_t d, char glyph, uint8_t from, uint8_t to) {
	uint8_t *wire = wireOf(d);
	const uint8_t (*points)[2] = pointsOf(glyph), *widths = widthsOf(glyph);
	for (int32_t p = from; points != nullptr && p < to; p++) {
		int32_t wide = widths != nullptr ? widths[p] : USUAL, reach = least(13 * wide / USUAL + 1, 22);
		int32_t next = p + 1 < POINTS ? p + 1 : p, dx = points[next][0] - points[p][0], dy = points[next][1] - points[p][1];
		if (size(dx) + size(dy) > 14) {
			dx = dy = 0;
		}
		for (int32_t part = 0; part < 2; part++) {
			int32_t x = points[p][0] * 4 + dx * 2 * part, y = points[p][1] * 4 + dy * 2 * part, column = x / 8, row = y / 8;
			for (int32_t r = most(row - reach, 0); r <= least(row + reach, WIRE_ROWS - 1); r++) {
				uint8_t *cell = wire + r * WIRE_COLUMNS;
				int32_t ry = r * 8 - y;
				for (int32_t c = most(column - reach, 0); c <= least(column + reach, WIRE_COLUMNS - 1); c++) {
					int32_t rx = c * 8 - x, away = rx * rx + ry * ry;
					int32_t has = cell[c] * wide / USUAL;
					if (away < has * has) {
						cell[c] = rootOf(away) * USUAL / wide;
					}
				}
			}
		}
	}
}

// How far a digit is written, up to POINTS: it starts after from frames, and takes longer if it's there for longer
uint8_t LiveClock::written(uint8_t d, uint8_t from, uint8_t quick, uint8_t slow) const {
	int32_t t = ages[d] - from + 1, all = lives[d] < 40 ? quick : lives[d] < 300 ? (quick + slow) / 2 : slow;
	return within(t * POINTS / all, 0, POINTS);
}

// ---- Someone writes the time in the Sahara, and the wind takes it back ----

// How much lighter sand is than elsewhere, by how far from the middle of the groove, for every 2 pixels: on the side of the
// light, where the wall is in the dark and the bank behind it shines, and on the other side, where it's the other way around
static const int8_t towards[15] = { -78, -92, -93, -84, -34, 26, 36, 33, 26, 18, 11, 6, 3, 1, 0 };
static const int8_t beyond[15] = { 14, 34, 38, 38, 34, 16, -18, -40, -32, -18, -9, -4, -1, 0, 0 };

HOT_ONE void LiveClock::drawSahara(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t BLOWN = 6;
	const int32_t BANK = 104;
	bool old = t < BLOWN && pointsOf(flipFrom[d]) != nullptr;
	char glyph = old ? flipFrom[d] : shapes[d];
	uint8_t *wire = wireOf(d), &done = things[d][0];
	uint8_t want = old ? POINTS : written(d, BLOWN, 10, 40);
	if (flipDrawn[d] != glyph || !masked[d] || want < done) {
		__builtin_memset(wire, 255, WIRE_CELLS);
		flipDrawn[d] = glyph;
		masked[d] = true;
		done = 0;
	}
	if (want > done) {
		writeWire(d, glyph, done, want);
		done = want;
	}

	// The wind fills it in. Some of it is always left to read.
	int32_t of, life = lifeOf(d, &of), fills = (of < 5 ? 30 : of < 30 ? 90 : of < 300 ? 140 : 168);
	int32_t filled = old ? fills + (256 - fills) * (t + 1) / BLOWN : life * fills / 256, deep = most(256 - filled, 0);

	uint8_t *above = (uint8_t *)c.scratch(), *here = above + WIDTH + 2, *below = here + WIDTH + 2, *busy = below + WIDTH + 2;
	int8_t *sand = (int8_t *)(busy + HEIGHT / 8 + 1), *next = sand + WIDTH + 1;
	int16_t *lit = (int16_t *)(((uintptr_t)(next + WIDTH + 1) + 1) & ~1), *dark = lit + 128;
	struct Gust {
		int16_t x, y;
		uint8_t length;
	};
	Gust *gusts = (Gust *)(dark + 128);
	const uint8_t MOST = 60;
	static_assert(SCRATCH >= 5 * (WIDTH + 2) + HEIGHT / 8 + 2 + 512 + 60 * sizeof(Gust), "Scenes need more memory");
	for (int32_t i = 0; i < 128; i++) {
		int32_t k = i >> 3, part = i & 7;
		lit[i] = k > 13 ? 0 : (towards[k] * (8 - part) + towards[k + 1] * part) * deep / (8 * 16);		// Times 16
		dark[i] = k > 13 ? 0 : (beyond[k] * (8 - part) + beyond[k + 1] * part) * deep / (8 * 16);
	}

	// Grains that blow by, low over the ground. More of them in a gust, that goes past all displays, and when the old digit goes.
	__builtin_memset(busy, 0, HEIGHT / 8 + 1);
	int32_t gust = (frame * 11) % (DISPLAYS * WIDTH * 3) - 200 - d * WIDTH;
	uint8_t n = 0;
	for (uint8_t k = 0; k < MOST; k++) {
		uint32_t s = chance(k, 31);
		int32_t x = (int32_t)((frame * (10 + (s & 7)) + (s >> 4)) % (DISPLAYS * WIDTH + 300)) - 150 - d * WIDTH, y = (s >> 12) % HEIGHT + wave((uint8_t)(frame * 2 + k * 30)) / 40;
		bool strong = size(x - gust) < 170 || t < BLOWN + 2;
		if (x < -60 || x > WIDTH || y < 0 || y >= HEIGHT || (!strong && k >= 5 + more(55))) {
			continue;
		}
		gusts[n++] = { (int16_t)x, (int16_t)y, (uint8_t)(20 + (s >> 20) % 40 + more(60)) };
		busy[y >> 3] |= 1 << (y & 7);
	}
	uint8_t look = c.look((uint8_t)glyph | (uint32_t)(filled / 4) << 8 | (uint32_t)want << 16);
	bool ready = false;
	auto row = [&](int32_t y, uint8_t *to) {		// With one more pixel at each side, and level from the bank on
		awayRow(wire, within(y, 0, HEIGHT - 1), to + 1);
		for (int32_t x = 1; x <= WIDTH; x++) {
			to[x] = least(to[x], BANK);
		}
		to[0] = to[1];
		to[WIDTH + 1] = to[WIDTH];
	};
	auto grains = [&](int32_t y, int8_t *to) {
		Grain grain(y, d);
		for (int32_t x = 0; x <= WIDTH; x++) {
			to[x] = grain.next(110) - 55;
		}
	};
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, busy[y >> 3] >> (y & 7) & 1 ? 0 : look)) {
			ready = false;
			continue;
		}
		if (!ready) {
			row(y - 1, above);
			row(y, here);
			grains(y, sand);
			ready = true;
		}
		row(y + 1, below);
		grains(y + 1, next);
		c.clouds(y, 2, 7, d * WIDTH);
		int32_t slope = 104 + (wave((uint8_t)(y / 2 + 20)) >> 5);
		for (int32_t x = 0; x < WIDTH; x++) {
			int32_t lump = c.noise[x] - 128, grain = (sand[x] * 3 + sand[x + 1] * 2 + next[x] * 4) >> 3, v = 0;
			int32_t i = here[x + 1] + (lump >> 4) + (sand[x] >> 4);			// Its edges crumble
			if (i < BANK) {
				i = i < 0 ? 0 : i;
				int32_t gx = here[x + 2] - here[x], gy = below[x + 1] - above[x + 1], to = gx * 7 - gy * 3;		// The light is on the right, a bit above
				to = to > 60 ? 60 : to < -60 ? -60 : to;
				v = (to > 0 ? lit[i] * to : dark[i] * -to) / (60 * 16);
				if (v < 0) {			// In the dark grains don't show as much
					grain = grain * (120 + v) / 120;
				}
			}
			v += slope + grain + (lump >> 4) + (wave((uint8_t)((d * WIDTH + x) / 3 + y)) >> 6);
			c.pixels[x] = colors[v < 0 ? 0 : v > 199 ? 199 : v];
		}
		for (uint8_t k = 0; k < n; k++) {
			const Gust &g = gusts[k];
			for (int32_t x = 0; g.y == y && x < g.length; x++) {
				uint32_t s = chance(g.x + x, k);
				if (s % 3 == 0) {
					c.dot(g.x + x, 150 + (s >> 5) % 40, 2 + (s >> 12) % 4 + more(2));
				}
			}
		}
		c.put(y);
		uint8_t *was = above;
		above = here;
		here = below;
		below = was;
		int8_t *last = sand;
		sand = next;
		next = last;
	}
}

// ---- Bones that rattle, fall apart and find each other again ----

struct Bone {
	int16_t x, y, dx, dy;		// Its middle, and from there to one end, in 1/8 pixel
};
static const uint8_t MOST_BONES = 22;

static uint8_t bonesOf(char glyph, Bone *bones) {
	const uint8_t (*p)[2] = LiveClock::pointsOf(glyph);
	uint8_t n = 0;
	int32_t from = 0, far = 0;
	for (int32_t i = 1; p != nullptr && i <= POINTS && n < MOST_BONES; i++) {
		int32_t step = i < POINTS ? size(p[i][0] - p[i - 1][0]) + size(p[i][1] - p[i - 1][1]) : 99;
		bool ends = step > 14;
		if (far >= 34 || (ends && far > 9)) {		// Up to the one before
			int32_t x0 = p[from][0] * 8, y0 = p[from][1] * 8, x1 = p[i - 1][0] * 8, y1 = p[i - 1][1] * 8;
			bones[n++] = { (int16_t)((x0 + x1) / 2), (int16_t)((y0 + y1) / 2), (int16_t)((x1 - x0) * 7 / 16), (int16_t)((y1 - y0) * 7 / 16) };
			from = i - 1;
			far = 0;
		}
		if (ends) {
			from = i;
			far = 0;
		} else {
			far += step * 3 / 4;
		}
	}
	return n;
}

void LiveClock::drawBones(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t DOWN = 9, THERE = 19;
	Bone *old = (Bone *)c.scratch(), *now = old + MOST_BONES, *all = now + MOST_BONES;
	bool skulls = shapes[d] == ':';		// A colon is two of them, that talk to each other
	uint8_t from = bonesOf(flipFrom[d], old), to = skulls ? 0 : bonesOf(shapes[d], now), n = t < THERE ? most(from, to) : to;
	// Every so often something passes, and they shiver
	uint32_t when = (frame + d * 23) / 110;
	int32_t shakes = (int32_t)((frame + d * 23) % 110) < 16 + more(60) && chance(when, d) % 3 == 0 ? 1 : 0;
	int32_t top = HEIGHT * 8, foot = 0;
	for (uint8_t i = 0; i < n; i++) {
		Bone b = i < to ? now[i] : old[i];
		uint32_t s = chance(i, d + 7);
		if (t < THERE) {
			// First each falls on the ground, and then it goes up to its new place, one after the other
			int32_t gx = (14 + (int32_t)(s % 107)) * 8, gy = (222 + (int32_t)(s >> 9) % 12) * 8, k, late = i % 5;
			Bone a = i < from ? old[i] : Bone{ (int16_t)gx, (int16_t)gy, 110, (int16_t)((int32_t)(s >> 14 & 31) - 16) };
			int32_t lx = (s >> 5 & 1) ? 124 : -124, ly = (int32_t)(s >> 14 & 31) - 16;
			if (t < DOWN) {
				k = within((t - late / 2) * (t - late / 2) * 256 / 49, 0, 256);
				b = { (int16_t)(a.x + (gx - a.x) * k / 256), (int16_t)(a.y + (gy - a.y) * k / 256), (int16_t)(a.dx + (lx - a.dx) * k / 256), (int16_t)(a.dy + (ly - a.dy) * k / 256) };
			} else {
				k = i < to ? gently(t - DOWN + 1 - late / 2, THERE - DOWN - 2) : 0;
				Bone e = i < to ? now[i] : Bone{ (int16_t)gx, (int16_t)(gy + (t - DOWN) * 60), (int16_t)lx, (int16_t)ly };
				b = { (int16_t)(gx + (e.x - gx) * k / 256), (int16_t)(gy + (e.y - gy) * k / 256), (int16_t)(lx + (e.dx - lx) * k / 256), (int16_t)(ly + (e.dy - ly) * k / 256) };
				b.x += wave((uint8_t)(k / 2)) / 2;
			}
		} else if (shakes) {
			b.x += wave((uint8_t)(frame * 90 + i * 77)) / 22;
			b.y += wave((uint8_t)(frame * 70 + i * 51)) / 26;
			b.dy += wave((uint8_t)(frame * 80 + i * 99)) / 18;
		}
		all[i] = b;
		top = least(top, b.y - size(b.dy) - 100);
		foot = most(foot, b.y + size(b.dy) + 110);
	}
	if (t < THERE || shakes) {
		c.moves(top, foot);
	} else {
		c.movesNot();
	}
	if (skulls) {
		c.moves(t < THERE ? 0 : 70 * 8, 210 * 8);
	}
	uint8_t look = c.look((uint8_t)shapes[d]);
	const int32_t MIST = 164;
	uint16_t drift = frame / 3;
	for (int32_t y = 0; y < HEIGHT; y++) {
		bool mist = y >= MIST;
		if (c.same(y, mist ? 121 + drift % 120 : look, c.moved(y))) {
			continue;
		}
		if (mist) {
			c.clouds(y * 2, 5, 3, d * WIDTH + drift);
			int32_t much = (y - MIST) * 256 / (HEIGHT - MIST);
			for (int32_t x = 0; x < WIDTH; x++) {
				c.pixels[x] = colors[within(y / 5 + (c.noise[x] * much >> 10) + (much >> 3), 0, 99)];
			}
		} else {
			c.fill(y / 5 + (y % 5 > 2 && y > 0 ? 1 : 0));
		}
		auto bones = [&](int32_t aside, int32_t r, int32_t knob, uint8_t i) {
			c.cover.clear();
			for (uint8_t k = 0; k < n; k++) {
				const Bone &b = all[k];
				if (size(y * 8 - b.y) > size(b.dy) + 110) {
					continue;
				}
				c.line(b.x - b.dx + aside, b.y - b.dy + aside, b.x + b.dx + aside, b.y + b.dy + aside, r, y);
				int32_t far = most(rootOf(b.dx * b.dx + b.dy * b.dy), 1), nx = -b.dy * knob * 3 / 4 / far, ny = b.dx * knob * 3 / 4 / far;		// Two knobs at each end
				for (int32_t e = -1; e <= 1; e += 2) {
					for (int32_t s = -1; s <= 1; s += 2) {
						int32_t py = b.y + e * b.dy + s * ny + aside, dy = y * 8 + 4 - py;
						if (size(dy) < knob) {
							int32_t half = rootOf(knob * knob - dy * dy), px = b.x + e * b.dx + s * nx + aside;
							c.cover.run(px - half, px + half);
						}
					}
				}
			}
			c.paint(i);
		};
		bones(14, 36, 46, 106);
		bones(0, 34, 43, 164);
		bones(-9, 14, 20, 192);
		for (int32_t k = 0; skulls && k < 2; k++) {
			bool talks = (frame / 40) % 5 == (uint32_t)k * 2;
			int32_t x = 67 * 8 + wave((uint8_t)(frame * 2 + k * 90)) / 20, sy = (k ? 168 : 100) * 8 - most(12 - t, 0) * 40, jaw = talks ? size(wave((uint8_t)(frame * 34))) / 6 : 0;
			c.oval(x + 8, sy + 8, 152, 136, y, 110);
			c.oval(x, sy, 150, 132, y, 168);
			c.oval(x - 30, sy - 40, 70, 50, y, 188);
			int32_t line = y * 8 + 4 - sy;
			if (line > 80 && line < 160) {			// Cheeks and teeth, and the jaw below
				c.span(x - 84, x + 84, 160);
				for (int32_t e = -2; line > 118 && e <= 2; e++) {
					c.span(x + e * 32 - 3, x + e * 32 + 3, 104);
				}
			}
			if (line > 164 + jaw && line < 214 + jaw) {
				c.span(x - 80 + (line - 164 - jaw) / 2, x + 80 - (line - 164 - jaw) / 2, 150);
				for (int32_t e = -2; line < 184 + jaw && e <= 2; e++) {
					c.span(x + e * 32 - 3, x + e * 32 + 3, 104);
				}
			}
			for (int32_t e = -1; e <= 1; e += 2) {
				c.oval(x + e * 60, sy + 14, 40, 44, y, 102);
				c.disc(x + e * 60 + (k ? -8 : 8), sy + 14, 9 + (talks ? 5 : 0), y, brightOf(0, 4));
			}
			c.oval(x, sy + 72, 13, 20, y, 102);
		}
		c.put(y);
	}
}

// ---- Something looks at you from the dark ----

void LiveClock::drawEyes(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t SHUT = 5;
	struct Eye {
		int16_t x, y, r, tall, dx, dy;		// In 1/8 pixel
		uint8_t hue;
	};
	const uint8_t MOST = 40;
	Eye *eyes = (Eye *)c.scratch();
	bool old = t < SHUT;
	const uint8_t (*p)[2] = pointsOf(old ? flipFrom[d] : shapes[d]);
	// All of them look at the same thing, that goes past the displays and back. Now and then it's you.
	int32_t lap = (frame * 6) % 3800, tx = (lap < 1900 ? lap - 250 : 3550 - lap) - d * PITCH, ty = 120 + wave((uint8_t)(frame * 3)) / 3;
	bool you = (frame / 90) % 4 == 3;
	uint8_t n = 0;
	int32_t far = 99;
	for (int32_t i = 0; p != nullptr && i < POINTS && n < MOST; i++) {
		int32_t px = p[i][0] * 8, py = (p[i][1] - 4) * 8;
		int32_t step = i == 0 ? 99 : size(p[i][0] - p[i - 1][0]) + size(p[i][1] - p[i - 1][1]);
		far += step > 14 ? 99 : rootOf((p[i][0] - p[i - 1][0]) * (p[i][0] - p[i - 1][0]) * 16 + (p[i][1] - p[i - 1][1]) * (p[i][1] - p[i - 1][1]) * 16) / 4;
		if (far < 25) {
			continue;
		}
		bool taken = false;		// Where strokes cross there's one already
		for (uint8_t k = 0; k < n; k++) {
			int32_t ax = (eyes[k].x - px) / 8, ay = (eyes[k].y - py) / 8;
			taken |= ax * ax + ay * ay < 440;
		}
		if (taken) {
			continue;
		}
		far = 0;
		uint32_t s = chance(n, d + 3);
		int32_t r = 98 + s % 20, open = 8;
		if (old) {
			open = 6 - t * 2 - (n & 1);
		} else if (t < SHUT + 16) {			// They open one by one
			open = t - SHUT - (int32_t)(s >> 7 & 7);
		} else {
			int32_t blink = (frame + (s >> 3)) % (170 - more(110));
			open = blink < 3 ? 6 - blink * 3 : blink < 6 ? (blink - 3) * 4 : 8;
		}
		open = within(open, 0, 8);
		int32_t dx = you ? 0 : tx * 8 - px, dy = you ? 0 : ty * 8 - py, length = most(rootOf(dx * dx + dy * dy), 1), reach = least(length / 8, r / 3);
		eyes[n++] = { (int16_t)px, (int16_t)py, (int16_t)r, (int16_t)(r * open * 7 / 64), (int16_t)(dx * reach / length), (int16_t)(dy * reach / length * 3 / 4), (uint8_t)((s >> 11) % 3 == 0 ? 3 : (s >> 11) % 3 == 1 ? 1 : 0) };
	}
	for (int32_t y = 0; y < HEIGHT; y++) {
		c.fill(y < 200 ? 4 : 4 + (y - 200) / 6);
		int32_t line = y * 8 + 4;
		for (uint8_t k = 0; k < n; k++) {
			const Eye &e = eyes[k];
			int32_t dy = line - e.y;
			if (size(dy) >= e.r + 16) {
				continue;
			}
			c.oval(e.x, e.y, e.r + 18, e.r * 7 / 8 + 14, y, 14);
			c.oval(e.x, e.y, e.r + 6, e.r * 7 / 8 + 2, y, 30 + (dy < 0 ? 10 : 0));		// The lids
			if (e.tall < 6 || size(dy) >= e.tall) {
				continue;
			}
			int32_t half = e.r * rootOf(e.tall * e.tall - dy * dy) / e.tall;
			c.span(e.x - half, e.x + half, dy < -e.tall / 2 ? 110 : 168);
			auto inside = [&](int32_t x, int32_t yy, int32_t rx, int32_t ry, uint8_t i) {		// Only where the lids are open
				int32_t ay = line - yy;
				if (size(ay) < ry) {
					int32_t h = rx * rootOf(ry * ry - ay * ay) / ry;
					c.span(most(x - h, e.x - half), least(x + h, e.x + half), i);
				}
			};
			int32_t x = e.x + e.dx, yy = e.y + e.dy, iris = e.r * 5 / 8;
			inside(x, yy, iris + 6, iris + 6, 22);
			inside(x, yy, iris, iris, brightOf(e.hue, 2));
			inside(x, yy + iris / 3, iris * 3 / 4, iris / 2, brightOf(e.hue, 4));
			inside(x, yy, e.hue == 0 ? iris / 2 : iris / 4, iris * 4 / 5, 0);
			inside(x - iris / 2, yy - iris / 2, iris / 4, iris / 4, 199);
		}
		c.put(y);
	}
}

// ---- A spider for each digit ----

void LiveClock::drawCobweb(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t TORN = 5;
	Pen *pens = (Pen *)c.scratch();
	Pen &old = pens[0], &pen = pens[1];
	bool falls = t < TORN + 8 && pointsOf(flipFrom[d]) != nullptr;
	old.trace(falls ? flipFrom[d] : ' ', 67, 134, 256, 256);
	pen.trace(shapes[d], 67, 134, 256, 256);
	uint8_t done = pen.n ? written(d, TORN, 12, 60) : 0;
	for (uint8_t i = 0; i < old.n; i++) {		// The old one tears, and hangs down
		int32_t late = most(t - (i % 7) / 2, 0);
		old.y[i] += late * late * 14;
		old.x[i] += wave((uint8_t)(i * 9 + t * 12)) * t / 60;
	}
	// The spider goes ahead of its thread. When it's done it climbs up, and sits there until it's needed. It never sits quite still.
	int32_t since_ = 0, x, y;
	if (done < POINTS && pen.n) {
		int32_t at = most(done, 1) - 1, comes = within((TORN - t) * 256 / TORN, 0, 256);
		x = pen.x[at];
		y = pen.y[at] - comes * pen.y[at] / 256;
	} else {
		since_ = most(t - TORN - (lives[d] < 40 ? 12 : lives[d] < 300 ? 36 : 60), 0);
		int32_t hangs = 150 + wave((uint8_t)(frame + d * 40)) * (30 + more(170)) / 256, k = gently(since_, 26);
		if (pen.n) {
			x = pen.x[POINTS - 1] + (67 * 8 - pen.x[POINTS - 1]) * k / 256;
			y = pen.y[POINTS - 1] + (hangs - pen.y[POINTS - 1]) * k / 256;
		} else {
			x = 67 * 8;
			y = hangs;
		}
	}
	bool walks = done < POINTS || since_ < 26;
	c.moves(falls ? 0 : 0, falls ? HEIGHT * 8 : y + 330);
	uint8_t look = c.look((uint8_t)shapes[d] | (uint32_t)done << 8);
	int32_t of, dew = lifeOf(d, &of) * (of < 30 ? 8 : 26) / 256;		// The longer it hangs there, the more dew is on it

	// Its legs: from the body to a knee and from there to a foot
	int16_t legs[8][4];
	for (uint8_t k = 0; k < 8; k++) {
		int32_t side = k < 4 ? -1 : 1, i = k & 3, swing = walks ? wave((uint8_t)(frame * 38 + (i * 64 + (k < 4 ? 0 : 128)))) / 9 : wave((uint8_t)(frame * 3 + k * 70)) / 40;
		static const int16_t kneeX[4] = { 120, 150, 145, 110 }, kneeY[4] = { -170, -90, -20, 40 }, footX[4] = { 170, 250, 250, 170 }, footY[4] = { -290, -120, 110, 240 };
		legs[k][0] = x + side * kneeX[i];
		legs[k][1] = y + kneeY[i] + swing / 2;
		legs[k][2] = x + side * (footX[i] + swing / 2);
		legs[k][3] = y + footY[i] + swing;
	}
	for (int32_t line = 0; line < HEIGHT; line++) {
		if (c.same(line, look, c.moved(line) || done < POINTS)) {
			continue;
		}
		c.clouds(line, 6, 5, d * WIDTH);
		for (int32_t i = 0; i < WIDTH; i++) {
			c.pixels[i] = colors[within(8 + (c.noise[i] >> 4) + (HEIGHT - line) / 12, 0, 59)];
		}
		// The big web behind it all: threads from one point, and rings of straight pieces between them
		int32_t cx = (DISPLAYS * WIDTH / 2 - d * WIDTH) * 8, cy = -20 * 8;
		c.cover.clear();
		for (uint8_t k = 1; k < 10; k++) {
			uint8_t a = k * 128 / 10, b = (k + 1) * 128 / 10;
			int32_t ax = wave((uint8_t)(a + 64)), ay = wave(a), bx = wave((uint8_t)(b + 64)), by = wave(b);
			c.line(cx, cy, cx + ax * 16, cy + ay * 16, 3, line);
			for (uint8_t r = 2; r < 15; r++) {
				c.line(cx + ax * r, cy + ay * r, cx + bx * r, cy + by * r, 3, line);
			}
		}
		c.paint(118, 3);
		auto goes = [](const Pen &p, int32_t i, int32_t &dx, int32_t &dy) {		// Which way, over a longer stretch: that's smoother
			int32_t a = i, b = i;
			while (a > 0 && i - a < 4 && !jumps(p, a - 1, a)) {
				a--;
			}
			while (b + 1 < p.n && b - i < 4 && !jumps(p, b, b + 1)) {
				b++;
			}
			dx = p.x[b] - p.x[a];
			dy = p.y[b] - p.y[a];
			int32_t length = most(rootOf(dx * dx + dy * dy), 1);
			dx = dx * 64 / length;
			dy = dy * 64 / length;
		};
		auto silk = [&](const Pen &p, uint8_t to) {
			for (uint8_t pass = 0; pass < 2; pass++) {
				c.cover.clear();
				for (int32_t i = 0; i + 1 < to; i++) {
					if (size(p.y[i] - line * 8) > 260 || jumps(p, i, i + 1)) {
						continue;
					}
					int32_t dx, dy;
					goes(p, i, dx, dy);
					int32_t w = 52 + wave((uint8_t)(i * 24)) / 40, ax = p.x[i] - dy * w / 64, ay = p.y[i] + dx * w / 64, bx = p.x[i] + dy * w / 64, by = p.y[i] - dx * w / 64;
					if (pass == 0) {		// From side to side
						c.line(ax, ay, bx + dx, by + dy, 6, line);
						c.line(bx, by, ax + dx, ay + dy, 5, line);
					} else {
						int32_t ex, ey;
						goes(p, i + 1, ex, ey);
						int32_t v = 52 + wave((uint8_t)(i * 24 + 24)) / 40;
						c.line(ax, ay, p.x[i + 1] - ey * v / 64, p.y[i + 1] + ex * v / 64, 11, line);
						c.line(bx, by, p.x[i + 1] + ey * v / 64, p.y[i + 1] - ex * v / 64, 11, line);
						c.line(p.x[i], p.y[i], p.x[i + 1], p.y[i + 1], 11, line);
					}
				}
				c.paint(pass ? 196 : 162, pass ? 8 : 6);
			}
		};
		silk(old, old.n);
		silk(pen, done);
		for (int32_t k = 0; k < dew && done == POINTS; k++) {
			uint32_t s = chance(k, d + 60);
			int32_t i = s % POINTS;
			c.disc(pen.x[i] + (int32_t)(s >> 8 & 63) - 32, pen.y[i] + (int32_t)(s >> 14 & 63) - 32, 16 + (s >> 20) % 12, line, 199);
		}
		if (c.moved(line)) {
			if (done == POINTS || t < TORN) {		// It hangs on a thread
				c.cover.clear();
				c.line(x, 0, x, y, 4, line);
				c.paint(170, 6);
			}
			c.cover.clear();
			for (uint8_t k = 0; k < 8; k++) {
				c.line(x, y - 30, legs[k][0], legs[k][1], 17, line);
				c.line(legs[k][0], legs[k][1], legs[k][2], legs[k][3], 12, line);
			}
			c.paint(64);
			c.oval(x, y + 70, 108, 124, line, 62);
			c.oval(x - 26, y + 40, 52, 62, line, 76);
			c.oval(x, y - 62, 66, 60, line, 66);
			c.oval(x, y + 82, 24, 40, line, brightOf(0, 2));		// The mark on its back
			c.disc(x - 24, y - 84, 14, line, brightOf(0, 4));
			c.disc(x + 24, y - 84, 14, line, brightOf(0, 4));
		}
		c.put(line);
	}
}

// ---- Gravestones, and who's under them ----

// The letters are outlines: every edge a row crosses, from left to right, is where it goes in or out of them
struct Letters {
	int16_t x[80], y[80];
	uint8_t n = 0, starts[10];		// In 1/8 pixel
	bool first[80];
	void set(char glyph) {
		int32_t i = glyph >= '0' && glyph <= '9' ? glyph - '0' : glyph == ':' ? 10 : glyph == 'a' ? 11 : glyph == 'p' ? 12 : -1;
		n = i < 0 ? 0 : creepsterFrom[i + 1] - creepsterFrom[i];
		for (uint8_t k = 0; k < n; k++) {
			const uint8_t *p = creepsterPoints[creepsterFrom[i] + k];
			first[k] = p[0] & 1;
			x[k] = (p[0] & 254) * 4;
			y[k] = p[1] * 4;
		}
	}
	// Where a row crosses the outline, in order. dx is added to all of them.
	ONE_COPY uint8_t cross(int32_t line, int16_t *at) const {
		uint8_t many = 0;
		int32_t py = line * 8 + 4;
		for (uint8_t k = 0, from = 0; k < n; k++) {
			from = first[k] ? k : from;
			uint8_t next = k + 1 < n && !first[k + 1] ? k + 1 : from;
			if ((y[k] <= py) != (y[next] <= py) && many < 14) {
				int32_t v = x[k] + (int32_t)(x[next] - x[k]) * (py - y[k]) / (y[next] - y[k]), i = many++;
				for (; i > 0 && at[i - 1] > v; i--) {
					at[i] = at[i - 1];
				}
				at[i] = v;
			}
		}
		return many & ~1;
	}
};

// A gravestone's left and right edge on a row, in 1/8 pixel from its middle. None are the same.
static bool stoneAt(uint8_t shape, int32_t line, int32_t &left, int32_t &right) {
	const int32_t W = 52;
	int32_t half = W;
	if (line < 22) {
		return false;
	}
	switch (shape) {
		case 1:			// Pointed, as a church window
			half = line < 74 ? least(W, rootOf(110 * 110 - (122 - line) * (122 - line)) - 58 + 30) : W;
			half = line < 74 ? within(rootOf((line - 21) * 52 * 52 / 53), 0, W) : W;
			break;
		case 2:			// With shoulders
			half = line < 40 ? rootOf(most(30 * 30 - (52 - line) * (52 - line), 0)) : line < 48 ? 28 : line < 56 ? 28 + rootOf(most(24 * 24 - (56 - line) * (56 - line) * 9, 0)) : W;
			break;
		case 4:			// Square, but for the corner that broke off
			if (line < 28) {
				return false;
			}
			left = -W * 8;
			right = line < 62 ? (W - 34 + (line - 28)) * 8 + (int32_t)(chance(line / 3, 9) % 22) : W * 8;
			return true;
		default:		// Round
			half = line < 74 ? rootOf(W * W - (74 - line) * (74 - line)) : W;
	}
	left = -half * 8;
	right = half * 8;
	return half > 1;
}

void LiveClock::drawGraves(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const int32_t SOIL = 208, LEFT = 25, TOP = 62;		// Of the letters' box
	struct Hand {
		int16_t base, ex, ey, wx, wy, ux, uy, curl, scale;		// Where it's in the ground, elbow, wrist, and which way it points, 64 long
	};
	struct Branch {
		int16_t x0, y0, x1, y1, r;
	};
	struct Scratch {
		Letters now, old;
		Hand hands[8];
		Branch branches[40];
		uint8_t busy[HEIGHT / 8 + 1];
		uint16_t bones;
	};
	static_assert(SCRATCH >= sizeof(Scratch), "Scenes need more memory");
	Scratch &s = *(Scratch *)c.scratch();
	int32_t of, life = lifeOf(d, &of), remains = (255 - life) * of * 25 / 256;		// Frames until it goes
	bool quick = lives[d] < 40;
	const int32_t GRAB = quick ? 4 : 12, DRAG = quick ? 13 : 46, BURNS = quick ? 7 : 30, BURNT = quick ? 13 : 62;

	// The old one is pulled down, in jerks if there's time for it, and leans to whoever pulls hardest
	bool drags = t < DRAG + 6;
	int32_t pull = !drags || t < GRAB ? 0 : (t - GRAB + 1) * 256 / (DRAG - GRAB);
	int32_t down = pull * pull * 190 / 65536 + (quick || pull == 0 || pull > 240 ? 0 : wave((uint8_t)(t * 22)) / 60), burns = t < BURNS ? 0 : within((t - BURNS + 1) * 256 / (BURNT - BURNS), 0, 256);
	uint32_t which = chance((uint8_t)flipFrom[d] * 8 + hues[d], d * 31 + (uint8_t)shapes[d]);
	int32_t lean = ((int32_t)(which >> 9 & 63) - 32) * pull / 256;
	s.now.set(shapes[d]);
	s.old.set(drags ? flipFrom[d] : ' ');
	for (uint8_t k = 0; k < s.now.n; k++) {
		s.now.x[k] += LEFT * 8;
		s.now.y[k] += TOP * 8;
	}
	for (uint8_t k = 0; k < s.old.n; k++) {
		int32_t x = s.old.x[k] - 42 * 8, y = s.old.y[k] - 54 * 8;
		s.old.x[k] = (LEFT + 42) * 8 + x - y * lean / 128;
		s.old.y[k] = (TOP + 54 + down) * 8 + y + x * lean / 128 + (y > 0 ? y * pull / 1400 : 0);		// It gives a little
	}

	// Hands: those that drag the digit away, each time from other places, and those that only feel around
	uint8_t many = 0;
	__builtin_memset(s.busy, 0, sizeof(s.busy));
	auto stir = [&](int32_t from, int32_t to) {
		for (int32_t y = most(from, 0); y <= least(to, HEIGHT - 1); y++) {
			s.busy[y >> 3] |= 1 << (y & 7);
		}
	};
	auto reach = [&](int32_t base, int32_t tx, int32_t ty, int32_t out, int32_t curl, int32_t scale) {		// How far out, up to 256
		int32_t gx = base, gy = SOIL * 8 + 200, x = gx + (tx - gx) * out / 256, y = gy + (ty - gy) * out / 256, dx = x - gx, dy = y - gy, l = most(rootOf(dx * dx + dy * dy), 1);
		int32_t bend = base < 67 * 8 ? -1 : 1;
		Hand &h = s.hands[many++];
		h.base = base;
		h.wx = x;
		h.wy = y;
		h.ex = gx + dx / 2 - dy * bend * least(l, 500) / l / 6;
		h.ey = gy + dy / 2 + dx * bend * least(l, 500) / l / 6;
		dx = x - h.ex;
		dy = y - h.ey;
		l = most(rootOf(dx * dx + dy * dy), 1);
		h.ux = dx * 64 / l;
		h.uy = dy * 64 / l;
		h.curl = curl;
		h.scale = scale;
		stir((y - 300) / 8, SOIL + 10);
	};
	if (drags && s.old.n) {
		uint8_t all = quick ? 2 + (which >> 20) % 2 : 4;
		for (uint8_t k = 0; k < all; k++) {
			uint32_t r = chance(which, k + 3);
			int32_t base = quick ? (8 + (int32_t)(r >> 3) % 119) * 8 : (16 + k * 34 + (int32_t)(r >> 3) % 14) * 8;
			// Somewhere on the digit, not too high
			int32_t i = r % s.old.n;
			for (uint8_t more_ = 0; more_ < 6 && s.old.y[i] - down * 8 < (TOP + 34) * 8; more_++) {
				i = (i + 7) % s.old.n;
			}
			int32_t out = t < GRAB ? 256 * (t + 1) / GRAB : 256, tx = s.old.x[i], ty = s.old.y[i] + 110;
			if (t >= DRAG) {
				ty += (t - DRAG) * 160;
			}
			reach(base, tx, ty, quick ? out : gently(out, 256), t < GRAB ? 10 : 120, quick ? 190 : 170);
		}
	}
	if (!quick) {
		for (uint8_t k = 0; k < 2 + (clarity > 50); k++) {
			uint32_t at = frame + d * 131 + k * 173, turn = at / 340, r = chance(turn, d * 8 + k);
			int32_t into = at % 340, comes = into < 130 ? gently(into, 130) : into < 220 ? 256 : 256 - gently(into - 220, 110);
			if ((int32_t)(r % 3) >= 1 + more(2) + (k == 0) || comes < 4 || drags) {
				continue;
			}
			// They know when it's time
			int32_t eager = within(75 - remains, 0, 75) * 5, base = (12 + (int32_t)(r >> 4) % 110) * 8, high = 150 + (int32_t)(r >> 12) % 220 + eager;
			reach(base, base + ((int32_t)(r >> 20) % 160 - 80) + wave((uint8_t)(at * 2)) / 8, SOIL * 8 + 60 - high, comes, 50 + wave((uint8_t)(at * 5)) / 5, 180);
		}
	}
	if (t < BURNT + 2 || drags) {
		stir(TOP - 8, SOIL + 8);
	}

	// A bat has its place on one of the stones. After a while it takes another.
	const int32_t STAYS = 700, FLIES = 70;
	uint32_t trip = frame / STAYS;
	auto seat = [](uint32_t n) { return (int32_t)(n == 0 ? 1 : (chance(n, 3) % 3 + n * 2) % DISPLAYS); };
	int32_t into = frame % STAYS, here = seat(trip), there = seat(trip + 1), bx = 67 * 8, by = 0, open = 0, flap = 0;
	auto perch = [](int32_t d) { return d == 4 ? 24 : 18; };
	bool bat = false;
	if (into < STAYS - FLIES) {
		bat = here == d;
		by = perch(here) * 8 - 10;
		bx = here == 4 ? 48 * 8 : 67 * 8;
		int32_t stretch = (into + 60) % 260;		// It stretches its wings
		open = stretch < 40 ? least(stretch, 40 - stretch) * 12 : 0;
		open = least(open, 200);
		flap = open > 0 ? wave((uint8_t)(into * 30)) / 3 : 0;
	} else {
		int32_t k = into - (STAYS - FLIES), way = (there - here) * PITCH;
		int32_t gx = here * PITCH * 8 + 67 * 8 + way * 8 * gently(k, FLIES) / 256;
		bx = gx - d * PITCH * 8;
		by = (20 + wave((uint8_t)(k * 128 / FLIES)) / 40) * 8 + wave((uint8_t)(k * 34)) / 12;
		bat = bx > -300 && bx < WIDTH * 8 + 300;
		open = 256;
		flap = wave((uint8_t)(k * 44));
	}
	if (bat && (open > 0 || into % 90 < 6)) {
		stir(by / 8 - 42, by / 8 + 36);
	}

	// A dead tree on some of the displays, that's bent by the wind that isn't there
	uint8_t twigs = 0;
	bool tree = d % 3 != 1;
	if (tree) {
		int32_t side = d & 1 ? 1 : -1, x = side > 0 ? 122 * 8 : 12 * 8, y = (SOIL + 4) * 8;
		int16_t from[12][4];		// Where, which way and how thick
		uint8_t first = 0, last = 1;
		from[0][0] = x;
		from[0][1] = y;
		from[0][2] = 192 - side * 4;
		from[0][3] = 40;
		while (first < last && twigs < 34) {
			int32_t px = from[first % 12][0], py = from[first % 12][1], a = from[first % 12][2], r = from[first % 12][3];
			first++;
			for (uint8_t part = 0; part < 3 && twigs < 34; part++) {
				uint32_t q = chance(first * 5 + part, d + 61);
				a += (int32_t)(q % 27) - 13;
				int32_t l = r * 5 + 50, nx = px + wave((uint8_t)(a + 64)) * l / 256, ny = py + wave((uint8_t)a) * l / 256;
				s.branches[twigs++] = { (int16_t)px, (int16_t)py, (int16_t)nx, (int16_t)ny, (int16_t)most(r / 4 + 1, 4) };
				px = nx;
				py = ny;
				r = r * 7 / 8;
				if (r > 9 && last - first < 11) {
					int16_t *to = from[last++ % 12];
					to[0] = px;
					to[1] = py;
					to[2] = a + ((q >> 8 & 1) ? 26 + (q >> 10) % 16 : -26 - (int32_t)((q >> 10) % 16));
					to[3] = r * 5 / 8;
				}
			}
		}
	}

	int32_t flicker = (wave((uint8_t)(frame / 8 * 14 + d * 70)) + wave((uint8_t)(frame / 8 * 37))) / 80;		// It isn't a lamp
	bool pumpkin = d % 5 == 3, winks = into % 90 < 3;
	uint8_t look = c.look((uint8_t)shapes[d] | (uint32_t)(bat && open == 0) << 8 | (uint32_t)here << 9);
	uint16_t drift = frame / 4;
	const int32_t MOONX = d == 1 ? 100 : -999, MOONY = 50, MOON = 44;
	for (int32_t y = 0; y < HEIGHT; y++) {
		bool fog = y > SOIL - 34;
		uint8_t key = s.busy[y >> 3] >> (y & 7) & 1 ? 0 : fog ? 121 + drift % 120 : y > TOP - 6 ? 121 + flicker + 20 : look;
		if (c.same(y, key)) {
			continue;
		}
		if (y < SOIL + 5) {
			// The night, that gets sickly down there, and the moon behind the clouds
			c.clouds(y * 2, 5, 9, d * WIDTH);
			int32_t my = y - MOONY, half = size(my) < MOON ? rootOf(MOON * MOON - my * my) : 0, halo = MOON + 26;
			for (int32_t x = 0; x < WIDTH; x++) {
				int32_t cloud = c.noise[x], v = 9 + y * 26 / SOIL + (cloud >> 5) - 3, mx = x - MOONX, r = mx * mx + my * my;
				if (r < halo * halo) {
					if (size(mx) < half) {
						static const int8_t craters[6][3] = { { -18, -14, 9 }, { 8, -24, 6 }, { 16, 6, 12 }, { -12, 16, 7 }, { -30, 4, 5 }, { 4, 30, 6 } };
						int32_t crater = 0;
						for (const int8_t *k : craters) {
							int32_t cx = mx - k[0], cy = my - k[1], away = cx * cx + cy * cy;
							crater = away < k[2] * k[2] ? (away > (k[2] - 2) * (k[2] - 2) && cx + cy > 0 ? 1 : 4) : crater;
						}
						v = cloud > 150 ? 46 - (cloud - 150) / 9 : 58 - (r > (MOON - 3) * (MOON - 3) ? 3 : 0) - crater;
					} else {
						v += (halo * halo - r) / 340;
						v = least(v, 39);
					}
				} else {
					v = least(v, 39);
				}
				c.pixels[x] = colors[most(v, 0)];
			}
			c.cover.clear();
			for (uint8_t k = 0; k < twigs; k++) {
				const Branch &b = s.branches[k];
				c.line(b.x0, b.y0, b.x1, b.y1, b.r, y);
			}
			if (y > 158) {		// An iron fence
				int32_t tip = y - 158;
				for (int32_t x = 8 - (d * WIDTH) % 17; x < WIDTH; x += 17) {
					int32_t w = tip < 9 ? least(tip, (9 - tip) * 2) * 5 + 4 : 7;
					c.cover.run(x * 8 - w, x * 8 + w);
				}
				if (size(y - 173) < 2 || size(y - 200) < 2) {
					c.cover.run(0, WIDTH * 8);
				}
			}
			c.paint(0);

			// The stone
			int32_t left, right;
			const int32_t MID = 67 * 8 + 4;
			if (stoneAt(d, y, left, right)) {
				c.span(MID + left - 10, MID + right + 34, 61);
				c.clouds(y, 3, 17, d * WIDTH);
				Grain grain(y, d + 3);
				int32_t l2, r2;
				bool top = !stoneAt(d, y - 4, l2, r2);
				l2 = top ? right : l2;
				for (int32_t x = most((MID + left) >> 3, 0); x < least((MID + right) >> 3, WIDTH); x++) {
					bool edge = x * 8 < MID + most(left, l2) + 30 || (top || x * 8 > MID + r2);
					int32_t v = (edge ? 100 : 84) + (c.noise[x] >> 4) - 8 + grain.next(5) - (y - 110) / 9;
					if (c.noise[x] > 176 - most(y - 150, 0) * 2 && y > 120) {		// Moss
						c.pixels[x] = colors[within(140 + (c.noise[x] - 120) / 11 + grain.next(3), 140, 153)];
						continue;
					}
					c.pixels[x] = colors[within(v, 60, 109)];
				}
				if (d != 4 && y < 62) {		// Somebody carved a skull in it
					const int32_t SX = 67 * 8 + 4, SY = 42 * 8;
					c.oval(SX, SY, 98, 88, y, 72);
					c.oval(SX + 6, SY + 7, 94, 84, y, 104);
					if (y > 47 && y < 58) {
						c.span(SX - 48, SX + 50, 102);
						for (int32_t k = -2; k <= 2 && y > 51; k++) {
							c.span(SX + k * 21 - 4, SX + k * 21 + 3, 66);
						}
					}
					c.oval(SX - 38, SY + 6, 27, 30, y, 62);
					c.oval(SX + 40, SY + 6, 27, 30, y, 62);
					c.oval(SX, SY + 46, 9, 15, y, 64);
				}
				c.cover.clear();		// Cracks
				for (uint8_t k = 0, n = d == 4 ? 2 : 1; k < n; k++) {
					int32_t px = MID + (k ? -400 : 380), py = (k ? 150 : 90) * 8;
					for (uint8_t part = 0; part < 5; part++) {
						uint32_t q = chance(part + k * 9, d + 40);
						int32_t nx = px + (k ? 1 : -1) * (int32_t)(20 + q % 70), ny = py + 30 + (int32_t)(q >> 8) % 90;
						c.line(px, py, nx, ny, 7 - part, y);
						px = nx;
						py = ny;
					}
				}
				c.paint(61, 7);

				int16_t at[14];
				if (burns > 0) {		// The letters are cut in it, and give light
					uint8_t n = s.now.cross(y, at);
					auto lay = [&](int32_t dx, int32_t more_, uint8_t color, uint8_t part) {
						c.cover.clear();
						for (uint8_t k = 0; k < n; k += 2) {
							c.cover.run(at[k] + dx - more_, at[k + 1] + dx + more_);
						}
						c.paint(color, part);
					};
					int32_t strong = burns / 32;
					lay(0, 44, 152 + flicker, strong * 3 / 8);
					lay(0, 22, 162 + flicker, strong * 4 / 8);
					lay(-9, 6, 60, strong);
					lay(3, 0, 178 + flicker * 2 + size(y - TOP - 54) / 8, strong);
				}
			}

			if (pumpkin && y > SOIL - 34) {
				const int32_t PX = 112 * 8, PY = (SOIL - 11) * 8;
				if (y < SOIL - 22) {
					c.span(PX - 10 + (SOIL - y - 22) * 3, PX + 18 + (SOIL - y - 22) * 4, 146);
				}
				c.oval(PX, PY, 150, 112, y, brightOf(1, 0));
				for (int32_t k = -2; k <= 2; k++) {
					c.oval(PX + k * 50, PY, 34, 108 - size(k) * 14, y, brightOf(1, 2 - (k > 0)));
				}
				uint8_t lit = brightOf(2, 3 + (flicker > 0));
				int32_t row = y - (SOIL - 17);
				if (row >= 0 && row < 5) {
					c.span(PX - 52 - row * 7, PX - 52 + row * 7, lit);
					c.span(PX + 52 - row * 7, PX + 52 + row * 7, lit);
				}
				row = y - (SOIL - 9);
				if (row >= 0 && row < 6) {
					int32_t w = 84 - row * row * 2;
					c.span(PX - w, PX + w, lit);
					if (row < 2) {
						c.span(PX - 30, PX - 14, brightOf(1, 1));
						c.span(PX + 24, PX + 40, brightOf(1, 1));
					} else if (row > 3) {
						c.span(PX - 6, PX + 12, brightOf(1, 1));
					}
				}
			}
			if (bat && size(y * 8 - by) < 340) {
				c.cover.clear();
				int32_t wide = 72 + open * 5 / 8, up = open > 0 ? -flap / 3 : 0;		// Its wings: an arm, a finger, and skin from there down
				for (int32_t e = -1; e <= 1; e += 2) {
					int32_t sx = bx + e * 38, sy = by - 29, hx = bx + e * (wide * 5 / 8 + 20), hy = by - 88 - open / 6 + up, tx = bx + e * (wide + 23), ty = by + 44 + up * 3 / 2;
					for (int32_t k = 0; k <= 8; k++) {		// The skin, from the arm down
						int32_t ax = sx + (hx - sx) * k / 8, ay = sy + (hy - sy) * k / 8, ex = bx + e * 23 + (tx - bx - e * 23) * k / 8, ey = by + 107 + (ty - by - 107) * k / 8 - (k & 3) * (4 - (k & 3)) * 5;
						c.line(ax, ay, ex, ey, open > 0 ? 17 : 8, y);
					}
					c.line(hx, hy, tx, ty, 7, y);
					c.line(sx, sy, hx, hy, 8, y);
				}
				c.paint(62);
				c.oval(bx, by + 35, 55, 90, y, 60);
				c.oval(bx - 4, by + 32, 38, 64, y, 63);
				c.disc(bx, by - 61, 52, y, 60);
				c.cover.clear();
				for (int32_t e = -1; e <= 1; e += 2) {
					c.line(bx + e * 29, by - 60, bx + e * 44, by - 142, 9, y);
					c.line(bx + e * 38, by - 60, bx + e * 44, by - 130, 16, y);
				}
				c.paint(60);
				if (!winks) {
					c.disc(bx - 22, by - 67, 16, y, brightOf(0, 3));
					c.disc(bx + 22, by - 67, 16, y, brightOf(0, 3));
				}
				c.span(bx - 14, y * 8 > by - 38 && y * 8 < by - 20 ? bx - 4 : bx - 14, 199);
				c.span(bx + 4, y * 8 > by - 38 && y * 8 < by - 20 ? bx + 14 : bx + 4, 199);
			}

			if (s.old.n && drags) {		// What they're dragging away still glows
				int16_t at[14];
				uint8_t n = s.old.cross(y, at);
				for (uint8_t pass = 0; pass < 3 && n > 0; pass++) {
					c.cover.clear();
					int32_t more_ = pass == 0 ? 26 : pass == 1 ? 9 : 0;
					for (uint8_t k = 0; k < n; k += 2) {
						c.cover.run(at[k] - more_, at[k + 1] + more_);
					}
					c.paint(pass == 0 ? 160 : pass == 1 ? 141 : 186 - pull / 14, pass == 0 ? 3 : 8);
				}
			}
			for (uint8_t i = 0; i < many; i++) {		// Bones: an arm, a wrist and five fingers of two pieces
				const Hand &h = s.hands[i];
				if (least(h.wy, h.ey) - 330 > y * 8) {
					continue;
				}
				auto px = [&](int32_t side, int32_t on) { return h.wx + (on * h.ux - side * h.uy) / 64 * h.scale / 256; };
				auto py = [&](int32_t side, int32_t on) { return h.wy + (on * h.uy + side * h.ux) / 64 * h.scale / 256; };
				for (uint8_t pass = 0; pass < 2; pass++) {
					c.cover.clear();
					int32_t r = (pass ? 19 : 31) * h.scale / 256 + (pass ? 0 : 3);
					for (int32_t e = -1; e <= 1; e += 2) {
						c.line(h.base + e * 14, SOIL * 8 + 200, h.ex + e * 12, h.ey, r + 2, y);
						c.line(h.ex + e * 12, h.ey, px(e * 20, 0), py(e * 20, 0), r, y);
					}
					c.line(px(-52, 14), py(-52, 14), px(52, 14), py(52, 14), r + 9, y);
					for (int32_t k = -2; k <= 2; k++) {
						int32_t root = k * 30, knee = root + k * 32, on = 190 - size(k) * 30 - (k == -2 ? 60 : 0), tip = knee + k * 6 - k * h.curl / 5, end = on + 160 - h.curl - size(k) * 18;
						c.line(px(root, 14), py(root, 14), px(knee, on), py(knee, on), r, y);
						c.line(px(knee, on), py(knee, on), px(tip, end), py(tip, end), r - 2, y);
						int32_t qx = px(knee, on), qy = py(knee, on);
						if (size(y * 8 + 4 - qy) < r + 3) {
							c.cover.run(qx - r - 3, qx + r + 3);
						}
					}
					c.paint(pass ? 107 : 62);
				}
			}
		}
		if (y >= SOIL - 9) {			// Earth, with a ragged edge, and heaped up where somebody comes out
			c.clouds(y, 3, 29, d * WIDTH);
			int32_t heap[8];
			for (uint8_t i = 0; i < many; i++) {
				heap[i] = s.hands[i].base >> 3;
			}
			for (int32_t x = 0; x < WIDTH; x++) {
				int32_t high = (int32_t)(chance((d * WIDTH + x) / 4, 3) % 7) - 4;
				for (uint8_t i = 0; i < many; i++) {
					int32_t off = size(x - heap[i]);
					high -= off < 14 ? (14 - off) / 2 : 0;
				}
				if (y - SOIL > high) {
					c.pixels[x] = colors[within(118 + (c.noise[x] >> 4) - (y - SOIL) / 5, 110, 139)];
				}
			}
		}
		if (drags && s.old.n && t >= GRAB && y > SOIL - 46) {		// It throws up some
			for (uint8_t k = 0; k < 14; k++) {
				uint32_t q = chance(k, t / 7 + d * 8);
				int32_t a = t % 7, ey = SOIL + 2 - a * (8 + (int32_t)(q & 7)) / 2 + a * a, ex = 14 + (q >> 5) % 107;
				c.disc(ex * 8, ey * 8, 10 + (q >> 12) % 9, y, 126);
			}
		}
		if (fog) {
			c.clouds(y * 3, 5, 41, d * WIDTH + drift);
			int32_t much = least((y - SOIL + 34) * 5, 150);
			for (int32_t x = 0; x < WIDTH; x++) {
				int32_t part = (c.noise[x] - 90) * much >> 11;
				if (part > 0) {
					c.dot(x, 39, least(part, 5));
				}
			}
		}
		c.put(y);
	}
}

// ---- Slime mould, that finds the shortest way to all of its food ----

// Physarum is a net of fine yellow veins, and nobody draws them: they come about. Many small things run over the agar, leave a trail,
// and turn to where the trail is strongest ahead of them. What's used gets thicker, and what isn't fades. That's how it's simulated
// too (Jeff Jones, 2010), on cells of 2 x 2 pixels in the map of wireOf(). Here the digit is laid out in oat flakes, as they do in the
// lab, and the mould smells more and more of what lies along it. So first it spreads over everything, then only what leads
// from flake to flake is left.
struct Crawler {
	uint8_t x, y, heading;		// On which cell
};
static const uint8_t FLAKES = 16;
static int32_t flakeAt(uint8_t k) { return k * (POINTS - 1) / (FLAKES - 1); }

HOT_ONE void LiveClock::stepSlime(uint8_t d) {
	const int32_t ACROSS = WIRE_COLUMNS, DOWN = WIRE_ROWS, FAR = 3, FADES = 234, NEAR = ACROSS / 2 * DOWN / 2 / 8, CRAWLERS = (sizeof(particles[d]) - NEAR) / (sizeof(Crawler));
	Crawler *all = (Crawler *)particles[d];
	uint8_t *near = (uint8_t *)(all + CRAWLERS);		// A bit for every 2 x 2 cells: whether the digit is there
	uint8_t *trail = wireOf(d), t = ages[d];
	const uint8_t (*p)[2] = pointsOf(shapes[d]);
	bool quick = lives[d] < 40, first = !masked[d], other = first || flipDrawn[d] != shapes[d];
	if (other) {
		__builtin_memset(near, 0, NEAR);
		for (uint8_t k = 0; p != nullptr && k < POINTS; k++) {
			for (int32_t y = (p[k][1] - 7) >> 2; y <= (p[k][1] + 7) >> 2; y++) {
				for (int32_t x = (p[k][0] - 7) >> 2; x <= (p[k][0] + 7) >> 2; x++) {
					int32_t i = y * (ACROSS / 2) + x;
					near[i >> 3] |= 1 << (i & 7);
				}
			}
		}
	}
	auto on = [&](int32_t x, int32_t y) {
		int32_t i = (y >> 1) * (ACROSS / 2) + (x >> 1);
		return near[i >> 3] >> (i & 7) & 1;
	};
	int32_t steps = first ? 60 : quick ? 4 : t < 150 || (frame & 1) ? 2 : 0, life = lifeOf(d);
	if (first) {
		__builtin_memset(trail, 0, WIRE_CELLS);
		masked[d] = true;
		flipDrawn[d] = shapes[d];
		for (int32_t i = 0; i < CRAWLERS; i++) {
			uint32_t s = chance(i, d + 7);
			all[i] = all[i].x + all[i].y + all[i].heading ? all[i] : Crawler { (uint8_t)((s & 0xfff) % ACROSS), (uint8_t)((s >> 12 & 0xfff) % DOWN), (uint8_t)(s >> 24) };
		}
	} else if (other) {
		flipDrawn[d] = shapes[d];
		// No time to look for a digit that's gone in a second: it's sent there
		for (int32_t i = 0; quick && p != nullptr && i < CRAWLERS * 3 / 4; i++) {
			uint32_t s = chance(i, frame);
			int32_t k = i * POINTS / (CRAWLERS * 3 / 4), next = k + 1 < POINTS ? k + 1 : k;
			all[i].x = within(p[k][0] / 2 + (int32_t)(s & 3) - 1, 0, ACROSS - 1);
			all[i].y = within(p[k][1] / 2 + (int32_t)(s >> 10 & 3) - 1, 0, DOWN - 1);
			all[i].heading = (size(p[next][0] - p[k][0]) > size(p[next][1] - p[k][1]) ? 0 : 64) + (s >> 20 & 128) + (s >> 22 & 31) - 16;
		}
		for (int32_t i = 0; quick && i < WIRE_CELLS; i++) {
			trail[i] = trail[i] * 3 >> 3;
		}
	}
	// It lets go of the last digit and spreads
	bool spreads = !quick && t < (lives[d] < 300 ? 14 : 40);
	int32_t smell = p == nullptr ? 0 : quick ? 40 : 16 + life * 34 / 256, thin = 16 + more(5) - life * 10 / 256;
	for (int32_t step = 0; step < steps; step++) {
		uint32_t luck = chance(frame, d * 64 + step);
		for (uint8_t k = 0; k < POINTS && smell > 0; k++) {
			uint8_t &cell = trail[within(p[k][1] >> 1, 0, DOWN - 1) * ACROSS + (p[k][0] >> 1)];
			cell = least(cell + smell, 255);
		}
		for (int32_t i = 0; i < CRAWLERS; i++) {
			Crawler &a = all[i];
			bool there = i % 3 == 0 && on(a.x, a.y);		// Two out of three only make the net: where the digit is it's too crowded for them
			int32_t full = there ? 130 : 44, far = i % 3 == 0 ? FAR : 2;
			auto smells = [&](uint8_t heading) -> int32_t {		// Too much of it, and there's no room for more
				int32_t x = a.x + ((wave((uint8_t)(heading + 64)) * far + 128) >> 8), y = a.y + ((wave(heading) * far + 128) >> 8);
				int32_t v = x < 0 || y < 0 || x >= ACROSS || y >= DOWN ? -1 : trail[y * ACROSS + x];
				return v > full ? 2 * full - v : v;
			};
			luck = luck * 1664525u + 1013904223u;
			int32_t ahead = smells(a.heading), left = smells(a.heading - 32), right = smells(a.heading + 32);
			if (spreads && (i & 3)) {		// These explore: away from where there's something already
				a.heading += (luck >> 24) % 21 - 10;
			} else if (left > ahead && right > ahead) {
				a.heading += luck >> 31 ? 30 : -30;
			} else if (left > ahead) {
				a.heading -= 30;
			} else if (right > ahead) {
				a.heading += 30;
			}
			// Less than a cell to the side is a cell to the side now and then
			int32_t x = a.x + ((wave((uint8_t)(a.heading + 64)) + (int32_t)(luck >> 8 & 255)) >> 8), y = a.y + ((wave(a.heading) + (int32_t)(luck >> 16 & 255)) >> 8);
			if (x < 0 || y < 0 || x >= ACROSS || y >= DOWN || (luck >> 4 & 0xfff) < (there ? 24u : 70u)) {		// Another one starts somewhere else: so there's always something new
				uint32_t s = chance(i, luck);
				a = { (uint8_t)((s & 0xfff) % ACROSS), (uint8_t)((s >> 12 & 0xfff) % DOWN), (uint8_t)(s >> 24) };
				continue;
			}
			a.x = x;
			a.y = y;
			uint8_t &cell = trail[y * ACROSS + x];
			cell = least(cell + (there ? 24 : thin), 255);
		}
		// It spreads a little, and fades: every other step will do for that
		if (step & 1) {
			continue;
		}
		uint8_t above[WIRE_COLUMNS], here[WIRE_COLUMNS];
		__builtin_memcpy(above, trail, ACROSS);
		for (int32_t y = 0; y < DOWN; y++) {
			uint8_t *row = trail + y * ACROSS;
			const uint8_t *below = y + 1 < DOWN ? row + ACROSS : row;
			__builtin_memcpy(here, row, ACROSS);
			for (int32_t x = 0; x < ACROSS; x++) {
				int32_t l = here[x > 0 ? x - 1 : x], r = here[x + 1 < ACROSS ? x + 1 : x], v = here[x] * 24 + (l + r + above[x] + below[x]) * 2;
				luck = luck * 1664525u + 1013904223u;		// Rounded by chance, or what's faint would be gone at once
				row[x] = (v * (here[x] > 60 ? 218 : FADES) + (int32_t)(luck >> 19)) >> 13;
			}
			__builtin_memcpy(above, here, ACROSS);
		}
	}
}

HOT_ONE void LiveClock::drawSlime(Canvas &c) {
	uint8_t d = c.display;
	const uint8_t *trail = wireOf(d);
	const uint8_t (*p)[2] = pointsOf(shapes[d]);
	uint8_t rows[3][WIDTH + 1], key = 121 + ((frame + d) / 3) % 120;		// It's never in a hurry
	int32_t ready = -1;
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, key)) {
			continue;
		}
		while (ready < y) {			// This one, and those two before it
			ready = most(ready + 1, y - 2);
			awayRow(trail, most(ready, 0), rows[(ready + 3) % 3]);
		}
		const uint8_t *here = rows[y % 3], *above = rows[(y + 1) % 3];
		Grain grain(y, d);
		for (int32_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[7 + grain.next(3)];
		}
		for (uint8_t k = 0; p != nullptr && k < FLAKES; k++) {		// Oats: ovals with a groove, each lying another way
			int32_t i = flakeAt(k), fx = p[i][0], fy = p[i][1], dy = y - fy;
			if (size(dy) > 7 || (k > 0 && size(fx - p[flakeAt(k - 1)][0]) + size(fy - p[flakeAt(k - 1)][1]) < 9)) {
				continue;
			}
			uint32_t s = chance(k + i, d + 12);
			int32_t cs = wave((uint8_t)(s + 64)), sn = wave((uint8_t)s);
			for (int32_t x = most(fx - 8, 0); x <= least(fx + 8, WIDTH - 1); x++) {
				int32_t dx = x - fx, u = (dx * cs + dy * sn) >> 6, v = (dy * cs - dx * sn) >> 6, r = u * u * 5 / 8 + v * v;		// In 1/4 pixel
				if (r < 420) {
					int32_t shade = 172 - (dx + dy) * 2 - (r > 330 ? 20 : 0) - (size(v) < 3 && size(u) < 20 ? 26 : 0) + (int32_t)(chance(x * 3 + y, k) % 9);
					c.dot(x, within(shade, 140, 199), r > 380 ? 5 : 8);
				}
			}
		}
		int32_t beat = y * 3 - frame * 2;
		for (int32_t x = 0; x < WIDTH; x++) {
			int32_t v = here[x];
			if (v < 12) {
				continue;
			}
			// A film where it's thin, a vein from about 60 on. It's wet: the side to the light shines.
			int32_t shine = (v - above[x > 1 ? x - 2 : 0]) / 5, tone = v < 60 ? 30 + v * 2 / 3 : 70 + least((v - 60) * 60 / 110, 60);
			tone += within(shine, -16, 16) + (v > 60 ? wave((uint8_t)(beat + x * 2)) >> 5 : 0);
			uint8_t part = v < 60 ? (v - 8) / 9 : 8;
			c.dot(x, within(tone, 30, 139), part);
		}
		c.put(y);
	}
}

// ---- Circles on circles, that draw the digit: a Fourier series ----

// Any line that comes back to where it started is a sum of circles, each turning a whole number of times. A digit is drawn there
// and back, so that it is one too. With two arms it's an egg, with ten you can read it, and with all of them it's sharp.
static const uint8_t SAMPLES = 96, PAIRS = 22;		// Of each number of turns there's one circle to the left and one to the right

// 1024 times the sine, with 8 * SAMPLES for a full turn
static int32_t sineOf(int32_t a) {
	static const int16_t quarter[25] = { 0, 67, 134, 200, 265, 329, 392, 453, 512, 569, 623, 675, 724, 770, 812, 851, 887, 918, 946, 970, 989, 1004, 1015, 1022, 1024 };
	a = ((a % (SAMPLES * 8)) + SAMPLES * 8) % (SAMPLES * 8);
	int32_t half = SAMPLES * 4, b = a % half, m = b > half / 2 ? half - b : b, k = m >> 3, part = m & 7;
	int32_t v = k >= 24 ? quarter[24] : (quarter[k] * (8 - part) + quarter[k + 1] * part) >> 3;
	return a >= half ? -v : v;
}

void LiveClock::drawFourier(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t LETS_GO = 4;
	bool old = t < LETS_GO;
	char glyph = old ? flipFrom[d] : shapes[d];
	struct Circle {
		int16_t x, y;		// Its arm at the start, in 1/32 pixel
	};
	Circle *circles = (Circle *)wireOf(d);		// There's no map here. First the middle, then for 1, 2, 3... turns to the left and to the right
	const uint8_t (*p)[2] = pointsOf(glyph);
	if (flipDrawn[d] != glyph || !masked[d]) {
		flipDrawn[d] = glyph;
		masked[d] = true;
		for (int32_t k = 0; p != nullptr && k <= PAIRS * 2; k++) {
			int32_t turns = k & 1 ? (k + 1) / 2 : -k / 2, sx = 0, sy = 0;
			for (int32_t i = 0; i < SAMPLES; i++) {
				int32_t at = glyph == '0' ? i : i < SAMPLES / 2 ? i * 2 : (SAMPLES - 1 - i) * 2 + 1, x = p[at][0] - 67, y = p[at][1] - 134;
				int32_t s = -sineOf(turns * i * 8), co = sineOf(turns * i * 8 + SAMPLES * 2);
				sx += x * co - y * s;
				sy += x * s + y * co;
			}
			circles[k] = { (int16_t)(sx / (SAMPLES * 32)), (int16_t)(sy / (SAMPLES * 32)) };
		}
	}
	// More and more of them join in: enough to read it at first, and after that all through its time
	int32_t life = old ? 255 : lifeOf(d), quick = lives[d] < 40 ? 8 : lives[d] < 300 ? 26 : 60, since_ = most(t - LETS_GO, 0);
	int32_t many = old ? PAIRS * 256 : least(since_ * 9 * 256 / quick, 9 * 256) + (since_ >= quick ? (PAIRS - 9) * most(life, lives[d] < 40 ? 255 : 0) : 0);
	many = within(many, 256, PAIRS * 256);
	// And they're out of step at first, as a pendulum of many parts that was let go
	int32_t wild = old ? (t + 1) * 40 : within((quick * 3 / 4 - since_) * 256 / quick, 0, 192);
	int32_t shivers = more(16);
	struct Dot {
		int16_t x, y;
	};
	Dot *line = (Dot *)c.scratch();
	Dot *arms = line + SAMPLES + 1;
	int32_t now = (int32_t)((frame * 5 + d * 130) % (SAMPLES * 8));		// Where they are: once around in six seconds
	auto at = [&](int32_t when, Dot *chain) {
		int32_t x = 67 * 32, y = 134 * 32;
		if (chain) {
			chain[0] = { (int16_t)((x + circles[0].x) / 4), (int16_t)((y + circles[0].y) / 4) };
		}
		for (int32_t k = 0; k <= PAIRS * 2; k++) {
			int32_t pair = (k + 1) / 2, part = k == 0 ? 256 : within(many - (pair - 1) * 256, 0, 256);
			if (part == 0) {
				break;
			}
			int32_t turns = k & 1 ? pair : -pair, a = turns * when;
			if (k > 0 && (wild || shivers)) {
				uint32_t s = chance(k, d + 80);
				a += ((int32_t)(s % (SAMPLES * 8)) - SAMPLES * 4) * wild / 256 + wave((uint8_t)(frame * 2 + s)) * shivers / 256;
			}
			int32_t si = sineOf(a), co = sineOf(a + SAMPLES * 2);
			x += ((circles[k].x * co - circles[k].y * si) >> 10) * part / 256;
			y += ((circles[k].x * si + circles[k].y * co) >> 10) * part / 256;
			if (chain) {
				chain[k + 1] = { (int16_t)(x / 4), (int16_t)(y / 4) };
			}
		}
		return Dot{ (int16_t)(x / 4), (int16_t)(y / 4) };
	};
	for (int32_t i = 0; p != nullptr && i <= SAMPLES; i++) {
		line[i] = at(i * 8, nullptr);
	}
	int32_t joints = p != nullptr ? least((many + 255) / 256, PAIRS) * 2 + 1 : 0;
	if (joints) {
		at(now, arms);
	}
	int32_t tip = now / 8;
	uint8_t bright[SAMPLES];		// It glows where it was just now
	for (int32_t i = 0; i < SAMPLES; i++) {
		int32_t ago = (tip - i + SAMPLES) % SAMPLES;
		bright[i] = ago < 22 ? 199 - ago * 3 / 2 : 166;
	}
	for (int32_t y = 0; y < HEIGHT; y++) {
		int32_t row = y * 8 + 4;
		// Graph paper
		bool rule = y % 15 == 0;
		for (int32_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[rule || (d * WIDTH + x) % 15 == 0 ? (y % 75 == 0 || (d * WIDTH + x) % 75 == 0 ? 50 : 42) : 14 + y / 12];
		}
		if (joints) {
			for (uint8_t pass = 0; pass < 2; pass++) {
				uint8_t was = 0;
				c.cover.clear();
				for (int32_t i = 0; i < SAMPLES; i++) {
					const Dot &a = line[i], &b = line[i + 1];
					if (row < least(a.y, b.y) - 50 || row > most(a.y, b.y) + 50) {
						continue;
					}
					uint8_t i_ = pass ? bright[i] : 130;
					if (i_ != was && was) {
						c.paint(was, pass ? 8 : 3);
						c.cover.clear();
					}
					was = i_;
					c.line(a.x, a.y, b.x, b.y, pass ? 27 : 46, y);
				}
				if (was) {
					c.paint(was, pass ? 8 : 3);
				}
			}
			// The circles, the larger ones, and the arms
			c.cover.clear();
			for (int32_t k = 1; k < joints && k <= 8; k++) {
				const Dot &a = arms[k], &b = arms[k + 1];
				int32_t dx = b.x - a.x, dy = b.y - a.y, r = rootOf(dx * dx + dy * dy), from = row - a.y;
				if (r > 40 && size(from) < r + 5) {
					int32_t out = rootOf((r + 5) * (r + 5) - from * from), in = size(from) < r - 5 ? rootOf((r - 5) * (r - 5) - from * from) : 0;
					c.cover.run(a.x - out, a.x - in);
					c.cover.run(a.x + in, a.x + out);
				}
			}
			c.paint(72, 4);
			c.cover.clear();
			for (int32_t k = 1; k < joints; k++) {
				c.line(arms[k].x, arms[k].y, arms[k + 1].x, arms[k + 1].y, k < 6 ? 10 : 7, y);
			}
			c.paint(84);
			for (int32_t k = 1; k < joints && k < 8; k++) {
				c.disc(arms[k].x, arms[k].y, 18, y, 96);
			}
			c.disc(arms[joints].x, arms[joints].y, 34, y, 199);
		}
		c.put(y);
	}
}

// ---- Foam, that never stops working ----

// Each bubble wants to be at its own place on the digit, and pushes away the others. It grows, until it pops and a small one comes
// in its place, and all around it move up. They're particles: x and y, at is its size now in 1/32 pixel, phase the size it goes to
// in 1/8 pixel, and pace how long it still has.
static const uint8_t BUBBLES = 64;

void LiveClock::stepFoam(uint8_t d) {
	Particle *all = particles[d];
	const uint8_t (*p)[2] = pointsOf(shapes[d]);
	uint8_t t = ages[d];
	int32_t many = 0;			// A long digit needs more of them than a short one
	for (int32_t i = 1; p != nullptr && i < POINTS; i++) {
		int32_t step = size(p[i][0] - p[i - 1][0]) + size(p[i][1] - p[i - 1][1]);
		many += step > 14 ? 0 : step * 5;
	}
	many = within(many / (strokes != nullptr ? 24 : 38), 20, BUBBLES);
	for (int32_t i = 0; i < BUBBLES; i++) {
		Particle &b = all[i];
		int32_t hx = 67, hy = 260, to = 0;
		if (p != nullptr && i < many) {
			int32_t k = i * POINTS / many;
			int32_t bx, by;
			beside(shapes[d], k, chance(i, d + 50), 50, bx, by);
			hx = p[k][0] + bx / 8;
			hy = p[k][1] + by / 8;
			// It comes up from below when the digit changes, and what was there gives way
			to = t < 4 ? 40 : 256 - hy + 6 < (t - 4) * 24 ? b.phase * 4 : 40;
		}
		if (t == 1) {
			b.vx += (int32_t)(chance(i, frame) & 255) - 128;
			b.vy -= chance(i, frame + 9) & 255;
		}
		b.at += (to - b.at) / (to < b.at ? 3 : 7) + (to > b.at ? 1 : 0);
		if (--b.pace == 0) {
			uint32_t s = chance(i + d * 70, frame);
			b.at = 24;
			b.phase = 38 + s % 46;
			b.pace = most(60 + (s >> 9) % 190 - more(150), 20);
		}
		b.vx = (b.vx + (hx * UNIT - b.x) / 14 + (int32_t)(chance(i, frame + d) & 7) - 3) * 5 / 8;
		b.vy = (b.vy + (hy * UNIT - b.y) / 14 + (int32_t)(chance(i, frame + d + 99) & 7) - 4) * 5 / 8;
		b.x += b.vx;
		b.y += b.vy;
	}
	for (uint8_t pass = 0; pass < 2; pass++) {
		for (int32_t i = 0; i < BUBBLES; i++) {
			Particle &a = all[i];
			for (int32_t j = i + 1; j < BUBBLES; j++) {
				Particle &b = all[j];
				int32_t dx = b.x - a.x, dy = b.y - a.y, room = (a.at + b.at) * 7 / 8;
				if (size(dx) >= room || size(dy) >= room) {
					continue;
				}
				int32_t far = rootOf(dx * dx + dy * dy);
				if (far < room) {			// Both give way
					int32_t push = (room - far) / 3;
					if (far == 0) {
						dx = far = 1;
					}
					a.x -= dx * push / far;
					a.y -= dy * push / far;
					b.x += dx * push / far;
					b.y += dy * push / far;
				}
			}
		}
	}
}

HOT_ONE void LiveClock::drawFoam(Canvas &c) {
	uint8_t d = c.display;
	const Particle *all = particles[d];
	const int16_t FAR = 3000;
	int16_t best[WIDTH], next[WIDTH];		// How deep in the nearest bubble, and in the one after that. All in 1/4 pixel.
	uint8_t which[WIDTH];
	for (int32_t y = 0; y < HEIGHT; y++) {
		int16_t low = WIDTH, high = 0;
		for (int32_t i = 0; i < BUBBLES; i++) {
			const Particle &b = all[i];
			int32_t r = b.at >> 3, dy = y * 4 + 2 - (b.y >> 3);
			if (size(dy) >= r) {
				continue;
			}
			int32_t bx = b.x >> 3, half = rootOf(r * r - dy * dy), from = most((bx - half) >> 2, 0), to = least((bx + half) >> 2, WIDTH - 1);
			while (low > from) {			// What's in between is empty
				low--;
				best[low] = next[low] = FAR;
			}
			if (high == 0 && from <= to) {
				high = low;
			}
			while (high <= to) {
				best[high] = next[high] = FAR;
				high++;
			}
			for (int32_t x = from; x <= to; x++) {
				int32_t dx = x * 4 + 2 - bx, v = dx * dx + dy * dy - r * r;
				if (v < best[x]) {
					next[x] = best[x];
					best[x] = v;
					which[x] = i;
				} else if (v < next[x]) {
					next[x] = v;
				}
			}
		}
		c.fill(6 + y / 6);
		for (int32_t k = 0; k < 9 + more(12); k++) {		// Others only pass by
			uint32_t s = chance(k, d + 90);
			int32_t r = 12 + (s >> 4) % 26, by = 250 - (int32_t)((frame * (2 + (s & 3)) + (s >> 9)) % 290);
			if (size(y - by) <= r / 8 + 1) {
				int32_t bx = (6 + (int32_t)(s >> 12) % 123) * 8 + wave((uint8_t)(frame * 4 + s)) / 8;
				c.disc(bx, by * 8, r, y, 44 + y / 12);
				c.disc(bx + 3, by * 8 + 3, r - 7, y, 12 + y / 6);
			}
		}
		for (int32_t x = low; x < high; x++) {
			int32_t v = best[x];
			if (v >= 0) {
				continue;
			}
			const Particle &b = all[which[x]];
			int32_t r = most(b.at >> 3, 1), dx = x * 4 + 2 - (b.x >> 3), dy = y * 4 + 2 - (b.y >> 3);
			int32_t rim = -v / (2 * r), wall = next[x] < 0 ? (next[x] - v) / (3 * r) : 99, near = least(rim, wall);		// To its edge, or the wall it shares
			int32_t shade = 118 - (dx + dy) * 26 / r + (r - rim) * 18 / r;
			if (near < 5) {
				shade = near < 3 ? 190 : 164;
			}
			int32_t gx = dx + r * 3 / 8, gy = dy + r * 3 / 8;		// A window in it
			if (gx * gx + gy * gy * 2 < r * r / 14) {
				shade = 199;
			}
			uint16_t color = colors[within(shade, 60, 199)];
			// The colours of a soap film, that run
			uint8_t film = (uint8_t)(rim * 9 + which[x] * 40 + frame * 2 + dy * 3);
			c.pixels[x] = near >= 5 && shade < 190 ? blend(color, colors[brightOf(film >> 5, 4)], 2) : color;
		}
		c.put(y);
	}
}

// ---- All of them ----

void LiveClock::drawHaunted(Canvas &c) {
	static_assert(SCRATCH >= 3 * MOST_BONES * sizeof(Bone) && SCRATCH >= 26 * 14 && SCRATCH >= (SAMPLES + 2 + PAIRS * 2 + 2) * 4, "Scenes need more memory");
	switch (style) {
		case SAHARA: drawSahara(c); break;
		case BONES: drawBones(c); break;
		case EYES: drawEyes(c); break;
		case COBWEB: drawCobweb(c); break;
		case SLIME: drawSlime(c); break;
		case FOURIER: drawFourier(c); break;
		case FOAM: drawFoam(c); break;
		case KAWAII: drawKawaii(c); break;
		case MOLE: drawMole(c); break;
		case KITTEN: drawKitten(c); break;
		case DUCKLINGS: drawDucklings(c); break;
		case PEBBLES: drawPebbles(c); break;
		case TOILET: drawToilet(c); break;
		case AIRDOTS: drawAirdots(c); break;
		case SQUIGGLE: drawSquiggle(c); break;
		case MEGACITY: drawMegacity(c); break;
		case FAIR: drawFair(c); break;
		case HONEYBEES: drawHoneybees(c); break;
		case DELAUNAY: drawDelaunay(c); break;
		case FILMS: drawFilms(c); break;
		case FERRO: drawFerro(c); break;
		case INKDROP: drawInkdrop(c); break;
		case DIORAMA: drawDiorama(c); break;
		default: drawGraves(c); break;
	}
}
