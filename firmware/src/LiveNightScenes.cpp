#include "LiveCanvas.h"

/*
 * Thirteen more small scenes, see LiveScenes.cpp. All of them are light in the dark.
 *
 * Most work out how light every pixel of a row is, from 0 to 199, and look that up in colours from black to
 * white hot. How far a pixel is from the digit comes from the nixie's map, wireOf(), in 1/4 pixel.
 */

static const uint8_t HOT = 199;

void LiveClock::setNightColors() {
	if (style > STARS) {
		setTimeColors();
		return;
	}
	switch (style) {
		case SPARKS:
		case FILAMENT: {	// From black through embers to white
			static const Tone tones[] = { { 0, 2, 2, 5 }, { 24, 44, 10, 2 }, { 80, 200, 74, 6 }, { 140, 255, 176, 48 }, { 199, 255, 250, 220 } };
			mixTones(colors, tones);
			break;
		}
		case PLASMA: {
			static const Tone tones[] = { { 0, 3, 1, 9 }, { 40, 34, 8, 88 }, { 100, 130, 40, 236 }, { 150, 196, 140, 255 }, { 199, 255, 246, 255 } };
			mixTones(colors, tones);
			break;
		}
		case ECLIPSE: {
			static const Tone tones[] = { { 0, 1, 1, 4 }, { 30, 40, 9, 4 }, { 80, 178, 60, 10 }, { 140, 255, 170, 70 }, { 199, 255, 252, 236 } };
			mixTones(colors, tones);
			break;
		}
		case RIPPLES: {
			static const Tone tones[] = { { 0, 1, 3, 10 }, { 50, 8, 28, 92 }, { 110, 24, 120, 230 }, { 160, 100, 226, 255 }, { 199, 238, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case SCOPE: {
			static const Tone tones[] = { { 0, 1, 9, 5 }, { 40, 4, 50, 24 }, { 110, 30, 190, 80 }, { 160, 130, 255, 160 }, { 199, 236, 255, 236 } };
			mixTones(colors, tones);
			break;
		}
		case FAIRYLIGHTS: {	// The night, and fir from 60
			static const Tone tones[] = { { 0, 2, 4, 12 }, { 59, 16, 24, 48 }, { 60, 4, 22, 12 }, { 99, 40, 98, 48 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case LANTERNS: {	// Night, paper lit from inside from 60, gold from 160
			static const Tone tones[] = { { 0, 3, 4, 14 }, { 59, 22, 26, 62 }, { 60, 120, 8, 6 }, { 110, 236, 70, 20 }, { 159, 255, 214, 110 }, { 160, 150, 92, 22 }, { 199, 255, 226, 140 } };
			mixTones(colors, tones);
			break;
		}
		case HAUNT: {	// The sky from the horizon up, red enough for what's black before it, the moon from 100
			static const Tone tones[] = { { 0, 255, 158, 76 }, { 40, 236, 104, 88 }, { 99, 160, 84, 146 }, { 100, 120, 10, 18 }, { 140, 186, 22, 22 }, { 170, 220, 48, 32 }, { 199, 255, 130, 84 } };
			mixTones(colors, tones);
			break;
		}
		case RIDGES: {	// Lines from the top down, and the same but dim from 100
			static const Tone tones[] = { { 0, 40, 200, 255 }, { 35, 130, 110, 255 }, { 65, 255, 70, 170 }, { 99, 255, 180, 60 }, { 100, 8, 34, 48 }, { 135, 22, 18, 52 }, { 165, 48, 12, 34 }, { 199, 50, 34, 12 } };
			mixTones(colors, tones);
			break;
		}
		case STARS: {	// Blue-white ones, and warm ones from 100
			static const Tone tones[] = { { 0, 0, 0, 0 }, { 14, 4, 7, 26 }, { 45, 40, 70, 170 }, { 75, 150, 186, 255 }, { 99, 250, 252, 255 }, { 100, 0, 0, 0 }, { 114, 20, 8, 8 }, { 145, 170, 84, 40 }, { 175, 255, 204, 130 }, { 199, 255, 252, 240 } };
			mixTones(colors, tones);
			break;
		}
		case NEONRAIN: {	// One tube, and the other from 100
			static const Tone tones[] = { { 0, 3, 3, 9 }, { 40, 120, 6, 70 }, { 80, 255, 70, 170 }, { 99, 255, 236, 250 }, { 100, 3, 3, 9 }, { 140, 4, 70, 120 }, { 180, 50, 210, 255 }, { 199, 230, 252, 255 } };
			mixTones(colors, tones);
			break;
		}
		default: {	// SNOWGLOBE: the room, the air in the globe from 60, wood from 100, snow from 140
			static const Tone tones[] = { { 0, 4, 6, 18 }, { 59, 20, 26, 56 }, { 60, 16, 36, 78 }, { 99, 90, 130, 180 }, { 100, 46, 22, 10 }, { 139, 168, 100, 52 }, { 140, 146, 172, 214 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
		}
	}
}

// How light each pixel of a row is
struct Light {
	uint8_t at[LiveClock::WIDTH];

	void clear(uint8_t v = 0) {
		for (uint8_t &a : at) {
			a = v;
		}
	}
	void add(int32_t x, int32_t v) {
		if (x >= 0 && x < WIDE && v > 0) {
			at[x] = least(at[x] + v, HOT);
		}
	}
	void add(const Cover &cover, int32_t much) {
		for (int16_t x = cover.low; x < cover.high; x++) {
			if (cover.at[x]) {
				at[x] = least(at[x] + (cover.at[x] * much >> 8), HOT);
			}
		}
	}
};

// ---- Someone writes in the dark with burning steel wool ----

struct Spark {
	int16_t x, y, dx, dy;
	uint8_t v, wide;
};

static const uint8_t MOST_SPARKS = 130;

void LiveClock::drawSparks(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t OUT = 5, WRITTEN = 18, SPARKS_ = 54 + more(MOST_SPARKS - 54), LIVES = 20;
	const int16_t SHORE = 212;
	bool old = t < OUT;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &core = pens[0], &glow = pens[1], &wide = pens[2];
	core.trace(old ? flipFrom[d] : shapes[d], 67, 106, 262, 236);
	uint8_t done = core.n == 0 ? 0 : old ? POINTS : doneOf(t, OUT, WRITTEN);
	glow = wide = core;
	core.thick(15 + more(30));
	glow.thick(36 + more(44));
	wide.thick(74 + more(54));
	int32_t burn = old ? 256 - t * 50 : 226 + wave((uint8_t)(frame * 11 + d * 60)) / 18 / 6 * 6;
	Spark *sparks = (Spark *)(pens + 3);
	for (uint8_t k = 0; k < SPARKS_; k++) {
		uint16_t clock = frame + k * 7;
		uint32_t s = chance(k + d * 64, clock / LIVES);
		int32_t age = clock % LIVES;
		bool writing = !old && done > 0 && done < POINTS;
		Spark &q = sparks[k];
		q.v = 0;
		if (done == 0 || (!writing && k >= SPARKS_ / 3 + more(SPARKS_ / 3))) {		// Less of them once it's there
			continue;
		}
		uint8_t from = writing ? done - 1 : s % done;
		int32_t vx = (int32_t)(s >> 8 & 63) - 32, vy = (int32_t)(s >> 14 & 63) - 40;
		q.x = core.x[from] / 8 + vx * age / 14;
		q.y = core.y[from] / 8 + vy * age / 14 + age * age / 9;
		q.wide = 1 + more(3) * (s >> 20 & 3) / 3;
		q.dx = vx / 9;
		q.dy = vy / 9 + age / 4;
		q.v = most(190 - age * 9, 0);
	}
	Light light;
	auto paint = [&](int16_t y) {
		light.clear();
		if (done > 0) {
			for (uint8_t k = 0; k < 3; k++) {
				c.cover.clear();
				pens[2 - k].row(y, c.cover, 0, 0, 0, done);
				light.add(c.cover, (k == 0 ? 16 : k == 1 ? 44 : 150) * burn >> 8);
			}
		}
		for (uint8_t k = 0; k < SPARKS_; k++) {
			const Spark &q = sparks[k];
			int32_t up = y - q.y, high = size(q.dy) + 1;
			if (q.v && (q.dy < 0 ? up <= 0 && -up <= high : up >= 0 && up <= high)) {
				int32_t x = q.x + q.dx * size(up) / high;
				for (uint8_t i = 0; i < q.wide; i++) {
					light.add(x + i, q.v);
				}
				light.add(x + q.wide, q.v / 3);
			}
		}
	};
	uint8_t busy[HEIGHT / 8 + 1] = {};		// The rows with sparks in them
	for (uint8_t k = 0; k < SPARKS_; k++) {
		const Spark &q = sparks[k];
		int32_t high = size(q.dy) + 1;
		for (int32_t y = q.dy < 0 ? q.y - high : q.y; q.v && y <= (q.dy < 0 ? q.y : q.y + high); y++) {
			if (y >= 0 && y < HEIGHT) {
				busy[y >> 3] |= 1 << (y & 7);
			}
		}
	}
	uint8_t look = c.look(core.n ? done << 24 | burn << 8 | (old ? flipFrom[d] : shapes[d]) : 0);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, y >= SHORE || (busy[y >> 3] >> (y & 7) & 1) ? 0 : look)) {
			continue;
		}
		if (y < SHORE) {
			paint(y);
			for (int16_t x = 0; x < WIDTH; x++) {
				c.pixels[x] = colors[light.at[x]];
			}
		} else {		// The harbour, as flat as it gets
			paint(SHORE - (y - SHORE) * 5);
			int32_t shift = wave((uint8_t)(y * 37 + frame * 6)) / 70;
			for (int16_t x = 0; x < WIDTH; x++) {
				int32_t from = x + shift;
				c.pixels[x] = colors[(from >= 0 && from < WIDTH ? light.at[from] : 0) * 2 / 5 + (y == SHORE ? 10 : 3)];
			}
		}
		c.put(y);
	}
}

// ---- Lightning that feels its way out of the digit ----

void LiveClock::drawPlasma(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t BURST = 6, ARCS = 18, STEPS = 14;
	char glyph = t < BURST ? flipFrom[d] : shapes[d];
	if (flipDrawn[d] != glyph || !masked[d]) {
		flipDrawn[d] = glyph;
		bendWire(d, glyph);
	}
	Pen &pen = *(Pen *)c.scratch();		// Not on the stack: it's small
	pen.trace(glyph, 67, 120, 262, 256);
	int16_t *path = (int16_t *)(&pen + 1);
	uint8_t arcs = pen.n == 0 ? 0 : (t < 12 ? 10 : 6) + more(8);
	for (uint8_t k = 0; k < arcs; k++) {		// Each lasts a few frames, then there's another
		uint32_t s = chance(k + d * 20, (frame + k * 3 + d) / 5);
		uint8_t i = s % POINTS;
		int32_t x = pen.x[i], y = pen.y[i];
		uint8_t way = s >> 8;
		for (uint8_t j = 0; j < STEPS; j++) {
			path[(k * STEPS + j) * 2] = x;
			path[(k * STEPS + j) * 2 + 1] = y;
			uint32_t q = chance(s, j * 5 + (frame + d) / 3);
			uint8_t a = way + (q & 127) - 64;
			x += wave(a) * 44 / 256;
			y += wave((uint8_t)(a + 64)) * 44 / 256;
		}
	}
	int32_t flash = t >= BURST && t < 14 ? (14 - t) * 14 : 0, hum = wave((uint8_t)((frame + d) / 6 * 45 + d * 40)) / 22;
	const uint8_t *wire = wireOf(d);
	Light light;
	uint8_t *glows = (uint8_t *)(path + ARCS * STEPS * 2), *away = glows + 256;		// The light at each distance from the digit
	for (int32_t i = 0; i < 256; i++) {
		glows[i] = pen.n == 0 ? 2 : i < 40 ? 26 + most(i - 16, 0) * 2 + flash / 2		// Dark metal, with a glow along its edge
			: i < 48 ? within(166 + hum + flash - size(i - 43) * 12, 0, HOT) : i < 100 ? 2 + (100 - i) * (100 - i) * (70 + flash) / 2704 : 2;
	}
	int16_t reach[ARCS][2];
	for (uint8_t k = 0; k < arcs; k++) {
		reach[k][0] = 32767;
		reach[k][1] = -32768;
		for (uint8_t j = 0; j < STEPS; j++) {
			int16_t y = path[(k * STEPS + j) * 2 + 1];
			reach[k][0] = least(reach[k][0], y - 5);
			reach[k][1] = most(reach[k][1], y + 5);
		}
	}
	uint8_t look = c.look((uint8_t)glyph | (hum & 255) << 8 | flash << 16);
	for (int16_t y = 0; y < HEIGHT; y++) {
		bool busy = false;
		for (uint8_t k = 0; k < arcs; k++) {
			busy |= y * 8 + 4 >= reach[k][0] && y * 8 + 4 <= reach[k][1];
		}
		if (c.same(y, busy ? 0 : look)) {
			continue;
		}
		awayRow(wire, y, away);
		if (!busy) {
			for (int16_t x = 0; x < WIDTH; x++) {
				c.pixels[x] = colors[glows[away[x]]];
			}
			c.put(y);
			continue;
		}
		for (int16_t x = 0; x < WIDTH; x++) {
			light.at[x] = glows[away[x]];
		}
		int32_t at = y * 8 + 4;
		for (uint8_t k = 0; k < arcs; k++) {
			if (at < reach[k][0] || at > reach[k][1]) {
				continue;
			}
			const int16_t *p = path + k * STEPS * 2;
			for (uint8_t j = 0; j + 1 < STEPS; j++, p += 2) {
				int32_t y0 = p[1], y1 = p[3];
				if ((at < y0) == (at < y1) && size(at - y0) > 4) {
					continue;
				}
				int32_t x = (y1 == y0 ? p[0] : p[0] + (p[2] - p[0]) * (at - y0) / (y1 - y0)) / 8, v = 170 - j * 8, slant = y1 == y0 ? 4 : least(size(p[2] - p[0]) * 4 / most(size(y1 - y0), 1), 5);
				for (int32_t i = -slant / 2; i <= slant / 2; i++) {
					light.add(x + i, v);
				}
				for (int32_t i = 1; i < 5; i++) {
					light.add(x - slant / 2 - i, v / (3 + i * 2));
					light.add(x + slant / 2 + i, v / (3 + i * 2));
				}
			}
		}
		for (int16_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[light.at[x]];
		}
		c.put(y);
	}
}

// ---- The digit stands before the sun ----

HOT_ONE void LiveClock::drawEclipse(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t PASSED = 7;
	char glyph = t < PASSED ? flipFrom[d] : shapes[d];
	if (flipDrawn[d] != glyph || !masked[d]) {
		flipDrawn[d] = glyph;
		bendWire(d, glyph);
	}
	bool any = pointsOf(glyph) != nullptr;
	const uint8_t *wire = wireOf(d);
	int32_t shine = t < PASSED ? 256 - t * 34 : least((t - PASSED + 1) * 26, 256);
	// Every so often a bit of sun gets past the edge, of whichever digit: up at once, and slowly gone
	uint16_t every = 130 - more(95), clock = frame % every;
	uint32_t luck = chance(frame / every, 17);
	int32_t late = clock - (int32_t)(luck >> 8) % (every - 16);
	bool mine = luck % DISPLAYS == d && t > PASSED + 6 && late >= 0 && late < 14;
	int32_t gem = mine ? (late < 3 ? 4 + late * 3 : 14 - late) : 0;
	uint8_t gemAt = (luck >> 16) % POINTS;
	const uint8_t (*points)[2] = pointsOf(shapes[d]);
	int32_t gemX = points == nullptr ? 0 : (67 + (points[gemAt][0] - 67) * 5 / 4) * 8, gemY = points == nullptr ? 0 : points[gemAt][1] * 8;
	uint8_t *corona = (uint8_t *)c.scratch(), *away = corona + 40 * 58;		// By how long it is there, and how far it is
	for (int32_t reach = 24, i = 0; reach < 64; reach++) {
		for (int32_t far = 0; far < 58; far++, i++) {
			int32_t k = most(reach - far, 0) * 256 / reach;
			corona[i] = least((((k * k >> 8) * 150 >> 8) * shine >> 8) + (far < 8 ? (8 - far) * 14 * shine >> 8 : 0), HOT);
		}
	}
	uint8_t twinkle = frame / 9;
	bool twinkles = things[d][0] != twinkle;
	things[d][0] = twinkle;
	uint8_t look = c.look(any ? (uint8_t)glyph | (uint32_t)(frame / 3 % 160 + 160 * (frame / 5 % 96)) << 8 | (uint32_t)(least(shine, 255) / 6) << 24 | (gem != 0) << 31 : 0);
	for (int16_t y = 0; y < HEIGHT; y++) {
		uint32_t star = chance(y, d + 40);
		if (c.same(y, gem ? 0 : look, twinkles && star % 5 == 0)) {
			continue;
		}
		c.fill(0);
		if (star % 5 == 0) {
			c.dot((star >> 8) % WIDTH, 60 + chance(star, frame / 9) % 40);
		}
		if (any) {
			awayRow(wire, y, away);
			c.clouds(y * 2 + frame / 3, 4, d + 3, frame / 5);
			for (int16_t x = 0; x < WIDTH; x++) {
				int32_t i = away[x];
				if (i < 46) {
					c.pixels[x] = colors[i > 42 ? (i - 42) * 30 * shine >> 8 : 0];
				} else if (i < 104) {		// The corona, longer here than there
					uint8_t v = corona[(c.noise[x] * 40 >> 8) * 58 + i - 46];
					if (v) {
						c.pixels[x] = colors[v];
					}
				}
			}
		}
		if (gem && any) {
			c.disc(gemX, gemY, gem * 9, y, 150);
			c.disc(gemX, gemY, gem * 6, y, HOT);
			c.oval(gemX, gemY, gem * 46, 10, y, HOT);
			c.oval(gemX, gemY, 9, gem * 30, y, HOT);
		}
		c.put(y);
	}
}

// ---- A string of coloured lamps ----

void LiveClock::drawFairylights(Canvas &c) {
	static const uint8_t lamps[] = { 0, 1, 3, 4, 7 };
	uint8_t d = c.display, t = ages[d];
	const uint8_t DARK = 4, HUNG = 12, EACH = 5;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 120, 272, 264);
	from.trace(flipFrom[d], 67, 120, 272, 264);
	if (t < HUNG && from.n && pen.n) {
		int32_t k = t < DARK ? 0 : gently(t - DARK + 1, HUNG - DARK);
		for (uint8_t i = 0; i < pen.n; i++) {
			pen.x[i] = from.x[i] + (pen.x[i] - from.x[i]) * k / 256;
			pen.y[i] = from.y[i] + (pen.y[i] - from.y[i]) * k / 256;
		}
	}
	Pen &fir = pens[2] = pen;
	pen.thick(7);
	fir.thick(74);
	uint8_t show = (frame / 180 + d) % 3;
	uint16_t pace = frame + (frame * clarity >> 5);		// They have three programmes, of course
	struct Lamp { int16_t x, at; uint8_t hue, bright, on; } *strung = (Lamp *)(pens + 3);
	for (uint8_t i = 0; i < pen.n; i += EACH) {
		uint8_t n = i / EACH;
		int32_t on = show == 0 ? 180 + wave((uint8_t)(pace * 2 + n * 51)) / 4 : show == 1 ? ((n + pace / 9) % 3 == 0 ? 60 : 250) : chance(n, pace / 14) % 5 == 0 ? 70 : 240;
		on = t < DARK ? on * (DARK - t) / DARK : t < HUNG + n / 2 ? 0 : on;
		strung[n] = { (int16_t)(pen.x[i] + wave((uint8_t)(n * 77)) / 9), (int16_t)(pen.y[i] + wave((uint8_t)(n * 113)) / 9), lamps[(n + d) % 5], (uint8_t)within(on / 50, 0, 5), (uint8_t)(on >= 200 ? 2 : on > 100 ? 1 : 0) };
	}
	uint8_t lampsHung = (pen.n + EACH - 1) / EACH, look = c.look(pen.n ? shapes[d] : 0);
	static_assert(POINTS / EACH < THINGS, "Remember them all");
	uint32_t switched = 0;		// The lamps that aren't as they were
	for (uint8_t n = 0; n < lampsHung; n++) {
		uint8_t state = 128 | strung[n].bright << 2 | strung[n].on;
		switched |= (uint32_t)(things[d][n] != state) << n;
		things[d][n] = state;
	}
	for (int16_t y = 0; y < HEIGHT; y++) {
		bool changed = false;
		for (uint8_t n = 0; switched && n < lampsHung; n++) {
			changed |= (switched >> n & 1) && size(strung[n].at - y * 8) <= 120;
		}
		if (c.same(y, t < HUNG ? 0 : look, changed)) {
			continue;
		}
		c.fill(6 + y / 24);
		if (pen.n) {
			c.cover.clear();
			fir.row(y, c.cover);
			for (int16_t x = c.cover.low; x < c.cover.high; x++) {		// Needles
				if (c.cover.at[x] > (chance((x * 2 + y) / 3, (y - x) / 5) & 255)) {
					c.pixels[x] = colors[62 + chance(x / 2, y / 3) % 30];
				}
			}
			c.cover.clear();
			pen.row(y, c.cover);
			c.paint(61);
		}
		for (uint8_t n = 0; n < lampsHung; n++) {
			int32_t x = strung[n].x, at = strung[n].at;
			uint8_t hue = strung[n].hue, bright = strung[n].bright, on = strung[n].on;
			if (size(at - y * 8) > 120) {
				continue;
			}
			int32_t dy = y * 8 + 4 - at;
			for (uint8_t ring = 0; ring < 2 && on; ring++) {		// Their glow in the branches
				int32_t r = ring ? 62 : 112;
				if (size(dy) < r) {
					int32_t half = rootOf(r * r - dy * dy) / 8;
					for (int32_t k = x / 8 - half; k <= x / 8 + half; k++) {
						c.dot(k, brightOf(hue, 2), ring ? 3 : on);
					}
				}
			}
			c.oval(x, at, 25, 33, y, brightOf(hue, bright));
			if (on) {
				c.oval(x - 4, at - 7, 11, 14, y, HOT);
			}
		}
		c.put(y);
	}
}

// ---- A bulb of its own for every digit ----

void LiveClock::drawFilament(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t COLD = 8;
	bool old = t < COLD && pointsOf(flipFrom[d]) != nullptr;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &core = pens[0], &glow = pens[1], &wide = pens[2];
	core.trace(old ? flipFrom[d] : shapes[d], 67, 98, 204, 184);
	for (uint8_t i = 0; i < core.n; i++) {		// Wound, so it's a zigzag from here
		core.x[i] += i & 1 ? 9 : -9;
		core.y[i] += i & 1 ? -6 : 6;
	}
	glow = wide = core;
	core.thick(10);
	glow.thick(38);
	wide.thick(100);
	// It cools slowly, and heats with a little too much
	int32_t heat = old ? 256 - t * t * 4 : t < COLD + 9 ? (t - COLD + 1) * 34 : 256;
	heat = within(heat + wave((uint8_t)(frame * 7 + d * 90)) * (6 + more(26)) / 256 + (chance(d, frame / 3) % (23 - more(17)) == 0 ? -34 - more(110) : 0), 0, 296);
	heat = heat / 6 * 6;
	uint8_t look = c.look((old ? flipFrom[d] : shapes[d]) | heat << 8);
	Light light;
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, look)) {
			continue;
		}
		light.clear();
		// The glass: a ball, that narrows to its neck
		int32_t up = y - 92, r = y < 92 ? 64 : 64 - most(up - 14, 0) * most(up - 14, 0) / 142;
		int32_t half = y < 28 || y > 196 ? 0 : y < 92 ? rootOf(most(r * r - up * up, 0)) : r;
		bool neck = y > 196 && y < 232;
		if (half > 0) {
			for (int16_t x = 67 - half; x <= 67 + half; x++) {
				if (x >= 0 && x < WIDTH) {
					int32_t edge = half - size(x - 67);
					light.at[x] = (edge < 2 ? 34 : edge < 6 ? 14 : 5) + (heat * most(70 - size(y - 98) / 2 - size(x - 67) / 2, 0) >> 10) + (x < 67 && edge > 7 && edge < 11 && y > 50 && y < 100 ? 26 : 0);
				}
			}
			if (y > 158 && core.n) {		// What holds the wire
				light.add(67 - 16 + (y - 158) / 5, 26);
				light.add(67 + 16 - (y - 158) / 5, 26);
			}
		}
		for (uint8_t k = 0; k < 3 && core.n; k++) {
			c.cover.clear();
			pens[2 - k].row(y, c.cover);
			light.add(c.cover, (k == 0 ? 12 : k == 1 ? 40 : 170) * heat >> 8);
		}
		if (neck) {
			int16_t ring = (y - 196) % 7, wide_ = y > 224 ? 14 : 27;
			for (int16_t x = 67 - wide_; x <= 67 + wide_; x++) {
				light.at[x] = within(78 - size(x - 58) * 2 + (ring < 2 ? 26 : ring > 4 ? -20 : 0), 12, 150);
			}
		}
		for (int16_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[light.at[x]];
		}
		c.put(y);
	}
}

// ---- Rings that leave the digit ----

void LiveClock::drawRipples(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t SUNK = 6;
	char glyph = t < SUNK ? flipFrom[d] : shapes[d];
	if (flipDrawn[d] != glyph || !masked[d]) {
		flipDrawn[d] = glyph;
		bendWire(d, glyph);
	}
	bool any = pointsOf(glyph) != nullptr;
	const uint8_t *wire = wireOf(d);
	int32_t body = t < SUNK ? 42 - t * 7 : least((t - SUNK + 1) * 6, 42), splash = t >= SUNK && t < 22 ? (22 - t) * 4 : 0;
	uint8_t *light = (uint8_t *)c.scratch(), *away = light + 256;		// At each distance from the digit
	uint8_t flow = (uint8_t)((frame + d / 2) / 4 * (30 + more(24)));
	for (int32_t i = 0; i < 256; i++) {
		int32_t v = 0;
		if (i < body) {
			v = i > body - 7 ? HOT : 176 + i / 3;
		} else if (i < 104) {
			uint8_t ring = (uint8_t)((i - body) * 11 - flow);		// 23 of 1/4 pixel apart
			int32_t crest = ring < 128 ? wave(ring) : 0;
			v = (crest * crest >> 8) * (104 - i) * (120 + splash + more(220)) / (62 * 128);
		}
		light[i] = least(v, HOT);
	}
	uint8_t look = c.look((uint8_t)glyph | body << 8 | splash << 16 | (any ? flow : 0) << 24);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, look)) {
			continue;
		}
		int32_t deep = 3 + y / 60;
		if (!any) {
			c.fill(deep);
			c.put(y);
			continue;
		}
		awayRow(wire, y, away);
		for (int16_t x = 0; x < WIDTH; x++) {
			int32_t v = light[away[x]];
			c.pixels[x] = colors[away[x] < body ? v : least(v + deep, HOT)];
		}
		c.put(y);
	}
}

