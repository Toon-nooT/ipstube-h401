#include "LiveCanvas.h"

/*
 * Live faces that are a small scene: a typist at a terminal, a cat on a shelf... Each one paints whole rows of
 * pixels, whatever is on them, and says nothing about what changed. The canvas finds that out: of each stretch
 * of 27 pixels it keeps a checksum, and only sends those that are different from last time.
 *
 * What a scene has to remember is in the memory of the particles, which it doesn't use. Most need nothing but
 * the digit, the one before it, and how many frames ago it changed.
 */

void LiveClock::setSceneColors() {
	if (style > UFO) {
		setMoreColors();
	}
	// Eight bright ones for what comes in many colours: 200 + 6 * n, from dark to light
	static const uint8_t bright[8][3] = { { 228, 52, 60 }, { 250, 146, 30 }, { 246, 208, 50 }, { 70, 190, 80 },
		{ 40, 170, 214 }, { 70, 96, 226 }, { 160, 80, 214 }, { 240, 96, 160 } };
	switch (style) {
		case TERMINAL: {	// The yellowish green of old phosphor
			static const Tone tones[] = { { 0, 0, 2, 0 }, { 32, 5, 32, 7 }, { 86, 26, 122, 24 }, { 150, 92, 232, 58 }, { 199, 214, 255, 156 } };
			mixTones(colors, tones);
			break;
		}
		case SANDGLASS: {	// The dark, glass, and sand from 64
			static const Tone tones[] = { { 0, 8, 9, 16 }, { 32, 34, 40, 58 }, { 48, 96, 116, 148 }, { 63, 214, 232, 246 }, { 64, 128, 82, 30 }, { 128, 255, 214, 128 } };
			mixTones(colors, tones);
			break;
		}
		case SHOAL: {	// Water from the bottom up, and what's white
			static const Tone tones[] = { { 0, 2, 12, 34 }, { 60, 6, 56, 108 }, { 120, 40, 150, 190 }, { 180, 200, 240, 246 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case BLACKHOLE: {	// Space, the hot disc from 40, and light from 140
			static const Tone tones[] = { { 0, 0, 0, 0 }, { 39, 14, 12, 44 }, { 40, 0, 0, 0 }, { 60, 74, 16, 4 }, { 95, 226, 88, 14 }, { 122, 255, 190, 84 }, { 139, 255, 246, 214 }, { 140, 60, 80, 190 }, { 180, 150, 190, 255 }, { 199, 250, 252, 255 } };
			mixTones(colors, tones);
			break;
		}
		case CAT: {	// Night, the moon from 60, the cat from 100, wood from 120, the digit from 150
			static const Tone tones[] = { { 0, 10, 14, 44 }, { 59, 52, 58, 118 }, { 60, 84, 82, 86 }, { 99, 186, 178, 154 }, { 100, 8, 7, 14 }, { 119, 48, 44, 66 },
				{ 120, 62, 34, 20 }, { 149, 176, 112, 64 }, { 150, 150, 60, 40 }, { 180, 255, 150, 90 }, { 199, 255, 232, 200 } };
			mixTones(colors, tones);
			break;
		}
		case ZEN: {	// Sand, stones from 128, moss from 180
			static const Tone tones[] = { { 0, 122, 108, 88 }, { 64, 208, 194, 166 }, { 127, 255, 248, 228 }, { 128, 22, 24, 28 }, { 179, 134, 142, 150 }, { 180, 44, 70, 30 }, { 199, 120, 160, 70 } };
			mixTones(colors, tones);
			break;
		}
		case PINART: {
			static const Tone tones[] = { { 0, 6, 7, 11 }, { 60, 40, 46, 62 }, { 130, 112, 128, 154 }, { 190, 208, 222, 238 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case SKYLINE: {	// The sky, walls from 60, lit windows from 100, others from 160
			static const Tone tones[] = { { 0, 8, 10, 32 }, { 40, 60, 38, 88 }, { 59, 150, 74, 96 }, { 60, 10, 12, 22 }, { 99, 44, 48, 70 }, { 100, 180, 110, 30 }, { 130, 255, 206, 96 }, { 159, 255, 246, 204 },
				{ 160, 14, 18, 32 }, { 180, 34, 52, 84 }, { 199, 90, 130, 160 } };
			mixTones(colors, tones);
			break;
		}
		case JELLY: {	// The room, and the plate from 60
			static const Tone tones[] = { { 0, 255, 240, 224 }, { 59, 246, 204, 188 }, { 60, 176, 150, 156 }, { 99, 255, 255, 255 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case UFO: {	// Night, the ground from 60, metal from 90, the beam from 130, the digit from 160
			static const Tone tones[] = { { 0, 4, 6, 24 }, { 59, 44, 34, 92 }, { 60, 10, 12, 18 }, { 89, 60, 50, 52 }, { 90, 34, 40, 54 }, { 129, 226, 236, 246 }, { 130, 40, 90, 70 }, { 159, 190, 255, 200 },
				{ 160, 120, 200, 90 }, { 180, 210, 255, 140 }, { 199, 255, 255, 230 } };
			mixTones(colors, tones);
			break;
		}
		case PAINT:
		case BLOCKFALL: {
			static const Tone tones[] = { { 0, 10, 11, 20 }, { 40, 34, 38, 58 }, { 100, 130, 140, 160 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		default:
			break;
	}
	for (uint8_t c = style == FAIR || style == FILMS || style == DIORAMA ? 8 : 0; c < 8; c++) {		// Those have all for themselves
		for (int16_t i = 0; i < 6; i++) {
			int16_t part[3];
			for (uint8_t k = 0; k < 3; k++) {
				int16_t v = bright[c][k];
				part[k] = i < 4 ? v * (13 + i * 5) / 28 : v + (255 - v) * (i - 3) * 2 / 5;
			}
			colors[200 + c * 6 + i] = (part[0] >> 3) << 11 | (part[1] >> 2) << 5 | part[2] >> 3;
		}
	}
}

// A digit of 5 x 7 dots, as the first terminals had
static const uint8_t dots[14][7] = {
	{ 0x0e, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0e }, { 0x04, 0x0c, 0x04, 0x04, 0x04, 0x04, 0x0e }, { 0x0e, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1f },
	{ 0x1f, 0x01, 0x02, 0x06, 0x01, 0x11, 0x0e }, { 0x02, 0x06, 0x0a, 0x12, 0x1f, 0x02, 0x02 }, { 0x1f, 0x10, 0x1e, 0x01, 0x01, 0x11, 0x0e },
	{ 0x06, 0x08, 0x10, 0x1e, 0x11, 0x11, 0x0e }, { 0x1f, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08 }, { 0x0e, 0x11, 0x11, 0x0e, 0x11, 0x11, 0x0e },
	{ 0x0e, 0x11, 0x11, 0x0f, 0x01, 0x02, 0x0c }, { 0x00, 0x04, 0x04, 0x00, 0x04, 0x04, 0x00 }, { 0x0e, 0x11, 0x11, 0x1f, 0x11, 0x11, 0x11 },
	{ 0x1e, 0x11, 0x11, 0x1e, 0x10, 0x10, 0x10 }, { 0x1f, 0x1f, 0x1f, 0x1f, 0x1f, 0x1f, 0x1f },
};
static const char BLOCK = 1;		// All of them
static uint8_t dotsOf(char glyph, int8_t row) {
	int8_t n = glyph >= '0' && glyph <= ':' ? glyph - '0' : glyph == 'a' ? 11 : glyph == 'p' ? 12 : glyph == BLOCK ? 13 : -1;
	return n < 0 || row < 0 || row > 6 ? 0 : dots[n][row];
}

// ---- A terminal: someone types the time, and corrects it from the right ----

struct Typist {
	char text[LiveClock::DISPLAYS];		// What's on the screen, and what's still glowing where it was
	char ghost[LiveClock::DISPLAYS];
	uint8_t glow[LiveClock::DISPLAYS];
	uint8_t typed, wait;
	uint8_t idle;
	uint8_t pause;		// A bar rolls down the screen now and then: where it is, and how fast it goes this time
	int16_t hum, rolls;
	uint8_t jolt, jolted;		// What's typed jumps aside for a moment, and on which display
};

static const uint8_t BAR = 54;

void LiveClock::stepTerminal() {
	Typist &t = *(Typist *)scratch();
	if (t.pause > 0) {
		t.pause--;
	} else {
		t.hum += t.rolls;
		if (t.rolls == 0 || t.hum > HEIGHT) {
			static const uint8_t paces[] = { 1, 2, 2, 3, 5, 8, 13, 20 };
			t.rolls = paces[random(sizeof(paces))];
			t.hum = -BAR;
			t.pause = random(130 - more(115));
		}
	}
	for (uint8_t &g : t.glow) {		// Slow phosphor. In few steps, as each sends the whole digit again
		g = frame & 3 ? g : g * 5 / 8;
	}
	t.jolt -= t.jolt > 0;
	t.idle += t.idle < 250 ? 1 : -200;
	if (t.wait > 0) {
		t.wait--;
		return;
	}
	uint8_t places[DISPLAYS], n = 0, right = 0;		// The displays that have a digit
	for (uint8_t d = 0; d < DISPLAYS; d++) {
		if (glyphs[d] != NONE) {
			places[n++] = d;
		}
	}
	while (right < t.typed && right < n && t.text[places[right]] == shapes[places[right]]) {
		right++;
	}
	if (t.typed > right) {		// Backspace
		uint8_t d = t.typed <= n ? places[t.typed - 1] : DISPLAYS - 1;
		t.ghost[d] = t.text[d];
		t.glow[d] = 200;
		t.text[d] = 0;
		t.typed--;
		t.jolt = 4;
		t.jolted = d;
		t.wait = 1 + (random(4) == 0);
		t.idle = 0;
		if (t.typed == right) {
			t.wait += 2 + random(3);		// Finds the key
		}
	} else if (t.typed < n) {
		uint8_t d = places[t.typed++];
		t.text[d] = shapes[d];
		t.jolt = 4;
		t.jolted = d;
		t.wait = 1 + random(4);
		t.idle = 0;
	}
}

void LiveClock::drawTerminal(Canvas &c) {
	const Typist &t = *(Typist *)scratch();
	uint8_t d = c.display, place = 0, last = 0;
	for (uint8_t i = 0; i < DISPLAYS; i++) {
		if (glyphs[i] != NONE) {
			place += i < d;
			last = i;
		}
	}
	char glyph = place < t.typed ? t.text[d] : 0, ghost = t.glow[d] > 12 ? t.ghost[d] : 0;
	bool blink = t.idle % 25 < 13;
	if (place == t.typed) {
		glyph = blink ? BLOCK : 0;		// The cursor is where the next one goes
	}
	bool waiting = d == last && t.typed > place && blink;

	const int16_t DOT_WIDE = 19, DOT_HIGH = 24, LEFT = 10, TOP = 36;
	// One dot is six lines of the beam high, with the dark of the glass between them
	static const uint8_t beam[4] = { 150, 255, 150, 18 };
	auto lit = [](uint8_t b, int16_t n) -> int32_t { return n >= 0 && n < 5 ? b >> (4 - n) & 1 : 0; };
	uint8_t look = c.look((uint8_t)glyph | (uint8_t)ghost << 8 | (ghost ? t.glow[d] : 0) << 16 | waiting << 24 | (t.jolt > 0 && t.jolted == d) << 25);
	c.moves(t.hum * 8, (t.hum + BAR) * 8);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, look, c.moved(y))) {
			continue;
		}
		int16_t row = y < TOP ? -1 : (y - TOP) / DOT_HIGH, in = y < TOP ? 0 : (y - TOP) % DOT_HIGH;
		uint8_t bits = dotsOf(glyph, row), old = dotsOf(ghost, row);
		int32_t line = beam[y & 3];
		int16_t behind = t.hum + BAR - y;		// The bar: a bright line, and the dark that follows it
		bool bar = behind >= 0 && behind < BAR, front = bar && behind < 5;
		if (front) {
			line = least(line * 3 / 2 + 40, 255);
		} else if (bar) {
			line = line * (9 + behind * 7 / BAR) / 16;
		}
		// Light around the dots: how many are lit nearby
		int16_t near = in < DOT_HIGH / 2 ? row - 1 : row + 1, weight = size(in - DOT_HIGH / 2);
		uint8_t beside = dotsOf(glyph, near);
		// The glass is round: narrower at the top and the bottom, and its corners are dark
		int32_t up = size(y * 2 - 239), bend = 256 + up * up / 1800;
		int32_t corner = up > 196 ? (up - 196) * (up - 196) / 84 : 0;
		int16_t side = t.jolt > 0 && t.jolted == d ? 2 : 0;
		side += bar ? wave((uint8_t)(y * 9 + frame * 31)) * more(7) / 256 : 0;		// It tears
		for (int16_t x = 0; x < WIDTH; x++) {
			int32_t off = size(x * 2 - 134), edge = 67 - off / 2 - corner;
			if (edge <= 0) {
				c.pixels[x] = 0;
				continue;
			}
			int16_t at = 67 + ((x - 67) * bend >> 8) - side - LEFT;
			int16_t column = at < 0 ? -1 : at / DOT_WIDE, part = at < 0 ? 0 : at % DOT_WIDE;
			int32_t here = lit(bits, column), left = lit(bits, column - 1), right = lit(bits, column + 1);
			int32_t v = 20 - up / 20 - off / 16 + (front ? 34 : 0);
			v += lit(beside, column) * weight * 3;
			if (here) {		// The beam takes a while to come on, and dips between two dots
				v += part < 3 && !left ? 70 + part * 45 : part == 0 || part == DOT_WIDE - 1 ? 165 : 205;
			} else {		// And to go off
				v += left ? 110 * (DOT_WIDE - part) * (DOT_WIDE - part) / (DOT_WIDE * DOT_WIDE) : 0;
				v += right && part > 11 ? (part - 11) * 7 : 0;
				v += lit(old, column) * t.glow[d] * 5 / 8;
			}
			if (waiting && x > 113 && x < 130 && y >= TOP && y < TOP + 7 * DOT_HIGH) {
				v += 200;
			}
			v = within(v, 0, 240) * line >> 8;
			v = edge < 8 ? v * edge / 8 : v;
			c.pixels[x] = colors[v > 199 ? 199 : v];
		}
		c.put(y);
	}
}

// ---- Digits of glass with sand in them ----

void LiveClock::drawSandglass(Canvas &c) {
	uint8_t d = c.display;
	int32_t change = gently(ages[d], 13);
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 112, 272, 262);
	from.trace(flipFrom[d], 67, 112, 272, 262);
	if (from.n && pen.n) {
		for (uint8_t i = 0; i < pen.n; i++) {
			pen.x[i] = from.x[i] + (pen.x[i] - from.x[i]) * change / 256;
			pen.y[i] = from.y[i] + (pen.y[i] - from.y[i]) * change / 256;
		}
	}
	// Full after a change, and the last of it gone at the next one, if that takes as long as the last time
	int32_t gone = change < 256 ? 256 - change : within((int32_t)(since[d] - 13) * 256 / most(lives[d] - 15, 1), 0, 256);
	int32_t top = HEIGHT * 8, bottom = 0;
	for (uint8_t i = 0; i < pen.n; i++) {
		top = least(top, pen.y[i]);
		bottom = most(bottom, pen.y[i]);
	}
	int32_t level = top - 110 + (bottom - top + 200) * gone / 256;
	uint8_t foot = pen.foot();
	int16_t spoutX = pen.n ? pen.x[foot] : 0, spoutY = pen.n ? pen.y[foot] / 8 + 12 : HEIGHT;
	int16_t heap = 4 + gone * 17 / 256, stream = 1 + more(3);
	Pen &inner = pens[2] = pen, &shine = pens[3] = pen;
	pen.thick(112);
	inner.thick(82);
	shine.thick(13);
	Cover glass;

	uint8_t look = c.look((uint8_t)shapes[d]);
	for (int16_t y = 0; y < HEIGHT; y++) {
		// Only the top of the sand moves, and what falls out
		int32_t under = y * 8 - level;
		bool busy = change < 256 || (pen.n && ((under > -8 && under < 104) || y > spoutY - 3 || y > HEIGHT - 26));
		if (c.same(y, busy ? 0 : look * 2 + (under > 0), change < 256)) {
			continue;
		}
		c.fill(y < 200 ? 2 + y / 25 : 10 + (y - 200) / 5);
		glass.clear();
		c.cover.clear();
		pen.row(y, glass);
		inner.row(y, c.cover);
		for (int16_t x = glass.low; x < glass.high; x++) {
			if (!glass.at[x]) {
				continue;
			}
			uint8_t in = c.cover.at[x];
			// The sand sinks most in the middle
			int32_t surface = level + 40 - least(size(x - 67), 40), deep = y * 8 - surface;
			uint16_t inside = colors[24];
			if (deep > 0) {
				uint32_t grain = chance(x, y + (deep < 56 ? frame / 2 : 0));
				int32_t shade = 80 + (int32_t)(grain % 34) - (x - 67) / 4 + (deep < 24 ? 22 : 0);
				inside = colors[within(shade, 64, 128)];
			}
			// Light on the edge of the glass, more from the left
			uint16_t rim = colors[within(54 + (67 - x) / 6 + (120 - y) / 24, 44, 63)];
			uint16_t v = in == 255 ? inside : blend(rim, inside, in >> 5);
			c.pixels[x] = glass.at[x] == 255 ? v : blend(c.pixels[x], v, glass.at[x] >> 5);
		}
		c.cover.clear();		// A window in it, all along the stroke
		shine.row(y, c.cover, -60, -38);
		c.paint(63, 3);
		if (pen.n && y >= spoutY - 1 && y < spoutY + 7) {		// The glass ends in a spout
			int32_t half = 44 - (y - spoutY) * 3;
			c.span(spoutX - half, spoutX + half, 58);
			c.span(spoutX - half + 12, spoutX + half - 12, 24);
		}
		// It runs out at the bottom, onto a heap
		int16_t up = HEIGHT - 3 - y;
		if (pen.n && y > spoutY - 3 && up >= 0 && gone < 256) {
			for (int8_t i = -stream; i <= stream; i++) {
				if (chance((y - frame * 7) & 0xffff, i + 5) % 5 < 3) {
					c.dot(spoutX / 8 + i, 96 + chance(y, i + 9) % 30);
				}
			}
		}
		if (up >= 0 && up < heap) {
			int32_t half = (heap - up) * 3 * 8;
			for (int16_t x = most((spoutX - half) / 8, 0); x < least((spoutX + half) / 8, WIDTH); x++) {
				c.dot(x, 74 + chance(x, y) % 38);
			}
		}
		c.put(y);
	}
}

// ---- A shoal of fish ----

static const uint8_t FISH = 80, FEW = 46;		// At most, and at least

void LiveClock::stepShoal(uint8_t d) {
	const uint8_t (*points)[2] = pointsOf(shapes[d]);
	for (uint8_t i = 0; i < FEW + more(FISH - FEW); i++) {
		Particle &p = particles[d][i];
		p.phase += 9 + (p.pace & 7);
		int32_t tx, ty;
		if (points == nullptr) {
			tx = (int32_t)((i * 37 + frame) % 170 - 20) * UNIT;
			ty = (60 + i * 53 % 150) * UNIT;
		} else {
			// To and fro along the strokes, all in the same stream
			uint16_t along = (uint16_t)(p.at + frame * 34);
			uint32_t at = (along < 32768 ? along * 2 : (65535 - along) * 2) * (uint32_t)(POINTS - 1);
			uint8_t n = at >> 16;
			int32_t part = (at & 0xffff) >> 8;
			int16_t dx = points[n + 1][0] - points[n][0], dy = points[n + 1][1] - points[n][1];
			if (size(dx) + size(dy) > 14) {
				dx = dy = 0;
			}
			tx = points[n][0] * UNIT + dx * part * UNIT / 256 + wave(p.phase) / 6 + ((i % 3) - 1) * 110;
			ty = points[n][1] * UNIT + dy * part * UNIT / 256 + wave(p.phase + 64) / 6 + ((i / 3 % 3) - 1) * 100;
		}
		int32_t pull = ages[d] < 4 ? 0 : ages[d] < 14 ? 5 : 4;
		p.vx = (p.vx * 10 + (tx - p.x) * pull) / 16;
		p.vy = (p.vy * 10 + (ty - p.y) * pull) / 16;
		p.x += p.vx;
		p.y += p.vy;
	}
}

HOT_ONE void LiveClock::drawShoal(Canvas &c) {
	uint8_t d = c.display;
	const Particle *fish = particles[d];
	const uint8_t many = FEW + more(FISH - FEW);
	uint8_t bubble = d * 31, busy[HEIGHT / 8 + 1] = {};		// The rows with something in them
	auto mark = [&](int32_t from, int32_t to) {
		for (int32_t y = most(from, 0); y <= to && y < HEIGHT; y++) {
			busy[y >> 3] |= 1 << (y & 7);
		}
	};
	for (uint8_t i = 0; i < many; i++) {
		mark((fish[i].y / 4 - 70) >> 3, (fish[i].y / 4 + 65) >> 3);
	}
	int16_t bubbleY[5], bubbleX[5];
	for (uint8_t i = 0; i < 5; i++) {
		bubbleY[i] = HEIGHT + 10 - (frame * (2 + i % 3) / 2 + i * 57 + bubble) % (HEIGHT + 20);
		bubbleX[i] = 12 + (i * 47 + bubble) % 110 + wave((uint8_t)(bubbleY[i] * 3)) / 64;
		mark(bubbleY[i] - 4, bubbleY[i] + 4);
	}
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, busy[y >> 3] >> (y & 7) & 1 ? 0 : 255)) {
			continue;
		}
		// Deep below, with light from above in slanting shafts
		int32_t depth = (100 - y * 92 / HEIGHT) * 60 / 100, bright = (HEIGHT - y) * 65536 / 4600 + 1;
		int32_t grain[2] = { (int32_t)(chance(0, y & 1) & 1), (int32_t)(chance(1, y & 1) & 1) };
		uint8_t wide = d * WIDTH * 2 + y, narrow = d * WIDTH * 5 + y * 2 + 40;
		for (int16_t x = 0; x < WIDTH; x++, wide += 2, narrow += 5) {
			int32_t shaft = wave(wide) + wave(narrow) / 2;
			c.pixels[x] = colors[least(depth + (shaft > 0 ? shaft * bright >> 16 : 0) + grain[x & 1], 119)];
		}
		for (uint8_t i = 0; i < 5; i++) {
			if (size(y - bubbleY[i]) < 4) {
				c.disc(bubbleX[i] * 8, bubbleY[i] * 8, 16 + i * 3, y, 126);
				c.disc(bubbleX[i] * 8 - 5, bubbleY[i] * 8 - 5, 7, y, 180);
			}
		}
		for (uint8_t i = 0; i < many; i++) {
			int32_t fx = fish[i].x / 4, fy = fish[i].y / 4, dy = y * 8 + 4 - fy;
			if (size(dy) > 65) {
				continue;
			}
			// It points where it goes; its tail beats
			int32_t speed = most(size(fish[i].vx), 1), slope = within((int32_t)fish[i].vy * 128 / (speed + 20), -150, 150);
			int32_t way = fish[i].vx < 0 ? -1 : 1, beat = wave(fish[i].phase * 5) / 24;
			uint8_t hue = i % 5 == 0 ? 2 : i % 7 == 0 ? 0 : 1;
			for (int32_t back = 48; back >= 0; back -= 48) {		// The tail, then the body
				int32_t cx = fx - way * back * 5 / 4, cy = fy - (back * slope / 128) + (back ? beat : 0), ry = back ? 22 : 34, rx = back ? 26 : 65;
				int32_t at = y * 8 + 4 - cy, tilt = at * slope * way / 200;
				if (size(at) < ry) {
					int32_t half = rx * rootOf(ry * ry - at * at) / ry;
					if (back) {
						half = rx * size(at) / ry / 2 + 5;
					}
					c.span(cx + tilt - half, cx + tilt + half, brightOf(hue, back ? 2 : at < -7 ? 4 : at < 12 ? 3 : 1));
					if (!back && i % 3 == 1) {
						c.span(cx + tilt + way * 5 - 8, cx + tilt + way * 5 + 8, 199);		// A white band
					}
					if (!back && at > -16 && at < 0) {
						c.span(cx + tilt + way * 36 - 6, cx + tilt + way * 36 + 6, 0);
					}
				}
			}
		}
		c.put(y);
	}
}

// ---- A black hole that swallows the digit and lets go of the next one ----

// Its light bends: the far side of the disc around it shows above and below it. That's worked out once, for all displays:
// how bright each cell of 2 x 2 pixels is, and where it is in the two patterns that go round.
void LiveClock::mapHole() {
	uint8_t *bright = wireOf(0), *one = wireOf(1), *two = wireOf(2);
	const int32_t R = 30 * 8, IN = 40 * 8, OUT = 104 * 8;
	auto turnOf = [](int32_t x, int32_t y) -> uint8_t {		// 256 is all the way round
		int32_t a = size(x), b = size(y), turn = a > b ? b * 32 / most(a, 1) : 64 - a * 32 / most(b, 1);
		turn = x < 0 ? 128 - turn : turn;
		return y < 0 ? -turn : turn;
	};
	for (int16_t i = 0; i < WIRE_CELLS; i++) {
		int32_t px = (i % WIRE_COLUMNS * 2 + 1 - 67) * 8, py = (i / WIRE_COLUMNS * 2 + 1 - 120) * 8;
		int32_t x = (px * 249 + py * 60) / 256, y = (py * 249 - px * 60) / 256, r = rootOf(x * x + y * y);		// Tilted
		int32_t flat = y * 5, far = rootOf(x * x + flat * flat);
		int32_t v = 0, k = 0;
		uint8_t turn = 0;
		if (far > IN && far < OUT && (y > 0 || r > R)) {		// The disc itself, seen almost from the side
			int32_t out = (OUT - far) * 256 / (OUT - IN);
			v = out * 116 / 256 + most(out - 200, 0) / 2;
			turn = turnOf(x, flat);
			k = far / 5;
		}
		if (r > R - 24) {		// And its far side, high over the hole and a little under it
			int32_t wide = 6 * 8 + 11 * 8 * (r - y) / r, out = (R + 14 + wide - r) * 256 / wide;
			int32_t arc = r < R + 14 ? 0 : most(out, 0) * 108 / 256;
			if (r < R + 14) {
				arc = 118;		// Light that went all the way round
			}
			if (arc > v) {
				v = arc;
				turn = turnOf(x, y);
				k = r / 4;
			}
		}
		// What comes towards us is brighter. The disc is made of rings.
		v = v * (256 - x * 120 / (r + 1)) / 256;
		v = v * (226 + (int32_t)(chance(k / 2, 5) & 63)) / 256;
		bright[i] = within(v, 0, 99);
		one[i] = turn * 2 + k * 3;
		two[i] = turn * 3 - k * 2;
	}
	masked[0] = true;
}

HOT_ONE void LiveClock::drawBlackhole(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t IN = 9, OUT = 18, LIVES = 44, MOST = 64;
	const int32_t CX = 67 * 8, CY = 120 * 8;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	bool in = t < IN && pointsOf(flipFrom[d]) != nullptr;
	pen.trace(in ? flipFrom[d] : shapes[d], 67, 120, 266, 274);
	int32_t left = in ? 256 - gently(t, IN) : gently(t < IN ? 0 : t - IN, OUT - IN);		// How much of it is out
	auto fall = [&](int32_t &x, int32_t &y, int32_t much, int32_t turn) {		// Round the hole and in
		int32_t dx = x - CX, dy = y - CY, s = wave((uint8_t)turn), k = wave((uint8_t)(turn + 64));
		x = CX + (dx * k - dy * s) / 256 * much / 256;
		y = CY + (dx * s + dy * k) / 256 * much / 256;
	};
	for (uint8_t i = 0; i < pen.n; i++) {
		int32_t x = pen.x[i], y = pen.y[i], r = (size(x - CX) + size(y - CY)) / 16, gone = 256 - left;
		if (left < 256) {		// The nearest first, so it's drawn out into a thread
			int32_t much = within(left * 2 - most(110 - r, 0) * gone / 128, 0, 256);
			fall(x, y, much * much / 256, gone * (220 - least(r, 120)) / 256 * (in ? 1 : -1));
		} else {		// It pulls all the time
			int32_t pull = (wave((uint8_t)(frame * 2 - r * 2)) + 256) * (4 + more(20)) / 512;
			fall(x, y, 256 - pull, pull / 2);
		}
		pen.x[i] = x;
		pen.y[i] = y;
	}
	pen.thick(24 + 78 * left / 256);
	Pen &glow = pens[1] = pen, &core = pens[2] = pen;
	glow.thick(14 + 66 * left / 256);
	core.thick(8 + 52 * left / 256);

	// What comes off the digit and falls in
	struct Speck { int16_t x, y; uint8_t r, shade; } *specks = (Speck *)(pens + 3);
	uint8_t many = pen.n && left > 128 ? 26 + more(MOST - 26) : 0;
	for (uint8_t i = 0; i < many; i++) {
		uint16_t clock = frame + i * 13;
		uint32_t s = chance(i + d * 70, clock / LIVES);
		int32_t age = clock % LIVES * 256 / LIVES, x = pen.x[s % POINTS] + (int32_t)(s >> 8 & 31) - 16, y = pen.y[s % POINTS] + (int32_t)(s >> 13 & 31) - 16;
		fall(x, y, 256 - age * age / 290, age * age / 480);
		bool gone = (x - CX) * (x - CX) + (y - CY) * (y - CY) < 236 * 236;
		specks[i] = { (int16_t)x, (int16_t)y, (uint8_t)(gone ? 0 : 7 + (s >> 18 & 3) * 2), (uint8_t)(age < 90 ? 190 : age < 170 ? 138 : 122) };
	}
	int32_t flare = t < IN ? t * 9 : t < OUT + 12 ? (OUT + 12 - t) * 4 : 0;		// The disc is fed
	int32_t shock = in || t < IN || t >= IN + 9 || flipFrom[d] == NONE ? 0 : (t - IN + 1) * 17 * 8;		// And a ring of light goes out
	uint8_t one = frame * 4, two = frame * 7;
	const uint8_t *bright = wireOf(0), *first = wireOf(1), *second = wireOf(2);
	uint8_t *lights = (uint8_t *)(specks + MOST);
	static_assert(SCRATCH >= 3 * sizeof(Pen) + MOST * sizeof(Speck) + WIDTH, "Scenes need more memory");

	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, 0)) {
			continue;
		}
		c.fill(size(120 - y) / 9);
		uint32_t s = chance(y, d + 7);
		if (s % 7 == 0) {
			c.dot(s / 256 % WIDTH, within(156 + wave((uint8_t)(frame * (1 + s % 3) + y * 40)) / 8, 140, 190), 5);
		}
		int32_t dy = y * 8 + 4 - CY;
		if (shock && size(dy) < shock) {
			int32_t far = rootOf(shock * shock - dy * dy), near = size(dy) < shock - 28 ? rootOf((shock - 28) * (shock - 28) - dy * dy) : 0;
			c.cover.clear();
			c.cover.run(CX - far, CX - near);
			c.cover.run(CX + near, CX + far);
			c.paint(186, most(6 - (t - IN) * 5 / 8, 1));
		}
		// The disc
		awayRow(bright, y, lights);
		const uint8_t *a = first + (y >> 1) * WIRE_COLUMNS, *b = second + (y >> 1) * WIRE_COLUMNS;
		for (int16_t x = 0; x < WIDTH; x++) {
			int32_t v = lights[x];
			if (v < 3) {
				continue;
			}
			uint8_t i = x >> 1;
			v = v * (206 + wave((uint8_t)(a[i] - one)) / 5 + wave((uint8_t)(b[i] - two)) / 7 + flare) >> 8;
			c.pixels[x] = colors[40 + within(v, 0, 99)];
		}
		c.disc(CX, CY, 30 * 8, y, 0);
		for (uint8_t i = 0; i < many; i++) {
			if (size(specks[i].y - y * 8 - 4) < specks[i].r) {
				c.disc(specks[i].x, specks[i].y, specks[i].r, y, specks[i].shade);
			}
		}
		c.cover.clear();		// A dark edge keeps it apart from the disc
		pen.row(y, c.cover);
		c.paint(0, 5);
		c.cover.clear();
		glow.row(y, c.cover);
		c.paint(164);
		c.cover.clear();
		core.row(y, c.cover);
		c.paint(198);
		c.put(y);
	}
}

// ---- A cat that can't leave things on a shelf ----

// Its seas: where, how wide and high, and which colour. And its craters: where, and how wide.
static const uint8_t moon[][5] = { { 84, 44, 16, 12, 79 }, { 92, 38, 13, 9, 77 }, { 78, 60, 13, 15, 80 }, { 87, 72, 15, 9, 78 }, { 112, 50, 11, 9, 81 }, { 119, 60, 8, 10, 80 }, { 103, 58, 7, 5, 84 }, { 84, 47, 8, 6, 74 } };
static const uint8_t craters[][3] = { { 101, 82, 11 }, { 112, 74, 7 }, { 97, 65, 6 }, { 108, 33, 8 }, { 74, 46, 5 }, { 120, 77, 5 }, { 91, 88, 6 }, { 101, 47, 5 }, { 128, 52, 6 }, { 69, 68, 6 }, { 116, 38, 5 }, { 88, 57, 4 }, { 110, 86, 5 } };

void LiveClock::drawCat(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const int16_t SHELF = 208;
	bool old = t < 9 && pointsOf(flipFrom[d]) != nullptr;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &next = pens[1];
	pen.trace(flipFrom[d], 46, 142, 184, 206);
	next.trace(shapes[d], 46, 142, 184, 206);
	if (old && t > 2) {		// Off it goes, turning over
		int32_t k = t - 2, turn = k * 9, s = wave((uint8_t)-turn), co = wave((uint8_t)(64 - turn));
		for (uint8_t i = 0; i < pen.n; i++) {
			int32_t x = pen.x[i] - 46 * 8, y = pen.y[i] - 142 * 8;
			pen.x[i] = 46 * 8 + (x * co - y * s) / 256 - k * 50;
			pen.y[i] = 142 * 8 + (x * s + y * co) / 256 + k * k * 44 - k * 40;
		}
	}
	// The next one falls down, and bounces a little
	int32_t fall = t < 6 ? 2000 : t < 12 ? (12 - t) * (12 - t) * 44 : t < 18 ? (t - 12) * (18 - t) * 7 : 0;
	Pen &light = pens[2] = pen, &nextLight = pens[3] = next;
	pen.thick(76);
	next.thick(76);
	int32_t lash = 130 - more(75);		// Its tail
	light.thick(52);
	nextLight.thick(52);
	int32_t paw = t < 3 ? t * 128 : t < 7 ? (7 - t) * 64 : 0;		// 0 to 256: how far it reaches
	int32_t nudge = 0;
	if (clarity > 0 && t > 24) {		// It can't leave the new one alone either
		int32_t pat = (frame + d * 61) % (420 - more(340));
		paw = pat < 5 ? pat * 34 : pat < 10 ? (10 - pat) * 34 : 0;
		nudge = -most(paw - 100, 0) / 3;
	}
	bool shut = (frame + d * 37) % (90 - more(50)) < 4 && t > 18;
	int32_t look = t < 9 ? -2 : wave((uint8_t)(frame / 2 + d * 60)) / (90 - more(35));
	int32_t head = 107 * 8 - paw / 12, breath = wave((uint8_t)(frame * 2 + d * 50)) / 100;

	bool settled = !old && t > 18 && paw == 0;
	uint8_t face = 128 | shut << 6 | ((look + 8) & 15) << 2 | (breath + 2);		// How it sits there
	static_assert(256 / 100 == 2, "breath is -2 to 2");
	bool stirs = things[d][0] != face || things[d][1] != (uint8_t)(breath + 9);
	things[d][0] = face;
	things[d][1] = breath + 9;
	uint8_t still_ = c.look((uint8_t)shapes[d]);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, settled && (y < 197 || y > 235) ? still_ : 0, stirs && y > 90 && y < 212)) {
			continue;
		}
		c.fill(58 - y * 56 / HEIGHT * 100 / 150);
		if (y < 102) {		// A dim moon, with seas and craters
			c.disc(98 * 8, 58 * 8, 42 * 8, y, 82);
			c.disc(98 * 8, 58 * 8, 41 * 8, y, 93);
			for (const uint8_t (&m)[5] : moon) {
				c.oval(m[0] * 8, m[1] * 8, m[2] * 8, m[3] * 8, y, m[4]);
			}
			for (const uint8_t (&k)[3] : craters) {		// Light falls on the far wall
				c.disc(k[0] * 8 + 5, k[1] * 8 + 5, k[2] * 4 + 3, y, 99);
				c.disc(k[0] * 8, k[1] * 8, k[2] * 4, y, 72);
				c.disc(k[0] * 8 + 4, k[1] * 8 + 4, k[2] * 4 - 7, y, 82);
			}
		}
		if (y >= SHELF) {
			for (int16_t x = 0; x < WIDTH; x++) {
				c.pixels[x] = colors[y < SHELF + 3 ? 146 : 124 + (chance((x + d * WIDTH) / 40, y / 3) % 12) + (y > SHELF + 14 ? -4 : 6)];
			}
		}

		// The cat: its tail over the edge, body, head with ears, and the paw in front
		int16_t tail = y - 196;
		if (tail > 0 && tail < 40) {
			int32_t x = 124 * 8 + wave((uint8_t)(tail * 4 + frame * 3)) * tail / lash;
			c.span(x - 34 + tail / 4, x + 34 - tail / 4, 104);
		}
		c.oval(109 * 8, 176 * 8, 28 * 8, 46 * 8 + breath, y < SHELF + 1 ? y : -100, 103);
		c.disc(head, 122 * 8 + breath, 21 * 8, y, 105);
		for (int8_t side = -1; side < 2; side += 2) {
			int16_t up = 116 - y;
			if (up > 0 && up < 24) {
				int32_t x = head + side * (13 * 8 + up * 3), half = (24 - up) * 4;
				c.span(x - half, x + half, 105);
				if (up < 17) {
					c.span(x - half / 2, x + half / 2, 116);
				}
			}
			int32_t ex = head + side * 9 * 8 - 10, ey = 121 * 8 + breath;
			if (shut) {
				c.oval(ex, ey, 34, 6, y, 118);
			} else {
				c.oval(ex, ey, 36, 40, y, brightOf(2, 4));
				c.oval(ex + look * 5, ey, t < 9 ? 20 : 10, 34, y, 100);
				c.disc(ex + look * 5 - 6, ey - 14, 7, y, 98);
			}
		}
		c.oval(head - 8, 132 * 8 + breath, 14, 9, y, brightOf(7, 3));

		c.cover.clear();
		if (old) {
			pen.row(y, c.cover);
			c.paint(158);
			c.cover.clear();
			light.row(y, c.cover, -10, -12);
			c.paint(186);
		}
		if (t >= 6 || !old) {
			c.cover.clear();
			next.row(y, c.cover, nudge, old || t < 18 ? -fall : 0);
			c.paint(158);
			c.cover.clear();
			nextLight.row(y, c.cover, nudge - 10, -12 - (old || t < 18 ? fall : 0));
			c.paint(186);
		}
		if (paw > 0) {
			int32_t reach = 98 * 8 - paw * 40 / 32;		// A leg from its shoulder, with toes
			for (uint8_t i = 0; i <= 10; i++) {
				int32_t lx = 106 * 8 + (reach - 106 * 8) * i / 10, ly = 170 * 8 - i * 16;
				c.disc(lx, ly, i == 10 ? 76 : 58, y, 107);
			}
			for (int8_t i = -1; i < 2; i++) {
				c.oval(reach - 58, 150 * 8 + i * 40 + 8, 22, 9, y, 119);
			}
		}
		c.put(y);
	}
}

