#include "LiveCanvas.h"
#include "LiveDioramaArt.h"

/*
 * A town of a model railway, where people change the numbers, see LiveScenes.cpp. All that's drawn is made by tools/facekit/diorama.py and is in the
 * file system. Here's what everybody does. From left to right: flats, a café, an advertising column, a billboard, a crane and a station.
 */

const uint8_t *LiveClock::diorama = nullptr;

void LiveClock::setDioramaColors() {
	static_assert(DISPLAYS * 256 <= COLORS, "Each has colours of its own, for the day and for the night");
	for (uint16_t i = 0; i < COLORS; i++) {
		colors[i] = diorama == nullptr ? 0 : ((const uint16_t *)(diorama + DIORAMA_COLORS))[i];
	}
}

// Whether it's dark, by what time the displays say it is
bool LiveClock::isNight() const {
	auto number = [&](uint8_t d) { return shapes[d] >= '0' && shapes[d] <= '9' ? shapes[d] - '0' : 0; };
	int32_t hour = number(0) * 10 + number(1);
	if (shapes[5] == 'p' || shapes[5] == 'a') {
		hour = hour % 12 + (shapes[5] == 'p' ? 12 : 0);
	}
	return hour < 7 || (hour >= 19 && hour < 24);
}

HOT_ONE void LiveClock::drawDiorama(Canvas &c) {
	const uint8_t d = c.display;
	const uint8_t *art = diorama;
	if (art == nullptr) {
		return;
	}
	enum { FLATS, CAFE, COLUMN, BILLBOARD, CRANE, STATION };
	enum { TWO = 8, INK = 16, OWN = 24 };		// What's in a row of a digit, see LiveDioramaArt.h
	// How long a change takes, and if it's in a hurry. After that somebody may still have to climb down.
	static const uint8_t SLOW[] = { 70, 110, 80, 90, 64, 12 }, QUICK_[] = { 14, 20, 16, 20, 18, 8 }, AFTER[] = { 0, 16, 0, 26, 60, 0 };
	struct Placed {
		int16_t dx, dy;
		uint8_t thing, frame;
	};
	struct Room {
		Pen pen;
		uint16_t mixed[128];
		uint8_t over[WIDTH], other[WIDTH], hot[HEIGHT / 8 + 1];		// What's of the digit in this row, and of the one before it
		Placed placed[8];
	};
	static_assert(SCRATCH >= sizeof(Room), "Scenes need more memory");
	Room &r = *(Room *)c.scratch();

	const int32_t t = ages[d], TAKES = lives[d] < 40 ? QUICK_[d] : takes(d, SLOW[d]);
	const bool busy = t < TAKES, after = t < TAKES + (lives[d] < 40 ? 6 : AFTER[d]);
	if (!c.all && !busy && (frame + d) & 1) {		// Half as often will do for what isn't a number
		return;
	}
	const uint16_t now = busy ? frame : frame - ((frame + d) & 1);
	const char was = flipFrom[d], is = shapes[d];
	auto digitOf = [](char glyph) { return glyph >= '0' && glyph <= ':' ? glyph - '0' : glyph == 'a' ? 11 : glyph == 'p' ? 12 : -1; };
	auto letterOf = [&](char glyph) { return digitOf(glyph) < 0 || dioramaDigits[d][0] == 0 ? nullptr : art + dioramaDigits[d][digitOf(glyph)]; };

	__builtin_memset(r.hot, 0, sizeof(r.hot));
	auto stir = [&](int32_t from, int32_t to) {
		for (int32_t y = most(from, 0); y < least(to, HEIGHT); y++) {
			r.hot[y >> 3] |= 1 << (y & 7);
		}
	};
	uint32_t state = is;			// Of what changes now and then: another number draws everything again
	auto with = [&](uint32_t v) { state = state * 1000003u + v; };
	uint8_t many = 0;
	auto place = [&](uint8_t thing, uint8_t frame_, int32_t dx = 0, int32_t dy = 0, bool moves = false) {
		r.placed[many++] = { (int16_t)dx, (int16_t)dy, thing, frame_ };
		with(thing * 64 + frame_ + (dx * 512 + dy) * 4096);
		if (moves) {
			stir(dioramaThings[thing].y + dy, dioramaThings[thing].y + dy + dioramaThings[thing].high);
		}
	};
	// Something that somebody does for a while, once in so many frames
	auto now_ = [&](uint32_t every, uint32_t which) { return (int32_t)((now + which * 97 + d * 131) % every); };

	// Evening comes slowly, and from left to right
	uint8_t &dark = burns[d];			// 1 by day to 9 by night, 0 if it isn't known yet. What's in things goes when the digit changes.
	const uint8_t wanted = isNight() ? 9 : 1;
	if (dark == 0) {
		dark = wanted;
	} else if (dark != wanted && now % 12 < 2 && now / 12 % 8 >= d) {
		dark += dark < wanted ? 1 : -1;
		c.all = true;			// Everything has another colour: a checksum that happens to be the same would leave a strip of the night
	}
	const int32_t night = dark - 1;
	const uint16_t *tones = colors + d * 256 + (night == 8 ? 128 : 0);
	if (night > 0 && night < 8) {
		for (uint8_t i = 0; i < 128; i++) {
			r.mixed[i] = blend(tones[i], tones[i + 128], night);
		}
		tones = r.mixed;
	}
	with(dark);

	// What hangs there: two clouds and then three stars, the first of the display
	static const uint8_t HANGS[] = { Diorama::A_CLOUD_0, Diorama::B_CLOUD_0, Diorama::C_CLOUD_0, Diorama::D_CLOUD_0, Diorama::E_CLOUD_0, Diorama::F_CLOUD_0 };
	const uint8_t hangs = HANGS[d] + (night > 4 ? 2 : 0), dangling = night > 4 ? 3 : 2, seen = night > 4 ? (night - 4) * 2 : 8 - night * 2;
	int8_t sway[3];
	for (uint8_t k = 0; k < dangling; k++) {
		sway[k] = wave((uint8_t)(now / 3 + k * 90 + d * 50)) / 100;
		with(sway[k] + 9);
	}

	// ---- What everybody does ----

	uint32_t lit[2] = {};		// The windows, 5 x 7
	int32_t turned = 0, edge = WIDE, slide = 0, swing = 0, train = 999, wiped = 0;
	uint8_t written = 0;
	char shows = is;
	if (d == FLATS) {
		const int32_t a = digitOf(was), b = digitOf(is);
		for (uint8_t k = 0; k < 35; k++) {			// Everybody goes to bed when they like
			const bool there = b >= 0 && dioramaWindows[b][k / 5] >> k % 5 & 1, before = a >= 0 && dioramaWindows[a][k / 5] >> k % 5 & 1;
			if (busy && t < (int32_t)(chance(k, is + was * 7) % (TAKES - 2)) ? before : there) {
				lit[k / 32] |= 1u << (k & 31);
			}
		}
		with(lit[0]);
		with(lit[1] + now / 40 * 8);
		// Somebody comes home, and somebody goes out
		const int32_t at = now_(700 - more(420), 1), step = now / 3 % 4;
		if (at < 86) {
			place(Diorama::WALKER, step, -56 + at, 0, true);
		} else if (at >= 180 && at < 264) {
			place(Diorama::WALKER, step, 28 + (at - 180), 0, true);
		}
	} else if (d == CAFE) {
		static const int16_t HAND_X = 44, HAND_Y = 102, REST_X = 36, REST_Y = 124;
		const int32_t WIPES = digitOf(was) < 0 ? 1 : TAKES * 3 / 8;
		int32_t x = REST_X, y = REST_Y;
		uint8_t does = 0;
		auto to = [&](char glyph) { r.pen.trace(glyph, 74, 101, 130, 118); };
		to(is);
		if (t < WIPES) {
			wiped = 54 + 98 * (t + 1) / WIPES;
			x = 72 + wave((uint8_t)(t * 24)) * 30 / 256;
			y = wiped;
			does = 2;
			shows = was;
			to(was);
		} else if (r.pen.n > 0 && busy) {
			written = doneOf(t, WIPES, TAKES);
			const uint8_t p = least(written, POINTS - 1);
			x = r.pen.x[p] / 8;
			y = r.pen.y[p] / 8;
			does = t >> 1 & 1;
		} else {
			written = r.pen.n;
			if (after && r.pen.n > 0) {			// Back to where he waits
				const int32_t k = gently(t - TAKES + 1, AFTER[d]);
				x = (r.pen.x[POINTS - 1] / 8 * (256 - k) + REST_X * k) / 256;
				y = (r.pen.y[POINTS - 1] / 8 * (256 - k) + REST_Y * k) / 256;
			}
		}
		if (t < 6) {
			x = (x * (t + 1) + REST_X * (5 - t)) / 6;
			y = (y * (t + 1) + REST_Y * (5 - t)) / 6;
		}
		r.pen.thick(37);
		if (after) {
			stir(0, HEIGHT);
		}
		place(Diorama::CAFE_LADDER, 0, x - HAND_X);
		place(Diorama::WAITER, does, x - HAND_X, y - HAND_Y);
		const int32_t at = now_(160, 2);
		place(Diorama::GUESTS, at < 22 ? 1 : at >= 80 && at < 102 ? 2 : 0);
	} else if (d == COLUMN) {
		// Once around, so that two other posters come by
		const int32_t EVERY_ = 1500 - more(1100), at = now_(EVERY_, 0);
		turned = busy ? gently(t + 1, TAKES) * 3 : t == 255 && at < 160 ? gently(at, 160) * 3 : 0;
		if (turned) {
			stir(66, 200);
			with(turned);
		}
		place(Diorama::READER, now_(140, 3) < 20);
		place(Diorama::FAMILY, busy || now_(190, 4) < 40 ? now / 8 & 1 : 0);
	} else if (d == BILLBOARD) {
		const int32_t UP = TAKES / 6, GROUND = 80;
		// Up the ladder, along with the paper, and down again
		int32_t x = 18, y = GROUND;
		if (busy) {
			edge = 14 + 108 * gently(most(t - UP, 0), TAKES - UP) / 256;
			const int32_t at = least(edge, 116) - 98, high = wave((uint8_t)(t * 7)) * 24 / 256 + 4, k = least(t * 256 / most(UP, 1), 256);
			x = (18 * (256 - k) + at * k) / 256;
			y = (GROUND * (256 - k) + high * k) / 256;
		} else if (after && lives[d] >= 40) {
			y = 4 + (GROUND - 4) * gently(t - TAKES + 1, AFTER[d]) / 256;
		}
		const int32_t at = now_(1100 - more(700), 2);		// The car goes for a drive
		const int32_t car = at < 50 ? -at * at / 16 : at < 420 ? -200 : at < 480 ? (480 - at) * (480 - at) / 30 : 0;
		if (after) {
			stir(0, HEIGHT);
		}
		if (car > -110) {
			place(Diorama::CAR, 0, car, 0, car != 0);
		}
		place(Diorama::DOG, now_(120, 1) < 50 ? now / 4 & 1 : 0);
		place(Diorama::LADDER, 0, x);
		place(Diorama::PASTER, busy && t >= UP ? t >> 2 & 1 : 0, x, y);
	} else if (d == CRANE) {
		const int32_t HALF = TAKES / 2, AWAY = 150;
		if (busy && t < HALF) {
			const int32_t k = (t + 1) * 256 / HALF;
			slide = -AWAY * (k * k >> 8) / 256;
			swing = k * 14 / 256;			// It hangs behind when it's pulled along
			shows = was;
		} else if (busy) {
			const int32_t k = (TAKES - 1 - t) * 256 / most(TAKES - HALF, 1);
			slide = -AWAY * (k * k >> 8) / 256;
			swing = -k * 12 / 256;
		} else if (after) {
			swing = wave((uint8_t)((t - TAKES) * 9)) * (AFTER[d] - (t - TAKES)) * 9 / (AFTER[d] * 256);
		} else {
			swing = wave((uint8_t)(now * 2)) * (2 + more(3)) / 256;
		}
		if (busy || after) {
			stir(0, 170);
		}
		with(slide * 64 + swing);
		place(Diorama::WORKERS, busy ? t / 5 & 1 : 0);
		place(Diorama::FOREMAN, busy ? t / 7 & 1 : now_(150, 1) < 24);
	} else {
		static const int16_t LONG = 133, STOPS = -LONG;
		const int32_t at = now_(760 - more(420), 0);
		if (at < 90) {
			train = STOPS + 275 * (90 - at) / 90 * (90 - at) / 90;
		} else if (at < 230) {
			train = STOPS;
		} else if (at < 320) {
			train = STOPS - 410 * (at - 230) / 90 * (at - 230) / 90;
		}
		if (train != 999 && train != STOPS) {
			stir(150, 206);
		}
		with(train + 999);
		if (busy) {
			stir(66, 146);
		}
		place(Diorama::TRAVELLERS, at >= 50 && at < 110 ? now / 6 & 1 : 0);
		place(Diorama::GUARD, at >= 212 && at < 262);
	}
	// A real mouse, on the table all of this stands on
	static const uint8_t MICE[] = { Diorama::A_MOUSE, Diorama::B_MOUSE, Diorama::C_MOUSE, Diorama::D_MOUSE, Diorama::E_MOUSE, Diorama::F_MOUSE };
	const int32_t mouse = (frame - ((frame + d) & 1)) % (1900 - more(1300)) * 6 - 100 - d * PITCH;
	if (mouse > -WIDE && mouse < WIDE) {
		place(MICE[d], now / 2 & 1, mouse, 0, true);
	}
	if (busy && (d == FLATS || d == COLUMN)) {
		stir(18, 200);
	}

	// ---- And how that looks ----

	const uint8_t *picture;
	auto part = [&](const Placed &p, int32_t y, int32_t dx, bool behind, uint8_t much = 8) {
		const DioramaThing &thing = dioramaThings[p.thing];
		const int32_t in = y - thing.y - p.dy;
		if (in < 0 || in >= thing.high) {
			return;
		}
		const uint8_t *from = art + thing.at + ((int32_t)p.frame * thing.high + in) * thing.wide * 2;
		const int32_t left = thing.x + dx;
		for (int32_t x = most(left, 0), end = least(left + thing.wide, WIDE); x < end; x++) {
			const uint8_t *dot = from + (x - left) * 2;
			if (dot[1] && !(behind && picture[x] & 128)) {
				c.pixels[x] = dot[1] >= 14 && much == 8 ? tones[dot[0]] : blend(c.pixels[x], tones[dot[0]], (dot[1] + 1) * much / 16);
			}
		}
	};
	auto shade = [&](int32_t from, int32_t to, uint8_t much) {
		for (int32_t x = most(from, 0); x < least(to, WIDE); x++) {
			c.pixels[x] = blend(c.pixels[x], 0, much);
		}
	};
	const uint8_t *letter = letterOf(shows), *before = letterOf(was);
	const uint8_t look = c.look(state);
	for (int32_t y = 0; y < HIGH; y++) {
		if (c.same(y, r.hot[y >> 3] >> (y & 7) & 1 ? 0 : look)) {
			continue;
		}
		picture = art + dioramaPlaces[d] + y * WIDTH;
		for (int32_t x = 0; x < WIDE; x++) {
			c.pixels[x] = tones[picture[x] & 127];
		}
		for (uint8_t k = 0; k < dangling; k++) {
			const DioramaThing &thing = dioramaThings[hangs + k];
			for (uint8_t side = 0; side < (night > 4 ? 1 : 2) && y < thing.y + 3; side++) {
				const int32_t x = thing.x + thing.wide / 2 + sway[k] * y / most(thing.y, 1) + (night > 4 ? 0 : side * 14 - 7);
				if (!(picture[x] & 128)) {
					c.pixels[x] = blend(c.pixels[x], 0xffff, 2);
				}
			}
			part({ 0, 0, (uint8_t)(hangs + k), 0 }, y, sway[k], true, seen);
		}

		if (d == FLATS) {
			const int32_t row = (y - PANE_Y) / PANE_DOWN - 1, in = (y - PANE_Y) % PANE_DOWN;
			const DioramaThing &pane = dioramaThings[Diorama::PANES];
			for (uint8_t i = 0; i < 5 && y >= PANE_Y && row >= 0 && row < 7 && in < pane.high; i++) {
				const uint8_t k = row * 5 + i;
				if (lit[k / 32] >> (k & 31) & 1) {
					const uint32_t s = chance(k, 21);
					uint8_t kind = s % 16;			// Half have nothing to see, a quarter somebody who moves now and then
					kind = kind < 7 ? 0 : kind < 12 ? 1 + kind % 3 : 4 + kind % 3 * 2 + (chance(k, now / 40) & 1);
					const uint8_t *from = art + pane.at + ((int32_t)kind * pane.high + in) * pane.wide * 2;
					for (int32_t x = 0; x < pane.wide; x++) {
						c.pixels[PANE_X + (i + 1) * PANE_ACROSS + x] = tones[from[x * 2]];
					}
				}
			}
		} else if (d == CAFE && y >= 53 && y < 151 && r.pen.n > 0) {
			c.cover.clear();
			r.pen.row(y, c.cover, 0, 0, 0, shows == was && t < TAKES * 3 / 8 ? 255 : written);
			Grain grain(y, 5);
			const bool smudged = wiped && y < wiped - 3;
			for (int32_t x = 24; x < 111; x++) {
				const int32_t v = grain.next(64), much = c.cover.at[x] * (smudged ? 2 : v < 7 ? 3 : 8) >> 8;
				if (much > 0) {
					c.pixels[x] = blend(c.pixels[x], tones[0], much);
				}
			}
		} else if (d == COLUMN && y >= 70 && y < 192) {
			const bool on = y >= 74 && y < 188;
			const uint8_t *old = letterOf(was);
			const bool one = on && runsRow(letterOf(is), y, 67, 67, 256, r.over), two = on && turned && runsRow(old, y, 67, 67, 256, r.other);
			for (int32_t x = -41; x <= 41; x++) {
				const int32_t far = size(x), a = x < 0 ? -columnTurns[far] : columnTurns[far], u = a + turned;
				const int32_t which = (u + 128) >> 8, v = u - which * 256;
				uint16_t &pixel = c.pixels[67 + x];
				if (on && size(v) < 100) {
					if (which % 3 == 0) {
						const bool last = busy && which < 2;
						const char glyph = last ? was : is;
						const uint8_t in = (last ? two : one) ? (last ? r.other : r.over)[67 + v * 86 / 256] : 0;
						pixel = tones[glyph == ':' ? 0 : glyph % 3];
						if (in >= INK) {
							pixel = blend(pixel, tones[3], (in & 7) + 1);
						}
					} else {
						const DioramaThing &poster = dioramaThings[Diorama::POSTERS];
						const int32_t line = y - 74;
						if (line < poster.high) {
							pixel = tones[art[poster.at + ((which % 3 == 1 ? 0 : poster.high) + line) * poster.wide * 2 + within((v + 100) * poster.wide / 200, 0, poster.wide - 1) * 2]];
						}
					}
				}
				const int32_t away = size(a - 24);			// Round: darker where it turns away from the sun
				if (away > 70) {
					pixel = blend(pixel, tones[5], away > 180 ? 4 : away > 140 ? 3 : away > 105 ? 2 : 1);
				}
			}
		} else if (d == BILLBOARD && y >= 37 && y < 142) {
			const bool one = runsRow(letterOf(is), y, 67, 67, 256, r.over), two = busy && runsRow(before, y, 67, 67, 256, r.other);
			for (int32_t x = 14; x < 121; x++) {
				const bool there = x < edge;
				const char glyph = there ? is : was;
				const uint8_t paper = (glyph & 3) * 2, in = (there ? one : two) ? (there ? r.over : r.other)[x] : 0;
				c.pixels[x] = in >= INK ? blend(tones[paper], tones[paper + 1], (in & 7) + 1) : tones[paper];
				if (busy && x >= edge && x < edge + 9) {		// The end of it still curls
					c.pixels[x] = blend(tones[8], tones[9], x - edge);
				} else if (busy && x >= edge + 9 && x < edge + 14) {
					c.pixels[x] = blend(c.pixels[x], 0, 2);
				}
				if (x == 41 || x == 68 || x == 95 || y == 37) {
					c.pixels[x] = blend(c.pixels[x], 0, 1);
				}
			}
		} else if (d == CRANE) {
			const int32_t dx = slide + swing * most(y - 33, 0) / 110;
			part({ 0, 0, Diorama::HOOK, 0 }, y, dx, false);
			if (runsRow(letter, y, 67, 67 + dx, 256, r.over)) {
				for (int32_t x = 0; x < WIDE; x++) {
					const uint8_t in = r.over[x];
					if (in >= OWN) {
						c.pixels[x] = tones[in - OWN];
					} else if (in >= TWO) {
						c.pixels[x] = blend(c.pixels[x], tones[2], (in & 7) + 1);
					}
				}
			}
		} else if (d == STATION) {
			for (int32_t k = 0; train != 999 && k < 4; k++) {
				const uint8_t thing = k == 0 ? Diorama::ENGINE : Diorama::CARRIAGE;
				const int32_t x = train + k * 133;
				if (x > -140 && x < WIDE) {
					part({ 0, 0, thing, 0 }, y, x - (k == 0 ? 9 : 0), true);
				}
			}
			static const int16_t HINGE = 106, FLAP = 38;
			const int32_t up = HINGE - y;
			if (size(up) <= FLAP) {
				// A card falls: the upper half of the old one, and then the lower half of the new one
				const int32_t lean = busy ? wave((uint8_t)(64 + (t + 1) * 128 / TAKES)) : -256, tall = FLAP * size(lean) / 256;
				const bool card = busy && size(up) <= tall && (up > 0) == (lean > 0);
				const uint8_t *from = card ? (lean > 0 ? before : letter) : busy && up < 0 ? before : letter;
				const int32_t at = card && lean != 0 ? HINGE - up * 256 / size(lean) : y;
				const bool any = runsRow(from, at, 67, 67, 256, r.over);
				for (int32_t x = 31; x < 104; x++) {
					c.pixels[x] = tones[up == 0 ? 3 : card && size(up) == tall ? 4 : up > 0 ? 0 : 1];
					if (any && up != 0 && r.over[x] >= INK) {
						c.pixels[x] = blend(c.pixels[x], tones[2], (r.over[x] & 7) + 1);
					}
				}
				if (card && size(lean) < 230) {
					shade(31, 104, 1 + (230 - size(lean)) / 70);
				} else if (up < 0 && up > -5) {
					shade(31, 104, 2);			// Under the upper half it's in the shade
				}
			}
		}
		for (uint8_t k = 0; k < many; k++) {
			part(r.placed[k], y, r.placed[k].dx, false);
		}
		c.put(y);
	}
}
