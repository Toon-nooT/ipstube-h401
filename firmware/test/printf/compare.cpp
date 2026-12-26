// Compares SmallPrintf.h with the C library's own, on a computer: zig c++ -D__USE_MINGW_ANSI_STDIO=1 compare.cpp && a.exe
#include <stdio.h>
#include <stdlib.h>
#include <initializer_list>
#include "../../src/SmallPrintf.h"

static int mine(char *to, size_t room, const char *f, ...) {
	va_list ap;
	va_start(ap, f);
	SmallPrintf::Text text(to, room);
	int n = SmallPrintf::format(text, f, ap);
	text.end();
	va_end(ap);
	return n;
}

static long tried = 0, wrong = 0;
#define TRY(room, f, ...) do { char a[400], b[400]; memset(a, 1, sizeof(a)); memset(b, 1, sizeof(b)); int x = mine(a, room, f, ##__VA_ARGS__), y = snprintf(b, room, f, ##__VA_ARGS__); tried++; \
	if (x != y || strcmp(a, b) != 0 || a[room] != 1) { if (wrong++ < 25) printf("%-14s [%s] %d, not [%s] %d\n", f, a, x, b, y); } } while (0)

static int scanned(const char *in, const char *f, ...) {
	va_list ap;
	va_start(ap, f);
	int n = SmallPrintf::scan(in, f, ap);
	va_end(ap);
	return n;
}

// As newlib's tzset() reads a time zone
static void zone(const char *tz) {
	for (const char *in = tz; *in != 0; in++) {
		char a[2][16] = {}, *w[2] = { a[0], a[1] };
		int na[2] = { -9, -9 }, r[2];
		unsigned short h[2] = {}, m[2] = {}, s[2] = {};
		int n1[2] = {}, n2[2] = {}, n3[2] = {};
#define BOTH(f, ...) do { tried++; { const int i = 0; r[0] = scanned(in, f, __VA_ARGS__); } { const int i = 1; r[1] = sscanf(in, f, __VA_ARGS__); } \
	if (r[0] != r[1] || strcmp(a[0], a[1]) || na[0] != na[1] || h[0] != h[1] || m[0] != m[1] || s[0] != s[1] || n1[0] != n1[1] || n2[0] != n2[1] || n3[0] != n3[1]) { wrong++; printf("scan \"%s\" of \"%s\": %d, not %d\n", f, in, r[0], r[1]); } } while (0)
		BOTH("%10[^0-9,+-]%n", w[i], &na[i]);
		BOTH("%10[-+0-9A-Za-z]%n", w[i], &na[i]);
		BOTH("%hu%n:%hu%n:%hu%n", &h[i], &n1[i], &m[i], &n2[i], &s[i], &n3[i]);
		BOTH("M%hu%n.%hu%n.%hu%n", &h[i], &n1[i], &m[i], &n2[i], &s[i], &n3[i]);
		BOTH("/%hu%n:%hu%n:%hu%n", &h[i], &n1[i], &m[i], &n2[i], &s[i], &n3[i]);
		BOTH(" %hx%n %hd%n%hu%n", &h[i], &n1[i], &m[i], &n2[i], &s[i], &n3[i]);
	}
}

static uint64_t seed = 88172645463325252ull;
static uint64_t next() { seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17; return seed; }

int main() {
	const char *flags[] = { "", "-", "0", "+", " ", "#", "-+", "0+", "0#", "-#", "0 ", "-0" }, *texts[] = { "", "a", "clock", "a rather long text, with (some) %d signs", "\xc3\xa9t\xc3\xa9" };
	for (long k = 0; k < 3000000; k++) {
		char f[40], w[8] = "", p[8] = "";
		uint64_t v = next() >> (next() % 64), r = next();
		if (r & 1) sprintf(w, "%d", (int)(r >> 8 & 31));
		if (r & 2) sprintf(p, ".%d", (int)(r >> 16 & 15));
		const char *g = flags[(r >> 24) % 12];
		size_t room = r & 4 ? 300 : 1 + (r >> 32) % 20;
		static const char kinds[] = "diuxXo";
		char kind = kinds[(r >> 40) % 6];
		if (strchr(g, '#') && kind == 'o' && !strcmp(p, ".0")) kind = 'x';		// There the one of MinGW doesn't do as the standard says
		if (strchr(g, '#') && (kind == 'd' || kind == 'i' || kind == 'u')) kind = 'x';
		if ((strchr(g, '+') || strchr(g, ' ')) && kind != 'd') kind = 'i';
		switch ((r >> 48) % 9) {
			case 0: sprintf(f, "<%%%s%s%s%c>", g, w, p, kind); TRY(room, f, (int)v); break;
			case 1: sprintf(f, "<%%%s%s%sl%c>", g, w, p, kind); TRY(room, f, (long)v); break;
			case 2: sprintf(f, "<%%%s%s%sll%c>", g, w, p, kind); TRY(room, f, (long long)v); break;
			case 3: sprintf(f, "<%%%s%s%shh%c>", g, w, p, kind); TRY(room, f, (int)v); break;
			case 4: sprintf(f, "<%%%s%s%sh%c>", g, w, p, kind); TRY(room, f, (int)v); break;
			case 5: sprintf(f, "<%%%s%s%s>", strchr(g, '-') ? "-" : "", w, p); strcpy(f + strlen(f) - 1, "s>"); TRY(room, f, texts[v % 5]); break;
			case 6: sprintf(f, "<%%%s%sc>", strchr(g, '-') ? "-" : "", w); TRY(room, f, (int)('!' + v % 90)); break;
			case 7: TRY(room, "%*.*d|%-*s|%%", (int)(v % 30) - 15, (int)(v >> 8 & 7), (int)(v >> 16), (int)(v >> 12 & 15), "x"); break;
			default: {		// What a clock has to do with: temperatures, places, percentages
				double x = ((double)(int64_t)(next() >> 20) / 4096.0) / (1ull << (next() % 44)) * (r >> 60 & 1 ? -1 : 1);
				int places = (r >> 16) % 7;
				sprintf(f, "%%%s%s.%df", g, w, places);
				TRY(room, f, x);
			}
		}
	}
	TRY(300, "%.0f %.0f %.0f %.0f %.1f %.2f", 0.5, 1.5, 2.5, -0.5, 0.25, 1.005);
	TRY(300, "%f %.3f %F", 50.85034, 4.35171, -273.15);
	TRY(300, "esp32-%06llx", 0xc9ff847eull);
	TRY(300, "%s %02d:%02d:%02d %5.1f%%", "ok", 7, 5, 9, 99.95);
	for (const char *tz : { "CET-1CEST,M3.5.0,M10.5.0/3", "GMT0BST,M3.5.0/1,M10.5.0", "EST5EDT,M3.2.0,M11.1.0", "<+0330>-3:30", "NZST-12NZDT,M9.5.0,M4.1.0/3", "IST-5:30", "AEST-10AEDT,M10.1.0,M4.1.0/3:00:00", "PST8PDT,J60/2,300", "UTC0", " 12 0x1f -7 abc", "fe80::1" }) zone(tz);
	printf("%ld tried, %ld wrong\n", tried, wrong);
	return wrong != 0;
}