// ---- A garden of raked sand ----

void LiveClock::drawZen(Canvas &c) {
	uint8_t d = c.display, t = ages[d], all = takes(d, 75);
	const int16_t RAKE = 9;		// Half as wide as it's drawn
	// It goes from left to right. What it has passed is the new digit, and before it is still the old one: so is the map.
	int16_t front = t < all ? (t + 1) * (WIDTH + 2 * RAKE) / all - RAKE : WIDTH + 2 * RAKE;
	uint8_t &bent = things[d][0], &was = things[d][1], columns = within((front + 1) / 2, 0, WIRE_COLUMNS);
	if (!masked[d]) {
		bendWire(d, flipFrom[d]);
		bent = 0;
	}
	if (columns > bent) {
		bendWire(d, shapes[d], bent, columns);
		bent = columns;
	}
	const uint8_t *wire = wireOf(d);
	Canvas::Snowfall &petals = *(Canvas::Snowfall *)c.scratch();
	c.snowfall(petals, more(16));
	bool rakes = c.all || was != (uint8_t)(front + RAKE);
	int16_t left = least(front, was - RAKE) - RAKE, right = most(front, was - RAKE) + RAKE;
	was = front + RAKE;
	for (int16_t y = 0; y < HEIGHT; y++) {
		bool petal = c.same(y, petals.in(y) ? 0 : 255) == false, handle = y > 82 && y < 130;
		if (!rakes && !petal) {
			continue;
		}
		uint8_t pieces = 0;		// Only where the rake is something changes, and to the right of it where its handle is
		for (uint8_t p = 0; p < Canvas::PIECES; p++) {
			pieces |= (petal || (p * Canvas::PIECE <= (handle ? WIDTH : right) && (p + 1) * Canvas::PIECE >= left)) << p;
		}
		int16_t r = y >> 1, above = r > 0 ? -WIRE_COLUMNS : 0, below = r + 1 < WIRE_ROWS ? WIRE_COLUMNS : 0;
		for (int16_t x = 0; x < WIDTH; x++) {
			if (!(pieces >> (x / Canvas::PIECE) & 1)) {
				x += Canvas::PIECE - 1;
				continue;
			}
			int32_t at = r * WIRE_COLUMNS + (x >> 1), grain = (int32_t)(chance(x + d * WIDTH, y) % 11) - 5;
			int16_t before = x > 1 ? -1 : 0, after = x < WIDTH - 2 ? 1 : 0;
			int32_t beside = x & 1 ? after : 0, under = y & 1 ? below : 0;
			int32_t away = (wire[at] + wire[at + beside] + wire[at + under] + wire[at + beside + under]) >> 2;
			int32_t shade;
			if (away < 24) {		// Dark pebbles where the digit is
				uint32_t stone = chance((x + (y / 6 & 1) * 4) / 8 + d * 50, y / 6);
				int32_t px = (x + (y / 6 & 1) * 4) % 8 - 4, py = y % 6 - 3;
				shade = 140 + (int32_t)(stone % 14) - (px + py * 2) * 3 - (away > 18 ? 8 : 0) - (px == 3 || py == 2 ? 10 : 0);
				c.pixels[x] = colors[within(shade, 128, 176)];
				continue;
			}
			// Ridges all around it, seen by how they slope to the light, and straight ones further off
			int32_t phase, slope;
			if (away < 104) {
				phase = away * 10;
				slope = (wire[at + after] - wire[at + before]) + (wire[at + below] - wire[at + above]);
				slope = within(slope * 5, -90, 90);
			} else {
				phase = y * 40 + wave((uint8_t)((x + d * WIDTH) / 2)) / 12;
				slope = 80;
			}
			shade = 66 + wave((uint8_t)phase) * slope / 520 + grain;
			if (away < 32) {
				shade -= 24;
			}
			c.pixels[x] = colors[within(shade, 0, 127)];
		}
		// Stones with moss, on some of them
		if (d % 2 == 0) {
			int32_t sx = (d == 2 ? 118 : 16) * 8, sy = (d == 0 ? 216 : 24) * 8;
			c.oval(sx + 14, sy + 22, 15 * 8, 11 * 8, y, 20);
			c.oval(sx, sy, 14 * 8, 11 * 8, y, 146);
			c.oval(sx - 18, sy - 20, 9 * 8, 6 * 8, y, 164);
			c.oval(sx + 20, sy + 34, 9 * 8, 5 * 8, y, 188);
		}
		if (front < WIDTH + RAKE) {		// The rake: teeth, the bar they're in, and the handle it's pulled by
			int32_t bar = front * 8;
			if (y > 3 && y < 236) {
				if (y % 7 < 2) {
					c.span(bar - 60, bar - 10, 134);
				}
				c.span(bar - 10, bar + 34, 20);
				c.span(bar - 14, bar + 18, 156);
				c.span(bar - 8, bar + 2, 172);
			}
			c.cover.clear();
			c.line(bar + 20, 125 * 8, bar + 1400, 93 * 8, 20, y);
			c.paint(20, 5);
			c.cover.clear();
			c.line(bar, 120 * 8, bar + 1400, 88 * 8, 20, y);
			c.paint(160);
			c.cover.clear();
			c.line(bar, 119 * 8, bar + 1400, 87 * 8, 7, y);
			c.paint(174);
		}
		c.snow(petals, y, brightOf(7, 4));
		c.put(y, pieces);
	}
}

