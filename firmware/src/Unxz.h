#ifndef _UNXZ_H
#define _UNXZ_H

#include <stddef.h>
#include <stdint.h>

/*
 * Unpacks an .xz into one block of memory: made for tar files of clock faces that are kept in PSRAM. What came out before
 * is the dictionary, so it takes no memory but its own 21 KB. No Arduino in here, so it can be tested on a computer.
 *
 * For what `xz --check=crc32` makes with one block and only the LZMA2 filter, and lc + lp at most 3, as is usual. It says no to
 * anything else, and to a file that's damaged.
 */
class Unxz {
public:
	// Gives the next bytes of the file, at most room of them. 0 at the end, or to stop.
	typedef size_t (*Read)(void *context, uint8_t *to, size_t room);

	// How large it is unpacked, from the end of the file: its last bytes, at most 64. 0 if that isn't the end of an .xz.
	static const size_t END = 64;
	static size_t unpackedSize(const uint8_t *end, size_t has);

	// size has to be what unpackedSize() said. True if all of it was unpacked and its checksum is right.
	bool unpack(Read read, void *context, uint8_t *to, size_t size);

	static uint32_t crc32(uint32_t crc, const uint8_t *data, size_t size);

private:
	static const size_t IN = 4096;
	static const uint16_t LITERALS = 0x300 << 3;

	struct Lengths {
		uint16_t choice, choice2, low[16][8], mid[16][8], high[256];
	};

	Read read;
	void *context;
	uint8_t in[IN];
	size_t inAt, inHas;
	bool ok;
	uint32_t taken;			// Bytes of the file

	uint8_t *out;
	size_t outAt, outEnd, size;

	uint32_t range, code;
	uint8_t lc, lp, pb, state;
	uint32_t reps[4];

	// How likely each choice is, all in 1/2048
	struct Chances {
		uint16_t match[12][16], rep[12], rep0[12], rep1[12], rep2[12], rep0Long[12][16];
		uint16_t slot[4][64], special[115], align[16];
		Lengths length, repLength;
		uint16_t literal[LITERALS];
	} chances;

	uint8_t byte();
	uint32_t number(uint8_t bytes);
	void normalize();
	uint32_t decide(uint16_t &chance);
	uint32_t tree(uint16_t *chances, uint8_t bits);
	uint32_t treeBack(uint16_t *chances, uint8_t bits);
	uint32_t direct(uint8_t bits);
	uint32_t length(Lengths &from, uint8_t place);
	void resetState();
	bool properties(uint8_t value);
	bool lzma();
};

#endif
