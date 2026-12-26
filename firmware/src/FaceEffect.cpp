#include "FaceEffect.h"
#include "Art.h"

#include <stdlib.h>
#include <string.h>
#ifdef ESP_PLATFORM
#include <esp_heap_caps.h>
#endif

// Built for speed: they go over many pixels, many times a second
#ifdef ESP_PLATFORM
#define HOT __attribute__((optimize("O2")))
#else
#define HOT
#endif

static inline uint16_t swapped(uint16_t v) { return v << 8 | v >> 8; }

// Whether two colours can't be told apart: up to 2 of 31 of each
static inline bool alike(uint16_t a, uint16_t b, int most = 2) {
	return abs((a >> 11) - (b >> 11)) <= most && abs((a >> 6 & 0x1f) - (b >> 6 & 0x1f)) <= most && abs((a & 0x1f) - (b & 0x1f)) <= most;
}

// From far to near. The far ones are specks, the others crystals: `shapes` of them, each in 8 positions.
static const struct {
	uint8_t many, radius, shapes;
	size_t crystals;			// Where they are, see FaceEffect::crystals
	uint8_t speed, white;		// In 1/16 of a pixel a frame, and of 255
} flakes[] = {
	{ 5, 1, 0, 0, 9, 110 },
	{ 3, 2, 0, 0, 12, 140 },
	{ 4, 4, 3, ART_SNOW_9 - ART_SNOW, 15, 190 },
	{ 3, 6, 4, ART_SNOW_13 - ART_SNOW, 19, 225 },
	{ 2, 8, 3, ART_SNOW_17 - ART_SNOW, 24, 245 },
	{ 1, 11, 3, ART_SNOW_23 - ART_SNOW, 29, 255 },
};

// From far to near too. The far ones fall behind the digits, the others splash on them. All land on the ground, which is the
// lower part of the display: nearer is lower.
static const struct {
	uint8_t many, length;		// Pixels
	uint8_t speed;				// Pixels a frame
	uint8_t wide, white;		// In 1/16 of a pixel, and of 255
	uint8_t ground, deep;		// Pixels from the bottom, at least and how many more
	bool splashes;
} drops[] = {
	{ 11, 9, 6, 13, 90, 20, 24, false },
	{ 7, 15, 9, 16, 145, 9, 12, true },
	{ 4, 23, 13, 22, 215, 2, 7, true },
};
static const int16_t WIND = 2;		// To the right for each 16 down

// From faint to bright. The last one falls.
static const struct {
	uint8_t many, radius, white;
} stars[] = { { 22, 0, 120 }, { 12, 1, 190 }, { 5, 4, 255 }, { 1, 0, 255 } };
static const uint8_t FALLING = 3, TAIL = 30;

// Of 31, 63 and 31
static const uint8_t TINT_SNOW[3] = { 28, 60, 31 }, TINT_RAIN[3] = { 22, 51, 31 };
static const uint8_t TINT_STARS[][3] = { { 31, 62, 30 }, { 23, 50, 31 }, { 27, 57, 31 }, { 31, 57, 22 }, { 31, 47, 16 } };

uint8_t FaceEffect::count() const {
	return kind == SNOW ? 18 : kind == RAIN ? 22 : MOST;	// All that's many
}

uint32_t FaceEffect::random(uint32_t below) {
	seed ^= seed << 13;
	seed ^= seed >> 17;
	seed ^= seed << 5;
	return seed % below;
}