// ---- Pins that stand out ----

static const uint8_t PIN_COLUMNS = 14, PIN_ROWS = 25, PIN = 10;

void LiveClock::stepPins(uint8_t d) {
	uint8_t *high = (uint8_t *)scratch() + d * PIN_COLUMNS * PIN_ROWS;
	const uint8_t (*points)[2] = pointsOf(shapes[d]);
	uint16_t *in = (uint16_t *)scratch() + DISPLAYS * PIN_COLUMNS * PIN_ROWS / 2 + d * PIN_ROWS;		// The pins of the digit
	for (uint8_t row = 0; row < PIN_ROWS && ages[d] < 16; row++) {
		uint16_t bits = 0;
		for (uint8_t column = 0; column < PIN_COLUMNS; column++) {
			int16_t x = column * PIN + (row & 1 ? 5 : 0), y = row * PIN;
			for (uint8_t p = 0; points != nullptr && p < POINTS; p++) {
				int32_t dx = points[p][0] - x, dy = points[p][1] - y;
				if (dx * dx + dy * dy < 74) {
					bits |= 1 << column;
					break;
				}
			}
		}
		in[row] = bits;
	}
	for (uint8_t row = 0; row < PIN_ROWS; row++) {
		for (uint8_t column = 0; column < PIN_COLUMNS; column++, high++) {
			int16_t x = column * PIN + (row & 1 ? 5 : 0), y = row * PIN;
			int32_t to = 34 + wave((uint8_t)(x + d * WIDTH + y - frame * 2)) * (110 + more(260)) / 1500;
			to = within(to, 6, 120);
			// A wave from the middle lifts them all, and leaves them as they have to be
			int32_t ring = (size(x - 67) + size(y - 120)) / 12 - ages[d] * 2;
			if (ages[d] < 13 && size(ring) < 3) {
				to = 150;
			} else if (ring < 0 || ages[d] > 12) {
				to = in[row] >> column & 1 ? 236 : to;
			} else {
				to = *high;
			}
			uint8_t was = *high;
			*high += (to - *high) / 2;
			rowsChanged[d] |= (uint32_t)(was / 8 != *high / 8) << row;
		}
	}
}