// ---- A dot that never rests, on a green screen ----

void LiveClock::drawScope(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t LOST = 5, FOUND = 10;
	Pen &pen = *(Pen *)c.scratch();		// Not on the stack: it's small
	pen.trace(t < LOST ? flipFrom[d] : shapes[d], 67, 116, 262, 240);
	int32_t high = t < LOST ? 256 - t * 56 : t < FOUND ? (t - LOST + 1) * 51 : 256;		// The signal drops to a line, and back
	for (uint8_t i = 0; i < pen.n; i++) {
		pen.y[i] = 116 * 8 + (pen.y[i] - 116 * 8) * high / 256;
		pen.x[i] += wave((uint8_t)(i * 23 + frame * 31)) * (high < 250 ? 13 : 2 + more(12)) / 256;
	}
	if (clarity > 0) {		// Another signal gets through: a ripple that goes down, and jolts
		int32_t jolt = chance(d, frame / 6) % 11 == 0 ? more(60) : 0;
		for (uint8_t i = 0; i < pen.n; i++) {
			pen.x[i] += wave((uint8_t)(pen.y[i] / 6 - frame * 8)) * more(26) / 256 + jolt;
		}
	}
	pen.thick(13);
	uint8_t beam = frame * 3 % POINTS;
	int32_t top = 9999, foot = -9999;
	for (uint8_t i = 0; i < pen.n; i++) {
		top = least(top, pen.y[i]);
		foot = most(foot, pen.y[i]);
	}
	Light light;
	for (int16_t y = 0; y < HEIGHT; y++) {
		int16_t down = size(y - 116);
		int32_t at = y * 8 + 4;
		if (c.same(y, pen.n && at > top - 60 && at < foot + 60 ? 0 : 255)) {
			continue;
		}
		light.clear(y < 6 || y > 233 ? 0 : 6);
		if (down % 23 == 0) {		// The grid, and its finer marks along the axes
			for (int16_t x = 3; x < WIDTH - 3; x++) {
				light.at[x] = down == 0 ? 34 : 20;
			}
		} else if (down < 3) {
			for (int16_t x = 7; x < WIDTH - 3; x += 5) {
				light.at[x] = 30;
			}
		}
		for (int16_t x = 21; x < WIDTH - 3; x += 23) {
			light.at[x] = down == 0 ? 34 : most(light.at[x], x == 67 ? 34 : 20);
		}
		for (int16_t x = 65; down % 5 == 0 && x < 70; x++) {
			light.at[x] = most(light.at[x], 30);
		}
		if (pen.n) {
			c.cover.clear();
			pen.row(y, c.cover);
			light.add(c.cover, 118);
		}
		for (uint8_t i = 0; i < pen.n; i++) {
			int32_t up = size(at - pen.y[i]);
			if (up > 52) {
				continue;
			}
			uint8_t age = (beam + POINTS - i) % POINTS;		// What the dot passed last is brightest
			int32_t v = 84 + most(48 - age, 0) * 5 / 2, x = pen.x[i] >> 3, glow = (52 - up) >> 3;
			if (up < 18) {
				for (int8_t k = -1; k < 2; k++) {
					if (x + k >= 0 && x + k < WIDTH) {
						light.at[x + k] = most(light.at[x + k], least(v + (age < 3 ? 60 : 0), HOT));
					}
				}
			}
			for (int8_t k = -glow; k <= glow; k++) {
				if (x + k >= 0 && x + k < WIDTH) {
					int32_t halo = 10 + (v * (glow - size(k)) >> 4);
					light.at[x + k] = most(light.at[x + k], least(halo, 110));
				}
			}
		}
		for (int16_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[light.at[x]];
		}
		c.put(y);
	}
}

