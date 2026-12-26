# Ideas for later

Not built, and not decided either. Newest first.

## The sixth display as a place for notifications (2026-12-24)

With four digits and a colon the display on the right has nothing to do, unless it shows the weather. Another program could fill it, through the
[API](features/api.md):

- **What:** a symbol, such as new mail, a message in Teams or someone at the door, or a short text.
- **How long:** a time, such as two minutes, and then it's blank again. Or until it's deleted.
- **How it could work:** `POST /api/notice?icon=mail&text=...&for=120` and `DELETE /api/notice`, and the same over MQTT, as home automation would use that. The
  display is already skipped by live faces when the weather is on it, so there's a place to draw.
- **To find out first:** whether it's wanted at all, as it may spoil how the clock looks. Perhaps the symbol could be drawn in the style of the face. What happens with more
  than one at a time, and when the displays are off at night?

## Picture faces: grandfather clocks and the 1920s

Asked for on 2026-12-24: faces in the manner of old grandfather clocks, and of the 1920s.

## Picture faces: steampunk, Victorian, book covers

Asked for on 2026-12-24: steampunk, Victorian, and books: covers, maybe of famous books. Covers of famous old books get a design of our own: the stories are free, but a cover by somebody else
stays that artist's or publisher's.

## Maybe: a number from elsewhere, such as followers

Noted on 2026-12-24. Not needed, and perhaps never: showing something through the API or at set times, to be arranged on the web page later. For example how many followers a YouTube or
Instagram account has, as other clocks do. It could share its display with the notification display above, and services like that mostly need a key of your own.
