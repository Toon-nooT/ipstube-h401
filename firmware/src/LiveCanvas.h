#ifndef _LIVE_CANVAS_H
#define _LIVE_CANVAS_H

#include "LiveClock.h"

/*
 * What the scenes of LiveScenes.cpp and LiveMoreScenes.cpp draw with
 */

// The few scenes that need it most are built for speed too
#ifdef __clang__
#define HOT_ONE
#else
#define HOT_ONE __attribute__((optimize("O2")))
#endif

// Called for a row or more at a time, so a call costs next to nothing, and a copy in every scene 25 KB
#define ONE_COPY __attribute__((noinline))

// Also in what's built for speed, below
#define QUICK __attribute__((always_inline)) static inline

static const int16_t WIDE = LiveClock::WIDTH, HIGH = LiveClock::HEIGHT;
static const uint8_t POINTS = LiveClock::POINTS;

// 16 times the square root of 64 to 255
static const uint8_t roots[192] = {
	128, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 144, 145, 146, 147, 148, 149,
	150, 150, 151, 152, 153, 154, 155, 155, 156, 157, 158, 159, 160, 160, 161, 162, 163, 163, 164, 165, 166, 167, 167, 168,
	169, 170, 170, 171, 172, 173, 173, 174, 175, 176, 176, 177, 178, 178, 179, 180, 181, 181, 182, 183, 183, 184, 185, 185,
	186, 187, 187, 188, 189, 189, 190, 191, 192, 192, 193, 193, 194, 195, 195, 196, 197, 197, 198, 199, 199, 200, 201, 201,
	202, 203, 203, 204, 204, 205, 206, 206, 207, 208, 208, 209, 209, 210, 211, 211, 212, 212, 213, 214, 214, 215, 215, 216,
	217, 217, 218, 218, 219, 219, 220, 221, 221, 222, 222, 223, 224, 224, 225, 225, 226, 226, 227, 227, 228, 229, 229, 230,
	230, 231, 231, 232, 232, 233, 234, 234, 235, 235, 236, 236, 237, 237, 238, 238, 239, 240, 240, 241, 241, 242, 242, 243,
	243, 244, 244, 245, 245, 246, 246, 247, 247, 248, 248, 249, 249, 250, 250, 251, 251, 252, 252, 253, 253, 254, 254, 255,
};
// The square root, rounded down. This is most of the work of drawing something round.
QUICK int32_t rootOf(int32_t v) {
	if (v <= 0) {
		return 0;
	}
	int32_t twos = (31 - __builtin_clz(v)) & ~1;		// Of its highest pair of bits
	int32_t r = twos < 6 ? roots[(v << (6 - twos)) - 64] >> (4 + (6 - twos) / 2) : (roots[(v >> (twos - 6)) - 64] << ((twos - 6) / 2)) >> 4;
	if (twos > 12) {
		r = (r + v / r) >> 1;
	}
	while (r * r > v) {
		r--;
	}
	while ((r + 1) * (r + 1) <= v) {
		r++;
	}
	return r;
}

QUICK int32_t least(int32_t a, int32_t b) { return a < b ? a : b; }
QUICK int32_t most(int32_t a, int32_t b) { return a > b ? a : b; }
QUICK int32_t size(int32_t a) { return a < 0 ? -a : a; }
QUICK int32_t within(int32_t v, int32_t low, int32_t high) { return v < low ? low : v > high ? high : v; }

// A number that's always the same for the same place, and looks like none in particular
QUICK uint32_t chance(uint32_t a, uint32_t b = 0) {
	uint32_t v = (a * 374761393u + b * 668265263u) ^ 0x5bd1e995;
	v = (v ^ (v >> 13)) * 1274126177u;
	return v ^ (v >> 16);
}

// From 0 to 256 as t goes from 0 to of: slow at both ends
static inline int32_t gently(int32_t t, int32_t of) {
	t = within(t * 256 / of, 0, 256);
	return t * t * (768 - 2 * t) >> 16;
}

// These go over every pixel, so they're built for speed. The scenes are for size, as the rest of the build:
// for speed they'd take 75 KB more.
#pragma GCC push_options
#pragma GCC optimize ("O2")

