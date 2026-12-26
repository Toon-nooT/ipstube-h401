#include "LiveCanvas.h"

/*
 * Twenty more small scenes, see LiveScenes.cpp: snow and ice, art, design, and some that are just odd.
 *
 * All of them follow from the digit, the one before it and how long ago it changed, so none has anything to
 * remember. Once a digit is there most of a scene stands still. Those rows aren't even worked out: still().
 */

static const uint8_t WHITE = 199;

void LiveClock::setMoreColors() {
	if (style > PAINTER) {
		setNightColors();
		return;
	}
	switch (style) {
		case SNOWDRIFT: {	// Night, and snow from 60
			static const Tone tones[] = { { 0, 8, 12, 36 }, { 59, 48, 68, 124 }, { 60, 130, 156, 200 }, { 99, 255, 255, 255 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case BIRDTRACKS:
		case SNOWPLOUGH: {	// Snow, what's in its shade from 121, a bird or trees from 151
			static const Tone tones[] = { { 0, 128, 150, 194 }, { 60, 196, 212, 238 }, { 120, 252, 254, 255 }, { 121, 34, 40, 62 }, { 150, 104, 124, 168 }, { 151, 24, 62, 46 },
				{ 169, 84, 144, 96 }, { 170, 84, 54, 38 }, { 190, 176, 128, 88 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case FROSTWIPE: {	// Outside, and frost from 41
			static const Tone tones[] = { { 0, 5, 8, 28 }, { 40, 34, 48, 98 }, { 41, 116, 148, 186 }, { 120, 204, 226, 244 }, { 160, 250, 254, 255 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case ICERINK: {	// Ice, and the cuts in it from 121
			static const Tone tones[] = { { 0, 104, 150, 190 }, { 60, 164, 204, 230 }, { 120, 238, 250, 255 }, { 121, 14, 40, 92 }, { 150, 70, 120, 172 }, { 151, 30, 32, 40 }, { 190, 150, 158, 170 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case SNOWBALLS: {	// Bricks, mortar from 91, snow from 101
			static const Tone tones[] = { { 0, 78, 30, 28 }, { 60, 142, 58, 46 }, { 90, 176, 88, 68 }, { 91, 74, 62, 62 }, { 100, 112, 96, 92 }, { 101, 136, 158, 198 }, { 150, 252, 254, 255 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case BRUSHSTROKE: {	// From paper to ink
			static const Tone tones[] = { { 0, 250, 243, 224 }, { 30, 228, 216, 190 }, { 60, 168, 158, 142 }, { 150, 40, 36, 38 }, { 199, 10, 8, 12 } };
			mixTones(colors, tones);
			break;
		}
		case MOBILE: {	// A wall with shade on it, and wire from 81
			static const Tone tones[] = { { 0, 244, 237, 222 }, { 40, 226, 216, 196 }, { 80, 176, 164, 144 }, { 81, 26, 26, 32 }, { 199, 90, 90, 96 } };
			mixTones(colors, tones);
			break;
		}
		case STRINGART: {	// A board, and nails from 41
			static const Tone tones[] = { { 0, 18, 14, 24 }, { 40, 62, 46, 66 }, { 41, 130, 130, 142 }, { 60, 255, 255, 255 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case STAINEDSUN: {	// Lead
			static const Tone tones[] = { { 0, 6, 6, 9 }, { 40, 70, 70, 80 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case SWISS: {	// Paper, and ink from 41
			static const Tone tones[] = { { 0, 244, 239, 228 }, { 40, 214, 206, 190 }, { 41, 16, 16, 20 }, { 199, 60, 60, 66 } };
			mixTones(colors, tones);
			break;
		}
		case MARBLES: {	// Wood, and what's cut out of it from 91
			static const Tone tones[] = { { 0, 104, 62, 34 }, { 60, 170, 114, 68 }, { 90, 206, 152, 100 }, { 91, 30, 17, 11 }, { 110, 78, 46, 28 }, { 111, 255, 255, 255 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case EMBROIDERY: {	// Linen, holes from 61, a needle from 100
			static const Tone tones[] = { { 0, 182, 168, 142 }, { 60, 238, 230, 210 }, { 61, 112, 98, 78 }, { 99, 150, 136, 112 }, { 100, 96, 102, 116 }, { 130, 240, 244, 250 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case ANTS: {	// Tiles, crumbs from 60, ants from 100
			static const Tone tones[] = { { 0, 126, 62, 42 }, { 40, 168, 92, 62 }, { 59, 110, 56, 40 }, { 60, 196, 148, 90 }, { 99, 255, 242, 212 }, { 100, 18, 10, 10 }, { 110, 84, 46, 34 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case LAUNDRY: {	// The sky, grass from 60, clouds from 81, rope and pegs from 100
			static const Tone tones[] = { { 0, 70, 150, 218 }, { 59, 206, 232, 246 }, { 60, 48, 118, 54 }, { 80, 128, 190, 78 }, { 81, 216, 230, 242 }, { 99, 255, 255, 255 }, { 100, 70, 52, 38 }, { 119, 224, 178, 120 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		case TOASTER: {	// The kitchen, crust from 41, toast from 61, charcoal to white bread, what's burnt from 91, chrome from 111, what glows from 181
			static const Tone tones[] = { { 0, 84, 154, 150 }, { 40, 146, 204, 194 }, { 41, 64, 34, 16 }, { 60, 164, 100, 48 }, { 61, 100, 54, 22 }, { 70, 160, 94, 38 }, { 80, 232, 172, 92 }, { 90, 255, 240, 206 }, { 91, 26, 12, 6 }, { 110, 122, 70, 32 },
				{ 111, 48, 54, 64 }, { 150, 176, 186, 198 }, { 180, 255, 255, 255 }, { 181, 34, 8, 6 }, { 190, 190, 44, 10 }, { 198, 255, 150, 44 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		default: {	// PAINTER: a wall, his skin from 21, wood from 40, dark from 60, the floor from 70
			static const Tone tones[] = { { 0, 208, 200, 184 }, { 20, 238, 232, 218 }, { 21, 240, 190, 152 }, { 39, 206, 150, 112 }, { 40, 112, 72, 38 }, { 59, 190, 138, 84 }, { 60, 26, 28, 38 }, { 69, 60, 64, 80 },
				{ 70, 96, 66, 48 }, { 90, 146, 106, 76 }, { 91, 255, 255, 255 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
		}
	}
}

// From one digit to the next, k of 256
static void between(Pen &to, const Pen &from, int32_t k) {
	if (from.n && to.n) {
		for (uint8_t i = 0; i < to.n; i++) {
			to.x[i] = from.x[i] + (to.x[i] - from.x[i]) * k / 256;
			to.y[i] = from.y[i] + (to.y[i] - from.y[i]) * k / 256;
		}
	}
}

// ---- Snow that settles on the digit, until it has had enough ----

void LiveClock::drawSnowdrift(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t SHAKES = 5, THERE = 12;
	const int32_t DEEP = 116, HIDES = 196;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 122, 262, 244);
	from.trace(flipFrom[d], 67, 122, 262, 244);
	if (t < THERE) {
		between(pen, from, t < SHAKES ? 0 : gently(t - SHAKES + 1, THERE - SHAKES));
	}
	int16_t shake = t < SHAKES && from.n ? (t & 1 ? 26 : -26) : 0;
	int32_t all = lives[d] < 60000 ? lives[d] : 90000;		// Counting stops there. Those are the hours.
	int32_t load = t < THERE ? 0 : within((int32_t)(since[d] - THERE) * DEEP / most(all - THERE, 10), 0, DEEP), hides = load * HIDES / DEEP;
	pen.thick(86);
	from.thick(86);
	Pen &shine = pens[2] = pen;
	shine.thick(34);
	uint8_t hue = t < SHAKES + 3 ? hueFrom[d] : hues[d];
	Canvas::Snowfall &fall = *(Canvas::Snowfall *)(pens + 3);
	Cover &face = *(Cover *)(&fall + 1), &below = *(&face + 1);
	face.low = below.low = 0;
	face.high = below.high = WIDTH;
	c.snowfall(fall, 34 + more(Canvas::Snowfall::MOST - 34));
	uint8_t look = c.look((uint8_t)shapes[d] | hue << 8 | load << 16);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, t < THERE || fall.in(y) ? 0 : look)) {
			continue;
		}
		c.fill(4 + y * 52 / HEIGHT);
		c.snow(fall, y, 88);
		if (load > 0) {		// It lies on whatever faces up
			c.cover.clear();
			pen.row(y, c.cover, 0, -load);
			c.paint(98);
			c.cover.clear();
			pen.row(y, c.cover, 6, -load / 3);
			c.paint(78);
		}
		c.cover.clear();
		pen.row(y, c.cover, shake);
		c.paint(brightOf(hue, 2));
		c.cover.clear();
		shine.row(y, c.cover, shake - 14, -8);
		c.paint(brightOf(hue, 4));
		if (hides > 4) {		// It sticks to the front as well: first along the top of each stroke, then in patches
			face.clear();
			below.clear();
			pen.row(y, face);
			pen.row(y, below, 0, hides);
			c.clouds(y, 3, 21);
			for (int16_t x = face.low; x < face.high; x++) {
				int32_t v = c.noise[x], deep = 255 - below.at[x] > 128 ? 90 : 0;
				if (face.at[x] && v < hides + deep) {
					uint16_t snow = colors[within(98 - (hides + deep - v < 16 ? 16 : 0) - v / 24, 60, 99)];
					c.pixels[x] = face.at[x] == 255 ? snow : blend(c.pixels[x], snow, face.at[x] >> 5);
				}
			}
		}
		if (t < 11 && from.n) {		// And off it comes, in lumps
			c.cover.clear();
			int32_t drop = t * t * 26;
			from.row(y, c.cover, shake / 2, drop - DEEP);
			c.clouds(y - drop / 8 + 800, 3, 7);
			for (int16_t x = c.cover.low; x < c.cover.high; x++) {
				if (c.noise[x] < 84 + t * 11) {
					c.cover.at[x] = 0;
				}
			}
			c.paint(96);
		}
		if (y > 206) {		// The ground, past all displays
			for (int16_t x = 0; x < WIDTH; x++) {
				int32_t along = x + d * WIDTH, top = 222 + wave((uint8_t)(along)) / 34 + wave((uint8_t)(along * 3 + 80)) / 90;
				if (y >= top) {
					c.pixels[x] = colors[y < top + 2 ? 99 : 94 - least((y - top) * 3, 26)];
				}
			}
		}
		c.put(y);
	}
}

// ---- A bird that walks the digit ----

void LiveClock::drawBirdtracks(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t SNOWED = 4, WALKED = 17;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 122, 262, 256);
	from.trace(flipFrom[d], 67, 122, 262, 256);
	pen.thick(66);
	from.thick(66);
	uint8_t done = doneOf(t, SNOWED, WALKED);
	uint8_t at = done > 0 ? done - 1 : 0;
	int32_t hx = 64, hy = 0;
	if (pen.n) {
		headingOf(pen, at, hx, hy);
	}
	bool walks = done < POINTS;
	int32_t hop = walks ? size(wave((uint8_t)(t * 70))) / 5 : 0, peck = !walks && (frame + d * 41) % (110 - more(82)) < 14 ? 1 : 0;
	int32_t bx = (pen.n ? pen.x[at] : 60 * 8) + 90, by = (pen.n ? pen.y[at] : 200 * 8) - 60 - hop, way = walks ? (hx < -20 ? -1 : 1) : -1;
	bx = within(bx, 100, 122 * 8);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.still(WALKED) && size(y * 8 - by) > 180) {
			continue;
		}
		c.clouds(y, 5, 3, d * WIDTH);
		Grain grain(y, d);
		for (int16_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[82 + c.noise[x] / 8 + grain.next(6)];
		}
		for (uint8_t old = 0; old < 2; old++) {
			const Pen &p = old ? from : pen;
			uint8_t upTo = old ? POINTS : done, part = old ? (t < SNOWED ? 8 - t * 2 : 0) : 8;
			if (!p.n || part == 0 || upTo == 0) {
				continue;
			}
			c.cover.clear();		// Trodden snow, with a rim that catches the light
			p.row(y, c.cover, 8, 10, 0, upTo);
			c.paint(120, part);
			c.cover.clear();
			p.row(y, c.cover, 0, 0, 0, upTo);
			c.paint(22, part * 5 / 8);
			c.cover.clear();
			for (uint8_t i = 1; i < upTo; i += 3) {
				if (size(p.y[i] - y * 8) > 130) {
					continue;
				}
				int32_t dx, dy, side = i % 6 == 1 ? 1 : -1;
				headingOf(p, i, dx, dy);
				int32_t x0 = p.x[i] - dy * side * 30 / 64, y0 = p.y[i] + dx * side * 30 / 64;
				c.line(x0 - dx * 3 / 5, y0 - dy * 3 / 5, x0 + dx, y0 + dy, 10, y);
				c.line(x0, y0, x0 + (dx * 3 - dy * 3) / 4, y0 + (dy * 3 + dx * 3) / 4, 9, y);
				c.line(x0, y0, x0 + (dx * 3 + dy * 3) / 4, y0 + (dy * 3 - dx * 3) / 4, 9, y);
			}
			c.paint(124, part);
		}
		if (pen.n && done > 0) {		// A robin
			c.oval(bx, by + 92 + hop, 80, 16, y, 60);
			c.cover.clear();
			c.line(bx - 12, by + 50, bx - 12, by + 88, 5, y);
			c.line(bx + 20, by + 50, bx + 20, by + 88, 5, y);
			c.line(bx - way * 60, by - 4, bx - way * 130, by - 36, 14, y);
			c.paint(172);
			c.oval(bx, by, 88, 66, y, 178);
			c.oval(bx + way * 26, by + 10, 60, 52, y, brightOf(0, 3));
			int32_t nx = bx + way * (62 + peck * 26), ny = by - 58 + peck * 70;
			c.cover.clear();
			c.line(nx + way * 30, ny + 4, nx + way * 72, ny + 10 + peck * 24, 8, y);
			c.paint(brightOf(1, 3));
			c.disc(nx, ny, 48, y, 180);
			c.oval(nx + way * 14, ny + 16, 30, 28, y, brightOf(0, 3));
			c.disc(nx + way * 16, ny - 8, 9, y, 121);
			c.oval(bx - way * 20, by - 8, 52, 30, y, 172);
		}
		c.put(y);
	}
}

// ---- A snow plough that clears a road in the shape of the digit ----

void LiveClock::drawSnowplough(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t SNOWED = 6, CLEARED = 18;
	bool old = t < SNOWED;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 121, 258, 250);
	uint8_t done = old ? POINTS : doneOf(t, SNOWED, CLEARED);
	int32_t wide = old ? 92 - t * 15 : 92;
	pen.thick(wide);
	Pen &bank = pens[1] = pen, &paint = pens[2] = pen;
	bank.thick(wide + 26);
	paint.thick(9);
	int32_t hx = 0, hy = -64, px = 0, py = 0;
	bool here = !old && pen.n && done > 0;
	if (here) {
		headingOf(pen, done - 1, hx, hy);
		px = pen.x[done - 1];
		py = pen.y[done - 1];
	}
	bool flash = (frame + d * 5) % 14 < 6, snows = t < CLEARED;
	Canvas::Snowfall &fall = *(Canvas::Snowfall *)(pens + 3);
	c.snowfall(fall, (snows ? 16 : 0) + more(60));
	if (here) {
		c.moves(pen, done, py - 270, py + 270, 150);
	} else {
		c.movesNot();
	}
	uint8_t look = c.look((uint8_t)pen.n | (uint8_t)(old ? flipFrom[d] : shapes[d]) << 8 | old << 16);
	for (int16_t y = 0; y < HEIGHT; y++) {
		bool near = here && size(y * 8 - py) <= 270;
		if (c.same(y, old || fall.in(y) || (near && t < CLEARED + 2) ? 0 : look * 2 + (near && flash), t < CLEARED + 4 && c.moved(y))) {
			continue;
		}
		c.clouds(y, 5, 5, d * WIDTH);
		Grain grain(y, d);
		for (int16_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[84 + c.noise[x] / 9 + grain.next(5)];
		}
		for (uint8_t i = 0; i < 3; i++) {		// Trees, from above
			int32_t tx = (i == 1 ? 126 : 8) * 8 + (int32_t)(chance(i, d) % 40), ty = (i == 0 ? 18 : i == 1 ? 30 + d * 9 : 222) * 8;
			c.disc(tx + 20, ty + 26, 84, y, 34);
			c.disc(tx, ty, 80, y, 154);
			c.disc(tx - 4, ty - 6, 52, y, 163);
			c.disc(tx - 8, ty - 10, 24, y, 118);
		}
		if (pen.n && done > 0 && wide > 8) {
			c.cover.clear();		// What was pushed aside
			bank.row(y, c.cover, 10, 14, 0, done);
			c.paint(26, 6);
			c.cover.clear();
			bank.row(y, c.cover, 0, 0, 0, done);
			c.paint(119);
			c.cover.clear();
			pen.row(y, c.cover, 0, 0, 0, done);
			c.paint(128);
			if (!old) {
				c.cover.clear();
				for (uint8_t i = 2; i < done; i += 8) {
					paint.row(y, c.cover, 0, 0, i, least(i + 4, done));
				}
				c.paint(brightOf(2, 4));
			}
		}
		c.snow(fall, y, 120);
		if (here) {
			for (uint8_t i = 0; i < 6 && done < POINTS; i++) {		// It flies
				uint32_t s = chance(i, frame);
				int32_t side = i & 1 ? 1 : -1, off = 100 + (s & 63);
				c.disc(px + hx * (int32_t)(s >> 8 & 127) / 64 - hy * side * off / 64, py + hy * (int32_t)(s >> 8 & 127) / 64 + hx * side * off / 64, 14 + (s >> 16 & 15), y, 120);
			}
			c.cover.clear();
			c.line(px - hx * 2, py - hy * 2, px + hx / 2, py + hy / 2, 52, y);
			c.paint(brightOf(1, 3));
			c.cover.clear();
			c.line(px - hx * 2, py - hy * 2, px - hx * 3 / 2, py - hy * 3 / 2, 40, y);
			c.paint(brightOf(1, 1));
			c.disc(px - hx / 8, py - hy / 8, 34, y, 122);
			c.cover.clear();
			c.line(px + hx * 9 / 8 - hy * 3 / 2, py + hy * 9 / 8 + hx * 3 / 2, px + hx * 9 / 8 + hy * 3 / 2, py + hy * 9 / 8 - hx * 3 / 2, 15, y);
			c.paint(brightOf(2, 4));
			c.disc(px - hx * 3 / 4, py - hy * 3 / 4, flash ? 28 : 16, y, flash ? brightOf(2, 5) : brightOf(0, 2));
		}
		c.put(y);
	}
}

// ---- A window full of frost, and someone who writes on it ----

HOT_ONE void LiveClock::drawFrostwipe(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t GROWN = 6, WIPED = 17;
	bool old = t < GROWN;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 118, 262, 252);
	uint8_t done = old ? POINTS : doneOf(t, GROWN, WIPED);
	// It freezes over again all the time, but not so much that you can't read it
	int32_t life = within((int32_t)(since[d] * 24 / most(lives[d], 1)), 0, 24), wide = old ? (GROWN - t) * 84 / GROWN : 104 - life * (24 + more(40)) / 24;
	pen.thick(wide);
	Pen &clear = pens[1] = pen;
	clear.thick(most(wide - 18, 1));
	int32_t px = 0, py = 0;
	bool hand = !old && pen.n && done > 0 && t < WIPED + 5;
	if (hand) {
		px = pen.x[done - 1] + most(t - WIPED, 0) * 60;
		py = pen.y[done - 1] + most(t - WIPED, 0) * 260;
	}
	if (hand) {
		c.moves(pen, done, py - 80, HEIGHT * 8, 120);
	} else {
		c.movesNot();
	}
	int16_t drips[4];
	uint8_t grown = 0;
	for (uint8_t i = 0; i < 4; i++) {		// Water runs down
		drips[i] = !pen.n || old ? 0 : most(least(((int32_t)least(since[d], 500) - WIPED - i * 9) * (3 + i % 3 + more(6)), 180 + i * 90 + more(300)), 0) / 6 * 6;
		grown |= (things[d][i] != drips[i] / 6) << i;
		things[d][i] = drips[i] / 6;
	}
	uint8_t look = c.look((uint8_t)(old ? flipFrom[d] : shapes[d]) | old << 8 | life << 16);
	for (int16_t y = 0; y < HEIGHT; y++) {
		bool longer = false;
		for (uint8_t i = 0; i < 4 && grown; i++) {
			int32_t down = y * 8 - pen.y[(i * 25 + 8 + shapes[d] * 5) % POINTS];
			longer |= (grown >> i & 1) && down > drips[i] - 72 && down < drips[i] + 88;
		}
		if (c.same(y, old ? 0 : look, c.moved(y) || longer)) {
			continue;
		}
		c.fill(6 + y / 10);		// A street at night, out of focus
		for (uint8_t i = 0; i < 13; i++) {
			uint32_t s = chance(i, d + 60);
			int32_t bx = s % WIDTH * 8, by = (i * 19 + (s >> 9) % 14) * 8, r = 70 + (s >> 16) % 80, dy = y * 8 + 4 - by;
			if (size(dy) < r) {
				int32_t half = rootOf(r * r - dy * dy);
				uint8_t hue = (s >> 20) % 3 == 0 ? 0 : (s >> 20) % 3 == 1 ? 1 : (s >> 22) % 2 ? 2 : 4;
				for (int16_t x = most((bx - half) / 8, 0); x < least((bx + half) / 8, WIDTH); x++) {
					c.dot(x, brightOf(hue, 3), 5);
				}
			}
		}
		Cover &open = c.cover;
		open.clear();
		if (pen.n && done > 0) {
			clear.row(y, open, 0, 0, 0, done);
			for (uint8_t i = 0; i < 4 && !old; i++) {
				uint8_t p = (i * 25 + 8 + shapes[d] * 5) % POINTS;
				int32_t length = drips[i], down = y * 8 - pen.y[p];
				if (length > 0 && down > 0 && down < length + 70) {
					int32_t half = down > length + 40 ? 20 : 11;
					open.run(pen.x[p] - half, pen.x[p] + half);
				}
			}
		}
		Cover edge;
		edge.clear();
		if (pen.n && done > 0) {
			pen.row(y, edge, 0, 0, 0, done);
		}
		c.clouds(y, 4, 9, d * WIDTH);
		Grain grain(y, d);
		for (int16_t x = 0; x < WIDTH; x++) {
			uint32_t spark = grain.next(23);
			if (open.at[x] == 255 || (edge.at[x] > 128 && chance(x / 2, y / 2) % 5 < 3)) {
				continue;
			}
			// Feathers of ice
			int32_t n = c.noise[x], v = 74 + n / 6 + (size(wave((uint8_t)(n / 2 + x * 9 - y * 5))) * n + size(wave((uint8_t)(n / 3 + x * 7 + y * 8))) * (255 - n)) * 25 / 65536;
			uint16_t ice = colors[within(v + (spark == 0 ? 40 : spark < 6 ? 8 : 0) - (edge.at[x] ? 24 : 0), 41, 160)];
			c.pixels[x] = open.at[x] ? blend(ice, c.pixels[x], open.at[x] >> 5) : ice;
		}
		if (hand) {		// In a mitten
			c.cover.clear();
			c.line(px + 40, py + 60, px + 260, py + 900, 92, y);
			c.paint(brightOf(5, 1));
			c.oval(px + 20, py + 44, 92, 112, y, brightOf(0, 2));
			c.oval(px + 10, py + 30, 76, 92, y, brightOf(0, 3));
			c.oval(px - 74, py + 70, 34, 52, y, brightOf(0, 2));
			if (size(y * 8 - py - 150) < 26) {
				c.span(px - 56, px + 128, y % 4 < 2 ? WHITE : 140);
			}
		}
		c.put(y);
	}
}

// ---- A skater, and the machine that makes the ice smooth again ----

void LiveClock::drawIcerink(Canvas &c) {
	const uint8_t d = c.display;
	const int32_t SMOOTH = 7, SKATED = 18, FURTHER = 8;
	// The machine comes from the right. If more displays change at the same time it goes on to those.
	int32_t turn = 0;
	for (uint8_t k = d + 1; k < DISPLAYS; k++) {
		turn = ages[k] == ages[d] && glyphs[k] != NONE && flipFrom[k] != shapes[k] ? (k - d) * FURTHER : turn;
	}
	const int32_t t = most(ages[d] == 255 ? 255 : ages[d] - turn, -1);
	bool old = t < SMOOTH;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 128, 262, 250);
	pen.thick(68);
	Pen &cut = pens[1] = pen;
	cut.thick(50);
	uint8_t done = old ? POINTS : doneOf(t, SMOOTH, SKATED);
	const int16_t LONG = 46;
	int16_t front = old && t > 0 ? WIDTH + 4 - t * (WIDTH + LONG + 6) / (SMOOTH - 1) : old ? 400 : -400;		// Its nose
	int32_t px = 0, py = 0, hx = 64, hy = 0;
	bool skater = !old && pen.n && done > 0 && t < SKATED + 14;
	uint8_t at = done;
	if (clarity > 0 && !skater && !old && pen.n) {		// And once more, for the fun of it
		uint16_t lap = (frame + d * 50) % (POINTS + 300 - more(270));
		skater = lap > 0 && lap < POINTS;
		at = lap;
	}
	if (skater && at < done) {
		headingOf(pen, at - 1, hx, hy);
		px = pen.x[at - 1];
		py = pen.y[at - 1];
	} else if (skater) {
		headingOf(pen, done - 1, hx, hy);
		int32_t off = most(t - SKATED, 0);
		px = pen.x[done - 1] + off * off * 7;
		py = pen.y[done - 1] - off * 12;
	}
	int32_t swing = wave((uint8_t)((at < done ? frame : t) * 22));
	if (skater) {
		c.moves(pen, at, py - 350, py + 120, 100);
	} else {
		c.movesNot();
	}
	uint8_t look = c.look((uint8_t)(old ? flipFrom[d] : shapes[d]) | old << 8);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, old ? 0 : look, c.moved(y))) {
			continue;
		}
		int32_t far = (y - 122) * (y - 122) + 67 * 67, bend = wave((uint8_t)(y + d * 30)) / 30;
		int32_t cut1 = (d * WIDTH * 3 + y * 2 + bend + 83 * 8) % 83;
		c.clouds(y, 5, 13, d * WIDTH);
		for (int16_t x = 0; x < WIDTH; x++) {
			int32_t v = 78 + c.noise[x] / 8, along = x + d * WIDTH;
			bool first = cut1 < 2;
			cut1 += cut1 >= 80 ? 3 - 83 : 3;
			if (first || (along + y * 4 + wave((uint8_t)along) / 20) % 197 < 3) {
				v += 12;		// What earlier skaters left
			}
			c.pixels[x] = colors[least(v, 120)];
			if (far > 61 * 61 && far < 65 * 65) {
				c.dot(x, brightOf(d % 2 ? 0 : 5, 3), 3);
			}
			if (old && x > front + LONG / 2) {
				c.dot(x, 40, 3);		// Still wet
			}
			far += 2 * (x - 67) + 1;
		}
		if (pen.n && done > 0) {
			auto clip = [&]() {
				for (int16_t x = most(front + 6, 0); old && x < WIDTH; x++) {
					c.cover.at[x] = 0;
				}
			};
			c.cover.clear();
			pen.row(y, c.cover, 6, 8, 0, done);
			clip();
			c.paint(120);
			c.cover.clear();
			cut.row(y, c.cover, 0, 0, 0, done);
			clip();
			c.paint(126);
			c.cover.clear();
			cut.row(y, c.cover, 14, 16, 0, done);
			clip();
			for (int16_t x = c.cover.low; x < c.cover.high; x++) {
				if (c.cover.at[x] > 128) {
					c.dot(x, 146, 3);
				}
			}
		}
		if (old && front < WIDTH && y > 14 && y < 226) {		// The machine: hood, seat, tank, and brushes at the back
			const int32_t nose = front * 8, in = y < 22 ? (22 - y) * 10 : y > 218 ? (y - 218) * 10 : 0;
			c.span(nose + in, nose + LONG * 8 - in, brightOf(5, 2));
			c.span(nose + 60 + in, nose + LONG * 8 - 40 - in, brightOf(5, 3));
			c.span(nose + LONG * 8 - 24, nose + LONG * 8 + 30, y % 6 < 3 ? 160 : 176);
			if (y > 40 && y < 200) {
				c.span(nose + 30, nose + 90, WHITE);
			}
			if (y > 92 && y < 148) {
				c.span(nose + 130, nose + 260, 152);
				c.disc(nose + 200, 120 * 8, 120, y, brightOf(0, 3));
				c.disc(nose + 200, 120 * 8, 62, y, brightOf(1, 5));
			}
		}
		if (skater) {
			int32_t hip = py - 130, neck = py - 232;
			c.oval(px, py + 14, 90, 14, y, 60);
			c.cover.clear();
			c.line(px, py, px + 4, hip, 15, y);
			c.line(px + 4, hip, px - 90 - swing / 8, hip + 50 + swing / 8, 14, y);
			c.paint(154);
			c.cover.clear();
			c.line(px + 4, hip, px + 26, neck, 34, y);
			c.line(px + 20, neck + 24, px + 120, neck + 10 + swing / 6, 13, y);
			c.line(px + 20, neck + 24, px - 86, neck + 10 - swing / 6, 13, y);
			c.paint(brightOf(0, 3));
			c.cover.clear();
			c.line(px + 22, neck - 4, px - 70, neck - 20 + swing / 8, 11, y);
			c.paint(brightOf(2, 4));
			c.disc(px + 34, neck - 44, 40, y, brightOf(1, 5));
			c.oval(px + 32, neck - 66, 42, 26, y, brightOf(5, 2));
			c.cover.clear();
			c.line(px - 40, py + 8, px + 44, py + 8, 5, y);
			c.paint(152);
		}
		c.put(y);
	}
}

// ---- A wall that is asking for it ----

void LiveClock::drawSnowballs(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t BALLS = 32, SLID = 7, LAST = 18;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 112, 262, 250);
	from.trace(flipFrom[d], 67, 112, 262, 250);
	// One that misses, every now and then
	uint16_t every = 130 - more(105), clock = frame + d * 37, spare = clarity > 0 && t > LAST + 6 ? clock % every : 255;
	uint32_t aim = chance(clock / every, d + 60);
	int32_t missX = (12 + aim % 110) * 8, missY = (16 + (aim >> 8) % 180) * 8, slide = spare > 10 ? (spare - 10) * (spare - 10) / 3 : 0;
	if (spare < every - 3) {
		int32_t up = spare < 5 ? (5 - spare) * (5 - spare) * 80 : 0;
		c.moves(missY - 130 + least(up, 0), missY + slide + up + 160);
	} else {
		c.movesNot();
	}
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.still(LAST) && !(clarity > 0 && c.moved(y))) {
			continue;
		}
		int16_t course = y / 13, up = y % 13;
		Grain grain(y, d);
		int32_t along = d * WIDTH + (course & 1 ? 14 : 0) + 28, side = along % 28;
		uint32_t brick = chance(along / 28, course);
		for (int16_t x = 0; x < WIDTH; x++, along++, side++) {
			if (side == 28) {
				side = 0;
				brick = chance(along / 28, course);
			}
			uint32_t rough = grain.next(36);
			int32_t v = 22 + brick % 34 + rough % 9 + (up == 1 || side == 1 ? 12 : up > 10 ? -9 : 0);
			c.pixels[x] = colors[up == 0 || side == 0 ? 92 + rough % 6 : within(v, 0, 90)];
		}
		for (uint8_t old = 0; old < 2; old++) {
			const Pen &p = old ? from : pen;
			if (!p.n || (old && t >= SLID)) {
				continue;
			}
			for (uint8_t layer = 0; layer < 3; layer++) {
				for (uint8_t i = 0; i < BALLS; i++) {
					uint32_t s = chance(i, p.x[0] + p.y[POINTS - 1] + d);
					int32_t lands = 5 + s % 11, x = p.x[i * 3 + 1] + (int32_t)(s >> 4 & 31) - 16, at = p.y[i * 3 + 1] + (int32_t)(s >> 9 & 31) - 16, r = 76 + (s >> 14 & 23);
					if (old) {		// It lets go
						at += t * t * (14 + (s >> 20 & 15));
						r = r * (SLID - t) / SLID;
					} else if (t < lands) {
						int32_t left = lands - t;
						if (left < 4 && layer == 2) {		// On its way
							c.disc(x + ((s >> 24 & 1) ? 1 : -1) * left * 120, at + left * left * 80, 44 + left * 16, y, 148);
						}
						continue;
					} else if (t == lands) {
						r += 26;
					}
					if (size(at - y * 8) > r + 60) {
						continue;
					}
					if (layer == 0) {
						c.disc(x + 14, at + 20, r, y, 8);
					} else if (layer == 1) {
						c.disc(x, at, r, y, 128);
						for (uint8_t k = 0; k < 5; k++) {		// Its edge isn't round, and bits flew further
							uint8_t turn = k * 51 + (s >> 3);
							int32_t far = r + (k % 2 ? 26 : 2);
							c.disc(x + wave(turn) * far / 256, at + wave((uint8_t)(turn + 64)) * far / 256, k % 2 ? 13 : 30, y, 138);
						}
					} else {
						c.disc(x - 8, at - 10, r * 3 / 4, y, 149);
					}
				}
			}
		}
		if (spare < 5) {
			int32_t left = 5 - spare;
			c.disc(missX + (aim & 1 ? 1 : -1) * left * 120, missY + left * left * 80, 44 + left * 16, y, 148);
		} else if (spare < every - 3) {		// It slides down, and gets less
			int32_t r = most(66 - slide / 12, 0);
			c.disc(missX + 10, missY + slide + 14, r, y, 8);
			c.oval(missX, missY + slide, r, r + least(slide / 8, 30), y, 128);
			c.disc(missX - 6, missY + slide - 8, r * 3 / 4, y, 148);
		}
		if (y > 214) {
			for (int16_t x = 0; x < WIDTH; x++) {
				int32_t top = 226 + wave((uint8_t)(x + d * WIDTH)) / 50;
				if (y >= top) {
					c.pixels[x] = colors[150 - least((y - top) * 2, 24)];
				}
			}
		}
		c.put(y);
	}
}

// ---- One stroke of the brush ----

// How wide the brush is at a point: pressed down at first, lifted at the end
static int32_t pressed(uint8_t i) {
	return 66 + LiveClock::wave((uint8_t)(i * 5 + 30)) / 9 + (i < 8 ? (8 - i) * 4 : 0) - (i > 82 ? (i - 82) * 3 : 0);
}

static void brushed(const Pen &pen, const uint8_t *press, int16_t y, Cover &cover, uint8_t from, uint8_t to, int32_t more) {
	int32_t at = y * 8 + 4;
	for (uint8_t i = from; i < to; i++) {
		int32_t r = press[i] + more, away = size(at - pen.y[i]);
		if (away < r) {
			int32_t half = rootOf(r * r - away * away);
			cover.run(pen.x[i] - half, pen.x[i] + half);
		}
	}
}

void LiveClock::drawBrushstroke(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t PULLED = 6, WRITTEN = 17;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 114, 262, 250);
	from.trace(flipFrom[d], 67, 114, 262, 250);
	uint8_t done = pen.n ? doneOf(t, PULLED, WRITTEN) : 0;
	int16_t shift = t < PULLED && flipFrom[d] != NONE ? (t + 1) * (t + 1) * 7 : HEIGHT;		// The sheet before it is pulled away
	int32_t lifted = most(t - WRITTEN + 1, 0);
	uint8_t *press = (uint8_t *)(pens + 2);
	for (uint8_t i = 0; i < POINTS; i++) {
		press[i] = pressed(i) + more(38);
	}
	bool brush = done > 0 && lifted < 6;
	if (brush) {
		int32_t by = pen.y[done - 1] - lifted * 180;
		c.moves(pen, done, by - 800, by + 110, 130);
	} else {
		c.movesNot();
	}
	int32_t drunk = within(((int32_t)since[d] - PULLED) * 26 / 40, 0, 26);
	uint8_t look = c.look((uint8_t)shapes[d] | (t < PULLED) << 9), soaked = things[d][0];
	things[d][0] = drunk;
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, t < PULLED + 1 ? 0 : look, soaked != drunk || c.moved(y))) {
			continue;
		}
		bool before = y < HEIGHT - shift;
		int16_t line = before ? y + shift : y;
		uint8_t sheet = before ? flipFrom[d] : shapes[d];
		c.clouds(line, 3, sheet + d);
		int32_t in = line / 3, part = in % 9;		// Fibres
		bool fibre = chance(in / 9, line + sheet) % 37 == 0;
		for (int16_t x = 0; x < WIDTH; x++, part++) {
			if (part == 9) {
				part = 0;
				fibre = chance((x + in) / 9, line + sheet) % 37 == 0;
			}
			c.pixels[x] = colors[2 + c.noise[x] / 32 + (fibre ? 12 : 0)];
		}
		const Pen &p = before ? from : pen;
		uint8_t upTo = before ? POINTS : done;
		if (p.n && upTo > 0) {
			// The paper drinks
			c.cover.clear();
			brushed(p, press, line, c.cover, 0, upTo, before ? 26 : drunk);
			for (int16_t x = c.cover.low; x < c.cover.high; x++) {
				if (c.cover.at[x] > 40 && c.noise[x] > 60) {
					c.dot(x, 62, least((c.noise[x] - 40) / 24, 6));
				}
			}
			c.cover.clear();
			brushed(p, press, line, c.cover, 0, least(upTo, 62), 0);
			for (uint8_t i = 0; i < more(26); i++) {		// Splashes, off to a side
				uint32_t s = chance(i, sheet + d * 5);
				uint8_t from_ = s % POINTS;
				if (from_ < upTo) {
					int32_t off = 90 + (s >> 8 & 127), r = 6 + (s >> 15 & 15) * (s >> 19 & 1 ? 2 : 1), way = s >> 20;
					int32_t sx = p.x[from_] + wave((uint8_t)way) * off / 256, sy = p.y[from_] + wave((uint8_t)(way + 64)) * off / 256, away = size(line * 8 + 4 - sy);
					if (away < r) {
						int32_t half = rootOf(r * r - away * away);
						c.cover.run(sx - half, sx + half);
					}
				}
			}
			c.paint(190);
			if (upTo > 56) {		// It runs dry: streaks along the stroke
				c.cover.clear();
				brushed(p, press, line, c.cover, 56, upTo, 0);
				for (int16_t x = c.cover.low; x < c.cover.high; x++) {
					if (c.cover.at[x] > 60 && (chance((x * 2 + line) / 5, sheet) % 4 != 0 || chance(x, line / 6) % 3 == 0)) {
						c.dot(x, 176, c.cover.at[x] >> 5 | 1);
					}
				}
			}
		}
		if (t < PULLED && size(y - HEIGHT + shift) < 4) {
			for (uint16_t &pixel : c.pixels) {
				pixel = blend(pixel, colors[90], 4 - size(y - HEIGHT + shift));
			}
		}
		if (brush) {
			int32_t bx = pen.x[done - 1] + lifted * 50, by = pen.y[done - 1] - lifted * 180;
			c.cover.clear();
			c.line(bx + 60, by - 190, bx + 230, by - 760, 30, y);
			c.paint(brightOf(1, 1));
			c.cover.clear();
			c.line(bx + 54, by - 170, bx + 74, by - 236, 36, y);
			c.paint(60);
			for (int32_t k = 0; k < 9; k++) {
				c.disc(bx + k * 6, by - k * 19, 12 + k * 5 - (k > 6 ? (k - 6) * 6 : 0), y, 196);
			}
		}
		c.put(y);
	}
}

// ---- A mobile ----

void LiveClock::drawMobile(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	static const uint8_t hue[] = { 0, 5, 1, 4 };
	const int16_t TOP = 38, BAND = 45;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 128, 262, 250);
	from.trace(flipFrom[d], 67, 128, 262, 250);
	pen.thick(98);
	from.thick(98);
	int32_t tilt = wave((uint8_t)(frame / 2 + d * 40)) * (10 + more(18)) / 240;
	Cover shape;
	int16_t wides[4];
	bool changed[4], tilted = things[d][4] != (uint8_t)(tilt + 100) || t < 20;
	things[d][4] = tilt + 100;
	for (uint8_t b = 0; b < 4; b++) {
		int32_t turn = within((t - b * 2) * 128 / 10, 0, 128), wide = turn == 128 ? 256 : wave((uint8_t)(64 + turn));
		wides[b] = most(size(wide) - size(wave((uint8_t)(frame + b * 45 + d * 30))) * (28 + more(100)) / 256, 14) / 2 * 2;
		changed[b] = turn < 128 || things[d][b] != wides[b] / 2;
		things[d][b] = wides[b] / 2;
	}
	auto paintBand = [&](int16_t line, int16_t dx, bool shade) {		// What of this row is there, turned about the middle
		if (line < TOP || line >= TOP + 4 * BAND || (line - TOP) % BAND > BAND - 4) {
			return;
		}
		uint8_t b = (line - TOP) / BAND;
		int32_t turn = within((t - b * 2) * 128 / 10, 0, 128), wide = wides[b];
		bool old = turn < 64;
		shape.clear();
		(old ? from : pen).row(line, shape);
		c.cover.clear();
		int32_t step = 65536 / wide, half = 67 * wide / 256 + 1, at = (67 << 8) - half * step + 128;
		for (int16_t x = 67 + dx - half; x <= 67 + dx + half; x++, at += step) {
			if (x >= 0 && x < WIDTH && at >= 0 && at < WIDTH << 8 && shape.at[at >> 8]) {
				c.cover.at[x] = shape.at[at >> 8];
				c.cover.touch(x, x + 1);
			}
		}
		c.paint(shade ? 74 : brightOf(hue[b], wide > 150 ? 3 : 2), shade ? 4 : 8);
	};
	uint8_t look = c.look((uint8_t)shapes[d]);
	for (int16_t y = 0; y < HEIGHT; y++) {
		int16_t above = y - 9 - TOP;
		bool new_ = (y >= TOP && y < TOP + 4 * BAND && changed[(y - TOP) / BAND]) || (above >= 0 && above < 4 * BAND && changed[above / BAND]) || (y < 52 && tilted);
		if (c.same(y, look, new_)) {
			continue;
		}
		c.fill(y / 7);
		paintBand(y - 9, 9, true);
		c.cover.clear();		// Wires, a bar, and what keeps it level
		c.line(67 * 8, 0, 67 * 8, 20 * 8, 4, y);
		c.line(16 * 8, 20 * 8 + tilt * 3, 118 * 8, 20 * 8 - tilt * 3, 7, y);
		c.line(16 * 8, 20 * 8 + tilt * 3, 16 * 8, 34 * 8 + tilt * 3, 4, y);
		c.line(118 * 8, 20 * 8 - tilt * 3, 118 * 8, 30 * 8 - tilt * 3, 4, y);
		if (y >= 20 && y < TOP + 4 * BAND - 40) {
			c.cover.run(67 * 8 - 4, 67 * 8 + 4);
		}
		c.paint(84);
		c.disc(16 * 8, 40 * 8 + tilt * 3, 54, y, brightOf(2, 3));
		c.oval(118 * 8, 38 * 8 - tilt * 3, 36, 74, y, brightOf(0, 2));
		paintBand(y, 0, false);
		c.put(y);
	}
}

// ---- Nails and thread ----

// Where a band of light is that goes down now and then, in 1/8 pixel. The more often, the higher the slider.
int32_t LiveClock::gleamAt(uint8_t d) const {
	return clarity == 0 ? -2000 : (int32_t)((frame + d * 9) % (300 - more(230))) * 40 - 400;
}

struct Nails {
	static const uint8_t N = 32;
	int16_t x[2][N], y[2][N];
};

void LiveClock::drawStringart(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t OFF = 5, WOUND = 17;
	bool old = t < OFF && pointsOf(flipFrom[d]) != nullptr;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 120, 256, 252);
	Nails &nails = *(Nails *)(pens + 1);
	for (uint8_t i = 0; i < Nails::N && pen.n; i++) {
		int32_t hx, hy;
		uint8_t p = i * (POINTS - 1) / (Nails::N - 1);
		headingOf(pen, p, hx, hy);
		for (int8_t side = 0; side < 2; side++) {
			nails.x[side][i] = pen.x[p] + (side ? 1 : -1) * hy * 3 / 2;
			nails.y[side][i] = pen.y[p] - (side ? 1 : -1) * hx * 3 / 2;
		}
	}
	const uint8_t EACH = 5;
	int16_t all = (Nails::N - 1) * EACH, strings = !pen.n ? 0 : old ? all * (OFF - t) / OFF : within((t - OFF + 1) * all / (WOUND - OFF), 0, all);
	uint8_t hue = old ? hueFrom[d] : hues[d];
	int32_t gleam = gleamAt(d);
	c.moves(gleam - 26 * 8, gleam + 26 * 8);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.still(WOUND) && !(clarity > 0 && c.moved(y))) {
			continue;
		}
		c.clouds(y, 5, d + 30);
		Grain grain(y, d);
		for (int16_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[6 + c.noise[x] / 14 + grain.next(8)];
		}
		for (uint8_t layer = 0; layer < 2; layer++) {
			c.cover.clear();
			for (int16_t s = 0; s < strings; s++) {
				uint8_t i = s / EACH, way = s % EACH, j = way < 2 ? i + 1 : way < 4 ? least(i + 3, Nails::N - 1) : i;
				if ((way < 2) != (layer == 1) || jumps(pen, i * 3, j * 3)) {
					continue;
				}
				uint8_t a = way & 1, b = way == 4 ? 1 : a ^ 1;
				c.line(nails.x[a][i], nails.y[a][i], nails.x[b][j], nails.y[b][j], 5, y);
			}
			c.paint(brightOf(layer ? hue : hue + 1, layer ? 4 : 2));
			int32_t lit = 7 - size(y * 8 - gleam) / 28;
			if (lit > 0) {		// Light that runs over the threads
				c.paint(WHITE, lit);
			}
		}
		if (pen.n && strings > 0 && strings < all) {		// The thread that's still to come
			uint8_t i = strings / EACH;
			c.cover.clear();
			c.line(nails.x[0][i], nails.y[0][i], 135 * 8, 236 * 8, 5, y);
			c.paint(brightOf(hue, 4));
		}
		for (uint8_t i = 0; i < Nails::N && pen.n; i++) {
			for (uint8_t side = 0; side < 2; side++) {
				c.disc(nails.x[side][i] + 5, nails.y[side][i] + 8, 13, y, 0);
				c.disc(nails.x[side][i], nails.y[side][i], 12, y, 52);
				c.disc(nails.x[side][i] - 3, nails.y[side][i] - 3, 5, y, 60);
			}
		}
		c.put(y);
	}
}

// ---- Stained glass that the sun goes past ----

HOT_ONE void LiveClock::drawStainedsun(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t DARK = 6, LIT = 13;
	bool old = t < DARK;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 120, 256, 254);
	pen.thick(116);
	Pen &glass = pens[1] = pen;
	glass.thick(92);
	int32_t glow = old ? DARK - t : least(t - DARK, 6);		// 0 to 6: how much light comes through the digit
	const int32_t SIDE = 26;
	Cover lead;
	for (int16_t y = 0; y < HEIGHT; y++) {
		// The sun is slow. While the digit goes out or comes on that's every other row.
		if (!c.all && (t > LIT + 2 ? (y * 5 + frame / 2) % (8 - more(5)) != 0 : ((y ^ t / 2) & 1) != 0)) {
			continue;
		}
		lead.clear();
		c.cover.clear();
		pen.row(y, lead);
		glass.row(y, c.cover);
		// The panes this row can be in: each belongs to the nearest of these
		int32_t row = y / SIDE;
		int16_t px[3][8], dy[3][8];
		for (int8_t r = 0; r < 3; r++) {
			for (int8_t k = 0; k < 8; k++) {
				uint32_t s = chance(k + d * 5 + 3, row + r);
				px[r][k] = (k - 1) * SIDE + ((row + r) & 1 ? SIDE / 2 : 0) + (int32_t)(s % 17);
				int32_t down = (row + r - 1) * SIDE + (int32_t)(s >> 8) % 19 + 4 - y;
				dy[r][k] = down * down;
			}
		}
		int32_t far[12], steps[12];		// To each of them, squared: that goes up by an odd number, and that by 2
		uint8_t which[12], n = 0;
		int16_t block = 0;
		for (int16_t x = 0; x < WIDTH; x++, block--) {
			if (block == 0) {
				int8_t middle = x / SIDE + 1;
				block = SIDE;
				n = 0;
				for (int8_t r = 0; r < 3; r++) {
					for (int8_t k = most(middle - 2, 0); k <= least(middle + 1, 7); k++, n++) {
						int32_t dx = x - px[r][k];
						far[n] = dx * dx + dy[r][k];
						steps[n] = 2 * dx + 1;
						which[n] = (row + r) * 16 + k;
					}
				}
			}
			int32_t first = 1 << 20, second = first, pane = 0;
			for (uint8_t i = 0; i < n; i++) {
				int32_t f = far[i];
				if (f < first) {
					second = first;
					first = f;
					pane = i;
				} else if (f < second) {
					second = f;
				}
				far[i] = f + steps[i];
				steps[i] += 2;
			}
			pane = which[pane];
			// Lead between the panes, and around the digit
			bool in = c.cover.at[x] > 128, edge = second - first < 62 || (lead.at[x] > 100 && !in);
			if (edge) {
				c.pixels[x] = colors[second - first < 14 ? 14 : 5];
				continue;
			}
			uint32_t s = chance(pane, d + 70);
			// A few beams of it on every display, so that none is in the shade
			int32_t sun = wave((uint8_t)((x + d * WIDTH) * 2 + y - (frame >> 2) - frame * clarity / 100)) + wave((uint8_t)(y * 2 - x + 30)) / 2;
			int32_t grain = (chance(x / 2, y / 3) & 15) == 0 ? 1 : 0;
			int32_t shade;
			uint8_t hue;
			if (in) {
				uint8_t kind = ((pane >> 4) * 2 + (pane & 15) + d) % 5;		// In turn: by chance one digit would get all the yellow
				hue = kind == 0 ? 0 : kind < 3 ? 1 : 2;
				shade = least((3 + (sun > 150) + (sun > 290 - more(110))) * glow / 6 + grain, 5);
			} else {
				hue = s % 7 == 0 ? 3 : s % 7 < 4 ? 5 : s % 7 < 6 ? 4 : 6;
				shade = (sun > 90 ? 1 : 0) + (int32_t)(s >> 6 & 1);
			}
			c.pixels[x] = colors[brightOf(hue, within(shade, 0, 5))];
			if (!in) {
				c.dot(x, 0, 2);
			}
		}
		c.put(y);
	}
}

// ---- A poster ----

void LiveClock::drawSwiss(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	static const uint8_t inks[] = { 0, 5, 1, 3, 2, 4 };
	const uint8_t OUT = 6, IN = 15;
	const int16_t STRIP = 30;
	bool old = t < OUT && pointsOf(flipFrom[d]) != nullptr;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 128, 246, 238);
	pen.thick(124);
	uint32_t was = chance(hueFrom[d], 5), is = chance(hues[d], 5);
	int32_t k = gently(t, IN);
	auto from = [&](uint8_t shift, int32_t of, int32_t least) { int32_t a = (was >> shift) % of, b = (is >> shift) % of; return least + a + (b - a) * k / 256; };
	int32_t discX = from(3, 120, 8) * 8, discY = from(9, 180, 30) * 8, discR = from(14, 34, 26) * 8, slant = from(7, 200, 60), bar = from(18, 150, 40);
	discX += wave((uint8_t)(frame + d * 50)) * more(230) / 256;		// They wander about
	discY += wave((uint8_t)(frame + (frame >> 1) + d * 90)) * more(300) / 256;
	slant += wave((uint8_t)(frame + d * 70)) * more(50) / 256;
	uint8_t ink = inks[hues[d] % 6], other = inks[(hues[d] + 2) % 6];
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (clarity == 0 && c.still(IN + 3)) {
			break;
		}
		c.fill(3);
		int32_t to = (slant - y) * 8 + 60 * 8;		// Big flat shapes that slide over the grid
		c.span(0, to, brightOf(ink, 3));
		c.disc(discX, discY, discR, y, brightOf(other, 3));
		if (y >= bar && y < bar + 9) {
			c.span(0, WIDTH * 8, 3);
		}
		if (y >= 8 && y < 27 && (y - 8) % 5 < 2) {		// Small print
			for (uint8_t w = 0; w < 5; w++) {
				int32_t at = 9 + w * 12, wide = 5 + chance(w, (y - 8) / 5 + shapes[d]) % 6;
				c.span(at * 8, (at + wide) * 8, 44);
			}
		}
		int16_t strip = y / STRIP, side = strip & 1 ? 1 : -1;
		int32_t late = strip % 3, move = old ? (t + 1) * (t + 1) * 34 : t < IN ? most(IN - 3 + late - t, 0) : 0;
		if (!old) {
			move = move * move * 14;
		}
		c.cover.clear();
		pen.row(y, c.cover, side * least(move, 1300));
		c.paint(42);
		c.put(y);
	}
}

// ---- Marbles ----

// Where marbles end up in a groove, and how they get there: in at the top, down along the strokes, and those that go furthest first
struct Groove {
	static const uint8_t MOST = 26;
	int16_t far[POINTS];			// How long it takes to roll to each point, in 1/8 pixel: longer if it's uphill
	uint8_t from[POINTS], ends[MOST], many, top;

	// A colon is two holes: a marble for each
	bool holes = false;

	ONE_COPY void plan(const Pen &pen, int32_t wide, bool colon) {
		many = 0;
		holes = colon;
		if (colon) {
			many = 2;
			ends[0] = POINTS / 2;		// The lower one first
			ends[1] = 0;
			far[POINTS / 2] = middle(pen, POINTS / 2);
			far[0] = middle(pen, 0);
			return;
		}
		if (pen.n == 0) {
			return;
		}
		// In at the highest point, or at the end of a stroke that's as good as that
		top = 0;
		auto ending = [&](uint8_t i) { return i == 0 || i == POINTS - 1 || jumps(pen, i - 1, i) || jumps(pen, i, i + 1); };
		for (uint8_t i = 1; i < POINTS; i++) {
			top = pen.y[i] - (ending(i) ? 50 : 0) < pen.y[top] - (ending(top) ? 50 : 0) ? i : top;
		}
		for (uint8_t i = 0; i < POINTS; i++) {
			far[i] = 32000;
			from[i] = i;
		}
		far[top] = 0;
		auto roll = [&](uint8_t a, uint8_t b) {
			const int32_t dx = size(pen.x[a] - pen.x[b]), dy = pen.y[b] - pen.y[a], length = most(dx, size(dy)) + least(dx, size(dy)) * 3 / 8;
			const int32_t takes_ = far[a] + (dy > 0 ? length - dy / 4 : length + -dy / 2);
			if (far[a] < 32000 && takes_ < far[b]) {
				far[b] = takes_;
				from[b] = a;
				return true;
			}
			return false;
		};
		uint8_t across[24][2], crossings = 0;			// Where one stroke meets another
		for (uint8_t a = 0; a < POINTS; a++) {
			for (uint8_t b = a + 8; b < POINTS && crossings < 24; b++) {
				if (size(pen.x[a] - pen.x[b]) + size(pen.y[a] - pen.y[b]) < 44) {
					across[crossings][0] = a;
					across[crossings++][1] = b;
				}
			}
		}
		for (bool more_ = true; more_;) {
			more_ = false;
			for (uint8_t i = 1; i < POINTS; i++) {
				more_ |= !jumps(pen, i - 1, i) && roll(i - 1, i);
			}
			for (uint8_t i = POINTS - 1; i > 0; i--) {
				more_ |= !jumps(pen, i - 1, i) && roll(i, i - 1);
			}
			for (uint8_t k = 0; k < crossings; k++) {
				more_ |= roll(across[k][0], across[k][1]);
				more_ |= roll(across[k][1], across[k][0]);
			}
		}
		// The first goes as far as it can, and each next one as far as those before it leave room for
		uint32_t left[POINTS / 32] = { ~0u, ~0u, ~0u };
		while (many < MOST) {
			int32_t best = -1;
			for (uint8_t i = 0; i < POINTS; i++) {
				if ((left[i / 32] >> (i & 31) & 1) && far[i] < 32000 && (best < 0 || far[i] > far[best])) {
					best = i;
				}
			}
			if (best < 0) {
				return;
			}
			ends[many++] = best;
			for (uint8_t i = 0; i < POINTS; i++) {
				const int32_t dx = pen.x[i] - pen.x[best], dy = pen.y[i] - pen.y[best];
				if (dx * dx + dy * dy < wide * wide) {
					left[i / 32] &= ~(1u << (i & 31));
				}
			}
		}
	}

	static int16_t middle(const Pen &pen, uint8_t from) {
		int32_t all = 0;
		for (uint8_t i = 0; i < POINTS / 2; i++) {
			all += pen.y[from + i];
		}
		return all / (POINTS / 2);
	}

	// Where a marble is that has come this far on its way to its place. Less than nothing is above the groove.
	void at(const Pen &pen, uint8_t which, int32_t come, int16_t &x, int16_t &y) const {
		uint8_t p = ends[which];
		if (holes) {
			x = 67 * 8 + 4;
			y = least(come, far[p]);
			return;
		}
		if (come >= far[p]) {
			x = pen.x[p];
			y = pen.y[p];
			return;
		}
		if (come <= 0) {
			x = pen.x[top];
			y = pen.y[top] + come;
			return;
		}
		while (far[from[p]] > come) {
			p = from[p];
		}
		const uint8_t q = from[p];
		const int32_t part = come - far[q], all = most(far[p] - far[q], 1);
		x = pen.x[q] + (pen.x[p] - pen.x[q]) * part / all;
		y = pen.y[q] + (pen.y[p] - pen.y[q]) * part / all;
	}
};

void LiveClock::drawMarbles(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t FALLEN = 7, N = Groove::MOST, BEGINS = 4;
	const int32_t HOME = lives[d] < 40 ? 19 : takes(d, 74), WIDE_ = 134, DROP = 420;
	struct Room {
		Pen pen, from, floor;
		Groove groove;
		int16_t x[2 * N], at[2 * N];
	};
	static_assert(SCRATCH >= sizeof(Room), "Scenes need more memory");
	Room &r = *(Room *)c.scratch();		// Not on the stack: it's small
	Pen &pen = r.pen;
	int16_t *x = r.x, *at = r.at;
	bool old = t < FALLEN && pointsOf(flipFrom[d]) != nullptr;
	for (uint8_t i = 0; i < 2 * N; i++) {		// First the new ones, then those that were there
		at[i] = -2000;
	}
	if (old) {						// Its floor opened
		r.from.trace(flipFrom[d], 67, 122, 262, 250);
		r.groove.plan(r.from, WIDE_, flipFrom[d] == ':');
		for (uint8_t i = 0; i < r.groove.many; i++) {
			uint32_t s = chance(i, d);
			r.groove.at(r.from, i, 32000, x[N + i], at[N + i]);
			x[N + i] += ((int32_t)(s & 15) - 8) * t;
			at[N + i] += t * t * (34 + (s >> 4 & 15));
		}
	}
	pen.trace(old && t < BEGINS ? flipFrom[d] : shapes[d], 67, 122, 262, 250);
	pen.thick(94);
	r.floor = pen;
	r.floor.thick(76);
	if (t >= BEGINS && pen.n) {
		Groove &groove = r.groove;
		groove.plan(pen, WIDE_, shapes[d] == ':');
		// How far a marble has come after so many moments: faster and faster. The next one goes two moments later.
		const int32_t GO = 16, APART = 2 * GO;
		auto come = [&](int32_t moment) { return moment < 0 ? -2000 : (moment * 70 + moment * moment * 7 / GO) / GO - DROP; };
		int32_t all = GO;				// Until the last one is where it goes
		for (uint8_t i = 0; i < groove.many; i++) {
			while (come(all - i * APART) < groove.far[groove.ends[i]]) {
				all += GO / 2;
			}
		}
		for (uint8_t i = 0; i < groove.many; i++) {
			const int32_t end = groove.far[groove.ends[i]];
			int32_t now = t >= HOME ? end : come(all * (t - BEGINS + 1) / (HOME - BEGINS) - i * APART);
			if (now > end) {				// It knocks against the one before it, and comes back a little
				now = end - (t < HOME && now < end + 260 ? (260 - size(now - end - 130) * 2) / 12 : 0);
			}
			if (clarity > 0 && t > HOME && !groove.holes) {		// The board isn't quite level: they roll back and forth
				now = most(now - (256 + wave((uint8_t)(frame * 2 + d * 60))) * more(70) * least(end, 500) / (500 * 512), 0);
			}
			groove.at(pen, i, now, x[i], at[i]);
		}
	}
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (clarity == 0 && c.still(HOME)) {
			break;
		}
		c.clouds(y / 5, 4, 50, d * WIDTH);
		for (int16_t px = 0; px < WIDTH; px++) {
			int32_t ring = wave((uint8_t)(y * 3 + c.noise[px]));
			c.pixels[px] = colors[within(46 + ring / 12 + c.noise[px] / 16 + chance(px / 6, y) % 5, 0, 90)];
		}
		if (pen.n) {
			c.cover.clear();
			pen.row(y, c.cover, 9, 10);
			c.paint(90, 5);
			c.cover.clear();
			pen.row(y, c.cover);
			c.paint(93);
			c.cover.clear();
			r.floor.row(y, c.cover, 12, 14);
			c.paint(106);
		}
		for (uint8_t i = 0; i < 2 * N; i++) {
			if (size(at[i] - y * 8) > 100) {
				continue;
			}
			uint8_t hue = i % N * 3 + (i < N ? hues[d] : hueFrom[d]);
			c.disc(x[i] + 12, at[i] + 16, 64, y, 91);
			c.disc(x[i], at[i], 68, y, brightOf(hue, 1));
			c.disc(x[i] + 4, at[i] + 6, 54, y, brightOf(hue, 3));
			c.oval(x[i] + 14, at[i] + 22, 30, 24, y, brightOf(hue, 5));
			c.disc(x[i] - 24, at[i] - 26, 15, y, WHITE);
		}
		c.put(y);
	}
}

// ---- Needlework ----

void LiveClock::drawEmbroidery(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t PULLED = 6, SEWN = 18;
	bool old = t < PULLED && pointsOf(flipFrom[d]) != nullptr;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 116, 256, 246);
	pen.thick(88);
	Pen &guide = pens[1] = pen;
	guide.thick(6);
	uint8_t done = !pen.n ? 0 : old ? POINTS * (PULLED - t) / PULLED : doneOf(t, PULLED, SEWN), hue = old ? hueFrom[d] : hues[d];
	bool needle = pen.n && done > 0 && done < POINTS;
	int32_t nx = needle ? pen.x[done - 1] : 0, ny = needle ? pen.y[done - 1] : 0, poke = t & 1 ? 60 : 0;
	int32_t gleam = gleamAt(d);
	c.moves(gleam - 26 * 8, gleam + 26 * 8);
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.still(SEWN) && !(clarity > 0 && c.moved(y))) {
			continue;
		}
		for (int16_t x = 0; x < WIDTH; x++) {		// Over and under
			bool over = ((x / 2 + y / 2) & 1) != 0;
			c.pixels[x] = colors[34 + chance(over ? x / 2 : x / 2 + 500, over ? y / 9 : y / 2) % 12 + (over ? 8 : 0) - ((over ? y : x) & 1 ? 7 : 0)];
		}
		for (uint8_t i = 0; i < 2; i++) {		// Flowers in two corners
			int32_t fx = (i ? 16 : 119) * 8, fy = (i ? 222 : 18) * 8;
			c.cover.clear();
			c.line(fx, fy, fx + (i ? 130 : -130), fy + (i ? 40 : -30), 9, y);
			c.line(fx + (i ? 100 : -100), fy + (i ? 20 : -10), fx + (i ? 130 : -130), fy + (i ? -30 : 40), 14, y);
			c.paint(brightOf(3, 2));
			for (uint8_t k = 0; k < 5; k++) {
				c.disc(fx + wave((uint8_t)(k * 51)) * 46 / 256, fy + wave((uint8_t)(k * 51 + 64)) * 46 / 256, 30, y, brightOf(i ? 7 : 5, 3 + (k & 1)));
			}
			c.disc(fx, fy, 20, y, brightOf(2, 4));
		}
		if (pen.n) {
			if (!old) {		// Drawn on it first
				c.cover.clear();
				for (uint8_t i = 0; i < POINTS; i += 4) {
					guide.row(y, c.cover, 0, 0, i, i + 2);
				}
				c.paint(brightOf(4, 2), 6);
			}
			c.cover.clear();
			pen.row(y, c.cover, 8, 12, 0, done);
			c.paint(70, 4);
			c.cover.clear();
			pen.row(y, c.cover, 0, 0, 0, done);
			for (int16_t x = 0; x < WIDTH; x++) {
				uint8_t in = c.cover.at[x];
				if (in > (chance(x / 2, y / 3) & 127)) {		// Threads side by side, with a sheen that lies across
					int32_t thread = (x + y * 2) & 7, sheen = wave((uint8_t)(x * 4 - y * 2));
					int32_t lit = size(y * 8 - gleam) < 200 ? 1 + (size(y * 8 - gleam) < 100) : 0;
					c.pixels[x] = colors[brightOf(hue, within((thread == 0 ? 0 : thread == 1 || thread == 7 ? 2 : 3) + (sheen > 120 ? 1 : 0) + (thread > 2 && thread < 5 && sheen > 0 ? 1 : 0) + lit, 0, 5))];
				}
			}
		}
		if (needle) {
			c.cover.clear();
			c.line(nx + 220 - poke, ny - 270 + poke, 100 * 8, -40, 12, y);
			c.line(nx, ny, nx + 80 - poke, ny - 90 + poke, 10, y);
			c.paint(brightOf(hue, 3));
			c.cover.clear();
			c.line(nx + 24 - poke, ny - 30 + poke, nx + 230 - poke, ny - 280 + poke, 9, y);
			c.paint(126);
			c.cover.clear();
			c.line(nx + 212 - poke, ny - 258 + poke, nx + 224 - poke, ny - 272 + poke, 4, y);
			c.paint(100);
		}
		c.put(y);
	}
}

// ---- Ants ----

struct Crumb {
	int16_t x, y;
	int8_t way;		// Of the ant below it, or 0 if there's none
	uint8_t r;
};

void LiveClock::drawAnts(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t N = strokes != nullptr ? 84 : 34, all = takes(d, 60), TRIP = 12 + (all - 22) / 2;	// Crumbs, and how long it takes
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 118, 262, 246);
	from.trace(flipFrom[d], 67, 118, 262, 246);
	Crumb *crumbs = (Crumb *)(pens + 2);
	for (uint8_t i = 0; i < 2 * N; i++) {
		Crumb &m = crumbs[i];
		bool old = i >= N;
		const Pen &p = old ? from : pen;
		m = { 0, -2000, 0, 0 };
		uint32_t s = chance(i, d + p.x[3]);
		if (!p.n || (old && t > TRIP + 3)) {
			continue;
		}
		uint8_t place = i % N * (POINTS - 1) / (N - 1);
		int32_t x = p.x[place] + (int32_t)(s & 15) - 8, y = p.y[place] + (int32_t)(s >> 4 & 15) - 8, side = (s >> 8 & 1) ? 1 : -1, bx, by;
		beside(old ? flipFrom[d] : shapes[d], place, i % N * 97 + (chance(i, d + 40) & 0xff00), 40, bx, by);
		x += bx;
		y += by;
		int32_t away = old ? most(t - (int32_t)(s >> 9) % 4, 0) : most(10 + (int32_t)(s >> 9) % (all - 10) - t, 0);
		if (away >= TRIP) {
			continue;
		}
		m.r = (strokes != nullptr ? 32 : 38) + (s >> 13 & 15);
		m.x = x + side * away * 1180 / TRIP;
		m.y = y + (away ? wave((uint8_t)(away * 28 + s)) / 10 + away * ((int32_t)(s >> 17 & 31) - 16) * 9 / TRIP : 0);
		m.way = away == 0 ? 0 : old ? side : -side;
	}
	auto ant = [&](int32_t x, int32_t y, int32_t way, int16_t line) {
		int32_t dy = line * 8 + 4 - y;
		if (size(dy) > 60) {
			return;
		}
		int32_t step = wave((uint8_t)(frame * 38 + x)) / 14;
		c.cover.clear();
		for (int8_t leg = -1; leg < 2; leg++) {
			c.line(x + leg * 14, y, x + leg * 30 + (leg & 1 ? step : -step), y + 44, 4, line);
			c.line(x + leg * 14, y, x + leg * 30 - (leg & 1 ? step : -step), y - 44, 4, line);
		}
		c.line(x + way * 44, y, x + way * 70, y - 20, 3, line);
		c.line(x + way * 44, y, x + way * 70, y + 20, 3, line);
		c.paint(102);
		c.oval(x - way * 36, y, 26, 20, line, 100);
		c.oval(x, y, 18, 13, line, 104);
		c.disc(x + way * 34, y, 17, line, 100);
	};
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.still(all + 1) && y > 22 && y < 214) {
			continue;
		}
		for (int16_t x = 0; x < WIDTH; x++) {
			int32_t along = x + d * WIDTH, tile = chance(along / 45, y / 48);
			bool gap = along % 45 < 2 || y % 48 < 2;
			c.pixels[x] = colors[gap ? 58 : 14 + (tile & 15) + chance(x, y) % 6 + (along % 45 == 2 || y % 48 == 2 ? 6 : 0)];
		}
		for (uint8_t i = 0; i < 2 * N; i++) {
			const Crumb &m = crumbs[i];
			if (size(m.y - y * 8) > 90) {
				continue;
			}
			if (m.way) {
				ant(m.x, m.y + 30, m.way, y);
			}
			c.disc(m.x + 8, m.y + 12, m.r, y, 2);
			c.disc(m.x, m.y, m.r, y, 72 + i % 5 * 2);
			c.oval(m.x - 6, m.y - 7, m.r * 3 / 4, m.r * 5 / 8, y, 90 + i % 4 * 2);
			c.disc(m.x + 8, m.y + 6, 6, y, 66);
		}
		// Two columns that have work elsewhere, and one ant that knows better
		if (y > 216 || y < 22) {
			const int32_t LONG = WORLD + 60;
			int32_t home = y > 216 ? 228 * 8 : 11 * 8;
			const uint8_t many = 19 + more(28);
			for (uint8_t i = 0; i < many; i++) {
				int32_t x = ((int32_t)frame + i * LONG / many) % LONG - 30;
				ant((y > 216 ? x : WORLD - x) * 8 - d * PITCH * 8, home + (int32_t)(chance(i, 3) % 24) - 12, y > 216 ? 1 : -1, y);
			}
			if (y > 216) {
				ant((LONG - 30 - (int32_t)frame * 4 / 3 % LONG) * 8 - d * PITCH * 8, home - 44, -1, y);
			}
		}
		c.put(y);
	}
}

// ---- Washing day ----

void LiveClock::drawLaundry(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t OUT = 8, IN = 15;
	const int32_t ROPE = 30 * 8;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 128, 256, 238);
	from.trace(flipFrom[d], 67, 128, 256, 238);
	pen.thick(102);
	from.thick(102);
	Pen &hem = pens[2] = pen;
	hem.thick(80);
	int32_t came = t < IN ? -(IN - t) * (IN - t) * 7 : 0, gone = (t + 1) * (t + 1) * 24;
	// When it stops it swings on
	// Gusts come and go past all displays, none like the one before it
	int32_t gust = 150 + wave((uint8_t)(frame - d * 22)) * 3 / 8 + wave((uint8_t)((frame * 5 >> 3) - d * 31 + 90)) * 3 / 8 + wave((uint8_t)((frame * 23 >> 3) - d * 50)) / 8;
	gust = most(gust, 16) * (100 + more(75)) / 100;
	int32_t swing = gust * 2 / 5 - 40 + wave((uint8_t)(frame * 2 + d * 45)) * gust / 1100 + (t < 45 && t > 6 ? wave((uint8_t)((t - IN) * 14)) * (45 - t) / 50 : 0);
	uint8_t peg[2][2];
	for (uint8_t which = 0; which < 2; which++) {		// Where each is pegged: at the top, and further on
		const Pen &p = which ? from : pen;
		uint8_t top = 0, second = 255;
		for (uint8_t i = 1; i < p.n; i++) {
			top = p.y[i] < p.y[top] ? i : top;
		}
		for (uint8_t i = 0; i < p.n; i++) {
			if (size(p.x[i] - p.x[top]) > 200 && p.y[i] < p.y[top] + 60 && (second == 255 || p.y[i] < p.y[second])) {
				second = i;
			}
		}
		peg[which][0] = top;
		peg[which][1] = second;
	}
	auto pegs = [&](const Pen &p, int32_t dx, int16_t y) {
		for (uint8_t k = 0; k < 2 && p.n; k++) {
			uint8_t i = peg[&p == &from][k];
			if (i == 255) {
				break;
			}
			c.cover.clear();
			c.line(p.x[i] + dx, ROPE - 50, p.x[i] + dx, p.y[i] - 20, 17, y);
			c.paint(116);
			c.cover.clear();
			c.line(p.x[i] + dx, ROPE - 30, p.x[i] + dx, p.y[i] - 24, 3, y);
			c.paint(102);
		}
	};
	int16_t cloudX[4];
	for (uint8_t i = 0; i < 4; i++) {
		cloudX[i] = ((int32_t)frame / 6 + i * 233) % (DISPLAYS * WIDTH + 100) - 50 - d * WIDTH;
	}
	for (int16_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, y < 10 || y > 234 ? 255 : 0)) {
			continue;
		}
		c.fill(least(y / 4, 59));
		if (y > 20 && y < 120) {
			for (uint8_t i = 0; i < 4; i++) {
				int32_t cx = cloudX[i], cy = 48 + i * 17;
				if (cx < -30 || cx > WIDTH + 30 || size(y - cy) > 16) {
					continue;
				}
				c.oval(cx * 8, cy * 8, 26 * 8, 7 * 8, y, 90);
				c.oval((cx - 6) * 8, (cy - 6) * 8, 13 * 8, 9 * 8, y, 96);
			}
		}
		if (y > 196) {
			Grain grain(y, d);
			for (int16_t x = 0; x < WIDTH; x++) {
				int32_t along = x + d * WIDTH, far = 208 + wave((uint8_t)(along / 2)) / 40, near = 224 + wave((uint8_t)(along + 60)) / 50;
				if (y > near) {
					c.pixels[x] = colors[66 + grain.next(5)];
				} else if (y > far) {
					c.pixels[x] = colors[76];
				}
			}
		}
		c.cover.clear();
		c.line(0, ROPE, WIDTH * 8, ROPE, 6, y);
		c.paint(104);
		int32_t hang = most(y - 40, 0), blow = swing * hang / 160 + (wave((uint8_t)(y * 2 - frame * 6 + d * 30)) * 3 + wave((uint8_t)(y * 5 - frame * 9 + d * 70))) * gust / 256 * hang / 9000;
		if (from.n && t < OUT) {
			c.cover.clear();
			from.row(y, c.cover, blow + gone * 5 / 6);
			c.paint(brightOf(hueFrom[d], 3));
			pegs(from, gone, y);
		}
		if (pen.n && (t > 3 || !from.n)) {
			c.cover.clear();
			pen.row(y, c.cover, blow + came);
			c.paint(brightOf(hues[d], 2));
			c.cover.clear();
			hem.row(y, c.cover, blow + came);
			c.paint(brightOf(hues[d], 3));
			if (y / 7 % 3 == 0) {		// Striped
				c.paint(98, 6);
			}
			pegs(pen, came, y);
		}
		c.put(y);
	}
}

// ---- Breakfast ----

void LiveClock::drawToaster(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t DOWN = 5, POPS = 8, UP = 17;
	const int16_t SLOT = 178;
	static const int16_t jump[UP - POPS] = { 120, 50, 0, -16, -22, -18, -9, 2, 3 };
	bool old = t < DOWN && pointsOf(flipFrom[d]) != nullptr;
	bool toast = old || (t >= POPS && pointsOf(shapes[d]) != nullptr);
	int32_t down = old ? t * t * 11 + t * 4 : t < POPS ? 200 : t < UP ? jump[t - POPS] : 0;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0];
	pen.trace(old ? flipFrom[d] : shapes[d], 67, 104, 244, 176);
	pen.thick(76);
	Pen &burnt = pens[1] = pen;
	burnt.thick(58);
	bool hot = t < POPS + 3;
	int16_t shake = t == POPS || t == POPS + 2 ? 6 : t == POPS + 1 ? -6 : 0;
	auto slice = [&](int16_t line, int32_t in, uint8_t i) {		// Bread, this much smaller all around
		int32_t at = line * 8, left = 13 * 8 + in, right = 121 * 8 - in;
		c.oval(42 * 8, 44 * 8, 29 * 8 - in, 24 * 8 - in, at < 46 * 8 ? line : -100, i);
		c.oval(92 * 8, 44 * 8, 29 * 8 - in, 24 * 8 - in, at < 46 * 8 ? line : -100, i);
		if (at >= 24 * 8 + in && at < 46 * 8) {
			c.span(44 * 8, 90 * 8, i);
		}
		if (at >= 44 * 8 && at < 60 * 8) {
			c.span(left + (at - 44 * 8) / 3, right - (at - 44 * 8) / 3, i);
		} else if (at >= 60 * 8) {
			c.span(left + 42, right - 42, i);
		}
	};
	// It gets darker all the time it's there: from white bread to nearly black
	int32_t done = old ? 255 : t < UP ? 0 : lifeOf(d), shade = 90 - done * 26 / 256, crust = 58 - done * 14 / 256;
	bool smokes = done > 200 && !old && lives[d] > 100;
	uint8_t look = c.look((uint8_t)shapes[d] | shade << 8);
	// The wires inside it never go quite cold: a glow that comes and goes in ten seconds. 0 to 17.
	int32_t ember = hot ? 17 : 7 + more(5) + wave((uint8_t)(frame + d * 43)) * (6 + more(4)) / 256;
	ember = within(ember, 0, 17);
	bool glows = things[d][0] != ember;
	things[d][0] = ember;
	uint8_t steam = 3 + more(5);
	for (int16_t y = 0; y < HEIGHT; y++) {
		bool warm = y > SLOT - 34 && y < SLOT + 2;
		if (c.same(y, t < UP + 1 || (y < 34 && (t < 61 || clarity > 0 || smokes)) ? 0 : look, warm && glows)) {
			continue;
		}
		int32_t tile = d * WIDTH / 34, part = d * WIDTH % 34, light = 16 + chance(tile, y / 34) % 6 + (y % 34 == 1 ? 8 : 0);
		for (int16_t x = 0; x < WIDTH; x++, part++) {		// Tiles
			if (part == 34) {
				part = 0;
				light = 16 + chance(++tile, y / 34) % 6 + (y % 34 == 1 ? 8 : 0);
			}
			c.pixels[x] = colors[part < 1 || y % 34 < 1 ? 36 : light + (part == 1 && y % 34 != 1 ? 8 : 0)];
		}
		if (!old && t > POPS + 2 && (t < 60 || clarity > 0) && y < 34) {		// It's hot
			for (uint8_t i = 0; i < steam; i++) {
				int32_t x = (36 + i * 62 / (steam - 1)) * 8 + wave((uint8_t)(y * 7 + frame * 9 + i * 80)) / 8;
				for (int16_t k = x / 8 - 2; k < x / 8 + 3; k++) {
					c.dot(k, 180, y / 12);
				}
			}
		}
		if (smokes && y < 34) {		// And then it smokes
			for (uint8_t i = 0; i < 3; i++) {
				int32_t x = (40 + i * 27) * 8 + wave((uint8_t)(y * 5 + frame * 6 + i * 90)) / 5;
				for (int16_t k = x / 8 - 5; k < x / 8 + 6; k++) {
					c.dot(k, 118, least((done - 196) / 14, 4) * (6 - size(k - x / 8)) / 6 + 1);
				}
			}
		}
		if (toast && y < SLOT) {
			int16_t line = y - down;
			slice(line, 0, crust);
			slice(line, 34, most(shade - 5, 62));		// It burns from its edge
			slice(line, 90, most(shade - 2, 62));
			slice(line, 150, shade);
			c.clouds(line + 512, 3, shapes[d]);
			for (int16_t x = 20; x < 115 && line > 28; x++) {
				if (c.noise[x] > 150) {
					c.dot(x, most(shade - 8, 61), 3);
				}
			}
			c.cover.clear();
			pen.row(y, c.cover, 0, down * 8);
			c.paint(106, 5);
			c.cover.clear();
			burnt.row(y, c.cover, 0, down * 8);
			c.paint(95);
		}
		if (warm) {		// Warm light on what's above the slot
			int32_t near = 34 - (SLOT - y), part = least(near * near * (ember + 3) / 3800, 5);
			for (int16_t x = 14; part > 0 && x < 121; x++) {
				c.dot(x, 183 + ember * 15 / 17, most(part - (size(x - 67) > 44), 0));
			}
		}
		if (y >= SLOT - 5) {
			int32_t in = y < SLOT + 6 ? (SLOT + 6 - y) * 5 : y > 226 ? (y - 226) * 4 : 0, left = 5 * 8 + in + shake * 4, right = 130 * 8 - in + shake * 4;
			if (y < 233) {
				int32_t deep = y - SLOT, v = deep < 2 ? 150 : deep < 9 ? 176 : deep < 30 ? 158 - deep : deep < 34 ? 120 : 126 + deep / 2;
				c.span(left, right, v);
				c.span(left + 40, left + 70, 180);
				if (deep > 34 && deep < 44) {
					c.disc(24 * 8 + shake * 4, (SLOT + 39) * 8, 36, y, hot ? brightOf(0, 4) : 116);
				}
				if (y < SLOT + 1 && y > SLOT - 5) {
					c.span(14 * 8, 120 * 8, 111);
					c.span(16 * 8, 118 * 8, 181 + within(ember - size(y - SLOT + 2) * 2, 0, 17));		// The wires
					if (toast) {
						c.span(22 * 8, 112 * 8, y < SLOT - 2 ? 52 : 181 + ember / 2);
					}
				}
				int16_t lever = t < POPS ? SLOT + 34 : SLOT + 14;
				if (size(y - lever) < 4) {
					c.span(116 * 8, 134 * 8, 113);
				}
			} else {
				c.fill(y < 235 ? 111 : 58);
				if (y < 236) {
					c.span(14 * 8, 26 * 8, 112);
					c.span(108 * 8, 120 * 8, 112);
				}
			}
		}
		c.put(y);
	}
}

