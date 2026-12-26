#include "LiveCanvas.h"

/*
 * Four scenes that time itself changes, see LiveScenes.cpp. How far a digit is on its way to the next one comes from lifeOf():
 * the longer it's there, the colder the metal and the more grows on the stone.
 */

// The clock itself says how long each digit has been there: with 14:37:26 the 7 came 26 seconds ago, and goes in 34. What else
// is on the displays, such as hours and minutes with a colon, is as old as it's been seen to be.
int32_t LiveClock::lifeOf(uint8_t d, int32_t *of) const {
	bool time = shapes[2] < '6' && shapes[4] < '6';
	for (char s : shapes) {
		time = time && s >= '0' && s <= '9';
	}
	int32_t at = 0, all = 1;
	if (time) {
		for (uint8_t k = DISPLAYS - 1; k > d; k--) {
			at += (shapes[k] - '0') * all;
			all *= k & 1 ? 10 : 6;
		}
		all = d == 0 && shapes[0] == '2' ? 4 * 3600 : all;		// Until midnight
		at = at * 64 + least(since[DISPLAYS - 1] * 256 / speed, 63);		// 25 frames a second, at full speed
	} else {
		all = most(lives[d] / 25, 1);
		at = since[d] * 64 / 25;
	}
	if (of != nullptr) {
		*of = all;
	}
	return least(at * 4 / all, 255);
}

// Which displays will change at the next second, from the left: the first of them. The last one if that can't be said.
uint8_t LiveClock::nextToChange() const {
	uint8_t k = DISPLAYS - 1;
	while (k > 1 && shapes[k] == (k & 1 ? '9' : '5')) {
		k--;
	}
	return k == 1 && (shapes[1] == '9' || (shapes[0] == '2' && shapes[1] == '3')) ? 0 : k;
}

void LiveClock::setTimeColors() {
	if (style > OVERGROWN) {
		setHauntedColors();
		return;
	}
	switch (style) {
		case STILLWATER: {	// The bottom of the pool, and the pale stones of the digits from 100
			static const Tone tones[] = { { 0, 0, 3, 8 }, { 30, 2, 24, 38 }, { 60, 8, 66, 82 }, { 99, 96, 206, 206 }, { 100, 6, 50, 64 }, { 130, 84, 176, 172 }, { 165, 206, 240, 220 }, { 199, 255, 255, 250 } };
			mixTones(colors, tones);
			break;
		}
		case WATERWORM: {	// The room, digits from 60, and water from 100
			static const Tone tones[] = { { 0, 0, 3, 7 }, { 30, 5, 30, 42 }, { 50, 52, 118, 128 }, { 59, 160, 214, 206 }, { 60, 60, 26, 8 }, { 80, 232, 140, 44 }, { 99, 255, 226, 150 }, { 100, 2, 34, 58 }, { 130, 16, 104, 150 }, { 160, 76, 190, 222 }, { 199, 255, 255, 255 } };
			mixTones(colors, tones);
			break;
		}
		default: {	// OVERGROWN: dusk, soil from 40, stone from 60, leaves from 100, wood from 140, what's bright from 160
			static const Tone tones[] = { { 0, 3, 6, 14 }, { 39, 18, 40, 48 }, { 40, 5, 8, 6 }, { 59, 30, 40, 22 }, { 60, 34, 38, 44 }, { 80, 112, 116, 118 }, { 99, 196, 194, 184 }, { 100, 10, 44, 18 }, { 120, 44, 128, 42 },
				{ 139, 156, 220, 88 }, { 140, 40, 28, 16 }, { 159, 104, 76, 42 }, { 160, 210, 150, 30 }, { 180, 255, 226, 110 }, { 199, 255, 255, 250 } };
			mixTones(colors, tones);
		}
	}
}

// ---- A dark pool, with the digits on its bottom ----

// The motes are the drops here: x from the left of all displays, y how long ago in frames, to where from above. The one after
// them swims: x in 1/8 pixel, y from above, phase which way, to how long until the next lap.
static const uint8_t DROPS = 18, CALM = 96, SWIMMER = DROPS;
// Of the worm: its joints from the head on, in 1/8 pixel, and what it's up to: x which way it looks, y how far its mouth is
// open, phase how long ago it swallowed
static const uint8_t JOINTS = 14, MIND = JOINTS;

void LiveClock::changeTime(uint8_t d) {
	things[d][0] = 0;		// The worm has all of it to eat, from which side it says when it's there
	things[d][1] = 0;
	if (style != STILLWATER) {
		return;
	}
	static const uint8_t weight[DISPLAYS] = { 230, 210, 190, 170, 140, 110 };
	drop(d * PITCH + 42 + random(50), 60 + random(120), weight[d]);
}

void LiveClock::drop(int16_t x, int16_t y, uint8_t much) {
	Mote *oldest = motes;
	for (uint8_t i = 1; i < DROPS; i++) {
		oldest = motes[i].y > oldest->y ? motes + i : oldest;
	}
	*oldest = { x, 0, much, 0, y };
}

void LiveClock::beginTime() {
	for (Mote &m : motes) {
		m = { 0, CALM, 0, 0, 0 };
	}
	if (style == WATERWORM) {
		for (uint8_t i = 0; i < JOINTS; i++) {
			motes[i] = { (int16_t)(-500 - i * 170), 118 * 8, 0, 0, 0 };
		}
		motes[MIND] = { 8, 0, 255, 0, 0 };
	} else {
		motes[SWIMMER] = { -80 * 8, 120, 0, 0, 50 };
	}
}