// ---- Lanterns on a pond ----

HOT_ONE void LiveClock::drawLanterns(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t OFF = 9, IN = 16;
	const int16_t WATER = 196;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	int32_t bob = wave((uint8_t)(frame * 2 + d * 50)) * (14 + more(22)) / 256;
	pen.trace(shapes[d], 67, 104, 250, 214);
	from.trace(flipFrom[d], 67, 104, 250, 214);
	pen.thick(102);
	from.thick(102);
	Pen &paper = pens[2] = pen;
	paper.thick(84);
	int32_t rise = t < IN ? (IN - t) * (IN - t) * 10 : 0, away = t * t * 24;		// The old one goes up, like lanterns do
	int32_t flame = (6 + wave((uint8_t)(frame * 5 + d * 80)) / 40 + (int32_t)(chance(d, frame / 4) % 5)) / 3 * 3;
	auto lantern = [&](int16_t y, uint8_t part) {
		if (y < 0 || y >= WATER) {
			return;
		}
		if (from.n && t < OFF) {
			c.cover.clear();
			from.row(y, c.cover, 0, bob - away);
			c.paint(116, part);
		}
		if (pen.n) {
			c.cover.clear();
			pen.row(y, c.cover, 0, bob + rise);
			c.paint(184, part);
			c.cover.clear();
			paper.row(y, c.cover, 0, bob + rise);
			c.paint(within(92 + (y - 30) * 56 / 160 + flame, 62, 159), part);		// Brightest near the candle
		}
	};
	int16_t farX[3], farY[3];
	for (uint8_t i = 0; i < 3; i++) {		// More of them, far off
		farX[i] = (((int32_t)(chance(i, d) % 135) + frame / (14 + i * 5)) % 150 - 8) * 8;
		farY[i] = (24 + chance(i, d + 8) % 60) * 8 + bob / 2;
	}
	uint8_t look = c.look((uint8_t)shapes[d] | (bob & 255) << 8 | (flame & 63) << 16 | least(t, IN) << 22 | (farX[0] / 8 + farX[1] / 8 + farX[2] / 8 & 31) << 27);
	int32_t top = 32767, foot = 0;		// Rows with nothing but the night
	for (uint8_t i = 0; i < pen.n; i++) {
		top = least(top, pen.y[i] + bob + rise - pen.radius - 8);
		foot = most(foot, pen.y[i] + bob + rise + pen.radius + 8);
	}
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (y < WATER) {
			bool empty = !(from.n && t < OFF) && (y * 8 < top || y * 8 > foot);
			for (uint8_t i = 0; i < 3; i++) {
				empty = empty && size(farY[i] - y * 8) > 48;
			}
			if (c.same(y, empty ? 255 : look)) {
				continue;
			}
			c.fill(4 + y / 9);
			for (uint8_t i = 0; i < 3; i++) {
				c.oval(farX[i], farY[i], 34 - i * 6, 42 - i * 8, y, 112 + flame);
			}
			lantern(y, 8);
		} else {		// Everything again, upside down and broken by the waves
			int32_t deep = y - WATER, shift = (wave((uint8_t)(deep * 31 - frame * 9)) * 5 + wave((uint8_t)(deep * 13 + frame * 6 + d * 60)) * 3) * (deep + 12) * (10 + more(14)) / 131072;
			int32_t swell = wave((uint8_t)(deep * 22 - frame * 8 + d * 40));		// The crests throw back more light
			c.fill(6 + most(swell, 0) / 40);
			lantern(WATER - 2 - deep * 3 + swell * (deep + 8) / 1500, swell > 110 ? 6 : swell > -60 ? 4 : 2);
			if (shift) {
				uint16_t kept[WIDTH];
				for (int16_t x = 0; x < WIDTH; x++) {
					kept[x] = c.pixels[x];
				}
				for (int16_t x = 0; x < WIDTH; x++) {
					c.pixels[x] = kept[within(x + shift, 0, WIDTH - 1)];
				}
			}
			for (uint8_t i = 0; i < 5 + more(7); i++) {		// Glints that come and go
				uint32_t s = chance(i + y * 16, (frame + i * 3) / 7);
				if (s % 9 == 0 && swell > 0) {
					int32_t x = s >> 8 & 1023, half = 12 + (s >> 18 & 31);
					c.span(x - half, x + half, 148);
				}
			}
			for (uint8_t i = 0; i < 9; i++) {		// Lights on the water, past all displays
				int32_t h = WATER + 9 + (i * 13) % 30;
				if (y < h - 7 || y > h + 12) {
					continue;
				}
				int32_t x = ((int32_t)i * 97 + frame / 4 + wave((uint8_t)(i * 50 + frame / 2)) / 60) % (DISPLAYS * WIDTH + 20) - 10 - d * WIDTH;
				if (x > -9 && x < WIDTH + 9) {
					c.oval(x * 8, h * 8, 50, 14, y, 72);
					c.oval(x * 8, h * 8 - 18, 13 + (int32_t)(chance(i, frame / 3) & 3), 26, y, 158);
					if (y > h + 1 && y < h + 12 && (y + frame / 3) % 3) {
						c.span(x * 8 - 14, x * 8 + 14, 100);
					}
				}
			}
		}
		c.put(y);
	}
}

