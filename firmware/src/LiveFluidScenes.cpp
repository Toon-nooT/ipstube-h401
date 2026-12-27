#include "LiveCanvas.h"

/*
 * Two liquids, see LiveScenes.cpp: ferrofluid, that's pulled into spikes by magnets behind the digit, and drops of ink in water.
 */

static const uint8_t FERRO_BLACK = 60;
static inline int32_t square(int32_t v) { return v * v; }

void LiveClock::setFluidColors() {
	if (style == FERRO) {			// What it lies on, then black, and what a lamp and a window do to that
		static const Tone tones[] = { { 0, 226, 230, 234 }, { 30, 176, 184, 194 }, { 59, 120, 130, 144 }, { 60, 3, 3, 6 }, { 96, 12, 14, 20 }, { 130, 38, 46, 62 }, { 160, 96, 112, 140 }, { 184, 196, 212, 232 }, { 199, 255, 255, 255 } };
		mixTones(colors, tones);
		return;
	}
	// INKDROP: from water to ink
	static const Tone tones[] = { { 0, 246, 248, 246 }, { 30, 214, 228, 236 }, { 70, 150, 172, 206 }, { 110, 78, 92, 160 }, { 150, 32, 34, 104 }, { 199, 6, 8, 40 } };
	mixTones(colors, tones);
}

// ---- Ferrofluid ----