HOT_ONE void LiveClock::drawPins(Canvas &c) {
	const uint8_t *high = (uint8_t *)scratch() + c.display * PIN_COLUMNS * PIN_ROWS;
	uint32_t changed = rowsChanged[c.display];
	rowsChanged[c.display] = 0;
	for (int16_t y = 0; y < HEIGHT; y++) {
		int16_t first = most((y - 7) / PIN, 0), last = least((y + 8) / PIN, PIN_ROWS - 1);
		if (c.same(y, 255, changed >> first & ((2u << (last - first)) - 1))) {
			continue;
		}
		c.fill(6);
		for (int16_t row = first; row <= last; row++) {
			for (uint8_t column = 0; column < PIN_COLUMNS; column++) {
				int32_t h = high[row * PIN_COLUMNS + column] / 8 * 8, lift = h / 9;		// Towards us is up and to the left
				int32_t x = column * PIN * 8 + (row & 1 ? 40 : 0), py = row * PIN * 8;
				if (h > 90) {		// Its shadow, and its side
					c.disc(x + 22, py + 26, 34, y, 0);
					c.disc(x - lift / 2, py - lift / 2, 32, y, 40);
				}
				int32_t r = 32 + h / 24;
				c.disc(x - lift, py - lift, r, y, 30 + h * 116 / 256);
				c.disc(x - lift - 6, py - lift - 7, r * 5 / 8, y, 46 + h * 138 / 256);
				if (h > 150) {
					c.disc(x - lift - 12, py - lift - 13, 9, y, 199);
				}
			}
		}
		c.put(y);
	}
}

