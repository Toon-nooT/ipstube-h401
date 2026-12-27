#include "LiveCanvas.h"
#include "LiveComb.h"

/*
 * A honeycomb, see LiveScenes.cpp: the cells that make the digit are full of honey. When it changes a swarm comes in from all sides, each bee
 * fills or empties the cells it's sent to, and off they go again. In between a few stroll about, and now and then one flies past.
 * Where a bee is follows from the time alone, so nothing has to be kept.
 */

static const uint8_t COMB_FLOOR = 0, COMB_WAX = 20, COMB_HONEY = 60, BEE_GOLD = 100, BEE_DARK = 120, BEE_WING = 140;

void LiveClock::setBeeColors() {
	static const Tone tones[] = { { 0, 24, 12, 4 }, { 19, 108, 62, 24 }, { 20, 120, 72, 22 }, { 40, 222, 164, 66 }, { 59, 255, 226, 146 }, { 60, 150, 70, 4 }, { 78, 244, 156, 16 }, { 90, 255, 196, 56 }, { 99, 255, 250, 214 },
		{ 100, 150, 84, 10 }, { 112, 250, 186, 34 }, { 119, 255, 236, 140 }, { 120, 16, 10, 8 }, { 139, 96, 60, 34 }, { 140, 130, 150, 170 }, { 159, 244, 252, 255 }, { 199, 255, 255, 255 } };
	mixTones(colors, tones);
}

static int32_t cellX(int32_t i, int32_t j) { return i * 80 + (j & 1 ? 20 : -20); }		// In 1/8 pixel
static int32_t cellY(int32_t j) { return (13 + j * 26) * 8 / 3; }
static const uint16_t* combOf(char glyph) {
	return glyph >= '0' && glyph <= ':' ? combs[glyph - '0'] : glyph == 'a' ? combs[11] : glyph == 'p' ? combs[12] : nullptr;
}

