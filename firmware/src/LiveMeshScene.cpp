#include "LiveCanvas.h"
#include "LiveDelaunay.h"
#include "LiveMeshPoints.h"

/*
 * Delaunay's triangulation, see LiveScenes.cpp and LiveDelaunay.h: the digit is points along its outline among other points, and it's worked out
 * anew for every frame what triangles they make. When the digit changes a wave goes through it: each point goes to its place in the new one when
 * the wave gets there, and the triangles between them keep changing partners. The circles are those of the rule: none has a point in it.
 */

static const uint8_t MESH_LINE = 40, MESH_SCALE = 60, MESH_DARK = 160, MESH_LIGHT = 172, MESH_CIRCLE = 184;

void LiveClock::setMeshColors() {
	static const Tone tones[] = { { 0, 7, 11, 24 }, { 39, 36, 62, 104 }, { 40, 34, 58, 96 }, { 59, 92, 138, 190 }, { 60, 44, 92, 142 }, { 78, 34, 128, 142 }, { 98, 32, 160, 136 }, { 116, 62, 186, 116 }, { 134, 124, 210, 80 }, { 148, 188, 223, 40 }, { 159, 253, 231, 52 },
		{ 160, 8, 30, 48 }, { 171, 20, 70, 84 }, { 172, 190, 226, 246 }, { 183, 255, 255, 255 }, { 184, 255, 112, 64 }, { 199, 255, 196, 140 } };
	mixTones(colors, tones);
}

