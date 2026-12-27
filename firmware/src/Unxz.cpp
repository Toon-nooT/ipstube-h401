// Speed matters more than size here: the build is for size
#pragma GCC optimize ("O2")

#include "Unxz.h"
#include <string.h>

#ifdef ESP_PLATFORM
extern "C" {
#include "esp_rom_crc.h"
}
uint32_t Unxz::crc32(uint32_t crc, const uint8_t *data, size_t size) {
	return esp_rom_crc32_le(crc, data, size);
}
#else
uint32_t Unxz::crc32(uint32_t crc, const uint8_t *data, size_t size) {
	crc = ~crc;
	while (size-- > 0) {
		crc ^= *data++;
		for (int i = 0; i < 8; i++) {
			crc = crc >> 1 ^ (crc & 1 ? 0xedb88320 : 0);
		}
	}
	return ~crc;
}
#endif

static uint32_t little(const uint8_t *from) {
	return from[0] | from[1] << 8 | from[2] << 16 | (uint32_t)from[3] << 24;
}

// The file ends with an index, that says how large its blocks are, and 12 bytes that say where that starts
size_t Unxz::unpackedSize(const uint8_t *end, size_t has) {
	const uint8_t *footer = end + has - 12;
	if (has < 24 || footer[10] != 'Y' || footer[11] != 'Z' || crc32(0, footer + 4, 6) != little(footer)) {
		return 0;
	}
	size_t index = ((size_t)little(footer + 4) + 1) * 4;
	if (index > has - 12) {		// Of more than a block
		return 0;
	}
	const uint8_t *at = footer - index, *stop = footer - 4;
	if (crc32(0, at, index - 4) != little(stop) || at[0] != 0 || at[1] != 1) {
		return 0;
	}
	at += 2;
	uint32_t numbers[2] = {};
	for (uint32_t &n : numbers) {
		for (uint8_t shift = 0; at < stop && shift < 32; shift += 7) {
			n |= (uint32_t)(*at & 127) << shift;
			if (!(*at++ & 128)) {
				break;
			}
		}
	}
	return numbers[1];
}

uint8_t Unxz::byte() {
	if (inAt == inHas) {
		inHas = ok ? read(context, in, IN) : 0;
		inAt = 0;
		if (inHas == 0) {
			ok = false;
			return 0;
		}
	}
	taken++;
	return in[inAt++];
}

uint32_t Unxz::number(uint8_t bytes) {		// High byte first
	uint32_t n = 0;
	while (bytes-- > 0) {
		n = n << 8 | byte();
	}
	return n;
}

inline __attribute__((always_inline)) void Unxz::normalize() {
	if (range < 1u << 24) {
		range <<= 8;
		code = code << 8 | byte();
	}
}

inline __attribute__((always_inline)) uint32_t Unxz::decide(uint16_t &chance) {
	normalize();
	uint32_t bound = (range >> 11) * chance;
	if (code < bound) {
		range = bound;
		chance += (2048 - chance) >> 5;
		return 0;
	}
	range -= bound;
	code -= bound;
	chance -= chance >> 5;
	return 1;
}

uint32_t Unxz::tree(uint16_t *chances, uint8_t bits) {
	uint32_t at = 1;
	for (uint8_t i = 0; i < bits; i++) {
		at = at << 1 | decide(chances[at]);
	}
	return at - (1u << bits);
}

uint32_t Unxz::treeBack(uint16_t *chances, uint8_t bits) {		// Low bit first
	uint32_t at = 1, value = 0;
	for (uint8_t i = 0; i < bits; i++) {
		uint32_t b = decide(chances[at]);
		at = at << 1 | b;
		value |= b << i;
	}
	return value;
}

uint32_t Unxz::direct(uint8_t bits) {
	uint32_t value = 0;
	while (bits-- > 0) {
		normalize();
		range >>= 1;
		uint32_t b = code >= range;
		code -= b ? range : 0;
		value = value << 1 | b;
	}
	return value;
}

uint32_t Unxz::length(Lengths &from, uint8_t place) {
	if (!decide(from.choice)) {
		return 2 + tree(from.low[place], 3);
	}
	if (!decide(from.choice2)) {
		return 10 + tree(from.mid[place], 3);
	}
	return 18 + tree(from.high, 8);
}

void Unxz::resetState() {
	uint16_t *all = (uint16_t *)&chances;
	for (size_t i = 0; i < sizeof(chances) / 2; i++) {
		all[i] = 1024;
	}
	state = 0;
	memset(reps, 0, sizeof(reps));
}

bool Unxz::properties(uint8_t value) {
	if (value >= 9 * 5 * 5) {
		return false;
	}
	lc = value % 9;
	lp = value / 9 % 5;
	pb = value / 45;
	return lc + lp <= 3;
}