// How much of each pixel in a row a shape covers, 0 to 255
struct Cover {
	uint8_t at[LiveClock::WIDTH];
	int16_t low = 0, high = LiveClock::WIDTH;	// Beside low to high there's nothing: most shapes are narrow

	void clear() {
		if (high > low) {
			__builtin_memset(at + low, 0, high - low);
		}
		low = LiveClock::WIDTH;
		high = 0;
	}

	// Something is put in it from from up to to
	void touch(int16_t from, int16_t to) {
		low = from < low ? from : low;
		high = to > high ? to : high;
	}

	// From from to to, in 1/8 pixel
	void run(int32_t from, int32_t to) {
		from = most(from, 0);
		to = least(to, WIDE * 8);
		if (to <= from) {
			return;
		}
		int16_t a = from >> 3, b = (to - 1) >> 3;
		touch(a, b + 1);
		if (a == b) {
			at[a] = most(at[a], least((to - from) * 32, 255));
			return;
		}
		at[a] = most(at[a], least((8 - (from & 7)) * 32, 255));
		for (int16_t x = a + 1; x < b; x++) {
			at[x] = 255;
		}
		at[b] = most(at[b], least((((to - 1) & 7) + 1) * 32, 255));
	}
};

// Half the width of a circle, by how far from its middle. Both in parts of its radius: 1/128 and 1/256.
static const uint8_t circle[128] = {
	255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 255, 254, 254, 254, 254, 253, 253, 253, 252, 252, 252, 251, 251, 250, 250, 250, 249, 249, 248,
	248, 247, 247, 246, 245, 245, 244, 244, 243, 242, 241, 241, 240, 239, 239, 238, 237, 236, 235, 234, 233, 233, 232, 231, 230, 229, 228, 227, 226, 225, 223, 222,
	221, 220, 219, 218, 216, 215, 214, 212, 211, 210, 208, 207, 205, 204, 202, 201, 199, 197, 196, 194, 192, 191, 189, 187, 185, 183, 181, 179, 177, 175, 173, 170,
	168, 166, 163, 161, 159, 156, 153, 151, 148, 145, 142, 139, 136, 133, 129, 126, 122, 118, 114, 110, 106, 102, 97, 92, 86, 81, 74, 67, 59, 50, 39, 23,
};

// A digit as points along its strokes, in 1/8 pixel, to be moved about and drawn with a round pen
struct Pen {
	int16_t x[POINTS], y[POINTS];
	uint8_t n = 0;
	uint8_t half[130];					// Of each row of the round pen. If the stroke isn't as thick everywhere: how thick it is at each point
	const uint8_t *widths = nullptr;
	int16_t radius = 0;
	// The points by height, in bands of 8 pixels: each one's next in its band. So a row only looks at a few.
	uint8_t band[32], next[POINTS];

	// A glyph around cx, cy in pixels, its size in 1/256
	ONE_COPY void trace(char glyph, int16_t cx, int16_t cy, int32_t wide, int32_t high) {
		const uint8_t (*points)[2] = LiveClock::pointsOf(glyph);
		n = points == nullptr ? 0 : POINTS;
		widths = LiveClock::widthsOf(glyph);
		for (uint8_t i = 0; i < n; i++) {
			x[i] = cx * 8 + (points[i][0] - 67) * wide / 32;
			y[i] = cy * 8 + (points[i][1] - 134) * high / 32;
		}
	}

	// In 1/8 pixel, up to 128. After this its points have to stay where they are.
	ONE_COPY void thick(int16_t r) {
		for (uint8_t &b : band) {
			b = 255;
		}
		for (uint8_t i = n; i-- > 0;) {
			uint8_t b = within((y[i] >> 6) + 1, 0, 31);
			next[i] = band[b];
			band[b] = i;
		}
		radius = r;
		if (widths != nullptr) {
			radius = 0;
			for (uint8_t i = 0; i < n; i++) {
				half[i] = within(r * widths[i] / LiveClock::USUAL, 1, 255);
				radius = most(radius, half[i]);
			}
			return;
		}
		for (int16_t i = 0; i < r; i++) {
			half[i] = rootOf(r * r - i * i);
		}
	}

