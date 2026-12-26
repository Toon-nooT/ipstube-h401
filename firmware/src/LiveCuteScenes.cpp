#include "LiveCanvas.h"

/*
 * Digits that are somebody, and small animals that make them, see LiveScenes.cpp
 */

void LiveClock::setCuteColors() {
	if (style == MOLE) {			// Grass, earth from 70, the mole from 130, its nose from 150, daisies from 170
		static const Tone tones[] = { { 0, 18, 58, 20 }, { 35, 52, 122, 40 }, { 69, 128, 190, 72 }, { 70, 34, 20, 12 }, { 100, 104, 68, 40 }, { 129, 172, 124, 80 }, { 130, 30, 28, 38 }, { 149, 104, 98, 114 }, { 150, 226, 116, 128 }, { 169, 255, 196, 196 }, { 170, 240, 236, 220 }, { 199, 255, 255, 255 } };
		mixTones(colors, tones);
		return;
	}
	if (style == KITTEN) {			// A rug, wool from 60, fur from 100, white from 150, pink from 170, dark from 180
		static const Tone tones[] = { { 0, 34, 66, 84 }, { 30, 56, 104, 118 }, { 59, 116, 164, 164 }, { 60, 108, 8, 24 }, { 82, 224, 44, 60 }, { 99, 255, 140, 140 }, { 100, 148, 74, 24 }, { 125, 240, 150, 62 }, { 149, 255, 204, 130 }, { 150, 236, 222, 206 }, { 169, 255, 250, 242 }, { 170, 255, 140, 150 }, { 179, 255, 180, 184 }, { 180, 30, 18, 22 }, { 199, 90, 60, 50 } };
		mixTones(colors, tones);
		return;
	}
	if (style == DUCKLINGS) {		// A pond, down from 100, bills from 140, white from 160
		static const Tone tones[] = { { 0, 4, 44, 66 }, { 40, 16, 98, 122 }, { 80, 72, 170, 184 }, { 99, 176, 232, 232 }, { 100, 176, 112, 10 }, { 120, 250, 204, 40 }, { 139, 255, 242, 140 }, { 140, 214, 84, 12 }, { 159, 255, 156, 50 }, { 160, 196, 176, 156 }, { 199, 255, 255, 255 } };
		mixTones(colors, tones);
		return;
	}
	// KAWAII: a room like the inside of a peach, its floor from 60, and what's black or white in a face from 100
	static const Tone tones[] = { { 0, 255, 226, 206 }, { 30, 255, 200, 204 }, { 59, 236, 170, 206 }, { 60, 196, 126, 184 }, { 99, 168, 100, 168 }, { 100, 44, 22, 52 }, { 149, 120, 60, 90 }, { 150, 255, 138, 150 }, { 180, 255, 214, 222 }, { 199, 255, 255, 255 } };
	mixTones(colors, tones);
}

// Where the face of a digit is, how far its eyes are from the middle of that, and what's filled in to have a place for it
struct FacePlace {
	uint8_t x, y, eyes, fillX, fillY, fillWide, fillHigh;
};
static const FacePlace facePlaces[10] = {
	{ 67, 128, 15, 67, 134, 34, 66 }, { 74, 84, 8, 0, 0, 0, 0 }, { 68, 58, 14, 0, 0, 0, 0 }, { 66, 58, 14, 0, 0, 0, 0 }, { 68, 167, 15, 0, 0, 0, 0 },
	{ 72, 58, 15, 0, 0, 0, 0 }, { 68, 164, 14, 68, 170, 32, 34 }, { 70, 58, 16, 0, 0, 0, 0 }, { 67, 92, 13, 67, 92, 28, 28 }, { 66, 98, 14, 66, 102, 32, 36 },
};

