---
name: clock-faces
description: Design and make clock faces for the IPSTube H401 (six displays of 135 x 240) - picture faces, and live faces that the clock draws itself. Use it before proposing, drawing, changing, reviewing or thinning out clock faces in this repository.
---

# Making clock faces that get kept

What was learned from over 1,800 picture faces, of which some 500 were kept, and 90 live ones. The owner put a lot of time in looking, choosing and adjusting: that's what made
these faces good, and it's what you need them for. Read this first, then the steps for
[a live face](live-face.md) or [picture faces](picture-face.md).

## The recipe

1. **Start from how the number comes to be there, not from a font.** Somebody writes it, a crane brings it, lights go on, wind blows sand off it. If you can say
   "the digit is made by ...", it's an idea. "Digits with a texture of ..." isn't.
2. **Ask: is it recognised in one second, from two metres?** Six displays of 135 x 240 pixels. One clear thing per display is better than ten small ones.
3. **Give all six displays their job** (see the table below) before drawing anything.
4. **Make one sketch and show it. Wait for a yes.** A picture of the six displays with a real time on them, plus one of a change. This is the step that saves the most.
5. **Build it, and judge it on a sheet with all of 0 to 9, the colon, AM and PM**, at several moments of a change. Then zoom in on two of them.
6. **Try it on the clock early**, before the details are done: speed, colours and size are different there.
7. **Show the result, write down the verdict and the reason**, and only then make the next one.

One idea gets one face. Never a second one in another colour (the web page can recolour a face) or with another subject in the same recipe.

## What was kept, and what wasn't

| Worked | Didn't |
|---|---|
| The digit *is* the thing: a popcorn bucket, a graph calculator, a candle that burns down | A digit in front of a picture it has nothing to do with |
| Another film, decade or kind of music on each digit, in one face: each has a look of its own | Another animal, dish, city, month or invention on each digit: only other pictures |
| One view over all displays, with each digit in its own form in it: a city, a fair, a diorama | The same lettering with another fill on black. Hundreds of those look alike |
| What everybody knows a thing by: a yellow wall with a sword, a red balloon in the rain | Things that need explaining (tins of soup), and texts to explain them |
| Things that glow on black, a few silhouettes before a bright sky | Rows and heaps of small hard parts: nuts, dominoes, gems |
| Flat drawings like an old poster, with good shapes and few colours | 3D renderings of whole scenes, which looked awkward. People made of circles and lines, too small to be anybody |
| Lettering that suits the subject, another one for each face | The same rounded digit in 124 faces |
| The manner of a known art style, in how the digit itself is made | An art style as a filter over a finished drawing. A digit laid over a detail of a painting |

The owner's own reviews: of 882 faces 457 stayed, then 617 of 651, and at last, when look-alikes had to go, 504 of 1,018. Live faces nearly all stayed in each of them, so that's where time is spent
best. The main fault was one recipe used 5 to 30 times. What stayed in that last round:

| Stayed most | | Went most | |
|---|---|---|---|
| Popular culture, countries | 82-83% | Food | 21% |
| Film posters, eras, art movements | 75-78% | Animals, children, travel, everyday life | 25-29% |
| Old computers, classics | 75% | Space, in the manner of a painter | 32% |
| Lettering, in the manner of a known style (`type_*`: 12 of 18) | 64% | Nature, physics, horror | 41% |

- **What has a style of its own stays, what's only a subject goes.** A Bauhaus poster, a 1970s record sleeve and a terminal are recognised by how they look. A cake, a tiger or a mountain next to a digit are just that.
- **One of a series stays, not the series**: 1 of 12 `row_*` (digits with a pattern in them), none of 8 `round_*`, 1 of 9 `big_*` and 3 of 18 `on_*` (a digit on an object), none of 6 `stage_*`.
- **Paintings need more than a crop**: of 25 with a digit over a detail of a painting, or cut out of one, 3 stayed. In the manner of a painter wasn't much better.
- **Something else on each digit is no guarantee**: 6 of 20 such faces stayed, the three with films among them.
- Light and dark backgrounds hardly make a difference any more (55% and 50%).

## Digits

