# The menu stays within reach

Small changes to the frame of the web pages, in `firmware/web/src/app.html` and `theme.css`. They can be used with EleksTubeIPS as well, as they need nothing from the firmware.

- **In a window of 900 pixels or wider the menu is always there**, next to the settings. The two are in the middle together. This is all in `theme.css`: the same panel, that's shown while jQuery Mobile thinks it's closed.
- **On a phone it's behind the button on the left.** A × closes it, and so do Escape, a click beside it and choosing a page.
- **It opens over the part of the page you're at**, instead of scrolling to the top first.
- **The header stays**, with the menu's button in it. By itself jQuery Mobile hides it at a click on an empty part of the page, and while something is typed.

`theme.css` is in the firmware and `app.html` in the file system, so after an update of only the firmware, send `app.html.gz` [as well](update-over-wifi.md).