// Age is 1 to SPLASH. On the ground a ring spreads, seen from the side. Two droplets jump up, and a smaller one between them.
static uint8_t splash(int16_t u, int16_t v, uint8_t age, bool ring) {
	const uint8_t SPLASH = 8;
	int32_t all = 0;
	// A high one, a low one to the other side, and a small one that's gone soon
	static const struct { int8_t aside, up, down, white; } droplets[] = { { -8, 44, 5, 4 }, { 14, 27, 4, 4 }, { 4, 34, 8, 2 } };
	for (const auto &droplet : droplets) {
		int16_t across = age * droplet.aside, up = age * (droplet.up - droplet.down * age);		// In 1/16 of a pixel
		int16_t x = abs(u * 16 - across), y = abs(v * 16 + up);
		if (up > 0 && x < 16 && y < 16) {
			all += (16 - x) * (16 - y) * droplet.white / 4;
		}
	}
	if (ring) {
		int32_t r = 18 + age * 14, best = 18;
		for (int8_t part = -16; part <= 16; part += 16) {		// Seen from the side a row covers more of it
			int32_t y = v * 48 + part, off = (int32_t)(u * 16) * (u * 16) + y * y - r * r;
			off = (off < 0 ? -off : off) / (2 * r);
			best = off < best ? off : best;
		}
		all += (18 - best) * 8;
	} else if (v == 0 && abs(u) <= age && age < 5) {
		all += abs(u) == age ? 60 : 130;		// Runs off to both sides
	}
	return (all > 255 ? 255 : all) * (SPLASH + 2 - age) / (SPLASH + 1);
}

const uint8_t *FaceEffect::crystals = NULL;

void FaceEffect::use(Kind next) {
	if (next >= KINDS) {
		next = NONE;
	}
	kind = next;
	if (kind != RAIN) {
		free(splashes);
		splashes = NULL;
	} else if (splashes == NULL && (splashes = (Splashes *)calloc(1, sizeof(Splashes))) != NULL) {
		for (uint8_t ring = 0; ring < 2; ring++) for (uint8_t age = 0; age < SPLASH; age++) for (uint8_t y = 0; y < 12; y++) {
			for (uint8_t x = 0; x < 19; x++) {
				uint8_t now = splash(x - 9, y - 8, age + 1, ring);
				if (now > 5) {
					splashes->light[ring][age][y][x] = now;
					if (splashes->to[ring][age][y] == 0) splashes->from[ring][age][y] = x;
					splashes->to[ring][age][y] = x + 1;
				}
			}
		}
	}
	for (uint8_t d = 0; d < DISPLAYS; d++) {
		ready[d] = false;
		if (kind == NONE) {
			free(background[d]);
			background[d] = NULL;
		} else {
			if (background[d] == NULL) {
#ifdef ESP_PLATFORM
				background[d] = (Background *)heap_caps_malloc(sizeof(Background), MALLOC_CAP_INTERNAL | MALLOC_CAP_32BIT);
#else
				background[d] = (Background *)malloc(sizeof(Background));
#endif
			}
			uint8_t near = 0, those = 0;
			for (uint8_t n = 0; n < count(); n++) {
				if (those == (kind == SNOW ? flakes[near].many : kind == RAIN ? drops[near].many : stars[near].many)) {
					near++;
					those = 0;
				}
				those++;
				things[d][n].size = near;
				start(things[d][n], true);
			}
		}
	}
}

// It stays as near as it was
void FaceEffect::start(Thing &thing, bool anywhere) {
	thing.w = 0;
	thing.phase = random(256);
	thing.x = random(W * 16);
	thing.y = random(H * 16);
	switch (kind) {
		case RAIN:
			thing.speed = drops[thing.size].speed * 16 + random(24);
			thing.phase = 0;		// Not splashing
			thing.turn = drops[thing.size].ground + random(drops[thing.size].deep);
			if (!anywhere) thing.y = -(int)random(110 * 16);
			thing.x = random((W + 30) * 16) - 30 * 16;
			break;
		case STARS:
			thing.speed = 0;
			thing.shape = random(8) < 3 ? 0 : random(5);
			thing.spin = 4 + random(12);
			if (thing.size == FALLING) {
				thing.speed = 60 + random(250);		// Frames until it does
				thing.phase = 0;
				thing.y = random(H * 9);
				thing.spin = random(2) ? 1 : -1;
				thing.shape = 2;
			}
			break;
		default:
			if (!anywhere) thing.y = -(int)random(40 * 16) - 12 * 16;
			thing.speed = flakes[thing.size].speed + random(5);
			if (flakes[thing.size].shapes > 0) {
				thing.shape = random(flakes[thing.size].shapes);
				thing.turn = random(256);
				thing.spin = (random(2) ? 1 : -1) * (2 + random(5));
			}
	}
}

