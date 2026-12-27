#include "LiveCanvas.h"
#include "LiveDots.h"

/*
 * A city at night, some decades from now, see LiveScenes.cpp. It's one view, that goes on from display to display, and each digit is
 * somewhere else in it: a neon tube on a tower, a hologram in the street, a swarm of drones with lamps, the lit windows of a skyscraper, what a
 * searchlight throws on the clouds, and a screen as high as a building. If that last one has no digit there's an advertisement on it.
 */

static const uint8_t CITY_SMOG = 48, CITY_WALL = 72, CITY_WARM = 100, CITY_CYAN = 120, CITY_PINK = 150, CITY_LAMP = 180;

void LiveClock::setCityColors() {
	static const Tone tones[] = { { 0, 4, 14, 30 }, { 16, 12, 40, 62 }, { 30, 62, 58, 86 }, { 40, 150, 84, 78 }, { 47, 232, 132, 76 }, { 48, 34, 56, 78 }, { 60, 104, 134, 156 }, { 71, 236, 248, 255 },
		{ 72, 4, 7, 15 }, { 84, 18, 28, 46 }, { 92, 44, 52, 76 }, { 99, 124, 86, 88 }, { 100, 62, 36, 22 }, { 110, 214, 140, 62 }, { 119, 255, 226, 160 }, { 120, 4, 30, 44 }, { 136, 30, 170, 206 }, { 149, 226, 255, 255 },
		{ 150, 44, 6, 40 }, { 165, 226, 34, 142 }, { 179, 255, 224, 244 }, { 180, 34, 12, 6 }, { 190, 236, 92, 22 }, { 199, 255, 226, 160 } };
	mixTones(colors, tones);
}

struct CityTower {
	int16_t x, w, top;
	uint8_t shade, which;
};