// ---- A hill, a moon, and things that fly ----

static void bat(LiveClock::Canvas &c, int32_t x, int32_t at, int32_t s, uint8_t flap, int16_t y);

void LiveClock::drawHaunt(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t FLOWN = 14, GROWN = 13, BATS = 14, STRAYS = 3 + more(9);
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 108, 244, 226);
	from.trace(flipFrom[d], 67, 108, 244, 226);
	int32_t fat = t < 5 ? 0 : t < GROWN ? (t - 4) * 11 : 96;
	for (uint8_t i = 0; i < pen.n; i++) {		// Its edge isn't quite straight
		pen.x[i] += wave((uint8_t)(i * 41)) / 26;
		pen.y[i] += wave((uint8_t)(i * 59)) / 26;
	}
	pen.thick(most(fat, 1));
	uint16_t dark = 0;
	uint8_t look = c.look((uint8_t)shapes[d] | fat << 8);
	// One blood moon, that takes three minutes to go past all displays
	const int32_t ROUND = 47, CROSSES = WORLD + 3 * ROUND, along = frame / 3 % CROSSES, moonX = along - ROUND - d * PITCH, moonY = 104 - wave((uint8_t)(along * 128 / CROSSES)) * 44 / 256;
	const bool risen = moonX > -2 * ROUND && moonX < WIDTH + 2 * ROUND, rolls = risen && things[d][0] != (uint8_t)along;
	things[d][0] = along;
	for (int16_t y = 0; y < HEIGHT; y++) {
		bool busy = t < FLOWN && from.n;
		for (uint8_t i = 0; i < STRAYS && !busy; i++) {
			int32_t way = (int32_t)(frame * (2 + i % 2) + i * 330) % (WORLD + 80) - 40 - d * PITCH;
			busy = way > -20 && way < WIDTH + 20 && size((30 + i * 18 % 130) * 8 + wave((uint8_t)(way * 3 + i * 70)) / 4 - y * 8 - 4) < 74;
		}
		if (c.same(y, busy ? 0 : y > 150 ? look * 2 + (frame / 2 & 1) : look * 2, rolls && size(y - moonY) < ROUND + 20)) {
			continue;
		}
		c.fill(least((HEIGHT - y) * 99 / 200, 99));
		if (risen && size(y - moonY) < ROUND + 18) {
			for (int32_t glow = 3; glow > 0; glow--) {
				int32_t rr = (ROUND + glow * 6) * 8, dy = y * 8 + 4 - moonY * 8;
				if (size(dy) < rr) {
					c.cover.clear();
					int32_t half = rootOf(rr * rr - dy * dy);
					c.cover.run(moonX * 8 - half, moonX * 8 + half);
					c.paint(196, 1);
				}
			}
			c.disc(moonX * 8, moonY * 8, ROUND * 8, y, 188);
			c.disc(moonX * 8 + 18, moonY * 8 + 14, ROUND * 8 - 22, y, 172);
			c.disc(moonX * 8 + 40, moonY * 8 + 34, ROUND * 8 - 66, y, 162);
			static const int8_t seas[7][4] = { { -20, -14, 13, 11 }, { -8, -24, 10, 8 }, { 10, -10, 9, 10 }, { 20, 8, 7, 9 }, { -14, 12, 8, 6 }, { 4, 22, 11, 7 }, { -28, 6, 5, 6 } };
			for (const int8_t (&sea)[4] : seas) {
				c.oval((moonX + sea[0]) * 8, (moonY + sea[1]) * 8, sea[2] * 8, sea[3] * 8, y, 140);
			}
		}
		if (y > 150) {		// Mist, that crawls past all displays
			c.clouds(y * 2, 5, 9, d * WIDTH + frame / 2);
			for (int16_t x = 0; x < WIDTH; x++) {
				int32_t thick = (c.noise[x] - 116) * (y - 150) / 60;
				if (thick > 12) {
					c.dot(x, 12, least(thick / 14, 5));
				}
			}
		}
		if (pen.n && fat > 0) {
			c.cover.clear();
			pen.row(y, c.cover);
			for (int16_t x = c.cover.low; x < c.cover.high; x++) {
				if (c.cover.at[x]) {
					c.pixels[x] = c.cover.at[x] == 255 ? dark : blend(c.pixels[x], dark, c.cover.at[x] >> 5);
				}
			}
		}
		if (from.n && t < FLOWN) {		// The old one was bats all along
			for (uint8_t i = 0; i < BATS; i++) {
				uint32_t s = chance(i, d + flipFrom[d]);
				uint8_t p = i * POINTS / BATS;
				int32_t k = most(t - (int32_t)(s & 3), 0);
				bat(c, from.x[p] + ((int32_t)(s >> 2 & 63) - 32) * k * 2, from.y[p] - k * k * 5 - k * (30 + (s >> 8 & 31)), 104 - k * 3, frame * 40 + i * 50, y);
			}
		}
		for (uint8_t i = 0; i < STRAYS; i++) {		// And there are always a few
			int32_t way = (int32_t)(frame * (2 + i % 2) + i * 330) % (WORLD + 80) - 40 - d * PITCH;
			if (way > -20 && way < WIDTH + 20) {
				bat(c, way * 8, (30 + i * 18 % 130) * 8 + wave((uint8_t)(way * 3 + i * 70)) / 4, 70, frame * 34 + i * 80, y);
			}
		}
		// The hill, with a fence
		for (int16_t x = 0; y > 190 && x < WIDTH; x++) {
			int32_t along = x + d * WIDTH, hill = 212 + wave((uint8_t)(along)) / 32 + wave((uint8_t)(along * 3 + 60)) / 90, post = along % 19;
			if (y > hill || (y > hill - 17 && post < 2) || (y > hill - 20 && y < hill - 16 && post == 0) || y == hill - 12 || y == hill - 5) {
				c.pixels[x] = dark;
			}
		}
		c.put(y);
	}
}

