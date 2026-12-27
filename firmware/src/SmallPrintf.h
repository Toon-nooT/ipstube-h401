#ifndef _SMALL_PRINTF_H
#define _SMALL_PRINTF_H

#include <math.h>
#include <stdarg.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <sys/types.h>

/*
 * What printf() and the like do, in 2 KB. The C library has four versions of it in the firmware, 50 KB together. See
 * SmallPrintf.cpp. This part is on its own so that it can be compared with a real one on a computer: test/printf.
 *
 * format() knows the flags - + 0 # and space, a width, a precision, *, h hh l ll z t j, and d i u x X o c s p f F e E g G %. Of a double it
 * has 9 digits behind the point at most, and up to 18 before it, which is what 64 bits can hold. e and g come out as f.
 */
namespace SmallPrintf {
	struct Sink {
		virtual void put(const char *text, size_t length) = 0;
	};

	static void pad(Sink &sink, char c, int many) {
		char some[16];
		memset(some, c, sizeof(some));
		for (; many > 0; many -= sizeof(some)) {
			sink.put(some, many < (int)sizeof(some) ? many : sizeof(some));
		}
	}

	// Digits before end, at least so many. Returns where they start.
	static char *digits(char *end, uint64_t value, unsigned base, bool upper, int least) {
		char *at = end;
		const char *set = upper ? "0123456789ABCDEF" : "0123456789abcdef";
		while (value > 0xffffffffu) {		// Dividing 64 bits is slow
			*--at = set[value % base];
			value /= base;
		}
		for (uint32_t low = value; low != 0; low /= base) {
			*--at = set[low % base];
		}
		while (end - at < least) {
			*--at = '0';
		}
		return at;
	}

