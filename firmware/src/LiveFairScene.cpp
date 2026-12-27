#include "LiveCanvas.h"
#include "LiveFairArt.h"

/*
 * A fair in the evening, see LiveScenes.cpp: a carousel, a teacup, a balloon, popcorn, a tin to throw at and candy floss. All of it is drawn
 * by tools/facekit/fair.py, and is in the file system. What happens here is that they turn: of each pixel of what's round it's known how far
 * around it is, so this looks up what's painted there now. The digit is in the paint. So it goes around the thing until it's out of sight,
 * and the new one comes from the other side.
 */

const uint8_t *LiveClock::fair = nullptr;

void LiveClock::setFairColors() {
	for (uint16_t i = 0; i < COLORS; i++) {
		colors[i] = fair == nullptr || i > 255 ? 0 : ((const uint16_t *)fair)[i];
	}
}

// Of two colours, k sixteenths of the second one. Low byte first.
QUICK uint32_t mixed(uint32_t a, uint32_t b, uint32_t k) {
	return (((a & 0xf81f) * (16 - k) + (b & 0xf81f) * k) >> 4 & 0xf81f) | (((a & 0x07e0) * (16 - k) + (b & 0x07e0) * k) >> 4 & 0x07e0);
}

// How a display's thing turns. A full turn is TURN; the digit is before us at 0, and what's on the other side at HALF.
struct Turning {
	static const int32_t TURN = 512 * 16, HALF = TURN / 2;
	int32_t left;			// How far it still has to go
	uint16_t at, last;		// Where it is, and in which frame that was
	int16_t speed;
	uint16_t drawn;			// Where it was drawn
	char glyphs[2];			// What's on each side
	char wanted;
	uint8_t known;
};