// A digit of 8 x 12 dots
static const uint8_t blockDots[13][12] = {
	{ 0x3c, 0x66, 0xc3, 0xc7, 0xcf, 0xdb, 0xf3, 0xe3, 0xc3, 0xc3, 0x66, 0x3c }, { 0x18, 0x38, 0x78, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x7e },
	{ 0x3c, 0x66, 0xc3, 0x03, 0x03, 0x06, 0x0c, 0x18, 0x30, 0x60, 0xc0, 0xff }, { 0x7e, 0xc3, 0x03, 0x03, 0x06, 0x3c, 0x06, 0x03, 0x03, 0x03, 0xc3, 0x7e },
	{ 0x06, 0x0e, 0x1e, 0x36, 0x66, 0xc6, 0xc6, 0xff, 0x06, 0x06, 0x06, 0x06 }, { 0xff, 0xc0, 0xc0, 0xc0, 0xfc, 0x06, 0x03, 0x03, 0x03, 0x03, 0xc6, 0x7c },
	{ 0x1e, 0x30, 0x60, 0xc0, 0xdc, 0xe6, 0xc3, 0xc3, 0xc3, 0xc3, 0x66, 0x3c }, { 0xff, 0x03, 0x03, 0x06, 0x06, 0x0c, 0x0c, 0x18, 0x18, 0x30, 0x30, 0x30 },
	{ 0x3c, 0x66, 0xc3, 0xc3, 0x66, 0x3c, 0x66, 0xc3, 0xc3, 0xc3, 0x66, 0x3c }, { 0x3c, 0x66, 0xc3, 0xc3, 0xc3, 0xc3, 0x67, 0x3b, 0x03, 0x06, 0x0c, 0x78 },
	{ 0x00, 0x00, 0x18, 0x3c, 0x18, 0x00, 0x00, 0x00, 0x18, 0x3c, 0x18, 0x00 }, { 0x18, 0x3c, 0x66, 0xc3, 0xc3, 0xc3, 0xff, 0xc3, 0xc3, 0xc3, 0xc3, 0xc3 },
	{ 0xfc, 0xc6, 0xc3, 0xc3, 0xc6, 0xfc, 0xc0, 0xc0, 0xc0, 0xc0, 0xc0, 0xc0 },
};
static uint8_t blockDotsOf(char glyph, int8_t row) {
	int8_t n = glyph >= '0' && glyph <= ':' ? glyph - '0' : glyph == 'a' ? 11 : glyph == 'p' ? 12 : -1;
	return n < 0 || row < 0 || row > 11 ? 0 : blockDots[n][row];
}