// Unpacks up to outEnd
bool Unxz::lzma() {
	const uint32_t places = (1 << pb) - 1, lines = (1 << lp) - 1;
	Chances &c = chances;

	while (outAt < outEnd && ok) {
		uint8_t place = outAt & places;
		if (!decide(c.match[state][place])) {		// A byte
			uint32_t before = outAt > 0 ? out[outAt - 1] : 0;
			uint16_t *literal = c.literal + 0x300 * (((outAt & lines) << lc) + (before >> (8 - lc)));
			uint32_t at = 1;
			if (state >= 7) {		// After a match it's likely another one than what followed there
				if (reps[0] >= outAt) {
					return false;
				}
				uint32_t other = out[outAt - reps[0] - 1];
				do {
					uint32_t b = other >> 7 & 1;
					other <<= 1;
					uint32_t got = decide(literal[((1 + b) << 8) + at]);
					at = at << 1 | got;
					if (got != b) {
						break;
					}
				} while (at < 0x100);
			}
			while (at < 0x100) {
				at = at << 1 | decide(literal[at]);
			}
			out[outAt++] = at;
			state = state < 4 ? 0 : state < 10 ? state - 3 : state - 6;
			continue;
		}

		uint32_t much;
		if (!decide(c.rep[state])) {		// A piece from somewhere before
			reps[3] = reps[2];
			reps[2] = reps[1];
			reps[1] = reps[0];
			much = length(c.length, place);
			state = state < 7 ? 7 : 10;
			uint32_t slot = tree(c.slot[much < 6 ? much - 2 : 3], 6);
			if (slot < 4) {
				reps[0] = slot;
			} else {
				uint8_t bits = (slot >> 1) - 1;
				uint32_t base = (2 | (slot & 1)) << bits;
				reps[0] = slot < 14 ? base + treeBack(c.special + base - slot, bits) : base + (direct(bits - 4) << 4) + treeBack(c.align, 4);
			}
		} else {						// From where the last one was, or one of the three before that
			if (!decide(c.rep0[state])) {
				if (!decide(c.rep0Long[state][place])) {
					if (reps[0] >= outAt) {
						return false;
					}
					out[outAt] = out[outAt - reps[0] - 1];
					outAt++;
					state = state < 7 ? 9 : 11;
					continue;
				}
			} else {
				uint32_t from;
				if (!decide(c.rep1[state])) {
					from = reps[1];
				} else {
					if (!decide(c.rep2[state])) {
						from = reps[2];
					} else {
						from = reps[3];
						reps[3] = reps[2];
					}
					reps[2] = reps[1];
				}
				reps[1] = reps[0];
				reps[0] = from;
			}
			much = length(c.repLength, place);
			state = state < 7 ? 8 : 11;
		}
		if (reps[0] >= outAt || much > outEnd - outAt) {
			return false;
		}
		uint8_t *to = out + outAt;
		const uint8_t *from = to - reps[0] - 1;
		outAt += much;
		while (much-- > 0) {
			*to++ = *from++;
		}
	}
	normalize();
	return ok && code == 0;
}

bool Unxz::unpack(Read read, void *context, uint8_t *to, size_t size) {
	this->read = read;
	this->context = context;
	this->size = size;
	out = to;
	inAt = inHas = outAt = outEnd = 0;
	taken = 0;
	ok = true;

	// The file's header, and the block's
	static const uint8_t magic[] = { 0xfd, '7', 'z', 'X', 'Z', 0, 0 };
	for (uint8_t m : magic) {
		if (byte() != m) {
			return false;
		}
	}
	if (byte() != 1) {		// Which checksum: this is CRC32
		return false;
	}
	number(4);
	uint8_t header[64], many = byte();
	size_t length = (many + 1) * 4;
	if (many == 0 || length > sizeof(header)) {
		return false;
	}
	header[0] = many;
	for (size_t i = 1; i < length; i++) {
		header[i] = byte();
	}
	if (!ok || crc32(0, header, length - 4) != little(header + length - 4) || (header[1] & 0x3f) != 0) {
		return false;
	}
	size_t at = 2;
	for (uint8_t sizes = (header[1] >> 6 & 1) + (header[1] >> 7); sizes > 0; sizes--) {
		while (at < length - 4 && header[at++] & 128) {
		}
	}
	if (at + 3 > length - 4 || header[at] != 0x21 || header[at + 1] != 1) {		// LZMA2, and the size of its dictionary
		return false;
	}

	// Pieces, each with what's new for it
	uint32_t before = taken;
	bool set = false;
	while (uint8_t control = byte()) {
		if (control >= 0x80) {
			size_t more = ((size_t)(control & 0x1f) << 16) + number(2) + 1, packed = number(2) + 1;
			uint8_t anew = control >> 5 & 3;
			if (more > size - outAt || (!set && anew < 2)) {
				return false;
			}
			if (anew >= 2) {
				if (!properties(byte())) {
					return false;
				}
				set = true;
			}
			if (anew >= 1) {
				resetState();
			}
			uint32_t start = taken;
			byte();
			code = number(4);
			range = 0xffffffff;
			outEnd = outAt + more;
			if (!lzma() || taken - start != packed) {
				return false;
			}
		} else if (control <= 2) {		// As it is
			size_t more = number(2) + 1;
			if (more > size - outAt) {
				return false;
			}
			while (more-- > 0) {
				out[outAt++] = byte();
			}
		} else {
			return false;
		}
		if (!ok) {
			return false;
		}
	}
	while ((taken - before) & 3) {
		byte();
	}
	uint32_t check = byte();
	check |= byte() << 8;
	check |= (uint32_t)byte() << 16;
	check |= (uint32_t)byte() << 24;
	return ok && outAt == size && crc32(0, out, size) == check;
}