void LiveClock::drawKawaii(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t GONE = 7, HERE = 19;
	const int32_t FLOOR = 224;
	bool old = t < GONE;
	char glyph = old ? flipFrom[d] : shapes[d];
	int32_t of, life = old ? 255 : lifeOf(d, &of);
	lifeOf(d, &of);
	uint16_t since_ = since[d];

	// How it is: just arrived, asleep if it's there for long, or nervous as it's nearly over
	bool sleeps = !old && of >= 300 && life > 50 && life < 226 && ((frame / 4 + d * 90) % 512) < 330;
	bool nervous = !old && of >= 60 && life > 247;
	bool new_ = !old && since_ < HERE + 60;

	// Which way it looks: at somebody else, up, or at you. Another way every few seconds, and it takes a moment to turn.
	static const int8_t ways[8][2] = { { 0, 0 }, { -5, 0 }, { 5, 0 }, { 0, 0 }, { 4, -4 }, { -4, 2 }, { 0, 0 }, { 5, 1 } };
	uint16_t clock = frame + d * 37;
	uint32_t turn = clock / 64, s = chance(turn, d + 50), before = chance(turn - 1, d + 50);
	int32_t k = gently(clock % 64, 9), lookX = ways[before & 7][0] * 8 + (ways[s & 7][0] - ways[before & 7][0]) * k / 32, lookY = ways[before & 7][1] * 8 + (ways[s & 7][1] - ways[before & 7][1]) * k / 32;
	if (new_ || sleeps) {
		lookX = lookY = 0;
	}
	// The other one talks back
	bool chats = !sleeps && !nervous && (turn / 3 + d / 2) % 4 == 1 && (clock / 32 + d) % 2 == 0;

	// Up and away, or in with a hop. It gets longer in the air and wider as it lands.
	int32_t up = 0, high = 256, wide = 256;
	if (old) {
		up = t < 3 ? t * 14 - 8 : 34 - (t - 3) * (t - 3) * 22;
		high = t < 2 ? 206 : 282;
	} else if (t < HERE) {
		static const int16_t ups[HERE - GONE] = { -230, -120, -30, 26, 44, 40, 18, 0, 0, 12, 8, 0 };
		static const int16_t highs[HERE - GONE] = { 290, 290, 284, 276, 262, 262, 276, 200, 226, 270, 262, 244 };
		up = ups[t - GONE];
		high = highs[t - GONE];
	} else if (nervous) {
		wide += wave((uint8_t)(frame * 60)) / 40;
	} else if (sleeps) {
		high += wave((uint8_t)(frame * 2 + d * 60)) / 26 - 12;
	} else {
		int32_t hop = (clock % 190);		// Some of them can't sit still
		if ((s >> 5) % 100 < 30u + more(60) && hop < 12) {
			static const int8_t hops[12] = { 0, 0, 8, 14, 17, 17, 14, 8, 0, 0, 0, 0 };
			up = hops[hop];
			high += hop < 2 || hop == 8 || hop == 9 ? -36 : hop < 8 ? 14 : 0;
		} else {
			high += wave((uint8_t)(frame * 4 + d * 60)) / 42;
		}
	}
	wide += (256 - high) * 3 / 4;

	Pen *pens = (Pen *)c.scratch();
	Pen &body = pens[0], &light = pens[1];
	bool digit = glyph >= '0' && glyph <= '9', colon = glyph == ':';
	int32_t foot = FLOOR - 13 - up, cy = foot - 80 * high / 256;		// It stands on its lowest point
	body.trace(digit ? glyph : ' ', 67, cy, wide * 15 / 16, high);
	light = body;
	body.thick(112);
	light.thick(52);
	uint8_t hue = (d * 3 + (old ? hueFrom[d] : hues[d])) & 7;
	const FacePlace &f = facePlaces[digit ? glyph - '0' : 0];
	auto X = [&](int32_t x) { return 67 * 8 + (x - 67) * wide * 15 / 16 / 32; };
	auto Y = [&](int32_t y) { return cy * 8 + (y - 134) * high / 32; };
	int32_t blink = clock % (97 + (s >> 9) % 60), shut = sleeps || blink < 4;

	c.moves(0, HEIGHT * 8);
	uint8_t look = c.look((uint8_t)glyph);
	auto face = [&](int32_t x, int32_t y, int32_t apart, int32_t line, bool talks) {
		int32_t ex = x + lookX, ey = y + lookY;
		for (int32_t e = -1; e <= 1; e += 2) {
			c.oval(x + e * (apart * 8 + 58) + lookX / 2, ey + 56, 40, 26, line, 156);		// It blushes
			int32_t at = ex + e * apart * 8;
			if (shut) {
				c.cover.clear();
				for (int32_t i = -3; i < 3; i++) {
					c.line(at + i * 12, ey + 10 - i * i * 2, at + (i + 1) * 12, ey + 10 - (i + 1) * (i + 1) * 2, 9, line);
				}
				c.paint(104);
			} else {
				int32_t r = nervous ? 40 : 46;
				if (nervous) {
					c.disc(at, ey, 58, line, 199);
				}
				c.oval(at, ey, r, nervous ? 40 : 56, line, 102);
				c.disc(at - 14 + lookX / 6, ey - 20 + lookY / 6, 17, line, 199);
				c.disc(at + 14 + lookX / 6, ey + 20, 8, line, 199);
			}
		}
		int32_t my = ey + 58;
		if (sleeps) {
			c.oval(ex, my + 8, 14, 11 + size(wave((uint8_t)(frame * 2 + d * 60))) / 32, line, 110);
		} else if (talks || new_ || nervous) {
			int32_t open = nervous ? 12 + (frame & 2) * 3 : new_ ? 30 : 10 + size(wave((uint8_t)(frame * 26))) / 14;
			c.oval(ex, my + 8, nervous ? 26 : 24, open, line, 108);
			if (line * 8 > my + 8) {
				c.oval(ex, my + 8 + open, 18, open, line, line * 8 < my + 8 + open ? 150 : 108);
			}
		} else {
			c.cover.clear();
			for (int32_t i = -3; i < 3; i++) {
				c.line(ex + i * 8, my + 10 - i * i * 2, ex + (i + 1) * 8, my + 10 - (i + 1) * (i + 1) * 2, 8, line);
			}
			c.paint(106);
		}
	};
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, look, c.moved(y))) {
			continue;
		}
		c.fill(y < FLOOR - 12 ? y * 59 / (FLOOR - 12) : 60 + (y - FLOOR + 12));
		int32_t line = y * 8 + 4, air = most(20 - most(up, 0) / 3, 6);
		c.oval(67 * 8, FLOOR * 8, 46 * 8 * air / 20, 40 * air / 20, y, 92);		// Its shadow on the floor
		if (digit) {
			// Two feet, under the lowest part of it
			int32_t fx = glyph == '4' ? X(79) : glyph == '7' ? X(56) : glyph == '1' ? X(76) : glyph == '9' ? X(60) : X(67), fy = foot * 8 + 96;
			for (int32_t e = -1; e <= 1; e += 2) {
				int32_t step = up > 2 ? e * 10 : 0;
				c.oval(fx + e * 76, fy + 14 + step, 62, 40, y, brightOf(hue, 1));
			}
			c.cover.clear();
			body.row(y, c.cover, 8, 14);
			c.paint(brightOf(hue, 1));
			c.cover.clear();
			body.row(y, c.cover);
			c.paint(brightOf(hue, 3));
			c.cover.clear();
			light.row(y, c.cover, -30, -34);
			c.paint(brightOf(hue, 4), 5);
			if (f.fillWide) {
				c.oval(X(f.fillX), Y(f.fillY), f.fillWide * 8 * wide / 256, f.fillHigh * 8 * high / 256, y, brightOf(hue, 4));
			}
			if (new_ && !old && t >= HERE) {		// Hello!
				int32_t side = d & 1 ? 1 : -1, ax = f.fillWide ? X(f.fillX) + side * (f.fillWide + 12) * 8 : X(f.x) + side * (f.eyes + 14) * 8, ay = Y(f.y) + 60;
				int32_t hx = ax + side * (76 + wave((uint8_t)(frame * 30)) / 7), hy = ay - 96;
				for (int32_t pass = 0; pass < 2; pass++) {
					c.cover.clear();
					c.line(ax, ay, hx, hy, pass ? 24 : 32, y);
					c.paint(brightOf(hue, pass ? 3 : 1));
					c.disc(hx, hy, pass ? 30 : 38, y, brightOf(hue, pass ? 3 : 1));
				}
			}
			face(X(f.x), Y(f.y), f.eyes, y, chats);
			if (sleeps) {
				for (int32_t i = 0; i < 2; i++) {		// z, z
					int32_t z = (frame / 2 + i * 34) % 68, zx = X(f.x) + (f.eyes + 14) * 8 + z * 3 + wave((uint8_t)(z * 6)) / 10, zy = Y(f.y) - 90 - z * 9, r = 24 + z / 2;
					c.cover.clear();
					c.line(zx - r, zy - r, zx + r, zy - r, 8, y);
					c.line(zx + r, zy - r, zx - r, zy + r, 8, y);
					c.line(zx - r, zy + r, zx + r, zy + r, 8, y);
					c.paint(199, most(8 - z / 9, 1));
				}
			}
		} else if (colon) {			// Two little ones, on top of each other
			for (int32_t i = 1; i >= 0; i--) {
				int32_t r = 15 * 8, by = (FLOOR - 17 - i * 58) * 8 - up * 8 - (i ? size(wave((uint8_t)(frame * 3))) / 6 : 0) + (256 - high), bh = (hue + i * 3) & 7;
				c.oval(67 * 8 + 6, by + 12, r + 6, r, y, brightOf(bh, 1));
				c.oval(67 * 8, by, r + 4, r, y, brightOf(bh, 3));
				c.oval(67 * 8 - 40, by - 52, 44, 30, y, brightOf(bh, 4));
				face(67 * 8, by - 16, 6, y, chats && ((clock >> 5) & 1) == i);
			}
		}
		(void)line;
		c.put(y);
	}
}