	ONE_COPY void row(int16_t line, Cover &cover, int16_t dx = 0, int16_t dy = 0, uint8_t from = 0, uint8_t to = 255) const {
		int32_t at = line * 8 + 4 - dy;
		bool thin = radius < 60 || widths != nullptr;
		int32_t beside = radius + (thin ? 64 : 0);
		int16_t first = within(((at - beside) >> 6) + 1, 0, 31), last = within(((at + beside) >> 6) + 1, 0, 31);
		int32_t low = 0, high = 0;		// A point's stretch mostly goes on where the one before it was: put them in as one
		auto spot = [&](int32_t px, int32_t py, int32_t r) {
			int32_t away = size(at - py);
			if (away < r) {
				int32_t wide = widths != nullptr ? r * circle[(away << 7) / r] >> 8 : half[away], a = px - wide, b = px + wide;
				if (a <= high && b >= low) {
					low = least(a, low);
					high = most(b, high);
				} else {
					cover.run(low, high);
					low = a;
					high = b;
				}
			}
		};
		for (int16_t b = first; b <= last; b++) {
			for (uint8_t i = band[b]; i < n; i = next[i]) {
				if (i < from || i >= to) {
					continue;
				}
				int32_t r = widths != nullptr ? half[i] : radius;
				spot(x[i] + dx, y[i], r);
				// A thin pen needs points in between, but not from one stroke to the next
				int32_t step = i + 1 < n && i + 1 < to ? size(x[i + 1] - x[i]) + size(y[i + 1] - y[i]) : 999;
				if (thin && step < 120 && !(widths != nullptr && r * 2 > step * 3)) {		// Fat circles overlap enough
					int32_t next = widths != nullptr ? half[i + 1] : r;
					if (step > r) {
						spot((x[i] * 3 + x[i + 1]) / 4 + dx, (y[i] * 3 + y[i + 1]) / 4, (r * 3 + next) / 4);
						spot((x[i] + x[i + 1] * 3) / 4 + dx, (y[i] + y[i + 1] * 3) / 4, (r + next * 3) / 4);
					}
					spot((x[i] + x[i + 1]) / 2 + dx, (y[i] + y[i + 1]) / 2, (r + next) / 2);
				}
			}
		}
		cover.run(low, high);
	}

	// Its lowest point
	uint8_t foot() const {
		uint8_t low = 0;
		for (uint8_t i = 1; i < n; i++) {
			low = y[i] > y[low] ? i : low;
		}
		return low;
	}
};

// Its place in 1/256 of the points from from to to, counted in frames
static inline uint8_t doneOf(int32_t t, int32_t from, int32_t to) { return within((t - from + 1) * POINTS / (to - from), 0, POINTS); }

// Which way a pen goes at one of its points: 64 long
ONE_COPY static void headingOf(const Pen &pen, int16_t i, int32_t &dx, int32_t &dy) {
	int16_t a = most(i - 2, 0), b = least(i + 2, pen.n - 1);
	dx = pen.x[b] - pen.x[a];
	dy = pen.y[b] - pen.y[a];
	if (size(dx) + size(dy) > 400) {		// From one stroke to the next
		b = i;
		a = most(i - 1, 0);
		dx = pen.x[b] - pen.x[a];
		dy = pen.y[b] - pen.y[a];
	}
	int32_t length = rootOf(dx * dx + dy * dy);
	if (length == 0) {
		dx = 64;
		dy = 0;
		return;
	}
	dx = dx * 64 / length;
	dy = dy * 64 / length;
}
static inline bool jumps(const Pen &pen, uint8_t a, uint8_t b) { return size(pen.x[a] - pen.x[b]) + size(pen.y[a] - pen.y[b]) > (b - a) * 110; }

// The grain of a row of snow, wood or paper: numbers from 0 on, below n. Much quicker than chance() for every pixel.
struct Grain {
	uint32_t s;
	Grain(int32_t y, uint32_t which) : s(chance(y, which + 77)) {}
	int32_t next(int32_t n) {
		s = s * 1664525u + 1013904223u;
		return (s >> 16) * n >> 16;
	}
};