void LiveClock::stepTime() {
	if (style == STILLWATER) {
		for (uint8_t i = 0; i < DROPS; i++) {
			motes[i].y += motes[i].y < CALM ? 1 : 0;
		}
		swim();
		if (frame % 64 == 0) {			// And now and then something drips, anywhere
			drop(random(DISPLAYS) * PITCH + random(WIDTH), 30 + random(180), 70 + random(110));
		}
	} else if (style == WATERWORM) {
		moveWorm();
	}
}

// Someone does lengths, from one end of the pool to the other and back
void LiveClock::swim() {
	Mote &m = motes[SWIMMER];
	if (m.to > 0) {
		m.to--;
		return;
	}
	int32_t way = m.phase ? -1 : 1;
	uint8_t stroke = frame * 7;
	m.x += way * (28 + wave((uint8_t)(stroke * 2)) / 64);		// A little faster with each arm
	if (stroke % 128 < 7) {										// A hand goes in
		drop(m.x / 8 + way * 52, m.y + (stroke < 128 ? -18 : 18), 72 + more(60));
	}
	if ((way > 0 && m.x > (WORLD + 110) * 8) || (way < 0 && m.x < -110 * 8)) {
		m.phase ^= 1;
		m.y = 70 + random(100);
		m.to = 30 + random(60);
	}
}

