#include <LittleFS.h>
#include <dirent.h>
#include <sys/stat.h>

#include "TFTs.h"
#include "ImageUnpacker.h"
#include "Diagnostics.h"
#include "QuietUnpacker.h"
#include "Archives.h"
#include "ImageStore.h"

extern void fsChanged();
extern size_t fsFreeBytes();
extern void broadcastUpdate(String msg);
extern volatile bool displayBufferLent;

// LittleFS hands out space in blocks of this size, a flash sector
static const size_t blockSize = 4096;

bool ImageUnpacker::newUnpack = true;

// In each cache directory, the name of the set it holds. Written once all of the set is there, and
// removed before any of it is, so a directory without it is never taken for a set.
static const char *const setMarker = "/.set";

// The caches, see ImageUnpacker.h: faces, weather icons and slides. Only the clock task changes them,
// as it does all the unpacking.
struct Cache {
    String dirs[2];     // destDir, then destDir + "_2"
    int active = 0;     // The one the displays draw from
    String name;        // The set in use, once unpackImages() has found it
    String inMemory;    // Where it is in the ImageStore, or empty if it's in dirs[active]
};
static Cache caches[3];

static Cache *findCache(const String &destDir) {
    for (Cache &cache : caches) {
        if (cache.dirs[0] == destDir) {
            return &cache;
        }
    }
    return nullptr;
}

static String setIn(const String &dir) {
    String path(dir + setMarker);
    if (!LittleFS.exists(path)) {
        return String();
    }
    fs::File file = LittleFS.open(path);
    String name = file.readString();
    file.close();
    return name;
}

static void setSetIn(const String &dir, const String &name) {
    fs::File file = LittleFS.open(dir + setMarker, FILE_WRITE);
    file.print(name);
    file.close();
    fsChanged();
}

bool ImageUnpacker::isValidName(const String &name) {
    // Names are stored in config items that hold at most 25 characters, and end up in file
    // paths and in JSON that the web UI builds by hand
    if (name.length() == 0 || name.length() > 25) {
        return false;
    }

    for (int i = 0; i < name.length(); i++) {
        char c = name[i];
        if (c < ' ' || c > '~' || c == '/' || c == '\\' || c == '"') {
            return false;
        }
    }

    return true;
}

// How unpacking went
enum Outcome { UNPACKED, NO_SPACE, NO_MEMORY, DAMAGED, MISSING };

// The size of the tar in a .tar.gz file, from the end of the file. 0 if it isn't a gzip file.
static size_t tarSize(const String &fileName) {
    fs::File file = LittleFS.open(fileName);
    uint8_t magic[2], size[4];

    if (!file || file.size() < 18 || file.read(magic, 2) != 2 || magic[0] != 0x1f || magic[1] != 0x8b
        || !file.seek(file.size() - 4) || file.read(size, 4) != 4) {
        return 0;
    }

    return size[0] | size[1] << 8 | size[2] << 16 | (size_t)size[3] << 24;
}

// The space the files in dir take up, and give back when they're removed
static size_t spaceUsed(const String &dir) {
    size_t used = 0;

    const String path = "/littlefs" + dir;     // stat() doesn't open the file, which saves most of the time
    DIR *d = opendir(path.c_str());
    while (struct dirent *entry = d ? readdir(d) : nullptr) {
        struct stat info;
        if (stat((path + "/" + entry->d_name).c_str(), &info) == 0 && S_ISREG(info.st_mode)) {
            used += (info.st_size + blockSize - 1) / blockSize * blockSize;
        }
    }
    if (d) {
        closedir(d);
    }

    return used;
}

void ImageUnpacker::forEachUnpacked(const String &destDir, std::function<void(const String &name, size_t size, bool inMemory)> tell) {
    const String dirs[] = { destDir, destDir + "_2" };
    for (const String &dir : dirs) {
        String name = setIn(dir);
        if (name.length() > 0) {
            tell(name, spaceUsed(dir), false);
        }
    }
    ImageStore::forEach(destDir, [&tell](const String &name, size_t size) { tell(name, size, true); });
}

fs::File ImageUnpacker::open(const String &path) {
    return ImageStore::isIn(path.c_str()) ? ImageStore::open(path.c_str()) : LittleFS.exists(path) ? LittleFS.open(path) : fs::File();
}

// Removes the files in dir, the marker first
static void empty(const String &dir) {
    LittleFS.remove(dir + setMarker);

    fs::File d = LittleFS.open(dir);
    String name = d.getNextFileName();
    while(name.length() > 0){
        LittleFS.remove(name);
        name = d.getNextFileName();
    }
    d.close();
    fsChanged();
}