void FaceEffect::drawn(uint8_t d, const uint16_t *pixels) {
	ready[d] = kind != NONE && background[d] != NULL;
	if (!ready[d]) {
		return;
	}
	for (Thing &thing : things[d]) {
		thing.w = 0;		// It was drawn over
	}
	if (pixels == NULL) {
		for (auto &row : background[d]->is) for (auto &bits : row) bits = 0xffffffff;
		for (auto &row : background[d]->colors) for (auto &two : row) two = 0;
	} else {
		learn(*background[d], pixels);
	}
}

HOT void FaceEffect::learn(Background &to, const uint16_t *pixels) {
	enum : uint8_t { MIXED, EVEN, BACK };
	uint8_t what[DOWN][ACROSS];
	uint16_t color[DOWN][ACROSS];

	// Cells of one colour, or nearly. Most pixels are the same as the first, or show at once that it isn't.
	for (uint8_t j = 0; j < DOWN; j++) {
		for (uint8_t i = 0; i < ACROSS; i++) {
			const uint16_t *cell = pixels + j * CELL * W + i * CELL;
			uint8_t wide = i * CELL + CELL > W ? W - i * CELL : CELL;
			uint16_t first = cell[0], one = swapped(first), other = first, two = one;
			uint32_t r = 0, g = 0, b = 0, n = 0;
			bool even = true;
			for (uint8_t y = 0; y < CELL && even; y++, cell += W) {
				for (uint8_t x = 0; x < wide; x++) {
					uint16_t p = cell[x];
					if (p == first) {
						continue;
					}
					if (p != other) {
						other = p;
						two = swapped(p);
						if (!alike(two, one, 3)) {
							even = false;
							break;
						}
					}
					r += two >> 11; g += two >> 5 & 0x3f; b += two & 0x1f;
					n++;
				}
			}
			what[j][i] = even ? EVEN : MIXED;
			uint32_t all = wide * CELL, same = all - n;
			color[j][i] = !even || n == 0 ? one
				: (r + same * (one >> 11) + all / 2) / all << 11 | (g + same * (one >> 5 & 0x3f) + all / 2) / all << 5 | (b + same * (one & 0x1f) + all / 2) / all;
		}
	}

	// Background: even cells at the edge that are dark enough to see something against, and the ones like them next to those
	uint32_t total[3] = { 0, 0, 0 }, cells = 0;
	for (bool more = true; more;) {
		more = false;
		for (uint8_t j = 0; j < DOWN; j++) {
			for (uint8_t i = 0; i < ACROSS; i++) {
				if (what[j][i] != EVEN) {
					continue;
				}
				uint16_t c = color[j][i];
				bool edge = i == 0 || j == 0 || i == ACROSS - 1 || j == DOWN - 1, dark = (c >> 11) + (c >> 5 & 0x3f) + (c & 0x1f) < 56;
				if ((edge && dark) || (i > 0 && what[j][i - 1] == BACK && alike(c, color[j][i - 1])) || (j > 0 && what[j - 1][i] == BACK && alike(c, color[j - 1][i]))
					|| (i < ACROSS - 1 && what[j][i + 1] == BACK && alike(c, color[j][i + 1])) || (j < DOWN - 1 && what[j + 1][i] == BACK && alike(c, color[j + 1][i]))) {
					what[j][i] = BACK;
					total[0] += c >> 11; total[1] += c >> 5 & 0x3f; total[2] += c & 0x1f;
					cells++;
					more = true;
				}
			}
		}
	}
	for (auto &row : to.is) for (auto &bits : row) bits = 0;
	if (cells == 0) {
		return;		// A picture all over
	}

	// Inside the digits, such as in the 0
	uint16_t mean = total[0] / cells << 11 | total[1] / cells << 5 | total[2] / cells;
	for (uint8_t j = 0; j < DOWN; j++) {
		for (uint8_t i = 0; i < ACROSS; i++) {
			if (what[j][i] == EVEN && alike(color[j][i], mean)) {
				what[j][i] = BACK;
			}
		}
	}

	// The others have the colour of the background next to them, for the part of them that's background
	for (uint8_t j = 0; j < DOWN; j++) {
		for (uint8_t i = 0; i < ACROSS; i++) {
			bool any = what[j][i] == BACK;
			for (int8_t v = -1; v <= 1 && !any; v++) {
				for (int8_t u = -1; u <= 1 && !any; u++) {
					if (i + u >= 0 && i + u < ACROSS && j + v >= 0 && j + v < DOWN && what[j + v][i + u] == BACK) {
						color[j][i] = color[j + v][i + u];
						any = true;
					}
				}
			}
			if (!any) {
				continue;
			}
			uint16_t known = pixels[j * CELL * W + i * CELL];
			bool yes = alike(swapped(known), color[j][i]);
			for (int16_t y = j * CELL; y < (j + 1) * CELL; y++) {
				uint32_t bits = 0;
				if (what[j][i] == BACK) {
					bits = 0xff;
				} else {
					for (uint8_t x = 0; x < CELL && i * CELL + x < W; x++) {
						uint16_t p = pixels[y * W + i * CELL + x];
						if (p != known) {
							known = p;
							yes = alike(swapped(p), color[j][i]);
						}
						bits |= yes ? 1 << x : 0;
					}
				}
				to.is[y][i >> 2] = to.is[y][i >> 2] | bits << (i & 3) * CELL;
			}
		}
	}
	for (uint8_t j = 0; j < DOWN; j++) {
		for (uint8_t i = 0; i < ACROSS; i += 2) {
			to.colors[j][i >> 1] = color[j][i] | (uint32_t)(i + 1 < ACROSS ? color[j][i + 1] : 0) << 16;
		}
	}
}

