#ifndef _ARCHIVES_H
#define _ARCHIVES_H

#include <Arduino.h>
#include <LittleFS.h>
#include "ImageStore.h"

/*
 * The files that sets of images come in: <name>.tar.gz, and with PSRAM <name>.tar.xz as well, which is smaller. The rest of the
 * firmware only knows names. There's one of a name: a new one takes the place of either.
 */
namespace Archives {
	static const char *const GZ = ".tar.gz", *const XZ = ".tar.xz";
	static const size_t ENDING = 7;		// Both are as long

	// The name of the set in a file, with or without a directory before it. Empty if it isn't one.
	inline String nameOf(const String &file) {
		if (!file.endsWith(GZ) && !file.endsWith(XZ)) {
			return String();
		}
		return file.substring(file.lastIndexOf('/') + 1, file.length() - ENDING);
	}

	// Where the set is, in a directory that's given with a / at its end. Where it would be if there's none.
	inline String find(const String &dir, const String &name) {
		String xz = dir + name + XZ;
		return ImageStore::available() && LittleFS.exists(xz) ? xz : dir + name + GZ;
	}

	inline bool exists(const String &dir, const String &name) {
		return LittleFS.exists(find(dir, name));
	}

	// How a file has to end, going by its first bytes. NULL if this clock can't read it.
	inline const char *endingFor(const uint8_t *data, size_t length) {
		if (length >= 2 && data[0] == 0x1f && data[1] == 0x8b) {
			return GZ;
		}
		return length >= 6 && memcmp(data, "\xfd" "7zXZ", 6) == 0 && ImageStore::available() ? XZ : NULL;
	}

	// Removes a set, whichever it is
	inline bool remove(const String &dir, const String &name) {
		bool gz = LittleFS.remove(dir + name + GZ), xz = LittleFS.exists(dir + name + XZ) && LittleFS.remove(dir + name + XZ);
		return gz || xz;
	}
}

#endif