// ---- Blocks that fall into place ----

void LiveClock::drawBlocks(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t SIDE = 13, LEFT = 9, FLOOR = 214, CLEARS = 5;
	const int16_t TOP = FLOOR - 12 * SIDE;
	bool old = t < CLEARS && flipFrom[d] != NONE;
	char glyph = old ? flipFrom[d] : shapes[d];
	uint8_t look = c.look((uint8_t)glyph);
	// Pieces that miss it, further back
	const uint8_t PASS = 5;
	int16_t passes[PASS], pass = more(PASS);
	uint8_t busy[HEIGHT / 8 + 1] = {};
	for (uint8_t i = 0; i < pass; i++) {
		passes[i] = (frame * (2 + i % 3) / 2 + i * 67 + d * 31) % 300 / 2 * 2 - 40;
		for (int16_t y = most(passes[i], 0); y < least(passes[i] + 2 * SIDE, HEIGHT); y++) {
			busy[y >> 3] |= 1 << (y & 7);
		}
	}
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, y >= FLOOR ? look : t > 30 && !(busy[y >> 3] >> (y & 7) & 1) ? look : 0)) {
			continue;
		}
		bool line = (y - TOP + SIDE * 8) % SIDE == 0;
		c.fill(line ? 14 : 4);
		for (int16_t x = LEFT; x < WIDTH; x += SIDE) {
			c.pixels[x] = colors[14];
		}
		auto block = [&](int16_t x, int16_t top, uint8_t hue, bool flash) {
			int16_t in = y - top;
			if (in < 1 || in >= SIDE) {
				return;
			}
			for (int16_t i = 1; i < SIDE; i++) {
				uint8_t shade = in < 3 || i < 3 ? 5 : in > SIDE - 3 || i > SIDE - 3 ? 1 : 3;
				c.dot(x + i, flash ? 199 : brightOf(hue, shade));
			}
		};
		for (uint8_t i = 0; i < pass && y < FLOOR; i++) {
			uint32_t s = chance(i, d + (frame * (2 + i % 3) / 2 + i * 67 + d * 31) / 300);
			for (uint8_t k = 0; k < 4; k++) {		// One, and three of its four neighbours
				int16_t x = LEFT + (s % 8 + (k & 1)) * SIDE, top = passes[i] + (k >> 1) * SIDE, in = y - top;
				if (k != (s >> 5 & 3) && in > 0 && in < SIDE) {
					c.span((x + 1) * 8, (x + SIDE) * 8, brightOf(s >> 8, 0));
				}
			}
		}
		if (y >= FLOOR) {		// What's left of earlier games
			for (uint8_t column = 0; column < 11; column++) {
				for (uint8_t row = 0; row < 2; row++) {
					if (chance(column + d * 11, row) % 5) {
						block(LEFT - SIDE + column * SIDE, FLOOR + row * SIDE, chance(column / 2 + d * 9, row + 3) % 8, false);
					}
				}
			}
		} else {
			for (int8_t row = 0; row < 12; row++) {
				uint8_t bits = blockDotsOf(glyph, row);
				if (old) {		// Full rows flash and go, from the sides to the middle
					uint8_t gone = t * 2 > 2 ? t * 2 - 2 : 0;
					bits &= 0xff >> gone & 0xff << gone;
				}
				for (uint8_t column = 0; bits && column < 8; column++) {
					if (!(bits >> (7 - column) & 1)) {
						continue;
					}
					// The lowest come first, and pieces of two by two together
					int16_t due = CLEARS + 1 + (11 - row) / 2 * 3 / 2 + chance(column / 2, row / 2 + d) % 3, up = old ? 0 : most(due + 3 - t, 0);
					int16_t top = TOP + row * SIDE - up * 34;
					block(LEFT + column * SIDE, top, chance(column / 2 + shapes[d], row / 2) % 8, old && t < 3);
				}
			}
		}
		c.put(y);
	}
}

// ---- Wet paint ----

void LiveClock::drawPaint(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t ROLLED = 6, PAINTED = 15;
	int16_t front = t < ROLLED ? (t + 1) * (HEIGHT + 24) / ROLLED : HEIGHT + 40;
	bool first = flipFrom[d] == NONE;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &before = pens[1];
	pen.trace(shapes[d], 67, 118, 262, 256);
	before.trace(flipFrom[d], 67, 118, 262, 256);
	pen.thick(80);
	before.thick(80);
	uint8_t done = t < ROLLED ? 0 : t < PAINTED ? (t - ROLLED + 1) * POINTS / (PAINTED - ROLLED) : POINTS;
	uint8_t wall = hues[d], oldWall = hueFrom[d];
	int32_t wet = least(since[d], 400);
	uint8_t look = c.look(t < ROLLED ? (uint8_t)flipFrom[d] | oldWall << 8 : (uint8_t)shapes[d] | wall << 8), grown = 0;
	for (uint8_t i = 0; i < 7 && t >= PAINTED && pen.n; i++) {		// The drips that got longer
		uint8_t length = most(least((wet - 8 - i * 7) * (3 + i % 4 + more(6)) / 2, 130 + (i * 53) % 230 + more(250)), 0) / 4;
		grown |= (things[d][i] != length) << i;
		things[d][i] = length;
	}

	for (int16_t y = 0; y < HEIGHT; y++) {
		bool rolled = y < front, longer = false;
		for (uint8_t i = 0; i < 7 && grown; i++) {		// Where a drip ends now, or did
			uint8_t p = (i * 14 + 5 + shapes[d] * 3) % POINTS;
			int32_t down = y * 8 - pen.y[p];
			longer |= (grown >> i & 1) && down > things[d][i] * 4 - 32 && down < things[d][i] * 4 + 88;
		}
		if (c.same(y, t < ROLLED ? (size(y - front) < 13 ? 0 : rolled ? 254 : look) : t < PAINTED ? 0 : look, longer)) {
			continue;
		}
		uint8_t hue = rolled || first ? wall : oldWall;
		c.fill(brightOf(hue, 2));		// Plaster, with the stripes of the roller
		for (int16_t x = 0; x < WIDTH; x += 3) {
			uint32_t rough = chance(x / 3, y / 5);
			for (int16_t i = x; rough % 7 == 0 && i < x + 3; i++) {
				c.dot(i, brightOf(hue, rough % 14 == 0 ? 3 : 1), 2);
			}
			if (rough % 7 && x % 45 == 42) {
				c.dot(x + 2, brightOf(hue, rough % 14 == 0 ? 3 : 1), 2);
			}
		}
		bool now = rolled && done > 0;
		const Pen &shown = rolled ? pen : before;
		if (now || (!rolled && before.n)) {
			c.cover.clear();
			shown.row(y, c.cover, 0, 0, 0, now ? done : POINTS);
			// Drips from some of the lowest places, that get longer
			for (uint8_t i = 0; i < 7; i++) {
				uint8_t p = (i * 14 + 5 + shapes[d] * 3) % POINTS;
				int32_t length = now ? least((wet - 8 - i * 7) * (3 + i % 4 + more(6)) / 2, 130 + (i * 53) % 230 + more(250)) : 200;
				int32_t down = y * 8 - shown.y[p];
				if (shown.n && p < (now ? done : POINTS) && down > 0 && length > 0 && down < length + 60) {
					int32_t half = down < length + 34 ? 17 : 24;
					c.cover.run(shown.x[p] - half, shown.x[p] + half);
				}
			}
			c.paint(0, 3);		// It's thick: a dark edge below
			c.cover.clear();
			shown.row(y, c.cover, 0, -8, 0, now ? done : POINTS);
			for (uint8_t i = 0; i < 7; i++) {
				uint8_t p = (i * 14 + 5 + shapes[d] * 3) % POINTS;
				int32_t length = now ? least((wet - 8 - i * 7) * (3 + i % 4 + more(6)) / 2, 130 + (i * 53) % 230 + more(250)) : 200;
				int32_t down = y * 8 - shown.y[p];
				if (shown.n && p < (now ? done : POINTS) && down > 0 && length > 0 && down < length + 48) {
					c.cover.run(shown.x[p] - 14, shown.x[p] + 14);
				}
			}
			c.paint(rolled ? 199 : 196);
		}
		// The roller, and then the brush
		int16_t at = y - front;
		if (t < ROLLED && at > -11 && at < 11) {
			for (int16_t x = 6; x < WIDTH - 6; x++) {
				c.dot(x, brightOf(wall, within(4 - size(at + 4) / 3, 0, 5)));
			}
			if (at > -2 && at < 2) {
				c.span(0, 7 * 8, 90);
			}
		}
		if (t >= ROLLED && t < PAINTED && done > 0 && pen.n) {
			int32_t bx = pen.x[least(done, POINTS) - 1], by = pen.y[least(done, POINTS) - 1], up = y * 8 - by;
			if (up > -10 && up < 90) {
				c.span(bx + up / 2 - 60, bx + up / 2 + 60, up < 40 ? 180 : 70);
			} else if (up >= 90 && up < 420) {
				c.span(bx + up / 2 - 26, bx + up / 2 + 26, brightOf(1, 2));
			}
		}
		c.put(y);
	}
}