void LiveClock::drawHoneybees(Canvas &c) {
	const uint8_t d = c.display, t = ages[d];
	const bool quick = lives[d] < 40 || combOf(flipFrom[d]) == nullptr;		// Also when there was nothing yet
	const uint8_t MOST = 60;
	struct Bee {
		int16_t x, y;
		uint8_t heading, high;		// 256 is a full turn, and how far above the comb, in pixels
	};
	struct Room {
		uint8_t level[COMB_ROWS][COMB_COLUMNS];		// Of honey, 0 to 8
		uint8_t cells[COMB_ROWS * COMB_COLUMNS][2];	// Those that change, in rows
		Bee bees[MOST + 8];
		uint8_t busy[HEIGHT / 8 + 1];
	};
	static_assert(SCRATCH >= sizeof(Room), "Scenes need more memory");
	Room &r = *(Room *)c.scratch();
	__builtin_memset(r.busy, 0, sizeof(r.busy));

	const uint16_t *now = combOf(shapes[d]), *was = combOf(flipFrom[d]);
	int32_t many = 0;
	for (int32_t j = 0; j < COMB_ROWS; j++) {
		for (int32_t k = 0; k < COMB_COLUMNS; k++) {
			int32_t i = j & 1 ? COMB_COLUMNS - 1 - k : k;		// To and fro, so the next one is always near
			bool to = now != nullptr && now[j] >> i & 1, from = was != nullptr && was[j] >> i & 1;
			r.level[j][i] = to ? 8 : 0;
			if (to != from) {
				r.cells[many][0] = i;
				r.cells[many++][1] = j;
			}
		}
	}
	// Each bee has a few cells next to each other. It flies there, has so long for each, and flies off.
	const int32_t SWARM = quick ? 30 + more(14) : 38 + more(22), EACH = (many + SWARM - 1) / SWARM, IN = quick ? 6 : 26, STEP = quick ? 2 : 6, OUT = quick ? 7 : 30, GROWS = quick ? 3 : 7;
	const int32_t LATE = quick ? 1 : 14, DONE = IN + LATE + EACH * STEP;
	uint8_t bees = 0;
	auto add = [&](int32_t x, int32_t y, int32_t heading, int32_t high) {
		if (x > -90 && x < WIDTH * 8 + 90 && y > -90 && y < HEIGHT * 8 + 90) {
			r.bees[bees++] = { (int16_t)x, (int16_t)y, (uint8_t)heading, (uint8_t)high };
			for (int32_t row = most(y / 8 - 11, 0); row <= least(y / 8 + 12 + high, HEIGHT - 1); row++) {
				r.busy[row >> 3] |= 1 << (row & 7);
			}
		}
	};
	auto towards = [](int32_t dx, int32_t dy) -> int32_t {		// The angle, near enough
		int32_t ax = size(dx), ay = size(dy), a = least(ax, ay) * 32 / most(most(ax, ay), 1);
		a = ay > ax ? 64 - a : a;
		a = dx < 0 ? 128 - a : a;
		return dy < 0 ? -a : a;
	};
	const bool changes = t < DONE + GROWS + OUT && many > 0;
	for (int32_t k = 0; changes && k * EACH < many; k++) {
		uint32_t s = chance(k + many, d * 9 + (uint8_t)shapes[d]);
		int32_t late = s % (LATE + 1), at = t - IN - late, has = least(many - k * EACH, EACH), n = within(at / STEP, 0, has - 1);
		for (int32_t i = 0; i < has; i++) {			// The honey comes, or goes
			const uint8_t *cell = r.cells[k * EACH + i];
			int32_t since_ = at - i * STEP - STEP / 2, part = within(since_ * 8 / GROWS, 0, 8);
			uint8_t &level = r.level[cell[1]][cell[0]];
			level = level == 8 ? part : 8 - part;
		}
		if (k >= MOST) {
			continue;
		}
		const uint8_t *cell = r.cells[k * EACH + n];
		int32_t cx = cellX(cell[0], cell[1]), cy = cellY(cell[1]);
		uint8_t side = s >> 8;
		int32_t ex = 67 * 8 + wave((uint8_t)(side + 64)) * 6, ey = 120 * 8 + wave(side) * 6;		// Where it comes from, and later goes to: outside of the display
		if (at < 0) {
			int32_t left = most(-at, 0) * 256 / (IN + late), bow = wave((uint8_t)(left / 2 + (s >> 16))) * left / 700;
			add(cx + (ex - cx) * left / 256 + bow * 3, cy + (ey - cy) * left / 256 - bow * 2, towards(cx - ex, cy - ey) + bow / 6, least(left / 14, 14));
		} else if (at < has * STEP + GROWS) {
			const uint8_t *next = r.cells[k * EACH + least(n + 1, has - 1)];
			int32_t on = n < has - 1 ? at % STEP : 0;
			add(cx + (cellX(next[0], next[1]) - cx) * on / STEP, cy + (cellY(next[1]) - cy) * on / STEP, (cell[1] & 1 ? 128 : 0) + wave((uint8_t)(t * 40 + s)) / 14, 0);
		} else {
			int32_t gone = at - has * STEP - GROWS, far = gone * gone * 256 / (OUT * OUT);
			ex = 2 * 67 * 8 - ex;
			if (far < 256) {
				add(cx + (ex - cx) * far / 256, cy + (ey - cy) * far / 256, towards(ex - cx, ey - cy) + wave((uint8_t)(gone * 14 + s)) / 16, least(gone, 14));
			}
		}
	}
	// Those that live here: from cell to cell, with a rest
	const uint32_t LEG = 96;
	for (uint32_t k = 0; k < 3u + (clarity > 60); k++) {
		uint32_t clock = frame + k * 37 + d * 211, leg = clock / LEG;
		auto spot = [&](uint32_t n, int32_t &x, int32_t &y) {
			uint32_t s = chance(n, d * 5 + k);
			int32_t j = 1 + (s >> 6) % (COMB_ROWS - 2);
			x = cellX(1 + s % (COMB_COLUMNS - 2), j);
			y = cellY(j);
		};
		int32_t x0, y0, x1, y1, on = gently(clock % LEG, 58);
		spot(leg, x0, y0);
		spot(leg + 1, x1, y1);
		int32_t heading = towards(x1 - x0, y1 - y0), sway = wave((uint8_t)(clock * 13)) * (on > 0 && on < 256 ? 1 : 0);
		if (on == 256 && clock / 8 % 3 == 0) {			// A few steps of the dance
			heading += wave((uint8_t)(clock * 64)) / 12;
		}
		add(x0 + (x1 - x0) * on / 256 - (y1 - y0 > 0 ? sway : -sway) / 24, y0 + (y1 - y0) * on / 256 + sway / 24, heading + sway / 26, 0);
	}
	for (int32_t k = 0; k < 2 + more(3); k++) {		// And from one end of the clock to the other
		uint32_t s = chance(k, 97);
		int32_t way = s & 1 ? 1 : -1, all = WORLD + 700, at = (frame * (5 + k % 2) + (s >> 4)) % all - 100, x = (way > 0 ? at : WORLD - at) - d * PITCH;
		if (x > -20 && x < WIDTH + 20) {
			add(x * 8, (50 + (int32_t)(s >> 12) % 140) * 8 + wave((uint8_t)(at + s)), (way > 0 ? 0 : 128) + way * wave((uint8_t)(at + s + 64)) / 12, 13);
		}
	}

	uint8_t look = c.look((uint8_t)shapes[d] | (uint32_t)clarity << 8);
	const uint8_t flap = (frame + d) & 1;
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, changes || r.busy[y >> 3] >> (y & 7) & 1 ? 0 : look)) {
			continue;
		}
		// The two rows of cells that can be here, and for each of ten columns which of them it is
		int32_t line = y * 8 + 4, j0 = within((line - cellY(0)) * 3 / 208, 0, COMB_ROWS - 1), j1 = j0 + 1;
		struct {
			int8_t dx, dy, out;		// From the middle of the cell, in 1/8 pixel, and how near its wall: 40 is where the next one starts
			uint8_t second;
		} tile[10];
		for (int32_t p = 0; p < 10; p++) {
			int32_t best = 999;
			for (int32_t k = 0; k < 2; k++) {
				int32_t j = k ? j1 : j0, dy = line - cellY(j), dx = (p * 8 + 4 - (j & 1 ? 20 : 60) + 120) % 80 - 40, out = most(size(dx), size(dx) / 2 + size(dy) * 222 / 256);
				if (out < best) {
					best = out;
					tile[p] = { (int8_t)dx, (int8_t)dy, (int8_t)least(out, 60), (uint8_t)k };
				}
			}
		}
		for (int32_t x = 0, p = 0; x < WIDTH; x++, p = p == 9 ? 0 : p + 1) {
			const auto &q = tile[p];
			int32_t j = q.second ? j1 : j0, i = j & 1 ? (x + 3) / 10 : (x + 8) / 10, light = -(q.dx + q.dy);
			uint32_t s = chance(i + d * 31, j);
			int32_t level = j < COMB_ROWS && i < COMB_COLUMNS ? r.level[j][i] : 0, v;
			if (q.out >= 33) {				// Wax, lit from above on the left
				v = COMB_WAX + 21 + (int32_t)(s & 3) + light / 4;
				v = within(v, COMB_WAX, COMB_WAX + 39);
			} else if (level > 0 && q.out < level * 4 + 1) {
				int32_t gx = q.dx + 11, gy = q.dy + 12;
				v = gx * gx + gy * gy < 60 ? COMB_HONEY + 38 : within(COMB_HONEY + 19 + (int32_t)(s >> 4) % 6 + light / 7, COMB_HONEY, COMB_HONEY + 34);
			} else {
				v = within(COMB_FLOOR + 6 + (int32_t)(s >> 8) % 4 - light / 6, COMB_FLOOR, COMB_FLOOR + 17);
			}
			c.pixels[x] = colors[v];
		}
		for (uint8_t k = 0; k < bees; k++) {
			const Bee &b = r.bees[k];
			if (size(line - b.y - b.high * 4) > 92 + b.high * 4) {
				continue;
			}
			int32_t ux = wave((uint8_t)(b.heading + 64)), uy = wave(b.heading);		// Ahead, 256 long
			auto part = [&](int32_t ahead, int32_t beside, int32_t &px, int32_t &py) {
				px = b.x + (ux * ahead - uy * beside) / 256;
				py = b.y + (uy * ahead + ux * beside) / 256;
			};
			int32_t px, py, qx, qy, off = b.high * 6 + 8;
			c.cover.clear();						// Its shadow
			for (int32_t i = 0; i < 4; i++) {
				part(26 - i * 23, 0, px, py);
				int32_t rr = i == 3 ? 18 : 25, dy = line - py - off;
				if (size(dy) < rr) {
					int32_t half = rootOf(rr * rr - dy * dy);
					c.cover.run(px + off - half, px + off + half);
				}
			}
			c.paint(COMB_FLOOR, b.high ? 3 : 4);
			static const int8_t body[7][3] = { { 38, 17, 0 }, { 20, 26, 1 }, { 2, 24, 0 }, { -14, 28, 1 }, { -28, 26, 0 }, { -42, 21, 1 }, { -54, 13, 0 } };
			for (int32_t i = 6; i >= 0; i--) {
				part(body[i][0], 0, px, py);
				c.disc(px, py, body[i][1], y, body[i][2] ? BEE_GOLD + 12 + (i == 1 ? 3 : 0) : BEE_DARK + 3);
				if (body[i][2]) {
					c.disc(px - 7, py - 8, 7, y, BEE_GOLD + 18);
				}
			}
			for (int32_t e = -1; e <= 1; e += 2) {		// Two feelers, and wings: a blur when it flies
				part(48, e * 6, px, py);
				part(66, e * 17, qx, qy);
				c.cover.clear();
				c.line(px, py, qx, qy, 3, y);
				c.paint(BEE_DARK);
				bool still = b.high == 0 && (frame + k * 5) % 40 > 5;
				part(16, e * 14, px, py);
				part(still ? -44 : flap ? -14 : 12, e * (still ? 32 : 66), qx, qy);
				c.cover.clear();
				c.line(px, py, qx, qy, still ? 12 : 17, y);
				c.paint(BEE_WING + 17, still ? 5 : 4);
			}
		}
		c.put(y);
	}
}