	static int format(Sink &sink, const char *f, va_list ap) {
		int total = 0;
		for (;;) {
			const char *from = f;
			while (*f != 0 && *f != '%') {
				f++;
			}
			if (f > from) {
				sink.put(from, f - from);
				total += f - from;
			}
			if (*f == 0) {
				return total;
			}
			f++;

			bool left = false, plus = false, space = false, alt = false, zero = false;
			for (;; f++) {
				if (*f == '-') left = true;
				else if (*f == '+') plus = true;
				else if (*f == ' ') space = true;
				else if (*f == '#') alt = true;
				else if (*f == '0') zero = true;
				else break;
			}
			int width = 0, precision = -1;
			if (*f == '*') {
				width = va_arg(ap, int);
				if (width < 0) {
					left = true;
					width = -width;
				}
				f++;
			} else {
				for (; *f >= '0' && *f <= '9'; f++) width = width * 10 + *f - '0';
			}
			if (*f == '.') {
				f++;
				precision = 0;
				if (*f == '*') {
					precision = va_arg(ap, int);
					f++;
				} else {
					for (; *f >= '0' && *f <= '9'; f++) precision = precision * 10 + *f - '0';
				}
			}
			int size = 0;		// -2 hh, -1 h, 1 l, 2 ll
			for (;; f++) {
				if (*f == 'h') size--;
				else if (*f == 'l') size++;
				else if (*f == 'j' || *f == 'q' || *f == 'L') size = 2;
				else if (*f == 'z' || *f == 't') size = sizeof(size_t) == 8 ? 2 : 0;
				else break;
			}
			if (*f == 0) {
				return total;
			}

			const char c = *f++;
			char room[72], *end = room + sizeof(room), *at = end;
			const char *body = NULL;
			char before[3];			// A sign, or 0x
			int beforeHas = 0, length = 0, zeros = 0;
			switch (c) {
				case 'd':
				case 'i':
				case 'u':
				case 'x':
				case 'X':
				case 'o': {
					uint64_t value;
					if (c == 'd' || c == 'i') {
						int64_t v = size >= 2 ? va_arg(ap, long long) : size == 1 ? va_arg(ap, long) : va_arg(ap, int);
						v = size == -1 ? (short)v : size <= -2 ? (signed char)v : v;
						value = v < 0 ? 0 - (uint64_t)v : v;
						if (v < 0) before[beforeHas++] = '-';
						else if (plus) before[beforeHas++] = '+';
						else if (space) before[beforeHas++] = ' ';
					} else {
						value = size >= 2 ? va_arg(ap, unsigned long long) : size == 1 ? va_arg(ap, unsigned long) : va_arg(ap, unsigned int);
						value = size == -1 ? (unsigned short)value : size <= -2 ? (unsigned char)value : value;
					}
					at = digits(end, value, c == 'x' || c == 'X' ? 16 : c == 'o' ? 8 : 10, c == 'X', precision == 0 ? 0 : 1);
					if (alt && value != 0 && (c == 'x' || c == 'X')) {
						before[beforeHas++] = '0';
						before[beforeHas++] = c;
					} else if (alt && c == 'o' && (at == end || *at != '0')) {
						*--at = '0';
					}
					zeros = precision - (int)(end - at);
					zero = zero && precision < 0;
					break;
				}
				case 'p': {
					before[beforeHas++] = '0';
					before[beforeHas++] = 'x';
					at = digits(end, (uintptr_t)va_arg(ap, void *), 16, false, 1);
					break;
				}
				case 'c':
					*--at = (char)va_arg(ap, int);
					zero = false;
					break;
				case 's': {
					body = va_arg(ap, const char *);
					body = body == NULL ? "(null)" : body;
					while ((precision < 0 || length < precision) && body[length] != 0) {
						length++;
					}
					zero = false;
					break;
				}
				case 'f':
				case 'F':
				case 'e':
				case 'E':
				case 'g':
				case 'G': {
					double v = va_arg(ap, double);
					if (signbit(v)) {
						before[beforeHas++] = '-';
						v = -v;
					} else if (plus || space) {
						before[beforeHas++] = plus ? '+' : ' ';
					}
					if (isnan(v) || isinf(v) || v >= 1e18) {
						body = isnan(v) ? "nan" : "inf";		// Too large to print is close to that, for a clock
						length = 3;
						zero = false;
						break;
					}
					int behind = precision < 0 ? 6 : precision > 9 ? 9 : precision;
					uint32_t tens = 1;
					for (int i = 0; i < behind; i++) tens *= 10;
					uint64_t whole = (uint64_t)v;
					double rest = (v - whole) * tens;
					uint32_t part = (uint32_t)rest;
					rest -= part;
					if (rest > 0.5 || (rest == 0.5 && ((behind == 0 ? (uint32_t)whole : part) & 1))) {		// A half goes to the even one
						part++;
					}
					if (part >= tens) {
						part -= tens;
						whole++;
					}
					if (behind > 0) {
						at = digits(end, part, 10, false, behind);
					}
					if (behind > 0 || alt) {
						*--at = '.';
					}
					at = digits(at, whole, 10, false, 1);
					break;
				}
				case 'n':
					*va_arg(ap, int *) = total;
					continue;
				default:		// % too
					*--at = c;
					zero = false;
			}
			if (body == NULL) {
				body = at;
				length = end - at;
			}
			zeros = zeros < 0 ? 0 : zeros;
			int blank = width - beforeHas - zeros - length;
			blank = blank < 0 ? 0 : blank;
			if (zero && !left) {
				zeros += blank;
				blank = 0;
			}
			if (!left) pad(sink, ' ', blank);
			if (beforeHas > 0) sink.put(before, beforeHas);
			pad(sink, '0', zeros);
			if (length > 0) sink.put(body, length);
			if (left) pad(sink, ' ', blank);
			total += blank + beforeHas + zeros + length;
		}
	}

	// Into a string of a given size, which always ends with a 0 if there's room for that
	struct Text : Sink {
		char *to;
		size_t room, has = 0;
		Text(char *to, size_t room) : to(to), room(room) {}
		void put(const char *text, size_t length) override {
			if (has + 1 < room) {
				size_t now = room - 1 - has;
				now = length < now ? length : now;
				memcpy(to + has, text, now);
				has += now;
			}
		}
		void end() {
			if (room > 0) to[has] = 0;
		}
	};

