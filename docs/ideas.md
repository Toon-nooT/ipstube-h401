# Ideas for later

Not built, and not decided either. Take one if you like it.

## The sixth display as a place for notifications

With four digits and a colon the display on the right has nothing to do, unless it shows the weather. Another program could fill it, through the
[API](features/api.md):

- **What:** a symbol, such as new mail, a message in Teams or someone at the door, or a short text.
- **How long:** a time, such as two minutes, and then it's blank again. Or until it's deleted.
- **How it could work:** `POST /api/notice?icon=mail&text=...&for=120` and `DELETE /api/notice`, and the same over MQTT, as home automation would use that. The
  display is already skipped by live faces when the weather is on it, so there's a place to draw.
- **To find out first:** whether it's wanted at all, as it may spoil how the clock looks. Perhaps the symbol could be drawn in the style of the face. What happens with more
  than one at a time, and when the displays are off at night?

## Maybe: a number from elsewhere, such as followers

Showing something through the API or at set times, to be arranged on the web page. For example how many followers a YouTube or
Instagram account has, as other clocks do. It could share its display with the notification display above, and services like that mostly need a key of your own.