// ---- A mole, that has the time under your lawn ----

void LiveClock::drawMole(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t GROWN = 7;
	Pen *pens = (Pen *)c.scratch();
	Pen &pen = pens[0], &inner = pens[1];
	bool old = t < GROWN;
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 132, 252, 246);
	int32_t slow = lives[d] < 40 ? 12 : lives[d] < 300 ? 60 : 130;
	uint8_t done = old ? pen.n : pen.n ? within((t - GROWN + 1 + (t == 255 ? 99 : 0)) * POINTS / slow, 0, POINTS) : 0;
	for (uint8_t i = 0; i < pen.n; i++) {		// It isn't a straight digger
		pen.x[i] += wave((uint8_t)(i * 19 + d * 60)) / 22;
		pen.y[i] += wave((uint8_t)(i * 15 + d * 90)) / 22;
	}
	inner = pen;
	pen.thick(94);
	inner.thick(50);
	// Grass comes back in time, and all at once when the digit goes
	int32_t of, life = lifeOf(d, &of), green = old ? 80 + t * 176 / GROWN : of < 30 ? 0 : life * 100 / 256;

	// While it digs it's at the end of the tunnel. After that it looks out of it, now here and then there, and sniffs.
	bool digs = !old && pen.n && done < POINTS;
	uint32_t turn = (frame + d * 60) / 150, s = chance(turn, d + 21);
	int32_t into = (frame + d * 60) % 150, out = digs ? 8 : pen.n && !old && (turn + d) % 3 != 2 ? within(into < 60 ? into : 120 - into, 0, 8) : 0;
	uint8_t at = digs ? most(done, 1) - 1 : 6 + s % (POINTS - 12);
	int32_t mx = pen.n ? pen.x[at] : 0, my = (pen.n ? pen.y[at] : 0) + (8 - out) * 22, turns = digs ? 0 : into > 20 && into < 44 ? 26 : into > 56 && into < 80 ? -26 : 0, sniffs = !digs && (into / 3) % 5 < 2 ? 5 : 0;
	if (out > 0) {
		c.moves(my - 260, my + 300);
	} else {
		c.movesNot();
	}
	uint8_t look = c.look((uint8_t)(old ? flipFrom[d] : shapes[d]) | (uint32_t)done << 8 | (uint32_t)(green / 4) << 16);
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, look, c.moved(y))) {
			continue;
		}
		Grain grain(y, d);
		c.clouds(y, 4, 3, d * WIDTH);
		for (int32_t x = 0; x < WIDTH; x++) {		// Blades, lighter where the mower went the other way
			int32_t all = d * WIDTH + x;
			c.pixels[x] = colors[within(26 + ((all + y / 3) / 34 & 1) * 9 + (c.noise[x] >> 5) + grain.next(22) - 8, 0, 69)];
		}
		for (uint8_t k = 0; k < 7 + more(20); k++) {			// Daisies
			uint32_t f = chance(k, d + 33);
			int32_t fx = (6 + f % 124) * 8, fy = (8 + (f >> 8) % 224) * 8;
			c.oval(fx, fy, 30, 12, y, 182);
			c.oval(fx, fy, 12, 28, y, 182);
			c.disc(fx, fy, 10, y, 122);
		}
		if (done) {
			auto earth = [&](const Pen &p, int32_t dx, int32_t dy, uint8_t i, bool rough) {
				c.cover.clear();
				p.row(y, c.cover, dx, dy, 0, done);
				for (int32_t x = c.cover.low; x < c.cover.high; x++) {
					if (!c.cover.at[x]) {
						continue;
					}
					uint32_t r = chance((d * WIDTH + x) / 2, y / 2);
					if ((rough && c.cover.at[x] < 255) || (int32_t)(r % 256) < green) {		// Crumbs at its edge, and grass between them
						continue;
					}
					c.dot(x, within(i + (int32_t)(r >> 8 & 31) - 16 + (int32_t)(r >> 14 & 7), 70, 129));
				}
			};
			earth(pen, 16, 22, 76, true);
			earth(pen, 0, 0, 96, true);
			earth(inner, -14, -18, 114, true);
		}
		if (out > 0) {
			int32_t line = y * 8 + 4;
			if (digs) {			// It throws the earth behind it
				for (uint8_t k = 0; k < 8; k++) {
					uint32_t q = chance(k, frame / 7);
					int32_t a = frame % 7;
					c.disc(mx + ((int32_t)(q & 63) - 32) * a / 2, my - 40 - a * (int32_t)(q >> 6 & 31) + a * a * 9, 10 + (q >> 12) % 10, y, 88 + (q >> 16) % 30);
				}
			}
			c.oval(mx, pen.y[at] + 92, 150, 60, y, 80);			// Its hill
			if (line < pen.y[at] + 104) {
				int32_t paws = digs ? wave((uint8_t)(frame * 50)) / 9 : 0;
				c.oval(mx, my + 20, 104, 132, y, 134);
				c.oval(mx - 22, my - 22, 66, 74, y, 143);
				c.oval(mx + turns, my + 16 + sniffs, 46, 36, y, 146);
				c.oval(mx + turns * 3 / 2, my + 4 + sniffs, 20, 16, y, 156);
				c.disc(mx + turns * 3 / 2 - 6, my - 1 + sniffs, 5, y, 199);
				for (int32_t e = -1; e <= 1; e += 2) {
					if (size(line - my + 26) < 5) {		// It never opens its eyes
						c.span(mx + turns + e * 44 - 14, mx + turns + e * 44 + 14, 130);
					}
					c.oval(mx + e * 98, my + 74 + e * paws, 36, 28, y, 158);
					for (int32_t k = -1; k <= 1; k++) {
						c.disc(mx + e * 98 + k * 20, my + 54 + e * paws, 9, y, 168);
					}
				}
			}
		}
		c.put(y);
	}
}