static void bat(LiveClock::Canvas &c, int32_t x, int32_t at, int32_t s, uint8_t flap, int16_t y) {
	int32_t dy = y * 8 + 4 - at, lift = LiveClock::wave(flap) / 5;
	if (size(dy) > s) {
		return;
	}
	c.cover.clear();
	if (size(dy) < s / 4) {
		c.cover.run(x - s / 7, x + s / 7);
	}
	for (int8_t side = -1; side < 2; side += 2) {		// Two points to each wing
		c.line(x, at, x + side * s / 2, at - lift - s / 8, s / 9, y);
		c.line(x + side * s / 2, at - lift - s / 8, x + side * s, at + lift / 2, s / 12, y);
		c.line(x + side * s / 5, at + s / 12, x + side * s / 2, at - lift / 2, s / 9, y);
	}
	for (int16_t k = most((x - s) / 8 - 1, 0); k <= least((x + s) / 8 + 1, WIDE - 1); k++) {
		if (c.cover.at[k] > 90) {
			c.pixels[k] = 0;
		}
	}
}

// ---- Lines that bend over a digit that isn't drawn ----

HOT_ONE void LiveClock::drawRidges(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t FLAT = 6, LINES = 44, GAP = 6;
	char glyph = t < FLAT ? flipFrom[d] : shapes[d];
	if (flipDrawn[d] != glyph || !masked[d]) {
		flipDrawn[d] = glyph;
		bendWire(d, glyph);
	}
	bool any = pointsOf(glyph) != nullptr;
	const uint8_t *wire = wireOf(d);
	int32_t high = t < FLAT ? 256 - (t + 1) * 42 : t < 13 ? gently(t - FLAT + 1, 8) : 256;
	uint8_t *top = (uint8_t *)c.scratch(), *lit = top + LINES * WIDTH / 2;		// For each line where it is, in 1/2 columns: 6 KB
	const int16_t HALF = WIDTH / 2;
	for (uint8_t i = 0; i < LINES; i++) {
		int16_t y = i * GAP + 3;
		const uint8_t *row = wire + least(y >> 1, WIRE_ROWS - 1) * WIRE_COLUMNS;
		for (int16_t x = 0; x < HALF; x++) {
			int32_t away = any ? row[x] : 255, k = away < 58 ? 256 - away * away * 256 / 3364 : 0;
			int32_t swell = wave((uint8_t)((x * 2 + d * WIDTH) * 2 + i * 13 + frame * 2)) + wave((uint8_t)((x * 2 + d * WIDTH) - i * 21 + frame));
			int32_t up = (k * high >> 8) * 15 / 256 + swell * (31 + more(25)) / (k ? 6510 : 5890);
			top[i * HALF + x] = within(y - up + 8, 0, 255);
			lit[i * HALF + x] = least((k * high >> 8), 255);
		}
	}
	int8_t line[WIDTH / 2];		// The front one at or above this row, for each column
	uint8_t next[WIDTH / 2];	// And the row where there'll be another: that of the first in front of it
	for (int16_t at = 0; at < HALF; at++) {
		line[at] = -1;
		next[at] = 0;
	}
	for (int16_t y = 0; y < HEIGHT; y++) {
		int16_t most_ = least((y + 26) / GAP, LINES - 1);
		__builtin_memset(c.pixels, 0, sizeof(c.pixels));
		for (int16_t at = 0; at < HALF; at++) {
			if (y + 8 >= next[at]) {
				int16_t i = most_, now = line[at];
				uint8_t later = 255;
				for (const uint8_t *up = top + i * HALF + at; i > now; i--, up -= HALF) {
					if (*up <= y + 8) {
						line[at] = i;
						break;
					}
					later = least(later, *up);
				}
				// Lines further on than these can't be any higher than this
				next[at] = least(later, most_ < LINES - 1 ? (most_ + 1) * GAP - 26 + 8 : 255);
			}
			int16_t i = line[at];
			if (i < 0 || i * GAP <= y - 14) {
				continue;
			}
			const uint8_t *up = top + i * HALF + at;
			int16_t under = y + 8 - *up;
			uint8_t light = lit[i * HALF + at];
			uint16_t pixel = 0;
			if (under <= 4 && under <= (at + 1 < HALF ? least(size(up[1] - *up) + 1, 4) : 1)) {
				uint8_t color = i * 99 / LINES;
				pixel = light > 24 ? colors[color] : colors[100 + color];
			} else if (light > 60) {
				pixel = colors[100 + i * 99 / LINES];
			}
			c.pixels[at * 2] = c.pixels[at * 2 + 1] = pixel;
		}
		c.pixels[WIDTH - 1] = c.pixels[WIDTH - 2];
		c.put(y);
	}
}