bool FaceEffect::isBackground(uint8_t d, int16_t x, int16_t y) const {
	return x >= 0 && x < W && y >= 0 && y < H && (background[d]->is[y][x >> 5] >> (x & 31) & 1);
}

// To the ground, or onto a digit: the first place on its way where there's background above and none below
void FaceEffect::fall(uint8_t d, Thing &drop, uint8_t part) {
	if (drop.phase > 0) {
		drop.phase += part > 24 ? 2 : 1;
		if (drop.phase > SPLASH) {
			uint8_t w = drop.w, h = drop.h;
			start(drop, false);
			drop.w = w; drop.h = h;		// Still to be wiped
		}
		return;
	}
	int16_t from = drop.y >> 4, ground = H - drop.turn;
	int16_t down = drop.speed * part / 16;
	drop.y += down;
	drop.x += down * WIND / 16;
	int16_t x = drop.x >> 4, to = drop.y >> 4;
	for (int16_t y = from + 1; y <= to && ready[d] && drops[drop.size].splashes; y++) {
		if (y >= 2 && x >= 0 && x < W && isBackground(d, x, y - 1) && isBackground(d, x, y - 2) && y < H - 4
			&& !isBackground(d, x, y) && !isBackground(d, x, y + 1) && !isBackground(d, x, y + 3)) {
			drop.y = (y - 1) * 16;
			drop.phase = 1;
			drop.shape = 0;
			return;
		}
	}
	if (to >= ground) {
		drop.y = ground * 16;
		drop.phase = 1;
		drop.shape = 1;		// With a ring in the water
	}
}

void FaceEffect::twinkle(Thing &star, uint8_t part) {
	if (star.size != FALLING) {
		star.phase += star.spin * part / 16;
		return;
	}
	if (star.speed > 0) {
		star.speed--;
		return;
	}
	star.phase++;
	star.x += star.spin * 104 * part / 16;
	star.y += 56 * part / 16;
	if (star.phase > 24) {
		uint8_t w = star.w, h = star.h;
		start(star, false);
		star.w = w; star.h = h;
	}
}