// The cache for destDir, set up from what's in its directories the first time. inUse is the set the
// displays showed until now.
static Cache &getCache(const String &destDir, const String &inUse) {
    Cache *found = findCache(destDir);
    if (found) {
        return *found;
    }

    Cache *cache = findCache("");
    if (!cache) {
        static Cache spare;     // More caches than expected. Works, but forgets the other directory.
        cache = &spare;
    }
    cache->dirs[0] = destDir;
    cache->dirs[1] = destDir + "_2";

    if (setIn(cache->dirs[1]) == inUse) {
        cache->active = 1;
    } else if (setIn(cache->dirs[0]).length() == 0 && !LittleFS.exists(cache->dirs[1]) && spaceUsed(destDir) > 0) {
        // Unpacked by a firmware with one directory, or in the filesystem image: it holds the set in use
        setSetIn(destDir, inUse);
        LittleFS.mkdir(cache->dirs[1]);     // So this is only done once
    }

    return *cache;
}

bool ImageUnpacker::inUse(const String &destDir, const String &name) {
    Cache *cache = findCache(destDir);
    return cache && cache->name == name;
}

const String& ImageUnpacker::cacheDir(const String &destDir) {
    Cache *cache = findCache(destDir);
    return !cache ? destDir : cache->inMemory.length() > 0 ? cache->inMemory : cache->dirs[cache->active];
}

// Unpacking into the file system in the background, one set at a time. Only without PSRAM: into memory it's so fast that it
// can wait until the set is needed. The task is only there while it does. Everything here but the task itself is
// for the clock task, which is also the only one that says which directory is in use.
static volatile bool preparing = false, stopPreparing = false;
static struct {
    String fileName, into, name;
} preparation;

namespace {
    struct SetFiles : QuietUnpacker::Files {
        fs::File from, to;
        String into;
        size_t left = 0;
        bool full = false;      // A file couldn't be created or written, which only fails when there's no space left
        void (*progress)(const char *name, uint8_t percent) = nullptr;
        String name;
        uint8_t told = 255;

        int read(uint8_t *buffer, size_t room) override {
            int got = from.read(buffer, room);
            uint8_t percent = from.size() > 0 ? (uint64_t)from.position() * 100 / from.size() : 0;
            if (progress != nullptr && percent != told) {
                told = percent;
                progress(name.c_str(), percent);
            }
            return got;
        }
        bool create(const char *called, uint32_t size) override {
            name = called;
            left = size;
            to = LittleFS.open(into + "/" + called, FILE_WRITE);
            full |= !to;
            return to && !stopPreparing;
        }
        bool write(const uint8_t *buffer, size_t size) override {
            left -= size;
            bool written = to.write(buffer, size) == size;
            full |= !written;
            return written && !stopPreparing;
        }
        bool close() override {
            to.close();
            return left == 0;
        }
    };
}

static void prepareTaskFn(void *) {
    uint32_t started = millis();
    bool done = false;
    {
        SetFiles files;
        files.into = preparation.into;
        LittleFS.mkdir(preparation.into);
        empty(preparation.into);
        files.from = LittleFS.open(preparation.fileName);
        done = files.from && QuietUnpacker::unpack(files) && !stopPreparing;
        if (done) {
            setSetIn(preparation.into, preparation.name);
        }
        files.to.close();
        files.from.close();
        fsChanged();
    }
    DIAG_EVENT("%s %s in the background, %u ms", done ? "unpacked" : "couldn't unpack", preparation.name.c_str(), millis() - started);
    preparing = false;
    vTaskDelete(NULL);
}

// It stops within a file. What's there then has no marker, so it's never taken for a set.
static void waitForPreparing() {
    stopPreparing = true;
    while (preparing) {
        delay(10);
    }
    stopPreparing = false;
}

static void startPreparing(decltype(preparation) what) {
    preparation = what;
    preparing = true;
    // Below everything else, so on the clock task's core it gets what that leaves
    if (xTaskCreatePinnedToCore(prepareTaskFn, "Unpacker", 5120, NULL, tskIDLE_PRIORITY, NULL, 1) != pdPASS) {
        preparing = false;
    }
}

bool ImageUnpacker::prepare(const String &srcDir, const String &destDir, const String &name) {
    Cache *cache = findCache(destDir);
    if (preparing || !cache) {
        return false;
    }
    if (ImageStore::available()) {
        return true;    // Into memory it takes a fraction of a second, so that's early enough at the change
    }
    for (const String &dir : cache->dirs) {
        if (setIn(dir) == name) {
            return true;
        }
    }

    // Only if there's room without the set in use. What the tar doesn't say is how much is lost in the last block of each file.
    const String &into = cache->dirs[1 - cache->active];
    size_t needed = tarSize(srcDir + name + ".tar.gz");
    if (needed == 0 || needed + 14 * blockSize / 2 > fsFreeBytes() + spaceUsed(into)) {
        return false;
    }

    startPreparing({ srcDir + name + ".tar.gz", into, name });
    return false;
}