// ---- A sign in an alley, and it never stops raining ----

HOT_ONE void LiveClock::drawNeonrain(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t OFF = 5;
	const int16_t STREET = 210;
	bool old = t < OFF && pointsOf(flipFrom[d]) != nullptr;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &core = pens[0], &glow = pens[1], &wide = pens[2];
	core.trace(old ? flipFrom[d] : shapes[d], 67, 104, 226, 210);
	glow = wide = core;
	core.thick(17);
	glow.thick(38);
	wide.thick(86);
	// It buzzes when it goes out, and needs a few tries to come on
	static const uint8_t tries[] = { 0, 90, 20, 200, 40, 30, 230, 120 };
	int32_t on = old ? (t & 1 ? 60 : 200) - t * 20 : t < OFF ? 0 : t < OFF + 8 ? tries[t - OFF] : chance(d, frame / 4) % 41 == 0 ? 150 : 256;
	Light pink, blue;
	const int16_t TOP = 12, FOOT = 198, LEFT = 13, RIGHT = 121;		// The frame around it
	auto lit = [&](int32_t away) -> uint8_t { return away >= 11 ? 0 : away < 2 ? 88 : (11 - away) * (11 - away) / 3; };
	auto frameOf = [&](int16_t y) {
		blue.clear();
		if (y > TOP + 11 && y < FOOT - 11) {		// Its sides
			for (int16_t i = 0; i < 11; i++) {
				blue.at[LEFT + i] = blue.at[RIGHT - i] = lit(i);
				blue.at[LEFT - i] = blue.at[RIGHT + i] = lit(i);
			}
			return;
		}
		for (int16_t x = 0; x < WIDTH; x++) {
			int32_t dx = x < LEFT ? LEFT - x : x > RIGHT ? x - RIGHT : least(x - LEFT, RIGHT - x), dy = y < TOP ? TOP - y : y > FOOT ? y - FOOT : least(y - TOP, FOOT - y);
			bool in = x >= LEFT && x <= RIGHT && y >= TOP && y <= FOOT;
			blue.at[x] = lit(in ? least(dx, dy) : most(dx, 0) * (x < LEFT || x > RIGHT) + dy * (y < TOP || y > FOOT));
		}
	};
	auto paint = [&](int16_t y) {
		pink.clear();
		for (uint8_t k = 0; k < 3 && core.n && on > 0; k++) {
			c.cover.clear();
			pens[2 - k].row(y, c.cover);
			pink.add(c.cover, (k == 0 ? 11 : k == 1 ? 26 : 74) * on >> 8);
		}
	};
	auto mixed = [&](int32_t p, int32_t b) { return p >= b ? colors[least(p, 99)] : colors[100 + least(b, 99)]; };
	uint16_t *walls = (uint16_t *)(pens + 3);		// The rows beside which there's only the frame, by where the bricks are
	int8_t have = 0;
	struct Strip { int16_t from, n; uint16_t pixels[15]; } *strips = (Strip *)(walls + 3 * WIDTH);
	const uint8_t MOST_DROPS = 32, DROPS = 22 + more(10);
	struct Drop { int16_t from, to, x; } drops[2][MOST_DROPS];		// Now, and when it was last drawn
	uint16_t last = things[d][0] | things[d][1] << 8;
	things[d][0] = frame;
	things[d][1] = frame >> 8;
	for (uint8_t k = 0; k < DROPS; k++) {
		uint32_t s = chance(k, d + 31);
		for (uint8_t then = 0; then < 2; then++) {
			int16_t from = (int16_t)(((s >> 8) % 260 + (then ? last : frame) * (11 + k % 5)) % 260) - 20;
			drops[then][k] = { from, (int16_t)(from + 7 + k % 8), (int16_t)(s % WIDTH) };
		}
	}
	for (uint8_t k = 0; k < 2 * DROPS; k++) {
		strips[k].n = 0;
	}
	uint8_t look = c.look((core.n ? (uint8_t)(old ? flipFrom[d] : shapes[d]) : 0) | (on & 0xffff) << 8);
	for (int16_t y = 0; y < HEIGHT; y++) {
		int16_t deep = y - STREET;
		if (deep < 0) {
			uint32_t wet = 0;		// The drops in this row, or that were
			for (uint8_t k = 0; k < DROPS; k++) {
				wet |= (uint32_t)((y >= drops[0][k].from && y < drops[0][k].to) || (y >= drops[1][k].from && y < drops[1][k].to)) << k;
			}
			bool stays = c.same(y, look);
			if (stays && wet == 0) {
				continue;
			}
			uint8_t bricks = y % 11 == 0 ? 0 : y / 11 & 1 ? 1 : 2;
			auto wall = [&](int16_t x, int32_t p, int32_t b) {
				if (bricks == 0 || (x + (bricks == 1 ? 13 : 0)) % 26 == 0) {		// Where the light falls
					p = p < 20 ? p / 2 : p;
					b = b < 20 ? b / 2 : b;
				} else {
					p += 2;
				}
				return mixed(p, b);
			};
			paint(y);
			for (uint8_t k = 0; k < DROPS && wet; k++) {
				if (wet >> k & 1) {
					const Drop &q = drops[0][k];
					int16_t off = q.x < 67 ? size(q.x - LEFT) : size(q.x - RIGHT);
					if (y <= TOP + 11 || y >= FOOT - 11) {
						frameOf(y);
						off = -1;
					}
					uint16_t pixel = wall(q.x, pink.at[q.x], off < 0 ? blue.at[q.x] : lit(off));
					bool now = y >= q.from && y < q.to;
					Strip &strip = strips[now ? k : DROPS + k];		// A new drop, or what was behind an old one
					if (strip.n == 0) {
						strip.from = y;
					}
					if (strip.n < 15) {
						strip.pixels[strip.n++] = now ? blend(pixel, colors[178], 2) : pixel;
					}
				}
			}
			if (stays) {
				continue;
			}
			bool sides = y > TOP + 11 && y < FOOT - 11;
			uint16_t *plain = walls + bricks * WIDTH;
			if (!sides || !(have >> bricks & 1)) {
				frameOf(y);
				for (int16_t x = 0; x < WIDTH; x++) {
					c.pixels[x] = wall(x, pink.at[x], blue.at[x]);
					if (sides) {
						plain[x] = wall(x, 0, blue.at[x]);
					}
				}
				have |= sides ? 1 << bricks : 0;
			} else {
				__builtin_memcpy(c.pixels, plain, sizeof(c.pixels));
				for (int16_t x = 0; x < WIDTH; x++) {
					if (pink.at[x]) {
						int16_t off = x < 67 ? size(x - LEFT) : size(x - RIGHT);
						c.pixels[x] = wall(x, pink.at[x], lit(off));
					}
				}
			}
			c.put(y);
			continue;
		}
		if (deep == 0) {		// Now that what's behind them is there
			for (uint8_t k = 0; k < 2 * DROPS; k++) {
				int16_t n = least(strips[k].n, c.bottom - strips[k].from);
				if (n > 0) {
					c.push(c.context, drops[0][k % DROPS].x, strips[k].from, 1, n, strips[k].pixels);
				}
			}
		}
		paint(198 - deep * 6);
		frameOf(198 - deep * 6);
		int32_t shift = wave((uint8_t)(deep * 41 + frame * 7)) * (deep + 4) / 1400;
		for (int16_t x = 0; x < WIDTH; x++) {
			int16_t from = within(x + shift, 0, WIDTH - 1);
			c.pixels[x] = mixed(pink.at[from] / 2, blue.at[from] / 2);
		}
		for (uint8_t k = 0; k < 5 + more(9); k++) {		// Drops in the puddles
			uint32_t s = chance(k + d * 9, (frame + k * 5) / 14);
			int32_t age = (frame + k * 5) % 14, x = s % WIDTH, at = STREET + 4 + (s >> 8) % 24;
			if (size(y - at) < 2) {
				c.dot(x - age, 180, 4 - age / 4);
				c.dot(x + age, 180, 4 - age / 4);
			}
		}
		c.put(y);
	}
}