struct LiveClock::Canvas {
	LiveClock &clock;
	uint8_t display, worker;
	int16_t bottom;
	Push push;
	void *context;
	uint16_t *sums;
	bool all;
	uint16_t pixels[LiveClock::WIDTH] __attribute__((aligned(4)));
	Cover cover;
	uint8_t noise[LiveClock::WIDTH];

	static const uint8_t PIECE = 27, PIECES = 5;

	// Memory to draw with, 6 KB. The stack is small.
	void* scratch() { return (uint8_t *)clock.scratch() + worker * SCRATCH; }

	uint16_t color(uint8_t i) const { return clock.colors[i]; }

	ONE_COPY void fill(uint8_t i) {
		uint32_t c = color(i) * 0x10001u, *to = (uint32_t *)pixels;
		for (uint8_t n = WIDE / 2; n > 0; n--) {
			*to++ = c;
		}
		pixels[WIDE - 1] = c;
	}

	void dot(int16_t x, uint8_t i, uint8_t part = 8) {
		if (x >= 0 && x < WIDE) {
			pixels[x] = part >= 8 ? color(i) : clock.blend(pixels[x], color(i), part);
		}
	}

	void span(int32_t from, int32_t to, uint8_t i) {
		uint8_t first = 0, last = 0;
		clock.fillRun(pixels, from, to, color(i), first, last);
	}

	// What the cover has, in one colour, part of 8
	ONE_COPY void paint(uint8_t i, uint8_t part = 8) {
		uint16_t c = color(i);
		for (int16_t x = cover.low; x < cover.high; x++) {
			uint8_t v = cover.at[x];
			if (v == 255 && part >= 8) {
				pixels[x] = c;
			} else if (v) {
				uint8_t much = v == 255 ? part : (uint8_t)(v * part >> 5) / 8;
				pixels[x] = much >= 8 ? c : clock.blend(pixels[x], c, much);
			}
		}
	}

	void disc(int32_t x, int32_t y, int32_t r, int16_t line, uint8_t i) {
		int32_t dy = line * 8 + 4 - y;
		if (size(dy) < r) {
			int32_t half = rootOf(r * r - dy * dy);
			span(x - half, x + half, i);
		}
	}
	// All in 1/8 pixel but the line
	void oval(int32_t x, int32_t y, int32_t rx, int32_t ry, int16_t line, uint8_t i) {
		int32_t dy = line * 8 + 4 - y;
		if (size(dy) < ry) {
			int32_t half = rx * rootOf((ry * ry - dy * dy)) / ry;
			span(x - half, x + half, i);
		}
	}

	// A line in the cover, all in 1/8 pixel but the row. r is half its width.
	ONE_COPY void line(int32_t x0, int32_t y0, int32_t x1, int32_t y1, int32_t r, int16_t row) {
		int32_t at = row * 8 + 4;
		if (at < least(y0, y1) - r || at > most(y0, y1) + r) {
			return;
		}
		int32_t dx = x1 - x0, dy = y1 - y0, low = least(x0, x1) - r, high = most(x0, x1) + r;
		if (size(dy) > 3) {
			int32_t length = rootOf(dx * dx + dy * dy), x = x0 + dx * (at - y0) / dy, half = r * length / size(dy);
			low = most(low, x - half);
			high = least(high, x + half);
		}
		cover.run(low, high);
	}

	// Clouds for this row in noise, 0 to 255: soft spots of about 1 << shift pixels
	ONE_COPY void clouds(int32_t y, uint8_t shift, uint32_t which, int32_t left = 0) {
		int32_t cell = 1 << shift, row = y >> shift, down = (y & (cell - 1)) * 256 >> shift;
		down = down * down * (768 - 2 * down) >> 16;
		auto knot = [&](int32_t k) { return (int32_t)((chance(k + which * 977, row) & 255) * (256 - down) + (chance(k + which * 977, row + 1) & 255) * down) >> 8; };
		int32_t column = left >> shift, part = left & (cell - 1), b = knot(column);
		for (int16_t x = 0; x < WIDE; part = 0) {
			int32_t a = b;
			b = knot(++column);
			int32_t v = (a << shift) + (b - a) * part;
			for (; part < cell && x < WIDE; part++, x++, v += b - a) {
				noise[x] = v >> shift;
			}
		}
	}

