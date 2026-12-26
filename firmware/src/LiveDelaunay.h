#ifndef _LIVE_DELAUNAY_H
#define _LIVE_DELAUNAY_H

#include <stdint.h>

/*
 * The triangulation of Delaunay (1934): of all ways to join points into triangles, the one where no point is within the circle through the
 * corners of a triangle. Points go in one by one: find the triangle that it's in, make three of that, and flip edges until the rule holds again
 * (Lawson, 1977). Points that come in are near each other, so finding takes a few steps from the last one. Checked by test/delaunay.
 */
struct Delaunay {
	static const uint8_t MOST = 70;			// Points, with the four corners
	static const uint16_t TRIANGLES = 2 * MOST;
	static const int16_t NOBODY = -1;

	int16_t x[MOST], y[MOST];					// Up to 4096 to each side
	uint8_t corner[TRIANGLES][3];				// Clockwise as it's seen, with y down
	int16_t beside[TRIANGLES][3];				// The triangle across from each corner
	uint16_t many;

	// More than 0 if c is to the right of the way from a to b
	int32_t side(uint8_t a, uint8_t b, int32_t cx, int32_t cy) const { return (int32_t)(x[b] - x[a]) * (cy - y[a]) - (int32_t)(y[b] - y[a]) * (cx - x[a]); }

	// Whether point p is within the circle through the corners of a triangle
	bool within(uint16_t t, uint8_t p) const {
		const uint8_t *c = corner[t];
		int32_t ax = x[c[0]] - x[p], ay = y[c[0]] - y[p], bx = x[c[1]] - x[p], by = y[c[1]] - y[p], cx = x[c[2]] - x[p], cy = y[c[2]] - y[p];
		return (int64_t)(ax * ax + ay * ay) * (bx * cy - cx * by) + (int64_t)(bx * bx + by * by) * (cx * ay - ax * cy) + (int64_t)(cx * cx + cy * cy) * (ax * by - bx * ay) > 0;
	}

	// Its corners are the last four points, that are around all others: from the top left, clockwise
	void begin(uint8_t first) {
		const uint8_t a = first, b = first + 1, c = first + 2, d = first + 3;
		set(0, a, b, c, NOBODY, 1, NOBODY);
		set(1, a, c, d, NOBODY, NOBODY, 0);
		many = 2;
		last = 0;
	}

	void add(uint8_t p) {
		int16_t t = last;
		for (uint8_t tries = 0; tries < 250; tries++) {
			uint8_t i = 0;
			for (; i < 3; i++) {
				if (side(corner[t][(i + 1) % 3], corner[t][(i + 2) % 3], x[p], y[p]) < 0 && beside[t][i] != NOBODY) {
					break;
				}
			}
			if (i == 3) {
				break;
			}
			t = beside[t][i];
		}
		for (uint8_t c : corner[t]) {
			if (x[c] == x[p] && y[c] == y[p]) {		// There's one already
				return;
			}
		}
		const uint8_t a = corner[t][0], b = corner[t][1], c = corner[t][2];
		const int16_t na = beside[t][0], nb = beside[t][1], nc = beside[t][2], u = many, v = many + 1;
		many += 2;
		set(t, p, b, c, na, u, v);
		set(u, p, c, a, nb, v, t);
		set(v, p, a, b, nc, t, u);
		tell(nb, t, u);
		tell(nc, t, v);
		last = t;
		// Across from the new point there may be one within the circle now
		int16_t waits[48];
		uint8_t n = 0;
		waits[n++] = t;
		waits[n++] = u;
		waits[n++] = v;
		for (uint16_t flips = 0; n > 0 && flips < 400; flips++) {
			t = waits[--n];
			int16_t o = beside[t][0];				// The new point is always the first corner
			if (o == NOBODY) {
				continue;
			}
			uint8_t i = beside[o][0] == t ? 0 : beside[o][1] == t ? 1 : 2, q = corner[o][i];
			if (!within(t, q)) {
				continue;
			}
			const uint8_t e = corner[t][1], f = corner[t][2];
			// p e f and q f e become p e q and p q f
			const int16_t pe = beside[t][2], pf = beside[t][1], qe = beside[o][(i + 1) % 3], qf = beside[o][(i + 2) % 3];
			set(t, p, e, q, qe, o, pe);
			set(o, p, q, f, qf, pf, t);
			tell(qe, o, t);
			tell(pf, t, o);
			if (n < 46) {
				waits[n++] = t;
				waits[n++] = o;
			}
		}
	}

private:
	int16_t last;

	void set(uint16_t t, uint8_t a, uint8_t b, uint8_t c, int16_t na, int16_t nb, int16_t nc) {
		corner[t][0] = a;
		corner[t][1] = b;
		corner[t][2] = c;
		beside[t][0] = na;
		beside[t][1] = nb;
		beside[t][2] = nc;
	}
	void tell(int16_t t, int16_t was, int16_t is) {
		if (t != NOBODY) {
			for (int16_t &b : beside[t]) {
				if (b == was) {
					b = is;
					return;
				}
			}
		}
	}
};

#endif