// ---- Shake it, and wait ----

void LiveClock::drawSnowglobe(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t SHAKEN = 8, FLAKES = 58 + more(62);
	const int32_t CX = 67 * 8, CY = 92 * 8, R = 64 * 8;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &light = pens[1];
	bool old = t < SHAKEN && pointsOf(flipFrom[d]) != nullptr;
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 90, 190, 150);
	light = pen;
	pen.thick(70);
	light.thick(40);
	int32_t shake = t < SHAKEN && flipFrom[d] != NONE ? wave((uint8_t)(t * 80 + 40)) / 5 : 0, wild = most(t < 60 ? 60 - t : 0, more(26));
	uint8_t hue = old ? hueFrom[d] : hues[d];
	int16_t *flakes = (int16_t *)(pens + 2);
	for (uint8_t k = 0; k < FLAKES; k++) {		// They whirl after a shake, and then only fall
		uint32_t s = chance(k, d + 50);
		int32_t fall = ((s >> 8) % 150 + frame * (1 + k % 3) / 2) % 150, a = frame * (2 + k % 3) * 2 + s, r = 20 + (s >> 16) % 42;
		int32_t x0 = (int32_t)(s % 124) - 62 + wave((uint8_t)(frame + k * 30)) / 50, y0 = fall - 72;
		int32_t x1 = wave((uint8_t)a) * r / 256, y1 = wave((uint8_t)(a + 64)) * r / 256;
		flakes[k * 2] = CX + (x0 * (60 - wild) + x1 * wild) * 8 / 60;
		flakes[k * 2 + 1] = CY + (y0 * (60 - wild) + y1 * wild) * 8 / 60;
	}
	uint8_t busy[HEIGHT / 8 + 1] = {};		// The rows with flakes in them
	for (uint8_t k = 0; k < FLAKES; k++) {
		for (int32_t y = most((flakes[k * 2 + 1] - 14) >> 3, 0); y <= (flakes[k * 2 + 1] + 6) >> 3 && y < HEIGHT; y++) {
			busy[y >> 3] |= 1 << (y & 7);
		}
	}
	uint8_t look = c.look((pen.n ? (uint8_t)(old ? flipFrom[d] : shapes[d]) : 0) | hue << 8 | (shake & 0xffff) << 16);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, busy[y >> 3] >> (y & 7) & 1 ? 0 : look)) {
			continue;
		}
		c.fill(8 + y / 10);
		int32_t dy = y * 8 + 4 - CY, half = size(dy) < R ? rootOf(R * R - dy * dy) : 0;
		if (half > 0) {
			c.span(CX + shake - half, CX + shake + half, 88);
			c.span(CX + shake - half + 14, CX + shake + half - 14, least(64 + (y - 28) / 9, 80));
			if (pen.n) {
				c.cover.clear();
				pen.row(y, c.cover, shake);
				c.paint(brightOf(hue, 2));
				c.cover.clear();
				light.row(y, c.cover, shake - 10, -12);
				c.paint(brightOf(hue, 4));
			}
			int32_t ground = 128 * 8 - most(size(dy) - 300, 0) / 90;
			for (int16_t x = most((CX + shake - half) / 8 + 2, 0); y * 8 > ground - 60 && x < least((CX + shake + half) / 8 - 1, WIDTH); x++) {
				if (y > 134 + wave((uint8_t)(x * 2 + d * 40)) / 60) {
					c.pixels[x] = colors[within(196 - (y - 134) - size(x - 60) / 4, 140, HOT)];
				}
			}
			for (uint8_t k = 0; k < FLAKES; k++) {
				int32_t fy = flakes[k * 2 + 1] - (y * 8 + 4), fx = flakes[k * 2] + shake;
				if (size(fy) < 10 && size(fx - CX - shake) < half - 24) {
					c.disc(fx, flakes[k * 2 + 1], 7 + k % 4, y, 194);
				}
			}
			// Light on the glass
			if (y > 40 && y < 84) {
				int32_t in = CX + shake - half + 58;
				c.span(in, in + 22 - size(y - 62) / 2, 176);
			}
		}
		if (y >= 146) {		// On its foot
			int32_t wide = y < 156 ? 44 : y < 162 ? 47 : y < 196 ? 52 + (y - 162) / 4 : y < 204 ? 62 : 0;
			for (int32_t x = 67 - wide; wide && x <= 67 + wide; x++) {
				int32_t v = 126 - size(x - 52) * 2 / 3 + (y == 156 || y == 162 || y == 196 ? 12 : 0) - (y > 200 ? 10 : 0);
				c.dot(x + shake / 8, y >= 156 && y < 162 ? 0 : within(v, 100, 139));
				if (y >= 156 && y < 162) {
					c.dot(x + shake / 8, brightOf(2, within(4 - size(x - 52) / 16, 0, 5)));
				}
			}
			if (y >= 204) {
				c.oval(CX, 205 * 8, 66 * 8, 40, y, 3);
			}
		}
		c.put(y);
	}
}