HOT_ONE void LiveClock::drawStillwater(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t SUNK = 6, NODE = 5, ACROSS = WIDTH / NODE + 2, DOWN = HEIGHT / NODE + 2;
	const int32_t BODY = 46;
	char glyph = t < SUNK ? flipFrom[d] : shapes[d];
	if (flipDrawn[d] != glyph || !masked[d]) {
		flipDrawn[d] = glyph;
		bendWire(d, glyph);
	}
	const uint8_t *wire = wireOf(d);
	int32_t body = pointsOf(glyph) == nullptr ? -60 : t < SUNK ? BODY - (t + 1) * 9 : least((t - SUNK + 1) * 7, BODY);

	// How the surface leans, and how much light it gathers, at points 5 pixels apart
	struct Node {
		int8_t x, y, light;
	};
	Node *nodes = (Node *)c.scratch();
	uint8_t *stones = (uint8_t *)(nodes + ACROSS * DOWN), *away = stones + 12 * 18, *base = away + WIDTH;
	const Mote &body_ = motes[SWIMMER];		// Someone swims, and this is the shadow on the bottom
	int32_t swims = body_.x / 8 - d * PITCH, way = body_.phase ? -1 : 1, lane = body_.y;
	bool here = swims > -90 && swims < WIDTH + 90;
	uint8_t stroke = frame * 7;
	static_assert(SCRATCH >= (WIDTH / 5 + 2) * (HEIGHT / 5 + 2) * 3 + 12 * 18 + WIDTH + 256, "Scenes need more memory");
	uint8_t from[DOWN], to[DOWN];		// Between which of them the water moves, in each row
	int32_t breeze = more(22);
	uint16_t now = (frame + d) / 4 * 4;		// A breeze moves slowly, so that's often enough
	__builtin_memset(nodes, 0, ACROSS * DOWN * sizeof(Node));
	for (int32_t r = 0; breeze > 0 && r < DOWN; r++) {
		for (int32_t k = 0; k < ACROSS; k++) {
			int32_t x = d * WIDTH + k * NODE, y = r * NODE;
			nodes[r * ACROSS + k] = { (int8_t)(wave((uint8_t)(x * 2 + y + now * 2)) * breeze / 1536), (int8_t)(wave((uint8_t)(y * 3 - x + now * 3)) * breeze / 1536),
				(int8_t)(wave((uint8_t)(x * 3 - y * 2 + now * 3)) * breeze / 512) };
		}
	}
	for (uint8_t i = 0; i < DROPS; i++) {
		const Mote &m = motes[i];
		int32_t lasts = 26 + m.phase * 70 / 256;		// A small drop is soon forgotten
		if (m.y >= lasts) {
			continue;
		}
		int32_t front = m.y * 5 / 2 + 4, much = m.phase * (lasts - m.y) / lasts, left = m.x - d * PITCH;
		int32_t k0 = most((left - front) / NODE, 0), k1 = least((left + front) / NODE + 1, ACROSS - 1), r0 = most((m.to - front) / NODE, 0), r1 = least((m.to + front) / NODE + 1, DOWN - 1);
		int32_t inner = most(front - 74, 0);
		for (int32_t r = r0; r <= r1; r++) {
			int32_t dy = r * NODE - m.to;
			for (int32_t k = k0; k <= k1; k++) {
				int32_t dx = k * NODE - left, square = dx * dx + dy * dy;
				if (square > front * front || square < inner * inner) {
					continue;
				}
				int32_t far = rootOf(square), behind = front - far;		// Three waves, 26 pixels long
				int32_t part = much * (behind < 18 ? behind * 3 + 6 : 78 - behind) >> 6;
				uint8_t turn = behind * 10;
				int32_t lean = wave(turn) * part >> 8;
				Node &n = nodes[r * ACROSS + k];
				far = most(far, 1) * 6;
				n.x = within(n.x + lean * dx / far, -40, 40);			// In 1/4 pixel
				n.y = within(n.y + lean * dy / far, -40, 40);
				n.light = within(n.light + (wave((uint8_t)(turn + 64)) * part >> 10), -40, 50);
			}
		}
	}
	for (int32_t r = 0; r < DOWN; r++) {
		from[r] = ACROSS;
		to[r] = 0;
		for (uint8_t k = 0; k < ACROSS; k++) {
			Node &n = nodes[r * ACROSS + k];
			if (size(n.x) + size(n.y) < 4 && size(n.light) < 4) {		// Nobody sees that
				n = { 0, 0, 0 };
			} else {
				from[r] = least(from[r], k);
				to[r] = k;
			}
		}
	}
	for (int32_t i = 0; i < 12 * 18; i++) {		// Square stones of 16 pixels, no two the same
		stones[i] = chance(i % 12 + (d * WIDTH + 16) / 16, i / 12) % 11;
	}
	// By how far from the digit: the colour of the bottom, or from 100 of the digit
	for (int32_t near = 0; near < 256; near++) {
		int32_t halo = near < body + 48 ? (body + 48 - near) / 3 : 0;
		base[near] = near < body ? 100 + least((body - near) * 5, 56) : 33 + halo * 4 / 5;
	}
	uint8_t look = c.look((uint8_t)glyph | (body + 64) << 8);
	int32_t left = ((d * WIDTH + 16) & 15) + 16;
	for (int32_t y = 0; y < HEIGHT; y++) {
		int32_t r = y / NODE, part = y % NODE;
		int32_t k0 = most(least(from[r], from[r + 1]) - 1, 0), k1 = most(to[r], to[r + 1]);
		bool moves = k1 >= k0 && (from[r] < ACROSS || from[r + 1] < ACROSS), dark = here && size(y - lane) < 46;
		if (c.same(y, moves || dark ? 0 : look)) {
			continue;
		}
		int32_t deep = y < 40 ? (40 - y) / 5 : y > 200 ? (y - 200) / 5 : 0;
		const uint8_t *row = stones + (y + 16) / 16 * 12;
		bool gap = (y & 15) == 0;
		int32_t x0 = moves ? k0 * NODE : WIDTH, x1 = moves ? least((k1 + 1) * NODE, WIDTH) : WIDTH;
		if (x0 > 0 || x1 < WIDTH) {
			awayRow(wire, y, away);
			for (int32_t x = x0 == 0 ? x1 : 0; x < WIDTH; x = x + 1 == x0 ? x1 : x + 1) {
				int32_t at = x + left, v = base[away[x]], stone = gap || (at & 15) == 0 ? -9 : row[at >> 4];
				c.pixels[x] = colors[v < 100 ? within(v + stone - deep, 0, 99) : within(v + (stone * 5 >> 3) - deep, 100, 199)];
			}
		}
		const Node *a = nodes + r * ACROSS, *b = a + ACROSS;
		for (int32_t k = k0, x = x0; x < x1; k++) {		// All times 5 * 5, and then nearly 1 << 16 for 25
			const int32_t up = (NODE - part) * 2621, down = part * 2621;
			int32_t ox = a[k].x * up + b[k].x * down, oy = a[k].y * up + b[k].y * down, ol = a[k].light * up + b[k].light * down;
			int32_t ex = a[k + 1].x * up + b[k + 1].x * down - ox, ey = a[k + 1].y * up + b[k + 1].y * down - oy, el = a[k + 1].light * up + b[k + 1].light * down - ol;
			ox = ox * NODE + x * (4 << 16);
			oy = oy * NODE + y * (4 << 16);
			ol = ol * NODE;
			for (int32_t stop = least(x + NODE, x1); x < stop; x++, ox += ex + (4 << 16), oy += ey, ol += el) {
				int32_t px = ox >> 16, py = oy >> 16;		// Where it seems to be, in 1/4 pixel
				px = px < 0 ? 0 : px > WIDTH * 4 - 8 ? WIDTH * 4 - 8 : px;
				py = py < 0 ? 0 : py > HEIGHT * 4 - 12 ? HEIGHT * 4 - 12 : py;
				const uint8_t *cell = wire + (py >> 3) * WIRE_COLUMNS + (px >> 3);
				int32_t u = px & 7, w = py & 7;
				int32_t near = ((cell[0] * (8 - u) + cell[1] * u) * (8 - w) + (cell[WIRE_COLUMNS] * (8 - u) + cell[WIRE_COLUMNS + 1] * u) * w) >> 6;
				int32_t sx = (px >> 2) + left, sy = (py >> 2) + 16, v = base[near], light = ol >> 16;
				int32_t stone = (sx & 15) == 0 || (sy & 15) == 0 ? -9 : stones[(sy >> 4) * 12 + (sx >> 4)];
				if (v < 100) {
					v += stone + (light > 0 ? light * 2 : light) - deep;
					v = v < 0 ? 0 : v > 99 ? 99 : v;
				} else {
					v += ((stone + light) * 5 >> 3) - deep;
					v = v < 100 ? 100 : v > 199 ? 199 : v;
				}
				c.pixels[x] = colors[v];
			}
		}
		if (dark) {
			c.cover.clear();
			int32_t bends = wave((uint8_t)(y * 9 + frame * 5)) / 40;		// It lies under the waves too
			auto limb = [&](int32_t ax, int32_t ay, int32_t bx, int32_t by, int32_t r) {		// Ahead and aside of the middle of the body, in 1/8 pixel
				c.line(swims * 8 + way * ax * 21 / 16 + bends, lane * 8 + ay * 21 / 16, swims * 8 + way * bx * 21 / 16 + bends, lane * 8 + by * 21 / 16, r * 21 / 16, y);
			};
			auto round = [&](int32_t ax, int32_t rx, int32_t ry) {
				int32_t dy = y * 8 + 4 - lane * 8;
				rx = rx * 21 / 16;
				ry = ry * 21 / 16;
				if (size(dy) < ry) {
					int32_t half = rx * rootOf(ry * ry - dy * dy) / ry, x = swims * 8 + way * ax * 21 / 16 + bends;
					c.cover.run(x - half, x + half);
				}
			};
			round(205, 66, 58);			// Head
			round(60, 130, 82);			// Shoulders and chest
			round(-60, 110, 62);		// Hips
			for (int8_t side = -1; side <= 1; side += 2) {
				uint8_t turn = stroke + (side > 0 ? 128 : 0);
				int32_t reach = wave((uint8_t)(turn + 64)), out = size(wave(turn)) / 5;		// From far ahead to beside the hip
				limb(110, side * 68, 110 + reach * 3 / 8, side * (104 + out), 25);
				limb(110 + reach * 3 / 8, side * (104 + out), 110 + reach * 13 / 16, side * (92 + out / 4), 21);
				int32_t kick = wave((uint8_t)(stroke * 3 + (side > 0 ? 128 : 0))) / 14;
				limb(-120, side * 34, -270, side * 38 + kick, 27);
				limb(-270, side * 38 + kick, -420, side * 34 + kick * 2, 19);
			}
			c.paint(4, 6);
		}
		c.put(y);
	}
}