	// What sscanf() does, for d u x s c n % and [sets], each with a width and h hh l ll
	static int scan(const char *in, const char *f, va_list ap) {
		const char *start = in;
		int found = 0;
		auto blank = [](char c) { return c == ' ' || (c >= '\t' && c <= '\r'); };
		while (*f != 0) {
			if (blank(*f)) {
				while (blank(*in)) in++;
				f++;
				continue;
			}
			if (*f != '%') {
				if (*in != *f) {
					return found == 0 && *in == 0 ? -1 : found;
				}
				in++;
				f++;
				continue;
			}
			f++;
			bool skip = *f == '*';
			f += skip;
			int width = 0, size = 0;
			for (; *f >= '0' && *f <= '9'; f++) width = width * 10 + *f - '0';
			for (; *f == 'h' || *f == 'l'; f++) size += *f == 'h' ? -1 : 1;
			char c = *f++;
			if (c == 'n') {
				if (!skip) *va_arg(ap, int *) = in - start;
				continue;
			}
			if (c != 'c' && c != '[') {
				while (blank(*in)) in++;
			}
			if (c == '%') {
				if (*in != '%') return found;
				in++;
				continue;
			}
			if (*in == 0) {
				return found == 0 ? -1 : found;
			}
			if (c == 'd' || c == 'u' || c == 'x' || c == 'X') {
				unsigned base = c == 'x' || c == 'X' ? 16 : 10;
				const char *last = width > 0 ? in + strnlen(in, width) : in + strlen(in);
				bool minus = *in == '-';
				if (in < last && (*in == '-' || *in == '+')) in++;
				uint64_t value = 0;
				int many = 0;
				if (base == 16 && last - in > 2 && in[0] == '0' && (in[1] | 32) == 'x') in += 2;
				for (; in < last; in++, many++) {
					int v = *in >= '0' && *in <= '9' ? *in - '0' : (*in | 32) >= 'a' && (*in | 32) <= 'f' ? (*in | 32) - 'a' + 10 : 99;
					if (v >= (int)base) break;
					value = value * base + v;
				}
				if (many == 0) return found;
				value = minus ? 0 - value : value;
				if (skip) continue;
				if (size <= -2) *va_arg(ap, unsigned char *) = value;
				else if (size == -1) *va_arg(ap, unsigned short *) = value;
				else if (size == 0) *va_arg(ap, unsigned int *) = value;
				else if (size == 1) *va_arg(ap, unsigned long *) = value;
				else *va_arg(ap, unsigned long long *) = value;
				found++;
			} else if (c == 's' || c == 'c' || c == '[') {
				const char *set = f, *setEnd = f;
				bool other = false;
				if (c == '[') {
					other = *set == '^';
					set += other;
					setEnd = set + (*set == ']');		// A ] that comes first is in the set
					while (*setEnd != 0 && *setEnd != ']') setEnd++;
					f = *setEnd != 0 ? setEnd + 1 : setEnd;
				}
				auto takes = [&](char v) {
					if (c == 'c') return true;
					if (c == 's') return !blank(v);
					bool in_ = false;
					for (const char *k = set; k < setEnd; k++) {
						if (k + 2 < setEnd && k[1] == '-') {
							in_ = in_ || (v >= k[0] && v <= k[2]);
							k += 2;
						} else {
							in_ = in_ || v == *k;
						}
					}
					return in_ != other;
				};
				char *to = skip ? NULL : va_arg(ap, char *);
				int many = 0, most = width > 0 ? width : c == 'c' ? 1 : 0x7fffffff;
				for (; many < most && *in != 0 && takes(*in); many++, in++) {
					if (to != NULL) to[many] = *in;
				}
				if (many == 0) return found;
				if (to != NULL) {
					if (c != 'c') to[many] = 0;
					found++;
				}
			} else {
				return found;
			}
		}
		return found;
	}
}

#endif
