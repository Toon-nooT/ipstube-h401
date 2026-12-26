# Browse a collection of clock faces on your computer or phone

![The collection, searched and filtered](collection-browser.png)

## What it does

The collection has 500 faces and the clock has room for some dozens. **Get more faces**, on the Clock Faces page, opens the whole collection from your computer or phone and lets you choose:

- **Three steps** if there's nothing open yet: download the .zip with all faces, open it, choose. The link is to the file in the latest release on GitHub. It has to be a download: a page can't
  fetch a file from GitHub's releases by itself, as browsers don't allow that without permission from the other side.
- **The browser keeps the .zip** (in IndexedDB), so the next time all faces are there at once.
- **Open folder** (`clock-faces/`), or **Open .zip or files**: another .zip, or a number of `.tar.gz` files. Or drop them on the window.
- **Previews** of every face, made as you scroll. Click one to see all its digits, its tags and its sizes.
- **Search** in names, categories, authors and tags, by the start of words: `xmas`, `cat`, `neon blue`.
- **Filter** by category, by one or more tags, and by whether a face is on the clock already.
- **Which version** is uploaded, if there are more: 4 bits as `.xz`, 4 bits as `.gz`, or 8 bits. The smallest that the clock can read comes first: [why](4-bit-faces.md).
- **Select** some and press Upload. The bar at the bottom says how much that is and whether it fits. Uploads go
  one at a time and can be stopped.

The browser asks whether to "upload" the folder's files to the site. That only gives them to the page: the clock
gets nothing until you press Upload.

## Categories and tags

They come from `faces.json` in the collection, made by `tools/facekit/catalog.mjs`: the category from the headings
of the collection's README, colours from the pictures, and the other tags from rules at the top of that script.
Run it after adding a face; a test fails if it's out of date.

```json
{ "version": 1, "same": { "christmas": "xmas noel" }, "looks": ["red", "dark background"], "faces": [
  { "name": "candy_cane", "category": "Winter festivities", "tags": ["christmas", "winter", "red"],
    "files": { "8bit": "8bit/candy_cane.tar.gz", "4bit": "4bit/candy_cane_4bpp.tar.gz" } } ] }
```

Any folder works without one: then the folder a face is in is its category, and `_4bpp` and `_live` in its name say
which version it is.

## Design decisions

- **Everything happens in the browser.** The clock serves the page and takes the uploads, through the same
  `POST /upload_face` as before. No C++ changed, no setting was added.
- **A folder picker (`webkitdirectory`), not `showDirectoryPicker()`**, which browsers only allow on https pages.
  The clock's are http. So the page can't remember a folder: open it again after a reload. A .zip it can.
- **A .zip isn't unpacked.** Its list is read from the end, and each face when it's needed.
- **Nothing is sent that the clock would refuse**: names over 25 characters can't be selected. If the clock says
  it's full, the rest isn't tried.

## Files

- `web/src/facebrowser.js`, `web/src/facebrowser.css`: new. Uses `FacePack.readTar()` of `facepack.js`
- `web/src/faces.html`: loads those, and has the button
- `clock-faces/faces.json`, `tools/facekit/catalog.mjs`: new
- `sim/test/face-browser.test.mjs`: 7 tests

Flash +5 KB. No RAM.

## Test on the clock

1. Clock Faces, Get more faces, Open folder, `clock-faces`: a few seconds later the previews show.
2. Search `xmas`, select three, Upload: they appear in the list on the Clock Faces page, and here as "On the clock".
3. Select more than fits: the bar warns, and the clock refuses with "Not enough space" without losing anything.
4. The same on a phone with a .zip.

## Porting notes

Goes with [face-previews](face-previews.md), which it needs for `facepack.js`. Without `faces.json` it's of use to anyone
with a folder of faces.