// ---- A worm of water, that eats the time ----

// Its head goes ahead and the rest follows, each joint as far from the one before as it was. The seconds it eats from left to
// right, and backs off. It can tell which other digits go next: then it's on the right of the first of them in time, eats that
// going left, turns around, and has the others on its way back.
void LiveClock::moveWorm() {
	const int32_t APART = 23 * 8, MOUTH = 44 * 8;
	Mote &head = motes[0], &mind = motes[MIND];
	uint8_t first = DISPLAYS, last = 0, end = 0;		// Of what still has to be eaten, and the last display that's ours
	for (uint8_t d = 0; d < DISPLAYS; d++) {
		if (glyphs[d] == NONE) {
			continue;
		}
		end = d;
		if (ages[d] > 24) {			// Too late: it changes by itself
			things[d][0] = WIDTH;
		}
		if (things[d][0] < WIDTH) {
			first = first == DISPLAYS ? d : first;
			last = d;
		}
	}
	int32_t of, life = lifeOf(end, &of), to, step, level = 118 * 8, open = 0;
	mind.phase += mind.phase < 255 ? 1 : 0;
	bool left = false;
	// It waits on the display beside the digit, never between the two: there nobody would see its face
	const int32_t BESIDE = end > 0 ? ((end - 1) * PITCH + 74) * 8 : 60 * 8;
	if (first < DISPLAYS) {
		// Left through the first one if it's on the right of it, or in it already
		left = things[first][1] == 1 && things[first][0] > 0;
		if (!left && things[first][0] == 0 && first < end && head.x > (first * PITCH + 90) * 8) {
			left = true;
			things[first][1] = 1;
		}
		if (left) {
			to = first * PITCH * 8 + MOUTH - 40;
			step = within(to - head.x, -70 * 8, -20 * 8);
			level = 92 * 8;
		} else {
			to = (last * PITCH + WIDTH + 4) * 8 - MOUTH;
			step = within((to - head.x) / most(17 - ages[last], 2), 14 * 8, 90 * 8);
			level = 124 * 8;
		}
		open = 255;
	} else if (of == 1) {
		uint8_t next = life > 90 ? least(nextToChange(), end) : end;
		if (next < end) {
			to = ((next + 1) * PITCH + 60) * 8;
			left = head.x > to - 60 * 8;
			level = 84 * 8;
		} else {
			to = BESIDE;
		}
		step = ages[end] < 9 && next == end ? 0 : within((to - head.x) / 4, -80 * 8, 60 * 8);		// It swallows first
		open = life > 200 ? 130 : 0;
	} else if (lives[end] > 400 && since[end] + 70 > lives[end] && since[end] < lives[end] + 40) {
		// There are no seconds, but the last digit goes soon: the one before it lasted as long
		to = BESIDE;
		step = within((to - head.x) / 6, -16 * 8, 16 * 8);
		left = to < head.x - 40 * 8;
		open = since[end] + 14 > lives[end] ? 130 : 0;
	} else {
		// Nothing to eat for now: it swims about, past all the digits, and rests now and then
		Mote &wish = motes[MIND + 1];
		if (wish.phase > 0) {
			wish.phase--;
			step = 0;
		} else if (size(wish.x - head.x) < 30) {
			// To another display, and with its whole face on it: between two of them nobody would see it
			int32_t from = within((head.x / 8 + GAP / 2) / PITCH, 0, end), there = end == 0 ? 0 : (from + 1 + (int32_t)random(end)) % (end + 1);
			wish.x = (there * PITCH + 52 + (int32_t)random(32)) * 8;
			wish.y = (head.y > 118 * 8 ? 74 + random(28) : 136 + random(30)) * 8;		// Turning around it needs some space
			wish.phase = random(3) == 0 ? 25 + random(60) : 0;
			step = 0;
		} else {
			to = wish.x - head.x;
			step = within(to / 6, -76, 76);
			step = step == 0 ? to : size(step) < 14 ? (to < 0 ? -14 : 14) : step;
		}
		left = step < 0 || (step == 0 && mind.x < 0);
		level = wish.y == 0 ? level : wish.y;
	}
	mind.x = within(mind.x + (left ? -6 : 6), -8, 8);
	head.x += step;
	head.y += (level + wave((uint8_t)(frame * 5)) * (10 + more(14)) / 64 - head.y) / 3;
	mind.y += within(open - mind.y, -70, 90);
	for (uint8_t d = 0; first < DISPLAYS && d < DISPLAYS; d++) {
		if (glyphs[d] == NONE || things[d][0] >= WIDTH) {
			continue;
		}
		bool back = things[d][1] == 1;
		int32_t at = back ? d * PITCH + WIDTH - (head.x - MOUTH) / 8 : (head.x + MOUTH) / 8 - d * PITCH;
		if (back == left && at > things[d][0]) {
			mind.phase = things[d][0] < 60 && at >= 60 ? 0 : mind.phase;
			things[d][0] = least(at, WIDTH);
		}
	}
	for (uint8_t i = 1; i < JOINTS; i++) {
		Mote &a = motes[i - 1], &b = motes[i];
		if (!left) {			// It likes to be straight behind its head, and level
			b.x += (a.x - APART - b.x) / (step < 0 ? 3 : 9);
		}
		b.y += (118 * 8 + 40 - b.y) / 12;
		int32_t dx = b.x - a.x, dy = b.y - a.y + (dx > 0 ? 9 : 0), far = most(rootOf(dx * dx + dy * dy), 1);
		b.x = a.x + dx * APART / far;
		b.y = a.y + dy * APART / far;
	}
}