// ---- A kitten and a ball of wool ----

void LiveClock::drawKitten(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t AWAY = 9;
	Pen &pen = *(Pen *)c.scratch();
	bool old = t < AWAY && pointsOf(flipFrom[d]) != nullptr;
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 126, 250, 236);
	int32_t slow = lives[d] < 40 ? 11 : lives[d] < 300 ? 40 : 80, late = most(t - AWAY + 1, 0);
	uint8_t from = old ? least((t + 1) * POINTS / AWAY, POINTS) : 0, to = old ? POINTS : pen.n ? least(late * POINTS / slow, POINTS) : 0;		// It's pulled away by its end
	pen.thick(56);
	bool rolls = !old && to < POINTS && pen.n;
	uint8_t end = to > 0 ? to - 1 : 0;
	int32_t bx = pen.n ? pen.x[end] : 0, by = pen.n ? pen.y[end] : 0;

	// It runs after the ball. When there's no more wool it sits down near the end, licks a paw, looks up, or sleeps.
	int32_t kx, ky, after = rolls ? 0 : least(late - slow, 30);
	uint32_t mood = chance((frame + d * 80) / 130, d + 14) % 4;
	mood = clarity > 0 && chance((frame + d * 80) / 130, d + 15) % 100 < clarity ? 1 : mood;
	if (rolls || old) {
		uint8_t behind = old ? POINTS - 1 : most(end - 13, 0);
		kx = pen.x[behind];
		ky = pen.y[behind] - (rolls ? size(wave((uint8_t)(frame * 26))) / 6 : 0) + (old ? t * t * 12 : 0);
	} else {
		int32_t home = d & 1 ? 26 * 8 : 108 * 8;
		kx = pen.n ? pen.x[POINTS - 14] + (home - pen.x[POINTS - 14]) * most(after, 0) / 30 : home;
		ky = pen.n ? pen.y[POINTS - 14] + (206 * 8 - pen.y[POINTS - 14]) * most(after, 0) / 30 : 206 * 8;
	}
	bool sits = !rolls && !old && after >= 30, sleeps = sits && mood == 0, plays = sits && mood == 1;
	int32_t tail = wave((uint8_t)(frame * (sleeps ? 2 : 7) + d * 50)) / 5, tilt = sits && mood == 2 ? 14 : 0, side = kx > 67 * 8 ? -1 : 1;
	bool blinks = sleeps || (frame + d * 30) % 90 < 4;
	if (rolls || old || !sits) {
		c.moves(0, HEIGHT * 8);
	} else {
		c.moves(ky - 200, ky + 180);
	}
	uint8_t look = c.look((uint8_t)(old ? flipFrom[d] : shapes[d]) | (uint32_t)to << 8);
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, look, c.moved(y))) {
			continue;
		}
		Grain grain(y, d);
		for (int32_t x = 0; x < WIDTH; x++) {		// A woven rug, with a stripe now and then
			int32_t all = d * WIDTH + x, band = y % 60;
			c.pixels[x] = colors[within(22 + ((all / 3 + y / 2) & 1) * 5 + grain.next(6) + (band < 5 ? 16 : band < 8 ? -8 : 0) + (band > 26 && band < 34 && ((all + (band < 30 ? band : 60 - band)) % 16 < 8) ? 9 : 0), 0, 59)];
		}
		if (to > from) {
			c.cover.clear();
			pen.row(y, c.cover, 12, 16, from, to);
			c.paint(4, 4);
			c.cover.clear();
			pen.row(y, c.cover, 0, 0, from, to);
			c.paint(80);
			for (int32_t x = c.cover.low; x < c.cover.high; x++) {		// Its strands
				if (c.cover.at[x] == 255) {
					int32_t twist = (x * 2 + y * 3) & 15;
					c.dot(x, twist < 3 ? 66 : twist < 8 ? 90 : 80);
				}
			}
		}
		if (rolls) {
			int32_t r = 84 - end * 44 / POINTS;			// The ball gets smaller
			c.disc(bx + 14, by + 18, r, y, 6);
			c.disc(bx, by, r, y, 76);
			c.oval(bx - r / 4, by - r / 4, r / 2, r / 2, y, 90);
			c.cover.clear();
			for (int32_t k = -2; k <= 2; k++) {
				int32_t a = wave((uint8_t)(frame * 20 + k * 20)) * r / 300;
				c.line(bx - r * 3 / 5, by + a + k * 8, bx + r * 3 / 5, by - a + k * 8, 3, y);
			}
			c.paint(64);
		}
		// The kitten
		int32_t hx = kx + side * 46, hy = ky - 74 + (sleeps ? 66 : 0) - (sits && mood == 3 ? 10 : 0), line = y * 8 + 4;
		if (line > ky - 220 && line < ky + 190) {
			c.oval(kx + 10, ky + 104, 150, 40, y, 8);
			c.cover.clear();
			c.line(kx - side * 90, ky + 70, kx - side * 150, ky + 10 + tail, 17, y);
			c.line(kx - side * 150, ky + 10 + tail, kx - side * (140 + tail / 2), ky - 60 + tail, 15, y);
			c.paint(118);
			c.oval(kx, ky + 34, 118, sleeps ? 66 : 80, y, 124);
			c.oval(kx - side * 24, ky + 6, 74, 40, y, 136);
			for (int32_t k = 0; k < 3; k++) {				// Stripes
				c.oval(kx - side * (20 + k * 30), ky - 20 + k * 8, 9, 26, y, 108);
			}
			c.oval(kx + side * 40, ky + 60, 50, 40, y, 160);
			c.oval(kx + side * 30, ky + 102, 36, 18, y, 164);
			int32_t paw = plays ? size(wave((uint8_t)(frame * 12))) / 4 : 0;
			c.oval(kx + side * (92 + paw / 2), ky + 98 - paw, 32, 20, y, 164);
			for (int32_t e = -1; e <= 1; e += 2) {			// Ears
				int32_t ex = hx + e * 56 + tilt, top = hy - 104 + (e * tilt) / 2, in = line - top;
				if (in > 0 && in < 62) {
					c.span(ex - in * 5 / 8, ex + in * 5 / 8, 122);
					if (in > 24) {
						c.span(ex - in * 5 / 8 + 14, ex + in * 5 / 8 - 14, 174);
					}
				}
			}
			c.oval(hx, hy, 98, 82, y, 128);
			c.oval(hx, hy - 60, 12, 24, y, 108);
			c.oval(hx, hy + 32, 54, 38, y, 164);
			for (int32_t e = -1; e <= 1; e += 2) {
				if (blinks) {
					if (size(line - hy - 2) < 6) {
						c.span(hx + e * 42 - 18 + tilt / 2, hx + e * 42 + 18 + tilt / 2, 184);
					}
				} else {
					c.oval(hx + e * 42 + tilt / 2, hy - 2, 20, 26, y, 182);
					c.disc(hx + e * 42 + tilt / 2 - 6, hy - 12, 8, y, 169);
				}
				if (size(line - hy - 34) < 4) {			// Whiskers
					c.span(hx + e * 78 - 28, hx + e * 78 + 28, 156);
				}
			}
			c.oval(hx, hy + 20, 10, 7, y, 172);
		}
		c.put(y);
	}
}