static void tidyTaskFn(void *) {
    for (Cache &cache : caches) {
        for (const String &dir : cache.dirs) {
            if (cache.inMemory.length() > 0 && !stopPreparing) {
                empty(dir);
            }
        }
    }
    DIAG_EVENT("removed what was unpacked in the file system");
    preparing = false;
    vTaskDelete(NULL);
}

void ImageUnpacker::tidy() {
    // Not in the first minutes: until then the firmware from before an update may come back, and it needs them
    static bool done = false;
    if (done || preparing || millis() < 330000 || !ImageStore::available()) {
        return;
    }
    done = true;
    bool any = false;
    for (Cache &cache : caches) {
        for (const String &dir : cache.dirs) {
            any |= cache.inMemory.length() > 0 && spaceUsed(dir) > 0;
        }
    }
    if (any) {
        preparing = true;
        if (xTaskCreatePinnedToCore(tidyTaskFn, "Unpacker", 5120, NULL, tskIDLE_PRIORITY, NULL, 1) != pdPASS) {
            preparing = false;
        }
    }
}

void ImageUnpacker::forget(const String &destDir, const String &name) {
    waitForPreparing();     // It may be this one
    ImageStore::forget(destDir, name);
    const String dirs[] = { destDir, destDir + "_2" };
    for (const String &dir : dirs) {
        if (setIn(dir) == name) {
            LittleFS.remove(dir + setMarker);
            fsChanged();
        }
    }
}

// Unpacking takes 32 KB in one piece of a kind of memory that hardly anything else can use, and 6 KB of the ordinary kind, see
// QuietUnpacker.h. Serving web pages can leave too little for a moment, so this waits up to 10 seconds.
static bool waitForMemory() {
    for (int i = 0; i < 20; i++) {
        if (QuietUnpacker::hasMemory()) {
            return true;
        }
        delay(500);
    }

    return false;
}

// Tells the web UI, which shows it on the Files page. An empty message clears it.
static void showError(const String &message) {
    // The web UI shows it as HTML, after putting it in a jQuery selector in single quotes. Names can't
    // have double quotes or backslashes, see isValidName(), so the JSON is fine.
    String html(message);
    html.replace("&", "&amp;");
    html.replace("<", "&lt;");
    html.replace(">", "&gt;");
    html.replace("'", "&#39;");

    broadcastUpdate("{\"type\":\"sv.update\",\"value\":{\"file_error\":\"" + html + "\"}}");
}

// Tells the clock's displays too, for a set chosen with the buttons
static void failed(const String &name, Outcome why) {
    Serial.printf("Couldn't unpack %s, reason %d\n", name.c_str(), why);
    DIAG_EVENT("couldn't unpack %s, reason %d", name.c_str(), why);

    if (why == NO_SPACE) {
        tfts->setStatus("Not enough space!");
        showError("Not enough space for " + name + ". Delete sets you don't use, then try again.");
    } else if (why == NO_MEMORY) {
        tfts->setStatus("Not enough memory!");
        showError("The clock was too busy to unpack " + name + ". Try again.");
    } else {
        tfts->setStatus("Couldn't unpack!");
        showError(name + " couldn't be unpacked. Try uploading it again.");
    }
}

