# Previews of clock faces, weather icons and slides

<img src="face-previews.png" width="360" alt="The Clock Faces page with previews">

Every face on the Clock Faces page has a picture with the time on it, made of its own digits. Weather icons show the first few, and slides the first pictures. [Live faces](live-faces.md) move.

**The browser makes them**, from the `.tar.gz` that's on the clock anyway. The clock only sends that file, so it needs no C++, no room for pictures, and the previews always match.

## How it works

1. `facepack.js` fetches the archive, unpacks it with `DecompressionStream('gzip')`, which browsers have built in, and reads the tar.
2. The browser draws the BMPs. They have to be given the type `image/bmp`, as the clock sends them as text.
3. `thumbnails.js` puts them together and keeps the result as a small PNG in the page.

| Choice | Why |
|---|---|
| In `faces.html`, not in `app.html` | `app.html` is in the file system, and `faces.html` in the firmware. So a new firmware is all it takes |
| It watches the list with a `MutationObserver` | It works with any `app.html` that makes a list, without changing that |
| Only what's in view, one at a time | A clock has little memory for sending files. It answers 503 when it's busy, and then the page tries again |
| No unpacker of its own for gzip | That would take 45 KB. In a browser without `DecompressionStream` there are simply no previews |

## Files

- `firmware/web/src/facepack.js`: opens a set. It also reads [`.tar.xz`](4-bit-faces.md#even-smaller)
- `firmware/web/src/thumbnails.js`, `thumbnails.css`: the previews
- `firmware/web/src/livefaces.js`: those of the live faces
- `firmware/web/src/faces.html`: loads them

They take some 2 KB of the firmware.

## Check it

1. Open the page with some 15 faces: the previews come one after another, and the clock goes on.
2. Upload a face again under the same name, with other pictures: its preview changes.

## In another firmware

**This is one of the easiest parts to take.** Copy the files and load them in `faces.html`. Nothing in them is tied to this clock.