	// The same snow, worked out once a frame: rows() has a bit for each row with a flake in it
	struct Snowfall {
		static const uint8_t MOST = 90;
		int16_t x[MOST], y[MOST];
		uint8_t r[MOST], n, rows[LiveClock::HEIGHT / 8 + 1];
		bool in(int16_t row) const { return rows[row >> 3] >> (row & 7) & 1; }
	};
	ONE_COPY void snowfall(Snowfall &fall, uint8_t flakes) {
		fall.n = least(flakes, Snowfall::MOST);
		__builtin_memset(fall.rows, 0, sizeof(fall.rows));
		for (uint8_t k = 0; k < fall.n; k++) {
			uint32_t s = chance(k, display + 11);
			fall.x[k] = (int32_t)(s >> 16) % WIDE * 8 + LiveClock::wave((uint8_t)(clock.frame * 2 + k * 40)) / 6;
			fall.y[k] = ((s >> 8) % 250 + clock.frame * (1 + k % 3)) % 250 - 5;
			fall.r[k] = 9 + s % 13;
			for (int16_t row = fall.y[k] - 3; row <= fall.y[k] + 2; row++) {
				if (row >= 0 && row < HIGH) {
					fall.rows[row >> 3] |= 1 << (row & 7);
				}
			}
		}
	}
	ONE_COPY void snow(const Snowfall &fall, int16_t y, uint8_t i) {
		for (uint8_t k = 0; k < fall.n && fall.in(y); k++) {
			if (size(y - fall.y[k]) < 4) {
				disc(fall.x[k], fall.y[k] * 8, fall.r[k], y, i);
			}
		}
	}

	ONE_COPY void snow(int16_t y, uint8_t flakes, uint8_t i) {
		for (uint8_t k = 0; k < flakes; k++) {
			uint32_t s = chance(k, display + 11);
			int16_t at = ((s >> 8) % 250 + clock.frame * (1 + k % 3)) % 250 - 5;
			if (size(y - at) < 4) {
				disc((int32_t)(s >> 16) % WIDE * 8 + LiveClock::wave((uint8_t)(clock.frame * 2 + k * 40)) / 6, at * 8, 9 + s % 13, y, i);
			}
		}
	}

	// A number, 1 to 120, for what the scene looks like: another one than before if inputs are other ones. So they
	// have to be everything that rows depend on that don't move.
	uint8_t look(uint32_t inputs) {
		uint8_t &n = clock.looksLike[display];
		if (n == 0 || clock.lookIs[display] != inputs) {
			clock.lookIs[display] = inputs;
			n = n % 120 + 1;
		}
		return n;
	}

	// Whether a row can stay as it is, as it was drawn for the same key last time. 0 is for a row in which something
	// moves: that's never the same. If something in it changed that key doesn't say, it's drawn too, but after that it's
	// the same again. This is what makes most scenes fast enough.
	bool same(int16_t y, uint8_t key, bool changed = false) {
		uint8_t &was = keys()[y];
		if (!all && !changed && key != 0 && was == key) {
			return true;
		}
		was = key;
		return false;
	}
	// Something that moves is from top to foot now, in 1/8 pixel. With where it was that's what has to be drawn.
	int16_t from, to;
	void moves(int32_t top, int32_t foot) {
		uint8_t *was = clock.things[display] + THINGS - 2, a = within(top >> 3, 0, 255), b = within((foot >> 3) + 1, 0, 255);
		from = least(a, was[0]);
		to = most(b, was[1]);
		was[0] = a;
		was[1] = b;
	}
	void movesNot() { moves(255 * 8, -99); }
	// Something that draws a digit, and is at its done-th point: what it did in the last few frames is drawn too
	void moves(const Pen &pen, uint8_t done, int32_t top, int32_t foot, int32_t wide) {
		for (int16_t i = most(done - 20, 0); i < done; i++) {
			top = least(top, pen.y[i] - wide);
			foot = most(foot, pen.y[i] + wide);
		}
		moves(top, foot);
	}
	bool moved(int16_t y) const { return y >= from && y <= to; }

