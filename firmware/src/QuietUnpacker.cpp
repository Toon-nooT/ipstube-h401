#include "QuietUnpacker.h"

#include <new>
#include <stdlib.h>
#include <string.h>
#ifdef ESP_PLATFORM
#include <esp_heap_caps.h>
#endif

bool QuietUnpacker::unpack(Files &files) {
	QuietUnpacker *unpacker = new (std::nothrow) QuietUnpacker(files);
	bool done = unpacker != NULL && unpacker->run();
	delete unpacker;
	return done;
}

bool QuietUnpacker::hasMemory() {
#ifdef ESP_PLATFORM
	return heap_caps_get_largest_free_block(MALLOC_CAP_EXEC | MALLOC_CAP_32BIT) >= WINDOW && heap_caps_get_largest_free_block(MALLOC_CAP_8BIT) >= sizeof(QuietUnpacker) + 1024;
#else
	return true;
#endif
}

QuietUnpacker::~QuietUnpacker() {
	free((void *)window);
}

// The .gz around it: RFC 1952
bool QuietUnpacker::run() {
#ifdef ESP_PLATFORM
	window = (volatile uint32_t *)heap_caps_malloc(WINDOW, MALLOC_CAP_EXEC | MALLOC_CAP_32BIT);
#else
	window = (volatile uint32_t *)malloc(WINDOW);
#endif
	if (window == NULL) {
		return false;
	}

	uint8_t head[10];
	for (uint8_t &b : head) {
		b = byte();
	}
	if (head[0] != 0x1f || head[1] != 0x8b || head[2] != 8 || head[3] & 0xe0) {
		return false;
	}
	if (head[3] & 4) {		// Extra
		uint16_t size = byte();
		size |= byte() << 8;
		while (size-- > 0 && ok) byte();
	}
	for (uint8_t flag = 8; flag <= 16; flag <<= 1) {	// A name, a comment
		while (head[3] & flag && ok && byte() != 0) {}
	}
	if (head[3] & 2) {		// A checksum of this
		byte();
		byte();
	}

	bool last = false;
	while (!last && ok) {
		last = take(1);
		uint8_t type = take(2);
		ok = ok && (type == 0 ? stored() : type == 3 ? false : block(type == 1));
	}
	if (!ok || !flush()) {
		return false;
	}

	bitsLeft = 0;			// The rest of the byte isn't used
	uint32_t check = 0, size = 0;
	for (uint8_t i = 0; i < 4; i++) check |= (uint32_t)byte() << i * 8;
	for (uint8_t i = 0; i < 4; i++) size |= (uint32_t)byte() << i * 8;
	return ok && check == ~crc && size == made && fileLeft == 0;
}

uint8_t QuietUnpacker::byte() {
	if (inAt == inHas) {
		int got = ok ? files.read(in, IN) : 0;
		if (got <= 0) {
			ok = false;		// It shouldn't end here
			return 0;
		}
		inHas = got;
		inAt = 0;
	}
	return in[inAt++];
}

uint32_t QuietUnpacker::take(uint8_t many) {
	while (bitsLeft < many) {
		bits |= (uint32_t)byte() << bitsLeft;
		bitsLeft += 8;
	}
	uint32_t value = bits & ((1UL << many) - 1);
	bits >>= many;
	bitsLeft -= many;
	return value;
}

// What's in it, inflated: RFC 1951. Codes are put in order of length, then of symbol, so that one can be found by counting.
bool QuietUnpacker::order(Codes &to, const uint8_t *lengths, uint16_t many) {
	uint16_t from[BITS + 1];
	memset(to.many, 0, sizeof(to.many));
	for (uint16_t i = 0; i < many; i++) {
		to.many[lengths[i]]++;
	}
	int32_t left = 1;
	for (uint8_t i = 1; i <= BITS; i++) {
		left = left * 2 - to.many[i];
		if (left < 0) {
			return false;	// More codes than there can be
		}
	}
	from[1] = 0;
	for (uint8_t i = 1; i < BITS; i++) {
		from[i + 1] = from[i] + to.many[i];
	}
	for (uint16_t i = 0; i < many; i++) {
		if (lengths[i] != 0) {
			to.symbols[from[lengths[i]]++] = i;
		}
	}
	return left == 0 || many - to.many[0] <= 1;		// Only a code with one symbol may be incomplete
}

int QuietUnpacker::symbol(const Codes &from) {
	int32_t code = 0, first = 0, index = 0;
	for (uint8_t i = 1; i <= BITS; i++) {
		code |= take(1);
		int32_t many = from.many[i];
		if (code - many < first) {
			return from.symbols[index + code - first];
		}
		index += many;
		first = (first + many) << 1;
		code <<= 1;
	}
	ok = false;
	return -1;
}

void QuietUnpacker::put(uint8_t value) {
	uint32_t at = made++ % WINDOW, shift = (at & 3) * 8;
	window[at >> 2] = (window[at >> 2] & ~(0xffUL << shift)) | (uint32_t)value << shift;
	out[outHas++] = value;
	if (outHas == OUT) {
		ok = flush() && ok;
	}
}

uint8_t QuietUnpacker::back(uint32_t distance) const {
	uint32_t at = (made - distance) % WINDOW;
	return window[at >> 2] >> (at & 3) * 8;
}

bool QuietUnpacker::stored() {
	bitsLeft = 0;
	bits = 0;
	uint16_t size = byte();
	size |= byte() << 8;
	uint16_t check = byte();
	check |= byte() << 8;
	if (size != (uint16_t)~check) {
		return false;
	}
	while (size-- > 0 && ok) {
		put(byte());
	}
	return ok;
}