void FaceEffect::step(uint32_t ms) {
	// In 1/16 of a frame. After a long pause it doesn't jump.
	uint32_t frames = ms * 16 / frameMs();
	uint8_t part = frames < 8 ? 8 : frames > 48 ? 48 : frames;

	for (uint8_t d = 0; d < DISPLAYS && kind != NONE; d++) {
		for (uint8_t n = 0; n < count(); n++) {
			Thing &thing = things[d][n];
			if (kind == STARS) {
				twinkle(thing, part);
				continue;
			}
			if (kind == RAIN) {
				fall(d, thing, part);
				continue;
			}
			thing.y += thing.speed * part / 16;
			thing.phase += part / 8;
			int8_t sway = thing.phase < 128 ? thing.phase - 64 : 192 - thing.phase;		// -64 to 64 and back
			thing.x += sway * (2 + thing.size) * part / (48 * 16);
			thing.turn += thing.spin * part / 16;
			if (thing.y > (H + 16) * 16) {
				uint8_t w = thing.w, h = thing.h;
				start(thing, false);
				thing.w = w; thing.h = h;
			}
		}
	}
}

void FaceEffect::area(const Thing &thing, int16_t &left, int16_t &top, uint8_t &w, uint8_t &h) const {
	int16_t x = thing.x >> 4, y = thing.y >> 4;
	uint8_t r = kind == SNOW ? flakes[thing.size].radius : kind == STARS ? stars[thing.size].radius : 0;
	if (kind == RAIN && thing.phase > 0) {
		left = x - 9; top = y - 8; w = 19; h = 12;
	} else if (kind == RAIN) {
		h = drops[thing.size].length;
		left = x - h * WIND / 16 - 1; top = y - h + 1; w = h * WIND / 16 + 4;
	} else if (kind == STARS && thing.size == FALLING) {
		if (thing.speed > 0) {
			left = top = 0; w = h = 0;
			return;
		}
		left = thing.spin > 0 ? x - TAIL : x - 1; top = y - TAIL / 2 - 1; w = TAIL + 2; h = TAIL / 2 + 3;
	} else {
		left = x - r; top = y - r; w = h = 2 * r + 1;
	}
}

uint8_t FaceEffect::light(const Thing &thing, int16_t x, int16_t y) const {
	int16_t u = x - (thing.x >> 4), v = y - (thing.y >> 4), far = u * u + v * v;

	if (thing.size == FALLING) {		// 13 across for each 7 down
		int16_t back = -(u * thing.spin * 14 + v * 8), aside = abs(u * thing.spin * 8 - v * 14);	// In 1/16
		if (back < -10 || back > TAIL * 16 || aside > 16) {
			return 0;
		}
		back = back < 0 ? 0 : back;
		uint32_t now = thing.phase < 5 ? 50 * thing.phase : thing.phase > 16 ? 250 - 30 * (thing.phase - 16) : 250;
		return now * (TAIL * 16 - back) / (TAIL * 16) * (TAIL * 16 - back) / (TAIL * 16) * (18 - aside) / 18;
	}
	uint16_t now = thing.shown;
	if (thing.size == 0) {
		return now;
	}
	if (thing.size == 1) {
		return far == 0 ? now : far == 1 ? now / 4 : now / 14;
	}
	// A glow, and rays that are longer when it's brighter
	int16_t ray = u == 0 ? abs(v) : v == 0 ? abs(u) : 9, all = far == 0 ? 255 : far == 1 ? 170 : far == 2 ? 90 : far <= 4 ? 52 : far <= 8 ? 26 : far <= 13 ? 10 : 0;
	if (ray > 1 && ray <= 4) all += (5 - ray) * (now - 120 > 0 ? now - 120 : 0) / 5;
	return (all > 255 ? 255 : all) * now / 255;
}