const String& ImageUnpacker::unpackImages(const String &srcDir, const String &destDir, const String &newFaces, const String &oldFaces) {
    waitForPreparing();
    bool restarted = !findCache(destDir);
    Cache &cache = getCache(destDir, oldFaces);

    if (ImageStore::available()) {
        String wanted = newFaces;
        ImageStore::Result result = ImageStore::load(Archives::find(srcDir, wanted), destDir, wanted);
        if (result == ImageStore::NO_ROOM && ImageStore::has(destDir, oldFaces)) {
            // Then the set in use goes too. It's on the displays already, and nothing reads it until this returns.
            ImageStore::use(destDir, "");
            result = ImageStore::load(Archives::find(srcDir, wanted), destDir, wanted);
            if (result != ImageStore::LOADED) {
                ImageStore::load(Archives::find(srcDir, oldFaces), destDir, oldFaces);
                ImageStore::use(destDir, oldFaces);
            }
        }
        if (result == ImageStore::MISSING && !ImageStore::has(destDir, oldFaces)) {
            // Deleted while it was in use, and then the clock restarted. Rather another one than nothing.
            fs::File dir = LittleFS.open(srcDir.substring(0, srcDir.length() - 1));
            for (String file = dir.getNextFileName(); file.length() > 0 && result == ImageStore::MISSING; file = dir.getNextFileName()) {
                if (Archives::nameOf(file).length() > 0) {
                    wanted = Archives::nameOf(file);
                    result = ImageStore::load(srcDir + file.substring(file.lastIndexOf('/') + 1), destDir, wanted);
                }
            }
            dir.close();
        }
        if (result == ImageStore::LOADED) {
            ImageStore::use(destDir, wanted);
            cache.name = wanted;
            cache.inMemory = ImageStore::dirOf(destDir, wanted);
            showError("");
            static String inUse;    // It's returned as a reference
            return inUse = wanted;
        }
        // What's in a .tar.xz can only go in memory
        bool room = result != ImageStore::NO_ROOM;
        if (room || Archives::find(srcDir, wanted).endsWith(Archives::XZ)) {
            cache.name = oldFaces;
            failed(newFaces, room ? DAMAGED : NO_MEMORY);
            return oldFaces;
        }
    }

    // Unpacked already, in either directory
    for (int i = 0; i < 2; i++) {
        if (setIn(cache.dirs[i]) == newFaces) {
            cache.active = i;
            cache.name = newFaces;
            cache.inMemory = "";
            showError("");
            return newFaces;
        }
    }

    cache.name = oldFaces;      // Unless newFaces is unpacked below
    if (restarted && newFaces == oldFaces) {
        // Neither directory says it holds the set in use, after a restart. Nothing is unpacked while
        // the clock starts, so it draws from the first, as it did when there was one.
        return oldFaces;
    }
    String fileName(srcDir + newFaces + ".tar.gz");

    // Into the directory not in use, so the set in use stays whole until the new one is. Unpacking needs
    // at least the size of the tar, and the files there now give their space back. If that isn't
    // enough, the set in use goes too, as when there was one directory. Checking before any files are
    // removed keeps them if the new set can't fit. Each file takes whole blocks, and the tar doesn't
    // say how many it holds, so a set can pass this and still not fit. That's caught as it's
    // unpacked, see unpackImages() below.
    int into = 1 - cache.active;
    size_t needed = tarSize(fileName);
    if (needed == 0) {
        failed(newFaces, DAMAGED);
        return oldFaces;
    } else if (needed > fsFreeBytes() + spaceUsed(cache.dirs[0]) + spaceUsed(cache.dirs[1])) {
        failed(newFaces, NO_SPACE);
        return oldFaces;
    } else if (!waitForMemory()) {
        failed(newFaces, NO_MEMORY);
        return oldFaces;
    }

    if (needed > fsFreeBytes() + spaceUsed(cache.dirs[into])) {
        empty(cache.dirs[into]);
        into = cache.active;
    }

    int outcome = unpackImages(fileName, cache.dirs[into]);
    if (outcome == NO_SPACE && into != cache.active) {
        // It would have fitted with one directory, so the set in use goes after all
        empty(cache.dirs[into]);
        into = cache.active;
        outcome = unpackImages(fileName, cache.dirs[into]);
    }
    if (outcome == UNPACKED) {
        setSetIn(cache.dirs[into], newFaces);
        cache.active = into;
        cache.name = newFaces;
        cache.inMemory = "";
        showError("");
        return newFaces;
    }

    failed(newFaces, (Outcome)outcome);
    // The set in use is still there, unless it made room. Then unpack it again, unless it was what
    // failed (its .tar.gz was replaced).
    if (into == cache.active && newFaces != oldFaces) {
        if (unpackImages(srcDir + oldFaces + ".tar.gz", cache.dirs[into]) == UNPACKED) {
            setSetIn(cache.dirs[into], oldFaces);
        }
    }
    return oldFaces;
}

// Replaces the files in dest with those in fileName. Returns UNPACKED, or why it couldn't.
int ImageUnpacker::unpackImages(const String &fileName, const String &dest) {
    if (!LittleFS.exists(fileName)) {
        return MISSING;
    }
    newUnpack = true;
    if (!waitForMemory()) {     // Again, as the web server may have taken it since, and for going back
        return NO_MEMORY;
    }

    LittleFS.mkdir(dest);   // The second directory, the first time
    empty(dest);

    uint32_t started = millis();
    SetFiles files;
    files.into = dest;
    files.progress = unpackProgress;
    files.from = LittleFS.open(fileName);
    bool unpacked = files.from && QuietUnpacker::unpack(files);
    files.to.close();
    files.from.close();
    fsChanged();    // Files were removed, and maybe added, whether or not that worked
    displayBufferLent = true;   // So everything is drawn again: the meter was over it
    if (unpacked) {
        DIAG_EVENT("unpacked %s in %u ms", fileName.c_str(), millis() - started);
    }
    return unpacked ? UNPACKED : files.full ? NO_SPACE : DAMAGED;
}

void ImageUnpacker::unpackProgress(const char *name, uint8_t percent) {
    DIAG_AT(CLOCK, "unpacking");    // Unpacking a big set takes seconds
    tfts->drawMeter(percent, newUnpack, name);
    newUnpack = false;
}
