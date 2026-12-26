#ifndef _IMAGE_STORE_H
#define _IMAGE_STORE_H

#include <Arduino.h>
#include <FS.h>
#include <functional>

/*
 * Sets of images, unpacked in PSRAM. The flash then only holds the archives: unpacked, a set takes 250 to 500 KB there, and
 * writing that takes seconds. In memory it takes a fraction of one.
 *
 * As many sets as there's room for stay, so going back to one takes no time. For a new one the set that was used longest ago
 * goes, but never one that's in use. After a restart all of it is gone, and unpacked again when it's needed.
 *
 * A set is found by the directory it would have had, such as /ips/cache, and its name. Its images are read as files, from
 * dirOf(). All of this can be called from any task.
 */
namespace ImageStore {
	enum Result { LOADED, NO_ROOM, MISSING, DAMAGED };

	// Whether there's PSRAM. Without it the rest does nothing.
	bool available();

	// Unpacks archive, a flat .tar.gz or .tar.xz, unless it's there already
	Result load(const String &archive, const String &dir, const String &name);
	bool has(const String &dir, const String &name);

	// This is the set of dir that's in use from now on, so it stays
	void use(const String &dir, const String &name);

	// As its archive was replaced or deleted. What's being read from it stays until that's done.
	void forget(const String &dir, const String &name);

	// Where the files of a set are, for open(). What isn't in here gives an empty File.
	String dirOf(const String &dir, const String &name);
	bool isIn(const char *path);
	fs::File open(const char *path);

	// Something else that's packed with gzip, if it's size bytes unpacked. Sets go for it, if they have to. NULL if it can't be done;
	// otherwise it's to be given back with free().
	uint8_t *unpacked(const char *path, size_t size);

	// Another number when a set came or went
	uint32_t changes();

	// The sets of dir, and how much room each takes
	void forEach(const String &dir, std::function<void(const String &name, size_t size)> tell);
}

#endif