	uint8_t* keys() { return (uint8_t *)(clock.light + (size_t)DISPLAYS * (WIRE_CELLS + LiveClock::HEIGHT * PIECES * 2)) + display * LiveClock::HEIGHT; }

	// Nothing moves any more since this many frames: what's on the display can stay
	bool still(uint8_t frames) const { return !all && clock.ages[display] > frames + 6; }

	// Sends what's new on this row, of these pieces
	ONE_COPY void put(int16_t y, uint8_t pieces = 0xff) {
		if (y >= bottom) {
			return;
		}
		uint16_t *sum = sums + y * PIECES;
		int8_t from = -1;
		for (uint8_t p = 0; p <= PIECES; p++) {
			bool changed = false;
			if (p < PIECES && (pieces >> p & 1)) {
				const uint16_t *in = pixels + p * PIECE;
				uint32_t s = 2166136261u ^ in[PIECE - 1];
				for (uint8_t i = 0; i < PIECE - 1; i += 2) {
					s = (s ^ (in[i] | (uint32_t)in[i + 1] << 16)) * 16777619u;
					s ^= s >> 15;
				}
				uint16_t v = s ^ (s >> 16);
				changed = all || v != sum[p];
				sum[p] = v;
			}
			if (changed && from < 0) {
				from = p;
			} else if (!changed && from >= 0) {
				push(context, from * PIECE, y, (p - from) * PIECE, 1, pixels + from * PIECE);
				from = -1;
			}
		}
	}
};

// How far each pixel of a row is from the digit, from the map of that: its cells are 2 x 2 pixels
ONE_COPY static void awayRow(const uint8_t *map, int16_t y, uint8_t *away) {
	const uint8_t *a = map + (y >> 1) * 68, *b = (y & 1) && (y >> 1) + 1 < 120 ? a + 68 : a;
	int32_t s = a[0] + b[0];
	for (int16_t c = 0; c < 67; c++) {
		int32_t next = a[c + 1] + b[c + 1];
		*away++ = s >> 1;
		*away++ = (s + (c < 66 ? next : s)) >> 2;
		s = next;
	}
	*away = s >> 1;
}

// A row of a digit that's kept as runs, see LiveFilmsArt.h and LiveDioramaArt.h: what each pixel of over is. False if there's nothing.
// The column that was origin is at axis now, and it's wide / 256 as wide.
ONE_COPY static bool runsRow(const uint8_t *letter, int32_t y, int32_t origin, int32_t axis, int32_t wide, uint8_t *over) {
	const int32_t line = letter == nullptr ? -1 : y - letter[0];
	if (line < 0 || line >= letter[1]) {
		return false;
	}
	__builtin_memset(over, 0, WIDE);
	const uint8_t *run = letter + (letter[2 + line * 2] | letter[3 + line * 2] << 8);
	int32_t x = *run++ - origin;
	for (; *run; run += 2) {
		const int32_t from = most(axis + (x * wide >> 8), 0), to = least(axis + ((x + run[0]) * wide >> 8), WIDE);
		x += run[0];
		for (int32_t k = from; k < to; k++) {
			over[k] = run[1];
		}
	}
	return true;
}

#pragma GCC pop_options

// ---- What they have in common ----

// Colours from one to the next: { from which number, red, green, blue }, until the next one starts
struct Tone {
	uint8_t at, r, g, b;
};

template <size_t N> static inline void mixTones(uint16_t *colors, const Tone (&tones)[N]) {
	for (size_t t = 0; t < N; t++) {
		uint16_t end = t + 1 < N ? tones[t + 1].at : 256;
		const Tone &a = tones[t], &b = tones[t + 1 < N ? t + 1 : t];
		for (uint16_t i = a.at; i < end; i++) {
			int32_t k = i - a.at, of = end - a.at;
			uint8_t r = a.r + (b.r - a.r) * k / of, g = a.g + (b.g - a.g) * k / of, bl = a.b + (b.b - a.b) * k / of;
			colors[i] = (r >> 3) << 11 | (g >> 2) << 5 | bl >> 3;
		}
	}
}

// One of eight colours, from 0, dark, to 5
static inline uint8_t brightOf(uint8_t hue, uint8_t shade) { return 200 + (hue & 7) * 6 + shade; }

#endif
