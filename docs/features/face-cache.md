# Two caches: going back to a face takes no time

This is for a clock **without extra memory**, where faces are unpacked into files. With PSRAM they're [unpacked in memory](images-in-memory.md), and this is only the way out for a set that doesn't fit there.

In EleksTubeIPS there's one directory for the unpacked face. Choosing another one empties it first. Here there are two for each kind:

| | |
|---|---|
| Clock faces | `/ips/cache`, `/ips/cache_2` |
| Weather icons | `/ips/weather_cache`, `/ips/weather_cache_2` |
| Slides | `/ips/slides_cache`, `/ips/slides_cache_2` |

A set is unpacked into the directory that's **not** in use. Once all of it is there, a small file `.set` says which set it is, and the displays go over to it. So:

- **Going back to the one before needs no unpacking**, and neither does going to and fro between two.
- **If unpacking fails, the set in use is still whole.**
- **After a restart** the `.set` file says what's there, so nothing has to be unpacked.

## Why it's done this way

- **Two, and not as many as fit**: that has most of the use, with nothing to set and nothing to clean up.
- **`.set` is written last and removed first.** A directory without it, such as after pulling the plug halfway, is never taken for a set.
- **If there's no room for a second one**, the other directory is emptied and the set in use is replaced, as in the original. So it never fails where that would have worked.
- **Uploading a set again** removes the `.set` file of the directory it's in, so that it's unpacked anew. That goes through `filesChanged()`, for the web page as well as MQTT.
- **The first time**, without any `.set` files, it takes `/ips/cache` to have the set that's chosen, as the original leaves it.

## Room

The second directory takes up to one more set, of 230 to 500 KB for each kind. Unpacking counts both as room that can be used. Uploading doesn't, so on a nearly full clock an upload can be refused that would have fitted before.

## Files

- `firmware/src/ImageUnpacker.*`: `inUse()`, `cacheDir()`, `forget()`, `unpackImages()`
- `firmware/src/TFTs.cpp`: `drawImage()` reads from `ImageUnpacker::cacheDir()`
- `firmware/src/main.cpp`: `filesChanged()`

## Check it

1. Choose face B, then go back to A: the digits change at once, and the log has no new line `unpacked`.
2. Pull the plug after that: the clock starts with whole pictures, without unpacking.
3. Upload a new version of the face before, and choose it: it's the new one.

## In another firmware

It works on any clock, and has no settings. If you go back to a firmware without this, that one goes on with `/ips/cache` and may show what was last in there, until you choose a face. The `_2` directories are then only in the way.