HOT_ONE void LiveClock::drawFair(Canvas &c) {
	const uint8_t d = c.display;
	const uint8_t *art = fair;
	if (art == nullptr) {
		return;
	}
	struct Room {
		uint16_t native[256];
		uint8_t row[WIDTH + 4];
		int16_t x[14], y[14];
		uint8_t what[14];
	};
	static_assert(SCRATCH >= sizeof(Room), "Scenes need more memory");
	static_assert(THINGS >= sizeof(Turning) + 2, "It's kept there, before what Canvas::moves() has");
	Room &r = *(Room *)c.scratch();
	for (uint16_t i = 0; i < 256; i++) {
		r.native[i] = __builtin_bswap16(colors[i]);
	}

	// ---- How it turns ----
	Turning turn;
	__builtin_memcpy(&turn, things[d], sizeof(turn));
	const FairBody &body = fairBodies[d];
	const bool handled = d == 1;		// The cup has a handle, so that goes all around
	const int32_t t = ages[d];
	const char glyph = shapes[d];
	const int32_t waits = d == 4 ? 4 : 0;			// The ball has to hit it first
	if (turn.known != 0x5a) {
		turn = {};
		turn.known = 0x5a;
		turn.glyphs[0] = turn.glyphs[1] = turn.wanted = glyph;
		turn.last = frame;
	}
	if (glyph != turn.wanted && t >= waits) {
		turn.wanted = glyph;
		if (handled) {
			turn.left = turn.left > Turning::HALF ? turn.left : turn.left + Turning::TURN;
		} else {
			if (turn.left < Turning::HALF * 5 / 8) {		// Or else the side that's to come isn't in sight yet
				turn.left += Turning::HALF;
			}
			turn.glyphs[(turn.at + turn.left) / Turning::HALF & 1] = glyph;
		}
	}
	int32_t frames = within((uint16_t)(frame - turn.last), 0, 12);
	turn.last = frame;
	if (turn.left == 0 && frames > 0 && lives[d] > 200 && t > 60 && (frame / 4 + d * 83) % 125 == 0) {
		turn.left = Turning::TURN;			// And now and then it shows itself from all sides
	}
	const int32_t rush = (lives[d] < 40 ? 105 : 42) * (handled ? 2 : 1);
	for (; frames > 0 && turn.left > 0; frames--) {
		int32_t fast = least(turn.speed + rush, rootOf(turn.left * 2 * rush));		// So that it comes to rest in time
		turn.speed = most(fast, 40);
		int32_t step = least(turn.speed, turn.left);
		turn.left -= step;
		turn.at = (turn.at + step) % Turning::TURN;
		if (handled && turn.left < Turning::HALF) {
			turn.glyphs[0] = turn.wanted;
		}
	}
	if (turn.left == 0) {
		turn.speed = 0;
		turn.glyphs[0] = turn.glyphs[1] = turn.wanted;
	}
	const bool turns = turn.at != turn.drawn || c.all;
	turn.drawn = turn.at;
	__builtin_memcpy(things[d], &turn, sizeof(turn));
	const int32_t around = turn.at / 16;
	const uint8_t *letters[2];
	for (uint8_t s = 0; s < 2; s++) {
		char g = turn.glyphs[s];
		uint8_t n = g >= '0' && g <= ':' ? g - '0' : g == 'a' ? 11 : g == 'p' ? 12 : 13;		// Without one there's a star
		letters[s] = handled && s == 1 ? nullptr : art + FAIR_LETTERS + n * FAIR_DIGIT_HIGH * FAIR_DIGIT_WIDE / 2;
	}

	// ---- What flies ----
	uint8_t flying = 0;
	int32_t top = 999, foot = -99;
	auto flies = [&](int32_t x, int32_t y, uint8_t what) {
		const FairThing &thing = fairThings[what];
		if (flying < 14 && x > -thing.wide && x < WIDTH && y > -thing.high && y < HEIGHT) {
			r.x[flying] = x;
			r.y[flying] = y;
			r.what[flying++] = what;
			top = least(top, y);
			foot = most(foot, y + thing.high);
		}
	};
	const int32_t LOOSE = 4 + more(12);			// Balloons that somebody let go
	for (int32_t k = 0; k < LOOSE; k++) {
		uint32_t s = chance(k, 17);
		int32_t all = 640 + (s & 127), up = (frame + d + (s >> 7)) % all;
		flies((int32_t)((s >> 12) % WORLD) + up / 4 + wave((uint8_t)(up * 2 + s)) / 40 - d * PITCH, 236 - up / 2, s % 3);
	}
	if (d == 3) {				// Popcorn that jumps, and more of it with a new digit
		for (int32_t k = 0; k < 7; k++) {
			int32_t age = t < 45 ? t - k : k == 0 ? (int32_t)(frame % 70) : -1;
			uint32_t s = chance(k + (t < 45 ? 0 : frame / 70), t < 45 ? 5 + (uint8_t)glyph : 6);
			if (age >= 0 && age < 45) {
				int32_t out = (int32_t)(s % 41) - 20;
				int32_t up = age * (34 + (int32_t)(s >> 8) % 14) / 10 - age * age / 7;
				if (up > 0) {			// And it falls in the heap again
					flies(58 + out + age * out / 14, 50 - up, 3 + (k & 1));
				}
			}
		}
	}
	if (d == 4 && t < 26 && flipFrom[d] != 0) {			// The ball that hits the tin
		flies(t < 5 ? 128 - t * 10 : 88 + (t - 5) * 7 / 2, t < 5 ? 190 - t * 17 : 122 - (t - 5) * 5 + (t - 5) * (t - 5), 5);
	}
	if (flying) {
		c.moves(top * 8, foot * 8);
	} else {
		c.movesNot();
	}

	// ---- The rows ----
	const uint8_t step = frame / 3 % FAIR_STEPS, blink = frame / 9 % 3, look = c.look(1);
	const bool blinks = step != flipDrawn[d] || c.all;
	flipDrawn[d] = step;			// Also when the lamps change
	const uint32_t *rows = (const uint32_t *)(art + FAIR_ROWS);
	const uint8_t (*lamps)[4] = (const uint8_t (*)[4])(art + FAIR_LAMPS);
	const uint8_t *paint = art + body.paint, *glow = art + FAIR_GLOW;
	const uint16_t *native = r.native;
	const uint16_t shadow = native[FAIR_SHADOW], white = native[FAIR_WHITE];
	static const uint8_t pairs[11][2] = { { 0, 0 }, { 0, 1 }, { 1, 1 }, { 1, 2 }, { 2, 2 }, { 2, 3 }, { 3, 3 }, { 3, 4 }, { 4, 4 }, { 0, 2 }, { 1, 3 } };		// See CODES in fair.py
	uint16_t inks[5] = {}, mixes[11] = {};
	for (uint8_t i = 0; i < 4; i++) {
		inks[i + 1] = native[body.ink[i]];
	}
	for (uint8_t i = 1; i < 11; i++) {
		mixes[i] = pairs[i][0] ? mixed(inks[pairs[i][0]], inks[pairs[i][1]], 8) : inks[pairs[i][1]];
	}
	// Where the handle is: it goes along, a quarter of a turn from the digit
	const uint8_t at = 64 - around / 2;
	const int32_t aside = wave(at), before = wave((uint8_t)(at + 64));
	auto handle = [&](int32_t y) {
		static const uint8_t bow[15][2] = { { 88, 113 }, { 97, 111 }, { 108, 109 }, { 117, 110 }, { 124, 112 }, { 129, 117 }, { 132, 123 }, { 132, 129 }, { 130, 136 }, { 126, 143 }, { 120, 149 }, { 114, 154 }, { 106, 159 }, { 95, 163 }, { 86, 166 } };		// Twice as far to the side
		if (y < 100 || y > 174) {
			return;
		}
		for (uint8_t part = 0; part < 2; part++) {
			c.cover.clear();
			for (uint8_t i = 0; i < 14; i++) {
				c.line(481 + bow[i][0] * aside / 64, bow[i][1] * 8, 481 + bow[i + 1][0] * aside / 64, bow[i + 1][1] * 8, part ? 15 : 34, y);
			}
			c.paint(part ? FAIR_GOLD : FAIR_AMBER);
		}
	};

	for (int32_t y = 0; y < HIGH; y++) {
		const bool round = y >= body.y && y < body.y + body.high, ponies = d == 0 && y >= FAIR_TOP && y < FAIR_FOOT;
		bool lit = false;
		for (uint16_t i = fairLampStarts[d]; i < fairLampStarts[d + 1] && blinks && !lit; i++) {
			lit = size(lamps[i][1] - y) <= 8;
		}
		if (c.same(y, look, (round && turns) || (ponies && blinks) || lit || c.moved(y))) {
			continue;
		}
		const uint8_t *in = art + FAIR_RUNS + rows[ponies ? DISPLAYS * HEIGHT + step * (FAIR_FOOT - FAIR_TOP) + y - FAIR_TOP : d * HEIGHT + y];
		for (int32_t x = 0; x < WIDE;) {
			uint8_t n = *in++;
			if (n < 128) {
				for (n++; n > 0; n--) {
					r.row[x++] = *in++;
				}
			} else {
				uint8_t v = *in++;
				for (n -= 126; n > 0; n--) {
					r.row[x++] = v;
				}
			}
		}
		for (int32_t x = 0; x < WIDE; x++) {
			c.pixels[x] = colors[r.row[x]];
		}
		auto fly = [&](bool far) {
			for (uint8_t k = 0; k < flying; k++) {
				const FairThing &thing = fairThings[r.what[k]];
				int32_t row = y - r.y[k];
				if ((r.what[k] < 3) != far || row < 0 || row >= thing.high) {
					continue;
				}
				const uint8_t *from = art + thing.at + row * thing.wide * 2;
				for (int32_t i = 0; i < thing.wide; i++, from += 2) {
					int32_t x = r.x[k] + i;
					if (from[1] && x >= 0 && x < WIDE && (!far || r.row[x] < FAIR_FAR)) {		// Behind what stands here
						c.pixels[x] = __builtin_bswap16(mixed(__builtin_bswap16(c.pixels[x]), native[from[0]], from[1] + (from[1] >> 3)));
					}
				}
			}
		};
		fly(true);
		if (handled && before < 0) {
			handle(y);
		}
		if (round) {
			const uint8_t *map = art + body.map + (y - body.y) * body.wide * 3;
			for (uint16_t *to = c.pixels + body.x, *end = to + body.wide; to < end; to++, map += 3) {
				uint32_t much = map[2] >> 4;
				if (much == 0) {
					continue;
				}
				uint32_t u = map[0] + around, column = u & 255;
				uint32_t color = native[paint[map[1] * 256 + column]];
				uint32_t dx = column - (128 - FAIR_DIGIT_WIDE / 2), dy = (uint32_t)map[1] - body.digit;
				const uint8_t *letter = letters[u >> 8 & 1];
				if (dx < FAIR_DIGIT_WIDE && dy < FAIR_DIGIT_HIGH && letter != nullptr) {
					uint32_t i = dy * FAIR_DIGIT_WIDE + dx, code = letter[i >> 1] >> (i & 1) * 4 & 15;
					if (code) {
						color = pairs[code][0] ? mixes[code] : mixed(color, mixes[code], 8);
					}
				}
				uint32_t light = map[2] & 15;
				if (light < 8) {
					color = mixed(color, shadow, 8 - light);
				} else if (light > 8) {
					color = mixed(color, white, light - 8);
				}
				*to = __builtin_bswap16(much == 15 ? color : mixed(__builtin_bswap16(*to), color, much));
			}
		}
		if (handled && before >= 0) {
			handle(y);
		}
		fly(false);
		for (uint16_t i = fairLampStarts[d]; i < fairLampStarts[d + 1]; i++) {
			const uint8_t *lamp = lamps[i];
			int32_t dy = y - lamp[1], near = lamp[2] ? 1 : 2;
			if (size(dy) * near > 8 || (i + blink) % 3 == 0) {
				continue;
			}
			const uint8_t *from = glow + (8 + dy * near) * 17 + 8;
			uint16_t color = native[FAIR_LIT[lamp[3]]];
			for (int32_t dx = -8 / near; dx <= 8 / near; dx++) {
				int32_t x = lamp[0] - 20 + dx, k = from[dx * near];
				if (k && x >= 0 && x < WIDE) {
					c.pixels[x] = __builtin_bswap16(mixed(__builtin_bswap16(c.pixels[x]), color, k));
				}
			}
		}
		c.put(y);
	}
}
