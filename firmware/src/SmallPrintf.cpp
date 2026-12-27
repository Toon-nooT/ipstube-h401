/*
 * printf() and its relatives for all of the firmware, libraries included, in place of those of the C library. The linker takes
 * these as they come first. The library's take 50 KB: one for strings and one for files, each with and without floating point, and
 * the conversion of a double to the last digit. The chip's ROM has small ones too, but those can't print 64 bits, need help for a
 * double, and crash on chips before revision 3 that use PSRAM. sscanf() is another 8 KB. The clock's time zone is read with it.
 */
#include "SmallPrintf.h"

#include <stdio.h>
#include <stdlib.h>
#include <reent.h>

using namespace SmallPrintf;

namespace {
	// Text for a file, in pieces as large as this
	struct Stream : Sink {
		FILE *file;
		char some[64];
		size_t has = 0;
		Stream(FILE *file) : file(file) {}
		void flush() {
			if (has > 0) fwrite(some, 1, has, file);
			has = 0;
		}
		void put(const char *text, size_t length) override {
			while (length > 0) {
				size_t now = sizeof(some) - has;
				now = length < now ? length : now;
				memcpy(some + has, text, now);
				has += now;
				text += now;
				length -= now;
				if (has == sizeof(some)) flush();
			}
		}
	};
}

extern "C" {
	int vsnprintf(char *to, size_t room, const char *f, va_list ap) {
		Text text(to, room);
		int n = format(text, f, ap);
		text.end();
		return n;
	}

	int vsprintf(char *to, const char *f, va_list ap) {
		return vsnprintf(to, 0x7fffffff, f, ap);
	}

	int vfprintf(FILE *file, const char *f, va_list ap) {
		Stream stream(file);
		int n = format(stream, f, ap);
		stream.flush();
		return n;
	}

	int vprintf(const char *f, va_list ap) {
		return vfprintf(stdout, f, ap);
	}

	int vasprintf(char **to, const char *f, va_list ap) {
		va_list again;
		va_copy(again, ap);
		int n = vsnprintf(NULL, 0, f, again);
		va_end(again);
		*to = (char *)malloc(n + 1);
		return *to == NULL ? -1 : vsnprintf(*to, n + 1, f, ap);
	}

	int vsscanf(const char *in, const char *f, va_list ap) {
		return scan(in, f, ap);
	}

#define PRINTS(head, call) \
	int head { \
		va_list ap; \
		va_start(ap, f); \
		int n = call; \
		va_end(ap); \
		return n; \
	}
	PRINTS(snprintf(char *to, size_t room, const char *f, ...), vsnprintf(to, room, f, ap))
	PRINTS(sprintf(char *to, const char *f, ...), vsprintf(to, f, ap))
	PRINTS(fprintf(FILE *file, const char *f, ...), vfprintf(file, f, ap))
	PRINTS(printf(const char *f, ...), vfprintf(stdout, f, ap))
	PRINTS(asprintf(char **to, const char *f, ...), vasprintf(to, f, ap))
	PRINTS(sscanf(const char *in, const char *f, ...), scan(in, f, ap))
	// The C library's names for those without floating point, which it uses itself
	PRINTS(sniprintf(char *to, size_t room, const char *f, ...), vsnprintf(to, room, f, ap))
	PRINTS(siprintf(char *to, const char *f, ...), vsprintf(to, f, ap))
	PRINTS(fiprintf(FILE *file, const char *f, ...), vfprintf(file, f, ap))
	PRINTS(iprintf(const char *f, ...), vfprintf(stdout, f, ap))
	PRINTS(siscanf(const char *in, const char *f, ...), scan(in, f, ap))
	PRINTS(_snprintf_r(struct _reent *, char *to, size_t room, const char *f, ...), vsnprintf(to, room, f, ap))
	PRINTS(_fprintf_r(struct _reent *, FILE *file, const char *f, ...), vfprintf(file, f, ap))
	PRINTS(_printf_r(struct _reent *, const char *f, ...), vfprintf(stdout, f, ap))
}