void LiveClock::drawMegacity(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const int32_t LEFT = d * PITCH, STREET = 219;
	const bool quick = lives[d] < 40;
	const char glyph = shapes[d];
	const uint8_t place = d;
	struct Car {
		int16_t x, y;
		int8_t way;
		uint8_t kind;
	};
	static const uint8_t DRONES = 16;
	struct Room {
		Pen pens[3];
		CityTower far[9], mid[6];
		Car cars[26];
		uint8_t busy[HEIGHT / 8 + 1], wet[HEIGHT / 8 + 1];
		int16_t dropX[20], dropY[20];
		int16_t droneX[DRONES], droneY[DRONES];
		int8_t droneLeans[DRONES];
	};
	static_assert(SCRATCH >= sizeof(Room), "Scenes need more memory");
	Room &r = *(Room *)c.scratch();
	__builtin_memset(r.busy, 0, sizeof(r.busy));
	__builtin_memset(r.wet, 0, sizeof(r.wet));
	auto stir = [](uint8_t *rows, int32_t from, int32_t to) {
		for (int32_t y = most(from, 0); y <= least(to, HEIGHT - 1); y++) {
			rows[y >> 3] |= 1 << (y & 7);
		}
	};

	// The skyline, that's the same each time: what's far fades in the haze
	uint8_t fars = 0, mids = 0;
	for (int32_t i = LEFT / 26 - 2; i < (LEFT + WIDTH) / 26 + 1 && fars < 9; i++) {
		uint32_t s = chance(i + 60, 11);
		bool low = place == 4;		// Room for what's written on the clouds
		r.far[fars++] = { (int16_t)(i * 26 + (int32_t)(s % 9) - LEFT), (int16_t)(17 + (s >> 4) % 17), (int16_t)(low ? 176 + (s >> 9) % 26 : 74 + (s >> 9) % 74), (uint8_t)(88 + (s >> 17) % 5), (uint8_t)(s >> 20) };
	}
	for (int32_t i = LEFT / 41 - 2; i < (LEFT + WIDTH) / 41 + 1 && mids < 6; i++) {
		uint32_t s = chance(i + 60, 23);
		r.mid[mids++] = { (int16_t)(i * 41 + (int32_t)(s % 13) - LEFT), (int16_t)(26 + (s >> 4) % 17), (int16_t)(place == 4 ? 190 + (s >> 9) % 18 : 112 + (s >> 9) % 64), (uint8_t)(79 + (s >> 17) % 6), (uint8_t)(s >> 20) };
	}

	// Traffic: two lanes high up, and two over the street. It goes on where there's no display.
	const int32_t LONG = WORLD + 160, CARS = 13 + more(13);
	static const int16_t lanes[4] = { 8, 17, 203, 214 };
	uint8_t cars = 0;
	for (int32_t i = 0; i < CARS; i++) {
		uint32_t s = chance(i, 41);
		int32_t lane = i & 3, way = lane & 1 ? -1 : 1, at = (int32_t)((frame * (3 + (s & 1) + (lane > 1)) / 2 + (s >> 3)) % LONG) - 80, x = (way > 0 ? at : WORLD - at) - LEFT;
		if (x > -16 && x < WIDTH + 16) {
			r.cars[cars++] = { (int16_t)x, (int16_t)(lanes[lane] + (int32_t)(s >> 14) % 5 - 2), (int8_t)way, (uint8_t)(s >> 20) };
			stir(r.busy, r.cars[cars - 1].y - 6, r.cars[cars - 1].y + 6);
		}
	}
	// Rain, seen when it falls past something that's lit
	const uint8_t DROPS = 9;
	uint8_t tick = (frame + d) / 3 % 120;		// A third of the frames is enough for rain, and for what rolls and flickers
	for (uint8_t k = 0; k < DROPS; k++) {
		uint32_t s = chance(k, d + 51);
		r.dropX[k] = s % WIDTH;
		r.dropY[k] = (int32_t)((s >> 8) + tick * 3 * (9 + k % 4)) % 270 - 20;
		stir(r.wet, r.dropY[k], r.dropY[k] + 9);
	}
	// A koi of light, as long as a bus, that takes its time
	const int32_t SWIMS = 2600;
	int32_t swim = (frame * 5 / 4 + 1500) % SWIMS, fishX = (swim - 160) - LEFT, fishY = 176 + wave((uint8_t)(swim / 3)) / 14;
	bool fish = fishX > -110 && fishX < WIDTH + 80;
	if (fish) {
		stir(r.busy, fishY - 30, fishY + 30);
	}
	// Something burns off, over there
	const int32_t STACK = d == 1 ? 9 : d == 4 ? 124 : -99, CHIMNEY = d == 1 ? 62 : 70;
	int32_t burst = (frame + d * 90) % 260, flame = STACK > 0 && burst < 46 ? least(burst * 3, (46 - burst) * 2) : 0;
	if (flame > 0) {
		stir(r.busy, CHIMNEY - 54, CHIMNEY + 2);
	}

	// The digit's own light, and what it needs
	const int32_t OFF = quick ? 3 : 8, ON = quick ? 10 : 30;
	bool old = t < OFF;
	const char shows = old ? flipFrom[d] : glyph;
	bool any = pointsOf(shows) != nullptr, moving = t < ON + 4;
	int32_t power = !any ? 0 : 256, flick = chance(d, frame / 4);
	Pen &core = r.pens[0], &glow = r.pens[1], &wide = r.pens[2];
	if (place == 0) {			// A tube, that buzzes, and needs a few tries
		static const uint8_t tries[] = { 0, 90, 20, 200, 40, 30, 230, 120, 255, 60 };
		power = !any ? 0 : old ? (t & 1 ? 60 : 200) : t < OFF + 10 ? tries[(t - OFF)] : flick % 47 == 0 ? 170 : 256;
		core.trace(shows, 57, 116, 190, 158);
		glow = wide = core;
		core.thick(18);
		glow.thick(40);
		wide.thick(88);
		if (moving) {
			stir(r.busy, 38, 194);
		}
	} else if (place == 1) {	// A hologram, that's never quite right
		power = !any ? 0 : old ? 256 - t * 256 / OFF : least((t - OFF + 1) * 256 / (ON - OFF), 256);
		core.trace(shows, 67, 112, 226, 214);
		glow = wide = core;
		core.thick(66);
		glow.thick(84);
		wide.thick(104);
		stir(moving ? r.busy : r.wet, 24, 214);
	} else if (place == 4) {	// A searchlight
		power = !any ? 0 : old ? 256 - t * 256 / OFF : least((t - OFF + 1) * 256 / (ON - OFF), 256);
		if (flipDrawn[d] != shows || !masked[d]) {
			flipDrawn[d] = shows;
			bendWire(d, shows);
		}
		if (moving) {
			stir(r.busy, 10, 214);
		}
	} else if (place == 5) {
		core.trace(shows, 67, 108, 206, 182);
		core.thick(68);
		wide.trace(flipFrom[d], 67, 108, 206, 182);
		wide.thick(68);
		stir(moving ? r.busy : r.wet, 28, 188);
	} else if (place == 2) {	// A swarm of drones, that fly to the next digit, each its own way
		// As many as there's room for along its strokes. The others are away.
		auto needs = [&](char g) {
			const uint8_t (*points)[2] = pointsOf(g);
			int32_t all = 0;
			for (uint8_t i = 1; points != nullptr && i < POINTS; i++) {
				const int32_t dx = size(points[i][0] - points[i - 1][0]), dy = size(points[i][1] - points[i - 1][1]);
				all += dx + dy > 14 ? 0 : most(dx, dy) * 8 + least(dx, dy) * 3;
			}
			return (uint8_t)within(all / (22 * 8) + 1, 2, DRONES);
		};
		const uint8_t needsOld = needs(flipFrom[d]), needsNew = needs(glyph);
		auto spot = [&](char g, uint8_t k, uint8_t many, int32_t &x, int32_t &y) {
			const uint8_t (*points)[2] = pointsOf(g);
			const uint32_t s = chance(k, 77);
			if (g == ':' && k < 10) {			// Two rings of five, that turn. The others are away for a while.
				const uint8_t turn = k / 2 * 51 + frame;
				x = 67 * 8 + wave(turn) * 17 / 32;
				y = (k & 1 ? 152 : 72) * 8 + wave((uint8_t)(turn + 64)) * 13 / 32;
			} else if (points != nullptr && g != ':' && k < many) {
				const uint8_t p = k * (POINTS - 1) / (many - 1);
				x = 67 * 8 + (points[p][0] - 67) * 9;
				y = 108 * 8 + (points[p][1] - 134) * 7;
			} else {				// Out of sight
				x = (int32_t)(s % 200) * 8 - 260;
				y = -200 - (int32_t)(s >> 8 & 255);
			}
			x += wave((uint8_t)(tick * 6 + s)) / 64;			// They're never quite still
			y += wave((uint8_t)(tick * 5 + (s >> 8))) / 50;
		};
		int32_t top = HEIGHT * 8, foot = 0;
		const int32_t FLIES = quick ? 12 : 26, LATEST = quick ? 5 : 22;
		for (uint8_t k = 0; k < DRONES; k++) {
			const uint32_t s = chance(k, 78);
			const int32_t way = gently(t - (int32_t)(s % LATEST), FLIES), off = wave((uint8_t)(way / 2));
			int32_t x0, y0, x1, y1;
			spot(flipFrom[d], k, needsOld, x0, y0);
			spot(glyph, k, needsNew, x1, y1);
			r.droneX[k] = x0 + (x1 - x0) * way / 256 + ((int32_t)(s >> 8 & 511) - 256) * off / 256;
			r.droneY[k] = y0 + (y1 - y0) * way / 256 + ((int32_t)(s >> 17 & 511) - 320) * off / 256;
			r.droneLeans[k] = within((x1 - x0) * off / 16384, -5, 5);		// Into the wind
			if (r.droneY[k] < -120) {
				continue;
			}
			top = least(top, r.droneY[k]);
			foot = most(foot, r.droneY[k]);
		}
		stir(moving || glyph == ':' ? r.busy : r.wet, moving ? 0 : top / 8 - 8, moving ? 214 : foot / 8 + 14);
	} else if (moving) {
		stir(r.busy, 12, 214);
	}
	stir(r.busy, STREET, HEIGHT - 1);			// Water never lies still
	const uint8_t *wire = wireOf(d);
	const uint16_t drift = frame / 6;
	uint8_t look = c.look((uint8_t)glyph | (uint32_t)(place == 0 ? power : 0) << 8 | (uint32_t)clarity << 20);
	bool beacon = (frame / 16 + d) % 3 == 0;
	stir(place == 3 ? r.wet : r.busy, 0, place == 3 ? 7 : -1);

	// The advertisement: an eye, that looks around
	int32_t gaze = chance(frame / 70, 7), lookX = ((gaze & 63) - 32) * 5, lookY = ((gaze >> 6 & 31) - 16) * 4, blink = frame % 150, lid = blink < 6 ? blink * 43 : blink < 12 ? (12 - blink) * 43 : 0;
	uint8_t away[WIDTH];

	for (int32_t y = 0; y < HEIGHT; y++) {
		bool hot = r.busy[y >> 3] >> (y & 7) & 1, damp = r.wet[y >> 3] >> (y & 7) & 1, sky = place == 4 && y < 200;
		if (c.same(y, hot ? 0 : damp || sky || y >= STREET ? 121 + tick : look)) {
			continue;
		}
		// What stands in front, from where to where: nothing behind that has to be drawn
		static const uint8_t fronts[DISPLAYS][4] = { { 17, 113, 42, 240 }, { 0, 0, 0, 0 }, { 0, 0, 0, 0 }, { 17, 118, 27, 240 }, { 0, 0, 0, 0 }, { 16, 119, 30, 186 } };
		const uint8_t *front = fronts[place];
		int32_t hideFrom = y >= front[2] && y < front[3] ? front[0] : 0, hideTo = y >= front[2] && y < front[3] ? front[1] : 0;
		// The sky: smog, lit from below by all of this
		c.clouds(y + (sky ? 0 : 7), 5, 3, LEFT + (sky ? drift : 0));
		int32_t base = y * y / 900 + y / 14;
		for (int32_t x = 0; x < WIDTH; x++) {
			x = x == hideFrom && hideTo > 0 ? hideTo : x;
			c.pixels[x] = colors[within(base + (c.noise[x] >> 5) - 3, 0, 47)];
		}
		// What a searchlight throws on the clouds: an oval of light, and the digit in it. That's as uneven as they are.
		const int32_t SPOT = 84, ROUND = 66, up = y - SPOT, half = place == 4 && size(up) < ROUND ? 55 * rootOf((ROUND * ROUND - up * up) * 64) / (ROUND * 8) : 0;
		if (place == 4 && power > 0) {
			if (y > SPOT && y < 200) {			// The beam, from a lamp on a roof to both sides of that
				const int32_t part = (200 - y) * 256 / (200 - SPOT), a = 22 * 8 + (12 - 22) * part / 32 - 12, b = 22 * 8 + (122 - 22) * part / 32 + 12;
				for (int32_t x = most(a / 8, 0); x < b / 8; x++) {
					if (size(x - 67) >= half) {
						c.pixels[x] = blend(c.pixels[x], colors[CITY_SMOG + 14], y > 170 ? 2 : 1);
					}
				}
			}
			if (half > 0) {
				awayRow(wire, within(134 + up * 27 / 16, 0, HEIGHT - 1), away);
			}
			for (int32_t x = 67 - half; x < 67 + half; x++) {
				const int32_t a = any ? away[within(67 + (x - 67) * 27 / 16, 0, WIDTH - 1)] : 255, edge = least(half - size(x - 67), 12), cloud = c.noise[x] / 2 + 128;
				const int32_t light = (a < 38 ? 256 : a < 74 ? (74 - a) * 7 : 0) * power / 256, dim = (36 + cloud / 9) * edge / 12 * power / 256, v = most(light * cloud / 256, dim);
				c.pixels[x] = v > 190 ? colors[CITY_SMOG + 23] : blend(c.pixels[x], colors[CITY_SMOG + 6 + v * 17 / 200], v > 90 ? 7 : 1 + v / 16);
			}
		}
		auto tower = [&](const CityTower &b, bool near) {
			if (y < b.top || b.x + b.w < 0 || b.x >= WIDTH || (b.x >= hideFrom && b.x + b.w <= hideTo)) {
				return;
			}
			int32_t step = b.which & 1 && y < b.top + 14 ? 5 : 0, from = b.x + step, to = b.x + b.w - step;
			int32_t shade = b.shade + most((y - (near ? 150 : 110)) / (near ? 9 : 13), 0);		// The haze is thickest down there
			c.span(from * 8, to * 8, least(shade, 99));
			int32_t wx = near ? 5 : 4, wy = near ? 7 : 6, up = y - b.top - 5;
			if (up < 0 || up % wy > (near ? 2 : 1)) {
				return;
			}
			for (int32_t x = from + 3; x < to - 3; x += wx) {
				if (x > hideFrom && x < hideTo) {
					continue;
				}
				uint32_t s = chance(x + LEFT + b.which * 7, up / wy + b.top);
				if (s % (near ? 4 : 5) == 0) {
					uint8_t i = (s >> 8) % 7 == 0 ? CITY_CYAN + 12 : CITY_WARM + (near ? 5 : 2) + (s >> 5) % 5;
					c.dot(x, i);
					c.dot(x + 1, i, near ? 8 : 4);
				}
			}
		};
		for (uint8_t i = 0; i < fars; i++) {
			tower(r.far[i], false);
		}
		if (true) {
			for (uint8_t i = 0; i < mids; i++) {
				tower(r.mid[i], true);
			}
		}
		auto sign = [&](int32_t x, int32_t top, int32_t many, int32_t cell, uint8_t color, uint32_t which) {
			int32_t in = y - top, k = in / (cell * 6);
			if (in < -2 || in > many * cell * 6) {
				return;
			}
			c.span((x - 2) * 8, (x + cell * 5 + 1) * 8, CITY_WALL + 1);
			c.span((x - 3) * 8, (x - 2) * 8, color - 8);
			c.span((x + cell * 5 + 1) * 8, (x + cell * 5 + 2) * 8, color - 8);
			int32_t part = in % (cell * 6) / cell;
			if (in < 0 || part > 4 || k >= many || chance(which + k, frame / 40) % 23 == 0) {
				return;
			}
			uint32_t s = chance(which, k * 7 + 3);
			for (int32_t i = 0; i < 5; i++) {
				if ((part == (int32_t)(s & 3) || i == (int32_t)(s >> 2 & 3) + 1 || (s >> (5 + part * 5 + i) & 1 && (part + i) & 1))) {
					c.span((x + i * cell) * 8, (x + i * cell + cell) * 8, color);
				}
			}
		};
		for (uint8_t i = 0; i < mids; i++) {
			const CityTower &b = r.mid[i];
			if (b.which % 3 != 1 && place != 4 && !(place == 2 && b.x > 0 && b.x < 100) && (b.x + 5 < hideFrom || b.x + 18 > hideTo)) {
				static const uint8_t hues[4] = { CITY_PINK + 18, CITY_CYAN + 20, CITY_LAMP + 12, CITY_PINK + 14 };
				sign(b.x + 6, b.top + 9, 3 + (b.which >> 2) % 3, 2, hues[b.which >> 4 & 3], b.which);
			}
		}
		if (STACK > 0) {
			if (flame > 0 && y > CHIMNEY - 54 && y < CHIMNEY) {
				int32_t up = CHIMNEY - y, tall = flame * 9 / 10, w = up < tall ? 20 + wave((uint8_t)(up * 128 / most(tall, 1))) * flame / 340 + (int32_t)(chance(y / 2, frame) & 15) : 0, lean = wave((uint8_t)(up * 5 - frame * 20)) / 40 * up / 16;
				if (w > 0) {
					c.oval(STACK * 8 + lean, y * 8 + 4, w + 24, 20, y, brightOf(0, 1));
					c.oval(STACK * 8 + lean, y * 8 + 4, w, 20, y, brightOf(1, 2));
					c.oval(STACK * 8 + lean, y * 8 + 4, w / 2, 20, y, brightOf(2, 4));
				}
			}
			if (y >= CHIMNEY) {
				c.span(STACK * 8 - 26, STACK * 8 + 30, CITY_WALL + 3);
			}
		}

		auto floors = [&](int32_t from, int32_t to, int32_t top, uint32_t which) {		// A building, lit here and there
			if (y < top) {
				return;
			}
			c.span(from * 8, to * 8, CITY_WALL + 5 + most((y - 150) / 9, 0));
			c.span(from * 8, from * 8 + 9, CITY_WALL + 14);
			int32_t up = y - top - 5;
			for (int32_t x = from + 5; up >= 0 && up % 8 < 4 && x < to - 6; x += 8) {
				uint32_t q = chance(x + which, up / 8);
				c.span(x * 8, (x + 5) * 8, q % 3 == 0 ? (q >> 4) % 6 == 0 ? CITY_CYAN + 15 : CITY_WARM + 6 + (q >> 8) % 8 : CITY_WALL + 9);
			}
		};
		// Where the digit is
		if (place == 0 && y >= 34) {
			bool top = y < 42;
			c.span((top ? 38 : 17) * 8, (top ? 92 : 113) * 8, CITY_WALL + 6 + most((y - 150) / 12, 0));
			if (!top) {
				for (int32_t x = 17; x < 113; x += 12) {
					c.span(x * 8, x * 8 + 13, CITY_WALL + 11);
				}
				if (y % 40 == 30) {
					c.span(17 * 8, 113 * 8, CITY_WALL + 12);
				}
			}
			if (y > 186) {
				floors(17, 113, 186, 3);
			}
			sign(100, 48, 5, 2, CITY_CYAN + 20, 5);
			if (power > 0) {
				for (uint8_t k = 0; k < 3; k++) {
					c.cover.clear();
					r.pens[2 - k].row(y, c.cover);
					c.paint(k == 0 ? CITY_PINK + 7 : k == 1 ? CITY_PINK + 15 : CITY_PINK + 27, most((k == 0 ? 4 : k == 1 ? 6 : 8) * power >> 8, 1));
				}
			}
		} else if (place == 1) {
			// Two towers that leave some room
			if (y > 40) {
				c.span(0, 15 * 8, CITY_WALL + 2);
				c.span(15 * 8, 15 * 8 + 10, CITY_WALL + 10);
			}
			if (y > 26) {
				c.span(121 * 8, WIDTH * 8, CITY_WALL + 2);
				c.span(121 * 8 - 10, 121 * 8, CITY_WALL + 10);
				if (y % 8 < 3 && chance(y / 8, 71) % 3) {
					c.span(126 * 8, 130 * 8, CITY_WARM + 8);
				}
			}
			if (y > 212 && y < 220) {
				c.span(48 * 8, 87 * 8, CITY_CYAN + 18 - (y - 212));
			}
			if (power > 0) {
				if (y > 150 && y <= 212) {		// From a lamp in the street
					int32_t half = 14 * 8 + (212 - y) * 5;
					c.cover.clear();
					c.cover.run(67 * 8 - half, 67 * 8 + half);
					c.paint(CITY_CYAN + 16, 1 + (y > 186));
				}
				uint32_t s = chance(tick, y / 11);
				int32_t slip = s % 37 == 0 ? (int32_t)(s >> 8 & 127) - 64 : 0, dim = (y + tick) % 4 == 0 ? 3 : 0;
				if (moving) {
					slip += ((int32_t)(chance(y / 5, frame) & 255) - 128) * (256 - power) / 256;
				}
				c.cover.clear();
				wide.row(y, c.cover, slip - 26);
				c.paint(CITY_PINK + 12, most(3 * power >> 8, 1));
				c.cover.clear();
				glow.row(y, c.cover, slip);
				c.paint(CITY_CYAN + 26, most((7 - dim) * power >> 8, 1));
				c.cover.clear();
				core.row(y, c.cover, slip);
				c.paint(CITY_CYAN + 15, most((6 - dim) * power >> 8, 1));
			}
		} else if (place == 2) {
			const int32_t py = y * 8 + 4;
			for (uint8_t k = 0; k < DRONES; k++) {			// Seen from the front: a body with four rotors, and a lamp under it
				const int32_t x0 = r.droneX[k], y0 = r.droneY[k], dy = py - y0 - 32, lean = r.droneLeans[k];
				if (size(py - y0) > 108) {
					continue;
				}
				for (int32_t x = most((x0 - 74) / 8, 0), end = least((x0 + 74) / 8 + 1, WIDTH); x < end; x++) {		// Its light
					const int32_t dx = x * 8 + 4 - x0, far = dx * dx + dy * dy;
					if (far < 74 * 74) {
						c.pixels[x] = blend(c.pixels[x], colors[CITY_LAMP + 11], 1 + (74 * 74 - far) / 1100);
					}
				}
				const bool spins = (frame + k) & 1;
				for (int32_t e = -1; e <= 1; e += 2) {
					const int32_t tip = y0 + lean * e * 6;
					c.oval(x0 + e * 44, tip - 38, spins ? 32 : 24, 6, y, CITY_SMOG + 9);			// Those at the back
					c.cover.clear();
					c.line(x0, y0 - 2, x0 + e * 78, tip - 15, 8, y);
					c.line(x0 + e * 78, tip - 15, x0 + e * 78, tip - 30, 6, y);
					c.paint(CITY_SMOG + 12);
					c.oval(x0 + e * 78, tip - 33, spins ? 50 : 38, 7, y, CITY_SMOG + 18);
					c.disc(x0 + e * 78, tip - 7, 8, y, (frame / 12 + k) % 4 == 0 ? brightOf(e < 0 ? 0 : 3, 4) : CITY_WALL + 8);
				}
				c.oval(x0, y0, 40, 23, y, CITY_SMOG + 14);
				c.oval(x0, y0 + 6, 38, 16, y, CITY_WALL + 10);
				c.disc(x0, y0 + 30, 26, y, CITY_LAMP + 14);
				c.disc(x0, y0 + 30, 19, y, CITY_LAMP + 19);
			}
		} else if (place == 3 && y >= 14) {
			int32_t in = y < 20 ? 46 : y < 27 ? 30 : 17;
			c.span(in * 8, (WIDTH - in) * 8, CITY_WALL + 5 + most((y - 150) / 12, 0));
			c.span(in * 8, in * 8 + 9, CITY_WALL + 14);
			int32_t row = (y - 32) / 7, part = (y - 32) % 7;		// 14 windows wide, and the digit has twelve of them
			if (y >= 32 && row < 26 && part < 5) {
				int32_t dots = row - 1, now = dots >= 0 && dots < 22 ? dotsOf(glyph, dots / 2) : 0, was = dots >= 0 && dots < 22 ? dotsOf(flipFrom[d], dots / 2) : 0;
				for (int32_t i = 0; i < 14; i++) {
					uint32_t s = chance(i + d * 40, row);
					int32_t place_ = i < 1 || i > 12 ? -1 : (i - 1) / 2, x = 19 + i * 7;
					bool on = place_ >= 0 && ((t > (int32_t)(s >> 4) % (quick ? 9 : 34) ? now : was) >> (5 - place_) & 1);
					c.span(x * 8, (x + 5) * 8, on ? CITY_WARM + 13 + (s >> 9) % 6 : s % 17 == 0 ? CITY_WARM + 3 : CITY_WALL + 9);
					if (on && (s >> 14) % 8 == 0 && part > 1) {		// Somebody works late
						c.span((x + 1) * 8 + 4, (x + 3) * 8 + (part > 3 ? 6 : 0), CITY_WALL + 6);
					}
				}
			}
		} else if (place == 4 && y > 196) {
			c.span(6 * 8, 44 * 8, CITY_WALL + 3);			// The roof it stands on
			if (y > 206) {
				c.span(0, 60 * 8, CITY_WALL + 2);
			}
			if (y < 206) {
				c.oval(22 * 8, 200 * 8, 60, 44, y, CITY_WALL + 14);
				c.oval(23 * 8, 198 * 8, 34, 22, y, power > 0 ? CITY_SMOG + 23 : CITY_WALL + 5);
			}
		} else if (place == 5 && y >= 26) {
			floors(6, 129, 190, 21);
			if (y < 190) {
				c.span(12 * 8, 123 * 8, CITY_WALL + 11);
			}
			if (y >= 30 && y < 186) {
				int32_t line = (y + tick) % 60, band = line < 9 ? 3 : 0;		// What it shows rolls a little
				c.span(16 * 8, 119 * 8, CITY_CYAN + 3 + band);
				if (any || (old && pointsOf(flipFrom[d]) != nullptr)) {
					if (y % 6 < 5) {
						bool now = t > (y - 30) / (quick ? 24 : 7);
						c.cover.clear();
						(now ? core : wide).row(y, c.cover);
						c.paint(CITY_CYAN + 21 + band * 2 - (y % 6 == 0 ? 6 : 0));
					}
				} else {
					int32_t py = y * 8 + 4, mid = 114 * 8, open = 270 * (256 - lid) / 256;
					if (size(py - mid) < open) {
						int32_t half = 372 * rootOf(open * open - (py - mid) * (py - mid)) / most(open, 1), from = 67 * 8 - half, to = 67 * 8 + half;
						c.span(from, to, CITY_CYAN + 25);
						for (uint8_t k = 0; k < 4; k++) {		// Iris, pupil and what's mirrored in it. Never past the lids.
							static const int16_t rings[4] = { 196, 178, 86, 29 };
							int32_t ex = 67 * 8 + lookX - (k == 3 ? 76 : 0), ey = mid + lookY - (k == 3 ? 80 : 0), dy = py - ey, rr = rings[k];
							if (size(dy) < rr) {
								int32_t w = rootOf(rr * rr - dy * dy);
								c.span(most(ex - w, from), least(ex + w, to), k == 0 ? CITY_CYAN + 6 : k == 1 ? CITY_PINK + 13 : k == 2 ? CITY_WALL : CITY_CYAN + 29);
								if (k == 1) {			// The grain of an iris
									for (int32_t g = 0; g < 9; g++) {
										int32_t gx = ex + (g - 4) * w / 5;
										if (gx > from + 8 && gx < to - 8) {
											c.span(gx, gx + 7, CITY_PINK + 20);
										}
									}
								}
							}
						}
					}
					for (uint8_t k = 0; k < 9 && y < 74; k++) {		// Lashes
						int32_t lx = (33 + k * 8) * 8 + 24;
						c.cover.clear();
						c.line(lx, 97 * 8 - (16 - (k - 4) * (k - 4)) * 13, lx + (k - 4) * 20, 66 * 8 - (16 - (k - 4) * (k - 4)) * 9, 9, y);
						c.paint(CITY_CYAN + 18);
					}
				}
				if (y % 3 == 0) {
					c.cover.clear();
					c.cover.run(16 * 8, 119 * 8);
					c.paint(CITY_WALL, 2);
				}
			}
		}
		if (place == 3 && y < 14 && y > 1) {			// An aerial, with a lamp
			c.span(67 * 8, 68 * 8 + 2, CITY_WALL + 12);
			if (beacon) {
				c.disc(67 * 8 + 5, 4 * 8, 17, y, brightOf(0, 3));
			}
		}

		if (fish && size(y - fishY) < 31) {			// Its light goes through everything
			auto spine = [&](int32_t k) { return fishY * 8 + wave((uint8_t)(k * 13 - swim * 5)) * k / 40; };
			c.cover.clear();
			for (int32_t e = -1; e <= 1; e += 2) {		// Its tail, and the fins behind its head: veils
				int32_t flaps = wave((uint8_t)(swim * 4)) / 9;
				for (int32_t k = 0; k < 7; k++) {
					c.line((fishX - 72) * 8, spine(12), (fishX - 98 + size(k - 3) * 2) * 8, spine(14) + e * k * 24, 13, y);
					c.line((fishX - 20 - k) * 8, fishY * 8 + e * 90, (fishX - 32 - k * 3) * 8, fishY * 8 + e * (196 - k * 16) + flaps, 13, y);
				}
			}
			c.paint(CITY_PINK + 20, 3);
			for (uint8_t pass = 0; pass < 3; pass++) {
				c.cover.clear();
				for (int32_t k = 0; k < 13; k++) {		// From its nose back
					if (pass == 2 && (k % 4 == 3 || k == 0)) {		// The red on its back comes in patches
						continue;
					}
					int32_t rr = (k < 3 ? 74 + k * 22 : 140 - (k - 2) * 11) - (pass == 1 ? 14 : pass == 2 ? 58 : 0), dy = y * 8 + 4 - spine(k);
					if (rr > 0 && size(dy) < rr) {
						int32_t half = rootOf(rr * rr - dy * dy), bx = (fishX - k * 6) * 8;
						c.cover.run(bx - half, bx + half);
					}
				}
				c.paint(pass == 0 ? CITY_PINK + 26 : pass == 1 ? CITY_PINK + 28 : brightOf(0, 1), pass == 0 ? 3 : 6);
			}
			for (int32_t e = -1; e <= 1; e += 2) {
				c.disc((fishX + 1) * 8, fishY * 8 + e * 44, 14, y, CITY_WALL);
			}
			if (y % 3 == 0) {
				c.cover.clear();
				c.cover.run((fishX - 100) * 8, (fishX + 12) * 8);
				c.paint(CITY_CYAN + 4, 1);
			}
		}

		if (y >= STREET) {			// Wet, and it mirrors whatever hangs over it
			static const uint8_t mirrors[DISPLAYS] = { CITY_PINK + 14, CITY_CYAN + 18, CITY_LAMP + 12, CITY_WARM + 12, CITY_SMOG + 14, CITY_CYAN + 14 };
			c.fill(CITY_WALL + 2);
			// Two patterns that slide over each other, and nearer to us they're larger
			const int32_t deep = y - STREET, slide = wave((uint8_t)(deep * 22 - frame * 5)) / 40;
			c.clouds(y * 7 + frame / 2, 3, 91, LEFT + slide + 300);
			for (int32_t x = 0; x < WIDTH; x++) {
				int32_t v = c.noise[x] + wave((uint8_t)(x * 3 + deep * 40 - frame * 7)) / 7 - 96 - size(x - 67) / 2 - deep * 2;
				if (v > 0) {
					c.dot(x, mirrors[place], least(1 + v / 18, 7));
				}
			}
			if (y == STREET) {
				c.fill(CITY_WALL + 14);
			}
		}
		for (uint8_t i = 0; i < cars; i++) {
			const Car &m = r.cars[i];
			int32_t x = m.x * 8, cy = m.y * 8 + 4;
			if (size(y - m.y) > 6) {
				continue;
			}
			c.oval(x - m.way * 8, cy - 14, 40, 22, y, CITY_WALL + 17);		// The cabin, and the body before it
			c.oval(x, cy, 78, 22, y, CITY_WALL + 2);
			c.span(x - 60, y == m.y - 1 ? x + 60 : x - 60, CITY_WALL + 15);
			c.disc(x + m.way * 70, cy + 3, 16, y, CITY_CYAN + 29);
			c.disc(x - m.way * 74, cy + 3, 13, y, brightOf(0, 4));
			if (m.kind % 5 == 0 && (frame / 3 & 1)) {		// Police
				c.disc(x, cy - 38, 13, y, frame / 6 & 1 ? brightOf(5, 5) : brightOf(0, 4));
			}
			if (y == m.y) {			// Its light on the rain
				c.cover.clear();
				c.cover.run(m.way > 0 ? x + 84 : x - 200, m.way > 0 ? x + 200 : x - 84);
				c.paint(CITY_CYAN + 27, 3);
			}
		}
		for (uint8_t k = 0; damp && k < DROPS; k++) {
			if (y >= r.dropY[k] && y < r.dropY[k] + 9) {
				c.dot(r.dropX[k], CITY_SMOG + 14, 2 + (k & 1));
			}
		}
		c.put(y);
	}
}
