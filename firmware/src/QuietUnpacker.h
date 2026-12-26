#ifndef _QUIET_UNPACKER_H
#define _QUIET_UNPACKER_H

#include <stddef.h>
#include <stdint.h>

/*
 * Unpacks a .tar.gz with little memory, so that it can be done while the clock goes on. It takes 32 KB that's read and written
 * 32 bits at a time only, which an ESP32 has no other use for, and 5 KB of ordinary memory.
 *
 * For a flat archive with ordinary files, as sets of images are. It says no to anything else, and to one that's damaged.
 */
class QuietUnpacker {
public:
	// Where the .tar.gz comes from and its files go. All but read() return false to stop.
	struct Files {
		virtual ~Files() {}
		virtual int read(uint8_t *to, size_t room) = 0;		// 0 at the end
		virtual bool create(const char *name, uint32_t size) = 0;
		virtual bool write(const uint8_t *from, size_t size) = 0;
		virtual bool close() = 0;
	};

	// True if all of it was unpacked and its checksum is right
	static bool unpack(Files &files);

	// Whether there's enough memory for that now
	static bool hasMemory();

private:
	static const size_t WINDOW = 32768, IN = 512, OUT = 1024;
	static const uint8_t BITS = 15;			// The longest code
	struct Codes {
		uint16_t many[BITS + 1];			// Codes of each length
		uint16_t symbols[288];
	};

	QuietUnpacker(Files &files) : files(files) {}
	~QuietUnpacker();

	Files &files;
	volatile uint32_t *window = nullptr;
	bool ok = true;				// Until something's wrong
	uint8_t in[IN];
	uint16_t inAt = 0, inHas = 0;
	uint32_t bits = 0;
	uint8_t bitsLeft = 0;
	uint8_t out[OUT];
	uint16_t outHas = 0;
	uint32_t made = 0, crc = 0xffffffff;
	Codes codes, distances;
	uint8_t lengths[320];

	uint8_t header[512];		// Of the file in the tar that's next
	uint16_t headerHas = 0;
	uint32_t fileLeft = 0, padding = 0;
	bool skip = false, ended = false;

	bool run();
	uint8_t byte();
	uint32_t take(uint8_t many);
	bool order(Codes &to, const uint8_t *lengths, uint16_t many);
	int symbol(const Codes &from);
	void put(uint8_t value);
	uint8_t back(uint32_t distance) const;
	bool block(bool fixed);
	bool stored();
	bool flush();
	bool untar(const uint8_t *from, size_t size);
	bool startFile();
};

#endif
