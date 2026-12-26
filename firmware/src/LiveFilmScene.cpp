#include "LiveCanvas.h"
#include "LiveFilmsArt.h"

/*
 * Another film on each display, see LiveScenes.cpp. The pictures, the digits and what moves are drawn by tools/facekit/films.py and are in the file
 * system, and so is how it moves: here's only what to do with that. A digit that changes turns around, the film goes on.
 */

const uint8_t *LiveClock::films = nullptr;

void LiveClock::setFilmColors() {
	static_assert(FILMS_PALETTES * 128 <= COLORS, "Each has colours of its own");
	for (uint16_t i = 0; i < COLORS; i++) {
		colors[i] = films == nullptr || i >= FILMS_PALETTES * 128 ? 0 : ((const uint16_t *)(films + FILMS_COLORS))[i];
	}
}

HOT_ONE void LiveClock::drawFilms(Canvas &c) {
	const uint8_t d = c.display;
	const uint8_t *art = films;
	if (art == nullptr) {
		return;
	}
	enum { SWAY, CROSS, BLINK, EASE };
	enum { RAIN = 1, BUBBLES = 2, STATIC = 8 };
	static const uint8_t MOST = 8, DROPS = 30, RISING = 13;
	struct Placed {
		int16_t x, y;
		uint8_t thing, frame;
		bool behind;
	};
	struct Room {
		Placed placed[MOST];
		int16_t x[DROPS], y[DROPS];
		uint8_t over[WIDTH];			// What's of the digit in this row
		uint8_t hot[HEIGHT / 8 + 1];
	};
	static_assert(SCRATCH >= sizeof(Room), "Scenes need more memory");
	Room &r = *(Room *)c.scratch();

	const int32_t t = ages[d], TURNS = lives[d] < 40 ? 12 : 20;
	const bool turns = t < TURNS;
	if (!c.all && !turns && (frame + d) & 1) {		// Half as often will do for what moves slowly
		return;
	}
	const uint16_t now = frame - ((frame + d) & 1);
	__builtin_memset(r.hot, 0, sizeof(r.hot));
	auto stir = [&](int32_t from, int32_t to) {
		for (int32_t y = most(from, 0); y < least(to, HEIGHT); y++) {
			r.hot[y >> 3] |= 1 << (y & 7);
		}
	};
	const ::Film &film = ::films[d];
	const uint16_t *tones = colors + film.palette * 128;
	uint8_t many = 0;
	int32_t alongX = 0, alongY = 0;		// Where to the digit has gone with what it's on
	for (uint8_t i = 0; i < film.moves && many < MOST; i++) {
		const FilmMove &m = filmMoves[film.first + i];
		const FilmThing &thing = filmThings[m.thing];
		int32_t at = (now + m.when + d * 37) % m.takes, there = m.takes * m.share / 128, x = m.x, y = m.y;
		if (at >= there) {
			continue;
		}
		uint8_t turn = at * 256 / m.takes;
		if (m.how == SWAY) {
			x += m.dx * wave(turn) / 256;
			y += m.dy * wave((uint8_t)(turn * 2 + 64)) / 256;
		} else if (m.how == CROSS) {
			int32_t k = at * 4096 / there;
			x += m.dx * k / 4096;
			y += m.dy * (m.dx == 0 ? k * k / 4096 : k) / 4096;		// What only goes down falls
		} else if (m.how == EASE) {
			int32_t k = 256 - wave((uint8_t)(turn + 64));
			x += m.dx * k / 512;
			y += m.dy * k / 512;
		}
		uint8_t f = 0;
		if (thing.frames > 1) {
			uint16_t beat = (m.how == BLINK ? at : now) / (thing.rate & 127), all = thing.rate & 128 ? thing.frames * 2 - 2 : thing.frames;
			f = beat % all;
			f = f < thing.frames ? f : all - f;
		}
		r.placed[many++] = { (int16_t)((x + 4) >> 3), (int16_t)((y + 4) >> 3), m.thing, f, m.behind != 0 };
		stir((y + 4) >> 3, ((y + 4) >> 3) + thing.high);
		if (i == film.on) {
			alongX = r.placed[many - 1].x - ((m.x + 4) >> 3);
			alongY = r.placed[many - 1].y - ((m.y + 4) >> 3);
		}
	}
	for (uint8_t k = 0; k < DROPS; k++) {
		uint32_t s = chance(k, d + 60);
		if (film.what & RAIN) {
			r.y[k] = ((s >> 8) % 270 + now * (9 + k % 4)) % 270 - 24;
			r.x[k] = (int32_t)(s >> 20) % (WIDTH + 30) - r.y[k] / 7;
		} else if ((film.what & BUBBLES) && k < RISING) {
			int32_t high = film.foot - film.top, up = ((s >> 8) + now * (3 + k % 3) / 4) % high;
			r.y[k] = film.foot - up;
			r.x[k] = film.left + (int32_t)(s >> 20) % (film.right - film.left) + wave((uint8_t)(up * 5 + k * 40)) / 90;
			stir(r.y[k] - 7, r.y[k] + 8);
		}
	}
	if (film.what & RAIN) {
		stir(0, HEIGHT);
	} else if (film.what & STATIC) {
		stir(film.top, film.foot);
	}

	// Around its upright axis: the old one until it's edge on, then the new one
	int32_t wide = 256;
	char glyph = shapes[d];
	if (turns) {
		const int32_t turn = gently(t + 1, TURNS);
		glyph = turn < 128 ? flipFrom[d] : shapes[d];
		wide = size(wave((uint8_t)(64 + turn / 2)));
		stir(0, HEIGHT);
	}
	const int8_t n = glyph >= '0' && glyph <= ':' ? glyph - '0' : glyph == 'a' ? 11 : glyph == 'p' ? 12 : -1;
	const uint8_t *letter = n < 0 ? nullptr : art + filmDigits[d][n];
	const int32_t axis = film.axis + alongX;
	const int32_t worn = more(100);			// An old film has scratches, and dust
	if (worn > 0) {
		stir(0, HEIGHT);
	}

	auto row = [&](int32_t y) {
		const uint8_t *picture = art + film.picture + y * WIDTH;
		const bool inked = runsRow(letter, y - alongY, film.axis, axis, wide, r.over);
		auto digit = [&](bool under) {				// Under what's in front in the picture, if it isn't on something that moves
			for (int32_t x = 0; x < WIDE; x++) {
				const uint8_t is = r.over[x];
				if (is && !(under && picture[x] & 128)) {
					const uint16_t under_ = is >= 24 ? tones[film.ink + 1] : c.pixels[x], color = is < 8 ? 0 : tones[film.ink + (is < 16)];
					c.pixels[x] = blend(under_, color, is < 8 ? is : (is & 7) + 1);
				}
			}
		};
		int32_t slip = 0;
		if ((film.what & STATIC) && y >= film.top && y < film.foot) {		// Some rows of a bad picture aren't where they should be
			uint32_t s = chance(y / 5, now / 6 + 900);
			slip = s % 9 == 0 ? (int32_t)(s >> 8) % 7 - 3 : 0;
		}
		for (int32_t x = 0; x < WIDE; x++) {
			c.pixels[x] = tones[picture[x] & 127];
		}
		auto things_ = [&](bool behind) {
			for (uint8_t i = 0; i < many; i++) {
				const Placed &q = r.placed[i];
				const FilmThing &thing = filmThings[q.thing];
				const int32_t in = y - q.y;
				if (q.behind != behind || in < 0 || in >= thing.high) {
					continue;
				}
				const uint8_t *from = art + thing.at + ((int32_t)q.frame * thing.high + in) * thing.wide * 2;
				for (int32_t x = most(q.x, 0), end = least(q.x + thing.wide, WIDE); x < end; x++) {
					const uint8_t *dot = from + (x - q.x) * 2;
					if (dot[1] && !(behind && picture[x] & 128)) {
						c.pixels[x] = dot[1] >= 14 ? tones[dot[0]] : blend(c.pixels[x], tones[dot[0]], (dot[1] + 1) / 2);
					}
				}
				if (inked && film.on != 255 && filmMoves[film.first + film.on].thing == q.thing) {
					digit(false);
				}
			}
		};
		if ((film.what & STATIC) && y >= film.top && y < film.foot) {
			Grain grain(y, now * 7 + 3);
			for (int32_t x = film.left; x < film.right; x++) {
				if (picture[x] == 126) {
					const bool dark = inked && r.over[within(x + slip, film.left, film.right - 1)] >= 16;
					const int32_t v = grain.next(6);
					c.pixels[x] = tones[dark ? v / 3 : 3 + v + (y + now * 3) / 40 % 2];
				}
			}
		}
		things_(true);
		if (inked && film.on == 255 && !(film.what & STATIC)) {
			digit(true);
		}
		things_(false);
		if (film.what & RAIN) {
			for (uint8_t k = 0; k < DROPS; k++) {
				int32_t in = y - r.y[k], x = r.x[k] - in / 5;
				if (in >= 0 && in < 9 + k % 9 && x >= 0 && x < WIDE) {
					c.pixels[x] = blend(c.pixels[x], tones[film.light], 2 + k % 3);
				}
			}
		} else if (film.what & BUBBLES) {
			for (uint8_t k = 0; k < RISING; k++) {
				const int32_t size_ = 5 + k % 4 * 5, dy = (y - r.y[k]) * 4;
				for (int32_t dx = -4; dx <= 4 && size(dy) <= size_ + 3; dx++) {
					int32_t far = rootOf(dx * dx * 16 + dy * dy), x = r.x[k] + dx;
					if (size(far - size_) < 3 && x >= 0 && x < WIDE) {
						c.pixels[x] = blend(c.pixels[x], tones[film.light], 4);
					}
				}
			}
		}
		if (worn > 0) {
			uint32_t s = chance(now / 5, d + 700);
			for (uint8_t k = 0; k < 3; k++, s = s * 1664525u + 1013904223u) {
				if ((int32_t)(s >> 24) * 100 / 256 < worn) {
					int32_t x = (s >> 8) % WIDE;
					c.pixels[x] = blend(c.pixels[x], k == 1 ? 0 : 0xffff, 2);
				}
			}
			uint32_t e = chance(y / 2, now / 2 + d * 300);
			if ((int32_t)(e % 1400) < worn) {
				int32_t x = (e >> 12) % (WIDE - 3);
				c.pixels[x] = c.pixels[x + 1] = 0;
			}
		}
	};

	const uint8_t look = c.look((uint8_t)shapes[d] | (uint32_t)worn << 8);
	for (int32_t y = 0; y < HIGH; y++) {
		if (c.same(y, r.hot[y >> 3] >> (y & 7) & 1 ? 0 : look)) {
			continue;
		}
		row(y);
		c.put(y);
	}
}
