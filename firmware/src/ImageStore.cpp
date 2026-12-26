#include "ImageStore.h"

#include <FSImpl.h>
#include <LittleFS.h>
#include <memory>
#include <vector>
#include "rom/miniz.h"
#include "Diagnostics.h"
#include "Unxz.h"
extern "C" {
#include "esp_heap_caps.h"
#include "esp_rom_crc.h"
}

static const char *const ROOT = "/ram";
static const size_t RESERVE = 256 * 1024;		// Of the PSRAM, for everything else: the web server, a secure connection
static const size_t LARGEST = 1536 * 1024;

struct ImageSet {
	struct Image {
		String name;
		uint32_t at, size;
	};
	String dir, name;
	uint8_t *data = NULL;		// The whole tar, as it is
	size_t size = 0;
	std::vector<Image> images;
	uint32_t lastUsed = 0;
	bool inUse = false;

	~ImageSet() { heap_caps_free(data); }
};
typedef std::shared_ptr<ImageSet> ImageSetPtr;

static std::vector<ImageSetPtr> sets;
static SemaphoreHandle_t setsMutex = xSemaphoreCreateMutex(), loadMutex = xSemaphoreCreateMutex();
static uint32_t uses = 0;
static volatile uint32_t comeAndGone = 0;

namespace {
	struct Lock {
		SemaphoreHandle_t mutex;
		Lock(SemaphoreHandle_t mutex) : mutex(mutex) { xSemaphoreTake(mutex, portMAX_DELAY); }
		~Lock() { xSemaphoreGive(mutex); }
	};

	// An image as a file that's only read
	class MemoryFile : public fs::FileImpl {
	public:
		MemoryFile(const ImageSetPtr &set, const ImageSet::Image &image, const char *path) : set(set), start(set->data + image.at), length(image.size), where(path) {}

		size_t read(uint8_t *to, size_t many) override {
			many = many < length - at ? many : length - at;
			memcpy(to, start + at, many);
			at += many;
			return many;
		}
		bool seek(uint32_t pos, fs::SeekMode mode) override {
			size_t to = mode == fs::SeekSet ? pos : mode == fs::SeekCur ? at + pos : length + pos;
			if (to > length) {
				return false;
			}
			at = to;
			return true;
		}
		size_t position() const override { return at; }
		size_t size() const override { return length; }
		const char* path() const override { return where.c_str(); }
		const char* name() const override { return where.c_str() + where.lastIndexOf('/') + 1; }
		void close() override { open = false; }
		operator bool() override { return open; }

		size_t write(const uint8_t *, size_t) override { return 0; }
		void flush() override {}
		bool setBufferSize(size_t) override { return true; }
		time_t getLastWrite() override { return 0; }
		boolean isDirectory(void) override { return false; }
		fs::FileImplPtr openNextFile(const char *) override { return fs::FileImplPtr(); }
		boolean seekDir(long) override { return false; }
		String getNextFileName(void) override { return String(); }
		String getNextFileName(bool *) override { return String(); }
		void rewindDirectory(void) override {}

	private:
		ImageSetPtr set;		// So its memory stays while this is there
		const uint8_t *start;
		size_t length, at = 0;
		String where;
		bool open = true;
	};
}

uint32_t ImageStore::changes() {
	return comeAndGone;
}

bool ImageStore::available() {
	return psramFound();
}

// Not locked: for those that hold setsMutex
static ImageSetPtr find(const String &dir, const String &name) {
	for (ImageSetPtr &set : sets) {
		if (set->name == name && set->dir == dir) {
			return set;
		}
	}
	return ImageSetPtr();
}

bool ImageStore::has(const String &dir, const String &name) {
	Lock lock(setsMutex);
	return find(dir, name) != NULL;
}

void ImageStore::use(const String &dir, const String &name) {
	Lock lock(setsMutex);
	for (ImageSetPtr &set : sets) {
		if (set->dir == dir) {
			set->inUse = set->name == name;
			set->lastUsed = set->inUse ? ++uses : set->lastUsed;
		}
	}
}

void ImageStore::forget(const String &dir, const String &name) {
	Lock lock(setsMutex);
	for (size_t i = 0; i < sets.size(); i++) {
		if (sets[i]->name == name && sets[i]->dir == dir) {
			sets.erase(sets.begin() + i);
			comeAndGone++;
			return;
		}
	}
}

String ImageStore::dirOf(const String &dir, const String &name) {
	return ROOT + dir + "/" + name;
}