// ---- A painter with a relaxed view on work ----

void LiveClock::drawPainter(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t WHITED = 5, PAINTED = 18;
	const int32_t FLOOR = 216 * 8;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &pen = pens[0], &from = pens[1];
	pen.trace(shapes[d], 67, 108, 256, 242);
	from.trace(flipFrom[d], 67, 108, 256, 242);
	pen.thick(88);
	from.thick(88);
	uint8_t done = pen.n ? doneOf(t, WHITED, PAINTED) : 0;
	bool works = done > 0 && t < PAINTED + 1, sleeps = !works;
	int32_t rx = works ? pen.x[done - 1] : 0, ry = works ? pen.y[done - 1] : 0, side = rx > 67 * 8 ? -1 : 1;
	// Where his feet are: on the ladder, or he sits on the floor
	int32_t mx = works ? within(rx + side * 170, 90, 126 * 8) : 104 * 8, my = works ? least(ry + 130, FLOOR) : FLOOR, breath = wave((uint8_t)(frame * 3 + d * 50)) * (5 + more(9)) / 256;
	uint8_t hue = hues[d];
	const uint8_t MANY = 3 + more(4), APART = 102 / MANY;
	int32_t zs[7];
	for (uint8_t i = 0; i < 7; i++) {
		zs[i] = i < MANY ? FLOOR - 230 - (frame + i * APART + d * 20) % 102 * 8 : -2000;
	}
	bool breathed = things[d][0] != (uint8_t)(breath + 20);
	things[d][0] = breath + 20;
	if (works) {
		c.moves(pen, done, least(ry, my - 220) - 80, FLOOR + 60, 116);
	} else {
		c.movesNot();
	}
	uint8_t look = c.look((uint8_t)shapes[d] | hue << 8 | works << 16);
	for (int16_t y = 0; y < HEIGHT; y++) {
		bool snores = false;
		for (int32_t z : zs) {
			snores |= sleeps && y > 90 && size(z - y * 8) < 52;
		}
		if (c.same(y, t < WHITED || snores ? 0 : look, c.moved(y) || (breathed && y > 185))) {
			continue;
		}
		c.clouds(y, 5, 60, d * WIDTH);
		for (int16_t x = 0; x < WIDTH; x++) {
			c.pixels[x] = colors[y > 215 ? 74 + (y - 215) / 3 + (chance((x + d * WIDTH) / 30, y / 6) % 4) - (y % 6 == 0 ? 4 : 0) : y > 209 ? 12 : 10 + c.noise[x] / 30];
		}
		if (from.n && t < WHITED) {
			c.cover.clear();
			from.row(y, c.cover);
			c.paint(brightOf(hueFrom[d], 3), 7 - t * 7 / WHITED);
		}
		if (done > 0) {
			c.cover.clear();
			pen.row(y, c.cover, 0, 0, 0, done);
			c.paint(brightOf(hue, 3));
			c.cover.clear();		// Wet
			pen.row(y, c.cover, -12, -14, 0, done);
			for (int16_t x = c.cover.low; x < c.cover.high; x++) {
				if (c.cover.at[x] > 200 && chance((x + y) / 3, 5) % 4 == 0) {
					c.dot(x, brightOf(hue, 4), 4);
				}
			}
		}
		if (works) {
			c.cover.clear();
			c.line(mx - 40, my - 10, mx - 40, FLOOR, 8, y);
			c.line(mx + 40, my - 10, mx + 40, FLOOR, 8, y);
			for (int32_t rung = my + 10; rung < FLOOR; rung += 72) {
				c.line(mx - 40, rung, mx + 40, rung, 6, y);
			}
			c.paint(46);
			c.cover.clear();
			c.line(mx - 18, my, mx - 12, my - 76, 14, y);
			c.line(mx + 18, my, mx + 12, my - 76, 14, y);
			c.paint(brightOf(5, 1));
			c.cover.clear();
			c.line(mx, my - 76, mx, my - 140, 30, y);
			c.paint(brightOf(5, 3));
			c.cover.clear();
			c.line(mx - side * 10, my - 136, rx + side * 44, ry - 4, 9, y);
			c.paint(28);
			c.cover.clear();
			c.line(rx + side * 44, ry - 4, rx + side * 8, ry, 5, y);
			c.paint(62);
			c.cover.clear();
			c.line(rx, ry - 52, rx, ry + 52, 22, y);
			c.paint(brightOf(hue, 4));
			c.disc(mx, my - 184, 34, y, 26);
			c.oval(mx, my - 204, 40, 18, y, 94);
		} else if (sleeps && y > 90) {
			c.cover.clear();		// A bucket to lean on
			c.line(128 * 8, FLOOR - 110, 126 * 8, FLOOR, 56, y);
			c.paint(64);
			c.oval(127 * 8, FLOOR - 150, 62, 14, y, brightOf(hue, 3));
			c.cover.clear();
			c.line(mx - 10, FLOOR - 20, mx - 180, FLOOR - 14, 17, y);
			c.line(mx - 180, FLOOR - 40, mx - 186, FLOOR - 8, 14, y);
			c.paint(brightOf(5, 1));
			c.cover.clear();
			c.line(mx, FLOOR - 28, mx + 40, FLOOR - 104 - breath, 38, y);
			c.paint(brightOf(5, 3));
			c.cover.clear();
			c.line(mx + 26, FLOOR - 90 - breath, mx - 40, FLOOR - 50, 10, y);
			c.paint(28);
			c.disc(mx + 44, FLOOR - 154 - breath, 36, y, 26);
			c.oval(mx + 30, FLOOR - 172 - breath, 44, 18, y, 94);
			for (uint8_t i = 0; i < MANY && pen.n + t > 0; i++) {		// z z z
				int32_t up = (frame + i * APART + d * 20) % 102, zx = mx - 10 + wave((uint8_t)(up * 3)) / 10 - up, zy = FLOOR - 230 - up * 8, s = 10 + up / 5;
				if (size(zy - y * 8) > s + 6) {
					continue;
				}
				c.cover.clear();
				c.line(zx - s, zy - s, zx + s, zy - s, 5, y);
				c.line(zx + s, zy - s, zx - s, zy + s, 5, y);
				c.line(zx - s, zy + s, zx + s, zy + s, 5, y);
				c.paint(62, within((102 - up) / 8, 0, 8));
			}
		}
		c.put(y);
	}
}