// ---- A digit of stars ----

// Each is its own, with a place, a size and a pace to twinkle at. Now and then one flashes.
struct Star {
	int16_t x, y;		// In 1/8 pixel
	uint8_t v, next, kind;		// How bright it is, the next one in its band of 8 rows, and bits: 1 warm, 2 middling, 4 big, 8 it flashes
};
static const uint8_t DRAWN = 92, HAZE = 78, FAR = 34;		// On the strokes, a haze of tiny ones around those, and the sky

HOT_ONE void LiveClock::drawStars(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t OUT = 7, CAME = 17;
	bool old = t < OUT && pointsOf(flipFrom[d]) != nullptr;
	Pen &pen = *(Pen *)c.scratch();		// Not on the stack: it's small
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 122, 268, 262);
	Star *stars = (Star *)(&pen + 1);
	uint8_t *bands = (uint8_t *)(stars + DRAWN + HAZE + FAR), n = 0;
	static_assert(SCRATCH >= sizeof(Pen) + (DRAWN + HAZE + FAR) * sizeof(Star) + 32, "Scenes need more memory");
	static_assert(DRAWN + HAZE + FAR < 255, "255 is the end of a band");
	__builtin_memset(bands, 255, 32);
	auto put = [&](int32_t x, int32_t y, int32_t v, uint8_t kind) {
		if (v < 4 || x < -80 || x > WIDTH * 8 + 80 || y < 0 || y >= HEIGHT * 8) {
			return;
		}
		uint8_t &band = bands[y >> 6];
		stars[n] = { (int16_t)x, (int16_t)y, (uint8_t)within(v, 0, HOT), band, kind };
		band = n++;
	};
	// The old ones fly past us, faster and faster. The new ones come from far away.
	int32_t near = old ? 256 + t * t * 13 + t * 20 : t < CAME ? gently(t - OUT + 1, CAME - OUT) : 256;
	int32_t dim = old ? 256 - t * 16 : t < CAME ? 90 + near * 166 / 256 : 256, deep = 66 + more(60);
	for (uint8_t i = 0; pen.n && i < DRAWN + HAZE; i++) {
		uint32_t s = chance(i, d * 7 + 3);
		bool haze = i >= DRAWN;
		uint8_t at = haze ? s % POINTS : i * (POINTS - 1) / (DRAWN - 1), kind = s >> 28 < 4;
		int32_t off = haze ? 150 : i % 3 == 0 ? 30 : 58;
		int32_t x = pen.x[at] + ((int32_t)(s >> 8 & 255) - 128) * off / 128, y = pen.y[at] + ((int32_t)(s >> 16 & 255) - 128) * off / 128;
		int32_t v;
		if (haze) {
			v = 48 + wave((uint8_t)(frame * (2 + s % 3) + s)) / 12;
		} else {		// Two waves, so it's never regular
			int32_t beat = wave((uint8_t)(frame * (4 + s % 5) + s)) + wave((uint8_t)(frame * (7 + s % 7) + (s >> 5))) * 3 / 4;
			kind |= i % 7 == 3 ? 4 : i % 3 == 0 ? 2 : 0;
			v = (kind & 4 ? 168 : kind & 2 ? 150 : 128) + beat * deep / 448;
			uint32_t luck = chance(i + d * 100, (frame + i * 11) / 26);
			if (luck % (40 - more(26)) == 0) {		// It flashes
				int32_t age = (frame + i * 11) % 26;
				v += (13 - size(age - 13)) * 10;
				kind |= 8;
			}
		}
		put(67 * 8 + (x - 67 * 8) * near / 256, 122 * 8 + (y - 122 * 8) * near / 256, v * dim >> 8, kind);
	}
	for (uint8_t i = 0; i < FAR; i++) {		// These turn, very slowly, past all displays
		uint32_t s = chance(i, 91);
		int32_t x = (int32_t)((s % (DISPLAYS * WIDTH * 8) + (DISPLAYS * WIDTH * 8) - frame * (1 + i % 2) / 2 % (DISPLAYS * WIDTH * 8)) % (DISPLAYS * WIDTH * 8)) - d * WIDTH * 8;
		put(x, (s >> 14) % (HEIGHT * 8), 50 + (s >> 26) + wave((uint8_t)(frame * 2 + s)) / 10, s >> 25 & 1);
	}
	// A shooting star, past a few displays
	uint16_t every = 420 - more(330), clock = frame % every;
	uint32_t wish = chance(frame / every, 5);
	int32_t headX = ((int32_t)(wish % 1100) + clock * 22 - d * PITCH) * 8, headY = ((int32_t)(wish >> 12) % 60 + clock * 7) * 8;
	bool falls = clock < 22;

	Light cool, warm;
	for (int16_t y = 0; y < HEIGHT; y++) {
		int32_t at = y * 8 + 4;
		cool.clear();
		warm.clear();
		for (int16_t b = most((y - 12) >> 3, 0); b <= least((y + 12) >> 3, 29); b++) {
			for (uint8_t i = bands[b]; i != 255; i = stars[i].next) {
				const Star &star = stars[i];
				int32_t dy = size(at - star.y), v = star.v, r = star.kind & 4 ? 27 : star.kind & 2 ? 21 : v < 70 ? 10 : 16;
				Light &light = star.kind & 1 ? warm : cool;
				int16_t x = star.x >> 3;
				if (dy < r) {		// Brightest in the middle
					for (int16_t k = -3; k <= 3; k++) {
						int32_t far = most(size((x + k) * 8 + 4 - star.x), dy) + least(size((x + k) * 8 + 4 - star.x), dy) * 3 / 8;
						if (far < r) {
							light.add(x + k, v * least((r - far) * 2, r) / r);
						}
					}
				}
				if (star.kind & 12 && v > 130) {		// Its rays: longer as it's brighter
					int32_t ray = (star.kind & 8 ? 88 : 60) * (v - 100) / 100;
					if (dy < 4) {
						for (int32_t k = 1; k * 8 < ray; k++) {
							light.add(x + k, v * (ray - k * 8) / ray / 2);
							light.add(x - k, v * (ray - k * 8) / ray / 2);
						}
					} else if (dy < ray) {
						light.add(x, v * (ray - dy) / ray / 2);
					}
				}
			}
		}
		if (falls && at <= headY && at > headY - 26 * 8) {
			int32_t back = (headY - at) / 8, x = headX / 8 - back * 22 / 7, v = HOT * (26 - back) / 26;
			for (int16_t k = -3; k < 1; k++) {
				cool.add(x + k, v);
			}
		}
		for (int16_t x = 0; x < WIDTH; x++) {
			uint8_t a = cool.at[x], b = warm.at[x];
			c.pixels[x] = colors[a >= b ? a / 2 : 100 + b / 2];
		}
		c.put(y);
	}
}

// ---- All of them ----

void LiveClock::drawNight(Canvas &c) {
	static_assert(SCRATCH >= 3 * sizeof(Pen) + MOST_SPARKS * sizeof(Spark) && SCRATCH >= 44 * WIDTH && SCRATCH >= sizeof(Pen) + 18 * 14 * 4 + 512 && SCRATCH >= 3 * sizeof(Pen) + 6 * WIDTH + 64 * 34 && SCRATCH >= 40 * 58 + WIDTH && SCRATCH >= 2 * sizeof(Pen) + 120 * 4, "Scenes need more memory");
	switch (style) {
		case SPARKS: drawSparks(c); break;
		case PLASMA: drawPlasma(c); break;
		case ECLIPSE: drawEclipse(c); break;
		case FAIRYLIGHTS: drawFairylights(c); break;
		case FILAMENT: drawFilament(c); break;
		case RIPPLES: drawRipples(c); break;
		case SCOPE: drawScope(c); break;
		case LANTERNS: drawLanterns(c); break;
		case HAUNT: drawHaunt(c); break;
		case RIDGES: drawRidges(c); break;
		case NEONRAIN: drawNeonrain(c); break;
		case SNOWGLOBE: drawSnowglobe(c); break;
		case STARS: drawStars(c); break;
		default: drawTime(c); break;
	}
}