HOT_ONE void LiveClock::drawWaterworm(Canvas &c) {
	uint8_t d = c.display;
	const int32_t BODY = 44;
	if (flipDrawn[d] != shapes[d] || !masked[d]) {
		flipDrawn[d] = shapes[d];
		bendWire(d, shapes[d]);
	}
	const uint8_t *wire = wireOf(d);
	const Mote &head = motes[0], &mind = motes[MIND];
	// From where to where it's the new digit
	int32_t eaten = things[d][0], newFrom = things[d][1] == 1 ? WIDTH - eaten : 0, newTo = newFrom + eaten;
	auto isNew = [&](int32_t x) { return x >= newFrom && x < newTo; };

	struct Bead {
		int16_t x, y, r;		// In 1/8 pixel
		uint16_t part;			// 64 of its radius squared, by which to divide
		int16_t half;			// Further from its middle than this its neighbours are in front of it
	};
	const uint8_t PARTS = 3, BEADS = (JOINTS - 1) * PARTS + 1;
	Pen &old = *(Pen *)c.scratch();
	Bead *beads = (Bead *)(&old + 1);
	int32_t *depth = (int32_t *)(beads + BEADS);
	uint8_t *which = (uint8_t *)(depth + WIDTH), *away = which + WIDTH, *tone = away + WIDTH + 1, *base = tone + WIDTH, *floors = base + 256;
	static_assert(SCRATCH >= sizeof(Pen) + 40 * sizeof(Bead) + WIDTH * 4 + WIDTH * 3 + 1 + 256 + HEIGHT, "Scenes need more memory");
	old.trace(eaten < WIDTH ? flipFrom[d] : ' ', 67, 134, 256, 256);
	old.thick(BODY * 2);

	uint8_t n = 0;
	int32_t top = 9999, foot = -9999, wriggles = 40 + more(70);
	auto straight = [&](int32_t j) {		// The joint here, and those beside it, go the same way
		if (j < 1 || j > JOINTS - 4) {
			return false;
		}
		bool back = motes[j].x > motes[j - 1].x;
		for (int32_t k = j - 1; k < j + 3; k++) {
			int32_t dx = motes[k + 1].x - motes[k].x, dy = motes[k + 1].y - motes[k].y;
			if ((dx > 0) != back || size(dx) < size(dy) * 2) {
				return false;
			}
		}
		return true;
	};
	for (uint8_t i = 0; i < BEADS; i++) {
		const Mote &a = motes[i / PARTS], &b = motes[least(i / PARTS + 1, JOINTS - 1)];
		int32_t k = i % PARTS, x = a.x + (b.x - a.x) * k / PARTS - d * PITCH * 8, y = a.y + (b.y - a.y) * k / PARTS;
		int32_t at = i * 3 / PARTS;		// As if there were three for each joint
		y += wave((uint8_t)(at * 13 - frame * 9)) * wriggles * least(at, 12) / 3072;
		int32_t r = at < 3 ? 60 * 8 - at * 9 : at < 9 ? 57 * 8 - (at - 3) * 14 : 46 * 8 - (at - 9) * (at - 9) * 3 / 8;		// A big head, a neck, and thinner to its tail
		r = most(r, 40);
		int32_t lump = mind.phase * 3 / 2 - at;			// What it swallowed goes down
		r += mind.phase < 30 && size(lump) < 5 ? (5 - size(lump)) * 11 : 0;
		if (x + r < 0 || x - r > WIDTH * 8) {
			continue;
		}
		beads[n++] = { (int16_t)x, (int16_t)y, (int16_t)r, (uint16_t)((64 << 16) / (r * r / 64)), (int16_t)(straight(i / PARTS) ? 26 * 8 : 999) };
		top = least(top, y - r);
		foot = most(foot, y + r);
	}
	if (n > 0) {
		c.moves(top - 8, foot + 8);
	} else {
		c.movesNot();
	}
	uint8_t look = c.look((uint8_t)shapes[d] | (uint32_t)(uint8_t)flipFrom[d] << 8 | (uint32_t)eaten << 16 | (uint32_t)things[d][1] << 24);

	// The room: how light it is from left to right, and by how far from the digit
	for (int32_t x = 0; x < WIDTH; x++) {
		int32_t all = d * WIDTH + x, panel = all / 54, part = all % 54;
		int32_t lamp = panel & 1 ? size(part - 28) : 99;
		tone[x] = lamp < 3 ? 100 : 10 + (part < 2 ? -8 : part < 3 ? 7 : panel * 5 % 4) + (lamp < 16 ? (16 - lamp) : 0);
	}
	for (int32_t i = 0; i < 256; i++) {
		base[i] = i < BODY ? 60 + least((BODY - i) * 5, 39) : 0;
	}
	for (int32_t y = 0; y < HEIGHT; y++) {
		floors[y] = y > 26 && y < 138 ? 0 : y > 204 ? 2 : 1;
		floors[y] = y % 80 < 2 ? 3 : floors[y];
	}
	auto roomAt = [&](int32_t x, int32_t y) __attribute__((always_inline)) -> int32_t {
		int32_t v = tone[x], kind = floors[y];
		if (v == 100) {
			return kind == 0 ? 48 : 14;
		}
		return kind == 3 ? 3 : kind == 2 ? v >> 1 : v;
	};
	int32_t hx = head.x - d * PITCH * 8, hy = head.y, side = mind.x >= 0 ? 1 : -1, open = mind.y;
	bool face = hx > -75 * 8 && hx < (WIDTH + 75) * 8;
	bool blinks = frame % 140 < 4, wants = open < 60 && (frame / 40) % 4 == 3;
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, look, c.moved(y))) {
			continue;
		}
		__builtin_memset(depth, 0, WIDTH * sizeof(*depth));
		int32_t line = y * 8 + 4;
		int16_t low = WIDTH, high = 0;
		for (uint8_t i = 0; i < n; i++) {
			const Bead &b = beads[i];
			int32_t dy = line - b.y;
			if (size(dy) >= b.r) {
				continue;
			}
			int32_t r2 = (int32_t)b.r * b.r - dy * dy;
			if (r2 <= 0) {
				continue;
			}
			int32_t half = least(rootOf(r2), b.half), from = most((b.x - half) >> 3, 0), to = least((b.x + half) >> 3, WIDTH - 1);
			low = least(low, from);
			high = most(high, to + 1);
			// From one pixel to the next the depth changes by a bit less each time
			int32_t dx = from * 8 + 4 - b.x, v = r2 - dx * dx, less = 16 * dx + 64;
			for (int32_t x = from; x <= to; x++) {
				if (v > depth[x]) {
					depth[x] = v;
					which[x] = i;
				}
				v -= less;
				less += 128;
			}
		}
		// The room and the digit, but not where there's nothing but worm
		bool half = eaten < WIDTH;
		awayRow(wire, y, away);
		for (int32_t x = 0; x < WIDTH; x++) {
			if (depth[x] < 4096 || half || face) {
				uint8_t digit = isNew(x) ? base[away[x]] : 0;
				c.pixels[x] = colors[digit ? digit : roomAt(x, y)];
			}
		}
		if (half) {		// What's left of the one before
			c.cover.clear();
			old.row(y, c.cover);
			if (newFrom > 0) {
				c.cover.high = least(c.cover.high, newFrom);
			} else {
				c.cover.low = most(c.cover.low, newTo);
			}
			c.paint(99);
		}
		for (int32_t x = low; x < high; x++) {
			int32_t v = depth[x];
			if (v <= 0) {
				continue;
			}
			int32_t lip = 99;
			if (face && open > 20) {		// Its mouth, like a slice out of a pie
				int32_t u = (x * 8 + 4 - hx) * side - 20, w = size(line - hy - 90);
				if (u > 0 && u < 700) {
					lip = w - u * open / 330;
					if (lip < 0) {
						continue;
					}
				}
			}
			const Bead &b = beads[which[x]];
			int32_t gx = x * 8 + 4 - b.x, gy = line - b.y, edge = ((gx * gx + gy * gy) >> 6) * b.part >> 16;		// 0 in the middle, 64 at its edge
			// What's behind it, bent
			int32_t px = x - (gx * edge * 15 >> 14), py = y - (gy * edge * 15 >> 14);
			px = px < 0 ? 0 : px >= WIDTH ? WIDTH - 1 : px;
			py = py < 0 ? 0 : py >= HEIGHT ? HEIGHT - 1 : py;
			const uint8_t *cell = wire + (py >> 1) * WIRE_COLUMNS + (px >> 1);
			uint8_t digit = isNew(px) ? base[(cell[0] + (px & 1 ? cell[1] : cell[0])) >> 1] : 0;
			uint16_t seen = !isNew(px) ? c.pixels[px] : colors[digit ? digit : roomAt(px, py)];
			int32_t much = 3 + (edge * edge >> 11), water = 122 + (edge >> 1);		// More water at its edge
			int32_t steep = (gy * gy >> 6) * b.part >> 16;		// The same but only up and down, which is smooth along its back
			if (gy < 0 && steep > 14 && steep < 46) {			// Light from above
				int32_t shine = 16 - size(steep - 30);
				water = 183 + shine;
				much = most(much, 2 + shine * 5 / 16);
			} else if (gy > 0 && steep > 30) {					// It gathers below
				water = 150 + (steep - 30) / 2;
				much = most(much, 4);
			}
			if (lip < 24) {
				water = 186;
				much = 6;
			}
			uint16_t color = blend(seen, colors[water], much);
			c.pixels[x] = v >= 4096 ? color : blend(c.pixels[x], color, v >> 9);
		}
		if (face) {
			if (open <= 20 && line > hy + 60 && line < hy + 240) {		// A smile
				for (int32_t u = 50; u < 390; u += 8) {
					int32_t curve = hy + 205 - (u - 200) * (u - 200) / 320;
					if (size(line - curve) < 14) {
						c.dot((hx + side * u) >> 3, 104, 7);
					}
				}
			}
			for (uint8_t e = 0; e < 2; e++) {		// Two eyes, the far one a bit smaller
				int32_t ex = hx + side * (e ? 60 : 262), ey = hy - 236 + (e ? 0 : 26), r = e ? 146 : 122;
				c.disc(ex, ey, r + 10, y, 106);
				c.disc(ex, ey, r, y, blinks ? 146 : 199);
				if (blinks) {
					if (size(line - ey) < 10) {
						c.span(ex - r + 14, ex + r - 14, 104);
					}
				} else {
					int32_t lookX = side * (wants ? -36 : 44), lookY = open > 100 ? 26 : 8;
					c.disc(ex + lookX, ey + lookY, r * 9 / 16, y, 102);
					c.disc(ex + lookX - 18, ey + lookY - 20, r / 6, y, 199);
				}
			}
		}
		c.put(y);
	}
}