// ---- All of them ----

void LiveClock::drawMore(Canvas &c) {
	static_assert(SCRATCH >= 3 * sizeof(Pen) + 2 * 34 * sizeof(Crumb) && SCRATCH >= 3 * sizeof(Pen) + sizeof(Canvas::Snowfall) + 2 * sizeof(Cover) && SCRATCH >= sizeof(Pen) + sizeof(Nails), "Scenes need more memory");
	switch (style) {
		case SNOWDRIFT: drawSnowdrift(c); break;
		case BIRDTRACKS: drawBirdtracks(c); break;
		case SNOWPLOUGH: drawSnowplough(c); break;
		case FROSTWIPE: drawFrostwipe(c); break;
		case ICERINK: drawIcerink(c); break;
		case SNOWBALLS: drawSnowballs(c); break;
		case BRUSHSTROKE: drawBrushstroke(c); break;
		case MOBILE: drawMobile(c); break;
		case STRINGART: drawStringart(c); break;
		case STAINEDSUN: drawStainedsun(c); break;
		case SWISS: drawSwiss(c); break;
		case MARBLES: drawMarbles(c); break;
		case EMBROIDERY: drawEmbroidery(c); break;
		case ANTS: drawAnts(c); break;
		case LAUNDRY: drawLaundry(c); break;
		case TOASTER: drawToaster(c); break;
		case PAINTER: drawPainter(c); break;
		default: drawNight(c); break;
	}
}
