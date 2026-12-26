#ifndef _IPS_IMAGE_UNPACKER_H
#define _IPS_IMAGE_UNPACKER_H
#include <Arduino.h>
#include <LittleFS.h>
#include <functional>

/*
 * With PSRAM sets are unpacked there, see ImageStore.h, and none of this goes in the file system. Without it, or for a set
 * that's too large for it:
 *
 * A cache such as /ips/cache has two directories: destDir itself and destDir + "_2". A set is unpacked
 * into the one not in use, so the set before it stays there: going back to it needs no unpacking, and
 * the displays keep a whole set if an unpack fails. A file in each says which set it holds, written
 * once all of it is there.
 */
class ImageUnpacker {
public:
    // Makes newFaces the set in use in destDir, unpacking it unless one of the two directories has it.
    // Returns the set in use afterwards, oldFaces if newFaces couldn't be unpacked.
    const String& unpackImages(const String &srcDir, const String &destDir, const String &newFaces, const String &oldFaces);

    // Whether name is the set in use in destDir. Not yet after a restart, until unpackImages() finds it
    static bool inUse(const String &destDir, const String &name);

    // The directory to draw destDir's set in use from
    static const String& cacheDir(const String &destDir);

    // Unpacks name in the background, into the directory not in use, so that changing to it later needs no unpacking. The
    // clock goes on meanwhile. Returns true if it's there already. False if it isn't yet, or can't be: then unpackImages()
    // does it when the time comes. Can be called again and again. Does nothing if the sets are unpacked in memory, that's fast enough.
    static bool prepare(const String &srcDir, const String &destDir, const String &name);

    // Forgets that destDir holds name, as its archive was replaced. Its files go when the directory is next used.
    static void forget(const String &destDir, const String &name);

    // The sets of destDir that are unpacked, and the room each takes: in memory, or in the file system
    static void forEachUnpacked(const String &destDir, std::function<void(const String &name, size_t size, bool inMemory)> tell);

    // Opens a file in cacheDir()
    static fs::File open(const String &path);

    // To be called often. Removes what's unpacked in the file system once the sets are in memory.
    static void tidy();

    // Whether name can be used for <name>.tar.gz or .tar.xz in one of the /ips directories
    static bool isValidName(const String &name);

protected:
    int unpackImages(const String &fileName, const String &dest);

    static bool newUnpack;
    static void unpackProgress(const char *name, uint8_t percent);
};

#endif