bool ImageStore::isIn(const char *path) {
	return strncmp(path, ROOT, strlen(ROOT)) == 0;
}

fs::File ImageStore::open(const char *path) {
	const char *file = strrchr(path, '/');
	if (file == NULL || !isIn(path)) {
		return fs::File();
	}
	Lock lock(setsMutex);
	for (const ImageSetPtr &set : sets) {
		if (dirOf(set->dir, set->name).length() == (size_t)(file - path) && strncmp(path, dirOf(set->dir, set->name).c_str(), file - path) == 0) {
			for (const ImageSet::Image &image : set->images) {
				if (image.name == file + 1) {
					return fs::File(std::make_shared<MemoryFile>(set, image, path));
				}
			}
			break;
		}
	}
	return fs::File();
}

void ImageStore::forEach(const String &dir, std::function<void(const String &, size_t)> tell) {
	Lock lock(setsMutex);
	for (const ImageSetPtr &set : sets) {
		if (set->dir == dir) {
			tell(set->name, set->size);
		}
	}
}

// Memory for a set, for which others may have to go
static uint8_t *makeRoom(size_t size) {
	while (true) {
		if (heap_caps_get_free_size(MALLOC_CAP_SPIRAM) >= size + RESERVE) {
			uint8_t *data = (uint8_t *)heap_caps_malloc(size, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
			if (data != NULL) {
				return data;
			}
		}
		Lock lock(setsMutex);
		int oldest = -1;
		for (size_t i = 0; i < sets.size(); i++) {
			if (!sets[i]->inUse && (oldest < 0 || sets[i]->lastUsed < sets[oldest]->lastUsed)) {
				oldest = i;
			}
		}
		if (oldest < 0) {
			return NULL;
		}
		sets.erase(sets.begin() + oldest);
		comeAndGone++;
	}
}

static uint32_t number(const uint8_t *from) {
	return from[0] | from[1] << 8 | from[2] << 16 | (uint32_t)from[3] << 24;
}

static ImageStore::Result unxz(fs::File &file, uint8_t *data, size_t size) {
	// 21 KB, and used for every bit
	void *room = heap_caps_malloc_prefer(sizeof(Unxz), 2, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT);
	if (room == NULL) {
		return ImageStore::NO_ROOM;
	}
	bool good = (new (room) Unxz())->unpack([](void *context, uint8_t *to, size_t many) -> size_t {
		return ((fs::File *)context)->read(to, many);
	}, &file, data, size);
	heap_caps_free(room);
	return good ? ImageStore::LOADED : ImageStore::DAMAGED;
}

// Unzips all of file to data. size is what the end of the file said, and so is crc.
static ImageStore::Result unzip(fs::File &file, uint8_t *data, size_t size, uint32_t crc) {
	const size_t CHUNK = 4096;
	struct Work {
		tinfl_decompressor state;
		uint8_t in[CHUNK];
	};
	// It's used for every byte, so in the fast memory if that has 15 KB
	std::unique_ptr<Work, void (*)(void *)> work((Work *)heap_caps_malloc_prefer(sizeof(Work), 2, MALLOC_CAP_INTERNAL | MALLOC_CAP_8BIT, MALLOC_CAP_SPIRAM | MALLOC_CAP_8BIT), heap_caps_free);
	if (!work) {
		return ImageStore::NO_ROOM;
	}

	// The header: 10 bytes, and maybe more
	size_t has = file.read(work->in, CHUNK), at = 10;
	if (has < 18 || work->in[0] != 0x1f || work->in[1] != 0x8b || work->in[2] != 8) {
		return ImageStore::DAMAGED;
	}
	uint8_t flags = work->in[3];
	if (flags & 4) {
		at += 2 + (work->in[10] | work->in[11] << 8);
	}
	for (uint8_t text = flags >> 3 & 3; text > 0; text >>= 1) {		// The file's name, and a remark
		if (text & 1) {
			while (at < has && work->in[at] != 0) {
				at++;
			}
			at++;
		}
	}
	at += flags & 2;
	if (at >= has) {
		return ImageStore::DAMAGED;
	}

	tinfl_init(&work->state);
	size_t done = 0;
	while (true) {
		size_t in = has - at, out = size - done;
		tinfl_status status = tinfl_decompress(&work->state, work->in + at, &in, data, data + done, &out,
			TINFL_FLAG_USING_NON_WRAPPING_OUTPUT_BUF | (file.available() ? TINFL_FLAG_HAS_MORE_INPUT : 0));
		at += in;
		done += out;
		if (status == TINFL_STATUS_DONE) {
			break;
		}
		if (status != TINFL_STATUS_NEEDS_MORE_INPUT) {
			return ImageStore::DAMAGED;		// Or there's more than the file said
		}
		has = file.read(work->in, CHUNK);
		at = 0;
		if (has == 0) {
			return ImageStore::DAMAGED;
		}
	}
	return done == size && esp_rom_crc32_le(0, data, size) == crc ? ImageStore::LOADED : ImageStore::DAMAGED;
}

// Finds the files in the tar. False if it isn't a flat one with ordinary files.
static bool findImages(ImageSet &set) {
	for (size_t at = 0; at + 512 <= set.size;) {
		const uint8_t *header = set.data + at;
		uint32_t sum = 0, check = 0, size = 0;
		for (int i = 0; i < 512; i++) {
			sum += i >= 148 && i < 156 ? ' ' : header[i];
		}
		if (sum == 8 * ' ') {		// Nothing but zeros: the end
			return set.images.size() > 0;
		}
		auto octal = [header](int at, int room, uint32_t &to) {
			for (const uint8_t *c = header + at; room > 0 && *c != 0; c++, room--) {
				if (*c >= '0' && *c <= '7') {
					to = to << 3 | (*c - '0');
				} else if (*c != ' ') {
					return false;
				}
			}
			return true;
		};
		if (!octal(148, 8, check) || check != sum || !octal(124, 12, size) || size > set.size - at - 512) {
			return false;
		}
		char type = header[156];
		if (type == 'L' || type == 'K') {		// A long name
			return false;
		}
		if (type == '0' || type == 0) {
			char name[101];
			memcpy(name, header, 100);
			name[100] = 0;
			const char *plain = name[0] == '.' && name[1] == '/' ? name + 2 : name;
			if (*plain == 0 || strchr(plain, '/') != NULL) {
				return false;
			}
			set.images.push_back({ String(plain), (uint32_t)at + 512, size });
		}
		at += 512 + ((size + 511) & ~511u);
	}
	return set.images.size() > 0;
}

ImageStore::Result ImageStore::load(const String &archive, const String &dir, const String &name) {
	if (!available()) {
		return NO_ROOM;
	}
	Lock one(loadMutex);		// One at a time: the other may be loading this very set
	if (has(dir, name)) {
		return LOADED;
	}
	uint32_t started = millis();
	fs::File file = LittleFS.open(archive);
	if (!file || file.isDirectory()) {
		return MISSING;
	}
	// How large it is unpacked is at the end of the file
	bool xz = archive.endsWith(".xz");
	uint8_t end[Unxz::END];
	size_t has = xz ? min(file.size(), sizeof(end)) : 8;
	if (file.size() < 18 || !file.seek(file.size() - has) || file.read(end, has) != has || !file.seek(0)) {
		return DAMAGED;
	}

	ImageSetPtr set = std::make_shared<ImageSet>();
	set->dir = dir;
	set->name = name;
	set->size = xz ? Unxz::unpackedSize(end, has) : number(end + 4);
	if (set->size == 0 || set->size > LARGEST) {
		return set->size == 0 ? DAMAGED : NO_ROOM;
	}
	set->data = makeRoom(set->size);
	if (set->data == NULL) {
		return NO_ROOM;
	}
	Result result = xz ? unxz(file, set->data, set->size) : unzip(file, set->data, set->size, number(end));
	file.close();
	if (result == LOADED && !findImages(*set)) {
		result = DAMAGED;
	}
	if (result != LOADED) {
		return result;
	}

	size_t many = 0;
	{
		Lock lock(setsMutex);
		set->lastUsed = ++uses;
		sets.push_back(set);
		comeAndGone++;
		many = sets.size();
	}
	DIAG_EVENT("%s unpacked in memory, %u KB in %u ms, %u sets there", name.c_str(), set->size / 1024, millis() - started, many);
	return LOADED;
}

uint8_t *ImageStore::unpacked(const char *path, size_t size) {
	Lock one(loadMutex);
	fs::File file = available() && LittleFS.exists(path) ? LittleFS.open(path) : fs::File();
	uint8_t end[8];
	if (!file || file.size() < 18 || !file.seek(file.size() - 8) || file.read(end, 8) != 8 || !file.seek(0) || number(end + 4) != size) {
		return NULL;
	}
	uint8_t *data = makeRoom(size);
	if (data != NULL && unzip(file, data, size, number(end)) != LOADED) {
		free(data);
		data = NULL;
	}
	return data;
}