// ---- A duck and her children ----

void LiveClock::drawDucklings(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	struct Duck {
		int16_t x, y, dx, dy;		// In 1/8 pixel, and which way it swims: 64 long
		uint8_t dives, swims;
	};
	const uint8_t MOST = 19;
	Duck *old = (Duck *)c.scratch(), *now = old + MOST, *all = now + MOST;
	static_assert(SCRATCH >= 3 * 19 * sizeof(Duck), "Scenes need more memory");
	auto places = [&](char glyph, Duck *to) -> uint8_t {		// One behind the other along the strokes
		const uint8_t (*p)[2] = pointsOf(glyph);
		uint8_t n = 0;
		int32_t far = 99;
		for (int32_t i = 0; p != nullptr && i < POINTS && n < MOST; i++) {
			int32_t step = i == 0 ? 0 : size(p[i][0] - p[i - 1][0]) + size(p[i][1] - p[i - 1][1]);
			far = step > 14 ? 99 : far + step * 3 / 4;
			bool beside = false;
			for (uint8_t k = 0; k < n; k++) {
				int32_t ax = to[k].x / 8 - p[i][0], ay = to[k].y / 8 - p[i][1];
				beside |= ax * ax + ay * ay < 330;
			}
			if (far < 20 || beside) {
				continue;
			}
			far = 0;
			int32_t a = i >= 3 && size(p[i][0] - p[i - 3][0]) + size(p[i][1] - p[i - 3][1]) < 40 ? i - 3 : i, b = a == i ? least(i + 3, POINTS - 1) : i;
			int32_t dx = p[a][0] - p[b][0], dy = p[a][1] - p[b][1], length = most(rootOf(dx * dx + dy * dy), 1);		// To the one before it
			to[n++] = { (int16_t)(p[i][0] * 8), (int16_t)(p[i][1] * 8), (int16_t)(dx * 64 / length), (int16_t)(dy * 64 / length), 0, 0 };
		}
		return n;
	};
	uint8_t from = places(flipFrom[d], old), to = places(shapes[d], now), n = t < 40 ? most(from, to) : to;
	int32_t slow = lives[d] < 40 ? 13 : 24;
	uint8_t dreams = 1 + chance(since[d] < 60 ? 0 : 1, shapes[d] + d) % most(to, 2);		// There's always one that wasn't looking
	for (uint8_t i = 0; i < n; i++) {
		Duck b = i < to ? now[i] : Duck{ (int16_t)(i & 1 ? -300 : 1400), (int16_t)(400 + i * 60), 64, 0, 0, 0 };
		Duck a = i < from ? old[i] : Duck{ (int16_t)(i & 1 ? -300 : 1400), (int16_t)(400 + i * 60), 64, 0, 0, 0 };
		int32_t begins = i % 5 + (i == dreams && lives[d] > 40 ? 30 : 0), k = gently(t - begins, i == dreams && lives[d] > 40 ? 16 : slow - 5);
		if (k < 256) {
			int32_t dx = b.x - a.x, dy = b.y - a.y, length = most(rootOf(dx * dx + dy * dy), 1), bend = wave((uint8_t)(k / 2)) * length / 1400 * (i & 1 ? 1 : -1);
			all[i] = { (int16_t)(a.x + dx * k / 256 - dy * bend / length), (int16_t)(a.y + dy * k / 256 + dx * bend / length), k > 0 && length > 40 ? (int16_t)(dx * 64 / length) : a.dx, k > 0 && length > 40 ? (int16_t)(dy * 64 / length) : a.dy, 0, (uint8_t)(k > 0 ? 1 : 0) };
			continue;
		}
		// They bob. Now and then one goes under for something nice, and one swims off, and comes back in a hurry.
		uint32_t turn = (frame + d * 40) / 100, s = chance(turn, d + 71);
		int32_t into = (frame + d * 40) % 100;
		b.x += wave((uint8_t)(frame * 3 + i * 50)) / 60;
		b.y += wave((uint8_t)(frame * 4 + i * 80)) / 50;
		if (i > 0 && s % 23 == i && into < 50) {
			b.dives = into < 6 || into > 44 ? 1 : 2;
		} else if (i > 0 && (s >> 8) % (26 - more(18)) == i && into < 90) {
			int32_t off = into < 56 ? into : (90 - into) * 56 / 34;
			b.x -= b.dy * off / 34;
			b.y += b.dx * off / 34;
			b.swims = 1;
			int32_t bx = b.dx;
			b.dx = into < 56 ? -b.dy : b.dy;
			b.dy = into < 56 ? bx : -bx;
		}
		all[i] = b;
	}
	c.moves(0, HEIGHT * 8);
	uint8_t look = c.look((uint8_t)shapes[d]);
	uint16_t drift = (frame + d * 2) / 12;		// Not all displays at the same time
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, look, c.moved(y))) {
			continue;
		}
		c.clouds(y * 3, 5, 3, d * WIDTH + drift);
		for (int32_t x = 0; x < WIDTH; x++) {
			int32_t v = c.noise[x], ridge = size(v - 128);
			c.pixels[x] = colors[34 + (v >> 5) + (ridge < 7 ? (7 - ridge) * 3 : 0)];
		}
		int32_t line = y * 8 + 4;
		for (uint8_t i = 0; i < n; i++) {
			const Duck &q = all[i];
			bool mother = i == 0;
			int32_t g = mother ? 11 : 8;			// Eighths: she's larger
			if (size(line - q.y) > (mother ? 22 : 40) * g * (mother ? 3 : 1)) {
				continue;
			}
			auto at = [&](int32_t ahead, int32_t aside, int32_t rx, int32_t ry, uint8_t color) {
				c.oval(q.x + (q.dx * ahead - q.dy * aside) * g / 512, q.y + (q.dy * ahead + q.dx * aside) * g / 512, rx * g / 8, ry * g / 8, y, color);
			};
			const uint8_t down = 118;
			at(-6, 0, 104 + (q.swims ? (frame * 6 + i * 20) % 40 : 0), 92 + (q.swims ? (frame * 6 + i * 20) % 40 : 0), 62);		// The water it moves
			at(-6, 0, 92 + (q.swims ? (frame * 6 + i * 20) % 40 : 0), 80 + (q.swims ? (frame * 6 + i * 20) % 40 : 0), 42);
			if (q.dives == 2) {			// Only its tail
				at(0, 0, 40, 32, down - 8);
				at(-20, 0, 22, 18, down + 14);
				continue;
			}
			if (mother) {			// From above: a body like a drop, folded wings, a long neck, and a flat bill
				auto along = [&](const int8_t (*parts)[3], uint8_t many, int32_t aside, int32_t thinner, uint8_t color) {
					for (uint8_t k = 0; k < many; k++) {
						at(parts[k][0], aside * parts[k][1] / 64, parts[k][2] - thinner, parts[k][2] - thinner, color);
					}
				};
				static const int8_t body[10][3] = { { -124, 0, 7 }, { -116, 0, 13 }, { -104, 0, 22 }, { -88, 0, 34 }, { -68, 0, 45 }, { -46, 0, 52 }, { -22, 0, 55 }, { 0, 0, 51 }, { 18, 0, 42 }, { 32, 0, 32 } };
				static const int8_t wing[7][3] = { { -106, 14, 7 }, { -94, 21, 11 }, { -78, 28, 15 }, { -58, 32, 19 }, { -36, 33, 21 }, { -14, 31, 19 }, { 4, 26, 14 } };
				static const int8_t neck[4][3] = { { 40, 0, 26 }, { 52, 0, 18 }, { 63, 0, 17 }, { 76, 0, 26 } };
				static const int8_t bill[4][3] = { { 100, 0, 15 }, { 110, 0, 14 }, { 120, 0, 15 }, { 127, 0, 13 } };
				along(body, 10, 0, -4, 164);
				along(body, 10, 0, 0, 190);
				for (int32_t e = -1; e <= 1; e += 2) {
					along(wing, 7, e * 64, -3, 166);
					along(wing, 7, e * 64, 1, 182);
					along(wing, 5, e * 78, 7, 194);			// Its feathers, in rows
					for (int32_t k = 0; k < 4; k++) {
						at(-30 - k * 18, e * (38 - k * 4), 9, 4, 168);
					}
				}
				if (q.dives == 0) {
					along(neck, 4, 0, -3, 170);
					along(bill, 4, 0, 0, 146);
					along(bill, 4, 0, 5, 156);
					along(neck, 4, 0, 0, 199);
					at(82, 0, 24, 24, 199);
					at(88, 19, 6, 6, 0);
					at(88, -19, 6, 6, 0);
					at(114, 5, 2, 2, 140);
					at(114, -5, 2, 2, 140);
				}
				continue;
			}
			at(-46, 0, 28, 24, down - 10);
			at(-14, 0, 60, 52, down);
			at(-10, -8, 40, 32, 128);
			at(-16, 26, 34, 18, down - 10);
			at(-16, -26, 34, 18, down + 6);
			if (q.dives == 0) {
				at(74, 0, 22, 18, 150);
				at(48, 0, 40, 38, 126);
				at(56, 20, 7, 7, 0);
				at(56, -20, 7, 7, 0);
			}
		}
		c.put(y);
	}
}
