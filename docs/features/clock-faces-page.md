# The Clock Faces page

The page **Files** of EleksTubeIPS is called **Clock Faces** here, and shows each face instead of only its name.

- **On top**: Get more faces, Upload, and how much room is left. The first one opens [the collection](collection-browser.md).
- **Then some settings of the Clock page**, to try with a face: time, date, weather or slides, 12 or 24 hours, how many digits,
  how the date is written, and what moves behind the digits. They're the same settings, in a second place.
- **The list has two parts that open and close**: the faces that were uploaded and the live ones, both by name. The browser remembers which part is closed.
- **Each face is one line**: its [preview](face-previews.md), its name and the size of its file, and on the right the [colour button](face-colours.md) and a red one to delete it. If a face is unpacked, it says how much memory that takes.
- **In rotation**, a tick for each face: whether it takes turns when the clock [rotates its faces](face-rotation.md). A line above the list says how many do.

## How it works

- `firmware/web/src/facelist.js` and `facelist.css`. `app.html` builds the list, as in the original; this rearranges it whenever it changes.
- `GET /face_sizes?set=faces` (or `weather`, `slides`) has the sizes, see `faceSizesHandler()`. They're asked for apart from the list, as opening every file takes a while.
- The settings are asked for in the way the Clock page does. What the page has no control for is left out, see `patch()`.
- The id of a page has to be the same as its title in `WSMenuHandler.cpp`.

## In another firmware

Take the parts you like: the previews, the colour button and the collection browser each work without the others. This page only puts them together. There are no settings of its own.