// Of 255, what a thing adds to the pixels x0 to x1 of a row, all in its area
HOT void FaceEffect::lightRow(const Thing &thing, int16_t y, int16_t x0, int16_t x1, uint8_t *to) const {
	if (kind == STARS) {
		for (int16_t x = x0; x < x1; x++) {
			*to++ = light(thing, x, y);
		}
		return;
	}

	int16_t v = y - (thing.y >> 4);
	if (kind == RAIN) {
		const auto &drop = drops[thing.size];
		if (thing.phase > 0) {
			uint16_t white = drop.white + (255 - drop.white) / 3;
			for (int16_t x = x0; x < x1; x++) {
				uint8_t at = x - thing.left;
				*to++ = splashes == NULL ? 0 : splashes->light[thing.shape][thing.phase - 1][y - thing.top][thing.turn & 1 ? 18 - at : at] * white >> 8;
			}
			return;
		}
		// Slanted, and soft at the sides. It fades out to the back.
		int16_t along = drop.length + v, middle = thing.x + v * WIND - 8;
		uint32_t now = along <= 0 || v > 0 ? 0 : 256UL * drop.white * along * (v == 0 ? 2 : 3) / (3 * drop.length * drop.wide);
		for (int16_t x = x0; x < x1; x++) {
			int16_t aside = abs(x * 16 - middle);
			*to++ = aside < drop.wide ? (drop.wide - aside) * now >> 8 : 0;
		}
		return;
	}

	const auto &flake = flakes[thing.size];
	int16_t u = x0 - (thing.x >> 4), r = flake.radius;
	if (flake.shapes == 0 || crystals == NULL) {
		for (int16_t x = x0; x < x1; x++, u++) {
			int16_t far = u * u + v * v;
			*to++ = far == 0 ? flake.white : far <= r * r ? flake.white * (r * r + 1 - far) / (r * r + 2) : 0;
		}
		return;
	}
	uint16_t wide = 2 * r + 1, at = (v + r) * wide + u + r;
	const uint8_t *crystal = crystals + flake.crystals + (thing.shape * 8 + (thing.turn >> 5)) * ((wide * wide + 1) / 2);
	for (int16_t x = x0; x < x1; x++, at++) {
		*to++ = (at & 1 ? crystal[at >> 1] >> 4 : crystal[at >> 1] & 15) * flake.white >> 4;
	}
}

HOT static uint16_t blended(uint16_t under, const uint8_t *tint, uint16_t much) {	// Of 256
	int16_t r = under >> 11, g = under >> 5 & 0x3f, b = under & 0x1f;
	r += tint[0] > r ? (tint[0] - r) * much + 128 >> 8 : 0;
	g += tint[1] > g ? (tint[1] - g) * much + 128 >> 8 : 0;
	b += tint[2] > b ? (tint[2] - b) * much + 128 >> 8 : 0;
	return r << 11 | g << 5 | b;
}

// The runs of background in a part of a row, with what's falling there: nobody knows what the other pixels were
HOT void FaceEffect::row(uint8_t d, int16_t x0, int16_t x1, int16_t y, uint8_t brightness, Push push, void *context) const {
	const Background &back = *background[d];
	uint16_t pixels[LONGEST];
	uint8_t lit[LONGEST];

	x0 = x0 < 0 ? 0 : x0;
	x1 = x1 > W ? W : x1;
	if (x1 - x0 > LONGEST) {
		row(d, x0 + LONGEST, x1, y, brightness, push, context);
		x1 = x0 + LONGEST;
	}
	if (x1 <= x0) {
		return;
	}

	uint8_t many = x1 - x0;
	for (uint8_t n = 0, i = x0 / CELL; n < many; i++) {
		uint16_t color = back.color(i, y / CELL);
		for (int16_t end = (i + 1) * CELL - x0; n < end && n < many; ) {
			pixels[n++] = color;
		}
	}

	for (uint8_t n = 0; n < count(); n++) {
		const Thing &thing = things[d][n];
		if (y < thing.top || y >= thing.top + thing.h || x1 <= thing.left || x0 >= thing.left + thing.w) {
			continue;
		}
		int16_t from, to;
		across(thing, y, from, to);
		from = from < x0 ? x0 : from;
		to = to > x1 ? x1 : to;
		if (from >= to) {
			continue;
		}
		const uint8_t *tint = kind == SNOW ? TINT_SNOW : kind == RAIN ? TINT_RAIN : TINT_STARS[thing.shape];
		lightRow(thing, y, from, to, lit);
		for (int16_t x = from; x < to; x++) {
			uint16_t much = lit[x - from];
			if (much > 0) {
				much = (much + 1) * (brightness + 1) >> 8;
				pixels[x - x0] = blended(pixels[x - x0], tint, much);
			}
		}
	}

	uint32_t bits = back.is[y][x0 >> 5] >> (x0 & 31);
	uint8_t run = 0;
	for (uint8_t n = 0; n < many; n++) {
		if ((x0 + n & 31) == 0) {
			bits = back.is[y][x0 + n >> 5];
		}
		if (bits & 1) {
			pixels[n] = swapped(pixels[n]);
			run++;
		} else if (run > 0) {
			push(context, x0 + n - run, y, run, 1, pixels + n - run);
			run = 0;
		}
		bits >>= 1;
	}
	if (run > 0) {
		push(context, x1 - run, y, run, 1, pixels + many - run);
	}
}