- **All ten readable, tidy and equally strong.** Look at 1, 4, 7 and 8 first: a 1 that's thicker than the rest, a 4 that's one closed blob, an 8 with stray dots. Those came back in every review.
- **A real font gets mangled when it's squeezed into 135 pixels.** Draw the digits for this size, or take a font that's narrow by itself.
- Not thinner than some 8 pixels, and thicker over a busy background. Strong contrast with what's behind it, at the top as well as at the bottom.
- The digit fits within the thing it's on, with room around it. The colon is centred, visible and part of the scene.
- No extras in corners or along edges.

## Not every digit is seen as often

This was found out late, and it changes where the work should go. With hours, minutes and seconds, over 24 hours:

| Display | Shows | How often it changes |
|---|---|---|
| 1, tens of hours | only 0, 1 and 2. 0 and 1 for ten hours each, 2 for four | 3 times a day |
| 2, hours | 0 to 3 for three hours a day each, 4 to 9 for two | every hour |
| 3, tens of minutes. The colon, if there are no seconds | only 0 to 5 | every 10 minutes |
| 4, minutes | 0 to 9 alike | every minute |
| 5, tens of seconds | only 0 to 5 | every 10 seconds |
| 6, seconds. Empty or AM/PM without seconds | 0 to 9 alike | every second |

Of all digits you see, 0 and 1 are 18% each, 2 is 14%, 3 is 11%, 4 and 5 are 10% each, and **6, 7, 8 and 9 less than 5% each**. So:

- With another picture on each digit, put the best ones on 0, 1 and 2. Whatever is on 7, 8 and 9 is hardly seen.
- Put what's hard to read, or takes long to change, on the first display: it only has to do 0, 1 and 2, and it's seldom looked at. Put the clearest on the fourth.
- The story of a change can take 4 seconds on the first four displays. On the sixth it has to be over in half a second.
- A face may be set to hours and minutes with a colon: the third display shows the colon and the last one nothing. Both have to look intended.
- Judge with real times, such as 14:37:25 and 21:58, not only with 012345.

## Movement, for live faces

- **A change tells a short story, from one digit to the next**: a rake that has the new digit behind it, a man who pastes a poster. Not blank and draw again.
- **At rest something small lives**, at an uneven pace: a train now and then, a window where somebody moves. Never a loop you can count along with, and never always the same number in the
  same place. Displays shouldn't take turns in a visible order, unless that's the story.
- A story that's shared between displays goes on from one to the next. Between them is a gap of nearly a display wide, so nothing may wait there.
- What turns does so around an upright axis, so the digit goes out of sight and the next one comes.
- Its slider does something you see, and has a name of its own.
- **What moves by itself obeys gravity.** Marbles that fell straight through the board to their place were rejected, however neat the order. Now they drop in at the top and roll through the groove, and the
  first ones go furthest.
- In one view each digit fits what it's on, and has about the same size as its neighbours. Two of the same kind next to each other, such as two buildings, is one too many.
- Look at what the thing really does before drawing it. The first ferrofluid had round drops and no spikes, the first ink looked like smoke. A few photos of the real thing would have shown both.

## How to work

- **Small batches, and a verdict in between.** Of 882 faces that were made before anybody looked, nearly half went.
- **Compare new faces with those that exist** before adding them: `check.mjs --against`, and look at a sheet of the most similar ones.
- **When the owner says "I like this one", write down which part.** The next face takes that over, not the look.
- **Measure on the clock, not by feel.** Five frames a second became nineteen by drawing fewer points, and looked better as well. 25 is the aim, below 12 is too slow.
- **Look at speed again after every change of the look**: ink with finer veils ran at 5 frames a second, and nobody had measured it.
- **An answer like "it doesn't look like ink" means another approach**, not another number in the same one.
- **If something looks wrong in one place, look for the cause**: a stray line was a checksum, missing tops of digits an area that was too small.

## Rules

- Own work only: no copies of posters, covers, logos, characters or stills, and no titles or names. A style everybody knows is fine. Paintings only if they're in the public domain, with their
  source in `tools/facekit/render/PAINTINGS.md`.
- No fonts, models or motifs without a licence that allows it. No code under the GPL. No nudity.
- Nothing private in files that may be published: no addresses, passwords or places. Don't publish, push or delete faces without being asked: what goes, moves to `rejected-faces/`.
- Report honestly what was only seen in the simulator, and what on the clock.