// ---- A city at night ----

static const uint8_t PANE_COLUMNS = 12, PANE_ROWS = 22, PANE_WIDE = 10, PANE_HIGH = 9;

void LiveClock::stepSkyline(uint8_t d) {
	uint8_t *lit = (uint8_t *)scratch() + d * PANE_COLUMNS * PANE_ROWS;
	const uint8_t (*points)[2] = pointsOf(shapes[d]);
	for (uint8_t n = 0; n < (ages[d] < 16 ? 60 : 2 + more(14)); n++) {		// Someone goes home, or stays late
		uint8_t column = random(PANE_COLUMNS), row = random(PANE_ROWS);
		int16_t x = 8 + column * PANE_WIDE + 5, y = 34 + row * PANE_HIGH + 4;
		bool in = false;
		for (uint8_t p = 0; points != nullptr && p < POINTS && !in; p++) {
			int32_t dx = points[p][0] - x, dy = points[p][1] - y;
			in = dx * dx + dy * dy < 84;
		}
		rowsChanged[d] |= 1u << row;
		lit[row * PANE_COLUMNS + column] = in ? 128 + random(28) : random(100) < 12u + more(12) ? 1 + random(3) : 0;
	}
	if (ages[d] >= 16 && ages[d] < 19) {		// Nobody is forgotten
		rowsChanged[d] = 0xffffffff;
		for (uint8_t row = 0; row < PANE_ROWS; row++) {
			for (uint8_t column = 0; column < PANE_COLUMNS; column++) {
				int16_t x = 8 + column * PANE_WIDE + 5, y = 34 + row * PANE_HIGH + 4;
				bool in = false;
				for (uint8_t p = 0; points != nullptr && p < POINTS && !in; p++) {
					int32_t dx = points[p][0] - x, dy = points[p][1] - y;
					in = dx * dx + dy * dy < 84;
				}
				uint8_t &v = lit[row * PANE_COLUMNS + column];
				v = in ? (v > 100 ? v : 140) : v > 100 ? 0 : v;
			}
		}
	}
}

void LiveClock::drawSkyline(Canvas &c) {
	uint8_t d = c.display;
	const uint8_t *lit = (uint8_t *)scratch() + d * PANE_COLUMNS * PANE_ROWS;
	int16_t roof = 28, plane = (int16_t)(frame * 2 % (WORLD + 600)) - d * PITCH - 100;
	uint32_t changed = rowsChanged[d];
	rowsChanged[d] = 0;
	for (int16_t y = 0; y < HEIGHT; y++) {
		int16_t pane = y < 34 ? 31 : least((y - 34) / PANE_HIGH, 31);
		if (c.same(y, y > 233 || size(y - 14) < 2 ? 0 : y >= roof - 13 && y < roof - 8 && frame % 50 < 25 ? 254 : 255, y >= 34 && (changed >> pane & 1))) {
			continue;
		}
		c.fill(least(4 + y / 5, 59));
		if (y < roof + 40) {
			if (d == 1) {
				c.disc(116 * 8, 13 * 8, 9 * 8, y, 152);
				c.disc(112 * 8, 11 * 8, 8 * 8, y, 6);
			}
			for (uint8_t i = 0; i < 9; i++) {
				uint32_t s = chance(i, d + 40);
				if ((int16_t)(s % 26) == y) {
					c.dot(s / 64 % WIDTH, 190, 5);
				}
			}
			if (size(y - 14) < 2) {		// A plane with its lights
				c.span(plane * 8, plane * 8 + 9 * 8, 70);
				if (frame % 24 < 5) {
					c.span(plane * 8 - 12, plane * 8 + 4, brightOf(0, 4));
				}
				c.span(plane * 8 + 9 * 8, plane * 8 + 10 * 8, 158);
			}
		}
		if (y >= roof - 12 && y < roof && (d & 1) == 0) {		// A mast, with a light for that plane
			c.span(67 * 8 - 6, 67 * 8 + 6, 70);
			if (y < roof - 9) {
				c.disc(67 * 8, (roof - 11) * 8, 20, y, frame % 50 < 25 ? brightOf(0, 4) : brightOf(0, 0));
			}
		}
		if (y >= roof) {
			for (int16_t x = 4; x < WIDTH - 4; x++) {
				c.pixels[x] = colors[least(66 + (x < 8 ? 14 : x > WIDTH - 9 ? -4 : 0) + (y < roof + 3 ? 22 : 0) + (chance(x / 10, y / 9 + d * 30) % 3), 99)];
			}
			int16_t row = (y - 34) / PANE_HIGH, in = (y - 34) % PANE_HIGH;
			if (y >= 34 && row < PANE_ROWS && in > 0 && in < PANE_HIGH - 1) {
				for (uint8_t column = 0; column < PANE_COLUMNS; column++) {
					uint8_t v = lit[row * PANE_COLUMNS + column];
					uint32_t home = chance(column + d * 20, row);
					for (int16_t i = 1; i < PANE_WIDE - 1; i++) {
						uint8_t shade = v > 100 ? v - in + (home % 5 == 0 && i > 5 && in > 3 ? -22 : 0) : v > 0 ? 168 + v * 5 - in : 160 + home % 5 + (in < 3 ? 5 : 0);
						c.dot(8 + column * PANE_WIDE + i, shade);
					}
				}
			}
			if (y > 233) {		// Cars
				for (int16_t x = 0; x < WIDTH; x++) {
					int32_t along = x + d * WIDTH, right = (along - frame * 3) & 63, back = (along + frame * 2) % 90;
					c.pixels[x] = colors[y > 236 && right < 5 ? 156 : y < 237 && back < 4 ? brightOf(0, 3) : 62];
				}
			}
		}
		c.put(y);
	}
}

// ---- Jelly on a plate ----

HOT_ONE void LiveClock::drawJelly(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const int16_t PLATE = 214;
	const uint8_t FLAT = 4, LANDS = 9;
	bool old = t < FLAT && pointsOf(flipFrom[d]) != nullptr;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 128, 262, 250);
	uint8_t hue = old ? hueFrom[d] : hues[d];
	// It's squashed, or falls, or wobbles for a while and then only a little
	int32_t tall = 256, up = 0, lean = 0;
	if (old) {
		tall = 256 - (t + 1) * 54;
	} else if (t < LANDS) {
		up = (LANDS - t) * (LANDS - t) * 100;
		tall = 276;
	} else {
		int32_t k = least(t - LANDS, 60), much = (74 + more(40)) * 24 / (24 + k * 5);
		tall = 256 - wave((uint8_t)(k * 26 + 40)) * much / 256;
		lean = wave((uint8_t)(k * 19)) * much / 330;
		if (k > 30) {
			tall += wave((uint8_t)(frame * 7 + d * 40)) * (10 + more(50)) / 512;
			lean += wave((uint8_t)(frame * 5 + d * 70)) * (10 + more(80)) / 400;
		}
	}
	int32_t wide = 256 + (256 - tall) * 2 / 3;
	for (uint8_t i = 0; i < pen.n; i++) {
		int32_t above = (PLATE - 12) * 8 - pen.y[i];
		pen.y[i] = (PLATE - 12) * 8 - above * tall / 256 - up;
		pen.x[i] = 67 * 8 + (pen.x[i] - 67 * 8) * wide / 256 + lean * above / 1400 * above / 256;
	}
	pen.thick(98);
	Pen &body = pens[1] = pen, &shine = pens[2] = pen;
	body.thick(76);
	shine.thick(22);

	for (int16_t y = 0; y < HEIGHT; y++) {
		c.fill(least(y * 60 / HEIGHT, 59));
		if (y > 196) {
			c.oval(67 * 8, 224 * 8, 66 * 8, 13 * 8, y, 66);
			c.oval(67 * 8, 221 * 8, 65 * 8, 12 * 8, y, 96);
			c.oval(67 * 8, 220 * 8, 48 * 8, 7 * 8, y, 84);
			c.oval(67 * 8, 219 * 8, (up > 600 ? 20 : 40) * 8, 5 * 8, y, brightOf(hue, 4));
		}
		c.cover.clear();
		pen.row(y, c.cover);
		c.paint(brightOf(hue, 2));
		c.cover.clear();
		body.row(y, c.cover);
		c.paint(brightOf(hue, 3), 6);
		c.cover.clear();		// Light comes through from behind
		body.row(y, c.cover, 26, 30);
		for (int16_t x = c.cover.low; x < c.cover.high; x++) {
			if (c.cover.at[x] > 200) {
				c.dot(x, brightOf(hue, 4), 3);
			}
		}
		c.cover.clear();
		shine.row(y, c.cover, -40, -44);
		c.paint(199, 6);
		c.put(y);
	}
}