HOT_ONE void LiveClock::drawDelaunay(Canvas &c) {
	const uint8_t d = c.display;
	enum { AROUND_IT, IN_IT, MOVES, EDGE_OF_IT, KINDS };
	static const uint8_t N = MESH_POINTS, ROUND = 7, CROSSED = 80;
	struct Edge {				// That goes through this row, or nearly
		int32_t x, step;		// Where, in 1/4096 of 1/8 pixel, and how much further each row
		int16_t half;			// How wide it is there, to each side
		uint16_t color;			// Of what's to the right of it
		uint8_t top, foot, kind;
	};
	struct Room {
		Delaunay mesh;
		uint16_t shade[Delaunay::TRIANGLES];
		uint8_t in[Delaunay::TRIANGLES];		// How much of a triangle is in the digit, of 8, and from 16 on that it moves
		uint8_t live[N], done[N];				// How much a point moves now, and how far it is, 0 to 255
		uint8_t order[N];
		int16_t place[N];
		uint8_t begins[Delaunay::TRIANGLES][3];		// In which eight rows an edge does, or 255 if it's the other triangle's
		Edge edges[CROSSED];
		int16_t cx[ROUND], cy[ROUND], cr[ROUND];
	};
	static_assert(SCRATCH >= sizeof(Room), "Scenes need more memory");
	static_assert(Delaunay::MOST >= N + 4, "It has four corners too");
	Room &r = *(Room *)c.scratch();
	Delaunay &mesh = r.mesh;

	auto numberOf = [](char g) { return g >= '0' && g <= ':' ? g - '0' : g == 'a' ? 11 : g == 'p' ? 12 : 13; };
	const uint8_t to = numberOf(shapes[d]), from = numberOf(flipFrom[d]);
	const int32_t t = ages[d], SPREAD = lives[d] < 40 ? 6 : lives[d] < 300 ? 22 : 38, TAKES = lives[d] < 40 ? 10 : lives[d] < 300 ? 20 : 30;
	const bool moving = t <= SPREAD + TAKES + 1;
	uint8_t &waits = things[d][0];
	if (!c.all && !moving && waits > 0 && waits < 8) {		// It only wobbles, so every seventh time will do: sending it takes longest
		waits--;
		return;
	}
	waits = things[d][1] != 77 ? 1 + d : 6;				// Each at another time
	things[d][1] = 77;

	// ---- Where the points are, in 1/8 pixel ----
	const uint32_t luck = chance(shapes[d] + flipFrom[d] * 31, d);
	const int32_t ex = (luck & 1 ? 10 : 125) * 8, ey = (20 + (luck >> 4) % 200) * 8;		// Where the wave comes from
	const int32_t wobble = 100 + more(200);
	for (uint8_t i = 0; i < N; i++) {
		int32_t x1 = (meshPoints[to][i][0] - MESH_LEFT) * 8, y1 = (meshPoints[to][i][1] - MESH_UP) * 8, x0 = x1, y0 = y1, k = 256, live = 0;
		uint32_t s = chance(i, 7);
		if (moving) {
			x0 = (meshPoints[from][i][0] - MESH_LEFT) * 8;
			y0 = (meshPoints[from][i][1] - MESH_UP) * 8;
			int32_t far = rootOf((x0 - ex) * (x0 - ex) + (y0 - ey) * (y0 - ey));
			k = gently(t - far * SPREAD / 2100, TAKES);
			live = wave((uint8_t)(k / 2));				// 0, 256 half way, and 0 again
			int32_t dx = x1 - x0, dy = y1 - y0, bow = ((int32_t)(s >> 8 & 63) - 32) * live / 64;		// Not in a straight line
			x0 += dx * k / 256 - dy * bow / 256;
			y0 += dy * k / 256 + dx * bow / 256;
			if (far > 0) {								// And all of it is pushed along by the wave
				x0 += (x0 - ex) * live / (far + 200) * 72 / 256;
				y0 += (y0 - ey) * live / (far + 200) * 72 / 256;
			}
		}
		bool outline = meshAfter[to][i % MESH_OUTLINE] != i;
		int32_t wide = (i < MESH_OUTLINE && outline ? 11 : 34) * wobble / 100;
		mesh.x[i] = x0 + wave((uint8_t)(frame * (2 + (s & 1)) / 4 + (s >> 16))) * wide / 256 + (int32_t)(s >> 3 & 3);
		mesh.y[i] = y0 + wave((uint8_t)(frame * (3 - (s & 1)) / 4 + (s >> 24))) * wide / 256 + (int32_t)(s >> 5 & 3);
		r.live[i] = least(live, 255);
		r.done[i] = least(k, 255);
	}

	// ---- The triangles ----
	static const int16_t beyond[4][2] = { { -700, -700 }, { 1800, -700 }, { 1800, 2700 }, { -700, 2700 } };
	for (uint8_t i = 0; i < 4; i++) {
		mesh.x[N + i] = beyond[i][0];
		mesh.y[N + i] = beyond[i][1];
	}
	for (uint8_t i = 0; i < N; i++) {			// To and fro, from the top down, so the next one is near
		int32_t row = within((mesh.y[i] + 128) / 200, 0, 11), mine = r.place[i] = row * 2600 + (row & 1 ? 1500 - mesh.x[i] : mesh.x[i] + 500);
		uint8_t at = i;
		for (; at > 0 && r.place[r.order[at - 1]] > mine; at--) {
			r.order[at] = r.order[at - 1];
		}
		r.order[at] = i;
	}
	mesh.begin(N);
	for (uint8_t i : r.order) {
		mesh.add(i);
	}
	auto inside = [](uint8_t glyph, int32_t x, int32_t y) {
		bool in = false;
		x += MESH_LEFT * 8;
		y += MESH_UP * 8;
		for (uint8_t i = 0; i < MESH_OUTLINE; i++) {
			const uint8_t *a = meshPoints[glyph][i], *b = meshPoints[glyph][meshAfter[glyph][i]];
			int32_t ay = a[1] * 8, by = b[1] * 8;
			if ((ay > y) != (by > y) && x < a[0] * 8 + (b[0] - a[0]) * 8 * (y - ay) / (by - ay)) {
				in = !in;
			}
		}
		return in;
	};
	uint8_t circles = 0;
	auto circle = [&](uint16_t t) {
		const uint8_t *q = mesh.corner[t];
		float ax = mesh.x[q[1]] - mesh.x[q[0]], ay = mesh.y[q[1]] - mesh.y[q[0]], bx = mesh.x[q[2]] - mesh.x[q[0]], by = mesh.y[q[2]] - mesh.y[q[0]], e = 2 * (ax * by - ay * bx);
		if (e < 100 || circles >= ROUND) {
			return;
		}
		float a = ax * ax + ay * ay, b = bx * bx + by * by, x = (by * a - ay * b) / e, y = (ax * b - bx * a) / e;
		int32_t far = rootOf((int32_t)least(x * x + y * y, 4000000));
		if (far < 560) {
			r.cx[circles] = mesh.x[q[0]] + (int32_t)x;
			r.cy[circles] = mesh.y[q[0]] + (int32_t)y;
			r.cr[circles++] = far;
		}
	};
	const uint8_t shown = chance((frame + d * 40) / 100, d + 50) % MESH_POINTS;		// Now and then the rule is tried on one of them
	const bool tried = !moving && (frame + d * 40) % 100 < 55;
	int16_t trial = Delaunay::NOBODY;
	uint32_t least_ = ~0u;
	for (int16_t t = 0; t < mesh.many; t++) {
		const uint8_t *q = mesh.corner[t];
		int32_t x = (mesh.x[q[0]] + mesh.x[q[1]] + mesh.x[q[2]]) / 3, y = (mesh.y[q[0]] + mesh.y[q[1]] + mesh.y[q[2]]) / 3;
		const uint32_t own = chance((q[0] + 1) * (q[1] + 1) * (q[2] + 1), q[0] + q[1] + q[2]);
		uint8_t in = 0, live = 0;
		if (moving) {
			bool corner = q[0] >= N || q[1] >= N || q[2] >= N;
			int32_t k = corner ? 255 : (r.done[q[0]] + r.done[q[1]] + r.done[q[2]]) / 3;
			live = corner ? 0 : (r.live[q[0]] + r.live[q[1]] + r.live[q[2]]) / 3;
			in = corner ? 0 : ((k < 250 && inside(from, x, y) ? 255 - k : 0) + (k > 5 && inside(to, x, y) ? k : 0) + 16) / 32;
			if (live > 110 && own % 11 == 0) {
				circle(t);
			}
		} else if (q[0] < N && q[1] < N && q[2] < N) {
			in = inside(to, x, y) ? 8 : 0;
		}
		if (tried && (q[0] == shown || q[1] == shown || q[2] == shown) && own < least_ && x > 80 && x < 1000 && y > 80 && y < 1840) {
			least_ = own;
			trial = t;
		}
		// In the digit a scale as in papers, of something that drifts through it. Around it they're all but dark.
		int32_t value = 84 - y / 26 + wave((uint8_t)(x / 11 + y / 19 + frame)) / 20 + (int32_t)(own % 19) - 9;
		uint16_t color = c.color(within(3 + own % 13 + live / 11, 0, 39));
		if (in) {
			color = blend(color, c.color(MESH_SCALE + within(value, 14, 99)), in);
		}
		r.shade[t] = live > 125 ? blend(color, c.color(MESH_LIGHT), 1) : color;
		r.in[t] = in | (live > 90 ? 16 : 0);
	}
	if (trial != Delaunay::NOBODY) {
		circle(trial);
	}

	// ---- The rows ----
	static const uint8_t inks[KINDS][3] = { { MESH_LINE + 8, 7, 4 }, { MESH_DARK + 4, 5, 4 }, { MESH_LIGHT, 6, 4 }, { MESH_LIGHT + 8, 8, 7 } };		// Colour, how much of it, and how wide
	auto stroke = [&](int32_t from, int32_t till, uint16_t color, int32_t much) {
		from = most(from, 0);
		till = least(till, WIDE * 8);
		for (int32_t x = from >> 3; x * 8 < till; x++) {
			int32_t part = (least(till, x * 8 + 8) - most(from, x * 8)) * much / 8;
			if (part > 0) {
				c.pixels[x] = blend(c.pixels[x], color, part);
			}
		}
	};
	for (int16_t t = 0; t < mesh.many; t++) {
		for (uint8_t e = 0; e < 3; e++) {
			const int32_t a = mesh.y[mesh.corner[t][(e + 1) % 3]], b = mesh.y[mesh.corner[t][(e + 2) % 3]], first = (least(a, b) - 6) >> 3;
			r.begins[t][e] = mesh.beside[t][e] < t || first >= HIGH || most(a, b) < -2 ? 255 : most(first, 0) >> 3;
		}
	}
	uint8_t many = 0;
	for (int32_t y = 0; y < HIGH; y++) {
		c.same(y, 0);
		const int32_t at = y * 8 + 4;
		// Those that begin in the next eight rows
		for (int16_t t = 0; y % 8 == 0 && t < mesh.many; t++) {
			for (uint8_t e = 0; e < 3; e++) {
				if (r.begins[t][e] != y >> 3 || many >= CROSSED) {
					continue;
				}
				const int16_t o = mesh.beside[t][e];
				uint8_t a = mesh.corner[t][(e + 1) % 3], b = mesh.corner[t][(e + 2) % 3];
				const bool down = mesh.y[a] <= mesh.y[b];			// Then this triangle is to the left of it
				if (!down) {
					uint8_t was = a;
					a = b;
					b = was;
				}
				const int32_t ay = mesh.y[a], by = mesh.y[b], first = (ay - 6) >> 3;
				const int32_t dx = mesh.x[b] - mesh.x[a], dy = most(by - ay, 1), start = most(first, y);
				const uint8_t in = r.in[t], other = r.in[o], kind = size((in & 15) - (other & 15)) > 3 ? EDGE_OF_IT : (in | other) & 16 ? MOVES : (in & 15) > 3 ? IN_IT : AROUND_IT;
				Edge &edge = r.edges[many++];
				edge.step = dx * 32768 / dy;
				edge.x = mesh.x[a] * 4096 + (int32_t)((int64_t)dx * 4096 * (start * 8 + 4 - ay) / dy);
				edge.half = least(inks[kind][2] * rootOf(dx * dx + dy * dy) / dy, 9999);
				edge.color = r.shade[down ? o : t];
				edge.top = a;
				edge.foot = b;
				edge.kind = kind;
			}
		}
		// Each goes on, those that are through go, and they're kept from left to right: they seldom have to change places
		for (uint8_t i = 0; i < many; i++) {
			if (mesh.y[r.edges[i].foot] < at - 6) {
				for (uint8_t k = i--; k + 1 < many; k++) {
					r.edges[k] = r.edges[k + 1];
				}
				many--;
				continue;
			}
			for (uint8_t k = i; k > 0 && r.edges[k - 1].x + (r.edges[k - 1].step >> 4) > r.edges[k].x + (r.edges[k].step >> 4); k--) {
				Edge was = r.edges[k];
				r.edges[k] = r.edges[k - 1];
				r.edges[k - 1] = was;
			}
		}
		uint16_t color = c.color(3);
		int32_t x = 0;
		for (uint8_t i = 0; i < many; i++) {
			const Edge &edge = r.edges[i];
			if (mesh.y[edge.top] <= at && mesh.y[edge.foot] > at) {
				for (int32_t to = least(((edge.x >> 12) + 3) >> 3, WIDE); x < to; x++) {
					c.pixels[x] = color;
				}
				color = edge.color;
			}
		}
		for (; x < WIDE; x++) {
			c.pixels[x] = color;
		}
		for (uint8_t last = 0; last < 2; last++) {			// The edge of the digit over the others
			for (uint8_t i = 0; i < many; i++) {
				const Edge &edge = r.edges[i];
				if ((edge.kind == EDGE_OF_IT) == (last == 1) && mesh.y[edge.top] - 6 <= at) {
					const int32_t wide = inks[edge.kind][2], ax = mesh.x[edge.top], bx = mesh.x[edge.foot], x = edge.x >> 12;
					stroke(most(x - edge.half, least(ax, bx) - wide), least(x + edge.half, most(ax, bx) + wide), c.color(inks[edge.kind][0]), inks[edge.kind][1]);
				}
			}
		}
		for (uint8_t i = 0; i < circles; i++) {
			int32_t dy = size(at - r.cy[i]), out = r.cr[i] + 4, in = r.cr[i] - 4;
			if (dy < out) {
				int32_t b = rootOf(out * out - dy * dy), a = dy < in ? rootOf(in * in - dy * dy) : 0;
				stroke(r.cx[i] - b, r.cx[i] - a, c.color(MESH_CIRCLE), 7);
				stroke(r.cx[i] + a, r.cx[i] + b, c.color(MESH_CIRCLE), 7);
			}
		}
		for (uint8_t i = 0; i < N; i++) {
			if (size(at - mesh.y[i]) < 18) {
				bool marked = trial != Delaunay::NOBODY && (mesh.corner[trial][0] == i || mesh.corner[trial][1] == i || mesh.corner[trial][2] == i), outline = i < MESH_OUTLINE && meshAfter[to][i] != i;
				c.disc(mesh.x[i], mesh.y[i], marked ? 20 : r.live[i] > 60 ? 17 : outline ? 14 : 11, y, marked ? MESH_CIRCLE + 6 : r.live[i] > 60 || outline ? MESH_LIGHT + 11 : MESH_LINE + 19);
			}
		}
		if (y % 20 == 10 || y == HIGH - 1 || y == HIGH - 2) {		// A scale along two sides
			for (int32_t x = 0; x < WIDE; x += y % 20 == 10 ? 1 : 15) {
				if (y % 20 != 10 || x < (y % 100 == 50 ? 7 : 4)) {
					c.dot(x, MESH_LINE + 16);
				}
			}
		}
		c.put(y);
		for (uint8_t i = 0; i < many; i++) {
			if (((mesh.y[r.edges[i].top] - 6) >> 3) <= y) {
				r.edges[i].x += r.edges[i].step;
			}
		}
	}
}