HOT_ONE void LiveClock::drawFerro(Canvas &c) {
	const uint8_t d = c.display, t = ages[d];
	const bool quick = lives[d] < 40;
	const int32_t OUT = quick ? 5 : 12, IN = quick ? 13 : 30, UP = quick ? 20 : 48;		// The old one lets go, the new one flows together, its spikes stand up
	const char glyph = t < OUT ? flipFrom[d] : shapes[d];
	uint8_t &waits = things[d][0];
	const bool moves = t < UP + 2;
	if (!c.all && !moves && waits > 0 && waits < 3) {
		waits--;
		return;
	}
	waits = 1;
	if (flipDrawn[d] != glyph || !masked[d]) {
		flipDrawn[d] = glyph;
		bendWire(d, glyph);
	}
	const uint8_t *wire = wireOf(d);
	const bool any = pointsOf(glyph) != nullptr;
	// How thick it is, and how high the spikes: 0 to 256
	int32_t body = !any ? 0 : t < OUT ? 256 - gently(t + 1, OUT) : gently(t - OUT + 1, IN - OUT), high = !any || t < OUT ? 0 : t < IN - 2 ? 0 : gently(t - IN + 3, UP - IN);
	if (t < OUT) {
		high = 256 - least((t + 1) * 512 / OUT, 256);
	}
	struct Spike {
		int16_t x, y, nx, ny, tall, wide;		// Where it stands, in 1/8 pixel, which way it points, of 256, how long and how thick at its foot
		uint8_t from, to;				// The rows it's in
	};
	const int32_t MOST = 90;
	struct Room {
		uint8_t away[WIDTH + 2], under[WIDTH + 2];
		Spike spikes[MOST];
		int16_t eyes[40][3];		// Those that point at you: only a tip and light around it
	};
	Room &r = *(Room *)c.scratch();
	int32_t n = 0, eyes = 0;
	const uint8_t (*points)[2] = pointsOf(glyph);
	const int32_t FOOT = 5 * 8;
	auto field = [&](int32_t x, int32_t y) {		// The magnets' pull goes up and down in waves: 100 to 256
		return 178 + more(34) + wave((uint8_t)(x / 8 - frame * 3 + d * 40)) / 4 + wave((uint8_t)(y / 6 + frame * (clarity > 50 ? 7 : 4))) * 3 / 8;
	};
	auto stand = [&](int32_t x, int32_t y, int32_t nx, int32_t ny, int32_t much) {
		// Not where another stroke is too near
		const int32_t tx = (x + nx * 15 / 32) / 16, ty = (y + ny * 15 / 32) / 16;
		if (n >= MOST || tx < 0 || tx >= WIRE_COLUMNS || ty < 0 || ty >= WIRE_ROWS || wire[ty * WIRE_COLUMNS + tx] < 44) {
			return;
		}
		Spike &s = r.spikes[n++];
		const int32_t sway = wave((uint8_t)(frame * 5 + x / 5 + y / 9)) / 12;		// They're never quite still
		s.nx = nx - ny * sway / 256;
		s.ny = ny + nx * sway / 256;
		s.x = x + s.nx * FOOT / 256;
		s.y = y + s.ny * FOOT / 256;
		s.tall = most((13 * 8 * field(x, y) >> 8) * much / 256 * high >> 8, 1);
		s.wide = 41;
		const int32_t y2 = s.y + s.ny * s.tall / 256;
		s.from = within((least(s.y, y2) - s.wide) / 8 - 1, 0, HIGH - 1);
		s.to = within((most(s.y, y2) + s.wide) / 8 + 1, 0, HIGH - 1);
	};
	if (any && high > 0) {
		int32_t gone = 80;		// Since the last pair
		for (int32_t p = 0; p < POINTS; p++) {
			const int32_t x = wireX(points[p][0]) * 2, y = wireY(points[p][1]) * 2;
			auto joined = [&](int32_t a, int32_t b) { return a >= 0 && b < POINTS && size(points[a][0] - points[b][0]) + size(points[a][1] - points[b][1]) < 15; };
			int32_t a = p, b = p;
			for (uint8_t k = 0; k < 3; k++) {
				a -= joined(a - 1, a);
				b += joined(b, b + 1);
			}
			const int32_t dx = points[b][0] - points[a][0], dy = points[b][1] - points[a][1], length = most(rootOf((dx * dx + dy * dy) * 64), 1);
			const int32_t nx = -dy * 2048 / length, ny = dx * 2048 / length;
			const bool begins = !joined(p - 1, p), ends = !joined(p, p + 1);
			if (glyph != ':' && (begins || ends)) {		// A fan of them around an end
				const int32_t out = begins ? -1 : 1;
				stand(x, y, ny * out, -nx * out, 256);
				stand(x, y, (ny * out + nx) * 181 / 256, (-nx * out + ny) * 181 / 256, 250);
				stand(x, y, (ny * out - nx) * 181 / 256, (-nx * out - ny) * 181 / 256, 250);
			}
			gone = begins ? 80 : gone + rootOf((square(points[p][0] - points[p - 1][0]) + square(points[p][1] - points[p - 1][1])) * 64);
			if (gone < (glyph == ':' ? 44 : 74)) {
				continue;
			}
			gone = 0;
			stand(x, y, nx, ny, 236 + (p * 37 & 31));
			if (glyph != ':') {
				stand(x, y, -nx, -ny, 236 + (p * 53 & 31));
			}
			if (eyes < 40 && (glyph != ':')) {
				r.eyes[eyes][0] = x;
				r.eyes[eyes][1] = y;
				r.eyes[eyes++][2] = field(x, y) * high >> 8;
			}
		}
	}
	const int32_t EDGE = (36 - 6 * high / 256) * body / 256;		// Of the wire's distance: the spikes take their share of it
	for (int32_t y = 0; y < HIGH; y++) {
		c.same(y, 0);
		awayRow(wire, y, r.away);
		awayRow(wire, most(y - 9, 0), r.under);
		const int32_t deep = 4 + y / 12;
		c.fill(deep);
		for (int32_t x = 7; x < WIDE && body > 0; x++) {				// Its shadow, down and to the right
			const int32_t s = r.under[x - 7], far = EDGE + 26 + high / 12;
			if (s < far) {
				c.pixels[x] = colors[within(deep + (far - s) * 26 / 70, 0, 54)];
			}
		}
		const int32_t py = y * 8 + 4;
		for (int32_t k = 0; k < n; k++) {
			const Spike &s = r.spikes[k];
			if (y < s.from || y > s.to) {
				continue;
			}
			const int32_t x2 = s.x + s.nx * s.tall / 256, ry = py - s.y;
			const int32_t from = most((least(s.x, x2) - s.wide) / 8, 0), to = least((most(s.x, x2) + s.wide) / 8 + 1, WIDE - 1);
			const int32_t lit = -(-s.ny * 5 + s.nx * 7) / 9;		// How much its one side faces the lamp, up to the left
			for (int32_t x = from; x <= to; x++) {
				const int32_t rx = x * 8 + 4 - s.x, up = (rx * s.nx + ry * s.ny) >> 8;
				if (up < -16 || up > s.tall + 4) {
					continue;
				}
				const int32_t side = (-rx * s.ny + ry * s.nx) >> 8, left = within(s.tall - up, 0, s.tall) * 256 / s.tall;
				const int32_t half = 4 + s.wide * (left * left >> 8) / 256, in = half - size(side);		// Hollow sides: thin at the tip, wide at the foot
				if (in <= -4) {
					continue;
				}
				const int32_t turn = side * 256 / half;			// -256 on its one side to 256 on its other
				int32_t v = 64 + left / 24;
				const int32_t streak = size((lit > 0 ? turn : -turn) - 120);
				if (streak < 90) {
					v += (90 - streak) * most(size(lit), 60) * (300 - left / 2) / 36000;
				}
				if (turn * lit < 0 && size(turn) > 150) {		// The room reflects in its other side
					v += (size(turn) - 150) / 4;
				}
				const uint16_t color = colors[within(v, FERRO_BLACK, 199)];
				c.pixels[x] = in < 4 ? blend(c.pixels[x], color, in + 4) : color;
			}
		}
		for (int32_t x = 0; x < WIDE; x++) {
			const int32_t away = r.away[x];
			if (away >= EDGE + 3) {
				continue;
			}
			const int32_t left = x > 0 ? r.away[x - 1] : away, right = x + 1 < WIDE ? r.away[x + 1] : away, up = r.under[x];
			const int32_t bulk = away * 256 / most(EDGE, 1), bx = (right - left) * 16, by = within((away - up) * 4, -128, 128);	// Round: which way it slopes here
			int32_t v = FERRO_BLACK + 6 + (256 - bulk) / 30;
			const int32_t lamp = -(bx * 5 + by * 7) / 9;
			if (high < 200 && lamp > 20) {						// Without spikes it's a smooth drop, with a streak of light
				const int32_t streak = size(bulk - 160);
				if (streak < 60) {
					v = most(v, FERRO_BLACK + (60 - streak) * lamp / 50 * (200 - high) / 200);
				}
			}
			const uint16_t color = colors[within(v, FERRO_BLACK, 199)];
			c.pixels[x] = away > EDGE ? blend(c.pixels[x], color, 8 - (away - EDGE) * 2) : color;
		}
		for (int32_t k = 0; k < eyes; k++) {
			const int32_t ey = py - r.eyes[k][1], tall = r.eyes[k][2];
			if (size(ey) > 44) {
				continue;
			}
			for (int32_t x = most(r.eyes[k][0] / 8 - 5, 0), to = least(r.eyes[k][0] / 8 + 6, WIDE); x < to; x++) {
				const int32_t ex = x * 8 + 4 - r.eyes[k][0], far = rootOf(ex * ex + ey * ey);
				if (far > 40) {
					continue;
				}
				const int32_t lamp = far < 5 ? 0 : -(ex * 5 + ey * 7) * 28 / far, other = far < 5 ? 0 : (ex * 7 + ey * 3) * 28 / far;		// Up to 240
				int32_t v = 0;
				if (far < 9) {
					v = 199 - far * 6;
				} else if (lamp > 150) {
					v = 74 + (lamp - 150) * (42 - far) / 24;
				} else if (other > 175) {
					v = 66 + (other - 175) * (42 - far) / 60;
				} else if (far > 33) {
					v = FERRO_BLACK;
				}
				if (v > 0) {
					c.pixels[x] = blend(c.pixels[x], colors[within(v, FERRO_BLACK, 199)], within(tall / 28, 0, 8));
				}
			}
		}
		c.put(y);
	}
}

