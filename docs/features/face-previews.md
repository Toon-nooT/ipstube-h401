# Previews of clock faces, weather icons and slides

![Clock Faces page with previews](face-previews.png)

## What it does

Every set on the Clock Faces page gets a small preview under its name:

- clock faces show `1 2 : 3 4`, built from the set's own digit images (without the colon if the set has none)
- weather icon sets show their first daytime icons
- slide shows show their first images

The preview is built **in the browser** from the set's `.tar.gz`, which the clock already serves
(`serveStatic("/", LittleFS, "/")`). The clock does no extra work: nothing is unpacked, the selected
face doesn't change, and no firmware C++ changes.

## Design decisions

| Decision | Why |
|---|---|
| Code in `faces.html`, not `app.html` | `app.html` lives only in LittleFS (`configureWebServer()` serves it from the filesystem), so changing it would need a filesystem flash, which replaces uploaded faces. `faces.html` is embedded in the firmware (`board_build.embed_files`), so this ships as an **app-only** flash. |
| Watch `#face_files` with a `MutationObserver` instead of changing `updateElements()` | Same reason, and it keeps the change additive: it works with any `app.html` that builds the list the same way. |
| Browser decodes the BMPs (`Blob` typed `image/bmp` -> `<img>`) | No BMP decoder to maintain. The clock sends `.bmp` as `text/plain`, so a typed Blob is needed. Chromium, Firefox and Safari decode 1, 4, 8 bpp palette BMPs and 16/24 bpp. |
| `DecompressionStream('gzip')`, no bundled inflate | It's built into modern browsers. A bundled inflate (pako, ~45 KB) would use a quarter of the app partition's free space. Without it the list stays as before, with no previews. |
| Lazy (`IntersectionObserver`), one set at a time, retry on 503 | 15 sets are ~3 MB of tarballs. The clock serves from one task with little memory to spare, and refuses with 503 while busy (`maxAppSends`). |
| Previews kept in memory as PNG data URLs, raw bytes dropped | Switching between Clock Faces / Weather Icons / Slide Show doesn't fetch again. An upload under the same name drops that set's preview. |

## Files

| File | Change |
|---|---|
| `web/src/facepack.js` | **new**: reads a set's `.tar.gz` in the browser (gunzip + tar) and exposes `window.FacePack`. Also used by the simulator (`simulator/public/facepack.js` imports it). |
| `web/src/thumbnails.js` | **new**: decorates `#face_files` items with previews |
| `web/src/thumbnails.css` | **new**: preview styling |
| `web/src/faces.html` | includes the three files above (gulp inlines them, like `secrets.js`) |

No C++ changes and no new settings, so there's no settings checksum or `upgradeEEPROM()` impact.

## Cost

| | before | after |
|---|---|---|
| `data/faces.html.gz` (embedded) | 2,424 B | 4,554 B |
| `firmware.bin` (ipstube_dim) | 1,322,256 B | 1,324,384 B (+2,128 B) |

## Tests done

- Simulator, unbuilt sources and `--built` (the minified, inlined, gzipped page the firmware embeds),
  Edge (Chromium) headless: 15 clock faces, both weather sets (including 1 bpp `monochrome`), no console errors.
- Firmware build `pio run -e ipstube_dim`: success, all scripts inlined in `faces.html.gz`.

## Still to test

- [ ] On the clock (`-AppOnly` flash), including a preview request while a face is unpacking (expect a retry, then the preview)
- [ ] Firefox and Safari (iOS): BMP decoding and `DecompressionStream`
- [ ] Re-upload of a set under the same name: the preview updates
- [ ] Phone performance with 15+ sets

## Porting notes for upstream

Self-contained: copy the three new files and add the three lines to `faces.html`. Nothing depends on the
IPSTube or this fork. If upstream prefers, the same code can live in `app.html` (building the preview in
`updateElements()` instead of a MutationObserver), but then it needs a filesystem update to reach clocks.