bool QuietUnpacker::block(bool fixed) {
	static const uint16_t LENGTH[29] = { 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258 };
	static const uint8_t LENGTH_BITS[29] = { 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0 };
	static const uint16_t DISTANCE[30] = { 1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577 };

	if (fixed) {
		memset(lengths, 8, 144);
		memset(lengths + 144, 9, 112);
		memset(lengths + 256, 7, 24);
		memset(lengths + 280, 8, 8);
		order(codes, lengths, 288);
		memset(lengths, 5, 30);
		order(distances, lengths, 30);		// Incomplete, as it should be
	} else {
		static const uint8_t PLACE[19] = { 16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15 };
		uint16_t literals = take(5) + 257, far = take(5) + 1, many = take(4) + 4, i = 0;
		if (literals > 286 || far > 30) {
			return false;
		}
		memset(lengths, 0, 19);
		for (; i < many; i++) {
			lengths[PLACE[i]] = take(3);
		}
		if (!order(codes, lengths, 19)) {
			return false;
		}
		for (i = 0; i < literals + far && ok; ) {
			int s = symbol(codes);
			if (s < 0) {
				return false;
			} else if (s < 16) {
				lengths[i++] = s;
			} else {
				if (s == 16 && i == 0) {
					return false;
				}
				uint8_t again = s == 16 ? lengths[i - 1] : 0;
				uint16_t times = s == 16 ? 3 + take(2) : s == 17 ? 3 + take(3) : 11 + take(7);
				if (i + times > literals + far) {
					return false;
				}
				while (times-- > 0) {
					lengths[i++] = again;
				}
			}
		}
		if (!ok || lengths[256] == 0 || !order(codes, lengths, literals) || !order(distances, lengths + literals, far)) {
			return false;
		}
	}

	while (ok) {
		int s = symbol(codes);
		if (s < 0 || s > 285) {
			return false;
		} else if (s < 256) {
			put(s);
		} else if (s == 256) {
			return true;
		} else {
			uint16_t length = LENGTH[s - 257] + take(LENGTH_BITS[s - 257]);
			int d = symbol(distances);
			if (d < 0 || d > 29) {
				return false;
			}
			uint32_t distance = DISTANCE[d] + take(d < 4 ? 0 : d / 2 - 1);
			if (distance > made || distance > WINDOW) {
				return false;
			}
			while (length-- > 0) {
				put(back(distance));
			}
		}
	}
	return false;
}

bool QuietUnpacker::flush() {
	static const uint32_t CRC[16] = { 0x00000000, 0x1db71064, 0x3b6e20c8, 0x26d930ac, 0x76dc4190, 0x6b6b51f4, 0x4db26158, 0x5005713c,
		0xedb88320, 0xf00f9344, 0xd6d6a3e8, 0xcb61b38c, 0x9b64c2b0, 0x86d3d2d4, 0xa00ae278, 0xbdbdf21c };
	for (uint16_t i = 0; i < outHas; i++) {
		crc ^= out[i];
		crc = crc >> 4 ^ CRC[crc & 15];
		crc = crc >> 4 ^ CRC[crc & 15];
	}
	uint16_t size = outHas;
	outHas = 0;
	return untar(out, size);
}

// The .tar in that: for each file a header of 512 bytes, then the file, filled up to 512
bool QuietUnpacker::untar(const uint8_t *from, size_t size) {
	while (size > 0) {
		if (fileLeft > 0) {
			size_t now = size < fileLeft ? size : fileLeft;
			if (!skip && !files.write(from, now)) {
				return false;
			}
			fileLeft -= now;
			from += now;
			size -= now;
			if (fileLeft == 0 && !skip && !files.close()) {
				return false;
			}
		} else if (padding > 0) {
			size_t now = size < padding ? size : padding;
			padding -= now;
			from += now;
			size -= now;
		} else {
			header[headerHas++] = *from++;
			size--;
			if (headerHas == sizeof(header)) {
				headerHas = 0;
				if (!startFile()) {
					return false;
				}
			}
		}
	}
	return true;
}

bool QuietUnpacker::startFile() {
	uint32_t sum = 0, check = 0, size = 0;
	for (uint16_t i = 0; i < sizeof(header); i++) {
		sum += i >= 148 && i < 156 ? ' ' : header[i];
	}
	if (sum == 8 * ' ') {		// Nothing but zeros: the end
		ended = true;
	}
	if (ended) {
		return true;
	}
	auto octal = [this](uint8_t at, uint8_t room, uint32_t &to) {
		for (const uint8_t *c = header + at; room > 0 && *c != 0; c++, room--) {
			if (*c >= '0' && *c <= '7') {
				to = to << 3 | (*c - '0');
			} else if (*c != ' ') {
				return false;
			}
		}
		return true;
	};
	if (!octal(148, 8, check) || check != sum || !octal(124, 12, size) || size > 0x200000) {
		return false;
	}
	fileLeft = size;
	padding = -size & 511;

	char type = header[156];
	if (type == 'L' || type == 'K' || type == '1' || type == '2') {		// A long name or a link
		return false;
	}
	skip = type != '0' && type != 0;		// A directory, or something about the next file
	if (skip) {
		return true;
	}
	header[100] = 0;
	const char *name = (const char *)header;
	if (name[0] == '.' && name[1] == '/') {
		name += 2;
	}
	if (header[345] != 0 || *name == 0 || strchr(name, '/') != NULL || strchr(name, '\\') != NULL || strcmp(name, "..") == 0) {
		return false;
	}
	return files.create(name, size) && (size > 0 || files.close());
}