// ---- Ink in water ----

HOT_ONE void LiveClock::drawInkdrop(Canvas &c) {
	const uint8_t d = c.display, t = ages[d];
	const int32_t GONE = 7, GROWN = 21, MOST = 7;
	const char glyph = t < GONE ? flipFrom[d] : shapes[d];
	if (flipDrawn[d] != glyph || !masked[d]) {
		flipDrawn[d] = glyph;
		bendWire(d, glyph);
	}
	const uint8_t *wire = wireOf(d);
	const uint8_t (*points)[2] = pointsOf(glyph);
	const bool any = points != nullptr, comes = any && t >= GONE - 4 && t < GROWN;
	struct Room {
		uint8_t away[WIDTH + 2], above[WIDTH + 2], first[WIDTH];
		uint8_t veils[3][64];			// How dark a thin sheet of ink is, by how far from its edge
	};
	Room &r = *(Room *)c.scratch();
	static const uint8_t DARK[] = { 74, 46, 30 }, BROAD[] = { 22, 34, 44 };
	for (uint8_t k = 0; k < 3; k++) {
		for (int32_t in = 0; in < 64; in++) {		// From 4 outside of it: darkest where it curls over
			r.veils[k][in] = in < 4 ? DARK[k] * (in + 1) / 4 : DARK[k] * (10 + most(BROAD[k] - (in - 4), 0) * 22 / BROAD[k]) / 32;
		}
	}

	// The drops it's made of: how many, where, how large and when is never the same
	struct Drop {
		int16_t x, y, r, lands;
	} drops[MOST];
	const uint32_t luck = chance((uint8_t)shapes[d] * 31 + flipFrom[d], d + (frame - t) / 25);
	const int32_t many = 2 + luck % (MOST - 1);
	for (int32_t k = 0; k < many && comes; k++) {
		const uint32_t s = chance(k + 9, luck);
		const uint8_t p = s % POINTS;
		const uint8_t (*to)[2] = pointsOf(shapes[d]);
		drops[k] = { (int16_t)(to ? to[p][0] : 67), (int16_t)(to ? to[p][1] : 120), (int16_t)(20 + (s >> 8) % 26), (int16_t)(GONE - 1 + (s >> 14) % 5) };
	}
	// And now and then one falls beside it, and is gone again after a while
	const int32_t EVERY = 150 - more(90);
	const uint32_t stray = chance((frame + d * 61) / EVERY, d + 400);
	const int32_t since_ = (frame + d * 61) % EVERY - (int32_t)(stray % 50), sx = 10 + (int32_t)(stray >> 8) % 115, sy = 24 + (int32_t)(stray >> 15) % 190, blot = since_ < 0 ? 0 : 9 + (int32_t)(stray >> 23) % 9;

	const int32_t core = 34 - (t < GONE ? t * 4 : 0), fades = t < GONE ? 256 - (t + 1) * 32 : 256;
	const uint16_t flow = (frame + d) / 4 * (50 + more(75)) / 50;		// Every fourth frame, not all displays in the same one
	uint8_t look = c.look((uint8_t)glyph | (uint32_t)(flow & 1023) << 8 | (uint32_t)(t < GROWN + 1 ? t + 1 : 0) << 18);
	for (int32_t y = 0; y < HIGH; y++) {
		const bool falls = since_ > 0 && since_ < 8 && size(y - (sy - (8 - since_) * 26)) < 12, spreads = since_ >= 8 && since_ < 80 && size(y - sy - (since_ - 8) / 5) < 44;
		if (c.same(y, falls ? 0 : look)) {
			continue;
		}
		const int32_t deep = 3 + y / 12;
		c.fill(deep);
		awayRow(wire, y, r.away);
		awayRow(wire, most(y - 22, 0), r.above);
		// Most of the water has nothing in it
		int32_t from = 0, to = WIDE;
		if (!spreads) {
			while (from < WIDE && r.away[from] > 150 && r.above[from] > 172) {
				from++;
			}
			while (to > from && r.away[to - 1] > 150 && r.above[to - 1] > 172) {
				to--;
			}
			from = any ? from : WIDE;
		}
		// Two patterns: a slow one that bends all of it, and one that's long from top to bottom, for what sinks
		if (from < to) {
			c.clouds(y * 2 + flow, 5, d + 20, wave((uint8_t)(y * 2 + flow * 2)) / 14 + 40);
			__builtin_memcpy(r.first, c.noise, WIDTH);
			c.clouds((y - flow * 2) / 2, 4, d + 70, (r.first[60] >> 3) + 20);
		}
		for (int32_t x = from; x < to; x++) {
			const int32_t bend = r.first[x] - 128, fine = c.noise[x] - 128;
			int32_t v = deep;
			if (any) {
				const int32_t i = r.away[x] + bend * 10 / 128 + fine * 5 / 128, under = r.above[x];		// Ink is heavier than water: it sinks
				bool there = true;
				if (comes && t >= GONE) {
					there = false;
					for (int32_t k = 0; k < many && !there; k++) {
						const int32_t grows = (t - drops[k].lands) * 14 + bend / 8, dx = x - drops[k].x, dy = (y - drops[k].y) * 7 / 8;
						there = grows > 0 && dx * dx + dy * dy < grows * grows;
					}
				}
				if (there) {
					const int32_t in = i - core;
					if (in <= 0) {
						v = 176 + fine / 6;
					} else {
						// Thin sheets of ink around it, one behind another
						const int32_t edges[] = { 12 - in - bend / 4, 34 - least(in + 8, under - core + 10) - fine / 3 + bend / 5, 40 - under + core - fine / 2 - bend / 4 };
						for (uint8_t k = 0; k < 3; k++) {
							const int32_t e = edges[k] + 4;
							if (e > 0) {
								v += r.veils[k][least(e, 63)];
							}
						}
						if (in < 5) {
							v = most(v, 172 - in * 18);
						}
						v = least(v, 172);
					}
					v = deep + (most(v, deep) - deep) * fades / 256;
				}
			}
			if (spreads) {			// A ring that rolls up, with a tail
				const int32_t age = since_ - 8, dx = x - sx, dy = y - sy - age / 5, far = rootOf(dx * dx * 16 + dy * dy * 22) / 4 + bend / 22, ring = size(far - blot * least(age + 4, 40) / 26), much = 150 - age * 2;
				if (ring < 5 && much > 0) {
					v = most(v, deep + (much - ring * 22) * (170 + fine) / 220);
				} else if (far < blot && much > 0 && size(fine) < 22) {
					v = most(v, deep + much / 2);
				}
			}
			if (v > deep) {
				c.pixels[x] = colors[within(v, 0, 199)];
			}
		}
		for (int32_t k = 0; k < many && comes; k++) {			// Falling, with a tail
			const int32_t left = drops[k].lands - t, at = (drops[k].y - left * 34) * 8;
			if (left > 0 && left < 7) {
				c.disc(drops[k].x * 8, at, drops[k].r, y, 190);
				c.oval(drops[k].x * 8, at - drops[k].r, drops[k].r / 2, drops[k].r * 5 / 4, y, 190);
			}
		}
		if (falls) {
			const int32_t at = (sy - (8 - since_) * 26) * 8;
			c.disc(sx * 8, at, blot * 3 / 2 + 12, y, 190);
			c.oval(sx * 8, at - 18, blot, 34, y, 190);
		}
		c.put(y);
	}
}