// ---- Stone, and what grows on it when nobody comes by ----

struct Growth {
	int16_t x, y;		// In 1/8 pixel
	uint8_t kind, size, hue, turn;
};
static const uint8_t MOSS = 22, LEAVES = 34, FLOWERS = 16, GROWTHS = MOSS + LEAVES + FLOWERS;

// All that's on a digit when it's this far, 0 to 255
static uint8_t growOn(const Pen &pen, Growth *all, int32_t far, int32_t flowers, uint32_t which) {
	uint8_t n = 0;
	int32_t foot = pen.foot();
	for (uint8_t i = 0; i < GROWTHS && pen.n; i++) {
		uint32_t s = chance(i, which);
		uint8_t kind = i < MOSS ? 0 : i < MOSS + LEAVES ? 1 : 2;
		int32_t k = kind == 0 ? i : kind == 1 ? i - MOSS : i - MOSS - LEAVES;
		int32_t born = kind == 0 ? 6 + k * 6 : kind == 1 ? 34 + k * 5 : 156 - flowers + k * (5 + flowers / 40);
		if (far <= born) {
			continue;
		}
		int32_t p = s % POINTS;
		if (kind == 1) {		// Ivy climbs from the ground, both ways
			p = foot + (k & 1 ? 1 : -1) * (k + 1) * 3 / 2;
			p = p < 0 ? foot - p : p >= POINTS ? foot - (p - POINTS) : p;
			p = within(p, 0, POINTS - 1);
		}
		int32_t aside = (int32_t)(s >> 8 & 127) - 64;
		Growth &g = all[n++];
		g.kind = kind;
		g.x = pen.x[p] + aside * (kind == 0 ? 7 : 11) / 8;
		g.y = pen.y[p] + ((int32_t)(s >> 16 & 127) - 64) * (kind == 0 ? 4 : 9) / 8 + (kind == 0 ? -30 : 0);
		g.size = least((far - born) * (kind == 1 ? 4 : 3), 22 + (s >> 24) % 18);
		g.hue = s >> 13 & 7;
		g.turn = s >> 20;
	}
	return n;
}

