# The menu stays within reach

Only the web UI: `app.html` and `theme.css`. No settings.

- The menu has a **×** to close it. Clicking beside it, Escape and choosing a page still do too.
- It opens over the part of the page you're at. It used to scroll the page to the top first.
- The header with the menu's button always stays. jQuery Mobile hid it at a click on an empty part of the page, and
  while something was typed.
- **In a window of 900 pixels or wider the menu is always there**, next to the settings, and there's no button for it. The two are in the middle together, and the header's title and buttons are right above them.
  On a phone it's behind the button on the left. This is all in `theme.css`: the same panel, that's shown while jQuery Mobile thinks it's closed.

`theme.css` is in the firmware and `app.html` in the file system. With an older `app.html` the menu is in its new
place, but without the ×, and it still scrolls to the top. On a clock with updates over Wi-Fi: upload `app.html.gz`.