// What a thing can cover in a row of its area: a drop is slanted, so that's much less than its area is wide. Only from where it
// was drawn, as it may have moved on.
void FaceEffect::across(const Thing &thing, int16_t y, int16_t &x0, int16_t &x1) const {
	x0 = thing.left;
	x1 = thing.left + thing.w;
	if (kind == RAIN && thing.shown > 0) {		// A splash: its age, 16 with a ring, 32 if it's the other way round
		if (splashes == NULL) {
			x1 = x0;
			return;
		}
		uint8_t ring = thing.shown >> 4 & 1, age = (thing.shown & 15) - 1, line = y - thing.top, from = splashes->from[ring][age][line], to = splashes->to[ring][age][line];
		x0 = thing.left + (thing.shown & 32 ? 19 - to : from);
		x1 = thing.left + (thing.shown & 32 ? 19 - from : to);
	} else if (kind == RAIN) {
		int16_t front = x0 + 1 + thing.h * WIND / 16, back = thing.top + thing.h - 1 - y;
		x0 = front - (back * WIND + 15) / 16 - 1;
		x1 = front - back * WIND / 16 + 3;
	}
}

HOT void FaceEffect::draw(uint8_t d, int16_t bottom, uint8_t brightness, Push push, void *context) {
	if (!ready[d]) {
		return;
	}
	bottom = bottom < H ? bottom : H;

	Thing before[MOST];
	memcpy(before, things[d], sizeof(before));
	for (uint8_t n = 0; n < count(); n++) {
		Thing &thing = things[d][n];
		area(thing, thing.left, thing.top, thing.w, thing.h);
		if (kind == RAIN) {
			thing.shown = thing.phase == 0 ? 0 : thing.phase | thing.shape << 4 | (thing.turn & 1) << 5;
		} else if (kind == STARS && thing.size != FALLING) {
			uint8_t up = thing.phase < 128 ? thing.phase : 255 - thing.phase;		// 0 to 127 and back
			thing.shown = (stars[thing.size].white * (150 + up * 105 / 127) / 255) & 0xf4;
		}
	}
	for (uint8_t n = 0; n < count(); n++) {
		const Thing &was = before[n], &is = things[d][n];
		if (kind == STARS && is.size != FALLING && was.w > 0 && was.shown == is.shown) {
			continue;	// It's there already
		}
		for (int16_t y = was.w > 0 && was.top < is.top ? was.top : is.top; ; y++) {
			bool old = was.w > 0 && y >= was.top && y < was.top + was.h, now = y >= is.top && y < is.top + is.h;
			if (y >= bottom || (y >= is.top + is.h && (was.w == 0 || y >= was.top + was.h))) {
				break;
			}
			if (y < 0 || (!old && !now)) {
				continue;
			}
			int16_t from = 0, to = 0, from2 = 0, to2 = 0;
			if (old) across(was, y, from, to);
			if (now) across(is, y, from2, to2);
			// Both at once, unless there's more than a little between them
			if (from < to && from2 < to2 && from <= to2 + 2 && from2 <= to + 2) {
				from = from < from2 ? from : from2;
				to = to > to2 ? to : to2;
				to2 = from2;
			}
			if (from < to) row(d, from, to, y, brightness, push, context);
			if (from2 < to2) row(d, from2, to2, y, brightness, push, context);
		}
	}
}