void LiveClock::drawOvergrown(Canvas &c) {
	uint8_t d = c.display, t = ages[d];
	const uint8_t SUNK = 5, STANDS = 13, BLOWN = 20;
	const int32_t SOIL = 221;
	Pen *pens = (Pen *)c.scratch();		// Not on the stack: it's small
	Pen &old = pens[0], &pen = pens[1];
	Growth *here = (Growth *)(pens + 2), *gone = here + GROWTHS;
	static_assert(SCRATCH >= 2 * sizeof(Pen) + 2 * GROWTHS * sizeof(Growth) + HEIGHT / 8, "Scenes need more memory");

	// A second is enough for a first sprout, and hours for flowers
	int32_t of, life = lifeOf(d, &of);
	int32_t reach = of < 5 ? 40 : of < 30 ? 96 : of < 300 ? 150 : of < 2000 ? 205 : 255;
	reach += more(255 - reach) * 3 / 4;
	int32_t far = life * reach / 256;
	old.trace(t < BLOWN ? flipFrom[d] : ' ', 67, 134, 250, 232);
	pen.trace(shapes[d], 67, 134, 250, 232);
	uint8_t blown = growOn(old, gone, t < BLOWN ? reach : 0, more(70), (uint8_t)flipFrom[d] + d * 32);
	uint8_t grown = growOn(pen, here, t < SUNK ? 0 : far, more(70), (uint8_t)shapes[d] + d * 32);
	old.thick(84);
	pen.thick(84);
	int32_t sinks = t < SUNK ? t * t * 90 : 9999, rises = t < SUNK ? 9999 : t < STANDS ? (STANDS - t) * (STANDS - t) * 26 : 0;
	for (uint8_t i = 0; i < blown; i++) {		// The wind takes all of it
		Growth &g = gone[i];
		int32_t late = most(t - g.turn % 5, 0);
		g.x += late * late * (7 + g.turn % 7) + late * 20;
		g.y += wave((uint8_t)(late * 14 + g.turn)) * late / 20 - late * (g.turn % 9) * 2;
	}
	// A butterfly, where there's enough for it
	bool visited = far > 214 && t >= BLOWN;
	int32_t bx = 67 * 8 + wave((uint8_t)(frame + d * 90)) * 5 / 4 + wave((uint8_t)(frame * 3)) / 4, by = 96 * 8 + wave((uint8_t)(frame * 3 / 2 + d * 60)) * 2 + wave((uint8_t)(frame * 5)) / 4;
	int32_t flap = 14 + size(wave((uint8_t)(frame * 22))) / 6;
	if (visited) {
		c.moves(by - 80, by + 80);
	} else {
		c.movesNot();
	}
	// Four sizes further is something else to look at, not each 1/8 pixel
	uint8_t look = c.look((uint8_t)shapes[d] | (uint32_t)(far / 2) << 8 | (uint32_t)clarity << 16);
	uint8_t vine = far < 34 ? 0 : least((far - 34) / 3 + 2, POINTS), foot = pen.foot();

	auto plants = [&](const Growth *all, uint8_t n, int32_t y) {
		int32_t at = y * 8 + 4;
		for (uint8_t i = 0; i < n; i++) {
			const Growth &g = all[i];
			if (size(at - g.y) > 60 || g.size < 6) {
				continue;
			}
			int32_t s = g.size;
			if (g.kind == 0) {			// A cushion
				c.oval(g.x, g.y, s * 3 / 2, s, y, 106 + g.hue);
				c.oval(g.x - s / 4, g.y - s / 3, s, s / 2, y, 114 + g.hue);
			} else if (g.kind == 1) {	// A leaf with a point, and light on one half
				bool up = at < g.y;
				int32_t wide = (s * 3 / 2) * (s - size(at - g.y)) / most(s, 1), side = g.turn & 1 ? 1 : -1;
				if (wide > 0) {
					c.span(g.x + side * s / 2 - wide, g.x + side * s / 2 + wide, up ? 128 + g.hue : 117 + g.hue / 2);
				}
			} else {					// Five petals
				int32_t r = s / 2;
				for (uint8_t k = 0; k < 5; k++) {
					uint8_t a = g.turn + k * 51;
					c.disc(g.x + wave((uint8_t)(a + 64)) * s / 300, g.y + wave(a) * s / 300, r, y, brightOf(g.hue, k & 1 ? 4 : 3));
				}
				c.disc(g.x, g.y, r * 2 / 3, y, 180);
			}
		}
	};
	auto stone = [&](const Pen &p, int32_t y, int32_t down) {
		if (p.n == 0 || down > 2500) {
			return;
		}
		c.cover.clear();
		p.row(y, c.cover, 0, down);
		c.paint(66);
		for (int32_t x = c.cover.low; x < c.cover.high; x++) {		// Rough, and lighter where the last of the day gets
			if (c.cover.at[x] == 255) {
				c.dot(x, 72 + c.noise[x] / 24);
			}
		}
		c.cover.clear();
		p.row(y, c.cover, -14, down - 16);
		for (int32_t x = c.cover.low; x < c.cover.high; x++) {
			if (c.cover.at[x] > 128 && x + 2 < WIDTH) {
				c.dot(x, 80 + c.noise[x] / 16, 6);
			}
		}
	};
	for (int32_t y = 0; y < HEIGHT; y++) {
		if (c.same(y, t < BLOWN ? 0 : look, c.moved(y))) {
			continue;
		}
		c.fill(y < SOIL ? within(y / 6 + (y & 1), 0, 39) : 58 - least((y - SOIL) * 2, 18));
		c.clouds(y, 3, shapes[d] + d * 40);
		if (t < SUNK) {
			stone(old, y, sinks);
		} else {
			stone(pen, y, rises);
		}
		if (vine > 0 && t >= STANDS) {
			// Its stem
			c.cover.clear();
			for (int32_t k = most(foot - vine, 0); k + 1 < least(foot + vine, pen.n); k++) {
				if (!jumps(pen, k, k + 1)) {
					int32_t a = wave((uint8_t)(k * 24)) / 9, b = wave((uint8_t)(k * 24 + 24)) / 9;
					c.line(pen.x[k] + a, pen.y[k] + b, pen.x[k + 1] + b, pen.y[k + 1] + wave((uint8_t)(k * 24 + 48)) / 9, 8, y);
				}
			}
			c.paint(148);
		}
		if (t >= STANDS) {
			plants(here, grown, y);
		}
		if (y > SOIL - 9) {		// Grass before it
			int32_t deep = y - SOIL + 9;
			for (int32_t x = 0; x < WIDTH; x++) {
				uint32_t s = chance((d * WIDTH + x) / 2, 5);
				if (deep > (int32_t)(s % 10)) {
					c.dot(x, deep < 12 ? 102 + (s >> 8) % 9 : 100 + (s >> 8) % 3);
				}
			}
		}
		if (t < BLOWN) {
			plants(gone, blown, y);
		}
		if (visited && c.moved(y)) {
			for (int8_t side = -1; side <= 1; side += 2) {
				c.oval(bx + side * (flap + 4), by - 20, flap, 34, y, brightOf(d * 3, 4));
				c.oval(bx + side * (flap * 3 / 4 + 4), by + 22, flap * 3 / 4, 24, y, brightOf(d * 3, 2));
			}
			c.oval(bx, by, 7, 40, y, 142);
		}
		c.put(y);
	}
}

// ---- All of them ----

void LiveClock::drawTime(Canvas &c) {
	switch (style) {
		case STILLWATER: drawStillwater(c); break;
		case WATERWORM: drawWaterworm(c); break;
		case OVERGROWN: drawOvergrown(c); break;
		default: drawHaunted(c); break;
	}
}
