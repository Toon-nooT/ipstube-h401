# Browse a collection of clock faces

There are 500 faces in the collection, and room for some dozens on the clock. **Get more faces**, on the Clock Faces page, opens all of them from your computer or phone, so you can see and choose them before anything goes to the clock.

![The collection, searched and filtered](collection-browser.png)

## What it does

- **Three steps** if there's nothing open yet: download the .zip with all faces, open it, choose.
- **The browser keeps the .zip** (in IndexedDB), so the next time all faces are there at once.
- **Or open something else**: a folder, another .zip, or a number of `.tar.gz` files. Dropping them on the window works too.
- **Previews** of every face, made as you scroll. Click one to see all its digits, its tags and its sizes.
- **Search** in names, categories, authors and tags, by the start of words: `xmas`, `cat`, `neon blue`.
- **Filter** by category, by tags, and by whether a face is on the clock already.
- **Select** some and press Upload. The bar at the bottom says how much that is and whether it fits. They go one at a time, and you can stop it.
- **It chooses the smallest version that the clock can read**: 4 bits as `.xz`, 4 bits as `.gz`, or 8 bits. [Why](4-bit-faces.md).

The browser may ask whether to "upload" the files of a folder to the site. That only gives them to the page: the clock gets nothing until you press Upload.

## Categories and tags

They come from a file `faces.json` in the collection, which `tools/facekit/catalog.mjs` makes: the category from the headings of the collection's README, the colours from the pictures, and the other tags from the rules at the top
of that script.

```json
{ "version": 1, "same": { "christmas": "xmas noel" }, "looks": ["red", "dark background"], "faces": [
  { "name": "candy_cane", "category": "Winter festivities", "tags": ["christmas", "winter", "red"],
    "files": { "4bit": "4bit/candy_cane_4bpp.tar.gz", "4bit-xz": "4bit-xz/candy_cane_4bpp.tar.xz" } } ] }
```

**Any folder with faces works without that file.** Then the name of the folder is the category, and `_4bpp` and `_live` in a name say which version it is.

## Why it's done this way

- **Everything happens in the browser.** The clock only serves the page and takes the uploads, through the same `POST /upload_face` as always. No C++, no settings, 5 KB of firmware.
- **The .zip is a download, not fetched by the page**: browsers don't let a page read a file from GitHub's releases.
- **A folder is chosen with `webkitdirectory`**, as browsers only allow `showDirectoryPicker()` on https pages, and the clock has http. That also means that the page can't remember a folder, only a .zip.
- **A .zip isn't unpacked.** Its list is read from the end, and each face when it's needed.
- **Nothing is sent that the clock would refuse**, such as names over 25 characters. If the clock says it's full, the rest isn't tried.

## Files

- `firmware/web/src/facebrowser.js`, `facebrowser.css`: all of it. It uses `FacePack` from `facepack.js`
- `firmware/web/src/faces.html`: loads those, and has the button
- `clock-faces/faces.json`, `tools/facekit/catalog.mjs`
- `simulator/test/face-browser.test.mjs`: tests

## Check it

1. Get more faces, open the .zip: the previews show within seconds.
2. Search `xmas`, select three, Upload: they appear on the Clock Faces page, and here as "On the clock".
3. Select more than fits: the bar warns, and the clock refuses with "Not enough space" without losing anything.

## In another firmware

Take the two files and [`facepack.js`](face-previews.md). It needs a page to open it from, and an address to upload to: here that's `faces.html` and `/upload_face`.