// ---- Abducted ----

static const int16_t cowLegs[] = { 105, 108, 115, 118 };

void LiveClock::drawUfo(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t UP = 7, DOWN = 16;
	bool old = t < UP && pointsOf(flipFrom[d]) != nullptr;
	int32_t bob = wave((uint8_t)(frame * 2 + d * 43)), sx = 67 * 8 + wave((uint8_t)(frame + d * 80)) * (10 + more(120)) / 120, sy = 27 * 8 + bob / 26;
	bool beam = t < DOWN;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 144, 244, 214);
	int32_t out = old ? 256 - gently(t, UP) : t < UP ? 0 : gently(t - UP + 1, DOWN - UP);		// 0 is in the saucer
	if (out < 256) {
		for (uint8_t i = 0; i < pen.n; i++) {
			int32_t shake = wave((uint8_t)(i * 9 + frame * 30)) * (256 - out) / 3200;
			pen.x[i] = sx + (pen.x[i] - sx) * out / 256 + shake;
			pen.y[i] = sy + 90 + (pen.y[i] - sy - 90) * out / 256;
		}
	}
	pen.thick(14 + 66 * out / 256);
	Pen &core = pens[1] = pen;
	core.thick(8 + 38 * out / 256);

	uint32_t stars[22];
	uint8_t busy[HEIGHT / 8 + 1] = {}, blink = 1 + frame / 12 % 251;
	bool blinks = things[d][0] != blink;
	things[d][0] = blink;
	for (uint8_t i = 0; i < 22; i++) {
		stars[i] = chance(i, d + 90);
		busy[stars[i] % 200 >> 3] |= 1 << (stars[i] % 200 & 7);
	}
	uint8_t look = c.look((uint8_t)shapes[d]);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, beam || t < 32 || y < 48 ? 0 : look, blinks && (busy[y >> 3] >> (y & 7) & 1))) {
			continue;
		}
		c.fill(y * 56 / HEIGHT);
		for (uint8_t i = 0; i < 22; i++) {
			uint32_t s = stars[i];
			if ((int16_t)(s % 200) == y) {
				c.dot(s / 256 % WIDTH, 126, 3 + (chance(i, frame / 12) & 3));
			}
		}
		for (int16_t x = 0; x < WIDTH && y > 190; x++) {		// Hills, past all displays
			int32_t along = x + d * WIDTH, far = 206 + wave((uint8_t)(along)) / 24 + wave((uint8_t)(along * 3 + 50)) / 60;
			if (y > 222 + wave((uint8_t)(along / 2 + 90)) / 60) {
				c.pixels[x] = colors[72 + chance(x, y) % 4];
			} else if (y > far) {
				c.pixels[x] = colors[64];
			}
		}
		// A cow, or a cactus
		if (d % 3 == 1) {
			c.oval(112 * 8, 222 * 8, 9 * 8, 5 * 8, y, 118);
			c.oval(110 * 8, 221 * 8, 3 * 8, 3 * 8, y, 60);
			c.oval(123 * 8, 217 * 8, 4 * 8, 3 * 8, y, 118);
			if (y > 224 && y < 232) {
				for (int16_t x : cowLegs) {
					c.span(x * 8, x * 8 + 12, 112);
				}
			}
		} else if (d % 3 == 2) {
			if (y > 196 && y < 232) {
				c.span(14 * 8, 20 * 8, brightOf(3, 0));
				if (y > 202 && y < 215) {
					c.span(8 * 8, 11 * 8, brightOf(3, 0));
				}
				if (y > 211 && y < 215) {
					c.span(8 * 8, 16 * 8, brightOf(3, 0));
				}
			}
		}
		if (beam && y * 8 > sy + 40 && y < 232) {
			int32_t half = 12 * 8 + (y * 8 - sy) * 3 / 8;
			for (int16_t x = most((sx - half) / 8, 0); x < least((sx + half) / 8, WIDTH); x++) {
				bool line = ((y + frame * 5) & 15) < 3;
				c.dot(x, line ? 158 : 148, line ? 4 : 2);
			}
		}
		c.cover.clear();
		pen.row(y, c.cover);
		c.paint(162);
		c.cover.clear();
		core.row(y, c.cover);
		c.paint(194);
		// The saucer: a dome with someone in it, the hull, and lights that go round
		c.oval(sx, sy - 40, 17 * 8, 16 * 8, y * 8 < sy ? y : -100, 156);
		if (y * 8 < sy) {
			c.disc(sx, sy - 52, 52, y, brightOf(3, 3));
			c.oval(sx - 20, sy - 56, 14, 18, y, 0);
			c.oval(sx + 20, sy - 56, 14, 18, y, 0);
		}
		c.oval(sx, sy + 8, 47 * 8, 11 * 8, y, 98);
		c.oval(sx - 16, sy - 6, 42 * 8, 7 * 8, y, 114);
		c.oval(sx - 60, sy - 24, 20 * 8, 2 * 8, y, 126);
		for (int8_t i = -3; i < 4; i++) {
			bool on = ((i + 3 + frame / 4) % 4) == 0 || beam;
			c.disc(sx + i * 90, sy + 40 - i * i * 4, 18, y, brightOf(beam ? 3 : 2, on ? 5 : 1));
		}
		c.put(y);
	}
}

// ---- All of them ----

void LiveClock::beginScene() {
	static_assert(SCRATCH >= 4 * sizeof(Pen) && sizeof(particles) >= DISPLAYS * PIN_COLUMNS * PIN_ROWS, "Scenes need more memory");
	if (style == SHOAL) {
		for (uint8_t d = 0; d < DISPLAYS; d++) {
			for (uint8_t i = 0; i < FISH; i++) {
				particles[d][i].at = i * 40503u;		// Spread evenly, however many there are
			}
		}
		return;
	}
	if (style == FOAM) {
		for (Particle (&all)[PARTICLES] : particles) {
			for (Particle &p : all) {
				p.at = 0;
				p.phase = 38 + p.phase % 46;
			}
		}
		return;
	}
	uint8_t *memory = (uint8_t *)scratch();
	for (size_t i = 0; i < sizeof(particles); i++) {
		memory[i] = 0;
	}
	if (style > STARS) {
		beginTime();
	}
}

void LiveClock::changeScene(uint8_t d) {
	// How long this one was there says when the next will go. The first time that's a guess: seconds, tens...
	static const uint16_t guess[DISPLAYS] = { 60000, 60000, 15000, 1500, 250, 25 };
	lives[d] = lives[d] == 0 ? guess[d] : since[d] > 12 ? since[d] : lives[d];
	since[d] = 0;
	ages[d] = 0;
	hueFrom[d] = hues[d];
	hues[d] = (hues[d] + 1 + random(6)) & 7;
	if (style > STARS) {
		changeTime(d);
	}
	if (style == ZEN) {
		if (things[d][0] != WIRE_COLUMNS) {		// The rake wasn't done with the last one
			masked[d] = false;
		}
		things[d][0] = 0;
	}
	if (style == SHOAL) {		// Something frightened them
		for (uint8_t i = 0; i < FISH; i++) {
			Particle &p = particles[d][i];
			p.vx = (p.x - WIDTH * UNIT / 2) / 7 + (int16_t)random(300) - 150;
			p.vy = (p.y - HEIGHT * UNIT / 2) / 9 + (int16_t)random(300) - 150;
		}
	}
}

void LiveClock::stepScene(uint8_t displays, bool everything) {
	if (style == TERMINAL) {
		stepTerminal();
	} else if (style == BLACKHOLE && !masked[0]) {
		mapHole();
	} else if (style > STARS && everything) {
		stepTime();
	}
	for (uint8_t d = 0; d < DISPLAYS; d++) {
		if (glyphs[d] == NONE || !(displays >> d & 1)) {
			continue;
		}
		morph[d] -= morph[d] > 0 ? 1 : 0;
		ages[d] += ages[d] < 255 ? 1 : 0;
		since[d] += since[d] < 65000 ? 1 : 0;
		pending[d] += pending[d] < 8 ? 1 : 0;
	}
}

void LiveClock::renderScene(uint8_t d, int16_t bottom, Push push, void *context, uint8_t worker) {
	Canvas c = { *this, d, worker, bottom, push, context, (uint16_t *)(light + (size_t)DISPLAYS * WIRE_CELLS) + d * HEIGHT * Canvas::PIECES, stale[d], {}, {}, {}, 255, -1 };
	stale[d] = false;
	switch (style) {
		case TERMINAL: drawTerminal(c); break;
		case SANDGLASS: drawSandglass(c); break;
		case SHOAL: drawShoal(c); break;
		case BLACKHOLE: drawBlackhole(c); break;
		case CAT: drawCat(c); break;
		case ZEN: drawZen(c); break;
		case PINART: drawPins(c); break;
		case BLOCKFALL: drawBlocks(c); break;
		case PAINT: drawPaint(c); break;
		case SKYLINE: drawSkyline(c); break;
		case JELLY: drawJelly(c); break;
		case UFO: drawUfo(c); break;
		default: drawMore(c); break;
	}
}
