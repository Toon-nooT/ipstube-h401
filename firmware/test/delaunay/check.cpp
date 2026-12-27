// Checks LiveDelaunay.h by the definition, on a computer: zig c++ -O2 check.cpp && a.exe
#include <stdio.h>
#include <stdlib.h>
#include <set>
#include <utility>
#include "../../src/LiveDelaunay.h"

int main() {
	static Delaunay d;
	long rounds = 0, within = 0, flat = 0, wrongWay = 0, holes = 0, lost = 0, most = 0;
	for (int round = 0; round < 20000; round++) {
		int n = 4 + rand() % 63, kind = round % 4;
		std::set<std::pair<int, int>> places;
		for (int i = 0; i < n; i++) {
			d.x[i] = kind == 1 ? rand() % 12 * 80 : kind == 2 ? 500 + rand() % 9 : rand() % 1336 - 128;		// By chance, on a grid, all in one spot, or on a line
			d.y[i] = kind == 1 ? rand() % 20 * 80 : kind == 2 ? 900 + rand() % 9 : kind == 3 ? 700 : rand() % 2040 - 64;
			places.insert({ d.x[i], d.y[i] });
		}
		int16_t left = -700, top = -700, right = 1800, foot = 2700;
		d.x[n] = left; d.y[n] = top; d.x[n + 1] = right; d.y[n + 1] = top; d.x[n + 2] = right; d.y[n + 2] = foot; d.x[n + 3] = left; d.y[n + 3] = foot;
		d.begin(n);
		for (int i = 0; i < n; i++) d.add(i);
		rounds++;
		long long area = 0;
		std::set<std::pair<int, int>> seen;
		for (int t = 0; t < d.many; t++) {
			const uint8_t *c = d.corner[t];
			long s = d.side(c[0], c[1], d.x[c[2]], d.y[c[2]]);
			area += s;
			if (s < 0) wrongWay++;
			if (s == 0) flat++;
			for (int i = 0; i < 3; i++) {
				if (c[i] < n) seen.insert({ d.x[c[i]], d.y[c[i]] });
				int o = d.beside[t][i];
				if (o >= 0 && d.beside[o][0] != t && d.beside[o][1] != t && d.beside[o][2] != t) holes++;
			}
			for (int p = 0; p < n + 4 && s > 0; p++) if (d.within(t, p)) { within++; break; }
		}
		if (area != 2LL * (right - left) * (foot - top)) holes++;
		lost += places.size() - seen.size();
		most = d.many > most ? d.many : most;
	}
	printf("%ld triangulations: %ld triangles with a point within their circle, %ld flat, %ld the wrong way around, %ld holes, %ld points lost; %ld triangles at most\n", rounds, within, flat, wrongWay, holes, lost, most);
	return within || wrongWay || holes || lost;
}
