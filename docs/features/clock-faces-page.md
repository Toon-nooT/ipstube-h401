# The Clock Faces page

It needs the previews, the Color button, the live faces, the
collection browser and the effects. No new settings, so the settings checksum stays the same.

The Clock Faces page is now called **Clock Faces**, in the menu as well.

- **On top**: Get more faces, Upload, and how much space is free. The first one takes you [through it](collection-browser.md).
- **Then a few settings of the Clock page**, to try with a face: time, date, weather or slides, 12 or 24 hours, how many digits,
  how the date is written, and what moves behind the digits. They're the same settings, not new ones.
- **The list has two parts that open and close**: the faces that were uploaded and the live ones. The browser remembers which
  are closed. Both are in name order.
- **Each face is one line**: its preview, then its name with the size of its file, and at the right the colour button above a
  dark red delete button. A face that's unpacked also says how much its images take up. There are at most two of those.
- **In rotation**, a tick for each face: whether it takes turns when the clock [rotates its faces](face-rotation.md). A line above the list says how many do.

## How it works

- `web/src/facelist.js` and `facelist.css`. `app.html` still builds the list; this rearranges it when it changes.
- `GET /face_sizes?set=faces` (or `weather`, `slides`) has the sizes, see `faceSizesHandler()`. The list itself doesn't: that comes over the web
  socket, and opening every file takes a while.
- The Clock page's settings are asked for as that page does. What there's no control for is left out, see `patch()`.
- A page's id has to be the same as its title in `WSMenuHandler.cpp`.
